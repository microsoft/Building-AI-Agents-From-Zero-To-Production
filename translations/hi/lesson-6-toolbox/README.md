# पाठ 6: Microsoft Toolbox — एजेंटों के लिए नियंत्रित टूल

लेखक: [पाठ 5](../lesson-5-hosted-agents-production/README.md) में आपका होस्ट किया गया एजेंट चलता है
उत्पादन में, आपकी संस्था की आवश्यकताओं के अनुरूप स्टोरेज और गवर्नेंस व्यवस्था के साथ। लेकिन पाठ
4 के एजेंट को देखें: हर टूल **हार्डकोड किया गया था** में `main.py` — Microsoft Learn MCP URL,
फ़ाइल-खोज वेक्टर स्टोर, वगैरह। यह एक एजेंट के लिए काम करता है। लेकिन यह **नहीं** बढ़ता
दर्जनों एजेंटों और टीमों वाली संस्था की ज़रूरतों के अनुरूप।

इस पाठ में **Microsoft Toolbox**: का परिचय दिया गया है
टूल **एक बार**, प्रबंधित करने **का केंद्रीकृत तरीका**, और एक **एकल,
नियंत्रित एंडपॉइंट के ज़रिए उन्हें किसी भी एजेंट के लिए उपलब्ध कराने का तरीका।**.

## सीखने के उद्देश्य

इस पाठ के अंत तक आप यह कर सकेंगे:

- बताएँ कि Toolbox टूल्स के बिखराव की किस समस्या को हल करता है।
- वर्णन करें **बनाएँ** और **उपयोग करें** स्तंभों तथा Toolbox में शामिल किए जा सकने वाले टूल प्रकारों का।
- **बनाएँ** Foundry SDK के साथ Toolbox का एक संस्करण।
- **उपयोग करें** Microsoft Agent Framework के होस्ट किए गए एजेंट से, एकल MCP एंडपॉइंट के ज़रिए Toolbox का।
- उपयोग करें **वर्ज़निंग** ताकि टूल में बदलाव, एजेंट कोड बदले या उसे फिर से डिप्लॉय किए बिना जारी किए जा सकें।
- लागू करें **गवर्नेंस**: RBAC, क्रेडेंशियल इंजेक्शन और गार्डरेल (RAI) नीतियों को।

---

## पूर्वापेक्षाएँ

1. पूरा किया हो [पाठ 4](../lesson-4-agentdeployment/README.md) और बेहतर होगा कि
   [पाठ 5](../lesson-5-hosted-agents-production/README.md).
2. एक **Microsoft Foundry** प्रोजेक्ट, जिसमें Toolbox संसाधन बनाने और प्रबंधित करने की अनुमति हो।
3. **Azure CLI** प्रमाणित हो: `az login`. Foundry Toolbox API के लिए
   `https://ai.azure.com/.default` टोकन स्कोप (नीचे दिए गए कोड में दिखाया गया).
4. **Python 3.12+** और कोर्स की निर्भरताएँ इंस्टॉल की हुई हों (`pip install -r ../requirements.txt`).
5. एक वर्तमान, गैर-सेवानिवृत्त मॉडल डिप्लॉयमेंट (उदाहरण के लिए `gpt-5.1`). सेवानिवृत्त GPT-4o से बचें / और GPT-4.1।

---

## 1. समस्या: टूल्स का बिखराव

एक एजेंट कई टूल्स पर निर्भर हो सकता है — REST API, MCP सर्वर, कनेक्टर और फ़्लो — और हर टूल
का अपना प्रमाणीकरण मॉडल और स्वामित्व वाली टीम होती है। जैसे-जैसे आप किसी संस्था में विस्तार करते हैं:

- टीमें **एक ही टूल को फिर से बनाती हैं** और स्वतंत्र रूप से लागू करती हैं।
- **क्रेडेंशियल की प्रतियाँ बन जाती हैं** एजेंटों और रिपॉज़िटरी में।
- **गवर्नेंस असंगत हो जाती है** — हर एजेंट अपने स्तर पर नीतियाँ लागू करता है (या भूल जाता है) कि नीति लागू करनी है।
- टूल्स के बारे में **बहुत कम जानकारी होती है** कि कौन-से टूल मौजूद हैं या उनका उपयोग कौन कर रहा है।

डेवलपर अटक जाते हैं — मॉडल सक्षम न होने के कारण नहीं, बल्कि इसलिए कि **टूल इंटीग्रेशन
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

उद्यमों के पास पहले से ही बुनियादी ढाँचा होता है — गेटवे, क्रेडेंशियल वॉल्ट, नीतियाँ और ऑब्ज़र्वेबिलिटी।
कमी ऐसे डेवलपर अनुभव की थी, जो इन सबको एक ऐसी चीज़ में समेटे **जिसका फिर से उपयोग किया जा सके,
जिसे आसानी से खोजा जा सके और जो डिफ़ॉल्ट रूप से नियंत्रित हो**. यही Toolbox है।

---

## 2. Toolbox क्या है

एक **Toolbox** एक **प्रबंधित Foundry संसाधन है।**. आप एक बार चुने हुए टूल्स का सेट परिभाषित करते हैं, उन्हें
Foundry में केंद्रीकृत रूप से प्रबंधित करते हैं और इनके ज़रिए उपलब्ध कराते हैं **एकल MCP-संगत एंडपॉइंट** जिसका कोई भी
एजेंट उपयोग कर सकता है। रनटाइम पर प्लेटफ़ॉर्म **क्रेडेंशियल इंजेक्ट करने, टोकन रिफ़्रेश करने और
उद्यम-स्तरीय नीति प्रवर्तन का काम संभालता है**.

चूँकि Toolbox एक प्रबंधित संसाधन है, इसलिए आप टूल्स जोड़ सकते हैं, हटा सकते हैं या उन्हें फिर से कॉन्फ़िगर कर सकते हैं **बिना
अपने एजेंट का कोड बदले** — एजेंट हमेशा उसी एंडपॉइंट से जुड़ता है।

Toolbox चार स्तंभों के ज़रिए टूल के पूरे जीवनचक्र को समेटता है; **बनाएँ** और **उपयोग करें** आज उपलब्ध हैं
:

| स्तंभ | स्थिति | यह क्या संभव बनाता है |
|--------|--------|-----------------|
| **बनाएँ** | आज उपलब्ध | टूल चुनें, प्रमाणीकरण को केंद्रीकृत रूप से कॉन्फ़िगर करें और ऐसा पुनःउपयोग योग्य Toolbox प्रकाशित करें जिसका उपयोग कोई भी टीम कर सके। |
| **उपयोग करें** | आज उपलब्ध | किसी भी एजेंट को एक MCP-संगत एंडपॉइंट से जोड़ें, ताकि वह Toolbox के सभी टूल्स को गतिशील रूप से खोज और इस्तेमाल कर सके। |

उपयोग का इंटरफ़ेस **खुला है**: कोई भी MCP-संगत रनटाइम या क्लाइंट Toolbox का उपयोग कर सकता है —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio या
कस्टम कोड।

### Toolbox में शामिल किए जा सकने वाले टूल प्रकार

वेब खोज · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **एजेंट-से-एजेंट
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill संदर्भ, साथ ही एक
**गार्डरेल (RAI) नीति** जो Toolbox स्तर पर लागू होती है।

> **सुझाव:** एक `description` जोड़ें **हर** टूल में, ताकि मॉडल सही टूल चुन सके। Toolbox में
> अधिकतम **हर प्रकार का एक बिना नाम वाला टूल** हो सकता है — उसी प्रकार का हर अतिरिक्त इंस्टेंस
> अद्वितीय `name`नाम दें, वरना आपको एक `invalid_payload` त्रुटि मिलेगी।

---

## 3. Toolbox बनाएँ

Toolbox को Foundry SDK से प्रबंधित किया जाता है (Python/.NET/JavaScript), REST API `azd`और
**VS Code के लिए Microsoft Foundry Toolkit**. यहाँ Python का (`azure-ai-projects`) तरीका दिया गया है:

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

ध्यान दें कि आप क्या **नहीं** करते: एजेंट में कोई सीक्रेट नहीं रखते। क्रेडेंशियल Foundry
**कनेक्शन** (`project_connection_id`) में रखे जाते हैं और कॉल के समय प्लेटफ़ॉर्म द्वारा इंजेक्ट किए जाते हैं।

> **प्रीव्यू नोट.** Toolbox **प्रबंधन** (और संस्करण बनाने/या अपडेट करने की सुविधा) प्रीव्यू में उपलब्ध है।
> ऊपर दिखाई गई `project.toolboxes.*` कार्रवाइयाँ प्रीव्यू SDK बिल्ड और REST API में उपलब्ध हैं, `azd`,
> साथ ही **VS Code के लिए Foundry Toolkit** में भी — ये **नहीं** इस कोर्स में अन्यत्र इस्तेमाल किए गए पिन किए गए `azure-ai-projects` SDK
> में शामिल हैं। ऊपर दिए गए स्निपेट को Build चरण का उदाहरण समझें; क्लिक करके पूरा करने के लिए
> Foundry पोर्टल **में Toolbox बनाएँ** या **Foundry Toolkit**. का उपयोग करें।
> **उपयोग करें** वाला चरण नीचे, आज कोर्स के पिन किए गए SDK के साथ काम करता है।

---

## 4. अपने एजेंट से Toolbox का उपयोग करें

Toolbox एक **MCP एंडपॉइंट**. प्रदान करता है। इसके दो तरीके हैं:

| भूमिका | एंडपॉइंट | कब उपयोग करें |
|------|----------|-------------|
| **Toolbox उपभोक्ता** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजेंट कनेक्ट करें। यह हमेशा **डिफ़ॉल्ट संस्करण**. |
| **प्रदान करता है** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Toolbox डेवलपर |

> **एजेंटों को *उपभोक्ता* एंडपॉइंट.** से कनेक्ट करें। चूँकि यह हमेशा डिफ़ॉल्ट संस्करण प्रदान करता है, इसलिए आप
> नए संस्करणों को बढ़ावा दे सकते हैं **बिना एजेंट का कोड बदले या उसे फिर से डिप्लॉय किए**.

### Microsoft Agent Framework के होस्ट किए गए एजेंट के साथ इंटीग्रेट करना

याद करें कि पाठ 4 के एजेंट में एक हार्डकोड किया गया MCP टूल जोड़ा गया था `client.get_mcp_tool(...)`के साथ।
इसके बजाय Toolbox में, आप **एक** `MCPStreamableHTTPTool` को Toolbox एंडपॉइंट पर इंगित करते हैं — और एजेंट
पाता है **हर** टूल को, जिसे केंद्रीकृत रूप से नियंत्रित किया जाता है:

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

संबंधित `.env` (नोट: एक **वर्तमान** मॉडल इस्तेमाल करें, जैसे `gpt-5.1`, **न कि** सेवानिवृत्त
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **पहले सत्यापित करें.** पूरा एजेंट जोड़ने से पहले, MCP क्लाइंट SDK को (`pip install mcp`) से
> जोड़ें **संस्करण-विशिष्ट** एंडपॉइंट से और टूल्स की सूची देखें, ताकि पुष्टि हो सके कि वे अपेक्षा के अनुसार लोड होते हैं।

### उपयोग का सैंपल चलाएँ

इस पाठ में उपयोगकर्ता-पक्ष का चलाया जा सकने वाला सैंपल दिया गया है, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). इसमें
वही `FoundryChatClient.get_mcp_tool(...)` तरीका इस्तेमाल किया गया है जो आपने पाठ 2 में सीखा था, लेकिन एक
MCP टूल को अपने **Toolbox** एंडपॉइंट पर इंगित करता है — ताकि एजेंट को Toolbox के सभी नियंत्रित टूल मिलें:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

प्रिंट किया गया `http://localhost:8096` URL खोलें और ऐसा प्रश्न पूछें जिसमें आपके किसी
Toolbox टूल का उपयोग हो। Toolbox में कोई टूल जोड़ें या अपग्रेड करें और फिर से पूछें — **इस
कोड** को बदले बिना — ताकि केंद्रीकृत गवर्नेंस और वर्ज़निंग को क्रियान्वित होते देख सकें।

---

## 5. वर्ज़निंग: टूल में बदलाव सुरक्षित रूप से जारी करें

Toolbox वर्ज़निंग से आपको यह स्पष्ट नियंत्रण मिलता है कि बदलाव कब लागू होंगे:

1. **बनाएँ** अपडेट किए गए टूल सेट के साथ Toolbox का नया संस्करण।
2. **परीक्षण करें** इसका संस्करण-विशिष्ट (डेवलपर) एंडपॉइंट पर।
3. **बढ़ावा दें** इसे `default_version` पर, जब आप तैयार हों।

हर एजेंट जो **उपभोक्ता** एंडपॉइंट की ओर इंगित करता है, अपने-आप प्रचारित संस्करण का उपयोग करने लगता है — **बिना
कोड बदले, बिना फिर से डिप्लॉय किए**. (आपका बनाया पहला संस्करण अपने-आप डिफ़ॉल्ट पर प्रचारित हो जाता है।)

यह टूल गवर्नेंस के लिए ब्लू/-ग्रीन डिप्लॉय जैसा है: आप बदलाव को अलग से मान्य करते हैं,
फिर एक ही बार में सभी उपभोक्ताओं के लिए डिफ़ॉल्ट बदल देते हैं।

---

## 6. गवर्नेंस: Toolbox नियंत्रण कैसे बेहतर बनाता है

Toolbox **डिफ़ॉल्ट रूप से नियंत्रित है**. गवर्नेंस के वे नियंत्रण जिनके बारे में आपको जानना चाहिए:

- **RBAC.** हर पहचान को प्रोजेक्ट पर **Foundry User** भूमिका दें: उस **डेवलपर** को,
  जो Toolbox संस्करण प्रबंधित करता है; **एजेंट की प्रबंधित पहचान** (को, जो होस्ट किए गए एजेंटों के लिए टूल्स को
  रनटाइम)पर कॉल करती है; और OAuth फ़्लो के लिए, **अंतिम उपयोगकर्ता** को, जिसकी पहचान प्रॉक्सी की जाती है।
- **केंद्रीकृत क्रेडेंशियल.** टूल क्रेडेंशियल Foundry **कनेक्शन**, में रहते हैं, एजेंट कोड
  या `.env` फ़ाइलों में नहीं। प्लेटफ़ॉर्म उन्हें इंजेक्ट करता है और रनटाइम पर टोकन रिफ़्रेश करता है।
- **गार्डरेल (RAI नीति).** नामित ज़िम्मेदार-AI नीति को Toolbox संस्करण से इसके ज़रिए जोड़ें
  `policies.rai_config.rai_policy_name`. यह **Toolbox स्तर**, पर, किसी भी मॉडल-स्तरीय कंटेंट फ़िल्टर से स्वतंत्र रूप से चलता है और टूल इनपुट तथा आउटपुट की जाँच करता है।
  टूल इनपुट और आउटपुट की जाँच करता है।
- **MCP अनुमोदन.** प्रति-टूल `require_approval` नियंत्रण तय करता है कि MCP टूल कॉल के लिए अनुमोदन आवश्यक है या नहीं —
  यही अनुमोदन-कार्यप्रवाह की अवधारणा आपने [पाठ 5 §7](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **निजी नेटवर्किंग.** Toolbox उद्यमों के लिए वर्चुअल नेटवर्क कॉन्फ़िगरेशन का समर्थन करता है, ताकि वे
  ट्रैफ़िक को अपने नेटवर्क के भीतर रख सकें।
- **दृश्यता.** चूँकि टूल्स को केंद्रीय रूप से सूचीबद्ध किया जाता है, इसलिए अंततः आपको इन्वेंट्री मिलती है कि क्या
  मौजूद है और उसका उपयोग कौन करता है।

---

## व्यावहारिक अभ्यास

1. **पाठ 4 को फिर से व्यवस्थित करें.** पाठ 4 का एजेंट Microsoft Learn MCP टूल को हार्डकोड करता है। इसका खाका बनाएँ कि आप
   उस टूल को एक `agent-tools` Toolbox में कैसे ले जाएँगे और `main.py` को Toolbox उपभोक्ता
   एंडपॉइंट पर कैसे इंगित करेंगे। इसमें क्या बदलेगा `main.py`? वहाँ अब क्या नहीं रहेगा?
2. **संस्करण अपग्रेड की योजना बनाएँ.** आपको पाँच एजेंटों द्वारा इस्तेमाल किए जा रहे लाइव Toolbox में वेब खोज टूल जोड़ना है।
   बनाएँ → परीक्षण करें → प्रचारित करें क्रम का वर्णन करें और समझाएँ कि पाँचों एजेंटों
   को फिर से डिप्लॉय करने की ज़रूरत क्यों नहीं है।
3. **प्रमाणीकरण की पहचानें चुनें.** OAuth-आधारित MCP टूल को
   Toolbox के ज़रिए कॉल करने वाले होस्ट किए गए एजेंट के लिए, सूची बनाएँ कि किन पहचानों को **Foundry User** भूमिका की ज़रूरत है और क्यों।
4. **गार्डरेल कहाँ लागू करें.** मॉडल-स्तरीय कंटेंट फ़िल्टर और
   Toolbox गार्डरेल में अंतर समझाएँ और एक ऐसी स्थिति बताएँ जिसमें विशेष रूप से Toolbox गार्डरेल की ज़रूरत हो।

---

## संसाधन

- [Foundry में Toolbox बनाएँ, उसका परीक्षण करें और उसे डिप्लॉय करें](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [टूल कैटलॉग — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry प्रदाता (टूल)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [गार्डरेल का परिचय](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code में Foundry के साथ शुरुआत करें (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**पिछला:** [पाठ 5 — उत्पादन के लिए होस्ट किए गए एजेंट](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **अगला:** [पाठ 7 — बहु-एजेंट और A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->