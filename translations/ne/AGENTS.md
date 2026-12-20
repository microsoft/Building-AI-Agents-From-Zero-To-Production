# AGENTS.md

AI कोडिङ एजेन्टहरूका लागि मार्गदर्शन (र मानव योगदानकर्ताहरूका लागि) यस रिपोजिटरीमा काम गर्दै हुनुहुन्छ। यदि तपाईं
यहाँ परिवर्तन गर्ने स्वचालित एजेन्ट हुनुहुन्छ भने, पहिले यो फाइल पढ्नुहोस् र यसका निर्देशनहरू पालना गर्नुहोस्।

## यो रिपोजिटरी के हो

**शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण** Microsoft को सिकाइ पाठ्यक्रम हो। यसले विकासकर्ताहरूलाई
AI एजेन्टहरू डिजाइन, निर्माण, मूल्याङ्कन, डिप्लोय र सञ्चालन गर्न **Microsoft Foundry** मा
**Microsoft Agent Framework (MAF)**. प्रत्येक पाठमा व्यवस्थित गरिएको पाठ्यक्रम सामग्री हो, जसमा
`README.md` र चलाउन मिल्ने Python नमुनाहरू समावेश छन्।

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

रूटका कागजातहरू: `README.md` (यहाँबाट सुरु गर्नुहोस्), `MIGRATION-GUIDE.md` (SDK स्थानान्तरणसम्बन्धी विवरण), `CHANGELOG.md`.

## मुख्य नियमहरू

1. **गोप्य जानकारी कहिल्यै commit नगर्नुहोस्.** केवल `*.env.example` फाइलहरू मात्र ट्र्याक गरिन्छन्; वास्तविक `.env` फाइलहरू
   git द्वारा बेवास्ता गरिएका हुन्छन्। नमुना वा कागजातमा endpoint, key, token वा connection string हार्डकोड नगर्नुहोस्।
2. **यी फाइलहरू परिवर्तन नगर्नुहोस् `translations/` वा `translated_images/`.** यी फाइलहरू स्वचालित रूपमा
   अनुवादसम्बन्धी GitHub Action द्वारा उत्पन्न गरिन्छन्। तिनलाई हातैले सम्पादन नगर्नुहोस्; स्रोतमा परिवर्तनहरू माथिल्लो तहका पाठका
   फाइलहरूमा मात्र गर्नुहोस्।
3. **बहिष्कृत मोडेलहरू प्रयोग नगर्नुहोस्.** प्रयोग गर्नुहोस् **`gpt-5.1`** च्याटका लागि/मूल्याङ्कनका लागि र **`gpt-5-codex`** कोडिङका लागि।
   कुनै पनि **बहिष्कृत** मोडेल प्रयोगमा नल्याउनुहोस् `gpt-4o`, `gpt-4.1`, वा अन्य कुनै अवकाशप्राप्त मोडेल प्रयोग नगर्नुहोस्, र *GitHub Models*
   (जुलाई ३०, २०२६ मा अवकाशप्राप्त भएको) — सबै मोडेलहरू Microsoft Foundry मार्फत उपलब्ध गराइन्छन्। मोडेलहरू
   [Learn मा प्रकाशित तालिकाअनुसार](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   १० डिसेम्बर २०२६ सम्मको अवस्थाअनुसार, `gpt-5-codex` १७ मार्च २०२७ मा अवकाशप्राप्त हुनेछ र `gpt-5.1` १३ जुलाई २०२७ मा अवकाशप्राप्त हुनेछ। साप्ताहिक
   `check_model_lifecycle.py` जाँचले १८० दिनअघि चेतावनी दिन्छ र ६० दिनअघि असफल हुन्छ। यस्तो भएमा,
   प्रतिस्थापन मोडेल डिप्लोय गर्नुहोस्, पूर्वनिर्धारित मानहरू परिवर्तन गर्नुहोस्, `.env.example` फाइलहरू `azure.yaml` र कागजातहरू एकैसाथ अद्यावधिक गर्नुहोस्, अनि मर्ज गर्नुअघि
   पाठहरूका प्रत्यक्ष जाँचहरू दोहोर्‍याउनुहोस्।
4. **हालको SDK इन्टरफेस प्रयोग गर्नुहोस्.** नमुना परियोजनाहरूले Agent Framework का ती कम्पोनेन्ट प्याकेजहरूलाई लक्षित गर्छन् जुन `requirements.txt`
   मा संस्करण निश्चित गरी राखिएका छन्, `FoundryChatClient` साथै **Responses API**. पुराना
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ढाँचाहरू पुनः प्रयोग नगर्नुहोस्।
5. **हालको शब्दावली कायम राख्नुहोस्**: *Microsoft Foundry* ("Azure AI Foundry" होइन), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *तपाईंको आफ्नै AKS क्लस्टरमा होस्ट गरिएको एजेन्ट (आफ्नै AKS प्रयोग गर्नुहोस्, पूर्वावलोकन)*.

## सेटअप

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

आवश्यकताहरू: **Python 3.12+**, र **Azure CLI**, साथै **Microsoft Foundry** परियोजनामा पहुँच
डिप्लोय गरिएको GPT-5-शृङ्खलाको मोडेलसहित। प्रत्येक पाठको README मा त्यसका आफ्नै पूर्वआवश्यकताहरू र आवश्यक वातावरणीय चरहरू सूचीबद्ध छन्
त्यसलाई चाहिने (पाठ-स्तरको `.env.example` जहाँ उपलब्ध छ).

## नमुना चलाउने

पाठ-२ का अधिकांश नमुनाले स्थानीय **DevUI** लाई छुट्टै पोर्टमा सुरु गर्छन् (उदाहरणका लागि 8090–8096); A2A
पाठ ७ को सर्भरले पोर्ट 9000 मा सुन्छ। प्रत्येक नमुनाको docstring/र README मा ठ्याक्कै कुन आदेश
र पोर्ट प्रयोग गर्ने भनेर जाँच्नुहोस्। नमुनाहरूले सक्रिय Foundry endpoint मा अनुरोध गर्ने भएकाले, तिनलाई मान्य `.env` र `az login`.

## परिवर्तनहरू मान्यकरण

प्रयोग गर्नुहोस् [README मा भएका मान्यकरण आदेशहरू](./README.md#validate-the-samples).
प्रत्येक Python अनुबन्ध परीक्षण त्यसकै आफ्नै वातावरणमा `requirements.txt`.

- **स्थिर जाँच (commit गर्नुअघि सफल हुनुपर्छ):** प्रत्येक नमुनालाई byte-compile गर्नुहोस्।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell मा:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown लिङ्कहरू:** CI ले lychee प्रयोग गरेर स्रोतका सबै Markdown जाँच गर्छ। स्थानीय एङ्करहरू अफलाइनमा जाँच्नुहोस्
  र सार्वजनिक लिङ्कहरू `.github/lychee.toml`.
- **अफलाइन अनुबन्ध परीक्षणहरू:** `tests/test_repository_contracts.py` azd ले कुनै
  `azure.yaml` लाई अस्तित्वमा नभएको परियोजना, प्रवेश बिन्दु वा Dockerfile मा लक्षित गरेको, README वा
  `.env.example` मा दस्तावेज नभएको चर पढेको, वा CI म्याट्रिक्समा परीक्षण सुइट नभएको अवस्थामा निर्माण असफल हुन्छ। यसले स्रोतहरूमा
  अवकाशप्राप्त मोडेल, पुराना क्लाइन्ट, GitHub Models endpoint तथा सक्रिय पहिचानकर्ता वा गोप्य जानकारी पनि खोज्छ। यसको
  सन्देशमा फाइल र नियमको नाम हुन्छ, मिलेको मान हुँदैन।
- **azd परिभाषा र दस्तावेजीकृत आदेशहरू:** यो `manifests` CI कामले सूचीकृत azd एक्स्टेन्सनहरू स्थापना गर्छ
  मा `.github/azd-extensions.txt`, `azd ai agent doctor --local-only` प्रत्येक `azure.yaml` मा चलाउँछ
  भेट्टाउँछ, र `python .github/scripts/check_azd_docs.py`चलाउँछ, जसले Markdown उदाहरण र
  GitHub Actions `run:` का लागि निम्न `azd` आदेश, उपआदेश र फ्ल्यागहरू जाँच गर्छ जुन स्थापना गरिएको
  CLI मा उपलब्ध छैनन्। पुल अनुरोधहरूले निश्चित azd र
  एक्स्टेन्सन संस्करणहरू प्रयोग गर्छन्; साप्ताहिक तालिकाले सबैभन्दा नयाँ संस्करण पनि चलाउँछ (`azd ext install
  microsoft.foundry`), त्यसैले माथिल्लो स्रोतमा भएको परिवर्तन सिक्नेहरूमा पुग्नुअघि नै त्यहाँ देखिन्छ। अवकाशप्राप्त आदेशको जानाजानी राखिएको उदाहरणलाई छुट दिन कोड ब्लकभन्दा अघिल्लो लाइनमा
  `docs-check: skip` राख्नुहोस्।
  स्थानीय रूपमा उही एक्स्टेन्सनहरू स्थापना गरेपछि, रिपोजिटरीको मूल फोल्डरबाट स्क्रिप्ट चलाउनुहोस्।
- **मोडेलको जीवनचक्र:** साप्ताहिक तालिका र म्यानुअल रूपमा चलाउँदा (पुल अनुरोधहरूमा होइन, किनकि यसले
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` बाट प्रयोग भएका सबै मोडेलका नामहरू खोज्छ
  स्रोतहरूमा र Learn को अवकाश तालिकासँग तिनको तुलना गर्छ। यसले अवकाश हुनुभन्दा १८० दिनअघि चेतावनी दिन्छ र
  ६० दिनअघि वा मोडेल अवकाशप्राप्त भएपछि असफल हुन्छ। पाठ्यक्रमले निषेध गरेका मोडेलहरूलाई बेवास्ता गरिन्छ।
- **स्मोक परीक्षण:** `.github/workflows/smoke-test-hosted-agent.yml` अस्तित्वमा रहेको होस्ट गरिएको
  पूर्वनिर्धारित प्रम्प्ट वा व्यवस्थापित हार्नेस डिप्लोयमेन्ट प्रयोग गर्न सक्छ (`workflow_dispatch` मा `main`, OIDC).
  PR जाँचका लागि Azure प्रमाणपत्र वा डिप्लोयमेन्ट आवश्यक पर्दैन। AKS होस्टिङसम्बन्धी पाठ
  (पाठ ८) अफलाइनमा मात्र समेटिएको छ: एकाइ परीक्षण र `azd ai agent doctor --local-only`.

CI ले स्वतः पत्ता लगाउँछ `.py` फाइलहरू र `azure.yaml` परिभाषाहरू, त्यसैले नयाँ नमुनाहरूलाई
कार्यप्रवाह सम्पादन नगरीकनै समेटिन्छन्। नयाँ परीक्षण सुइटका लागि (एउटा `tests/` फोल्डरमा, `requirements.txt`) को छेउमा, एउटा प्रविष्टि आवश्यक हुन्छ
`python-samples` म्याट्रिक्समा; अनुबन्ध परीक्षणमा थपिएसम्म त्यो असफल हुन्छ। असफल हुने कोड commit नगर्नुहोस्
`py_compile`.

## Commit गर्ने चलन

- स्पष्ट र आदेशात्मक सन्देश भएका, सीमित दायराका commit गर्नुहोस्।
- एजेन्टको सहयोगमा गरिएका commit मा सह-लेखक ट्रेलर समावेश गर्नुहोस्:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- उत्पन्न क्यास, भर्चुअल वातावरण वा `.env` फाइलहरू commit नगर्नुहोस् (यी सबै git द्वारा बेवास्ता गरिएका हुन्छन्।).

## विशेष परिवर्तन कहाँ गर्ने

| परिवर्तन | स्थान |
|--------|----------|
| पाठ्यक्रमको कथावस्तु / पाठको सामग्री | `lesson-*/README.md` (स्रोतमा मात्र — कहिल्यै `translations/`) |
| चलाउन मिल्ने कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| निर्भरताहरू | `requirements.txt` फाइलहरू (संस्करणहरू निश्चित राख्नुहोस्). Dependabot ले हरेक हप्ता सम्बन्धित अद्यावधिकहरू खोल्छ; पाठ्यक्रमको मान्यकरण कार्यप्रवाह सफल भएपछि मात्र तिनलाई मर्ज गर्नुहोस् |
| वातावरणीय चरसम्बन्धी कागजात | `.env.example`, पाठ-स्तरको `.env.example` |
| CI / स्थिर जाँच | `.github/workflows/` |
| AI सहायकहरूका लागि पाठ्यक्रम सीपहरू | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->