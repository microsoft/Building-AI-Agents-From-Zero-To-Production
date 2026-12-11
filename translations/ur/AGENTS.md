# AGENTS.md

اے آئی کوڈنگ ایجنٹس کے لیے رہنمائی (اور انسانی معاونین کے لیے) جو اس ریپوزٹری میں کام کر رہے ہیں۔ اگر آپ
یہاں تبدیلیاں کرنے والے خودکار ایجنٹ ہیں، تو پہلے یہ فائل پڑھیں اور اس پر عمل کریں۔

## یہ ریپوزٹری کیا ہے

**Building AI Agents from Zero to Production** مائیکروسافٹ کا ایک تعلیمی کورس ہے۔ یہ ڈویلپرز کو سکھاتا ہے کہ
اے آئی ایجنٹس کو ڈیزائن، تیار، جانچ، تعینات اور چلانے کا طریقہ **Microsoft Foundry** میں
**Microsoft Agent Framework (MAF)**. مواد اسباق کی ایک ترتیب کی صورت میں منظم ہے، جن میں سے ہر ایک میں
`README.md` اور قابلِ عمل Python نمونے شامل ہیں۔

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

روٹ دستاویزات: `README.md` (یہاں سے شروع کریں), `MIGRATION-GUIDE.md` (SDK کی منتقلی کی تفصیلات), `CHANGELOG.md`.

## بنیادی اصول

1. **راز کبھی commit نہ کریں.** صرف `*.env.example` فائلیں ٹریک کی جاتی ہیں؛ حقیقی `.env` فائلیں
   کو git میں نظرانداز کیا جاتا ہے۔ نمونوں یا دستاویزات میں اینڈپوائنٹس، کلیدیں، ٹوکنز یا کنکشن اسٹرنگز ہارڈ کوڈ نہ کریں۔
2. **ان فائلوں کو تبدیل نہ کریں `translations/` یا `translated_images/`.** یہ خودکار طور پر ایک
   ترجمہ کرنے والی GitHub Action سے تیار ہوتی ہیں۔ ان میں ہاتھ سے ترمیم نہ کریں؛ صرف اوپری سطح کے سبق کی
   فائلوں میں ماخذی تبدیلیاں کریں۔
3. **متروک ماڈلز استعمال نہ کریں.** استعمال کریں **`gpt-5.1`** چیٹ کے لیے/تشخیص کے لیے اور **`gpt-5-codex`** کوڈنگ کے لیے۔
   متعارف **نہ** کریں `gpt-4o`, `gpt-4.1`، یا کسی اور ریٹائرڈ ماڈل کو، اور استعمال نہ کریں *GitHub Models*
   (30 جولائی 2026 کو ریٹائر ہوا) — تمام ماڈلز Microsoft Foundry کے ذریعے فراہم کیے جاتے ہیں۔ ماڈلز
   [Learn کے شائع کردہ شیڈول](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   کے مطابق، 10 دسمبر 2026 تک، `gpt-5-codex` 17 مارچ 2027 کو ریٹائر ہوگا اور `gpt-5.1` 13 جولائی 2027 کو۔ ہفتہ وار
   `check_model_lifecycle.py` چلانے کا عمل 180 دن پہلے انتباہ دیتا ہے اور 60 دن پہلے ناکام ہو جاتا ہے۔ ایسا ہونے پر،
   متبادل تعینات کریں، ڈیفالٹس تبدیل کریں، `.env.example` فائلیں، `azure.yaml` اور دستاویزات سب ایک ساتھ، اور انضمام سے پہلے
   اسباق کی براہِ راست جانچیں دوبارہ کریں۔
4. **موجودہ SDK انٹرفیس استعمال کریں.** نمونے Agent Framework کے ان اجزائی پیکیجز کو ہدف بناتے ہیں جن کے ورژن `requirements.txt`
   میں مقرر ہیں، `FoundryChatClient` کے ساتھ **Responses API**. پرانے
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` طریقے دوبارہ متعارف نہ کریں۔
5. **اصطلاحات کو موجودہ رکھیں**: *Microsoft Foundry* ("Azure AI Foundry" نہیں), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *آپ کے اپنے AKS کلسٹر پر میزبانی کردہ ایجنٹ (اپنا AKS لائیں، پیش منظر)*.

## سیٹ اپ

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

ضروریات: **Python 3.12+**, ، **Azure CLI**, اور ایک **Microsoft Foundry** پروجیکٹ تک رسائی
جس میں GPT-5 سیریز کا ماڈل تعینات ہو۔ ہر سبق کی README میں اس کی اپنی پیشگی ضروریات اور درکار env vars درج ہیں
جو اسے درکار ہیں (سبق کی سطح کی `.env.example` جہاں موجود ہو، دیکھیں).

## نمونے چلانا

سبق 2 کے زیادہ تر نمونے مقامی **DevUI** ایک مخصوص پورٹ پر چلاتے ہیں (مثلاً 8090–8096)؛ سبق 7 کا A2A
سرور پورٹ 9000 پر سنتا ہے۔ درست کمانڈ کے لیے ہر نمونے کی docstring/اور README میں پورٹ دیکھیں۔ چونکہ نمونے براہِ راست Foundry اینڈپوائنٹس کو کال کرتے ہیں، اس لیے انہیں ایک درست
کی ضرورت ہے، اور `.env` ۔ `az login`.

## تبدیلیوں کی توثیق

استعمال کریں [README میں توثیق کی کمانڈز](./README.md#validate-the-samples).
ہر Python کنٹریکٹ ٹیسٹ سوٹ کو اس کے اپنے ماحول میں چلائیں `requirements.txt`.

- **جامد جانچ (کو commit سے پہلے کامیاب ہونا ضروری ہے):** ہر نمونے کو بائٹ کمپائل کریں۔
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell میں:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown لنکس:** CI تمام ماخذ Markdown کو lychee کے ذریعے جانچتا ہے۔ مقامی اینکرز کو آف لائن جانچیں
  اور عوامی لنکس کو `.github/lychee.toml`.
- **آف لائن کنٹریکٹ ٹیسٹ:** `tests/test_repository_contracts.py` اگر کوئی azd
  `azure.yaml` کسی گمشدہ پروجیکٹ، انٹری پوائنٹ یا Dockerfile کی طرف اشارہ کرے، ایسی متغیر پڑھے جس کی کسی README یا
  `.env.example` میں دستاویز بندی نہ ہو، یا CI میٹرکس میں ٹیسٹ سوٹ موجود نہ ہو تو یہ بلڈ ناکام کر دیتا ہے۔ یہ ماخذ میں
  ریٹائرڈ ماڈلز، پرانے کلائنٹس، GitHub Models اینڈپوائنٹس اور فعال شناخت کنندگان یا راز بھی تلاش کرتا ہے۔ اس کے
  پیغامات فائل اور اصول کا نام بتاتے ہیں، مماثل قدر نہیں۔
- **azd کی تعریفیں اور دستاویزی کمانڈز:** یہ `manifests` CI جاب میں درج azd ایکسٹینشنز انسٹال کرتا ہے
  میں `.github/azd-extensions.txt`، ہر `azd ai agent doctor --local-only` پر `azure.yaml` پائے جانے والے
  چلاتا ہے، اور `python .github/scripts/check_azd_docs.py`چلاتا ہے، جو Markdown مثالوں اور
  GitHub Actions `run:` کے لیے ان `azd` کمانڈز، ذیلی کمانڈز اور فلیگز کو روکتا ہے جو انسٹال شدہ
  CLI میں موجود نہ ہوں۔ پل ریکویسٹس میں پن شدہ azd اور
  ایکسٹینشن ورژنز استعمال ہوتے ہیں؛ ہفتہ وار شیڈول تازہ ترین ریلیز بھی چلاتا ہے (`azd ext install
  microsoft.foundry`)، تاکہ اپ اسٹریم تبدیلی سیکھنے والوں تک پہنچنے سے پہلے وہاں سامنے آجائے۔ ریٹائرڈ کمانڈ کی دانستہ مثال کو مستثنیٰ کرنے کے لیے کوڈ بلاک سے پہلے والی سطر میں
  `docs-check: skip` لکھیں۔
  مقامی طور پر وہی ایکسٹینشنز انسٹال کریں، پھر ریپوزٹری کی روٹ سے اس اسکرپٹ کو چلائیں۔
- **ماڈل کا لائف سائیکل:** ہفتہ وار شیڈول اور دستی طور پر چلائے جانے پر (پل ریکویسٹس پر نہیں، کیونکہ یہ
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ماخذ میں استعمال ہونے والے ہر ماڈل کا نام تلاش کرتا ہے
  اور اس کا موازنہ Learn کے ریٹائرمنٹ شیڈول سے کرتا ہے۔ یہ ریٹائرمنٹ سے 180 دن پہلے انتباہ دیتا ہے اور
  60 دن پہلے یا ماڈل ریٹائر ہونے کے بعد ناکام ہو جاتا ہے۔ کورس میں ممنوع ماڈلز کو نظرانداز کیا جاتا ہے۔
- **اسموک ٹیسٹ:** `.github/workflows/smoke-test-hosted-agent.yml` کسی موجودہ میزبانی شدہ
  ڈیفالٹ پرامپٹ یا منظم ہارنس کی تعیناتی کو استعمال کر سکتا ہے (`workflow_dispatch` پر `main`، OIDC).
  پل ریکویسٹ کی جانچ کے لیے Azure اسناد یا تعیناتیوں کی ضرورت نہیں۔ AKS ہوسٹنگ کا سبق
  (سبق 8) صرف آف لائن جانچا جاتا ہے: یونٹ ٹیسٹس اور `azd ai agent doctor --local-only`.

CI خودکار طور پر دریافت کرتا ہے `.py` فائلوں اور `azure.yaml` تعریفوں کو، اس لیے نئے نمونے ورک فلو میں ترمیم کیے بغیر بھی جانچ میں شامل ہو جاتے ہیں۔ ایک نئے ٹیسٹ سوٹ کے لیے
ورک فلو۔ ایک نیا ٹیسٹ سوٹ (ایک `tests/` فولڈر میں، ایک `requirements.txt`) کے ساتھ،
`python-samples` میٹرکس میں ایک اندراج درکار ہے؛ اندراج شامل ہونے تک کنٹریکٹ ٹیسٹ ناکام رہتا ہے۔ ایسا کوڈ commit نہ کریں جو
`py_compile`.

## commit کے طریقۂ کار

- واضح اور براہِ راست پیغامات کے ساتھ مخصوص نوعیت کے commits کریں۔
- ایجنٹ کی مدد سے کیے گئے commits میں شریک مصنف کی ٹریلر لائن شامل کریں:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- تیار شدہ کیشز، ورچوئل ماحول یا `.env` فائلیں commit نہ کریں (یہ سب git میں نظرانداز ہیں۔).

## مخصوص تبدیلیاں کہاں کریں

| تبدیلی | مقام |
|--------|----------|
| کورس کا بیانیہ / سبق کا متن | `lesson-*/README.md` (صرف ماخذ میں — کبھی نہیں `translations/`) |
| قابلِ عمل کوڈ | `lesson-*/**.py`, `setup_vector_store.py` |
| انحصار | `requirements.txt` فائلیں (ورژن پن کیے رکھیں). Dependabot ہر ہفتے گروپ شدہ اپ ڈیٹس کھولتا ہے؛ انہیں صرف اسی صورت میں ضم کریں جب کورس کا توثیقی ورک فلو کامیاب ہو |
| ماحول کے متغیرات کی دستاویز بندی | `.env.example`، سبق کی سطح کی `.env.example` |
| CI / جامد جانچ | `.github/workflows/` |
| اے آئی معاونین کے لیے کورس کی مہارتیں | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->