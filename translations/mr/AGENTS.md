# AGENTS.md

या रेपॉझिटरीमध्ये कार्यरत AI कोडिंग एजंट्स (आणि मानवी सहयोगी) साठी मार्गदर्शन. आपण जर
येथे बदल करणारे स्वयंचलित एजंट असाल, तर प्रथम हा फाइल वाचा आणि त्याचा पाठपुरावा करा.

## ही रेपॉझिटरी काय आहे

**Building AI Agents from Zero to Production** ही मायक्रोसॉफ्टची शिकण्याची कोर्स आहे. हे विकसकांना
**Microsoft Foundry** वापरून AI एजंट्स डिझाइन, बांधकाम, मूल्यांकन, तैनात आणि ऑपरेट करायला शिकवते,
जे Microsoft Agent Framework (MAF) वापरते. सामग्री धड्यांच्या मालिकेत आयोजित केलेली आहे, प्रत्येकासोबत
`README.md` आणि चालवता येणारे Python नमुने असतात.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

मूळ दस्तऐवज: `README.md` (इथे सुरू करा), `MIGRATION-GUIDE.md` (SDK स्थलांतरण तपशील), `CHANGELOG.md`.

## सुवर्ण नियम

1. **गुपिते कधीही कमिट करू नका.** फक्त `*.env.example` फाइल्स ट्रॅक केल्या जातात; वास्तविक `.env` फाइल्स
   git-ignored असतात. नमुने किंवा दस्तऐवजांमध्ये endpoints, keys, tokens किंवा connection strings हार्डकोड करू नका.
2. **यांना हात लावू नका `translations/` किंवा `translated_images/`.** हे आपोआप एका
   translation GitHub Action द्वारे तयार केले जातात. त्यांचे संपादन कधीही हाताने करू नका; स्रोतामधील बदल फक्त lesson च्या वरच्या स्तरावरील
   फाइल्समध्येच करा.
3. **अप्रचलित मॉडेल्स नकोत.** वापरा **`gpt-5.1`** चॅटसाठी/eval साठी आणि **`gpt-5-codex`** कोडिंगसाठी.
   करू **नका** समाविष्ट `gpt-4o`, `gpt-4.1`, किंवा कोणतेही निवृत्त मॉडेल; तसेच *GitHub Models*
   (30 जुलै 2026 रोजी निवृत्त झाले) — सर्व मॉडेल्स Microsoft Foundry द्वारे उपलब्ध केली जातात. मॉडेल्स निवृत्त होण्याच्या तारखा
   [Learn च्या प्रकाशित वेळापत्रकानुसार](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 डिसेंबर 2026 पर्यंत, `gpt-5-codex` 17 मार्च 2027 रोजी निवृत्त होईल आणि `gpt-5.1` 13 जुलै 2027 रोजी निवृत्त होईल. साप्ताहिक
   `check_model_lifecycle.py` रन 180 दिवस आधी इशारा देते आणि 60 दिवस आधी अयशस्वी होते. असे झाल्यास,
   पर्यायी मॉडेल लागू करा, डीफॉल्ट बदला, `.env.example` फाइल्स `azure.yaml` आणि दस्तऐवजांमध्ये एकत्रितपणे बदल करा, आणि मर्ज करण्यापूर्वी
   धड्यांमधील थेट तपासण्या पुन्हा करा.
4. **सध्याचा SDK surface वापरा.** नमुने येथे निश्चित केलेल्या Agent Framework घटक पॅकेजेसना लक्ष्य करतात `requirements.txt`
   यासह `FoundryChatClient` आणि **Responses API**. जुन्या
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` पद्धती पुन्हा आणू नका.
5. **सध्याची संज्ञा वापरा**: *Microsoft Foundry* ("Azure AI Foundry" नव्हे), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *तुमच्या स्वतःच्या AKS क्लस्टरवरील hosted agent (BYO AKS, पूर्वावलोकनात)*.

## सेटअप

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # नमुने आपल्या विकसक ओळखीने प्रामाणिक करतात
cp .env.example .env         # नंतर आपला Foundry प्रकल्पाचा एन्डपॉईंट + मॉडेल भरा
```

आवश्यकताः **Python 3.12+**, **Azure CLI**, आणि **Microsoft Foundry** प्रोजेक्टमध्ये GPT-5-सीरीज मॉडेल
तैनात असलेली आवश्यक आहे. प्रत्येक धड्याच्या README मध्ये त्याचे स्वतःचे पूर्वअट आणि आवश्यक env व्हरिएबल्स दिलेले आहेत
(धडा-स्तराचे `.env.example` वापरून पाहा जेथे उपलब्ध आहे).

## नमुने चालविणे

बहुतेक धडा-2 च्या नमुन्यांसाठी स्थानिक **DevUI** समर्पित पोर्टवर (उदाहरणार्थ 8090–8096) लाँच होतो; धडा 7 मध्ये A2A
सर्व्हर पोर्ट 9000 वर ऐकतो. प्रत्येक नमुन्याच्या docstring/README मध्ये अचूक कमांड आणि पोर्ट तपासा.
कारण नमुने थेट Foundry एंडपॉइंट कॉल करतात, त्यांना वैध `.env` आणि `az login` आवश्यक असतो.

## बदलांची पुष्टी करणे

हे वापरा [README मधील पडताळणी आदेश](./README.md#validate-the-samples).
प्रत्येक Python करार चाचणी संच त्याच्या स्वतःच्या वातावरणात चालवा `requirements.txt`.

- **स्थिर गुणवत्ता तपासणी (कमिट करण्यापूर्वी उत्तीर्ण झाली पाहिजे):** प्रत्येक नमुन्याचे बाइट-कंपाइल करा.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell मध्ये:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown दुवे:** CI lychee वापरून सर्व स्रोत Markdown तपासते. स्थानिक अँकर्स ऑफलाइन तपासा
  आणि सार्वजनिक दुवे याच्या मदतीने `.github/lychee.toml`.
- **ऑफलाइन कॉन्ट्रॅक्ट चाचण्या:** `tests/test_repository_contracts.py` एखादे azd
  `azure.yaml` गहाळ प्रकल्प, एंट्री पॉइंट किंवा Dockerfile कडे निर्देश करते, README किंवा
  `.env.example` दस्तऐवजांमध्ये नोंद नसलेले व्हेरिएबल वाचते, किंवा CI मॅट्रिक्समध्ये चाचणी संच नसल्यास बिल्ड अयशस्वी करते. हे स्रोतांमध्ये पुढील गोष्टीही शोधते:
  निवृत्त मॉडेल, जुने क्लायंट, GitHub Models एंडपॉइंट आणि उघड ओळखचिन्हे किंवा सिक्रेट्स. याचे
  संदेश फाइल आणि नियम सांगतात, पण जुळलेले मूल्य कधीच दाखवत नाहीत.
- **azd व्याख्या आणि दस्तऐवजीकरण केलेल्या आज्ञा:** हा `manifests` CI जॉब सूचीबद्ध azd एक्स्टेंशन्स स्थापित करतो
  मध्ये `.github/azd-extensions.txt`चालवतो `azd ai agent doctor --local-only` प्रत्येक `azure.yaml` तो
  शोधतो, आणि चालवतो `python .github/scripts/check_azd_docs.py`जे Markdown उदाहरणे आणि
  GitHub Actions `run:` मधील ब्लॉक्सना पुढील गोष्टींसाठी तपासते: `azd` स्थापित
  CLI मध्ये नसलेल्या आज्ञा, उपआज्ञा आणि फ्लॅग. पुल रिक्वेस्टमध्ये पिन केलेल्या azd आणि
  एक्स्टेंशन आवृत्त्या वापरल्या जातात; साप्ताहिक वेळापत्रक नवीनतम रिलीजही चालवते (`azd ext install
  microsoft.foundry`)त्यामुळे अपस्ट्रीममधील बदल शिकणाऱ्यांपर्यंत पोहोचण्यापूर्वीच तिथे दिसतो. मुद्दाम निवृत्त आज्ञेचे उदाहरण वगळण्यासाठी
  `docs-check: skip` कोड ब्लॉकच्या आधीच्या ओळीवर ठेवा.
  स्थानिक पातळीवर, तीच एक्स्टेंशन्स स्थापित करा आणि मग रिपॉझिटरीच्या मूळ फोल्डरमधून स्क्रिप्ट चालवा.
- **मॉडेल जीवनचक्र:** साप्ताहिक वेळापत्रकानुसार आणि मॅन्युअल रनमध्ये (पुल रिक्वेस्टमध्ये नाही, कारण ते वाचते
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` मध्ये वापरलेली प्रत्येक मॉडेलची नावे शोधते
  स्रोतांमधील नावे आणि Learn च्या निवृत्ती वेळापत्रकाशी त्यांची तुलना करते. निवृत्तीच्या 180 दिवस आधी चेतावणी देते आणि
  60 दिवस आधी किंवा मॉडेल निवृत्त झाल्यावर अयशस्वी होते. अभ्यासक्रमात मनाई असलेली मॉडेल्स दुर्लक्षित केली जातात.
- **स्मोक चाचणी:** `.github/workflows/smoke-test-hosted-agent.yml` आधीपासून अस्तित्वात असलेले होस्ट केलेले,
  डीफॉल्ट प्रॉम्प्ट किंवा व्यवस्थापित harness डिप्लॉयमेंट सुरू करू शकते (`workflow_dispatch` यावर `main`OIDC).
  PR तपासण्यांसाठी Azure क्रेडेन्शियल्स किंवा डिप्लॉयमेंट्सची आवश्यकता नाही. AKS होस्टिंगचा धडा
  (धडा 8) फक्त ऑफलाइन समाविष्ट आहे: युनिट चाचण्या आणि `azd ai agent doctor --local-only`.

CI आपोआप शोधते `.py` फाइल्स आणि `azure.yaml` व्याख्या, त्यामुळे संपादन न करता नवीन नमुने समाविष्ट होतात
वर्कफ्लो. नवीन चाचणी संच (एक `tests/` फोल्डरच्या शेजारील एक `requirements.txt`) एक नोंद आवश्यक आहे
`python-samples` मॅट्रिक्समध्ये; कॉन्ट्रॅक्ट चाचणी ते जोडेपर्यंत अयशस्वी होते. अयशस्वी होणारा कोड कमिट करू नका
`py_compile`.

## कमिट कन्व्हेन्शन्स

- स्पष्ट, आवश्यक सूचनांसह लक्ष केंद्रित कमिट लिहा.
- एजंट-सहाय्यक कमिट्सवर सह-लेखक ट्रेलर समाविष्ट करा:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- जनरेट केलेली कॅशे, वर्चुअल एन्व्हायर्नमेंट्स, किंवा `.env` फाइल्स (सर्व git-ignored) कमिट करू नका.

## कुठे विशिष्ट बदल करायचे

| बदल | स्थान |
|--------|----------|
| अभ्यासक्रमाचे कथन / धड्याचा मजकूर | `lesson-*/README.md` (फक्त स्रोत — कधीही नाही `translations/`) |
| चालवता येणारा कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| अवलंबित्वे | `requirements.txt` फाइल्स (आवृत्त्या निश्चित ठेवा). Dependabot साप्ताहिक गटबद्ध अद्यतनांसाठी विनंत्या उघडते; अभ्यासक्रम प्रमाणीकरण वर्कफ्लो यशस्वी झाल्यावरच त्या मर्ज करा |
| पर्यावरण चलांचे दस्तऐवजीकरण | `.env.example`, धड्याच्या स्तरावरील `.env.example` |
| CI / स्थिर-तपासणी प्रवेशद्वार | `.github/workflows/` |
| AI सहाय्यकांसाठी अभ्यासक्रम कौशल्ये | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->