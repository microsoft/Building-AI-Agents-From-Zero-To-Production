# AGENTS.md

AI कोडिङ एजेन्टहरूका लागि मार्गदर्शन (र मानव योगदानकर्ताहरूका लागि) यस रिपोजिटरीमा काम गरिरहेका। यदि तपाईं
यहाँ परिवर्तन गर्ने स्वचालित एजेन्ट हुनुहुन्छ भने, यो फाइल पहिले पढ्नुहोस् र यसका निर्देशनहरू पालना गर्नुहोस्।

## यो रिपोजिटरी के हो

**शून्यदेखि उत्पादनसम्म AI एजेन्टहरू निर्माण गर्ने** Microsoft को सिकाइ पाठ्यक्रम हो। यसले विकासकर्ताहरूलाई
मा AI एजेन्टहरू डिजाइन गर्न, निर्माण गर्न, मूल्याङ्कन गर्न, डिप्लोय गर्न र सञ्चालन गर्न सिकाउँछ **Microsoft Foundry** प्रयोग गरेर
**Microsoft Agent Framework (MAF)**. सामग्री पाठहरूको क्रमका रूपमा व्यवस्थित गरिएको छ, र प्रत्येक पाठमा एउटा
`README.md` र चलाउन मिल्ने Python नमुनाहरू छन्।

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

मूल डकुमेन्टेसन: `README.md` (यहाँबाट सुरु गर्नुहोस्), `MIGRATION-GUIDE.md` (SDK स्थानान्तरणसम्बन्धी विस्तृत जानकारी), `CHANGELOG.md`.

## मुख्य नियमहरू

1. **गोप्य जानकारी कहिल्यै कमिट नगर्नुहोस्.** केवल `*.env.example` फाइलहरू मात्र ट्र्याक गरिन्छन्; वास्तविक `.env` फाइलहरू
   git बाट बेवास्ता गरिएका छन्। नमुना वा डकुमेन्टेसनमा endpoint, key, token वा connection string हार्डकोड नगर्नुहोस्।
2. **छुनुहोस् `translations/` वा `translated_images/`.** यी GitHub Action द्वारा स्वचालित रूपमा सिर्जना गरिन्छन्। तिनलाई कहिल्यै हातैले सम्पादन नगर्नुहोस्; स्रोत परिवर्तनहरू зөвхөн शीर्ष तहका पाठका
   फाइलहरूमा मात्र गर्नुहोस्।
   फाइलहरूमा मात्र गर्नुहोस्।
3. **बहिष्कृत मोडेलहरू प्रयोग नगर्नुहोस्.** प्रयोग गर्नुहोस् **`gpt-5.1`** च्याटका लागि/मूल्याङ्कनका लागि र **`gpt-5-codex`** कोडिङका लागि।
   प्रयोगमा **नल्याउनुहोस्** प्रयोगमा ल्याउनुहोस् `gpt-4o`, `gpt-4.1`, वा कुनै पनि अवकाशप्राप्त मोडेल प्रयोगमा नल्याउनुहोस्, र प्रयोग नगर्नुहोस् *GitHub Models*
   (जुलाई ३०, २०२६ मा अवकाशप्राप्त) — सबै मोडेल Microsoft Foundry मार्फत उपलब्ध गराइन्छन्। मोडेलहरू यस तालिकाअनुसार अवकाशप्राप्त हुन्छन्:
   [Learn मा प्रकाशित तालिका](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   १० डिसेम्बर २०२६ सम्मको अवस्थाअनुसार, `gpt-5-codex` १७ मार्च २०२७ मा अवकाशप्राप्त हुन्छ र `gpt-5.1` १३ जुलाई २०२७ मा। साप्ताहिक
   `check_model_lifecycle.py` कार्यले १८० दिनअघि चेतावनी दिन्छ र ६० दिनअघि असफल हुन्छ। यस्तो हुँदा प्रतिस्थापन मोडेल डिप्लोय गर्नुहोस्, पूर्वनिर्धारित सेटिङहरू परिवर्तन गर्नुहोस्,
   प्रतिस्थापन डिप्लोय गर्नुहोस्, पूर्वनिर्धारित सेटिङहरू परिवर्तन गर्नुहोस्, `.env.example` फाइलहरू, `azure.yaml` र डकुमेन्टेसन एकसाथ अद्यावधिक गर्नुहोस्, अनि मर्ज गर्नुअघि
   पाठहरूको प्रत्यक्ष जाँच फेरि गर्नुहोस्।
4. **हालको SDK इन्टरफेस प्रयोग गर्नुहोस्.** नमुनाहरूले Agent Framework का कम्पोनेन्ट प्याकेजहरू प्रयोग गर्छन्, जुन `requirements.txt`
   सँग `FoundryChatClient` र **Responses API**. पुराना
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ढाँचाहरू फेरि नल्याउनुहोस्।
5. **हालको शब्दावली कायम राख्नुहोस्**: *Microsoft Foundry* (“Azure AI Foundry” होइन), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *आफ्नै AKS क्लस्टरमा होस्ट गरिएको एजेन्ट (आफ्नै AKS प्रयोग गर्नुहोस्, पूर्वावलोकन)*.

## सेटअप

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

आवश्यकताहरू: **Python 3.12+**, र **Azure CLI**, र पहुँच **Microsoft Foundry** परियोजनामा
डिप्लोय गरिएको GPT-5 शृङ्खलाको मोडेलसहित। प्रत्येक पाठको README मा त्यसका आफ्नै पूर्वापेक्षा र आवश्यक वातावरणीय चरहरू सूचीबद्ध छन्
यसलाई चाहिने (पाठ-स्तरको `.env.example` उपलब्ध भएमा हेर्नुहोस्).

## नमुनाहरू चलाउने

पाठ २ का अधिकांश नमुनाले स्थानीय **DevUI** समर्पित पोर्टमा (उदाहरणका लागि 8090–8096); A2A
पाठ ७ को सर्भरले 9000 पोर्टमा सुन्छ। ठ्याक्कै कुन आदेश/र पोर्ट हो भन्ने जानकारीका लागि नमुनाको docstring र README हेर्नुहोस्। नमुनाहरूले प्रत्यक्ष Foundry endpoint मा कल गर्ने भएकाले, तिनलाई मान्य
र `.env` आवश्यक हुन्छ। `az login`.

## परिवर्तनहरू प्रमाणीकरण गर्ने

प्रयोग गर्नुहोस् [README मा भएका प्रमाणीकरण आदेशहरू](./README.md#validate-the-samples).
प्रत्येक Python contract suite त्यसकै वातावरणमा चलाउनुहोस् `requirements.txt`.

- **स्थिर जाँच (कमिट गर्नुअघि सफल हुनुपर्छ):** प्रत्येक नमुनालाई byte-compile गर्नुहोस्।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell मा:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown लिङ्कहरू:** CI ले स्रोतका सबै Markdown लाई lychee प्रयोग गरेर जाँच्छ। स्थानीय एङ्करहरू अफलाइन जाँच्नुहोस्
  र सार्वजनिक लिङ्कहरू यसबाट जाँच्नुहोस् `.github/lychee.toml`.
- **अफलाइन contract परीक्षणहरू:** `tests/test_repository_contracts.py` azd ले कुनै
  `azure.yaml` हराइरहेको परियोजना, प्रवेशबिन्दु वा Dockerfile लाई जनाउँदा, README वा
  `.env.example` मा उल्लेख नभएको चर पढ्दा, वा CI म्याट्रिक्समा परीक्षण सुइट छुट्दा बिल्ड असफल बनाउँछ। यसले स्रोतहरूमा
  अवकाशप्राप्त मोडेल, पुराना क्लाइन्ट, GitHub Models endpoint तथा प्रत्यक्ष पहिचानकर्ता वा गोप्य जानकारी पनि खोज्छ। यसका
  सन्देशमा फाइल र नियमको नाम हुन्छ, मिलेको मान हुँदैन।
- **azd परिभाषाहरू र डकुमेन्ट गरिएका आदेशहरू:** को `manifests` CI job ले सूचीबद्ध azd एक्सटेन्सनहरू स्थापना गर्छ
  मा `.github/azd-extensions.txt`चलाउँछ `azd ai agent doctor --local-only` हरेक `azure.yaml` मा भेटिएका
  र चलाउँछ `python .github/scripts/check_azd_docs.py`जसले Markdown उदाहरण र
  GitHub Actions `run:` का आदेशहरू जाँच्छ `azd` इन्स्टल गरिएको CLI मा नभएका आदेश, उप-आदेश र फ्ल्यागहरू। Pull request ले पिन गरिएका azd र
  एक्सटेन्सन संस्करणहरू प्रयोग गर्छ; साप्ताहिक तालिकाले नयाँतम रिलिज पनि चलाउँछ
  एक्सटेन्सन संस्करणहरू; साप्ताहिक तालिकाले नयाँतम रिलिज पनि चलाउँछ (`azd ext install
  microsoft.foundry`)त्यसैले माथिल्लो स्रोतमा भएको परिवर्तन सिक्नेहरूकहाँ पुग्नुअघि त्यहाँ देखिन्छ। कोड ब्लकभन्दा अघिल्लो पङ्क्तिमा
  `docs-check: skip` राख्नुहोस्, ताकि जानाजानी राखिएको पुरानो आदेशको उदाहरणलाई छुट दिइयोस्।
  स्थानीय रूपमा उही एक्सटेन्सनहरू स्थापना गर्नुहोस्, त्यसपछि रिपोजिटरीको मूल डाइरेक्टरीबाट स्क्रिप्ट चलाउनुहोस्।
- **मोडेलको जीवनचक्र:** साप्ताहिक तालिका र म्यानुअल रूपमा चलाइएका कार्यहरूमा (pull request मा होइन, किनकि यसले पढ्छ
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ले स्रोतहरूमा प्रयोग भएका प्रत्येक मोडेलको नाम पत्ता लगाउँछ
  र Learn को अवकाश तालिकासँग तुलना गर्छ। यसले अवकाश हुनुभन्दा १८० दिनअघि चेतावनी दिन्छ र ६० दिनअघि, वा मोडेल अवकाशप्राप्त भएपछि, असफल हुन्छ। पाठ्यक्रमले निषेध गरेका मोडेललाई बेवास्ता गरिन्छ।
  स्रोतहरूमा प्रयोग भएका प्रत्येक मोडेलको नाम पत्ता लगाउँछ र Learn को अवकाश तालिकासँग तुलना गर्छ। यसले अवकाश हुनुभन्दा १८० दिनअघि चेतावनी दिन्छ र ६० दिनअघि, वा मोडेल अवकाशप्राप्त भएपछि, असफल हुन्छ। पाठ्यक्रमले निषेध गरेका मोडेललाई बेवास्ता गरिन्छ।
- **स्मोक परीक्षण:** `.github/workflows/smoke-test-hosted-agent.yml` पहिलेबाट उपलब्ध होस्ट गरिएको
  पूर्वनिर्धारित prompt, वा managed harness deployment सुरु गर्न सक्छ (`workflow_dispatch` मा `main`, OIDC).
  PR जाँचका लागि Azure प्रमाणपत्र वा deployment आवश्यक पर्दैन। AKS होस्टिङसम्बन्धी पाठ
  (पाठ ८) अफलाइन रूपमा मात्र समेटिएको छ: unit परीक्षण र `azd ai agent doctor --local-only`.

CI ले आफैँ पत्ता लगाउँछ `.py` फाइलहरू र `azure.yaml` परिभाषाहरू, त्यसैले नयाँ नमुनाहरूलाई workflow सम्पादन नगरी जाँचमा समेटिन्छ। नयाँ परीक्षण सुइट
नयाँ परीक्षण सुइट (एउटा `tests/` को छेउमा रहेको फोल्डर `requirements.txt`) मा एउटा प्रविष्टि चाहिन्छ
`python-samples` म्याट्रिक्समा; थपिएसम्म contract परीक्षण असफल हुन्छ। असफल हुने कोड कमिट नगर्नुहोस्
`py_compile`.

## कमिटसम्बन्धी परम्पराहरू

- स्पष्ट र आज्ञार्थी सन्देशसहित केन्द्रित कमिटहरू लेख्नुहोस्।
- एजेन्टको सहयोगमा गरिएका कमिटमा सह-लेखकको trailer समावेश गर्नुहोस्:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
सिर्जना गरिएका cache, virtual environment वा `.env` फाइलहरू कमिट नगर्नुहोस् (सबै git ले बेवास्ता गर्ने).

## विशेष परिवर्तनहरू कहाँ गर्ने

| परिवर्तन | स्थान |
|--------|----------|
| पाठ्यक्रमको विवरण / पाठको पाठ्यसामग्री | `lesson-*/README.md` (स्रोतमा मात्र — कहिल्यै होइन `translations/`) |
| चलाउन मिल्ने कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| निर्भरताहरू | `requirements.txt` फाइलहरू (संस्करणहरू पिन गरेर राख्नुहोस्). Dependabot ले साप्ताहिक रूपमा समूहगत अद्यावधिकहरू खोल्छ; पाठ्यक्रमको प्रमाणीकरण workflow सफल भएपछि मात्र तिनलाई मर्ज गर्नुहोस् |
| वातावरणीय चरको डकुमेन्टेसन | `.env.example`, पाठ-स्तरको `.env.example` |
| CI / स्थिर जाँच | `.github/workflows/` |
| AI सहायकहरूका लागि पाठ्यक्रमका सीपहरू | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->