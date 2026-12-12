# माइग्रेसन मार्गदर्शिका — Microsoft Foundry Agent Framework (जुलाई २०२६)

यो मार्गदर्शिकाले कोर्सका नमुनाहरू मूलतः जुन SDK सतहका लागि लेखिएका थिए, त्यसलाई
प्रयोग गरिएका Microsoft Agent Framework प्याकेजहरूमा **जुलाई २०२६ को माइग्रेसन**. प्रत्येक म्यापिङ र
तलका सिग्नेचरहरू त्यस समयमा स्थापित प्याकेजहरूको निरीक्षण गरेर प्रमाणित गरिएका थिए
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **हालको API सन्दर्भ होइन, SDK स्न्यापसट.** रुट `requirements.txt` अब नयाँ
> प्याकेज संस्करणहरू चयन गर्छ, जुन यस रेकर्ड गरिएको माइग्रेसनभन्दा पछिका हुन्। कोर्सको वातावरणका लागि यसलाई प्रयोग गर्नुहोस्, र परामर्श गर्नुहोस्
> साथै [हालको Foundry एकीकरण सन्दर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> र [मोडेल-प्रदायक सन्दर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK कलहरू अद्यावधिक गर्नुअघि। तलका अघिका/पछिका स्निपेटहरू ऐतिहासिक माइग्रेसन उदाहरण हुन्।

हालको कोर्सका लागि, कम्पोनेन्ट प्याकेजहरू स्थापना गर्नुहोस् [requirements.txt](../../requirements.txt).
विशेष गरी, तलको तालिकाबाट पुरानो `client.get_toolbox()` कललाई पोर्ट नगर्नुहोस्:
प्रयोग गर्नुहोस् [चलाउन मिल्ने Toolbox उपभोक्ता](../../lesson-6-toolbox/toolbox_agent.py).
स्थानीय framework agent हरूको सट्टा versioned agent resources का लागि, तुलना गर्नुहोस्
[सेभ गरिएका prompt र managed harness का उदाहरणहरू](./lesson-2-agent-development/saved-agents/README.md)
सँग [होस्ट गरिएको runtime](./lesson-4-agentdeployment/README.md).

> **यो किन महत्त्वपूर्ण छ:** ब्रान्ड परिवर्तनसँगै **Microsoft Foundry**, क्लाइन्ट सतह सर्‍यो
> बाट `agent_framework.azure` (पुराना `AzureAI*` वर्गहरू) मा **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). पुराना शीर्ष-स्तरका hosted-tool वर्गहरू
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) हटाइए; hosted
> टुलहरू अब सिर्जना गरिन्छन् **क्लाइन्टबाट** कारखाना विधिहरू `get_*_tool(...)` मार्फत।

---

## १. इम्पोर्ट र क्लाइन्ट म्यापिङ

| पुराना (कोर्सका नमुनाहरू) | नयाँ (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → फिर्ता गर्छ `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (क्लाइन्ट-साइड MCP) | अपरिवर्तित — अझै पनि `from agent_framework import MCPStreamableHTTPTool` |

**क्रेडेन्सियल प्यारामिटरको नाम परिवर्तन:** पुराना क्लाइन्टहरूले लिने गर्थे `async_credential=...`;
`FoundryChatClient` लिन्छ `credential=...`.

---

## २. प्रमाणित सिग्नेचरहरू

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

## अघिको / पछिको — hosted MCP tool भएको एकल agent

**अघिको** (`azure-learning-agent.py`):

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

**पछिको** (Microsoft Foundry):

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

## ४. अघिको / पछिको — hosted file search (भेक्टर स्टोर)

**अघिको** (`employee-search-agent.py`):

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

**पछिको**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## ५. हटाइएको async ढाँचा

**अघिको** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` हटाइएको छ। यसको सट्टा hosted प्रयोग गर्नुहोस् `client.get_mcp_tool(...)`
(म्यानुअल रूपमा जडान नगरी), वा client-side प्रयोग गर्नैपरे `MCPStreamableHTTPTool`, यसलाई बेर्नुहोस्
भित्र `asyncio.run(...)` वा एउटा `async with` सन्दर्भमा।

---

## ६. माइग्रेसनका बेला उपलब्ध उन्नत सतहहरू

| क्षमता | इम्पोर्ट |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **अवलोकनीयता / मूल्याङ्कन** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **Hosted-agent runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ध्यान दिनुहोस्.** यी स्निपेटहरू माथिका जुलाई २०२६ का प्याकेजहरूका विरुद्ध इम्पोर्ट र सिग्नेचरका हिसाबले प्रमाणित गरिएका थिए।
> सुरुदेखि अन्त्यसम्म कार्यान्वयन गर्न Microsoft Foundry project, डिप्लोय गरिएको chat
> मोडेल र (file search का लागि) भरिएको vector store आवश्यक हुन्छ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->