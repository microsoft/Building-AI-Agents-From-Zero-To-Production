# الدرس 10: تشغيل الوكلاء وفق جدول زمني أو عند وقوع حدث باستخدام الروتينات (معاينة)

> **معاينة.** الروتينات وامتداد `azd ai routine` قيد المعاينة وقد يتغيران. تمت مراجعة هذا الدرس بالاستناد إلى Microsoft Learn والخدمة المباشرة في 10 ديسمبر 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

حتى الآن، كنت تبدأ كل عملية تشغيل للوكيل بنفسك. أما **الروتين** فيُخبر Microsoft Foundry باستدعاء وكيل نيابةً عنك عند إطلاق مشغّل: في وقت محدد، وفق جدول cron، أو عند وصول حدث. في هذا الدرس، ستنشئ وكيلاً صغيراً لإعداد «ملخص الاجتماع اليومي»، وتشغّله باستخدام روتين لمرة واحدة وآخر وفق جدول cron، وتفحص عمليات التشغيل، ثم تحذف كل شيء.

## ما تم التحقق منه

| الجزء | الحالة |
|------|--------|
| الاختبارات غير المتصلة (`tests/test_routines.py`): مخطط YAML، والحد الأدنى لفاصل cron، ومنطق المساعد، وأوامر README، وعدم وجود معرّفات | اجتازت الاختبارات محلياً؛ ويُجريها CI عند كل طلب سحب |
| إنشاء الوكيل والروتينات باستخدام Python SDK؛ وقد أُطلق روتين لمرة واحدة وروتين `*/5` cron، واكتمل كلاهما؛ `enable`, `disable`, `dispatch`, `list`, `delete` | تشغيل مباشر في 10 ديسمبر 2026 |
| `azd ai routine create --file`, `show`, `delete` | التشغيل المباشر. `list` أعاد «لم يتم العثور على أي روتينات» رغم وجود روتينات؛ استخدم SDK `list` (راجع [استكشاف الأخطاء وإصلاحها](#troubleshooting)) |
| قراءة رد الوكيل لعملية تشغيل روتين | **لم يتم التحقق.** يحتوي سجل التشغيل على `response_id`، لكن جلبه من Responses API أعاد خطأ 404 في اختبارنا |
| مشغّلات الأحداث (`github_issue`وTeams `custom`) | **لم يُشغّل.** تحتاج إلى اتصال GitHub أو Teams؛ وقد وُصفت بالاستناد إلى Learn فقط |
| `azd ai routine update`و `create` مع `--trigger/--at/--time-zone` العلامات | **لم يُشغّل مباشرة** |

## أهداف التعلّم

- اشرح ما هو الروتين وما ليس كذلك.
- اختر مشغّلاً (لمرة واحدة أو متكرر أو حدث) والتزم بحدوده.
- اكتب روتيناً كملف YAML أو أنشئه من سطر الأوامر أو باستخدام Python.
- اقرأ سجل التشغيل، وأوقف الروتين مؤقتاً، و **احذفه** كي يتوقف عن استهلاك الرموز.

## المتطلبات الأساسية

- الدروسان 1-2 (وكيلاً موجّهاً بمطالبة) وللحالة المستضافة، [الدرس 4](../lesson-4-agentdeployment/README.md) و [الدرس 5](../lesson-5-hosted-agents-production/README.md).
- مشروع Microsoft Foundry يتضمن `gpt-5.1` عملية نشر في [منطقة مدعومة](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ليست UK West أو Switzerland West أو Japan West أو UAE North أو Norway East).
- دور **Foundry User** أو أعلى (أو أعلى) في المشروع.
- Python 3.12 أو أحدث، وAzure CLI (`az login`) وAzure Developer CLI (`azd`) مع امتداد routines: `azd ext install azure.ai.routines`.

> **التكلفة.** يستمر الروتين في العمل، ويشغّل النموذج في كل مرة، حتى تحذفه. احذف كل روتين تنشئه. يجب أن يأتي قسم [التنظيف](#clean-up) في مقدمة تفكيرك، لا في نهايته.

## 1. ما هو الروتين

الروتين قاعدة مخزّنة تتكون من: **مشغّل واحد** بالإضافة إلى **إجراء واحد**. عند إطلاق المشغّل، يستدعي Foundry وكيلك بالإدخال الذي خزّنته. والروتين ليس:

| ليس هو | السبب |
|-----------|-----|
| استدعاء [A2A](../lesson-7-multi-agent-a2a/README.md) لـ | A2A هو استدعاء وكيل لوكيل آخر بينما تنتظر. أما الروتين فليس له مستدعٍ؛ فالمنصة هي المستدعي لاحقاً. |
| مهمة CI أو cron على جهازك | يعمل في Foundry بهوية الوكيل، حتى عندما يكون حاسوبك المحمول مطفأً. |
| حلقة الوكيل المستضاف نفسه | ينفّذ الوكيل المستضاف التعليمات البرمجية الخاصة بك عند استدعائه. أما الروتين فيحدد *متى* يستدعيه. وتتيح أداة التذكير المقتصرة على الوكلاء المستضافين للوكيل جدولة استدعائه بنفسه بدلاً من ذلك. |

### المشغّلات

| المشغّل `type` | موعد الإطلاق | القيود |
|----------------|-------|--------|
| `schedule` | باستخدام تعبير cron من 5 حقول | فاصل زمني لا يقل عن 5 دقائق بين مرات التشغيل (ترفض الخدمة `*/2 * * * *`); `time_zone` مطلوب (اسم IANA أو Windows) |
| `timer` | مرة واحدة، في وقت بتنسيق ISO 8601 مع إزاحة UTC | مرة واحدة؛ ولا يتكرر |
| `github_issue` | عند فتح مشكلة أو إغلاقها | يتطلب اتصال GitHub والمالك والمستودع و `issue_event` |
| `custom` (Teams) | عند وصول رسالة جديدة إلى قناة | يتطلب اتصال Teams وتفاصيل القناة |

### الإجراء والإدخال والهوية

- الإجراء هو `invoke_agent_responses_api` (بروتوكول Responses) أو `invoke_agent_invocations_api`. حدّد الهدف باستخدام واحد فقط من `agent_name` أو `agent_endpoint_id`. تعمل الوكلاء الموجّهة بالمطالبات والوكلاء المستضافون؛ أما وكلاء سير العمل فلا يعملون.
- `input` هو ما يتلقاه الوكيل. وبالنسبة إلى مشغّلات الأحداث، تحل حمولة الحدث محله.
- افتراضياً، يعمل الروتين بهوية **الوكيل**. `authorization.identity: creator` يشغّله بهويتك، ولكن لا يمكنك ضبط هذا إلا عند إنشاء الروتين.
- تُعاد محاولة عمليات الإرسال الفاشلة (حتى 5 مرات). تُعلَّم عملية التشغيل بأنها مكتملة عندما تقبل نقطة نهاية الوكيل الاستدعاء برمز حالة 2xx، وليس عند انتهاء الوكيل من عمله.

### ملف YAML أم سطر الأوامر؟

| استخدم | متى تستخدمه |
|-----|------|
| ملف YAML (`--file`أو `manage_routines.py create FILE`) | سهل المراجعة والتكرار، ويمكن وضعه في التحكم بالمصدر |
| العلامات (`azd ai routine create --trigger ...`) | تجربة سريعة |

**تختلف أسماء الحقول باختلاف الأداة.** الملفات في [`routines/`](../../../lesson-10-routines/routines) تستخدم أسماء camelCase `azd` يتوقع (`cronExpression`, `timeZone`, `agentName`). `azd` مرفوضة snake_case في `--file` في اختبارنا. تستخدم REST API وPython SDK snake_case (`cron_expression`)، لذا `manage_routines.py` يحوّلها لك.

## 2. إنشاء الوكيل الهدف

الوكيل النموذجي يعتمد على التعليمات فقط: فهو يحوّل بعض الملاحظات إلى ملخص يومي من ثلاث نقاط. عيّن نقطة النهاية، ثم أنشئه.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. معاينة روتين دون إرساله

`--dry-run` يتحقق من صحة الملف (والحد الأدنى لفاصل cron والمنطقة الزمنية ووجود مشغّل واحد وحقل وكيل واحد) ويطبع نص الطلب المرسل إلى SDK. لا يتم إنشاء أي شيء.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. التشغيل مرة واحدة بعد خمس دقائق من الآن

`--run-in-minutes` يستبدل تاريخ العنصر النائب في الملف بعبارة «الآن زائد N دقيقة» بتوقيت UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

بعد الإنشاء مباشرةً، `runs` يُظهر عملية تشغيل واحدة بالفعل، `Running` في المرحلة `queued`. شغّله مجدداً بعد مرور الوقت: عندئذٍ تصبح `Finished` / `completed`، مع `attempt_source` `timer_delivery`و `response_id` و `task_id`. في اختبارنا، انتهى التشغيل بعد نحو ثانية واحدة من وقت إطلاقه.

أطلق روتيناً عند الطلب باستخدام `dispatch`؛ ينطبق الإدخال على هذا التشغيل فقط:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. التشغيل وفق جدول زمني ثم إيقافه مؤقتاً

أنشئ روتين أيام الأسبوع، واعرضه، ثم عطّله وأعِد تفعيله. لا يُطلق الروتين المعطّل أبداً.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

يُظهر الملفان `*.disabled.yaml` الروتينات التي أُنشئت باستخدام `enabled: false`: ملخص نهاية أسبوع يوم الجمعة، وروتيناً يستخدم `authorization.identity: creator`. أنشئهما وهما معطّلان، واقرأهما باستخدام `show`، ولا تفعّل إلا ما تقصده.

## 6. الأمر نفسه باستخدام `azd`

`azd` يقرأ الملفات نفسها. وتتطلب الأوامر نقطة نهاية للمشروع (`-p`، أو `azd ai project set`) وجلسة مسجّل الدخول `az` . على جهاز بطيء، قد يفشل الاستدعاء الأول بسبب خطأ في تسجيل الدخول إلى أن يُخزّن رمز Azure CLI مؤقتاً؛ شغّل `az account get-access-token` مرة واحدة ثم أعد المحاولة.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

العلامات مخصّصة للتجارب السريعة، مثل `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. لا يمكن ضبط نوع المشغّل ونوع الإجراء وهوية الإرسال إلا عند الإنشاء؛ أما `update` فيغيّر بقية الإعدادات. شغّل `azd ai routine create --help` للاطلاع على القائمة الكاملة.

## التنظيف

احذف **الروتينات أولاً، ثم الوكيل**. يستمر الروتين المتروك في استدعاء وكيل لم يعد موجوداً، أو يواصل استهلاك الرموز إن كان موجوداً. أما الأسماء التي لم تُنشأ قط، فستُظهر ببساطة «لم يتم العثور عليه».

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` ينبغي ألا يعرض أي شيء خاصاً بك قبل حذف الوكيل.

## اختبار الأجزاء غير المتصلة

من جذر المستودع: `python -m unittest discover -v -s tests -p test_routines.py`. لا يحتاج إلى الوصول إلى Azure.

## استكشاف الأخطاء وإصلاحها

| العَرَض | السبب والحل |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | فاصل cron أقل من 5 دقائق. استخدم `*/5` أو أطول. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | لقد مرّرت إلى `azd` أمر الإنشاء snake_case ملفاً. استخدم camelCase، أو أنشئه باستخدام `manage_routines.py`. |
| `azd` تعذّر مع `AzureDeveloperCLICredential: exit status 1` | جلب الرمز البطيء. شغّل `az` مرة واحدة، ثم أعد المحاولة. `az account get-access-token` مرة واحدة، ثم أعد المحاولة. |
| `azd ai routine list` يعرض «لم يتم العثور على أي روتينات» | لوحظ ذلك في الإصدار 1.0.0 رغم وجود روتينات في الخدمة. استخدم `python manage_routines.py list`. |
| لم يُطلق روتين لمرة واحدة أبداً | `at` إما أن يكون في الماضي، أو بلا إزاحة UTC، أو أن الروتين معطّل. |
| خطأ 404 عند جلب `response_id` | لوحظ ذلك في اختبارنا؛ اقرأ سجل التشغيل من `runs` بدلاً من ذلك. |
| خطأ في الأذونات | تحتاج إلى دور Foundry User أو أعلى في المشروع. |

## الخطوات التالية

- تابع عمليات تشغيل الروتينات وتكاليفها وإخفاقاتها في [الدرس 12: مراقبة بيئة الإنتاج](../lesson-12-production-monitoring/README.md).
- قارنها باستدعاءات الوكلاء فيما بينهم في [الدرس 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## المصادر

- [تشغيل الوكلاء باستخدام الروتينات (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [أداة التذكير للوكلاء المستضافين (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->