# سبق 6: Microsoft Toolbox — ایجنٹس کے لیے زیرِ انتظام ٹولز

از [سبق 5](../lesson-5-hosted-agents-production/README.md) میں
پروڈکشن میں، آپ کا ہوسٹ کردہ ایجنٹ اپنی تنظیم کی مطلوبہ اسٹوریج اور گورننس کی ترتیب کے ساتھ چلتا ہے۔ لیکن
سبق 4 کے ایجنٹ پر نظر ڈالیں: ہر ٹول **ہارڈ کوڈ** کیا گیا تھا `main.py` — Microsoft Learn MCP URL،
فائل سرچ ویکٹر اسٹور، وغیرہ۔ یہ ایک ایجنٹ کے لیے کام کرتا ہے، لیکن یہ **نہیں** ہوتا
درجنوں ایجنٹس اور ٹیموں والی تنظیم کے لیے قابلِ توسیع۔

اس سبق میں متعارف کرایا گیا ہے **Microsoft Toolbox**: وہ طریقہ جس سے Foundry آپ کو منتخب کردہ
ٹولز **ایک بار**, منظم **مرکزی طور پر**, اور کسی بھی ایجنٹ کے لیے ایک **واحد،
زیرِ انتظام اینڈ پوائنٹ کے ذریعے دستیاب**. یہ [Toolbox سروس عمومی طور پر دستیاب ہے](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
انفرادی ٹولز اور کلائنٹ انٹیگریشنز کی ریلیز کی حیثیت مختلف ہو سکتی ہے۔

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- بتائیں کہ Toolbox ٹولز کے پھیلاؤ کا کون سا مسئلہ حل کرتا ہے۔
- بیان کریں کہ Toolbox ٹولز کیسے بنائے، دریافت، استعمال اور زیرِ انتظام کیے جاتے ہیں۔
- **بنائیں** Foundry SDK کے ساتھ Toolbox کا ایک ورژن۔
- **استعمال کریں** ایک مقامی Microsoft Agent Framework ایجنٹ سے، ایک MCP اینڈ پوائنٹ کے ذریعے Toolbox۔
- استعمال کریں **ورژننگ** ٹول میں تبدیلیاں ایجنٹ کے کوڈ میں تبدیلی یا دوبارہ تعیناتی کے بغیر جاری کرنے کے لیے۔
- لاگو کریں **گورننس**: RBAC، اسناد کا اندراج، اور حفاظتی (RAI) پالیسیاں۔

---

## پیشگی تقاضے

1. مکمل کیا ہو [سبق 4](../lesson-4-agentdeployment/README.md) اور بہتر یہ ہے کہ
   [سبق 5](../lesson-5-hosted-agents-production/README.md).
2. ایک **Microsoft Foundry** پروجیکٹ جس میں Toolbox وسائل بنانے اور منظم کرنے کی اجازت ہو۔
3. **Azure CLI** میں تصدیق شدہ اکاؤنٹ: `az login`. نمونے میں ٹوکن حاصل کیے جاتے ہیں
   `https://ai.azure.com/.default` آپ کی ڈویلپر شناخت استعمال کرکے۔
4. **Python 3.12+** اور کورس کے انحصارات انسٹال ہوں (`python -m pip install -r requirements.txt`
   ریپوزٹری کی روٹ ڈائریکٹری سے).
5. ایک ماڈل ڈیپلائمنٹ (مثلاً `gpt-5.1`). روٹ میں `.env`سیٹ کریں `FOUNDRY_PROJECT_ENDPOINT`
   اپنے پروجیکٹ کے اینڈ پوائنٹ پر اور `FOUNDRY_MODEL` کو **ڈیپلائمنٹ کے نام پر**.

---

## 1۔ مسئلہ: ٹولز کا پھیلاؤ

ایک ایجنٹ بہت سے ٹولز پر منحصر ہو سکتا ہے — REST APIs، MCP سرورز، کنیکٹرز اور فلو — اور ہر ایک
کا اپنا توثیقی طریقہ اور ذمہ دار ٹیم ہوتی ہے۔ جب آپ کسی تنظیم میں بڑے پیمانے پر کام کرتے ہیں:

- ٹیمیں **وہی ٹولز دوبارہ بناتی ہیں** اور ہر ایک الگ کام کرتی ہے۔
- **اسناد کی نقلیں بن جاتی ہیں** ایجنٹس اور ریپوزٹریز میں۔
- **گورننس میں یکسانیت نہیں رہتی** — ہر ایجنٹ خود (پالیسی نافذ کرتا ہے) یا اسے نظر انداز کر دیتا ہے۔
- ٹولز کی موجودگی یا انہیں استعمال کرنے والوں کے بارے میں **بہت کم آگاہی** ہوتی ہے۔

ڈویلپرز کا کام رک جاتا ہے — ماڈلز کی صلاحیت کی کمی سے نہیں، بلکہ اس لیے کہ **ٹول انٹیگریشن
رکاوٹ بن جاتی ہے**.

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

اداروں کے پاس پہلے ہی بنیادی ڈھانچہ موجود ہوتا ہے — گیٹ ویز، اسناد کے والٹس، پالیسیاں اور آبزرویبلٹی۔
جو چیز موجود نہیں تھی، وہ ایسا ڈویلپر تجربہ تھا جو ان سب کو ایک **دوبارہ قابلِ استعمال،
قابلِ دریافت اور پہلے سے زیرِ انتظام پیکج میں ڈھال دے**. یہی Toolbox ہے۔

---

## 2۔ Toolbox کیا ہے

ایک **Toolbox** ایک **زیرِ انتظام Foundry وسیلہ ہے۔**. آپ منتخب کردہ ٹولز کا مجموعہ ایک بار متعین کرتے اور انہیں منظم کرتے ہیں
Foundry میں مرکزی طور پر، پھر انہیں **ایک MCP سے مطابقت رکھنے والے اینڈ پوائنٹ کے ذریعے دستیاب کرتے ہیں** جسے کوئی بھی
ایجنٹ استعمال کر سکتا ہے۔ رن ٹائم پر پلیٹ فارم **اسناد کا اندراج، ٹوکن کی تجدید اور
ادارے کی پالیسیوں کا نفاذ سنبھالتا ہے**.

چونکہ Toolbox ایک زیرِ انتظام وسیلہ ہے، آپ ٹولز شامل، حذف یا دوبارہ ترتیب دے سکتے ہیں **بغیر
اپنے ایجنٹ کا کوڈ بدلے** — ایجنٹ ہمیشہ اسی اینڈ پوائنٹ سے جڑتا ہے۔

یہ [Toolbox کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ٹولز کے ساتھ کام کرنے کے چار طریقے بیان کرتا ہے:

| ستون | یہ کیا ممکن بناتا ہے |
|--------|-----------------|
| **بنائیں** | ٹولز منتخب کریں، ان کے کنکشنز ترتیب دیں اور ایک ورژن شائع کریں۔ |
| **دریافت کریں** | ہر ماڈل درخواست میں ہر تعریف کی فہرست دینے کے بجائے متعلقہ ٹولز تلاش کرنے کے لیے ٹول سرچ استعمال کریں۔ |
| **استعمال کریں** | ٹولز دریافت کرنے اور کال کرنے کے لیے کسی ایجنٹ کو ایک MCP سے مطابقت رکھنے والے اینڈ پوائنٹ سے جوڑیں۔ |
| **گورننس کریں** | رسائی، پالیسیاں اور ورژن کی ترقی مرکزی طور پر منظم کریں۔ |

استعمال کا انٹرفیس **کھلا ہے**: کوئی بھی MCP سے مطابقت رکھنے والا رن ٹائم یا کلائنٹ Toolbox استعمال کر سکتا ہے —
Microsoft Agent Framework، LangGraph، GitHub Copilot، Claude Code، Microsoft Copilot Studio یا
حسبِ ضرورت کوڈ۔

Toolbox مختلف اقسام کے ایجنٹس میں مشترکہ طور پر استعمال ہوتے ہیں؛ یہ صرف ہوسٹ کردہ ایجنٹس کے لیے مخصوص نہیں ہیں۔
Microsoft Copilot harness استعمال کرنے والا ایک prompt agent **(پیش نظارہ)** Toolbox کال کر سکتا ہے، لیکن اس کی اپنی
انسٹینس شناخت کو درکار ہے **Foundry User** پروجیکٹ پر کردار، جو آپ کے صارف کردار سے الگ ہے۔
یہ کردار ایجنٹ بننے کے بعد ہی تفویض کریں؛ دیکھیں
[harness شناخت کے پیشگی تقاضے](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox میں شامل کیے جا سکنے والے ٹولز کی اقسام

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **ایجنٹ سے ایجنٹ
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (پیش نظارہ)، نیز ایک
**Guardrail (RAI) پالیسی** جو Toolbox کی سطح پر لاگو ہوتی ہے۔

> **مشورہ:** الگ الگ نام اور واضح وضاحتیں استعمال کریں تاکہ ماڈل ملتے جلتے ٹولز میں فرق کر سکے۔
> دیکھیں [Toolbox گائیڈ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ٹول، علاقے، ماڈل اور کلائنٹ کے لحاظ سے معاونت کے لیے۔

---

## 3۔ Toolbox بنائیں

کورس کے `azure-ai-projects` پیکیج کے ساتھ، استعمال کریں `project.toolboxes.create_version` اور ایک
Toolbox کے لیے مخصوص ٹول کلاس۔ درج ذیل مثال صرف پڑھنے کے لیے
Microsoft Learn دستاویزات کی تلاش پر مشتمل ایک ورژن شائع کرتی ہے۔ **اسے چلانے سے آپ کے Foundry پروجیکٹ میں تبدیلیاں ہوتی ہیں۔**. اگر آپ کے پاس پہلے سے
Toolbox موجود ہے تو یہ مرحلہ چھوڑ دیں اور اس کا consumer اینڈ پوائنٹ استعمال کریں۔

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

عوامی Learn MCP سرور کو کسی ڈاؤن اسٹریم اسناد کی ضرورت نہیں۔ محفوظ سرور کے لیے،
Foundry **کنکشن** ترتیب دیں اور اس کا حوالہ دیں `project_connection_id`؛ اپنے ایجنٹ میں API
کلید شامل نہ کریں۔ آپ REST API کے ذریعے بھی Toolboxes منظم کر سکتے ہیں، `azd`یا Foundry Toolkit کے ذریعے۔

---

## 4۔ اپنے ایجنٹ سے Toolbox استعمال کریں

Toolbox ایک **MCP اینڈ پوائنٹ**. فراہم کرتا ہے۔ دو طریقے ہیں:

| کردار | اینڈ پوائنٹ | کب استعمال کریں |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ایجنٹس کو جوڑیں۔ ہمیشہ **پہلے سے طے شدہ ورژن**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ترقی دینے سے پہلے کسی مخصوص ورژن کی جانچ کریں۔ |

> **ایجنٹس کو *consumer* اینڈ پوائنٹ سے جوڑیں.** چونکہ یہ ہمیشہ پہلے سے طے شدہ ورژن فراہم کرتا ہے، اس لیے آپ
> نئے ورژنز کو ترقی دے سکتے ہیں **ایجنٹ کا کوڈ بدلے یا دوبارہ تعیناتی کیے بغیر**.

### مقامی ایجنٹ کو جوڑیں

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) استعمال کرتا ہے `FoundryToolbox`، جو
پری ریلیز `agent-framework-foundry-hosting` پیکیج فراہم کرتا ہے۔ ماڈل سروس کے ذریعے چلائے گئے ہوسٹ کردہ MCP ٹول کے برعکس،
یہ اڈاپٹر آپ کے ایجنٹ کے عمل میں چلتا ہے۔ یہ توثیق کرتا ہے **دونوں کی** ٹول کی دریافت اور ٹول کالز کی
اور فی ٹول منظوری کی Toolbox ترتیبات کو Agent Framework کی منظوری کی درخواستوں سے منسلک کرتا ہے۔

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

یہ متغیرات اپنی روٹ ڈائریکٹری میں سیٹ کریں `.env`. اپنے Toolbox کا معتبر HTTPS اینڈ پوائنٹ استعمال کریں:
اڈاپٹر اس URL کو Foundry bearer token بھیجتا ہے۔

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **پہلے تصدیق کریں.** تصدیق شدہ MCP کلائنٹ کو استعمال کریں، اس کے ساتھ **مخصوص ورژن کا** اینڈ پوائنٹ، اور
> `tools/list` ٹول کے ناموں کا معائنہ کریں۔ فہرست سے دریافت کی تصدیق ہوتی ہے، ڈاؤن اسٹریم رسائی کی نہیں: ورژن کو ترقی دینے سے پہلے
> صرف پڑھنے کے لیے کسی ٹول کی کال آزمائیں۔

### استعمال کا نمونہ چلائیں

ریپوزٹری کی روٹ ڈائریکٹری سے:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

پورٹ کے لیے دکھایا گیا مقامی DevUI URL کھولیں **8096**. اگر کہا جائے تو DevUI ٹوکن استعمال کریں جو
آپ کے ٹرمینل میں دکھایا گیا ہے؛ یہ صرف اسی مقامی سیشن کے لیے ہے۔ اوپر کی مثال کے لیے پوچھیں: “Microsoft
Learn میں Foundry toolbox کے پیشگی تقاضے تلاش کریں۔” منظوری دینے سے پہلے ٹول کا نام اور دلائل دیکھیں۔
اگر دریافت یا کال کا نتیجہ `401` یا `403`آئے تو جانچیں کہ کون سی شناخت
Toolbox تک رسائی حاصل کرتی ہے اور، الگ سے، کون سا کنکشن اس کی ڈاؤن اسٹریم سروس تک رسائی حاصل کرتا ہے۔

نمونے کی ترتیب **Azure کے بغیر**, جانچنے کے لیے چلائیں `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
یہ loopback MCP سرور اور مصنوعی ٹوکن استعمال کرتا ہے، Foundry پروجیکٹ نہیں۔

---

## 5۔ ورژننگ: ٹول میں تبدیلیاں محفوظ طریقے سے جاری کریں

Toolbox ورژننگ آپ کو واضح اختیار دیتی ہے کہ تبدیلیاں کب مؤثر ہوں:

1. **بنائیں** اپ ڈیٹ کردہ ٹول سیٹ کے ساتھ Toolbox کا نیا ورژن۔
2. **جانچیں** اسے مخصوص ورژن کے (developer) اینڈ پوائنٹ پر۔
3. **ترقی دیں** اسے `default_version` جب آپ تیار ہوں۔

ہر وہ ایجنٹ جو **consumer** اینڈ پوائنٹ سے منسلک ہے، ترقی یافتہ ورژن خودکار طور پر استعمال کرتا ہے — **کوئی
کوڈ کی تبدیلی نہیں، دوبارہ تعیناتی نہیں**. (آپ کا بنایا ہوا پہلا ورژن خودکار طور پر پہلے سے طے شدہ ورژن بن جاتا ہے۔)

یہ ٹول گورننس میں blue/green تعیناتی کے مساوی ہے: آپ تبدیلی کو الگ تھلگ حالت میں جانچتے ہیں،
پھر تمام صارفین کے لیے بیک وقت پہلے سے طے شدہ ورژن تبدیل کر دیتے ہیں۔

---

## 6۔ گورننس: Toolbox کنٹرول کیسے بہتر بناتا ہے

Toolbox **پہلے سے زیرِ انتظام ہے**. گورننس کے وہ ذرائع جن سے آپ کو واقف ہونا چاہیے:

- **RBAC.** تفویض کریں **Foundry User** کردار، Toolbox کے پروجیکٹ پر، اس **ڈویلپر** کو جو
  ورژنز منظم کرتا ہے اور OAuth فلو کے لیے، ہر اس **آخری صارف کو** جس کی شناخت پراکسی کے ذریعے استعمال ہوتی ہے۔
  Prompt agents کو یہ کردار اپنی انسٹنس شناخت پر بھی درکار ہوتا ہے۔ ہوسٹ کردہ ایجنٹس کے لیے،
  کال کرنے والی شناخت اور کنکشن کی توثیقی ضروریات کی تصدیق کریں؛ یہ فرض نہ کریں کہ
  آپ کے ڈویلپر کے اجازت نامے رن ٹائم میں بھی لاگو ہوں گے۔
- **مرکزی اسناد.** ٹول کی اسناد Foundry **کنکشنز**, میں رہتی ہیں،
  نہ کہ `.env` ایجنٹ کوڈ یا فائلوں میں۔ پلیٹ فارم انہیں شامل کرتا اور رن ٹائم پر ٹوکنز کی تجدید کرتا ہے۔
- **حفاظتی ضوابط (RAI پالیسی).** نامزد ذمہ دارانہ AI پالیسی کو Toolbox ورژن کے ساتھ منسلک کریں بذریعہ
  `policies.rai_config.rai_policy_name`. یہ **Toolbox کی سطح پر**, کسی بھی
  ماڈل سطح کے مواد کے فلٹر سے آزاد، ٹول کے ان پٹس اور آؤٹ پٹس کی جانچ کرتی ہے۔
- **MCP منظوری.** `tools/list` ہر ٹول کی پالیسی کی اطلاع دیتی ہے۔ Toolbox اینڈ پوائنٹ **خود**
  روکتا `tools/call` نہیں `require_approval="always"`؛ **ایجنٹ رن ٹائم** کو رکنا اور انتظار کرنا
  ضروری ہے کہ ہر کال سے پہلے صارف کے فیصلے کا انتظار کرے۔ اڈاپٹر کی میٹا ڈیٹا پالیسی کو
  ہمیشہ منظوری نہ مانگنے کی عمومی ترتیب سے تبدیل نہ کریں۔ دیکھیں [ٹول کی منظوری نافذ کریں](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **نجی نیٹ ورکنگ.** Toolbox اداروں کے لیے ورچوئل نیٹ ورک کی ترتیبات کی معاونت کرتا ہے جو
  نیٹ ورک کے اندر ٹریفک رکھنا چاہتے ہیں۔
- **مرئیت.** چونکہ ٹولز مرکزی طور پر کیٹلاگ کیے جاتے ہیں، اب آپ کو اس کی فہرست ملتی ہے کہ کیا
  موجود ہے اور کون اسے استعمال کرتا ہے۔

---

## عملی مشقیں

1. **سبق 4 کو نئے سرے سے ترتیب دیں.** سبق 4 کا ایجنٹ Microsoft Learn MCP ٹول کو ہارڈ کوڈ کرتا ہے۔ خاکہ بنائیں کہ آپ
   اس ٹول کو کیسے منتقل کریں گے `agent-tools` ایک Toolbox میں، اور کیسے دوبارہ متعین کریں گے `main.py` اسے Toolbox کے consumer
   اینڈ پوائنٹ پر۔ کس چیز میں تبدیلی آئے گی `main.py`؟ وہاں اب کیا موجود نہیں ہوگا؟
2. **ورژن میں اضافے کا منصوبہ بنائیں.** آپ کو پانچ ایجنٹس کے زیرِ استعمال فعال Toolbox میں Web Search ٹول شامل کرنا ہے۔
   بنائیں → جانچیں → ترقی دیں کے مراحل بیان کریں اور وضاحت کریں کہ پانچوں ایجنٹس کو
   دوبارہ تعینات کرنے کی ضرورت کیوں نہیں۔
3. **تصدیق کے لیے شناختیں منتخب کریں.** کسی ہوسٹ کردہ ایجنٹ کے لیے جو OAuth پر مبنی MCP ٹول کو ایک
   Toolbox کے ذریعے کال کرتا ہے، ان شناختوں کی فہرست بنائیں جنہیں **Foundry User** کردار درکار ہے، اور اس کی وجہ بتائیں۔
4. **حفاظتی ضابطے کی جگہ.** ماڈل سطح کے مواد کے فلٹر اور
   Toolbox حفاظتی ضابطے میں فرق بیان کریں، اور ایسی ایک صورت بتائیں جس میں خاص طور پر Toolbox حفاظتی ضابطے کی ضرورت ہو۔

---

## متعلقہ: skills

ایک Toolbox **ٹولز** (یعنی وہ چیزیں جنہیں ایجنٹ کال کر سکتا ہے)۔ ایک **skill** شیئر کرتا ہے **ہدایات** (یعنی علم کا ورژن شدہ پیکیج جس کی ایجنٹ پیروی کرتا ہے). [سبق 14](../lesson-14-memory-and-skills/README.md) (پیش نظارہ) ان دونوں کا موازنہ کرتا ہے اور skill بنانے اور اس کے ورژن مرتب کرنے کا طریقہ دکھاتا ہے۔

---

## وسائل

- [Foundry میں Toolbox بنائیں، جانچیں اور تعینات کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ٹول کیٹلاگ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (ٹولز)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [حفاظتی ضوابط کا جائزہ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code میں Foundry کے ساتھ شروعات کریں (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service میں prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt agents کے ساتھ Microsoft Copilot harness استعمال کریں (پیش نظارہ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness کا اعلان اور ہوسٹ کردہ ایجنٹس کی مضبوطی](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio میں Microsoft Copilot harness سے تقویت یافتہ ایجنٹس](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot کے لیے اعلانیہ اور حسبِ ضرورت انجن ایجنٹس کا موازنہ کریں](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework کا Foundry Agent Service کے ساتھ انضمام](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**سابقہ:** [سبق 5 — پروڈکشن میں ہوسٹ کردہ ایجنٹس](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **اگلا:** [سبق 7 — ملٹی ایجنٹ اور A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->