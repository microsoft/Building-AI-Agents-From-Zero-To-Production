# পাঠ ১০: রুটিনের মাধ্যমে নির্দিষ্ট সময়সূচি বা ইভেন্টে এজেন্ট চালান (প্রিভিউ)

> **প্রিভিউ.** রুটিন এবং `azd ai routine` এক্সটেনশনটি প্রিভিউ পর্যায়ে আছে এবং পরিবর্তিত হতে পারে। এই পাঠটি ১০ ডিসেম্বর ২০২৬-এ Microsoft Learn এবং লাইভ পরিষেবার সঙ্গে মিলিয়ে যাচাই করা হয়েছে (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

এখন পর্যন্ত আপনি প্রতিটি এজেন্ট চালানো শুরু করেছেন নিজে। একটি **রুটিন** ট্রিগার সক্রিয় হলে Microsoft Foundry-কে আপনার হয়ে এজেন্ট চালু করতে বলে: নির্দিষ্ট সময়ে, cron সময়সূচি অনুযায়ী, অথবা কোনো ইভেন্ট এলে। এই পাঠে আপনি একটি ছোট “স্ট্যান্ডআপ ডাইজেস্ট” এজেন্ট তৈরি করবেন, একবারের রুটিন ও cron রুটিন থেকে চালাবেন, রানগুলো পরিদর্শন করবেন এবং সবকিছু মুছে ফেলবেন।

## যা যাচাই করা হয়েছে

| অংশ | অবস্থা |
|------|--------|
| অফলাইন পরীক্ষা (`tests/test_routines.py`): YAML স্কিমা, cron-এর সর্বনিম্ন ব্যবধান, সহায়ক লজিক, README কমান্ড, কোনো শনাক্তকারী নেই | স্থানীয়ভাবে পাস; প্রতিটি পুল রিকোয়েস্টে CI এগুলো চালায় |
| Python SDK দিয়ে এজেন্ট ও রুটিন তৈরি; একটি একবারের রুটিন এবং একটি `*/5` cron রুটিন—দুটিই চালু হয়ে শেষ হয়েছে; `enable`, `disable`, `dispatch`, `list`, `delete` | ১০ ডিসেম্বর ২০২৬-এ লাইভ রান |
| `azd ai routine create --file`, `show`, `delete` | লাইভ রান। `list` রুটিন থাকা সত্ত্বেও “No routines found” দেখিয়েছে; SDK ব্যবহার করুন `list` (দেখুন [সমস্যা সমাধান](#troubleshooting)) |
| রুটিন রানের জন্য এজেন্টের উত্তর পড়া | **যাচাই করা হয়নি.** রান রেকর্ডে একটি `response_id`দেখায়, কিন্তু আমাদের পরীক্ষায় Responses API থেকে সেটি আনতে গিয়ে 404 ফেরত এসেছে |
| ইভেন্ট ট্রিগার (`github_issue`Teams `custom`) | **চালানো হয়নি.** এগুলোর জন্য GitHub বা Teams সংযোগ প্রয়োজন; এগুলো এখানে শুধু Learn-এর তথ্য অনুযায়ী বর্ণনা করা হয়েছে |
| `azd ai routine update`এবং `create` সহ `--trigger/--at/--time-zone` ফ্ল্যাগ | **লাইভে চালানো হয়নি** |

## শেখার উদ্দেশ্য

- রুটিন কী এবং কী নয়, তা ব্যাখ্যা করুন।
- একটি ট্রিগার বেছে নিন (একবারের, পুনরাবৃত্ত, ইভেন্ট) এবং এর সীমাবদ্ধতাগুলো মেনে চলুন।
- YAML ফাইল হিসেবে রুটিন লিখুন অথবা কমান্ড লাইন বা Python থেকে তৈরি করুন।
- রানের ইতিহাস দেখুন, রুটিন থামান এবং **মুছে ফেলুন** যাতে এটি টোকেন খরচ করা বন্ধ করে।

## পূর্বশর্ত

- পাঠ ১–২ (একটি প্রম্পট এজেন্ট) এবং, হোস্ট করা ব্যবহারের ক্ষেত্রে, [পাঠ ৪](../lesson-4-agentdeployment/README.md) এবং [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
- একটি Microsoft Foundry প্রজেক্ট, যেখানে রয়েছে `gpt-5.1` একটি ডিপ্লয়মেন্ট, [সমর্থিত অঞ্চলে](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North বা Norway East নয়).
- প্রজেক্টে **Foundry User** ভূমিকা (বা তার ঊর্ধ্বতন ভূমিকা) প্রয়োজন।
- Python 3.12+, Azure CLI (`az login`) এবং Azure Developer CLI (`azd`) রুটিনস এক্সটেনশনসহ: `azd ext install azure.ai.routines`.

> **খরচ.** রুটিনটি মুছে ফেলা পর্যন্ত চালু হতে থাকবে এবং প্রতিবার চালু হলে মডেল চলবে। আপনার তৈরি করা প্রতিটি রুটিন মুছে ফেলুন। [পরিষ্কার করা](#clean-up) অংশটি শুরুতেই মনে রাখুন, শেষে নয়।

## ১. রুটিন কী

রুটিন হলো সংরক্ষিত একটি নিয়ম: **একটি ট্রিগার** এবং **একটি অ্যাকশন**. ট্রিগার সক্রিয় হলে Foundry আপনার সংরক্ষিত ইনপুট দিয়ে এজেন্টকে কল করে। রুটিন হলো না:

| এটি নয় | কেন |
|-----------|-----|
| একটি [A2A](../lesson-7-multi-agent-a2a/README.md) কল | A2A-তে আপনি অপেক্ষা করার সময় একটি এজেন্ট অন্য এজেন্টকে কল করে। রুটিনের কোনো কলার নেই: পরে প্ল্যাটফর্মই কলার হয়। |
| আপনার মেশিনে CI কাজ বা cron | এটি Foundry-তে এজেন্টের পরিচয় ব্যবহার করে চলে, এমনকি আপনার ল্যাপটপ বন্ধ থাকলেও। |
| হোস্ট করা এজেন্টের নিজস্ব লুপ | হোস্ট করা এজেন্টকে কল করা হলে এটি আপনার কোড চালায়। রুটিন ঠিক করে *কখন* এটিকে কল করতে হবে। শুধু হোস্ট করা এজেন্টের জন্য থাকা রিমাইন্ডার টুল এজেন্টকে নিজেই সময় নির্ধারণ করতে দেয়। |

### ট্রিগার

| ট্রিগার `type` | সক্রিয় হয় | সীমাবদ্ধতা |
|----------------|-------|--------|
| `schedule` | ৫-ক্ষেত্রের cron এক্সপ্রেশনে | রানগুলোর মধ্যে অন্তত ৫ মিনিট (পরিষেবাটি প্রত্যাখ্যান করে `*/2 * * * *`); `time_zone` প্রয়োজনীয় (IANA বা Windows নাম) |
| `timer` | UTC অফসেটসহ ISO 8601 সময়ে একবার | একবারই চলে; পুনরাবৃত্ত হয় না |
| `github_issue` | কোনো ইস্যু খোলা বা বন্ধ হলে | GitHub সংযোগ, মালিক, রিপোজিটরি এবং `issue_event` |
| `custom` (Teams) | নতুন চ্যানেল বার্তায় | Teams সংযোগ ও চ্যানেলের বিবরণ প্রয়োজন |

### অ্যাকশন, ইনপুট ও পরিচয়

- অ্যাকশনটি হলো `invoke_agent_responses_api` (Responses প্রোটোকল) অথবা `invoke_agent_invocations_api`টার্গেটের নাম দিন, যেখানে ঠিক একটিমাত্র ব্যবহার করা হবে `agent_name` অথবা `agent_endpoint_id`। প্রম্পট ও হোস্ট করা এজেন্ট কাজ করে; ওয়ার্কফ্লো এজেন্ট করে না।
- `input` এজেন্ট যা পায়, তা হলো। ইভেন্ট ট্রিগারের ক্ষেত্রে ইভেন্ট পেলোড এটি প্রতিস্থাপন করে।
- ডিফল্টভাবে রুটিনটি চলে **এজেন্টের পরিচয়ে**. `authorization.identity: creator` আপনার পরিচয়ে চালায়, তবে রুটিন তৈরির সময়ই আপনি এটি সেট করতে পারেন।
- ব্যর্থ ডিসপ্যাচগুলো পুনরায় চেষ্টা করা হয় (সর্বোচ্চ ৫ বার)। এজেন্ট এন্ডপয়েন্ট 2xx স্ট্যাটাস দিয়ে কল গ্রহণ করলে রানটি সম্পূর্ণ হিসেবে চিহ্নিত হয়; এজেন্টের কাজ শেষ হলে নয়।

### YAML ফাইল, নাকি কমান্ড লাইন?

| ব্যবহার করুন | যখন |
|-----|------|
| একটি YAML ফাইল (`--file`অথবা `manage_routines.py create FILE`) | পর্যালোচনাযোগ্য, পুনরাবৃত্তিযোগ্য, সোর্স কন্ট্রোলে রাখা যায় |
| ফ্ল্যাগ (`azd ai routine create --trigger ...`) | দ্রুত পরীক্ষা |

**টুলভেদে ফিল্ডের নাম আলাদা.** এর ফাইলগুলো [`routines/`](../../../lesson-10-routines/routines) camelCase নাম ব্যবহার করে `azd` প্রত্যাশা করে (`cronExpression`, `timeZone`, `agentName`). `azd` প্রত্যাখ্যাত snake_case এখানে `--file` আমাদের পরীক্ষায়। REST API এবং Python SDK ব্যবহার করে snake_case (`cron_expression`)তাই `manage_routines.py` আপনার জন্য রূপান্তর করে।

## ২. টার্গেট এজেন্ট তৈরি করুন

নমুনা এজেন্টটি শুধু নির্দেশনাভিত্তিক: এটি কয়েকটি নোটকে তিনটি বুলেটের স্ট্যান্ডআপ ডাইজেস্টে রূপান্তর করে। এন্ডপয়েন্ট সেট করুন, তারপর এটি তৈরি করুন।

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

## ৩. কিছু না পাঠিয়ে রুটিনের প্রিভিউ দেখুন

`--dry-run` ফাইলটি যাচাই করে (cron-এর সর্বনিম্ন ব্যবধান, সময় অঞ্চল, একটি ট্রিগার, একটি এজেন্ট ফিল্ড) এবং SDK বডি দেখায়। কিছুই তৈরি হয় না।

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## ৪. এখন থেকে পাঁচ মিনিট পর একবার চালান

`--run-in-minutes` ফাইলের প্লেসহোল্ডার তারিখের জায়গায় UTC-তে “এখন থেকে N মিনিট পর” বসায়।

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

তৈরির ঠিক পরেই, `runs` ইতিমধ্যে একটি রান দেখায়, `Running` পর্যায়ে `queued`। সময় পেরিয়ে যাওয়ার পর আবার চালান: এটি হয়ে যায় `Finished` / `completed`, যার সঙ্গে থাকে `attempt_source` `timer_delivery`, একটি `response_id` এবং একটি `task_id`। আমাদের পরীক্ষায় রানটি ট্রিগারের সময়ের প্রায় এক সেকেন্ড পর শেষ হয়েছিল।

চাহিদামতো রুটিন চালু করুন `dispatch`দিয়ে; ইনপুটটি শুধু এই রানের ক্ষেত্রে প্রযোজ্য:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## ৫. সময়সূচি অনুযায়ী চালান, তারপর বিরতি দিন

সাপ্তাহিক দিনের রুটিন তৈরি করুন, তালিকাভুক্ত করুন, তারপর নিষ্ক্রিয় ও পুনরায় সক্রিয় করুন। নিষ্ক্রিয় রুটিন কখনো চালু হয় না।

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

দুটি `*.disabled.yaml` ফাইলে দেখানো হয়েছে, যেগুলো দিয়ে রুটিন তৈরি করা হয়েছে `enabled: false`: শুক্রবারের সাপ্তাহিক সারাংশ, এবং একটি রুটিন যা ব্যবহার করে `authorization.identity: creator`। সেগুলো নিষ্ক্রিয় অবস্থায় তৈরি করুন, পড়ুন `show`দিয়ে, এবং শুধু প্রয়োজন হলেই সক্রিয় করুন।

## ৬. একই কাজ `azd`

`azd` একই ফাইল পড়ে। কমান্ডগুলোর জন্য একটি প্রজেক্ট এন্ডপয়েন্ট দরকার (`-p`, অথবা `azd ai project set`) এবং সাইন-ইন করা `az` সেশন। ধীরগতির মেশিনে Azure CLI টোকেন ক্যাশ না হওয়া পর্যন্ত প্রথম কলটি সাইন-ইন ত্রুটিতে ব্যর্থ হতে পারে; একবার চালান `az account get-access-token` এবং আবার চেষ্টা করুন।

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

দ্রুত পরীক্ষার জন্য ফ্ল্যাগ ব্যবহার করা হয়, যেমন `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`। ট্রিগারের ধরন, অ্যাকশনের ধরন এবং ডিসপ্যাচ পরিচয় শুধু তৈরির সময় সেট করা যায়; `update` বাকি বিষয়গুলো পরিবর্তন করে। সম্পূর্ণ তালিকার জন্য চালান `azd ai routine create --help` .

## পরিষ্কার করা

মুছুন **আগে রুটিনগুলো, তারপর এজেন্ট**. ফেলে রাখা রুটিন এমন এজেন্টকে চালু করতে থাকবে, যা আর নেই; অথবা এজেন্ট থাকলে টোকেন খরচ করতে থাকবে। যেসব নাম তৈরি করা হয়নি, সেগুলোর ক্ষেত্রে শুধু “not found” দেখায়।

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

`list` এজেন্ট মুছে ফেলার আগে আপনার কোনো রুটিন নেই—এটি দেখানো উচিত।

## অফলাইন অংশগুলো পরীক্ষা করুন

রিপোজিটরির রুট থেকে: `python -m unittest discover -v -s tests -p test_routines.py`. এর জন্য Azure অ্যাক্সেস দরকার নেই।

## সমস্যা সমাধান

| উপসর্গ | কারণ ও সমাধান |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | cron-এর ব্যবধান ৫ মিনিটের কম। ব্যবহার করুন `*/5` অথবা তার চেয়ে বেশি ব্যবধান। |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | আপনি `azd` তৈরির কমান্ডে একটি snake_case ফাইল দিয়েছেন। camelCase ব্যবহার করুন, অথবা এটি তৈরি করুন `manage_routines.py`. |
| `azd` ব্যর্থ হয়, দেখায় `AzureDeveloperCLICredential: exit status 1` | ধীরগতির `az` টোকেন আনা। একবার চালান `az account get-access-token` তারপর আবার চেষ্টা করুন। |
| `azd ai routine list` “No routines found” দেখায় | পরিষেবায় রুটিন থাকা অবস্থায় 1.0.0-এ এটি দেখা গেছে। ব্যবহার করুন `python manage_routines.py list`. |
| একবারের রুটিন কখনো চালু হয় না | `at` অতীতে আছে, এতে UTC অফসেট নেই, অথবা রুটিনটি নিষ্ক্রিয়। |
| রানের `response_id` | আনার সময় 404 `runs` আমাদের পরীক্ষায় দেখা গেছে; এর পরিবর্তে এখান থেকে রান রেকর্ড পড়ুন |
| অনুমতি সংক্রান্ত ত্রুটি | প্রজেক্টে আপনার Foundry User বা তার ঊর্ধ্বতন ভূমিকা থাকা প্রয়োজন। |

## পরবর্তী পদক্ষেপ

- এখানে রুটিনের রান, খরচ ও ব্যর্থতা পর্যবেক্ষণ করুন [পাঠ ১২: প্রোডাকশন পর্যবেক্ষণ](../lesson-12-production-monitoring/README.md).
- এজেন্ট-টু-এজেন্ট কলের সঙ্গে তুলনা করুন [পাঠ ৭: A2A](../lesson-7-multi-agent-a2a/README.md).

## উৎস

- [রুটিনের মাধ্যমে এজেন্ট চালান (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [হোস্ট করা এজেন্টের জন্য রিমাইন্ডার টুল (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->