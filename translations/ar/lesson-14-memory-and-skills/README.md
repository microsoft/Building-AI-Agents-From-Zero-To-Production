# الدرس 14: الذاكرة طويلة الأمد والمهارات القابلة لإعادة الاستخدام لوكلاء Foundry (معاينة)

> **الحالة: معاينة. آخر مراجعة لمعلومات Learn: 10 ديسمبر 2026.** مخازن الذاكرة، وأداة البحث في الذاكرة، ومهارات Foundry
> ووسيط Microsoft Copilot كلها ميزات في المعاينة. قد تتغير الأسماء والحدود والمناطق
> والقدرات. راجع [الشروط التكميلية لاستخدام إصدارات Microsoft Azure Preview](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## ما ستتعلمه

- كيف يحتفظ **مخزن الذاكرة** بمعلومات عن المستخدم عبر المحادثات، وكيف يختلف ذلك عن
  تخزين المحادثات في [الدرس 5](../lesson-5-hosted-agents-production/README.md).
- كيفية تحديد نطاق الذاكرة لكل مستخدم، وإرفاقها بوكيل باستخدام أداة البحث في الذاكرة، وحذف
  ذكريات المستخدم.
- كيفية إنشاء **مهارة** (ذات إصدار `SKILL.md` حزمة)، ونشر الإصدار 2، وإرفاق إصدار محدد
  بوكالة.
- كيف تختلف المهارات عن الأدوات وخوادم MCP التي أدرتها في [الدرس 6](../lesson-6-toolbox/README.md).

## المتطلبات الأساسية

| المتطلب | التفاصيل |
|------|--------|
| مشروع Foundry | مشروع Microsoft Foundry في منطقة تدعم الذاكرة (ووسيط Copilot لخطوة إرفاق المهارة). راجع صفحات Learn في [المصادر](#sources). |
| الدور | مستخدم Foundry في المشروع |
| نموذج المحادثة | عملية `gpt-5.1` نشر (`FOUNDRY_MODEL`) |
| نموذج التضمين | عملية نشر نموذج تضمين في المشروع نفسه (`MEMORY_EMBEDDING_MODEL`). يستخدم مثال Learn `text-embedding-3-small`. تحقق من جدول إيقاف النماذج قبل الاختيار. |
| الأدوات | Python 3.12 أو أحدث، وAzure CLI مسجّل الدخول (`az login`), `azd` الإصدار 1.40.2 أو أحدث مع ملحق `azure.ai.skills` الإصدار 1.0.1 |
| الحزم | `pip install -r requirements.txt` (يستخدم `azure-ai-projects` 2.11.0) |
| التكلفة | تُحتسب تكلفة نشر نموذج التضمين واستدعاءات النماذج واستخراج الذاكرة. أبقِ السعة منخفضة ونظّف الموارد في النهاية. |

## 1. المفاهيم

### الذاكرة مقابل سجل المحادثة

| | تخزين المحادثات (الدرس 5) | مخزن الذاكرة (هذا الدرس، معاينة) | السجل الذي تخزّنه بنفسك |
|---|---|---|---|
| يحتوي على | كل دور في محادثة واحدة | حقائق مستخلصة عن المستخدم وملخصات وتعليمات متعلمة | ما تصممه |
| مدة البقاء | محادثة واحدة | عبر المحادثات، باستخدام مفتاح `scope` | حتى تحذفه |
| الاستخراج | لا شيء (إعادة التشغيل) | ينفّذه نموذج محادثة نيابةً عنك، ثم يُضمَّن لإجراء البحث | تكتبه بنفسك |
| يتطلب | معرّف محادثة | نموذج محادثة، ونموذج تضمين، ونطاقًا لكل مستخدم | قاعدة بيانات ورمز استرجاع |
| الحذف | احذف المحادثة | `delete_scope` لمستخدم واحد، أو احذف المخزن | الرمز الخاص بك |

استخدم الذاكرة لتخزين الحقائق التي *تعلمها* الوكيل عن شخص ما. استخدم Foundry IQ أو AI Search للمعرفة المنسقة الخاصة
بالشركة، والبحث في الملفات لمستندات المستخدم نفسه.

### المهارات مقابل الأدوات مقابل MCP

| | أداة أو خادم MCP ([الدرس 6](../lesson-6-toolbox/README.md)) | مهارة (هذا الدرس، معاينة) |
|---|---|---|
| ماهيتها | نقطة نهاية قابلة للاستدعاء *تنفّذ* شيئًا ما | مجلد يحتوي على ملف `SKILL.md` يخبر النموذج *بكيفية* تنفيذ شيء ما |
| إدارة الإصدارات | إصدارات صندوق الأدوات | إصدارات مهارات غير قابلة للتغيير، بالإضافة إلى إصدار افتراضي قابل للتغيير |
| تشغيل التعليمات البرمجية | نعم، على الخادم | لا، إنها تعليمات (بالإضافة إلى ملفات مرجعية اختيارية) |

يمكن تثبيت مهارة على وكيل موجّه يستخدم وسيط Microsoft Copilot (للمعاينة)، أو إرفاقها بـ
صندوق أدوات، أو تنزيلها إلى مشروع وكيل.

## 2. الذاكرة

### إنشاء عملية نشر نموذج التضمين

يحتاج مخزن الذاكرة إلى عملية نشر نموذج تضمين. أنشئ واحدة في حساب Foundry الخاص بك (توجد عمليات النشر في
الحساب، وليس الاشتراك). السعة 1 كافية لهذا الدرس. إذا لم يكن `Standard` متاحًا
في منطقتك، فاستخدم `GlobalStandard`.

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

### تعيين البيئة

انسخ `.env.example`وامْلأ القيم وصدّرها. مثال لجلسة واحدة:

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

### إنشاء المخزن والوكيل، ثم تشغيل العرض التوضيحي

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` ينشئ مخزن الذاكرة (`MemoryStoreDefaultDefinition` باستخدام نموذجي المحادثة والتضمين،
مع تمكين ملف تعريف المستخدم وملخص المحادثة) ووكيل موجّه يتضمن `MemorySearchPreviewTool`. نطاق الأداة هو
، ويملؤه Foundry من `{{$userId}}`الترويسة التي ترسلها مع كل استدعاء. `x-memory-user-id` الترويسة التي ترسلها مع كل استدعاء.

`demo` يشغّل ثلاث محادثات:

1. تقول Alice إنها نباتية، وتحب القهوة المحمصة تحميصًا داكنًا، وتعمل بلغة Python.
2. ينتظر البرنامج **مرة واحدة** (70 ثانية افتراضيًا) لأن الاستخراج غير متزامن وتؤخره آلية إزالة تكرار الطلبات
   `update_delay`.
3. تسأل محادثة جديدة تمامًا لـ Alice عمّا تطلبه. يسترجع الوكيل حقائقها.
4. تطرح محادثة جديدة لـ Bob السؤال نفسه. لا يعرف الوكيل شيئًا عنه.

المخرجات المرصودة (مختصرة):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### فحص ذكريات مستخدم وحذفها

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

تضمنت العناصر الخمسة حقائق من الملف الشخصي، وملخصًا للمحادثة، وعنصرين *إجرائيين* من الذكريات (لتعليمات
متعلّمة). الذاكرة الإجرائية مفعّلة افتراضيًا، لذا توقّع أكثر من الحقائق التي أدخلتها.

### الخصوصية والأمان

- تخزّن الذاكرة بيانات شخصية. أخبر المستخدمين بما يتم الاحتفاظ به، ووفّر لهم طريقة لحذفه
  (`delete_scope` لكل مستخدم؛ فحذف المخزن لا يمكن التراجع عنه).
- استخدم `user_profile_details` لاستبعاد البيانات الحساسة، واضبط `default_ttl_seconds` (عند الإنشاء)
  لتعيين انتهاء الصلاحية تلقائيًا.
- قد تتعرض الذاكرة للتسميم عبر حقن المطالبات. استخدم Content Safety واختبرها ضد الهجمات.
- الحدود: 100 نطاق لكل مخزن و10,000 ذكرى لكل نطاق. غير مدعوم مع VNet.

## 3. المهارات

إصدارا المهارة في هذا المجلد هما `skills/dev-onboarding/v1` و `v2`. يضيف الإصدار 2 خطوة
إلزامية للتدريب الأمني. يحتوي كل مجلد على ملف `SKILL.md` يتضمن `name` و `description` و
بيانات وصفية تمهيدية (وكلاهما غير موضوع بين علامتي اقتباس؛ الاسم أحرف صغيرة وأرقام وواصلات، وبحد أقصى 64 حرفًا).

### باستخدام azd

مجموعة الأوامر بصيغة `azd ai skill` (المفرد). ويجب أن تتطابق البيانات الوصفية التمهيدية `name` مع اسم المهارة،
لذا استخدم نسخة من المجلد يكون اسمها `name` مطابقًا للمهارة التي تنشئها.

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

`update` لا يغيّر إصدارًا موجودًا؛ بل ينشئ الإصدار التالي. `--set-default-version` ويجعل
الإصدار الافتراضي للرجوع إليه.

### باستخدام SDK

`manage_skill.py` يستخدم `project.beta.skills`. ويضغط المجلد في ملف zip (مع `SKILL.md` في جذر الأرشيف
،)ويتحقق من الاسم ثم يحمّله.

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

أدى تحميل إصدار أيضًا إلى جعله الإصدار الافتراضي، لذا شغّل `default` عندما تريد الرجوع إلى إصدار سابق.

### إرفاق مهارة بوكيل وتجربتها

يتطلب الإرفاق منطقة ومشروعًا يدعمان وسيط Microsoft Copilot (للمعاينة). ثبّت إصدارًا
كيلا يتغير الوكيل عند تغيير الإصدار الافتراضي:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

اتبعت الإجابة قائمة التحقق الخاصة بالمهارة، بما في ذلك خطوة الأمان في الإصدار 2. ولا يمكن الوصول إلى وكلاء الوسيط
إلا عبر نقطة نهاية الوكيل الخاصة بهم، ويلزم توفير محادثة مع كل استدعاء، وهو ما
`ask` يتولاه.

## 4. التنظيف

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

احذف وكيل المهارة باستخدام واجهة agents API (`force`)، ثم احذف عملية نشر نموذج التضمين:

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

## استكشاف الأخطاء وإصلاحها

| العَرَض | الحل |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | استخدم `--sku-name GlobalStandard`. |
| لا تسترجع الجلسة الثانية لـ Alice المعلومات | الاستخراج غير متزامن. انتظر مدة أطول من `MEMORY_UPDATE_DELAY`، أو زد `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` فشل مع ظهور خطأ في المصادقة | يحتفظ azd بتسجيل دخوله الخاص: شغّل `azd auth login`. ويستخدم برنامج SDK النصي `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | استخدم `get_openai_client(agent_name=...)` باعتباره `manage_skill.py ask` يفعل. |
| `conversation parameter is required` | أنشئ محادثة أولًا ومرّر معرّفها. |
| رُفض تحميل المهارة | من دون علامات اقتباس `name` و `description`، والاسم يطابق اسم المهارة، وبحد أقصى 512 ملفًا. |

## ما الذي جرى التحقق منه

**مباشر (10 ديسمبر 2026، مشروع مؤقت، North Central US):** إنشاء عملية نشر نموذج التضمين،
ومخزن الذاكرة والوكيل؛ واسترجاع المعلومات عبر المحادثات لمستخدم واحد مع عزل مستخدم آخر؛
`search_memories`, `delete_scope`، وحذف المخزن والوكيل؛ وإنشاء مهارة باستخدام SDK، وإصدار ثانٍ، وسرد
الإصدارات، وتبديل الإصدار الافتراضي، وإرفاق المهارة بوكيل وسيط Copilot، وإنشاء عنصر واحد `ask`، وحذفه؛ وحذف عملية نشر نموذج
التضمين.

**لم يُتحقق منه مباشرة:** تعذّر تنفيذ `azd ai skill` الأوامر (فشل تسجيل الدخول إلى azd في بيئة الاختبار
، لذا جرى التحقق منها دون اتصال بالإنترنت باستخدام تعليمات CLI فقط), `azd ai skill download`، وكذلك
إرفاق مهارة بصندوق أدوات.

**دون اتصال بالإنترنت:** `tests/test_memory_and_skills.py` يتحقق من البيانات الوصفية التمهيدية للمهارة وإصداراتها، وأوامر README
والدوال المساعدة في العينة، دون اتصال بالشبكة.

## المصادر

- [الذاكرة في خدمة وكلاء Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [إنشاء الذاكرة واستخدامها](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [المهارات](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [استخدام الأدوات والمهارات مع وسيط Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [جدول إيقاف النماذج](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [تنسيق Agent Skills](https://agentskills.io)

## الخطوات التالية

ارجع إلى [الدرس 5](../lesson-5-hosted-agents-production/README.md) لتخزين المحادثات، أو
انتقل إلى [الدرس 6](../lesson-6-toolbox/README.md) لإدارة الأدوات وإرفاق المهارات بصندوق أدوات.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->