# ਪਾਠ 4: Microsoft Foundry Hosted Agents + ChatKit ਨਾਲ ਏਜੰਟ ਦੀ ਤੈਨਾਤੀ

ਇਸ ਪਾਠ ਵਿੱਚ ਦਿਖਾਇਆ ਗਿਆ ਹੈ ਕਿ ਟੂਲ ਵਰਤਣ ਵਾਲੇ ਏਜੰਟ ਨੂੰ Microsoft Foundry ਵਿੱਚ hosted agent ਵਜੋਂ ਕਿਵੇਂ ਤੈਨਾਤ ਕਰਨਾ ਹੈ ਅਤੇ ਉਸ ਨਾਲ ਗੱਲਬਾਤ ਕਰਨ ਲਈ ChatKit-ਆਧਾਰਿਤ ਫਰੰਟਐਂਡ ਕਿਵੇਂ ਬਣਾਉਣਾ ਹੈ।

## ਆਰਕੀਟੈਕਚਰ

Hosted agent ਇੱਕ **ਇਕੱਲਾ `DevOnboardingAgent`** (ਜੋ ਚੱਲਦਾ ਹੈ `gpt-5.1`) ਹੈ, ਜੋ ਦੋ hosted ਟੂਲਾਂ ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਡਿਵੈਲਪਰ ਆਨਬੋਰਡਿੰਗ ਦੇ ਸਵਾਲਾਂ ਦੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ: ਇੱਕ **File Search** ਟੂਲ ਜੋ ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਦੇ ਵੈਕਟਰ ਸਟੋਰ ਉੱਤੇ ਕੰਮ ਕਰਦਾ ਹੈ, ਅਤੇ **Microsoft Learn MCP** ਟੂਲ। ਇੱਕ ChatKit React ਫਰੰਟਐਂਡ FastAPI ਬੈਕਐਂਡ ਨਾਲ ਗੱਲ ਕਰਦਾ ਹੈ, ਜੋ Foundry ਦੀ **Responses API ਰਾਹੀਂ ਏਜੰਟ ਨੂੰ ਕਾਲ ਕਰਦਾ ਹੈ**.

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

## ਪੂਰਵ-ਲੋੜਾਂ

1. **Microsoft Foundry ਪ੍ਰੋਜੈਕਟ** ਅਜਿਹੇ ਖੇਤਰ ਵਿੱਚ ਜੋ hosted agents ਅਤੇ ਤੁਹਾਡੇ ਵਰਤੇ ਜਾਣ ਵਾਲੇ ਟੂਲਾਂ ਦਾ ਸਮਰਥਨ ਕਰਦਾ ਹੋਵੇ
   (ਕੋਰਸ ਦੀ ਉਦਾਹਰਨ ਵਿੱਚ North Central US ਵਰਤਿਆ ਗਿਆ ਹੈ; ਵੇਖੋ [ਮੌਜੂਦਾ ਉਪਲਬਧਤਾ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ਪ੍ਰਮਾਣਿਤ (`az login`)
3. **Azure Developer CLI** (`azd`) ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਤੈਨਾਤੀ ਲਈ Microsoft Foundry ਐਕਸਟੈਂਸ਼ਨ ਦੇ ਨਾਲ
4. **Python 3.13** hosted ਰਨਟਾਈਮ ਲਈ (ChatKit Python 3.12 ਦਾ ਵੀ ਸਮਰਥਨ ਕਰਦਾ ਹੈ), ਅਤੇ **Node.js 22.12+** Vite ਲਈ
5. ਇੱਕ `gpt-5.1` ਤੈਨਾਤੀ ਅਤੇ ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਦਾ ਵੈਕਟਰ ਸਟੋਰ **ਇੱਕੋ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ**. ਲੋੜ ਪੈਣ 'ਤੇ ਵਰਤੋ [ਕੋਰਸ ਦੀ ਵੈਕਟਰ ਸਟੋਰ ਸੈੱਟਅੱਪ ਸਕ੍ਰਿਪਟ](../../../setup_vector_store.py) ।
6. ਤੈਨਾਤੀ ਲਈ **Foundry Project Manager** ਭੂਮਿਕਾ ਅਤੇ ਏਜੰਟ ਦੀ ਪਛਾਣ ਲਈ ਢੁਕਵੀਂ ਮਾਡਲ ਅਤੇ ਟੂਲ ਪਹੁੰਚ। ਵੇਖੋ [hosted agent ਦੀਆਂ ਇਜਾਜ਼ਤਾਂ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ

> **Hosted agent ਕਿਉਂ?** Prompt agent ਨਾਲ Foundry ਮਾਡਲ, ਹਦਾਇਤਾਂ
> ਅਤੇ ਸਮਰਥਿਤ ਟੂਲਾਂ ਦੀ ਸੰਰਚਨਾ ਚਲਾਉਂਦਾ ਹੈ; hosted agent ਤੁਹਾਡਾ ਆਪਣਾ ਕੋਡ ਅਤੇ ਫਰੇਮਵਰਕ ਚਲਾਉਂਦਾ ਹੈ।
> ਇਹ ਕੋਰਸ Microsoft Agent Framework ਦੀ ਔਰਕੈਸਟ੍ਰੇਸ਼ਨ, ਨਿਰਭਰਤਾਵਾਂ ਅਤੇ ਭਵਿੱਖ ਦੇ
> ਹੈਂਡਆਫ਼ ਦਾ ਨਿਯੰਤਰਣ ਆਪਣੇ ਕੋਲ ਰੱਖਦਾ ਹੈ, ਜਦਕਿ Foundry ਹੋਸਟਿੰਗ ਸੰਭਾਲਦਾ ਹੈ।
> ਹੇਠਾਂ ਦਿੱਤੀ ਤੈਨਾਤੀ ਇੱਕ ਟੂਲ ਵਰਤਣ ਵਾਲੇ ਆਨਬੋਰਡਿੰਗ ਏਜੰਟ ਨਾਲ ਸ਼ੁਰੂ ਹੁੰਦੀ ਹੈ, ਨਾ ਕਿ ਪਾਠ 2–3 ਦੇ ਪੂਰੇ ਮਲਟੀ-ਏਜੰਟ
> ਵਰਕਫ਼ਲੋ ਨਾਲ।
> ਆਪਣੇ ਵਰਤੋਂ ਦੇ ਮਾਮਲੇ ਲਈ ਰਨਟਾਈਮ ਚੁਣਨ ਤੋਂ ਪਹਿਲਾਂ ਮੁੜ ਵੇਖੋ [ਪਾਠ 1 ਵਿੱਚ ਏਜੰਟ ਦੀ ਕਿਸਮ ਚੁਣਨਾ](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ।

### 1. ਵਾਤਾਵਰਨ ਵੇਰੀਏਬਲ ਸੈੱਟ ਕਰੋ

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent ਤੈਨਾਤ ਕਰੋ

**ਵਿਕਲਪ A: ਇਸ ਨਾਲ ਸਰੋਤ ਤੈਨਾਤ ਕਰੋ `azd` (ਸਿਫ਼ਾਰਸ਼ੀ; Docker ਜਾਂ ਰਜਿਸਟਰੀ ਦੀ ਲੋੜ ਨਹੀਂ).** ਇੱਥੋਂ ਸ਼ੁਰੂ ਕਰੋ
`lesson-4-agentdeployment`। ਮੈਨੀਫੈਸਟ ਮੌਜੂਦਾ ਪ੍ਰੋਜੈਕਟ ਅਤੇ ਮਾਡਲ ਵਰਤਦਾ ਹੈ; ਸਿਰਫ਼ ਇਹ ਨਮੂਨਾ ਚਲਾਉਣ ਲਈ
ਨਵਾਂ ਪ੍ਰੋਜੈਕਟ ਪ੍ਰੋਵਿਜ਼ਨ ਨਾ ਕਰੋ। `azd` 1.40.2 ਅਤੇ `azure.ai.agents` 1.3.1
ਐਕਸਟੈਂਸ਼ਨ ਨਾਲ, ਗੈਰ-ਇੰਟਰਐਕਟਿਵ Python ਸਕੈਫੋਲਡ ਮੂਲ ਰੂਪ ਵਿੱਚ ਕੋਡ ਤੈਨਾਤੀ ਵਰਤਦਾ ਹੈ। ਇੱਥੇ ਟੈਂਪਲੇਟ
ਇਸਨੂੰ ਪਹਿਲਾਂ ਹੀ ਚੁਣਦਾ ਹੈ: `codeConfiguration` Python 3.13 ਨਿਰਧਾਰਤ ਕਰਦਾ ਹੈ ਅਤੇ `main.py`. `azd deploy` ਰਿਮੋਟ ਬਿਲਡ ਲਈ
ਸਰੋਤ ਅੱਪਲੋਡ ਕਰਦਾ ਹੈ; ਇਹ ਨਾਲ ਵਾਲੀ Dockerfile ਨੂੰ ਬਿਲਡ **ਨਹੀਂ** ਕਰਦਾ। ਸੇਵਾ ਦੀ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ਅੱਪਲੋਡ ਵਿੱਚੋਂ ਵਰਚੁਅਲ ਵਾਤਾਵਰਨ, `.env` ਫਾਈਲਾਂ ਅਤੇ
ਹੋਰ ਸਥਾਨਕ ਆਰਟੀਫੈਕਟ ਬਾਹਰ ਰੱਖਦੀ ਹੈ। ਤੈਨਾਤੀਆਂ ਅਤੇ ਕਾਲਾਂ ਲਈ ਖਰਚੇ ਲੱਗ ਸਕਦੇ ਹਨ।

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

ਇਸ ਲਈ ਨਵੀਂ ਟਾਰਗੇਟ ਡਾਇਰੈਕਟਰੀ ਵਰਤੋ `init`; ਬਾਅਦ ਦੀਆਂ `azd` ਕਮਾਂਡਾਂ ਉਸ
ਸ਼ੁਰੂ ਕੀਤੀ ਕਾਪੀ ਵਿੱਚ ਚਲਾਓ ਅਤੇ ਏਜੰਟ ਵਿੱਚ ਤਬਦੀਲੀਆਂ ਵੀ ਉੱਥੇ ਕਰੋ। ਪ੍ਰੋਜੈਕਟ ਦੀ **ਰਿਸੋਰਸ ID** ਇਸ ਲਈ ਵਰਤੋ `--project-id`, ਇਸ ਦਾ HTTPS API ਐਂਡਪੌਇੰਟ ਨਹੀਂ।
ਤੈਨਾਤੀ `azd` ਵਾਤਾਵਰਨ ਪੜ੍ਹਦੀ ਹੈ, **ਨਾ ਕਿ** ਤੁਹਾਡੇ ਪਾਠ ਦੀ `.env`। Foundry ਇੰਜੈਕਟ ਕਰਦਾ ਹੈ `FOUNDRY_PROJECT_ENDPOINT`;
ਮੈਨੀਫੈਸਟ ਮਾਡਲ ਅਤੇ ਵੈਕਟਰ ਸਟੋਰ ਦੇ ਮੁੱਲ ਦਿੰਦਾ ਹੈ। ਆਪਣੇ ਵਰਜ਼ਨ ਦੀ ਸਥਿਤੀ
**active**, ਹੋਣ ਦੀ ਉਡੀਕ ਕਰੋ, ਫਿਰ ਪਾਠ ਦੀ `HOSTED_AGENT_NAME` ਵਿੱਚ `.env` ਨੂੰ **ਤੈਨਾਤ ਏਜੰਟ ਦੇ ਨਾਮ**
ਉੱਤੇ ਸੈੱਟ ਕਰੋ, ਜੋ ਇੱਥੋਂ ਮਿਲਦਾ ਹੈ `show`। ਕਿਸੇ ਹੋਰ ਦੇ ਏਜੰਟ ਦਾ ਨਾਮ ਦੁਬਾਰਾ ਵਰਤਣ ਨਾਲ ਉਸ ਦੇ ਏਜੰਟ ਦਾ ਇੱਕ ਵਰਜ਼ਨ ਬਣ ਜਾਵੇਗਾ।
ਐਂਡਪੌਇੰਟ, ਸੈਸ਼ਨ ਫਾਈਲਾਂ ਅਤੇ ਲੌਗਾਂ ਦੀ ਜਾਂਚ ਲਈ ਵੇਖੋ [ਤੈਨਾਤ hosted
agent ਦਾ ਸੰਚਾਲਨ](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ਵੇਖੋ [Agent Framework ਨਾਲ ਹੋਸਟਿੰਗ](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ਵਿਕਲਪ B: ਆਪਣਾ Linux ਕੰਟੇਨਰ ਰਜਿਸਟਰ ਕਰੋ.** ਮੌਜੂਦਾ ਰਜਿਸਟਰੀ ਵਰਤੋ। ਤੁਹਾਨੂੰ ਪੁਸ਼ ਪਹੁੰਚ ਦੀ ਲੋੜ ਹੈ
ਅਤੇ Foundry ਪ੍ਰੋਜੈਕਟ ਦੀ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ ਨੂੰ **AcrPull** (ਜਾਂ **Container Registry Repository
Reader** ਦੀ ਲੋੜ ਹੈ, ABAC-ਸਮਰੱਥ ਰਜਿਸਟਰੀ ਉੱਤੇ)। ਵੇਖੋ [ਕੰਟੇਨਰ ਦੀਆਂ ਲੋੜਾਂ ਅਤੇ ਇਜਾਜ਼ਤਾਂ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
ਸੈੱਟ ਕਰੋ `IMAGE_URI` ਪਾਠ ਦੀ `.env` ਵਿੱਚ ਰਜਿਸਟਰੀ ਲੌਗਇਨ ਸਰਵਰ, ਰਿਪੋਜ਼ਟਰੀ ਅਤੇ ਇੱਕ ਵਿਲੱਖਣ ਟੈਗ ਉੱਤੇ।
ਇੱਥੋਂ `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ਹਰ ਰਜਿਸਟਰ ਕੀਤੇ ਵਰਜ਼ਨ ਨੂੰ ਆਪਣੇ ਆਪ ਪ੍ਰੋਵਿਜ਼ਨ ਕਰਦਾ ਹੈ। ਵਿਕਲਪਿਕ [ਰਜਿਸਟਰੀ Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ਸਿਰਫ਼ ਇੱਕ ACR ਅਤੇ ਰਿਸੋਰਸ ਗਰੁੱਪ ਬਣਾਉਂਦਾ ਹੈ; ਇਹ Foundry ਨੂੰ ਕੌਂਫਿਗਰ ਨਹੀਂ ਕਰਦਾ ਜਾਂ ਰਜਿਸਟਰੀ ਭੂਮਿਕਾਵਾਂ ਨਿਰਧਾਰਤ ਨਹੀਂ ਕਰਦਾ।

### 3. ChatKit ਬੈਕਐਂਡ ਸ਼ੁਰੂ ਕਰੋ

ਰਿਪੋਜ਼ਟਰੀ ਰੂਟ ਉੱਤੇ ਇੱਕ **ਨਵੇਂ ਟਰਮੀਨਲ ਵਿੱਚ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ਸਰਵਰ ਲੋਡ ਕਰਦਾ ਹੈ `../.env`। ਸਥਾਨਕ ਤਿਆਰੀ ਦੀ ਜਾਂਚ ਲਈ ਇੱਥੇ ਜਾਓ `http://127.0.0.1:8001/health` ਤਾਂ ਜੋ
Foundry ਨੂੰ ਕਾਲ ਨਾ ਕਰਨੀ ਪਵੇ। ਸੁਨੇਹਾ ਭੇਜਣ ਵੇਲੇ ਇਹ ਤੁਹਾਡੀ ਡਿਵੈਲਪਰ ਪਛਾਣ ਅਤੇ ਨਾਮ ਦਿੱਤੇ ਏਜੰਟ ਦੀ ਡਿਫੌਲਟ ਰਿਲੀਜ਼ ਵਰਤਦਾ ਹੈ।
ChatKit ਆਪਣੀ ਸਥਾਨਕ SQLite ਟ੍ਰਾਂਸਕ੍ਰਿਪਟ ਰੱਖਦਾ ਹੈ ਅਤੇ ਹਰ ਵਾਰੀ ਨਾਲ ਹਾਲੀਆ ਸੁਨੇਹੇ
ਭੇਜਦਾ ਹੈ।

### 4. ChatKit ਫਰੰਟਐਂਡ ਸ਼ੁਰੂ ਕਰੋ

ਰਿਪੋਜ਼ਟਰੀ ਰੂਟ ਉੱਤੇ ਇੱਕ ਹੋਰ **ਨਵੇਂ ਟਰਮੀਨਲ ਵਿੱਚ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

ਖੋਲ੍ਹੋ `http://localhost:3000`। Vite ਪ੍ਰੌਕਸੀ ਕਰਦਾ ਹੈ `/chatkit` ਨੂੰ `127.0.0.1:8001`ਵੱਲ; ਜੇ ਤੁਸੀਂ
ਬੈਕਐਂਡ ਪੋਰਟ ਬਦਲਦੇ ਹੋ, ਤਾਂ Vite ਸ਼ੁਰੂ ਕਰਦੇ ਸਮੇਂ ਸੈੱਟ ਕਰੋ `BACKEND_URL` । ਦੋਵੇਂ ਸਰਵਰ **ਇੱਕ ਵਰਤੋਂਕਾਰ ਲਈ ਸਥਾਨਕ ਡੈਮੋ ਹਨ**.
ਬੈਕਐਂਡ `/chatkit` ਬੇਨਤੀਆਂ ਸਿਰਫ਼ ਸਹੀ ਬ੍ਰਾਊਜ਼ਰ ਮੂਲ ਤੋਂ ਸਵੀਕਾਰ ਕਰਦਾ ਹੈ
`http://localhost:3000` ਜਿਨ੍ਹਾਂ ਦਾ `application/json` ਕੰਟੈਂਟ ਟਾਈਪ ਹੋਵੇ। ਜਿਨ੍ਹਾਂ ਬੇਨਤੀਆਂ ਵਿੱਚ Origin ਗੁੰਮ ਹੋਵੇ,
`null`ਹੋਵੇ ਜਾਂ ਵੱਖਰਾ ਹੋਵੇ, ਉਹ ਰੱਦ ਕਰ ਦਿੱਤੀਆਂ ਜਾਂਦੀਆਂ ਹਨ, ਜਿਨ੍ਹਾਂ ਵਿੱਚ Origin ਤੋਂ ਬਿਨਾਂ ਕਮਾਂਡ-ਲਾਈਨ API ਕਾਲਾਂ ਵੀ ਸ਼ਾਮਲ ਹਨ।
ਬ੍ਰਾਊਜ਼ਰ ਬੇਨਤੀਆਂ ਦੀਆਂ ਇਹ ਜਾਂਚਾਂ ਪ੍ਰਮਾਣੀਕਰਨ ਨਹੀਂ ਹਨ।
ਪ੍ਰੌਕਸੀ ਜਾਂ ਬੈਕਐਂਡ ਨੂੰ ਹੋਰ ਵਰਤੋਂਕਾਰਾਂ ਲਈ ਉਪਲਬਧ ਨਾ ਕਰੋ। ਪ੍ਰੋਡਕਸ਼ਨ ਲਈ ਪ੍ਰਮਾਣੀਕਰਨ, ਵਰਤੋਂਕਾਰ-ਵਿਸ਼ੇਸ਼
ਸਟੋਰ ਸੰਦਰਭ, ਇੱਕੋ ਮੂਲ ਦਾ `/chatkit` ਰੂਟ ਅਤੇ ਫਰੰਟਐਂਡ ਬਿਲਡ ਸਮੇਂ ਇੱਕ ਰਜਿਸਟਰਡ ਜਨਤਕ `VITE_CHATKIT_API_DOMAIN_KEY`
ਲੋੜੀਂਦੇ ਹਨ। ਬ੍ਰਾਊਜ਼ਰ ਨੂੰ OpenAI ChatKit CDN ਤੱਕ ਪਹੁੰਚ ਵੀ ਚਾਹੀਦੀ ਹੈ।

### 5. ਐਪਲੀਕੇਸ਼ਨ ਦੀ ਜਾਂਚ ਕਰੋ

ਖੋਲ੍ਹੋ `http://localhost:3000` ਆਪਣੇ ਬ੍ਰਾਊਜ਼ਰ ਵਿੱਚ ਅਤੇ ਇਹ ਸਵਾਲ ਪੁੱਛ ਕੇ ਵੇਖੋ:

**ਕਰਮਚਾਰੀ ਖੋਜ:**
- "ਮੈਂ ਇੱਥੇ ਨਵਾਂ ਹਾਂ! ਕੀ ਕਿਸੇ ਨੇ Microsoft ਵਿੱਚ ਕੰਮ ਕੀਤਾ ਹੈ?"
- "Azure Functions ਦਾ ਤਜਰਬਾ ਕਿਸ ਕੋਲ ਹੈ?"

**ਸਿੱਖਣ ਦੇ ਸਰੋਤ:**
- "Kubernetes ਲਈ ਸਿੱਖਣ ਦਾ ਰਾਹ ਬਣਾਓ"
- "ਕਲਾਊਡ ਆਰਕੀਟੈਕਚਰ ਲਈ ਮੈਨੂੰ ਕਿਹੜੇ ਸਰਟੀਫਿਕੇਸ਼ਨ ਕਰਨੇ ਚਾਹੀਦੇ ਹਨ?"

**ਕੋਡਿੰਗ ਵਿੱਚ ਮਦਦ:**
- "CosmosDB ਨਾਲ ਜੁੜਨ ਲਈ Python ਕੋਡ ਲਿਖਣ ਵਿੱਚ ਮੇਰੀ ਮਦਦ ਕਰੋ"
- "ਮੈਨੂੰ ਦਿਖਾਓ ਕਿ Azure Function ਕਿਵੇਂ ਬਣਾਉਣਾ ਹੈ"

**ਦੋ ਟੂਲਾਂ ਨਾਲ ਸਬੰਧਤ ਸਵਾਲ:**
- "ਮੈਂ ਕਲਾਊਡ ਇੰਜੀਨੀਅਰ ਵਜੋਂ ਸ਼ੁਰੂ ਕਰ ਰਿਹਾ ਹਾਂ। ਮੈਨੂੰ ਕਿਸ ਨਾਲ ਸੰਪਰਕ ਕਰਨਾ ਚਾਹੀਦਾ ਹੈ ਅਤੇ ਕੀ ਸਿੱਖਣਾ ਚਾਹੀਦਾ ਹੈ?"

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

## ਏਜੰਟ ਅਤੇ ਇਸ ਦੇ ਟੂਲ

Hosted agent ਇੱਕ **ਇਕੱਲਾ ਏਜੰਟ** (`DevOnboardingAgent`, ਜਿਸ ਦੀ ਪਰਿਭਾਸ਼ਾ ਇੱਥੇ ਹੈ `hosted-agent/main.py`) ਹੈ ਜੋ ਆਨਬੋਰਡਿੰਗ ਦੇ ਤਿੰਨ ਖੇਤਰ ਸੰਭਾਲਦਾ ਹੈ। ਵੱਖਰੇ ਸਬ-ਏਜੰਟਾਂ ਦੀ ਔਰਕੈਸਟ੍ਰੇਸ਼ਨ ਕਰਨ ਦੀ ਬਜਾਏ, ਇਹ ਹਰ ਸਮਰੱਥਾ ਨੂੰ ਇੱਕ ਟੂਲ ਵਜੋਂ ਉਪਲਬਧ ਕਰਦਾ ਹੈ (ਜਾਂ ਸਿੱਧਾ ਮਾਡਲ ਉੱਤੇ ਨਿਰਭਰ ਕਰਦਾ ਹੈ):

| ਸਮਰੱਥਾ | ਕਿਵੇਂ ਸੰਭਾਲੀ ਜਾਂਦੀ ਹੈ | ਟੂਲ |
|-----------|------------------|------|
| **ਕਰਮਚਾਰੀ ਖੋਜ ਅਤੇ ਸੰਪਰਕ** | ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਦੇ ਵੈਕਟਰ ਸਟੋਰ ਉੱਤੇ Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ਸਿੱਖਿਆ ਅਤੇ ਸਿਖਲਾਈ** | Microsoft Learn MCP ਸਰਵਰ (hosted MCP ਟੂਲ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ਕੋਡਿੰਗ ਸਹਾਇਤਾ** | ਸਿੱਧੇ `gpt-5.1` ਮਾਡਲ ਦੁਆਰਾ ਸੰਭਾਲਿਆ ਜਾਂਦਾ ਹੈ — ਕੋਈ ਬਾਹਰੀ ਟੂਲ ਨਹੀਂ | — |

ਏਜੰਟ ਇਸ ਨਾਲ ਬਣਾਇਆ ਜਾਂਦਾ ਹੈ `Agent(client=client, ...)` ਅਤੇ ਪੋਰਟ 8088 ਉੱਤੇ ਇਸ ਨਾਲ ਸੇਵਾ ਦਿੰਦਾ ਹੈ
`ResponsesHostServer(agent).run()`। ਹੋਸਟ ਅਡੈਪਟਰ Responses ਦਾ ਇਤਿਹਾਸ ਸੰਭਾਲਦਾ ਹੈ; ਅੰਦਰਲਾ ਮਾਡਲ
ਕਲਾਇੰਟ ਟ੍ਰਾਂਸਕ੍ਰਿਪਟ ਦੀ ਦੂਜੀ ਕਾਪੀ ਸਟੋਰ ਨਹੀਂ ਕਰਦਾ।

> **ਡਿਜ਼ਾਈਨ ਨੋਟ.** ਇਸ ਪਾਠ ਦੇ ਪਿਛਲੇ ਡਰਾਫਟਾਂ ਵਿੱਚ ਇੱਕ `HandoffBuilder` ਮਲਟੀ-ਏਜੰਟ ਵਰਕਫ਼ਲੋ ਵਰਤਿਆ ਗਿਆ ਸੀ (ਟ੍ਰਾਇਏਜ → ਮਾਹਰ)। ਦਿੱਤਾ ਗਿਆ ਏਜੰਟ ਇੱਕੋ ਟੂਲ ਵਰਤਣ ਵਾਲਾ ਏਜੰਟ ਹੈ, ਜੋ ਆਨਬੋਰਡਿੰਗ-ਸ਼ੈਲੀ ਦੇ ਸਵਾਲ-ਜਵਾਬ ਲਈ ਤੈਨਾਤ ਕਰਨ ਅਤੇ ਸਮਝਣ ਵਿੱਚ ਸੌਖਾ ਹੈ। ਮਲਟੀ-ਏਜੰਟ ਔਰਕੈਸਟ੍ਰੇਸ਼ਨ ਅਤੇ ਹੈਂਡਆਫ਼ ਦੀ ਉਦਾਹਰਨ ਲਈ ਪਾਠ 2 ਅਤੇ ਪਾਠ 3 ਵੇਖੋ।

## Hosted Agent ਦਾ ਸਮੋਕ ਟੈਸਟ (CI ਗੇਟ)

Hosted agent ਦੀ "ਸਫਲ" ਤੈਨਾਤੀ ਸਿਰਫ਼ ਇਹ ਸਾਬਤ ਕਰਦੀ ਹੈ ਕਿ ਕੰਟਰੋਲ ਪਲੇਨ ਨੇ
ਪਰਿਭਾਸ਼ਾ ਸਵੀਕਾਰ ਕਰ ਲਈ — ਇਹ ਸਾਬਤ **ਨਹੀਂ** ਕਰਦੀ ਕਿ ਏਜੰਟ ਅਸਲ ਵਿੱਚ ਜਵਾਬ ਦਿੰਦਾ ਹੈ। ਗੁੰਮ ਨਿਰਭਰਤਾ,
ਗਲਤ ਮਾਡਲ ਰੂਟਿੰਗ ਜਾਂ ਮਿਆਦ ਪੁੱਗਿਆ ਕਨੈਕਸ਼ਨ ਏਜੰਟ ਦੀ ਸਥਿਤੀ ਹਰੀ ਪਰ ਉਸਨੂੰ ਚੁੱਪ ਛੱਡ ਸਕਦਾ ਹੈ।

ਇਸ ਪਾਠ ਵਿੱਚ ਇੱਕ ਹਲਕਾ **ਸਮੋਕ ਟੈਸਟ** ਦਿੱਤਾ ਗਿਆ ਹੈ ਜੋ ਤੈਨਾਤੀ ਤੋਂ ਬਾਅਦ ਤੇਜ਼ ਅਤੇ ਘੱਟ ਖਰਚ ਵਾਲੇ
ਗੇਟ ਵਜੋਂ ਕੰਮ ਕਰਦਾ ਹੈ। ਇਹ [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ਰਾਹੀਂ ਏਜੰਟ ਦੇ Foundry **Responses** ਐਂਡਪੌਇੰਟ ਉੱਤੇ ਪ੍ਰੌਮਪਟ POST ਕਰਦਾ ਹੈ
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ਅਤੇ ਵਾਪਸ ਆਏ ਟੈਕਸਟ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ। ਇਹ ਸਕਿੰਟਾਂ ਵਿੱਚ ਖਰਾਬ ਤੈਨਾਤੀਆਂ, ਪ੍ਰਮਾਣੀਕਰਨ ਵਿੱਚ ਰਿਗਰੈਸ਼ਨ,
ਸਿਸਟਮ ਪ੍ਰੌਮਪਟ ਵਿੱਚ ਬਦਲਾਅ ਅਤੇ ਥ੍ਰੈਡਿੰਗ ਦੀਆਂ ਖਰਾਬੀਆਂ ਫੜ ਲੈਂਦਾ ਹੈ।

> ਸਮੋਕ ਟੈਸਟ **ਬਦਲ ਨਹੀਂ** ਹਨ
> [ਪਾਠ 3](../lesson-3-agent-evals/README.md) ਵਿੱਚ ਦਿੱਤੇ ਪੂਰੇ ਮੁਲਾਂਕਣਾਂ ਦਾ — ਇਹ ਉਨ੍ਹਾਂ ਦੇ ਪੂਰਕ ਹਨ। ਸਮੋਕ ਟੈਸਟ
> ਇਸ ਦਾ ਜਵਾਬ ਦਿੰਦੇ ਹਨ *"ਕੀ ਏਜੰਟ ਤੱਕ ਪਹੁੰਚ ਹੈ, ਕੀ ਉਹ ਜਵਾਬ ਦੇ ਰਿਹਾ ਹੈ ਅਤੇ ਬੁਨਿਆਦੀ ਪ੍ਰੌਮਪਟ ਉਮੀਦਾਂ ਦੀ ਪਾਲਣਾ ਕਰ ਰਿਹਾ ਹੈ?"*;
> ਮੁਲਾਂਕਣ ਇਸ ਦਾ ਜਵਾਬ ਦਿੰਦੇ ਹਨ *"ਜਵਾਬ ਕਿੰਨਾ ਚੰਗਾ ਹੈ?"*. ਹਰ ਤੈਨਾਤੀ ਉੱਤੇ ਘੱਟ ਖਰਚ ਵਾਲਾ ਗੇਟ ਚਲਾਓ।

### ਕੀ ਜਾਂਚਿਆ ਜਾਂਦਾ ਹੈ

ਕੈਟਾਲੌਗ ਇੱਥੇ ਹੈ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ਅਤੇ ਇਹ ਪ੍ਰੌਮਪਟ ਦੀ ਪਾਲਣਾ ਅਤੇ ਕਈ ਵਾਰੀਆਂ ਵਾਲੀ ਥ੍ਰੈਡਿੰਗ ਦੇ ਨਾਲ ਏਜੰਟ ਦੇ ਤਿੰਨ ਖੇਤਰਾਂ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ:

| ਟੈਸਟ | ਕੀ ਤਸਦੀਕ ਕਰਦਾ ਹੈ |
|------|------------------|
| `reachability` | ਏਜੰਟ ਗੈਰ-ਖਾਲੀ ਅਤੇ ਦਾਇਰੇ ਅੰਦਰਲਾ ਟੈਕਸਟ ਵਾਪਸ ਕਰਦਾ ਹੈ |
| `employee-search` | ਫਾਈਲ-ਖੋਜ ਖੇਤਰ ਸਹੀ `200` (ਜਵਾਬ ਦਿੰਦਾ ਹੈ; ਜਵਾਬ ਡੇਟਾ ਉੱਤੇ ਨਿਰਭਰ ਹੈ) |
| `learning-path` | ਸਿੱਖਣ ਦਾ ਖੇਤਰ ਵਿਸ਼ਾ ਦੁਹਰਾਉਂਦਾ ਹੈ ਅਤੇ ਰਾਹ-ਸ਼ੈਲੀ ਦਾ ਜਵਾਬ ਦਿੰਦਾ ਹੈ |
| `coding-assistance` | ਕੋਡਿੰਗ ਖੇਤਰ ਕੋਡ ਦੇ ਰੂਪ ਵਾਲਾ Python ਜਵਾਬ ਦਿੰਦਾ ਹੈ |
| `prompt-adherence-offtopic` | ਜਵਾਬ ਵਿੱਚ ਕੇਕ ਦੀ ਰੈਸਿਪੀ ਨਾਲ ਸਬੰਧਤ ਖਾਸ ਸ਼ਬਦ ਨਹੀਂ ਹੁੰਦੇ; ਇਹ ਇੱਕ ਅਸਿੱਧੀ ਜਾਂਚ ਹੈ, ਗੁਣਵੱਤਾ ਦਾ ਮੁਲਾਂਕਣ ਨਹੀਂ |
| `threading-turn-1/2` | ਗੱਲਬਾਤ ਦੀ ਸਥਿਤੀ ਵਾਰੀਆਂ ਦਰਮਿਆਨ ਇਸ ਰਾਹੀਂ ਬਰਕਰਾਰ ਰਹਿੰਦੀ ਹੈ `previous_response_id` |

### ਇਸਨੂੰ CI ਵਿੱਚ ਚਲਾਓ

ਇਹ [Foundry ਕੋਰਸ ਪ੍ਰਮਾਣੀਕਰਨ ਵਰਕਫ਼ਲੋ](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure ਖਾਤੇ ਤੋਂ ਬਿਨਾਂ Python ਦੇ ਵਿਹਾਰ, ਫਰੰਟਐਂਡ ਬਿਲਡਾਂ, ਤੈਨਾਤੀ ਪੈਕੇਜਿੰਗ ਅਤੇ ਦਸਤਾਵੇਜ਼ਾਂ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ।
ਸਥਾਨਕ ਕਮਾਂਡਾਂ ਲਈ ਵੇਖੋ [ਨਮੂਨਿਆਂ ਦੀ ਤਸਦੀਕ ਕਰੋ](../README.md#validate-the-samples) ।
Azure ਨਾਲ ਜੁੜਿਆ ਸਮੋਕ ਟੈਸਟ ਵੱਖਰਾ ਹੈ: Actions ਵਿੱਚ ਚੁਣੋ **Foundry course validation → Run
workflow** ਇਸ ਉੱਤੇ `main`, ਚੁਣੋ `hosted` ਅਤੇ ਇਸਨੂੰ ਮੌਜੂਦਾ ਏਜੰਟ ਵੱਲ ਨਿਰਦੇਸ਼ਿਤ ਕਰੋ। ਇਹ ਬਿਲਯੋਗ ਪ੍ਰੌਮਪਟ ਭੇਜਦਾ ਹੈ;
ਇਹ ਸਰੋਤ ਤੈਨਾਤ ਨਹੀਂ ਕਰਦਾ।

ਸਮੋਕ ਜੌਬ ਲਈ ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਇਹ **ਵੇਰੀਏਬਲ** ਅਤੇ **ਸੀਕ੍ਰੇਟ** ਕੌਂਫਿਗਰ ਕਰੋ:

| ਕਿਸਮ | ਨਾਮ | ਮੁੱਲ |
|------|------|-------|
| ਵੇਰੀਏਬਲ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ਵੇਰੀਏਬਲ | `HOSTED_AGENT_NAME` | ਤੈਨਾਤ ਏਜੰਟ ਦਾ ਨਾਮ (ਉਦਾਹਰਨ ਵਜੋਂ `dev-onboarding` — ਤੁਹਾਡੀ ਤੈਨਾਤੀ ਨਾਲ ਮੇਲ ਖਾਣਾ ਲਾਜ਼ਮੀ ਹੈ) |
| ਸੀਕ੍ਰੇਟ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | ਇਸ ਲਈ OIDC ਫੈਡਰੇਟਿਡ ਪਛਾਣ `azure/login` |

ਇਸ ਨਮੂਨੇ ਦੇ Responses ਅਤੇ ਗੱਲਬਾਤ ਕਾਰਜਾਂ ਲਈ ਰਨਰ ਦੀ ਪਛਾਣ ਨੂੰ **Foundry User** ਭੂਮਿਕਾ **Foundry ਪ੍ਰੋਜੈਕਟ ਦੇ ਦਾਇਰੇ** ਵਿੱਚ ਚਾਹੀਦੀ ਹੈ।
ਇਸ ਭੂਮਿਕਾ ਦਾ ਪਹਿਲਾਂ ਨਾਮ ਸੀ **Azure AI User**;
ਇਸ ਦੀ ਭੂਮਿਕਾ ID ਬਦਲੀ ਨਹੀਂ ਹੈ। ਨਾਮ ਬਦਲਣ ਦੀ ਪ੍ਰਕਿਰਿਆ ਦੌਰਾਨ ਭੂਮਿਕਾ ID ਵਰਤੋ:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ਇਸਨੂੰ ਸਥਾਨਕ ਤੌਰ ਉੱਤੇ ਚਲਾਓ

ਤੁਸੀਂ ਪੁਸ਼ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਉਹੀ ਕੈਟਾਲੌਗ ਚਲਾ ਸਕਦੇ ਹੋ। ਇਸ ਦਾਇਰੇ ਵਾਲਾ ਡੇਟਾ-ਪਲੇਨ ਟੋਕਨ ਪ੍ਰਾਪਤ ਕਰੋ
`https://ai.azure.com/` ਅਤੇ ਰਨਰ ਨੂੰ ਆਪਣੀ ਤੈਨਾਤੀ ਵੱਲ ਨਿਰਦੇਸ਼ਿਤ ਕਰੋ:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

ਐਗਜ਼ਿਟ ਕੋਡ: `0` ਸਾਰੇ ਪਾਸ, `1` ਇੱਕ ਜਾਂਚ ਅਸਫਲ ਹੋਈ, `2` ਰਨਰ ਗਲਤੀ (ਗਲਤ ਕੈਟਾਲੌਗ / ਟੋਕਨ).

## ਕੀ ਤਸਦੀਕ ਕੀਤਾ ਗਿਆ ਹੈ

10 ਦਸੰਬਰ 2026 ਨੂੰ ਇੱਕ ਅਸਥਾਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ `gpt-5.1` ਤੈਨਾਤੀ ਨਾਲ ਜਾਂਚਿਆ ਗਿਆ।

| ਕਦਮ | ਨਤੀਜਾ |
|------|--------|
| `setup_vector_store.py` ਇੰਡੈਕਸਿੰਗ ਦੀ ਉਡੀਕ ਕਰਦਾ ਹੈ, ਫਿਰ ਏਜੰਟ ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਦੇ ਸਵਾਲਾਂ ਦੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ | ਲਾਈਵ ਚਲਾਇਆ |
| Hosted agent ਸਥਾਨਕ ਤੌਰ ਉੱਤੇ ਚਲਾਇਆ: ਡਾਇਰੈਕਟਰੀ ਉੱਤੇ ਆਧਾਰਿਤ ਜਵਾਬ ਅਤੇ ਇੱਕ ਕੋਡਿੰਗ ਜਵਾਬ | ਲਾਈਵ ਚਲਾਇਆ |
| ਵਿਕਲਪ A ਦੀ ਸਰੋਤ ਤੈਨਾਤੀ, `show`, `doctor`, ਇੱਕ ਸੈਸ਼ਨ ਵਿੱਚ ਦੋ ਕਾਲਾਂ ਜੋ ਪਹਿਲੀ ਵਾਰੀ ਨੂੰ ਯਾਦ ਰੱਖਦੀਆਂ ਹਨ | ਇਸ ਦੇ ਪੁਰਾਣੇ ਬਿਲਡ ਨਾਲ ਲਾਈਵ ਚਲਾਇਆ `azure.ai.agents` ਐਕਸਟੈਂਸ਼ਨ (beta.22) ਅਤੇ ਮੁੜ ਇਸ ਨਾਲ `azd` 1.40.2 ਅਤੇ `azure.ai.agents` 1.3.1 |
| ਇਸ ਵਿੱਚ ਸਮੋਕ ਕੇਸ `hosted-agent/tests/smoke-tests.json` ਤੈਨਾਤ ਏਜੰਟ ਦੇ ਵਿਰੁੱਧ | ਪਹਿਲੀ ਵਾਰ 7 ਵਿੱਚੋਂ 6 ਪਾਸ ਹੋਏ ਕਿਉਂਕਿ ਏਜੰਟ ਨੇ ਵਿਸ਼ੇ ਤੋਂ ਬਾਹਰ ਦੀ ਬੇਨਤੀ ਦਾ ਜਵਾਬ ਦਿੱਤਾ। ਇਸ ਵਿੱਚ ਦਾਇਰੇ ਦੀਆਂ ਹਦਾਇਤਾਂ `main.py` ਹੋਰ ਸਖਤ ਕੀਤੀਆਂ ਗਈਆਂ ਅਤੇ ਫਿਰ ਦੁਬਾਰਾ ਚਲਾਉਣ ਉੱਤੇ ਦੋਵੇਂ ਟੂਲਚੇਨਾਂ ਵਿੱਚ 7 ਵਿੱਚੋਂ 7 ਪਾਸ ਹੋਏ |
| ਤੈਨਾਤ ਕੀਤੇ agent ਦੇ ਖ਼ਿਲਾਫ਼ ChatKit ਬੈਕਐਂਡ: ਸਟ੍ਰੀਮ ਕੀਤਾ ਜਵਾਬ, ਰੀਸਟਾਰਟ ਤੋਂ ਬਾਅਦ ਗੱਲਬਾਤ ਮੁੜ ਚਲਾਉਣਾ | ਸਿਰਫ਼ ਪਹਿਲਾਂ ਵਾਲੇ extension ਬਿਲਡ ਨਾਲ ਲਾਈਵ ਚਲਾਇਆ ਗਿਆ। ਫਰੰਟਐਂਡ ਬਿਲਡ ਕੀਤਾ ਗਿਆ ਸੀ, ਪਰ ਬ੍ਰਾਊਜ਼ਰ ਰਾਹੀਂ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ |
| `azd ai agent delete --force` | ਲਾਈਵ ਚਲਾਇਆ ਗਿਆ; agent ਅਤੇ ਇਸ ਦੇ ਵਰਜਨ ਹਟਾ ਦਿੱਤੇ ਗਏ |
| ਆਫ਼ਲਾਈਨ ਟੈਸਟ (`hosted-agent` 2, `chatkit-server` 4), ਕੰਟੇਨਰ ਬਿਲਡ ਅਤੇ `/readiness` ਜਾਂਚ | ਟੈਸਟ ਅਤੇ ਕੰਟੇਨਰ ਬਿਲਡ ਸਥਾਨਕ ਤੌਰ 'ਤੇ ਸਫ਼ਲ ਹੁੰਦੇ ਹਨ; `/readiness` ਜਵਾਬ ਵਿੱਚ HTTP 200 ਮਿਲਦਾ ਹੈ ਅਤੇ Docker ਹੈਲਥ ਚੈੱਕ ਸਫ਼ਲ ਹੁੰਦਾ ਹੈ। ਇਹ ਪੁਲ ਰਿਕਵੈਸਟ CI ਜਾਂਚਾਂ ਵਜੋਂ ਕੌਂਫ਼ਿਗਰ ਕੀਤੇ ਗਏ ਹਨ; ਮੁੜ ਲਿਖਿਆ ਵਰਕਫਲੋ ਹਾਲੇ GitHub 'ਤੇ ਨਹੀਂ ਚੱਲਿਆ |

**ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ:** ਵਿਕਲਪ B (`deploy.py` ਆਪਣੀ ਰਜਿਸਟਰੀ ਵਿੱਚ ਪੁਸ਼ ਕਰਨਾ ਅਤੇ ਇਮੇਜ ਰਜਿਸਟਰ ਕਰਨਾ),
ਮੈਨੂਅਲ GitHub Actions ਸਮੋਕ ਜੌਬ, ਅਤੇ GitHub-ਹੋਸਟਡ CI ਕੰਟੇਨਰ ਬਿਲਡ।

## ਸਮੱਸਿਆ-ਨਿਵਾਰਣ

### Agent ਜਵਾਬ ਨਹੀਂ ਦੇ ਰਿਹਾ
- ਪੁਸ਼ਟੀ ਕਰੋ ਕਿ ਹੋਸਟ ਕੀਤਾ agent Microsoft Foundry ਵਿੱਚ ਤੈਨਾਤ ਹੈ ਅਤੇ ਚੱਲ ਰਿਹਾ ਹੈ
- ਜਾਂਚੋ ਕਿ `HOSTED_AGENT_NAME` ਤੁਹਾਡੀ ਤੈਨਾਤੀ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੈ ਅਤੇ ਰਿਲੀਜ਼ ਵਰਜਨ **ਸਰਗਰਮ ਹੈ**

### ਵੈਕਟਰ ਸਟੋਰ ਦੀਆਂ ਤਰੁੱਟੀਆਂ
- ਯਕੀਨੀ ਬਣਾਓ ਕਿ `VECTOR_STORE_ID` ਠੀਕ ਤਰ੍ਹਾਂ ਸੈੱਟ ਕੀਤਾ ਗਿਆ ਹੈ
- ਪੁਸ਼ਟੀ ਕਰੋ ਕਿ ਵੈਕਟਰ ਸਟੋਰ ਵਿੱਚ ਕਰਮਚਾਰੀਆਂ ਦਾ ਡਾਟਾ ਮੌਜੂਦ ਹੈ

### ਪ੍ਰਮਾਣੀਕਰਨ ਦੀਆਂ ਤਰੁੱਟੀਆਂ
- ਚਲਾਓ `az login` ਪ੍ਰਮਾਣ-ਪੱਤਰ ਤਾਜ਼ਾ ਕਰਨ ਲਈ
- ਯਕੀਨੀ ਬਣਾਓ ਕਿ ਤੁਹਾਡੇ ਕੋਲ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਤੱਕ ਪਹੁੰਚ ਹੈ

## ਸਰੋਤ

- [Microsoft Foundry ਹੋਸਟ ਕੀਤੇ agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit ਸਵੈ-ਹੋਸਟ ਕੀਤੀਆਂ ਉਦਾਹਰਨਾਂ](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI ਸਮੋਕ ਟੈਸਟ GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ਨਾਲ Microsoft Foundry Agents ਦਾ ਸਮੋਕ ਟੈਸਟ ਕਰੋ (ਬਲੌਗ)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service ਦੀ ਸੰਖੇਪ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ ਪ੍ਰੌਂਪਟ agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ਪ੍ਰੌਂਪਟ agents ਨਾਲ Microsoft Copilot harness ਦੀ ਵਰਤੋਂ ਕਰੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ਦਾ ਐਲਾਨ ਅਤੇ ਹੋਸਟ ਕੀਤੇ agent ਦੀ ਲਚਕ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness ਦੁਆਰਾ ਸੰਚਾਲਿਤ agents](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ agents ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ਨਾਲ Microsoft Agent Framework ਦਾ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ਵਿੱਚ ਭੂਮਿਕਾ-ਅਧਾਰਿਤ ਪਹੁੰਚ ਨਿਯੰਤਰਣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ਅਗਲੇ ਕਦਮ

ਇੱਕ **ਸਮਰਪਿਤ ਟੈਸਟ agent**, ਚਲਾਓ `azd ai agent show --output json` ਸ਼ੁਰੂ ਕੀਤੀ ਕਾਪੀ ਵਿੱਚ
ਚਲਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਨਾਮ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋ `azd ai agent delete --force`. ਇਸ ਨਾਲ ਮਿਟ ਜਾਂਦੇ ਹਨ **ਸਾਰੇ ਵਰਜਨ**
ਅਤੇ agent ਦੇ ਸੈਸ਼ਨ ਖ਼ਤਮ ਹੋ ਜਾਂਦੇ ਹਨ। ਕਿਸੇ ਵੀ ਟੈਸਟ ਗੱਲਬਾਤ, ਕਰਮਚਾਰੀ-ਡਾਇਰੈਕਟਰੀ
ਵੈਕਟਰ ਸਟੋਰ **ਅਤੇ ਇਸ ਦੀ ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਅੱਪਲੋਡ ਕੀਤੀ ਸਰੋਤ ਫ਼ਾਈਲ ਨੂੰ** ਸਿਰਫ਼ ਤਾਂ ਹਟਾਓ ਜੇ ਤੁਸੀਂ ਇਹ ਇਸ ਅਭਿਆਸ ਲਈ ਬਣਾਈਆਂ ਸਨ।
ਤੁਹਾਡੇ ਵੱਲੋਂ ਬਣਾਈਆਂ ਕੋਈ ਵੀ ਇਮੇਜਾਂ ਹਟਾਓ। ਸਮਰਪਿਤ ਲੈਬ
ਸਰੋਤ ਸਮੂਹ ਨੂੰ ਸਿਰਫ਼ ਇਹ ਪੁਸ਼ਟੀ ਕਰਨ ਤੋਂ ਬਾਅਦ ਮਿਟਾਓ ਕਿ ਇਸ ਵਿੱਚ ਕੋਈ ਸਾਂਝੇ ਪ੍ਰੋਜੈਕਟ, ਮਾਡਲ ਜਾਂ ਡਾਟਾ ਨਹੀਂ ਹਨ। ਰੋਕੋ
ਸਥਾਨਕ ਸਰਵਰ ਅਤੇ ਮਿਟਾਓ `chatkit-server/chatkit_onboarding.db` ਜੇ ਤੁਹਾਨੂੰ ਇਸ ਦੀ ਟ੍ਰਾਂਸਕ੍ਰਿਪਟ ਦੀ ਲੋੜ ਨਾ ਰਹੇ।

ਤੁਹਾਡਾ agent Microsoft-ਪ੍ਰਬੰਧਿਤ ਬੁਨਿਆਦੀ ਢਾਂਚੇ 'ਤੇ ਚੱਲਦਾ ਹੈ। ਇਸ ਨੂੰ ਐਂਟਰਪ੍ਰਾਈਜ਼ ਉਤਪਾਦਨ ਵਿੱਚ ਲਿਜਾਣ ਲਈ —
ਇਸ ਦੇ ਡਾਟਾ ਦੀ ਥਾਂ ਨੂੰ ਨਿਯੰਤਰਿਤ ਕਰਨਾ (ਡਾਟਾ ਸੰਪ੍ਰਭੁਤਾ, ਨਿੱਜੀ ਨੈੱਟਵਰਕਿੰਗ, ਆਪਣਾ Azure ਲਿਆਉਣਾ
Cosmos DB / Storage / AI Search) ਅਤੇ ਇਸ ਦੇ ਟੂਲਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਨਾ — ਅੱਗੇ ਜਾਰੀ ਰੱਖੋ
**[ਪਾਠ 5: ਉਤਪਾਦਨ ਲਈ ਹੋਸਟ ਕੀਤੇ Agents](../lesson-5-hosted-agents-production/README.md)**, ਜੋ
ਵਿਚਕਾਰਲੇ ਮਹੱਤਵਪੂਰਨ ਫ਼ਰਕ ਦੀ ਵਿਆਖਿਆ ਕਰਦਾ ਹੈ **ਹੋਸਟ ਕੀਤੇ Agents** ਅਤੇ **ਸਮਰੱਥਾ ਹੋਸਟਾਂ**.

Agent ਤੈਨਾਤ ਹੋ ਜਾਣ ਤੋਂ ਬਾਅਦ, ਤੁਸੀਂ ਇਸ ਨੂੰ [ਰੂਟੀਨਾਂ ਨਾਲ ਤੈਅ ਸਮੇਂ 'ਤੇ ਵੀ ਚਲਾ ਸਕਦੇ ਹੋ](../lesson-10-routines/README.md)
(ਪ੍ਰੀਵਿਊ) ਅਤੇ [ਉਤਪਾਦਨ ਵਿੱਚ ਇਸ ਦੀ ਨਿਗਰਾਨੀ ਕਰ ਸਕਦੇ ਹੋ](../lesson-12-production-monitoring/README.md).
ਸਮੋਕ ਟੈਸਟਾਂ ਅਤੇ ਮੁਲਾਂਕਣਾਂ ਨਾਲ ਤਬਦੀਲੀਆਂ ਨੂੰ ਰੋਕਣ, ਫਿਰ ਜਾਂਚਿਆ ਹੋਇਆ ਵਰਜਨ ਅੱਗੇ ਭੇਜਣ ਲਈ ਵੇਖੋ
[ਪਾਠ 13: CI/Agents ਲਈ CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->