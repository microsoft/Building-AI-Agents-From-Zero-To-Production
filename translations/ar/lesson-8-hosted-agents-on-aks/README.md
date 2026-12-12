# الدرس 8: الوكلاء المستضافون على مجموعة AKS الخاصة بك (معاينة)

في [الدرس 4](../lesson-4-agentdeployment/README.md) نشرت وكيلاً مستضافاً، وتولت Microsoft
Foundry تشغيله نيابةً عنك. في [الدرس 5](../lesson-5-hosted-agents-production/README.md) تعلّمت
كيفية إدارته. وبالنسبة إلى فرق كثيرة، فهذه هي النقطة المناسبة للتوقف.

لدى بعض المؤسسات متطلب إضافي: **يجب تشغيل أحمال عمل الوكلاء ضمن حدود
Kubernetes التي تديرها بالفعل**, باستخدام شبكاتها وسياساتها ومراقبتها الخاصة و
تخطيط السعة. صُممت ميزة Foundry **للوكيل المستضاف على مجموعة AKS الخاصة بك** وتُسمى أيضاً
**إحضار مجموعة AKS الخاصة بك (BYO AKS)**, لهذه الحالة. يعمل وكيلك على مجموعة
خدمة Azure Kubernetes (AKS) التي تملكها، بينما تظل **Foundry Agent Service المكان الذي
تنشر فيه الوكيل وتحدد إصداراته وتستدعيه**.

> **معاينة.** الوكيل المستضاف على مجموعة AKS الخاصة بك متاح في **معاينة عامة**. تُطبق
> [الشروط الإضافية لاستخدام إصدارات المعاينة من Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> وقد تتغير مجموعة الميزات، كما أن نموذج Microsoft نفسه موصوف بأنه *ليس* قالباً
> جاهزاً للإنتاج. ويتطلب أيضاً اشتراكاً ومنطقة مُمكّنين لل
> معاينة. تتحمل تكاليف عقد AKS ونشر النموذج وسجل الحاويات والتخزين والقياس عن بُعد كلها
> **رسوم Azure**.

> **ما جرى التحقق منه في هذا المستودع.** تغطي فحوصات CI غير المتصلة بالإنترنت أداة الفحص المسبق، والوكيل النموذجي، وملف
> البيان والاختبارات الواردة في هذا الدرس، دون الحاجة إلى حساب Azure.
> بُنيت صورة الحاوية محلياً: أعاد `/readiness` استجابة HTTP 200 واجتاز فحص سلامة Docker
> بنجاح. لم يُشغّل سير العمل المستضاف على GitHub بعد. تتبع خطوات
> التوفير والنشر والتحقق من المجموعة Microsoft Learn و
> النموذج الرسمي، لكن هذا المقرر لم **يشغّلها من البداية إلى النهاية**: إذ تتطلب اشتراكاً مُمكّناً للمعاينة
> وعقد AKS مدفوعة الرسوم. وعلى وجه الخصوص، فإن `gpt-5.1` النشر باستخدام
> `FoundryChatClient` هو الخيار الذي اعتمده هذا المقرر؛ أما النموذج الرسمي فيستخدم `gpt-oss-120b`. تحقّق من
> [مقالة توفر الميزة](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> للاطلاع على الحالة الحالية قبل وضع خططك بناءً على ميزة ما.

## أهداف التعلّم

بحلول نهاية هذا الدرس، ستكون قادراً على:

- تحديد متى تستضيف وكيلاً على **مجموعة AKS الخاصة بك** بدلاً من الاستضافة التي تديرها Foundry.
- شرح **من يدير ماذا** (Foundry وأنت وAzure) والهويات **المعنية** بهذا الأمر.
- سرد قيود المعاينة **التي تؤثر** في تصميمك قبل البدء بالبناء.
- **التحقق من توافق مجموعة AKS** مع المتطلبات الموثقة باستخدام أداة فحص مسبق قابلة للتشغيل.
- قراءة `azure.yaml` الذي يربط مشروع Foundry بمجموعة وينشر **حاوية**
  لوكيل مستضاف.
- نشر الوكيل واستدعاؤه ومراقبته، ومعرفة الأجزاء التي يجب عليك مراقبتها بنفسك.

---

## المتطلبات الأساسية

1. بعد إكمال [الدرس 4](../lesson-4-agentdeployment/README.md) (ستعرف ما هو الوكيل المستضاف)
   وستكون قد قرأت [الدرس 5](../lesson-5-hosted-agents-production/README.md).
2. اشتراك Azure ومنطقة **مُمكّنين لمعاينة BYO AKS**. للسماح لـ Foundry بإنشاء
   الهويات الداعمة وتعيينات الأدوار، يجب أن يملك حسابك دور **المالك**, أو
   **المساهم** بالإضافة إلى دور **مسؤول التحكم في الوصول المستند إلى الدور**, على الاشتراك.
   يمكن للمسؤول تجهيز هذه الموارد مسبقاً يدوياً؛ راجع
   [إعداد الموارد يدوياً](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. حصة لنشر `gpt-5.1` Global Standard ولتجمع عقد وكيل AKS.
4. الأدوات المحلية: Azure CLI و **Azure Developer CLI (`azd`) الإصدار 1.27.1 أو أحدث**, وPython 3.13،
   `kubectl` وAzure `kubelogin`.
5. والامتدادات التي تستخدمها المعاينة:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

بالنسبة إلى أجزاء هذا الدرس التي تعمل دون اتصال بالإنترنت (وأداة الفحص المسبق والاختبارات) لن تحتاج إلا إلى
تبعيات المقرر من جذر المستودع (`python -m pip install -r requirements.txt`).

---

## 1. لماذا تستضيف الوكلاء على مجموعة AKS الخاصة بك؟

فكّر في الأمر على أنه اختيار **مكان وجود موارد الحوسبة**. يبقى كل من رمز الوكيل وبروتوكول Responses
وطريقة استدعائك للوكيل كما هي. وحدها الأجهزة الأساسية يتغير مالكها.

| اختر... | متى |
|---|---|
| **الاستضافة التي تديرها Foundry** (الدرسان 4 و5) | عندما تريد أقل قدر من العمل التشغيلي. تدير Microsoft البنية التحتية للاستضافة. وهذا هو الخيار الافتراضي ويوفر أكبر عدد من الميزات. |
| **مجموعة AKS الخاصة بك** (هذا الدرس) | عندما تفرض السياسة تشغيل أحمال العمل ضمن حدود Kubernetes الخاصة بك؛ أو عندما تكون لديك بالفعل ممارسات لإدارة AKS والشبكات والمراقبة والسعة؛ أو عندما تحتاج إلى إدارة شبكات الوكيل وهوياته وتخزينه وسجله بنفسك. |

المسؤولية **مشتركة**:

| تدير Microsoft | تدير أنت |
|---|---|
| Foundry Agent Service وواجهات برمجة التطبيقات الخاصة بها | مجموعة AKS وتجمعات العقد وإصدارات Kubernetes وصور العقد |
| نشر مكونات Foundry المثبّتة في مجموعتك وتحديثها | الشبكات الافتراضية وDNS والمسارات وجدران الحماية ونقاط النهاية الخاصة |
| تنسيق الوكلاء وتوجيه الاستدعاءات المصادق عليها | الهويات المُدارة وتعيينات الأدوار والتخزين وAzure Container Registry |
| سلامة خدمة Foundry | رمز الوكيل وصور الحاويات وسعة المجموعة والمراقبة الخاصة بك |

> **نقطة أساسية:** تنقل BYO AKS **العمليات** إليك. إذا لم يرغب أحد في فريقك في تصحيح صور
> العقد وتحديد حجم تجمعات العقد، فالتزم بالاستضافة التي تديرها Foundry.

---

## 2. آلية العمل

تظل Foundry **نقطة الدخول إلى الخدمة**. يعمل الوكيل كحمل عمل Kubernetes في
تجمع عقد مخصص ومعزول داخل مجموعتك. وتحول المكونات التي تثبتها Foundry (وهي امتداد AKS،)
عمليات نشر الوكلاء إلى موارد Kubernetes وتوجه الطلبات إليها.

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

تفصل خمس هويات بين المسؤوليات. ومعرفة وظيفة كل منها توفر ساعات من
استكشاف الأخطاء وإصلاحها:

| الهوية | الغرض |
|---|---|
| **أنت (المشغّل)** | تنشئ إعدادات الاستضافة وتنشر الوكلاء. ولا تُستخدم من قبل الوكيل أثناء التشغيل. |
| **الهوية المُدارة للاستضافة** | تستخدمها Foundry لتثبيت مكونات Foundry في مجموعتك وإدارتها. |
| **الهوية المُدارة لأحمال العمل** | تستخدمها أحمال عمل الوكلاء للوصول إلى تخزين لقطات الجلسات. |
| **هوية kubelet الخاصة بـ AKS** | تصادق على العقدة عند سحبها صورة وكيلك من Azure Container Registry. ولا تسحب حاوية الوكيل صورتها بنفسها. |
| **هوية مثيل الوكيل** | هوية الوكيل المنشور نفسه. ويجب أن تتمكن من الوصول إلى **النموذج**. |

تُعلّق جلسات الوكلاء وتُستأنف من خلال أرشفة الدليل الرئيسي لكل جلسة في
حساب تخزين **تملكه أنت**. وتدير Microsoft محتوياته، وقد يتغير أو يُحذف
دون إشعار. تعامل معه كحالة للمنصة، لا كمكان لتخزين بياناتك الخاصة.

اقرأ [مقالة البنية](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
الكاملة للاطلاع على تدفقات الشبكة وTLS الداخلي والتعامل مع الشهادات.

---

## 3. تحقّق من القيود قبل البدء بالبناء

تعمل ميزات كثيرة من الوكلاء المستضافين بالطريقة نفسها في خياري الاستضافة، لكن ليس كلها. خطط
وفقاً لهذه الاختلافات (الحالة اعتباراً من معاينة ديسمبر 2026؛ احرص دائماً على إعادة التحقق من
[مقالة توفر الميزة](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**الميزات غير المدعومة في المعاينة:**

- **النشر من التعليمات البرمجية المصدرية.** يستخدم `azure.yaml` الدرس 4 `codeConfiguration`على AKS،
  عليك توفير صورة **حاوية** بدلاً من ذلك، ولهذا يتضمن هذا الدرس
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- نشرًا مباشراً إلى Microsoft 365 Copilot وTeams.
- أوامر حوسبة الجلسات ومنافذ الجلسات المكشوفة.
- إدارة Azure Policy، ولقطات الذاكرة عند بدء التشغيل، وكتالوج المهارات الخاص.
- بيئة تشغيل **Microsoft Copilot**. وهي بيئة تشغيل لوكلاء المطالبات (راجع
  [الدرس 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  لذا فهي غير مطبقة هنا.

**متاحة مع بعض الاختلافات:**

- تعتمد الجلسات المتزامنة على **سعة تجمع العقد**, ولا يوجد حد ثابت تفرضه المنصة.
- سياسة الخروج إلى الشبكة متاحة، باستثناء الرؤوس المدعومة بالأسرار.
- يعمل Terraform بوصفه **مستقلاً** ولكن ليس من خلال `azd`.
- تعمل السجلات الخارجية (مثل JFrog وHarbor) عبر موفر بيانات اعتماد Kubernetes تقوم أنت
  بتثبيته على العقد.

**مشكلة معروفة:** في مناطق Japan West وPoland Central وSwitzerland West وUK West وWest Central US،
تستخدم حركة المرور من Foundry إلى مجموعتك **الشبكة** العامة، حتى مع استخدام شبكة
افتراضية مخصصة.

---

## 4. الخطوة 1: تحقّق من مجموعتك

قد تفشل المجموعة التي تكاد تكون مطابقة للمتطلبات في مرحلة متأخرة وببطء. تتطلب المعاينة إعدادات محددة، لذا
تحقّق منها أولاً. يتضمن هذا الدرس [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)أداة صغيرة
تقرأ مخرجات `az aks show` وتعرض حالة كل متطلب موثق على أنها **ناجح**, **فشل**
أو **تحذير**.

| المجال | المتطلب |
|---|---|
| المجموعة | AKS من الفئة **Standard** (وليس Automatic، وKubernetes)الإصدار **1.31 أو أحدث، بهوية مُدارة**, لا بكيان خدمة (الشبكة) |
| Azure CNI Overlay | **أو** Azure CNI Pod Subnet **مع**, تفعيل **سياسة الشبكة** تؤدي إعدادات kubenet وAzure CNI Node Subnet إلى الفشل (الهوية) |
| مُصدر OIDC | **و** تفعيل Workload Identity **تجمع الوكلاء** تجمع |
| User مخصص | على **Azure Linux** مع **عقدة واحدة على الأقل، وصورة عقدة بالإصدار** أو أحدث، وعلامة **`KataVmIsolation`**, الحالة `AKSAzureLinux-V3katagen2-202608.14.0` تشير حالة المجموعة `agents.ai.azure.com/sandbox-node=true` |
| وتجمع الوكلاء كليهما إلى | المنطقة **تقع المجموعة في** المنطقة نفسها `Succeeded` |
| التي يقع فيها حساب Foundry، وفي الاشتراك نفسه | شغّل الأداة على مجموعتك **للقراءة فقط؛ فهي تستدعي** فقط |

أو شغّلها على مخرجات محفوظة، من دون أي وصول إلى Azure: (للقراءة فقط؛ فهي تستدعي `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

أو شغّلها على مخرجات محفوظة، من دون أي وصول إلى Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

إليك مثالاً على شكل مجموعة تتضمن بعض الأخطاء (وهذا مثال اصطناعي):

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

يكون رمز الخروج `0` عندما لا توجد إخفاقات، و `1` عندما يفشل أحد المتطلبات، و `2` عندما يتعذر قراءة المجموعة، لذا يمكنك استخدامها في مسار عمل. ولا تطبع أبداً معرّفات الاشتراك أو الموارد.
لا يطبع معرّفات الاشتراك أو الموارد أبداً.

> **النتيجة الناجحة ضرورية، لكنها غير كافية.** لا تتحقق الأداة من الشبكات أو
> قواعد جدار الحماية أو الأذونات أو الحصة أو تفعيل المعاينة.

ليس لديك مجموعة متوافقة؟ يتضمن مستودع النماذج الرسمي
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
برنامجاً نصياً `provision_aks` ينشئ مجموعة (باستخدام Azure CNI Overlay وOIDC وWorkload Identity
وتجمع عقد Kata معزولاً)شغّله مرة واحدة دون `-Apply` لمراجعة الخطة أولاً، ثم شغّل
الفحص المسبق على النتيجة.

---

## 5. الخطوة 2: خطط للشبكات والأذونات

يجب أن تتمكن Foundry من الوصول إلى مجموعتك، كما يجب أن تتمكن وكلاؤك من الوصول إلى التبعيات. راجع
[قواعد الشبكة وجدار الحماية](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**قبل** التوفير. وهذه النقاط هي الأهم عادةً:

- **الوارد.** تصل Foundry إلى `foundry-router` الخدمة في المجموعة. في حالة استخدام شبكة
  خاصة، اسمح باتصالات TCP 443 من الشبكة الفرعية المفوضة لـ Foundry (ذات `/27` الحجم المحدد أو أكبر
  المفوّضة إلى `Microsoft.App/environments`) موازن التحميل الداخلي الخاص بها. إذا كان حساب Foundry
  لا يستخدم حقن شبكة افتراضية خاصة (وكان في إحدى المناطق المعروفة بالمشكلة أدناه،),
  فستستخدم Foundry **موازن تحميل** عاماً بدلاً من ذلك: اسمح باتصالات TCP 443 إلى عنوان IP الخاص به من
  `AzureMachineLearning` علامة الخدمة (`AzureCloud` في East US 2 وSweden Central)، ولا
  تضع وكيلاً أو جدار حماية لتطبيقات الويب ينهي TLS أمامه.
- **الصادر.** اسمح بمرور الاتصالات الخاصة بامتداد AKS وMicrosoft Container Registry وMicrosoft Entra ID،
  وسجلك وتخزين لقطات الجلسات والقياس عن بُعد ونقاط نهاية Foundry. لا تطبق
  فحص TLS على مستوى التحكم في AKS أو Microsoft Container Registry أو تسجيل الدخول إلى Entra.
- **قد يؤدي حظر نقاط النهاية هذه إلى انتهاء مهلة التوفير أو تحديثات الامتداد**, لذا فإن تعطل
  النشر `azd provision` غالباً ما يكون مشكلة في جدار الحماية.

---

## 6. الخطوة 3: اقرأ الوكيل وملف البيان

النموذج صغير عمداً كي يكون **الاستضافة** هي موضوع الدرس، لا الوكيل.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** وكيل عادي من Microsoft Agent Framework، تقدمه الخدمة عبر
`ResponsesHostServer`تماماً كما في الدرس 4. والإضافة الوحيدة هي أداة واحدة،
`describe_runtime`تعرض معلومات عن العملية التي تستجيب لـ (اسم المضيف وإصدار Python
وما إذا كانت متغيرات خدمة Kubernetes موجودة). وتطلب التعليمات من النموذج الإبلاغ عن
فقط ما تُرجعه الأداة، لذا لا *يدّعي* أنه يعمل على AKS من دون دليل.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ينشئ الصورة. يجب أن يستمع وكيل مستضاف
على المنفذ **8088** ويستجيب `/readiness`، كما يفعل الدرس 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** هو المكان الذي يظهر فيه BYO AKS. هناك ثلاثة أجزاء مهمة:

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

- `agentHosting.clusterResourceId` يحدد `azd` العنقود الذي يجب توصيل مشروع Foundry به.
  من دونه، لا `azd` ينشئ هذا الاتصال. (إذا أنشأت مورد Foundry في
  مدخل Azure واخترت **عنقود AKS متصل**, فإن المدخل ينشئ الاتصال، ويمكنك
  إزالة هذه الكتلة.)
- `docker` مع `remoteBuild: true` ينشر **حاوية**. لا يوجد `codeConfiguration`,
  لأن نشر المصدر غير مدعوم على AKS.
- نشر النموذج هو `gpt-5.1`، وهو المعيار المعتمد في الدورة. تستخدم عينة Microsoft الرسمية
  `gpt-oss-120b` وتبدّل مكتبات العميل لاستخدامها؛ أما هذه العينة فتحافظ على
  `FoundryChatClient` نفس ما تستخدمه بقية الدورة.

> **ملاحظة.** يجب أن يكون حساب Foundry وعنقود AKS في **المنطقة نفسها** وفي
> الاشتراك نفسه. عيّن `AZURE_LOCATION` على منطقة العنقود.

---

## 7. الخطوة 4: توفير الموارد والنشر

نفّذ هذه الأوامر من `lesson-8-hosted-agents-on-aks`. فهي تنشئ موارد خاضعة للفوترة. استبدل
العناصر النائبة بقيمك الخاصة، ولا **تودعها أبدًا**; `azd` يخزّن قيم البيئة في
مجلد مستثنى من `.azure/` Git.

**1. فعّل المعاينة في الصدفة التي تشغّل `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. أنشئ بيئة واربطها بعنقودك:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. وفّر موارد Foundry (والحساب والمشروع والنموذج واتصال AKS)، ثم انشر الوكيل:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

تابع عندما يحتوي JSON على `instance_identity.principal_id`. هذا هو **مثيل الوكيل
والهوية** من الخطوة 2.

**4. امنح الوكيل حق الوصول إلى النموذج.** لا يعيّن الامتداد هذا الدور نيابةً عنك. استخدم
هوية **مثيل الوكيل** الرئيسية، وليس هوية الاستضافة أو حمل العمل، واجعل نطاقها
حساب Foundry الذي يستضيف نشر النموذج:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. تحقّق من الجاهزية وتحدث إلى الوكيل:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ينبغي أن تتضمن الإجابة الثانية `ORCHID`، ما يوضّح أن جلسة Foundry احتفظت بـ
المحادثة. `azd ai agent doctor` لا يختبر استدعاءات النموذج، لذا فإن الاستدعاء هو الاختبار الفعلي.
قد يستغرق انتشار تعيينات الأدوار بضع دقائق؛ إذا فشل الاستدعاء الأول بسبب
خطأ في التفويض، فانتظر ثم أعد المحاولة.

---

## 8. الخطوة 5: التحقّق والتشغيل

استخدم **أوامر للقراءة فقط** لمعرفة كيفية إعداد Foundry لوكيلك. يدير Foundry هذه
الموارد، لذا اكتفِ بعرضها ولا تغيّرها.

أدوات Kubernetes الثلاث (`az aks get-credentials`, `kubelogin` و `kubectl`) يجب أن تستخدم جميعها
ملف **kubeconfig نفسه**. يستخدم هذا الدرس ملفًا مخصصًا حتى لا تغيّر الأوامر
سياقات العناقيد الأخرى، ويعيّن `KUBECONFIG` كي تتمكن كل أداة من العثور عليه. لا
يستمر متغير البيئة إلا في الصدفة الحالية، لذا نفّذ كل هذه الأوامر في جلسة واحدة.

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

في قائمة مساحات الأسماء، ابحث عن `foundry-system` ومساحة أسماء مشروعك. ينبغي أن يكون
`foundry-router` للخدمة عنوان IP لموازن تحميل (وليس `<pending>`) وينبغي أن تكون حاويتها
في الحالة `Ready`. مجلد `.azure/` مستثنى من Git، لذا لن ينتهي ملف kubeconfig في أي إيداع.

اقرأ سجلات الوكيل نفسه عبر Foundry، باستخدام معرّف الجلسة المعروض بواسطة `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

في AKS، تتكون قابلية المراقبة من طبقتين. يسجّل Foundry **آثار الاستدعاءات على جانب الخدمة** في مورد
Application Insights المتصل بمشروعك. **أنت** مسؤول عن سلامة العقد، و
Kubernetes والشبكة وسجل الحاويات والتخزين، وعن أي جامع OpenTelemetry تشغّله.

**استكشاف الأخطاء وإصلاحها**

| العَرَض | التحقّق |
|---|---|
| `azd provision` تنتهي مهلة تثبيت الامتداد | قواعد الصادر لنقاط نهاية امتداد AKS وMicrosoft Container Registry |
| `azd provision` يفشل بسبب خطأ في الأذونات | تحتاج إلى Owner، أو Contributor بالإضافة إلى Role Based Access Control Administrator. وإلا فاطلب من مسؤول [إعداد الموارد يدويًا](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| يفشل الاستدعاء بسبب خطأ في تفويض النموذج | الدور معيّن لهوية **مثيل الوكيل** الرئيسية ونطاقه هو **الحساب الذي يستضيف النموذج**; انتظر حتى ينتشر التغيير |
| لا يوجد `instance_identity.principal_id` حتى الآن | لم يكتمل النشر. انتظر، ثم أعد تشغيل `azd ai agent show --output json` و `azd ai agent doctor` |
| يتعذر على Foundry الوصول إلى العنقود | `foundry-router` لديه عنوان IP لموازن تحميل، وأن قاعدة الدخول تطابقه، وأن المنطقة ليست مدرجة في قائمة المشكلات المعروفة |
| لم يتعرّف `azd` | على إعداد AKS `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` لقد عيّنت **في** تلك الصدفة، وأن `microsoft.foundry` امتدادك يدعم BYO AKS (تذكر العينة الرسمية أن الحزمة القياسية قد لا تتضمن بعدُ إمكانية معاينة) |
| `kubectl` يعرض عنقودًا خاطئًا أو يطلب منك تسجيل الدخول | `KUBECONFIG` يشير إلى ملف الدرس **في هذه الصدفة**. شغّل `kubectl config current-context`، ثم شغّل `kubelogin convert-kubeconfig -l azurecli` مرة أخرى |

راجع
[دليل استكشاف الأخطاء وإصلاحها الرسمي](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
للاطلاع على تشخيصات أكثر تفصيلًا.

للاطلاع على بوابات تقييم طلبات السحب واختبارات الدخان والترقية المرحلية لإصدارات الوكلاء، راجع
[الدرس 13: CI/CD للوكلاء](../lesson-13-agent-cicd/README.md).

للاطلاع على بوابات تقييم طلبات السحب واختبارات الدخان والترقية المرحلية لإصدارات الوكلاء، راجع
[الدرس 13: CI/CD للوكلاء](../lesson-13-agent-cicd/README.md).

---

## 9. تنظيف الموارد

تواصل عُقد AKS والسجل والتخزين ونشر النموذج استهلاك المال إلى أن تحذف
هذه الموارد. عند الانتهاء، اتبع الإجراء المعتمد في مؤسستك، مثل حذف
مجموعة الموارد التي تضم موارد Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

احذف عنقود AKS بشكل منفصل إذا أنشأته لهذا الدرس، وأزل ملف
kubeconfig المحلي كي لا تبقى بيانات اعتماد أي عنقود. لا تحذف موارد لا تملكها.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## اختبار الأجزاء غير المتصلة

من جذر المستودع:

```bash
python -m unittest -v tests.test_aks_hosting
```

تتحقق الاختبارات من كل متطلب مسبق (ومن إمكانية فشل كل واحد منها)، ومن أسماء خصائص كل من Azure CLI و
ARM REST، ومن أن التقرير لا يطبع معرّفات الموارد، ومن ثوابت البيان
(يربط AKS وينشر حاوية، ولا يوجد `codeConfiguration`)، ومن بدء الوكيل واستجابته
`/readiness` داخل العملية. كما يشغّل CI `azd ai agent doctor --local-only` على البيان.

---

## تمارين تطبيقية

1. **اكتشف الخطأ.** احفظ ناتج `az aks show` لعنقود اختباري وشغّل التحقق المسبق.
   أصلح كل اختبار فاشل، أو اشرح سبب تعذّر تغييره على عنقود موجود.
2. **اختر بيئة الاستضافة.** بالنسبة إلى (أ) عرض توضيحي في هاكاثون، (ب) مصرف تشترط سياسته أن تكون كل موارد الحوسبة داخل
   Kubernetes الخاص باشتراكه، و (ج) فريق لا يمتلك خبرة في Kubernetes، قرر بين
   الاستضافة التي يديرها Foundry وعنقود AKS الخاص بك، وبرّر اختيارك.
3. **اقرأ البيان.** في `azure.yaml`، اعثر على السطر الذي يحدد مكان تشغيل الوكيل. ماذا
   يحدث لـ `azure.yaml` نفسه إذا حذفته؟
4. **حدّد الهويات.** لكل خطوة، (سحب الصورة، ولقطة الجلسة، واستدعاء النموذج، وتثبيت امتداد
   Foundry)، حدّد الهوية التي تنفذها.
5. **حوّل وكيلاً من الدرس 4.** ما الذي عليك تغييره في `azure.yaml` الدرس 4 لنشر
   وكيله على AKS، وما الميزات التي ستفقدها من الدرس 4؟

---

## الموارد

- [وكيل مستضاف على عنقود AKS الخاص بك (معاينة)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [بدء سريع: نشر وكيل مستضاف على AKS (معاينة)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [المتطلبات المسبقة ومتطلبات AKS (معاينة)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [البنية والموارد (معاينة)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [توفر الميزات والقيود (معاينة)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [تكوين قواعد الشبكة وجدار الحماية لـ BYO-AKS (معاينة)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [إعداد الموارد يدويًا للوكلاء المستضافين على عنقود AKS الخاص بك](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [استكشاف أخطاء الوكلاء المستضافين على عنقود AKS الخاص بك وإصلاحها](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [العينة الرسمية: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [الوكلاء المستضافون في Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [وثائق Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->