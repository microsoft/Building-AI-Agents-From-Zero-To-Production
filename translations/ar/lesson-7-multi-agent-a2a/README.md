# الدرس 7: تنسيق عمل الوكلاء المتعددين والتواصل بين الوكلاء (A2A)

بقلم [الدرس 6](../lesson-6-toolbox/README.md) يمكنك إنشاء أدوات محكومة ووكلاء مستضافين.
لكن الأنظمة الحقيقية نادرًا ما تستخدم **وكيلًا** واحدًا. ومع التوسع، تنسّق عمل **عدة** وكلاء — بعضهم
تملكه، وبعضهم تملكه فرق أخرى، وبعضهم يعمل في مؤسسات أخرى بالكامل. يتناول هذا الدرس
كيفية عمل الوكلاء **معًا**.

سبق أن تعرّفت على أحد أشكال تصميم الأنظمة متعددة الوكلاء في
[الدرس 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): نمط **تسليم المهمة**
حيث يوجّه وكيل الفرز الطلب إلى وكلاء متخصصين **داخل عملية واحدة**. يتناول هذا الدرس مستوى
أعلى — التواصل **بين الوكلاء (A2A)**, وهو البروتوكول المفتوح للوكلاء الذين يعملون كـ
**خدمات متصلة بالشبكة** ويتواصلون بعضهم مع بعض عبر حدود العمليات والفرق والمؤسسات.

## أهداف التعلّم

بنهاية هذا الدرس، ستكون قادرًا على:

- شرح الفرق بين **تنسيق العمل داخل العملية** (وسير عمل/تسليم المهام) و
  **التواصل بين الوكلاء (A2A)** واختيار النهج المناسب.
- وصف المكوّنات الأساسية لـ A2A: **بطاقة الوكيل**, **والمهارات**, **والمهام**, و **الاكتشاف**.
- **إتاحة** وكيل من Microsoft Agent Framework كخدمة A2A باستخدام `A2AExecutor`.
- **استهلاك** وكيل بعيد باعتباره نظيرًا متصلًا بالشبكة باستخدام `A2AAgent`.
- تطبيق اعتبارات المؤسسات على A2A، ومنها: **الأمان والهوية والحوكمة وقابلية الملاحظة والتكلفة**.

---

## المتطلبات الأساسية

1. إكمال [الدرس 2](../lesson-2-agent-development/README.md) (تطوير الوكلاء وتنسيق عملهم).
2. بالنسبة إلى **الخادم**, — **مشروع في Microsoft Foundry** مع `gpt-5-codex` عملية نشر، و
   **Azure CLI** تمت المصادقة عليه باستخدام `az login`. لا يحتاج العميل المحلي إلى بيانات اعتماد Azure.
3. **Python 3.12+** مع تثبيت تبعيات الدورة (`python -m pip install -r requirements.txt`
   من جذر المستودع). إن `agent-framework-a2a` **المحوّل** إصدار أولي؛ ويستخدم المثال
   حزمة تطوير A2A Python SDK من الإصدار 1.x مع الإضافة الإضافية `http-server` وخادم Uvicorn لتقديم HTTP.
4. عيّن `FOUNDRY_PROJECT_ENDPOINT` في المجلد الجذر `.env`. إذا كان لنشر نموذجك البرمجي اسم مخصص، فعيّن
   إلى ذلك الاسم؛ الاسم الافتراضي هو `FOUNDRY_CODING_MODEL` ١. طريقتان لعمل الوكلاء معًا `gpt-5-codex`.

---

## اختر النمط الذي يناسب

لا يوجد نمط واحد يناسب جميع حالات «الأنظمة متعددة الوكلاء». اختر النمط الذي يتوافق مع **حدودك**:

| النمط | مكان تشغيل الوكلاء | كيفية اتصالهم | يُستخدم عندما |
|---------|------------------|------------------|----------|
| **تسليم المهمة / سير العمل** (الدرس 2) | عملية واحدة وقاعدة برمجية واحدة | مخطط في الذاكرة (`HandoffBuilder`, `WorkflowBuilder`) | أنت تملك جميع الوكلاء وتنشرهم معًا. |
| **التواصل بين الوكلاء (A2A)** (هذا الدرس) | خدمات منفصلة ودورات حياة منفصلة | مفتوح **بروتوكول A2A** عبر HTTP، مع اكتشاف الوكلاء من خلال **بطاقات الوكلاء** | الوكلاء مملوكون لفرق/أو مؤسسات مختلفة، أو يتوسّعون بشكل مستقل، أو كُتبوا باستخدام أطر عمل مختلفة. |

يتعلق تسليم المهمة بـ **التوجيه داخل تطبيق**. أما A2A فيتعلق بـ **تكوين الوكلاء على هيئة
خدمات مستقلة** — أي ما يعادل انتقال الوكلاء من استدعاء الدوال إلى الخدمات المصغّرة.

يتوافق تنسيق العمل المخصص متعدد الوكلاء ونظراء A2A المتصلون بالشبكة الذين تنشئهم هنا مع مسار
**الوكيل المستضاف** في Foundry؛ كما تدعم **وكلاء المحركات المخصصة** في Microsoft 365 Copilot
سيناريوهات التواصل بين الوكلاء.
يمكن لإطار عمل Microsoft Copilot **(في المعاينة)** في Foundry تفويض المهام إلى وكلاء فرعيين مضمّنين، لكن
ذلك لا يمثّل الحدود نفسها التي تفصل بين نظراء A2A المستقلين والمنشورين على الشبكة.
أداة A2A المُدارة من Foundry، وهي [أداة A2A المُدارة](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
طريقة منفصلة لـ **استدعاء** الوكلاء البعيدين: `a2a` متاح عمومًا للإصدار 1.0 من البروتوكول؛ أما
`a2a_preview` الإصدار 0.3 من البروتوكول فما يزال في المعاينة. هنا تشغّل **الخادم والعميل بنفسك**;
ولا تنشرهما عيّنة هذا الدرس.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **إنها تتكامل.** يمكن لمنسّق العمل الذي تنشئه باستخدام `HandoffBuilder` أن يضم **وكلاء A2A بعيدين**
> كمشاركين — إذ يوجّه الطلبات من داخل العملية إلى خدمات يمكنها العمل في أي مكان.

---

## 2. المكوّنات الأساسية لـ A2A

إن A2A **بروتوكول مفتوح** (وليس خاصًا بـ Microsoft)، لذا يمكن أن يستهلكه Microsoft
Agent Framework أو LangGraph أو التعليمات البرمجية المخصصة أو مجموعة تقنيات شركة أخرى. ثمة أربعة مفاهيم مهمة:

- **بطاقة الوكيل** — مستند JSON صغير يُنشر في
  `/.well-known/agent-card.json`، ويعرض **اسم الوكيل ووصفه وعنوان URL والإصدار،
  ومهاراته وإمكاناته**. وهذه هي الطريقة التي **يكتشف بها العميل** ما يستطيع الوكيل البعيد فعله.
- **المهارات** — الأمور التي يُعلن الوكيل قدرته على تنفيذها (`id`, `name`, `description`, `tags`,
  `examples`). ويستخدمها (العملاء والنماذج) لتحديد ما إذا كانوا سيستدعونه.
- **المهام** — يمكن للخدمة إرجاع رسالة مباشرة أو تتبّع طلب باعتباره **مهمة** (تنتقل من مُرسلة إلى
  قيد التنفيذ ثم مكتملة/أو فاشلة). يتتبّع هذا الخادم المهام في الذاكرة وينشر
  النص المتدفق من الوكيل كـ **عنصر**: يقرأ العميل المخرجات منه بعد اكتمال المهمة.
- **الاكتشاف** — يجلب العميل، إذا لم يكن لديه سوى عنوان URL، بطاقة الوكيل ويعرف كيفية استدعائه.

---

## 3. إتاحة وكيل كخدمة A2A — `a2a_server.py`

يلتف الجانب الخاص بـ **البناء/والتقديم** حول المساعد البرمجي باستخدام `A2AExecutor`. في
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` يقوم بشيئين. أولًا، تعلن بطاقة الوكيل
عن `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: فيتعلّم العميل أين يرسل الرسالة وكيف يرمّزها. ثانيًا، يضيف الخادم مسارين:
لاحظ أن التعليمات البرمجية للوكيل

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

لم تتغير **؛ فالمحوّل يكيّف وكيلك الحالي ليتوافق مع البروتوكول.** — `A2AExecutor` تحافظ
عيّنة هذا الدرس `FoundryTextExecutor` على تفصيل واحد من تدفق Responses: إذ تحلّ اللقطة النهائية للنص
النصي النهائي **محلّ** أجزاء النص المتدفقة، بدلًا من إضافة الإجابة مرة ثانية.
بطاقة الوكيل هي ما يجعل الوكيل **قابلًا للاكتشاف** من قِبل أي عميل A2A.

---

## 4. استهلاك وكيل بعيد — `a2a_client.py`

يتصل جانب **الاستهلاك** بوكيل بعيد **عن طريق عنوان URL**, ويجلب بطاقة الوكيل ويستدعيه
تمامًا كما لو كان وكيلًا محليًا. راجع [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

هنا `url` عنوان URL الأساسي للخادم الموثوق. أما تمرير `url` فقط إلى `A2AAgent` فسيؤدي إلى إنشاء
بطاقة بسيطة بدلًا من جلب البطاقة المنشورة.

هذه هي الفكرة كلها وراء A2A: من جهة المستدعي، يتصرف الوكيل البعيد مثل أي
`agent_framework` وكيل آخر، لذا يمكنك إدراجه في سير عمل أو تسليم المهمة إليه — رغم أنه يعمل
في عملية مختلفة وعلى جهاز مختلف، وتملكه جهة مختلفة.

### شغّله من البداية إلى النهاية

نفّذ هذه الأوامر من **جذر المستودع**, باستخدام بيئة الدورة في كلا الطرفين.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

سترى استجابة المساعد البرمجي تصل عبر بروتوكول A2A. افتح
`http://localhost:9000/.well-known/agent-card.json` في متصفح للاطلاع على بطاقة الوكيل المنشورة.
إذا كان المنفذ 9000 مشغولًا، فغيّر كلاً من `A2A_PORT` و `A2A_SERVER_URL` في `.env`. أبقِ `A2A_HOST`
على عنوان loopback: فالعرض التوضيحي **لا يتضمن مصادقة**. أوقف الخادم باستخدام Ctrl+C.

**من دون Azure:** شغّل `python -m unittest discover -s tests -p test_toolbox_a2a.py`. يبدأ اختبار A2A
خادمًا على منفذ loopback متاح، ويكتشف بطاقة الوكيل، ويرسل طلبًا فعليًا من نوع
JSON-RPC عبر `A2AAgent`. ولا يستبدل سوى الوكيل المعتمد على النموذج بوكيل حتمي.

---

## 5. اعتبارات المؤسسات

يؤدي تحويل الوكلاء إلى خدمات متصلة بالشبكة إلى ظهور الاعتبارات نفسها الموجودة في أي نظام موزّع —
إضافة إلى بعض الاعتبارات الخاصة بالذكاء الاصطناعي:

- **الهوية والمصادقة.** حقلا بطاقة الوكيل `security_schemes` و `security_requirements`
  **يصفان**, المصادقة لكنهما لا يفرضانها. قبل النشر، افرض المصادقة و
  خوّل كل مستدعٍ لتنفيذ المهام واستخدام معرّفات السياق. يمكن للعملاء إرفاق بيانات الاعتماد باستخدام
  `auth_interceptor`؛ واستخدم HTTPS وعناوين URL موثوقة للوكلاء عند اتصالهم بالشبكة.
- **الحوكمة.** ادمج A2A مع [مجموعة أدوات الدرس 6](../lesson-6-toolbox/README.md): إذ يمكن نشر وكيل بعيد باعتباره
  أداة A2A **داخل مجموعة أدوات محكومة، بحيث تنطبق مركزيًا سياسات التحكم في الوصول المستند إلى الأدوار (RBAC) وحقن بيانات الاعتماد** و
  سياسات الحواجز الوقائية.
- **قابلية الملاحظة.** يعبر الطلب الآن حدود العمليات، لذا انقل بيانات التتبّع عبر الاستدعاء.
  فعّل [قابلية الملاحظة في Foundry / وOpenTelemetry](../lesson-3-agent-evals/README.md) على **كلٍّ من** منسّق العمل
  وكل وكيل بعيد للحصول على تتبّع واحد من البداية إلى النهاية.
- **تعيين الإصدارات.** تتضمن بطاقة الوكيل حقلًا للإصدار `version`. تعامل معها كواجهة API: التغييرات الإضافية آمنة؛ أما
  كسر عقد إحدى المهارات فيتطلب إصدارًا جديدًا وفترة انتقال للمستهلكين.
- **الموثوقية.** قد تتعطل الوكلاء البعيدة بشكل مستقل. حدّد مهلات زمنية (`A2AAgent(timeout=...)`) و
  تعامل مع حالات الفشل الجزئي. `InMemoryTaskStore` يفقد المهام عند إعادة التشغيل؛ وتحتاج النسخ المتماثلة في بيئة الإنتاج إلى
  مخزن مشترك ودائم مع فحوصات الملكية.
- **التكلفة.** قد يجري الوكيل البعيد صفرًا أو استدعاءً واحدًا أو عدة استدعاءات للنموذج. وقد يؤدي التوزيع على عدة وجهات إلى مضاعفة إنفاق
  الرموز؛ لذا يُفضّل توجيه الطلب إلى **وكيل واحد** مناسب بدلًا من بثه إلى عدد كبير من الوكلاء.

للاطلاع على وكيل ينبغي تشغيله لاحقًا وفق جدول زمني أو حدث، بدلًا من استدعاء نظير على الفور، راجع
[الدرس 10: الإجراءات الروتينية](../lesson-10-routines/README.md) (معاينة).

---

## تمارين تطبيقية

1. **إضافة خدمة ثانية.** انسخ `a2a_server.py` لإتاحة **وكيل البحث عن الموظفين** على المنفذ
   9001 مع بطاقة وكيل ومهارات خاصة به. شغّل الخدمتين واجعل العميل يستدعي كلًّا منهما.
2. **تنسيق عمل النظراء البعيدين.** أنشئ `HandoffBuilder` (موجّهًا بسيطًا) أو موجّهًا عاديًا
   يضم مشاركوه `A2AAgent`وكيلي A2A يشيران إلى خدمتيك. وجّه الاستعلام إلى الوكيل المناسب.
3. **تأمينه.** أضف `auth_interceptor` إلى العميل، واشترط رمز حامل على الخادم.
   ما الذي يتعطل إذا كان الرمز مفقودًا؟ وأين ستخزّن الرمز في بيئة الإنتاج؟
4. **تسليم المهمة أم A2A؟.** اكتب فقرتين قصيرتين: متى ستُبقي على تسليم المهام داخل العملية من
   الدرس 2، ومتى يكون تعقيد A2A الإضافي مبررًا؟ قدّم مثالًا ملموسًا لكل حالة.

---

## الموارد

- [استضافة وكلاء A2A ذاتيًا — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [إمكانات سير العمل وتنسيق عمل الوكلاء المتعددين — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [مواصفات بروتوكول A2A](https://a2a-protocol.org/)
- [حزمة تطوير A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [الاتصال بنقطة نهاية A2A من Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [نظرة عامة على Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [وكلاء المطالبات في Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استخدام إطار عمل Microsoft Copilot مع وكلاء المطالبات (معاينة)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [إعلان إطار عمل Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون بإطار عمل Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقارنة الوكلاء التصريحيين ووكلاء المحركات المخصصة في Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [الاتصال بوكلاء A2A البعيدين باستخدام Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**السابق:** [الدرس 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->