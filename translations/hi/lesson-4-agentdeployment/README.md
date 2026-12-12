# पाठ 4: Microsoft Foundry Hosted Agents + ChatKit के साथ एजेंट परिनियोजन

यह पाठ दिखाता है कि टूल का उपयोग करने वाले एजेंट को Microsoft Foundry में होस्टेड एजेंट के रूप में कैसे परिनियोजित करें और उससे इंटरैक्ट करने के लिए ChatKit-आधारित फ्रंटएंड कैसे बनाएँ।

## आर्किटेक्चर

होस्टेड एजेंट एक **एकल `DevOnboardingAgent`** (पर चलने वाला `gpt-5.1`) जो दो होस्टेड टूल का उपयोग करके डेवलपर ऑनबोर्डिंग से जुड़े प्रश्नों के उत्तर देता है: एक **File Search** कर्मचारी-निर्देशिका वेक्टर स्टोर पर काम करने वाला टूल, और **Microsoft Learn MCP** टूल। ChatKit React फ्रंटएंड, FastAPI बैकएंड से बात करता है, जो Foundry के ज़रिए एजेंट को कॉल करता है **Responses API**.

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

1. **Microsoft Foundry प्रोजेक्ट** ऐसे क्षेत्र में जो होस्टेड एजेंट और आपके द्वारा उपयोग किए जाने वाले टूल का समर्थन करता हो
   (इस पाठ्यक्रम में उदाहरण North Central US का है; जाँचें [वर्तमान उपलब्धता](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** प्रमाणित (`az login`)
3. **Azure Developer CLI** (`azd`) अनुशंसित परिनियोजन के लिए Microsoft Foundry एक्सटेंशन सहित
4. **Python 3.13** होस्टेड रनटाइम के लिए (ChatKit Python 3.12 का भी समर्थन करता है)और **Node.js 22.12+** Vite के लिए
5. एक `gpt-5.1` परिनियोजन और कर्मचारी-निर्देशिका वेक्टर स्टोर **उसी प्रोजेक्ट में**. यदि ज़रूरत हो तो [पाठ्यक्रम की वेक्टर-स्टोर सेटअप स्क्रिप्ट](../../../setup_vector_store.py) का उपयोग करें।
6. आपकी **Foundry Project Manager** भूमिका, परिनियोजन के लिए, और एजेंट की पहचान के लिए उपयुक्त मॉडल तथा टूल ऐक्सेस। देखें [होस्टेड एजेंट की अनुमतियाँ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## त्वरित शुरुआत

> **होस्टेड एजेंट क्यों?** प्रॉम्प्ट एजेंट Foundry को मॉडल, निर्देशों
> और समर्थित टूल के कॉन्फ़िगरेशन को चलाने देता है; होस्टेड एजेंट आपका अपना कोड और फ़्रेमवर्क चलाता है।
> यह पाठ्यक्रम Microsoft Agent Framework ऑर्केस्ट्रेशन, निर्भरताओं और भविष्य के
> हैंडऑफ़ का स्वामित्व अपने पास रखता है, जबकि Foundry होस्टिंग का प्रबंधन करता है।
> नीचे का परिनियोजन एकल टूल-उपयोगी ऑनबोर्डिंग एजेंट से शुरू होता है, Lessons 2–3 के पूर्ण मल्टी-एजेंट
> वर्कफ़्लो से नहीं।
> देखें [Lesson 1 में एजेंट का प्रकार चुनना](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> इससे पहले कि आप अपने परिदृश्य के लिए रनटाइम चुनें।

### 1. पर्यावरण वेरिएबल सेट अप करें

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. होस्टेड एजेंट परिनियोजित करें

**विकल्प A: सोर्स को परिनियोजित करें `azd` (अनुशंसित; Docker या रजिस्ट्री की आवश्यकता नहीं).** यहाँ से शुरू करें
`lesson-4-agentdeployment`. मैनिफ़ेस्ट मौजूदा प्रोजेक्ट और मॉडल का उपयोग करता है; केवल इस नमूने को चलाने के लिए
नया प्रोजेक्ट न बनाएँ। `azd` 1.40.2 और `azure.ai.agents` 1.3.1
एक्सटेंशन के साथ, गैर-इंटरैक्टिव Python स्कैफ़ोल्ड डिफ़ॉल्ट रूप से कोड परिनियोजन चुनता है। यहाँ टेम्पलेट
पहले से ही इसे चुनता है: `codeConfiguration` Python 3.13 निर्दिष्ट करता है और `main.py`. `azd deploy` अपलोड करता है
रिमोट बिल्ड के लिए सोर्स; यह पास की Dockerfile को **नहीं** बनाता। सेवा का
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) वर्चुअल एनवायरनमेंट, `.env` फ़ाइलों और
अन्य स्थानीय आर्टिफ़ैक्ट को अपलोड से बाहर रखता है। परिनियोजन और इनवोकेशन पर शुल्क लग सकता है।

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

इसके लिए एक नया टार्गेट डायरेक्टरी `init`इस्तेमाल करें; बाद के `azd` कमांड चलाएँ और एजेंट में बदलाव उसी
आरंभ की गई कॉपी में करें। प्रोजेक्ट का **रिसोर्स ID** इसके लिए इस्तेमाल करें `--project-id`उसके HTTPS API एंडपॉइंट के लिए नहीं।
परिनियोजन `azd` एनवायरनमेंट को पढ़ता है, **न कि** आपके पाठ का `.env`. Foundry इसे इंजेक्ट करता है `FOUNDRY_PROJECT_ENDPOINT`;
मैनिफ़ेस्ट मॉडल और वेक्टर-स्टोर मान देता है। अपने संस्करण के
**सक्रिय**, दिखाने की प्रतीक्षा करें, फिर सेट करें `HOSTED_AGENT_NAME` पाठ में `.env` को **परिनियोजित एजेंट के नाम**
से `show`. किसी और के एजेंट का नाम फिर से उपयोग करने पर उनके एजेंट का एक संस्करण बन जाएगा।
एंडपॉइंट, सेशन फ़ाइलों और लॉग का निरीक्षण करने के लिए देखें [परिनियोजित होस्टेड एजेंट का संचालन
एजेंट](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
देखें [Agent Framework के साथ होस्टिंग](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**विकल्प B: अपना Linux कंटेनर रजिस्टर करें.** मौजूदा रजिस्ट्री का उपयोग करें। आपको पुश ऐक्सेस चाहिए
और Foundry प्रोजेक्ट की प्रबंधित पहचान को **AcrPull** (या **Container Registry Repository
Reader** ABAC-सक्षम रजिस्ट्री पर). देखें [कंटेनर की आवश्यकताएँ और अनुमतियाँ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
सेट करें `IMAGE_URI` पाठ में `.env` रजिस्ट्री लॉगिन सर्वर, रिपॉज़िटरी और एक विशिष्ट टैग के लिए।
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

Foundry हर पंजीकृत संस्करण का अपने-आप प्रावधान करता है। वैकल्पिक [रजिस्ट्री Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
केवल ACR और रिसोर्स ग्रुप बनाता है; यह Foundry को कॉन्फ़िगर नहीं करता और न ही रजिस्ट्री भूमिकाएँ असाइन करता है।

### 3. ChatKit बैकएंड शुरू करें

एक **रिपॉज़िटरी के रूट पर नए टर्मिनल में**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

सर्वर लोड करता है `../.env`. स्थानीय तत्परता जाँचने के लिए जाएँ `http://127.0.0.1:8001/health` Foundry को कॉल किए बिना
जब आप संदेश भेजते हैं, तो यह आपकी डेवलपर पहचान और नामित एजेंट की डिफ़ॉल्ट रिलीज़ का उपयोग करता है
। ChatKit अपना स्थानीय SQLite ट्रांसक्रिप्ट रखता है और हर टर्न के साथ हाल के संदेश भेजता है।
।

### 4. ChatKit फ्रंटएंड शुरू करें

दूसरे **रिपॉज़िटरी के रूट पर नए टर्मिनल में**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

खोलें `http://localhost:3000`. Vite प्रॉक्सी करता है `/chatkit` को `127.0.0.1:8001`; अगर आप
बैकएंड पोर्ट बदलते हैं, तो Vite शुरू करते समय सेट करें `BACKEND_URL` . दोनों सर्वर **एकल-उपयोगकर्ता के स्थानीय डेमो हैं**.
प्रॉक्सी या बैकएंड को अन्य उपयोगकर्ताओं के लिए उपलब्ध न करें। प्रोडक्शन के लिए प्रमाणीकरण, उपयोगकर्ता-विशिष्ट
स्टोर संदर्भ, समान-ऑरिजिन `/chatkit` रूट और पंजीकृत सार्वजनिक `VITE_CHATKIT_API_DOMAIN_KEY`
की आवश्यकता फ्रंटएंड बिल्ड के समय होती है। ब्राउज़र को OpenAI ChatKit CDN तक पहुँच भी चाहिए।

### 5. एप्लिकेशन का परीक्षण करें

खोलें `http://localhost:3000` अपने ब्राउज़र में और ये प्रश्न आज़माएँ:

**कर्मचारी खोज:**
- "मैं यहाँ नया हूँ! क्या किसी ने Microsoft में काम किया है?"
- "Azure Functions का अनुभव किसे है?"

**सीखने के संसाधन:**
- "Kubernetes के लिए सीखने का पथ बनाएँ"
- "क्लाउड आर्किटेक्चर के लिए मुझे कौन-से प्रमाणपत्र हासिल करने चाहिए?"

**कोडिंग में सहायता:**
- "CosmosDB से कनेक्ट करने के लिए Python कोड लिखने में मेरी मदद करें"
- "मुझे दिखाएँ कि Azure Function कैसे बनाएँ"

**दो टूल में फैले प्रश्न:**
- "मैं क्लाउड इंजीनियर के रूप में शुरुआत कर रहा हूँ। मुझे किससे जुड़ना चाहिए और क्या सीखना चाहिए?"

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

होस्टेड एजेंट एक **एकल एजेंट** (`DevOnboardingAgent`है, जिसे परिभाषित किया गया है `hosted-agent/main.py`) और जो ऑनबोर्डिंग के तीन क्षेत्रों को संभालता है। अलग-अलग सब-एजेंट का ऑर्केस्ट्रेशन करने के बजाय, यह हर क्षमता को एक टूल के रूप में प्रस्तुत करता है (या सीधे मॉडल पर निर्भर रहता है):

| क्षमता | इसे कैसे संभाला जाता है | टूल |
|-----------|------------------|------|
| **कर्मचारी खोज और संपर्क** | कर्मचारी-निर्देशिका वेक्टर स्टोर पर Foundry होस्टेड File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **सीखना और प्रशिक्षण** | Microsoft Learn MCP सर्वर (होस्टेड MCP टूल) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **कोडिंग सहायता** | इसे संभालता है `gpt-5.1` मॉडल सीधे — कोई बाहरी टूल नहीं | — |

एजेंट बनाया जाता है `Agent(client=client, ...)` और 8088 पोर्ट पर इससे सेवा दी जाती है
`ResponsesHostServer(agent).run()`. होस्ट एडैप्टर Responses इतिहास संभालता है; आंतरिक मॉडल
क्लाइंट अलग से डुप्लिकेट ट्रांसक्रिप्ट भी नहीं रखता।

> **डिज़ाइन नोट.** इस पाठ के पुराने मसौदों में `HandoffBuilder` मल्टी-एजेंट वर्कफ़्लो (Triage → विशेषज्ञ)का उपयोग किया गया था। जारी किया गया एजेंट एकल टूल-उपयोगी एजेंट है, जिसे ऑनबोर्डिंग-शैली के प्रश्नोत्तर के लिए परिनियोजित करना और समझना आसान है। मल्टी-एजेंट ऑर्केस्ट्रेशन और हैंडऑफ़ के उदाहरण के लिए Lesson 2 और Lesson 3 देखें।

## होस्टेड एजेंट का स्मोक परीक्षण (CI गेट)

होस्टेड एजेंट को "सफलतापूर्वक" परिनियोजित करने से केवल यह साबित होता है कि कंट्रोल प्लेन ने
परिभाषा स्वीकार की — इससे **यह** साबित नहीं होता कि एजेंट वास्तव में उत्तर देता है। कोई अनुपलब्ध निर्भरता,
गलत मॉडल रूटिंग या समाप्त हो चुका कनेक्शन एजेंट को सफल दिखने के बावजूद निष्क्रिय छोड़ सकता है।

इस पाठ में एक हल्का **स्मोक परीक्षण** शामिल है, जो तेज़ और कम लागत वाले परिनियोजन-पश्चात
गेट की तरह काम करता है। यह [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action का उपयोग करके एजेंट के Foundry **Responses** एंडपॉइंट पर प्रॉम्प्ट POST करता है
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
और लौटाए गए टेक्स्ट पर दावे जाँचता है। यह टूटे परिनियोजन, प्रमाणीकरण में आई प्रतिगति,
सिस्टम प्रॉम्प्ट में बदलाव और थ्रेडिंग की गड़बड़ी को कुछ ही सेकंड में पकड़ता है।

> स्मोक परीक्षण **नहीं हैं** Lesson 3 में दिए गए पूर्ण मूल्यांकनों का विकल्प
> [Lesson 3](../lesson-3-agent-evals/README.md) — वे पूरक हैं। स्मोक परीक्षण
> इसका उत्तर देते हैं कि *"क्या एजेंट पहुँच योग्य है, उत्तर दे रहा है और बुनियादी प्रॉम्प्ट अपेक्षाओं का पालन कर रहा है?"*;
> जबकि मूल्यांकन यह बताता है कि *"उत्तर कितना अच्छा है?"*. हर परिनियोजन पर यह कम लागत वाला गेट चलाएँ।

### क्या जाँचा जाता है

कैटलॉग यहाँ मौजूद है [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
और एजेंट के तीन क्षेत्रों के साथ प्रॉम्प्ट अनुपालन तथा बहु-टर्न थ्रेडिंग का परीक्षण करता है:

| परीक्षण | यह क्या सत्यापित करता है |
|------|------------------|
| `reachability` | एजेंट खाली न होने वाला, विषयानुकूल टेक्स्ट देता है |
| `employee-search` | फ़ाइल-खोज क्षेत्र एक स्वस्थ `200` (उत्तर देता है; यह डेटा पर निर्भर है) |
| `learning-path` | सीखने का क्षेत्र विषय को दोहराता है और पथ-शैली का उत्तर देता है |
| `coding-assistance` | कोडिंग क्षेत्र कोड-जैसा Python उत्तर देता है |
| `prompt-adherence-offtopic` | उत्तर में केक की रेसिपी से जुड़े विशिष्ट शब्द नहीं होते; यह गुणवत्ता मूल्यांकन नहीं, बल्कि एक प्रॉक्सी है |
| `threading-turn-1/2` | बातचीत की स्थिति टर्न के बीच इससे बरकरार रहती है `previous_response_id` |

### इसे CI में चलाएँ

यह [Foundry पाठ्यक्रम सत्यापन वर्कफ़्लो](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
खाता लिए बिना Python व्यवहार, फ्रंटएंड बिल्ड, परिनियोजन पैकेजिंग और दस्तावेज़ जाँचता है। देखें [नमूनों का सत्यापन](../README.md#validate-the-samples) स्थानीय कमांड के लिए।
Azure से जुड़ा स्मोक परीक्षण अलग है: Actions में चुनें **Foundry पाठ्यक्रम सत्यापन → Run
वर्कफ़्लो** पर `main`चुनें `hosted` और इसे किसी मौजूदा एजेंट पर चलाएँ। यह ऐसे प्रॉम्प्ट भेजता है जिनका शुल्क लग सकता है;
यह रिसोर्स परिनियोजित नहीं करता।

इस रिपॉज़िटरी के **वेरिएबल** और **सीक्रेट** स्मोक जॉब के लिए कॉन्फ़िगर करें:

| प्रकार | नाम | मान |
|------|------|-------|
| वेरिएबल | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| वेरिएबल | `HOSTED_AGENT_NAME` | परिनियोजित एजेंट का नाम (उदाहरण के लिए `dev-onboarding` — यह आपके परिनियोजन से मेल खाना चाहिए) |
| सीक्रेट | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | इसके लिए OIDC फ़ेडरेटेड पहचान `azure/login` |

रनर पहचान को **Foundry User** भूमिका **Foundry प्रोजेक्ट के दायरे में** इस
नमूने के Responses और conversation ऑपरेशनों के लिए चाहिए। इस भूमिका का पहले नाम **Azure AI User**;
था; इसका भूमिका ID वही है। नाम बदलने की प्रक्रिया के दौरान भूमिका ID का उपयोग करें:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### इसे स्थानीय रूप से चलाएँ

पुश करने से पहले आप यही कैटलॉग चला सकते हैं। इसके दायरे में डेटा-प्लेन टोकन प्राप्त करें
`https://ai.azure.com/` और रनर को अपने परिनियोजन पर सेट करें:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

एग्ज़िट कोड: `0` सभी सफल हुए, `1` एक दावा विफल हुआ, `2` रनर त्रुटि (गलत कैटलॉग / टोकन).

## क्या सत्यापित किया गया है

10 दिसंबर 2026 को एक अस्थायी Microsoft Foundry प्रोजेक्ट पर जाँचा गया, जिसमें `gpt-5.1` परिनियोजन था।

| चरण | परिणाम |
|------|--------|
| `setup_vector_store.py` अनुक्रमण पूरा होने की प्रतीक्षा करता है, फिर एजेंट कर्मचारी-निर्देशिका से जुड़े प्रश्नों का उत्तर देता है | लाइव चलाएँ |
| होस्टेड एजेंट को स्थानीय रूप से चलाना: स्रोत-आधारित निर्देशिका उत्तर और कोडिंग उत्तर | लाइव चलाएँ |
| विकल्प A सोर्स परिनियोजन, `show`, `doctor`एक सेशन में दो इनवोकेशन जो पहली बारी को याद रखते हैं | के पुराने बिल्ड के साथ लाइव चलाएँ `azure.ai.agents` एक्सटेंशन (beta.22) और फिर इसके साथ `azd` 1.40.2 और `azure.ai.agents` 1.3.1 |
| स्मोक केस `hosted-agent/tests/smoke-tests.json` परिनियोजित एजेंट के विरुद्ध | पहली बार 7 में से 6 परीक्षण पास हुए, क्योंकि एजेंट ने विषय से हटकर अनुरोध का उत्तर दिया। निर्देशों का दायरा `main.py` कसा गया और फिर से चलाने पर दोनों टूलचेन में 7 में से 7 परीक्षण पास हुए |
| परिनियोजित एजेंट के विरुद्ध ChatKit बैकएंड: स्ट्रीम किया गया उत्तर, रीस्टार्ट के बाद बातचीत फिर से चलाना | के पुराने एक्सटेंशन बिल्ड के साथ ही लाइव चलाएँ। फ्रंटएंड बिल्ड किया गया, ब्राउज़र के ज़रिए चलाया नहीं गया |
| `azd ai agent delete --force` | लाइव चलाएँ; एजेंट और उसके संस्करण हटा दिए गए |
| ऑफ़लाइन परीक्षण (`hosted-agent` 2, `chatkit-server` 4), कंटेनर बिल्ड और `/readiness` प्रोब | परीक्षण और कंटेनर बिल्ड स्थानीय रूप से सफल होते हैं; `/readiness` HTTP 200 लौटाता है और Docker हेल्थ चेक सफल होता है। इन्हें पुल रिक्वेस्ट CI जाँचों के रूप में कॉन्फ़िगर किया गया है; फिर से लिखा गया वर्कफ़्लो अभी GitHub पर नहीं चला है |

**नहीं चलाया गया:** विकल्प B (`deploy.py` अपने रजिस्ट्री में पुश करना और इमेज को रजिस्टर करना),
मैन्युअल GitHub Actions स्मोक जॉब और GitHub-होस्टेड CI कंटेनर बिल्ड।

## समस्या निवारण

### एजेंट जवाब नहीं दे रहा
- सत्यापित करें कि होस्ट किया गया एजेंट Microsoft Foundry में डिप्लॉय और चालू है
- जाँचें कि `HOSTED_AGENT_NAME` आपकी डिप्लॉयमेंट से मेल खाता हो और रिलीज़ संस्करण **सक्रिय हो**

### वेक्टर स्टोर संबंधी त्रुटियाँ
- सुनिश्चित करें कि `VECTOR_STORE_ID` सही ढंग से सेट किया गया है
- सत्यापित करें कि वेक्टर स्टोर में कर्मचारी डेटा मौजूद है

### प्रमाणीकरण संबंधी त्रुटियाँ
- चलाएँ `az login` क्रेडेंशियल रीफ़्रेश करने के लिए
- सुनिश्चित करें कि आपके पास Microsoft Foundry प्रोजेक्ट का ऐक्सेस है

## संसाधन

- [Microsoft Foundry होस्ट किए गए एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit के स्वयं-होस्ट किए गए उदाहरण](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions से Microsoft Foundry एजेंटों का स्मोक टेस्ट करें (ब्लॉग)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service का अवलोकन](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service में प्रॉम्प्ट एजेंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजेंटों के साथ Microsoft Copilot harness का उपयोग करें (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness की घोषणा और होस्ट किए गए एजेंटों की लचीलापन क्षमता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio में Microsoft Copilot harness द्वारा संचालित एजेंट](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot के लिए घोषणात्मक और कस्टम इंजन एजेंटों की तुलना करें](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service के साथ Microsoft Agent Framework का एकीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry में भूमिका-आधारित ऐक्सेस नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## अगले चरण

किसी **समर्पित परीक्षण एजेंट**, को चलाने के लिए `azd ai agent show --output json` आरंभ की गई कॉपी में
और चलाने से पहले नाम की पुष्टि करें `azd ai agent delete --force`. इससे हट जाते हैं **सभी संस्करण**
और एजेंट के सत्र समाप्त हो जाते हैं। कोई भी परीक्षण बातचीत, कर्मचारी-निर्देशिका
वेक्टर स्टोर **और उसकी अलग से अपलोड की गई स्रोत फ़ाइल** हटाएँ, केवल तभी जब आपने उन्हें इस अभ्यास के लिए बनाया हो।
आपने जो भी इमेज बनाई हों, उन्हें हटा दें। कोई समर्पित लैब
रिसोर्स ग्रुप तभी हटाएँ, जब पुष्टि कर लें कि उसमें कोई साझा प्रोजेक्ट, मॉडल या डेटा नहीं है।
स्थानीय सर्वर बंद करें और हटाएँ `chatkit-server/chatkit_onboarding.db` यदि अब आपको उसकी ट्रांसक्रिप्ट की आवश्यकता नहीं है।

आपका एजेंट Microsoft-प्रबंधित इन्फ़्रास्ट्रक्चर पर चलता है। इसे एंटरप्राइज़ प्रोडक्शन में ले जाने के लिए —
यह नियंत्रित करना कि उसका डेटा कहाँ रखा जाता है (डेटा संप्रभुता, निजी नेटवर्किंग, अपना Azure साथ लाना
Cosmos DB / Storage / AI Search) और उसके टूल्स का प्रबंधन करना — आगे पढ़ें
**[पाठ 5: प्रोडक्शन होस्ट किए गए एजेंट](../lesson-5-hosted-agents-production/README.md)**, जो
इनके बीच के महत्वपूर्ण अंतर को समझाता है **Hosted Agents** और **Capability Hosts**.

एजेंट डिप्लॉय हो जाने के बाद, आप इसे यह भी कर सकते हैं [रूटीन के साथ शेड्यूल पर चलाएँ](../lesson-10-routines/README.md)
(पूर्वावलोकन) और [प्रोडक्शन में इसकी निगरानी करें](../lesson-12-production-monitoring/README.md).
स्मोक टेस्ट और मूल्यांकन के ज़रिए बदलावों को नियंत्रित करने, फिर परीक्षित संस्करण को प्रमोट करने के लिए, देखें
[पाठ 13: एजेंटों के लिए CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->