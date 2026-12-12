# سبق 14: Foundry ایجنٹس کے لیے طویل مدتی یادداشت اور دوبارہ قابلِ استعمال مہارتیں (پیش نظارہ)

> **حیثیت: پیش نظارہ۔ 10 دسمبر 2026 کو سیکھنے کے مواد کی جانچ کی گئی.** یادداشت کے اسٹورز، یادداشت کی تلاش کا ٹول، Foundry
> مہارتیں اور Microsoft Copilot ہارنس سبھی پیش نظارہ خصوصیات ہیں۔ نام، حدود اور خطے
> تبدیل ہو سکتے ہیں۔ دیکھیے [Microsoft Azure پیش نظارہ کے اضافی استعمال کی شرائط](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## آپ کیا سیکھیں گے

- کیسے ایک **یادداشت کا اسٹور** مختلف گفتگوؤں میں صارف کے بارے میں معلومات محفوظ رکھتا ہے، اور یہ کس طرح مختلف ہے
  گفتگو کے ذخیرے سے جو [سبق 5](../lesson-5-hosted-agents-production/README.md).
- یادداشت کو فی صارف محدود کرنے، یادداشت کی تلاش کے ٹول کے ذریعے اسے ایجنٹ کے ساتھ منسلک کرنے، اور کسی
  صارف کی یادداشتیں حذف کرنے کا طریقہ۔
- کیسے ایک **مہارت** (ورژن شدہ `SKILL.md` پیکیج)بنائیں، ورژن 2 شائع کریں، اور ایک مخصوص
  ورژن کو ایجنٹ کے ساتھ منسلک کریں۔
- مہارتیں ان ٹولز اور MCP سرورز سے کس طرح مختلف ہیں جن پر آپ نے اختیار قائم کیا تھا [سبق 6](../lesson-6-toolbox/README.md).

## پیشگی تقاضے

| ضرورت | تفصیل |
|------|--------|
| Foundry پروجیکٹ | ایسے خطے میں Microsoft Foundry پروجیکٹ جو یادداشت کو سپورٹ کرتا ہو (اور مہارت منسلک کرنے کے مرحلے کے لیے Copilot ہارنس)۔ میں [ذرائع](#sources). |
| کردار | پروجیکٹ پر Foundry User |
| چیٹ ماڈل | ایک `gpt-5.1` ڈیپلائمنٹ (`FOUNDRY_MODEL`) |
| ایمبیڈنگ ماڈل | اسی پروجیکٹ میں ایمبیڈنگ ڈیپلائمنٹ (`MEMORY_EMBEDDING_MODEL`)۔ Learn کی مثال میں استعمال ہوتا ہے `text-embedding-3-small`۔ انتخاب سے پہلے ماڈل کی ریٹائرمنٹ کا شیڈول دیکھیں۔ |
| ٹولز | Python 3.12 یا بعد کا ورژن، Azure CLI میں سائن ان (`az login`), `azd` 1.40.2 یا اس کے بعد کا ورژن، اس کے ساتھ `azure.ai.skills` 1.0.1 ایکسٹینشن |
| پیکیجز | `pip install -r requirements.txt` (استعمال کرتا ہے `azure-ai-projects` 2.11.0) |
| لاگت | ایمبیڈنگ ڈیپلائمنٹ، ماڈل کالز اور یادداشت سے معلومات اخذ کرنے کے اخراجات بل کیے جاتے ہیں۔ گنجائش کم رکھیں اور آخر میں وسائل صاف کریں۔ |

## 1. تصورات

### یادداشت بمقابلہ گفتگو کی تاریخ

| | گفتگو کا ذخیرہ (سبق 5) | یادداشت کا اسٹور (یہ سبق، پیش نظارہ) | وہ تاریخ جو آپ خود محفوظ کرتے ہیں |
|---|---|---|---|
| محفوظ رکھتا ہے | ایک گفتگو کا ہر موڑ | اخذ کردہ صارف کی معلومات، خلاصے اور سیکھی ہوئی ہدایات | جو بھی آپ ڈیزائن کریں |
| مدت | ایک گفتگو | گفتگوؤں میں، ایک `scope` | جب تک آپ اسے حذف نہ کریں |
| معلومات اخذ کرنا | کوئی نہیں (دوبارہ چلانا) | چیٹ ماڈل خودکار طور پر کرتا ہے، پھر تلاش کے لیے ایمبیڈ کیا جاتا ہے | آپ لکھتے ہیں |
| ضروریات | گفتگو کی ID | چیٹ ماڈل، ایمبیڈنگ ماڈل، فی صارف دائرۂ کار | ایک ڈیٹابیس اور بازیافت کا کوڈ |
| حذف کرنا | گفتگو حذف کریں | `delete_scope` ایک صارف کے لیے، یا اسٹور حذف کریں | آپ کا کوڈ |

یادداشت اُن حقائق کے لیے استعمال کریں جو ایجنٹ نے *سیکھے* کسی شخص کے بارے میں۔ منظم شدہ
کمپنی کی معلومات کے لیے Foundry IQ یا AI Search، اور صارف کی اپنی دستاویزات کے لیے فائل تلاش استعمال کریں۔

### مہارتیں بمقابلہ ٹولز بمقابلہ MCP

| | ٹول یا MCP سرور ([سبق 6](../lesson-6-toolbox/README.md)) | مہارت (یہ سبق، پیش نظارہ) |
|---|---|---|
| یہ کیا ہے | ایک قابلِ طلب اختتامی نقطہ جو *کرتا* ہے | ایک فولڈر جس میں ایک `SKILL.md` موجود ہے، جو ماڈل کو بتاتا ہے *کہ کیسے* کچھ کرنا ہے |
| ورژننگ | ٹول باکس کے ورژنز | غیر متغیر مہارت کے ورژنز اور ایک قابلِ تبدیلی ڈیفالٹ |
| کوڈ چلاتا ہے | ہاں، سرور پر | نہیں، یہ ہدایات ہیں (اور اختیاری حوالہ جاتی فائلیں) |

کسی مہارت کو Microsoft Copilot ہارنس استعمال کرنے والے پرامپٹ ایجنٹ پر مخصوص کیا جا سکتا ہے (پیش نظارہ)، منسلک کیا جا سکتا ہے
کسی ٹول باکس سے، یا ایجنٹ پروجیکٹ میں ڈاؤن لوڈ کیا جا سکتا ہے۔

## 2. یادداشت

### ایمبیڈنگ ڈیپلائمنٹ بنائیں

یادداشت کے اسٹور کو ایمبیڈنگ ڈیپلائمنٹ درکار ہے۔ اپنے Foundry اکاؤنٹ میں ایک بنائیں (ڈیپلائمنٹس اکاؤنٹ میں ہوتے ہیں
سبسکرپشن میں نہیں)۔ اس سبق کے لیے گنجائش 1 کافی ہے۔ اگر `Standard` دستیاب نہ ہو
آپ کے خطے میں، استعمال کریں `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### ماحول ترتیب دیں

کاپی کریں `.env.example`، اس میں اپنی معلومات بھریں، اور اسے ایکسپورٹ کریں۔ ایک سیشن کی مثال:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### اسٹور اور ایجنٹ بنائیں، پھر ڈیمو چلائیں

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` یادداشت کا اسٹور بناتا ہے (`MemoryStoreDefaultDefinition` آپ کے چیٹ اور ایمبیڈنگ ماڈلز کے ساتھ،
صارف پروفائل اور چیٹ کا خلاصہ فعال رکھ کر) اور ایک پرامپٹ ایجنٹ جس میں `MemorySearchPreviewTool`موجود ہے۔ ٹول کا
دائرۂ کار `{{$userId}}`ہے، جسے Foundry ہر کال پر بھیجے گئے `x-memory-user-id` ہیڈر سے پُر کرتا ہے۔

`demo` تین گفتگوئیں چلاتا ہے:

1. Alice کہتی ہے کہ وہ سبزی خور ہے، ڈارک روسٹ کافی پسند کرتی ہے اور Python میں کام کرتی ہے۔
2. اسکرپٹ انتظار کرتی ہے **ایک بار** (ڈیفالٹ 70 سیکنڈ) کیونکہ معلومات اخذ کرنے کا عمل غیر ہم وقتی ہے اور تاخیر کے بعد یکجا کیا جاتا ہے
   `update_delay`.
3. Alice کی بالکل نئی گفتگو میں پوچھا جاتا ہے کہ کیا آرڈر کرنا چاہیے۔ ایجنٹ کو اس کی معلومات یاد آ جاتی ہیں۔
4. Bob کی نئی گفتگو میں یہی سوال پوچھا جاتا ہے۔ ایجنٹ کو اس کے بارے میں کچھ معلوم نہیں۔

مشاہدہ شدہ آؤٹ پٹ (مختصر کیا گیا):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### صارف کی یادداشتیں دیکھیں اور حذف کریں

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

پانچ آئٹمز میں پروفائل کی معلومات، گفتگو کا خلاصہ اور دو *طریقۂ کار سے متعلق* آئٹمز (سیکھی گئی
ہدایات)شامل تھیں۔ طریقۂ کار کی یادداشت پہلے سے فعال ہوتی ہے، اس لیے اپنی درج کردہ معلومات سے زیادہ کی توقع رکھیں۔

### رازداری اور حفاظت

- یادداشت کے اسٹورز میں ذاتی معلومات ہوتی ہیں۔ صارفین کو بتائیں کہ کیا محفوظ کیا جاتا ہے اور انہیں اسے حذف کرنے کا طریقہ دیں
  (`delete_scope` فی صارف؛ اسٹور حذف کرنا ناقابلِ واپسی ہے).
- استعمال کریں `user_profile_details` حساس معلومات کو خارج رکھنے کے لیے، اور `default_ttl_seconds` (تخلیق کے وقت ترتیب دیں)
  خودکار میعاد ختم ہونے کے لیے۔
- پرامپٹ انجیکشن سے یادداشت میں زہریلا مواد شامل ہو سکتا ہے۔ Content Safety استعمال کریں اور مخالفانہ حالات میں جانچ کریں۔
- حدود: فی اسٹور 100 دائرۂ کار اور فی دائرۂ کار 10,000 یادداشتیں۔ VNet کے ساتھ معاونت نہیں۔

## 3. مہارتیں

اس فولڈر میں مہارت کے دو ورژن ہیں `skills/dev-onboarding/v1` اور `v2`۔ ورژن 2 ایک
لازمی سکیورٹی تربیت کا مرحلہ شامل کرتا ہے۔ ہر فولڈر میں ایک `SKILL.md` موجود ہے، جس میں `name` اور `description` فرنٹ
میٹر شامل ہیں (دونوں میں اقتباس کے نشان نہیں؛ نام چھوٹے حروف، ہندسوں اور ہائفنز پر مشتمل ہو، زیادہ سے زیادہ 64 حروف).

### azd کے ساتھ

کمانڈ گروپ `azd ai skill` (واحد)ہے۔ فرنٹ میٹر کا `name` مہارت کے نام کے برابر ہونا
لازمی ہے، اس لیے فولڈر کی ایسی نقل استعمال کریں جس کا `name` آپ کی بنائی ہوئی مہارت سے مطابقت رکھتا ہو۔

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` کسی موجودہ ورژن کو کبھی تبدیل نہیں کرتا؛ اگلا ورژن بناتا ہے۔ `--set-default-version` تبدیل کرتا ہے
رول بیک کے لیے ڈیفالٹ۔

### SDK کے ساتھ

`manage_skill.py` استعمال کرتا ہے `project.beta.skills`۔ یہ فولڈر کو زپ کرتا ہے (جس میں `SKILL.md` آرکائیو کے
روٹ پر ہو)، نام کی جانچ کرتا ہے اور اسے اپ لوڈ کرتا ہے۔

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

ورژن اپ لوڈ کرنے سے وہ ڈیفالٹ بھی بن گیا، اس لیے رول بیک کرنے کے لیے `default` چلائیں۔

### ایجنٹ سے منسلک کریں اور سوال پوچھیں

منسلک کرنے کے لیے ایسے خطے اور پروجیکٹ کی ضرورت ہے جو Microsoft Copilot ہارنس کو سپورٹ کرتے ہوں (پیش نظارہ)۔ ایک
ورژن مخصوص کریں تاکہ ڈیفالٹ تبدیل ہونے پر ایجنٹ کا ورژن نہ بدلے:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

جواب نے مہارت کی چیک لسٹ پر عمل کیا، جس میں ورژن 2 کا سکیورٹی مرحلہ بھی شامل تھا۔ ہارنس ایجنٹس
صرف اپنے ایجنٹ اختتامی نقطے کے ذریعے قابلِ رسائی ہوتے ہیں اور ہر کال پر گفتگو درکار ہوتی ہے، جسے
`ask` سنبھالتا ہے۔

## 4. صفائی کریں

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API کے ذریعے مہارت کا ایجنٹ حذف کریں (`force`)، پھر ایمبیڈنگ ڈیپلائمنٹ حذف کریں:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## مسائل کا ازالہ

| علامت | حل |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | استعمال کریں `--sku-name GlobalStandard`. |
| Alice کا دوسرا سیشن معلومات یاد نہیں کرتا | معلومات اخذ کرنے کا عمل غیر ہم وقتی ہے۔ اس سے زیادہ انتظار کریں `MEMORY_UPDATE_DELAY`، یا اضافہ کریں `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` توثیق کی خرابی کے ساتھ ناکام ہوتا ہے | azd اپنا الگ سائن ان رکھتا ہے: چلائیں `azd auth login`۔ SDK اسکرپٹ استعمال کرتی ہے `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | استعمال کریں `get_openai_client(agent_name=...)` بطور `manage_skill.py ask` بھی یہی کرتا ہے۔ |
| `conversation parameter is required` | پہلے گفتگو بنائیں اور اس کی ID فراہم کریں۔ |
| مہارت کا اپ لوڈ مسترد ہو گیا | بغیر اقتباس کے `name` اور `description`، نام مہارت کے نام کے برابر ہو، زیادہ سے زیادہ 512 فائلیں۔ |

## کیا تصدیق کی گئی

**براہِ راست (10 دسمبر 2026، عارضی پروجیکٹ، North Central US):** ایمبیڈنگ ڈیپلائمنٹ بنانا،
یادداشت کا اسٹور اور ایجنٹ؛ ایک صارف کے لیے گفتگوؤں میں یادداشت واپس حاصل کرنا اور دوسرے صارف سے علیحدگی؛
`search_memories`, `delete_scope`، اسٹور اور ایجنٹ حذف کرنا؛ SDK سے مہارت بنانا، دوسرا ورژن، فہرست،
ورژنز، ڈیفالٹ تبدیل کرنا، Copilot ہارنس ایجنٹ سے منسلک کرنا، ایک `ask`، اور حذف کرنا؛ ایمبیڈنگ
ڈیپلائمنٹ حذف کرنا۔

**براہِ راست تصدیق نہیں کی گئی:** کی `azd ai skill` کمانڈز (آزمائشی ماحول میں azd کی توثیق ناکام ہوئی
اس لیے ان کی صرف CLI ہیلپ کے مقابلے میں آف لائن جانچ کی گئی), `azd ai skill download`، اور
کسی ٹول باکس سے مہارت منسلک کرنا۔

**آف لائن:** `tests/test_memory_and_skills.py` مہارت کے فرنٹ میٹر اور ورژنز، README
کمانڈز اور نمونہ مددگاروں کی جانچ کرتا ہے، نیٹ ورک کے بغیر۔

## ذرائع

- [Foundry Agent Service میں یادداشت](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [یادداشت بنائیں اور استعمال کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [مہارتیں](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ہارنس کے ساتھ ٹولز اور مہارتیں استعمال کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ماڈل ریٹائرمنٹ کا شیڈول](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills فارمیٹ](https://agentskills.io)

## اگلے اقدامات

واپس جائیں [سبق 5](../lesson-5-hosted-agents-production/README.md) گفتگو کے ذخیرے کے لیے، یا
جائیں [سبق 6](../lesson-6-toolbox/README.md) ٹولز پر اختیار قائم کرنے اور مہارتوں کو ٹول باکس سے منسلک کرنے کے لیے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->