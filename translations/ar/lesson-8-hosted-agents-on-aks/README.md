# الدرس 8: الوكلاء المستضافون على مجموعة AKS الخاصة بك (معاينة)

في [الدرس 4](../lesson-4-agentdeployment/README.md) نشرتَ وكيلاً مستضافاً، وتولت Microsoft
تشغيله نيابةً عنك في Foundry. وفي [الدرس 5](../lesson-5-hosted-agents-production/README.md) تعلّمتَ
كيفية إدارته. وبالنسبة إلى كثير من الفرق، فهذا هو الخيار المناسب للتوقف عنده.

لدى بعض المؤسسات متطلب إضافي: **يجب تشغيل أحمال عمل الوكلاء داخل
حدود Kubernetes التي تديرها بالفعل،**, باستخدام الشبكات والسياسات والمراقبة الخاصة بها، و
تخطيط السعة. وقد صُممت ميزة Foundry **الوكيل المستضاف على مجموعة AKS الخاصة بك** التي تُسمى أيضاً
**إحضار مجموعة AKS الخاصة بك (BYO AKS)**, لهذه الحالة. يعمل وكيلك على مجموعة
خدمة Azure Kubernetes (AKS) تملكها، بينما تظل **خدمة Foundry Agent Service هي المكان الذي
تنشر فيه الوكيل وتُصدر إصداراته وتستدعيه**.

> **معاينة.** الوكيل المستضاف على مجموعة AKS الخاصة بك متاح في **معاينة عامة**. تُطبق
> [شروط الاستخدام الإضافية لمعاينات Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> وقد تتغير مجموعة الميزات، كما أن نموذج Microsoft نفسه موصوف بأنه *ليس* قالباً
> جاهزاً للاستخدام في الإنتاج. كما يتطلب اشتراكاً ومنطقة مُمكّنين للمعاينة. وتُفرض رسوم Azure على عقد AKS ونشر النموذج وسجل الحاويات والتخزين والقياس عن بُعد، وكلها
> قد
> **تترتب عليها تكاليف Azure**.

> **ما الذي جرى التحقق منه في هذا المستودع.** تخضع أداة الفحص المسبق والوكيل النموذجي و
> البيان والاختبارات في هذا الدرس لفحوصات CI غير المتصلة بالإنترنت، دون الحاجة إلى حساب Azure.
> بُنيت صورة الحاوية محلياً: أعاد `/readiness` استجابة HTTP 200 واجتاز فحص صحة Docker
> الاختبار بنجاح. ولم يُشغّل سير عمل GitHub المستضاف بعد. وتتبع خطوات
> التوفير والنشر والتحقق من المجموعة Microsoft Learn و
> النموذج الرسمي، لكن هذا المقرر لم **ينفذها من البداية إلى النهاية**: لأنها تتطلب اشتراكاً مُمكّناً للمعاينة
> وعقد AKS خاضعة للرسوم. وعلى وجه الخصوص، فإن `gpt-5.1` النشر باستخدام
> `FoundryChatClient` هو الخيار المعتمد في هذا المقرر؛ أما النموذج الرسمي فيستخدم `gpt-oss-120b`. راجع
> [مقالة توفر الميزة](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> للاطلاع على الحالة الحالية قبل التخطيط اعتماداً على هذه الميزة.

## أهداف التعلم

بنهاية هذا الدرس، ستتمكن من:

- تحديد متى تستضيف وكيلاً على **مجموعة AKS الخاصة بك** بدلاً من الاستضافة التي تديرها Foundry.
- شرح **من يدير ماذا** (Foundry وأنت وAzure) والهويات **المشاركة** في ذلك.
- سرد قيود **المعاينة** التي تؤثر في تصميمك قبل البدء بالبناء.
- **التحقق من مجموعة AKS** مقارنةً بالمتطلبات الموثقة باستخدام أداة فحص مسبق قابلة للتشغيل.
- قراءة `azure.yaml` يربط مشروع Foundry بمجموعة وينشر **حاوية**
  لوكيل مستضاف.
- نشر الوكيل واستدعاؤه ومراقبته، ومعرفة الأجزاء التي يجب أن تراقبها بنفسك.

---

## المتطلبات الأساسية

1. أكملت [الدرس 4](../lesson-4-agentdeployment/README.md) (وتعرف ماهية الوكيل المستضاف)
   واطلعت على [الدرس 5](../lesson-5-hosted-agents-production/README.md).
2. اشتراك ومنطقة في Azure **مُمكّنان لمعاينة BYO AKS**. لتمكين Foundry من إنشاء
   الهويات الداعمة وتعيينات الأدوار، يحتاج حسابك إلى دور **المالك**, أو
   **المساهم** بالإضافة إلى دور **مسؤول التحكم في الوصول المستند إلى الدور**, على الاشتراك.
   يمكن للمسؤول توفير هذه الموارد مسبقاً يدوياً؛ راجع
   [إعداد الموارد يدوياً](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. حصة لنشر `gpt-5.1` Global Standard ولمجموعة عقد وكيل AKS.
4. الأدوات المحلية: Azure CLI و **Azure Developer CLI (`azd`) الإصدار 1.27.1 أو أحدث**, Python 3.13، وAzure
   `kubectl` الإضافات التي تستخدمها المعاينة: `kubelogin`.
5. بالنسبة إلى أجزاء هذا الدرس التي تعمل دون اتصال بالإنترنت،

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

أداة الفحص المسبق والاختبارات (لا تحتاج إلا إلى) تبعيات المقرر
من جذر المستودع (`python -m pip install -r requirements.txt`).

---

## 1. لماذا تستضيف الوكلاء على مجموعة AKS الخاصة بك؟

فكّر في الأمر على أنه اختيار **مكان وجود موارد الحوسبة**. يظل كل من رمز الوكيل وبروتوكول Responses
وطريقة استدعائك للوكيل كما هما. وحدها ملكية الأجهزة التي تعمل عليها تتغير.

| اختر... | متى |
|---|---|
| **الاستضافة التي تديرها Foundry** (الدرسان 4 و5) | تريد أقل قدر من العمل التشغيلي. تدير Microsoft البنية التحتية للاستضافة. وهذا هو الخيار الافتراضي، ويوفر أكبر عدد من الميزات. |
| **مجموعة AKS الخاصة بك** (هذا الدرس) | تقتضي السياسة تشغيل أحمال العمل ضمن حدود Kubernetes الخاصة بك؛ أو أن لديك بالفعل ممارسات لإدارة AKS وشبكاتها ومراقبتها وسعتها؛ أو أنك تحتاج إلى إدارة العميل للشبكات والهويات والتخزين والسجل الخاص بموارد حوسبة الوكيل. |

المسؤولية **مشتركة**:

| تدير Microsoft | تدير أنت |
|---|---|
| خدمة Foundry Agent Service وواجهات API الخاصة بها | مجموعة AKS ومجموعات العقد وإصدارات Kubernetes وصور العقد |
| نشر مكونات Foundry المثبتة في مجموعتك وتحديثها | الشبكات الظاهرية وDNS والمسارات وجدران الحماية ونقاط النهاية الخاصة |
| تنسيق الوكيل وتوجيه الاستدعاءات المصادق عليها | الهويات المُدارة وتعيينات الأدوار والتخزين وAzure Container Registry |
| حالة خدمة Foundry | رمز الوكيل وصور الحاويات وسعة المجموعة وأدوات المراقبة الخاصة بك |

> **النقطة الأساسية:** تنقل BYO AKS **المسؤوليات التشغيلية** إليك. إذا لم يكن في فريقك من يرغب في تحديث
> صور العقد وتحديد أحجام مجموعات العقد، فالتزم بالاستضافة التي تديرها Foundry.

---

## 2. آلية العمل

تظل Foundry **نقطة الدخول إلى الخدمة**. يعمل الوكيل كحمل عمل في Kubernetes ضمن
مجموعة عقد مخصصة ومعزولة في مجموعتك. وتحول المكونات التي تثبتها Foundry (إضافة AKS)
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

تفصل خمس هويات بين المسؤوليات. ومعرفة هوية كل منها توفر ساعات من
استكشاف الأخطاء وإصلاحها:

| الهوية | الغرض |
|---|---|
| **أنت (المشغّل)** | تنشئ إعداد الاستضافة وتنشر الوكلاء. ولا تُستخدم من قبل الوكيل قيد التشغيل. |
| **الهوية المُدارة للاستضافة** | تستخدمها Foundry لتثبيت مكونات Foundry في مجموعتك وإدارتها. |
| **الهوية المُدارة لحمل العمل** | تستخدمها أحمال عمل الوكلاء للوصول إلى تخزين لقطات الجلسات. |
| **هوية kubelet في AKS** | تُصادق العقدة عند سحب صورة الوكيل من Azure Container Registry. ولا تسحب حاوية الوكيل صورتها بنفسها. |
| **هوية نسخة الوكيل** | هوية الوكيل المنشور نفسه. ويحتاج إلى الوصول إلى **النموذج**. |

تُعلّق جلسات الوكلاء وتُستأنف عبر أرشفة الدليل الرئيسي لكل جلسة في
حساب تخزين **تملكه أنت**. وتدير Microsoft محتوياته، التي قد تتغير أو تُحذف
دون إشعار. تعامل معه على أنه حالة للمنصة، لا مكاناً لبياناتك الخاصة.

اقرأ [مقالة البنية](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
الكاملة للاطلاع على تدفقات الشبكة وTLS الداخلي والتعامل مع الشهادات.

---

## 3. تحقق من القيود قبل البدء بالبناء

تعمل العديد من ميزات الوكلاء المستضافين بالطريقة نفسها في خياري الاستضافة، لكن ليس جميعها. خطط
للتعامل مع هذه الاختلافات (علماً بأن الحالة تعكس معاينة ديسمبر 2026؛ واحرص دائماً على إعادة التحقق من
[مقالة توفر الميزة](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**غير مدعوم في المعاينة:**

- **النشر من التعليمات البرمجية المصدرية.** يستخدم `azure.yaml` الدرس 4 `codeConfiguration`. أما على AKS،
  فعليك توفير **صورة حاوية** بدلاً من ذلك، ولهذا يتضمن هذا الدرس
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- النشر المباشر إلى Microsoft 365 Copilot وTeams.
- أوامر حوسبة الجلسات ومنافذ الجلسات المكشوفة.
- إدارة Azure Policy للمخارج، ولقطات الذاكرة عند بدء التشغيل، وكتالوج المهارات الخاص.
- بيئة تشغيل **Microsoft Copilot**. وهي بيئة تشغيل لوكلاء المطالبات؛ (راجع
  [الدرس 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  لذا فهي غير مطبقة هنا.

**متاح، مع وجود اختلافات:**

- يعتمد عدد الجلسات المتزامنة على **سعة مجموعة العقد**, وليس على حد ثابت للمنصة.
- سياسة حركة الخروج من الشبكة متاحة، باستثناء الترويسات المدعومة بالأسرار.
- يعمل Terraform بوصفه **مستقلاً** عن Terraform، لكن ليس من خلال `azd`.
- سجلات الجهات الخارجية (مثل JFrog وHarbor) عبر موفر بيانات اعتماد Kubernetes تقوم
  بتثبيته على العقد.

**مشكلة معروفة:** في مناطق Japan West وPoland Central وSwitzerland West وUK West وWest Central US،
تستخدم حركة المرور من Foundry إلى مجموعتك الشبكة **العامة** حتى مع شبكة
ظاهرية مخصصة.

---

## 4. الخطوة 1: تحقق من مجموعتك

قد تفشل المجموعة التي تكاد تكون مناسبة في مرحلة متأخرة وببطء. تتطلب المعاينة إعدادات محددة، لذا
تحقق منها أولاً. يتضمن هذا الدرس [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)أداة صغيرة
تقرأ مخرجات `az aks show` وتعرض كل متطلب موثق على أنه **اجتياز**, **أو إخفاق**
أو **تحذير**.

| المجال | المتطلب |
|---|---|
| المجموعة | نوع AKS **Standard** (وليس Automatic)، وإصدار Kubernetes **1.31 أو أحدث**, هوية مُدارة (وليست كيان خدمة) |
| الشبكات | **Azure CNI Overlay** أو **Azure CNI Pod Subnet**, مع **تفعيل سياسة الشبكة** على الشبكة (يفشل كل من kubenet وAzure CNI Node Subnet) |
| الهوية | **مُصدر OIDC** و **تفعيل Workload Identity** معاً |
| مجموعة الوكلاء | مجموعة **User** مخصصة على نظام التشغيل **Azure Linux** مع **`KataVmIsolation`**, عقدة واحدة على الأقل، وصورة عقدة بالإصدار `AKSAzureLinux-V3katagen2-202608.14.0` أو أحدث، والتسمية `agents.ai.azure.com/sandbox-node=true` |
| الحالة | تعرض المجموعة **حالة** كل من مجموعة العقد ومجموعة الوكلاء `Succeeded` |
| المنطقة | تقع المجموعة في **المنطقة نفسها** لحساب Foundry، وفي الاشتراك نفسه |

شغّل الأداة على مجموعتك (للقراءة فقط، فهي لا تستدعي سوى `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

أو شغّلها على مخرجات محفوظة، دون أي وصول إلى Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

إليك مثالاً على مجموعة تتضمن بعض الأخطاء (وهذا مثال اصطناعي):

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

يكون رمز الخروج `0` عندما لا توجد إخفاقات، `1` وعندما يفشل أحد المتطلبات، `2` و
عندما يتعذر قراءة المجموعة، لذا يمكنك استخدامها في مسار تلقائي. ولا تعرض الأداة أبداً معرّفات الاشتراكات أو الموارد.

> **النتيجة الناجحة ضرورية، لكنها غير كافية.** فالأداة لا تتحقق من الشبكات و
> قواعد جدار الحماية أو الأذونات أو الحصة أو تمكين المعاينة.

ألا تملك مجموعة متوافقة؟ يتضمن مستودع النماذج الرسمي،
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
برنامجاً `provision_aks` ينشئ مجموعة (باستخدام Azure CNI Overlay وOIDC وWorkload Identity،
ومجموعة Kata معزولة). شغّله مرة واحدة دون `-Apply` لمراجعة الخطة أولاً، ثم شغّل
الفحص المسبق على الناتج.

---

## 5. الخطوة 2: خطط للشبكات والأذونات

يجب أن تتمكن Foundry من الوصول إلى مجموعتك، ويجب أن تتمكن وكلاؤك من الوصول إلى تبعياتهم. راجع
[قواعد الشبكة وجدار الحماية](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**قبل** توفير الموارد. وهذه أهم النقاط التي غالباً ما تكون مؤثرة:

- **الوارد.** تصل Foundry إلى `foundry-router` الخدمة في المجموعة. وعند استخدام الشبكات الخاصة، اسمح بحركة TCP 443 من الشبكة الفرعية المفوضة إلى Foundry
  بحجم (أو `/27` أكبر
  ومفوضة `Microsoft.App/environments`) إلى موازن التحميل الداخلي الخاص بها. إذا كان حساب Foundry الخاص بك
  لا يستخدم حقن شبكة ظاهرية خاصة (أو كنت في إحدى المناطق التي تشهد المشكلة المعروفة أدناه،),
  فستستخدم Foundry موازن تحميل **عاماً** بدلاً من ذلك: اسمح بحركة TCP 443 إلى عنوان IP الخاص به من
  `AzureMachineLearning` علامة الخدمة (`AzureCloud` في East US 2 وSweden Central)، ولا
  تضع وكيلاً وسيطاً أو جدار حماية لتطبيقات الويب ينهي TLS أمامه.
- **الصادر.** اسمح بوصول إضافة AKS وMicrosoft Container Registry وMicrosoft Entra ID،
  وسجلك وتخزين لقطات الجلسات والقياس عن بُعد ونقاط نهاية Foundry. لا تطبق
  فحص TLS على مستوى التحكم في AKS أو Microsoft Container Registry أو تسجيل الدخول إلى Entra.
- **قد يؤدي حظر نقاط النهاية هذه إلى انتهاء مهلة توفير الموارد أو تحديث الإضافة،**, لذا فإن
  التوقف `azd provision` غالباً ما يكون سببه جدار الحماية.

---

## 6. الخطوة 3: اقرأ الوكيل والبيان

النموذج صغير عمداً كي يكون **موضوع الاستضافة** هو محور الدرس، لا الوكيل نفسه.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** وكيل عادي من Microsoft Agent Framework، يُقدّم عبر
`ResponsesHostServer`تماماً كما في الدرس 4. والإضافة الوحيدة هي أداة واحدة،
`describe_runtime`تعرض معلومات عن العملية التي تجيب عن (اسم المضيف وإصدار Python،
وعما إذا كانت متغيرات خدمة Kubernetes موجودة). وتطلب التعليمات من النموذج أن يذكر
ما تُعيده الأداة فقط، لذلك لا يدّعي الوكيل مطلقًا *أنه يعمل* على AKS من دون دليل&#46;

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ينشئ الصورة&#46; يجب أن تستمع صورة الوكيل المستضاف
على المنفذ **8088** وتجيب على `/readiness`، كما تفعل صورة الدرس 4&#46;

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** هو الموضع الذي يظهر فيه BYO AKS&#46; هناك ثلاثة أجزاء مهمة&#58;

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

- `agentHosting.clusterResourceId` يحدد `azd` المجموعة التي يجب ربط مشروع Foundry بها&#46;
  ومن دونه، لا ينشئ `azd` هذا الاتصال&#46; (إذا أنشأت مورد Foundry في
  مدخل Azure واختيار **مجموعة AKS متصلة**, فإن المدخل ينشئ الاتصال ويمكنك
  إزالة هذه الكتلة&#46;)
- `docker` مع `remoteBuild: true` ينشر **حاوية**. ولا يوجد `codeConfiguration`,
  لأن نشر المصدر غير مدعوم على AKS&#46;
- يكون نشر النموذج `gpt-5.1`، وهو المعيار المعتمد في الدورة&#46; ويستخدم نموذج Microsoft الرسمي
  `gpt-oss-120b` ويبدّل مكتبات العميل لاستخدامه؛ بينما يحتفظ هذا النموذج بـ
  `FoundryChatClient` نفس المكتبة المستخدمة في بقية الدورة&#46;

> **ملاحظة.** يجب أن يكون حساب Foundry ومجموعة AKS في **المنطقة نفسها** والاشتراك نفسه
> اضبط `AZURE_LOCATION` على منطقة المجموعة&#46;

---

## 7&#46; الخطوة 4&#58; التوفير والنشر

شغّل هذه الأوامر من `lesson-8-hosted-agents-on-aks`&#46; فهي تنشئ موارد خاضعة للرسوم&#46; استبدل
العناصر النائبة بقيمك الخاصة، و **لا تلتزم بها مطلقًا في المستودع**; `azd` يخزّن قيم البيئة في
مجلد مستثنى من Git `.azure/` &#46;

**1&#46; فعّل الميزة التجريبية في الصدفة التي تشغّل `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2&#46; أنشئ بيئة واربطها بمجموعتك:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3&#46; وفّر Foundry (والحساب والمشروع والنموذج واتصال AKS)، ثم انشر الوكيل:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

تابع عندما يحتوي JSON على `instance_identity.principal_id`&#46; وهذا هو **مثيل الوكيل
الهوية** من الخطوة 2&#46;

**4&#46; امنح الوكيل إمكانية الوصول إلى النموذج.** لا يعيّن الامتداد هذا الدور نيابةً عنك&#46; استخدم
رئيس **مثيل الوكيل** وليس هوية الاستضافة أو عبء العمل، واجعل نطاق الدور
حساب Foundry الذي يستضيف نشر النموذج&#58;

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5&#46; تحقّق من الجاهزية وتحدث إلى الوكيل:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

يجب أن تتضمن الإجابة الثانية `ORCHID`، ما يوضح أن جلسة Foundry احتفظت بـ
المحادثة&#46; `azd ai agent doctor` لا يختبر
استدعاءات النموذج، لذا فإن الاستدعاء هو الاختبار الفعلي&#46;
قد يستغرق انتشار تعيينات الأدوار بضع دقائق؛ إذا فشل الاستدعاء الأول بسبب

---

## خطأ في التفويض، فانتظر ثم أعد المحاولة&#46;

8&#46; الخطوة 5&#58; التحقق والتشغيل **استخدم أوامر** للقراءة فقط
لمعرفة كيفية وضع Foundry للوكيل&#46; يدير Foundry هذه الموارد، لذا استعرضها دون تعديلها&#46;

أدوات Kubernetes الثلاثة (`az aks get-credentials`, `kubelogin` و `kubectl`) يجب أن تستخدم جميعها
ملف **kubeconfig نفسه**. يستخدم هذا الدرس ملفًا مخصصًا كي لا تتمكن الأوامر من تغيير سياقات المجموعات
الأخرى، ويضبط `KUBECONFIG` كي تتمكن كل أداة من العثور عليه&#46; ومتغير البيئة
لا يدوم إلا في الصدفة الحالية، لذا شغّل كل هذه الأوامر في جلسة واحدة&#46;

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

في قائمة مساحات الأسماء، ابحث عن `foundry-system` ومساحة أسماء مشروعك&#46; يجب أن تحتوي
`foundry-router` الخدمة على عنوان IP لموازن تحميل (وليس `<pending>`) ويجب أن تكون حالته
هي `Ready`&#46; مجلد `.azure/` مستثنى من Git، لذا لن ينتهي ملف kubeconfig أبدًا ضمن أي التزام&#46;

اقرأ سجلات الوكيل نفسه عبر Foundry، باستخدام معرّف الجلسة الذي يعرضه `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

في AKS، تتكون إمكانية المراقبة من طبقتين&#46; يسجل Foundry **آثار الاستدعاءات من جهة الخدمة** في مورد
Application Insights المتصل بمشروعك&#46; **أما** فأنت مسؤول عن سلامة العقد و
Kubernetes والشبكة والسجل والتخزين، وعن أي مجمّع OpenTelemetry تشغّله&#46;

**استكشاف الأخطاء وإصلاحها**

| العَرَض | التحقق |
|---|---|
| `azd provision` انتهاء مهلة تثبيت الامتداد | قواعد الخروج لنقاط نهاية امتداد AKS وMicrosoft Container Registry |
| `azd provision` فشل مع ظهور خطأ في الأذونات | تحتاج إلى دور المالك، أو دور المساهم مع مسؤول التحكم في الوصول المستند إلى الدور&#46; وإلا، فاطلب من مسؤول [إعداد الموارد يدويًا](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| فشل الاستدعاء بسبب خطأ في تفويض النموذج | الدور مسند إلى **رئيس** مثيل الوكيل، ونطاقه محدد بـ **حساب استضافة النموذج**; انتظر حتى ينتشر التغيير |
| لا يوجد `instance_identity.principal_id` بعد | لم يكتمل النشر&#46; انتظر، ثم أعد تشغيل `azd ai agent show --output json` و `azd ai agent doctor` |
| تعذّر على Foundry الوصول إلى المجموعة | `foundry-router` يحتوي على عنوان IP لموازن تحميل، وأن قاعدة الدخول تطابقه، وأن المنطقة غير مدرجة في قائمة المشكلات المعروفة |
| لم يتعرف `azd` | على إعداد AKS `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` لقد عيّنت **في** هذه الصدفة، وأن `microsoft.foundry` امتدادك يدعم BYO AKS (تشير الملاحظة في النموذج الرسمي إلى أن الحزمة القياسية قد لا تتضمن بعد إمكانية تجريبية) |
| `kubectl` يعرض مجموعة غير صحيحة أو يطلب منك تسجيل الدخول | `KUBECONFIG` يشير إلى ملف الدرس **في هذه الصدفة**. شغّل `kubectl config current-context`، ثم شغّل `kubelogin convert-kubeconfig -l azurecli` مجدداً |

راجع
[دليل استكشاف الأخطاء وإصلاحها](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
الرسمي للتشخيص المتعمق&#46;

للتعرّف على بوابات التقييم لطلبات السحب واختبارات التحقق السريع والترقية المرحلية لإصدارات الوكلاء، راجع
[الدرس 13&#58; التكامل المستمر/والتسليم المستمر للوكلاء](../lesson-13-agent-cicd/README.md).

للتعرّف على بوابات التقييم لطلبات السحب واختبارات التحقق السريع والترقية المرحلية لإصدارات الوكلاء، راجع
[الدرس 13&#58; التكامل المستمر/والتسليم المستمر للوكلاء](../lesson-13-agent-cicd/README.md).

---

## 9&#46; التنظيف

تواصل عقد AKS والسجل والتخزين ونشر النموذج تكبّد التكاليف إلى أن تحذف
هذه الموارد&#46; عند الانتهاء، اتبع العملية المعتمدة في مؤسستك، كأن تحذف
مجموعة الموارد التي تحتوي على موارد Foundry&#58;

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

احذف مجموعة AKS على نحو منفصل إذا أنشأتها لهذا الدرس، وأزل ملف
kubeconfig المحلي كي لا تبقى أي بيانات اعتماد للمجموعة&#46; لا تحذف موارد لا تملكها&#46;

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

من جذر المستودع&#58;

```bash
python -m unittest -v tests.test_aks_hosting
```

تتحقق الاختبارات من كل متطلبات الفحص المسبق (وإمكانية فشل كل منها)، ومن تهجئات خصائص Azure CLI و
ARM REST، ومن أن التقرير لا يطبع معرّفات الموارد مطلقًا، ومن ثوابت البيان
(التي تربط AKS وتنشر حاوية، ومن عدم وجود `codeConfiguration`)، ومن بدء الوكيل واستجابته
`/readiness` ضمن العملية نفسها&#46; كما يشغّل التكامل المستمر `azd ai agent doctor --local-only` على البيان&#46;

---

## تمارين عملية

1. **اكتشف الخطأ.** احفظ ناتج `az aks show` لمجموعة اختبار وشغّل الفحص المسبق&#46;
   أصلح كل فحص فاشل، أو اشرح لماذا لا يمكنك تغييره في مجموعة موجودة&#46;
2. **اختر مضيفًا.** بالنسبة إلى (أ) عرض توضيحي في هاكاثون، (ب) بنك تشترط سياسته تشغيل جميع موارد الحوسبة داخل
   Kubernetes الخاص باشتراكه، و (ج) فريق لا يملك خبرة في Kubernetes، قرر بين
   الاستضافة المُدارة من Foundry ومجموعة AKS الخاصة بك، وبرّر اختيارك&#46;
3. **اقرأ البيان.** في `azure.yaml`، اعثر على السطر الذي يحدد مكان تشغيل الوكيل&#46; ماذا
   يحدث لـ `azure.yaml` نفسه إذا حذفته؟
4. **حدّد الهويات.** لكل خطوة (سحب الصورة، ولقطة الجلسة، واستدعاء النموذج، وتثبيت امتداد
   Foundry)، سمِّ الهوية التي تنفذها&#46;
5. **حوّل وكيلاً من الدرس 4.** ما الذي يجب تغييره في `azure.yaml` الدرس 4 كي تنشر
   وكيله على AKS، وما ميزات الدرس 4 التي ستفقدها؟

---

## الموارد

- [وكيل مستضاف على مجموعة AKS الخاصة بك (معاينة)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [البدء السريع&#58; نشر وكيل مستضاف على AKS (معاينة)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [المتطلبات الأساسية ومتطلبات AKS (معاينة)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [البنية والموارد (معاينة)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [توفر الميزات والقيود (معاينة)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [تكوين قواعد الشبكة وجدار الحماية لـ BYO&#45;AKS (معاينة)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [إعداد الموارد يدويًا للوكلاء المستضافين على مجموعة AKS الخاصة بك](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [استكشاف أخطاء الوكلاء المستضافين على مجموعة AKS الخاصة بك وإصلاحها](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [النموذج الرسمي&#58; foundry&#45;hosted&#45;agents&#45;on&#45;your&#45;aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [الوكلاء المستضافون في Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [وثائق Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->