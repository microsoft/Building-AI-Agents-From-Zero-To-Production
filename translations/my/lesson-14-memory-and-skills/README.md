# သင်ခန်းစာ 14: Foundry agent များအတွက် ရေရှည်မှတ်ဉာဏ်နှင့် ပြန်လည်အသုံးပြုနိုင်သော ကျွမ်းကျင်မှုများ (အစမ်းကြည့်ရှုမှု)

> **အခြေအနေ: အစမ်းကြည့်ရှုမှု။ 2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် Learn ကို စစ်ဆေးခဲ့သည်.** Memory store များ၊ memory search tool၊ Foundry
> skill များနှင့် Microsoft Copilot harness တို့သည် အစမ်းကြည့်ရှုဆဲ လုပ်ဆောင်ချက်များဖြစ်သည်။ အမည်များ၊ ကန့်သတ်ချက်များနှင့် ဒေသများသည်
> ပြောင်းလဲနိုင်သည်။ ကြည့်ရှုရန် [Microsoft Azure အစမ်းကြည့်ရှုမှုများအတွက် ဖြည့်စွက်အသုံးပြုမှုစည်းမျဉ်းများ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## သင်ယူရမည့်အရာများ

- ဘယ်လို **memory store တစ်ခုက** စကားဝိုင်းများအကြား အသုံးပြုသူတစ်ဦးအကြောင်း အချက်အလက်များကို သိမ်းဆည်းထားပြီး၊ ၎င်းသည်
  သင်ခန်းစာ 5 ရှိ [စကားဝိုင်းသိုလှောင်မှုနှင့် မည်သို့ကွာခြားသည်](../lesson-5-hosted-agents-production/README.md).
- အသုံးပြုသူတစ်ဦးစီအတွက် memory ကို မည်သို့သတ်မှတ်ကန့်သတ်ရန်၊ memory search tool ဖြင့် agent တစ်ခုနှင့် မည်သို့ချိတ်ဆက်ရန်နှင့်
  အသုံးပြုသူ၏ memory များကို မည်သို့ဖျက်ရန်။
- မည်သို့ဖန်တီးရမည် **skill တစ်ခု** (ဗားရှင်းစီမံထားသော `SKILL.md` ပက်ကေ့ချ်)၊ ဗားရှင်း 2 ကို ထုတ်ဝေပြီး သတ်မှတ်ထားသော
  ဗားရှင်းတစ်ခုကို agent တစ်ခုနှင့် ချိတ်ဆက်ရန်။
- skill များသည် သင်ခန်းစာ 6 တွင် စီမံခန့်ခွဲခဲ့သော tool များနှင့် MCP server များနှင့် မည်သို့ကွာခြားသည် [သင်ခန်းစာ 6](../lesson-6-toolbox/README.md).

## ကြိုတင်လိုအပ်ချက်များ

| လိုအပ်ချက် | အသေးစိတ် |
|------|--------|
| Foundry ပရောဂျက် | memory ကို ပံ့ပိုးသော ဒေသရှိ Microsoft Foundry ပရောဂျက် (နှင့် skill ချိတ်ဆက်ခြင်းအဆင့်အတွက် Copilot harness)။ စစ်ဆေးရန် Learn စာမျက်နှာများကို ကြည့်ပါ [ရင်းမြစ်များ](#sources). |
| အခန်းကဏ္ဍ | ပရောဂျက်တွင် Foundry User |
| Chat မော်ဒယ် | တစ်ခု `gpt-5.1` ဖြန့်ကျက်မှု (`FOUNDRY_MODEL`) |
| Embedding မော်ဒယ် | တူညီသော ပရောဂျက်တွင် embedding ဖြန့်ကျက်မှုတစ်ခု (`MEMORY_EMBEDDING_MODEL`)။ Learn ၏ နမူနာတွင် `text-embedding-3-small`ကို အသုံးပြုထားသည်။ ရွေးချယ်ခြင်းမပြုမီ မော်ဒယ်အနားယူသတ်မှတ်ချိန်ဇယားကို စစ်ဆေးပါ။ |
| ကိရိယာများ | Python 3.12 နှင့်အထက်၊ Azure CLI သို့ အကောင့်ဝင်ထားရန် (`az login`), `azd` 1.40.2 နှင့်အထက်၊ `azure.ai.skills` 1.0.1 extension |
| ပက်ကေ့ချ်များ | `pip install -r requirements.txt` (အသုံးပြုသည် `azure-ai-projects` 2.11.0) |
| ကုန်ကျစရိတ် | Embedding ဖြန့်ကျက်မှု၊ မော်ဒယ်ခေါ်ဆိုမှုများနှင့် memory ထုတ်ယူခြင်းအတွက် ငွေကောက်ခံပါသည်။ စွမ်းဆောင်ရည်ကို နည်းနည်းသာထားပြီး အဆုံးတွင် ရှင်းလင်းဖျက်သိမ်းပါ။ |

## 1. အယူအဆများ

### Memory နှင့် စကားဝိုင်းမှတ်တမ်း

| | စကားဝိုင်းသိုလှောင်မှု (သင်ခန်းစာ 5) | Memory store (ဤသင်ခန်းစာ၊ အစမ်းကြည့်ရှုမှု) | သင်ကိုယ်တိုင်သိမ်းဆည်းထားသော မှတ်တမ်း |
|---|---|---|---|
| သိမ်းဆည်းထားသည် | စကားဝိုင်းတစ်ခု၏ အလှည့်တိုင်း | အနှစ်ချုပ်ထားသော အသုံးပြုသူအချက်အလက်များ၊ အကျဉ်းချုပ်များနှင့် သင်ယူထားသော ညွှန်ကြားချက်များ | သင်ဒီဇိုင်းဆွဲထားသမျှ |
| သက်တမ်း | စကားဝိုင်းတစ်ခု | စကားဝိုင်းများအကြား၊ သတ်မှတ်ထားသော `scope` | မဖျက်မချင်း |
| ထုတ်ယူခြင်း | မရှိ (ပြန်ဖွင့်ခြင်း) | Chat မော်ဒယ်က သင့်အစား လုပ်ဆောင်ပြီးနောက် ရှာဖွေရန် embedding ပြုလုပ်သည် | သင်ရေးသားသည် |
| လိုအပ်သည်များ | စကားဝိုင်း ID | Chat မော်ဒယ်၊ embedding မော်ဒယ်၊ အသုံးပြုသူတစ်ဦးစီအတွက် scope | ဒေတာဘေ့စ်နှင့် ပြန်လည်ရယူရေးကုဒ် |
| ဖျက်ခြင်း | စကားဝိုင်းကို ဖျက်ပါ | `delete_scope` အသုံးပြုသူတစ်ဦးအတွက် သို့မဟုတ် store ကို ဖျက်ပါ | သင့်ကုဒ် |

agent က *သင်ယူခဲ့သော* လူတစ်ဦးအကြောင်း အချက်အလက်များအတွက် memory ကို အသုံးပြုပါ။ စနစ်တကျစီမံထားသော
ကုမ္ပဏီအသိပညာအတွက် Foundry IQ သို့မဟုတ် AI Search ကို အသုံးပြုပြီး အသုံးပြုသူ၏ ကိုယ်ပိုင်စာရွက်စာတမ်းများအတွက် file search ကို အသုံးပြုပါ။

### Skill၊ tool နှင့် MCP နှိုင်းယှဉ်ချက်

| | Tool သို့မဟုတ် MCP server ([သင်ခန်းစာ 6](../lesson-6-toolbox/README.md)) | Skill (ဤသင်ခန်းစာ၊ အစမ်းကြည့်ရှုမှု) |
|---|---|---|
| အဓိပ္ပာယ် | ခေါ်ဆိုအသုံးပြုနိုင်သော endpoint တစ်ခုဖြစ်ပြီး *လုပ်ဆောင်သည်* တစ်စုံတစ်ရာကို | ပါဝင်သည့် ဖိုင်တွဲတစ်ခုဖြစ်ပြီး `SKILL.md` မော်ဒယ်ကို ပြောပြသည့် *မည်သို့* တစ်စုံတစ်ရာကို လုပ်ဆောင်ရမည်ကို |
| ဗားရှင်းစီမံမှု | Toolbox ဗားရှင်းများ | မပြောင်းလဲနိုင်သော skill ဗားရှင်းများနှင့် ပြောင်းရွှေ့နိုင်သော မူလဗားရှင်း |
| ကုဒ်ကို လုပ်ဆောင်သည် | ဟုတ်ကဲ့၊ ဆာဗာတွင် | မဟုတ်ပါ၊ ၎င်းသည် ညွှန်ကြားချက်များသာဖြစ်သည် (နှင့် ရွေးချယ်နိုင်သော ကိုးကားဖိုင်များ) |

Microsoft Copilot harness ကို အသုံးပြုသည့် prompt agent တွင် skill တစ်ခုကို ဗားရှင်းသတ်မှတ်၍ ချိတ်ဆက်ထားနိုင်သည် (အစမ်းကြည့်ရှုမှု)၊ ချိတ်ဆက်ထားနိုင်သည်
toolbox တစ်ခုနှင့်ဖြစ်စေ၊ agent ပရောဂျက်တစ်ခုအတွင်းသို့ ဒေါင်းလုဒ်လုပ်၍ဖြစ်စေ။

## 2. Memory

### Embedding ဖြန့်ကျက်မှု ဖန်တီးခြင်း

Memory store တစ်ခုအတွက် embedding ဖြန့်ကျက်မှုတစ်ခု လိုအပ်သည်။ သင်၏ Foundry အကောင့်တွင် တစ်ခုဖန်တီးပါ (ဖြန့်ကျက်မှုများသည် တည်ရှိသည်
subscription တွင်မဟုတ်ဘဲ အကောင့်တွင်)။ ဤသင်ခန်းစာအတွက် Capacity 1 သည် လုံလောက်သည်။ အကယ်၍ `Standard` မရနိုင်ပါက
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

### ပတ်ဝန်းကျင်ကို သတ်မှတ်ခြင်း

ကူးယူပါ `.env.example`၊ ဖြည့်သွင်းပြီး export လုပ်ပါ။ စက်ရှင်တစ်ခုအတွက် ဥပမာ-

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

### Store နှင့် agent ကို ဖန်တီးပြီး သရုပ်ပြမှုကို လုပ်ဆောင်ပါ

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` memory store ကို ဖန်တီးသည် (`MemoryStoreDefaultDefinition` သင်၏ chat နှင့် embedding မော်ဒယ်များဖြင့်၊
အသုံးပြုသူပရိုဖိုင်နှင့် chat အကျဉ်းချုပ်ကို ဖွင့်ထားပြီး) prompt agent တစ်ခုကိုလည်း ဖန်တီးသည် `MemorySearchPreviewTool`။ Tool ၏
scope သည် `{{$userId}}`ဖြစ်ပြီး Foundry က ဖြည့်သွင်းသည် `x-memory-user-id` ခေါ်ဆိုမှုတစ်ခုစီတွင် သင်ပေးပို့သော header မှ။

`demo` စကားဝိုင်း သုံးခုကို လုပ်ဆောင်သည်-

1. Alice က သက်သတ်လွတ်စားကြောင်း၊ dark roast ကော်ဖီကြိုက်ကြောင်းနှင့် Python ဖြင့် အလုပ်လုပ်ကြောင်း ပြောသည်။
2. Script က **တစ်ကြိမ်** (မူလတန်ဖိုး 70 စက္ကန့်) စောင့်ဆိုင်းသည်၊ အကြောင်းမှာ ထုတ်ယူမှုသည် အပြိုင်အဆိုင်မဟုတ်ဘဲ လုပ်ဆောင်ပြီး debounce ပြုလုပ်ထားသောကြောင့်
   `update_delay`.
3. Alice အတွက် စကားဝိုင်းအသစ်တစ်ခုတွင် ဘာမှာစားရမည်ကို မေးသည်။ Agent က သူမ၏ အချက်အလက်များကို ပြန်လည်မှတ်မိသည်။
4. Bob အတွက် စကားဝိုင်းအသစ်တစ်ခုတွင် အလားတူမေးခွန်းကို မေးသည်။ Agent သည် သူ့အကြောင်း ဘာမျှမသိပါ။

တွေ့ရှိရသော ရလဒ် (အတိုချုံ့ထားသည်):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### အသုံးပြုသူတစ်ဦး၏ memory များကို စစ်ဆေးပြီး ဖျက်ခြင်း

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

ပါဝင်သည့် အချက်ငါးချက်မှာ ပရိုဖိုင်အချက်အလက်များ၊ chat အကျဉ်းချုပ်နှင့် *လုပ်ထုံးလုပ်နည်းဆိုင်ရာ* အချက်နှစ်ချက် (သင်ယူထားသော
ညွှန်ကြားချက်များ)ဖြစ်သည်။ လုပ်ထုံးလုပ်နည်းဆိုင်ရာ memory ကို မူလအတိုင်း ဖွင့်ထားသဖြင့် သင်ရိုက်ထည့်ထားသော အချက်အလက်များထက် ပိုများသည်ကို မျှော်လင့်ပါ။

### ကိုယ်ရေးကိုယ်တာနှင့် ဘေးကင်းလုံခြုံရေး

- Memory store များတွင် ကိုယ်ရေးအချက်အလက်များ ပါဝင်သည်။ မည်သည့်အရာများကို သိမ်းထားကြောင်း အသုံးပြုသူများကို ပြောပြပြီး ဖျက်နိုင်ရန် နည်းလမ်းပေးပါ
  (`delete_scope` အသုံးပြုသူတစ်ဦးစီအတွက်၊ store ကို ဖျက်ခြင်းသည် ပြန်ပြင်၍မရပါ).
- အသုံးပြုပါ `user_profile_details` အရေးကြီးသော အချက်အလက်များကို ချန်လှပ်ရန်၊ နှင့် `default_ttl_seconds` (ဖန်တီးချိန်တွင် သတ်မှတ်ထားသော)
  အလိုအလျောက် သက်တမ်းကုန်ဆုံးမှုအတွက်။
- Prompt injection ကြောင့် memory ကို အဆိပ်ခတ်နိုင်သည်။ Content Safety ကို အသုံးပြုပြီး ရန်လိုသည့်အခြေအနေများဖြင့် စမ်းသပ်ပါ။
- ကန့်သတ်ချက်များ- store တစ်ခုလျှင် scope 100 ခုနှင့် scope တစ်ခုလျှင် memory 10,000 ခု။ VNet ဖြင့် မပံ့ပိုးပါ။

## 3. Skill များ

ဤဖိုင်တွဲရှိ skill ဗားရှင်းနှစ်ခုမှာ `skills/dev-onboarding/v1` နှင့် `v2`ဖြစ်သည်။ ဗားရှင်း 2 တွင်
မဖြစ်မနေ လုပ်ဆောင်ရသော လုံခြုံရေးသင်တန်းအဆင့်ကို ထည့်ထားသည်။ ဖိုင်တွဲတစ်ခုစီတွင် `SKILL.md` ပါရှိပြီး၊ `name` နှင့် `description` front
matter ပါရှိသည် (နှစ်ခုလုံးသည် ကိုးကားအမှတ်မပါရပါ။ အမည်တွင် စာလုံးသေး၊ ဂဏန်းနှင့် တုံးတိုများသာ ပါဝင်ရမည်ဖြစ်ပြီး အများဆုံး စာလုံး 64 လုံးဖြစ်သည်).

### azd ဖြင့်

Command group သည် `azd ai skill` (အနည်းကိန်းဖြစ်သည်)။ Front matter ရှိ `name` သည် skill အမည်နှင့် ကိုက်ညီရမည်၊
ထို့ကြောင့် သင်ဖန်တီးမည့် skill နှင့် ကိုက်ညီသော ဖိုင်တွဲမိတ္တူကို အသုံးပြုပါ၊ ၎င်း၏ `name` သည် ကိုက်ညီစေရန်။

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

`update` လက်ရှိဗားရှင်းကို မည်သည့်အခါမျှ မပြောင်းလဲပါ။ နောက်ဗားရှင်းကို ဖန်တီးသည်။ `--set-default-version` သည်
ပြန်လည်ရုပ်သိမ်းရန်အတွက် မူလဗားရှင်းကို ပြောင်းပေးသည်။

### SDK ဖြင့်

`manage_skill.py` အသုံးပြုသည် `project.beta.skills`။ ၎င်းသည် ဖိုင်တွဲကို zip လုပ်ပြီး (နှင့် `SKILL.md` ကို archive ၏
root)တွင် ထည့်ကာ အမည်ကို စစ်ဆေးပြီး upload လုပ်သည်။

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

ဗားရှင်းတစ်ခုကို upload လုပ်ခြင်းသည် ၎င်းကို မူလဗားရှင်းအဖြစ်လည်း သတ်မှတ်သဖြင့်၊ ပြန်လည်ရုပ်သိမ်းလိုသည့်အခါ `default` ကို လုပ်ဆောင်ပါ။

### Agent တစ်ခုနှင့် ချိတ်ဆက်ပြီး မေးမြန်းခြင်း

ချိတ်ဆက်ရန် Microsoft Copilot harness ကို ပံ့ပိုးသော ဒေသနှင့် ပရောဂျက် လိုအပ်သည် (အစမ်းကြည့်ရှုမှု)။
မူလဗားရှင်း ပြောင်းလဲသည့်အခါ agent မပြောင်းလဲစေရန် ဗားရှင်းတစ်ခုကို သတ်မှတ်ပါ-

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

ပြန်ကြားချက်သည် ဗားရှင်း 2 ၏ လုံခြုံရေးအဆင့်အပါအဝင် skill ၏ စစ်ဆေးစာရင်းအတိုင်း ဖြစ်ခဲ့သည်။ Harness agent များကို
၎င်းတို့၏ ကိုယ်ပိုင် agent endpoint မှတစ်ဆင့်သာ ရောက်ရှိနိုင်ပြီး ခေါ်ဆိုမှုတိုင်းတွင် စကားဝိုင်းတစ်ခု လိုအပ်သည်။ ၎င်းကို
`ask` ကိုင်တွယ်သည်။

## 4. ရှင်းလင်းဖျက်သိမ်းခြင်း

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API ကို အသုံးပြုပြီး skill agent ကို ဖျက်ပါ (`force`)၊ ထို့နောက် embedding ဖြန့်ကျက်မှုကို ဖျက်ပါ-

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

| လက္ခဏာ | ဖြေရှင်းချက် |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | အသုံးပြုပါ `--sku-name GlobalStandard`. |
| Alice ၏ ဒုတိယစက်ရှင်တွင် အချက်အလက်များကို ပြန်မမှတ်မိပါ | ထုတ်ယူမှုသည် အပြိုင်အဆိုင်မဟုတ်ဘဲ လုပ်ဆောင်သည်။ `MEMORY_UPDATE_DELAY`ထက် ပိုစောင့်ပါ၊ သို့မဟုတ် တိုးမြှင့်ပါ `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` အထောက်အထားစစ်ဆေးမှု အမှားဖြင့် မအောင်မြင်ပါ | azd တွင် ၎င်း၏ ကိုယ်ပိုင်အကောင့်ဝင်မှု ရှိသည်။ လုပ်ဆောင်ရန် `azd auth login`။ SDK script တွင် အသုံးပြုသည် `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | အသုံးပြုပါ `get_openai_client(agent_name=...)` အဖြစ် `manage_skill.py ask` လည်း လုပ်ဆောင်သည်။ |
| `conversation parameter is required` | စကားဝိုင်းတစ်ခုကို ဦးစွာဖန်တီးပြီး ၎င်း၏ ID ကို ပေးပို့ပါ။ |
| Skill upload ကို ပယ်ချခဲ့သည် | ကိုးကားအမှတ်မပါသော `name` နှင့် `description`၊ အမည်သည် skill အမည်နှင့် တူရမည်၊ ဖိုင် 512 ဖိုင်ထက် မပိုရပါ။ |

## စစ်ဆေးအတည်ပြုထားသည့်အရာများ

**တိုက်ရိုက် (2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်၊ ယာယီပရောဂျက်၊ North Central US):** embedding ဖြန့်ကျက်မှုဖန်တီးခြင်း၊
memory store နှင့် agent၊ အသုံးပြုသူတစ်ဦးအတွက် စကားဝိုင်းများအကြား ပြန်လည်မှတ်မိမှုနှင့် အခြားအသုံးပြုသူတစ်ဦးအတွက် သီးခြားဖြစ်မှု၊
`search_memories`, `delete_scope`၊ store နှင့် agent ဖျက်ခြင်း၊ SDK skill ဖန်တီးခြင်း၊ ဒုတိယဗားရှင်း၊ စာရင်းပြုစုခြင်း၊
ဗားရှင်းများ၊ မူလဗားရှင်းပြောင်းခြင်း၊ Copilot harness agent တစ်ခုနှင့် ချိတ်ဆက်ခြင်း၊ တစ်ခု `ask`နှင့် ဖျက်ခြင်း၊ embedding
ဖြန့်ကျက်မှု ဖျက်ခြင်း။

**တိုက်ရိုက်စမ်းသပ်၍ အတည်မပြုထားပါ:** ထို `azd ai skill` command များကို (စမ်းသပ်မှုပတ်ဝန်းကျင်တွင် azd အထောက်အထားစစ်ဆေးမှု မအောင်မြင်ခဲ့သဖြင့်
CLI အကူအညီကိုသာ အခြေခံ၍ offline စစ်ဆေးထားသည်), `azd ai skill download`၊ ထို့အပြင်
toolbox တစ်ခုနှင့် skill ချိတ်ဆက်ခြင်းကိုလည်း။

**Offline:** `tests/test_memory_and_skills.py` skill front matter နှင့် ဗားရှင်းများ၊ README
command များနှင့် နမူနာ helper များကို ကွန်ရက်မသုံးဘဲ စစ်ဆေးသည်။

## ရင်းမြစ်များ

- [Foundry Agent Service ရှိ Memory](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Memory ဖန်တီးခြင်းနှင့် အသုံးပြုခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skill များ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot harness ဖြင့် tool နှင့် skill များကို အသုံးပြုခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [မော်ဒယ်အနားယူသတ်မှတ်ချိန်ဇယား](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ဖော်မတ်](https://agentskills.io)

## နောက်တစ်ဆင့်များ

ပြန်သွားရန် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md) စကားဝိုင်းသိုလှောင်မှုအကြောင်း လေ့လာရန်၊ သို့မဟုတ်
သွားရန် [သင်ခန်းစာ 6](../lesson-6-toolbox/README.md) tool များကို စီမံခန့်ခွဲပြီး toolbox တစ်ခုနှင့် skill များကို ချိတ်ဆက်ရန်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->