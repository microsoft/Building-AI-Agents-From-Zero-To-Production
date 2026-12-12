# পাঠ ১০: রুটিন দিয়ে নির্ধারিত সময়ে বা কোনো ইভেন্টে এজেন্ট চালান (প্রিভিউ)

> **প্রিভিউ.** রুটিন এবং `azd ai routine` এক্সটেনশনটি প্রিভিউ পর্যায়ে রয়েছে এবং এতে পরিবর্তন আসতে পারে। এই পাঠটি ১০ ডিসেম্বর ২০২৬ তারিখে Microsoft Learn এবং লাইভ সার্ভিসের সঙ্গে মিলিয়ে যাচাই করা হয়েছে (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

এখন পর্যন্ত আপনি নিজেই প্রতিটি এজেন্ট রান শুরু করেছেন। একটি **রুটিন** ট্রিগার চালু হলে Microsoft Foundry-কে আপনার হয়ে একটি এজেন্ট চালু করতে বলে: নির্দিষ্ট সময়ে, cron সময়সূচি অনুযায়ী, অথবা কোনো ইভেন্ট এলে। এই পাঠে আপনি একটি ছোট "স্ট্যান্ডআপ ডাইজেস্ট" এজেন্ট তৈরি করবেন, একবার চালানোর রুটিন এবং cron রুটিন দিয়ে এটি চালাবেন, রানগুলো পরিদর্শন করবেন এবং সবকিছু মুছে ফেলবেন।

## যা যাচাই করা হয়েছে

| অংশ | অবস্থা |
|------|--------|
| অফলাইন পরীক্ষা (`tests/test_routines.py`): YAML স্কিমা, cron-এর সর্বনিম্ন ব্যবধান, সহায়ক লজিক, README কমান্ড, কোনো শনাক্তকারী নেই | স্থানীয়ভাবে পাস করেছে; CI প্রতিটি pull request-এ এগুলো চালায় |
| Python SDK দিয়ে এজেন্ট ও রুটিন তৈরি; একবার চালানোর রুটিন এবং একটি `*/5` cron রুটিন—দুটিই চালু হয়ে শেষ হয়েছে; `enable`, `disable`, `dispatch`, `list`, `delete` | ১০ ডিসেম্বর ২০২৬ তারিখে লাইভ রান |
| `azd ai routine create --file`, `show`, `delete` | লাইভ রান। `list` রুটিন থাকা সত্ত্বেও "No routines found" দেখিয়েছে; SDK ব্যবহার করুন `list` (দেখুন [সমস্যা সমাধান](#troubleshooting)) |
| রুটিন রানের জন্য এজেন্টের উত্তর পড়া | **যাচাই করা হয়নি.** রান রেকর্ডে একটি `response_id`দেখানো হয়, কিন্তু আমাদের পরীক্ষায় Responses API থেকে সেটি আনতে গেলে 404 এসেছে |
| ইভেন্ট ট্রিগার (`github_issue`Teams `custom`) | **চালানো হয়নি.** এগুলোর জন্য GitHub বা Teams সংযোগ দরকার; এগুলো কেবল Learn থেকে বর্ণনা করা হয়েছে |
| `azd ai routine update`এবং `create` সহ `--trigger/--at/--time-zone` ফ্ল্যাগ | **লাইভে চালানো হয়নি** |

## শেখার লক্ষ্য

- রুটিন কী এবং কী নয়, তা ব্যাখ্যা করতে পারবেন।
- একটি ট্রিগার বেছে নিতে পারবেন (একবার, পুনরাবৃত্তিমূলক, ইভেন্ট) এবং এর সীমাবদ্ধতা মেনে চলতে পারবেন।
- YAML ফাইল হিসেবে রুটিন লিখতে পারবেন, অথবা কমান্ড লাইন বা Python থেকে এটি তৈরি করতে পারবেন।
- রানের ইতিহাস পড়তে, রুটিন থামাতে এবং **মুছে ফেলতে** পারবেন, যাতে এটি টোকেন খরচ করা বন্ধ করে।

## পূর্বশর্ত

- পাঠ ১-২ (একটি প্রম্পট এজেন্ট) এবং, হোস্ট করা ব্যবহারের ক্ষেত্রে, [পাঠ ৪](../lesson-4-agentdeployment/README.md) এবং [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
- একটি Microsoft Foundry প্রজেক্ট, যেখানে `gpt-5.1` ডিপ্লয়মেন্ট রয়েছে এবং যা একটি [সমর্থিত অঞ্চলে](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (যুক্তরাজ্যের পশ্চিম, সুইজারল্যান্ডের পশ্চিম, জাপানের পশ্চিম, সংযুক্ত আরব আমিরাতের উত্তর বা নরওয়ের পূর্ব নয়).
- প্রজেক্টে **Foundry User** ভূমিকা (বা তার ঊর্ধ্বের ভূমিকা) থাকতে হবে।
- Python 3.12+, Azure CLI (`az login`) এবং Azure Developer CLI (`azd`) রুটিন এক্সটেনশনসহ: `azd ext install azure.ai.routines`.

> **খরচ.** আপনি মুছে না ফেলা পর্যন্ত একটি রুটিন বারবার চালু হতে থাকবে, এবং প্রতিবার চালু হলে মডেল রান হবে। আপনার তৈরি করা প্রতিটি রুটিন মুছে ফেলুন। [পরিষ্কার করার](#clean-up) বিষয়টি শেষে নয়, শুরুতেই মনে রাখুন।

## ১. রুটিন কী

রুটিন হলো সংরক্ষিত একটি নিয়ম: **একটি ট্রিগার** যোগ **একটি অ্যাকশন**. ট্রিগার চালু হলে Foundry আপনার সংরক্ষিত ইনপুট দিয়ে এজেন্টকে কল করে। রুটিন হলো না:

| এটি নয় | কেন |
|-----------|-----|
| একটি [A2A](../lesson-7-multi-agent-a2a/README.md) কল | A2A হলো অপেক্ষা করার সময় একটি এজেন্টের অন্য এজেন্টকে কল করা। রুটিনে কোনো কলকারী নেই: পরে প্ল্যাটফর্মই কলকারী হয়। |
| আপনার মেশিনের CI কাজ বা cron | এটি Foundry-তে, এজেন্টের পরিচয় ব্যবহার করে চলে—আপনার ল্যাপটপ বন্ধ থাকলেও। |
| হোস্ট করা এজেন্টের নিজস্ব লুপ | হোস্ট করা এজেন্টকে কল করা হলে এটি আপনার কোড চালায়। রুটিন ঠিক করে *কখন* এটিকে কল করতে হবে। শুধু হোস্ট করা এজেন্টের জন্য থাকা রিমাইন্ডার টুলটি এজেন্টকে নিজেই নিজের জন্য সময় নির্ধারণ করতে দেয়। |

### ট্রিগার

| ট্রিগার `type` | কখন চালু হয় | সীমাবদ্ধতা |
|----------------|-------|--------|
| `schedule` | ৫-ফিল্ডের cron এক্সপ্রেশনে | রানগুলোর মধ্যে অন্তত ৫ মিনিটের ব্যবধান (সার্ভিসটি প্রত্যাখ্যান করে `*/2 * * * *`); `time_zone` প্রয়োজনীয় (IANA বা Windows নাম) |
| `timer` | UTC অফসেটসহ ISO 8601 সময়ে, একবার | একবারই চলে; পুনরাবৃত্তি হয় না |
| `github_issue` | কোনো ইস্যু খোলা বা বন্ধ হলে | GitHub সংযোগ, মালিক, রিপোজিটরি এবং `issue_event` |
| `custom` (Teams) | নতুন চ্যানেল বার্তায় | Teams সংযোগ এবং চ্যানেলের বিবরণ দরকার |

### অ্যাকশন, ইনপুট ও পরিচয়

- অ্যাকশনটি হলো `invoke_agent_responses_api` (Responses প্রোটোকল) অথবা `invoke_agent_invocations_api`. লক্ষ্য নির্দিষ্ট করতে নিচের যেকোনো একটিমাত্র ব্যবহার করুন `agent_name` অথবা `agent_endpoint_id`. প্রম্পট ও হোস্ট করা এজেন্ট কাজ করে; ওয়ার্কফ্লো এজেন্ট কাজ করে না।
- `input` এজেন্ট যা পায় তা-ই। ইভেন্ট ট্রিগারের ক্ষেত্রে ইভেন্টের পেলোড এটি প্রতিস্থাপন করে।
- ডিফল্টভাবে রুটিনটি চলে **এজেন্টের পরিচয়ে**. `authorization.identity: creator` এটি আপনার পরিচয়ে চালায়, তবে রুটিন তৈরি করার সময়ই কেবল আপনি সেটি নির্ধারণ করতে পারেন।
- ব্যর্থ ডিসপ্যাচের ক্ষেত্রে পুনরায় চেষ্টা করা হয় (সর্বোচ্চ ৫ বার). এজেন্ট তার কাজ শেষ করলে নয়, বরং এজেন্ট এন্ডপয়েন্ট 2xx স্ট্যাটাস দিয়ে কল গ্রহণ করলেই রানটি সম্পূর্ণ হিসেবে চিহ্নিত হয়।

### YAML ফাইল, নাকি কমান্ড লাইন?

| ব্যবহার করুন | যখন |
|-----|------|
| একটি YAML ফাইল (`--file`অথবা `manage_routines.py create FILE`) | পর্যালোচনাযোগ্য, পুনরাবৃত্তিযোগ্য, সোর্স কন্ট্রোলে রাখা যায় |
| ফ্ল্যাগ (`azd ai routine create --trigger ...`) | দ্রুত পরীক্ষা |

**টুলভেদে ফিল্ডের নাম আলাদা.** ফাইলগুলো [`routines/`](../../../lesson-10-routines/routines) camelCase নাম ব্যবহার করে `azd` প্রত্যাশা করে (`cronExpression`, `timeZone`, `agentName`). `azd` প্রত্যাখ্যাত snake_case এ `--file` আমাদের পরীক্ষায় snake_case ব্যবহার করেছে। REST API এবং Python SDK ব্যবহার করে snake_case (`cron_expression`)তাই `manage_routines.py` আপনার হয়ে রূপান্তর করে।

## ২. লক্ষ্য এজেন্ট তৈরি করুন

নমুনা এজেন্টটিতে শুধু নির্দেশনা রয়েছে: এটি কয়েকটি নোটকে তিনটি বুলেটের স্ট্যান্ডআপ ডাইজেস্টে রূপান্তর করে। এন্ডপয়েন্ট সেট করুন, তারপর এজেন্টটি তৈরি করুন।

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

## ৩. না পাঠিয়ে একটি রুটিনের প্রিভিউ দেখুন

`--dry-run` ফাইলটি যাচাই করে (cron-এর সর্বনিম্ন ব্যবধান, সময় অঞ্চল, একটি ট্রিগার, একটি এজেন্ট ফিল্ড) এবং SDK বডি প্রিন্ট করে। কিছুই তৈরি হয় না।

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## ৪. এখন থেকে পাঁচ মিনিট পর একবার চালান

`--run-in-minutes` ফাইলের স্থানধারক তারিখকে UTC-তে "এখন থেকে N মিনিট পরে" দিয়ে প্রতিস্থাপন করে।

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

তৈরির ঠিক পরেই, `runs` ইতিমধ্যে একটি রান দেখায়, `Running` পর্যায়ে `queued`. নির্ধারিত সময় পেরিয়ে গেলে আবার চালান: তখন এটি হয়ে যায় `Finished` / `completed`, যার সঙ্গে থাকে `attempt_source` `timer_delivery`, একটি `response_id` এবং একটি `task_id`. আমাদের পরীক্ষায় ট্রিগারের সময়ের প্রায় এক সেকেন্ড পর রানটি শেষ হয়েছিল।

চাহিদামতো একটি রুটিন চালু করুন `dispatch`দিয়ে; ইনপুটটি শুধু এই রানের ক্ষেত্রেই প্রযোজ্য:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## ৫. সময়সূচি অনুযায়ী চালান, তারপর বিরতি দিন

সপ্তাহের কর্মদিবসের রুটিন তৈরি করুন, তালিকা দেখুন, তারপর এটি নিষ্ক্রিয় ও পুনরায় সক্রিয় করুন। নিষ্ক্রিয় রুটিন কখনো চালু হয় না।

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

দুটি `*.disabled.yaml` ফাইলে দেখানো হয়েছে, রুটিন তৈরি হয়েছে `enabled: false`দিয়ে: শুক্রবারের সাপ্তাহিক সারাংশ, এবং একটি রুটিন যেখানে ব্যবহার করা হয়েছে `authorization.identity: creator`. এগুলো নিষ্ক্রিয় অবস্থায় তৈরি করুন, পড়ুন `show`দিয়ে, এবং কেবল যখন সত্যিই চালাতে চান তখনই সক্রিয় করুন।

## ৬. একই কাজ `azd`

`azd` একই ফাইলগুলো পড়ে। কমান্ডগুলোর জন্য একটি প্রজেক্ট এন্ডপয়েন্ট দরকার (`-p`, অথবা `azd ai project set`) এবং সাইন-ইন করা `az` সেশন। ধীরগতির মেশিনে Azure CLI টোকেন ক্যাশ হওয়ার আগে প্রথম কলটি সাইন-ইন ত্রুটিতে ব্যর্থ হতে পারে; চালান `az account get-access-token` একবার, তারপর আবার চেষ্টা করুন।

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

দ্রুত পরীক্ষার জন্য ফ্ল্যাগ ব্যবহার করা হয়, যেমন `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ট্রিগারের ধরন, অ্যাকশনের ধরন এবং ডিসপ্যাচ পরিচয় শুধু তৈরির সময় নির্ধারণ করা যায়; `update` বাকি সবকিছু পরিবর্তন করে। চালান `azd ai routine create --help` সম্পূর্ণ তালিকার জন্য।

## পরিষ্কার করুন

আগে মুছে ফেলুন **রুটিনগুলো, তারপর এজেন্টটি**. পেছনে থেকে যাওয়া রুটিনটি আর নেই এমন এজেন্টকেও চালু করতে থাকে, অথবা এজেন্টটি থাকলে টোকেন খরচ করতে থাকে। যেসব নাম তৈরি হয়নি, সেগুলোর ক্ষেত্রে শুধু "not found" দেখায়।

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

`list` এজেন্ট মুছে ফেলার আগে এখানে আপনার কোনো কিছু আছে কি না, তা দেখানো উচিত নয়।

## অফলাইন অংশগুলো পরীক্ষা করুন

রিপোজিটরির রুট থেকে: `python -m unittest discover -v -s tests -p test_routines.py`. এর জন্য Azure অ্যাক্সেস লাগে না।

## সমস্যা সমাধান

| লক্ষণ | কারণ ও সমাধান |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | cron ব্যবধান ৫ মিনিটের কম। ব্যবহার করুন `*/5` অথবা তার চেয়ে বেশি ব্যবধান। |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | আপনি `azd` তৈরির কমান্ডে একটি snake_case ফাইল দিয়েছেন। camelCase ব্যবহার করুন, অথবা এটি তৈরি করুন `manage_routines.py`. |
| `azd` ব্যর্থ হয় এবং দেখায় `AzureDeveloperCLICredential: exit status 1` | ধীরগতির `az` টোকেন আনা। চালান `az account get-access-token` একবার, তারপর আবার চেষ্টা করুন। |
| `azd ai routine list` "No routines found" দেখায় | সার্ভিসে রুটিন থাকা অবস্থায় 1.0.0-তে এটি দেখা গেছে। ব্যবহার করুন `python manage_routines.py list`. |
| একবারের রুটিন কখনো চালু হয় না | `at` সময়টি অতীতে, এতে UTC অফসেট নেই, অথবা রুটিনটি নিষ্ক্রিয়। |
| রানের `response_id` | আনার সময় 404 `runs` আমাদের পরীক্ষায় দেখা গেছে; রান রেকর্ডটি পড়ুন |
| এর পরিবর্তে। | অনুমতি সংক্রান্ত ত্রুটি |

## প্রজেক্টে Foundry User বা তার ঊর্ধ্বের ভূমিকা থাকা দরকার।

- এখানে রুটিন রান, খরচ ও ব্যর্থতা পর্যবেক্ষণ করুন [পাঠ ১২: প্রোডাকশন মনিটরিং](../lesson-12-production-monitoring/README.md).
- এখানে এজেন্ট-টু-এজেন্ট কলের সঙ্গে তুলনা করুন [পাঠ ৭: A2A](../lesson-7-multi-agent-a2a/README.md).

## সূত্র

- [রুটিন দিয়ে এজেন্ট চালান (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [হোস্ট করা এজেন্টের রিমাইন্ডার টুল (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->