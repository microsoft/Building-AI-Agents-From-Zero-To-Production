# Exécuter la même tâche d’intégration avec deux moteurs d’invite Foundry

Un [agent d’invite enregistré](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) a un nom et une version dans votre projet Foundry. Foundry exécute ses instructions. Cela diffère d’un exemple DevUI de la leçon 2, où Python orchestre les appels au modèle, et de [l’agent hébergé de la leçon 4](../../lesson-4-agentdeployment/README.md), où Foundry exécute **votre code**.

| Essayez ceci | À quoi vous attendre |
| --- | --- |
| [Moteur d’invite par défaut](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Un agent versionné répond à une question de liste de contrôle. Pas de conteneur, d’orchestration personnalisée ni d’outils de harnais. |
| [Harnais Microsoft Copilot (préversion)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Toujours un agent d’invite. Il peut écrire la liste de contrôle dans son espace de travail géré et la lire au tour suivant. Aucune image Docker ni aucun harnais local à exécuter. |

## 1. Créer un agent d’invite par défaut

Installez les [dépendances à la racine](../../../../requirements.txt), connectez-vous avec `az login`, puis copiez [`.env.example`](../../../../.env.example) vers `.env` à `FOUNDRY_PROJECT_ENDPOINT` et `FOUNDRY_MODEL` votre **projet** point de terminaison et **nom du déploiement**. Votre identité doit disposer de l’accès **Foundry User** à ce projet.

Depuis la racine du dépôt :

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Recherchez `Created onboarding-…, version …` suivi d’une liste de contrôle non vide. Le script crée un agent portant un nom unique, démarre une conversation, appelle le point de terminaison Responses de l’agent, puis supprime la conversation et l’agent d’exemple à la fermeture. Le SDK `allow_preview=True` active le **client à portée de l’agent**; ; il n’active pas le harnais Copilot. Cet appel entraîne une consommation de ressources du modèle. Si vous interrompez le processus avant le nettoyage, supprimez uniquement l’agent d’exemple indiqué dans Foundry.

## 2. Essayer le harnais Copilot géré (préversion publique)

Utilisez un **nouveau nom d’agent**: vous ne pouvez pas ajouter ni supprimer le harnais en modifiant une version d’agent existante pendant cette préversion. Consultez les [régions et modèles pris en charge](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) d’abord. Le déploiement doit prendre en charge le raisonnement et l’appel d’outils ; les déploiements de modèles apportés par le client ne sont pas pris en charge. Cette préversion n’offre aucun SLA de production.

Utilisez un **projet d’apprentissage existant** et un déploiement de modèle. Installez [azd et les extensions Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), connectez-vous avec `azd auth login`, puis ouvrez `managed-harness` dans un terminal. Activez la préversion pour ce shell :

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Dans Bash, utilisez `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Définissez explicitement l’environnement azd : il est distinct de l’environnement Python du dépôt `.env`. Remplacez les espaces réservés ci-dessous par vos valeurs existantes. Si `onboarding-checklist` est déjà utilisé, modifiez le `name` du service dans `azure.yaml` pour lui attribuer un nom inédit avant le déploiement.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Vérifiez la version publiée : sa définition doit inclure `kind: prompt`, `harness.type: microsoft_copilot_preview`, et uniquement la lecture de fichiers/et l’écriture activées dans l’ensemble d’outils du harnais. L’exemple n’a pas besoin d’un shell, d’un accès au Web, de sous-agents ni d’une connexion à un outil.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Recherchez les opérations sur les fichiers dans la trace de réponse, et pas seulement une affirmation indiquant qu’un fichier a été écrit. Dans la sortie du SDK, ce sont `function_call` des éléments tels que `create` et `view`, chacun suivi d’un `function_call_output`. Le deuxième tour doit utiliser la **même conversation**. Une nouvelle conversation dispose d’un espace de travail distinct et ne peut pas voir le fichier ; il ne s’agit pas d’un stockage durable de documents. Dans le code SDK, utilisez l’agent via **son** point de terminaison Responses et une conversation explicite à chaque requête. Le point de terminaison Responses au niveau du projet n’est pas interchangeable ici.

Relire la liste de contrôle sous forme de texte ne revient pas à renvoyer un fichier téléchargeable. Pour renvoyer des fichiers générés ou utiliser une Toolbox, l’ **identité de l’agent** doit également disposer du rôle Foundry User sur le projet ; l’accorder uniquement au développeur ne suffit pas. Ce TP n’a besoin d’aucune de ces fonctionnalités.

Lorsque vous avez terminé, exécutez `azd ai agent delete` dans le répertoire de cet exemple. Vérifiez le nom de la cible à l’invite de confirmation ; ne **pas** supprimez le projet ou le groupe de ressources partagé. Dans un script, `--no-prompt` doit également inclure `--force` un consentement explicite. Consultez [Utiliser le harnais Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) pour connaître les limites actuelles des outils, des fichiers, des identités et de la préversion.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->