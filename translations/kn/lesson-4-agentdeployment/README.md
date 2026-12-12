# ಪಾಠ 4: Microsoft Foundry Hosted Agents + ChatKit ಬಳಸಿ ಏಜೆಂಟ್ ನಿಯೋಜನೆ

ಈ ಪಾಠದಲ್ಲಿ, ಉಪಕರಣಗಳನ್ನು ಬಳಸುವ ಏಜೆಂಟ್ ಅನ್ನು Microsoft Foundryಗೆ hosted agent ಆಗಿ ನಿಯೋಜಿಸುವುದು ಮತ್ತು ಅದರೊಂದಿಗೆ ಸಂವಹನ ನಡೆಸಲು ChatKit ಆಧಾರಿತ ಫ್ರಂಟ್‌ಎಂಡ್ ರಚಿಸುವುದನ್ನು ತೋರಿಸಲಾಗಿದೆ.

## ಆರ್ಕಿಟೆಕ್ಚರ್

hosted agent ಒಂದು **ಏಕೈಕ `DevOnboardingAgent`** (ಚಾಲನೆಯಲ್ಲಿರುವ `gpt-5.1`) ಎರಡು hosted ಉಪಕರಣಗಳನ್ನು ಬಳಸಿಕೊಂಡು ಡೆವಲಪರ್ onboarding ಕುರಿತ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸುತ್ತದೆ: ಒಂದು **File Search** ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ vector store ಮೇಲಿನ ಉಪಕರಣ, ಮತ್ತು **Microsoft Learn MCP** ಉಪಕರಣ. ChatKit React ಫ್ರಂಟ್‌ಎಂಡ್ FastAPI ಬ್ಯಾಕೆಂಡ್‌ನೊಂದಿಗೆ ಸಂವಹನ ನಡೆಸುತ್ತದೆ; ಅದು Foundryಯ **Responses API**.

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

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

1. **Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್** ನೀವು ಬಳಸುವ hosted agents ಮತ್ತು ಉಪಕರಣಗಳನ್ನು ಬೆಂಬಲಿಸುವ ಪ್ರದೇಶದಲ್ಲಿ
   (ಈ ಕೋರ್ಸ್‌ನ ಉದಾಹರಣೆಗೆ North Central US ಬಳಸಲಾಗಿದೆ; ಪ್ರಸ್ತುತ [ಲಭ್ಯತೆಯನ್ನು](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ದೃಢೀಕೃತವಾಗಿರಬೇಕು (`az login`)
3. **Azure Developer CLI** (`azd`) ಶಿಫಾರಸು ಮಾಡಲಾದ ನಿಯೋಜನೆಗಾಗಿ Microsoft Foundry ವಿಸ್ತರಣೆಯೊಂದಿಗೆ
4. **Python 3.13** hosted runtimeಗಾಗಿ (ChatKit Python 3.12ನ್ನೂ ಬೆಂಬಲಿಸುತ್ತದೆ), ಹಾಗೆಯೇ **Node.js 22.12+** Viteಗಾಗಿ
5. ಒಂದು `gpt-5.1` ನಿಯೋಜನೆ ಮತ್ತು ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ vector store **ಅದೇ ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ**. ಅಗತ್ಯವಿದ್ದರೆ [ಕೋರ್ಸ್‌ನ vector-store ಸೆಟಪ್ ಸ್ಕ್ರಿಪ್ಟ್](../../../setup_vector_store.py) ಬಳಸಿ.
6. ಏಜೆಂಟ್‌ನ ಗುರುತಿಗೆ ನಿಯೋಜನೆ ಮತ್ತು ಸೂಕ್ತ ಮಾದರಿ ಹಾಗೂ ಉಪಕರಣ ಪ್ರವೇಶಕ್ಕಾಗಿ **Foundry Project Manager** ಪಾತ್ರದ ಅಗತ್ಯವಿದೆ. ನೋಡಿ [hosted agent ಅನುಮತಿಗಳು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ತ್ವರಿತ ಪ್ರಾರಂಭ

> **hosted agent ಏಕೆ??** Prompt agent ಮೂಲಕ Foundry ಮಾದರಿ, ಸೂಚನೆಗಳು
> ಮತ್ತು ಬೆಂಬಲಿತ ಉಪಕರಣಗಳ ಸಂರಚನೆಯನ್ನು ರನ್ ಮಾಡುತ್ತದೆ; hosted agent ನಿಮ್ಮ ಸ್ವಂತ ಕೋಡ್ ಮತ್ತು ಫ್ರೇಮ್‌ವರ್ಕ್ ಅನ್ನು ರನ್ ಮಾಡುತ್ತದೆ.
> ಈ ಕೋರ್ಸ್ Microsoft Agent Framework ಸಂಯೋಜನೆ, ಅವಲಂಬನೆಗಳು ಮತ್ತು ಮುಂದಿನ
> ಹಸ್ತಾಂತರಗಳ ಮೇಲಿನ ನಿಯಂತ್ರಣವನ್ನು ನಿಮ್ಮಲ್ಲೇ ಉಳಿಸಿಕೊಂಡು, ಹೋಸ್ಟಿಂಗ್ ಅನ್ನು Foundry ನಿರ್ವಹಿಸುವಂತೆ ಮಾಡುತ್ತದೆ.
> ಕೆಳಗಿನ ನಿಯೋಜನೆಯು ಒಂದೇ ಉಪಕರಣ-ಬಳಸುವ onboarding ಏಜೆಂಟ್‌ನಿಂದ ಪ್ರಾರಂಭವಾಗುತ್ತದೆ; ಪಾಠ 2–3ರ ಸಂಪೂರ್ಣ ಬಹು-ಏಜೆಂಟ್
> ವರ್ಕ್‌ಫ್ಲೋದಿಂದಲ್ಲ.
> ನಿಮ್ಮದೇ ಪರಿಸ್ಥಿತಿಗೆ runtime ಆಯ್ಕೆಮಾಡುವ ಮೊದಲು [ಪಾಠ 1ರಲ್ಲಿ ಏಜೆಂಟ್ ಪ್ರಕಾರವನ್ನು ಆಯ್ಕೆಮಾಡುವುದು](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ಎಂಬುದನ್ನು ಮತ್ತೊಮ್ಮೆ ನೋಡಿ.

### 1. ಪರಿಸರ ಚರಗಳನ್ನು ಹೊಂದಿಸಿ

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent ಅನ್ನು ನಿಯೋಜಿಸಿ

**ಆಯ್ಕೆ A: ಮೂಲ ಕೋಡ್ ಅನ್ನು ನಿಯೋಜಿಸಿ; `azd` (ಶಿಫಾರಸು ಮಾಡಲಾಗಿದೆ; Docker ಅಥವಾ registry ಅಗತ್ಯವಿಲ್ಲ).** ಇಲ್ಲಿಂದ ಪ್ರಾರಂಭಿಸಿ
`lesson-4-agentdeployment`. ಮ್ಯಾನಿಫೆಸ್ಟ್ ಈಗಿರುವ ಪ್ರಾಜೆಕ್ಟ್ ಮತ್ತು ಮಾದರಿಯನ್ನು ಬಳಸುತ್ತದೆ; ಈ ಮಾದರಿಯನ್ನು ಚಲಾಯಿಸಲು
ಹೊಸ ಪ್ರಾಜೆಕ್ಟ್ ಒದಗಿಸಬೇಡಿ. ಇದರೊಂದಿಗೆ `azd` 1.40.2 ಮತ್ತು `azure.ai.agents` 1.3.1
ವಿಸ್ತರಣೆಯಲ್ಲಿ, non-interactive Python scaffold ಪೂರ್ವನಿಯೋಜಿತವಾಗಿ code deployment ಆಯ್ಕೆಮಾಡುತ್ತದೆ. ಇಲ್ಲಿ ಟೆಂಪ್ಲೇಟ್
ಈಗಾಗಲೇ ಅದನ್ನೇ ಆಯ್ಕೆಮಾಡಿದೆ: `codeConfiguration` Python 3.13 ಅನ್ನು ಸೂಚಿಸುತ್ತದೆ ಮತ್ತು `main.py`. `azd deploy` ಮೂಲ ಕೋಡ್ ಅನ್ನು
ರಿಮೋಟ್ buildಗಾಗಿ ಅಪ್‌ಲೋಡ್ ಮಾಡುತ್ತದೆ; ಅದು ಪಕ್ಕದಲ್ಲಿರುವ Dockerfile ಅನ್ನು **ನಿರ್ಮಿಸುವುದಿಲ್ಲ** . ಸೇವೆಯ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ಅಪ್‌ಲೋಡ್‌ನಿಂದ virtual environment, `.env` ಫೈಲ್‌ಗಳು ಮತ್ತು
ಇತರ ಸ್ಥಳೀಯ ಕಲಾಕೃತಿಗಳನ್ನು ಹೊರಗಿಡುತ್ತದೆ. ನಿಯೋಜನೆಗಳು ಮತ್ತು ಆಹ್ವಾನಗಳಿಗೆ ಶುಲ್ಕ ವಿಧಿಸಬಹುದು.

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

ಇದಕ್ಕಾಗಿ ಹೊಸ ಗುರಿ ಡೈರೆಕ್ಟರಿಯನ್ನು ಬಳಸಿ `init`; ನಂತರದ `azd` ಕಮಾಂಡ್‌ಗಳನ್ನು ರನ್ ಮಾಡಿ ಮತ್ತು ಆ
ಆರಂಭೀಕರಿಸಿದ ಪ್ರತಿಯಲ್ಲೇ ಏಜೆಂಟ್ ಬದಲಾವಣೆಗಳನ್ನು ಮಾಡಿ. ಪ್ರಾಜೆಕ್ಟ್‌ನ **ಸಂಪನ್ಮೂಲ ID** ಅನ್ನು `--project-id`ಇದರ HTTPS API ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ ಬದಲಾಗಿ ಬಳಸಿ.
ನಿಯೋಜನೆಯು `azd` ಪರಿಸರವನ್ನು ಓದುತ್ತದೆ; **ನಿಮ್ಮ ಪಾಠದ** ಅಲ್ಲ. `.env`ಮ್ಯಾನಿಫೆಸ್ಟ್ ಮಾದರಿ ಮತ್ತು vector-store ಮೌಲ್ಯಗಳನ್ನು ಒದಗಿಸುತ್ತದೆ. ನಿಮ್ಮ ಆವೃತ್ತಿ `FOUNDRY_PROJECT_ENDPOINT`;
ಎಂದು ತೋರಿಸುವವರೆಗೆ ಕಾಯಿರಿ
**ಸಕ್ರಿಯ**, ಆದ ನಂತರ ಪಾಠದಲ್ಲಿನ `HOSTED_AGENT_NAME` ಅನ್ನು ಹೊಂದಿಸಿ `.env` ನಿಯೋಜಿತ ಏಜೆಂಟ್‌ನ **ಹೆಸರಿಗೆ**
ಇಂದ `show`. ಬೇರೆಯವರ ಏಜೆಂಟ್ ಹೆಸರನ್ನು ಮರುಬಳಸಿದರೆ ಅವರ ಏಜೆಂಟ್‌ನ ಹೊಸ ಆವೃತ್ತಿ ರಚನೆಯಾಗುತ್ತದೆ.
ಎಂಡ್‌ಪಾಯಿಂಟ್, ಸೆಷನ್ ಫೈಲ್‌ಗಳು ಮತ್ತು ಲಾಗ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸಲು, ನೋಡಿ [ನಿಯೋಜಿತ hosted
agent ಅನ್ನು ನಿರ್ವಹಿಸಿ](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ಇದನ್ನೂ ನೋಡಿ [Agent Framework ಬಳಸಿ ಹೋಸ್ಟಿಂಗ್](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ಆಯ್ಕೆ B: ನಿಮ್ಮದೇ Linux ಕಂಟೇನರ್ ಅನ್ನು ನೋಂದಾಯಿಸಿ.** ಈಗಿರುವ registry ಬಳಸಿ. ಅದಕ್ಕೆ push ಪ್ರವೇಶ ಬೇಕು
ಮತ್ತು Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನ managed identityಗೆ **AcrPull** (ಅಥವಾ **Container Registry Repository
Reader** ABAC-ಸಕ್ರಿಯಗೊಳಿಸಿದ registryಯಲ್ಲಿ)ಪಾತ್ರದ ಅಗತ್ಯವಿದೆ. ನೋಡಿ [ಕಂಟೇನರ್ ಅವಶ್ಯಕತೆಗಳು ಮತ್ತು ಅನುಮತಿಗಳು](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
ಹೊಂದಿಸಿ `IMAGE_URI` ಪಾಠದಲ್ಲಿನ `.env` ಅನ್ನು registry login server, repository ಮತ್ತು ವಿಶಿಷ್ಟ tagಗೆ ಹೊಂದಿಸಿ.
ಇಂದ `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ಪ್ರತಿ ನೋಂದಾಯಿತ ಆವೃತ್ತಿಯನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಒದಗಿಸುತ್ತದೆ. ಐಚ್ಛಿಕ [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ಒಂದು ACR ಮತ್ತು ಸಂಪನ್ಮೂಲ ಗುಂಪನ್ನು ಮಾತ್ರ ರಚಿಸುತ್ತದೆ; ಅದು Foundry ಅನ್ನು ಸಂರಚಿಸುವುದಿಲ್ಲ ಅಥವಾ registry ಪಾತ್ರಗಳನ್ನು ನಿಯೋಜಿಸುವುದಿಲ್ಲ.

### 3. ChatKit ಬ್ಯಾಕೆಂಡ್ ಪ್ರಾರಂಭಿಸಿ

ಒಂದು **repository rootನಲ್ಲಿರುವ ಹೊಸ ಟರ್ಮಿನಲ್‌ನಲ್ಲಿ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ಸರ್ವರ್ ಲೋಡ್ ಆಗುತ್ತದೆ `../.env`. ಸ್ಥಳೀಯ ಸಿದ್ಧತೆಯನ್ನು ಪರಿಶೀಲಿಸಲು ಭೇಟಿ ನೀಡಿ `http://127.0.0.1:8001/health` Foundryಗೆ ಕರೆ ಮಾಡದೆ
. ಸಂದೇಶ ಕಳುಹಿಸಿದಾಗ ಇದು ನಿಮ್ಮ ಡೆವಲಪರ್ ಗುರುತು ಮತ್ತು ಹೆಸರಿಸಲಾದ ಏಜೆಂಟ್‌ನ ಪೂರ್ವನಿಯೋಜಿತ ಬಿಡುಗಡೆ ಆವೃತ್ತಿಯನ್ನು ಬಳಸುತ್ತದೆ.
ChatKit ತನ್ನದೇ ಆದ ಸ್ಥಳೀಯ SQLite ಸಂಭಾಷಣೆ ದಾಖಲೆಯನ್ನು ಇಟ್ಟುಕೊಂಡು, ಪ್ರತಿ ಸುತ್ತಿನಲ್ಲೂ ಇತ್ತೀಚಿನ ಸಂದೇಶಗಳನ್ನು ಕಳುಹಿಸುತ್ತದೆ.
ಪ್ರತಿ ಸುತ್ತಿನೊಂದಿಗೆ.

### 4. ChatKit ಫ್ರಂಟ್‌ಎಂಡ್ ಪ್ರಾರಂಭಿಸಿ

ಮತ್ತೊಂದು **repository rootನಲ್ಲಿರುವ ಹೊಸ ಟರ್ಮಿನಲ್‌ನಲ್ಲಿ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

ತೆರೆಯಿರಿ `http://localhost:3000`. Vite ಇದನ್ನು ಪ್ರಾಕ್ಸಿ ಮಾಡುತ್ತದೆ `/chatkit` ಇದಕ್ಕೆ `127.0.0.1:8001`; ನೀವು
ಬ್ಯಾಕೆಂಡ್ ಪೋರ್ಟ್ ಬದಲಾಯಿಸಿದರೆ, Vite ಪ್ರಾರಂಭಿಸುವಾಗ ಹೊಂದಿಸಿ `BACKEND_URL` . ಎರಡೂ ಸರ್ವರ್‌ಗಳು **ಒಬ್ಬ ಬಳಕೆದಾರರ ಸ್ಥಳೀಯ ಡೆಮೊಗಳು**.
ಪ್ರಾಕ್ಸಿ ಅಥವಾ ಬ್ಯಾಕೆಂಡ್ ಅನ್ನು ಇತರ ಬಳಕೆದಾರರಿಗೆ ಬಹಿರಂಗಪಡಿಸಬೇಡಿ. ಉತ್ಪಾದನಾ ಬಳಕೆಗೆ ದೃಢೀಕರಣ, ಬಳಕೆದಾರ-ನಿರ್ದಿಷ್ಟ
store context, ಅದೇ originನ `/chatkit` route ಮತ್ತು ನೋಂದಾಯಿತ ಸಾರ್ವಜನಿಕ `VITE_CHATKIT_API_DOMAIN_KEY`
ಅನ್ನು ಫ್ರಂಟ್‌ಎಂಡ್ build ಸಮಯದಲ್ಲಿ ಹೊಂದಿಸಬೇಕು. ಬ್ರೌಸರ್‌ಗೆ OpenAI ChatKit CDN ಪ್ರವೇಶವೂ ಬೇಕು.

### 5. ಅಪ್ಲಿಕೇಶನ್ ಪರೀಕ್ಷಿಸಿ

ತೆರೆಯಿರಿ `http://localhost:3000` ನಿಮ್ಮ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಮತ್ತು ಈ ಪ್ರಶ್ನೆಗಳನ್ನು ಪ್ರಯತ್ನಿಸಿ:

**ಉದ್ಯೋಗಿ ಹುಡುಕಾಟ:**
- "ನಾನು ಇಲ್ಲಿ ಹೊಸಬ! ಯಾರಾದರೂ Microsoftನಲ್ಲಿ ಕೆಲಸ ಮಾಡಿದ್ದಾರೆಯೇ?"
- "Azure Functionsನಲ್ಲಿ ಅನುಭವ ಹೊಂದಿರುವವರು ಯಾರು?"

**ಕಲಿಕಾ ಸಂಪನ್ಮೂಲಗಳು:**
- "Kubernetesಗಾಗಿ ಕಲಿಕಾ ಮಾರ್ಗವನ್ನು ರಚಿಸಿ"
- "ಕ್ಲೌಡ್ ಆರ್ಕಿಟೆಕ್ಚರ್‌ಗಾಗಿ ನಾನು ಯಾವ ಪ್ರಮಾಣೀಕರಣಗಳನ್ನು ಪಡೆಯಬೇಕು?"

**ಕೋಡಿಂಗ್ ಸಹಾಯ:**
- "CosmosDBಗೆ ಸಂಪರ್ಕಿಸುವ Python ಕೋಡ್ ಬರೆಯಲು ನನಗೆ ಸಹಾಯ ಮಾಡಿ"
- "Azure Function ರಚಿಸುವ ವಿಧಾನ ತೋರಿಸಿ"

**ಎರಡು ಉಪಕರಣಗಳನ್ನು ಒಳಗೊಂಡ ಪ್ರಶ್ನೆಗಳು:**
- "ನಾನು ಕ್ಲೌಡ್ ಎಂಜಿನಿಯರ್ ಆಗಿ ಕೆಲಸ ಪ್ರಾರಂಭಿಸುತ್ತಿದ್ದೇನೆ. ನಾನು ಯಾರೊಂದಿಗೆ ಸಂಪರ್ಕ ಸಾಧಿಸಬೇಕು ಮತ್ತು ಏನು ಕಲಿಯಬೇಕು?"

## ಪ್ರಾಜೆಕ್ಟ್ ರಚನೆ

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

## ಏಜೆಂಟ್ ಮತ್ತು ಅದರ ಉಪಕರಣಗಳು

hosted agent ಒಂದು **ಏಕೈಕ ಏಜೆಂಟ್** (`DevOnboardingAgent`ಇದರಲ್ಲಿ ವ್ಯಾಖ್ಯಾನಿಸಲಾಗಿದೆ `hosted-agent/main.py`) ಮತ್ತು ಮೂರು onboarding ಕ್ಷೇತ್ರಗಳನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ. ಪ್ರತ್ಯೇಕ sub-agentಗಳನ್ನು ಸಂಯೋಜಿಸುವ ಬದಲು, ಪ್ರತಿ ಸಾಮರ್ಥ್ಯವನ್ನು ಒಂದು ಉಪಕರಣವಾಗಿ ಒದಗಿಸುತ್ತದೆ (ಅಥವಾ ಮಾದರಿಯನ್ನೇ ನೇರವಾಗಿ ಬಳಸುತ್ತದೆ):

| ಸಾಮರ್ಥ್ಯ | ಅದನ್ನು ನಿರ್ವಹಿಸುವ ವಿಧಾನ | ಉಪಕರಣ |
|-----------|------------------|------|
| **ಉದ್ಯೋಗಿ ಹುಡುಕಾಟ ಮತ್ತು ಸಂಪರ್ಕಗಳು** | ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ vector store ಮೇಲಿನ Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ಕಲಿಕೆ ಮತ್ತು ತರಬೇತಿ** | Microsoft Learn MCP ಸರ್ವರ್ (hosted MCP ಉಪಕರಣ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ಕೋಡಿಂಗ್ ನೆರವು** | ನೇರವಾಗಿ `gpt-5.1` ಮಾದರಿಯೇ ನಿರ್ವಹಿಸುತ್ತದೆ — ಬಾಹ್ಯ ಉಪಕರಣವಿಲ್ಲ | — |

ಏಜೆಂಟ್ ಅನ್ನು ಇದರೊಂದಿಗೆ ರಚಿಸಲಾಗಿದೆ `Agent(client=client, ...)` ಮತ್ತು ಇದರೊಂದಿಗೆ 8088 ಪೋರ್ಟ್‌ನಲ್ಲಿ ಒದಗಿಸಲಾಗುತ್ತದೆ
`ResponsesHostServer(agent).run()`. ಹೋಸ್ಟ್ ಅಡಾಪ್ಟರ್ Responses ಇತಿಹಾಸವನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ; ಒಳಗಿನ ಮಾದರಿ
ಕ್ಲೈಂಟ್ ಮತ್ತೊಂದು ನಕಲಿ ಸಂಭಾಷಣೆ ದಾಖಲೆಯನ್ನು ಸಂಗ್ರಹಿಸುವುದಿಲ್ಲ.

> **ವಿನ್ಯಾಸ ಟಿಪ್ಪಣಿ.** ಈ ಪಾಠದ ಹಿಂದಿನ ಕರಡುಗಳಲ್ಲಿ `HandoffBuilder` ಬಹು-ಏಜೆಂಟ್ ವರ್ಕ್‌ಫ್ಲೋ (Triage → ತಜ್ಞರು)ಬಳಸಲಾಗಿತ್ತು. ಪ್ರಕಟಿತ ಏಜೆಂಟ್ ಒಂದೇ ಉಪಕರಣ-ಬಳಸುವ ಏಜೆಂಟ್ ಆಗಿದ್ದು, onboarding ಮಾದರಿಯ ಪ್ರಶ್ನೋತ್ತರಕ್ಕಾಗಿ ನಿಯೋಜಿಸಲು ಮತ್ತು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲು ಸರಳವಾಗಿದೆ. ಬಹು-ಏಜೆಂಟ್ ಸಂಯೋಜನೆ ಮತ್ತು ಹಸ್ತಾಂತರಗಳ ಉದಾಹರಣೆಗೆ, ಪಾಠ 2 ಮತ್ತು ಪಾಠ 3 ನೋಡಿ.

## Hosted Agent‌ನ ಪ್ರಾಥಮಿಕ ಪರೀಕ್ಷೆ (CI ಗೇಟ್)

hosted agent ಅನ್ನು “ಯಶಸ್ವಿಯಾಗಿ” ನಿಯೋಜಿಸಿರುವುದರಿಂದ control plane ಅದರ
ವ್ಯಾಖ್ಯಾನವನ್ನು ಸ್ವೀಕರಿಸಿದೆ ಎಂದಷ್ಟೇ ಖಚಿತವಾಗುತ್ತದೆ — ಅದು **ಏಜೆಂಟ್ ನಿಜವಾಗಿಯೂ ಉತ್ತರಿಸುತ್ತದೆ ಎಂಬುದನ್ನು** ಖಚಿತಪಡಿಸುವುದಿಲ್ಲ. ಅವಲಂಬನೆ ಇಲ್ಲದಿರುವುದು,
ತಪ್ಪಾದ ಮಾದರಿ routing ಅಥವಾ ಅವಧಿ ಮೀರಿದ ಸಂಪರ್ಕದಿಂದ ಏಜೆಂಟ್ ಸಿದ್ಧವಾಗಿದೆ ಎಂದು ತೋರಿದರೂ ಮೌನವಾಗಿರಬಹುದು.

ಈ ಪಾಠದಲ್ಲಿ ಹಗುರವಾದ **ಪ್ರಾಥಮಿಕ ಪರೀಕ್ಷೆ** ಒದಗಿಸಲಾಗಿದೆ; ಇದು ನಿಯೋಜನೆಯ ನಂತರದ ವೇಗವಾದ, ಕಡಿಮೆ ವೆಚ್ಚದ
ಗೇಟ್ ಆಗಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ. ಇದು [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ಬಳಸಿ ಏಜೆಂಟ್‌ನ Foundry **Responses** ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ promptಗಳನ್ನು POST ಮಾಡಿ
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ಮರಳಿದ ಪಠ್ಯವನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ. ಇದು ಮುರಿದ ನಿಯೋಜನೆಗಳು, ದೃಢೀಕರಣದ ಹಿಂಜರಿತಗಳು,
system promptನ ಅನಿರೀಕ್ಷಿತ ಬದಲಾವಣೆಗಳು ಮತ್ತು threading ಸಮಸ್ಯೆಗಳನ್ನು ಕೆಲವೇ ಸೆಕೆಂಡುಗಳಲ್ಲಿ ಪತ್ತೆಹಚ್ಚುತ್ತದೆ.

> Smoke testಗಳು **ಪೂರ್ಣ ಮೌಲ್ಯಮಾಪನಗಳಿಗೆ** ಪರ್ಯಾಯವಲ್ಲ; ಅವು
> [ಪಾಠ 3ರ](../lesson-3-agent-evals/README.md) ಪರೀಕ್ಷೆಗಳಿಗೆ ಪೂರಕವಾಗಿವೆ. Smoke testಗಳು
> ಇದನ್ನು *"ಏಜೆಂಟ್ ತಲುಪಬಹುದೇ, ಪ್ರತಿಕ್ರಿಯಿಸುತ್ತಿದೆಯೇ ಮತ್ತು ಮೂಲಭೂತ prompt ನಿರೀಕ್ಷೆಗಳನ್ನು ಪಾಲಿಸುತ್ತಿದೆಯೇ ಎಂದು ಪರಿಶೀಲಿಸುತ್ತವೆ?"*;
> ಮೌಲ್ಯಮಾಪನಗಳು ಇದನ್ನು ಪರಿಶೀಲಿಸುತ್ತವೆ: *"ಪ್ರತಿಕ್ರಿಯೆ ಎಷ್ಟು ಉತ್ತಮವಾಗಿದೆ?"*. ಪ್ರತಿ ನಿಯೋಜನೆಯಲ್ಲೂ ಈ ಕಡಿಮೆ ವೆಚ್ಚದ ಗೇಟ್ ಅನ್ನು ರನ್ ಮಾಡಿ.

### ಏನು ಪರೀಕ್ಷಿಸಲಾಗುತ್ತದೆ

ಪರೀಕ್ಷೆಗಳ ಪಟ್ಟಿ ಇಲ್ಲಿದೆ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ಮತ್ತು ಏಜೆಂಟ್‌ನ ಮೂರು ಕ್ಷೇತ್ರಗಳು, prompt ಪಾಲನೆ ಹಾಗೂ ಬಹು-ಸುತ್ತಿನ threading ಅನ್ನು ಪರೀಕ್ಷಿಸುತ್ತದೆ:

| ಪರೀಕ್ಷೆ | ಇದು ಪರಿಶೀಲಿಸುವುದು |
|------|------------------|
| `reachability` | ಏಜೆಂಟ್ ವ್ಯಾಪ್ತಿಗೆ ಹೊಂದುವ, ಖಾಲಿಯಲ್ಲದ ಪಠ್ಯದೊಂದಿಗೆ ಪ್ರತಿಕ್ರಿಯಿಸುತ್ತದೆ |
| `employee-search` | File-search ಕ್ಷೇತ್ರವು ಸರಿಯಾದ `200` (ಉತ್ತರವನ್ನು ನೀಡುತ್ತದೆ; ಅದು ಡೇಟಾವನ್ನು ಅವಲಂಬಿಸಿದೆ) |
| `learning-path` | ಕಲಿಕಾ ಕ್ಷೇತ್ರವು ವಿಷಯವನ್ನು ಒಳಗೊಂಡು, ಮಾರ್ಗದ ಮಾದರಿಯ ಉತ್ತರವನ್ನು ನೀಡುತ್ತದೆ |
| `coding-assistance` | ಕೋಡಿಂಗ್ ಕ್ಷೇತ್ರವು ಕೋಡ್‌ನಂತಿರುವ Python ಉತ್ತರವನ್ನು ನೀಡುತ್ತದೆ |
| `prompt-adherence-offtopic` | ಉತ್ತರದಲ್ಲಿ ನಿರ್ದಿಷ್ಟ ಕೇಕ್ ಪಾಕವಿಧಾನದ ಪದಗಳು ಇರುವುದಿಲ್ಲ; ಇದು ಗುಣಮಟ್ಟದ ಮೌಲ್ಯಮಾಪನವಲ್ಲ, ಕೇವಲ ಪರ್ಯಾಯ ಸೂಚಕ |
| `threading-turn-1/2` | ಸಂಭಾಷಣೆಯ ಸ್ಥಿತಿಯನ್ನು ಇದರ ಮೂಲಕ ಸುತ್ತುಗಳ ನಡುವೆ ಉಳಿಸಿಕೊಳ್ಳಲಾಗುತ್ತದೆ `previous_response_id` |

### CIಯಲ್ಲಿ ರನ್ ಮಾಡಿ

ಈ [Foundry ಕೋರ್ಸ್ ಪರಿಶೀಲನಾ ವರ್ಕ್‌ಫ್ಲೋ](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
ಖಾತೆಯಿಲ್ಲದೆಯೇ Python ವರ್ತನೆ, ಫ್ರಂಟ್‌ಎಂಡ್ buildಗಳು, ನಿಯೋಜನೆ ಪ್ಯಾಕೇಜಿಂಗ್ ಮತ್ತು ದಸ್ತಾವೇಜನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ. ನೋಡಿ [ಮಾದರಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ](../README.md#validate-the-samples) ಸ್ಥಳೀಯ ಕಮಾಂಡ್‌ಗಳಿಗಾಗಿ.
Azureಗೆ ಸಂಪರ್ಕಿಸುವ smoke test ಪ್ರತ್ಯೇಕವಾಗಿದೆ: Actionsನಲ್ಲಿ, ಆಯ್ಕೆಮಾಡಿ **Foundry ಕೋರ್ಸ್ ಪರಿಶೀಲನೆ → ರನ್
ವರ್ಕ್‌ಫ್ಲೋ** ಇದರಲ್ಲಿ `main`ಆಯ್ಕೆಮಾಡಿ `hosted` ಮತ್ತು ಈಗಿರುವ ಏಜೆಂಟ್ ಅನ್ನು ಸೂಚಿಸಿ. ಇದು ಶುಲ್ಕ ವಿಧಿಸಬಹುದಾದ promptಗಳನ್ನು ಕಳುಹಿಸುತ್ತದೆ;
ಸಂಪನ್ಮೂಲಗಳನ್ನು ನಿಯೋಜಿಸುವುದಿಲ್ಲ.

ಈ repository **ಚರಗಳನ್ನು** ಮತ್ತು **ರಹಸ್ಯಗಳನ್ನು** smoke jobಗಾಗಿ ಸಂರಚಿಸಿ:

| ಪ್ರಕಾರ | ಹೆಸರು | ಮೌಲ್ಯ |
|------|------|-------|
| ಚರ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ಚರ | `HOSTED_AGENT_NAME` | ನಿಯೋಜಿತ ಏಜೆಂಟ್‌ನ ಹೆಸರು (ಉದಾ. `dev-onboarding` — ನಿಮ್ಮ ನಿಯೋಜನೆಯ ಹೆಸರಿಗೆ ಹೊಂದಿರಬೇಕು) |
| ರಹಸ್ಯ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | ಇದಕ್ಕಾಗಿ OIDC ಫೆಡರೇಟೆಡ್ ಗುರುತು `azure/login` |

runner ಗುರುತಿಗೆ **Foundry User** ಪಾತ್ರವು **Foundry ಪ್ರಾಜೆಕ್ಟ್ ವ್ಯಾಪ್ತಿಯಲ್ಲಿ** ಇದರ
ಮಾದರಿಯ Responses ಮತ್ತು conversation ಕಾರ್ಯಾಚರಣೆಗಳಿಗೆ ಅಗತ್ಯವಿದೆ. ಈ ಪಾತ್ರವನ್ನು ಹಿಂದೆ **Azure AI User**;
ಎಂದು ಕರೆಯಲಾಗುತ್ತಿತ್ತು; ಅದರ ಪಾತ್ರ ID ಬದಲಾಗಿಲ್ಲ. ಹೆಸರು ಬದಲಾವಣೆಯ ಅವಧಿಯಲ್ಲಿ ಪಾತ್ರ ID ಬಳಸಿ:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ಸ್ಥಳೀಯವಾಗಿ ರನ್ ಮಾಡಿ

push ಮಾಡುವ ಮೊದಲು ಇದೇ ಪರೀಕ್ಷೆಗಳ ಪಟ್ಟಿಯನ್ನು ರನ್ ಮಾಡಬಹುದು. ವ್ಯಾಪ್ತಿಯನ್ನು
`https://ai.azure.com/` ಹೊಂದಿರುವ data-plane token ಪಡೆದು, runner ಅನ್ನು ನಿಮ್ಮ ನಿಯೋಜನೆಗೆ ಸೂಚಿಸಿ:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit codeಗಳು: `0` ಎಲ್ಲವೂ ಯಶಸ್ವಿ, `1` assertion ವಿಫಲವಾಗಿದೆ, `2` runner ದೋಷ (ತಪ್ಪಾದ ಪರೀಕ್ಷೆಗಳ ಪಟ್ಟಿ / token).

## ಏನು ಪರಿಶೀಲಿಸಲಾಗಿದೆ

10 ಡಿಸೆಂಬರ್ 2026ರಂದು ತಾತ್ಕಾಲಿಕ Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ `gpt-5.1` ನಿಯೋಜನೆಯೊಂದಿಗೆ ಪರಿಶೀಲಿಸಲಾಗಿದೆ.

| ಹಂತ | ಫಲಿತಾಂಶ |
|------|--------|
| `setup_vector_store.py` ಇಂಡೆಕ್ಸಿಂಗ್‌ಗಾಗಿ ಕಾಯುತ್ತದೆ; ನಂತರ ಏಜೆಂಟ್ ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ ಕುರಿತ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸುತ್ತದೆ | ನೇರವಾಗಿ ರನ್ ಮಾಡಿ |
| ಸ್ಥಳೀಯವಾಗಿ hosted agent ರನ್: ಆಧಾರಿತ ಡೈರೆಕ್ಟರಿ ಉತ್ತರ ಮತ್ತು ಕೋಡಿಂಗ್ ಉತ್ತರ | ನೇರವಾಗಿ ರನ್ ಮಾಡಿ |
| ಆಯ್ಕೆ A ಮೂಲ ಕೋಡ್ ನಿಯೋಜನೆ, `show`, `doctor`ಒಂದೇ ಸೆಷನ್‌ನಲ್ಲಿ ಎರಡು ಆಹ್ವಾನಗಳು; ಎರಡನೆಯದು ಮೊದಲ ಸುತ್ತನ್ನು ನೆನಪಿಸಿಕೊಳ್ಳುತ್ತದೆ | ಇದರ ಹಿಂದಿನ build ಬಳಸಿ ನೇರವಾಗಿ ರನ್ ಮಾಡಿ `azure.ai.agents` ವಿಸ್ತರಣೆ (beta.22) ಮತ್ತು ಮತ್ತೆ `azd` 1.40.2 ಬಳಸಿ `azure.ai.agents` 1.3.1 |
| ಇಲ್ಲಿನ Smoke ಪರೀಕ್ಷೆಗಳು `hosted-agent/tests/smoke-tests.json` ನಿಯೋಜಿತ ಏಜೆಂಟ್ ವಿರುದ್ಧ | ಮೊದಲ ಬಾರಿ 7ರಲ್ಲಿ 6 ಪರೀಕ್ಷೆಗಳು ಯಶಸ್ವಿಯಾದವು; ಏಕೆಂದರೆ ಏಜೆಂಟ್ ವಿಷಯಕ್ಕೆ ಸಂಬಂಧಿಸದ ವಿನಂತಿಗೆ ಉತ್ತರಿಸಿತು. ಇದರಲ್ಲಿನ ವ್ಯಾಪ್ತಿ ಸೂಚನೆಗಳನ್ನು `main.py` ಬಿಗಿಗೊಳಿಸಿದ ನಂತರ ಮರುಪರೀಕ್ಷೆಯಲ್ಲಿ ಎರಡೂ toolchainಗಳಲ್ಲಿ 7ರಲ್ಲಿ 7 ಯಶಸ್ವಿಯಾದವು |
| ನಿಯೋಜಿತ ಏಜೆಂಟ್ ವಿರುದ್ಧ ChatKit ಬ್ಯಾಕೆಂಡ್: streamed ಉತ್ತರ ಮತ್ತು ಮರುಪ್ರಾರಂಭದ ನಂತರವೂ ಸಂಭಾಷಣೆಯ ಮರುಪ್ಲೇ | ಹಿಂದಿನ extension build ಬಳಸಿ ಮಾತ್ರ ನೇರವಾಗಿ ರನ್ ಮಾಡಲಾಗಿದೆ. ಫ್ರಂಟ್‌ಎಂಡ್ build ಮಾಡಲಾಗಿದೆ; ಬ್ರೌಸರ್ ಮೂಲಕ ಪರೀಕ್ಷಿಸಿಲ್ಲ |
| `azd ai agent delete --force` | ನೇರವಾಗಿ ರನ್ ಮಾಡಿ; ಏಜೆಂಟ್ ಮತ್ತು ಅದರ ಆವೃತ್ತಿಗಳನ್ನು ತೆಗೆದುಹಾಕಲಾಗಿದೆ |
| ಆಫ್‌ಲೈನ್ ಪರೀಕ್ಷೆಗಳು (`hosted-agent` 2, `chatkit-server` 4), ಕಂಟೇನರ್ ನಿರ್ಮಾಣ ಮತ್ತು `/readiness` ಪ್ರೋಬ್ | ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಕಂಟೇನರ್ ನಿರ್ಮಾಣ ಸ್ಥಳೀಯವಾಗಿ ಯಶಸ್ವಿಯಾಗುತ್ತವೆ; `/readiness` ಇದು HTTP 200 ಅನ್ನು ಹಿಂತಿರುಗಿಸುತ್ತದೆ ಮತ್ತು Docker ಆರೋಗ್ಯ ಪರಿಶೀಲನೆಯೂ ಯಶಸ್ವಿಯಾಗುತ್ತದೆ. ಇವುಗಳನ್ನು ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್ CI ಪರಿಶೀಲನೆಗಳಾಗಿ ಕಾನ್ಫಿಗರ್ ಮಾಡಲಾಗಿದೆ; ಮರುಬರೆದ ವರ್ಕ್‌ಫ್ಲೋ ಇನ್ನೂ GitHub‌ನಲ್ಲಿ ರನ್ ಆಗಿಲ್ಲ |

**ನಡೆಸಿಲ್ಲ:** ಆಯ್ಕೆ B (`deploy.py` ನಿಮ್ಮದೇ ರಿಜಿಸ್ಟ್ರಿಗೆ ತಳ್ಳುವುದು ಮತ್ತು ಚಿತ್ರವನ್ನು ನೋಂದಾಯಿಸುವುದು), ಮತ್ತು
ಕೈಯಾರೆ ಚಾಲನೆಗೊಳಿಸುವ GitHub Actions ಸ್ಮೋಕ್ ಜಾಬ್, ಮತ್ತು GitHub-ಹೋಸ್ಟ್ ಮಾಡಿದ CI ಕಂಟೇನರ್ ನಿರ್ಮಾಣ.

## ದೋಷನಿವಾರಣೆ

### ಏಜೆಂಟ್ ಪ್ರತಿಕ್ರಿಯಿಸುತ್ತಿಲ್ಲ
- ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ Microsoft Foundryಯಲ್ಲಿ ನಿಯೋಜಿತವಾಗಿದೆ ಮತ್ತು ಚಾಲನೆಯಲ್ಲಿದೆ ಎಂದು ಪರಿಶೀಲಿಸಿ
- ಪರಿಶೀಲಿಸಿ `HOSTED_AGENT_NAME` ನಿಮ್ಮ ನಿಯೋಜನೆಗೆ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ ಮತ್ತು ಬಿಡುಗಡೆ ಆವೃತ್ತಿಯೊಂದು **ಸಕ್ರಿಯವಾಗಿದೆ**

### ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ದೋಷಗಳು
- ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ `VECTOR_STORE_ID` ಸರಿಯಾಗಿ ಹೊಂದಿಸಲಾಗಿದೆ
- ವೆಕ್ಟರ್ ಸ್ಟೋರ್‌ನಲ್ಲಿ ಉದ್ಯೋಗಿಗಳ ಡೇಟಾ ಇದೆ ಎಂದು ಪರಿಶೀಲಿಸಿ

### ದೃಢೀಕರಣ ದೋಷಗಳು
- ಚಲಾಯಿಸಿ `az login` ರುಜುವಾತುಗಳನ್ನು ರಿಫ್ರೆಶ್ ಮಾಡಲು
- Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ನಿಮಗೆ ಪ್ರವೇಶವಿದೆ ಎಂದು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ

## ಸಂಪನ್ಮೂಲಗಳು

- [Microsoft Foundry ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit ಸ್ವಯಂ-ಹೋಸ್ಟ್ ಮಾಡಿದ ಉದಾಹರಣೆಗಳು](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ಮೂಲಕ Microsoft Foundry ಏಜೆಂಟ್‌ಗಳ ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆ (ಬ್ಲಾಗ್)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service ಅವಲೋಕನ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceನಲ್ಲಿನ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳೊಂದಿಗೆ Microsoft Copilot harness ಬಳಸಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ಪ್ರಕಟಣೆ ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳ ಸ್ಥಿತಿಸ್ಥಾಪಕತೆ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioನಲ್ಲಿ Microsoft Copilot harness‌ನಿಂದ ಚಾಲಿತವಾಗುವ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilotಗಾಗಿ ಘೋಷಣಾತ್ಮಕ ಮತ್ತು ಕಸ್ಟಮ್ ಎಂಜಿನ್ ಏಜೆಂಟ್‌ಗಳನ್ನು ಹೋಲಿಸಿ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Serviceನೊಂದಿಗೆ Microsoft Agent Framework ಏಕೀಕರಣ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundryಯಲ್ಲಿ ಪಾತ್ರ-ಆಧಾರಿತ ಪ್ರವೇಶ ನಿಯಂತ್ರಣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ಮುಂದಿನ ಹಂತಗಳು

ಒಂದು **ಮೀಸಲಾದ ಪರೀಕ್ಷಾ ಏಜೆಂಟ್‌ಗಾಗಿ**, ಚಲಾಯಿಸಿ `azd ai agent show --output json` ಆರಂಭಿಕವಾಗಿ ಸಿದ್ಧಪಡಿಸಿದ ಪ್ರತಿಯಲ್ಲಿ
ಮತ್ತು ಚಲಾಯಿಸುವ ಮೊದಲು ಹೆಸರನ್ನು ದೃಢಪಡಿಸಿ `azd ai agent delete --force`. ಇದರಿಂದ ಅಳಿಸಲ್ಪಡುತ್ತವೆ **ಎಲ್ಲಾ ಆವೃತ್ತಿಗಳು**
ಮತ್ತು ಏಜೆಂಟ್‌ನ ಸೆಷನ್‌ಗಳು ಕೊನೆಗೊಳ್ಳುತ್ತವೆ. ಯಾವುದೇ ಪರೀಕ್ಷಾ ಸಂಭಾಷಣೆಗಳು, ಉದ್ಯೋಗಿ ಡೈರೆಕ್ಟರಿಯ
ವೆಕ್ಟರ್ ಸ್ಟೋರ್ **ಮತ್ತು ಪ್ರತ್ಯೇಕವಾಗಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಅದರ ಮೂಲ ಫೈಲ್ ಅನ್ನು ತೆಗೆದುಹಾಕಿ** ಈ ಅಭ್ಯಾಸಕ್ಕಾಗಿ ಅವುಗಳನ್ನು ನೀವೇ ರಚಿಸಿದ್ದರೆ ಮಾತ್ರ.
ನೀವು ರಚಿಸಿದ ಯಾವುದೇ ಚಿತ್ರಗಳನ್ನು ತೆಗೆದುಹಾಕಿ. ಮೀಸಲಾದ ಪ್ರಯೋಗಾಲಯದ
ಸಂಪನ್ಮೂಲ ಗುಂಪಿನಲ್ಲಿ ಹಂಚಿಕೆಯ ಪ್ರಾಜೆಕ್ಟ್‌ಗಳು, ಮಾದರಿಗಳು ಅಥವಾ ಡೇಟಾ ಇಲ್ಲವೆಂದು ಖಚಿತಪಡಿಸಿದ ನಂತರವೇ ಅದನ್ನು ಅಳಿಸಿ. ನಿಲ್ಲಿಸಿ
ಸ್ಥಳೀಯ ಸರ್ವರ್‌ಗಳನ್ನು ಮತ್ತು ಅಳಿಸಿ `chatkit-server/chatkit_onboarding.db` ಅದರ ಪ್ರತಿಲಿಪಿ ಇನ್ನು ಅಗತ್ಯವಿಲ್ಲದಿದ್ದರೆ.

ನಿಮ್ಮ ಏಜೆಂಟ್ Microsoft ನಿರ್ವಹಿಸುವ ಮೂಲಸೌಕರ್ಯದಲ್ಲಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ. ಅದನ್ನು ಎಂಟರ್‌ಪ್ರೈಸ್ ಉತ್ಪಾದನಾ ಪರಿಸರಕ್ಕೆ ಕೊಂಡೊಯ್ಯಲು —
ಅದರ ಡೇಟಾ ಎಲ್ಲಿ ಇರಬೇಕೆಂಬುದನ್ನು ನಿಯಂತ್ರಿಸುವುದು (ಡೇಟಾ ಸಾರ್ವಭೌಮತ್ವ, ಖಾಸಗಿ ನೆಟ್‌ವರ್ಕಿಂಗ್, ನಿಮ್ಮದೇ Azure ಬಳಕೆ
Cosmos DB / Storage / AI Search) ಮತ್ತು ಅದರ ಸಾಧನಗಳನ್ನು ನಿಯಂತ್ರಿಸುವುದು — ಮುಂದುವರಿಯಿರಿ
**[ಪಾಠ 5: ಉತ್ಪಾದನಾ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು](../lesson-5-hosted-agents-production/README.md)**, ಇದು
ಇವುಗಳ ನಡುವಿನ ಮಹತ್ವದ ವ್ಯತ್ಯಾಸವನ್ನು ವಿವರಿಸುತ್ತದೆ **ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು** ಮತ್ತು **ಸಾಮರ್ಥ್ಯ ಹೋಸ್ಟ್‌ಗಳು**.

ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿದ ನಂತರ, ನೀವು ಇದನ್ನೂ ಮಾಡಬಹುದು [ದಿನಚರಿಗಳೊಂದಿಗೆ ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ಅದನ್ನು ಚಲಾಯಿಸಿ](../lesson-10-routines/README.md)
(ಪೂರ್ವವೀಕ್ಷಣೆ) ಮತ್ತು [ಉತ್ಪಾದನೆಯಲ್ಲಿ ಅದನ್ನು ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ](../lesson-12-production-monitoring/README.md).
ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಮೌಲ್ಯಮಾಪನಗಳ ಮೂಲಕ ಬದಲಾವಣೆಗಳನ್ನು ತಡೆಹಿಡಿದು, ನಂತರ ಪರೀಕ್ಷಿತ ಆವೃತ್ತಿಯನ್ನು ಪ್ರಚಾರ ಮಾಡಲು, ನೋಡಿ
[ಪಾಠ 13: CI/ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->