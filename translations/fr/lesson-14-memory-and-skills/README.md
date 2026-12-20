# Leçon 14 : Mémoire à long terme et compétences réutilisables pour les agents Foundry (aperçu)

> **Statut : aperçu. Vérifié le 10 décembre 2026.** Les banques de mémoire, l’outil de recherche de mémoire, les compétences Foundry
> et le harnais Microsoft Copilot sont tous des fonctionnalités en aperçu. Les noms, les limites et les régions peuvent
> changer. Consultez les [Conditions d’utilisation supplémentaires pour les versions préliminaires de Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Ce que vous apprendrez

- Comment une **banque de mémoire** conserve des informations sur un utilisateur d’une conversation à l’autre, et en quoi cela diffère du
  stockage des conversations dans la [Leçon 5](../lesson-5-hosted-agents-production/README.md).
- Comment définir une portée de mémoire par utilisateur, l’associer à un agent avec l’outil de recherche de mémoire et supprimer les
  mémoires d’un utilisateur.
- Comment créer une **compétence** (un `SKILL.md` package)versionné, publier la version 2 et associer une version
  spécifique à un agent.
- En quoi les compétences diffèrent des outils et des serveurs MCP que vous avez gouvernés dans la [Leçon 6](../lesson-6-toolbox/README.md).

## Prérequis

| Nécessaire | Détail |
|------|--------|
| Projet Foundry | Projet Microsoft Foundry dans une région prenant en charge la mémoire (et le harnais Copilot pour l’étape d’association de la compétence). Consultez les pages Learn dans [Sources](#sources). |
| Rôle | Utilisateur Foundry sur le projet |
| Modèle de conversation | Un `gpt-5.1` déploiement (`FOUNDRY_MODEL`) |
| Modèle d’incorporation | Un déploiement d’incorporation dans le même projet (`MEMORY_EMBEDDING_MODEL`). L’exemple Learn utilise `text-embedding-3-small`. Consultez le calendrier de retrait des modèles avant de faire votre choix. |
| Outils | Python 3.12+, Azure CLI avec une session ouverte (`az login`), `azd` 1.40.2 ou version ultérieure avec l’extension `azure.ai.skills` 1.0.1 |
| Packages | `pip install -r requirements.txt` (utilise `azure-ai-projects` 2.11.0) |
| Coût | Le déploiement d’incorporation, les appels de modèle et l’extraction de mémoire sont facturés. Limitez la capacité et nettoyez les ressources à la fin. |

## 1. Concepts

### Mémoire et historique des conversations

| | Stockage des conversations (Leçon 5) | Banque de mémoire (cette leçon, aperçu) | Historique que vous stockez vous-même |
|---|---|---|---|
| Contient | Chaque échange d’une conversation | Des faits résumés sur l’utilisateur, des résumés et des instructions apprises | Tout ce que vous concevez |
| Durée de vie | Une conversation | Toutes les conversations, indexées par un `scope` | Jusqu’à sa suppression |
| Extraction | Aucune (relecture) | Effectuée automatiquement par un modèle de conversation, puis incorporée pour la recherche | Vous l’écrivez |
| Nécessite | Un ID de conversation | Un modèle de conversation, un modèle d’incorporation, une portée par utilisateur | Une base de données et du code de récupération |
| Suppression | Supprimer la conversation | `delete_scope` pour un utilisateur, ou supprimer la banque | Votre code |

Utilisez la mémoire pour les faits que l’agent a *appris* au sujet d’une personne. Utilisez Foundry IQ ou AI Search pour les informations d’entreprise sélectionnées
et la recherche de fichiers pour les propres documents de l’utilisateur.

### Compétences, outils et MCP

| | Outil ou serveur MCP ([Leçon 6](../lesson-6-toolbox/README.md)) | Compétence (cette leçon, aperçu) |
|---|---|---|
| Description | Un point de terminaison appelable qui *effectue* une tâche | Un dossier contenant un `SKILL.md` qui indique au modèle *comment* effectuer une tâche |
| Gestion des versions | Versions de la boîte à outils | Versions de compétences immuables et valeur par défaut modifiable |
| Exécute du code | Oui, sur le serveur | Non, ce sont des instructions (et éventuellement des fichiers de référence) |

Une compétence peut être épinglée sur un agent d’invite qui utilise le harnais Microsoft Copilot (aperçu), associée à
une boîte à outils ou téléchargée dans un projet d’agent.

## 2. Mémoire

### Créer le déploiement d’incorporation

Une banque de mémoire nécessite un déploiement d’incorporation. Créez-en un dans votre compte Foundry (les déploiements résident dans
le compte, et non l’abonnement). Une capacité de 1 suffit pour cette leçon. Si `Standard` n’est pas proposé
dans votre région, utilisez `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Définir l’environnement

Copiez `.env.example`, renseignez les valeurs et exportez-les. Exemple pour une session :

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Créer la banque et l’agent, puis exécuter la démonstration

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` crée la banque de mémoire (`MemoryStoreDefaultDefinition` avec vos modèles de conversation et d’incorporation,
le profil utilisateur et le résumé de conversation activés) ainsi qu’un agent d’invite avec `MemorySearchPreviewTool`. La portée de l’outil est
définie par `{{$userId}}`, que Foundry renseigne à partir de l’en-tête `x-memory-user-id` que vous envoyez à chaque appel.

`demo` exécute trois conversations :

1. Alice indique qu’elle est végétarienne, qu’elle aime le café torréfié foncé et qu’elle travaille avec Python.
2. Le script attend **une fois** (70 s par défaut) car l’extraction est asynchrone et soumise à une temporisation anti-rebond
   `update_delay`.
3. Une toute nouvelle conversation avec Alice demande quoi commander. L’agent se souvient des informations la concernant.
4. Une nouvelle conversation avec Bob pose la même question. L’agent ne sait rien à son sujet.

Résultat observé (abrégé):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Inspecter et supprimer les mémoires d’un utilisateur

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Les cinq éléments comprenaient des faits de profil, un résumé de conversation et deux éléments *procéduraux* éléments (d’
instructions). La mémoire procédurale est activée par défaut ; attendez-vous donc à obtenir davantage que les faits que vous avez saisis.

### Confidentialité et sécurité

- Les banques de mémoire stockent des données personnelles. Indiquez aux utilisateurs ce qui est conservé et donnez-leur un moyen de le supprimer
  (`delete_scope` par utilisateur ; la suppression de la banque est irréversible).
- Utilisez `user_profile_details` pour exclure les données sensibles, et `default_ttl_seconds` (définissez)
  une expiration automatique à la création.
- La mémoire peut être empoisonnée par injection d’invite. Utilisez Content Safety et effectuez des tests adversariaux.
- Limites : 100 portées par banque et 10 000 mémoires par portée. Non pris en charge avec un réseau virtuel.

## 3. Compétences

Les deux versions de compétence de ce dossier sont `skills/dev-onboarding/v1` et `v2`. La version 2 ajoute une étape
obligatoire de formation à la sécurité. Chaque dossier contient des `SKILL.md` avec `name` et `description` des métadonnées
d’en-tête (tous deux sans guillemets ; le nom ne comporte que des lettres minuscules, des chiffres et des traits d’union, avec un maximum de 64 caractères).

### Avec azd

Le groupe de commandes est au `azd ai skill` (singulier). Les métadonnées d’en-tête `name` doivent correspondre au nom de la compétence ;
utilisez donc une copie du dossier dont le nom `name` correspond à la compétence que vous créez.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` ne modifie jamais une version existante ; cette commande crée la suivante. `--set-default-version` définit la
valeur par défaut pour permettre le retour arrière.

### Avec le SDK

`manage_skill.py` utilise `project.beta.skills`. Il compresse le dossier (avec `SKILL.md` à la racine de l’archive
dossier), vérifie le nom et le téléverse.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Le téléversement d’une version en a également fait la version par défaut ; exécutez donc `default` pour revenir à la version précédente.

### Associer à un agent et poser une question

L’association nécessite une région et un projet prenant en charge le harnais Microsoft Copilot (aperçu). Épinglez une
version afin que l’agent ne change pas lorsque la version par défaut change :

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

La réponse a suivi la liste de vérification de la compétence, y compris l’étape de sécurité de la version 2. Les agents du harnais sont
accessibles uniquement via leur propre point de terminaison d’agent et nécessitent une conversation à chaque appel, ce que
`ask` gère.

## 4. Nettoyage

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Supprimez l’agent de compétence avec l’API des agents (`force`), puis supprimez le déploiement d’incorporation :

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Résolution des problèmes

| Symptôme | Solution |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Utilisez `--sku-name GlobalStandard`. |
| La deuxième session d’Alice ne se souvient de rien | L’extraction est asynchrone. Attendez plus longtemps que `MEMORY_UPDATE_DELAY`ou augmentez `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` Échec avec une erreur d’authentification | azd utilise sa propre connexion : exécutez `azd auth login`. Le script SDK utilise `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Utilisez `get_openai_client(agent_name=...)` comme `manage_skill.py ask` également. |
| `conversation parameter is required` | Créez d’abord une conversation et transmettez son ID. |
| Téléversement de la compétence refusé | Sans guillemets `name` et `description`, le nom correspond au nom de la compétence, 512 fichiers au maximum. |

## Éléments vérifiés

**En direct (10 décembre 2026, projet temporaire, centre-nord des États-Unis):** création du déploiement d’incorporation,
de la banque de mémoire et de l’agent ; rappel entre conversations pour un utilisateur et isolation pour un autre ;
`search_memories`, `delete_scope`, suppression de la banque et de l’agent ; création d’une compétence SDK, deuxième version, liste des
versions, changement de version par défaut, association à un agent du harnais Copilot, une `ask`, et suppression du déploiement d’
incorporation.

**Non vérifié en direct:** les `azd ai skill` commandes (l’authentification azd a échoué dans l’environnement de test
; elles ont donc uniquement été vérifiées hors ligne à l’aide de l’aide de l’interface de ligne de commande), `azd ai skill download`, ainsi que
l’association d’une compétence à une boîte à outils.

**Hors ligne:** `tests/test_memory_and_skills.py` vérifie les métadonnées d’en-tête et les versions de la compétence, les commandes du fichier README
et les fonctions d’assistance de l’exemple, sans réseau.

## Sources

- [Mémoire dans Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Créer et utiliser une mémoire](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Compétences](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Utiliser des outils et des compétences avec le harnais Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Calendrier de retrait des modèles](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format Agent Skills](https://agentskills.io)

## Étapes suivantes

Retournez à la [Leçon 5](../lesson-5-hosted-agents-production/README.md) pour le stockage des conversations, ou
à la [Leçon 6](../lesson-6-toolbox/README.md) pour gouverner les outils et associer des compétences à une boîte à outils.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->