# سبق 9: Agent Optimizer کے ذریعے اپنے ایجنٹ کو بہتر بنائیں (پیش نظارہ)

میں [سبق 3](../lesson-3-agent-evals/README.md) آپ نے ایک ایجنٹ کی پیمائش کی۔ اب آپ Microsoft
Foundry **سے اسے اپنے لیے بہتر کرواتے ہیں**. یہ **agent optimizer** آپ کے ایجنٹ کو ایک چھوٹے ٹیسٹ سیٹ پر چلاتا ہے،
جوابات کو اسکور کرتا ہے، بہتر کنفیگریشنز تجویز کرتا ہے، ان کے اسکور بھی کرتا ہے، اور بتاتا ہے کہ کون سی جیتی۔
آپ فاتح کا جائزہ لیتے ہیں، اسے لاگو کرتے ہیں اور دوبارہ تعینات کرتے ہیں۔

> **پیش نظارہ.** agent optimizer اور `azd ai agent optimize` کمانڈ **پیش نظارہ**
> (Microsoft Learn نے 10 دسمبر 2026 کو جانچا)۔ آپ کے لیے اس کا مطلب ہے: کمانڈز، فلیگز اور آؤٹ پٹ
> ریلیزز کے درمیان تبدیل ہو سکتے ہیں،
> [Microsoft Azure Previews کے ضمنی استعمال کی شرائط](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> لاگو ہوتی ہیں، اور ممکن ہے آپ کی سبسکرپشن کو اس کے لیے اجازت یافتہ ہونا پڑے (Learn میں HTTP 400 کی اطلاع ہے، جس میں
> `optimize` کے لیے "سبسکرپشن اجازت یافتہ فہرست میں نہیں" لکھا ہے)۔ کسی فلیگ پر بھروسا کرنے سے پہلے اپنے ٹول ورژنز مقرر کریں اور
> `azd ai agent optimize --help` دوبارہ پڑھیں۔ ہر رَن **آپ کے ماڈلز اور آپ کے
> ایجنٹ**, کو کال کرتا ہے، اس لیے چارجز لگتے ہیں۔

> **اس ریپوزٹری میں کیا جانچا گیا ہے.** 10 دسمبر 2026 کو `azd` 1.40.2 اور
> `azure.ai.agents` 1.3.1 کے ساتھ لائیو رَن: init، deploy، invoke، `optimize` (براہِ راست فلیگز، `gpt-5.1` دونوں
> ماڈلز کے لیے، 2 امیدوار), `status`, `status --candidate`, `list`, `download`, `apply`، ایک
> فاتح کو دوبارہ تعینات کرنے اور invoke کرنے کے علاوہ، اور صفائی کی کمانڈز (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **لائیو تصدیق نہیں ہوئی:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`، اور `cancel` چلتے ہوئے جاب پر
> (مکمل شدہ جاب پر cancel کرنے سے ایک خرابی آتی ہے)۔ آف لائن ٹیسٹس کمانڈز، فلیگز اور نمونہ فائلوں کی جانچ کرتے ہیں۔

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- وضاحت کرنا کہ agent optimizer کیا تبدیل کرتا ہے (ہدایات، ٹول کی تفصیلات، ماڈل) اور یہ کہ وہ کیا
  کبھی تبدیل نہیں کرتا (آپ کا کوڈ، ٹول کی منطق، پیرامیٹر کی اقسام).
- ایک ہوسٹڈ ایجنٹ کو **optimizer کے لیے تیار** بنائیں، `load_config()` اور ایک `.agent_configs/baseline/` فولڈر کے ساتھ۔
- کام کی سطح کے معیار کے ساتھ ایک مختصر تشخیصی ڈیٹاسیٹ لکھیں اور یہ سلسلہ چلائیں: بیس لائن، ڈیٹاسیٹ،
  ایویلیویٹر، ہدف، امیدوار، اسٹیٹس، لاگو کرنا یا تعینات کرنا، ڈاؤن لوڈ، منسوخ کرنا اور فہرست دیکھنا۔
- نتائج کی جدول پڑھیں اور فیصلہ کریں کہ اسکور میں اضافہ حقیقی ہے یا نہیں۔
- ان میں انتخاب کریں: **بہتری**, **خود ہدایات میں ترمیم** یا **سبق 3 کی ایویلیویشن چلانا**.

---

## شرائطِ سابقہ

1. [سبق 3](../lesson-3-agent-evals/README.md) (ایویلیویشنز) اور
   [سبق 4](../lesson-4-agentdeployment/README.md) (میں آپ نے سورس سے ایک ہوسٹڈ ایجنٹ تعینات کیا تھا).
2. ایک Microsoft Foundry پروجیکٹ ایسے ریجن میں جہاں
   [ہوسٹڈ ایجنٹس دستیاب ہیں](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   ہوسٹڈ ایجنٹ کی آپٹیمائزیشن ہر اس جگہ دستیاب ہے جہاں ہوسٹڈ ایجنٹس دستیاب ہیں، سوائے Norway East کے۔
3. کردار: **Foundry User** پروجیکٹ پر (تعیناتی، invoke اور آپٹیمائزیشنز چلانے کے لیے)ایک
   پروجیکٹ بنانے یا ماڈل کی تعیناتی کے لیے مزید (Owner، یا Contributor کے ساتھ کردار تفویض کرنے کا کردار درکار ہے).
4. ایک **`gpt-5.1` تعیناتی** پروجیکٹ میں۔ یہ سبق اسے ایجنٹ، *ایویلیویشن ماڈل*
   (جوابات کو اسکور کرتا ہے) اور *آپٹیمائزیشن ماڈل* (امیدوار لکھتا ہے)کے لیے استعمال کرتا ہے۔ تینوں کے لیے `gpt-5.1` استعمال کریں۔
   ماڈل کی [ریٹائرمنٹ کا شیڈول](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   دیکھیں، اس سے پہلے کہ آپ کسی ماڈل کو بنیاد بنا کر منصوبہ بنائیں۔
5. ٹولز: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** اور
   **`azure.ai.agents` 1.3.1** ایکسٹینشن (`azd extension install azure.ai.agents`)، Python 3.12+۔
6. **لاگت.** 8 ٹاسکس، 1 ایویلیویٹر اور 2 امیدواروں والا ایک رَن ایجنٹ کو اس تعداد پر جانچتا ہے:
   (1 بیس لائن + 2 امیدوار) x 8 قطاریں، اور جج ہر جواب کو اسکور کرتا ہے۔ Learn کا تخمینی فارمولا
   یہاں ہے: [Agent optimizer کی لاگت اور ٹوکن کا استعمال](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   نہ تخمینہ اور نہ ہی پورٹل کا عدد خرچ کی حد ہے۔ جو چیزیں بنائیں، انہیں حذف کریں (دیکھیں
   [صفائی](#clean-up)).

> **سب سے پہلے حفاظت.** رَن کے دوران optimizer **آپ کے ایجنٹ کے ٹولز کو حقیقت میں کال کرتا ہے**, اور
> ایجنٹ کی اجازتیں استعمال کرتا ہے۔ ایسے ایجنٹ کو کبھی آپٹیمائز نہ کریں جس کے ٹولز کسی
> حقیقی نظام میں کچھ لکھتے، بھیجتے یا حذف کرتے ہوں۔ اس سبق کے ٹولز صرف فرضی، میموری میں موجود ڈیٹا پڑھتے ہیں۔

---

## 1۔ Optimizer کیا کرتا ہے (اور کیا نہیں کرتا)

آپ optimizer کو دیتے ہیں **بیس لائن** (وہ کنفیگریشن جو آپ کا ایجنٹ آج لوڈ کرتا ہے)، ایک **ڈیٹاسیٹ**
(جانچ کے معیار والے ٹاسکس), **ایویلیویٹرز** (اسکور کرنے کا طریقہ) اور ایک **ہدف**. پھر یہ چکر چلاتا ہے:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| یہ تبدیل کرتا ہے | یہ تبدیل نہیں کرتا |
| --- | --- |
| **ہدایات** (`instructions.md`) | آپ کا Python کوڈ، فریم ورک یا ہوسٹنگ اڈاپٹر |
| **ٹول کی تفصیلات** اور پیرامیٹر کی تفصیلات (`tools.json`) | ٹول کی منطق، پیرامیٹر کی اقسام، ڈیفالٹس اور لازمی فیلڈز |
| **اسکلز** (ایک `skills/` فولڈر، صرف ہوسٹڈ ایجنٹس کے لیے؛ اس سبق میں استعمال نہیں ہوتا) | آپ کا ڈیٹا، نالج سورسز یا انفراسٹرکچر |
| **ماڈل** (صرف اس صورت میں جب آپ اسے تلاش کے لیے دوسری تعیناتیاں دیں `--target-model`) | ڈیٹاسیٹ اور ایویلیویٹرز |

آپ کا ایجنٹ کال کرتا ہے `load_config()` آغاز پر۔ کوئی رَن فعال نہ ہو تو یہ بیس لائن واپس کرتا ہے؛ دورانِ
رَن سروس *اسی کوڈ* کو امیدوار پر چلاتی ہے، لہٰذا آپ کو امیدوار آزمانے کے لیے کوڈ میں ترمیم نہیں کرنی پڑتی۔

### ایجنٹ کی کون سی قسم؟

Learn کے جائزے کے مطابق **prompt agents** کو Foundry پورٹل سے آپٹیمائز کیا جاتا ہے (اور **Optimize**
ٹیب) کے ذریعے، جبکہ **hosted agents** کو Azure Developer CLI سے۔ یہ سبق CLI استعمال کرتا ہے، اس لیے ہدف ہے
ایک چھوٹا **ہوسٹڈ ایجنٹ**. Prompt agents میں کوڈ تبدیل کرنے کی ضرورت نہیں ہوتی اور پورٹل لاگت کا تخمینہ دکھاتا ہے
جمع کرانے سے پہلے؛ بعد میں prompt agent کے لیے پورٹل آزمانے کی یہ ایک اچھی وجہ ہے
([فوری آغاز: Prompt agent کو آپٹیمائز کریں](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### آپٹیمائز کریں، خود ترمیم کریں یا ایویلیویٹ کریں؟

| صورتِ حال | استعمال کریں |
| --- | --- |
| آپ کو ابھی معلوم نہیں کہ ایجنٹ اچھا ہے یا نہیں | ایک [سبق 3 کی](../lesson-3-agent-evals/README.md) ایویلیویشن پہلے۔ قابلِ اعتماد بیس لائن کے بغیر آپٹیمائز کرنے سے پیسہ ضائع ہوتا ہے۔ |
| ایک واضح بگ (غلط لہجہ، کوئی اصول موجود نہیں) | خود ہدایات میں ترمیم کریں۔ یہ تیز اور مفت ہے۔ |
| مختلف ٹاسکس میں کئی چھوٹی کمزوریاں ہیں، یا آپ متعدد نئی تحریریں اور ماڈلز منصفانہ طور پر آزمانا چاہتے ہیں | Optimizer: یہ ہر امیدوار کو ایک ہی ڈیٹاسیٹ پر آزماتا ہے۔ |
| کمزوری ٹول کے کوڈ، ڈیٹا یا بازیافت میں ہے | کوڈ یا ڈیٹا درست کریں۔ Optimizer صرف وہ چیزیں تبدیل کرتا ہے جنہیں ماڈل پڑھتا ہے۔ |
| ایجنٹ پہلے ہی اعلیٰ اسکور کے قریب ہے | فائدے کی گنجائش نہیں: Learn، 0.03 سے کم اضافے کو "شور" کہتا ہے۔ |

---

## 2۔ نمونہ: جان بوجھ کر کمزور رکھا گیا آن بورڈنگ ایجنٹ

`onboarding-agent/` ایک فرضی کمپنی کے لیے ایک چھوٹا ہوسٹڈ ایجنٹ ہے (Contoso)۔ اس کے پاس تین
صرف پڑھنے والے ٹولز ہیں (ساتھیوں کو تلاش کرنا، سیکھنے کا راستہ تلاش کرنا، چیک لسٹ حاصل کرنا)۔ اس کی بیس لائن ان چیزوں میں کمزور ہے
مقصد یہ ہے کہ optimizer کے پاس درست کرنے کے لیے کچھ ہو:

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

`main.py` پورا انٹیگریشن ہے:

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

چونکہ بیس لائن کی ہدایات میں لکھا ہے "دس الفاظ یا اس سے کم"، اس لیے ایجنٹ چیک لسٹ نہیں دے سکتا یا
کارآمد کوڈ واپس نہیں کر سکتا، لہٰذا ہر ٹاسک کے `ground_truth` کے مطابق تکمیل کم ہے۔ یہی وہ خلا ہے جسے optimizer پُر کرتا ہے۔

### ڈیٹاسیٹ

ڈیٹاسیٹ **JSONL**: ہے؛ ہر سطر میں ایک ٹاسک اور ایک منفرد `name`، ایک `query`، اور اختیاری ٹاسک کی سطح کے
`criteria` (ہر ایک ایک `name` کے ساتھ، نیز مخصوص اور قابلِ آزمائش `instruction`)ہوتا ہے۔ آپ کے منتخب کردہ ایویلیویٹرز ہر
ٹاسک پر چلتے ہیں؛ معیار فی ٹاسک اضافی جانچ فراہم کرتے ہیں۔

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

سیکھتے وقت اسے 3 سے 10 ٹاسکس تک رکھیں۔ کنارے کے کیسز شامل کریں (نامعلوم موضوع، دائرۂ کار سے باہر
درخواست)، کیونکہ کمزور ہدایات عموماً یہیں ناکام ہوتی ہیں۔

---

## 3۔ عملی مشق

ہر چیز یہاں سے چلائیں `lesson-9-agent-optimizer`۔ ایک **نیا، منفرد ایجنٹ نام**. Foundry agents
کسی پروجیکٹ میں نام کے لحاظ سے منفرد ہوتے ہیں، اس لیے نام دوبارہ استعمال کرنے سے اسی ایجنٹ کا نیا ورژن بنتا ہے۔

### مرحلہ 1۔ azd پروجیکٹ بنائیں اور بیس لائن تعینات کریں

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

*مشاہدہ: بیس لائن مختصر جواب دیتی ہے، دس الفاظ یا اس سے کم میں.*

> اگر `init` بتائے کہ آپ لاگ اِن نہیں ہیں یا GitHub سے ٹیمپلیٹ کلون کرنے کی کوشش کرے، تو اسے
> ایک git ریپوزٹری کے اندر چلائیں (اس کورس کے اپنے کلون میں) اور دوبارہ کوشش کریں؛ `--debug` کے ساتھ یہ ہمارے لیے کامیاب رہا جب
> سادہ کمانڈ کامیاب نہیں ہوئی۔ یہ ہمارے ماحول میں غیر مستحکم سائن اِن تھا، دستاویزی رویہ نہیں۔

### مرحلہ 2۔ Optimizer چلائیں

سب سے آسان طریقے میں ڈیٹاسیٹ اور ایویلیویٹرز براہِ راست دیے جاتے ہیں۔ `builtin.task_adherence` فیصلہ کرتا ہے
کہ آیا ایجنٹ نے مطلوبہ کام کیا؛ `builtin.response_completeness` ہر جواب کا موازنہ
قطار کے `ground_truth`ساتھ کرتا ہے، جس سے حد سے زیادہ مختصر بیس لائن کا مسئلہ سامنے آتا ہے۔

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| فلیگ | مطلب |
| --- | --- |
| `--dataset` | ایک مقامی JSONL فائل، یا رجسٹرڈ ڈیٹاسیٹ بطور `name:version`. |
| `--evaluator` | بلٹ اِن یا حسبِ ضرورت ایویلیویٹر۔ مزید شامل کرنے کے لیے فلیگ دوبارہ استعمال کریں۔ |
| `--eval-model` | وہ ماڈل جو جوابات کو **اسکور** کرتا ہے۔ |
| `--optimize-model` | وہ ماڈل جو امیدوار **لکھتا** ہے (`gpt-5.1` اس کورس میں)۔ لازمی۔ |
| `--goal` | `improve_quality` (ڈیفالٹ) یا `reduce_cost`. |
| `--max-candidates` | پیدا کیے جانے والے امیدواروں کی تعداد۔ Learn کے مطابق: 2 امیدواروں میں تقریباً 5 سے 10 منٹ لگتے ہیں؛ ڈیفالٹ 5 ہے۔ |
| `--target-model` | سرونگ ماڈل کے طور پر تلاش کرنے کے لیے دیگر تعیناتیاں۔ اسے `--goal reduce_cost`کے ساتھ استعمال کریں۔ ایجنٹ کے موجودہ ماڈل جیسا ماڈل خارج کر دیا جاتا ہے۔ |
| `--no-wait` | جمع کرائیں اور انتظار کرنے کے بجائے آپریشن ID واپس کریں۔ |

> `azd` 1.40.2 میں `azure.ai.agents` 1.3.1 **پرانے agent کو مسترد کرتا ہے `eval.yaml`**. اگر آپ کے
> پرانے نوٹس میں اس کا ذکر ہو، تو `azd ai eval init` (دیکھیں
> [تشخیصی ڈیٹاسیٹ اور ایویلیویٹرز بنائیں](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> کے ساتھ ایویلیویشن بنائیں اور `--eval <name>`منتقل کریں، یا `--config` آپٹیمائزیشن کی درخواست والی فائل کے ساتھ استعمال کریں۔

### مرحلہ 3۔ رَن دیکھیں

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 ٹاسکس پر 2 امیدواروں کے لیے رَن میں تقریباً 8 سے 16 منٹ لگتے ہیں۔ اگر توثیق مکمل ہونے سے پہلے تلاش رک جائے تو امیدوار `-`
دکھائی دے سکتا ہے؛ رَن پھر بھی کامیاب ہوتا ہے۔

### مرحلہ 4۔ امیدوار کا جائزہ لیں

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### مرحلہ 5۔ فاتح کو لاگو کریں، فرق کا جائزہ لیں، دوبارہ تعینات کریں

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` امیدوار کو یہاں لکھتا ہے `.agent_configs/<candidate-id>/` اور `azd deploy` اسے بھیجتا ہے۔
`azd ai agent optimize deploy --candidate <candidate-id>` فائلوں کو چھیڑے بغیر براہِ راست
API کے ذریعے ورژن بناتا ہے۔ Learn تجویز کرتا ہے کہ `apply` پھر `deploy` کسی فوری
ٹیسٹ سے آگے کے لیے استعمال کریں، کیونکہ پھر تبدیلی کا جائزہ لیا جا سکتا ہے اور اسے سورس کنٹرول میں رکھا جا سکتا ہے۔

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### مرحلہ 6۔ بیس لائن اور آپٹیمائزڈ ورژن کا موازنہ کریں

وہی سوال دوبارہ کریں اور مرحلہ 1 سے موازنہ کریں۔

### مرحلہ 7۔ رنز کا انتظام کریں

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` صرف اسی وقت کام کرتا ہے جب جاب قطار میں ہو یا جاری ہو۔ `download` وہ فائل حاصل کرتا ہے جسے امیدوار
متعین کرتا ہے (مثلاً ٹریس تجزیے کی رپورٹ)؛ راستے یہاں سے حاصل کریں
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4۔ نتائج پڑھیں

توثیق کا حقیقی رَن (8 ٹاسکس، 2 ایویلیویٹرز، `--max-candidates 2`، تقریباً 16 منٹ):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

اسے پڑھنے کا طریقہ:

- اسکور 0.0 سے 1.0 تک کا مجموعی پیمانہ ہے۔ Learn، 0.03 سے کم اضافے کو غیر اہم سمجھتا ہے۔ یہ اضافہ
  (+0.28) بڑا ہے، لیکن یہ صرف **8 کاموں**, پر ہے، اس لیے اسے اشارہ سمجھیں، ثبوت نہیں۔
- **فی کام لاگت** اہم ہے۔ جیتنے والے کی فی کام لاگت بنیادی معیار سے تقریباً 2.7 گنا زیادہ ہے۔
- **تعیناتی سے پہلے فرق کا جائزہ لیں.** جیتنے والی ہدایات ایک سطر سے بڑھ کر تقریباً 66 سطروں کی ہو گئیں
  اور ڈیٹاسیٹ سے لیے گئے نام اور جوابات نقل کیے۔ یہ **آپ کے ٹیسٹ سیٹ پر حد سے زیادہ انحصار**.
  لاگو کیے گئے ایجنٹ کو ان کاموں پر دوبارہ آزمائیں جو آپٹیمائزر نے نہیں دیکھے (کسی الگ رکھی گئی فائل پر، یا سبق 3 کی
  جانچ) اسے جاری کرنے سے پہلے۔
- اگر ہر امیدوار کا اسکور بنیادی معیار سے کم ہو تو تعیناتی نہ کریں۔ یہ ایک درست نتیجہ ہے۔
- جب بنیادی معیار کا اسکور پہلے ہی 1.0 ہو تو کام جلد رک جاتا ہے ("تمام امیدوار پہلے ہی حاصل کر رہے ہیں
  کامل اسکور"). توثیق کے دو تجربوں نے یہ دکھایا: ایسا بنیادی معیار جو پہلے ہی جانچ کے معیار پر پورا اترتا ہو
  آپٹیمائزر کو بہتر بنانے کے لیے کچھ نہیں دیتا، اس لیے ڈیٹاسیٹ کو مشکل بنائیں یا آپٹیمائزیشن چھوڑ دیں۔

توثیق سے حاصل ہونے والے عملی نتائج:

- `builtin.task_adherence` اکیلے نے مختصر بنیادی معیار کو 1.0 اسکور دیا، کیونکہ ایجنٹ نے اپنی
  ہی ہدایت پر عمل کیا۔ شامل کرنے سے `builtin.response_completeness` اور ہر قطار کے لیے ایک `ground_truth` ہی کمزوری سامنے آئی۔ ایسے جانچ کار منتخب کریں جو مطلوبہ بہتری کو ناپیں۔
  ہی کمزوری سامنے آئی۔ ایسے جانچ کار منتخب کریں جو مطلوبہ بہتری کو ناپیں۔
- فی کام کے ڈاؤن لوڈ کیے گئے نتائج میں، جانچ کار کے جواز میں کام کی سطح کے
  `criteria`کا حوالہ نہیں دیا گیا، اس لیے صرف ان پر انحصار نہ کریں؛ استعمال کریں `ground_truth` اور جانچ کار۔
- ایک تجربے میں صرف ٹولز والے امیدوار کا اسکور بنیادی معیار سے کم تھا۔ امیدوار بدتر بھی ہو سکتے ہیں۔
- `apply` لکھتا ہے `.agent_configs/<candidate>/`، ایک `baseline_opt_<job>` بیک اپ فولڈر، اور سیٹ کرتا ہے
  `OPTIMIZATION_CANDIDATE_ID` سروس کے تحت `env` میں `azure.yaml`، اسی لیے
  `load_config()` امیدوار کو منتخب کرتا ہے، بعد ازاں `azd deploy <service-name>`.
- CLI دوبارہ لکھتا ہے `metadata.yaml` کلید استعمال کرکے `tool_file` (واحد).
- `azd ai agent init` آپ کے پروجیکٹ کا اینڈپوائنٹ اس میں لکھا `azure.yaml`؛ اس فائل کو سورس کنٹرول سے باہر رکھیں۔

---

## صفائی

آپٹیمائزر کے تجربات آپ کے پروجیکٹ میں وسائل چھوڑ جاتے ہیں۔ کام مکمل ہونے پر انہیں حذف کریں:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

اسے azd پروجیکٹ فولڈر سے چلائیں۔ `<service-name>` اس کے تحت کلید ہے `services:` میں `azure.yaml`,
جو تعینات کردہ ایجنٹ کے `name:`سے مختلف ہو سکتا ہے۔ azd ایسے ایجنٹ نام کو مسترد کرتا ہے جو سروس کا نام بھی نہ ہو۔ رکھیں
اسے `--force` ایجنٹ کو ایک بار چلانے کے بعد: اس کے بغیر سروس جواب میں HTTP 409 دے سکتی ہے، کیونکہ سیشنز حذف کرنے میں رکاوٹ بنتے ہیں۔
HTTP 409 دے سکتی ہے، کیونکہ سیشنز حذف کرنے میں رکاوٹ بنتے ہیں۔

صرف ایجنٹ ہی تخلیق نہیں ہوتا۔ ہر کام ایک **جانچ**
(`agent_optimization_eval_...`)بھی رجسٹر کرتا ہے، ایک `opt-inline-...` **ڈیٹاسیٹ**, اور ایک `eval-data-<timestamp>`
ہر جانچ کے تجربے کے لیے ڈیٹاسیٹ۔ اس سبق کی توثیق میں، تین کاموں سے 3 جانچیں اور
43 ڈیٹاسیٹس (40 جانچ کے تجربات)چھوڑ گئے۔ جانچ کے کمانڈز `azure.ai.evaluations`
ایکسٹینشن سے آتے ہیں اور ڈیٹاسیٹ کے کمانڈز الگ `azure.ai.dataset` ایکسٹینشن سے۔ دونوں
**بیٹا**, ہیں اور `microsoft.foundry` پیکیج میں شامل نہیں ہیں۔ انہیں انسٹال کریں، پھر حذف کریں
azd پروجیکٹ فولڈر میں موجود باقی وسائل:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

جانچ حذف کرنے سے اس کے تجربات تو حذف ہو جاتے ہیں، لیکن ڈیٹاسیٹس نہیں؛ اس لیے دونوں حذف کریں۔ `eval-data-`
پریفکس ان ڈیٹاسیٹس کے لیے بھی استعمال ہوتا ہے جو دوسرے `azd ai eval` ورک فلو چھوڑ جاتے ہیں، مثلاً
[سبق 13](../lesson-13-agent-cicd/README.md)میں؛ اس لیے پریفکس کی بنیاد پر حذف کرنے سے پہلے ڈیٹاسیٹ کھول کر اس کی قطاریں اور تخلیق کا
وقت دیکھ لیں۔ 1.3.1 میں کوئی `optimize delete` کمانڈ نہیں ہے، اس لیے کام
`optimize list` تاریخ میں رہتے ہیں۔

---

## مسائل کا ازالہ

| علامت | ممکنہ وجہ | حل |
| --- | --- | --- |
| `optimize` HTTP 400 لوٹاتا ہے | پیش نظارہ کے لیے سبسکرپشن کی اجازت نہیں | رسائی کے لیے اپنے Microsoft رابطہ کار سے کہیں (Learn). |
| `legacy optimization/eval configuration is not supported` | لیگیسی ایجنٹ `eval.yaml` یا ایسی `--config` فائل جس میں اوپری سطح کی `agent` کلید ہو | فلیگز استعمال کریں، `--eval`یا موجودہ آپٹیمائزیشن کی درخواست والی فائل استعمال کریں۔ |
| `a dataset is required` / `at least one evaluator is required` | غائب ہے `--dataset` یا `--evaluator` | دونوں فراہم کریں۔ |
| `optimization_model ... required` | موجود نہیں `--optimize-model` | تعینات کردہ `gpt-5.1` ماڈل فراہم کریں۔ |
| آغاز کے وقت کوئی کنفیگریشن نہیں ملی | `.agent_configs/baseline` تعینات نہیں ہے | فولڈر کو `main.py` کے ساتھ رکھیں اور اسے `.agentignore`. |
| کام اٹکا ہوا ہے | سروس کا مسئلہ | `azd ai agent optimize cancel <operation-id>` اور دوبارہ کوشش کریں۔ |
| HTTP 429 | مشترکہ ماڈل کوٹہ | انتظار کریں اور دوبارہ کوشش کریں؛ کم قطاریں اور امیدوار استعمال کریں۔ |

---

## ماخذ

- [ایجنٹ آپٹیمائزر کیا ہے؟](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [اپنے ایجنٹ کو آپٹیمائزر کے لیے تیار کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [ایجنٹ کی ہدایات، مہارتوں، ٹولز اور ماڈلز کو آپٹیمائز کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [جانچ کا ڈیٹاسیٹ اور جانچ کار بنائیں](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [ایجنٹ آپٹیمائزر کی لاگت اور ٹوکن کا استعمال](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [فوری آغاز: ہوسٹ کردہ ایجنٹ کو آپٹیمائز کریں](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## اگلے مراحل

- واپس جائیں [سبق 3: ایجنٹ کی جانچ](../lesson-3-agent-evals/README.md) بہتر جانچ کار بنانے کے لیے۔
- آگے بڑھیں [سبق 12: پروڈکشن کی نگرانی](../lesson-12-production-monitoring/README.md) پروڈکشن میں آپٹیمائز کردہ ایجنٹ کی نگرانی کے لیے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->