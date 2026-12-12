# पाठ 6: Microsoft Toolbox — एजेंटों के लिए नियंत्रित टूल

द्वारा [पाठ 5](../lesson-5-hosted-agents-production/README.md) में चलता है
उत्पादन में, आपके संगठन की ज़रूरतों के अनुरूप स्टोरेज और गवर्नेंस व्यवस्था के साथ। लेकिन
पाठ 4 के एजेंट पर फिर से गौर करें: हर टूल **हार्डकोड** किया गया था `main.py` — Microsoft Learn MCP URL,
फ़ाइल-खोज वेक्टर स्टोर वगैरह। यह एक एजेंट के लिए कारगर है। लेकिन यह **नहीं** करता
दर्जनों एजेंटों और टीमों वाले संगठन के लिए।

इस पाठ में **Microsoft Toolbox**: का परिचय दिया गया है—यह Foundry का वह तरीका है जिससे आप चुने हुए
टूल **एक बार**, केंद्रीय रूप से प्रबंधित **कर सकते हैं**, और किसी भी एजेंट को एक **एकल,
नियंत्रित एंडपॉइंट के ज़रिए उपलब्ध करा सकते हैं**. Toolbox सेवा [आम तौर पर उपलब्ध है](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
अलग-अलग टूल और क्लाइंट इंटीग्रेशन की रिलीज़ स्थिति अलग हो सकती है।

## सीखने के उद्देश्य

इस पाठ के अंत तक आप यह कर सकेंगे:

- बताएँ कि Toolbox टूल्स के बिखराव की किस समस्या का समाधान करता है।
- वर्णन करें कि Toolbox टूल कैसे बनाएँ, खोजें, उपयोग करें और नियंत्रित करें।
- **बनाएँ** Foundry SDK से Toolbox का एक संस्करण।
- **उपयोग करें** एक MCP एंडपॉइंट के ज़रिए, स्थानीय Microsoft Agent Framework एजेंट से Toolbox का।
- उपयोग करें **वर्ज़निंग** की मदद से एजेंट कोड में बदलाव या री-डिप्लॉय किए बिना टूल में बदलाव जारी करने के लिए।
- लागू करें **गवर्नेंस**: RBAC, क्रेडेंशियल इंजेक्शन और गार्डरेल (RAI) नीतियाँ।

---

## पूर्वापेक्षाएँ

1. पूरा किया हुआ [पाठ 4](../lesson-4-agentdeployment/README.md) और बेहतर होगा कि
   [पाठ 5](../lesson-5-hosted-agents-production/README.md).
2. एक **Microsoft Foundry** प्रोजेक्ट, जिसमें Toolbox संसाधन बनाने और प्रबंधित करने की अनुमति हो।
3. **Azure CLI** प्रमाणित: `az login`. नमूना टोकन का अनुरोध करता है
   `https://ai.azure.com/.default` आपकी डेवलपर पहचान का उपयोग करके।
4. **Python 3.12+** और पाठ्यक्रम की निर्भरताएँ इंस्टॉल की हुई हों (`python -m pip install -r requirements.txt`
   रिपॉज़िटरी के रूट से).
5. एक मॉडल डिप्लॉयमेंट (उदाहरण के लिए `gpt-5.1`)। रूट में `.env`सेट करें `FOUNDRY_PROJECT_ENDPOINT`
   को अपने प्रोजेक्ट एंडपॉइंट पर और `FOUNDRY_MODEL` को **डिप्लॉयमेंट नाम पर**.

---

## 1. समस्या: टूल्स का बिखराव

एक एजेंट कई टूल पर निर्भर हो सकता है—REST API, MCP सर्वर, कनेक्टर और फ़्लो—और हर एक
का अपना प्रमाणीकरण मॉडल और स्वामित्व वाली टीम होती है। संगठन में विस्तार करने पर:

- टीमें **एक ही टूल को फिर से बनाती हैं** अलग-अलग।
- **क्रेडेंशियल की प्रतियाँ बन जाती हैं** अलग-अलग एजेंटों और रिपॉज़िटरी में।
- **गवर्नेंस असंगत हो जाता है** — हर एजेंट (नीति लागू करता है) या उसे अपने स्तर पर भूल जाता है।
- दिखती है **बहुत कम जानकारी** कि कौन-से टूल मौजूद हैं या उनका उपयोग कौन कर रहा है।

डेवलपर अटक जाते हैं—मॉडल सक्षम न होने के कारण नहीं, बल्कि इसलिए कि **टूल इंटीग्रेशन ही
अड़चन बन जाता है**.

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

एंटरप्राइज़ के पास पहले से इंफ़्रास्ट्रक्चर मौजूद है—गेटवे, क्रेडेंशियल वॉल्ट, नीतियाँ और ऑब्ज़र्वेबिलिटी।
जो चीज़ नहीं थी, वह डेवलपर अनुभव था जो इन सबको किसी ऐसी चीज़ में पैकेज करे जो **दोबारा इस्तेमाल की जा सके,
खोजी जा सके और डिफ़ॉल्ट रूप से नियंत्रित हो**. यही Toolbox है।

---

## 2. Toolbox क्या है

एक **Toolbox** एक **प्रबंधित Foundry संसाधन**. है। आप चुने हुए टूल का सेट एक बार परिभाषित करते हैं, उन्हें
Foundry में केंद्रीय रूप से प्रबंधित करते हैं और इनके ज़रिए उपलब्ध कराते हैं **एक MCP-संगत एंडपॉइंट** जिसका कोई भी
एजेंट उपयोग कर सकता है। रनटाइम पर प्लेटफ़ॉर्म संभालता है **क्रेडेंशियल इंजेक्शन, टोकन रीफ़्रेश और
एंटरप्राइज़ नीति का प्रवर्तन**.

क्योंकि Toolbox एक प्रबंधित संसाधन है, इसलिए आप टूल जोड़, हटा या फिर से कॉन्फ़िगर कर सकते हैं **बिना
अपने एजेंट का कोड बदले** — एजेंट हमेशा उसी एंडपॉइंट से कनेक्ट होता है।

यह [Toolbox का परिचय](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
टूल के साथ काम करने के चार तरीके बताता है:

| स्तंभ | यह क्या सक्षम करता है |
|--------|-----------------|
| **बनाना** | टूल चुनें, उनके कनेक्शन कॉन्फ़िगर करें और एक संस्करण प्रकाशित करें। |
| **खोजना** | हर मॉडल अनुरोध में सभी परिभाषाएँ सूचीबद्ध किए बिना प्रासंगिक टूल खोजने के लिए टूल सर्च का उपयोग करें। |
| **उपयोग करना** | टूल खोजने और कॉल करने के लिए किसी एजेंट को एक MCP-संगत एंडपॉइंट से कनेक्ट करें। |
| **गवर्न करना** | एक्सेस, नीतियाँ और संस्करण का प्रमोशन केंद्रीय रूप से प्रबंधित करें। |

उपयोग का इंटरफ़ेस **खुला है**: कोई भी MCP-संगत रनटाइम या क्लाइंट Toolbox का उपयोग कर सकता है—
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio या
कस्टम कोड।

Toolbox अलग-अलग प्रकार के एजेंटों के बीच साझा किए जा सकते हैं, ये केवल होस्ट किए गए एजेंटों के लिए नहीं हैं।
Microsoft Copilot harness का उपयोग करने वाला प्रॉम्प्ट एजेंट **(प्रीव्यू)** Toolbox को कॉल कर सकता है, लेकिन उसकी अपनी
इंस्टेंस पहचान को अलग से प्रोजेक्ट पर **Foundry User** भूमिका चाहिए, जो आपकी उपयोगकर्ता भूमिका से अलग है।
यह भूमिका केवल एजेंट के मौजूद होने के बाद असाइन करें; देखें
[harness पहचान की पूर्वापेक्षाएँ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox में शामिल किए जा सकने वाले टूल प्रकार

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **एजेंट-से-एजेंट
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill संदर्भ (प्रीव्यू), साथ ही
**गार्डरेल (RAI) नीति** जो Toolbox स्तर पर लागू होती है।

> **सुझाव:** अलग-अलग नाम और स्पष्ट विवरण इस्तेमाल करें, ताकि मॉडल समान टूलों में अंतर कर सके।
> देखें [Toolbox गाइड](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> यह जानने के लिए कि किन टूल, क्षेत्रों, मॉडलों और क्लाइंट का समर्थन है।

---

## 3. Toolbox बनाएँ

पाठ्यक्रम के `azure-ai-projects` पैकेज के साथ उपयोग करें `project.toolboxes.create_version` और एक
Toolbox-विशिष्ट टूल क्लास। नीचे दिया गया उदाहरण केवल-पठन
Microsoft Learn दस्तावेज़ खोज वाला एक संस्करण प्रकाशित करता है। **इसे चलाने पर आपके Foundry प्रोजेक्ट में लिखा जाएगा**. यदि आपके पास पहले से
Toolbox है, तो यह चरण छोड़ें और उसका उपभोक्ता एंडपॉइंट इस्तेमाल करें।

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

सार्वजनिक Learn MCP सर्वर को डाउनस्ट्रीम क्रेडेंशियल की ज़रूरत नहीं है। किसी सुरक्षित सर्वर के लिए,
Foundry **कनेक्शन कॉन्फ़िगर करें** और उसका संदर्भ दें `project_connection_id`; अपने एजेंट में API
कुंजी न रखें। आप REST API से भी Toolbox प्रबंधित कर सकते हैं, `azd`, या Foundry Toolkit से।

---

## 4. अपने एजेंट से Toolbox का उपयोग करें

Toolbox एक **MCP एंडपॉइंट**. उपलब्ध कराता है। इसके दो तरीके हैं:

| भूमिका | एंडपॉइंट | कब उपयोग करें |
|------|----------|-------------|
| **Toolbox उपभोक्ता** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजेंट कनेक्ट करें। हमेशा **डिफ़ॉल्ट संस्करण**. |
| **Toolbox डेवलपर** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | प्रमोशन से पहले किसी खास संस्करण का परीक्षण करें। |

> **एजेंटों को *उपभोक्ता* एंडपॉइंट से कनेक्ट करें.** क्योंकि यह हमेशा डिफ़ॉल्ट संस्करण उपलब्ध कराता है, इसलिए आप
> नए संस्करणों को प्रमोट कर सकते हैं **एजेंट का कोड बदले या उसे री-डिप्लॉय किए बिना**.

### स्थानीय एजेंट को कनेक्ट करें

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) इसमें `FoundryToolbox`का उपयोग होता है, जो
प्रीरिलीज़ `agent-framework-foundry-hosting` पैकेज देता है। मॉडल सेवा द्वारा कॉल किए जाने वाले होस्टेड MCP टूल से अलग,
यह अडैप्टर आपके एजेंट प्रोसेस में चलता है। यह प्रमाणीकरण करता है **दोनों का** — टूल की खोज और टूल कॉल का
और Toolbox की हर टूल के लिए अनुमोदन सेटिंग को Agent Framework के अनुमोदन अनुरोधों से जोड़ता है।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

अपने रूट में ये वैरिएबल सेट करें `.env`। अपने Toolbox के भरोसेमंद HTTPS एंडपॉइंट का उपयोग करें:
अडैप्टर उस URL पर Foundry bearer token भेजता है।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **पहले सत्यापित करें.** किसी प्रमाणित MCP क्लाइंट का उपयोग करें, जिसमें **संस्करण-विशिष्ट** एंडपॉइंट और
> `tools/list` से टूल के नाम देखें। सूची बनना खोज की पुष्टि करता है, डाउनस्ट्रीम एक्सेस की नहीं: संस्करण को प्रमोट करने से पहले
> केवल-पठन टूल कॉल का परीक्षण करें।

### उपयोग का नमूना चलाएँ

रिपॉज़िटरी के रूट से:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

पोर्ट के लिए दिखाई गई स्थानीय DevUI URL खोलें **8096**. यदि पूछा जाए, तो
अपने टर्मिनल में दिखाया गया DevUI टोकन इस्तेमाल करें; यह केवल इसी स्थानीय सत्र के लिए है। ऊपर दिए गए उदाहरण के लिए पूछें, “Microsoft
Learn में Foundry Toolbox की पूर्वापेक्षाएँ खोजें।” अनुमोदन से पहले टूल का नाम और आर्ग्युमेंट जाँचें।
यदि खोज या कॉल से `401` या `403`वापस मिलता है, तो जाँचें कि कौन-सी पहचान
Toolbox तक पहुँच रही है और अलग से, कौन-सा कनेक्शन उसकी डाउनस्ट्रीम सेवा तक पहुँच रहा है।

नमूने की वायरिंग जाँचने के लिए **Azure के बिना**, चलाएँ `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
यह लूपबैक MCP सर्वर और सिंथेटिक टोकन का उपयोग करता है, Foundry प्रोजेक्ट का नहीं।

---

## 5. वर्ज़निंग: टूल में बदलाव सुरक्षित रूप से जारी करें

Toolbox वर्ज़निंग आपको यह स्पष्ट नियंत्रण देती है कि बदलाव कब प्रभावी हों:

1. **बनाएँ** अपडेट किए गए टूल सेट के साथ Toolbox का नया संस्करण।
2. **परीक्षण करें** इसे संस्करण-विशिष्ट (डेवलपर) एंडपॉइंट पर।
3. **प्रमोट करें** इसे `default_version` जब आप तैयार हों।

हर एजेंट जो **उपभोक्ता** एंडपॉइंट की ओर निर्देशित है, प्रमोट किया गया संस्करण अपने आप अपना लेता है— **कोई
कोड बदलाव नहीं, कोई री-डिप्लॉयमेंट नहीं**. (आपके द्वारा बनाया गया पहला संस्करण अपने आप डिफ़ॉल्ट पर प्रमोट हो जाता है।)

यह टूल-गवर्नेंस के लिए ब्लू-/ग्रीन डिप्लॉयमेंट जैसा है: आप बदलाव को अलग से सत्यापित करते हैं,
फिर सभी उपभोक्ताओं के लिए एक साथ डिफ़ॉल्ट बदल देते हैं।

---

## 6. गवर्नेंस: Toolbox नियंत्रण कैसे बेहतर बनाता है

Toolbox **डिफ़ॉल्ट रूप से नियंत्रित है**. ये गवर्नेंस नियंत्रण आपको जानने चाहिए:

- **RBAC.** असाइन करें **Foundry User** भूमिका, Toolbox के प्रोजेक्ट पर, उस **डेवलपर को** जो
  संस्करण प्रबंधित करता है और OAuth फ़्लो के लिए, हर उस **अंतिम उपयोगकर्ता को** जिसकी पहचान प्रॉक्सी की जाती है।
  प्रॉम्प्ट एजेंटों को अपनी इंस्टेंस पहचान पर भी यह असाइनमेंट चाहिए। होस्ट किए गए एजेंटों के लिए,
  रनटाइम पर डेवलपर की अनुमतियाँ लागू होंगी, यह मानने के बजाय कॉल करने वाली पहचान और कनेक्शन की प्रमाणीकरण आवश्यकताएँ
  सत्यापित करें।
- **केंद्रीकृत क्रेडेंशियल.** टूल क्रेडेंशियल Foundry **कनेक्शन में रहते हैं,**, एजेंट कोड में नहीं
  या `.env` फ़ाइलों में। प्लेटफ़ॉर्म इन्हें इंजेक्ट करता है और रनटाइम पर टोकन रीफ़्रेश करता है।
- **गार्डरेल (RAI नीति).** के ज़रिए किसी नामित ज़िम्मेदार-AI नीति को Toolbox संस्करण से जोड़ें
  `policies.rai_config.rai_policy_name`। यह **Toolbox स्तर पर**, किसी भी
  मॉडल-स्तरीय कंटेंट फ़िल्टर से स्वतंत्र रूप से टूल इनपुट और आउटपुट की जाँच करती है।
- **MCP अनुमोदन.** `tools/list` हर टूल की नीति की जानकारी देता है। Toolbox एंडपॉइंट **नहीं**
  रोकता `tools/call` है `require_approval="always"`: इसके लिए **एजेंट रनटाइम** को रुकना और इंतज़ार करना होगा
  हर कॉल से पहले उपयोगकर्ता के निर्णय का। अडैप्टर की मेटाडेटा नीति को “कभी आवश्यक न करें” जैसी व्यापक नीति से ओवरराइड न करें। देखें
  टूल अनुमोदन लागू करें [टूल अनुमोदन लागू करें](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **निजी नेटवर्किंग.** Toolbox एंटरप्राइज़ के लिए वर्चुअल-नेटवर्क कॉन्फ़िगरेशन का समर्थन करता है, जो
  ट्रैफ़िक को अपने नेटवर्क के भीतर रखते हैं।
- **दृश्यता.** टूल केंद्रीय रूप से सूचीबद्ध होने के कारण, आखिरकार आपको इन्वेंटरी मिलती है कि क्या
  मौजूद है और कौन इसका उपयोग करता है।

---

## व्यावहारिक अभ्यास

1. **पाठ 4 को रीफ़ैक्टर करें.** पाठ 4 का एजेंट Microsoft Learn MCP टूल को हार्डकोड करता है। रूपरेखा बनाएँ कि आप
   उस टूल को एक `agent-tools` Toolbox में कैसे ले जाएँगे और `main.py` को Toolbox उपभोक्ता
   एंडपॉइंट पर कैसे निर्देशित करेंगे। इसमें `main.py`क्या बदलता है? वहाँ अब क्या नहीं रहेगा?
2. **संस्करण अपग्रेड डिज़ाइन करें.** आपको पाँच एजेंटों द्वारा उपयोग किए जा रहे लाइव Toolbox में Web Search टूल जोड़ना है।
   बनाने → परीक्षण करने → प्रमोट करने का क्रम बताएँ और समझाएँ कि पाँचों एजेंटों में से किसी को भी
   री-डिप्लॉय करने की ज़रूरत क्यों नहीं है।
3. **प्रमाणीकरण पहचानें चुनें.** किसी होस्टेड एजेंट के लिए, जो Toolbox के ज़रिए OAuth-आधारित MCP टूल को कॉल करता है,
   बताएँ कि किन पहचानों को **Foundry User** भूमिका चाहिए और क्यों।
4. **गार्डरेल कहाँ लागू करें.** मॉडल-स्तरीय कंटेंट फ़िल्टर और
   Toolbox गार्डरेल के बीच का अंतर समझाएँ और एक ऐसा उदाहरण दें जिसमें विशेष रूप से Toolbox गार्डरेल की ज़रूरत हो।

---

## संबंधित: skills

एक Toolbox साझा करता है **टूल** (वे चीज़ें जिन्हें एजेंट कॉल कर सकता है)। एक **skill** साझा करता है **निर्देश** (ज्ञान का एक संस्करणित पैकेज जिसका एजेंट पालन करता है). [पाठ 14](../lesson-14-memory-and-skills/README.md) (प्रीव्यू) दोनों की तुलना करता है और skill बनाने तथा उसका संस्करण निर्धारित करने का तरीका दिखाता है।

---

## संसाधन

- [Foundry में Toolbox बनाएँ, परीक्षण करें और डिप्लॉय करें](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [टूल कैटलॉग — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry प्रदाता (टूल)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [गार्डरेल का परिचय](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code में Foundry के साथ शुरुआत करें (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service का परिचय](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service में प्रॉम्प्ट एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजेंटों के साथ Microsoft Copilot harness का उपयोग करें (प्रीव्यू)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness की घोषणा और होस्ट किए गए एजेंट की मज़बूती](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio में Microsoft Copilot harness द्वारा संचालित एजेंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot के लिए घोषणात्मक और कस्टम इंजन एजेंटों की तुलना करें](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework का Foundry Agent Service के साथ एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**पिछला:** [पाठ 5 — प्रोडक्शन में होस्ट किए गए एजेंट](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **अगला:** [पाठ 7 — बहु-एजेंट और A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->