# पाठ ६: Microsoft Toolbox — एजेन्टहरूका लागि नियन्त्रित उपकरणहरू

लेखक: [पाठ ५](../lesson-5-hosted-agents-production/README.md) तपाईंको होस्ट गरिएको एजेन्ट चल्छ
उत्पादनमा, तपाईंको संस्थालाई आवश्यक पर्ने भण्डारण र शासन व्यवस्थासहित। तर
पाठ ४ को एजेन्टलाई फर्केर हेर्नुहोस्: प्रत्येक उपकरण **हार्डकोड गरिएको** थियो `main.py` — Microsoft Learn MCP URL,
फाइल खोज भेक्टर स्टोर, आदि। यो एउटा एजेन्टका लागि काम गर्छ। तर यसले **गर्दैन** दर्जनौँ एजेन्ट र टोली भएको
संस्थामा विस्तार गर्न।

यस पाठले **Microsoft Toolbox**: परिचय गराउँछ, जुन Foundry ले तपाईंलाई चयन गरिएका उपकरणहरूको सेट परिभाषित गर्न दिने तरिका हो
उपकरणहरू **एकपटक**, तिनलाई **केन्द्रीय रूपमा**, व्यवस्थापन गर्नुहोस् र कुनै पनि एजेन्टमा **एउटै,
नियन्त्रित अन्तबिन्दुमार्फत उपलब्ध गराउनुहोस्**. यहाँ [Toolbox सेवा सामान्य उपलब्धतामा छ](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
व्यक्तिगत उपकरण र क्लाइन्ट एकीकरणको रिलिज स्थिति फरक हुन सक्छ।

## सिकाइका उद्देश्यहरू

यो पाठको अन्त्यसम्ममा तपाईं सक्षम हुनुहुनेछ:

- Toolbox ले समाधान गर्ने उपकरणहरूको अनियन्त्रित विस्तारको समस्या व्याख्या गर्न।
- Toolbox उपकरणहरू कसरी निर्माण, खोज, प्रयोग र नियमन गर्ने भन्ने वर्णन गर्न।
- **निर्माण गर्नुहोस्** Foundry SDK प्रयोग गरेर Toolbox संस्करण।
- **प्रयोग गर्नुहोस्** एउटै MCP अन्तबिन्दुमार्फत स्थानीय Microsoft Agent Framework एजेन्टबाट Toolbox।
- प्रयोग गर्नुहोस् **संस्करण व्यवस्थापन** एजेन्ट कोड परिवर्तन वा पुनःडिप्लोय नगरी उपकरण परिवर्तनहरू जारी गर्न।
- लागू गर्नुहोस् **शासन**: RBAC, प्रमाणपत्र प्रविष्टि र सुरक्षात्मक उपाय (RAI) नीतिहरू।

---

## पूर्वापेक्षाहरू

1. पूरा गरेको [पाठ ४](../lesson-4-agentdeployment/README.md) र सम्भव भए
   [पाठ ५](../lesson-5-hosted-agents-production/README.md).
2. एउटा **Microsoft Foundry** परियोजना, जसमा Toolbox स्रोतहरू सिर्जना र व्यवस्थापन गर्ने अनुमति होस्।
3. **Azure CLI** प्रमाणीकरण गरिएको: `az login`. नमुनाले टोकनहरू अनुरोध गर्छ
   `https://ai.azure.com/.default` तपाईंको विकासकर्ता पहिचान प्रयोग गरेर।
4. **Python 3.12+** पाठ्यक्रमका निर्भरताहरू स्थापना गरिएको (`python -m pip install -r requirements.txt`
   रिपोजिटरीको मूल डाइरेक्टरीबाट).
5. एउटा मोडेल डिप्लोयमेन्ट (उदाहरणका लागि `gpt-5.1`). मूल डाइरेक्टरीमा `.env`सेट गर्नुहोस् `FOUNDRY_PROJECT_ENDPOINT`
   आफ्नो परियोजनाको अन्तबिन्दुमा र `FOUNDRY_MODEL` लाई **डिप्लोयमेन्टको नाम**.

---

## १. समस्या: उपकरणहरूको अनियन्त्रित विस्तार

एउटा एजेन्ट धेरै उपकरणहरूमा निर्भर हुन सक्छ — REST API, MCP सर्भर, कनेक्टर र फ्लो — र ती प्रत्येक
को आफ्नै प्रमाणीकरण विधि र जिम्मेवार टोली हुन्छ। संस्थाभर विस्तार गर्दा:

- टोलीहरूले **एउटै उपकरणहरू पुनःकार्यान्वयन गर्छन्** आफ्नै रूपमा।
- **प्रमाणपत्रहरू दोहोरिन्छन्** विभिन्न एजेन्ट र रिपोजिटरीहरूमा।
- **शासन असंगत हुन्छ** — प्रत्येक एजेन्टले (नीति पालना गर्छ वा बिर्सन्छ) आफैँ।
- यसका साथै **थोरै मात्र दृश्यता हुन्छ** कुन उपकरणहरू छन् वा कसले प्रयोग गरिरहेको छ भन्नेबारे।

विकासकर्ताहरूको काम रोकिन्छ — मोडेलहरू सक्षम नभएर होइन, बरु **उपकरण एकीकरण नै
अवरोध बन्ने भएकाले**.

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

ठूला संस्थाहरूसँग पहिले नै पूर्वाधार हुन्छ — गेटवे, प्रमाणपत्र भल्ट, नीतिहरू र अवलोकनीयता।
नभएको चाहिँ त्यसलाई कुनै वस्तुमा समेट्ने विकासकर्ता अनुभव हो, जुन **पुनःप्रयोगयोग्य,
खोज्न सकिने र पूर्वनिर्धारित रूपमा नियन्त्रित होस्**. त्यही Toolbox हो।

---

## २. Toolbox भनेको के हो

एउटा **Toolbox** भनेको **व्यवस्थित Foundry स्रोत**. हो। तपाईंले चयन गरिएका उपकरणहरूको सेट एकपटक परिभाषित गर्नुहुन्छ, तिनलाई व्यवस्थापन गर्नुहुन्छ
Foundry मा केन्द्रीय रूपमा र तिनलाई **एउटै MCP-संगत अन्तबिन्दुमार्फत उपलब्ध गराउनुहुन्छ** जुन कुनै पनि
एजेन्टले प्रयोग गर्न सक्छ। रनटाइममा प्लेटफर्मले व्यवस्थापन गर्छ **प्रमाणपत्र प्रविष्टि, टोकन नवीकरण र
संस्थागत नीति कार्यान्वयन**.

Toolbox एउटा व्यवस्थित स्रोत भएकाले, तपाईं उपकरणहरू थप्न, हटाउन वा पुनःकन्फिगर गर्न सक्नुहुन्छ **बिना
आफ्नो एजेन्टको कोड परिवर्तन नगरी** — एजेन्ट सधैँ एउटै अन्तबिन्दुमा जडान हुन्छ।

यस [Toolbox को परिचय](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ले उपकरणहरूसँग काम गर्ने चार तरिका वर्णन गर्छ:

| स्तम्भ | यसले के सम्भव बनाउँछ |
|--------|-----------------|
| **निर्माण** | उपकरणहरू छान्नुहोस्, तिनका जडानहरू कन्फिगर गर्नुहोस् र संस्करण प्रकाशित गर्नुहोस्। |
| **खोज** | हरेक मोडेल अनुरोधमा सबै परिभाषाहरू सूचीबद्ध नगरी सान्दर्भिक उपकरणहरू खोज्न उपकरण खोज सुविधा प्रयोग गर्नुहोस्। |
| **प्रयोग** | उपकरणहरू खोज्न र कल गर्न एजेन्टलाई एउटा MCP-संगत अन्तबिन्दुमा जडान गर्नुहोस्। |
| **शासन** | पहुँच, नीतिहरू र संस्करण प्रवर्द्धन केन्द्रीय रूपमा व्यवस्थापन गर्नुहोस्। |

प्रयोगको सतह **खुला छ**: कुनै पनि MCP-संगत रनटाइम वा क्लाइन्टले Toolbox प्रयोग गर्न सक्छ —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio वा
आफ्नै कोड।

Toolbox हरू एजेन्टका प्रकारहरूबीच साझा गरिन्छन्, होस्ट गरिएका एजेन्टका लागि मात्र आरक्षित हुँदैनन्।
Microsoft Copilot harness प्रयोग गर्ने प्रम्प्ट एजेन्टले **(पूर्वावलोकन)** मा
आफ्नो इन्स्ट्यान्स पहिचानका लागि **Foundry User** भूमिका चाहिन्छ; यो तपाईंको प्रयोगकर्ता भूमिकाभन्दा अलग हो।
एजेन्ट बनेपछि मात्र त्यो भूमिका तोक्नुहोस्; हेर्नुहोस्
[harness पहिचानका पूर्वापेक्षाहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox मा समावेश गर्न सकिने उपकरणका प्रकारहरू

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **एजेन्ट-देखि-एजेन्ट
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill सन्दर्भहरू (पूर्वावलोकन), साथै
**सुरक्षात्मक उपाय (RAI) नीति** Toolbox तहमा लागू गरिएको।

> **सुझाव:** मोडेलले मिल्दोजुल्दो उपकरणहरू छुट्याउन सकोस् भनेर फरक नाम र स्पष्ट विवरणहरू प्रयोग गर्नुहोस्।
> हेर्नुहोस् [toolbox मार्गदर्शिका](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> उपकरण, क्षेत्र, मोडेल र क्लाइन्टअनुसारको समर्थनका लागि।

---

## ३. Toolbox निर्माण गर्नुहोस्

यस पाठ्यक्रमको `azure-ai-projects` प्याकेज प्रयोग गरेर, प्रयोग गर्नुहोस् `project.toolboxes.create_version` र एउटा
Toolbox-विशिष्ट उपकरण वर्ग। तलको उदाहरणले पढ्न-मात्र मिल्ने
Microsoft Learn दस्तावेज खोज समावेश भएको संस्करण प्रकाशित गर्छ। **यसलाई चलाउँदा तपाईंको Foundry परियोजनामा लेखिन्छ**. यदि तपाईंसँग पहिले नै
Toolbox छ भने, यो चरण छोड्नुहोस् र यसको उपभोक्ता अन्तबिन्दु प्रयोग गर्नुहोस्।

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

सार्वजनिक Learn MCP सर्भरलाई पछिल्लो सेवासँग जोडिने प्रमाणपत्र आवश्यक पर्दैन। सुरक्षित सर्भरका लागि,
Foundry **जडान कन्फिगर गर्नुहोस्** र त्यसको सन्दर्भ दिनुहोस् `project_connection_id`; आफ्नो एजेन्टमा API
कुञ्जी नराख्नुहोस्। तपाईं REST API प्रयोग गरेर Toolbox हरू व्यवस्थापन गर्न सक्नुहुन्छ, `azd`वा Foundry Toolkit मार्फत।

---

## ४. आफ्नो एजेन्टबाट Toolbox प्रयोग गर्नुहोस्

Toolbox ले एउटा **MCP अन्तबिन्दु**. उपलब्ध गराउँछ। दुईवटा ढाँचा छन्:

| भूमिका | अन्तबिन्दु | कहिले प्रयोग गर्ने |
|------|----------|-------------|
| **Toolbox उपभोक्ता** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजेन्टहरू जडान गर्नुहोस्। यसले सधैँ **पूर्वनिर्धारित संस्करण**. |
| **उपलब्ध गराउँछ** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | प्रवर्द्धन गर्नुअघि कुनै खास संस्करण परीक्षण गर्नुहोस्। |

> **एजेन्टहरूलाई *उपभोक्ता* अन्तबिन्दुमा जडान गर्नुहोस्.** यसले सधैँ पूर्वनिर्धारित संस्करण उपलब्ध गराउने भएकाले, तपाईं
> नयाँ संस्करणहरू प्रवर्द्धन गर्न सक्नुहुन्छ **एजेन्ट कोड परिवर्तन वा पुनःडिप्लोय नगरी**.

### स्थानीय एजेन्ट जडान गर्नुहोस्

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) यसले प्रयोग गर्छ `FoundryToolbox`, जुन
पूर्वरिलिज `agent-framework-foundry-hosting` प्याकेजले उपलब्ध गराउँछ। मोडेल सेवाले चलाउने होस्ट गरिएको MCP उपकरणभन्दा फरक,
यो एडाप्टर तपाईंको एजेन्ट प्रक्रियामा चल्छ। यसले प्रमाणीकरण गर्छ **दुवै** उपकरण खोज र उपकरण कलहरू
र Toolbox का प्रत्येक उपकरणका स्वीकृति सेटिङहरूलाई Agent Framework का स्वीकृति अनुरोधमा रूपान्तरण गर्छ।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

यी चलहरू आफ्नो मूल डाइरेक्टरीमा सेट गर्नुहोस् `.env`. आफ्नै Toolbox को विश्वसनीय HTTPS अन्तबिन्दु प्रयोग गर्नुहोस्:
एडाप्टरले त्यस URL मा Foundry bearer टोकन पठाउँछ।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **पहिले प्रमाणीकरण गर्नुहोस्.** प्रमाणीकरण गरिएको MCP क्लाइन्ट प्रयोग गरी **संस्करण-विशिष्ट** अन्तबिन्दु र
> `tools/list` उपकरणका नामहरू जाँच्नुहोस्। सूची देखिनुले खोज सफल भएको प्रमाणित गर्छ, харин арын системд पहुँच भएको होइन: хувилбарыг дэвшүүлэхээс өмнө
> уншихад л зориулсан хэрэгслийн дуудлагыг туршина уу.

### Хэрэглээний жишээг ажиллуулна уу

Репозиторын үндсэн хавтсаас:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Портод зориулан гаргасан локал DevUI URL-ийг нээнэ үү **8096**. Хүсэлт гарвал
терминалд хэвлэгдсэн DevUI токеныг ашиглаарай; энэ нь зөвхөн тухайн локал сессэд зориулагдсан. Дээрх жишээнд “Search Microsoft
Learn for the prerequisites for a Foundry toolbox.” гэж асууна уу. Хайлтыг
зөвшөөрөхөөс өмнө хэрэгслийн нэр, аргументуудыг шалгана уу. Хайлт эсвэл дуудлагаас `401` वा `403`फर्किएमा, कुन पहिचानले Toolbox
मा पहुँच गर्छ र कुन जडानले त्यसको पछाडिको सेवामा पहुँच गर्छ भन्ने अलग-अलग जाँच्नुहोस्।

नमुनाको जडान जाँच्न **Azure बिना**, चलाउनुहोस् `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
यसले Foundry परियोजना होइन, लुपब्याक MCP सर्भर र कृत्रिम टोकन प्रयोग गर्छ।

---

## ५. संस्करण व्यवस्थापन: उपकरण परिवर्तनहरू सुरक्षित रूपमा जारी गर्नुहोस्

Toolbox संस्करण व्यवस्थापनले परिवर्तनहरू कहिले लागू हुन्छन् भन्ने स्पष्ट नियन्त्रण दिन्छ:

1. **सिर्जना गर्नुहोस्** परिमार्जित उपकरण सेटसहित Toolbox को नयाँ संस्करण।
2. **परीक्षण गर्नुहोस्** त्यसलाई संस्करण-विशिष्ट (विकासकर्ता) अन्तबिन्दुमा।
3. **प्रवर्द्धन गर्नुहोस्** तयार भएपछि त्यसलाई `default_version` मा।

प्रत्येक एजेन्टले **उपभोक्ता** अन्तबिन्दु प्रयोग गरेको छ भने प्रवर्द्धित संस्करण स्वतः प्राप्त गर्छ — **कुनै
कोड परिवर्तन वा पुनःडिप्लोय आवश्यक पर्दैन**. (तपाईंले सिर्जना गर्ने पहिलो संस्करण स्वतः पूर्वनिर्धारितमा प्रवर्द्धित हुन्छ।)

यो उपकरण शासनका लागि नीलो/हरियो डिप्लोयको समकक्ष हो: परिवर्तनलाई अलग्गै प्रमाणीकरण गर्नुहोस्,
त्यसपछि सबै उपभोक्ताका लागि एकैचोटि पूर्वनिर्धारित परिवर्तन गर्नुहोस्।

---

## ६. शासन: Toolbox ले नियन्त्रण कसरी सुधार्छ

Toolbox **पूर्वनिर्धारित रूपमा नियन्त्रित हुन्छ**. तपाईंले जान्नुपर्ने शासनका उपायहरू:

- **RBAC.** तोक्नुहोस् **Foundry User** भूमिका Toolbox को परियोजनामा **त्यो विकासकर्तालाई** जसले
  संस्करणहरू व्यवस्थापन गर्छ र OAuth प्रवाहका लागि, प्रत्येक **अन्तिम प्रयोगकर्ता** जसको पहिचान प्रतिनिधित्व गरिन्छ।
  प्रम्प्ट एजेन्टहरूलाई आफ्नै इन्स्ट्यान्स पहिचानमा पनि भूमिका तोकिएको हुनुपर्छ। होस्ट गरिएका एजेन्टका लागि,
  कल गर्ने पहिचान र जडानका प्रमाणीकरण आवश्यकताहरू जाँच्नुहोस्; विकासकर्ताका
  अनुमतिहरू रनटाइममा पनि लागू हुन्छन् भनी नमान्नुहोस्।
- **केन्द्रीकृत प्रमाणपत्रहरू.** उपकरण प्रमाणपत्रहरू Foundry **जडानहरूमा**, र एजेन्ट कोडमा होइन,
  वा `.env` फाइलहरूमा रहन्छन्। प्लेटफर्मले रनटाइममा तिनलाई प्रविष्ट गर्छ र टोकन नवीकरण गर्छ।
- **सुरक्षात्मक उपायहरू (RAI नीति).** मार्फत Toolbox संस्करणमा नाम दिइएको जिम्मेवार-AI नीति संलग्न गर्नुहोस्
  `policies.rai_config.rai_policy_name`. यो **Toolbox तहमा**, स्वतन्त्र रूपमा चल्छ, कुनै पनि
  मोडेल-तहको सामग्री फिल्टरबाट अलग रही उपकरणका इनपुट र आउटपुट जाँच्दै।
- **MCP स्वीकृति.** `tools/list` ले प्रत्येक उपकरणको नीति रिपोर्ट गर्छ। Toolbox अन्तबिन्दुले **गर्दैन**
  रोक `tools/call` भनेको `require_approval="always"`का लागि: **एजेन्ट रनटाइमले** प्रत्येक कलअघि रोकेर पर्खनुपर्छ
  प्रयोगकर्ताको निर्णयका लागि। एडाप्टरको मेटाडेटा नीतिलाई “कहिल्यै आवश्यक नपर्ने” भनेर सबैमा लागू नगर्नुहोस्। हेर्नुहोस्
  । [उपकरण स्वीकृति लागू गर्नुहोस्](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **निजी नेटवर्किङ.** Toolbox ले संस्थाका लागि भर्चुअल नेटवर्क कन्फिगरेसन समर्थन गर्छ, जसले
  ट्राफिक आफ्नै नेटवर्कभित्र राख्छ।
- **दृश्यता.** उपकरणहरू केन्द्रीय रूपमा सूचीबद्ध भएकाले, अन्ततः तपाईंले के
  उपलब्ध छ र कसले प्रयोग गर्छ भन्ने सूची पाउनुहुन्छ।

---

## व्यावहारिक अभ्यासहरू

1. **पाठ ४ लाई पुनर्संरचना गर्नुहोस्.** पाठ ४ को एजेन्टले Microsoft Learn MCP उपकरण हार्डकोड गर्छ। त्यो उपकरणलाई कसरी
   एउटा `agent-tools` Toolbox मा सारेर पुनःनिर्देशित गर्नुहुन्छ भनी खाका बनाउनुहोस् `main.py` Toolbox उपभोक्ता
   अन्तबिन्दुमा। के परिवर्तन हुन्छ `main.py`मा? त्यहाँ अब के रहँदैन?
2. **संस्करण अद्यावधिकको योजना बनाउनुहोस्.** पाँचवटा एजेन्टले प्रयोग गरिरहेको प्रत्यक्ष Toolbox मा Web Search उपकरण थप्नुपर्छ।
   सिर्जना → परीक्षण → प्रवर्द्धन क्रम वर्णन गर्नुहोस् र पाँचमध्ये कुनै पनि एजेन्ट
   किन पुनःडिप्लोय गर्नुपर्दैन भन्ने व्याख्या गर्नुहोस्।
3. **प्रमाणीकरणका पहिचानहरू छान्नुहोस्.** OAuth-आधारित MCP उपकरणलाई Toolbox मार्फत कल गर्ने होस्ट गरिएको एजेन्टका लागि,
   कुन पहिचानहरूलाई **Foundry User** भूमिका चाहिन्छ र किन, सूचीबद्ध गर्नुहोस्।
4. **सुरक्षात्मक उपायको स्थान.** मोडेल-तहको सामग्री फिल्टर र
   Toolbox सुरक्षात्मक उपायबीचको भिन्नता व्याख्या गर्नुहोस्, र Toolbox सुरक्षात्मक उपाय विशेष रूपमा आवश्यक पर्ने एउटा परिदृश्य दिनुहोस्।

---

## सम्बन्धित: सीपहरू

Toolbox ले साझा गर्छ **उपकरणहरू** (एजेन्टले कल गर्न सक्ने वस्तुहरू). एउटा **सीपले** साझा गर्छ **निर्देशनहरू** (एजेन्टले पालना गर्ने, संस्करणसहितको ज्ञान प्याकेज). [पाठ १४](../lesson-14-memory-and-skills/README.md) (पूर्वावलोकन) ले यी दुईको तुलना गर्छ र सीप कसरी सिर्जना तथा संस्करण व्यवस्थापन गर्ने देखाउँछ।

---

## स्रोतहरू

- [Foundry मा Toolbox सिर्जना, परीक्षण र डिप्लोय गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [उपकरण सूची — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry प्रदायक (उपकरणहरू)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [सुरक्षात्मक उपायहरूको परिचय](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code मा Foundry प्रयोग गर्न सुरु गर्नुहोस् (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service को परिचय](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry मा प्रम्प्ट एजेन्टहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रम्प्ट एजेन्टहरूसँग Microsoft Copilot harness प्रयोग गर्नुहोस् (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness घोषणा र होस्ट गरिएको एजेन्टको लचिलोपन](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मा Microsoft Copilot harness द्वारा सञ्चालित एजेन्टहरू](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot का लागि घोषणात्मक र अनुकूलित इन्जिन एजेन्टहरूको तुलना गर्नुहोस्](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework र Foundry Agent Service को एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**अघिल्लो:** [पाठ ५ — उत्पादनका लागि होस्ट गरिएका एजेन्टहरू](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **अर्को:** [पाठ ७ — बहु-एजेन्ट र A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->