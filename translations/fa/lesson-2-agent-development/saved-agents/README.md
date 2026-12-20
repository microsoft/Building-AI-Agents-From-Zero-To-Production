# اجرای همان وظیفهٔ آشنایی با دو محیط اجرای پرامپت Foundry

یک [عامل پرامپتِ ذخیره‌شده](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) در پروژهٔ Foundry شما نام و نسخه‌ای دارد. Foundry دستورالعمل‌های آن را اجرا می‌کند. این با نمونهٔ DevUI درس ۲ متفاوت است؛ در آن نمونه، پایتون فراخوانی‌های مدل را هماهنگ می‌کند، و همچنین با [عامل میزبانی‌شدهٔ درس ۴](../../lesson-4-agentdeployment/README.md)که در آن Foundry اجرا می‌کند **کد شما**.

| این را امتحان کنید | به چه نکاتی توجه کنید |
| --- | --- |
| [محیط اجرای پیش‌فرض پرامپت](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | یک عامل نسخه‌بندی‌شده به پرسشی دربارهٔ فهرست بررسی پاسخ می‌دهد. بدون کانتینر، هماهنگ‌سازی سفارشی یا ابزارهای هارنس. |
| [هارنس Microsoft Copilot (پیش‌نمایش)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | همچنان یک عامل پرامپت است. می‌تواند فهرست بررسی را در فضای کاری مدیریت‌شدهٔ خود بنویسد و در نوبت بعد آن را بخواند. نیازی به اجرای ایمیج Docker یا هارنس محلی نیست. |

## ۱. ایجاد یک عامل پرامپت پیش‌فرض

نصب کنید [پیش‌نیازهای ریشه](../../../../requirements.txt)وارد شوید به `az login`و کپی کنید [`.env.example`](../../../../.env.example) به `.env` در ریشهٔ مخزن. تنظیم کنید `FOUNDRY_PROJECT_ENDPOINT` و `FOUNDRY_MODEL` روی **پروژهٔ خود** نقطهٔ پایانی و **نام استقرار**. هویت شما به دسترسی **کاربر Foundry** به آن پروژه نیاز دارد.

از ریشهٔ مخزن:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

به‌دنبال `Created onboarding-…, version …` بگردید که پس از آن فهرست بررسیِ غیرخالی بیاید. اسکریپت عاملی با نامی یکتا ایجاد می‌کند، گفت‌وگویی را آغاز می‌کند، نقطهٔ پایانی Responses عامل را فراخوانی می‌کند و هنگام خروج، گفت‌وگو و عامل نمونه را حذف می‌کند. موردِ `allow_preview=True` در SDK فعال می‌کند **کلاینتِ محدود به عامل**; اما هارنس Copilot را فعال نمی‌کند. این فراخوانی باعث مصرف مدل می‌شود. اگر پیش از پاک‌سازی فرایند را متوقف کردید، فقط عامل نمونه‌ای را که نامش چاپ شده است در Foundry حذف کنید.

## ۲. هارنس مدیریت‌شدهٔ Copilot را امتحان کنید (پیش‌نمایش عمومی)

از یک **نام عامل جدید**: استفاده کنید؛ در طول این پیش‌نمایش، نمی‌توانید با تغییر نسخهٔ یک عامل موجود، هارنس را اضافه یا حذف کنید. ابتدا [مناطق و مدل‌های پشتیبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) را بررسی کنید. استقرار باید از استدلال و فراخوانی ابزار پشتیبانی کند؛ استقرارهایی که از مدل خودتان استفاده می‌کنند پشتیبانی نمی‌شوند. این پیش‌نمایش SLA تولیدی ندارد.

از یک **پروژهٔ آموزشی موجود** و استقرار مدل استفاده کنید. نصب کنید [azd و افزونه‌های Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)وارد شوید با `azd auth login`و باز کنید `managed-harness` را در یک ترمینال. پیش‌نمایش را برای همان شِل فعال کنید:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

در Bash، از `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. استفاده کنید. محیط azd را صریحاً تنظیم کنید: این محیط از محیط پایتونِ مخزن جداست `.env`. جای‌نگهدارهای زیر را با مقادیر موجود خود جایگزین کنید. اگر `onboarding-checklist` از قبل استفاده شده است، مقدار سرویس را تغییر دهید `name` در `azure.yaml` به نامی تازه پیش از استقرار.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

نسخهٔ منتشرشده را بررسی کنید: تعریف آن باید شامل `kind: prompt`, `harness.type: microsoft_copilot_preview`باشد، و فقط خواندن فایل/نوشتنِ فعال در مجموعه‌ابزار هارنس. این مثال به شِل، دسترسی وب، عامل‌های فرعی یا اتصال ابزار نیاز ندارد.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

عملیات فایل را در ردگیری پاسخ بررسی کنید، نه صرفاً ادعای نوشته‌شدن یک فایل. در خروجی SDK، این‌ها `function_call` مواردی مانند `create` و `view`هستند که هرکدام پس از آن یک `function_call_output`را دارند. نوبت دوم باید از **همان گفت‌وگو**. استفاده کند. گفت‌وگوی جدید فضای کاری جداگانه‌ای دارد و نمی‌تواند فایل را ببیند؛ این روش برای ذخیره‌سازی پایدار اسناد نیست. در کد SDK از نقطهٔ پایانی **عامل** Responses و یک گفت‌وگوی صریح در هر درخواست استفاده کنید. نقطهٔ پایانی Responses در سطح پروژه در اینجا جایگزین آن نمی‌شود.

خواندن دوبارهٔ فهرست بررسی به‌صورت متن با برگرداندن یک فایل قابل دانلود فرق دارد. برای برگرداندن فایل‌های تولیدشده یا استفاده از Toolbox، **هویت عامل** همچنین به نقش کاربر Foundry در پروژه نیاز دارد؛ اعطای این نقش فقط به توسعه‌دهنده کافی نیست. این آزمایشگاه به هیچ‌یک از این قابلیت‌ها نیاز ندارد.

پس از پایان کار، اجرا کنید `azd ai agent delete` را در پوشهٔ این مثال. نام مقصد را در پیام تأیید بررسی کنید؛ **هرگز** پروژهٔ اشتراکی یا گروه منابع را حذف نکنید. در یک اسکریپت، `--no-prompt` همچنین به `--force` به‌عنوان رضایت صریح نیاز دارد. ببینید [استفاده از هارنس Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) برای محدودیت‌های کنونی ابزار، فایل، هویت و پیش‌نمایش.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->