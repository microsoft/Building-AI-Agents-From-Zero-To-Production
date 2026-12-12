# ಪಾಠ 2: ಏಜೆಂಟ್ ಅಭಿವೃದ್ಧಿ

ಪಾಠ 1ರಲ್ಲಿ ನೀವು ಆನ್‌ಬೋರ್ಡಿಂಗ್ ಪ್ರಶ್ನೆಗಳನ್ನು ಪರಿಕರಗಳಿಗೆ ಹೊಂದಿಸಿದ್ದೀರಿ. ಇಲ್ಲಿ ನಿಮ್ಮ ಮೊದಲ ಸ್ಥಳೀಯ ಏಜೆಂಟ್ ಅನ್ನು ಕಾನ್ಫಿಗರ್ ಮಾಡುತ್ತೀರಿ, ಉದ್ಯೋಗಿ ಡೈರೆಕ್ಟರಿಯ ವಿರುದ್ಧ ಉತ್ತರವನ್ನು ಪರಿಶೀಲಿಸುತ್ತೀರಿ ಮತ್ತು ಸಂಯೋಜಕವು ವಿನಂತಿಯನ್ನು ವಿಶೇಷಜ್ಞರಿಗೆ ಹೇಗೆ ಹಸ್ತಾಂತರಿಸುತ್ತದೆ ಎಂಬುದನ್ನು ನೋಡುತ್ತೀರಿ.

## ಪರಿಕರಗಳು ಮತ್ತು ಸೆಟಪ್ ಸೂಚನೆಗಳು

### Microsoft Foundry

ಮಾದರಿ ಉದಾಹರಣೆಗಳು ನಿಮ್ಮ Python ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿ ರನ್ ಆಗುತ್ತವೆ ಮತ್ತು [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ಮಾದರಿ ನಿರ್ಣಯ ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಪರಿಕರಗಳಿಗಾಗಿ ಬಳಸುತ್ತವೆ. ಅವುಗಳ DevUI ತೆರೆಯುವುದರಿಂದ ಏಜೆಂಟ್ ನಿಯೋಜನೆಯಾಗುವುದಿಲ್ಲ. ಸಂದೇಶಗಳನ್ನು ಕಳುಹಿಸುವುದು ಮತ್ತು ಫೈಲ್‌ಗಳನ್ನು ಸಂಗ್ರಹಿಸುವುದರಿಂದ ಶುಲ್ಕಗಳು ವಿಧಿಸಬಹುದು.

### OpenAI ಮಾದರಿಗಳು

ಈ ಕೋರ್ಸ್‌ನಲ್ಲಿನ ಏಜೆಂಟ್ ಕೋಡ್ ಮಾದರಿಗಳನ್ನು OpenAI ಮಾದರಿಗಳನ್ನು ಬಳಸುವಂತೆ ಸೆಟಪ್ ಮಾಡಲಾಗಿದೆ; ಅವುಗಳನ್ನು ಇದರ ಮೂಲಕ ಬಳಸುತ್ತವೆ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

ಅನುಸರಿಸಿ [Microsoft Foundry ಸಂಪನ್ಮೂಲಗಳನ್ನು ಸೆಟಪ್ ಮಾಡಿ](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ನಿಯೋಜಿಸಲು `gpt-5.1` ಚಾಟ್‌ಗಾಗಿ. ಕೋಡಿಂಗ್ ವಿನಂತಿಗಳಿಗಾಗಿ, ಇದನ್ನೂ ನಿಯೋಜಿಸಿ `gpt-5-codex` ಇದರಲ್ಲಿ **ನಿಯೋಜನೆಯ ಹೆಸರುಗಳನ್ನು**, ದಾಖಲಿಸಿ; ಅವು ಮಾದರಿಗಳ ಹೆಸರುಗಳೇ ಆಗಿರಬೇಕೆಂದಿಲ್ಲ.

### Microsoft Agent Framework

ಮೊದಲು ಉಲ್ಲೇಖಿಸಿದಂತೆ, ನಾವು [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ಅನ್ನು ನಮ್ಮ AI ಏಜೆಂಟ್‌ಗಳನ್ನು ರಚಿಸಲು ಮತ್ತು ಸಂಯೋಜಿಸಲು ಬಳಸುತ್ತೇವೆ.

ರೆಪೊಸಿಟರಿಯ ಮೂಲ ಡೈರೆಕ್ಟರಿಯಿಂದ, ಇದರೊಂದಿಗೆ ವರ್ಚುವಲ್ ಪರಿಸರವನ್ನು ರಚಿಸಿ **Python 3.12 ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿ** ಮತ್ತು ಅದನ್ನು ಸಕ್ರಿಯಗೊಳಿಸಿ. ನಂತರ ಪಿನ್ ಮಾಡಲಾದ ಕೋರ್ಸ್ ಪ್ಯಾಕೇಜ್‌ಗಳನ್ನು ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಿ:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure ಜೊತೆಗೆ ದೃಢೀಕರಿಸಿ

ಏಜೆಂಟ್‌ಗಳು ನಿಮ್ಮ Azure CLI ರುಜುವಾತುಗಳನ್ನು ಬಳಸಿಕೊಂಡು Microsoft Foundry ಜೊತೆಗೆ ದೃಢೀಕರಿಸುತ್ತವೆ
(`AzureCliCredential`)ಆದ್ದರಿಂದ ಯಾವುದೇ ಮಾದರಿಯನ್ನು ರನ್ ಮಾಡುವ ಮೊದಲು ನೀವು ಸೈನ್ ಇನ್ ಮಾಡಬೇಕು:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

ನಿಮ್ಮ ಖಾತೆಗೆ Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ **Foundry User** ಪಾತ್ರವಿದೆ ಎಂದು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ; ಇದರಿಂದ ಅದು ಏಜೆಂಟ್‌ಗಳನ್ನು ನಿರ್ಮಿಸಲು
ಮತ್ತು ಪರೀಕ್ಷಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತದೆ. ಈ ಪಾತ್ರವನ್ನು ಹಿಂದೆ ಹೀಗೆ ಕರೆಯಲಾಗುತ್ತಿತ್ತು **Azure AI User**; ಇದರ ಪಾತ್ರ ID ಮತ್ತು ಮೂಲ
ಅನುಮತಿಗಳು ಬದಲಾಗಿಲ್ಲ. ನೋಡಿ [Foundry ಪಾತ್ರ-ಆಧಾರಿತ ಪ್ರವೇಶ ನಿಯಂತ್ರಣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ಹೆಸರಿನ ಬದಲಾವಣೆ ಹಂತಹಂತವಾಗಿ ಜಾರಿಯಾಗುತ್ತಿರುವಾಗ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಹಳೆಯ ಹೆಸರೇ ತೋರಿದರೆ.

### Setup .env ವೇರಿಯೇಬಲ್‌ಗಳು

ಈ ಕೋರ್ಸ್‌ನಲ್ಲಿನ ಕೋಡ್ ಮಾದರಿಗಳನ್ನು ರನ್ ಮಾಡಲು, ನೀವು ಈ ಪ್ರಾಜೆಕ್ಟ್‌ನ ಮೂಲ ಡೈರೆಕ್ಟರಿಯಲ್ಲಿ `.env` ಫೈಲ್ ಅನ್ನು ರಚಿಸಬೇಕು. 

ಸುಲಭವಾಗಿಸಲು, ಒದಗಿಸಲಾದ `.env.example` ಫೈಲ್ ಅನ್ನು ನಕಲಿಸಬಹುದು:

```bash
cp .env.example .env
``` 

ಈ ನಿಯೋಜನೆ ಸೆಟ್ಟಿಂಗ್‌ಗಳನ್ನು ಭರ್ತಿ ಮಾಡಿ:

| ವೇರಿಯೇಬಲ್ | ಅದು ಏನು | ಎಲ್ಲಿ ಕಂಡುಹಿಡಿಯುವುದು |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | ನಿಮ್ಮ Foundry **ಪ್ರಾಜೆಕ್ಟ್‌ನ** ನಲ್ಲಿ ಕೊನೆಗೊಳ್ಳುವ ಎಂಡ್‌ಪಾಯಿಂಟ್ `/api/projects/<project>` | Foundry ಪೋರ್ಟಲ್ → ನಿಮ್ಮ ಪ್ರಾಜೆಕ್ಟ್ → **ಅವಲೋಕನ** → *ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು* |
| `FOUNDRY_MODEL` | ನಿಮ್ಮ ಏಜೆಂಟ್‌ಗಳು ರನ್ ಆಗುವ ಮಾದರಿ ನಿಯೋಜನೆಯ ಹೆಸರು (ಉದಾಹರಣೆಗೆ `gpt-5.1`) | Foundry ಪೋರ್ಟಲ್ → **ಮಾದರಿಗಳು + ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು** |
| `FOUNDRY_CODING_MODEL` | ಕೋಡಿಂಗ್‌ಗಾಗಿ ಬಳಸುವ ನಿಯೋಜನೆ (ಡೀಫಾಲ್ಟ್ ಆಗಿ `gpt-5-codex`) | ಅದೇ ಪ್ರಾಜೆಕ್ಟ್ → **ಮಾದರಿಗಳು + ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು** |

### ಉದ್ಯೋಗಿ ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ರಚಿಸಿ

ಉದ್ಯೋಗಿ ಏಜೆಂಟ್, ಹಸ್ತಾಂತರ ವರ್ಕ್‌ಫ್ಲೋ ಮತ್ತು ಪಾಠ 3, ಇಲ್ಲಿ ಇರಿಸಲಾದ ಉದ್ಯೋಗಿ ಡೈರೆಕ್ಟರಿಯನ್ನು ಹುಡುಕುತ್ತವೆ:
Microsoft Foundry **ವೆಕ್ಟರ್ ಸ್ಟೋರ್**. ಇದನ್ನು ಒಮ್ಮೆ ರಚಿಸಿ; ಅದು ಮುದ್ರಿಸುವ ID ಅನ್ನು ನಿಮ್ಮ `.env`
ನಲ್ಲಿ ಹೀಗೆ `VECTOR_STORE_ID` (ರೆಪೊಸಿಟರಿಯ ಮೂಲದಿಂದ ರನ್ ಮಾಡಿ; ಆಗ ಅದು ನಿಮ್ಮ `.env`):

```bash
python setup_vector_store.py
```

ಎರಡೂ ಸೆಟಪ್ ಎಂಟ್ರಿ ಪಾಯಿಂಟ್‌ಗಳು ಒಂದೇ [`data/employees.md`](../data/employees.md) ಅನ್ನು ಹೊಸ ಸ್ಟೋರ್‌ಗೆ ಅಪ್‌ಲೋಡ್ ಮಾಡುತ್ತವೆ; ಒಂದನ್ನಷ್ಟೇ ರನ್ ಮಾಡಿ. ನಿಮ್ಮದೇ ಸ್ಟೋರೇಜ್ ಖಾತೆಯನ್ನು ಬಳಸಿದರೆ, [ಫೈಲ್ ಹುಡುಕಾಟದ ಅನುಮತಿಗಳನ್ನು](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ಪರಿಶೀಲಿಸಿ; ಅವುಗಳಲ್ಲಿ **Storage Blob Data Contributor** ಅಪ್‌ಲೋಡ್‌ಗಳಿಗೆ ಅಗತ್ಯವಿದೆ.

### ಮಾದರಿಯನ್ನು ರನ್ ಮಾಡಿ

ಪ್ರತಿಯೊಂದು ಏಜೆಂಟ್ ತನ್ನದೇ ಸ್ಥಳೀಯ DevUI ಅನ್ನು ರನ್ ಮಾಡುತ್ತದೆ. ಉದಾಹರಣೆಗೆ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

ತೆರೆಯಿರಿ `http://localhost:8090`. DevUI bearer token ಕೇಳಿದರೆ, ನಿಮ್ಮ Azure ಅಥವಾ GitHub ರುಜುವಾತುಗಳ ಬದಲಿಗೆ ಟರ್ಮಿನಲ್‌ನಲ್ಲಿರುವ **ಸ್ಥಳೀಯ DevUI ಟೋಕನ್ ಅನ್ನು** ಅಂಟಿಸಿ. “AI Engineering Team ಅನ್ನು ಯಾರು ನಿರ್ವಹಿಸುತ್ತಾರೆ?” ಎಂದು ಕೇಳಿ ಮತ್ತು ಉತ್ತರವನ್ನು ಇದರ ವಿರುದ್ಧ ಪರಿಶೀಲಿಸಿ [`data/employees.md`](../data/employees.md). Ctrl+C ಬಳಸಿ ಸರ್ವರ್ ನಿಲ್ಲಿಸಿ. ಪಾಠ 3ಕ್ಕಾಗಿ ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ಅನ್ನು ಮರುಬಳಸಿ; ಕೋರ್ಸ್ ಮುಗಿದಾಗ ಅದನ್ನು ಮತ್ತು ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಫೈಲ್ ಅನ್ನು ಪ್ರಾಜೆಕ್ಟ್‌ನಿಂದ ತೆಗೆದುಹಾಕಿ.

## ಈ ಪಾಠದಲ್ಲಿನ ಏಜೆಂಟ್‌ಗಳು

ಪ್ರತಿಯೊಂದು ಮಾದರಿಯೂ Microsoft Agent Framework ಬಳಸಿ ನಿರ್ಮಿಸಲಾದ ಸ್ವತಂತ್ರ ಏಜೆಂಟ್ ಆಗಿದೆ. ಒಟ್ಟಾಗಿ ಅವು
ನೀವು ವಿನ್ಯಾಸಗೊಳಿಸಿದ ಸಂದರ್ಭಗಳನ್ನು ಕಾರ್ಯಗತಗೊಳಿಸುತ್ತವೆ: [ಪಾಠ 1](../lesson-1-agent-design/README.md):

| ಮಾದರಿ | ಪಾಠ 1ರ ಸಂದರ್ಭ | ಬಳಸಿದ ಪರಿಕರ | ಪೋರ್ಟ್ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | ಸಂದರ್ಭ 1 — ಉದ್ಯೋಗಿ ಹುಡುಕಾಟ | Foundry ಹೋಸ್ಟ್ ಮಾಡಲಾದ **ಫೈಲ್ ಹುಡುಕಾಟ** ವೆಕ್ಟರ್ ಸ್ಟೋರ್‌ನಲ್ಲಿನ | 8090 |
| `task-recommendation-agent.py` | ಸಂದರ್ಭ 2 — ಕಾರ್ಯ ಶಿಫಾರಸು | **GitHub MCP** ಸರ್ವರ್ (ಹೋಸ್ಟ್ ಮಾಡಲಾದ MCP ಪರಿಕರ) | 8095 |
| `azure-learning-agent.py` | ಸಂದರ್ಭ 3 — ಕೋಡ್ ಸಹಾಯಕ (ಸಂಶೋಧನೆ) | **Microsoft Learn MCP** ಸರ್ವರ್ (ಹೋಸ್ಟ್ ಮಾಡಲಾದ MCP ಪರಿಕರ) | 8092 |
| `coding-agent.py` | ಸಂದರ್ಭ 3 — ಕೋಡ್ ಸಹಾಯಕ (ಕೋಡ್) | ಕೋಡಿಂಗ್ ಮಾದರಿಯನ್ನು ನೇರವಾಗಿ ಬಳಸುತ್ತದೆ; Code Interpreter ಪರಿಕರವಿಲ್ಲ | 8093 |
| `learning-recommendation-agent.py` | ಪೋಷಕ ಏಜೆಂಟ್ | Learn MCP + ತಾರ್ಕಿಕ ವಿಶ್ಲೇಷಣೆ | 8091 |
| `agent-orchestration.py` | ಜನರು, ಕಲಿಕೆ ಮತ್ತು ಕೋಡಿಂಗ್ ಕುರಿತ ಪ್ರಶ್ನೆಗಳನ್ನು ಮಾರ್ಗಗೊಳಿಸುತ್ತದೆ (GitHub ಅನ್ನು ಕರೆಯುವುದಿಲ್ಲ) | ಬಹು-ಏಜೆಂಟ್ **ಹಸ್ತಾಂತರ** ಸಂಯೋಜನೆ | 8094 |

ಹಸ್ತಾಂತರವನ್ನು ಪ್ರಯತ್ನಿಸಲು, ಇದನ್ನು ಪ್ರಾರಂಭಿಸಿ `python lesson-2-agent-development/agent-orchestration.py` ಮತ್ತು ಪೋರ್ಟ್ 8094 ತೆರೆಯಿರಿ. “HTTP-triggered Azure Function ನ Python ಉದಾಹರಣೆಯನ್ನು ತೋರಿಸಿ” ಎಂದು ಕೇಳಿ. ದಸ್ತಾವೇಜಿಗಾಗಿ ಕಲಿಕಾ ಏಜೆಂಟ್‌ಗೆ, ನಂತರ ಕೋಡ್ ತುಣುಕಿಗಾಗಿ ಕೋಡಿಂಗ್ ಏಜೆಂಟ್‌ಗೆ ವಿನಂತಿಯನ್ನು ವರ್ಗಾಯಿಸುವುದನ್ನು ಗಮನಿಸಿ. ರಚಿಸಿದ ಕೋಡ್ ಅನ್ನು ನೀವೇ ರನ್ ಮಾಡುವ ಮೊದಲು ಪರಿಶೀಲಿಸಿ.

> **ಕಾರ್ಯ ಶಿಫಾರಸು ಏಜೆಂಟ್ ಕುರಿತು ಟಿಪ್ಪಣಿ.** `task-recommendation-agent.py` ಒಂದು
> `GITHUB_PERSONAL_ACCESS_TOKEN` ನಿಮ್ಮ `.env` (ನಲ್ಲಿ ರಚಿಸಬೇಕಾಗಿದೆ
> <https://github.com/settings/personal-access-tokens/new>). ಇದು ಡೆವಲಪರ್‌ನ ಇತ್ತೀಚಿನ
> GitHub ಕಮಿಟ್‌ಗಳು ಮತ್ತು ನೀವು ನಿರ್ದಿಷ್ಟಪಡಿಸಿದ ರೆಪೊಸಿಟರಿಯಲ್ಲಿನ ತೆರೆದ ಇಶ್ಯೂಗಳನ್ನು ಓದುತ್ತದೆ. ಓದಲು ಮಾತ್ರ ಅನುಮತಿಯಿರುವ, ಅಲ್ಪಾವಧಿಯ
> ಟೋಕನ್ ಬಳಸಿ; ಅದಕ್ಕೆ **ವಿಷಯಗಳ** ಮತ್ತು **ಇಶ್ಯೂಗಳ** ಪ್ರವೇಶವನ್ನು ಬಯಸಿದ ರೆಪೊಸಿಟರಿಗಳಿಗೆ ಮಾತ್ರ ನೀಡಿ.
> ಏಜೆಂಟ್ ಟೋಕನ್ ಅನ್ನು Foundry ಮೂಲಕ GitHub‌ಗೆ ರವಾನಿಸುತ್ತದೆ. ಅದನ್ನು DevUIಗೆ ಅಂಟಿಸಬೇಡಿ.

ಈ ಪ್ರಕ್ರಿಯೆಯೊಳಗಿನ ಏಜೆಂಟ್‌ಗಳನ್ನು Foundryಯಲ್ಲಿನ ಆವೃತ್ತಿ ನಿಯಂತ್ರಿತ ಸಂಪನ್ಮೂಲದೊಂದಿಗೆ ಹೋಲಿಸಲು, ಮುಂದುವರಿದು [ಉಳಿಸಿದ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್ ಮತ್ತು Microsoft Copilot harness ಉದಾಹರಣೆಗಳನ್ನು ನೋಡಿ](./saved-agents/README.md). ಟೈಪ್ ಮಾಡುವ ಬದಲಿಗೆ ಬಳಕೆದಾರರು ಏಜೆಂಟ್‌ನೊಂದಿಗೆ ಮಾತನಾಡಲು ಅವಕಾಶ ನೀಡುವ ಕುರಿತು ತಿಳಿಯಲು, ನೋಡಿ [ಪಾಠ 11: ಧ್ವನಿ ಏಜೆಂಟ್‌ಗಳು](../lesson-11-voice-agents/README.md).

## ಸಂಪನ್ಮೂಲಗಳು

- [Foundry Agent Service ಅವಲೋಕನ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service‌ನಲ್ಲಿನ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳೊಂದಿಗೆ Microsoft Copilot harness ಬಳಸಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ಘೋಷಣೆ ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ಗಳ ಸ್ಥೈರ್ಯ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioಯಲ್ಲಿ Microsoft Copilot harness ಚಾಲಿತ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ಗಾಗಿ ಘೋಷಣಾತ್ಮಕ ಮತ್ತು ಕಸ್ಟಮ್ ಎಂಜಿನ್ ಏಜೆಂಟ್‌ಗಳನ್ನು ಹೋಲಿಸಿ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ಜೊತೆಗೆ Microsoft Agent Framework ಏಕೀಕರಣ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundryಯಲ್ಲಿ ಪಾತ್ರ-ಆಧಾರಿತ ಪ್ರವೇಶ ನಿಯಂತ್ರಣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->