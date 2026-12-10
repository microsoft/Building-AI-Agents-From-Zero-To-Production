# سبق 2: ایجنٹ کی تیاری

"Building AI Agent from Zero to Production Course" کے دوسرے سبق میں خوش آمدید!

اس سبق میں ہم ان موضوعات کا احاطہ کریں گے:

- اپنے AI ایجنٹس بنانے کے ٹولز
  
- ترقیاتی وسائل کے لیے سیٹ اپ کی ہدایات

- AI ایجنٹ کی تیاری کے بہترین طریقے
  
- اپنے AI ایجنٹس بنانے کے کوڈ کی مرحلہ وار وضاحت
  
آئیے سب سے پہلے ان ٹولز پر نظر ڈالتے ہیں جو ہم اپنے AI ایجنٹس بنانے کے لیے استعمال کریں گے۔

## ٹولز اور سیٹ اپ کی ہدایات

### Microsoft Foundry

بڑے زبان کے ماڈلز تک رسائی کے لیے (LLMs) ہم استعمال کریں گے [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry)Foundry استعمال کرنے کے اخراجات ہیں، لہٰذا اگر آپ کو پہلے سے رسائی حاصل نہیں ہے تو براہِ کرم اکاؤنٹ سیٹ اپ کی ہدایات پر عمل کریں۔

### OpenAI ماڈلز

اس کورس میں ایجنٹ کے کوڈ کے نمونے OpenAI ماڈلز استعمال کرنے کے لیے [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

Foundry کے ذریعے ماڈل تعینات کرنے کا طریقہ جاننے کے لیے یہ رہنما استعمال کریں: [Foundry پورٹل میں Microsoft Foundry ماڈلز تعینات کریں](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

GPT-5 سیریز کا ایک ماڈل منتخب کریں (مثال کے طور پر `gpt-5.1`) اس کورس کے لیے۔ GPT-4o اور GPT-4.1 جیسے ریٹائر ہونے والے ماڈلز سے گریز کریں، جن کی سروس 2026 میں ختم ہو جائے گی۔

### Microsoft Agent Framework

جیسا کہ پہلے بتایا گیا ہے، ہم [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) اپنے AI ایجنٹس بنانے اور ان کی آرکیسٹریشن، دونوں کے لیے استعمال کریں گے۔

آپ کو درکار ہوگا **Python 3.12 یا اس کے بعد کا ورژن**. Microsoft Agent Framework اور دیگر مطلوبہ پیکیجز انسٹال کرنے کے لیے، اس پروجیکٹ کی روٹ ڈائریکٹری میں رہتے ہوئے درج ذیل کمانڈ چلائیں:

```bash
pip install -r requirements.txt
```

### Azure سے تصدیق کریں

ایجنٹس Microsoft Foundry سے تصدیق کے لیے آپ کے Azure CLI اسناد استعمال کرتے ہیں
(`AzureCliCredential`)، اس لیے کوئی بھی نمونہ چلانے سے پہلے آپ کو سائن ان کرنا ہوگا:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

یقینی بنائیں کہ آپ کے اکاؤنٹ کو Foundry **Azure AI User** کا کردار (یا اس کے مساوی کردار) پروجیکٹ پر حاصل ہے
تاکہ وہ ماڈل اور ایجنٹ APIs کو کال کر سکے۔

### .env متغیرات سیٹ اپ کریں

اس کورس کے کوڈ نمونے چلانے کے لیے، آپ کو اس پروجیکٹ کی روٹ ڈائریکٹری میں ایک `.env` فائل بنانی ہوگی۔ 

اسے آسان بنانے کے لیے، آپ فراہم کردہ `.env.example` فائل نقل کر سکتے ہیں:

```bash
cp .env.example .env
``` 

پھر وہ دو متغیر پُر کریں جنہیں ایجنٹس پڑھتے ہیں (یہ `FoundryChatClient` خود بخود حاصل کر لیتا ہے
خودکار طور پر):

| متغیر | اس کی وضاحت | یہ کہاں ملے گا |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | آپ کا Foundry **پروجیکٹ** اینڈپوائنٹ، جس کا اختتام `/api/projects/<project>` | Foundry پورٹل → آپ کا پروجیکٹ → **جائزہ** → *اینڈپوائنٹس* |
| `FOUNDRY_MODEL` | ماڈل کی تعیناتی کا نام جس پر آپ کے ایجنٹس چلتے ہیں (مثال کے طور پر `gpt-5.1`) | Foundry پورٹل → **Models + endpoints** |

### ملازمین کا ویکٹر اسٹور بنائیں

ایک نمونہ — **Employee Search Agent** — ایک ملازم ڈائریکٹری میں تلاش کرتا ہے جو
Microsoft Foundry **ویکٹر اسٹور میں محفوظ ہے**. اسے ایک بار بنائیں اور اس کی دکھائی گئی ID اپنے `.env`
میں بطور `VECTOR_STORE_ID` (کے ذریعے چلائیں، تاکہ وہ آپ کی `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### ایک نمونہ چلائیں

ہر ایجنٹ اپنا مقامی DevUI چلاتا ہے۔ مثال کے طور پر:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

پھر دکھایا گیا `http://localhost:<port>` URL اپنے براؤزر میں کھولیں تاکہ ایجنٹ سے بات چیت کر سکیں۔

## اس سبق کے ایجنٹس

ہر نمونہ Microsoft Agent Framework کے ساتھ بنایا گیا ایک خودمختار ایجنٹ ہے۔ یہ سب مل کر
ان منظرناموں کو نافذ کرتے ہیں جنہیں آپ نے [سبق 1](../lesson-1-agent-design/README.md):

| نمونہ | سبق 1 کا منظرنامہ | استعمال ہونے والا ٹول | پورٹ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | منظرنامہ 1 — ملازم کی تلاش | Foundry پر ہوسٹ کیا گیا **فائل تلاش** ویکٹر اسٹور پر | 8090 |
| `task-recommendation-agent.py` | منظرنامہ 2 — کام کی تجویز | **GitHub MCP** سرور (ہوسٹ کیا گیا MCP ٹول) | 8095 |
| `azure-learning-agent.py` | منظرنامہ 3 — کوڈ اسسٹنٹ (تحقیق) | **Microsoft Learn MCP** سرور (ہوسٹ کیا گیا MCP ٹول) | 8092 |
| `coding-agent.py` | منظرنامہ 3 — کوڈ اسسٹنٹ (کوڈ) | **Code Interpreter** | 8093 |
| `learning-recommendation-agent.py` | معاون ایجنٹ | Learn MCP + استدلال | 8091 |
| `agent-orchestration.py` | منظرناموں کو آپس میں جوڑتا ہے | کثیر ایجنٹ **ہینڈ آف** آرکیسٹریشن | 8094 |

> **Task Recommendation Agent کے بارے میں نوٹ.** `task-recommendation-agent.py` کو درکار ہے
> `GITHUB_PERSONAL_ACCESS_TOKEN` آپ کے `.env` (یہاں ایک بنائیں
> <https://github.com/settings/personal-access-tokens/new>)۔ یہ ایک ڈویلپر کی حالیہ
> GitHub سرگرمی پڑھتا ہے اور اس سے میل کھاتے 1–3 کھلے مسائل تجویز کرتا ہے — بالکل منظرنامہ 2 کے ڈیزائن کے مطابق۔
> یہ واحد نمونہ ہے جو GitHub کو کال کرتا ہے؛ باقی نمونوں کے لیے صرف آپ کا Foundry پروجیکٹ درکار ہے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->