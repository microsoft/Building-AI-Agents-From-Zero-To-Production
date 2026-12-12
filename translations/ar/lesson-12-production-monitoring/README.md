# الدرس 12: مراقبة الوكلاء في بيئة الإنتاج (التتبّع، وKQL، والتقييم المستمر)

> **الحالة:** تم التحقق في 10 ديسمبر 2026. التتبّع من جانب الخادم متاح عمومًا؛ أما التتبّع من جانب العميل
> والتقييم المستمر وتنبيهات التقييم فهي **(في المعاينة)**. الخطوات التي نُفذت
> على مشروع Microsoft Foundry فعلي مدرجة في **ما تم التحقق منه**.

[الدرس 3](../lesson-3-agent-evals/README.md) علّمك تقييم وكيل قبل إطلاقه و
قدّم مفهوم قابلية الملاحظة. يتناول هذا الدرس ما يحدث **بعد الإطلاق**: تتعرّف على ما يختبره المستخدمون الحقيقيون
ومدى السرعة والتكلفة، وما إذا كانت الجودة تتراجع، من دون قراءة السجلات يدويًا.

## ما ستتعلمه

- ربط مورد **Application Insights** يعتمد على مساحة عمل بمشروع Foundry، كي ينتج كل تشغيل للوكيل آثارًا.
- إضافة **التتبّع من جانب العميل** (في المعاينة) كي يشترك الكود الخاص بك وتشغيل الوكيل في معرّف تتبّع واحد.
- الاستعلام عن بيانات القياس عن بُعد باستخدام **KQL**: للاطّلاع على عمليات التشغيل الأخيرة، ونسب زمن الاستجابة، ومعدل الأخطاء، واستخدام الرموز، والتكلفة.
- إرفاق **قاعدة تقييم مستمر** (في المعاينة) لتقييم عيّنة من الاستجابات الفعلية تلقائيًا، ثم الاطّلاع على النتائج.
- معرفة ما الذي `azd ai agent monitor` تفعله (الوكلاء المستضافون فقط) وأين تأتي التنبيهات ضمن ذلك.

## المتطلبات الأساسية

- إكمال الدروس 1–3؛ ووجود مشروع Microsoft Foundry يتضمن `gpt-5.1` عملية نشر؛ `az login` تم؛
- Python 3.12 أو إصدار أحدث، و `pip install -r requirements.txt` في جذر المستودع، بالإضافة إلى
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- صلاحية إنشاء مورد Application Insights ومساحة عمل Log Analytics، وامتلاك **Log Analytics Reader**
  عليهما لإجراء الاستعلامات، وامتلاك **Foundry User** للهوية المُدارة للمشروع (وهي مطلوبة بواسطة قواعد التقييم).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` وملء العناصر النائبة.

## 1. ربط Application Insights بالمشروع

أنشئ مساحة عمل Log Analytics ومورد Application Insights يعتمد على مساحة عمل، ثم اربطهما:
في مدخل Foundry، اختر **التشغيل > الإدارة** (أو **إنشاء > الوكلاء > الآثار**) ثم **ربط** مورد
Application Insights. بعد ذلك، تتدفق آثار جانب الخادم الخاصة بالمطالبات والوكلاء المستضافين تلقائيًا؛
ولا تحتاج إلى إضافة أي كود.

ينفّذ المدخل ذلك بنقرة واحدة. ولبرمجته، أنشئ الموارد باستخدام `az`، ثم أضف اتصال مشروع
من الفئة `AppInsights` (ويكون الاتصال موردًا فرعيًا للمشروع في ARM):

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

ضع سلسلة الاتصال في `.env` باسم `APPLICATIONINSIGHTS_CONNECTION_STRING` ومعرّف ARM للمكوّن باسم
`APPINSIGHTS_RESOURCE_ID`. يؤدي إنشاء مورد App Insights أيضًا إلى إنشاء *Failure Anomalies* للكشف الذكي
قاعدة تنبيه في مجموعة الموارد؛ تذكّرها عند [التنظيف](#clean-up).

## 2. إنشاء الوكيل وإصدار الآثار

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (يهيّئ التتبّع من جانب العميل، **في المعاينة**) مُصدِّر Azure Monitor، ويرسل ثلاثة
أسئلة عبر نقطة نهاية Responses للمشروع، ويطبع **معرّف التتبّع**. يجب إرسال الطلبات عبر
نقطة نهاية المشروع مع `agent_reference`، وإلا فلن يتمكن التقييم المستمر من رصدها.
لا تُسجّل المطالبات والإجابات **إلا** إذا مرّرت `--record-content`؛ استخدم ذلك في بيئة التطوير فقط.
`--entra-auth` يُصدّر باستخدام هوية Entra الخاصة بك بدلًا من مفتاح سلسلة الاتصال (لم يُتحقق منه على بيئة فعلية).

قد يستغرق ظهور بيانات القياس عن بُعد في Application Insights بضع دقائق. انتظر مرة واحدة، ثم أجرِ الاستعلام. مباشرة بعد
ربط Application Insights، قد تستغرق الخدمة عدة دقائق لبدء توجيه المقاطع من جانب الخادم إليه:
في التحقق الفعلي، أرسلت عمليات التشغيل الثلاث الأولى، فور الربط، مقاطع من جانب العميل فقط، بينما
أنتجت العمليات اللاحقة مقاطع من الجانبين. إذا لم تظهر مقاطع جانب الخادم، فأرسل مزيدًا من الأسئلة بعد انتظار قصير.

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
تُسجّل مقاطع الوكيل في جدول `dependencies` جدول. وقد لوحظت جميع الحقول التي تستخدمها الاستعلامات أثناء تشغيل فعلي:

| الحقل في `customDimensions` | المعنى |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | الوكيل وإصداره اللذان أنتجا المقطع |
| `gen_ai.request.model`, `gen_ai.response.model` | النموذج المطلوب والنموذج الذي أجاب (يتضمن الرد لاحقة تاريخ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | الرموز لكل استدعاء نموذج، في `chat` المقاطع |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ربط التتبّع بمحادثة أو باستجابة |

هناك أمران يفاجئان الناس:

- **يظهر كل تشغيل مرتين.** تصدر الخدمة `invoke_agent <name>:<version>` ومع التتبّع من جانب العميل، تصدر عمليتك
  مقاطعها `invoke_agent <name>`. ويتضمن مقطع الخدمة `gen_ai.agent.version`؛ أما استعلامات التشغيل والحجم و
  الأخطاء فتقتصر على ذلك المقطع كي يُحتسب كل تشغيل مرة واحدة.
- **تتضمن أسماء النماذج لاحقة تاريخ** (مثلًا `gpt-5.1-2025-11-13`)، لذا اجمع حسب النموذج، لا حسب اسم النشر.

لوحظ في التشغيل الفعلي (3 أسئلة): `chat` وكان p50 نحو 1.7 ثانية، وp50 الخدمة `invoke_agent` نحو 2.5 ثانية، و
266 رمزًا للإدخال بالإضافة إلى 505 رموز للإخراج. لم يُرجع استعلام الأخطاء أي صفوف لعدم حدوث أي إخفاق. أما استعلامات
إخفاقات استدعاء الأدوات (`execute_tool`) فتُكتب بالطريقة نفسها، لكنها **لم تخضع للتحقق الفعلي**: فالوكيل التجريبي لا يستخدم أدوات.

## 4. تقييم حركة الاستخدام الفعلية باستخدام التقييم المستمر (في المعاينة)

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

تُفعّل القاعدة عند `responseCompleted`، وتأخذ عيّنة من نسبة مئوية من الاستجابات (`--sampling-rate`) وتضع حدًا للتكلفة باستخدام
`--max-hourly-runs` (القيمة الافتراضية للخدمة هي 100 عملية تشغيل في الساعة). وتصبح كل استجابة مأخوذة كعيّنة عملية تقييم
يقيّمها المقيمون (الافتراضيون: الملاءمة، والالتزام بالمهمة، والعنف). استخدم معدل أخذ عينات منخفضًا في حركة الاستخدام الفعلية. ويقوم
أحد `scheduled` المتغيرات (`--interval-hours`, `--max-traces`) بتقييم الآثار الحديثة وفق جدول زمني؛ وهو
**في المعاينة** ولم يخضع **للتحقق الفعلي**.

النتيجة الفعلية: أنتجت الاستجابات الثلاث ثلاث عمليات تقييم مكتملة. وحصل الطلب الخارج عن الموضوع، الذي رفضه الوكيل على نحو صحيح،
على درجة 1.0 في الملاءمة ولم يجتز ذلك الحد. وهذا تذكير بضرورة قراءة حالات الإخفاق قبل
التصرف بناءً عليها: فقد يكون الرفض هو السلوك الصحيح.

**أي واجهة API؟?** تستخدم الدورة التدريبية `openai_client.evals.create` بالإضافة إلى `project_client.evaluation_rules.create_or_update`
لأن ذلك ما توثّقه حاليًا صفحة Learn الخاصة بالتقييم المستمر. وتطبع OpenAI SDK رسالة
`DeprecationWarning` تفيد بأن Evals API مهملة، ولا تذكرها Learn. راجع الصفحة
مجدّدًا قبل البناء اعتمادًا على ذلك؛ فهذا الدرس لا يخمّن بديلًا.

## 5. مراقبة السجلات المباشرة باستخدام `azd ai agent monitor`

بالنسبة إلى وكيل **مستضاف** في (الدروس 4 و5 و8) يمكنك بث سجلات الحاوية:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

لا يعمل هذا مع وكيل المطالبات في هذا الدرس. تم التحقق من العلامات باستخدام `azd ai agent monitor
--help` (azd agents 1.3.1) لكن الأمر **لم يخضع للتحقق الفعلي**.

## 6. التنبيهات ولوحة المعلومات (ما الخطوة التالية)

لم يخضع للتحقق الفعلي، باستثناء أن إنشاء Application Insights يؤدي أيضًا إلى إنشاء *Failure Anomalies* قاعدة تنبيه.
تعرض علامة التبويب **إنشاء > الوكلاء > المراقبة** في Foundry التقييمات المتكررة، واختبارات الفريق الأحمر المجدولة (في المعاينة)
وتنبيهات التقييم (في المعاينة). أما قواعد التنبيه في Azure Monitor التي تستند إلى استعلامات KQL الخاصة بك، (مثل تجاوز معدل الأخطاء
حدًا معينًا،) فهي الخطوة التالية؛ أنشئها بالاستناد إلى الاستعلامات الواردة في `kql_queries.py`.

## ما تم التحقق منه

تم التحقق في 10 ديسمبر 2026 باستخدام azd agents 1.3.1 وazure-ai-projects 2.11.0،
وazure-monitor-opentelemetry 1.8.12 وazure-monitor-query 2.0.0 وopenai 3.63.0، مقابل مشروع فعلي:
إنشاء الموارد واتصال المشروع، `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` و `errors` مع تطبيق عامل التصفية النهائي على `gen_ai.agent.version`، والتحقق منه
بمقارنة العدد الخام لكلا نوعَي المقاطع؛ `trace`, `latency` و `tokens` في تشغيل سابق),
`create_evaluation_rule.py` (المقيّمون، وcontinuous، وlist، وresults، وpause، وresume، وdelete) والتنظيف.
أعاد الاستعلام `errors` صفر صفوف لعدم حدوث أي إخفاق، لذا لم يُختبر مسار الإخفاق فعليًا.
**لم يخضع للتحقق الفعلي:** القاعدة المجدولة، `--entra-auth`, `--record-content`, `azd ai agent monitor`,
واستعلامات إخفاق استدعاء الأدوات، وقواعد التنبيه، وعروض المدخل. ولا تحتاج الاختبارات غير المتصلة بالإنترنت في
`tests/test_production_monitoring.py` إلى شبكة.

## التنظيف

احذف بالترتيب التالي. ابدأ بالقواعد المجدولة لإيقاف احتساب تكلفتها:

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

| العَرَض | الحل |
|---|---|
| لا تُرجع الاستعلامات أي صفوف | انتظر بضع دقائق بعد التشغيل؛ وتحقق من النطاق الزمني و `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | إذا كان الجهاز بطيئًا، فعيّن `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| تنتهي عمليات التقييم بحالة فشل | استدعِ الوكيل عبر نقطة نهاية Responses للمشروع مع `agent_reference`. |
| رُفضت قاعدة التقييم | امنح الهوية المُدارة للمشروع دور **Foundry User** على مورد Foundry. |
| الاستعلام محظور | أضف دور **Log Analytics Reader** (وPrivileged Monitoring Data Reader للجداول المحمية). |
| استجابة HTTP 429 من واجهة API للاستعلام | تقلّل الأداة وتيرة المحاولات ثم تعيد المحاولة؛ قلّل النطاق الزمني. |
| تبدو الأعداد مضاعفة | أنت تحتسب مقاطع العميل والخدمة؛ استخدم عامل تصفية على `gen_ai.agent.version`. |

## المصادر

- [إعداد التتبّع لوكلاء Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [التتبّع من جانب العميل (في المعاينة)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [التقييم المستمر والمجدول (في المعاينة)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [لوحة معلومات مراقبة الوكلاء](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## الخطوات التالية

- استخدم هذه المؤشرات لتحسين الوكيل في [الدرس 9](../../../lesson-9-agent-optimizer).
- اجعل التقييمات شرطًا لإصدار النسخ، وانشر بأمان في [الدرس 13](../../../lesson-13-agent-cicd).
- جدولة عمليات تشغيل متكررة أو مدفوعة بالأحداث باستخدام [الدرس 10: الإجراءات الروتينية](../lesson-10-routines/README.md) (في المعاينة).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->