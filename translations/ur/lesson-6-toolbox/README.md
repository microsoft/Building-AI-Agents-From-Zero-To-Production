# سبق 6: Microsoft Toolbox — ایجنٹس کے لیے زیرِ انتظام ٹولز

تحریر کردہ [سبق 5](../lesson-5-hosted-agents-production/README.md) میں چلتا ہے
پروڈکشن میں، آپ کی تنظیم کی مطلوبہ اسٹوریج اور گورننس کے طریقۂ کار کے ساتھ۔ لیکن
سبق 4 کے ایجنٹ پر نظر ڈالیں: ہر ٹول **ہارڈ کوڈ** تھا، جیسے `main.py` — Microsoft Learn MCP URL،
فائل تلاش کرنے والا ویکٹر اسٹور وغیرہ۔ یہ ایک ایجنٹ کے لیے تو کام کرتا ہے، مگر **نہیں** پیمانے پر بڑھتا
جب تنظیم میں درجنوں ایجنٹس اور ٹیمیں ہوں۔

اس سبق میں **Microsoft Toolbox**: کا تعارف ہے، جو Foundry آپ کو ٹولز کا ایک منتخب مجموعہ متعین کرنے کا طریقہ فراہم کرتا ہے۔
ٹولز **ایک بار**, ان کا انتظام **مرکزی طور پر**, کرتا ہے اور انہیں کسی بھی ایجنٹ کے لیے **ایک ہی
زیرِ انتظام اینڈپوائنٹ کے ذریعے دستیاب کرتا ہے**.

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- بتائیں کہ Toolbox ٹولز کے پھیلاؤ کے مسئلے کو کیسے حل کرتا ہے۔
- بیان کریں **تعمیر** اور **استعمال** کے ستون اور وہ ٹول اقسام جنہیں ایک toolbox میں شامل کیا جا سکتا ہے۔
- **تعمیر** Foundry SDK کے ساتھ toolbox کا ایک ورژن۔
- **استعمال** ایک Microsoft Agent Framework کے زیرِ میزبانی ایجنٹ سے toolbox کو، ایک ہی MCP اینڈپوائنٹ کے ذریعے۔
- استعمال کریں **ورژننگ** کے ذریعے ٹولز کی تبدیلیاں، ایجنٹ کے کوڈ میں تبدیلی یا دوبارہ تعیناتی کے بغیر جاری کرنے کے لیے۔
- لاگو کریں **گورننس**: RBAC، اسناد کی فراہمی، اور حفاظتی (RAI) پالیسیوں کو۔

---

## پیشگی تقاضے

1. مکمل کیا ہو [سبق 4](../lesson-4-agentdeployment/README.md) اور بہتر ہے کہ
   [سبق 5 بھی](../lesson-5-hosted-agents-production/README.md).
2. ایک **Microsoft Foundry** پروجیکٹ، جس میں toolbox وسائل بنانے اور ان کا انتظام کرنے کی اجازت ہو۔
3. **Azure CLI** میں توثیق شدہ: `az login`. Foundry toolbox APIs کے لیے
   `https://ai.azure.com/.default` ٹوکن کا اسکوپ (درکار ہے، جو نیچے کوڈ میں دکھایا گیا ہے).
4. **Python 3.12+** اور کورس کے انحصارات انسٹال ہوں (`pip install -r ../requirements.txt`).
5. ایک موجودہ، غیر منسوخ شدہ ماڈل ڈیپلائمنٹ (مثلاً `gpt-5.1`). منسوخ شدہ GPT-4o سے گریز کریں / GPT-4.1۔

---

## 1. مسئلہ: ٹولز کا پھیلاؤ

ایک ایجنٹ بہت سے ٹولز پر منحصر ہو سکتا ہے — REST APIs، MCP سرورز، کنیکٹرز اور فلو — اور ہر ایک
کا اپنا توثیقی طریقۂ کار اور ذمہ دار ٹیم ہوتی ہے۔ جب آپ کسی تنظیم میں پیمانے پر کام کرتے ہیں:

- ٹیمیں **وہی ٹولز دوبارہ بناتی ہیں** اور ہر ٹیم الگ سے ایسا کرتی ہے۔
- **اسناد کی نقلیں بن جاتی ہیں** ایجنٹس اور ریپوزٹریز میں۔
- **گورننس میں عدم یکسانیت آ جاتی ہے** — ہر ایجنٹ خود (پالیسی نافذ کرتا ہے یا) اسے بھول جاتا ہے۔
- اس کے علاوہ، **بہت کم معلومات دستیاب ہوتی ہیں** کہ کون سے ٹولز موجود ہیں یا انہیں کون استعمال کر رہا ہے۔

ڈویلپرز رک جاتے ہیں — ماڈلز کی صلاحیت کی کمی کے باعث نہیں، بلکہ اس لیے کہ **ٹولز کا انضمام
رکاوٹ بن جاتا ہے**.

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

بڑی تنظیموں کے پاس پہلے ہی بنیادی ڈھانچہ موجود ہوتا ہے — گیٹ ویز، اسناد کے والٹس، پالیسیاں اور مشاہدہ پذیری۔
کمی ایک ایسے ڈویلپر تجربے کی تھی جو اسے کسی ایسی چیز میں سمیٹ دے جو **دوبارہ قابلِ استعمال ہو،
آسانی سے دریافت ہو سکے اور طے شدہ طور پر زیرِ انتظام ہو**. یہی Toolbox ہے۔

---

## 2. Toolbox کیا ہے

ایک **Toolbox** ایک **زیرِ انتظام Foundry وسیلہ**. ہے۔ آپ ایک بار ٹولز کا منتخب مجموعہ متعین کرتے ہیں، ان کا
انتظام Foundry میں مرکزی طور پر کرتے ہیں، اور انہیں **ایک ہی MCP سے مطابقت رکھنے والے اینڈپوائنٹ** کے ذریعے دستیاب کرتے ہیں، جسے کوئی بھی
ایجنٹ استعمال کر سکتا ہے۔ رن ٹائم پر پلیٹ فارم **اسناد کی فراہمی، ٹوکن کی تجدید، اور
انٹرپرائز پالیسی کے نفاذ**.

کا انتظام کرتا ہے۔ چونکہ toolbox ایک زیرِ انتظام وسیلہ ہے، آپ ٹولز شامل، ہٹا یا دوبارہ ترتیب دے سکتے ہیں **بغیر
اپنے ایجنٹ کے کوڈ میں تبدیلی کیے** — ایجنٹ ہمیشہ اسی اینڈپوائنٹ سے منسلک ہوتا ہے۔

Toolbox ٹولز کے لائف سائیکل کو چار ستونوں کے ذریعے سنبھالتا ہے؛ **تعمیر** اور **استعمال** آج دستیاب ہیں
:

| ستون | حیثیت | اس سے کیا ممکن ہوتا ہے |
|--------|--------|-----------------|
| **تعمیر** | آج دستیاب | ٹولز منتخب کریں، توثیق مرکزی طور پر ترتیب دیں، اور ایسا قابلِ استعمال toolbox شائع کریں جسے کوئی بھی ٹیم استعمال کر سکے۔ |
| **استعمال** | آج دستیاب | کسی بھی ایجنٹ کو ایک MCP سے مطابقت رکھنے والے اینڈپوائنٹ سے منسلک کریں تاکہ وہ toolbox کے تمام ٹولز متحرک طور پر دریافت اور استعمال کر سکے۔ |

استعمال کا انٹرفیس **کھلا ہے**: کوئی بھی MCP سے مطابقت رکھنے والا رن ٹائم یا کلائنٹ toolbox استعمال کر سکتا ہے —
Microsoft Agent Framework، LangGraph، GitHub Copilot، Claude Code، Microsoft Copilot Studio، یا
حسبِ ضرورت کوڈ۔

### Toolbox میں شامل کی جا سکنے والی ٹول اقسام

ویب تلاش · MCP · Azure AI Search · کوڈ انٹرپریٹر · فائل تلاش · OpenAPI · **ایجنٹ سے ایجنٹ
(A2A)** · Fabric IQ · ٹول تلاش · Work IQ · براؤزر آٹومیشن · اسکل حوالہ جات، نیز ایک
**حفاظتی ضابطہ (RAI) پالیسی** جو toolbox کی سطح پر لاگو ہوتی ہے۔

> **مشورہ:** ایک `description` شامل کریں **ہر** ٹول میں، تاکہ ماڈل درست ٹول منتخب کر سکے۔ ایک toolbox میں
> زیادہ سے زیادہ **ہر قسم کا ایک بے نام ٹول** ہو سکتا ہے — ایک ہی قسم کی ہر اضافی مثال کو
> منفرد `name`نام دیں، ورنہ آپ کو ایک `invalid_payload` خرابی ملے گی۔

---

## 3. Toolbox بنائیں

Toolbox کا انتظام Foundry SDKs (Python/.NET/JavaScript)REST API `azd`اور
**VS Code کے لیے Microsoft Foundry Toolkit**. کے ذریعے کیا جاتا ہے۔ Python کا (`azure-ai-projects`) طریقۂ کار یہ ہے:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

غور کریں کہ آپ کیا **نہیں کرتے** : ایجنٹ میں کوئی راز نہیں رکھا جاتا۔ اسناد Foundry
**کنکشن** (`project_connection_id`) میں محفوظ ہوتی ہیں اور کال کے وقت پلیٹ فارم ان کی فراہمی کرتا ہے۔

> **پیش نظارہ نوٹ.** Toolbox **کے انتظام —** (بنانے اور/ورژن اپ ڈیٹ کرنے —) کی سہولت پیش نظارہ مرحلے میں ہے۔
> اوپر دکھائی گئی `project.toolboxes.*` کارروائیاں پیش نظارہ SDK بلڈز، REST API، `azd`,
> اور **VS Code کے لیے Foundry Toolkit** میں دستیاب ہیں — یہ **شامل نہیں** ہیں اس کورس میں دیگر جگہوں پر `azure-ai-projects` استعمال ہونے والے پن شدہ SDK میں۔
> اوپر کے اس کوڈ کو Build مرحلے کی ایک مثال سمجھیں؛ اگر آپ مراحل پر کلک کر کے عمل کرنا چاہتے ہیں تو toolbox بنائیں
> میں **Foundry پورٹل** یا **Foundry Toolkit**. کے ذریعے۔
> **استعمال** کا اگلا مرحلہ آج کورس کے پن شدہ SDK کے ساتھ کام کرتا ہے۔

---

## 4. اپنے ایجنٹ سے toolbox استعمال کریں

ایک toolbox ایک **MCP اینڈپوائنٹ**. فراہم کرتا ہے۔ دو طریقے ہیں:

| کردار | اینڈپوائنٹ | استعمال کب کریں |
|------|----------|-------------|
| **Toolbox استعمال کنندہ** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ایجنٹس کو منسلک کریں۔ ہمیشہ **طے شدہ ورژن**. |
| **Toolbox ڈویلپر** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | کسی مخصوص ورژن کو اسے ترقی دے کر جاری کرنے سے پہلے آزمائیں۔ |

> **ایجنٹس کو *استعمال کنندہ* اینڈپوائنٹ سے منسلک کریں.** چونکہ یہ ہمیشہ طے شدہ ورژن فراہم کرتا ہے، آپ
> نئے ورژنز کو ترقی دے کر جاری کر سکتے ہیں **بغیر ایجنٹ کے کوڈ میں تبدیلی یا دوبارہ تعیناتی کے**.

### Microsoft Agent Framework کے زیرِ میزبانی ایجنٹ کے ساتھ انضمام

یاد کریں کہ سبق 4 کے ایجنٹ میں ایک ہارڈ کوڈ شدہ MCP ٹول شامل کیا گیا تھا، جس میں `client.get_mcp_tool(...)`تھا۔ اس کے بجائے
Toolbox میں آپ **ایک** `MCPStreamableHTTPTool` کو toolbox اینڈپوائنٹ کی طرف بھیجتے ہیں — اور ایجنٹ
حاصل کرتا ہے **تمام** toolbox کے ٹولز، جن کا انتظام مرکزی طور پر ہوتا ہے:

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

متعلقہ `.env` (نوٹ: ایک **موجودہ** ماڈل استعمال کریں، جیسے `gpt-5.1`, **نہ کہ** منسوخ شدہ
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **پہلے تصدیق کریں.** پورا ایجنٹ جوڑنے سے پہلے، ایک MCP کلائنٹ SDK کو (`pip install mcp`) منسلک کریں
> اس **مخصوص ورژن کے** اینڈپوائنٹ سے اور ٹولز کی فہرست دیکھیں تاکہ تصدیق ہو جائے کہ وہ حسبِ توقع لوڈ ہوتے ہیں۔

### استعمال کا نمونہ چلائیں

اس سبق میں استعمال کی جانب کا ایک قابلِ اجرا نمونہ شامل ہے، [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py). یہ
وہی `FoundryChatClient.get_mcp_tool(...)` طریقۂ کار استعمال کرتا ہے جو آپ نے سبق 2 میں سیکھا تھا، مگر اس میں واحد
MCP ٹول کو آپ کے **toolbox** اینڈپوائنٹ کی طرف بھیجا جاتا ہے — تاکہ ایجنٹ کو toolbox کے تمام زیرِ انتظام ٹولز ملیں:

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

چھپے ہوئے `http://localhost:8096` URL کو کھولیں اور ایسا سوال پوچھیں جس میں آپ کے کسی
toolbox ٹول کو استعمال کیا جائے۔ toolbox میں کوئی ٹول شامل یا اپ گریڈ کریں اور دوبارہ سوال پوچھیں — **اس
کوڈ** میں تبدیلی کیے بغیر — تاکہ مرکزی گورننس اور ورژننگ کو عملی طور پر دیکھ سکیں۔

---

## 5. ورژننگ: ٹولز کی تبدیلیاں محفوظ طور پر جاری کریں

Toolbox ورژننگ آپ کو واضح اختیار دیتی ہے کہ تبدیلیاں کب مؤثر ہوں گی:

1. **بنائیں** اپ ڈیٹ شدہ ٹول سیٹ کے ساتھ toolbox کا ایک نیا ورژن۔
2. **آزمائیں** اسے مخصوص ورژن کے (ڈویلپر) اینڈپوائنٹ پر۔
3. **ترقی دے کر جاری کریں** اسے `default_version` جب آپ تیار ہوں۔

ہر وہ ایجنٹ جو **استعمال کنندہ** اینڈپوائنٹ سے منسلک ہو، ترقی یافتہ ورژن خود بخود حاصل کر لیتا ہے — **بغیر
کوڈ میں تبدیلی یا دوبارہ تعیناتی کے**. (آپ کا بنایا ہوا پہلا ورژن خود بخود طے شدہ ورژن بن جاتا ہے۔)

یہ ٹول گورننس کے لیے نیلے/اور سبز ڈیپلائمنٹ کے برابر ہے: آپ تبدیلی کو الگ سے جانچتے ہیں،
پھر تمام استعمال کنندگان کے لیے ایک ساتھ طے شدہ ورژن تبدیل کر دیتے ہیں۔

---

## 6. گورننس: Toolbox کنٹرول کو کیسے بہتر بناتا ہے

Toolbox **طے شدہ طور پر زیرِ انتظام ہے**. گورننس کے وہ طریقے جن سے آپ کو واقف ہونا چاہیے:

- **RBAC.** ہر شناخت کو پروجیکٹ پر **Foundry User** کردار دیں: **ڈویلپر** جو
  toolbox ورژنز کا انتظام کرتا ہے، **ایجنٹ کی زیرِ انتظام شناخت** (جو زیرِ میزبانی ایجنٹس کے لیے ٹولز کو
  رن ٹائم)پر کال کرتی ہے، اور OAuth فلو کے لیے، **آخری صارف** جس کی شناخت بالواسطہ استعمال ہوتی ہے۔
- **مرکزی اسناد.** ٹول کی اسناد Foundry کے **کنکشنز**, میں ہوتی ہیں، ایجنٹ کے کوڈ
  یا `.env` فائلوں میں نہیں۔ پلیٹ فارم رن ٹائم پر ان کی فراہمی کرتا اور ٹوکنز کی تجدید کرتا ہے۔
- **حفاظتی ضوابط (RAI پالیسی).** کسی نامزد ذمہ دارانہ AI پالیسی کو toolbox ورژن کے ساتھ منسلک کریں، بذریعہ
  `policies.rai_config.rai_policy_name`. یہ **toolbox کی سطح پر**, کسی بھی
  ماڈل کی سطح کے مواد کے فلٹر سے آزادانہ طور پر چلتی ہے اور ٹول کے ان پٹس اور آؤٹ پٹس کی جانچ کرتی ہے۔
- **MCP کی منظوری.** فی ٹول کنٹرول `require_approval` طے کرتا ہے کہ آیا MCP ٹول کال کے لیے منظوری درکار ہے —
  اسی منظوری کے ورک فلو کے تصور کی طرح جو آپ نے دیکھا تھا [سبق 5 §7 میں](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **نجی نیٹ ورکنگ.** Toolbox ایسے انٹرپرائزز کے لیے ورچوئل نیٹ ورک کی ترتیبوں کو سپورٹ کرتا ہے جو
  ٹریفک کو اپنے نیٹ ورک کے اندر رکھتے ہیں۔
- **دیکھنے کی سہولت.** چونکہ ٹولز کا اندراج مرکزی طور پر ہوتا ہے، اب آپ کو معلوم ہو سکتا ہے کہ کون سے ٹولز
  موجود ہیں اور انہیں کون استعمال کرتا ہے۔

---

## عملی مشقیں

1. **سبق 4 کو نئے سرے سے ترتیب دیں.** سبق 4 کا ایجنٹ Microsoft Learn MCP ٹول کو ہارڈ کوڈ کرتا ہے۔ خاکہ بنائیں کہ آپ
   اس ٹول کو ایک `agent-tools` toolbox میں کیسے منتقل کریں گے اور `main.py` اسے toolbox استعمال کنندہ
   اینڈپوائنٹ کی طرف کیسے بھیجیں گے۔ `main.py`میں کیا تبدیلی آئے گی؟
2. **ورژن اپ گریڈ کا منصوبہ بنائیں.** آپ کو پانچ ایجنٹس کے زیرِ استعمال ایک فعال toolbox میں ویب تلاش کا ٹول شامل کرنا ہے۔
   تخلیق → آزمائش → اجرا کا سلسلہ بیان کریں اور وضاحت کریں کہ پانچوں ایجنٹس کو
   دوبارہ تعینات کرنے کی ضرورت کیوں نہیں ہوگی۔
3. **توثیق کی شناختیں منتخب کریں.** ایسے زیرِ میزبانی ایجنٹ کے لیے جو OAuth پر مبنی MCP ٹول کو ایک
   toolbox کے ذریعے کال کرتا ہے، فہرست بنائیں کہ کن شناختوں کو **Foundry User** کردار کی ضرورت ہے اور کیوں۔
4. **حفاظتی ضابطے کی جگہ.** ماڈل کی سطح کے مواد کے فلٹر اور
   toolbox حفاظتی ضابطے کے درمیان فرق بیان کریں، اور ایک ایسی صورتِ حال بتائیں جس میں خاص طور پر toolbox حفاظتی ضابطے کی ضرورت ہو۔

---

## وسائل

- [Foundry میں toolbox بنائیں، آزمائیں اور تعینات کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ٹول کیٹلاگ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry فراہم کنندہ (ٹولز)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [حفاظتی ضوابط کا جائزہ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code میں Foundry کے ساتھ شروعات کریں (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)

---

**پچھلا:** [سبق 5 — پروڈکشن میں زیرِ میزبانی ایجنٹس](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **اگلا:** [سبق 7 — کثیر ایجنٹس اور A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->