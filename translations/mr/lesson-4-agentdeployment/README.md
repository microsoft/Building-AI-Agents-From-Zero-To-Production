# पाठ 4: Microsoft Foundry Hosted Agents + ChatKit सह एजंट डिप्लॉयमेंट

या पाठात टूल्स वापरणारा एजंट Microsoft Foundry वर होस्टेड एजंट म्हणून डिप्लॉय कसा करायचा आणि त्याच्याशी संवाद साधण्यासाठी ChatKit-आधारित फ्रंटएंड कसा तयार करायचा हे दाखवले आहे.

## आर्किटेक्चर

होस्टेड एजंट हा एक **एकमेव `DevOnboardingAgent`** (यावर चालणारा `gpt-5.1`) आहे, जो दोन होस्टेड टूल्स वापरून डेव्हलपर ऑनबोर्डिंगच्या प्रश्नांची उत्तरे देतो: कर्मचारी निर्देशिकेच्या व्हेक्टर स्टोअरवरील **File Search** टूल आणि **Microsoft Learn MCP** टूल. ChatKit React फ्रंटएंड FastAPI बॅकएंडशी संवाद साधतो, जो Foundry च्या **Responses API द्वारे एजंटला कॉल करतो**.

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

## पूर्वअटी

1. **Microsoft Foundry प्रोजेक्ट** होस्टेड एजंट आणि तुम्ही वापरत असलेल्या टूल्सना सपोर्ट करणाऱ्या प्रदेशात
   (या कोर्समध्ये North Central US हे उदाहरण आहे; तपासा [सध्याची उपलब्धता](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** प्रमाणित केलेले (`az login`)
3. **Azure Developer CLI** (`azd`) शिफारस केलेल्या डिप्लॉयमेंटसाठी Microsoft Foundry एक्स्टेंशनसह
4. **Python 3.13** होस्टेड रनटाइमसाठी (ChatKit Python 3.12 लाही सपोर्ट करते), आणि **Node.js 22.12+** Vite साठी
5. एक `gpt-5.1` डिप्लॉयमेंट आणि कर्मचारी निर्देशिकेचे व्हेक्टर स्टोअर **एकाच प्रोजेक्टमध्ये**. गरज असल्यास [कोर्सची व्हेक्टर स्टोअर सेटअप स्क्रिप्ट](../../../setup_vector_store.py) वापरा.
6. डिप्लॉय करण्यासाठी **Foundry Project Manager** भूमिका आणि एजंटच्या आयडेंटिटीसाठी योग्य मॉडेल व टूल अॅक्सेस. पहा [होस्टेड एजंटच्या परवानग्या](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## द्रुत सुरुवात

> **होस्टेड एजंट का?** प्रॉम्प्ट एजंटमुळे Foundry मॉडेल, सूचना
> आणि समर्थित टूल्सचे कॉन्फिगरेशन चालवते; होस्टेड एजंट तुमचा स्वतःचा कोड आणि फ्रेमवर्क चालवतो.
> Foundry होस्टिंग व्यवस्थापित करत असताना या कोर्समध्ये Microsoft Agent Framework ऑर्केस्ट्रेशन, डिपेंडन्सी आणि भविष्यातील
> हँडऑफ्सचे नियंत्रण आपल्याकडे राहते.
> खालील डिप्लॉयमेंटची सुरुवात टूल्स वापरणाऱ्या एकाच ऑनबोर्डिंग एजंटपासून होते; पाठ 2–3 मधील संपूर्ण मल्टी-एजंट
> वर्कफ्लोपासून नाही.
> तुमच्या स्वतःच्या वापरासाठी रनटाइम निवडण्यापूर्वी [पाठ 1 मधील एजंटचा प्रकार निवडणे](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> पुन्हा वाचा.

### 1. एन्व्हायर्नमेंट व्हेरिएबल्स सेट करा

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. होस्टेड एजंट डिप्लॉय करा

**पर्याय A: यासह सोर्स डिप्लॉय करा `azd` (शिफारस केलेला; Docker किंवा रजिस्ट्री आवश्यक नाही).** येथे सुरुवात करा
`lesson-4-agentdeployment`. मॅनिफेस्ट विद्यमान प्रोजेक्ट आणि मॉडेल वापरतो;
फक्त हा नमुना चालवण्यासाठी नवीन प्रोजेक्ट तयार करू नका. `azd` 1.40.2 आणि `azure.ai.agents` 1.3.1
एक्स्टेंशनसह, नॉन-इंटरॅक्टिव्ह Python स्कॅफोल्ड डीफॉल्टने कोड डिप्लॉयमेंट वापरतो. येथे टेम्पलेटने
तो आधीच निवडला आहे: `codeConfiguration` Python 3.13 निर्दिष्ट करते आणि `main.py`. `azd deploy` अपलोड करते
रिमोट बिल्डसाठी सोर्स; ते शेजारील Dockerfile बिल्ड **करत नाही** . सर्व्हिसची
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) अपलोडमधून व्हर्च्युअल एन्व्हायर्नमेंट, `.env` फाइल्स आणि
इतर स्थानिक आर्टिफॅक्ट्स वगळते. डिप्लॉयमेंट आणि इनव्होकेशनसाठी शुल्क लागू शकते.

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

यासाठी नवीन टार्गेट डिरेक्टरी वापरा `init`; पुढील `azd` कमांड्स आणि एजंटमधील बदल त्या
इनिशियलाइझ केलेल्या प्रतीत करा. यासाठी प्रोजेक्टचा **रिसोर्स ID** वापरा `--project-id`, त्याचा HTTPS API एंडपॉइंट नव्हे.
डिप्लॉयमेंट `azd` एन्व्हायर्नमेंट वाचते, **नव्हे** तुमच्या पाठातील `.env`. Foundry इंजेक्ट करते `FOUNDRY_PROJECT_ENDPOINT`;
मॅनिफेस्ट मॉडेल आणि व्हेक्टर स्टोअरची मूल्ये पुरवतो. तुमच्या व्हर्जनची स्थिती
**सक्रिय**, दिसेपर्यंत थांबा, नंतर पाठातील `HOSTED_AGENT_NAME` मध्ये `.env` येथून मिळालेले **डिप्लॉय केलेल्या एजंटचे नाव**
सेट करा `show`. दुसऱ्याच्या एजंटचे नाव पुन्हा वापरल्यास त्यांच्या एजंटची नवीन आवृत्ती तयार होईल.
एंडपॉइंट, सेशन फाइल्स आणि लॉग तपासण्यासाठी पहा [डिप्लॉय केलेला होस्टेड
एजंट चालवणे](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
पहा [Agent Framework सह होस्टिंग](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**पर्याय B: स्वतःचा Linux कंटेनर नोंदवा.** विद्यमान रजिस्ट्री वापरा. तुम्हाला पुश अॅक्सेस आवश्यक आहे
आणि Foundry प्रोजेक्टच्या मॅनेज्ड आयडेंटिटीला **AcrPull** (किंवा **Container Registry Repository
Reader** ABAC-सक्षम रजिस्ट्रीवर आवश्यक आहे). पहा [कंटेनरच्या आवश्यकता आणि परवानग्या](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
सेट करा `IMAGE_URI` पाठातील `.env` मध्ये रजिस्ट्री लॉगिन सर्व्हर, रिपॉझिटरी आणि एक अद्वितीय टॅग.
येथून `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry प्रत्येक नोंदणीकृत आवृत्ती आपोआप तयार करते. पर्यायी [रजिस्ट्री Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
फक्त ACR आणि रिसोर्स ग्रुप तयार करते; ते Foundry कॉन्फिगर करत नाही किंवा रजिस्ट्री भूमिका नियुक्त करत नाही.

### 3. ChatKit बॅकएंड सुरू करा

रिपॉझिटरीच्या रूटवरील **नवीन टर्मिनलमध्ये**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

सर्व्हर लोड करतो `../.env`. येथे भेट द्या `http://127.0.0.1:8001/health` स्थानिक तयारी तपासण्यासाठी
Foundry ला कॉल न करता. तुम्ही संदेश पाठवता तेव्हा ते तुमची डेव्हलपर आयडेंटिटी आणि नाव दिलेल्या एजंटचे डीफॉल्ट रिलीज वापरते.
ChatKit स्वतःचा स्थानिक SQLite संवाद इतिहास ठेवते आणि अलीकडील संदेश
प्रत्येक टर्नसोबत पाठवते.

### 4. ChatKit फ्रंटएंड सुरू करा

रिपॉझिटरीच्या रूटवरील आणखी एका **नवीन टर्मिनलमध्ये**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

उघडा `http://localhost:3000`. Vite प्रॉक्सी करते `/chatkit` याकडे `127.0.0.1:8001`; तुम्ही
बॅकएंड पोर्ट बदलल्यास, सेट करा `BACKEND_URL` Vite सुरू करताना. दोन्ही सर्व्हर **एकल-वापरकर्त्यासाठी स्थानिक डेमो आहेत**.
प्रॉक्सी किंवा बॅकएंड इतर वापरकर्त्यांसाठी खुले करू नका. प्रोडक्शनसाठी प्रमाणीकरण, वापरकर्ता-विशिष्ट
स्टोअर संदर्भ, एकाच ओरिजिनचा `/chatkit` रूट आणि नोंदणीकृत सार्वजनिक `VITE_CHATKIT_API_DOMAIN_KEY`
फ्रंटएंड बिल्डच्या वेळी आवश्यक असते. ब्राउझरलाही OpenAI ChatKit CDN चा अॅक्सेस आवश्यक आहे.

### 5. अॅप्लिकेशनची चाचणी करा

उघडा `http://localhost:3000` तुमच्या ब्राउझरमध्ये आणि या क्वेरी वापरून पहा:

**कर्मचारी शोध:**
- "मी इथे नवीन आहे! कोणी Microsoft मध्ये काम केले आहे का?"
- "Azure Functions चा अनुभव कोणाला आहे?"

**शिक्षण संसाधने:**
- "Kubernetes साठी शिक्षण मार्ग तयार करा"
- "क्लाउड आर्किटेक्चरसाठी मी कोणती प्रमाणपत्रे मिळवावीत?"

**कोडिंग मदत:**
- "CosmosDB शी कनेक्ट होण्यासाठी Python कोड लिहायला मला मदत करा"
- "Azure Function कसे तयार करायचे ते दाखवा"

**दोन टूल्स व्यापणारे प्रश्न:**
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

होस्टेड एजंट हा **एकच एजंट आहे** (`DevOnboardingAgent`, यात परिभाषित केलेला `hosted-agent/main.py`) जो ऑनबोर्डिंगची तीन क्षेत्रे हाताळतो. वेगळे सब-एजंट ऑर्केस्ट्रेट करण्याऐवजी, तो प्रत्येक क्षमता टूल म्हणून उपलब्ध करतो (किंवा थेट मॉडेलवर अवलंबून असतो):

| क्षमता | कशी हाताळली जाते | टूल |
|-----------|------------------|------|
| **कर्मचारी शोध आणि संपर्क** | कर्मचारी निर्देशिकेच्या व्हेक्टर स्टोअरवरील Foundry होस्टेड File Search | `client.get_file_search_tool(vector_store_ids=[...])` |
| **शिक्षण आणि प्रशिक्षण** | Microsoft Learn MCP सर्व्हर (होस्टेड MCP टूल) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **कोडिंग सहाय्य** | याद्वारे हाताळले जाते `gpt-5.1` मॉडेल थेट — बाह्य टूल नाही | — |

एजंट तयार केला जातो `Agent(client=client, ...)` यासह आणि पोर्ट 8088 वर सर्व्ह केला जातो
`ResponsesHostServer(agent).run()`यासह. होस्ट अडॅप्टर Responses इतिहास हाताळतो; आतील मॉडेल
क्लायंट त्याच संवादाची प्रत पुन्हा साठवत नाही.

> **डिझाइन टीप.** या पाठाच्या आधीच्या मसुद्यांमध्ये `HandoffBuilder` मल्टी-एजंट वर्कफ्लो वापरला होता (वर्गीकरण → विशेषज्ञ). वितरित केलेला एजंट टूल्स वापरणारा एकच एजंट आहे, जो ऑनबोर्डिंग-शैलीतील प्रश्नोत्तरांसाठी डिप्लॉय करणे आणि समजून घेणे सोपे आहे. मल्टी-एजंट ऑर्केस्ट्रेशन आणि हँडऑफ्सच्या उदाहरणासाठी पाठ 2 आणि पाठ 3 पहा.

## होस्टेड एजंटची स्मोक चाचणी (CI गेट)

होस्टेड एजंटचे डिप्लॉयमेंट "यशस्वी" झाले याचा अर्थ केवळ कंट्रोल प्लेनने
परिभाषा स्वीकारली असा होतो — त्यावरून एजंट प्रत्यक्षात उत्तरे देतो हे **सिद्ध होत नाही** . एखादी डिपेंडन्सी नसणे,
चुकीचे मॉडेल रूटिंग किंवा कालबाह्य कनेक्शन यामुळे एजंटची स्थिती हिरवी असली तरी तो प्रतिसाद देणार नाही.

या पाठात एक हलकी **स्मोक चाचणी** दिली आहे, जी डिप्लॉयमेंटनंतर जलद आणि कमी खर्चाची
तपासणी म्हणून काम करते. ती [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action वापरून एजंटच्या Foundry **Responses** एंडपॉइंटला प्रॉम्प्ट POST करते
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
आणि परत आलेला मजकूर तपासते. ती बिघडलेली डिप्लॉयमेंट्स, प्रमाणीकरणातील नव्या त्रुटी,
सिस्टम प्रॉम्प्टमधील बदल आणि थ्रेडिंगमधील बिघाड काही सेकंदांत शोधते.

> स्मोक चाचण्या **पर्याय नाहीत** यातील संपूर्ण मूल्यमापनांना
> [पाठ 3](../lesson-3-agent-evals/README.md) — त्या त्यांना पूरक आहेत. स्मोक चाचण्या
> उत्तर देतात *"एजंटपर्यंत पोहोचता येते का, तो प्रतिसाद देतो का आणि मूलभूत प्रॉम्प्ट अपेक्षा पाळतो का?"*;
> मूल्यमापने उत्तर देतात *"प्रतिसाद किती चांगला आहे?"*. प्रत्येक डिप्लॉयमेंटवर ही कमी खर्चाची तपासणी चालवा.

### काय तपासले जाते

कॅटलॉग येथे आहे [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
आणि तो एजंटची तीन क्षेत्रे तसेच प्रॉम्प्टचे पालन आणि मल्टी-टर्न थ्रेडिंग तपासतो:

| चाचणी | काय पडताळते |
|------|------------------|
| `reachability` | एजंट रिकामा नसलेला, विषयाला धरून मजकूर प्रतिसादात देतो |
| `employee-search` | फाइल शोध क्षेत्र योग्य `200` (प्रतिसाद डेटावर अवलंबून असतो) |
| `learning-path` | शिक्षण क्षेत्र विषयाचा उल्लेख करून मार्गदर्शक स्वरूपाचे उत्तर देते |
| `coding-assistance` | कोडिंग क्षेत्र कोडच्या स्वरूपात Python उत्तर देते |
| `prompt-adherence-offtopic` | प्रतिसादात केक रेसिपीशी संबंधित विशिष्ट शब्द टाळले जातात; हा एक पर्यायी संकेत आहे, गुणवत्ता मूल्यमापन नाही |
| `threading-turn-1/2` | संवादाची स्थिती टर्न्सदरम्यान टिकवली जाते याच्या मदतीने `previous_response_id` |

### CI मध्ये चालवा

ही [Foundry कोर्स पडताळणी वर्कफ्लो](../../../.github/workflows/smoke-test-hosted-agent.yml)
Azure खात्याशिवाय Python वर्तन, फ्रंटएंड बिल्ड्स, डिप्लॉयमेंट पॅकेजिंग आणि डॉक्युमेंटेशन तपासते.
स्थानिक कमांड्ससाठी पहा [नमुन्यांची पडताळणी करा](../README.md#validate-the-samples) .
Azure शी जोडलेली स्मोक चाचणी वेगळी आहे: Actions मध्ये निवडा **Foundry course validation → Run
workflow** येथे `main`, निवडा `hosted` आणि विद्यमान एजंट निर्देशित करा. ती शुल्क लागू होणारे प्रॉम्प्ट पाठवते;
ती रिसोर्सेस डिप्लॉय करत नाही.

स्मोक जॉबसाठी हे रिपॉझिटरी **व्हेरिएबल्स** आणि **सीक्रेट्स** कॉन्फिगर करा:

| प्रकार | नाव | मूल्य |
|------|------|-------|
| व्हेरिएबल | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| व्हेरिएबल | `HOSTED_AGENT_NAME` | डिप्लॉय केलेल्या एजंटचे नाव (उदा. `dev-onboarding` — तुमच्या डिप्लॉयमेंटशी जुळले पाहिजे) |
| सीक्रेट | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | यासाठी OIDC फेडरेटेड आयडेंटिटी `azure/login` |

या नमुन्याच्या Responses आणि संवाद ऑपरेशन्ससाठी रनर आयडेंटिटीला **Foundry User** भूमिका **Foundry प्रोजेक्टच्या व्याप्तीवर** आवश्यक आहे.
या भूमिकेला पूर्वी म्हणत असत **Azure AI User**;
तिचा रोल ID बदललेला नाही. नावबदल सुरू असताना रोल ID वापरा:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### स्थानिक पातळीवर चालवा

पुश करण्यापूर्वी तुम्ही हाच कॅटलॉग चालवू शकता. यापुरता मर्यादित डेटा-प्लेन टोकन मिळवा
`https://ai.azure.com/` आणि रनरला तुमच्या डिप्लॉयमेंटकडे निर्देशित करा:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

एक्झिट कोड: `0` सर्व उत्तीर्ण, `1` असर्शन अयशस्वी, `2` रनर त्रुटी (चुकीचा कॅटलॉग / टोकन).

## कशाची पडताळणी केली आहे

10 डिसेंबर 2026 रोजी तात्पुरत्या Microsoft Foundry प्रोजेक्टवर `gpt-5.1` डिप्लॉयमेंटसह तपासले.

| पायरी | निकाल |
|------|--------|
| `setup_vector_store.py` इंडेक्सिंगची वाट पाहते, नंतर एजंट कर्मचारी निर्देशिकेच्या प्रश्नांची उत्तरे देतो | प्रत्यक्ष चालवले |
| होस्टेड एजंट स्थानिक पातळीवर चालवला: निर्देशिकेवर आधारित उत्तर आणि कोडिंग उत्तर | प्रत्यक्ष चालवले |
| पर्याय A सोर्स डिप्लॉयमेंट, `show`, `doctor`, एकाच सेशनमधील दोन इनव्होकेशन ज्यांना पहिला टर्न आठवतो | याच्या आधीच्या बिल्डसह प्रत्यक्ष चालवले `azure.ai.agents` एक्स्टेंशन (beta.22) आणि पुन्हा यासह `azd` 1.40.2 आणि `azure.ai.agents` 1.3.1 |
| यामधील स्मोक चाचणी प्रकरणे `hosted-agent/tests/smoke-tests.json` डिप्लॉय केलेल्या एजंटविरुद्ध | पहिल्या रनमध्ये 7 पैकी 6 उत्तीर्ण झाले कारण एजंटने विषयाबाहेरील विनंतीला उत्तर दिले. यातील व्याप्तीच्या सूचना `main.py` अधिक कडक केल्या आणि त्यानंतर दोन्ही टूलचेनवर पुन्हा चालवताना 7 पैकी 7 उत्तीर्ण झाले |
| डिप्लॉय केलेल्या एजंटसह ChatKit बॅकएंड: स्ट्रीम केलेला प्रतिसाद, रीस्टार्टनंतर संवाद पुन्हा चालवणे | फक्त एक्स्टेंशनच्या आधीच्या बिल्डसह प्रत्यक्ष चालवले. फ्रंटएंड बिल्ड केला, ब्राउझरमधून चालवला नाही |
| `azd ai agent delete --force` | प्रत्यक्ष चालवले; एजंट आणि त्याच्या आवृत्त्या काढून टाकल्या |
| ऑफलाइन चाचण्या (`hosted-agent` 2, `chatkit-server` 4), कंटेनर बिल्ड आणि `/readiness` प्रोब | चाचण्या आणि कंटेनर बिल्ड स्थानिकरीत्या यशस्वी होतात; `/readiness` HTTP 200 प्रतिसाद मिळतो आणि Docker हेल्थ चेक यशस्वी होतो. हे पुल-रिक्वेस्ट CI तपासण्या म्हणून कॉन्फिगर केले आहेत; पुन्हा लिहिलेला वर्कफ्लो अद्याप GitHub वर चालवलेला नाही |

**चालवले नाही:** पर्याय B (`deploy.py` तुमच्या स्वतःच्या रजिस्ट्रीमध्ये पुश करणे आणि इमेजची नोंदणी करणे),
मॅन्युअल GitHub Actions स्मोक जॉब आणि GitHub-होस्टेड CI कंटेनर बिल्ड.

## समस्यानिवारण

### एजंट प्रतिसाद देत नाही
- होस्ट केलेला एजंट Microsoft Foundry मध्ये डिप्लॉय केलेला आणि चालू आहे याची खात्री करा
- तपासा की `HOSTED_AGENT_NAME` तुमच्या डिप्लॉयमेंटशी जुळते आणि रिलीज आवृत्ती **सक्रिय आहे**

### वेक्टर स्टोअरमधील त्रुटी
- खात्री करा की `VECTOR_STORE_ID` योग्यरीत्या सेट केले आहे
- वेक्टर स्टोअरमध्ये कर्मचारी डेटा आहे याची खात्री करा

### प्रमाणीकरणातील त्रुटी
- चालवा `az login` क्रेडेन्शियल्स रीफ्रेश करण्यासाठी
- तुम्हाला Microsoft Foundry प्रोजेक्टचा प्रवेश आहे याची खात्री करा

## संसाधने

- [Microsoft Foundry होस्ट केलेले एजंट](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit स्व-होस्ट केलेली उदाहरणे](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [GitHub Actions वापरून Microsoft Foundry एजंट्सची स्मोक टेस्ट करा (ब्लॉग)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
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

एखाद्या **समर्पित चाचणी एजंटसाठी**, चालवा `azd ai agent show --output json` प्रारंभ केलेल्या प्रतीमध्ये
चालवण्यापूर्वी नावाची खात्री करा `azd ai agent delete --force`. यामुळे हटवले जातात **सर्व आवृत्त्या**
आणि एजंटची सत्रे संपुष्टात येतात. चाचणी संभाषणे आणि कर्मचारी-निर्देशिका
वेक्टर स्टोअर **आणि त्यावर स्वतंत्रपणे अपलोड केलेली स्रोत फाइल** फक्त हा सराव करण्यासाठी तुम्ही ती तयार केली असल्यास हटवा.
तुम्ही तयार केलेल्या प्रतिमा हटवा. समर्पित लॅब
संसाधन गटात कोणतेही सामायिक प्रोजेक्ट, मॉडेल किंवा डेटा नाही याची खात्री केल्यानंतरच तो हटवा. थांबवा
स्थानिक सर्व्हर आणि हटवा `chatkit-server/chatkit_onboarding.db` त्याची प्रतिलिपी तुम्हाला यापुढे आवश्यक नसल्यास.

तुमचा एजंट Microsoft-व्यवस्थापित पायाभूत सुविधांवर चालतो. त्याला एंटरप्राइझ उत्पादन वातावरणात नेण्यासाठी —
त्याचा डेटा कुठे राहतो हे नियंत्रित करणे (डेटा सार्वभौमत्व, खाजगी नेटवर्किंग, स्वतःचे Azure वापरणे
Cosmos DB / Storage / AI Search) आणि त्याच्या साधनांचे प्रशासन करणे — पुढे सुरू ठेवा
**[धडा 5: उत्पादन वातावरणातील होस्ट केलेले एजंट](../lesson-5-hosted-agents-production/README.md)**, जे
यांमधील महत्त्वाचा फरक स्पष्ट करतो **होस्ट केलेले एजंट** आणि **क्षमता होस्ट्स**.

एजंट डिप्लॉय केल्यानंतर, तुम्ही त्याला [नियमित वेळापत्रकानुसारही चालवू शकता](../lesson-10-routines/README.md)
(पूर्वावलोकन) आणि [उत्पादन वातावरणात त्याचे निरीक्षण करू शकता](../lesson-12-production-monitoring/README.md).
स्मोक टेस्ट आणि मूल्यमापनांद्वारे बदलांना मंजुरी देऊन, त्यानंतर चाचणी केलेली आवृत्ती पुढे नेण्यासाठी, पहा
[धडा 13: CI/एजंट्ससाठी CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->