# धडा 6: Microsoft Toolbox — एजंटसाठी नियंत्रित साधने

लेखक: [धडा 5](../lesson-5-hosted-agents-production/README.md) मध्ये तुमचा होस्ट केलेला एजंट चालतो
उत्पादनात, तुमच्या संस्थेला आवश्यक असलेल्या स्टोरेज आणि गव्हर्नन्स व्यवस्थेसह. पण
धडा 4 **मधील एजंटकडे पुन्हा पाहा: प्रत्येक साधन** मध्ये `main.py` हार्डकोड केले होते—Microsoft Learn MCP URL,
फाइल-सर्च व्हेक्टर स्टोअर इत्यादी. एका एजंटसाठी हे चालते. मात्र ते **विस्तारत** नाही
दर्जनावारी एजंट आणि टीम असलेल्या संस्थेत.

या धड्यात **Microsoft Toolbox**: याची ओळख करून दिली आहे. Foundry मध्ये तुम्हाला निवडक संच परिभाषित करता येतो
साधनांचा **एकदाच,**, त्यांचे व्यवस्थापन **केंद्रीय पातळीवर**, करता येते आणि प्रत्येक एजंटला **एकाच,
नियंत्रित एंडपॉइंटद्वारे ती उपलब्ध करून देता येतात**. ही [Toolbox सेवा सर्वसाधारणपणे उपलब्ध आहे](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
वैयक्तिक साधनांची आणि क्लायंट इंटिग्रेशनची रिलीज स्थिती वेगळी असू शकते.

## अध्ययन उद्दिष्टे

हा धडा पूर्ण केल्यानंतर तुम्ही पुढील गोष्टी करू शकाल:

- Toolbox सोडवत असलेल्या साधनांच्या पसाऱ्याच्या समस्येचे स्पष्टीकरण देणे.
- टूलबॉक्स साधने कशी तयार करायची, शोधायची, वापरायची आणि नियंत्रित करायची याचे वर्णन करणे.
- **तयार करा** Foundry SDK वापरून टूलबॉक्सची आवृत्ती.
- **वापरा** एका MCP एंडपॉइंटद्वारे स्थानिक Microsoft Agent Framework एजंटकडून टूलबॉक्स.
- वापरा **आवृत्तीकरण** एजंट कोड न बदलता किंवा पुन्हा तैनात न करता साधनांमधील बदल लागू करण्यासाठी.
- अंमलात आणा **गव्हर्नन्स**: RBAC, क्रेडेन्शियल इंजेक्शन आणि गार्डरेल (RAI) धोरणे.

---

## पूर्वअटी

1. पूर्ण केलेला [धडा 4](../lesson-4-agentdeployment/README.md) आणि शक्यतो
   [धडा 5](../lesson-5-hosted-agents-production/README.md).
2. एक **Microsoft Foundry** प्रोजेक्ट, ज्यामध्ये टूलबॉक्स संसाधने तयार करण्याची आणि व्यवस्थापित करण्याची परवानगी आहे.
3. **Azure CLI** मध्ये प्रमाणीकरण केलेले: `az login`. नमुना यासाठी टोकन मागतो
   `https://ai.azure.com/.default` तुमची विकासक ओळख वापरून.
4. **Python 3.12+** आणि कोर्सची अवलंबने स्थापित केलेली (`python -m pip install -r requirements.txt`
   रिपॉझिटरीच्या रूटमधून).
5. मॉडेल डिप्लॉयमेंट (उदाहरणार्थ `gpt-5.1`). रूटमध्ये `.env`सेट करा `FOUNDRY_PROJECT_ENDPOINT`
   तुमच्या प्रोजेक्ट एंडपॉइंटवर आणि `FOUNDRY_MODEL` वर **डिप्लॉयमेंटचे नाव**.

---

## 1. समस्या: साधनांचा पसारा

एका एजंटला अनेक साधनांची—REST API, MCP सर्व्हर, कनेक्टर आणि फ्लो—गरज असू शकते; प्रत्येकाचे
स्वतःचे प्रमाणीकरण मॉडेल आणि जबाबदार टीम असते. संस्थेत विस्तार करताना:

- टीम्स **तीच साधने पुन्हा तयार करतात** स्वतंत्रपणे.
- **क्रेडेन्शियल्सच्या प्रती तयार होतात** एजंट आणि रिपॉझिटरींमध्ये.
- **गव्हर्नन्स विसंगत होते** — प्रत्येक एजंट स्वतःहून धोरण (अंमलात आणतो) किंवा विसरतो.
- याशिवाय, **दृश्यता फारच कमी असते** कोणती साधने आहेत किंवा ती कोण वापरत आहे याबद्दल.

विकसकांचे काम अडकते—मॉडेल्स सक्षम नाहीत म्हणून नव्हे, तर **साधनांचे इंटिग्रेशन
अडथळा बनते**.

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

उद्योगांकडे आधीपासूनच पायाभूत सुविधा असतात—गेटवे, क्रेडेन्शियल व्हॉल्ट, धोरणे, निरीक्षणक्षमता.
यात उणीव होती ती विकासकांसाठी अशा अनुभवाची, जो हे सर्व एकत्र बांधून **पुन्हा वापरता येण्याजोगे,
शोधता येण्याजोगे आणि डीफॉल्टनुसार नियंत्रित बनवतो**. तेच Toolbox आहे.

---

## 2. Toolbox म्हणजे काय

एक **Toolbox** म्हणजे **व्यवस्थापित Foundry संसाधन**. तुम्ही निवडक साधनांचा संच एकदाच परिभाषित करता आणि त्यांचे व्यवस्थापन
Foundry मध्ये केंद्रीय पातळीवर करून ती **एकाच MCP-सुसंगत एंडपॉइंटद्वारे उपलब्ध करता** जो कोणताही
एजंट वापरू शकतो. रनटाइममध्ये प्लॅटफॉर्म **क्रेडेन्शियल इंजेक्शन, टोकन रिफ्रेश आणि
एंटरप्राइझ धोरणांची अंमलबजावणी हाताळतो**.

टूलबॉक्स हे व्यवस्थापित संसाधन असल्यामुळे तुम्ही साधने जोडू, काढू किंवा पुन्हा कॉन्फिगर करू शकता **न
करता एजंटमधील कोड बदलता** — एजंट नेहमी त्याच एंडपॉइंटशी जोडतो.

या [Toolbox आढाव्यात](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
साधनांसोबत काम करण्याचे चार मार्ग सांगितले आहेत:

| स्तंभ | काय सक्षम होते |
|--------|-----------------|
| **तयार करा** | साधने निवडा, त्यांची जोडणी कॉन्फिगर करा आणि आवृत्ती प्रकाशित करा. |
| **शोधा** | प्रत्येक मॉडेल विनंतीत सर्व व्याख्या न देता, संबंधित साधने शोधण्यासाठी टूल सर्च वापरा. |
| **वापरा** | साधने शोधण्यासाठी आणि वापरण्यासाठी एजंटला एका MCP-सुसंगत एंडपॉइंटशी जोडा. |
| **नियंत्रित करा** | प्रवेश, धोरणे आणि आवृत्तीची बढती केंद्रीय पातळीवर व्यवस्थापित करा. |

वापरासाठीचा इंटरफेस **मुक्त आहे**: कोणतेही MCP-सुसंगत रनटाइम किंवा क्लायंट टूलबॉक्स वापरू शकते—
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio किंवा
सानुकूल कोड.

टूलबॉक्स विविध प्रकारच्या एजंटमध्ये सामायिक करता येतात; ते फक्त होस्ट केलेल्या एजंटसाठी राखीव नाहीत.
Microsoft Copilot harness वापरणारा प्रॉम्प्ट एजंट **(पूर्वावलोकन)** टूलबॉक्स वापरू शकतो; मात्र त्याच्या स्वतःच्या
इन्स्टन्स ओळखीला प्रोजेक्टवर **Foundry User** भूमिका आवश्यक आहे; ही तुमच्या वापरकर्ता भूमिकेपासून स्वतंत्र आहे.
एजंट अस्तित्वात आल्यानंतरच ही भूमिका द्या;
[harness ओळखीच्या पूर्वअटी](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### पहा

वेब सर्च · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **एजंट-टू-एजंट
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill संदर्भ (पूर्वावलोकन), तसेच टूलबॉक्स स्तरावर लागू केलेले
**गार्डरेल (RAI) धोरण** .

> **टीप:** समान साधनांमधील फरक मॉडेलला ओळखता यावा म्हणून वेगळी नावे आणि स्पष्ट वर्णने वापरा.
> साधन, प्रदेश, मॉडेल आणि क्लायंटसाठीचे समर्थन तपासण्यासाठी [टूलबॉक्स मार्गदर्शक](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> पहा.

---

## 3. टूलबॉक्स तयार करा

कोर्सच्या `azure-ai-projects` पॅकेजसह, वापरा `project.toolboxes.create_version` आणि एक
टूलबॉक्ससाठी विशिष्ट साधन वर्ग. खालील उदाहरण केवळ-वाचनीय
Microsoft Learn दस्तऐवज शोध असलेली आवृत्ती प्रकाशित करते. **हे चालवल्यावर तुमच्या Foundry प्रोजेक्टमध्ये लेखन केले जाते**. तुमच्याकडे आधीपासून
टूलबॉक्स असल्यास, ही पायरी वगळा आणि त्याचा consumer एंडपॉइंट वापरा.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

सार्वजनिक Learn MCP सर्व्हरला डाउनस्ट्रीम क्रेडेन्शियलची गरज नाही. संरक्षित सर्व्हरसाठी,
Foundry **कनेक्शन कॉन्फिगर करा** आणि त्याचा संदर्भ द्या `project_connection_id`; API
की एजंटमध्ये ठेवू नका. तुम्ही REST API वापरूनही टूलबॉक्स व्यवस्थापित करू शकता, `azd`किंवा Foundry Toolkit वापरू शकता.

---

## 4. तुमच्या एजंटमधून टूलबॉक्स वापरा

टूलबॉक्स एक **MCP एंडपॉइंट**. उपलब्ध करतो. यासाठी दोन पद्धती आहेत:

| भूमिका | एंडपॉइंट | कधी वापरावे |
|------|----------|-------------|
| **टूलबॉक्स consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजंट जोडा. नेहमी **डीफॉल्ट आवृत्ती**. |
| **टूलबॉक्स विकासक** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | बढती देण्यापूर्वी विशिष्ट आवृत्तीची चाचणी करा. |

> **एजंटना *consumer* एंडपॉइंटशी जोडा.** तो नेहमी डीफॉल्ट आवृत्ती देत असल्याने, तुम्ही
> नवीन आवृत्त्यांना बढती देऊ शकता **एजंट कोड न बदलता किंवा पुन्हा तैनात न करता**.

### स्थानिक एजंट जोडा

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) वापरतो `FoundryToolbox`, जे
पूर्व-रिलीज `agent-framework-foundry-hosting` पॅकेज पुरवते. मॉडेल सेवेकडून वापरल्या जाणाऱ्या होस्टेड MCP साधनापेक्षा वेगळे,
हा अडॅप्टर तुमच्या एजंट प्रक्रियेत चालतो. तो प्रमाणित करतो **दोन्ही** साधन शोध आणि साधन कॉल
आणि प्रत्येक साधनाच्या मंजुरी सेटिंग्जचे Agent Framework मंजुरी विनंत्यांमध्ये रूपांतर करतो.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

तुमच्या रूटमध्ये ही व्हेरिएबल्स सेट करा `.env`. तुमच्या स्वतःच्या टूलबॉक्सचा विश्वसनीय HTTPS एंडपॉइंट वापरा:
अडॅप्टर त्या URL वर Foundry bearer token पाठवतो.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **आधी पडताळणी करा.** प्रमाणीकरण केलेला MCP क्लायंट वापरून **आवृत्ती-विशिष्ट** एंडपॉइंटशी जोडा आणि
> `tools/list` साधनांची नावे तपासा. यादीत नावे दिसणे म्हणजे शोध यशस्वी झाला हे सिद्ध होते; डाउनस्ट्रीम प्रवेश नव्हे. आवृत्तीला बढती देण्यापूर्वी
> केवळ-वाचनीय साधन कॉलची चाचणी घ्या.

### वापराचा नमुना चालवा

रिपॉझिटरीच्या रूटमधून:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

पोर्ट **8096**. साठी दाखवलेली स्थानिक DevUI URL उघडा
विचारल्यास, तुमच्या टर्मिनलमध्ये दाखवलेला DevUI टोकन वापरा; तो फक्त या स्थानिक सत्रासाठी आहे. वरील उदाहरणासाठी, “Foundry toolbox साठीच्या पूर्वअटी Microsoft Learn मध्ये शोधा” असे विचारा. साधनाचे नाव आणि युक्तिवाद तपासून मग
शोधाला मंजुरी द्या. शोध किंवा कॉलमधून
परत आल्यास, `401` किंवा `403`टूलबॉक्समध्ये कोणती ओळख प्रवेश करते आणि स्वतंत्रपणे, कोणते कनेक्शन डाउनस्ट्रीम सेवेत प्रवेश करते ते तपासा.
नमुना जोडणी तपासण्यासाठी

Azure शिवाय **चालवा**, हे लूपबॅक MCP सर्व्हर आणि कृत्रिम टोकन वापरते; Foundry प्रोजेक्ट नव्हे. `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5. आवृत्तीकरण: साधनांमधील बदल सुरक्षितपणे लागू करा

---

## टूलबॉक्स आवृत्तीकरणामुळे बदल कधी लागू होतील यावर तुम्हाला स्पष्ट नियंत्रण मिळते:

तयार करा

1. **अपडेट केलेल्या साधन संचासह टूलबॉक्सची नवीन आवृत्ती.** चाचणी करा
2. **आवृत्ती-विशिष्ट** डेव्हलपर (एंडपॉइंटवर तिची चाचणी करा.) बढती द्या
3. **तयार झाल्यावर तिला** वर `default_version` प्रत्येक एजंट

consumer **एंडपॉइंटकडे निर्देशित असल्यास त्याला बढती दिलेली आवृत्ती आपोआप मिळते—** कोणतेही **कोड बदल नाहीत, पुन्हा तैनाती नाही
. तुम्ही तयार केलेली पहिली आवृत्ती आपोआप डीफॉल्ट म्हणून बढती पावते.**. (हे साधन-गव्हर्नन्समधील ब्लू)

ग्रीन डिप्लॉयमेंटसारखे आहे: बदल स्वतंत्रपणे पडताळा,/आणि मग सर्व वापरकर्त्यांसाठी एकाच वेळी डीफॉल्ट बदला.
6. गव्हर्नन्स: Toolbox नियंत्रण कसे सुधारते

---

## Toolbox

डीफॉल्टनुसार नियंत्रित असते **तुम्हाला माहीत असाव्यात अशा गव्हर्नन्सच्या बाबी:**. RBAC

- **टूलबॉक्सच्या प्रोजेक्टवर.** Foundry User **भूमिका त्या** विकासकाला द्या **जो** आवृत्त्यांचे व्यवस्थापन करतो; OAuth प्रवाहांसाठी, ज्यांची ओळख प्रॉक्सी केली जाते त्या प्रत्येक
  अंतिम वापरकर्त्याला **देखील ही भूमिका द्या.** प्रॉम्प्ट एजंटना त्यांच्या स्वतःच्या इन्स्टन्स ओळखीवरही ही भूमिका आवश्यक आहे. होस्ट केलेल्या एजंटसाठी,
  तुमच्या विकासकाच्या परवानग्या रनटाइममध्ये लागू होतील असे गृहीत न धरता, कॉल करणारी ओळख आणि कनेक्शनच्या प्रमाणीकरणाच्या आवश्यकतांची पडताळणी करा.
  केंद्रीकृत क्रेडेन्शियल्स
  साधनांची क्रेडेन्शियल्स Foundry
- **कनेक्शनमध्ये.** राहतात; एजंट कोडमध्ये नाहीत **किंवा**, फाइलमध्ये. प्लॅटफॉर्म रनटाइममध्ये त्यांचा पुरवठा करतो आणि टोकन रिफ्रेश करतो.
  गार्डरेल्स `.env` RAI धोरण
- **मार्गे टूलबॉक्स आवृत्तीला नाव दिलेले जबाबदार-AI धोरण जोडा (. ते).** टूलबॉक्स स्तरावर
  `policies.rai_config.rai_policy_name`चालते **कोणत्याही**, मॉडेल-स्तरीय सामग्री फिल्टरपासून स्वतंत्रपणे आणि साधनांचे इनपुट व आउटपुट तपासते.
  MCP मंजुरी
- **प्रति-साधन धोरणाची माहिती देते. टूलबॉक्स एंडपॉइंट.** `tools/list` अडवत **नाही**
  मंजुरीची मागणी `tools/call` करण्यासाठी `require_approval="always"`: प्रत्येक कॉलपूर्वी **एजंट रनटाइमने** थांबून वापरकर्त्याच्या निर्णयाची वाट पाहिली पाहिजे. अडॅप्टरच्या मेटाडेटा धोरणाऐवजी सरसकट “कधीही मंजुरी आवश्यक नाही” असे लागू करू नका. पहा:
  साधन मंजुरी लागू करा
  खाजगी नेटवर्किंग [टूलबॉक्स एंटरप्राइझसाठी व्हर्च्युअल नेटवर्क कॉन्फिगरेशनला समर्थन देतो, ज्यामुळे](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **नेटवर्कमधील वाहतूक तिथेच ठेवता येते..** दृश्यता
  साधनांची केंद्रीय कॅटलॉगमध्ये नोंद असल्यामुळे, कोणती साधने
- **अस्तित्वात आहेत आणि ती कोण वापरते याची यादी अखेर मिळते..** प्रत्यक्ष सराव
  धडा 4 चे पुनर्रचना करा

---

## धडा 4 मधील एजंट Microsoft Learn MCP साधन हार्डकोड करतो. ते साधन

1. **टूलबॉक्समध्ये हलवून.** टूलबॉक्स consumer एंडपॉइंटकडे
   वळवण्याची रूपरेषा मांडा. मध्ये काय बदलते `agent-tools` ? तेथे काय राहात नाही? `main.py` आवृत्ती वाढीचे नियोजन करा
   पाच एजंट वापरत असलेल्या लाइव्ह टूलबॉक्समध्ये तुम्हाला Web Search साधन जोडायचे आहे. `main.py`तयार करा → चाचणी करा → बढती द्या हा क्रम स्पष्ट करा आणि त्या पाचपैकी कोणत्याही एजंटला पुन्हा तैनातीची गरज का नाही ते सांगा.
2. **प्रमाणीकरण ओळखी निवडा.** OAuth-आधारित MCP साधनाला
   टूलबॉक्सद्वारे कॉल करणाऱ्या होस्टेड एजंटसाठी, कोणत्या ओळखींना
   Foundry User
3. **भूमिका आवश्यक आहे आणि का ते सांगा..** गार्डरेल कुठे लागू करायचे
   मॉडेल-स्तरीय सामग्री फिल्टर आणि **टूलबॉक्स गार्डरेलमधील फरक स्पष्ट करा आणि टूलबॉक्स गार्डरेलची खास गरज असलेले एक उदाहरण द्या.** संबंधित: स्किल्स
4. **टूलबॉक्स.** साधने सामायिक करतो
   एजंट ज्या गोष्टी कॉल करू शकतो त्या

---

## . तर

स्किल **सामायिक करते** (सूचना)एजंट ज्या ज्ञानसंचाचे अनुसरण करतो त्याचे आवृत्तीबद्ध पॅकेज **धडा 14** पूर्वावलोकन **या दोन्हींची तुलना करतो आणि स्किल कशी तयार व आवृत्तीबद्ध करायची ते दाखवतो.** (संसाधने). [Foundry मध्ये टूलबॉक्स तयार करा, तपासा आणि डिप्लॉय करा](../lesson-14-memory-and-skills/README.md) (टूल कॅटलॉग — Foundry Agent Service) Microsoft Agent Framework — Microsoft Foundry provider

---

## टूल्स

- [गार्डरेल्सचा आढावा](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [VS Code मध्ये Foundry सह सुरुवात करा](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Toolkit (Model Context Protocol)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Foundry Agent Service चा आढावा](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Foundry Agent Service मधील प्रॉम्प्ट एजंट (प्रॉम्प्ट एजंटसह Microsoft Copilot harness वापरा)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [पूर्वावलोकन](https://modelcontextprotocol.io/)
- [Microsoft Copilot harness ची घोषणा आणि होस्टेड-एजंटची लवचिकता](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Copilot Studio मधील Microsoft Copilot harness द्वारे समर्थित एजंट्स](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [संसाधने (Foundry मध्ये टूलबॉक्स तयार करा, तपासा आणि डिप्लॉय करा)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [टूल कॅटलॉग — Foundry Agent Service](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Agent Framework — Microsoft Foundry provider](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot साठी घोषणात्मक आणि सानुकूल इंजिन एजंट्सची तुलना](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service सह Microsoft Agent Framework चे एकत्रीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**मागील:** [धडा 5 — उत्पादनासाठी होस्ट केलेले एजंट्स](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **पुढील:** [धडा 7 — बहु-एजंट आणि A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->