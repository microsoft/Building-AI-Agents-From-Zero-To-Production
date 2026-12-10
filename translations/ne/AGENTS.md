# AGENTS.md

AI कोडिङ एजेन्टहरूका लागि मार्गदर्शन (र मानव योगदानकर्ताहरूका लागि) यस रिपोजिटरीमा काम गर्दै। यदि तपाईं
यहाँ परिवर्तन गर्ने स्वचालित एजेन्ट हुनुहुन्छ भने, पहिले यो फाइल पढ्नुहोस् र यसका निर्देशनहरू पालना गर्नुहोस्।

## यो रिपोजिटरी के हो

**Building AI Agents from Zero to Production** Microsoft को सिकाइ पाठ्यक्रम हो। यसले विकासकर्ताहरूलाई
मा AI एजेन्टहरू डिजाइन गर्न, निर्माण गर्न, मूल्याङ्कन गर्न, डिप्लोय गर्न र सञ्चालन गर्न सिकाउँछ **Microsoft Foundry** प्रयोग गरेर
**Microsoft Agent Framework (MAF)**. यसको सामग्री पाठहरूको क्रमअनुसार व्यवस्थित गरिएको छ, र प्रत्येकमा एउटा
`README.md` र चलाउन मिल्ने Python नमुनाहरू छन्।

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

रूट डकुमेन्टहरू: `README.md` (यहाँबाट सुरु गर्नुहोस्), `MIGRATION-GUIDE.md` (SDK माइग्रेसनसम्बन्धी विवरण), `CHANGELOG.md`.

## मुख्य नियमहरू

1. **कहिल्यै गोप्य जानकारी कमिट नगर्नुहोस्।.** केवल `*.env.example` फाइलहरू ट्र्याक गरिन्छन्; वास्तविक `.env` फाइलहरू
   git-ignored छन्। नमुना वा डकुमेन्टमा endpoint, key, token वा connection string हार्डकोड नगर्नुहोस्।
2. **यी फाइलहरू नछुनुहोस् `translations/` वा `translated_images/`.** यी स्वचालित रूपमा उत्पन्न हुन्छन्
   अनुवाद गर्ने GitHub Action बाट। यी फाइलहरू कहिल्यै हातैले सम्पादन नगर्नुहोस्; स्रोतमा परिवर्तन गर्दा शीर्ष-स्तरका पाठका
   फाइलहरूमा मात्र गर्नुहोस्।
3. **बहिष्कृत मोडेल प्रयोग नगर्नुहोस्.** प्रयोग गर्नुहोस् **`gpt-5.1`** च्याटका लागि/मूल्याङ्कनका लागि र **`gpt-5-codex`** कोडिङका लागि।
   कुनै पनि **परिचय** नगराउनुहोस् `gpt-4o`, `gpt-4.1`, वा अवकाश दिइएको कुनै पनि मोडेल; साथै प्रयोग नगर्नुहोस् *GitHub Models*
   (जुलाई ३०, २०२६ मा बन्द हुँदैछ) — सबै मोडेल Microsoft Foundry मार्फत उपलब्ध गराइन्छन्।
4. **हालको SDK सतह प्रयोग गर्नुहोस्.** नमुनाहरू लक्षित छन् `agent-framework` (मा पिन गरिएको `requirements.txt`)
   सहित `FoundryChatClient` र **Responses API**. पुरानो
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ढाँचाहरू पुनः प्रयोग नगर्नुहोस्।
5. **हालको शब्दावली कायम राख्नुहोस्**: *Microsoft Foundry* ("Azure AI Foundry" होइन), *Microsoft Agent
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

आवश्यकताहरू: **Python 3.12+**, साथै **Azure CLI**, र एउटा **Microsoft Foundry** परियोजनामा पहुँच
डिप्लोय गरिएको GPT-5-शृङ्खलाको मोडेलसहित। प्रत्येक पाठको README मा त्यसका आफ्नै पूर्वापेक्षाहरू र आवश्यक env vars सूचीबद्ध छन्
जुन यसलाई चाहिन्छ (पाठ-स्तरको `.env.example` जहाँ उपलब्ध छ, हेर्नुहोस्).

## नमुनाहरू चलाउने

पाठ-२ का अधिकांश नमुनाहरूले स्थानीय **DevUI** छुट्टै पोर्टमा (उदाहरणका लागि 8090–8096)मा सुरु गर्छन्; A2A
सर्भर पाठ ७ मा पोर्ट 9000 मा सुन्छ। सही आदेशका लागि प्रत्येक नमुनाको docstring/र README हेर्नुहोस्
र पोर्ट। नमुनाहरूले प्रत्यक्ष Foundry endpoint हरूमा अनुरोध गर्ने भएकाले, तिनलाई मान्य `.env` र `az login`.

## परिवर्तनहरू प्रमाणीकरण गर्ने

युनिट-परीक्षणको समूह छैन; प्रमाणीकरण स्थिर र प्रत्यक्ष दुवै हुन्छ:

- **स्थिर जाँच (कमिट गर्नुअघि उत्तीर्ण हुनैपर्छ):** हरेक नमुनालाई byte-compile गर्नुहोस्।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell मा:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown लिङ्कहरू:** CI `static` कामले चलाउँछ `markdown-link-check`
  (कन्फिगरेसन: `.github/workflows/markdown-link-check-config.json`). नयाँ बाह्य लिङ्कहरू
  पुग्न सकिने छन् कि छैनन् (HTTP 200).
- **स्मोक परीक्षण:** `.github/workflows/smoke-test-hosted-agent.yml` AI Smoke Test कार्य चलाउँछ
  डिप्लोय गरिएको hosted agent विरुद्ध (`workflow_dispatch`, OIDC). प्रत्यक्ष agent चलाउन Azure पहुँच आवश्यक हुन्छ।

CI (`static` कामले) स्वचालित रूपमा पत्ता लगाउँछ `.py` फाइलहरू, त्यसैले नयाँ नमुनाहरूलाई
workflow सम्पादन नगरी समेटिन्छ। असफल हुने कोड कमिट नगर्नुहोस् `py_compile`.

## कमिट गर्ने नियमहरू

- स्पष्ट र आदेशात्मक सन्देशसहित केन्द्रित कमिटहरू गर्नुहोस्।
- एजेन्टको सहयोगमा गरिएका कमिटमा सह-लेखकसम्बन्धी trailer समावेश गर्नुहोस्:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- उत्पन्न क्यास, भर्चुअल वातावरण वा `.env` फाइलहरू कमिट नगर्नुहोस् (सबै git-ignored छन्).

## विशेष परिवर्तन कहाँ गर्ने

| परिवर्तन | स्थान |
|--------|----------|
| पाठ्यक्रमको विवरण / पाठको सामग्री | `lesson-*/README.md` (मात्र स्रोत — कहिल्यै `translations/`) |
| चलाउन मिल्ने कोड | `lesson-*/**.py`, `setup_vector_store.py` |
| निर्भरताहरू | `requirements.txt` (संस्करणहरू पिन गरेर राख्नुहोस्) |
| Env var सम्बन्धी डकुमेन्टेसन | `.env.example`, पाठ-स्तरको `.env.example` |
| CI / स्थिर जाँच | `.github/workflows/` |
| AI सहायकहरूका लागि पाठ्यक्रमका सीपहरू | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->