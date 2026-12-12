# পাঠ ৯: Agent Optimizer দিয়ে আপনার এজেন্টকে উন্নত করুন (প্রিভিউ)

পাঠ [পাঠ ৩-এ](../lesson-3-agent-evals/README.md) আপনি একটি এজেন্টের পরিমাপ করেছিলেন। এখন আপনি Microsoft-কে
Foundry-কে **আপনার হয়ে এটি উন্নত করতে দিচ্ছেন**. এই **এজেন্ট অপ্টিমাইজার** একটি ছোট পরীক্ষাসেটের বিপরীতে আপনার এজেন্ট চালায়,
উত্তরগুলোর স্কোর করে, আরও ভালো কনফিগারেশনের প্রস্তাব দেয়, সেগুলোরও স্কোর করে এবং কোনটি জিতেছে তা জানায়।
আপনি বিজয়ীটিকে পর্যালোচনা করে প্রয়োগ করেন এবং পুনরায় ডেপ্লয় করেন।

> **প্রিভিউ.** এজেন্ট অপ্টিমাইজার এবং `azd ai agent optimize` কমান্ডটি **প্রিভিউতে**
> (Microsoft Learn ১০ ডিসেম্বর ২০২৬ তারিখে যাচাই করেছে)। আপনার ক্ষেত্রে এর মানে: কমান্ড, ফ্ল্যাগ এবং আউটপুট
> রিলিজভেদে পরিবর্তিত হতে পারে,
> [Microsoft Azure প্রিভিউগুলোর সম্পূরক ব্যবহারের শর্তাবলি](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> প্রযোজ্য হবে, এবং এটি ব্যবহারের জন্য আপনার সাবস্ক্রিপশনকে অনুমোদিত তালিকায় রাখতে হতে পারে (Learn-এ HTTP 400 ত্রুটিকে
> `optimize` "সাবস্ক্রিপশন অনুমোদিত তালিকায় নেই" হিসেবে দেখানো হয়েছে)। আপনার টুলের সংস্করণ নির্দিষ্ট করে রাখুন এবং কোনো ফ্ল্যাগের ওপর নির্ভর করার আগে আবার পড়ুন
> `azd ai agent optimize --help` । প্রতিটি রান **আপনার মডেলগুলোকে কল করে এবং আপনার
> এজেন্টকেও**, তাই এতে খরচ হয়।

> **এই রিপোজিটরিতে কী যাচাই করা হয়েছে.** ১০ ডিসেম্বর ২০২৬ তারিখে লাইভ রান করা হয়েছে `azd` 1.40.2 এবং
> `azure.ai.agents` 1.3.1 দিয়ে: init, deploy, invoke, `optimize` (সরাসরি ফ্ল্যাগ, `gpt-5.1` উভয়
> মডেলের জন্য, ২টি প্রার্থী), `status`, `status --candidate`, `list`, `download`, `apply`,
> বিজয়ীকে পুনরায় ডেপ্লয় ও invoke করা, এবং পরিষ্কার করার কমান্ডগুলো (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **লাইভে যাচাই করা হয়নি:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, এবং `cancel` চলমান একটি জবে
> (শেষ হয়ে যাওয়া জবে cancel করলে ত্রুটি ফেরত আসে)। অফলাইন পরীক্ষা কমান্ড, ফ্ল্যাগ এবং নমুনা ফাইলগুলো যাচাই করে।

## শেখার লক্ষ্য

এই পাঠের শেষে আপনি পারবেন:

- এজেন্ট অপ্টিমাইজার কী পরিবর্তন করে তা ব্যাখ্যা করতে (নির্দেশনা, টুলের বিবরণ, মডেল) এবং কী
  কখনোই পরিবর্তন করে না (আপনার কোড, টুলের লজিক, প্যারামিটারের ধরন).
- একটি হোস্টেড এজেন্টকে **অপ্টিমাইজারের জন্য প্রস্তুত** করতে `load_config()` এবং একটি `.agent_configs/baseline/` ফোল্ডার দিয়ে
- কাজ-স্তরের মানদণ্ডসহ একটি ছোট মূল্যায়ন ডেটাসেট লিখে পুরো প্রক্রিয়াটি চালাতে: বেসলাইন, ডেটাসেট,
  মূল্যায়নকারী, লক্ষ্য, প্রার্থী, অবস্থা, প্রয়োগ বা ডেপ্লয়, ডাউনলোড, বাতিল এবং তালিকাভুক্ত করা।
- ফলাফলের টেবিল পড়ে স্কোরের উন্নতি সত্যিকারের কি না তা নির্ধারণ করতে।
- এর মধ্যে বেছে নিতে **অপ্টিমাইজ করা,**, **নিজে নির্দেশনা সম্পাদনা করা** এবং **পাঠ ৩-এর মূল্যায়ন চালানো**.

---

## পূর্বশর্ত

1. [পাঠ ৩](../lesson-3-agent-evals/README.md) (মূল্যায়ন) এবং
   [পাঠ ৪](../lesson-4-agentdeployment/README.md) (আপনি সোর্স থেকে একটি হোস্টেড এজেন্ট ডেপ্লয় করেছিলেন).
2. এমন একটি অঞ্চলে Microsoft Foundry প্রজেক্ট, যেখানে
   [হোস্টেড এজেন্ট উপলভ্য](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   নরওয়ে ইস্ট ছাড়া, হোস্টেড এজেন্ট যেখানে উপলভ্য, সেখানেই হোস্টেড-এজেন্ট অপ্টিমাইজেশন উপলভ্য।
3. ভূমিকা: **Foundry User** প্রজেক্টে (ডেপ্লয়, invoke এবং অপ্টিমাইজেশন চালানোর জন্য)একটি
   প্রজেক্ট বা মডেল ডেপ্লয়মেন্ট তৈরি করতে আরও (Owner, অথবা ভূমিকা-বরাদ্দের ভূমিকার সঙ্গে Contributor).
4. প্রজেক্টে একটি **`gpt-5.1` ডেপ্লয়মেন্ট** প্রয়োজন। এই পাঠে এটি এজেন্টের জন্য ব্যবহৃত হয়েছে, *মূল্যায়ন মডেল*
   (উত্তরের স্কোর করে) এবং *অপ্টিমাইজেশন মডেল* (প্রার্থী তৈরি করে)। `gpt-5.1` তিনটির জন্যই ব্যবহার করুন।
   কোনো মডেলকে কেন্দ্র করে পরিকল্পনা করার আগে [মডেল অবসরের সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   পরীক্ষা করুন।
5. টুল: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** এবং
   **`azure.ai.agents` 1.3.1** এক্সটেনশন (`azd extension install azure.ai.agents`), Python 3.12 বা পরবর্তী সংস্করণ।
6. **খরচ.** ৮টি কাজ, ১ জন মূল্যায়নকারী এবং ২ জন প্রার্থীসহ একটি রান এজেন্টকে মূল্যায়ন করে
   (১টি বেসলাইন + ২টি প্রার্থী) × ৮টি সারি দিয়ে, এবং বিচারক প্রতিটি উত্তরের স্কোর করে। Learn-এর আনুমানিক খরচের সূত্র
   এখানে আছে: [এজেন্ট অপ্টিমাইজারের খরচ ও টোকেন ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   আনুমানিক হিসাব বা পোর্টালের প্রদর্শিত অঙ্ক—কোনোটিই খরচের সীমা নয়। আপনার তৈরি করা জিনিস মুছে ফেলুন (দেখুন
   [পরিষ্কার করা](#clean-up)).

> **আগে নিরাপত্তা.** একটি রান চলাকালে অপ্টিমাইজার **আপনার এজেন্টের টুলগুলো সত্যিকারের কাজে ব্যবহার করে**, এজেন্টের
> অনুমতি নিয়ে। এমন কোনো এজেন্ট কখনো অপ্টিমাইজ করবেন না, যার টুল বাস্তব
> সিস্টেমে কোনো কিছু লেখে, পাঠায় বা মুছে ফেলে। এই পাঠের টুলগুলো শুধু কাল্পনিক, মেমরিতে থাকা ডেটা পড়ে।

---

## ১. অপ্টিমাইজার কী করে (এবং কী করে না)

আপনি অপ্টিমাইজারকে দেন একটি **বেসলাইন** (অর্থাৎ আপনার এজেন্ট বর্তমানে যে কনফিগারেশন লোড করে), একটি **ডেটাসেট**
(যাচাইসহ কাজ), **মূল্যায়নকারী** (কীভাবে স্কোর করতে হবে) এবং একটি **লক্ষ্য**. এরপর এটি পুনরাবৃত্তি করে:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| এটি পরিবর্তন করে | এটি পরিবর্তন করে না |
| --- | --- |
| **নির্দেশনা** (`instructions.md`) | আপনার Python কোড, ফ্রেমওয়ার্ক বা হোস্টিং অ্যাডাপ্টার |
| **টুলের বিবরণ** এবং প্যারামিটারের বিবরণ (`tools.json`) | টুলের লজিক, প্যারামিটারের ধরন, ডিফল্ট এবং আবশ্যক ফিল্ড |
| **স্কিল** (একটি `skills/` ফোল্ডার; শুধু হোস্টেড এজেন্টের জন্য, এই পাঠে ব্যবহৃত হয় না) | আপনার ডেটা, জ্ঞানের উৎস বা অবকাঠামো |
| **মডেল** (শুধু তখনই, যদি আপনি খোঁজার জন্য তাকে অন্য ডেপ্লয়মেন্ট দেন `--target-model`) | ডেটাসেট এবং মূল্যায়নকারী |

আপনার এজেন্ট কল করে `load_config()` শুরুতে। কোনো রান সক্রিয় না থাকলে এটি বেসলাইন ফেরত দেয়;
রান চলাকালে সার্ভিস *একই কোডকে* একজন প্রার্থীর জন্য ব্যবহার করে, তাই কোনো প্রার্থী পরীক্ষা করতে আপনাকে কোড সম্পাদনা করতে হয় না।

### কোন ধরনের এজেন্ট?

Learn-এর পর্যালোচনায় বলা হয়েছে, **প্রম্পট এজেন্ট** Foundry পোর্টাল থেকে অপ্টিমাইজ করা হয় (— **Optimize**
ট্যাব দিয়ে—) আর **হোস্টেড এজেন্ট** Azure Developer CLI থেকে। এই পাঠে CLI ব্যবহার করা হয়েছে, তাই লক্ষ্য হলো
একটি ছোট **হোস্টেড এজেন্ট**. প্রম্পট এজেন্টের কোড পরিবর্তনের দরকার হয় না, আর জমা দেওয়ার আগে পোর্টালে আনুমানিক খরচ দেখা যায়
তাই পরে কোনো প্রম্পট এজেন্টের জন্য পোর্টালটি চেষ্টা করার এটি ভালো কারণ
([দ্রুত শুরু: একটি প্রম্পট এজেন্ট অপ্টিমাইজ করুন](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### অপ্টিমাইজ, হাতে সম্পাদনা, নাকি মূল্যায়ন?

| পরিস্থিতি | ব্যবহার করুন |
| --- | --- |
| এজেন্টটি ভালো কি না, তা এখনো জানেন না | আগে একটি [পাঠ ৩-এর](../lesson-3-agent-evals/README.md) মূল্যায়ন করুন। নির্ভরযোগ্য বেসলাইন ছাড়া অপ্টিমাইজ করলে অর্থের অপচয় হয়। |
| একটি স্পষ্ট ত্রুটি (ভুল ভঙ্গি, একটি নিয়ম অনুপস্থিত) | নিজে নির্দেশনা সম্পাদনা করুন। এটি দ্রুত এবং বিনামূল্যে। |
| বিভিন্ন কাজে অনেক ছোটখাটো দুর্বলতা, অথবা আপনি একাধিক পুনর্লিখন ও মডেল ন্যায্যভাবে পরীক্ষা করতে চান | অপ্টিমাইজার: এটি প্রতিটি প্রার্থীকে একই ডেটাসেটে পরীক্ষা করে। |
| দুর্বলতা টুলের কোড, ডেটা বা পুনরুদ্ধার প্রক্রিয়ায় | কোড বা ডেটা ঠিক করুন। অপ্টিমাইজার শুধু মডেল যা পড়ে তা পরিবর্তন করে। |
| এজেন্ট ইতিমধ্যেই প্রায় সর্বোচ্চ স্কোর করছে | উন্নতির কিছু নেই: Learn 0.03-এর কম উন্নতিকে "নয়েজ" বলে। |

---

## ২. নমুনা: ইচ্ছাকৃতভাবে দুর্বল একটি অনবোর্ডিং এজেন্ট

`onboarding-agent/` একটি কাল্পনিক কোম্পানির জন্য ছোট হোস্টেড এজেন্ট (Contoso)। এতে তিনটি
শুধু-পঠনযোগ্য টুল রয়েছে (সহকর্মী খোঁজা, শেখার পথ খোঁজা, চেকলিস্ট পাওয়া)। এর বেসলাইন দুর্বল
তাই অপ্টিমাইজারের ঠিক করার মতো কিছু আছে:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` সম্পূর্ণ ইন্টিগ্রেশনটি হলো:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

বেসলাইনের নির্দেশনায় "দশটি শব্দ বা তার কম" বলা আছে বলে, এজেন্টটি চেকলিস্ট দিতে পারে না বা
কার্যকর কোড ফেরত দিতে পারে না, তাই প্রতিটি কাজের `ground_truth` বিপরীতে সম্পূর্ণতার স্কোর কম। অপ্টিমাইজার এই ঘাটতিই পূরণ করে।

### ডেটাসেট

একটি ডেটাসেট হলো **JSONL**: প্রতি লাইনে একটি কাজ, যার একটি অনন্য `name`, একটি `query`, এবং ঐচ্ছিক কাজ-স্তরের
`criteria` (প্রতিটি একটি `name` সহ, পাশাপাশি নির্দিষ্ট ও পরীক্ষাযোগ্য `instruction`)। আপনার বেছে নেওয়া মূল্যায়নকারীরা প্রতিটি
কাজে চলে; মানদণ্ডগুলো প্রতিটি কাজের জন্য অতিরিক্ত যাচাই যোগ করে।

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

শেখার সময় এটিকে ৩–১০টি কাজে সীমাবদ্ধ রাখুন। প্রান্তিক পরিস্থিতি রাখুন (যেমন অজানা বিষয়, সীমার বাইরের
অনুরোধ)—কারণ দুর্বল নির্দেশনা সেখানেই ব্যর্থ হয়।

---

## ৩. হাতে-কলমে কাজ

সবকিছু চালান `lesson-9-agent-optimizer`থেকে। একটি **নতুন, অনন্য এজেন্ট নাম**. Foundry এজেন্টগুলো
একটি প্রজেক্টের মধ্যে নামের ভিত্তিতে অনন্য, তাই একই নাম আবার ব্যবহার করলে সেই এজেন্টের নতুন সংস্করণ তৈরি হয়।

### ধাপ ১। azd প্রজেক্ট তৈরি করুন এবং বেসলাইন ডেপ্লয় করুন

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*পর্যবেক্ষণ: বেসলাইন সংক্ষেপে উত্তর দেয়—দশটি শব্দ বা তার কমে.*

> যদি `init` দেখায় যে আপনি সাইন ইন করেননি, অথবা GitHub থেকে টেমপ্লেট ক্লোন করার চেষ্টা করে, তাহলে এটি চালান
> একটি git রিপোজিটরির ভেতরে (এই কোর্সের আপনার ক্লোন) এবং আবার চেষ্টা করুন; `--debug` ব্যবহার করলে আমাদের ক্ষেত্রে এটি কাজ করেছে
> কিন্তু সাধারণ কলটি করেনি। আমাদের পরিবেশে সাইন-ইন অনিয়মিত ছিল; এটি নথিভুক্ত আচরণ নয়।

### ধাপ ২। অপ্টিমাইজার চালান

সবচেয়ে সহজ পদ্ধতিতে ডেটাসেট এবং মূল্যায়নকারীগুলো সরাসরি দেওয়া হয়। `builtin.task_adherence` বিচার করে
এজেন্টকে যা বলা হয়েছিল, সে তা করেছে কি না; `builtin.response_completeness` প্রতিটি উত্তরকে
সারির `ground_truth`সঙ্গে তুলনা করে, যা অতিরিক্ত সংক্ষিপ্ত বেসলাইনের সমস্যা প্রকাশ করে।

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| ফ্ল্যাগ | অর্থ |
| --- | --- |
| `--dataset` | স্থানীয় JSONL ফাইল, অথবা নিবন্ধিত ডেটাসেট হিসেবে `name:version`. |
| `--evaluator` | অন্তর্নির্মিত বা কাস্টম মূল্যায়নকারী। আরও যোগ করতে ফ্ল্যাগটি পুনরাবৃত্তি করুন। |
| `--eval-model` | যে মডেল **স্কোর করে** উত্তরগুলোকে। |
| `--optimize-model` | যে মডেল **তৈরি করে** প্রার্থীদের (`gpt-5.1` এই কোর্সে)আবশ্যক। |
| `--goal` | `improve_quality` (ডিফল্ট) অথবা `reduce_cost`. |
| `--max-candidates` | তৈরি করার জন্য প্রার্থীর সংখ্যা। Learn অনুযায়ী, ২টি প্রার্থী তৈরি করতে প্রায় ৫–১০ মিনিট লাগে; ডিফল্ট ৫। |
| `--target-model` | পরিবেশনকারী মডেল হিসেবে খোঁজার জন্য অন্য ডেপ্লয়মেন্ট। এটি `--goal reduce_cost`-এর সঙ্গে ব্যবহার করুন। এজেন্টের বর্তমান মডেলের সমান কোনো মডেল বাদ দেওয়া হয়। |
| `--no-wait` | অপারেশন আইডি ফেরত দিয়ে অপেক্ষা না করেই জমা দিন। |

> `azd` 1.40.2 সংস্করণে `azure.ai.agents` 1.3.1 **পুরোনো agent প্রত্যাখ্যান করে `eval.yaml`**. আপনার
> পুরোনো নোটে এটি উল্লেখ থাকলে, একটি মূল্যায়ন তৈরি করুন `azd ai eval init` (দেখুন
> [একটি মূল্যায়ন ডেটাসেট ও মূল্যায়নকারী তৈরি করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> এবং `--eval <name>`পাস করুন, অথবা `--config` অপ্টিমাইজেশন অনুরোধের ফাইলসহ ব্যবহার করুন।

### ধাপ ৩। রানটি পর্যবেক্ষণ করুন

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

৮টি কাজের ওপর ২ জন প্রার্থীর একটি রান করতে আনুমানিক ৮–১৬ মিনিট লাগে। যাচাই শেষ হওয়ার আগে অনুসন্ধান থেমে গেলে কোনো প্রার্থী `-`
অবস্থায় দেখা যেতে পারে; তবু রানটি সফল হয়।

### ধাপ ৪। একজন প্রার্থী পর্যালোচনা করুন

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### ধাপ ৫। বিজয়ী প্রয়োগ করুন, পরিবর্তনগুলো পর্যালোচনা করুন, আবার ডেপ্লয় করুন

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` প্রার্থীকে লেখে `.agent_configs/<candidate-id>/` এবং `azd deploy` সেটি ডেপ্লয় করে।
`azd ai agent optimize deploy --candidate <candidate-id>` এর মাধ্যমে সরাসরি
API ব্যবহার করে সংস্করণ তৈরি হয়, আপনার ফাইল স্পর্শ না করেই। Learn সুপারিশ করে `apply` তারপর `deploy` দ্রুত
পরীক্ষার বাইরে অন্য কিছুর জন্য, কারণ তখন পরিবর্তনটি পর্যালোচনা করা যায় এবং সোর্স কন্ট্রোলে থাকে।

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### ধাপ ৬। বেসলাইন ও অপ্টিমাইজ করা সংস্করণের তুলনা করুন

আবার একই প্রশ্ন invoke করুন এবং ধাপ ১-এর সঙ্গে তুলনা করুন।

### ধাপ ৭। রানগুলো পরিচালনা করুন

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` শুধু কোনো জব সারিতে থাকা অবস্থায় বা চলমান থাকলে কাজ করে। `download` একটি ফাইল আনে, যেখানে কোনো প্রার্থী
ঘোষণা করে (যেমন ট্রেস-অ্যানালাইসিস রিপোর্ট); পাথগুলো সংগ্রহ করুন
`status <operation-id> --candidate <candidate-id> --output json`.

---

## ৪. ফলাফল পড়ুন

যাচাইয়ের সময়কার বাস্তব রান (৮টি কাজ, ২ জন মূল্যায়নকারী, `--max-candidates 2`প্রায় ১৬ মিনিট):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

যেভাবে পড়বেন:

- স্কোরটি 0.0 থেকে 1.0-এর মধ্যে একটি সমন্বিত মান। Learn 0.03-এর কম উন্নতিকে সামান্য ওঠানামা হিসেবে ধরে। এই উন্নতিটি
  (+0.28) বেশ বড়, তবে এটি মাত্র **৮টি কাজের**, ওপর ভিত্তি করে, তাই এটিকে প্রমাণ নয়, বরং একটি ইঙ্গিত হিসেবে ধরুন।
- **প্রতি কাজের খরচ** গুরুত্বপূর্ণ। বিজয়ীটির প্রতি কাজের খরচ বেসলাইনের তুলনায় প্রায় 2.7 গুণ বেশি।
- **ডেপ্লয় করার আগে ডিফটি পর্যালোচনা করুন.** বিজয়ী নির্দেশনাগুলো এক লাইন থেকে বেড়ে প্রায় 66 লাইনে পৌঁছেছে
  এবং ডেটাসেট থেকে নেওয়া নাম ও উত্তর উদ্ধৃত করেছে। এটি **আপনার টেস্ট সেটের সঙ্গে অতিরিক্ত মানিয়ে নেওয়া**.
  প্রয়োগ করা এজেন্টকে এমন কাজ দিয়ে আবার পরীক্ষা করুন, যা অপ্টিমাইজার আগে দেখেনি (একটি সংরক্ষিত ফাইল, অথবা Lesson 3-এর
  মূল্যায়ন) ডেপ্লয় করার আগে।
- প্রতিটি প্রার্থীর স্কোর বেসলাইনের চেয়ে কম হলে ডেপ্লয় করবেন না। এটিও একটি বৈধ ফলাফল।
- বেসলাইনের স্কোর আগে থেকেই 1.0 হলে কাজটি আগেভাগেই থেমে যায় (“সব প্রার্থীই ইতিমধ্যে অর্জন করেছে
  নিখুঁত স্কোর”)। দুটি যাচাইকরণ রানেই এটি দেখা গেছে: এমন একটি বেসলাইন, যা ইতিমধ্যে বিচারকের শর্ত পূরণ করে,
  অপ্টিমাইজারের উন্নতি করার মতো কিছু রাখে না; তাই ডেটাসেটকে আরও কঠিন করুন, অথবা অপ্টিমাইজ করা বাদ দিন।

যাচাইকরণ থেকে পাওয়া ব্যবহারিক পর্যবেক্ষণ:

- `builtin.task_adherence` একা একটি সংক্ষিপ্ত বেসলাইনকে 1.0 স্কোর দিয়েছে, কারণ এজেন্ট তার
  নিজের নির্দেশনাই মেনেছিল। যোগ করলে `builtin.response_completeness` এর সঙ্গে একটি `ground_truth` প্রতি সারিতে, দুর্বলতাটি
  প্রকাশ পেয়েছিল। আপনি যে বিষয়টি উন্নত করতে চান, সেটিই পরিমাপ করে এমন মূল্যায়ক বেছে নিন।
- ডাউনলোড করা প্রতি-কাজের ফলাফলে বিচারকের যুক্তিতে কাজ-স্তরের
  `criteria`উল্লেখ ছিল না, তাই শুধু সেগুলোর ওপর নির্ভর করবেন না; ব্যবহার করুন `ground_truth` এবং মূল্যায়ক।
- একটি রানে শুধু-টুল ব্যবহার করা প্রার্থীর স্কোর বেসলাইনের চেয়ে কম ছিল। প্রার্থীদের ফল খারাপও হতে পারে।
- `apply` লেখে `.agent_configs/<candidate>/`একটি ব্যাকআপ ফোল্ডার `baseline_opt_<job>` তৈরি করে
  `OPTIMIZATION_CANDIDATE_ID` সার্ভিসের অধীনে `env` এ `azure.yaml`যেভাবে
  `load_config()` এরপর প্রার্থীটি বেছে নেয়। `azd deploy <service-name>`.
- CLI নতুন করে লেখে `metadata.yaml` কী ব্যবহার করে `tool_file` ((একবচন)।).
- `azd ai agent init` আপনার প্রজেক্টের এন্ডপয়েন্ট লিখেছে `azure.yaml`-এ; সেই ফাইলটি সোর্স কন্ট্রোলে রাখবেন না।

---

## পরিষ্কার করা

অপ্টিমাইজারের রানগুলো আপনার প্রজেক্টে রিসোর্স রেখে যায়। কাজ শেষ হলে সেগুলো মুছে ফেলুন:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

azd প্রজেক্ট ফোল্ডার থেকে এটি চালান। `<service-name>` হলো এর অধীনে থাকা কী `services:` -এ `azure.yaml`,
যা ডেপ্লয় করা এজেন্টের থেকে ভিন্ন হতে পারে `name:`। azd এমন এজেন্টের নাম গ্রহণ করে না, যা একই সঙ্গে
সার্ভিসের নাম নয়। `--force` এজেন্টকে একবার চালানোর পর এটি রেখে দিন: এটি না থাকলে সার্ভিস
HTTP 409 ফেরত দিতে পারে, কারণ সেশনগুলো মুছে ফেলায় বাধা দেয়।

এজেন্টই একমাত্র তৈরি হওয়া জিনিস নয়। প্রতিটি কাজ আরও একটি **মূল্যায়ন**
(`agent_optimization_eval_...`)নিবন্ধন করে, একটি `opt-inline-...` **ডেটাসেট**, এবং একটি `eval-data-<timestamp>`
প্রতিটি মূল্যায়ন রানের জন্য ডেটাসেট। এই পাঠের যাচাইকরণে, তিনটি কাজ রেখে গেছে 3টি মূল্যায়ন এবং
43টি ডেটাসেট (40টি মূল্যায়ন রান)। মূল্যায়নের কমান্ডগুলো আসে `azure.ai.evaluations`
এক্সটেনশন থেকে, আর ডেটাসেটের কমান্ডগুলো আলাদা `azure.ai.dataset` এক্সটেনশন থেকে। দুটিই
**বিটা**, এবং `microsoft.foundry` প্যাকেজে কোনোটিই অন্তর্ভুক্ত নেই। এগুলো ইনস্টল করুন, তারপর
azd প্রজেক্ট ফোল্ডার থেকে অবশিষ্টগুলো মুছে ফেলুন:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

কোনো মূল্যায়ন মুছে ফেললে তার রানগুলো মুছে যায়, কিন্তু ডেটাসেটগুলো থাকে; তাই দুটোই মুছুন। `eval-data-`
প্রিফিক্সটি সেই ডেটাসেটগুলোর ক্ষেত্রেও ব্যবহৃত হয়, যেগুলো অন্য `azd ai eval` ওয়ার্কফ্লো রেখে যায়, যেমন
[Lesson 13](../lesson-13-agent-cicd/README.md)-এ; তাই প্রিফিক্স দিয়ে মুছে ফেলার আগে ডেটাসেট খুলে তার সারি ও তৈরির
সময় দেখে নিন। 1.3.1-এ কোনো `optimize delete` কমান্ড নেই, তাই কাজগুলো
`optimize list` ইতিহাসে থেকে যায়।

---

## সমস্যা সমাধান

| লক্ষণ | সম্ভাব্য কারণ | সমাধান |
| --- | --- | --- |
| `optimize` HTTP 400 ফেরত দেয় | প্রিভিউয়ের জন্য সাবস্ক্রিপশন অনুমোদিত নয় | অ্যাক্সেসের জন্য আপনার Microsoft প্রতিনিধির সঙ্গে যোগাযোগ করুন (Learn). |
| `legacy optimization/eval configuration is not supported` | একটি লিগ্যাসি এজেন্ট `eval.yaml` অথবা এমন একটি `--config` ফাইল, যাতে শীর্ষ-স্তরের `agent` কী আছে | ফ্ল্যাগ ব্যবহার করুন, `--eval`অথবা বর্তমান অপ্টিমাইজেশন অনুরোধের ফাইল ব্যবহার করুন। |
| `a dataset is required` / `at least one evaluator is required` | অনুপস্থিত `--dataset` অথবা `--evaluator` | দুটিই পাস করুন। |
| `optimization_model ... required` | নেই `--optimize-model` | ডেপ্লয় করা একটি `gpt-5.1` মডেল পাস করুন। |
| স্টার্টআপের সময় কোনো কনফিগারেশন পাওয়া যায়নি | `.agent_configs/baseline` ডেপ্লয় করা হয়নি | ফোল্ডারটি পাশাপাশি রাখুন `main.py` এবং এর বাইরে রাখুন `.agentignore`. |
| কাজ আটকে আছে | সার্ভিসে সমস্যা | `azd ai agent optimize cancel <operation-id>` এবং আবার চেষ্টা করুন। |
| HTTP 429 | শেয়ার করা মডেলের কোটা | অপেক্ষা করে আবার চেষ্টা করুন; কম সারি ও প্রার্থী ব্যবহার করুন। |

---

## সূত্র

- [এজেন্ট অপ্টিমাইজার কী?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [আপনার এজেন্টকে অপ্টিমাইজেশনের জন্য প্রস্তুত করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [এজেন্টের নির্দেশনা, দক্ষতা, টুল ও মডেল অপ্টিমাইজ করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [একটি মূল্যায়ন ডেটাসেট ও মূল্যায়ক তৈরি করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [এজেন্ট অপ্টিমাইজারের খরচ ও টোকেন ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [দ্রুত শুরু: হোস্ট করা এজেন্ট অপ্টিমাইজ করুন](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## পরবর্তী পদক্ষেপ

- ফিরে যান [পাঠ 3: এজেন্ট মূল্যায়ন](../lesson-3-agent-evals/README.md) আরও শক্তিশালী মূল্যায়ক তৈরি করতে।
- এগিয়ে যান [পাঠ 12: প্রোডাকশন মনিটরিং](../lesson-12-production-monitoring/README.md) প্রোডাকশনে অপ্টিমাইজ করা এজেন্টের কার্যক্রম পর্যবেক্ষণ করতে।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->