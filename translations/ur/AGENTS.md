# AGENTS.md

اے آئی کوڈنگ ایجنٹس کے لیے رہنمائی (اور انسانی معاونین کے لیے) جو اس ریپوزٹری میں کام کر رہے ہیں۔ اگر آپ ایک
خودکار ایجنٹ ہیں جو یہاں تبدیلیاں کر رہا ہے، تو پہلے یہ فائل پڑھیں اور اس پر عمل کریں۔

## یہ ریپوزٹری کیا ہے

**Building AI Agents from Zero to Production** مائیکروسافٹ کا ایک تعلیمی کورس ہے۔ یہ ڈویلپرز کو سکھاتا ہے
ڈیزائن، تعمیر، جانچ، تعیناتی اور آپریشن کرنا **Microsoft Foundry** استعمال کرتے ہوئے
**Microsoft Agent Framework (MAF)**. مواد اسباق کی ایک ترتیب میں منظم ہے، جن میں سے ہر ایک میں ایک
`README.md` اور قابلِ اجرا Python نمونے ہیں۔

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

بنیادی دستاویزات: `README.md` (یہاں سے شروع کریں), `MIGRATION-GUIDE.md` (SDK کی منتقلی کی تفصیلات), `CHANGELOG.md`.

## سنہری اصول

1. **خفیہ معلومات کبھی commit نہ کریں.** صرف `*.env.example` فائلیں ٹریک کی جاتی ہیں؛ اصل `.env` فائلیں
   git سے نظرانداز کی جاتی ہیں۔ نمونوں یا دستاویزات میں endpoints، keys، tokens یا connection strings کو hardcode نہ کریں۔
2. **ان فائلوں کو نہ چھیڑیں `translations/` یا `translated_images/`.** یہ خودکار طور پر تیار کی جاتی ہیں، ایک
   ترجمہ کرنے والی GitHub Action کے ذریعے۔ ان میں کبھی دستی ترمیم نہ کریں؛ ماخذ میں تبدیلیاں صرف اوپری سطح کی سبق کی
   فائلوں میں کریں۔
3. **متروک ماڈلز استعمال نہ کریں.** استعمال کریں **`gpt-5.1`** چیٹ کے لیے/جائزے کے لیے اور **`gpt-5-codex`** کوڈنگ کے لیے۔
   کسی **بھی** ماڈل کو شامل نہ کریں `gpt-4o`, `gpt-4.1`، یا کسی بھی ریٹائرڈ ماڈل کو، اور استعمال نہ کریں *GitHub Models*
   (جو 30 جولائی 2026 کو ریٹائر ہو رہا ہے) — تمام ماڈلز Microsoft Foundry کے ذریعے فراہم کیے جاتے ہیں۔
4. **موجودہ SDK انٹرفیس استعمال کریں.** نمونے اس ورژن کو ہدف بناتے ہیں `agent-framework` (جس کا تعین کیا گیا ہے `requirements.txt`)
   کے ساتھ `FoundryChatClient` اور **Responses API**. پرانے پیٹرنز دوبارہ متعارف نہ کریں
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` کے۔
5. **اصطلاحات کو تازہ رکھیں**: *Microsoft Foundry* ("Azure AI Foundry" نہیں), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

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
جس میں GPT-5 سیریز کا ایک تعینات شدہ ماڈل ہو۔ ہر سبق کی README میں اس کی اپنی پیشگی ضروریات اور مطلوبہ env vars درج ہیں
جو اسے درکار ہیں (سبق کی سطح کی تفصیلات دیکھیں `.env.example` جہاں دستیاب ہوں).

## نمونے چلانا

سبق 2 کے زیادہ تر نمونے ایک مقامی **DevUI** کو ایک مخصوص پورٹ پر چلاتے ہیں (مثلاً 8090–8096)؛ سبق 7 کا A2A
سرور پورٹ 9000 پر سنتا ہے۔ درست کمانڈ کے لیے ہر نمونے کی docstring/اور README دیکھیں
اور پورٹ۔ چونکہ نمونے فعال Foundry endpoints کو کال کرتے ہیں، اس لیے انہیں ایک درست `.env` اور `az login`.

## تبدیلیوں کی توثیق

کوئی یونٹ ٹیسٹ سوٹ نہیں ہے؛ توثیق جامد اور فعال ہے:

- **جامد جانچ (commit کرنے سے پہلے پاس ہونی چاہیے):** ہر نمونے کو byte-compile کریں۔
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell میں:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown لنکس:** CI `static` جاب چلاتا ہے `markdown-link-check`
  (کی ترتیب: `.github/workflows/markdown-link-check-config.json`). نئے بیرونی لنکس کی تصدیق کریں کہ وہ
  درست کھلتے ہیں (HTTP 200).
- **اسموک ٹیسٹ:** `.github/workflows/smoke-test-hosted-agent.yml` AI Smoke Test ایکشن چلاتا ہے
  ایک تعینات شدہ hosted agent کے خلاف (`workflow_dispatch`، OIDC). فعال ایجنٹ چلانے کے لیے Azure تک رسائی درکار ہے۔

CI (`static` جاب) خودکار طور پر تلاش کرتا ہے `.py` فائلوں کو، اس لیے نئے نمونے اس میں ترمیم کیے بغیر شامل ہو جاتے ہیں
workflow میں۔ ایسا کوڈ commit نہ کریں جو ناکام ہو `py_compile`.

## commit کرنے کے اصول

- واضح، حکم دینے والے پیغامات کے ساتھ مختصر اور مرکوز commits کریں۔
- ایجنٹ کی مدد سے کیے گئے commits میں شریک مصنف کا trailer شامل کریں:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- تیار شدہ caches، virtual environments یا `.env` فائلیں (commit نہ کریں؛ یہ سب git سے نظرانداز ہیں۔).

## مخصوص تبدیلیاں کہاں کریں

| تبدیلی | مقام |
|--------|----------|
| کورس کا بیانیہ / سبق کا متن | `lesson-*/README.md` (صرف ماخذ میں — کبھی نہیں `translations/`) |
| قابلِ اجرا کوڈ | `lesson-*/**.py`, `setup_vector_store.py` |
| انحصار | `requirements.txt` (ورژنز کو متعین رکھیں) |
| ماحولیاتی متغیرات کی دستاویزات | `.env.example`، سبق کی سطح پر `.env.example` |
| CI / جامد جانچ | `.github/workflows/` |
| اے آئی معاونین کے لیے کورس کی مہارتیں | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->