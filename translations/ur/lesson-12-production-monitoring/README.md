# سبق 12: پروڈکشن میں ایجنٹس کی نگرانی (ٹریسنگ، KQL، مسلسل تشخیص)

> **حیثیت:** 10 دسمبر 2026 کو جانچا گیا۔ سرور سائیڈ ٹریسنگ عام طور پر دستیاب ہے؛ کلائنٹ سائیڈ
> ٹریسنگ، مسلسل تشخیص اور Evaluation Alerts **(پیش نظارہ)**. چلائے گئے مراحل
> ایک لائیو Microsoft Foundry پروجیکٹ کے خلاف **کیا تصدیق کی گئی**.

[سبق 3](../lesson-3-agent-evals/README.md) میں آپ نے ایجنٹ کو لانچ کرنے سے پہلے اس کی جانچ کرنا سیکھا اور
مشاہدہ پذیری متعارف کرائی۔ یہ سبق **لانچ کے بعد**: آپ کو معلوم ہوگا کہ حقیقی صارفین کیا
تجربہ کرتے ہیں، یہ کتنا تیز اور کتنا مہنگا ہے، اور آیا معیار میں گراوٹ آ رہی ہے، وہ بھی لاگز کو ہاتھ سے پڑھے بغیر۔

## آپ کیا سیکھیں گے

- ایک ورک اسپیس پر مبنی **Application Insights** وسیلے کو Foundry پروجیکٹ سے منسلک کریں تاکہ ہر ایجنٹ رَن ٹریسز بنائے۔
- شامل کریں **کلائنٹ سائیڈ ٹریسنگ** (پیش نظارہ) تاکہ آپ کا اپنا کوڈ اور ایجنٹ رَن ایک ہی ٹریس ID استعمال کریں۔
- ٹیلیمیٹری کو **KQL**: کے ذریعے کوئری کریں: حالیہ رنز، تاخیر کے پرسنٹائلز، خرابی کی شرح، ٹوکن کا استعمال اور لاگت۔
- منسلک کریں **مسلسل تشخیص کا اصول** (پیش نظارہ) تاکہ لائیو جوابات کے ایک نمونے کا خودکار طور پر اسکور کیا جائے، پھر اسکورز دیکھیں۔
- جانیں کہ `azd ai agent monitor` کیا کرتا ہے (صرف ہوسٹ کیے گئے ایجنٹس) اور الرٹس کہاں کارآمد ہیں۔

## شرائطِ ضروریہ

- اسباق 1 تا 3 مکمل؛ ایک Microsoft Foundry پروجیکٹ جس میں `gpt-5.1` ڈیپلائمنٹ ہو؛ `az login` مکمل۔
- Python 3.12+ اور `pip install -r requirements.txt` ریپوزٹری کے روٹ میں، نیز
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights وسیلہ اور Log Analytics ورک اسپیس بنانے کے حقوق، **Log Analytics Reader**
  ان پر کوئریز چلانے کے لیے، اور **Foundry User** پروجیکٹ کی مینیجڈ شناخت کے لیے (جو تشخیصی اصولوں کے لیے درکار ہے).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` اور پلیس ہولڈرز پُر کریں۔

## 1. Application Insights کو پروجیکٹ سے منسلک کریں

ایک Log Analytics ورک اسپیس اور ورک اسپیس پر مبنی Application Insights وسیلہ بنائیں، پھر اسے منسلک کریں:
Foundry پورٹل میں منتخب کریں **Operate > Admin** (یا **Build > Agents > Traces**) اور **Connect** کو
ایک Application Insights وسیلے سے منسلک کریں۔ اس کے بعد پرامپٹ اور ہوسٹ کیے گئے ایجنٹس کے سرور سائیڈ ٹریس خودکار طور پر یہاں پہنچتے ہیں؛
آپ کو کوئی کوڈ شامل کرنے کی ضرورت نہیں۔

پورٹل یہ کام ایک کلک میں کرتا ہے۔ اسے اسکرپٹ کے ذریعے کرنے کے لیے، وسائل بنائیں `az`، پھر پروجیکٹ کا ایک
قسم کا کنکشن شامل کریں `AppInsights` (کنکشن، ARM میں پروجیکٹ کا ذیلی وسیلہ ہوتا ہے):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

کنکشن اسٹرنگ کو `.env` میں `APPLICATIONINSIGHTS_CONNECTION_STRING` کے طور پر، اور کمپوننٹ کی ARM ID کو
`APPINSIGHTS_RESOURCE_ID`کے طور پر رکھیں۔ App Insights وسیلہ بنانے سے آپ کے ریسورس گروپ میں ایک *Failure Anomalies* اسمارٹ ڈیٹیکٹر
الرٹ کا اصول بھی بنتا ہے؛ اسے [صفائی](#clean-up).

## 2. ایجنٹ بنائیں اور ٹریسز بھیجیں

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (کلائنٹ سائیڈ ٹریسنگ، **پیش نظارہ**) Azure Monitor ایکسپورٹر کو ترتیب دیتا ہے، تین
سوال پروجیکٹ کے Responses اینڈ پوائنٹ کے ذریعے پوچھتا ہے اور **ٹریس ID**. درخواستیں لازماً
پروجیکٹ اینڈ پوائنٹ کے ذریعے بھیجی جائیں اور ان میں `agent_reference`ہو، ورنہ مسلسل تشخیص انہیں دیکھ نہیں سکتی۔
پرامپٹس اور جوابات **نہیں** ریکارڈ ہوتے، الا یہ کہ آپ `--record-content`پاس کریں؛ اسے صرف ڈیولپمنٹ میں استعمال کریں۔
`--entra-auth` کنکشن اسٹرنگ کی کلید کے بجائے آپ کی Entra شناخت کے ذریعے ایکسپورٹ کرتا ہے (لائیو تصدیق نہیں کی گئی).

ٹیلیمیٹری کو Application Insights میں ظاہر ہونے میں چند منٹ لگتے ہیں۔ ایک بار انتظار کریں، پھر کوئری کریں۔ جب آپ
Application Insights کو منسلک کرتے ہیں تو سروس کو سرور سائیڈ اسپینز اس تک پہنچانا شروع کرنے میں کئی منٹ لگ سکتے ہیں:
لائیو جانچ میں، منسلک کرنے کے فوراً بعد بھیجے گئے پہلے تین رنز میں صرف کلائنٹ سائیڈ اسپینز آئے، جبکہ
بعد میں بھیجے گئے رنز میں دونوں قسم کے اسپینز آئے۔ اگر سرور سائیڈ اسپینز نظر نہ آئیں تو مختصر انتظار کے بعد مزید سوالات بھیجیں۔

## 3. KQL کے ذریعے ٹیلیمیٹری کوئری کریں

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

اوپر دی گئی قیمتیں محض پلیس ہولڈرز ہیں؛ Foundry قیمتوں کے صفحے سے موجودہ اعداد استعمال کریں۔
ایجنٹ اسپینز `dependencies` ٹیبل میں آتے ہیں۔ کوئریز میں استعمال ہونے والے فیلڈز، جن سب کا لائیو رَن میں مشاہدہ کیا گیا:

| میں فیلڈ `customDimensions` | مطلب |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | اسپین کس ایجنٹ اور ورژن نے بنایا |
| `gen_ai.request.model`, `gen_ai.response.model` | مانگا گیا ماڈل اور جواب دینے والا ماڈل (جواب کے ساتھ تاریخ کا لاحقہ ہوتا ہے) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ہر ماڈل کال کے ٹوکنز، `chat` اسپینز پر |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ٹریس کو کسی گفتگو یا جواب سے جوڑیں |

دو باتیں لوگوں کو حیران کرتی ہیں:

- **ہر رَن دو بار ظاہر ہوتا ہے.** سروس `invoke_agent <name>:<version>` اور، کلائنٹ سائیڈ ٹریسنگ کے ساتھ،
  آپ کا پروسیس `invoke_agent <name>`بھیجتا ہے۔ سروس اسپین میں `gen_ai.agent.version`ہوتا ہے؛ رَن، حجم اور
  خرابی کی کوئریز صرف اسی اسپین کو رکھتی ہیں تاکہ ہر رَن صرف ایک بار شمار ہو۔
- **ماڈل کے ناموں کے ساتھ تاریخ کا لاحقہ ہوتا ہے** (مثلاً `gpt-5.1-2025-11-13`)، اس لیے ماڈل کے لحاظ سے گروپ کریں، ڈیپلائمنٹ کے نام کے لحاظ سے نہیں۔

لائیو رَن میں مشاہدہ کیا گیا (3 سوالات): `chat` p50 تقریباً 1.7 سیکنڈ، سروس `invoke_agent` p50 تقریباً 2.5 سیکنڈ، اور
266 ان پٹ اور 505 آؤٹ پٹ ٹوکنز۔ خرابی کی کوئری نے کوئی قطار واپس نہیں کی کیونکہ کوئی خرابی نہیں ہوئی۔ ٹول کال کی
خرابی کی کوئریز (`execute_tool`) اسی طرح لکھی جاتی ہیں، لیکن ان کی **لائیو تصدیق نہیں کی گئی**: ڈیمو ایجنٹ میں کوئی ٹول نہیں ہے۔

## 4. مسلسل تشخیص کے ساتھ لائیو ٹریفک کا اسکور کریں (پیش نظارہ)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

یہ اصول `responseCompleted`پر عمل کرتا ہے، جوابات کا ایک فیصد نمونے کے طور پر لیتا ہے (`--sampling-rate`) اور لاگت کو
`--max-hourly-runs` (سے محدود کرتا ہے؛ سروس کی ڈیفالٹ حد 100 رنز فی گھنٹہ ہے)۔ ہر نمونے والے جواب سے ایک تشخیصی
رَن بنتا ہے، جسے تشخیص کار اسکور کرتے ہیں (ڈیفالٹ: مطابقت، کام کی پابندی، تشدد)۔ حقیقی
ٹریفک میں کم نمونہ شرح استعمال کریں۔ ایک `scheduled` ویریئنٹ (`--interval-hours`, `--max-traces`) ٹائمر کے مطابق حالیہ ٹریسز کا اسکور کرتا ہے؛ یہ
**پیش نظارہ** ہے اور اس کی **لائیو تصدیق نہیں کی گئی**.

لائیو نتیجہ: تین جوابات سے تین مکمل رنز بنے۔ ایجنٹ نے موضوع سے ہٹ کر کی گئی درخواست کو درست طور پر
رد کیا اور اسے مطابقت پر 1.0 اسکور ملا، مگر اس نے مقررہ حد پوری نہیں کی۔ یہ یاد دہانی ہے کہ عمل کرنے سے پہلے
ناکامیوں کو پڑھیں: انکار کرنا درست رویہ ہو سکتا ہے۔

**کون سا API؟?** کورس میں `openai_client.evals.create` کے ساتھ `project_client.evaluation_rules.create_or_update`
استعمال کیا گیا ہے کیونکہ آج Learn کا مسلسل تشخیص والا صفحہ یہی دستاویز کرتا ہے۔ OpenAI SDK ایک
`DeprecationWarning` پرنٹ کرتا ہے کہ Evals API فرسودہ ہے، اور Learn اس کا ذکر نہیں کرتا۔ صفحہ دوبارہ دیکھیں
اس پر کام شروع کرنے سے پہلے؛ یہ سبق کسی متبادل کا اندازہ نہیں لگاتا۔

## 5. لائیو لاگز دیکھیں، `azd ai agent monitor`

ایک **ہوسٹ کیے گئے** ایجنٹ (اسباق 4، 5 اور 8) کے لیے آپ کنٹینر لاگز اسٹریم کر سکتے ہیں:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

یہ اس سبق کے پرامپٹ ایجنٹ کے لیے کام نہیں کرتا۔ جھنڈوں کی `azd ai agent monitor
--help` (azd agents 1.3.1) کے خلاف جانچ کی گئی، لیکن کمانڈ کی **لائیو تصدیق نہیں کی گئی**.

## 6. الرٹس اور ڈیش بورڈ (اگلا مرحلہ کہاں ہے)

لائیو تصدیق نہیں کی گئی، سوائے اس کے کہ Application Insights بنانے سے ایک *Failure Anomalies* الرٹ کا اصول بھی بنتا ہے۔
Foundry کا **Build > Agents > Monitor** ٹیب میں بار بار ہونے والی تشخیصیں، طے شدہ ریڈ ٹیمنگ (پیش نظارہ)
اور Evaluation Alerts (پیش نظارہ)دکھائے جاتے ہیں۔ آپ کی اپنی KQL پر Azure Monitor الرٹ اصول، (مثلاً خرابی کی شرح
کسی حد سے زیادہ ہو،) اگلا مرحلہ ہیں؛ انہیں `kql_queries.py`.

## کیا تصدیق کی گئی

10 دسمبر 2026 کو azd agents 1.3.1، azure-ai-projects 2.11.0،
azure-monitor-opentelemetry 1.8.12، azure-monitor-query 2.0.0 اور openai 3.63.0 کے ساتھ، ایک لائیو پروجیکٹ پر تصدیق کی گئی:
وسائل بنانا، پروجیکٹ کنکشن، `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` اور `errors` پر آخری فلٹر کے ساتھ `gen_ai.agent.version`، جانچا گیا
دونوں اسپین اقسام کی خام تعداد کے مقابلے میں؛ `trace`, `latency` اور `tokens` ایک پہلے رَن پر),
`create_evaluation_rule.py` (تشخیص کار، مسلسل، فہرست، نتائج، روکیں، دوبارہ شروع کریں، حذف کریں) اور صفائی۔
خرابی کی `errors` کوئری نے کوئی قطار واپس نہیں کی کیونکہ کوئی خرابی نہیں ہوئی، اس لیے اس کے خرابی والے راستے کو لائیو نہیں آزمایا گیا۔
**لائیو تصدیق نہیں کی گئی:** طے شدہ اصول، `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ٹول کال کی خرابی کی کوئریز، الرٹ اصول اور پورٹل کے مناظر۔
`tests/test_production_monitoring.py` میں موجود آف لائن ٹیسٹس کے لیے نیٹ ورک درکار نہیں۔

## صفائی

اس ترتیب سے حذف کریں۔ سب سے پہلے طے شدہ اصول تاکہ ان کی بلنگ رک جائے:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## مسائل کا ازالہ

| علامت | حل |
|---|---|
| کوئریز کوئی قطار واپس نہیں کرتیں | رَن کے بعد چند منٹ انتظار کریں؛ وقت کی حد اور `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | سست مشین؛ سیٹ کریں `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| تشخیصی رنز ناکام ہو کر ختم ہوتے ہیں | ایجنٹ کو ایک `agent_reference`. |
| کے ساتھ پروجیکٹ Responses اینڈ پوائنٹ کے ذریعے کال کریں | تشخیصی اصول کی اجازت نہیں ملتی **پروجیکٹ کی مینیجڈ شناخت کو** Foundry وسیلے پر دیں۔ |
| کوئری ممنوع ہے | شامل کریں **Log Analytics Reader** (اور محفوظ ٹیبلز کے لیے Privileged Monitoring Data Reader). |
| کوئری API سے HTTP 429 | مددگار وقفے بڑھا کر دوبارہ کوشش کرتا ہے؛ وقت کی حد کم کریں۔ |
| تعداد دگنی نظر آتی ہے | آپ کلائنٹ اور سروس اسپینز دونوں شمار کر رہے ہیں؛ ان پر فلٹر لگائیں `gen_ai.agent.version`. |

## ذرائع

- [Foundry ایجنٹس کے لیے ٹریسنگ ترتیب دیں](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [کلائنٹ سائیڈ ٹریسنگ (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [مسلسل اور طے شدہ تشخیص (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ایجنٹس کی نگرانی کا ڈیش بورڈ](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## اگلے مراحل

- ایجنٹ کو بہتر بنانے کے لیے ان اشاروں کو استعمال کریں [سبق 9](../../../lesson-9-agent-optimizer).
- تشخیص کی بنیاد پر ریلیزز کو منظوری دیں اور محفوظ طریقے سے جاری کریں [سبق 13](../../../lesson-13-agent-cicd).
- بار بار یا واقعات کے زیرِ اثر رنز شیڈول کریں [سبق 10: روٹینز](../lesson-10-routines/README.md) (پیش نظارہ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->