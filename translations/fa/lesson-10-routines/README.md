# درس ۱۰: اجرای عامل‌ها طبق زمان‌بندی یا بر اساس رویداد با روتین‌ها (پیش‌نمایش)

> **پیش‌نمایش.** روتین‌ها و افزونهٔ `azd ai routine` در مرحلهٔ پیش‌نمایش هستند و ممکن است تغییر کنند. این درس در ۱۰ دسامبر ۲۰۲۶ با Microsoft Learn و سرویس فعال تطبیق داده شد (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

تا اینجا هر بار خودتان اجرای عامل را آغاز می‌کردید. یک **روتین** به Microsoft Foundry می‌گوید وقتی محرکی فعال شد، عامل را برایتان اجرا کند: در زمانی مشخص، طبق برنامهٔ cron یا با رسیدن یک رویداد. در این درس یک عامل کوچکِ «خلاصهٔ جلسهٔ روزانه» می‌سازید، آن را با یک روتین یک‌باره و یک روتین cron اجرا می‌کنید، اجراها را بررسی می‌کنید و همه‌چیز را حذف می‌کنید.

## موارد اعتبارسنجی‌شده

| بخش | وضعیت |
|------|--------|
| آزمون‌های آفلاین (`tests/test_routines.py`): طرح‌وارهٔ YAML، حداقل فاصلهٔ cron، منطق کمکی، فرمان‌های README، بدون شناسه | در محل موفق؛ CI آن‌ها را در هر درخواست pull اجرا می‌کند |
| ایجاد عامل و روتین‌ها با Python SDK؛ یک روتین یک‌باره و یک روتین `*/5` cron هر دو اجرا شدند و پایان یافتند؛ `enable`, `disable`, `dispatch`, `list`, `delete` | اجرای زنده در ۱۰ دسامبر ۲۰۲۶ |
| `azd ai routine create --file`, `show`, `delete` | اجرای زنده. `list` در حالی که روتین‌ها وجود داشتند، «No routines found» را برگرداند؛ از SDK استفاده کنید `list` (به بخش [عیب‌یابی](#troubleshooting)) |
| خواندن پاسخ عامل برای اجرای روتین | **تأیید نشد.** رکورد اجرا یک `response_id`می‌دهد، اما در آزمون ما دریافت آن از Responses API با خطای 404 روبه‌رو شد |
| محرک‌های رویداد (`github_issue`، Teams `custom`) | **اجرا نشد.** به اتصال GitHub یا Teams نیاز دارند؛ فقط بر اساس Learn شرح داده شده‌اند |
| `azd ai routine update`، و `create` با `--trigger/--at/--time-zone` پرچم‌ها | **به‌صورت زنده اجرا نشد** |

## اهداف یادگیری

- توضیح دهید روتین چیست و چه چیزی نیست.
- یک محرک انتخاب کنید (یک‌باره، تکرارشونده، رویدادی) و محدودیت‌هایش را رعایت کنید.
- روتین را به‌صورت فایل YAML بنویسید یا آن را از خط فرمان یا Python ایجاد کنید.
- سابقهٔ اجرا را بخوانید، روتین را متوقف کنید و **آن را حذف کنید** تا دیگر توکن مصرف نکند.

## پیش‌نیازها

- درس‌های ۱ تا ۲ (یک عامل مبتنی بر prompt) و برای حالت میزبانی‌شده، [درس ۴](../lesson-4-agentdeployment/README.md) و [درس ۵](../lesson-5-hosted-agents-production/README.md).
- یک پروژهٔ Microsoft Foundry با یک `gpt-5.1` استقرار، در یک [منطقهٔ پشتیبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (نه UK West، Switzerland West، Japan West، UAE North یا Norway East).
- نقش **Foundry User** یا بالاتر (یا بالاتر) در پروژه.
- Python 3.12+، ‏Azure CLI (`az login`) و Azure Developer CLI (`azd`) با افزونهٔ routines: `azd ext install azure.ai.routines`.

> **هزینه.** روتین همچنان فعال می‌شود و با هر بار فعال‌شدن، مدل را اجرا می‌کند تا زمانی که آن را حذف کنید. هر روتینی را که ایجاد می‌کنید حذف کنید. بخش [پاک‌سازی](#clean-up) باید از همان ابتدا در ذهنتان باشد، نه در پایان.

## ۱. روتین چیست

روتین یک قاعدهٔ ذخیره‌شده است: **یک محرک** به‌علاوهٔ **یک کنش**. با فعال‌شدن محرک، Foundry عامل شما را با ورودی ذخیره‌شده فراخوانی می‌کند. روتین این‌ها نیست:

| این مورد نیست | دلیل |
|-----------|-----|
| یک فراخوانی [A2A](../lesson-7-multi-agent-a2a/README.md) است | در A2A یک عامل، در حالی که شما منتظرید، عامل دیگری را فراخوانی می‌کند. روتین فراخواننده‌ای ندارد: بعداً خود پلتفرم فراخواننده است. |
| یک کار CI یا cron روی دستگاهتان | این کار در Foundry و با هویت عامل اجرا می‌شود، حتی وقتی لپ‌تاپتان خاموش است. |
| حلقهٔ خود عامل میزبانی‌شده | عامل میزبانی‌شده کد شما را هنگام فراخوانی اجرا می‌کند. روتین تعیین می‌کند *چه زمانی* آن را فراخوانی کند. ابزار یادآوری که فقط برای عامل‌های میزبانی‌شده است، به عامل اجازه می‌دهد خودش برای آینده زمان‌بندی کند. |

### محرک‌ها

| محرک `type` | زمان فعال‌شدن | محدودیت‌ها |
|----------------|-------|--------|
| `schedule` | با یک عبارت cron پنج‌فیلدی | حداقل ۵ دقیقه فاصله بین اجراها (سرویس رد می‌کند `*/2 * * * *`); `time_zone` الزامی (نام IANA یا Windows) |
| `timer` | یک‌بار، در زمان ISO 8601 همراه با اختلاف زمانی UTC | فقط یک‌بار اجرا می‌شود؛ تکرار نمی‌شود |
| `github_issue` | هنگام باز یا بسته‌شدن یک issue | به اتصال GitHub، مالک، مخزن و `issue_event` |
| `custom` (Teams) | با رسیدن پیام جدید به کانال | به اتصال Teams و جزئیات کانال نیاز دارد |

### کنش، ورودی و هویت

- کنش از نوع `invoke_agent_responses_api` (پروتکل Responses) یا `invoke_agent_invocations_api`است. هدف را با دقیقاً یکی از این موارد مشخص کنید: `agent_name` یا `agent_endpoint_id`. عامل‌های prompt و میزبانی‌شده کار می‌کنند؛ عامل‌های workflow کار نمی‌کنند.
- `input` چیزی است که عامل دریافت می‌کند. در محرک‌های رویدادی، payload رویداد جایگزین آن می‌شود.
- به‌طور پیش‌فرض، روتین با هویت **عامل**. `authorization.identity: creator` اجرا می‌شود، اما فقط هنگام ایجاد روتین می‌توانید آن را روی هویت خودتان تنظیم کنید.
- ارسال‌های ناموفق دوباره تلاش می‌شوند (تا ۵ بار تلاش). اجرا زمانی کامل علامت‌گذاری می‌شود که نقطهٔ پایانی عامل فراخوانی را با وضعیت 2xx بپذیرد، نه وقتی کار عامل تمام شود.

### فایل YAML یا خط فرمان؟

| استفاده کنید از | زمانی که |
|-----|------|
| فایل YAML (`--file`، یا `manage_routines.py create FILE`) | قابل بازبینی و تکرار است و در کنترل منبع نگهداری می‌شود |
| پرچم‌ها (`azd ai routine create --trigger ...`) | یک آزمایش سریع |

**نام فیلدها در ابزارهای مختلف فرق می‌کند.** فایل‌های موجود در [`routines/`](../../../lesson-10-routines/routines) از نام‌های camelCase استفاده می‌کنند `azd` انتظار دارد (`cronExpression`, `timeZone`, `agentName`). `azd` رد شد snake_case در `--file` در آزمون ما. ‏REST API و Python SDK از snake_case (`cron_expression`)استفاده می‌کنند، بنابراین `manage_routines.py` آن را برایتان تبدیل می‌کند.

## ۲. ایجاد عامل هدف

عامل نمونه فقط از دستورالعمل‌ها تشکیل شده است: چند یادداشت را به خلاصه‌ای از جلسهٔ روزانه در سه مورد تبدیل می‌کند. نقطهٔ پایانی را تنظیم کنید و سپس آن را ایجاد کنید.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## ۳. پیش‌نمایش روتین بدون ارسال آن

`--dry-run` فایل را اعتبارسنجی می‌کند (حداقل فاصلهٔ cron، منطقهٔ زمانی، یک محرک، یک فیلد عامل) و بدنهٔ SDK را چاپ می‌کند. چیزی ایجاد نمی‌شود.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## ۴. اجرای یک‌باره، پنج دقیقه از حالا

`--run-in-minutes` تاریخ جای‌نگهدار فایل را با «اکنون به‌علاوهٔ N دقیقه» در UTC جایگزین می‌کند.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

بلافاصله پس از ایجاد، `runs` از قبل یک اجرا نشان می‌دهد، `Running` در مرحلهٔ `queued`. پس از گذشت زمان، دوباره آن را اجرا کنید: وضعیتش به `Finished` / `completed`تبدیل می‌شود، با `attempt_source` `timer_delivery`، یک `response_id` و یک `task_id`. در آزمون ما اجرا حدود یک ثانیه پس از زمان محرک پایان یافت.

روتین را در صورت تقاضا با `dispatch`فعال کنید؛ ورودی فقط برای همین اجرا اعمال می‌شود:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## ۵. اجرا طبق زمان‌بندی، سپس توقف

روتین روزهای کاری را ایجاد و فهرست کنید، سپس آن را غیرفعال و دوباره فعال کنید. روتین غیرفعال هرگز اجرا نمی‌شود.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

دو `*.disabled.yaml` فایل، روتین‌های ایجادشده با `enabled: false`را نشان می‌دهند: جمع‌بندی پایان هفته و یکی با استفاده از `authorization.identity: creator`. آن‌ها را غیرفعال ایجاد کنید، با `show`بخوانید و فقط وقتی قصد دارید فعالشان کنید.

## ۶. همین کار با `azd`

`azd` همان فایل‌ها را می‌خواند. فرمان‌ها به نقطهٔ پایانی پروژه نیاز دارند (`-p`، یا `azd ai project set`) و یک نشست `az` با ورود به سیستم. در دستگاه کند، فراخوانی نخست ممکن است تا زمان ذخیره‌شدن توکن Azure CLI با خطای ورود به سیستم ناموفق شود؛ یک‌بار اجرا کنید `az account get-access-token` و دوباره تلاش کنید.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

پرچم‌ها برای آزمایش‌های سریع هستند، برای مثال `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. نوع محرک، نوع کنش و هویت ارسال فقط هنگام ایجاد قابل تنظیم‌اند؛ `update` بقیهٔ موارد را تغییر می‌دهد. اجرا کنید `azd ai routine create --help` برای دیدن فهرست کامل.

## پاک‌سازی

ابتدا **روتین‌ها و سپس عامل را حذف کنید**. روتینی که باقی بماند، همچنان عاملی را فراخوانی می‌کند که دیگر وجود ندارد؛ یا اگر عامل هنوز وجود داشته باشد، همچنان توکن مصرف می‌کند. نام‌هایی که هرگز ایجاد نشده‌اند، به‌سادگی پیام «not found» می‌دهند.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` باید پیش از حذف عامل، هیچ‌کدام از موارد شما را نشان ندهد.

## آزمودن بخش‌های آفلاین

از ریشهٔ مخزن اجرا کنید: `python -m unittest discover -v -s tests -p test_routines.py`. به دسترسی Azure نیاز ندارد.

## عیب‌یابی

| نشانه | علت و راه‌حل |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | فاصلهٔ cron کمتر از ۵ دقیقه است. از `*/5` یا فاصلهٔ بیشتر استفاده کنید. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | به فرمان `azd` ایجاد، یک فایل snake_case دادید. از camelCase استفاده کنید یا آن را با `manage_routines.py`. |
| `azd` با خطا روبه‌رو می‌شود `AzureDeveloperCLICredential: exit status 1` | کندی در `az` دریافت توکن. یک‌بار اجرا کنید `az account get-access-token` و سپس دوباره تلاش کنید. |
| `azd ai routine list` می‌گوید «No routines found» | در نسخهٔ 1.0.0 مشاهده شد، در حالی که سرویس روتین داشت. از `python manage_routines.py list`. |
| روتین یک‌باره هرگز اجرا نمی‌شود | `at` در گذشته قرار دارد، اختلاف زمانی UTC ندارد یا روتین غیرفعال است. |
| خطای 404 هنگام دریافت `response_id` | اجرای یک اجرا. در آزمون ما مشاهده شد؛ رکورد اجرا را از `runs` به‌جای آن بخوانید. |
| خطای مجوز | در پروژه به نقش Foundry User یا بالاتر نیاز دارید. |

## گام‌های بعدی

- اجراهای روتین، هزینه و خطاها را در [درس ۱۲: پایش در محیط عملیاتی](../lesson-12-production-monitoring/README.md).
- با فراخوانی‌های عامل‌به‌عامل در [درس ۷: A2A](../lesson-7-multi-agent-a2a/README.md).

## منابع

- [اجرای عامل‌ها با روتین‌ها (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ابزار یادآوری برای عامل‌های میزبانی‌شده (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->