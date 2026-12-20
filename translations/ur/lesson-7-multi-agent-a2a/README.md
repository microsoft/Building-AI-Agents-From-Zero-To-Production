# سبق 7: کثیر ایجنٹ آرکیسٹریشن اور ایجنٹ سے ایجنٹ (A2A)

از [سبق 6](../lesson-6-toolbox/README.md) آپ نظم و نسق کے تحت ٹولز اور میزبانی شدہ ایجنٹس بنا سکتے ہیں۔
لیکن حقیقی نظام شاذ و نادر ہی **ایک** ایجنٹ استعمال کرتے ہیں۔ جیسے جیسے آپ بڑے پیمانے پر کام کرتے ہیں، آپ **کئی** ایجنٹس کو یکجا کرتے ہیں — کچھ آپ کی
اپنی ملکیت ہوتے ہیں، کچھ دوسری ٹیموں کی ملکیت ہوتے ہیں، اور کچھ مکمل طور پر دوسری تنظیموں میں چل رہے ہوتے ہیں۔ یہ سبق اس بارے میں ہے کہ
ایجنٹس کیسے کام کرتے ہیں **مل کر**.

آپ پہلے ہی کثیر ایجنٹ ڈیزائن کی ایک شکل سے واقف ہو چکے ہیں
[سبق 2 کے `agent-orchestration.py`](../lesson-2-agent-development/README.md)میں: **ہینڈ آف**
پیٹرن، جہاں ٹرائیج ایجنٹ درخواست ماہرین کو بھیجتا ہے **ایک ہی عمل کے اندر**. یہ سبق ایک
سطح اوپر جاتا ہے — یعنی **ایجنٹ سے ایجنٹ (A2A)**, اس کھلے پروٹوکول کی طرف جو خودمختار طور پر چلنے والی
**نیٹ ورکڈ سروسز** کی نمائندگی کرتا ہے اور عمل، ٹیم اور تنظیمی حدود کے پار ایک دوسرے کو کال کرتی ہیں۔

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- وضاحت کریں کہ کیا فرق ہے **عمل کے اندر آرکیسٹریشن** (ہینڈ آف/ورک فلو) اور
  **ایجنٹ سے ایجنٹ (A2A)** مواصلات میں، اور مناسب طریقہ منتخب کریں۔
- A2A کے بنیادی اجزا بیان کریں: **ایجنٹ کارڈ**, **مہارتیں**, **ٹاسکس**, اور **دریافت**.
- **دستیاب کریں** Microsoft Agent Framework ایجنٹ کو A2A سروس کے طور پر `A2AExecutor`.
- **استعمال کریں** نیٹ ورک پر موجود ہم مرتبہ ایجنٹ کے طور پر ایک دور دراز ایجنٹ کو `A2AAgent`.
- A2A پر انٹرپرائز کے تقاضوں کا اطلاق کریں: **سیکیورٹی، شناخت، گورننس، مشاہدہ پذیری، اور لاگت**.

---

## پیشگی تقاضے

1. مکمل کیا ہو [سبق 2](../lesson-2-agent-development/README.md) (ایجنٹ کی تیاری اور آرکیسٹریشن).
2. کے لیے **سرور**, ایک **Microsoft Foundry** پروجیکٹ درکار ہے جس میں `gpt-5-codex` ڈیپلائمنٹ شامل ہو، اور
   **Azure CLI** کے ساتھ تصدیق شدہ ہو `az login`۔ مقامی کلائنٹ کو Azure اسناد کی ضرورت نہیں۔
3. **Python 3.12+** اور کورس کے انحصارات انسٹال ہوں (`python -m pip install -r requirements.txt`
   ریپوزٹری کی جڑ سے)۔ `agent-framework-a2a` **اڈاپٹر** ابتدائی ریلیز میں ہے؛ نمونہ استعمال کرتا ہے
   1.x A2A Python SDK اور اس کے `http-server` ایکسٹرا، اور HTTP سروس چلانے کے لیے Uvicorn۔
4. مقرر کریں `FOUNDRY_PROJECT_ENDPOINT` روٹ ڈائریکٹری میں `.env`۔ اگر آپ کی کوڈنگ ڈیپلائمنٹ کا
   نام حسبِ ضرورت ہو، تو مقرر کریں `FOUNDRY_CODING_MODEL` اس نام پر؛ ڈیفالٹ `gpt-5-codex`.

---

## 1 ہے۔ ایجنٹس کے ایک ساتھ کام کرنے کے دو طریقے

کوئی ایک ہی «کثیر ایجنٹ» پیٹرن نہیں ہوتا۔ وہ طریقہ چنیں جو آپ کی **حد**:

| پیٹرن | ایجنٹس کہاں چلتے ہیں | وہ کیسے جڑتے ہیں | استعمال کریں جب |
|---------|------------------|------------------|----------|
| **ہینڈ آف / ورک فلو** (سبق 2) | ایک عمل، ایک کوڈ بیس | میموری میں گراف (`HandoffBuilder`, `WorkflowBuilder`) | تمام ایجنٹس آپ کی ملکیت ہیں اور آپ انہیں اکٹھے ڈیپلائے کرتے ہیں۔ |
| **ایجنٹ سے ایجنٹ (A2A)** (یہ سبق) | علیحدہ سروسز، علیحدہ لائف سائیکلز | کھلا **A2A پروٹوکول** HTTP کے ذریعے، دریافت کیے جانے کے لیے **ایجنٹ کارڈز** | ایجنٹس مختلف ٹیموں کی ملکیت ہوں/یا تنظیموں کے، آزادانہ پیمانے پر چلتے ہوں، یا مختلف فریم ورکس میں لکھے گئے ہوں۔ |

ہینڈ آف کا تعلق ہے **ایپلیکیشن کے اندر روٹنگ سے**. A2A کا تعلق ہے **ایجنٹس کو یکجا کرنے سے، بطور
خودمختار سروسز** — ایجنٹس کے لیے وہی بات جو فنکشن کالز سے مائیکروسروسز کی طرف جانے کے بارے میں ہے۔

یہاں آپ جو حسبِ ضرورت کثیر ایجنٹ آرکیسٹریشن اور نیٹ ورکڈ A2A ہم مرتبہ بناتے ہیں، وہ
**میزبانی شدہ ایجنٹ** Foundry کے راستے میں آتے ہیں؛ Microsoft 365 Copilot کے **حسبِ ضرورت انجن ایجنٹس** بھی معاونت کرتے ہیں
ایجنٹ سے ایجنٹ کے منظرناموں کی۔
Microsoft Copilot ہارنس **(پیش نظارہ)** Foundry میں بلٹ اِن ذیلی ایجنٹس کو کام سونپ سکتا ہے، لیکن
یہ خودمختار طور پر ڈیپلائے کیے گئے نیٹ ورکڈ A2A ہم مرتبہ کی حدود جیسا نہیں ہے۔
Foundry کا [مینجڈ A2A ٹول](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
دور دراز ایجنٹس کو **کال** کرنے کا ایک الگ طریقہ ہے: `a2a` پروٹوکول 1.0 کے لیے عام دستیابی میں ہے؛
`a2a_preview` پروٹوکول 0.3 کے لیے اب بھی پیش نظارہ ہے۔ یہاں آپ خود **سرور اور کلائنٹ چلاتے ہیں**;
نمونے کے ذریعے ان میں سے کوئی بھی ڈیپلائے نہیں ہوتا۔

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

> **یہ آپس میں جڑتے ہیں.** ایک آرکیسٹریٹر جسے آپ بناتے ہیں `HandoffBuilder` استعمال کر سکتا ہے **دور دراز A2A ایجنٹس کو**
> شرکا کے طور پر — عمل کے اندر روٹنگ کرتے ہوئے ایسی سروسز تک جو کہیں بھی چل سکتی ہیں۔

---

## 2۔ A2A کے بنیادی اجزا

A2A ایک **کھلا پروٹوکول** (ہے، Microsoft کے لیے مخصوص نہیں)، اس لیے Microsoft
Agent Framework، LangGraph، حسبِ ضرورت کوڈ، یا کسی اور کمپنی کا اسٹیک A2A ایجنٹ استعمال کر سکتا ہے۔ چار تصورات اہم ہیں:

- **ایجنٹ کارڈ** — ایک مختصر JSON دستاویز، جو یہاں شائع ہوتی ہے
  `/.well-known/agent-card.json`، اور ایجنٹ کا **نام، تفصیل، URL، ورژن،
  مہارتیں اور صلاحیتیں بتاتی ہے**. اسی طرح کلائنٹ **دریافت کرتا ہے** کہ دور دراز ایجنٹ کیا کر سکتا ہے۔
- **مہارتیں** — وہ کام جنہیں کرنے کا ایجنٹ اعلان کرتا ہے (`id`, `name`, `description`, `tags`,
  `examples`)۔ کلائنٹس (اور ماڈلز) یہ فیصلہ کرنے کے لیے ان کا استعمال کرتے ہیں کہ آیا ایجنٹ کو کال کیا جائے۔
- **ٹاسکس** — سروس براہِ راست پیغام واپس کر سکتی ہے یا درخواست کو بطور **ٹاسک** (جمع شدہ →
  کام جاری → مکمل/ناکام)ٹریک کر سکتی ہے۔ یہ سرور ٹاسکس کو میموری میں ٹریک کرتا ہے اور ایجنٹ کا
  اسٹریم کیا گیا متن بطور **آرٹیفیکٹ**: شائع کرتا ہے؛ یہی وہ آؤٹ پٹ ہے جسے کلائنٹ مکمل شدہ ٹاسک سے پڑھتا ہے۔
- **دریافت** — صرف URL رکھنے والا کلائنٹ ایجنٹ کارڈ حاصل کرتا ہے اور جان لیتا ہے کہ ایجنٹ کو کیسے کال کرنا ہے۔

---

## 3۔ ایجنٹ کو A2A سروس کے طور پر دستیاب کریں — `a2a_server.py`

کا **بنانے/اور چلانے** والا حصہ کوڈنگ اسسٹنٹ کو اس کے ساتھ لپیٹتا ہے `A2AExecutor`۔
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` اس میں
اعلان کرتا ہے `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`کہ کلائنٹ
کو یہ دونوں باتیں معلوم ہوتی ہیں کہ پیغام کہاں بھیجنا ہے اور اسے کس طرح انکوڈ کرنا ہے۔ دوم، سرور دو روٹس شامل کرتا ہے:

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

غور کریں کہ ایجنٹ کا کوڈ **بدلا نہیں گیا** — `A2AExecutor` یہ آپ کے موجودہ ایجنٹ کو پروٹوکول کے مطابق ڈھالتا ہے۔
نمونے کا `FoundryTextExecutor` Responses اسٹریم کی ایک تفصیل برقرار رکھتا ہے: آخری
متن کا اسنیپ شاٹ **جگہ لے لیتا ہے** اسٹریم کیے گئے ٹکڑوں کی، تاکہ جواب دوسری بار شامل نہ ہو۔
ایجنٹ کارڈ ہی اسے **قابلِ دریافت** بناتا ہے، کسی بھی A2A کلائنٹ کے لیے۔

---

## 4۔ دور دراز ایجنٹ استعمال کریں — `a2a_client.py`

کا **استعمال کرنے** والا حصہ دور دراز ایجنٹ سے جڑتا ہے **URL کے ذریعے**, ، اس کا ایجنٹ کارڈ حاصل کرتا ہے، اور اسے کال کرتا ہے
بالکل مقامی ایجنٹ کی طرح۔ ملاحظہ کریں [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

یہاں `url` قابلِ اعتماد سرور کا بنیادی URL ہے۔ صرف `url` فراہم کرنے سے `A2AAgent` بنایا جائے گا
ایک کم سے کم کارڈ، شائع شدہ کارڈ حاصل کرنے کے بجائے۔

A2A کا یہی تو مقصد ہے: کال کرنے والے کی جانب سے دور دراز ایجنٹ بالکل کسی دوسرے
`agent_framework` ایجنٹ جیسا دکھائی دیتا ہے، اس لیے آپ اسے ورک فلو میں شامل کر سکتے ہیں یا اسے کام سونپ سکتے ہیں — حالانکہ وہ چلتا ہے
ایک مختلف عمل میں، ایک مختلف مشین پر، اور کسی دوسری ٹیم کی ملکیت میں۔

### شروع سے آخر تک چلائیں

یہ کمانڈز چلائیں **ریپوزٹری کی جڑ سے**, ، دونوں ٹرمینلز میں کورس کا ماحول استعمال کرتے ہوئے۔

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

آپ دیکھیں گے کہ کوڈنگ اسسٹنٹ کا جواب A2A پروٹوکول کے ذریعے موصول ہوتا ہے۔ شائع شدہ ایجنٹ کارڈ دیکھنے کے لیے براؤزر میں
`http://localhost:9000/.well-known/agent-card.json` کھولیں۔
اگر پورٹ 9000 مصروف ہو تو دونوں `A2A_PORT` اور `A2A_SERVER_URL` میں `.env`تبدیلی کریں۔ `A2A_HOST`
اسے لوپ بیک پر رکھیں: ڈیمو میں **کوئی تصدیق نہیں**. سرور روکنے کے لیے Ctrl+C دبائیں۔

**Azure کے بغیر:** چلائیں `python -m unittest discover -s tests -p test_toolbox_a2a.py`۔ A2A
ٹیسٹ دستیاب لوپ بیک پورٹ پر سرور شروع کرتا ہے، ایجنٹ کارڈ دریافت کرتا ہے، اور ایک حقیقی
JSON-RPC درخواست بھیجتا ہے `A2AAgent`کے ذریعے۔ صرف ماڈل پر منحصر ایجنٹ کی جگہ ایک متعین رویے والا ایجنٹ استعمال ہوتا ہے۔

---

## 5۔ انٹرپرائز کے تقاضے

ایجنٹس کو نیٹ ورکڈ سروسز میں تبدیل کرنے سے وہی مسائل پیدا ہوتے ہیں جو کسی بھی تقسیم شدہ نظام میں ہوتے ہیں —
اور اس کے علاوہ AI سے متعلق چند مسائل بھی:

- **شناخت اور تصدیق.** ایجنٹ کارڈ میں موجود `security_schemes` اور `security_requirements`
  **کی وضاحت کرتے ہیں**, لیکن تصدیق نافذ نہیں کرتے۔ ڈیپلائے کرنے سے پہلے تصدیق نافذ کریں اور
  ہر کال کرنے والے کے ٹاسک اور سیاق و سباق کی IDs کی اجازت متعین کریں۔ کلائنٹس اسناد منسلک کر سکتے ہیں، ایک
  `auth_interceptor`استعمال کریں؛ نیٹ ورکڈ ہم مرتبہ کے لیے HTTPS اور قابلِ اعتماد ایجنٹ URLs استعمال کریں۔
- **گورننس.** A2A کو اس کے ساتھ ملائیں [سبق 6 کے Toolbox](../lesson-6-toolbox/README.md): دور دراز
  ایجنٹ کو بطور **A2A ٹول** ایک زیرِ انتظام ٹول باکس میں شائع کیا جا سکتا ہے، تاکہ RBAC، اسناد کا اندراج،
  اور گارڈریل پالیسیاں مرکزی طور پر لاگو ہوں۔
- **مشاہدہ پذیری.** اب درخواست عمل کی حدود پار کرتی ہے، اس لیے کال کے دوران ٹریسنگ آگے منتقل کریں۔
  فعال کریں [Foundry Observability / اور OpenTelemetry](../lesson-3-agent-evals/README.md) پر **دونوں** —
  آرکیسٹریٹر اور ہر دور دراز ایجنٹ پر، تاکہ آپ کو ابتدا سے آخر تک ایک ٹریس ملے۔
- **ورژننگ.** ایجنٹ کارڈ میں `version`موجود ہے۔ اسے API کی طرح سمجھیں: اضافی تبدیلیاں محفوظ ہیں؛
  کسی مہارت کے معاہدے میں تبدیلی کے لیے نیا ورژن اور استعمال کنندگان کے لیے منتقلی کی مدت درکار ہے۔
- **قابلِ اعتماد کارکردگی.** دور دراز ایجنٹس الگ الگ ناکام ہو سکتے ہیں۔ ٹائم آؤٹس مقرر کریں (`A2AAgent(timeout=...)`) اور
  جزوی ناکامی سے نمٹیں۔ `InMemoryTaskStore` دوبارہ شروع ہونے پر ٹاسکس ضائع ہو جاتے ہیں؛ پروڈکشن ریپلیکس کو درکار ہے
  ملکیت کی جانچ کے ساتھ ایک مشترکہ، پائیدار اسٹور۔
- **لاگت.** ایک دور دراز ایجنٹ صفر، ایک یا کئی ماڈل کالز کر سکتا ہے۔ متعدد ایجنٹس کو بیک وقت چلانے سے ٹوکن
  خرچ بڑھ سکتا ہے؛ بہت سے ایجنٹس کو پیغام بھیجنے کے بجائے **ایک** موزوں ایجنٹ کو روٹ کرنا بہتر ہے۔

اگر کسی ایجنٹ کو فوری طور پر کسی ہم مرتبہ کو کال کرنے کے بجائے شیڈول یا ایونٹ پر بعد میں چلانا ہو، تو دیکھیں
[سبق 10: روٹینز](../lesson-10-routines/README.md) (پیش نظارہ).

---

## عملی مشقیں

1. **دوسری سروس شامل کریں.** کاپی کریں `a2a_server.py` تاکہ یہ دستیاب کرے **employee-search** ایجنٹ کو پورٹ
   9001 پر، اپنے ایجنٹ کارڈ اور مہارتوں کے ساتھ۔ دونوں چلائیں اور کلائنٹ سے ہر ایک کو کال کروائیں۔
2. **دور دراز ہم مرتبہ کی آرکیسٹریشن کریں.** ایک چھوٹا `HandoffBuilder` (یا سادہ روٹر) بنائیں جس کے شرکا
   دو `A2AAgent`ایجنٹوں پر مشتمل ہوں جو آپ کی دونوں سروسز کی طرف اشارہ کرتے ہیں۔ سوال کو درست ایجنٹ تک روٹ کریں۔
3. **اسے محفوظ بنائیں.** شامل کریں `auth_interceptor` کلائنٹ میں، اور سرور پر بیئرر ٹوکن لازمی قرار دیں۔
   اگر ٹوکن موجود نہ ہو تو کیا خراب ہوتا ہے؟ پروڈکشن میں آپ ٹوکن کہاں محفوظ کریں گے؟
4. **ہینڈ آف بمقابلہ A2A.** دو مختصر پیراگراف لکھیں: آپ سبق 2 کے عمل کے اندر موجود
   ہینڈ آف کو کب برقرار رکھیں گے، اور A2A کی اضافی پیچیدگی کب مناسب ہوگی؟ ہر ایک کی ٹھوس مثال دیں۔

---

## وسائل

- [خود میزبانی والے A2A ایجنٹس — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [ورک فلو کی صلاحیتیں اور کثیر ایجنٹ آرکیسٹریشن — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A پروٹوکول کی تفصیلات](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service سے A2A اینڈ پوائنٹ سے جڑیں](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service کا تعارف](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service میں پرامپٹ ایجنٹس](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [پرامپٹ ایجنٹس کے ساتھ Microsoft Copilot ہارنس استعمال کریں (پیش نظارہ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ہارنس کا اعلان اور میزبانی شدہ ایجنٹ کی مضبوطی](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio میں Microsoft Copilot ہارنس سے چلنے والے ایجنٹس](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot کے لیے اعلانیہ اور حسبِ ضرورت انجن ایجنٹس کا موازنہ کریں](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework کا Foundry Agent Service کے ساتھ انضمام](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework کے ساتھ دور دراز A2A ایجنٹس سے جڑیں](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**پچھلا:** [سبق 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->