# Leçon 12 : Surveiller les agents en production (traçage, KQL, évaluation continue)

> **État:** vérifié le 10 décembre 2026. Le traçage côté serveur est généralement disponible ; le traçage côté client
> le traçage, l’évaluation continue et les alertes d’évaluation sont en **(préversion)**. Les étapes exécutées
> sur un projet Microsoft Foundry réel sont indiquées dans **Éléments validés**.

[La leçon 3](../lesson-3-agent-evals/README.md) vous a appris à évaluer un agent avant son lancement et
a présenté l’observabilité. Cette leçon porte sur l’ **après le lancement**: vous découvrez ce que vivent les utilisateurs réels,
la rapidité et le coût, et si la qualité diminue, sans avoir à lire les journaux manuellement.

## Ce que vous allez apprendre

- Connecter une ressource **Application Insights** basée sur un espace de travail à un projet Foundry, afin que chaque exécution d’agent génère des traces.
- Ajouter le **traçage côté client** (en préversion) pour que votre propre code et l’exécution de l’agent partagent le même ID de trace.
- Interroger les données de télémétrie avec **KQL**: pour consulter les exécutions récentes, les percentiles de latence, le taux d’erreur, l’utilisation des jetons et les coûts.
- Associer une **règle d’évaluation continue** (en préversion) pour qu’un échantillon des réponses en production soit noté automatiquement, puis consulter les scores.
- Savoir ce que `azd ai agent monitor` fait (pour les agents hébergés uniquement) et comprendre le rôle des alertes.

## Prérequis

- Leçons 1 à 3 terminées ; un projet Microsoft Foundry avec un `gpt-5.1` déploiement ; `az login` terminé.
- Python 3.12+ et `pip install -r requirements.txt` à la racine du dépôt, ainsi que
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- les droits nécessaires pour créer une ressource Application Insights et un espace de travail Log Analytics, **Log Analytics Reader**
  sur ceux-ci pour exécuter des requêtes, et **Foundry User** pour l’identité managée du projet (requise par les règles d’évaluation).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` et renseignez les espaces réservés.

## 1. Connecter Application Insights au projet

Créez un espace de travail Log Analytics et une ressource Application Insights basée sur cet espace, puis connectez-les :
dans le portail Foundry, choisissez **Exploitation > Administration** (ou **Créer > Agents > Traces**) puis **Connecter** une ressource
Application Insights. Les traces côté serveur des agents d’invite et des agents hébergés sont ensuite envoyées automatiquement ;
vous n’avez pas à ajouter de code.

Le portail effectue cette opération en un clic. Pour l’automatiser par script, créez les ressources avec `az`, puis ajoutez une connexion de projet
de catégorie `AppInsights` (la connexion est un enfant du projet dans ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Placez la chaîne de connexion dans `.env` en tant que `APPLICATIONINSIGHTS_CONNECTION_STRING` et l’ID ARM du composant en tant que
`APPINSIGHTS_RESOURCE_ID`. La création de la ressource App Insights crée également une règle d’alerte *Failure Anomalies* de détection intelligente
dans votre groupe de ressources ; pensez à la supprimer dans [Nettoyage](#clean-up).

## 2. Créer l’agent et émettre des traces

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (le traçage côté client, **en préversion**) configure l’exportateur Azure Monitor, pose trois
questions via le point de terminaison Responses du projet et affiche un **ID de trace**. Les requêtes doivent passer par le
point de terminaison du projet avec un `agent_reference`, sinon l’évaluation continue ne peut pas les détecter.
Les invites et les réponses ne sont **pas** enregistrées, sauf si vous transmettez `--record-content`; utilisez cette option uniquement en développement.
`--entra-auth` exporte les données avec votre identité Entra plutôt qu’avec la clé de chaîne de connexion (non vérifié en conditions réelles).

La télémétrie met quelques minutes à apparaître dans Application Insights. Attendez une fois, puis exécutez une requête. Juste après avoir
connecté Application Insights, le service peut mettre plusieurs minutes à commencer à y acheminer les étendues côté serveur :
lors de la vérification en conditions réelles, les trois premières exécutions lancées juste après la connexion n’ont produit que des étendues côté client, tandis que
les exécutions lancées plus tard ont produit les deux. Si les étendues côté serveur sont absentes, posez d’autres questions après une courte attente.

## 3. Interroger les données de télémétrie avec KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Les prix ci-dessus sont des espaces réservés ; utilisez les tarifs actuels de la page des tarifs Foundry.
Les étendues de l’agent sont enregistrées dans la `dependencies` table. Voici les champs utilisés par les requêtes, tous observés lors d’une exécution réelle :

| Champ dans `customDimensions` | Signification |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Agent et version à l’origine de l’étendue |
| `gen_ai.request.model`, `gen_ai.response.model` | Modèle demandé et modèle ayant répondu (la réponse comporte un suffixe de date) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Jetons par appel de modèle, sur les `chat` étendues |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Associer une trace à une conversation ou à une réponse |

Deux choses surprennent souvent :

- **Chaque exécution apparaît deux fois.** Le service émet `invoke_agent <name>:<version>` et, avec le traçage côté client,
  votre processus émet `invoke_agent <name>`. L’étendue du service comporte `gen_ai.agent.version`; les requêtes sur les exécutions, le volume et les
  erreurs ne conservent que celle-ci, afin que chaque exécution ne soit comptée qu’une seule fois.
- **Les noms des modèles comportent un suffixe de date** (par exemple `gpt-5.1-2025-11-13`), regroupez donc par modèle et non par nom de déploiement.

Observé lors de l’exécution réelle (3 questions): `chat` p50 d’environ 1,7 s, service `invoke_agent` p50 d’environ 2,5 s, et
266 jetons d’entrée plus 505 jetons de sortie. La requête sur les erreurs n’a renvoyé aucune ligne, car rien n’a échoué. Les requêtes sur les échecs d’appels d’outils
Les requêtes sur les échecs (`execute_tool`) s’écrivent de la même manière, mais elles n’ont **pas été vérifiées en conditions réelles**: l’agent de démonstration n’a aucun outil.

## 4. Noter le trafic en production avec l’évaluation continue (en préversion)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

La règle se déclenche sur `responseCompleted`, échantillonne un pourcentage des réponses (`--sampling-rate`) et plafonne les coûts avec
`--max-hourly-runs` (la valeur par défaut du service est de 100 exécutions par heure). Chaque réponse échantillonnée devient une exécution d’évaluation
notée par les évaluateurs (par défaut : pertinence, respect de la tâche, violence). Utilisez un faible taux d’échantillonnage dans le
trafic. Une `scheduled` variante (`--interval-hours`, `--max-traces`) note les traces récentes selon une périodicité ; elle est en
**préversion** et n’a **pas été vérifiée en conditions réelles**.

Résultat en conditions réelles : trois réponses ont produit trois exécutions terminées. La requête hors sujet que l’agent a correctement
refusée a obtenu 1,0 en pertinence et n’a pas atteint ce seuil. Cela rappelle qu’il faut examiner les échecs avant d’agir en conséquence :
un refus peut être le comportement approprié.

**Quelle API ??** Le cours utilise `openai_client.evals.create` ainsi que `project_client.evaluation_rules.create_or_update`
car c’est ce que documente actuellement la page Learn sur l’évaluation continue. Le SDK OpenAI affiche un message
`DeprecationWarning` indiquant que l’API Evals est obsolète, et Learn ne la mentionne pas. Vérifiez de nouveau la page
avant de vous appuyer dessus ; cette leçon ne propose pas de remplacement au hasard.

## 5. Surveiller les journaux en direct avec `azd ai agent monitor`

Pour un agent **hébergé** des (leçons 4, 5 et 8) vous pouvez diffuser les journaux du conteneur :

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Cela ne fonctionne pas pour l’agent d’invite de cette leçon. Les indicateurs ont été vérifiés avec `azd ai agent monitor
--help` (azd agents 1.3.1) mais la commande n’a pas été **vérifiée en conditions réelles**.

## 6. Alertes et tableau de bord (pour la suite)

Non vérifié en conditions réelles, sauf que la création d’Application Insights crée également une règle d’alerte *Failure Anomalies* .
L’onglet **Créer > Agents > Surveillance** de Foundry affiche les évaluations récurrentes, les tests d’intrusion planifiés (en préversion)
et les alertes d’évaluation (en préversion). Les règles d’alerte Azure Monitor basées sur vos propres requêtes KQL (par exemple un taux d’erreur supérieur à
un seuil) constituent l’étape suivante ; créez-les à partir des requêtes de la section `kql_queries.py`.

## Éléments validés

Validé le 10 décembre 2026 avec azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 et openai 3.63.0, sur un projet réel :
création des ressources, connexion du projet, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` et `errors` avec le filtre final sur `gen_ai.agent.version`, vérifié
par rapport au comptage brut des deux types d’étendues ; `trace`, `latency` et `tokens` lors d’une exécution précédente),
`create_evaluation_rule.py` (évaluateurs, continuous, list, results, pause, resume, delete) et nettoyage.
La requête `errors` n’a renvoyé aucune ligne, car rien n’a échoué ; le chemin d’échec n’a donc pas été testé en conditions réelles.
**Non vérifié en conditions réelles:** la règle planifiée, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
les requêtes sur les échecs d’appels d’outils, les règles d’alerte et les vues du portail. Les tests hors ligne dans
`tests/test_production_monitoring.py` ne nécessitent pas de connexion réseau.

## Nettoyage

Supprimez les éléments dans cet ordre. Commencez par les règles planifiées pour interrompre leur facturation :

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Dépannage

| Symptôme | Solution |
|---|---|
| Les requêtes ne renvoient aucune ligne | Attendez quelques minutes après l’exécution ; vérifiez la plage temporelle et `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Machine lente ; définissez `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Les exécutions d’évaluation échouent | Appelez l’agent via le point de terminaison Responses du projet avec un `agent_reference`. |
| L’autorisation de la règle d’évaluation est refusée | Accordez à l’identité managée du projet le rôle **Foundry User** sur la ressource Foundry. |
| La requête est interdite | Ajoutez **Log Analytics Reader** (et Privileged Monitoring Data Reader pour les tables protégées). |
| Erreur HTTP 429 de l’API de requête | L’assistant réessaie après une attente progressive ; réduisez la fenêtre. |
| Les décomptes semblent doublés | Vous comptez les étendues client et service ; appliquez un filtre sur `gen_ai.agent.version`. |

## Sources

- [Configurer le traçage des agents Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Traçage côté client (en préversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Évaluation continue et planifiée (en préversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Tableau de bord de surveillance des agents](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Étapes suivantes

- Utilisez ces signaux pour améliorer l’agent dans la [leçon 9](../../../lesson-9-agent-optimizer).
- Conditionnez les mises en production aux évaluations et déployez en toute sécurité dans la [leçon 13](../../../lesson-13-agent-cicd).
- Planifiez des exécutions récurrentes ou déclenchées par événement avec la [leçon 10 : routines](../lesson-10-routines/README.md) (en préversion).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->