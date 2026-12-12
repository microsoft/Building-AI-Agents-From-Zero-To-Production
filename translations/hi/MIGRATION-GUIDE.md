# प्रवासन मार्गदर्शिका — Microsoft Foundry Agent Framework (जुलाई 2026)

यह मार्गदर्शिका उस SDK सतह का मानचित्रण करती है जिसके आधार पर पाठ्यक्रम के नमूने मूलतः लिखे गए थे
को Microsoft Agent Framework पैकेजों पर **जुलाई 2026 के प्रवासन**. नीचे दिए गए प्रत्येक मैपिंग और
हस्ताक्षर उस समय स्थापित पैकेजों का निरीक्षण करके सत्यापित किए गए थे
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK स्नैपशॉट, वर्तमान API संदर्भ नहीं.** रूट `requirements.txt` अब नए संस्करण चुनता है
> इस दर्ज किए गए प्रवासन की तुलना में अधिक नए पैकेज संस्करण। इसका उपयोग पाठ्यक्रम के परिवेश के लिए करें और परामर्श लें
> वर्तमान [Foundry एकीकरण संदर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> और [मॉडल-प्रदाता संदर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK कॉल अपडेट करने से पहले। नीचे दिए गए पहले/बाद के स्निपेट ऐतिहासिक प्रवासन उदाहरण हैं।

वर्तमान पाठ्यक्रम के लिए, कंपोनेंट पैकेज यहाँ इंस्टॉल करें [requirements.txt](../../requirements.txt).
विशेष रूप से, नीचे दी गई तालिका के पुराने `client.get_toolbox()` कॉल को पोर्ट न करें:
इसके बजाय इसका उपयोग करें [चलाने योग्य Toolbox उपभोक्ता](../../lesson-6-toolbox/toolbox_agent.py).
स्थानीय फ्रेमवर्क एजेंटों के बजाय संस्करणबद्ध एजेंट संसाधनों के लिए, इनकी तुलना करें
[सहेजे गए प्रॉम्प्ट और प्रबंधित harness उदाहरणों](./lesson-2-agent-development/saved-agents/README.md)
के साथ [होस्टेड रनटाइम](./lesson-4-agentdeployment/README.md).

> **यह क्यों महत्वपूर्ण है:** नाम बदलकर **Microsoft Foundry**, क्लाइंट सतह स्थानांतरित हो गई
> से `agent_framework.azure` (पुरानी `AzureAI*` क्लासों) की ओर **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). पुराने शीर्ष-स्तरीय होस्टेड-टूल क्लास हटा दिए गए; होस्टेड
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) टूल अब
> बनाए जाते हैं **क्लाइंट से** फ़ैक्टरी विधियों के `get_*_tool(...)` माध्यम से।

---

## 1. इम्पोर्ट और क्लाइंट मैपिंग

| पुराने (पाठ्यक्रम के नमूने) | नया (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → लौटाता है `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (क्लाइंट-साइड MCP) | अपरिवर्तित — अब भी `from agent_framework import MCPStreamableHTTPTool` |

**क्रेडेंशियल पैरामीटर का नाम बदला गया:** पुराने क्लाइंट लेते थे `async_credential=...`;
`FoundryChatClient` लेता है `credential=...`.

---

## 2. सत्यापित हस्ताक्षर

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

## 3. पहले / बाद में — होस्टेड MCP टूल वाला एक एजेंट

**पहले** (`azure-learning-agent.py`):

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

**बाद में** (Microsoft Foundry):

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

## 4. पहले / बाद में — होस्टेड फ़ाइल खोज (वेक्टर स्टोर)

**पहले** (`employee-search-agent.py`):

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

**बाद में**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. अप्रचलित async पैटर्न

**पहले** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` अप्रचलित है। इसके बजाय होस्टेड `client.get_mcp_tool(...)`
(मैन्युअल कनेक्शन की आवश्यकता नहीं), या यदि आपको क्लाइंट-साइड `MCPStreamableHTTPTool`को रैप करना ही हो, तो उसे
में `asyncio.run(...)` या किसी `async with` संदर्भ में।

---

## 6. प्रवासन के समय उपलब्ध उन्नत सतहें

| क्षमता | इम्पोर्ट |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **ऑब्ज़र्वेबिलिटी / मूल्यांकन** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **होस्टेड-एजेंट रनटाइम** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **ध्यान दें.** इन स्निपेटों के इम्पोर्ट और हस्ताक्षर ऊपर दिए गए जुलाई 2026 के पैकेजों के आधार पर सत्यापित किए गए थे।
> एंड-टू-एंड निष्पादन के लिए Microsoft Foundry प्रोजेक्ट, तैनात चैट
> मॉडल, और (फ़ाइल खोज के लिए) आबाद वेक्टर स्टोर की भी आवश्यकता है।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->