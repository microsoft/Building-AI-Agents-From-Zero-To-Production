# ಪಾಠ 2 ಏಜೆಂಟ್ ಅಭಿವೃದ್ಧಿ

ಪಾಠ 1ರಲ್ಲಿ ನೀವು ಆನ್‌ಬೋರ್ಡಿಂಗ್ ಪ್ರಶ್ನೆಗಳನ್ನು ಟೂಲ್‌ಗಳಿಗೆ ಹೊಂದಿಸಿದ್ದೀರಿ. ಇಲ್ಲಿ ನಿಮ್ಮ ಮೊದಲ ಸ್ಥಳೀಯ ಏಜೆಂಟ್ ಅನ್ನು ಕಾನ್ಫಿಗರ್ ಮಾಡುತ್ತೀರಿ, ಉದ್ಯೋಗಿ ಡೈರೆಕ್ಟರಿಯ ವಿರುದ್ಧ ಉತ್ತರವನ್ನು ಪರಿಶೀಲಿಸುತ್ತೀರಿ ಮತ್ತು ಸಂಯೋಜಕನು ವಿನಂತಿಯನ್ನು ತಜ್ಞ ಏಜೆಂಟ್‌ಗೆ ಹೇಗೆ ಒಪ್ಪಿಸುತ್ತಾನೆ ಎಂಬುದನ್ನು ನೋಡುತ್ತೀರಿ.

## ಟೂಲ್‌ಗಳು ಮತ್ತು ಸೆಟಪ್ ಸೂಚನೆಗಳು

### Microsoft Foundry

ಮಾದರಿಗಳು ನಿಮ್ಮ Python ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿ ರನ್ ಆಗುತ್ತವೆ ಮತ್ತು ಇನ್ಫರೆನ್ಸ್ ಹಾಗೂ ಹೋಸ್ಟ್ ಮಾಡಿದ ಟೂಲ್‌ಗಳಿಗಾಗಿ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ಅನ್ನು ಬಳಸುತ್ತವೆ. ಅವುಗಳ DevUI ತೆರೆಯುವುದರಿಂದ ಏಜೆಂಟ್ ನಿಯೋಜನೆಯಾಗುವುದಿಲ್ಲ. ಸಂದೇಶಗಳನ್ನು ಕಳುಹಿಸುವುದು ಮತ್ತು ಫೈಲ್‌ಗಳನ್ನು ಸಂಗ್ರಹಿಸುವುದರಿಂದ ಶುಲ್ಕಗಳು ಉಂಟಾಗಬಹುದು.

### OpenAI ಮಾದರಿಗಳು

ಈ ಕೋರ್ಸ್‌ನಲ್ಲಿನ ಏಜೆಂಟ್ ಕೋಡ್ ಮಾದರಿಗಳನ್ನು OpenAI ಮಾದರಿಗಳನ್ನು [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

ಚಾಟ್‌ಗಾಗಿ [Microsoft Foundry ಸಂಪನ್ಮೂಲಗಳನ್ನು ಹೊಂದಿಸಿ](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ನಿಯೋಜಿಸಲು `gpt-5.1` ಅನ್ನು ಅನುಸರಿಸಿ. ಕೋಡಿಂಗ್ ವಿನಂತಿಗಳಿಗಾಗಿ, ಅದೇ ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ `gpt-5-codex` ಅನ್ನೂ ನಿಯೋಜಿಸಿ. ಈ **ನಿಯೋಜನೆಯ ಹೆಸರುಗಳನ್ನು**, ದಾಖಲಿಸಿಕೊಳ್ಳಿ; ಅವು ಮಾದರಿಗಳ ಹೆಸರುಗಳಾಗಿರಬೇಕೆಂದಿಲ್ಲ.

### Microsoft Agent Framework

ಹಿಂದೆ ಹೇಳಿದಂತೆ, ನಾವು [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ಅನ್ನು ನಮ್ಮ AI ಏಜೆಂಟ್‌ಗಳನ್ನು ರಚಿಸಲು ಮತ್ತು ಸಂಯೋಜಿಸಲು ಬಳಸುತ್ತೇವೆ.

ರೆಪೊಸಿಟರಿಯ ಮೂಲ ಡೈರೆಕ್ಟರಿಯಿಂದ, **Python 3.12 ಅಥವಾ ನಂತರದ ಆವೃತ್ತಿ** ಹೊಂದಿರುವ ವರ್ಚುವಲ್ ಪರಿಸರವನ್ನು ರಚಿಸಿ ಮತ್ತು ಅದನ್ನು ಸಕ್ರಿಯಗೊಳಿಸಿ. ನಂತರ ನಿಗದಿತ ಕೋರ್ಸ್ ಪ್ಯಾಕೇಜ್‌ಗಳನ್ನು ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಿ:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure ಮೂಲಕ ದೃಢೀಕರಿಸಿ

ಏಜೆಂಟ್‌ಗಳು ನಿಮ್ಮ Azure CLI ರುಜುವಾತುಗಳನ್ನು ಬಳಸಿ Microsoft Foundry ಮೂಲಕ ದೃಢೀಕರಿಸುತ್ತವೆ
(`AzureCliCredential`); ಆದ್ದರಿಂದ ಯಾವುದೇ ಮಾದರಿಯನ್ನು ರನ್ ಮಾಡುವ ಮೊದಲು ನೀವು ಸೈನ್ ಇನ್ ಮಾಡಬೇಕು:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

ನಿಮ್ಮ ಖಾತೆಗೆ Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ **Foundry User** ಪಾತ್ರವಿದೆ ಎಂಬುದನ್ನು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ; ಆಗ ಅದು ಏಜೆಂಟ್‌ಗಳನ್ನು ನಿರ್ಮಿಸಬಹುದು
ಮತ್ತು ಪರೀಕ್ಷಿಸಬಹುದು. ಈ ಪಾತ್ರದ ಹಿಂದಿನ ಹೆಸರು **Azure AI User**; ಆಗಿತ್ತು; ಅದರ ಪಾತ್ರ ID ಮತ್ತು ಮೂಲ
ಅನುಮತಿಗಳು ಬದಲಾಗಿಲ್ಲ. ಮರುನಾಮಕರಣ ಪ್ರಕ್ರಿಯೆಯ ವೇಳೆ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಹಳೆಯ ಹೆಸರು ಇನ್ನೂ ತೋರಿದರೆ, [Foundry ಪಾತ್ರ-ಆಧಾರಿತ ಪ್ರವೇಶ ನಿಯಂತ್ರಣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ವಿವರಗಳನ್ನು ನೋಡಿ.

### .env ವೇರಿಯೇಬಲ್‌ಗಳನ್ನು ಹೊಂದಿಸಿ

ಈ ಕೋರ್ಸ್‌ನ ಕೋಡ್ ಮಾದರಿಗಳನ್ನು ರನ್ ಮಾಡಲು, ಈ ಪ್ರಾಜೆಕ್ಟ್‌ನ ಮೂಲ ಡೈರೆಕ್ಟರಿಯಲ್ಲಿ `.env` ಫೈಲ್ ಅನ್ನು ನೀವು ರಚಿಸಬೇಕು. 

ಇದನ್ನು ಸುಲಭಗೊಳಿಸಲು, ಒದಗಿಸಿರುವ `.env.example` ಫೈಲ್ ಅನ್ನು ನಕಲಿಸಬಹುದು:

```bash
cp .env.example .env
``` 

ಈ ನಿಯೋಜನೆ ಸೆಟ್ಟಿಂಗ್‌ಗಳನ್ನು ಭರ್ತಿ ಮಾಡಿ:

| ವೇರಿಯೇಬಲ್ | ಅದರ ವಿವರ | ಎಲ್ಲಿ ಹುಡುಕಬೇಕು |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | ನಿಮ್ಮ Foundry **ಪ್ರಾಜೆಕ್ಟ್‌ನ** ಎಂಡ್‌ಪಾಯಿಂಟ್; ಇದು ಇದರಿಂದ ಕೊನೆಗೊಳ್ಳುತ್ತದೆ `/api/projects/<project>` | Foundry ಪೋರ್ಟಲ್ → ನಿಮ್ಮ ಪ್ರಾಜೆಕ್ಟ್ → **ಅವಲೋಕನ** → *ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು* |
| `FOUNDRY_MODEL` | ನಿಮ್ಮ ಏಜೆಂಟ್‌ಗಳು ರನ್ ಆಗುವ ಮಾದರಿ ನಿಯೋಜನೆಯ ಹೆಸರು (ಉದಾಹರಣೆಗೆ `gpt-5.1`) | Foundry ಪೋರ್ಟಲ್ → **ಮಾದರಿಗಳು + ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು** |
| `FOUNDRY_CODING_MODEL` | ಕೋಡಿಂಗ್‌ಗಾಗಿ ಬಳಸುವ ನಿಯೋಜನೆ (ಪೂರ್ವನಿಯೋಜಿತವಾಗಿ `gpt-5-codex`) | ಅದೇ ಪ್ರಾಜೆಕ್ಟ್ → **ಮಾದರಿಗಳು + ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು** |

### ಉದ್ಯೋಗಿ ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ರಚಿಸಿ

ಉದ್ಯೋಗಿ ಏಜೆಂಟ್, ಹ್ಯಾಂಡ್‌ಆಫ್ ವರ್ಕ್‌ಫ್ಲೋ ಮತ್ತು ಪಾಠ 3,
Microsoft Foundry **ವೆಕ್ಟರ್ ಸ್ಟೋರ್‌ನಲ್ಲಿ**. ಇರಿಸಿರುವ ಉದ್ಯೋಗಿ ಡೈರೆಕ್ಟರಿಯನ್ನು ಹುಡುಕುತ್ತವೆ. ಇದನ್ನು ಒಮ್ಮೆ ರಚಿಸಿ, ಅದು ಮುದ್ರಿಸುವ ID ಅನ್ನು ನಿಮ್ಮ `.env`
ನಲ್ಲಿ `VECTOR_STORE_ID` (ಎಂದು ನಕಲಿಸಿ. ರೆಪೊಸಿಟರಿಯ ಮೂಲದಿಂದ ರನ್ ಮಾಡಿ; ಆಗ ಅದು ನಿಮ್ಮ `.env`):

```bash
python setup_vector_store.py
```

ಅನ್ನು ಪಡೆದುಕೊಳ್ಳುತ್ತದೆ. [`data/employees.md`](../data/employees.md) ಎರಡೂ ಸೆಟಪ್ ಎಂಟ್ರಿ ಪಾಯಿಂಟ್‌ಗಳು ಒಂದೇ [ಅನ್ನು ಹೊಸ ಸ್ಟೋರ್‌ಗೆ ಅಪ್‌ಲೋಡ್ ಮಾಡುತ್ತವೆ; ಒಂದನ್ನು ಮಾತ್ರ ರನ್ ಮಾಡಿ. ನಿಮ್ಮದೇ ಸ್ಟೋರೇಜ್ ಖಾತೆಯನ್ನು ಬಳಸಿದರೆ, ಅಪ್‌ಲೋಡ್‌ಗಳಿಗಾಗಿ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ಸೇರಿದಂತೆ, ಫೈಲ್ ಹುಡುಕಾಟದ **Storage Blob Data Contributor** ಅನುಮತಿಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.

### ಮಾದರಿಯನ್ನು ರನ್ ಮಾಡಿ

ಪ್ರತಿಯೊಂದು ಏಜೆಂಟ್ ತನ್ನದೇ ಸ್ಥಳೀಯ DevUI ಅನ್ನು ರನ್ ಮಾಡುತ್ತದೆ. ಉದಾಹರಣೆಗೆ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

ತೆರೆಯಿರಿ `http://localhost:8090`. DevUI bearer token ಕೇಳಿದರೆ, ನಿಮ್ಮ Azure ಅಥವಾ GitHub ರುಜುವಾತುಗಳ ಬದಲಿಗೆ ಟರ್ಮಿನಲ್‌ನಲ್ಲಿರುವ **ಸ್ಥಳೀಯ DevUI ಟೋಕನ್** ಅನ್ನು ಅಂಟಿಸಿ. “AI Engineering Team ಅನ್ನು ಯಾರು ನಿರ್ವಹಿಸುತ್ತಾರೆ?” ಎಂದು ಕೇಳಿ ಮತ್ತು ಉತ್ತರವನ್ನು [`data/employees.md`](../data/employees.md)ವಿರುದ್ಧ ಪರಿಶೀಲಿಸಿ. Ctrl+C ಒತ್ತಿ ಸರ್ವರ್ ನಿಲ್ಲಿಸಿ. ಪಾಠ 3ಕ್ಕೆ ಈ ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ಅನ್ನು ಮರುಬಳಸಿ; ಕೋರ್ಸ್ ಮುಗಿದಾಗ ಅದನ್ನು ಮತ್ತು ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಫೈಲ್ ಅನ್ನು ಪ್ರಾಜೆಕ್ಟ್‌ನಿಂದ ತೆಗೆದುಹಾಕಿ.

## ಈ ಪಾಠದ ಏಜೆಂಟ್‌ಗಳು

ಪ್ರತಿಯೊಂದು ಮಾದರಿಯೂ Microsoft Agent Framework ಬಳಸಿ ನಿರ್ಮಿಸಿದ ಸ್ವತಂತ್ರ ಏಜೆಂಟ್. ಒಟ್ಟಾಗಿ ಅವು
ನೀವು ವಿನ್ಯಾಸಗೊಳಿಸಿದ ಸನ್ನಿವೇಶಗಳನ್ನು [ಪಾಠ 1ರಲ್ಲಿ](../lesson-1-agent-design/README.md):

| ಮಾದರಿ | ಪಾಠ 1ರ ಸನ್ನಿವೇಶ | ಬಳಸಿದ ಟೂಲ್ | ಪೋರ್ಟ್ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | ಸನ್ನಿವೇಶ 1 — ಉದ್ಯೋಗಿ ಹುಡುಕಾಟ | Foundry ಹೋಸ್ಟ್ ಮಾಡಿದ **ಫೈಲ್ ಹುಡುಕಾಟ** ವೆಕ್ಟರ್ ಸ್ಟೋರ್‌ನಲ್ಲಿ | 8090 |
| `task-recommendation-agent.py` | ಸನ್ನಿವೇಶ 2 — ಕಾರ್ಯ ಶಿಫಾರಸು | **GitHub MCP** ಸರ್ವರ್ (ಹೋಸ್ಟ್ ಮಾಡಿದ MCP ಟೂಲ್) | 8095 |
| `azure-learning-agent.py` | ಸನ್ನಿವೇಶ 3 — ಕೋಡ್ ಸಹಾಯಕ (ಸಂಶೋಧನೆ) | **Microsoft Learn MCP** ಸರ್ವರ್ (ಹೋಸ್ಟ್ ಮಾಡಿದ MCP ಟೂಲ್) | 8092 |
| `coding-agent.py` | ಸನ್ನಿವೇಶ 3 — ಕೋಡ್ ಸಹಾಯಕ (ಕೋಡ್) | ಕೋಡಿಂಗ್ ಮಾದರಿಯನ್ನು ನೇರವಾಗಿ ಬಳಸುತ್ತದೆ; Code Interpreter ಟೂಲ್ ಇಲ್ಲ | 8093 |
| `learning-recommendation-agent.py` | ಸಹಾಯಕ ಏಜೆಂಟ್ | Learn MCP + ತಾರ್ಕಿಕ ವಿಶ್ಲೇಷಣೆ | 8091 |
| `agent-orchestration.py` | ಜನರು, ಕಲಿಕೆ ಮತ್ತು ಕೋಡಿಂಗ್ ಕುರಿತ ಪ್ರಶ್ನೆಗಳನ್ನು ರವಾನಿಸುತ್ತದೆ (GitHub ಅನ್ನು ಕರೆಯುವುದಿಲ್ಲ) | ಬಹು-ಏಜೆಂಟ್ **ಹ್ಯಾಂಡ್‌ಆಫ್** ಸಂಯೋಜನೆ | 8094 |

ಹ್ಯಾಂಡ್‌ಆಫ್ ಪ್ರಯತ್ನಿಸಲು, `python lesson-2-agent-development/agent-orchestration.py` ಅನ್ನು ಪ್ರಾರಂಭಿಸಿ ಮತ್ತು 8094 ಪೋರ್ಟ್ ತೆರೆಯಿರಿ. “HTTP-ಟ್ರಿಗರ್ ಮಾಡಿದ Azure Function ಗೆ Python ಉದಾಹರಣೆ ತೋರಿಸಿ” ಎಂದು ಕೇಳಿ. ಮೊದಲು ದಾಖಲಾತಿಗಾಗಿ ಕಲಿಕಾ ಏಜೆಂಟ್‌ಗೆ, ನಂತರ ಕೋಡ್ ತುಣುಕಿಗಾಗಿ ಕೋಡಿಂಗ್ ಏಜೆಂಟ್‌ಗೆ ವಿನಂತಿಯನ್ನು ಒಪ್ಪಿಸುವ ಟ್ರಯಾಜ್ ಅನ್ನು ಗಮನಿಸಿ. ರಚಿಸಿದ ಕೋಡ್ ಅನ್ನು ನೀವೇ ರನ್ ಮಾಡುವ ಮೊದಲು ಪರಿಶೀಲಿಸಿ.

> **ಕಾರ್ಯ ಶಿಫಾರಸು ಏಜೆಂಟ್ ಕುರಿತು ಟಿಪ್ಪಣಿ.** `task-recommendation-agent.py` ಗೆ
> `GITHUB_PERSONAL_ACCESS_TOKEN` ನಿಮ್ಮ `.env` (ಒಂದನ್ನು ಇಲ್ಲಿ ರಚಿಸಿ
> <https://github.com/settings/personal-access-tokens/new>). ಇದು ಡೆವಲಪರ್‌ನ ಇತ್ತೀಚಿನ
> GitHub ಕಮಿಟ್‌ಗಳು ಮತ್ತು ನೀವು ಸೂಚಿಸಿದ ರೆಪೊಸಿಟರಿಯಲ್ಲಿನ ತೆರೆದ ಇಶ್ಯೂಗಳನ್ನು ಓದುತ್ತದೆ. ಸೂಕ್ಷ್ಮ-ಮಟ್ಟದ, ಅಲ್ಪಾವಧಿಯ
> ಓದಲು-ಮಾತ್ರದ ಪ್ರವೇಶವಿರುವ ಟೋಕನ್ ಬಳಸಿ; **ವಿಷಯಗಳಿಗೆ** ಮತ್ತು **ಇಶ್ಯೂಗಳಿಗೆ** ಅಪೇಕ್ಷಿತ ರೆಪೊಸಿಟರಿಗಳಿಗೆ ಮಾತ್ರ ಪ್ರವೇಶ ನೀಡಿ.
> ಏಜೆಂಟ್ ಟೋಕನ್ ಅನ್ನು Foundry ಮೂಲಕ GitHub‌ಗೆ ರವಾನಿಸುತ್ತದೆ. ಅದನ್ನು DevUIಗೆ ಅಂಟಿಸಬೇಡಿ.

ಈ ಪ್ರಕ್ರಿಯೆಯಲ್ಲೇ ಕಾರ್ಯನಿರ್ವಹಿಸುವ ಏಜೆಂಟ್‌ಗಳನ್ನು Foundryಯಲ್ಲಿ ಆವೃತ್ತಿ ಹೊಂದಿದ ಸಂಪನ್ಮೂಲದೊಂದಿಗೆ ಹೋಲಿಸಲು, ಮುಂದುವರಿದು [ಉಳಿಸಿದ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್ ಮತ್ತು Microsoft Copilot harness ಉದಾಹರಣೆಗಳನ್ನು](./saved-agents/README.md)ನೋಡಿ. ಟೈಪ್ ಮಾಡುವ ಬದಲಿಗೆ ಬಳಕೆದಾರರು ಏಜೆಂಟ್‌ನೊಂದಿಗೆ ಮಾತನಾಡಲು, [ಪಾಠ 11: ಧ್ವನಿ ಏಜೆಂಟ್‌ಗಳು](../lesson-11-voice-agents/README.md).

## ಸಂಪನ್ಮೂಲಗಳು

- [Foundry Agent Service ಅವಲೋಕನ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Serviceನಲ್ಲಿನ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗಳೊಂದಿಗೆ Microsoft Copilot harness ಬಳಸಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ಪ್ರಕಟಣೆ ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನ ಸ್ಥೈರ್ಯ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studioನಲ್ಲಿ Microsoft Copilot harness ನಿಂದ ಚಾಲಿತ ಏಜೆಂಟ್‌ಗಳು](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ಗಾಗಿ ಘೋಷಣಾತ್ಮಕ ಮತ್ತು ಕಸ್ಟಮ್ ಎಂಜಿನ್ ಏಜೆಂಟ್‌ಗಳನ್ನು ಹೋಲಿಸಿ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ಜೊತೆಗೆ Microsoft Agent Framework ಏಕೀಕರಣ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundryಯಲ್ಲಿ ಪಾತ್ರ-ಆಧಾರಿತ ಪ್ರವೇಶ ನಿಯಂತ್ರಣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->