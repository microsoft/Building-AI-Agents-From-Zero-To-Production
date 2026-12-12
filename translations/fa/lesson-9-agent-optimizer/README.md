# درس ۹: بهینه‌سازی عامل خود با Agent Optimizer (پیش‌نمایش)

در [درس ۳](../lesson-3-agent-evals/README.md) شما یک عامل را اندازه‌گیری کردید. حالا به Microsoft
Foundry **اجازه می‌دهید آن را برایتان بهبود دهد**. « **بهینه‌ساز عامل** عامل شما را روی یک مجموعه آزمون کوچک اجرا می‌کند،
به پاسخ‌ها امتیاز می‌دهد، پیکربندی‌های بهتر پیشنهاد می‌کند، به آن‌ها هم امتیاز می‌دهد و می‌گوید کدام‌یک برنده شده است.
برنده را بررسی می‌کنید، آن را اعمال می‌کنید و دوباره مستقر می‌کنید.

> **پیش‌نمایش.** بهینه‌ساز عامل و فرمان `azd ai agent optimize` در **پیش‌نمایش هستند**
> (Microsoft Learn در ۱۰ دسامبر ۲۰۲۶ بررسی شد). این یعنی برای شما: فرمان‌ها، پرچم‌ها و خروجی ممکن است
> بین نسخه‌ها تغییر کنند؛
> [شرایط استفاده تکمیلی برای پیش‌نمایش‌های Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> اعمال می‌شود و ممکن است لازم باشد اشتراک شما برای استفاده از آن مجاز شده باشد (Learn خطای HTTP 400 را برای
> `optimize` با عنوان «اشتراک در فهرست مجاز نیست» ذکر می‌کند). نسخه‌های ابزار خود را ثابت نگه دارید و پیش از اتکا به یک پرچم، دوباره
> `azd ai agent optimize --help` را بخوانید. هر بار اجرا **مدل‌های شما و
> عامل شما را فراخوانی می‌کند**, و بنابراین هزینه دارد.

> **موارد اعتبارسنجی‌شده در این مخزن.** اجرای زنده در ۱۰ دسامبر ۲۰۲۶ با `azd` نسخه‌های 1.40.2 و
> `azure.ai.agents` 1.3.1: init، deploy، invoke، `optimize` (پرچم‌های مستقیم، `gpt-5.1` برای هر دو
> مدل، ۲ نامزد), `status`, `status --candidate`, `list`, `download`, `apply`، یک
> استقرار مجدد به‌علاوه فراخوانی برنده، و فرمان‌های پاک‌سازی (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **به‌صورت زنده تأیید نشده:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`، و `cancel` روی یک کار در حال اجرا
> (لغو یک کار پایان‌یافته خطا می‌دهد). آزمون‌های آفلاین، فرمان‌ها، پرچم‌ها و فایل‌های نمونه را بررسی می‌کنند.

## اهداف یادگیری

در پایان این درس می‌توانید:

- توضیح دهید بهینه‌ساز عامل چه چیزهایی را تغییر می‌دهد (دستورالعمل‌ها، توضیحات ابزارها، مدل) و چه چیزی را
  هرگز تغییر نمی‌دهد (کد شما، منطق ابزار، نوع پارامترها).
- یک عامل میزبانی‌شده را **برای بهینه‌ساز آماده کنید** با `load_config()` و یک پوشه `.agent_configs/baseline/` .
- یک مجموعه‌داده ارزیابی کوچک با معیارهای سطح‌وظیفه بنویسید و چرخه را اجرا کنید: مبنا، مجموعه‌داده،
  ارزیاب، هدف، نامزدها، وضعیت، اعمال یا استقرار، دانلود، لغو و فهرست‌کردن.
- جدول نتایج را بخوانید و تصمیم بگیرید که آیا افزایش امتیاز واقعی است یا نه.
- انتخاب کنید بین **بهینه‌سازی،**, **ویرایش دستی دستورالعمل‌ها** و **اجرای یک ارزیابی درس ۳**.

---

## پیش‌نیازها

1. [درس ۳](../lesson-3-agent-evals/README.md) (ارزیابی‌ها) و
   [درس ۴](../lesson-4-agentdeployment/README.md) (یک عامل میزبانی‌شده را از منبع مستقر کرده‌اید).
2. یک پروژه Microsoft Foundry در منطقه‌ای که
   [عامل‌های میزبانی‌شده در آن در دسترس هستند](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   بهینه‌سازی عامل‌های میزبانی‌شده در همه‌جا که عامل‌های میزبانی‌شده در دسترس‌اند ارائه می‌شود، به‌جز Norway East.
3. نقش‌ها: **Foundry User** در پروژه (برای استقرار، فراخوانی و اجرای بهینه‌سازی‌ها). ایجاد یک
   پروژه یا استقرار مدل به مجوزهای بیشتری نیاز دارد (Owner، یا Contributor به‌علاوه نقشی برای واگذاری نقش).
4. یک **`gpt-5.1` استقرار** در پروژه. در این درس از آن برای عامل، *مدل ارزیابی*
   (که پاسخ‌ها را امتیاز می‌دهد) و *مدل بهینه‌سازی* (که نامزدها را می‌نویسد)استفاده می‌شود. برای هر سه، از `gpt-5.1` استفاده کنید.
   پیش از برنامه‌ریزی بر اساس یک مدل، [برنامه بازنشستگی مدل](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   را بررسی کنید.
5. ابزارها: Azure CLI، (`az login`), **Azure Developer CLI (`azd`) 1.40.2** و افزونه،
   **`azure.ai.agents` 1.3.1** ، Python 3.12 به بالا. (`azd extension install azure.ai.agents`)هزینه
6. **یک اجرا با ۸ وظیفه، ۱ ارزیاب و ۲ نامزد، عامل را روی.** ۱ مبنا + ۲ نامزد
   (× ۸ ردیف ارزیابی می‌کند و داور به هر پاسخ امتیاز می‌دهد. فرمول برآورد Learn) در
   هزینه و میزان استفاده از توکن در Agent Optimizer [نه برآورد و نه عدد پورتال محدودیت هزینه نیستند. مواردی را که ایجاد می‌کنید حذف کنید؛](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   ببینید (پاک‌سازی
   [اول ایمنی](#clean-up)).

> **در طول اجرا، بهینه‌ساز.** ابزارهای عامل شما را واقعاً فراخوانی می‌کند **و با**, مجوزهای عامل. هرگز عاملی را بهینه‌سازی نکنید که ابزارهایش در یک
> سامانه واقعی چیزی می‌نویسند، ارسال یا حذف می‌کنند. ابزارهای این درس فقط داده‌های ساختگیِ درون‌حافظه‌ای را می‌خوانند.
> ۱. بهینه‌ساز چه کاری انجام می‌دهد

---

## و چه کاری انجام نمی‌دهد (به بهینه‌ساز یک)

مبنای **پیکربندی‌ای که عامل شما اکنون بارگذاری می‌کند** (، یک)مجموعه‌داده **وظایف همراه با بررسی‌ها**
(ارزیاب‌ها), **روش امتیازدهی** (و یک) هدف **می‌دهید. سپس این چرخه را تکرار می‌کند:**. تغییر می‌دهد

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| تغییر نمی‌دهد | دستورالعمل‌ها |
| --- | --- |
| **کد Python، چارچوب یا آداپتور میزبانی شما** (`instructions.md`) | توضیحات ابزار |
| **و توضیحات پارامتر** منطق ابزار، نوع پارامترها، مقادیر پیش‌فرض و فیلدهای الزامی (`tools.json`) | مهارت‌ها |
| **یک پوشه** (، فقط برای عامل‌های میزبانی‌شده؛ در این درس استفاده نمی‌شود `skills/` داده‌ها، منابع دانش یا زیرساخت شما) | مدل |
| **فقط اگر استقرارهای دیگری برای جست‌وجو در اختیارش بگذارید** (مجموعه‌داده و ارزیاب‌ها `--target-model`) | عامل شما در آغاز کار |

را فراخوانی می‌کند. وقتی هیچ اجرایی فعال نیست، مبنا را برمی‌گرداند؛ هنگام یک `load_config()` اجرا، سرویس
همان کد را *با یک نامزد اجرا می‌کند؛ بنابراین برای امتحان‌کردن آن نیازی به ویرایش کد ندارید.* کدام نوع عامل؟

### نمای کلی Learn می‌گوید

عامل‌های prompt **از طریق پورتال Foundry بهینه می‌شوند** ، از زبانه (Optimize **،**
و عامل‌های میزبانی‌شده) از طریق Azure Developer CLI. این درس از CLI استفاده می‌کند، پس هدف آن **یک عامل** میزبانی‌شده
کوچک است. عامل‌های prompt به تغییر کد نیاز ندارند و پورتال پیش از ارسال، برآورد هزینه را نشان می‌دهد؛ **به همین دلیل، بعداً امتحان‌کردن پورتال برای یک عامل prompt فکر خوبی است**. عامل‌های prompt به تغییر کد نیاز ندارند و پورتال پیش از ارسال، برآورد هزینه را نشان می‌دهد؛
به همین دلیل، بعداً امتحان‌کردن پورتال برای یک عامل prompt فکر خوبی است
([راهنمای شروع سریع: بهینه‌سازی عامل prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### بهینه‌سازی، ویرایش دستی یا ارزیابی؟

| موقعیت | از این استفاده کنید |
| --- | --- |
| هنوز نمی‌دانید عامل خوب است یا نه | ابتدا یک ارزیابی [درس ۳](../lesson-3-agent-evals/README.md) . بهینه‌سازی بدون مبنایی که به آن اعتماد دارید، هدر دادن پول است. |
| یک اشکال روشن (لحن نادرست، یک قانون جاافتاده) | دستورالعمل‌ها را خودتان ویرایش کنید. سریع‌تر و رایگان است. |
| ضعف‌های کوچک متعدد در وظایف، یا می‌خواهید چند بازنویسی و مدل را منصفانه امتحان کنید | بهینه‌ساز: هر نامزد را روی همان مجموعه‌داده آزمایش می‌کند. |
| ضعف در کد ابزار، داده یا بازیابی است | کد یا داده را اصلاح کنید. بهینه‌ساز فقط چیزی را تغییر می‌دهد که مدل می‌خواند. |
| عامل از پیش امتیاز بالایی دارد | چیزی برای بهبود نیست: از نظر Learn افزایش‌های کمتر از 0.03 «نویز» محسوب می‌شوند. |

---

## ۲. نمونه: یک عامل ورود به کارِ عمداً ضعیف

`onboarding-agent/` یک عامل میزبانی‌شده کوچک برای شرکتی ساختگی به نام (Contoso)است. این عامل سه ابزار
فقط‌خواندنی دارد (برای پیدا کردن همکاران، یافتن مسیر یادگیری و دریافت چک‌لیست). مبنای آن عمداً ضعیف است
تا بهینه‌ساز چیزی برای اصلاح داشته باشد:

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

`main.py` کل یکپارچه‌سازی است:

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

از آنجا که دستورالعمل‌های مبنا می‌گویند «ده واژه یا کمتر»، عامل نمی‌تواند چک‌لیست را فهرست کند یا
کد قابل‌اجرا برگرداند؛ بنابراین کامل‌بودن پاسخ در برابر هر `ground_truth` معیار پایین است. این همان شکافی است که بهینه‌ساز پر می‌کند.

### مجموعه‌داده

مجموعه‌داده، **JSONL**: است؛ در هر خط یک وظیفه با یک `name`شناسه یکتا، یک `query`، و در صورت نیاز معیارهای سطح‌وظیفه
`criteria` (که هرکدام یک `name` به‌علاوه یک معیار مشخص و قابل‌آزمون هستند `instruction`). ارزیاب‌هایی که انتخاب می‌کنید برای هر
وظیفه اجرا می‌شوند؛ معیارها بررسی‌های هر وظیفه را اضافه می‌کنند.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

هنگام یادگیری، آن را به ۳ تا ۱۰ وظیفه محدود کنید. موارد مرزی را هم بگنجانید (مثل موضوعی ناشناخته، یک درخواست خارج از محدوده
،)چون دستورالعمل‌های ضعیف در چنین مواردی شکست می‌خورند.

---

## ۳. تمرین عملی

همه‌چیز را از `lesson-9-agent-optimizer`اجرا کنید. از یک نام عامل **جدید و یکتا**. عامل‌های Foundry
درون یک پروژه بر اساس نام یکتا هستند؛ بنابراین استفاده دوباره از یک نام، نسخه جدیدی از آن عامل ایجاد می‌کند.

### گام ۱. پروژه azd را ایجاد و مبنا را مستقر کنید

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

*مشاهده‌شده: پاسخ‌های مبنا کوتاه و در ده واژه یا کمتر هستند.*

> اگر `init` گفت که وارد سیستم نشده‌اید یا تلاش کرد الگویی را از GitHub شبیه‌سازی کند، آن را درون
> یک مخزن git (نسخه شبیه‌سازی‌شده‌تان از این دوره) اجرا و دوباره امتحان کنید؛ با `--debug` برای ما کار کرد، درحالی‌که
> فراخوانی ساده کار نکرد. این مورد ناشی از ورود ناپایدار در محیط ما بود، نه رفتاری مستند.

### گام ۲. بهینه‌ساز را اجرا کنید

ساده‌ترین روش، مجموعه‌داده و ارزیاب‌ها را مستقیماً وارد می‌کند. `builtin.task_adherence` قضاوت می‌کند
که آیا عامل آنچه از او خواسته شده انجام داده است یا نه؛ `builtin.response_completeness` هر پاسخ را با
معیارهای ردیف `ground_truth`مقایسه می‌کند؛ همین مورد مبنای بیش‌ازحد کوتاه را آشکار می‌کند.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| پرچم | معنا |
| --- | --- |
| `--dataset` | یک فایل JSONL محلی یا یک مجموعه‌داده ثبت‌شده به‌عنوان `name:version`. |
| `--evaluator` | یک ارزیاب توکار یا سفارشی. برای افزودن ارزیاب‌های بیشتر، پرچم را تکرار کنید. |
| `--eval-model` | مدلی که پاسخ‌ها را **امتیازدهی** می‌کند. |
| `--optimize-model` | مدلی که نامزدها را **می‌نویسد** . (`gpt-5.1` در این دوره)الزامی است. |
| `--goal` | `improve_quality` (پیش‌فرض) یا `reduce_cost`. |
| `--max-candidates` | تعداد نامزدهایی که باید تولید شوند. طبق Learn: دو نامزد حدود ۵ تا ۱۰ دقیقه طول می‌کشد؛ مقدار پیش‌فرض ۵ است. |
| `--target-model` | استقرارهای دیگری که باید به‌عنوان مدل سرویس‌دهنده جست‌وجو شوند. آن را همراه با `--goal reduce_cost`به‌کار ببرید. مدلی که با مدل کنونی عامل یکسان باشد حذف می‌شود. |
| `--no-wait` | ارسال می‌کند و شناسه عملیات را به‌جای منتظرماندن برمی‌گرداند. |

> `azd` نسخه 1.40.2 با `azure.ai.agents` 1.3.1 **عامل قدیمی را رد می‌کند `eval.yaml`**. اگر یادداشت‌های
> قدیمی‌ترتان به آن اشاره می‌کنند، یک ارزیابی با `azd ai eval init` (ایجاد کنید؛ ببینید
> [ایجاد مجموعه‌داده ارزیابی و ارزیاب‌ها](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> و `--eval <name>`را وارد کنید، یا از `--config` به‌همراه یک فایل درخواست بهینه‌سازی استفاده کنید.

### گام ۳. اجرای بهینه‌سازی را زیر نظر بگیرید

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

اجرای ۲ نامزد روی ۸ وظیفه تقریباً ۸ تا ۱۶ دقیقه طول می‌کشد. اگر جست‌وجو پیش از پایان اعتبارسنجی متوقف شود، ممکن است نامزدی با وضعیت `-`
نمایش داده شود؛ بااین‌حال اجرا موفق خواهد بود.

### گام ۴. یک نامزد را بررسی کنید

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### گام ۵. برنده را اعمال کنید، تفاوت‌ها را بررسی کنید و دوباره مستقر کنید

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` نامزد را در `.agent_configs/<candidate-id>/` می‌نویسد و `azd deploy` آن را مستقر می‌کند.
`azd ai agent optimize deploy --candidate <candidate-id>` نسخه را مستقیماً از طریق API و بدون دست‌زدن به فایل‌هایتان ایجاد می‌کند. Learn توصیه می‌کند
و سپس `apply` را برای هر چیزی فراتر از یک `deploy` آزمون سریع به‌کار ببرید
، چون در این حالت می‌توان تغییر را بررسی کرد و آن را در کنترل نسخه نگه داشت.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### گام ۶. مبنا و نسخه بهینه‌شده را مقایسه کنید

همان پرسش را دوباره فراخوانی کنید و با گام ۱ مقایسه کنید.

### گام ۷. اجراها را مدیریت کنید

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` فقط وقتی کار در صف یا در حال اجراست کار می‌کند. `download` فایلی را دریافت می‌کند که یک نامزد
اعلام می‌کند (برای مثال، یک گزارش تحلیل ردگیری)؛ مسیرها را از
`status <operation-id> --candidate <candidate-id> --output json`.

---

## ۴. نتایج را بخوانید

اجرای واقعی از اعتبارسنجی (۸ وظیفه، ۲ ارزیاب، `--max-candidates 2`حدود ۱۶ دقیقه):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

روش خواندن نتایج:

- امتیاز ترکیبی‌ای بین ۰٫۰ تا ۱٫۰ است. Learn افزایش‌های کمتر از ۰٫۰۳ را نویز در نظر می‌گیرد. این افزایش
  (+0.28) زیاد است، اما فقط روی **۸ وظیفه**, به‌دست آمده؛ پس آن را نشانه بدانید، نه مدرک قطعی.
- **هزینه به‌ازای هر وظیفه** اهمیت دارد. هزینه برنده به‌ازای هر وظیفه حدود ۲٫۷ برابر خط پایه است.
- **پیش از استقرار، تفاوت‌ها را بررسی کنید.** دستورالعمل‌های برنده از یک خط به حدود ۶۶ خط افزایش یافتند
  و نام‌ها و پاسخ‌های نقل‌قول‌شده‌ای را دربر گرفتند که از مجموعه‌داده برداشته شده بودند. این یعنی **بیش‌برازش به مجموعه آزمون شما**.
  عاملِ اعمال‌شده را دوباره روی وظایفی بیازمایید که بهینه‌ساز ندیده است (یک فایل کنارگذاشته‌شده یا یک ارزیابی درس ۳
  ارزیابی) را پیش از انتشار انجام دهید.
- اگر امتیاز همه گزینه‌ها از خط پایه کمتر است، آن‌ها را مستقر نکنید. این هم نتیجه‌ای معتبر است.
- وقتی امتیاز خط پایه از قبل ۱٫۰ است، کار زودتر متوقف می‌شود («همه گزینه‌ها از قبل به امتیاز
  کامل رسیده‌اند»). این وضعیت در دو اجرای اعتبارسنجی دیده شد: خط پایه‌ای که از قبل داور را راضی می‌کند
  برای بهبود چیزی در اختیار بهینه‌ساز نمی‌گذارد؛ پس مجموعه‌داده را دشوارتر کنید یا از بهینه‌سازی صرف‌نظر کنید.

یافته‌های عملی حاصل از اعتبارسنجی:

- `builtin.task_adherence` به‌تنهایی به یک خط پایه موجز امتیاز ۱٫۰ داد، چون عامل دستورالعمل خودش را رعایت کرد. افزودن
  به‌علاوهٔ `builtin.response_completeness` و یک `ground_truth` برای هر ردیف بود که
  نقطه‌ضعف را آشکار کرد. ارزیاب‌هایی انتخاب کنید که همان چیزی را بسنجند که می‌خواهید بهبود دهید.
- در نتایج دانلودشدهٔ هر وظیفه، استدلال‌های داور به سطح وظیفه اشاره نمی‌کردند
  `criteria`؛ پس فقط به آن‌ها تکیه نکنید و از `ground_truth` و ارزیاب‌ها استفاده کنید.
- گزینه‌ای که فقط از ابزارها استفاده می‌کرد، در یکی از اجراها امتیاز کمتری از خط پایه گرفت. گزینه‌ها ممکن است بدتر باشند.
- `apply` می‌نویسد `.agent_configs/<candidate>/`، یک پوشهٔ `baseline_opt_<job>` پشتیبان می‌سازد و تنظیم می‌کند
  `OPTIMIZATION_CANDIDATE_ID` زیر سرویس `env` در `azure.yaml`؛ به این ترتیب
  `load_config()` پس از `azd deploy <service-name>`.
- رابط خط فرمان بازنویسی می‌کند `metadata.yaml` با استفاده از کلید `tool_file` (مفرد).
- `azd ai agent init` نشانی endpoint پروژهٔ شما را درون `azure.yaml`نوشت؛ آن فایل را از کنترل منبع خارج نگه دارید.

---

## پاک‌سازی

اجراهای بهینه‌ساز در پروژهٔ شما منابعی باقی می‌گذارند. پس از پایان کار، آن‌ها را حذف کنید:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

این فرمان را از پوشهٔ پروژهٔ azd اجرا کنید. `<service-name>` کلید زیر `services:` است `azure.yaml`,
که ممکن است با مورد استفاده‌شده در عامل مستقرشده متفاوت باشد `name:`. azd نام عاملی را که نام سرویس هم نباشد نمی‌پذیرد.
را نگه دارید `--force` پس از فراخوانی عامل: بدون آن، سرویس ممکن است پاسخ
HTTP 409 بدهد، چون نشست‌ها مانع حذف می‌شوند.

فقط عامل ایجاد نمی‌شود. هر کار همچنین یک مورد **ارزیابی**
(`agent_optimization_eval_...`)، یک `opt-inline-...` **مجموعه‌داده**, و یک `eval-data-<timestamp>`
مجموعه‌داده برای هر اجرای ارزیابی ثبت می‌کند. در اعتبارسنجی این درس، سه کار در مجموع ۳ ارزیابی و
۴۳ مجموعه‌داده (۴۰ اجرای ارزیابی)به‌جا گذاشتند. فرمان‌های ارزیابی از افزونهٔ `azure.ai.evaluations`
و فرمان‌های مجموعه‌داده از افزونهٔ جداگانهٔ `azure.ai.dataset` می‌آیند. هر دو در مرحلهٔ
**بتا**, هستند و بستهٔ `microsoft.foundry` هیچ‌کدام را شامل نمی‌شود. آن‌ها را نصب کنید و سپس موارد باقی‌مانده را
از پوشهٔ پروژهٔ azd حذف کنید:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

حذف یک ارزیابی، اجراهای آن را حذف می‌کند اما مجموعه‌داده‌هایش را نه؛ پس هر دو را حذف کنید. پیشوند `eval-data-`
برای مجموعه‌داده‌هایی هم استفاده می‌شود که گردش‌کارهای دیگر باقی می‌گذارند؛ برای نمونه در `azd ai eval` ؛ بنابراین مجموعه‌داده‌ای را باز کنید و ردیف‌ها و زمان ایجاد آن را بررسی کنید
[درس ۱۳](../lesson-13-agent-cicd/README.md)، پیش از اینکه آن را بر اساس پیشوند حذف کنید. در نسخهٔ ۱.۳.۱ فرمان
وجود ندارد؛ بنابراین کارها در `optimize delete` تاریخچه
`optimize list` می‌مانند.

---

## عیب‌یابی

| نشانه | علت احتمالی | راه‌حل |
| --- | --- | --- |
| `optimize` با خطای HTTP 400 برمی‌گردد | اشتراک برای پیش‌نمایش مجاز نیست | برای دریافت دسترسی با رابط مایکروسافت خود تماس بگیرید (Learn). |
| `legacy optimization/eval configuration is not supported` | عامل قدیمی `eval.yaml` یا یک فایل `--config` با کلید سطح بالای `agent` استفاده کنید | از پرچم‌ها، `--eval`یا از یک فایل درخواست بهینه‌سازی جدید استفاده کنید. |
| `a dataset is required` / `at least one evaluator is required` | وجود ندارد `--dataset` یا `--evaluator` | هر دو را وارد کنید. |
| `optimization_model ... required` | وجود ندارد `--optimize-model` | یک مدلِ مستقرشده را وارد کنید. `gpt-5.1` مدل. |
| هنگام راه‌اندازی پیکربندی‌ای پیدا نشد | `.agent_configs/baseline` مستقر نشده است | پوشه را کنار `main.py` نگه دارید و خارج از `.agentignore`. |
| کار گیر کرده است | مشکل سرویس | `azd ai agent optimize cancel <operation-id>` و دوباره تلاش کنید. |
| HTTP 429 | سهمیهٔ مشترک مدل | منتظر بمانید و دوباره تلاش کنید؛ از ردیف‌ها و گزینه‌های کمتری استفاده کنید. |

---

## منابع

- [بهینه‌ساز عامل چیست؟](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [عامل خود را برای بهینه‌سازی آماده کنید](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [دستورالعمل‌ها، مهارت‌ها، ابزارها و مدل‌های عامل را بهینه‌سازی کنید](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [مجموعه‌دادهٔ ارزیابی و ارزیاب‌ها را ایجاد کنید](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [هزینه و میزان استفاده از توکن در بهینه‌ساز عامل](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [راهنمای شروع سریع: بهینه‌سازی یک عامل میزبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## گام‌های بعدی

- بازگشت به [درس ۳: ارزیابی عامل‌ها](../lesson-3-agent-evals/README.md) برای ساخت ارزیاب‌های قوی‌تر.
- ادامه به [درس ۱۲: پایش در محیط عملیاتی](../lesson-12-production-monitoring/README.md) برای پایش عامل بهینه‌شده در محیط عملیاتی.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->