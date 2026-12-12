# មេរៀនទី 14៖ អង្គចងចាំរយៈពេលវែង និងជំនាញដែលអាចប្រើឡើងវិញបានសម្រាប់ភ្នាក់ងារ Foundry (មើលជាមុន)

> **ស្ថានភាព៖ មើលជាមុន។ បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026.** ឃ្លាំងអង្គចងចាំ ឧបករណ៍ស្វែងរកអង្គចងចាំ ជំនាញ Foundry
> និង Microsoft Copilot harness សុទ្ធតែជាមុខងារមើលជាមុន។ ឈ្មោះ ដែនកំណត់ និងតំបន់អាច
> ផ្លាស់ប្តូរ។ សូមមើល [លក្ខខណ្ឌប្រើប្រាស់បន្ថែមសម្រាប់ Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## អ្វីដែលអ្នកនឹងរៀន

- របៀបដែល **ឃ្លាំងអង្គចងចាំ** រក្សាទុកព័ត៌មានអំពីអ្នកប្រើប្រាស់រវាងការសន្ទនា និងរបៀបដែលវាខុសពីការរក្សាទុក
  ការសន្ទនាក្នុង [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md).
- របៀបកំណត់វិសាលភាពអង្គចងចាំសម្រាប់អ្នកប្រើប្រាស់ម្នាក់ៗ ភ្ជាប់វាទៅភ្នាក់ងារដោយប្រើឧបករណ៍ស្វែងរកអង្គចងចាំ និងលុប
  អង្គចងចាំរបស់អ្នកប្រើប្រាស់។
- របៀបបង្កើត **ជំនាញ** (កញ្ចប់ដែលមានកំណែ `SKILL.md` កញ្ចប់)បោះផ្សាយកំណែទី 2 ហើយភ្ជាប់កំណែដែលបានខ្ទាស់
  ទៅភ្នាក់ងារ។
- របៀបដែលជំនាញខុសពីឧបករណ៍ និងម៉ាស៊ីនមេ MCP ដែលអ្នកបានគ្រប់គ្រងក្នុង [មេរៀនទី 6](../lesson-6-toolbox/README.md).

## តម្រូវការជាមុន

| តម្រូវការ | ព័ត៌មានលម្អិត |
|------|--------|
| គម្រោង Foundry | គម្រោង Microsoft Foundry ក្នុងតំបន់ដែលគាំទ្រអង្គចងចាំ (និង Copilot harness សម្រាប់ជំហានភ្ជាប់ជំនាញ)។ ពិនិត្យទំព័រ Learn ក្នុង [ប្រភព](#sources). |
| តួនាទី | Foundry User នៅលើគម្រោង |
| ម៉ូដែលជជែក | ការដាក់ឱ្យប្រើប្រាស់ `gpt-5.1` មួយ (`FOUNDRY_MODEL`) |
| ម៉ូដែលបង្កប់ | ការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលបង្កប់ក្នុងគម្រោងដូចគ្នា (`MEMORY_EMBEDDING_MODEL`)។ ឧទាហរណ៍របស់ Learn ប្រើ `text-embedding-3-small`។ ពិនិត្យកាលវិភាគបញ្ឈប់ការប្រើម៉ូដែល មុននឹងជ្រើសរើស។ |
| ឧបករណ៍ | Python 3.12 ឡើងទៅ, Azure CLI បានចូលគណនី (`az login`), `azd` 1.40.2 ឬថ្មីជាងនេះ ជាមួយផ្នែកបន្ថែម `azure.ai.skills` 1.0.1 |
| កញ្ចប់ | `pip install -r requirements.txt` (ប្រើប្រាស់ `azure-ai-projects` 2.11.0) |
| ថ្លៃចំណាយ | ការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលបង្កប់ ការហៅម៉ូដែល និងការស្រង់ចេញអង្គចងចាំត្រូវបានគិតថ្លៃ។ រក្សាសមត្ថភាពឱ្យតូច ហើយសម្អាតនៅចុងបញ្ចប់។ |

## 1. គោលគំនិត

### អង្គចងចាំ និងប្រវត្តិការសន្ទនា

| | ការរក្សាទុកការសន្ទនា (មេរៀនទី 5) | ឃ្លាំងអង្គចងចាំ (មេរៀននេះ មើលជាមុន) | ប្រវត្តិដែលអ្នករក្សាទុកដោយខ្លួនឯង |
|---|---|---|---|
| ផ្ទុក | រាល់វេននៃការសន្ទនាមួយ | ការពិតដែលបានសង្ខេបអំពីអ្នកប្រើប្រាស់ សេចក្តីសង្ខេប និងការណែនាំដែលបានរៀន | អ្វីក៏ដោយដែលអ្នករចនា |
| រយៈពេលរក្សាទុក | ការសន្ទនាមួយ | រវាងការសន្ទនា ដោយកំណត់គន្លឹះតាម `scope` | រហូតដល់អ្នកលុបវា |
| ការស្រង់ចេញ | គ្មាន (ការចាក់ឡើងវិញ) | ធ្វើដោយម៉ូដែលជជែកសម្រាប់អ្នក រួចបង្កប់ដើម្បីស្វែងរក | អ្នកសរសេរវា |
| តម្រូវការ | លេខសម្គាល់ការសន្ទនា | ម៉ូដែលជជែក ម៉ូដែលបង្កប់ វិសាលភាពសម្រាប់អ្នកប្រើប្រាស់ម្នាក់ៗ | មូលដ្ឋានទិន្នន័យ និងកូដទាញយក |
| លុប | លុបការសន្ទនា | `delete_scope` សម្រាប់អ្នកប្រើប្រាស់ម្នាក់ ឬលុបឃ្លាំង | កូដរបស់អ្នក |

ប្រើអង្គចងចាំសម្រាប់ព័ត៌មានដែលភ្នាក់ងារ *បានរៀន* អំពីមនុស្សម្នាក់។ ប្រើ Foundry IQ ឬ AI Search សម្រាប់ព័ត៌មាន
ក្រុមហ៊ុនដែលបានរៀបចំ និងការស្វែងរកឯកសារសម្រាប់ឯកសារផ្ទាល់ខ្លួនរបស់អ្នកប្រើប្រាស់។

### ជំនាញ ឧបករណ៍ និង MCP

| | ឧបករណ៍ ឬម៉ាស៊ីនមេ MCP ([មេរៀនទី 6](../lesson-6-toolbox/README.md)) | ជំនាញ (មេរៀននេះ មើលជាមុន) |
|---|---|---|
| វាជាអ្វី | ចំណុចបញ្ចប់ដែលអាចហៅប្រើបាន ដែល *ធ្វើ* អ្វីមួយ | ថតមួយដែលមាន `SKILL.md` ដែលប្រាប់ម៉ូដែល *របៀប* ធ្វើអ្វីមួយ |
| ការកំណត់កំណែ | កំណែប្រអប់ឧបករណ៍ | កំណែជំនាញដែលមិនអាចកែប្រែបាន បូកនឹងកំណែលំនាំដើមដែលអាចផ្លាស់ប្តូរបាន |
| ដំណើរការកូដ | បាទ/ចាស នៅលើម៉ាស៊ីនមេ | ទេ វាជាការណែនាំ (បូកនឹងឯកសារយោងស្រេចចិត្ត) |

អាចខ្ទាស់ជំនាញទៅភ្នាក់ងារប្រអប់បញ្ចូលដែលប្រើ Microsoft Copilot harness (មើលជាមុន)បានភ្ជាប់ទៅ
ប្រអប់ឧបករណ៍ ឬទាញយកទៅក្នុងគម្រោងភ្នាក់ងារ។

## 2. អង្គចងចាំ

### បង្កើតការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលបង្កប់

ឃ្លាំងអង្គចងចាំត្រូវការការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលបង្កប់។ បង្កើតមួយក្នុងគណនី Foundry របស់អ្នក (ការដាក់ឱ្យប្រើប្រាស់ស្ថិតនៅលើ
គណនី មិនមែនការជាវទេ)។ សមត្ថភាព 1 គឺគ្រប់គ្រាន់សម្រាប់មេរៀននេះ។ ប្រសិនបើ `Standard` មិនមានជម្រើសនេះទេ
ក្នុងតំបន់របស់អ្នក សូមប្រើ `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### កំណត់បរិស្ថាន

ចម្លង `.env.example`បំពេញព័ត៌មាន ហើយនាំចេញ។ ឧទាហរណ៍សម្រាប់សម័យមួយ៖

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### បង្កើតឃ្លាំង និងភ្នាក់ងារ រួចដំណើរការការបង្ហាញសាកល្បង

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` បង្កើតឃ្លាំងអង្គចងចាំ (`MemoryStoreDefaultDefinition` ជាមួយម៉ូដែលជជែក និងម៉ូដែលបង្កប់របស់អ្នក
បានបើកដំណើរការប្រវត្តិរូបអ្នកប្រើប្រាស់ និងសេចក្តីសង្ខេបការជជែក) និងភ្នាក់ងារប្រអប់បញ្ចូលដែលមាន `MemorySearchPreviewTool`។ ឧបករណ៍នេះមាន
វិសាលភាពជា `{{$userId}}`ដែល Foundry បំពេញដោយយកពី `x-memory-user-id` បឋមកថាដែលអ្នកផ្ញើរាល់ពេលហៅ។

`demo` ដំណើរការការសន្ទនាបី៖

1. Alice និយាយថានាងជាអ្នកបរិភោគបួស ចូលចិត្តកាហ្វេលីងខ្លាំង និងធ្វើការជាមួយ Python។
2. ស្គ្រីបរង់ចាំ **ម្តង** (លំនាំដើម 70 វិនាទី) ព្រោះការស្រង់ចេញដំណើរការអសមកាល ហើយត្រូវបានពន្យារពេលដោយ
   `update_delay`.
3. ការសន្ទនាថ្មីស្រឡាងសម្រាប់ Alice សួរថាត្រូវបញ្ជាទិញអ្វី។ ភ្នាក់ងារនឹកឃើញព័ត៌មានរបស់នាង។
4. ការសន្ទនាថ្មីសម្រាប់ Bob សួរសំណួរដូចគ្នា។ ភ្នាក់ងារមិនដឹងអ្វីអំពីគាត់ទេ។

លទ្ធផលដែលបានសង្កេត (បានកាត់ឱ្យខ្លី):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ពិនិត្យ និងលុបអង្គចងចាំរបស់អ្នកប្រើប្រាស់

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

ធាតុទាំងប្រាំរួមមានព័ត៌មានប្រវត្តិរូប សេចក្តីសង្ខេបការជជែក និងធាតុ *បែបនីតិវិធី* ពីរ (ដែលបានរៀន
ការណែនាំ)។ អង្គចងចាំបែបនីតិវិធីត្រូវបានបើកតាមលំនាំដើម ដូច្នេះរំពឹងថានឹងមានច្រើនជាងព័ត៌មានដែលអ្នកបានវាយ។

### ឯកជនភាព និងសុវត្ថិភាព

- ឃ្លាំងអង្គចងចាំផ្ទុកទិន្នន័យផ្ទាល់ខ្លួន។ ជូនដំណឹងអ្នកប្រើប្រាស់អំពីអ្វីដែលត្រូវបានរក្សាទុក ហើយផ្តល់មធ្យោបាយឱ្យពួកគេលុបវា
  (`delete_scope` សម្រាប់អ្នកប្រើប្រាស់ម្នាក់ៗ; ការលុបឃ្លាំងមិនអាចត្រឡប់វិញបានទេ).
- ប្រើ `user_profile_details` ដើម្បីដកទិន្នន័យរសើបចេញ និង `default_ttl_seconds` (កំណត់នៅពេលបង្កើត)
  សម្រាប់ការផុតកំណត់ដោយស្វ័យប្រវត្តិ។
- អង្គចងចាំអាចត្រូវបានបំពុលដោយការចាក់បញ្ចូលប្រអប់បញ្ចូល។ ប្រើ Content Safety និងសាកល្បងប្រឆាំងនឹងការវាយប្រហារ។
- ដែនកំណត់៖ 100 វិសាលភាពក្នុងមួយឃ្លាំង និង 10,000 អង្គចងចាំក្នុងមួយវិសាលភាព។ មិនគាំទ្រជាមួយ VNet ទេ។

## 3. ជំនាញ

កំណែជំនាញទាំងពីរក្នុងថតនេះគឺ `skills/dev-onboarding/v1` និង `v2`។ កំណែទី 2 បន្ថែមជំហានបណ្តុះបណ្តាលសុវត្ថិភាពដែលចាំបាច់។ ថតនីមួយៗមាន
ជាមួយ `SKILL.md` និង `name` ផ្នែក `description` ខាងមុខ
របស់វា (ទាំងពីរមិនដាក់ក្នុងសញ្ញាដកស្រង់; ឈ្មោះប្រើអក្សរតូច លេខ និងសហសញ្ញា មិនលើស 64 តួអក្សរ).

### ប្រើ azd

ក្រុមពាក្យបញ្ជាគឺ `azd ai skill` (ឯកវចនៈ)។ ផ្នែកខាងមុខ `name` ត្រូវតែដូចគ្នានឹងឈ្មោះជំនាញ
ដូច្នេះប្រើច្បាប់ចម្លងនៃថតដែលមាន `name` ត្រូវនឹងជំនាញដែលអ្នកបង្កើត។

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` មិនដែលផ្លាស់ប្តូរកំណែដែលមានស្រាប់ទេ; វាបង្កើតកំណែបន្ទាប់។ `--set-default-version` ផ្លាស់ប្តូរ
លំនាំដើមសម្រាប់ការត្រឡប់ទៅកំណែមុន។

### ប្រើ SDK

`manage_skill.py` ប្រើ `project.beta.skills`។ វាបង្រួមថតទៅជា zip (ជាមួយ `SKILL.md` នៅឫសនៃបណ្ណសារ
ឫស)ពិនិត្យឈ្មោះ ហើយបង្ហោះវា។

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

ការបង្ហោះកំណែមួយក៏បានកំណត់វាជាកំណែលំនាំដើមដែរ ដូច្នេះដំណើរការ `default` នៅពេលអ្នកចង់ត្រឡប់ទៅកំណែមុន។

### ភ្ជាប់ទៅភ្នាក់ងារ ហើយសួរ

ការភ្ជាប់ត្រូវការតំបន់ និងគម្រោងដែលគាំទ្រ Microsoft Copilot harness (មើលជាមុន)។ ខ្ទាស់
កំណែ ដើម្បីកុំឱ្យភ្នាក់ងារផ្លាស់ប្តូរតាមពេលកំណែលំនាំដើមផ្លាស់ប្តូរ៖

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

ការឆ្លើយតបបានធ្វើតាមបញ្ជីត្រួតពិនិត្យរបស់ជំនាញ រួមទាំងជំហានសុវត្ថិភាពនៃកំណែទី 2។ ភ្នាក់ងារ Harness
អាចចូលប្រើបានតែតាមចំណុចបញ្ចប់ភ្នាក់ងាររបស់ខ្លួនប៉ុណ្ណោះ ហើយត្រូវការការសន្ទនារាល់ពេលហៅ ដែល
`ask` ជាអ្នកគ្រប់គ្រង។

## 4. សម្អាត

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

លុបភ្នាក់ងារជំនាញដោយប្រើ agents API (`force`)បន្ទាប់មកលុបការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលបង្កប់៖

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## ការដោះស្រាយបញ្ហា

| រោគសញ្ញា | ដំណោះស្រាយ |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | ប្រើ `--sku-name GlobalStandard`. |
| សម័យទីពីររបស់ Alice មិននឹកឃើញទេ | ការស្រង់ចេញដំណើរការអសមាកាល។ រង់ចាំយូរជាង `MEMORY_UPDATE_DELAY`ឬបង្កើន `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` បរាជ័យដោយសារកំហុសផ្ទៀងផ្ទាត់អត្តសញ្ញាណ | azd រក្សាទុកការចូលគណនីផ្ទាល់ខ្លួន៖ ដំណើរការ `azd auth login`។ ស្គ្រីប SDK ប្រើ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ប្រើ `get_openai_client(agent_name=...)` ជា `manage_skill.py ask` ដែរ។ |
| `conversation parameter is required` | បង្កើតការសន្ទនាជាមុន ហើយបញ្ជូនលេខសម្គាល់របស់វា។ |
| ការបង្ហោះជំនាញត្រូវបានបដិសេធ | មិនដាក់សញ្ញាដកស្រង់ `name` និង `description`ឈ្មោះស្មើនឹងឈ្មោះជំនាញ មិនលើស 512 ឯកសារ។ |

## អ្វីដែលបានផ្ទៀងផ្ទាត់

**បានសាកល្បងផ្ទាល់ (ថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 គម្រោងសាកល្បងដែលអាចបោះបង់បាន North Central US):** ការបង្កើតការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលបង្កប់
ឃ្លាំងអង្គចងចាំ និងភ្នាក់ងារ; ការនឹកចាំរវាងការសន្ទនាសម្រាប់អ្នកប្រើប្រាស់ម្នាក់ និងការញែកដាច់ពីគ្នាសម្រាប់ម្នាក់ទៀត;
`search_memories`, `delete_scope`លុបឃ្លាំង និងភ្នាក់ងារ; បង្កើតជំនាញដោយ SDK បង្កើតកំណែទីពីរ រាយបញ្ជី
កំណែ ប្តូរកំណែលំនាំដើម ភ្ជាប់ទៅភ្នាក់ងារ Copilot harness មួយ `ask`ហើយលុប; លុបការដាក់ឱ្យប្រើប្រាស់ម៉ូដែលបង្កប់
។

**មិនបានផ្ទៀងផ្ទាត់ផ្ទាល់:** ពាក្យបញ្ជា `azd ai skill` ទាំងនេះ (ការផ្ទៀងផ្ទាត់អត្តសញ្ញាណ azd បានបរាជ័យក្នុងបរិស្ថានសាកល្បង
ដូច្នេះបានពិនិត្យក្រៅបណ្តាញដោយផ្អែកលើជំនួយ CLI ប៉ុណ្ណោះ), `azd ai skill download`និង
ការភ្ជាប់ជំនាញទៅប្រអប់ឧបករណ៍។

**ក្រៅបណ្តាញ:** `tests/test_memory_and_skills.py` បានពិនិត្យផ្នែកខាងមុខរបស់ជំនាញ និងកំណែ ឯកសារ README
ពាក្យបញ្ជា និងមុខងារជំនួយគំរូ ដោយមិនប្រើបណ្តាញ។

## ប្រភព

- [អង្គចងចាំក្នុង Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [បង្កើត និងប្រើអង្គចងចាំ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [ជំនាញ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [ប្រើឧបករណ៍ និងជំនាញជាមួយ Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [កាលវិភាគបញ្ឈប់ការប្រើម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [ទម្រង់ Agent Skills](https://agentskills.io)

## ជំហានបន្ទាប់

ត្រឡប់ទៅ [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md) សម្រាប់ការរក្សាទុកការសន្ទនា ឬ
ទៅ [មេរៀនទី 6](../lesson-6-toolbox/README.md) ដើម្បីគ្រប់គ្រងឧបករណ៍ និងភ្ជាប់ជំនាញទៅប្រអប់ឧបករណ៍។

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->