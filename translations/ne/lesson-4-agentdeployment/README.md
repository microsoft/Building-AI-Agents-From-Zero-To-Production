# पाठ ४: Microsoft Foundry Hosted Agents + ChatKit मार्फत एजेन्ट डिप्लोय गर्ने

यस पाठमा टुलहरू प्रयोग गर्ने एजेन्टलाई Microsoft Foundry मा hosted agent का रूपमा डिप्लोय गर्ने र त्यससँग अन्तरक्रिया गर्न ChatKit-आधारित फ्रन्टएन्ड बनाउने तरिका देखाइन्छ।

## आर्किटेक्चर

Hosted agent एउटा **एकल `DevOnboardingAgent`** (मा चल्ने `gpt-5.1`) हो, जसले दुईवटा hosted tool प्रयोग गरी विकासकर्ता-अनबोर्डिङसम्बन्धी प्रश्नहरूको उत्तर दिन्छ: एउटा **File Search** कर्मचारी-निर्देशिका vector store मा चल्ने tool, र **Microsoft Learn MCP** tool। ChatKit React फ्रन्टएन्डले FastAPI ब्याकएन्डसँग कुरा गर्छ, जसले Foundry **Responses API**.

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

1. **Microsoft Foundry project** तपाईंले प्रयोग गर्ने tools र hosted agents समर्थन गर्ने क्षेत्रभित्रको
   (पाठको उदाहरणमा North Central US प्रयोग गरिएको छ; जाँच गर्नुहोस् [हालको उपलब्धता](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** प्रमाणीकरण गरिएको (`az login`)
3. **Azure Developer CLI** (`azd`) सिफारिस गरिएको डिप्लोयका लागि Microsoft Foundry extension सहित
4. **Python 3.13** hosted runtime का लागि (ChatKit ले Python 3.12 लाई पनि समर्थन गर्छ), र **Node.js 22.12+** Vite का लागि
5. एउटा `gpt-5.1` डिप्लोयमेन्ट र कर्मचारी-निर्देशिका vector store **उही project मा**. यदि आवश्यक भए [पाठको vector-store सेटअप स्क्रिप्ट](../../../setup_vector_store.py) प्रयोग गर्नुहोस्।
6. यो **Foundry Project Manager** डिप्लोय गर्न भूमिका, र एजेन्टको पहिचानका लागि उपयुक्त मोडेल तथा tool पहुँच हुनुपर्छ। हेर्नुहोस् [hosted agent का अनुमतिहरू](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## द्रुत सुरुवात

> **Hosted agent किन?** Prompt agent ले Foundry लाई मोडेल, निर्देशनहरू
> र समर्थित tools को कन्फिगरेसन चलाउन दिन्छ; hosted agent ले तपाईंको आफ्नै कोड र framework चलाउँछ।
> यस पाठले Microsoft Agent Framework orchestration, dependencies र भविष्यका
> handoff मा स्वामित्व कायम राख्छ, जबकि Foundry ले hosting व्यवस्थापन गर्छ।
> तलको डिप्लोयमेन्ट एउटा tool प्रयोग गर्ने अनबोर्डिङ एजेन्टबाट सुरु हुन्छ, Lessons 2–3 को पूर्ण बहु-एजेन्ट
> कार्यप्रवाहबाट होइन।
> फेरि हेर्नुहोस् [Lesson 1 मा एजेन्टको प्रकार छनोट गर्ने](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> आफ्नो परिदृश्यका लागि runtime छनोट गर्नुअघि।

### १. वातावरणका चरहरू सेटअप गर्नुहोस्

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### २. Hosted Agent डिप्लोय गर्नुहोस्

**विकल्प A: स्रोत कोड डिप्लोय गर्नुहोस् `azd` (सिफारिस गरिएको; Docker वा registry आवश्यक छैन).** सुरु गर्नुहोस्
`lesson-4-agentdeployment`। Manifest ले विद्यमान project र model प्रयोग गर्छ; यो नमुना चलाउनकै लागि नयाँ
project नबनाउनुहोस्। `azd` 1.40.2 र `azure.ai.agents` 1.3.1
extension प्रयोग गर्दा, non-interactive Python scaffold ले पूर्वनिर्धारित रूपमा code deployment गर्छ। यहाँ template ले
पहिल्यै यही विकल्प चयन गर्छ: `codeConfiguration` Python 3.13 निर्दिष्ट गर्छ र `main.py`. `azd deploy` अपलोड गर्छ
टाढाबाट build गर्न source; यसले छेउको Dockerfile **बनाउँदैन** । सेवाको
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) ले virtual environment, `.env` फाइलहरू र
अन्य स्थानीय सामग्रीलाई अपलोडबाट हटाउँछ। डिप्लोयमेन्ट र आह्वान गर्दा शुल्क लाग्न सक्छ।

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

यसका लागि नयाँ target directory `init`प्रयोग गर्नुहोस्; त्यसपछि `azd` का आदेशहरू चलाउनुहोस् र एजेन्टका परिवर्तनहरू त्यही
प्रारम्भ गरिएको प्रतिमा गर्नुहोस्। Project को **resource ID** प्रयोग गर्नुहोस् `--project-id`, यसको HTTPS API endpoint होइन।
डिप्लोयमेन्टले `azd` वातावरण पढ्छ, **पढ्दैन** तपाईंको पाठको `.env`। Foundry ले `FOUNDRY_PROJECT_ENDPOINT`;
इन्जेक्ट गर्छ; manifest ले model र vector-store का मानहरू दिन्छ। तपाईंको संस्करणले
**सक्रिय**, भएको देखाएपछि `HOSTED_AGENT_NAME` पाठमा `.env` लाई **डिप्लोय गरिएको agent को नाम**
बाट सेट गर्नुहोस् `show`। अरू कसैको agent नाम पुनः प्रयोग गर्दा उनीहरूको agent को नयाँ संस्करण बन्नेछ।
Endpoint, session files र logs हेर्न [डिप्लोय गरिएको hosted agent सञ्चालन गर्ने
हेर्नुहोस्](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
हेर्नुहोस् [Agent Framework सँग hosting](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**विकल्प B: आफ्नै Linux container दर्ता गर्नुहोस्.** विद्यमान registry प्रयोग गर्नुहोस्। तपाईंलाई push पहुँच चाहिन्छ
र Foundry project को managed identity लाई **AcrPull** (वा **Container Registry Repository
Reader** ABAC-सक्षम registry मा)। हेर्नुहोस् [container का आवश्यकताहरू र अनुमतिहरू](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
सेट गर्नुहोस् `IMAGE_URI` पाठमा `.env` लाई registry login server, repository र अद्वितीय tag मा सेट गर्नुहोस्।
यहाँबाट `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry ले प्रत्येक दर्ता गरिएको संस्करण स्वतः provision गर्छ। ऐच्छिक [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
ले ACR र resource group मात्र बनाउँछ; Foundry कन्फिगर गर्दैन वा registry भूमिकाहरू तोक्दैन।

### ३. ChatKit Backend सुरु गर्नुहोस्

एउटा **repository को root मा नयाँ terminal**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

सर्भरले लोड गर्छ `../.env`। स्थानीय तयारी जाँच्न `http://127.0.0.1:8001/health` मा जानुहोस्
— Foundry लाई कल नगरी। सन्देश पठाउँदा यसले तपाईंको विकासकर्ता पहिचान र नाम दिइएको agent को पूर्वनिर्धारित release प्रयोग गर्छ।
ChatKit ले आफ्नै स्थानीय SQLite transcript राख्छ र प्रत्येक turn सँग हालसालैका सन्देशहरू पठाउँछ।
प्रत्येक पालोमा।

### ४. ChatKit Frontend सुरु गर्नुहोस्

अर्को **repository को root मा नयाँ terminal**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

खोल्नुहोस् `http://localhost:3000`। Vite ले proxy गर्छ `/chatkit` मा `127.0.0.1:8001`; यदि तपाईंले
ब्याकएन्डको port परिवर्तन गर्नुभयो भने, Vite सुरु गर्दा सेट गर्नुहोस् `BACKEND_URL` । दुवै सर्भर **एकल-प्रयोगकर्ताका स्थानीय demo हुन्**.
ब्याकएन्डले `/chatkit` ठ्याक्कै browser origin बाट आएका अनुरोध मात्र स्वीकार गर्छ
`http://localhost:3000` सहितको `application/json` content type। Origin नभएका,
`null`वा फरक Origin भएका अनुरोध अस्वीकार गरिन्छन्, origin-विहीन command-line API कलसमेत।
यी browser अनुरोध जाँचहरू प्रमाणीकरण होइनन्।
Proxy वा backend अन्य प्रयोगकर्ताका लागि खुला नगर्नुहोस्। उत्पादन वातावरणमा प्रमाणीकरण, प्रयोगकर्ताअनुसारको
store context, same-origin `/chatkit` route, र फ्रन्टएन्ड build गर्दा दर्ता गरिएको सार्वजनिक `VITE_CHATKIT_API_DOMAIN_KEY`
आवश्यक हुन्छ। Browser लाई OpenAI ChatKit CDN पहुँच पनि चाहिन्छ।

### ५. अनुप्रयोग परीक्षण गर्नुहोस्

खोल्नुहोस् `http://localhost:3000` आफ्नो browser मा र यी प्रश्नहरू प्रयास गर्नुहोस्:

**कर्मचारी खोजी:**
- “म यहाँ नयाँ हुँ! Microsoft मा कसैले काम गरेको छ?”
- “Azure Functions को अनुभव कससँग छ?”

**सिकाइका स्रोतहरू:**
- “Kubernetes का लागि सिकाइ मार्ग बनाउनुहोस्”
- “Cloud architecture का लागि कुन प्रमाणपत्र लिनुपर्छ?”

**कोडिङमा सहायता:**
- “CosmosDB सँग जडान गर्न Python कोड लेख्न मद्दत गर्नुहोस्”
- “Azure Function कसरी बनाउने भनेर देखाउनुहोस्”

**दुईवटा tool समेट्ने प्रश्नहरू:**
- “म cloud engineer का रूपमा काम सुरु गर्दैछु। मैले कससँग सम्पर्क गर्नुपर्छ र के सिक्नुपर्छ?”

## Project संरचना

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

## Agent र यसका Tools

Hosted agent एउटा **एकल agent** (`DevOnboardingAgent`हो, जसलाई `hosted-agent/main.py`) मा परिभाषित गरिएको छ र यसले अनबोर्डिङका तीन क्षेत्र सम्हाल्छ। छुट्टाछुट्टै sub-agent orchestration गर्नुको सट्टा यसले प्रत्येक क्षमता tool का रूपमा उपलब्ध गराउँछ (वा मोडेलमै निर्भर रहन्छ):

| क्षमता | कसरी सम्हालिन्छ | Tool |
|-----------|------------------|------|
| **कर्मचारी खोजी र सम्पर्क** | कर्मचारी-निर्देशिका vector store मा Foundry-hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **सिकाइ र तालिम** | Microsoft Learn MCP server (hosted MCP tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **कोडिङ सहायता** | सम्हालिन्छ `gpt-5.1` मोडेलले नै — बाह्य tool छैन | — |

Agent बनाइन्छ `Agent(client=client, ...)` र port 8088 मा यसमार्फत सेवा दिइन्छ
`ResponsesHostServer(agent).run()`। Host adapter ले Responses history सम्हाल्छ; भित्री model
client ले छुट्टै प्रतिलिपि transcript पनि राख्दैन।

> **डिजाइन टिप्पणी.** यस पाठका पहिलेका मस्यौदाहरूमा `HandoffBuilder` बहु-एजेन्ट कार्यप्रवाह (Triage → विशेषज्ञहरू)प्रयोग गरिएको थियो। प्रकाशित agent एउटा tool प्रयोग गर्ने agent हो, जुन अनबोर्डिङ शैलीका प्रश्नोत्तरका लागि डिप्लोय गर्न र बुझ्न सजिलो छ। बहु-एजेन्ट orchestration र handoff को उदाहरणका लागि Lesson 2 र Lesson 3 हेर्नुहोस्।

## Hosted Agent को Smoke Test (CI Gate)

Hosted agent सफलतापूर्वक डिप्लोय भयो भन्नुको अर्थ control plane ले मात्र
परिभाषा स्वीकार गर्‍यो — यसले **भने** agent ले वास्तवमै उत्तर दिन्छ भन्ने प्रमाणित गर्दैन। निर्भरता छुटेको,
मोडेलको routing गलत भएको वा connection म्याद सकिएको कारणले agent सफल देखिए पनि मौन रहन सक्छ।

यस पाठमा हल्का **smoke test** समावेश छ, जसले डिप्लोयपछिको छिटो र सस्तो
जाँचद्वारको काम गर्छ। यसले [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action प्रयोग गरी agent को Foundry **Responses** endpoint मा prompt हरू POST
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
गर्छ र फर्किएको पाठ जाँच्छ। यसले बिग्रिएका डिप्लोयमेन्ट, प्रमाणीकरणका प्रतिगमन,
system prompt मा आएको विचलन र threading का समस्या केही सेकेन्डमै पत्ता लगाउँछ।

> Smoke test हरू **होइनन्** मा भएका पूर्ण evaluations को विकल्प
> [Lesson 3](../lesson-3-agent-evals/README.md) — ती पूरक हुन्। Smoke test ले
> जवाफ दिन्छन् *"के agent पहुँचयोग्य छ, उत्तर दिइरहेको छ र आधारभूत prompt अपेक्षाहरू पालना गर्छ?"*;
> evaluations ले जवाफ दिन्छन् *"उत्तर कति राम्रो छ?"*. हरेक deployment मा यो सस्तो जाँच चलाउनुहोस्।

### के परीक्षण गरिन्छ

Catalog यहाँ छ [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
र यसले agent का तीनवटै क्षेत्रका साथै prompt पालना र multi-turn threading परीक्षण गर्छ:

| परीक्षण | यसले के पुष्टि गर्छ |
|------|------------------|
| `reachability` | Agent ले खाली नभएको, विषयसँग सम्बन्धित पाठ दिन्छ |
| `employee-search` | File Search क्षेत्रले स्वस्थ `200` (उत्तर दिन्छ; यो डेटामा निर्भर हुन्छ) |
| `learning-path` | सिकाइ क्षेत्रले विषय दोहोर्‍याउँछ र मार्ग-जस्तो उत्तर दिन्छ |
| `coding-assistance` | कोडिङ क्षेत्रले code-जस्तो Python उत्तर दिन्छ |
| `prompt-adherence-offtopic` | उत्तरमा केक रेसिपीका निश्चित शब्दहरू आउँदैनन्; यो गुणस्तर मूल्याङ्कन होइन, एउटा proxy हो |
| `threading-turn-1/2` | संवादको अवस्था turn हरूमा कायम रहन्छ, यसको माध्यमबाट `previous_response_id` |

### CI मा चलाउनुहोस्

यो [Foundry पाठ प्रमाणीकरण workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
ले Azure
खाताबिना Python व्यवहार, फ्रन्टएन्ड build, deployment packaging र दस्तावेजीकरण जाँच्छ। हेर्नुहोस् [नमुनाहरू प्रमाणीकरण गर्ने](../README.md#validate-the-samples) स्थानीय आदेशहरूका लागि।
Azure-जडित smoke test छुट्टै छ: Actions मा **Foundry course validation → Run
workflow** मा `main`छनोट गर्नुहोस् `hosted` र विद्यमान agent तर्फ निर्देशित गर्नुहोस्। यसले शुल्क लाग्ने prompt पठाउँछ;
यसले स्रोतहरू डिप्लोय गर्दैन।

यो repository का **variables** र **secrets** लाई smoke job का लागि कन्फिगर गर्नुहोस्:

| प्रकार | नाम | मान |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | डिप्लोय गरिएको agent को नाम (उदाहरणका लागि `dev-onboarding` — तपाईंको deployment सँग मिल्नुपर्छ) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | का लागि OIDC federated identity `azure/login` |

Runner identity लाई **Foundry User** भूमिका **Foundry project को दायरामा** यो
नमुना सञ्चालन गर्न Responses र conversation सम्बन्धी कार्यहरूका लागि आवश्यक छ। यस भूमिकाको पुरानो नाम **Azure AI User**;
थियो; यसको role ID परिवर्तन भएको छैन। नाम परिवर्तनको क्रममा role ID प्रयोग गर्नुहोस्:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### स्थानीय रूपमा चलाउनुहोस्

Push गर्नुअघि यही catalog चलाउन सक्नुहुन्छ। Data-plane token प्राप्त गर्नुहोस्, जसको scope
`https://ai.azure.com/` मा तोकिएको हो, र runner लाई आफ्नो deployment तर्फ निर्देशित गर्नुहोस्:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit code हरू: `0` सबै पास भए, `1` assertion असफल भयो, `2` runner त्रुटि (गलत catalog / token).

## के प्रमाणीकरण गरिएको छ

१० डिसेम्बर २०२६ मा एउटा अस्थायी Microsoft Foundry project मा `gpt-5.1` deployment सहित परीक्षण गरिएको।

| चरण | नतिजा |
|------|--------|
| `setup_vector_store.py` पहिले indexing कुर्छ, त्यसपछि agent ले कर्मचारी-निर्देशिकासम्बन्धी प्रश्नहरूको उत्तर दिन्छ | प्रत्यक्ष चलाउनुहोस् |
| स्थानीय रूपमा hosted agent चलाउने: निर्देशिकामा आधारित उत्तर र कोडिङ उत्तर | प्रत्यक्ष चलाउनुहोस् |
| विकल्प A स्रोत deployment, `show`, `doctor`एउटै session मा दुई invocation, जसले पहिलो turn सम्झन्छ | को पहिलेको build सँग प्रत्यक्ष चलाउनुहोस् `azure.ai.agents` extension (beta.22) र फेरि `azd` 1.40.2 तथा `azure.ai.agents` 1.3.1 |
| का smoke case हरू `hosted-agent/tests/smoke-tests.json` डिप्लोय गरिएको agent विरुद्ध | पहिलो पटक agent ले विषयबाहिरको अनुरोधको उत्तर दिएका कारण ७ मध्ये ६ वटा पास भए। निर्देशनहरूको दायरा `main.py` कडा पारियो र त्यसपछि दुवै toolchain मा पुनः परीक्षण गर्दा ७ मध्ये ७ पास भए |
| तैनाथ गरिएको एजेन्टविरुद्ध ChatKit ब्याकइन्ड: स्ट्रिम गरिएको जवाफ, पुनःसुरु गरेपछि पनि वार्तालाप पुनःप्राप्ति | पहिलेको एक्स्टेन्सन बिल्ड मात्र प्रयोग गरेर लाइभ चलाउनुहोस्। फ्रन्टएन्ड बिल्ड गरिएको थियो, तर ब्राउजरमार्फत चलाइएको थिएन |
| `azd ai agent delete --force` | लाइभ चलाउनुहोस्; एजेन्ट र यसका संस्करणहरू हटाइएका थिए |
| अफलाइन परीक्षणहरू (`hosted-agent` 2, `chatkit-server` 4), कन्टेनर बिल्ड र `/readiness` प्रोब | परीक्षणहरू र कन्टेनर बिल्ड स्थानीय रूपमा सफल हुन्छन्; `/readiness` ले HTTP 200 फर्काउँछ र Docker स्वास्थ्य जाँच सफल हुन्छ। यी पुल-अनुरोध CI जाँचका रूपमा कन्फिगर गरिएका छन्; पुनर्लेखन गरिएको कार्यप्रवाह अहिलेसम्म GitHub मा चलेको छैन |

**नचलाइएको:** विकल्प B (`deploy.py` आफ्नै रजिस्ट्रीमा पुश गरेर इमेज दर्ता गर्ने),
म्यानुअल GitHub Actions स्मोक जब, र GitHub-होस्टेड CI कन्टेनर बिल्ड।

## समस्या निवारण

### एजेन्टले जवाफ दिइरहेको छैन
- होस्ट गरिएको एजेन्ट Microsoft Foundry मा तैनाथ भएको र चलिरहेको छ भनी पुष्टि गर्नुहोस्
- जाँच गर्नुहोस् कि `HOSTED_AGENT_NAME` तपाईंको तैनाथीसँग मेल खान्छ र रिलिज संस्करण **सक्रिय छ**

### भेक्टर स्टोरसम्बन्धी त्रुटिहरू
- यो सुनिश्चित गर्नुहोस् कि `VECTOR_STORE_ID` सही रूपमा सेट गरिएको छ
- भेक्टर स्टोरमा कर्मचारीको डेटा छ भनी पुष्टि गर्नुहोस्

### प्रमाणीकरण त्रुटिहरू
- चलाउनुहोस् `az login` प्रमाणपत्रहरू ताजा गर्न
- तपाईंसँग Microsoft Foundry परियोजनामा पहुँच छ भनी सुनिश्चित गर्नुहोस्

## स्रोतहरू

- [Microsoft Foundry मा होस्ट गरिएका एजेन्टहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit स्व-होस्ट गरिएका उदाहरणहरू](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions प्रयोग गरी Microsoft Foundry एजेन्टहरूको स्मोक परीक्षण (ब्लग)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service को परिचय](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service मा प्रम्प्ट एजेन्टहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रम्प्ट एजेन्टहरूसँग Microsoft Copilot harness प्रयोग गर्नुहोस् (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness को घोषणा र होस्ट गरिएका एजेन्टहरूको लचिलोपन](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मा Microsoft Copilot harness द्वारा सञ्चालित एजेन्टहरू](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot का लागि घोषणात्मक र अनुकूलन इन्जिन एजेन्टहरूको तुलना गर्नुहोस्](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service सँग Microsoft Agent Framework को एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry मा भूमिका-आधारित पहुँच नियन्त्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## अर्का चरणहरू

एउटा **समर्पित परीक्षण एजेन्ट**, चलाउनुहोस् `azd ai agent show --output json` प्रारम्भ गरिएको प्रतिलिपिमा
चलाउनुअघि नाम पुष्टि गर्नुहोस् `azd ai agent delete --force`. यसले मेटाउँछ **सबै संस्करणहरू**
र एजेन्टका सत्रहरू समाप्त गर्छ। कुनै पनि परीक्षण वार्तालाप, कर्मचारी निर्देशिकाको
भेक्टर स्टोर **र छुट्टै अपलोड गरिएको यसको स्रोत फाइल** तपाईंले यो अभ्यासका लागि सिर्जना गर्नुभएको भए मात्र हटाउनुहोस्।
तपाईंले सिर्जना गर्नुभएका कुनै पनि इमेज हटाउनुहोस्। समर्पित प्रयोगशाला
साझा परियोजना, मोडेल वा डेटा नभएको पुष्टि गरेपछि मात्र स्रोत समूह मेटाउनुहोस्।
स्थानीय सर्भरहरू रोक्नुहोस् र मेटाउनुहोस् `chatkit-server/chatkit_onboarding.db` यदि तपाईंलाई यसको ट्रान्सक्रिप्ट अब आवश्यक छैन भने।

तपाईंको एजेन्ट Microsoft-व्यवस्थित पूर्वाधारमा चल्छ। यसलाई उद्यम उत्पादनमा लैजान —
यसको डेटा कहाँ रहन्छ भन्ने नियन्त्रण गर्दै (डेटा सार्वभौमिकता, निजी नेटवर्किङ, आफ्नै Azure ल्याउने
Cosmos DB / Storage / AI Search) र यसका उपकरणहरूको शासन गर्ने — यसपछि जारी राख्नुहोस्
**[पाठ ५: उत्पादनका लागि होस्ट गरिएका एजेन्टहरू](../lesson-5-hosted-agents-production/README.md)**, जसले
बीचको महत्त्वपूर्ण भिन्नता स्पष्ट पार्छ **होस्ट गरिएका एजेन्टहरू** र **क्षमता होस्टहरू**.

एजेन्ट तैनाथ भएपछि, तपाईं यसलाई [रुटिनहरूमार्फत तालिकाअनुसार चलाउन पनि सक्नुहुन्छ](../lesson-10-routines/README.md)
(पूर्वावलोकन) र [उत्पादनमा अनुगमन गर्न सक्नुहुन्छ](../lesson-12-production-monitoring/README.md).
स्मोक परीक्षण र मूल्याङ्कनद्वारा परिवर्तनहरूलाई नियन्त्रण गर्ने, अनि परीक्षण गरिएको संस्करणलाई प्रवर्द्धन गर्नेबारे जान्न, हेर्नुहोस्
[पाठ १३: CI/CD एजेन्टहरूका लागि](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->