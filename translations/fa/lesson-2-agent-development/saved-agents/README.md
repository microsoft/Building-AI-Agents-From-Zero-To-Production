# اجرای همان کار آشنایی با دو محیط اجرای پرامپت Foundry

یک [عامل پرامپت ذخیره‌شده](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) در پروژه Foundry شما نام و نسخه دارد. Foundry دستورالعمل‌های آن را اجرا می‌کند. این با نمونه DevUI درس ۲ متفاوت است که در آن Python فراخوانی‌های مدل را هماهنگ می‌کند، و همچنین با [عامل میزبانی‌شده درس ۴](../../lesson-4-agentdeployment/README.md)که در آن Foundry **کد شما**.

| این را امتحان کنید | به چه نکاتی توجه کنید |
| --- | --- |
| [محیط اجرای پیش‌فرض پرامپت](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | یک عامل نسخه‌دار به پرسشی دربارهٔ چک‌لیست پاسخ می‌دهد. بدون کانتینر، هماهنگ‌سازی سفارشی یا ابزارهای هارنس. |
| [هارنس Microsoft Copilot (پیش‌نمایش)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | همچنان یک عامل پرامپت است. می‌تواند چک‌لیست را در فضای کاری مدیریت‌شدهٔ خود بنویسد و در نوبت بعد آن را بخواند. نیازی به اجرای تصویر Docker یا هارنس محلی نیست. |

## ۱. ایجاد یک عامل پرامپت پیش‌فرض

نصب کنید [وابستگی‌های ریشه](../../../../requirements.txt)، با `az login`و کپی کنید [`.env.example`](../../../../.env.example) به `.env` در ریشهٔ مخزن. تنظیم کنید `FOUNDRY_PROJECT_ENDPOINT` و `FOUNDRY_MODEL` روی **پروژهٔ** نقطهٔ پایانی و **نام استقرار**. هویت شما به دسترسی **Foundry User** به آن پروژه نیاز دارد.

از ریشهٔ مخزن:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

به‌دنبال `Created onboarding-…, version …` باشید که پس از آن یک چک‌لیست غیرخالی می‌آید. این اسکریپت عاملی با نامی منحصربه‌فرد ایجاد می‌کند، گفت‌وگویی را آغاز می‌کند، نقطهٔ پایانی Responses عامل را فراخوانی می‌کند و هنگام خروج، گفت‌وگو و عامل نمونه را حذف می‌کند. SDK `allow_preview=True` امکان استفاده از **کلاینتِ محدود به عامل را**; فراهم می‌کند؛ این قابلیت هارنس Copilot را فعال نمی‌کند. این فراخوانی باعث مصرف مدل می‌شود. اگر پیش از پاک‌سازی فرایند را متوقف کردید، فقط عامل نمونهٔ چاپ‌شده را در Foundry حذف کنید.

## ۲. هارنس مدیریت‌شدهٔ Copilot را امتحان کنید (پیش‌نمایش عمومی)

از یک **نام عامل جدید**: استفاده کنید؛ در این پیش‌نمایش نمی‌توانید با تغییر نسخهٔ یک عامل موجود، هارنس را اضافه یا حذف کنید. ابتدا [مناطق و مدل‌های پشتیبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) را بررسی کنید. استقرار باید از استدلال و فراخوانی ابزار پشتیبانی کند؛ استقرارهای مدلِ خودتان پشتیبانی نمی‌شوند. این پیش‌نمایش SLA تولیدی ندارد.

از یک **پروژهٔ یادگیری موجود** و استقرار مدل استفاده کنید. نصب کنید [azd و افزونه‌های Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)، با `azd auth login`و باز کنید `managed-harness` را در ترمینال. پیش‌نمایش را برای همان شل فعال کنید:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

در Bash، از `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`استفاده کنید. محیط azd را صریحاً تنظیم کنید: این محیط جدا از `.env`پایتون مخزن است. جای‌نگهدارهای زیر را با مقادیر موجود خود جایگزین کنید. اگر `onboarding-checklist` از قبل استفاده شده است، مقدار سرویس را تغییر دهید `name` در `azure.yaml` به نامی تازه پیش از استقرار.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

نسخهٔ منتشرشده را بررسی کنید: تعریف آن باید شامل `kind: prompt`, `harness.type: microsoft_copilot_preview`باشد و فقط خواندن فایل/در مجموعه‌ابزار هارنس فعال باشد. این مثال به پوسته، دسترسی وب، عامل‌های فرعی یا اتصال ابزار نیاز ندارد.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

در ردیابی پاسخ به‌دنبال عملیات فایل بگردید، نه صرفاً ادعای نوشته‌شدن یک فایل. در خروجی SDK، این عملیات‌ها `function_call` مواردی مانند `create` و `view`هستند که هرکدام پس از آن یک `function_call_output`می‌آید. نوبت دوم باید از **همان گفت‌وگو**. استفاده کند. گفت‌وگوی جدید فضای کاری جداگانه‌ای دارد و نمی‌تواند فایل را ببیند؛ این روش ذخیره‌سازی پایدار اسناد نیست. در کد SDK از نقطهٔ پایانی **عامل** برای Responses و یک گفت‌وگوی صریح در هر درخواست استفاده کنید. نقطهٔ پایانی Responses در سطح پروژه در اینجا جایگزین آن نیست.

خواندن چک‌لیست به‌صورت متن با برگرداندن یک فایل قابل‌بارگیری تفاوت دارد. برای برگرداندن فایل‌های تولیدشده یا استفاده از Toolbox، **هویت عامل** نیز به Foundry User در پروژه نیاز دارد؛ اعطای آن فقط به توسعه‌دهنده کافی نیست. این آزمایشگاه به هیچ‌یک از این قابلیت‌ها نیاز ندارد.

پس از پایان کار، اجرا کنید `azd ai agent delete` در پوشهٔ این مثال. نام مقصد را در اعلان تأیید بررسی کنید؛ **هرگز** پروژهٔ مشترک یا گروه منابع را حذف نکنید. در یک اسکریپت، `--no-prompt` همچنین به `--force` به‌عنوان رضایت صریح نیاز دارد. برای محدودیت‌های کنونی ابزار، فایل، هویت و پیش‌نمایش، ببینید [استفاده از هارنس Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) .

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->