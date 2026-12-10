# ಪಾಠ 6: Microsoft Toolbox — ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ ನಿಯಂತ್ರಿತ ಟೂಲ್‌ಗಳು

ಇವರಿಂದ [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md) ನಿಮ್ಮ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್ ರನ್ ಆಗುತ್ತದೆ
ಉತ್ಪಾದನಾ ಪರಿಸರದಲ್ಲಿ, ನಿಮ್ಮ ಸಂಸ್ಥೆಗೆ ಅಗತ್ಯವಿರುವ ಸಂಗ್ರಹಣೆ ಮತ್ತು ಆಡಳಿತ ವ್ಯವಸ್ಥೆಯೊಂದಿಗೆ. ಆದರೆ
ಪಾಠ 4ರ ಏಜೆಂಟ್ ಅನ್ನು ನೆನಪಿಸಿಕೊಳ್ಳಿ: ಪ್ರತಿಯೊಂದು ಟೂಲ್‌ನ್ನೂ **ಕೋಡ್‌ನಲ್ಲೇ ನೇರವಾಗಿ ಸೇರಿಸಲಾಗಿತ್ತು** ಇವುಗಳೆಲ್ಲವೂ `main.py` — Microsoft Learn MCP URL,
ಫೈಲ್ ಹುಡುಕಾಟದ ವೆಕ್ಟರ್ ಸ್ಟೋರ್ ಇತ್ಯಾದಿ. ಇದು ಒಂದು ಏಜೆಂಟ್‌ಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ. ಆದರೆ ಇದು **ವಿಸ್ತರಿಸುವುದಿಲ್ಲ** ಹಲವು ಏಜೆಂಟ್‌ಗಳು ಮತ್ತು ತಂಡಗಳಿರುವ
ಸಂಸ್ಥೆಗೆ.

ಈ ಪಾಠವು ಪರಿಚಯಿಸುವುದು **Microsoft Toolbox**: Foundry ನಿಮಗೆ ಆಯ್ದ ಟೂಲ್‌ಗಳ ಗುಂಪನ್ನು ವ್ಯಾಖ್ಯಾನಿಸಲು ಅನುಮತಿಸುವ ವಿಧಾನವಾಗಿದೆ
ಟೂಲ್‌ಗಳನ್ನು **ಒಮ್ಮೆ**, ನಿರ್ವಹಿಸಿ **ಕೇಂದ್ರೀಯವಾಗಿ**, ಮತ್ತು ಅವುಗಳನ್ನು ಯಾವುದೇ ಏಜೆಂಟ್‌ಗೆ ಒದಗಿಸಿ, ಇದಕ್ಕಾಗಿ ಬಳಸಿ **ಒಂದೇ,
ನಿಯಂತ್ರಿತ ಎಂಡ್‌ಪಾಯಿಂಟ್**.

## ಕಲಿಕೆಯ ಉದ್ದೇಶಗಳು

ಈ ಪಾಠದ ಅಂತ್ಯದ ವೇಳೆಗೆ ನೀವು ಸಾಧ್ಯವಾಗುವುದು:

- Toolbox ಪರಿಹರಿಸುವ ಟೂಲ್‌ಗಳ ಅತಿವಿಸ್ತರಣೆಯ ಸಮಸ್ಯೆಯನ್ನು ವಿವರಿಸಿ.
- ವಿವರಿಸಿ **ನಿರ್ಮಾಣ** ಮತ್ತು **ಬಳಕೆ** ಸ್ತಂಭಗಳು ಮತ್ತು Toolbox ಒಳಗೊಂಡಿರಬಹುದಾದ ಟೂಲ್‌ಗಳ ವಿಧಗಳು.
- **ನಿರ್ಮಿಸಿ** Foundry SDK ಬಳಸಿ Toolbox ಆವೃತ್ತಿಯನ್ನು.
- **ಬಳಸಿ** ಒಂದೇ MCP ಎಂಡ್‌ಪಾಯಿಂಟ್ ಮೂಲಕ Microsoft Agent Framework ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನಿಂದ Toolbox ಅನ್ನು.
- ಬಳಸಿ **ಆವೃತ್ತಿ ನಿರ್ವಹಣೆಯನ್ನು** ಏಜೆಂಟ್ ಕೋಡ್ ಬದಲಾವಣೆಗಳಿಲ್ಲದೆ ಅಥವಾ ಮರುನಿಯೋಜನೆಯಿಲ್ಲದೆ ಟೂಲ್ ಬದಲಾವಣೆಗಳನ್ನು ಬಿಡುಗಡೆ ಮಾಡಲು.
- ಅನ್ವಯಿಸಿ **ಆಡಳಿತವನ್ನು**: RBAC, ರುಜುವಾತುಗಳ ಸೇರಿಸುವಿಕೆ ಮತ್ತು ರಕ್ಷಾಕವಚ (RAI) ನೀತಿಗಳು.

---

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

1. ಪೂರ್ಣಗೊಳಿಸಿರುವುದು [ಪಾಠ 4](../lesson-4-agentdeployment/README.md) ಮತ್ತು ಆದರ್ಶವಾಗಿ
   [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md).
2. ಒಂದು **Microsoft Foundry** Toolbox ಸಂಪನ್ಮೂಲಗಳನ್ನು ರಚಿಸಲು ಮತ್ತು ನಿರ್ವಹಿಸಲು ಅನುಮತಿ ಹೊಂದಿರುವ ಪ್ರಾಜೆಕ್ಟ್.
3. **Azure CLI** ದೃಢೀಕರಿಸಲಾಗಿದೆ: `az login`. Foundry Toolbox APIಗಳಿಗೆ ಅಗತ್ಯವಿರುವುದು
   `https://ai.azure.com/.default` ಟೋಕನ್‌ನ ಸ್ಕೋಪ್ (ಕೆಳಗಿನ ಕೋಡ್‌ನಲ್ಲಿ ತೋರಿಸಿರುವ).
4. **Python 3.12+** ಕೋರ್ಸ್‌ನ ಅವಲಂಬನೆಗಳನ್ನು ಸ್ಥಾಪಿಸಿರುವುದು (`pip install -r ../requirements.txt`).
5. ಪ್ರಸ್ತುತ, ನಿವೃತ್ತಿಗೊಳಿಸದ ಮಾದರಿ ನಿಯೋಜನೆ (ಉದಾಹರಣೆಗೆ `gpt-5.1`). ನಿವೃತ್ತಿಗೊಳಿಸಿದ GPT-4o ಅನ್ನು ಬಳಸಬೇಡಿ / GPT-4.1.

---

## 1. ಸಮಸ್ಯೆ: ಟೂಲ್‌ಗಳ ಅತಿವಿಸ್ತರಣೆ

ಒಂದು ಏಜೆಂಟ್ ಅನೇಕ ಟೂಲ್‌ಗಳನ್ನು ಅವಲಂಬಿಸಿರಬಹುದು — REST APIಗಳು, MCP ಸರ್ವರ್‌ಗಳು, ಕನೆಕ್ಟರ್‌ಗಳು ಮತ್ತು ಫ್ಲೋಗಳು — ಪ್ರತಿಯೊಂದಕ್ಕೂ
ತನ್ನದೇ ದೃಢೀಕರಣ ವಿಧಾನ ಮತ್ತು ಜವಾಬ್ದಾರಿಯುತ ತಂಡವಿರುತ್ತದೆ. ಸಂಸ್ಥೆಯಾದ್ಯಂತ ವಿಸ್ತರಿಸಿದಂತೆ:

- ತಂಡಗಳು **ಅದೇ ಟೂಲ್‌ಗಳನ್ನು ಮರುಅನುಷ್ಠಾನಗೊಳಿಸುತ್ತವೆ** ಸ್ವತಂತ್ರವಾಗಿ.
- **ರುಜುವಾತುಗಳು ನಕಲಾಗುತ್ತವೆ** ಏಜೆಂಟ್‌ಗಳು ಮತ್ತು ರೆಪೊಗಳ ನಡುವೆ.
- **ಆಡಳಿತದಲ್ಲಿ ಏಕರೂಪತೆ ಇರುವುದಿಲ್ಲ** — ಪ್ರತಿ ಏಜೆಂಟ್ ತನ್ನದೇ ಆದ ರೀತಿಯಲ್ಲಿ ನೀತಿಯನ್ನು (ಅನುಸರಿಸುತ್ತದೆ ಅಥವಾ ಮರೆತುಬಿಡುತ್ತದೆ) .
- ಕಡಿಮೆ **ಗೋಚರತೆ ಇರುತ್ತದೆ** ಯಾವ ಟೂಲ್‌ಗಳಿವೆ ಅಥವಾ ಅವುಗಳನ್ನು ಯಾರು ಬಳಸುತ್ತಿದ್ದಾರೆ ಎಂಬುದರ ಬಗ್ಗೆ.

ಡೆವಲಪರ್‌ಗಳು ತಡೆಯಲ್ಪಡುತ್ತಾರೆ — ಮಾದರಿಗಳಿಗೆ ಸಾಮರ್ಥ್ಯವಿಲ್ಲದ್ದರಿಂದಲ್ಲ, ಬದಲಿಗೆ **ಟೂಲ್‌ಗಳ ಏಕೀಕರಣವೇ
ಅಡಚಣೆಯಾಗುವುದರಿಂದ**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

ಎಂಟರ್‌ಪ್ರೈಸ್‌ಗಳಲ್ಲಿ ಈಗಾಗಲೇ ಮೂಲಸೌಕರ್ಯವಿದೆ — ಗೇಟ್‌ವೇಗಳು, ರುಜುವಾತುಗಳ ವಾಲ್ಟ್‌ಗಳು, ನೀತಿಗಳು, ವೀಕ್ಷಣೀಯತೆ.
ಕಾಣೆಯಾಗಿದ್ದದ್ದು, ಅದನ್ನು ಈ ರೀತಿಯದ್ದಾಗಿ ಒಟ್ಟುಗೂಡಿಸುವ ಡೆವಲಪರ್ ಅನುಭವ **ಮರುಬಳಕೆ ಮಾಡಬಹುದಾದ,
ಸುಲಭವಾಗಿ ಪತ್ತೆಹಚ್ಚಬಹುದಾದ ಮತ್ತು ಪೂರ್ವನಿಯೋಜಿತವಾಗಿಯೇ ಆಡಳಿತಕ್ಕೊಳಪಟ್ಟ**. ಅದು Toolbox.

---

## 2. Toolbox ಎಂದರೇನು

ಒಂದು **Toolbox** ಎಂದರೆ **ನಿರ್ವಹಿತ Foundry ಸಂಪನ್ಮೂಲ**. ನೀವು ಆಯ್ದ ಟೂಲ್‌ಗಳ ಗುಂಪನ್ನು ಒಮ್ಮೆ ವ್ಯಾಖ್ಯಾನಿಸಿ, ಅವುಗಳನ್ನು ನಿರ್ವಹಿಸುತ್ತೀರಿ
Foundryಯಲ್ಲಿ ಕೇಂದ್ರೀಯವಾಗಿ ಮತ್ತು ಅವುಗಳನ್ನು ಒದಗಿಸುತ್ತೀರಿ **ಒಂದೇ MCP-ಹೊಂದಾಣಿಕೆಯ ಎಂಡ್‌ಪಾಯಿಂಟ್ ಮೂಲಕ** ಯಾವುದೇ
ಏಜೆಂಟ್ ಬಳಸಬಹುದು. ರನ್‌ಟೈಮ್‌ನಲ್ಲಿ ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ನಿರ್ವಹಿಸುವುದು **ರುಜುವಾತುಗಳನ್ನು ಸೇರಿಸುವಿಕೆ, ಟೋಕನ್ ರಿಫ್ರೆಶ್ ಮತ್ತು
ಎಂಟರ್‌ಪ್ರೈಸ್ ನೀತಿ ಜಾರಿ**.

Toolbox ಒಂದು ನಿರ್ವಹಿತ ಸಂಪನ್ಮೂಲವಾಗಿರುವುದರಿಂದ, ನೀವು ಟೂಲ್‌ಗಳನ್ನು ಸೇರಿಸಬಹುದು, ತೆಗೆದುಹಾಕಬಹುದು ಅಥವಾ ಮರುಸಂರಚಿಸಬಹುದು **ಇಲ್ಲದೆ
ನಿಮ್ಮ ಏಜೆಂಟ್‌ನ ಕೋಡ್ ಬದಲಾಯಿಸದೆ** — ಏಜೆಂಟ್ ಯಾವಾಗಲೂ ಅದೇ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ ಸಂಪರ್ಕಿಸುತ್ತದೆ.

Toolbox ನಾಲ್ಕು ಸ್ತಂಭಗಳ ಮೂಲಕ ಟೂಲ್‌ಗಳ ಜೀವನಚಕ್ರವನ್ನು ನಿರ್ವಹಿಸುತ್ತದೆ; **ನಿರ್ಮಾಣ** ಮತ್ತು **ಬಳಕೆ** ಪ್ರಸ್ತುತ ಲಭ್ಯವಿವೆ
:

| ಸ್ತಂಭ | ಸ್ಥಿತಿ | ಇದು ಸಾಧ್ಯವಾಗಿಸುವುದು |
|--------|--------|-----------------|
| **ನಿರ್ಮಾಣ** | ಇಂದು ಲಭ್ಯವಿದೆ | ಟೂಲ್‌ಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ, ದೃಢೀಕರಣವನ್ನು ಕೇಂದ್ರೀಯವಾಗಿ ಸಂರಚಿಸಿ, ಯಾವುದೇ ತಂಡ ಬಳಸಬಹುದಾದ ಮರುಬಳಕೆಯ Toolbox ಅನ್ನು ಪ್ರಕಟಿಸಿ. |
| **ಬಳಕೆ** | ಇಂದು ಲಭ್ಯವಿದೆ | Toolboxನಲ್ಲಿರುವ ಎಲ್ಲ ಟೂಲ್‌ಗಳನ್ನು ಕ್ರಿಯಾತ್ಮಕವಾಗಿ ಪತ್ತೆಹಚ್ಚಿ ಬಳಸಲು ಯಾವುದೇ ಏಜೆಂಟ್ ಅನ್ನು ಒಂದೇ MCP-ಹೊಂದಾಣಿಕೆಯ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ ಸಂಪರ್ಕಿಸಿ. |

ಬಳಕೆಯ ಮೇಲ್ಮೈ **ಮುಕ್ತವಾಗಿದೆ**: ಯಾವುದೇ MCP-ಹೊಂದಾಣಿಕೆಯ ರನ್‌ಟೈಮ್ ಅಥವಾ ಕ್ಲೈಂಟ್ Toolbox ಅನ್ನು ಬಳಸಬಹುದು —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ಅಥವಾ
ಕಸ್ಟಮ್ ಕೋಡ್.

### Toolbox ಒಳಗೊಂಡಿರಬಹುದಾದ ಟೂಲ್‌ಗಳ ವಿಧಗಳು

ವೆಬ್ ಹುಡುಕಾಟ · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **ಏಜೆಂಟ್‌ನಿಂದ ಏಜೆಂಟ್‌ಗೆ
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill ಉಲ್ಲೇಖಗಳು; ಜೊತೆಗೆ
**ರಕ್ಷಾಕವಚ (RAI) ನೀತಿ** Toolbox ಮಟ್ಟದಲ್ಲಿ ಅನ್ವಯಿಸಲಾಗುತ್ತದೆ.

> **ಸಲಹೆ:** ಸೇರಿಸಿ `description` ಗೆ **ಪ್ರತಿಯೊಂದು** ಟೂಲ್, ಆಗ ಮಾದರಿ ಸರಿಯಾದದನ್ನು ಆಯ್ಕೆಮಾಡಬಹುದು. Toolboxನಲ್ಲಿ
> ಗರಿಷ್ಠ **ಪ್ರತಿ ವಿಧಕ್ಕೆ ಹೆಸರಿಲ್ಲದ ಒಂದೇ ಟೂಲ್ ಇರಬಹುದು** — ಅದೇ ವಿಧದ ಪ್ರತಿಯೊಂದು ಹೆಚ್ಚುವರಿ ಉದಾಹರಣೆಗೆ
> ವಿಶಿಷ್ಟ `name`ಹೆಸರನ್ನು ನೀಡಿ; ಇಲ್ಲದಿದ್ದರೆ ನಿಮಗೆ `invalid_payload` ದೋಷ ಬರುತ್ತದೆ.

---

## 3. Toolbox ನಿರ್ಮಿಸಿ

Toolboxಗಳನ್ನು Foundry SDKಗಳ ಮೂಲಕ ನಿರ್ವಹಿಸಲಾಗುತ್ತದೆ (Python/.NET/JavaScript), REST API ಮೂಲಕ, `azd`ಮತ್ತು
**VS Code ಗಾಗಿ Microsoft Foundry Toolkit**. ಇಲ್ಲಿದೆ Python (`azure-ai-projects`) ಮಾದರಿ:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

ನೀವು ಏನು **ಮಾಡುವುದಿಲ್ಲ** ಎಂಬುದನ್ನು ಗಮನಿಸಿ: ಏಜೆಂಟ್‌ನಲ್ಲಿ ರಹಸ್ಯಗಳಿಲ್ಲ. ರುಜುವಾತುಗಳನ್ನು Foundry
**ಸಂಪರ್ಕದಲ್ಲಿ** (`project_connection_id`) ಇರಿಸಲಾಗುತ್ತದೆ ಮತ್ತು ಕರೆ ಮಾಡುವ ಸಮಯದಲ್ಲಿ ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಸೇರಿಸುತ್ತದೆ.

> **ಪೂರ್ವವೀಕ್ಷಣೆ ಸೂಚನೆ.** Toolbox **ನಿರ್ವಹಣೆ** (ಆವೃತ್ತಿಗಳನ್ನು ರಚಿಸುವುದು/ಮತ್ತು ನವೀಕರಿಸುವುದು) ಪೂರ್ವವೀಕ್ಷಣೆ ಸಾಮರ್ಥ್ಯವಾಗಿದೆ.
> ಮೇಲಿನ `project.toolboxes.*` ಕಾರ್ಯಾಚರಣೆಗಳು ಪೂರ್ವವೀಕ್ಷಣೆ SDK ನಿರ್ಮಾಣಗಳಲ್ಲಿ, REST API ಮೂಲಕ, `azd`,
> ಮತ್ತು **VS Code ಗಾಗಿ Foundry Toolkitನಲ್ಲಿ** ಲಭ್ಯವಿವೆ — ಆದರೆ ಅವು **ಇಲ್ಲ** ಈ ಕೋರ್ಸ್‌ನ ಇತರ ಭಾಗಗಳಲ್ಲಿ ಬಳಸಿರುವ ಸ್ಥಿರಗೊಳಿಸಿದ `azure-ai-projects` SDKಯಲ್ಲಿ.
> ಮೇಲಿನ ಕೋಡ್ ತುಣುಕನ್ನು Build ಹಂತದ ಮಾದರಿಯಾಗಿ ಪರಿಗಣಿಸಿ;
> ಕ್ಲಿಕ್‌ಗಳ ಮೂಲಕ ಮಾಡುವ ವಿಧಾನಕ್ಕಾಗಿ, Toolbox ಅನ್ನು **Foundry ಪೋರ್ಟಲ್‌ನಲ್ಲಿ** ಅಥವಾ **Foundry Toolkitನಲ್ಲಿ**. ರಚಿಸಿ.
> **ಕೆಳಗಿನ** Consume ಹಂತವು ಇಂದು ಕೋರ್ಸ್‌ನ ಸ್ಥಿರಗೊಳಿಸಿದ SDKಯೊಂದಿಗೆ ಕೆಲಸ ಮಾಡುತ್ತದೆ.

---

## 4. ನಿಮ್ಮ ಏಜೆಂಟ್‌ನಿಂದ Toolbox ಬಳಸಿ

Toolbox ಒಂದು **MCP ಎಂಡ್‌ಪಾಯಿಂಟ್ ಅನ್ನು ಒದಗಿಸುತ್ತದೆ**. ಎರಡು ಮಾದರಿಗಳಿವೆ:

| ಪಾತ್ರ | ಎಂಡ್‌ಪಾಯಿಂಟ್ | ಯಾವಾಗ ಬಳಸಬೇಕು |
|------|----------|-------------|
| **Toolbox ಗ್ರಾಹಕ** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ಏಜೆಂಟ್‌ಗಳನ್ನು ಸಂಪರ್ಕಿಸಿ. ಯಾವಾಗಲೂ **ಪೂರ್ವನಿಯೋಜಿತ ಆವೃತ್ತಿಯನ್ನು**. |
| **Toolbox ಡೆವಲಪರ್** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ಪ್ರಚಾರ ಮಾಡುವ ಮೊದಲು ನಿರ್ದಿಷ್ಟ ಆವೃತ್ತಿಯನ್ನು ಪರೀಕ್ಷಿಸಿ. |

> **ಏಜೆಂಟ್‌ಗಳನ್ನು *ಗ್ರಾಹಕ* ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ ಸಂಪರ್ಕಿಸಿ.** ಇದು ಯಾವಾಗಲೂ ಪೂರ್ವನಿಯೋಜಿತ ಆವೃತ್ತಿಯನ್ನು ಒದಗಿಸುವುದರಿಂದ, ನೀವು
> ಹೊಸ ಆವೃತ್ತಿಗಳನ್ನು ಪ್ರಚಾರ ಮಾಡಬಹುದು **ಏಜೆಂಟ್ ಕೋಡ್ ಬದಲಾಯಿಸದೆ ಅಥವಾ ಮರುನಿಯೋಜಿಸದೆ**.

### Microsoft Agent Framework ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನೊಂದಿಗೆ ಏಕೀಕರಿಸುವುದು

ಪಾಠ 4ರ ಏಜೆಂಟ್‌ನಲ್ಲಿ ಒಂದೇ ಕೋಡ್‌ನಲ್ಲೇ ನೇರವಾಗಿ ಸೇರಿಸಲಾದ MCP ಟೂಲ್ ಇತ್ತು ಎಂಬುದನ್ನು ನೆನಪಿಸಿಕೊಳ್ಳಿ; ಅದು `client.get_mcp_tool(...)`ಇದರೊಂದಿಗೆ. ಆದರೆ
Toolboxನಲ್ಲಿ, ಬದಲಿಗೆ ನೀವು ನಿರ್ದೇಶಿಸುವುದು **ಒಂದೇ** `MCPStreamableHTTPTool` ಟೂಲ್ ಅನ್ನು Toolbox ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ — ಆಗ ಏಜೆಂಟ್
ಪಡೆಯುತ್ತದೆ **ಪ್ರತಿಯೊಂದು** Toolboxನಲ್ಲಿರುವ ಟೂಲ್ ಅನ್ನು, ಕೇಂದ್ರೀಯವಾಗಿ ಆಡಳಿತಕ್ಕೊಳಪಟ್ಟ ರೀತಿಯಲ್ಲಿ:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

ಅನುಗುಣವಾದ `.env` (ಸೂಚನೆ: ಒಂದು **ಪ್ರಸ್ತುತ** ಮಾದರಿಯನ್ನು ಬಳಸಿ; ಉದಾಹರಣೆಗೆ `gpt-5.1`, **ಬಳಸಬೇಡಿ** ನಿವೃತ್ತಿಗೊಳಿಸಿದದನ್ನು
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **ಮೊದಲು ಪರಿಶೀಲಿಸಿ.** ಸಂಪೂರ್ಣ ಏಜೆಂಟ್‌ಗೆ ಜೋಡಿಸುವ ಮೊದಲು, MCP ಕ್ಲೈಂಟ್ SDK ಅನ್ನು ಸಂಪರ್ಕಿಸಿ (`pip install mcp`) ಗೆ
> ಆವೃತ್ತಿ-ನಿರ್ದಿಷ್ಟ **ಎಂಡ್‌ಪಾಯಿಂಟ್ ಮತ್ತು ಟೂಲ್‌ಗಳು ನಿರೀಕ್ಷಿಸಿದಂತೆ ಲೋಡ್ ಆಗುತ್ತವೆಯೇ ಎಂದು ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಲು ಅವುಗಳ ಪಟ್ಟಿಯನ್ನು ನೋಡಿ.** ನಿರ್ದಿಷ್ಟ

### Consume ಮಾದರಿಯನ್ನು ರನ್ ಮಾಡಿ

ಈ ಪಾಠದಲ್ಲಿ ಬಳಕೆಯ ಭಾಗದ ರನ್ ಮಾಡಬಹುದಾದ ಮಾದರಿ ಇದೆ, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). ಇದು ಬಳಸುವುದು
ಅದೇ `FoundryChatClient.get_mcp_tool(...)` ಪಾಠ 2ರಲ್ಲಿ ನೀವು ಕಲಿತ ಮಾದರಿಯನ್ನು; ಆದರೆ ಒಂದೇ
MCP ಟೂಲ್ ಅನ್ನು ನಿಮ್ಮ **Toolbox** ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ ನಿರ್ದೇಶಿಸುತ್ತದೆ — ಹೀಗಾಗಿ ಏಜೆಂಟ್ Toolboxನಲ್ಲಿರುವ ಪ್ರತಿಯೊಂದು ನಿಯಂತ್ರಿತ ಟೂಲ್ ಅನ್ನು ಪಡೆಯುತ್ತದೆ:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

ಮುದ್ರಿತ `http://localhost:8096` URL ತೆರೆಯಿರಿ ಮತ್ತು ನಿಮ್ಮ
Toolboxನಲ್ಲಿರುವ ಟೂಲ್‌ಗಳಲ್ಲಿ ಒಂದನ್ನು ಬಳಸುವ ಪ್ರಶ್ನೆ ಕೇಳಿ. Toolboxಗೆ ಟೂಲ್ ಸೇರಿಸಿ ಅಥವಾ ನವೀಕರಿಸಿ, ಮತ್ತೆ ಕೇಳಿ — **ಈ
ಕೋಡ್** ಬದಲಾಯಿಸದೆ — ಕೇಂದ್ರೀಯ ಆಡಳಿತ ಮತ್ತು ಆವೃತ್ತಿ ನಿರ್ವಹಣೆ ಕಾರ್ಯನಿರ್ವಹಿಸುವುದನ್ನು ನೋಡಿ.

---

## 5. ಆವೃತ್ತಿ ನಿರ್ವಹಣೆ: ಟೂಲ್ ಬದಲಾವಣೆಗಳನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ಬಿಡುಗಡೆ ಮಾಡಿ

Toolbox ಆವೃತ್ತಿ ನಿರ್ವಹಣೆಯು ಬದಲಾವಣೆಗಳು ಯಾವಾಗ ಜಾರಿಗೆ ಬರಬೇಕು ಎಂಬುದರ ಮೇಲೆ ನಿಮಗೆ ಸ್ಪಷ್ಟ ನಿಯಂತ್ರಣ ನೀಡುತ್ತದೆ:

1. **ರಚಿಸಿ** ನವೀಕರಿಸಿದ ಟೂಲ್‌ಗಳ ಗುಂಪಿನೊಂದಿಗೆ Toolboxನ ಹೊಸ ಆವೃತ್ತಿಯನ್ನು.
2. **ಪರೀಕ್ಷಿಸಿ** ಅದನ್ನು ಆವೃತ್ತಿ-ನಿರ್ದಿಷ್ಟ (ಡೆವಲಪರ್) ಎಂಡ್‌ಪಾಯಿಂಟ್‌ನಲ್ಲಿ.
3. **ಪ್ರಚಾರ ಮಾಡಿ** ಅದನ್ನು `default_version` ಸಿದ್ಧರಾದಾಗ.

ಗೆ ನಿರ್ದೇಶಿಸಲಾದ ಪ್ರತಿಯೊಂದು ಏಜೆಂಟ್ **ಗ್ರಾಹಕ** ಎಂಡ್‌ಪಾಯಿಂಟ್, ಪ್ರಚಾರಗೊಂಡ ಆವೃತ್ತಿಯನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಪಡೆಯುತ್ತದೆ — **ಯಾವುದೇ
ಕೋಡ್ ಬದಲಾವಣೆಗಳಿಲ್ಲ, ಮರುನಿಯೋಜನೆಯಿಲ್ಲ**. (ನೀವು ರಚಿಸುವ ಮೊದಲ ಆವೃತ್ತಿಯೇ ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಪೂರ್ವನಿಯೋಜಿತ ಆವೃತ್ತಿಯಾಗುತ್ತದೆ.)

ಇದು ಬ್ಲೂ-ಗ್ರೀನ್ ನಿಯೋಜನೆಗೆ ಸಮಾನವಾದ ಟೂಲ್-ಆಡಳಿತ ವಿಧಾನವಾಗಿದೆ:/ಬದಲಾವಣೆಯನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿ ಪರಿಶೀಲಿಸಿ,
ನಂತರ ಎಲ್ಲ ಗ್ರಾಹಕರಿಗೂ ಒಂದೇ ಬಾರಿ ಪೂರ್ವನಿಯೋಜಿತ ಆವೃತ್ತಿಯನ್ನು ಬದಲಾಯಿಸಿ.

---

## 6. ಆಡಳಿತ: Toolbox ನಿಯಂತ್ರಣವನ್ನು ಹೇಗೆ ಸುಧಾರಿಸುತ್ತದೆ

Toolbox **ಪೂರ್ವನಿಯೋಜಿತವಾಗಿಯೇ ಆಡಳಿತಕ್ಕೊಳಪಟ್ಟಿದೆ**. ನೀವು ತಿಳಿದಿರಬೇಕಾದ ಆಡಳಿತ ನಿಯಂತ್ರಣಗಳು:

- **RBAC.** ಪ್ರತಿ ಗುರುತಿಗೂ ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ **Foundry User** ಪಾತ್ರವನ್ನು ನೀಡಿ: Toolbox ಆವೃತ್ತಿಗಳನ್ನು ನಿರ್ವಹಿಸುವ **ಡೆವಲಪರ್** ಗೆ, ಟೂಲ್‌ಗಳನ್ನು ಕರೆಯುವ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳ
  ನಿರ್ವಹಿತ ಗುರುತಿಗೆ **ಏಜೆಂಟ್‌ನ** (ರನ್‌ಟೈಮ್‌ನಲ್ಲಿ
  ಮತ್ತು OAuth ಫ್ಲೋಗಳಿಗಾಗಿ,)ಪ್ರಾಕ್ಸಿ ಮಾಡಲಾಗುವ **ಅಂತಿಮ ಬಳಕೆದಾರರಿಗೆ** ಅವರ ಗುರುತನ್ನು ಬಳಸುವಂತೆ.
- **ಕೇಂದ್ರೀಕೃತ ರುಜುವಾತುಗಳು.** ಟೂಲ್ ರುಜುವಾತುಗಳನ್ನು Foundryಯ **ಸಂಪರ್ಕಗಳಲ್ಲಿ**, ಇಡಲಾಗುತ್ತದೆ; ಏಜೆಂಟ್ ಕೋಡ್‌ನಲ್ಲಿ
  ಅಥವಾ `.env` ಫೈಲ್‌ಗಳಲ್ಲಿ ಅಲ್ಲ. ಪ್ಲಾಟ್‌ಫಾರ್ಮ್ ಅವುಗಳನ್ನು ಸೇರಿಸುತ್ತದೆ ಮತ್ತು ರನ್‌ಟೈಮ್‌ನಲ್ಲಿ ಟೋಕನ್‌ಗಳನ್ನು ರಿಫ್ರೆಶ್ ಮಾಡುತ್ತದೆ.
- **ರಕ್ಷಾಕವಚಗಳು (RAI ನೀತಿ).** ಹೆಸರಿಸಲಾದ ಜವಾಬ್ದಾರಿಯುತ AI ನೀತಿಯನ್ನು Toolbox ಆವೃತ್ತಿಗೆ ಇದರ ಮೂಲಕ ಜೋಡಿಸಿ
  `policies.rai_config.rai_policy_name`. ಅದು ಕಾರ್ಯನಿರ್ವಹಿಸುವುದು **Toolbox ಮಟ್ಟದಲ್ಲಿ**, ಯಾವುದೇ
  ಮಾದರಿ-ಮಟ್ಟದ ವಿಷಯ ಫಿಲ್ಟರ್‌ನಿಂದ ಸ್ವತಂತ್ರವಾಗಿ, ಟೂಲ್‌ನ ಇನ್‌ಪುಟ್‌ಗಳು ಮತ್ತು ಔಟ್‌ಪುಟ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸುತ್ತಾ.
- **MCP ಅನುಮೋದನೆ.** ಪ್ರತಿ ಟೂಲ್‌ಗೆ ಪ್ರತ್ಯೇಕವಾಗಿ `require_approval` MCP ಟೂಲ್ ಕರೆಯನ್ನು ಅನುಮೋದಿಸಬೇಕೇ ಎಂಬುದನ್ನು ನಿಯಂತ್ರಿಸುತ್ತದೆ —
  ನೀವು ನೋಡಿದ ಅದೇ ಅನುಮೋದನೆ-ವರ್ಕ್‌ಫ್ಲೋ ಪರಿಕಲ್ಪನೆ [ಪಾಠ 5 §7ರಲ್ಲಿ](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **ಖಾಸಗಿ ನೆಟ್‌ವರ್ಕಿಂಗ್.** ಒಳಗೊಂಡಿರುವ ಎಂಟರ್‌ಪ್ರೈಸ್‌ಗಳಿಗಾಗಿ Toolbox ವರ್ಚುವಲ್ ನೆಟ್‌ವರ್ಕ್ ಸಂರಚನೆಗಳನ್ನು ಬೆಂಬಲಿಸುತ್ತದೆ; ಅವರು
  ಟ್ರಾಫಿಕ್ ಅನ್ನು ತಮ್ಮ ನೆಟ್‌ವರ್ಕ್‌ನೊಳಗೇ ಇರಿಸಿಕೊಳ್ಳುತ್ತಾರೆ.
- **ಗೋಚರತೆ.** ಟೂಲ್‌ಗಳನ್ನು ಕೇಂದ್ರೀಯವಾಗಿ ಪಟ್ಟಿಮಾಡುವುದರಿಂದ, ಕೊನೆಗೂ ನಿಮಗೆ ಯಾವುದು
  ಇದೆ ಮತ್ತು ಅದನ್ನು ಯಾರು ಬಳಸುತ್ತಿದ್ದಾರೆ ಎಂಬ ಪಟ್ಟಿಯನ್ನು ಪಡೆಯಬಹುದು.

---

## ಪ್ರಾಯೋಗಿಕ ಅಭ್ಯಾಸಗಳು

1. **ಪಾಠ 4 ಅನ್ನು ಮರುಸಂರಚಿಸಿ.** ಪಾಠ 4ರ ಏಜೆಂಟ್ Microsoft Learn MCP ಟೂಲ್ ಅನ್ನು ಕೋಡ್‌ನಲ್ಲೇ ನೇರವಾಗಿ ಸೇರಿಸಿದೆ. ಆ ಟೂಲ್ ಅನ್ನು
   ಒಂದು Toolboxಗೆ ವರ್ಗಾಯಿಸಿ, `agent-tools` ಅದನ್ನು Toolbox ಗ್ರಾಹಕ `main.py` ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗೆ ಮರುನಿರ್ದೇಶಿಸುವ ವಿಧಾನವನ್ನು ರೂಪಿಸಿ. ಏನು ಬದಲಾಗುತ್ತದೆ
   ? ಅಲ್ಲಿ ಇನ್ನು ಮುಂದೆ ಯಾವುದು `main.py`ಇರುವುದಿಲ್ಲ?
2. **ಆವೃತ್ತಿ ಹೆಚ್ಚಳವನ್ನು ವಿನ್ಯಾಸಗೊಳಿಸಿ.** ನೀವು ಐದು ಏಜೆಂಟ್‌ಗಳು ಬಳಸುತ್ತಿರುವ ಲೈವ್ Toolboxಗೆ ವೆಬ್ ಹುಡುಕಾಟದ ಟೂಲ್ ಸೇರಿಸಬೇಕಿದೆ. ರಚಿಸಿ → ಪರೀಕ್ಷಿಸಿ → ಪ್ರಚಾರ ಮಾಡಿ ಎಂಬ ಕ್ರಮವನ್ನು ವಿವರಿಸಿ; ಐದು ಏಜೆಂಟ್‌ಗಳಲ್ಲಿ ಯಾವುದನ್ನೂ
   ಏಕೆ
   ಮರುನಿಯೋಜಿಸುವ ಅಗತ್ಯವಿಲ್ಲ ಎಂಬುದನ್ನೂ ವಿವರಿಸಿ.
3. **ದೃಢೀಕರಣ ಗುರುತುಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ.** OAuth-ಆಧಾರಿತ MCP ಟೂಲ್‌ಗೆ
   Toolbox ಮೂಲಕ ಕರೆ ಮಾಡುವ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಾಗಿ, ಯಾವ ಗುರುತುಗಳಿಗೆ **Foundry User** ಪಾತ್ರದ ಅಗತ್ಯವಿದೆ ಮತ್ತು ಏಕೆ ಎಂಬುದನ್ನು ಪಟ್ಟಿ ಮಾಡಿ.
4. **ರಕ್ಷಾಕವಚದ ಸ್ಥಾನ.** ಮಾದರಿ-ಮಟ್ಟದ ವಿಷಯ ಫಿಲ್ಟರ್ ಮತ್ತು
   Toolbox ರಕ್ಷಾಕವಚದ ನಡುವಿನ ವ್ಯತ್ಯಾಸವನ್ನು ವಿವರಿಸಿ; ನಿರ್ದಿಷ್ಟವಾಗಿ Toolbox ರಕ್ಷಾಕವಚದ ಅಗತ್ಯವಿರುವ ಒಂದು ಸನ್ನಿವೇಶವನ್ನೂ ನೀಡಿ.

---

## ಸಂಪನ್ಮೂಲಗಳು

- [Foundryಯಲ್ಲಿ Toolbox ರಚಿಸಿ, ಪರೀಕ್ಷಿಸಿ ಮತ್ತು ನಿಯೋಜಿಸಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ಟೂಲ್ ಕ್ಯಾಟಲಾಗ್ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry ಪೂರೈಕೆದಾರ (ಟೂಲ್‌ಗಳು)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [ರಕ್ಷಾಕವಚಗಳ ಅವಲೋಕನ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Codeನಲ್ಲಿ Foundry ಬಳಸಲು ಪ್ರಾರಂಭಿಸಿ (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**ಹಿಂದಿನದು:** [ಪಾಠ 5 — ಉತ್ಪಾದನಾ ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳು](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **ಮುಂದಿನದು:** [ಪಾಠ 7 — ಬಹು-ಏಜೆಂಟ್‌ಗಳು ಮತ್ತು A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->