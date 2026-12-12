# درس ۱۲: پایش عامل‌ها در محیط عملیاتی (ردیابی، KQL، ارزیابی پیوسته)

> **وضعیت:** در ۱۰ دسامبر ۲۰۲۶ بررسی شد. ردیابی سمت سرور به‌طور عمومی در دسترس است؛ ردیابی سمت کلاینت
> ردیابی، ارزیابی پیوسته و هشدارهای ارزیابی در **(پیش‌نمایش)**. مراحلی که اجرا شدند
> در برابر یک پروژه زنده Microsoft Foundry، در بخش **موارد اعتبارسنجی‌شده**.

[درس ۳](../lesson-3-agent-evals/README.md) به شما یاد داد پیش از راه‌اندازی یک عامل، آن را ارزیابی کنید و
مشاهده‌پذیری را معرفی کرد. این درس دربارهٔ **پس از راه‌اندازی**: است؛ درمی‌یابید کاربران واقعی چه
تجربه‌ای دارند، سرعت و هزینهٔ آن چقدر است و آیا کیفیت افت می‌کند یا نه، بدون آنکه گزارش‌ها را دستی بخوانید.

## آنچه یاد می‌گیرید

- اتصال یک منبع **Application Insights** مبتنی بر فضای کاری به پروژهٔ Foundry، تا هر اجرای عامل ردپا تولید کند.
- افزودن **ردیابی سمت کلاینت** (پیش‌نمایش) تا کد خودتان و اجرای عامل یک شناسهٔ ردپای مشترک داشته باشند.
- پرس‌وجو از داده‌های تله‌متری با **KQL**: برای مشاهدهٔ اجراهای اخیر، صدک‌های تأخیر، نرخ خطا، میزان استفاده از توکن و هزینه.
- اتصال یک **قاعدهٔ ارزیابی پیوسته** (پیش‌نمایش) تا نمونه‌ای از پاسخ‌های زنده به‌طور خودکار امتیازدهی شود و سپس امتیازها را بررسی کنید.
- بدانید چه کاری را `azd ai agent monitor` انجام می‌دهد (فقط برای عامل‌های میزبانی‌شده) و هشدارها در کجای کار قرار می‌گیرند.

## پیش‌نیازها

- درس‌های ۱ تا ۳ را گذرانده باشید؛ یک پروژهٔ Microsoft Foundry با یک `gpt-5.1` استقرار؛ `az login` انجام‌شده.
- Python نسخهٔ ۳٫۱۲ یا بالاتر و `pip install -r requirements.txt` در ریشهٔ مخزن، به‌علاوهٔ
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- مجوز ایجاد منبع Application Insights و فضای کاری Log Analytics، **Log Analytics Reader**
  برای اجرای پرس‌وجوها روی آن‌ها، و **Foundry User** برای هویت مدیریت‌شدهٔ پروژه (که قواعد ارزیابی به آن نیاز دارند).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` و جای‌نگهدارها را پر کنید.

## ۱. اتصال Application Insights به پروژه

یک فضای کاری Log Analytics و یک منبع Application Insights مبتنی بر فضای کاری ایجاد کنید و سپس آن را متصل کنید:
در پورتال Foundry، **بهره‌برداری > مدیریت** (یا **ساخت > عامل‌ها > ردپاها**) و **اتصال** یک منبع
Application Insights. سپس ردپاهای سمت سرور برای عامل‌های prompt و میزبانی‌شده به‌طور خودکار جریان می‌یابند؛
نیازی به افزودن کد نیست.

این کار را می‌توان در پورتال با یک کلیک انجام داد. برای خودکارسازی با اسکریپت، منابع را با استفاده از `az`ایجاد کنید، سپس یک اتصال پروژه با دسته‌بندی
اضافه کنید. این اتصال در ARM فرزند پروژه است `AppInsights` (اتصال در ARM فرزند پروژه است):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

رشتهٔ اتصال را در `.env` با مقدار `APPLICATIONINSIGHTS_CONNECTION_STRING` و شناسهٔ ARM مؤلفه را به‌عنوان
`APPINSIGHTS_RESOURCE_ID`قرار دهید. با ایجاد منبع App Insights، یک قاعدهٔ هشدار *ناهنجاری‌های شکست* آشکارساز هوشمند
نیز در گروه منابع شما ایجاد می‌شود؛ آن را در [پاک‌سازی](#clean-up).

## ۲. ایجاد عامل و ارسال ردپاها

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ردیابی سمت کلاینت، **پیش‌نمایش**) صادرکنندهٔ Azure Monitor را پیکربندی می‌کند، سه
پرسش را از طریق نقطهٔ پایانی Responses پروژه ارسال می‌کند و یک شناسهٔ **ردپا**. درخواست‌ها باید از طریق
نقطهٔ پایانی پروژه و همراه با یک `agent_reference`ارسال شوند؛ در غیر این صورت ارزیابی پیوسته نمی‌تواند آن‌ها را ببیند.
promptها و پاسخ‌ها **ثبت** نمی‌شوند، مگر اینکه `--record-content`را ارسال کنید؛ این کار را فقط در محیط توسعه انجام دهید.
`--entra-auth` به‌جای کلید رشتهٔ اتصال، با هویت Entra شما داده‌ها را صادر می‌کند (در اجرای زنده اعتبارسنجی نشده).

نمایش تله‌متری در Application Insights چند دقیقه طول می‌کشد. یک‌بار صبر کنید و سپس پرس‌وجو بگیرید. درست پس از
اتصال Application Insights، ممکن است چند دقیقه طول بکشد تا سرویس شروع به مسیریابی spanهای سمت سرور به آن کند:
در بررسی زنده، سه اجرای نخست که بلافاصله پس از اتصال ارسال شدند فقط spanهای سمت کلاینت داشتند و
اجراهای بعدی هر دو نوع را تولید کردند. اگر spanهای سمت سرور موجود نیستند، پس از کمی صبر پرسش‌های بیشتری ارسال کنید.

## ۳. پرس‌وجو از تله‌متری با KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

قیمت‌های بالا جای‌نگهدار هستند؛ از ارقام فعلی صفحهٔ قیمت‌گذاری Foundry استفاده کنید.
spanهای عامل در جدول `dependencies` قرار می‌گیرند. فیلدهایی که پرس‌وجوها استفاده می‌کنند و همگی در اجرای زنده مشاهده شدند:

| فیلد در `customDimensions` | معنا |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | اینکه کدام عامل و نسخه، span را تولید کرده‌اند |
| `gen_ai.request.model`, `gen_ai.response.model` | مدلی که درخواست شده و مدلی که پاسخ داده است (پاسخ دارای پسوند تاریخ است) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | توکن‌های هر فراخوانی مدل، روی spanهای `chat` قرار دارند |
| `gen_ai.conversation.id`, `gen_ai.response.id` | اتصال یک ردپا به یک مکالمه یا پاسخ |

دو نکته که معمولاً باعث تعجب می‌شوند:

- **هر اجرا دو بار ظاهر می‌شود.** سرویس، `invoke_agent <name>:<version>` را تولید می‌کند و با ردیابی سمت کلاینت،
  فرایند شما `invoke_agent <name>`را تولید می‌کند. span سرویس دارای `gen_ai.agent.version`است؛ پرس‌وجوهای اجرا، حجم و
  خطا فقط همان یکی را نگه می‌دارند تا هر اجرا فقط یک‌بار شمرده شود.
- **نام مدل‌ها پسوند تاریخ دارند** (برای مثال `gpt-5.1-2025-11-13`)؛ بنابراین بر اساس مدل گروه‌بندی کنید، نه نام استقرار.

در اجرای زنده مشاهده شد: (۳ پرسش): `chat` میانهٔ p50 حدود ۱٫۷ ثانیه، سرویس `invoke_agent` میانهٔ p50 حدود ۲٫۵ ثانیه، و
۲۶۶ توکن ورودی به‌علاوهٔ ۵۰۵ توکن خروجی. چون هیچ موردی شکست نخورد، پرس‌وجوی خطا ردیفی برنگرداند. پرس‌وجوهای شکستِ فراخوانی ابزار
برای شکست (`execute_tool`) به همین شکل نوشته می‌شوند، اما **در اجرای زنده اعتبارسنجی نشده‌اند**: عامل نمایشی هیچ ابزاری ندارد.

## ۴. امتیازدهی به ترافیک زنده با ارزیابی پیوسته (پیش‌نمایش)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

این قاعده با `responseCompleted`فعال می‌شود و درصدی از پاسخ‌ها را نمونه‌برداری می‌کند (`--sampling-rate`) و هزینه را با
`--max-hourly-runs` (پیش‌فرض سرویس، یعنی ۱۰۰ اجرا در ساعت،)محدود می‌کند. هر پاسخ نمونه‌برداری‌شده به یک اجرای ارزیابی تبدیل می‌شود
که ارزیاب‌ها به آن امتیاز می‌دهند (پیش‌فرض: ارتباط، پایبندی به وظیفه، خشونت)است. در ترافیک واقعی از نرخ نمونه‌برداری پایینی استفاده کنید. یک
نسخهٔ `scheduled` متغیر (`--interval-hours`, `--max-traces`) ردپاهای اخیر را طبق زمان‌بندی امتیازدهی می‌کند؛ این قابلیت
**در پیش‌نمایش** است و **در اجرای زنده اعتبارسنجی نشده**.

نتیجهٔ زنده: سه پاسخ، سه اجرای تکمیل‌شده تولید کردند. درخواست نامرتبطی که عامل به‌درستی
رد کرد، در ارتباط امتیاز ۱٫۰ گرفت و از آستانه عبور نکرد. این یادآوری می‌کند که پیش از
اقدام بر اساس شکست‌ها، آن‌ها را بررسی کنید: رد کردن درخواست می‌تواند رفتار درست باشد.

**کدام API؟?** این دوره از `openai_client.evals.create` به‌علاوهٔ `project_client.evaluation_rules.create_or_update`
استفاده می‌کند، چون این همان چیزی است که صفحهٔ Learn دربارهٔ ارزیابی پیوسته در حال حاضر مستند کرده است. SDK شرکت OpenAI پیامی چاپ می‌کند
`DeprecationWarning` که می‌گوید Evals API منسوخ شده است و Learn هم به آن اشاره‌ای نمی‌کند. پیش از ساختن چیزی بر پایهٔ این روش، صفحه را
دوباره بررسی کنید؛ این درس جایگزینی را حدس نمی‌زند.

## ۵. مشاهدهٔ گزارش‌های زنده با `azd ai agent monitor`

برای یک عامل **میزبانی‌شده** در (درس‌های ۴، ۵ و ۸) می‌توانید گزارش‌های کانتینر را به‌صورت جریانی دریافت کنید:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

این روش برای عامل prompt این درس کار نمی‌کند. پرچم‌ها با `azd ai agent monitor
--help` (azd agents 1.3.1) بررسی شدند، اما فرمان **در اجرای زنده اعتبارسنجی نشد**.

## ۶. هشدارها و داشبورد (گام بعدی)

به‌جز اینکه با ایجاد Application Insights، یک قاعدهٔ هشدار *ناهنجاری‌های شکست* هم ایجاد می‌شود، این بخش در اجرای زنده اعتبارسنجی نشده است.
برگهٔ **ساخت > عامل‌ها > پایش** در Foundry، ارزیابی‌های تکرارشونده و تیم‌قرمز زمان‌بندی‌شده را نمایش می‌دهد (پیش‌نمایش)
و هشدارهای ارزیابی را (در پیش‌نمایش)قواعد هشدار Azure Monitor را بر اساس KQL خودتان تنظیم کنید؛ (برای نمونه، نرخ خطا بالاتر از
یک آستانه) باشد. گام بعدی، ساختن این قواعد از روی پرس‌وجوهای بخش `kql_queries.py`.

## موارد اعتبارسنجی‌شده

در ۱۰ دسامبر ۲۰۲۶ با azd agents 1.3.1، azure-ai-projects 2.11.0،
azure-monitor-opentelemetry 1.8.12، azure-monitor-query 2.0.0 و openai 3.63.0، در برابر یک پروژهٔ زنده اعتبارسنجی شد:
ایجاد منابع، اتصال پروژه، `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` و `errors` با فیلتر نهایی روی `gen_ai.agent.version`بررسی شدند
در مقایسه با شمارش خام هر دو نوع span؛ `trace`, `latency` و `tokens` در اجرای قبلی),
`create_evaluation_rule.py` (ارزیاب‌ها، continuous، list، results، pause، resume، delete) و پاک‌سازی.
پرس‌وجوی `errors` هیچ ردیفی برنگرداند، چون چیزی شکست نخورد؛ بنابراین مسیر شکست آن در اجرای زنده آزموده نشد.
**در اجرای زنده اعتبارسنجی نشده:** قاعدهٔ زمان‌بندی‌شده، `--entra-auth`, `--record-content`, `azd ai agent monitor`,
پرس‌وجوهای شکستِ فراخوانی ابزار، قواعد هشدار و نماهای پورتال. آزمون‌های آفلاین در
`tests/test_production_monitoring.py` به شبکه نیاز ندارند.

## پاک‌سازی

به این ترتیب حذف کنید. ابتدا قواعد زمان‌بندی‌شده را حذف کنید تا دیگر هزینه‌ای ایجاد نکنند:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## عیب‌یابی

| نشانه | راه‌حل |
|---|---|
| پرس‌وجوها هیچ ردیفی برنمی‌گردانند | پس از اجرا چند دقیقه صبر کنید؛ بازهٔ زمانی و `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | را بررسی کنید. اگر دستگاه کند است، مقدار `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| اجراهای ارزیابی با وضعیت شکست پایان می‌یابند | عامل را از طریق نقطهٔ پایانی Responses پروژه و همراه با یک `agent_reference`. |
| مجوز قاعدهٔ ارزیابی رد می‌شود | به هویت مدیریت‌شدهٔ پروژه نقش **Foundry User** را روی منبع Foundry بدهید. |
| پرس‌وجو ممنوع است | نقش **Log Analytics Reader** (و برای جدول‌های محافظت‌شده، Privileged Monitoring Data Reader را اضافه کنید). |
| از API پرس‌وجو پاسخ HTTP 429 دریافت می‌شود | ابزار کمکی صبر می‌کند و دوباره تلاش می‌کند؛ بازه را کوتاه‌تر کنید. |
| تعدادها دو برابر به نظر می‌رسند | دارید spanهای کلاینت و سرویس را می‌شمارید؛ بر اساس `gen_ai.agent.version`. |

## منابع

- [راه‌اندازی ردیابی برای عامل‌های Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ردیابی سمت کلاینت (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [ارزیابی پیوسته و زمان‌بندی‌شده (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [داشبورد پایش عامل‌ها](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## گام‌های بعدی

- از این سیگنال‌ها برای بهبود عامل در [درس ۹](../../../lesson-9-agent-optimizer).
- انتشارها را بر اساس ارزیابی‌ها کنترل کنید و در [درس ۱۳](../../../lesson-13-agent-cicd).
- با استفاده از [درس ۱۰: روال‌ها](../lesson-10-routines/README.md) (پیش‌نمایش).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->