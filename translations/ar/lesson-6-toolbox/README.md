# الدرس 6&#58; صندوق أدوات Microsoft — أدوات خاضعة للحوكمة للوكلاء

بقلم [الدرس 5](../lesson-5-hosted-agents-production/README.md) يعمل وكيلك المستضاف في
بيئة الإنتاج مع إعدادات التخزين والحوكمة التي تحتاج إليها مؤسستك&#46; لكن ألقِ نظرة على
وكيل الدرس 4&#58; كانت كل أداة **مضمنة برمجياً** في `main.py` — عنوان URL لـ Microsoft Learn MCP، و
مخزن المتجهات للبحث في الملفات، وما إلى ذلك&#46; ينجح هذا مع وكيل واحد، لكنه **لا** يتوسع ليناسب
مؤسسة تضم عشرات الوكلاء والفرق&#46;

يقدم هذا الدرس **Microsoft Toolbox**: الطريقة التي تتيح بها Foundry تحديد مجموعة منتقاة من
الأدوات **مرة واحدة**, وإدارتها **مركزياً**, وإتاحتها لأي وكيل عبر نقطة نهاية **واحدة
خاضعة للحوكمة**. تتوفر خدمة [Toolbox عموماً](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
وقد تختلف حالة إصدار الأدوات الفردية وتكاملات العملاء&#46;

## أهداف التعلم

بنهاية هذا الدرس، ستتمكن من&#58;

- شرح مشكلة انتشار الأدوات التي يعالجها Toolbox&#46;
- وصف كيفية إنشاء أدوات Toolbox واكتشافها واستهلاكها وإخضاعها للحوكمة&#46;
- **إنشاء** إصدار من صندوق أدوات باستخدام Foundry SDK&#46;
- **استهلاك** صندوق أدوات من وكيل محلي مبني بإطار عمل Microsoft Agent عبر نقطة نهاية MCP واحدة&#46;
- استخدام **إدارة الإصدارات** لنشر تغييرات الأدوات دون تعديل رمز الوكيل أو إعادة نشره&#46;
- تطبيق **الحوكمة**: والتحكم في الوصول المستند إلى الأدوار &#40;RBAC&#41; وحقن بيانات الاعتماد والضوابط الوقائية (للذكاء الاصطناعي المسؤول &#40;RAI&#41;) والسياسات&#46;

---

## المتطلبات الأساسية

1. إكمال [الدرس 4](../lesson-4-agentdeployment/README.md) ويُفضّل أيضاً
   [الدرس 5](../lesson-5-hosted-agents-production/README.md).
2. مشروع **Microsoft Foundry** مع صلاحية إنشاء موارد Toolbox وإدارتها&#46;
3. **تمت مصادقة Azure CLI** &#58; `az login`&#46; يطلب النموذج رموزاً مميزة لـ
   `https://ai.azure.com/.default` باستخدام هوية المطوّر الخاصة بك&#46;
4. **Python 3.12+** مع تثبيت تبعيات الدورة (`python -m pip install -r requirements.txt`
   من جذر المستودع).
5. نشر نموذج (على سبيل المثال `gpt-5.1`)&#46; في الجذر `.env`عيّن `FOUNDRY_PROJECT_ENDPOINT`
   إلى نقطة نهاية مشروعك و `FOUNDRY_MODEL` إلى **اسم النشر**.

---

## 1&#46; المشكلة&#58; انتشار الأدوات

قد يعتمد الوكيل الواحد على أدوات كثيرة — واجهات REST API وخوادم MCP والموصلات والتدفقات — ولكل منها
نموذج المصادقة الخاص بها والفريق المسؤول عنها&#46; ومع التوسع في المؤسسة&#58;

- تعيد الفرق **تنفيذ الأدوات نفسها** بشكل مستقل&#46;
- **تتكرر بيانات الاعتماد** عبر الوكلاء والمستودعات&#46;
- **تصبح الحوكمة غير متسقة** — إذ يطبّق كل وكيل (السياسة أو يغفل عنها) بمفرده&#46;
- كما أن **الرؤية محدودة** بشأن الأدوات الموجودة أو الجهات التي تستخدمها&#46;

يتعثر المطورون — ليس لقصور قدرات النماذج، بل لأن **تكامل الأدوات يصبح
عنق الزجاجة**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

تمتلك المؤسسات البنية التحتية بالفعل — البوابات وخزائن بيانات الاعتماد والسياسات وإمكانية الملاحظة&#46;
ما كان ينقصها هو تجربة للمطورين تحزمها في شيء **قابل لإعادة الاستخدام،
وسهل الاكتشاف وخاضع للحوكمة افتراضياً**. وهذا هو Toolbox&#46;

---

## 2&#46; ما هو Toolbox؟

إن **Toolbox** هو **مورد مُدار في Foundry**. تحدد مجموعة منتقاة من الأدوات مرة واحدة، وتديرها
مركزياً في Foundry، وتتيحها عبر **نقطة نهاية واحدة متوافقة مع MCP** يمكن لأي
وكيل استهلاكها&#46; وفي وقت التشغيل، تتولى المنصة **حقن بيانات الاعتماد وتحديث الرموز المميزة و
إنفاذ سياسات المؤسسة**.

وبما أن صندوق الأدوات مورد مُدار، يمكنك إضافة الأدوات أو إزالتها أو إعادة تهيئتها **دون
تغيير التعليمات البرمجية في وكيلك** — إذ يتصل الوكيل دائماً بنقطة النهاية نفسها&#46;

يشرح [الدليل العام لـ Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
أربع طرق للعمل مع الأدوات&#58;

| الجانب | ما الذي يتيحه |
|--------|-----------------|
| **الإنشاء** | اختيار الأدوات وتهيئة اتصالاتها ونشر إصدار&#46; |
| **الاكتشاف** | استخدام البحث عن الأدوات للعثور على الأدوات ذات الصلة دون إدراج كل تعريف في كل طلب إلى النموذج&#46; |
| **الاستهلاك** | توصيل وكيل بنقطة نهاية واحدة متوافقة مع MCP لاكتشاف الأدوات واستدعائها&#46; |
| **الحوكمة** | إدارة الوصول والسياسات وترقية الإصدارات مركزياً&#46; |

واجهة الاستهلاك **مفتوحة**: إذ يمكن لأي بيئة تشغيل أو عميل متوافق مع MCP استخدام صندوق الأدوات —
مثل Microsoft Agent Framework وLangGraph وGitHub Copilot وClaude Code وMicrosoft Copilot Studio أو
الرمز المخصص&#46;

تُشارك صناديق الأدوات بين أنواع الوكلاء، ولا تقتصر على الوكلاء المستضافين&#46;
يمكن لوكيل موجّه يستخدم بنية Microsoft Copilot **(&#40;معاينة&#41;)** استدعاء صندوق أدوات، لكن
هوية مثيله تحتاج إلى دور **Foundry User** في المشروع، بشكل منفصل عن دور المستخدم الخاص بك&#46;
عيّن هذا الدور بعد إنشاء الوكيل فقط؛ راجع
[المتطلبات الأساسية لهوية البنية](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### أنواع الأدوات التي يمكن أن يتضمنها صندوق الأدوات

بحث الويب · MCP · Azure AI Search · مفسّر التعليمات البرمجية · البحث في الملفات · OpenAPI · **من وكيل إلى وكيل
(A2A)** · Fabric IQ · البحث عن الأدوات · Work IQ · أتمتة المتصفح · مراجع المهارات (&#40;معاينة&#41;)، بالإضافة إلى
**ضابط وقائي (RAI) يُطبّق** على مستوى صندوق الأدوات&#46;

> **نصيحة:** استخدم أسماء مميزة وأوصافاً واضحة كي يتمكن النموذج من التفريق بين الأدوات المتشابهة&#46;
> راجع [دليل Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> لمعرفة الدعم حسب الأداة والمنطقة والنموذج والعميل&#46;

---

## 3&#46; إنشاء صندوق أدوات

باستخدام `azure-ai-projects` حزمة الدورة، استخدم `project.toolboxes.create_version` وفئة أدوات مخصصة لـ Toolbox&#46; ينشر المثال التالي إصداراً يتضمن البحث للقراءة فقط في
وثائق Microsoft Learn&#46;
البحث في وثائق Microsoft Learn للقراءة فقط&#46; **يؤدي تشغيله إلى الكتابة في مشروع Foundry الخاص بك**. إذا كنت تملك بالفعل
صندوق أدوات، فتجاوز هذه الخطوة واستخدم نقطة نهاية الاستهلاك الخاصة به&#46;

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

لا يحتاج خادم Learn MCP العام إلى بيانات اعتماد لخدمة لاحقة&#46; أما الخادم المحمي،
فهيّئ اتصالاً في Foundry **و** أشر إلى `project_connection_id`؛ ولا تضع مفتاح API
في وكيلك&#46; يمكنك أيضاً إدارة صناديق الأدوات باستخدام REST API، `azd`أو Foundry Toolkit&#46;

---

## 4&#46; استهلاك صندوق أدوات من وكيلك

يتيح صندوق الأدوات **نقطة نهاية MCP**. وهناك نمطان&#58;

| الدور | نقطة النهاية | متى تُستخدم |
|------|----------|-------------|
| **مستهلك صندوق الأدوات** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | توصيل الوكلاء&#46; وتقدّم دائماً **الإصدار الافتراضي**. |
| **مطوّر صندوق الأدوات** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | اختبار إصدار محدد قبل ترقيته&#46; |

> **وصّل الوكلاء بنقطة نهاية *المستهلك* لأنها تقدّم الإصدار الافتراضي دائماً، يمكنك.** ترقية الإصدارات الجديدة
> دون تغيير رمز الوكيل أو إعادة نشره **توصيل الوكيل المحلي**.

### يستخدم

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ، المقدّمة من حزمة `FoundryToolbox`ما قبل الإصدار
&#46; بخلاف أداة MCP مستضافة تستدعيها خدمة النموذج، `agent-framework-foundry-hosting` يعمل هذا المحوّل ضمن عملية وكيلك&#46; وهو يصادق على
كل من **اكتشاف الأدوات واستدعاءها** ويربط إعدادات الموافقة لكل أداة في صندوق الأدوات بطلبات الموافقة في Agent Framework&#46;
عيّن هذه المتغيرات في جذر

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

&#46; استخدم نقطة نهاية HTTPS موثوقة لصندوق الأدوات الخاص بك&#58; `.env`يرسل المحوّل رمز Foundry المميز لحامله إلى عنوان URL هذا&#46;
تحقق أولاً

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **استخدم عميلاً لمكالمات MCP مصادقاً عليه مع.** نقطة النهاية الخاصة بالإصدار **و** لفحص أسماء الأدوات&#46; يثبت عرض القائمة إمكانية الاكتشاف، لا الوصول إلى الخدمة اللاحقة&#58; اختبر استدعاء أداة
> `tools/list` للقراءة فقط قبل ترقية الإصدار&#46;
> شغّل نموذج الاستهلاك

### من جذر المستودع&#58;

افتح عنوان URL المحلي لـ DevUI المعروض للمنفذ

```bash
python lesson-6-toolbox/toolbox_agent.py
```

إذا طُلب منك ذلك، فاستخدم رمز DevUI المميز المعروض في **8096**. محطتك الطرفية؛ فهو مخصص لهذه الجلسة المحلية فقط&#46; في المثال أعلاه، اطلب «ابحث في Microsoft
Learn عن المتطلبات الأساسية لصندوق أدوات Foundry»&#46; راجع اسم الأداة والوسيطات قبل
الموافقة على البحث&#46; إذا أعاد الاكتشاف أو الاستدعاء
أو `401` ، فتحقق من الهوية التي `403`تصل إلى صندوق الأدوات، ومنفصلةً عن ذلك، من الاتصال الذي يصل إلى خدمته اللاحقة&#46;
للتحقق من إعدادات النموذج

دون Azure **شغّل**, فهو يستخدم خادم MCP للاتصال المحلي ورمزاً مميزاً اصطناعياً، وليس مشروع Foundry&#46; `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
5&#46; إدارة الإصدارات&#58; نشر تغييرات الأدوات بأمان

---

## تمنحك إدارة إصدارات Toolbox تحكماً صريحاً في موعد سريان التغييرات&#58;

أنشئ

1. **إصداراً جديداً من صندوق الأدوات يتضمن مجموعة الأدوات المحدّثة&#46;** اختبر
2. **الإصدار عبر نقطة النهاية الخاصة بالإصدار** للمطوّر&#46; (رقِّه) إلى
3. **عندما تصبح جاهزاً&#46;** كل وكيل متصل بنقطة نهاية `default_version` المستهلك

يحصل تلقائياً على الإصدار الذي تمت ترقيته — **من دون** تغيير الرمز أو إعادة النشر **يُرقّى أول إصدار تنشئه تلقائياً ليصبح الإصدار الافتراضي&#46;
وهذا يعادل في حوكمة الأدوات عملية النشر الأزرق والأخضر&#58; تتحقق من التغيير بمعزل عن غيره،**. (ثم تغيّر الإصدار الافتراضي لجميع المستهلكين دفعة واحدة&#46;)

6&#46; الحوكمة&#58; كيف يحسّن Toolbox التحكم/يخضع Toolbox
للحوكمة افتراضياً

---

## أدوات الحوكمة التي ينبغي أن تعرفها&#58;

التحكم في الوصول المستند إلى الأدوار &#40;RBAC&#41; **امنح دور**. Foundry User

- **في مشروع صندوق الأدوات للمطوّر.** الذي **يدير الإصدارات، ولكل مستخدم نهائي في تدفقات OAuth،** الذي **تُمرر هويته&#46;** تحتاج الوكلاء الموجّهة أيضاً إلى تعيين الدور لهوية المثيل الخاصة بها&#46; أما الوكلاء المستضافون،
  فتحّقق من هوية المتصل ومتطلبات مصادقة الاتصال بدلاً من افتراض **أن أذونات المطوّر تنتقل إلى بيئة التشغيل&#46;** بيانات اعتماد مركزية
  تُحفظ بيانات اعتماد الأدوات في
  اتصالات
  Foundry، لا في رمز الوكيل
- **أو.** ملفاته&#46; تحقنها المنصة وتحدّث الرموز المميزة وقت التشغيل&#46; **الضوابط الوقائية**, سياسة RAI
  أرفق سياسة مسمّاة للذكاء الاصطناعي المسؤول بإصدار من صندوق الأدوات عبر `.env` &#46; وتعمل على
- **مستوى صندوق الأدوات (بشكل مستقل عن أي).** مرشح محتوى على مستوى النموذج، إذ تفحص مدخلات الأدوات ومخرجاتها&#46;
  `policies.rai_config.rai_policy_name`موافقة MCP **تعرض السياسة الخاصة بكل أداة&#46; ولا تقوم نقطة نهاية صندوق الأدوات**, بحظر
  الاستدعاءات
- **في.** `tools/list` &#58; يجب على **بيئة تشغيل الوكيل**
  التوقف والانتظار `tools/call` لقرار المستخدم قبل كل استدعاء&#46; لا تتجاوز سياسة بيانات التعريف الخاصة بالمحوّل باستخدام إعداد عام مثل «لا تطلب الموافقة أبداً»&#46; راجع `require_approval="always"`فرض الموافقة على الأدوات **الشبكات الخاصة** يدعم Toolbox تهيئات الشبكات الظاهرية للمؤسسات التي
  تُبقي حركة المرور داخل شبكتها&#46;
  إمكانية الرؤية [بما أن الأدوات مفهرسة مركزياً، يمكنك أخيراً جرد ما](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **هو موجود ومن يستخدمه&#46;.** تمارين عملية
  إعادة هيكلة الدرس 4
- **يضم وكيل الدرس 4 أداة Microsoft Learn MCP مُضمّنة برمجياً&#46; اشرح كيف.** ستنقل تلك الأداة إلى
  صندوق أدوات وتعيد توجيه

---

## إلى مستهلك صندوق الأدوات

1. **نقطة النهاية&#46; ما الذي يتغير في.** ؟ وما الذي لم يعد موجوداً فيه؟
   تصميم ترقية إصدار `agent-tools` تحتاج إلى إضافة أداة بحث ويب إلى صندوق أدوات مباشر تستخدمه خمسة `main.py` وكلاء&#46; صِف تسلسل الإنشاء ← الاختبار ← الترقية واشرح سبب عدم حاجة أي من الوكلاء الخمسة
   إلى إعادة النشر&#46; `main.py`اختيار هويات المصادقة
2. **بالنسبة إلى وكيل مستضاف يستدعي أداة MCP قائمة على OAuth عبر.** صندوق أدوات، اذكر الهويات التي تحتاج إلى دور
   Foundry User
   واذكر السبب&#46;
3. **موضع الضابط الوقائي.** اشرح الفرق بين مرشح محتوى على مستوى النموذج وضابط وقائي في
   صندوق الأدوات، وقدّم سيناريو واحداً تحتاج فيه تحديداً إلى ضابط صندوق الأدوات الوقائي&#46; **ذو صلة&#58; المهارات** يشارك صندوق الأدوات
4. **الأدوات.** أي الأشياء التي يمكن للوكيل استدعاؤها
   &#46; أما

---

## المهارة

فتشارك **التعليمات** (أي حزمة معارف ذات إصدار يتبعها الوكيل)يقارن **الدرس 14** &#40;معاينة&#41; **بينهما ويشرح كيفية إنشاء مهارة وإدارة إصداراتها&#46;** (الموارد). [إنشاء صندوق أدوات واختباره ونشره في Foundry](../lesson-14-memory-and-skills/README.md) (كتالوج الأدوات — Foundry Agent Service) Microsoft Agent Framework — موفر Microsoft Foundry

---

## الأدوات

- [نظرة عامة على الضوابط الوقائية](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [بدء استخدام Foundry في VS Code](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Foundry Toolkit (بروتوكول سياق النموذج)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [نظرة عامة على Foundry Agent Service](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [الوكلاء الموجّهة في Foundry Agent Service (استخدام بنية Microsoft Copilot مع الوكلاء الموجّهة)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [&#40;معاينة&#41;](https://modelcontextprotocol.io/)
- [إعلان بنية Microsoft Copilot ومرونة الوكلاء المستضافين](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [الوكلاء المدعومون ببنية Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [الوكلاء المدعومون ببنية Microsoft Copilot في Copilot Studio (&#40;معاينة&#41;)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [إعلان بنية Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون ببنية Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقارنة الوكلاء التصريحيين ووكلاء المحركات المخصصة في Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**السابق:** [الدرس 5 — الوكلاء المستضافون للإنتاج](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **التالي:** [الدرس 7 — الوكلاء المتعددون وA2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->