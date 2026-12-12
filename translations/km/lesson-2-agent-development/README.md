# មេរៀនទី 2 ការអភិវឌ្ឍ Agent

នៅក្នុងមេរៀនទី 1 អ្នកបានផ្គូផ្គងសំណួរចាប់ផ្តើមការងារជាមួយឧបករណ៍។ នៅទីនេះ អ្នកនឹងកំណត់រចនាសម្ព័ន្ធ agent ក្នុងតំបន់ដំបូងរបស់អ្នក ផ្ទៀងផ្ទាត់ចម្លើយជាមួយបញ្ជីឈ្មោះបុគ្គលិក ហើយមើលពីរបៀបដែលអ្នកសម្របសម្រួលបញ្ជូនសំណើទៅអ្នកជំនាញ។

## ឧបករណ៍ និងសេចក្តីណែនាំអំពីការដំឡើង

### Microsoft Foundry

គំរូទាំងនេះដំណើរការនៅក្នុងដំណើរការ Python របស់អ្នក ហើយប្រើ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) សម្រាប់ការសន្និដ្ឋានរបស់ម៉ូដែល និងឧបករណ៍ដែលបង្ហោះ។ ការបើក DevUI របស់វាមិនដាក់ពង្រាយ agent ទេ។ ការផ្ញើសារ និងការរក្សាទុកឯកសារអាចបង្កឱ្យមានការគិតថ្លៃ។

### ម៉ូដែល OpenAI

គំរូកូដ agent ក្នុងវគ្គសិក្សានេះត្រូវបានរៀបចំឱ្យប្រើម៉ូដែល OpenAI តាមរយៈ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

អនុវត្តតាម [ការដំឡើងធនធាន Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ដើម្បីដាក់ពង្រាយ `gpt-5.1` សម្រាប់ការជជែក។ សម្រាប់សំណើសរសេរកូដ សូមដាក់ពង្រាយផងដែរ `gpt-5-codex` នៅក្នុងគម្រោងដូចគ្នា។ កត់ត្រា **ឈ្មោះការដាក់ពង្រាយ**, ដែលមិនចាំបាច់ដូចនឹងឈ្មោះម៉ូដែលទេ។

### Microsoft Agent Framework

ដូចដែលបានលើកឡើងមុននេះ យើងនឹងប្រើ [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ដើម្បីបង្កើត និងសម្របសម្រួល AI Agent របស់យើង។

ពីថតឫសរបស់ឃ្លាំង បង្កើតបរិស្ថាននិម្មិតដោយប្រើ **Python 3.12 ឬថ្មីជាងនេះ** ហើយធ្វើឱ្យវាសកម្ម។ បន្ទាប់មកដំឡើងកញ្ចប់វគ្គសិក្សាដែលបានកំណត់កំណែ៖

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### ផ្ទៀងផ្ទាត់ភាពត្រឹមត្រូវជាមួយ Azure

Agent ផ្ទៀងផ្ទាត់ភាពត្រឹមត្រូវទៅ Microsoft Foundry ដោយប្រើព័ត៌មានសម្គាល់ Azure CLI របស់អ្នក
(`AzureCliCredential`)ដូច្នេះអ្នកត្រូវចូលគណនីមុនពេលដំណើរការគំរូណាមួយ៖

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

ត្រូវប្រាកដថាគណនីរបស់អ្នកមានតួនាទី **Foundry User** នៅលើគម្រោង Foundry ដើម្បីឱ្យវាអាចបង្កើត
និងសាកល្បង agent។ តួនាទីនេះពីមុនមានឈ្មោះថា **Azure AI User**; លេខសម្គាល់តួនាទី និង
សិទ្ធិអនុញ្ញាតស្នូលរបស់វានៅដដែល។ សូមមើល [ការគ្រប់គ្រងការចូលប្រើផ្អែកលើតួនាទីរបស់ Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ប្រសិនបើវិបផតថលនៅតែបង្ហាញឈ្មោះចាស់ក្នុងអំឡុងពេលដំណើរការប្តូរឈ្មោះ។

### រៀបចំអថេរ .env

ដើម្បីដំណើរការគំរូកូដក្នុងវគ្គសិក្សានេះ អ្នកត្រូវបង្កើត `.env` ឯកសារមួយនៅក្នុងថតឫសនៃគម្រោងនេះ។ 

ដើម្បីធ្វើឱ្យវាកាន់តែងាយស្រួល អ្នកអាចចម្លង `.env.example` ឯកសារដែលបានផ្ដល់ឱ្យ៖

```bash
cp .env.example .env
``` 

បំពេញការកំណត់ការដាក់ពង្រាយទាំងនេះ៖

| អថេរ | អ្វីដែលវាជា | កន្លែងស្វែងរក |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | គម្រោង **Foundry** ចំណុចបញ្ចប់ ដែលបញ្ចប់ដោយ `/api/projects/<project>` | វិបផតថល Foundry → គម្រោងរបស់អ្នក → **ទិដ្ឋភាពទូទៅ** → *ចំណុចបញ្ចប់* |
| `FOUNDRY_MODEL` | ឈ្មោះការដាក់ពង្រាយម៉ូដែលដែល agent របស់អ្នកដំណើរការលើវា (ឧទាហរណ៍ `gpt-5.1`) | វិបផតថល Foundry → **ម៉ូដែល + ចំណុចបញ្ចប់** |
| `FOUNDRY_CODING_MODEL` | ការដាក់ពង្រាយដែលប្រើសម្រាប់ការសរសេរកូដ (កំណត់លំនាំដើមជា `gpt-5-codex`) | គម្រោងដូចគ្នា → **ម៉ូដែល + ចំណុចបញ្ចប់** |

### បង្កើតឃ្លាំងវ៉ិចទ័ររបស់បុគ្គលិក

agent បុគ្គលិក លំហូរការងារប្រគល់បន្ត និងមេរៀនទី 3 ស្វែងរកក្នុងបញ្ជីឈ្មោះបុគ្គលិកដែលរក្សាទុកក្នុង
Microsoft Foundry **ឃ្លាំងវ៉ិចទ័រ**. បង្កើតវាតែម្តង ហើយចម្លង ID ដែលវាបង្ហាញទៅក្នុង `.env`
ជា `VECTOR_STORE_ID` (ដំណើរការពីថតឫសរបស់ឃ្លាំង ដើម្បីឱ្យវាអាចយក `.env`):

```bash
python setup_vector_store.py
```

ចំណុចចូលសម្រាប់ការរៀបចំទាំងពីរនឹងផ្ទុកឯកសារ [`data/employees.md`](../data/employees.md) ដូចគ្នាទៅក្នុងឃ្លាំងថ្មីមួយ។ ដំណើរការតែមួយប៉ុណ្ណោះ។ ប្រសិនបើអ្នកប្រើគណនីផ្ទុកទិន្នន័យផ្ទាល់ខ្លួន សូមពិនិត្យមើល [សិទ្ធិអនុញ្ញាតសម្រាប់ការស្វែងរកឯកសារ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)រួមទាំង **Storage Blob Data Contributor** សម្រាប់ការផ្ទុកឡើង។

### ដំណើរការគំរូ

Agent នីមួយៗដំណើរការ DevUI ក្នុងតំបន់ផ្ទាល់ខ្លួន។ ឧទាហរណ៍៖

```bash
python lesson-2-agent-development/employee-search-agent.py
```

បើក `http://localhost:8090`. ប្រសិនបើ DevUI ស្នើសុំ bearer token សូមបិទភ្ជាប់ **token DevUI ក្នុងតំបន់** ពី terminal មិនមែនព័ត៌មានសម្គាល់ Azure ឬ GitHub របស់អ្នកទេ។ សាកល្បងសួរ “Who manages the AI Engineering Team?” ហើយផ្ទៀងផ្ទាត់ចម្លើយជាមួយ [`data/employees.md`](../data/employees.md). បញ្ឈប់ម៉ាស៊ីនមេដោយប្រើ Ctrl+C។ ប្រើឃ្លាំងវ៉ិចទ័រដដែលសម្រាប់មេរៀនទី 3។ ពេលបញ្ចប់វគ្គសិក្សា សូមលុបវា និងឯកសារដែលបានផ្ទុកឡើងចេញពីគម្រោង។

## Agent ក្នុងមេរៀននេះ

គំរូនីមួយៗជាភ្នាក់ងារឯករាជ្យដែលបង្កើតដោយប្រើ Microsoft Agent Framework។ ពួកវារួមគ្នា
អនុវត្តសេណារីយ៉ូដែលអ្នកបានរចនាក្នុង [មេរៀនទី 1](../lesson-1-agent-design/README.md):

| គំរូ | សេណារីយ៉ូក្នុងមេរៀនទី 1 | ឧបករណ៍ដែលប្រើ | ច្រក |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | សេណារីយ៉ូ 1 — ស្វែងរកបុគ្គលិក | បង្ហោះលើ Foundry **ការស្វែងរកឯកសារ** លើឃ្លាំងវ៉ិចទ័រ | 8090 |
| `task-recommendation-agent.py` | សេណារីយ៉ូ 2 — ការណែនាំកិច្ចការ | **GitHub MCP** ម៉ាស៊ីនមេ (ឧបករណ៍ MCP ដែលបង្ហោះ) | 8095 |
| `azure-learning-agent.py` | សេណារីយ៉ូ 3 — ជំនួយការសរសេរកូដ (ស្រាវជ្រាវ) | **Microsoft Learn MCP** ម៉ាស៊ីនមេ (ឧបករណ៍ MCP ដែលបង្ហោះ) | 8092 |
| `coding-agent.py` | សេណារីយ៉ូ 3 — ជំនួយការសរសេរកូដ (សរសេរកូដ) | ប្រើម៉ូដែលសរសេរកូដដោយផ្ទាល់ មិនប្រើឧបករណ៍ Code Interpreter ទេ | 8093 |
| `learning-recommendation-agent.py` | Agent គាំទ្រ | Learn MCP + ការវែកញែក | 8091 |
| `agent-orchestration.py` | បញ្ជូនសំណួរអំពីមនុស្ស ការរៀន និងការសរសេរកូដ (មិនហៅ GitHub ទេ) | ពហុភ្នាក់ងារ **ការប្រគល់បន្ត** ការសម្របសម្រួល | 8094 |

ដើម្បីសាកល្បងការប្រគល់បន្ត សូមចាប់ផ្ដើម `python lesson-2-agent-development/agent-orchestration.py` ហើយបើកច្រក 8094។ សួរ “Show me a Python example of an HTTP-triggered Azure Function.” មើលថាតើការតម្រៀបសំណើប្រគល់បន្តទៅ agent រៀនសូត្រដើម្បីរកឯកសារយោង ហើយបន្ទាប់មកទៅ agent សរសេរកូដដើម្បីទទួលបានកូដគំរូឬអត់។ ពិនិត្យកូដដែលបានបង្កើតមុននឹងដំណើរការវាដោយខ្លួនឯង។

> **ចំណាំអំពី Task Recommendation Agent.** `task-recommendation-agent.py` ត្រូវការ
> `GITHUB_PERSONAL_ACCESS_TOKEN` នៅក្នុង `.env` (បង្កើតមួយនៅ
> <https://github.com/settings/personal-access-tokens/new>). វាអាន
> commit ថ្មីៗរបស់ GitHub និង issue ដែលបើកក្នុងឃ្លាំងដែលអ្នកបញ្ជាក់។ ប្រើ
> token ដែលមានសិទ្ធិអានតែប៉ុណ្ណោះ និងមានអាយុកាលខ្លី **Contents** និង **Issues** ដែលមានសិទ្ធិចូលប្រើតែឃ្លាំងដែលចង់បានប៉ុណ្ណោះ។
> Agent បញ្ជូន token តាមរយៈ Foundry ទៅ GitHub។ កុំបិទភ្ជាប់វាទៅក្នុង DevUI។

ដើម្បីប្រៀបធៀប agent ដែលដំណើរការក្នុងដំណើរការទាំងនេះជាមួយធនធានដែលមានកំណែនៅក្នុង Foundry សូមបន្តទៅកាន់ [ឧទាហរណ៍ saved prompt agent និង Microsoft Copilot harness](./saved-agents/README.md). ដើម្បីឱ្យអ្នកប្រើប្រាស់អាចនិយាយជាមួយ agent ជំនួសឱ្យការវាយ សូមមើល [មេរៀនទី 11៖ voice agent](../lesson-11-voice-agents/README.md).

## ធនធាន

- [ទិដ្ឋភាពទូទៅនៃ Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agent នៅក្នុង Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ប្រើ Microsoft Copilot harness ជាមួយ prompt agent (មើលជាមុន)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [សេចក្តីប្រកាស Microsoft Copilot harness និងភាពធន់របស់ agent ដែលបង្ហោះ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agent ដែលដំណើរការដោយ Microsoft Copilot harness ក្នុង Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [ប្រៀបធៀប agent declarative និង custom engine សម្រាប់ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [ការរួមបញ្ចូល Microsoft Agent Framework ជាមួយ Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [ការគ្រប់គ្រងការចូលប្រើផ្អែកលើតួនាទីក្នុង Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->