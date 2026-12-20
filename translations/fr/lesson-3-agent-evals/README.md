# Leçon 3 : Évaluations des agents avec Microsoft Foundry

Bienvenue dans la troisième leçon du cours **"Créer des agents IA, de zéro à la mise en production"** !!

Dans [la leçon 2](../lesson-2-agent-development/README.md) vous avez créé des agents. Dans cette leçon, vous
allez apprendre à répondre à une question bien plus difficile : **sont-ils vraiment bons?** Mettre en production un agent qui
fonctionne est facile ; savoir s’il oriente correctement les requêtes, s’appuie sur vos données et utilise ses
outils comme il faut, voilà ce qui distingue une démo d’un système prêt pour la production.

Dans cette leçon, nous aborderons :

- Pourquoi l’évaluation des agents est importante et en quoi elle diffère des tests traditionnels
- La différence entre **l’observabilité**, **les tests de fumée**, et les **évaluations**
- Le workflow multi-agent que nous allons mesurer
- Les évaluateurs intégrés de **Microsoft Foundry** (la pertinence, l’ancrage, la précision des appels d’outils et l’utilisation des résultats des outils)
- Une présentation pas à pas du pipeline d’évaluation dans [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Comment l’exécuter et lire les résultats

---

## Pourquoi évaluer les agents ?

Un test unitaire traditionnel vérifie que `add(2, 2) == 4`. Les agents ne fonctionnent pas ainsi : le même
prompt peut produire une formulation différente à chaque exécution, les outils peuvent être appelés dans des ordres différents, et la notion de
« correct » est souvent graduelle plutôt que binaire. Vous ne pouvez pas vérifier l’égalité de chaînes exactes.

Vous évaluez plutôt les agents selon des **critères de qualité** à l’aide d’ *évaluateurs* (également
appelés « LLM-as-a-judge ») auxquels s’ajoutent des vérifications déterministes de l’utilisation des outils. Cela vous indique notamment :

- La réponse répond-elle réellement à la question ? (**pertinence**)
- La réponse est-elle étayée par les données récupérées, ou l’agent a-t-il halluciné ? (**ancrage**)
- L’agent a-t-il appelé le bon outil avec les bons arguments ? (**précision des appels d’outils**)
- L’agent a-t-il réellement utilisé les résultats renvoyés par l’outil ? (**utilisation des résultats des outils**)

### Trois niveaux de qualité complémentaires

Ces techniques ne sont pas concurrentes : un agent en production utilise les trois :

| Niveau | Question à laquelle il répond | Coût | Moment d’exécution | Abordé dans |
|-------|--------------------|------|--------------|------------|
| **Observabilité / et traçage** | *Qu’a fait l’agent, étape par étape ??* | L’ingestion et la conservation de la télémétrie peuvent entraîner des frais | En continu en production, après configuration | Cette leçon |
| **Tests de fumée** | *L’agent est-il joignable et suit-il son prompt de base ??* | Un ou plusieurs appels à un modèle en direct | Manuellement après le déploiement dans ce cours | [Leçon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Évaluations** | *À quel point **les réponses** sont-elles bonnes ??* | Plus lent, coût lié à l’utilisation du modèle | À la demande / Chaque nuit / Avant la mise en production | Cette leçon |

Les tests de fumée répondent à « est-ce cassé ? » ; les évaluations répondent à « est-ce bon ? ». Il vous faut les deux.

---

## Prérequis

1. Leçon 2 [terminée](../lesson-2-agent-development/README.md) (agents + magasin vectoriel).
2. Un **projet Microsoft Foundry** avec le rôle **Foundry User** et un déploiement de chat pour l’évaluateur. Consultez les [prérequis pour l’évaluation dans le cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** authentifié : `az login`.
4. **Python 3.12+** et l’environnement virtuel de la leçon 2 activé. Depuis la racine du dépôt :

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Réutilisez les variables d’environnement de la racine du dépôt `.env`:

   | Variable | Objectif |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Point de terminaison de votre projet Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Lu par les agents à partir de `FoundryChatClient` **et par** l’outil d’aide à l’évaluation. |
   | `FOUNDRY_MODEL` | Déploiement de modèle sur lequel les **agents** s’exécutent (par ex. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Déploiement pour les requêtes de codage (a pour valeur par défaut `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Magasin vectoriel de l’annuaire des employés créé dans la leçon 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Déploiement de modèle utilisé **par les évaluateurs** (a pour valeur par défaut `FOUNDRY_MODEL`, puis `gpt-5.1`) |

> Les évaluateurs reposent eux-mêmes sur un modèle ; `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> détermine le déploiement qui effectue l’évaluation — il n’est pas nécessaire qu’il s’agisse du même modèle que celui utilisé par vos
> agents.

---

## Le workflow que nous évaluons

Pour évaluer quelque chose, il faut d’abord l’exécuter. Cette leçon réutilise le workflow **Developer Onboarding**
multi-agent : un coordinateur de **triage** transmet la requête à trois spécialistes.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Le workflow est construit avec l’orchestration par **transfert** du Microsoft Agent Framework. Pour l’évaluation, l’essentiel est que
l’idée est que **chaque tour d’agent est enregistré côté serveur** et identifié par un
`response_id`. Ce sont ces ID que nous transmettons au service d’évaluation.

---

## Le pipeline d’évaluation, étape par étape

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) met en œuvre un pipeline en six étapes. Voici le rôle de chacune
et son intérêt.

### Étape 1 — Exécuter le workflow et suivre les ID de réponse

L’exemple transmet `store=True` dans les options par défaut de chaque agent, puis exécute `workflow.run(query, stream=True)`. Pour chaque agent, il enregistre chaque `AgentResponseUpdate.response_id`distincte. Un ID de réponse identifie une réponse de modèle enregistrée, et non une conversation entière. Les réponses enregistrées constituent la matière première de l’évaluation : vous évaluez
des réponses *réelles* proches des conditions de production, et non des réponses
régénérées.

### Étape 2 — Résumer les données collectées

Un bref récapitulatif indique le nombre de réponses produites par chaque agent, afin que vous puissiez vérifier que le workflow
a bien sollicité les agents que vous souhaitez évaluer.

### Étape 3 — Récupérer les réponses finales

La dernière `response_id` de chaque agent est récupérée via le
client (`project_client.get_openai_client().responses.retrieve(...)`) compatible avec OpenAI du projet, afin que vous puissiez prévisualiser le
texte qui sera évalué.

### Étape 4 — Créer l’évaluation

Une évaluation est créée avec quatre **évaluateurs intégrés de Foundry**:

| Évaluateur | `evaluator_name` | Mesure |
|-----------|------------------|------------------|
| Pertinence | `builtin.relevance` | La réponse répond-elle à la demande de l’utilisateur ? |
| Ancrage | `builtin.groundedness` | La réponse est-elle étayée par les données récupérées/des outils (ou est-elle hallucinée ?)? |
| Précision des appels d’outils | `builtin.tool_call_accuracy` | Les bons outils ont-ils été appelés avec les bons arguments ? |
| Utilisation des résultats des outils | `builtin.tool_output_utilization` | L’agent a-t-il réellement utilisé les résultats des outils dans sa réponse ? |

Chaque évaluateur est initialisé avec le déploiement indiqué par `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Pourquoi ces quatre évaluateurs ??** La pertinence et l’ancrage mesurent la *qualité des réponses*; tandis que les deux évaluateurs d’outils
> mesurent le *comportement agentique* — un aspect que les métriques NLP traditionnelles ne détectent absolument pas. Pour un système
> multi-agent utilisant des outils, les métriques liées aux outils sont souvent celles qui révèlent les véritables régressions.

### Étape 5 — Exécuter l’évaluation

Les `response_id`enregistrés sont transmis à `evals.runs.create(...)` comme source de données. Le
service réévalue chaque réponse enregistrée avec tous les évaluateurs.

### Étape 6 — Suivre l’exécution et lire les résultats

Une fois l’évaluation terminée, l’exemple affiche le nombre de résultats et un
**`report_url`** — un lien direct vers le portail Foundry où vous pouvez examiner les scores par métrique,
les nombres de réussites/et d’échecs, ainsi que les réponses évaluées individuellement. Une exécution en échec ou annulée génère une erreur. L’exemple arrête l’interrogation après 15 minutes ; cela n’ **annule** pas l’exécution dans le cloud. Utilisez l’ID affiché pour consulter le portail.

---

## Exécuter l’exemple

```bash
python lesson-3-agent-evals/agent-evals.py
```

Par défaut, il évalue la première requête d’exemple
(`"I'm new here! Has anyone worked at Microsoft here?"`). Deux autres requêtes d’exemple, pour l’apprentissage et le codage,
sont incluses dans `run_evaluation_workflow()` — remplacez la `query` variable pour essayer des scénarios d’acheminement
qui sollicitent davantage d’agents au cours d’une même exécution.

Déroulement attendu dans la console :

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observabilité et traçage

Les évaluations vous indiquent *à quel point* les réponses étaient bonnes ; l’ **observabilité** vous indique *ce qui s’est passé*
pour les produire. Le script d’évaluation utilise des ID de réponse enregistrés et n’active pas le traçage ni ne nécessite de ressource Application Insights. Pour l’activer, connectez Application Insights au projet, installez l’exportateur facultatif dans votre environnement virtuel et activez-le une fois dans `create_agents`, juste après avoir construit `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Utilisez le traçage pour examiner un mauvais score : par exemple, l’agent chargé des employés a-t-il effectué une recherche de fichiers ? Désactivez l’enregistrement de contenu sensible avec de vraies données d’employés. L’ingestion et la conservation de la télémétrie peuvent entraîner des frais.

---

## Des « exécutions » à la « qualité » : mise en pratique

- **Contrôle avant mise en production.** Exécutez les évaluations sur un ensemble fixe de requêtes représentatives avant de
  promouvoir un nouveau prompt ou modèle. Comparez les scores à ceux de la version précédente — considérez toute baisse comme une
  régression.
- **Indicateur de qualité nocturne.** Planifiez l’évaluation pour détecter les dérives dues aux données ou aux
  changements de dépendances.
- **À combiner avec les tests de fumée.** Exécutez le test de fumée de la [leçon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  sur un point de terminaison déployé. Utilisez les évaluations selon un calendrier ou avant une mise en production pour approfondir le contrôle de qualité ; dans ce cours, aucun de ces contrôles en direct ne s’exécute automatiquement à chaque fusion.

---

## Remarque sur la compatibilité du SDK

L’exemple utilise le client OpenAI associé au projet et le [contrat d’évaluation des réponses enregistrées](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Suivez le parcours en conservant les dépendances épinglées du cours. Si une métrique propre à un outil n’a pas de score, vérifiez si la réponse concernée contenait réellement un appel d’outil ou son résultat ; une réponse qui ne fait que transmettre la requête n’est pas une réponse complète.

La bibliothèque cliente OpenAI peut émettre un avertissement de dépréciation concernant l’API Evals d’OpenAI. Cet exemple appelle **le point de terminaison de votre projet Foundry**, et non `api.openai.com`; consultez le guide Microsoft Foundry ci-dessus pour connaître le contrat du service Azure.

---

## Et ensuite ?

L’évaluation ne s’arrête pas au lancement. [La leçon 12](../lesson-12-production-monitoring/README.md) évalue le trafic réel en continu, [la leçon 9](../lesson-9-agent-optimizer/README.md) utilise un jeu de données d’évaluation pour améliorer automatiquement un agent en (version préliminaire), et [la leçon 13](../lesson-13-agent-cicd/README.md) transforme les évaluations et les tests de fumée en contrôles de demande de fusion.

---

## Ressources

- [Évaluer les modèles et applications d’IA générative (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Évaluateurs intégrés pour l’IA générative](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilité dans Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestration des transferts entre agents](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents de prompt dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec des agents de prompt (version préliminaire)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents propulsés par le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework avec Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Présentation du traçage des agents et considérations relatives aux coûts](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->