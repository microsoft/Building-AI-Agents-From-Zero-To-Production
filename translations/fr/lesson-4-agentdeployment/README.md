# Leçon 4 : Déploiement d’un agent avec les agents hébergés Microsoft Foundry et ChatKit

Cette leçon montre comment déployer un agent utilisant des outils dans Microsoft Foundry en tant qu’agent hébergé et créer une interface basée sur ChatKit pour interagir avec lui.

## Architecture

L’agent hébergé est un **unique `DevOnboardingAgent`** (exécuté sur `gpt-5.1`) qui répond aux questions d’intégration des développeurs à l’aide de deux outils hébergés : un outil **File Search** qui interroge le magasin vectoriel de l’annuaire des employés, et l’outil **Microsoft Learn MCP** Une interface React ChatKit communique avec un backend FastAPI, qui appelle l’agent via l’ **API Responses**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Prérequis

1. **Projet Microsoft Foundry** dans une région prenant en charge les agents hébergés et les outils que vous utilisez
   (la région North Central US est utilisée dans le cours ; consultez [la disponibilité actuelle](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** authentifié (`az login`)
3. **Azure Developer CLI** (`azd`) avec l’extension Microsoft Foundry pour le déploiement recommandé
4. **Python 3.13** pour l’environnement d’exécution hébergé (ChatKit prend également en charge Python 3.12), et **Node.js 22.12+** pour Vite
5. Un déploiement `gpt-5.1` et un magasin vectoriel d’annuaire des employés **dans le même projet**. Utilisez le [script de configuration du magasin vectoriel du cours](../../../setup_vector_store.py) si nécessaire.
6. Le rôle **Foundry Project Manager** pour déployer, ainsi qu’un accès approprié aux modèles et aux outils pour l’identité de l’agent. Consultez [les autorisations des agents hébergés](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Démarrage rapide

> **Pourquoi utiliser un agent hébergé?** Un agent à base de prompt permet à Foundry d’exécuter une configuration de modèle, d’instructions
> et d’outils pris en charge ; un agent hébergé exécute votre propre code et votre propre framework.
> Ce cours conserve la maîtrise de l’orchestration Microsoft Agent Framework, des dépendances et des futurs
> transferts, tandis que Foundry gère l’hébergement.
> Le déploiement ci-dessous commence par un seul agent d’intégration utilisant des outils, et non par le workflow
> multi-agent complet des leçons 2 et 3.
> Consultez à nouveau [Choisir un type d’agent dans la leçon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> avant de choisir un environnement d’exécution pour votre propre scénario.

### 1. Configurer les variables d’environnement

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Déployer l’agent hébergé

**Option A : déployer le code source avec `azd` (recommandé ; aucun Docker ni registre requis).** Commencez dans
`lesson-4-agentdeployment`. Le manifeste utilise le projet et le modèle existants ; ne créez pas
de projet uniquement pour exécuter cet exemple. Avec `azd` 1.40.2 et l’extension `azure.ai.agents` 1.3.1
, un squelette Python non interactif utilise par défaut le déploiement de code. Ici, le modèle
le sélectionne déjà : `codeConfiguration` spécifie Python 3.13 et `main.py`. `azd deploy` charge
le code source pour une compilation distante ; il ne **compile pas** le Dockerfile adjacent. Le
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) du service exclut de l’envoi l’environnement virtuel, les fichiers `.env` et
les autres artefacts locaux. Les déploiements et les appels peuvent entraîner des frais.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Utilisez un nouveau répertoire cible pour `init`; exécutez ensuite les commandes `azd` et modifiez l’agent dans cette
copie initialisée. Utilisez l’ **ID de ressource** du projet pour `--project-id`, et non son point de terminaison d’API HTTPS.
Le déploiement lit l’environnement `azd` , **et non** le fichier de la leçon `.env`. Foundry injecte `FOUNDRY_PROJECT_ENDPOINT`;
le manifeste fournit les valeurs du modèle et du magasin vectoriel. Attendez que votre version soit indiquée comme
**active**, puis définissez `HOSTED_AGENT_NAME` dans le fichier de la leçon `.env` sur le **nom de l’agent déployé**
issu de `show`. Réutiliser le nom d’un agent appartenant à quelqu’un d’autre créerait une version de son agent.
Pour examiner le point de terminaison, les fichiers de session et les journaux, consultez [Exploiter un agent hébergé
déployé](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Consultez [l’hébergement avec Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Option B : enregistrer votre propre conteneur Linux.** Utilisez un registre existant. Vous devez disposer d’un accès en écriture
et l’identité managée du projet Foundry doit disposer du rôle **AcrPull** (ou **Container Registry Repository
Reader** sur un registre avec ABAC activé). Consultez [les exigences et autorisations relatives aux conteneurs](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Définissez `IMAGE_URI` dans le fichier de la leçon `.env` sur le serveur de connexion du registre, le dépôt et une étiquette unique.
Depuis `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry provisionne automatiquement chaque version enregistrée. Le [fichier Bicep facultatif du registre](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ne crée qu’un ACR et un groupe de ressources ; il ne configure pas Foundry et n’attribue pas de rôles de registre.

### 3. Démarrer le backend ChatKit

Dans un **nouveau terminal à la racine du dépôt**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Le serveur charge `../.env`. Accédez à `http://127.0.0.1:8001/health` pour vérifier que le service local est prêt
sans appeler Foundry. Lorsque vous envoyez un message, il utilise votre identité de développeur et la version par défaut de l’agent nommé.
ChatKit conserve son propre historique local dans SQLite et envoie les messages récents
à chaque tour.

### 4. Démarrer l’interface ChatKit

Dans un autre **nouveau terminal à la racine du dépôt**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Ouvrez `http://localhost:3000`. Vite transmet `/chatkit` à `127.0.0.1:8001`; si vous modifiez le
port du backend, définissez `BACKEND_URL` au démarrage de Vite. Les deux serveurs sont des **démonstrations locales mono-utilisateur**.
N’exposez pas le proxy ou le backend à d’autres utilisateurs. En production, il faut une authentification, un contexte de stockage propre à chaque utilisateur,
une route `/chatkit` de même origine et un `VITE_CHATKIT_API_DOMAIN_KEY`
public enregistré au moment de la compilation de l’interface. Le navigateur doit également avoir accès au CDN OpenAI ChatKit.

### 5. Tester l’application

Ouvrez `http://localhost:3000` dans votre navigateur et essayez ces requêtes :

**Recherche d’employés:**
- « Je viens d’arriver ici! Quelqu’un a-t-il travaillé chez Microsoft ? »
- « Qui a de l’expérience avec Azure Functions ? »

**Ressources de formation:**
- « Crée un parcours d’apprentissage pour Kubernetes »
- « Quelles certifications devrais-je viser pour l’architecture cloud ? »

**Aide au développement:**
- « Aide-moi à écrire du code Python pour me connecter à CosmosDB »
- « Montre-moi comment créer une Azure Function »

**Questions nécessitant deux outils:**
- « Je débute comme ingénieur cloud. Avec qui devrais-je prendre contact et que devrais-je apprendre ? »

## Structure du projet

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## L’agent et ses outils

L’agent hébergé est un **agent unique** (`DevOnboardingAgent`, défini dans `hosted-agent/main.py`) qui traite trois domaines d’intégration. Au lieu d’orchestrer des sous-agents distincts, il expose chaque fonctionnalité sous forme d’outil (ou s’appuie directement sur le modèle):

| Fonctionnalité | Mode de traitement | Outil |
|-----------|------------------|------|
| **Recherche et mise en relation d’employés** | File Search hébergé par Foundry sur le magasin vectoriel de l’annuaire des employés | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Apprentissage et formation** | Serveur Microsoft Learn MCP (outil MCP hébergé) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Assistance au développement** | Traitée directement par le modèle `gpt-5.1` — sans outil externe | — |

L’agent est créé avec `Agent(client=client, ...)` et servi sur le port 8088 avec
`ResponsesHostServer(agent).run()`. L’adaptateur d’hébergement gère l’historique Responses ; le client du modèle interne
ne stocke pas lui aussi une copie de l’historique.

> **Note de conception.** Les versions antérieures de cette leçon utilisaient un `HandoffBuilder` workflow multi-agent (triage → spécialistes). L’agent fourni est un agent unique utilisant des outils, ce qui le rend plus simple à déployer et à comprendre pour des questions-réponses d’intégration. Pour un exemple d’orchestration multi-agent et de transferts, consultez les leçons 2 et 3.

## Test de bon fonctionnement de l’agent hébergé (Contrôle CI)

Le déploiement « réussi » d’un agent hébergé prouve seulement que le plan de contrôle a accepté la
définition ; il ne prouve **pas** que l’agent répond effectivement. Une dépendance manquante,
un mauvais routage du modèle ou une connexion expirée peuvent laisser un agent au statut vert mais silencieux.

Cette leçon fournit un **test de bon fonctionnement** léger qui sert de contrôle rapide et peu coûteux après le déploiement.
Il utilise la GitHub Action [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
pour envoyer des prompts par POST au point de terminaison **Responses** Foundry de l’agent
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
et vérifier le texte renvoyé. Il détecte en quelques secondes les déploiements défectueux, les régressions d’authentification,
les dérives du prompt système et les problèmes de suivi des conversations.

> Les tests de bon fonctionnement ne **remplacent pas** les évaluations complètes de la
> [leçon 3](../lesson-3-agent-evals/README.md) — ils les complètent. Les tests de bon fonctionnement
> répondent à la question *"l’agent est-il accessible, répond-il et respecte-t-il les attentes de base du prompt?"*;
> les évaluations répondent à la question *"quelle est la qualité de la réponse?"*. Exécutez ce contrôle peu coûteux à chaque déploiement.

### Éléments testés

Le catalogue se trouve dans [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
et teste les trois domaines de l’agent, ainsi que le respect du prompt et le suivi des conversations à plusieurs tours :

| Test | Ce qu’il vérifie |
|------|------------------|
| `reachability` | L’agent répond par un texte non vide et pertinent |
| `employee-search` | Le domaine de recherche de fichiers renvoie une réponse correcte `200` (la réponse dépend des données) |
| `learning-path` | Le domaine de formation reprend le sujet et produit une réponse sous forme de parcours |
| `coding-assistance` | Le domaine de développement renvoie une réponse sous forme de code Python |
| `prompt-adherence-offtopic` | La réponse évite certains termes liés aux recettes de gâteaux ; il s’agit d’un indicateur indirect, pas d’une évaluation de qualité |
| `threading-turn-1/2` | L’état de la conversation est conservé entre les tours via `previous_response_id` |

### Lancer le test en CI

Le [workflow de validation du cours Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
vérifie le comportement Python, les compilations de l’interface, l’empaquetage du déploiement et la documentation sans compte Azure.
Consultez [Valider les exemples](../README.md#validate-the-samples) pour les commandes locales.
Le test de bon fonctionnement connecté à Azure est distinct : dans Actions, choisissez **Foundry course validation → Run
workflow** sur `main`, sélectionnez `hosted` et indiquez un agent existant. Il envoie des prompts facturables ;
il ne déploie aucune ressource.

Configurez les **variables** et les **secrets** de dépôt suivants pour la tâche de test :

| Type | Nom | Valeur |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Nom de l’agent déployé (par exemple `dev-onboarding` — doit correspondre à votre déploiement) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identité fédérée OIDC pour `azure/login` |

L’identité du runner doit disposer du rôle **Foundry User** à la **portée du projet Foundry** pour les
opérations Responses et de conversation de cet exemple. Ce rôle s’appelait auparavant **Azure AI User**;
son ID de rôle reste inchangé. Utilisez l’ID de rôle pendant le déploiement du changement de nom :

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Lancer le test localement

Vous pouvez exécuter le même catalogue avant de pousser vos modifications. Obtenez un jeton du plan de données limité à
`https://ai.azure.com/` et indiquez votre déploiement au runner :

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Codes de sortie : `0` tous les tests ont réussi, `1` une assertion a échoué, `2` erreur du runner (catalogue invalide / jeton).

## Éléments validés

Vérifié le 10 décembre 2026 sur un projet Microsoft Foundry temporaire avec un `gpt-5.1` déploiement.

| Étape | Résultat |
|------|--------|
| `setup_vector_store.py` attend l’indexation, puis l’agent répond aux questions sur l’annuaire des employés | Exécuté en conditions réelles |
| Agent hébergé exécuté localement : réponse fondée sur l’annuaire et réponse de développement | Exécuté en conditions réelles |
| Déploiement du code source avec l’option A, `show`, `doctor`, deux appels dans une même session qui se souviennent du premier tour | Exécuté en conditions réelles avec une version antérieure de l’extension `azure.ai.agents` extension (beta.22) puis à nouveau avec `azd` 1.40.2 et `azure.ai.agents` 1.3.1 |
| Cas de test de bon fonctionnement dans `hosted-agent/tests/smoke-tests.json` sur l’agent déployé | La première exécution a réussi 6 tests sur 7, car l’agent a répondu à une requête hors sujet. Les instructions de portée dans `main.py` ont été renforcées, puis la nouvelle exécution a réussi 7 tests sur 7 avec les deux chaînes d’outils |
| Backend ChatKit avec l’agent déployé : réponse en flux et reprise de la conversation après un redémarrage | Exécuté en conditions réelles uniquement avec la version antérieure de l’extension. L’interface a été compilée, mais pas testée dans un navigateur |
| `azd ai agent delete --force` | Exécuté en conditions réelles ; l’agent et ses versions ont été supprimés |
| Tests hors ligne (`hosted-agent` 2, `chatkit-server` 4), la compilation du conteneur et `/readiness` la sonde | Les tests et la compilation du conteneur réussissent localement ; `/readiness` renvoie HTTP 200 et la vérification d’intégrité Docker réussit. Ces éléments sont configurés comme vérifications CI pour les demandes de tirage ; le workflow réécrit n’a pas encore été exécuté sur GitHub |

**Non exécuté:** Option B (`deploy.py` en envoyant l’image vers votre propre registre et en l’enregistrant), le
test manuel de fumée GitHub Actions et la compilation du conteneur par la CI hébergée sur GitHub.

## Dépannage

### L’agent ne répond pas
- Vérifiez que l’agent hébergé est déployé et en cours d’exécution dans Microsoft Foundry
- Vérifiez que `HOSTED_AGENT_NAME` correspond à votre déploiement et qu’une version de publication est **active**

### Erreurs de magasin vectoriel
- Vérifiez que `VECTOR_STORE_ID` est correctement défini
- Vérifiez que le magasin vectoriel contient les données des employés

### Erreurs d’authentification
- Exécutez `az login` pour actualiser les informations d’identification
- Assurez-vous d’avoir accès au projet Microsoft Foundry

## Ressources

- [Agents hébergés Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exemples auto-hébergés OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Action GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Tester les agents Microsoft Foundry avec GitHub Actions (article de blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents d’invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec les agents d’invite (version préliminaire)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents alimentés par le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework avec Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Contrôle d’accès en fonction du rôle dans Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Étapes suivantes

Pour un **agent de test dédié**, exécutez `azd ai agent show --output json` dans la copie initialisée
et confirmez le nom avant l’exécution `azd ai agent delete --force`. Cela supprime **toutes les versions**
et met fin aux sessions de l’agent. Supprimez toutes les conversations de test, le magasin vectoriel de l’annuaire des employés
magasin vectoriel **et son fichier source téléversé séparément** uniquement si vous les avez créés pour cet exercice.
Supprimez toutes les images que vous avez créées. Supprimez un groupe de ressources dédié au laboratoire
uniquement après avoir confirmé qu’il ne contient aucun projet, modèle ou donnée partagé. Arrêtez les serveurs locaux et supprimez
les serveurs locaux et supprimez `chatkit-server/chatkit_onboarding.db` si vous n’avez plus besoin de sa transcription.

Votre agent s’exécute sur une infrastructure gérée par Microsoft. Pour le mettre en production en entreprise —
en contrôlant l’emplacement de ses données (souveraineté des données, réseau privé et utilisation de vos propres services Azure
Cosmos DB / Storage / AI Search) et gouvernance de ses outils — poursuivez avec
**[Leçon 5 : Agents hébergés en production](../lesson-5-hosted-agents-production/README.md)**, qui
explique la différence essentielle entre **Hosted Agents** et **Capability Hosts**.

Une fois l’agent déployé, vous pouvez également [l’exécuter selon un calendrier avec des routines](../lesson-10-routines/README.md)
(en préversion) et le [surveiller en production](../lesson-12-production-monitoring/README.md).
Pour contrôler les modifications avec des tests de fumée et des évaluations, puis promouvoir une version testée, consultez
[Leçon 13 : CI/CD pour les agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->