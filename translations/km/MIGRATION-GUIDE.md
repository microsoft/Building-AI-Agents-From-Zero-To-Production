# មគ្គុទ្ទេសក៍ផ្ទេរ — Microsoft Foundry Agent Framework (ខែកក្កដា ឆ្នាំ ២០២៦)

មគ្គុទ្ទេសក៍នេះផ្គូផ្គងផ្ទៃ SDK ដែលគំរូក្នុងវគ្គសិក្សាត្រូវបានសរសេរដំបូង ដោយផ្អែកលើ
ទៅនឹងកញ្ចប់ Microsoft Agent Framework ដែលប្រើសម្រាប់ **ការផ្ទេរនៅខែកក្កដា ឆ្នាំ ២០២៦**. រាល់ការផ្គូផ្គង និង
ហត្ថលេខាខាងក្រោមត្រូវបានផ្ទៀងផ្ទាត់នៅពេលនោះ ដោយពិនិត្យកញ្ចប់ដែលបានដំឡើង
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **រូបថតស្ថានភាព SDK មិនមែនជាឯកសារយោង API បច្ចុប្បន្នទេ.** ឯកសារដើម `requirements.txt` ឥឡូវនេះជ្រើសរើសកំណែ
> កញ្ចប់ថ្មីជាងកំណែដែលបានកត់ត្រាក្នុងការផ្ទេរនេះ។ ប្រើវាសម្រាប់បរិស្ថានវគ្គសិក្សា ហើយពិគ្រោះជាមួយ
> ឯកសារយោង [បច្ចុប្បន្នសម្រាប់ការរួមបញ្ចូល Foundry](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> និង [ឯកសារយោងអ្នកផ្តល់ម៉ូដែល](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> មុនពេលធ្វើបច្ចុប្បន្នភាពការហៅ SDK។ ឧទាហរណ៍កូដមុន/និងក្រោយ

សម្រាប់វគ្គសិក្សាបច្ចុប្បន្ន សូមដំឡើងកញ្ចប់សមាសធាតុនៅក្នុង [requirements.txt](../../requirements.txt).
ជាពិសេស កុំផ្ទេរ `client.get_toolbox()` ការហៅចាស់ពីតារាងខាងក្រោម៖
សូមប្រើ [អ្នកប្រើប្រាស់ Toolbox ដែលអាចដំណើរការបាន](../../lesson-6-toolbox/toolbox_agent.py).
សម្រាប់ធនធានភ្នាក់ងារដែលមានកំណែ ជំនួសឱ្យភ្នាក់ងារក្របខណ្ឌមូលដ្ឋាន សូមប្រៀបធៀប
[ឧទាហរណ៍ prompt ដែលបានរក្សាទុក និង harness ដែលគ្រប់គ្រង](./lesson-2-agent-development/saved-agents/README.md)
ជាមួយ [runtime ដែលបង្ហោះ](./lesson-4-agentdeployment/README.md).

> **ហេតុអ្វីបានជាវាសំខាន់:** ក្រោយការប្តូរម៉ាកទៅជា **Microsoft Foundry**, ផ្ទៃ client បានផ្លាស់ប្តូរ
> ពី `agent_framework.azure` (ចាស់ `AzureAI*` ថ្នាក់) ទៅកាន់ **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)។ ថ្នាក់ hosted-tool កម្រិតកំពូលចាស់
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) ត្រូវបានដកចេញ; hosted
> tools ឥឡូវនេះត្រូវបានបង្កើត **ពី client** តាមរយៈ `get_*_tool(...)` method របស់ factory។

---

## ១. ការផ្គូផ្គង import និង client

| ចាស់ (គំរូក្នុងវគ្គសិក្សា) | ថ្មី (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ត្រឡប់មកវិញជា `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (MCP ខាង client) | មិនផ្លាស់ប្តូរ — នៅតែ `from agent_framework import MCPStreamableHTTPTool` |

**បានប្តូរឈ្មោះប៉ារ៉ាម៉ែត្រ Credential:** client ចាស់ទទួលយក `async_credential=...`;
`FoundryChatClient` ទទួលយក `credential=...`.

---

## ២. ហត្ថលេខាដែលបានផ្ទៀងផ្ទាត់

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

## ៣. មុន / និងក្រោយ — ភ្នាក់ងារតែមួយដែលមានឧបករណ៍ MCP ដែលបង្ហោះ

**មុន** (`azure-learning-agent.py`):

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

**ក្រោយ** (Microsoft Foundry):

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

## ៤. មុន / និងក្រោយ — ការស្វែងរកឯកសារដែលបង្ហោះ (ឃ្លាំងវ៉ិចទ័រ)

**មុន** (`employee-search-agent.py`):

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

**ក្រោយ**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ៥. លំនាំ async ដែលបានលែងប្រើ

**មុន** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` ត្រូវបានលែងប្រើ។ គួរប្រើ hosted `client.get_mcp_tool(...)`
(ដោយមិនចាំបាច់ភ្ជាប់ដោយដៃ)ឬប្រសិនបើអ្នកចាំបាច់ត្រូវប្រើផ្នែកខាង client `MCPStreamableHTTPTool`សូមរុំវា
នៅក្នុង `asyncio.run(...)` ឬបរិបទ `async with` ។

---

## ៦. ផ្ទៃកម្រិតខ្ពស់នៅពេលផ្ទេរ

| សមត្ថភាព | Import |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **ការសង្កេត / ការវាយតម្លៃ** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **runtime ភ្នាក់ងារដែលបង្ហោះ** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ចំណាំ.** ឧទាហរណ៍កូដទាំងនេះត្រូវបានផ្ទៀងផ្ទាត់ import និងហត្ថលេខា ដោយយោងតាមកញ្ចប់ខែកក្កដា ឆ្នាំ ២០២៦ ដែលបានរៀបរាប់ខាងលើ។
> ការដំណើរការពេញលេញពីដើមដល់ចប់ តម្រូវឱ្យមានគម្រោង Microsoft Foundry ម៉ូដែលជជែកដែលបានដាក់ឱ្យប្រើប្រាស់
> និង (សម្រាប់ការស្វែងរកឯកសារ) ឃ្លាំងវ៉ិចទ័រដែលមានទិន្នន័យរួចរាល់។

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->