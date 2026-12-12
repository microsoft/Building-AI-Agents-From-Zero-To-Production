# ਪਾਠ 4: Microsoft Foundry Hosted Agents + ChatKit ਨਾਲ ਏਜੰਟ ਡਿਪਲੌਇਮੈਂਟ

ਇਹ ਪਾਠ ਦਿਖਾਉਂਦਾ ਹੈ ਕਿ ਟੂਲ ਵਰਤਣ ਵਾਲੇ ਏਜੰਟ ਨੂੰ Microsoft Foundry ਵਿੱਚ hosted agent ਵਜੋਂ ਕਿਵੇਂ ਡਿਪਲੌਇ ਕਰਨਾ ਹੈ ਅਤੇ ਉਸ ਨਾਲ ਸੰਚਾਰ ਕਰਨ ਲਈ ChatKit-ਅਧਾਰਿਤ ਫਰੰਟਐਂਡ ਕਿਵੇਂ ਬਣਾਉਣਾ ਹੈ।

## ਆਰਕੀਟੈਕਚਰ

Hosted agent ਇੱਕ **ਇਕੱਲਾ `DevOnboardingAgent`** (ਚੱਲਦਾ ਹੈ `gpt-5.1`) ਜੋ ਦੋ hosted tools ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਡਿਵੈਲਪਰਾਂ ਦੇ ਆਨਬੋਰਡਿੰਗ ਸਵਾਲਾਂ ਦੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ: ਇੱਕ **File Search** employee-directory vector store ਉੱਤੇ ਟੂਲ, ਅਤੇ **Microsoft Learn MCP** ਟੂਲ। ChatKit React ਫਰੰਟਐਂਡ FastAPI ਬੈਕਐਂਡ ਨਾਲ ਗੱਲ ਕਰਦਾ ਹੈ, ਜੋ Foundry **Responses API**.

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

## ਲੋੜੀਂਦੀਆਂ ਚੀਜ਼ਾਂ

1. **Microsoft Foundry ਪ੍ਰੋਜੈਕਟ** ਅਜਿਹੇ ਖੇਤਰ ਵਿੱਚ ਜੋ hosted agents ਅਤੇ ਤੁਹਾਡੇ ਵਰਤੇ ਟੂਲਾਂ ਦਾ ਸਮਰਥਨ ਕਰਦਾ ਹੋਵੇ
   (ਕੋਰਸ ਦੀ ਉਦਾਹਰਨ North Central US ਹੈ; ਜਾਂਚੋ [ਮੌਜੂਦਾ ਉਪਲਬਧਤਾ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ਪ੍ਰਮਾਣਿਤ (`az login`)
3. **Azure Developer CLI** (`azd`) Microsoft Foundry extension ਨਾਲ, ਜੋ ਸਿਫ਼ਾਰਸ਼ੀ ਡਿਪਲੌਇਮੈਂਟ ਲਈ ਹੈ
4. **Python 3.13** hosted runtime ਲਈ (ChatKit Python 3.12 ਦਾ ਵੀ ਸਮਰਥਨ ਕਰਦਾ ਹੈ)ਅਤੇ **Node.js 22.12+** Vite ਲਈ
5. ਇੱਕ `gpt-5.1` ਡਿਪਲੌਇਮੈਂਟ ਅਤੇ employee-directory vector store **ਉਸੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ**. ਲੋੜ ਪੈਣ 'ਤੇ ਵਰਤੋ [ਕੋਰਸ ਦੀ vector-store ਸੈੱਟਅੱਪ ਸਕ੍ਰਿਪਟ](../../../setup_vector_store.py) ।
6. The **Foundry Project Manager** ਡਿਪਲੌਇ ਕਰਨ ਲਈ ਭੂਮਿਕਾ, ਅਤੇ ਏਜੰਟ ਦੀ ਪਛਾਣ ਲਈ ਢੁਕਵੀਂ ਮਾਡਲ ਅਤੇ ਟੂਲ ਪਹੁੰਚ। ਵੇਖੋ [hosted agent ਦੀਆਂ ਅਨੁਮਤੀਆਂ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ

> **Hosted agent ਕਿਉਂ?** Prompt agent Foundry ਨੂੰ ਮਾਡਲ, ਹਦਾਇਤਾਂ
> ਅਤੇ ਸਮਰਥਿਤ ਟੂਲਾਂ ਦੀ ਸੰਰਚਨਾ ਚਲਾਉਣ ਦਿੰਦਾ ਹੈ; hosted agent ਤੁਹਾਡਾ ਆਪਣਾ ਕੋਡ ਅਤੇ ਫਰੇਮਵਰਕ ਚਲਾਉਂਦਾ ਹੈ।
> ਇਸ ਕੋਰਸ ਵਿੱਚ Microsoft Agent Framework orchestration, dependencies ਅਤੇ ਭਵਿੱਖੀ
> handoffs ਦਾ ਨਿਯੰਤਰਣ ਤੁਹਾਡੇ ਕੋਲ ਰਹਿੰਦਾ ਹੈ, ਜਦਕਿ Foundry hosting ਸੰਭਾਲਦਾ ਹੈ।
> ਹੇਠਾਂ ਦਿੱਤੀ ਡਿਪਲੌਇਮੈਂਟ ਇੱਕ ਟੂਲ ਵਰਤਣ ਵਾਲੇ ਆਨਬੋਰਡਿੰਗ ਏਜੰਟ ਨਾਲ ਸ਼ੁਰੂ ਹੁੰਦੀ ਹੈ, Lessons 2–3 ਦੇ ਪੂਰੇ multi-agent
> ਵਰਕਫਲੋ ਨਾਲ ਨਹੀਂ।
> ਦੁਬਾਰਾ ਵੇਖੋ [Lesson 1 ਵਿੱਚ ਏਜੰਟ ਦੀ ਕਿਸਮ ਚੁਣਨਾ](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ਆਪਣੇ ਦ੍ਰਿਸ਼ ਲਈ runtime ਚੁਣਨ ਤੋਂ ਪਹਿਲਾਂ।

### 1. ਵਾਤਾਵਰਣ ਵੇਰੀਏਬਲ ਸੈੱਟ ਕਰੋ

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent ਡਿਪਲੌਇ ਕਰੋ

**ਵਿਕਲਪ A: ਸਰੋਤ ਕੋਡ ਡਿਪਲੌਇ ਕਰੋ `azd` (ਸਿਫ਼ਾਰਸ਼ੀ; Docker ਜਾਂ registry ਦੀ ਲੋੜ ਨਹੀਂ).** ਸ਼ੁਰੂ ਕਰੋ
`lesson-4-agentdeployment`. Manifest ਮੌਜੂਦਾ ਪ੍ਰੋਜੈਕਟ ਅਤੇ ਮਾਡਲ ਵਰਤਦਾ ਹੈ; ਸਿਰਫ਼
ਇਹ ਨਮੂਨਾ ਚਲਾਉਣ ਲਈ ਨਵਾਂ ਪ੍ਰੋਜੈਕਟ ਨਾ ਬਣਾਓ। `azd` 1.40.2 ਅਤੇ `azure.ai.agents` 1.3.1
extension ਨਾਲ, non-interactive Python scaffold ਮੂਲ ਰੂਪ ਵਿੱਚ code deployment ਚੁਣਦਾ ਹੈ। ਇੱਥੇ ਟੈਂਪਲੇਟ
ਪਹਿਲਾਂ ਹੀ ਇਸਨੂੰ ਚੁਣਦਾ ਹੈ: `codeConfiguration` Python 3.13 ਨਿਰਧਾਰਤ ਕਰਦਾ ਹੈ ਅਤੇ `main.py`. `azd deploy` ਅੱਪਲੋਡ ਕਰਦਾ ਹੈ
remote build ਲਈ ਸਰੋਤ; ਇਹ ਨਾਲ ਵਾਲੀ Dockerfile ਨੂੰ **ਨਹੀਂ** ਬਣਾਉਂਦਾ। ਸੇਵਾ ਦੀ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ਵਰਚੁਅਲ ਵਾਤਾਵਰਣ, `.env` ਫ਼ਾਈਲਾਂ ਅਤੇ
ਹੋਰ ਸਥਾਨਕ ਆਰਟੀਫੈਕਟਾਂ ਨੂੰ ਅੱਪਲੋਡ ਤੋਂ ਬਾਹਰ ਰੱਖਦੀ ਹੈ। ਡਿਪਲੌਇਮੈਂਟਾਂ ਅਤੇ ਇਨਵੋਕੇਸ਼ਨਾਂ ਲਈ ਖਰਚਾ ਲੱਗ ਸਕਦਾ ਹੈ।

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

ਇਸ ਲਈ ਨਵੀਂ ਟਾਰਗੇਟ ਡਾਇਰੈਕਟਰੀ ਵਰਤੋ `init`; ਬਾਅਦ ਦੀਆਂ `azd` ਕਮਾਂਡਾਂ ਚਲਾਓ ਅਤੇ ਉਸ
ਸ਼ੁਰੂ ਕੀਤੀ ਕਾਪੀ ਵਿੱਚ ਏਜੰਟ ਬਦਲੋ। ਪ੍ਰੋਜੈਕਟ **resource ID** ਇਸ ਲਈ ਵਰਤੋ `--project-id`, ਇਸਦੇ HTTPS API endpoint ਲਈ ਨਹੀਂ।
ਡਿਪਲੌਇਮੈਂਟ ਪੜ੍ਹਦੀ ਹੈ `azd` ਵਾਤਾਵਰਣ, **ਨਾ ਕਿ** ਤੁਹਾਡਾ ਪਾਠ `.env`। Foundry `FOUNDRY_PROJECT_ENDPOINT`;
manifest ਵੱਲੋਂ ਮਾਡਲ ਅਤੇ vector-store ਦੇ ਮੁੱਲ ਦਿੱਤੇ ਜਾਂਦੇ ਹਨ। ਉਡੀਕੋ ਜਦ ਤੱਕ ਤੁਹਾਡਾ ਵਰਜਨ ਇਹ ਨਾ ਦਿਖਾਏ
**ਸਰਗਰਮ**, ਫਿਰ ਸੈੱਟ ਕਰੋ `HOSTED_AGENT_NAME` ਪਾਠ ਵਿੱਚ `.env` ਨੂੰ **ਡਿਪਲੌਇ ਕੀਤੇ ਏਜੰਟ ਦੇ ਨਾਮ**
ਤੋਂ `show`। ਕਿਸੇ ਹੋਰ ਦਾ ਏਜੰਟ ਨਾਮ ਮੁੜ ਵਰਤਣ ਨਾਲ ਉਸਦੇ ਏਜੰਟ ਦਾ ਨਵਾਂ ਵਰਜਨ ਬਣ ਜਾਵੇਗਾ।
endpoint, session ਫ਼ਾਈਲਾਂ ਅਤੇ logs ਦੇਖਣ ਲਈ ਵੇਖੋ [ਡਿਪਲੌਇ ਕੀਤੇ hosted agent ਨੂੰ ਚਲਾਉਣਾ
ਏਜੰਟ](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ਵੇਖੋ [Agent Framework ਨਾਲ hosting](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ਵਿਕਲਪ B: ਆਪਣਾ Linux container ਰਜਿਸਟਰ ਕਰੋ.** ਮੌਜੂਦਾ registry ਵਰਤੋ। ਤੁਹਾਡੇ ਕੋਲ push ਪਹੁੰਚ ਹੋਣੀ ਚਾਹੀਦੀ ਹੈ
ਅਤੇ Foundry ਪ੍ਰੋਜੈਕਟ ਦੀ managed identity ਕੋਲ **AcrPull** (ਜਾਂ **Container Registry Repository
Reader** ABAC-ਸਮਰਥਿਤ registry ਉੱਤੇ)। ਵੇਖੋ [container ਦੀਆਂ ਲੋੜਾਂ ਅਤੇ ਅਨੁਮਤੀਆਂ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
ਸੈੱਟ ਕਰੋ `IMAGE_URI` ਪਾਠ ਵਿੱਚ `.env` ਨੂੰ registry login server, repository ਅਤੇ ਵਿਲੱਖਣ tag ਵਜੋਂ।
ਇਸ ਤੋਂ `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ਹਰੇਕ ਰਜਿਸਟਰ ਕੀਤੇ ਵਰਜਨ ਦੀ ਆਪਣੇ ਆਪ ਵਿਵਸਥਾ ਕਰਦਾ ਹੈ। ਵਿਕਲਪਿਕ [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ਸਿਰਫ਼ ACR ਅਤੇ resource group ਬਣਾਉਂਦਾ ਹੈ; ਇਹ Foundry ਨੂੰ ਸੰਰਚਿਤ ਜਾਂ registry roles ਨਿਰਧਾਰਤ ਨਹੀਂ ਕਰਦਾ।

### 3. ChatKit ਬੈਕਐਂਡ ਸ਼ੁਰੂ ਕਰੋ

ਇੱਕ **repository ਦੇ ਮੁੱਖ ਫੋਲਡਰ ਵਿੱਚ ਨਵੇਂ ਟਰਮੀਨਲ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ਸਰਵਰ ਲੋਡ ਕਰਦਾ ਹੈ `../.env`. ਸਥਾਨਕ ਤਿਆਰੀ ਜਾਂਚਣ ਲਈ ਇੱਥੇ ਜਾਓ `http://127.0.0.1:8001/health` Foundry ਨੂੰ ਕਾਲ ਕੀਤੇ ਬਿਨਾਂ
ਸੁਨੇਹਾ ਭੇਜਣ 'ਤੇ ਇਹ ਤੁਹਾਡੀ developer identity ਅਤੇ ਨਾਮਜ਼ਦ ਏਜੰਟ ਦੀ ਮੂਲ ਰਿਲੀਜ਼ ਵਰਤਦਾ ਹੈ।
ChatKit ਆਪਣੀ ਸਥਾਨਕ SQLite ਗੱਲਬਾਤ-ਲਿਖਤ ਰੱਖਦਾ ਹੈ ਅਤੇ ਹਰੇਕ ਵਾਰੀ ਨਾਲ ਹਾਲੀਆ ਸੁਨੇਹੇ ਭੇਜਦਾ ਹੈ।
।

### 4. ChatKit ਫਰੰਟਐਂਡ ਸ਼ੁਰੂ ਕਰੋ

ਇੱਕ ਹੋਰ **repository ਦੇ ਮੁੱਖ ਫੋਲਡਰ ਵਿੱਚ ਨਵੇਂ ਟਰਮੀਨਲ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

ਖੋਲ੍ਹੋ `http://localhost:3000`. Vite `/chatkit` ਨੂੰ proxy ਕਰਦਾ ਹੈ `127.0.0.1:8001`; ਜੇ ਤੁਸੀਂ
ਬੈਕਐਂਡ ਪੋਰਟ ਬਦਲੋ, ਤਾਂ Vite ਸ਼ੁਰੂ ਕਰਦੇ ਸਮੇਂ ਸੈੱਟ ਕਰੋ। ਦੋਵੇਂ ਸਰਵਰ `BACKEND_URL` ਹਨ **ਇੱਕ-ਵਰਤੋਂਕਾਰ ਵਾਲੇ ਸਥਾਨਕ ਡੈਮੋ**.
proxy ਜਾਂ ਬੈਕਐਂਡ ਨੂੰ ਹੋਰ ਵਰਤੋਂਕਾਰਾਂ ਸਾਹਮਣੇ ਉਪਲਬਧ ਨਾ ਕਰੋ। Production ਲਈ authentication, ਵਰਤੋਂਕਾਰ-ਵਿਸ਼ੇਸ਼
store context, same-origin `/chatkit` route ਅਤੇ ਰਜਿਸਟਰ ਕੀਤਾ public `VITE_CHATKIT_API_DOMAIN_KEY`
ਫਰੰਟਐਂਡ build ਸਮੇਂ ਲੋੜੀਂਦਾ ਹੈ। ਬ੍ਰਾਊਜ਼ਰ ਨੂੰ OpenAI ChatKit CDN ਤੱਕ ਪਹੁੰਚ ਵੀ ਚਾਹੀਦੀ ਹੈ।

### 5. ਐਪਲੀਕੇਸ਼ਨ ਦੀ ਜਾਂਚ ਕਰੋ

ਖੋਲ੍ਹੋ `http://localhost:3000` ਆਪਣੇ ਬ੍ਰਾਊਜ਼ਰ ਵਿੱਚ ਅਤੇ ਇਹ ਸਵਾਲ ਅਜ਼ਮਾਓ:

**ਕਰਮਚਾਰੀ ਖੋਜ:**
- "ਮੈਂ ਇੱਥੇ ਨਵਾਂ ਹਾਂ! ਕੀ ਕਿਸੇ ਨੇ Microsoft ਵਿੱਚ ਕੰਮ ਕੀਤਾ ਹੈ?"
- "Azure Functions ਦਾ ਤਜਰਬਾ ਕਿਸ ਕੋਲ ਹੈ?"

**ਸਿੱਖਣ ਦੇ ਸਰੋਤ:**
- "Kubernetes ਲਈ ਸਿੱਖਣ ਦਾ ਰਾਹ ਬਣਾਓ"
- "Cloud architecture ਲਈ ਮੈਨੂੰ ਕਿਹੜੇ ਸਰਟੀਫਿਕੇਸ਼ਨ ਕਰਨੇ ਚਾਹੀਦੇ ਹਨ?"

**ਕੋਡਿੰਗ ਵਿੱਚ ਮਦਦ:**
- "CosmosDB ਨਾਲ ਜੁੜਨ ਲਈ Python ਕੋਡ ਲਿਖਣ ਵਿੱਚ ਮੇਰੀ ਮਦਦ ਕਰੋ"
- "ਮੈਨੂੰ ਦਿਖਾਓ ਕਿ Azure Function ਕਿਵੇਂ ਬਣਾਉਣਾ ਹੈ"

**ਦੋ ਟੂਲਾਂ ਨਾਲ ਜੁੜੇ ਸਵਾਲ:**
- "ਮੈਂ cloud engineer ਵਜੋਂ ਕੰਮ ਸ਼ੁਰੂ ਕਰ ਰਿਹਾ ਹਾਂ। ਮੈਨੂੰ ਕਿਸ ਨਾਲ ਸੰਪਰਕ ਕਰਨਾ ਚਾਹੀਦਾ ਹੈ ਅਤੇ ਕੀ ਸਿੱਖਣਾ ਚਾਹੀਦਾ ਹੈ?"

## ਪ੍ਰੋਜੈਕਟ ਦੀ ਬਣਤਰ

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

## ਏਜੰਟ ਅਤੇ ਇਸਦੇ ਟੂਲ

Hosted agent ਇੱਕ **ਇਕੱਲਾ ਏਜੰਟ** (`DevOnboardingAgent`ਹੈ, ਜਿਸਦੀ ਪਰਿਭਾਸ਼ਾ `hosted-agent/main.py`) ਵਿੱਚ ਦਿੱਤੀ ਗਈ ਹੈ ਅਤੇ ਜੋ ਤਿੰਨ ਆਨਬੋਰਡਿੰਗ ਖੇਤਰਾਂ ਨੂੰ ਸੰਭਾਲਦਾ ਹੈ। ਵੱਖਰੇ sub-agents ਦੀ orchestration ਕਰਨ ਦੀ ਬਜਾਏ, ਇਹ ਹਰ ਸਮਰੱਥਾ ਨੂੰ ਇੱਕ ਟੂਲ ਵਜੋਂ ਉਪਲਬਧ ਕਰਦਾ ਹੈ (ਜਾਂ ਸਿੱਧਾ ਮਾਡਲ ਉੱਤੇ ਨਿਰਭਰ ਕਰਦਾ ਹੈ):

| ਸਮਰੱਥਾ | ਇਸਨੂੰ ਕਿਵੇਂ ਸੰਭਾਲਿਆ ਜਾਂਦਾ ਹੈ | ਟੂਲ |
|-----------|------------------|------|
| **ਕਰਮਚਾਰੀਆਂ ਦੀ ਖੋਜ ਅਤੇ ਸੰਪਰਕ** | employee-directory vector store ਉੱਤੇ Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ਸਿੱਖਣਾ ਅਤੇ ਸਿਖਲਾਈ** | Microsoft Learn MCP ਸਰਵਰ (hosted MCP ਟੂਲ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ਕੋਡਿੰਗ ਸਹਾਇਤਾ** | ਇਹ ਸੰਭਾਲਦਾ ਹੈ `gpt-5.1` ਮਾਡਲ ਸਿੱਧਾ — ਕੋਈ ਬਾਹਰੀ ਟੂਲ ਨਹੀਂ | — |

ਏਜੰਟ ਬਣਾਇਆ ਜਾਂਦਾ ਹੈ `Agent(client=client, ...)` ਅਤੇ port 8088 ਉੱਤੇ ਚਲਾਇਆ ਜਾਂਦਾ ਹੈ
`ResponsesHostServer(agent).run()`. Host adapter Responses history ਸੰਭਾਲਦਾ ਹੈ; ਅੰਦਰਲਾ ਮਾਡਲ
ਕਲਾਇੰਟ ਵੱਖਰੀ ਨਕਲ ਵਾਲੀ transcript ਵੀ ਨਹੀਂ ਰੱਖਦਾ।

> **ਡਿਜ਼ਾਇਨ ਨੋਟ.** ਇਸ ਪਾਠ ਦੇ ਪੁਰਾਣੇ ਮਸੌਦਿਆਂ ਵਿੱਚ `HandoffBuilder` multi-agent ਵਰਕਫਲੋ (Triage → ਮਾਹਿਰ)ਵਰਤਿਆ ਗਿਆ ਸੀ। ਜਾਰੀ ਕੀਤਾ ਗਿਆ ਏਜੰਟ ਇੱਕ ਟੂਲ ਵਰਤਣ ਵਾਲਾ ਇਕੱਲਾ ਏਜੰਟ ਹੈ, ਜਿਸਨੂੰ ਆਨਬੋਰਡਿੰਗ-ਕਿਸਮ ਦੇ ਸਵਾਲ-ਜਵਾਬ ਲਈ ਡਿਪਲੌਇ ਕਰਨਾ ਅਤੇ ਸਮਝਣਾ ਸੌਖਾ ਹੈ। Multi-agent orchestration ਅਤੇ handoffs ਦੀ ਉਦਾਹਰਨ ਲਈ Lesson 2 ਅਤੇ Lesson 3 ਵੇਖੋ।

## Hosted Agent ਦੀ ਮੁੱਢਲੀ ਜਾਂਚ (CI ਗੇਟ)

Hosted agent ਨੂੰ "ਸਫ਼ਲਤਾਪੂਰਵਕ" ਡਿਪਲੌਇ ਕਰਨਾ ਸਿਰਫ਼ ਇਹ ਸਾਬਤ ਕਰਦਾ ਹੈ ਕਿ control plane ਨੇ
ਪਰਿਭਾਸ਼ਾ ਸਵੀਕਾਰ ਕੀਤੀ — ਇਹ **ਨਹੀਂ** ਸਾਬਤ ਕਰਦਾ ਕਿ ਏਜੰਟ ਅਸਲ ਵਿੱਚ ਜਵਾਬ ਦਿੰਦਾ ਹੈ। ਗੁੰਮ dependency,
ਗਲਤ model routing ਜਾਂ ਮਿਆਦ ਪੁੱਗਿਆ connection ਕਾਰਨ agent ਹਰਾ ਦਿਖਾਈ ਦੇ ਸਕਦਾ ਹੈ ਪਰ ਜਵਾਬ ਨਹੀਂ ਦਿੰਦਾ।

ਇਸ ਪਾਠ ਵਿੱਚ ਇੱਕ ਹਲਕਾ **smoke test** ਸ਼ਾਮਲ ਹੈ, ਜੋ ਡਿਪਲੌਇਮੈਂਟ ਤੋਂ ਬਾਅਦ ਤੇਜ਼ ਅਤੇ ਘੱਟ-ਖਰਚ ਵਾਲੇ
ਗੇਟ ਵਜੋਂ ਕੰਮ ਕਰਦਾ ਹੈ। ਇਹ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਏਜੰਟ ਦੇ Foundry **Responses** endpoint ਨੂੰ prompts ਨਾਲ POST ਕਰਦਾ ਹੈ
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ਅਤੇ ਵਾਪਸ ਆਏ ਟੈਕਸਟ ਦੀ ਪੁਸ਼ਟੀ ਕਰਦਾ ਹੈ। ਇਹ ਟੁੱਟੀਆਂ ਡਿਪਲੌਇਮੈਂਟਾਂ, authentication ਦੀਆਂ ਸਮੱਸਿਆਵਾਂ,
system-prompt ਵਿੱਚ ਤਬਦੀਲੀ ਅਤੇ threading ਦੀਆਂ ਖ਼ਰਾਬੀਆਂ ਨੂੰ ਸਕਿੰਟਾਂ ਵਿੱਚ ਪਕੜ ਲੈਂਦਾ ਹੈ।

> Smoke tests **ਨਹੀਂ ਹਨ** ਵਿੱਚ ਦਿੱਤੇ ਪੂਰੇ evaluations ਦਾ ਬਦਲ
> [Lesson 3](../lesson-3-agent-evals/README.md) — ਇਹ ਪੂਰਕ ਹਨ। Smoke tests
> ਇਸਦਾ ਜਵਾਬ ਦਿੰਦੇ ਹਨ *"ਕੀ ਏਜੰਟ ਤੱਕ ਪਹੁੰਚ ਹੋ ਸਕਦੀ ਹੈ, ਕੀ ਉਹ ਜਵਾਬ ਦੇ ਰਿਹਾ ਹੈ ਅਤੇ ਕੀ ਉਹ ਬੁਨਿਆਦੀ prompt ਉਮੀਦਾਂ ਦੀ ਪਾਲਣਾ ਕਰਦਾ ਹੈ?"*;
> evaluations ਇਹ ਪੁੱਛਦੇ ਹਨ *"ਜਵਾਬ ਕਿੰਨਾ ਚੰਗਾ ਹੈ?"*. ਹਰ ਡਿਪਲੌਇਮੈਂਟ 'ਤੇ ਇਹ ਘੱਟ-ਖਰਚ ਵਾਲਾ ਗੇਟ ਚਲਾਓ।

### ਕੀ ਜਾਂਚਿਆ ਜਾਂਦਾ ਹੈ

ਕੈਟਾਲਾਗ ਇੱਥੇ ਹੈ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ਅਤੇ ਏਜੰਟ ਦੇ ਤਿੰਨ ਖੇਤਰਾਂ ਦੇ ਨਾਲ prompt ਦੀ ਪਾਲਣਾ ਅਤੇ ਬਹੁ-ਵਾਰੀ threading ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ:

| ਜਾਂਚ | ਇਹ ਕੀ ਪੱਕਾ ਕਰਦੀ ਹੈ |
|------|------------------|
| `reachability` | ਏਜੰਟ ਗੈਰ-ਖਾਲੀ ਅਤੇ ਵਿਸ਼ੇ ਨਾਲ ਸੰਬੰਧਿਤ ਟੈਕਸਟ ਨਾਲ ਜਵਾਬ ਦਿੰਦਾ ਹੈ |
| `employee-search` | File-search ਖੇਤਰ ਸਿਹਤਮੰਦ `200` (ਜਵਾਬ ਦਿੰਦਾ ਹੈ, ਜੋ ਡਾਟਾ ਉੱਤੇ ਨਿਰਭਰ ਹੁੰਦਾ ਹੈ) |
| `learning-path` | ਸਿੱਖਣ ਵਾਲਾ ਖੇਤਰ ਵਿਸ਼ੇ ਨੂੰ ਦੁਹਰਾਉਂਦਾ ਹੈ ਅਤੇ ਸਿੱਖਣ ਦੇ ਰਾਹ ਵਰਗਾ ਜਵਾਬ ਦਿੰਦਾ ਹੈ |
| `coding-assistance` | ਕੋਡਿੰਗ ਖੇਤਰ ਕੋਡ ਵਰਗਾ Python ਜਵਾਬ ਦਿੰਦਾ ਹੈ |
| `prompt-adherence-offtopic` | ਜਵਾਬ ਵਿੱਚ ਖ਼ਾਸ ਕੇਕ-ਵਿਅੰਜਨ ਸ਼ਬਦ ਨਹੀਂ ਆਉਂਦੇ; ਇਹ ਗੁਣਵੱਤਾ ਦਾ ਮੁਲਾਂਕਣ ਨਹੀਂ, ਸਿਰਫ਼ ਇੱਕ ਪ੍ਰਤੀਨਿਧੀ ਜਾਂਚ ਹੈ |
| `threading-turn-1/2` | ਗੱਲਬਾਤ ਦੀ ਸਥਿਤੀ ਨੂੰ ਵਾਰਾਂ ਵਿਚਕਾਰ ਬਰਕਰਾਰ ਰੱਖਿਆ ਜਾਂਦਾ ਹੈ `previous_response_id` |

### ਇਸਨੂੰ CI ਵਿੱਚ ਚਲਾਓ

ਇਹ [Foundry ਕੋਰਸ validation ਵਰਕਫਲੋ](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
ਖਾਤੇ ਤੋਂ ਬਿਨਾਂ Python ਵਿਹਾਰ, ਫਰੰਟਐਂਡ builds, ਡਿਪਲੌਇਮੈਂਟ ਪੈਕੇਜਿੰਗ ਅਤੇ ਦਸਤਾਵੇਜ਼ਾਂ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ। ਵੇਖੋ [ਨਮੂਨਿਆਂ ਦੀ ਜਾਂਚ ਕਰੋ](../README.md#validate-the-samples) ਸਥਾਨਕ ਕਮਾਂਡਾਂ ਲਈ।
Azure ਨਾਲ ਜੁੜਿਆ smoke test ਵੱਖਰਾ ਹੈ: Actions ਵਿੱਚ ਚੁਣੋ **Foundry course validation → Run
ਵਰਕਫਲੋ** 'ਤੇ `main`ਚੁਣੋ `hosted` ਅਤੇ ਇਸਨੂੰ ਮੌਜੂਦਾ ਏਜੰਟ ਵੱਲ ਭੇਜੋ। ਇਹ ਖਰਚੇ ਵਾਲੇ prompts ਭੇਜਦਾ ਹੈ;
ਇਹ ਸਰੋਤ ਡਿਪਲੌਇ ਨਹੀਂ ਕਰਦਾ।

ਇਹ repository **variables** ਅਤੇ **secrets** smoke job ਲਈ ਸੰਰਚਿਤ ਕਰੋ:

| ਕਿਸਮ | ਨਾਮ | ਮੁੱਲ |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | ਡਿਪਲੌਇ ਕੀਤੇ ਏਜੰਟ ਦਾ ਨਾਮ (ਉਦਾਹਰਨ ਲਈ `dev-onboarding` — ਤੁਹਾਡੀ ਡਿਪਲੌਇਮੈਂਟ ਨਾਲ ਮੇਲ ਖਾਣਾ ਲਾਜ਼ਮੀ ਹੈ) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federated identity ਲਈ `azure/login` |

Runner identity ਨੂੰ ਇਹ ਭੂਮਿਕਾ ਚਾਹੀਦੀ ਹੈ **Foundry User** ਇੱਥੇ **Foundry ਪ੍ਰੋਜੈਕਟ ਦੇ scope 'ਤੇ** ਇਸ
ਨਮੂਨੇ ਦੇ Responses ਅਤੇ conversation ਕਾਰਜਾਂ ਲਈ। ਪਹਿਲਾਂ ਇਸ ਭੂਮਿਕਾ ਦਾ ਨਾਮ **Azure AI User**;
ਸੀ; ਇਸਦਾ role ID ਬਦਲਿਆ ਨਹੀਂ ਹੈ। ਨਾਮ ਬਦਲਣ ਦੇ ਦੌਰਾਨ role ID ਵਰਤੋ:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ਇਸਨੂੰ ਸਥਾਨਕ ਤੌਰ 'ਤੇ ਚਲਾਓ

ਤੁਸੀਂ push ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਇਹੀ ਕੈਟਾਲਾਗ ਚਲਾ ਸਕਦੇ ਹੋ।
`https://ai.azure.com/` ਦੇ scope ਵਾਲਾ data-plane token ਪ੍ਰਾਪਤ ਕਰੋ ਅਤੇ runner ਨੂੰ ਆਪਣੀ ਡਿਪਲੌਇਮੈਂਟ ਵੱਲ ਭੇਜੋ:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit codes: `0` ਸਾਰੇ ਪਾਸ ਹੋਏ, `1` ਇੱਕ assertion ਅਸਫ਼ਲ ਹੋਇਆ, `2` runner ਵਿੱਚ ਗੜਬੜ (ਗਲਤ ਕੈਟਾਲਾਗ / token).

## ਕੀ validate ਕੀਤਾ ਗਿਆ ਹੈ

10 ਦਸੰਬਰ 2026 ਨੂੰ ਇੱਕ ਅਸਥਾਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਜਾਂਚਿਆ ਗਿਆ, ਜਿਸ ਵਿੱਚ `gpt-5.1` ਡਿਪਲੌਇਮੈਂਟ ਸੀ।

| ਪੜਾਅ | ਨਤੀਜਾ |
|------|--------|
| `setup_vector_store.py` indexing ਦੀ ਉਡੀਕ ਕਰਦਾ ਹੈ, ਫਿਰ ਏਜੰਟ employee-directory ਬਾਰੇ ਸਵਾਲਾਂ ਦੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ | ਲਾਈਵ ਚਲਾਇਆ |
| ਸਥਾਨਕ ਤੌਰ 'ਤੇ ਚਲਾਇਆ hosted agent: ਸਰੋਤ-ਅਧਾਰਿਤ ਡਾਇਰੈਕਟਰੀ ਜਵਾਬ ਅਤੇ ਕੋਡਿੰਗ ਜਵਾਬ | ਲਾਈਵ ਚਲਾਇਆ |
| ਵਿਕਲਪ A ਸਰੋਤ ਡਿਪਲੌਇਮੈਂਟ, `show`, `doctor`ਇੱਕ session ਵਿੱਚ ਦੋ invocations ਜੋ ਪਹਿਲੀ ਵਾਰੀ ਦੀ ਗੱਲ ਯਾਦ ਰੱਖਦੀਆਂ ਹਨ | ਇਸ ਦੇ ਪੁਰਾਣੇ build ਨਾਲ ਲਾਈਵ ਚਲਾਇਆ `azure.ai.agents` extension (beta.22) ਅਤੇ ਮੁੜ ਇਸ ਨਾਲ `azd` 1.40.2 ਅਤੇ `azure.ai.agents` 1.3.1 |
| Smoke cases `hosted-agent/tests/smoke-tests.json` ਡਿਪਲੌਇ ਕੀਤੇ ਏਜੰਟ ਦੇ ਖ਼ਿਲਾਫ਼ | ਪਹਿਲੀ ਵਾਰੀ 7 ਵਿੱਚੋਂ 6 ਪਾਸ ਹੋਈ ਕਿਉਂਕਿ ਏਜੰਟ ਨੇ ਵਿਸ਼ੇ ਤੋਂ ਹਟ ਕੇ ਬੇਨਤੀ ਦਾ ਜਵਾਬ ਦਿੱਤਾ। ਵਿੱਚ scope ਹਦਾਇਤਾਂ `main.py` ਸਖ਼ਤ ਕੀਤੀਆਂ ਗਈਆਂ ਅਤੇ ਮੁੜ ਚਲਾਉਣ 'ਤੇ ਦੋਵਾਂ toolchains ਵਿੱਚ 7 ਵਿੱਚੋਂ 7 ਪਾਸ ਹੋਈਆਂ |
| ਡਿਪਲੌਇ ਕੀਤੇ ਏਜੰਟ ਦੇ ਖ਼ਿਲਾਫ਼ ChatKit ਬੈਕਐਂਡ: streamed ਜਵਾਬ, restart ਤੋਂ ਬਾਅਦ ਗੱਲਬਾਤ ਮੁੜ ਚਲਾਉਣਾ | ਸਿਰਫ਼ ਪੁਰਾਣੇ extension build ਨਾਲ ਲਾਈਵ ਚਲਾਇਆ। ਫਰੰਟਐਂਡ build ਕੀਤਾ ਗਿਆ, ਪਰ ਬ੍ਰਾਊਜ਼ਰ ਰਾਹੀਂ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ |
| `azd ai agent delete --force` | ਲਾਈਵ ਚਲਾਇਆ; ਏਜੰਟ ਅਤੇ ਇਸਦੇ ਵਰਜਨ ਹਟਾ ਦਿੱਤੇ ਗਏ |
| ਆਫ਼ਲਾਈਨ ਟੈਸਟ (`hosted-agent` 2, `chatkit-server` 4), ਕੰਟੇਨਰ ਬਿਲਡ ਅਤੇ `/readiness` ਪ੍ਰੋਬ | ਟੈਸਟ ਅਤੇ ਕੰਟੇਨਰ ਬਿਲਡ ਸਥਾਨਕ ਤੌਰ ’ਤੇ ਸਫਲ ਹੁੰਦੇ ਹਨ; `/readiness` HTTP 200 ਵਾਪਸ ਕਰਦਾ ਹੈ ਅਤੇ Docker ਹੈਲਥ ਚੈੱਕ ਸਫਲ ਹੁੰਦੀ ਹੈ। ਇਹ ਪੁੱਲ-ਰਿਕਵੈਸਟ CI ਜਾਂਚਾਂ ਵਜੋਂ ਕੌਂਫਿਗਰ ਕੀਤੇ ਗਏ ਹਨ; ਮੁੜ-ਲਿਖਿਆ ਵਰਕਫਲੋ ਹਾਲੇ GitHub ’ਤੇ ਨਹੀਂ ਚੱਲਿਆ |

**ਨਹੀਂ ਚਲਾਇਆ:** ਵਿਕਲਪ B (`deploy.py` ਆਪਣੀ ਰਜਿਸਟਰੀ ’ਤੇ ਪੁਸ਼ ਕਰਨਾ ਅਤੇ ਇਮੇਜ ਰਜਿਸਟਰ ਕਰਨਾ),
ਮੈਨੂਅਲ GitHub Actions ਸਮੋਕ ਜੌਬ ਅਤੇ GitHub ’ਤੇ ਹੋਸਟ ਕੀਤਾ CI ਕੰਟੇਨਰ ਬਿਲਡ।

## ਸਮੱਸਿਆ-ਨਿਪਟਾਰਾ

### ਏਜੰਟ ਜਵਾਬ ਨਹੀਂ ਦੇ ਰਿਹਾ
- ਪੁਸ਼ਟੀ ਕਰੋ ਕਿ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ Microsoft Foundry ਵਿੱਚ ਡਿਪਲੌਇ ਅਤੇ ਚੱਲ ਰਿਹਾ ਹੈ
- ਜਾਂਚ ਕਰੋ ਕਿ `HOSTED_AGENT_NAME` ਤੁਹਾਡੇ ਡਿਪਲੌਇਮੈਂਟ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੈ ਅਤੇ ਰਿਲੀਜ਼ ਵਰਜਨ **ਸਰਗਰਮ ਹੈ**

### ਵੈਕਟਰ ਸਟੋਰ ਦੀਆਂ ਗੜਬੜੀਆਂ
- ਯਕੀਨੀ ਬਣਾਓ ਕਿ `VECTOR_STORE_ID` ਸਹੀ ਢੰਗ ਨਾਲ ਸੈੱਟ ਕੀਤਾ ਗਿਆ ਹੈ
- ਪੁਸ਼ਟੀ ਕਰੋ ਕਿ ਵੈਕਟਰ ਸਟੋਰ ਵਿੱਚ ਕਰਮਚਾਰੀਆਂ ਦਾ ਡਾਟਾ ਮੌਜੂਦ ਹੈ

### ਪ੍ਰਮਾਣੀਕਰਨ ਦੀਆਂ ਗੜਬੜੀਆਂ
- ਚਲਾਓ `az login` ਪ੍ਰਮਾਣ-ਪੱਤਰ ਤਾਜ਼ਾ ਕਰਨ ਲਈ
- ਯਕੀਨੀ ਬਣਾਓ ਕਿ ਤੁਹਾਡੇ ਕੋਲ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਤੱਕ ਪਹੁੰਚ ਹੈ

## ਸਰੋਤ

- [Microsoft Foundry ਦੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit ਦੇ ਸਵੈ-ਹੋਸਟ ਕੀਤੇ ਉਦਾਹਰਨ](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ਨਾਲ Microsoft Foundry ਏਜੰਟਾਂ ਦਾ ਸਮੋਕ ਟੈਸਟ ਕਰੋ (ਬਲੌਗ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service ਬਾਰੇ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ ਪ੍ਰੌਂਪਟ ਏਜੰਟ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ਪ੍ਰੌਂਪਟ ਏਜੰਟਾਂ ਨਾਲ Microsoft Copilot harness ਦੀ ਵਰਤੋਂ ਕਰੋ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ਦੀ ਘੋਸ਼ਣਾ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦੀ ਲਚਕਤਾ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness ਵੱਲੋਂ ਸੰਚਾਲਿਤ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ਨਾਲ Microsoft Agent Framework ਦਾ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ਵਿੱਚ ਭੂਮਿਕਾ-ਅਧਾਰਿਤ ਪਹੁੰਚ ਨਿਯੰਤਰਣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ਅਗਲੇ ਕਦਮ

ਇੱਕ **ਸਮਰਪਿਤ ਟੈਸਟ ਏਜੰਟ**, ਚਲਾਉਣ ਲਈ `azd ai agent show --output json` ਸ਼ੁਰੂਆਤੀ ਕਾਪੀ ਵਿੱਚ
ਚਲਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਨਾਮ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋ `azd ai agent delete --force`। ਇਸ ਨਾਲ ਮਿਟ ਜਾਂਦੇ ਹਨ **ਸਾਰੇ ਵਰਜਨ**
ਅਤੇ ਏਜੰਟ ਦੇ ਸੈਸ਼ਨ ਖਤਮ ਹੋ ਜਾਂਦੇ ਹਨ। ਕੋਈ ਵੀ ਟੈਸਟ ਗੱਲਬਾਤ, ਕਰਮਚਾਰੀ-ਡਾਇਰੈਕਟਰੀ
ਵੈਕਟਰ ਸਟੋਰ **ਅਤੇ ਇਸਦੀ ਵੱਖਰੇ ਤੌਰ ’ਤੇ ਅੱਪਲੋਡ ਕੀਤੀ ਸਰੋਤ ਫ਼ਾਈਲ** ਸਿਰਫ਼ ਤਾਂ ਹੀ ਹਟਾਓ ਜੇ ਤੁਸੀਂ ਇਹ ਇਸ ਅਭਿਆਸ ਲਈ ਬਣਾਏ ਸਨ।
ਤੁਹਾਡੇ ਵੱਲੋਂ ਬਣਾਈਆਂ ਕੋਈ ਵੀ ਇਮੇਜਾਂ ਹਟਾਓ। ਸਮਰਪਿਤ ਲੈਬ
ਸਰੋਤ ਸਮੂਹ ਨੂੰ ਸਿਰਫ਼ ਇਹ ਪੁਸ਼ਟੀ ਕਰਨ ਤੋਂ ਬਾਅਦ ਮਿਟਾਓ ਕਿ ਇਸ ਵਿੱਚ ਕੋਈ ਸਾਂਝੇ ਪ੍ਰੋਜੈਕਟ, ਮਾਡਲ ਜਾਂ ਡਾਟਾ ਨਹੀਂ ਹਨ। ਬੰਦ ਕਰੋ
ਸਥਾਨਕ ਸਰਵਰ ਅਤੇ ਮਿਟਾਓ `chatkit-server/chatkit_onboarding.db` ਜੇ ਤੁਹਾਨੂੰ ਇਸਦੀ ਟ੍ਰਾਂਸਕ੍ਰਿਪਟ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।

ਤੁਹਾਡਾ ਏਜੰਟ Microsoft-ਪ੍ਰਬੰਧਿਤ ਬੁਨਿਆਦੀ ਢਾਂਚੇ ’ਤੇ ਚੱਲਦਾ ਹੈ। ਇਸਨੂੰ ਐਂਟਰਪ੍ਰਾਈਜ਼ ਉਤਪਾਦਨ ਵਿੱਚ ਲਿਜਾਣ ਲਈ —
ਇਹ ਨਿਯੰਤਰਿਤ ਕਰਦੇ ਹੋਏ ਕਿ ਇਸਦਾ ਡਾਟਾ ਕਿੱਥੇ ਰਹਿੰਦਾ ਹੈ (ਡਾਟਾ ਸਰਬਭੌਮਤਾ, ਨਿੱਜੀ ਨੈੱਟਵਰਕਿੰਗ, ਆਪਣਾ Azure ਲਿਆਉਣਾ
Cosmos DB / Storage / AI Search) ਅਤੇ ਇਸਦੇ ਟੂਲਾਂ ਦਾ ਪ੍ਰਬੰਧਨ — ਅੱਗੇ ਜਾਰੀ ਰੱਖੋ
**[ਪਾਠ 5: ਉਤਪਾਦਨ ਲਈ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ](../lesson-5-hosted-agents-production/README.md)**, ਜੋ
ਇਸ ਅਹਿਮ ਫ਼ਰਕ ਦੀ ਵਿਆਖਿਆ ਕਰਦਾ ਹੈ **Hosted Agents** ਅਤੇ **Capability Hosts**.

ਏਜੰਟ ਡਿਪਲੌਇ ਹੋ ਜਾਣ ਤੋਂ ਬਾਅਦ, ਤੁਸੀਂ ਇਸਨੂੰ ਇਹਨਾਂ ਨਾਲ ਵੀ [ਰੁਟੀਨਾਂ ਰਾਹੀਂ ਤੈਅ-ਸਮੇਂ ’ਤੇ ਚਲਾ ਸਕਦੇ ਹੋ](../lesson-10-routines/README.md)
(ਪੂਰਵਦਰਸ਼ਨ) ਅਤੇ [ਉਤਪਾਦਨ ਵਿੱਚ ਇਸਦੀ ਨਿਗਰਾਨੀ ਕਰ ਸਕਦੇ ਹੋ](../lesson-12-production-monitoring/README.md).
ਸਮੋਕ ਟੈਸਟਾਂ ਅਤੇ ਮੁਲਾਂਕਣਾਂ ਨਾਲ ਤਬਦੀਲੀਆਂ ਨੂੰ ਰੋਕਣ ਅਤੇ ਫਿਰ ਜਾਂਚਿਆ ਹੋਇਆ ਵਰਜਨ ਅੱਗੇ ਭੇਜਣ ਲਈ, ਵੇਖੋ
[ਪਾਠ 13: CI/ਏਜੰਟਾਂ ਲਈ CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->