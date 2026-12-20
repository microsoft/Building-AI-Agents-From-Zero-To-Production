# മൈഗ്രേഷൻ ഗൈഡ് — Microsoft Foundry Agent Framework (ജൂലൈ 2026)

കോഴ്‌സ് സാമ്പിളുകൾ ആദ്യം ഏത് SDK ഉപരിതലത്തെ ആശ്രയിച്ചാണ് എഴുതിയതെന്ന് ഈ ഗൈഡ് മാപ്പ് ചെയ്യുന്നു
ഇതിലേക്ക് **2026 ജൂലൈയിലെ മൈഗ്രേഷൻ**. ഓരോ മാപ്പിംഗും
താഴെയുള്ള സിഗ്നേച്ചറുകളും അന്ന് ഇൻസ്റ്റാൾ ചെയ്ത പാക്കേജുകൾ പരിശോധിച്ചാണ് സ്ഥിരീകരിച്ചത്
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK സ്നാപ്ഷോട്ട്; നിലവിലെ API റഫറൻസ് അല്ല.** റൂട്ട് `requirements.txt` ഇപ്പോൾ പുതിയ
> പാക്കേജ് പതിപ്പുകളാണ് തിരഞ്ഞെടുക്കുന്നത്; ഈ രേഖപ്പെടുത്തിയ മൈഗ്രേഷൻ കോഴ്‌സ് പരിതസ്ഥിതിക്കായി ഉപയോഗിക്കുക, കൂടാതെ
> എന്നിവ പരിശോധിക്കുക [നിലവിലെ Foundry ഇന്റഗ്രേഷൻ റഫറൻസ്](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> കൂടാതെ [മോഡൽ-പ്രൊവൈഡർ റഫറൻസ്](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK കോളുകൾ അപ്‌ഡേറ്റ് ചെയ്യുന്നതിനുമുമ്പ്. താഴെയുള്ള പഴയ/പുതിയ കോഡ് സ്നിപ്പെറ്റുകൾ ചരിത്രപരമായ മൈഗ്രേഷൻ ഉദാഹരണങ്ങളാണ്.

നിലവിലെ കോഴ്‌സിനായി, ഘടക പാക്കേജുകൾ [requirements.txt](../../requirements.txt).
പ്രത്യേകിച്ച്, പഴയ `client.get_toolbox()` താഴെയുള്ള പട്ടികയിലെ കോളിലേക്ക് മാറ്റരുത്:
പകരം [പ്രവർത്തിപ്പിക്കാവുന്ന Toolbox ഉപഭോക്താവ്](../../lesson-6-toolbox/toolbox_agent.py).
പ്രാദേശിക ഫ്രെയിംവർക്ക് ഏജന്റുകൾക്കുപകരം പതിപ്പുകളുള്ള ഏജന്റ് റിസോഴ്‌സുകൾക്കായി, ഇവ താരതമ്യം ചെയ്യുക
[സംരക്ഷിച്ച പ്രോംപ്റ്റിന്റെയും നിയന്ത്രിത ഹാർനെസിന്റെയും ഉദാഹരണങ്ങൾ](./lesson-2-agent-development/saved-agents/README.md)
ഇതുമായി [ഹോസ്റ്റുചെയ്ത റൺടൈം](./lesson-4-agentdeployment/README.md).

> **ഇത് പ്രധാനമാകുന്നതെന്തുകൊണ്ട്:** പേര് മാറ്റി **Microsoft Foundry**, ക്ലയന്റ് ഉപരിതലം മാറി
> ഇതിൽ നിന്ന് `agent_framework.azure` (പഴയ `AzureAI*` ക്ലാസുകളിൽ) ഇതിലേക്ക് **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). പഴയ ടോപ്പ്-ലെവൽ ഹോസ്റ്റുചെയ്ത-ടൂൾ ക്ലാസുകൾ
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) നീക്കം ചെയ്തു; ഹോസ്റ്റുചെയ്ത
> ടൂളുകൾ ഇപ്പോൾ സൃഷ്ടിക്കുന്നത് **ക്ലയന്റിൽ നിന്ന്** ഫാക്ടറി രീതികൾ `get_*_tool(...)` വഴിയാണ്.

---

## 1. ഇംപോർട്ടും ക്ലയന്റ് മാപ്പിംഗും

| പഴയത് (കോഴ്‌സ് സാമ്പിളുകൾ) | പുതിയത് (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → നൽകുന്നു `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (ക്ലയന്റ്-സൈഡ് MCP) | മാറ്റമില്ല — ഇപ്പോഴും `from agent_framework import MCPStreamableHTTPTool` |

**ക്രെഡൻഷ്യൽ പാരാമീറ്ററിന്റെ പേര് മാറ്റി:** പഴയ ക്ലയന്റുകളിൽ ഉണ്ടായിരുന്നത് `async_credential=...`;
`FoundryChatClient` ഇപ്പോൾ സ്വീകരിക്കുന്നത് `credential=...`.

---

## 2. സ്ഥിരീകരിച്ച സിഗ്നേച്ചറുകൾ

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

## 3. മുമ്പ് / ശേഷം — ഹോസ്റ്റുചെയ്ത MCP ടൂളുള്ള ഒറ്റ ഏജന്റ്

**മുമ്പ്** (`azure-learning-agent.py`):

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

**ശേഷം** (Microsoft Foundry):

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

## 4. മുമ്പ് / ശേഷം — ഹോസ്റ്റുചെയ്ത ഫയൽ തിരയൽ (വെക്ടർ സ്റ്റോർ)

**മുമ്പ്** (`employee-search-agent.py`):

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

**ശേഷം**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. ഒഴിവാക്കേണ്ട അസിങ്ക്രണസ് പാറ്റേൺ

**മുമ്പ്** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ഒഴിവാക്കേണ്ടതാണ്. ഹോസ്റ്റുചെയ്ത `client.get_mcp_tool(...)`
(സ്വമേധയാ കണക്റ്റ് ചെയ്യേണ്ടതില്ല), അല്ലെങ്കിൽ ക്ലയന്റ്-സൈഡ് `MCPStreamableHTTPTool`തന്നെ ഉപയോഗിക്കേണ്ടിവന്നാൽ, അത് പൊതിയുക
ഇതിൽ `asyncio.run(...)` അല്ലെങ്കിൽ `async with` സന്ദർഭം.

---

## 6. മൈഗ്രേഷൻ സമയത്തെ വിപുലമായ ഉപരിതലങ്ങൾ

| ശേഷി | ഇംപോർട്ട് |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **നിരീക്ഷണക്ഷമത / മൂല്യനിർണയം** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **ഹോസ്റ്റുചെയ്ത ഏജന്റ് റൺടൈം** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **കുറിപ്പ്.** മുകളിലെ 2026 ജൂലൈ പാക്കേജുകൾക്കെതിരെ ഈ സ്നിപ്പെറ്റുകളുടെ ഇംപോർട്ടുകളും സിഗ്നേച്ചറുകളും പരിശോധിച്ച് സ്ഥിരീകരിച്ചതാണ്.
> ആരംഭം മുതൽ അവസാനം വരെയുള്ള പ്രവർത്തനത്തിന് Microsoft Foundry പ്രോജക്റ്റും വിന്യസിച്ച ചാറ്റ്
> മോഡലും ആവശ്യമാണ്; കൂടാതെ (ഫയൽ തിരയലിനായി) ഡാറ്റ നിറച്ച വെക്ടർ സ്റ്റോറും വേണം.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**അറിയിപ്പ്**:
ഈ രേഖ AI പരിഭാഷാ സേവനം [Co-op Translator](https://github.com/Azure/co-op-translator) ഉപയോഗിച്ച് പരിഭാഷപ്പെടുത്തിയതാണ്. ഞങ്ങൾ കൃത്യതയ്ക്കായി ശ്രമിക്കുന്നുവെങ്കിലും, ഓട്ടോമേറ്റഡ് പരിഭാഷകളിൽ പിഴവുകൾ അല്ലെങ്കിൽ തെറ്റായ വിവരങ്ങൾ ഉണ്ടാകാൻ സാധ്യതയുണ്ട്. അതിന്റെ സ്വാഭാവിക ഭാഷയിലുള്ള അസൽ രേഖയാണ് പ്രാമാണികമായ ഉറവിടമായി പരിഗണിക്കേണ്ടത്. നിർണായകമായ വിവരങ്ങൾക്ക്, പ്രൊഫഷണൽ മനുഷ്യ പരിഭാഷ ശുപാർശ ചെയ്യുന്നു. ഈ പരിഭാഷ ഉപയോഗിച്ച് ഉണ്ടാകുന്ന തെറ്റിദ്ധാരണകൾ അല്ലെങ്കിൽ തെറ്റായ വ്യാഖ്യാനങ്ങൾക്കായി ഞങ്ങൾ ഉത്തരവാദികളല്ല.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->