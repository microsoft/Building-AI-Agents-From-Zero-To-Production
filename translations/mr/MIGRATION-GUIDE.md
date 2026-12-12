# मायग्रेशन मार्गदर्शक — Microsoft Foundry Agent Framework (जुलै २०२६)

हा मार्गदर्शक अभ्यासक्रमातील नमुने मूळतः ज्या SDK इंटरफेसच्या आधारे लिहिले होते, त्याचे मॅपिंग करतो
जुलै २०२६च्या मायग्रेशनसाठी वापरल्या जाणाऱ्या Microsoft Agent Framework पॅकेजेसवर **जुलै २०२६चे मायग्रेशन**. खालील प्रत्येक मॅपिंग आणि
स्वाक्षरीची त्या वेळी इन्स्टॉल केलेल्या पॅकेजेसची तपासणी करून पडताळणी केली होती
(`agent-framework 1.2.0`, `agent-framework-foundry 1.2.0`).

> **SDK स्नॅपशॉट; सध्याचा API संदर्भ नाही.** रूट `requirements.txt` आता अधिक नवीन
> या नोंदवलेल्या मायग्रेशनपेक्षा पॅकेज आवृत्त्या निवडतो. अभ्यासक्रमाच्या वातावरणासाठी याचा वापर करा आणि सल्ल्यासाठी पाहा
> हा [सध्याचा Foundry एकत्रीकरण संदर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
> आणि [मॉडेल-प्रदाता संदर्भ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/model-providers/microsoft-foundry)
> SDK कॉल अपडेट करण्यापूर्वी. खालील आधीचे/आणि नंतरचे स्निपेट्स ही ऐतिहासिक मायग्रेशन उदाहरणे आहेत.

सध्याच्या अभ्यासक्रमासाठी, घटक पॅकेजेस इन्स्टॉल करा [requirements.txt](../../requirements.txt).
विशेषतः, खालील तक्त्यातील जुना `client.get_toolbox()` कॉल पोर्ट करू नका:
याऐवजी वापरा [चालवता येणारा Toolbox consumer](../../lesson-6-toolbox/toolbox_agent.py).
स्थानिक framework agents ऐवजी आवृत्ती-नियंत्रित agent resources साठी, यांची तुलना करा
[जतन केलेल्या prompt आणि व्यवस्थापित harness ची उदाहरणे](./lesson-2-agent-development/saved-agents/README.md)
यांच्याशी [होस्ट केलेले runtime](./lesson-4-agentdeployment/README.md).

> **हे महत्त्वाचे का आहे:** नाव बदलून **Microsoft Foundry**, क्लायंट इंटरफेस बदलला
> यापासून `agent_framework.azure` (जुन्या `AzureAI*` वर्गांपासून) याकडे **`agent_framework.foundry`**
> (`FoundryChatClient`, `FoundryAgent`). जुन्या टॉप-लेव्हल hosted-tool वर्गांना
> (`HostedMCPTool`, `HostedFileSearchTool`, `HostedVectorStoreContent`) काढून टाकण्यात आले; होस्ट केलेली
> साधने आता तयार केली जातात **क्लायंटकडून** याद्वारे `get_*_tool(...)` फॅक्टरी पद्धती.

---

## १. इम्पोर्ट आणि क्लायंट मॅपिंग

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
`FoundryChatClient` यात आहे `credential=...`.

---

## २. पडताळलेल्या स्वाक्षऱ्या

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

## ३. आधीचे / आणि नंतरचे — hosted MCP tool असलेला एकच agent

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

## ४. आधीचे / आणि नंतरचे — होस्ट केलेला file search (vector store)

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

## ५. नापसंत async पद्धत

**आधी** (`learning-recommendation-agent.py`):

```python
asyncio.get_event_loop().run_until_complete(learn_mcp_tool.connect())
```

`asyncio.get_event_loop()` नापसंत केले आहे. होस्ट केलेले वापरणे पसंत करा `client.get_mcp_tool(...)`
(मॅन्युअल कनेक्शन नाही), किंवा क्लायंट-साइड वापरणे भाग असल्यास `MCPStreamableHTTPTool`, त्याला यामध्ये गुंडाळा
यामध्ये `asyncio.run(...)` किंवा `async with` कॉन्टेक्स्ट.

---

## ६. मायग्रेशनच्या वेळी उपलब्ध प्रगत इंटरफेस

| क्षमता | इम्पोर्ट |
|-----------|--------|
| **Microsoft Toolbox** | `client.get_toolbox("<name>")`, `from agent_framework.foundry import select_toolbox_tools, FoundryHostedToolType` |
| **Foundry Memory** | `from agent_framework.foundry import FoundryMemoryProvider` |
| **ऑब्झर्व्हेबिलिटी / मूल्यमापन** | `client.configure_azure_monitor()`, `from agent_framework.foundry import FoundryEvals, evaluate_traces` |
| **Foundry Local** | `from agent_framework.foundry import FoundryLocalClient` |
| **A2A** | `agent-framework-a2a` (`import agent_framework.a2a`) |
| **होस्ट केलेले agent runtime** | `agent-framework-foundry-hosting`, `azure.ai.agentserver` |

> **टीप.** वरील जुलै २०२६च्या पॅकेजेससाठी या स्निपेट्सचे इम्पोर्ट आणि स्वाक्षरी पडताळले होते.
> सुरुवातीपासून शेवटपर्यंत कार्यान्वित करण्यासाठी Microsoft Foundry प्रोजेक्ट, तैनात केलेले chat
> मॉडेल आणि (file search साठी) भरलेला vector store आवश्यक आहे.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->