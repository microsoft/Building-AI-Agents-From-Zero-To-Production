# Leçon 2 : Développement d’agents

Dans la leçon 1, vous avez associé des questions d’intégration à des outils. Ici, vous allez configurer votre premier agent local, vérifier une réponse dans l’annuaire des employés et voir comment un coordinateur transmet une demande à un spécialiste.

## Outils et instructions de configuration

### Microsoft Foundry

Les exemples s’exécutent dans votre processus Python et utilisent [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) pour l’inférence du modèle et les outils hébergés. L’ouverture de leur DevUI ne déploie pas d’agent. L’envoi de messages et le stockage de fichiers peuvent entraîner des frais.

### Modèles OpenAI

Les exemples de code d’agent de ce cours sont configurés pour utiliser des modèles OpenAI via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Suivez [Configurer les ressources Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) pour déployer `gpt-5.1` pour la conversation. Pour les demandes de programmation, déployez également `gpt-5-codex` dans le même projet. Notez les **noms des déploiements**, qui ne sont pas nécessairement les noms des modèles.

### Microsoft Agent Framework

Comme indiqué précédemment, nous utiliserons le [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) pour créer et orchestrer nos agents d’IA.

Depuis la racine du dépôt, créez un environnement virtuel avec **Python 3.12 ou version ultérieure** et activez-le. Installez ensuite les packages du cours épinglés :

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### S’authentifier auprès d’Azure

Les agents s’authentifient auprès de Microsoft Foundry à l’aide de vos informations d’identification Azure CLI
(`AzureCliCredential`); vous devez donc vous connecter avant d’exécuter un exemple :

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Assurez-vous que votre compte dispose du rôle **Foundry User** sur le projet Foundry pour pouvoir créer
et tester des agents. Ce rôle s’appelait auparavant **Azure AI User**; ; son ID de rôle et ses
autorisations restent inchangés. Consultez [Contrôle d’accès en fonction du rôle dans Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
si le portail affiche encore l’ancien nom pendant le déploiement progressif du changement de nom.

### Configurer les variables .env

Pour exécuter les exemples de code de ce cours, vous devez créer un `.env` fichier 

Pour vous faciliter la tâche, vous pouvez copier le fichier `.env.example` fourni :

```bash
cp .env.example .env
``` 

Renseignez ces paramètres de déploiement :

| Variable | Description | Où le trouver |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Votre **projet Foundry** point de terminaison, se terminant par `/api/projects/<project>` | Portail Foundry → votre projet → **Vue d’ensemble** → *Points de terminaison* |
| `FOUNDRY_MODEL` | Nom du déploiement de modèle utilisé par vos agents (par exemple `gpt-5.1`) | Portail Foundry → **Modèles + points de terminaison** |
| `FOUNDRY_CODING_MODEL` | Déploiement utilisé pour la programmation (par défaut `gpt-5-codex`) | Même projet → **Modèles + points de terminaison** |

### Créer le magasin de vecteurs des employés

L’agent des employés, le flux de transfert et la leçon 3 recherchent dans un annuaire des employés stocké dans un
Microsoft Foundry **magasin de vecteurs**. Créez-le une seule fois et copiez l’ID affiché dans votre `.env`
comme `VECTOR_STORE_ID` (exécutez depuis la racine du dépôt afin qu’elle récupère votre `.env`):

```bash
python setup_vector_store.py
```

Les deux méthodes de configuration chargent le même [`data/employees.md`](../data/employees.md) dans un nouveau magasin ; n’en exécutez qu’une seule. Si vous utilisez votre propre compte de stockage, vérifiez les [autorisations de recherche de fichiers](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), notamment **Storage Blob Data Contributor** pour les chargements.

### Exécuter un exemple

Chaque agent exécute sa propre DevUI locale. Par exemple :

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Ouvrez `http://localhost:8090`. Si DevUI demande un jeton bearer, collez le **jeton DevUI local** affiché dans le terminal, et non vos identifiants Azure ou GitHub. Essayez « Qui dirige l’équipe AI Engineering ? » et vérifiez la réponse dans [`data/employees.md`](../data/employees.md). Arrêtez le serveur avec Ctrl+C. Réutilisez le magasin de vecteurs pour la leçon 3 ; supprimez-le ainsi que le fichier chargé du projet à la fin du cours.

## Les agents de cette leçon

Chaque exemple est un agent autonome créé avec Microsoft Agent Framework. Ensemble, ils
mettent en œuvre les scénarios que vous avez conçus dans la [leçon 1](../lesson-1-agent-design/README.md):

| Exemple | Scénario de la leçon 1 | Outil utilisé | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scénario 1 — Recherche d’employés | Hébergé dans Foundry **recherche de fichiers** sur un magasin de vecteurs | 8090 |
| `task-recommendation-agent.py` | Scénario 2 — Recommandation de tâches | **GitHub MCP** serveur (outil MCP hébergé) | 8095 |
| `azure-learning-agent.py` | Scénario 3 — Assistant de code (recherche) | **Microsoft Learn MCP** serveur (outil MCP hébergé) | 8092 |
| `coding-agent.py` | Scénario 3 — Assistant de code (code) | Modèle de programmation utilisé directement ; aucun outil Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agent auxiliaire | Learn MCP + raisonnement | 8091 |
| `agent-orchestration.py` | Oriente les questions sur les personnes, la formation et la programmation (n’appelle pas GitHub) | Multi-agent **transfert** orchestration | 8094 |

Pour essayer un transfert, démarrez `python lesson-2-agent-development/agent-orchestration.py` et ouvrez le port 8094. Demandez « Montre-moi un exemple Python de fonction Azure déclenchée par HTTP. » Vérifiez que le triage transmet la demande à l’agent de formation pour la documentation, puis à l’agent de programmation pour un extrait. Examinez le code généré avant de l’exécuter vous-même.

> **Remarque sur l’agent de recommandation de tâches.** `task-recommendation-agent.py` nécessite un
> `GITHUB_PERSONAL_ACCESS_TOKEN` dans votre `.env` (créez-en un sur
> <https://github.com/settings/personal-access-tokens/new>). Il lit les récents
> commits GitHub et problèmes ouverts dans le dépôt que vous spécifiez. Utilisez un jeton à portée précise et à courte durée de vie
> avec un accès en lecture seule à **Contenus** et **Problèmes** uniquement pour les dépôts souhaités.
> L’agent transmet le jeton via Foundry à GitHub. Ne le collez pas dans DevUI.

Pour comparer ces agents exécutés dans le processus avec une ressource versionnée dans Foundry, passez aux exemples d’ [agent d’invite enregistré et de harness Microsoft Copilot](./saved-agents/README.md). Pour permettre à un utilisateur de parler à un agent au lieu de saisir du texte, consultez [Leçon 11 : agents vocaux](../lesson-11-voice-agents/README.md).

## Ressources

- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents d’invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harness Microsoft Copilot avec des agents d’invite (version préliminaire)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harness Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents optimisés par le harness Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Contrôle d’accès en fonction du rôle dans Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->