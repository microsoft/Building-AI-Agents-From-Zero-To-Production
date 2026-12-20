# धडा ४: Microsoft Foundry Hosted Agents + ChatKit वापरून एजंट तैनात करणे

या धड्यात टूल्स वापरणारा एजंट Microsoft Foundry वर होस्टेड एजंट म्हणून तैनात करणे आणि त्याच्याशी संवाद साधण्यासाठी ChatKit-आधारित फ्रंटएंड तयार करणे दाखवले आहे.

## आर्किटेक्चर

होस्ट केलेला एजंट हा **एकल `DevOnboardingAgent`** (चालणारा `gpt-5.1`) असा एजंट आहे, जो दोन होस्टेड टूल्स वापरून विकासकांच्या ऑनबोर्डिंगविषयीच्या प्रश्नांची उत्तरे देतो: **File Search** कर्मचारी-निर्देशिका व्हेक्टर स्टोअरवरील टूल आणि **Microsoft Learn MCP** टूल. ChatKit React फ्रंटएंड FastAPI बॅकएंडशी संवाद साधतो, जो Foundry च्या **Responses API**.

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

## पूर्वतयारी

1. **Microsoft Foundry प्रोजेक्ट** होस्टेड एजंट आणि तुम्ही वापरत असलेल्या टूल्सना समर्थन असलेल्या प्रदेशात
   (या अभ्यासक्रमातील उदाहरणासाठी North Central US वापरले आहे; तपासा [सध्याची उपलब्धता](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** प्रमाणीकृत (`az login`)
3. **Azure Developer CLI** (`azd`) शिफारस केलेल्या तैनातीसाठी Microsoft Foundry एक्स्टेंशनसह
4. **Python 3.13** होस्टेड रनटाइमसाठी (ChatKit Python 3.12 लाही समर्थन देते)आणि **Node.js 22.12+** Vite साठी
5. एक `gpt-5.1` तैनाती आणि कर्मचारी-निर्देशिका व्हेक्टर स्टोअर **त्याच प्रोजेक्टमध्ये**. गरज असल्यास वापरा [अभ्यासक्रमातील व्हेक्टर-स्टोअर सेटअप स्क्रिप्ट](../../../setup_vector_store.py) .
6. तैनात करण्यासाठी **Foundry Project Manager** भूमिका आणि एजंटच्या ओळखीसाठी योग्य मॉडेल व टूल प्रवेश आवश्यक आहे. पहा [होस्टेड एजंटच्या परवानग्या](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## जलद सुरुवात

> **होस्टेड एजंट का??** प्रॉम्प्ट एजंट Foundry ला मॉडेल, सूचना
> आणि समर्थित टूल्सची संरचना चालवू देतो; होस्टेड एजंट तुमचा स्वतःचा कोड आणि फ्रेमवर्क चालवतो.
> या अभ्यासक्रमात Microsoft Agent Framework ऑर्केस्ट्रेशन, अवलंबित्वे आणि भविष्यातील हस्तांतरणांवरील नियंत्रण
> स्वतःकडे ठेवले जाते, तर होस्टिंगचे व्यवस्थापन Foundry करते.
> खालील तैनातीची सुरुवात एकाच टूलचा वापर करणाऱ्या ऑनबोर्डिंग एजंटपासून होते; धडे २–३ मधील संपूर्ण मल्टी-एजंट
> वर्कफ्लोपासून नाही.
> पुन्हा पाहा [धडा १ मधील एजंटचा प्रकार निवडणे](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> तुमच्या स्वतःच्या परिस्थितीसाठी रनटाइम निवडण्यापूर्वी.

### १. पर्यावरणीय चल सेट करा

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### २. होस्टेड एजंट तैनात करा

**पर्याय A: सोर्स तैनात करा `azd` (शिफारस केलेले; Docker किंवा रजिस्ट्रीची आवश्यकता नाही).** येथून सुरुवात करा
`lesson-4-agentdeployment`. मॅनिफेस्टमध्ये विद्यमान प्रोजेक्ट आणि मॉडेल वापरले आहे; हा नमुना चालवण्यासाठी
नवीन प्रोजेक्ट तयार करू नका. वापरताना `azd` 1.40.2 आणि `azure.ai.agents` 1.3.1
एक्स्टेंशनसह, नॉन-इंटरॅक्टिव्ह Python स्कॅफोल्डचे डीफॉल्ट कोड तैनाती असते. येथे टेम्पलेटमध्ये ते
आधीच निवडलेले आहे: `codeConfiguration` Python 3.13 निर्दिष्ट करते आणि `main.py`. `azd deploy` अपलोड करते
रिमोट बिल्डसाठी सोर्स; ते लगतची Dockerfile **बिल्ड** करत नाही. सेवेची
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) व्हर्च्युअल एन्व्हायर्नमेंट, `.env` फाइल्स आणि
इतर स्थानिक आर्टिफॅक्ट्स अपलोडमधून वगळते. तैनाती आणि आवाहनांवर शुल्क लागू होऊ शकते.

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

यासाठी नवीन लक्ष्य निर्देशिका वापरा `init`; नंतरच्या `azd` कमांड चालवा आणि एजंटमधील बदल त्या
इनिशियलाइझ केलेल्या प्रतीत करा. प्रोजेक्टचा **रिसोर्स आयडी** यासाठी वापरा `--project-id`, त्याचा HTTPS API एंडपॉइंट नव्हे.
तैनाती यातून वाचते `azd` पर्यावरण, **नाही** तुमचा धडा `.env`. Foundry हे इंजेक्ट करते `FOUNDRY_PROJECT_ENDPOINT`;
मॅनिफेस्ट मॉडेल आणि व्हेक्टर-स्टोअरची मूल्ये पुरवतो. तुमच्या आवृत्तीची स्थिती
**active**, अशी नोंद होईपर्यंत थांबा, नंतर सेट करा `HOSTED_AGENT_NAME` धड्यातील `.env` याला **तैनात केलेल्या एजंटचे नाव**
यातून `show`. दुसऱ्याच्या एजंटचे नाव पुन्हा वापरल्यास त्याच्या एजंटची आवृत्ती तयार होईल.
एंडपॉइंट, सेशन फाइल्स आणि लॉग तपासण्यासाठी पहा [तैनात केलेला होस्टेड एजंट चालवा
एजंट](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
पहा [Agent Framework सह होस्टिंग](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**पर्याय B: तुमचा स्वतःचा Linux कंटेनर नोंदणी करा.** विद्यमान रजिस्ट्री वापरा. तुम्हाला पुश प्रवेश हवा
आणि Foundry प्रोजेक्टच्या व्यवस्थापित ओळखीला **AcrPull** (किंवा **Container Registry Repository
Reader** ABAC-सक्षम रजिस्ट्रीवर). पहा [कंटेनरच्या आवश्यकता आणि परवानग्या](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
सेट करा `IMAGE_URI` धड्यातील `.env` रजिस्ट्री लॉगिन सर्व्हर, रिपॉझिटरी आणि एक अद्वितीय टॅगसाठी.
यातून `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry प्रत्येक नोंदणीकृत आवृत्तीची आपोआप तरतूद करते. पर्यायी [रजिस्ट्री Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
फक्त ACR आणि रिसोर्स ग्रुप तयार करते; ते Foundry कॉन्फिगर करत नाही किंवा रजिस्ट्रीच्या भूमिका नियुक्त करत नाही.

### ३. ChatKit बॅकएंड सुरू करा

एका **रिपॉझिटरीच्या रूटमधील नवीन टर्मिनलमध्ये**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

सर्व्हर लोड करतो `../.env`. स्थानिक तयारी तपासण्यासाठी भेट द्या `http://127.0.0.1:8001/health` Foundry ला कॉल न करता
संदेश पाठवल्यावर ते तुमची विकासक ओळख आणि नामनिर्दिष्ट एजंटची डीफॉल्ट रिलीज वापरते
ChatKit स्वतःचा स्थानिक SQLite ट्रान्सक्रिप्ट ठेवते आणि प्रत्येक टर्नसोबत अलीकडील संदेश पाठवते.
प्रत्येक टर्नसोबत.

### ४. ChatKit फ्रंटएंड सुरू करा

दुसऱ्या **रिपॉझिटरीच्या रूटमधील नवीन टर्मिनलमध्ये**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

उघडा `http://localhost:3000`. Vite प्रॉक्सी करते `/chatkit` याकडे `127.0.0.1:8001`; तुम्ही
बॅकएंड पोर्ट बदलल्यास, Vite सुरू करताना सेट करा `BACKEND_URL` . दोन्ही सर्व्हर हे **एकाच वापरकर्त्यासाठीचे स्थानिक डेमो आहेत**.
बॅकएंड फक्त `/chatkit` अचूक ब्राउझर ओरिजिनकडून आलेल्या विनंत्या स्वीकारतो
`http://localhost:3000` असलेल्या `application/json` कंटेंट टाइपसह. Origin नसलेल्या,
`null`किंवा वेगळ्या Origin असलेल्या विनंत्या नाकारल्या जातात; Origin नसलेल्या कमांड-लाइन API कॉल्ससह.
ब्राउझरच्या या विनंती तपासण्या प्रमाणीकरण नाहीत.
प्रॉक्सी किंवा बॅकएंड इतर वापरकर्त्यांसाठी उघडे करू नका. प्रॉडक्शनसाठी प्रमाणीकरण, वापरकर्त्यानुसार
स्टोअर संदर्भ, त्याच ओरिजिनचा `/chatkit` रूट आणि नोंदणीकृत सार्वजनिक `VITE_CHATKIT_API_DOMAIN_KEY`
फ्रंटएंड बिल्डच्या वेळी आवश्यक आहे. ब्राउझरला OpenAI ChatKit CDN चा प्रवेशही हवा.

### ५. अॅप्लिकेशनची चाचणी करा

उघडा `http://localhost:3000` तुमच्या ब्राउझरमध्ये आणि हे प्रश्न वापरून पाहा:

**कर्मचारी शोध:**
- "मी येथे नवीन आहे! Microsoft मध्ये कोणी काम केले आहे का?"
- "Azure Functions चा अनुभव कोणाला आहे?"

**शिकण्याची साधने:**
- "Kubernetes साठी शिकण्याचा मार्ग तयार करा"
- "क्लाउड आर्किटेक्चरसाठी मी कोणती प्रमाणपत्रे घ्यावीत?"

**कोडिंगसाठी मदत:**
- "CosmosDB शी कनेक्ट होण्यासाठी Python कोड लिहिण्यास मदत करा"
- "Azure Function कसे तयार करायचे ते दाखवा"

**दोन टूल्सचा समावेश असलेले प्रश्न:**
- "मी क्लाउड इंजिनिअर म्हणून सुरुवात करत आहे. मी कोणाशी संपर्क साधावा आणि काय शिकावे?"

## प्रोजेक्टची रचना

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

## एजंट आणि त्याची टूल्स

होस्ट केलेला एजंट हा **एकल एजंट** (`DevOnboardingAgent`आहे, ज्याची व्याख्या `hosted-agent/main.py`) मध्ये केली आहे आणि तो ऑनबोर्डिंगच्या तीन क्षेत्रांमध्ये काम करतो. वेगवेगळे सब-एजंट ऑर्केस्ट्रेट करण्याऐवजी, तो प्रत्येक क्षमता टूल म्हणून उपलब्ध करतो (किंवा थेट मॉडेलवर अवलंबून असतो):

| क्षमता | ती कशी हाताळली जाते | टूल |
|-----------|------------------|------|
| **कर्मचारी शोध आणि संपर्क** | कर्मचारी-निर्देशिका व्हेक्टर स्टोअरवरील Foundry होस्टेड File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **शिक्षण आणि प्रशिक्षण** | Microsoft Learn MCP सर्व्हर (होस्टेड MCP टूल) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **कोडिंगसाठी सहाय्य** | याद्वारे हाताळले जाते `gpt-5.1` थेट मॉडेल — बाह्य टूल नाही | — |

एजंट तयार केला आहे `Agent(client=client, ...)` आणि पोर्ट 8088 वर सेवा दिली जाते
`ResponsesHostServer(agent).run()`. होस्ट अॅडॅप्टर Responses इतिहास हाताळतो; अंतर्गत मॉडेल
क्लायंट डुप्लिकेट ट्रान्सक्रिप्टही साठवत नाही.

> **डिझाइनविषयक नोंद.** या धड्याच्या आधीच्या मसुद्यांमध्ये वापरले होते `HandoffBuilder` मल्टी-एजंट वर्कफ्लो (ट्रायेज → विशेषज्ञ). प्रकाशित एजंट हा एकल, टूल वापरणारा एजंट आहे; ऑनबोर्डिंगसारख्या प्रश्नोत्तरांसाठी तो तैनात करणे आणि समजून घेणे सोपे आहे. मल्टी-एजंट ऑर्केस्ट्रेशन आणि हस्तांतरणांच्या उदाहरणासाठी धडा २ आणि धडा ३ पहा.

## होस्टेड एजंटची प्राथमिक चाचणी (CI गेट)

होस्टेड एजंट यशस्वीरीत्या तैनात केल्याने फक्त कंट्रोल प्लेनने
व्याख्या स्वीकारली हे सिद्ध होते — ते **हे** सिद्ध
करत नाही की एजंट प्रत्यक्षात उत्तरे देतो. अवलंबित्वाचा अभाव, चुकीचे मॉडेल रूटिंग किंवा कालबाह्य कनेक्शनमुळे एजंट सक्रिय दिसत असूनही प्रतिसाद न देणारा राहू शकतो.

या धड्यात एक हलकी **प्राथमिक चाचणी** समाविष्ट आहे; ती तैनातीनंतरचा जलद आणि कमी खर्चाचा
गेट म्हणून काम करते. ती [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action वापरून एजंटच्या Foundry **Responses** एंडपॉइंटला प्रॉम्प्ट POST करते
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
आणि परत आलेल्या मजकुरावर पडताळणी करते. तैनातीतील बिघाड, प्रमाणीकरणातील प्रतिगमन,
सिस्टम-प्रॉम्प्टमधील बदल आणि थ्रेडिंगमधील बिघाड ती काही सेकंदांत शोधते.

> प्राथमिक चाचण्या **नाहीत** धडा ३ मधील संपूर्ण मूल्यमापनांचा पर्याय
> [धडा ३](../lesson-3-agent-evals/README.md) — त्या पूरक आहेत. प्राथमिक चाचण्या याचे
> उत्तर देतात *"एजंट उपलब्ध आहे का, प्रतिसाद देतो का आणि प्रॉम्प्टच्या मूलभूत अपेक्षांचे पालन करतो का?"*;
> मूल्यमापने उत्तर देतात *"प्रतिसाद किती चांगला आहे?"*. प्रत्येक तैनातीवर कमी खर्चाचा गेट चालवा.

### कशाची चाचणी होते

कॅटलॉग येथे आहे [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
आणि एजंटच्या तीन क्षेत्रांसह प्रॉम्प्टचे पालन व मल्टी-टर्न थ्रेडिंगची चाचणी करतो:

| चाचणी | काय पडताळले जाते |
|------|------------------|
| `reachability` | एजंट कार्यक्षेत्राशी संबंधित, रिकामा नसलेला मजकूर देतो |
| `employee-search` | File Search क्षेत्राकडून व्यवस्थित `200` (उत्तर मिळते; ते डेटावर अवलंबून असते) |
| `learning-path` | शिक्षण क्षेत्र विषयाचा उल्लेख करून मार्गासारखे उत्तर देते |
| `coding-assistance` | कोडिंग क्षेत्र Python कोडच्या स्वरूपातील उत्तर देते |
| `prompt-adherence-offtopic` | उत्तरात केकच्या विशिष्ट पाककृतींच्या संज्ञा नसतात; हा गुणवत्ता मूल्यमापन नसून एक पर्यायी संकेत आहे |
| `threading-turn-1/2` | संभाषणाची स्थिती टर्नदरम्यान याद्वारे कायम ठेवली जाते `previous_response_id` |

### CI मध्ये चालवा

ही [Foundry अभ्यासक्रम प्रमाणीकरण वर्कफ्लो](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure
खात्याशिवाय Python वर्तन, फ्रंटएंड बिल्ड, तैनाती पॅकेजिंग आणि दस्तऐवजीकरण तपासते. पहा [नमुन्यांचे प्रमाणीकरण](../README.md#validate-the-samples) स्थानिक कमांडसाठी.
Azure-संलग्न प्राथमिक चाचणी वेगळी आहे: Actions मध्ये निवडा **Foundry अभ्यासक्रम प्रमाणीकरण → Run
वर्कफ्लो** वर `main`, निवडा `hosted` आणि विद्यमान एजंटकडे निर्देशित करा. यात शुल्क लागू होणारे प्रॉम्प्ट पाठवले जातात;
यातून रिसोर्स तैनात होत नाहीत.

या रिपॉझिटरीचे कॉन्फिगर करा **चल** आणि **सीक्रेट्स** प्राथमिक चाचणी जॉबसाठी:

| प्रकार | नाव | मूल्य |
|------|------|-------|
| चल | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| चल | `HOSTED_AGENT_NAME` | तैनात केलेल्या एजंटचे नाव (उदा. `dev-onboarding` — ते तुमच्या तैनातीशी जुळले पाहिजे) |
| सीक्रेट | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | यासाठी OIDC फेडरेटेड ओळख `azure/login` |

रनरच्या ओळखीला **Foundry User** भूमिका **Foundry प्रोजेक्टच्या व्याप्तीवर** या
नमुन्याच्या Responses आणि संभाषण ऑपरेशन्ससाठी आवश्यक आहे. या भूमिकेला पूर्वी **Azure AI User**;
असे म्हणत; तिचा role ID बदललेला नाही. नावबदलाच्या संक्रमणादरम्यान role ID वापरा:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### स्थानिक पातळीवर चालवा

पुश करण्यापूर्वी हाच कॅटलॉग चालवू शकता. यासाठी मर्यादित डेटा-प्लेन टोकन मिळवा
`https://ai.azure.com/` आणि रनरला तुमच्या तैनातीचा निर्देश द्या:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

एक्झिट कोड: `0` सर्व उत्तीर्ण, `1` एखादी पडताळणी अयशस्वी, `2` रनरमध्ये त्रुटी (चुकीचा कॅटलॉग / टोकन).

## कशाचे प्रमाणीकरण केले आहे

१० डिसेंबर २०२६ रोजी एका तात्पुरत्या Microsoft Foundry प्रोजेक्टवर तपासले; त्यात `gpt-5.1` तैनाती होती.

| पायरी | निकाल |
|------|--------|
| `setup_vector_store.py` इंडेक्सिंग पूर्ण होईपर्यंत थांबते, त्यानंतर एजंट कर्मचारी-निर्देशिकेविषयीच्या प्रश्नांची उत्तरे देतो | प्रत्यक्ष चालवा |
| होस्टेड एजंट स्थानिक पातळीवर चालवला: संदर्भाधारित निर्देशिका उत्तर आणि कोडिंग उत्तर | प्रत्यक्ष चालवा |
| पर्याय A सोर्स तैनाती, `show`, `doctor`, एका सेशनमध्ये दोन आवाहने; पहिल्या टर्नची आठवण ठेवतात | याच्या आधीच्या बिल्डसह प्रत्यक्ष चालवा `azure.ai.agents` एक्स्टेंशन (beta.22) आणि पुन्हा `azd` 1.40.2 आणि `azure.ai.agents` 1.3.1 |
| मधील प्राथमिक चाचणी प्रकरणे `hosted-agent/tests/smoke-tests.json` तैनात केलेल्या एजंटविरुद्ध | पहिल्या रनमध्ये ७ पैकी ६ चाचण्या उत्तीर्ण झाल्या, कारण एजंटने विषयाबाहेरील विनंतीला उत्तर दिले. मधील कार्यक्षेत्राच्या सूचना `main.py` अधिक काटेकोर केल्या आणि पुन्हा चालवल्यावर दोन्ही टूलचेनवर ७ पैकी ७ चाचण्या उत्तीर्ण झाल्या |
| तैनात केलेल्या एजंटविरुद्ध ChatKit बॅकएंड: प्रवाहित उत्तर, रीस्टार्टनंतर संभाषण पुन्हा दाखवणे | फक्त आधीच्या एक्स्टेंशन बिल्डसह लाइव्ह चालवा. फ्रंटएंड बिल्ड केला होता; ब्राउझरद्वारे वापरून पाहिला नव्हता |
| `azd ai agent delete --force` | लाइव्ह चालवा; एजंट आणि त्याच्या आवृत्त्या काढून टाकल्या होत्या |
| ऑफलाइन चाचण्या (`hosted-agent` 2, `chatkit-server` 4), कंटेनर बिल्ड आणि `/readiness` प्रोब | चाचण्या आणि कंटेनर बिल्ड स्थानिक पातळीवर यशस्वी होतात; `/readiness` HTTP 200 परत करतो आणि Docker हेल्थ चेक यशस्वी होतो. हे पुल-रिक्वेस्ट CI चेक म्हणून कॉन्फिगर केले आहेत; पुन्हा लिहिलेला वर्कफ्लो अद्याप GitHub वर चालवलेला नाही |

**चालवलेले नाही:** पर्याय B (`deploy.py` स्वतःच्या रजिस्ट्रीमध्ये पुश करणे आणि इमेजची नोंदणी करणे),
मॅन्युअल GitHub Actions स्मोक जॉब आणि GitHub-होस्टेड CI कंटेनर बिल्ड.

## समस्यानिवारण

### एजंट प्रतिसाद देत नाही
- होस्ट केलेला एजंट Microsoft Foundry मध्ये तैनात असून चालू आहे याची खात्री करा
- तपासा की `HOSTED_AGENT_NAME` तुमच्या तैनातीशी जुळते आणि रिलीज आवृत्ती **सक्रिय आहे**

### व्हेक्टर स्टोअरमधील त्रुटी
- खात्री करा की `VECTOR_STORE_ID` योग्यरीत्या सेट केले आहे
- व्हेक्टर स्टोअरमध्ये कर्मचारी डेटा आहे याची खात्री करा

### प्रमाणीकरणातील त्रुटी
- चालवा `az login` प्रमाणपत्रे रिफ्रेश करण्यासाठी
- तुम्हाला Microsoft Foundry प्रोजेक्टमध्ये प्रवेश आहे याची खात्री करा

## संसाधने

- [Microsoft Foundry होस्ट केलेले एजंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit स्वयं-होस्ट केलेली उदाहरणे](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions सह Microsoft Foundry एजंट्सची स्मोक टेस्ट करा (ब्लॉग)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service चा आढावा](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service मधील प्रॉम्प्ट एजंट्स](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [प्रॉम्प्ट एजंट्ससह Microsoft Copilot harness वापरा (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ची घोषणा आणि होस्ट केलेल्या एजंट्सची लवचिकता](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मधील Microsoft Copilot harness द्वारे समर्थित एजंट्स](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot साठी घोषणात्मक आणि कस्टम इंजिन एजंट्सची तुलना करा](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service सह Microsoft Agent Framework चे एकत्रीकरण](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry मधील भूमिका-आधारित प्रवेश नियंत्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## पुढील पायऱ्या

एखाद्या **समर्पित चाचणी एजंटसाठी**, चालवा `azd ai agent show --output json` आरंभ केलेल्या कॉपीमध्ये
चालवण्यापूर्वी नावाची पुष्टी करा `azd ai agent delete --force`. यामुळे हटवले जातात **सर्व आवृत्त्या**
आणि एजंटची सत्रे संपुष्टात येतात. कोणतीही चाचणी संभाषणे, कर्मचारी-निर्देशिका
व्हेक्टर स्टोअर **आणि स्वतंत्रपणे अपलोड केलेली त्याची स्रोत फाइल** फक्त या सरावासाठी तयार केली असल्यासच.
तुम्ही तयार केलेल्या कोणत्याही इमेजेस काढून टाका. समर्पित लॅब
रिसोर्स ग्रुपमध्ये सामायिक प्रोजेक्ट्स, मॉडेल्स किंवा डेटा नाही याची खात्री केल्यानंतरच तो हटवा. थांबवा
स्थानिक सर्व्हर्स आणि हटवा `chatkit-server/chatkit_onboarding.db` त्याची ट्रान्सक्रिप्ट आता आवश्यक नसल्यास.

तुमचा एजंट Microsoft-व्यवस्थापित इन्फ्रास्ट्रक्चरवर चालतो. एंटरप्राइझ प्रॉडक्शनमध्ये नेण्यासाठी —
त्याचा डेटा कुठे राहतो हे नियंत्रित करणे (डेटा सार्वभौमत्व, खाजगी नेटवर्किंग, स्वतःचे Azure वापरणे
Cosmos DB / Storage / AI Search) आणि त्याच्या टूल्सचे प्रशासन — पुढे सुरू ठेवा
**[धडा 5: प्रॉडक्शन होस्ट केलेले एजंट्स](../lesson-5-hosted-agents-production/README.md)**, जो
यांतील महत्त्वाचा फरक स्पष्ट करतो **होस्ट केलेले एजंट्स** आणि **Capability Hosts**.

एजंट तैनात झाल्यानंतर, तुम्ही हे देखील करू शकता [रूटीनसह नियोजित वेळापत्रकावर चालवणे](../lesson-10-routines/README.md)
(पूर्वावलोकन) आणि [प्रॉडक्शनमध्ये त्याचे निरीक्षण करणे](../lesson-12-production-monitoring/README.md).
स्मोक टेस्ट्स आणि मूल्यांकनांसह बदलांना मंजुरी देण्यासाठी, आणि नंतर चाचणी केलेली आवृत्ती पुढे नेण्यासाठी, पहा
[धडा 13: एजंट्ससाठी CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->