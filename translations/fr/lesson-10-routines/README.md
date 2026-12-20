# Leçon 10 : Exécuter des agents selon un calendrier ou à la suite d’un événement avec des routines (aperçu)

> **Aperçu.** Les routines et l’extension `azd ai routine` sont en aperçu et peuvent changer. Cette leçon a été vérifiée par rapport à Microsoft Learn et au service en ligne le 10 décembre 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Jusqu’à présent, vous lanciez vous-même chaque exécution d’agent. Une **routine** indique à Microsoft Foundry d’invoquer un agent pour vous lorsqu’un déclencheur se produit : à une heure précise, selon un calendrier cron ou à la réception d’un événement. Dans cette leçon, vous créez un petit agent de « synthèse de réunion quotidienne », l’exécutez à l’aide d’une routine ponctuelle et d’une routine cron, examinez les exécutions et supprimez tout.

## Éléments validés

| Partie | État |
|------|--------|
| Tests hors ligne (`tests/test_routines.py`): schéma YAML, intervalle cron minimum, logique d’aide, commandes README, aucun identifiant | Réussite en local ; CI les exécute à chaque demande de tirage |
| Création de l’agent et des routines avec le SDK Python ; une routine ponctuelle et une routine `*/5` cron se sont chacune déclenchées et terminées ; `enable`, `disable`, `dispatch`, `list`, `delete` | Exécution en ligne le 10 décembre 2026 |
| `azd ai routine create --file`, `show`, `delete` | Exécution en ligne. `list` a renvoyé « No routines found » alors que des routines existaient ; utilisez le SDK `list` (voir [Dépannage](#troubleshooting)) |
| Lecture de la réponse de l’agent pour une exécution de routine | **Non vérifié.** L’enregistrement de l’exécution fournit un `response_id`, mais sa récupération depuis l’API Responses a renvoyé une erreur 404 lors de notre test |
| Déclencheurs d’événement (`github_issue`Teams `custom`) | **Non exécuté.** Ils nécessitent une connexion GitHub ou Teams ; ils sont décrits uniquement à partir de Learn |
| `azd ai routine update`, ainsi que `create` avec `--trigger/--at/--time-zone` indicateurs | **Non exécuté en ligne** |

## Objectifs pédagogiques

- Expliquer ce qu’est une routine et ce qu’elle n’est pas.
- Choisir un déclencheur (ponctuel, récurrent, événementiel) et respecter ses limites.
- Écrire une routine dans un fichier YAML ou la créer à partir de la ligne de commande ou de Python.
- Consulter l’historique des exécutions, suspendre une routine et la **supprimer** pour qu’elle cesse de consommer des jetons.

## Prérequis

- Leçons 1 à 2 (un agent à invite) et, pour le cas hébergé, [Leçon 4](../lesson-4-agentdeployment/README.md) et [Leçon 5](../lesson-5-hosted-agents-production/README.md).
- Un projet Microsoft Foundry avec un `gpt-5.1` déploiement, dans une [région prise en charge](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (à l’exception de UK West, Switzerland West, Japan West, UAE North et Norway East).
- Le rôle **Foundry User** ou un rôle supérieur (ou supérieur) sur le projet.
- Python 3.12+, Azure CLI (`az login`) et Azure Developer CLI (`azd`) avec l’extension routines : `azd ext install azure.ai.routines`.

> **Coût.** Une routine continue de se déclencher et chaque déclenchement exécute le modèle jusqu’à ce que vous la supprimiez. Supprimez chaque routine que vous créez. La section [Nettoyage](#clean-up) doit venir à l’esprit en premier, pas en dernier.

## 1. Qu’est-ce qu’une routine ?

Une routine est une règle enregistrée : **un déclencheur** plus **une action**. Lorsque le déclencheur se produit, Foundry appelle votre agent avec l’entrée que vous avez enregistrée. Une routine n’est pas :

| Ce n’est pas | Pourquoi |
|-----------|-----|
| Un appel [A2A](../lesson-7-multi-agent-a2a/README.md) d’agent | A2A correspond à un agent qui en appelle un autre pendant que vous attendez. Une routine n’a pas d’appelant : c’est la plateforme qui appelle, ultérieurement. |
| Une tâche CI ou un cron sur votre machine | Elle s’exécute dans Foundry, avec l’identité de l’agent, même lorsque votre ordinateur portable est éteint. |
| La propre boucle de l’agent hébergé | Un agent hébergé exécute votre code lorsqu’il est appelé. Une routine détermine *quand* l’appeler. L’outil de rappel réservé aux agents hébergés permet plutôt à un agent de planifier lui-même son exécution. |

### Déclencheurs

| Déclencheur `type` | Se déclenche | Limites |
|----------------|-------|--------|
| `schedule` | Avec une expression cron à 5 champs | Au moins 5 minutes entre les exécutions (le service rejette `*/2 * * * *`); `time_zone` obligatoire (nom IANA ou Windows) |
| `timer` | Une seule fois, à une heure au format ISO 8601 avec décalage UTC | Une seule exécution ; pas de répétition |
| `github_issue` | Lorsqu’un problème est ouvert ou fermé | Nécessite une connexion GitHub, un propriétaire, un dépôt et `issue_event` |
| `custom` (Teams) | À la réception d’un nouveau message dans un canal | Nécessite une connexion Teams et les détails du canal |

### Action, entrée et identité

- L’action est le `invoke_agent_responses_api` (protocole Responses) ou `invoke_agent_invocations_api`. Nommez la cible avec exactement l’un de ces champs : `agent_name` ou `agent_endpoint_id`. Les agents à invite et hébergés fonctionnent ; les agents de flux de travail ne fonctionnent pas.
- `input` correspond à ce que reçoit l’agent. Pour les déclencheurs d’événement, la charge utile de l’événement la remplace.
- Par défaut, la routine s’exécute avec l’identité de l’ **agent**. `authorization.identity: creator` l’exécute avec votre identité, mais vous ne pouvez définir cette option qu’à la création de la routine.
- Les échecs de distribution font l’objet de nouvelles tentatives (jusqu’à 5 tentatives). Une exécution est marquée comme terminée lorsque le point de terminaison de l’agent accepte l’appel avec un état 2xx, et non lorsque l’agent a terminé son travail.

### Fichier YAML ou ligne de commande ?

| Utilisez | Quand |
|-----|------|
| Un fichier YAML (`--file`, ou `manage_routines.py create FILE`) | Vérifiable, reproductible, à placer dans le contrôle de code source |
| Indicateurs (`azd ai routine create --trigger ...`) | Une expérience rapide |

**Les noms de champs diffèrent selon l’outil.** Les fichiers dans [`routines/`](../../../lesson-10-routines/routines) utilisent les noms en camelCase `azd` attend (`cronExpression`, `timeZone`, `agentName`). `azd` rejeté snake_case en `--file` lors de notre test. L’API REST et le SDK Python utilisent snake_case (`cron_expression`), donc `manage_routines.py` effectue la conversion pour vous.

## 2. Créer l’agent cible

L’agent d’exemple ne contient que des instructions : il transforme quelques notes en une synthèse de réunion quotidienne en trois puces. Définissez le point de terminaison, puis créez-le.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Prévisualiser une routine sans l’envoyer

`--dry-run` valide le fichier (intervalle cron minimum, fuseau horaire, un déclencheur, un champ d’agent) et affiche le corps de la requête SDK. Rien n’est créé.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Exécuter une fois, dans cinq minutes

`--run-in-minutes` remplace la date fictive du fichier par « maintenant plus N minutes » en UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Juste après la création, `runs` affiche déjà une exécution, `Running` en phase `queued`. Relancez la vérification après l’heure prévue : elle devient `Finished` / `completed`, avec `attempt_source` `timer_delivery`, un `response_id` et un `task_id`. Lors de notre test, l’exécution s’est terminée environ une seconde après l’heure de son déclenchement.

Déclenchez une routine à la demande avec `dispatch`; l’entrée ne s’applique qu’à cette exécution :

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Exécuter selon un calendrier, puis suspendre la routine

Créez la routine des jours de semaine, répertoriez-la, puis désactivez-la et réactivez-la. Une routine désactivée ne se déclenche jamais.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Les deux `*.disabled.yaml` fichiers présentent des routines créées avec `enabled: false`: un bilan du vendredi et une autre utilisant `authorization.identity: creator`. Créez-les désactivées, consultez-les avec `show`, et activez-les uniquement si vous le souhaitez.

## 6. La même chose avec `azd`

`azd` lit les mêmes fichiers. Les commandes nécessitent un point de terminaison de projet (`-p`, ou `azd ai project set`) et une session authentifiée `az` . Sur une machine lente, le premier appel peut échouer avec une erreur d’authentification jusqu’à la mise en cache du jeton Azure CLI ; exécutez `az account get-access-token` une fois, puis réessayez.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Les indicateurs servent aux expériences rapides, par exemple `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Le type de déclencheur, le type d’action et l’identité de distribution ne peuvent être définis qu’à la création ; `update` modifie le reste. Exécutez `azd ai routine create --help` pour obtenir la liste complète.

## Nettoyage

Supprimez **d’abord les routines, puis l’agent**. Une routine laissée en place continue de se déclencher pour un agent qui n’existe plus, ou continue de consommer des jetons si l’agent existe. Les noms qui n’ont jamais été créés renvoient simplement « not found ».

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` ne devrait afficher aucun de vos éléments avant que vous supprimiez l’agent.

## Tester les éléments hors ligne

À partir de la racine du dépôt : `python -m unittest discover -v -s tests -p test_routines.py`. Aucun accès à Azure n’est nécessaire.

## Dépannage

| Symptôme | Cause et solution |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervalle cron inférieur à 5 minutes. Utilisez `*/5` ou un intervalle plus long. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Vous avez indiqué un `azd` fichier à la commande snake_case de création. Utilisez camelCase ou créez-le avec `manage_routines.py`. |
| `azd` échoue avec `AzureDeveloperCLICredential: exit status 1` | Récupération lente du `az` jeton. Exécutez `az account get-access-token` une fois, puis réessayez. |
| `azd ai routine list` affiche « No routines found » | Observé en 1.0.0 alors que le service contenait des routines. Utilisez `python manage_routines.py list`. |
| Une routine ponctuelle ne se déclenche jamais | `at` est dans le passé, n’a pas de décalage UTC ou la routine est désactivée. |
| Erreur 404 lors de la récupération de l’ `response_id` | observée lors de notre test ; lisez plutôt l’enregistrement de l’exécution depuis `runs` . |
| Erreur d’autorisation | Vous devez avoir le rôle Foundry User ou un rôle supérieur sur le projet. |

## Étapes suivantes

- Surveillez les exécutions des routines, les coûts et les échecs dans [Leçon 12 : Surveillance en production](../lesson-12-production-monitoring/README.md).
- Comparez avec les appels d’agent à agent dans [Leçon 7 : A2A](../lesson-7-multi-agent-a2a/README.md).

## Sources

- [Exécuter des agents avec des routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Outil de rappel pour les agents hébergés (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->