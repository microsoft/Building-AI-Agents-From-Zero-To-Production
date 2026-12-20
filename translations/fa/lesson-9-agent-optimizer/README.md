# درس 9: بهینه‌سازی عامل خود با Agent Optimizer (پیش‌نمایش)

در [درس 3](../lesson-3-agent-evals/README.md) یک عامل را ارزیابی کردید. حالا از Microsoft
Foundry **می‌خواهید آن را برایتان بهبود دهد**. عامل **بهینه‌ساز عامل** عامل شما را با مجموعه‌آزمایشی کوچکی اجرا می‌کند،
پاسخ‌ها را امتیازدهی می‌کند، پیکربندی‌های بهتری پیشنهاد می‌دهد، آن‌ها را هم امتیازدهی می‌کند و می‌گوید کدام‌یک برنده شده است.
برنده را بررسی می‌کنید، آن را اعمال می‌کنید و دوباره مستقر می‌کنید.

> **پیش‌نمایش.** بهینه‌ساز عامل و فرمان `azd ai agent optimize` در **پیش‌نمایش**
> (Microsoft Learn در ۱۰ دسامبر ۲۰۲۶ بررسی شد). این برای شما یعنی: فرمان‌ها، گزینه‌ها و خروجی ممکن است
> بین انتشارها تغییر کنند؛
> [شرایط استفاده تکمیلی برای پیش‌نمایش‌های Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> اعمال می‌شود و شاید لازم باشد اشتراک شما برای استفاده از آن مجاز باشد (در مستندات Learn خطای HTTP 400 برای
> `optimize` با متن «اشتراک در فهرست مجاز نیست» آمده است). نسخه‌های ابزارهای خود را ثابت نگه دارید و پیش از اتکا به هر گزینه، دوباره
> `azd ai agent optimize --help` را بخوانید. هر اجرا **از مدل‌های شما و
> عامل شما استفاده می‌کند**, و بنابراین هزینه دارد.

> **آنچه در این مخزن اعتبارسنجی شده است.** اجرای زنده در ۱۰ دسامبر ۲۰۲۶ با `azd` 1.40.2 و
> `azure.ai.agents` 1.3.1: init، deploy، invoke، `optimize` (گزینه‌های مستقیم، `gpt-5.1` برای هر دو
> مدل، ۲ نامزد), `status`, `status --candidate`, `list`, `download`, `apply`،
> استقرار مجدد به‌علاوه فراخوانی برنده و فرمان‌های پاک‌سازی (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **به‌صورت زنده تأیید نشده‌اند:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`و `cancel` در یک کارِ در حال اجرا
> (فرمان cancel برای کاری که تمام شده باشد خطا برمی‌گرداند). آزمون‌های آفلاین فرمان‌ها، گزینه‌ها و فایل‌های نمونه را بررسی می‌کنند.

## اهداف یادگیری

در پایان این درس می‌توانید:

- توضیح دهید که بهینه‌ساز عامل چه چیزهایی را تغییر می‌دهد: (دستورالعمل‌ها، توضیحات ابزارها، مدل) و چه چیزهایی را
  هرگز تغییر نمی‌دهد: (کد شما، منطق ابزارها، انواع پارامترها).
- یک عامل میزبانی‌شده را **برای بهینه‌سازی آماده کنید** با `load_config()` و یک پوشه `.agent_configs/baseline/` .
- یک مجموعه‌داده ارزیابی کوچک با معیارهای سطح وظیفه بنویسید و چرخه را اجرا کنید: خط مبنا، مجموعه‌داده،
  ارزیاب، هدف، نامزدها، وضعیت، اعمال یا استقرار، بارگیری، لغو و فهرست‌کردن.
- جدول نتایج را بخوانید و تصمیم بگیرید که آیا افزایش امتیاز واقعی است یا نه.
- انتخاب کنید بین **بهینه‌سازی،**, **ویرایش دستورالعمل‌ها به‌دست خودتان** و **اجرای ارزیابی درس 3**.

---

## پیش‌نیازها

1. [درس 3](../lesson-3-agent-evals/README.md) (ارزیابی‌ها) و
   [درس 4](../lesson-4-agentdeployment/README.md) (یک عامل میزبانی‌شده را از کد منبع مستقر کردید).
2. یک پروژه Microsoft Foundry در منطقه‌ای که
   [عامل‌های میزبانی‌شده در آن در دسترس باشند](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   بهینه‌سازی عامل میزبانی‌شده در همه‌جاهایی که عامل‌های میزبانی‌شده در دسترس‌اند ارائه می‌شود، به‌جز Norway East.
3. نقش‌ها: **Foundry User** در پروژه (برای استقرار، فراخوانی و اجرای بهینه‌سازی‌ها). ایجاد یک
   پروژه یا استقرار مدل به نقش‌های بیشتری نیاز دارد: (Owner، یا Contributor به‌همراه نقشی برای تخصیص نقش).
4. یک **`gpt-5.1` استقرار مدل** در پروژه. این درس از آن برای عامل، *مدل ارزیابی*
   (که پاسخ‌ها را امتیازدهی می‌کند،) و *مدل بهینه‌سازی* (که نامزدها را می‌نویسد، استفاده می‌کند). برای هر سه از `gpt-5.1` استفاده کنید.
   پیش از برنامه‌ریزی بر مبنای یک مدل، [برنامه بازنشستگی مدل](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   را بررسی کنید.
5. ابزارها: Azure CLI، (`az login`), **Azure Developer CLI (`azd`) 1.40.2** و افزونه
   **`azure.ai.agents` 1.3.1** ، Python 3.12 یا بالاتر. (`azd extension install azure.ai.agents`)هزینه
6. **یک اجرا با ۸ وظیفه، ۱ ارزیاب و ۲ نامزد، عامل را روی.** ۱ خط مبنا + ۲ نامزد
   (× ۸ ردیف ارزیابی می‌کند و داور به هر پاسخ امتیاز می‌دهد. فرمول برآورد Learn) در
   هزینه بهینه‌ساز عامل و میزان استفاده از توکن [آمده است. نه برآورد و نه عدد پورتال محدودکننده هزینه نیستند. مواردی را که ایجاد می‌کنید حذف کنید؛](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   برای دیدن (پاک‌سازی
   [به بخش](#clean-up)).

> **اول ایمنی.** در طول اجرا، بهینه‌ساز **ابزارهای عامل شما را واقعاً فراخوانی می‌کند**, و از
> مجوزهای عامل استفاده می‌کند. هرگز عاملی را بهینه نکنید که ابزارهایش چیزی را در یک سامانه
> واقعی بنویسند، بفرستند یا حذف کنند. ابزارهای این درس فقط داده‌های ساختگیِ درون‌حافظه‌ای را می‌خوانند.

---

## ۱. بهینه‌ساز چه کاری انجام می‌دهد (و چه کاری انجام نمی‌دهد)

شما این موارد را به بهینه‌ساز می‌دهید: **خط مبنا،** (پیکربندی‌ای که عامل شما اکنون بارگیری می‌کند)، یک **مجموعه‌داده،**
(وظایف همراه با بررسی‌ها،), **ارزیاب‌ها،** (روش امتیازدهی،) و یک **هدف**. . سپس چرخه‌ای را اجرا می‌کند:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| تغییر می‌دهد | تغییر نمی‌دهد |
| --- | --- |
| **دستورالعمل‌ها** (`instructions.md`) | کد Python، چارچوب یا آداپتور میزبانی شما |
| **توضیحات ابزارها** و توضیحات پارامترها (`tools.json`) | منطق ابزار، انواع پارامترها، مقادیر پیش‌فرض و فیلدهای الزامی |
| **مهارت‌ها** (یک `skills/` پوشه؛ فقط عامل‌های میزبانی‌شده، در این درس استفاده نمی‌شود) | داده‌ها، منابع دانش یا زیرساخت شما |
| **مدل** (فقط اگر استقرارهای دیگری برای جست‌وجو در اختیارش بگذارید `--target-model`) | مجموعه‌داده و ارزیاب‌ها |

عامل شما فراخوانی می‌کند `load_config()` هنگام راه‌اندازی. وقتی هیچ اجرایی فعال نباشد، خط مبنا را برمی‌گرداند؛ در طول یک
اجرا، سرویس *همان کد را* به یک نامزد متصل می‌کند، بنابراین برای امتحان‌کردن آن هرگز کد را ویرایش نمی‌کنید.

### کدام نوع عامل؟

نمای کلی Learn می‌گوید **عامل‌های مبتنی بر prompt** از پورتال Foundry بهینه‌سازی می‌شوند؛ (و **زبانه Optimize**
؛) و **عامل‌های میزبانی‌شده** با Azure Developer CLI بهینه‌سازی می‌شوند. این درس از CLI استفاده می‌کند، پس هدف،
یک عامل میزبانی‌شده **کوچک است.**. عامل‌های مبتنی بر prompt نیازی به تغییر کد ندارند و پورتال پیش از ارسال، برآورد هزینه را نشان می‌دهد
که دلیل خوبی است تا بعداً برای عامل مبتنی بر prompt، پورتال را امتحان کنید
([راهنمای شروع سریع: بهینه‌سازی یک عامل مبتنی بر prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### بهینه‌سازی، ویرایش دستی یا ارزیابی؟

| وضعیت | استفاده کنید از |
| --- | --- |
| هنوز نمی‌دانید عامل خوب عمل می‌کند یا نه | ابتدا یک ارزیابی [درس 3](../lesson-3-agent-evals/README.md) . بهینه‌سازی بدون خط مبنایی که به آن اعتماد دارید، پول را هدر می‌دهد. |
| یک اشکال روشن (لحن نادرست، یک قانونِ جاافتاده) | دستورالعمل‌ها را خودتان ویرایش کنید. سریع‌تر و رایگان است. |
| چندین ضعف کوچک در وظایف، یا می‌خواهید چند بازنویسی و مدل را منصفانه امتحان کنید | بهینه‌ساز: هر نامزد را با همان مجموعه‌داده می‌آزماید. |
| ضعف در کد ابزار، داده‌ها یا بازیابی است | کد یا داده‌ها را اصلاح کنید. بهینه‌ساز فقط چیزی را تغییر می‌دهد که مدل می‌خواند. |
| عامل از قبل امتیازی نزدیک به حداکثر دارد | چیزی برای بهبود نیست: Learn افزایش‌های کمتر از 0.03 را «نویز» می‌داند. |

---

## ۲. نمونه: یک عامل پذیرشِ عمداً ضعیف

`onboarding-agent/` یک عامل میزبانی‌شده کوچک برای شرکتی خیالی به نام (Contoso)است. این عامل سه
ابزار فقط‌خواندنی دارد: (پیداکردن همکاران، یافتن مسیر یادگیری و دریافت فهرست بررسی). خط مبنای آن در
هدف ضعیف است تا بهینه‌ساز چیزی برای اصلاح داشته باشد:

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

`main.py` تمام یکپارچه‌سازی در این است:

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

ازآنجاکه دستورالعمل‌های خط مبنا می‌گویند «ده واژه یا کمتر»، عامل نمی‌تواند فهرست بررسی را ارائه دهد یا
کد قابل‌اجرا برگرداند؛ بنابراین کامل‌بودن پاسخ در برابر `ground_truth` هر وظیفه امتیاز پایینی دارد. این همان شکافی است که بهینه‌ساز برطرف می‌کند.

### مجموعه‌داده

یک مجموعه‌داده شامل **JSONL**: است؛ در هر خط یک وظیفه با `name`منحصربه‌فرد، یک `query`و معیارهای اختیاریِ
`criteria` (هرکدام یک `name` به‌علاوه یک بررسی مشخص و قابل‌آزمون `instruction`)وجود دارد. ارزیاب‌هایی که انتخاب می‌کنید روی هر
وظیفه اجرا می‌شوند؛ معیارها بررسی‌های جداگانه‌ای را برای هر وظیفه اضافه می‌کنند.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

هنگام یادگیری، آن را به ۳ تا ۱۰ وظیفه محدود کنید. موارد مرزی را هم بگنجانید: (موضوع ناشناخته، درخواست خارج از محدوده
،)چون دستورالعمل‌های ضعیف در چنین مواردی شکست می‌خورند.

---

## ۳. تمرین عملی

همه‌چیز را از `lesson-9-agent-optimizer`اجرا کنید. از یک **نام عامل جدید و منحصربه‌فرد**. عامل‌های Foundry
درون یک پروژه بر اساس نام یکتا هستند؛ بنابراین استفاده دوباره از نام، نسخه جدیدی از همان عامل می‌سازد.

### مرحله ۱. پروژه azd را ایجاد و خط مبنا را مستقر کنید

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

*مشاهده‌شده: پاسخ‌های خط مبنا کوتاه و حداکثر ده‌کلمه‌ای هستند.*

> اگر `init` اعلام کرد وارد نشده‌اید یا خواست الگویی را از GitHub شبیه‌سازی کند، آن را درون
> یک مخزن git، (شبیه‌سازی‌شده از این دوره،) اجرا کنید و دوباره امتحان کنید؛ با `--debug` برای ما موفق شد، درحالی‌که
> فراخوانی ساده موفق نشد. این مشکل ناپایدار ورود در محیط ما بود، نه رفتاری که مستند شده باشد.

### مرحله ۲. بهینه‌ساز را اجرا کنید

ساده‌ترین روش این است که مجموعه‌داده و ارزیاب‌ها را مستقیماً وارد کنید. `builtin.task_adherence` قضاوت می‌کند
که آیا عامل خواسته را انجام داده است یا نه؛ `builtin.response_completeness` هر پاسخ را با معیارهای
ردیف `ground_truth`مقایسه می‌کند؛ همین مورد، خط مبنای بیش‌ازحد کوتاه را آشکار می‌کند.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| گزینه | معنا |
| --- | --- |
| `--dataset` | فایل JSONL محلی یا مجموعه‌داده ثبت‌شده به‌صورت `name:version`. |
| `--evaluator` | ارزیاب داخلی یا سفارشی. برای افزودن موارد بیشتر، گزینه را تکرار کنید. |
| `--eval-model` | مدلی که **به پاسخ‌ها** امتیاز می‌دهد. |
| `--optimize-model` | مدلی که **نامزدها را** می‌نویسد (`gpt-5.1` در این دوره). الزامی است. |
| `--goal` | `improve_quality` (پیش‌فرض) یا `reduce_cost`. |
| `--max-candidates` | تعداد نامزدهایی که باید ایجاد شوند. طبق Learn: دو نامزد حدود ۵ تا ۱۰ دقیقه زمان می‌برد؛ مقدار پیش‌فرض ۵ است. |
| `--target-model` | استقرارهای دیگری که به‌عنوان مدل ارائه‌کننده جست‌وجو شوند. آن را همراه با `--goal reduce_cost`استفاده کنید. مدلی که با مدل فعلی عامل یکی باشد حذف می‌شود. |
| `--no-wait` | ارسال می‌کند و شناسه عملیات را به‌جای منتظرماندن برمی‌گرداند. |

> `azd` در نسخه 1.40.2، `azure.ai.agents` 1.3.1 **عامل قدیمی را رد می‌کند `eval.yaml`**. اگر یادداشت‌های
> قدیمی‌ترتان به آن اشاره می‌کنند، با `azd ai eval init` (رجوع به
> [ایجاد مجموعه‌داده ارزیابی و ارزیاب‌ها](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> یک ارزیابی بسازید و `--eval <name>`را وارد کنید، یا از `--config` همراه با فایل درخواست بهینه‌سازی استفاده کنید.

### مرحله ۳. اجرای کار را زیر نظر بگیرید

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

اجرای ۲ نامزد روی ۸ وظیفه تقریباً ۸ تا ۱۶ دقیقه طول می‌کشد. اگر جست‌وجو پیش از پایان اعتبارسنجی متوقف شود، ممکن است نامزد `-`
را نشان دهد؛ بااین‌حال اجرا همچنان با موفقیت تمام می‌شود.

### مرحله ۴. یک نامزد را بررسی کنید

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### مرحله ۵. برنده را اعمال کنید، تفاوت‌ها را بررسی کنید و دوباره مستقر کنید

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` نامزد را در `.agent_configs/<candidate-id>/` می‌نویسد و `azd deploy` آن را مستقر می‌کند.
`azd ai agent optimize deploy --candidate <candidate-id>` نسخه را مستقیماً از طریق
API ایجاد می‌کند، بی‌آنکه فایل‌های شما را دست‌کاری کند. Learn توصیه می‌کند `apply` و سپس `deploy` را برای هر چیزی فراتر از یک
آزمون سریع به‌کار ببرید، چون در این صورت می‌توان تغییر را بررسی کرد و آن را در کنترل نسخه نگه داشت.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### مرحله ۶. خط مبنا و نسخه بهینه‌شده را مقایسه کنید

همان پرسش را دوباره فراخوانی کنید و پاسخ را با مرحله ۱ مقایسه کنید.

### مرحله ۷. اجراها را مدیریت کنید

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` فقط زمانی کار می‌کند که کار در صف یا در حال اجرا باشد. `download` فایلی را دریافت می‌کند که نامزد
معرفی می‌کند؛ (برای مثال، گزارش تحلیل ردگیری)؛ مسیرها را از
`status <operation-id> --candidate <candidate-id> --output json`.

---

## ۴. نتایج را بخوانید

اجرای واقعی از مرحله اعتبارسنجی (۸ وظیفه، ۲ ارزیاب، `--max-candidates 2`حدود ۱۶ دقیقه):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

نحوه خواندن آن:

- امتیاز ترکیبی از ۰٫۰ تا ۱ است. Learn افزایش‌های کمتر از ۰٫۰۳ را نویز در نظر می‌گیرد. این افزایش
  (+0.28) زیاد است، اما روی **۸ وظیفه**, است؛ پس آن را نشانه بدانید، نه مدرک قطعی.
- **هزینه به‌ازای هر وظیفه** اهمیت دارد. هزینه برنده به‌ازای هر وظیفه حدود ۲٫۷ برابر خط پایه است.
- **پیش از استقرار، تفاوت‌ها را بررسی کنید.** دستورالعمل‌های برنده از یک خط به حدود ۶۶ خط افزایش یافتند
  و نام‌ها و پاسخ‌های نقل‌قول‌شده از مجموعه‌داده را دربر گرفتند. این یعنی **بیش‌برازش به مجموعه‌آزمایی‌تان**.
  عاملِ اعمال‌شده را روی وظایفی که بهینه‌ساز هرگز ندیده است دوباره آزمایش کنید (یک فایل کنارگذاشته‌شده یا ارزیابی درس ۳
  را) پیش از انتشار انجام دهید.
- اگر امتیاز همه نامزدها از خط پایه کمتر است، استقرار نکنید. این نتیجه‌ای معتبر است.
- وقتی خط پایه از قبل امتیاز ۱٫۰ دارد، کار زود متوقف می‌شود («همه نامزدها از قبل به امتیازهای
  کامل می‌رسند»). دو اجرای اعتبارسنجی این را نشان دادند: خط پایه‌ای که از قبل معیار داور را برآورده می‌کند
  چیزی برای بهبود در اختیار بهینه‌ساز نمی‌گذارد؛ بنابراین مجموعه‌داده را دشوارتر کنید یا از بهینه‌سازی صرف‌نظر کنید.

یافته‌های عملی اعتبارسنجی:

- `builtin.task_adherence` به‌تنهایی به خط پایه‌ای مختصر امتیاز ۱٫۰ داد، چون عامل از دستورالعمل خودش پیروی کرد. افزودن
  به‌علاوهٔ `builtin.response_completeness` و یک `ground_truth` به‌ازای هر ردیف، همان چیزی است که
  ضعف را آشکار کرد. ارزیاب‌هایی انتخاب کنید که چیزی را بسنجند که می‌خواهید بهبود دهید.
- در نتایج دانلودشده به‌ازای هر وظیفه، استدلال‌های داور به سطح وظیفه اشاره نکردند
  `criteria`؛ پس تنها به آن‌ها تکیه نکنید و از `ground_truth` و ارزیاب‌ها استفاده کنید.
- نامزدِ فقط‌ابزارها در یکی از اجراها امتیاز کمتری از خط پایه گرفت. نامزدها ممکن است بدتر باشند.
- `apply` می‌نویسد `.agent_configs/<candidate>/`، یک پوشهٔ پشتیبان ایجاد می‌کند و `baseline_opt_<job>` را تنظیم می‌کند
  `OPTIMIZATION_CANDIDATE_ID` زیر سرویس `env` در `azure.yaml`؛ به این شکل
  `load_config()` نامزد را پس از `azd deploy <service-name>`.
- CLI بازنویسی می‌کند `metadata.yaml` با استفاده از کلید `tool_file` (مفرد).
- `azd ai agent init` نشانی پروژه‌تان را در `azure.yaml`نوشت؛ آن فایل را از کنترل نسخه خارج نگه دارید.

---

## پاک‌سازی

اجراهای بهینه‌ساز در پروژه‌تان منابعی باقی می‌گذارند. پس از پایان کار آن‌ها را حذف کنید:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

آن را از پوشهٔ پروژهٔ azd اجرا کنید. `<service-name>` کلید زیر `services:` در `azure.yaml`,
قرار دارد؛ این مقدار ممکن است با مقدار عاملِ مستقرشده تفاوت داشته باشد `name:`. azd نام عاملی را که نام سرویس هم نباشد نمی‌پذیرد. پس از فراخوانی عامل،
را نگه دارید `--force` ؛ بدون آن، سرویس ممکن است پاسخ دهد
HTTP 409، چون نشست‌ها مانع حذف می‌شوند.

تنها عامل ایجادشده نیست. هر کار همچنین یک **ارزیابی**
(`agent_optimization_eval_...`)، یک `opt-inline-...` **مجموعه‌داده**, و یک `eval-data-<timestamp>`
مجموعه‌داده برای هر اجرای ارزیابی ثبت می‌کند. در اعتبارسنجی این درس، سه کار در مجموع ۳ ارزیابی و
۴۳ مجموعه‌داده (۴۰ اجرای ارزیابی). دستورهای ارزیابی از افزونهٔ `azure.ai.evaluations`
و دستورهای مجموعه‌داده از افزونهٔ جداگانهٔ `azure.ai.dataset` می‌آیند. هر دو
**بتا**, هستند و بستهٔ `microsoft.foundry` هیچ‌کدام را شامل نمی‌شود. آن‌ها را نصب کنید، سپس موارد باقی‌مانده را
از پوشهٔ پروژهٔ azd حذف کنید:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

با حذف یک ارزیابی، اجراهای آن حذف می‌شوند اما مجموعه‌داده‌هایش باقی می‌مانند؛ پس هر دو را حذف کنید. پیشوند `eval-data-`
برای مجموعه‌داده‌هایی هم به کار می‌رود که گردش‌کارهای دیگر ایجاد می‌کنند `azd ai eval` ؛ برای نمونه در
[درس ۱۳](../lesson-13-agent-cicd/README.md)؛ بنابراین مجموعه‌داده‌ای را باز کنید و ردیف‌ها و زمان ایجاد آن را بررسی کنید
پیش از حذف بر اساس پیشوند. در نسخهٔ 1.3.1 دستور `optimize delete` وجود ندارد؛ بنابراین کارها در
`optimize list` تاریخچه باقی می‌مانند.

---

## عیب‌یابی

| نشانه | علت احتمالی | راه‌حل |
| --- | --- | --- |
| `optimize` HTTP 400 برمی‌گرداند | اشتراک برای پیش‌نمایش مجاز نیست | برای دسترسی با نمایندهٔ مایکروسافت خود تماس بگیرید (Learn). |
| `legacy optimization/eval configuration is not supported` | عامل قدیمی `eval.yaml` یا یک `--config` فایل با کلید سطح‌بالای `agent` دارد | از پرچم‌ها، `--eval`یا یک فایل درخواست بهینه‌سازی جدید استفاده کنید. |
| `a dataset is required` / `at least one evaluator is required` | مفقود است `--dataset` یا `--evaluator` | هر دو را وارد کنید. |
| `optimization_model ... required` | وجود ندارد `--optimize-model` | یک مدل مستقرشده را وارد کنید `gpt-5.1` . |
| هنگام راه‌اندازی پیکربندی‌ای پیدا نشد | `.agent_configs/baseline` مستقر نشده است | پوشه را کنار `main.py` نگه دارید و آن را بیرون از `.agentignore`. |
| کار متوقف شده است | مشکل سرویس | `azd ai agent optimize cancel <operation-id>` و دوباره تلاش کنید. |
| HTTP 429 | سهمیهٔ مشترک مدل | صبر کنید و دوباره تلاش کنید؛ از ردیف‌ها و نامزدهای کمتری استفاده کنید. |

---

## منابع

- [بهینه‌ساز عامل چیست؟](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [عامل خود را برای بهینه‌سازی آماده کنید](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [دستورالعمل‌ها، مهارت‌ها، ابزارها و مدل‌های عامل را بهینه کنید](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [یک مجموعه‌دادهٔ ارزیابی و ارزیاب‌ها ایجاد کنید](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [هزینه و میزان استفاده از توکن در بهینه‌ساز عامل](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [شروع سریع: بهینه‌سازی یک عامل میزبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## گام‌های بعدی

- بازگشت به [درس ۳: ارزیابی عامل](../lesson-3-agent-evals/README.md) برای ساخت ارزیاب‌های قوی‌تر.
- بروید به [درس ۱۲: پایش در محیط عملیاتی](../lesson-12-production-monitoring/README.md) تا عامل بهینه‌شده را در محیط عملیاتی زیر نظر بگیرید.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->