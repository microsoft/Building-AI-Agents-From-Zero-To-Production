# Foundry prompt runtime နှစ်ခုဖြင့် တူညီသော စတင်မိတ်ဆက်မှုလုပ်ငန်းကို လုပ်ဆောင်ပါ

တစ်ခုသော [သိမ်းဆည်းထားသော prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) သင့် Foundry project တွင် အမည်နှင့် version တစ်ခုရှိသည်။ Foundry က ၎င်း၏ညွှန်ကြားချက်များကို လုပ်ဆောင်ပေးသည်။ ၎င်းသည် Python က model ခေါ်ဆိုမှုများကို စီမံလုပ်ဆောင်သည့် Lesson 2 DevUI နမူနာနှင့်လည်းကောင်း၊ [Lesson 4 ၏ hosted agent](../../lesson-4-agentdeployment/README.md)တွင် Foundry က **သင့် code ကို**.

| စမ်းကြည့်ရန် | သတိပြုရန် |
| --- | --- |
| [မူလ prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | version သတ်မှတ်ထားသော agent က checklist မေးခွန်းတစ်ခုကို ဖြေသည်။ container၊ ကိုယ်ပိုင် orchestration သို့မဟုတ် harness ကိရိယာများ မလိုအပ်ပါ။ |
| [Microsoft Copilot harness (အကြိုကြည့်ရှုမှု)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ၎င်းသည် prompt agent တစ်ခုအဖြစ်ပင် ရှိနေဆဲဖြစ်သည်။ ၎င်းက checklist ကို စီမံခန့်ခွဲထားသော workspace ထဲသို့ ရေးသားနိုင်ပြီး နောက်တစ်ကြိမ်တွင် ပြန်ဖတ်နိုင်သည်။ Docker image သို့မဟုတ် စက်တွင်း harness ကို လုပ်ဆောင်ရန် မလိုပါ။ |

## ၁။ မူလ prompt agent တစ်ခု ဖန်တီးပါ

ထည့်သွင်းရမည့် [root requirements များ](../../../../requirements.txt)ဖြင့် ဝင်ရောက်ပါ `az login`ပြီး ကူးယူရန် [`.env.example`](../../../../.env.example) သို့ `.env` repository root တွင် သတ်မှတ်ပါ `FOUNDRY_PROJECT_ENDPOINT` နှင့် `FOUNDRY_MODEL` သင့် **project** endpoint နှင့် **deployment name**. သင့်အထောက်အထားတွင် **Foundry User** အဆိုပါ project သို့ ဝင်ရောက်ခွင့် လိုအပ်သည်။

repository root မှ—

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

အောက်ပါတို့ကို ရှာကြည့်ပါ `Created onboarding-…, version …` ထို့နောက်တွင် checklist အလွတ်မဟုတ်ဘဲ ပါလာသည်ကို ကြည့်ပါ။ Script သည် အမည်ထူးခြားသော agent တစ်ခုကို ဖန်တီးပြီး conversation တစ်ခု စတင်ကာ agent ၏ Responses endpoint ကို ခေါ်ဆိုပြီး ထွက်သည့်အခါ conversation နှင့် နမူနာ agent ကို ဖျက်ပစ်သည်။ SDK ၏ `allow_preview=True` သည် **agent အလိုက် သတ်မှတ်ထားသော client ကို**; ဖွင့်ပေးသော်လည်း Copilot harness ကို ဖွင့်ပေးခြင်း မဟုတ်ပါ။ ဤခေါ်ဆိုမှုကြောင့် model အသုံးပြုမှု ကုန်ကျစရိတ် ရှိသည်။ ရှင်းလင်းရေးမလုပ်မီ လုပ်ငန်းစဉ်ကို ရပ်တန့်လိုက်ပါက Foundry တွင် ပြထားသော နမူနာ agent ကိုသာ ဖျက်ပါ။

## ၂။ စီမံခန့်ခွဲထားသော Copilot harness ကို စမ်းသုံးပါ (အများပြည်သူသို့ အကြိုကြည့်ရှုရန် ထုတ်ပြန်ထားသော)

တစ်ခုကို အသုံးပြုပါ **agent အမည်အသစ်**: ဤအကြိုကြည့်ရှုကာလအတွင်း ရှိပြီးသား agent version ကို ပြောင်းလဲခြင်းဖြင့် harness ကို ထည့်သွင်းခြင်း သို့မဟုတ် ဖယ်ရှားခြင်း မပြုနိုင်ပါ။ [ပံ့ပိုးပေးထားသော ဒေသများနှင့် model များကို](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) ဦးစွာ စစ်ဆေးပါ။ Deployment သည် reasoning နှင့် tool calling ကို ပံ့ပိုးရမည်။ ကိုယ်ပိုင် model ယူဆောင်လာသည့် deployment များကို ပံ့ပိုးမထားပါ။ ဤအကြိုကြည့်ရှုမှုတွင် ထုတ်လုပ်ရေးအတွက် SLA မရှိပါ။

တစ်ခုကို အသုံးပြုပြီး **လက်ရှိရှိပြီးသား learning project** နှင့် model deployment ကို အသုံးပြုပါ။ [azd နှင့် Foundry extensions များကို](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)ဖြင့် ဝင်ရောက်ပြီး `azd auth login`ကို ဖွင့်ကာ `managed-harness` terminal ထဲတွင် လုပ်ဆောင်ပါ။ ထို shell အတွက် အကြိုကြည့်ရှုမှုကို ဖွင့်ပါ—

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash တွင် `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`ကို အသုံးပြုပါ။ azd environment ကို အတိအလင်း သတ်မှတ်ပါ။ ၎င်းသည် repository ၏ Python `.env`နှင့် သီးခြားဖြစ်သည်။ အောက်ပါ placeholder များကို သင့်လက်ရှိတန်ဖိုးများဖြင့် အစားထိုးပါ။ အကယ်၍ `onboarding-checklist` ကို အသုံးပြုပြီးသားဖြစ်ပါက service ၏ `name` ကို `azure.yaml` deployment မလုပ်မီ နာမည်အသစ်တစ်ခုအဖြစ် ပြောင်းပါ။

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

ထုတ်ပြန်ထားသော version ကို စစ်ဆေးပါ။ ၎င်း၏ definition တွင် `kind: prompt`, `harness.type: microsoft_copilot_preview`ပါဝင်ပြီး harness toolset တွင် ဖိုင်ဖတ်ခြင်းနှင့်/ရေးခြင်းကိုသာ ဖွင့်ထားသင့်သည်။ ဤဥပမာတွင် shell၊ web access၊ subagent များ သို့မဟုတ် tool connection မလိုအပ်ပါ။

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ဖိုင်ရေးပြီးကြောင်း ပြောဆိုချက်ကိုသာ မကြည့်ဘဲ response trace ထဲရှိ ဖိုင်လုပ်ဆောင်ချက်များကို ရှာပါ။ SDK output တွင် ၎င်းတို့သည် `function_call` ဥပမာအားဖြင့် `create` နှင့် `view`ကဲ့သို့သော item များဖြစ်ပြီး၊ တစ်ခုချင်းစီ၏နောက်တွင် `function_call_output`တစ်ခု လိုက်ပါသည်။ **တူညီသော conversation**. ကို ဒုတိယအလှည့်တွင် အသုံးပြုရမည်။ conversation အသစ်တစ်ခုသည် သီးခြား workspace ရရှိပြီး ဖိုင်ကို မမြင်နိုင်ပါ။ ၎င်းသည် ရေရှည်သိမ်းဆည်းနိုင်သော စာရွက်စာတမ်းသိုလှောင်မှု မဟုတ်ပါ။ SDK code တွင် **agent ၏** Responses endpoint နှင့် request တိုင်းတွင် conversation တစ်ခုကို အတိအလင်း သတ်မှတ်ပါ။ ဤနေရာတွင် project-level Responses endpoint ကို အစားထိုးအသုံးမပြုနိုင်ပါ။

Checklist ကို စာသားအဖြစ် ပြန်ဖတ်ခြင်းသည် ဒေါင်းလုဒ်လုပ်နိုင်သော ဖိုင်တစ်ခု ပြန်ပေးခြင်းနှင့် မတူပါ။ ဖန်တီးထားသောဖိုင်များကို ပြန်ပေးရန် သို့မဟုတ် Toolbox အသုံးပြုရန် **agent ၏ အထောက်အထားတွင်** လည်း project အတွက် Foundry User အခွင့်အရေး လိုအပ်သည်။ developer ကိုသာ ပေးထားခြင်း မလုံလောက်ပါ။ ဤ lab တွင် ထိုစွမ်းဆောင်ရည်နှစ်ခုလုံး မလိုအပ်ပါ။

ပြီးဆုံးသည့်အခါ ဤဥပမာ၏ directory ထဲတွင် `azd ai agent delete` ကို လုပ်ဆောင်ပါ။ အတည်ပြုရန် prompt တွင် target အမည်ကို စစ်ဆေးပါ။ **မ** ပါနှင့်။ shared project သို့မဟုတ် resource group ကို မဖျက်ပါနှင့်။ Script တစ်ခုတွင် `--no-prompt` လည်း လိုအပ်သည် `--force` ကို အတိအလင်း သဘောတူညီမှုအဖြစ် သတ်မှတ်ရန်။ [Copilot harness အသုံးပြုနည်းကို ကြည့်ပါ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) လက်ရှိ tool၊ ဖိုင်၊ အထောက်အထားနှင့် အကြိုကြည့်ရှုမှု ကန့်သတ်ချက်များအတွက်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->