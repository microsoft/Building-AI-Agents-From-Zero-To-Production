# Leçon 12 : Surveiller les agents en production (traçage, KQL, évaluation continue)

> **État:** vérifié le 10 décembre 2026. Le traçage côté serveur est généralement disponible ; le traçage côté client
> le traçage, l’évaluation continue et les alertes d’évaluation sont en **(préversion)**. Les étapes exécutées
> sur un projet Microsoft Foundry actif sont indiquées dans **Éléments validés**.

[La leçon 3](../lesson-3-agent-evals/README.md) vous a appris à évaluer un agent avant son lancement et
a présenté l’observabilité. Cette leçon porte sur l’ **après le lancement**: vous découvrez ce que vivent les utilisateurs réels,
la rapidité et le coût, ainsi que les éventuelles dérives de qualité, sans avoir à lire les journaux manuellement.

## Ce que vous allez apprendre

- Connecter une ressource **Application Insights** basée sur un espace de travail à un projet Foundry pour tracer chaque exécution d’agent.
- Ajouter le **traçage côté client** (en préversion) afin que votre propre code et l’exécution de l’agent partagent le même ID de trace.
- Interroger les données de télémétrie avec **KQL**: pour obtenir les exécutions récentes, les percentiles de latence, le taux d’erreur, l’utilisation des jetons et le coût.
- Associer une **règle d’évaluation continue** (en préversion) pour noter automatiquement un échantillon de réponses en production, puis consulter les notes.
- Savoir ce que `azd ai agent monitor` fait (pour les agents hébergés uniquement) et savoir où interviennent les alertes.

## Prérequis

- Leçons 1 à 3 terminées ; un projet Microsoft Foundry avec un `gpt-5.1` déploiement ; `az login` terminé.
- Python 3.12 ou version ultérieure et `pip install -r requirements.txt` à la racine du dépôt, ainsi que
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Des droits permettant de créer une ressource Application Insights et un espace de travail Log Analytics, **Lecteur Log Analytics**
  sur ces ressources pour exécuter des requêtes, et **Utilisateur Foundry** pour l’identité managée du projet (requise par les règles d’évaluation).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` et renseignez les espaces réservés.

## 1. Connecter Application Insights au projet

Créez un espace de travail Log Analytics et une ressource Application Insights basée sur cet espace, puis connectez-les :
dans le portail Foundry, choisissez **Exploitation > Administration** (ou **Générer > Agents > Traces**) puis **Connecter** une ressource
Application Insights. Les traces côté serveur des agents d’invite et des agents hébergés sont alors acheminées automatiquement ;
vous n’avez aucun code à ajouter.

Le portail effectue cette opération en un clic. Pour la réaliser avec un script, créez les ressources avec `az`, puis ajoutez une connexion au projet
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
`APPINSIGHTS_RESOURCE_ID`. La création de la ressource App Insights crée également une règle d’alerte *Anomalies de défaillance* de détection intelligente
dans votre groupe de ressources ; pensez-y lors du [Nettoyage](#clean-up).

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
questions via le point de terminaison Responses du projet et affiche un **ID de trace**. Les requêtes doivent passer par le point de terminaison du
projet avec un `agent_reference`, sinon l’évaluation continue ne peut pas les détecter.
Les invites et les réponses ne sont **pas** enregistrées à moins que vous ne transmettiez `--record-content`; utilisez cette option uniquement en développement.
`--entra-auth` effectue les exportations avec votre identité Entra plutôt qu’avec la clé de chaîne de connexion (non vérifié en production).

Les données de télémétrie mettent quelques minutes à apparaître dans Application Insights. Attendez une fois, puis lancez une requête. Juste après avoir
connecté Application Insights, le service peut mettre plusieurs minutes à commencer à y acheminer les intervalles côté serveur :
lors de la vérification en production, les trois premières exécutions lancées juste après la connexion n’ont produit que des intervalles côté client, tandis que les
exécutions lancées plus tard ont produit les deux types. Si les intervalles côté serveur sont absents, posez d’autres questions après une courte attente.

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

Les prix ci-dessus sont des espaces réservés ; utilisez les tarifs à jour de la page des tarifs Foundry.
Les intervalles de l’agent sont enregistrés dans la table `dependencies` . Voici les champs utilisés par les requêtes, tous observés lors d’une exécution en production :

| Champ dans `customDimensions` | Signification |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Agent et version à l’origine de l’intervalle |
| `gen_ai.request.model`, `gen_ai.response.model` | Modèle demandé et modèle ayant répondu (la réponse comporte un suffixe de date) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Jetons par appel de modèle, sur les intervalles `chat` d’agent |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Associer une trace à une conversation ou à une réponse |

Deux choses surprennent souvent :

- **Chaque exécution apparaît deux fois..** Le service émet `invoke_agent <name>:<version>` et, avec le traçage côté client,
  votre processus émet `invoke_agent <name>`. L’intervalle du service comporte `gen_ai.agent.version`; les requêtes d’exécution, de volume et d’
  erreur ne conservent que celui-là, afin que chaque exécution ne soit comptée qu’une fois.
- **Les noms des modèles comportent un suffixe de date** (par exemple `gpt-5.1-2025-11-13`), donc regroupez par modèle, et non par nom de déploiement.

Observé lors de l’exécution en production : (3 questions): `chat` p50 d’environ 1,7 s, service `invoke_agent` p50 d’environ 2,5 s, et
266 jetons d’entrée et 505 jetons de sortie. La requête d’erreur n’a renvoyé aucune ligne, car aucune erreur ne s’est produite. Les requêtes d’échec d’appel d’outil
sont rédigées (`execute_tool`) de la même manière, mais n’ont pas été **vérifiées en production**: l’agent de démonstration n’utilise aucun outil.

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

La règle se déclenche sur `responseCompleted`, échantillonne un pourcentage des réponses (`--sampling-rate`) et limite le coût avec
`--max-hourly-runs` (la valeur par défaut du service est de 100 exécutions par heure). Chaque réponse échantillonnée devient une exécution d’évaluation
notée par les évaluateurs (par défaut : pertinence, respect de la tâche, violence). Utilisez un faible taux d’échantillonnage dans le
trafic réel. Une variante `scheduled` note (`--interval-hours`, `--max-traces`) les traces récentes selon une minuterie ; cette fonctionnalité est en
**préversion** et n’a **pas été vérifiée en production**.

Résultat en production : trois réponses ont généré trois exécutions terminées. La demande hors sujet que l’agent a correctement
refusée a obtenu 1,0 en pertinence et n’a pas atteint ce seuil. Cela rappelle qu’il faut lire les échecs avant d’agir en conséquence :
un refus peut être le bon comportement.

**Quelle API?** Le cours utilise `openai_client.evals.create` avec `project_client.evaluation_rules.create_or_update`
car c’est ce que documente actuellement la page Learn sur l’évaluation continue. Le SDK OpenAI affiche un
`DeprecationWarning` indiquant que l’API Evals est obsolète, et Learn n’en fait pas mention. Consultez de nouveau la page
avant de vous appuyer dessus ; cette leçon ne spécule pas sur une solution de remplacement.

## 5. Surveiller les journaux en direct avec `azd ai agent monitor`

Pour un agent **hébergé** des (leçons 4, 5 et 8,) vous pouvez diffuser les journaux du conteneur :

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Cela ne fonctionne pas pour l’agent d’invite de cette leçon. Les indicateurs ont été vérifiés avec `azd ai agent monitor
--help` (azd agents 1.3.1) mais la commande n’a pas été **vérifiée en production**.

## 6. Alertes et tableau de bord (pour la suite)

Non vérifié en production, sauf que la création d’Application Insights crée également une règle d’alerte *Anomalies de défaillance* .
L’onglet **Générer > Agents > Surveiller** de Foundry affiche les évaluations récurrentes, les tests d’intrusion planifiés (en préversion)
et les alertes d’évaluation (en préversion). Les règles d’alerte Azure Monitor basées sur vos propres requêtes KQL (par exemple un taux d’erreur supérieur à
un seuil) constituent l’étape suivante ; créez-les à partir des requêtes de la section `kql_queries.py`.

## Éléments validés

Validé le 10 décembre 2026 avec azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 et openai 3.63.0, sur un projet en production :
création des ressources, connexion au projet, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` et `errors` avec le filtre final sur `gen_ai.agent.version`, vérifié
par rapport au décompte brut des deux types d’intervalles ; `trace`, `latency` et `tokens` lors d’une exécution antérieure),
`create_evaluation_rule.py` (évaluateurs, continuous, list, results, pause, resume, delete) et nettoyage.
La requête `errors` n’a renvoyé aucune ligne, car aucune erreur ne s’est produite ; le scénario d’échec n’a donc pas été testé en production.
**Non vérifié en production:** la règle planifiée, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
les requêtes d’échec d’appel d’outil, les règles d’alerte et les vues du portail. Les tests hors ligne de
`tests/test_production_monitoring.py` ne nécessitent pas de connexion réseau.

## Nettoyage

Supprimez les éléments dans cet ordre. Commencez par les règles planifiées afin d’arrêter leur facturation :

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
| Les requêtes ne renvoient aucune ligne | Attendez quelques minutes après l’exécution ; vérifiez la période et `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Machine lente ; définissez `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Les exécutions d’évaluation échouent | Appelez l’agent via le point de terminaison Responses du projet avec un `agent_reference`. |
| La règle d’évaluation est refusée | Attribuez à l’identité managée du projet le rôle **Utilisateur Foundry** sur la ressource Foundry. |
| La requête est interdite | Ajoutez le rôle **Lecteur Log Analytics** (et Lecteur des données de surveillance privilégiée pour les tables protégées). |
| Erreur HTTP 429 de l’API de requête | L’utilitaire réessaie après un délai d’attente ; réduisez la période. |
| Les décomptes semblent doublés | Vous comptez les intervalles côté client et côté service ; filtrez sur `gen_ai.agent.version`. |

## Sources

- [Configurer le traçage des agents Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Traçage côté client (en préversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Évaluation continue et planifiée (en préversion)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Tableau de bord de surveillance des agents](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Étapes suivantes

- Utilisez ces indicateurs pour améliorer l’agent dans la [leçon 9](../../../lesson-9-agent-optimizer).
- Conditionnez les mises en production aux évaluations et déployez en toute sécurité dans la [leçon 13](../../../lesson-13-agent-cicd).
- Planifiez des exécutions récurrentes ou déclenchées par des événements avec la [leçon 10 : routines](../lesson-10-routines/README.md) (en préversion).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->