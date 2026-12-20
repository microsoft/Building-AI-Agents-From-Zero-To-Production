# سبق 9: Agent Optimizer کے ساتھ اپنے ایجنٹ کو بہتر بنائیں (پیش نظارہ)

میں [سبق 3](../lesson-3-agent-evals/README.md) آپ نے ایک ایجنٹ کی پیمائش کی۔ اب Microsoft
Foundry **کو اسے آپ کے لیے بہتر بنانے دیں**. یہ **agent optimizer** آپ کے ایجنٹ کو ایک چھوٹے ٹیسٹ سیٹ پر چلاتا ہے،
جوابات کی جانچ کرتا ہے، بہتر کنفیگریشنز تجویز کرتا ہے، ان کی بھی جانچ کرتا ہے، اور بتاتا ہے کہ کون سی کامیاب ہوئی۔
آپ کامیاب کنفیگریشن کا جائزہ لیتے ہیں، اسے لاگو کرتے ہیں، اور دوبارہ ڈیپلائے کرتے ہیں۔

> **پیش نظارہ.** agent optimizer اور `azd ai agent optimize` کمانڈ **پیش نظارہ**
> (Microsoft Learn نے 10 دسمبر 2026 کو جانچ کی)۔ آپ کے لیے اس کا مطلب ہے: کمانڈز، فلیگز اور آؤٹ پٹ
> ریلیزز کے درمیان بدل سکتے ہیں،
> [Microsoft Azure Previews کے ضمنی استعمال کی شرائط](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> لاگو ہوتی ہیں، اور ممکن ہے کہ آپ کی سبسکرپشن کو اس کے لیے اجازت یافتہ فہرست میں شامل کرنا پڑے (Learn میں HTTP 400 کی اطلاع ہے، جس میں
> `optimize` کو "سبسکرپشن اجازت یافتہ فہرست میں شامل نہیں" کہا گیا ہے)۔ اپنے ٹول ورژنز کو متعین کریں اور کسی فلیگ پر انحصار کرنے سے پہلے
> `azd ai agent optimize --help` دوبارہ پڑھیں۔ ہر رن **آپ کے ماڈلز اور آپ کے
> ایجنٹ**, کو کال کرتا ہے، اس لیے اس کے اخراجات ہوتے ہیں۔

> **اس ریپوزٹری میں کیا توثیق کی گئی ہے.** 10 دسمبر 2026 کو اس کے ساتھ لائیو رن `azd` 1.40.2 اور
> `azure.ai.agents` 1.3.1: init، deploy، invoke، `optimize` (براہِ راست فلیگز، `gpt-5.1` دونوں
> ماڈلز کے لیے، 2 امیدوار), `status`, `status --candidate`, `list`, `download`, `apply`،
> کامیاب امیدوار کو دوبارہ ڈیپلائے کرنا اور اس پر invoke چلانا، نیز صفائی کے کمانڈز (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **لائیو طور پر توثیق نہیں کیے گئے:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`، اور `cancel` چلتی ہوئی جاب پر
> (مکمل شدہ جاب پر cancel کرنے سے ایک خرابی آتی ہے)۔ آف لائن ٹیسٹس کمانڈز، فلیگز اور نمونہ فائلوں کی جانچ کرتے ہیں۔

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- وضاحت کریں کہ agent optimizer کیا تبدیل کرتا ہے (ہدایات، ٹول کی وضاحتیں، ماڈل) اور یہ کہ وہ کیا
  کبھی تبدیل نہیں کرتا (آپ کا کوڈ، ٹول کی منطق، پیرامیٹر کی اقسام).
- ایک ہوسٹڈ ایجنٹ کو **optimizer کے لیے تیار** بنائیں، جس میں `load_config()` اور ایک `.agent_configs/baseline/` فولڈر ہو۔
- کام کی سطح کے معیار کے ساتھ ایک مختصر تشخیصی ڈیٹاسیٹ لکھیں اور یہ سلسلہ چلائیں: بنیادی نتیجہ، ڈیٹاسیٹ،
  تشخیص کنندہ، ہدف، امیدوار، اسٹیٹس، لاگو یا ڈیپلائے، ڈاؤن لوڈ، منسوخ اور فہرست۔
- نتائج کی جدول پڑھیں اور طے کریں کہ اسکور میں اضافہ حقیقی ہے یا نہیں۔
- ان میں سے انتخاب کریں: **بہتری**, **خود ہدایات میں ترمیم** اور **سبق 3 کی تشخیص چلانا**.

---

## پیشگی تقاضے

1. [سبق 3](../lesson-3-agent-evals/README.md) (کی تشخیصات) اور
   [سبق 4](../lesson-4-agentdeployment/README.md) (آپ نے سورس سے ایک ہوسٹڈ ایجنٹ ڈیپلائے کیا).
2. ایک Microsoft Foundry پروجیکٹ، ایسے ریجن میں جہاں
   [ہوسٹڈ ایجنٹس دستیاب ہوں](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   ہوسٹڈ ایجنٹس کے لیے دستیاب ہر جگہ ہوسٹڈ ایجنٹ کی آپٹیمائزیشن دستیاب ہے، سوائے Norway East کے۔
3. کردار: **Foundry User** پروجیکٹ پر (ڈیپلائے کرنے، invoke چلانے اور آپٹیمائزیشنز چلانے کے لیے)۔ ایک
   پروجیکٹ یا ماڈل ڈیپلائمنٹ بنانے کے لیے مزید (Owner، یا Contributor کے ساتھ کردار تفویض کرنے والا کردار درکار ہے).
4. ایک **`gpt-5.1` ڈیپلائمنٹ** پروجیکٹ میں۔ یہ سبق اسے ایجنٹ کے لیے استعمال کرتا ہے، جبکہ *تشخیصی ماڈل*
   (جوابات کے اسکور کرتا ہے) اور *آپٹیمائزیشن ماڈل* (امیدوار تیار کرتا ہے)۔ تینوں کے لیے `gpt-5.1` استعمال کریں۔
   ماڈل کے [ریٹائرمنٹ کے شیڈول](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   کو دیکھ کر کسی ماڈل پر انحصار کرنے کی منصوبہ بندی کریں۔
5. ٹولز: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** اور
   **`azure.ai.agents` 1.3.1** ایکسٹینشن (`azd extension install azure.ai.agents`)، Python 3.12 یا اس سے بعد کا ورژن۔
6. **لاگت.** 8 کاموں، 1 تشخیص کنندے اور 2 امیدواروں والا ایک رن ایجنٹ کی جانچ کرتا ہے
   (1 بنیادی نتیجے + 2 امیدواروں) × 8 قطاروں پر، اور جج ہر جواب کا اسکور کرتا ہے۔ Learn کا تخمینی فارمولا
   یہاں ہے: [Agent optimizer کی لاگت اور ٹوکن کا استعمال](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   نہ تخمینہ اور نہ ہی پورٹل کا عدد خرچ کی حد ہے۔ جو چیزیں آپ بنائیں انہیں حذف کریں (دیکھیں
   [صفائی](#clean-up)).

> **سب سے پہلے حفاظت.** رن کے دوران optimizer **آپ کے ایجنٹ کے ٹولز کو حقیقی طور پر کال کرتا ہے**, اور
> ایجنٹ کی اجازتیں استعمال کرتا ہے۔ ایسے ایجنٹ کو کبھی آپٹیمائز نہ کریں جس کے ٹولز کسی
> حقیقی سسٹم میں کچھ لکھتے، بھیجتے یا حذف کرتے ہوں۔ اس سبق کے ٹولز صرف فرضی، میموری میں موجود ڈیٹا پڑھتے ہیں۔

---

## 1۔ Optimizer کیا کرتا ہے (اور کیا نہیں کرتا)

آپ optimizer کو دیتے ہیں **ایک بنیادی کنفیگریشن** (یعنی وہ کنفیگریشن جو آپ کا ایجنٹ آج لوڈ کرتا ہے)، ایک **ڈیٹاسیٹ**
(جانچ کے ساتھ کام), **تشخیص کنندگان** (اسکور کرنے کا طریقہ) اور ایک **ہدف**. اس کے بعد یہ ایک سلسلہ چلاتا ہے:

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
| **ٹول کی وضاحتیں** اور پیرامیٹر کی وضاحتیں (`tools.json`) | ٹول کی منطق، پیرامیٹر کی اقسام، ڈیفالٹس اور لازمی فیلڈز |
| **اسکلز** (ایک `skills/` فولڈر، صرف ہوسٹڈ ایجنٹس کے لیے؛ اس سبق میں استعمال نہیں ہوتا) | آپ کا ڈیٹا، نالج سورسز یا انفراسٹرکچر |
| **ماڈل** (صرف اس صورت میں جب آپ اسے تلاش کے لیے دوسرے ڈیپلائمنٹس دیں `--target-model`) | ڈیٹاسیٹ اور تشخیص کنندگان |

آپ کا ایجنٹ کال کرتا ہے `load_config()` اسٹارٹ اپ پر۔ کوئی رن فعال نہ ہو تو یہ بنیادی کنفیگریشن واپس کرتا ہے؛ رن کے دوران
سروس *اسی کوڈ* کو امیدوار کے ساتھ چلاتی ہے، اس لیے امیدوار آزمانے کے لیے آپ کوڈ میں کبھی ترمیم نہیں کرتے۔

### کون سی قسم کا ایجنٹ؟

Learn کے جائزے میں کہا گیا ہے کہ **پرامپٹ ایجنٹس** Foundry پورٹل سے آپٹیمائز کیے جاتے ہیں، (یعنی **Optimize**
ٹیب سے،) اور **ہوسٹڈ ایجنٹس** Azure Developer CLI سے۔ اس سبق میں CLI استعمال ہوتی ہے، اس لیے ہدف
ایک چھوٹا **ہوسٹڈ ایجنٹ**. ہے۔ پرامپٹ ایجنٹس میں کوڈ کی تبدیلی درکار نہیں ہوتی، اور پورٹل جمع کرانے سے پہلے لاگت کا تخمینہ دکھاتا ہے
اس لیے بعد میں پرامپٹ ایجنٹ کے لیے پورٹل آزمانا ایک اچھا خیال ہے
([فوری آغاز: پرامپٹ ایجنٹ کو آپٹیمائز کریں](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### آپٹیمائز کریں، خود ترمیم کریں، یا تشخیص کریں؟

| صورتِ حال | استعمال کریں |
| --- | --- |
| آپ کو ابھی معلوم نہیں کہ ایجنٹ اچھا ہے یا نہیں | پہلے ایک [سبق 3](../lesson-3-agent-evals/README.md) کی تشخیص کریں۔ قابلِ اعتماد بنیادی نتیجے کے بغیر آپٹیمائزیشن پر پیسہ ضائع ہوتا ہے۔ |
| ایک واضح خامی (غلط لہجہ، ایک اصول کی کمی) | خود ہدایات میں ترمیم کریں۔ یہ تیز اور مفت ہے۔ |
| کاموں میں کئی چھوٹی کمزوریاں ہیں، یا آپ کئی نئے مسودوں اور ماڈلز کو منصفانہ طور پر آزمانا چاہتے ہیں | optimizer استعمال کریں: یہ ہر امیدوار کو ایک ہی ڈیٹاسیٹ پر آزماتا ہے۔ |
| کمزوری ٹول کے کوڈ، ڈیٹا یا بازیافت میں ہے | کوڈ یا ڈیٹا درست کریں۔ Optimizer صرف وہی تبدیل کرتا ہے جو ماڈل پڑھتا ہے۔ |
| ایجنٹ پہلے ہی اعلیٰ اسکور کے قریب ہے | فائدہ حاصل کرنے کو کچھ نہیں: Learn کے مطابق 0.03 سے کم اضافہ "شور" ہے۔ |

---

## 2۔ نمونہ: جان بوجھ کر کمزور آن بورڈنگ ایجنٹ

`onboarding-agent/` ایک فرضی کمپنی کے لیے ایک چھوٹا ہوسٹڈ ایجنٹ ہے (Contoso)۔ اس میں تین
صرف پڑھنے والے ٹولز (ساتھیوں کو تلاش کرنا، سیکھنے کا راستہ تلاش کرنا، چیک لسٹ حاصل کرنا)ہیں۔ اس کی بنیادی کارکردگی کمزور ہے
تاکہ optimizer کے پاس درست کرنے کے لیے کچھ ہو:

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

`main.py` مکمل انٹیگریشن یہ ہے:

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

چونکہ بنیادی ہدایات میں "دس الفاظ یا اس سے کم" کہا گیا ہے، ایجنٹ چیک لسٹ درج نہیں کر سکتا یا
کام کرنے والا کوڈ واپس نہیں دے سکتا، اس لیے ہر کام کے `ground_truth` معیار کے مطابق تکمیل کا اسکور کم ہے۔ یہی وہ خلا ہے جسے optimizer پُر کرتا ہے۔

### ڈیٹاسیٹ

ڈیٹاسیٹ، **JSONL**: فارمیٹ میں ہوتا ہے؛ ہر سطر میں ایک کام اور ایک منفرد `name`، ایک `query`، اور اختیاری کام کی سطح کا
`criteria` (ہوتا ہے، جو ہر ایک `name` کے ساتھ ایک مخصوص، قابلِ جانچ `instruction`)رکھتا ہے۔ آپ کے منتخب کردہ تشخیص کنندگان ہر
کام پر چلتے ہیں؛ معیار ہر کام کے لیے اضافی جانچ فراہم کرتا ہے۔

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

سیکھنے کے دوران اسے 3 سے 10 کاموں تک محدود رکھیں۔ کنارے کے معاملات شامل کریں (مثلاً نامعلوم موضوع یا دائرۂ کار سے باہر کی
درخواست)، کیونکہ کمزور ہدایات ایسی ہی صورتوں میں ناکام ہوتی ہیں۔

---

## 3۔ عملی مشق

سب کچھ یہاں سے چلائیں `lesson-9-agent-optimizer`۔ ایک **نیا، منفرد ایجنٹ نام**. استعمال کریں۔ Foundry ایجنٹس
ایک پروجیکٹ کے اندر نام کے لحاظ سے منفرد ہوتے ہیں، اس لیے نام دوبارہ استعمال کرنے سے اسی ایجنٹ کا نیا ورژن بنتا ہے۔

### مرحلہ 1۔ azd پروجیکٹ بنائیں اور بنیادی ایجنٹ ڈیپلائے کریں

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

*مشاہدہ: بنیادی ایجنٹ مختصر جواب دیتا ہے، دس الفاظ یا اس سے کم میں.*

> اگر `init` بتائے کہ آپ لاگ اِن نہیں ہیں یا GitHub سے ٹیمپلیٹ کلون کرنے کی کوشش کرے، تو اسے
> کسی git ریپوزٹری کے اندر (یعنی اس کورس کے اپنے کلون میں) چلائیں اور دوبارہ کوشش کریں؛ `--debug` کے ساتھ یہ ہمارے لیے کامیاب رہا،
> جبکہ سادہ کال کامیاب نہ ہوئی۔ یہ ہمارے ماحول میں سائن اِن کی ایک غیر مستقل خرابی تھی، نہ کہ دستاویزی رویہ۔

### مرحلہ 2۔ Optimizer چلائیں

سب سے سادہ طریقے میں ڈیٹاسیٹ اور تشخیص کنندگان براہِ راست فراہم کیے جاتے ہیں۔ `builtin.task_adherence` فیصلہ کرتا ہے
کہ آیا ایجنٹ نے مطلوبہ کام کیا؛ `builtin.response_completeness` ہر جواب کا موازنہ
قطار کے `ground_truth`سے کرتا ہے، جس سے بنیادی ایجنٹ کا حد سے زیادہ مختصر ہونا ظاہر ہوتا ہے۔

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
| `--evaluator` | ایک بلٹ اِن یا حسبِ ضرورت تشخیص کنندہ۔ مزید شامل کرنے کے لیے فلیگ دوبارہ استعمال کریں۔ |
| `--eval-model` | وہ ماڈل جو **اسکور** جوابات کرتا ہے۔ |
| `--optimize-model` | وہ ماڈل جو **تیار** امیدوار کرتا ہے (`gpt-5.1` اس کورس میں)لازمی ہے۔ |
| `--goal` | `improve_quality` (ڈیفالٹ) یا `reduce_cost`. |
| `--max-candidates` | تیار کیے جانے والے امیدواروں کی تعداد۔ Learn کے مطابق 2 امیدواروں میں تقریباً 5 سے 10 منٹ لگتے ہیں؛ ڈیفالٹ تعداد 5 ہے۔ |
| `--target-model` | سروِنگ ماڈل کے طور پر تلاش کرنے کے لیے دوسرے ڈیپلائمنٹس۔ اسے `--goal reduce_cost`کے ساتھ استعمال کریں۔ ایجنٹ کے موجودہ ماڈل جیسا ماڈل خارج کر دیا جاتا ہے۔ |
| `--no-wait` | جمع کرائیں اور انتظار کرنے کے بجائے آپریشن ID واپس حاصل کریں۔ |

> `azd` 1.40.2 میں `azure.ai.agents` 1.3.1 **پرانے ایجنٹ کو مسترد کرتا ہے `eval.yaml`**. اگر آپ کے
> پرانے نوٹس میں اس کا ذکر ہو تو، `azd ai eval init` (دیکھیں
> [تشخیصی ڈیٹاسیٹ اور تشخیص کنندگان بنائیں](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> اور `--eval <name>`پاس کریں، یا آپٹیمائزیشن کی درخواست والی فائل کے ساتھ `--config` استعمال کریں۔

### مرحلہ 3۔ رن دیکھیں

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 کاموں پر 2 امیدواروں کے لیے ایک رن میں تقریباً 8 سے 16 منٹ لگتے ہیں۔ اگر توثیق مکمل ہونے سے پہلے تلاش رک جائے تو امیدوار `-`
دکھا سکتا ہے؛ رن پھر بھی کامیاب ہو جاتا ہے۔

### مرحلہ 4۔ کسی امیدوار کا جائزہ لیں

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### مرحلہ 5۔ کامیاب امیدوار لاگو کریں، فرق کا جائزہ لیں، دوبارہ ڈیپلائے کریں

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` امیدوار کو یہاں لکھتا ہے `.agent_configs/<candidate-id>/` اور `azd deploy` اسے ڈیپلائے کرتا ہے۔
`azd ai agent optimize deploy --candidate <candidate-id>` ورژن براہِ راست
API کے ذریعے بناتا ہے، آپ کی فائلوں کو چھوئے بغیر۔ Learn تجویز کرتا ہے کہ `apply` پھر `deploy` کسی فوری
ٹیسٹ سے آگے کے کاموں کے لیے، کیونکہ اس طرح تبدیلی کا جائزہ لیا جا سکتا ہے اور اسے سورس کنٹرول میں رکھا جا سکتا ہے۔

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### مرحلہ 6۔ بنیادی اور آپٹیمائز کردہ نتائج کا موازنہ کریں

وہی سوال دوبارہ invoke کریں اور مرحلہ 1 سے موازنہ کریں۔

### مرحلہ 7۔ رنز کا انتظام کریں

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` صرف اسی وقت کام کرتا ہے جب جاب قطار میں ہو یا جاری ہو۔ `download` ایسی فائل حاصل کرتا ہے جسے امیدوار
متعین کرتا ہے (مثلاً ٹریس تجزیے کی رپورٹ)؛ راستے یہاں سے حاصل کریں
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4۔ نتائج پڑھیں

توثیق کے دوران کیا گیا حقیقی رن (8 کام، 2 تشخیص کنندگان، `--max-candidates 2`، تقریباً 16 منٹ):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

اسے پڑھنے کا طریقہ:

- اسکور 0.0 سے 1.0 تک کے متعدد پیمانوں کا مجموعہ ہے۔ Learn، 0.03 سے کم اضافے کو غیر اہم سمجھتا ہے۔ یہ اضافہ
  (+0.28) نمایاں ہے، لیکن صرف **8 کاموں**, پر، اس لیے اسے اشارہ سمجھیں، ثبوت نہیں۔
- **فی کام لاگت** اہمیت رکھتی ہے۔ فاتح، بنیادی معیار کے مقابلے میں فی کام تقریباً 2.7 گنا زیادہ مہنگا ہے۔
- **تعیناتی سے پہلے فرق کا جائزہ لیں.** فاتح ہدایات ایک سطر سے بڑھ کر تقریباً 66 سطروں کی ہو گئیں
  اور ان میں ڈیٹاسیٹ سے لیے گئے اقتباسی نام اور جوابات شامل ہیں۔ یہ **آپ کے ٹیسٹ سیٹ پر حد سے زیادہ فٹ ہونا**.
  لاگو کیے گئے ایجنٹ کو ان کاموں پر دوبارہ آزمائیں جو آپٹمائزر نے کبھی نہیں دیکھے (ایک الگ رکھی گئی فائل، یا سبق 3 کی
  جانچ) اسے جاری کرنے سے پہلے۔
- اگر ہر امیدوار کا اسکور بنیادی معیار سے کم ہو تو تعیناتی نہ کریں۔ یہ بھی ایک درست نتیجہ ہے۔
- جب بنیادی معیار کا اسکور پہلے ہی 1.0 ہو، تو کام جلد ختم ہو جاتا ہے ("تمام امیدوار پہلے ہی حاصل کر لیتے ہیں
  کامل اسکور"). توثیق کے دو مراحل میں یہ بات سامنے آئی: ایک ایسا بنیادی معیار جو پہلے ہی جانچنے والے کے معیار پر پورا اترتا ہو
  آپٹمائزر کو بہتر بنانے کے لیے کچھ نہیں دیتا، اس لیے ڈیٹاسیٹ کو مشکل بنائیں یا آپٹمائز کرنا چھوڑ دیں۔

توثیق سے حاصل ہونے والے عملی نتائج:

- `builtin.task_adherence` اکیلے ہی ایک مختصر بنیادی معیار کو 1.0 اسکور دیا، کیونکہ ایجنٹ نے واقعی اپنی
  ہی ہدایت پر عمل کیا۔ شامل کرنے سے `builtin.response_completeness` اور ہر قطار کے لیے ایک `ground_truth` نے وہ کمزوری
  سامنے لائی۔ ایسے جانچ کار منتخب کریں جو اسی چیز کی پیمائش کریں جسے آپ بہتر بنانا چاہتے ہیں۔
- ڈاؤن لوڈ کیے گئے فی کام نتائج میں، جانچ کار کی وجوہات میں کام کی سطح کے
  `criteria`کا حوالہ نہیں تھا، اس لیے صرف ان پر بھروسا نہ کریں؛ استعمال کریں `ground_truth` اور جانچ کار۔
- ایک رَن میں، صرف ٹولز والے امیدوار کا اسکور بنیادی معیار سے کم تھا۔ امیدوار بدتر بھی ہو سکتے ہیں۔
- `apply` لکھتا ہے `.agent_configs/<candidate>/`، ایک `baseline_opt_<job>` بیک اپ فولڈر بناتا ہے، اور
  `OPTIMIZATION_CANDIDATE_ID` کو سروس کے تحت سیٹ کرتا ہے `env` میں `azure.yaml`، اسی طرح
  `load_config()` موزوں امیدوار منتخب کرتا ہے `azd deploy <service-name>`.
- CLI دوبارہ لکھتا ہے `metadata.yaml` کلید کے ذریعے `tool_file` (واحد).
- `azd ai agent init` نے آپ کے پروجیکٹ کا endpoint اس میں لکھ دیا `azure.yaml`؛ اس فائل کو سورس کنٹرول سے باہر رکھیں۔

---

## صفائی

آپٹمائزر کے رَنز آپ کے پروجیکٹ میں وسائل چھوڑ جاتے ہیں۔ کام مکمل ہونے پر انہیں حذف کریں:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

اسے azd پروجیکٹ فولڈر سے چلائیں۔ `<service-name>` کلید ہے، جو `services:` کے تحت `azure.yaml`,
موجود ہے، اور یہ تعینات ایجنٹ کے `name:`سے مختلف ہو سکتی ہے۔ azd ایسے ایجنٹ کا نام قبول نہیں کرتا جو
سروس کا نام بھی نہ ہو۔ رکھیں `--force` ایجنٹ چلائے جانے کے بعد: اس کے بغیر سروس
HTTP 409 کا جواب دے سکتی ہے، کیونکہ سیشنز حذف کرنے میں رکاوٹ بنتے ہیں۔

صرف ایجنٹ ہی تخلیق نہیں ہوتا۔ ہر جاب ایک **جانچ**
(`agent_optimization_eval_...`)بھی رجسٹر کرتا ہے، ایک `opt-inline-...` **ڈیٹاسیٹ**, اور ایک `eval-data-<timestamp>`
ہر جانچ کے رَن کے لیے ڈیٹاسیٹ۔ اس سبق کی توثیق میں، تین جابز نے 3 جانچیں اور
43 ڈیٹاسیٹس (40 جانچ کے رَن)چھوڑے۔ جانچ کے کمانڈز `azure.ai.evaluations`
ایکسٹینشن سے آتے ہیں اور ڈیٹاسیٹ کے کمانڈز الگ `azure.ai.dataset` ایکسٹینشن سے۔ دونوں
**بیٹا**, ہیں، اور `microsoft.foundry` پیکیج میں ان میں سے کوئی شامل نہیں۔ انہیں انسٹال کریں، پھر
azd پروجیکٹ فولڈر سے باقی چیزیں حذف کریں:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

جانچ حذف کرنے سے اس کے رَنز تو حذف ہو جاتے ہیں، مگر ڈیٹاسیٹس نہیں؛ اس لیے دونوں حذف کریں۔ `eval-data-`
کا سابقہ دوسرے `azd ai eval` ورک فلو کے چھوڑے ہوئے ڈیٹاسیٹس کے لیے بھی استعمال ہوتا ہے، مثلاً
[سبق 13](../lesson-13-agent-cicd/README.md)میں، اس لیے سابقے کے ذریعے حذف کرنے سے پہلے ڈیٹاسیٹ کھولیں اور اس کی قطاریں اور تخلیق کا
وقت دیکھیں۔ ورژن 1.3.1 میں `optimize delete` کمانڈ موجود نہیں، اس لیے جابز
`optimize list` کی سرگزشت میں رہتی ہیں۔

---

## مسائل کا حل

| علامت | ممکنہ وجہ | حل |
| --- | --- | --- |
| `optimize` HTTP 400 واپس کرتا ہے | پیش نظارہ کے لیے سبسکرپشن کی اجازت نہیں | رسائی کے لیے اپنے Microsoft رابطے سے پوچھیں (Learn). |
| `legacy optimization/eval configuration is not supported` | ایک پرانا ایجنٹ `eval.yaml` یا ایک `--config` فائل جس میں سرفہرست سطح کی `agent` کلید ہو | فلیگز استعمال کریں، `--eval`یا موجودہ آپٹمائزیشن درخواست کی فائل استعمال کریں۔ |
| `a dataset is required` / `at least one evaluator is required` | موجود نہیں `--dataset` یا `--evaluator` | دونوں فراہم کریں۔ |
| `optimization_model ... required` | نہیں `--optimize-model` | تعینات شدہ `gpt-5.1` ماڈل فراہم کریں۔ |
| آغاز کے وقت کوئی کنفیگ نہیں ملی | `.agent_configs/baseline` تعینات نہیں ہے | فولڈر کو `main.py` کے ساتھ رکھیں اور اسے `.agentignore`. |
| جاب اٹکی ہوئی ہے | سروس کا مسئلہ | `azd ai agent optimize cancel <operation-id>` اور دوبارہ کوشش کریں۔ |
| HTTP 429 | مشترکہ ماڈل کوٹا | انتظار کریں اور دوبارہ کوشش کریں؛ کم قطاریں اور امیدوار استعمال کریں۔ |

---

## ماخذ

- [ایجنٹ آپٹمائزر کیا ہے؟](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [اپنے ایجنٹ کو آپٹمائزر کے لیے تیار کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [ایجنٹ کی ہدایات، مہارتوں، ٹولز اور ماڈلز کو آپٹمائز کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [جانچ کا ڈیٹاسیٹ اور جانچ کار بنائیں](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [ایجنٹ آپٹمائزر کی لاگت اور ٹوکن کا استعمال](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [فوری آغاز: ہوسٹ کیے گئے ایجنٹ کو آپٹمائز کریں](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## اگلے اقدامات

- واپس جائیں [سبق 3: ایجنٹ کی جانچ](../lesson-3-agent-evals/README.md) زیادہ مؤثر جانچ کار بنانے کے لیے۔
- آگے بڑھیں: [سبق 12: پروڈکشن کی نگرانی](../lesson-12-production-monitoring/README.md) پروڈکشن میں آپٹمائز کیے گئے ایجنٹ کی نگرانی کے لیے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->