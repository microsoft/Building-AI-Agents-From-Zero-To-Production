# មេរៀនទី 10៖ ដំណើរការ agent តាមកាលវិភាគ ឬព្រឹត្តិការណ៍ដោយប្រើ routines (ការមើលជាមុន)

> **ការមើលជាមុន.** Routines និងផ្នែកបន្ថែម `azd ai routine` ស្ថិតក្នុងការមើលជាមុន ហើយអាចមានការផ្លាស់ប្តូរ។ មេរៀននេះត្រូវបានផ្ទៀងផ្ទាត់ធៀបនឹង Microsoft Learn និងសេវាកម្មផ្ទាល់នៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

មកដល់ពេលនេះ អ្នកបានចាប់ផ្តើមដំណើរការ agent ទាំងអស់ដោយខ្លួនឯង។ **routine** ប្រាប់ Microsoft Foundry ឱ្យហៅ agent ជំនួសអ្នក នៅពេល trigger មួយដំណើរការ៖ តាមពេលវេលា តាមកាលវិភាគ cron ឬនៅពេលមានព្រឹត្តិការណ៍មកដល់។ ក្នុងមេរៀននេះ អ្នកនឹងបង្កើត agent «សេចក្តីសង្ខេបប្រជុំប្រចាំថ្ងៃ» តូចមួយ ដំណើរការវាតាម routine ម្តងតែមួយ និង routine cron មួយ ពិនិត្យមើលការដំណើរការ ហើយលុបអ្វីៗទាំងអស់ចោល។

## អ្វីដែលបានផ្ទៀងផ្ទាត់

| ផ្នែក | ស្ថានភាព |
|------|--------|
| ការធ្វើតេស្តក្រៅបណ្តាញ (`tests/test_routines.py`)៖ ស្គីម៉ា YAML, កម្រិតអប្បបរមារបស់ cron, តក្កវិជ្ជាជំនួយ, ពាក្យបញ្ជា README, គ្មាន identifier | ឆ្លងកាត់ក្នុងមូលដ្ឋាន; CI ដំណើរការតេស្តទាំងនេះលើរាល់ pull request |
| ការបង្កើត agent និង routines ដោយប្រើ Python SDK; routine ម្តងតែមួយ និង routine `*/5` cron បានដំណើរការ ហើយបញ្ចប់ទាំងពីរ; `enable`, `disable`, `dispatch`, `list`, `delete` | ដំណើរការផ្ទាល់នៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 |
| `azd ai routine create --file`, `show`, `delete` | ដំណើរការផ្ទាល់។ `list` បានត្រឡប់ «រកមិនឃើញ routines» ទោះបីមាន routines ក៏ដោយ; ប្រើ SDK ដើម្បី `list` (មើល [ការដោះស្រាយបញ្ហា](#troubleshooting)) |
| ការអានចម្លើយរបស់ agent សម្រាប់ការដំណើរការ routine | **មិនបានផ្ទៀងផ្ទាត់.** កំណត់ត្រាការដំណើរការផ្តល់ `response_id`មួយ ប៉ុន្តែការទាញយកវាពី Responses API បានត្រឡប់ 404 ក្នុងការធ្វើតេស្តរបស់យើង |
| Trigger ព្រឹត្តិការណ៍ (`github_issue`Teams `custom`) | **មិនបានដំណើរការ.** វាទាមទារការតភ្ជាប់ GitHub ឬ Teams; ពិពណ៌នាដោយយោងតែពី Learn ប៉ុណ្ណោះ |
| `azd ai routine update`និង `create` ជាមួយ `--trigger/--at/--time-zone` flags | **មិនបានដំណើរការផ្ទាល់** |

## គោលបំណងសិក្សា

- ពន្យល់ថា routine ជាអ្វី និងមិនមែនជាអ្វី។
- ជ្រើសរើស trigger (ម្តងតែមួយ កើតឡើងវិញ ព្រឹត្តិការណ៍) ហើយគោរពដែនកំណត់របស់វា។
- សរសេរ routine ជាឯកសារ YAML ឬបង្កើតវាពីបន្ទាត់ពាក្យបញ្ជា ឬ Python។
- អានប្រវត្តិការដំណើរការ ផ្អាក routine និង **លុបវា** ដើម្បីឱ្យវាឈប់ចំណាយ tokens។

## តម្រូវការជាមុន

- មេរៀនទី 1-2 (prompt agent) ហើយ សម្រាប់ករណីដែលបង្ហោះលើសេវាកម្ម [មេរៀនទី 4](../lesson-4-agentdeployment/README.md) និង [មេរៀនទី 5](../lesson-5-hosted-agents-production/README.md).
- គម្រោង Microsoft Foundry ដែលមាន `gpt-5.1` deployment នៅក្នុង [តំបន់ដែលគាំទ្រ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (មិនមែន UK West, Switzerland West, Japan West, UAE North ឬ Norway East).
- តួនាទី **Foundry User** ឬខ្ពស់ជាងនេះ (នៅក្នុងគម្រោង។) លើគម្រោង។
- Python 3.12+, Azure CLI (`az login`) និង Azure Developer CLI (`azd`) ដែលមានផ្នែកបន្ថែម routines៖ `azd ext install azure.ai.routines`.

> **ថ្លៃដើម.** routine បន្តដំណើរការម្តងហើយម្តងទៀត ហើយរាល់ការដំណើរការហៅ model រហូតដល់អ្នកលុបវាចោល។ លុប routine ទាំងអស់ដែលអ្នកបានបង្កើត។ ផ្នែក [សម្អាត](#clean-up) គួរតែស្ថិតក្នុងគំនិតអ្នកតាំងពីដំបូង មិនមែនចាំដល់ចុងក្រោយទេ។

## 1. អ្វីទៅជា routine

routine គឺជាច្បាប់ដែលបានរក្សាទុក៖ **trigger មួយ** បូកនឹង **សកម្មភាពមួយ**. នៅពេល trigger ដំណើរការ Foundry ហៅ agent របស់អ្នកជាមួយធាតុបញ្ចូលដែលអ្នកបានរក្សាទុក។ routine មិនមែនជា៖

| វាមិនមែនជា | មូលហេតុ |
|-----------|-----|
| ការ [A2A](../lesson-7-multi-agent-a2a/README.md) ហៅ | A2A គឺជា agent មួយហៅ agent មួយទៀត ខណៈពេលអ្នករង់ចាំ។ routine មិនមានអ្នកហៅទេ៖ ក្រោយមក វេទិកាជាអ្នកហៅ។ |
| ការងារ CI ឬ cron នៅលើម៉ាស៊ីនរបស់អ្នក | វាដំណើរការនៅក្នុង Foundry ដោយប្រើអត្តសញ្ញាណរបស់ agent ទោះបីកុំព្យូទ័រយួរដៃរបស់អ្នកបិទក៏ដោយ។ |
| រង្វិលជុំផ្ទាល់របស់ agent ដែលបានបង្ហោះ | agent ដែលបានបង្ហោះដំណើរការកូដរបស់អ្នកនៅពេលត្រូវបានហៅ។ routine ជាអ្នកសម្រេច *ពេលណា* ត្រូវហៅវា។ ឧបករណ៍រំលឹកដែលមានតែសម្រាប់ hosted agent អនុញ្ញាតឱ្យ agent កំណត់ពេលឱ្យខ្លួនឯងជំនួសវិញ។ |

### ប្រភេទ Trigger

| Trigger `type` | ដំណើរការ | ដែនកំណត់ |
|----------------|-------|--------|
| `schedule` | តាមកន្សោម cron 5 វាល | ចន្លោះពេលដំណើរការយ៉ាងតិច 5 នាទី (សេវាកម្មបដិសេធ `*/2 * * * *`); `time_zone` ត្រូវការ (ឈ្មោះ IANA ឬ Windows) |
| `timer` | ម្តង នៅពេល ISO 8601 ដែលមាន UTC offset | ដំណើរការម្តង; វាមិនកើតឡើងវិញទេ |
| `github_issue` | នៅពេល issue ត្រូវបានបើក ឬបិទ | ត្រូវការការតភ្ជាប់ GitHub, ម្ចាស់, ឃ្លាំង និង `issue_event` |
| `custom` (Teams) | នៅពេលមានសារថ្មីក្នុង channel | ត្រូវការការតភ្ជាប់ Teams និងព័ត៌មានលម្អិត channel |

### សកម្មភាព ធាតុបញ្ចូល និងអត្តសញ្ញាណ

- សកម្មភាពគឺ `invoke_agent_responses_api` (ពិធីការ Responses) ឬ `invoke_agent_invocations_api`. ដាក់ឈ្មោះគោលដៅដោយប្រើតែមួយក្នុងចំណោម `agent_name` ឬ `agent_endpoint_id`. Prompt agent និង hosted agent ដំណើរការបាន; workflow agent មិនដំណើរការទេ។
- `input` គឺជាអ្វីដែល agent ទទួលបាន។ សម្រាប់ trigger ព្រឹត្តិការណ៍ ទិន្នន័យ payload របស់ព្រឹត្តិការណ៍នឹងជំនួសវា។
- តាមលំនាំដើម routine ដំណើរការដោយប្រើ **អត្តសញ្ញាណរបស់ agent**. `authorization.identity: creator` ដំណើរការវាជាអ្នក ប៉ុន្តែអ្នកអាចកំណត់វាបានតែនៅពេលបង្កើត routine ប៉ុណ្ណោះ។
- ការបញ្ជូនដែលបរាជ័យ នឹងត្រូវបានព្យាយាមម្តងទៀត (រហូតដល់ 5 ដង). ការដំណើរការត្រូវបានសម្គាល់ថាបានបញ្ចប់ នៅពេល endpoint របស់ agent ទទួលការហៅដោយស្ថានភាព 2xx មិនមែននៅពេល agent បញ្ចប់ការងាររបស់វាទេ។

### ឯកសារ YAML ឬបន្ទាត់ពាក្យបញ្ជា?

| ប្រើ | នៅពេល |
|-----|------|
| ឯកសារ YAML (`--file`ឬ `manage_routines.py create FILE`) | អាចពិនិត្យឡើងវិញបាន អាចធ្វើម្តងទៀតបាន និងអាចដាក់ក្នុង source control |
| Flags (`azd ai routine create --trigger ...`) | ការសាកល្បងរហ័ស |

**ឈ្មោះវាលខុសគ្នាតាមឧបករណ៍.** ឯកសារនៅក្នុង [`routines/`](../../../lesson-10-routines/routines) ប្រើឈ្មោះ camelCase `azd` រំពឹងថានឹងប្រើ (`cronExpression`, `timeZone`, `agentName`). `azd` ត្រូវបានបដិសេធ snake_case នៅក្នុង `--file` ក្នុងការធ្វើតេស្តរបស់យើង។ REST API និង Python SDK ប្រើ snake_case (`cron_expression`)ដូច្នេះ `manage_routines.py` បម្លែងជំនួសអ្នក។

## 2. បង្កើត agent គោលដៅ

agent គំរូនេះមានតែ instructions ប៉ុណ្ណោះ៖ វាបម្លែងកំណត់ចំណាំមួយចំនួនទៅជាសេចក្តីសង្ខេបប្រជុំប្រចាំថ្ងៃចំនួនបីចំណុច។ កំណត់ endpoint រួចបង្កើតវា។

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. មើល routine ជាមុនដោយមិនបញ្ជូនវា

`--dry-run` ផ្ទៀងផ្ទាត់ឯកសារ (កម្រិតអប្បបរមារបស់ cron, តំបន់ពេលវេលា, trigger មួយ, វាល agent មួយ) ហើយបង្ហាញ SDK body។ គ្មានអ្វីត្រូវបានបង្កើតទេ។

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ដំណើរការម្តង ក្នុងរយៈពេលប្រាំនាទីពីនេះ

`--run-in-minutes` ជំនួសកាលបរិច្ឆេទ placeholder ក្នុងឯកសារដោយ «ឥឡូវនេះបូក N នាទី» ជា UTC។

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

ភ្លាមៗបន្ទាប់ពីបង្កើតរួច `runs` បង្ហាញការដំណើរការមួយរួចហើយ `Running` ក្នុងដំណាក់កាល `queued`. ដំណើរការវាម្តងទៀតបន្ទាប់ពីពេលវេលាកន្លងផុត៖ វាក្លាយជា `Finished` / `completed`ដោយមាន `attempt_source` `timer_delivery`និង `response_id` ព្រមទាំង `task_id`. ក្នុងការធ្វើតេស្តរបស់យើង ការដំណើរការបានបញ្ចប់ប្រហែលមួយវិនាទីបន្ទាប់ពីពេល trigger របស់វា។

បញ្ជាឱ្យ routine ដំណើរការតាមតម្រូវការដោយប្រើ `dispatch`; ធាតុបញ្ចូលមានសុពលភាពសម្រាប់ការដំណើរការនេះតែមួយប៉ុណ្ណោះ៖

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. ដំណើរការតាមកាលវិភាគ រួចផ្អាកវា

បង្កើត routine សម្រាប់ថ្ងៃធ្វើការ រាយបញ្ជីវា រួចបិទ និងបើកវាឡើងវិញ។ routine ដែលបានបិទ នឹងមិនដំណើរការឡើយ។

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

ឯកសារ `*.disabled.yaml` ទាំងពីរបង្ហាញ routines ដែលបានបង្កើតដោយប្រើ `enabled: false`៖ សេចក្តីសង្ខេបចុងសប្តាហ៍ថ្ងៃសុក្រ និងមួយទៀតដែលប្រើ `authorization.identity: creator`. បង្កើតវាក្នុងស្ថានភាពបិទ អានវាដោយប្រើ `show`ហើយបើកវាតែនៅពេលអ្នកមានបំណងប៉ុណ្ណោះ។

## 6. ធ្វើដូចគ្នាដោយប្រើ `azd`

`azd` អានឯកសារដូចគ្នា។ ពាក្យបញ្ជាត្រូវការ project endpoint (`-p`ឬ `azd ai project set`) និង session ដែលបានចូលគណនី `az` . នៅលើម៉ាស៊ីនយឺត ការហៅលើកដំបូងអាចបរាជ័យដោយសារកំហុសចូលគណនី រហូតដល់ token របស់ Azure CLI ត្រូវបានរក្សាទុកក្នុង cache; ដំណើរការ `az account get-access-token` ម្តង រួចសាកល្បងម្តងទៀត។

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Flags សម្រាប់ការសាកល្បងរហ័ស ឧទាហរណ៍ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ប្រភេទ trigger, ប្រភេទសកម្មភាព និងអត្តសញ្ញាណសម្រាប់ការបញ្ជូន អាចកំណត់បានតែនៅពេលបង្កើតប៉ុណ្ណោះ; `update` ផ្លាស់ប្តូរអ្វីៗដែលនៅសល់។ ដំណើរការ `azd ai routine create --help` ដើម្បីមើលបញ្ជីទាំងមូល។

## សម្អាត

លុប **routines ជាមុន រួចទើបលុប agent**. routine ដែលទុកចោល នឹងបន្តហៅ agent ដែលលែងមាន ឬបន្តចំណាយ tokens ប្រសិនបើវានៅមាន។ ឈ្មោះដែលមិនធ្លាប់ត្រូវបានបង្កើត នឹងរាយការណ៍ថា «រកមិនឃើញ»។

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` គួរតែមិនបង្ហាញអ្វីដែលជារបស់អ្នកឡើយ មុនពេលអ្នកលុប agent។

## សាកល្បងផ្នែកក្រៅបណ្តាញ

ពីថត root របស់ repository៖ `python -m unittest discover -v -s tests -p test_routines.py`. វាមិនត្រូវការការចូលប្រើ Azure ទេ។

## ការដោះស្រាយបញ្ហា

| រោគសញ្ញា | មូលហេតុ និងដំណោះស្រាយ |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | ចន្លោះពេល cron តិចជាង 5 នាទី។ ប្រើ `*/5` ឬយូរជាងនេះ។ |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | អ្នកបានផ្តល់ឱ្យ `azd` ពាក្យបញ្ជា create នូវឯកសារ snake_case . ប្រើ camelCase ឬបង្កើតវាដោយប្រើ `manage_routines.py`. |
| `azd` បរាជ័យដោយមាន `AzureDeveloperCLICredential: exit status 1` | ការទាញយក token យឺត។ ដំណើរការ `az` ម្តង រួចព្យាយាមម្តងទៀត។ `az account get-access-token` សារថា «រកមិនឃើញ routines» |
| `azd ai routine list` បានឃើញនៅក្នុង 1.0.0 ខណៈសេវាកម្មមាន routines។ ប្រើ | routine ម្តងតែមួយមិនដំណើរការ `python manage_routines.py list`. |
| ស្ថិតនៅក្នុងអតីតកាល គ្មាន UTC offset ឬ routine ត្រូវបានបិទ។ | `at` 404 នៅពេលទាញយក |
| របស់ការដំណើរការ `response_id` | បានឃើញក្នុងការធ្វើតេស្តរបស់យើង; អានកំណត់ត្រាការដំណើរការពី `runs` ជំនួសវិញ។ |
| កំហុសសិទ្ធិ | អ្នកត្រូវការតួនាទី Foundry User ឬខ្ពស់ជាងនេះនៅក្នុងគម្រោង។ |

## ជំហានបន្ទាប់

- តាមដានការដំណើរការ routine, ថ្លៃដើម និងការបរាជ័យនៅក្នុង [មេរៀនទី 12៖ ការត្រួតពិនិត្យផលិតកម្ម](../lesson-12-production-monitoring/README.md).
- ប្រៀបធៀបជាមួយការហៅ agent ទៅ agent នៅក្នុង [មេរៀនទី 7៖ A2A](../lesson-7-multi-agent-a2a/README.md).

## ប្រភព

- [ដំណើរការ agent ដោយប្រើ routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ឧបករណ៍រំលឹកសម្រាប់ hosted agent (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->