# មេរៀនទី 14៖ អង្គចងចាំរយៈពេលវែង និងជំនាញដែលអាចប្រើឡើងវិញបានសម្រាប់ភ្នាក់ងារ Foundry (ការមើលជាមុន)

> **ស្ថានភាព៖ ការមើលជាមុន។ បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026.** ឃ្លាំងអង្គចងចាំ ឧបករណ៍ស្វែងរកអង្គចងចាំ Foundry
> ជំនាញ និង Microsoft Copilot harness សុទ្ធតែជាមុខងារមើលជាមុន។ ឈ្មោះ ដែនកំណត់ និងតំបន់អាច
> ផ្លាស់ប្តូរ។ សូមមើល [លក្ខខណ្ឌបន្ថែមសម្រាប់ការប្រើប្រាស់ Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## អ្វីដែលអ្នកនឹងរៀន

- របៀបដែល **ឃ្លាំងអង្គចងចាំ** រក្សាទុកព័ត៌មានអំពីអ្នកប្រើប្រាស់ពីការសន្ទនាមួយទៅការសន្ទនាមួយទៀត និងរបៀបដែលវាខុសពី
  ការរក្សាទុកការសន្ទនាក្នុង [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md).
- របៀបកំណត់វិសាលភាពអង្គចងចាំសម្រាប់អ្នកប្រើប្រាស់ម្នាក់ៗ ភ្ជាប់វាទៅភ្នាក់ងារដោយប្រើឧបករណ៍ស្វែងរកអង្គចងចាំ និងលុប
  អង្គចងចាំរបស់អ្នកប្រើប្រាស់។
- របៀបបង្កើត **ជំនាញ** (កញ្ចប់ដែលមានកំណែ `SKILL.md` កំណែ)បោះពុម្ពផ្សាយកំណែ 2 និងភ្ជាប់
  កំណែដែលបានកំណត់ជាក់លាក់ទៅភ្នាក់ងារ។
- របៀបដែលជំនាញខុសពីឧបករណ៍ និងម៉ាស៊ីនមេ MCP ដែលអ្នកបានគ្រប់គ្រងក្នុង [មេរៀនទី 6](../lesson-6-toolbox/README.md).

## តម្រូវការជាមុន

| តម្រូវការ | ព័ត៌មានលម្អិត |
|------|--------|
| គម្រោង Foundry | គម្រោង Microsoft Foundry នៅក្នុងតំបន់ដែលគាំទ្រអង្គចងចាំ (និង Copilot harness សម្រាប់ជំហានភ្ជាប់ជំនាញ). ពិនិត្យទំព័រ Learn នៅក្នុង [ប្រភព](#sources). |
| តួនាទី | Foundry User នៅលើគម្រោង |
| ម៉ូដែលជជែក | ការដាក់ឱ្យប្រើប្រាស់ `gpt-5.1` ម៉ូដែល (`FOUNDRY_MODEL`) |
| ម៉ូដែលបង្កើត embedding | ការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល embedding នៅក្នុងគម្រោងតែមួយ (`MEMORY_EMBEDDING_MODEL`). ឧទាហរណ៍របស់ Learn ប្រើ `text-embedding-3-small`. ពិនិត្យកាលវិភាគចូលនិវត្តន៍ម៉ូដែលមុនពេលជ្រើសរើស។ |
| ឧបករណ៍ | Python 3.12+ បានចូលគណនី Azure CLI (`az login`), `azd` 1.40.2 ឬថ្មីជាងនេះ ជាមួយផ្នែកបន្ថែម `azure.ai.skills` 1.0.1 |
| កញ្ចប់ | `pip install -r requirements.txt` (ប្រើ `azure-ai-projects` 2.11.0) |
| ថ្លៃចំណាយ | ការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល embedding ការហៅម៉ូដែល និងការទាញយកអង្គចងចាំ ត្រូវបានគិតថ្លៃ។ រក្សាសមត្ថភាពឱ្យតិច និងសម្អាតនៅចុងបញ្ចប់។ |

## 1. គោលគំនិត

### អង្គចងចាំ និងប្រវត្តិការសន្ទនា

| | ការរក្សាទុកការសន្ទនា (មេរៀនទី 5) | ឃ្លាំងអង្គចងចាំ (មេរៀននេះ ការមើលជាមុន) | ប្រវត្តិដែលអ្នករក្សាទុកដោយខ្លួនឯង |
|---|---|---|---|
| រក្សាទុក | រាល់វេននៃការសន្ទនាមួយ | ព័ត៌មានសង្ខេបអំពីអ្នកប្រើប្រាស់ សេចក្តីសង្ខេប និងការណែនាំដែលបានរៀន | អ្វីក៏ដោយដែលអ្នករចនា |
| អាយុកាល | ការសន្ទនាមួយ | ឆ្លងកាត់ការសន្ទនាច្រើន ដោយប្រើ `scope` | រហូតដល់អ្នកលុបវា |
| ការទាញយក | គ្មាន (ការចាក់ឡើងវិញ) | ដំណើរការដោយស្វ័យប្រវត្តិដោយម៉ូដែលជជែក បន្ទាប់មកបង្កើត embedding សម្រាប់ការស្វែងរក | អ្នកសរសេរវា |
| ត្រូវការ | លេខសម្គាល់ការសន្ទនា | ម៉ូដែលជជែក ម៉ូដែល embedding និងវិសាលភាពសម្រាប់អ្នកប្រើប្រាស់ម្នាក់ៗ | មូលដ្ឋានទិន្នន័យ និងកូដទាញយក |
| លុប | លុបការសន្ទនា | `delete_scope` សម្រាប់អ្នកប្រើប្រាស់ម្នាក់ ឬលុបឃ្លាំង | កូដរបស់អ្នក |

ប្រើអង្គចងចាំសម្រាប់ព័ត៌មានដែលភ្នាក់ងារ *បានរៀន* អំពីបុគ្គលម្នាក់។ ប្រើ Foundry IQ ឬ AI Search សម្រាប់ព័ត៌មានដែលបានរៀបចំ
របស់ក្រុមហ៊ុន និងការស្វែងរកឯកសារសម្រាប់ឯកសារផ្ទាល់ខ្លួនរបស់អ្នកប្រើប្រាស់។

### ជំនាញ ឧបករណ៍ និង MCP

| | ឧបករណ៍ ឬម៉ាស៊ីនមេ MCP ([មេរៀនទី 6](../lesson-6-toolbox/README.md)) | ជំនាញ (មេរៀននេះ ការមើលជាមុន) |
|---|---|---|
| អ្វីទៅជាវា | ចំណុចបញ្ចប់ដែលអាចហៅបាន និង *អនុវត្ត* អ្វីមួយ | ថតមួយដែលមាន `SKILL.md` ដែលប្រាប់ម៉ូដែល *ពីរបៀប* ធ្វើអ្វីមួយ |
| ការកំណត់កំណែ | កំណែប្រអប់ឧបករណ៍ | កំណែជំនាញដែលមិនអាចកែប្រែបាន បូកនឹងកំណែលំនាំដើមដែលអាចផ្លាស់ទីបាន |
| ដំណើរការកូដ | បាទ/ចាស នៅលើម៉ាស៊ីនមេ | ទេ វាជាការណែនាំ (បូកនឹងឯកសារយោងជាជម្រើស) |

អាចកំណត់ជំនាញឱ្យថេរនៅលើភ្នាក់ងារប្រអប់បញ្ចូលដែលប្រើ Microsoft Copilot harness (ការមើលជាមុន)ភ្ជាប់ទៅ
ប្រអប់ឧបករណ៍ ឬទាញយកទៅក្នុងគម្រោងភ្នាក់ងារ។

## 2. អង្គចងចាំ

### បង្កើតការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល embedding

ឃ្លាំងអង្គចងចាំត្រូវការការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល embedding។ បង្កើតមួយនៅក្នុងគណនី Foundry របស់អ្នក (ការដាក់ឱ្យប្រើប្រាស់ស្ថិតនៅលើ
គណនី មិនមែនលើការជាវទេ). សមត្ថភាព 1 គ្រប់គ្រាន់សម្រាប់មេរៀននេះ។ ប្រសិនបើ `Standard` មិនមានផ្តល់ជូន
នៅក្នុងតំបន់របស់អ្នកទេ សូមប្រើ `GlobalStandard`.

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

ចម្លង `.env.example`បំពេញព័ត៌មាន ហើយនាំចេញវា។ ឧទាហរណ៍សម្រាប់សម័យមួយ៖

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

`setup` បង្កើតឃ្លាំងអង្គចងចាំ (`MemoryStoreDefaultDefinition` ជាមួយម៉ូដែលជជែក និង embedding របស់អ្នក
បានបើកដំណើរការប្រវត្តិរូបអ្នកប្រើប្រាស់ និងសេចក្តីសង្ខេបការជជែក) និងភ្នាក់ងារប្រអប់បញ្ចូលដែលមាន `MemorySearchPreviewTool`. វិសាលភាពរបស់ឧបករណ៍
គឺ `{{$userId}}`ដែល Foundry បំពេញពី `x-memory-user-id` បឋមកថាដែលអ្នកផ្ញើរាល់ពេលហៅ។

`demo` ដំណើរការការសន្ទនាចំនួនបី៖

1. Alice និយាយថានាងជាអ្នកបរិភោគបួស ចូលចិត្តកាហ្វេអាំងខ្មៅ និងធ្វើការជាមួយ Python។
2. ស្គ្រីបរង់ចាំ **ម្តង** (លំនាំដើម 70 វិនាទី) ព្រោះការទាញយកដំណើរការមិនស្របពេល និងត្រូវបានពន្យារពេលតាមរយៈ
   `update_delay`.
3. ការសន្ទនាថ្មីស្រឡាងមួយសម្រាប់ Alice សួរថាគួរបញ្ជាទិញអ្វី។ ភ្នាក់ងារនឹកឃើញព័ត៌មានរបស់នាង។
4. ការសន្ទនាថ្មីមួយសម្រាប់ Bob សួរសំណួរដូចគ្នា។ ភ្នាក់ងារមិនដឹងអ្វីអំពីគាត់ទេ។

លទ្ធផលដែលបានសង្កេតឃើញ (បានកាត់ឱ្យខ្លី):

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

ធាតុទាំងប្រាំមានព័ត៌មានប្រវត្តិរូប សេចក្តីសង្ខេបការជជែក និងធាតុចំនួនពីរដែលជា *នីតិវិធី* ធាតុ (ដែលបានរៀន
ការណែនាំ). អង្គចងចាំនីតិវិធីត្រូវបានបើកតាមលំនាំដើម ដូច្នេះរំពឹងថានឹងមានច្រើនជាងព័ត៌មានដែលអ្នកបានវាយបញ្ចូល។

### ឯកជនភាព និងសុវត្ថិភាព

- ឃ្លាំងអង្គចងចាំរក្សាទុកទិន្នន័យផ្ទាល់ខ្លួន។ ប្រាប់អ្នកប្រើប្រាស់ថាតើមានអ្វីត្រូវបានរក្សាទុក ហើយផ្តល់វិធីឱ្យពួកគេលុបវា
  (`delete_scope` សម្រាប់អ្នកប្រើប្រាស់ម្នាក់ៗ; ការលុបឃ្លាំងគឺមិនអាចត្រឡប់វិញបានទេ).
- ប្រើ `user_profile_details` ដើម្បីមិនរាប់បញ្ចូលទិន្នន័យរសើប និង `default_ttl_seconds` (កំណត់នៅពេលបង្កើត)
  សម្រាប់ការផុតកំណត់ដោយស្វ័យប្រវត្តិ។
- អង្គចងចាំអាចត្រូវបានបំពុលដោយការបញ្ចូលប្រអប់បញ្ចូល។ ប្រើ Content Safety និងសាកល្បងការវាយប្រហារដោយចេតនា។
- ដែនកំណត់៖ វិសាលភាព 100 ក្នុងមួយឃ្លាំង និងអង្គចងចាំ 10,000 ក្នុងមួយវិសាលភាព។ មិនគាំទ្រជាមួយ VNet ទេ។

## 3. ជំនាញ

កំណែជំនាញទាំងពីរនៅក្នុងថតនេះគឺ `skills/dev-onboarding/v1` និង `v2`. កំណែ 2 បន្ថែមជំហានបណ្តុះបណ្តាលសុវត្ថិភាពដែល
តម្រូវឱ្យមាន។ ថតនីមួយៗមាន `SKILL.md` ជាមួយ `name` និង `description` ផ្នែកខាងមុខ
ទិន្នន័យមេតា (ទាំងពីរមិនដាក់ក្នុងសញ្ញាសម្រង់; ឈ្មោះប្រើអក្សរតូច លេខ និងសហសញ្ញា ហើយមានប្រវែងអតិបរមា 64 តួអក្សរ).

### ជាមួយ azd

ក្រុមពាក្យបញ្ជាគឺ `azd ai skill` (ទម្រង់ឯកវចនៈ). ទិន្នន័យមេតាផ្នែកខាងមុខ `name` ត្រូវតែស្មើនឹងឈ្មោះជំនាញ
ដូច្នេះប្រើច្បាប់ចម្លងនៃថតដែល `name` ត្រូវគ្នានឹងជំនាញដែលអ្នកបង្កើត។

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

`update` មិនដែលផ្លាស់ប្តូរកំណែដែលមានស្រាប់ទេ; វាបង្កើតកំណែបន្ទាប់។ `--set-default-version` ផ្លាស់ទី
លំនាំដើមសម្រាប់ការត្រឡប់ទៅកំណែមុន។

### ជាមួយ SDK

`manage_skill.py` ប្រើ `project.beta.skills`. វាបង្ហាប់ថតជា zip (ជាមួយ `SKILL.md` នៅឫសនៃបណ្ណសារ
ឯកសារ)ពិនិត្យឈ្មោះ ហើយបង្ហោះវា។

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

ការបង្ហោះកំណែក៏បានកំណត់វាជាលំនាំដើមដែរ ដូច្នេះដំណើរការ `default` នៅពេលអ្នកចង់ត្រឡប់ទៅកំណែមុន។

### ភ្ជាប់ទៅភ្នាក់ងារ ហើយសួរសំណួរ

ការភ្ជាប់តម្រូវឱ្យមានតំបន់ និងគម្រោងដែលគាំទ្រ Microsoft Copilot harness (ការមើលជាមុន). កំណត់
កំណែឱ្យថេរ ដើម្បីកុំឱ្យភ្នាក់ងារផ្លាស់ប្តូរតាមពេលដែលកំណែលំនាំដើមផ្លាស់ប្តូរ៖

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

ចម្លើយអនុវត្តតាមបញ្ជីត្រួតពិនិត្យរបស់ជំនាញ រួមទាំងជំហានសុវត្ថិភាពនៃកំណែ 2។ ភ្នាក់ងារ Harness
អាចចូលប្រើបានតែតាមរយៈចំណុចបញ្ចប់ភ្នាក់ងារផ្ទាល់ខ្លួនរបស់វាប៉ុណ្ណោះ ហើយត្រូវការការសន្ទនារាល់ពេលហៅ ដែល
`ask` ជាអ្នកគ្រប់គ្រង។

## 4. សម្អាត

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

លុបភ្នាក់ងារជំនាញដោយប្រើ API របស់ agents (`force`), បន្ទាប់មកលុបការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល embedding៖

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
| សម័យទីពីររបស់ Alice មិននឹកឃើញ | ការទាញយកដំណើរការមិនស្របពេល។ រង់ចាំយូរជាង `MEMORY_UPDATE_DELAY`ឬបង្កើន `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` បរាជ័យដោយសារកំហុសការផ្ទៀងផ្ទាត់ | azd រក្សាការចូលគណនីផ្ទាល់ខ្លួន៖ ដំណើរការ `azd auth login`. ស្គ្រីប SDK ប្រើ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ប្រើ `get_openai_client(agent_name=...)` ជា `manage_skill.py ask` ដូចគ្នា។ |
| `conversation parameter is required` | បង្កើតការសន្ទនាជាមុន ហើយបញ្ជូនលេខសម្គាល់របស់វា។ |
| ការបង្ហោះជំនាញត្រូវបានបដិសេធ | គ្មានសញ្ញាសម្រង់ `name` និង `description`, ឈ្មោះត្រូវគ្នានឹងឈ្មោះជំនាញ និងមានឯកសារអតិបរមា 512។ |

## អ្វីដែលបានផ្ទៀងផ្ទាត់

**បានសាកល្បងផ្ទាល់ (ថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 គម្រោងសាកល្បងដែលអាចបោះបង់បាន នៅ North Central US):** ការបង្កើតការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល embedding
ឃ្លាំងអង្គចងចាំ និងភ្នាក់ងារ; ការនឹកឃើញពីការសន្ទនាច្រើនសម្រាប់អ្នកប្រើប្រាស់ម្នាក់ និងការញែកដាច់ពីគ្នាសម្រាប់ម្នាក់ទៀត;
`search_memories`, `delete_scope`, ការលុបឃ្លាំង និងភ្នាក់ងារ; ការបង្កើតជំនាញ SDK កំណែទីពីរ រាយបញ្ជី
កំណែ ប្តូរកំណែលំនាំដើម ភ្ជាប់ទៅភ្នាក់ងារ Copilot harness មួយ `ask`និងលុប; លុបការដាក់ឱ្យប្រើប្រាស់ម៉ូដែល embedding
។

**មិនបានផ្ទៀងផ្ទាត់ផ្ទាល់:** ពាក្យបញ្ជា `azd ai skill` ទាំងនោះ (ការផ្ទៀងផ្ទាត់ azd បានបរាជ័យនៅក្នុង
បរិស្ថានសាកល្បង ដូច្នេះបានពិនិត្យក្រៅបណ្ដាញដោយផ្អែកលើជំនួយ CLI ប៉ុណ្ណោះ), `azd ai skill download`និង
ការភ្ជាប់ជំនាញទៅប្រអប់ឧបករណ៍។

**ការត្រួតពិនិត្យក្រៅបណ្ដាញ:** `tests/test_memory_and_skills.py` ពិនិត្យទិន្នន័យមេតាផ្នែកខាងមុខ និងកំណែរបស់ជំនាញ ឯកសារ README
ពាក្យបញ្ជា និងកម្មវិធីជំនួយគំរូ ដោយមិនប្រើបណ្ដាញ។

## ប្រភព

- [អង្គចងចាំក្នុង Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [បង្កើត និងប្រើអង្គចងចាំ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [ជំនាញ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [ប្រើឧបករណ៍ និងជំនាញជាមួយ Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [កាលវិភាគចូលនិវត្តន៍ម៉ូដែល](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [ទម្រង់ Agent Skills](https://agentskills.io)

## ជំហានបន្ទាប់

ត្រឡប់ទៅ [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md) សម្រាប់ការរក្សាទុកការសន្ទនា ឬ
ទៅ [មេរៀនទី 6](../lesson-6-toolbox/README.md) ដើម្បីគ្រប់គ្រងឧបករណ៍ និងភ្ជាប់ជំនាញទៅប្រអប់ឧបករណ៍។

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->