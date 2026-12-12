# سبق 7: ملٹی ایجنٹ آرکیسٹریشن اور ایجنٹ-سے-ایجنٹ (A2A)

از [سبق 6](../lesson-6-toolbox/README.md) آپ گورننس کے تحت ٹولز اور ہوسٹڈ ایجنٹس بنا سکتے ہیں۔
لیکن حقیقی نظام شاذونادر ہی **ایک** ایجنٹ استعمال کرتے ہیں۔ جیسے جیسے آپ کا نظام پھیلتا ہے، آپ **کئی** ایجنٹس کو جوڑتے ہیں — کچھ آپ کی ملکیت ہوتے ہیں، کچھ دوسری ٹیموں کی، اور کچھ مکمل طور پر دوسری تنظیموں میں چل رہے ہوتے ہیں۔ یہ سبق اس بارے میں ہے
کہ ایجنٹس کیسے کام کرتے ہیں
مل کر **آپ پہلے ہی**.

سبق 2 کے
[میں ملٹی ایجنٹ ڈیزائن کی ایک شکل دیکھ چکے ہیں: `agent-orchestration.py`](../lesson-2-agent-development/README.md)کا **ہینڈ آف**
پیٹرن، جس میں ٹرائیج ایجنٹ ایک ہی عمل کے اندر ماہر ایجنٹس کو کام سونپتا ہے **یہ سبق ایک قدم آگے بڑھتا ہے —**. Agent-to-Agent
A2A **ایسے ایجنٹس کے لیے کھلا پروٹوکول جو خودمختار (نیٹ ورک سے منسلک سروسز)**, کے طور پر چلتے ہیں اور عمل، ٹیم اور تنظیمی حدود کے پار ایک دوسرے کو کال کرتے ہیں۔
**سیکھنے کے مقاصد** اس سبق کے اختتام تک آپ یہ کر سکیں گے:

## عمل کے اندر آرکیسٹریشن اور

کے درمیان فرق بیان کرنا

- ہینڈ آف **ورک فلو** (اور/Agent-to-Agent) A2A
  **مواصلات، اور مناسب طریقہ منتخب کرنا۔ (A2A کے بنیادی اجزا بیان کرنا:)** Agent Card
- مہارتیں **ٹاسکس**, **اور**, **دریافت**, Microsoft Agent Framework ایجنٹ کو A2A سروس کے طور پر سامنے لانا، **کو**.
- **ریموٹ ایجنٹ کو نیٹ ورک سے جڑے ہم مرتبہ کے طور پر استعمال کرنا،** A2A پر انٹرپرائز کے تقاضے لاگو کرنا: `A2AExecutor`.
- **سیکیورٹی، شناخت، گورننس، آبزرویبلٹی اور لاگت** شرائط `A2AAgent`.
- سبق 2 **ایجنٹ کی تیاری اور آرکیسٹریشن**.

---

## سرور کے لیے

1. Microsoft Foundry [پروجیکٹ بمعہ](../lesson-2-agent-development/README.md) (ڈیپلائمنٹ، اور).
2. Python 3.12 **ریپوزٹری کی جڑ سے**, کورس کی انحصاریات انسٹال شدہ ہوں **ریپوزٹری کی جڑ سے** Azure CLI `gpt-5-codex` کے ساتھ توثیق شدہ
   **. مقامی کلائنٹ کو Azure اسناد کی ضرورت نہیں۔** سرور `az login`ایک
3. **Microsoft Foundry+** پروجیکٹ بمعہ (`python -m pip install -r requirements.txt`
   ڈیپلائمنٹ، اور)Azure CLI `agent-framework-a2a` **کے ساتھ توثیق شدہ** . مقامی کلائنٹ کو Azure اسناد کی ضرورت نہیں۔
   Python 3.12 `http-server` کورس کی انحصاریات انسٹال شدہ ہوں
4. ریپوزٹری کی جڑ سے `FOUNDRY_PROJECT_ENDPOINT` . `.env`اڈاپٹر
   پری ریلیز ہے؛ اس نمونے میں `FOUNDRY_CODING_MODEL` ریپوزٹری کی جڑ `gpt-5-codex`.

---

## سے

اضافی سہولت اور Uvicorn کے ساتھ A2A Python SDK 1.x استعمال کیا گیا ہے تاکہ HTTP سروس فراہم کی جا سکے۔ **سیٹ کریں**:

| روٹ میں | . اگر آپ کی کوڈنگ ڈیپلائمنٹ کا | حسبِ ضرورت | نام ہے تو |
|---------|------------------|------------------|----------|
| **کو اس نام پر سیٹ کریں؛ طے شدہ نام / ہے۔** (1۔ ایجنٹس کے باہمی تعاون کے دو طریقے) | ملٹی ایجنٹ کے لیے کوئی ایک ہی پیٹرن نہیں ہوتا۔ اپنی | حد (`HandoffBuilder`, `WorkflowBuilder`) | کے مطابق موزوں پیٹرن منتخب کریں۔ |
| **پیٹرن (ایجنٹس کہاں چلتے ہیں)** (وہ کیسے جڑتے ہیں) | کب استعمال کریں | ہینڈ آف ورک فلو **سبق 2** ایک عمل، ایک کوڈبیس **میموری میں گراف** | آپ تمام ایجنٹس کے مالک ہیں اور انہیں اکٹھا ڈیپلائے کرتے ہیں۔/Agent-to-Agent |

A2A **یہ سبق**. الگ سروسز، الگ لائف سائیکلز **کھلا
A2A پروٹوکول** HTTP کے ذریعے، Agent Cards سے دریافت کیا جاتا ہے

ایجنٹس مختلف ٹیموں یا
**تنظیموں** کی ملکیت ہیں، خودمختار طور پر پھیلتے ہیں، یا مختلف فریم ورکس میں لکھے گئے ہیں۔ **ہینڈ آف کا تعلق** ایک ایپلیکیشن کے اندر روٹنگ
سے ہے۔
A2A کا تعلق **(ایجنٹس کو بطور)** خودمختار سروسز
یکجا کرنے سے ہے — یعنی ایجنٹس کے لیے فنکشن کالز سے مائیکروسروسز کی طرف منتقلی۔
آپ یہاں جو حسبِ ضرورت ملٹی ایجنٹ آرکیسٹریشن اور نیٹ ورک سے جڑے A2A ہم مرتبہ بناتے ہیں، وہ Foundry میں [ہوسٹڈ ایجنٹ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
کے راستے کے مطابق ہیں؛ Microsoft 365 Copilot کے **کسٹم انجن ایجنٹس** بھی `a2a` ایجنٹ-سے-ایجنٹ کے منظرناموں
`a2a_preview` کی معاونت کرتے ہیں۔ **Foundry میں Microsoft Copilot ہارنس**;
پیش نظارہ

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

> **بلٹ اِن ذیلی ایجنٹس کو کام سونپ سکتا ہے، لیکن.** یہ خودمختار طور پر ڈیپلائے کیے گئے، نیٹ ورک سے جڑے A2A ہم مرتبہ ایجنٹس جیسی حد نہیں ہے۔ `HandoffBuilder` Foundry کا **مینجڈ A2A ٹول**
> ریموٹ ایجنٹس کو کال کرنے کا ایک الگ طریقہ ہے:

---

## پروٹوکول 1.0 کے لیے عام دستیابی موجود ہے؛

پروٹوکول 0.3 **ابھی پیش نظارہ ہے۔ یہاں آپ** (سرور اور کلائنٹ خود چلاتے ہیں)نمونے میں ان میں سے کوئی بھی ڈیپلائے نہیں ہوتا۔
یہ آپس میں جڑتے ہیں

- **جو آرکیسٹریٹر آپ** بناتے ہیں، وہ
  `/.well-known/agent-card.json`ریموٹ A2A ایجنٹس **کو شرکا کے طور پر شامل کر سکتا ہے — عمل کے اندر روٹنگ، ایسی سروسز کی طرف جو کہیں بھی چل سکتی ہیں۔
  2۔ A2A کے بنیادی اجزا**. A2A ایک **کھلا پروٹوکول** ہے، Microsoft سے مخصوص نہیں
- **، اس لیے A2A ایجنٹ کو Microsoft** Agent Framework، LangGraph، حسبِ ضرورت کوڈ، یا کسی دوسری کمپنی کے اسٹیک کے ذریعے استعمال کیا جا سکتا ہے۔ چار تصورات اہم ہیں: (`id`, `name`, `description`, `tags`,
  `examples`)Agent Card (— ایک مختصر JSON دستاویز، جو) پر شائع ہوتی ہے اور ایجنٹ کا
- **نام، تفصیل، URL، ورژن،** مہارتیں اور صلاحیتیں **بتاتی ہے۔** (اسی طرح کلائنٹ
  دریافت/کرتا ہے کہ ریموٹ ایجنٹ کیا کر سکتا ہے۔)مہارتیں
  — ایجنٹ کے قابلِ انجام کاموں کی اعلان کردہ فہرست **. کلائنٹس**: اور ماڈلز
- **ان کی مدد سے فیصلہ کرتے ہیں کہ اسے کال کرنا چاہیے یا نہیں۔** ٹاسکس

---

## — سروس براہِ راست پیغام واپس کر سکتی ہے یا درخواست کو بطور `a2a_server.py`

ٹاسک **جمع شدہ →/زیرِ عمل → مکمل** ناکام `A2AExecutor`ٹریک کر سکتی ہے۔ یہ سرور ٹاسکس کو میموری میں ٹریک کرتا ہے اور ایجنٹ کے
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` اسٹریم شدہ متن کو بطور
آرٹیفیکٹ `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`شائع کرتا ہے — یہ وہ آؤٹ پٹ ہے جسے کلائنٹ مکمل شدہ ٹاسک سے پڑھتا ہے۔
دریافت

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

— صرف URL ملنے پر کلائنٹ Agent Card حاصل کرتا ہے اور جان لیتا ہے کہ ایجنٹ کو کیسے کال کرنا ہے۔ **3۔ ایجنٹ کو A2A سروس کے طور پر سامنے لائیں —** — `A2AExecutor` یہ
بنانے `FoundryTextExecutor` اور پیش کرنے والا حصہ کوڈنگ اسسٹنٹ کو
کے ساتھ لپیٹتا ہے۔ **میں** کا پہلو آپ کے موجودہ ایجنٹ کو پروٹوکول کے مطابق ڈھالتا ہے۔
نمونے کا **Responses اسٹریم کی ایک تفصیل برقرار رکھتا ہے: آخری** متنی اسنیپ شاٹ

---

## اسٹریمنگ کے ٹکڑوں کی جگہ لیتا ہے، بجائے اس کے کہ جواب دوسری بار شامل ہو جائے۔ `a2a_client.py`

Agent Card کی بدولت یہ **قابلِ دریافت** ہوتا ہے **کسی بھی A2A کلائنٹ کے لیے۔**, 4۔ ریموٹ ایجنٹ استعمال کریں —
یہ [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

استعمال کرنے والا `url` حصہ URL کے ذریعے ریموٹ ایجنٹ سے جڑتا ہے، `url` اس کا Agent Card حاصل کرتا ہے، اور اسے `A2AAgent` بالکل مقامی ایجنٹ کی طرح
کال کرتا ہے۔ دیکھیں

یہاں
`agent_framework` قابلِ اعتماد سرور کا بنیادی URL ہے۔ صرف
دینا

### شائع شدہ کارڈ حاصل کرنے کے بجائے

ایک کم سے کم کارڈ **بنائے گا۔**, A2A کا یہی بنیادی مقصد ہے: کال کرنے والے کی طرف سے ریموٹ ایجنٹ کسی بھی دوسرے

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

ایجنٹ کی طرح برتاؤ کرتا ہے، لہٰذا آپ اسے ورک فلو میں شامل کر سکتے ہیں یا اسے کام سونپ سکتے ہیں — اگرچہ یہ
`http://localhost:9000/.well-known/agent-card.json` ایک مختلف عمل میں، مختلف مشین پر، اور ایک مختلف ٹیم کی ملکیت میں چلتا ہو۔
شروع سے آخر تک چلائیں `A2A_PORT` یہ کمانڈز `A2A_SERVER_URL` ریپوزٹری کی جڑ `.env`سے، دونوں ٹرمینلز میں کورس کا ماحول استعمال کرتے ہوئے چلائیں۔ `A2A_HOST`
آپ کو کوڈنگ اسسٹنٹ کا جواب A2A پروٹوکول کے ذریعے موصول ہوتا دکھائی دے گا۔ شائع شدہ Agent Card دیکھنے کے لیے براؤزر میں **کھولیں۔**. اگر پورٹ 9000 مصروف ہو تو دونوں

**اور:** کو `python -m unittest discover -s tests -p test_toolbox_a2a.py`میں تبدیل کریں۔
کو لوپ بیک پر ہی رکھیں: ڈیمو میں
تصدیق نہیں `A2AAgent`ہے۔ سرور روکنے کے لیے Ctrl+C دبائیں۔

---

## Azure کے بغیر

چلائیں۔ A2A
ٹیسٹ دستیاب لوپ بیک پورٹ پر سرور شروع کرتا ہے، Agent Card دریافت کرتا ہے، اور ایک حقیقی

- **JSON-RPC درخواست.** کو `security_schemes` کے ذریعے بھیجتا ہے۔ ایک متعین ایجنٹ صرف ماڈل پر مبنی ایجنٹ کی جگہ لیتا ہے۔ `security_requirements`
  **5۔ انٹرپرائز کے تقاضے**, ایجنٹس کو نیٹ ورک سے منسلک سروسز میں تبدیل کرنے سے کسی بھی تقسیم شدہ نظام جیسے ہی تقاضے سامنے آتے ہیں —
  اور اس کے علاوہ AI سے متعلق چند مخصوص تقاضے بھی:
  `auth_interceptor`شناخت اور تصدیق
- **Agent Card میں موجود.** اور [تصدیق کی وضاحت کرتے ہیں](../lesson-6-toolbox/README.md)لیکن اسے نافذ نہیں کرتے۔ ڈیپلائے کرنے سے پہلے تصدیق نافذ کریں اور
  ہر کال کرنے والے کے ٹاسک اور سیاق و سباق کی IDs کی اجازتیں طے کریں۔ کلائنٹس **کے ذریعے اسناد منسلک کر سکتے ہیں؛ نیٹ ورک سے جڑے ہم مرتبہ ایجنٹس کے لیے HTTPS اور قابلِ اعتماد ایجنٹ URLs استعمال کریں۔** گورننس
  A2A کو
- **سبق 6 کے Toolbox.** کے ساتھ یکجا کریں: ایک ریموٹ
  ایجنٹ کو [A2A ٹول / کے طور پر گورننس کے تحت Toolbox میں شائع کیا جا سکتا ہے، تاکہ RBAC، اسناد کی فراہمی،](../lesson-3-agent-evals/README.md) اور گارڈریل پالیسیاں مرکزی طور پر لاگو ہوں۔ **آبزرویبلٹی** اب درخواست عمل کی حدود پار کرتی ہے، اس لیے کال کے دوران ٹریسنگ آگے منتقل کریں۔
  فعال کریں
- **Foundry Observability.** اور `version`OpenTelemetry
  کو
- **دونوں.** آرکیسٹریٹر اور ہر ریموٹ ایجنٹ پر، تاکہ آپ کو شروع سے آخر تک ایک ہی ٹریس ملے۔ (`A2AAgent(timeout=...)`) ورژننگ
  Agent Card میں `InMemoryTaskStore` ہوتا ہے۔
  اسے API کی طرح سمجھیں: اضافی تبدیلیاں محفوظ ہوتی ہیں؛
- **کسی مہارت کے معاہدے کو توڑنے والی تبدیلی کے لیے نیا ورژن اور استعمال کنندگان کے لیے منتقلی کی مدت درکار ہوتی ہے۔.** قابلِ اعتماد کارکردگی
  ریموٹ ایجنٹس خودمختار طور پر ناکام ہو سکتے ہیں۔ ٹائم آؤٹس سیٹ کریں **اور** جزوی ناکامی سے نمٹیں۔

دوبارہ شروع ہونے پر ٹاسکس ضائع ہو جاتے ہیں؛ پروڈکشن کی نقلوں کو
[ملکیت کی جانچ کے ساتھ ایک مشترکہ، پائیدار ذخیرہ](../lesson-10-routines/README.md) (درکار ہے۔).

---

## لاگت

1. **ریموٹ ایجنٹ صفر، ایک، یا کئی ماڈل کالز کر سکتا ہے۔ کئی ایجنٹس کو بیک وقت کال کرنے سے ٹوکن.** خرچ بڑھ سکتا ہے؛ کئی ایجنٹس کو پیغام نشر کرنے کے بجائے `a2a_server.py` ایک **موزوں ایجنٹ کی طرف روٹنگ کو ترجیح دیں۔** اگر کسی ایسے ایجنٹ کی ضرورت ہو جو ہم مرتبہ کو فوراً کال کرنے کے بجائے بعد میں کسی شیڈول یا ایونٹ پر چلے تو دیکھیں
   سبق 10: معمولات
2. **پیش نظارہ.** عملی مشقیں `HandoffBuilder` (دوسری سروس شامل کریں) کاپی کریں
   تاکہ `A2AAgent`پورٹ
3. **پر ملازم-تلاش ایجنٹ کو اپنے Agent Card اور مہارتوں کے ساتھ سامنے لائیں۔ دونوں چلائیں اور کسی کلائنٹ سے ہر ایک کو کال کروائیں۔.** ریموٹ ہم مرتبہ ایجنٹس کی آرکیسٹریشن کریں `auth_interceptor` ایک چھوٹا
   یا سادہ روٹر بنائیں
4. **جس کے شرکا میں آپ کی دونوں سروسز کی طرف اشارہ کرنے والے دو.** شامل ہوں۔ استفسار کو درست سروس کی طرف بھیجیں۔
   اسے محفوظ بنائیں

---

## کلائنٹ میں ایک

- [شامل کریں اور سرور پر بیئرر ٹوکن لازمی قرار دیں۔](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [اگر ٹوکن موجود نہ ہو تو کیا خرابی پیش آئے گی؟ پروڈکشن میں ٹوکن کہاں محفوظ کریں گے؟](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [ہینڈ آف بمقابلہ A2A](https://a2a-protocol.org/)
- [دو مختصر پیراگراف لکھیں: آپ سبق 2 کا عمل کے اندر موجود (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [ہینڈ آف کب برقرار رکھیں گے، اور A2A کی اضافی پیچیدگی کب جائز ہوگی؟ ہر ایک کی ایک ٹھوس مثال دیں۔](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [وسائل](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [A2A ایجنٹس خود میزبانی کریں — Microsoft Agent Framework](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ورک فلو کی صلاحیتیں اور ملٹی ایجنٹ آرکیسٹریشن — Microsoft Agent Framework (A2A پروٹوکول کی تفصیلات)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A2A Python SDK](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Foundry Agent Service سے A2A اینڈ پوائنٹ سے جڑیں](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Foundry Agent Service کا جائزہ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service میں پرامپٹ ایجنٹس](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [پرامپٹ ایجنٹس کے ساتھ Microsoft Copilot ہارنس استعمال کریں](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**پیش نظارہ:** [Microsoft Copilot ہارنس کا اعلان اور ہوسٹڈ ایجنٹ کی لچک](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->