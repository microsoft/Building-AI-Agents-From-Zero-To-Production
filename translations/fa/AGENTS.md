# AGENTS.md

راهنمای عامل‌های کدنویسی هوش مصنوعی (و مشارکت‌کنندگان انسانی) در این مخزن. اگر یک
عامل خودکاری هستید که در اینجا تغییراتی ایجاد می‌کنید، ابتدا این فایل را بخوانید و از آن پیروی کنید.

## این مخزن چیست

**ساخت عامل‌های هوش مصنوعی از صفر تا مرحلهٔ تولید** یک دورهٔ آموزشی مایکروسافت است. این دوره به توسعه‌دهندگان می‌آموزد
که عامل‌های هوش مصنوعی را با استفاده از **Microsoft Foundry** طراحی، بسازند، ارزیابی کنند، مستقر کنند و به کار بگیرند
**Microsoft Agent Framework (MAF)**. محتوا در قالب دنباله‌ای از درس‌ها سازمان‌دهی شده است که هرکدام شامل یک
`README.md` و نمونه‌های Python قابل اجرا هستند.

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

مستندات ریشه: `README.md` (از اینجا شروع کنید), `MIGRATION-GUIDE.md` (جزئیات مهاجرت SDK), `CHANGELOG.md`.

## قواعد طلایی

1. **هرگز اسرار را commit نکنید.** فقط فایل‌های `*.env.example` ردیابی می‌شوند؛ فایل‌های واقعی `.env` نادیده گرفته می‌شوند.
   نقاط پایانی، کلیدها، توکن‌ها یا رشته‌های اتصال را در نمونه‌ها یا مستندات به‌صورت ثابت قرار ندهید.
2. **به این موارد دست نزنید: `translations/` یا `translated_images/`.** این موارد به‌طور خودکار توسط یک
   اقدام GitHub برای ترجمه تولید می‌شوند. هرگز آن‌ها را دستی ویرایش نکنید؛ فقط در فایل‌های درس سطح بالای مخزن تغییرات منبع را اعمال کنید
   .
3. **از مدل‌های منسوخ‌شده استفاده نکنید.** برای گفتگو از **`gpt-5.1`** استفاده کنید/برای ارزیابی و **`gpt-5-codex`** برای کدنویسی.
   مدل **منسوخ‌شدهٔ** را `gpt-4o`, `gpt-4.1`، یا هیچ مدل بازنشستهٔ دیگری، معرفی نکنید و از *GitHub Models*
   (که در 30 ژوئیهٔ 2026 بازنشسته شد، استفاده نکنید) — همهٔ مدل‌ها از طریق Microsoft Foundry ارائه می‌شوند. مدل‌ها طبق
   [برنامهٔ منتشرشدهٔ Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   تا تاریخ 10 دسامبر 2026، `gpt-5-codex` در 17 مارس 2027 بازنشسته می‌شود و `gpt-5.1` در 13 ژوئیهٔ 2027 بازنشسته می‌شود. اجرای هفتگی
   `check_model_lifecycle.py` 180 روز زودتر هشدار می‌دهد و 60 روز زودتر با شکست مواجه می‌شود. در این صورت،
   جایگزین را مستقر کنید، پیش‌فرض‌ها را تغییر دهید، `.env.example` فایل‌ها `azure.yaml` و مستندات را هم‌زمان به‌روزرسانی کنید و
   بررسی‌های زندهٔ درس‌ها را پیش از ادغام دوباره انجام دهید.
4. **از سطح API فعلی SDK استفاده کنید.** نمونه‌ها از بسته‌های کامپوننت Agent Framework استفاده می‌کنند که نسخه‌هایشان در `requirements.txt`
   با `FoundryChatClient` و **Responses API**. الگوهای قدیمی‌تر
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` را دوباره معرفی نکنید.
5. **اصطلاحات را به‌روز نگه دارید**: *Microsoft Foundry* (نه «Azure AI Foundry»), *Microsoft Agent
   Framework*, *عامل‌های میزبانی‌شده*, *میزبان‌های قابلیت*, *Microsoft Toolbox*, *MCP / MCP میزبانی‌شده*, *A2A*,
   *عامل میزبانی‌شده روی خوشهٔ AKS خودتان (AKS متعلق به خودتان، پیش‌نمایش)*.

## راه‌اندازی

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

پیش‌نیازها: **Python 3.12+**, ، **Azure CLI**, و دسترسی به یک پروژهٔ **Microsoft Foundry** که در آن یک مدل از سری GPT-5 مستقر شده باشد. فایل README هر درس پیش‌نیازهای خودش و متغیرهای محیطی
موردنیازش را فهرست می‌کند
؛ (در صورت وجود، به فایل `.env.example` سطح درس مراجعه کنید).

## اجرای نمونه‌ها

بیشتر نمونه‌های درس 2 یک **DevUI** محلی را روی درگاهی اختصاصی اجرا می‌کنند (برای مثال 8090–8096)؛ سرور A2A درس 7
روی درگاه 9000 گوش می‌دهد. برای یافتن دستور دقیق، docstring هر نمونه و/فایل README را بررسی کنید. چون نمونه‌ها نقاط پایانی زندهٔ Foundry را فراخوانی می‌کنند، به یک
معتبر نیاز دارند؛ همچنین `.env` در صورت وجود `az login`.

## اعتبارسنجی تغییرات

از [دستورهای اعتبارسنجی در README](./README.md#validate-the-samples).
استفاده کنید. هر مجموعه‌آزمون قرارداد Python را در محیط ویژهٔ خودش اجرا کنید `requirements.txt`.

- **دروازهٔ ایستا (باید پیش از commit موفق شود):** و همهٔ نمونه‌ها را بایت‌کامپایل کند.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  در Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **پیوندهای Markdown:** CI همهٔ فایل‌های Markdown منبع را با lychee بررسی می‌کند. لنگرهای محلی را به‌صورت آفلاین بررسی کنید
  و پیوندهای عمومی را با `.github/lychee.toml`.
- **آزمون‌های قرارداد آفلاین:** `tests/test_repository_contracts.py` ساخت را در صورت اشارهٔ یک azd
  `azure.yaml` به پروژه، نقطهٔ ورود یا Dockerfile ناموجود، خواندن متغیری که هیچ README یا
  `.env.example` فایلی آن را مستند نکرده باشد، یا نبودن مجموعه‌آزمونی در ماتریس CI، با شکست مواجه می‌کنند. همچنین منابع را برای یافتن
  مدل‌های بازنشسته، کلاینت‌های قدیمی، نقاط پایانی GitHub Models و شناسه‌ها یا اسرار زنده بررسی می‌کنند. پیام‌های آن‌ها
  نام فایل و قاعده را نشان می‌دهند، نه مقدار تطبیق‌یافته را.
- **تعریف‌های azd و فرمان‌های مستندشده:** کار CI `manifests` افزونه‌های azd فهرست‌شده در
  را نصب می‌کند، `.github/azd-extensions.txt`را اجرا می‌کند `azd ai agent doctor --local-only` و هر `azure.yaml` موردی را که پیدا کند
  ، و نیز `python .github/scripts/check_azd_docs.py`را اجرا می‌کند؛ این ابزار نمونه‌های Markdown و
  بلوک‌های GitHub Actions `run:` را برای یافتن `azd` فرمان‌ها، زیر‌فرمان‌ها و پرچم‌هایی که در
  CLI نصب‌شده وجود ندارند، بررسی می‌کند. درخواست‌های pull از نسخه‌های ثابت azd و
  افزونه‌ها استفاده می‌کنند؛ برنامهٔ هفتگی همچنین جدیدترین نسخه را اجرا می‌کند (`azd ext install
  microsoft.foundry`)، بنابراین تغییرات بالادستی پیش از رسیدن به فراگیران در آن آشکار می‌شوند. برای مستثنا کردن نمونهٔ عمدی یک فرمان بازنشسته،
  `docs-check: skip` را در خط پیش از بلوک کد قرار دهید.
  برای اجرای محلی، همان افزونه‌ها را نصب کنید و سپس اسکریپت را از ریشهٔ مخزن اجرا کنید.
- **چرخهٔ عمر مدل:** در برنامهٔ هفتگی و اجراهای دستی (نه در درخواست‌های pull، چون این کار
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` را می‌خواند، همهٔ نام‌های مدلِ استفاده‌شده در منابع را پیدا می‌کند
  و آن‌ها را با برنامهٔ بازنشستگی Learn مقایسه می‌کند. 180 روز پیش از بازنشستگی هشدار می‌دهد و
  60 روز پیش از آن، یا پس از بازنشسته‌شدن مدل، با شکست مواجه می‌شود. مدل‌هایی که دوره استفاده از آن‌ها را ممنوع کرده است نادیده گرفته می‌شوند.
- **آزمون دود:** `.github/workflows/smoke-test-hosted-agent.yml` می‌تواند یک استقرار موجودِ میزبانی‌شده،
  اعلان پیش‌فرض یا مهار مدیریت‌شده را فراخوانی کند (`workflow_dispatch` در `main`، با OIDC).
  برای بررسی‌های PR نیازی به اطلاعات کاربری یا استقرارهای Azure نیست. درس میزبانی AKS
  (درس 8) فقط به‌صورت آفلاین پوشش داده می‌شود: با آزمون‌های واحد و `azd ai agent doctor --local-only`.

فرایند CI به‌طور خودکار `.py` فایل‌ها و `azure.yaml` تعریف‌ها را پیدا می‌کند؛ بنابراین نمونه‌های جدید بدون نیاز به ویرایش
جریان کار پوشش داده می‌شوند. برای مجموعه‌آزمون جدید (، یک `tests/` پوشه در کنار یک `requirements.txt`) نیاز به یک مدخل در
`python-samples` ماتریس دارد؛ آزمون قرارداد تا زمان افزودن آن با شکست مواجه می‌شود. کدی را که در
`py_compile`.

## قراردادهای commit

- commitهای کوچک و متمرکز با پیام‌های روشن و امری بنویسید.
- برای commitهایی که عامل در آن‌ها کمک کرده است، سطر هم‌نویسنده را اضافه کنید:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- حافظه‌های نهان تولیدشده، محیط‌های مجازی یا فایل‌های `.env` را commit نکنید (که همگی با git نادیده گرفته می‌شوند).

## محل اعمال تغییرات مشخص

| تغییر | محل |
|--------|----------|
| روایت دوره / متن درس | `lesson-*/README.md` (فقط منبع — هرگز `translations/`) |
| کد قابل اجرا | `lesson-*/**.py`, `setup_vector_store.py` |
| وابستگی‌ها | `requirements.txt` فایل‌ها (نسخه‌ها را ثابت نگه دارید). Dependabot به‌روزرسانی‌های هفتگی گروه‌بندی‌شده باز می‌کند؛ فقط زمانی آن‌ها را ادغام کنید که جریان کار اعتبارسنجی دوره موفق شود |
| مستندات متغیرهای محیطی | `.env.example`، سطح درس `.env.example` |
| CI / دروازهٔ ایستا | `.github/workflows/` |
| مهارت‌های دوره برای دستیارهای هوش مصنوعی | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->