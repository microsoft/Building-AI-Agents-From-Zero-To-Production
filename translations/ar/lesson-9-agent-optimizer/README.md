# الدرس 9: حسِّن وكيلك باستخدام Agent Optimizer (معاينة)

في [الدرس 3](../lesson-3-agent-evals/README.md) قست أداء وكيل. والآن دع Microsoft
Foundry **يحسّنه نيابةً عنك**. يعمل **محسِّن الوكلاء** على تشغيل وكيلك مقابل مجموعة اختبار صغيرة،
ويقيّم الإجابات، ويقترح تكوينات أفضل، ويقيّمها أيضًا، ثم يخبرك أيها فاز.
تراجع الخيار الفائز وتطبّقه ثم تعيد النشر.

> **معاينة.** محسِّن الوكلاء وأمر `azd ai agent optimize` متاحان في **المعاينة**
> (اطّلعت Microsoft Learn على الوثائق في 10 ديسمبر 2026). وهذا يعني لك أن الأوامر والخيارات والمخرجات قد
> تتغير بين الإصدارات، وأن
> [شروط الاستخدام الإضافية لمعاينات Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> تنطبق، وقد يلزم السماح باستخدامه في اشتراكك (تذكر Learn ظهور خطأ HTTP 400 بشأن
> `optimize` «الاشتراك غير مدرج في قائمة السماح»). ثبّت إصدارات أدواتك وأعد قراءة
> `azd ai agent optimize --help` قبل الاعتماد على خيار. كل تشغيل **يستدعي نماذجك و
> وكيلك**, لذلك يترتب عليه تكلفة.

> **ما الذي تم التحقق منه في هذا المستودع.** شُغّل مباشرةً في 10 ديسمبر 2026 باستخدام `azd` 1.40.2 و
> `azure.ai.agents` 1.3.1: init وdeploy وinvoke و `optimize` (الخيارات المباشرة، `gpt-5.1` لكلا
> النموذجين، مع مرشحين اثنين), `status`, `status --candidate`, `list`, `download`, `apply`، وإعادة
> نشر الخيار الفائز واستدعائه، وأوامر التنظيف (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **لم يُتحقق منه مباشرةً:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`، و `cancel` في مهمة قيد التشغيل
> (يعيد cancel في مهمة مكتملة خطأً). تتحقق الاختبارات دون اتصال من الأوامر والخيارات والملفات النموذجية.

## أهداف التعلم

بنهاية هذا الدرس ستتمكن من:

- شرح ما الذي يغيّره محسِّن الوكلاء (التعليمات وأوصاف الأدوات والنموذج) وما الذي
  لا يغيّره أبدًا (الشفرة البرمجية وبيئة الأدوات وأنواع المعلمات).
- إعداد وكيل مستضاف ليكون جاهزًا لـ **المحسِّن** باستخدام `load_config()` ومجلد `.agent_configs/baseline/` .
- كتابة مجموعة بيانات تقييم صغيرة بمعايير على مستوى المهمة وتشغيل الحلقة: خط الأساس، ومجموعة البيانات،
  والمقيِّم، والهدف، والمرشحون، والحالة، والتطبيق أو النشر، والتنزيل، والإلغاء، والإدراج.
- قراءة جدول النتائج وتحديد ما إذا كان التحسن في الدرجة حقيقيًا.
- الاختيار بين **التحسين**, **وتحرير التعليمات بنفسك** و **إجراء تقييم للدرس 3**.

---

## المتطلبات الأساسية

1. [الدرس 3](../lesson-3-agent-evals/README.md) (التقييمات) و
   [الدرس 4](../lesson-4-agentdeployment/README.md) (نشرت وكيلًا مستضافًا من الشفرة المصدرية).
2. مشروع Microsoft Foundry في منطقة تتوفر فيها
   [الوكلاء المستضافون](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   يتوفر تحسين الوكلاء المستضافين في جميع المناطق التي تتوفر فيها الوكلاء المستضافة، باستثناء Norway East.
3. الأدوار: **Foundry User** في المشروع (للنشر والاستدعاء وتشغيل التحسينات). يتطلب إنشاء
   مشروع أو عملية نشر نموذج دورًا إضافيًا، إما (Owner، أو Contributor مع دور لتعيين الأدوار).
4. عملية **`gpt-5.1` نشر** في المشروع. يستخدم هذا الدرس ذلك للوكيل، و *نموذج التقييم*
   (لتقييم الإجابات) و *نموذج التحسين* (لكتابة المرشحين). استخدم `gpt-5.1` للنماذج الثلاثة كلها.
   تحقق من [جدول إيقاف النماذج](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   قبل التخطيط لاستخدام نموذج ما.
5. الأدوات: Azure CLI (`az login`), **وAzure Developer CLI (`azd`) 1.40.2** والإضافة
   **`azure.ai.agents` 1.3.1** ، وPython 3.12 أو أحدث. (`azd extension install azure.ai.agents`)، وPython 3.12 أو أحدث.
6. **التكلفة.** في تشغيل واحد يضم 8 مهام ومقيِّمًا واحدًا ومرشحين اثنين، يُقيَّم الوكيل على
   (خط أساس واحد + مرشحين اثنين) × 8 صفوف، ويقيّم المحكِّم كل إجابة. معادلة التقدير لدى Learn
   موجودة في [تكلفة محسِّن الوكلاء واستخدام الرموز](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   ليس التقدير ولا الرقم المعروض في المدخل حدًا للإنفاق. احذف ما أنشأته (راجع
   [التنظيف](#clean-up)).

> **السلامة أولًا.** أثناء التشغيل، يستدعي المحسِّن **أدوات وكيلك فعليًا**, باستخدام
> أذونات الوكيل. لا تحسّن مطلقًا وكيلًا تكتب أدواته أو ترسل أو تحذف أي شيء في
> نظام حقيقي. الأدوات في هذا الدرس لا تقرأ إلا بيانات خيالية محفوظة في الذاكرة.

---

## 1. ما الذي يفعله المحسِّن (وما الذي لا يفعله)

تزوّد المحسِّن بـ **خط أساس** (أي التكوين الذي يحمّله وكيلك اليوم)، و **مجموعة بيانات**
(تتضمن مهامًا مع عمليات تحقق), **ومقيِّمات** (لتحديد كيفية التقييم) و **هدف**. ثم ينفذ حلقات متتابعة:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| يغيّر | لا يغيّر |
| --- | --- |
| **التعليمات** (`instructions.md`) | شفرة Python أو إطار العمل أو محوّل الاستضافة لديك |
| **أوصاف الأدوات** وأوصاف المعلمات (`tools.json`) | منطق الأدوات وأنواع المعلمات والقيم الافتراضية والحقول المطلوبة |
| **المهارات** (و `skills/` مجلد، للوكلاء المستضافين فقط؛ لا يُستخدم في هذا الدرس) | بياناتك أو مصادر المعرفة أو البنية الأساسية |
| **النموذج** (إلا إذا زودته بعمليات نشر أخرى ليبحث فيها `--target-model`) | مجموعة البيانات والمقيِّمات |

يستدعي وكيلك `load_config()` عند بدء التشغيل. عندما لا تكون هناك عملية تشغيل نشطة، يعيد خط الأساس؛ وأثناء
التشغيل، توجّه الخدمة *الشفرة نفسها* إلى مرشح، فلا تحتاج أبدًا إلى تعديل الشفرة لتجربته.

### ما نوع الوكيل؟

يذكر الاستعراض العام في Learn أن **وكلاء المطالبات** يُحسَّنون من مدخل Foundry (من خلال **علامة التبويب Optimize**
،) وأن **الوكلاء المستضافين** يُحسَّنون باستخدام Azure Developer CLI. يستخدم هذا الدرس CLI، لذا فإن الهدف هو
وكيل مستضاف **صغير**. لا تحتاج وكلاء المطالبات إلى تغيير الشفرة، كما تعرض المدخل تقديرًا للتكلفة
قبل الإرسال، وهذا سبب وجيه لتجربة المدخل لاحقًا مع وكيل مطالبات
([البدء السريع: تحسين وكيل مطالبات](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### التحسين أم التحرير يدويًا أم التقييم؟

| الحالة | الإجراء المناسب |
| --- | --- |
| لا تعرف بعد ما إذا كان الوكيل جيدًا | أجرِ [تقييمًا للدرس 3](../lesson-3-agent-evals/README.md) أولًا. فالتحسين دون خط أساس موثوق يهدر المال. |
| وجود خطأ واضح واحد (نبرة خاطئة أو قاعدة مفقودة) | حرّر التعليمات بنفسك. فهذا أسرع ومجاني. |
| وجود أوجه قصور صغيرة متعددة في المهام، أو رغبتك في تجربة إعادة صياغة ونماذج متعددة بعدل | استخدم المحسِّن: فهو يختبر كل مرشح على مجموعة البيانات نفسها. |
| يكمن الضعف في شفرة الأداة أو البيانات أو الاسترجاع | أصلح الشفرة أو البيانات. فالمحسِّن لا يغيّر إلا ما يقرأه النموذج. |
| تحصل نتيجة الوكيل بالفعل على درجة مرتفعة | لا مكسب يُذكر: تصف Learn المكاسب الأقل من 0.03 بأنها «ضوضاء». |

---

## 2. المثال: وكيل تهيئة ضعيف عمدًا

`onboarding-agent/` وكيل مستضاف صغير لشركة خيالية تُدعى (Contoso). لديه ثلاث
أدوات للقراءة فقط (للعثور على زملاء، والعثور على مسار تعلّم، والحصول على قائمة تحقق). خط الأساس لديه ضعيف في
الغرض، ما يمنح المحسِّن شيئًا ليصلحه:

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

`main.py` هو التكامل بأكمله:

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

بما أن تعليمات خط الأساس تنص على «عشر كلمات أو أقل»، لا يستطيع الوكيل عرض قائمة تحقق أو
إرجاع شفرة قابلة للاستخدام، لذا فإن مدى اكتمال الإجابة لكل `ground_truth` منخفض. وهذه هي الفجوة التي يسدّها المحسِّن.

### مجموعة البيانات

تتكون مجموعة البيانات من **JSONL**: يحتوي كل سطر على مهمة واحدة معرّفة بمعرّف فريد `name`، و `query`، ومعايير اختيارية على مستوى المهمة
`criteria` (وكل معيار منها `name` بالإضافة إلى معيار محدد قابل للاختبار `instruction`). تعمل المقيِّمات التي تختارها على كل
مهمة؛ وتضيف المعايير عمليات تحقق لكل مهمة.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

اقتصر على 3 إلى 10 مهام أثناء التعلم. أدرج الحالات الحدّية (مثل موضوع غير معروف أو طلب خارج نطاق
الاختصاص)، لأن التعليمات الضعيفة تظهر في هذه الحالات.

---

## 3. تطبيق عملي

نفّذ كل شيء من `lesson-9-agent-optimizer`. استخدم اسم وكيل **جديدًا وفريدًا**. تكون وكلاء Foundry
فريدة بالاسم ضمن المشروع، لذا فإن إعادة استخدام اسم تنشئ إصدارًا جديدًا من ذلك الوكيل.

### الخطوة 1. أنشئ مشروع azd وانشر خط الأساس

**PowerShell**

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

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*ما لوحظ: يجيب خط الأساس بإيجاز، بعشر كلمات أو أقل.*

> إذا `init` أشار إلى أنك غير مسجّل الدخول أو حاول استنساخ قالب من GitHub، فنفّذه داخل
> مستودع git (أي النسخة المستنسخة من هذه الدورة) ثم أعد المحاولة؛ باستخدام `--debug` نجح الأمر لدينا عندما
> لم ينجح الاستدعاء المباشر. كان ذلك تعثرًا في تسجيل الدخول في بيئتنا، وليس سلوكًا موثقًا.

### الخطوة 2. شغّل المحسِّن

تُمرر الصيغة الأبسط مجموعة البيانات والمقيِّمات مباشرةً. `builtin.task_adherence` يقيّم
ما إذا كان الوكيل قد نفّذ المطلوب؛ أما `builtin.response_completeness` فيقارن كل إجابة بـ
معايير الصف `ground_truth`، وهو ما يكشف خط الأساس المفرط في الإيجاز.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| الخيار | المعنى |
| --- | --- |
| `--dataset` | ملف JSONL محلي، أو مجموعة بيانات مسجلة باستخدام `name:version`. |
| `--evaluator` | مقيِّم مدمج أو مخصص. كرر الخيار لإضافة المزيد. |
| `--eval-model` | النموذج الذي **يقيّم** الإجابات. |
| `--optimize-model` | النموذج الذي **يكتب** المرشحين (`gpt-5.1` في هذه الدورة). مطلوب. |
| `--goal` | `improve_quality` (القيمة الافتراضية) أو `reduce_cost`. |
| `--max-candidates` | عدد المرشحين المراد إنشاؤهم. تذكر Learn أن مرشحين اثنين يستغرقان نحو 5 إلى 10 دقائق؛ والقيمة الافتراضية هي 5. |
| `--target-model` | عمليات نشر أخرى للبحث بينها عن نموذج التقديم. استخدم هذا الخيار مع `--goal reduce_cost`. تُستبعد النماذج المطابقة للنموذج الحالي للوكيل. |
| `--no-wait` | أرسل الطلب وأعِد معرّف العملية بدلًا من الانتظار. |

> `azd` في الإصدار 1.40.2، يؤدي استخدام `azure.ai.agents` 1.3.1 **إلى رفض وسيط الوكيل القديم `eval.yaml`**. إذا كانت
> ملاحظاتك القديمة تشير إليه، فأنشئ تقييمًا باستخدام `azd ai eval init` (راجع
> [إنشاء مجموعة بيانات تقييم ومقيِّمات](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> واذكر `--eval <name>`، أو استخدم `--config` مع ملف طلب تحسين.

### الخطوة 3. راقب التشغيل

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

يستغرق التشغيل نحو 8 إلى 16 دقيقة لمرشحين اثنين عبر 8 مهام. وقد تظهر حالة المرشح `-`
إذا توقف البحث قبل إكمال التحقق؛ ومع ذلك ينجح التشغيل.

### الخطوة 4. راجع أحد المرشحين

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### الخطوة 5. طبّق الخيار الفائز، وراجع الفرق، ثم أعد النشر

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` يكتب المرشح في `.agent_configs/<candidate-id>/` ثم `azd deploy` ينشره.
`azd ai agent optimize deploy --candidate <candidate-id>` ينشئ الإصدار مباشرةً عبر
واجهة API دون المساس بملفاتك. توصي Learn باستخدام `apply` ثم `deploy` لأي شيء يتجاوز
اختبارًا سريعًا، إذ يجعل ذلك التغيير قابلًا للمراجعة ومحفوظًا في التحكم بالمصدر.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### الخطوة 6. قارن خط الأساس بالنسخة المحسّنة

استدعِ السؤال نفسه مرة أخرى وقارنه بما حدث في الخطوة 1.

### الخطوة 7. إدارة عمليات التشغيل

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` لا يعمل إلا عندما تكون المهمة في قائمة الانتظار أو قيد التنفيذ. `download` يجلب ملفًا يحدده أحد المرشحين
على أنه (مثل تقرير تحليل التتبّع)؛ احصل على المسارات من
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. قراءة النتائج

تشغيل حقيقي من عملية التحقق (8 مهام ومقيِّمان اثنان، `--max-candidates 2`نحو 16 دقيقة):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

طريقة قراءته:

- الدرجة مركّبة وتتراوح من 0.0 إلى 1.0. تعتبر Learn المكاسب الأقل من 0.03 ضجيجًا. هذا المكسب
  (+0.28) كبير، لكنه يستند إلى **8 مهام**, لذا اعتبره مؤشرًا، لا دليلًا قاطعًا.
- **التكلفة لكل مهمة** مهمة. تكلفة الخيار الفائز لكل مهمة أعلى بنحو 2.7 مرة من خط الأساس.
- **راجع الفروق قبل النشر.** زادت التعليمات الفائزة من سطر واحد إلى نحو 66
  واقتبست أسماءً وإجابات مأخوذة من مجموعة البيانات. وهذا **إفراط في التكيّف مع مجموعة الاختبار**.
  أعِد اختبار الوكيل بعد تطبيق التغييرات على مهام لم يرها المحسِّن قط (ملف منفصل للاختبار، أو تقييم الدرس 3
  التقييم) قبل نشره.
- إذا كانت درجة كل الخيارات المرشحة أقل من خط الأساس، فلا تنشرها. فهذه نتيجة صحيحة.
- إذا كانت درجة خط الأساس 1.0 بالفعل، تتوقف المهمة مبكرًا («تحقق جميع الخيارات المرشحة بالفعل
  درجات كاملة»). وقد أظهر تشغيلان للتحقق ذلك: خط أساس يستوفي بالفعل متطلبات أداة التحكيم
  لا يترك للمحسِّن ما يمكن تحسينه، لذا اجعل مجموعة البيانات أصعب أو تخطَّ التحسين.

نتائج عملية من عملية التحقق:

- `builtin.task_adherence` وحده منح خط أساس مقتضبًا درجة 1.0، لأن الوكيل اتبع بالفعل
  تعليماته الخاصة. إن إضافة `builtin.response_completeness` بالإضافة إلى `ground_truth` لكل صف هو ما
  كشف نقطة الضعف. اختر أدوات تقييم تقيس ما تريد تحسينه.
- في النتائج التي تم تنزيلها لكل مهمة، لم تستشهد مبررات أداة التحكيم بـ
  `criteria`على مستوى المهمة، لذا لا تعتمد عليها وحدها؛ واستخدم `ground_truth` وأدوات التقييم.
- حصل الخيار المرشح الذي يستخدم الأدوات فقط على درجة أقل من خط الأساس في إحدى عمليات التشغيل. قد تكون الخيارات المرشحة أسوأ.
- `apply` يكتب `.agent_configs/<candidate>/`، و `baseline_opt_<job>` مجلدًا احتياطيًا، ويضبط
  `OPTIMIZATION_CANDIDATE_ID` ضمن الخدمة `env` في `azure.yaml`، وهي الطريقة التي
  `load_config()` يختار بها الخيار المرشح بعد `azd deploy <service-name>`.
- تعيد CLI كتابة `metadata.yaml` باستخدام المفتاح `tool_file` (المفرد).
- `azd ai agent init` كتب نقطة نهاية مشروعك في `azure.yaml`؛ أبقِ هذا الملف خارج نظام التحكم بالمصادر.

---

## التنظيف

تترك عمليات تشغيل المحسِّن موارد في مشروعك. احذفها عند الانتهاء:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

شغّله من مجلد مشروع azd. `<service-name>` هو المفتاح ضمن `services:` في `azure.yaml`,
وقد يختلف ذلك عن وكيل النشر `name:`. يرفض azd اسم وكيل ليس أيضًا اسم
خدمة. احتفظ بـ `--force` بعد استدعاء الوكيل: فبدونه قد ترد الخدمة برمز
HTTP 409 لأن الجلسات تمنع الحذف.

ليس الوكيل هو العنصر الوحيد الذي يتم إنشاؤه. تسجّل كل مهمة أيضًا **تقييمًا**
(`agent_optimization_eval_...`)واحدًا، و `opt-inline-...` **مجموعة بيانات**, واحدة، و `eval-data-<timestamp>`
مجموعة بيانات لكل تشغيل تقييم. في عملية التحقق لهذا الدرس، خلّفت ثلاث مهام 3 تقييمات و
43 مجموعة بيانات (40 عملية تشغيل للتقييم). تأتي أوامر التقييم من `azure.ai.evaluations`
الامتداد، وأوامر مجموعات البيانات من امتداد `azure.ai.dataset` منفصل. وكلاهما
**تجريبي**, ولا تتضمن الحزمة `microsoft.foundry` الحزمة أيًا منهما. ثبّت الامتدادين، ثم احذف العناصر المتبقية
من مجلد مشروع azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

يحذف حذف التقييم عمليات التشغيل المرتبطة به، لكنه لا يحذف مجموعات البيانات؛ لذا احذف كليهما. وتُستخدم البادئة `eval-data-`
أيضًا لمجموعات البيانات التي تخلّفها مسارات عمل أخرى، مثلًا في `azd ai eval` مسارات العمل، على سبيل المثال في
[الدرس 13](../lesson-13-agent-cicd/README.md)؛ لذا افتح مجموعة بيانات وتحقق من صفوفها ووقت إنشائها
قبل حذفها باستخدام البادئة. لا يوجد أمر `optimize delete` في الإصدار 1.3.1، لذا تظل المهام في
`optimize list` السجل.

---

## استكشاف الأخطاء وإصلاحها

| العَرَض | السبب المحتمل | الحل |
| --- | --- | --- |
| `optimize` يعرض HTTP 400 | الاشتراك غير مسموح به للمعاينة | اطلب الوصول من جهة اتصال Microsoft لديك (Learn). |
| `legacy optimization/eval configuration is not supported` | وكيل قديم `eval.yaml` أو ملف `--config` يحتوي على مفتاح `agent` في المستوى الأعلى | استخدم العلامات، `--eval`أو ملف طلب تحسين حديثًا. |
| `a dataset is required` / `at least one evaluator is required` | عنصر مفقود `--dataset` أو `--evaluator` | مرّر كليهما. |
| `optimization_model ... required` | لا يوجد `--optimize-model` | مرّر نموذجًا منشورًا `gpt-5.1` . |
| لم يتم العثور على إعدادات عند بدء التشغيل | `.agent_configs/baseline` غير منشور | أبقِ المجلد بجوار `main.py` وبعيدًا عن `.agentignore`. |
| المهمة متوقفة | مشكلة في الخدمة | `azd ai agent optimize cancel <operation-id>` وأعِد المحاولة. |
| HTTP 429 | حصة النموذج مشتركة | انتظر ثم أعد المحاولة؛ واستخدم عددًا أقل من الصفوف والخيارات المرشحة. |

---

## المصادر

- [ما أداة تحسين الوكيل؟](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [اجعل وكيلك جاهزًا للتحسين](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [حسّن تعليمات الوكيل ومهاراته وأدواته ونماذجه](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [أنشئ مجموعة بيانات للتقييم وأدوات للتقييم](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [تكلفة أداة تحسين الوكيل واستخدام الرموز](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [البدء السريع: تحسين وكيل مستضاف](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## الخطوات التالية

- العودة إلى [الدرس 3: تقييمات الوكيل](../lesson-3-agent-evals/README.md) لبناء أدوات تقييم أقوى.
- انتقل إلى [الدرس 12: مراقبة الإنتاج](../lesson-12-production-monitoring/README.md) لمراقبة الوكيل المحسّن في بيئة الإنتاج.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->