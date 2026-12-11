# পাঠ ১২: প্রোডাকশনে এজেন্ট পর্যবেক্ষণ (ট্রেসিং, KQL, অবিরত মূল্যায়ন)

> **অবস্থা:** ১০ ডিসেম্বর ২০২৬-এ যাচাই করা হয়েছে। সার্ভার-সাইড ট্রেসিং সাধারণভাবে উপলভ্য; ক্লায়েন্ট-সাইড
> ট্রেসিং, অবিরত মূল্যায়ন এবং Evaluation Alerts **(প্রিভিউ)**. যেসব ধাপ চালানো হয়েছে
> একটি লাইভ Microsoft Foundry প্রজেক্টের বিরুদ্ধে সেগুলো **যা যাচাই করা হয়েছে**.

[পাঠ ৩](../lesson-3-agent-evals/README.md) আপনাকে এজেন্ট চালুর আগে মূল্যায়ন করতে শিখিয়েছিল এবং
পর্যবেক্ষণযোগ্যতার পরিচয় দিয়েছিল। এই পাঠে আলোচনা করা হয়েছে **চালুর পর**: প্রকৃত ব্যবহারকারীরা কী
অভিজ্ঞতা পান, কত দ্রুত এবং কত খরচে পান, আর গুণমানের অবনতি হচ্ছে কি না—লগ হাতে ধরে না পড়েই তা জানবেন।

## আপনি যা শিখবেন

- ওয়ার্কস্পেস-ভিত্তিক **Application Insights** রিসোর্সকে Foundry প্রজেক্টের সঙ্গে যুক্ত করুন, যাতে প্রতিটি এজেন্ট রান ট্রেস তৈরি করে।
- যোগ করুন **ক্লায়েন্ট-সাইড ট্রেসিং** (প্রিভিউ) যাতে আপনার নিজস্ব কোড এবং এজেন্ট রান একই ট্রেস ID শেয়ার করে।
- টেলিমেট্রি অনুসন্ধান করুন **KQL**: সাম্প্রতিক রান, ল্যাটেন্সি পার্সেন্টাইল, ত্রুটির হার, টোকেন ব্যবহার এবং খরচ।
- সংযুক্ত করুন একটি **অবিরত মূল্যায়নের নিয়ম** (প্রিভিউ) যাতে লাইভ প্রতিক্রিয়ার একটি নমুনা স্বয়ংক্রিয়ভাবে স্কোর করা হয়, তারপর স্কোরগুলো দেখুন।
- জানুন `azd ai agent monitor` কী করে (শুধু হোস্টেড এজেন্টের ক্ষেত্রে) এবং অ্যালার্ট কোথায় কাজে লাগে।

## পূর্বশর্ত

- পাঠ ১–৩ সম্পন্ন; একটি Microsoft Foundry প্রজেক্ট, যেখানে একটি `gpt-5.1` ডেপ্লয়মেন্ট আছে; `az login` সম্পন্ন।
- Python 3.12+ এবং `pip install -r requirements.txt` রিপোজিটরির রুটে, সঙ্গে
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights রিসোর্স এবং Log Analytics ওয়ার্কস্পেস তৈরি করার অধিকার, **Log Analytics Reader**
  কোয়েরি চালানোর জন্য সেগুলোতে, এবং **Foundry User** প্রজেক্টের managed identity-র জন্য (যা মূল্যায়নের নিয়মগুলোর দরকার).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` এবং প্লেসহোল্ডারগুলো পূরণ করুন।

## ১. Application Insights-কে প্রজেক্টের সঙ্গে যুক্ত করুন

একটি Log Analytics ওয়ার্কস্পেস এবং ওয়ার্কস্পেস-ভিত্তিক Application Insights রিসোর্স তৈরি করুন, তারপর সংযুক্ত করুন:
Foundry পোর্টালে বেছে নিন **পরিচালনা > প্রশাসন** (অথবা **তৈরি করুন > এজেন্ট > ট্রেস**) এবং **সংযুক্ত করুন** একটি
Application Insights রিসোর্স। এরপর প্রম্পট ও হোস্টেড এজেন্টের সার্ভার-সাইড ট্রেস স্বয়ংক্রিয়ভাবে প্রবাহিত হয়;
আপনাকে কোনো কোড যোগ করতে হবে না।

পোর্টালে এটি এক ক্লিকেই করা যায়। স্ক্রিপ্টের মাধ্যমে করতে, রিসোর্সগুলো তৈরি করুন `az`এরপর একটি প্রজেক্ট
ক্যাটাগরির সংযোগ যোগ করুন `AppInsights` (ARM-এ সংযোগটি প্রজেক্টের অধীনস্থ):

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

সংযোগের স্ট্রিংটি রাখুন `.env` হিসেবে `APPLICATIONINSIGHTS_CONNECTION_STRING` এবং কম্পোনেন্টের ARM ID-টি রাখুন
`APPINSIGHTS_RESOURCE_ID`। App Insights রিসোর্স তৈরি করলে আপনার রিসোর্স গ্রুপে একটি *ব্যর্থতার অস্বাভাবিকতা* স্মার্ট-ডিটেক্টর
অ্যালার্ট নিয়মও তৈরি হয়; এটি [পরিষ্কার করার সময়](#clean-up).

## ২. এজেন্ট তৈরি করুন এবং ট্রেস পাঠান

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ক্লায়েন্ট-সাইড ট্রেসিং, **প্রিভিউ**) Azure Monitor exporter কনফিগার করে, প্রজেক্ট Responses endpoint-এর মাধ্যমে তিনটি
প্রশ্ন করে এবং একটি **ট্রেস ID**. প্রিন্ট করে। অনুরোধগুলো অবশ্যই
প্রজেক্ট endpoint দিয়ে পাঠাতে হবে, সঙ্গে একটি `agent_reference`না হলে অবিরত মূল্যায়ন সেগুলো দেখতে পাবে না।
প্রম্পট ও উত্তর **রেকর্ড করা হয়** যদি না আপনি `--record-content`পাঠান; এটি শুধু ডেভেলপমেন্টে ব্যবহার করুন।
`--entra-auth` সংযোগ-স্ট্রিংয়ের কী-এর বদলে আপনার Entra পরিচয় দিয়ে এক্সপোর্ট করে (লাইভে যাচাই করা হয়নি).

Application Insights-এ টেলিমেট্রি দেখা দিতে কয়েক মিনিট লাগে। একবার অপেক্ষা করুন, তারপর কোয়েরি করুন। আপনি
Application Insights সংযুক্ত করার পর, সার্ভিসটি সেখানে সার্ভার-সাইড স্প্যান পাঠানো শুরু করতে কয়েক মিনিট নিতে পারে:
লাইভ যাচাইয়ে, সংযোগ করার পরপরই পাঠানো প্রথম তিনটি রানে শুধু ক্লায়েন্ট-সাইড স্প্যান তৈরি হয়েছিল, আর
পরে পাঠানো রানগুলোতে দুটোই তৈরি হয়েছিল। সার্ভার-সাইড স্প্যান না থাকলে, কিছুক্ষণ অপেক্ষা করে আরও প্রশ্ন পাঠান।

## ৩. KQL দিয়ে টেলিমেট্রি অনুসন্ধান করুন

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

উপরের দামগুলো শুধু নমুনা; Foundry-এর মূল্য নির্ধারণ পৃষ্ঠা থেকে বর্তমান দাম ব্যবহার করুন।
এজেন্ট স্প্যানগুলো জমা হয় `dependencies` টেবিলে। কোয়েরিগুলোতে ব্যবহৃত ফিল্ডগুলো লাইভ রানে সবই দেখা গেছে:

| এর ফিল্ড `customDimensions` | অর্থ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | কোন এজেন্ট এবং সংস্করণ স্প্যানটি তৈরি করেছে |
| `gen_ai.request.model`, `gen_ai.response.model` | কোন মডেল ব্যবহারের অনুরোধ করা হয়েছে এবং কোন মডেল উত্তর দিয়েছে (প্রতিক্রিয়ায় একটি তারিখের প্রত্যয় থাকে) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | প্রতি মডেল কলে টোকেনের সংখ্যা, `chat` স্প্যানে |
| `gen_ai.conversation.id`, `gen_ai.response.id` | একটি ট্রেসকে কথোপকথন বা প্রতিক্রিয়ার সঙ্গে যুক্ত করুন |

দুটি বিষয় মানুষকে অবাক করে:

- **প্রতিটি রান দুবার দেখা যায়।.** সার্ভিসটি পাঠায় `invoke_agent <name>:<version>` এবং, ক্লায়েন্ট-সাইড ট্রেসিং থাকলে,
  আপনার প্রক্রিয়া পাঠায় `invoke_agent <name>`। সার্ভিস স্প্যানে থাকে `gen_ai.agent.version`; রান, পরিমাণ এবং
  ত্রুটির কোয়েরিতে শুধু সেটিই রাখা হয়, যাতে প্রতিটি রান একবারই গণনা হয়।
- **মডেলের নামে তারিখের প্রত্যয় থাকে** (উদাহরণস্বরূপ `gpt-5.1-2025-11-13`), তাই ডেপ্লয়মেন্টের নামের বদলে মডেল অনুযায়ী গ্রুপ করুন।

লাইভ রানে দেখা গেছে (৩টি প্রশ্ন): `chat` p50 প্রায় ১.৭ সেকেন্ড, সার্ভিস `invoke_agent` p50 প্রায় ২.৫ সেকেন্ড, এবং
ইনপুটে ২৬৬টি ও আউটপুটে ৫০৫টি টোকেন। কিছুই ব্যর্থ না হওয়ায় ত্রুটির কোয়েরি কোনো সারি ফেরত দেয়নি। টুল-কলের
ব্যর্থতার কোয়েরি (`execute_tool`) একইভাবে লেখা হয়, তবে সেগুলো **লাইভে যাচাই করা হয়নি**: ডেমো এজেন্টে কোনো টুল নেই।

## ৪. অবিরত মূল্যায়ন দিয়ে লাইভ ট্র্যাফিকের স্কোর করুন (প্রিভিউ)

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

নিয়মটি সক্রিয় হয় `responseCompleted`, প্রতিক্রিয়ার একটি শতাংশ নমুনা হিসেবে নেয় (`--sampling-rate`) এবং খরচের সীমা নির্ধারণ করে
`--max-hourly-runs` (সার্ভিসের ডিফল্ট হলো ঘণ্টায় ১০০টি রান)। নমুনা হিসেবে নেওয়া প্রতিটি প্রতিক্রিয়া একটি মূল্যায়ন
রানে পরিণত হয়, যা মূল্যায়নকারীরা স্কোর করে (ডিফল্ট: প্রাসঙ্গিকতা, কাজ মেনে চলা, সহিংসতা)। বাস্তব
ট্র্যাফিকে কম নমুনা গ্রহণের হার ব্যবহার করুন। একটি `scheduled` ভ্যারিয়েন্ট (`--interval-hours`, `--max-traces`) নির্দিষ্ট বিরতিতে সাম্প্রতিক ট্রেসগুলোর স্কোর করে; এটি
**প্রিভিউ** এবং **লাইভে যাচাই করা হয়নি**.

লাইভ ফলাফল: তিনটি প্রতিক্রিয়া থেকে তিনটি সম্পন্ন রান হয়েছে। এজেন্ট যে বিষয়বহির্ভূত অনুরোধটি যথাযথভাবে
প্রত্যাখ্যান করেছিল, সেটি প্রাসঙ্গিকতায় ১.০ স্কোর পেয়েছে এবং ওই সীমা পূরণে ব্যর্থ হয়েছে। এটি মনে করিয়ে দেয়, কোনো পদক্ষেপ নেওয়ার
আগে ব্যর্থতার কারণ পড়ে দেখুন: প্রত্যাখ্যান করাই সঠিক আচরণ হতে পারে।

**কোন API??** কোর্সে ব্যবহার করা হয়েছে `openai_client.evals.create` এবং `project_client.evaluation_rules.create_or_update`
কারণ বর্তমানে Learn-এর অবিরত-মূল্যায়ন পৃষ্ঠায় এটাই নথিভুক্ত। OpenAI SDK একটি
`DeprecationWarning` প্রিন্ট করে যে Evals API অবচিত, আর Learn-এ এর উল্লেখ নেই। পৃষ্ঠাটি আবার দেখে নিন
এটি ব্যবহার করে কিছু তৈরি করার আগে; এই পাঠে বিকল্প সম্পর্কে অনুমান করা হয়নি।

## ৫. দিয়ে লাইভ লগ দেখুন `azd ai agent monitor`

একটি **হোস্টেড** এজেন্টের জন্য (পাঠ ৪, ৫ ও ৮-এ) আপনি কনটেইনারের লগ স্ট্রিম করতে পারেন:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

এই পাঠের প্রম্পট এজেন্টে এটি কাজ করে না। ফ্ল্যাগগুলো যাচাই করা হয়েছিল `azd ai agent monitor
--help` (azd agents 1.3.1) কিন্তু কমান্ডটি **লাইভে যাচাই করা হয়নি**.

## ৬. অ্যালার্ট এবং ড্যাশবোর্ড (এরপর কী)

লাইভে যাচাই করা হয়নি; তবে Application Insights তৈরি করলে একটি *ব্যর্থতার অস্বাভাবিকতা* অ্যালার্ট নিয়মও তৈরি হয়।
Foundry-এর **তৈরি করুন > এজেন্ট > পর্যবেক্ষণ** ট্যাবে নিয়মিত মূল্যায়ন, নির্ধারিত রেড-টিমিং (প্রিভিউ)
এবং Evaluation Alerts (প্রিভিউ)দেখানো হয়। আপনার নিজস্ব KQL-এর ওপর Azure Monitor অ্যালার্ট নিয়ম, (যেমন ত্রুটির হার
একটি সীমার ওপরে) হলে, পরবর্তী ধাপ; সেগুলো তৈরি করুন `kql_queries.py`.

## যা যাচাই করা হয়েছে

১০ ডিসেম্বর ২০২৬-এ azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 এবং openai 3.63.0 ব্যবহার করে একটি লাইভ প্রজেক্টের বিরুদ্ধে যাচাই করা হয়েছে:
রিসোর্স তৈরি, প্রজেক্ট সংযোগ, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` এবং `errors` এর ওপর চূড়ান্ত ফিল্টারসহ `gen_ai.agent.version`, যাচাই করা হয়েছে
দুই ধরনের স্প্যানের কাঁচা গণনার সঙ্গে; `trace`, `latency` এবং `tokens` আগের একটি রানে),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) এবং পরিষ্কার করা।
কোয়েরিটি `errors` কোনো সারি ফেরত দেয়নি, কারণ কিছুই ব্যর্থ হয়নি; ফলে এর ব্যর্থতার পথ লাইভে পরীক্ষা করা হয়নি।
**লাইভে যাচাই করা হয়নি:** নির্ধারিত নিয়মটি, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
টুল-কল ব্যর্থতার কোয়েরি, অ্যালার্ট নিয়ম এবং পোর্টালের ভিউগুলো।
`tests/test_production_monitoring.py` -এর অফলাইন পরীক্ষাগুলোর জন্য নেটওয়ার্ক লাগে না।

## পরিষ্কার করুন

এই ক্রমে মুছুন। বিলিং বন্ধ করতে আগে নির্ধারিত নিয়মগুলো মুছুন:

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

## সমস্যা সমাধান

| উপসর্গ | সমাধান |
|---|---|
| কোয়েরিতে কোনো সারি ফেরত আসে না | রান করার পর কয়েক মিনিট অপেক্ষা করুন; সময়সীমা যাচাই করুন এবং `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | মেশিন ধীর হলে সেট করুন `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| মূল্যায়ন রান ব্যর্থ হিসেবে শেষ হয় | একটি `agent_reference`. |
| দিয়ে প্রজেক্ট Responses endpoint-এর মাধ্যমে এজেন্টকে কল করুন | মূল্যায়নের নিয়ম প্রত্যাখ্যাত হয় **প্রজেক্টের managed identity-কে দিন** Foundry রিসোর্সে। |
| কোয়েরি নিষিদ্ধ | যোগ করুন **Log Analytics Reader** (এবং সুরক্ষিত টেবিলের জন্য Privileged Monitoring Data Reader). |
| কোয়েরি API থেকে HTTP 429 | হেল্পারটি অপেক্ষা করে আবার চেষ্টা করে; সময়সীমা কমান। |
| গণনা দ্বিগুণ মনে হয় | আপনি ক্লায়েন্ট ও সার্ভিস—দুই ধরনের স্প্যানই গণনা করছেন; ফিল্টার করুন `gen_ai.agent.version`. |

## উৎস

- [Foundry এজেন্টের জন্য ট্রেসিং সেট আপ করুন](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ক্লায়েন্ট-সাইড ট্রেসিং (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [অবিরত ও নির্ধারিত মূল্যায়ন (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [এজেন্ট পর্যবেক্ষণ ড্যাশবোর্ড](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## পরবর্তী ধাপ

- এজেন্টের উন্নতির জন্য এই সংকেতগুলো ব্যবহার করুন [পাঠ ৯-এ](../../../lesson-9-agent-optimizer).
- মূল্যায়নের ভিত্তিতে রিলিজ নিয়ন্ত্রণ করুন এবং নিরাপদে প্রকাশ করুন [পাঠ ১৩-এ](../../../lesson-13-agent-cicd).
- পুনরাবৃত্ত বা ইভেন্ট-চালিত রান নির্ধারণ করুন [পাঠ ১০: রুটিন](../lesson-10-routines/README.md) (প্রিভিউ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->