# سبق 2: ایجنٹ کی تیاری

سبق 1 میں آپ نے آن بورڈنگ کے سوالات کو ٹولز سے جوڑا تھا۔ یہاں آپ اپنا پہلا مقامی ایجنٹ ترتیب دیں گے، ملازمین کی ڈائریکٹری کے ذریعے ایک جواب کی تصدیق کریں گے، اور دیکھیں گے کہ کوآرڈینیٹر کسی درخواست کو ماہر ایجنٹ کے حوالے کیسے کرتا ہے۔

## ٹولز اور سیٹ اپ کی ہدایات

### Microsoft Foundry

نمونے آپ کے Python عمل میں چلتے ہیں اور استعمال کرتے ہیں [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ماڈل کے تخمینے اور ہوسٹ کیے گئے ٹولز کے لیے۔ ان کا DevUI کھولنے سے کوئی ایجنٹ تعینات نہیں ہوتا۔ پیغامات بھیجنے اور فائلیں محفوظ کرنے پر اخراجات ہو سکتے ہیں۔

### OpenAI ماڈلز

اس کورس میں ایجنٹ کے کوڈ کے نمونے، OpenAI ماڈلز استعمال کرنے کے لیے ترتیب دیے گئے ہیں، بذریعہ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

عمل کریں [Microsoft Foundry کے وسائل ترتیب دیں](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) تعینات کرنے کے لیے `gpt-5.1` چیٹ کے لیے۔ کوڈنگ کی درخواستوں کے لیے، اسی پروجیکٹ میں `gpt-5-codex` بھی تعینات کریں۔ درج کریں **تعیناتی کے نام**, جن کا ماڈل کے ناموں جیسا ہونا ضروری نہیں۔

### Microsoft Agent Framework

جیسا کہ پہلے ذکر کیا گیا، ہم استعمال کریں گے [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) اپنے AI ایجنٹس بنانے اور ان کی ترتیب کاری، دونوں کے لیے۔

ریپوزٹری کی جڑ سے، ایک ورچوئل ماحول بنائیں **Python 3.12 یا اس کے بعد کا ورژن** اور اسے فعال کریں۔ پھر کورس کے متعین کردہ پیکیجز انسٹال کریں:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure سے تصدیق کریں

ایجنٹس Microsoft Foundry سے آپ کے Azure CLI اسناد کے ذریعے تصدیق کرتے ہیں
(`AzureCliCredential`)، اس لیے کوئی بھی نمونہ چلانے سے پہلے آپ کو سائن ان کرنا ہوگا:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

یقینی بنائیں کہ آپ کے اکاؤنٹ کو Foundry پروجیکٹ میں **Foundry User** کا کردار حاصل ہے، تاکہ وہ ایجنٹس تیار کر سکے
اور ان کی جانچ کر سکے۔ پہلے اس کردار کو یہ نام دیا جاتا تھا **Azure AI User**; ؛ اس کا کردار ID اور بنیادی
اجازتیں تبدیل نہیں ہوئی ہیں۔ دیکھیں [Foundry کے کردار پر مبنی رسائی کا کنٹرول](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
اگر نام کی تبدیلی کے مرحلے کے دوران پورٹل میں اب بھی پرانا نام دکھائی دے۔

### .env متغیرات ترتیب دیں

اس کورس میں کوڈ کے نمونے چلانے کے لیے، آپ کو ایک فائل بنانی ہوگی `.env` اس پروجیکٹ کی جڑ والی ڈائریکٹری میں۔ 

اسے آسان بنانے کے لیے، آپ فراہم کردہ فائل کی نقل بنا سکتے ہیں `.env.example` :

```bash
cp .env.example .env
``` 

تعیناتی کی یہ ترتیبات پُر کریں:

| متغیر | یہ کیا ہے | یہ کہاں ملے گا |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | آپ کے Foundry **پروجیکٹ کا** اینڈ پوائنٹ، جس کا اختتام `/api/projects/<project>` | Foundry پورٹل → آپ کا پروجیکٹ → **جائزہ** → *اینڈ پوائنٹس* |
| `FOUNDRY_MODEL` | ماڈل کی تعیناتی کا وہ نام جس پر آپ کے ایجنٹس چلتے ہیں (مثلاً `gpt-5.1`) | Foundry پورٹل → **ماڈلز + اینڈ پوائنٹس** |
| `FOUNDRY_CODING_MODEL` | کوڈنگ کے لیے استعمال ہونے والی تعیناتی (بطور طے شدہ ہے `gpt-5-codex`) | وہی پروجیکٹ → **ماڈلز + اینڈ پوائنٹس** |

### ملازمین کا ویکٹر اسٹور بنائیں

ملازم ایجنٹ، ہینڈ آف ورک فلو اور سبق 3، ایک ملازم ڈائریکٹری میں تلاش کرتے ہیں جو یہاں موجود ہوتی ہے:
Microsoft Foundry **ویکٹر اسٹور**. اسے ایک بار بنائیں اور اس کی ID نقل کر کے اپنے `.env`
میں بطور `VECTOR_STORE_ID` (ریپوزٹری کی جڑ سے چلائیں، تاکہ اسے آپ کی `.env`):

```bash
python setup_vector_store.py
```

سیٹ اپ کے دونوں طریقے ایک ہی [`data/employees.md`](../data/employees.md) نئے اسٹور پر اپ لوڈ کرتے ہیں؛ ان میں سے صرف ایک چلائیں۔ اگر آپ اپنا اسٹوریج اکاؤنٹ استعمال کرتے ہیں تو [فائل تلاش کی اجازتیں](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)بشمول **Storage Blob Data Contributor** اپ لوڈز کے لیے، چیک کریں۔

### ایک نمونہ چلائیں

ہر ایجنٹ اپنا مقامی DevUI چلاتا ہے۔ مثال کے طور پر:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

کھولیں `http://localhost:8090`. اگر DevUI بیئرر ٹوکن مانگے تو ٹرمینل سے **مقامی DevUI ٹوکن** پیسٹ کریں، اپنے Azure یا GitHub اسناد نہیں۔ پوچھیں، ”AI Engineering Team کا مینیجر کون ہے؟“ اور جواب کی تصدیق یہاں درج معلومات سے کریں: [`data/employees.md`](../data/employees.md). سرور کو Ctrl+C سے روکیں۔ سبق 3 کے لیے ویکٹر اسٹور دوبارہ استعمال کریں؛ کورس مکمل ہونے پر اسے اور اپ لوڈ کی گئی فائل کو پروجیکٹ سے ہٹا دیں۔

## اس سبق کے ایجنٹس

ہر نمونہ Microsoft Agent Framework کے ساتھ بنایا گیا ایک خودمختار ایجنٹ ہے۔ یہ مل کر
آپ کے ڈیزائن کردہ منظرناموں کو نافذ کرتے ہیں [سبق 1](../lesson-1-agent-design/README.md):

| نمونہ | سبق 1 کا منظرنامہ | استعمال شدہ ٹول | پورٹ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | منظرنامہ 1 — ملازمین کی تلاش | Foundry پر ہوسٹ کردہ **فائل کی تلاش** ویکٹر اسٹور میں | 8090 |
| `task-recommendation-agent.py` | منظرنامہ 2 — کام کی سفارش | **GitHub MCP** سرور (ہوسٹ کردہ MCP ٹول) | 8095 |
| `azure-learning-agent.py` | منظرنامہ 3 — کوڈ اسسٹنٹ (تحقیق) | **Microsoft Learn MCP** سرور (ہوسٹ کردہ MCP ٹول) | 8092 |
| `coding-agent.py` | منظرنامہ 3 — کوڈ اسسٹنٹ (کوڈ) | کوڈنگ ماڈل براہِ راست؛ Code Interpreter ٹول کے بغیر | 8093 |
| `learning-recommendation-agent.py` | معاون ایجنٹ | Learn MCP + استدلال | 8091 |
| `agent-orchestration.py` | لوگوں، سیکھنے اور کوڈنگ سے متعلق سوالات کا رخ متعین کرتا ہے (GitHub کو کال نہیں کرتا) | کثیر ایجنٹ **ہینڈ آف** ترتیب کاری | 8094 |

ہینڈ آف آزمانے کے لیے، شروع کریں `python lesson-2-agent-development/agent-orchestration.py` اور پورٹ 8094 کھولیں۔ پوچھیں، ”HTTP-triggered Azure Function کی Python مثال دکھائیں۔“ دیکھیں کہ ٹرائیج دستاویزات کے لیے سیکھنے والے ایجنٹ کو، پھر کوڈ کے نمونے کے لیے کوڈنگ ایجنٹ کو درخواست کیسے سونپتا ہے۔ تیار کردہ کوڈ خود چلانے سے پہلے اس کا جائزہ لیں۔

> **کام کی سفارش کرنے والے ایجنٹ کے بارے میں نوٹ.** `task-recommendation-agent.py` کو ایک درکار ہے
> `GITHUB_PERSONAL_ACCESS_TOKEN` آپ کے `.env` (میں ایک بنائیں
> <https://github.com/settings/personal-access-tokens/new>). یہ ریپوزٹری میں ڈویلپر کی حالیہ
> GitHub کمٹس اور کھلے مسائل پڑھتا ہے۔ صرف پڑھنے کی اجازتوں والا مختصر مدت کے لیے کارآمد
> ٹوکن استعمال کریں، جسے **مواد** اور **مسائل** تک رسائی ہو، اور وہ صرف مطلوبہ ریپوزٹریز تک محدود ہو۔
> ایجنٹ ٹوکن کو Foundry کے ذریعے GitHub تک پہنچاتا ہے۔ اسے DevUI میں پیسٹ نہ کریں۔

ان عمل کے اندر چلنے والے ایجنٹس کا Foundry میں ورژن شدہ وسیلے سے موازنہ کرنے کے لیے، آگے بڑھیں [محفوظ کردہ پرامپٹ ایجنٹ اور Microsoft Copilot ہارنس کی مثالوں تک](./saved-agents/README.md)۔ صارف کو ٹائپ کرنے کے بجائے ایجنٹ سے بات کرنے دینے کے لیے، دیکھیں [سبق 11: صوتی ایجنٹس](../lesson-11-voice-agents/README.md).

## وسائل

- [Foundry Agent Service کا جائزہ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service میں پرامپٹ ایجنٹس](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [پرامپٹ ایجنٹس کے ساتھ Microsoft Copilot ہارنس استعمال کریں (پیش نظارہ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ہارنس کا اعلان اور ہوسٹ کردہ ایجنٹس کی مضبوطی](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio میں Microsoft Copilot ہارنس سے چلنے والے ایجنٹس](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot کے لیے اعلانیہ اور حسبِ ضرورت انجن والے ایجنٹس کا موازنہ کریں](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework کا Foundry Agent Service کے ساتھ انضمام](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry میں کردار پر مبنی رسائی کا کنٹرول](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->