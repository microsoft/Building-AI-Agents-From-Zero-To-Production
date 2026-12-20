# درس ۱۴: حافظهٔ بلندمدت و مهارت‌های قابل‌بازت استفاده برای عامل‌های Foundry (پیش‌نمایش)

> **وضعیت: پیش‌نمایش. در ۱۰ دسامبر ۲۰۲۶ بررسی شد.** مخازن حافظه، ابزار جست‌وجوی حافظه، مهارت‌های Foundry
> و بستر Microsoft Copilot همگی قابلیت‌های پیش‌نمایش هستند. نام‌ها، محدودیت‌ها و مناطق ممکن است
> تغییر کنند. ببینید [شرایط استفادهٔ تکمیلی برای پیش‌نمایش‌های Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## آنچه یاد خواهید گرفت

- چگونه یک **مخزن حافظه** اطلاعاتی را دربارهٔ کاربر در گفتگوهای مختلف نگه می‌دارد و چه تفاوتی با ذخیره‌سازی
  گفتگو در [درس ۵](../lesson-5-hosted-agents-production/README.md).
- چگونه حافظه را برای هر کاربر محدود کنید، آن را با ابزار جست‌وجوی حافظه به یک عامل وصل کنید و حافظه‌های
  کاربر را حذف کنید.
- چگونه یک **مهارت** (بستهٔ `SKILL.md` نسخه‌دار)ایجاد کنید، نسخهٔ ۲ را منتشر کنید و یک
  نسخهٔ ثابت‌شده را به عامل وصل کنید.
- تفاوت مهارت‌ها با ابزارها و سرورهای MCP که در [درس ۶](../lesson-6-toolbox/README.md).

## پیش‌نیازها

| نیازمندی | جزئیات |
|------|--------|
| پروژهٔ Foundry | پروژهٔ Microsoft Foundry در منطقه‌ای که از حافظه پشتیبانی می‌کند (و بستر Copilot برای مرحلهٔ اتصال مهارت). صفحات Learn را در [منابع](#sources). |
| نقش | Foundry User در پروژه |
| مدل گفتگو | یک `gpt-5.1` استقرار (`FOUNDRY_MODEL`) |
| مدل تعبیه‌سازی | استقرار تعبیه‌سازی در همان پروژه (`MEMORY_EMBEDDING_MODEL`). نمونهٔ Learn از `text-embedding-3-small`استفاده می‌کند. پیش از انتخاب، برنامهٔ بازنشستگی مدل را بررسی کنید. |
| ابزارها | Python 3.12 یا بالاتر، ورود به Azure CLI (`az login`), `azd` 1.40.2 یا بالاتر با افزونهٔ `azure.ai.skills` 1.0.1 |
| بسته‌ها | `pip install -r requirements.txt` (استفاده می‌کند `azure-ai-projects` 2.11.0) |
| هزینه | هزینهٔ استقرار تعبیه‌سازی، فراخوانی‌های مدل و استخراج حافظه محاسبه می‌شود. ظرفیت را کم نگه دارید و در پایان منابع را پاک‌سازی کنید. |

## ۱. مفاهیم

### حافظه در برابر سابقهٔ گفتگو

| | ذخیره‌سازی گفتگو (درس ۵) | مخزن حافظه (این درس، پیش‌نمایش) | سابقه‌ای که خودتان ذخیره می‌کنید |
|---|---|---|---|
| شامل | همهٔ نوبت‌های یک گفتگو | واقعیت‌های خلاصه‌شده دربارهٔ کاربر، خلاصه‌ها و دستورالعمل‌های آموخته‌شده | هر چیزی که طراحی کنید |
| مدت نگهداری | یک گفتگو | در گفتگوهای مختلف، با کلید `scope` | تا زمان حذف شما |
| استخراج | هیچ‌کدام (بازپخش) | به‌صورت خودکار با مدل گفتگو انجام می‌شود و سپس برای جست‌وجو تعبیه‌سازی می‌شود | شما می‌نویسید |
| نیازمند | شناسهٔ گفتگو | مدل گفتگو، مدل تعبیه‌سازی و محدوده‌ای برای هر کاربر | پایگاه داده و کد بازیابی |
| حذف | حذف گفتگو | `delete_scope` برای یک کاربر، یا حذف مخزن | کد شما |

از حافظه برای حقایقی استفاده کنید که عامل *آموخته است* دربارهٔ یک فرد. برای دانش گزینش‌شده از
شرکت از Foundry IQ یا AI Search استفاده کنید و برای اسناد خود کاربر از جست‌وجوی فایل بهره ببرید.

### مهارت‌ها در برابر ابزارها و MCP

| | ابزار یا سرور MCP ([درس ۶](../lesson-6-toolbox/README.md)) | مهارت (این درس، پیش‌نمایش) |
|---|---|---|
| چیست | نقطهٔ پایانی قابل‌فراخوانی که کاری *انجام* می‌دهد | پوشه‌ای حاوی یک `SKILL.md` که به مدل می‌گوید *چگونه* کاری را انجام دهد |
| نسخه‌بندی | نسخه‌های جعبه‌ابزار | نسخه‌های تغییرناپذیر مهارت به‌همراه یک پیش‌فرض قابل‌تغییر |
| کد اجرا می‌کند | بله، روی سرور | نه، دستورالعمل است (به‌علاوهٔ فایل‌های مرجع اختیاری) |

یک مهارت را می‌توان روی عاملِ مبتنی بر اعلان که از بستر Microsoft Copilot استفاده می‌کند، ثابت کرد (پیش‌نمایش)، وصل کرد به
جعبه‌ابزار یا در پروژهٔ عامل دانلود کرد.

## ۲. حافظه

### ایجاد استقرار تعبیه‌سازی

مخزن حافظه به یک استقرار تعبیه‌سازی نیاز دارد. یکی را در حساب Foundry خود ایجاد کنید؛ (استقرارها در
حساب قرار دارند، نه اشتراک). ظرفیت ۱ برای این درس کافی است. اگر `Standard` ارائه نمی‌شود
در منطقهٔ شما، از `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### تنظیم محیط

کپی کنید `.env.example`، مقادیرش را وارد کنید و آن را صادر کنید. نمونه برای یک نشست:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### مخزن و عامل را ایجاد کنید، سپس نمایشی را اجرا کنید

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` مخزن حافظه را ایجاد می‌کند (`MemoryStoreDefaultDefinition` با مدل‌های گفتگو و تعبیه‌سازی شما،
نمایهٔ کاربر و خلاصهٔ گفتگو فعال‌شده) و یک عامل اعلانی با `MemorySearchPreviewTool`. محدودهٔ ابزار
است `{{$userId}}`؛ مقداری که Foundry از `x-memory-user-id` سربرگی که در هر فراخوانی می‌فرستید، پر می‌کند.

`demo` سه گفتگو اجرا می‌کند:

1. آلیس می‌گوید گیاه‌خوار است، قهوهٔ رُست تیره دوست دارد و با Python کار می‌کند.
2. اسکریپت یک بار **منتظر می‌ماند** (به‌طور پیش‌فرض ۷۰ ثانیه) زیرا استخراج ناهمگام است و با
   `update_delay`.
3. گفتگوی کاملاً جدیدی برای آلیس می‌پرسد چه چیزی سفارش دهد. عامل واقعیت‌های او را به یاد می‌آورد.
4. گفتگوی جدیدی برای باب همان سؤال را می‌پرسد. عامل چیزی دربارهٔ او نمی‌داند.

خروجی مشاهده‌شده (خلاصه‌شده):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### بررسی و حذف حافظه‌های یک کاربر

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

این پنج مورد شامل واقعیت‌های نمایه، خلاصهٔ گفتگو و دو مورد *رویه‌ای* بودند (آموخته‌شده
دستورالعمل). حافظهٔ رویه‌ای به‌طور پیش‌فرض فعال است؛ پس انتظار داشته باشید مواردی فراتر از واقعیت‌هایی که وارد کرده‌اید وجود داشته باشد.

### حریم خصوصی و ایمنی

- مخازن حافظه داده‌های شخصی را نگه می‌دارند. به کاربران بگویید چه چیزهایی ذخیره می‌شود و راهی برای حذف آن در اختیارشان بگذارید
  (`delete_scope` برای هر کاربر؛ حذف مخزن برگشت‌ناپذیر است).
- از `user_profile_details` برای حذف داده‌های حساس استفاده کنید و `default_ttl_seconds` (هنگام ایجاد تنظیمش کنید)
  تا انقضای خودکار فعال شود.
- حافظه ممکن است با تزریق اعلان مسموم شود. از Content Safety استفاده کنید و آزمون‌های خصمانه انجام دهید.
- محدودیت‌ها: ۱۰۰ محدوده در هر مخزن و ۱۰٬۰۰۰ حافظه در هر محدوده. در شبکهٔ مجازی پشتیبانی نمی‌شود.

## ۳. مهارت‌ها

دو نسخهٔ مهارت در این پوشه عبارت‌اند از `skills/dev-onboarding/v1` و `v2`. نسخهٔ ۲ یک مرحلهٔ
آموزش امنیتی اجباری اضافه می‌کند. هر پوشه یک فایل `SKILL.md` با `name` و `description` و
فرادادهٔ آغازین (دارد؛ هر دو بدون نقل‌قول باشند؛ نام از حروف کوچک، رقم و خط تیره تشکیل شود و حداکثر ۶۴ نویسه باشد).

### با azd

گروه فرمان به شکل `azd ai skill` (مفرد)است. فرادادهٔ آغازین `name` باید با نام مهارت برابر باشد؛
بنابراین از یک کپی از پوشه استفاده کنید که `name` آن با مهارتی که ایجاد می‌کنید مطابقت داشته باشد.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` هرگز نسخهٔ موجود را تغییر نمی‌دهد؛ نسخهٔ بعدی را ایجاد می‌کند. `--set-default-version` پیش‌فرض را
برای بازگشت تغییر می‌دهد.

### با SDK

`manage_skill.py` استفاده می‌کند `project.beta.skills`. پوشه را فشرده می‌کند (به‌طوری‌که `SKILL.md` در ریشهٔ بایگانی قرار بگیرد
،)نام را بررسی و آن را بارگذاری می‌کند.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

بارگذاری یک نسخه، آن را به پیش‌فرض نیز تبدیل می‌کند؛ بنابراین برای بازگشت اجرا کنید `default` .

### به عامل وصل کنید و سؤال بپرسید

اتصال نیازمند منطقه و پروژه‌ای است که از بستر Microsoft Copilot پشتیبانی کنند (پیش‌نمایش). یک
نسخه را ثابت کنید تا با تغییر پیش‌فرض، عامل جابه‌جا نشود:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

پاسخ از چک‌لیست مهارت پیروی کرد و مرحلهٔ امنیتی نسخهٔ ۲ را هم شامل می‌شد. عامل‌های بستر
فقط از طریق نقطهٔ پایانی عاملِ خودشان قابل‌دسترسی هستند و در هر فراخوانی به یک گفتگو نیاز دارند؛ کاری که
`ask` انجام می‌دهد.

## ۴. پاک‌سازی

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

عامل مهارت را با API عامل‌ها حذف کنید (`force`)، سپس استقرار تعبیه‌سازی را حذف کنید:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## عیب‌یابی

| نشانه | راه‌حل |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | استفاده کنید `--sku-name GlobalStandard`. |
| جلسهٔ دوم آلیس چیزی را به یاد نمی‌آورد | استخراج ناهمگام است. بیشتر از `MEMORY_UPDATE_DELAY`صبر کنید یا مقدار `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` با خطای احراز هویت شکست می‌خورد | azd ورود جداگانهٔ خودش را دارد: اجرا کنید `azd auth login`. اسکریپت SDK از `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | استفاده کنید `get_openai_client(agent_name=...)` به‌عنوان `manage_skill.py ask` استفاده می‌کند. |
| `conversation parameter is required` | ابتدا یک گفتگو ایجاد کنید و شناسهٔ آن را ارسال کنید. |
| بارگذاری مهارت رد شد | بدون نقل‌قول `name` و `description`، نام برابر با نام مهارت و حداکثر ۵۱۲ فایل باشد. |

## موارد اعتبارسنجی‌شده

**زنده (۱۰ دسامبر ۲۰۲۶، پروژهٔ موقت، North Central US):** ایجاد استقرار تعبیه‌سازی،
مخزن حافظه و عامل؛ یادآوری بین گفتگوها برای یک کاربر و جداسازی برای کاربری دیگر؛
`search_memories`, `delete_scope`، حذف مخزن و عامل؛ ایجاد مهارت با SDK، نسخهٔ دوم، فهرست‌کردن
نسخه‌ها، تغییر پیش‌فرض، اتصال به عامل بستر Copilot، یک `ask`و حذف؛ حذف استقرار تعبیه‌سازی
.

**به‌صورت زنده تأیید نشده:** فرمان‌های `azd ai skill` دستورها (احراز هویت azd در محیط آزمون ناموفق بود
، بنابراین فقط به‌صورت آفلاین و با راهنمای CLI بررسی شده‌اند), `azd ai skill download`، و
اتصال مهارت به جعبه‌ابزار.

**آفلاین:** `tests/test_memory_and_skills.py` فرادادهٔ آغازین مهارت و نسخه‌ها، فرمان‌های README
و دستیارهای نمونه را بدون شبکه بررسی می‌کند.

## منابع

- [حافظه در Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [ایجاد و استفاده از حافظه](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [مهارت‌ها](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [استفاده از ابزارها و مهارت‌ها با بستر Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [برنامهٔ بازنشستگی مدل](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [قالب Agent Skills](https://agentskills.io)

## گام‌های بعدی

به [درس ۵](../lesson-5-hosted-agents-production/README.md) برای ذخیره‌سازی گفتگو برگردید، یا
به [درس ۶](../lesson-6-toolbox/README.md) برای مدیریت ابزارها و اتصال مهارت‌ها به جعبه‌ابزار بروید.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->