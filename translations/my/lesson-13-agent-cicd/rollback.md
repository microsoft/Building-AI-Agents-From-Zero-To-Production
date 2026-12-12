# Hosted agent ကို ယခင်အခြေအနေသို့ ပြန်ပြောင်းခြင်း

Hosted agent ဗားရှင်းတစ်ခုသည် မပြောင်းလဲနိုင်သကဲ့သို့ ဗားရှင်းနံပါတ်များကိုလည်း ဘယ်တော့မှ ပြန်လည်အသုံးမပြုပါ။ ထို့ကြောင့် rollback ဆိုသည်မှာ **လမ်းကြောင်းပြောင်းလဲခြင်း**: agent ၏ endpoint ကို နောက်ဆုံးအောင်မြင်ခဲ့သော ဗားရှင်းသို့ ညွှန်ပြခြင်းဖြစ်သည်။ မည်သည့်အရာကိုမျှ ပြန်လည်တည်ဆောက်ခြင်း သို့မဟုတ် ပြန်လည်ဖြန့်ချိခြင်း မလုပ်ရဘဲ၊ မကောင်းသောဗားရှင်းကို စစ်ဆေးဖော်ထုတ်ရန် ဆက်လက်ရရှိနိုင်သည်။

> **အခြေအနေ:** ၂၀၂၆ ဒီဇင်ဘာ ၁၀ ရက်နေ့တွင် azd 1.40.2 နှင့် `azure.ai.agents` extension 1.3.1 ကို အသုံးပြု၍ စစ်ဆေးထားသည်။ Hosted-agent CI//CD အတွက် Learn လမ်းညွှန်၏ အချို့အပိုင်းများကို **(အစမ်းသုံး)**, အဖြစ် သတ်မှတ်ထားသောကြောင့် command များနှင့် output များ ပြောင်းလဲနိုင်သည်။ ဤလုပ်ထုံးလုပ်နည်းသည် [သင်ခန်းစာ 13](README.md).

## မစတင်မီ

အချက်သုံးချက် လိုအပ်သည်-

- အဆိုပါ **agent အမည်** (သည် `name` service ၏ အောက်တွင်ရှိသော `azure.yaml`) နှင့် **service အမည်** (အောက်တွင်ရှိသော key `services:`)တို့ဖြစ်သည်။ သင်ခန်းစာတွင် ၎င်းတို့သည် `dev-onboarding` နှစ်ခုစလုံးအတွက် ဖြစ်သည်။ `azd ai agent` command များသည် service အမည်ကို အသုံးပြုသည်။ service အမည်နှင့် မတူသော agent အမည်ကို ပေးပါက azd က `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ဖြင့် ရပ်တန့်သွားသည်။ အောက်ပါ request URL များတွင် agent အမည်ကို အသုံးပြုထားသည်။
- အဆိုပါ **နောက်ဆုံးအောင်မြင်ခဲ့သော ဗားရှင်းနံပါတ်**. မအောင်မြင်ခဲ့သော run ၏ job summary တွင် ၎င်းကို `Previous version`အဖြစ် ဖော်ပြထားသည်။ Foundry portal တွင်လည်း ဖတ်ရှုနိုင်သည်။
- ပြင်ဆင်နေသော stage အတွက် azd environment ကို `azd env new` ဖြင့် ဖန်တီးထားခြင်း သို့မဟုတ် `azd env select <environment>`ဖြင့် ရွေးထားခြင်း၊ ပရောဂျက်အတွက်လည်း လက်မှတ်ဝင်ထားသော အထောက်အထားများ လိုအပ်သည်။

## ၁။ endpoint ကို ကောင်းမွန်သော ဗားရှင်းသို့ သတ်မှတ်ပါ

ဗားရှင်းရွေးချယ်မှုတစ်ခုက အခြားသတ်မှတ်ချက် မပေးထားလျှင် endpoint သည် နောက်ဆုံးဗားရှင်းကို ပေးဆောင်သည်။ `azure.yaml`ရှိ service တွင် ရွေးချယ်မှုတစ်ခု ထည့်ပါ။ တိကျသော ဗားရှင်းနံပါတ်တစ်ခု၊ rule တစ်ခုတည်းနှင့် traffic ၁၀၀ ရာခိုင်နှုန်းကို အသုံးပြုပါ။ azd သည် `${VAR}` ဤ block အတွင်းရှိ ရည်ညွှန်းချက်များကို အစားထိုးမဖြည့်ပေးပါ။

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

၎င်းကို အသုံးချပါ။ ဤလုပ်ဆောင်ချက်သည် ဗားရှင်းအသစ်တစ်ခု ဖန်တီးခြင်းမဟုတ်ပါ-

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

pipeline ၏ **ယခင်ဗားရှင်းကို ပြန်ထားရန်** အဆင့်သည် promotion ပြီးနောက် အဆင့်တစ်ခု မအောင်မြင်သည့်အခါ အလိုအလျောက် အလားတူလုပ်ဆောင်ပြီး သတိပေးချက်တစ်ခုကို ဖော်ပြသည်။ ထိုအဆင့်သည် ယခင်ဗားရှင်းကိုသာ ပြန်ထားပေးသည်။ candidate ကို ဘယ်တော့မှ မဖျက်ပါ။

## ၂။ endpoint က ဘာကို ပေးနေသည်ကို စစ်ဆေးပါ

selector ကို ပြန်ဖတ်ပါ။ output တွင် ကောင်းမွန်သော ဗားရှင်းအတွက် rule တစ်ခုတည်းကို ၁၀၀ ရာခိုင်နှုန်းဖြင့် ပြသရမည်-

```bash
azd ai agent endpoint show dev-onboarding -o json
```

ထို့နောက် အမှန်တကယ် request တစ်ခု ပို့၍ အတည်ပြုပါ။ **မပါဘဲ** ပို့ပါ၊ အကြောင်းမှာ ဗားရှင်းတစ်ခုတွင် pin လုပ်ထားသော session သည် ၎င်း၏ compute လုပ်ဆောင်နေသည့်အချိန်အတွင်း ထိုဗားရှင်းတွင်ပင် ဆက်ရှိနေသောကြောင့်ဖြစ်သည်။ တုံ့ပြန်မှုတွင် ဖြေကြားပေးခဲ့သော ဗားရှင်းကို `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

နောက်ဆုံးတွင် pipeline လုပ်ဆောင်သည့်နည်းအတိုင်း smoke test case များကို ပြန်လည်စမ်းသပ်ပါ ([သင်ခန်းစာ၏ အဆင့် ၂](README.md#step-2-replay-the-smoke-cases))။ ၎င်းတို့သည် ဗားရှင်းမပေးပို့သောကြောင့် သင့် client များအသုံးပြုသည့် route ကို စမ်းသပ်ခြင်းဖြစ်သည်။

## ၃။ မကောင်းသောဗားရှင်းကို ဘယ်သူတွေ ဆက်လက်အသုံးပြုနေသည်ကို နားလည်ပါ

- **တောင်းဆိုမှုအသစ်များ** သည် endpoint ကို လိုက်နာသောကြောင့် update အောင်မြင်သည်နှင့် ကောင်းမွန်သောဗားရှင်းသို့ ရောက်ရှိသည်။
- **ဗားရှင်းတစ်ခုတွင် pin လုပ်ထားသော session များ** ထိုဗားရှင်းတွင် ဆက်လက်လည်ပတ်နေသည်။ idle timeout ပြည့်ပြီးနောက် (ပုံမှန်အားဖြင့် ၁၅ မိနစ်) တွင် ထို session သည် endpoint ၏ ဗားရှင်းတွင် ပြန်လည်စတင်သည်။

## ၄။ အပြီးတိုင် ပြင်ဆင်ပါ

ပြန်လည် pin လုပ်ခြင်းသည် ယာယီဖြေရှင်းချက်သာ ဖြစ်သည်။ အကြောင်းရင်းကို သိရှိပြီးပါက pipeline မှတစ်ဆင့် ပြင်ဆင်ချက်ကို ထုတ်ပို့ပါ-

1. ပြောင်းလဲမှုကို `main`တွင် ပြန်ပြောင်းပါ သို့မဟုတ် ပြင်ဆင်ပါ။ ထို့နောက် pipeline သည် **ဗားရှင်းအသစ်** တစ်ခုကို deploy လုပ်ကာ production ကို လက်ရှိ live ဖြစ်နေသည့် ဗားရှင်းသို့ pin လုပ်ပြီး candidate ကို smoke test လုပ်ကာ အတည်ပြုချက်ရပြီးနောက် promote လုပ်သည်။
2. ပိုဟောင်းသော commit တစ်ခု၏ workflow run ကို ပြန်မလုပ်ပါနှင့်။ `main` တွင် ပိုသစ်သော commit ရှိနေပါက ၎င်း၏ ပထမအဆင့်သည် ရည်ရွယ်ချက်ရှိရှိ ရပ်တန့်သွားမည်ဖြစ်သောကြောင့် run အဟောင်းသည် ပိုသစ်သော release ကို ဘယ်တော့မှ အစားထိုးနိုင်မည်မဟုတ်ပါ။
3. ဗားရှင်းနံပါတ်နှင့် အကြောင်းရင်းကို release record တွင် ရေးမှတ်ပါ (pull request သို့မဟုတ် issue)။ ကိုယ်တိုင်ပြန်လည် pin လုပ်ခြင်းကို git တွင် သိမ်းဆည်းမထားပါ၊ အကြောင်းမှာ pipeline သည် `azure.yaml` runner ၏ မိတ္တူတွင်သာ ပြင်ဆင်သောကြောင့်ဖြစ်သည်။

## မကောင်းသောဗားရှင်းကို ရှင်းလင်းရေးအတွက်သာ ဖျက်ပါ

ဗားရှင်းတစ်ခုကို ဖျက်ခြင်းသည် endpoint က ပေးဆောင်နေသည့်အရာကို မပြောင်းလဲသောကြောင့် rollback မဟုတ်ပါ။ endpoint ကို စိတ်ချရသော ဗားရှင်းသို့ pin လုပ်ပြီး ဗားရှင်းကို မလိုအပ်တော့သည့်အခါ ထိုဗားရှင်းတစ်ခုတည်းကိုသာ ဖျက်ပါ-

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

မပါလျှင် `--version`command သည် agent တစ်ခုလုံးနှင့် ၎င်း၏ ဗားရှင်းအားလုံးကို ဖျက်ပစ်သည်။ `--force` သည် လက်ရှိ session များကို အဆုံးသတ်ပေးပြီး `--no-prompt`.

## ဖြင့် run သောအခါ သဘောတူခွင့်ပြုချက်အဖြစ် လိုအပ်သည်။

| လက္ခဏာ | ဖြစ်နိုင်သော အကြောင်းရင်း | လုပ်ဆောင်ရန် |
| --- | --- | --- |
| `endpoint update` က အပြောင်းအလဲတစ်ခုကို အတည်ပြုရန် တောင်းဆိုသည် | azd က အနှောင့်အယှက်ဖြစ်စေနိုင်သော အပြောင်းအလဲအတွက် သဘောတူခွင့်ပြုချက် တောင်းဆိုသည်။ `--force` သည် အတည်ပြုချက်ကို ကျော်သွားသည်။ | မက်ဆေ့ချ်ကို ဖတ်ပြီးနောက် `--force` ကို ပေးပါ၊ သင်ရည်ရွယ်ထားသော အပြောင်းအလဲဖြစ်ပါက။ |
| `endpoint show` တွင် မကောင်းသောဗားရှင်းကို ဆက်လက်ဖော်ပြနေသည် | rule ကို azd ဖတ်ခဲ့သော `azure.yaml` တွင် မသိမ်းဆည်းရသေးပါ။ | agent folder ထဲတွင် ရှိနေကြောင်းနှင့် service အမည် ကိုက်ညီကြောင်း စစ်ဆေးပြီးနောက် ထပ်မံ update လုပ်ပါ။ |
| တောင်းဆိုမှုများသည် မကောင်းသောဗားရှင်းမှ ဆက်လက်လာနေသည် | ခေါ်ဆိုသူသည် ထိုဗားရှင်းတွင် pin လုပ်ထားသော session ကို အသုံးပြုနေသည်။ | session အသစ်တစ်ခု စတင်ပါ သို့မဟုတ် idle timeout ပြည့်သည်အထိ စောင့်ပါ။ |
| `azd ai agent show` မအောင်မြင်ပါ | သည် `azd deploy` azd environment သို့ ရေးသွင်းသော တန်ဖိုးများကို ဖတ်ရှုပြီး ဤ environment တွင် ယခုထိ တန်ဖိုးတစ်ခုမျှ မရှိသေးပါ။ | ကို အသုံးပြုပါ `azd ai agent endpoint show`။ ၎င်းသည် environment အသစ်တစ်ခုတွင် အလုပ်လုပ်သည်။ |
| pipeline က ဗားရှင်းကို ပြန်မထားပေးခဲ့ပါ | promotion မလုပ်မီတွင် မအောင်မြင်ခဲ့သောကြောင့် production ကို ရွှေ့ထားခြင်းမရှိပါ။ | လုပ်စရာမရှိပါ။ သေချာစေရန် endpoint ကို စစ်ဆေးပါ။ |

## ထပ်မံကြည့်ရှုရန်

- [သင်ခန်းစာ 13- CI//CD ဖြင့် agent များကို ထုတ်ပို့ခြင်း](README.md)
- [Hosted agent များကို စီမံခန့်ခွဲခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Azure Developer CLI ဖြင့် hosted agent များကို production သို့ မြှင့်တင်ခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->