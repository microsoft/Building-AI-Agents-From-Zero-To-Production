# درس ۲: توسعهٔ عامل

در درس ۱، پرسش‌های آشنایی و شروع به کار را به ابزارها نگاشتید. اینجا نخستین عامل محلی خود را پیکربندی می‌کنید، پاسخی را با استفاده از فهرست کارکنان بررسی می‌کنید و می‌بینید هماهنگ‌کننده چگونه یک درخواست را به متخصص ارجاع می‌دهد.

## ابزارها و دستورالعمل‌های راه‌اندازی

### Microsoft Foundry

نمونه‌ها در فرایند Python شما اجرا می‌شوند و از [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) برای استنتاج مدل و ابزارهای میزبانی‌شده استفاده می‌کنند. باز کردن DevUI آن‌ها، عاملی را مستقر نمی‌کند. ارسال پیام و ذخیرهٔ فایل ممکن است هزینه داشته باشد.

### مدل‌های OpenAI

نمونه‌کدهای عامل در این دوره طوری تنظیم شده‌اند که از مدل‌های OpenAI از طریق [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

پیروی کنید از [راه‌اندازی منابع Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) را برای گفت‌وگو مستقر کنید `gpt-5.1` برای درخواست‌های کدنویسی، همچنین `gpt-5-codex` را در همان پروژه مستقر کنید. نام‌های **استقرار**, را ثبت کنید؛ این نام‌ها لزوماً با نام مدل‌ها یکسان نیستند.

### Microsoft Agent Framework

همان‌طور که پیش‌تر اشاره شد، از [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) برای ایجاد و هماهنگ‌سازی عامل‌های هوش مصنوعی خود استفاده خواهیم کرد.

از ریشهٔ مخزن، یک محیط مجازی با **Python 3.12 یا بالاتر** ایجاد و فعال کنید. سپس بسته‌های دوره با نسخه‌های مشخص‌شده را نصب کنید:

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
و آزمایش کند. نام قبلی این نقش **Azure AI User**; بود؛ شناسهٔ نقش و مجوزهای اصلی آن
بدون تغییر مانده‌اند. برای اطلاعات بیشتر ببینید [کنترل دسترسی مبتنی بر نقش در Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
اگر در جریان تغییر نام، درگاه هنوز نام قدیمی را نمایش می‌دهد.

### متغیرهای راه‌اندازی .env

برای اجرای نمونه‌کدهای این دوره، باید یک `.env` فایل در پوشهٔ ریشهٔ این پروژه ایجاد کنید. 

برای ساده‌تر شدن کار، می‌توانید `.env.example` فایل ارائه‌شده را کپی کنید:

```bash
cp .env.example .env
``` 

این تنظیمات استقرار را وارد کنید:

| متغیر | چیستی آن | محل یافتن آن |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | نقطهٔ پایانی پروژهٔ **Foundry** شما که به `/api/projects/<project>` | درگاه Foundry ← پروژهٔ شما ← **نمای کلی** → *نقاط پایانی* |
| `FOUNDRY_MODEL` | نام استقرار مدلی که عامل‌های شما روی آن اجرا می‌شوند (برای مثال `gpt-5.1`) | درگاه Foundry ← **مدل‌ها و نقاط پایانی** |
| `FOUNDRY_CODING_MODEL` | استقراری که برای کدنویسی استفاده می‌شود (پیش‌فرض آن `gpt-5-codex`) | همان پروژه ← **مدل‌ها و نقاط پایانی** |

### ایجاد مخزن برداری کارکنان

عامل کارکنان، گردش‌کار ارجاع و درس ۳ در فهرست کارکنانی جست‌وجو می‌کنند که در یک
Microsoft Foundry **مخزن برداری**. یک بار آن را ایجاد کنید و شناسه‌ای را که نمایش می‌دهد در `.env`
به‌عنوان `VECTOR_STORE_ID` (اجرا کنید تا از `.env`):

```bash
python setup_vector_store.py
```

هر دو نقطهٔ ورود راه‌اندازی، همان [`data/employees.md`](../data/employees.md) را در مخزن جدید بارگذاری می‌کنند؛ فقط یکی را اجرا کنید. اگر از حساب ذخیره‌سازی خودتان استفاده می‌کنید، مجوزهای [جست‌وجوی فایل](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)را بررسی کنید، از جمله مجوز **Storage Blob Data Contributor** برای بارگذاری‌ها.

### اجرای یک نمونه

هر عامل DevUI محلی خودش را اجرا می‌کند. برای مثال:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

باز کنید `http://localhost:8090`. اگر DevUI از شما نشانهٔ bearer خواست، **نشانهٔ DevUI محلی** را از ترمینال وارد کنید، نه اعتبارنامه‌های Azure یا GitHub خود را. «چه کسی مدیر تیم مهندسی هوش مصنوعی است؟» را بپرسید و پاسخ را با [`data/employees.md`](../data/employees.md)مقایسه کنید. سرور را با Ctrl+C متوقف کنید. از همان مخزن برداری برای درس ۳ استفاده کنید؛ پس از پایان دوره، آن را به‌همراه فایل بارگذاری‌شده از پروژه حذف کنید.

## عامل‌های این درس

هر نمونه یک عامل مستقل است که با Microsoft Agent Framework ساخته شده است. این عامل‌ها در کنار هم
سناریوهایی را پیاده‌سازی می‌کنند که در [درس ۱](../lesson-1-agent-design/README.md):

| نمونه | سناریوی درس ۱ | ابزار مورد استفاده | درگاه |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | سناریو ۱ — جست‌وجوی کارکنان | میزبانی‌شده در Foundry **جست‌وجوی فایل** روی یک مخزن برداری | 8090 |
| `task-recommendation-agent.py` | سناریو ۲ — پیشنهاد وظیفه | **GitHub MCP** سرور (ابزار MCP میزبانی‌شده) | 8095 |
| `azure-learning-agent.py` | سناریو ۳ — دستیار کدنویسی (پژوهش) | **Microsoft Learn MCP** سرور (ابزار MCP میزبانی‌شده) | 8092 |
| `coding-agent.py` | سناریو ۳ — دستیار کدنویسی (کدنویسی) | مدل کدنویسی به‌طور مستقیم؛ بدون ابزار Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | عامل پشتیبان | Learn MCP + استدلال | 8091 |
| `agent-orchestration.py` | پرسش‌های مربوط به افراد، یادگیری و کدنویسی را هدایت می‌کند (با GitHub تماس نمی‌گیرد) | چندعاملی **ارجاع** هماهنگ‌سازی | 8094 |

برای امتحان کردن ارجاع، `python lesson-2-agent-development/agent-orchestration.py` را اجرا کنید و درگاه 8094 را باز کنید. بپرسید: «یک نمونهٔ Python از Azure Function با راه‌انداز HTTP به من نشان بده.» ببینید درخواست ابتدا برای مستندات به عامل یادگیری و سپس برای دریافت قطعه‌کد به عامل کدنویسی ارجاع می‌شود. پیش از اجرای کد تولیدشده، آن را بررسی کنید.

> **نکته‌ای دربارهٔ عامل پیشنهاد وظیفه.** `task-recommendation-agent.py` به یک
> `GITHUB_PERSONAL_ACCESS_TOKEN` در حساب `.env` (نیاز دارد؛ یکی در
> <https://github.com/settings/personal-access-tokens/new>)ایجاد کنید. این عامل،
> تعهدهای اخیر GitHub و مسئله‌های باز را در مخزنی که مشخص می‌کنید می‌خواند. از یک
> نشانهٔ کوتاه‌مدت و با دسترسی فقط‌خواندنی **به محتوا** و **مسئله‌ها** فقط در مخزن‌های موردنظر استفاده کنید.
> عامل نشانه را از طریق Foundry به GitHub ارسال می‌کند. آن را در DevUI وارد نکنید.

برای مقایسهٔ این عامل‌های درون‌فرایندی با منبعی نسخه‌بندی‌شده در Foundry، به نمونه‌های [عامل پرامپت ذخیره‌شده و harness مربوط به Microsoft Copilot](./saved-agents/README.md)ادامه دهید. برای اینکه کاربر به‌جای تایپ کردن با عامل صحبت کند، ببینید [درس ۱۱: عامل‌های صوتی](../lesson-11-voice-agents/README.md).

## منابع

- [نمای کلی Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [عامل‌های پرامپت در Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استفاده از harness مربوط به Microsoft Copilot با عامل‌های پرامپت (پیش‌نمایش)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [معرفی harness مربوط به Microsoft Copilot و تاب‌آوری عامل میزبانی‌شده](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [عامل‌های مبتنی بر harness مربوط به Microsoft Copilot در Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقایسهٔ عامل‌های اعلانی و عامل‌های موتور سفارشی برای Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [یکپارچه‌سازی Microsoft Agent Framework با Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [کنترل دسترسی مبتنی بر نقش در Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->