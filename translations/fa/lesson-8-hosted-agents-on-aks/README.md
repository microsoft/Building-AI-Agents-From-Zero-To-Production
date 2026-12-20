# درس ۸: عامل‌های میزبانی‌شده روی خوشه AKS خودتان (پیش‌نمایش)

در [درس ۴](../lesson-4-agentdeployment/README.md) یک عامل میزبانی‌شده مستقر کردید و Microsoft
Foundry آن را برای شما اجرا کرد. در [درس ۵](../lesson-5-hosted-agents-production/README.md) شما
یاد گرفتید چگونه بر آن نظارت کنید. برای بسیاری از تیم‌ها، توقف در همین‌جا تصمیم درستی است.

برخی سازمان‌ها یک نیاز دیگر هم دارند: **بارهای کاری عامل باید درون محدوده
Kubernetes که از قبل اداره می‌کنند اجرا شوند**, و از شبکه، سیاست‌ها، پایش و
برنامه‌ریزی ظرفیت خودشان استفاده کنند. قابلیت **عامل میزبانی‌شده Foundry روی خوشه AKS خودتان** که با نام
**استفاده از AKS خودتان (BYO AKS)**, هم شناخته می‌شود، برای همین مورد طراحی شده است. عامل شما روی یک
سرویس Kubernetes آژور (AKS) که متعلق به شماست اجرا می‌شود و **Foundry Agent Service همچنان جایی است که در آن
آن را مستقر می‌کنید، نسخه‌بندی می‌کنید و فراخوانی می‌کنید**.

> **پیش‌نمایش.** عامل میزبانی‌شده روی خوشه AKS خودتان در مرحله **پیش‌نمایش عمومی**. است. شرایط
> [استفاده تکمیلی برای پیش‌نمایش‌های Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> اعمال می‌شود، مجموعه قابلیت‌ها ممکن است تغییر کند و نمونه خود Microsoft نیز به‌عنوان الگویی *غیر* یک
> آماده تولید توصیف شده است. همچنین به اشتراک و منطقه‌ای نیاز دارد که برای
> پیش‌نمایش فعال شده باشند. گره‌های AKS، استقرار مدل، رجیستری کانتینر، فضای ذخیره‌سازی و تله‌متری همگی
> **هزینه‌های Azure دارند**.

> **آنچه در این مخزن اعتبارسنجی شده است.** ابزار پیش‌بررسی، عامل نمونه،
> مانیفست و آزمون‌های این درس با بررسی‌های آفلاین CI و بدون حساب Azure پوشش داده شده‌اند.
> تصویر کانتینر به‌صورت محلی ساخته شد: `/readiness` کد وضعیت HTTP 200 برگرداند و بررسی سلامت Docker
> با موفقیت انجام شد. گردش‌کار میزبانی‌شده در GitHub هنوز اجرا نشده است.
> مراحل تأمین منابع، استقرار و تأیید خوشه بر اساس Microsoft Learn و
> نمونه رسمی هستند، اما این دوره آن‌ها را **از ابتدا تا انتها اجرا نکرده است**: برای اجرای آن‌ها به یک اشتراک با پیش‌نمایش فعال‌شده و
> گره‌های AKS دارای هزینه نیاز است. به‌طور مشخص، `gpt-5.1` استقرار با
> `FoundryChatClient` انتخاب این دوره است؛ نمونه رسمی از `gpt-oss-120b`استفاده می‌کند. پیش از برنامه‌ریزی بر مبنای یک قابلیت،
> [مقاله در دسترس‌بودن قابلیت](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> را برای بررسی وضعیت فعلی ببینید.

## اهداف یادگیری

در پایان این درس می‌توانید:

- تصمیم بگیرید چه زمانی یک عامل را روی **خوشه AKS خودتان** به‌جای میزبانی تحت مدیریت Foundry میزبانی کنید.
- توضیح دهید **چه کسی مسئول اداره چه چیزی است** (Foundry، شما و Azure) و کدام **هویت‌ها** درگیر هستند.
- فهرست کنید کدام **محدودیت‌های پیش‌نمایش** پیش از ساخت، بر طراحی شما اثر می‌گذارند.
- **یک خوشه AKS را** با استفاده از ابزار پیش‌بررسی قابل اجرا، با الزامات مستندشده تطبیق دهید.
- یک `azure.yaml` را بخوانید که پروژه Foundry را به یک خوشه متصل می‌کند و یک **کانتینر**
  عامل میزبانی‌شده را مستقر می‌کند.
- عامل را مستقر، فراخوانی و پایش کنید و بدانید کدام بخش‌ها را باید خودتان پایش کنید.

---

## پیش‌نیازها

1. درس [درس ۴](../lesson-4-agentdeployment/README.md) (را گذرانده‌اید و می‌دانید عامل میزبانی‌شده چیست)
   و [درس ۵](../lesson-5-hosted-agents-production/README.md).
2. یک اشتراک و منطقه Azure **که برای پیش‌نمایش BYO AKS فعال شده باشد**. برای اینکه Foundry بتواند منابع پشتیبان خود را ایجاد کند،
   حساب شما باید برای ایجاد هویت‌ها و انتساب نقش‌های لازم، دارای مجوز **Owner**, یا
   **Contributor** به‌علاوه **Role Based Access Control Administrator**, در سطح اشتراک باشد.
   مدیر هم می‌تواند این موارد را از پیش تأمین کند؛ به بخش
   [آماده‌سازی دستی منابع](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. سهمیه‌ای برای استقرار `gpt-5.1` Global Standard و برای مجموعه گره عامل AKS.
4. ابزارهای محلی: Azure CLI، **Azure Developer CLI (`azd`) نسخه 1.27.1 یا بالاتر**, Python 3.13،
   `kubectl` و Azure `kubelogin`.
5. افزونه‌هایی که پیش‌نمایش استفاده می‌کند:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

برای بخش‌های آفلاین این درس (ابزار پیش‌بررسی و آزمون‌ها) فقط به دوره نیاز دارید؛
وابستگی‌ها را از ریشه مخزن نصب کنید (`python -m pip install -r requirements.txt`).

---

## ۱. چرا عامل‌ها را روی خوشه AKS خودتان میزبانی کنید؟

به این شکل به موضوع نگاه کنید: **محل اجرای محاسبات را انتخاب می‌کنید**. کد عامل، پروتکل Responses و
روش فراخوانی عامل بدون تغییر می‌مانند. فقط مالکیت ماشین‌های زیرین عوض می‌شود.

| انتخاب کنید... | زمانی که |
|---|---|
| **میزبانی تحت مدیریت Foundry** (درس‌های ۴ و ۵) | کمترین میزان کار عملیاتی را می‌خواهید. Microsoft زیرساخت میزبانی را اداره می‌کند. این گزینه پیش‌فرض است و بیشترین قابلیت‌ها را دارد. |
| **خوشه AKS خودتان** (این درس) | سیاست‌ها ایجاب می‌کنند بارهای کاری در محدوده Kubernetes شما اجرا شوند؛ از قبل رویه‌های حاکمیتی، شبکه، پایش و ظرفیت AKS دارید؛ یا برای محاسبات عامل به شبکه، هویت‌ها، فضای ذخیره‌سازی و رجیستریِ مدیریت‌شده توسط مشتری نیاز دارید. |

مسئولیت‌ها **مشترک هستند**:

| Microsoft مدیریت می‌کند | شما مدیریت می‌کنید |
|---|---|
| Foundry Agent Service و APIهای آن | خوشه AKS، مجموعه‌گره‌ها، نسخه‌های Kubernetes و تصاویر گره |
| استقرار و به‌روزرسانی مؤلفه‌های Foundry نصب‌شده در خوشه شما | شبکه‌های مجازی، DNS، مسیرها، دیواره‌های آتش و نقاط پایانی خصوصی |
| هماهنگ‌سازی عامل و مسیریابی احراز هویت‌شده فراخوانی‌ها | هویت‌های مدیریت‌شده، انتساب نقش‌ها، فضای ذخیره‌سازی و Azure Container Registry |
| سلامت سرویس Foundry | کد عامل، تصاویر کانتینر، ظرفیت خوشه و پایش خودتان |

> **نکته کلیدی:** BYO AKS، **مسئولیت عملیات** را به شما منتقل می‌کند. اگر هیچ‌کس در تیم شما نمی‌خواهد تصاویر گره‌ها را وصله‌گذاری کند
> و اندازه مجموعه‌گره‌ها را تنظیم کند، از میزبانی تحت مدیریت Foundry استفاده کنید.

---

## ۲. نحوه کار

Foundry همچنان **نقطه ورود سرویس**. باقی می‌ماند. عامل به‌صورت یک بار کاری Kubernetes در
مجموعه‌گره اختصاصی و ایزوله‌شده در خوشه شما اجرا می‌شود. مؤلفه‌های نصب‌شده توسط Foundry، (یک افزونه AKS،)
استقرارهای عامل را به منابع Kubernetes تبدیل می‌کنند و درخواست‌ها را به آن‌ها هدایت می‌کنند.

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

پنج هویت، مسئولیت‌ها را از هم جدا می‌کنند. دانستن اینکه هر کدام کدام است، ساعت‌ها از
زمان عیب‌یابی کم می‌کند:

| هویت | کاربرد |
|---|---|
| **شما (اپراتور)** | پیکربندی میزبانی را ایجاد و عامل‌ها را مستقر می‌کند. عاملِ در حال اجرا از آن استفاده نمی‌کند. |
| **هویت مدیریت‌شده میزبانی** | Foundry از آن برای نصب و مدیریت مؤلفه‌های Foundry در خوشه شما استفاده می‌کند. |
| **هویت مدیریت‌شده بار کاری** | بارهای کاری عامل برای دسترسی به فضای ذخیره‌سازی snapshot نشست از آن استفاده می‌کنند. |
| **هویت kubelet در AKS** | هنگامی که گره تصویر عامل شما را از Azure Container Registry دریافت می‌کند، احراز هویت را انجام می‌دهد. کانتینر عامل تصویر خودش را دریافت نمی‌کند. |
| **هویت نمونه عامل** | هویت خودِ عامل مستقرشده است. این هویت به دسترسی به **مدل شما**. |

نیاز دارد. نشست‌های عامل با بایگانی پوشه خانگی هر نشست در یک
حساب فضای ذخیره‌سازی **که متعلق به شماست**. به حالت تعلیق درمی‌آیند و از سر گرفته می‌شوند. Microsoft محتوای آن را مدیریت می‌کند و این محتوا ممکن است تغییر کند یا حذف شود
بدون اطلاع قبلی. با آن به‌عنوان وضعیت پلتفرم رفتار کنید، نه محلی برای داده‌های خودتان.

برای جزئیات بیشتر، [مقاله معماری](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
کامل را درباره جریان‌های شبکه، TLS داخلی و مدیریت گواهی بخوانید.

---

## ۳. پیش از ساخت، محدودیت‌ها را بررسی کنید

بسیاری از قابلیت‌های عامل میزبانی‌شده در هر دو گزینه میزبانی یکسان عمل می‌کنند، اما نه همه آن‌ها. بر اساس
این تفاوت‌ها (برنامه‌ریزی کنید؛ وضعیت مربوط به پیش‌نمایش دسامبر ۲۰۲۶ است، بنابراین همیشه دوباره
[مقاله در دسترس‌بودن قابلیت](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**را بررسی کنید. در پیش‌نمایش پشتیبانی نمی‌شود:**

- **استقرار از کد منبع.** درس ۴ از `azure.yaml` استفاده می‌کند `codeConfiguration`. در AKS باید
  خودتان یک **تصویر کانتینر** ارائه کنید؛ به همین دلیل این درس
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- استقرار مستقیم در Microsoft 365 Copilot و Teams.
- دستورهای محاسباتی نشست و درگاه‌های نشستِ در معرض دسترس.
- حاکمیت Azure Policy برای خروجی شبکه، snapshotهای حافظه هنگام راه‌اندازی و کاتالوگ خصوصی مهارت‌ها.
- چارچوب **Microsoft Copilot**. زمان‌اجرایی برای عامل‌های prompt است (به
  [درس ۵](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  مراجعه کنید؛ بنابراین در اینجا کاربرد ندارد.

**در دسترس است، با تفاوت‌هایی:**

- نشست‌های هم‌زمان به **ظرفیت مجموعه‌گره شما**, بستگی دارند، نه به یک محدودیت ثابت پلتفرم.
- سیاست خروجی شبکه در دسترس است، به‌جز سرصفحه‌های مبتنی بر secret.
- Terraform به‌صورت **مستقل** کار می‌کند، اما نه از طریق `azd`.
- رجیستری‌های شخص ثالث (مانند JFrog و Harbor) از طریق یک ارائه‌دهنده اعتبارنامه Kubernetes کار می‌کنند که باید آن را
  روی گره‌ها نصب کنید.

**مشکل شناخته‌شده:** در مناطق Japan West، Poland Central، Switzerland West، UK West و West Central US،
ترافیک بین Foundry و خوشه شما از شبکه **عمومی** عبور می‌کند، حتی اگر از یک شبکه مجازی
سفارشی استفاده کنید.

---

## ۴. گام ۱: خوشه خود را بررسی کنید

خوشه‌ای که تقریباً درست پیکربندی شده باشد، در مراحل پایانی و به‌کندی دچار خطا می‌شود. پیش‌نمایش تنظیمات مشخصی می‌خواهد، پس
ابتدا آن‌ها را بررسی کنید. این درس شامل [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)یک ابزار کوچک است که
خروجی `az aks show` را می‌خواند **و برای هر الزام مستندشده، یکی از وضعیت‌های**, **PASS**
، **FAIL**.

| یا WARN | را گزارش می‌کند. حوزه |
|---|---|
| الزام | خوشه **AKS** (استاندارد)نه Automatic، و Kubernetes **نسخه 1.31 یا بالاتر**, هویت مدیریت‌شده، (نه service principal) |
| شبکه | **Azure CNI Overlay** یا **Azure CNI Pod Subnet**, به‌همراه **سیاست شبکه** فعال‌شده (kubenet و Azure CNI Node Subnet پذیرفته نیستند) |
| هویت | **صادرکننده OIDC** و **Workload Identity** فعال‌شده |
| مجموعه‌گره عامل | یک مجموعه‌گره **User** اختصاصی روی **Azure Linux** با **`KataVmIsolation`**, حداقل یک گره، تصویر گره با نسخه `AKSAzureLinux-V3katagen2-202608.14.0` یا بالاتر و برچسب `agents.ai.azure.com/sandbox-node=true` |
| وضعیت | خوشه **و** مجموعه‌گره عامل هر دو وضعیت `Succeeded` |
| منطقه | خوشه در **همان منطقه** حساب Foundry و در همان اشتراک قرار دارد |

آن را در برابر خوشه خود اجرا کنید (این ابزار فقط‌خواندنی است و صرفاً فراخوانی می‌کند `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

یا آن را روی خروجی ذخیره‌شده اجرا کنید؛ بدون هیچ دسترسی به Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

نمونه‌ای از خوشه‌ای با چند خطا در اینجا آمده است (این یک نمونه ساختگی است):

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

کد خروجی `0` زمانی است که هیچ موردی شکست نخورده باشد، `1` زمانی که الزامی نقض شده باشد و `2` زمانی که خوشه
خواندنی نباشد؛ بنابراین می‌توانید از آن در یک خط لوله استفاده کنید. این ابزار هرگز شناسه اشتراک یا منابع را چاپ نمی‌کند.

> **نتیجه موفق لازم است، اما کافی نیست.** این ابزار شبکه و
> قواعد دیواره آتش، مجوزها، سهمیه یا فعال‌بودن پیش‌نمایش را بررسی نمی‌کند.

خوشه سازگار ندارید؟ مخزن نمونه رسمی،
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
شامل یک `provision_aks` اسکریپت برای ایجاد خوشه است (با Azure CNI Overlay،‏ OIDC،‏ Workload Identity
و یک مجموعه‌گره Kata sandbox). ابتدا یک بار آن را بدون `-Apply` اجرا کنید تا طرح را بررسی کنید؛ سپس
پیش‌بررسی را روی نتیجه اجرا کنید.

---

## ۵. گام ۲: برنامه‌ریزی شبکه و مجوزها

Foundry باید به خوشه شما دسترسی داشته باشد و عامل‌هایتان نیز باید به وابستگی‌هایشان دسترسی داشته باشند. موارد زیر را درباره
[قواعد شبکه و دیواره آتش](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**پیش از** تأمین منابع بررسی کنید. مواردی که اغلب اهمیت دارند:

- **ورودی.** Foundry به `foundry-router` سرویس داخل خوشه دسترسی پیدا می‌کند. در شبکه
  خصوصی، TCP 443 را از زیرشبکه واگذارشده به Foundry مجاز کنید (با اندازه `/27` یا بزرگ‌تر
  که به `Microsoft.App/environments`) متعادل‌کننده بار داخلی آن واگذار شده است. اگر حساب Foundry شما
  از تزریق شبکه مجازی خصوصی استفاده نکند (و در مناطقِ دارای مشکل شناخته‌شده در ادامه،),
  Foundry به‌جای آن از یک متعادل‌کننده بار **عمومی** استفاده می‌کند: دسترسی TCP 443 به IP آن را از
  `AzureMachineLearning` برچسب سرویس (`AzureCloud` در East US 2 و Sweden Central مجاز کنید)، و یک
  پروکسی یا دیواره آتش برنامه وب که TLS را خاتمه می‌دهد، در جلوی آن قرار ندهید.
- **خروجی.** دسترسی افزونه AKS،‏ Microsoft Container Registry،‏ Microsoft Entra ID،
  رجیستری شما، فضای ذخیره‌سازی snapshot نشست، تله‌متری و نقاط پایانی Foundry را مجاز کنید. برای
  صفحه کنترل AKS،‏ Microsoft Container Registry یا ورود به Entra، بازرسی TLS اعمال نکنید.
- **مسدودکردن این نقاط پایانی می‌تواند باعث اتمام مهلت تأمین منابع یا به‌روزرسانی افزونه شود،**, بنابراین یک
  متوقف‌شده `azd provision` اغلب نشانه وجود مشکل در دیواره آتش است.

---

## ۶. گام ۳: عامل و مانیفست را بخوانید

نمونه عمداً کوچک طراحی شده تا **میزبانی** موضوع این درس باشد، نه خود عامل.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** یک عامل معمولی Microsoft Agent Framework است که با
`ResponsesHostServer`ارائه می‌شود؛ درست مانند درس ۴. تنها افزوده آن یک ابزار است،
`describe_runtime`که اطلاعاتی درباره فرایند پاسخ‌گو گزارش می‌دهد: (نام میزبان، نسخه Python
و اینکه آیا متغیرهای سرویس Kubernetes حاضر هستند یا نه). دستورها به مدل می‌گویند گزارش کند
فقط آنچه ابزار برمی‌گرداند را نشان می‌دهد، بنابراین عامل هرگز *ادعا نمی‌کند* که بدون شواهد روی AKS اجرا می‌شود.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** تصویر را می‌سازد. تصویر عامل میزبانی‌شده باید گوش‌به‌زنگ باشد
روی درگاه **8088** و پاسخ دهد `/readiness`، همان‌طور که در درس ۴ انجام می‌شود.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** محل ظاهر شدن BYO AKS است. سه بخش اهمیت دارند:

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

- `agentHosting.clusterResourceId` مشخص می‌کند `azd` که پروژهٔ Foundry به کدام خوشه متصل شود.
  بدون آن، `azd` این اتصال را ایجاد نمی‌کند. (اگر منبع Foundry را در
  پورتال Azure ایجاد کنید و گزینهٔ **خوشهٔ AKS متصل‌شده**, را انتخاب کنید، پورتال اتصال را برقرار می‌کند و شما
  این بخش را حذف می‌کنید.)
- `docker` با `remoteBuild: true` یک **کانتینر**. وجود ندارد، چون استقرار از منبع در AKS پشتیبانی نمی‌شود. `codeConfiguration`,
  زیرا استقرار از منبع در AKS پشتیبانی نمی‌شود.
- استقرار مدل `gpt-5.1`است؛ استاندارد دوره. نمونهٔ رسمی مایکروسافت از
  `gpt-oss-120b` استفاده می‌کند و کتابخانه‌های کلاینت را برای آن تغییر می‌دهد؛ این نمونه همان
  `FoundryChatClient` دوره را حفظ می‌کند.

> **نکته.** حساب Foundry و خوشهٔ AKS باید در **یک منطقه** و در همان
> اشتراک باشند. مقدار `AZURE_LOCATION` را برابر منطقهٔ خوشه قرار دهید.

---

## ۷. گام ۴: فراهم‌سازی و استقرار

این فرمان‌ها را از `lesson-8-hosted-agents-on-aks`اجرا کنید. اجرای آن‌ها هزینه دارد. مقادیر
جای‌نگهدار را با مقادیر خودتان جایگزین کنید و **هرگز آن‌ها را ثبت نکنید**; `azd` مقادیر محیط را در
پوشه‌ای که با git نادیده گرفته می‌شود `.azure/` ذخیره می‌کند.

**۱. پیش‌نمایش را در پوسته‌ای که `azd provision`:**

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

**۳. Foundry را فراهم‌سازی کنید (حساب، پروژه، مدل و اتصال AKS)و سپس عامل را مستقر کنید:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

ادامه دهید وقتی JSON شامل `instance_identity.principal_id`باشد. این همان **نمونهٔ عامل
هویت** از گام ۲ است.

**۴. به عامل اجازهٔ دسترسی به مدل را بدهید.** افزونه این نقش را از طرف شما اختصاص نمی‌دهد. از
هویت اصلیِ **نمونهٔ عامل** استفاده کنید، نه هویت میزبانی یا بارکاری، و دامنهٔ آن را به
حساب Foundry میزبان استقرار مدل محدود کنید:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**۵. آمادگی را بررسی کنید و با عامل گفت‌وگو کنید:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

پاسخ دوم باید شامل `ORCHID`باشد که نشان می‌دهد نشست Foundry،
گفت‌وگو را حفظ کرده است. `azd ai agent doctor` درخواست‌های مدل را آزمایش نمی‌کند، بنابراین فراخوانی، آزمون واقعی است.
انتساب نقش‌ها ممکن است چند دقیقه طول بکشد تا اعمال شوند؛ اگر نخستین فراخوانی با خطای
مجوزدهی ناموفق شد، صبر کنید و دوباره تلاش کنید.

---

## ۸. گام ۵: تأیید و راه‌اندازی

از فرمان‌های **فقط‌خواندنی** استفاده کنید تا ببینید Foundry عامل شما را چگونه مستقر کرده است. Foundry این
منابع را مدیریت می‌کند، پس فقط آن‌ها را بررسی کنید و تغییری ندهید.

سه ابزار Kubernetes (`az aks get-credentials`, `kubelogin` و `kubectl`) باید همگی از
همان **فایل kubeconfig**. استفاده کنند. این درس از فایلی اختصاصی استفاده می‌کند تا فرمان‌ها نتوانند زمینه‌های خوشهٔ
دیگرتان را تغییر دهند، و مقدار `KUBECONFIG` را تنظیم می‌کند تا هر ابزار بتواند آن را پیدا کند. متغیر محیطی
فقط تا پایان پوستهٔ فعلی معتبر است، بنابراین همهٔ این فرمان‌ها را در یک نشست اجرا کنید.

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

در فهرست فضاهای نام، به دنبال `foundry-system` و فضای نام پروژه‌تان بگردید. سرویس
`foundry-router` باید یک IP متعادل‌کنندهٔ بار داشته باشد (نه `<pending>`) و پاد آن باید
باشد `Ready`. پوشهٔ `.azure/` با git نادیده گرفته می‌شود، بنابراین فایل kubeconfig هرگز وارد ثبت تغییرات نمی‌شود.

گزارش‌های خود عامل را از طریق Foundry بخوانید و از شناسهٔ نشست چاپ‌شده توسط `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

در AKS، مشاهده‌پذیری دو لایه دارد. Foundry ثبت می‌کند **ردیابی‌های فراخوانی سمت سرویس** را در
منبع Application Insights متصل به پروژه‌تان. **شما** مسئول سلامت گره‌ها،
Kubernetes، شبکه، رجیستری و ذخیره‌سازی، و نیز هر گردآورندهٔ OpenTelemetry که اجرا می‌کنید هستید.

**عیب‌یابی**

| نشانه | بررسی |
|---|---|
| `azd provision` یا نصب افزونه با پایان مهلت مواجه می‌شود | قواعد خروجی برای افزونهٔ AKS و نقاط پایانی Microsoft Container Registry |
| `azd provision` با خطای مجوز ناموفق می‌شود | به نقش Owner یا ترکیب Contributor و Role Based Access Control Administrator نیاز دارید. در غیر این صورت از یک مدیر بخواهید [منابع را به‌صورت دستی آماده کند](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| فراخوانی با خطای مجوز مدل ناموفق می‌شود | نقش به **نمونهٔ عامل** هویت اصلی اختصاص یافته و دامنهٔ آن به **حساب میزبان مدل**; برای اعمال‌شدن صبر کنید |
| هنوز `instance_identity.principal_id` وجود ندارد | استقرار هنوز تمام نشده است. صبر کنید، سپس دوباره اجرا کنید `azd ai agent show --output json` و `azd ai agent doctor` |
| Foundry نمی‌تواند به خوشه دسترسی پیدا کند | `foundry-router` دارای IP متعادل‌کنندهٔ بار است، قانون ورودی با آن مطابقت دارد و منطقه در فهرست مشکلات شناخته‌شده نیست |
| تنظیم AKS توسط `azd` | شناخته نمی‌شود. مقدار `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` را در **آن** پوسته تنظیم کرده‌اید، و `microsoft.foundry` افزونهٔ شما از BYO AKS پشتیبانی می‌کند (نمونهٔ رسمی اشاره می‌کند که ممکن است بستهٔ استاندارد هنوز قابلیت پیش‌نمایش را دربر نداشته باشد) |
| `kubectl` خوشهٔ نادرستی را نشان می‌دهد یا از شما می‌خواهد وارد شوید | `KUBECONFIG` به فایل درس اشاره می‌کند **در این پوسته**. را اجرا کنید، سپس `kubectl config current-context`را اجرا کنید `kubelogin convert-kubeconfig -l azurecli` دوباره |

راهنمای رسمی
[عیب‌یابی](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
برای بررسی‌های عمیق‌تر ببینید.

برای دروازه‌های ارزیابی درخواست ادغام، آزمون‌های دود و ارتقای مرحله‌ای نسخه‌های عامل، ببینید
[درس ۱۳: CI/و CD برای عامل‌ها](../lesson-13-agent-cicd/README.md).

برای دروازه‌های ارزیابی درخواست ادغام، آزمون‌های دود و ارتقای مرحله‌ای نسخه‌های عامل، ببینید
[درس ۱۳: CI/و CD برای عامل‌ها](../lesson-13-agent-cicd/README.md).

---

## ۹. پاک‌سازی

گره‌های AKS، رجیستری، فضای ذخیره‌سازی و استقرار مدل تا زمانی که آن‌ها را حذف نکنید، همچنان هزینه ایجاد می‌کنند.
پس از پایان کار، رویهٔ مصوب سازمانتان را دنبال کنید؛ برای نمونه، گروه منابعی را که منابع Foundry را در خود جای داده حذف کنید:
منابع Foundry را در خود جای داده است:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

اگر خوشهٔ AKS را برای این درس ایجاد کرده‌اید، آن را جداگانه حذف کنید و فایل محلی
kubeconfig را بردارید تا هیچ اطلاعات اعتباری خوشه‌ای باقی نماند. منابعی را که مالکشان نیستید حذف نکنید.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## بخش‌های آفلاین را آزمایش کنید

از ریشهٔ مخزن:

```bash
python -m unittest -v tests.test_aks_hosting
```

آزمون‌ها هر پیش‌نیاز را بررسی می‌کنند (و اینکه هرکدام بتواند ناموفق شود)، هم املای ویژگی‌های Azure CLI و
ARM REST، اینکه گزارش هرگز شناسه‌های منبع را چاپ نکند، ناورداهای مانیفست
(AKS را متصل می‌کند، یک کانتینر مستقر می‌کند، بدون `codeConfiguration`)، و اینکه عامل شروع به کار می‌کند و پاسخ می‌دهد
`/readiness` درون‌فرایندی. CI همچنین اجرا می‌کند `azd ai agent doctor --local-only` روی مانیفست.

---

## تمرین‌های عملی

1. **اشتباه را پیدا کنید.** خروجی `az aks show` را برای یک خوشهٔ آزمایشی ذخیره کنید و پیش‌بررسی را اجرا کنید.
   هر بررسی ناموفق را اصلاح کنید، یا توضیح دهید چرا نمی‌توانید آن را در خوشه‌ای موجود تغییر دهید.
2. **یک میزبان انتخاب کنید.** برای (الف،) نمایش یک هکاتون، (ب،) بانکی که سیاستش ایجاب می‌کند همهٔ محاسبات درون
   Kubernetes اشتراک خودش انجام شود، و (ج،) تیمی که تخصصی در Kubernetes ندارد، بین
   میزبانی مدیریت‌شده توسط Foundry و خوشهٔ AKS خودتان انتخاب کنید و دلیل بیاورید.
3. **مانیفست را بخوانید.** در `azure.yaml`خطی را پیدا کنید که محل اجرای عامل را تعیین می‌کند. اگر آن را حذف کنید، چه
   بر سر همان `azure.yaml` می‌آید؟
4. **هویت‌ها را مشخص کنید.** برای هر گام، (واکشی تصویر، ثبت لحظه‌ای نشست، فراخوانی مدل، نصب افزونهٔ
   Foundry)، هویتی را که آن را انجام می‌دهد نام ببرید.
5. **عامل درس ۴ را تبدیل کنید.** برای استقرار `azure.yaml` در درس ۴ چه چیزی را باید در
   تغییر دهید تا عاملش روی AKS مستقر شود، و کدام قابلیت‌های درس ۴ را از دست می‌دهید؟

---

## منابع

- [عامل میزبانی‌شده روی خوشهٔ AKS خودتان (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [شروع سریع: استقرار عامل میزبانی‌شده در AKS (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [پیش‌نیازها و الزامات AKS (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [معماری و منابع (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [دسترس‌پذیری و محدودیت‌های قابلیت‌ها (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [پیکربندی قواعد شبکه و دیوار آتش برای BYO-AKS (پیش‌نمایش)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [آماده‌سازی دستی منابع برای عامل‌های میزبانی‌شده در خوشهٔ AKS خودتان](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [عیب‌یابی عامل‌های میزبانی‌شده روی خوشهٔ AKS خودتان](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [نمونهٔ رسمی: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [عامل‌های میزبانی‌شده در Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [مستندات Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**سلب مسئولیت**:
این سند با استفاده از سرویس ترجمه هوش مصنوعی [Co-op Translator](https://github.com/Azure/co-op-translator) ترجمه شده است. در حالی که ما در تلاش برای دقت هستیم، لطفاً توجه داشته باشید که ترجمه‌های خودکار ممکن است شامل خطاها یا نادرستی‌هایی باشند. سند اصلی به زبان مادری خود باید به عنوان منبع معتبر در نظر گرفته شود. برای اطلاعات حیاتی، ترجمه حرفه‌ای انسانی توصیه می‌شود. ما در قبال هرگونه سوء تفاهم یا برداشت نادرست ناشی از استفاده از این ترجمه مسئولیتی نداریم.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->