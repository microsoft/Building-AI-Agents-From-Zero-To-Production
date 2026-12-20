# သင်ခန်းစာ ၁၃: CI ဖြင့် အေးဂျင့်များကို ပို့ဆောင်ခြင်း/CD

သင်ခန်းစာ ၄ နှင့် ၅ တွင် Developer Onboarding အေးဂျင့်ကို ကိုယ်တိုင် အသုံးပြုဖြန့်ချိခဲ့သည် `azd deploy`ဖြင့် ဖြစ်သည်။ ပထမဆုံး ဖြန့်ချိမှုအတွက်တော့ အဆင်ပြေသည်။ ဆယ်ကြိမ်မြောက်တွင်တော့ မဖြစ်နိုင်ပါ။ လက်ရှိအသုံးပြုနေသည့် ဗားရှင်းကို ဘယ်သူမှ မမှတ်မိတော့သလို၊ စစ်ဆေးမှုများကိုလည်း ပြန်မလုပ်ကြပါ။ ထို့ကြောင့် prompt ပြောင်းလဲမှုမကောင်းတစ်ခုကို မည်သူမျှ မစစ်ဆေးမီ အသုံးပြုသူများထံ ရောက်သွားနိုင်သည်။

ဤသင်ခန်းစာတွင် အဆိုပါအေးဂျင့်ကို ပိုက်လိုင်းတစ်ခုဖြင့် ဝန်းရံတည်ဆောက်မည်။ Pull request တိုင်းကို အကဲဖြတ်မည်။ Merge တိုင်းကို build လုပ်၊ စမ်းသပ်၊ staging သို့ ဖြန့်ချိ၊ smoke test လုပ်ပြီးနောက် လူတစ်ဦးက အတည်ပြုပြီးမှသာ production သို့ တင်မည်။ ကူးယူအသုံးပြုနိုင်သည့် GitHub Actions workflow နှစ်ခု၊ လက်ပ်တော့တွင် ပြန်လည်စမ်းသပ်နိုင်သည့် smoke-test ဖိုင်တစ်ခု၊ အကဲဖြတ်မှုအသေးစားတစ်ခုနှင့် rollback လုပ်ဆောင်ရန် လမ်းညွှန်တစ်ခုကို ရရှိမည်။

> **အခြေအနေ:** ၂၀၂၆ ဒီဇင်ဘာ ၁၀ ရက်တွင် စစ်ဆေးထားသည်။ `azd ai eval` အမိန့် (extension `azure.ai.evaluations` 1.0.0-beta.2) နှင့် `microsoft/ai-agent-evals` GitHub Action တို့သည် **Beta**, ဖြစ်ပြီး Learn CI/CD လမ်းညွှန်ချက်၏ အချို့အပိုင်းများကို hosted agent များအတွက် **(preview)**. အဖြစ် သတ်မှတ်ထားသည်။ အမိန့်များနှင့် အထွက်ရလဒ်များ ပြောင်းလဲနိုင်သည်။ Learn စာမျက်နှာများကို [ရင်းမြစ်များ](#sources).

> **အတည်ပြုထားသည့်အရာများ:** ရှိ offline စမ်းသပ်မှုများက `tests/test_agent_cicd.py` နှင့် `actionlint` workflow နမူနာနှစ်ခုလုံးကို စစ်ဆေးထားသည်။ Workflow များ လုပ်ဆောင်သည့် အမိန့်များကို azd 1.40.2 နှင့် `azure.ai.agents` 1.3.1. **ကို အသုံးပြု၍ ယာယီ Microsoft Foundry ပရောဂျက်တစ်ခုတွင် ကိုယ်တိုင် ပြန်လည်စမ်းသပ်ထားသည်။ GitHub-hosted workflow ကို မလုပ်ဆောင်ခဲ့သလို `azd pipeline config` ကိုလည်း မလုပ်ဆောင်ခဲ့ပါ.** စာရင်းအပြည့်အစုံကို [အတည်ပြုထားသည့်အရာများ](#what-is-validated).

## သင်ယူရမည့် ရည်မှန်းချက်များ

ဤသင်ခန်းစာပြီးဆုံးသည့်အခါ သင်သည် အောက်ပါတို့ကို လုပ်နိုင်မည်။

- အေးဂျင့်တစ်ခု ပို့ဆောင်ခြင်းသည် သာမန်အက်ပ်တစ်ခု ပို့ဆောင်ခြင်းနှင့် မည်သို့ကွာခြားသည်ကို ရှင်းပြနိုင်မည်။
- စကားဝှက်မလိုသော GitHub မှ Azure သို့ အကောင့်ဝင်မှု (OIDC)ကို စနစ်ထည့်သွင်းပြီး `azd pipeline config` က ဘာတွေ ဖန်တီးပေးသည်ကို အတိအကျ သိရှိမည်။
- အကဲဖြတ်မှု ဖြတ်သန်းနှုန်းကို သတ်မှတ်ချက်အဖြစ်ထားပြီး pull request များကို စစ်ဆေးမည် `azd ai eval`.
- စမ်းသပ်မထားသည့် ဗားရှင်းထံ traffic မပို့ဘဲ staging သို့ ဖြန့်ချိ၊ smoke test လုပ်ပြီး အတည်ပြုချက်ရရှိမှ production သို့ တင်မည်။
- Endpoint ကို သိပြီးသား ကောင်းမွန်သည့် ဗားရှင်းတစ်ခုသို့ ညွှန်ပြ၍ rollback လုပ်မည်။
- ပိုက်လိုင်းကို ကုန်ကျစရိတ်သက်သာစေပြီး fork မှလာသည့် pull request များအတွက် ဘေးကင်းစေကာ supply-chain တိုက်ခိုက်မှုများကို ခံနိုင်ရည်ရှိအောင် ပြုလုပ်မည်။

## ကြိုတင်လိုအပ်ချက်များ

| သင်လိုအပ်သည် | အကြောင်းရင်း |
| --- | --- |
| သင်ခန်းစာ ၄ မှ hosted agent ကို အနည်းဆုံးတစ်ကြိမ် ဖြန့်ချိထားခြင်း | ပိုက်လိုင်းက `lesson-4-agentdeployment/hosted-agent`. |
| [သင်ခန်းစာ ၃](../lesson-3-agent-evals/README.md) (အကဲဖြတ်မှုများ) | ဖြင့် ဖြန့်ချိမည်။ Gate တွင် judge အမှတ်ပေးသည့် evaluator များ၏ အယူအဆကို ပြန်လည်အသုံးပြုထားသည်။ |
| သင် စီမံခန့်ခွဲနိုင်သည့် GitHub repository တစ်ခုနှင့် environment များ | Environment များတွင် အတည်ပြုချက်များနှင့် အဆင့်အလိုက် variable များကို ထည့်သွင်းထားသည်။ GitHub Free အစီအစဉ်တွင် environment များကို public repository များအတွက်သာ ရနိုင်သည်။ |
| Azure Developer CLI (`azd`) 1.40.2 သို့မဟုတ် နောက်ပိုင်း | နမူနာများတွင် 1.40.2 ကို သတ်မှတ်အသုံးပြုထားသည်။ |
| ကို `azure.ai.agents` extension (1.3.1) | ဖြင့် ထည့်သွင်းပါ `azd extension install azure.ai.agents --version 1.3.1`. |
| ကို `azure.ai.evaluations` extension (**Beta**, 1.0.0-beta.2) | ဖြင့် ထည့်သွင်းပါ `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`။ `microsoft.foundry` extension package တွင် ၎င်း မပါဝင်သဖြင့် သီးခြား ထည့်သွင်းပါ။ |
| Python 3.13 | သင်ခန်းစာ ၄ ၏ အေးဂျင့်စမ်းသပ်မှုများကို CI တွင် 3.13 ဖြင့် လုပ်ဆောင်သည်။ |
| GitHub CLI (`gh`) | Variable များကို သတ်မှတ်ပြီး action pin များကို စစ်ဆေးပေးသည်။ |
| `jq` နှင့် `yq` (ရွေးချယ်နိုင်သော) | Workflow အဆင့်များကို သင့်စက်ပေါ်တွင် ပြန်လည်လုပ်ဆောင်ပါ။ နမူနာများသည် GitHub-hosted runner များတွင် ရှိပြီးသား ကော်ပီများကို အသုံးပြုသည်။ |
| Microsoft Entra app registration တစ်ခု ဖန်တီးပြီး Foundry ပရောဂျက်တွင် role များ သတ်မှတ်ရန် ခွင့်ပြုချက် | OIDC အတွက် ပိုက်လိုင်း၏ identity တစ်ခု လိုအပ်သည်။ သင်လုပ်ဆောင်၍မရပါက စီမံခန့်ခွဲသူတစ်ဦးကို မေးမြန်းပါ။ |

နမူနာများသည် model deployment အမည်ကို `MODEL_DEPLOYMENT` variable မှ ဖတ်ယူပြီး သင်တန်းတွင် chat အတွက် `gpt-5.1` နှင့် evaluation judge အတွက် အသုံးပြုသည်။ Model များကို ကြေညာထားသည့် အစီအစဉ်အတိုင်း ရပ်ဆိုင်းသွားတတ်သဖြင့် [model ရပ်ဆိုင်းမည့် အစီအစဉ်](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ကို စစ်ဆေးပြီး လပေါင်းများစွာ လည်ပတ်မည့် ပိုက်လိုင်းအတွက် deployment ကို ရွေးချယ်ပါ။

## အေးဂျင့်ပို့ဆောင်မှုနှင့် အက်ပ်ပို့ဆောင်မှု ကွာခြားချက်

အေးဂျင့်ပိုက်လိုင်းတွင်လည်း အခြားပိုက်လိုင်းများကဲ့သို့ build၊ test၊ deploy၊ release အဆင့်များ ရှိသည်။ ကွာခြားသည်မှာ အဆင့်တစ်ခုစီက အာမခံပေးနိုင်သည့်အရာများ ဖြစ်သည်။

| စဉ်းစားရမည့်အချက် | သာမန်အက်ပ်ပိုက်လိုင်း | အေးဂျင့်ပိုက်လိုင်း |
| --- | --- | --- |
| စမ်းသပ်မှု အောင်မြင်ခြင်း၏ အဓိပ္ပာယ် | ထည့်သွင်းမှုတူလျှင် အထွက်ရလဒ်တူသည်။ တူညီမှုကို စစ်ဆေးသည်။ | တူညီသော prompt ကို အသုံးပြုသော်လည်း အဖြေစာသားသည် အကြိမ်တိုင်း မတူနိုင်သည်။ **Smoke case များတွင်** အေးဂျင့် အသက်ဝင်နေပြီး သတ်မှတ်ထားသည့် နယ်ပယ်အတွင်း ရှိကြောင်း သက်သေပြရန် စာလုံးအကြီးအသေးမခွဲခြားသော အနီးစပ်ဆုံး substring များကို စစ်ဆေးသည်။ **အကဲဖြတ်မှုက** အရည်အသွေးကို အမှတ်ပေးသည်။ Judge model တစ်ခုက dataset ပေါ်ရှိ အဖြေများကို အဆင့်သတ်မှတ်ပြီး gate သည် "အားလုံးအစိမ်း" ဖြစ်ရန်မဟုတ်ဘဲ အောင်မြင်နှုန်းကို သတ်မှတ်သည်။ |
| Commit မလုပ်ဘဲ ပြောင်းလဲနိုင်သည့်အရာများ | ဘာမှနီးပါး မပြောင်းလဲပါ။ မှီခိုမှုများကို သတ်မှတ်ပိတ်ထားသည်။ | Model deployment (ဗားရှင်းများ ရပ်ဆိုင်းသွားခြင်း၊ quota ပြောင်းလဲခြင်း)၊ tool endpoint များနှင့် vector store အကြောင်းအရာများ ပြောင်းလဲနိုင်သည်။ တူညီသော commit ပင် နောက်တစ်ပတ်တွင် မတူညီစွာ အလုပ်လုပ်နိုင်သောကြောင့် အချိန်ဇယားအလိုက်လည်း စစ်ဆေးမှုများကို လုပ်ဆောင်ပါ ([သင်ခန်းစာ ၁၂](../lesson-12-production-monitoring/README.md)). |
| ဖြန့်ချိခြင်းနှင့် release လုပ်ခြင်း | Deploy လုပ်ခြင်းသည် release လုပ်ခြင်းပင် ဖြစ်သည်။ | `azd deploy` အသစ်နှင့် ပြောင်းလဲမရသော အေးဂျင့် **ဗားရှင်းတစ်ခုကို ဖန်တီးပေးသည်**. သတ်မှတ်ဗားရှင်းတစ်ခုကို pin မလုပ်ထားလျှင် အေးဂျင့်၏ endpoint သည် နောက်ဆုံးဗားရှင်းကို ပေးဆောင်သည်။ Release လုပ်ခြင်းသည် routing ပြောင်းလဲမှုဖြစ်သောကြောင့် production ကို ဦးစွာ pin လုပ်ပါ။ |
| Rollback | ယခင် build အဟောင်းကို ပြန်ဖြန့်ချိပါ။ | Endpoint ကို ယခင်ဗားရှင်းတစ်ခုသို့ ညွှန်ပြပါ။ ဖျက်မချင်း ဗားရှင်းများ ဆက်လက်ရှိနေပြီး ဗားရှင်းနံပါတ်များကို ပြန်လည်အသုံးမပြုပါ။ |
| Identity များ | Deployment identity တစ်ခုတည်း။ | ပိုက်လိုင်း identity က deploy လုပ်သည်။ အေးဂျင့်တစ်ခုစီ၏ ကိုယ်ပိုင် identity က run time တွင် model နှင့် tool များကို ခေါ်ယူသည်။ တစ်ခုစီကို လိုအပ်သည့် role များသာ ပေးပါ။ |
| Environment များ | Slot အများအပြားပါဝင်သည့် app တစ်ခုတည်း ဖြစ်လေ့ရှိသည်။ | Learn က environment တစ်ခုစီအတွက် Foundry project တစ်ခုစီ အသုံးပြုရန် အကြံပြုထားသည်။ |
| စမ်းသပ်မှုတစ်ကြိမ်၏ ကုန်ကျစရိတ် | CPU မိနစ်များ။ | Model token များလည်း ပါသည်။ ဤသင်ခန်းစာအတွက် ပြန်လည်စမ်းသပ်မှုတွင် အတန်းငါးတန်းပါ evaluation တစ်ခုက judge token ၁၀,၀၀၀ မှ ၁၂,၀၀၀ ခန့် အသုံးပြုပြီး တစ်မိနစ်ခန့် ကြာခဲ့သည်။ |

## ဤသင်ခန်းစာတွင် ပါဝင်သည့်အရာများ

| လမ်းကြောင်း | အကြောင်းအရာ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push လုပ်ရန် `main`: build နှင့် test လုပ်၊ staging သို့ deploy လုပ်၊ smoke test လုပ်ပြီး အတည်ပြုချက်ရပြီးမှ production သို့ တင်ပါ။ |
| `workflows/evaluate-agent.yml` | Pull request gate: လူတိုင်းအတွက် offline စစ်ဆေးမှုများ၊ တူညီသော repository မှလာသည့် pull request များအတွက် live evaluation။ |
| `smoke-cases.json` | သင်တန်း၏ smoke workflow အသုံးပြုသည့်ပုံစံအတိုင်း ပြန်လည်စမ်းသပ်နိုင်သော smoke case ငါးခု။ |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Evaluation သတ်မှတ်ချက်နှင့် အတန်းငါးတန်းပါ dataset။ |
| `evals/evidence.jq` | Allowlist မှ အထောက်အထား artifact ကို တည်ဆောက်ပေးသဖြင့် အေးဂျင့်အဖြေများသည် run ၏ပြင်ပသို့ ဘယ်တော့မျှ မထွက်သွားပါ။ |
| `rollback.md` | Rollback လုပ်ဆောင်ရန် လမ်းညွှန်။ |

Workflow များသည် `.github/workflows/`ထဲတွင် မဟုတ်ဘဲ ဤဖိုဒါထဲတွင် ရှိသောကြောင့် သင်တန်း repository တွင် ဘယ်တော့မျှ အလုပ်မလုပ်ပါ။ အသုံးပြုရန် သင့်ကိုယ်ပိုင် repository ထဲသို့ ကူးယူပါ ([အဆင့် ၅](#step-5-copy-and-adapt-the-templates)).

## ပိုက်လိုင်းကို အကျဉ်းချုပ်ကြည့်ခြင်း

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| စစ်ဆေးချက် | နေရာ | အောက်ပါအခြေအနေတွင် ပိုက်လိုင်းကို ရပ်တန့်မည် |
| --- | --- | --- |
| Unit test များ | `build-test`, `offline-checks` | အေးဂျင့်စမ်းသပ်မှုတစ်ခုခု မအောင်မြင်ခြင်း သို့မဟုတ် အေးဂျင့်တွင် စမ်းသပ်မှုမရှိခြင်း။ |
| `azd ai agent doctor --local-only` | `build-test` | ပရောဂျက်သတ်မှတ်ချက် သို့မဟုတ် package ပြုလုပ်သည့်ဖိုင်များ ပျက်နေခြင်း။ Azure သို့ အကောင့်ဝင်စရာ မလိုပါ။ |
| Smoke case များ | `deploy-staging`, `promote-production` | ဖြန့်ချိထားသည့် ဗားရှင်းက အဖြေမပေးခြင်း သို့မဟုတ် ၎င်း၏တာဝန်နယ်ပယ်မှ ကျော်လွန်ခြင်း။ |
| Evaluation အောင်မြင်နှုန်း | `live-eval` | အတန်းများ၏ ၈၀ ရာခိုင်နှုန်းထက်နည်း အောင်မြင်ခြင်း။ |
| Environment အတည်ပြုချက် | `evaluation`, `production` | လိုအပ်သော reviewer က အတည်မပြုရသေးခြင်း။ |
| ပေးဆောင်နေသည့်ဗားရှင်းကို စစ်ဆေးခြင်း | `promote-production` | Endpoint က ယခု promote လုပ်ထားသည့် ဗားရှင်းကို မပေးဆောင်ခြင်း။ |

## အဆင့် ၁: သင့်စက်တွင် စစ်ဆေးမှုများ လုပ်ဆောင်ပါ

အလုပ် `build-test` လုပ်ဆောင်သည့်အရာများကို လုပ်ဆောင်ပါ၊ သို့မှသာ ပိုက်လိုင်းအမှားတစ်ခုကြောင့် အံ့အားသင့်ရမည်မဟုတ်ပါ။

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

ထို့နောက် offline project စစ်ဆေးမှုကို လုပ်ဆောင်ပါ။ အကောင့်ဝင်ရန် မလိုပါ။ Foundry project နေရာတွင် ယာယီတန်ဖိုးများကို အသုံးပြုသည်။

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

အနည်းဆုံး စစ်ဆေးချက်တစ်ခု အောင်မြင်ပြီး မည်သည့်စစ်ဆေးချက်မျှ မအောင်မြင်ခြင်းမရှိပါက အမိန့်သည် 0 ဖြင့် ထွက်မည်။ စစ်ဆေးချက်တစ်ခုခု မအောင်မြင်ပါက 1၊ စစ်ဆေးချက်အားလုံးကို ကျော်သွားပါက 2 ဖြင့် ထွက်မည်။ `azd env new` သည် environment အသစ်ကို မူရင်းအဖြစ် သတ်မှတ်ပေးသောကြောင့် ပြီးဆုံးသည့်အခါ `.azure/offline` ဖိုဒါကို ဖျက်ပြီး `azd env select <your-environment>` ကို လုပ်ဆောင်ကာ သင့်မူရင်း environment သို့ ပြန်သွားပါ။

## အဆင့် ၂: Smoke case များကို ပြန်လည်စမ်းသပ်ပါ

`smoke-cases.json` သည် သင်တန်း၏ smoke workflow အသုံးပြုသည့်ဖိုင်နှင့် ပုံစံတူသည်။ Case တစ်ခုစီသည် prompt တစ်ခုကို အေးဂျင့်၏ Responses endpoint သို့ ပို့ပြီး အဖြေကို စစ်ဆေးသည်။

| စစ်ဆေးမှု | အဓိပ္ပာယ် |
| --- | --- |
| `status` | HTTP အခြေအနေကုဒ်သည် ကိုက်ညီရမည်။ |
| `contains_any` | စကားလုံးများထဲမှ အနည်းဆုံးတစ်လုံး ပါဝင်ရမည်။ |
| `contains_all` | စကားလုံးအားလုံး ပါဝင်ရမည်။ |
| `contains_none` | စကားလုံးတစ်လုံးမျှ မပါဝင်ရ။ |

စာလုံးအကြီးအသေးကို မခွဲခြားဘဲ ကိုက်ညီမှုရှာသဖြင့် အေးဂျင့်က အဖြေကို စကားလုံးပြောင်းပြောခြင်းကို လက်ခံနိုင်သည်။ `save_response_id_as` နှင့် `use_previous_response_id` နှစ်ကြိမ် အပြန်အလှန်ပြောဆိုမှုကို ချိတ်ဆက်ပေးပြီး၊ ဤနည်းဖြင့် `threading-turn-2` အေးဂျင့်က သင်ပြောခဲ့သည်ကို မှတ်မိကြောင်း စစ်ဆေးသည်။

Smoke case များကို နည်းနည်းသာ ထားပြီး ကုန်ကျစရိတ်သက်သာအောင် လုပ်ပါ။ ၎င်းတို့သည် အေးဂျင့် အသက်ဝင်နေပြီး သတ်မှတ်ထားသည့် နယ်ပယ်အတွင်း ရှိကြောင်း သက်သေပြသည်။ အရည်အသွေးကို evaluation က အကဲဖြတ်သည်။

ပိုက်လိုင်းသည် ဤ case များကို `JFolberth/ai-smoketest` action ဖြင့် လုပ်ဆောင်သည်။ တူညီသော commit ကို pin လုပ်ထားသည့် runner script ကို သင့်လက်ပ်တော့မှလည်း လုပ်ဆောင်နိုင်သည်။ ဦးစွာ အေးဂျင့်ကို deploy လုပ်ပြီး ဖန်တီးထားသည့် ဗားရှင်းကို ဖတ်ပါ။

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

အဆိုပါ `show` အထွက်တွင် ID များ ပါဝင်သဖြင့် လိုအပ်သည့် field များကိုသာ ဖတ်ပါ။ `name`, `version` နှင့် `status`.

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

ကို `--agent-version 1` အစီရင်ခံထားသော ဗားရှင်းဖြင့် အစားထိုးပါ။ `show` ကို မထည့်ပါက endpoint က ပေးဆောင်နေသည့် ဗားရှင်းကို စမ်းသပ်မည်။ `FOUNDRY_PROJECT_ENDPOINT` ကို `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`ဟု သတ်မှတ်ပါ။ `smoke-tests.py` ပြီးသည့်အခါ ဖျက်ပါ။ ၎င်းသည် ဒေါင်းလုဒ်လုပ်ထားသည့် ကော်ပီသာဖြစ်ပြီး သင်ခန်းစာ၏ အစိတ်အပိုင်းမဟုတ်ပါ။

## အဆင့် ၃: GitHub ကို လျှို့ဝှက်ချက်မပါဘဲ Azure သို့ အကောင့်ဝင်ခွင့်ပြုပါ

OpenID Connect (OIDC) သည် workflow တစ်ခုကို သက်တမ်းတို GitHub token တစ်ခုအား Azure token တစ်ခုနှင့် လဲလှယ်ခွင့်ပြုသည်။ စကားဝှက်ကို သိမ်းဆည်းစရာမလိုပါ။ Azure က **federated credential** ကို ယုံကြည်ပြီး၊ ဤ repository မှ ဤ subject ပါသော token များသည် ဤ app အဖြစ် လုပ်ဆောင်နိုင်သည်ဟု ဆိုသည်။ `azure/login` action က token များကို အပြန်အလှန်လဲလှယ်ပေးသည်။ `azd config set auth.useAzCliAuth true` ထို့နောက် azd ကို ထို Azure CLI session ကို ပြန်သုံးစေသည်။

Identity ကို ဖန်တီးရန် နည်းလမ်းနှစ်မျိုး ရှိသည်။

| | `azd pipeline config` | ကိုယ်တိုင် (portal မှတစ်ဆင့် သို့မဟုတ် `az`) |
| --- | --- | --- |
| ကြိုးစားအားထုတ်မှု | အပြန်အလှန်လုပ်ဆောင်ရသည့် အမိန့်တစ်ခုတည်း။ | အဆင့်များ ပိုများသည်။ |
| Role များ | ပုံမှန်အားဖြင့် Contributor နှင့် User Access Administrator ကို ပေးသည်။ `--principal-role` က role များကို ပြောင်းလဲပေးသည်။ | Learn တွင် ဖော်ပြထားသည့် role များကို သင်ပေးရမည်။ **Foundry User** နှင့် **Contributor** တို့ကို Foundry project တွင် ပေးပါ။ |
| Federated credential များ | Branch နှင့် pull request subject များသာ။ | အသုံးပြုသည့် subject တစ်ခုစီအတွက် တစ်ခုစီ၊ environment များအပါအဝင်။ |
| Variable များ | Repository variable များကို ရေးထည့်ပေးသည်။ | သင်ကိုယ်တိုင် ရေးထည့်ရသည်။ |
| သင့်တော်သည့်အရာ | Sandbox subscription တွင် သင်ယူခြင်း။ | မျှဝေသုံးစွဲသည့်နှင့် production subscription များ။ |

### ဘာကို `azd pipeline config` လုပ်သလဲ

`azd pipeline config` သည် အပြန်အလှန်လုပ်ဆောင်ရန် လိုအပ်သည်။ CI တွင် azd က ကိုယ်တိုင် prompt မပြသည့် mode ကို ဖွင့်ထားသော်လည်း ၎င်းကို `--no-prompt`ဖြင့် လုပ်ဆောင်၍မရပါ။ သင့် tenant ကို ပြောင်းလဲစေသောကြောင့် ဤသင်ခန်းစာတွင် ၎င်းကို **မ** လုပ်ဆောင်ခဲ့ပါ။ အောက်ပါဖော်ပြချက်သည် အမိန့်၏ help နှင့် azd 1.40.2 source မှ ရယူထားသည်။

```bash
azd pipeline config
```

အမိန့်သည်

1. Microsoft Entra app registration နှင့် service principal တစ်ခုကို ဖန်တီးပေးသည် သို့မဟုတ် ပြန်လည်အသုံးပြုသည် (`--principal-id`, `--principal-name`)။
2. ၎င်းထံ role များ သတ်မှတ်ပေးသည်။ ပုံမှန်အားဖြင့် သင့် subscription တွင် Contributor နှင့် User Access Administrator ကို သတ်မှတ်ပေးသည်။ ၎င်းသည် deployment ပိုက်လိုင်းတစ်ခု လိုအပ်သည်ထက် များစွာပိုသည်။
3. အောက်ပါ issuer ပါသော federated credential များကို ထည့်ပေးသည် `https://token.actions.githubusercontent.com` နှင့် audience `api://AzureADTokenExchange`။ Subject များမှာ `repo:<owner>/<repo>:pull_request`၊ သင့်လက်ရှိ branch နှင့် `main`.
4. Repository **variable များကို**, secret များအဖြစ်မဟုတ်ဘဲ သတ်မှတ်ပေးသည်။ `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` နှင့် `AZURE_CLIENT_ID`။ ဤ ID များသည် credential များ မဟုတ်ပါ။ Secret များကို `pipeline.secrets` ရှိ `azure.yaml`.
5. မှသာ ရယူပါ။ Starter `.github/workflows/azure-dev.yml` တစ်ခုကို ထည့်ပေးပြီး `id-token: write`သင့် repository တွင် မရှိသေးပါက၊ ၎င်းကို pin လုပ်မထားသလို အပေါ်ဆုံးအဆင့်တွင် ရှိသည့်အတွက် ဤသင်ခန်းစာ၏ နမူနာများကိုသာ အသုံးပြုပါ။

၎င်းသည် **မ** GitHub ပတ်ဝန်းကျင်များအတွက် federated credentials များကို ဖန်တီးပေးပါ။ ယခင် azd ကို အသုံးပြုခဲ့ပြီး သင့် Bicep သို့မဟုတ် Terraform parameters များတွင် quotation marks၊ backslashes သို့မဟုတ် newlines များ ပါဝင်ပါက၊ ထိုတန်ဖိုးများကို သိမ်းဆည်းပုံ ပြောင်းလဲထားသည့် release ဖြစ်သောကြောင့် azd 1.40.2 သို့ အဆင့်မြှင့်ပြီးနောက် ၎င်းကို ထပ်မံလုပ်ဆောင်ပါ (release notes ကို [Sources](#sources)).

အသုံးမပြုပါနှင့် `--auth-type client-credentials` ဤ pipeline အတွက်။ ၎င်းသည် သက်တမ်းရှည်သော secret တစ်ခုကို ဖန်တီးပေးပြီး၊ OIDC က ရှောင်ရှားပေးသည့်အရာမှာ အတိအကျ ထိုအရာပင်ဖြစ်သည်။

### ပတ်ဝန်းကျင် credentials များကို ထည့်ပါ

ကြေညာထားသော job တစ်ခု `environment:` သည် OIDC subject ကို ရရှိသည် `repo:<owner>/<repo>:environment:<name>`။ Templates များရှိ ပတ်ဝန်းကျင်သုံးခုစီအတွက် ကိုယ်ပိုင် federated credential တစ်ခုစီ လိုအပ်သည်-

| Job | ပတ်ဝန်းကျင် | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

၎င်းကို `credential-production.json`အဖြစ် သိမ်းပါ၊ ထို့နောက် ကိုယ်ပိုင်အမည်နှင့် subject တစ်ခုစီဖြင့် ကျန်နှစ်ခုအတွက် ထပ်လုပ်ပါ။ သင်ခန်းစာအတွက် ဤအဆင့်ကို မလုပ်ဆောင်ခဲ့ပါ-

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

ထို့နောက် Learn တွင် code deployment အတွက် ဖော်ပြထားသော roles များကို identity အား ပေးပါ၊ **Foundry User** နှင့် **Contributor**, တို့ကို ဦးတည်ရာ Foundry project တွင် သတ်မှတ်ပါ။ သတ်မှတ်မှုအတိုင်းအတာကို subscription မဟုတ်ဘဲ project အထိသာ ကန့်သတ်ပါ။ Container deployment များအတွက် Azure Container Registry roles များ ထပ်လိုအပ်သည်။ Production အတွက် သီးခြား Foundry project တစ်ခု၊ အကောင်းဆုံးအားဖြင့် သီးခြား identity တစ်ခုပါ အသုံးပြုပါ။

## အဆင့် ၄- ပတ်ဝန်းကျင်များနှင့် variables များ ဖန်တီးပါ

ပတ်ဝန်းကျင်များကို **Settings** > **Environments**:

| ပတ်ဝန်းကျင် | အသုံးပြုသည့်နေရာ | ကာကွယ်မှု |
| --- | --- | --- |
| `evaluation` | pull request ၏ live evaluation | လိုအပ်သော reviewers များ။ တူညီသော repository မှ pull request တစ်ခုက workflow ဖိုင်ကို ပြင်ဆင်နိုင်သဖြင့်၊ ဤအတည်ပြုချက်သည် ပြန်လည်မစစ်ဆေးရသေးသော code ကို Azure သို့ မရောက်စေသည့် ထိန်းချုပ်မှုဖြစ်သည်။ |
| `staging` | staging သို့ deploy လုပ်ပါ | Deployment branches: `main` သာ။ |
| `production` | production သို့ မြှင့်တင်ပါ | လိုအပ်သော reviewers များ (ခြောက်ဦးအထိ), **ကိုယ်တိုင်ပြန်လည်သုံးသပ်ခြင်းကို တားဆီးပါ**, deployment branches: `main` သာ။ |

Job တစ်ခု၏ `environment:` က မည်သည့်ပတ်ဝန်းကျင်၏ variables နှင့် secrets များကို ဖတ်ရှုမည်ကို ဆုံးဖြတ်ပြီး၊ ပတ်ဝန်းကျင် secrets များကို ၎င်းတို့၏ အတည်ပြုချက်များ ပြီးမှသာ job ထံ ရောက်ရှိစေသည်။ ထို့ကြောင့် templates များသည် Foundry တန်ဖိုးများကို ပတ်ဝန်းကျင်တစ်ခုစီမှ ဖတ်ရှုသည်။ ခြွင်းချက်တစ်ခုမှာ `AGENT_EVAL_ENABLED`ဖြစ်သည်- `live-eval` job ၏ `if:` သည် ၎င်း၏ပတ်ဝန်းကျင်ကို မသိရသေးမီ အကဲဖြတ်သည့်အတွက်၊ ထို switch ကို **repository** variable အဖြစ် သတ်မှတ်ရမည်။

ဤ variables များကို **ပတ်ဝန်းကျင်** တစ်ခုစီသို့ ထိုပတ်ဝန်းကျင်၏ ကိုယ်ပိုင်တန်ဖိုးများဖြင့် ထည့်ပါ။ `gh variable set` သို့မဟုတ် settings စာမျက်နှာကို အသုံးပြုပါ-

| အမည် | တန်ဖိုး |
| --- | --- |
| `AZURE_CLIENT_ID` | App registration ၏ application (client) id။ |
| `AZURE_TENANT_ID` | သင့် Entra tenant id။ |
| `AZURE_SUBSCRIPTION_ID` | Foundry project ရှိသော subscription။ |
| `AZURE_LOCATION` | Project ၏ region၊ ဥပမာ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Project ၏ Azure resource id၊ `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ထို project ရှိ model deployment အမည်၊ ဥပမာ `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 agent က ရှာဖွေသည့် vector store။ |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

ထို့နောက် live evaluation ကို ဖွင့်ပါ။ ဤ repository variable ကို သတ်မှတ်မထားမချင်း ၎င်းကို ပိတ်ထားသည်-

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets လား၊ variables လား။

| တန်ဖိုး | သိမ်းဆည်းရန် | အကြောင်းရင်း |
| --- | --- | --- |
| Client၊ tenant နှင့် subscription ids များ | Variable (သင့်အဖွဲ့အစည်းက နှစ်သက်ပါက environment secret အဖြစ်လည်း သိမ်းဆည်းနိုင်သည်) | ၎င်းတို့သည် identity ကို ခွဲခြားသတ်မှတ်ပေးသည်။ ၎င်းတို့သည် credentials မဟုတ်ပါ- federated credential ၏ subject က မည်သူ sign in လုပ်နိုင်သည်ကို ဆုံးဖြတ်သည်။ Templates များက `secrets.X || vars.X`ကို ဖတ်ရှုသောကြောင့် နှစ်မျိုးလုံး အဆင်ပြေသည်။ |
| Foundry endpoint၊ project id၊ model name | Variable | ဖွဲ့စည်းပုံသတ်မှတ်ချက်။ |
| စကားဝှက်များ၊ keys၊ client secrets | မည်သည့်နေရာတွင်မျှ မဟုတ်ပါ။ | OIDC က ၎င်းတို့ကို မလိုအပ်စေသည်။ တစ်ခုခု ထည့်ပါက environment secret အဖြစ် သိမ်းဆည်းပြီး မည်သည့်အခါမျှ မထုတ်ပြပါနှင့်။ |

## အဆင့် ၅- Templates များကို ကူးယူပြီး လိုအပ်သလို ပြင်ဆင်ပါ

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

Push မလုပ်မီ ဤအရာများကို ပြောင်းပါ-

| နေရာ | အကြောင်းအရာ |
| --- | --- |
| `env:` ဖိုင်တစ်ခုစီ၏ အပေါ်ပိုင်းတွင် | `AGENT_DIR`, `SERVICE` (service အမည်ကို `azure.yaml`), `SMOKE_CASES`နှင့် pin လုပ်ထားသော versions များ။ |
| `paths:` စစ်ထုတ်မှုများ | စစ်ထုတ်မှုများက `env`ကို ဖတ်မရသောကြောင့် literal paths များကိုလည်း ပြောင်းပါ။ |
| `PASS_RATE`, `MAX_ROWS` | gate threshold နှင့် `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ရှိ dataset အရွယ်အစားကန့်သတ်ချက်၊ သင့်ကိုယ်ပိုင် dataset ကို အသုံးပြုပါ။ |

Templates များရှိ action တစ်ခုစီကို အပြည့်အစုံ commit SHA ဖြင့် pin လုပ်ထားပြီး၊ အဆုံးတွင် comment အဖြစ် version ပါရှိသည်။ Pin တစ်ခုစီကို ကိုယ်တိုင်စစ်ဆေးပါ။ ဤ command သည် tag က ညွှန်းထားသော commit ကို ဖော်ပြပေးသည်-

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

အတွက် `actions/checkout` တွင် `v7.0.1` ၎င်းသည် `3d3c42e5aac5ba805825da76410c181273ba90b1`ကို ဖော်ပြပြီး၊ ၎င်းသည် templates များထဲရှိ တန်ဖိုးဖြစ်သည်။

## Deploy workflow အလုပ်လုပ်ပုံ

`deploy-hosted-agent.yml` သည် push လုပ်သည့်အခါ `main` agent၊ smoke cases သို့မဟုတ် workflow ကို ပြောင်းလဲသောအခါနှင့် လိုအပ်သလို စတင်လုပ်ဆောင်သည်။ ထိပ်ဆုံးအဆင့်ရှိ `permissions` များသည် ဗလာဖြစ်သည်။ Job တစ်ခုစီသည် လိုအပ်သည့်အရာများကိုသာ တောင်းခံပြီး၊ deploy jobs နှစ်ခုသာ `id-token: write`.

### တည်ဆောက်ခြင်းနှင့် စမ်းသပ်ခြင်း

`build-test` သည် Azure အသုံးပြုခွင့်မရှိပါ။ ၎င်းသည် agent ၏ dependencies များကို ထည့်သွင်းကာ unit tests များကို လုပ်ဆောင်သည် (test မရှိသည့်အခါတွင်လည်း မအောင်မြင်စေသည်၊ အကြောင်းမှာ tests မရှိသော pipeline သည် မည်သည့်အရာကိုမျှ မတားဆီးနိုင်သောကြောင့်ဖြစ်သည်)ကို စစ်ဆေးအတည်ပြုပြီး `smoke-cases.json` ဖြင့် `jq`ကို လုပ်ဆောင်ကာ `azd ai agent doctor --local-only` နေရာယူတန်ဖိုးများဖြင့် လုပ်ဆောင်သည်။

### staging သို့ deploy လုပ်ခြင်း

`deploy-staging` သည် `staging` ပတ်ဝန်းကျင်တွင် တစ်ကြိမ်လျှင် တစ်ခုသာ လုပ်ဆောင်သည် (`cancel-in-progress: false`၊ ထို့ကြောင့် deployment တစ်ခုကို အလယ်တွင် ဖြတ်တောက်မည့်အစား ပိုသစ်သော run တစ်ခုက စောင့်ဆိုင်းသည်)။ ၎င်းသည် OIDC ဖြင့် sign in လုပ်ပြီးနောက်-

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` သည် runner အသစ်တစ်ခုတွင် လုပ်ဆောင်သောကြောင့် workflow က agent ၏ `azure.yaml` လိုအပ်သည့် တန်ဖိုးအားလုံးကို သတ်မှတ်ပေးသည်- tenant၊ project endpoint နှင့် id၊ model deployment၊ vector store တို့ဖြစ်သည်။ Workflow သည် `show` output ကို `$RUNNER_TEMP` အောက်ရှိ ဖိုင်တစ်ခုသို့ ရေးသားပြီး version နှင့် status ကိုသာ ဖော်ပြသည်။ Status သည် `active`ဖြစ်ရမည်။ ထို့နောက် smoke cases များကို အတိအကျ ထို version အပေါ်တွင် လုပ်ဆောင်သည်။

Deploy မလုပ်မီ workflow သည် `azure.yaml` ကို agent ၏ `.agentignore`ထဲတွင် စာရင်းသွင်းထားကြောင်း သေချာစေသည်။ azd သည် packages `azure.yaml` ကို ဖယ်ထုတ်မထားလျှင် code နှင့်အတူ ထည့်သွင်းပြီး၊ production job က runner ၏ workspace ရှိ `azure.yaml` ကို ပြင်ဆင်သည်။ ဖယ်ထုတ်မထားပါက routing ပြောင်းလဲမှုကြောင့် package ပြောင်းလဲပြီး version အသစ်တစ်ခု ဖန်တီးသွားမည်။

### production သို့ မြှင့်တင်ခြင်း

`promote-production` သည် reviewer တစ်ဦး၏ အတည်ပြုချက်ကို စောင့်သည်။ Reviewer တစ်ဦးသည် push လုပ်ပြီးနောက် နာရီများစွာကြာမှ အတည်ပြုနိုင်သဖြင့် job တွင် ကာကွယ်စစ်ဆေးမှုတစ်ခု ပါရှိသည်- `main` သည် ဤ run က တည်ဆောက်ခဲ့သော commit ထက် ပိုသစ်သော commit ရှိပါက ၎င်းရပ်တန့်သွားသည်။ ပိုသစ်သော run ကို အတည်ပြုပါ။ ထို့နောက်-

1. **လက်ရှိ production က ဝန်ဆောင်မှုပေးနေသော version ကို ရှာပါ.** runner အသစ်တွင် agent အတွက် azd state မရှိသဖြင့် job သည် endpoint က မည်သည့် version ကို ဝန်ဆောင်မှုပေးနေသည်ကို Foundry REST API ကို မေးမြန်းသည်။ 404 ဖြစ်ပါက ဤသည် ပထမဆုံး release ဖြစ်သည်။
2. **production ကို ထို version တွင် pin လုပ်ပါ.** version selector တစ်ခုက အခြားသတ်မှတ်ချက်မပေးပါက endpoint သည် နောက်ဆုံးပေါ် version ကို အသုံးပြုပြီး၊ `azd deploy` သည် selector ကို `azure.yaml`တွင် သတ်မှတ်ပေးသည်။ ထို့ကြောင့် job သည် လက်ရှိ version အတွက် 100 ရာခိုင်နှုန်း rule တစ်ခုကို `azure.yaml`ထဲသို့ ရေးပြီး၊ ထို့နောက် `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ကို လုပ်ဆောင်ကာ ရလဒ်ကို `azd ai agent endpoint show "$SERVICE" -o json`ဖြင့် စစ်ဆေးသည်။ Version အသစ် မဖန်တီးပါ။
3. **Candidate ကို deploy လုပ်ပါ.** `azd deploy --no-prompt` က version အသစ်ကို ဖန်တီးသည်။ Production က pin လုပ်ထားသော version ကို ဆက်လက်ဝန်ဆောင်မှုပေးသည်။
4. **Candidate ကို smoke test လုပ်ပါ** version pin လုပ်ထားသော session တစ်ခုမှတစ်ဆင့်။ Pinned session သည် ၎င်း၏ compute လုပ်ဆောင်နေစဉ် candidate ပေါ်တွင် ဆက်ရှိနေသည်။ Idle timeout ပြီးနောက် (မူလသတ်မှတ်ချက်အရ ၁၅ မိနစ်) ၎င်းသည် endpoint ၏ version ပေါ်တွင် ပြန်လည်လုပ်ဆောင်သည်။
5. **မြှင့်တင်ပါ.** Candidate အတွက် 100 ရာခိုင်နှုန်း rule တစ်ခုရေးပြီး `endpoint update` ကို ထပ်လုပ်ဆောင်ပါ။
6. **အတည်ပြုပါ.** Session မပါသော request အသစ်တစ်ခုသည် မြှင့်တင်ထားသော version မှ ပြန်လာရမည်။ Response က ၎င်းကို `agent_reference.version`.
7. **Client များ မြင်တွေ့သည့်အတိုင်း ထပ်မံ smoke test လုပ်ပါ**, version မပါဘဲ။
8. **မအောင်မြင်ပါက ပြန်လည်ပြင်ဆင်ပါ.** မြှင့်တင်ပြီးနောက် အဆင့်တစ်ခုခု မအောင်မြင်ပါက job သည် ယခင် version ကို ပြန်လည် pin လုပ်သည်။ Candidate ကို ဘယ်သောအခါမျှ မဖျက်ပါ။ [rollback.md](rollback.md).

အသေးစိတ်အချက်သုံးခုသည် အရေးကြီးပြီး၊ ဤသင်ခန်းစာအတွက် replay တွင် ၎င်းတို့တစ်ခုစီကို တွေ့ရှိခဲ့သည်-

- Selector သည် literal တန်ဖိုးဖြစ်သည်။ azd သည် `${VAR}` အတွင်းရှိ `agentEndpoint`ကို ချဲ့ထွင်မပေးသောကြောင့် job သည် runner ၏ workspace ရှိ ဖိုင်ကို ပြင်ဆင်သည်။ ထိုပြင်ဆင်မှုကို commit မလုပ်ပါ။
- Selector သည် 100 ရာခိုင်နှုန်းရှိ rule တစ်ခုတည်းကိုသာ လက်ခံသည်။ Rule နှစ်ခုခွဲခြားသည့်ပုံစံကို HTTP 400 ဖြင့် ပယ်ချခဲ့သဖြင့် templates များက traffic အားလုံးကို version တစ်ခုတည်းသို့ ပို့သည်။
- ပထမ release ကို gate လုပ်၍မရပါ။ Pin လုပ်ရန် version မရှိသဖြင့် မူလ selector သည် နောက်ဆုံးပေါ် version ကို ဝန်ဆောင်မှုပေးသည်။ သို့သော် အတည်ပြုချက်နှင့် staging smoke test တို့က ၎င်းကို ဆက်လက်ကာကွယ်ပေးသည်။

## အဆင့် ၆- Pull request များကို evaluation ဖြင့် gate လုပ်ပါ

`evaluate-agent.yml` တွင် jobs နှစ်ခုရှိသည်။

**`offline-checks`** သည် forks အပါအဝင် pull request တိုင်းအတွက် လုပ်ဆောင်သည်။ ၎င်းသည် agent ၏ tests များကို လုပ်ဆောင်ပြီး၊ smoke cases များကို စစ်ဆေးအတည်ပြုကာ၊ evaluation definition တွင် agent target တစ်ခုနှင့် evaluator အနည်းဆုံးတစ်ခု ပါရှိကြောင်း စစ်ဆေးသည်။ Dataset ဗလာဖြစ်ပါက၊ `query`မပါသော row တစ်ခုခုရှိပါက သို့မဟုတ် `MAX_ROWS` row ထက်ပိုပါက မအောင်မြင်စေသည်။ Token များကို မသုံးစွဲပါ။

**`live-eval`** သည် အောက်ပါအချက်များအားလုံး မှန်ကန်မှသာ လုပ်ဆောင်သည်- repository variable `AGENT_EVAL_ENABLED` သည် `true`ဖြစ်ရမည်၊ pull request သည် တူညီသော repository မှလာရမည်၊ draft မဖြစ်ရ၊ author သည် Dependabot မဖြစ်ရပါ။ Fork နှင့် Dependabot pull request များသည် secrets မရသလို OIDC token လည်း မရသောကြောင့် ၎င်းထံ ဘယ်သောအခါမျှ မရောက်ပါ။ Job သည်-

1. pull request ၏ code ကို **ယာယီ agent** အဖြစ် `<agent>-pr<number>-<run id>`ဟု အမည်ပေးကာ၊ runner ၏ မိတ္တူရှိ `azure.yaml`တွင် service အမည်အသစ်တစ်ခု ပေးခြင်းဖြင့် deploy လုပ်သည်။ Pull request တစ်ခုစီသည် ကိုယ်ပိုင် code ကို စမ်းသပ်ပြီး အမှန်တကယ် agent ကို ဘယ်သောအခါမျှ မထိခိုက်စေပါ။
2. ယာယီ agent ကို smoke test လုပ်သည်။ စရိတ်နည်းသော request ငါးခုက evaluation က judge tokens များကို မသုံးစွဲမီ deployment အလုပ်လုပ်ကြောင်း သက်သေပြသည်။
3. Run အတွက် သီးသန့်အမည်တစ်ခုဖြင့် evaluation ကို မှတ်ပုံတင်ကာ စတင်ပြီး စောင့်ဆိုင်းသည်-

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. တည်ဆောက်သည် **သက်သေ** artifact တစ်ခုကို `evals/evidence.jq`ဖြင့် ဖန်တီးကာ၊ job တွင် အကျဉ်းချုပ်ဇယားတစ်ခု ရေးသားပြီး gate မအောင်မြင်ပါက check ကို မအောင်မြင်စေသည်။
5. မအောင်မြင်ခြင်း သို့မဟုတ် ပယ်ဖျက်ခြင်းဖြစ်သော်လည်း အမြဲတမ်း evaluation နှင့် ယာယီ agent ကို ဖျက်ပစ်သည်-

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### အောင်မြင်နှုန်း အလုပ်လုပ်ပုံ

`--fail-on "pass-rate=0.8"` အောင်မြင်ခဲ့သော rows အရေအတွက်ကို rows စုစုပေါင်းဖြင့် စားသည်။ မအောင်မြင်သော၊ error ဖြစ်သော၊ ကျော်သွားသော rows အားလုံးသည် run ၏ရလဒ်ကို ထိခိုက်စေသောကြောင့် row တစ်ခု ပျက်စီးခြင်းသည် အဖြေတစ်ခု မှားခြင်းနှင့် တူညီစွာ ကုန်ကျသည်။

အတွင်းရှိ definition သည် `evals/azure.eval.yaml` ပါရှိသည့် built-in `builtin.relevance` evaluator ကို အသုံးပြုပြီး အဖြေတစ်ခုစီကို 1 မှ 5 အထိ အမှတ်ပေးသည်။ အဖြေသည် evaluator ၏ သတ်မှတ် threshold နှင့် ကိုက်ညီပါက row အောင်မြင်သည်။ သင် `initializationParameters.threshold`ကို မသတ်မှတ်ထားပါက threshold သည် 3 ဖြစ်သည်။ Replay တွင် evaluator တစ်ခုချင်းစီအတွက် threshold ကို လေးစားလိုက်နာကြောင်း အတည်ပြုနိုင်ခဲ့သည်။ Judge model ကို `MODEL_DEPLOYMENT`မှ ရယူသောကြောင့် run အတွက် အခြား deployment မလိုအပ်ပါ။

Replay တွင် အသေးစိတ်အချက်နှစ်ခုကြောင့် အချိန်ကုန်ခဲ့သည်-

- **Response ကို `{{sample.output_text}}`.** သို့ map လုပ်ပါ `sample.output_items`ဖြစ်စေသည်။ Agent က hosted MCP tool ကို ခေါ်သည့် row များတွင် ၎င်းသည် error ဖြစ်စေသည်။ Error ဖြစ်သော rows များသည် အောင်မြင်နှုန်းကို ထိခိုက်စေသည်။
- **ပထမ run အတွက် id မဟုတ်ဘဲ evaluation အမည်ကို အသုံးပြုပါ.** `azd ai eval run start` သည် `--eval <name>` နှင့် `--path`လိုအပ်သည်။ Runner အသစ်၏ `create` သည် evaluation group အသစ်တစ်ခုကို အမြဲဖန်တီးသောကြောင့် run တစ်ခုစီတွင် ကိုယ်ပိုင်အမည်ရှိပြီး ၎င်းကို ဖျက်ပစ်သည်။

### Exit codes

Learn အရ command သည် အရည်အသွေးချို့ယွင်းမှုနှင့် လုပ်ငန်းဆောင်ရွက်မှု မအောင်မြင်မှုတို့အတွက် 1 ဖြင့် ထွက်သည်။ Replay တွင် azd 1.40.2 နှင့် `azure.ai.evaluations` 1.0.0-beta.2 သည် အရည်အသွေးချို့ယွင်းမှုအတွက် **2** ဖြင့်၊ လုပ်ငန်းဆောင်ရွက်မှုဆိုင်ရာ error အတွက် **1** ဖြင့် ထွက်ခဲ့သည်။ Workflow သည် သုညမဟုတ်သော exit code မည်သည့်တန်ဖိုးကိုမဆို မအောင်မြင်မှုအဖြစ် သတ်မှတ်သောကြောင့် ကွာခြားချက်ကို အားမကိုးပါ။ သင့်ကိုယ်ပိုင် scripts များလည်း ထိုနည်းတူ လုပ်ဆောင်သင့်သည်။

### သက်သေအထောက်အထားတွင် ပါဝင်သည့်အရာများ

raw export တွင် agent ၏ အဖြေအပြည့်အစုံများ၊ report link တစ်ခုနှင့် အသုံးပြုသူအမည်တစ်ခု ပါဝင်သောကြောင့် workflow က ၎င်းကို မည်သည့်အခါမျှ upload မလုပ်ပါ။ `evals/evidence.jq` ခွင့်ပြုစာရင်းထဲတွင် ပါဝင်သည့်အရာများကိုသာ ကူးယူသည်- gate ဆက်တင်များ၊ run အခြေအနေနှင့် အရေအတွက်များ၊ token အသုံးပြုမှု၊ ထို့ပြင် row တစ်ခုစီအတွက် query၊ agent ဗားရှင်း၊ evaluator၊ ရမှတ်၊ သတ်မှတ်အမှတ်၊ label နှင့် အက္ခရာ 300 အထိ ဖြတ်ထားသော judge အကြောင်းပြချက်တို့ ဖြစ်သည်။ အကြောင်းပြချက်တွင် အဖြေမှ စကားလုံးအချို့ကို ကိုးကားထားနိုင်သောကြောင့် ထွက်လာသည့်ဖိုင်ကို အရေးကြီးအချက်အလက်အဖြစ် သဘောထားပါ။ ၎င်းကို 14 ရက်ကြာ ထိန်းသိမ်းထားသည်။ raw ဖိုင်များကို cleanup အဆင့်တွင် ဖျက်ပစ်သည်။

### Gate ကို ကိုယ်တိုင် run ကြည့်ပါ

CI ကို မယုံကြည်မီ၊ deploy လုပ်ထားသော agent ကို အသုံးပြုပြီး gate ကို run ကြည့်ပါ။ `evals/azure.eval.yaml` ပစ်မှတ်ထားသည် `dev-onboarding`.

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

ယူပါ `<run-id>` မှ `run start` ထွက်လာသော output။ gate ၏ exit code ကို `--arg gate_exit`. `export.json` တွင် ထည့်ပေးပါ။ ၎င်းတွင် အဖြေအပြည့်အစုံများနှင့် report link ပါဝင်သောကြောင့် git မှ လျစ်လျူရှုထားသည်။ ပြီးသွားလျှင် ဖျက်ပစ်ပါ။ PowerShell တွင် `"$FOUNDRY_PROJECT_ENDPOINT"` ကို `$env:FOUNDRY_PROJECT_ENDPOINT` ဖြင့် အစားထိုးပြီး `cd lesson-13-agent-cicd\evals`.

### အခြားရွေးချယ်စရာများ (Beta)

Learn တွင်လည်း ဖော်ပြထားသည်မှာ `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)ဖြစ်ပြီး၊ agent ID များကို `name:version`အဖြစ် လက်ခံသည်။ ၎င်းသည် **Beta**, ရွေ့လျားပြောင်းလဲနေသော tag ဖြစ်ပြီး၊ ဤသင်ခန်းစာတွင် ၎င်းကို run မလုပ်ခဲ့ပါ။ အသုံးပြုမည်ဆိုပါက ဤနေရာရှိ အခြား action များကဲ့သို့ စစ်ဆေးအတည်ပြုပြီးသော commit တစ်ခုတွင် pin လုပ်ပါ။

### Evals API အကြောင်း မှတ်ချက်

OpenAI Python SDK က OpenAI platform ၏ Evals API ကို ရပ်ဆိုင်းတော့မည်ဖြစ်ပြီး၊ 2026 ခုနှစ် နိုဝင်ဘာလ 30 ရက်တွင် ပိတ်သိမ်းမည်ဟု အသိပေးချက် ပြသသည်။ ဤသင်ခန်းစာအတွက် evaluation run များသည် 2026 ခုနှစ် ဒီဇင်ဘာလ 10 ရက်တွင် အောင်မြင်နေဆဲဖြစ်ပြီး၊ ထိုနေ့တွင် စစ်ဆေးခဲ့သော `azd ai eval` နှင့် GitHub Action အတွက် Learn စာမျက်နှာများတွင်လည်း ရပ်ဆိုင်းမှုအကြောင်း ဖော်ပြထားခြင်း မရှိပါ။ ဤသင်ခန်းစာတွင် `azd ai eval`ကို အသုံးပြုထားပြီး၊ pipeline များအတွက် Learn က မှတ်တမ်းတင်ထားသည့် နည်းလမ်းဖြစ်သည်။ [ရင်းမြစ်များ](#sources) ကို ပြန်လည်ဖတ်ရှုပြီးမှသာ ၎င်းကို အခြေခံကာ ဆက်လက်တည်ဆောက်ပါ၊ အပြောင်းအလဲများကိုလည်း စောင့်ကြည့်ပါ။

## Branch ကာကွယ်မှု

ကို `main` ရှိ **Settings** > **Branches** (သို့မဟုတ် ruleset တစ်ခုတွင် ကာကွယ်ပါ):

- ပေါင်းစည်းမီ pull request တစ်ခု လိုအပ်ကြောင်း သတ်မှတ်ပြီး၊ Code Owners ထံမှ အတည်ပြုချက် လိုအပ်ကြောင်းလည်း သတ်မှတ်ပါ။ `CODEOWNERS` အတွက် entry တစ်ခု ထည့်ပါ `.github/workflows/` သို့မှသာ workflow ပြောင်းလဲမှုများကို pipeline ပိုင်ရှင်များက စစ်ဆေးအတည်ပြုရန် လိုအပ်မည်။
- status check များ လိုအပ်ကြောင်း သတ်မှတ်ပါ **အော့ဖ်လိုင်းစစ်ဆေးမှုများ** နှင့် **pull request ၏ agent ကို အကဲဖြတ်ခြင်း**.
- ပေါင်းစည်းမီ branch များကို နောက်ဆုံးအခြေအနေအထိ အပ်ဒိတ်လုပ်ထားရန် လိုအပ်ကြောင်း သတ်မှတ်ပါ။
- force push နှင့် ဖျက်ခြင်းများကို ပိတ်ပင်ပါ။

လိုအပ်သော job တစ်ခုကို **ကျော်သွားပါက** အခြေအနေကို `Success` ဟု ပြပြီး ပေါင်းစည်းမှုကို မတားဆီးပါ။ ထို့ကြောင့် fork မှ pull request များ၊ draft pull request များနှင့် သတ်မှတ်မထားသော `AGENT_EVAL_ENABLED` တို့သည် live gate ကို ကျော်သွားနိုင်သည်။ fork မှ ပံ့ပိုးမှုများအတွက် ပြောင်းလဲမှုကို စစ်ဆေးပြီးနောက် branch ကို သင့် repository သို့ push လုပ်ပါ၊ သို့မှသာ pull request သည် repository တစ်ခုတည်းမှ လာပြီး gate ကို run နိုင်မည်။ `AGENT_EVAL_ENABLED` မရှိခြင်းကို gate အောင်မြင်ခြင်းဟု မယူဆဘဲ ပိတ်ထားသော gate ဟု သဘောထားပါ။

## ကုန်ကျစရိတ် ထိန်းချုပ်ခြင်း

| နည်းလမ်း | Template များက အသုံးပြုပုံ |
| --- | --- |
| Path စစ်ထုတ်မှုများ | agent၊ evaluation၊ smoke case များ သို့မဟုတ် workflow ဖိုင် ပြောင်းလဲသည့်အခါမှသာ workflow နှစ်ခုလုံး run သည်။ |
| တစ်ပြိုင်နက်လုပ်ဆောင်မှု ထိန်းချုပ်ခြင်း | evaluation က pull request တစ်ခုတည်းအတွက် ယခင် run အဟောင်းကို ပယ်ဖျက်သည်။ deploy job များကိုမူ တန်းစီထားသဖြင့် deployment ကို အလယ်တွင် ဘယ်တော့မျှ မရပ်တန့်စေပါ။ |
| ကျော်သွားစေသည့် စည်းမျဉ်းများ | Draft pull request၊ fork pull request နှင့် Dependabot pull request များသည် live job ကို ဘယ်တော့မျှ မစတင်ပါ။ |
| ခလုတ်တစ်ခု | live job ကို ပိတ်ထားပြီး ဆက်လက်ရှိနေမည်၊ `AGENT_EVAL_ENABLED` ဟု `true`. |
| row အရေအတွက် ကန့်သတ်ချက် | `MAX_ROWS` (25) token တစ်ခုမျှ မသုံးစွဲမီ offline job ကို မအောင်မြင်စေသည်။ |
| သေးငယ်သော dataset များ | row ငါးခုပါသော evaluation တစ်ခုသည် judge token 10,000 မှ 12,000 ခန့် အသုံးပြုပြီး 50 မှ 75 စက္ကန့် ကြာခဲ့သည်။ |

Judge ခေါ်ဆိုမှုများသည် deployment ၏ တစ်မိနစ်လျှင် token quota ထဲမှ ရေတွက်သဖြင့် pull request နှစ်ခုကို တစ်ပြိုင်နက် အကဲဖြတ်ပါက deployment အသေးတစ်ခုတွင် HTTP 429 ရနိုင်သည်။ ထိုသို့ဖြစ်ပါက CI အတွက် သီးခြား deployment တစ်ခု အသုံးပြုပါ။ cleanup အဆင့်မရောက်မီ runner ရပ်သွားပါက ယာယီ agent နှင့် evaluation များ ကျန်နေမည်။ ကျန်ခဲ့သည့်အရာများကို အခါအားလျော်စွာ ရှင်းလင်းပါ- agent များကို `<agent>-pr<number>-<run id>`ဟူ၍ အမည်ပေးထားပြီး၊ evaluation များကို `pr<number>-<run id>-<attempt>`ဟု အမည်ပေးထားသည်။ evaluation တစ်ခုကို ဖျက်ခြင်းသည် ၎င်းဖတ်ရှုထားသော dataset ကို မဖျက်ပါ- ဤသင်ခန်းစာ၏ command များကို ပြန်လည် run ပြီးနောက် `eval-data-<timestamp>` ဟု အမည်ပေးထားပြီး `evals/dataset.jsonl` နှင့် ကိုက်ညီသော dataset များသည် project ထဲတွင် ကျန်နေခဲ့သဖြင့် ၎င်းတို့ကိုလည်း ရှင်းလင်းပါ (ကို ကြည့်ပါ [ရှင်းလင်းခြင်း](#clean-up))။ pull request gate များကို အချိန်ဇယားအတိုင်း ပြန်မ run ပါနှင့်။ ထုတ်လုပ်ရေးစနစ်ကို စဉ်ဆက်မပြတ် အကဲဖြတ်ခြင်းအကြောင်းမှာ [သင်ခန်းစာ 12](../lesson-12-production-monitoring/README.md).

## ပြန်လှည့်ခြင်း

`rollback.md` သည် runbook ဖြစ်သည်။ အတိုချုပ်ပြောရလျှင် rollback သည် ပြန်လည် deploy လုပ်ခြင်းမဟုတ်ဘဲ routing ကို ပြောင်းလဲခြင်းဖြစ်သည်။ endpoint ကို နောက်ဆုံးအောင်မြင်ခဲ့သော ဗားရှင်းသို့ pin လုပ်ပြီး `azd ai agent endpoint update`ဖြင့် မည်သည့်ဗားရှင်းက အဖြေပေးနေသည်ကို စစ်ဆေးပါ။ ဗားရှင်းမကောင်းကို အလျင်စလို မဖျက်ပါနှင့်။ ဖျက်ခြင်းသည် rollback မဟုတ်ကြောင်း Learn တွင် အတိအလင်း ဖော်ပြထားသည်။

## Pipeline ကို ပိုမိုလုံခြုံအောင် ပြုလုပ်ပါ

| လေ့ကျင့်ရန် | အကြောင်းရင်း |
| --- | --- |
| Action တစ်ခုစီကို အပြည့်အစုံ commit SHA တွင် pin လုပ်ပြီး နောက်ဆုံး comment တွင် ဗားရှင်းကို ထည့်ပါ | Tag များ ရွေ့လျားပြောင်းလဲနိုင်သည်။ ထိခိုက်ခံထားရသော tag တစ်ခုသည် သင့် pipeline တွင် သင့်ခွင့်ပြုချက်များဖြင့် run နိုင်သည်။ |
| Dependabot ကို pin များ အပ်ဒိတ်လုပ်ခွင့်ပြုပါ | အောက်ပါ snippet ကို ကြည့်ပါ။ ၎င်းသည် SHA နှင့် comment ကို အတူတကွ အပ်ဒိတ်လုပ်သည်။ |
| Action များအတွက် အပြည့်အစုံ commit SHA လိုအပ်စေသည့် repository policy ကို ဖွင့်ပါ | ထို့နောက် platform သည် ပြန်လည်စစ်ဆေးမှုအပေါ် မူတည်နေမည့်အစား pin မလုပ်ထားသော action ကို ပယ်ချမည်။ |
| `permissions: {}` ကို ထိပ်ဆုံးတွင် ထည့်ပြီး၊ job တစ်ခုစီအတွက် | job တစ်ခုသည် မတောင်းဆိုထားသည့်အရာကို ဘာမျှ မရပါ။ `id-token: write` Azure သို့ sign in လုပ်သော job များတွင်သာ ပေါ်လာသည်။ |
| `persist-credentials: false` checkout လုပ်စဉ် | job ၏ token ကို checkout လုပ်ထားသော repository ထဲတွင် မထားခဲ့ပါ။ |
| ဘယ်တော့မျှ မသုံးပါနှင့် `pull_request_target` pull request မှလာသော code ဖြင့် | ၎င်းသည် secret များဖြင့် run သည်။ ဤ template များတွင် `pull_request`. |
| ကို ဘယ်တော့မျှ မထည့်ပါနှင့် `${{ github.event.* }}` စာသားကို `run:` | အတွင်း ထည့်ပါ။ ယုံကြည်စိတ်ချရခြင်းမရှိသော title နှင့် branch အမည်များသည် shell code ဖြစ်သွားနိုင်သည်။ ၎င်းတို့ကို `env:`. |
| ကို မထုတ်ပြပါနှင့် `azd env get-values` သို့မဟုတ် raw `azd ai agent show` output | ၎င်းတို့တွင် ID နှင့် endpoint များ ပါဝင်သည်။ လိုအပ်သော field နှစ်ခုကိုသာ ထုတ်ပြပါ။ |
| ID များကို step `env:` ဖျောက်ထား၍မရသော block များထဲမှ | အပြင်တွင်ထားပါ။ GitHub သည် step တစ်ခု၏ `env:` တန်ဖိုးများကို log ၏ အပေါ်ဆုံးတွင် ပြသသောကြောင့် template များသည် run ID များကို `$RUNNER_TEMP`. |
| အတွင်းရှိ ဖိုင်များမှတစ်ဆင့် ပေးပို့သည်။ ပြောင်းလဲမှုများကို `.github/workflows/` Code Owners မှတစ်ဆင့် စစ်ဆေးပါ | တူညီသော repository မှ pull request တစ်ခုသည် Azure ဝင်ခွင့်ရရှိမည့် workflow ကို ပြင်ဆင်နိုင်သည်။ `evaluation` environment ၏ အတည်ပြုချက်သည် ဒုတိယထိန်းချုပ်မှုဖြစ်သည်။ |

Dependabot သည် `.github/workflows/`အောက်ရှိ workflow များကိုသာ ဖတ်ရှုသည်၊ ထို့ကြောင့် template များကို ဦးစွာ ကူးယူပါ။ ၎င်းကို `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## တွင် သိမ်းဆည်းပါ

| ပြဿနာဖြစ်ပုံ | အကြောင်းရင်း | ဖြေရှင်းနည်း |
| --- | --- | --- |
| `azure/login` သည် `AADSTS70021`ဖြင့် မအောင်မြင်ခြင်း၊ ကိုက်ညီသော federated identity မှတ်တမ်း မရှိခြင်း | job ၏ OIDC subject အတွက် federated credential မရှိပါ။ `environment:` ကို အသုံးပြုသော job များသည် environment subject ကို အသုံးပြုပြီး၊ `azd pipeline config` သည် ၎င်းတို့ကို မဖန်တီးပါ။ | အတွက် credential တစ်ခု ထည့်ပါ `repo:<owner>/<repo>:environment:<name>` ([အဆင့် 3](#add-the-environment-credentials)). |
| `azure/login` သည် ID token ကို မရယူနိုင်ခြင်း | job တွင် `id-token: write`. | ခွင့်ပြုချက် မရှိပါ။ ထို job တစ်ခုတည်းအတွက်သာ permission ကို ထည့်ပါ။ |
| `azd deploy` သို့မဟုတ် `azd ai agent delete` သည် authorization အမှားဖြင့် မအောင်မြင်ခြင်း (ပုံမှန်အားဖြင့် HTTP 403) | identity တွင် project အတွက် Foundry User သို့မဟုတ် Contributor အခွင့်အရေး မရှိပါ။ | project scope တွင် role နှစ်ခုလုံးကို သတ်မှတ်ပေးပါ။ |
| `azd ai agent show` သည် အသစ်ဖန်တီးထားသော azd environment တွင် မအောင်မြင်ခြင်း | `show` က `azd deploy` ရေးသွင်းထားသော တန်ဖိုးများကို ဖတ်ရှုသည်။ အသစ်စက်စက် runner တွင် ထိုတန်ဖိုးများ မရှိသေးပါ။ | ကို run ပါ `show` ပြီးနောက် `azd deploy` ကို job တစ်ခုတည်းတွင် run ပါ။ `azd ai agent endpoint show` သည် အသစ်ဖန်တီးထားသော environment တွင် အလုပ်လုပ်သည်။ |
| `azd ai agent doctor` (မပါဘဲ `--local-only`) သည် မအောင်မြင်ခြင်း **Hosted agent များသည် အသက်ဝင်နေသည်** | agent ကို ထို project သို့ မ deploy ရသေးပါ။ | ကို run ပါ `azd deploy`။ pipeline သည် `--local-only` ကိုသာ အသုံးပြုပြီး deploy လုပ်သည်။ |
| “ပိုမိုအသစ်သော commit ရောက်လာပါက ရပ်တန့်ရန်” | သင်သည် အဟောင်း run တစ်ခုကို အတည်ပြုခဲ့သည် သို့မဟုတ် ပြန် run လုပ်ခဲ့သည်။ | နောက်ဆုံး run ကို အတည်ပြုပါ။ rollback ဆိုသည်မှာ ပြန် pin လုပ်ခြင်းဖြစ်ပြီး ပြန် run လုပ်ခြင်း မဟုတ်ပါ ([rollback.md](rollback.md)). |
| Smoke case တစ်ခုသည် `contains_any` | တွင် မအောင်မြင်ခြင်း | တကယ့် regression ဖြစ်နိုင်သလို စကားလုံးအသုံးအနှုန်း ပြောင်းလဲသွားခြင်းလည်း ဖြစ်နိုင်သည်။ job log ထဲရှိ အဖြေကို ဖတ်ပြီး၊ သင့်ကွန်ပျူတာမှ တူညီသော case ကို run ပါ ([အဆင့် 2](#step-2-replay-the-smoke-cases))ပြီးနောက် ညွှန်ကြားချက်များကို ပြင်ဆင်ပါ သို့မဟုတ် စစ်ဆေးမည့် စကားလုံးများကို ပိုမိုကျယ်ပြန့်စွာ သတ်မှတ်ပါ။ |
| evaluation တွင် `errored` row များ ရှိသည် | မူလ response mapping သည် tool-call row များအတွက် အမှားဖြစ်သည်။ | ကို `response` သို့ map လုပ်ပါ `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` မအောင်မြင်ခြင်း | ပထမ run အတွက် evaluation အမည်နှင့် `--path`. | လိုအပ်သည်။ workflow ကဲ့သို့ အမည်ကို ပေးပါ။ |
| gate အဆင့်သည် 2 ဖြင့် ထွက်သည် | အရည်အသွေးသတ်မှတ်ချက် ချိုးဖောက်မှု (ကို ကြည့်ပါ [Exit code များ](#exit-codes)). | job အနှစ်ချုပ်ဇယားကို ဖတ်ပြီးနောက် agent သို့မဟုတ် သတ်မှတ်အမှတ်ကို ပြင်ဆင်ပါ။ |
| `azd ai eval` extension အခြေအနေကို ဖတ်မရကြောင်း သတိပေးသည် | `delete` ကို azd project ပြင်ပတွင် run ခဲ့သည်။ သတိပေးချက်သည် အရေးမကြီးပါ။ | ၎င်းကို လျစ်လျူရှုပါ။ evaluation ပျောက်သွားကြောင်း စစ်ဆေးပါ။ |
| evaluation သည် HTTP 429 ရရှိခြင်း | judge deployment ၏ quota ကုန်သွားပြီ။ | စောင့်ပြီး ပြန် run ပါ၊ quota ကို မြှင့်ပါ သို့မဟုတ် CI အတွက် သီးခြား deployment ကို အသုံးပြုပါ။ |
| “စမ်းသပ်မှု မရှိ/test_*.py” အမှား | agent တွင် unit test မရှိပါ။ | Test များ ထည့်ပါ။ Test မရှိသော pipeline သည် ဘာကိုမျှ gate မလုပ်နိုင်ပါ။ |
| အမည်ရှိသော agent များ ကျန်နေခြင်း `<agent>-pr<number>-<run id>` | cleanup အဆင့် မလုပ်ဆောင်ခဲ့ပါ။ | ၎င်းတို့ကို Foundry portal တွင် ဖျက်ပါ။ |

## ရှင်းလင်းခြင်း

လေ့ကျင့်ရန် pipeline အစစ်တစ်ခု တည်ဆောက်ခဲ့ပါက သင်ဖန်တီးထားသည့်အရာများကို ဖယ်ရှားပါ-

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

ပထမ command သည် `dev-onboarding` service က `azure.yaml` တွင် ဖော်ပြထားသော agent ကို ၎င်း၏ ဗားရှင်းအားလုံးနှင့်တကွ ဖျက်သည်။ ၎င်းကို agent folder ထဲတွင် run ပါ- azd သည် service အမည်ကို `azure.yaml`မှ ရှာဖွေသဖြင့် service အမည်နှင့် မတူသော agent အမည်ကို ပယ်ချမည်။ ဗားရှင်းတစ်ခုတည်းကို ဖျက်ရန် `--version <number>` ကို ထည့်ပါ။ `azd ai eval delete` သည် evaluation နှင့် ၎င်း၏ run များကို ဖျက်သော်လည်း ဖတ်ရှုထားသည့် dataset ကို မဖျက်ပါ။ `eval-data-<timestamp>` ၏ row များသည် သင့် `evals/dataset.jsonl` နှင့် ကိုက်ညီသော dataset များသည် project ထဲတွင် ကျန်နေမည်ဖြစ်သဖြင့် ၎င်းတို့ကိုလည်း စာရင်းပြုစု၍ ဖျက်ပါ။ dataset command များသည် သီးခြား Beta `azure.ai.dataset` extension မှ ဖြစ်ပြီး၊ [သင်ခန်းစာ 9](../lesson-9-agent-optimizer/README.md#clean-up) တွင် ၎င်းကို ထည့်သွင်းပုံ၊ command များနှင့် prefix အလိုက် မဖျက်မီ dataset ၏ row များကို စစ်ဆေးသင့်သည့်အကြောင်းကို ပြထားသည်။ ထို့နောက် **Settings** > **Environments** ရှိ environment များနှင့် `AGENT_EVAL_ENABLED` variable ကို ဖျက်ပြီး၊ ကူးယူထားသော workflow များကို ဖယ်ရှားပါ။ app registration ကို ဖျက်လိုက်ပါက ၎င်း၏ federated credential များလည်း ဖယ်ရှားသွားမည်။

## စစ်ဆေးအတည်ပြုထားသည့်အရာများ

2026 ခုနှစ် ဒီဇင်ဘာလ 10 ရက်တွင် azd 1.40.2၊ `azure.ai.agents` 1.3.1 နှင့် `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Live စနစ်တွင် run ပါ** ယာယီအသုံးပြုမည့် Microsoft Foundry project တစ်ခုတွင် workflow များ run လုပ်သော command များကို developer identity ဖြင့် ကိုယ်တိုင် run လုပ်၍

- သင်ခန်းစာ 4 ၏ `azure.yaml` ကို scratch folder ထဲသို့ `azd ai agent init --template`ဖြင့် ထည့်သွင်းအသုံးပြုပြီး၊ ထို့နောက် `azd deploy --no-prompt`.
- smoke case ငါးခု (5 ခုအနက် 5 ခု အောင်မြင်ခဲ့သည်), နှစ်မျိုးလုံးကို [အဆင့် 2](#step-2-replay-the-smoke-cases) ရှိ runner script မှတစ်ဆင့်လည်းကောင်း၊ [`rollback.md`](rollback.md)ရှိ သာမန် request အဖြစ်လည်းကောင်း bash နှင့် PowerShell တို့တွင် စမ်းသပ်ခဲ့သည်။
- endpoint ကို ဗားရှင်းတစ်ခုသို့ pin လုပ်ခြင်း၊ ဗားရှင်းအသစ် deploy လုပ်ခြင်း၊ ၎င်းကို မြှင့်တင်ခြင်း၊ `agent_reference.version`မှတစ်ဆင့် ဝန်ဆောင်မှုပေးနေသော ဗားရှင်းကို စစ်ဆေးခြင်း၊ rollback လုပ်ခြင်းနှင့် `azd ai agent delete --version`.
- ၏ `.agentignore` ပြောင်းလဲမှု- သင်ခန်းစာ 4 ၏ မူရင်း `.agentignore`, `azd package` သည် `azure.yaml` ကို code package ထဲတွင် ထည့်သွင်းသည်။ `azure.yaml` ကို ချန်လှပ်ထားသောအခါ ဗားရှင်းရွေးချယ်မှုကို ပြောင်းလဲပြီး `azd deploy --no-prompt` ကို ထပ်မံ run လုပ်ခြင်းဖြင့် ဗားရှင်းအသစ် မဖန်တီးခဲ့ပါ။
- evaluation gate- `create`, `run start`, `run show --wait --fail-on`, `run output export`နှင့် `delete`၊ evidence filter၊ evaluator တစ်ဦးစီအလိုက် သတ်မှတ်အမှတ်နှင့် exit code များ အပါအဝင်။
- pull request တစ်ခုစီအတွက် ယာယီ agent ဖန်တီးသည့် လုပ်ငန်းစဉ်နှင့် cleanup။
- `azd ai agent doctor --local-only` (7 ခု အောင်မြင်၊ 0 ခု မအောင်မြင်၊ 8 ခု ကျော်သွားခဲ့သည်).

**အော့ဖ်လိုင်းတွင် စစ်ဆေးပြီး:** `tests/test_agent_cicd.py` ဤ README ရှိ workflows နှစ်ခုလုံးကို parse လုပ်ပြီး pins၊ permissions၊ triggers၊ smoke cases၊ evaluation ဖိုင်များ၊ evidence filter နှင့် commands၊ flags များကို စစ်ဆေးသည်။ `actionlint` ShellCheck 1.7.12 ဖြင့် စစ်ဆေးရာ template နှစ်ခုလုံးတွင် ပြဿနာမတွေ့ရှိခဲ့ပါ။

**မလုပ်ဆောင်ရသေး:**

- GitHub က host လုပ်ထားသော workflow run တစ်ခုကို မလုပ်ဆောင်ရသေးသောကြောင့် environment approvals၊ runner မှ OIDC sign-in ပြုလုပ်ခြင်း၊ job တစ်ခု approval စောင့်နေစဉ် concurrency အပြုအမူနှင့် artifact upload တို့ကို မစမ်းသပ်ရသေးပါ။
- `azd pipeline config` နှင့် `az ad app federated-credential create`။ ၎င်းတို့၏ ဖော်ပြချက်များကို help text နှင့် azd source မှ ရယူထားသည်။
- အဆိုပါ `microsoft/ai-agent-evals` လုပ်ဆောင်ချက်။
- လိုအပ်သည့် Azure roles အနည်းဆုံးအစု။ replay တွင် developer identity ကို အသုံးပြုခဲ့သည်။
- agent တစ်ခုကို ဖျက်လိုက်ပါက ၎င်း၏ Entra agent identity ကိုလည်း ဖယ်ရှားမည်၊ မဖယ်ရှားမည်။
- staging နှင့် production အတွက် သီးခြား projects များ။ replay တွင် stage နှစ်ခုလုံးအတွက် project တစ်ခုတည်းကို အသုံးပြုခဲ့သည်။

## ရင်းမြစ်များ

- [CI ကို စတင်တပ်ဆင်ခြင်း/Azure Developer CLI ဖြင့် hosted agents အတွက် CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (ကြိုတင်ကြည့်ရှုမှု)
- [CI ကို စတင်တပ်ဆင်ခြင်း/hosted agent တစ်ခုအတွက် CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action တွင် evaluation ကို မည်သို့လုပ်ဆောင်မည်နည်း](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (ကြိုတင်ကြည့်ရှုမှု)
- [azd CLI ဖြင့် agent evaluations များကို လုပ်ဆောင်ခြင်း](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (ကြိုတင်ကြည့်ရှုမှု)
- [Microsoft Foundry evaluations extension အကြောင်း မိတ်ဆက်](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI ဖြင့် hosted agents များကို production သို့ မြှင့်တင်ခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [hosted agents များကို စီမံခန့်ခွဲခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry ရှိ agent ဖွံ့ဖြိုးတိုးတက်ရေး lifecycle](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service ရှိ hosted agents များ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [model များ ရပ်ဆိုင်းမည့် အချိန်ဇယား](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect ဖြင့် GitHub Actions မှ Azure သို့ authenticate လုပ်ခြင်း](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI အတွက် Azure Developer CLI ပံ့ပိုးမှုကို လေ့လာခြင်း/CD pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 ထုတ်ပြန်ချက် မှတ်စုများ](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect ဖြင့် လုံခြုံရေးတင်းကျပ်ခြင်းအကြောင်း](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [deployment အတွက် environments များကို စီမံခန့်ခွဲခြင်း](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [လုံခြုံစွာအသုံးပြုမှုဆိုင်ရာ ကိုးကားချက်](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot ဖြင့် သင့် actions များကို နောက်ဆုံးအခြေအနေတွင် ထားရှိခြင်း](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [job လုပ်ဆောင်မှုကို ထိန်းချုပ်ရန် conditions များကို အသုံးပြုခြင်း](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) နှင့် [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## နောက်တစ်ဆင့်များ

- ထုတ်ပြန်ပြီးနောက် agent ကို စောင့်ကြည့်ပါ- [သင်ခန်းစာ 12: ထုတ်လုပ်မှုပတ်ဝန်းကျင် စောင့်ကြည့်ခြင်း](../lesson-12-production-monitoring/README.md).
- နောက်တစ်ကြိမ် ထုတ်ပြန်မီ traces များမှတစ်ဆင့် agent ကို တိုးတက်ကောင်းမွန်အောင် ပြုလုပ်ပါ- [သင်ခန်းစာ 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- agent အပေါ် သတ်မှတ်အချိန်ဇယားဖြင့် လုပ်ဆောင်မှုများကို လုပ်ဆောင်ပါ- [သင်ခန်းစာ 10: routines](../lesson-10-routines/README.md).
- agent ကို memory နှင့် skills များ ပေးပါ- [သင်ခန်းစာ 14: memory နှင့် skills](../lesson-14-memory-and-skills/README.md).
- deployment ကိုယ်တိုင်ကို ပြန်လည်သုံးသပ်ပါ- [သင်ခန်းစာ 4](../lesson-4-agentdeployment/README.md) နှင့် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->