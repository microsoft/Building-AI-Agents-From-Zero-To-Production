# Exécuter la même tâche d’intégration avec deux environnements d’exécution de prompts Foundry

Un [agent basé sur un prompt enregistré](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) a un nom et une version dans votre projet Foundry. Foundry exécute ses instructions. Cela diffère d’un exemple DevUI de la leçon 2, où Python orchestre les appels au modèle, et de [l’agent hébergé de la leçon 4](../../lesson-4-agentdeployment/README.md), où Foundry exécute **votre code**.

| À essayer | Points à observer |
| --- | --- |
| [Environnement d’exécution de prompt par défaut](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Un agent versionné répond à une question de liste de contrôle. Aucun conteneur, orchestration personnalisée ni outil de harness. |
| [Harness Microsoft Copilot (préversion)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Toujours un agent basé sur un prompt. Il peut écrire la liste de contrôle dans son espace de travail géré et la lire au tour suivant. Aucune image Docker ni aucun harness local à exécuter. |

## 1. Créer un agent basé sur un prompt par défaut

Installez les [dépendances requises à la racine](../../../../requirements.txt), connectez-vous avec `az login`, puis copiez [`.env.example`](../../../../.env.example) vers `.env` à la racine du dépôt. Définissez `FOUNDRY_PROJECT_ENDPOINT` et `FOUNDRY_MODEL` sur votre **projet** et votre point de terminaison **nom de déploiement**. Votre identité doit disposer du rôle **Foundry User** sur ce projet.

Depuis la racine du dépôt :

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Recherchez `Created onboarding-…, version …` suivi d’une liste de contrôle non vide. Le script crée un agent au nom unique, démarre une conversation, appelle le point de terminaison Responses de l’agent, puis supprime la conversation et l’agent d’exemple à la fin. Le SDK `allow_preview=True` active le **client associé à l’agent**; mais n’active pas le harness Copilot. Cet appel entraîne une consommation de ressources du modèle. Si vous interrompez le processus avant le nettoyage, supprimez uniquement l’agent d’exemple indiqué dans Foundry.

## 2. Essayer le harness Copilot géré (en préversion publique)

Utilisez un **nouveau nom d’agent**: vous ne pouvez pas ajouter ni supprimer le harness en modifiant une version d’agent existante pendant cette préversion. Consultez d’abord les [régions et modèles pris en charge](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . Le déploiement doit prendre en charge le raisonnement et l’appel d’outils ; les déploiements de modèles que vous fournissez ne sont pas pris en charge. Cette préversion n’offre aucun SLA de production.

Utilisez un **projet d’apprentissage existant** et un déploiement de modèle. Installez [azd et les extensions Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), connectez-vous avec `azd auth login`, puis ouvrez `managed-harness` dans un terminal. Activez la préversion pour ce shell :

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Dans Bash, utilisez `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Définissez explicitement l’environnement azd : il est distinct de l’environnement Python du dépôt `.env`. Remplacez les espaces réservés ci-dessous par vos valeurs existantes. Si `onboarding-checklist` est déjà utilisé, modifiez le `name` du service dans `azure.yaml` pour lui attribuer un nouveau nom avant le déploiement.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Vérifiez la version publiée : sa définition doit comporter `kind: prompt`, `harness.type: microsoft_copilot_preview`, et seuls les accès aux fichiers en lecture/écriture sont activés dans l’ensemble d’outils du harness. L’exemple n’a besoin ni d’un shell, ni d’un accès Web, ni de sous-agents, ni d’une connexion à un outil.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Recherchez les opérations sur les fichiers dans la trace de réponse, et pas seulement une affirmation indiquant qu’un fichier a été écrit. Dans la sortie du SDK, ce sont des `function_call` éléments tels que `create` et `view`, chacun suivi d’un `function_call_output`. Le deuxième tour doit utiliser la **même conversation**. . Une nouvelle conversation dispose d’un espace de travail distinct et ne peut pas accéder au fichier ; il ne s’agit pas d’un stockage de documents persistant. Dans le code du SDK, utilisez le point de terminaison **Responses de l’agent** et une conversation explicite dans chaque requête. Le point de terminaison Responses au niveau du projet ne peut pas être utilisé à la place dans ce cas.

Relire la liste de contrôle sous forme de texte, ce n’est pas la même chose que renvoyer un fichier téléchargeable. Pour renvoyer des fichiers générés ou utiliser une Toolbox, l’ **identité de l’agent** doit également disposer du rôle Foundry User sur le projet ; l’accorder uniquement au développeur ne suffit pas. Ce laboratoire n’a besoin d’aucune de ces fonctionnalités.

Une fois terminé, exécutez `azd ai agent delete` dans le répertoire de cet exemple. Vérifiez le nom cible dans l’invite de confirmation ; ne **pas** supprimez le projet partagé ni le groupe de ressources. Dans un script, `--no-prompt` nécessite également `--force` un consentement explicite. Consultez [Utiliser le harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) pour connaître les limites actuelles concernant les outils, les fichiers, l’identité et la préversion.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->