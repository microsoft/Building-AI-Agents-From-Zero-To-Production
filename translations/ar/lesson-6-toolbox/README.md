# الدرس 6: صندوق أدوات Microsoft — أدوات محكومة للوكلاء

بقلم [الدرس 5](../lesson-5-hosted-agents-production/README.md) يعمل وكيلك المستضاف ضمن
الإنتاج مع وضع التخزين والحوكمة الذي تحتاجه مؤسستك. لكن ألقِ نظرة على
وكيل الدرس 4: كانت كل أداة **مضمّنة برمجيًا** في `main.py` — عنوان URL لـ Microsoft Learn MCP، ومخزن المتجهات للبحث في الملفات، وما إلى ذلك. هذا مناسب لوكيل واحد. لكنه
لا **يتوسع** ليخدم
مؤسسة تضم عشرات الوكلاء والفرق.

يقدّم هذا الدرس **Microsoft Toolbox**: وهي الطريقة التي تتيح لك بها Foundry تعريف مجموعة منتقاة من
الأدوات **مرة واحدة**, وإدارتها **مركزيًا**, وإتاحتها لأي وكيل عبر **نقطة نهاية
واحدة محكومة**. أصبحت خدمة [Toolbox متاحة عمومًا](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
وقد تختلف حالة الإصدار للأدوات الفردية وعمليات تكامل العملاء.

## أهداف التعلّم

بنهاية هذا الدرس، ستتمكن من:

- شرح مشكلة انتشار الأدوات التي يعالجها Toolbox.
- وصف كيفية إنشاء أدوات Toolbox واكتشافها واستهلاكها وحوكمتها.
- **إنشاء** إصدار من Toolbox باستخدام Foundry SDK.
- **استهلاك** Toolbox من وكيل محلي في Microsoft Agent Framework عبر نقطة نهاية MCP واحدة.
- استخدام **إدارة الإصدارات** لإصدار تغييرات الأدوات دون تغيير شيفرة الوكيل أو إعادة نشره.
- تطبيق **الحوكمة**: RBAC، وحقن بيانات الاعتماد، وضوابط (RAI) .

---

## المتطلبات الأساسية

1. إكمال [الدرس 4](../lesson-4-agentdeployment/README.md) ويُفضّل
   [الدرس 5](../lesson-5-hosted-agents-production/README.md).
2. مشروع **Microsoft Foundry** تتوفر لديك صلاحية إنشاء موارد Toolbox وإدارتها.
3. **Azure CLI** تمت المصادقة عليه: `az login`. يطلب النموذج رموزًا مميزة لـ
   `https://ai.azure.com/.default` باستخدام هوية المطوّر لديك.
4. **Python 3.12+** مع تثبيت تبعيات الدورة التدريبية (`python -m pip install -r requirements.txt`
   من جذر المستودع).
5. نشر نموذج (على سبيل المثال `gpt-5.1`). في الجذر `.env`اضبط `FOUNDRY_PROJECT_ENDPOINT`
   على نقطة نهاية مشروعك و `FOUNDRY_MODEL` على **اسم النشر**.

---

## 1. المشكلة: انتشار الأدوات

قد يعتمد وكيل واحد على أدوات عديدة — مثل واجهات REST API وخوادم MCP والموصلات والتدفقات — لكل منها
نموذج المصادقة الخاص بها والفريق المسؤول عنها. ومع التوسع على مستوى المؤسسة:

- تعيد الفرق **تنفيذ الأدوات نفسها** بشكل مستقل.
- **تتكرر بيانات الاعتماد** بين الوكلاء والمستودعات.
- **تصبح الحوكمة غير متسقة** — إذ يفرض كل وكيل (السياسة أو يتجاهلها) على حدة.
- كما أن **الرؤية محدودة** بشأن الأدوات الموجودة أو الجهات التي تستخدمها.

يتعثر المطورون — ليس لقصور النماذج، بل لأن **تكامل الأدوات يصبح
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

لدى المؤسسات بالفعل البنية التحتية — البوابات وخزائن بيانات الاعتماد والسياسات وقابلية المراقبة.
ما كان ينقص هو تجربة للمطورين تحزم هذه الإمكانات في شيء **قابل لإعادة الاستخدام،
وقابل للاكتشاف ومحكوم افتراضيًا**. وهذا هو Toolbox.

---

## 2. ما هو Toolbox

إن **Toolbox** هو **مورد مُدار في Foundry**. تعرّف مجموعة منتقاة من الأدوات مرة واحدة، وتديرها
مركزيًا في Foundry، وتتيحها عبر **نقطة نهاية واحدة متوافقة مع MCP** يمكن لأي
وكيل استهلاكها. وتتولى المنصة وقت التشغيل **حقن بيانات الاعتماد وتجديد الرموز المميزة و
فرض سياسات المؤسسة**.

ولأن Toolbox مورد مُدار، يمكنك إضافة الأدوات أو إزالتها أو إعادة تهيئتها **من دون
تغيير شيفرة الوكيل** — إذ يتصل الوكيل دائمًا بنقطة النهاية نفسها.

يصف [استعراض Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
أربع طرق للعمل مع الأدوات:

| الركيزة | ما الذي تتيحه |
|--------|-----------------|
| **الإنشاء** | اختيار الأدوات، وتهيئة اتصالاتها، ونشر إصدار. |
| **الاكتشاف** | استخدام البحث عن الأدوات للعثور على الأدوات المناسبة دون إدراج كل تعريف في كل طلب للنموذج. |
| **الاستهلاك** | توصيل وكيل بنقطة نهاية واحدة متوافقة مع MCP لاكتشاف الأدوات واستدعائها. |
| **الحوكمة** | إدارة الوصول والسياسات وترقية الإصدارات مركزيًا. |

واجهة الاستهلاك **مفتوحة**: فيمكن لأي بيئة تشغيل أو عميل متوافق مع MCP استخدام Toolbox —
مثل Microsoft Agent Framework وLangGraph وGitHub Copilot وClaude Code وMicrosoft Copilot Studio أو
الشيفرة المخصصة.

تُشارك صناديق الأدوات بين أنواع الوكلاء، ولا تقتصر على الوكلاء المستضافين.
يمكن لوكيل المطالبة الذي يستخدم موائم Microsoft Copilot **((معاينة))** استدعاء Toolbox، لكن
هوية مثيله تحتاج إلى دور **Foundry User** في المشروع، بشكل منفصل عن دور المستخدم لديك.
عيّن هذا الدور بعد إنشاء الوكيل فقط؛ راجع
[المتطلبات الأساسية لهوية الموائم](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### أنواع الأدوات التي يمكن أن يحتويها Toolbox

بحث الويب · MCP · Azure AI Search · مفسّر التعليمات البرمجية · البحث في الملفات · OpenAPI · **من وكيل إلى وكيل
(A2A)** · Fabric IQ · البحث عن الأدوات · Work IQ · أتمتة المتصفح · مراجع المهارات ((معاينة))، بالإضافة إلى
**ضابط (RAI) للسياسات** مطبّق على مستوى Toolbox.

> **تلميح:** استخدم أسماء مميزة وأوصافًا واضحة ليسهل على النموذج التفريق بين الأدوات المتشابهة.
> راجع [دليل Toolbox](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> للاطلاع على الدعم حسب الأداة والمنطقة والنموذج والعميل.

---

## 3. إنشاء Toolbox

باستخدام `azure-ai-projects` حزمة الدورة التدريبية، استخدم `project.toolboxes.create_version` وفئة أدوات خاصة بـ
Toolbox. ينشر المثال التالي إصدارًا يحتوي على بحث وثائق Microsoft Learn للقراءة فقط.
بحث وثائق Microsoft Learn. **يؤدي تشغيله إلى الكتابة في مشروع Foundry لديك**. إذا كان لديك بالفعل
Toolbox، فتجاوز هذه الخطوة واستخدم نقطة نهاية المستهلك الخاصة به.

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

لا يحتاج خادم Learn MCP العام إلى بيانات اعتماد لخدمة لاحقة. أما الخادم المحمي،
فهيّئ اتصالًا في Foundry **connection** وأشِر إليه باستخدام `project_connection_id`؛ لا تضع مفتاح API
في وكيلك. ويمكنك أيضًا إدارة صناديق الأدوات باستخدام REST API، `azd`أو Foundry Toolkit.

---

## 4. استهلاك Toolbox من وكيلك

يتيح Toolbox **نقطة نهاية MCP**. وهناك نمطان:

| الدور | نقطة النهاية | متى تُستخدم |
|------|----------|-------------|
| **مستهلك Toolbox** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | توصيل الوكلاء. وتعرض دائمًا **الإصدار الافتراضي**. |
| **مطوّر Toolbox** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | اختبار إصدار معين قبل ترقيته. |

> **صِل الوكلاء بنقطة نهاية *المستهلك* لـ Toolbox.** ولأنها تعرض دائمًا الإصدار الافتراضي،
> يمكنك ترقية الإصدارات الجديدة **دون تغيير شيفرة الوكيل أو إعادة نشره**.

### توصيل الوكيل المحلي

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) يستخدم `FoundryToolbox`الذي توفره حزمة
الإصدار التجريبي السابق `agent-framework-foundry-hosting` . وعلى خلاف أداة MCP مستضافة يستدعيها نموذج الخدمة،
يعمل هذا الموائم ضمن عملية الوكيل. وهو يصادق على **كل من** اكتشاف الأدوات واستدعاءها
ويحوّل إعدادات الموافقة لكل أداة في Toolbox إلى طلبات موافقة في Agent Framework.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

اضبط هذه المتغيرات في الجذر `.env`. استخدم نقطة نهاية HTTPS موثوقة خاصة بـ Toolbox لديك:
يرسل الموائم رمز Foundry المميز لحامل الرمز إلى عنوان URL هذا.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **تحقّق أولًا.** استخدم عميل MCP مصادقًا عليه مع **نقطة النهاية الخاصة بالإصدار** و
> `tools/list` لمعاينة أسماء الأدوات. يثبت عرض القائمة إمكانية الاكتشاف، لا الوصول إلى الخدمة اللاحقة: اختبر استدعاء أداة
> للقراءة فقط قبل ترقية الإصدار.

### تشغيل نموذج الاستهلاك

من جذر المستودع:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

افتح عنوان URL المحلي لـ DevUI المعروض للمنفذ **8096**. إذا طُلب منك ذلك، فاستخدم رمز DevUI المميز المعروض في
محطتك الطرفية؛ فهو مخصص لهذه الجلسة المحلية فقط. في المثال أعلاه، اطلب: «ابحث في Microsoft
Learn عن المتطلبات الأساسية لـ Foundry Toolbox». راجع اسم الأداة والوسيطات قبل
الموافقة على البحث. إذا أعاد الاكتشاف أو الاستدعاء `401` أو `403`، فتحقّق من الهوية التي
تصل إلى Toolbox، ومنفصلًا عن ذلك، من الاتصال الذي يصل إلى الخدمة اللاحقة.

للتحقق من توصيلات النموذج **من دون Azure،**, شغّل `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
فهو يستخدم خادم MCP محليًا ورمزًا مميزًا اصطناعيًا، وليس مشروع Foundry.

---

## 5. إدارة الإصدارات: إصدار تغييرات الأدوات بأمان

تمنحك إدارة إصدارات Toolbox تحكمًا صريحًا في وقت سريان التغييرات:

1. **أنشئ** إصدارًا جديدًا من Toolbox بمجموعة الأدوات المحدّثة.
2. **اختبره** باستخدام نقطة النهاية الخاصة بإصدار (المطوّر) .
3. **رقّه** إلى `default_version` عندما تكون مستعدًا.

سيحصل كل وكيل يشير إلى نقطة نهاية **المستهلك** على الإصدار الذي تمت ترقيته تلقائيًا — **من دون
تغييرات في الشيفرة أو إعادة نشر**. (تُرقّى النسخة الأولى التي تنشئها تلقائيًا إلى الإصدار الافتراضي.)

وهذا يعادل في حوكمة الأدوات عملية نشر أزرق/وأخضر: تتحقق من التغيير بمعزل عن غيره،
ثم تغيّر الإصدار الافتراضي لجميع المستهلكين دفعة واحدة.

---

## 6. الحوكمة: كيف يحسّن Toolbox التحكم

إن Toolbox **محكوم افتراضيًا**. فيما يلي أدوات الحوكمة التي ينبغي أن تعرفها:

- **RBAC.** امنح دور **Foundry User** في مشروع Toolbox إلى **المطوّر** الذي
  يدير الإصدارات، ولكل **مستخدم نهائي** تُمرر هويته في تدفقات OAuth.
  تحتاج وكلاء المطالبات أيضًا إلى تعيين الدور لهوية المثيل الخاصة بها. وبالنسبة إلى الوكلاء المستضافين،
  تحقّق من متطلبات المصادقة لهوية الاستدعاء والاتصال، بدلًا من افتراض انتقال
  صلاحيات المطوّر إلى بيئة التشغيل.
- **بيانات اعتماد مركزية.** تُخزّن بيانات اعتماد الأدوات في **اتصالات Foundry،**, لا في شيفرة الوكيل
  أو `.env` ملفاته. تحقنها المنصة وتجدّد الرموز المميزة وقت التشغيل.
- **ضوابط الحماية (سياسة RAI).** أرفق سياسة مسماة للذكاء الاصطناعي المسؤول بإصدار من Toolbox عبر
  `policies.rai_config.rai_policy_name`. وتعمل على **مستوى Toolbox**, بشكل مستقل عن أي
  مرشح محتوى على مستوى النموذج، مع فحص مدخلات الأدوات ومخرجاتها.
- **موافقة MCP.** `tools/list` تعرض السياسة الخاصة بكل أداة. ولا تقوم نقطة نهاية Toolbox **بـ**
  حظر `tools/call` استدعاءات الأدوات `require_approval="always"`؛ إذ يجب على **بيئة تشغيل الوكيل** التوقف والانتظار
  لقرار المستخدم قبل كل استدعاء. لا تتجاوز سياسة البيانات الوصفية للموائم باستخدام إعداد عام «عدم طلب الموافقة مطلقًا». راجع
  «فرض الموافقة على الأدوات» [فرض الموافقة على الأدوات](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **الشبكات الخاصة.** يدعم Toolbox تكوينات الشبكات الظاهرية للمؤسسات التي
  تحافظ على حركة المرور داخل شبكتها.
- **الرؤية.** نظرًا إلى فهرسة الأدوات مركزيًا، ستحصل أخيرًا على قائمة بما
  هو موجود ومن يستخدمه.

---

## تمارين عملية

1. **إعادة هيكلة الدرس 4.** يضمّن وكيل الدرس 4 أداة Microsoft Learn MCP برمجيًا. وضّح كيف
   ستنقل تلك الأداة إلى `agent-tools` Toolbox وتعيد توجيه `main.py` إلى مستهلك Toolbox
   نقطة النهاية. ما الذي يتغير في `main.py`؟ وما الذي لم يعد موجودًا فيه؟
2. **تصميم ترقية إصدار.** تحتاج إلى إضافة أداة بحث ويب إلى Toolbox مباشر تستخدمه خمسة
   وكلاء. صِف تسلسل الإنشاء ← الاختبار ← الترقية واشرح لماذا لا يحتاج أي من الوكلاء الخمسة
   إلى إعادة النشر.
3. **اختيار هويات المصادقة.** بالنسبة إلى وكيل مستضاف يستدعي أداة MCP قائمة على OAuth عبر
   Toolbox، اذكر الهويات التي تحتاج إلى دور **Foundry User** ولماذا.
4. **موضع ضابط الحماية.** اشرح الفرق بين مرشح المحتوى على مستوى النموذج و
   ضابط الحماية في Toolbox، واذكر حالة تحتاج فيها إلى ضابط الحماية في Toolbox تحديدًا.

---

## ذو صلة: المهارات

يشارك Toolbox **الأدوات** (الأشياء التي يمكن للوكيل استدعاؤها). أما **المهارة** فتشارك **التعليمات** (حزمة ذات إصدار من المعرفة التي يتبعها الوكيل). [الدرس 14](../lesson-14-memory-and-skills/README.md) ((معاينة)) يقارن بين الاثنين ويوضح كيفية إنشاء مهارة وإدارة إصداراتها.

---

## الموارد

- [إنشاء Toolbox واختباره ونشره في Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [كتالوج الأدوات — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — موفر Microsoft Foundry (الأدوات)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [نظرة عامة على ضوابط الحماية](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [بدء استخدام Foundry في VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [بروتوكول سياق النموذج](https://modelcontextprotocol.io/)
- [نظرة عامة على Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [وكلاء المطالبات في Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استخدام موائم Microsoft Copilot مع وكلاء المطالبات ((معاينة))](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [إعلان موائم Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون بموائم Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [قارن بين الوكلاء التصريحيين ووكلاء المحركات المخصصة لـ Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**السابق:** [الدرس 5 — الوكلاء المستضافون للإنتاج](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **التالي:** [الدرس 7 — الوكلاء متعددو الأطراف وA2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->