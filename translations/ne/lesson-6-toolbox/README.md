# पाठ ६: Microsoft Toolbox — एजेन्टहरूका लागि नियन्त्रित उपकरणहरू

द्वारा [पाठ ५](../lesson-5-hosted-agents-production/README.md) मा तपाईंको होस्ट गरिएको एजेन्ट चल्छ
उत्पादन परिवेशमा, तपाईंको संस्थालाई आवश्यक भण्डारण र शासन व्यवस्थासहित। तर
पाठ ४ को एजेन्टलाई फर्केर हेर्नुहोस्: प्रत्येक उपकरण **हार्डकोड गरिएको** थियो `main.py` — Microsoft Learn MCP URL,
फाइल-खोज भेक्टर स्टोर, आदि। यो एउटा एजेन्टका लागि काम गर्छ। तर यो **गर्दैन** दर्जनौँ एजेन्ट र टोली भएको
संस्थामा विस्तार।

यस पाठले **Microsoft Toolbox**: परिचय गराउँछ, जुन Foundry ले तपाईंलाई चयन गरिएका उपकरणहरूको
समूह **एकपटक परिभाषित गर्न,**, केन्द्रीय रूपमा व्यवस्थापन गर्न **र**, कुनै पनि एजेन्टलाई एउटै **एकल,
नियन्त्रित अन्तिमबिन्दुमार्फत उपलब्ध गराउन**. Toolbox सेवा सामान्य रूपमा उपलब्ध छ [Toolbox सेवा सामान्य रूपमा उपलब्ध छ](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
व्यक्तिगत उपकरणहरू र क्लाइन्ट एकीकरणहरूको जारी अवस्थाचाहिँ फरक हुन सक्छ।

## सिकाइका उद्देश्यहरू

यो पाठको अन्त्यसम्ममा तपाईंले गर्न सक्नुहुनेछ:

- Toolbox ले समाधान गर्ने उपकरणहरूको अव्यवस्थाको समस्या व्याख्या गर्नुहोस्।
- Toolbox उपकरणहरू कसरी निर्माण, खोज, प्रयोग र शासन गर्ने भनेर वर्णन गर्नुहोस्।
- **निर्माण गर्नुहोस्** Foundry SDK प्रयोग गरेर Toolbox संस्करण।
- **प्रयोग गर्नुहोस्** एउटै MCP अन्तिमबिन्दुमार्फत स्थानीय Microsoft Agent Framework एजेन्टबाट Toolbox।
- प्रयोग गर्नुहोस् **संस्करण व्यवस्थापन** एजेन्टको कोड नबदली वा पुनःपरिनियोजन नगरी उपकरण परिवर्तनहरू उपलब्ध गराउन।
- लागू गर्नुहोस् **शासन**: RBAC, प्रमाणपत्र प्रविष्टि र सुरक्षा-सीमा (RAI) नीतिहरू।

---

## पूर्वापेक्षाहरू

1. पूरा गरेको [पाठ ४](../lesson-4-agentdeployment/README.md) र आदर्श रूपमा
   [पाठ ५](../lesson-5-hosted-agents-production/README.md).
2. एउटा **Microsoft Foundry** परियोजना, जसमा Toolbox स्रोतहरू सिर्जना र व्यवस्थापन गर्ने अनुमति होस्।
3. **Azure CLI** प्रमाणीकरण गरिएको: `az login`। नमुनाले टोकनहरू अनुरोध गर्छ
   `https://ai.azure.com/.default` तपाईंको विकासकर्ता पहिचान प्रयोग गरेर।
4. **Python 3.12+** पाठ्यक्रमका निर्भरताहरू स्थापना गरिएको (`python -m pip install -r requirements.txt`
   रिपोजिटरीको मूल डाइरेक्टरीबाट).
5. एउटा मोडेल परिनियोजन (उदाहरणका लागि `gpt-5.1`)। मूल डाइरेक्टरीमा `.env`सेट गर्नुहोस् `FOUNDRY_PROJECT_ENDPOINT`
   तपाईंको परियोजना अन्तिमबिन्दुमा र `FOUNDRY_MODEL` लाई **परिनियोजन नाममा**.

---

## १. समस्या: उपकरणहरूको अव्यवस्था

एउटा एजेन्ट धेरै उपकरणहरूमा निर्भर हुन सक्छ — REST API, MCP सर्भर, कनेक्टर र फ्लो — र ती प्रत्येक
को आफ्नै प्रमाणीकरण विधि र स्वामित्व लिने टोली हुन्छ। संस्थाभरि विस्तार गर्दा:

- टोलीहरूले **उही उपकरणहरू फेरि कार्यान्वयन गर्छन्** स्वतन्त्र रूपमा।
- **प्रमाणपत्रहरू दोहोरिन्छन्** एजेन्ट र रिपोजिटरीहरूमा।
- **शासन असंगत हुन्छ** — प्रत्येक एजेन्टले आफैँ (नीति लागू गर्छ) वा बिर्सन्छ।
- त्यहाँ **थोरै दृश्यता** हुन्छ—कस्ता उपकरणहरू छन् वा तिनलाई कसले प्रयोग गरिरहेको छ भन्नेबारे।

विकासकर्ताहरूको काम रोकिन्छ — मोडेलहरू सक्षम नभएर होइन, बरु **उपकरण एकीकरण नै
अड्चन बनेकाले**.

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

ठूला संस्थाहरूसँग पूर्वाधार पहिल्यै हुन्छ — गेटवे, प्रमाणपत्र भल्ट, नीतिहरू र अवलोकनीयता।
कमी भनेको त्यसलाई यस्तो कुनै वस्तुमा समेट्ने विकासकर्ता अनुभवको थियो, जुन **पुनःप्रयोगयोग्य,
खोज्न सकिने र पूर्वनिर्धारित रूपमा नियन्त्रित होस्**. त्यही Toolbox हो।

---

## २. Toolbox भनेको के हो

एउटा **Toolbox** भनेको **व्यवस्थित Foundry स्रोत**. हो। तपाईंले चयन गरिएका उपकरणहरूको समूह एकपटक परिभाषित गर्नुहुन्छ, तिनलाई
Foundry मा केन्द्रीय रूपमा व्यवस्थापन गर्नुहुन्छ र तिनलाई **एउटै MCP-सँग मिल्ने अन्तिमबिन्दुमार्फत उपलब्ध गराउनुहुन्छ** जुन कुनै पनि
एजेन्टले प्रयोग गर्न सक्छ। कार्यसमयमा प्लेटफर्मले **प्रमाणपत्र प्रविष्टि, टोकन नवीकरण र
संस्थागत नीति कार्यान्वयन**.

सम्हाल्छ। Toolbox व्यवस्थित स्रोत भएकाले तपाईं उपकरणहरू थप्न, हटाउन वा पुनःकन्फिगर गर्न सक्नुहुन्छ **बिना
आफ्नो एजेन्टको कोड परिवर्तन नगरी** — एजेन्ट सधैँ उही अन्तिमबिन्दुमा जडान हुन्छ।

Toolbox [को अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ले उपकरणहरूसँग काम गर्ने चार तरिकाहरू वर्णन गर्छ:

| स्तम्भ | यसले के सम्भव बनाउँछ |
|--------|-----------------|
| **निर्माण** | उपकरणहरू छान्नुहोस्, तिनका जडानहरू कन्फिगर गर्नुहोस् र संस्करण प्रकाशित गर्नुहोस्। |
| **खोज** | हरेक मोडेल अनुरोधमा सबै परिभाषाहरू सूचीबद्ध नगरी सान्दर्भिक उपकरणहरू फेला पार्न उपकरण खोज प्रयोग गर्नुहोस्। |
| **प्रयोग** | उपकरणहरू पत्ता लगाउन र चलाउन एजेन्टलाई एउटै MCP-सँग मिल्ने अन्तिमबिन्दुमा जडान गर्नुहोस्। |
| **शासन** | पहुँच, नीतिहरू र संस्करणको प्रवर्द्धन केन्द्रीय रूपमा व्यवस्थापन गर्नुहोस्। |

प्रयोग गर्ने इन्टरफेस **खुला छ**: कुनै पनि MCP-सँग मिल्ने रनटाइम वा क्लाइन्टले Toolbox प्रयोग गर्न सक्छ —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio वा
अनुकूलित कोड।

Toolbox हरू एजेन्टका प्रकारहरूबीच साझा हुन्छन्; ती होस्ट गरिएका एजेन्टहरूका लागि मात्र सीमित छैनन्।
Microsoft Copilot harness प्रयोग गर्ने प्रम्प्ट एजेन्टले **(पूर्वावलोकन)** Toolbox चलाउन सक्छ, तर यसको आफ्नै
इन्स्ट्यान्स पहिचानलाई परियोजनामा **Foundry User** भूमिका चाहिन्छ, तपाईंको प्रयोगकर्ता भूमिकाभन्दा अलग।
एजेन्ट बनेपछि मात्र यो भूमिका तोक्नुहोस्; हेर्नुहोस्
[harness पहिचानका पूर्वापेक्षाहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox मा समावेश गर्न सकिने उपकरणका प्रकारहरू

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **एजेन्ट-देखि-एजेन्ट
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill सन्दर्भहरू (पूर्वावलोकन), साथै
**Guardrail (RAI) नीति** Toolbox तहमा लागू गरिएको।

> **सुझाव:** मोडेलले उस्तै उपकरणहरू छुट्याउन सकोस् भनेर फरक नाम र स्पष्ट विवरण प्रयोग गर्नुहोस्।
> हेर्नुहोस् [Toolbox मार्गदर्शिका](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> उपकरण, क्षेत्र, मोडेल र क्लाइन्टअनुसारको समर्थनका लागि।

---

## ३. Toolbox निर्माण गर्नुहोस्

पाठ्यक्रमको `azure-ai-projects` प्याकेजसँग `project.toolboxes.create_version` र एउटा
Toolbox-विशेष उपकरण वर्ग प्रयोग गर्नुहोस्। तलको उदाहरणले पढ्न-मात्र मिल्ने
Microsoft Learn कागजात खोज समावेश भएको संस्करण प्रकाशित गर्छ। **यसलाई चलाउँदा तपाईंको Foundry परियोजनामा लेखिन्छ**. यदि तपाईंसँग पहिल्यै
Toolbox छ भने, यो चरण छोड्नुहोस् र यसको उपभोक्ता अन्तिमबिन्दु प्रयोग गर्नुहोस्।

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

सार्वजनिक Learn MCP सर्भरलाई पछिल्लो सेवासँग जोड्ने प्रमाणपत्र आवश्यक पर्दैन। सुरक्षित सर्भरका लागि,
Foundry **जडान** कन्फिगर गरेर त्यसको सन्दर्भ दिनुहोस् `project_connection_id`; आफ्नो एजेन्टमा API
कुञ्जी नराख्नुहोस्। तपाईं REST API प्रयोग गरेर पनि Toolbox व्यवस्थापन गर्न सक्नुहुन्छ, `azd`, वा Foundry Toolkit बाट।

---

## ४. आफ्नो एजेन्टबाट Toolbox प्रयोग गर्नुहोस्

Toolbox ले एउटा **MCP अन्तिमबिन्दु**. उपलब्ध गराउँछ। दुईवटा ढाँचा छन्:

| भूमिका | अन्तिमबिन्दु | कहिले प्रयोग गर्ने |
|------|----------|-------------|
| **Toolbox उपभोक्ता** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजेन्टहरू जडान गर्छ। सधैँ **पूर्वनिर्धारित संस्करण**. |
| **उपलब्ध गराउँछ** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | प्रवर्द्धन गर्नुअघि कुनै खास संस्करण परीक्षण गर्नुहोस्। |

> **एजेन्टहरूलाई *उपभोक्ता* अन्तिमबिन्दुमा जडान गर्नुहोस्.** यसले सधैँ पूर्वनिर्धारित संस्करण उपलब्ध गराउने भएकाले तपाईं
> नयाँ संस्करणहरू प्रवर्द्धन गर्न सक्नुहुन्छ **एजेन्टको कोड नबदली वा पुनःपरिनियोजन नगरी**.

### स्थानीय एजेन्ट जडान गर्नुहोस्

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) प्रयोग गर्छ `FoundryToolbox`, जुन
पूर्व-रिलिज `agent-framework-foundry-hosting` प्याकेजले उपलब्ध गराउँछ। मोडेल सेवाले चलाउने होस्ट गरिएको MCP उपकरणभन्दा फरक रूपमा,
यो एडाप्टर तपाईंको एजेन्ट प्रक्रियाभित्र चल्छ। यसले प्रमाणीकरण गर्छ **दुवै** उपकरण पत्ता लगाउने कार्य र उपकरण कलहरू
र Toolbox का प्रति-उपकरण स्वीकृति सेटिङहरूलाई Agent Framework का स्वीकृति अनुरोधहरूमा रूपान्तरण गर्छ।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

यी चरहरू आफ्नो मूल डाइरेक्टरीमा सेट गर्नुहोस् `.env`. आफ्नै Toolbox को विश्वसनीय HTTPS अन्तिमबिन्दु प्रयोग गर्नुहोस्:
एडाप्टरले त्यस URL मा Foundry bearer token पठाउँछ।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **पहिले पुष्टि गर्नुहोस्.** यस **संस्करण-विशिष्ट** अन्तिमबिन्दु र
> `tools/list` प्रयोग गरेर प्रमाणित MCP क्लाइन्ट चलाउनुहोस् र उपकरणका नामहरू जाँच्नुहोस्। सूची देखिनुले खोज सम्भव भएको प्रमाणित गर्छ, पछिल्लो पहुँच होइन: संस्करण प्रवर्द्धन गर्नुअघि
> पढ्न-मात्र मिल्ने उपकरण कल परीक्षण गर्नुहोस्।

### उपभोग नमुना चलाउनुहोस्

रिपोजिटरीको मूल डाइरेक्टरीबाट:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

पोर्ट **8096**. का लागि छापिएको स्थानीय DevUI URL खोल्नुहोस्।
यदि अनुरोध आयो भने आफ्नो टर्मिनलमा छापिएको DevUI टोकन प्रयोग गर्नुहोस्; यो स्थानीय सत्रका लागि मात्र हो। माथिको उदाहरणमा, “Microsoft
Learn मा Foundry toolbox का पूर्वापेक्षाहरू खोज्नुहोस्” भनेर सोध्नुहोस्। खोज स्वीकृत गर्नुअघि उपकरणको नाम र तर्कहरू जाँच्नुहोस्। यदि खोज वा कलले
वा `401` फिर्ता गरेमा, `403`कुन पहिचानले
Toolbox पहुँच गर्छ र कुन जडानले छुट्टै रूपमा यसको पछिल्लो सेवा पहुँच गर्छ भन्ने जाँच्नुहोस्।

नमुना जडान जाँच्न **Azure बिना**, चलाउनुहोस् `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
यसले Foundry परियोजना होइन, loopback MCP सर्भर र कृत्रिम टोकन प्रयोग गर्छ।

---

## ५. संस्करण व्यवस्थापन: उपकरण परिवर्तनहरू सुरक्षित रूपमा उपलब्ध गराउनुहोस्

Toolbox संस्करण व्यवस्थापनले परिवर्तनहरू कहिले लागू हुन्छन् भन्ने स्पष्ट नियन्त्रण दिन्छ:

1. **सिर्जना गर्नुहोस्** अद्यावधिक गरिएको उपकरण समूहसहित Toolbox को नयाँ संस्करण।
2. **परीक्षण गर्नुहोस्** यसलाई संस्करण-विशिष्ट (विकासकर्ता) अन्तिमबिन्दुमा।
3. **प्रवर्द्धन गर्नुहोस्** यसलाई `default_version` तयार भएपछि।

प्रत्येक एजेन्टले **उपभोक्ता** अन्तिमबिन्दुतर्फ संकेत गरेको हुन्छ र प्रवर्द्धित संस्करण स्वतः प्राप्त गर्छ — **कुनै
कोड परिवर्तन वा पुनःपरिनियोजन हुँदैन**. (तपाईंले सिर्जना गर्ने पहिलो संस्करण स्वतः पूर्वनिर्धारितमा प्रवर्द्धित हुन्छ।)

यो उपकरण-शासनको blue/green परिनियोजनसँग मिल्दोजुल्दो तरिका हो: तपाईं परिवर्तनलाई अलग रूपमा प्रमाणित गर्नुहुन्छ,
त्यसपछि सबै उपभोक्ताका लागि एकैपटक पूर्वनिर्धारित परिवर्तन गर्नुहुन्छ।

---

## ६. शासन: Toolbox ले नियन्त्रण कसरी सुधार्छ

Toolbox **पूर्वनिर्धारित रूपमै नियन्त्रित हुन्छ**. तपाईंले जान्नुपर्ने शासन नियन्त्रणहरू:

- **RBAC.** Toolbox को परियोजनामा **Foundry User** भूमिका प्रदान गर्नुहोस् **संस्करणहरू व्यवस्थापन गर्ने** विकासकर्तालाई,
  र OAuth प्रवाहका लागि, प्रत्येक **अन्तिम प्रयोगकर्तालाई** जसको पहिचान प्रोक्सीमार्फत प्रयोग हुन्छ।
  प्रम्प्ट एजेन्टहरूलाई पनि आफ्नै इन्स्ट्यान्स पहिचानमा यो भूमिका तोकिएको हुनुपर्छ। होस्ट गरिएका एजेन्टहरूका लागि,
  कल गर्ने पहिचान र जडानका प्रमाणीकरण आवश्यकताहरू जाँच्नुहोस्; विकासकर्ताका अनुमतिहरू रनटाइममा पनि लागू हुन्छन् भनी नठान्नुहोस्।
  तपाईंका विकासकर्ता अनुमतिहरू रनटाइममा पनि लागू हुन्छन् भनी नमान्नुहोस्।
- **केन्द्रीकृत प्रमाणपत्रहरू.** उपकरणका प्रमाणपत्रहरू Foundry **जडानहरूमा**, रहन्छन्, एजेन्टको कोडमा होइन
  वा `.env` फाइलहरूमा। प्लेटफर्मले कार्यसमयमा ती प्रविष्ट गर्छ र टोकनहरू नवीकरण गर्छ।
- **सुरक्षा-सीमाहरू (RAI नीति).** यसबाट Toolbox संस्करणमा नाम दिइएको जिम्मेवार-AI नीति जोड्नुहोस्
  `policies.rai_config.rai_policy_name`। यो **Toolbox तहमा**, कुनै पनि
  मोडेल-स्तरको सामग्री फिल्टरबाट स्वतन्त्र रूपमा चल्छ र उपकरणका इनपुट तथा आउटपुट जाँच गर्छ।
- **MCP स्वीकृति.** `tools/list` ले प्रति-उपकरण नीति जनाउँछ। Toolbox अन्तिमबिन्दुले **गर्दैन**
  रोक्दैन `tools/call` का लागि `require_approval="always"`मा: **एजेन्ट रनटाइमले** प्रत्येक कलअघि रोकेर पर्खनुपर्छ
  प्रयोगकर्ताको निर्णयका लागि। एडाप्टरको मेटाडेटा नीतिलाई “कहिल्यै आवश्यक नपर्ने” भन्ने सर्वव्यापी सेटिङले ओभरराइड नगर्नुहोस्। हेर्नुहोस्
  हेर्नुहोस् [उपकरण स्वीकृति लागू गर्नुहोस्](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **निजी नेटवर्किङ.** आफ्नो नेटवर्कभित्रै ट्राफिक
  राख्ने संस्थाहरूका लागि Toolbox ले भर्चुअल-नेटवर्क कन्फिगरेसनहरू समर्थन गर्छ।
- **दृश्यता.** उपकरणहरू केन्द्रीय रूपमा सूचीबद्ध भएकाले, अन्ततः तपाईंले के
  उपलब्ध छ र कसले प्रयोग गर्छ भन्ने सूची पाउनुहुन्छ।

---

## व्यावहारिक अभ्यासहरू

1. **पाठ ४ लाई पुनर्संरचना गर्नुहोस्.** पाठ ४ को एजेन्टले Microsoft Learn MCP उपकरण हार्डकोड गरेको छ। तपाईंले त्यो उपकरण कसरी
   एउटा `agent-tools` Toolbox मा सारेर `main.py` लाई Toolbox उपभोक्ता
   अन्तिमबिन्दुतर्फ पुनःनिर्देशित गर्नुहुन्छ, त्यसको खाका बनाउनुहोस्। के परिवर्तन हुन्छ `main.py`मा? त्यहाँ अब के रहँदैन?
2. **संस्करण अद्यावधिकको योजना बनाउनुहोस्.** तपाईंले पाँचवटा
   एजेन्टले प्रयोग गरिरहेको सक्रिय Toolbox मा Web Search उपकरण थप्नुपर्छ। सिर्जना → परीक्षण → प्रवर्द्धन क्रम वर्णन गर्नुहोस् र पाँचमध्ये कुनै पनि एजेन्टलाई
   पुनःपरिनियोजन किन आवश्यक पर्दैन भन्ने व्याख्या गर्नुहोस्।
3. **प्रमाणीकरणका पहिचानहरू छान्नुहोस्.** OAuth-आधारित MCP उपकरणलाई
   Toolbox मार्फत चलाउने होस्ट गरिएको एजेन्टका लागि, कुन पहिचानहरूलाई **Foundry User** भूमिका चाहिन्छ र किन भन्ने सूची बनाउनुहोस्।
4. **सुरक्षा-सीमाको स्थान.** मोडेल-स्तरको सामग्री फिल्टर र
   Toolbox सुरक्षा-सीमाबीचको भिन्नता व्याख्या गर्नुहोस्, र Toolbox सुरक्षा-सीमा विशेष रूपमा आवश्यक पर्ने एउटा परिस्थिति बताउनुहोस्।

---

## सम्बन्धित: सीपहरू

Toolbox ले **उपकरणहरू** (एजेन्टले चलाउन सक्ने वस्तुहरू)साझा गर्छ। एउटा **सीपले** साझा गर्छ **निर्देशनहरू** (एजेन्टले पालना गर्ने ज्ञानको संस्करणयुक्त प्याकेज). [पाठ १४](../lesson-14-memory-and-skills/README.md) (पूर्वावलोकन) ले यी दुईको तुलना गर्छ र सीप कसरी सिर्जना तथा संस्करण व्यवस्थापन गर्ने भनेर देखाउँछ।

---

## स्रोतहरू

- [Foundry मा Toolbox सिर्जना, परीक्षण र परिनियोजन गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [उपकरण सूची — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry प्रदायक (उपकरणहरू)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [सुरक्षा-सीमाहरूको अवलोकन](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code मा Foundry प्रयोग गर्न सुरु गर्नुहोस् (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service को अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry मा प्रम्प्ट एजेन्टहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रम्प्ट एजेन्टहरूसँग Microsoft Copilot harness प्रयोग गर्नुहोस् (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness घोषणा र होस्ट गरिएको एजेन्टको सहनशीलता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मा Microsoft Copilot harness द्वारा सञ्चालित एजेन्टहरू](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot का लागि declarative र custom engine एजेन्टहरूको तुलना गर्नुहोस्](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework लाई Foundry Agent Service सँग एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**अघिल्लो:** [पाठ ५ — उत्पादनका लागि होस्ट गरिएका एजेन्टहरू](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **अर्को:** [पाठ ७ — बहु-एजेन्ट र A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->