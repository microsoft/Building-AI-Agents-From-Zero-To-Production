# មេរៀនទី 12៖ តាមដានភ្នាក់ងារក្នុងបរិស្ថានផលិតកម្ម (ការតាមដាន, KQL, ការវាយតម្លៃបន្ត)

> **ស្ថានភាព:** បានពិនិត្យនៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026។ ការតាមដានខាងម៉ាស៊ីនមេមានជាទូទៅហើយ; ការតាមដានខាងម៉ាស៊ីនភ្ញៀវ
> ការតាមដាន, ការវាយតម្លៃបន្ត និង Evaluation Alerts គឺជា **(កំណែសាកល្បង)**. ជំហានដែលបានដំណើរការ
> ទល់នឹង **អ្វីដែលបានផ្ទៀងផ្ទាត់**.

[មេរៀនទី 3](../lesson-3-agent-evals/README.md) បានបង្រៀនអ្នកឱ្យវាយតម្លៃភ្នាក់ងារមុនពេលដាក់ឱ្យប្រើប្រាស់ និង
បានណែនាំអំពីការសង្កេត។ មេរៀននេះនិយាយអំពី **បន្ទាប់ពីដាក់ឱ្យប្រើប្រាស់**: អ្នកស្វែងយល់ថាអ្នកប្រើប្រាស់ពិតប្រាកដ
មានបទពិសោធន៍យ៉ាងដូចម្តេច ល្បឿន និងថ្លៃចំណាយប៉ុន្មាន ហើយថាតើគុណភាពធ្លាក់ចុះដែរឬទេ ដោយមិនចាំបាច់អានកំណត់ហេតុដោយដៃ។

## អ្វីដែលអ្នកនឹងរៀន

- ភ្ជាប់ធនធាន **Application Insights** ដែលប្រើ workspace ទៅនឹងគម្រោង Foundry ដើម្បីឱ្យការដំណើរការភ្នាក់ងារនីមួយៗបង្កើត traces។
- បន្ថែម **ការតាមដានខាងម៉ាស៊ីនភ្ញៀវ** (កំណែសាកល្បង) ដើម្បីឱ្យកូដផ្ទាល់ខ្លួនរបស់អ្នក និងការដំណើរការភ្នាក់ងារចែករំលែក trace ID តែមួយ។
- សាកសួរទិន្នន័យ telemetry ដោយប្រើ **KQL**: ការដំណើរការថ្មីៗ, ភាគរយ latency, អត្រាកំហុស, ការប្រើប្រាស់ token និងថ្លៃចំណាយ។
- ភ្ជាប់ **ច្បាប់វាយតម្លៃបន្ត** (កំណែសាកល្បង) ដើម្បីឱ្យគំរូនៃចម្លើយផ្ទាល់ត្រូវបានដាក់ពិន្ទុដោយស្វ័យប្រវត្តិ រួចអានពិន្ទុទាំងនោះ។
- ដឹងថា `azd ai agent monitor` ធ្វើអ្វី (សម្រាប់តែភ្នាក់ងារដែលបានបង្ហោះប៉ុណ្ណោះ) និងដឹងថាការជូនដំណឹងស្ថិតនៅត្រង់ណា។

## តម្រូវការជាមុន

- បានបញ្ចប់មេរៀនទី 1-3; មានគម្រោង Microsoft Foundry ដែលមាន `gpt-5.1` ការដាក់ឱ្យប្រើប្រាស់; `az login` បានបញ្ចប់។
- Python 3.12+ និង `pip install -r requirements.txt` នៅថត root របស់ឃ្លាំងកូដ ព្រមទាំង
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- សិទ្ធិបង្កើតធនធាន Application Insights និង Log Analytics workspace, **Log Analytics Reader**
  លើធនធានទាំងនោះ ដើម្បីដំណើរការសំណួរ និង **Foundry User** សម្រាប់ managed identity របស់គម្រោង (ដែលច្បាប់វាយតម្លៃត្រូវការ).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ហើយបំពេញកន្លែងដាក់តម្លៃជំនួស។

## 1. ភ្ជាប់ Application Insights ទៅនឹងគម្រោង

បង្កើត Log Analytics workspace និងធនធាន Application Insights ដែលប្រើ workspace បន្ទាប់មកភ្ជាប់វា៖
នៅក្នុងផតថល Foundry ជ្រើស **ប្រតិបត្តិការ > អ្នកគ្រប់គ្រង** (ឬ **បង្កើត > ភ្នាក់ងារ > ដាន**) និង **ភ្ជាប់** ធនធាន
Application Insights។ បន្ទាប់មក traces ខាងម៉ាស៊ីនមេសម្រាប់ prompt និងភ្នាក់ងារដែលបានបង្ហោះនឹងហូរចូលដោយស្វ័យប្រវត្តិ;
អ្នកមិនចាំបាច់បន្ថែមកូដទេ។

ផតថលធ្វើកិច្ចការនេះដោយចុចតែម្តង។ ដើម្បីសរសេរស្គ្រីប សូមបង្កើតធនធានដោយប្រើ `az`, បន្ទាប់មកបន្ថែមការតភ្ជាប់គម្រោង
ប្រភេទ `AppInsights` (ការតភ្ជាប់នេះជាធនធានកូនរបស់គម្រោងនៅក្នុង ARM):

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
`APPINSIGHTS_RESOURCE_ID`. ការបង្កើតធនធាន App Insights ក៏បង្កើត *Failure Anomalies* smart-detector
ច្បាប់ជូនដំណឹងក្នុង resource group របស់អ្នកផងដែរ; សូមចងចាំវាក្នុង [សម្អាតធនធាន](#clean-up).

## 2. បង្កើតភ្នាក់ងារ និងបញ្ចេញ traces

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ការតាមដានខាងម៉ាស៊ីនភ្ញៀវ, **កំណែសាកល្បង**) កំណត់រចនាសម្ព័ន្ធ Azure Monitor exporter, សួរសំណួរបី
តាមរយៈ project Responses endpoint ហើយបង្ហាញ **Trace ID**. សំណើត្រូវតែឆ្លងកាត់
project endpoint ដែលមាន `agent_reference`, បើមិនដូច្នោះទេ ការវាយតម្លៃបន្តមិនអាចមើលឃើញពួកវាបានទេ។
Prompt និងចម្លើយ **មិនត្រូវបាន** កត់ត្រាទេ លុះត្រាតែអ្នកបញ្ជូន `--record-content`; ប្រើវាតែក្នុងពេលអភិវឌ្ឍន៍ប៉ុណ្ណោះ។
`--entra-auth` នាំចេញដោយប្រើអត្តសញ្ញាណ Entra របស់អ្នក ជំនួសឱ្យសោ connection string (មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់).

ទិន្នន័យ telemetry ចំណាយពេលប៉ុន្មាននាទីទើបបង្ហាញក្នុង Application Insights។ រង់ចាំម្តង រួចសាកសួរ។ ភ្លាមៗបន្ទាប់ពីអ្នក
ភ្ជាប់ Application Insights សេវាកម្មអាចចំណាយពេលជាច្រើននាទីដើម្បីចាប់ផ្តើមបញ្ជូន spans ខាងម៉ាស៊ីនមេទៅវា៖
ក្នុងការត្រួតពិនិត្យផ្ទាល់ ការដំណើរការបីលើកដំបូងដែលបានបញ្ជូនភ្លាមៗក្រោយការតភ្ជាប់ បានបង្កើតតែ spans ខាងម៉ាស៊ីនភ្ញៀវប៉ុណ្ណោះ ហើយ
ការដំណើរការដែលបានបញ្ជូននៅពេលក្រោយបានបង្កើតទាំងពីរ។ ប្រសិនបើបាត់ spans ខាងម៉ាស៊ីនមេ សូមសួរសំណួរបន្ថែមក្រោយរង់ចាំមួយភ្លែត។

## 3. សាកសួរទិន្នន័យ telemetry ដោយប្រើ KQL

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

តម្លៃខាងលើគ្រាន់តែជាតម្លៃជំនួសប៉ុណ្ណោះ; សូមប្រើតួលេខបច្ចុប្បន្នពីទំព័រតម្លៃ Foundry។
Agent spans ត្រូវបានរក្សាទុកក្នុងតារាង `dependencies` . វាលដែលសំណួរប្រើប្រាស់ និងត្រូវបានសង្កេតឃើញទាំងអស់ក្នុងការដំណើរការផ្ទាល់៖

| វាលក្នុង `customDimensions` | អត្ថន័យ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | ភ្នាក់ងារ និងកំណែណាដែលបានបង្កើត span |
| `gen_ai.request.model`, `gen_ai.response.model` | ម៉ូដែលដែលបានស្នើសុំ និងម៉ូដែលដែលបានឆ្លើយតប (ចម្លើយមានកន្ទុយជាកាលបរិច្ឆេទ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token ក្នុងមួយការហៅម៉ូដែល លើ `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ភ្ជាប់ trace ទៅនឹងការសន្ទនា ឬចម្លើយ |

មានរឿងពីរយ៉ាងដែលធ្វើឱ្យមនុស្សភ្ញាក់ផ្អើល៖

- **ការដំណើរការនីមួយៗបង្ហាញពីរដង.** សេវាកម្មបញ្ចេញ `invoke_agent <name>:<version>` ហើយនៅពេលមានការតាមដានខាងម៉ាស៊ីនភ្ញៀវ
  ដំណើរការរបស់អ្នកបញ្ចេញ `invoke_agent <name>`. Service span មាន `gen_ai.agent.version`; សំណួរអំពីការដំណើរការ បរិមាណ និង
  កំហុសរក្សាទុកតែ span មួយនេះ ដើម្បីរាប់ការដំណើរការនីមួយៗតែម្តង។
- **ឈ្មោះម៉ូដែលមានកន្ទុយជាកាលបរិច្ឆេទ** (ឧទាហរណ៍ `gpt-5.1-2025-11-13`), ដូច្នេះដាក់ជាក្រុមតាមម៉ូដែល មិនមែនតាមឈ្មោះ deployment ទេ។

បានសង្កេតឃើញក្នុងការដំណើរការផ្ទាល់ (សំណួរ 3): `chat` p50 ប្រហែល 1.7 វិនាទី, service `invoke_agent` p50 ប្រហែល 2.5 វិនាទី និង
មាន 266 input និង 505 output tokens។ សំណួរអំពីកំហុសមិនបានបង្ហាញជួរទិន្នន័យទេ ព្រោះគ្មានអ្វីបរាជ័យ។ សំណួរអំពីការបរាជ័យនៃការហៅឧបករណ៍
សំណួរអំពីការបរាជ័យ (`execute_tool`) ត្រូវបានសរសេរតាមរបៀបដូចគ្នា ប៉ុន្តែ **មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់**: ភ្នាក់ងារសាកល្បងមិនមានឧបករណ៍ទេ។

## 4. ដាក់ពិន្ទុចរាចរណ៍ផ្ទាល់ដោយប្រើការវាយតម្លៃបន្ត (កំណែសាកល្បង)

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

ច្បាប់នេះដំណើរការលើ `responseCompleted`, យកភាគរយនៃចម្លើយធ្វើជាគំរូ (`--sampling-rate`) ហើយកំណត់ថ្លៃចំណាយអតិបរមាដោយប្រើ
`--max-hourly-runs` (តម្លៃលំនាំដើមរបស់សេវាកម្មគឺ 100 ដំណើរការក្នុងមួយម៉ោង). ចម្លើយនីមួយៗដែលបានយកធ្វើជាគំរូក្លាយជា evaluation
ការដំណើរការដែលអ្នកវាយតម្លៃដាក់ពិន្ទុ (លំនាំដើម៖ ភាពពាក់ព័ន្ធ, ការបំពេញភារកិច្ច, អំពើហិង្សា). ប្រើអត្រាយកគំរូទាបក្នុង
ចរាចរណ៍។ `scheduled` variant (`--interval-hours`, `--max-traces`) ដាក់ពិន្ទុ traces ថ្មីៗតាមកាលវិភាគ; វា
**កំណែសាកល្បង** ហើយ **មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់**.

លទ្ធផលផ្ទាល់៖ ចម្លើយបីបានបង្កើតការដំណើរការបីដែលបានបញ្ចប់។ សំណើមិនពាក់ព័ន្ធដែលភ្នាក់ងារបាន
បដិសេធយ៉ាងត្រឹមត្រូវ ទទួលបានពិន្ទុ 1.0 លើភាពពាក់ព័ន្ធ ហើយមិនបានបំពេញកម្រិតនោះ។ នេះជាការរំឭកឱ្យអានកំហុសមុនពេលអ្នក
ចាត់វិធានការលើពួកវា៖ ការបដិសេធអាចជាឥរិយាបថត្រឹមត្រូវ។

**តើ API ណា?** វគ្គសិក្សានេះប្រើ `openai_client.evals.create` រួមជាមួយ `project_client.evaluation_rules.create_or_update`
ព្រោះនេះជាអ្វីដែលទំព័រ Learn ស្តីពីការវាយតម្លៃបន្តបានចងក្រងជាឯកសារនៅពេលនេះ។ OpenAI SDK បង្ហាញ
`DeprecationWarning` ថា Evals API លែងប្រើហើយ ហើយ Learn មិនបាននិយាយអំពីវាទេ។ សូមពិនិត្យទំព័រឡើងវិញ
មុនពេលបង្កើតអ្វីមួយដោយផ្អែកលើចំណុចនេះ; មេរៀននេះមិនស្មានថាមានអ្វីជំនួសទេ។

## 5. មើលកំណត់ហេតុផ្ទាល់ដោយប្រើ `azd ai agent monitor`

សម្រាប់ **ភ្នាក់ងារដែលបានបង្ហោះ** ភ្នាក់ងារ (មេរៀនទី 4, 5 និង 8) អ្នកអាចបញ្ជូនកំណត់ហេតុ container ជាបន្តបន្ទាប់៖

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

វាមិនដំណើរការសម្រាប់ភ្នាក់ងារ prompt ក្នុងមេរៀននេះទេ។ ទង់ជម្រើសត្រូវបានពិនិត្យជាមួយ `azd ai agent monitor
--help` (azd agents 1.3.1) ប៉ុន្តែពាក្យបញ្ជានេះ **មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់**.

## 6. ការជូនដំណឹង និងផ្ទាំងគ្រប់គ្រង (ជំហានបន្ទាប់)

មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់ទេ លើកលែងតែការបង្កើត Application Insights ក៏បង្កើតច្បាប់ជូនដំណឹង *Failure Anomalies* មួយផងដែរ។
ផ្ទាំង **បង្កើត > ភ្នាក់ងារ > តាមដាន** របស់ Foundry បង្ហាញការវាយតម្លៃដែលកើតឡើងម្តងហើយម្តងទៀត ការធ្វើ red teaming តាមកាលវិភាគ (កំណែសាកល្បង)
និង Evaluation Alerts (កំណែសាកល្បង). ច្បាប់ជូនដំណឹង Azure Monitor លើ KQL ផ្ទាល់ខ្លួនរបស់អ្នក (ឧទាហរណ៍ អត្រាកំហុសលើស
កម្រិតកំណត់) គឺជាជំហានបន្ទាប់; បង្កើតវាពីសំណួរនៅក្នុង `kql_queries.py`.

## អ្វីដែលបានផ្ទៀងផ្ទាត់

បានផ្ទៀងផ្ទាត់នៅថ្ងៃទី 10 ខែធ្នូ ឆ្នាំ 2026 ជាមួយ azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 និង openai 3.63.0 ទល់នឹងគម្រោងផ្ទាល់៖
ការបង្កើតធនធាន ការតភ្ជាប់គម្រោង, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` និង `errors` ដោយប្រើតម្រងចុងក្រោយលើ `gen_ai.agent.version`, បានពិនិត្យ
ទល់នឹងចំនួនរាប់ឆៅនៃ span ទាំងពីរប្រភេទ; `trace`, `latency` និង `tokens` នៅការដំណើរការមុន),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) និងការសម្អាត។
សំណួរ `errors` មិនបានបង្ហាញជួរទិន្នន័យទេ ព្រោះគ្មានអ្វីបរាជ័យ ដូច្នេះផ្លូវកំហុសរបស់វាមិនត្រូវបានសាកល្បងក្នុងបរិស្ថានផ្ទាល់ទេ។
**មិនបានផ្ទៀងផ្ទាត់ក្នុងបរិស្ថានផ្ទាល់:** ច្បាប់ដែលដំណើរការតាមកាលវិភាគ, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
សំណួរអំពីការបរាជ័យនៃការហៅឧបករណ៍, ច្បាប់ជូនដំណឹង និងទិដ្ឋភាពផតថល។ ការធ្វើតេស្តក្រៅបណ្ដាញក្នុង
`tests/test_production_monitoring.py` មិនត្រូវការបណ្ដាញទេ។

## សម្អាតធនធាន

លុបតាមលំដាប់នេះ។ ចាប់ផ្តើមពីច្បាប់ដែលកំណត់ពេល ដើម្បីឱ្យវាឈប់បង្កើតវិក្កយបត្រ៖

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
| សំណួរមិនបង្ហាញជួរទិន្នន័យ | រង់ចាំពីរបីនាទីក្រោយដំណើរការ; ពិនិត្យចន្លោះពេល និង `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ម៉ាស៊ីនយឺត; កំណត់ `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| ការដំណើរការវាយតម្លៃបញ្ចប់ដោយបរាជ័យ | ហៅភ្នាក់ងារតាមរយៈ project Responses endpoint ដែលមាន `agent_reference`. |
| ច្បាប់វាយតម្លៃត្រូវបានបដិសេធ | ផ្តល់សិទ្ធិឱ្យ managed identity របស់គម្រោងជា **Foundry User** លើធនធាន Foundry។ |
| សំណួរត្រូវបានហាមឃាត់ | បន្ថែម **Log Analytics Reader** (និង Privileged Monitoring Data Reader សម្រាប់តារាងដែលមានការការពារ). |
| HTTP 429 ពី query API | កម្មវិធីជំនួយពន្យារពេល ហើយព្យាយាមម្តងទៀត; កាត់បន្ថយចន្លោះពេល។ |
| ចំនួនរាប់មើលទៅដូចជាកើនទ្វេដង | អ្នកកំពុងរាប់ទាំង client និង service spans; ត្រងតាម `gen_ai.agent.version`. |

## ប្រភព

- [ដំឡើងការតាមដានសម្រាប់ភ្នាក់ងារ Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ការតាមដានខាងម៉ាស៊ីនភ្ញៀវ (កំណែសាកល្បង)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [ការវាយតម្លៃបន្ត និងតាមកាលវិភាគ (កំណែសាកល្បង)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ផ្ទាំងគ្រប់គ្រងសម្រាប់តាមដានភ្នាក់ងារ](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## ជំហានបន្ទាប់

- ប្រើសញ្ញាទាំងនេះដើម្បីកែលម្អភ្នាក់ងារក្នុង [មេរៀនទី 9](../../../lesson-9-agent-optimizer).
- កំណត់លក្ខខណ្ឌចេញផ្សាយដោយផ្អែកលើការវាយតម្លៃ ហើយដាក់ឱ្យប្រើប្រាស់ដោយសុវត្ថិភាពក្នុង [មេរៀនទី 13](../../../lesson-13-agent-cicd).
- កំណត់ពេលដំណើរការដែលកើតឡើងម្ដងហើយម្ដងទៀត ឬដំណើរការដោយព្រឹត្តិការណ៍ដោយប្រើ [មេរៀនទី 10៖ ទម្លាប់](../lesson-10-routines/README.md) (កំណែសាកល្បង).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ការបដិសេធ**:
ឯកសារនេះត្រូវបានបម្លែងភាសា ដោយប្រើសេវាបម្លែងភាសា AI [Co-op Translator](https://github.com/Azure/co-op-translator)។ ទោះយើងខ្ញុំមានក្តីប្រាថ្នាឱ្យបានច្បាស់លាស់ តែសូមយល់ដឹងថាការបម្លែងដោយស្វ័យប្រវត្តិក៏អាចមានកំហុសឬភាពមិនត្រឹមត្រូវ។ ឯកសារដើមជាភាសាទីតាំងគួរត្រូវបានគេប្រើជាប្រភពច្បាស់លាស់។ សម្រាប់ព័ត៌មានសំខាន់ៗ សូមណែនាំឱ្យប្រើប្រាស់ការប្រែដោយមនុស្សជំនាញ។ យើងខ្ញុំមិនទទួលខុសត្រូវចំពោះការយល់ច្រឡំ ឬការបកស្រាយខុសបន្ទាប់ពីការប្រើប្រាស់ការបម្លែងនេះនោះទេ។
<!-- CO-OP TRANSLATOR DISCLAIMER END -->