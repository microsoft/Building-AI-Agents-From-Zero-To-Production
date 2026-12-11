# Leçon 2 Développement d'Agent

Dans la leçon 1, vous avez associé des questions d’intégration à des outils. Ici, vous allez configurer votre premier agent local, vérifier une réponse dans l’annuaire des employés et voir comment un coordinateur transmet une demande à un spécialiste.

## Outils et instructions de configuration

### Microsoft Foundry

Les exemples s’exécutent dans votre processus Python et utilisent [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) pour l’inférence du modèle et les outils hébergés. L’ouverture de leur DevUI ne déploie pas d’agent. L’envoi de messages et le stockage de fichiers peuvent entraîner des frais.

### Modèles OpenAI

Les exemples de code d’agent de ce cours sont configurés pour utiliser les modèles OpenAI via [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Suivez [la configuration des ressources Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) pour déployer `gpt-5.1` pour le chat. Pour les demandes de codage, déployez également `gpt-5-codex` dans le même projet. Notez les **noms des déploiements**, qui ne sont pas nécessairement les noms des modèles.

### Microsoft Agent Framework

Comme mentionné précédemment, nous utiliserons le [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) pour créer et orchestrer nos agents IA.

Depuis la racine du dépôt, créez un environnement virtuel avec **Python 3.12 ou une version ultérieure** et activez-le. Installez ensuite les paquets du cours aux versions fixées :

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Authentification avec Azure

Les agents s’authentifient auprès de Microsoft Foundry en utilisant vos identifiants Azure CLI
(`AzureCliCredential`), vous devez donc vous connecter avant d’exécuter un exemple :

```bash
az login
# Si vous avez plus d'un abonnement, sélectionnez celui avec votre projet Foundry :
az account set --subscription "<your-subscription-id>"
```

Assurez-vous que votre compte dispose du **rôle Foundry User** sur le projet Foundry afin qu’il puisse créer
et tester des agents. Ce rôle était auparavant appelé **Azure AI User**; ; son ID de rôle et ses principales
autorisations sont inchangées. Consultez [le contrôle d’accès en fonction des rôles de Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
si le portail affiche encore l’ancien nom pendant le déploiement du changement de nom.

### Configurer les variables .env

Pour exécuter les exemples de code de ce cours, vous devrez créer un fichier `.env` dans le répertoire racine de ce projet.

Pour faciliter la tâche, vous pouvez copier le fichier `.env.example` fourni :

```bash
cp .env.example .env
``` 

Renseignez ces paramètres de déploiement :

| Variable | Ce que c’est | Où le trouver |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Votre **projet** point de terminaison, se terminant par `/api/projects/<project>` | Portail Foundry → votre projet → **Vue d’ensemble** → *Points de terminaison* |
| `FOUNDRY_MODEL` | Nom du déploiement de modèle sur lequel vos agents s’exécutent (par exemple `gpt-5.1`) | Portail Foundry → **Modèles + points de terminaison** |
| `FOUNDRY_CODING_MODEL` | Déploiement utilisé pour le codage (par défaut `gpt-5-codex`) | Même projet → **Modèles + points de terminaison** |

### Créer le magasin vectoriel des employés

L’agent employé, le flux de transfert et la leçon 3 consultent un répertoire d’employés stocké dans un
Microsoft Foundry **magasin vectoriel**. Créez-le une seule fois et copiez l’ID qu’il affiche dans votre `.env`
comme `VECTOR_STORE_ID` (exécutez depuis la racine du dépôt afin qu’il récupère votre `.env`):

```bash
python setup_vector_store.py
```

Les deux points d’entrée de la configuration téléversent le même [`data/employees.md`](../data/employees.md) vers un nouveau magasin ; n’en exécutez qu’un seul. Si vous utilisez votre propre compte de stockage, vérifiez les [autorisations de recherche de fichiers](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), y compris **Storage Blob Data Contributor** pour les téléversements.

### Exécuter un exemple

Chaque agent exécute sa propre interface DevUI locale. Par exemple :

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Ouvrez `http://localhost:8090`. Si DevUI vous demande un jeton porteur, collez le **jeton DevUI local** depuis le terminal, et non vos identifiants Azure ou GitHub. Essayez « Qui gère l’équipe d’ingénierie IA ? » et comparez la réponse à [`data/employees.md`](../data/employees.md). Arrêtez le serveur avec Ctrl+C. Réutilisez le magasin vectoriel pour la leçon 3 ; supprimez-le ainsi que le fichier téléversé du projet lorsque vous terminez le cours.

## Les agents de cette leçon

Chaque exemple est un agent autonome construit avec le Microsoft Agent Framework. Ensemble, ils
implémentent les scénarios conçus dans la [leçon 1](../lesson-1-agent-design/README.md) :

| Exemple | Scénario de la leçon 1 | Outil utilisé | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scénario 1 — Recherche d’employé | Hébergé sur Foundry **recherche de fichiers** sur un magasin vectoriel | 8090 |
| `task-recommendation-agent.py` | Scénario 2 — Recommandation de tâches | **GitHub MCP** serveur (outil MCP hébergé) | 8095 |
| `azure-learning-agent.py` | Scénario 3 — Assistant de code (recherche) | **Microsoft Learn MCP** serveur (outil MCP hébergé) | 8092 |
| `coding-agent.py` | Scénario 3 — Assistant de code (codage) | Modèle de codage directement ; aucun outil Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agent de soutien | Learn MCP + raisonnement | 8091 |
| `agent-orchestration.py` | Achemine les questions sur les personnes, l’apprentissage et le codage (n’appelle pas GitHub) | Multi-agents **transfert** orchestration | 8094 |

Pour essayer un transfert, démarrez `python lesson-2-agent-development/agent-orchestration.py` et ouvrez le port 8094. Demandez « Montre-moi un exemple Python d’Azure Function déclenchée par HTTP. » Vérifiez que l’agent de triage passe le relais à l’agent d’apprentissage pour la documentation, puis à l’agent de codage pour un extrait de code. Examinez le code généré avant de l’exécuter vous-même.

> **Remarque sur l’agent de recommandation de tâches.** `task-recommendation-agent.py` nécessite un
> `GITHUB_PERSONAL_ACCESS_TOKEN` dans votre `.env` (créez-en un sur
> <https://github.com/settings/personal-access-tokens/new>). Il lit les commits récents d’un développeur
> sur GitHub et les problèmes ouverts dans le dépôt que vous spécifiez. Utilisez un jeton à granularité fine et à durée de vie courte
> avec accès en lecture seule à **Contents** et **Issues** , uniquement pour les dépôts souhaités.
> L’agent transmet le jeton via Foundry à GitHub. Ne le collez pas dans DevUI.

Pour comparer ces agents en cours de processus à une ressource versionnée dans Foundry, consultez les [exemples de l’agent à invite enregistrée et du banc d’essai Microsoft Copilot](./saved-agents/README.md). Pour permettre à un utilisateur de parler à un agent au lieu de taper, consultez [Leçon 11 : agents vocaux](../lesson-11-voice-agents/README.md).

## Ressources

- [Présentation du service Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents de prompt dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser l’environnement Microsoft Copilot avec des agents de prompt (préversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce de l’environnement Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents basés sur l’environnement Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Contrôle d’accès en fonction du rôle dans Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->