# पाठ ४: Microsoft Foundry Hosted Agents + ChatKit मार्फत एजेन्ट डिप्लोय गर्ने

यस पाठले उपकरणहरू प्रयोग गर्ने एजेन्टलाई Microsoft Foundry मा होस्ट गरिएको एजेन्टका रूपमा डिप्लोय गर्ने र त्यससँग अन्तरक्रिया गर्न ChatKit-आधारित फ्रन्टएन्ड बनाउने तरिका देखाउँछ।

## आर्किटेक्चर

होस्ट गरिएको एजेन्ट **एकल `DevOnboardingAgent`** (मा चलिरहेको `gpt-5.1`) ले दुई होस्ट गरिएका उपकरण प्रयोग गरेर विकासकर्ता-अनबोर्डिङसम्बन्धी प्रश्नहरूको उत्तर दिन्छ: **File Search** कर्मचारी निर्देशिका भेक्टर स्टोरमा चल्ने उपकरण, र **Microsoft Learn MCP** उपकरण। ChatKit React फ्रन्टएन्डले FastAPI ब्याकएन्डसँग सञ्चार गर्छ, जसले Foundry मार्फत एजेन्टलाई कल गर्छ **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## पूर्वापेक्षाहरू

1. **Microsoft Foundry प्रोजेक्ट** होस्ट गरिएका एजेन्ट र तपाईंले प्रयोग गर्ने उपकरणहरू समर्थन गर्ने क्षेत्रमा
   (यस पाठ्यक्रमको उदाहरण North Central US हो; जाँच गर्नुहोस् [हालको उपलब्धता](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** प्रमाणीकरण गरिएको (`az login`)
3. **Azure Developer CLI** (`azd`) सिफारिस गरिएको डिप्लोयमेन्टका लागि Microsoft Foundry एक्सटेन्सनसहित
4. **Python 3.13** होस्ट गरिएको रनटाइमका लागि (ChatKit ले Python 3.12 लाई पनि समर्थन गर्छ)र **Node.js 22.12+** Vite का लागि
5. एउटा `gpt-5.1` डिप्लोयमेन्ट र कर्मचारी निर्देशिका भेक्टर स्टोर **त्यही प्रोजेक्टमा**. आवश्यक परे [पाठ्यक्रमको भेक्टर-स्टोर सेटअप स्क्रिप्ट](../../../setup_vector_store.py) प्रयोग गर्नुहोस्।
6. यो **Foundry Project Manager** डिप्लोय गर्नको लागि भूमिका, र एजेन्टको पहिचानका लागि उपयुक्त मोडेल तथा उपकरण पहुँच। हेर्नुहोस् [होस्ट गरिएको एजेन्टका अनुमतिहरू](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## द्रुत सुरुआत

> **होस्ट गरिएको एजेन्ट किन??** प्रम्प्ट एजेन्टले Foundry लाई मोडेल, निर्देशनहरू
> र समर्थित उपकरणहरूको कन्फिगरेसन चलाउन दिन्छ; होस्ट गरिएको एजेन्टले तपाईंको आफ्नै कोड र फ्रेमवर्क चलाउँछ।
> यस पाठ्यक्रमले Microsoft Agent Framework को संयोजन, निर्भरता र भविष्यका
> ह्यान्डअफहरूमा आफ्नो नियन्त्रण कायम राख्छ, जबकि Foundry ले होस्टिङ व्यवस्थापन गर्छ।
> तलको डिप्लोयमेन्ट एउटा उपकरण प्रयोग गर्ने अनबोर्डिङ एजेन्टबाट सुरु हुन्छ, पाठ २–३ को
> पूर्ण बहु-एजेन्ट कार्यप्रवाहबाट होइन।
> फेरि हेर्नुहोस् [पाठ १ मा एजेन्टको प्रकार छनोट गर्ने](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> आफ्नो परिस्थितिका लागि रनटाइम छनोट गर्नुअघि।

### १. वातावरणीय चरहरू सेट अप गर्नुहोस्

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### २. होस्ट गरिएको एजेन्ट डिप्लोय गर्नुहोस्

**विकल्प A: स्रोत कोड डिप्लोय गर्नुहोस् `azd` (सिफारिस गरिएको; Docker वा रजिस्ट्री आवश्यक छैन).** सुरु गर्नुहोस्
`lesson-4-agentdeployment`। घोषणापत्रले विद्यमान प्रोजेक्ट र मोडेल प्रयोग गर्छ; यो नमुना चलाउनकै लागि
नयाँ प्रोजेक्ट उपलब्ध नगराउनुहोस्। `azd` 1.40.2 र `azure.ai.agents` 1.3.1
एक्सटेन्सन प्रयोग गर्दा, गैर-अन्तरक्रियात्मक Python स्क्याफोल्डले पूर्वनिर्धारित रूपमा कोड डिप्लोयमेन्ट रोज्छ। यहाँ टेम्प्लेटले
पहिल्यै यही विकल्प रोजेको छ: `codeConfiguration` ले Python 3.13 निर्दिष्ट गर्छ र `main.py`. `azd deploy` अपलोड गर्छ
रिमोट बिल्डका लागि स्रोत कोड; यसले **गर्दैन** छेउमा रहेको Dockerfile बिल्ड। सेवाको
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ले भर्चुअल वातावरण, `.env` फाइलहरू र
अन्य स्थानीय सामग्रीलाई अपलोडबाट हटाउँछ। डिप्लोयमेन्ट र आह्वानमा शुल्क लाग्न सक्छ।

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

का लागि नयाँ लक्ष्य डाइरेक्टरी प्रयोग गर्नुहोस् `init`; त्यसपछि `azd` आदेशहरू चलाउनुहोस् र एजेन्टमा हुने परिवर्तनहरू त्यही
प्रारम्भ गरिएको प्रतिलिपिमा गर्नुहोस्। प्रोजेक्टको **स्रोत ID** प्रयोग गर्नुहोस् `--project-id`यसको HTTPS API अन्तिमबिन्दु होइन।
डिप्लोयमेन्टले `azd` वातावरण पढ्छ, **होइन** तपाईंको पाठ। `.env`Foundry ले उपलब्ध गराउँछ `FOUNDRY_PROJECT_ENDPOINT`;
घोषणापत्रले मोडेल र भेक्टर-स्टोरका मानहरू उपलब्ध गराउँछ। तपाईंको संस्करणले
**सक्रिय**, भनी देखाएपछि `HOSTED_AGENT_NAME` पाठमा `.env` लाई **डिप्लोय गरिएको एजेन्टको नाम**
बाट `show`सेट गर्नुहोस्। अरू कसैको एजेन्टको नाम पुनः प्रयोग गर्दा त्यसको नयाँ संस्करण बन्नेछ।
अन्तिमबिन्दु, सेसन फाइल र लगहरू जाँच्न हेर्नुहोस् [डिप्लोय गरिएको होस्ट गरिएको
एजेन्ट सञ्चालन गर्ने](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
हेर्नुहोस् [Agent Framework मार्फत होस्टिङ](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**विकल्प B: आफ्नै Linux कन्टेनर दर्ता गर्नुहोस्.** विद्यमान रजिस्ट्री प्रयोग गर्नुहोस्। तपाईंलाई पुश पहुँच चाहिन्छ
र Foundry प्रोजेक्टको व्यवस्थापन गरिएको पहिचानलाई **AcrPull** (वा **Container Registry Repository
Reader** ABAC-सक्षम रजिस्ट्रीमा)भूमिका चाहिन्छ। हेर्नुहोस् [कन्टेनरका आवश्यकताहरू र अनुमतिहरू](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
पाठमा `IMAGE_URI` लाई `.env` रजिस्ट्री लगइन सर्भर, रिपोजिटरी र अद्वितीय ट्यागमा सेट गर्नुहोस्।
बाट `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ले दर्ता गरिएको प्रत्येक संस्करण स्वतः उपलब्ध गराउँछ। वैकल्पिक [रजिस्ट्री Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ले ACR र स्रोत समूह मात्र बनाउँछ; यसले Foundry कन्फिगर वा रजिस्ट्री भूमिका प्रदान गर्दैन।

### ३. ChatKit ब्याकएन्ड सुरु गर्नुहोस्

एउटा **रिपोजिटरीको मूल डाइरेक्टरीमा नयाँ टर्मिनल**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

सर्भरले लोड गर्छ `../.env`। स्थानीय तयारी जाँच्न `http://127.0.0.1:8001/health` मा जानुहोस्
Foundry कल नगरी। सन्देश पठाउँदा यसले तपाईंको विकासकर्ता पहिचान र नाम दिइएको एजेन्टको पूर्वनिर्धारित संस्करण प्रयोग गर्छ।
ChatKit ले आफ्नै स्थानीय SQLite संवाद प्रतिलिपि राख्छ र प्रत्येक चरणसँगै हालैका सन्देशहरू पठाउँछ।
प्रत्येक चरणसँगै।

### ४. ChatKit फ्रन्टएन्ड सुरु गर्नुहोस्

अर्को **रिपोजिटरीको मूल डाइरेक्टरीमा नयाँ टर्मिनल**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

खोल्नुहोस् `http://localhost:3000`। Vite ले प्रोक्सी गर्छ `/chatkit` मा `127.0.0.1:8001`; यदि तपाईंले
ब्याकएन्ड पोर्ट परिवर्तन गर्नुभयो भने, Vite सुरु गर्दा सेट गर्नुहोस्। दुवै सर्भरहरू `BACKEND_URL` सेट गर्नुहोस्। दुवै सर्भरहरू **स्थानीय एकल-प्रयोगकर्ता डेमो हुन्**.
प्रोक्सी वा ब्याकएन्डलाई अन्य प्रयोगकर्तासमक्ष खुला नगर्नुहोस्। उत्पादन वातावरणमा प्रमाणीकरण, प्रयोगकर्ताअनुसारको
स्टोर सन्दर्भ, समान-मूलको `/chatkit` रुट र दर्ता गरिएको सार्वजनिक `VITE_CHATKIT_API_DOMAIN_KEY`
फ्रन्टएन्ड बिल्डको समयमा आवश्यक पर्छ। ब्राउजरलाई OpenAI ChatKit CDN पहुँच पनि चाहिन्छ।

### ५. एप्लिकेसन परीक्षण गर्नुहोस्

खोल्नुहोस् `http://localhost:3000` आफ्नो ब्राउजरमा र यी प्रश्नहरू प्रयास गर्नुहोस्:

**कर्मचारी खोज:**
- “म यहाँ नयाँ हुँ! के कसैले Microsoft मा काम गरेको छ?”
- “Azure Functions को अनुभव कससँग छ?”

**सिकाइका स्रोतहरू:**
- “Kubernetes का लागि सिकाइ मार्ग बनाउनुहोस्”
- “क्लाउड आर्किटेक्चरका लागि कुन प्रमाणपत्रहरू लिनु उपयुक्त हुन्छ?”

**कोडिङ सहायता:**
- “CosmosDB मा जडान गर्न Python कोड लेख्न मद्दत गर्नुहोस्”
- “Azure Function कसरी बनाउने देखाउनुहोस्”

**दुई उपकरणसम्बन्धी प्रश्नहरू:**
- “म क्लाउड इन्जिनियरका रूपमा काम सुरु गर्दैछु। मैले कससँग सम्पर्क गर्नुपर्छ र के सिक्नुपर्छ?”

## प्रोजेक्टको संरचना

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## एजेन्ट र यसका उपकरणहरू

होस्ट गरिएको एजेन्ट **एकल एजेन्ट हो** (`DevOnboardingAgent`मा परिभाषित `hosted-agent/main.py`) जसले अनबोर्डिङका तीन क्षेत्र सम्हाल्छ। छुट्टाछुट्टै उप-एजेन्ट संयोजन गर्नुको सट्टा, यसले प्रत्येक क्षमता उपकरणका रूपमा उपलब्ध गराउँछ (वा सिधै मोडेलमा निर्भर गर्छ):

| क्षमता | यसलाई कसरी सम्हालिन्छ | उपकरण |
|-----------|------------------|------|
| **कर्मचारी खोज र सम्पर्कहरू** | कर्मचारी निर्देशिका भेक्टर स्टोरमा Foundry-होस्ट गरिएको File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **सिकाइ र तालिम** | Microsoft Learn MCP सर्भर (होस्ट गरिएको MCP उपकरण) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **कोडिङ सहायता** | यसलाई `gpt-5.1` मोडेलले सिधै सम्हाल्छ — बाह्य उपकरण छैन | — |

एजेन्ट यससँग सिर्जना गरिएको हो `Agent(client=client, ...)` र 8088 पोर्टमा यससँग सेवा दिइन्छ
`ResponsesHostServer(agent).run()`। होस्ट एडाप्टरले Responses इतिहास सम्हाल्छ; भित्री मोडेल
क्लाइन्टले दोहोरो संवाद प्रतिलिपि पनि राख्दैन।

> **डिजाइन टिप्पणी.** यस पाठको पहिलेका मस्यौदाहरूमा `HandoffBuilder` बहु-एजेन्ट कार्यप्रवाह (ट्रायेज → विशेषज्ञहरू)प्रयोग गरिएको थियो। प्रकाशित एजेन्ट एउटा उपकरण प्रयोग गर्ने एकल एजेन्ट हो, जुन अनबोर्डिङ शैलीका प्रश्नोत्तरका लागि डिप्लोय गर्न र बुझ्न सजिलो छ। बहु-एजेन्ट संयोजन र ह्यान्डअफको उदाहरणका लागि पाठ २ र पाठ ३ हेर्नुहोस्।

## होस्ट गरिएको एजेन्टको आधारभूत परीक्षण (CI गेट)

होस्ट गरिएको एजेन्टलाई “सफलतापूर्वक” डिप्लोय गर्नुले कन्ट्रोल प्लेनले मात्र
परिभाषा स्वीकार गरेको प्रमाणित गर्छ — यसले **गर्दैन** एजेन्टले साँच्चै उत्तर दिन्छ भन्ने प्रमाणित। निर्भरता छुटेको,
मोडेलको गलत राउटिङ वा म्याद सकिएको कनेक्सनले हरियो देखिने तर मौन एजेन्ट बनाउन सक्छ।

यस पाठमा हल्का **स्मोक परीक्षण** समावेश छ, जसले छिटो र कम खर्चिलो डिप्लोयमेन्ट-पछिको
गेटको काम गर्छ। यसले [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action प्रयोग गरी एजेन्टलाई प्रम्प्टसहित POST गर्छ, यसको Foundry **Responses** अन्तिमबिन्दुमा
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
र फर्किएको पाठमा अपेक्षित कुरा छ कि छैन जाँच्छ। यसले बिग्रिएका डिप्लोयमेन्ट, प्रमाणीकरणमा आएको समस्या,
सिस्टम-प्रम्प्टमा भएको विचलन र थ्रेडिङ बिग्रिएको कुरा केही सेकेन्डमै पत्ता लगाउँछ।

> स्मोक परीक्षणहरू **होइनन्** मा भएका पूर्ण मूल्याङ्कनको विकल्प
> [पाठ ३](../lesson-3-agent-evals/README.md) — यी पूरक हुन्। स्मोक परीक्षणले
> उत्तर दिन्छन् *"के एजेन्ट पहुँचयोग्य छ, प्रतिक्रिया दिइरहेको छ र आधारभूत प्रम्प्ट अपेक्षाहरू पालना गरिरहेको छ?"*;
> मूल्याङ्कनले उत्तर दिन्छ *"प्रतिक्रिया कति राम्रो छ?"*. हरेक डिप्लोयमेन्टमा यो कम खर्चिलो गेट चलाउनुहोस्।

### के परीक्षण गरिन्छ

क्याटलग यहाँ छ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
र एजेन्टका तीन क्षेत्रका साथै प्रम्प्ट पालना र बहु-टर्न थ्रेडिङ परीक्षण गर्छ:

| परीक्षण | यसले के प्रमाणित गर्छ |
|------|------------------|
| `reachability` | एजेन्टले खाली नभएको र विषयसँग सम्बन्धित पाठ फर्काउँछ |
| `employee-search` | File-search क्षेत्रमा स्वस्थ `200` (प्रतिक्रिया दिन्छ; यो डेटा-निर्भर हुन्छ) |
| `learning-path` | सिकाइ क्षेत्रले विषय दोहोर्‍याउँछ र मार्ग-शैलीको उत्तर तयार गर्छ |
| `coding-assistance` | कोडिङ क्षेत्रले कोड-जस्तो Python उत्तर फर्काउँछ |
| `prompt-adherence-offtopic` | उत्तरमा विशिष्ट केक-रेसिपीका शब्दहरू हुँदैनन्; यो गुणस्तर मूल्याङ्कन नभई एउटा प्रोक्सी हो |
| `threading-turn-1/2` | संवादको अवस्था चरणहरूबीच कायम रहन्छ `previous_response_id` |

### CI मा चलाउनुहोस्

यो [Foundry पाठ्यक्रम प्रमाणीकरण कार्यप्रवाह](../../../.github/workflows/smoke-test-hosted-agent.yml)
ले Azure खाता बिना Python व्यवहार, फ्रन्टएन्ड बिल्ड, डिप्लोयमेन्ट प्याकेजिङ र कागजात जाँच्छ।
हेर्नुहोस् [नमुनाहरू प्रमाणीकरण गर्नुहोस्](../README.md#validate-the-samples) स्थानीय आदेशहरूका लागि।
Azure-सँग जडित स्मोक परीक्षण छुट्टै छ: Actions मा चयन गर्नुहोस् **Foundry course validation → Run
कार्यप्रवाह** मा `main`चयन गर्नुहोस् `hosted` र यसलाई विद्यमान एजेन्टमा लक्षित गर्नुहोस्। यसले शुल्क लाग्ने प्रम्प्टहरू पठाउँछ;
यसले स्रोतहरू डिप्लोय गर्दैन।

यी रिपोजिटरी **चरहरू** र **सिक्रेटहरू** स्मोक कार्यका लागि कन्फिगर गर्नुहोस्:

| प्रकार | नाम | मान |
|------|------|-------|
| चर | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| चर | `HOSTED_AGENT_NAME` | डिप्लोय गरिएको एजेन्टको नाम (जस्तै, `dev-onboarding` — यो तपाईंको डिप्लोयमेन्टसँग मेल खानुपर्छ) |
| सिक्रेट | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC फेडरेटेड पहिचानका लागि `azure/login` |

रनरको पहिचानलाई **Foundry User** भूमिका **Foundry प्रोजेक्टको दायरामा** यो
नमुनाका Responses र संवाद सञ्चालनका लागि आवश्यक छ। यस भूमिकाको पुरानो नाम **Azure AI User**;
थियो; यसको भूमिका ID उही छ। नाम परिवर्तन लागू भइरहँदा भूमिका ID प्रयोग गर्नुहोस्:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### स्थानीय रूपमा चलाउनुहोस्

पुश गर्नुअघि यही क्याटलग चलाउन सक्नुहुन्छ। डेटा-प्लेन टोकन प्राप्त गर्नुहोस्, जसको दायरा
`https://ai.azure.com/` हो, र रनरलाई आफ्नो डिप्लोयमेन्टमा लक्षित गर्नुहोस्:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

एक्जिट कोडहरू: `0` सबै पास भए `1` कुनै दाबी परीक्षण असफल भयो `2` रनर त्रुटि (गलत क्याटलग / टोकन).

## के प्रमाणीकरण गरियो

२०२६ डिसेम्बर १० मा अस्थायी Microsoft Foundry प्रोजेक्टमा `gpt-5.1` डिप्लोयमेन्टसहित जाँच गरिएको।

| चरण | नतिजा |
|------|--------|
| `setup_vector_store.py` इन्डेक्सिङ पूरा हुन पर्खन्छ, त्यसपछि एजेन्टले कर्मचारी निर्देशिकासम्बन्धी प्रश्नहरूको उत्तर दिन्छ | प्रत्यक्ष चलाइएको |
| स्थानीय रूपमा होस्ट गरिएको एजेन्ट: निर्देशिकामा आधारित उत्तर र कोडिङ उत्तर | प्रत्यक्ष चलाइएको |
| विकल्प A स्रोत डिप्लोयमेन्ट, `show`, `doctor`एउटै सेसनमा दुई आह्वान; दोस्रोले पहिलो चरण सम्झन्छ | को पहिलेको बिल्डसँग प्रत्यक्ष चलाइएको `azure.ai.agents` एक्सटेन्सन (beta.22) र फेरि `azd` 1.40.2 सँग `azure.ai.agents` 1.3.1 |
| यसमा स्मोक परीक्षणहरू `hosted-agent/tests/smoke-tests.json` डिप्लोय गरिएको एजेन्टमा | पहिलो रनमा ७ मध्ये ६ पास भए, किनकि एजेन्टले विषयबाहिरको अनुरोधको उत्तर दियो। यसमा दायरासम्बन्धी निर्देशनहरू `main.py` कडा बनाइए र त्यसपछि पुनः चलाउँदा दुवै टुलचेनमा ७ मध्ये ७ पास भए |
| डिप्लोय गरिएको एजेन्टसँग ChatKit ब्याकएन्ड: स्ट्रिम गरिएको उत्तर, पुनः सुरु गरेपछि संवाद पुनः चलाइएको | पहिलेको एक्सटेन्सन बिल्डसँग मात्र प्रत्यक्ष चलाइएको। फ्रन्टएन्ड बिल्ड गरियो, तर ब्राउजरमार्फत चलाइएन |
| `azd ai agent delete --force` | प्रत्यक्ष चलाइएको; एजेन्ट र यसका संस्करणहरू हटाइए |
| अफलाइन परीक्षणहरू (`hosted-agent` 2, `chatkit-server` 4), कन्टेनर निर्माण र `/readiness` प्रोब | परीक्षणहरू र कन्टेनर निर्माण स्थानीय रूपमा सफल हुन्छन्; `/readiness` यसले HTTP 200 फर्काउँछ र Docker स्वास्थ्य जाँच सफल हुन्छ। यी पुल अनुरोधका CI जाँचका रूपमा कन्फिगर गरिएका छन्; पुनर्लेखन गरिएको कार्यप्रवाह अझै GitHub मा चलेको छैन |

**चलाइएको छैन:** विकल्प B (`deploy.py` आफ्नै रजिस्ट्रीमा पुश गरेर छवि दर्ता गर्ने), र
म्यानुअल GitHub Actions स्मोक जब र GitHub मा होस्ट गरिएको CI कन्टेनर निर्माण।

## समस्या निवारण

### एजेन्टले प्रतिक्रिया दिइरहेको छैन
- होस्ट गरिएको एजेन्ट Microsoft Foundry मा तैनाथ र चलिरहेको छ कि छैन जाँच गर्नुहोस्
- जाँच गर्नुहोस् कि `HOSTED_AGENT_NAME` तपाईंको तैनाथीसँग मेल खान्छ र रिलिज संस्करण **सक्रिय छ**

### भेक्टर स्टोरमा त्रुटिहरू
- निश्चित गर्नुहोस् कि `VECTOR_STORE_ID` सही रूपमा सेट गरिएको छ
- भेक्टर स्टोरमा कर्मचारीको डेटा छ कि छैन जाँच गर्नुहोस्

### प्रमाणीकरणमा त्रुटिहरू
- चलाउनुहोस् `az login` प्रमाणपत्रहरू ताजा गर्न
- तपाईंसँग Microsoft Foundry परियोजनामा पहुँच छ भनी सुनिश्चित गर्नुहोस्

## स्रोतहरू

- [Microsoft Foundry मा होस्ट गरिएका एजेन्टहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit का स्व-होस्ट गरिएका उदाहरणहरू](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions मार्फत Microsoft Foundry एजेन्टहरूको स्मोक परीक्षण गर्नुहोस् (ब्लग)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service को अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service मा प्रॉम्प्ट एजेन्टहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजेन्टहरूसँग Microsoft Copilot harness प्रयोग गर्नुहोस् (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness को घोषणा र होस्ट गरिएका एजेन्टहरूको लचिलोपन](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मा Microsoft Copilot harness द्वारा सञ्चालित एजेन्टहरू](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot का लागि घोषणात्मक र अनुकूलन इन्जिन एजेन्टहरूको तुलना गर्नुहोस्](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service सँग Microsoft Agent Framework को एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry मा भूमिका-आधारित पहुँच नियन्त्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## अर्का चरणहरू

एउटा **समर्पित परीक्षण एजेन्टका लागि**, चलाउनुहोस् `azd ai agent show --output json` सुरुमा तयार पारिएको प्रतिलिपिमा
र चलाउनुअघि नाम पुष्टि गर्नुहोस् `azd ai agent delete --force`. यसले मेटाउँछ **सबै संस्करणहरू**
र एजेन्टका सत्रहरू अन्त्य गर्छ। कुनै पनि परीक्षण कुराकानीहरू र कर्मचारी-निर्देशिका
भेक्टर स्टोर **र छुट्टै अपलोड गरिएको यसको स्रोत फाइल** तपाईंले यो अभ्यासका लागि सिर्जना गर्नुभएको भए मात्र हटाउनुहोस्।
तपाईंले सिर्जना गर्नुभएका कुनै पनि छविहरू हटाउनुहोस्। समर्पित प्रयोगशाला
स्रोत समूहमा साझा परियोजना, मोडेल वा डेटा छैनन् भनी पुष्टि गरेपछि मात्र मेटाउनुहोस्।
स्थानीय सर्भरहरू रोक्नुहोस् र मेटाउनुहोस् `chatkit-server/chatkit_onboarding.db` यदि तपाईंलाई यसको ट्रान्सक्रिप्ट आवश्यक छैन भने।

तपाईंको एजेन्ट Microsoft-व्यवस्थापित पूर्वाधारमा चल्छ। यसलाई उद्यम-स्तरको उत्पादनमा लैजान —
यसको डेटा कहाँ रहन्छ भन्ने नियन्त्रण गर्न (डेटा सार्वभौमिकता, निजी नेटवर्किङ, आफ्नै Azure ल्याउनुहोस्
Cosmos DB / Storage / AI Search) र यसका उपकरणहरूको व्यवस्थापन गर्न — अगाडि बढ्नुहोस्
**[पाठ ५: उत्पादनका लागि होस्ट गरिएका एजेन्टहरू](../lesson-5-hosted-agents-production/README.md)**, जसले
बीचको महत्त्वपूर्ण भिन्नता स्पष्ट गर्छ **Hosted Agents** र **Capability Hosts**.

एजेन्ट तैनाथ भएपछि, तपाईं यसलाई [रुटिनमार्फत निश्चित तालिकामा चलाउन](../lesson-10-routines/README.md)
(पूर्वावलोकनमा) र [उत्पादनमा अनुगमन गर्न पनि सक्नुहुन्छ](../lesson-12-production-monitoring/README.md).
स्मोक परीक्षण र मूल्याङ्कनमार्फत परिवर्तनहरूलाई रोकथाम गरी परीक्षण गरिएको संस्करण प्रवर्द्धन गर्नेबारे जान्न, हेर्नुहोस्
[पाठ १३: CI/एजेन्टहरूका लागि CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->