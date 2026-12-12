# الدرس 2 تطوير الوكيل

في الدرس الأول، ربطت أسئلة التهيئة بالأدوات. ستُعِدّ هنا أول وكيل محلي لك، وتتحقق من إجابة بالاستناد إلى دليل الموظفين، وترى كيف يُحيل المنسّق طلبًا إلى مختص.

## الأدوات وتعليمات الإعداد

### Microsoft Foundry

تعمل العينات ضمن عملية Python الخاصة بك وتستخدم [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) لاستدلال النماذج والأدوات المستضافة. لا يؤدي فتح DevUI الخاص بها إلى نشر وكيل. قد يؤدي إرسال الرسائل وتخزين الملفات إلى فرض رسوم.

### نماذج OpenAI

تم إعداد أمثلة التعليمات البرمجية للوكلاء في هذه الدورة لاستخدام نماذج OpenAI من خلال [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

اتبع [إعداد موارد Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) لنشر `gpt-5.1` للمحادثة. وبالنسبة إلى طلبات البرمجة، انشر أيضًا `gpt-5-codex` في المشروع نفسه. سجّل **أسماء عمليات النشر**, التي لا يلزم أن تكون أسماء النماذج.

### إطار عمل Microsoft Agent

كما ذُكر سابقًا، سنستخدم [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) لإنشاء وترتيب وكلاء الذكاء الاصطناعي لدينا.

من جذر المستودع، أنشئ بيئة افتراضية باستخدام **Python 3.12 أو أحدث** وفعّلها. ثم ثبّت حزم الدورة التدريبية المثبّتة الإصدارات:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### المصادقة مع Azure

الوكلاء يقومون بالمصادقة على Microsoft Foundry باستخدام بيانات اعتماد Azure CLI الخاصة بك
(`AzureCliCredential`)، لذلك يجب عليك تسجيل الدخول قبل تشغيل أي عينة:

```bash
az login
# إذا كان لديك أكثر من اشتراك، اختر الاشتراك الخاص بمشروع Foundry الخاص بك:
az account set --subscription "<your-subscription-id>"
```

تأكد من أن حسابك لديه دور **Foundry User** على مشروع Foundry حتى يتمكن من إنشاء
واختبار الوكلاء. كان هذا الدور يُسمّى سابقًا **Azure AI User**; ؛ ومعرّف الدور وأذوناته الأساسية
لم تتغير. راجع [التحكم في الوصول المستند إلى الأدوار في Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
إذا ظلت البوابة تعرض الاسم القديم أثناء طرح إعادة التسمية.

### إعداد متغيرات .env

لتشغيل عينات الشفرة في هذه الدورة، ستحتاج إلى إنشاء ملف `.env` في الدليل الجذري لهذا المشروع.

لجعل الأمر أسهل، يمكنك نسخ ملف `.env.example` المزود:

```bash
cp .env.example .env
``` 

أكمل إعدادات النشر التالية:

| المتغير | ماهيته | مكان العثور عليه |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Foundry الخاص بك **المشروع** نقطة النهاية، وينتهي بـ `/api/projects/<project>` | بوابة Foundry → مشروعك → **نظرة عامة** → *نقاط النهاية* |
| `FOUNDRY_MODEL` | اسم نشر النموذج الذي يعمل عليه وكلاؤك (على سبيل المثال `gpt-5.1`) | بوابة Foundry → **النماذج + نقاط النهاية** |
| `FOUNDRY_CODING_MODEL` | النشر المستخدَم للبرمجة (يكون افتراضيًا `gpt-5-codex`) | المشروع نفسه → **النماذج + نقاط النهاية** |

### إنشاء مخزن المتجهات للموظفين

يبحث وكيل الموظف وسير عمل التسليم والبحث في الدرس 3 في دليل موظفين محفوظ في
Microsoft Foundry **مخزن متجهات**. أنشئه مرة واحدة وانسخ المعرّف الذي يعرضه والصقه في `.env`
باسم `VECTOR_STORE_ID` (شغّله من جذر المستودع حتى يلتقط `.env`):

```bash
python setup_vector_store.py
```

يرفع كلا مدخلي الإعداد العنصر نفسه [`data/employees.md`](../data/employees.md) إلى مخزن جديد؛ شغّل واحدًا فقط. إذا كنت تستخدم حساب التخزين الخاص بك، فتحقق من [أذونات البحث عن الملفات](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)، بما في ذلك **Storage Blob Data Contributor** للتحميل.

### تشغيل عينة

لكل وكيل واجهة تطوير محلية خاصة به DevUI. على سبيل المثال:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

افتح `http://localhost:8090`. إذا طلب DevUI رمز bearer، فالصق **رمز DevUI المحلي** من الوحدة الطرفية، وليس بيانات اعتماد Azure أو GitHub. جرّب «من يدير فريق هندسة الذكاء الاصطناعي؟» وتحقّق من الإجابة بمقارنتها مع [`data/employees.md`](../data/employees.md). أوقف الخادم باستخدام Ctrl+C. أعد استخدام مخزن المتجهات للدرس 3؛ وأزله والملف الذي حمّلته من المشروع عند إكمال الدورة.

## الوكلاء في هذا الدرس

كل عينة هي وكيل مستقل مبني باستخدام Microsoft Agent Framework. معًا
ينفذون السيناريوهات التي صممتها في [الدرس 1](../lesson-1-agent-design/README.md):

| عينة | سيناريو الدرس 1 | الأداة المستخدمة | المنفذ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | السيناريو 1 — البحث عن موظف | مستضاف على Foundry **البحث عن الملفات** عبر مخزن متجهات | 8090 |
| `task-recommendation-agent.py` | السيناريو 2 — توصية المهام | **GitHub MCP** خادم (أداة MCP مستضافة) | 8095 |
| `azure-learning-agent.py` | السيناريو 3 — مساعد البرمجة (بحث) | **Microsoft Learn MCP** خادم (أداة MCP مستضافة) | 8092 |
| `coding-agent.py` | السيناريو 3 — مساعد البرمجة (برمجة) | نموذج برمجة مباشرة؛ دون أداة Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | وكيل داعم | Learn MCP + الاستدلال | 8091 |
| `agent-orchestration.py` | يوجّه أسئلة الأشخاص والتعلّم والبرمجة (لا يستدعي GitHub) | متعدد الوكلاء **للتسليم** والتنسيق | 8094 |

لتجربة الإحالة، ابدأ `python lesson-2-agent-development/agent-orchestration.py` وافتح المنفذ 8094. اطلب: «أرني مثالًا على دالة Azure تُفعَّل عبر HTTP باستخدام Python». تحقّق من أن عملية الفرز تُحيل إلى وكيل التعلّم للحصول على الوثائق، ثم إلى وكيل البرمجة للحصول على مقتطف برمجي. راجع الشيفرة البرمجية التي تم إنشاؤها قبل تشغيلها بنفسك.

> **ملاحظة حول وكيل توصية المهام.** `task-recommendation-agent.py` يحتاج إلى
> `GITHUB_PERSONAL_ACCESS_TOKEN` في حسابك `.env` (أنشئ واحدًا على
> <https://github.com/settings/personal-access-tokens/new>). ويطّلع على أحدث
> عمليات الإيداع في GitHub والمسائل المفتوحة في المستودع الذي تحدده. استخدم رمزًا دقيق النطاق وقصير الأجل
> يتضمن صلاحية القراءة فقط لـ **Contents** و **Issues** ، مع إمكانية الوصول إلى المستودعات المطلوبة فقط.
> يمرّر الوكيل الرمز عبر Foundry إلى GitHub. لا تلصقه في DevUI.

لمقارنة هؤلاء الوكلاء الذين يعملون داخل العملية مع مورد ذي إصدار في Foundry، تابع إلى [أمثلة على وكيل المطالبات المحفوظة وبيئة Microsoft Copilot](./saved-agents/README.md). ولإتاحة التحدث إلى وكيل بدلاً من الكتابة، راجع [الدرس 11: الوكلاء الصوتيون](../lesson-11-voice-agents/README.md).

## الموارد

- [نظرة عامة على خدمة Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [الوكلاء الموجّهون في خدمة Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استخدام إطار Microsoft Copilot مع الوكلاء الموجّهين (معاينة)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [إعلان إطار Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون بإطار Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقارنة الوكلاء التصريحيين ووكلاء المحركات المخصصة لـ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع خدمة Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [التحكم في الوصول المستند إلى الأدوار في Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->