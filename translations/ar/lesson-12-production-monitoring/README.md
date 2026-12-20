# الدرس 12: مراقبة الوكلاء في بيئة الإنتاج (التتبّع وKQL والتقييم المستمر)

> **الحالة:** تم التحقق في 10 ديسمبر 2026. يتوفر التتبّع من جانب الخادم عمومًا؛ أما التتبّع من جانب العميل
> والتقييم المستمر وتنبيهات التقييم فهي **(في المعاينة)**. الخطوات التي نُفذت
> على مشروع Microsoft Foundry مباشر مدرجة في **ما الذي تم التحقق منه**.

[الدرس 3](../lesson-3-agent-evals/README.md) علّمك تقييم الوكيل قبل إطلاقه و
قدّم قابلية الملاحظة. يتناول هذا الدرس ما يحدث **بعد الإطلاق**: إذ تعرف ما يختبره المستخدمون الفعليون، ومدى السرعة والتكلفة، وما إذا كانت الجودة تتراجع، دون قراءة السجلات يدويًا.
تعرّف على ما يختبره المستخدمون الفعليون، ومدى السرعة والتكلفة، وما إذا كانت الجودة تتراجع، دون قراءة السجلات يدويًا.

## ما ستتعلمه

- ربط مورد **Application Insights** قائم على مساحة عمل بمشروع Foundry بحيث ينتج كل تشغيل للوكيل آثارًا.
- إضافة **التتبّع من جانب العميل** (في المعاينة) ليتشارك الرمز الخاص بك وتشغيل الوكيل معرّف تتبّع واحدًا.
- الاستعلام عن بيانات القياس عن بُعد باستخدام **KQL**: عمليات التشغيل الحديثة، والنسب المئوية لزمن الاستجابة، ومعدل الأخطاء، واستخدام الرموز، والتكلفة.
- إرفاق **قاعدة تقييم مستمر** (في المعاينة) لتقييم عينة من الاستجابات المباشرة تلقائيًا، ثم قراءة النتائج.
- معرفة ما `azd ai agent monitor` يفعله (للوكلاء المستضافين فقط) وأين تندرج التنبيهات.

## المتطلبات الأساسية

- إكمال الدروس من 1 إلى 3؛ ومشروع Microsoft Foundry يتضمن `gpt-5.1` نشرًا؛ `az login` مكتملًا.
- Python 3.12+ و `pip install -r requirements.txt` في جذر المستودع، بالإضافة إلى
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- صلاحية إنشاء مورد Application Insights ومساحة عمل Log Analytics، **قارئ Log Analytics**
  عليهما لإجراء الاستعلامات، و **مستخدم Foundry** للهوية المُدارة للمشروع (اللازمة لقواعد التقييم).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` وملء العناصر النائبة.

## 1. ربط Application Insights بالمشروع

أنشئ مساحة عمل Log Analytics ومورد Application Insights قائمًا على مساحة عمل، ثم اربطهما:
في مدخل Foundry، اختر **التشغيل > الإدارة** (أو **الإنشاء > الوكلاء > الآثار**) ثم **ربط** مورد
Application Insights. بعد ذلك، تتدفق آثار جانب الخادم الخاصة بالمطالبات والوكلاء المستضافين تلقائيًا؛
ولا تحتاج إلى إضافة أي رمز.

ينفّذ المدخل هذه العملية بنقرة واحدة. ولبرمجتها، أنشئ الموارد باستخدام `az`، ثم أضف إلى المشروع اتصالًا
فئته `AppInsights` (الاتصال تابع للمشروع في ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

ضع سلسلة الاتصال في `.env` بوصفه `APPLICATIONINSIGHTS_CONNECTION_STRING` ومعرّف ARM للمكوّن بوصفه
`APPINSIGHTS_RESOURCE_ID`. يؤدي إنشاء مورد App Insights أيضًا إلى إنشاء *شذوذات الإخفاق* قاعدة تنبيه للكشف الذكي
في مجموعة الموارد؛ تذكّرها عند [التنظيف](#clean-up).

## 2. إنشاء الوكيل وإصدار الآثار

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (التتبّع من جانب العميل، **في المعاينة**) يُهيّئ مُصدّر Azure Monitor، ويطرح ثلاثة
أسئلة عبر نقطة نهاية Responses للمشروع ويطبع **معرّف التتبّع**. يجب أن تمر الطلبات عبر
نقطة نهاية المشروع مع `agent_reference`، وإلا فلن يتمكن التقييم المستمر من رؤيتها.
لا تُسجّل المطالبات والإجابات **ما لم** تمرّر `--record-content`؛ استخدم ذلك في التطوير فقط.
`--entra-auth` يُصدّر باستخدام هوية Entra الخاصة بك بدلًا من مفتاح سلسلة الاتصال (لم يتم التحقق منه مباشرة).

يستغرق ظهور بيانات القياس عن بُعد في Application Insights بضع دقائق. انتظر مرة واحدة، ثم أجرِ الاستعلام. بعد
ربط Application Insights مباشرةً، قد تستغرق الخدمة عدة دقائق لبدء توجيه المقاطع من جانب الخادم إليها:
في الاختبار المباشر، أرسلت عمليات التشغيل الثلاث الأولى، التي أُرسلت فور الربط، مقاطع من جانب العميل فقط، بينما
أنتجت العمليات اللاحقة كليهما. إذا لم تظهر مقاطع جانب الخادم، فأرسل مزيدًا من الأسئلة بعد انتظار قصير.

## 3. الاستعلام عن بيانات القياس عن بُعد باستخدام KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

الأسعار أعلاه عناصر نائبة؛ استخدم الأرقام الحالية من صفحة أسعار Foundry.
تُسجّل مقاطع الوكيل في جدول `dependencies` . الحقول المستخدمة في الاستعلامات، والتي رُصدت جميعها في تشغيل مباشر:

| الحقل في `customDimensions` | المعنى |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | الوكيل وإصداره اللذان أنتجا المقطع |
| `gen_ai.request.model`, `gen_ai.response.model` | النموذج المطلوب والنموذج الذي أجاب (تحمل الاستجابة لاحقة تاريخ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | الرموز لكل استدعاء نموذج، على `chat` المقاطع |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ربط التتبّع بمحادثة أو استجابة |

هناك أمران يفاجئان الناس:

- **يظهر كل تشغيل مرتين.** تُصدر الخدمة `invoke_agent <name>:<version>` ومع التتبّع من جانب العميل،
  تُصدر عمليتك `invoke_agent <name>`. يتضمن مقطع الخدمة `gen_ai.agent.version`؛ أما استعلامات التشغيل والحجم و
  الأخطاء فلا تحتسب إلا ذلك المقطع، كي يُحتسب كل تشغيل مرة واحدة.
- **تتضمن أسماء النماذج لاحقة تاريخ** (على سبيل المثال `gpt-5.1-2025-11-13`)، لذا اجمع حسب النموذج، لا حسب اسم النشر.

ما لوحظ في التشغيل المباشر (3 أسئلة): `chat` كان p50 نحو 1.7 ثانية، وp50 للخدمة `invoke_agent` نحو 2.5 ثانية، و
266 رمزًا للإدخال و505 رموز للإخراج. لم يُرجع استعلام الأخطاء أي صفوف لعدم حدوث إخفاق. تُكتب استعلامات إخفاق استدعاء الأدوات
لإخفاقات استدعاء الأدوات (`execute_tool`) بالطريقة نفسها، لكنها **لم تخضع للتحقق المباشر**: فالوكيل التجريبي لا يستخدم أدوات.

## 4. تقييم حركة المرور المباشرة باستخدام التقييم المستمر (في المعاينة)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

تُفعّل القاعدة عند `responseCompleted`، وتأخذ عينة من نسبة مئوية من الاستجابات (`--sampling-rate`) وتضع حدًا للتكلفة باستخدام
`--max-hourly-runs` (الافتراضي للخدمة هو 100 تشغيل في الساعة). تصبح كل استجابة مختارة في العينة عملية تقييم واحدة
يقيّمها المقيمون (الافتراضيون: الملاءمة، والالتزام بالمهمة، والعنف). استخدم معدل أخذ عينات منخفضًا في حركة المرور الحقيقية. تقوم
صيغة `scheduled` بتقييم الآثار الحديثة وفق جدول زمني؛ وهي (`--interval-hours`, `--max-traces`) تقيّم الآثار الحديثة وفق جدول زمني؛ وهي
**في المعاينة** ولم **تخضع للتحقق المباشر**.

النتيجة المباشرة: أنتجت ثلاث استجابات ثلاث عمليات مكتملة. حصل الطلب الخارج عن الموضوع، الذي رفضه الوكيل على نحو صحيح،
على 1.0 في الملاءمة ولم يجتز ذلك الحد. وهذا تذكير بضرورة قراءة الإخفاقات قبل
التصرف بناءً عليها: فقد يكون الرفض هو السلوك الصحيح.

**أي واجهة API؟?** تستخدم الدورة `openai_client.evals.create` بالإضافة إلى `project_client.evaluation_rules.create_or_update`
لأن هذه هي الواجهة التي توثقها حاليًا صفحة Learn الخاصة بالتقييم المستمر. وتطبع OpenAI SDK تحذيرًا
`DeprecationWarning` يفيد بأن Evals API مهملة، ولا تذكرها Learn. أعد التحقق من الصفحة
قبل البناء على ذلك؛ لا يخمّن هذا الدرس بديلًا.

## 5. مراقبة السجلات المباشرة باستخدام `azd ai agent monitor`

بالنسبة إلى **مستضاف** وكيل (الدروس 4 و5 و8) يمكنك بث سجلات الحاوية:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

لا يعمل ذلك مع وكيل المطالبات في هذا الدرس. جرى التحقق من العلامات باستخدام `azd ai agent monitor
--help` (azd agents 1.3.1) لكن لم **يخضع الأمر للتحقق المباشر**.

## 6. التنبيهات ولوحة المعلومات (الخطوة التالية)

لم يخضع للتحقق المباشر، باستثناء أن إنشاء Application Insights ينشئ أيضًا *قاعدة تنبيه* لشذوذات الإخفاق.
تعرض علامة تبويب Foundry **الإنشاء > الوكلاء > المراقبة** التقييمات المتكررة، واختبارات الفريق الأحمر المجدولة (في المعاينة)
وتنبيهات التقييم (في المعاينة). وتُعد قواعد التنبيه في Azure Monitor المستندة إلى KQL الخاص بك، (مثل تجاوز معدل الأخطاء
حدًا معينًا،) الخطوة التالية؛ أنشئها من الاستعلامات الواردة في `kql_queries.py`.

## ما الذي تم التحقق منه

تم التحقق في 10 ديسمبر 2026 باستخدام azd agents 1.3.1 وazure-ai-projects 2.11.0،
وazure-monitor-opentelemetry 1.8.12 وazure-monitor-query 2.0.0 وopenai 3.63.0، مقابل مشروع مباشر:
إنشاء الموارد واتصال المشروع، `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` و `errors` مع عامل التصفية النهائي على `gen_ai.agent.version`، ومقارنته
بعدّ خام لكلا نوعَي المقاطع؛ `trace`, `latency` و `tokens` في تشغيل سابق),
`create_evaluation_rule.py` (المقيّمون، والمستمر، والقائمة، والنتائج، والإيقاف المؤقت، والاستئناف، والحذف) والتنظيف.
أعاد الاستعلام `errors` لا شيء من الصفوف لعدم حدوث إخفاق، لذا لم يُختبر مسار الإخفاق مباشرةً.
**لم يخضع للتحقق المباشر:** القاعدة المجدولة، `--entra-auth`, `--record-content`, `azd ai agent monitor`,
واستعلامات إخفاق استدعاء الأدوات، وقواعد التنبيه، وواجهات المدخل. لا تحتاج الاختبارات دون اتصال في
`tests/test_production_monitoring.py` إلى شبكة.

## التنظيف

احذف بالترتيب التالي. احذف القواعد المجدولة أولًا لإيقاف الفوترة:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## استكشاف الأخطاء وإصلاحها

| العَرَض | الإصلاح |
|---|---|
| لا تُرجع الاستعلامات أي صفوف | انتظر بضع دقائق بعد التشغيل؛ وتحقق من النافذة الزمنية ومن `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | بطء الجهاز؛ عيّن `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| تنتهي عمليات التقييم على أنها فاشلة | استدعِ الوكيل عبر نقطة نهاية Responses للمشروع باستخدام `agent_reference`. |
| تم رفض قاعدة التقييم | امنح الهوية المُدارة للمشروع دور **مستخدم Foundry** على مورد Foundry. |
| الاستعلام محظور | أضف دور **قارئ Log Analytics** (وقارئ بيانات المراقبة ذي الامتيازات للجداول المحمية). |
| استجابة HTTP 429 من واجهة API للاستعلامات | تتراجع الأداة المساعدة وتعيد المحاولة؛ قلّل النافذة. |
| تبدو الأعداد مضاعفة | أنت تحتسب مقاطع العميل والخدمة؛ رشّح باستخدام `gen_ai.agent.version`. |

## المصادر

- [إعداد التتبّع لوكلاء Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [التتبّع من جانب العميل (في المعاينة)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [التقييم المستمر والمجدول (في المعاينة)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [لوحة معلومات مراقبة الوكلاء](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## الخطوات التالية

- استخدم هذه المؤشرات لتحسين الوكيل في [الدرس 9](../../../lesson-9-agent-optimizer).
- اجعل التقييمات شرطًا لإصدار الإصدارات وانشر بأمان في [الدرس 13](../../../lesson-13-agent-cicd).
- جدولة عمليات تشغيل متكررة أو مدفوعة بالأحداث باستخدام [الدرس 10: الإجراءات الروتينية](../lesson-10-routines/README.md) (في المعاينة).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->