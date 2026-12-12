# درس ۱۰: اجرای عامل‌ها طبق زمان‌بندی یا رویداد با روتین‌ها (پیش‌نمایش)

> **پیش‌نمایش.** روتین‌ها و `azd ai routine` افزونه در حالت پیش‌نمایش هستند و ممکن است تغییر کنند. این درس در ۱۰ دسامبر ۲۰۲۶ با Microsoft Learn و سرویس زنده تطبیق داده شد (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

تا اینجا هر بار خودتان اجرای عامل را شروع کرده‌اید. یک **روتین** به Microsoft Foundry می‌گوید وقتی یک محرک فعال شد، عامل را برای شما فراخوانی کند: در زمانی مشخص، طبق زمان‌بندی cron یا با رسیدن یک رویداد. در این درس یک عامل کوچک «خلاصهٔ جلسهٔ روزانه» می‌سازید، آن را با یک روتین یک‌باره و یک روتین cron اجرا می‌کنید، اجراها را بررسی می‌کنید و همه‌چیز را حذف می‌کنید.

## موارد اعتبارسنجی‌شده

| بخش | وضعیت |
|------|--------|
| آزمون‌های آفلاین (`tests/test_routines.py`): طرح‌وارهٔ YAML، حداقل فاصلهٔ cron، منطق کمکی، فرمان‌های README، بدون شناسه | به‌صورت محلی موفق؛ CI آن‌ها را در هر درخواست ادغام اجرا می‌کند |
| ساخت عامل و روتین‌ها با Python SDK؛ یک روتین یک‌باره و یک روتین `*/5` cron هر کدام فعال شدند و به پایان رسیدند؛ `enable`, `disable`, `dispatch`, `list`, `delete` | اجرای زنده در ۱۰ دسامبر ۲۰۲۶ |
| `azd ai routine create --file`, `show`, `delete` | اجرای زنده. `list` با وجود وجود روتین‌ها، «هیچ روتینی یافت نشد» را برگرداند؛ از SDK استفاده کنید `list` (به [عیب‌یابی](#troubleshooting)) |
| خواندن پاسخ عامل برای اجرای روتین | **تأییدنشده.** رکورد اجرا یک `response_id`می‌دهد، اما دریافت آن از Responses API در آزمون ما خطای 404 برگرداند |
| محرک‌های رویدادی (`github_issue`، Teams `custom`) | **اجرا‌نشده.** به اتصال GitHub یا Teams نیاز دارند؛ فقط بر اساس Learn شرح داده شده‌اند |
| `azd ai routine update`، و `create` با `--trigger/--at/--time-zone` پرچم‌ها | **به‌صورت زنده اجرا‌نشده** |

## اهداف یادگیری

- توضیح دهید روتین چیست و چه چیزی نیست.
- یک محرک را انتخاب کنید (یک‌باره، تکرارشونده، رویدادی) و محدودیت‌های آن را رعایت کنید.
- یک روتین را به‌صورت فایل YAML بنویسید یا آن را از خط فرمان یا Python ایجاد کنید.
- تاریخچهٔ اجرا را بخوانید، روتینی را متوقف کنید و **آن را حذف کنید** تا دیگر توکن مصرف نکند.

## پیش‌نیازها

- درس‌های ۱ تا ۲ (یک عامل مبتنی بر فرمان) و برای حالت میزبانی‌شده، [درس ۴](../lesson-4-agentdeployment/README.md) و [درس ۵](../lesson-5-hosted-agents-production/README.md).
- یک پروژهٔ Microsoft Foundry با یک `gpt-5.1` استقرار، در یک [منطقهٔ پشتیبانی‌شده](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (نه UK West، Switzerland West، Japan West، UAE North یا Norway East).
- نقش **کاربر Foundry** یا بالاتر (یا بالاتر) در پروژه.
- Python 3.12+، ‏Azure CLI (`az login`) و Azure Developer CLI (`azd`) به‌همراه افزونهٔ روتین‌ها: `azd ext install azure.ai.routines`.

> **هزینه.** یک روتین همچنان فعال می‌شود و در هر بار فعال‌شدن مدل را اجرا می‌کند تا زمانی که آن را حذف کنید. هر روتینی را که ایجاد می‌کنید حذف کنید. بخش [پاک‌سازی](#clean-up) باید از همان ابتدا در ذهن شما باشد، نه در پایان.

## ۱. روتین چیست

روتین یک قاعدهٔ ذخیره‌شده است: **یک محرک** به‌علاوهٔ **یک کنش**. وقتی محرک فعال می‌شود، Foundry عامل شما را با ورودی ذخیره‌شده فراخوانی می‌کند. روتین این موارد نیست:

| این مورد نیست | چرا |
|-----------|-----|
| یک فراخوانی [A2A](../lesson-7-multi-agent-a2a/README.md) است | در A2A یک عامل، هنگامی که منتظر هستید، عامل دیگری را فراخوانی می‌کند. روتین فراخواننده‌ای ندارد: بعداً پلتفرم فراخواننده است. |
| یک کار CI یا cron روی دستگاه شما | این در Foundry و با هویت عامل اجرا می‌شود، حتی وقتی لپ‌تاپ شما خاموش است. |
| حلقهٔ خود عامل میزبانی‌شده | یک عامل میزبانی‌شده هنگام فراخوانی، کد شما را اجرا می‌کند. روتین تصمیم می‌گیرد *چه زمانی* آن را فراخوانی کند. در عوض، ابزار یادآوریِ مخصوص عامل میزبانی‌شده به عامل اجازه می‌دهد خودش برای آینده زمان‌بندی کند. |

### محرک‌ها

| محرک `type` | زمان فعال‌شدن | محدودیت‌ها |
|----------------|-------|--------|
| `schedule` | بر اساس عبارت cron پنج‌فیلدی | حداقل ۵ دقیقه فاصله بین اجراها (سرویس رد می‌کند `*/2 * * * *`); `time_zone` الزامی (نام IANA یا Windows) |
| `timer` | یک‌بار، در زمان ISO 8601 با اختلاف ساعت UTC | فقط یک‌بار اجرا می‌شود؛ تکرار نمی‌شود |
| `github_issue` | هنگام باز یا بسته‌شدن یک مسئله | به اتصال GitHub، مالک، مخزن و `issue_event` |
| `custom` (Teams) | هنگام دریافت پیام جدید در کانال | به اتصال Teams و جزئیات کانال نیاز دارد |

### کنش، ورودی و هویت

- کنش از نوع `invoke_agent_responses_api` (پروتکل Responses) یا `invoke_agent_invocations_api`است. مقصد را با دقیقاً یکی از این موارد مشخص کنید: `agent_name` یا `agent_endpoint_id`. عامل‌های مبتنی بر فرمان و میزبانی‌شده کار می‌کنند؛ عامل‌های گردش‌کار کار نمی‌کنند.
- `input` چیزی است که عامل دریافت می‌کند. برای محرک‌های رویدادی، محتوای رویداد جایگزین آن می‌شود.
- به‌طور پیش‌فرض، روتین با **هویت عامل**. `authorization.identity: creator` آن را با هویت شما اجرا می‌کند، اما فقط هنگام ایجاد روتین می‌توانید این گزینه را تنظیم کنید.
- ارسال‌های ناموفق دوباره تلاش می‌شوند (تا ۵ بار). اجرا زمانی کامل علامت‌گذاری می‌شود که نقطهٔ پایانی عامل فراخوانی را با وضعیت 2xx بپذیرد، نه زمانی که عامل کارش را به پایان برساند.

### فایل YAML یا خط فرمان؟

| استفاده از | زمانی که |
|-----|------|
| یک فایل YAML (`--file`، یا `manage_routines.py create FILE`) | قابل بازبینی، تکرارپذیر و قابل ثبت در کنترل منبع است |
| پرچم‌ها (`azd ai routine create --trigger ...`) | برای یک آزمایش سریع مناسب‌اند |

**نام فیلدها در ابزارهای مختلف متفاوت است.** فایل‌های موجود در [`routines/`](../../../lesson-10-routines/routines) از نام‌های camelCase استفاده می‌کنند `azd` انتظار دارد (`cronExpression`, `timeZone`, `agentName`). `azd` رد شد snake_case در `--file` در آزمون ما. REST API و Python SDK از snake_case (`cron_expression`)استفاده می‌کنند، بنابراین `manage_routines.py` برای شما تبدیل می‌کند.

## ۲. ایجاد عامل مقصد

عامل نمونه فقط شامل دستورالعمل‌هاست: چند یادداشت را به خلاصه‌ای سه‌نکته‌ای از جلسهٔ روزانه تبدیل می‌کند. نقطهٔ پایانی را تنظیم کنید و سپس آن را ایجاد کنید.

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

## ۳. پیش‌نمایش یک روتین بدون ارسال آن

`--dry-run` فایل را اعتبارسنجی می‌کند (حداقل فاصلهٔ cron، منطقهٔ زمانی، یک محرک و یک فیلد عامل) و بدنهٔ SDK را چاپ می‌کند. چیزی ایجاد نمی‌شود.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## ۴. یک‌بار اجرا، پنج دقیقه از حالا

`--run-in-minutes` تاریخ جای‌نگهدار فایل را با «اکنون به‌علاوهٔ N دقیقه» به وقت UTC جایگزین می‌کند.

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

بلافاصله پس از ایجاد، `runs` از قبل یک اجرا را نشان می‌دهد، `Running` در مرحلهٔ `queued`. پس از گذشت زمان دوباره آن را اجرا کنید: به `Finished` / `completed`تبدیل می‌شود، با `attempt_source` `timer_delivery`، یک `response_id` و یک `task_id`. در آزمون ما اجرا حدود یک ثانیه پس از زمان محرک پایان یافت.

یک روتین را در صورت نیاز با `dispatch`فعال کنید؛ ورودی فقط برای همین اجرا اعمال می‌شود:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## ۵. طبق زمان‌بندی اجرا و سپس متوقف کنید

روتین روزهای کاری را ایجاد و فهرست کنید، سپس آن را غیرفعال و دوباره فعال کنید. یک روتین غیرفعال هرگز اجرا نمی‌شود.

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

## ۶. همان کار با `azd`

`azd` همان فایل‌ها را می‌خواند. فرمان‌ها به یک نقطهٔ پایانی پروژه نیاز دارند (`-p`، یا `azd ai project set`) و یک نشستِ واردشده `az` . در دستگاه کند، فراخوانی نخست ممکن است تا زمان ذخیره‌شدن نشانهٔ Azure CLI با خطای ورود ناموفق شود؛ یک‌بار اجرا کنید `az account get-access-token` و دوباره تلاش کنید.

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

پرچم‌ها برای آزمایش‌های سریع هستند، برای مثال `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. نوع محرک، نوع کنش و هویت ارسال را فقط هنگام ایجاد می‌توان تنظیم کرد؛ `update` بقیهٔ موارد را تغییر می‌دهد. اجرا کنید `azd ai routine create --help` تا فهرست کامل را ببینید.

## پاک‌سازی

ابتدا **روتین‌ها و سپس عامل را حذف کنید**. روتینی که باقی بماند، همچنان عاملی را فراخوانی می‌کند که دیگر وجود ندارد؛ یا اگر عامل هنوز وجود داشته باشد، به مصرف توکن ادامه می‌دهد. نام‌هایی که هرگز ایجاد نشده‌اند، به‌سادگی پیام «یافت نشد» می‌دهند.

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

`list` باید پیش از حذف عامل نشان دهد که چیزی از شما باقی نمانده است.

## بخش‌های آفلاین را آزمایش کنید

از ریشهٔ مخزن: `python -m unittest discover -v -s tests -p test_routines.py`. به دسترسی Azure نیاز ندارد.

## عیب‌یابی

| نشانه | علت و راه‌حل |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | فاصلهٔ cron کمتر از ۵ دقیقه است. از `*/5` یا فاصلهٔ بیشتر استفاده کنید. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | به فرمان `azd` ایجاد، یک فایل snake_case داده‌اید. از camelCase استفاده کنید یا آن را با `manage_routines.py`. |
| `azd` ناموفق است و `AzureDeveloperCLICredential: exit status 1` | کندی `az` دریافت نشانه. یک‌بار اجرا کنید `az account get-access-token` و سپس دوباره تلاش کنید. |
| `azd ai routine list` می‌گوید «هیچ روتینی یافت نشد» | در نسخهٔ 1.0.0 دیده شد، درحالی‌که سرویس روتین داشت. از `python manage_routines.py list`. |
| یک روتین یک‌باره هرگز فعال نمی‌شود | `at` در گذشته است، اختلاف ساعت UTC ندارد یا روتین غیرفعال است. |
| هنگام دریافت `response_id` | اجرای یک روتین، خطای 404 رخ می‌دهد. در آزمون ما دیده شد؛ رکورد اجرا را از `runs` بخوانید. |
| خطای مجوز | در پروژه به نقش کاربر Foundry یا بالاتر نیاز دارید. |

## گام‌های بعدی

- اجراها، هزینه و خطاهای روتین را در [درس ۱۲: پایش در محیط عملیاتی](../lesson-12-production-monitoring/README.md).
- با فراخوانی‌های عامل‌به‌عامل در [درس ۷: ‏A2A](../lesson-7-multi-agent-a2a/README.md).

## منابع

- [اجرای عامل‌ها با روتین‌ها (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ابزار یادآوری برای عامل‌های میزبانی‌شده (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->