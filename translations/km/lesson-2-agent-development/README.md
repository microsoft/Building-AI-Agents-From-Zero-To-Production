# ការអភិវឌ្ឍ Agent មេរៀនទី 2

ក្នុងមេរៀនទី 1 អ្នកបានផ្គូផ្គងសំណួរពេលចាប់ផ្តើមការងារជាមួយឧបករណ៍។ នៅទីនេះ អ្នកនឹងកំណត់រចនាសម្ព័ន្ធ Agent ដំបូងរបស់អ្នកដែលដំណើរការក្នុងមូលដ្ឋាន ផ្ទៀងផ្ទាត់ចម្លើយដោយប្រើថតបុគ្គលិក ហើយមើលថាតើអ្នកសម្របសម្រួលបញ្ជូនសំណើទៅអ្នកឯកទេសយ៉ាងដូចម្តេច។

## ការណែនាំអំពីឧបករណ៍ និងការដំឡើង

### Microsoft Foundry

គំរូទាំងនេះដំណើរការក្នុងដំណើរការ Python របស់អ្នក ហើយប្រើ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) សម្រាប់ការសន្និដ្ឋានដោយប្រើម៉ូដែល និងឧបករណ៍ដែលបានបង្ហោះ។ ការបើក DevUI របស់វាមិនមែនជាការដាក់ពង្រាយ Agent ទេ។ ការផ្ញើសារ និងការរក្សាទុកឯកសារអាចបង្កើតការគិតថ្លៃ។

### ម៉ូដែល OpenAI

គំរូកូដ Agent ក្នុងវគ្គសិក្សានេះត្រូវបានរៀបចំឱ្យប្រើម៉ូដែល OpenAI តាមរយៈ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

អនុវត្តតាម [ការដំឡើងធនធាន Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ដើម្បីដាក់ពង្រាយ `gpt-5.1` សម្រាប់ការជជែក។ សម្រាប់សំណើសរសេរកូដ សូមដាក់ពង្រាយ `gpt-5-codex` ក្នុងគម្រោងដូចគ្នាផងដែរ។ កត់ត្រា **ឈ្មោះការដាក់ពង្រាយ**, ដែលមិនចាំបាច់ដូចនឹងឈ្មោះម៉ូដែលទេ។

### Microsoft Agent Framework

ដូចដែលបានលើកឡើងពីមុន យើងនឹងប្រើ [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ដើម្បីបង្កើត និងសម្របសម្រួល Agent AI របស់យើង។

ពីថតឫសរបស់ឃ្លាំង បង្កើតបរិស្ថាននិម្មិតដោយប្រើ **Python 3.12 ឬថ្មីជាងនេះ** ហើយធ្វើឱ្យវាសកម្ម។ បន្ទាប់មកដំឡើងកញ្ចប់វគ្គសិក្សាដែលបានកំណត់កំណែ៖

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### ផ្ទៀងផ្ទាត់អត្តសញ្ញាណជាមួយ Azure

Agent ផ្ទៀងផ្ទាត់អត្តសញ្ញាណទៅ Microsoft Foundry ដោយប្រើព័ត៌មានសម្ងាត់ Azure CLI របស់អ្នក
(`AzureCliCredential`)ដូច្នេះ អ្នកត្រូវចូលគណនីមុនពេលដំណើរការគំរូណាមួយ៖

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

ត្រូវប្រាកដថាគណនីរបស់អ្នកមានតួនាទី **Foundry User** នៅលើគម្រោង Foundry ដើម្បីឱ្យវាអាចបង្កើត
និងសាកល្បង Agent។ កាលពីមុន តួនាទីនេះមានឈ្មោះថា **Azure AI User**; លេខសម្គាល់តួនាទី និងសិទ្ធិស្នូលរបស់វា
មិនបានផ្លាស់ប្តូរទេ។ សូមមើល [ការគ្រប់គ្រងការចូលប្រើផ្អែកលើតួនាទីរបស់ Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ប្រសិនបើវិបផតថលនៅតែបង្ហាញឈ្មោះចាស់ក្នុងអំឡុងពេលដាក់ឱ្យប្រើឈ្មោះថ្មី។

### កំណត់អថេរ .env

ដើម្បីដំណើរការគំរូកូដក្នុងវគ្គសិក្សានេះ អ្នកត្រូវបង្កើត `.env` ឯកសារមួយនៅក្នុងថតឫសរបស់គម្រោងនេះ។ 

ដើម្បីធ្វើឱ្យកាន់តែងាយស្រួល អ្នកអាចចម្លង `.env.example` ឯកសារដែលបានផ្ដល់ឱ្យ៖

```bash
cp .env.example .env
``` 

បំពេញការកំណត់ការដាក់ពង្រាយទាំងនេះ៖

| អថេរ | អ្វីដែលវាជា | កន្លែងដែលត្រូវរកវា |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | ចំណុចបញ្ចប់ **គម្រោង** Foundry របស់អ្នក ដែលបញ្ចប់ដោយ `/api/projects/<project>` | វិបផតថល Foundry → គម្រោងរបស់អ្នក → **ទិដ្ឋភាពទូទៅ** → *ចំណុចបញ្ចប់* |
| `FOUNDRY_MODEL` | ឈ្មោះការដាក់ពង្រាយម៉ូដែលដែល Agent របស់អ្នកប្រើដើម្បីដំណើរការ (ឧទាហរណ៍ `gpt-5.1`) | វិបផតថល Foundry → **ម៉ូដែល + ចំណុចបញ្ចប់** |
| `FOUNDRY_CODING_MODEL` | ការដាក់ពង្រាយដែលប្រើសម្រាប់ការសរសេរកូដ (កំណត់លំនាំដើមជា `gpt-5-codex`) | គម្រោងដដែល → **ម៉ូដែល + ចំណុចបញ្ចប់** |

### បង្កើតឃ្លាំងវ៉ិចទ័ររបស់បុគ្គលិក

Agent បុគ្គលិក លំហូរការងារបញ្ជូនបន្ត និងមេរៀនទី 3 ស្វែងរកថតបុគ្គលិកដែលរក្សាទុកក្នុង
Microsoft Foundry **ឃ្លាំងវ៉ិចទ័រ**. បង្កើតវាតែម្តង ហើយចម្លង ID ដែលវាបង្ហាញទៅក្នុង `.env`
ជា `VECTOR_STORE_ID` (ដំណើរការពីថតឫសរបស់ឃ្លាំង ដើម្បីឱ្យវាអាចរកឃើញ `.env`):

```bash
python setup_vector_store.py
```

ចំណុចចូលដំណើរការដំឡើងទាំងពីរនឹងផ្ទុកឡើង [`data/employees.md`](../data/employees.md) ដូចគ្នាទៅក្នុងឃ្លាំងថ្មី; ដំណើរការតែមួយប៉ុណ្ណោះ។ ប្រសិនបើអ្នកប្រើគណនីផ្ទុកទិន្នន័យផ្ទាល់ខ្លួន សូមពិនិត្យមើល [សិទ្ធិស្វែងរកឯកសារ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)រួមទាំង **Storage Blob Data Contributor** សម្រាប់ការផ្ទុកឡើង។

### ដំណើរការគំរូ

Agent នីមួយៗដំណើរការ DevUI ក្នុងមូលដ្ឋានផ្ទាល់ខ្លួន។ ឧទាហរណ៍៖

```bash
python lesson-2-agent-development/employee-search-agent.py
```

បើក `http://localhost:8090`. ប្រសិនបើ DevUI ស្នើសុំសញ្ញាសម្ងាត់ bearer សូមបិទភ្ជាប់ **សញ្ញាសម្ងាត់ DevUI ក្នុងមូលដ្ឋាន** ពីស្ថានីយ មិនមែនព័ត៌មានសម្ងាត់ Azure ឬ GitHub របស់អ្នកទេ។ សាកសួរ “Who manages the AI Engineering Team?” ហើយផ្ទៀងផ្ទាត់ចម្លើយដោយយោងទៅ [`data/employees.md`](../data/employees.md). បញ្ឈប់ម៉ាស៊ីនមេដោយចុច Ctrl+C។ ប្រើឃ្លាំងវ៉ិចទ័រនេះម្តងទៀតសម្រាប់មេរៀនទី 3; លុបវា និងឯកសារដែលបានផ្ទុកឡើងចេញពីគម្រោង នៅពេលអ្នកបញ្ចប់វគ្គសិក្សា។

## Agent ក្នុងមេរៀននេះ

គំរូនីមួយៗគឺជា Agent ដាច់ដោយឡែកដែលបង្កើតដោយប្រើ Microsoft Agent Framework។ រួមគ្នា ពួកវា
អនុវត្តសេណារីយ៉ូដែលអ្នកបានរៀបចំក្នុង [មេរៀនទី 1](../lesson-1-agent-design/README.md):

| គំរូ | សេណារីយ៉ូក្នុងមេរៀនទី 1 | ឧបករណ៍ដែលបានប្រើ | ច្រក |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | សេណារីយ៉ូទី 1 — ស្វែងរកបុគ្គលិក | បានបង្ហោះដោយ Foundry **ការស្វែងរកឯកសារ** លើឃ្លាំងវ៉ិចទ័រ | 8090 |
| `task-recommendation-agent.py` | សេណារីយ៉ូទី 2 — ការណែនាំកិច្ចការ | **GitHub MCP** ម៉ាស៊ីនមេ (ឧបករណ៍ MCP ដែលបានបង្ហោះ) | 8095 |
| `azure-learning-agent.py` | សេណារីយ៉ូទី 3 — ជំនួយការសរសេរកូដ (ការស្រាវជ្រាវ) | **Microsoft Learn MCP** ម៉ាស៊ីនមេ (ឧបករណ៍ MCP ដែលបានបង្ហោះ) | 8092 |
| `coding-agent.py` | សេណារីយ៉ូទី 3 — ជំនួយការសរសេរកូដ (កូដ) | ម៉ូដែលសរសេរកូដដោយផ្ទាល់; គ្មានឧបករណ៍ Code Interpreter ទេ | 8093 |
| `learning-recommendation-agent.py` | Agent គាំទ្រ | Learn MCP + ការវែកញែក | 8091 |
| `agent-orchestration.py` | បញ្ជូនសំណួរអំពីមនុស្ស ការរៀនសូត្រ និងការសរសេរកូដ (មិនហៅ GitHub ទេ) | ពហុ Agent **ការបញ្ជូនបន្ត** ការសម្របសម្រួល | 8094 |

ដើម្បីសាកល្បងការបញ្ជូនបន្ត សូមចាប់ផ្តើម `python lesson-2-agent-development/agent-orchestration.py` ហើយបើកច្រក 8094។ សួរ “Show me a Python example of an HTTP-triggered Azure Function.” សង្កេតមើលថាការតម្រៀបសំណើបញ្ជូនទៅ Agent រៀនសូត្រដើម្បីរកឯកសារណែនាំ បន្ទាប់មកទៅ Agent សរសេរកូដដើម្បីបង្កើតកូដខ្លីមួយ។ ពិនិត្យកូដដែលបានបង្កើត មុនពេលដំណើរការវាដោយខ្លួនឯង។

> **ចំណាំអំពី Agent ណែនាំកិច្ចការ.** `task-recommendation-agent.py` ត្រូវការ
> `GITHUB_PERSONAL_ACCESS_TOKEN` នៅក្នុង `.env` (បង្កើតមួយនៅ
> <https://github.com/settings/personal-access-tokens/new>). វាអាន
> ប្រតិបត្តិការ commit និងបញ្ហាដែលមិនទាន់បិទថ្មីៗរបស់អ្នកអភិវឌ្ឍន៍នៅក្នុងឃ្លាំងដែលអ្នកបានបញ្ជាក់។ ប្រើ
> សញ្ញាសម្ងាត់ដែលមានសុពលភាពរយៈពេលខ្លី និងសិទ្ធិអានតែប៉ុណ្ណោះ **Contents** និង **Issues** ចូលប្រើតែឃ្លាំងដែលចង់បានប៉ុណ្ណោះ។
> Agent បញ្ជូនសញ្ញាសម្ងាត់តាមរយៈ Foundry ទៅ GitHub។ កុំបិទភ្ជាប់វាទៅក្នុង DevUI។

ដើម្បីប្រៀបធៀប Agent ដែលដំណើរការក្នុងដំណើរការទាំងនេះជាមួយធនធានដែលមានកំណែនៅក្នុង Foundry សូមបន្តទៅ [ឧទាហរណ៍ Agent ប្រអប់បញ្ចូលដែលបានរក្សាទុក និង Microsoft Copilot harness](./saved-agents/README.md). ដើម្បីឱ្យអ្នកប្រើអាចនិយាយជាមួយ Agent ជំនួសការវាយ សូមមើល [មេរៀនទី 11៖ Agent សំឡេង](../lesson-11-voice-agents/README.md).

## ធនធាន

- [ទិដ្ឋភាពទូទៅរបស់ Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agent ប្រអប់បញ្ចូលក្នុង Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ប្រើ Microsoft Copilot harness ជាមួយ Agent ប្រអប់បញ្ចូល (កំណែសាកល្បង)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [សេចក្តីប្រកាសអំពី Microsoft Copilot harness និងភាពធន់របស់ Agent ដែលបានបង្ហោះ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agent ដែលដំណើរការដោយ Microsoft Copilot harness ក្នុង Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [ប្រៀបធៀប Agent ប្រកាស និង Agent ម៉ាស៊ីនផ្ទាល់ខ្លួនសម្រាប់ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [ការរួមបញ្ចូល Microsoft Agent Framework ជាមួយ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [ការគ្រប់គ្រងការចូលប្រើផ្អែកលើតួនាទីក្នុង Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->