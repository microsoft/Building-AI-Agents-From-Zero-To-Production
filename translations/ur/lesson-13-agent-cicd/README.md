# سبق 13: CI/CD کے ساتھ ایجنٹس بھیجیں/CI/CD

سبق 4 اور 5 میں آپ نے Developer Onboarding ایجنٹ کو دستی طور پر تعینات کیا تھا، ساتھ `azd deploy`. یہ پہلی ریلیز کے لیے ٹھیک ہے۔ دسویں ریلیز کے لیے نہیں: کسی کو یاد نہیں رہتا کہ کون سا ورژن لائیو ہے، کوئی چیکس دوبارہ نہیں چلاتا، اور پرامپٹ کی خراب تبدیلی کسی کے پڑھنے سے پہلے صارفین تک پہنچ جاتی ہے۔

اس سبق میں آپ اسی ایجنٹ کے گرد ایک پائپ لائن بنائیں گے۔ ہر پل ریکویسٹ کا جائزہ لیا جائے گا۔ ہر مرج کو بنایا، ٹیسٹ، اسٹیجنگ پر تعینات اور اسموک ٹیسٹ کیا جائے گا، اور صرف کسی شخص کی منظوری کے بعد پروڈکشن میں بھیجا جائے گا۔ آپ کو GitHub Actions کے دو ایسے ورک فلو ملیں گے جنہیں فوراً کاپی کیا جا سکتا ہے، ایک اسموک ٹیسٹ فائل جسے آپ اپنے لیپ ٹاپ پر دوبارہ چلا سکتے ہیں، ایک مختصر ایویلیوایشن، اور رول بیک کے مراحل۔

> **حیثیت:** 10 دسمبر 2026 کو جانچا گیا۔ `azd ai eval` کمانڈ (ایکسٹینشن `azure.ai.evaluations` 1.0.0-beta.2) اور `microsoft/ai-agent-evals` GitHub Action **بیٹا**, اور hosted agents کے لیے Learn کی CI/CD رہنمائی کے کچھ حصے **(پیش نظارہ)**. کمانڈز اور آؤٹ پٹ تبدیل ہو سکتے ہیں۔ Learn کے صفحات درج ہیں [ذرائع](#sources).

> **کیا جانچا گیا ہے:** آف لائن ٹیسٹس `tests/test_agent_cicd.py` اور `actionlint` دونوں ورک فلو ٹیمپلیٹس کی جانچ کرتے ہیں۔ ورک فلو میں چلائی جانے والی کمانڈز کو azd 1.40.2 اور `azure.ai.agents` 1.3.1. **کے ساتھ ایک عارضی Microsoft Foundry پروجیکٹ پر ہاتھ سے دوبارہ چلایا گیا۔ GitHub-hosted ورک فلو نہیں چلایا گیا، اور `azd pipeline config` نہیں چلایا گیا.** مکمل فہرست یہاں ہے [کیا جانچا گیا ہے](#what-is-validated).

## سیکھنے کے مقاصد

اس سبق کے بعد آپ یہ کر سکیں گے:

- بتا سکیں گے کہ ایجنٹ ڈیلیور کرنا ایک عام ایپ ڈیلیور کرنے سے کیسے مختلف ہے۔
- GitHub سے Azure میں پاس ورڈ کے بغیر سائن ان (OIDC)سیٹ اپ کریں، اور جانیں کہ بالکل کیا `azd pipeline config` بناتا ہے۔
- ایویلیوایشن کی کامیابی کی شرح کے مطابق پل ریکویسٹس کو روکیں `azd ai eval`.
- اسٹیجنگ پر تعینات کریں، اسموک ٹیسٹ کریں، اور منظوری کے بعد پروڈکشن میں بھیجیں، بغیر کسی غیر ٹیسٹ شدہ ورژن کو ٹریفک بھیجے۔
- اینڈ پوائنٹ کو کسی معلوم طور پر درست ورژن کی طرف موڑ کر رول بیک کریں۔
- پائپ لائن کو کم خرچ رکھیں، fork پل ریکویسٹس کے لیے محفوظ بنائیں، اور سپلائی چین حملوں سے محفوظ کریں۔

## پیشگی تقاضے

| آپ کو درکار ہے | وجہ |
| --- | --- |
| سبق 4 کا hosted agent، کم از کم ایک بار تعینات کیا ہوا | پائپ لائن تعینات کرتی ہے `lesson-4-agentdeployment/hosted-agent`. |
| [سبق 3](../lesson-3-agent-evals/README.md) (ایویلیوایشنز) | گیٹ میں judge کے اسکور والے evaluators کا تصور دوبارہ استعمال ہوتا ہے۔ |
| ایک GitHub repository جسے آپ ایڈمنسٹر کر سکتے ہوں، اور اس میں environments | Environments میں منظوریوں اور ہر مرحلے کے متغیرات رکھے جاتے ہیں۔ GitHub Free پلان میں environments صرف عوامی repositories کے لیے دستیاب ہیں۔ |
| Azure Developer CLI (`azd`) 1.40.2 یا بعد کا ورژن | ٹیمپلیٹس میں 1.40.2 مقرر ہے۔ |
| اس `azure.ai.agents` ایکسٹینشن (1.3.1) | اسے اس کمانڈ سے انسٹال کریں `azd extension install azure.ai.agents --version 1.3.1`. |
| اس `azure.ai.evaluations` ایکسٹینشن (**بیٹا**, 1.0.0-beta.2) | اسے اس کمانڈ سے انسٹال کریں `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. یہ `microsoft.foundry` ایکسٹینشن پیکیج اسے شامل نہیں کرتا، اس لیے اسے واضح طور پر انسٹال کریں۔ |
| Python 3.13 | سبق 4 کے ایجنٹ کے ٹیسٹس CI میں 3.13 پر چلتے ہیں۔ |
| GitHub CLI (`gh`) | متغیرات سیٹ کرتا اور ایکشن کے پنز کی تصدیق کرتا ہے۔ |
| `jq` اور `yq` (اختیاری) | اپنی مشین پر ورک فلو کے مراحل دوبارہ چلائیں۔ ٹیمپلیٹس میں وہ کاپیاں استعمال ہوتی ہیں جو GitHub-hosted runners پر پہلے سے موجود ہیں۔ |
| Microsoft Entra ایپ رجسٹریشن بنانے اور Foundry پروجیکٹ پر رولز تفویض کرنے کی اجازت | OIDC کے لیے پائپ لائن کی ایک شناخت درکار ہے۔ اگر آپ یہ نہیں کر سکتے تو کسی منتظم سے کہیں۔ |

ٹیمپلیٹس ماڈل کی تعیناتی کا نام اس `MODEL_DEPLOYMENT` متغیر سے حاصل کرتے ہیں، اور کورس `gpt-5.1` چیٹ اور ایویلیوایشن جج کے لیے استعمال کرتا ہے۔ ماڈلز مقررہ شیڈول کے مطابق ریٹائر ہوتے ہیں، اس لیے [ماڈل ریٹائرمنٹ کا شیڈول](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) اس سے پہلے دیکھ لیں کہ کئی ماہ چلنے والی پائپ لائن کے لیے کون سی تعیناتی منتخب کرنی ہے۔

## ایجنٹ کی ڈیلیوری ایپ کی ڈیلیوری سے کیسے مختلف ہے

ایجنٹ پائپ لائن کے مراحل بھی باقی پائپ لائنوں جیسے ہیں: بنانا، ٹیسٹ کرنا، تعینات کرنا، ریلیز کرنا۔ فرق یہ ہے کہ ہر مرحلہ کیا ضمانت دے سکتا ہے۔

| پہلو | عام ایپ کی پائپ لائن | ایجنٹ کی پائپ لائن |
| --- | --- | --- |
| کامیاب ٹیسٹ کا مطلب | ایک جیسا اِن پٹ، ایک جیسا آؤٹ پٹ۔ آپ برابری کی تصدیق کرتے ہیں۔ | ایک ہی پرامپٹ پر ہر بار مختلف الفاظ میں جواب ملتا ہے۔ **اسموک کیسز** ایجنٹ کے فعال اور اپنے دائرۂ کار میں ہونے کی تصدیق کے لیے غیر سخت، حروف کے بڑے چھوٹے ہونے سے قطع نظر، ذیلی سٹرنگز چیک کرتے ہیں۔ ایک **ایویلیوایشن** معیار کو اسکور کرتا ہے: ایک judge ماڈل ڈیٹاسیٹ پر جوابات کو ریٹ کرتا ہے، اور گیٹ کی بنیاد کامیابی کی شرح ہے، نہ کہ "سب سبز ہیں"۔ |
| کسی commit کے بغیر کیا بدلتا ہے | تقریباً کچھ نہیں: انحصارات لاک ہوتے ہیں۔ | ماڈل کی تعیناتی کے (ورژن ریٹائر ہوتے ہیں، کوٹا بدلتا ہے), ٹول کے اینڈ پوائنٹس اور ویکٹر اسٹور کا مواد۔ ایک ہی commit اگلے ہفتے مختلف طور پر کام کر سکتا ہے، اس لیے شیڈول کے مطابق بھی چیکس چلائیں ([سبق 12](../lesson-12-production-monitoring/README.md)). |
| تعیناتی بمقابلہ ریلیز | تعیناتی ہی ریلیز ہے۔ | `azd deploy` ایک نیا، ناقابلِ تغیر ایجنٹ **ورژن**. جب تک آپ کوئی ورژن پن نہ کریں، ایجنٹ کا اینڈ پوائنٹ تازہ ترین ورژن فراہم کرتا ہے۔ ریلیز کرنا روٹنگ کی تبدیلی ہے، اس لیے پہلے پروڈکشن ورژن پن کریں۔ |
| رول بیک | پرانا بلڈ دوبارہ تعینات کریں۔ | اینڈ پوائنٹ کو کسی پرانے ورژن کی طرف موڑیں۔ ورژن اس وقت تک برقرار رہتے ہیں جب تک آپ انہیں حذف نہ کریں، اور ورژن نمبر دوبارہ استعمال نہیں ہوتے۔ |
| شناختیں | تعیناتی کی ایک شناخت۔ | پائپ لائن کی شناخت تعیناتی کرتی ہے۔ ہر ایجنٹ کی اپنی شناخت رن ٹائم پر ماڈلز اور ٹولز کو کال کرتی ہے۔ ہر شناخت کو صرف مطلوبہ رولز دیں۔ |
| Environments | اکثر ایک ایپ، کئی سلاٹس کے ساتھ۔ | Learn ہر environment کے لیے ایک Foundry پروجیکٹ تجویز کرتا ہے۔ |
| ٹیسٹ رن کی لاگت | CPU منٹس۔ | ماڈل کے ٹوکن بھی۔ اس سبق کے ری پلے میں پانچ قطاروں والی ایویلیوایشن نے تقریباً 10 سے 12 ہزار judge ٹوکن استعمال کیے اور لگ بھگ ایک منٹ لیا۔ |

## اس سبق میں کیا ہے

| راستہ | یہ کیا ہے |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push to `main`: بلڈ اور ٹیسٹ، اسٹیجنگ پر تعیناتی، اسموک ٹیسٹ، پھر منظوری کے بعد پروڈکشن میں بھیجنا۔ |
| `workflows/evaluate-agent.yml` | پل ریکویسٹ گیٹ: سب کے لیے آف لائن چیکس، اور اسی repository کی پل ریکویسٹس کے لیے لائیو ایویلیوایشن۔ |
| `smoke-cases.json` | پانچ ایسے اسموک کیسز جنہیں دوبارہ چلایا جا سکتا ہے، اسی ساخت میں جو کورس کا اسموک ورک فلو استعمال کرتا ہے۔ |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | ایویلیوایشن کی تعریف اور اس کا پانچ قطاروں والا ڈیٹاسیٹ۔ |
| `evals/evidence.jq` | صرف اجازت یافتہ فہرست سے ثبوت کا artifact بناتا ہے، تاکہ ایجنٹ کے جوابات رن سے باہر نہ جائیں۔ |
| `rollback.md` | رول بیک کے مراحل۔ |

ورک فلوز اس فولڈر میں ہیں، `.github/workflows/`میں نہیں، اس لیے وہ کورس کی repository میں کبھی نہیں چلتے۔ انہیں استعمال کرنے کے لیے اپنی repository میں کاپی کریں ([مرحلہ 5](#step-5-copy-and-adapt-the-templates)).

## پائپ لائن ایک نظر میں

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| گیٹ | کہاں | پائپ لائن کب روکتی ہے |
| --- | --- | --- |
| یونٹ ٹیسٹس | `build-test`, `offline-checks` | ایجنٹ کا کوئی بھی ٹیسٹ ناکام ہو، یا ایجنٹ کے پاس ٹیسٹس نہ ہوں۔ |
| `azd ai agent doctor --local-only` | `build-test` | پروجیکٹ کی تعریف یا پیکیجنگ فائلیں خراب ہوں۔ Azure میں سائن اِن درکار نہیں۔ |
| اسموک کیسز | `deploy-staging`, `promote-production` | تعینات شدہ ورژن جواب نہ دے، یا اپنے کردار سے باہر جائے۔ |
| ایویلیوایشن کی کامیابی کی شرح | `live-eval` | 80 فیصد سے کم قطاریں کامیاب ہوں۔ |
| Environment کی منظوری | `evaluation`, `production` | ضروری جائزہ لینے والے نے منظوری نہ دی ہو۔ |
| فراہم کردہ ورژن کی جانچ | `promote-production` | اینڈ پوائنٹ وہ ورژن فراہم نہ کر رہا ہو جسے آپ نے ابھی فروغ دیا ہے۔ |

## مرحلہ 1: اپنی مشین پر چیکس چلائیں

وہی چلائیں جو `build-test` جاب چلاتا ہے، تاکہ ناکام پائپ لائن آپ کے لیے اچانک نہ ہو۔

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

پھر آف لائن پروجیکٹ چیک چلائیں۔ اس کے لیے سائن اِن درکار نہیں: Foundry پروجیکٹ کی جگہ عارضی قدریں استعمال ہوتی ہیں۔

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

اگر کم از کم ایک چیک کامیاب ہو اور کوئی ناکام نہ ہو تو کمانڈ 0 کے ساتھ ختم ہوتی ہے؛ کوئی بھی چیک ناکام ہو تو 1 کے ساتھ، اور تمام چیکس چھوڑ دیے جائیں تو 2 کے ساتھ۔ `azd env new` نئے environment کو ڈیفالٹ بناتا ہے، اس لیے مکمل ہونے پر `.azure/offline` فولڈر حذف کریں اور `azd env select <your-environment>` چلائیں تاکہ اپنے environment پر واپس جا سکیں۔

## مرحلہ 2: اسموک کیسز دوبارہ چلائیں

`smoke-cases.json` اس کی ساخت وہی ہے جو کورس کا اسموک ورک فلو استعمال کرتا ہے۔ ہر کیس ایجنٹ کے Responses اینڈ پوائنٹ پر ایک پرامپٹ بھیجتا ہے اور جواب کو جانچتا ہے:

| تصدیق | مطلب |
| --- | --- |
| `status` | HTTP اسٹیٹس لازماً مماثل ہونا چاہیے۔ |
| `contains_any` | کم از کم ایک لفظ موجود ہونا چاہیے۔ |
| `contains_all` | ہر لفظ موجود ہونا چاہیے۔ |
| `contains_none` | ان میں سے کوئی لفظ موجود نہیں ہونا چاہیے۔ |

مماثلت میں بڑے اور چھوٹے حروف کا فرق نہیں کیا جاتا، اس لیے ایجنٹ کے جواب کے الفاظ بدلنے پر بھی یہ کام کرتا ہے۔ `save_response_id_as` اور `use_previous_response_id` دو باریوں کو جوڑتے ہیں، جو وہ طریقہ ہے جس سے `threading-turn-2` جانچتا ہے کہ ایجنٹ کو آپ کی بات یاد ہے۔

اسموک کیسز کم اور کم خرچ رکھیں۔ یہ ثابت کرتے ہیں کہ ایجنٹ فعال اور اپنے دائرۂ کار میں ہے۔ ایویلیوایشن معیار کو جانچتی ہے۔

پائپ لائن یہ کیسز اس `JFolberth/ai-smoketest` ایکشن سے چلاتی ہے۔ آپ اسی رنر اسکرپٹ کو، اسی commit پر پن کر کے، اپنے لیپ ٹاپ سے چلا سکتے ہیں۔ پہلے ایجنٹ تعینات کریں اور بنائے گئے ورژن کو پڑھیں:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

اس `show` آؤٹ پٹ میں IDs شامل ہیں، اس لیے صرف مطلوبہ فیلڈز پڑھیں: `name`, `version` اور `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

بدلیں `--agent-version 1` اس ورژن سے `show` جو رپورٹ ہوا تھا۔ اینڈ پوائنٹ کے فراہم کردہ ورژن کو ٹیسٹ کرنے کے لیے یہ فلیگ شامل نہ کریں۔ `FOUNDRY_PROJECT_ENDPOINT` کو `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. حذف کریں `smoke-tests.py` کام مکمل ہونے پر۔ یہ ڈاؤن لوڈ کی گئی کاپی ہے، سبق کا حصہ نہیں۔

## مرحلہ 3: GitHub کو کسی راز کے بغیر Azure میں سائن اِن کرنے دیں

OpenID Connect (OIDC) ورک فلو کو مختصر مدت کے GitHub ٹوکن کے بدلے Azure ٹوکن لینے دیتا ہے۔ آپ کوئی پاس ورڈ محفوظ نہیں کرتے۔ Azure ایک **وفاقی اسناد** پر بھروسا کرتا ہے، جو کہتی ہے: اس repository سے، اس subject کے ساتھ آنے والے ٹوکن اس ایپ کے طور پر کام کر سکتے ہیں۔ `azure/login` ایکشن یہ تبادلہ کرتا ہے۔ `azd config set auth.useAzCliAuth true` پھر azd کو وہی Azure CLI سیشن دوبارہ استعمال کرنے دیتا ہے۔

شناخت بنانے کے آپ کے پاس دو طریقے ہیں:

| | `azd pipeline config` | دستی (پورٹل یا `az`) |
| --- | --- | --- |
| محنت | ایک انٹرایکٹو کمانڈ۔ | زیادہ مراحل۔ |
| رولز | ڈیفالٹ طور پر Contributor اور User Access Administrator تفویض کرتا ہے۔ `--principal-role` رولز بدلتا ہے۔ | آپ Learn کی تجویز کے مطابق یہ تفویض کرتے ہیں: **Foundry User** اور **Contributor** Foundry پروجیکٹ پر۔ |
| وفاقی اسناد | صرف برانچ اور پل ریکویسٹ کے subjects۔ | آپ کے استعمال کردہ ہر subject کے لیے ایک، بشمول environments۔ |
| متغیرات | repository کے متغیرات لکھتا ہے۔ | آپ انہیں لکھتے ہیں۔ |
| موزوں ہے | سینڈ باکس سبسکرپشن میں سیکھنے کے لیے۔ | مشترکہ اور پروڈکشن سبسکرپشنز کے لیے۔ |

### کیا `azd pipeline config` کرتا ہے

`azd pipeline config` انٹرایکٹو ہے۔ یہ `--no-prompt`کے ساتھ نہیں چل سکتا، چاہے azd خود CI میں no-prompt موڈ آن کر دے۔ چونکہ یہ آپ کے tenant میں تبدیلی کرتا ہے، اس سبق نے **نہیں** چلایا۔ نیچے دی گئی وضاحت کمانڈ کی مدد اور azd 1.40.2 کے سورس سے لی گئی ہے۔

```bash
azd pipeline config
```

یہ کمانڈ:

1. بناتی ہے، یا دوبارہ استعمال کرتی ہے (`--principal-id`, `--principal-name`)Microsoft Entra ایپ رجسٹریشن اور سروس پرنسپل۔
2. اسے رولز تفویض کرتی ہے۔ ڈیفالٹ آپ کی سبسکرپشن پر Contributor اور User Access Administrator ہے، جو تعیناتی پائپ لائن کی ضرورت سے کہیں زیادہ ہے۔
3. اس issuer کے ساتھ وفاقی اسناد شامل کرتی ہے `https://token.actions.githubusercontent.com` اور اس audience کے ساتھ `api://AzureADTokenExchange`. اس کے subjects یہ ہیں `repo:<owner>/<repo>:pull_request`, آپ کی موجودہ برانچ، اور `main`.
4. repository سیٹ کرتی ہے **متغیرات**, secrets نہیں: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` اور `AZURE_CLIENT_ID`. یہ IDs اسناد نہیں ہیں۔ Secrets صرف `pipeline.secrets` میں موجود `azure.yaml`.
5. ایک ابتدائی `.github/workflows/azure-dev.yml` شامل کرتی ہے، اگر آپ کی repository میں کوئی نہ ہو۔ یہ پن نہیں کیا گیا اور اس میں اعلیٰ سطح پر `id-token: write`ہے، اس لیے اس سبق کے ٹیمپلیٹس استعمال کریں۔

یہ **نہیں** GitHub ماحولیات کے لیے federated credentials بناتا۔ اگر آپ نے پرانا azd استعمال کیا تھا اور آپ کے Bicep یا Terraform پیرامیٹرز میں اقتباسات، بیک سلیش یا نئی سطریں ہیں، تو azd 1.40.2 پر اپ گریڈ کرنے کے بعد اسے دوبارہ چلائیں، کیونکہ اس ریلیز نے ان اقدار کے ذخیرہ ہونے کا طریقہ بدل دیا (ریلیز نوٹس دیکھیں [ماخذ](#sources)).

استعمال نہ کریں `--auth-type client-credentials` اس پائپ لائن کے لیے۔ یہ ایک طویل مدتی راز بناتا ہے، جس سے بچنے کے لیے OIDC بنایا گیا ہے۔

### ماحول کی اسناد شامل کریں

ایسا جاب جو اعلان کرتا ہے `environment:` OIDC سبجیکٹ حاصل کرتا ہے `repo:<owner>/<repo>:environment:<name>`۔ ٹیمپلیٹس کے تینوں ماحول کے لیے اپنی الگ federated credential درکار ہے:

| جاب | ماحول | سبجیکٹ |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

اسے بطور محفوظ کریں `credential-production.json`, پھر باقی دو کے لیے ان کے اپنے نام اور سبجیکٹ کے ساتھ دہرائیں۔ سبق کے دوران یہ مرحلہ نہیں چلایا گیا تھا:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

پھر شناخت کو کوڈ کی تعیناتی کے لیے وہ کردار دیں جن کی Learn فہرست دیتا ہے، **Foundry User** اور **Contributor**, ہدف Foundry پروجیکٹ پر۔ تفویض کا دائرہ پروجیکٹ تک محدود رکھیں، سبسکرپشن تک نہیں۔ کنٹینر کی تعیناتیوں کے لیے Azure Container Registry کے اضافی کردار درکار ہیں۔ پروڈکشن کے لیے الگ Foundry پروجیکٹ، اور بہتر یہ کہ الگ شناخت، استعمال کریں۔

## مرحلہ 4: ماحول اور متغیرات بنائیں

ماحول بنائیں **ترتیبات** > **ماحول**:

| ماحول | استعمال کرنے والا | تحفظ |
| --- | --- | --- |
| `evaluation` | پل ریکویسٹ کی براہِ راست جانچ | مطلوبہ جائزہ کار۔ اسی ریپوزٹری کی پل ریکویسٹ ورک فلو فائل میں ترمیم کر سکتی ہے، اس لیے یہ منظوری غیر جائزہ شدہ کوڈ کو Azure تک پہنچنے سے روکنے کا کنٹرول ہے۔ |
| `staging` | اسٹیجنگ پر تعینات کریں | تعیناتی کی شاخیں: `main` صرف۔ |
| `production` | پروڈکشن میں ترقی دیں | مطلوبہ جائزہ کار (زیادہ سے زیادہ چھ), **اپنے جائزے کو روکیں**, تعیناتی کی شاخیں: `main` صرف۔ |

کسی جاب کا `environment:` طے کرتا ہے کہ وہ کس ماحول کے متغیرات اور راز پڑھتا ہے، اور ماحول کے راز کسی جاب تک صرف اس کی منظوریوں کے بعد پہنچتے ہیں۔ اسی لیے ٹیمپلیٹس ہر ماحول سے Foundry کی قدریں پڑھتے ہیں۔ واحد استثنا `AGENT_EVAL_ENABLED`ہے: `live-eval` جاب کا `if:` اس سے پہلے جانچا جاتا ہے کہ اس کا ماحول معلوم ہو، اس لیے اس سوئچ کو ایک **ریپوزٹری** متغیر ہونا چاہیے۔

یہ متغیرات شامل کریں **ہر** ماحول میں، اور اسی ماحول کی اپنی قدروں کے ساتھ۔ استعمال کریں `gh variable set` یا ترتیبات کا صفحہ:

| نام | قدر |
| --- | --- |
| `AZURE_CLIENT_ID` | ایپ رجسٹریشن کا ایپلیکیشن (کلائنٹ) آئی ڈی۔ |
| `AZURE_TENANT_ID` | آپ کا Entra ٹیننٹ آئی ڈی۔ |
| `AZURE_SUBSCRIPTION_ID` | وہ سبسکرپشن جس میں Foundry پروجیکٹ ہے۔ |
| `AZURE_LOCATION` | پروجیکٹ کا خطہ، مثلاً `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | پروجیکٹ کا Azure وسائل آئی ڈی، `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | اس پروجیکٹ میں ماڈل ڈیپلائمنٹ کا نام، مثلاً `gpt-5.1`. |
| `VECTOR_STORE_ID` | وہ ویکٹر اسٹور جس میں سبق 4 کا ایجنٹ تلاش کرتا ہے۔ |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

پھر براہِ راست جانچ کو فعال کریں۔ یہ اس وقت تک بند رہتی ہے جب تک آپ ریپوزٹری کا یہ متغیر مقرر نہ کریں:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### راز یا متغیرات؟

| قدر | اس طور پر محفوظ کریں | وجہ |
| --- | --- | --- |
| کلائنٹ، ٹیننٹ اور سبسکرپشن آئی ڈیز | متغیر (یا اگر آپ کی تنظیم ترجیح دے تو ماحول کا راز) | یہ شناخت بتاتے ہیں۔ یہ اسناد نہیں ہیں: federated credential کا سبجیکٹ طے کرتا ہے کہ کون سائن ان کر سکتا ہے۔ ٹیمپلیٹس پڑھتے ہیں `secrets.X || vars.X`، اس لیے دونوں میں سے کوئی بھی طریقہ ٹھیک ہے۔ |
| Foundry اینڈپوائنٹ، پروجیکٹ آئی ڈی، ماڈل کا نام | متغیر | ترتیب۔ |
| پاس ورڈ، کلیدیں، کلائنٹ راز | کہیں بھی نہیں۔ | OIDC انہیں غیر ضروری بنا دیتا ہے۔ اگر آپ کوئی شامل کریں، تو اسے ماحول کے راز کے طور پر محفوظ کریں اور کبھی پرنٹ نہ کریں۔ |

## مرحلہ 5: ٹیمپلیٹس نقل کریں اور ان کے مطابق تبدیلی کریں

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

پش کرنے سے پہلے ان میں تبدیلی کریں:

| مقام | کیا |
| --- | --- |
| `env:` ہر فائل کے اوپری حصے میں | `AGENT_DIR`, `SERVICE` (سروس کا نام `azure.yaml`), `SMOKE_CASES`، اور مقررہ ورژنز۔ |
| `paths:` فلٹرز | فلٹرز نہیں پڑھ سکتے `env`، اس لیے لفظی راستے بھی تبدیل کریں۔ |
| `PASS_RATE`, `MAX_ROWS` | حد کی حدِ نصاب اور ڈیٹاسیٹ کے سائز کی حد `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` اور اپنا ڈیٹاسیٹ۔ |

ٹیمپلیٹس میں ہر ایکشن مکمل commit SHA پر مقفل ہے، اور اس کے بعد والے تبصرے میں ورژن درج ہے۔ ہر مقفل ورژن خود جانچیں۔ یہ کمانڈ وہ commit دکھاتی ہے جس کی طرف ٹیگ اشارہ کرتا ہے:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

کے لیے `actions/checkout` پر `v7.0.1` یہ دکھاتا ہے `3d3c42e5aac5ba805825da76410c181273ba90b1`، جو ٹیمپلیٹس میں موجود قدر ہے۔

## تعیناتی کا ورک فلو کیسے کام کرتا ہے

`deploy-hosted-agent.yml` پش پر چلتا ہے `main` جس میں ایجنٹ، اسموک کیسز یا ورک فلو تبدیل ہوں، اور مطالبے پر بھی۔ اس کی اعلیٰ سطحی `permissions` خالی ہیں۔ ہر جاب صرف اپنی ضرورت کی اجازتیں مانگتا ہے، اور صرف دو تعیناتی جابز کو `id-token: write`.

### بنائیں اور ٹیسٹ کریں

`build-test` کو Azure تک رسائی نہیں ہے۔ یہ ایجنٹ کے انحصارات انسٹال کرتا ہے، اس کے یونٹ ٹیسٹ چلاتا ہے (اور اگر کوئی ٹیسٹ نہ ہو تو ناکام ہو جاتا ہے، کیونکہ ٹیسٹ کے بغیر پائپ لائن کسی چیز کو روک نہیں سکتی)، توثیق کرتا ہے `smoke-cases.json` کے ساتھ `jq`، پھر چلاتا ہے `azd ai agent doctor --local-only` پلیس ہولڈر قدروں کے ساتھ۔

### اسٹیجنگ پر تعینات کریں

`deploy-staging` میں چلتا ہے `staging` ماحول، ایک وقت میں ایک (`cancel-in-progress: false`، تاکہ نئی رن تعیناتی کو درمیان میں روکنے کے بجائے انتظار کرے)۔ یہ OIDC کے ذریعے سائن ان کرتا ہے، پھر:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` ایک نئے رنر پر چلتا ہے، اس لیے ورک فلو ایجنٹ کی ہر وہ قدر مقرر کرتا ہے جس کی `azure.yaml` کو ضرورت ہے: ٹیننٹ، پروجیکٹ اینڈپوائنٹ اور آئی ڈی، ماڈل ڈیپلائمنٹ، اور ویکٹر اسٹور۔ ورک فلو `show` آؤٹ پٹ کو اس کے تحت ایک فائل میں لکھتا ہے `$RUNNER_TEMP` اور صرف ورژن اور اسٹیٹس پرنٹ کرتا ہے۔ اسٹیٹس ہونا چاہیے `active`۔ پھر اسموک کیسز عین اسی ورژن کے خلاف چلتے ہیں۔

تعیناتی سے پہلے، ورک فلو یقینی بناتا ہے کہ `azure.yaml` ایجنٹ کے `.agentignore`میں درج ہو۔ azd پیکیج بناتا ہے `azure.yaml` کوڈ کے ساتھ، الا یہ کہ آپ اسے خارج کریں، اور پروڈکشن جاب ترمیم کرتا ہے `azure.yaml` رنر کے ورک اسپیس میں۔ اخراج کے بغیر، روٹنگ کی تبدیلی پیکیج کو بدل دے گی اور نیا ورژن بنائے گی۔

### پروڈکشن میں ترقی دیں

`promote-production` جائزہ کار کا انتظار کرتا ہے۔ جائزہ کار پش کے کئی گھنٹے بعد منظوری دے سکتا ہے، اس لیے جاب ایک حفاظتی جانچ سے شروع ہوتا ہے: اگر `main` میں اس رن کے بنائے ہوئے commit سے نیا commit موجود ہو، تو یہ رک جاتا ہے۔ اس کے بجائے نئی رن منظور کریں۔ پھر:

1. **وہ ورژن معلوم کریں جو اس وقت پروڈکشن فراہم کر رہا ہے.** نئے رنر میں ایجنٹ کے لیے azd کی کوئی حالت نہیں ہوتی، اس لیے جاب Foundry REST API سے پوچھتا ہے کہ اینڈپوائنٹ کون سا ورژن فراہم کر رہا ہے۔ 404 کا مطلب ہے کہ یہ پہلی ریلیز ہے۔
2. **پروڈکشن کو اس ورژن پر مقفل کریں.** اینڈپوائنٹ نئے ترین ورژن کی پیروی کرتا ہے، الا یہ کہ ورژن سلیکٹر کچھ اور بتائے، اور `azd deploy` سلیکٹر کو اس میں لاگو کرتا ہے `azure.yaml`۔ چنانچہ جاب موجودہ ورژن کے لیے 100 فیصد کا قاعدہ اس میں لکھتا ہے `azure.yaml`، پھر چلاتا ہے `azd ai agent endpoint update "$SERVICE" --force --no-prompt` اور نتیجے کی جانچ کرتا ہے `azd ai agent endpoint show "$SERVICE" -o json`۔ کوئی نیا ورژن نہیں بنتا۔
3. **امیدوار ورژن تعینات کریں.** `azd deploy --no-prompt` نیا ورژن بناتا ہے۔ پروڈکشن اب بھی مقفل شدہ ورژن فراہم کرتا ہے۔
4. **امیدوار ورژن کا اسموک ٹیسٹ کریں** ورژن پر مقفل سیشن کے ذریعے۔ مقفل سیشن اپنے کمپیوٹ کے چلنے کے دوران امیدوار ورژن پر ہی رہتا ہے۔ غیر فعال رہنے کی مدت ختم ہونے کے بعد (طے شدہ طور پر 15 منٹ) یہ اینڈپوائنٹ کے ورژن پر دوبارہ شروع ہوتا ہے۔
5. **ترقی دیں.** امیدوار ورژن کے لیے 100 فیصد کا قاعدہ لکھیں اور دوبارہ چلائیں `endpoint update` ۔
6. **تصدیق کریں.** سیشن کے بغیر آنے والی نئی درخواست کا جواب ترقی یافتہ ورژن سے آنا چاہیے۔ جواب اس ورژن کی اطلاع دیتا ہے `agent_reference.version`.
7. **کلائنٹس کے دیکھنے کے انداز میں دوبارہ اسموک ٹیسٹ کریں**, بغیر کسی ورژن کے۔
8. **ناکامی کی صورت میں واپس جائیں.** اگر ترقی دینے کے بعد کوئی بھی مرحلہ ناکام ہو، تو جاب پچھلا ورژن دوبارہ مقفل کر دیتا ہے۔ یہ امیدوار ورژن کبھی حذف نہیں کرتا۔ دیکھیں [rollback.md](rollback.md).

تین تفصیلات اہم ہیں، اور اس سبق کی ری پلے میں ان میں سے ہر ایک کا مشاہدہ ہوا:

- سلیکٹر ایک لفظی قدر ہے۔ azd توسیع نہیں کرتا `${VAR}` کے اندر `agentEndpoint`، اس لیے جاب رنر کے ورک اسپیس میں فائل میں ترمیم کرتا ہے۔ یہ ترمیم کبھی commit نہیں کی جاتی۔
- سلیکٹر 100 فیصد پر صرف ایک قاعدہ قبول کرتا ہے۔ دو قواعد میں تقسیم کو HTTP 400 کے ساتھ مسترد کر دیا گیا، اس لیے ٹیمپلیٹس تمام ٹریفک ایک ہی ورژن کو بھیجتے ہیں۔
- پہلی ریلیز کو روکنے کی شرط نہیں لگائی جا سکتی۔ مقفل کرنے کے لیے کچھ موجود نہیں، اور طے شدہ سلیکٹر نئے ترین ورژن کو فراہم کرتا ہے۔ منظوری اور اسٹیجنگ اسموک ٹیسٹ پھر بھی اس کی حفاظت کرتے ہیں۔

## مرحلہ 6: پل ریکویسٹ کو جانچ کے نتیجے سے مشروط کریں

`evaluate-agent.yml` کے دو جابز ہیں۔

**`offline-checks`** ہر پل ریکویسٹ کے لیے چلتا ہے، بشمول فورکس۔ یہ ایجنٹ کے ٹیسٹ چلاتا ہے، اسموک کیسز کی توثیق کرتا ہے، جانچ کی تعریف میں ایک ایجنٹ ہدف اور کم از کم ایک جائزہ کار کی موجودگی دیکھتا ہے، اور ناکام ہو جاتا ہے اگر ڈیٹاسیٹ خالی ہو، اس میں کوئی ایسی قطار ہو جس میں `query`نہ ہو، یا اس میں `MAX_ROWS` سے زیادہ قطاریں ہوں۔ یہ کوئی ٹوکن خرچ نہیں کرتا۔

**`live-eval`** صرف تب چلتا ہے جب یہ تمام شرائط پوری ہوں: ریپوزٹری متغیر `AGENT_EVAL_ENABLED` ہو `true`، پل ریکویسٹ اسی ریپوزٹری سے آئی ہو، وہ ڈرافٹ نہ ہو، اور مصنف Dependabot نہ ہو۔ فورک اور Dependabot کی پل ریکویسٹس کو کوئی راز یا OIDC ٹوکن نہیں ملتا، اس لیے وہ اس تک کبھی نہیں پہنچتیں۔ جاب:

1. پل ریکویسٹ کا کوڈ تعینات کرتا ہے، بطور ایک **عارضی ایجنٹ** جس کا نام ہو `<agent>-pr<number>-<run id>`، سروس کو رنر میں موجود `azure.yaml`کی نقل میں نیا نام دے کر۔ ہر پل ریکویسٹ اپنے کوڈ کی جانچ کرتی ہے اور اصل ایجنٹ کو کبھی نہیں چھیڑتی۔
2. عارضی ایجنٹ کے اسموک ٹیسٹ کرتا ہے۔ پانچ کم خرچ درخواستیں ثابت کرتی ہیں کہ جانچ کے جج کے ٹوکن خرچ کرنے سے پہلے تعیناتی کام کرتی ہے۔
3. جانچ کو رن کے لیے منفرد نام کے تحت رجسٹر کرتا ہے، اسے شروع کرتا ہے، اور انتظار کرتا ہے:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. ایک **شواہد** آرٹیفیکٹ بناتا ہے، جس میں `evals/evidence.jq`، جاب میں خلاصہ جدول لکھتا ہے، اور اگر جانچ ناکام ہو تو چیک کو ناکام قرار دیتا ہے۔
5. ہمیشہ، ناکامی یا منسوخی کی صورت میں بھی، جانچ اور عارضی ایجنٹ کو حذف کرتا ہے:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### کامیابی کی شرح کیسے کام کرتی ہے

`--fail-on "pass-rate=0.8"` کامیاب قطاروں کو کل قطاروں پر تقسیم کرتا ہے۔ ناکام، غلطی والی اور چھوڑ دی گئی تمام قطاریں رن کے خلاف شمار ہوتی ہیں، اس لیے ایک خراب قطار اتنا ہی نقصان کرتی ہے جتنا ایک غلط جواب۔

میں موجود تعریف `evals/azure.eval.yaml` بلٹ اِن `builtin.relevance` جائزہ کار استعمال کرتی ہے، جو ہر جواب کو 1 سے 5 تک اسکور دیتا ہے۔ کوئی قطار تب کامیاب ہوتی ہے جب اس کا اسکور جائزہ کار کی حدِ نصاب تک پہنچے، جو 3 ہے، الا یہ کہ آپ مقرر کریں `initializationParameters.threshold`۔ ری پلے نے تصدیق کی کہ فی جائزہ کار حدِ نصاب کا اطلاق ہوتا ہے۔ جج ماڈل آتا ہے `MODEL_DEPLOYMENT`سے، اس لیے رن کو کسی اور ڈیپلائمنٹ کی ضرورت نہیں۔

ری پلے میں دو تفصیلات نے وقت لیا:

- **جواب کو نقشہ بند کریں `{{sample.output_text}}`.** طے شدہ نقشہ بندی `sample.output_items`بھیجتی ہے، جس سے ان قطاروں میں خرابی آتی ہے جہاں ایجنٹ نے میزبانی کردہ MCP ٹول استعمال کیا ہو۔ غلطی والی قطاریں کامیابی کی شرح کے خلاف شمار ہوتی ہیں۔
- **پہلی رن کے لیے آئی ڈی نہیں، جانچ کا نام استعمال کریں.** `azd ai eval run start` کو درکار ہے `--eval <name>` اور `--path`۔ نئے رنر کا `create` ہمیشہ ایک نیا جانچ گروپ بناتا ہے، اسی لیے ہر رن کو اپنا نام ملتا ہے اور اسے حذف کیا جاتا ہے۔

### ایگزٹ کوڈز

Learn کہتا ہے کہ معیار کی خلاف ورزی اور عملی ناکامی، دونوں پر کمانڈ 1 کے ساتھ خارج ہوتی ہے۔ ری پلے میں، azd 1.40.2 نے `azure.ai.evaluations` 1.0.0-beta.2 کے ساتھ خارج ہوتے وقت **2** معیار کی خلاف ورزی پر اور **1** عملی خرابی پر کوڈ دیا۔ ورک فلو کسی بھی غیر صفر ایگزٹ کوڈ کو ناکامی سمجھتا ہے، اس لیے اسے دونوں کے فرق پر انحصار نہیں۔ آپ کی اپنی اسکرپٹس کو بھی ایسا ہی کرنا چاہیے۔

### شواہد میں کیا شامل ہے

خام ایکسپورٹ میں ایجنٹ کے مکمل جوابات، رپورٹ کا لنک اور صارف کا نام ہوتا ہے، اس لیے ورک فلو اسے کبھی اپ لوڈ نہیں کرتا۔ `evals/evidence.jq` یہ صرف اجازت یافتہ فہرست کی چیزیں نقل کرتا ہے: گیٹ کی ترتیبات، رَن کی حالت اور گنتیاں، ٹوکن کا استعمال، اور ہر قطار کے لیے استفسار، ایجنٹ ورژن، جائزہ کنندہ، اسکور، حد، لیبل اور جج کی وجہ جسے 300 حروف تک محدود کیا گیا ہے۔ وجہ میں جواب کے چند الفاظ نقل ہو سکتے ہیں، اس لیے اس artifact کو حساس سمجھیں۔ اسے 14 دن تک رکھا جاتا ہے۔ صفائی کے مرحلے میں خام فائلیں حذف کر دی جاتی ہیں۔

### گیٹ خود چلائیں

CI پر بھروسا کرنے سے پہلے، گیٹ کو اپنے تعینات کردہ ایجنٹ کے خلاف چلائیں۔ `evals/azure.eval.yaml` کو نشانہ بناتا ہے `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

لیں `<run-id>` کی `run start` آؤٹ پٹ سے۔ گیٹ کا ایگزٹ کوڈ `--arg gate_exit`. `export.json` میں محفوظ جوابات اور رپورٹ کا لنک ہوتا ہے، اس لیے اسے git-ignored رکھا گیا ہے۔ کام مکمل ہونے پر اسے حذف کر دیں۔ PowerShell میں، `"$FOUNDRY_PROJECT_ENDPOINT"` کو `$env:FOUNDRY_PROJECT_ENDPOINT` سے بدلیں اور `cd lesson-13-agent-cicd\evals`.

### متبادل (بیٹا)

Learn میں `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)کے طور پر ایجنٹ آئی ڈیز لیتا ہے `name:version`ہے۔ یہ **بیٹا**, متحرک ٹیگ ہے، اور اس سبق میں اسے چلایا نہیں گیا۔ اگر آپ اسے اپناتے ہیں تو یہاں کی ہر دوسری ایکشن کی طرح اسے بھی کسی نظرِثانی شدہ commit پر پن کریں۔

### Evals API کے بارے میں ایک نوٹ

OpenAI Python SDK ایک اطلاع دکھاتا ہے کہ OpenAI پلیٹ فارم کا Evals API فرسودہ قرار دیا گیا ہے، اور اسے 30 نومبر 2026 کو بند کر دیا جائے گا۔ اس سبق کے evaluation رَن 10 دسمبر 2026 کو بھی کامیابی سے چلے، اور اس دن دیکھی گئی `azd ai eval` اور GitHub Action کے لیے Learn کے صفحات میں اس فرسودگی کا ذکر نہیں ہے۔ یہ سبق `azd ai eval`استعمال کرتا ہے، جس راستے کو Learn پائپ لائنز کے لیے دستاویز کرتا ہے۔ اس پر کام شروع کرنے سے پہلے [ذرائع](#sources) میں Learn کے صفحات دوبارہ دیکھیں اور تبدیلیوں پر نظر رکھیں۔

## برانچ کا تحفظ

محفوظ کریں `main` میں **ترتیبات** > **برانچز** (یا کسی قواعد کے سیٹ میں):

- مرج کرنے سے پہلے پل ریکویسٹ لازمی کریں، اور Code Owners سے منظوری لازمی قرار دیں۔ ایک `CODEOWNERS` اندراج شامل کریں `.github/workflows/` تاکہ ورک فلو میں تبدیلیوں پر پائپ لائن کے مالکان نظرِثانی کریں۔
- اسٹیٹس چیکس لازمی کریں **آف لائن چیکس** اور **پل ریکویسٹ کے ایجنٹ کا جائزہ لیں**.
- مرج کرنے سے پہلے برانچز کو تازہ ترین حالت میں ہونا لازمی قرار دیں۔
- فورس پش اور حذف کرنے پر پابندی لگائیں۔

ایک لازمی جاب جو **اسکیپ** کی گئی ہو، اس کی رپورٹ `Success` دیتی ہے اور مرج کو نہیں روکتی۔ اسی طرح فورک پل ریکویسٹ، ڈرافٹ پل ریکویسٹ اور غیر سیٹ `AGENT_EVAL_ENABLED` لائیو گیٹ سے گزر جاتے ہیں۔ فورک سے آنے والی شراکتوں کے لیے، تبدیلی کا جائزہ لیں، پھر برانچ کو اپنی ریپوزٹری پر پش کریں تاکہ پل ریکویسٹ اسی ریپوزٹری سے آئے اور گیٹ چلے۔ غائب `AGENT_EVAL_ENABLED` کو کامیاب گیٹ نہیں بلکہ بند کیا گیا گیٹ سمجھیں۔

## لاگت پر قابو

| طریقہ | ٹیمپلیٹس میں اس کا استعمال |
| --- | --- |
| پاتھ فلٹرز | دونوں ورک فلو صرف تب چلتے ہیں جب ایجنٹ، evaluation، smoke cases یا ورک فلو فائل میں تبدیلی ہو۔ |
| ہم وقت سازی | evaluation اسی پل ریکویسٹ کے پرانے رَن کو منسوخ کر دیتا ہے۔ تعیناتی کے جابز اس کے بجائے قطار میں لگتے ہیں، تاکہ تعیناتی کبھی درمیان میں نہ رکے۔ |
| اسکیپ کے قواعد | ڈرافٹ پل ریکویسٹ، فورک پل ریکویسٹ اور Dependabot پل ریکویسٹ کبھی لائیو جاب شروع نہیں کرتے۔ |
| ایک سوئچ | لائیو جاب اس وقت تک بند رہتا ہے جب تک `AGENT_EVAL_ENABLED` کو `true`. |
| قطاروں کی حد | `MAX_ROWS` (25) کسی بھی ٹوکن کے خرچ ہونے سے پہلے آف لائن جاب کو ناکام کر دیتی ہے۔ |
| چھوٹے ڈیٹاسیٹس | پانچ قطاروں کی evaluation میں تقریباً 10 سے 12 ہزار جج ٹوکن استعمال ہوئے اور اسے 50 سے 75 سیکنڈ لگے۔ |

جج کی کالیں تعیناتی کے tokens-per-minute کوٹے میں شمار ہوتی ہیں، اس لیے ایک ساتھ دو پل ریکویسٹ کی evaluation کسی چھوٹی تعیناتی پر HTTP 429 دے سکتی ہے۔ ایسا ہو تو CI کے لیے الگ تعیناتی استعمال کریں۔ اگر صفائی کے مرحلے سے پہلے رَنر بند ہو جائے تو عارضی ایجنٹ اور evaluation باقی رہ جاتے ہیں۔ وقتاً فوقتاً بچے ہوئے وسائل صاف کریں: ایجنٹس کے نام `<agent>-pr<number>-<run id>`رکھے جاتے ہیں، اور evaluations کے نام `pr<number>-<run id>-<attempt>`رکھے جاتے ہیں۔ evaluation حذف کرنے سے وہ ڈیٹاسیٹ حذف نہیں ہوتا جسے اس نے پڑھا تھا: اس سبق کے کمانڈ دوبارہ چلانے کے بعد، ایسے ناموں والے ڈیٹاسیٹس `eval-data-<timestamp>` جن کی قطاریں `evals/dataset.jsonl` سے مطابقت رکھتی تھیں، پروجیکٹ میں موجود تھے، اس لیے انہیں بھی صاف کریں (دیکھیں [صفائی](#clean-up))۔ پل ریکویسٹ کے گیٹس کو شیڈول پر دوبارہ نہ چلائیں۔ پروڈکشن کی مسلسل evaluation [سبق 12](../lesson-12-production-monitoring/README.md).

## واپس کریں

`rollback.md` رن بُک ہے۔ مختصر بات یہ ہے: واپسی ایک routing تبدیلی ہے، دوبارہ تعیناتی نہیں۔ endpoint کو آخری درست ورژن پر پن کریں، `azd ai agent endpoint update`پھر تصدیق کریں کہ کون سا ورژن جواب دے رہا ہے۔ خراب ورژن کو جلد بازی میں حذف نہ کریں۔ Learn واضح طور پر کہتا ہے کہ حذف کرنا واپسی نہیں ہے۔

## پائپ لائن کو مضبوط بنائیں

| عمل | وجہ |
| --- | --- |
| ہر ایکشن کو مکمل commit SHA پر پن کریں، اور آخر میں تبصرے میں ورژن لکھیں | ٹیگز بدلتے رہتے ہیں۔ اگر کوئی ٹیگ متاثر ہو جائے تو وہ آپ کی اجازتوں کے ساتھ پائپ لائن میں چلتا ہے۔ |
| Dependabot سے پنز اپ ڈیٹ کروائیں | ذیل کا اقتباس دیکھیں۔ یہ SHA اور تبصرے کو ایک ساتھ اپ ڈیٹ کرتا ہے۔ |
| ریپوزٹری کی وہ پالیسی فعال کریں جو ایکشنز کے لیے مکمل طوالت کے commit SHA لازمی کرتی ہے | پھر پلیٹ فارم نظرِثانی پر انحصار کرنے کے بجائے بغیر پن کیے ایکشن کو مسترد کر دیتا ہے۔ |
| `permissions: {}` اوپر، پھر ہر جاب کے لیے | کسی جاب کو وہ کچھ نہیں ملتا جس کی اس نے درخواست نہ کی ہو۔ `id-token: write` صرف ان جابز میں ظاہر ہوتا ہے جو Azure میں سائن ان کرتے ہیں۔ |
| `persist-credentials: false` checkout پر | جاب کا ٹوکن چیک آؤٹ کی گئی ریپوزٹری میں نہیں چھوڑا جاتا۔ |
| کبھی استعمال نہ کریں `pull_request_target` پل ریکویسٹ کے کوڈ کے ساتھ | یہ رازوں کے ساتھ چلتا ہے۔ یہ ٹیمپلیٹس استعمال کرتے ہیں `pull_request`. |
| کبھی نہ رکھیں `${{ github.event.* }}` متن کو `run:` | غیر قابلِ اعتماد عنوانات اور برانچ کے نام شیل کوڈ بن سکتے ہیں۔ انہیں `env:`. |
| پرنٹ نہ کریں `azd env get-values` یا خام `azd ai agent show` آؤٹ پٹ | ان میں آئی ڈیز اور endpoints شامل ہوتے ہیں۔ صرف وہ دو فیلڈز پرنٹ کریں جن کی آپ کو ضرورت ہے۔ |
| آئی ڈیز کو ایسے step `env:` بلاکس سے باہر رکھیں جنہیں آپ چھپا نہیں سکتے | GitHub کسی step کی `env:` ویلیوز لاگ کے شروع میں پرنٹ کرتا ہے، اس لیے ٹیمپلیٹس رَن آئی ڈیز کو `$RUNNER_TEMP`. |
| میں فائلوں کے ذریعے منتقل کرتے ہیں۔ تبدیلیوں کا جائزہ لیں `.github/workflows/` Code Owners سے | اسی ریپوزٹری کی پل ریکویسٹ وہ ورک فلو تبدیل کر سکتی ہے جسے Azure تک رسائی حاصل ہے۔ `evaluation` ماحول کی منظوری دوسرا حفاظتی کنٹرول ہے۔ |

Dependabot صرف `.github/workflows/`کے تحت موجود ورک فلو پڑھتا ہے، اس لیے پہلے ٹیمپلیٹس نقل کریں۔ اسے بطور `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## مسائل کا حل

| علامت | وجہ | حل |
| --- | --- | --- |
| `azure/login` ناکام ہوتا ہے `AADSTS70021`، کوئی مماثل federated identity ریکارڈ نہیں | جاب کے OIDC subject کے لیے کوئی federated credential موجود نہیں۔ `environment:` استعمال کرنے والے جابز environment subject استعمال کرتے ہیں، اور `azd pipeline config` یہ انہیں تخلیق نہیں کرتا۔ | اس کے لیے ایک credential شامل کریں `repo:<owner>/<repo>:environment:<name>` ([مرحلہ 3](#add-the-environment-credentials)). |
| `azure/login` ID token حاصل نہیں کر سکتا | جاب کے پاس `id-token: write`. | اجازت نہیں ہے۔ یہ اجازت صرف اسی جاب کو دیں۔ |
| `azd deploy` یا `azd ai agent delete` authorization کی خرابی کے ساتھ ناکام ہوتا ہے (عموماً HTTP 403) | شناخت کے پاس پروجیکٹ پر Foundry User یا Contributor کا کردار نہیں ہے۔ | پروجیکٹ کی سطح پر دونوں کردار تفویض کریں۔ |
| `azd ai agent show` نئے azd ماحول میں ناکام ہوتا ہے | `show` ایسی قدریں پڑھتا ہے جو `azd deploy` azd ماحول میں لکھتا ہے، اور نئے رَنر میں ابھی کوئی قدر موجود نہیں ہوتی۔ | چلائیں `show` کے بعد `azd deploy` اسی جاب میں۔ `azd ai agent endpoint show` نئے ماحول میں کام کرتا ہے۔ |
| `azd ai agent doctor` (کے بغیر `--local-only`) ناکام ہوتا ہے **میزبان ایجنٹس فعال ہیں** | ایجنٹ ابھی تک اس پروجیکٹ پر تعینات نہیں ہوا۔ | چلائیں `azd deploy`۔ پائپ لائن صرف `--local-only` کو تعیناتی سے پہلے استعمال کرتی ہے۔ |
| "رکیں اگر نیا commit آ چکا ہو" | آپ نے پرانے رَن کی منظوری دی یا اسے دوبارہ چلایا۔ | تازہ ترین رَن کی منظوری دیں۔ واپسی دوبارہ پن کرنا ہے، دوبارہ رَن کرنا نہیں ([rollback.md](rollback.md)). |
| ایک smoke case ناکام ہوتا ہے `contains_any` | یا تو حقیقی خرابی آئی ہے یا الفاظ بدل گئے ہیں۔ | جاب لاگ میں جواب پڑھیں، اپنے لیپ ٹاپ سے یہی case چلائیں ([مرحلہ 2](#step-2-replay-the-smoke-cases))، پھر ہدایات درست کریں یا قابلِ قبول الفاظ بڑھا دیں۔ |
| evaluation میں `errored` قطاریں ہیں | ڈیفالٹ response mapping، tool-call والی قطاروں پر خرابی دیتا ہے۔ | نقشہ بنائیں `response` کو `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ناکام ہوتا ہے | پہلے رَن کے لیے evaluation کا نام اور `--path`. | درکار ہیں۔ نام دیں، جیسا کہ ورک فلو کرتا ہے۔ |
| گیٹ کا مرحلہ 2 کے ساتھ ختم ہوتا ہے | معیار کی خلاف ورزی (دیکھیں [ایگزٹ کوڈز](#exit-codes)). | جاب کی سمری ٹیبل پڑھیں، پھر ایجنٹ یا حد درست کریں۔ |
| `azd ai eval` تنبیہ دیتا ہے کہ extension کی حالت پڑھی نہیں جا سکی | `delete` azd پروجیکٹ سے باہر چلایا گیا تھا۔ یہ تنبیہ بے ضرر ہے۔ | اسے نظرانداز کریں۔ تصدیق کریں کہ evaluation حذف ہو گئی ہے۔ |
| evaluation کو HTTP 429 ملتا ہے | جج کی تعیناتی کا کوٹا ختم ہو گیا ہے۔ | انتظار کریں اور دوبارہ چلائیں، کوٹا بڑھائیں، یا CI کے لیے الگ تعیناتی استعمال کریں۔ |
| "کوئی ٹیسٹ/test_*.py" خرابی | ایجنٹ کے پاس یونٹ ٹیسٹ نہیں ہیں۔ | ٹیسٹ شامل کریں۔ ٹیسٹ کے بغیر پائپ لائن کسی چیز کو گیٹ نہیں کرتی۔ |
| باقی رہ جانے والے ایجنٹس کے نام `<agent>-pr<number>-<run id>` | صفائی کا مرحلہ نہیں چلا۔ | انہیں Foundry پورٹل میں حذف کریں۔ |

## صفائی

اگر آپ نے مشق کے لیے حقیقی پائپ لائن بنائی ہے تو اپنی بنائی ہوئی چیزیں ہٹا دیں:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

پہلا کمانڈ اس ایجنٹ کو حذف کرتا ہے جسے `dev-onboarding` سروس `azure.yaml` میں بیان کیا گیا ہے، اور اس کے تمام ورژنز کو بھی۔ اسے ایجنٹ کے فولڈر میں چلائیں: azd سروس کا نام `azure.yaml`میں تلاش کرتا ہے، اس لیے سروس کے نام سے مختلف ایجنٹ کا نام مسترد ہو جاتا ہے۔ شامل کریں `--version <number>` ایک ورژن حذف کرنے کے لیے۔ `azd ai eval delete` evaluation اور اس کے رَنز کو حذف کرتا ہے، نہ کہ اس ڈیٹاسیٹ کو جسے اس نے پڑھا تھا۔ ایسے ناموں والے ڈیٹاسیٹس `eval-data-<timestamp>` جن کی قطاریں آپ کے `evals/dataset.jsonl` سے ملتی ہیں، پروجیکٹ میں رہتے ہیں، اس لیے انہیں بھی فہرست میں دکھا کر حذف کریں۔ ڈیٹاسیٹ کے کمانڈز الگ Beta `azure.ai.dataset` ایکسٹینشن سے آتے ہیں، اور [سبق 9](../lesson-9-agent-optimizer/README.md#clean-up) اسے انسٹال کرنے، کمانڈز اور حذف کرنے سے پہلے ڈیٹاسیٹ کی قطاریں اس کے prefix سے چیک کرنے کی وجہ بتاتا ہے۔ پھر **ترتیبات** > **ماحول** میں ماحول حذف کریں، `AGENT_EVAL_ENABLED` متغیر ہٹائیں اور نقل کیے گئے ورک فلو بھی حذف کریں۔ ایپ رجسٹریشن حذف کرنے سے اس کے federated credentials بھی حذف ہو جاتے ہیں۔

## کیا جانچا گیا

10 دسمبر 2026 کو azd 1.40.2، `azure.ai.agents` 1.3.1 اور `azure.ai.evaluations` 1.0.0-beta.2 (**بیٹا**).

**لائیو چلائیں** عارضی Microsoft Foundry پروجیکٹ کے خلاف، ورک فلو کے کمانڈز کو ڈویلپر شناخت کے ساتھ ہاتھ سے چلا کر:

- سبق 4 کے `azure.yaml` کو ایک عارضی فولڈر میں اپنانا، `azd ai agent init --template`کے ساتھ، پھر `azd deploy --no-prompt`.
- پانچ smoke cases میں سے (5 میں سے 5 کامیاب ہوئے)، دونوں runner script کے ذریعے [مرحلہ 2](#step-2-replay-the-smoke-cases) اور سادہ درخواست کے طور پر [`rollback.md`](rollback.md)میں، bash اور PowerShell دونوں میں۔
- endpoint کو کسی ورژن پر پن کرنا، نیا ورژن تعینات کرنا، اسے فروغ دینا، پیش کیے جانے والے ورژن کی تصدیق `agent_reference.version`کے ذریعے کرنا، واپس جانا، اور `azd ai agent delete --version`.
- evaluation `.agentignore` کی تبدیلی: سبق 4 کے اپنے `.agentignore`, `azd package` نے `azure.yaml` کوڈ پیکیج میں رکھا۔ `azure.yaml` کو خارج کرنے کے بعد، ورژن سلیکٹر بدلنے اور `azd deploy --no-prompt` دوبارہ چلانے سے کوئی نیا ورژن نہیں بنا۔
- evaluation گیٹ: `create`, `run start`, `run show --wait --fail-on`, `run output export`، اور `delete`، بشمول شواہد کا فلٹر، ہر جائزہ کنندہ کی حد، اور ایگزٹ کوڈز۔
- ہر پل ریکویسٹ کے لیے عارضی ایجنٹ والا بہاؤ، صفائی سمیت۔
- `azd ai agent doctor --local-only` (7 کامیاب، 0 ناکام، 8 اسکیپ).

**آف لائن جانچ مکمل:** `tests/test_agent_cicd.py` دونوں ورک فلوؤز کو پارس کرتا ہے اور پن شدہ ورژنز، اجازتوں، ٹرگرز، ابتدائی جانچ کے کیسز، تشخیصی فائلوں، شواہد کے فلٹر، اور اس README میں موجود کمانڈز اور فلیگز کی جانچ کرتا ہے۔ `actionlint` 1.7.12 کے ساتھ ShellCheck نے دونوں ٹیمپلیٹس میں کوئی مسئلہ رپورٹ نہیں کیا۔

**نہیں چلایا گیا:**

- GitHub پر ہوسٹ کردہ ورک فلو رن، اس لیے ماحول کی منظوریوں، رنر سے OIDC سائن اِن، منظوری کے انتظار کے دوران جاب کے ہم وقتی رویے، اور آرٹیفیکٹ اپ لوڈ کی جانچ نہیں ہوئی۔
- `azd pipeline config` اور `az ad app federated-credential create`۔ ان کی وضاحتیں مدد کے متن اور azd کے سورس سے لی گئی ہیں۔
- دی `microsoft/ai-agent-evals` ایکشن۔
- Azure رولز کا کم سے کم سیٹ۔ ری پلے میں ڈیولپر کی شناخت استعمال کی گئی۔
- آیا ایجنٹ کو حذف کرنے سے اس کی Entra ایجنٹ شناخت بھی حذف ہو جاتی ہے۔
- اسٹیجنگ اور پروڈکشن کے الگ الگ پروجیکٹس۔ ری پلے میں دونوں مراحل کے لیے ایک ہی پروجیکٹ استعمال کیا گیا۔

## ماخذ

- [CI ترتیب دیں/Azure Developer CLI کے ساتھ ہوسٹ کردہ ایجنٹس کے لیے CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (پیش نظارہ)
- [CI ترتیب دیں/ہوسٹ کردہ ایجنٹ کے لیے CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action میں تشخیص کیسے چلائیں](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (پیش نظارہ)
- [azd CLI کے ذریعے ایجنٹ کی تشخیص چلائیں](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (پیش نظارہ)
- [Microsoft Foundry تشخیصی ایکسٹینشن کا جائزہ](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI کے ساتھ ہوسٹ کردہ ایجنٹس کو پروڈکشن میں منتقل کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [ہوسٹ کردہ ایجنٹس کا نظم کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry میں ایجنٹ کی تیاری کا لائف سائیکل](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service میں ہوسٹ کردہ ایجنٹس](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [ماڈلز کی ریٹائرمنٹ کا شیڈول](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect کے ذریعے GitHub Actions سے Azure میں تصدیق کریں](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Azure Developer CLI کی CI کے لیے معاونت دریافت کریں/CD پائپ لائنز](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 کی ریلیز کے نوٹس](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect کے ذریعے سکیورٹی سخت کرنے کے بارے میں](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [تعیناتی کے ماحول کا نظم](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [محفوظ استعمال کا حوالہ](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot کے ذریعے اپنے ایکشنز کو تازہ رکھنا](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [جاب کے اجرا کو کنٹرول کرنے کے لیے شرائط استعمال کرنا](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) اور [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## اگلے اقدامات

- ریلیز کے بعد ایجنٹ کی نگرانی کریں: [سبق 12: پروڈکشن کی نگرانی](../lesson-12-production-monitoring/README.md).
- اگلی ریلیز سے پہلے ایجنٹ کے ٹریسز کی مدد سے اسے بہتر بنائیں: [سبق 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- اپنے ایجنٹ پر شیڈول کے مطابق کام چلائیں: [سبق 10: روٹینز](../lesson-10-routines/README.md).
- ایجنٹ کو میموری اور مہارتیں دیں: [سبق 14: میموری اور مہارتیں](../lesson-14-memory-and-skills/README.md).
- تعیناتی پر دوبارہ غور کریں: [سبق 4](../lesson-4-agentdeployment/README.md) اور [سبق 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->