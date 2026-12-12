# Foundry prompt runtime နှစ်မျိုးဖြင့် တူညီသော စတင်အသုံးပြုမှုလုပ်ငန်းကို လုပ်ဆောင်ပါ

သိမ်းဆည်းထားသော [prompt agent တစ်ခု](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) တွင် အမည်နှင့် ဗားရှင်းတစ်ခု ရှိသည်။ Foundry က ၎င်း၏ ညွှန်ကြားချက်များကို လုပ်ဆောင်သည်။ ဤအရာသည် Python က model ခေါ်ဆိုမှုများကို စီမံလုပ်ဆောင်ပေးသည့် Lesson 2 DevUI နမူနာနှင့်လည်းကောင်း၊ [Lesson 4 ၏ hosted agent](../../lesson-4-agentdeployment/README.md)တွင် Foundry က **သင့်ကုဒ်**.

| ဤအရာကို စမ်းကြည့်ပါ | သတိပြုရမည့်အချက်များ |
| --- | --- |
| [မူလ prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | ဗားရှင်းသတ်မှတ်ထားသော agent က checklist မေးခွန်းကို ဖြေဆိုသည်။ container၊ စိတ်ကြိုက်စီမံလုပ်ဆောင်မှု သို့မဟုတ် harness ကိရိယာများ မလိုအပ်ပါ။ |
| [Microsoft Copilot harness (အကြိုကြည့်ရှုမှု)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ၎င်းသည် prompt agent အဖြစ်ပင် ရှိနေဆဲဖြစ်သည်။ ၎င်းသည် checklist ကို စီမံခန့်ခွဲထားသော workspace တွင် ရေးသားပြီး နောက်တစ်ကြိမ်တွင် ၎င်းကို ဖတ်ရှုနိုင်သည်။ Docker image သို့မဟုတ် စက်တွင်း harness ကို လုပ်ဆောင်ရန် မလိုအပ်ပါ။ |

## ၁။ မူလ prompt agent တစ်ခု ဖန်တီးပါ

ထည့်သွင်းပါ [root လိုအပ်ချက်များ](../../../../requirements.txt)၊ လက်မှတ်ဝင်ပြီး `az login`၊ ကူးယူပါ [`.env.example`](../../../../.env.example) သို့ `.env` ကို repository root တွင်။ သတ်မှတ်ပါ `FOUNDRY_PROJECT_ENDPOINT` နှင့် `FOUNDRY_MODEL` ကို သင့် **ပရောဂျက်** endpoint နှင့် **deployment အမည်**. သင့်အထောက်အထားတွင် **Foundry User** ထိုပရောဂျက်သို့ ဝင်ရောက်ခွင့် လိုအပ်သည်။

repository root မှ:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ရှာဖွေပါ `Created onboarding-…, version …` နောက်တွင် မဗလာဖြစ်သော checklist တစ်ခု ပါရှိရမည်။ ဤ script သည် အမည်ထူးခြားသော agent တစ်ခုကို ဖန်တီးကာ conversation တစ်ခု စတင်ပြီး၊ agent ၏ Responses endpoint ကို ခေါ်ဆိုကာ၊ ပြီးဆုံးချိန်တွင် conversation နှင့် နမူနာ agent ကို ဖျက်ပစ်သည်။ SDK ၏ `allow_preview=True` က **agent အလိုက် သတ်မှတ်ထားသော client ကို**; ဖွင့်ပေးသော်လည်း Copilot harness ကို ဖွင့်ပေးခြင်း မဟုတ်ပါ။ ဤခေါ်ဆိုမှုအတွက် model အသုံးပြုမှု ကုန်ကျစရိတ် ရှိသည်။ ရှင်းလင်းမှုမပြီးမီ လုပ်ငန်းစဉ်ကို ရပ်တန့်လိုက်ပါက Foundry တွင် ပြသထားသော နမူနာ agent ကိုသာ ဖျက်ပါ။

## ၂။ စီမံခန့်ခွဲထားသော Copilot harness ကို စမ်းကြည့်ပါ (အများပြည်သူသုံး အကြိုကြည့်ရှုမှု)

အသုံးပြုပါ **agent အမည်အသစ်**: ဤအကြိုကြည့်ရှုကာလအတွင်း ရှိပြီးသား agent ဗားရှင်းကို ပြောင်းလဲခြင်းဖြင့် harness ကို ထည့်သွင်းခြင်း သို့မဟုတ် ဖယ်ရှားခြင်း မပြုနိုင်ပါ။ စစ်ဆေးပါ [ပံ့ပိုးထားသော ဒေသများနှင့် model များ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) ကို ဦးစွာစစ်ဆေးပါ။ deployment သည် reasoning နှင့် tool calling ကို ပံ့ပိုးရမည်။ ကိုယ်ပိုင် model ကို အသုံးပြုသည့် deployment များကို ပံ့ပိုးမထားပါ။ ဤအကြိုကြည့်ရှုမှုတွင် ထုတ်လုပ်ရေးအတွက် SLA မရှိပါ။

အသုံးပြုပါ **ရှိပြီးသား သင်ယူရေးပရောဂျက်** နှင့် model deployment ကို။ ထည့်သွင်းပါ [azd နှင့် Foundry extensions များ](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)၊ လက်မှတ်ဝင်ပြီး `azd auth login`ကို ဖွင့်ပါ `managed-harness` terminal တစ်ခုတွင်။ ထို shell အတွက် အကြိုကြည့်ရှုမှုကို ဖွင့်ပါ:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash တွင် အသုံးပြုပါ `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`။ azd environment ကို တိတိကျကျ သတ်မှတ်ပါ။ ၎င်းသည် repository ၏ Python `.env`နှင့် သီးခြားဖြစ်သည်။ အောက်ပါ နေရာလွတ်အစားထိုးစာသားများကို သင့်တွင် ရှိပြီးသား တန်ဖိုးများဖြင့် အစားထိုးပါ။ အကယ်၍ `onboarding-checklist` ကို အသုံးပြုထားပြီးဖြစ်ပါက service ၏ `name` ကို `azure.yaml` တွင် deployment မလုပ်မီ အမည်အသစ်တစ်ခုအဖြစ် ပြောင်းပါ။

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

ထုတ်ဝေထားသော ဗားရှင်းကို စစ်ဆေးပါ။ ၎င်း၏ သတ်မှတ်ချက်တွင် `kind: prompt`, `harness.type: microsoft_copilot_preview`ပါရှိပြီး harness toolset တွင် ဖိုင်ဖတ်ခြင်းနှင့်/ရေးခြင်းကိုသာ ဖွင့်ထားသင့်သည်။ ဤဥပမာတွင် shell၊ ဝဘ်ဝင်ရောက်ခွင့်၊ subagent များ သို့မဟုတ် tool ချိတ်ဆက်မှု မလိုအပ်ပါ။

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ဖိုင်ရေးသားပြီးကြောင်း ပြောဆိုချက်ကိုသာ မကြည့်ဘဲ response trace ထဲရှိ ဖိုင်လုပ်ဆောင်မှုများကို ရှာဖွေပါ။ SDK output တွင် ၎င်းတို့သည် `function_call` ကဲ့သို့သော item များဖြစ်ပြီး `create` နှင့် `view`တို့ဖြစ်ကာ၊ တစ်ခုစီ၏နောက်တွင် `function_call_output`ပါရှိသည်။ ဒုတိယအကြိမ်အလှည့်သည် **တူညီသော conversation**. ကို အသုံးပြုရမည်။ Conversation အသစ်တစ်ခုတွင် သီးခြား workspace တစ်ခု ရရှိပြီး ဖိုင်ကို မမြင်နိုင်ပါ။ ၎င်းသည် ရေရှည်သိမ်းဆည်းနိုင်သော စာရွက်စာတမ်းသိုလှောင်မှု မဟုတ်ပါ။ SDK ကုဒ်တွင် **agent ၏** Responses endpoint ကို အသုံးပြုပြီး တောင်းဆိုမှုတိုင်းတွင် conversation ကို တိတိကျကျ သတ်မှတ်ပါ။ ဤနေရာတွင် ပရောဂျက်အဆင့် Responses endpoint ကို အစားထိုးအသုံးပြု၍ မရပါ။

Checklist ကို စာသားအဖြစ် ပြန်ဖတ်ခြင်းသည် ဒေါင်းလုဒ်လုပ်နိုင်သော ဖိုင်တစ်ခုကို ပြန်ပေးခြင်းနှင့် မတူပါ။ ဖန်တီးထားသောဖိုင်များကို ပြန်ပေးရန် သို့မဟုတ် Toolbox အသုံးပြုရန်၊ **agent ၏ အထောက်အထား** သည်လည်း ပရောဂျက်တွင် Foundry User ခွင့်ပြုချက် လိုအပ်သည်။ developer ကိုသာ ခွင့်ပြုချက်ပေးထားရုံဖြင့် မလုံလောက်ပါ။ ဤ lab တွင် ထိုစွမ်းရည်နှစ်မျိုးစလုံး မလိုအပ်ပါ။

ပြီးသွားသောအခါ၊ ဤဥပမာ၏ directory တွင် `azd ai agent delete` ကို လုပ်ဆောင်ပါ။ အတည်ပြုချက်တောင်းသည့်နေရာတွင် ပစ်မှတ်အမည်ကို ပြန်လည်စစ်ဆေးပြီး **မ** ပါနှင့်၊ မျှဝေထားသော ပရောဂျက် သို့မဟုတ် resource group ကို ဖျက်ပါ။ Script တစ်ခုတွင် `--no-prompt` ကိုလည်း လိုအပ်သည် `--force` ကို အတိအလင်း သဘောတူခွင့်ပြုချက်အဖြစ်။ ကြည့်ပါ [Copilot harness ကို အသုံးပြုခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) လက်ရှိ tool၊ ဖိုင်၊ အထောက်အထားနှင့် အကြိုကြည့်ရှုမှု ကန့်သတ်ချက်များအတွက်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->