# AGENTS.md

AI कोडिंग एजेंटों के लिए मार्गदर्शन (और मानव योगदानकर्ताओं के लिए) जो इस रिपॉज़िटरी में काम कर रहे हैं। यदि आप यहाँ बदलाव करने वाले
स्वचालित एजेंट हैं, तो पहले यह फ़ाइल पढ़ें और इसके निर्देशों का पालन करें।

## यह रिपॉज़िटरी क्या है

**शून्य से प्रोडक्शन तक AI एजेंट बनाना** Microsoft का एक शिक्षण पाठ्यक्रम है। यह डेवलपरों को सिखाता है कि
AI एजेंटों की डिज़ाइन, निर्माण, मूल्यांकन, परिनियोजन और संचालन कैसे करें **Microsoft Foundry** का उपयोग करके
**Microsoft Agent Framework (MAF)**. सामग्री पाठों की एक शृंखला के रूप में व्यवस्थित है, जिनमें से प्रत्येक में
`README.md` और चलाने योग्य Python नमूने शामिल हैं।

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

रूट दस्तावेज़: `README.md` (यहाँ से शुरू करें), `MIGRATION-GUIDE.md` (SDK माइग्रेशन का विवरण), `CHANGELOG.md`.

## मुख्य नियम

1. **कभी भी सीक्रेट कमिट न करें.** केवल `*.env.example` फ़ाइलें ट्रैक की जाती हैं; असली `.env` फ़ाइलें
   git-ignored हैं। नमूनों या दस्तावेज़ों में एंडपॉइंट, कुंजियाँ, टोकन या कनेक्शन स्ट्रिंग हार्डकोड न करें।
2. **इनमें बदलाव न करें `translations/` या `translated_images/`.** स्वचालित रूप से जनरेट होती हैं
   अनुवाद GitHub Action द्वारा। इन्हें कभी हाथ से संपादित न करें; स्रोत में बदलाव केवल शीर्ष-स्तरीय पाठों की
   फ़ाइलों में करें।
3. **अप्रचलित मॉडल का उपयोग न करें.** चैट के लिए **`gpt-5.1`** का उपयोग करें/मूल्यांकन और **`gpt-5-codex`** कोडिंग के लिए उपयोग करें।
   न **ही** शामिल करें `gpt-4o`, `gpt-4.1`, या किसी अन्य रिटायर किए गए मॉडल को; और उपयोग न करें *GitHub Models*
   (30 जुलाई 2026 को रिटायर हुआ) Learn की प्रकाशित समय-सारणी के अनुसार
   [Learn की प्रकाशित समय-सारणी](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 दिसंबर 2026 तक, `gpt-5-codex` 17 मार्च 2027 को रिटायर होगा और `gpt-5.1` साप्ताहिक
   `check_model_lifecycle.py` रन 180 दिन पहले चेतावनी देता है और 60 दिन पहले विफल हो जाता है। ऐसा होने पर
   प्रतिस्थापन परिनियोजित करें, डिफ़ॉल्ट बदलें, `.env.example` फ़ाइलें, `azure.yaml` और दस्तावेज़ एक साथ अपडेट करें, और मर्ज करने से पहले
   पाठों की लाइव जाँचें दोहराएँ।
4. **वर्तमान SDK इंटरफ़ेस का उपयोग करें.** नमूनों में Agent Framework के वे कंपोनेंट पैकेज उपयोग किए गए हैं, जो `requirements.txt`
   में पिन किए गए हैं, `FoundryChatClient` साथ ही **Responses API**. पुराने
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` पैटर्न दोबारा शामिल न करें।
5. **वर्तमान शब्दावली का उपयोग करें**: *Microsoft Foundry* ("Azure AI Foundry" नहीं), *Microsoft Agent
   Framework*, *होस्ट किए गए एजेंट*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / होस्ट किया गया MCP*, *A2A*,
   *आपके अपने AKS क्लस्टर पर होस्ट किया गया एजेंट (अपना AKS लाएँ, पूर्वावलोकन)*.

## सेटअप

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

आवश्यकताएँ: **Python 3.12+**, और **Azure CLI**, साथ ही किसी **Microsoft Foundry** प्रोजेक्ट तक पहुँच
जिसमें GPT-5-शृंखला का मॉडल परिनियोजित हो। हर पाठ के README में उसकी अपनी पूर्वापेक्षाएँ और आवश्यक env vars सूचीबद्ध हैं
जिनकी उसे ज़रूरत है (पाठ-स्तर का `.env.example` जहाँ उपलब्ध हो, देखें).

## नमूने चलाना

पाठ 2 के अधिकांश नमूने स्थानीय **DevUI** एक समर्पित पोर्ट पर शुरू करते हैं (उदाहरण के लिए 8090–8096); पाठ 7 का A2A
सर्वर पोर्ट 9000 पर सुनता है। सटीक कमांड के लिए हर नमूने का docstring/और README में पोर्ट देखें
। चूँकि नमूने लाइव Foundry एंडपॉइंट को कॉल करते हैं, इसलिए उन्हें एक मान्य `.env` और `az login`.

## बदलावों का सत्यापन

में दिए गए [सत्यापन कमांड का उपयोग करें](./README.md#validate-the-samples).
हर Python कॉन्ट्रैक्ट सूट को उसके अपने वातावरण में चलाएँ `requirements.txt`.

- **स्थैतिक जाँच (कमिट करने से पहले पास होनी चाहिए):** हर नमूने को बाइट-कम्पाइल करें।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell में:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown लिंक:** CI, स्रोत के सभी Markdown की जाँच lychee से करता है। स्थानीय एंकरों की ऑफ़लाइन जाँच करें
  और सार्वजनिक लिंक की जाँच इसके साथ करें `.github/lychee.toml`.
- **ऑफ़लाइन कॉन्ट्रैक्ट परीक्षण:** `tests/test_repository_contracts.py` azd का कोई
  `azure.yaml` किसी ऐसे प्रोजेक्ट, एंट्री पॉइंट या Dockerfile को संदर्भित करता है जो मौजूद नहीं है, या ऐसा वेरिएबल पढ़ता है जिसे कोई README
  `.env.example` दस्तावेज़ित नहीं करता, या जब CI मैट्रिक्स में कोई परीक्षण सूट मौजूद न हो, तो बिल्ड विफल कर देता है। यह स्रोतों में
  रिटायर किए गए मॉडल, पुराने क्लाइंट, GitHub Models एंडपॉइंट, और लाइव पहचानकर्ता या सीक्रेट भी खोजता है। इसके
  संदेश फ़ाइल और नियम का नाम बताते हैं, मेल खाने वाला मान कभी नहीं।
- **azd परिभाषाएँ और दस्तावेज़ीकृत कमांड:** यह `manifests` CI जॉब, यहाँ सूचीबद्ध azd एक्सटेंशन इंस्टॉल करता है
  में `.github/azd-extensions.txt`, चलाता है `azd ai agent doctor --local-only` हर उस `azure.yaml` पर जिसे
  यह खोजता है, और चलाता है `python .github/scripts/check_azd_docs.py`, जो Markdown उदाहरणों और
  GitHub Actions `run:` ब्लॉक में दिए गए `azd` उन कमांड, सबकमांड और फ़्लैग की जाँच करता है जो इंस्टॉल किए गए
  CLI में मौजूद नहीं हैं। पुल रिक्वेस्ट में पिन किए गए azd और
  एक्सटेंशन संस्करण उपयोग किए जाते हैं; साप्ताहिक शेड्यूल नवीनतम रिलीज़ भी चलाता है (`azd ext install
  microsoft.foundry`)ताकि अपस्ट्रीम बदलाव शिक्षार्थियों तक पहुँचने से पहले वहाँ दिखाई दें। जानबूझकर दिए गए किसी रिटायर कमांड के उदाहरण को छोड़ने के लिए, कोड ब्लॉक से पहले वाली पंक्ति में
  `docs-check: skip` लिखें।
  स्थानीय रूप से, वही एक्सटेंशन इंस्टॉल करें, फिर रिपॉज़िटरी की रूट से स्क्रिप्ट चलाएँ।
- **मॉडल जीवनचक्र:** साप्ताहिक शेड्यूल और मैन्युअल रन पर (पुल रिक्वेस्ट पर नहीं, क्योंकि यह
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` से स्रोतों में उपयोग किए गए हर मॉडल का नाम ढूँढ़ता है
  और Learn की रिटायरमेंट समय-सारणी से उसकी तुलना करता है। यह रिटायरमेंट से 180 दिन पहले चेतावनी देता है और
  60 दिन पहले, या मॉडल रिटायर होते ही विफल हो जाता है। पाठ्यक्रम द्वारा निषिद्ध मॉडल अनदेखे किए जाते हैं।
- **स्मोक टेस्ट:** `.github/workflows/smoke-test-hosted-agent.yml` किसी मौजूदा होस्ट किए गए,
  डिफ़ॉल्ट प्रॉम्प्ट या प्रबंधित हार्नेस परिनियोजन को चला सकता है (`workflow_dispatch` पर `main`, OIDC के साथ).
  PR जाँचों के लिए Azure क्रेडेंशियल या परिनियोजन आवश्यक नहीं हैं। AKS होस्टिंग वाला पाठ
  (पाठ 8) केवल ऑफ़लाइन कवर किया जाता है: यूनिट परीक्षण और `azd ai agent doctor --local-only`.

CI स्वतः खोजता है `.py` फ़ाइलें और `azure.yaml` परिभाषाएँ, इसलिए नए नमूने वर्कफ़्लो में बदलाव किए बिना कवर हो जाते हैं। नया परीक्षण सूट
यदि उसमें (एक `tests/` फ़ोल्डर, किसी `requirements.txt`) के बगल में हो, तो मैट्रिक्स में उसकी एक प्रविष्टि आवश्यक है
`python-samples` ; कॉन्ट्रैक्ट परीक्षण तब तक विफल रहेगा, जब तक उसे जोड़ न दिया जाए। ऐसा कोड कमिट न करें जो
`py_compile`.

## कमिट करने के नियम

- स्पष्ट और आदेशात्मक संदेशों के साथ केंद्रित कमिट करें।
- एजेंट की सहायता से किए गए कमिट में सह-लेखक ट्रेलर शामिल करें:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- जनरेट किए गए कैश, वर्चुअल एनवायरनमेंट या `.env` फ़ाइलें कमिट न करें (ये सभी git-ignored हैं).

## विशिष्ट बदलाव कहाँ करें

| बदलाव | स्थान |
|--------|----------|
| पाठ्यक्रम की विषय-वस्तु / पाठ का पाठ | `lesson-*/README.md` (केवल स्रोत में — कभी भी `translations/`) |
| चलाने योग्य कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| निर्भरताएँ | `requirements.txt` फ़ाइलें (संस्करण पिन करके रखें). Dependabot हर सप्ताह समूहबद्ध अपडेट खोलता है; उन्हें तभी मर्ज करें जब पाठ्यक्रम का सत्यापन वर्कफ़्लो पास हो |
| Env var दस्तावेज़ीकरण | `.env.example`, पाठ-स्तर का `.env.example` |
| CI / स्थैतिक जाँच | `.github/workflows/` |
| AI सहायकों के लिए पाठ्यक्रम कौशल | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->