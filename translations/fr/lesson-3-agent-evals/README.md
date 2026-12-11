# Leçon 3 : Évaluations d’agents avec Microsoft Foundry

Bienvenue dans la troisième leçon du cours **"Créer des agents d’IA, de zéro à la production"** !!

Dans la [Leçon 2](../lesson-2-agent-development/README.md) vous avez créé des agents. Dans cette leçon, vous
allez apprendre à répondre à une question bien plus difficile : **sont-ils vraiment efficaces?** Mettre en production un agent qui
fonctionne est facile ; savoir s’il route correctement les demandes, reste ancré dans vos données et utilise ses
outils à bon escient, voilà ce qui distingue une démo d’un système de production.

Dans cette leçon, nous aborderons :

- Pourquoi l’évaluation des agents est importante et en quoi elle diffère des tests traditionnels
- La différence entre **l’observabilité**, **les tests de fumée**, et les **évaluations**
- Le flux de travail multi-agent que nous allons mesurer
- Les évaluateurs intégrés de **Microsoft Foundry** (la pertinence, l’ancrage dans les données, la précision des appels d’outils et l’utilisation des résultats d’outils)
- Une présentation pas à pas du pipeline d’évaluation dans [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Comment l’exécuter et lire les résultats

---

## Pourquoi évaluer les agents ?

Un test unitaire traditionnel vérifie que `add(2, 2) == 4`. Les agents ne fonctionnent pas ainsi : une même
invite peut produire une formulation différente à chaque exécution, les outils peuvent être appelés dans un ordre différent, et
la « bonne réponse » relève souvent d’un degré plutôt que d’une valeur booléenne. Vous ne pouvez pas vérifier des chaînes exactes.

Vous évaluez plutôt les agents selon des **dimensions de qualité** à l’aide d’ *évaluateurs fondés sur des modèles* (également
appelés « LLM-as-a-judge ») ainsi qu’à l’aide de vérifications déterministes de l’utilisation des outils. Cela vous indique notamment :

- La réponse a-t-elle réellement répondu à la question ? (**pertinence**)
- La réponse est-elle étayée par les données récupérées, ou l’agent a-t-il halluciné ? (**ancrage dans les données**)
- L’agent a-t-il appelé le bon outil avec les bons arguments ? (**précision des appels d’outils**)
- L’agent a-t-il réellement utilisé les résultats renvoyés par l’outil ? (**utilisation des résultats d’outils**)

### Trois niveaux de qualité complémentaires

Ces techniques ne sont pas concurrentes : un agent de production utilise les trois :

| Niveau | Question à laquelle il répond | Coût | Quand il s’exécute | Traité dans |
|-------|--------------------|------|--------------|------------|
| **Observabilité / et traçage** | *Qu’a fait l’agent, étape par étape ??* | L’ingestion et la conservation des données de télémétrie peuvent entraîner des frais | En continu en production, après configuration | Cette leçon |
| **Tests de fumée** | *L’agent est-il accessible et suit-il son invite de base ??* | Un ou plusieurs appels à un modèle en direct | Manuellement après le déploiement dans ce cours | [Leçon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Évaluations** | *À quel point **bonnes** sont les réponses ??* | Plus lentes, facturées selon l’utilisation du modèle | À la demande / chaque nuit / avant la mise en production | Cette leçon |

Les tests de fumée répondent à la question « est-ce cassé ? » ; les évaluations répondent à « est-ce de bonne qualité ? ». Il vous faut les deux.

---

## Prérequis

1. Avoir terminé la [Leçon 2](../lesson-2-agent-development/README.md) ((agents + magasin vectoriel)).
2. Un projet **Microsoft Foundry** avec le rôle **Foundry User** et un déploiement de chat pour l’évaluateur. Consultez les [prérequis de l’évaluation dans le cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** authentifié : `az login`.
4. **Python 3.12+** et l’environnement virtuel de la leçon 2 activé. Depuis la racine du dépôt :

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Réutilisez les variables d’environnement à la racine du dépôt `.env`:

   | Variable | Rôle |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Le point de terminaison de votre projet Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Lu par les agents dans `FoundryChatClient` **et par** l’utilitaire d’évaluation. |
   | `FOUNDRY_MODEL` | Déploiement de modèle sur lequel les **agents** s’exécutent (par ex. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Déploiement pour les demandes de programmation (a pour valeur par défaut `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Le magasin vectoriel du répertoire des employés créé dans la leçon 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Déploiement de modèle utilisé **par les évaluateurs** (a pour valeur par défaut `FOUNDRY_MODEL`, puis `gpt-5.1`) |

> Les évaluateurs sont eux-mêmes alimentés par un modèle ; `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> détermine quel déploiement effectue l’évaluation — il n’est pas nécessaire qu’il s’agisse du même modèle que celui utilisé par vos
> agents.

---

## Le flux de travail que nous évaluons

Pour évaluer un élément, vous devez d’abord l’exécuter. Cette leçon réutilise le flux de travail **d’intégration des développeurs**
multi-agent : un coordinateur de **triage** passe le relais à trois spécialistes.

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

Le flux de travail repose sur l’orchestration par **transfert** du Microsoft Agent Framework. L’idée essentielle
pour l’évaluation est que **chaque tour de parole de chaque agent est conservé côté serveur** et identifié par un
`response_id`. Ce sont ces identifiants que nous transmettons au service d’évaluation.

---

## Le pipeline d’évaluation, étape par étape

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) met en œuvre un pipeline en six étapes. Voici le rôle de chaque étape
et son utilité.

### Étape 1 — Exécuter le flux de travail et suivre les ID de réponse

L’exemple transmet `store=True` à chaque option par défaut des agents, puis exécute `workflow.run(query, stream=True)`. Pour chaque agent, il enregistre chaque `AgentResponseUpdate.response_id`distinct. Un ID de réponse identifie une réponse de modèle stockée, et non une conversation entière. Les réponses enregistrées constituent la matière première
de l’évaluation : vous notez des réponses *réelles* représentatives de la production, et non des réponses
régénérées.

### Étape 2 — Résumer les données capturées

Un bref résumé indique le nombre de réponses produites par chaque agent, afin que vous puissiez vérifier que le flux de travail
a réellement sollicité les agents que vous souhaitez évaluer.

### Étape 3 — Récupérer les réponses finales

La dernière `response_id` de chaque agent est récupérée au moyen du client compatible OpenAI du projet
afin (`project_client.get_openai_client().responses.retrieve(...)`) de prévisualiser le
texte qui sera évalué.

### Étape 4 — Créer l’évaluation

Une évaluation est créée avec quatre évaluateurs **intégrés à Foundry**:

| Évaluateur | `evaluator_name` | Ce qu’il mesure |
|-----------|------------------|------------------|
| Pertinence | `builtin.relevance` | La réponse répond-elle à la demande de l’utilisateur ? |
| Ancrage dans les données | `builtin.groundedness` | La réponse est-elle étayée par les données récupérées provenant des/outils (plutôt que d’être inventée ?)? |
| Précision des appels d’outils | `builtin.tool_call_accuracy` | Les bons outils ont-ils été appelés avec les bons arguments ? |
| Utilisation des résultats d’outils | `builtin.tool_output_utilization` | L’agent a-t-il réellement utilisé les résultats des outils dans sa réponse ? |

Chaque évaluateur est initialisé avec le déploiement indiqué par `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Pourquoi ces quatre évaluateurs ??** La pertinence et l’ancrage dans les données mesurent la *qualité des réponses*; ; les deux évaluateurs d’outils mesurent
> le comportement *agentique* — un aspect entièrement ignoré par les métriques traditionnelles de TAL. Dans un système
> multi-agent utilisant des outils, les métriques liées aux outils sont souvent celles qui révèlent les véritables régressions.

### Étape 5 — Exécuter l’évaluation

Les `response_id`capturées sont transmises à `evals.runs.create(...)` comme source de données. Le
service réévalue chaque réponse stockée à l’aide de tous les évaluateurs.

### Étape 6 — Surveiller et lire les résultats

Une fois l’opération terminée, l’exemple affiche le nombre de résultats ainsi qu’un
**`report_url`** — un lien direct vers le portail Foundry, où vous pouvez examiner les scores par métrique, le nombre de
réussites/et d’échecs, ainsi que les réponses évaluées individuellement. Une exécution ayant échoué ou ayant été annulée déclenche une erreur. L’exemple arrête d’interroger le service après 15 minutes ; cela ne **l’** annule pas l’exécution dans le cloud. Utilisez l’ID affiché pour la consulter dans le portail.

---

## Exécution

```bash
python lesson-3-agent-evals/agent-evals.py
```

Par défaut, l’exemple évalue la première requête d’exemple
(`"I'm new here! Has anyone worked at Microsoft here?"`). Deux autres requêtes d’exemple, pour l’apprentissage et la programmation,
sont incluses dans `run_evaluation_workflow()` — modifiez la `query` variable pour essayer des scénarios de routage
qui sollicitent davantage d’agents en une seule exécution.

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

Les évaluations vous indiquent *la qualité* des réponses ; l’ **observabilité** vous indique *ce qui s’est passé*
pour les produire. Le script d’évaluation utilise les ID de réponse stockés et n’active pas le traçage ; il ne nécessite pas non plus de ressource Application Insights. Pour l’activer, connectez Application Insights au projet, installez l’exportateur facultatif dans votre environnement virtuel, puis activez-le une seule fois dans `create_agents`, juste après la création de `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Servez-vous du traçage pour examiner un mauvais score : par exemple, l’agent chargé des employés a-t-il appelé la recherche de fichiers ? Désactivez l’enregistrement de contenu sensible lorsque vous travaillez avec de véritables données d’employés. L’ingestion et la conservation des données de télémétrie peuvent entraîner des frais.

---

## Des « exécutions » à la « qualité » : mise en pratique

- **Contrôle avant mise en production.** Exécutez des évaluations sur un ensemble fixe de requêtes représentatives avant de
  déployer une nouvelle invite ou un nouveau modèle. Comparez les scores à ceux de la version précédente : considérez toute baisse comme une
  régression.
- **Indicateur de qualité nocturne.** Planifiez l’évaluation afin de détecter les dérives causées par des changements de données ou de
  dépendances.
- **À combiner avec les tests de fumée.** Exécutez le test de fumée de la [Leçon 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  sur un point de terminaison déployé. Utilisez les évaluations selon un calendrier ou avant une mise en production pour approfondir le contrôle de qualité ; dans ce cours, aucun de ces contrôles en direct ne s’exécute automatiquement à chaque fusion.

---

## Remarque sur la compatibilité du SDK

L’exemple utilise le client OpenAI associé au projet ainsi que le contrat d’évaluation des [réponses stockées](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Suivez le parcours en conservant les dépendances épinglées du cours. Si une métrique propre à un outil ne renvoie aucun score, vérifiez si la réponse contenait effectivement un appel d’outil ou son résultat ; une réponse se limitant à un transfert ne constitue pas une réponse complète.

La bibliothèque cliente OpenAI peut émettre un avertissement de dépréciation concernant l’API Evals d’OpenAI. Cet exemple appelle **le point de terminaison de votre projet Foundry**, et non `api.openai.com`; consultez le guide Microsoft Foundry ci-dessus pour connaître le contrat du service Azure.

---

## Pour la suite

L’évaluation ne s’arrête pas au lancement. [La leçon 12](../lesson-12-production-monitoring/README.md) évalue le trafic en direct de façon continue, la [leçon 9](../lesson-9-agent-optimizer/README.md) utilise un jeu de données d’évaluation pour améliorer automatiquement un agent en (version préliminaire), et la [leçon 13](../lesson-13-agent-cicd/README.md) transforme les évaluations et les tests de fumée en contrôles de demandes de tirage.

---

## Ressources

- [Évaluer les modèles et applications d’IA générative (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Évaluateurs intégrés pour l’IA générative](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilité dans Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestration par transfert d’agent](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents d’invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec des agents d’invite (version préliminaire)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents alimentés par le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Présentation du traçage des agents et considérations relatives aux coûts](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->