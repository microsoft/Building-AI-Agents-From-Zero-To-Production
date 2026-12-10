# पाठ ६: Microsoft Toolbox — एजंटसाठी नियंत्रित टूल्स

पाठ [५ पर्यंत](../lesson-5-hosted-agents-production/README.md) तुमचा होस्ट केलेला एजंट तुमच्या संस्थेला आवश्यक असलेल्या स्टोरेज आणि प्रशासन व्यवस्थेसह
प्रॉडक्शनमध्ये चालतो. पण मागे वळून पाहा,
पाठ ४ मधील एजंटमध्ये प्रत्येक टूल **हार्डकोड केलेले** होते, या फाइलमध्ये: `main.py` — Microsoft Learn MCP URL,
फाइल-सर्च व्हेक्टर स्टोअर इत्यादी. हे एका एजंटसाठी चालते. पण **चालत नाही** अशा
संस्थेसाठी ज्यात डझनभर एजंट आणि टीम्स आहेत.

या पाठात आपण ओळख करून घेतो **Microsoft Toolbox ची**: याद्वारे Foundry तुम्हाला निवडलेल्या टूल्सचा संच परिभाषित करू देते,
टूल्स **एकदाच**, व्यवस्थापित करू देते **केंद्रीय पद्धतीने**, आणि कोणत्याही एजंटला उपलब्ध करून देते **एकाच,
नियंत्रित एंडपॉइंटद्वारे**.

## अध्ययन उद्दिष्टे

हा पाठ पूर्ण केल्यावर तुम्हाला पुढील गोष्टी करता येतील:

- Toolbox सोडवत असलेली टूल्सच्या अनियंत्रित प्रसाराची समस्या स्पष्ट करणे.
- वर्णन करणे **Build** आणि **Consume** हे स्तंभ आणि toolbox मध्ये समाविष्ट होऊ शकणारे टूल्सचे प्रकार.
- **तयार करणे** Foundry SDK वापरून toolbox ची आवृत्ती.
- **वापरणे** Microsoft Agent Framework होस्ट केलेल्या एजंटमधून एकाच MCP एंडपॉइंटद्वारे toolbox.
- वापरणे **आवृत्ती व्यवस्थापन** एजंटच्या कोडमध्ये बदल किंवा पुनर्तैनाती न करता टूलमधील बदल प्रकाशित करण्यासाठी.
- लागू करणे **प्रशासन**: RBAC, क्रेडेन्शियल इंजेक्शन आणि गार्डरेल (RAI) धोरणे.

---

## पूर्वतयारी

1. पूर्ण केलेला [पाठ ४](../lesson-4-agentdeployment/README.md) आणि शक्यतो
   [पाठ ५](../lesson-5-hosted-agents-production/README.md).
2. एक **Microsoft Foundry** प्रकल्प, ज्यात toolbox संसाधने तयार आणि व्यवस्थापित करण्याची परवानगी आहे.
3. **Azure CLI** प्रमाणीकृत: `az login`. Foundry toolbox API साठी आवश्यक आहे
   `https://ai.azure.com/.default` टोकन स्कोप (खालील कोडमध्ये दाखवलेला).
4. **Python 3.12+** आणि अभ्यासक्रमातील आवश्यक अवलंबित्वे स्थापित केलेली (`pip install -r ../requirements.txt`).
5. सध्या उपलब्ध असलेली, वापरातून काढलेली नसलेली मॉडेल तैनाती (उदाहरणार्थ `gpt-5.1`). वापरातून काढलेले GPT-4o टाळा / GPT-4.1.

---

## १. समस्या: टूल्सचा अनियंत्रित प्रसार

एका एजंटला अनेक टूल्सवर अवलंबून राहावे लागू शकते — REST API, MCP सर्व्हर, कनेक्टर्स आणि फ्लोज — प्रत्येकाचे
स्वतःचे प्रमाणीकरण मॉडेल आणि जबाबदार टीम असते. संस्थेत विस्तार करताना:

- टीम्स **तीच टूल्स पुन्हा तयार करतात** स्वतंत्रपणे.
- **क्रेडेन्शियल्सच्या प्रती तयार होतात** वेगवेगळ्या एजंट आणि रिपॉझिटरीजमध्ये.
- **प्रशासन विसंगत बनते** — प्रत्येक एजंट स्वतःहून धोरण लागू करतो (किंवा विसरतो) स्वतःच्या पद्धतीने.
- असते **फारच कमी माहिती** कोणती टूल्स उपलब्ध आहेत किंवा ती कोण वापरत आहे याबद्दल.

विकासकांचे काम अडते — मॉडेल्स सक्षम नसल्यामुळे नव्हे, तर **टूल एकत्रीकरण बनते
अडथळा**.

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

उद्योगांकडे आधीच पायाभूत सुविधा असतात — गेटवे, क्रेडेन्शियल व्हॉल्ट, धोरणे, निरीक्षणक्षमता.
उणीव होती अशा विकासक अनुभवाची जो त्यांना एकत्रित करून बनवतो **पुन्हा वापरण्याजोगे,
शोधण्याजोगे आणि डीफॉल्टनुसार नियंत्रित**. हेच Toolbox आहे.

---

## २. Toolbox म्हणजे काय

एक **Toolbox** म्हणजे **व्यवस्थापित Foundry संसाधन**. तुम्ही निवडलेल्या टूल्सचा संच एकदा परिभाषित करता,
Foundry मध्ये केंद्रीय पद्धतीने व्यवस्थापित करता आणि उपलब्ध करून देता **एकाच MCP-सुसंगत एंडपॉइंटद्वारे** जो कोणताही
एजंट वापरू शकतो. रनटाइमला प्लॅटफॉर्म हाताळतो **क्रेडेन्शियल इंजेक्शन, टोकन रिफ्रेश आणि
उद्योग धोरणांची अंमलबजावणी**.

toolbox हे व्यवस्थापित संसाधन असल्यामुळे तुम्ही टूल्स जोडू, काढू किंवा पुन्हा कॉन्फिगर करू शकता **न करता
तुमच्या एजंटच्या कोडमध्ये बदल** — एजंट नेहमी त्याच एंडपॉइंटशी जोडतो.

Toolbox चार स्तंभांद्वारे टूलचे जीवनचक्र हाताळते; **Build** आणि **Consume** उपलब्ध आहेत
आज:

| स्तंभ | स्थिती | काय शक्य करते |
|--------|--------|-----------------|
| **Build** | आज उपलब्ध | टूल्स निवडा, प्रमाणीकरण केंद्रीय पद्धतीने कॉन्फिगर करा आणि कोणतीही टीम वापरू शकेल असा पुनर्वापरयोग्य toolbox प्रकाशित करा. |
| **Consume** | आज उपलब्ध | toolbox मधील सर्व टूल्स गतिशीलपणे शोधण्यासाठी आणि कॉल करण्यासाठी कोणताही एजंट एका MCP-सुसंगत एंडपॉइंटशी जोडा. |

वापराची व्यवस्था आहे **खुली**: कोणतेही MCP-सुसंगत रनटाइम किंवा क्लायंट toolbox वापरू शकते —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio किंवा
सानुकूल कोड.

### toolbox मध्ये समाविष्ट होऊ शकणारे टूल प्रकार

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · स्किल संदर्भ, तसेच
**गार्डरेल (RAI) धोरण** toolbox स्तरावर लागू केलेले.

> **टीप:** जोड़ा एक `description` प्रत्येक **टूलला** जेणेकरून मॉडेल योग्य टूल निवडू शकेल. toolbox
> जास्तीत जास्त परवानगी देते **प्रत्येक प्रकारात एका नाव नसलेल्या टूलला** — त्याच प्रकारच्या प्रत्येक अतिरिक्त इन्स्टन्सला द्या
> वेगळे `name`, अन्यथा तुम्हाला `invalid_payload` त्रुटी मिळेल.

---

## ३. toolbox तयार करा

Toolbox चे व्यवस्थापन Foundry SDK वापरून केले जाते (Python/.NET/JavaScript), REST API, `azd`, आणि
**Microsoft Foundry Toolkit for VS Code**. येथे Python (`azure-ai-projects`) पॅटर्न आहे:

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

तुम्ही काय **करत नाही** ते पाहा: एजंटमध्ये कोणतीही गुपिते नाहीत. क्रेडेन्शियल्स Foundry च्या
**कनेक्शनमध्ये** (`project_connection_id`) ठेवली जातात आणि कॉलच्या वेळी प्लॅटफॉर्म त्यांचे इंजेक्शन करतो.

> **पूर्वावलोकनाबद्दल टीप.** Toolbox **व्यवस्थापन** (तयार करणे/आवृत्त्या अद्ययावत करणे) ही पूर्वावलोकनातील क्षमता आहे.
> वरील `project.toolboxes.*` ऑपरेशन्स SDK च्या पूर्वावलोकन बिल्ड्समध्ये, REST API मध्ये, `azd`,
> आणि **Foundry Toolkit for VS Code मध्ये उपलब्ध आहेत** — ती **नाहीत** पिन केलेल्या `azure-ai-projects` मध्ये, जो वापरला आहे
> या अभ्यासक्रमात इतरत्र. वरील स्निपेट हा Build टप्प्याच्या स्वरूपाचा नमुना समजा;
> क्लिकद्वारे प्रक्रिया करण्यासाठी toolbox तयार करा **Foundry पोर्टलमध्ये** किंवा **Foundry Toolkit मध्ये**. खालील
> **Consume** टप्पा आज अभ्यासक्रमाच्या पिन केलेल्या SDK सोबत कार्य करतो.

---

## ४. तुमच्या एजंटमधून toolbox वापरा

toolbox उपलब्ध करून देते एक **MCP एंडपॉइंट**. यासाठी दोन पॅटर्न आहेत:

| भूमिका | एंडपॉइंट | कधी वापरावे |
|------|----------|-------------|
| **Toolbox वापरकर्ता** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजंट जोडा. नेहमी उपलब्ध करून देतो **डीफॉल्ट आवृत्ती**. |
| **Toolbox विकासक** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | आवृत्ती प्रमोट करण्यापूर्वी तिची चाचणी करा. |

> **एजंट जोडा *वापरकर्ता* एंडपॉइंटशी.** तो नेहमी डीफॉल्ट आवृत्ती देत असल्यामुळे तुम्ही
> नवीन आवृत्त्या प्रमोट करू शकता **एजंटचा कोड न बदलता किंवा पुनर्तैनाती न करता**.

### Microsoft Agent Framework होस्ट केलेल्या एजंटशी एकत्रीकरण

पाठ ४ मधील एजंटने एक हार्डकोड केलेले MCP टूल जोडले होते, याची आठवण करा: `client.get_mcp_tool(...)`. Toolbox वापरताना
त्याऐवजी तुम्ही **एक** `MCPStreamableHTTPTool` toolbox एंडपॉइंटकडे निर्देशित करता — आणि एजंटला
मिळते **प्रत्येक** toolbox मधील टूल, केंद्रीय पद्धतीने नियंत्रित:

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

संबंधित `.env` (टीप: वापरा **सध्या उपलब्ध** मॉडेल, जसे की `gpt-5.1`, **नव्हे** वापरातून काढलेले
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **आधी पडताळा.** पूर्ण एजंट जोडण्यापूर्वी MCP क्लायंट SDK जोडा (`pip install mcp`) या
> एंडपॉइंटशी, जो **आवृत्ती-विशिष्ट आहे** आणि टूल्स अपेक्षेप्रमाणे लोड होतात याची खात्री करण्यासाठी त्यांची यादी करा.

### वापराचा नमुना चालवा

या पाठासोबत वापराच्या बाजूचा चालवता येण्याजोगा नमुना दिला आहे, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). तो वापरतो
तोच `FoundryChatClient.get_mcp_tool(...)` पॅटर्न जो तुम्ही पाठ २ मध्ये शिकलात, पण एका
MCP टूलला तुमच्या **toolbox** एंडपॉइंटकडे निर्देशित करतो — त्यामुळे एजंटला toolbox मधील प्रत्येक नियंत्रित टूल मिळते:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

दाखवलेली `http://localhost:8096` URL उघडा आणि तुमच्या
toolbox मधील एखादे टूल वापरणारा प्रश्न विचारा. toolbox मध्ये टूल जोडा किंवा अपग्रेड करा आणि पुन्हा विचारा — **हा
कोड न बदलता** — केंद्रीय प्रशासन आणि आवृत्ती व्यवस्थापन प्रत्यक्षात पाहण्यासाठी.

---

## ५. आवृत्ती व्यवस्थापन: टूलमधील बदल सुरक्षितपणे प्रकाशित करा

Toolbox आवृत्ती व्यवस्थापनामुळे बदल कधी प्रभावी होतात यावर तुम्हाला स्पष्ट नियंत्रण मिळते:

1. **तयार करा** अद्ययावत टूल संचासह नवीन toolbox आवृत्ती.
2. **चाचणी करा** आवृत्ती-विशिष्ट (विकासक) एंडपॉइंटवर तिची.
3. **प्रमोट करा** ती `default_version` वर, तुम्ही तयार असाल तेव्हा.

या **वापरकर्ता** एंडपॉइंटकडे निर्देशित प्रत्येक एजंटला प्रमोट केलेली आवृत्ती आपोआप मिळते — **नाहीत
कोडमधील बदल, नाही पुनर्तैनाती**. (तुम्ही तयार केलेली पहिली आवृत्ती आपोआप डीफॉल्ट म्हणून प्रमोट होते.)

हे टूल प्रशासनातील blue/green तैनातीचे समतुल्य आहे: तुम्ही बदलाची स्वतंत्रपणे पडताळणी करता,
नंतर एकाच वेळी सर्व वापरकर्त्यांसाठी डीफॉल्ट बदलता.

---

## ६. प्रशासन: Toolbox नियंत्रण कसे सुधारते

Toolbox आहे **डीफॉल्टनुसार नियंत्रित**. तुम्हाला माहीत असायला हवेत असे प्रशासनाचे उपाय:

- **RBAC.** द्या **Foundry User** भूमिका प्रकल्पात प्रत्येक ओळखीला: **विकासकाला** जो
  toolbox आवृत्त्या व्यवस्थापित करतो, **एजंटच्या व्यवस्थापित ओळखीला** (होस्ट केलेल्या एजंटसाठी जे टूल्स कॉल करतात
  रनटाइमला), आणि OAuth फ्लोसाठी **अंतिम वापरकर्त्याला** ज्याची ओळख प्रॉक्सीद्वारे वापरली जाते.
- **केंद्रीकृत क्रेडेन्शियल्स.** टूल क्रेडेन्शियल्स Foundry च्या **कनेक्शनमध्ये असतात**, एजंटच्या कोडमध्ये नाही
  किंवा `.env` फाइल्समध्ये नाही. प्लॅटफॉर्म त्यांचे इंजेक्शन करतो आणि रनटाइमला टोकन रिफ्रेश करतो.
- **गार्डरेल्स (RAI धोरण).** नामांकित जबाबदार-AI धोरण toolbox आवृत्तीला जोडा याद्वारे
  `policies.rai_config.rai_policy_name`. ते चालते **toolbox स्तरावर**, कोणत्याही
  मॉडेल-स्तरीय सामग्री फिल्टरपासून स्वतंत्रपणे, टूल इनपुट आणि आउटपुट तपासत.
- **MCP मंजुरी.** प्रत्येक टूलसाठी `require_approval` MCP टूल कॉलला मंजुरी आवश्यक आहे की नाही हे नियंत्रित करते —
  ही तीच मंजुरी-कार्यप्रवाह संकल्पना आहे जी तुम्ही पाहिली [पाठ ५ §७ मध्ये](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **खाजगी नेटवर्किंग.** Toolbox अशा उद्योगांसाठी व्हर्च्युअल-नेटवर्क कॉन्फिगरेशनला समर्थन देते जे
  वाहतूक त्यांच्या नेटवर्कमध्येच ठेवतात.
- **दृश्यमानता.** टूल्सची केंद्रीय पद्धतीने सूची तयार होत असल्यामुळे अखेर तुम्हाला कोणती टूल्स
  अस्तित्वात आहेत आणि ती कोण वापरते याची यादी मिळते.

---

## प्रत्यक्ष सराव

1. **पाठ ४ ची पुनर्रचना करा.** पाठ ४ मधील एजंट Microsoft Learn MCP टूल हार्डकोड करतो. तुम्ही
   ते टूल कसे हलवाल याची रूपरेषा तयार करा, एका `agent-tools` toolbox मध्ये आणि पुन्हा निर्देशित करा `main.py` toolbox च्या वापरकर्ता
   एंडपॉइंटकडे. काय बदलते `main.py`मध्ये? तिथे आता काय राहत नाही?
2. **आवृत्ती वाढवण्याची योजना करा.** पाच एजंट वापरत असलेल्या चालू toolbox मध्ये तुम्हाला Web Search टूल जोडायचे आहे.
   तयार करा → चाचणी करा → प्रमोट करा हा क्रम वर्णन करा आणि पाचपैकी कोणत्याही एजंटची
   पुनर्तैनाती का आवश्यक नाही ते स्पष्ट करा.
3. **प्रमाणीकरण ओळखी निवडा.** toolbox द्वारे OAuth-आधारित MCP टूल कॉल करणाऱ्या होस्ट केलेल्या एजंटसाठी,
   कोणत्या ओळखींना **Foundry User** भूमिका आवश्यक आहे आणि का, याची यादी करा.
4. **गार्डरेलचे स्थान.** मॉडेल-स्तरीय सामग्री फिल्टर आणि
   toolbox गार्डरेल यांमधील फरक स्पष्ट करा आणि विशेषतः toolbox गार्डरेल आवश्यक असलेले एक उदाहरण द्या.

---

## संसाधने

- [Foundry मध्ये toolbox तयार करा, चाचणी करा आणि तैनात करा](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [टूल कॅटलॉग — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry प्रदाता (टूल्स)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [गार्डरेल्सचा आढावा](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code मध्ये Foundry वापरण्यास सुरुवात करा (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**मागील:** [पाठ ५ — प्रॉडक्शन होस्टेड एजंट्स](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **पुढील:** [पाठ ७ — मल्टी-एजंट आणि A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->