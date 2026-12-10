# पाठ ६: Microsoft Toolbox — एजेन्टहरूका लागि शासित उपकरणहरू

पाठ [५ सम्म आइपुग्दा](../lesson-5-hosted-agents-production/README.md) तपाईंको होस्ट गरिएको एजेन्ट
तपाईंको संस्थालाई आवश्यक भण्डारण र शासन व्यवस्थासहित उत्पादन वातावरणमा चल्छ। तर
पाठ ४ को एजेन्टलाई फर्केर हेर्नुहोस्: प्रत्येक उपकरण **हार्डकोड गरिएको** थियो, `main.py` मा — Microsoft Learn MCP URL,
फाइल-खोज भेक्टर स्टोर आदि। यो एउटा एजेन्टका लागि काम गर्छ। यो **भने** दर्जनौं एजेन्ट र टोली भएको
संस्थाका लागि विस्तारित हुँदैन।

यस पाठमा परिचय दिइन्छ **Microsoft Toolbox को**: Foundry ले यसमार्फत उपकरणहरूको छनोट गरिएको समूह
परिभाषित गर्न, **एक पटक**, तिनलाई **केन्द्रीय रूपमा**, व्यवस्थापन गर्न र कुनै पनि एजेन्टलाई **एउटै
शासित एन्डपोइन्टमार्फत उपलब्ध गराउन दिन्छ**.

## सिकाइ उद्देश्यहरू

यस पाठको अन्त्यसम्ममा तपाईंले यी काम गर्न सक्नुहुनेछ:

- Toolbox ले समाधान गर्ने उपकरणहरूको अनियन्त्रित विस्तारको समस्या व्याख्या गर्ने।
- Toolbox का **Build** र **Consume** स्तम्भहरू तथा यसमा समावेश हुन सक्ने उपकरणका प्रकारहरू वर्णन गर्ने।
- **Build** Foundry SDK प्रयोग गरेर toolbox को संस्करण बनाउने।
- **Consume** एउटै MCP एन्डपोइन्टमार्फत Microsoft Agent Framework मा होस्ट गरिएको एजेन्टबाट toolbox प्रयोग गर्ने।
- एजेन्टको कोड परिवर्तन वा पुनः डिप्लोय नगरी उपकरणमा परिवर्तन जारी गर्न **संस्करण व्यवस्थापन** प्रयोग गर्ने।
- यी **शासन**: नीतिहरू लागू गर्ने: RBAC, क्रेडेन्सियल इन्जेक्सन र गार्डरेल (RAI) सम्बन्धी नीतिहरू।

---

## पूर्वआवश्यकताहरू

1. पूरा गरेको [पाठ ४](../lesson-4-agentdeployment/README.md) र सम्भव भए
   [पाठ ५](../lesson-5-hosted-agents-production/README.md).
2. एउटा **Microsoft Foundry** प्रोजेक्ट, जसमा toolbox स्रोतहरू सिर्जना र व्यवस्थापन गर्ने अनुमति छ।
3. **Azure CLI** प्रमाणीकरण गरिएको: `az login`। Foundry toolbox API हरूलाई
   `https://ai.azure.com/.default` टोकन स्कोप आवश्यक पर्छ (तलको कोडमा देखाइएको).
4. **Python 3.12+** वा पछिल्लो, कोर्सका निर्भरताहरू इन्स्टल गरिएको (`pip install -r ../requirements.txt`).
5. हाल प्रचलित, सेवानिवृत्त नगरिएको मोडेल डिप्लोयमेन्ट (उदाहरणका लागि `gpt-5.1`)। सेवानिवृत्त GPT-4o / GPT-4.1 बाट बच्नुहोस्।

---

## १. समस्या: उपकरणहरूको अनियन्त्रित विस्तार

एउटा एजेन्ट धेरै उपकरणहरूमा निर्भर हुन सक्छ — REST API, MCP सर्भर, कनेक्टर र फ्लोहरू — प्रत्येकको
आफ्नै प्रमाणीकरण मोडेल र जिम्मेवार टोली हुन्छ। संस्थाभरि विस्तार गर्दा:

- टोलीहरूले **एउटै उपकरण पुनः कार्यान्वयन गर्छन्** स्वतन्त्र रूपमा।
- **क्रेडेन्सियलहरू दोहोरिन्छन्** एजेन्ट र रिपोहरूमा।
- **शासन असंगत हुन्छ** — प्रत्येक एजेन्टले आफ्नै तरिकाले नीति लागू गर्छ (वा बिर्सन्छ) ।
- त्यहाँ **एकदम कम दृश्यता हुन्छ** कुन उपकरण छन् वा कसले प्रयोग गरिरहेको छ भन्नेबारे।

विकासकर्ताहरूको काम रोकिन्छ — मोडेलहरू सक्षम नभएकाले होइन, बरु **उपकरण एकीकरण
अवरोध बन्छ**.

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

संस्थाहरूसँग पहिले नै पूर्वाधार छ — गेटवे, क्रेडेन्सियल भल्ट, नीति र अब्जर्भेबिलिटी।
अभाव भएको कुरा थियो त्यसलाई यसरी प्याकेज गर्ने विकासकर्ता अनुभव, जुन **पुनः प्रयोगयोग्य,
खोज्न सकिने र पूर्वनिर्धारित रूपमै शासित होस्**. त्यही हो Toolbox।

---

## २. Toolbox के हो

एउटा **Toolbox** हो **व्यवस्थापन गरिएको Foundry स्रोत**. तपाईं उपकरणहरूको छनोट गरिएको समूह एक पटक परिभाषित गर्नुहुन्छ,
तिनलाई Foundry मा केन्द्रीय रूपमा व्यवस्थापन गर्नुहुन्छ र **एउटै MCP-संगत एन्डपोइन्टमार्फत** उपलब्ध गराउनुहुन्छ, जुन कुनै पनि
एजेन्टले प्रयोग गर्न सक्छ। रनटाइममा प्लेटफर्मले **क्रेडेन्सियल इन्जेक्सन, टोकन रिफ्रेस र
इन्टरप्राइज नीति प्रवर्तन**.

Toolbox व्यवस्थापन गरिएको स्रोत भएकाले तपाईं उपकरण थप्न, हटाउन वा पुनः कन्फिगर गर्न सक्नुहुन्छ **बिना
आफ्नो एजेन्टको कोड परिवर्तन** — एजेन्ट सधैं उही एन्डपोइन्टमा जडान हुन्छ।

Toolbox ले उपकरणको जीवनचक्र चार स्तम्भमार्फत समेट्छ; **Build** र **Consume** हाल उपलब्ध
छन्:

| स्तम्भ | स्थिति | यसले के सम्भव बनाउँछ |
|--------|--------|-----------------|
| **Build** | हाल उपलब्ध | उपकरण छान्ने, प्रमाणीकरण केन्द्रीय रूपमा कन्फिगर गर्ने र कुनै पनि टोलीले प्रयोग गर्न सक्ने पुनः प्रयोगयोग्य toolbox प्रकाशित गर्ने। |
| **Consume** | हाल उपलब्ध | Toolbox का सबै उपकरण गतिशील रूपमा पत्ता लगाउन र चलाउन कुनै पनि एजेन्टलाई एउटै MCP-संगत एन्डपोइन्टमा जडान गर्ने। |

प्रयोग गर्ने माध्यम **खुला छ**: कुनै पनि MCP-संगत रनटाइम वा क्लाइन्टले toolbox प्रयोग गर्न सक्छ —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio वा
कस्टम कोड।

### Toolbox मा समावेश हुन सक्ने उपकरणका प्रकार

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references, साथै
**Guardrail (RAI) नीति** toolbox तहमा लागू गरिन्छ।

> **सुझाव:** एउटा थप्नुहोस् `description` मा **प्रत्येक** उपकरण, ताकि मोडेलले सही उपकरण छान्न सकोस्। एउटा toolbox ले
> बढीमा अनुमति दिन्छ **प्रति प्रकार एउटा नाम नदिइएको उपकरण** — एउटै प्रकारको प्रत्येक अतिरिक्त इन्स्ट्यान्सलाई दिनुहोस्
> अद्वितीय `name`, नत्र तपाईंले पाउनुहुनेछ `invalid_payload` त्रुटि।

---

## ३. Toolbox बनाउनुहोस्

Toolbox हरू Foundry SDK हरूमार्फत व्यवस्थापन गरिन्छन् (Python/.NET/JavaScript), REST API, `azd`, र
**Microsoft Foundry Toolkit for VS Code**. यहाँ Python को (`azure-ai-projects`) ढाँचा छ:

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

तपाईंले के गर्नु **हुन्न** भन्ने याद गर्नुहोस्: एजेन्टमा कुनै गोप्य जानकारी हुँदैन। क्रेडेन्सियलहरू Foundry को
**कनेक्सन** (`project_connection_id`) मा राखिन्छन् र कल गर्दा प्लेटफर्मले इन्जेक्ट गर्छ।

> **पूर्वावलोकनसम्बन्धी टिप्पणी.** Toolbox **व्यवस्थापन** (सिर्जना गर्ने/संस्करण अद्यावधिक गर्ने) पूर्वावलोकन क्षमतामा पर्छ।
> माथि देखाइएका `project.toolboxes.*` अपरेसनहरू पूर्वावलोकन SDK बिल्डहरू, REST API, `azd`,
> र **Foundry Toolkit for VS Code** मा उपलब्ध छन् — ती **छैनन्** पिन गरिएको `azure-ai-projects` मा, जुन
> यस कोर्समा अन्यत्र प्रयोग गरिएको छ। माथिको स्निपेटलाई Build चरणको नमुना मान्नुहोस्;
> क्लिक गरेर गर्ने तरिकाका लागि toolbox सिर्जना गर्नुहोस् **Foundry portal** वा **Foundry Toolkit मा**. तलको
> **Consume** चरण हाल कोर्सको पिन गरिएको SDK सँग काम गर्छ।

---

## ४. आफ्नो एजेन्टबाट toolbox प्रयोग गर्नुहोस्

एउटा toolbox ले उपलब्ध गराउँछ **MCP एन्डपोइन्ट**. यसका दुई ढाँचा छन्:

| भूमिका | एन्डपोइन्ट | कहिले प्रयोग गर्ने |
|------|----------|-------------|
| **Toolbox प्रयोगकर्ता** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | एजेन्टहरू जडान गर्नुहोस्। सधैं उपलब्ध गराउँछ **पूर्वनिर्धारित संस्करण**. |
| **Toolbox विकासकर्ता** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | प्रवर्द्धन गर्नुअघि कुनै विशेष संस्करण परीक्षण गर्नुहोस्। |

> **एजेन्टहरूलाई जडान गर्नुहोस् *प्रयोगकर्ता* एन्डपोइन्टमा.** यसले सधैं पूर्वनिर्धारित संस्करण उपलब्ध गराउने भएकाले तपाईं
> नयाँ संस्करणहरू प्रवर्द्धन गर्न सक्नुहुन्छ **एजेन्टको कोड परिवर्तन वा पुनः डिप्लोय नगरी**.

### Microsoft Agent Framework मा होस्ट गरिएको एजेन्टसँग एकीकरण

पाठ ४ को एजेन्टले एउटा हार्डकोड गरिएको MCP उपकरण थपेको सम्झनुहोस्, `client.get_mcp_tool(...)`प्रयोग गरेर।
Toolbox मा त्यसको सट्टा तपाईंले **एउटा** `MCPStreamableHTTPTool` toolbox एन्डपोइन्टमा देखाउनुहुन्छ — र एजेन्टले
पाउँछ **हरेक** toolbox मा भएको उपकरण, केन्द्रीय रूपमा शासित:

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

सम्बन्धित `.env` (टिप्पणी: प्रयोग गर्नुहोस् **हाल प्रचलित** मोडेल, जस्तै `gpt-5.1`, **नकि** सेवानिवृत्त
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **पहिले प्रमाणित गर्नुहोस्.** पूरा एजेन्ट जोड्नुअघि MCP क्लाइन्ट SDK जडान गर्नुहोस् (`pip install mcp`) मा
> त्यो **संस्करण-विशिष्ट** एन्डपोइन्ट र उपकरणहरू अपेक्षाअनुसार लोड भएको पुष्टि गर्न तिनको सूची हेर्नुहोस्।

### प्रयोगको नमुना चलाउनुहोस्

यस पाठमा चलाउन मिल्ने प्रयोग-पक्षको नमुना छ, [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)। यसले प्रयोग गर्छ
उही `FoundryChatClient.get_mcp_tool(...)` ढाँचा जुन तपाईंले पाठ २ मा सिक्नुभयो, तर एउटा
MCP उपकरणलाई तपाईंको **toolbox** एन्डपोइन्टमा देखाउँछ — ताकि एजेन्टले toolbox का सबै शासित उपकरण पाओस्:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

प्रिन्ट गरिएको `http://localhost:8096` URL खोल्नुहोस् र आफ्नो
toolbox को कुनै उपकरण प्रयोग हुने प्रश्न सोध्नुहोस्। Toolbox मा उपकरण थप्नुहोस् वा अपग्रेड गर्नुहोस् र फेरि सोध्नुहोस् — **यो परिवर्तन नगरी
कोड** — केन्द्रीय शासन र संस्करण व्यवस्थापन कसरी काम गर्छ हेर्न।

---

## ५. संस्करण व्यवस्थापन: उपकरणका परिवर्तन सुरक्षित रूपमा जारी गर्नुहोस्

Toolbox संस्करण व्यवस्थापनले परिवर्तन कहिले लागू हुन्छ भन्ने स्पष्ट नियन्त्रण दिन्छ:

1. **सिर्जना गर्नुहोस्** अद्यावधिक उपकरण समूहसहित नयाँ toolbox संस्करण।
2. **परीक्षण गर्नुहोस्** त्यसलाई संस्करण-विशिष्ट (विकासकर्ता) एन्डपोइन्टमा।
3. **प्रवर्द्धन गर्नुहोस्** त्यसलाई `default_version` मा तपाईं तयार भएपछि।

त्यस **प्रयोगकर्ता** एन्डपोइन्टमा देखाइएका सबै एजेन्टले प्रवर्द्धित संस्करण स्वतः लिन्छन् — **कुनै
कोड परिवर्तन वा पुनः डिप्लोय आवश्यक छैन**. (तपाईंले सिर्जना गर्ने पहिलो संस्करण स्वतः पूर्वनिर्धारितमा प्रवर्द्धन हुन्छ।)

यो blue/green डिप्लोयको उपकरण-शासनसम्बन्धी समकक्ष हो: तपाईं परिवर्तन छुट्टै प्रमाणित गर्नुहुन्छ,
त्यसपछि सबै प्रयोगकर्ताका लागि एकैचोटि पूर्वनिर्धारित संस्करण बदल्नुहुन्छ।

---

## ६. शासन: Toolbox ले नियन्त्रण कसरी सुधार्छ

Toolbox **पूर्वनिर्धारित रूपमै शासित छ**. तपाईंले जान्नुपर्ने शासन नियन्त्रणहरू:

- **RBAC.** भूमिका दिनुहोस् **Foundry User** प्रोजेक्टमा प्रत्येक पहिचानलाई: **विकासकर्ता** जसले
  toolbox संस्करणहरू व्यवस्थापन गर्छ, **एजेन्टको व्यवस्थापन गरिएको पहिचान** (होस्ट गरिएका एजेन्टहरूले उपकरण कल गर्दा
  रनटाइममा), र OAuth फ्लोहरूका लागि, **अन्तिम प्रयोगकर्ता** जसको पहिचान प्रोक्सी गरिन्छ।
- **केन्द्रीकृत क्रेडेन्सियलहरू.** उपकरणका क्रेडेन्सियलहरू Foundry का **कनेक्सनहरूमा हुन्छन्**, एजेन्टको कोड
  वा `.env` फाइलहरूमा होइन। प्लेटफर्मले तिनलाई इन्जेक्ट गर्छ र रनटाइममा टोकन रिफ्रेस गर्छ।
- **गार्डरेलहरू (RAI नीति).** नाम दिइएको जिम्मेवार-AI नीति toolbox संस्करणमा जोड्नुहोस्
  `policies.rai_config.rai_policy_name`मार्फत। यो चल्छ **toolbox तहमा**, कुनै पनि
  मोडेल-तहको सामग्री फिल्टरबाट स्वतन्त्र रूपमा, उपकरणका इनपुट र आउटपुट जाँच्दै।
- **MCP अनुमोदन.** प्रति उपकरण `require_approval` ले MCP उपकरण कललाई अनुमोदन चाहिन्छ कि चाहिँदैन भन्ने नियन्त्रण गर्छ —
  तपाईंले देखेको उही अनुमोदन-कार्यप्रवाह अवधारणा [पाठ ५ §७ मा](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **निजी नेटवर्किङ.** Toolbox ले ट्राफिक आफ्नै नेटवर्कभित्र राख्ने इन्टरप्राइजहरूका लागि
  भर्चुअल-नेटवर्क कन्फिगरेसनहरू समर्थन गर्छ।
- **दृश्यता.** उपकरणहरू केन्द्रीय रूपमा सूचीबद्ध हुने भएकाले अन्ततः कुन
  उपकरण छन् र कसले प्रयोग गर्छ भन्ने सूची पाउनुहुन्छ।

---

## व्यावहारिक अभ्यासहरू

1. **पाठ ४ पुनर्संरचना गर्नुहोस्.** पाठ ४ को एजेन्टले Microsoft Learn MCP उपकरण हार्डकोड गर्छ। तपाईंले त्यो
   उपकरण कसरी सार्नुहुन्छ भन्ने रूपरेखा बनाउनुहोस् `agent-tools` toolbox मा र पुनः देखाउनुहुन्छ `main.py` लाई toolbox प्रयोगकर्ता
   एन्डपोइन्टमा। के परिवर्तन हुन्छ `main.py`मा? त्यहाँ अब के रहँदैन?
2. **संस्करण अद्यावधिक डिजाइन गर्नुहोस्.** पाँच एजेन्टले प्रयोग गरिरहेको सक्रिय toolbox मा तपाईंले Web Search उपकरण थप्नुपर्छ।
   सिर्जना → परीक्षण → प्रवर्द्धन क्रम वर्णन गर्नुहोस् र ती पाँचमध्ये कुनै पनि एजेन्टलाई
   किन पुनः डिप्लोय गर्नुपर्दैन भनेर व्याख्या गर्नुहोस्।
3. **प्रमाणीकरण पहिचानहरू छान्नुहोस्.** Toolbox मार्फत OAuth-आधारित MCP उपकरण कल गर्ने होस्ट गरिएको
   एजेन्टका लागि कुन पहिचानहरूलाई **Foundry User** भूमिका चाहिन्छ र किन भन्ने सूची बनाउनुहोस्।
4. **गार्डरेलको स्थान.** मोडेल-तहको सामग्री फिल्टर र
   toolbox गार्डरेलबीचको भिन्नता व्याख्या गर्नुहोस् र विशेष गरी toolbox गार्डरेल चाहिने एउटा परिदृश्य दिनुहोस्।

---

## स्रोतहरू

- [Foundry मा toolbox सिर्जना, परीक्षण र डिप्लोय गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [उपकरण सूची — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry प्रदायक (उपकरणहरू)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [गार्डरेलहरूको अवलोकन](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code मा Foundry सुरु गर्नुहोस् (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**अघिल्लो:** [पाठ ५ — उत्पादनमा होस्ट गरिएका एजेन्टहरू](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **अर्को:** [पाठ ७ — बहु-एजेन्ट र A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->