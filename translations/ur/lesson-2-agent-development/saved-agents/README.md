# ایک ہی آن بورڈنگ کام کو دو Foundry prompt runtimes کے ساتھ چلائیں

ایک [محفوظ کردہ prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) کا آپ کے Foundry پروجیکٹ میں ایک نام اور ورژن ہوتا ہے۔ Foundry اس کی ہدایات چلاتا ہے۔ یہ Lesson 2 کے DevUI نمونے سے مختلف ہے، جہاں Python ماڈل کالز کو منظم کرتا ہے، اور [Lesson 4 کے hosted agent](../../lesson-4-agentdeployment/README.md)سے بھی، جہاں Foundry چلاتا ہے **آپ کا کوڈ**.

| یہ آزمائیں | کن باتوں پر غور کریں |
| --- | --- |
| [ڈیفالٹ prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | ورژن والا agent چیک لسٹ کے سوال کا جواب دیتا ہے۔ کسی کنٹینر، حسبِ ضرورت orchestration یا harness tools کی ضرورت نہیں۔ |
| [Microsoft Copilot harness (پیش نظارہ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | اب بھی ایک prompt agent ہے۔ یہ چیک لسٹ کو اپنے managed workspace میں لکھ سکتا ہے اور اگلی باری میں اسے پڑھ سکتا ہے۔ چلانے کے لیے کسی Docker image یا مقامی harness کی ضرورت نہیں۔ |

## 1. ڈیفالٹ prompt agent بنائیں

انسٹال کریں [روٹ requirements](../../../../requirements.txt)سائن ان کریں `az login`اور نقل کریں [`.env.example`](../../../../.env.example) اس پر `.env` ریپوزٹری کے روٹ میں۔ سیٹ کریں `FOUNDRY_PROJECT_ENDPOINT` اور `FOUNDRY_MODEL` اپنے **پروجیکٹ** endpoint اور **deployment name**. آپ کی شناخت کو اس پروجیکٹ تک **Foundry User** رسائی درکار ہے۔

ریپوزٹری کے روٹ سے:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

اس کے بعد `Created onboarding-…, version …` ایک غیر خالی چیک لسٹ تلاش کریں۔ اسکرپٹ منفرد نام والا agent بناتا ہے، گفتگو شروع کرتا ہے، agent کے Responses endpoint کو کال کرتا ہے، اور اختتام پر گفتگو اور نمونے کے agent کو حذف کر دیتا ہے۔ SDK کا `allow_preview=True` فعال کرتا ہے **agent-scoped client**; یہ Copilot harness کو فعال نہیں کرتا۔ اس کال پر ماڈل کا استعمال شمار ہوگا۔ اگر آپ صفائی مکمل ہونے سے پہلے عمل روک دیں، تو Foundry میں صرف پرنٹ کیے گئے نمونے کے agent کو حذف کریں۔

## 2. managed Copilot harness آزمائیں (عوامی پیش نظارہ)

استعمال کریں **نیا agent name**: اس پیش نظارہ کے دوران آپ موجودہ agent version میں تبدیلی کر کے harness شامل یا حذف نہیں کر سکتے۔ پہلے [تعاون یافتہ خطے اور ماڈلز](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) دیکھیں۔ deployment میں reasoning اور tool calling کی سہولت ہونی چاہیے؛ اپنے ماڈل کی deployment استعمال کرنے کی سہولت نہیں ہے۔ اس پیش نظارہ کے لیے production SLA نہیں ہے۔

استعمال کریں **موجودہ learning project** اور model deployment۔ انسٹال کریں [azd اور Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)سائن ان کریں `azd auth login`اور کھولیں `managed-harness` ٹرمینل میں۔ اس shell کے لیے پیش نظارہ فعال کریں:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash میں استعمال کریں `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`۔ azd environment کو واضح طور پر سیٹ کریں: یہ ریپوزٹری کے Python سے الگ ہے `.env`۔ ذیل کے placeholders کو اپنی موجودہ قدروں سے بدلیں۔ اگر `onboarding-checklist` پہلے سے استعمال ہو رہا ہے، تو deployment سے پہلے سروس کا `name` اس میں `azure.yaml` تبدیل کر کے نیا نام رکھیں۔

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

شائع شدہ version چیک کریں: اس کی تعریف میں `kind: prompt`, `harness.type: microsoft_copilot_preview`ہونا چاہیے، اور harness toolset میں صرف فائل پڑھنے/اور لکھنے کی سہولت فعال ہونی چاہیے۔ مثال کے لیے shell، ویب تک رسائی، subagents یا tool connection کی ضرورت نہیں۔

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

جواب کے trace میں فائل آپریشنز تلاش کریں، صرف اس دعوے پر اکتفا نہ کریں کہ فائل لکھی گئی ہے۔ SDK کے output میں یہ `function_call` جیسی items ہیں `create` اور `view`, جن میں سے ہر ایک کے بعد `function_call_output`آتا ہے۔ دوسری باری میں **وہی گفتگو**. استعمال ہونی چاہیے۔ نئی گفتگو کو الگ workspace ملتا ہے اور وہ فائل نہیں دیکھ سکتی؛ یہ مستقل دستاویزات کا ذخیرہ نہیں ہے۔ SDK کوڈ میں **کے** Responses endpoint اور ہر درخواست پر واضح conversation استعمال کریں۔ یہاں پروجیکٹ کی سطح والا Responses endpoint اس کا متبادل نہیں ہے۔

چیک لسٹ کو متن کی صورت میں دوبارہ پڑھنا، ڈاؤن لوڈ کے قابل فائل واپس کرنے سے مختلف ہے۔ تیار کردہ فائلیں واپس کرنے یا Toolbox استعمال کرنے کے لیے **agent کی شناخت** کو بھی پروجیکٹ پر Foundry User کی اجازت درکار ہے؛ صرف developer کو یہ اجازت دینا کافی نہیں۔ اس لیب کو ان میں سے کسی صلاحیت کی ضرورت نہیں۔

کام مکمل ہونے پر چلائیں `azd ai agent delete` اس مثال کی ڈائریکٹری میں۔ تصدیق کے prompt پر ہدف کا نام دیکھیں؛ **نہ** مشترکہ پروجیکٹ یا resource group حذف کریں۔ اسکرپٹ میں `--no-prompt` کو بھی درکار ہے `--force` واضح رضامندی کے طور پر۔ دیکھیں [Copilot harness استعمال کریں](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) موجودہ tool، فائل، شناخت اور پیش نظارہ کی حدود کے لیے۔

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ڈس کلیمر**:
یہ دستاویز AI ترجمہ سروس [Co-op Translator](https://github.com/Azure/co-op-translator) کے ذریعے ترجمہ کی گئی ہے۔ جبکہ ہم درستگی کے لیے کوشاں ہیں، براہ کرم اس بات سے آگاہ رہیں کہ خودکار ترجمے میں غلطیاں یا عدم درستیاں ہو سکتی ہیں۔ اصل دستاویز اپنے مادری زبان میں مستند ماخذ سمجھی جائے گی۔ حساس معلومات کے لیے پیشہ ور انسانی ترجمہ کی سفارش کی جاتی ہے۔ اس ترجمے کے استعمال سے پیدا ہونے والی کسی بھی غلط فہمی یا غلط تشریح کی ذمہ داری ہم قبول نہیں کرتے۔
<!-- CO-OP TRANSLATOR DISCLAIMER END -->