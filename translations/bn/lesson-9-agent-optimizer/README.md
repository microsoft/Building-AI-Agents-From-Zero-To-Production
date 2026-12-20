# পাঠ ৯: Agent Optimizer দিয়ে আপনার এজেন্ট অপ্টিমাইজ করুন (প্রিভিউ)

এ [পাঠ ৩](../lesson-3-agent-evals/README.md) আপনি একটি এজেন্ট পরিমাপ করেছেন। এখন Microsoft-কে
Foundry-কে **আপনার জন্য এটিকে উন্নত করতে দিন**. এই **এজেন্ট অপ্টিমাইজার** আপনার এজেন্টকে একটি ছোট পরীক্ষাসেটে চালায়,
উত্তরগুলো স্কোর করে, আরও ভালো কনফিগারেশনের প্রস্তাব দেয়, সেগুলোকেও স্কোর করে এবং কোনটি জিতেছে তা জানায়।
আপনি বিজয়ীটিকে পর্যালোচনা করেন, প্রয়োগ করেন এবং পুনরায় স্থাপন করেন।

> **প্রিভিউ.** এজেন্ট অপ্টিমাইজার এবং `azd ai agent optimize` কমান্ডটি **প্রিভিউতে**
> (Microsoft Learn ১০ ডিসেম্বর ২০২৬-এ যাচাই করেছে)। আপনার জন্য এর অর্থ হলো: কমান্ড, ফ্ল্যাগ ও আউটপুট
> রিলিজের সঙ্গে
> [Microsoft Azure প্রিভিউর সম্পূরক ব্যবহারের শর্তাবলি](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> প্রযোজ্য; এবং আপনার সাবস্ক্রিপশনকে এর জন্য অনুমোদিত করতে হতে পারে (Learn-এ HTTP 400 দেখানো হয়েছে
> `optimize` এটিকে "সাবস্ক্রিপশন অনুমোদিত তালিকায় নেই" হিসেবে)। কোনো ফ্ল্যাগের ওপর নির্ভর করার আগে আপনার টুলের সংস্করণ নির্দিষ্ট করে দিন এবং
> `azd ai agent optimize --help` আবার পড়ুন। প্রতিটি রান **আপনার মডেলগুলোকে কল করে এবং আপনার
> এজেন্টকে**, তাই এতে খরচ হয়।

> **এই রিপোজিটরিতে কী যাচাই করা হয়েছে.** ১০ ডিসেম্বর ২০২৬-এ লাইভ চালানো হয়েছে `azd` 1.40.2 এবং
> `azure.ai.agents` 1.3.1 দিয়ে: init, deploy, invoke, `optimize` (সরাসরি ফ্ল্যাগ, `gpt-5.1` উভয়
> মডেল, ২ জন প্রার্থী), `status`, `status --candidate`, `list`, `download`, `apply`,
> বিজয়ীকে পুনরায় স্থাপন ও invoke করা, এবং পরিষ্কার করার কমান্ড (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **লাইভ যাচাই করা হয়নি:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, এবং `cancel` চলমান একটি কাজের ক্ষেত্রে
> (সম্পন্ন কাজের cancel কমান্ডে ত্রুটি দেখায়)। অফলাইন পরীক্ষায় কমান্ড, ফ্ল্যাগ ও নমুনা ফাইল যাচাই করা হয়।

## শেখার লক্ষ্য

এই পাঠের শেষে আপনি যা করতে পারবেন:

- এজেন্ট অপ্টিমাইজার কী পরিবর্তন করে তা ব্যাখ্যা করতে পারবেন (নির্দেশাবলি, টুলের বিবরণ, মডেল) এবং এটি কী
  কখনোই পরিবর্তন করে না (আপনার কোড, টুলের লজিক, প্যারামিটারের ধরন).
- একটি হোস্টেড এজেন্টকে **অপ্টিমাইজারের জন্য প্রস্তুত** করতে পারবেন `load_config()` এবং একটি `.agent_configs/baseline/` ফোল্ডারসহ।
- কাজ-স্তরের মানদণ্ডসহ একটি ছোট মূল্যায়ন ডেটাসেট লিখে লুপটি চালাতে পারবেন: বেসলাইন, ডেটাসেট,
  মূল্যায়নকারী, লক্ষ্য, প্রার্থী, অবস্থা, প্রয়োগ বা স্থাপন, ডাউনলোড, বাতিল এবং তালিকা।
- ফলাফলের টেবিল পড়ে স্কোরের উন্নতি বাস্তব কি না তা নির্ধারণ করতে পারবেন।
- এর মধ্যে বেছে নিতে পারবেন **অপ্টিমাইজ করা,**, **নিজে নির্দেশাবলি সম্পাদনা করা** এবং **পাঠ ৩-এর মূল্যায়ন চালানো**.

---

## পূর্বশর্ত

1. [পাঠ ৩](../lesson-3-agent-evals/README.md) (মূল্যায়ন) এবং
   [পাঠ ৪](../lesson-4-agentdeployment/README.md) (আপনি সোর্স থেকে একটি হোস্টেড এজেন্ট স্থাপন করেছেন).
2. এমন একটি অঞ্চলে Microsoft Foundry প্রজেক্ট
   [যেখানে হোস্টেড এজেন্ট পাওয়া যায়](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   নরওয়ে ইস্ট ছাড়া, হোস্টেড এজেন্ট যেখানে পাওয়া যায় সেখানেই হোস্টেড-এজেন্ট অপ্টিমাইজেশন পাওয়া যায়।
3. ভূমিকা: **Foundry User** প্রজেক্টে (স্থাপন, invoke এবং অপ্টিমাইজেশন চালানোর জন্য)একটি
   প্রজেক্ট তৈরি করতে বা মডেল স্থাপন করতে আরও বেশি অনুমতি প্রয়োজন (Owner, অথবা ভূমিকা নির্ধারণের অনুমতিসহ Contributor).
4. একটি **`gpt-5.1` ডিপ্লয়মেন্ট** প্রজেক্টে। এই পাঠে এটি এজেন্টের জন্য ব্যবহার করা হয়েছে, *মূল্যায়ন মডেল*
   (উত্তরগুলো স্কোর করে) এবং *অপ্টিমাইজেশন মডেল* (প্রার্থী তৈরি করে)। তিনটির জন্যই `gpt-5.1` ব্যবহার করুন।
   মডেলের [অবসরের সময়সূচি](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   দেখে নিন, যাতে কোনো মডেল ধরে পরিকল্পনা না করেন।
5. টুল: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** এবং
   **`azure.ai.agents` 1.3.1** এক্সটেনশন (`azd extension install azure.ai.agents`), Python 3.12+।
6. **খরচ.** ৮টি কাজ, ১টি মূল্যায়নকারী ও ২ জন প্রার্থীসহ একটি রান এজেন্টকে মূল্যায়ন করে
   (১টি বেসলাইন + ২ জন প্রার্থী) × ৮টি সারি ধরে, এবং বিচারক প্রতিটি উত্তর স্কোর করে। Learn-এর আনুমানিক হিসাবের সূত্র
   আছে [এজেন্ট অপ্টিমাইজারের খরচ ও টোকেন ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   আনুমানিক হিসাব বা পোর্টালের অঙ্ক—কোনোটিই খরচের সীমা নয়। আপনার তৈরি করা জিনিস মুছে ফেলুন (দেখুন
   [পরিষ্কার করুন](#clean-up)).

> **আগে নিরাপত্তা.** একটি রান চলাকালে অপ্টিমাইজার **আপনার এজেন্টের টুলগুলো সত্যিকারের কাজে ব্যবহার করে**, এবং
> এজেন্টের অনুমতি ব্যবহার করে। এমন কোনো এজেন্ট অপ্টিমাইজ করবেন না, যার টুল বাস্তব
> সিস্টেমে কিছু লেখে, পাঠায় বা মুছে দেয়। এই পাঠের টুলগুলো শুধু কাল্পনিক, মেমরিতে থাকা ডেটা পড়ে।

---

## ১. অপ্টিমাইজার কী করে (আর কী করে না)

আপনি অপ্টিমাইজারকে দেন একটি **বেসলাইন** (অর্থাৎ আপনার এজেন্ট বর্তমানে যে কনফিগারেশন লোড করে), একটি **ডেটাসেট**
(যাচাইসহ কাজগুলো), **মূল্যায়নকারী** (কীভাবে স্কোর করতে হবে) এবং একটি **লক্ষ্য**. এরপর এটি লুপ চালায়:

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
| **নির্দেশাবলি** (`instructions.md`) | আপনার Python কোড, ফ্রেমওয়ার্ক বা হোস্টিং অ্যাডাপ্টার |
| **টুলের বিবরণ** এবং প্যারামিটারের বিবরণ (`tools.json`) | টুলের লজিক, প্যারামিটারের ধরন, ডিফল্ট মান ও আবশ্যক ক্ষেত্র |
| **স্কিল** (একটি `skills/` ফোল্ডার; শুধু হোস্টেড এজেন্টের জন্য, এই পাঠে ব্যবহৃত হয় না) | আপনার ডেটা, জ্ঞানের উৎস বা অবকাঠামো |
| **মডেল** (শুধু তখনই, যদি অনুসন্ধানের জন্য আপনি তাকে অন্য ডিপ্লয়মেন্ট দেন `--target-model`) | ডেটাসেট ও মূল্যায়নকারী |

আপনার এজেন্ট কল করে `load_config()` স্টার্টআপের সময়। কোনো রান সক্রিয় না থাকলে এটি বেসলাইন ফেরত দেয়;
রানের সময় সার্ভিস *একই কোডকে* একজন প্রার্থীর ওপর চালায়, তাই একজনকে পরীক্ষা করতে আপনাকে কোড সম্পাদনা করতে হয় না।

### কোন ধরনের এজেন্ট?

Learn-এর সারসংক্ষেপে বলা হয়েছে, **প্রম্পট এজেন্ট** Foundry পোর্টাল থেকে অপ্টিমাইজ করা হয় (আর **Optimize**
ট্যাব থেকে) এবং **হোস্টেড এজেন্ট** Azure Developer CLI থেকে। এই পাঠে CLI ব্যবহার করা হয়েছে, তাই লক্ষ্য হলো
একটি ছোট **হোস্টেড এজেন্ট**. প্রম্পট এজেন্টের ক্ষেত্রে কোড পরিবর্তনের প্রয়োজন নেই এবং জমা দেওয়ার আগে পোর্টালে খরচের আনুমানিক হিসাব দেখা যায়
তাই পরে প্রম্পট এজেন্টের জন্য পোর্টাল ব্যবহার করে দেখার এটি ভালো কারণ
([দ্রুত শুরু: একটি প্রম্পট এজেন্ট অপ্টিমাইজ করুন](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### অপ্টিমাইজ করবেন, নিজে সম্পাদনা করবেন, নাকি মূল্যায়ন করবেন?

| পরিস্থিতি | ব্যবহার করুন |
| --- | --- |
| এজেন্টটি ভালো কি না, তা আপনি এখনো জানেন না | আগে একটি [পাঠ ৩-এর](../lesson-3-agent-evals/README.md) মূল্যায়ন করুন। বিশ্বাসযোগ্য বেসলাইন ছাড়া অপ্টিমাইজ করলে অর্থের অপচয় হয়। |
| একটি স্পষ্ট ত্রুটি (ভুল ভঙ্গি, অনুপস্থিত নিয়ম) | নিজে নির্দেশাবলি সম্পাদনা করুন। এটি দ্রুত এবং বিনামূল্যে। |
| বিভিন্ন কাজে অনেক ছোটখাটো দুর্বলতা আছে, অথবা আপনি একাধিক পুনর্লিখন ও মডেল ন্যায্যভাবে পরীক্ষা করতে চান | অপ্টিমাইজার: এটি একই ডেটাসেটে প্রতিটি প্রার্থী পরীক্ষা করে। |
| দুর্বলতা টুলের কোড, ডেটা বা রিট্রিভালে | কোড বা ডেটা ঠিক করুন। অপ্টিমাইজার শুধু মডেল যা পড়ে তা পরিবর্তন করে। |
| এজেন্টটি ইতিমধ্যে প্রায় সর্বোচ্চ স্কোর পায় | উন্নতির কিছু নেই: Learn 0.03-এর কম উন্নতিকে "নয়েজ" বলে। |

---

## ২. নমুনা: ইচ্ছাকৃতভাবে দুর্বল একটি অনবোর্ডিং এজেন্ট

`onboarding-agent/` একটি কাল্পনিক কোম্পানির জন্য তৈরি ছোট হোস্টেড এজেন্ট (Contoso)। এতে তিনটি
শুধু-পঠন টুল (সহকর্মী খোঁজা, শেখার পথ খোঁজা, চেকলিস্ট পাওয়া)। এর বেসলাইন দুর্বল
উদ্দেশ্যমূলকভাবে, যাতে অপ্টিমাইজারের ঠিক করার মতো কিছু থাকে:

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

`main.py` ইন্টিগ্রেশনের পুরোটাই হলো:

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

যেহেতু বেসলাইনের নির্দেশাবলিতে বলা আছে "দশটি শব্দ বা তার কম", তাই এজেন্টটি চেকলিস্ট দেখাতে বা
কার্যকর কোড ফেরত দিতে পারে না; ফলে প্রতিটি কাজের `ground_truth` সাপেক্ষে সম্পূর্ণতার স্কোর কম। এই ঘাটতিটিই অপ্টিমাইজার পূরণ করে।

### ডেটাসেট

একটি ডেটাসেট হলো **JSONL**: ফাইল; প্রতি লাইনে একটি কাজ, যার একটি অনন্য `name`এবং একটি `query`থাকে, আর ঐচ্ছিকভাবে কাজ-স্তরের
`criteria` (থাকে, প্রতিটিই একটি `name` সহ—যা নির্দিষ্ট ও পরীক্ষাযোগ্য `instruction`)। আপনার বেছে নেওয়া মূল্যায়নকারীরা প্রতিটি
কাজে চলে; মানদণ্ডগুলো প্রতি কাজের যাচাই যোগ করে।

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

শেখার সময় এটিকে ৩ থেকে ১০টি কাজের মধ্যে রাখুন। প্রান্তিক পরিস্থিতিও অন্তর্ভুক্ত করুন (অজানা বিষয়, পরিসরের বাইরের
অনুরোধ)—কারণ দুর্বল নির্দেশাবলি সেখানেই ব্যর্থ হয়।

---

## ৩. হাতে-কলমে অনুশীলন

সবকিছু চালান `lesson-9-agent-optimizer`থেকে। একটি ব্যবহার করুন **নতুন, অনন্য এজেন্টের নাম**. Foundry এজেন্টগুলো
একটি প্রজেক্টের মধ্যে নাম দিয়ে স্বতন্ত্র হয়, তাই একই নাম ব্যবহার করলে ওই এজেন্টের নতুন সংস্করণ তৈরি হয়।

### ধাপ ১. azd প্রজেক্ট তৈরি করে বেসলাইন স্থাপন করুন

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

*পর্যবেক্ষণ: বেসলাইন সংক্ষিপ্তভাবে উত্তর দেয়, দশটি শব্দ বা তার কমে.*

> যদি `init` বলে যে আপনি লগ ইন করেননি, অথবা GitHub থেকে টেমপ্লেট ক্লোন করার চেষ্টা করে, তাহলে এটি চালান
> একটি git রিপোজিটরির ভেতরে (এই কোর্সের আপনার ক্লোনে) এবং আবার চেষ্টা করুন; `--debug` দিয়ে এটি আমাদের ক্ষেত্রে সফল হয়েছিল, যখন
> সাধারণ কলটি সফল হয়নি। এটি আমাদের পরিবেশে লগ-ইন সমস্যার অনিয়মিত আচরণ ছিল, নথিভুক্ত আচরণ নয়।

### ধাপ ২. অপ্টিমাইজার চালান

সবচেয়ে সহজ পদ্ধতিতে ডেটাসেট ও মূল্যায়নকারীগুলো সরাসরি দেওয়া হয়। `builtin.task_adherence` বিচার করে
এজেন্টকে যা করতে বলা হয়েছিল, তা সে করেছে কি না; `builtin.response_completeness` প্রতিটি উত্তরকে
সারির `ground_truth`সঙ্গে তুলনা করে; এতে অতিরিক্ত সংক্ষিপ্ত বেসলাইনের দুর্বলতা ধরা পড়ে।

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
| `--dataset` | একটি স্থানীয় JSONL ফাইল, অথবা নিবন্ধিত ডেটাসেট হিসেবে `name:version`. |
| `--evaluator` | অন্তর্নির্মিত বা কাস্টম মূল্যায়নকারী। আরও যোগ করতে ফ্ল্যাগটি বারবার দিন। |
| `--eval-model` | যে মডেল **স্কোর করে** উত্তরগুলো। |
| `--optimize-model` | যে মডেল **তৈরি করে** প্রার্থীদের (`gpt-5.1` এই কোর্সে)। আবশ্যক। |
| `--goal` | `improve_quality` (ডিফল্ট) অথবা `reduce_cost`. |
| `--max-candidates` | কতজন প্রার্থী তৈরি করতে হবে। Learn: ২ জনে প্রায় ৫ থেকে ১০ মিনিট লাগে; ডিফল্ট হলো ৫। |
| `--target-model` | সার্ভিং মডেল হিসেবে অনুসন্ধানের জন্য অন্যান্য ডিপ্লয়মেন্ট। এটি ব্যবহার করুন `--goal reduce_cost`সহ। এজেন্টের বর্তমান মডেলের সমান কোনো মডেল বাদ দেওয়া হয়। |
| `--no-wait` | অপারেশন আইডি ফেরত দিয়ে অপেক্ষা না করে জমা দিন। |

> `azd` 1.40.2-এ `azure.ai.agents` 1.3.1 **পুরোনো এজেন্ট প্রত্যাখ্যান করে `eval.yaml`**. আপনার
> পুরোনো নোটে এটি উল্লেখ থাকলে, একটি মূল্যায়ন তৈরি করুন `azd ai eval init` (দেখুন
> [একটি মূল্যায়ন ডেটাসেট ও মূল্যায়নকারী তৈরি করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> এবং দিন `--eval <name>`, অথবা `--config` অপ্টিমাইজেশন অনুরোধের ফাইলসহ ব্যবহার করুন।

### ধাপ ৩. রানটি পর্যবেক্ষণ করুন

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

৮টি কাজে ২ জন প্রার্থীর জন্য একটি রান করতে প্রায় ৮ থেকে ১৬ মিনিট লাগে। যাচাই শেষ হওয়ার আগে অনুসন্ধান থেমে গেলে কোনো প্রার্থীকে `-`
দেখাতে পারে; তবুও রানটি সফল হয়।

### ধাপ ৪. একজন প্রার্থী পর্যালোচনা করুন

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### ধাপ ৫. বিজয়ীকে প্রয়োগ করুন, পরিবর্তন পর্যালোচনা করুন, পুনরায় স্থাপন করুন

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` প্রার্থীটিকে লেখে `.agent_configs/<candidate-id>/` এবং `azd deploy` সেটি স্থাপন করে।
`azd ai agent optimize deploy --candidate <candidate-id>` এর মাধ্যমে সরাসরি সংস্করণ তৈরি হয়
API ব্যবহার করে, আপনার ফাইল না ছুঁয়েই। Learn সুপারিশ করে `apply` এরপর `deploy` দ্রুত
পরীক্ষার বাইরে অন্য সব কিছুর জন্য, কারণ এতে পরিবর্তন পর্যালোচনা করা যায় এবং সোর্স কন্ট্রোলে রাখা যায়।

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### ধাপ ৬. বেসলাইন ও অপ্টিমাইজ করা সংস্করণের তুলনা করুন

একই প্রশ্ন আবার invoke করে ধাপ ১-এর ফলাফলের সঙ্গে তুলনা করুন।

### ধাপ ৭. রান পরিচালনা করুন

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` শুধু তখনই কাজ করে, যখন কোনো কাজ queued বা in progress অবস্থায় থাকে। `download` একটি প্রার্থী যে ফাইল
ঘোষণা করে, সেটি আনে (যেমন, একটি ট্রেস-বিশ্লেষণ প্রতিবেদন); পথগুলো সংগ্রহ করুন
`status <operation-id> --candidate <candidate-id> --output json`.

---

## ৪. ফলাফল পড়ুন

যাচাইকরণের বাস্তব রান থেকে (৮টি কাজ, ২টি মূল্যায়নকারী, `--max-candidates 2`প্রায় ১৬ মিনিট):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

যেভাবে পড়বেন:

- স্কোরটি ০.০ থেকে ১.০ পর্যন্ত একটি সমন্বিত মান। Learn ০.০৩-এর কম উন্নতিকে noise হিসেবে ধরে। এই উন্নতি
  (+0.28) বেশ বড়, কিন্তু এটি **৮টি কাজের ওপর**, ভিত্তি করে, তাই এটিকে প্রমাণ নয়, সংকেত হিসেবে বিবেচনা করুন।
- **প্রতি কাজের খরচ** গুরুত্বপূর্ণ। বিজয়ীটির প্রতি কাজের খরচ বেসলাইনের তুলনায় প্রায় ২.৭ গুণ বেশি।
- **ডিপ্লয় করার আগে ডিফটি পর্যালোচনা করুন.** বিজয়ী নির্দেশনাগুলো এক লাইন থেকে বেড়ে প্রায় ৬৬
  লাইনে হয়েছে এবং ডেটাসেট থেকে নেওয়া নাম ও উত্তর উদ্ধৃত করেছে। এটি হলো **আপনার টেস্ট সেটের সঙ্গে অতিরিক্ত মানিয়ে নেওয়া**.
  অপ্টিমাইজার কখনো দেখেনি—এমন কাজের ওপর প্রয়োগ করা এজেন্টটিকে আবার পরীক্ষা করুন (একটি হোল্ড-আউট ফাইল, অথবা Lesson 3-এর
  মূল্যায়ন) এটি প্রকাশ করার আগে।
- প্রতিটি প্রার্থী যদি বেসলাইনের চেয়ে কম স্কোর পায়, তাহলে ডিপ্লয় করবেন না। এটিও একটি বৈধ ফলাফল।
- বেসলাইনের স্কোর আগে থেকেই ১.০ হলে কাজটি আগেভাগেই থেমে যায় ("সব প্রার্থী ইতিমধ্যেই
  নিখুঁত স্কোর পায়"). দুটি যাচাইকরণ চালনায় এটি দেখা গেছে: বিচারকের শর্ত ইতিমধ্যেই পূরণ করে—এমন বেসলাইন
  অপ্টিমাইজারকে উন্নতির কোনো সুযোগ দেয় না; তাই ডেটাসেটকে আরও কঠিন করুন অথবা অপ্টিমাইজ করা বাদ দিন।

যাচাইকরণ থেকে পাওয়া ব্যবহারিক পর্যবেক্ষণ:

- `builtin.task_adherence` একা একটি সংক্ষিপ্ত বেসলাইনের স্কোর ১.০ করেছে, কারণ এজেন্টটি তার
  নিজস্ব নির্দেশনাই অনুসরণ করেছিল। যোগ করলে `builtin.response_completeness` এবং একটি `ground_truth` প্রতি সারিতে, তবেই
  দুর্বলতাটি প্রকাশ পেয়েছে। আপনি যে বিষয়টি উন্নত করতে চান, তা মাপে এমন মূল্যায়নকারী বেছে নিন।
- প্রতি কাজের ডাউনলোড করা ফলাফলে বিচারকের যুক্তিতে কাজ-স্তরের
  `criteria`উল্লেখ করা হয়নি, তাই শুধু সেগুলোর ওপর নির্ভর করবেন না; ব্যবহার করুন `ground_truth` এবং মূল্যায়নকারী।
- একটি চালনায় শুধু-টুলস প্রার্থীর স্কোর বেসলাইনের চেয়ে কম ছিল। প্রার্থীরা আরও খারাপও হতে পারে।
- `apply` লেখে `.agent_configs/<candidate>/`, একটি `baseline_opt_<job>` ব্যাকআপ ফোল্ডার, এবং সেট করে
  `OPTIMIZATION_CANDIDATE_ID` পরিষেবার অধীনে `env` এ `azure.yaml`, এভাবেই
  `load_config()` এর পরে প্রার্থীটি বেছে নেয় `azd deploy <service-name>`.
- CLI পুনরায় লেখে `metadata.yaml` কী ব্যবহার করে `tool_file` (একবচন).
- `azd ai agent init` আপনার প্রজেক্টের এন্ডপয়েন্ট লিখেছে `azure.yaml`; ফাইলটি সোর্স কন্ট্রোলে রাখবেন না।

---

## পরিষ্কার করা

অপ্টিমাইজার চালালে আপনার প্রজেক্টে রিসোর্স থেকে যায়। কাজ শেষ হলে সেগুলো মুছে ফেলুন:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

এটি azd প্রজেক্ট ফোল্ডার থেকে চালান। `<service-name>` এর অধীনে থাকা কীটি হলো `services:` এ `azure.yaml`,
যা ডিপ্লয় করা এজেন্টের `name:`থেকে আলাদা হতে পারে। azd এমন কোনো এজেন্টের নাম গ্রহণ করে না, যেটি একই সঙ্গে
পরিষেবার নাম নয়। রাখুন `--force` এজেন্টটি একবার কল করা হলে: এটি ছাড়া পরিষেবাটি উত্তর দিতে পারে
HTTP 409, কারণ সেশনগুলো মুছে ফেলতে বাধা দেয়।

শুধু এজেন্টই তৈরি হয় না। প্রতিটি কাজ একটি করে **মূল্যায়ন**
(`agent_optimization_eval_...`)নিবন্ধন করে, একটি `opt-inline-...` **ডেটাসেট**, এবং একটি `eval-data-<timestamp>`
প্রতিটি মূল্যায়ন চালনার জন্য ডেটাসেট। এই পাঠের যাচাইকরণে, তিনটি কাজের ফলে ৩টি মূল্যায়ন এবং
৪৩টি ডেটাসেট (৪০টি মূল্যায়ন চালনা)তৈরি হয়েছিল। মূল্যায়নের কমান্ডগুলো আসে `azure.ai.evaluations`
এক্সটেনশন থেকে, আর ডেটাসেটের কমান্ডগুলো আসে আলাদা `azure.ai.dataset` এক্সটেনশন থেকে। দুটিই
**বিটা**, এবং `microsoft.foundry` প্যাকেজে কোনোটিই অন্তর্ভুক্ত নেই। এগুলো ইনস্টল করুন, তারপর মুছে ফেলুন
azd প্রজেক্ট ফোল্ডারে পড়ে থাকা অবশিষ্টগুলো:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

কোনো মূল্যায়ন মুছে ফেললে তার চালনাগুলো মুছে যায়, কিন্তু ডেটাসেটগুলো থেকে যায়—তাই দুটিই মুছুন। `eval-data-`
উপসর্গটি অন্য `azd ai eval` ওয়ার্কফ্লোতে তৈরি ডেটাসেটের জন্যও ব্যবহৃত হয়, যেমন
[Lesson 13](../lesson-13-agent-cicd/README.md)-এ; তাই উপসর্গ ধরে মুছে ফেলার আগে ডেটাসেট খুলে এর সারি এবং তৈরির
সময় `optimize delete` দেখে নিন। 1.3.1-এ কোনো
`optimize list` কমান্ড নেই, তাই কাজগুলো

---

## ইতিহাসে থেকে যায়।

| উপসর্গ | সম্ভাব্য কারণ | সমাধান |
| --- | --- | --- |
| `optimize` HTTP 400 ফেরত দেয় | প্রিভিউয়ের জন্য সাবস্ক্রিপশন অনুমোদিত নয় | অ্যাক্সেস পেতে Microsoft-এর সঙ্গে আপনার যোগাযোগকারীকে বলুন (Learn). |
| `legacy optimization/eval configuration is not supported` | পুরোনো এজেন্ট `eval.yaml` অথবা একটি `--config` ফাইল, যার শীর্ষ-স্তরে রয়েছে `agent` কী | ফ্ল্যাগ ব্যবহার করুন, `--eval`অথবা বর্তমান অপ্টিমাইজেশন অনুরোধের ফাইল ব্যবহার করুন। |
| `a dataset is required` / `at least one evaluator is required` | অনুপস্থিত `--dataset` অথবা `--evaluator` | দুটিই পাস করুন। |
| `optimization_model ... required` | নেই `--optimize-model` | একটি ডিপ্লয় করা পাস করুন `gpt-5.1` মডেল। |
| স্টার্ট-আপের সময় কোনো কনফিগারেশন পাওয়া যায়নি | `.agent_configs/baseline` ডিপ্লয় করা হয়নি | ফোল্ডারটি পাশাপাশি রাখুন `main.py` এবং এর বাইরে রাখুন `.agentignore`. |
| কাজ আটকে আছে | পরিষেবার সমস্যা | `azd ai agent optimize cancel <operation-id>` এবং আবার চেষ্টা করুন। |
| HTTP 429 | শেয়ার করা মডেলের কোটা | অপেক্ষা করে আবার চেষ্টা করুন; কম সারি ও প্রার্থী ব্যবহার করুন। |

---

## সূত্র

- [এজেন্ট অপ্টিমাইজার কী?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [আপনার এজেন্টকে অপ্টিমাইজেশনের জন্য প্রস্তুত করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [এজেন্টের নির্দেশনা, দক্ষতা, টুল এবং মডেল অপ্টিমাইজ করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [একটি মূল্যায়ন ডেটাসেট ও মূল্যায়নকারী তৈরি করুন](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [এজেন্ট অপ্টিমাইজারের খরচ ও টোকেন ব্যবহার](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [দ্রুত শুরু: হোস্ট করা এজেন্ট অপ্টিমাইজ করুন](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## পরবর্তী ধাপ

- ফিরে যান [Lesson 3: এজেন্ট মূল্যায়ন](../lesson-3-agent-evals/README.md) আরও শক্তিশালী মূল্যায়নকারী তৈরি করতে।
- এগিয়ে যান [Lesson 12: প্রোডাকশন পর্যবেক্ষণ](../lesson-12-production-monitoring/README.md) প্রোডাকশনে অপ্টিমাইজ করা এজেন্টটির ওপর নজর রাখতে।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**অস্বীকৃতি**:
এই নথিটি AI অনুবাদ পরিষেবা [Co-op Translator](https://github.com/Azure/co-op-translator) ব্যবহার করে অনূদিত হয়েছে। যদিও আমরা শুদ্ধতার জন্য চেষ্টা করি, অনুগ্রহ করে মনে রাখবেন যে স্বয়ংক্রিয় অনুবাদে ত্রুটি বা অসঙ্গতি থাকতে পারে। মূল নথিটি তার স্বভাষায় কর্তৃত্বপূর্ণ উৎস হিসেবে বিবেচিত হওয়া উচিত। গুরুত্বপূর্ণ তথ্যের জন্য পেশাদার মানব অনুবাদ সুপারিশ করা হয়। এই অনুবাদের ব্যবহারে প্রয়োজনীয় ভুল বোঝাবুঝি বা ভুল ব্যাখ্যার জন্য আমরা দায়বদ্ধ নই।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->