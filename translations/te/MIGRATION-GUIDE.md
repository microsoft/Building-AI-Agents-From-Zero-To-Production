# మైగ్రేషన్ గైడ్ — Microsoft Foundry Agent Framework (జూలై 2026)

ఈ మార్గదర్శి, కోర్సు నమూనాలు మొదట ఆధారపడి రూపొందించబడిన SDK ఉపరితలాన్ని
దీనిలో ఉపయోగించే Microsoft Agent Framework ప్యాకేజీలకు **జూలై 2026 మైగ్రేషన్**. ప్రతి మ్యాపింగ్ మరియు
క్రింద ఉన్న సిగ్నేచర్ ఆ సమయంలో ఇన్‌స్టాల్ చేసిన ప్యాకేజీలను పరిశీలించడం ద్వారా ధృవీకరించబడింది
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **ప్రస్తుత API సూచిక కాకుండా SDK స్నాప్‌షాట్.** రూట్ `requirements.txt` ఇప్పుడు మరింత కొత్త
> ఈ నమోదైన మైగ్రేషన్‌లోని వాటికంటే ప్యాకేజీ సంస్కరణలను ఎంచుకుంటుంది. కోర్సు వాతావరణం కోసం దీన్ని ఉపయోగించండి, అలాగే సంప్రదించండి
> ఈ [ప్రస్తుత Foundry ఇంటిగ్రేషన్ సూచిక](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> మరియు [మోడల్ ప్రొవైడర్ సూచిక](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK కాల్‌లను నవీకరించే ముందు. క్రింద ఉన్న ముందు/తర్వాతి కోడ్ భాగాలు చారిత్రక మైగ్రేషన్ ఉదాహరణలు.

ప్రస్తుత కోర్సు కోసం, కాంపోనెంట్ ప్యాకేజీలను ఇన్‌స్టాల్ చేయండి [requirements.txt](../../requirements.txt).
ముఖ్యంగా, క్రింది పట్టికలోని పాత `client.get_toolbox()` కాల్‌ను కొత్త విధానానికి మార్చకండి:
దానికి బదులుగా ఉపయోగించండి [నడపగలిగే Toolbox వినియోగదారు](../../lesson-6-toolbox/toolbox_agent.py).
స్థానిక ఫ్రేమ్‌వర్క్ ఏజెంట్లకు బదులుగా సంస్కరణలతో కూడిన ఏజెంట్ వనరుల కోసం, వీటిని పోల్చండి
[సేవ్ చేసిన ప్రాంప్ట్ మరియు నిర్వహిత హార్నెస్ ఉదాహరణలను](./lesson-2-agent-development/saved-agents/README.md)
వీటితో [హోస్ట్ చేసిన రన్‌టైమ్](./lesson-4-agentdeployment/README.md).

> **ఇది ఎందుకు ముఖ్యం:** పేరును **Microsoft Foundry**, గా మార్చడంతో క్లయింట్ ఉపరితలం మారింది
> నుంచి `agent_framework.azure` (పాత `AzureAI*` క్లాసులు) కు **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). పాత టాప్-లెవల్ హోస్ట్ చేసిన టూల్ క్లాసులు
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) తొలగించబడ్డాయి; హోస్ట్ చేసిన
> టూల్స్ ఇప్పుడు సృష్టించబడుతున్నాయి **క్లయింట్‌ నుంచి** ద్వారా `get_*_tool(...)` ఫ్యాక్టరీ మెథడ్‌లు.

---

## 1. ఇంపోర్ట్ మరియు క్లయింట్ మ్యాపింగ్

| పాతది (కోర్సు నమూనాలు) | కొత్తది (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → తిరిగి ఇస్తుంది `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (క్లయింట్ వైపు MCP) | మార్పులేదు — ఇంకా కూడా `from agent_framework import MCPStreamableHTTPTool` |

**క్రెడెన్షియల్ పరామితి పేరు మార్చబడింది:** పాత క్లయింట్లు తీసుకునేవి `async_credential=...`;
`FoundryChatClient` తీసుకుంటుంది `credential=...`.

---

## 2. ధృవీకరించిన సిగ్నేచర్‌లు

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

## 3. ముందు / తర్వాత — హోస్ట్ చేసిన MCP టూల్‌తో ఒకే ఏజెంట్

**ముందు** (`azure-learning-agent.py`):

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

**తర్వాత** (Microsoft Foundry):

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

## 4. ముందు / తర్వాత — హోస్ట్ చేసిన ఫైల్ సెర్చ్ (వెక్టర్ స్టోర్)

**ముందు** (`employee-search-agent.py`):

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

**తర్వాత**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. నిలిపివేయబడిన అసింక్ విధానం

**ముందు** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` నిలిపివేయబడింది. హోస్ట్ చేసిన `client.get_mcp_tool(...)`
(మాన్యువల్ కనెక్షన్ అవసరం లేదు), లేదా మీరు తప్పనిసరిగా క్లయింట్ వైపు `MCPStreamableHTTPTool`ను ఉపయోగించాల్సి వస్తే, దాన్ని
లో `asyncio.run(...)` లేదా ఒక `async with` కాంటెక్స్ట్‌లో చుట్టండి.

---

## 6. మైగ్రేషన్ సమయంలో ఉన్న అధునాతన ఉపరితలాలు

| సామర్థ్యం | ఇంపోర్ట్ |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **పరిశీలన / మూల్యాంకనం** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **హోస్ట్ చేసిన ఏజెంట్ రన్‌టైమ్** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **గమనిక.** పై జూలై 2026 ప్యాకేజీలతో ఈ కోడ్ భాగాల ఇంపోర్ట్‌లు, సిగ్నేచర్‌లు ధృవీకరించబడ్డాయి.
> ఎండ్-టు-ఎండ్ అమలుకు అదనంగా Microsoft Foundry ప్రాజెక్ట్, డిప్లాయ్ చేసిన చాట్
> మోడల్, మరియు (ఫైల్ సెర్చ్ కోసం) నింపిన వెక్టర్ స్టోర్ అవసరం.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**అస్వీకరణ**:
ఈ పత్రం AI అనువాద సేవ [Co-op Translator](https://github.com/Azure/co-op-translator) ఉపయోగించి అనువదించబడింది. మేము ఖచ్చితత్వానికి ప్రయత్నిస్తున్నప్పటికీ, ఆటోమేటెడ్ అనువాదాలు తప్పులు లేదా అసమగ్రతలను కలిగి ఉండవచ్చు. దాని స్వదేశ భాషలో ఉన్న అసలు పత్రాన్ని అధికారం కలిగిన మూలంగా పరిగణించాలి. కీలకమైన సమాచారం కోసం, ప్రొఫెషనల్ మానవ అనువాదాన్ని సిఫారసు చేస్తాము. ఈ అనువాదం ఉపయోగం వల్ల కలిగే ఏవైనా అపార్థాలు లేదా తప్పుదారులు కోసం మేము బాధ్యత వహించము.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->