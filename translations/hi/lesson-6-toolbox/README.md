# पाठ 6: Microsoft Toolbox — एजेंटों के लिए नियंत्रित टूल

लेखक [पाठ 5](../lesson-5-hosted-agents-production/README.md) में आपका होस्ट किया गया एजेंट चलता है
प्रोडक्शन में, आपके संगठन की ज़रूरतों के अनुसार स्टोरेज और गवर्नेंस व्यवस्था के साथ। लेकिन
पाठ 4 के एजेंट को देखें: हर टूल **हार्डकोड किया गया था** में `main.py` — Microsoft Learn MCP URL,
फ़ाइल-सर्च वेक्टर स्टोर वगैरह। यह एक एजेंट के लिए काम करता है। लेकिन यह **नहीं** कई एजेंटों और टीमों वाले
संगठन के लिए बड़े पैमाने पर कारगर है।

यह पाठ परिचय कराता है **Microsoft Toolbox से**: Foundry में क्यूरेट किए गए टूल का सेट तय करने के तरीके से
टूल **एक बार**, उन्हें प्रबंधित करें **केंद्रीय रूप से**, और उन्हें किसी भी एजेंट के सामने उपलब्ध कराएँ, एक **एकल,
नियंत्रित एंडपॉइंट के ज़रिए**. यह [Toolbox सेवा आम तौर पर उपलब्ध है](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
अलग-अलग टूल और क्लाइंट इंटीग्रेशन की रिलीज़ स्थिति भिन्न हो सकती है।

## सीखने के उद्देश्य

इस पाठ के अंत तक आप यह कर पाएँगे:

- बताएँ कि Toolbox किस टूल-विस्तार की समस्या को हल करता है।
- बताएँ कि toolbox टूल कैसे बनाएँ, खोजें, उपयोग करें और नियंत्रित करें।
- **बनाएँ** Foundry SDK के साथ toolbox का एक संस्करण।
- **उपयोग करें** एक MCP एंडपॉइंट के ज़रिए स्थानीय Microsoft Agent Framework एजेंट से toolbox का।
- उपयोग करें **संस्करण प्रबंधन** एजेंट कोड में बदलाव या दोबारा डिप्लॉय किए बिना टूल बदलाव जारी करने के लिए।
- लागू करें **गवर्नेंस**: RBAC, क्रेडेंशियल इंजेक्शन और गार्डरेल (RAI) नीतियाँ।

---

## पूर्वापेक्षाएँ

1. पूरा किया हुआ हो [पाठ 4](../lesson-4-agentdeployment/README.md) और बेहतर होगा कि
   [पाठ 5](../lesson-5-hosted-agents-production/README.md).
2. एक **Microsoft Foundry** प्रोजेक्ट, जिसमें toolbox संसाधन बनाने और प्रबंधित करने की अनुमति हो।
3. **Azure CLI** प्रमाणित: `az login`. उदाहरण आपके डेवलपर पहचान का उपयोग करके टोकन माँगता है
   `https://ai.azure.com/.default` ।
4. **Python 3.12+** और कोर्स की निर्भरताएँ इंस्टॉल की हुई हों (`python -m pip install -r requirements.txt`
   रिपॉज़िटरी के रूट से).
5. एक मॉडल डिप्लॉयमेंट (उदाहरण के लिए `gpt-5.1`)। रूट में `.env`को सेट करें `FOUNDRY_PROJECT_ENDPOINT`
   अपने प्रोजेक्ट एंडपॉइंट पर और `FOUNDRY_MODEL` को **डिप्लॉयमेंट नाम पर**.

---

## 1. समस्या: टूलों का बिखराव

एक एजेंट कई टूल पर निर्भर हो सकता है — REST API, MCP सर्वर, कनेक्टर और फ़्लो — जिनमें से हर एक
का अपना प्रमाणीकरण मॉडल और स्वामी टीम होती है। संगठन में विस्तार करने पर:

- टीमें **एक ही टूल को फिर से लागू करती हैं** स्वतंत्र रूप से।
- **क्रेडेंशियल की नकल बनती है** एजेंटों और रिपॉज़िटरी में।
- **गवर्नेंस असंगत हो जाता है** — हर एजेंट खुद (नीति लागू करता है) या उसे अनदेखा कर देता है।
- इसके अलावा, **बहुत कम दृश्यता होती है** कि कौन से टूल मौजूद हैं या उनका उपयोग कौन कर रहा है।

डेवलपमेंट रुक जाता है — इसलिए नहीं कि मॉडल सक्षम नहीं हैं, बल्कि इसलिए कि **टूल इंटीग्रेशन
बाधा बन जाता है**.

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

एंटरप्राइज़ के पास पहले से ही इंफ़्रास्ट्रक्चर होता है — गेटवे, क्रेडेंशियल वॉल्ट, नीतियाँ और ऑब्ज़र्वेबिलिटी।
कमी थी ऐसे डेवलपर अनुभव की, जो इन्हें एक ऐसी चीज़ में समेटे जो **दोबारा इस्तेमाल की जा सके,
खोजी जा सके और डिफ़ॉल्ट रूप से नियंत्रित हो**. यही Toolbox है।

---

## 2. Toolbox क्या है

एक **Toolbox** एक **प्रबंधित Foundry संसाधन है**. आप क्यूरेट किए गए टूल का सेट एक बार तय करते हैं, उन्हें
Foundry में केंद्रीय रूप से प्रबंधित करते हैं और उनके ज़रिए उपलब्ध कराते हैं **एक MCP-संगत एंडपॉइंट** जिसे कोई भी
एजेंट इस्तेमाल कर सकता है। रनटाइम पर प्लेटफ़ॉर्म संभालता है **क्रेडेंशियल इंजेक्शन, टोकन रिफ़्रेश और
एंटरप्राइज़ नीति लागू करना**.

चूँकि toolbox एक प्रबंधित संसाधन है, इसलिए आप टूल जोड़, हटा या फिर से कॉन्फ़िगर कर सकते हैं **बिना
अपने एजेंट का कोड बदले** — एजेंट हमेशा उसी एंडपॉइंट से कनेक्ट होता है।

यह [Toolbox का अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
टूल के साथ काम करने के चार तरीके बताता है:

| स्तंभ | यह क्या सक्षम करता है |
|--------|-----------------|
| **निर्माण** | टूल चुनें, उनके कनेक्शन कॉन्फ़िगर करें और एक संस्करण प्रकाशित करें। |
| **खोज** | हर मॉडल अनुरोध में हर परिभाषा सूचीबद्ध किए बिना प्रासंगिक टूल खोजने के लिए टूल सर्च का उपयोग करें। |
| **उपयोग** | टूल खोजने और कॉल करने के लिए किसी एजेंट को एक MCP-संगत एंडपॉइंट से कनेक्ट करें। |
| **गवर्नेंस** | पहुँच, नीतियों और संस्करण प्रमोशन को केंद्रीय रूप से प्रबंधित करें। |

उपयोग का इंटरफ़ेस **खुला है**: कोई भी MCP-संगत रनटाइम या क्लाइंट toolbox का उपयोग कर सकता है —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio या
कस्टम कोड।

Toolbox सभी प्रकार के एजेंटों के लिए साझा होते हैं; वे केवल होस्ट किए गए एजेंटों तक सीमित नहीं हैं।
Microsoft Copilot harness का उपयोग करने वाला प्रॉम्प्ट एजेंट **(प्रीव्यू)** toolbox को कॉल कर सकता है, लेकिन उसकी अपनी
इंस्टेंस पहचान के लिए प्रोजेक्ट पर **Foundry User** भूमिका आवश्यक है, और यह आपकी उपयोगकर्ता भूमिका से अलग है।
यह भूमिका एजेंट बनने के बाद ही दें; देखें
[harness पहचान की पूर्वापेक्षाएँ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox में शामिल किए जा सकने वाले टूल प्रकार

वेब सर्च · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **एजेंट-से-एजेंट
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill संदर्भ (प्रीव्यू), साथ ही एक
**गार्डरेल (RAI) नीति** जो toolbox स्तर पर लागू होती है।

> **सुझाव:** अलग-अलग नाम और स्पष्ट विवरण रखें, ताकि मॉडल मिलते-जुलते टूलों में अंतर कर सके।
> टूल समर्थन, क्षेत्र, मॉडल और क्लाइंट के बारे में जानकारी के लिए [toolbox गाइड](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> देखें।

---

## 3. Toolbox बनाएँ

कोर्स के `azure-ai-projects` पैकेज के साथ, उपयोग करें `project.toolboxes.create_version` और एक
toolbox-विशिष्ट टूल क्लास। नीचे दिए गए उदाहरण में केवल-पढ़ने योग्य
Microsoft Learn दस्तावेज़ खोज वाला एक संस्करण प्रकाशित किया जाता है। **इसे चलाने पर आपके Foundry प्रोजेक्ट में लिखा जाता है**. यदि आपके पास पहले से
कोई toolbox है, तो यह चरण छोड़ दें और उसका उपभोक्ता एंडपॉइंट इस्तेमाल करें।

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
कुंजी न रखें। आप REST API, `azd`या Foundry Toolkit के ज़रिए भी toolbox प्रबंधित कर सकते हैं।

---

## 4. अपने एजेंट से toolbox का उपयोग करें

Toolbox एक **MCP एंडपॉइंट**. उपलब्ध कराता है। इसके दो तरीके हैं:

| भूमिका | एंडपॉइंट | कब उपयोग करें |
|------|----------|-------------|
| **Toolbox उपभोक्ता** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजेंट कनेक्ट करें। हमेशा **डिफ़ॉल्ट संस्करण**. |
| **Toolbox डेवलपर** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | प्रमोशन से पहले किसी विशिष्ट संस्करण का परीक्षण करें। |

> **एजेंटों को *उपभोक्ता* एंडपॉइंट से कनेक्ट करें.** चूँकि यह हमेशा डिफ़ॉल्ट संस्करण उपलब्ध कराता है, इसलिए आप
> नए संस्करण प्रमोट कर सकते हैं **एजेंट कोड बदले या उसे दोबारा डिप्लॉय किए बिना**.

### स्थानीय एजेंट को कनेक्ट करें

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) में इस्तेमाल होता है `FoundryToolbox`, जो
प्रीरिलीज़ `agent-framework-foundry-hosting` पैकेज से मिलता है। मॉडल सेवा द्वारा इस्तेमाल किए गए होस्टेड MCP टूल के विपरीत,
यह अडैप्टर आपके एजेंट की प्रक्रिया में चलता है। यह प्रमाणीकरण करता है **दोनों का** टूल खोज और टूल कॉल
और प्रति-टूल अनुमोदन सेटिंग को Agent Framework के अनुमोदन अनुरोधों में बदलता है।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

अपने रूट में ये वेरिएबल सेट करें `.env`। अपने toolbox के विश्वसनीय HTTPS एंडपॉइंट का उपयोग करें:
अडैप्टर उस URL पर Foundry bearer token भेजता है।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **पहले सत्यापित करें.** प्रमाणित MCP क्लाइंट का उपयोग करें और **संस्करण-विशिष्ट** एंडपॉइंट से
> `tools/list` टूल के नाम जाँचें। सूची दिखना खोज की पुष्टि करता है, डाउनस्ट्रीम पहुँच की नहीं: संस्करण प्रमोट करने से पहले
> केवल-पढ़ने योग्य टूल कॉल का परीक्षण करें।

### उपयोग का नमूना चलाएँ

रिपॉज़िटरी के रूट से:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

पोर्ट के लिए प्रिंट किया गया स्थानीय DevUI URL खोलें **8096**. यदि पूछा जाए, तो
टर्मिनल में प्रिंट किया गया DevUI टोकन इस्तेमाल करें; यह सिर्फ़ इस स्थानीय सत्र के लिए है। ऊपर दिए गए उदाहरण में, पूछें, “Microsoft
Learn में Foundry toolbox की पूर्वापेक्षाएँ खोजें।” अनुमोदित करने से पहले टूल का नाम और तर्क जाँचें।
यदि खोज या कॉल का नतीजा `401` या `403`दिखाए, तो जाँचें कि कौन-सी पहचान
toolbox तक पहुँचती है और अलग से, कौन-सा कनेक्शन उसकी डाउनस्ट्रीम सेवा तक पहुँचता है।

नमूने की वायरिंग जाँचने के लिए **Azure के बिना**, चलाएँ `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
यह Foundry प्रोजेक्ट के बजाय लूपबैक MCP सर्वर और सिंथेटिक टोकन का उपयोग करता है।

---

## 5. संस्करण प्रबंधन: टूल बदलाव सुरक्षित रूप से जारी करें

Toolbox संस्करण प्रबंधन से आपको यह तय करने का स्पष्ट नियंत्रण मिलता है कि बदलाव कब प्रभावी हों:

1. **बनाएँ** अपडेट किए गए टूल सेट के साथ toolbox का नया संस्करण।
2. **परीक्षण करें** इसे संस्करण-विशिष्ट (डेवलपर) एंडपॉइंट पर।
3. **प्रमोट करें** इसे `default_version` तैयार होने पर।

हर एजेंट जो **उपभोक्ता** एंडपॉइंट से जुड़ा है, प्रमोट किए गए संस्करण को अपने-आप इस्तेमाल करने लगता है — **कोई
कोड बदलाव नहीं, दोबारा डिप्लॉयमेंट नहीं**. (आपका बनाया पहला संस्करण अपने-आप डिफ़ॉल्ट पर प्रमोट हो जाता है।)

यह टूल-गवर्नेंस के लिए ब्लू/ग्रीन डिप्लॉयमेंट जैसा है: आप बदलाव को अलग से सत्यापित करते हैं,
फिर एक ही बार में सभी उपभोक्ताओं के लिए डिफ़ॉल्ट बदल देते हैं।

---

## 6. गवर्नेंस: Toolbox नियंत्रण कैसे बेहतर बनाता है

Toolbox **डिफ़ॉल्ट रूप से नियंत्रित है**. गवर्नेंस के वे उपाय जिनकी जानकारी आपको होनी चाहिए:

- **RBAC.** Toolbox के प्रोजेक्ट पर **Foundry User** भूमिका उस **डेवलपर** को दें
  जो संस्करण प्रबंधित करता है, और OAuth फ़्लो के मामले में, हर **अंतिम उपयोगकर्ता को** जिसकी पहचान प्रॉक्सी के ज़रिए इस्तेमाल की जाती है।
  प्रॉम्प्ट एजेंट को अपनी इंस्टेंस पहचान पर भी यह भूमिका देनी होगी। होस्ट किए गए एजेंटों के लिए,
  कॉल करने वाली पहचान और कनेक्शन की प्रमाणीकरण आवश्यकताओं की पुष्टि करें; यह न मानें कि
  आपकी डेवलपर अनुमतियाँ रनटाइम पर भी लागू होंगी।
- **केंद्रीकृत क्रेडेंशियल.** टूल के क्रेडेंशियल Foundry **कनेक्शन में रहते हैं,**, एजेंट कोड में नहीं
  या `.env` फ़ाइलों में। प्लेटफ़ॉर्म इन्हें इंजेक्ट करता है और रनटाइम पर टोकन रिफ़्रेश करता है।
- **गार्डरेल (RAI नीति).** के ज़रिए किसी नामित ज़िम्मेदार-AI नीति को toolbox संस्करण से जोड़ें
  `policies.rai_config.rai_policy_name`। यह **toolbox स्तर पर**, किसी भी मॉडल-स्तरीय
  कंटेंट फ़िल्टर से स्वतंत्र रूप से चलता है और टूल इनपुट तथा आउटपुट की जाँच करता है।
- **MCP अनुमोदन.** `tools/list` प्रति-टूल नीति की जानकारी देता है। Toolbox एंडपॉइंट **स्वयं**
  रोकता `tools/call` नहीं है `require_approval="always"`के लिए **एजेंट रनटाइम** रुकना और प्रतीक्षा करना चाहिए
  हर कॉल से पहले उपयोगकर्ता के निर्णय के लिए। अडैप्टर की मेटाडेटा नीति को “कभी अनुमोदन न माँगें” जैसे
  सामान्य नियम से न बदलें। देखें [टूल अनुमोदन लागू करें](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **निजी नेटवर्किंग.** Toolbox एंटरप्राइज़ के लिए वर्चुअल नेटवर्क कॉन्फ़िगरेशन का समर्थन करता है, जो
  ट्रैफ़िक को अपने नेटवर्क के भीतर रखते हैं।
- **दृश्यता.** क्योंकि टूल केंद्रीय रूप से सूचीबद्ध होते हैं, अब आपको यह सूची मिलती है कि क्या
  मौजूद है और उसका उपयोग कौन करता है।

---

## व्यावहारिक अभ्यास

1. **पाठ 4 को नए सिरे से व्यवस्थित करें.** पाठ 4 का एजेंट Microsoft Learn MCP टूल को हार्डकोड करता है। रूपरेखा बनाएँ कि आप उस टूल को
   एक `agent-tools` toolbox में कैसे ले जाएँगे और कैसे बदलेंगे `main.py` toolbox उपभोक्ता
   एंडपॉइंट पर। इसमें क्या बदलेगा `main.py`? वहाँ से क्या हट जाएगा?
2. **संस्करण अपडेट की योजना बनाएँ.** आपको पाँच एजेंटों द्वारा इस्तेमाल किए जा रहे लाइव toolbox में Web Search टूल जोड़ना है।
   बनाने → परीक्षण करने → प्रमोट करने का क्रम बताएँ और समझाएँ कि पाँचों एजेंटों में से किसी को भी
   दोबारा डिप्लॉय करने की ज़रूरत क्यों नहीं है।
3. **प्रमाणीकरण पहचान चुनें.** OAuth-आधारित MCP टूल को
   toolbox के ज़रिए कॉल करने वाले होस्टेड एजेंट के लिए बताएँ कि किन पहचानों को **Foundry User** भूमिका चाहिए और क्यों।
4. **गार्डरेल कहाँ लागू करें.** मॉडल-स्तरीय कंटेंट फ़िल्टर और
   toolbox गार्डरेल के बीच अंतर समझाएँ और एक ऐसा उदाहरण दें जिसमें विशेष रूप से toolbox गार्डरेल की ज़रूरत हो।

---

## संबंधित: स्किल

Toolbox साझा करता है **टूल** (वे चीज़ें जिन्हें एजेंट कॉल कर सकता है)। जबकि एक **स्किल** साझा करता है **निर्देश** (जानकारी का एक संस्करण-नियंत्रित पैकेज, जिसका एजेंट पालन करता है). [पाठ 14](../lesson-14-memory-and-skills/README.md) (प्रीव्यू) दोनों की तुलना करता है और स्किल बनाने तथा उसका संस्करण प्रबंधित करने का तरीका दिखाता है।

---

## संसाधन

- [Foundry में toolbox बनाएँ, उसका परीक्षण करें और डिप्लॉय करें](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [टूल कैटलॉग — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry प्रदाता (टूल)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [गार्डरेल का अवलोकन](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code में Foundry के साथ शुरुआत करें (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service का अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service में प्रॉम्प्ट एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजेंट के साथ Microsoft Copilot harness का उपयोग करें (प्रीव्यू)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness की घोषणा और होस्ट किए गए एजेंट की लचीलापन क्षमता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio में Microsoft Copilot harness से संचालित एजेंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot के लिए घोषणात्मक और कस्टम इंजन एजेंटों की तुलना करें](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service के साथ Microsoft Agent Framework का एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**पिछला:** [पाठ 5 — प्रोडक्शन होस्टेड एजेंट](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **अगला:** [पाठ 7 — मल्टी-एजेंट और A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->