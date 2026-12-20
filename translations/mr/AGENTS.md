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
   git-ignored आहेत. नमुन्यांमध्ये किंवा दस्तऐवजांमध्ये एंडपॉइंट्स, कीज, टोकन्स किंवा कनेक्शन स्ट्रिंग्ज हार्डकोड करू नका.
2. **स्पर्श करू नका `translations/` किंवा `translated_images/`.** हे आपोआप एका
   भाषांतर GitHub Action द्वारे तयार केले जातात. त्यात कधीही हाताने बदल करू नका; स्रोतामधील बदल फक्त धड्याच्या वरच्या स्तरावरील
   फाइल्समध्येच करा.
3. **निवृत्त मॉडेल्स वापरू नका.** वापरा **`gpt-5.1`** चॅट/इव्हॅलसाठी आणि **`gpt-5-codex`** कोडिंगसाठी.
   करू **नका** समाविष्ट `gpt-4o`, `gpt-4.1`, किंवा कोणतेही निवृत्त मॉडेल; तसेच वापरू नका *GitHub Models*
   (30 जुलै 2026 रोजी निवृत्त झाले) — सर्व मॉडेल्स Microsoft Foundry द्वारे उपलब्ध करून दिली जातात. मॉडेल्स निवृत्त होतात
   [Learn चे प्रकाशित वेळापत्रक](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 डिसेंबर 2026 रोजीच्या माहितीनुसार, `gpt-5-codex` 17 मार्च 2027 रोजी निवृत्त होईल आणि `gpt-5.1` 13 जुलै 2027 रोजी. साप्ताहिक
   `check_model_lifecycle.py` चाचणी निवृत्तीच्या 180 दिवस आधी इशारा देते आणि 60 दिवस आधी अपयशी ठरते. असे झाल्यास,
   पर्यायी मॉडेल तैनात करा, डीफॉल्ट बदला, `.env.example` फाइल्स `azure.yaml` आणि दस्तऐवज एकत्र अपडेट करा, आणि विलीन करण्यापूर्वी
   धड्यांच्या लाइव्ह तपासण्या पुन्हा करा.
4. **SDK चा सध्याचा इंटरफेस वापरा.** नमुन्यांमध्ये Agent Framework चे घटक पॅकेजेस लक्ष्यित केले आहेत, जी येथे पिन केलेली आहेत `requirements.txt`
   यासह `FoundryChatClient` आणि **Responses API**. जुन्या
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` पद्धती पुन्हा आणू नका.
5. **सध्याची संज्ञा वापरा**: *Microsoft Foundry* (“Azure AI Foundry” नव्हे), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *तुमच्या स्वतःच्या AKS क्लस्टरवरील होस्ट केलेला एजंट (BYO AKS, पूर्वावलोकन)*.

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

वापरा [README मधील पडताळणी आदेश](./README.md#validate-the-samples).
प्रत्येक Python करार चाचणी संच त्याच्या स्वतःच्या `requirements.txt`.

- **स्थिर तपासणी (कमिट करण्यापूर्वी उत्तीर्ण झालीच पाहिजे):** प्रत्येक नमुना byte-compile करा.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell वर:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown दुवे:** CI lychee वापरून सर्व स्रोत Markdown तपासते. स्थानिक अँकर ऑफलाइन तपासा
  आणि सार्वजनिक दुवे यासह `.github/lychee.toml`.
- **ऑफलाइन कॉन्ट्रॅक्ट चाचण्या:** `tests/test_repository_contracts.py` एखादे azd
  `azure.yaml` अस्तित्वात नसलेल्या प्रोजेक्ट, एंट्री पॉइंट किंवा Dockerfile कडे निर्देश करत असल्यास, README मध्ये किंवा
  `.env.example` दस्तऐवजांमध्ये नोंद नसलेला व्हेरिएबल वाचत असल्यास, किंवा CI मॅट्रिक्समध्ये चाचणी संच नसल्यास बिल्ड अयशस्वी करतात. ते स्रोतांमध्ये
  निवृत्त मॉडेल, लेगसी क्लायंट, GitHub Models एंडपॉइंट्स आणि सक्रिय आयडेंटिफायर किंवा सीक्रेट्स शोधते. त्याचे
  संदेश फाइल आणि नियमाचे नाव सांगतात, जुळलेल्या मूल्याचे कधीच नाहीत.
- **azd व्याख्या आणि दस्तऐवजीकरण केलेल्या कमांड्स:** हा `manifests` CI जॉब सूचीबद्ध azd एक्स्टेंशन्स स्थापित करतो
  मध्ये `.github/azd-extensions.txt`, चालवतो `azd ai agent doctor --local-only` प्रत्येकावर `azure.yaml` ते
  शोधतो आणि चालवतो `python .github/scripts/check_azd_docs.py`, जे Markdown उदाहरणे आणि तपासते
  GitHub Actions `run:` ब्लॉक्ससाठी `azd` स्थापित केलेल्या CLI मध्ये नसलेल्या कमांड्स, सबकमांड्स आणि फ्लॅग्ज
  CLI. पुल रिक्वेस्ट्स पिन केलेले azd आणि
  एक्स्टेंशन आवृत्त्या वापरतात; साप्ताहिक वेळापत्रक नवीनतम रिलीजदेखील चालवते (`azd ext install
  microsoft.foundry`), त्यामुळे अपस्ट्रीममधील बदल शिकणाऱ्यांपर्यंत पोहोचण्यापूर्वी तिथे दिसतो. ठेवा
  `docs-check: skip` निवृत्त कमांडच्या जाणीवपूर्वक दिलेल्या उदाहरणाला सूट देण्यासाठी कोड ब्लॉकच्या आधीच्या ओळीवर
  स्थानिक पातळीवर, तीच एक्स्टेंशन्स स्थापित करा आणि नंतर रिपॉझिटरीच्या रूटमधून स्क्रिप्ट चालवा.
- **मॉडेल जीवनचक्र:** साप्ताहिक वेळापत्रकानुसार आणि मॅन्युअल रनमध्ये (पुल रिक्वेस्ट्सवर नाही, कारण ते
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` वाचते, स्रोतांमध्ये वापरलेले प्रत्येक मॉडेल नाव शोधते आणि
  त्यांची Learn च्या निवृत्ती वेळापत्रकाशी तुलना करते. निवृत्तीच्या 180 दिवस आधी ते इशारा देते आणि
  60 दिवस आधी किंवा मॉडेल निवृत्त झाल्यावर अयशस्वी होते. अभ्यासक्रमात प्रतिबंधित केलेली मॉडेल्स दुर्लक्षित केली जातात.
- **स्मोक टेस्ट:** `.github/workflows/smoke-test-hosted-agent.yml` विद्यमान होस्ट केलेले
  डीफॉल्ट प्रॉम्प्ट किंवा व्यवस्थापित harness deployment सुरू करू शकते (`workflow_dispatch` वर `main`, OIDC).
  पुल रिक्वेस्ट तपासण्यांसाठी Azure credentials किंवा deployments आवश्यक नाहीत. AKS hosting धडा
  (धडा 8) फक्त ऑफलाइन समाविष्ट आहे: युनिट चाचण्या आणि `azd ai agent doctor --local-only`.

CI आपोआप शोधते `.py` फाइल्स आणि `azure.yaml` व्याख्या, त्यामुळे नवीन नमुने संपादन न करता समाविष्ट होतात
कार्यप्रवाह. नवीन चाचणी संच (एक `tests/` च्या शेजारील फोल्डर `requirements.txt`) मध्ये एक नोंद आवश्यक आहे
`python-samples` मॅट्रिक्स; ती जोडली जाईपर्यंत कॉन्ट्रॅक्ट चाचणी अयशस्वी होते. चाचणीत अयशस्वी होणारा कोड कमिट करू नका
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
| अभ्यासक्रमाचा कथनात्मक मजकूर / धड्याचा मजकूर | `lesson-*/README.md` (फक्त स्रोत — कधीही नाही `translations/`) |
| चालवता येणारा कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| अवलंबित्वे | `requirements.txt` फाइल्स (आवृत्त्या निश्चित ठेवा). Dependabot दर आठवड्याला गटबद्ध अद्यतने उघडतो; अभ्यासक्रमाची प्रमाणीकरण कार्यप्रवाह यशस्वी झाल्यावरच ती विलीन करा |
| पर्यावरण चलांचे दस्तऐवजीकरण | `.env.example`, धड्याच्या स्तरावरील `.env.example` |
| CI / स्थिर गुणवत्ता-द्वार | `.github/workflows/` |
| AI सहाय्यकांसाठी अभ्यासक्रम कौशल्ये | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
हा दस्तऐवज AI भाषांतर सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) चा वापर करून अनुवादित केला आहे. जरी आम्ही अचूकतेसाठी प्रयत्न करतो, तरी कृपया लक्षात घ्या की स्वयंचलित भाषांतरांमध्ये त्रुटी किंवा अचूकतेची कमतरता असू शकते. मूळ दस्तऐवज त्याच्या मूळ भाषेत अधिकृत स्रोत मानला पाहिजे. महत्त्वाची माहिती असल्यास, व्यावसायिक मानवी भाषांतराची शिफारस केली जाते. या भाषांतराच्या वापरामुळे उद्भवणाऱ्या कोणत्याही गैरसमज किंवा चुकीच्या अर्थलावणीसाठी आम्ही जबाबदार नाही.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->