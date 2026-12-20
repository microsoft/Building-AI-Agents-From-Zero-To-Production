# ដំណើរការកិច្ចការចាប់ផ្ដើមប្រើប្រាស់ដដែល ដោយប្រើ prompt runtime របស់ Foundry ពីរផ្សេងគ្នា

ភ្នាក់ងារ [prompt ដែលបានរក្សាទុក](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) មានឈ្មោះ និងកំណែនៅក្នុងគម្រោង Foundry របស់អ្នក។ Foundry ដំណើរការសេចក្ដីណែនាំរបស់វា។ វាខុសពីគំរូ DevUI ក្នុងមេរៀនទី 2 ដែល Python រៀបចំការហៅទៅកាន់ម៉ូដែល និងខុសពី [ភ្នាក់ងារដែលបង្ហោះនៅលើម៉ាស៊ីនមេរបស់មេរៀនទី 4](../../lesson-4-agentdeployment/README.md)ដែល Foundry ដំណើរការ **កូដរបស់អ្នក**.

| សាកល្បងនេះ | អ្វីដែលត្រូវពិនិត្យមើល |
| --- | --- |
| [prompt runtime លំនាំដើម](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | ភ្នាក់ងារដែលមានកំណែឆ្លើយសំណួរតាមបញ្ជីត្រួតពិនិត្យ។ មិនត្រូវការកុងតឺន័រ ការរៀបចំដំណើរការផ្ទាល់ខ្លួន ឬឧបករណ៍ harness ទេ។ |
| [Microsoft Copilot harness (ការមើលជាមុន)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | នៅតែជាភ្នាក់ងារ prompt ដដែល។ វាអាចសរសេរបញ្ជីត្រួតពិនិត្យទៅក្នុងកន្លែងធ្វើការដែលគ្រប់គ្រងដោយវា ហើយអានវានៅវេនបន្ទាប់។ មិនត្រូវការរូបភាព Docker ឬ harness មូលដ្ឋានសម្រាប់ដំណើរការទេ។ |

## 1. បង្កើតភ្នាក់ងារ prompt លំនាំដើម

ដំឡើង [តម្រូវការដំឡើងនៅថត root](../../../../requirements.txt)ចូលគណនីដោយប្រើ `az login`ហើយចម្លង [`.env.example`](../../../../.env.example) ទៅ `.env` នៅថត root នៃឃ្លាំង។ កំណត់ `FOUNDRY_PROJECT_ENDPOINT` និង `FOUNDRY_MODEL` ទៅជា **គម្រោង** ចំណុចបញ្ចប់ និង **ឈ្មោះ deployment**. អត្តសញ្ញាណរបស់អ្នកត្រូវការ **សិទ្ធិ Foundry User** ចូលប្រើគម្រោងនោះ។

ពីថត root នៃឃ្លាំង៖

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ពិនិត្យរក `Created onboarding-…, version …` ដែលបន្តដោយបញ្ជីត្រួតពិនិត្យមិនទទេ។ ស្គ្រីបបង្កើតភ្នាក់ងារដែលមានឈ្មោះតែមួយគត់ ចាប់ផ្ដើមការសន្ទនា ហៅទៅកាន់ចំណុចបញ្ចប់ Responses របស់ភ្នាក់ងារ ហើយលុបការសន្ទនា និងភ្នាក់ងារគំរូពេលចេញ។ SDK របស់ `allow_preview=True` បើកដំណើរការ **ម៉ាស៊ីនភ្ញៀវដែលកំណត់វិសាលភាពតាមភ្នាក់ងារ**; ; វាមិនបើកដំណើរការ Copilot harness ទេ។ ការហៅនេះបង្កឱ្យមានការប្រើប្រាស់ម៉ូដែល។ ប្រសិនបើអ្នកបញ្ឈប់ដំណើរការមុនពេលសម្អាតរួច សូមលុបតែភ្នាក់ងារគំរូដែលបានបោះពុម្ពបង្ហាញក្នុង Foundry ប៉ុណ្ណោះ។

## 2. សាកល្បង Copilot harness ដែលគ្រប់គ្រងដោយសេវាកម្ម (ការមើលជាសាធារណៈជាមុន)

ប្រើ **ឈ្មោះភ្នាក់ងារថ្មី**: អ្នកមិនអាចបន្ថែម ឬដក harness ចេញដោយផ្លាស់ប្ដូរកំណែភ្នាក់ងារដែលមានស្រាប់ក្នុងអំឡុងពេលមើលជាមុននេះទេ។ ពិនិត្យ [តំបន់ និងម៉ូដែលដែលគាំទ្រ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) ជាមុនសិន។ Deployment ត្រូវតែគាំទ្រការវែកញែក និងការហៅឧបករណ៍។ Deployment ម៉ូដែលផ្ទាល់ខ្លួនមិនត្រូវបានគាំទ្រទេ។ ការមើលជាមុននេះមិនមាន SLA សម្រាប់ផលិតកម្មទេ។

ប្រើ **គម្រោងសិក្សាដែលមានស្រាប់** និង deployment ម៉ូដែល។ ដំឡើង [azd និងផ្នែកបន្ថែម Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)ចូលគណនីដោយប្រើ `azd auth login`ហើយបើក `managed-harness` នៅក្នុង terminal។ បើកមុខងារមើលជាមុនសម្រាប់ shell នោះ៖

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

នៅក្នុង Bash ប្រើ `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. កំណត់បរិស្ថាន azd ឱ្យបានជាក់លាក់៖ វាដាច់ដោយឡែកពី `.env`របស់ Python ក្នុងឃ្លាំង។ ជំនួសអក្សរជំនួសខាងក្រោមដោយតម្លៃដែលមានស្រាប់របស់អ្នក។ ប្រសិនបើ `onboarding-checklist` ត្រូវបានប្រើរួចហើយ សូមប្ដូរ `name` របស់សេវាកម្មនៅក្នុង `azure.yaml` ទៅជាឈ្មោះថ្មី មុនពេលដាក់ឱ្យប្រើ។

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

ពិនិត្យកំណែដែលបានបោះពុម្ពផ្សាយ៖ និយមន័យរបស់វាគួរតែមាន `kind: prompt`, `harness.type: microsoft_copilot_preview`ហើយបើកតែការអានឯកសារ និង/ការសរសេរ ក្នុងសំណុំឧបករណ៍ harness ប៉ុណ្ណោះ។ ឧទាហរណ៍នេះមិនត្រូវការសែល ការចូលប្រើគេហទំព័រ ភ្នាក់ងាររង ឬការតភ្ជាប់ឧបករណ៍ទេ។

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ពិនិត្យរកប្រតិបត្តិការឯកសារនៅក្នុងដានការឆ្លើយតប មិនមែនគ្រាន់តែពាក្យអះអាងថាបានសរសេរឯកសារទេ។ ក្នុងលទ្ធផល SDK វាជា `function_call` ធាតុដូចជា `create` និង `view`, ដែលនីមួយៗបន្តដោយ `function_call_output`។ វេនទីពីរត្រូវប្រើ **ការសន្ទនាដដែល**. ការសន្ទនាថ្មីនឹងទទួលបានកន្លែងធ្វើការផ្សេង ហើយមិនអាចមើលឃើញឯកសារនោះទេ។ វាមិនមែនជាកន្លែងផ្ទុកឯកសារដែលមានស្ថិរភាពយូរអង្វែងទេ។ ក្នុងកូដ SDK សូមប្រើចំណុចបញ្ចប់ Responses របស់ **ភ្នាក់ងារ** និងការសន្ទនាដែលបានបញ្ជាក់ច្បាស់លាស់រាល់ពេលស្នើសុំ។ ចំណុចបញ្ចប់ Responses កម្រិតគម្រោងមិនអាចប្រើជំនួសគ្នាបានក្នុងករណីនេះទេ។

ការអានបញ្ជីត្រួតពិនិត្យត្រឡប់មកវិញជាអត្ថបទ ខុសពីការផ្ដល់ឯកសារដែលអាចទាញយកបាន។ ដើម្បីផ្ដល់ឯកសារដែលបានបង្កើត ឬប្រើ Toolbox **អត្តសញ្ញាណភ្នាក់ងារ** ក៏ត្រូវការសិទ្ធិ Foundry User លើគម្រោងផងដែរ។ ការផ្ដល់សិទ្ធិនោះឱ្យតែអ្នកអភិវឌ្ឍន៍មិនគ្រប់គ្រាន់ទេ។ មន្ទីរពិសោធន៍នេះមិនត្រូវការសមត្ថភាពទាំងពីរនោះទេ។

នៅពេលបញ្ចប់ សូមដំណើរការ `azd ai agent delete` នៅក្នុងថតរបស់ឧទាហរណ៍នេះ។ ពិនិត្យឈ្មោះគោលដៅនៅប្រអប់ស្នើសុំការបញ្ជាក់។ **កុំ** លុបគម្រោង ឬក្រុមធនធានដែលបានចែករំលែក។ ក្នុងស្គ្រីប `--no-prompt` ក៏ត្រូវការ `--force` ជាការយល់ព្រមច្បាស់លាស់ផងដែរ។ សូមមើល [ប្រើ Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) សម្រាប់ព័ត៌មានបច្ចុប្បន្នអំពីដែនកំណត់របស់ឧបករណ៍ ឯកសារ អត្តសញ្ញាណ និងការមើលជាមុន។

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->