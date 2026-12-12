# পাঠ ১৪: Foundry এজেন্টের জন্য দীর্ঘমেয়াদি মেমরি ও পুনর্ব্যবহারযোগ্য দক্ষতা (প্রিভিউ)

> **অবস্থা: প্রিভিউ। Learn যাচাই করা হয়েছে ১০ ডিসেম্বর ২০২৬.** মেমরি স্টোর, মেমরি অনুসন্ধান টুল, Foundry
> স্কিল এবং Microsoft Copilot হারনেস—সবই প্রিভিউ বৈশিষ্ট্য। নাম, সীমা ও অঞ্চল
> পরিবর্তিত হতে পারে। দেখুন [Microsoft Azure প্রিভিউগুলোর সম্পূরক ব্যবহারের শর্তাবলি](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## আপনি যা শিখবেন

- কীভাবে একটি **মেমরি স্টোর** কথোপকথন জুড়ে ব্যবহারকারীর তথ্য সংরক্ষণ করে, এবং এটি কীভাবে আলাদা
  এর কথোপকথন সংরক্ষণ থেকে [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
- প্রতি ব্যবহারকারীর জন্য মেমরির পরিধি কীভাবে নির্ধারণ করতে হয়, মেমরি অনুসন্ধান টুল দিয়ে এজেন্টে যুক্ত করতে হয়, এবং
  ব্যবহারকারীর মেমরি মুছে ফেলতে হয়।
- কীভাবে একটি **স্কিল** (সংস্করণ-নিয়ন্ত্রিত একটি `SKILL.md` প্যাকেজ)তৈরি করতে হয়, সংস্করণ ২ প্রকাশ করতে হয়, এবং একটি নির্দিষ্ট
  সংস্করণ এজেন্টে যুক্ত করতে হয়।
- স্কিল কীভাবে আপনার নিয়ন্ত্রিত টুল ও MCP সার্ভার থেকে আলাদা [পাঠ ৬](../lesson-6-toolbox/README.md).

## পূর্বশর্ত

| প্রয়োজন | বিস্তারিত |
|------|--------|
| Foundry প্রজেক্ট | মেমরি সমর্থন করে এমন অঞ্চলে Microsoft Foundry প্রজেক্ট (এবং স্কিল সংযুক্তির ধাপে Copilot হারনেস)। দেখুন Learn-এর পৃষ্ঠাগুলো [সূত্র](#sources). |
| ভূমিকা | প্রজেক্টে Foundry User |
| চ্যাট মডেল | একটি `gpt-5.1` ডিপ্লয়মেন্ট (`FOUNDRY_MODEL`) |
| এম্বেডিং মডেল | একই প্রজেক্টে একটি এম্বেডিং ডিপ্লয়মেন্ট (`MEMORY_EMBEDDING_MODEL`)। Learn-এর উদাহরণে ব্যবহৃত হয়েছে `text-embedding-3-small`। বেছে নেওয়ার আগে মডেল অবসরের সময়সূচি দেখে নিন। |
| টুল | Python 3.12+, Azure CLI-তে সাইন ইন করা (`az login`), `azd` 1.40.2 বা পরবর্তী সংস্করণ, সঙ্গে `azure.ai.skills` 1.0.1 এক্সটেনশন |
| প্যাকেজ | `pip install -r requirements.txt` (ব্যবহার করে `azure-ai-projects` 2.11.0) |
| খরচ | এম্বেডিং ডিপ্লয়মেন্ট, মডেল কল এবং মেমরি নিষ্কাশনের জন্য বিল করা হয়। ধারণক্ষমতা কম রাখুন এবং শেষে পরিষ্কার করুন। |

## ১. ধারণা

### মেমরি বনাম কথোপকথনের ইতিহাস

| | কথোপকথন সংরক্ষণ (পাঠ ৫) | মেমরি স্টোর (এই পাঠ, প্রিভিউ) | আপনার নিজের সংরক্ষিত ইতিহাস |
|---|---|---|---|
| যা সংরক্ষণ করে | একটি কথোপকথনের প্রতিটি পালা | সারাংশে রূপান্তরিত ব্যবহারকারীর তথ্য ও শেখা নির্দেশনা | আপনার নকশা করা যেকোনো কিছু |
| মেয়াদ | একটি কথোপকথন | কথোপকথনজুড়ে, একটি `scope` | দিয়ে শনাক্ত, যতক্ষণ না আপনি মুছে ফেলেন |
| নিষ্কাশন | কোনোটিই নয় (পুনরাবৃত্তি) | চ্যাট মডেল স্বয়ংক্রিয়ভাবে করে, এরপর অনুসন্ধানের জন্য এম্বেড করা হয় | আপনি লেখেন |
| যা প্রয়োজন | একটি কথোপকথন ID | চ্যাট মডেল, এম্বেডিং মডেল, প্রতি ব্যবহারকারীর জন্য একটি পরিধি | একটি ডেটাবেস ও পুনরুদ্ধার কোড |
| মুছে ফেলা | কথোপকথন মুছে ফেলুন | `delete_scope` একজন ব্যবহারকারীর জন্য, অথবা স্টোরটি মুছে ফেলুন | আপনার কোড |

যে তথ্য এজেন্ট *শিখেছে* কোনো ব্যক্তির সম্পর্কে, তার জন্য মেমরি ব্যবহার করুন। সংকলিত
কোম্পানির জ্ঞান ও ফাইল অনুসন্ধানের জন্য ব্যবহারকারীর নিজস্ব নথি ব্যবহার করুন।

### স্কিল বনাম টুল বনাম MCP

| | টুল বা MCP সার্ভার ([পাঠ ৬](../lesson-6-toolbox/README.md)) | স্কিল (এই পাঠ, প্রিভিউ) |
|---|---|---|
| এটি কী | একটি কল করা যায় এমন এন্ডপয়েন্ট, যা *করে* কোনো কাজ | একটি ফোল্ডার, যার মধ্যে আছে `SKILL.md` যা মডেলকে বলে *কীভাবে* কোনো কাজ করতে হয় |
| সংস্করণ নিয়ন্ত্রণ | টুলবক্সের সংস্করণ | অপরিবর্তনীয় স্কিল সংস্করণ, সঙ্গে পরিবর্তনযোগ্য ডিফল্ট |
| কোড চালায় | হ্যাঁ, সার্ভারে | না, এটি নির্দেশনা (সঙ্গে ঐচ্ছিক রেফারেন্স ফাইল) |

Microsoft Copilot হারনেস ব্যবহার করা প্রম্পট এজেন্টে একটি স্কিল নির্দিষ্ট সংস্করণে পিন করা যায় (প্রিভিউ), যুক্ত করা যায়
টুলবক্সে, অথবা এজেন্ট প্রজেক্টে ডাউনলোড করা যায়।

## ২. মেমরি

### এম্বেডিং ডিপ্লয়মেন্ট তৈরি করুন

একটি মেমরি স্টোরের জন্য এম্বেডিং ডিপ্লয়মেন্ট প্রয়োজন। আপনার Foundry অ্যাকাউন্টে একটি তৈরি করুন (ডিপ্লয়মেন্টগুলো থাকে
অ্যাকাউন্টে, সাবস্ক্রিপশনে নয়)। এই পাঠের জন্য ধারণক্ষমতা ১ যথেষ্ট। যদি `Standard` পাওয়া না যায়
আপনার অঞ্চলে, ব্যবহার করুন `GlobalStandard`.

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

### পরিবেশ সেট করুন

কপি করুন `.env.example`, মান পূরণ করে এক্সপোর্ট করুন। একটি সেশনের উদাহরণ:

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

### স্টোর ও এজেন্ট তৈরি করে ডেমো চালান

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` মেমরি স্টোর তৈরি করে (`MemoryStoreDefaultDefinition` আপনার চ্যাট ও এম্বেডিং মডেল দিয়ে,
ব্যবহারকারীর প্রোফাইল ও চ্যাটের সারাংশ সক্রিয় করে) এবং একটি প্রম্পট এজেন্ট, যার সঙ্গে `MemorySearchPreviewTool`। টুলের
পরিধি হলো `{{$userId}}`, যা Foundry প্রতিটি কলে আপনার পাঠানো `x-memory-user-id` হেডার থেকে পূরণ করে।

`demo` তিনটি কথোপকথন চালায়:

1. অ্যালিস বলে যে সে নিরামিষভোজী, ডার্ক রোস্ট কফি পছন্দ করে এবং Python-এ কাজ করে।
2. স্ক্রিপ্ট অপেক্ষা করে **একবার** (ডিফল্ট ৭০ সেকেন্ড) কারণ নিষ্কাশন অ্যাসিঙ্ক্রোনাস এবং
   `update_delay`.
3. দিয়ে ডিবাউন্স করা হয়। অ্যালিসের জন্য একেবারে নতুন কথোপকথনে কী অর্ডার করতে হবে জিজ্ঞেস করা হয়। এজেন্ট তার তথ্য মনে করতে পারে।
4. ববের জন্য নতুন কথোপকথনে একই প্রশ্ন করা হয়। এজেন্ট তার সম্পর্কে কিছুই জানে না।

পর্যবেক্ষিত আউটপুট (সংক্ষিপ্ত করা হয়েছে):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ব্যবহারকারীর মেমরি পরিদর্শন ও মুছে ফেলুন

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

পাঁচটি আইটেমে ছিল প্রোফাইলের তথ্য, একটি চ্যাট সারাংশ এবং দুটি *কার্যপ্রণালিগত* আইটেম (শেখা
নির্দেশনা)। কার্যপ্রণালিগত মেমরি ডিফল্টভাবে চালু থাকে, তাই আপনার টাইপ করা তথ্যের চেয়ে বেশি কিছু থাকার আশা করুন।

### গোপনীয়তা ও নিরাপত্তা

- মেমরি স্টোরে ব্যক্তিগত তথ্য থাকে। ব্যবহারকারীদের জানান কী রাখা হয় এবং তা মুছে ফেলার উপায় দিন
  (`delete_scope` প্রতি ব্যবহারকারীর জন্য; স্টোর মুছে ফেলা অপরিবর্তনীয়).
- ব্যবহার করুন `user_profile_details` সংবেদনশীল তথ্য বাদ দিতে, এবং `default_ttl_seconds` (তৈরির সময় সেট করা)
  স্বয়ংক্রিয় মেয়াদোত্তীর্ণের জন্য।
- প্রম্পট ইনজেকশনের মাধ্যমে মেমরি বিষাক্ত করা যেতে পারে। Content Safety ব্যবহার করুন এবং প্রতিপক্ষসুলভ পরিস্থিতিতে পরীক্ষা করুন।
- সীমা: প্রতি স্টোরে ১০০টি পরিধি এবং প্রতি পরিধিতে ১০,০০০টি মেমরি। VNet-এর সঙ্গে সমর্থিত নয়।

## ৩. স্কিল

এই ফোল্ডারের দুটি স্কিল সংস্করণ হলো `skills/dev-onboarding/v1` এবং `v2`। সংস্করণ ২-এ একটি
বাধ্যতামূলক নিরাপত্তা-প্রশিক্ষণের ধাপ যোগ হয়েছে। প্রতিটি ফোল্ডারে একটি `SKILL.md` আছে, যার মধ্যে `name` এবং `description` ফ্রন্ট
ম্যাটার (দুটিই উদ্ধৃতিচিহ্নবিহীন; নাম ছোট হাতের অক্ষর, সংখ্যা ও হাইফেন দিয়ে গঠিত, সর্বোচ্চ ৬৪টি অক্ষর).

### azd দিয়ে

কমান্ড গ্রুপটি `azd ai skill` (একবচন)। ফ্রন্ট-ম্যাটারের `name` স্কিলের নামের সঙ্গে হুবহু মিলতে হবে,
তাই ফোল্ডারটির এমন একটি অনুলিপি ব্যবহার করুন, যার `name` আপনার তৈরি করা স্কিলের সঙ্গে মেলে।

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

`update` কখনো বিদ্যমান সংস্করণ পরিবর্তন করে না; পরবর্তী সংস্করণ তৈরি করে। `--set-default-version` সরায়
রোলব্যাকের জন্য ডিফল্ট সংস্করণ।

### SDK দিয়ে

`manage_skill.py` ব্যবহার করে `project.beta.skills`। এটি ফোল্ডারটি জিপ করে (সঙ্গে `SKILL.md` আর্কাইভের
মূল স্থানে), নাম পরীক্ষা করে এবং আপলোড করে।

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

একটি সংস্করণ আপলোড করলে সেটিই ডিফল্ট হয়ে যায়, তাই রোলব্যাক করতে চাইলে চালান `default` ।

### এজেন্টে যুক্ত করে জিজ্ঞেস করুন

যুক্ত করতে Microsoft Copilot হারনেস প্রিভিউ সমর্থনকারী অঞ্চল ও প্রজেক্ট প্রয়োজন (প্রিভিউ)। একটি
সংস্করণ পিন করুন, যাতে ডিফল্ট বদলালে এজেন্টের সংস্করণ না বদলায়:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

উত্তরটি স্কিলের চেকলিস্ট অনুসরণ করেছে, যার মধ্যে সংস্করণ ২-এর নিরাপত্তা ধাপও ছিল। হারনেস এজেন্টগুলো
শুধু তাদের নিজস্ব এজেন্ট এন্ডপয়েন্টের মাধ্যমে পৌঁছানো যায় এবং প্রতিটি কলে একটি কথোপকথন দরকার, যা
`ask` পরিচালনা করে।

## ৪. পরিষ্কার করুন

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API দিয়ে স্কিল এজেন্ট মুছুন (`force`), তারপর এম্বেডিং ডিপ্লয়মেন্ট মুছুন:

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

## সমস্যা সমাধান

| লক্ষণ | সমাধান |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | ব্যবহার করুন `--sku-name GlobalStandard`. |
| অ্যালিসের দ্বিতীয় সেশনে আগের তথ্য মনে পড়ে না | নিষ্কাশন অ্যাসিঙ্ক্রোনাস। এর চেয়ে বেশি অপেক্ষা করুন `MEMORY_UPDATE_DELAY`, অথবা বাড়ান `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` প্রমাণীকরণ ত্রুটির কারণে ব্যর্থ হয় | azd নিজের সাইন-ইন তথ্য রাখে: চালান `azd auth login`। SDK স্ক্রিপ্ট ব্যবহার করে `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ব্যবহার করুন `get_openai_client(agent_name=...)` হিসেবে `manage_skill.py ask` করে। |
| `conversation parameter is required` | আগে একটি কথোপকথন তৈরি করে তার ID দিন। |
| স্কিল আপলোড প্রত্যাখ্যাত | উদ্ধৃতিচিহ্নবিহীন `name` এবং `description`, নাম স্কিলের নামের সমান; সর্বোচ্চ ৫১২টি ফাইল। |

## যা যাচাই করা হয়েছে

**সরাসরি (১০ ডিসেম্বর ২০২৬, অস্থায়ী প্রজেক্ট, North Central US):** এম্বেডিং ডিপ্লয়মেন্ট তৈরি;
মেমরি স্টোর ও এজেন্ট; একজন ব্যবহারকারীর কথোপকথনজুড়ে তথ্য মনে রাখা এবং অন্য ব্যবহারকারীর তথ্য বিচ্ছিন্ন রাখা;
`search_memories`, `delete_scope`, স্টোর ও এজেন্ট মুছে ফেলা; SDK দিয়ে স্কিল তৈরি, দ্বিতীয় সংস্করণ, তালিকা,
সংস্করণ, ডিফল্ট পরিবর্তন, Copilot হারনেস এজেন্টে সংযুক্তি, একটি `ask`, এবং মুছে ফেলা; এম্বেডিং
ডিপ্লয়মেন্ট মুছে ফেলা।

**সরাসরি যাচাই করা হয়নি:** এর `azd ai skill` কমান্ডগুলো (পরীক্ষার
পরিবেশে azd প্রমাণীকরণ ব্যর্থ হয়েছে, তাই শুধু CLI help-এর সঙ্গে অফলাইনে মিলিয়ে দেখা হয়েছে), `azd ai skill download`, এবং
টুলবক্সে স্কিল সংযুক্ত করা।

**অফলাইনে:** `tests/test_memory_and_skills.py` স্কিলের ফ্রন্ট-ম্যাটার ও সংস্করণ, README
কমান্ড এবং নমুনা সহায়কগুলো পরীক্ষা করা হয়েছে, নেটওয়ার্ক ছাড়াই।

## সূত্র

- [Foundry Agent Service-এ মেমরি](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [মেমরি তৈরি ও ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [স্কিল](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot হারনেসের সঙ্গে টুল ও স্কিল ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [মডেল অবসরের সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ফরম্যাট](https://agentskills.io)

## পরবর্তী পদক্ষেপ

ফিরে যান [পাঠ ৫](../lesson-5-hosted-agents-production/README.md) কথোপকথন সংরক্ষণ সম্পর্কে, অথবা
যান [পাঠ ৬](../lesson-6-toolbox/README.md) টুল নিয়ন্ত্রণ ও টুলবক্সে স্কিল যুক্ত করার বিষয়ে।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->