# AGENTS.md

AI کوڈنگ ایجنٹس کے لیے رہنمائی (اور انسانی معاونین کے لیے) جو اس ریپوزٹری میں کام کر رہے ہیں۔ اگر آپ
ایک خودکار ایجنٹ ہیں جو یہاں تبدیلیاں کر رہا ہے، تو پہلے یہ فائل پڑھیں اور اس پر عمل کریں۔

## یہ ریپوزٹری کیا ہے

**Building AI Agents from Zero to Production** ڈویلپرز کو سکھاتا ہے
AI ایجنٹس کو ڈیزائن، تعمیر، جانچ، تعینات اور چلانا **Microsoft Foundry** استعمال کرتے ہوئے
**Microsoft Agent Framework (MAF)**. مواد اسباق کی ایک ترتیب میں منظم ہے، اور ہر سبق میں
`README.md` اور چلائے جا سکنے والے Python نمونے شامل ہیں۔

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

بنیادی دستاویزات: `README.md` (یہاں سے شروع کریں), `MIGRATION-GUIDE.md` (SDK کی منتقلی کی تفصیلات), `CHANGELOG.md`.

## سنہری اصول

1. **راز کبھی commit نہ کریں.** صرف `*.env.example` فائلیں ٹریک کی جاتی ہیں؛ اصل `.env` فائلیں
   کو git نظرانداز کرتا ہے۔ نمونوں یا دستاویزات میں endpoints، keys، tokens یا connection strings کو hardcode نہ کریں۔
2. **ان فائلوں کو نہ چھیڑیں `translations/` یا `translated_images/`.** یہ خودکار طور پر ایک
   ترجمے کی GitHub Action کے ذریعے تیار ہوتی ہیں۔ ان میں کبھی دستی ترمیم نہ کریں؛ صرف اعلیٰ سطح کے سبق کی
   فائلوں میں ماخذ کی تبدیلیاں کریں۔
3. **متروک ماڈلز استعمال نہ کریں.** استعمال کریں **`gpt-5.1`** چیٹ کے لیے/جانچ کے لیے اور **`gpt-5-codex`** کوڈنگ کے لیے۔
   متعارف **نہ** کریں `gpt-4o`, `gpt-4.1`، یا کوئی بھی ریٹائر شدہ ماڈل، اور استعمال نہ کریں *GitHub Models*
   (30 جولائی 2026 کو ریٹائر ہوا) — تمام ماڈلز Microsoft Foundry کے ذریعے فراہم کیے جاتے ہیں۔ ماڈلز
   [Microsoft Learn کے شائع کردہ شیڈول کے مطابق](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 دسمبر 2026 تک، `gpt-5-codex` 17 مارچ 2027 کو ریٹائر ہو رہا ہے اور `gpt-5.1` 13 جولائی 2027 کو۔ ہفتہ وار
   `check_model_lifecycle.py` چلانے کا عمل 180 دن پہلے انتباہ دیتا ہے اور 60 دن پہلے ناکام ہو جاتا ہے۔ ایسا ہونے پر
   متبادل تعینات کریں، طے شدہ اقدار تبدیل کریں، `.env.example` فائلیں، `azure.yaml` اور دستاویزات ایک ساتھ اپ ڈیٹ کریں، پھر ضم کرنے سے پہلے
   اسباق کی براہِ راست جانچیں دوبارہ کریں۔
4. **موجودہ SDK انٹرفیس استعمال کریں.** نمونے Agent Framework کے اُن جزوی پیکیجز کو ہدف بناتے ہیں جن کے ورژنز `requirements.txt`
   میں متعین ہیں، `FoundryChatClient` کے ساتھ **Responses API**. پرانے
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` طرزِ استعمال دوبارہ متعارف نہ کریں۔
5. **اصطلاحات کو موجودہ رکھیں**: *Microsoft Foundry* ("Azure AI Foundry" نہیں), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *اپنے AKS کلسٹر پر hosted agent (اپنا AKS لائیں، پیش نظارہ)*.

## سیٹ اپ

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

ضروریات: **Python 3.12+**, ، **Azure CLI**, اور کسی **Microsoft Foundry** پروجیکٹ تک رسائی
جس میں GPT-5 سلسلے کا ماڈل تعینات ہو۔ ہر سبق کی README میں اس کی اپنی پیشگی ضروریات اور درکار env vars درج ہیں
جو اسے درکار ہیں (سبق کی سطح کی `.env.example` تفصیل دیکھیں، جہاں موجود ہو).

## نمونے چلانا

سبق 2 کے زیادہ تر نمونے ایک مقامی **DevUI** مخصوص پورٹ پر (مثلاً 8090–8096)؛ A2A
سرور سبق 7 میں پورٹ 9000 پر سنتا ہے۔ درست کمانڈ کے لیے ہر نمونے کی docstring/اور README میں پورٹ دیکھیں۔ چونکہ نمونے براہِ راست Foundry endpoints کو کال کرتے ہیں، اس لیے انہیں ایک درست
اور `.env` درکار ہے۔ `az login`.

## تبدیلیوں کی توثیق

استعمال کریں [README میں توثیق کی کمانڈز](./README.md#validate-the-samples).
ہر Python معاہداتی ٹیسٹ سوٹ کو اس کے اپنے ماحول میں چلائیں `requirements.txt`.

- **جامد جانچ (کو commit سے پہلے کامیاب ہونا ضروری ہے):** ہر نمونے کو byte-compile کریں۔
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell میں:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown روابط:** CI تمام ماخذ Markdown کو lychee کے ذریعے جانچتا ہے۔ مقامی anchors کو آف لائن جانچیں
  اور عوامی روابط کو اس کے ذریعے `.github/lychee.toml`.
- **آف لائن معاہداتی ٹیسٹ:** `tests/test_repository_contracts.py` جب کسی azd
  `azure.yaml` کا ہدف کسی غائب پروجیکٹ، entry point یا Dockerfile کی طرف ہو، ایسی variable پڑھے جس کی کسی README میں دستاویز نہ ہو، یا
  `.env.example` میں، یا جب CI matrix میں کوئی ٹیسٹ سوٹ موجود نہ ہو، تو build ناکام کر دیتا ہے۔ یہ ماخذ میں
  متروک ماڈلز، پرانے clients، GitHub Models endpoints اور فعال شناخت کنندگان یا راز بھی تلاش کرتا ہے۔ اس کے
  پیغامات میں فائل اور قاعدے کا نام ہوتا ہے، ملنے والی قدر نہیں۔
- **azd کی تعریفیں اور دستاویزی کمانڈز:** یہ `manifests` CI job میں درج azd extensions انسٹال کرتا ہے
  میں، `.github/azd-extensions.txt`چلاتا ہے `azd ai agent doctor --local-only` ہر `azure.yaml` میں جسے یہ ڈھونڈتا ہے، اور چلاتا ہے
  ، جو Markdown مثالوں اور `python .github/scripts/check_azd_docs.py`کی جانچ کرتا ہے
  GitHub Actions `run:` ایسی کمانڈز کے لیے `azd` جن کی کمانڈز، ذیلی کمانڈز اور flags انسٹال شدہ
  CLI میں موجود نہیں۔ Pull requests میں azd اور extensions کے متعین ورژنز استعمال ہوتے ہیں؛ ہفتہ وار شیڈول تازہ ترین ریلیز بھی چلاتا ہے
  تاکہ upstream کی تبدیلی سیکھنے والوں تک پہنچنے سے پہلے یہاں سامنے آ جائے۔ (`azd ext install
  microsoft.foundry`)کو رکھیں
  `docs-check: skip` code block سے پہلے والی سطر پر، تاکہ ریٹائر شدہ کمانڈ کی جان بوجھ کر دی گئی مثال کو جانچ سے مستثنیٰ کیا جا سکے۔
  مقامی طور پر وہی extensions انسٹال کریں، پھر ریپوزٹری کی جڑ سے اس اسکرپٹ کو چلائیں۔
- **ماڈل کا لائف سائیکل:** ہفتہ وار شیڈول اور دستی طور پر چلانے پر (pull requests پر نہیں، کیونکہ یہ
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ماخذ میں استعمال ہونے والے ہر ماڈل کا نام تلاش کرتا ہے
  اور اس کا Learn کے ریٹائرمنٹ شیڈول سے موازنہ کرتا ہے۔ یہ ریٹائرمنٹ سے 180 دن پہلے انتباہ دیتا ہے اور
  60 دن پہلے، یا ماڈل کے ریٹائر ہونے پر ناکام ہو جاتا ہے۔ کورس میں ممنوع ماڈلز کو نظرانداز کیا جاتا ہے۔
- **اسموک ٹیسٹ:** `.github/workflows/smoke-test-hosted-agent.yml` کسی موجودہ hosted،
  طے شدہ prompt، یا managed harness deployment کو استعمال کر سکتا ہے (`workflow_dispatch` پر `main`، OIDC).
  PR جانچ کے لیے Azure credentials یا deployments درکار نہیں۔ AKS کی میزبانی کا سبق
  (سبق 8) صرف آف لائن جانچا جاتا ہے: unit tests اور `azd ai agent doctor --local-only`.

CI خودکار طور پر تلاش کرتا ہے `.py` فائلیں اور `azure.yaml` تعریفیں، اس لیے نئے نمونوں کی جانچ کے لیے
workflow میں ترمیم کیے بغیر ہی ان کا احاطہ ہو جاتا ہے۔ نیا ٹیسٹ سوٹ (ایک `tests/` فولڈر میں، ایک `requirements.txt`) کے ساتھ، matrix میں ایک اندراج چاہتا ہے
`python-samples` ؛ اس اندراج کے شامل ہونے تک معاہداتی ٹیسٹ ناکام رہتا ہے۔ ایسا کوڈ commit نہ کریں جو
`py_compile`.

## Commit کے اصول

- واضح اور ہدایتی پیغامات کے ساتھ مرکوز commits لکھیں۔
- ایجنٹ کی مدد سے کیے گئے commits میں شریک مصنف کا trailer شامل کریں:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- تیار کردہ caches، virtual environments یا `.env` فائلیں commit نہ کریں (یہ سب git کے ذریعے نظرانداز کیے جاتے ہیں).

## مخصوص تبدیلیاں کہاں کریں

| تبدیلی | مقام |
|--------|----------|
| کورس کا بیانیہ / سبق کا متن | `lesson-*/README.md` (صرف ماخذ میں — کبھی نہیں `translations/`) |
| چلنے کے قابل کوڈ | `lesson-*/**.py`, `setup_vector_store.py` |
| انحصار | `requirements.txt` فائلیں (ورژنز کو متعین رکھیں). Dependabot ہر ہفتے گروپ کی صورت میں اپ ڈیٹس کھولتا ہے؛ انہیں صرف اسی وقت ضم کریں جب کورس کا توثیقی workflow کامیاب ہو |
| ماحولیاتی متغیرات کی دستاویزات | `.env.example`، سبق کی سطح کی `.env.example` |
| CI / جامد جانچ | `.github/workflows/` |
| AI معاونین کے لیے کورس کی مہارتیں | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->