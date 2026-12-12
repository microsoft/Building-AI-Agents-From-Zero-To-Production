# एउटै onboarding कार्यलाई Foundry का दुई prompt runtime मा चलाउनुहोस्

एउटा [सुरक्षित गरिएको prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) को नाम र version तपाईंको Foundry project मा हुन्छ। Foundry ले यसका निर्देशनहरू चलाउँछ। यो Lesson 2 को DevUI नमुनाभन्दा फरक हो, जहाँ Python ले model calls समन्वय गर्छ, र [Lesson 4 को hosted agent](../../lesson-4-agentdeployment/README.md), जहाँ Foundry ले चलाउँछ **तपाईंको code**.

| यो प्रयास गर्नुहोस् | के कुरामा ध्यान दिने |
| --- | --- |
| [पूर्वनिर्धारित prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | संस्करण भएको agent ले checklist सम्बन्धी प्रश्नको जवाफ दिन्छ। कुनै container, custom orchestration वा harness tool आवश्यक पर्दैन। |
| [Microsoft Copilot harness (पूर्वावलोकन)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | यो अझै पनि prompt agent नै हो। यसले checklist आफ्नो managed workspace मा लेख्न र अर्को turn मा पढ्न सक्छ। चलाउन Docker image वा local harness आवश्यक पर्दैन। |

## 1. पूर्वनिर्धारित prompt agent सिर्जना गर्नुहोस्

स्थापना गर्नुहोस् [root requirements](../../../../requirements.txt), साइन इन गर्नुहोस् `az login`, र प्रतिलिपि गर्नुहोस् [`.env.example`](../../../../.env.example) लाई `.env` repository root मा। सेट गर्नुहोस् `FOUNDRY_PROJECT_ENDPOINT` र `FOUNDRY_MODEL` आफ्नो **project** endpoint र **deployment name**. तपाईंको identity लाई **Foundry User** त्यो project मा पहुँच चाहिन्छ।

repository root बाट:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

हेर्नुहोस् `Created onboarding-…, version …` पछि खाली नभएको checklist आएको हुनुपर्छ। यस script ले अद्वितीय नाम भएको agent सिर्जना गर्छ, conversation सुरु गर्छ, agent को Responses endpoint call गर्छ, र बाहिरिँदा conversation तथा नमुना agent मेटाउँछ। SDK को `allow_preview=True` यसले सक्षम बनाउँछ **agent-scoped client**; यसले Copilot harness सक्षम बनाउँदैन। यो call गर्दा model को प्रयोग हुन्छ। सफाइ हुनुअघि प्रक्रिया रोकिएमा, Foundry मा छापिएको नमुना agent मात्र मेटाउनुहोस्।

## 2. managed Copilot harness प्रयोग गरेर हेर्नुहोस् (सार्वजनिक पूर्वावलोकन)

प्रयोग गर्नुहोस् **नयाँ agent नाम**: यो पूर्वावलोकनको अवधिमा विद्यमान agent version परिवर्तन गरेर harness थप्न वा हटाउन सकिँदैन। पहिले जाँच गर्नुहोस् [समर्थित क्षेत्र र model हरू](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) । Deployment ले reasoning र tool calling समर्थन गर्नुपर्छ; आफ्नै model प्रयोग गर्ने deployment समर्थित छैनन्। यस पूर्वावलोकनमा production SLA छैन।

प्रयोग गर्नुहोस् **विद्यमान learning project** र model deployment। स्थापना गर्नुहोस् [azd र Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), साइन इन गर्नुहोस् `azd auth login`, र terminal मा खोल्नुहोस् `managed-harness` । त्यो shell का लागि preview सक्षम गर्नुहोस्:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash मा, प्रयोग गर्नुहोस् `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`। azd environment स्पष्ट रूपमा सेट गर्नुहोस्: यो repository को Python `.env`बाट अलग हुन्छ। तलका placeholders लाई आफ्नो विद्यमान मानले बदल्नुहोस्। यदि `onboarding-checklist` पहिल्यै प्रयोगमा छ भने, service को `name` लाई `azure.yaml` deployment गर्नु अघि नयाँ नाममा बदल्नुहोस्।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

प्रकाशित version जाँच गर्नुहोस्: यसको परिभाषामा `kind: prompt`, `harness.type: microsoft_copilot_preview`हुनुपर्छ, र harness toolset मा file पढ्ने/र लेख्ने सुविधा मात्र सक्षम हुनुपर्छ। यो उदाहरणलाई shell, web access, subagent वा tool connection आवश्यक पर्दैन।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

फाइल लेखिएको दाबी मात्र होइन, response trace मा file operations हेर्नुहोस्। SDK output मा ती `function_call` जस्ता item हुन्छन् `create` र `view`, र प्रत्येकपछि `function_call_output`आउँछ। दोस्रो turn ले **उही conversation**. प्रयोग गर्नुपर्छ। नयाँ conversation ले छुट्टै workspace पाउँछ र फाइल देख्न सक्दैन; यो टिकाउ document storage होइन। SDK code मा **agent को** Responses endpoint प्रयोग गर्नुहोस् र प्रत्येक request मा स्पष्ट conversation दिनुहोस्। यहाँ project-level Responses endpoint यसको सट्टा प्रयोग गर्न मिल्दैन।

Checklist लाई text का रूपमा फेरि पढ्नु र download गर्न मिल्ने file फर्काउनु फरक कुरा हुन्। उत्पन्न गरिएका file फर्काउन वा Toolbox प्रयोग गर्न **agent identity** लाई पनि project मा Foundry User चाहिन्छ; developer लाई मात्र यो अनुमति दिनु पर्याप्त हुँदैन। यस lab लाई यीमध्ये कुनै पनि क्षमता चाहिँदैन।

काम सकिएपछि, यो उदाहरणको directory मा `azd ai agent delete` चलाउनुहोस्। पुष्टि गर्ने prompt मा target name जाँच गर्नुहोस्; साझा project वा resource group मेटाउने **काम** नगर्नुहोस्। Script मा, `--no-prompt` लाई पनि `--force` स्पष्ट सहमतिका रूपमा चाहिन्छ। हेर्नुहोस् [Copilot harness प्रयोग गर्नुहोस्](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) हालका tool, file, identity र preview सीमाहरूका लागि।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**अस्वीकरण**:
यो दस्तावेज़ AI अनुवाद सेवा [Co-op Translator](https://github.com/Azure/co-op-translator) प्रयोग गरेर अनुवाद गरिएको हो। हामी सही हुन प्रयास गर्छौं, तर कृपया जानकार हुनुस् कि स्वचालित अनुवादमा त्रुटिहरू वा अशुद्धताहरू हुन सक्छन्। मूल दस्तावेज़ यसको मूल भाषामा आधिकारिक स्रोत मानिनुपर्छ। महत्वपूर्ण जानकारीका लागि व्यावसायिक मानव अनुवाद सिफारिस गरिन्छ। यस अनुवादको प्रयोगबाट उत्पन्न कुनै पनि गलत बुझाइ वा त्रुटिको लागि हामी जिम्मेवार छैनौं।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->