# سبق 14: Foundry ایجنٹس کے لیے طویل مدتی حافظہ اور دوبارہ قابلِ استعمال مہارتیں (پیش نظارہ)

> **حیثیت: پیش نظارہ۔ معلومات کی آخری جانچ 10 دسمبر 2026 کو کی گئی.** حافظے کے اسٹورز، حافظہ تلاش کرنے کا ٹول، Foundry
> اسکلز اور Microsoft Copilot ہارنس سبھی پیش نظارہ خصوصیات ہیں۔ نام، حدود اور علاقے
> تبدیل ہو سکتے ہیں۔ دیکھیں [Microsoft Azure پری ویوز کے استعمال کی اضافی شرائط](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## آپ کیا سیکھیں گے

- کس طرح ایک **حافظے کا اسٹور** گفتگوؤں کے دوران صارف کے بارے میں حقائق محفوظ رکھتا ہے، اور یہ کس طرح مختلف ہے
  گفتگو کے ذخیرے سے جو آپ نے [سبق 5](../lesson-5-hosted-agents-production/README.md).
- حافظے کو فی صارف محدود کرنے، حافظہ تلاش کرنے کے ٹول کے ذریعے اسے ایجنٹ سے منسلک کرنے، اور
  صارف کے حافظے حذف کرنے کا طریقہ۔
- کس طرح ایک **اسکل** (ایک ورژن شدہ `SKILL.md` پیکیج)بنائیں، ورژن 2 شائع کریں، اور کسی مخصوص
  ورژن کو ایجنٹ سے منسلک کریں۔
- اسکلز اور ان ٹولز اور MCP سرورز میں فرق جن پر آپ نے اختیار قائم کیا تھا [سبق 6](../lesson-6-toolbox/README.md).

## پیشگی تقاضے

| ضرورت | تفصیل |
|------|--------|
| Foundry پروجیکٹ | ایسے علاقے میں Microsoft Foundry پروجیکٹ جو حافظے کو سپورٹ کرتا ہو (اور اسکل منسلک کرنے کے مرحلے کے لیے Copilot ہارنس)۔ Learn کے صفحات دیکھیں [ماخذ](#sources). |
| کردار | پروجیکٹ پر Foundry User |
| چیٹ ماڈل | ایک `gpt-5.1` ڈیپلائمنٹ (`FOUNDRY_MODEL`) |
| ایمبیڈنگ ماڈل | اسی پروجیکٹ میں ایک ایمبیڈنگ ڈیپلائمنٹ (`MEMORY_EMBEDDING_MODEL`)۔ Learn کی مثال `text-embedding-3-small`ہے۔ انتخاب کرنے سے پہلے ماڈل کی ریٹائرمنٹ کا شیڈول دیکھیں۔ |
| ٹولز | Python 3.12+، Azure CLI میں سائن ان (`az login`), `azd` 1.40.2 یا اس کے بعد کا ورژن، اور `azure.ai.skills` 1.0.1 ایکسٹینشن |
| پیکیجز | `pip install -r requirements.txt` (استعمال کرتا ہے `azure-ai-projects` 2.11.0) |
| لاگت | ایمبیڈنگ ڈیپلائمنٹ، ماڈل کالز اور حافظہ نکالنے کے لیے بل وصول کیا جاتا ہے۔ گنجائش کم رکھیں اور آخر میں وسائل صاف کر دیں۔ |

## 1. تصورات

### حافظہ بمقابلہ گفتگو کی سرگزشت

| | گفتگو کا ذخیرہ (سبق 5) | حافظے کا اسٹور (اس سبق میں، پیش نظارہ) | وہ سرگزشت جسے آپ خود محفوظ کرتے ہیں |
|---|---|---|---|
| محفوظ کرتا ہے | ایک گفتگو کی ہر باری | صارف سے اخذ کردہ حقائق، خلاصے اور سیکھی گئی ہدایات | جو کچھ بھی آپ وضع کریں |
| مدت | ایک گفتگو | گفتگوؤں کے دوران، ایک `scope` | کے ذریعے شناخت شدہ، جب تک آپ اسے حذف نہ کریں |
| اخذ کرنا | کچھ نہیں (دوبارہ چلانا) | چیٹ ماڈل یہ کام خود کرتا ہے، پھر تلاش کے لیے ایمبیڈ کیا جاتا ہے | آپ خود لکھتے ہیں |
| ضروریات | گفتگو کی ID | چیٹ ماڈل، ایمبیڈنگ ماڈل، فی صارف دائرۂ کار | ڈیٹابیس اور بازیافت کا کوڈ |
| حذف کرنا | گفتگو حذف کریں | `delete_scope` ایک صارف کے لیے، یا اسٹور حذف کریں | آپ کا کوڈ |

حافظہ ان حقائق کے لیے استعمال کریں جو ایجنٹ نے *سیکھے* کسی شخص کے بارے میں۔ ترتیب شدہ
کمپنی کے علم کے لیے Foundry IQ یا AI Search استعمال کریں، اور صارف کی اپنی دستاویزات کے لیے فائل سرچ۔

### اسکلز بمقابلہ ٹولز بمقابلہ MCP

| | ٹول یا MCP سرور ([سبق 6](../lesson-6-toolbox/README.md)) | اسکل (اس سبق میں، پیش نظارہ) |
|---|---|---|
| یہ کیا ہے | ایک قابلِ کال اینڈپوائنٹ جو *انجام دیتا ہے* کوئی کام | ایک فولڈر جس میں `SKILL.md` موجود ہو جو ماڈل کو بتاتا ہے *کہ کیسے* کوئی کام کرنا ہے |
| ورژننگ | ٹول باکس کے ورژنز | ناقابلِ ترمیم اسکل ورژنز اور ایک قابلِ تبدیلی ڈیفالٹ |
| کوڈ چلاتا ہے | ہاں، سرور پر | نہیں، یہ ہدایات ہیں (اور اختیاری حوالہ جاتی فائلیں) |

Microsoft Copilot ہارنس استعمال کرنے والے پرامپٹ ایجنٹ پر اسکل کو مخصوص ورژن کے ساتھ منسلک کیا جا سکتا ہے (پیش نظارہ)، اس کے ساتھ منسلک کیا جا سکتا ہے
ٹول باکس سے، یا ایجنٹ پروجیکٹ میں ڈاؤن لوڈ کیا جا سکتا ہے۔

## 2. حافظہ

### ایمبیڈنگ ڈیپلائمنٹ بنائیں

حافظے کے اسٹور کے لیے ایمبیڈنگ ڈیپلائمنٹ درکار ہے۔ اپنے Foundry اکاؤنٹ میں ایک بنائیں (ڈیپلائمنٹس موجود ہوتے ہیں
اکاؤنٹ میں، سبسکرپشن میں نہیں)۔ اس سبق کے لیے گنجائش 1 کافی ہے۔ اگر `Standard` پیش نہیں کیا جاتا
آپ کے علاقے میں، تو استعمال کریں `GlobalStandard`.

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

### ماحول مرتب کریں

کاپی کریں `.env.example`، اپنی معلومات درج کریں اور اسے ایکسپورٹ کریں۔ ایک سیشن کی مثال:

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

`setup` حافظے کا اسٹور بناتا ہے (`MemoryStoreDefaultDefinition` آپ کے چیٹ اور ایمبیڈنگ ماڈلز کے ساتھ،
صارف پروفائل اور چیٹ سمری فعال) اور ایک پرامپٹ ایجنٹ `MemorySearchPreviewTool`کے ساتھ۔ ٹول کا
دائرۂ کار `{{$userId}}`ہے، جسے Foundry اس `x-memory-user-id` ہیڈر سے پُر کرتا ہے جو آپ ہر کال پر بھیجتے ہیں۔

`demo` تین گفتگوئیں چلاتا ہے:

1. ایلس بتاتی ہے کہ وہ سبزی خور ہے، ڈارک روسٹ کافی پسند کرتی ہے اور Python میں کام کرتی ہے۔
2. اسکرپٹ انتظار کرتا ہے **ایک بار** (ڈیفالٹ 70 سیکنڈ) کیونکہ معلومات کا اخذ کرنا غیر ہم وقت ہے اور
   `update_delay`.
3. ایلس کی بالکل نئی گفتگو میں پوچھا جاتا ہے کہ کیا منگوائیں۔ ایجنٹ کو اس کے حقائق یاد آ جاتے ہیں۔
4. باب کی نئی گفتگو میں وہی سوال پوچھا جاتا ہے۔ ایجنٹ کو اس کے بارے میں کچھ معلوم نہیں۔

مشاہدہ شدہ آؤٹ پٹ (مختصر کیا گیا):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### صارف کے حافظے کا معائنہ اور اسے حذف کریں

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

ان پانچ آئٹمز میں پروفائل کے حقائق، چیٹ کا خلاصہ اور دو *عملی* آئٹمز شامل تھے (سیکھی گئی
ہدایات)۔ عملی حافظہ پہلے سے فعال ہوتا ہے، اس لیے توقع رکھیں کہ آپ کے درج کردہ حقائق سے زیادہ معلومات ہوں گی۔

### رازداری اور حفاظت

- حافظے کے اسٹورز میں ذاتی ڈیٹا ہوتا ہے۔ صارفین کو بتائیں کہ کیا محفوظ رکھا جاتا ہے اور انہیں اسے حذف کرنے کا طریقہ دیں
  (`delete_scope` فی صارف؛ اسٹور حذف کرنا ناقابلِ واپسی ہے).
- استعمال کریں `user_profile_details` حساس ڈیٹا خارج کرنے کے لیے، اور `default_ttl_seconds` (تخلیق کے وقت مقرر کریں)
  خودکار میعاد ختم ہونے کے لیے۔
- پرامپٹ انجیکشن کے ذریعے حافظے کو آلودہ کیا جا سکتا ہے۔ Content Safety استعمال کریں اور مخالفانہ طریقوں سے آزمائیں۔
- حدود: فی اسٹور 100 دائرۂ کار اور فی دائرۂ کار 10,000 حافظے۔ VNet کے ساتھ معاونت نہیں۔

## 3. اسکلز

اس فولڈر میں موجود اسکل کے دو ورژن ہیں `skills/dev-onboarding/v1` اور `v2`۔ ورژن 2 ایک
لازمی سکیورٹی ٹریننگ کا مرحلہ شامل کرتا ہے۔ ہر فولڈر میں ایک `SKILL.md` موجود ہے، جس میں `name` اور `description` فرنٹ
میٹر (دونوں بغیر کوٹس کے؛ نام میں چھوٹے حروف، ہندسے اور ہائفن ہوں، زیادہ سے زیادہ 64 حروف).

### azd کے ساتھ

کمانڈ گروپ `azd ai skill` (واحد)ہے۔ فرنٹ میٹر کا `name` اسکل کے نام کے برابر ہونا
ضروری ہے، اس لیے فولڈر کی وہ نقل استعمال کریں جس کا `name` آپ کے بنائے ہوئے اسکل سے مطابقت رکھتا ہو۔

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

`update` موجودہ ورژن میں کبھی تبدیلی نہیں کرتا؛ اگلا ورژن بناتا ہے۔ `--set-default-version` منتقل کرتا ہے
رول بیک کے لیے ڈیفالٹ۔

### SDK کے ساتھ

`manage_skill.py` استعمال کرتا ہے `project.beta.skills`۔ یہ فولڈر کو زِپ کرتا ہے (اور `SKILL.md` کو آرکائیو کے
روٹ)میں رکھتا ہے، نام کی پڑتال کرتا ہے اور اسے اپ لوڈ کرتا ہے۔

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

ورژن اپ لوڈ کرنے سے وہ ڈیفالٹ بھی بن گیا، اس لیے چلائیں `default` جب آپ رول بیک کرنا چاہیں۔

### ایجنٹ سے منسلک کریں اور سوال پوچھیں

منسلک کرنے کے لیے ایسے علاقے اور پروجیکٹ کی ضرورت ہے جو Microsoft Copilot ہارنس کو سپورٹ کریں (پیش نظارہ)۔ ایک
ورژن کو مخصوص کریں تاکہ ڈیفالٹ تبدیل ہونے پر ایجنٹ بھی تبدیل نہ ہو:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

جواب نے اسکل کی چیک لسٹ پر عمل کیا، جس میں ورژن 2 کا سکیورٹی مرحلہ بھی شامل تھا۔ ہارنس ایجنٹس
صرف اپنے ایجنٹ اینڈپوائنٹ کے ذریعے قابلِ رسائی ہیں اور ہر کال پر گفتگو درکار ہوتی ہے، جسے
`ask` سنبھالتا ہے۔

## 4. صفائی

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API کے ذریعے اسکل ایجنٹ حذف کریں (`force`)، پھر ایمبیڈنگ ڈیپلائمنٹ حذف کریں:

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

## مسائل کا حل

| علامت | حل |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | استعمال کریں `--sku-name GlobalStandard`. |
| ایلس کا دوسرا سیشن یاد نہیں رکھتا | معلومات کا اخذ کرنا غیر ہم وقت ہے۔ اس سے زیادہ انتظار کریں `MEMORY_UPDATE_DELAY`، یا بڑھائیں `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` تصدیق کی خرابی کے ساتھ ناکام ہوتا ہے | azd اپنا الگ سائن اِن رکھتا ہے: چلائیں `azd auth login`۔ SDK اسکرپٹ استعمال کرتا ہے `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | استعمال کریں `get_openai_client(agent_name=...)` کے طور پر `manage_skill.py ask` کرتا ہے۔ |
| `conversation parameter is required` | پہلے گفتگو بنائیں اور اس کی ID فراہم کریں۔ |
| اسکل اپ لوڈ مسترد ہو گیا | بغیر کوٹس والا `name` اور `description`، نام اسکل کے نام کے برابر، زیادہ سے زیادہ 512 فائلیں۔ |

## کس چیز کی توثیق کی گئی

**براہِ راست (10 دسمبر 2026، عارضی پروجیکٹ، North Central US):** ایمبیڈنگ ڈیپلائمنٹ کی تخلیق،
حافظے کے اسٹور اور ایجنٹ کی تخلیق؛ ایک صارف کے لیے گفتگوؤں میں یادداشت اور دوسرے صارف کے لیے علیحدگی؛
`search_memories`, `delete_scope`، اسٹور اور ایجنٹ کا حذف کرنا؛ SDK کے ذریعے اسکل بنانا، دوسرا ورژن، فہرست،
ورژنز، ڈیفالٹ تبدیل کرنا، Copilot ہارنس ایجنٹ سے منسلک کرنا، ایک `ask`، اور حذف کرنا؛ ایمبیڈنگ
ڈیپلائمنٹ حذف کرنا۔

**براہِ راست تصدیق نہیں کی گئی:** یہ `azd ai skill` کمانڈز (azd کی توثیق آزمائشی
ماحول میں ناکام رہی، اس لیے ان کی صرف CLI مدد سے آف لائن جانچ کی گئی), `azd ai skill download`، اور
اسکل کو ٹول باکس سے منسلک کرنا۔

**آف لائن:** `tests/test_memory_and_skills.py` اسکل کے فرنٹ میٹر اور ورژنز، README
کمانڈز اور نمونے کے مددگار فنکشنز کی جانچ کرتا ہے، نیٹ ورک کے بغیر۔

## ماخذ

- [Foundry Agent Service میں حافظہ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [حافظہ بنائیں اور استعمال کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [اسکلز](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ہارنس کے ساتھ ٹولز اور اسکلز استعمال کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ماڈل کی ریٹائرمنٹ کا شیڈول](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills کا فارمیٹ](https://agentskills.io)

## اگلے اقدامات

واپس جائیں [سبق 5](../lesson-5-hosted-agents-production/README.md) گفتگو کے ذخیرے کے لیے، یا
پر جائیں [سبق 6](../lesson-6-toolbox/README.md) ٹولز پر اختیار قائم کرنے اور ٹول باکس سے اسکلز منسلک کرنے کے لیے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->