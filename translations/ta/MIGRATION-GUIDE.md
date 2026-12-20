# இடம்பெயர்வு வழிகாட்டி — Microsoft Foundry Agent Framework (ஜூலை 2026)

பாடநெறி எடுத்துக்காட்டுகள் முதலில் எழுதப்பட்ட SDK இடைமுகத்தையும்
இந்த **ஜூலை 2026 இடம்பெயர்வுக்குப்**. ஒவ்வொரு பொருத்தமும்
கீழே உள்ள கையொப்பமும், நிறுவப்பட்ட தொகுப்புகளை ஆய்வு செய்வதன் மூலம் அந்த நேரத்தில் சரிபார்க்கப்பட்டன
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK ஸ்னாப்ஷாட்; இது தற்போதைய API குறிப்பு அல்ல.** மூலத் திட்டம் `requirements.txt` இப்போது புதிய பதிப்புகளைத் தேர்ந்தெடுக்கிறது
> இந்தப் பதிவு செய்யப்பட்ட இடம்பெயர்வில் இருந்ததைவிடப் புதிய தொகுப்பு பதிப்புகள். பாடநெறிச் சூழலுக்காக இதைப் பயன்படுத்தவும்; மேலும் ஆலோசிக்கவும்
> இந்த [தற்போதைய Foundry ஒருங்கிணைப்புக் குறிப்பு](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> மற்றும் [மாதிரி வழங்குநர் குறிப்பு](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK அழைப்புகளைப் புதுப்பிக்கும் முன். கீழுள்ள முன்/பின் துணுக்குகள் வரலாற்று இடம்பெயர்வு எடுத்துக்காட்டுகள்.

தற்போதைய பாடநெறிக்காக, கூறுத் தொகுப்புகளை நிறுவவும் [requirements.txt](../../requirements.txt).
குறிப்பாக, பழைய `client.get_toolbox()` அழைப்பை கீழுள்ள அட்டவணையிலிருந்து மாற்றிப் பயன்படுத்த வேண்டாம்:
இதற்குப் பதிலாகப் பயன்படுத்தவும் [இயக்கக்கூடிய Toolbox நுகர்வியை](../../lesson-6-toolbox/toolbox_agent.py).
உள்ளூர் framework முகவர்களுக்குப் பதிலாக, பதிப்பிடப்பட்ட முகவர் வளங்களைப் பயன்படுத்தும்போது, ஒப்பிடவும்
[சேமிக்கப்பட்ட prompt மற்றும் நிர்வகிக்கப்படும் harness எடுத்துக்காட்டுகளை](./lesson-2-agent-development/saved-agents/README.md)
இதனுடன் [ஹோஸ்ட் செய்யப்பட்ட runtime](./lesson-4-agentdeployment/README.md).

> **இது ஏன் முக்கியம்:** மறுபெயரிடப்பட்டதன் மூலம் **Microsoft Foundry**, கிளையன்ட் இடைமுகம் மாறியது
> இதிலிருந்து `agent_framework.azure` (பழைய `AzureAI*` வகுப்புகளிலிருந்து) இதற்கு **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). பழைய உயர்நிலை ஹோஸ்ட் செய்யப்பட்ட கருவி வகுப்புகள்
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) நீக்கப்பட்டன; ஹோஸ்ட் செய்யப்பட்ட
> கருவிகள் இப்போது உருவாக்கப்படுகின்றன **கிளையன்டிலிருந்து** இதன் மூலம் `get_*_tool(...)` தொழிற்சாலை முறைகள்.

---

## 1. இறக்குமதி மற்றும் கிளையன்ட் பொருத்தம்

| பழையது (பாடநெறி எடுத்துக்காட்டுகள்) | புதியது (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → திருப்பித் தருவது `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (கிளையன்ட் பக்க MCP) | மாறவில்லை — இன்னும் `from agent_framework import MCPStreamableHTTPTool` |

**சான்றளிப்பு அளவுருவின் பெயர் மாற்றப்பட்டது:** பழைய கிளையன்ட்கள் பெற்றுக்கொண்டது `async_credential=...`;
`FoundryChatClient` பெற்றுக்கொள்கிறது `credential=...`.

---

## 2. சரிபார்க்கப்பட்ட கையொப்பங்கள்

```python
FoundryChatClient(
    *, project_endpoint: str | None = None,   # or set AZURE_AI_PROJECT_ENDPOINT
    project_client: AIProjectClient | None = None,
    model: str | None = None,                 # or set the model env var
    credential=None, ...
)

client.as_agent(*, id=None, name=None, description=None, instructions=None,
                tools=None, context_providers=None, middleware=None, ...) -> Agent

client.get_file_search_tool(*, vector_store_ids: list[str],
                            max_num_results: int | None = None, ...)

client.get_mcp_tool(*, name: str, url: str | None = None,
                    approval_mode: "always_require" | "never_require" | dict | None = None,
                    allowed_tools: list[str] | None = None, ...)

client.get_toolbox(name: str, *, version: str | None = None)   # Microsoft Toolbox
client.configure_azure_monitor(enable_sensitive_data: bool = False)  # Observability
```

---

## 3. முன் / பின் — ஹோஸ்ட் செய்யப்பட்ட MCP கருவியுடன் ஒரு முகவர்

**முன்** (`azure-learning-agent.py`):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework import HostedMCPTool
from agent_framework.azure import AzureAIClient

client = AzureAIClient(async_credential=AzureCliCredential())
agent = client.create_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=HostedMCPTool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

**பின்** (Microsoft Foundry):

```python
from azure.identity.aio import AzureCliCredential
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    name="LearningPathAgent",
    instructions=AGENT_INSTRUCTIONS,
    tools=client.get_mcp_tool(
        name="Microsoft Learn MCP",
        url="https://learn.microsoft.com/api/mcp",
        approval_mode="never_require",
    ),
)
```

---

## 4. முன் / பின் — ஹோஸ்ட் செய்யப்பட்ட கோப்புத் தேடல் (வெக்டர் சேமிப்பகம்)

**முன்** (`employee-search-agent.py`):

```python
from agent_framework import ChatAgent, HostedFileSearchTool, HostedVectorStoreContent
from agent_framework.azure import AzureAIAgentClient

file_search_tool = HostedFileSearchTool(
    inputs=[HostedVectorStoreContent(vector_store_id=os.environ["VECTOR_STORE_ID"])]
)
agent = ChatAgent(
    chat_client=AzureAIAgentClient(async_credential=AzureCliCredential()),
    instructions="...",
    tools=[file_search_tool],
)
```

**பின்**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. நீக்கப்பட்ட ஒத்திசையா முறை

**முன்** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` நீக்கப்பட்டு வருகிறது. ஹோஸ்ட் செய்யப்பட்டதை விரும்பிப் பயன்படுத்தவும் `client.get_mcp_tool(...)`
(கைமுறையாக இணைக்கத் தேவையில்லை)அல்லது, கிளையன்ட் பக்கத்தைப் பயன்படுத்தியே ஆக வேண்டுமெனில் `MCPStreamableHTTPTool`அதைச் சுற்றி அமைக்கவும்
ஒரு `asyncio.run(...)` அல்லது `async with` சூழலுக்குள்.

---

## 6. இடம்பெயர்வின்போதைய மேம்பட்ட இடைமுகங்கள்

| திறன் | இறக்குமதி |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **கவனிப்புத்திறன் / மதிப்பீடு** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **ஹோஸ்ட் செய்யப்பட்ட முகவர் runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **குறிப்பு.** இந்தத் துணுக்குகள் மேலே குறிப்பிடப்பட்ட ஜூலை 2026 தொகுப்புகளைக் கொண்டு இறக்குமதி மற்றும் கையொப்ப அடிப்படையில் சரிபார்க்கப்பட்டன.
> தொடக்கம் முதல் முடிவு வரையிலான செயலாக்கத்திற்கு Microsoft Foundry திட்டமும், பயன்படுத்தப்பட்ட உரையாடல்
> மாதிரியும், மேலும் (கோப்புத் தேடலுக்கு) நிரப்பப்பட்ட வெக்டர் சேமிப்பகமும் தேவை.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**மறுப்பு**:
இந்த ஆவணம் AI மொழிபெயர்ப்பு சேவை [Co-op Translator](https://github.com/Azure/co-op-translator) பயன்படுத்தி மொழிபெயர்க்கப்பட்டுள்ளது. நாங்கள் துல்லியத்திற்காக முயற்சி செய்துள்ளோம், ஆனால் தானாக செய்யப்படும் மொழிபெயர்ப்புகளில் பிழைகள் அல்லது தவறுகள் இருக்கலாம் என்பதை கவனத்தில் கொள்ளவும். அசல் ஆவணம் அதன் தாய்மொழியில் அதிகாரப்பூர்வ ஆதாரமாக கருதப்பட வேண்டும். முக்கியமான தகவல்களுக்கு, தொழில்நுட்பமான மனித மொழிபெயர்ப்பு பரிந்துரைக்கப்படுகிறது. இந்த மொழிபெயர்ப்பைப் பயன்படுத்துவதால் ஏற்படும் எந்த தவறான புரிதல்கள் அல்லது தவறான விளக்கத்திற்கும் நாங்கள் பொறுப்பில்வில்லை.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->