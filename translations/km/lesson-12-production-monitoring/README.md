# មេរៀនទី 12៖ តាមដានភ្នាក់ងារនៅក្នុងបរិស្ថានផលិតកម្ម (ការតាមដាន, KQL, ការវាយតម្លៃបន្ត)

> **ស្ថានភាព:** បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026។ ការតាមដានខាងម៉ាស៊ីនមេមានជាទូទៅហើយ; ខាងម៉ាស៊ីនភ្ញៀវ
> ការតាមដាន, ការវាយតម្លៃបន្ត និង Evaluation Alerts គឺជា **(ការមើលជាមុន)**. ជំហានដែលបានដំណើរការ
> ប្រឆាំងនឹង **អ្វីដែលបានផ្ទៀងផ្ទាត់**.

[មេរៀនទី 3](../lesson-3-agent-evals/README.md) បានបង្រៀនអ្នកឱ្យវាយតម្លៃភ្នាក់ងារមុនពេលដាក់ឱ្យប្រើប្រាស់ ហើយ
បានណែនាំអំពីការអង្កេតលទ្ធភាពមើលឃើញ។ មេរៀននេះនិយាយអំពី **ក្រោយពេលដាក់ឱ្យប្រើប្រាស់**: អ្នកស្វែងយល់ថាអ្នកប្រើប្រាស់ពិតប្រាកដ
ទទួលបានបទពិសោធន៍យ៉ាងដូចម្តេច លឿនប៉ុណ្ណា ចំណាយប៉ុន្មាន និងថាតើគុណភាពធ្លាក់ចុះឬអត់ ដោយមិនចាំបាច់អានកំណត់ហេតុដោយដៃ។

## អ្វីដែលអ្នកនឹងរៀន

- ភ្ជាប់ធនធាន **Application Insights** ដែលផ្អែកលើ workspace ទៅនឹងគម្រោង Foundry ដើម្បីឱ្យការដំណើរការភ្នាក់ងារនីមួយៗបង្កើត traces។
- បន្ថែម **ការតាមដានខាងម៉ាស៊ីនភ្ញៀវ** (មើលជាមុន) ដើម្បីឱ្យកូដផ្ទាល់ខ្លួនរបស់អ្នក និងការដំណើរការភ្នាក់ងារប្រើ trace ID ដូចគ្នា។
- សួរទិន្នន័យ telemetry ដោយប្រើ **KQL**: ការដំណើរការថ្មីៗ, ភាគរយ latency, អត្រាកំហុស, ការប្រើ token និងថ្លៃដើម។
- ភ្ជាប់ **ច្បាប់វាយតម្លៃបន្ត** (មើលជាមុន) ដើម្បីឱ្យគំរូនៃការឆ្លើយតបផ្ទាល់ត្រូវបានដាក់ពិន្ទុដោយស្វ័យប្រវត្តិ រួចអានពិន្ទុទាំងនោះ។
- ដឹងថា `azd ai agent monitor` ធ្វើអ្វី (សម្រាប់ hosted agents ប៉ុណ្ណោះ) និងកន្លែងដែលការជូនដំណឹងត្រូវបានប្រើ។

## តម្រូវការជាមុន

- បានបញ្ចប់មេរៀនទី 1–3; មានគម្រោង Microsoft Foundry ដែលមាន `gpt-5.1` ការដាក់ពង្រាយ; `az login` បានបញ្ចប់។
- Python 3.12+ និង `pip install -r requirements.txt` នៅថត root របស់ repository ព្រមទាំង
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- សិទ្ធិបង្កើតធនធាន Application Insights និង workspace Log Analytics, **Log Analytics Reader**
  លើធនធានទាំងនោះ ដើម្បីដំណើរការសំណួរ និង **Foundry User** សម្រាប់ managed identity របស់គម្រោង (ដែលច្បាប់វាយតម្លៃត្រូវការ).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ហើយបំពេញកន្លែងដាក់តម្លៃ។

## 1. ភ្ជាប់ Application Insights ទៅនឹងគម្រោង

បង្កើត workspace Log Analytics និងធនធាន Application Insights ដែលផ្អែកលើ workspace បន្ទាប់មកភ្ជាប់វា៖
នៅក្នុងផតថល Foundry ជ្រើស **ប្រតិបត្តិការ > អ្នកគ្រប់គ្រង** (ឬ **បង្កើត > ភ្នាក់ងារ > ដាន**) ហើយ **ភ្ជាប់** ធនធាន
Application Insights។ បន្ទាប់មក traces ខាងម៉ាស៊ីនមេសម្រាប់ prompt និង hosted agents នឹងហូរចូលដោយស្វ័យប្រវត្តិ;
អ្នកមិនចាំបាច់បន្ថែមកូដទេ។

ផតថលធ្វើកិច្ចការនេះដោយចុចតែម្តង។ ដើម្បីសរសេរស្គ្រីប សូមបង្កើតធនធានដោយប្រើ `az`រួចបន្ថែម project
connection ប្រភេទ `AppInsights` (connection គឺជាធនធានកូនរបស់គម្រោងក្នុង ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

ដាក់ connection string ក្នុង `.env` ជា `APPLICATIONINSIGHTS_CONNECTION_STRING` និង ARM id របស់ component ជា
`APPINSIGHTS_RESOURCE_ID`។ ការបង្កើតធនធាន App Insights ក៏បង្កើត *Failure Anomalies* smart-detector
alert rule នៅក្នុង resource group របស់អ្នកផងដែរ; សូមចងចាំវានៅពេល [សម្អាតធនធាន](#clean-up).

## 2. បង្កើតភ្នាក់ងារ និងបញ្ចេញ traces

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ការតាមដានខាងម៉ាស៊ីនភ្ញៀវ, **មើលជាមុន**) កំណត់រចនាសម្ព័ន្ធ Azure Monitor exporter សួរ
សំណួរតាមរយៈ Responses endpoint របស់គម្រោង ហើយបង្ហាញ **Trace ID**. សំណើត្រូវឆ្លងកាត់
project endpoint ដែលមាន `agent_reference`បើមិនដូច្នោះទេ ការវាយតម្លៃបន្តមិនអាចមើលឃើញសំណើទាំងនោះបានទេ។
Prompt និងចម្លើយ **មិនត្រូវបាន** កត់ត្រាទេ លុះត្រាតែអ្នកបញ្ជូន `--record-content`; ប្រើវាតែក្នុងការអភិវឌ្ឍប៉ុណ្ណោះ។
`--entra-auth` បញ្ចេញទិន្នន័យដោយប្រើ Entra identity របស់អ្នក ជំនួសឱ្យ connection-string key (មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់).

ទិន្នន័យ telemetry ចំណាយពេលប៉ុន្មាននាទីទើបបង្ហាញក្នុង Application Insights។ រង់ចាំម្តង រួចសួរទិន្នន័យ។ ភ្លាមៗបន្ទាប់ពីអ្នក
ភ្ជាប់ Application Insights សេវាកម្មអាចចំណាយពេលច្រើននាទីដើម្បីចាប់ផ្តើមបញ្ជូន spans ខាងម៉ាស៊ីនមេទៅកាន់វា៖
ក្នុងការត្រួតពិនិត្យផ្ទាល់ ការដំណើរការបីលើកដំបូងដែលបានផ្ញើភ្លាមៗក្រោយពេលភ្ជាប់ បង្កើតបានតែ spans ខាងម៉ាស៊ីនភ្ញៀវប៉ុណ្ណោះ ហើយ
ការដំណើរការដែលបានផ្ញើនៅពេលក្រោយបង្កើតបានទាំងពីរ។ ប្រសិនបើ spans ខាងម៉ាស៊ីនមេបាត់ សូមផ្ញើសំណួរបន្ថែមបន្ទាប់ពីរង់ចាំបន្តិច។

## 3. សួរទិន្នន័យ telemetry ដោយប្រើ KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

តម្លៃខាងលើគ្រាន់តែជាតម្លៃដាក់ជំនួសប៉ុណ្ណោះ; សូមប្រើតួលេខបច្ចុប្បន្នពីទំព័រតម្លៃ Foundry។
Agent spans ចូលក្នុងតារាង `dependencies` ។ វាលដែលសំណួរប្រើប្រាស់ ដែលសុទ្ធតែបានសង្កេតឃើញក្នុងការដំណើរការផ្ទាល់៖

| វាលក្នុង `customDimensions` | អត្ថន័យ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | ភ្នាក់ងារ និងកំណែណាដែលបានបង្កើត span |
| `gen_ai.request.model`, `gen_ai.response.model` | ម៉ូដែលដែលបានស្នើ និងម៉ូដែលដែលបានឆ្លើយតប (ការឆ្លើយតបមានបន្ថែមកន្ទុយកាលបរិច្ឆេទ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token ក្នុងការហៅម៉ូដែលនីមួយៗ លើ `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ភ្ជាប់ trace ទៅនឹងការសន្ទនា ឬការឆ្លើយតប |

មានចំណុចពីរដែលធ្វើឱ្យមនុស្សភ្ញាក់ផ្អើល៖

- **ការដំណើរការនីមួយៗបង្ហាញពីរដង.** សេវាកម្មបញ្ចេញ `invoke_agent <name>:<version>` ហើយ ជាមួយការតាមដានខាងម៉ាស៊ីនភ្ញៀវ
  ដំណើរការរបស់អ្នកបញ្ចេញ `invoke_agent <name>`។ Service span មាន `gen_ai.agent.version`; សំណួរអំពីការដំណើរការ ចំនួន និង
  កំហុស រក្សាទុកតែ span នោះ ដើម្បីរាប់ការដំណើរការនីមួយៗតែម្តង។
- **ឈ្មោះម៉ូដែលមានកន្ទុយកាលបរិច្ឆេទ** (ឧទាហរណ៍ `gpt-5.1-2025-11-13`), ដូច្នេះត្រូវដាក់ជាក្រុមតាមម៉ូដែល មិនមែនតាមឈ្មោះ deployment ទេ។

បានសង្កេតឃើញក្នុងការដំណើរការផ្ទាល់ (សំណួរ 3): `chat` p50 ប្រហែល 1.7 s, service `invoke_agent` p50 ប្រហែល 2.5 s ហើយ
មាន 266 input និង 505 output tokens។ សំណួរអំពីកំហុសមិនបានត្រឡប់មកជាជួរទិន្នន័យទេ ព្រោះគ្មានអ្វីបរាជ័យ។ សំណួរអំពីការបរាជ័យនៃការហៅឧបករណ៍
សំណួរអំពីការបរាជ័យ (`execute_tool`) ត្រូវបានសរសេរដូចគ្នា ប៉ុន្តែ **មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់**: ភ្នាក់ងារសាកល្បងមិនមានឧបករណ៍ទេ។

## 4. ដាក់ពិន្ទុចរាចរណ៍ផ្ទាល់ដោយប្រើការវាយតម្លៃបន្ត (មើលជាមុន)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

ច្បាប់ដំណើរការលើ `responseCompleted`, យកគំរូភាគរយនៃការឆ្លើយតប (`--sampling-rate`) ហើយកំណត់ពិដានថ្លៃដើមដោយប្រើ
`--max-hourly-runs` (លំនាំដើមរបស់សេវាកម្មគឺ 100 ដំណើរការក្នុងមួយម៉ោង)។ ការឆ្លើយតបនីមួយៗដែលយកជាគំរូក្លាយជាការវាយតម្លៃមួយ
ដែលត្រូវបានដាក់ពិន្ទុដោយអ្នកវាយតម្លៃ (លំនាំដើម៖ ភាពពាក់ព័ន្ធ, ការប្រកាន់ខ្ជាប់ភារកិច្ច, អំពើហិង្សា)។ ប្រើអត្រាយកគំរូទាបសម្រាប់
ចរាចរណ៍ផ្ទាល់។ `scheduled` variant (`--interval-hours`, `--max-traces`) ដាក់ពិន្ទុដានថ្មីៗតាមកាលវិភាគ; វា
**ជាការមើលជាមុន** ហើយ **មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់**.

លទ្ធផលផ្ទាល់៖ ការឆ្លើយតបបីបានបង្កើតការដំណើរការដែលបញ្ចប់ចំនួនបី។ សំណើមិនពាក់ព័ន្ធដែលភ្នាក់ងារបាន
បដិសេធយ៉ាងត្រឹមត្រូវ ទទួលបានពិន្ទុ 1.0 លើភាពពាក់ព័ន្ធ ហើយមិនឆ្លងកាត់កម្រិតនោះទេ។ នេះជាការរំលឹកឱ្យអានលទ្ធផលបរាជ័យមុនពេលអ្នក
ចាត់វិធានការលើវា៖ ការបដិសេធអាចជាអាកប្បកិរិយាត្រឹមត្រូវ។

**API មួយណា?** វគ្គសិក្សាប្រើ `openai_client.evals.create` បូកនឹង `project_client.evaluation_rules.create_or_update`
ពីព្រោះនោះជាអ្វីដែលទំព័រ Learn ស្តីពីការវាយតម្លៃបន្តបានចងក្រងឯកសារនៅពេលនេះ។ OpenAI SDK បង្ហាញ
`DeprecationWarning` ថា Evals API ត្រូវបានលែងប្រើ ហើយ Learn មិនបានលើកឡើងពីវាទេ។ សូមពិនិត្យទំព័រឡើងវិញ
មុនពេលអ្នកចាប់ផ្តើមប្រើវា; មេរៀននេះមិនប៉ាន់ស្មានពីអ្វីដែលមកជំនួសវាទេ។

## 5. មើលកំណត់ហេតុផ្ទាល់ដោយប្រើ `azd ai agent monitor`

សម្រាប់ **hosted** agent (មេរៀនទី 4, 5 និង 8) អ្នកអាចចាក់ផ្សាយកំណត់ហេតុ container៖

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

វាមិនដំណើរការសម្រាប់ prompt agent ក្នុងមេរៀននេះទេ។ ទង់ជម្រើសត្រូវបានពិនិត្យជាមួយ `azd ai agent monitor
--help` (azd agents 1.3.1) ប៉ុន្តែពាក្យបញ្ជានេះ **មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់**.

## 6. ការជូនដំណឹង និងផ្ទាំងគ្រប់គ្រង (ជំហានបន្ទាប់)

មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់ លើកលែងតែការបង្កើត Application Insights ក៏បង្កើត *Failure Anomalies* alert rule ផងដែរ។
ផ្ទាំង **បង្កើត > ភ្នាក់ងារ > តាមដាន** របស់ Foundry បង្ហាញការវាយតម្លៃដែលកើតឡើងជាប្រចាំ និងការធ្វើ red teaming តាមកាលវិភាគ (មើលជាមុន)
និង Evaluation Alerts (មើលជាមុន)។ Azure Monitor alert rules លើ KQL ផ្ទាល់ខ្លួនរបស់អ្នក (ឧទាហរណ៍ អត្រាកំហុសលើសពី
កម្រិតកំណត់) គឺជាជំហានបន្ទាប់; បង្កើតវាពីសំណួរក្នុង `kql_queries.py`.

## អ្វីដែលបានផ្ទៀងផ្ទាត់

បានផ្ទៀងផ្ទាត់នៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ដោយប្រើ azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 និង openai 3.63.0 លើគម្រោងផ្ទាល់៖
ការបង្កើតធនធាន, project connection, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` និង `errors` ដោយប្រើតម្រងចុងក្រោយលើ `gen_ai.agent.version`, បានពិនិត្យ
ធៀបនឹងចំនួនដើមនៃ span ទាំងពីរប្រភេទ; `trace`, `latency` និង `tokens` ក្នុងការដំណើរការមុន),
`create_evaluation_rule.py` (អ្នកវាយតម្លៃ, continuous, list, results, pause, resume, delete) និងការសម្អាត។
សំណួរ `errors` មិនបានត្រឡប់មកជាជួរទិន្នន័យទេ ព្រោះគ្មានអ្វីបរាជ័យ ដូច្នេះផ្លូវដោះស្រាយកំហុសរបស់វាមិនត្រូវបានសាកល្បងក្នុងបរិស្ថានផ្ទាល់ទេ។
**មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់:** ច្បាប់ដែលបានកំណត់ពេល, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
សំណួរអំពីការបរាជ័យនៃការហៅឧបករណ៍, ច្បាប់ជូនដំណឹង និងទិដ្ឋភាពក្នុងផតថល។ ការធ្វើតេស្តក្រៅបណ្ដាញក្នុង
`tests/test_production_monitoring.py` មិនត្រូវការបណ្ដាញទេ។

## សម្អាតធនធាន

លុបតាមលំដាប់នេះ។ លុបច្បាប់ដែលបានកំណត់ពេលជាមុន ដើម្បីបញ្ឈប់ការគិតថ្លៃ៖

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## ការដោះស្រាយបញ្ហា

| រោគសញ្ញា | ដំណោះស្រាយ |
|---|---|
| សំណួរមិនត្រឡប់មកជាជួរទិន្នន័យ | រង់ចាំពីរបីនាទីបន្ទាប់ពីការដំណើរការ; ពិនិត្យចន្លោះពេល និង `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ម៉ាស៊ីនយឺត; កំណត់ `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| ការដំណើរការវាយតម្លៃបញ្ចប់ដោយបរាជ័យ | ហៅភ្នាក់ងារតាមរយៈ Responses endpoint របស់គម្រោងដែលមាន `agent_reference`. |
| ការអនុញ្ញាតច្បាប់វាយតម្លៃត្រូវបានបដិសេធ | ផ្តល់សិទ្ធិឱ្យ managed identity របស់គម្រោងជា **Foundry User** លើធនធាន Foundry។ |
| សំណួរត្រូវបានហាមឃាត់ | បន្ថែម **Log Analytics Reader** (និង Privileged Monitoring Data Reader សម្រាប់តារាងដែលត្រូវបានការពារ). |
| HTTP 429 ពី query API | កម្មវិធីជំនួយនឹងរង់ចាំ រួចសាកល្បងម្តងទៀត; បន្ថយចន្លោះពេល។ |
| ចំនួនមើលទៅដូចជាកើនទ្វេដង | អ្នកកំពុងរាប់ spans ខាងម៉ាស៊ីនភ្ញៀវ និងម៉ាស៊ីនមេ; ត្រងតាម `gen_ai.agent.version`. |

## ប្រភព

- [រៀបចំការតាមដានសម្រាប់ Foundry agents](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ការតាមដានខាងម៉ាស៊ីនភ្ញៀវ (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [ការវាយតម្លៃបន្ត និងតាមកាលវិភាគ (មើលជាមុន)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ផ្ទាំងគ្រប់គ្រងតាមដានភ្នាក់ងារ](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## ជំហានបន្ទាប់

- ប្រើសញ្ញាទាំងនេះដើម្បីកែលម្អភ្នាក់ងារក្នុង [មេរៀនទី 9](../../../lesson-9-agent-optimizer).
- កំណត់លក្ខខណ្ឌចេញផ្សាយដោយផ្អែកលើការវាយតម្លៃ និងដាក់ឱ្យប្រើប្រាស់ដោយសុវត្ថិភាពក្នុង [មេរៀនទី 13](../../../lesson-13-agent-cicd).
- កំណត់ពេលដំណើរការដែលកើតឡើងជាប្រចាំ ឬបង្កឡើងដោយព្រឹត្តិការណ៍ដោយប្រើ [មេរៀនទី 10៖ ទម្លាប់](../lesson-10-routines/README.md) (មើលជាមុន).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->