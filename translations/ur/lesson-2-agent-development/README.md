# سبق 2: ایجنٹ کی تیاری

سبق 1 میں آپ نے آن بورڈنگ کے سوالات کو ٹولز سے منسلک کیا تھا۔ یہاں آپ اپنا پہلا مقامی ایجنٹ کنفیگر کریں گے، ملازمین کی ڈائریکٹری سے جواب کی تصدیق کریں گے، اور دیکھیں گے کہ ایک کوآرڈینیٹر درخواست کو کسی ماہر ایجنٹ کے حوالے کیسے کرتا ہے۔

## ٹولز اور سیٹ اپ کی ہدایات

### Microsoft Foundry

نمونے آپ کے Python عمل میں چلتے ہیں اور [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) کو ماڈل اِنفرنس اور ہوسٹ کردہ ٹولز کے لیے استعمال کرتے ہیں۔ ان کا DevUI کھولنے سے ایجنٹ تعینات نہیں ہوتا۔ پیغامات بھیجنے اور فائلیں محفوظ کرنے پر اخراجات آ سکتے ہیں۔

### OpenAI ماڈلز

اس کورس میں ایجنٹ کے کوڈ کے نمونے، [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

کی مدد سے OpenAI ماڈلز استعمال کرنے کے لیے ترتیب دیے گئے ہیں۔ [Microsoft Foundry کے وسائل سیٹ اپ کریں](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) کو تعینات کرنے کے لیے `gpt-5.1` چیٹ کے لیے۔ کوڈنگ کی درخواستوں کے لیے اسی پروجیکٹ میں `gpt-5-codex` کو بھی تعینات کریں۔ **تعیناتی کے نام**, نوٹ کریں؛ ضروری نہیں کہ یہ ماڈل کے نام بھی ہوں۔

### Microsoft Agent Framework

جیسا کہ پہلے بتایا گیا ہے، ہم [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) کو اپنے AI ایجنٹس بنانے اور ان کے کاموں کی ترتیب دینے، دونوں کے لیے استعمال کریں گے۔

ریپوزٹری کی مرکزی ڈائریکٹری سے، **Python 3.12 یا اس کے بعد کا ورژن** استعمال کرتے ہوئے ایک ورچوئل ماحول بنائیں اور اسے فعال کریں۔ پھر کورس کے متعین پیکیجز انسٹال کریں:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure سے تصدیق کریں

ایجنٹس Microsoft Foundry سے تصدیق کے لیے آپ کے Azure CLI اسناد استعمال کرتے ہیں
(`AzureCliCredential`)، اس لیے کوئی بھی نمونہ چلانے سے پہلے آپ کو سائن اِن کرنا ہوگا:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

یقینی بنائیں کہ آپ کے اکاؤنٹ کو Foundry پروجیکٹ میں **Foundry User** کا کردار حاصل ہے تاکہ وہ ایجنٹس بنا
اور ٹیسٹ کر سکے۔ پہلے اس کردار کو **Azure AI User**; کہا جاتا تھا؛ اس کی رول ID اور بنیادی
اجازتیں تبدیل نہیں ہوئیں۔ مزید دیکھیں: [Foundry میں کردار پر مبنی رسائی کا کنٹرول](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
اگر نام کی تبدیلی کے دوران پورٹل اب بھی پرانا نام دکھا رہا ہو۔

### .env متغیرات سیٹ اپ کریں

اس کورس کے کوڈ نمونے چلانے کے لیے، آپ کو اس پروجیکٹ کی مرکزی ڈائریکٹری میں ایک `.env` فائل 

بنانا ہوگی۔ `.env.example` آسانی کے لیے، آپ فراہم کردہ

```bash
cp .env.example .env
``` 

فائل نقل کر سکتے ہیں:

| متغیر | اس کی وضاحت | یہ کہاں ملے گا |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | آپ کے Foundry **پروجیکٹ کا** اینڈپوائنٹ، جس کا اختتام `/api/projects/<project>` | Foundry پورٹل → آپ کا پروجیکٹ → **جائزہ** → *اینڈپوائنٹس* |
| `FOUNDRY_MODEL` | ماڈل کی تعیناتی کا وہ نام جس پر آپ کے ایجنٹس چلتے ہیں (مثلاً `gpt-5.1`) | Foundry پورٹل → **ماڈلز + اینڈپوائنٹس** |
| `FOUNDRY_CODING_MODEL` | کوڈنگ کے لیے استعمال ہونے والی تعیناتی (ڈیفالٹ طور پر `gpt-5-codex`) | اسی پروجیکٹ → **ماڈلز + اینڈپوائنٹس** |

### ملازمین کا ویکٹر اسٹور بنائیں

ملازمین کا ایجنٹ، ہینڈ آف ورک فلو اور سبق 3، ایک ایسی ملازمین کی ڈائریکٹری میں تلاش کرتے ہیں جو
Microsoft Foundry **ویکٹر اسٹور**. میں موجود ہوتی ہے۔ اسے ایک بار بنائیں اور اس کی دکھائی گئی ID اپنے `.env`
میں بطور `VECTOR_STORE_ID` (محفوظ کریں۔ اسے ریپوزٹری کی مرکزی ڈائریکٹری سے چلائیں تاکہ اسے آپ کا `.env`):

```bash
python setup_vector_store.py
```

دونوں سیٹ اپ کے طریقے ایک ہی [`data/employees.md`](../data/employees.md) اپ لوڈ کرتے ہیں، مگر صرف ایک طریقہ چلائیں۔ اگر آپ اپنا اسٹوریج اکاؤنٹ استعمال کرتے ہیں تو [فائل تلاش کرنے کی اجازتیں](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)بھی چیک کریں، بشمول **Storage Blob Data Contributor** جو اپ لوڈز کے لیے درکار ہے۔

### نمونہ چلائیں

ہر ایجنٹ اپنا مقامی DevUI چلاتا ہے۔ مثال کے طور پر:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

کھولیں `http://localhost:8090`. اگر DevUI بیئرر ٹوکن مانگے تو ٹرمینل سے **مقامی DevUI ٹوکن** چسپاں کریں، اپنے Azure یا GitHub اسناد نہیں۔ “Who manages the AI Engineering Team?” پوچھیں اور جواب کی تصدیق [`data/employees.md`](../data/employees.md)کے مقابلے میں کریں۔ سرور روکنے کے لیے Ctrl+C دبائیں۔ سبق 3 کے لیے ویکٹر اسٹور دوبارہ استعمال کریں؛ کورس مکمل کرنے پر اسے اور اپ لوڈ کی گئی فائل کو پروجیکٹ سے ہٹا دیں۔

## اس سبق کے ایجنٹس

ہر نمونہ Microsoft Agent Framework کے ساتھ بنایا گیا ایک خودمختار ایجنٹ ہے۔ یہ سب مل کر
ان منظرناموں کو نافذ کرتے ہیں جنہیں آپ نے [سبق 1](../lesson-1-agent-design/README.md):

| نمونہ | سبق 1 کا منظرنامہ | استعمال شدہ ٹول | پورٹ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | منظرنامہ 1 — ملازمین کی تلاش | Foundry کی ہوسٹ کردہ **فائل تلاش** ویکٹر اسٹور میں | 8090 |
| `task-recommendation-agent.py` | منظرنامہ 2 — کام کی تجویز | **GitHub MCP** سرور (ہوسٹ کردہ MCP ٹول) | 8095 |
| `azure-learning-agent.py` | منظرنامہ 3 — کوڈ اسسٹنٹ (تحقیق) | **Microsoft Learn MCP** سرور (ہوسٹ کردہ MCP ٹول) | 8092 |
| `coding-agent.py` | منظرنامہ 3 — کوڈ اسسٹنٹ (کوڈ) | کوڈنگ ماڈل براہِ راست؛ کوئی Code Interpreter ٹول نہیں | 8093 |
| `learning-recommendation-agent.py` | معاون ایجنٹ | Learn MCP + استدلال | 8091 |
| `agent-orchestration.py` | لوگوں، سیکھنے اور کوڈنگ سے متعلق سوالات کو درست جگہ بھیجتا ہے (GitHub کو کال نہیں کرتا) | کثیر ایجنٹ **ہینڈ آف** آرکیسٹریشن | 8094 |

ہینڈ آف آزمانے کے لیے، `python lesson-2-agent-development/agent-orchestration.py` شروع کریں اور پورٹ 8094 کھولیں۔ “Show me a Python example of an HTTP-triggered Azure Function.” پوچھیں۔ دیکھیں کہ پہلے ٹرائیج دستاویزات کے لیے درخواست سیکھنے والے ایجنٹ کو، پھر کوڈ کے نمونے کے لیے کوڈنگ ایجنٹ کو بھیجتا ہے۔ خود کوڈ چلانے سے پہلے تیار کردہ کوڈ کا جائزہ لیں۔

> **کام کی تجویز دینے والے ایجنٹ کے بارے میں نوٹ.** `task-recommendation-agent.py` کو
> `GITHUB_PERSONAL_ACCESS_TOKEN` آپ کے `.env` (میں درکار ہے۔ اسے یہاں بنائیں:
> <https://github.com/settings/personal-access-tokens/new>). یہ آپ کے بتائے ہوئے ریپوزٹری میں ڈویلپر کی حالیہ
> GitHub کمٹس اور کھلے مسائل پڑھتا ہے۔ مختصر مدت کے لیے ایک محدود دائرۂ اختیار والا
> صرف پڑھنے کی اجازتوں والا ٹوکن استعمال کریں، جسے صرف مطلوبہ ریپوزٹریز تک رسائی ہو: **Contents** اور **Issues** کی اجازتیں۔
> ایجنٹ ٹوکن کو Foundry کے ذریعے GitHub تک پہنچاتا ہے۔ اسے DevUI میں چسپاں نہ کریں۔

ان عمل کے اندر چلنے والے ایجنٹس کا Foundry میں ورژن شدہ وسائل سے موازنہ کرنے کے لیے، آگے [محفوظ کردہ پرامپٹ ایجنٹ اور Microsoft Copilot ہارنس کی مثالوں](./saved-agents/README.md)پر جائیں۔ صارف کو ٹائپ کرنے کے بجائے ایجنٹ سے بات کرنے دینے کے لیے دیکھیں: [سبق 11: صوتی ایجنٹس](../lesson-11-voice-agents/README.md).

## وسائل

- [Foundry Agent Service کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service میں پرامپٹ ایجنٹس](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [پرامپٹ ایجنٹس کے ساتھ Microsoft Copilot ہارنس استعمال کریں (پیش منظر)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ہارنس کا اعلان اور ہوسٹ کردہ ایجنٹ کی مضبوطی](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio میں Microsoft Copilot ہارنس سے تقویت یافتہ ایجنٹس](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot کے لیے اعلانیہ اور کسٹم انجن ایجنٹس کا موازنہ کریں](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework کا Foundry Agent Service کے ساتھ انضمام](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry میں کردار پر مبنی رسائی کا کنٹرول](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->