# ដំណើរការភារកិច្ចណែនាំដំបូងដដែល ដោយប្រើពេលដំណើរការប្រអប់បញ្ចូល Foundry ពីរ

ភ្នាក់ងារ [ប្រអប់បញ្ចូលដែលបានរក្សាទុក](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) មានឈ្មោះ និងកំណែនៅក្នុងគម្រោង Foundry របស់អ្នក។ Foundry ដំណើរការសេចក្តីណែនាំរបស់វា។ វាខុសពីគំរូ DevUI មេរៀនទី 2 ដែល Python រៀបចំការហៅទៅម៉ូដែល និងខុសពី [ភ្នាក់ងារដែលរៀបចំសេវាបង្ហោះរបស់មេរៀនទី 4](../../lesson-4-agentdeployment/README.md)ដែល Foundry ដំណើរការ **កូដរបស់អ្នក**.

| សាកល្បងនេះ | អ្វីដែលត្រូវពិនិត្យ |
| --- | --- |
| [ពេលដំណើរការប្រអប់បញ្ចូលលំនាំដើម](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | ភ្នាក់ងារដែលមានកំណែឆ្លើយសំណួរនៅក្នុងបញ្ជីត្រួតពិនិត្យ។ មិនត្រូវការកុងតឺន័រ ការរៀបចំដំណើរការផ្ទាល់ខ្លួន ឬឧបករណ៍ harness ទេ។ |
| [harness របស់ Microsoft Copilot (ការមើលជាមុន)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | នៅតែជាភ្នាក់ងារប្រអប់បញ្ចូល។ វាអាចសរសេរបញ្ជីត្រួតពិនិត្យទៅក្នុង workspace ដែលគ្រប់គ្រងដោយវា ហើយអានវានៅវេនបន្ទាប់។ មិនត្រូវការរូបភាព Docker ឬ harness មូលដ្ឋានដើម្បីដំណើរការទេ។ |

## 1. បង្កើតភ្នាក់ងារប្រអប់បញ្ចូលលំនាំដើម

ដំឡើង [តម្រូវការនៅថត root](../../../../requirements.txt)ចូលគណនីដោយប្រើ `az login`ហើយចម្លង [`.env.example`](../../../../.env.example) ទៅ `.env` ហើយ `FOUNDRY_PROJECT_ENDPOINT` ទៅ `FOUNDRY_MODEL` របស់អ្នក **គម្រោង** endpoint និង **ឈ្មោះ deployment**. អត្តសញ្ញាណរបស់អ្នកត្រូវការ **Foundry User** សិទ្ធិចូលប្រើគម្រោងនោះ។

ពីថត root របស់ឃ្លាំង៖

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ស្វែងរក `Created onboarding-…, version …` ដែលមានបញ្ជីត្រួតពិនិត្យមិនទទេនៅបន្ទាប់។ ស្គ្រីបបង្កើតភ្នាក់ងារដែលមានឈ្មោះតែមួយគត់ ចាប់ផ្តើមការសន្ទនា ហៅទៅ endpoint Responses របស់ភ្នាក់ងារ ហើយលុបការសន្ទនា និងភ្នាក់ងារគំរូនៅពេលចាកចេញ។ SDK របស់ `allow_preview=True` បើកឱ្យប្រើ **client ដែលកំណត់វិសាលភាពតាមភ្នាក់ងារ**; វាមិនបើក harness របស់ Copilot ទេ។ ការហៅនេះបង្កើតការប្រើប្រាស់ម៉ូដែល។ ប្រសិនបើអ្នកបញ្ឈប់ដំណើរការមុនពេលសម្អាតរួច សូមលុបតែភ្នាក់ងារគំរូដែលបានបង្ហាញនៅក្នុង Foundry ប៉ុណ្ណោះ។

## 2. សាកល្បង harness Copilot ដែលគ្រប់គ្រងដោយសេវា (ការមើលជាមុនជាសាធារណៈ)

ប្រើ **ឈ្មោះភ្នាក់ងារថ្មី**: អ្នកមិនអាចបន្ថែម ឬដក harness ចេញដោយប្តូរកំណែភ្នាក់ងារដែលមានស្រាប់ក្នុងអំឡុងពេលមើលជាមុននេះទេ។ ពិនិត្យ [តំបន់ និងម៉ូដែលដែលបានគាំទ្រ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) ជាមុនសិន។ Deployment ត្រូវគាំទ្រការគិតពិចារណា និងការហៅឧបករណ៍។ មិនគាំទ្រ deployment ប្រភេទ bring-your-own-model ទេ។ ការមើលជាមុននេះមិនមាន SLA សម្រាប់ផលិតកម្មទេ។

ប្រើ **គម្រោងសិក្សាដែលមានស្រាប់** និង deployment ម៉ូដែល។ ដំឡើង [azd និងផ្នែកបន្ថែម Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)ចូលគណនីដោយប្រើ `azd auth login`ហើយបើក `managed-harness` នៅក្នុង terminal។ បើកការមើលជាមុនសម្រាប់ shell នោះ៖

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

នៅក្នុង Bash ប្រើ `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`។ កំណត់ environment របស់ azd ឱ្យបានច្បាស់៖ វាដាច់ដោយឡែកពី Python របស់ឃ្លាំង `.env`។ ជំនួសកន្លែងដាក់តម្លៃខាងក្រោមដោយតម្លៃដែលអ្នកមានស្រាប់។ ប្រសិនបើ `onboarding-checklist` កំពុងប្រើរួចហើយ សូមប្តូរ `name` របស់សេវាកម្មនៅក្នុង `azure.yaml` ទៅជាឈ្មោះថ្មី មុនពេលដាក់ឱ្យប្រើប្រាស់។

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

ពិនិត្យកំណែដែលបានបោះពុម្ពផ្សាយ៖ និយមន័យរបស់វាគួរតែមាន `kind: prompt`, `harness.type: microsoft_copilot_preview`ហើយបើកតែការអានឯកសារ និង/ការសរសេរនៅក្នុងសំណុំឧបករណ៍ harness ប៉ុណ្ណោះ។ ឧទាហរណ៍នេះមិនត្រូវការសែល ការចូលប្រើគេហទំព័រ ភ្នាក់ងាររង ឬការតភ្ជាប់ឧបករណ៍ទេ។

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ស្វែងរកប្រតិបត្តិការឯកសារនៅក្នុងដានប្រតិកម្ម មិនមែនគ្រាន់តែសេចក្តីអះអាងថាបានសរសេរឯកសារនោះទេ។ នៅក្នុងលទ្ធផល SDK វាជា `function_call` ធាតុដូចជា `create` និង `view`ដែលនីមួយៗមាន `function_call_output`នៅបន្ទាប់។ វេនទីពីរត្រូវប្រើ **ការសន្ទនាដដែល**. ការសន្ទនាថ្មីនឹងទទួលបាន workspace ដាច់ដោយឡែក ហើយមិនអាចមើលឃើញឯកសារនោះទេ។ នេះមិនមែនជាកន្លែងផ្ទុកឯកសារអចិន្ត្រៃយ៍ទេ។ នៅក្នុងកូដ SDK សូមប្រើ **របស់ភ្នាក់ងារ** endpoint Responses និងបញ្ជាក់ការសន្ទនាច្បាស់លាស់ក្នុងរាល់សំណើ។ endpoint Responses កម្រិតគម្រោងមិនអាចប្រើជំនួសនៅទីនេះបានទេ។

ការអានបញ្ជីត្រួតពិនិត្យត្រឡប់មកវិញជាអត្ថបទ ខុសពីការផ្ញើឯកសារដែលអាចទាញយកបាន។ ដើម្បីផ្ញើឯកសារដែលបានបង្កើត ឬប្រើ Toolbox **អត្តសញ្ញាណរបស់ភ្នាក់ងារ** ក៏ត្រូវមានសិទ្ធិ Foundry User លើគម្រោងផងដែរ។ ផ្តល់សិទ្ធិនេះឱ្យតែអ្នកអភិវឌ្ឍន៍មិនគ្រប់គ្រាន់ទេ។ មន្ទីរពិសោធន៍នេះមិនត្រូវការសមត្ថភាពទាំងពីរនោះទេ។

នៅពេលបញ្ចប់ សូមដំណើរការ `azd ai agent delete` នៅក្នុងថតឧទាហរណ៍នេះ។ ពិនិត្យឈ្មោះគោលដៅនៅប្រអប់បញ្ជាក់ ហើយកុំ **លុប** គម្រោង ឬក្រុមធនធានដែលបានចែករំលែក។ នៅក្នុងស្គ្រីប `--no-prompt` ក៏ត្រូវការផងដែរ `--force` ជាការយល់ព្រមច្បាស់លាស់។ សូមមើល [ប្រើ harness របស់ Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) សម្រាប់ដែនកំណត់បច្ចុប្បន្ននៃឧបករណ៍ ឯកសារ អត្តសញ្ញាណ និងការមើលជាមុន។

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->