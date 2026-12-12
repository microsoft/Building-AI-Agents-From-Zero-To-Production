# درس ۸: عامل‌های میزبانی‌شده روی خوشه AKS خودتان (پیش‌نمایش)

در [درس ۴](../lesson-4-agentdeployment/README.md) یک عامل میزبانی‌شده مستقر کردید و Microsoft
Foundry آن را برای شما اجرا کرد. در [درس ۵](../lesson-5-hosted-agents-production/README.md) شما
یاد گرفتید چگونه بر آن نظارت کنید. برای بسیاری از تیم‌ها، همین‌جا نقطهٔ توقف مناسبی است.

برخی سازمان‌ها یک الزام دیگر هم دارند: **بارهای کاری عامل باید درون مرز
Kubernetesای اجرا شوند که از قبل اداره می‌کنند**, با شبکه، سیاست‌ها، نظارت و
برنامه‌ریزی ظرفیت خودشان. قابلیت **عامل میزبانی‌شدهٔ Foundry روی خوشه AKS خودتان** که با نام
**AKS خودتان را بیاورید (BYO AKS)**, هم شناخته می‌شود، برای همین شرایط ساخته شده است. عامل شما روی یک خوشه
Azure Kubernetes Service (AKS) اجرا می‌شود که مالک آن هستید و **Foundry Agent Service همچنان جایی است که در آن
عامل را مستقر، نسخه‌بندی و فراخوانی می‌کنید**.

> **پیش‌نمایش.** عامل میزبانی‌شده روی خوشه AKS خودتان در **پیش‌نمایش عمومی**. است. شرایط
> [تکمیلی استفاده از پیش‌نمایش‌های Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> اعمال می‌شود، مجموعهٔ قابلیت‌ها ممکن است تغییر کند و نمونهٔ خود Microsoft نیز به‌عنوان *غیر* یک الگوی
> آمادهٔ تولید توصیف شده است. همچنین به اشتراک و منطقه‌ای نیاز دارد که برای این
> پیش‌نمایش فعال شده باشند. گره‌های AKS، استقرار مدل، رجیستری کانتینر، فضای ذخیره‌سازی و تله‌متری همگی
> **هزینه‌های Azure دارند**.

> **آنچه در این مخزن اعتبارسنجی شده است.** ابزار preflight، عامل نمونه،
> مانیفست و آزمون‌های این درس با بررسی‌های CI آفلاین و بدون حساب Azure پوشش داده شده‌اند.
> ایمیج کانتینر به‌صورت محلی ساخته شد: `/readiness` پاسخ HTTP 200 برگرداند و بررسی سلامت Docker
> موفق بود. گردش‌کار میزبانی‌شده در GitHub هنوز اجرا نشده است. مراحل
> تأمین منابع، استقرار و تأیید خوشه از Microsoft Learn و
> نمونهٔ رسمی پیروی می‌کنند، اما این دوره آن‌ها را **از ابتدا تا انتها اجرا نکرده است**: این مراحل به یک اشتراک فعال‌شده برای پیش‌نمایش
> و گره‌های AKS مشمول هزینه نیاز دارند. به‌طور خاص، `gpt-5.1` استقرار با
> `FoundryChatClient` انتخاب این دوره است؛ نمونهٔ رسمی از `gpt-oss-120b`استفاده می‌کند. پیش از برنامه‌ریزی بر مبنای این قابلیت،
> [مقالهٔ در دسترس بودن قابلیت](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> را برای وضعیت فعلی بررسی کنید.

## اهداف یادگیری

در پایان این درس می‌توانید:

- تصمیم بگیرید چه زمانی یک عامل را روی **خوشه AKS خودتان** به‌جای میزبانی مدیریت‌شده توسط Foundry میزبانی کنید.
- توضیح دهید **چه کسی مسئول ادارهٔ چه چیزی است** (Foundry، شما و Azure) و چه **هویت‌هایی** درگیر هستند.
- محدودیت‌های **پیش‌نمایش** را که پیش از ساخت بر طراحی شما اثر می‌گذارند، فهرست کنید.
- **یک خوشهٔ AKS را** با استفاده از ابزار preflight قابل اجرا، با الزامات مستندشده تطبیق دهید.
- یک `azure.yaml` را که پروژهٔ Foundry را به خوشه متصل و یک **کانتینر**
  عامل میزبانی‌شده را مستقر می‌کند، بخوانید.
- عامل را مستقر، فراخوانی و پایش کنید و بدانید کدام بخش‌ها را باید خودتان پایش کنید.

---

## پیش‌نیازها

1. درس [درس ۴](../lesson-4-agentdeployment/README.md) (را گذرانده باشید و بدانید عامل میزبانی‌شده چیست)
   و [درس ۵](../lesson-5-hosted-agents-production/README.md).
2. یک اشتراک و منطقهٔ Azure **که برای پیش‌نمایش BYO AKS فعال شده باشد**. برای اینکه Foundry بتواند
   هویت‌های پشتیبان و انتساب نقش‌های خود را ایجاد کند، حساب شما به **Owner**, یا
   **Contributor** به‌علاوهٔ **Role Based Access Control Administrator**, در سطح اشتراک نیاز دارد.
   مدیر می‌تواند این موارد را از پیش تأمین کند؛ بخش
   [آماده‌سازی دستی منابع](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. سهمیه برای استقرار `gpt-5.1` Global Standard و مخزن گره‌های عامل AKS.
4. ابزارهای محلی: Azure CLI، **Azure Developer CLI (`azd`) نسخهٔ 1.27.1 یا جدیدتر**, Python 3.13،
   `kubectl` و Azure `kubelogin`.
5. افزونه‌هایی که این پیش‌نمایش استفاده می‌کند:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

برای بخش‌های آفلاین این درس (ابزار preflight و آزمون‌ها) فقط به
وابستگی‌های دوره از ریشهٔ مخزن (`python -m pip install -r requirements.txt`).

---

## ۱. چرا عامل‌ها را روی خوشه AKS خودتان میزبانی کنید؟

این موضوع را به‌صورت انتخاب **محل اجرای محاسبات**. در نظر بگیرید. کد عامل، پروتکل Responses و
شیوهٔ فراخوانی عامل ثابت می‌مانند. فقط مالکیت ماشین‌های زیربنایی تغییر می‌کند.

| انتخاب کنید... | زمانی که |
|---|---|
| **میزبانی مدیریت‌شدهٔ Foundry** (درس‌های ۴ و ۵) | کمترین کار عملیاتی را می‌خواهید. Microsoft زیرساخت میزبانی را اداره می‌کند. این گزینه پیش‌فرض است و بیشترین قابلیت‌ها را دارد. |
| **خوشه AKS خودتان** (این درس) | سیاست سازمان الزام می‌کند بارهای کاری در مرز Kubernetes شما اجرا شوند؛ شما از قبل رویه‌های حاکمیتی AKS، شبکه، نظارت و ظرفیت دارید؛ یا برای محاسبات عامل به شبکه، هویت‌ها، فضای ذخیره‌سازی و رجیستری تحت مدیریت مشتری نیاز دارید. |

مسئولیت‌ها **مشترک هستند**:

| Microsoft مدیریت می‌کند | شما مدیریت می‌کنید |
|---|---|
| Foundry Agent Service و APIهای آن | خوشهٔ AKS، مخازن گره، نسخه‌های Kubernetes و ایمیج‌های گره |
| استقرار و به‌روزرسانی مؤلفه‌های Foundry نصب‌شده در خوشهٔ شما | شبکه‌های مجازی، DNS، مسیرها، فایروال‌ها و نقاط پایانی خصوصی |
| هماهنگ‌سازی عامل و مسیریابی فراخوانی احرازشده | هویت‌های مدیریت‌شده، انتساب نقش‌ها، فضای ذخیره‌سازی و Azure Container Registry |
| سلامت سرویس Foundry | کد عامل، ایمیج‌های کانتینر، ظرفیت خوشه و نظارت خودتان |

> **نکتهٔ کلیدی:** BYO AKS مسئولیت **عملیات** را به شما منتقل می‌کند. اگر کسی در تیم شما نمی‌خواهد ایمیج‌های گره را
> وصله‌گذاری کند و اندازهٔ مخازن گره را تنظیم کند، از میزبانی مدیریت‌شدهٔ Foundry استفاده کنید.

---

## ۲. نحوهٔ کار

Foundry همچنان **نقطهٔ ورود به سرویس**. است. عامل به‌صورت یک بار کاری Kubernetes درون
مخزن گرهٔ اختصاصی و ایزوله‌شده‌ای در خوشهٔ شما اجرا می‌شود. مؤلفه‌های نصب‌شدهٔ Foundry (یک افزونهٔ AKS)
استقرارهای عامل را به منابع Kubernetes تبدیل می‌کنند و درخواست‌ها را به آن‌ها مسیریابی می‌کنند.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

پنج هویت مسئولیت‌ها را از هم جدا می‌کنند. دانستن تفاوت آن‌ها ساعت‌ها
اشکال‌زدایی را کم می‌کند:

| هویت | کاربرد |
|---|---|
| **شما (اپراتور)** | پیکربندی میزبانی را ایجاد می‌کند و عامل‌ها را مستقر می‌سازد. عاملِ در حال اجرا از آن استفاده نمی‌کند. |
| **هویت مدیریت‌شدهٔ میزبانی** | Foundry از آن برای نصب و مدیریت مؤلفه‌های Foundry در خوشهٔ شما استفاده می‌کند. |
| **هویت مدیریت‌شدهٔ بار کاری** | بارهای کاری عامل برای دسترسی به فضای ذخیره‌سازی عکس فوری نشست از آن استفاده می‌کنند. |
| **هویت kubelet در AKS** | هنگام دریافت ایمیج عامل از Azure Container Registry، گره را احراز هویت می‌کند. کانتینر عامل ایمیج خودش را دریافت نمی‌کند. |
| **هویت نمونهٔ عامل** | هویت خود عامل مستقرشده است. این هویت به **مدل**. |

نشست‌های عامل با بایگانی کردن پوشهٔ خانهٔ هر نشست در یک حساب
فضای ذخیره‌سازی **که مالک آن هستید**. معلق و از سر گرفته می‌شوند. Microsoft محتوای آن را مدیریت می‌کند و ممکن است این محتوا تغییر کند یا حذف شود
بدون اطلاع قبلی. با آن مانند وضعیت پلتفرم رفتار کنید، نه مکانی برای داده‌های خودتان.

متن کامل [مقالهٔ معماری](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
را برای جریان‌های شبکه، TLS داخلی و مدیریت گواهی‌ها بخوانید.

---

## ۳. پیش از ساخت، محدودیت‌ها را بررسی کنید

بسیاری از قابلیت‌های عامل میزبانی‌شده در هر دو گزینهٔ میزبانی یکسان عمل می‌کنند، اما نه همهٔ آن‌ها. برنامه‌ریزی کنید
با توجه به این تفاوت‌ها (وضعیت تا پیش‌نمایش دسامبر ۲۰۲۶ است؛ همیشه
[مقالهٔ در دسترس بودن قابلیت](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**را دوباره بررسی کنید.:**

- **در پیش‌نمایش پشتیبانی نمی‌شود.** در درس ۴، `azure.yaml` از `codeConfiguration`استفاده می‌کند. در AKS شما
  باید یک **ایمیج کانتینر** ارائه کنید؛ به همین دلیل این درس نمونهٔ مخصوص خودش را دارد.
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- انتشار مستقیم در Microsoft 365 Copilot و Teams.
- فرمان‌های محاسبات نشست و درگاه‌های نشستِ در معرض دسترسی.
- حاکمیت Azure Policy برای خروجی شبکه، عکس‌های فوری حافظه هنگام راه‌اندازی و کاتالوگ مهارت خصوصی.
- چارچوب **Microsoft Copilot**. یک محیط اجرایی برای عامل‌های prompt است (به
  [درس ۵](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  مراجعه کنید؛ بنابراین در اینجا کاربردی ندارد.

**در دسترس، با تفاوت‌هایی:**

- تعداد نشست‌های هم‌زمان به **ظرفیت مخزن گرهٔ شما**, بستگی دارد، نه به یک محدودیت ثابت پلتفرم.
- سیاست خروجی شبکه در دسترس است، به‌جز سرآیندهای مبتنی بر secret.
- Terraform به‌صورت **مستقل** کار می‌کند، اما از طریق `azd`.
- رجیستری‌های شخص ثالث (JFrog، Harbor) با یک ارائه‌دهندهٔ اعتبارنامهٔ Kubernetes کار می‌کنند که باید آن را
  روی گره‌ها نصب کنید.

**مشکل شناخته‌شده:** در Japan West، Poland Central، Switzerland West، UK West و West Central US،
ترافیک Foundry به خوشهٔ شما از شبکهٔ **عمومی** عبور می‌کند، حتی با وجود شبکهٔ
مجازی سفارشی.

---

## ۴. گام ۱: خوشهٔ خود را بررسی کنید

خوشه‌ای که تقریباً درست پیکربندی شده باشد، دیر و به‌کندی شکست می‌خورد. پیش‌نمایش به تنظیمات مشخصی نیاز دارد، پس
ابتدا آن‌ها را بررسی کنید. این درس شامل [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)است؛ ابزار کوچکی که
خروجی `az aks show` را می‌خواند و هر الزام مستندشده را به‌صورت **موفق**, **ناموفق**
یا **هشدار**.

| گزارش می‌کند. | الزام |
|---|---|
| خوشه | AKS **Standard** (نه Automatic)، Kubernetes **نسخهٔ 1.31 یا جدیدتر**, هویت مدیریت‌شده (نه شناسهٔ سرویس) |
| شبکه | **Azure CNI Overlay** یا **Azure CNI Pod Subnet**, به‌همراه **سیاست شبکه** فعال‌شده (kubenet و Azure CNI Node Subnet ناموفق‌اند) |
| هویت | **صادرکنندهٔ OIDC** و **Workload Identity** فعال‌شده |
| مخزن عامل | یک مخزن اختصاصی از نوع **User** روی **Azure Linux** با **`KataVmIsolation`**, حداقل یک گره، ایمیج گره `AKSAzureLinux-V3katagen2-202608.14.0` یا جدیدتر و برچسب `agents.ai.azure.com/sandbox-node=true` |
| وضعیت | خوشه **و** مخزن عامل هر دو گزارش می‌کنند `Succeeded` |
| منطقه | خوشه در **همان منطقه** حساب Foundry و در همان اشتراک قرار دارد |

آن را در برابر خوشهٔ خود اجرا کنید (فقط‌خواندنی است و تنها `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

یا آن را روی خروجی ذخیره‌شده، بدون هیچ دسترسی به Azure اجرا کنید:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

نمونه‌ای از خوشه‌ای با چند اشتباه در اینجا آمده است (این یک نمونهٔ ساختگی است):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

کد خروجی برابر است با `0` وقتی هیچ موردی ناموفق نباشد، `1` وقتی یک الزام ناموفق باشد و `2` وقتی نتوان خوشه را
خواند؛ بنابراین می‌توانید از آن در یک خط لوله استفاده کنید. این ابزار هرگز شناسهٔ اشتراک یا منبع را چاپ نمی‌کند.

> **نتیجهٔ موفق لازم است، اما کافی نیست.** این ابزار شبکه و
> قواعد فایروال، مجوزها، سهمیه یا فعال بودن پیش‌نمایش را بررسی نمی‌کند.

خوشهٔ سازگار ندارید؟ مخزن نمونهٔ رسمی،
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
شامل یک `provision_aks` اسکریپت برای ایجاد آن است (Azure CNI Overlay، OIDC، Workload Identity
و یک مخزن sandbox از نوع Kata)است. ابتدا آن را یک بار بدون `-Apply` اجرا کنید تا طرح را بررسی کنید و سپس
preflight را روی نتیجه اجرا کنید.

---

## ۵. گام ۲: شبکه و مجوزها را برنامه‌ریزی کنید

Foundry باید به خوشهٔ شما دسترسی داشته باشد و عامل‌های شما باید به وابستگی‌هایشان دسترسی داشته باشند. موارد
[شبکه و قواعد فایروال](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**را پیش از** تأمین منابع بررسی کنید. مواردی که اغلب اهمیت دارند:

- **ورودی.** Foundry به `foundry-router` سرویس در خوشه دسترسی پیدا می‌کند. در شبکه‌سازی خصوصی، TCP 443 را از زیرشبکهٔ واگذارشده به Foundry مجاز کنید
  زیرشبکهٔ واگذارشدهٔ Foundry (با `/27` حداقل اندازهٔ زیرشبکه
  واگذارشده به `Microsoft.App/environments`) متعادل‌کنندهٔ بار داخلی آن. اگر حساب Foundry شما از تزریق شبکهٔ مجازی خصوصی استفاده نکند
  و در مناطق دارای مشکل شناخته‌شده در ادامه (Foundry از یک),
  متعادل‌کنندهٔ بار **عمومی** استفاده می‌کند: TCP 443 را از
  `AzureMachineLearning` برچسب سرویس (`AzureCloud` در East US 2 و Sweden Central به IP آن مجاز کنید)و
  پروکسی یا فایروال برنامهٔ وبی که TLS را خاتمه می‌دهد، جلوی آن قرار ندهید.
- **خروجی.** افزونهٔ AKS، Microsoft Container Registry، Microsoft Entra ID،
  رجیستری، فضای ذخیره‌سازی عکس فوری نشست، تله‌متری و نقاط پایانی Foundry خود را مجاز کنید. برای
  صفحهٔ کنترل AKS، Microsoft Container Registry یا ورود Entra از بازرسی TLS استفاده نکنید.
- **مسدود کردن این نقاط پایانی می‌تواند باعث پایان مهلت تأمین منابع یا به‌روزرسانی افزونه شود**, بنابراین یک
  متوقف‌شده `azd provision` اغلب نشانهٔ مشکل فایروال است.

---

## ۶. گام ۳: عامل و مانیفست را بخوانید

نمونه عمداً کوچک نگه داشته شده تا **میزبانی** موضوع درس باشد، نه خود عامل.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** یک عامل معمولی Microsoft Agent Framework است که با
`ResponsesHostServer`ارائه می‌شود؛ دقیقاً مانند درس ۴. تنها مورد اضافه، یک ابزار به نام
`describe_runtime`است که واقعیت‌هایی دربارهٔ فرایندی که به (نام میزبان، نسخهٔ Python
و وجود متغیرهای سرویس Kubernetes)پاسخ می‌دهد گزارش می‌کند. دستورالعمل‌ها به مدل می‌گویند گزارش کند
فقط آنچه ابزار بازمی‌گرداند، بنابراین عامل هرگز *ادعا نمی‌کند* که بدون شواهد روی AKS اجرا می‌شود.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** تصویر را می‌سازد. تصویر عامل میزبانی‌شده باید گوش کند
روی درگاه **8088** و پاسخ دهد `/readiness`، همان‌طور که در درس ۴ انجام می‌دهد.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** جایی است که BYO AKS مطرح می‌شود. سه بخش اهمیت دارند:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` مشخص می‌کند `azd` پروژه Foundry به کدام خوشه متصل شود.
  بدون آن، `azd` این اتصال را ایجاد نمی‌کند. (اگر منبع Foundry را در
  پورتال Azure ایجاد کنید و **Connected AKS cluster**, را انتخاب کنید، پورتال اتصال را برقرار می‌کند و شما
  این بخش را حذف می‌کنید.)
- `docker` با `remoteBuild: true` یک **کانتینر**. وجود ندارد `codeConfiguration`,
  زیرا استقرار از منبع در AKS پشتیبانی نمی‌شود.
- استقرار مدل `gpt-5.1`، استاندارد دوره است. نمونه رسمی Microsoft از
  `gpt-oss-120b` استفاده می‌کند و کتابخانه‌های کلاینت را برای آن تغییر می‌دهد؛ این نمونه همان
  `FoundryChatClient` را مانند بقیه دوره حفظ می‌کند.

> **نکته.** حساب Foundry و خوشه AKS باید در **یک منطقه** و یک
> اشتراک باشند. مقدار `AZURE_LOCATION` را برابر منطقه خوشه قرار دهید.

---

## ۷. گام ۴: آماده‌سازی و استقرار

این فرمان‌ها را از `lesson-8-hosted-agents-on-aks`اجرا کنید. این فرمان‌ها منابعی ایجاد می‌کنند که هزینه دارند. مقدارهای
جای‌نگهدار را با مقادیر خودتان جایگزین کنید و **هرگز آن‌ها را ثبت نکنید**; `azd` مقادیر محیطی را در
پوشه‌ای که از کنترل نسخه Git مستثنا شده است، `.azure/` ذخیره می‌کند.

**۱. پیش‌نمایش را در شلی که اجرا می‌کند فعال کنید `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**۲. یک محیط ایجاد کنید و آن را به خوشه‌تان متصل کنید:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**۳. Foundry را آماده کنید (حساب، پروژه، مدل و اتصال AKS)، سپس عامل را مستقر کنید:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

وقتی JSON شامل `instance_identity.principal_id`شد ادامه دهید. این همان **نمونه عامل
هویت** از گام ۲ است.

**۴. به عامل اجازه دسترسی به مدل را بدهید.** افزونه این نقش را به‌جای شما اختصاص نمی‌دهد. از
اصلی **نمونه عامل** استفاده کنید، نه از هویت میزبانی یا بارکاری، و دامنه آن را به
حساب Foundry که استقرار مدل را میزبانی می‌کند محدود کنید:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**۵. آمادگی را بررسی کنید و با عامل گفتگو کنید:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

پاسخ دوم باید شامل `ORCHID`باشد؛ این نشان می‌دهد که نشست Foundry،
گفتگو را حفظ کرده است. `azd ai agent doctor` تماس‌های مدل را آزمایش نمی‌کند، بنابراین فراخوانی، آزمون واقعی است.
انتشار انتساب نقش‌ها ممکن است چند دقیقه طول بکشد؛ اگر نخستین فراخوانی با
خطای مجوزدهی شکست خورد، صبر کنید و دوباره تلاش کنید.

---

## ۸. گام ۵: تأیید و بهره‌برداری

از فرمان‌های **فقط‌خواندنی** استفاده کنید تا ببینید Foundry عامل شما را چگونه قرار داده است. Foundry این
منابع را مدیریت می‌کند، پس فقط آن‌ها را بررسی کنید و تغییری ندهید.

سه ابزار Kubernetes (`az aks get-credentials`, `kubelogin` و `kubectl`) باید همگی از
همان **فایل kubeconfig**. استفاده کنند. این درس از یک فایل اختصاصی استفاده می‌کند تا فرمان‌ها نتوانند زمینه‌های خوشه
دیگرتان را تغییر دهند، و مقدار `KUBECONFIG` را تنظیم می‌کند تا هر ابزار آن را پیدا کند. متغیر محیطی
فقط تا پایان شِل جاری معتبر است، پس همه این فرمان‌ها را در یک نشست اجرا کنید.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

در فهرست فضای نام، دنبال `foundry-system` و فضای نام پروژه‌تان بگردید. سرویس
`foundry-router` باید یک IP متوازن‌کننده بار داشته باشد، (نه `<pending>`) و پاد آن باید
باشد `Ready`. پوشه `.azure/` از کنترل نسخه Git مستثنا شده است، بنابراین فایل kubeconfig هرگز وارد ثبت تغییرات نمی‌شود.

گزارش‌های خود عامل را از طریق Foundry بخوانید و از شناسه نشستی استفاده کنید که `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

در AKS، مشاهده‌پذیری دو لایه دارد. Foundry ثبت می‌کند **ردیابی‌های فراخوانی سمت سرویس را** در منبع
Application Insights متصل به پروژه‌تان. **شما** مسئول سلامت گره‌ها،
Kubernetes، شبکه، رجیستری و فضای ذخیره‌سازی، و نیز هر گردآورنده OpenTelemetry هستید که اجرا می‌کنید.

**عیب‌یابی**

| نشانه | بررسی |
|---|---|
| `azd provision` یا نصب افزونه با پایان مهلت مواجه می‌شود | قوانین خروجی برای افزونه AKS و نقاط پایانی Microsoft Container Registry |
| `azd provision` با خطای مجوز شکست می‌خورد | به نقش Owner، یا نقش Contributor به‌همراه Role Based Access Control Administrator نیاز دارید. در غیر این صورت از یک مدیر بخواهید [منابع را به‌صورت دستی آماده کند](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| فراخوانی با خطای مجوز مدل شکست می‌خورد | نقش باید به **نمونه عامل** اصلی اختصاص داده شده و دامنه‌اش به **حساب میزبان مدل**; محدود شده باشد؛ برای انتشار تغییرات صبر کنید |
| هنوز `instance_identity.principal_id` وجود ندارد | استقرار هنوز تمام نشده است. صبر کنید، سپس دوباره اجرا کنید `azd ai agent show --output json` و `azd ai agent doctor` |
| Foundry نمی‌تواند به خوشه دسترسی پیدا کند | `foundry-router` دارای IP متوازن‌کننده بار است، قانون ورودی با آن مطابقت دارد و منطقه در فهرست مشکلات شناخته‌شده نیست |
| تنظیم AKS توسط `azd` | شناخته نمی‌شود. مقدار `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` را در **همان** شِل تنظیم کرده‌اید و `microsoft.foundry` افزونه‌تان از BYO AKS پشتیبانی می‌کند (نمونه رسمی یادآوری می‌کند که ممکن است بسته استاندارد هنوز قابلیت پیش‌نمایش را در بر نداشته باشد) |
| `kubectl` خوشه نادرستی را نشان می‌دهد یا از شما می‌خواهد وارد سیستم شوید | `KUBECONFIG` به فایل این درس اشاره می‌کند **در این شِل**. را اجرا کنید `kubectl config current-context`، سپس اجرا کنید `kubelogin convert-kubeconfig -l azurecli` دوباره |

برای عیب‌یابی‌های پیشرفته‌تر، به
[راهنمای عیب‌یابی رسمی](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
مراجعه کنید.

برای دروازه‌های ارزیابی درخواست ادغام، آزمون‌های اولیه و ارتقای مرحله‌ای نسخه‌های عامل، ببینید
[درس ۱۳: CI/و CD برای عامل‌ها](../lesson-13-agent-cicd/README.md).

برای دروازه‌های ارزیابی درخواست ادغام، آزمون‌های اولیه و ارتقای مرحله‌ای نسخه‌های عامل، ببینید
[درس ۱۳: CI/و CD برای عامل‌ها](../lesson-13-agent-cicd/README.md).

---

## ۹. پاک‌سازی

گره‌های AKS، رجیستری، فضای ذخیره‌سازی و استقرار مدل تا زمانی که آن‌ها را حذف نکنید، همچنان هزینه ایجاد می‌کنند.
پس از پایان کار، طبق فرایند تأییدشده سازمانتان عمل کنید؛ برای نمونه، گروه منابعی را که منابع Foundry را در خود جای داده است حذف کنید:
به‌عنوان مثال، گروه منابعی را که منابع Foundry را در خود جای داده است حذف کنید:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

اگر خوشه AKS را برای این درس ایجاد کرده‌اید، آن را جداگانه حذف کنید و فایل محلی
kubeconfig را پاک کنید تا هیچ اعتبارنامه خوشه‌ای باقی نماند. منابعی را که مالکشان نیستید حذف نکنید.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## آزمایش بخش‌های آفلاین

از ریشه مخزن:

```bash
python -m unittest -v tests.test_aks_hosting
```

آزمون‌ها همه پیش‌نیازهای بررسی اولیه را می‌سنجند (و اینکه هرکدام بتوانند ناموفق شوند)، همچنین نام‌گذاری ویژگی‌های Azure CLI و
ARM REST، اینکه گزارش هرگز شناسه منابع را چاپ نکند، و ناورداهای مانیفست را بررسی می‌کنند.
(اتصال AKS، استقرار یک کانتینر، نبودن `codeConfiguration`)، و اینکه عامل راه‌اندازی شود و پاسخ دهد
`/readiness` درون فرایند. CI همچنین اجرا می‌کند `azd ai agent doctor --local-only` روی مانیفست.

---

## تمرین‌های عملی

1. **اشتباه را پیدا کنید.** خروجی `az aks show` را برای یک خوشه آزمایشی ذخیره و بررسی اولیه را اجرا کنید.
   هر بررسی ناموفق را برطرف کنید یا توضیح دهید چرا نمی‌توانید آن را در یک خوشه موجود تغییر دهید.
2. **میزبان را انتخاب کنید.** برای (الف،) یک نمایش هکاتونی، (ب،) یک بانک که سیاستش الزام می‌کند همه محاسبات درون
   Kubernetes اشتراک خودش انجام شوند، و (ج،) یک تیم بدون تخصص Kubernetes، بین
   میزبانی مدیریت‌شده Foundry و خوشه AKS خودتان انتخاب کنید و دلیلش را توضیح دهید.
3. **مانیفست را بخوانید.** در `azure.yaml`، خطی را پیدا کنید که تعیین می‌کند عامل کجا اجرا شود. چه
   اتفاقی برای همان `azure.yaml` می‌افتد اگر آن را حذف کنید؟
4. **هویت‌ها را مشخص کنید.** برای هر مرحله، (دریافت تصویر، ثبت فوری نشست، فراخوانی مدل، نصب افزونه
   Foundry)، هویتی را که آن را انجام می‌دهد نام ببرید.
5. **عامل درس ۴ را تبدیل کنید.** برای استقرار عامل درس ۴ روی AKS، چه چیزی را باید در `azure.yaml` تغییر دهید تا
   عامل آن روی AKS مستقر شود و کدام قابلیت‌های درس ۴ را از دست می‌دهید؟

---

## منابع

- [عامل میزبانی‌شده روی خوشه AKS خودتان (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [شروع سریع: استقرار عامل میزبانی‌شده روی AKS (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [پیش‌نیازها و الزامات AKS (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [معماری و منابع (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [دسترس‌پذیری و محدودیت‌های قابلیت‌ها (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [پیکربندی قوانین شبکه و دیوار آتش برای BYO-AKS (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [آماده‌سازی دستی منابع برای عامل‌های میزبانی‌شده روی خوشه AKS خودتان](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [عیب‌یابی عامل‌های میزبانی‌شده روی خوشه AKS خودتان](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [نمونه رسمی: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [عامل‌های میزبانی‌شده در Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [مستندات Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->