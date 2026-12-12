# نفّذ مهمة الإعداد نفسها باستخدام بيئتي تشغيل لمطالبات Foundry

يمتلك [وكيل مطالبات محفوظ](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) اسمًا وإصدارًا في مشروع Foundry لديك. ينفّذ Foundry تعليماته. وهذا يختلف عن نموذج DevUI في الدرس 2، حيث تنسّق Python استدعاءات النموذج، ويختلف أيضًا عن [الوكيل المستضاف في الدرس 4](../../lesson-4-agentdeployment/README.md)حيث ينفّذ Foundry **شفرتك**.

| جرّب هذا | ما الذي ينبغي ملاحظته |
| --- | --- |
| [بيئة تشغيل المطالبات الافتراضية](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | يجيب وكيل ذو إصدار عن سؤال في قائمة تحقق. لا حاوية ولا تنسيق مخصص ولا أدوات لإطار العمل. |
| [إطار عمل Microsoft Copilot (معاينة)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ما زال وكيل مطالبات. يمكنه كتابة قائمة التحقق في مساحة العمل المُدارة وقراءتها في الدور التالي. لا تحتاج إلى صورة Docker أو إطار عمل محلي لتشغيله. |

## 1. إنشاء وكيل مطالبات افتراضي

ثبّت [المتطلبات الأساسية في جذر المستودع](../../../../requirements.txt)وسجّل الدخول باستخدام `az login`وانسخ [`.env.example`](../../../../.env.example) إلى `.env` في جذر المستودع. اضبط `FOUNDRY_PROJECT_ENDPOINT` و `FOUNDRY_MODEL` على **المشروع** ونقطة نهاية **اسم النشر**. تحتاج هويتك إلى صلاحية **مستخدم Foundry** للوصول إلى هذا المشروع.

من جذر المستودع:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ابحث عن `Created onboarding-…, version …` يتبعه قائمة تحقق غير فارغة. ينشئ البرنامج النصي وكيلًا باسم فريد، ويبدأ محادثة، ويستدعي نقطة نهاية Responses الخاصة بالوكيل، ثم يحذف المحادثة والوكيل النموذجي عند الخروج. تتيح `allow_preview=True` حزمة SDK **العميل المقيّد بالوكيل**; لكنها لا تفعّل إطار عمل Copilot. يترتب على هذا الاستدعاء استخدام للنموذج. إذا أوقفت العملية قبل التنظيف، فاحذف الوكيل النموذجي المطبوع فقط من Foundry.

## 2. جرّب إطار عمل Copilot المُدار (معاينة عامة)

استخدم **اسم وكيل جديد**: لا يمكنك إضافة إطار العمل أو إزالته بتغيير إصدار وكيل موجود أثناء هذه المعاينة. تحقّق من [المناطق والنماذج المدعومة](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) أولًا. يجب أن يدعم النشر الاستدلال واستدعاء الأدوات؛ ولا تُدعم عمليات النشر التي تستخدم نموذجك الخاص. ليس لهذه المعاينة اتفاقية مستوى خدمة للإنتاج.

استخدم **مشروع تعلّم موجودًا** ونشر نموذج موجودًا. ثبّت [azd وإضافات Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)وسجّل الدخول باستخدام `azd auth login`وافتح `managed-harness` في طرفية. فعّل المعاينة لهذه الصدفة:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

في Bash، استخدم `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. اضبط بيئة azd صراحةً؛ فهي منفصلة عن بيئة Python الخاصة بالمستودع `.env`. استبدل العناصر النائبة أدناه بالقيم الموجودة لديك. إذا كان `onboarding-checklist` مستخدمًا بالفعل، فغيّر `name` الخاصة بالخدمة في `azure.yaml` إلى اسم جديد قبل النشر.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

تحقّق من الإصدار المنشور: ينبغي أن يتضمن تعريفه `kind: prompt`, `harness.type: microsoft_copilot_preview`، مع تفعيل قراءة الملفات/والكتابة فقط ضمن مجموعة أدوات إطار العمل. لا يحتاج المثال إلى الصدفة أو الوصول إلى الويب أو الوكلاء الفرعيين أو اتصال أداة.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ابحث عن عمليات الملفات في سجل الاستجابة، لا عن مجرد ادعاء بكتابة ملف. في مخرجات SDK، تكون هذه `function_call` عناصر مثل `create` و `view`، ويتبع كلًا منها `function_call_output`. يجب أن يستخدم الدور الثاني **المحادثة نفسها**. تحصل المحادثة الجديدة على مساحة عمل منفصلة ولا يمكنها رؤية الملف؛ وهذه ليست مساحة تخزين دائمة للمستندات. في شيفرة SDK، استخدم نقطة نهاية Responses الخاصة بـ **الوكيل** ومحادثة صريحة في كل طلب. لا تصلح نقطة نهاية Responses على مستوى المشروع بديلًا عنها هنا.

تختلف قراءة قائمة التحقق كنص عن إرجاع ملف قابل للتنزيل. لإرجاع ملفات مُنشأة أو استخدام Toolbox، تحتاج **هوية الوكيل** أيضًا إلى صلاحية مستخدم Foundry في المشروع؛ ولا يكفي منحها للمطوّر وحده. لا يحتاج هذا التدريب العملي إلى أي من هاتين الإمكانيتين.

عند الانتهاء، شغّل `azd ai agent delete` في دليل هذا المثال. راجع اسم الهدف في مطالبة التأكيد؛ ولا **تحذف** المشروع المشترك أو مجموعة الموارد. وفي البرنامج النصي، `--no-prompt` تحتاج أيضًا إلى `--force` كموافقة صريحة. راجع [استخدام إطار عمل Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) للاطّلاع على القيود الحالية للأدوات والملفات والهوية والمعاينة.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->