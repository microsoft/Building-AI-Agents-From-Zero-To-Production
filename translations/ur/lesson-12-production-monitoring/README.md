# سبق 12: پروڈکشن میں ایجنٹس کی نگرانی (ٹریسنگ، KQL، مسلسل تشخیص)

> **حیثیت:** 10 دسمبر 2026 کو جانچا گیا۔ سرور سائیڈ ٹریسنگ عمومی دستیابی میں ہے؛ کلائنٹ سائیڈ
> ٹریسنگ، مسلسل تشخیص اور Evaluation Alerts **(پیش نظارہ)**. چلائے گئے مراحل
> ایک فعال Microsoft Foundry پروجیکٹ کے **کیا توثیق کی گئی ہے**.

[سبق 3](../lesson-3-agent-evals/README.md) میں آپ نے ایجنٹ لانچ کرنے سے پہلے اس کا جائزہ لینا سیکھا تھا اور
مشاہدہ پذیری متعارف کرائی تھی۔ یہ سبق **لانچ کے بعد**: آپ کو معلوم ہوتا ہے کہ حقیقی صارفین کیا
تجربہ کرتے ہیں، یہ کتنی تیزی سے اور کتنے خرچ پر ہوتا ہے، اور آیا معیار گرتا ہے، وہ بھی لاگز کو ہاتھ سے پڑھے بغیر۔

## آپ کیا سیکھیں گے

- workspace-based **Application Insights** وسائل کو Foundry پروجیکٹ سے جوڑیں تاکہ ایجنٹ کے ہر رن کے ٹریسز بنیں۔
- شامل کریں **کلائنٹ سائیڈ ٹریسنگ** (پیش نظارہ) تاکہ آپ کا اپنا کوڈ اور ایجنٹ رن ایک ہی trace ID استعمال کریں۔
- ٹیلیمیٹری سے استفسار کریں **KQL**: حالیہ رنز، تاخیر کے صدکیے، خرابی کی شرح، ٹوکن کا استعمال اور لاگت۔
- منسلک کریں **مسلسل تشخیص کا اصول** (پیش نظارہ) تاکہ براہ راست جوابات کے نمونے کا خودکار طور پر اسکور کیا جائے، پھر اسکور دیکھیں۔
- جانیں کہ `azd ai agent monitor` کیا کرتا ہے (صرف میزبان ایجنٹس کے لیے) اور الرٹس کہاں آتے ہیں۔

## پیشگی تقاضے

- اسباق 1 تا 3 مکمل؛ ایک Microsoft Foundry پروجیکٹ جس میں `gpt-5.1` deployment موجود ہو؛ `az login` مکمل۔
- Python 3.12+ اور `pip install -r requirements.txt` ریپوزٹری کی جڑ میں، نیز
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights وسیلہ اور Log Analytics workspace بنانے کے حقوق، **Log Analytics Reader**
  ان پر استفسارات چلانے کے لیے، اور **Foundry User** پروجیکٹ کی managed identity کے لیے (جو تشخیصی اصولوں کے لیے درکار ہے).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` اور جگہ دار قدریں پُر کریں۔

## 1. Application Insights کو پروجیکٹ سے جوڑیں

Log Analytics workspace اور workspace-based Application Insights وسیلہ بنائیں، پھر اسے جوڑیں:
Foundry پورٹل میں منتخب کریں **Operate > Admin** (یا **Build > Agents > Traces**) اور **Connect** ایک
Application Insights وسیلہ۔ اس کے بعد prompt اور میزبان ایجنٹس کے سرور سائیڈ ٹریس خودکار طور پر آتے ہیں؛
آپ کو کوئی کوڈ شامل نہیں کرنا پڑتا۔

پورٹل یہ کام ایک کلک میں کرتا ہے۔ اسے اسکرپٹ کے ذریعے کرنے کے لیے، وسائل بنائیں `az`، پھر پروجیکٹ میں ایک
زمرے کا کنکشن `AppInsights` (ARM میں یہ کنکشن پروجیکٹ کا ذیلی جزو ہوتا ہے):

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

کنکشن اسٹرنگ کو `.env` میں `APPLICATIONINSIGHTS_CONNECTION_STRING` کے طور پر اور component کی ARM id کو
`APPINSIGHTS_RESOURCE_ID`کے طور پر رکھیں۔ App Insights وسیلہ بنانے سے آپ کے resource group میں *Failure Anomalies* smart-detector
الرٹ کا اصول بھی بنتا ہے؛ اسے [صفائی](#clean-up).

## 2. ایجنٹ بنائیں اور ٹریسز جاری کریں

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (کلائنٹ سائیڈ ٹریسنگ، **پیش نظارہ**) Azure Monitor exporter کو ترتیب دیتا ہے، تین
سوالات پروجیکٹ کے Responses endpoint کے ذریعے پوچھتا ہے اور **Trace ID**. درخواستیں لازماً
ایک کے ساتھ پروجیکٹ endpoint سے گزریں `agent_reference`، ورنہ مسلسل تشخیص انہیں نہیں دیکھ سکے گی۔
اشارے اور جوابات **نہیں** ریکارڈ ہوتے، الا یہ کہ آپ `--record-content`دیں؛ اسے صرف ڈیولپمنٹ میں استعمال کریں۔
`--entra-auth` connection-string key کے بجائے آپ کی Entra شناخت کے ساتھ برآمد کرتا ہے (براہ راست جانچ نہیں کی گئی).

ٹیلیمیٹری کو Application Insights میں ظاہر ہونے میں چند منٹ لگتے ہیں۔ ایک بار انتظار کریں، پھر استفسار کریں۔ آپ کے
Application Insights کو جوڑنے کے فوراً بعد، سروس کو سرور سائیڈ spans اس تک بھیجنا شروع کرنے میں کئی منٹ لگ سکتے ہیں:
براہ راست جانچ میں، جوڑنے کے فوراً بعد بھیجے گئے پہلے تین رنز میں صرف کلائنٹ سائیڈ spans بھیجے گئے، جبکہ
بعد کے رنز میں دونوں آئے۔ اگر سرور سائیڈ spans موجود نہ ہوں تو تھوڑا انتظار کرکے مزید سوالات بھیجیں۔

## 3. KQL کے ذریعے ٹیلیمیٹری سے استفسار کریں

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

اوپر دی گئی قیمتیں محض جگہ دار ہیں؛ Foundry قیمتوں کے صفحے سے موجودہ اعداد استعمال کریں۔
ایجنٹ spans `dependencies` ٹیبل میں آتے ہیں۔ استفسارات میں استعمال ہونے والے تمام فیلڈز براہ راست رن میں دیکھے گئے:

| میں فیلڈ `customDimensions` | مطلب |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | کس ایجنٹ اور ورژن نے span بنایا |
| `gen_ai.request.model`, `gen_ai.response.model` | کس ماڈل سے جواب طلب کیا گیا اور کس ماڈل نے جواب دیا (جواب میں تاریخ کا لاحقہ شامل ہوتا ہے) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ہر ماڈل کال کے ٹوکن، ان پر `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ٹریس کو گفتگو یا جواب سے ملائیں |

دو باتیں لوگوں کو حیران کرتی ہیں:

- **ہر رن دو بار دکھائی دیتا ہے.** سروس جاری کرتی ہے `invoke_agent <name>:<version>` اور کلائنٹ سائیڈ ٹریسنگ کے ساتھ،
  آپ کا عمل جاری کرتا ہے `invoke_agent <name>`۔ سروس span میں `gen_ai.agent.version`موجود ہوتا ہے؛ رن، حجم اور
  خرابی کے استفسارات صرف اسی کو رکھتے ہیں تاکہ ہر رن ایک ہی بار شمار ہو۔
- **ماڈل کے ناموں میں تاریخ کا لاحقہ شامل ہوتا ہے** (مثال کے طور پر `gpt-5.1-2025-11-13`)، اس لیے deployment name کی بجائے ماڈل کے لحاظ سے گروپ بنائیں۔

براہ راست رن میں مشاہدہ کیا گیا (3 سوالات): `chat` تقریباً 1.7 s کا p50، سروس `invoke_agent` تقریباً 2.5 s کا p50، اور
266 ان پٹ اور 505 آؤٹ پٹ ٹوکن۔ خرابی کے استفسار میں کوئی قطار نہیں آئی کیونکہ کچھ ناکام نہیں ہوا۔ ٹول کال کی
ناکامی کے استفسارات (`execute_tool`) اسی طرح لکھے گئے ہیں لیکن **براہ راست جانچ نہیں کی گئی**: ڈیمو ایجنٹ کے پاس کوئی ٹول نہیں ہے۔

## 4. مسلسل تشخیص کے ساتھ براہ راست ٹریفک کا اسکور کریں (پیش نظارہ)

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

اصول `responseCompleted`پر چلتا ہے، جوابات کی ایک فیصد کا نمونہ لیتا ہے (`--sampling-rate`) اور لاگت کی حد مقرر کرتا ہے
`--max-hourly-runs` (سروس کی طے شدہ حد 100 رنز فی گھنٹہ ہے)۔ ہر نمونے میں شامل جواب ایک تشخیصی
رن بن جاتا ہے، جسے جانچ کار اسکور کرتے ہیں (طے شدہ طور پر: مطابقت، کام کی پابندی، تشدد)۔ حقیقی
ٹریفک میں کم نمونہ شرح استعمال کریں۔ ایک `scheduled` ویرینٹ (`--interval-hours`, `--max-traces`) حالیہ ٹریسز کو مقررہ وقت پر اسکور کرتا ہے؛ یہ
**پیش نظارہ** میں ہے اور **براہ راست جانچ نہیں کی گئی**.

براہ راست نتیجہ: تین جوابات سے تین مکمل رنز بنے۔ ایجنٹ نے جس غیر متعلقہ درخواست کو درست طور پر
مسترد کیا، اسے مطابقت میں 1.0 اسکور ملا اور وہ اس حد پر ناکام قرار پایا۔ یہ یاد دہانی ہے کہ عمل کرنے سے پہلے ناکامیوں کو پڑھیں:
انکار کرنا درست رویہ ہو سکتا ہے۔

**کون سا API؟?** کورس استعمال کرتا ہے `openai_client.evals.create` کے ساتھ `project_client.evaluation_rules.create_or_update`
کیونکہ فی الحال Learn کا مسلسل تشخیص والا صفحہ اسی کی دستاویزات دیتا ہے۔ OpenAI SDK ایک
`DeprecationWarning` پیغام پرنٹ کرتا ہے کہ Evals API متروک ہے، جبکہ Learn اس کا ذکر نہیں کرتا۔ صفحہ دوبارہ دیکھیں
اس پر کام شروع کرنے سے پہلے؛ یہ سبق کسی متبادل کا اندازہ نہیں لگاتا۔

## 5. اس کے ساتھ براہ راست لاگز دیکھیں `azd ai agent monitor`

ایک **میزبان** ایجنٹ کے لیے (اسباق 4، 5 اور 8) آپ کنٹینر لاگز کی اسٹریم دیکھ سکتے ہیں:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

یہ اس سبق کے prompt agent کے لیے کام نہیں کرتا۔ flags کی جانچ کی گئی `azd ai agent monitor
--help` (azd agents 1.3.1) کے ساتھ، لیکن کمانڈ کی **براہ راست جانچ نہیں کی گئی**.

## 6. الرٹس اور ڈیش بورڈ (آگے کیا)

براہ راست جانچ نہیں کی گئی، سوائے اس بات کے کہ Application Insights بنانے سے *Failure Anomalies* کا الرٹ اصول بھی بنتا ہے۔
Foundry کا **Build > Agents > Monitor** ٹیب بار بار ہونے والی تشخیصیں، طے شدہ red teaming (پیش نظارہ)
اور Evaluation Alerts (پیش نظارہ)دکھاتا ہے۔ آپ کے اپنے KQL پر Azure Monitor کے الرٹ اصول، مثلاً (خرابی کی شرح مقررہ
حد سے اوپر) ، اگلا قدم ہیں؛ انہیں ان استفسارات کی بنیاد پر بنائیں جو `kql_queries.py`.

## کیا توثیق کی گئی ہے

10 دسمبر 2026 کو azd agents 1.3.1، azure-ai-projects 2.11.0،
azure-monitor-opentelemetry 1.8.12، azure-monitor-query 2.0.0 اور openai 3.63.0 کے ساتھ، ایک فعال پروجیکٹ پر توثیق کی گئی:
وسائل بنانا، پروجیکٹ کنکشن، `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` اور `errors` آخری فلٹر کے ساتھ `gen_ai.agent.version`، جانچا گیا
دونوں اقسام کے span کی خام گنتی کے مقابلے میں؛ `trace`, `latency` اور `tokens` ایک پہلے کے رن میں),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) اور صفائی۔
یہ `errors` استفسار کوئی قطار واپس نہیں لایا کیونکہ کچھ ناکام نہیں ہوا، اس لیے ناکامی کا راستہ براہ راست آزمایا نہیں گیا۔
**براہ راست جانچ نہیں کی گئی:** طے شدہ اصول، `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ٹول کال ناکامی کے استفسارات، الرٹ اصول اور پورٹل کے مناظر۔ آف لائن ٹیسٹس
`tests/test_production_monitoring.py` کو نیٹ ورک درکار نہیں۔

## صفائی

اس ترتیب سے حذف کریں۔ پہلے طے شدہ اصول تاکہ ان کی بلنگ بند ہو جائے:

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
| استفسارات میں کوئی قطار نہیں آتی | رن کے بعد چند منٹ انتظار کریں؛ وقت کی حد اور `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | سست مشین؛ مقرر کریں `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| تشخیصی رنز ناکام حالت میں ختم ہوتے ہیں | ایجنٹ کو ایک کے ساتھ پروجیکٹ Responses endpoint کے ذریعے کال کریں `agent_reference`. |
| تشخیصی اصول مسترد ہو رہا ہے | پروجیکٹ کی managed identity کو دیں **Foundry User** Foundry وسیلے پر۔ |
| استفسار ممنوع ہے | شامل کریں **Log Analytics Reader** (اور محفوظ ٹیبلز کے لیے Privileged Monitoring Data Reader). |
| استفسار API سے HTTP 429 | مددگار انتظار کرکے دوبارہ کوشش کرتا ہے؛ وقت کی حد کم کریں۔ |
| گنتی دگنی دکھائی دیتی ہے | آپ کلائنٹ اور سروس spans دونوں گن رہے ہیں؛ اس پر فلٹر کریں `gen_ai.agent.version`. |

## ماخذ

- [Foundry ایجنٹس کے لیے ٹریسنگ ترتیب دیں](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [کلائنٹ سائیڈ ٹریسنگ (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [مسلسل اور طے شدہ تشخیص (پیش نظارہ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ایجنٹس کی نگرانی کا ڈیش بورڈ](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## اگلے اقدامات

- ایجنٹ کو بہتر بنانے کے لیے ان اشاروں کو استعمال کریں [سبق 9](../../../lesson-9-agent-optimizer).
- تشخیص کے ذریعے ریلیزز کو محدود کریں اور محفوظ طور پر جاری کریں [سبق 13](../../../lesson-13-agent-cicd).
- بار بار یا واقعہ پر مبنی رنز طے کریں [سبق 10: روٹینز](../lesson-10-routines/README.md) (پیش نظارہ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->