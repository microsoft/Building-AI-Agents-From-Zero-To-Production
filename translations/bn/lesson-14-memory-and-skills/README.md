# পাঠ ১৪: Foundry এজেন্টের দীর্ঘমেয়াদি স্মৃতি ও পুনর্ব্যবহারযোগ্য দক্ষতা (প্রিভিউ)

> **অবস্থা: প্রিভিউ। ১০ ডিসেম্বর ২০২৬-এ Learn যাচাই করা হয়েছে.** স্মৃতি স্টোর, স্মৃতি অনুসন্ধান টুল, Foundry
> দক্ষতা এবং Microsoft Copilot হারনেস—সবই প্রিভিউ বৈশিষ্ট্য। নাম, সীমা ও অঞ্চল
> পরিবর্তিত হতে পারে। দেখুন [Microsoft Azure প্রিভিউর সম্পূরক ব্যবহারের শর্তাবলি](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## আপনি যা শিখবেন

- কীভাবে একটি **স্মৃতি স্টোর** কথোপকথনজুড়ে ব্যবহারকারীর তথ্য ধরে রাখে এবং এর সঙ্গে
  এর কথোপকথন সংরক্ষণের পার্থক্য কী [পাঠ ৫](../lesson-5-hosted-agents-production/README.md).
- কীভাবে প্রতি ব্যবহারকারীর জন্য স্মৃতির পরিধি নির্ধারণ করবেন, স্মৃতি অনুসন্ধান টুল ব্যবহার করে এজেন্টের সঙ্গে যুক্ত করবেন এবং
  ব্যবহারকারীর স্মৃতি মুছে ফেলবেন।
- কীভাবে একটি **দক্ষতা** (সংস্করণযুক্ত `SKILL.md` প্যাকেজ)তৈরি করবেন, সংস্করণ ২ প্রকাশ করবেন এবং একটি নির্দিষ্ট
  সংস্করণ এজেন্টের সঙ্গে যুক্ত করবেন।
- দক্ষতার সঙ্গে [পাঠ ৬](../lesson-6-toolbox/README.md).

## পূর্বশর্ত

| প্রয়োজন | বিস্তারিত |
|------|--------|
| Foundry প্রকল্প | স্মৃতি সমর্থন করে এমন অঞ্চলে Microsoft Foundry প্রকল্প (এবং দক্ষতা সংযুক্তির ধাপের জন্য Copilot হারনেস)। দেখুন [সূত্র](#sources). |
| ভূমিকা | প্রকল্পে Foundry User |
| চ্যাট মডেল | একটি `gpt-5.1` ডিপ্লয়মেন্ট (`FOUNDRY_MODEL`) |
| এমবেডিং মডেল | একই প্রকল্পে একটি এমবেডিং ডিপ্লয়মেন্ট (`MEMORY_EMBEDDING_MODEL`)। Learn-এর উদাহরণে রয়েছে `text-embedding-3-small`। বেছে নেওয়ার আগে মডেল অবসরের সময়সূচি দেখুন। |
| টুল | Python 3.12+, Azure CLI-তে সাইন ইন করা (`az login`), `azd` ১.৪০.২ বা পরবর্তী সংস্করণ, সঙ্গে `azure.ai.skills` ১.০.১ এক্সটেনশন |
| প্যাকেজ | `pip install -r requirements.txt` (ব্যবহার করে `azure-ai-projects` 2.11.0) |
| খরচ | এমবেডিং ডিপ্লয়মেন্ট, মডেল কল এবং স্মৃতি নিষ্কাশনের জন্য বিল করা হয়। সক্ষমতা কম রাখুন এবং শেষে পরিষ্কার করে ফেলুন। |

## ১. ধারণা

### স্মৃতি বনাম কথোপকথনের ইতিহাস

| | কথোপকথন সংরক্ষণ (পাঠ ৫) | স্মৃতি স্টোর (এই পাঠে, প্রিভিউ) | আপনার নিজের সংরক্ষিত ইতিহাস |
|---|---|---|---|
| ধরে রাখে | একটি কথোপকথনের প্রতিটি পালা | পরিশোধিত ব্যবহারকারী-তথ্য, সারাংশ এবং শেখা নির্দেশাবলি | আপনার নকশা অনুযায়ী |
| মেয়াদ | একটি কথোপকথন | কথোপকথনজুড়ে, একটি `scope` | দিয়ে শনাক্ত; মুছে ফেলা পর্যন্ত |
| নিষ্কাশন | কিছুই নয় (পুনরায় চালানো) | চ্যাট মডেল স্বয়ংক্রিয়ভাবে করে, পরে অনুসন্ধানের জন্য এমবেড করা হয় | আপনি লেখেন |
| প্রয়োজন | একটি কথোপকথন আইডি | চ্যাট মডেল, এমবেডিং মডেল, প্রতি ব্যবহারকারীর জন্য একটি পরিধি | একটি ডেটাবেস ও পুনরুদ্ধার কোড |
| মুছে ফেলা | কথোপকথনটি মুছে ফেলুন | `delete_scope` একজন ব্যবহারকারীর জন্য, অথবা স্টোরটি মুছে ফেলুন | আপনার কোড |

এজেন্ট যে তথ্য *শিখেছে* কোনো ব্যক্তি সম্পর্কে, তার জন্য স্মৃতি ব্যবহার করুন। সংকলিত
প্রতিষ্ঠান-জ্ঞান এবং ব্যবহারকারীর নিজস্ব নথির ফাইল অনুসন্ধানের জন্য Foundry IQ বা AI Search ব্যবহার করুন।

### দক্ষতা বনাম টুল বনাম MCP

| | টুল বা MCP সার্ভার ([পাঠ ৬](../lesson-6-toolbox/README.md)) | দক্ষতা (এই পাঠে, প্রিভিউ) |
|---|---|---|
| এটি কী | একটি আহ্বানযোগ্য এন্ডপয়েন্ট, যা *করে* কোনো কাজ | একটি ফোল্ডার, যেখানে রয়েছে `SKILL.md` যা মডেলকে বলে *কীভাবে* কোনো কাজ করতে হয় |
| সংস্করণ নিয়ন্ত্রণ | টুলবক্স সংস্করণ | অপরিবর্তনীয় দক্ষতা সংস্করণ এবং পরিবর্তনযোগ্য ডিফল্ট |
| কোড চালায় | হ্যাঁ, সার্ভারে | না, এটি নির্দেশনা (এবং ঐচ্ছিক রেফারেন্স ফাইল) |

Microsoft Copilot হারনেস ব্যবহার করে এমন প্রম্পট এজেন্টে একটি দক্ষতার নির্দিষ্ট সংস্করণ পিন করা যায় (প্রিভিউ)তে, যুক্ত করা যায়
টুলবক্সে, অথবা এজেন্ট প্রকল্পে ডাউনলোড করা যায়।

## ২. স্মৃতি

### এমবেডিং ডিপ্লয়মেন্ট তৈরি করুন

একটি স্মৃতি স্টোরের জন্য এমবেডিং ডিপ্লয়মেন্ট দরকার। আপনার Foundry অ্যাকাউন্টে একটি তৈরি করুন (ডিপ্লয়মেন্টগুলো থাকে
অ্যাকাউন্টে, সাবস্ক্রিপশনে নয়)। এই পাঠের জন্য সক্ষমতা ১ যথেষ্ট। যদি `Standard` পাওয়া না যায়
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

কপি করুন `.env.example`, প্রয়োজনীয় মান পূরণ করুন এবং এক্সপোর্ট করুন। একটি সেশনের উদাহরণ:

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

`setup` স্মৃতি স্টোর তৈরি করে (`MemoryStoreDefaultDefinition` আপনার চ্যাট ও এমবেডিং মডেল দিয়ে,
ব্যবহারকারী প্রোফাইল ও চ্যাট সারাংশ সক্রিয় করে) এবং একটি প্রম্পট এজেন্ট, যার সঙ্গে রয়েছে `MemorySearchPreviewTool`। টুলটির
পরিধি হলো `{{$userId}}`; Foundry এটি পূরণ করে `x-memory-user-id` প্রতিটি কলে পাঠানো হেডার থেকে।

`demo` তিনটি কথোপকথন চালায়:

1. অ্যালিস বলেন, তিনি নিরামিষভোজী, ডার্ক রোস্ট কফি পছন্দ করেন এবং Python-এ কাজ করেন।
2. স্ক্রিপ্ট অপেক্ষা করে **একবার** (ডিফল্ট ৭০ সেকেন্ড) কারণ নিষ্কাশন অ্যাসিঙ্ক্রোনাস এবং
   `update_delay`.
3. দ্বারা ডিবাউন্স করা হয়। অ্যালিসের জন্য একেবারে নতুন একটি কথোপকথনে কী অর্ডার করবেন জিজ্ঞেস করা হয়। এজেন্ট তার তথ্য মনে করতে পারে।
4. ববের জন্য নতুন একটি কথোপকথনে একই প্রশ্ন করা হয়। এজেন্ট তার সম্পর্কে কিছুই জানে না।

পর্যবেক্ষিত আউটপুট (সংক্ষিপ্ত):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### একজন ব্যবহারকারীর স্মৃতি পরীক্ষা ও মুছে ফেলুন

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

পাঁচটি আইটেমের মধ্যে ছিল প্রোফাইলের তথ্য, একটি চ্যাট সারাংশ এবং দুটি *কার্যপ্রণালিগত* আইটেম (শেখা
নির্দেশাবলি)। কার্যপ্রণালিগত স্মৃতি ডিফল্টভাবে সক্রিয় থাকে, তাই আপনার লেখা তথ্যের বাইরেও আরও কিছু আশা করুন।

### গোপনীয়তা ও নিরাপত্তা

- স্মৃতি স্টোরে ব্যক্তিগত তথ্য থাকে। কী সংরক্ষিত হচ্ছে তা ব্যবহারকারীদের জানান এবং মুছে ফেলার উপায় দিন
  (`delete_scope` প্রতি ব্যবহারকারীর জন্য; স্টোর মুছে ফেলা হলে তা ফিরিয়ে আনা যায় না).
- ব্যবহার করুন `user_profile_details` সংবেদনশীল তথ্য বাদ দিতে, এবং `default_ttl_seconds` (তৈরির সময় নির্ধারণ করুন)
  স্বয়ংক্রিয় মেয়াদ শেষ হওয়ার জন্য।
- প্রম্পট ইনজেকশনের মাধ্যমে স্মৃতিতে বিষ ঢোকানো হতে পারে। Content Safety ব্যবহার করুন এবং প্রতিপক্ষসুলভ ইনপুট দিয়ে পরীক্ষা করুন।
- সীমা: প্রতি স্টোরে ১০০টি স্কোপ এবং প্রতি স্কোপে ১০,০০০টি স্মৃতি। VNet-এর সঙ্গে সমর্থিত নয়।

## ৩. দক্ষতা

এই ফোল্ডারের দক্ষতার দুটি সংস্করণ হলো `skills/dev-onboarding/v1` এবং `v2`। সংস্করণ ২-এ একটি
বাধ্যতামূলক নিরাপত্তা-প্রশিক্ষণের ধাপ যোগ করা হয়েছে। প্রতিটি ফোল্ডারে রয়েছে একটি `SKILL.md` এবং `name` ও `description` ফ্রন্ট
ম্যাটার (দুটিই উদ্ধৃতিচিহ্ন ছাড়া; নামে ছোট হাতের অক্ষর, সংখ্যা ও হাইফেন থাকবে, সর্বোচ্চ ৬৪টি অক্ষর).

### azd দিয়ে

কমান্ড গ্রুপটি `azd ai skill` (একবচন)। ফ্রন্ট-ম্যাটারের `name` মান দক্ষতার নামের সমান হতে হবে,
তাই যে ফোল্ডারটি `name` এর সঙ্গে মেলে, তার একটি কপি ব্যবহার করে দক্ষতা তৈরি করুন।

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

`update` কখনো বিদ্যমান সংস্করণ পরিবর্তন করে না; এটি পরবর্তী সংস্করণ তৈরি করে। `--set-default-version` পরিবর্তন করে
রোলব্যাকের জন্য ডিফল্ট সংস্করণ।

### SDK দিয়ে

`manage_skill.py` ব্যবহার করে `project.beta.skills`। এটি ফোল্ডারটি জিপ করে (সহ `SKILL.md` আর্কাইভের
রুটে), নাম যাচাই করে এবং আপলোড করে।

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

একটি সংস্করণ আপলোড করলে সেটিই ডিফল্টও হয়ে যায়, তাই রোলব্যাক করতে চাইলে চালান `default` ।

### এজেন্টের সঙ্গে যুক্ত করে জিজ্ঞাসা করুন

সংযুক্তির জন্য Microsoft Copilot হারনেস প্রিভিউ সমর্থন করে এমন অঞ্চল ও প্রকল্প দরকার (প্রিভিউ)। একটি
সংস্করণ পিন করুন, যাতে ডিফল্ট পরিবর্তিত হলেও এজেন্টের সংস্করণ না বদলায়:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

উত্তরে দক্ষতার চেকলিস্ট অনুসরণ করা হয়েছে, যার মধ্যে সংস্করণ ২-এর নিরাপত্তা ধাপও ছিল। হারনেস এজেন্টগুলো
শুধু তাদের নিজস্ব এজেন্ট এন্ডপয়েন্টের মাধ্যমে ব্যবহার করা যায় এবং প্রতিটি কলে একটি কথোপকথন দরকার, যা
`ask` পরিচালনা করে।

## ৪. পরিষ্কার করুন

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API দিয়ে দক্ষতা এজেন্ট মুছে ফেলুন (`force`), তারপর এমবেডিং ডিপ্লয়মেন্ট মুছে ফেলুন:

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
| অ্যালিসের দ্বিতীয় সেশনে আগের তথ্য মনে পড়ে না | নিষ্কাশন অ্যাসিঙ্ক্রোনাস। এর চেয়ে বেশি সময় অপেক্ষা করুন `MEMORY_UPDATE_DELAY`, অথবা বাড়িয়ে দিন `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` প্রমাণীকরণ ত্রুটির কারণে ব্যর্থ হয় | azd নিজস্ব সাইন-ইন সংরক্ষণ করে: চালান `azd auth login`। SDK স্ক্রিপ্ট ব্যবহার করে `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ব্যবহার করুন `get_openai_client(agent_name=...)` হিসেবে `manage_skill.py ask` করে। |
| `conversation parameter is required` | আগে একটি কথোপকথন তৈরি করে তার আইডি দিন। |
| দক্ষতা আপলোড প্রত্যাখ্যাত | উদ্ধৃতিচিহ্ন ছাড়া `name` এবং `description`, নামটি দক্ষতার নামের সমান, ফাইলের সংখ্যা সর্বোচ্চ ৫১২। |

## যা যাচাই করা হয়েছে

**সরাসরি (১০ ডিসেম্বর ২০২৬, পরীক্ষার জন্য তৈরি প্রকল্প, North Central US):** এমবেডিং ডিপ্লয়মেন্ট তৈরি করা,
স্মৃতি স্টোর ও এজেন্ট; একজন ব্যবহারকারীর কথোপকথনজুড়ে তথ্য মনে রাখা এবং অন্য ব্যবহারকারীর থেকে বিচ্ছিন্নতা;
`search_memories`, `delete_scope`স্টোর ও এজেন্ট মুছে ফেলা; SDK দিয়ে দক্ষতা তৈরি, দ্বিতীয় সংস্করণ, তালিকা দেখা,
সংস্করণ, ডিফল্ট পরিবর্তন, Copilot হারনেস এজেন্টে যুক্ত করা, একটি `ask`এবং মুছে ফেলা; এমবেডিং
ডিপ্লয়মেন্ট মুছে ফেলা।

**সরাসরি যাচাই করা হয়নি:** পরীক্ষার `azd ai skill` কমান্ডগুলো (পরীক্ষার পরিবেশে azd প্রমাণীকরণ ব্যর্থ হয়েছিল
তাই শুধু CLI সহায়তার সঙ্গে অফলাইনে সেগুলো যাচাই করা হয়েছে), `azd ai skill download`এবং
টুলবক্সে দক্ষতা যুক্ত করা।

**অফলাইনে:** `tests/test_memory_and_skills.py` দক্ষতার ফ্রন্ট-ম্যাটার ও সংস্করণ, README
কমান্ড এবং নমুনা সহায়কগুলো পরীক্ষা করে; নেটওয়ার্ক ব্যবহার ছাড়াই।

## সূত্র

- [Foundry Agent Service-এ স্মৃতি](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [স্মৃতি তৈরি ও ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [দক্ষতা](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot হারনেসের সঙ্গে টুল ও দক্ষতা ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [মডেল অবসরের সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ফরম্যাট](https://agentskills.io)

## পরবর্তী পদক্ষেপ

ফিরে যান [পাঠ ৫-এ](../lesson-5-hosted-agents-production/README.md) কথোপকথন সংরক্ষণের জন্য, অথবা
যান [পাঠ ৬-এ](../lesson-6-toolbox/README.md) টুল পরিচালনা ও টুলবক্সে দক্ষতা যুক্ত করার জন্য।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->