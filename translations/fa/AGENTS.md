# AGENTS.md

راهنمایی برای عامل‌های کدنویسی هوش مصنوعی (و مشارکت‌کنندگان انسانی) که در این مخزن کار می‌کنند. اگر عامل خودکاری هستید که در اینجا تغییراتی ایجاد می‌کند،
ابتدا این فایل را بخوانید و از آن پیروی کنید.

## این مخزن چیست

**ساخت عامل‌های هوش مصنوعی از صفر تا مرحلهٔ تولید** یک دورهٔ آموزشی مایکروسافت است. این دوره به توسعه‌دهندگان آموزش می‌دهد
که عامل‌های هوش مصنوعی را طراحی، پیاده‌سازی، ارزیابی، مستقر و اداره کنند **Microsoft Foundry** با استفاده از
**Microsoft Agent Framework (MAF)**. محتوا در قالب مجموعه‌ای از درس‌ها سازمان‌دهی شده است که هرکدام شامل
`README.md` و نمونه‌های قابل اجرای پایتون هستند.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

مستندات اصلی: `README.md` (از اینجا شروع کنید), `MIGRATION-GUIDE.md` (جزئیات مهاجرت SDK), `CHANGELOG.md`.

## قواعد طلایی

1. **هرگز اسرار را ثبت نکنید.** فقط `*.env.example` فایل‌ها در مخزن پیگیری می‌شوند؛ فایل‌های واقعی `.env` فایل‌ها هستند
   که توسط git نادیده گرفته می‌شوند. نشانی‌های endpoint، کلیدها، توکن‌ها یا رشته‌های اتصال را در نمونه‌ها یا مستندات به‌صورت ثابت وارد نکنید.
2. **به این فایل‌ها دست نزنید `translations/` یا `translated_images/`.** این موارد به‌طور خودکار توسط یک اقدام GitHub برای ترجمه تولید می‌شوند. هرگز آن‌ها را دستی ویرایش نکنید؛ تغییرات منبع را فقط در فایل‌های درسِ سطح بالا اعمال کنید.
   اقدام GitHub برای ترجمه. هرگز آن‌ها را دستی ویرایش نکنید؛ تغییرات منبع را فقط در فایل‌های درسِ سطح بالا اعمال کنید
   فایل‌ها.
3. **از مدل‌های منسوخ‌شده استفاده نکنید.** از **`gpt-5.1`** برای گفت‌وگو/برای ارزیابی و از **`gpt-5-codex`** برای کدنویسی استفاده کنید.
   هرگز **معرفی** نکنید `gpt-4o`, `gpt-4.1`یا هیچ مدل بازنشسته‌شده‌ای را به‌کار نبرید و از *GitHub Models*
   (که بازنشستگی آن در ۳۰ ژوئیهٔ ۲۰۲۶ است) — همهٔ مدل‌ها از طریق Microsoft Foundry ارائه می‌شوند.
4. **از سطح فعلی SDK استفاده کنید.** نمونه‌ها از `agent-framework` (که در `requirements.txt`)
   با `FoundryChatClient` و **Responses API**. الگوهای قدیمی‌تر را دوباره معرفی نکنید
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` الگوها.
5. **اصطلاحات را به‌روز نگه دارید**: *Microsoft Foundry* (نه «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## راه‌اندازی

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

پیش‌نیازها: **پایتون ۳.۱۲+**, ، **Azure CLI**, و دسترسی به یک پروژهٔ **Microsoft Foundry** پروژه
با یک مدل از سری GPT-5 مستقرشده. فایل README هر درس، پیش‌نیازها و متغیرهای محیطی مخصوص خود را فهرست می‌کند
که به آن نیاز دارد (برای اطلاعات بیشتر، به سطح درس مراجعه کنید `.env.example` در صورت وجود).

## اجرای نمونه‌ها

بیشتر نمونه‌های درس ۲ یک **DevUI** محلی را روی پورتی اختصاصی اجرا می‌کنند (برای مثال ۸۰۹۰ تا ۸۰۹۶)؛ مورد A2A
سرور در درس ۷ روی درگاه ۹۰۰۰ گوش می‌دهد. برای فرمان دقیق، مستندات docstring هر نمونه را بررسی کنید/و شمارهٔ درگاه را در README ببینید
و درگاه. ازآنجاکه نمونه‌ها endpointهای زندهٔ Foundry را فراخوانی می‌کنند، به یک مورد معتبر نیاز دارند `.env` و `az login`.

## اعتبارسنجی تغییرات

مجموعه‌آزمون واحد وجود ندارد؛ اعتبارسنجی ایستا و زنده است:

- **دروازهٔ ایستا (باید پیش از ثبت تغییرات با موفقیت بگذرد):** همهٔ نمونه‌ها را به‌صورت بایت‌کامپایل کامپایل کنید.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  در Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **پیوندهای Markdown:** کار CI `static` را اجرا می‌کند `markdown-link-check`
  (پیکربندی: `.github/workflows/markdown-link-check-config.json`). مطمئن شوید پیوندهای خارجی جدید
  قابل دسترسی هستند (HTTP 200).
- **آزمون دود:** `.github/workflows/smoke-test-hosted-agent.yml` اقدام AI Smoke Test را اجرا می‌کند
  روی یک عامل میزبانی‌شدهٔ مستقرشده (`workflow_dispatch`، OIDC). اجرای زندهٔ عامل به دسترسی Azure نیاز دارد.

CI (`static` کار) به‌طور خودکار فایل‌ها را کشف می‌کند `.py` فایل‌ها را، بنابراین نمونه‌های جدید بدون ویرایش
گردش‌کار پوشش داده می‌شوند. کدی را که آزمون‌ها را نمی‌گذراند ثبت نکنید `py_compile`.

## قواعد ثبت تغییرات

- تغییرات متمرکز را با پیام‌های روشن و امری ثبت کنید.
- در ثبت تغییرات با کمک عامل، سطر انتساب هم‌نویسنده را اضافه کنید:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- حافظه‌های پنهان تولیدشده، محیط‌های مجازی یا `.env` فایل‌ها را ثبت نکنید (همه توسط git نادیده گرفته می‌شوند).

## تغییرات مشخص را کجا اعمال کنیم

| تغییر | مکان |
|--------|----------|
| روایت دوره / متن درس | `lesson-*/README.md` (فقط منبع — هرگز `translations/`) |
| کد قابل اجرا | `lesson-*/**.py`, `setup_vector_store.py` |
| وابستگی‌ها | `requirements.txt` (نسخه‌ها را ثابت نگه دارید) |
| مستندات متغیرهای محیطی | `.env.example`، در سطح درس `.env.example` |
| CI / دروازهٔ ایستا | `.github/workflows/` |
| مهارت‌های دوره برای دستیارهای هوش مصنوعی | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->