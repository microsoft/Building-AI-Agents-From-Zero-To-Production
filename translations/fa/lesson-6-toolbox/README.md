# درس ۶: جعبه‌ابزار Microsoft — ابزارهای تحت حاکمیت برای عامل‌ها

به‌کمک [درس ۵](../lesson-5-hosted-agents-production/README.md) عامل میزبانی‌شده‌تان اجرا می‌شود
در محیط عملیاتی، با وضعیت ذخیره‌سازی و حاکمیتی که سازمانتان نیاز دارد. اما به
عامل درس ۴ برگردید: هر ابزار در آن **به‌صورت ثابت** در `main.py` کد قرار گرفته بود — نشانی اینترنتی Microsoft Learn MCP، مخزن برداری جست‌وجوی فایل،
و موارد دیگر. این برای یک عامل جواب می‌دهد، اما **قابل** گسترش به
سازمانی با ده‌ها عامل و تیم نیست.

در این درس **Microsoft Toolbox**: معرفی می‌شود؛ روشی که Foundry برای تعریف مجموعه‌ای گزینش‌شده از
ابزارها **یک‌بار**, مدیریت **مرکزی آن‌ها**, و در دسترس قرار دادنشان برای هر عامل از طریق یک نقطه پایانی **واحد و
تحت حاکمیت**. سرویس [Toolbox به‌طور کلی در دسترس است](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
وضعیت انتشار ابزارهای منفرد و یکپارچه‌سازی‌های کلاینت ممکن است متفاوت باشد.

## اهداف یادگیری

در پایان این درس می‌توانید:

- مسئله پراکندگی ابزارها را که Toolbox حل می‌کند توضیح دهید.
- نحوه ساخت، کشف، استفاده و حاکمیت ابزارهای toolbox را شرح دهید.
- **یک نسخه** از toolbox را با Foundry SDK بسازید.
- **از** یک toolbox از طریق یک نقطه پایانی MCP، با عامل محلی Microsoft Agent Framework استفاده کنید.
- از **نسخه‌بندی** برای ارائه تغییرات ابزار بدون تغییر کد عامل یا استقرار مجدد استفاده کنید.
- اعمال **حاکمیت**: RBAC، تزریق اعتبارنامه و سیاست‌های محافظتی (RAI) را به‌کار ببندید.

---

## پیش‌نیازها

1. تکمیل [درس ۴](../lesson-4-agentdeployment/README.md) و ترجیحاً
   [درس ۵](../lesson-5-hosted-agents-production/README.md).
2. یک **پروژه Microsoft Foundry** با مجوز ایجاد و مدیریت منابع toolbox.
3. **Azure CLI** احراز هویت‌شده: `az login`. نمونه برای
   `https://ai.azure.com/.default` با استفاده از هویت توسعه‌دهنده‌تان، درخواست توکن می‌دهد.
4. **Python 3.12+** با وابستگی‌های دوره نصب‌شده (`python -m pip install -r requirements.txt`
   از ریشه مخزن).
5. یک استقرار مدل (برای مثال `gpt-5.1`). در ریشه `.env`مقدار `FOUNDRY_PROJECT_ENDPOINT`
   را روی نقطه پایانی پروژه‌تان و `FOUNDRY_MODEL` را روی **نام استقرار**.

---

## ۱. مسئله: پراکندگی ابزارها

یک عامل ممکن است به ابزارهای زیادی وابسته باشد — APIهای REST، سرورهای MCP، اتصال‌دهنده‌ها و جریان‌ها — که هرکدام
مدل احراز هویت و تیم مالک خود را دارند. با گسترش در سراسر یک سازمان:

- تیم‌ها **ابزارهای یکسان را دوباره پیاده‌سازی می‌کنند** و به‌طور مستقل پیش می‌روند.
- **اعتبارنامه‌ها تکراری می‌شوند** و در میان عامل‌ها و مخازن پراکنده می‌شوند.
- **حاکمیت یکدست نمی‌ماند** — هر عامل سیاست‌ها را (اعمال می‌کند یا فراموششان می‌کند) و مسئولیت آن را به‌تنهایی بر عهده دارد.
- همچنین **دید اندکی** درباره ابزارهای موجود یا کاربران آن‌ها وجود دارد.

توسعه‌دهندگان متوقف می‌شوند — نه به این دلیل که مدل‌ها توانایی ندارند، بلکه چون **یکپارچه‌سازی ابزارها به
گلوگاه**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

سازمان‌ها از قبل زیرساخت‌هایی مانند دروازه‌ها، خزانه‌های اعتبارنامه، سیاست‌ها و مشاهده‌پذیری را دارند.
آنچه کم بود، تجربه‌ای برای توسعه‌دهندگان بود که همه این‌ها را در قالب چیزی **قابل استفاده مجدد،
قابل کشف و به‌طور پیش‌فرض تحت حاکمیت**. بسته‌بندی کند. Toolbox همین است.

---

## ۲. Toolbox چیست

یک **Toolbox** یک **منبع مدیریت‌شده در Foundry**. است. مجموعه‌ای گزینش‌شده از ابزارها را یک‌بار تعریف و آن‌ها را
به‌طور مرکزی در Foundry مدیریت می‌کنید و از طریق **یک نقطه پایانی سازگار با MCP** در اختیار هر
عاملی قرار می‌دهید. پلتفرم هنگام اجرا، **تزریق اعتبارنامه، نوسازی توکن و
اجرای سیاست‌های سازمانی را مدیریت می‌کند**.

از آنجا که toolbox منبعی مدیریت‌شده است، می‌توانید ابزارها را اضافه، حذف یا دوباره پیکربندی کنید **بدون
تغییر کد عاملتان** — عامل همیشه به همان نقطه پایانی متصل می‌شود.

نمای کلی [Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
چهار روش کار با ابزارها را شرح می‌دهد:

| بخش | قابلیتی که فراهم می‌کند |
|--------|-----------------|
| **ساخت** | ابزارها را انتخاب کنید، اتصال‌هایشان را پیکربندی و نسخه‌ای منتشر کنید. |
| **کشف** | از جست‌وجوی ابزار استفاده کنید تا بدون فهرست کردن همه تعریف‌ها در هر درخواست مدل، ابزارهای مرتبط را پیدا کنید. |
| **استفاده** | یک عامل را به یک نقطه پایانی سازگار با MCP متصل کنید تا ابزارها را کشف و فراخوانی کند. |
| **حاکمیت** | دسترسی، سیاست‌ها و ارتقای نسخه را به‌طور مرکزی مدیریت کنید. |

رابط استفاده **باز است**: هر محیط اجرا یا کلاینت سازگار با MCP می‌تواند از toolbox استفاده کند —
از جمله Microsoft Agent Framework، LangGraph، GitHub Copilot، Claude Code، Microsoft Copilot Studio یا
کد سفارشی.

Toolboxها میان انواع عامل‌ها مشترک‌اند و به عامل‌های میزبانی‌شده محدود نیستند.
یک عامل prompt که از harness ‏Microsoft Copilot استفاده می‌کند **(پیش‌نمایش)** می‌تواند یک toolbox را فراخوانی کند، اما
هویت نمونه خودش به نقش **Foundry User** در پروژه نیاز دارد، جدا از نقش کاربری شما.
این نقش را فقط پس از ایجاد عامل اختصاص دهید؛ به پیش‌نیازهای
[هویت harness](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### مراجعه کنید.

انواع ابزارهایی که toolbox می‌تواند دربر بگیرد **عامل‌به‌عامل
(A2A)** · Fabric IQ · جست‌وجوی ابزار · Work IQ · خودکارسازی مرورگر · ارجاع به مهارت‌ها (پیش‌نمایش)، به‌علاوه یک
**محافظ (RAI) که** در لایه toolbox اعمال می‌شود.

> **نکته:** از نام‌های متمایز و توضیحات روشن استفاده کنید تا مدل بتواند ابزارهای مشابه را از هم تشخیص دهد.
> راهنمای [toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> را برای پشتیبانی بر اساس ابزار، منطقه، مدل و کلاینت بررسی کنید.

---

## ۳. ساخت toolbox

با `azure-ai-projects` بسته دوره، از `project.toolboxes.create_version` و یک کلاس ابزار مخصوص toolbox استفاده کنید. نمونه زیر نسخه‌ای منتشر می‌کند که شامل جست‌وجوی فقط‌خواندنی مستندات
Microsoft Learn
است. **اجرای آن در پروژه Foundry شما می‌نویسد.**. اگر از قبل
toolbox دارید، از این مرحله بگذرید و از نقطه پایانی مصرف‌کننده آن استفاده کنید.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

سرور عمومی Learn MCP به اعتبارنامه پایین‌دستی نیاز ندارد. برای سروری محافظت‌شده،
یک **اتصال Foundry را** پیکربندی و به آن ارجاع دهید `project_connection_id`؛ کلید API را در عاملتان قرار ندهید.
همچنین می‌توانید toolboxها را با REST API مدیریت کنید، `azd`یا با Foundry Toolkit.

---

## ۴. استفاده از toolbox در عاملتان

یک toolbox یک **نقطه پایانی MCP**. ارائه می‌کند. دو الگو وجود دارد:

| نقش | نقطه پایانی | زمان استفاده |
|------|----------|-------------|
| **مصرف‌کننده toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | عامل‌ها را متصل می‌کند. همیشه **نسخه پیش‌فرض را ارائه می‌دهد**. |
| **توسعه‌دهنده toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | پیش از ارتقا، نسخه‌ای مشخص را آزمایش می‌کند. |

> **عامل‌ها را به نقطه پایانی *مصرف‌کننده* متصل کنید.** از آنجا که همیشه نسخه پیش‌فرض را ارائه می‌دهد، می‌توانید
> نسخه‌های جدید را ارتقا دهید **بدون تغییر کد عامل یا استقرار مجدد**.

### عامل محلی را متصل کنید

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) از `FoundryToolbox`استفاده می‌کند که بسته
پیش‌انتشار `agent-framework-foundry-hosting` آن را فراهم می‌کند. برخلاف ابزار MCP میزبانی‌شده‌ای که سرویس مدل فراخوانی می‌کند،
این آداپتور در فرایند عامل شما اجرا می‌شود. احراز هویت **هم برای** کشف ابزار و هم برای فراخوانی ابزار
را انجام می‌دهد و تنظیمات تأیید هر ابزار در toolbox را به درخواست‌های تأیید Agent Framework نگاشت می‌کند.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

این متغیرها را در ریشه `.env`خود تنظیم کنید. از نقطه پایانی HTTPS معتبر toolbox خودتان استفاده کنید:
آداپتور یک توکن bearer از Foundry را به آن نشانی اینترنتی می‌فرستد.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **ابتدا بررسی کنید.** از یک کلاینت MCP احراز هویت‌شده با **نقطه پایانی مختص نسخه** و
> `tools/list` برای بررسی نام ابزارها استفاده کنید. فهرست‌سازی، کشف را ثابت می‌کند نه دسترسی پایین‌دستی را؛ پیش از ارتقای نسخه، یک فراخوانی ابزار
> فقط‌خواندنی را آزمایش کنید.

### نمونه مصرف را اجرا کنید

از ریشه مخزن:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

نشانی اینترنتی DevUI محلی را که برای درگاه **8096**. چاپ شده باز کنید. اگر از شما خواسته شد، از توکن DevUI چاپ‌شده در
ترمینالتان استفاده کنید؛ این توکن فقط برای همین نشست محلی است. در مثال بالا، بپرسید: «در Microsoft
Learn پیش‌نیازهای یک toolbox در Foundry را جست‌وجو کن.» پیش از
تأیید جست‌وجو، نام و آرگومان‌های ابزار را بررسی کنید. اگر کشف یا فراخوانی با `401` یا `403`برگشت، بررسی کنید کدام هویت
به toolbox دسترسی دارد و جداگانه کدام اتصال به سرویس پایین‌دستی آن دسترسی دارد.

برای بررسی سیم‌کشی نمونه **بدون Azure،**, اجرا کنید `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
این نمونه از سرور MCP حلقه‌بازگشت و توکن ساختگی استفاده می‌کند، نه از پروژه Foundry.

---

## ۵. نسخه‌بندی: ارائه امن تغییرات ابزار

نسخه‌بندی Toolbox کنترل صریحی بر زمان اعمال تغییرات در اختیارتان می‌گذارد:

1. **ایجاد** یک نسخه جدید از toolbox با مجموعه ابزارهای به‌روزشده.
2. **آزمایش** آن با نقطه پایانی مختص نسخه (توسعه‌دهنده) .
3. **ارتقا** آن به `default_version` وقتی آماده شدید.

هر عاملی که به نقطه پایانی **مصرف‌کننده** اشاره می‌کند، نسخه ارتقایافته را به‌طور خودکار دریافت می‌کند — **بدون
تغییر کد و بدون استقرار مجدد**. (اولین نسخه‌ای که ایجاد می‌کنید به‌طور خودکار به نسخه پیش‌فرض ارتقا می‌یابد.)

این معادل حاکمیتی ابزار برای استقرار آبی/سبز است: تغییری را در محیطی مجزا اعتبارسنجی می‌کنید،
سپس نسخه پیش‌فرض را هم‌زمان برای همه مصرف‌کنندگان تغییر می‌دهید.

---

## ۶. حاکمیت: چگونه Toolbox کنترل را بهبود می‌دهد

Toolbox به‌طور پیش‌فرض **تحت حاکمیت است**. اهرم‌های حاکمیتی که باید بشناسید:

- **RBAC.** نقش **Foundry User** را در پروژه toolbox به **توسعه‌دهنده‌ای** اعطا کنید که
  نسخه‌ها را مدیریت می‌کند؛ و در جریان‌های OAuth، به هر **کاربر نهایی** که هویتش واسطه‌گری می‌شود نیز این نقش را بدهید.
  عامل‌های prompt نیز به این نقش در هویت نمونه خودشان نیاز دارند. برای عامل‌های میزبانی‌شده،
  هویت فراخواننده و الزامات احراز هویت اتصال را بررسی کنید و فرض نکنید که
  مجوزهای توسعه‌دهنده‌تان به محیط اجرا نیز منتقل می‌شود.
- **اعتبارنامه‌های متمرکز.** اعتبارنامه‌های ابزار در **اتصال‌های**, Foundry ذخیره می‌شوند، نه در کد عامل
  یا `.env` فایل‌ها. پلتفرم آن‌ها را تزریق و توکن‌ها را هنگام اجرا نوسازی می‌کند.
- **محافظ‌ها (سیاست RAI).** یک سیاست مشخص هوش مصنوعی مسئولانه را از طریق
  `policies.rai_config.rai_policy_name`به نسخه‌ای از toolbox پیوست کنید. این سیاست در **لایه toolbox**, مستقل از هر
  فیلتر محتوای سطح مدل اجرا می‌شود و ورودی‌ها و خروجی‌های ابزار را غربال می‌کند.
- **تأیید MCP.** `tools/list` سیاست هر ابزار را گزارش می‌کند. نقطه پایانی toolbox **خودش**
  فراخوانی را `tools/call` برای `require_approval="always"`مسدود نمی‌کند: **محیط اجرای عامل** باید پیش از هر فراخوانی مکث کند و
  منتظر تصمیم کاربر بماند. سیاست فراداده آداپتور را با گزینه کلی «هرگز نیاز نباشد» لغو نکنید. به
  مراجعه کنید: [اجرای تأیید ابزار](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **شبکه‌سازی خصوصی.** Toolbox از پیکربندی‌های شبکه مجازی برای سازمان‌هایی پشتیبانی می‌کند که می‌خواهند
  ترافیک را درون شبکه خود نگه دارند.
- **دیدپذیری.** از آنجا که ابزارها به‌طور مرکزی فهرست‌بندی می‌شوند، سرانجام فهرستی از آنچه
  وجود دارد و کسانی که از آن استفاده می‌کنند در اختیار دارید.

---

## تمرین‌های عملی

1. **بازآرایی درس ۴.** عامل درس ۴ ابزار Microsoft Learn MCP را به‌صورت ثابت در کد دارد. طرحی ارائه کنید که نشان دهد چگونه
   آن ابزار را به یک `agent-tools` toolbox منتقل می‌کنید و `main.py` را به نقطه پایانی مصرف‌کننده toolbox
   هدایت می‌کنید. چه چیزی در `main.py`تغییر می‌کند؟ چه چیزی دیگر آنجا نخواهد بود؟
2. **طراحی ارتقای نسخه.** باید ابزار Web Search را به یک toolbox فعال که پنج
   عامل از آن استفاده می‌کنند اضافه کنید. ترتیب ایجاد ← آزمایش ← ارتقا را شرح دهید و توضیح دهید چرا هیچ‌یک از پنج عامل
   نیازی به استقرار مجدد ندارند.
3. **انتخاب هویت‌های احراز هویت.** برای یک عامل میزبانی‌شده که از طریق یک
   toolbox، ابزار MCP مبتنی بر OAuth را فراخوانی می‌کند، مشخص کنید کدام هویت‌ها به نقش **Foundry User** نیاز دارند و چرا.
4. **جای‌گذاری محافظ.** تفاوت فیلتر محتوای سطح مدل و یک
   محافظ toolbox را شرح دهید و یک سناریو ارائه کنید که در آن مشخصاً به محافظ toolbox نیاز دارید.

---

## مرتبط: مهارت‌ها

یک toolbox، **ابزارها** (چیزهایی که عامل می‌تواند فراخوانی کند)را به اشتراک می‌گذارد. یک **مهارت،** دستورالعمل‌ها **را به اشتراک می‌گذارد** (— بسته‌ای نسخه‌بندی‌شده از دانش تخصصی که عامل از آن پیروی می‌کند.). [درس ۱۴](../lesson-14-memory-and-skills/README.md) (پیش‌نمایش) این دو را با هم مقایسه می‌کند و نحوه ایجاد و نسخه‌بندی یک مهارت را نشان می‌دهد.

---

## منابع

- [ایجاد، آزمایش و استقرار toolbox در Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [فهرست ابزارها — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — ارائه‌دهنده Microsoft Foundry (ابزارها)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [نمای کلی محافظ‌ها](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [شروع کار با Foundry در VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [پروتکل زمینه مدل](https://modelcontextprotocol.io/)
- [نمای کلی Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [عامل‌های prompt در Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استفاده از Microsoft Copilot harness با عامل‌های prompt (پیش‌نمایش)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [معرفی Microsoft Copilot harness و تاب‌آوری عامل‌های میزبانی‌شده](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [عامل‌های مبتنی بر Microsoft Copilot harness در Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقایسه عامل‌های اعلانی و موتور سفارشی برای Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [یکپارچه‌سازی Microsoft Agent Framework با Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**قبلی:** [درس ۵ — عامل‌های میزبانی‌شده در محیط تولید](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **بعدی:** [درس ۷ — چندعاملی و A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->