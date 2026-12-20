# पाठ 7: बहु-एजेंट ऑर्केस्ट्रेशन और एजेंट-से-एजेंट (A2A)

लेखक [पाठ 6](../lesson-6-toolbox/README.md) आप नियंत्रित टूल और होस्ट किए गए एजेंट बना सकते हैं।
लेकिन वास्तविक सिस्टम में शायद ही कभी **एक** एजेंट होता है। जैसे-जैसे आप विस्तार करते हैं, आप संयोजित करते हैं **कई** एजेंट — कुछ आपके
स्वामित्व में, कुछ अन्य टीमों के स्वामित्व में, और कुछ पूरी तरह अलग संगठनों में चलते हैं। यह पाठ इस बारे में है
कि एजेंट कैसे काम करते हैं **एक साथ**.

आप बहु-एजेंट डिज़ाइन का एक रूप पहले ही देख चुके हैं
[पाठ 2 के `agent-orchestration.py`](../lesson-2-agent-development/README.md)में: **हैंडऑफ़**
पैटर्न, जिसमें एक ट्रायेज एजेंट विशेषज्ञ एजेंटों को अनुरोध भेजता है **एक ही प्रक्रिया के भीतर**. यह पाठ एक
स्तर ऊपर जाता है — यानी **एजेंट-से-एजेंट (A2A)**, स्वतंत्र रूप से चलने वाले एजेंटों के लिए खुला प्रोटोकॉल
**नेटवर्कयुक्त सेवाओं** और जो प्रक्रियाओं, टीमों तथा संगठनों की सीमाओं के पार एक-दूसरे को कॉल करते हैं।

## सीखने के उद्देश्य

इस पाठ के अंत तक आप यह कर सकेंगे:

- इनके बीच का अंतर समझाना **प्रक्रिया के भीतर ऑर्केस्ट्रेशन** (हैंडऑफ़/वर्कफ़्लो) और
  **एजेंट-से-एजेंट (A2A)** संचार का वर्णन करना और उचित विकल्प चुनना।
- A2A के मूल घटकों का वर्णन करना: **एजेंट कार्ड**, **कौशल**, **कार्य**, और **खोज**.
- **उपलब्ध कराना** Microsoft Agent Framework एजेंट को A2A सेवा के रूप में `A2AExecutor`.
- **उपयोग करना** नेटवर्कयुक्त पीयर के रूप में दूरस्थ एजेंट को `A2AAgent`.
- A2A पर एंटरप्राइज़ संबंधी विचार लागू करना: **सुरक्षा, पहचान, गवर्नेंस, ऑब्ज़र्वेबिलिटी और लागत**.

---

## पूर्वापेक्षाएँ

1. पूरा किया हुआ [पाठ 2](../lesson-2-agent-development/README.md) (एजेंट विकास और ऑर्केस्ट्रेशन).
2. के लिए **सर्वर**, एक **Microsoft Foundry** प्रोजेक्ट, जिसमें `gpt-5-codex` डिप्लॉयमेंट हो, और
   **Azure CLI** से प्रमाणित किया गया हो `az login`। स्थानीय क्लाइंट को Azure क्रेडेंशियल की ज़रूरत नहीं है।
3. **Python 3.12+** में कोर्स की डिपेंडेंसी इंस्टॉल की हुई हों (`python -m pip install -r requirements.txt`
   रिपॉज़िटरी के रूट से)। `agent-framework-a2a` **एडाप्टर** प्रीरिलीज़ है; इस उदाहरण में
   1.x A2A Python SDK का `http-server` एक्स्ट्रा और HTTP सर्व करने के लिए Uvicorn इस्तेमाल होता है।
4. सेट करें `FOUNDRY_PROJECT_ENDPOINT` रूट में `.env`। यदि आपके कोडिंग डिप्लॉयमेंट का कोई कस्टम
   नाम है, तो उसे सेट करें `FOUNDRY_CODING_MODEL` उस नाम पर; डिफ़ॉल्ट है `gpt-5-codex`.

---

## 1. एजेंटों के एक साथ काम करने के दो तरीके

बहु-एजेंट के लिए कोई एक ही पैटर्न नहीं है। वही चुनें जो आपकी **सीमा**:

| पैटर्न | एजेंट कहाँ चलते हैं | वे कैसे जुड़ते हैं | कब इस्तेमाल करें |
|---------|------------------|------------------|----------|
| **हैंडऑफ़ / वर्कफ़्लो** (पाठ 2) | एक प्रक्रिया, एक कोडबेस | इन-मेमरी ग्राफ़ (`HandoffBuilder`, `WorkflowBuilder`) | सभी एजेंट आपके स्वामित्व में हैं और आप उन्हें एक साथ डिप्लॉय करते हैं। |
| **एजेंट-से-एजेंट (A2A)** (यह पाठ) | अलग-अलग सेवाएँ, अलग-अलग जीवनचक्र | खुला **A2A प्रोटोकॉल** HTTP पर, जिसे इनके ज़रिए खोजा जाता है **एजेंट कार्ड** | एजेंटों का स्वामित्व अलग-अलग टीमों के पास होता है/संगठन, स्वतंत्र रूप से विस्तार करते हैं, या अलग-अलग फ़्रेमवर्क में लिखे गए हैं। |

हैंडऑफ़ का संबंध है **किसी एप्लिकेशन के भीतर रूटिंग से**. A2A का संबंध है **एजेंटों को इस रूप में संयोजित करने से
स्वतंत्र सेवाएँ** — यानी एजेंटों के लिए वही बदलाव, जो फ़ंक्शन कॉल से माइक्रोसर्विसेज़ की ओर जाने में होता है।

यहाँ आप जो कस्टम बहु-एजेंट ऑर्केस्ट्रेशन और नेटवर्कयुक्त A2A पीयर बनाते हैं, वे Foundry के
**होस्ट किए गए एजेंट** पथ में आते हैं; Microsoft 365 Copilot के **कस्टम इंजन एजेंट** भी समर्थन करते हैं
एजेंट-से-एजेंट परिदृश्यों का।
Microsoft Copilot हार्नेस **(पूर्वावलोकन)** Foundry में बिल्ट-इन सबएजेंट को काम सौंप सकता है, लेकिन
यह स्वतंत्र रूप से डिप्लॉय किए गए नेटवर्कयुक्त A2A पीयर जैसी सीमा नहीं है।
Foundry का [प्रबंधित A2A टूल](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
एक अलग तरीका है **कॉल करने का** दूरस्थ एजेंटों को: `a2a` प्रोटोकॉल 1.0 के लिए आम तौर पर उपलब्ध है;
`a2a_preview` प्रोटोकॉल 0.3 के लिए पूर्वावलोकन बना हुआ है। यहाँ आप स्वयं **सर्वर और क्लाइंट चलाते हैं**;
इस उदाहरण में इनमें से किसी को भी डिप्लॉय नहीं किया जाता।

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

> **वे संयोजित होते हैं.** आप जो ऑर्केस्ट्रेटर बनाते हैं `HandoffBuilder` में हो सकते हैं **दूरस्थ A2A एजेंट**
> प्रतिभागियों के रूप में — प्रक्रिया के भीतर रूटिंग उन सेवाओं तक, जो कहीं भी चल सकती हैं।

---

## 2. A2A के मूल घटक

A2A एक **खुला प्रोटोकॉल** (जो Microsoft-विशिष्ट नहीं है)इसलिए Microsoft
Agent Framework, LangGraph, कस्टम कोड या किसी अन्य कंपनी के स्टैक से A2A एजेंट का उपयोग किया जा सकता है। चार अवधारणाएँ महत्वपूर्ण हैं:

- **एजेंट कार्ड** — एक छोटा JSON दस्तावेज़, जो यहाँ प्रकाशित होता है
  `/.well-known/agent-card.json`और एजेंट का **नाम, विवरण, URL, संस्करण,
  कौशल और क्षमताएँ बताता है**. इससे क्लाइंट यह **खोजता है** कि दूरस्थ एजेंट क्या कर सकता है।
- **कौशल** — एजेंट द्वारा किए जा सकने वाले घोषित कार्य (`id`, `name`, `description`, `tags`,
  `examples`)। क्लाइंट (और मॉडल) इनका उपयोग यह तय करने के लिए करते हैं कि एजेंट को कॉल करना है या नहीं।
- **कार्य** — कोई सेवा सीधे संदेश लौटा सकती है या अनुरोध को इस रूप में ट्रैक कर सकती है **कार्य** (सबमिट किया गया →
  काम जारी → पूरा हुआ/विफल)। यह सर्वर कार्यों को मेमरी में ट्रैक करता है और एजेंट के
  स्ट्रीम किए गए टेक्स्ट को एक **आर्टिफ़ैक्ट**: के रूप में प्रकाशित करता है, जिसे क्लाइंट पूरे हुए कार्य से पढ़ता है।
- **खोज** — केवल URL दिए जाने पर क्लाइंट एजेंट कार्ड प्राप्त करता है और जान जाता है कि एजेंट को कैसे कॉल करना है।

---

## 3. किसी एजेंट को A2A सेवा के रूप में उपलब्ध कराना — `a2a_server.py`

यह **बनाने/और सर्व करने** वाला पक्ष कोडिंग असिस्टेंट को इसके साथ लपेटता है `A2AExecutor`।
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` में उसका एजेंट कार्ड दो काम करता है। पहला, यह
घोषित करता है `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`कि क्लाइंट
को संदेश कहाँ भेजना है और उसे किस तरह एन्कोड करना है। दूसरा, सर्वर दो रूट माउंट करता है:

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

ध्यान दें कि एजेंट का कोड **बदला नहीं गया है** — `A2AExecutor` यह आपके मौजूदा एजेंट को प्रोटोकॉल के अनुकूल बनाता है।
इस उदाहरण का `FoundryTextExecutor` Responses स्ट्रीम का एक विवरण सुरक्षित रखता है: अंतिम
टेक्स्ट स्नैपशॉट **की जगह लेता है** स्ट्रीम किए गए अंशों की, न कि उत्तर को दूसरी बार जोड़ता है।
एजेंट कार्ड से ही वह **खोजने योग्य** बनता है, किसी भी A2A क्लाइंट के लिए।

---

## 4. दूरस्थ एजेंट का उपयोग करना — `a2a_client.py`

यह **उपयोग करने** वाला पक्ष किसी दूरस्थ एजेंट से जुड़ता है **URL के ज़रिए**, उसका एजेंट कार्ड प्राप्त करता है और उसे कॉल करता है
बिल्कुल स्थानीय एजेंट की तरह। देखें [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

यहाँ `url` विश्वसनीय सर्वर का बेस URL है। केवल `url` देने पर `A2AAgent` एक न्यूनतम कार्ड बनाया जाएगा
प्रकाशित कार्ड प्राप्त करने के बजाय।

A2A का यही पूरा उद्देश्य है: कॉल करने वाले पक्ष से दूरस्थ एजेंट किसी भी अन्य
`agent_framework` एजेंट की तरह व्यवहार करता है, इसलिए आप उसे वर्कफ़्लो में शामिल कर सकते हैं या उसे काम सौंप सकते हैं — भले ही वह चलता हो
किसी अलग प्रक्रिया में, किसी अलग मशीन पर और किसी अलग टीम के स्वामित्व में।

### शुरू से अंत तक चलाएँ

ये कमांड चलाएँ **रिपॉज़िटरी के रूट से**, दोनों टर्मिनलों में कोर्स का एनवायरनमेंट इस्तेमाल करके।

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

आप देखेंगे कि कोडिंग असिस्टेंट का उत्तर A2A प्रोटोकॉल के ज़रिए आता है। प्रकाशित एजेंट कार्ड देखने के लिए ब्राउज़र में खोलें
`http://localhost:9000/.well-known/agent-card.json` ।
यदि पोर्ट 9000 व्यस्त है, तो दोनों जगह बदलें `A2A_PORT` और `A2A_SERVER_URL` को `.env`। इसे `A2A_HOST`
लूपबैक पर ही रखें: डेमो में **कोई प्रमाणीकरण नहीं है**. सर्वर रोकने के लिए Ctrl+C दबाएँ।

**Azure के बिना:** चलाएँ `python -m unittest discover -s tests -p test_toolbox_a2a.py`। A2A
टेस्ट उपलब्ध लूपबैक पोर्ट पर सर्वर शुरू करता है, एजेंट कार्ड खोजता है और एक वास्तविक
JSON-RPC अनुरोध इसके माध्यम से भेजता है `A2AAgent`। केवल मॉडल-आधारित एजेंट की जगह एक नियतात्मक एजेंट इस्तेमाल किया जाता है।

---

## 5. एंटरप्राइज़ संबंधी विचार

एजेंटों को नेटवर्कयुक्त सेवाओं में बदलने पर वितरित सिस्टम जैसी ही चिंताएँ सामने आती हैं —
साथ ही AI से जुड़ी कुछ और चिंताएँ भी:

- **पहचान और प्रमाणीकरण.** एजेंट कार्ड के `security_schemes` और `security_requirements`
  **का वर्णन करते हैं**, लेकिन वे प्रमाणीकरण लागू नहीं करते। डिप्लॉय करने से पहले प्रमाणीकरण लागू करें और
  हर कॉलर के कार्य और संदर्भ ID को अधिकृत करें। क्लाइंट क्रेडेंशियल संलग्न कर सकते हैं
  `auth_interceptor`; नेटवर्कयुक्त पीयर के लिए HTTPS और विश्वसनीय एजेंट URL इस्तेमाल करें।
- **गवर्नेंस.** A2A को इसके साथ जोड़ें [पाठ 6 के Toolbox](../lesson-6-toolbox/README.md)से: दूरस्थ
  एजेंट को एक **A2A टूल** के रूप में नियंत्रित टूलबॉक्स में प्रकाशित किया जा सकता है, ताकि RBAC, क्रेडेंशियल इंजेक्शन,
  और गार्डरेल नीतियाँ केंद्रीय रूप से लागू हों।
- **ऑब्ज़र्वेबिलिटी.** अब अनुरोध प्रक्रिया की सीमाएँ पार करता है, इसलिए कॉल के दौरान ट्रेसिंग आगे भेजें।
  सक्षम करें [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) को **दोनों** —
  ऑर्केस्ट्रेटर और हर दूरस्थ एजेंट पर, ताकि आपको शुरू से अंत तक एक ही ट्रेस मिले।
- **संस्करण निर्धारण.** एजेंट कार्ड में एक `version`है। इसे API की तरह लें: अतिरिक्त बदलाव सुरक्षित हैं;
  किसी कौशल के अनुबंध में बदलाव के लिए नया संस्करण और उपभोक्ताओं के लिए माइग्रेशन अवधि चाहिए।
- **विश्वसनीयता.** दूरस्थ एजेंट स्वतंत्र रूप से विफल हो सकते हैं। टाइमआउट सेट करें (`A2AAgent(timeout=...)`) और
  आंशिक विफलता को संभालें। `InMemoryTaskStore` रीस्टार्ट होने पर कार्य खो देता है; प्रोडक्शन रेप्लिकाओं के लिए ज़रूरी है
  स्वामित्व जाँचों वाला साझा, टिकाऊ स्टोर।
- **लागत.** दूरस्थ एजेंट शून्य, एक या कई मॉडल कॉल कर सकता है। फ़ैन-आउट से टोकन
  खर्च कई गुना बढ़ सकता है; कई एजेंटों को प्रसारित करने के बजाय **एक** उपयुक्त एजेंट को रूट करना बेहतर है।

यदि किसी एजेंट को तुरंत पीयर को कॉल करने के बजाय बाद में किसी शेड्यूल या इवेंट पर चलाना हो, तो देखें
[पाठ 10: रूटीन](../lesson-10-routines/README.md) (पूर्वावलोकन).

---

## अभ्यास

1. **दूसरी सेवा जोड़ें.** कॉपी करें `a2a_server.py` ताकि **employee-search** एजेंट को पोर्ट
   9001 पर अपने एजेंट कार्ड और कौशल के साथ उपलब्ध कराया जा सके। दोनों चलाएँ और क्लाइंट से हर एक को कॉल करवाएँ।
2. **दूरस्थ पीयर का ऑर्केस्ट्रेशन.** एक छोटा `HandoffBuilder` (या सादा राउटर) बनाएँ, जिसके प्रतिभागियों
   में दो `A2AAgent`आपकी दोनों सेवाओं की ओर इंगित करने वाले s शामिल हों। क्वेरी को सही सेवा तक रूट करें।
3. **इसे सुरक्षित करें.** एक `auth_interceptor` क्लाइंट में जोड़ें और सर्वर पर bearer token अनिवार्य करें।
   टोकन मौजूद न होने पर क्या विफल होता है? प्रोडक्शन में टोकन कहाँ रखेंगे?
4. **हैंडऑफ़ बनाम A2A.** दो छोटे अनुच्छेद लिखें: आप पाठ 2 के प्रक्रिया के भीतर वाले
   हैंडऑफ़ को कब बनाए रखेंगे, और A2A की अतिरिक्त जटिलता कब उचित होगी? हर एक का ठोस उदाहरण दें।

---

## संसाधन

- [A2A एजेंट स्वयं होस्ट करें — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [वर्कफ़्लो क्षमताएँ और बहु-एजेंट ऑर्केस्ट्रेशन — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A प्रोटोकॉल विनिर्देश](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service से A2A एंडपॉइंट से कनेक्ट करें](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service का परिचय](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service में प्रॉम्प्ट एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजेंट के साथ Microsoft Copilot हार्नेस का उपयोग करें (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot हार्नेस की घोषणा और होस्ट किए गए एजेंट की मज़बूती](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio में Microsoft Copilot हार्नेस द्वारा संचालित एजेंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot के लिए घोषणात्मक और कस्टम इंजन एजेंट की तुलना करें](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework का Foundry Agent Service के साथ एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework के साथ दूरस्थ A2A एजेंटों से कनेक्ट करें](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**पिछला:** [पाठ 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->