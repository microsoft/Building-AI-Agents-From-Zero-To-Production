# পাঠ ১২: প্রোডাকশনে এজেন্ট পর্যবেক্ষণ (ট্রেসিং, KQL, ধারাবাহিক মূল্যায়ন)

> **অবস্থা:** ১০ ডিসেম্বর ২০২৬-এ যাচাই করা হয়েছে। সার্ভার-সাইড ট্রেসিং সাধারণভাবে উপলভ্য; ক্লায়েন্ট-সাইড
> ট্রেসিং, ধারাবাহিক মূল্যায়ন এবং Evaluation Alerts **(প্রিভিউ)**. যে ধাপগুলো চালানো হয়েছে
> একটি লাইভ Microsoft Foundry প্রজেক্টের বিরুদ্ধে সেগুলো **যা যাচাই করা হয়েছে**.

[পাঠ ৩](../lesson-3-agent-evals/README.md) লঞ্চের আগে এজেন্টের মূল্যায়ন করতে শিখিয়েছে এবং
পর্যবেক্ষণযোগ্যতার পরিচয় দিয়েছে। এই পাঠে দেখানো হবে **লঞ্চের পর**: প্রকৃত ব্যবহারকারীরা কী
অভিজ্ঞতা পান, এটি কত দ্রুত এবং কত ব্যয়বহুল, আর গুণমানের অবনতি হচ্ছে কি না—লগ হাতে ধরে না পড়েই।

## আপনি যা শিখবেন

- একটি workspace-based **Application Insights** রিসোর্সকে Foundry প্রজেক্টের সঙ্গে যুক্ত করুন, যাতে প্রতিটি এজেন্ট রান ট্রেস তৈরি করে।
- যোগ করুন **ক্লায়েন্ট-সাইড ট্রেসিং** (প্রিভিউ) যাতে আপনার নিজস্ব কোড এবং এজেন্ট রান একই ট্রেস ID ভাগ করে।
- টেলিমেট্রি অনুসন্ধান করুন **KQL**: সাম্প্রতিক রান, লেটেন্সির পার্সেন্টাইল, ত্রুটির হার, টোকেন ব্যবহার এবং খরচ।
- সংযুক্ত করুন একটি **ধারাবাহিক মূল্যায়নের নিয়ম** (প্রিভিউ) যাতে লাইভ প্রতিক্রিয়ার একটি নমুনা স্বয়ংক্রিয়ভাবে স্কোর করা হয়, তারপর স্কোরগুলো দেখুন।
- জানুন `azd ai agent monitor` কী করে (শুধু hosted agents-এর জন্য) এবং অ্যালার্টের ভূমিকা কোথায়।

## পূর্বশর্ত

- পাঠ ১–৩ সম্পন্ন; একটি Microsoft Foundry প্রজেক্টে `gpt-5.1` ডিপ্লয়মেন্ট; `az login` সম্পন্ন।
- Python 3.12+ এবং `pip install -r requirements.txt` রিপোজিটরির রুটে, সঙ্গে
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights রিসোর্স এবং Log Analytics workspace তৈরি করার অধিকার, **Log Analytics Reader**
  কোয়েরি চালানোর জন্য সেগুলোতে, এবং **Foundry User** প্রজেক্টের managed identity-র জন্য (যা মূল্যায়নের নিয়মের দরকার).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` এবং প্লেসহোল্ডারগুলো পূরণ করুন।

## ১. প্রজেক্টের সঙ্গে Application Insights যুক্ত করুন

একটি Log Analytics workspace এবং workspace-based Application Insights রিসোর্স তৈরি করে, তারপর সেটি যুক্ত করুন:
Foundry পোর্টালে বেছে নিন **Operate > Admin** (অথবা **Build > Agents > Traces**) এবং **Connect** একটি
Application Insights রিসোর্স। এরপর prompt এবং hosted agent-এর সার্ভার-সাইড ট্রেস স্বয়ংক্রিয়ভাবে প্রবাহিত হবে;
আপনাকে কোনো কোড যোগ করতে হবে না।

পোর্টাল এক ক্লিকেই এটি করে। স্ক্রিপ্ট দিয়ে করতে, রিসোর্সগুলো তৈরি করুন `az`; তারপর একটি প্রজেক্ট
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

সংযোগের স্ট্রিংটি রাখুন `.env` হিসেবে `APPLICATIONINSIGHTS_CONNECTION_STRING` এবং কম্পোনেন্টের ARM ID-টি
`APPINSIGHTS_RESOURCE_ID`হিসেবে। App Insights রিসোর্স তৈরি করলে আপনার resource group-এ একটি *Failure Anomalies* স্মার্ট-ডিটেক্টর
অ্যালার্ট রুলও তৈরি হয়; এটি মনে রাখুন [পরিষ্কার করুন](#clean-up).

## ২. এজেন্ট তৈরি করুন এবং ট্রেস নির্গত করুন

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ক্লায়েন্ট-সাইড ট্রেসিং, **প্রিভিউ**) Azure Monitor exporter কনফিগার করে, তিনটি
প্রশ্ন প্রজেক্টের Responses endpoint-এর মাধ্যমে করে এবং **Trace ID**. অনুরোধ অবশ্যই যেতে হবে
প্রজেক্ট endpoint দিয়ে, সঙ্গে একটি `agent_reference`; তা না হলে ধারাবাহিক মূল্যায়ন এগুলো দেখতে পাবে না।
প্রম্পট ও উত্তর **রেকর্ড করা হয়** যদি না আপনি পাস করেন `--record-content`; এটি শুধু ডেভেলপমেন্টে ব্যবহার করুন।
`--entra-auth` সংযোগ-স্ট্রিংয়ের কী-এর বদলে আপনার Entra পরিচয় দিয়ে এক্সপোর্ট করে (লাইভে যাচাই করা হয়নি).

Application Insights-এ টেলিমেট্রি আসতে কয়েক মিনিট লাগে। একবার অপেক্ষা করে তারপর কোয়েরি করুন। আপনি
Application Insights যুক্ত করার ঠিক পরেই, সার্ভিসের সার্ভার-সাইড span-গুলো সেখানে পাঠানো শুরু করতে কয়েক মিনিট লাগতে পারে:
লাইভ যাচাইয়ে, সংযোগ করার পরপর পাঠানো প্রথম তিনটি রানে শুধু ক্লায়েন্ট-সাইড span এসেছিল, আর
পরে পাঠানো রানগুলোতে উভয় ধরনের span-ই এসেছিল। সার্ভার-সাইড span না থাকলে, অল্পক্ষণ অপেক্ষা করে আরও প্রশ্ন পাঠান।

## ৩. KQL দিয়ে টেলিমেটরি অনুসন্ধান করুন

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

উপরের দামগুলো প্লেসহোল্ডার; Foundry-এর মূল্য নির্ধারণ পৃষ্ঠা থেকে বর্তমান অঙ্ক ব্যবহার করুন।
এজেন্টের span-গুলো জমা হয় `dependencies` টেবিলে। কোয়েরিগুলোতে ব্যবহৃত ক্ষেত্রগুলো—সবই লাইভ রানে পর্যবেক্ষণ করা হয়েছে:

| ক্ষেত্র `customDimensions` | অর্থ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | কোন এজেন্ট এবং সংস্করণ span তৈরি করেছে |
| `gen_ai.request.model`, `gen_ai.response.model` | কোন মডেল চাওয়া হয়েছিল এবং কোন মডেল উত্তর দিয়েছে (প্রতিক্রিয়ায় তারিখের প্রত্যয় থাকে) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | প্রতি মডেল কলে টোকেনের সংখ্যা, `chat` span-এ |
| `gen_ai.conversation.id`, `gen_ai.response.id` | একটি ট্রেসকে কথোপকথন বা প্রতিক্রিয়ার সঙ্গে যুক্ত করুন |

দুটি বিষয় মানুষকে অবাক করে:

- **প্রতিটি রান দুবার দেখা যায়.** সার্ভিসটি নির্গত করে `invoke_agent <name>:<version>` এবং, ক্লায়েন্ট-সাইড ট্রেসিং থাকলে,
  আপনার প্রসেস নির্গত করে `invoke_agent <name>`. সার্ভিস span-এ আছে `gen_ai.agent.version`; রান, পরিমাণ এবং
  ত্রুটির কোয়েরিতে শুধু এটিই রাখা হয়, যাতে প্রতিটি রান একবার করে গণনা হয়।
- **মডেলের নামে তারিখের প্রত্যয় থাকে** (উদাহরণস্বরূপ `gpt-5.1-2025-11-13`), তাই deployment name অনুসারে নয়, মডেল অনুসারে গ্রুপ করুন।

লাইভ রানে পর্যবেক্ষিত ফলাফল (৩টি প্রশ্ন): `chat` p50 প্রায় ১.৭ সেকেন্ড, সার্ভিস `invoke_agent` p50 প্রায় ২.৫ সেকেন্ড, এবং
২৬৬টি ইনপুট ও ৫০৫টি আউটপুট টোকেন। কিছুই ব্যর্থ হয়নি বলে ত্রুটির কোয়েরিতে কোনো সারি ফেরেনি। টুল-কল
ব্যর্থতার কোয়েরিগুলো (`execute_tool`) একইভাবে লেখা হয়, কিন্তু সেগুলো **লাইভে যাচাই করা হয়নি**: ডেমো এজেন্টে কোনো টুল নেই।

## ৪. ধারাবাহিক মূল্যায়নের মাধ্যমে লাইভ ট্রাফিকের স্কোর করুন (প্রিভিউ)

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

নিয়মটি কার্যকর হয় `responseCompleted`এবং প্রতিক্রিয়ার একটি শতাংশ নমুনা হিসেবে নেয় (`--sampling-rate`) আর খরচ সীমিত রাখে
`--max-hourly-runs` (সার্ভিসের ডিফল্ট হলো ঘণ্টায় ১০০টি রান). নমুনায় নেওয়া প্রতিটি প্রতিক্রিয়া একটি মূল্যায়ন
রানে পরিণত হয়, যার স্কোর নির্ধারণ করেন মূল্যায়নকারীরা (ডিফল্ট: প্রাসঙ্গিকতা, কাজ মেনে চলা, সহিংসতা). বাস্তব
ট্রাফিকে কম নমুনা হার ব্যবহার করুন। একটি `scheduled` variant (`--interval-hours`, `--max-traces`) নির্দিষ্ট বিরতিতে সাম্প্রতিক ট্রেসগুলোর স্কোর করে; এটি
**প্রিভিউ** এবং এটি **লাইভে যাচাই করা হয়নি**.

লাইভ ফলাফল: তিনটি প্রতিক্রিয়ায় তিনটি সম্পন্ন রান তৈরি হয়েছে। এজেন্ট যথাযথভাবে প্রত্যাখ্যান করা অপ্রাসঙ্গিক অনুরোধটির
প্রাসঙ্গিকতার স্কোর ছিল ১.০, এবং সেটি ওই সীমা পূরণ করেনি। ব্যর্থতার ওপর পদক্ষেপ নেওয়ার আগে সেগুলো পড়ে দেখার কথা এটি মনে করিয়ে দেয়:
কোনো অনুরোধ প্রত্যাখ্যান করাই সঠিক আচরণ হতে পারে।

**কোন API?** কোর্সে ব্যবহার করা হয়েছে `openai_client.evals.create` সঙ্গে `project_client.evaluation_rules.create_or_update`
কারণ বর্তমানে Learn-এর ধারাবাহিক-মূল্যায়ন পৃষ্ঠায় এটিই নথিভুক্ত। OpenAI SDK একটি বার্তা দেখায়
`DeprecationWarning` যে Evals API অবচয়িত, আর Learn-এ এর উল্লেখ নেই। পৃষ্ঠাটি আবার দেখে নিন
এটির ওপর ভিত্তি করে কিছু তৈরি করার আগে; এই পাঠ বিকল্প কিছু অনুমান করে না।

## ৫. লাইভ লগ দেখুন `azd ai agent monitor`

একটি **hosted** এজেন্টের জন্য (পাঠ ৪, ৫ এবং ৮-এ) আপনি কনটেইনার লগ স্ট্রিম করতে পারেন:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

এই পাঠের prompt agent-এর ক্ষেত্রে এটি কাজ করে না। ফ্ল্যাগগুলো যাচাই করা হয়েছে `azd ai agent monitor
--help` (azd agents 1.3.1-এর সঙ্গে) কিন্তু কমান্ডটি **লাইভে যাচাই করা হয়নি**.

## ৬. অ্যালার্ট এবং ড্যাশবোর্ড (এরপর কী)

লাইভে যাচাই করা হয়নি; তবে Application Insights তৈরি করলে একটি *Failure Anomalies* অ্যালার্ট রুলও তৈরি হয়।
Foundry-এর **Build > Agents > Monitor** ট্যাবে নিয়মিত মূল্যায়ন এবং নির্ধারিত red teaming (প্রিভিউ)
ও Evaluation Alerts (প্রিভিউ)দেখানো হয়। আপনার নিজস্ব KQL-এর ওপর ভিত্তি করে Azure Monitor অ্যালার্ট রুল— (যেমন ত্রুটির হার
একটি সীমা ছাড়িয়ে গেলে) —পরবর্তী পদক্ষেপ; এগুলো তৈরি করুন `kql_queries.py`.

## যা যাচাই করা হয়েছে

১০ ডিসেম্বর ২০২৬-এ azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 এবং openai 3.63.0 দিয়ে, একটি লাইভ প্রজেক্টের বিরুদ্ধে যাচাই করা হয়েছে:
রিসোর্স তৈরি করা, প্রজেক্ট সংযোগ, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` এবং `errors` চূড়ান্ত ফিল্টারটি `gen_ai.agent.version`-এ রেখে যাচাই করা হয়েছে
দুই ধরনের span-এর অপরিশোধিত গণনার বিরুদ্ধে; `trace`, `latency` এবং `tokens` আগের একটি রানে),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) এবং পরিষ্কার করা।
কোয়েরিটি `errors` কোনো সারি ফেরায়নি, কারণ কিছুই ব্যর্থ হয়নি; ফলে এর ব্যর্থতার পথটি লাইভে পরীক্ষা করা হয়নি।
**লাইভে যাচাই করা হয়নি:** নির্ধারিত নিয়ম, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
টুল-কল ব্যর্থতার কোয়েরি, অ্যালার্ট রুল এবং পোর্টাল ভিউ।
`tests/test_production_monitoring.py` -এর অফলাইন পরীক্ষায় নেটওয়ার্কের দরকার হয় না।

## পরিষ্কার করুন

এই ক্রমে মুছে ফেলুন। আগে নির্ধারিত নিয়মগুলো, যাতে সেগুলোর বিল হওয়া বন্ধ হয়:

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

| লক্ষণ | সমাধান |
|---|---|
| কোয়েরিতে কোনো সারি ফেরে না | রান করার পর কয়েক মিনিট অপেক্ষা করুন; সময়সীমা এবং `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | মেশিন ধীর; সেট করুন `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| মূল্যায়ন রান ব্যর্থ হিসেবে শেষ হয় | একটি `agent_reference`. |
| মূল্যায়নের নিয়ম অনুমোদিত হয়নি | প্রজেক্টের managed identity-কে দিন **Foundry User** Foundry রিসোর্সে। |
| কোয়েরি নিষিদ্ধ | যোগ করুন **Log Analytics Reader** (এবং সুরক্ষিত টেবিলের জন্য Privileged Monitoring Data Reader). |
| কোয়েরি API থেকে HTTP 429 | সহায়কটি অপেক্ষা করে আবার চেষ্টা করে; সময়সীমা কমান। |
| গণনা দ্বিগুণ দেখায় | আপনি ক্লায়েন্ট এবং সার্ভিস—দুই ধরনের span-ই গণনা করছেন; ফিল্টার করুন `gen_ai.agent.version`. |

## উৎস

- [Foundry agent-এর জন্য ট্রেসিং সেট আপ করুন](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ক্লায়েন্ট-সাইড ট্রেসিং (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [ধারাবাহিক এবং নির্ধারিত মূল্যায়ন (প্রিভিউ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [এজেন্ট পর্যবেক্ষণ ড্যাশবোর্ড](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## পরবর্তী পদক্ষেপ

- এজেন্ট উন্নত করতে এই সংকেতগুলো ব্যবহার করুন [পাঠ ৯](../../../lesson-9-agent-optimizer).
- মূল্যায়নের ভিত্তিতে রিলিজ নিয়ন্ত্রণ করুন এবং নিরাপদে প্রকাশ করুন [পাঠ ১৩-এ](../../../lesson-13-agent-cicd).
- নিয়মিত বা ইভেন্ট-চালিত রান নির্ধারণ করুন [পাঠ ১০: রুটিন](../lesson-10-routines/README.md) (প্রিভিউ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->