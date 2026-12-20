# سبق 10: روٹینز کے ذریعے ایجنٹس کو شیڈول یا کسی ایونٹ پر چلائیں (پیش نظارہ)

> **پیش نظارہ.** روٹینز اور `azd ai routine` ایکسٹینشن پیش نظارہ میں ہیں اور ان میں تبدیلی ہو سکتی ہے۔ اس سبق کی Microsoft Learn اور لائیو سروس کے مطابق 10 دسمبر 2026 کو تصدیق کی گئی تھی (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

اب تک آپ نے ہر ایجنٹ رن خود شروع کیا ہے۔ ایک **روٹین** Microsoft Foundry کو بتاتی ہے کہ ٹرگر فعال ہونے پر آپ کے لیے ایجنٹ چلائے: کسی وقت، کران شیڈول پر، یا ایونٹ موصول ہونے پر۔ اس سبق میں آپ ایک چھوٹا سا "اسٹینڈ اپ ڈائجسٹ" ایجنٹ بنائیں گے، اسے ایک بار چلنے والی روٹین اور کران روٹین سے چلائیں گے، رنز کا معائنہ کریں گے، اور سب کچھ حذف کریں گے۔

## توثیق شدہ چیزیں

| حصہ | حیثیت |
|------|--------|
| آف لائن ٹیسٹ (`tests/test_routines.py`): YAML اسکیما، کران کی کم از کم حد، ہیلپر لاجک، README کمانڈز، کوئی شناخت کنندہ نہیں | مقامی طور پر کامیاب؛ CI انہیں ہر پل ریکویسٹ پر چلاتا ہے |
| Python SDK سے ایجنٹ اور روٹینز بنانا؛ ایک بار چلنے والی روٹین اور ایک `*/5` کران روٹین، دونوں چلی اور مکمل ہوئیں؛ `enable`, `disable`, `dispatch`, `list`, `delete` | 10 دسمبر 2026 کو لائیو رن |
| `azd ai routine create --file`, `show`, `delete` | لائیو رن۔ `list` روٹینز موجود ہونے کے باوجود "No routines found" لوٹایا؛ SDK استعمال کریں `list` (دیکھیں [مسائل کا ازالہ](#troubleshooting)) |
| روٹین رن کے لیے ایجنٹ کا جواب پڑھنا | **تصدیق نہیں ہوئی.** رن ریکارڈ میں `response_id`دیا گیا ہے، لیکن ہمارے ٹیسٹ میں اسے Responses API سے حاصل کرنے پر 404 ملا |
| ایونٹ ٹرگرز (`github_issue`Teams `custom`) | **نہیں چلایا گیا.** ان کے لیے GitHub یا Teams کنکشن درکار ہے؛ ان کی وضاحت صرف Learn کی بنیاد پر کی گئی ہے |
| `azd ai routine update`، اور `create` کے ساتھ `--trigger/--at/--time-zone` فلیگز | **لائیو نہیں چلایا گیا** |

## سیکھنے کے مقاصد

- وضاحت کریں کہ روٹین کیا ہے اور کیا نہیں ہے۔
- ٹرگر منتخب کریں (ایک بار، بار بار، ایونٹ) اور اس کی حدود کا خیال رکھیں۔
- روٹین کو YAML فائل کے طور پر لکھیں یا اسے کمانڈ لائن یا Python سے بنائیں۔
- رن ہسٹری پڑھیں، روٹین کو روکیں، اور **اسے حذف کریں** تاکہ ٹوکن خرچ ہونا بند ہو جائے۔

## شرائط

- اسباق 1-2 (ایک پرامپٹ ایجنٹ) اور، ہوسٹڈ صورت کے لیے، [سبق 4](../lesson-4-agentdeployment/README.md) اور [سبق 5](../lesson-5-hosted-agents-production/README.md).
- ایک Microsoft Foundry پروجیکٹ جس میں `gpt-5.1` ڈیپلائمنٹ ہو، کسی [معاون ریجن میں](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West، Switzerland West، Japan West، UAE North یا Norway East نہیں).
- پروجیکٹ پر **Foundry User** رول (یا اس سے اعلیٰ) ہونا چاہیے۔
- Python 3.12+، Azure CLI (`az login`) اور Azure Developer CLI (`azd`) روٹینز ایکسٹینشن کے ساتھ: `azd ext install azure.ai.routines`.

> **لاگت.** روٹین چلتی رہتی ہے، اور ہر بار چلنے پر ماڈل چلتا ہے، جب تک آپ اسے حذف نہ کریں۔ بنائی گئی ہر روٹین حذف کریں۔ [صفائی](#clean-up) سیکشن آپ کے ذہن میں پہلے آنا چاہیے، آخر میں نہیں۔

## 1۔ روٹین کیا ہے

روٹین ایک محفوظ کردہ قاعدہ ہے: **ایک ٹرگر** کے ساتھ **ایک عمل**. ٹرگر فعال ہونے پر Foundry آپ کے محفوظ کردہ ان پٹ کے ساتھ ایجنٹ کو کال کرتا ہے۔ روٹین یہ نہیں ہے:

| یہ نہیں ہے | وجہ |
|-----------|-----|
| ایک [A2A](../lesson-7-multi-agent-a2a/README.md) کال | A2A میں ایک ایجنٹ دوسرے کو کال کرتا ہے اور آپ انتظار کرتے ہیں۔ روٹین کا کوئی کال کرنے والا نہیں ہوتا: بعد میں پلیٹ فارم کال کرتا ہے۔ |
| آپ کی مشین پر CI جاب یا کران | یہ Foundry میں ایجنٹ کی شناخت کے ساتھ چلتی ہے، چاہے آپ کا لیپ ٹاپ بند ہو۔ |
| ہوسٹڈ ایجنٹ کا اپنا لوپ | ہوسٹڈ ایجنٹ کو بلائے جانے پر آپ کا کوڈ چلاتا ہے۔ روٹین طے کرتی ہے *کب* اسے کال کرنا ہے۔ صرف ہوسٹڈ ایجنٹس کے لیے یاددہانی کا ٹول ایجنٹ کو خود اپنا شیڈول بنانے دیتا ہے۔ |

### ٹرگرز

| ٹرگر `type` | فعال ہونے کا طریقہ | حدود |
|----------------|-------|--------|
| `schedule` | 5 فیلڈ والی کران ایکسپریشن پر | رنز کے درمیان کم از کم 5 منٹ (سروس مسترد کرتی ہے `*/2 * * * *`); `time_zone` درکار (IANA یا Windows نام) |
| `timer` | ایک بار، UTC آفسیٹ والے ISO 8601 وقت پر | صرف ایک بار؛ دوبارہ نہیں چلتا |
| `github_issue` | مسئلہ کھولنے یا بند کرنے پر | GitHub کنکشن، مالک، ریپوزٹری اور `issue_event` |
| `custom` (Teams) | نئے چینل پیغام پر | Teams کنکشن اور چینل کی تفصیلات درکار ہیں |

### عمل، ان پٹ اور شناخت

- عمل `invoke_agent_responses_api` (Responses پروٹوکول) یا `invoke_agent_invocations_api`. ہدف کا نام بالکل ان میں سے کسی ایک کے ساتھ دیں `agent_name` یا `agent_endpoint_id`. پرامپٹ اور ہوسٹڈ ایجنٹس کام کرتے ہیں؛ ورک فلو ایجنٹس نہیں۔
- `input` ایجنٹ کو موصول ہوتا ہے۔ ایونٹ ٹرگرز کے لیے ایونٹ کا پے لوڈ اس کی جگہ لے لیتا ہے۔
- بطور ڈیفالٹ، روٹین **ایجنٹ کی شناخت**. `authorization.identity: creator` کے طور پر چلاتی ہے، لیکن آپ اسے صرف روٹین بناتے وقت سیٹ کر سکتے ہیں۔
- ناکام ڈسپیچز دوبارہ آزمائے جاتے ہیں (زیادہ سے زیادہ 5 کوششوں تک). رن اس وقت مکمل نشان زد ہوتا ہے جب ایجنٹ اینڈپوائنٹ 2xx اسٹیٹس کے ساتھ کال قبول کر لے، نہ کہ جب ایجنٹ اپنا کام مکمل کرے۔

### YAML فائل یا کمانڈ لائن؟

| استعمال کریں | کب |
|-----|------|
| YAML فائل (`--file`، یا `manage_routines.py create FILE`) | جس کا جائزہ لیا جا سکے، جسے دہرایا جا سکے، اور جو سورس کنٹرول میں رکھی جا سکے |
| فلیگز (`azd ai routine create --trigger ...`) | ایک فوری تجربہ |

**فیلڈ کے نام ٹول کے لحاظ سے مختلف ہوتے ہیں.** یہ فائلیں [`routines/`](../../../lesson-10-routines/routines) camelCase نام استعمال کرتی ہیں `azd` کی توقع رکھتا ہے (`cronExpression`, `timeZone`, `agentName`). `azd` مسترد کیا گیا snake_case میں `--file` ہمارے ٹیسٹ میں۔ REST API اور Python SDK استعمال کرتے ہیں snake_case (`cron_expression`)، اس لیے `manage_routines.py` آپ کے لیے تبدیل کرتا ہے۔

## 2۔ ہدف ایجنٹ بنائیں

نمونے کا ایجنٹ صرف ہدایات پر مشتمل ہے: یہ چند نوٹس کو تین نکات والے اسٹینڈ اپ ڈائجسٹ میں بدلتا ہے۔ اینڈپوائنٹ سیٹ کریں، پھر اسے بنائیں۔

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3۔ بھیجے بغیر روٹین کا پیش منظر دیکھیں

`--dry-run` فائل کی توثیق کرتا ہے (کران کی کم از کم حد، ٹائم زون، ایک ٹرگر، ایک ایجنٹ فیلڈ) اور SDK باڈی پرنٹ کرتا ہے۔ کچھ بھی نہیں بنایا جاتا۔

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4۔ پانچ منٹ بعد ایک بار چلائیں

`--run-in-minutes` فائل کی عارضی تاریخ کو UTC میں "اب سے N منٹ بعد" سے بدل دیتا ہے۔

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

بنانے کے فوراً بعد، `runs` پہلے ہی ایک رن دکھاتا ہے، `Running` مرحلے میں `queued`. وقت گزرنے کے بعد اسے دوبارہ چلائیں: یہ `Finished` / `completed`بن جاتا ہے، جس میں `attempt_source` `timer_delivery`، ایک `response_id` اور ایک `task_id`شامل ہوتا ہے۔ ہمارے ٹیسٹ میں رن اپنے ٹرگر وقت کے تقریباً ایک سیکنڈ بعد ختم ہوا۔

روٹین کو حسبِ منشا چلائیں `dispatch`کے ذریعے؛ ان پٹ صرف اسی رن پر لاگو ہوتا ہے:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5۔ شیڈول پر چلائیں، پھر روکیں

ہفتے کے دنوں والی روٹین بنائیں، اس کی فہرست دیکھیں، پھر اسے غیر فعال اور دوبارہ فعال کریں۔ غیر فعال روٹین کبھی نہیں چلتی۔

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

دو `*.disabled.yaml` فائلیں، ان کے ذریعے بنائی گئی روٹینز دکھاتی ہیں `enabled: false`: جمعے کا ہفتہ وار خلاصہ، اور دوسری جو استعمال کرتی ہے `authorization.identity: creator`. انہیں غیر فعال حالت میں بنائیں، ان کے ذریعے پڑھیں `show`، اور صرف اسی وقت فعال کریں جب آپ کا یہی ارادہ ہو۔

## 6۔ یہی کام `azd`

`azd` وہی فائلیں پڑھتا ہے۔ کمانڈز کے لیے پروجیکٹ اینڈپوائنٹ درکار ہے (`-p`، یا `azd ai project set`) اور سائن ان شدہ `az` سیشن۔ سست مشین پر، Azure CLI ٹوکن کیش ہونے تک پہلی کال سائن ان کی خرابی کے ساتھ ناکام ہو سکتی ہے؛ چلائیں `az account get-access-token` ایک بار، پھر دوبارہ کوشش کریں۔

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

فلیگز فوری تجربات کے لیے ہیں، مثلاً `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ٹرگر کی قسم، عمل کی قسم اور ڈسپیچ کی شناخت صرف تخلیق کے وقت سیٹ کی جا سکتی ہے؛ `update` باقی چیزیں تبدیل کرتا ہے۔ چلائیں `azd ai routine create --help` مکمل فہرست کے لیے۔

## صفائی

حذف کریں **پہلے روٹینز، پھر ایجنٹ**. پیچھے رہ جانے والی روٹین ایسے ایجنٹ کو چلاتی رہتی ہے جو اب موجود نہیں، یا اگر موجود ہو تو ٹوکن خرچ کرتی رہتی ہے۔ جو نام کبھی بنائے ہی نہیں گئے، ان کے لیے بس "not found" رپورٹ ہوتا ہے۔

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` ایجنٹ حذف کرنے سے پہلے آپ کی کوئی چیز نہیں دکھانا چاہیے۔

## آف لائن حصوں کی جانچ کریں

ریپوزٹری کی جڑ سے: `python -m unittest discover -v -s tests -p test_routines.py`. اسے Azure تک رسائی درکار نہیں۔

## مسائل کا ازالہ

| علامت | وجہ اور حل |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | کران کا وقفہ 5 منٹ سے کم ہے۔ استعمال کریں `*/5` یا اس سے زیادہ۔ |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | آپ نے `azd` بنانے والی کمانڈ کو ایک snake_case فائل دی ہے۔ camelCase استعمال کریں، یا اسے اس کے ذریعے بنائیں `manage_routines.py`. |
| `azd` اس کے ساتھ ناکام ہوتا ہے `AzureDeveloperCLICredential: exit status 1` | سست `az` ٹوکن حاصل کرنا۔ چلائیں `az account get-access-token` ایک بار، پھر دوبارہ کوشش کریں۔ |
| `azd ai routine list` "No routines found" کہتا ہے | 1.0.0 میں دیکھا گیا، جبکہ سروس میں روٹینز موجود تھیں۔ استعمال کریں `python manage_routines.py list`. |
| ایک بار چلنے والی روٹین کبھی نہیں چلتی | `at` ماضی کا وقت ہے، اس میں UTC آفسیٹ نہیں، یا روٹین غیر فعال ہے۔ |
| رن کا `response_id` | حاصل کرتے وقت 404 `runs` ہمارے ٹیسٹ میں دیکھا گیا؛ اس کے بجائے رن ریکارڈ یہاں سے پڑھیں |
| اجازت کی خرابی | آپ کو پروجیکٹ پر Foundry User یا اس سے اعلیٰ رول درکار ہے۔ |

## اگلے مراحل

- روٹین رنز، لاگت اور ناکامیوں کی نگرانی کریں [سبق 12: پروڈکشن مانیٹرنگ](../lesson-12-production-monitoring/README.md).
- ایجنٹ سے ایجنٹ کالز کا موازنہ کریں [سبق 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ماخذ

- [روٹینز کے ذریعے ایجنٹس چلائیں (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ہوسٹڈ ایجنٹس کے لیے یاددہانی کا ٹول (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->