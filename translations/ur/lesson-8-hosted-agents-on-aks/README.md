# سبق 8: اپنے AKS کلسٹر پر ہوسٹ کیے گئے ایجنٹس (پیش نظارہ)

گزشتہ [سبق 4](../lesson-4-agentdeployment/README.md) میں آپ نے ایک ہوسٹڈ ایجنٹ تعینات کیا اور Microsoft
Foundry نے اسے آپ کے لیے چلایا۔ اگلے [سبق 5](../lesson-5-hosted-agents-production/README.md) میں آپ نے
سیکھا کہ اس کی نگرانی کیسے کرنی ہے۔ بہت سی ٹیموں کے لیے یہیں رکنا درست ہوتا ہے۔

کچھ اداروں کی ایک اضافی ضرورت ہوتی ہے: **ایجنٹ کے ورک لوڈز لازماً
Kubernetes کی اس حد کے اندر چلنے چاہییں جسے وہ پہلے سے چلا رہے ہیں**, اپنی نیٹ ورکنگ، پالیسیوں، نگرانی اور
صلاحیت کی منصوبہ بندی کے ساتھ۔ Foundry کا **اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹ** فیچر، جسے
**اپنا AKS خود لائیں (BYO AKS)**, بھی کہا جاتا ہے، اسی صورت کے لیے بنایا گیا ہے۔ آپ کا ایجنٹ ایک Azure
Kubernetes Service (AKS) کلسٹر پر چلتا ہے جس کے مالک آپ ہیں، اور **Foundry Agent Service وہ جگہ رہتی ہے جہاں سے
آپ اسے تعینات، ورژن کنٹرول اور چلاتے ہیں**.

> **پیش نظارہ.** اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹ عوامی **پیش نظارے**. میں ہے۔
> [Microsoft Azure کے پیش نظاروں کے اضافی استعمال کی شرائط](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> لاگو ہوتی ہیں، فیچرز تبدیل ہو سکتے ہیں، اور Microsoft کے اپنے نمونے کو *نہیں* ایک
> پروڈکشن کے لیے تیار ٹیمپلیٹ قرار دیا گیا ہے۔ اس کے لیے ایسی سبسکرپشن اور ریجن بھی درکار ہے جو اس
> پیش نظارے کے لیے فعال ہوں۔ AKS نوڈز، ماڈل کی تعیناتی، کنٹینر رجسٹری، اسٹوریج اور ٹیلی میٹری، سب پر
> **Azure کے اخراجات آتے ہیں**.

> **اس ریپوزٹری میں کیا توثیق شدہ ہے.** اس سبق کے پری فلائٹ ٹول، نمونہ ایجنٹ،
> مانیفیسٹ اور ٹیسٹس کی آف لائن CI چیکس کے ذریعے جانچ کی گئی ہے، اور Azure اکاؤنٹ کی ضرورت نہیں۔
> کنٹینر امیج مقامی طور پر بنائی گئی: `/readiness` نے HTTP 200 واپس کیا اور Docker کی ہیلتھ
> چیک کامیاب رہا۔ GitHub پر ہوسٹ کیا گیا ورک فلو ابھی نہیں چلا۔
> فراہم کاری، تعیناتی اور کلسٹر کی توثیق کے مراحل Microsoft Learn اور
> سرکاری نمونے کی پیروی کرتے ہیں، لیکن اس کورس نے انہیں **شروع سے آخر تک نہیں چلایا**: ان کے لیے پیش نظارے کے لیے فعال
> سبسکرپشن اور قابلِ بلنگ AKS نوڈز درکار ہیں۔ خاص طور پر، `gpt-5.1` کے ساتھ تعیناتی
> `FoundryChatClient` اس کورس کا انتخاب ہے؛ سرکاری نمونے میں `gpt-oss-120b`استعمال ہوتا ہے۔ کسی فیچر کے مطابق منصوبہ بندی سے پہلے موجودہ حالت کے لیے
> [فیچر کی دستیابی کا مضمون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> دیکھیں۔

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- فیصلہ کریں کہ ایجنٹ کو کب **اپنے AKS کلسٹر پر ہوسٹ کرنا ہے** اور کب Foundry کے زیرِ انتظام ہوسٹنگ استعمال کرنی ہے۔
- وضاحت کریں کہ **کون کیا چلاتا ہے** (Foundry، آپ اور Azure) اور کون سی **شناختیں** شامل ہوتی ہیں۔
- پیش نظارے کی ان **حدود** کی فہرست بنائیں جو تعمیر سے پہلے آپ کے ڈیزائن پر اثر انداز ہوتی ہیں۔
- **AKS کلسٹر کو** قابلِ عمل پری فلائٹ ٹول کے ذریعے دستاویزی تقاضوں کے مطابق جانچیں۔
- ایک `azure.yaml` پڑھیں جو Foundry پروجیکٹ کو کلسٹر سے جوڑتا اور ایک **کنٹینر**
  ہوسٹڈ ایجنٹ تعینات کرتا ہے۔
- ایجنٹ تعینات کریں، اسے چلائیں اور اس کی نگرانی کریں، اور جانیں کہ کن حصوں کی نگرانی آپ کو خود کرنی ہے۔

---

## پیشگی تقاضے

1. مکمل کیا ہوا [سبق 4](../lesson-4-agentdeployment/README.md) (آپ جانتے ہیں کہ ہوسٹڈ ایجنٹ کیا ہوتا ہے)
   اور [سبق 5](../lesson-5-hosted-agents-production/README.md).
2. ایک Azure سبسکرپشن اور ایسا ریجن جو **BYO AKS پیش نظارے کے لیے فعال ہو**. تاکہ Foundry کو
   معاون شناختیں اور رول اسائنمنٹس بنانے کی اجازت ملے، آپ کے اکاؤنٹ کو سبسکرپشن پر **Owner**, یا
   **Contributor** کے ساتھ **Role Based Access Control Administrator**, کا رول درکار ہے۔
   ایک منتظم انہیں پہلے سے فراہم کر سکتا ہے؛ دیکھیے
   [وسائل کو دستی طور پر پہلے سے تیار کرنا](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. ایک `gpt-5.1` Global Standard تعیناتی اور AKS ایجنٹ نوڈ پول کے لیے کوٹہ۔
4. مقامی ٹولز: Azure CLI، **Azure Developer CLI (`azd`) 1.27.1 یا بعد کا ورژن**, Python 3.13،
   `kubectl` اور Azure `kubelogin`.
5. پیش نظارہ جن ایکسٹینشنز کا استعمال کرتا ہے:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

اس سبق کے آف لائن حصوں، یعنی (پری فلائٹ ٹول اور ٹیسٹس، کے لیے) آپ کو صرف کورس کی
ریپوزٹری کی جڑ میں موجود انحصارات درکار ہیں (`python -m pip install -r requirements.txt`).

---

## 1. ایجنٹس کو اپنے AKS کلسٹر پر کیوں ہوسٹ کریں؟

اسے یہ انتخاب سمجھیں کہ **کمپیوٹنگ کہاں چلتی ہے**. ایجنٹ کا کوڈ، Responses پروٹوکول اور
ایجنٹ کو چلانے کا طریقہ وہی رہتا ہے۔ صرف بنیادی مشینوں کی ملکیت بدلتی ہے۔

| انتخاب کریں... | جب |
|---|---|
| **Foundry کی زیرِ انتظام ہوسٹنگ** (اسباق 4 اور 5) | آپ کم سے کم آپریشنل کام چاہتے ہیں۔ Microsoft ہوسٹنگ کا بنیادی ڈھانچہ چلاتا ہے۔ یہ طے شدہ انتخاب ہے اور اس میں سب سے زیادہ فیچرز ہیں۔ |
| **آپ کا اپنا AKS کلسٹر** (یہ سبق) | پالیسی کے مطابق ورک لوڈز آپ کی Kubernetes حدود میں چلنے چاہییں؛ آپ کے پاس پہلے ہی AKS گورننس، نیٹ ورکنگ، نگرانی اور صلاحیت کے طریقۂ کار ہیں؛ یا آپ کو ایجنٹ کی کمپیوٹنگ کے لیے صارف کے زیرِ انتظام نیٹ ورکنگ، شناختوں، اسٹوریج اور رجسٹری کی ضرورت ہے۔ |

ذمہ داری **مشترکہ ہے**:

| Microsoft سنبھالتا ہے | آپ سنبھالتے ہیں |
|---|---|
| Foundry Agent Service اور اس کے APIs | AKS کلسٹر، نوڈ پولز، Kubernetes ورژنز اور نوڈ امیجز |
| اپنے کلسٹر میں انسٹال کیے گئے Foundry اجزا کی تعیناتی اور اپ ڈیٹ | ورچوئل نیٹ ورکس، DNS، روٹس، فائر والز اور نجی اینڈ پوائنٹس |
| ایجنٹ کی آرکسٹریشن اور توثیق شدہ انوکیشن کی روٹنگ | منظم شناختیں، رول اسائنمنٹس، اسٹوریج اور Azure Container Registry |
| Foundry سروس کی صحت | ایجنٹ کا کوڈ، کنٹینر امیجز، کلسٹر کی گنجائش اور آپ کی اپنی نگرانی |

> **اہم نکتہ:** BYO AKS **آپریشنز** آپ کے سپرد کرتا ہے۔ اگر آپ کی ٹیم میں کوئی نوڈ
> امیجز کو پیچ کرنے اور نوڈ پولز کا سائز مقرر کرنے کا کام نہیں کرنا چاہتا تو Foundry کی زیرِ انتظام ہوسٹنگ ہی استعمال کریں۔

---

## 2. یہ کیسے کام کرتا ہے

Foundry ہی **سروس کا داخلی نقطہ**. رہتا ہے۔ ایجنٹ آپ کے کلسٹر میں ایک
مخصوص، سینڈ باکس شدہ نوڈ پول میں Kubernetes ورک لوڈ کے طور پر چلتا ہے۔ Foundry کے انسٹال کردہ اجزا (ایک AKS ایکسٹینشن)
ایجنٹ کی تعیناتیوں کو Kubernetes وسائل میں بدلتے اور درخواستیں ان تک پہنچاتے ہیں۔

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

پانچ شناختیں ذمہ داریوں کو الگ رکھتی ہیں۔ یہ جاننا کہ کون سی شناخت کیا ہے،
ڈیبگنگ میں کئی گھنٹے بچاتا ہے:

| شناخت | مقصد |
|---|---|
| **آپ (آپریٹر)** | ہوسٹنگ کنفیگریشن بناتے اور ایجنٹس تعینات کرتے ہیں۔ چلتا ہوا ایجنٹ اسے استعمال نہیں کرتا۔ |
| **ہوسٹنگ کی منظم شناخت** | Foundry اسے آپ کے کلسٹر میں Foundry اجزا انسٹال اور منظم کرنے کے لیے استعمال کرتا ہے۔ |
| **ورک لوڈ کی منظم شناخت** | ایجنٹ ورک لوڈز اسے سیشن اسنیپ شاٹ اسٹوریج تک رسائی کے لیے استعمال کرتے ہیں۔ |
| **AKS kubelet شناخت** | جب نوڈ Azure Container Registry سے آپ کی ایجنٹ امیج کھینچتا ہے تو یہ اس کی توثیق کرتی ہے۔ ایجنٹ کنٹینر خود اپنی امیج نہیں کھینچتا۔ |
| **ایجنٹ انسٹینس کی شناخت** | تعینات کیے گئے ایجنٹ کی اپنی شناخت۔ اسے آپ کے **ماڈل**. |

تک رسائی درکار ہے۔ ایجنٹ سیشنز کو ہر سیشن کی ہوم ڈائریکٹری محفوظ کر کے معطل اور بحال کیا جاتا ہے، جو ایک
اسٹوریج اکاؤنٹ **میں محفوظ ہوتی ہے جس کے مالک آپ ہیں۔**. Microsoft اس کے مواد کو منظم کرتا ہے، جو تبدیل یا حذف ہو سکتا ہے
بغیر اطلاع کے۔ اسے پلیٹ فارم کی حالت سمجھیں، اپنے ڈیٹا کی جگہ نہیں۔

مکمل [آرکیٹیکچر مضمون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
میں نیٹ ورک فلو، اندرونی TLS اور سرٹیفکیٹ ہینڈلنگ پڑھیے۔

---

## 3. تعمیر سے پہلے حدود جانچیں

ہوسٹڈ ایجنٹ کے بہت سے فیچرز دونوں ہوسٹنگ اختیارات پر یکساں کام کرتے ہیں، لیکن سب نہیں۔ ان
فرقوں کو مدنظر رکھ کر منصوبہ بنائیں (دسمبر 2026 کے پیش نظارے کی حالت کے مطابق؛ ہمیشہ
[فیچر کی دستیابی کے مضمون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**میں دوبارہ جانچیں۔:**

- **پیش نظارے میں معاونت یافتہ نہیں.** سبق 4 کا `azure.yaml` استعمال کرتا ہے `codeConfiguration`۔ AKS پر آپ کو
  خود **کنٹینر امیج** فراہم کرنی ہوتی ہے، اسی لیے اس سبق میں اپنا
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot اور Teams پر براہِ راست اشاعت۔
- سیشن کمپیوٹنگ کے کمانڈز اور ظاہر کیے گئے سیشن پورٹس۔
- ایگریس کے لیے Azure Policy گورننس، اسٹارٹ اپ میموری اسنیپ شاٹس اور نجی اسکل کیٹلاگ۔
- ‏ **Microsoft Copilot ہارنس**. پرومپٹ ایجنٹس کے لیے ایک رن ٹائم ہے (دیکھیے
  [سبق 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  لہٰذا یہ یہاں لاگو نہیں ہوتا۔

**دستیاب، مگر کچھ فرق کے ساتھ:**

- بیک وقت سیشنز کا انحصار **آپ کے نوڈ پول کی گنجائش پر ہوتا ہے**, کسی مقررہ پلیٹ فارم حد پر نہیں۔
- نیٹ ورک ایگریس پالیسی دستیاب ہے، سوائے خفیہ معلومات پر مبنی ہیڈرز کے۔
- Terraform بطور **اسٹینڈ الون** Terraform کام کرتا ہے، لیکن اس کے ذریعے نہیں `azd`.
- تیسرے فریق کی رجسٹریاں (JFrog، Harbor) ایک Kubernetes کریڈینشل پرووائیڈر کے ذریعے کام کرتی ہیں جسے آپ
  نوڈز پر انسٹال کرتے ہیں۔

**معلوم مسئلہ:** Japan West، Poland Central، Switzerland West، UK West اور West Central US میں،
Foundry سے آپ کے کلسٹر تک ٹریفک **عوامی** نیٹ ورک سے گزرتی ہے، چاہے حسبِ ضرورت ورچوئل
نیٹ ورک ہو۔

---

## 4. مرحلہ 1: اپنا کلسٹر جانچیں

جو کلسٹر تقریباً درست ہو، وہ دیر سے اور آہستہ ناکام ہوتا ہے۔ پیش نظارے میں مخصوص ترتیبات درکار ہیں، اس لیے
پہلے انہیں جانچیں۔ اس سبق میں [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)شامل ہے، ایک چھوٹا ٹول جو
کی آؤٹ پٹ پڑھتا ہے `az aks show` اور ہر دستاویزی تقاضے کو اس طرح رپورٹ کرتا ہے: **PASS**, **FAIL**
یا **WARN**.

| شعبہ | تقاضا |
|---|---|
| کلسٹر | AKS **Standard** (Automatic نہیں)، Kubernetes **1.31 یا بعد کا ورژن**, منظم شناخت (سروس پرنسپل نہیں) |
| نیٹ ورکنگ | **Azure CNI Overlay** یا **Azure CNI Pod Subnet**, کے ساتھ **نیٹ ورک پالیسی** فعال ہو (kubenet اور Azure CNI Node Subnet ناکام ہوتے ہیں) |
| شناخت | **OIDC issuer** اور **Workload Identity** فعال ہوں |
| ایجنٹ پول | ایک مخصوص **User** پول، جو **Azure Linux** پر ہو، **`KataVmIsolation`**, کم از کم ایک نوڈ اور نوڈ امیج `AKSAzureLinux-V3katagen2-202608.14.0` یا بعد کا ورژن، اور لیبل `agents.ai.azure.com/sandbox-node=true` |
| حالت | کلسٹر **اور** ایجنٹ پول دونوں یہ حالت رپورٹ کریں `Succeeded` |
| ریجن | کلسٹر **اسی ریجن** میں ہو جس میں Foundry اکاؤنٹ ہو، اور اسی سبسکرپشن میں ہو |

اسے اپنے کلسٹر کے خلاف چلائیں (یہ صرف پڑھنے والا ہے، صرف `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

یا محفوظ آؤٹ پٹ پر چلائیں، Azure تک رسائی کے بغیر:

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
پڑھا نہ جا سکے؛ اس لیے آپ اسے پائپ لائن میں استعمال کر سکتے ہیں۔ یہ سبسکرپشن یا وسائل کی IDs کبھی پرنٹ نہیں کرتا۔

> **کامیاب نتیجہ ضروری ہے، مگر کافی نہیں.** یہ ٹول نیٹ ورکنگ اور
> فائر وال کے قواعد، اجازتوں، کوٹے یا پیش نظارے کے فعال ہونے کی جانچ نہیں کرتا۔

مطابقت رکھنے والا کلسٹر نہیں ہے؟ سرکاری نمونہ ریپوزٹری،
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
میں ایک `provision_aks` اسکرپٹ شامل ہے جو کلسٹر بناتا ہے (Azure CNI Overlay، OIDC، Workload Identity
اور Kata سینڈ باکس پول)۔ اسے ایک بار `-Apply` کے بغیر چلائیں تاکہ پہلے منصوبے کا جائزہ لے سکیں، پھر
نتیجے پر پری فلائٹ چلائیں۔

---

## 5. مرحلہ 2: نیٹ ورکنگ اور اجازتوں کی منصوبہ بندی کریں

Foundry کو آپ کے کلسٹر تک پہنچنا چاہیے اور آپ کے ایجنٹس کو اپنی انحصاری چیزوں تک۔ ان
[نیٹ ورک اور فائر وال کے قواعد](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**پر** وسائل فراہم کرنے سے پہلے کام کریں۔ عموماً سب سے اہم نکات یہ ہیں:

- **ان باؤنڈ.** Foundry کلسٹر میں موجود `foundry-router` سروس تک پہنچتا ہے۔ نجی
  نیٹ ورکنگ میں، Foundry کے تفویض کردہ سب نیٹ سے TCP 443 کی اجازت دیں (ایک `/27` یا اس سے بڑا سب نیٹ
  جو `Microsoft.App/environments`) کے اندرونی لوڈ بیلنسر کو تفویض ہو۔ اگر آپ کا Foundry
  اکاؤنٹ نجی ورچوئل نیٹ ورک انجیکشن استعمال نہیں کرتا (اور نیچے دیے گئے معلوم مسئلے والے ریجنز میں ہے، تو),
  Foundry **عوامی** لوڈ بیلنسر استعمال کرتا ہے: اس کے IP تک TCP 443 کی اجازت
  `AzureMachineLearning` سروس ٹیگ (`AzureCloud` کے ذریعے East US 2 اور Sweden Central میں دیں)، اور اس کے سامنے
  ایسا پراکسی یا ویب ایپلیکیشن فائر وال نہ رکھیں جو TLS ختم کرے۔
- **آؤٹ باؤنڈ.** AKS ایکسٹینشن، Microsoft Container Registry، Microsoft Entra ID،
  آپ کی رجسٹری، سیشن اسنیپ شاٹ اسٹوریج، ٹیلی میٹری اور Foundry اینڈ پوائنٹس کی اجازت دیں۔
  AKS کنٹرول پلین، Microsoft Container Registry یا Entra سائن اِن پر TLS انسپیکشن نہ لگائیں۔
- **ان اینڈ پوائنٹس کو بلاک کرنے سے وسائل کی فراہمی یا ایکسٹینشن کی اپ ڈیٹس کا وقت ختم ہو سکتا ہے**, اس لیے اگر
  رکا ہوا `azd provision` ہو تو اکثر مسئلہ فائر وال میں ہوتا ہے۔

---

## 6. مرحلہ 3: ایجنٹ اور مانیفیسٹ پڑھیں

نمونہ دانستہ طور پر مختصر رکھا گیا ہے تاکہ **ہوسٹنگ** سبق کا موضوع ہو، ایجنٹ نہیں۔

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ایک عام Microsoft Agent Framework ایجنٹ ہے جسے
`ResponsesHostServer`کے ذریعے پیش کیا جاتا ہے، بالکل سبق 4 کی طرح۔ صرف ایک ٹول کا اضافہ ہے،
`describe_runtime`، جو اس عمل کے بارے میں معلومات دیتا ہے جو (میزبان کا نام، Python ورژن
اور آیا Kubernetes سروس متغیرات موجود ہیں)کا جواب دے رہا ہے۔ ہدایات ماڈل کو رپورٹ کرنے کا کہتی ہیں
صرف وہی جو ٹول واپس کرتا ہے، اس لیے ایجنٹ کبھی *دعویٰ نہیں کرتا* کہ یہ ثبوت کے بغیر AKS پر چلتا ہے۔

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** امیج بناتا ہے۔ ہوسٹڈ ایجنٹ کی امیج کو سننا چاہیے
پورٹ **8088** اور جواب دینا چاہیے `/readiness`، جیسا کہ سبق 4 کی امیج کرتی ہے۔

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** یہ وہ جگہ ہے جہاں BYO AKS سامنے آتا ہے۔ تین حصے اہم ہیں:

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

- `agentHosting.clusterResourceId` بتاتا ہے `azd` کہ Foundry پروجیکٹ کو کس کلسٹر سے منسلک کرنا ہے۔
  اس کے بغیر، `azd` یہ کنکشن قائم نہیں کرتا۔ (اگر آپ Foundry ریسورس
  Azure پورٹل میں بناتے ہیں اور **Connected AKS cluster**, منتخب کرتے ہیں، تو پورٹل کنکشن قائم کر دیتا ہے اور آپ
  اس بلاک کو ہٹا دیتے ہیں۔)
- `docker` کے ساتھ `remoteBuild: true` ایک **کنٹینر**. تعینات کرتا ہے۔ یہاں کوئی `codeConfiguration`,
  نہیں ہے کیونکہ AKS پر سورس کی تعیناتی معاونت یافتہ نہیں ہے۔
- ماڈل کی تعیناتی `gpt-5.1`ہے، جو کورس کا معیاری طریقہ ہے۔ مائیکروسافٹ کا سرکاری نمونہ
  `gpt-oss-120b` استعمال کرتا ہے اور اس کے لیے کلائنٹ لائبریریاں بدلتا ہے؛ یہ نمونہ وہی
  `FoundryChatClient` استعمال کرتا ہے جو کورس کے باقی حصے میں ہے۔

> **نوٹ.** Foundry اکاؤنٹ اور AKS کلسٹر کا **ایک ہی خطے** اور ایک ہی
> سبسکرپشن میں ہونا ضروری ہے۔ `AZURE_LOCATION` کو کلسٹر کے خطے پر سیٹ کریں۔

---

## 7. مرحلہ 4: فراہم کرنا اور تعینات کرنا

یہ کمانڈز چلائیں `lesson-8-hosted-agents-on-aks`سے۔ یہ قابلِ بل وسائل بناتے ہیں۔
پلیس ہولڈرز کو اپنی قدروں سے بدلیں اور **انہیں کبھی بھی کمٹ نہ کریں**; `azd` ماحولیاتی قدریں
Git سے نظرانداز کیے گئے `.azure/` فولڈر میں محفوظ کرتا ہے۔

**1. اس شیل میں پیش نظارہ فعال کریں جہاں `azd provision`:**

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

**3. Foundry فراہم کریں (اکاؤنٹ، پروجیکٹ، ماڈل اور AKS کنکشن)، پھر ایجنٹ تعینات کریں:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

جب JSON میں `instance_identity.principal_id`موجود ہو تو آگے بڑھیں۔ یہ **ایجنٹ کی مثال کی
شناخت ہے** مرحلہ 2 سے۔

**4. ایجنٹ کو ماڈل تک رسائی دیں.** ایکسٹینشن آپ کے لیے یہ رول تفویض نہیں کرتی۔ استعمال کریں
، یعنی **ایجنٹ کی مثال کا** پرنسپل، نہ کہ ہوسٹنگ یا ورک لوڈ کی شناخت، اور اس کا دائرہ اس
Foundry اکاؤنٹ تک محدود رکھیں جس میں ماڈل کی تعیناتی موجود ہے:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. تیاری کی حالت دیکھیں اور ایجنٹ سے بات کریں:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

دوسرے جواب میں `ORCHID`شامل ہونا چاہیے، جس سے پتا چلتا ہے کہ Foundry سیشن نے
گفتگو کو برقرار رکھا۔ `azd ai agent doctor` ماڈل کالز کی جانچ نہیں کرتا، اس لیے invoke اصل آزمائش ہے۔
رول کی تفویض کو مؤثر ہونے میں چند منٹ لگ سکتے ہیں؛ اگر پہلی کال
اجازت کی خرابی کے ساتھ ناکام ہو تو انتظار کریں اور دوبارہ کوشش کریں۔

---

## 8. مرحلہ 5: تصدیق اور آپریشن

استعمال کریں **صرف پڑھنے کے لیے** کمانڈز تاکہ دیکھ سکیں کہ Foundry نے آپ کا ایجنٹ کیسے رکھا ہے۔ Foundry ان
وسائل کا انتظام کرتا ہے، اس لیے انہیں دیکھیں مگر تبدیل نہ کریں۔

Kubernetes کے تینوں ٹولز (`az aks get-credentials`, `kubelogin` اور `kubectl`) کو لازماً استعمال کرنا چاہیے
وہی **kubeconfig فائل**. یہ سبق ایک مخصوص فائل استعمال کرتا ہے تاکہ کمانڈز آپ کے
دوسرے کلسٹر کے کانٹیکسٹس تبدیل نہ کر سکیں، اور `KUBECONFIG` کو سیٹ کرتا ہے تاکہ ہر ٹول اسے تلاش کر سکے۔ ماحولیاتی متغیر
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

نیم اسپیس کی فہرست میں `foundry-system` اور اپنے پروجیکٹ کی نیم اسپیس تلاش کریں۔
`foundry-router` سروس میں لوڈ بیلنسر کا IP ہونا چاہیے، (نہیں `<pending>`) اور اس کا پوڈ
ہونا چاہیے `Ready`۔ `.azure/` فولڈر Git سے نظرانداز کیا جاتا ہے، اس لیے kubeconfig کبھی بھی کمٹ میں شامل نہیں ہوگا۔

ایجنٹ کے اپنے لاگز Foundry کے ذریعے دیکھیں، اس سیشن ID کو استعمال کرتے ہوئے جو `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS پر مشاہدہ پذیری کی دو پرتیں ہیں۔ Foundry ریکارڈ کرتا ہے **سروس کی جانب سے انوکیشن کے ٹریسز** اس
Application Insights ریسورس میں جو آپ کے پروجیکٹ سے منسلک ہے۔ **آپ** نوڈ،
Kubernetes، نیٹ ورک، رجسٹری اور اسٹوریج کی صحت، اور اپنے زیرِ استعمال کسی بھی OpenTelemetry کلیکٹر کے ذمہ دار ہیں۔

**مسائل کا ازالہ**

| علامت | جانچ |
|---|---|
| `azd provision` یا ایکسٹینشن کی تنصیب کا عمل ٹائم آؤٹ ہو جاتا ہے | AKS ایکسٹینشن اور Microsoft Container Registry کے اینڈپوائنٹس کے لیے آؤٹ باؤنڈ قواعد |
| `azd provision` اجازت کی خرابی کے ساتھ ناکام ہوتا ہے | آپ کو Owner، یا Contributor کے ساتھ Role Based Access Control Administrator درکار ہے۔ ورنہ کسی منتظم سے کہیں کہ وہ [وسائل دستی طور پر تیار کرے](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| انووک ماڈل کی اجازت سے متعلق خرابی کے ساتھ ناکام ہوتا ہے | رول اس پر تفویض ہے **ایجنٹ کی مثال کے** پرنسپل کو اور اس کا دائرہ **ماڈل ہوسٹ کرنے والے اکاؤنٹ تک محدود ہے**; مؤثر ہونے کے لیے انتظار کریں |
| ابھی تک `instance_identity.principal_id` موجود نہیں | تعیناتی ابھی مکمل نہیں ہوئی۔ انتظار کریں، پھر دوبارہ چلائیں `azd ai agent show --output json` اور `azd ai agent doctor` |
| Foundry کلسٹر تک نہیں پہنچ سکتا | `foundry-router` میں لوڈ بیلنسر کا IP موجود ہے، آنے والا قاعدہ اس سے مطابقت رکھتا ہے، اور خطہ معلوم مسائل کی فہرست میں شامل نہیں ہے |
| AKS کی ترتیب کو `azd` | تسلیم نہیں کرتا `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` آپ نے **اس شیل میں سیٹ کیا ہے، اور آپ کی** ایکسٹینشن BYO AKS کو معاونت دیتی ہے `microsoft.foundry` سرکاری نمونے میں درج ہے کہ ممکن ہے معیاری بنڈل میں ابھی پیش نظارہ صلاحیت شامل نہ ہو (سرکاری نمونے میں درج ہے کہ ممکن ہے معیاری بنڈل میں ابھی پیش نظارہ صلاحیت شامل نہ ہو) |
| `kubectl` غلط کلسٹر دکھاتا ہے یا سائن ان کرنے کا کہتا ہے | `KUBECONFIG` اس سبق کی فائل کی طرف اشارہ کرتا ہے **اس شیل میں**. چلائیں `kubectl config current-context`، پھر چلائیں `kubelogin convert-kubeconfig -l azurecli` دوبارہ |

مزید تفصیلی تشخیص کے لیے سرکاری
[مسائل کے ازالے کی رہنمائی](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
دیکھیں۔

پل ریکویسٹ کے جائزے کے مراحل، اسموک ٹیسٹس اور ایجنٹ کے ورژنز کی مرحلہ وار تشہیر کے لیے دیکھیں
[سبق 13: ایجنٹس کے لیے CI/CD](../lesson-13-agent-cicd/README.md).

پل ریکویسٹ کے جائزے کے مراحل، اسموک ٹیسٹس اور ایجنٹ کے ورژنز کی مرحلہ وار تشہیر کے لیے دیکھیں
[سبق 13: ایجنٹس کے لیے CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. صفائی

AKS نوڈز، رجسٹری، اسٹوریج اور ماڈل کی تعیناتی پر اس وقت تک لاگت آتی رہے گی جب تک آپ انہیں حذف نہیں کرتے۔
کام مکمل ہونے پر اپنی تنظیم کے منظور شدہ طریقۂ کار پر عمل کریں، مثلاً وہ
ریسورس گروپ حذف کر کے جس میں Foundry کے وسائل موجود ہیں:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

اگر آپ نے اس سبق کے لیے AKS کلسٹر بنایا تھا تو اسے الگ سے حذف کریں، اور مقامی
kubeconfig ہٹا دیں تاکہ کلسٹر کی اسناد باقی نہ رہیں۔ ایسے وسائل حذف نہ کریں جن کے آپ مالک نہیں ہیں۔

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## آف لائن حصوں کی جانچ

ریپوزٹری کی روٹ سے:

```bash
python -m unittest -v tests.test_aks_hosting
```

ٹیسٹس ہر پیشگی شرط کی جانچ کرتے ہیں (اور یہ بھی کہ ہر شرط ناکام ہو سکتی ہے)، Azure CLI اور
ARM REST کی پراپرٹی کے نام، کہ رپورٹ کبھی ریسورس IDs ظاہر نہیں کرتی، مینیفیسٹ کی شرائط
(AKS کو منسلک کرتا ہے، ایک کنٹینر تعینات کرتا ہے، کوئی `codeConfiguration`)نہیں، اور یہ کہ ایجنٹ شروع ہو کر جواب دیتا ہے
`/readiness` عمل کے اندر۔ CI یہ بھی چلاتا ہے `azd ai agent doctor --local-only` مینیفیسٹ پر۔

---

## عملی مشقیں

1. **غلطی تلاش کریں.** کا آؤٹ پٹ محفوظ کریں `az aks show` ایک آزمائشی کلسٹر کے لیے اور پیشگی جانچ چلائیں۔
   ہر ناکام جانچ کو درست کریں، یا وضاحت کریں کہ موجودہ کلسٹر پر آپ اسے کیوں تبدیل نہیں کر سکتے۔
2. **ہوسٹ منتخب کریں.** کے لیے (ایک) ہیکاتھون کے ڈیمو کے لیے، (ب) ایسے بینک کے لیے جس کی پالیسی کے مطابق تمام کمپیوٹنگ
   اس کی اپنی سبسکرپشن کے Kubernetes کے اندر ہونی چاہیے، اور (ج) ایسی ٹیم کے لیے جسے Kubernetes کی مہارت حاصل نہ ہو، فیصلہ کریں کہ
   Foundry کے زیرِ انتظام ہوسٹنگ اور اپنے AKS کلسٹر میں سے کسے منتخب کریں، اور اپنے انتخاب کی وجہ بتائیں۔
3. **مینیفیسٹ پڑھیں.** میں `azure.yaml`وہ سطر تلاش کریں جو طے کرتی ہے کہ ایجنٹ کہاں چلتا ہے۔ اگر آپ اسے حذف کر دیں تو
   اسی `azure.yaml` کا کیا ہوگا؟
4. **شناختوں کا نقشہ بنائیں.** ہر مرحلے کے لیے (امیج کھینچنا، سیشن کا اسنیپ شاٹ لینا، ماڈل کال،
   Foundry ایکسٹینشن کی تنصیب)، اس عمل کو انجام دینے والی شناخت کا نام بتائیں۔
5. **سبق 4 کے ایجنٹ کو تبدیل کریں.** سبق 4 کی `azure.yaml` کو تبدیل کرنے کے لیے آپ کو کیا کرنا ہوگا تاکہ
   اس کا ایجنٹ AKS پر تعینات ہو، اور سبق 4 کی کون سی خصوصیات آپ کھو دیں گے؟

---

## وسائل

- [اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹ (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [فوری آغاز: AKS پر ہوسٹڈ ایجنٹ تعینات کریں (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [پیشگی تقاضے اور AKS کی ضروریات (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [آرکیٹیکچر اور وسائل (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [خصوصیات کی دستیابی اور حدود (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS کے لیے نیٹ ورک اور فائر وال کے قواعد ترتیب دیں (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹس کے لیے وسائل دستی طور پر تیار کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [اپنے AKS کلسٹر پر ہوسٹڈ ایجنٹس کے مسائل کا ازالہ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [سرکاری نمونہ: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service میں ہوسٹڈ ایجنٹس](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service کی دستاویزات](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->