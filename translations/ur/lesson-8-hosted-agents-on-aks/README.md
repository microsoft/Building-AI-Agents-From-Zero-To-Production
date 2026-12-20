# سبق 8: اپنے AKS کلسٹر پر ہوسٹ کیے گئے ایجنٹس (پیش نظارہ)

میں [سبق 4](../lesson-4-agentdeployment/README.md) آپ نے ایک ہوسٹڈ ایجنٹ تعینات کیا اور Microsoft
Foundry نے اسے آپ کے لیے چلایا۔ [سبق 5](../lesson-5-hosted-agents-production/README.md) میں آپ نے
سیکھا کہ اس پر حکمرانی کیسے کرنی ہے۔ بہت سی ٹیموں کے لیے یہی رکنے کا مناسب مقام ہے۔

کچھ اداروں کی ایک اور ضرورت ہوتی ہے: **ایجنٹ کے ورک لوڈز کو لازماً
Kubernetes کی اسی حد کے اندر چلنا چاہیے جسے وہ پہلے سے چلاتے ہیں**, اپنی نیٹ ورکنگ، پالیسیوں، نگرانی اور
وسائل کی گنجائش کی منصوبہ بندی کے ساتھ۔ Foundry کا **آپ کے اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹ** فیچر، جسے یہ بھی کہا جاتا ہے
**اپنا AKS خود لائیں (BYO AKS)**, اسی صورت کے لیے بنایا گیا ہے۔ آپ کا ایجنٹ ایک Azure
Kubernetes سروس (AKS) کلسٹر پر چلتا ہے جو آپ کی ملکیت ہے، جبکہ **Foundry Agent Service وہ جگہ رہتی ہے جہاں
آپ اسے تعینات، ورژن کنٹرول اور چلاتے ہیں**.

> **پیش نظارہ.** اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹ اس وقت **عوامی پیش نظارہ**. میں ہے۔
> [Microsoft Azure کے پیش نظاروں کے اضافی استعمال کی شرائط](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> لاگو ہوتی ہیں، فیچر سیٹ تبدیل ہو سکتا ہے، اور Microsoft کا اپنا نمونہ *نہیں* ایک
> پروڈکشن کے لیے تیار ٹیمپلیٹ بتایا گیا ہے۔ اس کے لیے ایسی سبسکرپشن اور ریجن بھی درکار ہے جو
> پیش نظارہ کے لیے فعال ہوں۔ AKS نوڈز، ماڈل کی تعیناتی، کنٹینر رجسٹری، اسٹوریج اور ٹیلی میٹری سبھی
> **Azure کے اخراجات کا باعث بنتے ہیں**.

> **اس ریپوزٹری میں کس چیز کی توثیق کی گئی ہے.** پری فلائٹ ٹول، نمونہ ایجنٹ،
> مینی فیسٹ اور اس سبق کے ٹیسٹس کو Azure اکاؤنٹ کے بغیر آف لائن CI چیکس کے ذریعے جانچا جاتا ہے۔
> کنٹینر امیج مقامی طور پر بنائی گئی: `/readiness` نے HTTP 200 واپس کیا اور Docker کا ہیلتھ
> چیک کامیاب رہا۔ GitHub پر ہوسٹ کیا گیا ورک فلو ابھی نہیں چلا۔
> پروویژننگ، تعیناتی اور کلسٹر کی توثیق کے مراحل Microsoft Learn اور
> سرکاری نمونے کے مطابق ہیں، لیکن اس کورس نے انہیں **شروع سے آخر تک نہیں چلایا**: ان کے لیے پیش نظارہ فعال
> سبسکرپشن اور قابلِ بل AKS نوڈز درکار ہیں۔ خاص طور پر، `gpt-5.1` کے ساتھ تعیناتی
> `FoundryChatClient` اس کورس کا انتخاب ہے؛ سرکاری نمونے میں `gpt-oss-120b`استعمال ہوتا ہے۔ کسی فیچر کے مطابق منصوبہ بندی سے پہلے موجودہ صورت حال کے لیے
> [فیچر کی دستیابی کا مضمون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> دیکھیں۔

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- فیصلہ کریں کہ ایجنٹ کو کب **اپنے AKS کلسٹر پر ہوسٹ کرنا ہے** بجائے اس کے کہ اسے Foundry کے زیرِ انتظام ہوسٹنگ پر رکھا جائے۔
- وضاحت کریں **کون کس چیز کو چلاتا ہے** (Foundry، آپ اور Azure) اور کون سی **شناختیں** شامل ہیں۔
- پیش نظارہ کی ان **حدود** کی فہرست بنائیں جو تعمیر شروع کرنے سے پہلے آپ کے ڈیزائن پر اثر انداز ہوں۔
- **AKS کلسٹر کو** چلائے جا سکنے والے پری فلائٹ ٹول کے ذریعے دستاویزی تقاضوں کے مطابق جانچیں۔
- ایک `azure.yaml` پڑھیں جو Foundry پروجیکٹ کو کلسٹر سے جوڑتا اور **کنٹینر**
  میں ہوسٹڈ ایجنٹ تعینات کرتا ہے۔
- ایجنٹ تعینات کریں، اسے چلائیں اور اس کی نگرانی کریں، اور جانیں کہ کن حصوں کی نگرانی آپ کو خود کرنی ہوگی۔

---

## پیشگی تقاضے

1. مکمل کیا ہوا [سبق 4](../lesson-4-agentdeployment/README.md) (آپ جانتے ہیں کہ ہوسٹڈ ایجنٹ کیا ہوتا ہے)
   اور پڑھا ہے [سبق 5](../lesson-5-hosted-agents-production/README.md).
2. ایک Azure سبسکرپشن اور ریجن **جو BYO AKS پیش نظارہ کے لیے فعال ہو**. تاکہ Foundry کو
   معاون شناختیں اور رول اسائنمنٹس بنانے کی اجازت ہو، آپ کے اکاؤنٹ کو درکار ہے **Owner**, یا
   **Contributor** کے ساتھ **Role Based Access Control Administrator**, سبسکرپشن پر۔
   منتظم انہیں پہلے سے بھی پروویژن کر سکتا ہے؛ دیکھیں
   [وسائل کو دستی طور پر تیار کرنا](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. ایک `gpt-5.1` Global Standard تعیناتی اور AKS ایجنٹ نوڈ پول کے لیے کوٹہ۔
4. مقامی ٹولز: Azure CLI، **Azure Developer CLI (`azd`) 1.27.1 یا اس کے بعد کا ورژن**, Python 3.13،
   `kubectl` اور Azure `kubelogin`.
5. وہ ایکسٹینشنز جو پیش نظارہ استعمال کرتا ہے:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

اس سبق کے آف لائن حصوں کے لیے (پری فلائٹ ٹول اور ٹیسٹس) آپ کو صرف کورس کی
ریپوزٹری کی جڑ سے وابستگیاں درکار ہیں (`python -m pip install -r requirements.txt`).

---

## 1. ایجنٹس کو اپنے AKS کلسٹر پر کیوں ہوسٹ کریں؟

اسے انتخاب کرنے کے طور پر سمجھیں **کہ کمپیوٹنگ کہاں چلتی ہے**. ایجنٹ کا کوڈ، Responses پروٹوکول اور
ایجنٹ کو چلانے کا طریقہ وہی رہتا ہے۔ صرف زیریں مشینوں کی ملکیت بدلتی ہے۔

| انتخاب کریں... | کب |
|---|---|
| **Foundry کے زیرِ انتظام ہوسٹنگ** (اسباق 4 اور 5) | آپ کم سے کم آپریشنل کام چاہتے ہیں۔ Microsoft ہوسٹنگ کے بنیادی ڈھانچے کو چلاتا ہے۔ یہ طے شدہ انتخاب ہے اور اس میں سب سے زیادہ فیچرز ہیں۔ |
| **آپ کا اپنا AKS کلسٹر** (یہ سبق) | پالیسی کے تحت ورک لوڈز کو آپ کی Kubernetes حدود میں چلنا لازم ہے؛ آپ کے پاس پہلے ہی AKS گورننس، نیٹ ورکنگ، نگرانی اور وسائل کی گنجائش کے طریقے موجود ہیں؛ یا ایجنٹ کی کمپیوٹنگ کے لیے آپ کو صارف کے زیرِ انتظام نیٹ ورکنگ، شناختوں، اسٹوریج اور رجسٹری کی ضرورت ہے۔ |

ذمہ داری **مشترکہ ہے**:

| Microsoft چلاتا ہے | آپ چلاتے ہیں |
|---|---|
| Foundry Agent Service اور اس کے APIs | AKS کلسٹر، نوڈ پولز، Kubernetes ورژنز اور نوڈ امیجز |
| آپ کے کلسٹر میں نصب Foundry اجزا کو تعینات کرنا اور اپ ڈیٹ کرنا | ورچوئل نیٹ ورکس، DNS، روٹس، فائر والز اور نجی اینڈ پوائنٹس |
| ایجنٹ آرکیسٹریشن اور تصدیق شدہ انووکیشن کی روٹنگ | منظم شناختیں، رول اسائنمنٹس، اسٹوریج اور Azure Container Registry |
| Foundry سروس کی صحت | ایجنٹ کا کوڈ، کنٹینر امیجز، کلسٹر کی گنجائش اور آپ کی اپنی نگرانی |

> **اہم نکتہ:** BYO AKS **آپریشنز** آپ کے سپرد کرتا ہے۔ اگر آپ کی ٹیم میں کوئی نوڈ
> امیجز کو پیچ کرنے اور نوڈ پولز کا سائز طے کرنے کا خواہش مند نہیں، تو Foundry کے زیرِ انتظام ہوسٹنگ استعمال کریں۔

---

## 2. یہ کیسے کام کرتا ہے

Foundry ہی **سروس کا داخلی نقطہ**. رہتا ہے۔ ایجنٹ آپ کے کلسٹر کے ایک
مختص، سینڈ باکس والے نوڈ پول میں Kubernetes ورک لوڈ کے طور پر چلتا ہے۔ Foundry کے نصب کردہ اجزا (ایک AKS ایکسٹینشن)
ایجنٹ کی تعیناتیوں کو Kubernetes وسائل میں تبدیل کرتے اور درخواستیں ان تک پہنچاتے ہیں۔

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

پانچ شناختیں ذمہ داریاں الگ رکھتی ہیں۔ یہ جاننا کہ کون سی شناخت کیا ہے، ڈیبگنگ میں
گھنٹوں کی بچت کرتا ہے:

| شناخت | مقصد |
|---|---|
| **آپ (آپریٹر)** | ہوسٹنگ کنفیگریشن بناتا اور ایجنٹس تعینات کرتا ہے۔ چلتے ہوئے ایجنٹ کے ذریعے استعمال نہیں ہوتا۔ |
| **ہوسٹنگ کی منظم شناخت** | Foundry اسے آپ کے کلسٹر میں Foundry اجزا نصب اور منظم کرنے کے لیے استعمال کرتا ہے۔ |
| **ورک لوڈ کی منظم شناخت** | ایجنٹ کے ورک لوڈز اسے سیشن اسنیپ شاٹ اسٹوریج تک رسائی کے لیے استعمال کرتے ہیں۔ |
| **AKS کی kubelet شناخت** | جب نوڈ Azure Container Registry سے آپ کی ایجنٹ امیج کھینچتا ہے تو اس کی تصدیق کرتی ہے۔ ایجنٹ کنٹینر اپنی امیج خود نہیں کھینچتا۔ |
| **ایجنٹ انسٹنس کی شناخت** | تعینات ایجنٹ کی اپنی شناخت۔ اسے آپ کے **ماڈل**. |

تک رسائی درکار ہے۔ ایجنٹ سیشنز کو ہر سیشن کی ہوم ڈائریکٹری آرکائیو کر کے معطل اور دوبارہ شروع کیا جاتا ہے، اور یہ ڈائریکٹری
اسٹوریج اکاؤنٹ **میں محفوظ ہوتی ہے جو آپ کی ملکیت ہے**. Microsoft اس کے مواد کا انتظام کرتا ہے، جو تبدیل یا حذف ہو سکتے ہیں
بغیر اطلاع کے۔ اسے پلیٹ فارم کی حالت سمجھیں، اپنے ڈیٹا کے لیے جگہ نہیں۔

مکمل [آرکیٹیکچر مضمون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
میں نیٹ ورک فلو، اندرونی TLS اور سرٹیفکیٹ ہینڈلنگ پڑھیں۔

---

## 3. تعمیر سے پہلے حدود جانچیں

ہوسٹڈ ایجنٹ کے بہت سے فیچرز دونوں ہوسٹنگ اختیارات پر یکساں کام کرتے ہیں، لیکن سب نہیں۔ منصوبہ بندی کریں
ان اختلافات کو مدنظر رکھتے ہوئے (دسمبر 2026 کے پیش نظارہ کے مطابق صورت حال؛ ہمیشہ دوبارہ جانچیں
[فیچر کی دستیابی کا مضمون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**پیش نظارہ میں معاون نہیں:**

- **سورس کوڈ سے تعینات کرنا.** سبق 4 کا `azure.yaml` استعمال کرتا ہے `codeConfiguration`۔ AKS پر آپ
  کو خود ایک **کنٹینر امیج** فراہم کرنی ہوگی، اسی لیے اس سبق میں اپنا
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot اور Teams پر براہِ راست شائع کرنا۔
- سیشن کمپیوٹ کمانڈز اور ظاہر کردہ سیشن پورٹس۔
- ایگریس کے لیے Azure Policy گورننس، اسٹارٹ اپ میموری اسنیپ شاٹس اور نجی اسکل کیٹلاگ۔
- وہ **Microsoft Copilot ہارنس**. پرامپٹ ایجنٹس کے لیے ایک رن ٹائم ہے (دیکھیں
  [سبق 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ، اس لیے یہ یہاں لاگو نہیں ہوتا۔

**دستیاب، مگر اختلافات کے ساتھ:**

- بیک وقت سیشنز کا انحصار **آپ کے نوڈ پول کی گنجائش پر ہے**, پلیٹ فارم کی کسی مقررہ حد پر نہیں۔
- نیٹ ورک ایگریس پالیسی دستیاب ہے، سوائے سیکرٹ پر مبنی ہیڈرز کے۔
- Terraform بطور **خود مختار** Terraform کام کرتا ہے، لیکن `azd`.
- کے ذریعے نہیں۔ فریقِ ثالث کی رجسٹریاں (JFrog، Harbor) Kubernetes کریڈینشل پرووائیڈر کے ذریعے کام کرتی ہیں جسے آپ
  نوڈز پر نصب کرتے ہیں۔

**معلوم مسئلہ:** جاپان ویسٹ، پولینڈ سینٹرل، سوئٹزرلینڈ ویسٹ، یوکے ویسٹ اور ویسٹ سینٹرل US میں،
Foundry سے آپ کے کلسٹر تک ٹریفک **عوامی** نیٹ ورک استعمال کرتا ہے، چاہے حسبِ ضرورت ورچوئل
نیٹ ورک موجود ہو۔

---

## 4. مرحلہ 1: اپنا کلسٹر جانچیں

جو کلسٹر تقریباً درست ہو وہ دیر سے اور آہستہ ناکام ہوتا ہے۔ پیش نظارہ کے لیے مخصوص سیٹنگز درکار ہیں، اس لیے
انہیں پہلے جانچیں۔ اس سبق میں [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)شامل ہے، ایک چھوٹا سا ٹول جو
کے آؤٹ پٹ کو پڑھتا ہے `az aks show` اور ہر دستاویزی تقاضے کو درج ذیل میں سے ایک قرار دیتا ہے: **PASS**, **FAIL**
یا **WARN**.

| شعبہ | تقاضا |
|---|---|
| کلسٹر | AKS **Standard** (Automatic نہیں)، Kubernetes **1.31 یا اس کے بعد کا ورژن**, منظم شناخت (سروس پرنسپل نہیں) |
| نیٹ ورکنگ | **Azure CNI Overlay** یا **Azure CNI Pod Subnet**, کے ساتھ **نیٹ ورک پالیسی** فعال ہو (kubenet اور Azure CNI Node Subnet ناکام ہوں گے) |
| شناخت | **OIDC issuer** اور **Workload Identity** فعال ہوں |
| ایجنٹ پول | ایک مختص **User** پول، جو **Azure Linux** پر ہو اور اس میں **`KataVmIsolation`**, کم از کم ایک نوڈ، نوڈ امیج `AKSAzureLinux-V3katagen2-202608.14.0` یا اس کے بعد کا ورژن، اور لیبل ہو `agents.ai.azure.com/sandbox-node=true` |
| حالت | کلسٹر **اور** ایجنٹ پول دونوں یہ رپورٹ کریں `Succeeded` |
| ریجن | کلسٹر اسی **ریجن** میں ہو جس میں Foundry اکاؤنٹ ہے، اور اسی سبسکرپشن میں |

اسے اپنے کلسٹر پر چلائیں (صرف پڑھنے کی رسائی، یہ صرف `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

یا محفوظ شدہ آؤٹ پٹ پر چلائیں، بالکل Azure تک رسائی کے بغیر:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

یہاں چند غلطیوں والے کلسٹر کی مثال ہے (یہ ایک مصنوعی مثال ہے):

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

ایگزٹ کوڈ `0` تب ہوتا ہے جب کوئی چیز ناکام نہ ہو، `1` جب کوئی تقاضا ناکام ہو، اور `2` جب کلسٹر
کو پڑھا نہ جا سکے؛ اس لیے آپ اسے پائپ لائن میں استعمال کر سکتے ہیں۔ یہ کبھی سبسکرپشن یا وسائل کی IDs پرنٹ نہیں کرتا۔

> **کامیاب نتیجہ ضروری ہے، مگر کافی نہیں.** یہ ٹول نیٹ ورکنگ اور
> فائر وال کے قواعد، اجازتوں، کوٹے یا پیش نظارہ کی فعالیت کو نہیں جانچتا۔

مطابقت رکھنے والا کلسٹر نہیں ہے؟ سرکاری نمونہ ریپوزٹری،
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
میں ایک `provision_aks` اسکرپٹ شامل ہے جو کلسٹر بناتا ہے (Azure CNI Overlay، OIDC، Workload Identity
اور Kata سینڈ باکس پول)۔ اسے پہلے `-Apply` کے بغیر چلائیں تاکہ منصوبے کا پہلے جائزہ لے سکیں، پھر
نتیجے پر پری فلائٹ چلائیں۔

---

## 5. مرحلہ 2: نیٹ ورکنگ اور اجازتوں کی منصوبہ بندی کریں

Foundry کو آپ کے کلسٹر تک پہنچنا چاہیے اور آپ کے ایجنٹس کو اپنی انحصاری چیزوں تک۔ ان مراحل پر عمل کریں
[نیٹ ورک اور فائر وال کے قواعد](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**اس سے پہلے کہ** آپ پروویژن کریں۔ اکثر اہمیت رکھنے والے نکات یہ ہیں:

- **ان باؤنڈ.** Foundry کلسٹر میں موجود `foundry-router` سروس تک پہنچتا ہے۔ نجی
  نیٹ ورکنگ کے ساتھ، Foundry کے مختص کردہ سب نیٹ سے TCP 443 کی اجازت دیں (ایک `/27` یا اس سے بڑا سب نیٹ
  کو مختص کیا گیا ہو `Microsoft.App/environments`) اس کے اندرونی لوڈ بیلینسر تک۔ اگر آپ کا Foundry
  اکاؤنٹ نجی ورچوئل نیٹ ورک انجیکشن استعمال نہیں کرتا (اور نیچے درج معلوم مسئلے والے ریجنز میں ہے),
  تو Foundry **عوامی** لوڈ بیلینسر استعمال کرتا ہے: اس کے IP پر TCP 443 کی اجازت دیں
  `AzureMachineLearning` سروس ٹیگ (`AzureCloud` کے ذریعے East US 2 اور Sweden Central میں)، اور اس کے آگے TLS ختم کرنے والا
  پراکسی یا ویب ایپلیکیشن فائر وال نہ لگائیں۔
- **آؤٹ باؤنڈ.** AKS ایکسٹینشن، Microsoft Container Registry، Microsoft Entra ID،
  اپنی رجسٹری، سیشن اسنیپ شاٹ اسٹوریج، ٹیلی میٹری اور اپنے Foundry اینڈ پوائنٹس کی اجازت دیں۔ لاگو نہ کریں
  AKS کنٹرول پلین، Microsoft Container Registry یا Entra سائن اِن پر TLS معائنہ۔
- **ان اینڈ پوائنٹس کو مسدود کرنے سے پروویژننگ یا ایکسٹینشن اپ ڈیٹس کا وقت ختم ہو سکتا ہے**, اس لیے ایک
  رکی ہوئی `azd provision` اکثر فائر وال کا مسئلہ ہوتی ہے۔

---

## 6. مرحلہ 3: ایجنٹ اور مینی فیسٹ پڑھیں

نمونہ دانستہ طور پر چھوٹا رکھا گیا ہے تاکہ **ہوسٹنگ** سبق کا موضوع ہو، ایجنٹ نہیں۔

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ایک معمول کا Microsoft Agent Framework ایجنٹ ہے جسے
`ResponsesHostServer`چلاتا ہے، بالکل سبق 4 کی طرح۔ واحد اضافہ ایک ٹول
`describe_runtime`ہے جو اس عمل کے بارے میں حقائق بتاتا ہے جو (ہوسٹ کا نام، Python ورژن
کا جواب دے رہا ہے اور یہ کہ آیا Kubernetes سروس متغیرات موجود ہیں)۔ ہدایات ماڈل کو یہ رپورٹ کرنے کو کہتی ہیں
صرف وہی جو ٹول واپس کرتا ہے، اس لیے ایجنٹ کبھی *دعویٰ نہیں کرتا* کہ وہ شواہد کے بغیر AKS پر چلتا ہے۔

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** امیج بناتا ہے۔ ہوسٹڈ ایجنٹ کی امیج کو سننا چاہیے
پورٹ **8088** اور جواب دینا چاہیے `/readiness`، جیسا کہ سبق 4 کی امیج کرتی ہے۔

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** وہ مقام ہے جہاں BYO AKS ظاہر ہوتا ہے۔ تین حصے اہم ہیں:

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

- `agentHosting.clusterResourceId` بتاتا ہے `azd` کہ Foundry پروجیکٹ کو کس کلسٹر سے جوڑنا ہے۔
  اس کے بغیر، `azd` یہ کنکشن نہیں بناتا۔ (اگر آپ Foundry ریسورس
  Azure پورٹل میں بناتے ہیں اور **Connected AKS cluster**, منتخب کرتے ہیں تو
  یہ بلاک ہٹا دیں۔)
- `docker` کے ساتھ `remoteBuild: true` ایک **کنٹینر**. کو تعینات کرتا ہے۔ کوئی `codeConfiguration`,
  موجود نہیں، کیونکہ AKS پر سورس سے تعیناتی کی سہولت نہیں ہے۔
- ماڈل کی تعیناتی `gpt-5.1`ہے، جو کورس کا معیاری طریقہ ہے۔ Microsoft کا سرکاری نمونہ
  `gpt-oss-120b` استعمال کرتا ہے اور اس کے لیے کلائنٹ لائبریریاں تبدیل کرتا ہے؛ اس نمونے میں کورس کے باقی حصوں کی طرح وہی
  `FoundryChatClient` استعمال کیا گیا ہے۔

> **نوٹ.** Foundry اکاؤنٹ اور AKS کلسٹر کا **ایک ہی ریجن** اور ایک ہی
> سبسکرپشن میں ہونا ضروری ہے۔ اسے `AZURE_LOCATION` کلسٹر کے ریجن پر سیٹ کریں۔

---

## 7. مرحلہ 4: وسائل تیار کریں اور تعینات کریں

یہ کمانڈز `lesson-8-hosted-agents-on-aks`سے چلائیں۔ ان سے قابلِ بل وسائل بنتے ہیں۔
پلیس ہولڈرز کو اپنی اقدار سے بدلیں اور **انہیں کبھی بھی کمیٹ نہ کریں**; `azd` ماحولیاتی اقدار کو
git میں نظر انداز کیے گئے `.azure/` فولڈر میں محفوظ کرتا ہے۔

**1. اس شیل میں پری ویو فعال کریں جہاں `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. ایک ماحول بنائیں اور اسے اپنے کلسٹر سے منسلک کریں:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry (اکاؤنٹ، پروجیکٹ، ماڈل اور AKS کنکشن فراہم کریں)، پھر ایجنٹ تعینات کریں:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

اس وقت آگے بڑھیں جب JSON میں `instance_identity.principal_id`موجود ہو۔ یہ **ایجنٹ کی مثال
کی شناخت** ہے، جو مرحلہ 2 سے حاصل ہوئی ہے۔

**4. ایجنٹ کو ماڈل تک رسائی دیں.** ایکسٹینشن یہ کردار آپ کی طرف سے تفویض نہیں کرتی۔ استعمال کریں
ایجنٹ کی **مثال کے** پرنسپل کو، نہ کہ ہوسٹنگ یا ورک لوڈ شناخت کو، اور اس کا دائرہ اس
Foundry اکاؤنٹ تک محدود رکھیں جہاں ماڈل تعینات ہے:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. تیاری کی حالت جانچیں اور ایجنٹ سے بات کریں:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

دوسرے جواب میں `ORCHID`شامل ہونا چاہیے، جس سے ظاہر ہوتا ہے کہ Foundry سیشن نے
گفتگو برقرار رکھی۔ `azd ai agent doctor` ماڈل کالز کی جانچ نہیں کرتا، اس لیے invoke ہی اصل آزمائش ہے۔
کردار کی تفویض نافذ ہونے میں چند منٹ لگ سکتے ہیں؛ اگر پہلی کال میں
اجازت سے متعلق خرابی آئے تو انتظار کریں اور دوبارہ کوشش کریں۔

---

## 8. مرحلہ 5: تصدیق اور آپریشن

یہ دیکھنے کے لیے **صرف پڑھنے والے** کمانڈز استعمال کریں کہ Foundry نے آپ کا ایجنٹ کیسے رکھا ہے۔ Foundry ان
وسائل کا انتظام کرتا ہے، اس لیے صرف دیکھیں، تبدیلی نہ کریں۔

Kubernetes کے تینوں ٹولز (`az aks get-credentials`, `kubelogin` اور `kubectl`) سب کو
ایک ہی **kubeconfig فائل استعمال کرنی چاہیے۔**. اس سبق میں ایک مخصوص فائل استعمال کی گئی ہے تاکہ کمانڈز آپ کے
دوسرے کلسٹر سیاق و سباق تبدیل نہ کر سکیں، اور `KUBECONFIG` سیٹ کیا گیا ہے تاکہ ہر ٹول اسے تلاش کر سکے۔ ماحولیاتی متغیر
صرف موجودہ شیل تک برقرار رہتا ہے، اس لیے یہ تمام کمانڈز ایک ہی سیشن میں چلائیں۔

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

نیمن اسپیس کی فہرست میں `foundry-system` اور اپنے پروجیکٹ کا نیمن اسپیس تلاش کریں۔
`foundry-router` سروس پر لوڈ بیلنسر کا IP ہونا چاہیے، (نہیں `<pending>`) ، اور اس کا پوڈ
ہونا چاہیے `Ready`۔ `.azure/` فولڈر git میں نظر انداز کیا گیا ہے، اس لیے kubeconfig کبھی کمیٹ میں شامل نہیں ہوگی۔

ایجنٹ کے اپنے لاگز، Foundry کے ذریعے، اس سیشن ID کو استعمال کرتے ہوئے پڑھیں جو `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS پر مشاہدہ پذیری کی دو پرتیں ہیں۔ Foundry ریکارڈ کرتا ہے **سروس کی جانب سے انووکیشن ٹریسز** اس
Application Insights ریسورس میں جو آپ کے پروجیکٹ سے منسلک ہے۔ **آپ** نوڈ،
Kubernetes، نیٹ ورک، رجسٹری اور اسٹوریج کی صحت، اور اپنے زیرِ استعمال کسی بھی OpenTelemetry کلیکٹر کے ذمہ دار ہیں۔

**مسائل کا ازالہ**

| علامت | جانچیں |
|---|---|
| `azd provision` یا ایکسٹینشن کی تنصیب کا عمل وقت ختم ہونے پر ناکام ہو جاتا ہے | AKS ایکسٹینشن اور Microsoft Container Registry کے اینڈپوائنٹس کے لیے آؤٹ باؤنڈ قواعد |
| `azd provision` اجازت کی خرابی کے ساتھ ناکام ہوتا ہے | آپ کو Owner، یا Contributor کے ساتھ Role Based Access Control Administrator درکار ہے۔ بصورت دیگر کسی منتظم سے کہیں کہ وہ [وسائل دستی طور پر تیار کرے](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| انووک ماڈل کی اجازت کی خرابی کے ساتھ ناکام ہوتا ہے | کردار **ایجنٹ کی مثال کے** پرنسپل کو تفویض کیا گیا ہے اور اس کا دائرہ **ماڈل ہوسٹ کرنے والے اکاؤنٹ**; تک محدود ہے؛ اس کے نافذ ہونے کا انتظار کریں |
| ابھی تک `instance_identity.principal_id` نہیں ہے | تعیناتی ابھی مکمل نہیں ہوئی۔ انتظار کریں، پھر دوبارہ چلائیں `azd ai agent show --output json` اور `azd ai agent doctor` |
| Foundry کلسٹر تک نہیں پہنچ سکتا | `foundry-router` پر لوڈ بیلنسر کا IP موجود ہے، اِن باؤنڈ قاعدہ اس سے میل کھاتا ہے، اور ریجن معلوم مسائل کی فہرست میں شامل نہیں |
| AKS کی ترتیب کو `azd` | نے نہیں پہچانا `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` آپ نے **اس** شیل میں سیٹ کیا ہے، اور آپ کی `microsoft.foundry` ایکسٹینشن BYO AKS کو سپورٹ کرتی ہے (سرکاری نمونے میں درج ہے کہ معیاری بنڈل میں شاید ابھی پری ویو کی صلاحیت شامل نہ ہو) |
| `kubectl` غلط کلسٹر دکھاتا ہے یا آپ سے سائن اِن کرنے کو کہتا ہے | `KUBECONFIG` اس سبق کی فائل کی طرف اشارہ کرتا ہے **اس شیل میں**. چلائیں `kubectl config current-context`، پھر چلائیں `kubelogin convert-kubeconfig -l azurecli` دوبارہ |

مزید تفصیلی تشخیص کے لیے سرکاری
[مسائل کے ازالے کی رہنما](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
دیکھیں۔

پل ریکویسٹ کے جائزے کے گیٹس، اسموک ٹیسٹس اور ایجنٹ ورژنز کی مرحلہ وار ترویج کے لیے دیکھیں
[سبق 13: ایجنٹس کے لیے CI/CD](../lesson-13-agent-cicd/README.md).

پل ریکویسٹ کے جائزے کے گیٹس، اسموک ٹیسٹس اور ایجنٹ ورژنز کی مرحلہ وار ترویج کے لیے دیکھیں
[سبق 13: ایجنٹس کے لیے CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. صفائی

AKS نوڈز، رجسٹری، اسٹوریج اور ماڈل کی تعیناتی پر اس وقت تک لاگت آتی رہے گی جب تک آپ انہیں حذف نہیں کر دیتے۔
کام مکمل ہونے پر اپنی تنظیم کے منظور شدہ طریقۂ کار پر عمل کریں، مثلاً وہ
ریسورس گروپ حذف کر دیں جس میں Foundry کے وسائل موجود ہیں:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

اگر آپ نے یہ AKS کلسٹر اس سبق کے لیے بنایا تھا تو اسے الگ سے حذف کریں، اور مقامی
kubeconfig بھی ہٹا دیں تاکہ کلسٹر کی کوئی اسناد باقی نہ رہیں۔ ایسے وسائل حذف نہ کریں جن کے آپ مالک نہیں ہیں۔

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## آف لائن حصوں کی جانچ کریں

ریپوزٹری کی جڑ سے:

```bash
python -m unittest -v tests.test_aks_hosting
```

ٹیسٹس ہر پیشگی شرط (اور یہ کہ ہر ایک ناکام ہو سکتی ہے)کی جانچ کرتے ہیں؛ نیز Azure CLI اور
ARM REST پراپرٹی کے ناموں، رپورٹ میں ریسورس IDs کبھی ظاہر نہ ہونے، مینی فیسٹ کی شرائط
(کہ AKS منسلک ہو، کنٹینر تعینات ہو، کوئی `codeConfiguration`)نہ ہو، اور ایجنٹ شروع ہو کر جواب دے
`/readiness` کی جانچ اِن پروسیس میں کرتے ہیں۔ CI میں `azd ai agent doctor --local-only` مینی فیسٹ پر بھی چلتا ہے۔

---

## عملی مشقیں

1. **غلطی تلاش کریں.** کا آؤٹ پٹ محفوظ کریں `az aks show` کسی ٹیسٹ کلسٹر کے لیے اور پری فلائٹ چلائیں۔
   ہر ناکام جانچ کو درست کریں، یا وضاحت کریں کہ موجودہ کلسٹر میں اسے کیوں تبدیل نہیں کر سکتے۔
2. **ہوسٹنگ کا انتخاب کریں.** کے لیے (الف) ہیکاتھون ڈیمو، (ب) ایسا بینک جس کی پالیسی کے مطابق تمام کمپیوٹنگ
   اس کی اپنی سبسکرپشن کے Kubernetes میں ہونی چاہیے، اور (ج) ایسی ٹیم جس کے پاس Kubernetes کی مہارت نہیں، طے کریں کہ
   Foundry کے زیرِ انتظام ہوسٹنگ اور اپنے AKS کلسٹر میں سے کیا منتخب کرنا ہے، اور اپنے انتخاب کا جواز دیں۔
3. **مینی فیسٹ پڑھیں.** میں `azure.yaml`وہ سطر تلاش کریں جو طے کرتی ہے کہ ایجنٹ کہاں چلتا ہے۔ اگر آپ اسے حذف کر دیں تو اسی
   کے ساتھ کیا `azure.yaml` ہوگا؟
4. **شناختوں کا نقشہ بنائیں.** ہر مرحلے کے لیے (امیج کھینچنے، سیشن کا اسنیپ شاٹ لینے، ماڈل کال کرنے،
   Foundry ایکسٹینشن انسٹال کرنے)کے عمل کو انجام دینے والی شناخت بتائیں۔
5. **سبق 4 کے ایجنٹ کو تبدیل کریں.** سبق 4 کی `azure.yaml` میں آپ کو کیا تبدیل کرنا ہوگا تاکہ
   اس کے ایجنٹ کو AKS پر تعینات کیا جا سکے، اور سبق 4 کی کون سی خصوصیات آپ کھو دیں گے؟

---

## وسائل

- [اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹ (پری ویو)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [فوری آغاز: AKS پر ہوسٹڈ ایجنٹ تعینات کریں (پری ویو)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [پیشگی شرائط اور AKS کے تقاضے (پری ویو)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [آرکیٹیکچر اور وسائل (پری ویو)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [خصوصیات کی دستیابی اور حدود (پری ویو)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS کے لیے نیٹ ورک اور فائر وال کے قواعد ترتیب دیں (پری ویو)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹس کے لیے وسائل دستی طور پر تیار کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹس کے مسائل کا ازالہ کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [سرکاری نمونہ: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service میں ہوسٹڈ ایجنٹس](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service کی دستاویزات](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->