# သင်ခန်းစာ 14: Foundry အေးဂျင့်များအတွက် ရေရှည်မှတ်ဉာဏ်နှင့် ပြန်လည်အသုံးပြုနိုင်သော ကျွမ်းကျင်မှုများ (အစမ်းကြည့်ရှုမှု)

> **အခြေအနေ: အစမ်းကြည့်ရှုမှု။ 2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် Learn ကို စစ်ဆေးခဲ့သည်.** မှတ်ဉာဏ်သိုလှောင်မှုများ၊ မှတ်ဉာဏ်ရှာဖွေရေးကိရိယာ၊ Foundry
> ကျွမ်းကျင်မှုများနှင့် Microsoft Copilot harness တို့သည် အစမ်းကြည့်ရှုဆဲ လုပ်ဆောင်ချက်များဖြစ်သည်။ အမည်များ၊ ကန့်သတ်ချက်များနှင့် ဒေသများသည်
> ပြောင်းလဲနိုင်သည်။ ကြည့်ရန် [Microsoft Azure အစမ်းကြည့်ရှုမှုများအတွက် ထပ်ဆောင်းအသုံးပြုမှုစည်းမျဉ်းများ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## သင်လေ့လာရမည့်အရာများ

- ဘယ်လို **မှတ်ဉာဏ်သိုလှောင်မှု** က အသုံးပြုသူတစ်ဦးအကြောင်း အချက်အလက်များကို စကားဝိုင်းများကြားတွင် မှတ်ထားပုံ၊ ၎င်းသည်
  စကားဝိုင်းသိုလှောင်မှုနှင့် ဘယ်လိုကွာခြားပုံ [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md).
- မှတ်ဉာဏ်ကို အသုံးပြုသူတစ်ဦးစီအတွက် ဘယ်လိုသတ်မှတ်မည်၊ မှတ်ဉာဏ်ရှာဖွေရေးကိရိယာဖြင့် အေးဂျင့်တစ်ခုတွင် ဘယ်လိုချိတ်ဆက်မည်၊ အသုံးပြုသူ၏
  မှတ်ဉာဏ်များကို ဘယ်လိုဖျက်မည်။
- ဘယ်လိုဖန်တီးမည် **ကျွမ်းကျင်မှုတစ်ခု** (ဗားရှင်းထိန်းချုပ်ထားသော `SKILL.md` ပက်ကေ့ချ်)၊ ဗားရှင်း 2 ကို ထုတ်ဝေပြီး ပုံသေသတ်မှတ်ထားသော
  ဗားရှင်းတစ်ခုကို အေးဂျင့်တစ်ခုနှင့် ချိတ်ဆက်မည်။
- ကျွမ်းကျင်မှုများသည် သင် [သင်ခန်းစာ 6](../lesson-6-toolbox/README.md).

## လိုအပ်ချက်များ

| လိုအပ်ချက် | အသေးစိတ် |
|------|--------|
| Foundry ပရောဂျက် | မှတ်ဉာဏ်ကို ပံ့ပိုးသည့် ဒေသရှိ Microsoft Foundry ပရောဂျက် (နှင့် ကျွမ်းကျင်မှုချိတ်ဆက်သည့် အဆင့်အတွက် Copilot harness)။ Learn စာမျက်နှာများကို [ရင်းမြစ်များ](#sources). |
| အခန်းကဏ္ဍ | ပရောဂျက်တွင် Foundry User |
| စကားပြောမော်ဒယ် | တစ်ခု `gpt-5.1` ဖြန့်ကျက်မှု (`FOUNDRY_MODEL`) |
| ထည့်သွင်းမှုဗက်တာမော်ဒယ် | တူညီသောပရောဂျက်ရှိ ထည့်သွင်းမှုဗက်တာဖြန့်ကျက်မှု (`MEMORY_EMBEDDING_MODEL`)။ Learn ၏ ဥပမာတွင် `text-embedding-3-small`ကို အသုံးပြုထားသည်။ ရွေးချယ်မှုမပြုမီ မော်ဒယ်အနားယူအသုံးပြုမှုအချိန်ဇယားကို စစ်ဆေးပါ။ |
| ကိရိယာများ | Python 3.12+၊ Azure CLI တွင် အကောင့်ဝင်ထားရန် (`az login`), `azd` 1.40.2 သို့မဟုတ် နောက်ပိုင်းဗားရှင်းနှင့် `azure.ai.skills` 1.0.1 extension |
| ပက်ကေ့ချ်များ | `pip install -r requirements.txt` (အသုံးပြုသည် `azure-ai-projects` 2.11.0) |
| ကုန်ကျစရိတ် | ထည့်သွင်းမှုဗက်တာဖြန့်ကျက်မှု၊ မော်ဒယ်ခေါ်ဆိုမှုများနှင့် မှတ်ဉာဏ်ထုတ်ယူမှုတို့အတွက် ငွေကောက်ခံသည်။ စွမ်းရည်ကို နည်းနည်းသာထားပြီး အဆုံးတွင် ရှင်းလင်းဖျက်သိမ်းပါ။ |

## 1. အယူအဆများ

### မှတ်ဉာဏ်နှင့် စကားဝိုင်းမှတ်တမ်း

| | စကားဝိုင်းသိုလှောင်မှု (သင်ခန်းစာ 5) | မှတ်ဉာဏ်သိုလှောင်မှု (ဤသင်ခန်းစာ၊ အစမ်းကြည့်ရှုမှု) | သင်ကိုယ်တိုင်သိမ်းဆည်းသော မှတ်တမ်း |
|---|---|---|---|
| သိမ်းဆည်းသည့်အရာ | စကားဝိုင်းတစ်ခု၏ အလှည့်တိုင်း | အကျဉ်းချုပ်ထားသော အသုံးပြုသူအချက်အလက်များ၊ အနှစ်ချုပ်များနှင့် သင်ယူထားသော ညွှန်ကြားချက်များ | သင်ဒီဇိုင်းဆွဲသည့်အရာအားလုံး |
| သက်တမ်း | စကားဝိုင်းတစ်ခု | စကားဝိုင်းများအနှံ့၊ သော့အဖြစ် အသုံးပြုသော `scope` | သင်မဖျက်မချင်း |
| ထုတ်ယူခြင်း | မရှိ (ပြန်လည်ဖွင့်ခြင်း) | စကားပြောမော်ဒယ်က အလိုအလျောက်လုပ်ဆောင်ပြီး ရှာဖွေရန်အတွက် ထည့်သွင်းဗက်တာအဖြစ် ပြောင်းသည် | သင်ရေးသားသည် |
| လိုအပ်ချက်များ | စကားဝိုင်း ID | စကားပြောမော်ဒယ်၊ ထည့်သွင်းဗက်တာမော်ဒယ်၊ အသုံးပြုသူတစ်ဦးစီအတွက် နယ်ပယ် | ဒေတာဘေ့စ်နှင့် ပြန်လည်ရယူရေးကုဒ် |
| ဖျက်ခြင်း | စကားဝိုင်းကို ဖျက်ရန် | `delete_scope` အသုံးပြုသူတစ်ဦးအတွက် သို့မဟုတ် သိုလှောင်မှုကို ဖျက်ရန် | သင့်ကုဒ် |

အေးဂျင့်က *သင်ယူခဲ့သော* လူတစ်ဦးအကြောင်း အချက်အလက်များအတွက် မှတ်ဉာဏ်ကို အသုံးပြုပါ။ စုစည်းရွေးချယ်ထားသော
ကုမ္ပဏီအသိပညာအတွက် Foundry IQ သို့မဟုတ် AI Search ကိုသုံးပြီး အသုံးပြုသူ၏ ကိုယ်ပိုင်စာရွက်စာတမ်းများအတွက် ဖိုင်ရှာဖွေမှုကို သုံးပါ။

### ကျွမ်းကျင်မှု၊ ကိရိယာနှင့် MCP နှိုင်းယှဉ်ချက်

| | ကိရိယာ သို့မဟုတ် MCP ဆာဗာ ([သင်ခန်းစာ 6](../lesson-6-toolbox/README.md)) | ကျွမ်းကျင်မှု (ဤသင်ခန်းစာ၊ အစမ်းကြည့်ရှုမှု) |
|---|---|---|
| အဓိပ္ပာယ် | ခေါ်ယူအသုံးပြုနိုင်သော အဆုံးမှတ်တစ်ခုဖြစ်ပြီး *လုပ်ဆောင်* တစ်ခုခု | တစ်ခုပါဝင်သော ဖိုင်တွဲ `SKILL.md` မော်ဒယ်ကို ပြောပြသည့် *ဘယ်လို* လုပ်ဆောင်ရမည်ကို ညွှန်ကြားသည် |
| ဗားရှင်းထိန်းချုပ်မှု | ကိရိယာဗားရှင်းများ | မပြောင်းလဲနိုင်သော ကျွမ်းကျင်မှုဗားရှင်းများနှင့် ရွှေ့ပြောင်းနိုင်သော ပုံသေဗားရှင်း |
| ကုဒ်ကို လုပ်ဆောင်သည် | ဟုတ်သည်၊ ဆာဗာပေါ်တွင် | မဟုတ်ပါ၊ ညွှန်ကြားချက်များသာဖြစ်သည် (နှင့် ရွေးချယ်နိုင်သော ကိုးကားဖိုင်များ) |

Microsoft Copilot harness ကို အသုံးပြုသည့် prompt agent တစ်ခုတွင် ကျွမ်းကျင်မှုကို သတ်မှတ်ချိတ်ဆက်နိုင်သည် (အစမ်းကြည့်ရှုမှု)၊ ချိတ်ဆက်ထားနိုင်သည်
toolbox တစ်ခုသို့ သို့မဟုတ် အေးဂျင့်ပရောဂျက်တစ်ခုထဲသို့ ဒေါင်းလုဒ်လုပ်နိုင်သည်။

## 2. မှတ်ဉာဏ်

### ထည့်သွင်းဗက်တာဖြန့်ကျက်မှုကို ဖန်တီးပါ

မှတ်ဉာဏ်သိုလှောင်မှုအတွက် ထည့်သွင်းဗက်တာဖြန့်ကျက်မှုတစ်ခု လိုအပ်သည်။ သင်၏ Foundry အကောင့်တွင် တစ်ခုဖန်တီးပါ (ဖြန့်ကျက်မှုများသည် တည်ရှိသည့်နေရာမှာ
စာရင်းသွင်းမှုမဟုတ်ဘဲ အကောင့်ဖြစ်သည်)။ ဤသင်ခန်းစာအတွက် Capacity 1 လုံလောက်သည်။ အကယ်၍ `Standard` မရရှိပါက
သင့်ဒေသတွင်၊ အသုံးပြုပါ `GlobalStandard`.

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

### ပတ်ဝန်းကျင်ကို သတ်မှတ်ပါ

ကူးယူပါ `.env.example`၊ တန်ဖိုးများဖြည့်ပြီး export လုပ်ပါ။ စက်ရှင်တစ်ခုအတွက် ဥပမာ-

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

### သိုလှောင်မှုနှင့် အေးဂျင့်ကို ဖန်တီးပြီး သရုပ်ပြမှုကို လုပ်ဆောင်ပါ

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` မှတ်ဉာဏ်သိုလှောင်မှုကို ဖန်တီးသည် (`MemoryStoreDefaultDefinition` သင့်စကားပြောနှင့် ထည့်သွင်းဗက်တာမော်ဒယ်များဖြင့်၊
အသုံးပြုသူပရိုဖိုင်နှင့် စကားဝိုင်းအနှစ်ချုပ်ကို ဖွင့်ထားပြီး) နှင့် prompt agent တစ်ခု၊ `MemorySearchPreviewTool`။ ကိရိယာ၏
နယ်ပယ်မှာ `{{$userId}}`ဖြစ်ပြီး Foundry က သင်ပေးပို့သည့် ခေါ်ဆိုမှုတိုင်း၏ `x-memory-user-id` ခေါင်းစီးမှ ဖြည့်သွင်းသည်။

`demo` စကားဝိုင်းသုံးခုကို လုပ်ဆောင်သည်-

1. Alice က သူသည် သက်သတ်လွတ်စားသူဖြစ်ပြီး အနက်ရောင်ကော်ဖီကြိုက်ကာ Python ဖြင့် အလုပ်လုပ်ကြောင်း ပြောသည်။
2. စခရစ်ပ်က စောင့်သည် **တစ်ကြိမ်** (ပုံမှန်အားဖြင့် 70 s) ထုတ်ယူမှုသည် အချိန်မတူဘဲ လုပ်ဆောင်ပြီး debounce လုပ်ထားသောကြောင့်
   `update_delay`.
3. Alice အတွက် စကားဝိုင်းအသစ်တစ်ခုတွင် ဘာမှာယူသင့်ကြောင်း မေးသည်။ အေးဂျင့်က သူမ၏အချက်အလက်များကို ပြန်လည်မှတ်မိသည်။
4. Bob အတွက် စကားဝိုင်းအသစ်တစ်ခုတွင် တူညီသောမေးခွန်းကို မေးသည်။ အေးဂျင့်က သူ့အကြောင်း ဘာမှမသိပါ။

တွေ့ရှိရသော ရလဒ် (အတိုချုံးထားသည်):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### အသုံးပြုသူတစ်ဦး၏ မှတ်ဉာဏ်များကို စစ်ဆေးပြီး ဖျက်ပါ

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

ထည့်သွင်းထားသည့် အချက်ငါးခုတွင် ပရိုဖိုင်အချက်အလက်များ၊ စကားဝိုင်းအနှစ်ချုပ်တစ်ခုနှင့် *လုပ်ထုံးလုပ်နည်းဆိုင်ရာ* အချက်နှစ်ခု ပါဝင်သည် (သင်ယူထားသော
ညွှန်ကြားချက်များ)။ လုပ်ထုံးလုပ်နည်းဆိုင်ရာ မှတ်ဉာဏ်ကို ပုံမှန်အားဖြင့် ဖွင့်ထားသဖြင့် သင်ရိုက်ထည့်ထားသည့် အချက်အလက်များထက် ပိုမိုမျှော်လင့်ပါ။

### ကိုယ်ရေးလုံခြုံမှုနှင့် ဘေးကင်းရေး

- မှတ်ဉာဏ်သိုလှောင်မှုများတွင် ကိုယ်ရေးကိုယ်တာအချက်အလက်များ ပါဝင်သည်။ မည်သည့်အချက်အလက်များကို သိမ်းထားကြောင်း အသုံးပြုသူများအား ပြောပြပြီး ဖျက်ရန်နည်းလမ်းပေးပါ
  (`delete_scope` အသုံးပြုသူတစ်ဦးစီအလိုက်၊ သိုလှောင်မှုကို ဖျက်ပါက ပြန်လည်ရယူ၍မရပါ).
- အသုံးပြုပါ `user_profile_details` အရေးကြီးသောအချက်အလက်များကို ချန်လှပ်ရန်၊ နှင့် `default_ttl_seconds` (ဖန်တီးချိန်တွင် သတ်မှတ်ထားသော)
  အလိုအလျောက်သက်တမ်းကုန်ဆုံးမှုအတွက်။
- Prompt injection ကြောင့် မှတ်ဉာဏ်တွင် အဆိပ်သင့်အချက်အလက်များ ဝင်ရောက်နိုင်သည်။ Content Safety ကိုသုံးပြီး ရန်လိုတိုက်ခိုက်မှုများဖြင့် စမ်းသပ်ပါ။
- ကန့်သတ်ချက်များ- သိုလှောင်မှုတစ်ခုလျှင် နယ်ပယ် 100 ခုနှင့် နယ်ပယ်တစ်ခုလျှင် မှတ်ဉာဏ် 10,000 ခု။ VNet ဖြင့် မပံ့ပိုးပါ။

## 3. ကျွမ်းကျင်မှုများ

ဤဖိုင်တွဲရှိ ကျွမ်းကျင်မှုဗားရှင်းနှစ်ခုမှာ `skills/dev-onboarding/v1` နှင့် `v2`ဖြစ်သည်။ ဗားရှင်း 2 တွင် မဖြစ်မနေလိုက်နာရမည့် လုံခြုံရေးသင်တန်းအဆင့်ကို ထည့်ထားသည်။ ဖိုင်တွဲတိုင်းတွင်
တစ်ခုပါရှိပြီး `SKILL.md` ပါဝင်သည် `name` နှင့် `description` ရှေ့ပိုင်း
အချက်အလက်များ (နှစ်ခုစလုံးကို quotation mark မပါဘဲရေးရန်၊ အမည်တွင် အင်္ဂလိပ်စာလုံးအသေး၊ ဂဏန်းနှင့် တုံးတိုများသာ ပါရမည်၊ အများဆုံး စာလုံး 64 လုံး).

### azd ဖြင့်

command အုပ်စုမှာ `azd ai skill` (အနည်းကိန်း)ဖြစ်သည်။ ရှေ့ပိုင်းအချက်အလက်ရှိ `name` သည် ကျွမ်းကျင်မှုအမည်နှင့် တူညီရမည်၊
ထို့ကြောင့် သင်ဖန်တီးသည့် ကျွမ်းကျင်မှုနှင့် ကိုက်ညီသော `name` ရှိသည့် ဖိုင်တွဲမိတ္တူကို အသုံးပြုပါ။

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

`update` ရှိပြီးသားဗားရှင်းကို ဘယ်တော့မှ မပြောင်းလဲပါ။ နောက်ဗားရှင်းအသစ်ကို ဖန်တီးသည်။ `--set-default-version` သည်
ပြန်လည်ရုပ်သိမ်းရန်အတွက် ပုံသေဗားရှင်းကို ပြောင်းသည်။

### SDK ဖြင့်

`manage_skill.py` အသုံးပြုသည် `project.beta.skills`။ ၎င်းသည် ဖိုင်တွဲကို zip လုပ်သည် (ဖြင့် `SKILL.md` archive ၏
အမြစ်နေရာတွင်)၊ အမည်ကို စစ်ဆေးပြီး အပ်လုဒ်လုပ်သည်။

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

ဗားရှင်းတစ်ခုကို အပ်လုဒ်လုပ်ခြင်းက ၎င်းကို ပုံသေဗားရှင်းအဖြစ်လည်း သတ်မှတ်လိုက်သဖြင့်၊ ပြန်လည်ရုပ်သိမ်းလိုသည့်အခါ `default` ကို လုပ်ဆောင်ပါ။

### အေးဂျင့်တစ်ခုနှင့် ချိတ်ဆက်ပြီး မေးမြန်းပါ

ချိတ်ဆက်ရန် Microsoft Copilot harness ကို ပံ့ပိုးသော ဒေသနှင့် ပရောဂျက် လိုအပ်သည် (အစမ်းကြည့်ရှုမှု)။ အေးဂျင့်သည် ပုံသေဗားရှင်း ပြောင်းသည့်အခါ လိုက်မပြောင်းစေရန်
ဗားရှင်းတစ်ခုကို သတ်မှတ်ချိတ်ဆက်ပါ-

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

ပြန်ကြားချက်သည် ဗားရှင်း 2 ၏ လုံခြုံရေးအဆင့်အပါအဝင် ကျွမ်းကျင်မှု၏ စစ်ဆေးစာရင်းကို လိုက်နာခဲ့သည်။ Harness အေးဂျင့်များကို
၎င်းတို့၏ ကိုယ်ပိုင်အေးဂျင့်အဆုံးမှတ်မှသာ ဝင်ရောက်အသုံးပြုနိုင်ပြီး ခေါ်ဆိုမှုတိုင်းတွင် စကားဝိုင်းတစ်ခု လိုအပ်သည်၊ ၎င်းကို
`ask` က ကိုင်တွယ်သည်။

## 4. ရှင်းလင်းခြင်း

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API ဖြင့် ကျွမ်းကျင်မှုအေးဂျင့်ကို ဖျက်ပါ (`force`)၊ ထို့နောက် ထည့်သွင်းဗက်တာဖြန့်ကျက်မှုကို ဖျက်ပါ-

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

## ပြဿနာဖြေရှင်းခြင်း

| လက္ခဏာ | ဖြေရှင်းနည်း |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | အသုံးပြုပါ `--sku-name GlobalStandard`. |
| Alice ၏ ဒုတိယစက်ရှင်တွင် အချက်အလက်များကို ပြန်မမှတ်မိပါ | ထုတ်ယူမှုသည် အချိန်မတူဘဲ လုပ်ဆောင်သည်။ ပိုကြာအောင် စောင့်ပါ `MEMORY_UPDATE_DELAY`၊ သို့မဟုတ် တိုးမြှင့်ပါ `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` အထောက်အထားစိစစ်မှုအမှားဖြင့် မအောင်မြင်ပါ | azd တွင် ကိုယ်ပိုင်အကောင့်ဝင်မှုရှိသည်- လုပ်ဆောင်ရန် `azd auth login`။ SDK စခရစ်ပ်တွင် `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | အသုံးပြုပါ `get_openai_client(agent_name=...)` အဖြစ် `manage_skill.py ask` လည်း လုပ်ဆောင်သည်။ |
| `conversation parameter is required` | ဦးစွာ စကားဝိုင်းတစ်ခုဖန်တီးပြီး ၎င်း၏ ID ကိုပေးပို့ပါ။ |
| ကျွမ်းကျင်မှုအပ်လုဒ်ကို ပယ်ချသည် | quotation mark မပါသော `name` နှင့် `description`၊ အမည်သည် ကျွမ်းကျင်မှုအမည်နှင့် တူညီရမည်၊ ဖိုင်အများဆုံး 512 ခု။ |

## စစ်ဆေးအတည်ပြုထားသည့်အရာများ

**လက်တွေ့ (2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်၊ ယာယီစမ်းသပ်ပရောဂျက်၊ North Central US):** ထည့်သွင်းဗက်တာဖြန့်ကျက်မှု ဖန်တီးခြင်း၊
မှတ်ဉာဏ်သိုလှောင်မှုနှင့် အေးဂျင့်ဖန်တီးခြင်း၊ အသုံးပြုသူတစ်ဦးအတွက် စကားဝိုင်းများကြားတွင် ပြန်လည်မှတ်မိမှုနှင့် အခြားတစ်ဦးအတွက် သီးခြားထားမှု၊
`search_memories`, `delete_scope`၊ သိုလှောင်မှုနှင့် အေးဂျင့်ဖျက်ခြင်း၊ SDK ကျွမ်းကျင်မှုဖန်တီးခြင်း၊ ဒုတိယဗားရှင်း၊ စာရင်းပြုစုခြင်း၊
ဗားရှင်းများ၊ ပုံသေဗားရှင်းပြောင်းခြင်း၊ Copilot harness အေးဂျင့်နှင့် ချိတ်ဆက်ခြင်း၊ တစ်ခု `ask`နှင့် ဖျက်ခြင်း၊ ထည့်သွင်းဗက်တာ
ဖြန့်ကျက်မှုဖျက်ခြင်း။

**လက်တွေ့မစစ်ဆေးထား:** အဆိုပါ `azd ai skill` ညွှန်ကြားချက်များ (စမ်းသပ်ပတ်ဝန်းကျင်တွင် azd အကောင့်ဝင်မှု မအောင်မြင်ခဲ့သဖြင့်
CLI အကူအညီအချက်အလက်နှင့်သာ အော့ဖ်လိုင်းစစ်ဆေးထားသည်), `azd ai skill download`၊ နှင့်
toolbox တစ်ခုနှင့် ကျွမ်းကျင်မှုချိတ်ဆက်ခြင်း။

**အော့ဖ်လိုင်း:** `tests/test_memory_and_skills.py` ကျွမ်းကျင်မှု၏ ရှေ့ပိုင်းအချက်အလက်နှင့် ဗားရှင်းများ၊ README
ညွှန်ကြားချက်များနှင့် နမူနာအကူအညီလုပ်ဆောင်ချက်များကို ကွန်ရက်မသုံးဘဲ စစ်ဆေးထားသည်။

## ရင်းမြစ်များ

- [Foundry Agent Service ရှိ မှတ်ဉာဏ်](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [မှတ်ဉာဏ်ဖန်တီးခြင်းနှင့် အသုံးပြုခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [ကျွမ်းကျင်မှုများ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness နှင့် ကိရိယာများ၊ ကျွမ်းကျင်မှုများကို အသုံးပြုခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [မော်ဒယ်အနားယူအသုံးပြုမှုအချိန်ဇယား](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ဖော်မတ်](https://agentskills.io)

## နောက်တစ်ဆင့်များ

ပြန်သွားရန် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md) စကားဝိုင်းသိုလှောင်မှုအတွက်၊ သို့မဟုတ်
သို့ [သင်ခန်းစာ 6](../lesson-6-toolbox/README.md) ကိရိယာများကို ထိန်းချုပ်ပြီး toolbox တစ်ခုနှင့် ကျွမ်းကျင်မှုများချိတ်ဆက်ရန်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->