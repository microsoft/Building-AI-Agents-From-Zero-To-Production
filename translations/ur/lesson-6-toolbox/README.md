# سبق 6: Microsoft Toolbox — ایجنٹس کے لیے زیرِ انتظام ٹولز

از [سبق 5](../lesson-5-hosted-agents-production/README.md) میں چلتا ہے
پروڈکشن میں آپ کی تنظیم کی ضرورت کے مطابق اسٹوریج اور گورننس کے انتظامات کے ساتھ۔ لیکن
سبق 4 کے ایجنٹ **ہارڈ کوڈ کیے گئے** تھے `main.py` — Microsoft Learn MCP URL،
فائل سرچ ویکٹر اسٹور، وغیرہ۔ یہ ایک ایجنٹ کے لیے کام کرتا ہے۔ لیکن یہ **نہیں** ہوتا
درجنوں ایجنٹس اور ٹیموں والی تنظیم کے لیے قابلِ توسیع۔

اس سبق میں **Microsoft Toolbox**: متعارف کرایا گیا ہے — یہ Foundry کا طریقہ ہے جس سے آپ
ٹولز **ایک بار متعین کرتے،**, انہیں **مرکزی طور پر**, منظم کرتے، **اور
ایک زیرِ انتظام اینڈپوائنٹ کے ذریعے کسی بھی ایجنٹ کو فراہم کرتے ہیں**. اس [Toolbox سروس کی عمومی دستیابی ہے](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
انفرادی ٹولز اور کلائنٹ انضمام کی ریلیز کی حیثیت مختلف ہو سکتی ہے۔

## سیکھنے کے مقاصد

اس سبق کے اختتام تک آپ یہ کر سکیں گے:

- وضاحت کریں کہ Toolbox ٹولز کے پھیلاؤ کا کون سا مسئلہ حل کرتا ہے۔
- بیان کریں کہ ٹول باکس ٹولز کیسے بنائے، دریافت کیے، استعمال کیے اور ان کا نظم کیا جائے۔
- **بنائیں** Foundry SDK کے ساتھ ٹول باکس کا ایک ورژن۔
- **استعمال کریں** ایک مقامی Microsoft Agent Framework ایجنٹ کے ذریعے، ایک MCP اینڈپوائنٹ سے ٹول باکس۔
- استعمال کریں **ورژن سازی** ایجنٹ کے کوڈ میں تبدیلی یا دوبارہ تعیناتی کے بغیر ٹولز کی تبدیلیاں جاری کرنے کے لیے۔
- لاگو کریں **گورننس**: RBAC، اسناد کا اندراج، اور حفاظتی ضابطے کی (RAI) پالیسیاں۔

---

## ضروریات

1. مکمل کیا ہو [سبق 4](../lesson-4-agentdeployment/README.md) اور بہتر یہ کہ
   [سبق 5](../lesson-5-hosted-agents-production/README.md).
2. ایک **Microsoft Foundry** پروجیکٹ، جس میں ٹول باکس وسائل بنانے اور ان کا نظم کرنے کی اجازت ہو۔
3. **Azure CLI** تصدیق شدہ ہو: `az login`. نمونہ ٹوکن کی درخواست کرتا ہے
   `https://ai.azure.com/.default` آپ کی ڈویلپر شناخت کے ذریعے۔
4. **Python 3.12+** اور کورس کی انحصاری چیزیں انسٹال ہوں (`python -m pip install -r requirements.txt`
   ریپوزٹری کی بنیادی ڈائریکٹری سے).
5. ایک ماڈل تعیناتی (مثلاً `gpt-5.1`). بنیادی ڈائریکٹری میں `.env`کو `FOUNDRY_PROJECT_ENDPOINT`
   اپنے پروجیکٹ کے اینڈپوائنٹ پر اور `FOUNDRY_MODEL` کو **تعیناتی کے نام پر سیٹ کریں**.

---

## 1۔ مسئلہ: ٹولز کا پھیلاؤ

ایک ایجنٹ کئی ٹولز پر انحصار کر سکتا ہے — REST APIs، MCP سرورز، کنیکٹرز اور فلو — جن میں سے ہر ایک
کا تصدیقی طریقہ اور ذمہ دار ٹیم الگ ہوتی ہے۔ جیسے جیسے آپ تنظیم میں توسیع کرتے ہیں:

- ٹیمیں **وہی ٹولز دوبارہ بناتی ہیں** اور ہر ایک الگ طور پر۔
- **اسناد کی نقلیں بن جاتی ہیں** مختلف ایجنٹس اور ریپوز میں۔
- **گورننس غیر یکساں ہو جاتی ہے** — ہر ایجنٹ خود (نافذ کرتا ہے یا بھول جاتا ہے) کہ پالیسی لاگو کرنی ہے۔
- اس کے علاوہ، **بہت کم نظر آتا ہے** کہ کون سے ٹولز موجود ہیں یا انہیں کون استعمال کر رہا ہے۔

ڈویلپرز کی پیش رفت رک جاتی ہے — اس لیے نہیں کہ ماڈلز اہل نہیں، بلکہ اس لیے کہ **ٹولز کا انضمام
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

اداروں کے پاس پہلے ہی بنیادی ڈھانچہ موجود ہے — گیٹ ویز، اسناد کے والٹ، پالیسیاں اور مشاہدہ پذیری۔
جس چیز کی کمی تھی وہ ڈویلپرز کا ایسا تجربہ تھا جو اسے کسی **دوبارہ قابلِ استعمال،
قابلِ دریافت اور طے شدہ طور پر زیرِ انتظام چیز میں ڈھال دے**. یہی Toolbox ہے۔

---

## 2۔ ٹول باکس کیا ہے

ایک **ٹول باکس** ایک **زیرِ انتظام Foundry وسیلہ**. ہے۔ آپ ٹولز کا منتخب مجموعہ ایک بار متعین کرتے ہیں، انہیں Foundry میں مرکزی طور پر منظم کرتے ہیں اور فراہم کرتے ہیں
ایک ہی ذریعے سے **MCP سے مطابقت رکھنے والے اینڈپوائنٹ کے ذریعے** جسے کوئی بھی
ایجنٹ استعمال کر سکتا ہے۔ رن ٹائم میں پلیٹ فارم سنبھالتا ہے **اسناد کا اندراج، ٹوکن کی تجدید اور
ادارہ جاتی پالیسی کا نفاذ**.

چونکہ ٹول باکس ایک زیرِ انتظام وسیلہ ہے، اس لیے آپ ٹولز شامل، ہٹا یا دوبارہ ترتیب دے سکتے ہیں **بغیر
اپنے ایجنٹ کا کوڈ بدلے** — ایجنٹ ہمیشہ اسی اینڈپوائنٹ سے جڑتا ہے۔

یہ [Toolbox کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ٹولز کے ساتھ کام کرنے کے چار طریقے بیان کرتا ہے:

| ستون | یہ کیا ممکن بناتا ہے |
|--------|-----------------|
| **تعمیر** | ٹولز منتخب کریں، ان کے کنکشنز ترتیب دیں اور ایک ورژن شائع کریں۔ |
| **دریافت** | ہر ماڈل درخواست میں تمام تعریفیں درج کیے بغیر متعلقہ ٹولز ڈھونڈنے کے لیے ٹول سرچ استعمال کریں۔ |
| **استعمال** | ٹولز دریافت کرنے اور بلانے کے لیے ایک ایجنٹ کو ایک MCP سے مطابقت رکھنے والے اینڈپوائنٹ سے جوڑیں۔ |
| **گورننس** | رسائی، پالیسیاں اور ورژن کی ترقی مرکزی طور پر منظم کریں۔ |

استعمال کا انٹرفیس **کھلا ہے**: کوئی بھی MCP سے مطابقت رکھنے والا رن ٹائم یا کلائنٹ ٹول باکس استعمال کر سکتا ہے —
Microsoft Agent Framework، LangGraph، GitHub Copilot، Claude Code، Microsoft Copilot Studio، یا
حسبِ ضرورت کوڈ۔

ٹول باکس مختلف اقسام کے ایجنٹس میں مشترک ہوتے ہیں؛ یہ صرف ہوسٹڈ ایجنٹس تک محدود نہیں۔
Microsoft Copilot harness استعمال کرنے والا ایک پرامپٹ ایجنٹ **(پیش نظارہ)** ٹول باکس استعمال کر سکتا ہے، لیکن اس کی اپنی
انسٹینس شناخت کو پروجیکٹ پر الگ سے **Foundry User** کا کردار درکار ہے، جو آپ کے صارف کردار سے جدا ہے۔
یہ کردار ایجنٹ بننے کے بعد ہی تفویض کریں؛ دیکھیں
[harness شناخت کی ضروریات](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### ٹول باکس میں شامل کیے جا سکنے والے ٹولز کی اقسام

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **ایجنٹ سے ایجنٹ
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (پیش نظارہ)، نیز ایک
**حفاظتی ضابطہ (RAI) پالیسی** جو ٹول باکس کی سطح پر لاگو ہوتی ہے۔

> **مشورہ:** ملتے جلتے ٹولز میں فرق کرنے کے لیے ماڈل کی مدد کی خاطر الگ الگ نام اور واضح وضاحتیں استعمال کریں۔
> ملاحظہ کریں [ٹول باکس گائیڈ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ٹول، خطے، ماڈل اور کلائنٹ کے لحاظ سے معاونت کی معلومات کے لیے۔

---

## 3۔ ٹول باکس بنائیں

کورس کے `azure-ai-projects` پیکیج کے ساتھ، استعمال کریں `project.toolboxes.create_version` اور ایک
ٹول باکس کے لیے مخصوص ٹول کلاس۔ درج ذیل مثال صرف پڑھنے کے قابل
Microsoft Learn دستاویزات کی تلاش **پر مشتمل ورژن شائع کرتی ہے۔ اسے چلانے سے آپ کے Foundry پروجیکٹ میں تبدیلیاں لکھی جائیں گی**. اگر آپ کے پاس پہلے سے
ٹول باکس موجود ہے تو یہ مرحلہ چھوڑیں اور اس کا صارف اینڈپوائنٹ استعمال کریں۔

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

عوامی Learn MCP سرور کو کسی اضافی اسناد کی ضرورت نہیں۔ محفوظ سرور کے لیے،
Foundry **کنکشن ترتیب دیں** اور اس کے `project_connection_id`کا حوالہ دیں؛ اپنے ایجنٹ میں API
کلید نہ رکھیں۔ آپ REST API کے ذریعے بھی ٹول باکسز کا نظم کر سکتے ہیں، `azd`، یا Foundry Toolkit کے ذریعے۔

---

## 4۔ اپنے ایجنٹ سے ٹول باکس استعمال کریں

ایک ٹول باکس فراہم کرتا ہے **MCP اینڈپوائنٹ**. دو طریقے ہیں:

| کردار | اینڈپوائنٹ | کب استعمال کریں |
|------|----------|-------------|
| **ٹول باکس صارف** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ایجنٹس جوڑیں۔ یہ ہمیشہ **ڈیفالٹ ورژن**. |
| **ٹول باکس ڈویلپر** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ترقی دینے سے پہلے ایک مخصوص ورژن آزمائیں۔ |

> **ایجنٹس کو *صارف* اینڈپوائنٹ سے جوڑیں.** چونکہ یہ ہمیشہ ڈیفالٹ ورژن فراہم کرتا ہے، اس لیے آپ
> نئے ورژن آگے بڑھا سکتے ہیں **ایجنٹ کا کوڈ بدلے یا اسے دوبارہ تعینات کیے بغیر**.

### مقامی ایجنٹ کو جوڑیں

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) استعمال کرتا ہے `FoundryToolbox`، جو
قبل از اجرا `agent-framework-foundry-hosting` پیکیج فراہم کرتا ہے۔ ماڈل سروس کے ذریعے چلائے جانے والے ہوسٹڈ MCP ٹول کے برعکس،
یہ اڈاپٹر آپ کے ایجنٹ کے عمل میں چلتا ہے۔ یہ تصدیق کرتا ہے **دونوں کی** ٹول کی دریافت اور ٹول کالز
اور فی ٹول منظوری کی ترتیبات کو Agent Framework کی منظوری کی درخواستوں میں تبدیل کرتا ہے۔

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

یہ متغیرات اپنی بنیادی ڈائریکٹری میں سیٹ کریں `.env`. اپنے ٹول باکس کا قابلِ اعتماد HTTPS اینڈپوائنٹ استعمال کریں:
اڈاپٹر اس URL پر Foundry bearer token بھیجتا ہے۔

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **پہلے تصدیق کریں.** مصدقہ MCP کلائنٹ استعمال کریں، جس میں **ورژن کے لیے مخصوص** اینڈپوائنٹ ہو،
> `tools/list` تاکہ ٹولز کے نام دیکھ سکیں۔ فہرست سے صرف دریافت ثابت ہوتی ہے، اگلی سروس تک رسائی نہیں: ورژن کو آگے بڑھانے سے پہلے
> صرف پڑھنے کے قابل ٹول کال آزمائیں۔

### استعمال کا نمونہ چلائیں

ریپوزٹری کی بنیادی ڈائریکٹری سے:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

مقامی DevUI کا URL کھولیں جو پورٹ **8096**. کے لیے دکھایا گیا ہے۔ اگر پوچھا جائے تو
اپنے ٹرمینل میں دکھایا گیا DevUI ٹوکن استعمال کریں؛ یہ صرف اس مقامی سیشن کے لیے ہے۔ اوپر کی مثال کے لیے، پوچھیں: “Microsoft
Learn میں Foundry ٹول باکس کی ضروریات تلاش کریں۔” منظوری دینے سے پہلے ٹول کا نام اور دلائل دیکھیں۔ اگر دریافت یا کال سے
جواب ملے `401` یا `403`، تو جانچیں کہ ٹول باکس تک کون سی شناخت
رسائی حاصل کرتی ہے اور الگ سے، اس کے اگلے سروس تک کون سا کنکشن رسائی حاصل کرتا ہے۔

نمونے کی ترتیب **Azure کے بغیر**, جانچنے کے لیے چلائیں `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
یہ لوپ بیک MCP سرور اور فرضی ٹوکن استعمال کرتا ہے، Foundry پروجیکٹ نہیں۔

---

## 5۔ ورژن سازی: ٹول کی تبدیلیاں محفوظ طریقے سے جاری کریں

ٹول باکس ورژن سازی آپ کو یہ واضح اختیار دیتی ہے کہ تبدیلیاں کب مؤثر ہوں:

1. **بنائیں** اپڈیٹ کردہ ٹول سیٹ کے ساتھ ٹول باکس کا نیا ورژن۔
2. **آزمائیں** اسے مخصوص ورژن والے (ڈویلپر) اینڈپوائنٹ پر۔
3. **آگے بڑھائیں** اسے `default_version` جب آپ تیار ہوں۔

ہر وہ ایجنٹ جو **صارف** اینڈپوائنٹ سے منسلک ہو، آگے بڑھایا گیا ورژن خودکار طور پر حاصل کرتا ہے — **نہ
کوڈ میں تبدیلی، نہ دوبارہ تعیناتی**. (آپ کا بنایا ہوا پہلا ورژن خودکار طور پر ڈیفالٹ بنا دیا جاتا ہے۔)

یہ ٹول گورننس میں بلیو/گرین تعیناتی کے مساوی ہے: تبدیلی کو الگ تھلگ حالت میں جانچیں،
پھر تمام صارفین کے لیے بیک وقت ڈیفالٹ تبدیل کریں۔

---

## 6۔ گورننس: Toolbox کنٹرول کیسے بہتر بناتا ہے

Toolbox **طے شدہ طور پر زیرِ انتظام ہے**. گورننس کے وہ طریقے جن سے آپ کو واقف ہونا چاہیے:

- **RBAC.** ٹول باکس کے پروجیکٹ پر **Foundry User** کا کردار اس **ڈویلپر** کو دیں جو
  ورژنز کا نظم کرتا ہے اور OAuth فلو کے لیے ہر **آخری صارف** کو بھی، جس کی شناخت پراکسی کے ذریعے استعمال ہوتی ہے۔
  پرامپٹ ایجنٹس کو اپنی انسٹینس شناخت پر بھی یہ تفویض درکار ہے۔ ہوسٹڈ ایجنٹس کے لیے،
  کال کرنے والی شناخت اور کنکشن کی تصدیق کی ضروریات کی جانچ کریں؛ یہ نہ سمجھیں کہ
  آپ کے ڈویلپر اجازت نامے رن ٹائم پر بھی لاگو ہوں گے۔
- **مرکزی اسناد.** ٹول کی اسناد Foundry کے **کنکشنز**, میں رکھی جاتی ہیں،
  نہ کہ `.env` ایجنٹ کے کوڈ یا فائلوں میں۔ پلیٹ فارم انہیں شامل کرتا اور رن ٹائم میں ٹوکن تازہ کرتا ہے۔
- **حفاظتی ضوابط (RAI پالیسی).** نامزد ذمہ دار AI پالیسی کو ٹول باکس ورژن کے ساتھ منسلک کریں، بذریعہ
  `policies.rai_config.rai_policy_name`. یہ چلتی ہے **ٹول باکس کی سطح پر**, اور ہر
  ماڈل سطح کے مواد کے فلٹر سے الگ، ٹول کے اِن پٹ اور آؤٹ پٹ کی جانچ کرتے ہوئے۔
- **MCP منظوری.** `tools/list` فی ٹول پالیسی کی اطلاع دیتی ہے۔ ٹول باکس اینڈپوائنٹ **خود**
  روکتا `tools/call` نہیں `require_approval="always"`کو **ایجنٹ کا رن ٹائم** ہر کال سے پہلے صارف کے فیصلے کا انتظار کرنے کے لیے روکنا
  لازمی ہے۔ اڈاپٹر کی میٹاڈیٹا پالیسی کو عمومی “کبھی منظوری درکار نہ ہو” سے تبدیل نہ کریں۔ دیکھیں
  دیکھیں [ٹول کی منظوری نافذ کریں](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **نجی نیٹ ورکنگ.** Toolbox اداروں کے لیے ورچوئل نیٹ ورک کی ترتیبوں کو سپورٹ کرتا ہے جو
  ٹریفک کو اپنے نیٹ ورک کے اندر رکھنا چاہتے ہیں۔
- **مرئیت.** چونکہ ٹولز مرکزی طور پر فہرست بند ہوتے ہیں، اس لیے آخرکار آپ کو فہرست مل جاتی ہے کہ کیا
  موجود ہے اور کون اسے استعمال کرتا ہے۔

---

## عملی مشقیں

1. **سبق 4 کی ساخت بدلیں.** سبق 4 کا ایجنٹ Microsoft Learn MCP ٹول کو ہارڈ کوڈ کرتا ہے۔ خاکہ بنائیں کہ آپ
   اس ٹول کو ایک `agent-tools` ٹول باکس میں منتقل کر کے `main.py` کو ٹول باکس کے صارف
   اینڈپوائنٹ کی طرف کیسے بھیجیں گے۔ کیا تبدیلیاں ہوں گی `main.py`میں؟ اب وہاں کیا نہیں رہے گا؟
2. **ورژن میں اضافے کا منصوبہ بنائیں.** آپ کو پانچ
   ایجنٹس کے زیرِ استعمال فعال ٹول باکس میں Web Search ٹول شامل کرنا ہے۔ بنانے → آزمائش → آگے بڑھانے کے مراحل بیان کریں اور وضاحت کریں کہ پانچوں ایجنٹس کو دوبارہ تعینات کرنے کی
   ضرورت کیوں نہیں۔
3. **تصدیق کے لیے شناختیں منتخب کریں.** کسی ہوسٹڈ ایجنٹ کے لیے، جو
   ٹول باکس کے ذریعے OAuth پر مبنی MCP ٹول استعمال کرتا ہے، فہرست بنائیں کہ کن شناختوں کو **Foundry User** کردار درکار ہے اور کیوں۔
4. **حفاظتی ضابطے کی جگہ.** ماڈل سطح کے مواد کے فلٹر اور
   ٹول باکس کے حفاظتی ضابطے میں فرق بیان کریں اور ایک ایسی صورتِ حال بتائیں جس میں خاص طور پر ٹول باکس کا حفاظتی ضابطہ درکار ہو۔

---

## متعلقہ: اسکلز

ٹول باکس **ٹولز** (یعنی وہ چیزیں جنہیں ایجنٹ استعمال کر سکتا ہے)جبکہ ایک **اسکل** شیئر کرتا ہے **ہدایات** (یعنی معلومات کے طریقۂ کار کا ورژن شدہ پیکیج جس کی ایجنٹ پیروی کرتا ہے). [سبق 14](../lesson-14-memory-and-skills/README.md) (پیش نظارہ) دونوں کا موازنہ کرتا ہے اور اسکل بنانے اور اس کے ورژن بنانے کا طریقہ دکھاتا ہے۔

---

## وسائل

- [Foundry میں ٹول باکس بنائیں، آزمائیں اور تعینات کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ٹول کیٹلاگ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry فراہم کنندہ (ٹولز)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [حفاظتی ضوابط کا جائزہ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code میں Foundry کے ساتھ شروعات کریں (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service میں پرامپٹ ایجنٹس](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [پرامپٹ ایجنٹس کے ساتھ Microsoft Copilot harness استعمال کریں (پیش نظارہ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness کا اعلان اور ہوسٹڈ ایجنٹ کی لچک](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio میں Microsoft Copilot harness سے چلنے والے ایجنٹس](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot کے لیے اعلانیہ اور کسٹم انجن ایجنٹس کا موازنہ کریں](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service کے ساتھ Microsoft Agent Framework کا انضمام](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**پچھلا:** [سبق 5 — پروڈکشن میں ہوسٹ کیے گئے ایجنٹس](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **اگلا:** [سبق 7 — ملٹی ایجنٹ اور A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->