# ಪಾಠ 4: Microsoft Foundry Hosted Agents + ChatKit ಮೂಲಕ ಏಜೆಂಟ್ ನಿಯೋಜನೆ

ಈ ಪಾಠದಲ್ಲಿ, ಉಪಕರಣಗಳನ್ನು ಬಳಸುವ ಏಜೆಂಟ್ ಅನ್ನು Microsoft Foundryಗೆ hosted agent ಆಗಿ ಹೇಗೆ ನಿಯೋಜಿಸುವುದು ಮತ್ತು ಅದರೊಂದಿಗೆ ಸಂವಹನ ನಡೆಸಲು ChatKit ಆಧಾರಿತ ಮುಂಭಾಗವನ್ನು ಹೇಗೆ ರಚಿಸುವುದು ಎಂಬುದನ್ನು ತೋರಿಸಲಾಗಿದೆ.

## ವಾಸ್ತುಶಿಲ್ಪ

Hosted agent ಒಂದು **ಏಕೈಕ `DevOnboardingAgent`** (ಇಲ್ಲಿ ಕಾರ್ಯನಿರ್ವಹಿಸುವ `gpt-5.1`) ಎರಡು hosted ಉಪಕರಣಗಳನ್ನು ಬಳಸಿ ಡೆವಲಪರ್ ಆನ್‌ಬೋರ್ಡಿಂಗ್ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸುತ್ತದೆ: ಒಂದು **File Search** ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ ವೆಕ್ಟರ್ ಸ್ಟೋರ್‌ನಲ್ಲಿನ ಉಪಕರಣ ಮತ್ತು **Microsoft Learn MCP** ಉಪಕರಣ. ChatKit React ಮುಂಭಾಗವು FastAPI ಬ್ಯಾಕೆಂಡ್‌ನೊಂದಿಗೆ ಮಾತನಾಡುತ್ತದೆ; ಅದು Foundry **Responses API**.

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

1. **Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್** hosted agents ಮತ್ತು ನೀವು ಬಳಸುವ ಉಪಕರಣಗಳನ್ನು ಬೆಂಬಲಿಸುವ ಪ್ರದೇಶದಲ್ಲಿರಬೇಕು
   (ಈ ಕೋರ್ಸ್‌ನಲ್ಲಿ North Central US ಅನ್ನು ಉದಾಹರಣೆಯಾಗಿ ಬಳಸಲಾಗಿದೆ; [ಪ್ರಸ್ತುತ ಲಭ್ಯತೆ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** ದೃಢೀಕೃತವಾಗಿರಬೇಕು (`az login`)
3. **Azure Developer CLI** (`azd`) ಶಿಫಾರಸು ಮಾಡಲಾದ ನಿಯೋಜನೆಗಾಗಿ Microsoft Foundry ವಿಸ್ತರಣೆಯೊಂದಿಗೆ
4. **Python 3.13** hosted ರನ್‌ಟೈಮ್‌ಗಾಗಿ (ChatKit Python 3.12ನ್ನೂ ಬೆಂಬಲಿಸುತ್ತದೆ), ಮತ್ತು **Node.js 22.12+** Viteಗಾಗಿ
5. ಒಂದು `gpt-5.1` ನಿಯೋಜನೆ ಮತ್ತು ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ ವೆಕ್ಟರ್ ಸ್ಟೋರ್ **ಅದೇ ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ**. ಅಗತ್ಯವಿದ್ದರೆ [ಕೋರ್ಸ್‌ನ ವೆಕ್ಟರ್-ಸ್ಟೋರ್ ಸೆಟಪ್ ಸ್ಕ್ರಿಪ್ಟ್](../../../setup_vector_store.py) ಬಳಸಿ.
6. ಏಜೆಂಟ್‌ನ ಗುರುತಿಗಾಗಿ ನಿಯೋಜಿಸಲು **Foundry Project Manager** ಪಾತ್ರ ಮತ್ತು ಸೂಕ್ತ ಮಾದರಿ ಹಾಗೂ ಉಪಕರಣ ಪ್ರವೇಶ ಅಗತ್ಯವಿದೆ. ನೋಡಿ [hosted agent ಅನುಮತಿಗಳು](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## ತ್ವರಿತ ಪ್ರಾರಂಭ

> **Hosted agent ಏಕೆ?** Prompt agent, ಮಾದರಿ, ಸೂಚನೆಗಳು
> ಮತ್ತು ಬೆಂಬಲಿತ ಉಪಕರಣಗಳ ಸಂರಚನೆಯನ್ನು Foundry ಮೂಲಕ ಚಲಾಯಿಸುತ್ತದೆ; hosted agent ನಿಮ್ಮ ಸ್ವಂತ ಕೋಡ್ ಮತ್ತು ಫ್ರೇಮ್‌ವರ್ಕ್ ಅನ್ನು ಚಲಾಯಿಸುತ್ತದೆ.
> ಈ ಕೋರ್ಸ್‌ನಲ್ಲಿ Microsoft Agent Framework ಆರ್ಕೆಸ್ಟ್ರೇಶನ್, ಅವಲಂಬನೆಗಳು ಮತ್ತು ಭವಿಷ್ಯದ
> ಹಸ್ತಾಂತರಗಳ ಮೇಲಿನ ನಿಯಂತ್ರಣ ನಿಮ್ಮಲ್ಲೇ ಉಳಿಯುತ್ತದೆ; hosting ಅನ್ನು Foundry ನಿರ್ವಹಿಸುತ್ತದೆ.
> ಕೆಳಗಿನ ನಿಯೋಜನೆಯು ಒಂದೇ ಉಪಕರಣ ಬಳಸುವ ಆನ್‌ಬೋರ್ಡಿಂಗ್ ಏಜೆಂಟ್‌ನಿಂದ ಪ್ರಾರಂಭವಾಗುತ್ತದೆ; ಪಾಠಗಳು 2–3ರ ಸಂಪೂರ್ಣ ಬಹು-ಏಜೆಂಟ್
> ವರ್ಕ್‌ಫ್ಲೋದಿಂದಲ್ಲ.
> ನಿಮ್ಮದೇ ಸನ್ನಿವೇಶಕ್ಕಾಗಿ ರನ್‌ಟೈಮ್ ಆಯ್ಕೆ ಮಾಡುವ ಮೊದಲು ಪಾಠ 1ರ [ಏಜೆಂಟ್ ಪ್ರಕಾರ ಆಯ್ಕೆ](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> ವಿಭಾಗವನ್ನು ಮತ್ತೊಮ್ಮೆ ನೋಡಿ.

### 1. ಪರಿಸರ ವೇರಿಯೇಬಲ್‌ಗಳನ್ನು ಹೊಂದಿಸಿ

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent ಅನ್ನು ನಿಯೋಜಿಸಿ

**ಆಯ್ಕೆ A: ಇದರೊಂದಿಗೆ ಮೂಲ ಕೋಡ್ ಅನ್ನು ನಿಯೋಜಿಸಿ `azd` (ಶಿಫಾರಸು ಮಾಡಲಾಗಿದೆ; Docker ಅಥವಾ ರಿಜಿಸ್ಟ್ರಿ ಅಗತ್ಯವಿಲ್ಲ).** ಇಲ್ಲಿ ಪ್ರಾರಂಭಿಸಿ
`lesson-4-agentdeployment`.
ಈ ಮಾದರಿಯನ್ನು ಚಲಾಯಿಸಲು ಮಾತ್ರ ಹೊಸ ಪ್ರಾಜೆಕ್ಟ್ ಒದಗಿಸಬೇಡಿ. ಇದರೊಂದಿಗೆ `azd` 1.40.2 ಮತ್ತು `azure.ai.agents` 1.3.1
ವಿಸ್ತರಣೆಯನ್ನು ಬಳಸಿದಾಗ, ಸಂವಾದಾತ್ಮಕವಲ್ಲದ Python ಸ್ಕ್ಯಾಫೋಲ್ಡ್ ಡೀಫಾಲ್ಟ್ ಆಗಿ ಕೋಡ್ ನಿಯೋಜನೆಯನ್ನು ಆಯ್ಕೆಮಾಡುತ್ತದೆ. ಇಲ್ಲಿ ಟೆಂಪ್ಲೇಟ್ ಈಗಾಗಲೇ ಅದನ್ನೇ ಆಯ್ಕೆಮಾಡಿದೆ:
ಇದನ್ನು `codeConfiguration` Python 3.13 ಬಳಸುವಂತೆ ನಿರ್ದಿಷ್ಟಪಡಿಸುತ್ತದೆ ಮತ್ತು `main.py`. `azd deploy` ಅಪ್‌ಲೋಡ್ ಮಾಡುತ್ತದೆ
ರಿಮೋಟ್ ಬಿಲ್ಡ್‌ಗಾಗಿ ಮೂಲ ಕೋಡ್; ಅದು ಪಕ್ಕದಲ್ಲಿರುವ Dockerfile ಅನ್ನು **ನ** ನಿರ್ಮಿಸುವುದಿಲ್ಲ. ಸೇವೆಯ
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ಅಪ್‌ಲೋಡ್‌ನಿಂದ ವರ್ಚುವಲ್ ಎನ್ವಿರಾನ್‌ಮೆಂಟ್, `.env` ಫೈಲ್‌ಗಳು ಮತ್ತು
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

ಇದಕ್ಕಾಗಿ ಹೊಸ ಗುರಿ ಡೈರೆಕ್ಟರಿಯನ್ನು ಬಳಸಿ `init`; ನಂತರದ `azd` ಆಜ್ಞೆಗಳನ್ನು ಚಲಾಯಿಸಿ ಮತ್ತು ಆ
ಆರಂಭೀಕರಿಸಿದ ಪ್ರತಿಯಲ್ಲೇ ಏಜೆಂಟ್ ಬದಲಾವಣೆಗಳನ್ನು ಮಾಡಿ. ಪ್ರಾಜೆಕ್ಟ್‌ನ **ಸಂಪನ್ಮೂಲ ID** ಅನ್ನು `--project-id`HTTPS API ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಾಗಿ ಅಲ್ಲ, ಬಳಸಿ.
ನಿಯೋಜನೆಯು `azd` ಪರಿಸರವನ್ನು ಓದುತ್ತದೆ, **ನಿಮ್ಮ** ಪಾಠದ ಪರಿಸರವನ್ನು ಅಲ್ಲ `.env`. Foundry ಇದನ್ನು ಸೇರಿಸುತ್ತದೆ `FOUNDRY_PROJECT_ENDPOINT`;
ಮ್ಯಾನಿಫೆಸ್ಟ್ ಮಾದರಿ ಮತ್ತು ವೆಕ್ಟರ್-ಸ್ಟೋರ್ ಮೌಲ್ಯಗಳನ್ನು ಒದಗಿಸುತ್ತದೆ. ನಿಮ್ಮ ಆವೃತ್ತಿ ಹೀಗೆ ವರದಿ ಮಾಡುವವರೆಗೆ ಕಾಯಿರಿ
**ಸಕ್ರಿಯವಾಗಿದೆ**, ನಂತರ ಹೊಂದಿಸಿ `HOSTED_AGENT_NAME` ಪಾಠದಲ್ಲಿ `.env` ನಿಯೋಜಿತ ಏಜೆಂಟ್‌ನ **ಹೆಸರಿಗೆ**
ಇಂದ `show`. ಬೇರೊಬ್ಬರ ಏಜೆಂಟ್ ಹೆಸರನ್ನು ಮರುಬಳಕೆ ಮಾಡಿದರೆ ಅವರ ಏಜೆಂಟ್‌ನ ಹೊಸ ಆವೃತ್ತಿ ಸೃಷ್ಟಿಯಾಗುತ್ತದೆ.
ಎಂಡ್‌ಪಾಯಿಂಟ್, ಸೆಷನ್ ಫೈಲ್‌ಗಳು ಮತ್ತು ಲಾಗ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸಲು, ನೋಡಿ [ನಿಯೋಜಿತ hosted agent ಅನ್ನು ನಿರ್ವಹಿಸಿ
ಏಜೆಂಟ್](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
ಇದನ್ನೂ ನೋಡಿ [Agent Framework ಮೂಲಕ hosting](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**ಆಯ್ಕೆ B: ನಿಮ್ಮದೇ Linux ಕಂಟೇನರ್ ಅನ್ನು ನೋಂದಾಯಿಸಿ.** ಈಗಿರುವ ರಿಜಿಸ್ಟ್ರಿಯನ್ನು ಬಳಸಿ. ಅದಕ್ಕೆ ಪುಶ್ ಮಾಡುವ ಪ್ರವೇಶ ನಿಮಗೆ ಬೇಕು
ಮತ್ತು Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನ ನಿರ್ವಹಿತ ಗುರುತಿಗೆ **AcrPull** (ಅಥವಾ **Container Registry Repository
Reader** ABAC-ಸಕ್ರಿಯಗೊಳಿಸಿದ ರಿಜಿಸ್ಟ್ರಿಯಲ್ಲಿ). ನೋಡಿ [ಕಂಟೇನರ್ ಅವಶ್ಯಕತೆಗಳು ಮತ್ತು ಅನುಮತಿಗಳು](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
ಹೊಂದಿಸಿ `IMAGE_URI` ಪಾಠದಲ್ಲಿ `.env` ರಿಜಿಸ್ಟ್ರಿ ಲಾಗಿನ್ ಸರ್ವರ್, ರೆಪೊಸಿಟರಿ ಮತ್ತು ವಿಶಿಷ್ಟ ಟ್ಯಾಗ್‌ಗೆ.
ಇಲ್ಲಿಂದ `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ಪ್ರತಿ ನೋಂದಾಯಿತ ಆವೃತ್ತಿಯನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಒದಗಿಸುತ್ತದೆ. ಐಚ್ಛಿಕ [ರಿಜಿಸ್ಟ್ರಿ Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ACR ಮತ್ತು ಸಂಪನ್ಮೂಲ ಗುಂಪನ್ನು ಮಾತ್ರ ರಚಿಸುತ್ತದೆ; ಅದು Foundry ಅನ್ನು ಸಂರಚಿಸುವುದಿಲ್ಲ ಅಥವಾ ರಿಜಿಸ್ಟ್ರಿ ಪಾತ್ರಗಳನ್ನು ನಿಯೋಜಿಸುವುದಿಲ್ಲ.

### 3. ChatKit ಬ್ಯಾಕೆಂಡ್ ಪ್ರಾರಂಭಿಸಿ

ರೆಪೊಸಿಟರಿಯ ರೂಟ್‌ನಲ್ಲಿರುವ **ಹೊಸ ಟರ್ಮಿನಲ್‌ನಲ್ಲಿ**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

ಸರ್ವರ್ ಇದನ್ನು ಲೋಡ್ ಮಾಡುತ್ತದೆ `../.env`. ಸ್ಥಳೀಯ ಸಿದ್ಧತೆಯನ್ನು ಪರಿಶೀಲಿಸಲು ಭೇಟಿ ನೀಡಿ `http://127.0.0.1:8001/health` Foundry ಅನ್ನು ಕರೆಯದೆ
ನೀವು ಸಂದೇಶ ಕಳುಹಿಸಿದಾಗ, ಅದು ನಿಮ್ಮ ಡೆವಲಪರ್ ಗುರುತನ್ನು ಮತ್ತು ಹೆಸರಿಸಲಾದ ಏಜೆಂಟ್‌ನ ಡೀಫಾಲ್ಟ್ ರಿಲೀಸ್ ಅನ್ನು ಬಳಸುತ್ತದೆ
ChatKit ತನ್ನದೇ ಆದ ಸ್ಥಳೀಯ SQLite ಸಂಭಾಷಣೆ ದಾಖಲೆಯನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ ಮತ್ತು ಪ್ರತಿ ತಿರುವಿನೊಂದಿಗೆ ಇತ್ತೀಚಿನ ಸಂದೇಶಗಳನ್ನು ಕಳುಹಿಸುತ್ತದೆ.
ಪ್ರತಿ ತಿರುವಿನೊಂದಿಗೆ.

### 4. ChatKit ಮುಂಭಾಗ ಪ್ರಾರಂಭಿಸಿ

ಇನ್ನೊಂದು **ರೆಪೊಸಿಟರಿಯ ರೂಟ್‌ನಲ್ಲಿರುವ ಹೊಸ ಟರ್ಮಿನಲ್‌ನಲ್ಲಿ**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

ತೆರೆಯಿರಿ `http://localhost:3000`. Vite ಇದನ್ನು ಪ್ರಾಕ್ಸಿ ಮಾಡುತ್ತದೆ `/chatkit` ಗೆ `127.0.0.1:8001`; ನೀವು
ಬ್ಯಾಕೆಂಡ್ ಪೋರ್ಟ್ ಬದಲಾಯಿಸಿದರೆ, Vite ಪ್ರಾರಂಭಿಸುವಾಗ ಹೊಂದಿಸಿ `BACKEND_URL` . ಎರಡೂ ಸರ್ವರ್‌ಗಳು **ಒಬ್ಬ ಬಳಕೆದಾರರ ಸ್ಥಳೀಯ ಡೆಮೊಗಳು**.
ಬ್ಯಾಕೆಂಡ್ ಸ್ವೀಕರಿಸುವುದು `/chatkit` ನಿಖರವಾದ ಬ್ರೌಸರ್ ಮೂಲದಿಂದ ಬರುವ ವಿನಂತಿಗಳನ್ನು ಮಾತ್ರ
`http://localhost:3000` ಇದರೊಂದಿಗೆ `application/json` ವಿಷಯ ಪ್ರಕಾರ. ಮೂಲ ಇಲ್ಲದ,
`null`ಅಥವಾ ಬೇರೆ Origin ಹೊಂದಿರುವ ವಿನಂತಿಗಳನ್ನು ತಿರಸ್ಕರಿಸಲಾಗುತ್ತದೆ; Origin ಇಲ್ಲದ ಕಮಾಂಡ್-ಲೈನ್ API ಕರೆಗಳೂ ಇದರಲ್ಲಿ ಸೇರಿವೆ.
ಈ ಬ್ರೌಸರ್ ವಿನಂತಿ ಪರಿಶೀಲನೆಗಳು ದೃಢೀಕರಣವಲ್ಲ.
ಪ್ರಾಕ್ಸಿ ಅಥವಾ ಬ್ಯಾಕೆಂಡ್ ಅನ್ನು ಇತರ ಬಳಕೆದಾರರಿಗೆ ಬಹಿರಂಗಪಡಿಸಬೇಡಿ. ಉತ್ಪಾದನಾ ಪರಿಸರಕ್ಕೆ ದೃಢೀಕರಣ, ಬಳಕೆದಾರ-ನಿರ್ದಿಷ್ಟ
ಸ್ಟೋರ್ ಸಂದರ್ಭ, ಒಂದೇ ಮೂಲದ `/chatkit` ರೂಟ್ ಮತ್ತು ಮುಂಭಾಗ ನಿರ್ಮಾಣದ ಸಮಯದಲ್ಲಿ ನೋಂದಾಯಿಸಲಾದ ಸಾರ್ವಜನಿಕ `VITE_CHATKIT_API_DOMAIN_KEY`
ಅಗತ್ಯವಿದೆ. ಬ್ರೌಸರ್‌ಗೆ OpenAI ChatKit CDN ಪ್ರವೇಶವೂ ಬೇಕು.

### 5. ಅಪ್ಲಿಕೇಶನ್ ಪರೀಕ್ಷಿಸಿ

ತೆರೆಯಿರಿ `http://localhost:3000` ನಿಮ್ಮ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಮತ್ತು ಈ ಪ್ರಶ್ನೆಗಳನ್ನು ಪ್ರಯತ್ನಿಸಿ:

**ಉದ್ಯೋಗಿ ಹುಡುಕಾಟ:**
- "ನಾನು ಇಲ್ಲಿ ಹೊಸಬ/ಹೊಸಬಳು! ಯಾರಾದರೂ Microsoftನಲ್ಲಿ ಕೆಲಸ ಮಾಡಿದ್ದಾರೆಯೇ?"
- "Azure Functionsನಲ್ಲಿ ಅನುಭವ ಹೊಂದಿರುವವರು ಯಾರು?"

**ಕಲಿಕಾ ಸಂಪನ್ಮೂಲಗಳು:**
- "Kubernetesಗಾಗಿ ಕಲಿಕಾ ಮಾರ್ಗವನ್ನು ರಚಿಸಿ"
- "ಕ್ಲೌಡ್ ಆರ್ಕಿಟೆಕ್ಚರ್‌ಗಾಗಿ ನಾನು ಯಾವ ಪ್ರಮಾಣೀಕರಣಗಳನ್ನು ಪಡೆಯಬೇಕು?"

**ಕೋಡಿಂಗ್ ಸಹಾಯ:**
- "CosmosDBಗೆ ಸಂಪರ್ಕಿಸುವ Python ಕೋಡ್ ಬರೆಯಲು ಸಹಾಯ ಮಾಡಿ"
- "Azure Function ರಚಿಸುವ ವಿಧಾನ ತೋರಿಸಿ"

**ಎರಡು ಉಪಕರಣಗಳನ್ನು ವ್ಯಾಪಿಸುವ ಪ್ರಶ್ನೆಗಳು:**
- "ನಾನು ಕ್ಲೌಡ್ ಎಂಜಿನಿಯರ್ ಆಗಿ ಕೆಲಸ ಪ್ರಾರಂಭಿಸುತ್ತಿದ್ದೇನೆ. ನಾನು ಯಾರೊಂದಿಗೆ ಸಂಪರ್ಕಿಸಬೇಕು ಮತ್ತು ಏನು ಕಲಿಯಬೇಕು?"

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

Hosted agent ಒಂದು **ಏಕೈಕ ಏಜೆಂಟ್** (`DevOnboardingAgent`, ಇದನ್ನು ಇಲ್ಲಿ ವ್ಯಾಖ್ಯಾನಿಸಲಾಗಿದೆ `hosted-agent/main.py`) ಮತ್ತು ಇದು ಮೂರು ಆನ್‌ಬೋರ್ಡಿಂಗ್ ಕ್ಷೇತ್ರಗಳನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ. ಪ್ರತ್ಯೇಕ ಉಪ-ಏಜೆಂಟ್‌ಗಳನ್ನು ಸಂಯೋಜಿಸುವ ಬದಲು, ಇದು ಪ್ರತಿಯೊಂದು ಸಾಮರ್ಥ್ಯವನ್ನೂ ಒಂದು ಉಪಕರಣವಾಗಿ ಒದಗಿಸುತ್ತದೆ (ಅಥವಾ ಮಾದರಿಯನ್ನೇ ನೇರವಾಗಿ ಬಳಸುತ್ತದೆ):

| ಸಾಮರ್ಥ್ಯ | ನಿರ್ವಹಿಸುವ ವಿಧಾನ | ಉಪಕರಣ |
|-----------|------------------|------|
| **ಉದ್ಯೋಗಿ ಹುಡುಕಾಟ ಮತ್ತು ಸಂಪರ್ಕಗಳು** | ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ ವೆಕ್ಟರ್ ಸ್ಟೋರ್‌ನಲ್ಲಿನ Foundry hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **ಕಲಿಕೆ ಮತ್ತು ತರಬೇತಿ** | Microsoft Learn MCP ಸರ್ವರ್ (hosted MCP ಉಪಕರಣ) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **ಕೋಡಿಂಗ್ ಸಹಾಯ** | ಇದನ್ನು ನಿರ್ವಹಿಸುವುದು `gpt-5.1` ಮಾದರಿಯೇ ನೇರವಾಗಿ — ಬಾಹ್ಯ ಉಪಕರಣವಿಲ್ಲ | — |

ಏಜೆಂಟ್ ಅನ್ನು ಇದರಿಂದ ರಚಿಸಲಾಗಿದೆ `Agent(client=client, ...)` ಮತ್ತು ಇದರಿಂದ 8088 ಪೋರ್ಟ್‌ನಲ್ಲಿ ಸೇವೆ ಒದಗಿಸಲಾಗುತ್ತದೆ
`ResponsesHostServer(agent).run()`. ಹೋಸ್ಟ್ ಅಡಾಪ್ಟರ್ Responses ಇತಿಹಾಸವನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ; ಆಂತರಿಕ ಮಾದರಿ
ಕ್ಲೈಂಟ್ ಪ್ರತ್ಯೇಕ ಸಂಭಾಷಣೆ ದಾಖಲೆಯನ್ನು ಮತ್ತೊಮ್ಮೆ ಸಂಗ್ರಹಿಸುವುದಿಲ್ಲ.

> **ವಿನ್ಯಾಸ ಟಿಪ್ಪಣಿ.** ಈ ಪಾಠದ ಹಿಂದಿನ ಕರಡುಗಳಲ್ಲಿ `HandoffBuilder` ಬಹು-ಏಜೆಂಟ್ ವರ್ಕ್‌ಫ್ಲೋ (ಟ್ರಿಯಾಜ್ → ತಜ್ಞರು)ಬಳಸಲಾಗಿತ್ತು. ಪ್ರಕಟಿತ ಏಜೆಂಟ್ ಒಂದೇ ಉಪಕರಣ-ಬಳಸುವ ಏಜೆಂಟ್ ಆಗಿದೆ; ಆನ್‌ಬೋರ್ಡಿಂಗ್ ಮಾದರಿಯ ಪ್ರಶ್ನೋತ್ತರಕ್ಕಾಗಿ ಇದನ್ನು ನಿಯೋಜಿಸುವುದು ಮತ್ತು ಅರ್ಥಮಾಡಿಕೊಳ್ಳುವುದು ಸುಲಭ. ಬಹು-ಏಜೆಂಟ್ ಆರ್ಕೆಸ್ಟ್ರೇಶನ್ ಮತ್ತು ಹಸ್ತಾಂತರಗಳ ಉದಾಹರಣೆಗಾಗಿ ಪಾಠ 2 ಮತ್ತು ಪಾಠ 3 ನೋಡಿ.

## Hosted Agent ನ ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆ (CI ಗೇಟ್)

Hosted agent ಅನ್ನು "ಯಶಸ್ವಿಯಾಗಿ" ನಿಯೋಜಿಸಲಾಗಿದೆ ಎಂದರೆ ನಿಯಂತ್ರಣ ಪ್ಲೇನ್ ಅದರ
ವ್ಯಾಖ್ಯಾನವನ್ನು ಸ್ವೀಕರಿಸಿದೆ ಎಂಬುದಷ್ಟೇ; ಅದು **ಏಜೆಂಟ್ ನಿಜವಾಗಿಯೂ ಉತ್ತರಿಸುತ್ತದೆ ಎಂಬುದನ್ನು** ಸಾಬೀತುಪಡಿಸುವುದಿಲ್ಲ. ಕಾಣೆಯಾದ ಅವಲಂಬನೆ,
ತಪ್ಪಾದ ಮಾದರಿ ಮಾರ್ಗನಿರ್ದೇಶನ ಅಥವಾ ಅವಧಿ ಮೀರಿದ ಸಂಪರ್ಕದಿಂದ ಏಜೆಂಟ್ ಕಾರ್ಯನಿರ್ವಹಿಸದೆ ಇದ್ದರೂ ಸ್ಥಿತಿ ಹಸಿರಾಗಿ ಕಾಣಬಹುದು.

ಈ ಪಾಠದಲ್ಲಿ ಹಗುರವಾದ **ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆ** ಒದಗಿಸಲಾಗಿದೆ; ಇದು ನಿಯೋಜನೆಯ ನಂತರ ತ್ವರಿತ ಮತ್ತು ಕಡಿಮೆ ವೆಚ್ಚದ
ಗೇಟ್ ಆಗಿ ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತದೆ. ಇದು [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action ಬಳಸಿ, ಏಜೆಂಟ್‌ನ Foundry **Responses** ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ ಪ್ರಾಂಪ್ಟ್‌ಗಳನ್ನು POST ಮಾಡಿ
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
ಹಿಂತಿರುಗಿದ ಪಠ್ಯವನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ. ಇದು ಮುರಿದ ನಿಯೋಜನೆಗಳು, ದೃಢೀಕರಣ ಹಿಂಜರಿಕೆಗಳು,
ಸಿಸ್ಟಂ-ಪ್ರಾಂಪ್ಟ್ ಬದಲಾವಣೆಗಳು ಮತ್ತು ಥ್ರೆಡಿಂಗ್ ದೋಷಗಳನ್ನು ಕೆಲವೇ ಕ್ಷಣಗಳಲ್ಲಿ ಪತ್ತೆಮಾಡುತ್ತದೆ.

> ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆಗಳು **ಇಲ್ಲ** ಇದರಲ್ಲಿರುವ ಸಂಪೂರ್ಣ ಮೌಲ್ಯಮಾಪನಗಳಿಗೆ ಪರ್ಯಾಯವಾಗುವುದಿಲ್ಲ
> [ಪಾಠ 3](../lesson-3-agent-evals/README.md) — ಅವು ಪೂರಕವಾಗಿವೆ. ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆಗಳು ಈ ಪ್ರಶ್ನೆಗಳಿಗೆ
> ಉತ್ತರಿಸುತ್ತವೆ: *"ಏಜೆಂಟ್ ಅನ್ನು ತಲುಪಬಹುದೇ, ಅದು ಪ್ರತಿಕ್ರಿಯಿಸುತ್ತಿದೆಯೇ ಮತ್ತು ಮೂಲಭೂತ ಪ್ರಾಂಪ್ಟ್ ನಿರೀಕ್ಷೆಗಳನ್ನು ಪಾಲಿಸುತ್ತಿದೆಯೇ?"*;
> ಮೌಲ್ಯಮಾಪನಗಳು ಉತ್ತರಿಸುವುದು: *"ಪ್ರತಿಕ್ರಿಯೆ ಎಷ್ಟು ಉತ್ತಮವಾಗಿದೆ?"*. ಪ್ರತಿ ನಿಯೋಜನೆಯಲ್ಲೂ ಈ ಕಡಿಮೆ ವೆಚ್ಚದ ಗೇಟ್ ಅನ್ನು ಚಲಾಯಿಸಿ.

### ಪರೀಕ್ಷೆಯಲ್ಲಿ ಏನು ಒಳಗೊಂಡಿದೆ

ಕ್ಯಾಟಲಾಗ್ ಇಲ್ಲಿದೆ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
ಮತ್ತು ಏಜೆಂಟ್‌ನ ಮೂರು ಕ್ಷೇತ್ರಗಳ ಜೊತೆಗೆ ಪ್ರಾಂಪ್ಟ್ ಅನುಸರಣೆ ಹಾಗೂ ಬಹು-ತಿರುವಿನ ಥ್ರೆಡಿಂಗ್ ಅನ್ನು ಪರೀಕ್ಷಿಸುತ್ತದೆ:

| ಪರೀಕ್ಷೆ | ಪರಿಶೀಲಿಸುವ ಅಂಶ |
|------|------------------|
| `reachability` | ಏಜೆಂಟ್ ಖಾಲಿಯಲ್ಲದ, ವಿಷಯಕ್ಕೆ ಸಂಬಂಧಿಸಿದ ಪಠ್ಯದೊಂದಿಗೆ ಪ್ರತಿಕ್ರಿಯಿಸುತ್ತದೆ |
| `employee-search` | File Search ಕ್ಷೇತ್ರವು ಆರೋಗ್ಯಕರ `200` (ಪ್ರತಿಕ್ರಿಯೆ ನೀಡುತ್ತದೆ; ಅದು ಡೇಟಾವನ್ನು ಅವಲಂಬಿಸಿರುತ್ತದೆ) |
| `learning-path` | ಕಲಿಕಾ ಕ್ಷೇತ್ರವು ವಿಷಯವನ್ನು ಪುನರುಚ್ಚರಿಸಿ, ಕಲಿಕಾ ಮಾರ್ಗದ ಮಾದರಿಯ ಉತ್ತರವನ್ನು ನೀಡುತ್ತದೆ |
| `coding-assistance` | ಕೋಡಿಂಗ್ ಕ್ಷೇತ್ರವು ಕೋಡ್‌ನಂತಿರುವ Python ಉತ್ತರವನ್ನು ನೀಡುತ್ತದೆ |
| `prompt-adherence-offtopic` | ಪ್ರತಿಕ್ರಿಯೆಯಲ್ಲಿ ನಿರ್ದಿಷ್ಟ ಕೇಕ್ ರೆಸಿಪಿ ಪದಗಳು ಇರುವುದಿಲ್ಲ; ಇದು ಗುಣಮಟ್ಟದ ಮೌಲ್ಯಮಾಪನವಲ್ಲ, ಕೇವಲ ಪರ್ಯಾಯ ಪರಿಶೀಲನೆ |
| `threading-turn-1/2` | ಸಂಭಾಷಣೆಯ ಸ್ಥಿತಿಯನ್ನು ತಿರುವುಗಳ ನಡುವೆ ಉಳಿಸಿಕೊಳ್ಳಲಾಗುತ್ತದೆ; ಇದಕ್ಕಾಗಿ ಬಳಸುವುದು `previous_response_id` |

### CIನಲ್ಲಿ ಚಲಾಯಿಸಿ

ಈ [Foundry ಕೋರ್ಸ್ ಪರಿಶೀಲನಾ ವರ್ಕ್‌ಫ್ಲೋ](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure ಖಾತೆಯಿಲ್ಲದೆಯೇ Python ವರ್ತನೆ, ಮುಂಭಾಗದ ಬಿಲ್ಡ್‌ಗಳು, ನಿಯೋಜನೆ ಪ್ಯಾಕೇಜಿಂಗ್ ಮತ್ತು ದಸ್ತಾವೇಜನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ
. ನೋಡಿ [ಮಾದರಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ](../README.md#validate-the-samples) ಸ್ಥಳೀಯ ಆಜ್ಞೆಗಳಿಗಾಗಿ.
Azureಗೆ ಸಂಪರ್ಕಿಸುವ ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆ ಪ್ರತ್ಯೇಕವಾಗಿದೆ: Actionsನಲ್ಲಿ, ಆಯ್ಕೆಮಾಡಿ **Foundry ಕೋರ್ಸ್ ಪರಿಶೀಲನೆ → ವರ್ಕ್‌ಫ್ಲೋ ಚಲಾಯಿಸಿ
ವರ್ಕ್‌ಫ್ಲೋ** ಇದರಲ್ಲಿ `main`, ಆಯ್ಕೆಮಾಡಿ `hosted` ಮತ್ತು ಈಗಿರುವ ಏಜೆಂಟ್‌ಗೆ ಅದನ್ನು ಸೂಚಿಸಿ. ಇದರಿಂದ ಶುಲ್ಕ ವಿಧಿಸಬಹುದಾದ ಪ್ರಾಂಪ್ಟ್‌ಗಳನ್ನು ಕಳುಹಿಸಲಾಗುತ್ತದೆ;
ಇದು ಸಂಪನ್ಮೂಲಗಳನ್ನು ನಿಯೋಜಿಸುವುದಿಲ್ಲ.

ಈ ರೆಪೊಸಿಟರಿಯ **ವೇರಿಯೇಬಲ್‌ಗಳು** ಮತ್ತು **ಸೀಕ್ರೆಟ್‌ಗಳನ್ನು** ಸ್ಮೋಕ್ ಕೆಲಸಕ್ಕಾಗಿ ಸಂರಚಿಸಿ:

| ಪ್ರಕಾರ | ಹೆಸರು | ಮೌಲ್ಯ |
|------|------|-------|
| ವೇರಿಯೇಬಲ್ | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| ವೇರಿಯೇಬಲ್ | `HOSTED_AGENT_NAME` | ನಿಯೋಜಿತ ಏಜೆಂಟ್‌ನ ಹೆಸರು (ಉದಾ. `dev-onboarding` — ನಿಮ್ಮ ನಿಯೋಜನೆಗೆ ಹೊಂದಿಕೆಯಾಗಿರಬೇಕು) |
| ಸೀಕ್ರೆಟ್ | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | ಇದಕ್ಕಾಗಿ OIDC ಫೆಡರೇಟೆಡ್ ಗುರುತು `azure/login` |

ರನ್ನರ್ ಗುರುತಿಗೆ **Foundry User** ಪಾತ್ರವು **Foundry ಪ್ರಾಜೆಕ್ಟ್ ವ್ಯಾಪ್ತಿಯಲ್ಲಿ** ಈ
ಮಾದರಿಯ Responses ಮತ್ತು ಸಂಭಾಷಣೆ ಕಾರ್ಯಾಚರಣೆಗಳಿಗಾಗಿ ಅಗತ್ಯವಿದೆ. ಈ ಪಾತ್ರವನ್ನು ಹಿಂದೆ **Azure AI User**;
ಎಂದು ಕರೆಯಲಾಗುತ್ತಿತ್ತು; ಅದರ ಪಾತ್ರ ID ಬದಲಾಗಿಲ್ಲ. ಹೆಸರು ಬದಲಾವಣೆಯ ಅವಧಿಯಲ್ಲಿ ಪಾತ್ರ ID ಬಳಸಿ:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ಸ್ಥಳೀಯವಾಗಿ ಚಲಾಯಿಸಿ

ಪುಶ್ ಮಾಡುವ ಮೊದಲು ಇದೇ ಕ್ಯಾಟಲಾಗ್ ಅನ್ನು ಚಲಾಯಿಸಬಹುದು. ಇದಕ್ಕೆ ವ್ಯಾಪ್ತಿಗೊಳಿಸಿದ ಡೇಟಾ-ಪ್ಲೇನ್ ಟೋಕನ್ ಪಡೆಯಿರಿ
`https://ai.azure.com/` ಮತ್ತು ರನ್ನರ್ ಅನ್ನು ನಿಮ್ಮ ನಿಯೋಜನೆಯತ್ತ ಸೂಚಿಸಿ:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

ನಿರ್ಗಮನ ಕೋಡ್‌ಗಳು: `0` ಎಲ್ಲವೂ ಯಶಸ್ವಿಯಾಗಿದೆ, `1` ಒಂದು ಅಸರ್ಷನ್ ವಿಫಲವಾಗಿದೆ, `2` ರನ್ನರ್ ದೋಷ (ತಪ್ಪಾದ ಕ್ಯಾಟಲಾಗ್ / ಟೋಕನ್).

## ಏನು ಪರಿಶೀಲಿಸಲಾಗಿದೆ

2026ರ ಡಿಸೆಂಬರ್ 10ರಂದು, ತಾತ್ಕಾಲಿಕ Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ `gpt-5.1` ನಿಯೋಜನೆಯೊಂದಿಗೆ ಪರಿಶೀಲಿಸಲಾಗಿದೆ.

| ಹಂತ | ಫಲಿತಾಂಶ |
|------|--------|
| `setup_vector_store.py` ಇಂಡೆಕ್ಸಿಂಗ್‌ಗಾಗಿ ಕಾಯುತ್ತದೆ; ನಂತರ ಏಜೆಂಟ್ ಉದ್ಯೋಗಿಗಳ ಡೈರೆಕ್ಟರಿ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸುತ್ತದೆ | ನೇರವಾಗಿ ಚಲಾಯಿಸಿ |
| Hosted agent ಸ್ಥಳೀಯವಾಗಿ ಚಲಾಯಿಸುವುದು: ಆಧಾರಿತ ಡೈರೆಕ್ಟರಿ ಉತ್ತರ ಮತ್ತು ಕೋಡಿಂಗ್ ಉತ್ತರ | ನೇರವಾಗಿ ಚಲಾಯಿಸಿ |
| ಆಯ್ಕೆ A ಮೂಲ ಕೋಡ್ ನಿಯೋಜನೆ, `show`, `doctor`ಒಂದೇ ಸೆಷನ್‌ನಲ್ಲಿ ಎರಡು ಆಹ್ವಾನಗಳು; ಮೊದಲ ತಿರುವನ್ನು ನೆನಪಿಸಿಕೊಳ್ಳುತ್ತವೆ | ಇದರ ಹಿಂದಿನ ಬಿಲ್ಡ್‌ನೊಂದಿಗೆ ನೇರವಾಗಿ ಚಲಾಯಿಸಿ `azure.ai.agents` ವಿಸ್ತರಣೆ (beta.22) ಮತ್ತು ಮತ್ತೆ `azd` 1.40.2 ಮತ್ತು `azure.ai.agents` 1.3.1 |
| ಇದರಲ್ಲಿನ ಸ್ಮೋಕ್ ಪ್ರಕರಣಗಳು `hosted-agent/tests/smoke-tests.json` ನಿಯೋಜಿತ ಏಜೆಂಟ್ ವಿರುದ್ಧ | ಮೊದಲ ಪರೀಕ್ಷೆಯಲ್ಲಿ 7ರಲ್ಲಿ 6 ಉತ್ತೀರ್ಣವಾಯಿತು, ಏಕೆಂದರೆ ಏಜೆಂಟ್ ವಿಷಯಕ್ಕೆ ಸಂಬಂಧಿಸದ ವಿನಂತಿಗೆ ಉತ್ತರಿಸಿತು. ಇದರಲ್ಲಿನ ವ್ಯಾಪ್ತಿ ಸೂಚನೆಗಳನ್ನು `main.py` ಬಿಗಿಗೊಳಿಸಿದ ನಂತರ, ಎರಡೂ ಟೂಲ್‌ಚೇನ್‌ಗಳಲ್ಲಿ ಮರುಪರೀಕ್ಷೆ 7ರಲ್ಲಿ 7 ಉತ್ತೀರ್ಣವಾಯಿತು |
| ನಿಯೋಜಿತ ಏಜೆಂಟ್ ವಿರುದ್ಧ ChatKit ಬ್ಯಾಕೆಂಡ್: ಸ್ಟ್ರೀಮ್ ಮಾಡಿದ ಪ್ರತ್ಯುತ್ತರ, ಮರುಪ್ರಾರಂಭದ ನಂತರವೂ ಸಂಭಾಷಣೆಯನ್ನು ಪುನಃ ಪ್ಲೇ ಮಾಡುವುದು | ಹಿಂದಿನ ಎಕ್ಸ್‌ಟೆನ್ಶನ್ ಬಿಲ್ಡ್‌ನೊಂದಿಗೆ ಮಾತ್ರ ಲೈವ್ ರನ್ ಮಾಡಿ. ಫ್ರಂಟ್‌ಎಂಡ್ ಅನ್ನು ಬಿಲ್ಡ್ ಮಾಡಲಾಗಿದೆ, ಆದರೆ ಬ್ರೌಸರ್ ಮೂಲಕ ಪರೀಕ್ಷಿಸಲಾಗಿಲ್ಲ |
| `azd ai agent delete --force` | ಲೈವ್ ರನ್; ಏಜೆಂಟ್ ಮತ್ತು ಅದರ ಆವೃತ್ತಿಗಳನ್ನು ತೆಗೆದುಹಾಕಲಾಗಿದೆ |
| ಆಫ್‌ಲೈನ್ ಪರೀಕ್ಷೆಗಳು (`hosted-agent` 2, `chatkit-server` 4), ಕಂಟೇನರ್ ಬಿಲ್ಡ್ ಮತ್ತು `/readiness` ಪ್ರೋಬ್ | ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಕಂಟೇನರ್ ಬಿಲ್ಡ್ ಸ್ಥಳೀಯವಾಗಿ ಯಶಸ್ವಿಯಾಗುತ್ತವೆ; `/readiness` HTTP 200 ಅನ್ನು ಹಿಂತಿರುಗಿಸುತ್ತದೆ ಮತ್ತು Docker ಆರೋಗ್ಯ ಪರಿಶೀಲನೆ ಯಶಸ್ವಿಯಾಗುತ್ತದೆ. ಇವುಗಳನ್ನು ಪುಲ್-ರಿಕ್ವೆಸ್ಟ್ CI ಪರಿಶೀಲನೆಗಳಾಗಿ ಕಾನ್ಫಿಗರ್ ಮಾಡಲಾಗಿದೆ; ಮರುಬರೆದ ವರ್ಕ್‌ಫ್ಲೋ ಇನ್ನೂ GitHub ನಲ್ಲಿ ರನ್ ಆಗಿಲ್ಲ |

**ರನ್ ಮಾಡಿಲ್ಲ:** ಆಯ್ಕೆ B (`deploy.py` ನಿಮ್ಮ ಸ್ವಂತ ರಿಜಿಸ್ಟ್ರಿಗೆ ಪುಷ್ ಮಾಡಿ, ಇಮೇಜ್ ಅನ್ನು ನೋಂದಾಯಿಸುವುದು),
ಹಸ್ತಚಾಲಿತ GitHub Actions ಸ್ಮೋಕ್ ಕೆಲಸ ಮತ್ತು GitHub-ಹೋಸ್ಟ್ ಮಾಡಿದ CI ಕಂಟೇನರ್ ಬಿಲ್ಡ್.

## ಸಮಸ್ಯೆ ಪರಿಹಾರ

### ಏಜೆಂಟ್ ಪ್ರತಿಕ್ರಿಯಿಸುತ್ತಿಲ್ಲ
- ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ಅನ್ನು Microsoft Foundry ನಲ್ಲಿ ನಿಯೋಜಿಸಿ ಚಾಲನೆಯಲ್ಲಿರುವುದನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ
- ಪರಿಶೀಲಿಸಿ: `HOSTED_AGENT_NAME` ನಿಮ್ಮ ನಿಯೋಜನೆಗೆ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ ಮತ್ತು ಒಂದು ಬಿಡುಗಡೆ ಆವೃತ್ತಿ **ಸಕ್ರಿಯವಾಗಿದೆ**

### ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ದೋಷಗಳು
- ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ: `VECTOR_STORE_ID` ಸರಿಯಾಗಿ ಹೊಂದಿಸಲಾಗಿದೆ
- ವೆಕ್ಟರ್ ಸ್ಟೋರ್‌ನಲ್ಲಿ ಉದ್ಯೋಗಿಗಳ ಡೇಟಾ ಇದೆ ಎಂಬುದನ್ನು ಪರಿಶೀಲಿಸಿ

### ದೃಢೀಕರಣ ದೋಷಗಳು
- ಚಲಾಯಿಸಿ: `az login` ರುಜುವಾತುಗಳನ್ನು ನವೀಕರಿಸಲು
- Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ನಿಮಗೆ ಪ್ರವೇಶವಿದೆ ಎಂಬುದನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ

## ಸಂಪನ್ಮೂಲಗಳು

- [Microsoft Foundry ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit ಸ್ವಯಂ-ಹೋಸ್ಟ್ ಮಾಡಿದ ಉದಾಹರಣೆಗಳು](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions ಮೂಲಕ Microsoft Foundry ಏಜೆಂಟ್‌ಗಳನ್ನು ಸ್ಮೋಕ್ ಟೆಸ್ಟ್ ಮಾಡಿ (ಬ್ಲಾಗ್)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service ಅವಲೋಕನ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service‌ನಲ್ಲಿನ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳೊಂದಿಗೆ Microsoft Copilot harness ಬಳಸಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ಪ್ರಕಟಣೆ ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳ ಸ್ಥೈರ್ಯ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ನಲ್ಲಿ Microsoft Copilot harness ನಿಂದ ಚಾಲಿತವಾದ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ಗಾಗಿ ಘೋಷಣಾತ್ಮಕ ಮತ್ತು ಕಸ್ಟಮ್ ಎಂಜಿನ್ ಏಜೆಂಟ್‌ಗಳನ್ನು ಹೋಲಿಸಿ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ಜೊತೆಗೆ Microsoft Agent Framework ಏಕೀಕರಣ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ನಲ್ಲಿ ಪಾತ್ರ-ಆಧಾರಿತ ಪ್ರವೇಶ ನಿಯಂತ್ರಣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## ಮುಂದಿನ ಹಂತಗಳು

ಒಂದು **ಮೀಸಲಾದ ಪರೀಕ್ಷಾ ಏಜೆಂಟ್‌ಗಾಗಿ**, ಚಲಾಯಿಸಿ `azd ai agent show --output json` ಆರಂಭೀಕರಿಸಿದ ಪ್ರತಿಯಲ್ಲಿ
ಚಲಾಯಿಸುವ ಮೊದಲು ಹೆಸರನ್ನು ದೃಢೀಕರಿಸಿ `azd ai agent delete --force`. ಇದು ಅಳಿಸುತ್ತದೆ **ಎಲ್ಲಾ ಆವೃತ್ತಿಗಳನ್ನು**
ಮತ್ತು ಏಜೆಂಟ್‌ನ ಸೆಷನ್‌ಗಳನ್ನು ಕೊನೆಗೊಳಿಸುತ್ತದೆ. ಯಾವುದೇ ಪರೀಕ್ಷಾ ಸಂಭಾಷಣೆಗಳು, ಉದ್ಯೋಗಿ ಡೈರೆಕ್ಟರಿಯ
ವೆಕ್ಟರ್ ಸ್ಟೋರ್ **ಮತ್ತು ಪ್ರತ್ಯೇಕವಾಗಿ ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಅದರ ಮೂಲ ಫೈಲ್ ಅನ್ನು ತೆಗೆದುಹಾಕಿ** ಈ ಅಭ್ಯಾಸಕ್ಕಾಗಿ ಅವುಗಳನ್ನು ನೀವು ರಚಿಸಿದ್ದರೆ ಮಾತ್ರ.
ನೀವು ರಚಿಸಿದ ಯಾವುದೇ ಇಮೇಜ್‌ಗಳನ್ನು ತೆಗೆದುಹಾಕಿ. ಮೀಸಲಾದ ಲ್ಯಾಬ್
ಸಂಪನ್ಮೂಲ ಗುಂಪಿನಲ್ಲಿ ಹಂಚಿಕೆಯ ಪ್ರಾಜೆಕ್ಟ್‌ಗಳು, ಮಾದರಿಗಳು ಅಥವಾ ಡೇಟಾ ಇಲ್ಲವೆಂದು ದೃಢೀಕರಿಸಿದ ನಂತರ ಮಾತ್ರ ಅದನ್ನು ಅಳಿಸಿ. ನಿಲ್ಲಿಸಿ
ಸ್ಥಳೀಯ ಸರ್ವರ್‌ಗಳನ್ನು ಮತ್ತು ಅಳಿಸಿ `chatkit-server/chatkit_onboarding.db` ಅದರ ಪ್ರತಿಲಿಪಿ ನಿಮಗೆ ಇನ್ನು ಅಗತ್ಯವಿಲ್ಲದಿದ್ದರೆ.

ನಿಮ್ಮ ಏಜೆಂಟ್ Microsoft ನಿರ್ವಹಿಸುವ ಮೂಲಸೌಕರ್ಯದಲ್ಲಿ ರನ್ ಆಗುತ್ತದೆ. ಅದನ್ನು ಎಂಟರ್‌ಪ್ರೈಸ್ ಉತ್ಪಾದನಾ ಪರಿಸರಕ್ಕೆ ಕೊಂಡೊಯ್ಯಲು —
ಅದರ ಡೇಟಾ ಎಲ್ಲಿ ಇರುತ್ತದೆ ಎಂಬುದನ್ನು ನಿಯಂತ್ರಿಸುವುದು (ಡೇಟಾ ಸಾರ್ವಭೌಮತ್ವ, ಖಾಸಗಿ ನೆಟ್‌ವರ್ಕಿಂಗ್, ನಿಮ್ಮದೇ Azure ಅನ್ನು ಬಳಸುವುದು
Cosmos DB / Storage / AI Search) ಮತ್ತು ಅದರ ಪರಿಕರಗಳನ್ನು ನಿಯಂತ್ರಿಸುವುದು — ಮುಂದುವರಿಯಿರಿ
**[ಪಾಠ 5: ಉತ್ಪಾದನಾ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು](../lesson-5-hosted-agents-production/README.md)**, ಇದು
ಇವುಗಳ ನಡುವಿನ ನಿರ್ಣಾಯಕ ವ್ಯತ್ಯಾಸವನ್ನು ವಿವರಿಸುತ್ತದೆ **ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು** ಮತ್ತು **ಸಾಮರ್ಥ್ಯ ಹೋಸ್ಟ್‌ಗಳು.**.

ಏಜೆಂಟ್ ಅನ್ನು ನಿಯೋಜಿಸಿದ ನಂತರ, ನೀವು ಇದನ್ನೂ ಮಾಡಬಹುದು [ರೂಟೀನ್‌ಗಳೊಂದಿಗೆ ನಿಗದಿತ ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ಅದನ್ನು ರನ್ ಮಾಡಿ](../lesson-10-routines/README.md)
(ಪೂರ್ವವೀಕ್ಷಣೆ) ಮತ್ತು [ಉತ್ಪಾದನೆಯಲ್ಲಿ ಅದನ್ನು ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡಿ](../lesson-12-production-monitoring/README.md).
ಸ್ಮೋಕ್ ಟೆಸ್ಟ್‌ಗಳು ಮತ್ತು ಮೌಲ್ಯಮಾಪನಗಳ ಮೂಲಕ ಬದಲಾವಣೆಗಳನ್ನು ತಡೆದು, ನಂತರ ಪರೀಕ್ಷಿತ ಆವೃತ್ತಿಯನ್ನು ಬಿಡುಗಡೆ ಮಾಡಲು, ನೋಡಿ
[ಪಾಠ 13: CI/ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->