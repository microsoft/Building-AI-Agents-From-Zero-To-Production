# মাইগ্রেশন নির্দেশিকা — Microsoft Foundry Agent Framework (জুলাই ২০২৬)

এই নির্দেশিকায় কোর্সের নমুনাগুলো মূলত যে SDK ইন্টারফেসের ভিত্তিতে লেখা হয়েছিল, সেটিকে
রূপান্তর করা হয়েছে **বর্তমান, প্রকাশিত** Microsoft Agent Framework প্যাকেজে। প্রতিটি ম্যাপিং এবং
নিচের স্বাক্ষরগুলো ইনস্টল করা প্যাকেজগুলো পরীক্ষা করে যাচাই করা হয়েছে
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **কেন এটি গুরুত্বপূর্ণ:** নতুন নামকরণের সঙ্গে **Microsoft Foundry**, ক্লায়েন্টের ইন্টারফেসটি সরে গেছে
> থেকে `agent_framework.azure` (পুরোনো `AzureAI*` ক্লাসগুলো) তে **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`)। পুরোনো শীর্ষ-স্তরের হোস্টেড-টুল ক্লাসগুলো
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) সরিয়ে ফেলা হয়েছে; হোস্টেড
> টুলগুলো এখন তৈরি করা হয় **ক্লায়েন্ট থেকে** এর মাধ্যমে `get_*_tool(...)` ফ্যাক্টরি মেথড।

---

## ১. ইমপোর্ট ও ক্লায়েন্ট ম্যাপিং

| পুরোনো (কোর্সের নমুনা) | নতুন (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → ফেরত দেয় `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (ক্লায়েন্ট-পক্ষের MCP) | অপরিবর্তিত—এখনও `from agent_framework import MCPStreamableHTTPTool` |

**ক্রেডেনশিয়াল প্যারামিটারের নাম পরিবর্তন:** পুরোনো ক্লায়েন্টগুলোতে ছিল `async_credential=...`;
`FoundryChatClient` এতে রয়েছে `credential=...`.

---

## ২. যাচাইকৃত স্বাক্ষর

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

## ৩. আগের অবস্থা / পরের অবস্থা — হোস্টেড MCP টুলসহ একটি এজেন্ট

**আগে** (`azure-learning-agent.py`):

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

**পরে** (Microsoft Foundry):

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

## ৪. আগের অবস্থা / পরের অবস্থা — হোস্টেড ফাইল সার্চ (ভেক্টর স্টোর)

**আগে** (`employee-search-agent.py`):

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

**পরে**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ৫. অপ্রচলিত অ্যাসিঙ্ক প্যাটার্ন

**আগে** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` অপ্রচলিত। হোস্টেড `client.get_mcp_tool(...)`
(ম্যানুয়ালি সংযোগের প্রয়োজন নেই), অথবা ক্লায়েন্ট-পক্ষেরটি ব্যবহার করতেই হলে `MCPStreamableHTTPTool`, এটিকে মোড়ান
এর মধ্যে `asyncio.run(...)` অথবা একটি `async with` কনটেক্সট।

---

## ৬. এই কোর্সে এখন ব্যবহৃত উন্নত ইন্টারফেসগুলো

| সক্ষমতা | ইমপোর্ট |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **পর্যবেক্ষণযোগ্যতা / মূল্যায়ন** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **হোস্টেড-এজেন্ট রানটাইম** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **দ্রষ্টব্য.** এই স্নিপেটগুলো বর্তমান প্যাকেজগুলোর সঙ্গে ইমপোর্ট ও স্বাক্ষরের ভিত্তিতে যাচাই করা হয়েছে।
> সম্পূর্ণ প্রক্রিয়া চালানোর জন্য Microsoft Foundry প্রজেক্ট, ডেপ্লয় করা চ্যাট
> মডেল এবং (ফাইল সার্চের জন্য) পূরণ করা ভেক্টর স্টোরও প্রয়োজন।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->