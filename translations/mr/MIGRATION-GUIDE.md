# स्थलांतर मार्गदर्शक — Microsoft Foundry Agent Framework (जुलै २०२६)

हा मार्गदर्शक अभ्यासक्रमातील नमुने मूलतः ज्या SDK इंटरफेससाठी लिहिले होते, त्याचे मॅपिंग करतो
जुलै २०२६ च्या स्थलांतरासाठी वापरल्या जाणाऱ्या Microsoft Agent Framework पॅकेजेसशी **स्थलांतर**. प्रत्येक मॅपिंग आणि
खालील सिग्नेचरची त्या वेळी स्थापित पॅकेजेसची तपासणी करून पडताळणी केली होती
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK स्नॅपशॉट, सध्याचा API संदर्भ नव्हे.** रूट `requirements.txt` आता अधिक नवीन आवृत्त्यांची निवड करतो
> पॅकेजेस. अभ्यासक्रमाच्या वातावरणासाठी याचा वापर करा आणि
> SDK कॉल अद्ययावत करण्यापूर्वी [सध्याचा Foundry इंटिग्रेशन संदर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> आणि [मॉडेल-प्रदाता संदर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> पहा. खालील आधीचे/नंतरचे स्निपेट्स ही ऐतिहासिक स्थलांतराची उदाहरणे आहेत.

सध्याच्या अभ्यासक्रमासाठी, घटक पॅकेजेस येथे स्थापित करा: [requirements.txt](../../requirements.txt).
विशेषतः, खालील तक्त्यातील जुना `client.get_toolbox()` कॉल नव्या स्वरूपात आणू नका:
याऐवजी [चालवता येणारा Toolbox ग्राहक](../../lesson-6-toolbox/toolbox_agent.py).
स्थानिक फ्रेमवर्क एजंटऐवजी आवृत्तीनुसार व्यवस्थापित एजंट संसाधनांसाठी, यांची तुलना करा:
[जतन केलेले prompt आणि व्यवस्थापित harness उदाहरणे](./lesson-2-agent-development/saved-agents/README.md)
यांच्याशी [होस्ट केलेले runtime](./lesson-4-agentdeployment/README.md).

> **हे महत्त्वाचे का आहे:** नावबदलामुळे **Microsoft Foundry**, क्लायंटचा इंटरफेस बदलला
> पासून `agent_framework.azure` (जुन्या `AzureAI*` वर्गांकडे) कडे **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). जुन्या उच्च-स्तरीय होस्टेड-टूल वर्गांना
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) काढून टाकण्यात आले; होस्ट केलेली
> टूल्स आता तयार केली जातात **क्लायंटकडून** द्वारे `get_*_tool(...)` फॅक्टरी पद्धती.

---

## 1. इम्पोर्ट आणि क्लायंट मॅपिंग

| जुने (अभ्यासक्रमातील नमुने) | नवे (Microsoft Foundry) |
|----------------------|-------------------------|
| `from agent_framework.azure import AzureAIClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureAIAgentClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework.azure import AzureOpenAIChatClient` | `from agent_framework.foundry import FoundryChatClient` |
| `from agent_framework import ChatAgent` | `client.as_agent(...)` → परत करते `Agent` |
| `from agent_framework import HostedMCPTool` | `client.get_mcp_tool(...)` |
| `from agent_framework import HostedFileSearchTool, HostedVectorStoreContent` | `client.get_file_search_tool(vector_store_ids=[...])` |
| `from agent_framework import HandoffBuilder` | `from agent_framework.orchestrations import HandoffBuilder` |
| `MCPStreamableHTTPTool` (क्लायंट-साइड MCP) | अपरिवर्तित — अजूनही `from agent_framework import MCPStreamableHTTPTool` |

**क्रेडेन्शियल पॅरामीटरचे नाव बदलले:** जुन्या क्लायंटमध्ये होते `async_credential=...`;
`FoundryChatClient` मध्ये आहे `credential=...`.

---

## 2. पडताळलेले सिग्नेचर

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

## 3. आधीचे / नंतरचे — होस्टेड MCP टूल असलेला एक एजंट

**आधी** (`azure-learning-agent.py`):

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

**नंतर** (Microsoft Foundry):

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

## 4. आधीचे / नंतरचे — होस्टेड फाइल शोध (व्हेक्टर स्टोअर)

**आधी** (`employee-search-agent.py`):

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

**नंतर**:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient(credential=AzureCliCredential())
agent = client.as_agent(
    instructions="...",
    tools=[client.get_file_search_tool(vector_store_ids=[os.environ["VECTOR_STORE_ID"]])],
)
```

---

## 5. कालबाह्य async पद्धत

**आधी** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` कालबाह्य आहे. होस्ट केलेले वापरण्यास प्राधान्य द्या `client.get_mcp_tool(...)`
(मॅन्युअल कनेक्ट न करता), किंवा क्लायंट-साइड वापरणे आवश्यक असल्यास `MCPStreamableHTTPTool`, ते गुंडाळा
मध्ये `asyncio.run(...)` किंवा एखाद्या `async with` कॉन्टेक्स्टमध्ये.

---

## 6. स्थलांतराच्या वेळी उपलब्ध असलेले प्रगत इंटरफेस

| क्षमता | इम्पोर्ट |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **निरीक्षणक्षमता / मूल्यमापन** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **होस्टेड-एजंट रनटाइम** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **टीप.** वरील स्निपेट्सची जुलै २०२६ मधील पॅकेजेसच्या आधारे इम्पोर्ट आणि सिग्नेचर स्तरावर पडताळणी केली होती.
> एंड-टू-एंड अंमलबजावणीसाठी Microsoft Foundry प्रोजेक्ट, तैनात केलेले चॅट
> मॉडेल आणि (फाइल शोधासाठी) भरलेले व्हेक्टर स्टोअर आवश्यक आहे.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->