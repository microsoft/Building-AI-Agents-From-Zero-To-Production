# درس ۱۴: حافظهٔ بلندمدت و مهارت‌های قابل‌بازیابی برای عامل‌های Foundry (پیش‌نمایش)

> **وضعیت: پیش‌نمایش. آخرین بررسی Learn در ۱۰ دسامبر ۲۰۲۶.** مخازن حافظه، ابزار جست‌وجوی حافظه، مهارت‌های Foundry
> و چارچوب Microsoft Copilot همگی از قابلیت‌های پیش‌نمایش هستند. نام‌ها، محدودیت‌ها و مناطق ممکن است
> تغییر کنند. به [شرایط استفادهٔ تکمیلی برای پیش‌نمایش‌های Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## آنچه خواهید آموخت

- چگونه یک **مخزن حافظه** اطلاعات مربوط به یک کاربر را در گفتگوهای مختلف نگه می‌دارد و چه تفاوتی با ذخیره‌سازی
  گفتگو در [درس ۵](../lesson-5-hosted-agents-production/README.md).
- چگونه حافظه را برای هر کاربر محدود کنیم، آن را با ابزار جست‌وجوی حافظه به یک عامل وصل کنیم و
  حافظه‌های کاربر را حذف کنیم.
- چگونه یک **مهارت** (یک بستهٔ نسخه‌بندی‌شده `SKILL.md` بسته)ایجاد کنیم، نسخهٔ ۲ را منتشر کنیم و یک
  نسخهٔ ثابت را به عامل متصل کنیم.
- تفاوت مهارت‌ها با ابزارها و سرورهای MCP که در [درس ۶](../lesson-6-toolbox/README.md).

## پیش‌نیازها

| نیازمندی | جزئیات |
|------|--------|
| پروژهٔ Foundry | پروژهٔ Microsoft Foundry در منطقه‌ای که از حافظه پشتیبانی می‌کند (و چارچوب Copilot برای مرحلهٔ اتصال مهارت). صفحه‌های Learn را در [منابع](#sources). |
| نقش | Foundry User در پروژه |
| مدل گفتگو | یک `gpt-5.1` استقرار (`FOUNDRY_MODEL`) |
| مدل تعبیه‌سازی | یک استقرار تعبیه‌سازی در همان پروژه (`MEMORY_EMBEDDING_MODEL`). نمونهٔ Learn از `text-embedding-3-small`استفاده می‌کند. پیش از انتخاب، برنامهٔ بازنشستگی مدل را بررسی کنید. |
| ابزارها | Python 3.12 یا بالاتر، ورود به سیستم Azure CLI (`az login`), `azd` نسخهٔ 1.40.2 یا بالاتر با افزونهٔ `azure.ai.skills` 1.0.1 |
| بسته‌ها | `pip install -r requirements.txt` (استفاده می‌کند `azure-ai-projects` 2.11.0) |
| هزینه | هزینهٔ استقرار تعبیه‌سازی، فراخوانی‌های مدل و استخراج حافظه محاسبه می‌شود. ظرفیت را پایین نگه دارید و در پایان پاک‌سازی کنید. |

## ۱. مفاهیم

### حافظه در برابر سابقهٔ گفتگو

| | ذخیره‌سازی گفتگو (درس ۵) | مخزن حافظه (این درس، پیش‌نمایش) | سابقه‌ای که خودتان ذخیره می‌کنید |
|---|---|---|---|
| نگه می‌دارد | هر نوبت از یک گفتگو | واقعیت‌های استخراج‌شده دربارهٔ کاربر، خلاصه‌ها و دستورالعمل‌های آموخته‌شده | هر چیزی که طراحی کنید |
| طول عمر | یک گفتگو | در گفتگوهای مختلف، با کلید `scope` | تا زمانی که حذفش کنید |
| استخراج | هیچ‌کدام (بازپخش) | به‌صورت خودکار توسط یک مدل گفتگو انجام می‌شود و سپس برای جست‌وجو تعبیه‌سازی می‌شود | شما می‌نویسید |
| نیازمند | شناسهٔ گفتگو | مدل گفتگو، مدل تعبیه‌سازی و دامنه‌ای برای هر کاربر | پایگاه داده و کد بازیابی |
| حذف | گفتگو را حذف کنید | `delete_scope` برای یک کاربر یا مخزن را حذف کنید | کد شما |

از حافظه برای اطلاعاتی استفاده کنید که عامل *آموخته* دربارهٔ یک شخص است. برای دانش گزینش‌شده از
شرکت از Foundry IQ یا AI Search و برای اسناد خود کاربر از جست‌وجوی فایل استفاده کنید.

### مهارت‌ها در برابر ابزارها و MCP

| | ابزار یا سرور MCP ([درس ۶](../lesson-6-toolbox/README.md)) | مهارت (این درس، پیش‌نمایش) |
|---|---|---|
| چیست | یک نقطهٔ پایانی قابل‌فراخوانی که *انجام می‌دهد* کاری را | پوشه‌ای دارای یک `SKILL.md` که به مدل می‌گوید *چگونه* کاری را انجام دهد |
| نسخه‌بندی | نسخه‌های جعبه‌ابزار | نسخه‌های تغییرناپذیر مهارت به‌همراه یک پیش‌فرض قابل‌تغییر |
| کد اجرا می‌کند | بله، روی سرور | نه، دستورالعمل است (به‌علاوهٔ فایل‌های مرجع اختیاری) |

یک مهارت را می‌توان روی یک عامل prompt که از چارچوب Microsoft Copilot استفاده می‌کند ثابت کرد (پیش‌نمایش)، به
یک جعبه‌ابزار متصل کرد یا در پروژهٔ عامل بارگیری کرد.

## ۲. حافظه

### ایجاد استقرار تعبیه‌سازی

یک مخزن حافظه به استقرار تعبیه‌سازی نیاز دارد. در حساب Foundry خود یکی ایجاد کنید؛ (استقرارها در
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

کپی کنید `.env.example`، مقداردهی‌اش کنید و آن را صادر کنید. نمونه برای یک نشست:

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

### ایجاد مخزن و عامل، سپس اجرای نمونه

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` مخزن حافظه را ایجاد می‌کند (`MemoryStoreDefaultDefinition` با مدل‌های گفتگو و تعبیه‌سازی شما،
نمایهٔ کاربر و خلاصهٔ گفتگو فعال‌شده) و یک عامل prompt با `MemorySearchPreviewTool`. دامنهٔ ابزار
عبارت است از `{{$userId}}`، که Foundry آن را از `x-memory-user-id` سرآیندی که در هر فراخوانی می‌فرستید پر می‌کند.

`demo` سه گفتگو را اجرا می‌کند:

1. آلیس می‌گوید گیاه‌خوار است، قهوهٔ رُست تیره دوست دارد و با Python کار می‌کند.
2. اسکریپت منتظر می‌ماند **یک‌بار** (پیش‌فرض ۷۰ ثانیه) زیرا استخراج ناهمگام است و توسط
   `update_delay`.
3. یک گفتگوی کاملاً جدید برای آلیس می‌پرسد چه چیزی سفارش دهد. عامل اطلاعات او را به یاد می‌آورد.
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

پنج مورد شامل اطلاعات نمایه، خلاصهٔ گفتگو و دو مورد *رویه‌ای* بودند (دستورالعمل‌های
آموخته‌شده). حافظهٔ رویه‌ای به‌طور پیش‌فرض فعال است؛ بنابراین انتظار داشته باشید مواردی بیش از اطلاعاتی که وارد کردید وجود داشته باشد.

### حریم خصوصی و ایمنی

- مخازن حافظه داده‌های شخصی را نگه می‌دارند. به کاربران بگویید چه چیزی ذخیره می‌شود و راهی برای حذف آن در اختیارشان بگذارید
  (`delete_scope` برای هر کاربر؛ حذف مخزن برگشت‌ناپذیر است).
- از `user_profile_details` برای کنار گذاشتن داده‌های حساس استفاده کنید و `default_ttl_seconds` (هنگام ایجاد تنظیم کنید)
  تا انقضای خودکار فعال شود.
- حافظه ممکن است با تزریق prompt مسموم شود. از Content Safety استفاده کنید و به‌صورت خصمانه آزمایش کنید.
- محدودیت‌ها: ۱۰۰ دامنه در هر مخزن و ۱۰٬۰۰۰ حافظه در هر دامنه. با VNet پشتیبانی نمی‌شود.

## ۳. مهارت‌ها

دو نسخهٔ مهارت در این پوشه عبارت‌اند از `skills/dev-onboarding/v1` و `v2`. نسخهٔ ۲ یک مرحلهٔ
آموزش امنیتی اجباری اضافه می‌کند. هر پوشه یک فایل `SKILL.md` دارد که شامل `name` و `description` front
matter (هر دو بدون نقل‌قول هستند؛ نام باید از حروف کوچک، رقم و خط تیره تشکیل شده و حداکثر ۶۴ نویسه باشد).

### با azd

گروه فرمان `azd ai skill` (مفرد است). front matter `name` باید با نام مهارت برابر باشد؛
پس از یک کپی از پوشه استفاده کنید که `name` آن با مهارتی که ایجاد می‌کنید مطابقت دارد.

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
برای بازگردانی تغییر می‌دهد.

### با SDK

`manage_skill.py` استفاده می‌کند `project.beta.skills`. پوشه را فشرده می‌کند (به‌طوری که `SKILL.md` در
ریشهٔ بایگانی باشد)، نام را بررسی می‌کند و آن را بارگذاری می‌کند.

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

بارگذاری یک نسخه آن را به پیش‌فرض هم تبدیل می‌کند؛ بنابراین اجرا کنید `default` هرگاه بخواهید به نسخهٔ قبلی برگردید.

### به یک عامل وصل کنید و سؤال بپرسید

اتصال به منطقه و پروژه‌ای نیاز دارد که از چارچوب Microsoft Copilot پشتیبانی کنند (پیش‌نمایش). یک
نسخه را ثابت کنید تا با تغییر پیش‌فرض، عامل جابه‌جا نشود:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

پاسخ از چک‌لیست مهارت پیروی کرد، از جمله مرحلهٔ امنیتی نسخهٔ ۲. عامل‌های Harness
فقط از طریق نقطهٔ پایانی عامل خودشان قابل‌دسترسی هستند و در هر فراخوانی به یک گفتگو نیاز دارند؛ کاری که
`ask` مدیریت می‌کند.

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

| نشانه | راهکار |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | استفاده کنید `--sku-name GlobalStandard`. |
| نشست دوم آلیس چیزی را به یاد نمی‌آورد | استخراج ناهمگام است. بیش از `MEMORY_UPDATE_DELAY`صبر کنید یا مقدار `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` با خطای احراز هویت ناموفق می‌شود | azd ورود به سیستم جداگانهٔ خود را نگه می‌دارد: اجرا کنید `azd auth login`. اسکریپت SDK از `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | استفاده می‌کند `get_openai_client(agent_name=...)` به‌عنوان `manage_skill.py ask` هم استفاده می‌کند. |
| `conversation parameter is required` | ابتدا یک گفتگو ایجاد کنید و شناسهٔ آن را ارسال کنید. |
| بارگذاری مهارت رد شد | بدون نقل‌قول `name` و `description`، نام برابر نام مهارت است و حداکثر ۵۱۲ فایل مجاز است. |

## موارد اعتبارسنجی‌شده

**برخط (۱۰ دسامبر ۲۰۲۶، پروژهٔ موقت، مرکز شمالی ایالات متحده):** ایجاد استقرار تعبیه‌سازی،
مخزن حافظه و عامل؛ یادآوری در گفتگوهای مختلف برای یک کاربر و جداسازی برای کاربر دیگر؛
`search_memories`, `delete_scope`، حذف مخزن و عامل؛ ایجاد مهارت با SDK، نسخهٔ دوم، فهرست‌کردن
نسخه‌ها، تغییر پیش‌فرض، اتصال به عامل Copilot harness، یک `ask`، و حذف استقرار
تعبیه‌سازی.

**به‌صورت زنده تأیید نشده:** دستورهای `azd ai skill` را (احراز هویت azd در محیط آزمون ناموفق بود
، بنابراین فقط به‌صورت آفلاین و با راهنمای CLI بررسی شده‌اند), `azd ai skill download`، و
اتصال مهارت به جعبه‌ابزار.

**آفلاین:** `tests/test_memory_and_skills.py` front matter و نسخه‌های مهارت، دستورهای README
و توابع کمکی نمونه را بدون شبکه بررسی می‌کند.

## منابع

- [حافظه در Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [ایجاد و استفاده از حافظه](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [مهارت‌ها](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [استفاده از ابزارها و مهارت‌ها با Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [برنامهٔ بازنشستگی مدل](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [قالب Agent Skills](https://agentskills.io)

## مراحل بعدی

به [درس ۵](../lesson-5-hosted-agents-production/README.md) برای ذخیره‌سازی گفتگو برگردید، یا
به [درس ۶](../lesson-6-toolbox/README.md) برای مدیریت ابزارها و اتصال مهارت‌ها به جعبه‌ابزار بروید.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->