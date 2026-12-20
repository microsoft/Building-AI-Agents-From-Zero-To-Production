# الدرس 7: تنسيق الوكلاء متعددي الأطراف والتواصل بين الوكلاء (A2A)

بقلم [الدرس 6](../lesson-6-toolbox/README.md) يمكنك إنشاء أدوات خاضعة للحوكمة ووكلاء مستضافين.
لكن الأنظمة الحقيقية نادرًا ما تستخدم **وكيلًا** واحدًا. ومع التوسع، تجمع بين **عدة** وكلاء — بعضهم
تملكهم، وبعضهم تملكه فرق أخرى، وبعضهم يعمل في مؤسسات أخرى تمامًا. يتناول هذا الدرس
كيفية عمل الوكلاء **معًا**.

سبق أن تعرّفت إلى أحد أشكال تصميم الأنظمة متعددة الوكلاء في
[الدرس 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): نمط **تسليم المهام**
حيث يوجّه وكيل الفرز الطلب إلى وكلاء متخصصين **ضمن عملية واحدة**. ينتقل هذا الدرس
مستوى واحدًا إلى الأعلى — إلى **التواصل بين الوكلاء (A2A)**, وهو البروتوكول المفتوح للوكلاء الذين يعملون بوصفهم
**خدمات مترابطة عبر الشبكة** ويتواصلون مع بعضهم عبر حدود العمليات والفرق والمؤسسات.

## أهداف التعلّم

بنهاية هذا الدرس، ستكون قادرًا على:

- شرح الفرق بين **تنسيق الوكلاء داخل العملية** (وتدفقات عمل/تسليم المهام) و
  **التواصل بين الوكلاء (A2A)** واختيار النهج المناسب.
- وصف اللبنات الأساسية لـ A2A: **بطاقة الوكيل**, **والمهارات**, **والمهام**, و **الاكتشاف**.
- **إتاحة** وكيل Microsoft Agent Framework بوصفه خدمة A2A باستخدام `A2AExecutor`.
- **استهلاك** وكيل بعيد بوصفه نظيرًا متصلًا بالشبكة باستخدام `A2AAgent`.
- تطبيق الاعتبارات المؤسسية على A2A: **الأمان والهوية والحوكمة وقابلية الملاحظة والتكلفة**.

---

## المتطلبات الأساسية

1. إكمال [الدرس 2](../lesson-2-agent-development/README.md) (تطوير الوكلاء وتنسيقهم).
2. بالنسبة إلى **الخادم**, يلزم **مشروع Microsoft Foundry** مع عملية نشر `gpt-5-codex` ومصادقة Azure CLI باستخدام
   **Azure CLI** تمت المصادقة باستخدام `az login`. لا يحتاج العميل المحلي إلى بيانات اعتماد Azure.
3. **Python 3.12+** مع تثبيت تبعيات الدورة التدريبية (`python -m pip install -r requirements.txt`
   من جذر المستودع). إن `agent-framework-a2a` **المهايئ** في مرحلة ما قبل الإصدار؛ ويستخدم المثال
   مجموعة تطوير البرامج A2A Python SDK بإصدار 1.x مع الإضافة `http-server` وUvicorn لتقديم خدمة HTTP.
4. اضبط `FOUNDRY_PROJECT_ENDPOINT` في الجذر `.env`. إذا كان لعملية نشر الترميز اسم مخصص، فاضبط
   على ذلك الاسم؛ والاسم الافتراضي هو `FOUNDRY_CODING_MODEL` — `gpt-5-codex`.

---

## 1. طريقتان لعمل الوكلاء معًا

لا يوجد نمط واحد يناسب جميع الأنظمة متعددة الوكلاء. اختر النمط الذي يناسب **الحد الفاصل**:

| النمط | مكان تشغيل الوكلاء | كيفية اتصالهم | يُستخدم عندما |
|---------|------------------|------------------|----------|
| **تسليم المهام / تدفق العمل** (الدرس 2) | عملية واحدة وقاعدة شيفرة واحدة | رسم بياني في الذاكرة (`HandoffBuilder`, `WorkflowBuilder`) | تملك جميع الوكلاء وتنشرهم معًا. |
| **التواصل بين الوكلاء (A2A)** (هذا الدرس) | خدمات منفصلة ودورات حياة منفصلة | بروتوكول **A2A المفتوح** عبر HTTP، مع اكتشافها من خلال **بطاقات الوكلاء** | يملك الوكلاء فرق مختلفة/أو مؤسسات مختلفة، أو يتوسعون بشكل مستقل، أو كُتبوا باستخدام أطر عمل مختلفة. |

يتعلق تسليم المهام بـ **التوجيه داخل تطبيق**. أما A2A فيتعلق **بتركيب الوكلاء بوصفهم
خدمات مستقلة** — أي ما يعادل انتقال الوكلاء من استدعاءات الدوال إلى الخدمات المصغّرة.

يندرج تنسيق الوكلاء المخصص متعدد الأطراف ونظراء A2A المتصلون بالشبكة الذين تنشئهم هنا ضمن مسار
**الوكيل المستضاف** في Foundry؛ كما تدعم وكلاء Microsoft 365 Copilot **المخصصة بمحرك** أيضًا
سيناريوهات التواصل بين الوكلاء.
يمكن لبيئة Microsoft Copilot **(التجريبية)** في Foundry تفويض المهام إلى وكلاء فرعيين مضمنين، لكن
ذلك لا يشكل الحد الفاصل نفسه الموجود بين نظراء A2A المنشورين بشكل مستقل والمتصلين عبر الشبكة.
إن أداة A2A المُدارة من [Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
طريقة منفصلة **لاستدعاء** الوكلاء البعيدين: `a2a` الإصدار 1.0 من البروتوكول متاح عمومًا؛ أما
`a2a_preview` الإصدار 0.3 من البروتوكول فما زال تجريبيًا. هنا تشغّل **الخادم والعميل بنفسك**;
ولا ينشر المثال أيًا منهما.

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

> **إنها تتكامل.** يمكن لمنسّق تنشئه باستخدام `HandoffBuilder` أن يضم **وكلاء A2A بعيدين**
> كمشاركين — مع توجيه يجري داخل العملية إلى خدمات يمكنها العمل في أي مكان.

---

## 2. اللبنات الأساسية لـ A2A

إن A2A **بروتوكول مفتوح** (وليس خاصًا بـ Microsoft)، لذا يمكن أن يستهلك وكيل Microsoft
Agent Framework أو LangGraph أو شيفرة مخصصة أو مجموعة تقنيات شركة أخرى. وهناك أربعة مفاهيم مهمة:

- **بطاقة الوكيل** — مستند JSON صغير يُنشر على
  `/.well-known/agent-card.json`، ويعرض **اسم الوكيل ووصفه وعنوان URL والإصدار،
  ومهاراته وإمكاناته**. وهكذا يستطيع العميل **اكتشاف** ما يمكن للوكيل البعيد فعله.
- **المهارات** — الإجراءات المُعلنة التي يستطيع الوكيل تنفيذها (`id`, `name`, `description`, `tags`,
  `examples`). ويستخدمها العملاء (والنماذج) لتحديد ما إذا كان استدعاء الوكيل مناسبًا.
- **المهام** — يمكن للخدمة إرجاع رسالة مباشرة أو تتبّع طلب بوصفه **مهمة** (مُرسلة ←
  قيد التنفيذ ← مكتملة/أو فاشلة). يتتبّع هذا الخادم المهام في الذاكرة وينشر
  النص المتدفق بصفته **أثرًا**: وهو الناتج الذي يقرأه العميل من المهمة المكتملة.
- **الاكتشاف** — إذا زُوّد العميل بعنوان URL فقط، فإنه يجلب بطاقة الوكيل ويعرف كيفية استدعاء الوكيل.

---

## 3. إتاحة وكيل كخدمة A2A — `a2a_server.py`

يلتف جانب **الإنشاء/والتقديم** حول المساعد البرمجي `A2AExecutor`. في
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` ينفّذ أمران. أولًا، تعلن بطاقة وكيله
عن `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: فيتعرّف العميل
على مكان إرسال الرسالة وكيفية ترميزها. ثانيًا، يضيف الخادم مسارين:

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

لاحظ أن شيفرة الوكيل **لم تتغير** — `A2AExecutor` ، إذ يكيّف الموجود لديك مع البروتوكول.
يحافظ `FoundryTextExecutor` في المثال على تفصيل واحد من تدفق Responses: إذ تستبدل اللقطة النهائية
للنص **الأجزاء** المتدفقة بدلًا من إضافة الإجابة مرة أخرى.
وتتيح بطاقة الوكيل **اكتشافه** لأي عميل A2A.

---

## 4. استهلاك وكيل بعيد — `a2a_client.py`

يتصل جانب **الاستهلاك** بوكيل بعيد **عبر عنوان URL**, ، ويجلب بطاقة وكيله، ثم يستدعيه
تمامًا كما يستدعي وكيلًا محليًا. راجع [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

هنا `url` عنوان URL الأساسي للخادم الموثوق. إن تمرير `url` فقط `A2AAgent` سيؤدي إلى إنشاء
بطاقة مبسطة بدلًا من جلب البطاقة المنشورة.

وهذا هو جوهر A2A: فمن جهة المستدعي، يتصرف الوكيل البعيد مثل أي
`agent_framework` وكيل آخر، لذا يمكنك إضافته إلى تدفق عمل أو تسليم المهمة إليه — رغم أنه يعمل
في عملية مختلفة وعلى جهاز مختلف وتملكه جهة مختلفة.

### شغّله من البداية إلى النهاية

نفّذ هذه الأوامر من **جذر المستودع**, باستخدام بيئة الدورة التدريبية في نافذتي الطرفية.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

سترى استجابة المساعد البرمجي تصل عبر بروتوكول A2A. افتح
`http://localhost:9000/.well-known/agent-card.json` في متصفح للاطلاع على بطاقة الوكيل المنشورة.
إذا كان المنفذ 9000 مشغولًا، فغيّر كلًا من `A2A_PORT` و `A2A_SERVER_URL` في `.env`. اترك `A2A_HOST`
على واجهة loopback: فالعرض التوضيحي لا يتضمن **أي مصادقة**. أوقف الخادم باستخدام Ctrl+C.

**من دون Azure:** شغّل `python -m unittest discover -s tests -p test_toolbox_a2a.py`. يبدأ اختبار A2A
خادمًا على منفذ loopback متاح، ويكتشف بطاقة الوكيل، ويرسل طلب
JSON-RPC حقيقيًا عبر `A2AAgent`. ولا يستبدل سوى الوكيل المعتمد على النموذج بوكيل حتمي.

---

## 5. اعتبارات المؤسسات

يؤدي تحويل الوكلاء إلى خدمات متصلة بالشبكة إلى ظهور الاعتبارات نفسها الموجودة في أي نظام موزع —
إضافةً إلى بعض الاعتبارات الخاصة بالذكاء الاصطناعي:

- **الهوية والمصادقة.** يصف الحقلان في بطاقة الوكيل `security_schemes` و `security_requirements`
  **المصادقة،**, لكنّهما لا يفرضانها. قبل النشر، افرض المصادقة و
  تحقق من صلاحية كل مستدعٍ للوصول إلى معرّفات المهام والسياق. يمكن للعملاء إرفاق بيانات الاعتماد باستخدام
  `auth_interceptor`؛ واستخدم HTTPS وعناوين URL موثوقة للوكلاء عند الاتصال عبر الشبكة.
- **الحوكمة.** اجمع A2A مع [مجموعة أدوات الدرس 6](../lesson-6-toolbox/README.md): إذ يمكن نشر وكيل بعيد بوصفه
  أداة A2A **داخل مجموعة أدوات خاضعة للحوكمة، بحيث تُطبّق مركزيًا سياسات التحكم بالوصول المستند إلى الدور (RBAC) وحقن بيانات الاعتماد،** والضوابط الوقائية.
  —
- **قابلية الملاحظة.** يعبر الطلب الآن حدود العمليات، لذا مرّر بيانات التتبّع عبر الاستدعاء.
  فعّل [قابلية الملاحظة في Foundry / وOpenTelemetry](../lesson-3-agent-evals/README.md) على **كلٍ من** المنسّق
  وكل وكيل بعيد، لتحصل على تتبّع واحد من البداية إلى النهاية.
- **تعيين الإصدارات.** تتضمن بطاقة الوكيل `version`إصدارًا. تعامل معها كواجهة API: فالتغييرات الإضافية آمنة؛ أما
  تغيير عقد إحدى المهارات على نحو غير متوافق فيتطلب إصدارًا جديدًا وفترة انتقال للمستهلكين.
- **الموثوقية.** قد تتعطل الوكلاء البعيدة بشكل مستقل. اضبط مهلات زمنية (`A2AAgent(timeout=...)`) وتعامل
  مع حالات التعطل الجزئي. `InMemoryTaskStore` وتفقد المهام عند إعادة التشغيل؛ لذا تحتاج النسخ المتماثلة في بيئة الإنتاج إلى
  مخزن مشترك ودائم مع التحقق من الملكية.
- **التكلفة.** قد يجري الوكيل البعيد صفرًا أو استدعاءً واحدًا أو عدة استدعاءات للنموذج. ويمكن لتوزيع الطلبات أن يضاعف إنفاق
  الرموز؛ لذا يُفضّل توجيه الطلب إلى **وكيل** مناسب بدلًا من بثّه إلى عدة وكلاء.

للاطلاع على وكيل ينبغي تشغيله لاحقًا وفق جدول أو حدث بدلًا من استدعاء نظير فورًا، راجع
[الدرس 10: الإجراءات الروتينية](../lesson-10-routines/README.md) (معاينة).

---

## تمارين تطبيقية

1. **أضف خدمة ثانية.** انسخ `a2a_server.py` لإتاحة وكيل **البحث عن الموظفين** على المنفذ
   9001 مع بطاقة وكيل ومهارات خاصة به. شغّل الخدمتين واجعل عميلًا يستدعي كلًا منهما.
2. **نسّق بين نظراء بعيدين.** أنشئ `HandoffBuilder` (موجّهًا عاديًا أو بسيطًا) يكون المشاركون فيه
   اثنين من `A2AAgent`العناصر التي تشير إلى خدمتيك. وجّه الاستعلام إلى الوكيل المناسب.
3. **أمّنه.** أضف `auth_interceptor` إلى العميل واشترط رمز Bearer على الخادم.
   ما الذي يتعطل إذا كان الرمز مفقودًا؟ وأين ستخزّن الرمز في بيئة الإنتاج؟
4. **تسليم المهام مقابل A2A.** اكتب فقرتين قصيرتين: متى تُبقي على تسليم المهام داخل العملية من
   الدرس 2، ومتى يكون تعقيد A2A الإضافي مبررًا؟ قدّم مثالًا واقعيًا لكل حالة.

---

## المراجع

- [استضافة وكلاء A2A ذاتيًا — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [إمكانات تدفقات العمل وتنسيق الوكلاء متعددي الأطراف — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [مواصفات بروتوكول A2A](https://a2a-protocol.org/)
- [مجموعة تطوير البرامج A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [الاتصال بنقطة نهاية A2A من Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [نظرة عامة على Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [وكلاء المطالبات في Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [استخدام بيئة Microsoft Copilot مع وكلاء المطالبات (تجريبي)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [إعلان بيئة Microsoft Copilot ومرونة الوكلاء المستضافين](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [الوكلاء المدعومون ببيئة Microsoft Copilot في Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [مقارنة الوكلاء التصريحيين والوكلاء المخصصين بمحرك في Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [تكامل Microsoft Agent Framework مع Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [الاتصال بوكلاء A2A البعيدين باستخدام Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**السابق:** [الدرس 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->