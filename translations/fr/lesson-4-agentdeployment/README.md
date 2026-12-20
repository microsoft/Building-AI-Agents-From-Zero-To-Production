# Leçon 4 : Déploiement d’agents avec Microsoft Foundry Hosted Agents + ChatKit

Cette leçon montre comment déployer un agent utilisant des outils dans Microsoft Foundry en tant qu’agent hébergé, puis créer une interface frontend basée sur ChatKit pour interagir avec lui.

## Architecture

L’agent hébergé est un **agent unique `DevOnboardingAgent`** (fonctionnant sur `gpt-5.1`) qui répond aux questions d’intégration des développeurs à l’aide de deux outils hébergés : un outil **File Search** sur le magasin vectoriel de l’annuaire des employés, et l’outil **Microsoft Learn MCP** Un frontend React utilisant ChatKit communique avec un backend FastAPI, qui appelle l’agent via l’API **Responses**.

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

1. **Projet Microsoft Foundry** dans une région prenant en charge les agents hébergés et les outils utilisés
   (North Central US est la région utilisée dans le cours ; vérifiez la [disponibilité actuelle](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** authentifié (`az login`)
3. **Azure Developer CLI** (`azd`) avec l’extension Microsoft Foundry pour le déploiement recommandé
4. **Python 3.13** pour le runtime hébergé (ChatKit prend également en charge Python 3.12), et **Node.js 22.12+** pour Vite
5. Un `gpt-5.1` déploiement et un magasin vectoriel d’annuaire des employés **dans le même projet**. Utilisez le [script de configuration du magasin vectoriel du cours](../../../setup_vector_store.py) si nécessaire.
6. Le **rôle Gestionnaire de projet Foundry** pour effectuer le déploiement, ainsi que l’accès approprié au modèle et aux outils pour l’identité de l’agent. Consultez les [autorisations des agents hébergés](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Démarrage rapide

> **Pourquoi utiliser un agent hébergé?** Un agent basé sur des invites permet à Foundry d’exécuter une configuration de modèle, d’instructions
> et d’outils pris en charge ; un agent hébergé exécute votre propre code et framework.
> Ce cours conserve la maîtrise de l’orchestration Microsoft Agent Framework, des dépendances et des futurs
> transferts, tandis que Foundry gère l’hébergement.
> Le déploiement ci-dessous commence par un seul agent d’intégration utilisant des outils, et non par le flux de travail complet multi-agent
> des leçons 2 et 3.
> Consultez de nouveau [Choisir un type d’agent dans la leçon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> avant de choisir un runtime pour votre propre scénario.

### 1. Configurer les variables d’environnement

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Déployer l’agent hébergé

**Option A : déployer le code source avec `azd` (recommandé ; aucun Docker ni registre n’est nécessaire).** Commencez dans
`lesson-4-agentdeployment`. Le manifeste utilise le projet et le modèle existants ; ne provisionnez pas
un nouveau projet uniquement pour exécuter cet exemple. Avec `azd` 1.40.2 et l’ `azure.ai.agents` 1.3.1
extension, un environnement Python créé de manière non interactive utilise par défaut le déploiement de code. Ici, le modèle le sélectionne
déjà : `codeConfiguration` spécifie Python 3.13 et `main.py`. `azd deploy` téléverse
le code source pour une compilation à distance ; il ne **compile** pas le Dockerfile adjacent. Le fichier
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) du service `.env` exclut l’environnement virtuel, les
fichiers et autres éléments locaux du téléversement. Les déploiements et les appels peuvent entraîner des frais.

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

Utilisez un répertoire cible vierge pour `init`; exécutez les commandes suivantes `azd` et modifiez l’agent dans cette copie
initialisée. Utilisez l’ID de ressource du projet **pour** et non son point de terminaison d’API HTTPS. `--project-id`Le déploiement lit l’
environnement, `azd` et non **votre leçon** . Foundry injecte `.env`; le manifeste fournit les valeurs du modèle et du magasin vectoriel. Attendez que votre version indique `FOUNDRY_PROJECT_ENDPOINT`;
active
**comme état,**, puis définissez `HOSTED_AGENT_NAME` dans la leçon `.env` sur le **nom de l’agent déployé**
provenant de `show`. Réutiliser le nom d’agent de quelqu’un d’autre créerait une version de son agent.
Pour examiner le point de terminaison, les fichiers de session et les journaux, consultez [Exploiter un agent hébergé
déployé](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Consultez [l’hébergement avec Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Option B : enregistrer votre propre conteneur Linux.** Utilisez un registre existant. Vous devez disposer d’un accès en écriture
et l’identité managée du projet Foundry doit avoir le rôle **AcrPull** (ou **Container Registry Repository
Reader** sur un registre activé par ABAC). Consultez les [exigences et autorisations des conteneurs](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Définissez `IMAGE_URI` dans la leçon `.env` sur le serveur de connexion du registre, le dépôt et une balise unique.
À partir de `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry provisionne automatiquement chaque version enregistrée. Le modèle Bicep facultatif du [registre](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
crée uniquement un ACR et un groupe de ressources ; il ne configure pas Foundry ni n’attribue de rôles au registre.

### 3. Démarrer le backend ChatKit

Dans un **nouveau terminal à la racine du dépôt**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Le serveur charge `../.env`. Consultez `http://127.0.0.1:8001/health` pour vérifier que l’application locale est prête
sans appeler Foundry. Il utilise votre identité de développeur et la version par défaut de l’agent indiqué
lorsque vous envoyez un message. ChatKit conserve sa propre transcription SQLite locale et envoie les messages récents
à chaque tour.

### 4. Démarrer le frontend ChatKit

Dans un autre **nouveau terminal à la racine du dépôt**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Ouvrez `http://localhost:3000`. Vite transmet les requêtes de `/chatkit` vers `127.0.0.1:8001`; si vous modifiez le port du
backend, définissez `BACKEND_URL` au démarrage de Vite. Les deux serveurs sont des **démos locales mono-utilisateur**.
Le backend accepte les `/chatkit` requêtes uniquement depuis l’origine exacte du navigateur
`http://localhost:3000` avec un type de contenu `application/json` . Les requêtes dont l’origine est absente,
`null`nulle
ou différente sont rejetées, y compris les appels d’API en ligne de commande sans origine.
Ces vérifications des requêtes du navigateur ne constituent pas une authentification.
N’exposez pas le proxy ou le backend à d’autres utilisateurs. En production, il faut une authentification, un contexte de magasin propre à l’utilisateur, une route `/chatkit` de même origine et un `VITE_CHATKIT_API_DOMAIN_KEY`
public enregistré au moment de la compilation du frontend. Le navigateur doit également pouvoir accéder au CDN OpenAI ChatKit.

### 5. Tester l’application

Ouvrez `http://localhost:3000` dans votre navigateur et essayez les requêtes suivantes :

**Recherche d’employés:**
- « Je viens d’arriver! Quelqu’un a-t-il déjà travaillé chez Microsoft ? »
- « Qui a de l’expérience avec Azure Functions ? »

**Ressources d’apprentissage:**
- « Crée un parcours d’apprentissage pour Kubernetes »
- « Quelles certifications devrais-je préparer pour l’architecture cloud ? »

**Aide à la programmation:**
- « Aide-moi à écrire du code Python pour me connecter à CosmosDB »
- « Montre-moi comment créer une Azure Function »

**Questions faisant appel à deux outils:**
- « Je commence comme ingénieur cloud. Avec qui devrais-je entrer en contact et que devrais-je apprendre ? »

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

L’agent hébergé est un **agent unique** (`DevOnboardingAgent`, défini dans `hosted-agent/main.py`) qui couvre trois domaines d’intégration. Au lieu d’orchestrer des sous-agents distincts, il expose chaque capacité sous forme d’outil (ou s’appuie directement sur le modèle):

| Capacité | Mode de prise en charge | Outil |
|-----------|------------------|------|
| **Recherche d’employés et mise en relation** | File Search hébergé dans Foundry sur le magasin vectoriel de l’annuaire des employés | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Apprentissage et formation** | Serveur Microsoft Learn MCP (outil MCP hébergé) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Aide à la programmation** | Pris en charge directement par le `gpt-5.1` modèle — aucun outil externe | — |

L’agent est créé avec `Agent(client=client, ...)` et servi sur le port 8088 avec
`ResponsesHostServer(agent).run()`. L’adaptateur hôte gère l’historique Responses ; le client du modèle interne
ne stocke pas également une transcription en double.

> **Remarque sur la conception.** Les premières versions de cette leçon utilisaient un `HandoffBuilder` flux de travail multi-agent (Triage → spécialistes). L’agent livré est un agent unique utilisant des outils, plus simple à déployer et à comprendre pour les questions-réponses d’intégration. Pour un exemple d’orchestration multi-agent et de transferts, consultez les leçons 2 et 3.

## Test rapide de l’agent hébergé (Contrôle CI)

Le déploiement réussi d’un agent hébergé prouve uniquement que le plan de contrôle a accepté sa
définition ; il ne **prouve pas** que l’agent répond réellement. Une dépendance manquante,
un routage de modèle incorrect ou une connexion expirée peuvent laisser un agent marqué comme opérationnel mais silencieux.

Cette leçon fournit un **test rapide** qui sert de contrôle post-déploiement rapide et peu coûteux. Il utilise l’action GitHub
AI Smoke Test [pour envoyer des requêtes POST à l’agent, sur son point de terminaison Foundry](https://github.com/marketplace/actions/ai-smoke-test)
Responses **et vérifier le texte retourné. Il détecte en quelques secondes les déploiements défectueux, les régressions d’authentification,** les dérives de l’invite système et les problèmes de gestion des échanges.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
Les tests rapides détectent les déploiements défectueux, les régressions d’authentification,
les dérives de l’invite système et les problèmes de gestion des échanges en quelques secondes.

> Les tests rapides ne **remplacent pas** les évaluations complètes de la
> [leçon 3](../lesson-3-agent-evals/README.md) — ils les complètent. Les tests rapides répondent à la question
> suivante : *"l’agent est-il accessible, répond-il et respecte-t-il les attentes de base des invites?"*;
> ; les évaluations répondent à la question *"suivante : la réponse est-elle de bonne qualité?"*. Exécutez ce contrôle peu coûteux à chaque déploiement.

### Éléments testés

Le catalogue se trouve dans [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
et teste les trois domaines de l’agent, ainsi que le respect des invites et les échanges à plusieurs tours :

| Test | Vérification effectuée |
|------|------------------|
| `reachability` | L’agent répond avec un texte non vide et pertinent |
| `employee-search` | Le domaine de recherche dans les fichiers renvoie une réponse saine `200` (la réponse dépend des données) |
| `learning-path` | Le domaine d’apprentissage reprend le sujet et produit une réponse sous forme de parcours |
| `coding-assistance` | Le domaine de programmation renvoie une réponse Python ayant la forme de code |
| `prompt-adherence-offtopic` | La réponse évite les termes spécifiques aux recettes de gâteaux ; il s’agit d’un indicateur indirect, pas d’une évaluation de qualité |
| `threading-turn-1/2` | L’état de la conversation est conservé entre les tours via `previous_response_id` |

### Exécution dans CI

Le flux de travail de validation du cours Foundry [vérifie le comportement Python, la compilation du frontend, le conditionnement du déploiement et la documentation sans compte Azure. Consultez](../../../.github/workflows/smoke-test-hosted-agent.yml)
Valider les exemples
pour les commandes locales. [Le test rapide connecté à Azure est distinct : dans Actions, choisissez](../README.md#validate-the-samples) Validation du cours Foundry → Exécuter le flux de travail
sur **branche
, sélectionnez** et indiquez un agent existant. Il envoie des requêtes facturables ; `main`il ne déploie aucune ressource. `hosted` Configurez les
variables

et les **secrets** de ce dépôt pour le test rapide : **Type** Nom

| Valeur | Variable | Variable |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Nom de l’agent déployé (par exemple `dev-onboarding` — doit correspondre à votre déploiement) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identité fédérée OIDC pour `azure/login` |

L’identité du runner doit disposer du rôle **Utilisateur Foundry** au niveau de l’étendue du **projet Foundry** pour les opérations Responses et de conversation de cet
exemple. Ce rôle s’appelait auparavant **Azure AI User**;
son ID de rôle n’a pas changé. Utilisez l’ID de rôle pendant le déploiement du changement de nom :

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Exécution locale

Vous pouvez exécuter le même catalogue avant de pousser les modifications. Obtenez un jeton du plan de données limité à
`https://ai.azure.com/` et configurez le runner pour utiliser votre déploiement :

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Codes de sortie : `0` tout a réussi, `1` une assertion a échoué, `2` erreur du runner (catalogue incorrect / jeton).

## Éléments validés

Vérifié le 10 décembre 2026 sur un projet Microsoft Foundry temporaire avec un déploiement `gpt-5.1` .

| Étape | Résultat |
|------|--------|
| `setup_vector_store.py` attend la fin de l’indexation, puis l’agent répond aux questions sur l’annuaire des employés | Exécution en direct |
| Agent hébergé exécuté localement : réponse fondée sur l’annuaire et réponse de programmation | Exécution en direct |
| Déploiement du code source avec l’option A, `show`, `doctor`, deux appels dans une même session, avec rappel du premier tour | Exécution en direct avec une version antérieure de l’ `azure.ai.agents` extension (beta.22) puis de nouveau avec `azd` 1.40.2 et `azure.ai.agents` 1.3.1 |
| Cas de test rapide dans `hosted-agent/tests/smoke-tests.json` sur l’agent déployé | La première exécution a réussi 6 tests sur 7, car l’agent a répondu à une demande hors sujet. Les instructions de portée dans `main.py` ont été renforcées, puis la nouvelle exécution a réussi les 7 tests avec les deux chaînes d’outils |
| Backend ChatKit face à l’agent déployé : réponse en continu, relecture de la conversation après un redémarrage | Exécution en direct avec uniquement la version antérieure de l’extension. Le frontend a été compilé, mais n’a pas été piloté dans un navigateur |
| `azd ai agent delete --force` | Exécution en direct ; l’agent et ses versions ont été supprimés |
| Tests hors ligne (`hosted-agent` 2, `chatkit-server` 4), compilation du conteneur et `/readiness` sonde | Les tests et la compilation du conteneur réussissent localement ; `/readiness` renvoie HTTP 200 et le contrôle d’intégrité Docker réussit. Ces éléments sont configurés comme contrôles CI des demandes d’extraction ; le workflow réécrit n’a pas encore été exécuté sur GitHub |

**Non exécuté:** Option B (`deploy.py` pousser vers votre propre registre et enregistrer l’image), le
job manuel de test rapide GitHub Actions et la compilation du conteneur CI hébergé par GitHub.

## Dépannage

### L’agent ne répond pas
- Vérifiez que l’agent hébergé est déployé et fonctionne dans Microsoft Foundry
- Vérifiez que `HOSTED_AGENT_NAME` correspond à votre déploiement et qu’une version **est active**

### Erreurs de magasin vectoriel
- Assurez-vous que `VECTOR_STORE_ID` est correctement défini
- Vérifiez que le magasin vectoriel contient les données des employés

### Erreurs d’authentification
- Exécutez `az login` pour actualiser les identifiants
- Assurez-vous que vous avez accès au projet Microsoft Foundry

## Ressources

- [Agents hébergés Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exemples auto-hébergés d’OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Action GitHub de test rapide de l’IA](https://github.com/marketplace/actions/ai-smoke-test)
- [Tester rapidement les agents Microsoft Foundry avec GitHub Actions (article de blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Présentation de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agents à invite dans Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utiliser le harnais Microsoft Copilot avec des agents à invite (version préliminaire)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annonce du harnais Microsoft Copilot et résilience des agents hébergés](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents reposant sur le harnais Microsoft Copilot dans Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparer les agents déclaratifs et les agents à moteur personnalisé pour Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Intégration de Microsoft Agent Framework à Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Contrôle d’accès en fonction du rôle dans Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Étapes suivantes

Pour un **agent de test dédié**, exécutez `azd ai agent show --output json` dans la copie initialisée
et confirmez le nom avant l’exécution `azd ai agent delete --force`. Cela supprime **toutes les versions**
et met fin aux sessions de l’agent. Supprimez toutes les conversations de test, le magasin d’
vecteurs **et le fichier source chargé séparément** uniquement si vous les avez créés pour cet exercice.
Supprimez toutes les images que vous avez créées. Supprimez un groupe de ressources de laboratoire dédié
uniquement après avoir confirmé qu’il ne contient aucun projet, modèle ou donnée partagé. Arrêtez les serveurs
locaux et supprimez `chatkit-server/chatkit_onboarding.db` si vous n’avez plus besoin de sa transcription.

Votre agent s’exécute sur une infrastructure gérée par Microsoft. Pour le mettre en production à l’échelle de l’entreprise —
en contrôlant l’emplacement de ses données (résidence des données, réseau privé, utilisation de vos propres services Azure
Cosmos DB / Storage / AI Search) et gouvernance de ses outils — poursuivez avec
**[Leçon 5 : Agents hébergés en production](../lesson-5-hosted-agents-production/README.md)**, qui
explique la différence cruciale entre **les agents hébergés** et **les hôtes de capacités**.

Une fois l’agent déployé, vous pouvez également [l’exécuter selon un calendrier avec des routines](../lesson-10-routines/README.md)
(version préliminaire) et [le surveiller en production](../lesson-12-production-monitoring/README.md).
Pour bloquer les modifications à l’aide de tests rapides et d’évaluations, puis promouvoir une version testée, consultez
[Leçon 13 : CI/CD pour les agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Avertissement** :
Ce document a été traduit à l'aide du service de traduction automatique [Co-op Translator](https://github.com/Azure/co-op-translator). Bien que nous nous efforçions d'assurer l'exactitude, veuillez noter que les traductions automatisées peuvent contenir des erreurs ou des inexactitudes. Le document original dans sa langue native doit être considéré comme la source faisant autorité. Pour les informations critiques, il est recommandé de recourir à une traduction professionnelle réalisée par un humain. Nous ne saurions être tenus responsables des malentendus ou erreurs d'interprétation découlant de l'utilisation de cette traduction.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->