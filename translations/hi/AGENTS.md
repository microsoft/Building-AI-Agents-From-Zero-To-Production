# AGENTS.md

AI कोडिंग एजेंटों के लिए मार्गदर्शन (और मानव योगदानकर्ताओं के लिए) जो इस रिपॉज़िटरी में काम कर रहे हैं। यदि आप यहाँ बदलाव करने वाले
स्वचालित एजेंट हैं, तो पहले यह फ़ाइल पढ़ें और इसका पालन करें।

## यह रिपॉज़िटरी क्या है

**शून्य से प्रोडक्शन तक AI एजेंट बनाना** Microsoft का एक शिक्षण पाठ्यक्रम है। यह डेवलपरों को सिखाता है कि
पर AI एजेंटों को कैसे डिज़ाइन, निर्मित, मूल्यांकित, डिप्लॉय और संचालित किया जाए **Microsoft Foundry** का उपयोग करके
**Microsoft Agent Framework (MAF)**. इसकी सामग्री पाठों की एक श्रृंखला के रूप में व्यवस्थित है, जिनमें से प्रत्येक के साथ
`README.md` और चलाए जा सकने वाले Python नमूने हैं।

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

रूट दस्तावेज़: `README.md` (यहाँ से शुरू करें), `MIGRATION-GUIDE.md` (SDK माइग्रेशन का विवरण), `CHANGELOG.md`.

## मुख्य नियम

1. **कभी भी सीक्रेट कमिट न करें.** केवल `*.env.example` फ़ाइलें ट्रैक की जाती हैं; वास्तविक `.env` फ़ाइलें
   git द्वारा अनदेखी की जाती हैं। नमूनों या दस्तावेज़ों में एंडपॉइंट, कुंजियाँ, टोकन या कनेक्शन स्ट्रिंग हार्डकोड न करें।
2. **इनमें बदलाव न करें `translations/` या `translated_images/`.** ये एक
   अनुवाद GitHub Action द्वारा अपने-आप जनरेट किए जाते हैं। इन्हें कभी हाथ से संपादित न करें; स्रोत में बदलाव केवल शीर्ष-स्तर की पाठ
   फ़ाइलों में करें।
3. **पुराने मॉडल इस्तेमाल न करें.** चैट के लिए **`gpt-5.1`** का उपयोग करें/मूल्यांकन और **`gpt-5-codex`** कोडिंग के लिए।
   न **करें** शामिल `gpt-4o`, `gpt-4.1`करें, या किसी भी रिटायर किए गए मॉडल को; और इसका उपयोग न करें *GitHub Models*
   (30 जुलाई, 2026 को रिटायर हो रहा है) — सभी मॉडल Microsoft Foundry के माध्यम से उपलब्ध कराए जाते हैं।
4. **वर्तमान SDK इंटरफ़ेस का उपयोग करें.** नमूने इस संस्करण को लक्ष्य करते हैं `agent-framework` (में पिन किया गया `requirements.txt`)
   के साथ `FoundryChatClient` और **Responses API**. पुराने
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` पैटर्न दोबारा शामिल न करें।
5. **वर्तमान शब्दावली बनाए रखें**: *Microsoft Foundry* ("Azure AI Foundry" नहीं), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## सेटअप

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

आवश्यकताएँ: **Python 3.12+**, और **Azure CLI**, और एक **Microsoft Foundry** प्रोजेक्ट तक पहुँच
जिसमें GPT-5-सीरीज़ का मॉडल डिप्लॉय किया गया हो। प्रत्येक पाठ की README में उसकी अपनी पूर्वापेक्षाएँ और आवश्यक env vars सूचीबद्ध हैं
जिनकी उसे आवश्यकता है (पाठ-स्तर की जानकारी देखें `.env.example` जहाँ उपलब्ध हो).

## नमूने चलाना

पाठ 2 के अधिकांश नमूने एक स्थानीय **DevUI** को समर्पित पोर्ट पर शुरू करते हैं (उदाहरण के लिए 8090–8096); पाठ 7 का A2A
सर्वर पोर्ट 9000 पर सुनता है। प्रत्येक नमूने की docstring में दिए गए/README में सटीक कमांड
और पोर्ट देखें। चूँकि नमूने लाइव Foundry एंडपॉइंट को कॉल करते हैं, इसलिए उन्हें एक मान्य `.env` और `az login`.

## बदलावों की पुष्टि करना

कोई यूनिट-टेस्ट सूट नहीं है; पुष्टि स्थैतिक जाँच और लाइव परीक्षण से होती है:

- **स्थैतिक जाँच (कमिट करने से पहले पास होनी चाहिए):** हर नमूने को बाइट-कम्पाइल करें।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell पर:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown लिंक:** CI `static` जॉब चलाता है `markdown-link-check`
  (कॉन्फ़िगरेशन: `.github/workflows/markdown-link-check-config.json`). नए बाहरी लिंक की पुष्टि करें कि वे
  खुलते हैं (HTTP 200).
- **स्मोक टेस्ट:** `.github/workflows/smoke-test-hosted-agent.yml` AI Smoke Test एक्शन चलाता है
  डिप्लॉय किए गए होस्टेड एजेंट पर (`workflow_dispatch`, OIDC). लाइव एजेंट चलाने के लिए Azure तक पहुँच आवश्यक है।

CI (`static` जॉब) अपने-आप खोजता है `.py` फ़ाइलों को, इसलिए नए नमूने बिना
वर्कफ़्लो में बदलाव किए शामिल हो जाते हैं। ऐसा कोड कमिट न करें जो विफल हो `py_compile`.

## कमिट संबंधी परंपराएँ

- स्पष्ट, निर्देशात्मक संदेशों के साथ केंद्रित कमिट करें।
- एजेंट की सहायता से किए गए कमिट में सह-लेखक ट्रेलर शामिल करें:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- जनरेट किए गए कैश, वर्चुअल एनवायरनमेंट या `.env` फ़ाइलें कमिट न करें (ये सभी git द्वारा अनदेखी की जाती हैं).

## विशिष्ट बदलाव कहाँ करें

| बदलाव | स्थान |
|--------|----------|
| पाठ्यक्रम का विवरण / पाठ का टेक्स्ट | `lesson-*/README.md` (केवल स्रोत—कभी नहीं `translations/`) |
| चलने योग्य कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| निर्भरताएँ | `requirements.txt` (संस्करण पिन करके रखें) |
| Env var का दस्तावेज़ीकरण | `.env.example`, पाठ-स्तर का `.env.example` |
| CI / स्थैतिक जाँच | `.github/workflows/` |
| AI सहायकों के लिए पाठ्यक्रम कौशल | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
इस दस्तावेज़ का अनुवाद AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) का उपयोग करके किया गया है। जबकि हम सटीकता के लिए प्रयास करते हैं, कृपया ध्यान दें कि स्वचालित अनुवादों में त्रुटियाँ या अशुद्धियाँ हो सकती हैं। मूल दस्तावेज़ अपनी मूल भाषा में ही प्रामाणिक स्रोत माना जाना चाहिए। महत्वपूर्ण जानकारी के लिए, पेशेवर मानव अनुवाद की सिफारिश की जाती है। इस अनुवाद के उपयोग से उत्पन्न किसी भी गलतफहमी या गलत व्याख्या के लिए हम उत्तरदायी नहीं हैं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->