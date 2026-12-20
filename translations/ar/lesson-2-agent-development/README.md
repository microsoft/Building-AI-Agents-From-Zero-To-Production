# تطوير الوكلاء — الدرس 2

في الدرس 1، ربطت أسئلة الإعداد بالأدوات. هنا ستُعِدّ أول وكيل محلي لك، وتتحقق من إجابة باستخدام دليل الموظفين، وترى كيف يوجّه المنسّق الطلب إلى وكيل متخصص.

## الأدوات وتعليمات الإعداد

### Microsoft Foundry

تعمل العينات ضمن عملية Python الخاصة بك، وتستخدم [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) لاستدلال النموذج والأدوات المستضافة. لا يؤدي فتح DevUI الخاص بها إلى نشر وكيل. وقد تترتب رسوم على إرسال الرسائل وتخزين الملفات.

### نماذج OpenAI

أُعِدّت عينات الوكلاء البرمجية في هذه الدورة لاستخدام نماذج OpenAI عبر [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

اتبع التعليمات الواردة في [إعداد موارد Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) لنشر `gpt-5.1` للمحادثة. وبالنسبة إلى طلبات البرمجة، انشر أيضًا `gpt-5-codex` في المشروع نفسه. سجّل **أسماء عمليات النشر**, التي لا يلزم أن تكون أسماء النماذج.

### Microsoft Agent Framework

كما ذكرنا سابقًا، سنستخدم [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) لإنشاء وكلائنا الذكيين وتنسيقهم.

من جذر المستودع، أنشئ بيئة افتراضية باستخدام **Python 3.12 أو إصدار أحدث** وقم بتفعيلها. ثم ثبّت حزم الدورة ذات الإصدارات المحددة:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### المصادقة باستخدام Azure

تتم مصادقة الوكلاء إلى Microsoft Foundry باستخدام بيانات اعتماد Azure CLI الخاصة بك
(`AzureCliCredential`)، لذا يجب تسجيل الدخول قبل تشغيل أي عينة:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

تأكد من أن حسابك لديه دور **Foundry User** في مشروع Foundry حتى يتمكن من إنشاء الوكلاء
واختبارهم. وكان هذا الدور يُسمى سابقًا **Azure AI User**; ؛ ولم يتغير معرّف الدور أو
أذوناته الأساسية. راجع [التحكم في الوصول المستند إلى الأدوار في Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
إذا كانت البوابة لا تزال تعرض الاسم القديم أثناء طرح إعادة التسمية.

### إعداد متغيرات .env

لتشغيل عينات التعليمات البرمجية في هذه الدورة، ستحتاج إلى إنشاء `.env` ملف في الدليل الجذر لهذا المشروع. 

ولتسهيل الأمر، يمكنك نسخ الملف `.env.example` المرفق:

```bash
cp .env.example .env
``` 

أدخِل إعدادات النشر التالية:

| المتغير | ماهيته | مكان العثور عليه |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | نقطة نهاية مشروع **Foundry** ، التي تنتهي بـ `/api/projects/<project>` | مدخل Foundry → مشروعك → **نظرة عامة** → *نقاط النهاية* |
| `FOUNDRY_MODEL` | اسم نشر النموذج الذي تعمل عليه وكلاؤك (على سبيل المثال `gpt-5.1`) | مدخل Foundry → **النماذج + نقاط النهاية** |
| `FOUNDRY_CODING_MODEL` | النشر المستخدم للبرمجة (تكون قيمته الافتراضية `gpt-5-codex`) | المشروع نفسه → **النماذج + نقاط النهاية** |

### إنشاء مخزن متجهات الموظفين

يبحث وكيل الموظفين وسير عمل تسليم المهام والدرس 3 في دليل الموظفين المحفوظ في
Microsoft Foundry **مخزن متجهات**. أنشئه مرة واحدة وانسخ المعرّف الذي يطبعه إلى `.env`
باسم `VECTOR_STORE_ID` (شغّله من جذر المستودع كي يلتقط `.env`):

```bash
python setup_vector_store.py
```

يرفع كلا مدخلي الإعداد الملف نفسه [`data/employees.md`](../data/employees.md) إلى مخزن جديد؛ شغّل أحدهما فقط. وإذا كنت تستخدم حساب التخزين الخاص بك، فتحقق من [أذونات البحث عن الملفات](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)، بما في ذلك **Storage Blob Data Contributor** لعمليات الرفع.

### تشغيل عينة

يعمل كل وكيل عبر DevUI محلي خاص به. على سبيل المثال:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

افتح `http://localhost:8090`. إذا طلب DevUI رمز bearer، فالصق **رمز DevUI المحلي** من الطرفية، وليس بيانات اعتماد Azure أو GitHub. جرّب «من يدير فريق هندسة الذكاء الاصطناعي؟» وتحقق من الإجابة بمقارنتها مع [`data/employees.md`](../data/employees.md). أوقف الخادم باستخدام Ctrl+C. أعد استخدام مخزن المتجهات في الدرس 3؛ وأزله مع الملف الذي رفعته من المشروع عند إكمال الدورة.

## الوكلاء في هذا الدرس

كل عينة وكيل مستقل مبني باستخدام Microsoft Agent Framework. وتُنفذ هذه العينات مجتمعةً
السيناريوهات التي صممتها في [الدرس 1](../lesson-1-agent-design/README.md):

| العينة | سيناريو الدرس 1 | الأداة المستخدمة | المنفذ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | السيناريو 1 — البحث عن موظف | مستضاف في Foundry **البحث عن الملفات** عبر مخزن متجهات | 8090 |
| `task-recommendation-agent.py` | السيناريو 2 — التوصية بمهام | **GitHub MCP** الخادم (أداة MCP مستضافة) | 8095 |
| `azure-learning-agent.py` | السيناريو 3 — مساعد البرمجة (البحث) | **Microsoft Learn MCP** الخادم (أداة MCP مستضافة) | 8092 |
| `coding-agent.py` | السيناريو 3 — مساعد البرمجة (البرمجة) | نموذج برمجة مباشرةً؛ بدون أداة Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | وكيل مساعد | Learn MCP + الاستدلال | 8091 |
| `agent-orchestration.py` | يوجّه أسئلة الأشخاص والتعلّم والبرمجة (ولا يستدعي GitHub) | متعدد الوكلاء **تسليم المهام** التنسيق | 8094 |

لتجربة تسليم المهام، ابدأ `python lesson-2-agent-development/agent-orchestration.py` وافتح المنفذ 8094. اسأل: «أرني مثالًا بلغة Python لدالة Azure تُفعّل عبر HTTP». لاحظ توجيه الطلب إلى وكيل التعلّم للحصول على الوثائق، ثم إلى وكيل البرمجة للحصول على مقتطف برمجي. راجع التعليمات البرمجية المُنشأة قبل تشغيلها بنفسك.

> **ملاحظة حول وكيل التوصية بالمهام.** `task-recommendation-agent.py` يحتاج إلى
> `GITHUB_PERSONAL_ACCESS_TOKEN` في `.env` (أنشئ واحدًا على
> <https://github.com/settings/personal-access-tokens/new>). يقرأ أحدث
> التزامات GitHub والمشكلات المفتوحة في المستودع الذي تحدده. استخدم رمزًا مميزًا دقيق الصلاحيات وقصير الأجل
> للقراءة فقط، مع إمكانية الوصول إلى **المحتويات** و **المشكلات** في المستودعات المطلوبة فقط.
> يمرر الوكيل الرمز المميز عبر Foundry إلى GitHub. لا تلصقه في DevUI.

لمقارنة هذه الوكلاء التي تعمل ضمن العملية بإصدار ذي نسخ في Foundry، انتقل إلى أمثلة [وكيل المطالبة المحفوظة وأداة Microsoft Copilot](./saved-agents/README.md). وللسماح للمستخدم بالتحدث إلى وكيل بدلًا من الكتابة، راجع [الدرس 11: الوكلاء الصوتيون](../lesson-11-voice-agents/README.md).

## الموارد

- [نظرة عامة على Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [وكلاء المطالبات في Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استخدام أداة Microsoft Copilot مع وكلاء المطالبات (معاينة)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [إعلان أداة Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون بأداة Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقارنة الوكلاء التصريحيين ووكلاء المحركات المخصصة لـ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [التحكم في الوصول المستند إلى الأدوار في Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->