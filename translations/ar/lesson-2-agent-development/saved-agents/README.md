# نفّذ مهمة الإعداد الأولية نفسها باستخدام بيئتي تشغيل مطالبات Foundry

يوجد [وكيل مطالبات محفوظ](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) له اسم وإصدار في مشروع Foundry. ينفّذ Foundry تعليماته. وهذا يختلف عن عيّنة DevUI في الدرس 2، حيث تنسّق Python استدعاءات النموذج، كما يختلف عن [وكيل الدرس 4 المستضاف](../../lesson-4-agentdeployment/README.md)، حيث يشغّل Foundry **شفرتك**.

| جرّب هذا | ما الذي ينبغي ملاحظته |
| --- | --- |
| [بيئة تشغيل المطالبات الافتراضية](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | يجيب وكيل ذو إصدار عن سؤال في قائمة تحقق. لا حاجة إلى حاوية أو تنسيق مخصص أو أدوات إطار عمل. |
| [إطار عمل Microsoft Copilot (معاينة)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ما زال وكيل مطالبات. يمكنه كتابة قائمة التحقق في مساحة العمل المُدارة وقراءتها في الدور التالي. لا حاجة إلى صورة Docker أو إطار عمل محلي للتشغيل. |

## 1. أنشئ وكيل مطالبات افتراضيًا

ثبّت [المتطلبات الموجودة في جذر المشروع](../../../../requirements.txt)، وسجّل الدخول باستخدام `az login`، وانسخ [`.env.example`](../../../../.env.example) إلى `.env` في جذر المستودع. عيّن `FOUNDRY_PROJECT_ENDPOINT` و `FOUNDRY_MODEL` إلى **مشروعك** ونقطة نهاية **واسم النشر**. تحتاج هويتك إلى صلاحية **Foundry User** للوصول إلى ذلك المشروع.

من جذر المستودع:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ابحث عن `Created onboarding-…, version …` متبوعًا بقائمة تحقق غير فارغة. ينشئ البرنامج النصي وكيلًا باسم فريد، ويبدأ محادثة، ويستدعي نقطة نهاية Responses الخاصة بالوكيل، ويحذف المحادثة والوكيل التجريبي عند الخروج. وتتيح حزمة SDK `allow_preview=True` إمكانية استخدام **عميل مقيّد بنطاق الوكيل**; لكنها لا تتيح إطار عمل Copilot. يؤدي هذا الاستدعاء إلى استهلاك موارد النموذج. إذا أوقفت العملية قبل التنظيف، فاحذف الوكيل التجريبي المطبوع اسمه في Foundry فقط.

## 2. جرّب إطار عمل Copilot المُدار (في المعاينة العامة)

استخدم **اسم وكيل جديد**: لا يمكنك إضافة إطار العمل أو إزالته بتغيير إصدار وكيل موجود أثناء هذه المعاينة. تحقّق أولًا من [المناطق والنماذج المدعومة](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) يجب أن يدعم النشر الاستدلال واستدعاء الأدوات؛ أما عمليات النشر التي تستخدم نموذجك الخاص فغير مدعومة. ليس لهذه المعاينة اتفاقية مستوى خدمة للإنتاج.

استخدم **مشروع تعلّم موجودًا** ونشر نموذج. ثبّت [azd وامتدادات Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)، وسجّل الدخول باستخدام `azd auth login`، وافتح `managed-harness` في طرفية. فعّل المعاينة لهذه الصدفة:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

في Bash، استخدم `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. عيّن بيئة azd صراحةً؛ فهي منفصلة عن Python الخاص بالمستودع `.env`. استبدل العناصر النائبة أدناه بقيمك الحالية. إذا كان `onboarding-checklist` مستخدمًا بالفعل، فغيّر `name` الخاصة بالخدمة في `azure.yaml` إلى اسم جديد قبل النشر.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

تحقّق من الإصدار المنشور: ينبغي أن يتضمن تعريفه `kind: prompt`, `harness.type: microsoft_copilot_preview`، مع تمكين القراءة والكتابة للملفات فقط/في مجموعة أدوات إطار العمل. لا يحتاج المثال إلى الصدفة أو الوصول إلى الويب أو الوكلاء الفرعيين أو اتصال أداة.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ابحث عن عمليات الملفات في تتبّع الاستجابة، وليس فقط عن ادعاء كتابة ملف. في مخرجات SDK، تكون هذه العمليات `function_call` عناصر مثل `create` و `view`، ويتبع كلًّا منها `function_call_output`. يجب أن يستخدم الدور الثاني **المحادثة نفسها**. تحصل المحادثة الجديدة على مساحة عمل منفصلة ولا يمكنها رؤية الملف؛ وهذه ليست مساحة تخزين دائمة للمستندات. استخدم في شيفرة SDK **الخاصة بالوكيل** نقطة نهاية Responses ومحادثة صريحة في كل طلب. لا يمكن هنا استخدام نقطة نهاية Responses على مستوى المشروع بدلًا منها.

تختلف قراءة قائمة التحقق كنص عن إرجاع ملف قابل للتنزيل. ولإرجاع الملفات المُنشأة أو استخدام Toolbox، تحتاج **هوية الوكيل** أيضًا إلى صلاحية Foundry User على المشروع؛ فلا يكفي منحها للمطوّر وحده. لا يتطلب هذا المختبر أيًا من هاتين الإمكانيتين.

عند الانتهاء، شغّل `azd ai agent delete` في دليل هذا المثال. راجع الاسم المستهدف في مطالبة التأكيد؛ ولا **تحذف** المشروع المشترك أو مجموعة الموارد. وفي البرنامج النصي، يحتاج `--no-prompt` أيضًا إلى `--force` باعتبارها موافقة صريحة. راجع [استخدام إطار عمل Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) للاطلاع على القيود الحالية المتعلقة بالأدوات والملفات والهوية والمعاينة.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->