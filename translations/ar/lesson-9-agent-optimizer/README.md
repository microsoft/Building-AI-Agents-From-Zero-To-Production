# الدرس 9&#58; حسِّن وكيلك باستخدام Agent Optimizer (معاينة)

في [الدرس 3](../lesson-3-agent-evals/README.md) قست أداء وكيل&#46; والآن دع Microsoft
Foundry **يحسّنه نيابةً عنك**. يعمل **محسِّن الوكيل** على تشغيل وكيلك على مجموعة اختبار صغيرة،
ويقيّم الإجابات، ويقترح إعدادات أفضل، ثم يقيّمها أيضًا ويخبرك بالإعداد الفائز&#46;
تراجع الإعداد الفائز، وتطبّقه، ثم تعيد النشر&#46;

> **معاينة.** محسِّن الوكيل وأمر `azd ai agent optimize` متاحان في **مرحلة المعاينة**
> (راجعت Microsoft Learn في 10 ديسمبر 2026)&#46; وهذا يعني أن الأوامر والخيارات والمخرجات قد
> تتغير بين الإصدارات&#46; وتسري
> [شروط الاستخدام الإضافية لمعاينات Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> وقد يلزم السماح لاشتراكك باستخدامه (تذكر Learn ظهور HTTP 400 عند استخدام
> `optimize` بمعنى «الاشتراك غير مدرج في قائمة السماح»)&#46; ثبّت إصدارات أدواتك وراجع
> `azd ai agent optimize --help` قبل الاعتماد على أي خيار&#46; كل تشغيل **يستدعي نماذجك و
> وكيلك،**, وبالتالي يترتب عليه رسوم&#46;

> **ما جرى التحقق منه في هذا المستودع.** تشغيل مباشر في 10 ديسمبر 2026 باستخدام `azd` الإصدار 1&#46;40&#46;2 و
> `azure.ai.agents` الإصدار 1&#46;3&#46;1&#58; init وdeploy وinvoke، `optimize` (والخيارات المباشرة، `gpt-5.1` لكلا
> النموذجين، ومرشحين اثنين), `status`, `status --candidate`, `list`, `download`, `apply`، ثم
> إعادة النشر واستدعاء المرشح الفائز وأوامر التنظيف (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **لم يتم التحقق منه مباشرةً:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`، وكذلك `cancel` في مهمة قيد التشغيل
> (يعيد cancel على مهمة مكتملة خطأً)&#46; تتحقق الاختبارات دون اتصال من الأوامر والخيارات والملفات النموذجية&#46;

## أهداف التعلّم

بنهاية هذا الدرس، ستتمكن من&#58;

- شرح ما الذي يغيّره محسِّن الوكيل (التعليمات وأوصاف الأدوات والنموذج) وما الذي
  لا يغيّره أبدًا (الشفرة البرمجية أو منطق الأدوات أو أنواع المعلمات).
- إعداد وكيل مستضاف ليكون **جاهزًا للتحسين** باستخدام `load_config()` ومجلد `.agent_configs/baseline/` &#46;
- كتابة مجموعة بيانات تقييم صغيرة بمعايير على مستوى المهمة وتشغيل الحلقة&#58; خط الأساس، ومجموعة البيانات،
  والمقيِّم، والهدف، والمرشحون، والحالة، والتطبيق أو النشر، والتنزيل، والإلغاء، والإدراج&#46;
- قراءة جدول النتائج وتحديد ما إذا كان تحسن الدرجة حقيقيًا&#46;
- الاختيار بين **التحسين**, **وتعديل التعليمات بنفسك** و **إجراء تقييم للدرس 3**.

---

## المتطلبات الأساسية

1. [الدرس 3](../lesson-3-agent-evals/README.md) (التقييمات) و
   [الدرس 4](../lesson-4-agentdeployment/README.md) (نشرت وكيلًا مستضافًا من المصدر).
2. مشروع Microsoft Foundry في منطقة تتوفر فيها
   [الوكلاء المستضافون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   يتوفر تحسين الوكلاء المستضافين في جميع المناطق التي تتوفر فيها الوكلاء المستضافون، باستثناء Norway East&#46;
3. الأدوار&#58; **Foundry User** على المشروع (للنشر والاستدعاء وتشغيل التحسينات)&#46; يتطلب إنشاء
   مشروع أو نشر نموذج مزيدًا من الصلاحيات، مثل (Owner، أو Contributor مع دور لتعيين الأدوار).
4. يجب وجود **`gpt-5.1` نشر** في المشروع&#46; يستخدمه هذا الدرس للوكيل، بينما *نموذج التقييم*
   (يقيّم الإجابات) و *نموذج التحسين* (ينشئ المرشحين)&#46; استخدم `gpt-5.1` للنماذج الثلاثة&#46;
   راجع [جدول إيقاف النماذج](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   قبل التخطيط لاستخدام نموذج&#46;
5. الأدوات&#58; Azure CLI (`az login`), **وAzure Developer CLI (`azd`) 1.40.2** والامتداد
   **`azure.ai.agents` 1.3.1** ، وPython 3&#46;12 أو أحدث&#46; (`azd extension install azure.ai.agents`)التكلفة
6. **تشغيل واحد بثماني مهام ومقيِّم واحد ومرشحين اثنين يقيّم الوكيل على.** خط أساس واحد &#43; مرشحَين
   (× 8 صفوف، ويقيّم المحكِّم كل إجابة&#46; وترد صيغة تقدير Learn) في
   تكلفة محسِّن الوكيل واستخدام الرموز [لا يُعدّ التقدير ولا الرقم الظاهر في المدخل حدًا للإنفاق&#46; احذف ما تنشئه](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   راجع (التنظيف
   [السلامة أولًا](#clean-up)).

> **أثناء التشغيل، يقوم محسِّن الوكيل.** باستدعاء أدوات وكيلك فعليًا **وب**, صلاحيات الوكيل&#46; لا تحسّن مطلقًا وكيلًا تكتب أدواته أو ترسل أو تحذف أي شيء في
> نظام حقيقي&#46; الأدوات المستخدمة في هذا الدرس تقرأ بيانات خيالية محفوظة في الذاكرة فقط&#46;
> 1&#46; ما الذي يفعله محسِّن الوكيل

---

## وما الذي لا يفعله (تزوّد محسِّن الوكيل بـ)

خط أساس **أي الإعداد الذي يحمّله وكيلك اليوم** (، و)مجموعة بيانات **تضم مهامًا مع عمليات تحقق**
(ومقيِّمات), **لتحديد طريقة التقييم** (و) هدف **ثم ينفّذ حلقة متكررة&#58;**. ما الذي يغيّره

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| ما الذي لا يغيّره | التعليمات |
| --- | --- |
| **شفرة Python أو إطار العمل أو محوّل الاستضافة** (`instructions.md`) | أوصاف الأدوات |
| **وأوصاف المعلمات** منطق الأدوات وأنواع المعلمات والقيم الافتراضية والحقول المطلوبة (`tools.json`) | المهارات |
| **مجلد** (؛ للوكلاء المستضافين فقط، ولا يُستخدم في هذا الدرس `skills/` بياناتك أو مصادر المعرفة أو بنيتك الأساسية) | النموذج |
| **فقط إذا زوّدته بنشرات أخرى للبحث بينها** (مجموعة البيانات والمقيِّمات `--target-model`) | يستدعي وكيلك |

عند بدء التشغيل&#46; عند عدم وجود تشغيل نشط، يعيد خط الأساس؛ وأثناء `load_config()` التشغيل، توجّه الخدمة
الشفرة نفسها *إلى مرشح، لذا لن تضطر أبدًا إلى تعديل الشفرة لتجربته&#46;* ما نوع الوكيل؟

### يذكر ملخص Learn أن

وكلاء المطالبات **يُحسَّنون من مدخل Foundry** من خلال علامة التبويب (Optimize **، بينما**
الوكلاء المستضافون) يُحسَّنون باستخدام Azure Developer CLI&#46; يستخدم هذا الدرس CLI، لذا فالهدف هو **وكيل مستضاف** صغير
لا تتطلب وكلاء المطالبات أي تغيير في الشفرة، كما تعرض البوابة تقديرًا للتكلفة **قبل الإرسال؛ وهذا سبب وجيه لتجربة البوابة لاحقًا مع وكيل مطالبات**. الدليل السريع&#58; تحسين وكيل مطالبات
حسِّن أم عدّل يدويًا أم قيّم؟
([الحالة](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### الإجراء المناسب

| لا تعرف بعد ما إذا كان الوكيل جيدًا | ابدأ بتقييم |
| --- | --- |
| الدرس 3 | &#46; إن التحسين دون خط أساس موثوق به يهدر المال&#46; [مشكلة واضحة واحدة](../lesson-3-agent-evals/README.md) نبرة غير مناسبة أو قاعدة مفقودة |
| عدّل التعليمات بنفسك؛ فهذا أسرع ومجاني&#46; (نقاط ضعف صغيرة متعددة عبر المهام، أو رغبتك في تجربة صيغ ونماذج متعددة على نحو عادل) | استخدم محسِّن الوكيل؛ فهو يختبر كل مرشح على مجموعة البيانات نفسها&#46; |
| يكمن الضعف في شفرة الأداة أو البيانات أو الاسترجاع | أصلح الشفرة أو البيانات&#46; لا يغيّر محسِّن الوكيل سوى ما يقرأه النموذج&#46; |
| الوكيل يحقق بالفعل درجة قريبة من الحد الأعلى | لا يوجد ما يمكن تحسينه&#58; تسمي Learn التحسينات الأقل من 0&#46;03 «ضوضاء»&#46; |
| 2&#46; العينة&#58; وكيل تهيئة أولية ضعيف عمدًا | هو وكيل مستضاف صغير لشركة خيالية |

---

## Contoso

`onboarding-agent/` &#46; وله ثلاث (أدوات للقراءة فقط)للعثور على الزملاء ومسار تعلّم وقائمة تحقق
&#46; خط الأساس ضعيف عمدًا من حيث (الغرض، كي يجد محسِّن الوكيل ما يصلحه&#58;)هذا هو التكامل بأكمله&#58;
لأن تعليمات خط الأساس تنص على «عشر كلمات أو أقل»، لا يستطيع الوكيل عرض قائمة تحقق أو

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` إرجاع شفرة برمجية قابلة للاستخدام، لذا تكون درجة الاكتمال وفقًا لكل مهمة

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

منخفضة&#46; وهذه هي الفجوة التي يسدّها محسِّن الوكيل&#46;
مجموعة البيانات `ground_truth` مجموعة البيانات هي

### JSONL

تتضمن مهمة واحدة في كل سطر مع معرّف فريد **، و**: ، ومعايير اختيارية على مستوى المهمة `name`وكل منها `query`بالإضافة إلى معيار محدد قابل للاختبار
`criteria` (&#46; تُشغّل المقيِّمات التي تختارها على كل `name` مهمة؛ وتضيف المعايير عمليات تحقق خاصة بكل مهمة&#46; `instruction`)اكتفِ بثلاث إلى عشر مهام أثناء التعلّم&#46; أدرج حالات طرفية
مثل موضوع غير معروف أو

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

طلب خارج النطاق (، لأن التعليمات الضعيفة تفشل في هذه الحالات&#46;
3&#46; تطبيق عملي)شغّل كل شيء من

---

## &#46; استخدم اسم وكيل

جديدًا وفريدًا `lesson-9-agent-optimizer`تكون أسماء وكلاء Foundry **فريدة ضمن المشروع، لذا يؤدي تكرار الاسم إلى إنشاء إصدار جديد من ذلك الوكيل&#46;**. الخطوة 1&#46; أنشئ مشروع azd وانشر خط الأساس
PowerShell

### bash

**الملاحظة&#58; يجيب خط الأساس بإيجاز، في عشر كلمات أو أقل**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**إذا**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*أفاد بأنك غير مسجل الدخول أو حاول استنساخ قالب من GitHub، فنفّذه داخل.*

> مستودع git `init` وهو النسخة المستنسخة من هذه الدورة
> ثم أعد المحاولة؛ باستخدام (نجح الأمر لدينا، بينما) لم ينجح الاستدعاء العادي&#46; كان ذلك بسبب عدم استقرار تسجيل الدخول في بيئتنا، وليس سلوكًا موثقًا&#46; `--debug` الخطوة 2&#46; شغّل محسِّن الوكيل
> أبسط صيغة تمرر مجموعة البيانات والمقيِّمات مباشرةً&#46;

### يقيّم

ما إذا كان الوكيل قد نفذ المطلوب؛ أما `builtin.task_adherence` فيقارن كل إجابة ب
معايير الصف `builtin.response_completeness` ، وهذا ما يكشف أن خط الأساس مفرط في الإيجاز&#46;
الخيار `ground_truth`المعنى

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| ملف JSONL محلي، أو مجموعة بيانات مسجلة باستخدام | مقيِّم مضمّن أو مخصص&#46; كرر الخيار لإضافة المزيد&#46; |
| --- | --- |
| `--dataset` | النموذج الذي `name:version`. |
| `--evaluator` | يقيّم |
| `--eval-model` | الإجابات&#46; **النموذج الذي** ينشئ |
| `--optimize-model` | المرشحين **في هذه الدورة** &#46; مطلوب&#46; (`gpt-5.1` القيمة الافتراضية)أو |
| `--goal` | `improve_quality` (عدد المرشحين المراد إنشاؤهم&#46; وفقًا لـ Learn&#58; يستغرق إنشاء مرشحين اثنين نحو 5 إلى 10 دقائق؛ والقيمة الافتراضية هي 5&#46;) نشرات أخرى للبحث فيها كنموذج التقديم&#46; استخدمها مع `reduce_cost`. |
| `--max-candidates` | &#46; يُستبعد أي نموذج يطابق النموذج الحالي للوكيل&#46; |
| `--target-model` | أرسل الطلب وأعِد معرّف العملية بدلًا من الانتظار&#46; `--goal reduce_cost`يرفض الإصدار 1&#46;40&#46;2 مع |
| `--no-wait` | وكيل قديم |

> `azd` إذا كانت `azure.ai.agents` 1.3.1 **ملاحظاتك القديمة تذكر هذا الخيار، فأنشئ تقييمًا باستخدام `eval.yaml`**. راجع
> إنشاء مجموعة بيانات تقييم ومقيِّمات `azd ai eval init` (ومرّر
> [، أو استخدم](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> مع ملف طلب تحسين&#46; `--eval <name>`الخطوة 3&#46; راقب التشغيل `--config` يستغرق التشغيل نحو 8 إلى 16 دقيقة لمرشحين اثنين على ثماني مهام&#46; وقد تظهر حالة المرشح

### إذا تعثر البحث قبل إتمام التحقق؛ ومع ذلك ينجح التشغيل&#46;

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

الخطوة 4&#46; راجع أحد المرشحين `-`
الخطوة 5&#46; طبّق المرشح الفائز، وراجع الفروقات، ثم أعد النشر

### يكتب

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### المرشح في

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` ثم `.agent_configs/<candidate-id>/` ينشره&#46; `azd deploy` ينشئ الإصدار مباشرةً عبر
`azd ai agent optimize deploy --candidate <candidate-id>` واجهة API دون المساس بملفاتك&#46; توصي Learn باستخدام
ثم `apply` لأي شيء يتجاوز اختبارًا سريعًا، `deploy` لأن التغيير عندئذٍ يكون قابلًا للمراجعة ومحفوظًا في نظام التحكم بالمصدر&#46;
الخطوة 6&#46; قارن خط الأساس بالإصدار المحسّن

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### استدعِ الوكيل مجددًا بالسؤال نفسه وقارن الإجابة بما ورد في الخطوة 1&#46;

الخطوة 7&#46; إدارة عمليات التشغيل

### لا يعمل إلا عندما تكون المهمة في قائمة الانتظار أو قيد التنفيذ&#46;

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` يجلب ملفًا يحدده المرشح `download` مثل تقرير تحليل التتبّع
؛ استخرج المسارات من (4&#46; قراءة النتائج)تشغيل حقيقي من عملية التحقق
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 8 مهام، ومقيِّمان اثنان،

ونحو 16 دقيقة (طريقة قراءته&#58; `--max-candidates 2`النتائج):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

كيفية قراءتها&#58;

- النتيجة مركّبة وتتراوح من 0.0 إلى 1.0. يتعامل Learn مع المكاسب الأقل من 0.03 على أنها ضوضاء. هذا المكسب
  (+0.28) كبير، لكنه يستند إلى **8 مهام**, لذا اعتبره مؤشرًا، لا دليلًا.
- **التكلفة لكل مهمة** عامل مهم. يكلف الفائز نحو 2.7 ضعف تكلفة خط الأساس لكل مهمة.
- **راجع الفروق قبل النشر.** زادت تعليمات الفائز من سطر واحد إلى نحو 66
  واقتبست أسماءً وإجابات مأخوذة من مجموعة البيانات. وهذا **إفراط في التكيّف مع مجموعة الاختبار**.
  أعِد اختبار الوكيل بعد تطبيق التغييرات على مهام لم يرها المحسّن من قبل (ملف محجوز، أو الدرس 3 الخاص بـ
  التقييم) قبل نشره.
- إذا كانت درجات جميع المرشحين أقل من درجة خط الأساس، فلا تنشرهم. هذه نتيجة صحيحة.
- عندما يحقق خط الأساس بالفعل الدرجة 1.0، تتوقف المهمة مبكرًا («يحقق جميع المرشحين بالفعل
  درجات كاملة»). وقد أظهر ذلك تشغيلان للتحقق: خط أساس يحقق بالفعل شروط المُقيّم
  لا يترك للمحسّن شيئًا لتحسينه، لذا اجعل مجموعة البيانات أصعب أو تخطَّ التحسين.

النتائج العملية من عملية التحقق:

- `builtin.task_adherence` وحده سجّل لخط أساس مقتضب درجة 1.0، لأن الوكيل اتبع بالفعل تعليماته
  الخاصة. إضافة `builtin.response_completeness` إلى جانب `ground_truth` لكل صف هي ما
  كشف عن نقطة الضعف. اختر مُقيِّمات تقيس ما تريد تحسينه.
- في النتائج التي جرى تنزيلها لكل مهمة، لم تذكر مبررات المُقيّم
  `criteria`على مستوى المهمة، لذا لا تعتمد عليها وحدها؛ استخدم `ground_truth` ومُقيِّمات.
- سجّل المرشح الذي اقتصر على الأدوات في إحدى الجولات درجة أقل من خط الأساس. قد تكون درجات المرشحين أسوأ.
- `apply` يكتب `.agent_configs/<candidate>/`، و `baseline_opt_<job>` مجلدًا احتياطيًا، ويضبط
  `OPTIMIZATION_CANDIDATE_ID` ضمن الخدمة `env` في `azure.yaml`، وهي الطريقة التي
  `load_config()` يختار بها المرشح بعد `azd deploy <service-name>`.
- تعيد واجهة CLI كتابة `metadata.yaml` باستخدام المفتاح `tool_file` (المفرد).
- `azd ai agent init` كتب نقطة نهاية مشروعك في `azure.yaml`؛ احتفظ بهذا الملف خارج نظام التحكم بالمصادر.

---

## التنظيف

تترك عمليات تشغيل المحسّن موارد في مشروعك. احذفها عند الانتهاء:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

شغّله من مجلد مشروع azd. `<service-name>` هو المفتاح الموجود ضمن `services:` في `azure.yaml`,
وقد يختلف عن اسم الوكيل المنشور `name:`. يرفض azd اسم وكيل ليس أيضًا اسم
خدمة. احتفظ بـ `--force` بعد استدعاء الوكيل: من دونه قد ترد الخدمة بـ
HTTP 409 لأن الجلسات تمنع الحذف.

ليس الوكيل وحده ما يتم إنشاؤه. تسجّل كل مهمة أيضًا **تقييمًا**
(`agent_optimization_eval_...`)، وواحدة من `opt-inline-...` **مجموعات البيانات**, وواحدة من `eval-data-<timestamp>`
مجموعات البيانات لكل تشغيل تقييم. في عملية التحقق لهذا الدرس، خلّفت ثلاث مهام 3 تقييمات و
43 مجموعة بيانات (40 تشغيل تقييم). تأتي أوامر التقييم من إضافة `azure.ai.evaluations`
وأوامر مجموعات البيانات من إضافة `azure.ai.dataset` منفصلة. كلتاهما
**Beta**, ولا تتضمن حزمة `microsoft.foundry` أيًا منهما. ثبّتهما، ثم احذف
المخلّفات من مجلد مشروع azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

يؤدي حذف تقييم إلى إزالة عمليات تشغيله، لا مجموعات بياناته، لذا احذف كليهما. كما تُستخدم البادئة `eval-data-`
لمجموعات البيانات التي تخلّفها سير العمل الأخرى `azd ai eval` مثلًا في
[الدرس 13](../lesson-13-agent-cicd/README.md)، لذا افتح مجموعة بيانات وتحقق من صفوفها ووقت إنشائها
قبل حذفها باستخدام البادئة. لا يوجد أمر `optimize delete` في الإصدار 1.3.1، لذا تبقى المهام في
`optimize list` السجل.

---

## استكشاف الأخطاء وإصلاحها

| العَرَض | السبب المحتمل | الحل |
| --- | --- | --- |
| `optimize` يعيد HTTP 400 | الاشتراك غير مسموح به للمعاينة | اطلب من جهة اتصالك في Microsoft منحك حق الوصول (Learn). |
| `legacy optimization/eval configuration is not supported` | وكيل قديم `eval.yaml` أو ملف `--config` يحتوي على `agent` مفتاح في المستوى الأعلى | استخدم الخيارات، `--eval`أو ملف طلب تحسين حالي. |
| `a dataset is required` / `at least one evaluator is required` | مفقود `--dataset` أو `--evaluator` | مرّر كليهما. |
| `optimization_model ... required` | لا يوجد `--optimize-model` | مرّر `gpt-5.1` نموذجًا منشورًا. |
| لم يُعثر على إعدادات عند بدء التشغيل | `.agent_configs/baseline` لم يُنشر | أبقِ المجلد بجوار `main.py` وبعيدًا عن `.agentignore`. |
| المهمة عالقة | مشكلة في الخدمة | `azd ai agent optimize cancel <operation-id>` ثم أعد المحاولة. |
| HTTP 429 | حصة النموذج المشتركة | انتظر ثم أعد المحاولة؛ واستخدم صفوفًا ومرشحين أقل. |

---

## المصادر

- [ما مُحسّن الوكيل؟](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [اجعل وكيلك جاهزًا للتحسين](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [حسّن تعليمات الوكيل ومهاراته وأدواته ونماذجه](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [أنشئ مجموعة بيانات للتقييم ومُقيِّمات](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [تكلفة مُحسّن الوكيل واستهلاك الرموز](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [البدء السريع: حسّن وكيلًا مستضافًا](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## الخطوات التالية

- العودة إلى [الدرس 3: تقييمات الوكلاء](../lesson-3-agent-evals/README.md) لبناء مُقيِّمات أقوى.
- انتقل إلى [الدرس 12: مراقبة الإنتاج](../lesson-12-production-monitoring/README.md) لمراقبة الوكيل المحسّن في بيئة الإنتاج.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->