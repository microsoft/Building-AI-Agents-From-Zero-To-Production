# الدرس 7: تنسيق الوكلاء المتعددين والتواصل بين الوكلاء (A2A)

بواسطة [الدرس 6](../lesson-6-toolbox/README.md) يمكنك إنشاء أدوات محكومة ووكلاء مستضافين.
لكن الأنظمة الحقيقية نادرًا ما تستخدم **وكيلًا** . ومع التوسع، تؤلف **عدة** وكلاء — بعضهم
تملكه أنت، وبعضهم تملكه فرق أخرى، وبعضهم يعمل في مؤسسات أخرى تمامًا. يتناول هذا الدرس
كيفية عمل الوكلاء **معًا**.

لقد تعرفت بالفعل على أحد أشكال تصميم الوكلاء المتعددين في
[الدرس 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): نمط **التسليم**
حيث يوجّه وكيل الفرز الطلب إلى وكلاء متخصصين **داخل عملية واحدة**. يتناول هذا الدرس الأمر
مستوى أعلى — إلى **التواصل بين الوكلاء (A2A)**, وهو البروتوكول المفتوح للوكلاء الذين يعملون بوصفهم
**خدمات شبكية** ويتواصلون فيما بينهم عبر حدود العمليات والفرق والمؤسسات.

## أهداف التعلم

بنهاية هذا الدرس، ستكون قادرًا على:

- شرح الفرق بين **التنسيق داخل العملية** (التسليم/سير العمل) و
  **التواصل بين الوكلاء (A2A)** واختيار الأنسب.
- وصف اللبنات الأساسية لـ A2A: **بطاقة الوكيل**, **المهارات**, **المهام**, و **الاكتشاف**.
- **إتاحة** وكيل Microsoft Agent Framework بوصفه خدمة A2A باستخدام `A2AExecutor`.
- **استخدام** وكيل بعيد بوصفه نظيرًا شبكيًا باستخدام `A2AAgent`.
- تطبيق اعتبارات المؤسسات على A2A: **الأمان والهوية والحوكمة وقابلية الملاحظة والتكلفة**.

---

## المتطلبات السابقة

1. أكملت [الدرس 2](../lesson-2-agent-development/README.md) (تطوير الوكلاء وتنسيقهم).
2. مشروع **Microsoft Foundry** مع نشر نموذج حالي (على سبيل المثال `gpt-5.1`، و
   `gpt-5-codex` لعينة البرمجة). تجنب GPT-4o المتقاعد / GPT-4.1.
3. **Azure CLI** تمت المصادقة عليه: `az login`.
4. **Python 3.12+** مع تثبيت تبعيات الدورة (`pip install -r ../requirements.txt`).
   يضيف الدرس 7 الإصدار التجريبي `agent-framework-a2a`, `a2a-sdk`، و `uvicorn` الحزم.
5. `FOUNDRY_PROJECT_ENDPOINT` و `FOUNDRY_MODEL` عيّنه في `.env` (راجع ملف README للدورة).

---

## 1. طريقتان لعمل الوكلاء معًا

لا يوجد نمط واحد لـ«الوكلاء المتعددين». اختر النمط الذي يناسب **الحدود**:

| النمط | مكان تشغيل الوكلاء | كيفية اتصالهم | يُستخدم عندما |
|---------|------------------|------------------|----------|
| **التسليم / سير العمل** (الدرس 2) | عملية واحدة وقاعدة تعليمات برمجية واحدة | رسم بياني داخل الذاكرة (`HandoffBuilder`, `WorkflowBuilder`) | أنت تملك جميع الوكلاء وتنشرهم معًا. |
| **التواصل بين الوكلاء (A2A)** (هذا الدرس) | خدمات منفصلة ودورات حياة منفصلة | مفتوح **بروتوكول A2A** عبر HTTP، مع اكتشافهم من خلال **بطاقات الوكلاء** | الوكلاء مملوكون لفرق مختلفة/أو مؤسسات، أو يتوسعون بصورة مستقلة، أو كُتبوا باستخدام أطر عمل مختلفة. |

يتعلق التسليم بـ **التوجيه داخل التطبيق**. أما A2A فيتعلق بـ **تأليف الوكلاء بوصفهم
خدمات مستقلة** — أي ما يعادل انتقال الوكلاء من استدعاءات الدوال إلى الخدمات المصغرة.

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

> **يمكن تركيبهم.** يمكن للمنسق الذي تنشئه باستخدام `HandoffBuilder` أن يضم **وكلاء A2A بعيدين**
> كمشاركين — من التوجيه داخل العملية إلى الخدمات التي يمكن أن تعمل في أي مكان.

---

## 2. اللبنات الأساسية لـ A2A

A2A هو **بروتوكول مفتوح** (وليس خاصًا بـ Microsoft)، لذا يمكن أن يستخدم وكيل A2A كل من Microsoft
Agent Framework أو LangGraph أو التعليمات البرمجية المخصصة أو حزمة تقنيات شركة أخرى. ثمة أربعة مفاهيم مهمة:

- **بطاقة الوكيل** — مستند JSON صغير، يُنشر في
  `/.well-known/agent-card.json`، ويعلن عن **اسم الوكيل ووصفه وعنوان URL والإصدار،
  ومهاراته وقدراته**. وبهذه الطريقة **يكتشف العميل** ما يمكن لوكيل بعيد فعله.
- **المهارات** — الإمكانات المعلنة للوكيل (`id`, `name`, `description`, `tags`,
  `examples`). ويستخدمها العملاء (والنماذج) لتحديد ما إذا كان ينبغي استدعاء الوكيل.
- **المهام** — استدعاء وكيل A2A هو **مهمة** لها دورة حياة (مُرسلة ← قيد التنفيذ ←
  مكتملة/فاشلة). ويتتبع الخادم المهام في **مخزن المهام**; كما يدعم إرسال التحديثات المتدفقة.
- **الاكتشاف** — عندما لا يكون لدى العميل سوى عنوان URL، يجلب بطاقة الوكيل ويعرف كيفية استدعائه.

---

## 3. إتاحة وكيل كخدمة A2A — `a2a_server.py`

يقوم الجانب **Build/serve** بتغليف أي وكيل من Microsoft Agent Framework باستخدام `A2AExecutor` وإتاحته عبر
تطبيق HTTP لـ A2A. راجع [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py). التوصيل الأساسي:

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

لاحظ أن شفرة الوكيل **لم تتغير** — `A2AExecutor` ؛ فهي تكيّف وكيلك الحالي مع البروتوكول.
بطاقة الوكيل هي ما يجعله **قابلًا للاكتشاف** من أي عميل A2A.

---

## 4. استخدام وكيل بعيد — `a2a_client.py`

يتصل جانب **Consume** بوكیل بعيد **عبر عنوان URL**, ويجلب بطاقة الوكيل الخاصة به، ثم يستدعيه
تمامًا كما لو كان وكيلًا محليًا. راجع [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

هذه هي الفكرة الأساسية من A2A: من جهة المستدعي، يتصرف الوكيل البعيد مثل أي
`agent_framework` وكيل، لذا يمكنك إدراجه في سير عمل أو تسليم المهمة إليه — رغم أنه يعمل
في عملية مختلفة وعلى جهاز مختلف، وتملكه فرقة مختلفة.

### تشغيله من البداية إلى النهاية

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

سترى رد مساعد البرمجة يصل عبر بروتوكول A2A. افتح
`http://localhost:9000/.well-known/agent-card.json` في متصفح للاطلاع على بطاقة الوكيل المنشورة.

---

## 5. اعتبارات المؤسسات

يؤدي تحويل الوكلاء إلى خدمات شبكية إلى ظهور الاعتبارات نفسها الموجودة في أي نظام موزع —
إضافةً إلى بعض الاعتبارات الخاصة بالذكاء الاصطناعي:

- **الهوية والمصادقة.** لا تعرض مطلقًا وكيل A2A دون مصادقة. تتضمن بطاقة الوكيل
  `security` / `security_schemes`، و `A2AAgent` يقبل `auth_interceptor` لذا يرفق المستدعون
  بيانات الاعتماد (رموز حامل OAuth ومفاتيح API). استخدم Microsoft Entra ID / والهويات المُدارة لمصادقة
  الخدمات فيما بينها في بيئة الإنتاج؛ وضع الخدمة خلف بوابة.
- **الحوكمة.** ادمج A2A مع [مجموعة أدوات الدرس 6](../lesson-6-toolbox/README.md): يمكن نشر
  وكيل بعيد على هيئة **أداة A2A** داخل مجموعة أدوات محكومة بحيث تنطبق مركزيًا سياسات التحكم في الوصول المستند إلى الأدوار (RBAC) وحقن بيانات الاعتماد،
  وسياسات الضوابط الوقائية.
- **قابلية الملاحظة.** يعبر الطلب الآن حدود العمليات، لذا مرّر بيانات التتبّع عبر الاستدعاء.
  فعّل [قابلية الملاحظة في Foundry / وOpenTelemetry](../lesson-3-agent-evals/README.md) على **كلٍ** من
  المنسق وكل وكيل بعيد لتحصل على تتبّع شامل واحد.
- **تعيين الإصدارات.** تتضمن بطاقة الوكيل `version`. تعامل معها كواجهة API: التغييرات الإضافية آمنة؛ أما كسر عقد إحدى المهارات فيتطلب إصدارًا جديدًا وفترة ترحيل للمستهلكين.
  الموثوقية
- **الوكلاء البعيدة تفشل بصورة مستقلة. عيّن مهلات زمنية.** ، وتعامل مع (`A2AAgent(timeout=...)`)الإخفاق الجزئي، ولا تدع نظيرًا بطيئًا واحدًا يعطل التنسيق بأكمله.
  التكلفة
- **كل استدعاء لوكيل بعيد هو استدعاء مستقل للنموذج. يؤدي التوزيع على عدة وجهات إلى مضاعفة الإنفاق على الرموز —.** ضع ميزانية لذلك، وفضّل توجيه الطلب إلى
  وكيل **أفضل بدلًا من بث الطلب إلى كثيرين.** تمارين عملية

---

## إضافة خدمة ثانية

1. **انسخ.** لإتاحة وكيل `a2a_server.py` employee-search **على المنفذ** 9001 مع بطاقة وكيل ومهارات خاصة به. شغّل كليهما، واجعل عميلًا يستدعي كلًا منهما.
   تنسيق الأقران البعيدين
2. **أنشئ.** موجّهًا صغيرًا `HandoffBuilder` (أو موجّهًا عاديًا) يكون المشاركون فيه
   اثنين من `A2AAgent`يشيران إلى خدمتيك. وجّه استعلامًا إلى الوكيل المناسب.
3. **تأمينه.** أضف `auth_interceptor` إلى العميل واشترط رمز حامل على الخادم.
   ماذا يحدث إذا كان الرمز مفقودًا؟ وأين ستخزّن الرمز في بيئة الإنتاج؟
4. **التسليم مقابل A2A.** اكتب فقرتين قصيرتين: متى ستحتفظ بنمط الدرس 2 داخل العملية،
   أي التسليم، ومتى تبرر تعقيدات A2A الإضافية؟ أعط مثالًا محددًا لكل حالة.

---

## الموارد

- [التواصل بين الوكلاء (A2A) — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [تنسيق الوكلاء المتعددين — Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [مواصفات بروتوكول A2A](https://a2a-protocol.org/)
- [حزمة تطوير Python لـ A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [خدمة Foundry Agent — أنماط الوكلاء المتعددين](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**السابق:** [الدرس 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**تنويه**:
تمت ترجمة هذا المستند باستخدام خدمة الترجمة بالذكاء الاصطناعي [Co-op Translator](https://github.com/Azure/co-op-translator). بينما نسعى للدقة، يرجى العلم أن الترجمات الآلية قد تحتوي على أخطاء أو عدم دقة. يجب اعتبار المستند الأصلي بلغته الأصلية المصدر الرسمي والمعتمد. للمعلومات الهامة، يُنصح بالاستعانة بترجمة بشرية محترفة. نحن غير مسؤولين عن أي سوء فهم أو تفسير ناتج عن استخدام هذه الترجمة.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->