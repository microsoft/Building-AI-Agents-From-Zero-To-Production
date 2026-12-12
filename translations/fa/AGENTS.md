# AGENTS.md

راهنمای عامل‌های کدنویسی هوش مصنوعی (و مشارکت‌کنندگان انسانی) که در این مخزن
کار می‌کنند. اگر عامل خودکاری هستید که در اینجا تغییراتی ایجاد می‌کند، ابتدا این فایل را بخوانید و از آن پیروی کنید.

## این مخزن چیست

**ساخت عامل‌های هوش مصنوعی از صفر تا مرحلهٔ تولید** یک دورهٔ آموزشی مایکروسافت است. این دوره به توسعه‌دهندگان آموزش می‌دهد
چگونه عامل‌های هوش مصنوعی را طراحی کنند، بسازند، ارزیابی کنند، مستقر کنند و اداره کنند؛ با استفاده از **Microsoft Foundry** و
**Microsoft Agent Framework (MAF)**. محتوا به‌صورت مجموعه‌ای از درس‌ها سازمان‌دهی شده است که هرکدام شامل یک
`README.md` و نمونه‌های قابل اجرای Python هستند.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

اسناد ریشه: `README.md` (از اینجا شروع کنید), `MIGRATION-GUIDE.md` (جزئیات مهاجرت SDK), `CHANGELOG.md`.

## قواعد طلایی

1. **هرگز اسرار را ثبت نکنید.** فقط `*.env.example` فایل‌ها پیگیری می‌شوند؛ فایل‌های واقعی `.env` نادیده گرفته می‌شوند و در git ثبت نمی‌شوند. نشانی‌های پایانه، کلیدها، توکن‌ها یا رشته‌های اتصال را در نمونه‌ها یا اسناد به‌صورت ثابت وارد نکنید.
   نادیده گرفته می‌شوند و در git ثبت نمی‌شوند. نشانی‌های پایانه، کلیدها، توکن‌ها یا رشته‌های اتصال را در نمونه‌ها یا اسناد به‌صورت ثابت وارد نکنید.
2. **به این موارد دست نزنید `translations/` یا `translated_images/`.** این‌ها به‌طور خودکار توسط یک اقدام GitHub برای ترجمه تولید می‌شوند. هرگز آن‌ها را دستی ویرایش نکنید؛ تغییرات منبع را فقط در فایل‌های درسِ سطح بالا اعمال کنید.
   اقدام GitHub برای ترجمه. هرگز آن‌ها را دستی ویرایش نکنید؛ تغییرات منبع را فقط در فایل‌های درسِ سطح بالا اعمال کنید.
   فایل‌ها.
3. **از مدل‌های منسوخ استفاده نکنید.** از **`gpt-5.1`** برای گفت‌وگو/برای ارزیابی و **`gpt-5-codex`** برای کدنویسی استفاده کنید.
   مدلی **را** معرفی نکنید `gpt-4o`, `gpt-4.1`، یا هیچ مدل بازنشسته‌ای را، و از *GitHub Models*
   (که در ۳۰ ژوئیهٔ ۲۰۲۶ بازنشسته شد) — همهٔ مدل‌ها از طریق Microsoft Foundry ارائه می‌شوند. مدل‌ها طبق
   [برنامهٔ منتشرشدهٔ Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   از تاریخ ۱۰ دسامبر ۲۰۲۶، `gpt-5-codex` در ۱۷ مارس ۲۰۲۷ و `gpt-5.1` در ۱۳ ژوئیهٔ ۲۰۲۷ بازنشسته می‌شود. اجرای هفتگی
   `check_model_lifecycle.py` ۱۸۰ روز زودتر هشدار می‌دهد و ۶۰ روز زودتر با خطا متوقف می‌شود. در این صورت،
   جایگزین را مستقر کنید، پیش‌فرض‌ها را تغییر دهید، `.env.example` فایل‌ها، `azure.yaml` و اسناد را با هم به‌روزرسانی کنید و پیش از ادغام، بررسی‌های زندهٔ
   درس‌ها را دوباره اجرا کنید.
4. **از سطح فعلی SDK استفاده کنید.** نمونه‌ها از بسته‌های مؤلفهٔ Agent Framework استفاده می‌کنند که نسخه‌هایشان در `requirements.txt`
   با `FoundryChatClient` و **Responses API**. الگوهای قدیمی‌تر
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` را دوباره معرفی نکنید.
5. **اصطلاحات را به‌روز نگه دارید**: *Microsoft Foundry* (نه «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *عامل میزبانی‌شده در خوشهٔ AKS خودتان (آوردن AKS خودتان، پیش‌نمایش)*.

## راه‌اندازی

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

پیش‌نیازها: **Python 3.12+**, ، **Azure CLI**, و دسترسی به یک **Microsoft Foundry** پروژه
با یک مدل از سری GPT-5 مستقرشده. فایل README هر درس پیش‌نیازهای خودش و متغیرهای محیطی
موردنیاز آن (را مشخص می‌کند (برای جزئیات به `.env.example` سطح درس مراجعه کنید، اگر موجود باشد).

## اجرای نمونه‌ها

بیشتر نمونه‌های درس ۲ یک نمونهٔ محلی از **DevUI** را روی پورتی اختصاصی اجرا می‌کنند (برای مثال ۸۰۹۰ تا ۸۰۹۶)؛
سرور A2A در درس ۷ روی درگاه ۹۰۰۰ گوش می‌دهد. برای دستور دقیق، docstring هر نمونه و فایل README آن را بررسی کنید/و شمارهٔ درگاه را ببینید. ازآنجاکه نمونه‌ها به نقاط پایانی زندهٔ Foundry متصل می‌شوند، به یک مقدار معتبر
و درگاه نیاز دارند. ازآنجاکه نمونه‌ها به نقاط پایانی زندهٔ Foundry متصل می‌شوند، به یک مقدار معتبر `.env` و `az login`.

## اعتبارسنجی تغییرات

از [دستورهای اعتبارسنجی در README](./README.md#validate-the-samples).
استفاده کنید. هر مجموعه‌آزمون قراردادی Python را در محیط مخصوص خودش اجرا کنید `requirements.txt`.

- **دروازهٔ ایستای بررسی (باید پیش از ثبت تغییرات موفق شود):** همهٔ نمونه‌ها را بایت‌کامپایل کنید.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  در Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **پیوندهای Markdown:** CI همهٔ فایل‌های Markdown منبع را با lychee بررسی می‌کند. لنگرهای محلی را به‌صورت آفلاین بررسی کنید
  و پیوندهای عمومی را با `.github/lychee.toml`.
- **آزمون‌های قراردادی آفلاین:** `tests/test_repository_contracts.py` ساخت را ناموفق می‌کند اگر یک azd
  `azure.yaml` به پروژه، نقطهٔ ورود یا Dockerfile ناموجودی اشاره کند، متغیری را بخواند که در هیچ README یا
  `.env.example` سندی ثبت نشده باشد، یا اگر مجموعه‌آزمونی در ماتریس CI وجود نداشته باشد. همچنین کد منبع را برای یافتن
  مدل‌های بازنشسته، کلاینت‌های قدیمی، نقاط پایانی GitHub Models و شناسه‌ها یا اسرار زنده بررسی می‌کند. پیام‌های آن
  نام فایل و قاعده را ذکر می‌کنند، نه مقدار تطبیق‌یافته را.
- **تعریف‌های azd و دستورهای مستندشده:** کار `manifests` CI افزونه‌های azd فهرست‌شده در
  را نصب می‌کند `.github/azd-extensions.txt`، اجرا می‌کند `azd ai agent doctor --local-only` روی هر `azure.yaml` موردی که
  پیدا کند، و اجرا می‌کند `python .github/scripts/check_azd_docs.py`که نمونه‌های Markdown و
  GitHub Actions `run:` را برای `azd` دستورها، زیر‌دستورها و پرچم‌هایی که در
  CLI نصب‌شده وجود ندارند بررسی می‌کند. درخواست‌های ادغام از نسخه‌های قفل‌شدهٔ azd و
  افزونه‌ها استفاده می‌کنند؛ برنامهٔ هفتگی هم جدیدترین نسخه را اجرا می‌کند (`azd ext install
  microsoft.foundry`)تا تغییرات بالادستی پیش از رسیدن به یادگیرندگان در آن آشکار شوند. برای مستثنا کردن نمونهٔ عمدی یک دستور بازنشسته،
  `docs-check: skip` را در خط پیش از بلوک کد قرار دهید.
  برای اجرای محلی، همان افزونه‌ها را نصب کنید و سپس اسکریپت را از ریشهٔ مخزن اجرا کنید.
- **چرخهٔ عمر مدل:** در برنامهٔ هفتگی و اجراهای دستی انجام می‌شود (نه در درخواست‌های ادغام، چون اطلاعات را از
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` می‌خواند. همهٔ نام‌های مدل استفاده‌شده در کد منبع را پیدا می‌کند
  و آن‌ها را با برنامهٔ بازنشستگی Learn مقایسه می‌کند. ۱۸۰ روز پیش از بازنشستگی هشدار می‌دهد و ۶۰ روز پیش از آن، یا پس از بازنشستگی مدل، با خطا متوقف می‌شود.
  مدل‌هایی که دوره استفاده از آن‌ها را ممنوع کرده است نادیده گرفته می‌شوند.
- **آزمون دود:** `.github/workflows/smoke-test-hosted-agent.yml` می‌تواند یک استقرار موجودِ میزبانی‌شده را فراخوانی کند،
  یک اعلان پیش‌فرض یا یک harness مدیریت‌شده (`workflow_dispatch` روی `main`؛ با OIDC).
  برای بررسی‌های درخواست ادغام به اعتبارنامه‌های Azure یا استقرار نیازی نیست. درس میزبانی AKS
  (درس ۸) فقط به‌صورت آفلاین پوشش داده می‌شود: با آزمون‌های واحد و `azd ai agent doctor --local-only`.

CI به‌طور خودکار فایل‌های `.py` را پیدا می‌کند و `azure.yaml` تعریف‌ها را بررسی می‌کند؛ بنابراین نمونه‌های جدید بدون ویرایش
گردش‌کار نیز پوشش داده می‌شوند. مجموعه‌آزمون جدید (که در یک `tests/` پوشهٔ کنار یک `requirements.txt`) قرار می‌گیرد، به یک ورودی در
`python-samples` ماتریس نیاز دارد؛ آزمون قراردادی تا زمان افزودن آن ناموفق می‌ماند. کدی را که باعث شکست
`py_compile`.

## قراردادهای ثبت تغییرات

- تغییرات کوچک و متمرکز را با پیام‌های روشن و دستوری ثبت کنید.
- در ثبت تغییراتِ تهیه‌شده با کمک عامل، سطر هم‌نویس را اضافه کنید:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- حافظه‌های پنهان تولیدشده، محیط‌های مجازی یا `.env` فایل‌ها را ثبت نکنید (همهٔ موارد نادیده‌گرفته‌شده توسط git هستند.).

## تغییرات مشخص را کجا اعمال کنیم

| تغییر | مکان |
|--------|----------|
| روایت دوره / متن درس | `lesson-*/README.md` (فقط منبع — هرگز `translations/`) |
| کد قابل اجرا | `lesson-*/**.py`, `setup_vector_store.py` |
| وابستگی‌ها | `requirements.txt` فایل‌ها (نسخه‌ها را قفل‌شده نگه دارید). Dependabot هر هفته به‌روزرسانی‌های گروه‌بندی‌شده را باز می‌کند؛ فقط زمانی آن‌ها را ادغام کنید که گردش‌کار اعتبارسنجی دوره موفق شود |
| مستندات متغیرهای محیطی | `.env.example`، در سطح درس `.env.example` |
| CI / دروازهٔ بررسی ایستا | `.github/workflows/` |
| مهارت‌های دوره برای دستیارهای هوش مصنوعی | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->