# AGENTS.md

एआई कोडिंग एजेंटों के लिए मार्गदर्शन (और मानव योगदानकर्ताओं के लिए) इस रिपॉज़िटरी में काम करने के लिए। यदि आप यहाँ बदलाव करने वाले एक
स्वचालित एजेंट हैं, तो पहले यह फ़ाइल पढ़ें और इसका पालन करें।

## यह रिपॉज़िटरी क्या है

**शून्य से प्रोडक्शन तक एआई एजेंट बनाना** Microsoft का एक शिक्षण पाठ्यक्रम है। यह डेवलपरों को सिखाता है कि
पर एआई एजेंटों को डिज़ाइन, निर्मित, मूल्यांकित, परिनियोजित और संचालित कैसे करें **Microsoft Foundry** का उपयोग करके
**Microsoft Agent Framework (MAF)**. इसकी सामग्री पाठों के क्रम में व्यवस्थित है, जिनमें से प्रत्येक में
`README.md` और चलाए जा सकने वाले Python नमूने हैं।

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

1. **रहस्य कभी कमिट न करें.** केवल `*.env.example` फ़ाइलें ट्रैक की जाती हैं; असली `.env` फ़ाइलों को
   git-ignored किया गया है। नमूनों या दस्तावेज़ों में एंडपॉइंट, कुंजियाँ, टोकन या कनेक्शन स्ट्रिंग हार्डकोड न करें।
2. **इनको न छुएँ `translations/` या `translated_images/`.** ये एक
   अनुवाद GitHub Action द्वारा अपने-आप जनरेट किए जाते हैं। इन्हें कभी हाथ से संपादित न करें; स्रोत में बदलाव केवल शीर्ष-स्तर की पाठ
   फ़ाइलों में करें।
3. **अप्रचलित मॉडल का उपयोग न करें.** इस्तेमाल करें **`gpt-5.1`** चैट के लिए/मूल्यांकन और **`gpt-5-codex`** कोडिंग के लिए।
   को **न** शामिल करें `gpt-4o`, `gpt-4.1`, या किसी भी सेवानिवृत्त मॉडल का उपयोग न करें, और *GitHub Models*
   (का उपयोग न करें; यह 30 जुलाई 2026 को सेवानिवृत्त हुआ) — सभी मॉडल Microsoft Foundry के ज़रिए उपलब्ध कराए जाते हैं। मॉडल
   [Learn द्वारा प्रकाशित समय-सारणी के अनुसार](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 दिसंबर 2026 तक, `gpt-5-codex` 17 मार्च 2027 को सेवानिवृत्त होगा और `gpt-5.1` 13 जुलाई 2027 को। साप्ताहिक
   `check_model_lifecycle.py` रन 180 दिन पहले चेतावनी देता है और 60 दिन पहले विफल हो जाता है। ऐसा होने पर,
   विकल्प परिनियोजित करें, डिफ़ॉल्ट बदलें, `.env.example` फ़ाइलें `azure.yaml` और दस्तावेज़—सभी एक साथ अपडेट करें, और मर्ज करने से पहले
   पाठों की लाइव जाँचें फिर से चलाएँ।
4. **मौजूदा SDK इंटरफ़ेस का उपयोग करें.** नमूने, यहाँ पिन किए गए Agent Framework के कंपोनेंट पैकेजों को लक्षित करते हैं `requirements.txt`
   जिसमें `FoundryChatClient` और **Responses API**. पुराने
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` पैटर्न फिर से शामिल न करें।
5. **शब्दावली को अद्यतन रखें**: *Microsoft Foundry* ("Azure AI Foundry" नहीं), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *आपके अपने AKS क्लस्टर पर होस्ट किया गया एजेंट (अपना AKS लाएँ (BYO AKS), पूर्वावलोकन)*.

## सेटअप

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

आवश्यकताएँ: **Python 3.12+**, और **Azure CLI**, तथा एक **Microsoft Foundry** प्रोजेक्ट तक पहुँच
जिसमें GPT-5-सीरीज़ का मॉडल परिनियोजित हो। हर पाठ की README में उसकी अपनी पूर्वापेक्षाएँ और आवश्यक env vars सूचीबद्ध हैं
जिनकी इसे आवश्यकता है (यदि मौजूद हो, तो पाठ-स्तर की `.env.example` देखें).

## नमूने चलाना

पाठ 2 के अधिकांश नमूने एक स्थानीय **DevUI** को एक समर्पित पोर्ट पर शुरू करते हैं (उदाहरण के लिए, 8090–8096); पाठ 7 का A2A
सर्वर पोर्ट 9000 पर सुनता है। हर नमूने के docstring की जाँच करें/सटीक कमांड के लिए README देखें
और पोर्ट भी। चूँकि नमूने लाइव Foundry एंडपॉइंट को कॉल करते हैं, इसलिए उन्हें एक मान्य `.env` और की आवश्यकता है। `az login`.

## बदलावों का सत्यापन

इस्तेमाल करें [README में दिए गए सत्यापन कमांड](./README.md#validate-the-samples).
हर Python कॉन्ट्रैक्ट सूट को उसके अपने परिवेश में चलाएँ `requirements.txt`.

- **स्थैतिक जाँच (कमिट से पहले पास होनी चाहिए):** हर नमूने को बाइट-कम्पाइल करें।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell में:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown लिंक:** CI सभी स्रोत Markdown को lychee का उपयोग करके जाँचता है। स्थानीय एंकर ऑफ़लाइन जाँचें
  और सार्वजनिक लिंक की जाँच `.github/lychee.toml`.
- **ऑफ़लाइन कॉन्ट्रैक्ट टेस्ट:** `tests/test_repository_contracts.py` बिल्ड को विफल करता है, जब कोई azd
  `azure.yaml` किसी ऐसे प्रोजेक्ट, एंट्री पॉइंट या Dockerfile को संदर्भित करता है जो मौजूद नहीं है; README में या
  `.env.example` दस्तावेज़ों में दर्ज न किया गया कोई वेरिएबल पढ़ता है; या CI मैट्रिक्स में कोई टेस्ट सूट मौजूद नहीं होता। यह स्रोतों को
  सेवानिवृत्त मॉडल, पुराने क्लाइंट, GitHub Models एंडपॉइंट और लाइव पहचानकर्ता या रहस्य के लिए भी स्कैन करता है। इसके
  संदेश फ़ाइल और नियम का नाम बताते हैं, मिलान किया गया मान कभी नहीं।
- **azd परिभाषाएँ और दस्तावेज़ में दिए गए कमांड:** यह `manifests` CI जॉब, इसमें सूचीबद्ध azd एक्सटेंशन इंस्टॉल करता है
  में `.github/azd-extensions.txt`चलाता है `azd ai agent doctor --local-only` हर `azure.yaml` उस पर
  जिसे यह ढूँढ़ता है, और चलाता है `python .github/scripts/check_azd_docs.py`, जो Markdown के उदाहरणों और
  GitHub Actions `run:` ब्लॉक के `azd` उन कमांड, सबकमांड और फ़्लैग की जाँच करता है जो इंस्टॉल किए गए
  CLI में मौजूद नहीं हैं। पुल अनुरोधों में पिन किए गए azd और
  एक्सटेंशन संस्करणों का उपयोग होता है; साप्ताहिक शेड्यूल नवीनतम रिलीज़ भी चलाता है (`azd ext install
  microsoft.foundry`), इसलिए अपस्ट्रीम बदलाव शिक्षार्थियों तक पहुँचने से पहले वहाँ दिख जाता है। जानबूझकर अप्रचलित कमांड का उदाहरण शामिल करने के लिए कोड ब्लॉक से ठीक पहले
  `docs-check: skip` लिखें।
  स्थानीय रूप से, वही एक्सटेंशन इंस्टॉल करें, फिर रिपॉज़िटरी की रूट से स्क्रिप्ट चलाएँ।
- **मॉडल जीवनचक्र:** साप्ताहिक शेड्यूल और मैन्युअल रन पर चलता है (पुल अनुरोधों पर नहीं, क्योंकि यह
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` से जुड़ी जानकारी पढ़ता है। यह स्रोतों में इस्तेमाल किए गए हर मॉडल नाम को ढूँढ़ता है
  और उसकी तुलना Learn की सेवानिवृत्ति समय-सारणी से करता है। यह सेवानिवृत्ति से 180 दिन पहले चेतावनी देता है और
  60 दिन पहले, या मॉडल के सेवानिवृत्त होने के बाद विफल हो जाता है। पाठ्यक्रम में प्रतिबंधित मॉडल को अनदेखा किया जाता है।
- **स्मोक टेस्ट:** `.github/workflows/smoke-test-hosted-agent.yml` किसी मौजूदा होस्ट किए गए
  डिफ़ॉल्ट प्रॉम्प्ट या प्रबंधित harness परिनियोजन को कॉल कर सकता है (`workflow_dispatch` पर `main`, OIDC).
  पुल अनुरोध की जाँचों के लिए Azure क्रेडेंशियल या परिनियोजन आवश्यक नहीं हैं। AKS होस्टिंग वाला पाठ
  (पाठ 8) केवल ऑफ़लाइन कवर किया जाता है: यूनिट टेस्ट और `azd ai agent doctor --local-only`.

CI अपने-आप खोजता है `.py` फ़ाइलों और `azure.yaml` परिभाषाओं को, इसलिए नए नमूने शामिल करने के लिए
वर्कफ़्लो संपादित करने की ज़रूरत नहीं होती। नए टेस्ट सूट के लिए (एक `tests/` फ़ोल्डर के पास `requirements.txt`) में एक प्रविष्टि आवश्यक है
`python-samples` मैट्रिक्स; जुड़ने तक कॉन्ट्रैक्ट टेस्ट विफल रहता है। ऐसा कोड कमिट न करें जो
`py_compile`.

## कमिट के नियम

- स्पष्ट और आदेशात्मक संदेशों वाले, केंद्रित कमिट करें।
- एजेंट की सहायता से किए गए कमिट में सह-लेखक ट्रेलर शामिल करें:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
जनरेट किए गए कैश, वर्चुअल एनवायरनमेंट या `.env` फ़ाइलें कमिट न करें (ये सभी git-ignored हैं).

## विशिष्ट बदलाव कहाँ करें

| बदलाव | स्थान |
|--------|----------|
| पाठ्यक्रम का विवरण / पाठ का टेक्स्ट | `lesson-*/README.md` (केवल स्रोत में—कभी नहीं `translations/`) |
| चलाया जा सकने वाला कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| निर्भरताएँ | `requirements.txt` फ़ाइलें (संस्करण पिन रखें). Dependabot हर हफ़्ते समूहित अपडेट खोलता है; इन्हें तभी मर्ज करें जब पाठ्यक्रम सत्यापन वर्कफ़्लो पास हो |
| पर्यावरण वेरिएबल का दस्तावेज़ीकरण | `.env.example`, पाठ-स्तर की `.env.example` |
| CI / स्थैतिक जाँच | `.github/workflows/` |
| एआई सहायकों के लिए पाठ्यक्रम कौशल | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->