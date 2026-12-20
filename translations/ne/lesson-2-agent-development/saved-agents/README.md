# एउटै onboarding कार्यलाई दुईवटा Foundry prompt runtime मा चलाउनुहोस्

एउटा [सुरक्षित गरिएको prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) को तपाईंको Foundry project मा नाम र संस्करण हुन्छ। Foundry ले यसका निर्देशनहरू चलाउँछ। यो Lesson 2 को DevUI नमुनाभन्दा फरक छ, जहाँ Python ले model call हरू सञ्चालन गर्छ, र [Lesson 4 को hosted agent](../../lesson-4-agentdeployment/README.md)भन्दा पनि फरक छ, जहाँ Foundry ले चलाउँछ **तपाईंको कोड**.

| यो प्रयास गर्नुहोस् | के हेर्ने |
| --- | --- |
| [पूर्वनिर्धारित prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | संस्करणयुक्त agent ले checklist सम्बन्धी प्रश्नको जवाफ दिन्छ। कुनै container, अनुकूल orchestration वा harness उपकरण आवश्यक पर्दैन। |
| [Microsoft Copilot harness (पूर्वावलोकन)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | यो अझै पनि prompt agent नै हो। यसले checklist लाई आफ्नो व्यवस्थापित workspace मा लेख्न र अर्को चरणमा पढ्न सक्छ। चलाउन Docker image वा स्थानीय harness आवश्यक पर्दैन। |

## १. पूर्वनिर्धारित prompt agent सिर्जना गर्नुहोस्

स्थापना गर्नुहोस् [रुट requirements](../../../../requirements.txt), साइन इन गर्नुहोस् `az login`, र प्रतिलिपि गर्नुहोस् [`.env.example`](../../../../.env.example) मा `.env` repository को रुटमा। सेट गर्नुहोस् `FOUNDRY_PROJECT_ENDPOINT` र `FOUNDRY_MODEL` आफ्नो **project** endpoint र **deployment नाम**. तपाईंको पहिचानलाई उक्त project मा **Foundry User** पहुँच आवश्यक छ।

repository को रुटबाट:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

खोज्नुहोस् `Created onboarding-…, version …` पछि खाली नभएको checklist आएको हुनुपर्छ। स्क्रिप्टले अद्वितीय नाम भएको agent सिर्जना गर्छ, एउटा conversation सुरु गर्छ, agent को Responses endpoint मा कल गर्छ, र बाहिरिँदा conversation तथा नमुना agent मेटाउँछ। SDK को `allow_preview=True` ले सक्षम बनाउँछ **agent-सीमित client**; ; यसले Copilot harness सक्षम गर्दैन। यो कलमा model प्रयोग शुल्क लाग्छ। सफाइ हुनुअघि नै प्रक्रिया रोक्नुभयो भने Foundry मा छापिएको नमुना agent मात्र मेटाउनुहोस्।

## २. व्यवस्थापित Copilot harness प्रयोग गरेर हेर्नुहोस् (सार्वजनिक पूर्वावलोकन)

प्रयोग गर्नुहोस् **नयाँ agent नाम**: यस पूर्वावलोकन अवधिमा अवस्थित agent संस्करण परिवर्तन गरेर harness थप्न वा हटाउन सक्नुहुन्न। पहिले जाँच गर्नुहोस् [समर्थित क्षेत्र र model हरू](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) । Deployment ले reasoning र tool calling समर्थन गर्नुपर्छ; आफ्नै model ल्याउने deployment हरू समर्थित छैनन्। यस पूर्वावलोकनमा production SLA छैन।

प्रयोग गर्नुहोस् **अवस्थित learning project** र model deployment। स्थापना गर्नुहोस् [azd र Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), साइन इन गर्नुहोस् `azd auth login`, र टर्मिनलमा खोल्नुहोस् `managed-harness` । त्यो shell का लागि पूर्वावलोकन सक्षम गर्नुहोस्:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash मा, प्रयोग गर्नुहोस् `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`। azd वातावरण स्पष्ट रूपमा सेट गर्नुहोस्: यो repository को Python `.env`भन्दा अलग हो। तलका placeholder हरूलाई आफ्ना अवस्थित मानले बदल्नुहोस्। यदि `onboarding-checklist` पहिल्यै प्रयोगमा छ भने, deployment गर्नुअघि service को `name` लाई `azure.yaml` मा नयाँ नाम दिनुहोस्।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

प्रकाशित संस्करण जाँच गर्नुहोस्: यसको परिभाषामा `kind: prompt`, `harness.type: microsoft_copilot_preview`हुनुपर्छ, र harness toolset मा file पढ्ने/र लेख्ने सुविधा मात्र सक्षम हुनुपर्छ। उदाहरणलाई shell, web access, subagent वा tool connection आवश्यक पर्दैन।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

फाइल लेखिएको दाबी मात्र होइन, response trace मा file operation हरू खोज्नुहोस्। SDK output मा, ती `function_call` जस्ता item हुन् `create` र `view`; प्रत्येकपछि एउटा `function_call_output`आउँछ। दोस्रो चरणले **उही conversation**. प्रयोग गर्नुपर्छ। नयाँ conversation ले छुट्टै workspace पाउँछ र फाइल देख्न सक्दैन; यो स्थायी document storage होइन। SDK कोडमा प्रत्येक request का लागि agent को **को** Responses endpoint र स्पष्ट conversation प्रयोग गर्नुहोस्। यहाँ project-स्तरको Responses endpoint त्यसको विकल्प होइन।

Checklist लाई पाठका रूपमा फेरि पढ्नु, डाउनलोड गर्न मिल्ने फाइल फर्काउनु भन्दा फरक कुरा हो। सिर्जना गरिएका फाइल फर्काउन वा Toolbox प्रयोग गर्न **agent पहिचानलाई** पनि project मा Foundry User आवश्यक हुन्छ; यो अनुमति developer लाई मात्र दिनु पर्याप्त हुँदैन। यस प्रयोगशालालाई यीमध्ये कुनै पनि क्षमता चाहिँदैन।

काम सकिएपछि, यो उदाहरणको डाइरेक्टरीमा `azd ai agent delete` चलाउनुहोस्। पुष्टि गर्ने prompt मा लक्ष्यको नाम जाँच्नुहोस्; **नगर्नुहोस्** साझा project वा resource group मेटाउनुहोस्। स्क्रिप्टमा, `--no-prompt` लाई पनि `--force` स्पष्ट सहमतिको रूपमा आवश्यक पर्छ। हेर्नुहोस् [Copilot harness प्रयोग गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) हालका tool, file, identity र preview सीमाहरूबारे जानकारीका लागि।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->