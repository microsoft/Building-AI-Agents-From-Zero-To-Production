# دو Foundry پرامپٹ رن ٹائمز کے ساتھ آن بورڈنگ کا وہی کام چلائیں

ایک [محفوظ شدہ پرامپٹ ایجنٹ](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) کا آپ کے Foundry پروجیکٹ میں ایک نام اور ورژن ہوتا ہے۔ Foundry اس کی ہدایات چلاتا ہے۔ یہ سبق 2 کے DevUI نمونے سے مختلف ہے، جہاں Python ماڈل کالز کی ترتیب چلاتا ہے، اور [سبق 4 کے ہوسٹ کردہ ایجنٹ](../../lesson-4-agentdeployment/README.md)میں، جہاں Foundry چلاتا ہے **آپ کا کوڈ**.

| یہ آزمائیں | کن باتوں پر غور کریں |
| --- | --- |
| [طے شدہ پرامپٹ رن ٹائم](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | ورژن والا ایجنٹ چیک لسٹ کے سوال کا جواب دیتا ہے۔ کوئی کنٹینر، حسبِ ضرورت آرکیسٹریشن یا ہارنس ٹولز نہیں۔ |
| [Microsoft Copilot ہارنس (پیش نظارہ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | اب بھی ایک پرامپٹ ایجنٹ ہے۔ یہ چیک لسٹ کو اپنے زیرِ انتظام ورک اسپیس میں لکھ سکتا ہے اور اگلی باری میں اسے پڑھ سکتا ہے۔ چلانے کے لیے کوئی Docker امیج یا مقامی ہارنس نہیں۔ |

## 1. ایک طے شدہ پرامپٹ ایجنٹ بنائیں

انسٹال کریں [روٹ کی ضروریات](../../../../requirements.txt)، سائن اِن کریں `az login`، اور نقل کریں [`.env.example`](../../../../.env.example) کو `.env` ریپوزٹری کے روٹ میں۔ متعین کریں `FOUNDRY_PROJECT_ENDPOINT` اور `FOUNDRY_MODEL` اپنے **پروجیکٹ** اینڈپوائنٹ اور **ڈیپلائمنٹ کا نام**. آپ کی شناخت کو اس پروجیکٹ تک **Foundry User** کی رسائی درکار ہے۔

ریپوزٹری کے روٹ سے:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

تلاش کریں `Created onboarding-…, version …` جس کے بعد ایک غیر خالی چیک لسٹ ہو۔ اسکرپٹ منفرد نام والا ایجنٹ بناتا ہے، گفتگو شروع کرتا ہے، ایجنٹ کے Responses اینڈپوائنٹ کو کال کرتا ہے، اور اختتام پر گفتگو اور نمونے کے ایجنٹ کو حذف کر دیتا ہے۔ SDK کا `allow_preview=True` فعال کرتا ہے **ایجنٹ کے دائرۂ کار تک محدود کلائنٹ**; ؛ یہ Copilot ہارنس کو فعال نہیں کرتا۔ اس کال پر ماڈل کا استعمال شمار ہوتا ہے۔ اگر آپ صفائی مکمل ہونے سے پہلے عمل روک دیں، تو Foundry میں صرف پرنٹ کیے گئے نمونے کے ایجنٹ کو حذف کریں۔

## 2. زیرِ انتظام Copilot ہارنس آزمائیں (عوامی پیش نظارہ)

استعمال کریں **نیا ایجنٹ نام**: اس پیش نظارہ کے دوران موجودہ ایجنٹ ورژن میں تبدیلی کر کے ہارنس شامل یا ہٹایا نہیں جا سکتا۔ پہلے [تعاون یافتہ خطے اور ماڈلز](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) دیکھیں۔ ڈیپلائمنٹ میں reasoning اور tool calling کی معاونت ہونی چاہیے؛ اپنے ماڈل خود فراہم کرنے والی ڈیپلائمنٹس معاون نہیں ہیں۔ اس پیش نظارہ کے لیے کوئی پروڈکشن SLA نہیں ہے۔

استعمال کریں **موجودہ لرننگ پروجیکٹ** اور ماڈل ڈیپلائمنٹ۔ انسٹال کریں [azd اور Foundry ایکسٹینشنز](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)، سائن اِن کریں `azd auth login`، اور ٹرمینل میں کھولیں `managed-harness` ۔ اس شیل کے لیے پیش نظارہ فعال کریں:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash میں، استعمال کریں `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`۔ azd ماحول واضح طور پر متعین کریں: یہ ریپوزٹری کے Python سے الگ ہے `.env`۔ نیچے دیے گئے پلیس ہولڈرز کو اپنی موجودہ قدروں سے بدلیں۔ اگر `onboarding-checklist` پہلے سے استعمال ہو رہا ہو، تو سروس کا `name` میں `azure.yaml` کو ڈیپلائمنٹ سے پہلے ایک نئے نام سے بدل دیں۔

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

شائع شدہ ورژن چیک کریں: اس کی تعریف میں `kind: prompt`, `harness.type: microsoft_copilot_preview`ہونا چاہیے، اور ہارنس ٹول سیٹ میں صرف فائل پڑھنے اور/لکھنے کی اجازت فعال ہونی چاہیے۔ مثال کو شیل، ویب تک رسائی، ذیلی ایجنٹس یا ٹول کنکشن کی ضرورت نہیں۔

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

جواب کے ٹریس میں فائل کی کارروائیاں تلاش کریں، صرف اس دعوے پر اکتفا نہ کریں کہ فائل لکھی گئی۔ SDK آؤٹ پٹ میں یہ `function_call` جیسے آئٹمز ہوتے ہیں `create` اور `view`، جن میں سے ہر ایک کے بعد `function_call_output`آتا ہے۔ دوسری باری میں **وہی گفتگو**. استعمال ہونی چاہیے۔ نئی گفتگو کا اپنا الگ ورک اسپیس ہوتا ہے اور وہ فائل نہیں دیکھ سکتی؛ یہ پائیدار دستاویزی ذخیرہ نہیں ہے۔ SDK کوڈ میں **ایجنٹ کا** Responses اینڈپوائنٹ استعمال کریں اور ہر درخواست کے ساتھ واضح طور پر گفتگو متعین کریں۔ یہاں پروجیکٹ سطح کا Responses اینڈپوائنٹ اس کا متبادل نہیں ہے۔

چیک لسٹ کو متن کی صورت میں دوبارہ پڑھنا، ڈاؤن لوڈ کے قابل فائل واپس کرنے سے مختلف ہے۔ تیار کردہ فائلیں واپس کرنے یا Toolbox استعمال کرنے کے لیے **ایجنٹ کی شناخت** کو بھی پروجیکٹ پر Foundry User کی ضرورت ہے؛ صرف ڈیولپر کو یہ اجازت دینا کافی نہیں۔ اس لیب کو ان میں سے کسی صلاحیت کی ضرورت نہیں ہے۔

مکمل ہونے پر، اس مثال کی ڈائریکٹری میں `azd ai agent delete` چلائیں۔ تصدیق کے پرامپٹ پر ہدف کا نام دیکھیں؛ مشترکہ پروجیکٹ یا ریسورس گروپ کو **ہرگز نہ** حذف کریں۔ اسکرپٹ میں `--no-prompt` کو بھی `--force` واضح رضامندی کے طور پر درکار ہے۔ دیکھیں [Copilot ہارنس استعمال کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) موجودہ ٹول، فائل، شناخت اور پیش نظارہ کی حدود کے لیے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->