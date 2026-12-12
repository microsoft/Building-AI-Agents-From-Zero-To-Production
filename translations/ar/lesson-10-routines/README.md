# الدرس 10: تشغيل الوكلاء وفق جدول زمني أو عند وقوع حدث باستخدام الروتينات (معاينة)

> **معاينة.** الروتينات وامتداد `azd ai routine` قيد المعاينة وقد يتغيران. تم التحقق من هذا الدرس بالاستناد إلى Microsoft Learn والخدمة المباشرة في 10 ديسمبر 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

حتى الآن، كنت تبدأ كل عملية تشغيل للوكيل بنفسك. أما **الروتين** فيُخبر Microsoft Foundry باستدعاء وكيل نيابةً عنك عند وقوع محفّز: في وقت محدد، وفق جدول cron، أو عند وصول حدث. في هذا الدرس، ستنشئ وكيلاً بسيطاً لـ «ملخص الاجتماع اليومي»، وتشغّله باستخدام روتين لمرة واحدة وآخر وفق جدول cron، وتفحص عمليات التشغيل، ثم تحذف كل شيء.

## ما تم التحقق منه

| الجزء | الحالة |
|------|--------|
| الاختبارات دون اتصال (`tests/test_routines.py`): مخطط YAML، والحد الأدنى لـ cron، والمنطق المساعد، وأوامر README، وعدم وجود معرّفات | اجتازت محلياً؛ ويشغّلها CI مع كل طلب سحب |
| إنشاء الوكيل والروتينات باستخدام Python SDK؛ تم تشغيل روتين لمرة واحدة وروتين `*/5` cron، واكتمل كلاهما؛ `enable`, `disable`, `dispatch`, `list`, `delete` | تشغيل مباشر في 10 ديسمبر 2026 |
| `azd ai routine create --file`, `show`, `delete` | التشغيل المباشر. `list` أعاد "No routines found" رغم وجود روتينات؛ استخدم SDK `list` (راجع [استكشاف الأخطاء وإصلاحها](#troubleshooting)) |
| قراءة رد الوكيل لعملية تشغيل روتين | **لم يتم التحقق.** يوفر سجل التشغيل `response_id`، لكن محاولة جلبه من Responses API أعادت الخطأ 404 في اختبارنا |
| محفّزات الأحداث (`github_issue`وTeams `custom`) | **لم يُشغّل.** تتطلب اتصالاً بـ GitHub أو Teams؛ وقد وُصفت بالاستناد إلى Learn فقط |
| `azd ai routine update`، و `create` مع `--trigger/--at/--time-zone` الأعلام | **لم يُشغّل مباشرة** |

## أهداف التعلّم

- اشرح ما هو الروتين وما ليس كذلك.
- اختر محفّزاً (لمرة واحدة أو متكرراً أو حدثاً) والتزم بحدوده.
- اكتب روتيناً في ملف YAML أو أنشئه من سطر الأوامر أو باستخدام Python.
- اقرأ سجل التشغيل، وأوقف روتيناً مؤقتاً، و **احذفه** كي يتوقف عن استهلاك الرموز.

## المتطلبات الأساسية

- الدرسان 1-2 (وكيلاً موجهاً بمطالبة) وللحالة المستضافة، [الدرس 4](../lesson-4-agentdeployment/README.md) و [الدرس 5](../lesson-5-hosted-agents-production/README.md).
- مشروع Microsoft Foundry مع `gpt-5.1` نشر في [منطقة مدعومة](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (وليست UK West أو Switzerland West أو Japan West أو UAE North أو Norway East).
- دور **Foundry User** أو أعلى (على) المشروع.
- Python 3.12+ وAzure CLI (`az login`) وAzure Developer CLI (`azd`) مع امتداد routines: `azd ext install azure.ai.routines`.

> **التكلفة.** يستمر الروتين في التشغيل، ويشغّل النموذج عند كل مرة، إلى أن تحذفه. احذف كل روتين تنشئه. اجعل قسم [التنظيف](#clean-up) حاضراً في ذهنك منذ البداية، لا في النهاية.

## 1. ما هو الروتين

الروتين قاعدة محفوظة تتكوّن من: **محفّز واحد** بالإضافة إلى **إجراء واحد**. عند وقوع المحفّز، يستدعي Foundry وكيلك بالمدخلات التي حفظتها. والروتين ليس:

| ليس | السبب |
|-----------|-----|
| استدعاء [A2A](../lesson-7-multi-agent-a2a/README.md) واحد | إن A2A هو استدعاء وكيل لوكيل آخر أثناء انتظارك. أما الروتين فليس له مستدعٍ: المنصة هي المستدعي، ولكن لاحقاً. |
| مهمة CI أو cron على جهازك | يعمل في Foundry باستخدام هوية الوكيل، حتى عندما يكون حاسوبك المحمول مغلقاً. |
| حلقة الوكيل المستضاف نفسه | يشغّل الوكيل المستضاف التعليمات البرمجية الخاصة بك عند استدعائه. أما الروتين فيحدد *متى* يستدعيه. وتتيح أداة التذكير المخصصة للوكلاء المستضافين للوكيل جدولة استدعائه لنفسه بدلاً من ذلك. |

### المحفّزات

| المحفّز `type` | وقت التشغيل | القيود |
|----------------|-------|--------|
| `schedule` | وفق تعبير cron من 5 حقول | فاصل لا يقل عن 5 دقائق بين مرات التشغيل (ترفض الخدمة `*/2 * * * *`); `time_zone` مطلوب (اسم IANA أو Windows) |
| `timer` | مرة واحدة، في وقت ISO 8601 يتضمن إزاحة UTC | مرة واحدة؛ لا يتكرر |
| `github_issue` | عند فتح مشكلة أو إغلاقها | يتطلب اتصالاً بـ GitHub ومالكاً ومستودعاً و `issue_event` |
| `custom` (Teams) | عند وصول رسالة جديدة إلى قناة | يتطلب اتصالاً بـ Teams وتفاصيل القناة |

### الإجراء والمدخلات والهوية

- الإجراء هو `invoke_agent_responses_api` (بروتوكول Responses) أو `invoke_agent_invocations_api`. حدّد الهدف باستخدام واحد فقط من `agent_name` أو `agent_endpoint_id`. تعمل الوكلاء الموجّهة والوكلاء المستضافة؛ أما وكلاء سير العمل فلا تعمل.
- `input` هي ما يتلقاه الوكيل. وبالنسبة إلى محفّزات الأحداث، تحل حمولة الحدث محلها.
- افتراضياً، يعمل الروتين بهوية **الوكيل**. `authorization.identity: creator` يشغّله بهويتك، لكن لا يمكنك ضبط ذلك إلا عند إنشاء الروتين.
- تُعاد محاولة عمليات الإرسال الفاشلة (لما يصل إلى 5 محاولات). وتُعلَّم عملية التشغيل بأنها مكتملة عندما تقبل نقطة نهاية الوكيل الاستدعاء برمز حالة 2xx، وليس عند انتهاء الوكيل من عمله.

### ملف YAML أم سطر الأوامر؟

| استخدم | عندما تريد |
|-----|------|
| ملف YAML (`--file`، أو `manage_routines.py create FILE`) | قابلاً للمراجعة والتكرار، ويمكن حفظه في نظام التحكم بالمصدر |
| الأعلام (`azd ai routine create --trigger ...`) | تجربة سريعة |

**تختلف أسماء الحقول باختلاف الأداة.** تستخدم الملفات في [`routines/`](../../../lesson-10-routines/routines) أسماء camelCase `azd` تتوقع (`cronExpression`, `timeZone`, `agentName`). `azd` مرفوضة snake_case في `--file` في اختبارنا. تستخدم REST API وPython SDK snake_case (`cron_expression`)، لذا `manage_routines.py` تُحوّلها نيابةً عنك.

## 2. إنشاء الوكيل المستهدف

الوكيل النموذجي لا يحتوي إلا على التعليمات: فهو يحوّل بعض الملاحظات إلى ملخص اجتماع يومي من ثلاث نقاط. عيّن نقطة النهاية، ثم أنشئه.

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

`--dry-run` يتحقق من صحة الملف (والحد الأدنى لـ cron والمنطقة الزمنية ومحفّز واحد وحقل وكيل واحد) ويطبع نص SDK. لا يتم إنشاء أي شيء.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. تشغيل مرة واحدة بعد خمس دقائق من الآن

`--run-in-minutes` يستبدل التاريخ النائب في الملف بعبارة «الآن زائد N دقيقة» وفق توقيت UTC.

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

مباشرة بعد الإنشاء، `runs` يعرض بالفعل عملية تشغيل واحدة، `Running` في المرحلة `queued`. شغّله مرة أخرى بعد مرور الوقت: ستصبح `Finished` / `completed`، مع `attempt_source` `timer_delivery`، و `response_id` و `task_id`. في اختبارنا، انتهى التشغيل بعد نحو ثانية واحدة من وقت المحفّز.

شغّل روتيناً عند الطلب باستخدام `dispatch`؛ تُطبَّق المدخلات على هذا التشغيل فقط:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. التشغيل وفق جدول زمني ثم إيقافه مؤقتاً

أنشئ روتين أيام الأسبوع، واعرضه، ثم عطّله وأعِد تفعيله. لا يعمل الروتين المعطّل أبداً.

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

يُظهر الملفان `*.disabled.yaml` الروتينات التي أُنشئت باستخدام `enabled: false`: ملخص نهاية يوم الجمعة، وروتيناً يستخدم `authorization.identity: creator`. أنشئها معطّلة، واقرأها باستخدام `show`، ولا تفعّلها إلا عندما تقصد ذلك.

## 6. الشيء نفسه باستخدام `azd`

`azd` يقرأ الملفات نفسها. وتتطلب الأوامر نقطة نهاية للمشروع (`-p`، أو `azd ai project set`) وجلسة `az` مسجّل الدخول. قد يفشل الاستدعاء الأول على جهاز بطيء بسبب خطأ في تسجيل الدخول إلى أن يُخزّن رمز Azure CLI مؤقتاً؛ شغّل `az account get-access-token` مرة واحدة ثم أعد المحاولة.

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

الأعلام مخصصة للتجارب السريعة، مثل `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. لا يمكن ضبط نوع المحفّز ونوع الإجراء وهوية الإرسال إلا عند الإنشاء؛ أما `update` فيغيّر بقية الإعدادات. شغّل `azd ai routine create --help` للاطلاع على القائمة الكاملة.

## التنظيف

احذف **الروتينات أولاً، ثم الوكيل**. يستمر الروتين المتروك في استدعاء وكيل لم يعد موجوداً، أو يواصل استهلاك الرموز إن كان موجوداً. أما الأسماء التي لم تُنشأ قط، فستُظهر ببساطة "not found".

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

`list` ينبغي ألا يعرض أي شيء يخصك قبل حذف الوكيل.

## اختبار الأجزاء التي لا تتطلب اتصالاً

من جذر المستودع: `python -m unittest discover -v -s tests -p test_routines.py`. لا يحتاج إلى الوصول إلى Azure.

## استكشاف الأخطاء وإصلاحها

| العَرَض | السبب والحل |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | الفاصل الزمني لـ cron أقل من 5 دقائق. استخدم `*/5` أو مدة أطول. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | قدّمت إلى `azd` أمر الإنشاء snake_case ملفاً. استخدم camelCase، أو أنشئه باستخدام `manage_routines.py`. |
| `azd` يفشل مع `AzureDeveloperCLICredential: exit status 1` | بطء `az` في جلب الرمز. شغّل `az account get-access-token` مرة واحدة، ثم أعد المحاولة. |
| `azd ai routine list` يعرض "No routines found" | لوحظ ذلك في الإصدار 1.0.0 بينما كانت الخدمة تحتوي على روتينات. استخدم `python manage_routines.py list`. |
| الروتين لمرة واحدة لا يعمل أبداً | `at` يكون وقته قد مضى، أو لا يحتوي على إزاحة UTC، أو يكون الروتين معطّلاً. |
| الخطأ 404 عند جلب `response_id` | سُجل ذلك في اختبارنا؛ اقرأ سجل التشغيل من `runs` بدلاً من ذلك. |
| خطأ في الأذونات | تحتاج إلى دور Foundry User أو أعلى في المشروع. |

## الخطوات التالية

- راقب عمليات تشغيل الروتين وتكلفتها وإخفاقاتها في [الدرس 12: مراقبة الإنتاج](../lesson-12-production-monitoring/README.md).
- قارن ذلك باستدعاءات الوكلاء فيما بينهم في [الدرس 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## المصادر

- [تشغيل الوكلاء باستخدام الروتينات (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [أداة التذكير للوكلاء المستضافين (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->