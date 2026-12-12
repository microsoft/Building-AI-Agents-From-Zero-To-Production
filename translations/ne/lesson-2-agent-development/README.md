# पाठ २: एजेन्ट विकास

पाठ १ मा तपाईंले अनबोर्डिङसम्बन्धी प्रश्नहरूलाई उपकरणहरूसँग मिलाउनुभयो। यहाँ तपाईंले आफ्नो पहिलो स्थानीय एजेन्ट कन्फिगर गर्नुहुनेछ, कर्मचारी निर्देशिकासँग उत्तर रुजु गर्नुहुनेछ, र संयोजकले अनुरोध विशेषज्ञलाई कसरी सुम्पन्छ भन्ने देख्नुहुनेछ।

## उपकरण र सेटअप निर्देशनहरू

### Microsoft Foundry

यी नमुनाहरू तपाईंको Python प्रक्रियामा चल्छन् र [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) मोडेल इन्फरेन्स र होस्ट गरिएका उपकरणहरूका लागि प्रयोग गर्छन्। तिनीहरूको DevUI खोल्दा एजेन्ट डिप्लोय हुँदैन। सन्देश पठाउँदा र फाइलहरू भण्डारण गर्दा शुल्क लाग्न सक्छ।

### OpenAI मोडेलहरू

यस पाठ्यक्रमका एजेन्ट कोड नमुनाहरू OpenAI मोडेलहरू प्रयोग गर्न सेटअप गरिएका छन्, जुन [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

पालना गर्नुहोस् [Microsoft Foundry स्रोतहरू सेटअप गर्नुहोस्](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) डिप्लोय गर्न `gpt-5.1` च्याटका लागि। कोडिङसम्बन्धी अनुरोधहरूका लागि, यही परियोजनामा `gpt-5-codex` पनि डिप्लोय गर्नुहोस्। **डिप्लोयमेन्टका नामहरू**, लेख्नुहोस्; यी नामहरू मोडेलका नामसँग मिल्नैपर्छ भन्ने छैन।

### Microsoft Agent Framework

पहिले उल्लेख गरेझैँ, हामी [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) लाई हाम्रा AI एजेन्टहरू सिर्जना गर्न र सञ्चालन संयोजन गर्न प्रयोग गर्नेछौँ।

रिपोजिटरीको मूल डाइरेक्टरीबाट **Python 3.12 वा पछिल्लो संस्करण** प्रयोग गरेर भर्चुअल वातावरण बनाउनुहोस् र सक्रिय गर्नुहोस्। त्यसपछि पाठ्यक्रमका निश्चित गरिएका प्याकेजहरू स्थापना गर्नुहोस्:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure मा प्रमाणीकरण गर्नुहोस्

एजेन्टहरूले तपाईंका Azure CLI प्रमाणपत्रहरू प्रयोग गरेर Microsoft Foundry मा प्रमाणीकरण गर्छन्
(`AzureCliCredential`)त्यसैले कुनै पनि नमुना चलाउनुअघि साइन इन गर्नुपर्छ:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

तपाईंको खातामा Foundry परियोजनाका लागि **Foundry User** भूमिका छ भनी सुनिश्चित गर्नुहोस्, ताकि यसले एजेन्टहरू बनाउन
र परीक्षण गर्न सकोस्। यस भूमिकालाई पहिले **Azure AI User**; भनिन्थ्यो; यसको भूमिका ID र मुख्य
अनुमतिहरू परिवर्तन भएका छैनन्। नाम परिवर्तनको क्रममा पोर्टलमा पुरानै नाम देखिएमा हेर्नुहोस् [Foundry भूमिका-आधारित पहुँच नियन्त्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
।

### .env चलहरू सेटअप गर्नुहोस्

यस पाठ्यक्रमका कोड नमुनाहरू चलाउन, तपाईंले यस परियोजनाको मूल डाइरेक्टरीमा `.env` फाइल 

बनाउनुपर्छ। सजिलोका लागि, उपलब्ध गराइएको `.env.example` फाइलको प्रतिलिपि बनाउन सक्नुहुन्छ:

```bash
cp .env.example .env
``` 

यी डिप्लोयमेन्ट सेटिङहरू भर्नुहोस्:

| चल | यसको अर्थ | कहाँ फेला पार्ने |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | तपाईंको Foundry **परियोजनाको** एन्डपोइन्ट, जसको अन्त्य `/api/projects/<project>` | Foundry पोर्टल → तपाईंको परियोजना → **अवलोकन** → *एन्डपोइन्टहरू* |
| `FOUNDRY_MODEL` | तपाईंका एजेन्टहरू चल्ने मोडेल डिप्लोयमेन्टको नाम (उदाहरणका लागि `gpt-5.1`) | Foundry पोर्टल → **मोडेलहरू + एन्डपोइन्टहरू** |
| `FOUNDRY_CODING_MODEL` | कोडिङका लागि प्रयोग हुने डिप्लोयमेन्ट (पूर्वनिर्धारित रूपमा `gpt-5-codex`) | उही परियोजना → **मोडेलहरू + एन्डपोइन्टहरू** |

### कर्मचारी भेक्टर स्टोर सिर्जना गर्नुहोस्

कर्मचारी एजेन्ट, हस्तान्तरण कार्यप्रवाह र पाठ ३ ले
Microsoft Foundry **भेक्टर स्टोरमा**. राखिएको कर्मचारी निर्देशिका खोज्छन्। यसलाई एक पटक सिर्जना गर्नुहोस् र यसले देखाउने ID आफ्नो `.env`
मा `VECTOR_STORE_ID` (रिपोजिटरीको मूल डाइरेक्टरीबाट चलाउनुहोस्, ताकि यसले तपाईंको `.env`):

```bash
python setup_vector_store.py
```

दुवै सेटअप प्रविष्टि बिन्दुले एउटै [`data/employees.md`](../data/employees.md) अपलोड गरेर नयाँ स्टोर बनाउँछन्; एउटा मात्र चलाउनुहोस्। आफ्नै भण्डारण खाता प्रयोग गर्दै हुनुहुन्छ भने, [फाइल खोज्ने अनुमतिहरू](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)जाँच्नुहोस्, जसमा **Storage Blob Data Contributor** अपलोडका लागि आवश्यक अनुमति पनि पर्छ।

### नमुना चलाउनुहोस्

प्रत्येक एजेन्टले आफ्नै स्थानीय DevUI चलाउँछ। उदाहरणका लागि:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

खोल्नुहोस् `http://localhost:8090`। DevUI ले bearer token मागेमा, आफ्नो Azure वा GitHub प्रमाणपत्र होइन, टर्मिनलबाट **स्थानीय DevUI टोकन** टाँस्नुहोस्। “AI Engineering Team को व्यवस्थापक को हुनुहुन्छ?” भनेर सोध्नुहोस् र उत्तर [`data/employees.md`](../data/employees.md)सँग रुजु गर्नुहोस्। Ctrl+C थिचेर सर्भर रोक्नुहोस्। पाठ ३ का लागि भेक्टर स्टोर फेरि प्रयोग गर्नुहोस्; पाठ्यक्रम सकिएपछि यसलाई र अपलोड गरिएको फाइललाई परियोजनाबाट हटाउनुहोस्।

## यस पाठका एजेन्टहरू

प्रत्येक नमुना Microsoft Agent Framework प्रयोग गरेर बनाइएको स्वायत्त एजेन्ट हो। यी सबैले मिलेर
तपाईंले तयार पारेका परिदृश्यहरू कार्यान्वयन गर्छन् [पाठ १](../lesson-1-agent-design/README.md):

| नमुना | पाठ १ को परिदृश्य | प्रयोग गरिएको उपकरण | पोर्ट |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | परिदृश्य १ — कर्मचारी खोज | Foundry मा होस्ट गरिएको **फाइल खोज** भेक्टर स्टोरमा | 8090 |
| `task-recommendation-agent.py` | परिदृश्य २ — कार्य सिफारिस | **GitHub MCP** सर्भर (होस्ट गरिएको MCP उपकरण) | 8095 |
| `azure-learning-agent.py` | परिदृश्य ३ — कोड सहायक (अनुसन्धान) | **Microsoft Learn MCP** सर्भर (होस्ट गरिएको MCP उपकरण) | 8092 |
| `coding-agent.py` | परिदृश्य ३ — कोड सहायक (कोड) | कोडिङ मोडेल सिधै; Code Interpreter उपकरण छैन | 8093 |
| `learning-recommendation-agent.py` | सहायक एजेन्ट | Learn MCP + तर्क क्षमता | 8091 |
| `agent-orchestration.py` | मानिस, सिकाइ र कोडिङसम्बन्धी प्रश्नहरू मार्गनिर्देशन गर्छ (GitHub कल गर्दैन) | बहु-एजेन्ट **हस्तान्तरण** समन्वय | 8094 |

हस्तान्तरण गरेर हेर्न, चलाउनुहोस् `python lesson-2-agent-development/agent-orchestration.py` र पोर्ट 8094 खोल्नुहोस्। “HTTP-triggered Azure Function को Python उदाहरण देखाउनुहोस्” भनेर सोध्नुहोस्। पहिले कागजातका लागि अनुरोध सिकाइ एजेन्टलाई, त्यसपछि कोडको नमुनाका लागि कोडिङ एजेन्टलाई हस्तान्तरण भएको हेर्नुहोस्। आफूले चलाउनुअघि तयार गरिएको कोड जाँच्नुहोस्।

> **कार्य सिफारिस एजेन्टबारे टिप्पणी.** `task-recommendation-agent.py` लाई
> `GITHUB_PERSONAL_ACCESS_TOKEN` मा एउटा चाहिन्छ `.env` (यहाँ एउटा सिर्जना गर्नुहोस्
> <https://github.com/settings/personal-access-tokens/new>)। यसले तपाईंले निर्दिष्ट गरेको रिपोजिटरीका विकासकर्ताका हालका
> GitHub कमिटहरू र खुला इश्यूहरू पढ्छ। केवल पढ्न मिल्ने अधिकार भएको, छोटो समयका लागि मान्य
> टोकन प्रयोग गर्नुहोस्, जसलाई **Contents** र **Issues** को पहुँच चाहिएका रिपोजिटरीहरूमा मात्र दिनुहोस्।
> एजेन्टले टोकन Foundry हुँदै GitHub मा पठाउँछ। यसलाई DevUI मा टाँस्नु हुँदैन।

यी प्रक्रियाभित्र चल्ने एजेन्टहरूलाई Foundry मा संस्करणसहितको स्रोतसँग तुलना गर्न, जारी राख्नुहोस् [सुरक्षित गरिएका prompt agent र Microsoft Copilot harness का उदाहरणहरू](./saved-agents/README.md)। प्रयोगकर्तालाई टाइप गर्नुको सट्टा एजेन्टसँग कुरा गर्न दिन, हेर्नुहोस् [पाठ ११: आवाज एजेन्टहरू](../lesson-11-voice-agents/README.md).

## स्रोतहरू

- [Foundry Agent Service को परिचय](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service मा prompt agent हरू](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agent हरूसँग Microsoft Copilot harness प्रयोग गर्नुहोस् (पूर्वावलोकन)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness को घोषणा र होस्ट गरिएका एजेन्टहरूको लचिलोपन](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio मा Microsoft Copilot harness द्वारा सञ्चालित एजेन्टहरू](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot का लागि declarative र custom engine एजेन्टहरू तुलना गर्नुहोस्](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework लाई Foundry Agent Service सँग एकीकृत गर्नुहोस्](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry मा भूमिका-आधारित पहुँच नियन्त्रण](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->