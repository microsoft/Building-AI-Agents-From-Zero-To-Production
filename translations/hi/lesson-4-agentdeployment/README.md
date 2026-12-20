# पाठ 4: Microsoft Foundry Hosted Agents + ChatKit के साथ एजेंट परिनियोजन

यह पाठ दिखाता है कि टूल का उपयोग करने वाले एजेंट को Microsoft Foundry में hosted agent के रूप में कैसे परिनियोजित करें और उससे संवाद करने के लिए ChatKit-आधारित फ्रंटएंड कैसे बनाएँ।

## आर्किटेक्चर

Hosted agent एक **एकल `DevOnboardingAgent`** (चल रहा `gpt-5.1`) है, जो दो hosted टूल का उपयोग करके डेवलपर ऑनबोर्डिंग से जुड़े सवालों के जवाब देता है: एक **File Search** टूल, जो कर्मचारी-निर्देशिका के vector store पर काम करता है, और **Microsoft Learn MCP** टूल। ChatKit React फ्रंटएंड, FastAPI बैकएंड से संवाद करता है, जो Foundry के ज़रिए एजेंट को कॉल करता है **Responses API**.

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

## पूर्वापेक्षाएँ

1. **Microsoft Foundry प्रोजेक्ट** ऐसे क्षेत्र में, जो hosted agents और आपके उपयोग के टूल का समर्थन करता हो
   (इस पाठ्यक्रम के उदाहरण में North Central US का उपयोग किया गया है; जाँचें [वर्तमान उपलब्धता](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** प्रमाणित (`az login`)
3. **Azure Developer CLI** (`azd`) अनुशंसित परिनियोजन के लिए Microsoft Foundry एक्सटेंशन के साथ
4. **Python 3.13** hosted runtime के लिए (ChatKit Python 3.12 का भी समर्थन करता है), और **Node.js 22.12+** Vite के लिए
5. एक `gpt-5.1` परिनियोजन और कर्मचारी-निर्देशिका का vector store **उसी प्रोजेक्ट में**. ज़रूरत पड़ने पर इसका उपयोग करें [पाठ्यक्रम की vector-store सेटअप स्क्रिप्ट](../../../setup_vector_store.py) ।
6. एजेंट की पहचान के लिए **Foundry Project Manager** भूमिका, परिनियोजन के लिए, और उपयुक्त मॉडल तथा टूल की पहुँच। देखें [hosted agent की अनुमतियाँ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## त्वरित शुरुआत

> **Hosted agent क्यों?** Prompt agent से Foundry, मॉडल, निर्देशों
> और समर्थित टूल के कॉन्फ़िगरेशन को चला सकता है; hosted agent आपका अपना कोड और फ़्रेमवर्क चलाता है।
> इस पाठ्यक्रम में Microsoft Agent Framework के orchestration, dependencies और भविष्य के
> handoffs का नियंत्रण आपके पास रहता है, जबकि होस्टिंग Foundry संभालता है।
> नीचे दिया गया परिनियोजन एकल टूल-उपयोगी ऑनबोर्डिंग एजेंट से शुरू होता है, Lessons 2–3 के पूरे multi-agent
> workflow से नहीं।
> देखें [Lesson 1 में एजेंट का प्रकार चुनना](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> इससे पहले कि आप अपने परिदृश्य के लिए runtime चुनें।

### 1. वातावरण के वेरिएबल सेट करें

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Hosted Agent परिनियोजित करें

**विकल्प A: स्रोत कोड को परिनियोजित करें `azd` (अनुशंसित; Docker या registry की आवश्यकता नहीं).** यहाँ से शुरू करें
`lesson-4-agentdeployment`. Manifest मौजूदा प्रोजेक्ट और मॉडल का उपयोग करता है; सिर्फ़ इस नमूने को चलाने के लिए
नया प्रोजेक्ट न बनाएँ। `azd` 1.40.2 और `azure.ai.agents` 1.3.1
एक्सटेंशन के साथ, गैर-इंटरैक्टिव Python scaffold डिफ़ॉल्ट रूप से code deployment चुनता है। यहाँ टेम्पलेट
पहले से यही चुनता है: `codeConfiguration` Python 3.13 निर्दिष्ट करता है और `main.py`. `azd deploy` अपलोड करता है
दूरस्थ build के लिए स्रोत; यह पास की Dockerfile को **नहीं** बनाता। सेवा का
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) अपलोड से virtual environment, `.env` फ़ाइलों और
अन्य स्थानीय artifacts को बाहर रखता है। परिनियोजन और आह्वान पर शुल्क लग सकता है।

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

इसके लिए नया लक्ष्य फ़ोल्डर इस्तेमाल करें `init`; बाद के `azd` कमांड चलाएँ और एजेंट में बदलाव उसी
आरंभीकृत प्रति में करें। प्रोजेक्ट का उपयोग करें **resource ID** के लिए `--project-id`, उसके HTTPS API endpoint का नहीं।
परिनियोजन इसे पढ़ता है `azd` वातावरण, **न कि** आपका पाठ `.env`। Foundry यह इंजेक्ट करता है `FOUNDRY_PROJECT_ENDPOINT`;
manifest मॉडल और vector-store के मान देता है। अपने संस्करण के
**सक्रिय**, होने की प्रतीक्षा करें, फिर सेट करें `HOSTED_AGENT_NAME` पाठ में `.env` को **परिनियोजित एजेंट के नाम**
से `show`किसी और के एजेंट का नाम दोबारा इस्तेमाल करने से उनके एजेंट का एक नया संस्करण बन जाएगा।
endpoint, session फ़ाइलों और लॉग देखने के लिए देखें [परिनियोजित hosted agent को संचालित करें
एजेंट](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
देखें [Agent Framework के साथ होस्टिंग](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**विकल्प B: अपना Linux container रजिस्टर करें.** मौजूदा registry का उपयोग करें। आपको push access चाहिए
और Foundry प्रोजेक्ट की managed identity को **AcrPull** (या **Container Registry Repository
Reader** ABAC-सक्षम registry पर). देखें [container की आवश्यकताएँ और अनुमतियाँ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
सेट करें `IMAGE_URI` पाठ में `.env` को registry के login server, repository और एक अद्वितीय tag पर।
यहाँ से `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry प्रत्येक रजिस्टर किए गए संस्करण को अपने-आप उपलब्ध कराता है। वैकल्पिक [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
केवल ACR और resource group बनाता है; यह Foundry कॉन्फ़िगर नहीं करता या registry भूमिकाएँ असाइन नहीं करता।

### 3. ChatKit बैकएंड शुरू करें

एक **repository के मूल फ़ोल्डर में नया टर्मिनल**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

सर्वर लोड करता है `../.env`। स्थानीय तत्परता जाँचने के लिए यहाँ जाएँ `http://127.0.0.1:8001/health` Foundry को कॉल किए बिना
आप संदेश भेजते समय यह आपकी डेवलपर पहचान और नामित एजेंट की डिफ़ॉल्ट रिलीज़ का उपयोग करता है।
ChatKit अपना स्थानीय SQLite ट्रांसक्रिप्ट रखता है और हर चरण के साथ हाल के संदेश भेजता है।
प्रत्येक टर्न के साथ।

### 4. ChatKit फ्रंटएंड शुरू करें

एक और **repository के मूल फ़ोल्डर में नया टर्मिनल**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

खोलें `http://localhost:3000`। Vite प्रॉक्सी करता है `/chatkit` को `127.0.0.1:8001`; यदि आप
बैकएंड पोर्ट बदलते हैं, तो Vite शुरू करते समय सेट करें `BACKEND_URL` । दोनों सर्वर हैं **एकल-उपयोगकर्ता वाले स्थानीय डेमो**.
बैकएंड स्वीकार करता है `/chatkit` केवल सटीक ब्राउज़र origin से आने वाले अनुरोध
`http://localhost:3000` के साथ `application/json` content type। जिन अनुरोधों में Origin अनुपस्थित,
`null`हो, या अलग हो, वे अस्वीकार कर दिए जाते हैं; इसमें बिना origin वाले कमांड-लाइन API कॉल भी शामिल हैं।
ये ब्राउज़र अनुरोध जाँचें प्रमाणीकरण नहीं हैं।
प्रॉक्सी या बैकएंड को अन्य उपयोगकर्ताओं के लिए उपलब्ध न करें। उत्पादन परिवेश में प्रमाणीकरण, उपयोगकर्ता-विशिष्ट
store context, same-origin `/chatkit` route और पंजीकृत सार्वजनिक `VITE_CHATKIT_API_DOMAIN_KEY`
की आवश्यकता है, जिसे फ्रंटएंड build के समय सेट किया जाए। ब्राउज़र को OpenAI ChatKit CDN तक पहुँच भी चाहिए।

### 5. एप्लिकेशन का परीक्षण करें

खोलें `http://localhost:3000` अपने ब्राउज़र में और ये प्रश्न आज़माएँ:

**कर्मचारी खोज:**
- "मैं यहाँ नया हूँ! क्या किसी ने Microsoft में काम किया है?"
- "Azure Functions का अनुभव किसे है?"

**सीखने के संसाधन:**
- "Kubernetes के लिए सीखने का मार्ग बनाएँ"
- "क्लाउड आर्किटेक्चर के लिए मुझे कौन-से प्रमाणपत्र लेने चाहिए?"

**कोडिंग सहायता:**
- "CosmosDB से कनेक्ट करने के लिए Python कोड लिखने में मेरी मदद करें"
- "मुझे दिखाएँ कि Azure Function कैसे बनाएँ"

**दो टूल में फैले प्रश्न:**
- "मैं क्लाउड इंजीनियर के रूप में काम शुरू कर रहा हूँ। मुझे किससे संपर्क करना चाहिए और क्या सीखना चाहिए?"

## प्रोजेक्ट संरचना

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

## एजेंट और उसके टूल

Hosted agent एक **एकल एजेंट** (`DevOnboardingAgent`है, जिसे यहाँ परिभाषित किया गया है `hosted-agent/main.py`) और जो ऑनबोर्डिंग के तीन क्षेत्रों को संभालता है। अलग-अलग sub-agents का orchestration करने के बजाय, यह हर क्षमता को एक टूल के रूप में उपलब्ध कराता है (या सीधे मॉडल पर निर्भर करता है):

| क्षमता | इसे कैसे संभाला जाता है | टूल |
|-----------|------------------|------|
| **कर्मचारी खोज और संपर्क** | कर्मचारी-निर्देशिका के vector store पर Foundry का hosted File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **सीखना और प्रशिक्षण** | Microsoft Learn MCP server (hosted MCP टूल) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **कोडिंग सहायता** | इसे संभालता है `gpt-5.1` मॉडल सीधे — किसी बाहरी टूल के बिना | — |

एजेंट बनाया जाता है `Agent(client=client, ...)` और port 8088 पर परोसा जाता है, साथ में
`ResponsesHostServer(agent).run()`. Host adapter Responses history संभालता है; भीतर का मॉडल
client अलग से डुप्लिकेट ट्रांसक्रिप्ट भी संग्रहीत नहीं करता।

> **डिज़ाइन नोट.** इस पाठ के पुराने मसौदों में `HandoffBuilder` multi-agent workflow (Triage → specialists)का उपयोग किया गया था। जारी किया गया एजेंट एकल, टूल-उपयोगी एजेंट है, जिसे ऑनबोर्डिंग-शैली के प्रश्नोत्तर के लिए परिनियोजित करना और समझना आसान है। Multi-agent orchestration और handoffs के उदाहरण के लिए Lesson 2 और Lesson 3 देखें।

## Hosted Agent का स्मोक परीक्षण (CI गेट)

Hosted agent का "सफलतापूर्वक" परिनियोजन केवल यह साबित करता है कि control plane ने
परिभाषा स्वीकार की — यह **नहीं** साबित करता कि एजेंट वास्तव में जवाब देता है। कोई dependency अनुपस्थित हो,
model routing गलत हो या connection की अवधि समाप्त हो गई हो, तो एजेंट हरा दिखने के बावजूद जवाब नहीं दे सकता।

इस पाठ में एक हल्का-फुल्का **स्मोक टेस्ट** शामिल है, जो परिनियोजन के बाद तेज़ और कम खर्चीले
गेट का काम करता है। यह [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action का उपयोग करके एजेंट के Foundry **Responses** endpoint पर prompts POST करता है
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
और लौटाए गए पाठ की जाँच करता है। यह कुछ ही सेकंड में टूटे हुए परिनियोजन, प्रमाणीकरण में regressions,
system prompt में बदलाव और threading की समस्याएँ पकड़ लेता है।

> स्मोक टेस्ट **नहीं** Lesson 3 के पूरे evaluations का विकल्प
> [Lesson 3](../lesson-3-agent-evals/README.md) हैं — वे पूरक हैं। स्मोक टेस्ट यह
> जाँचते हैं *"कि एजेंट पहुँच योग्य है, जवाब दे रहा है और बुनियादी prompt अपेक्षाओं का पालन करता है?"*;
> जबकि evaluations यह जाँचते हैं *"कि जवाब कितना अच्छा है?"*. हर परिनियोजन पर कम खर्च वाला गेट चलाएँ।

### क्या जाँचा जाता है

कैटलॉग यहाँ मौजूद है [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
और एजेंट के तीनों क्षेत्रों, prompt पालन और multi-turn threading की जाँच करता है:

| परीक्षण | यह क्या सत्यापित करता है |
|------|------------------|
| `reachability` | एजेंट गैर-रिक्त और विषयानुकूल पाठ के साथ जवाब देता है |
| `employee-search` | File-search डोमेन एक स्वस्थ `200` (उत्तर लौटाता है; जवाब डेटा पर निर्भर होता है) |
| `learning-path` | सीखने वाला डोमेन विषय को दोहराता है और सीखने के मार्ग जैसा जवाब देता है |
| `coding-assistance` | कोडिंग डोमेन Python कोड जैसा जवाब देता है |
| `prompt-adherence-offtopic` | जवाब में केक की रेसिपी से जुड़े विशिष्ट शब्द नहीं आते; यह एक संकेतक है, गुणवत्ता का मूल्यांकन नहीं |
| `threading-turn-1/2` | बातचीत की स्थिति टर्न के दौरान बरकरार रहती है, इसके ज़रिए `previous_response_id` |

### इसे CI में चलाएँ

यह [Foundry पाठ्यक्रम सत्यापन workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure खाते के बिना Python व्यवहार, फ़्रंटएंड builds, परिनियोजन पैकेजिंग और दस्तावेज़ों की जाँच करता है।
देखें [नमूनों का सत्यापन करें](../README.md#validate-the-samples) स्थानीय कमांड के लिए।
Azure से जुड़ा स्मोक टेस्ट अलग है: Actions में चुनें **Foundry course validation → Run
workflow** इस पर `main`, चुनें `hosted` और इसे किसी मौजूदा एजेंट पर चलाएँ। इससे ऐसे prompts भेजे जाते हैं जिनका शुल्क लगेगा;
यह संसाधनों को परिनियोजित नहीं करता।

इस repository में इन **variables** और **secrets** को स्मोक जॉब के लिए कॉन्फ़िगर करें:

| प्रकार | नाम | मान |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | परिनियोजित एजेंट का नाम (उदा. `dev-onboarding` — यह आपके परिनियोजन से मेल खाना चाहिए) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federated identity `azure/login` |

runner identity को यह चाहिए **Foundry User** भूमिका, इस पर **Foundry प्रोजेक्ट का scope** इस
नमूने के Responses और conversation ऑपरेशन्स के लिए। इस भूमिका को पहले **Azure AI User**;
कहा जाता था; इसका role ID अपरिवर्तित है। नाम बदलने की प्रक्रिया के दौरान role ID का उपयोग करें:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### इसे स्थानीय रूप से चलाएँ

push करने से पहले आप यही कैटलॉग चला सकते हैं। data-plane token प्राप्त करें, जिसका scope यह हो
`https://ai.azure.com/` और runner को अपने deployment पर इंगित करें:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit codes: `0` सभी पास हुए, `1` कोई assertion विफल हुआ, `2` runner में त्रुटि (कैटलॉग गलत है / token).

## क्या सत्यापित किया गया

10 दिसंबर 2026 को एक अस्थायी Microsoft Foundry प्रोजेक्ट पर जाँच की गई, जिसमें `gpt-5.1` deployment था।

| चरण | परिणाम |
|------|--------|
| `setup_vector_store.py` indexing पूरा होने की प्रतीक्षा करता है, फिर एजेंट कर्मचारी-निर्देशिका के सवालों का जवाब देता है | लाइव रन |
| स्थानीय रूप से चलाया गया hosted agent: निर्देशिका पर आधारित जवाब और कोडिंग जवाब | लाइव रन |
| विकल्प A स्रोत परिनियोजन, `show`, `doctor`एक session में दो invocations, जिनमें पहला turn याद रखा जाता है | के पुराने build के साथ लाइव रन `azure.ai.agents` extension (beta.22) और फिर `azd` 1.40.2 और `azure.ai.agents` 1.3.1 |
| में स्मोक परीक्षण `hosted-agent/tests/smoke-tests.json` परिनियोजित एजेंट के विरुद्ध | पहला रन 7 में से 6 मामलों में पास हुआ, क्योंकि एजेंट ने विषय से हटकर अनुरोध का जवाब दिया। इसके scope निर्देश `main.py` को और सख़्त किया गया, फिर दोनों toolchains पर दोबारा चलाने पर 7 में से 7 पास हुए |
| तैनात एजेंट के विरुद्ध ChatKit बैकएंड: स्ट्रीम किया गया उत्तर, रीस्टार्ट के बाद बातचीत का पुनःप्रदर्शन | केवल पहले वाले एक्सटेंशन बिल्ड के साथ लाइव चलाएँ। फ़्रंटएंड बनाया गया था, लेकिन ब्राउज़र के ज़रिए चलाया नहीं गया |
| `azd ai agent delete --force` | लाइव चलाएँ; एजेंट और उसके संस्करण हटा दिए गए |
| ऑफ़लाइन परीक्षण (`hosted-agent` 2, `chatkit-server` 4), कंटेनर बिल्ड और `/readiness` प्रोब | परीक्षण और कंटेनर बिल्ड स्थानीय रूप से सफल होते हैं; `/readiness` HTTP 200 लौटाता है और Docker हेल्थ चेक सफल होता है। ये पुल अनुरोध CI जाँचों के रूप में कॉन्फ़िगर किए गए हैं; दोबारा लिखे गए वर्कफ़्लो को अभी GitHub पर नहीं चलाया गया है |

**नहीं चलाया गया:** विकल्प B (`deploy.py` अपने रजिस्ट्री में पुश करना और इमेज पंजीकृत करना),
मैन्युअल GitHub Actions स्मोक जॉब और GitHub-होस्टेड CI कंटेनर बिल्ड।

## समस्या निवारण

### एजेंट जवाब नहीं दे रहा
- सत्यापित करें कि होस्टेड एजेंट Microsoft Foundry में तैनात है और चल रहा है
- जाँचें कि `HOSTED_AGENT_NAME` आपकी तैनाती से मेल खाता है और रिलीज़ संस्करण **सक्रिय है**

### वेक्टर स्टोर में त्रुटियाँ
- सुनिश्चित करें कि `VECTOR_STORE_ID` सही तरीके से सेट किया गया है
- सत्यापित करें कि वेक्टर स्टोर में कर्मचारी डेटा मौजूद है

### प्रमाणीकरण संबंधी त्रुटियाँ
- चलाएँ `az login` प्रमाण-पत्र रीफ़्रेश करने के लिए
- सुनिश्चित करें कि आपके पास Microsoft Foundry प्रोजेक्ट का ऐक्सेस है

## संसाधन

- [Microsoft Foundry होस्टेड एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit सेल्फ-होस्टेड उदाहरण](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions के साथ Microsoft Foundry एजेंटों का स्मोक टेस्ट करें (ब्लॉग)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service का अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service में प्रॉम्प्ट एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजेंट के साथ Microsoft Copilot harness का उपयोग करें (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness की घोषणा और होस्टेड एजेंट की लचीलापन क्षमता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio में Microsoft Copilot harness द्वारा संचालित एजेंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot के लिए घोषणात्मक और कस्टम इंजन एजेंटों की तुलना करें](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service के साथ Microsoft Agent Framework का एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry में भूमिका-आधारित अभिगम नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## अगले चरण

किसी **समर्पित परीक्षण एजेंट**, के लिए, `azd ai agent show --output json` आरंभीकृत प्रति में चलाएँ
और चलाने से पहले नाम की पुष्टि करें `azd ai agent delete --force`. इससे हट जाते हैं **सभी संस्करण**
और एजेंट के सत्र समाप्त हो जाते हैं। किसी भी परीक्षण बातचीत, कर्मचारी-निर्देशिका
वेक्टर स्टोर **और उसकी अलग से अपलोड की गई स्रोत फ़ाइल** को केवल तभी हटाएँ, जब आपने उन्हें इस अभ्यास के लिए बनाया हो।
आपके द्वारा बनाई गई कोई भी इमेज हटाएँ। किसी समर्पित लैब
रिसोर्स ग्रुप को तभी हटाएँ, जब पुष्टि कर लें कि उसमें कोई साझा प्रोजेक्ट, मॉडल या डेटा नहीं है।
स्थानीय सर्वर रोकें और हटाएँ `chatkit-server/chatkit_onboarding.db` यदि अब आपको उसका ट्रांसक्रिप्ट नहीं चाहिए।

आपका एजेंट Microsoft द्वारा प्रबंधित इन्फ़्रास्ट्रक्चर पर चलता है। इसे एंटरप्राइज़ प्रोडक्शन में ले जाने के लिए —
यह नियंत्रित करने हेतु कि इसका डेटा कहाँ रहता है (डेटा संप्रभुता, निजी नेटवर्किंग, अपना Azure लाएँ
Cosmos DB / Storage / AI Search) और इसके टूल को नियंत्रित करने के लिए — आगे पढ़ें
**[पाठ 5: प्रोडक्शन होस्टेड एजेंट](../lesson-5-hosted-agents-production/README.md)**, जो
के बीच के महत्वपूर्ण अंतर को समझाता है **होस्टेड एजेंट** और **क्षमता होस्ट**.

एजेंट तैनात हो जाने के बाद, आप इसे [रूटीन के साथ शेड्यूल पर भी चला सकते हैं](../lesson-10-routines/README.md)
(पूर्वावलोकन) और [प्रोडक्शन में इसकी निगरानी कर सकते हैं](../lesson-12-production-monitoring/README.md).
स्मोक टेस्ट और मूल्यांकन के साथ बदलावों को रोकने, फिर परीक्षण किए गए संस्करण को आगे बढ़ाने के लिए देखें
[पाठ 13: एजेंटों के लिए/CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->