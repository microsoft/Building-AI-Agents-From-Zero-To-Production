# धडा ७: बहु-एजंट ऑर्केस्ट्रेशन आणि एजंट-टू-एजंट (A2A)

द्वारे [धडा ६](../lesson-6-toolbox/README.md) तुम्ही नियंत्रित साधने आणि होस्ट केलेले एजंट तयार करू शकता.
पण प्रत्यक्ष प्रणाली क्वचितच **एक** एजंट वापरतात. प्रमाण वाढत असताना, तुम्ही रचना करता **अनेक** एजंटची — काही तुमच्या
मालकीचे, काही इतर संघांच्या मालकीचे, तर काही पूर्णपणे इतर संस्थांमध्ये चालणारे. हा धडा याबद्दल आहे
एजंट एकत्र कसे काम करतात **याबद्दल**.

तुम्ही बहु-एजंट डिझाइनचा एक प्रकार आधीच पाहिला आहे
[धडा २ मधील `agent-orchestration.py`](../lesson-2-agent-development/README.md)मध्ये: **हँडऑफ**
पॅटर्न, ज्यामध्ये ट्रायेज एजंट तज्ज्ञांकडे विनंत्या पाठवतो **एकाच प्रक्रियेत**. हा धडा
एक पातळी वर जातो — **Agent-to-Agent (A2A)**, स्वतंत्र म्हणून चालणाऱ्या एजंटसाठीचा खुला प्रोटोकॉल
**नेटवर्क सेवा** आणि प्रक्रिया, संघ व संस्थांच्या सीमा ओलांडून एकमेकांना कॉल करतात.

## अध्ययन उद्दिष्टे

या धड्याच्या अखेरीस तुम्ही हे करू शकाल:

- यांमधील फरक स्पष्ट करणे **प्रक्रियेतील ऑर्केस्ट्रेशन** (हँडऑफ/वर्कफ्लो) आणि
  **Agent-to-Agent (A2A)** संवाद, आणि योग्य पर्याय निवडणे.
- A2A चे मूलभूत घटक वर्णन करणे: **Agent Card**, **कौशल्ये**, **कार्ये**, आणि **शोध**.
- **उपलब्ध करून देणे** Microsoft Agent Framework एजंटला A2A सेवा म्हणून `A2AExecutor`.
- **वापरणे** दूरस्थ एजंटचा नेटवर्कवरील समकक्ष म्हणून `A2AAgent`.
- A2A साठी एंटरप्राइझविषयक बाबी लागू करणे: **सुरक्षा, ओळख, प्रशासन, निरीक्षणक्षमता आणि खर्च**.

---

## पूर्वतयारी

1. पूर्ण केलेला [धडा २](../lesson-2-agent-development/README.md) (एजंट विकास आणि ऑर्केस्ट्रेशन).
2. साठी **सर्व्हर**, एक **Microsoft Foundry** प्रकल्प, ज्यामध्ये `gpt-5-codex` डिप्लॉयमेंट आहे, आणि
   **Azure CLI** सह प्रमाणीकरण केलेले `az login`. स्थानिक क्लायंटला Azure क्रेडेन्शियल्सची गरज नाही.
3. **Python 3.12+** अभ्यासक्रमाच्या अवलंबनांसह इन्स्टॉल केलेले (`python -m pip install -r requirements.txt`
   रिपॉझिटरीच्या रूटमधून). `agent-framework-a2a` **अॅडॅप्टर** पूर्व-प्रकाशन अवस्थेत आहे; या नमुन्यात वापरले आहे
   A2A Python SDK 1.x, त्याच्या `http-server` एक्स्ट्रा आणि HTTP सर्व्ह करण्यासाठी Uvicorn सह.
4. सेट करा `FOUNDRY_PROJECT_ENDPOINT` रूटमध्ये `.env`. तुमच्या कोडिंग डिप्लॉयमेंटचे नाव सानुकूल असल्यास, सेट करा
   त्या नावावर; डीफॉल्ट नाव आहे `FOUNDRY_CODING_MODEL` ; डीफॉल्ट नाव आहे `gpt-5-codex`.

---

## १. एजंट एकत्र काम करण्याचे दोन मार्ग

एकच “बहु-एजंट” पॅटर्न नसतो. तुमच्या **सीमेला**:

| पॅटर्न | एजंट कुठे चालतात | ते कसे जोडले जातात | कधी वापरावे |
|---------|------------------|------------------|----------|
| **हँडऑफ / वर्कफ्लो** (धडा २) | एक प्रक्रिया, एक कोडबेस | मेमरीतील ग्राफ (`HandoffBuilder`, `WorkflowBuilder`) | सर्व एजंट तुमच्या मालकीचे असून तुम्ही त्यांना एकत्र डिप्लॉय करता. |
| **Agent-to-Agent (A2A)** (हा धडा) | स्वतंत्र सेवा, स्वतंत्र जीवनचक्रे | खुला **A2A प्रोटोकॉल** HTTP वरून, शोधले जाते **Agent Cards द्वारे** | एजंट वेगवेगळ्या संघांच्या मालकीचे असतात/संस्था स्वतंत्रपणे प्रमाण वाढवतात किंवा वेगवेगळ्या फ्रेमवर्कमध्ये लिहिल्या जातात. |

हँडऑफ म्हणजे **अॅप्लिकेशनमधील रूटिंग**. A2A म्हणजे **एजंटना स्वतंत्र
सेवा म्हणून एकत्र करणे** — फंक्शन कॉल्समधून मायक्रोसर्व्हिसेसकडे जाण्याच्या एजंट-संबंधित समकक्ष.

तुम्ही येथे तयार करत असलेले सानुकूल बहु-एजंट ऑर्केस्ट्रेशन आणि नेटवर्कवरील A2A समकक्ष, Foundry मधील
**होस्ट केलेल्या एजंटच्या** मार्गात बसतात; Microsoft 365 Copilot **सानुकूल इंजिन एजंट** देखील समर्थन करतात
एजंट-टू-एजंट परिस्थितींना.
Foundry मधील Microsoft Copilot हार्नेस **(पूर्वावलोकन)** अंगभूत सबएजंटकडे काम सोपवू शकते, पण
ही स्वतंत्रपणे डिप्लॉय केलेल्या, नेटवर्कवरील A2A समकक्षांसारखी सीमा नाही.
Foundry चे [व्यवस्थापित A2A साधन](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
दूरस्थ एजंटना **कॉल करण्याचा** वेगळा मार्ग आहे: `a2a` प्रोटोकॉल 1.0 साठी सर्वसाधारणपणे उपलब्ध आहे;
`a2a_preview` प्रोटोकॉल 0.3 साठी पूर्वावलोकन सुरू आहे. येथे तुम्ही स्वतः **सर्व्हर आणि क्लायंट चालवता**;
नमुन्यात यापैकी कशाचेही डिप्लॉयमेंट केलेले नाही.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **ते एकत्र रचना करतात.** तुम्ही तयार केलेल्या ऑर्केस्ट्रेटरमध्ये `HandoffBuilder` असू शकतात **दूरस्थ A2A एजंट**
> सहभागी म्हणून — प्रक्रियेतील रूटिंग अशा सेवांकडे, ज्या कुठेही चालू शकतात.

---

## २. A2A चे मूलभूत घटक

A2A हा **खुला प्रोटोकॉल** (Microsoft-विशिष्ट नाही), त्यामुळे A2A एजंटचा वापर Microsoft
Agent Framework, LangGraph, सानुकूल कोड किंवा दुसऱ्या कंपनीच्या स्टॅकद्वारे करता येतो. चार संकल्पना महत्त्वाच्या आहेत:

- **Agent Card** — एक लहान JSON दस्तऐवज, येथे प्रकाशित केलेला
  `/.well-known/agent-card.json`, जो एजंटचे **नाव, वर्णन, URL, आवृत्ती,
  कौशल्ये आणि क्षमता**. यामुळे क्लायंटला **शोधता येते** की दूरस्थ एजंट काय करू शकतो.
- **कौशल्ये** — एजंट काय करू शकतो याची घोषित यादी (`id`, `name`, `description`, `tags`,
  `examples`). क्लायंट (आणि मॉडेल्स) एजंटला कॉल करायचा का हे ठरवण्यासाठी यांचा वापर करतात.
- **कार्ये** — सेवा संदेश थेट परत करू शकते किंवा विनंतीचा मागोवा **कार्य** (सबमिट केले →
  काम सुरू → पूर्ण/अयशस्वी)अशा स्थितींसह ठेवू शकते. हा सर्व्हर कार्ये मेमरीत ठेवतो आणि एजंटचा
  स्ट्रीम केलेला मजकूर **आर्टिफॅक्ट**: म्हणून प्रकाशित करतो—पूर्ण झालेल्या कार्यातून क्लायंट वाचत असलेले आउटपुट.
- **शोध** — फक्त URL दिलेला क्लायंट Agent Card मिळवतो आणि एजंटला कसे कॉल करायचे हे जाणून घेतो.

---

## ३. एजंटला A2A सेवा म्हणून उपलब्ध करा — `a2a_server.py`

ही **तयार करण्याची/सर्व्ह करण्याची** बाजू कोडिंग असिस्टंटला याने गुंडाळते `A2AExecutor`. मध्ये
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` दोन गोष्टी करतो. प्रथम, त्याचा Agent Card
घोषित करतो `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: क्लायंट
संदेश कुठे पाठवायचा आणि तो कसा एन्कोड करायचा हे दोन्ही शिकतो. दुसरे म्हणजे, सर्व्हर दोन रूट जोडतो:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

लक्षात घ्या, एजंटचा कोड **बदललेला नाही** — `A2AExecutor` तुमच्या विद्यमान एजंटला प्रोटोकॉलशी जुळवतो.
नमुन्यातील `FoundryTextExecutor` Responses स्ट्रीममधील एक तपशील जतन करतो: अंतिम
मजकूर स्नॅपशॉट **त्याऐवजी वापरला जातो** उत्तर दुसऱ्यांदा जोडण्याऐवजी स्ट्रीममधील तुकड्यांची.
Agent Card मुळेच तो **शोधता येण्याजोगा** कोणत्याही A2A क्लायंटसाठी बनतो.

---

## ४. दूरस्थ एजंट वापरा — `a2a_client.py`

ही **वापरण्याची** बाजू दूरस्थ एजंटशी जोडते **URL द्वारे**, त्याचा Agent Card मिळवते आणि त्याला
स्थानिक एजंटप्रमाणेच कॉल करते. पहा [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

येथे `url` विश्वसनीय सर्व्हरचा बेस URL आहे. फक्त `url` पास केल्यास `A2AAgent` तयार होईल
प्रकाशित कार्ड मिळवण्याऐवजी एक किमान कार्ड.

A2A चा हाच मुख्य मुद्दा आहे: कॉल करणाऱ्याच्या बाजूने दूरस्थ एजंट इतर कोणत्याही
`agent_framework` एजंटप्रमाणे वागतो, त्यामुळे तुम्ही त्याला वर्कफ्लोमध्ये समाविष्ट करू शकता किंवा त्याच्याकडे काम सोपवू शकता — जरी तो चालत असला तरी
वेगळ्या प्रक्रियेत, वेगळ्या मशीनवर आणि वेगळ्या संघाच्या मालकीचा.

### सुरुवातीपासून शेवटपर्यंत चालवा

या कमांड्स **रिपॉझिटरीच्या रूटमधून**, दोन्ही टर्मिनलमध्ये अभ्यासक्रमाचे वातावरण वापरून चालवा.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

कोडिंग असिस्टंटचे उत्तर A2A प्रोटोकॉलद्वारे येताना तुम्हाला दिसेल. प्रकाशित Agent Card पाहण्यासाठी ब्राउझरमध्ये उघडा
`http://localhost:9000/.well-known/agent-card.json` .
पोर्ट 9000 व्यस्त असल्यास, दोन्ही ठिकाणी बदला `A2A_PORT` आणि `A2A_SERVER_URL` मध्ये `.env`. `A2A_HOST`
लूपबॅकवर ठेवा: डेमोमध्ये **प्रमाणीकरण नाही**. Ctrl+C वापरून सर्व्हर थांबवा.

**Azure शिवाय:** चालवा `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
चाचणी उपलब्ध लूपबॅक पोर्टवर सर्व्हर सुरू करते, Agent Card शोधते आणि प्रत्यक्ष
JSON-RPC विनंती पाठवते `A2AAgent`. मॉडेलवर आधारित एजंटऐवजी फक्त एक निर्धारक एजंट वापरला आहे.

---

## ५. एंटरप्राइझविषयक बाबी

एजंटना नेटवर्क सेवा बनवल्याने कोणत्याही वितरित प्रणालीप्रमाणेच चिंता निर्माण होतात —
आणि काही AI-विशिष्ट बाबीही:

- **ओळख आणि प्रमाणीकरण.** Agent Card मधील `security_schemes` आणि `security_requirements`
  **यांचे वर्णन करतात**, पण प्रमाणीकरण लागू करत नाहीत. डिप्लॉय करण्यापूर्वी प्रमाणीकरण लागू करा आणि
  प्रत्येक कॉलरच्या कार्याला आणि संदर्भ ID ना अधिकृतता द्या. क्लायंट क्रेडेन्शियल्स जोडू शकतात
  `auth_interceptor`; नेटवर्कवरील समकक्षांसाठी HTTPS आणि विश्वसनीय एजंट URL वापरा.
- **प्रशासन.** A2A सोबत एकत्र वापरा [धडा ६ मधील Toolbox](../lesson-6-toolbox/README.md): दूरस्थ
  एजंटला **A2A साधन** म्हणून नियंत्रित टूलबॉक्समध्ये प्रकाशित करता येते, जेणेकरून RBAC, क्रेडेन्शियल इंजेक्शन,
  आणि गार्डरेल धोरणे केंद्रस्थानी लागू होतील.
- **निरीक्षणक्षमता.** विनंती आता प्रक्रिया सीमा ओलांडते, त्यामुळे कॉलदरम्यान ट्रेसिंग पुढे चालू ठेवा.
  सक्षम करा [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) वर **दोन्ही** वर
  ऑर्केस्ट्रेटर आणि प्रत्येक दूरस्थ एजंट, जेणेकरून तुम्हाला सुरुवातीपासून शेवटपर्यंत एकच ट्रेस मिळेल.
- **आवृत्ती व्यवस्थापन.** Agent Card मध्ये `version`असते. त्याला API प्रमाणे हाताळा: भर घालणारे बदल सुरक्षित असतात;
  कौशल्याच्या करारात बदल करणाऱ्या बदलांसाठी नवीन आवृत्ती आणि वापरकर्त्यांसाठी स्थलांतराचा कालावधी आवश्यक असतो.
- **विश्वसनीयता.** दूरस्थ एजंट स्वतंत्रपणे अयशस्वी होतात. टाइमआउट सेट करा (`A2AAgent(timeout=...)`) आणि
  आंशिक अपयश हाताळा. `InMemoryTaskStore` रीस्टार्ट झाल्यावर कार्ये गमावते; उत्पादनातील प्रतिकृतींसाठी आवश्यक आहे
  मालकी तपासण्यांसह सामायिक, टिकाऊ स्टोअर.
- **खर्च.** दूरस्थ एजंट शून्य, एक किंवा अनेक मॉडेल कॉल करू शकतो. एकाच वेळी अनेक एजंटकडे पाठवल्याने टोकन
  खर्च वाढू शकतो; अनेकांना प्रसारित करण्याऐवजी **एक** योग्य एजंटकडे रूट करणे पसंत करा.

एखाद्या समकक्षाला त्वरित कॉल करण्याऐवजी वेळापत्रक किंवा इव्हेंटनुसार नंतर चालणारा एजंट हवा असल्यास, पहा
[धडा १०: रूटीन](../lesson-10-routines/README.md) (पूर्वावलोकन).

---

## प्रत्यक्ष सराव

1. **दुसरी सेवा जोडा.** कॉपी करा `a2a_server.py` उपलब्ध करून देण्यासाठी **employee-search** एजंट पोर्टवर
   9001, त्याच्या स्वतंत्र Agent Card आणि कौशल्यांसह. दोन्ही चालवा आणि क्लायंटकडून प्रत्येकाला कॉल करा.
2. **दूरस्थ समकक्षांचे ऑर्केस्ट्रेशन करा.** एक छोटा `HandoffBuilder` (किंवा साधा राउटर) तयार करा, ज्याच्या सहभागी एजंटमध्ये
   दोन `A2AAgent`तुमच्या दोन सेवांकडे निर्देश करणारे एजंट असतील. क्वेरी योग्य एजंटकडे रूट करा.
3. **सुरक्षित करा.** जोडा `auth_interceptor` क्लायंटमध्ये आणि सर्व्हरवर बेअरर टोकन आवश्यक करा.
   टोकन नसल्यास काय बिघडते? उत्पादनात टोकन कुठे साठवाल?
4. **हँडऑफ विरुद्ध A2A.** दोन छोटे परिच्छेद लिहा: धडा २ मधील प्रक्रियेतील
   हँडऑफ कधी ठेवावा आणि A2A ची अतिरिक्त गुंतागुंत कधी योग्य ठरते? प्रत्येकाचे एक ठोस उदाहरण द्या.

---

## संसाधने

- [A2A एजंट स्वतः होस्ट करा — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [वर्कफ्लो क्षमता आणि बहु-एजंट ऑर्केस्ट्रेशन — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A प्रोटोकॉल तपशील](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service वरून A2A एंडपॉइंटशी कनेक्ट व्हा](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service आढावा](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service मधील प्रॉम्प्ट एजंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजंटसह Microsoft Copilot हार्नेस वापरा (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot हार्नेसची घोषणा आणि होस्ट केलेल्या एजंटची लवचिकता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मधील Microsoft Copilot हार्नेसद्वारे समर्थित एजंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot साठी घोषणात्मक आणि सानुकूल इंजिन एजंटची तुलना करा](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service सह Microsoft Agent Framework एकत्रीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework वापरून दूरस्थ A2A एजंटशी कनेक्ट व्हा](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**मागील:** [धडा ६ — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->