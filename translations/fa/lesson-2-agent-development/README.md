# درس ۲: توسعهٔ عامل

در درس ۱، پرسش‌های آغاز به کار را به ابزارها نگاشتید. در این درس، نخستین عامل محلی خود را پیکربندی می‌کنید، پاسخی را با دفترچهٔ کارکنان تطبیق می‌دهید و می‌بینید هماهنگ‌کننده چگونه یک درخواست را به متخصص واگذار می‌کند.

## ابزارها و دستورالعمل‌های راه‌اندازی

### Microsoft Foundry

نمونه‌ها در فرایند پایتون شما اجرا می‌شوند و برای استنتاج مدل و ابزارهای میزبانی‌شده از [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) استفاده می‌کنند. باز کردن DevUI آن‌ها عاملی را مستقر نمی‌کند. ارسال پیام و ذخیرهٔ فایل ممکن است هزینه داشته باشد.

### مدل‌های OpenAI

نمونه‌کدهای عامل در این دوره طوری تنظیم شده‌اند که از مدل‌های OpenAI از طریق [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

برای راه‌اندازی منابع Microsoft Foundry، دستورالعمل‌های [راه‌اندازی منابع Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) را برای استقرار `gpt-5.1` را برای گفت‌وگو مستقر کنید. برای درخواست‌های کدنویسی، `gpt-5-codex` را نیز در همان پروژه مستقر کنید. نام‌های **استقرار**, را یادداشت کنید؛ لازم نیست با نام مدل‌ها یکسان باشند.

### Microsoft Agent Framework

همان‌طور که پیش‌تر اشاره شد، از [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) برای ایجاد و هماهنگ‌سازی عامل‌های هوش مصنوعی خود استفاده خواهیم کرد.

از ریشهٔ مخزن، یک محیط مجازی با **Python 3.12 یا بالاتر** ایجاد و آن را فعال کنید. سپس بسته‌های نسخه‌ثابت‌شدهٔ دوره را نصب کنید:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### احراز هویت با Azure

عامل‌ها با استفاده از اعتبارنامه‌های Azure CLI شما در Microsoft Foundry احراز هویت می‌شوند
(`AzureCliCredential`)؛ بنابراین پیش از اجرای هر نمونه باید وارد حساب شوید:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

مطمئن شوید حساب شما در پروژهٔ Foundry نقش **کاربر Foundry** را دارد تا بتواند عامل‌ها را بسازد
و آزمایش کند. نام پیشین این نقش **کاربر Azure AI**; بود، اما شناسهٔ نقش و مجوزهای اصلی
آن تغییری نکرده‌اند. برای اطلاعات بیشتر، به [کنترل دسترسی مبتنی بر نقش در Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
مراجعه کنید، اگر در طول فرایند تغییر نام، پورتال هنوز نام قدیمی را نشان می‌دهد.

### متغیرهای راه‌اندازی .env

برای اجرای نمونه‌کدهای این دوره، باید فایلی با نام `.env` در ریشهٔ این پروژه ایجاد کنید. 

برای آسان‌تر شدن کار، می‌توانید فایل `.env.example` ارائه‌شده را کپی کنید:

```bash
cp .env.example .env
``` 

این تنظیمات استقرار را وارد کنید:

| متغیر | چیستی | محل پیدا کردن |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | نقطهٔ پایانی پروژهٔ **Foundry** شما که به `/api/projects/<project>` | درگاه Foundry ← پروژهٔ شما ← **نمای کلی** → *نقطه‌های پایانی* |
| `FOUNDRY_MODEL` | نام استقرار مدلی که عامل‌هایتان روی آن اجرا می‌شوند (برای مثال `gpt-5.1`) | درگاه Foundry ← **مدل‌ها و نقطه‌های پایانی** |
| `FOUNDRY_CODING_MODEL` | استقرار مورد استفاده برای کدنویسی (به‌طور پیش‌فرض `gpt-5-codex`) | همان پروژه ← **مدل‌ها و نقطه‌های پایانی** |

### ایجاد مخزن برداری کارکنان

عامل کارکنان، گردش‌کار واگذاری و درس ۳ در دفترچهٔ کارکنانی جست‌وجو می‌کنند که در یک
Microsoft Foundry **مخزن برداری**. نگهداری می‌شود. آن را فقط یک بار ایجاد کنید و شناسه‌ای را که چاپ می‌شود در `.env`
با نام `VECTOR_STORE_ID` (کپی کنید؛ این فرمان را از ریشهٔ مخزن اجرا کنید تا فایل `.env`):

```bash
python setup_vector_store.py
```

شما را پیدا کند. هر دو روش راه‌اندازی، همان فایل [`data/employees.md`](../data/employees.md) را در یک مخزن جدید بارگذاری می‌کنند؛ فقط یکی را اجرا کنید. اگر از حساب ذخیره‌سازی خود استفاده می‌کنید، مجوزهای [جست‌وجوی فایل](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)را بررسی کنید؛ از جمله مجوز **مشارکت‌کنندهٔ داده‌های Blob در Storage** برای بارگذاری‌ها.

### اجرای یک نمونه

هر عامل DevUI محلی خودش را اجرا می‌کند. برای مثال:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

باز کنید `http://localhost:8090`. اگر DevUI رمز bearer خواست، رمز **محلی DevUI** را از ترمینال وارد کنید، نه اطلاعات ورود Azure یا GitHub خود را. بپرسید «چه کسی سرپرست تیم مهندسی هوش مصنوعی است؟» و پاسخ را با [`data/employees.md`](../data/employees.md)تطبیق دهید. سرور را با Ctrl+C متوقف کنید. از همان مخزن برداری برای درس ۳ استفاده کنید؛ پس از پایان دوره، آن را به همراه فایل بارگذاری‌شده از پروژه حذف کنید.

## عامل‌های این درس

هر نمونه عاملی مستقل است که با Microsoft Agent Framework ساخته شده است. این عامل‌ها در کنار هم
سناریوهایی را پیاده‌سازی می‌کنند که در [درس ۱](../lesson-1-agent-design/README.md):

| نمونه | سناریوی درس ۱ | ابزار استفاده‌شده | درگاه |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | سناریو ۱ — جست‌وجوی کارکنان | میزبانی‌شده در Foundry **جست‌وجوی فایل** روی یک مخزن برداری | 8090 |
| `task-recommendation-agent.py` | سناریو ۲ — پیشنهاد وظیفه | **سرور MCP مربوط به GitHub** میزبانی‌شده (ابزار MCP میزبانی‌شده) | 8095 |
| `azure-learning-agent.py` | سناریو ۳ — دستیار کدنویسی (پژوهش) | **سرور MCP مربوط به Microsoft Learn** میزبانی‌شده (ابزار MCP میزبانی‌شده) | 8092 |
| `coding-agent.py` | سناریو ۳ — دستیار کدنویسی (کدنویسی) | مدل کدنویسی به‌طور مستقیم؛ بدون ابزار Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | عامل پشتیبان | Learn MCP به‌همراه استدلال | 8091 |
| `agent-orchestration.py` | پرسش‌های مربوط به افراد، یادگیری و کدنویسی را مسیریابی می‌کند (از GitHub فراخوانی نمی‌گیرد) | چندعاملی **واگذاری** هماهنگ‌سازی | 8094 |

برای آزمایش واگذاری، `python lesson-2-agent-development/agent-orchestration.py` را اجرا کنید و درگاه 8094 را باز کنید. بپرسید «یک نمونهٔ پایتون برای Azure Function با محرک HTTP به من نشان بده.» بررسی کنید که مرحلهٔ تریاژ ابتدا درخواست را برای مستندات به عامل یادگیری و سپس برای دریافت قطعه‌کد به عامل کدنویسی واگذار کند. پیش از اجرای کد تولیدشده، آن را بررسی کنید.

> **نکته‌ای دربارهٔ عامل پیشنهاد وظیفه.** `task-recommendation-agent.py` به یک
> `GITHUB_PERSONAL_ACCESS_TOKEN` در `.env` (نیاز دارد؛ یکی را در
> <https://github.com/settings/personal-access-tokens/new>)ایجاد کنید. این عامل،
> تعهدهای اخیر GitHub و مسئله‌های باز را در مخزنی که مشخص می‌کنید می‌خواند. از یک
> توکن کوتاه‌مدت با دسترسی فقط‌خواندنی به **محتوا** و **مسئله‌ها** فقط برای مخزن‌های موردنظر استفاده کنید.
> عامل توکن را از طریق Foundry به GitHub می‌فرستد. آن را در DevUI جای‌گذاری نکنید.

برای مقایسهٔ این عامل‌های درون‌فرایندی با یک منبع نسخه‌دار در Foundry، به [نمونه‌های عامل اعلان ذخیره‌شده و مهار Microsoft Copilot](./saved-agents/README.md)ادامه دهید. برای اینکه کاربر به‌جای تایپ‌کردن با عامل صحبت کند، به [درس ۱۱: عامل‌های صوتی](../lesson-11-voice-agents/README.md).

## منابع

- [نمای کلی Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [عامل‌های اعلان در Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استفاده از مهار Microsoft Copilot با عامل‌های اعلان (پیش‌نمایش)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [معرفی مهار Microsoft Copilot و تاب‌آوری عامل میزبانی‌شده](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [عامل‌های مبتنی بر مهار Microsoft Copilot در Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقایسهٔ عامل‌های اعلانی و موتور سفارشی برای Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [یکپارچه‌سازی Microsoft Agent Framework با Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [کنترل دسترسی مبتنی بر نقش در Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->