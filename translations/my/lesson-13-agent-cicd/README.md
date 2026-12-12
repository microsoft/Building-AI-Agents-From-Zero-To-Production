# သင်ခန်းစာ ၁၃: CI/CD ဖြင့် agent များကို ပို့ဆောင်ခြင်း/CD

သင်ခန်းစာ ၄ နှင့် ၅ တွင် Developer Onboarding agent ကို ကိုယ်တိုင်တင်ပို့ခဲ့သည် `azd deploy`ဖြင့်။ ပထမဆုံးထုတ်ဝေမှုအတွက်တော့ အဆင်ပြေသည်။ ဆယ်ကြိမ်မြောက်တွင်တော့ မဖြစ်နိုင်ပါ။ လက်ရှိအသုံးပြုနေသည့် ဗားရှင်းကို မည်သူမျှ မမှတ်မိ၊ စစ်ဆေးမှုများကို မည်သူမျှ ပြန်မလုပ်၊ prompt ပြောင်းလဲမှုမှားတစ်ခုကြောင့်လည်း မည်သူမျှ မဖတ်ရသေးမီ အသုံးပြုသူများထံ ရောက်သွားနိုင်သည်။

ဤသင်ခန်းစာတွင် တူညီသော agent အတွက် pipeline တစ်ခု တည်ဆောက်ပါမည်။ Pull request တိုင်းကို စစ်ဆေးမည်။ Merge တိုင်းကို build လုပ်၊ test လုပ်၊ staging သို့ တင်ပို့၊ smoke test လုပ်ပြီး လူတစ်ဦးက အတည်ပြုပြီးမှသာ production သို့ တင်မည်။ အသင့်ကူးယူအသုံးပြုနိုင်သော GitHub Actions workflow နှစ်ခု၊ သင့် laptop ပေါ်တွင် ပြန်လည်အသုံးပြုနိုင်သော smoke-test ဖိုင်တစ်ခု၊ evaluation အသေးစားတစ်ခုနှင့် rollback လုပ်ဆောင်ရန် လမ်းညွှန်တစ်ခု ရရှိမည်။

> **အခြေအနေ:** ၂၀၂၆ ဒီဇင်ဘာ ၁၀ ရက်တွင် စစ်ဆေးထားသည်။ `azd ai eval` command (extension `azure.ai.evaluations` 1.0.0-beta.2) နှင့် `microsoft/ai-agent-evals` GitHub Action ကို **Beta**, ဖြစ်ပြီး Learn CI/CD လမ်းညွှန်၏ hosted agent ဆိုင်ရာ အစိတ်အပိုင်းများကို **(preview)**. ဟု သတ်မှတ်ထားသည်။ Command များနှင့် output များ ပြောင်းလဲနိုင်သည်။ Learn စာမျက်နှာများကို [ရင်းမြစ်များ](#sources).

> **စစ်ဆေးအတည်ပြုထားသည့်အရာများ:** ရှိ offline test များက `tests/test_agent_cicd.py` နှင့် `actionlint` workflow template နှစ်ခုစလုံးကို စစ်ဆေးသည်။ Workflow များတွင် အသုံးပြုသည့် command များကို azd 1.40.2 နှင့်အတူ ယာယီ Microsoft Foundry project တစ်ခုတွင် ကိုယ်တိုင် ပြန်လည်လုပ်ဆောင်စစ်ဆေးခဲ့သည်။ `azure.ai.agents` 1.3.1. **GitHub-hosted workflow ကို မလုပ်ဆောင်ခဲ့သလို `azd pipeline config` ကိုလည်း မလုပ်ဆောင်ခဲ့ပါ.** စာရင်းအပြည့်အစုံကို [စစ်ဆေးအတည်ပြုထားသည့်အရာများ](#what-is-validated).

## သင်ယူရမည့် ရည်မှန်းချက်များ

ဤသင်ခန်းစာပြီးဆုံးသည့်အခါ သင်လုပ်နိုင်မည်မှာ-

- Agent တစ်ခုကို ပို့ဆောင်ခြင်းသည် သာမန် app တစ်ခုကို ပို့ဆောင်ခြင်းနှင့် မည်သို့ကွာခြားကြောင်း ရှင်းပြနိုင်မည်။
- စကားဝှက်မလိုသော GitHub မှ Azure သို့ sign-in ကို (OIDC)တပ်ဆင်ပြီး၊ မည်သည့်အရာကို `azd pipeline config` ဖန်တီးကြောင်း အတိအကျ သိရှိမည်။
- Evaluation အောင်မြင်နှုန်းကို `azd ai eval`.
- ဖြင့် pull request များကို ကန့်သတ်နိုင်မည်။
- Staging သို့ တင်ပို့၊ smoke test လုပ်ပြီး၊ စမ်းသပ်မထားသော ဗားရှင်းသို့ traffic မပို့ဘဲ approval ရယူကာ production သို့ မြှင့်တင်နိုင်မည်။
- Endpoint ကို ကောင်းမွန်ကြောင်း သိထားသည့် ဗားရှင်းတစ်ခုသို့ ညွှန်ပြခြင်းဖြင့် rollback လုပ်နိုင်မည်။

## Pipeline ကို ကုန်ကျစရိတ်နည်း၊ fork pull request များအတွက် ဘေးကင်းပြီး၊ supply-chain တိုက်ခိုက်မှုများကို ခံနိုင်ရည်ရှိအောင် ထားနိုင်မည်။

| လိုအပ်ချက်များ | လိုအပ်ရသည့်အကြောင်း |
| --- | --- |
| အနည်းဆုံးတစ်ကြိမ် deploy လုပ်ထားသော Lesson 4 ၏ hosted agent | Pipeline က `lesson-4-agentdeployment/hosted-agent`. |
| [Lesson 3](../lesson-3-agent-evals/README.md) (evaluations) | ကို deploy လုပ်သည်။ Gate သည် judge ဖြင့် အမှတ်ပေးသည့် evaluator များ၏ အယူအဆကို ပြန်လည်အသုံးပြုသည်။ |
| စီမံခန့်ခွဲခွင့်ရှိပြီး environments ပါဝင်သော GitHub repository တစ်ခု | Environment များတွင် approval များနှင့် အဆင့်တစ်ခုစီအတွက် variable များကို ထားရှိသည်။ GitHub Free plan တွင် environment များကို public repository များအတွက်သာ ရနိုင်သည်။ |
| Azure Developer CLI (`azd`) 1.40.2 သို့မဟုတ် နောက်ပိုင်း | Template များတွင် 1.40.2 ကို သတ်မှတ်ထားသည်။ |
| အဆိုပါ `azure.ai.agents` extension (1.3.1) | ဖြင့် ထည့်သွင်းပါ။ `azd extension install azure.ai.agents --version 1.3.1`. |
| အဆိုပါ `azure.ai.evaluations` extension (**Beta**, 1.0.0-beta.2) | ဖြင့် ထည့်သွင်းပါ။ `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`။ `microsoft.foundry` extension package တွင် ၎င်း မပါဝင်သောကြောင့် သီးခြားထည့်သွင်းပါ။ |
| Python 3.13 | Lesson 4 agent ၏ test များသည် CI တွင် 3.13 ကို အသုံးပြုသည်။ |
| GitHub CLI (`gh`) | Variable များကို သတ်မှတ်ပြီး action pin များကို စစ်ဆေးအတည်ပြုရန်။ |
| `jq` နှင့် `yq` (ရွေးချယ်နိုင်သော) | workflow အဆင့်များကို သင့်စက်တွင် ပြန်လည်လုပ်ဆောင်ရန်။ Template များသည် GitHub-hosted runner များတွင် ရှိပြီးသား copy များကို အသုံးပြုသည်။ |
| Microsoft Entra app registration တစ်ခု ဖန်တီးပြီး Foundry project တွင် role များ သတ်မှတ်ပေးရန် ခွင့်ပြုချက် | OIDC သည် pipeline အတွက် identity တစ်ခု လိုအပ်သည်။ သင်လုပ်ဆောင်၍မရပါက administrator ထံ အကူအညီတောင်းပါ။ |

Template များသည် model deployment အမည်ကို `MODEL_DEPLOYMENT` variable မှ ဖတ်ယူပြီး၊ သင်တန်းတွင် chat အတွက် `gpt-5.1` နှင့် evaluation judge အတွက် အသုံးပြုသည်။ Model များသည် ထုတ်ပြန်ထားသော အစီအစဉ်အတိုင်း သက်တမ်းကုန်သွားသဖြင့်၊ [model အနားယူမည့် အချိန်ဇယား](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ကို စစ်ဆေးပြီး လပေါင်းများစွာ လည်ပတ်မည့် pipeline အတွက် deployment ကို ရွေးချယ်ပါ။

## Agent ပို့ဆောင်ခြင်းနှင့် app ပို့ဆောင်ခြင်း ကွာခြားချက်

Agent pipeline တွင်လည်း အခြား pipeline များကဲ့သို့ build၊ test၊ deploy၊ release အဆင့်များ ရှိသည်။ ကွာခြားသည်မှာ အဆင့်တစ်ခုစီက အာမခံပေးနိုင်သည့်အရာ ဖြစ်သည်။

| စဉ်းစားရမည့်အချက် | သာမန် app pipeline | Agent pipeline |
| --- | --- | --- |
| အောင်မြင်သော test က ဘာကို ဆိုလိုသနည်း | တူညီသော input၊ တူညီသော output။ တူညီမှုရှိမရှိ စစ်ဆေးသည်။ | တူညီသော prompt သည် အကြိမ်တိုင်း စကားလုံးအသုံးအနှုန်း မတူနိုင်သည်။ **Smoke case များသည်** agent အလုပ်လုပ်နေပြီး သတ်မှတ်ထားသည့် အတိုင်းအတာအတွင်း ရှိကြောင်း သက်သေပြရန် အတိအကျမလိုသော၊ စာလုံးအကြီးအသေးမခွဲသည့် substring များကို စစ်ဆေးသည်။ **Evaluation** က အရည်အသွေးကို အမှတ်ပေးသည်။ Judge model တစ်ခုက dataset ပေါ်ရှိ အဖြေများကို အဆင့်သတ်မှတ်ပြီး gate သည် “အားလုံးအစိမ်းရောင်” ဖြစ်ခြင်းမဟုတ်ဘဲ အောင်မြင်နှုန်း ဖြစ်သည်။ |
| Commit မရှိဘဲ ဘာတွေပြောင်းလဲသနည်း | အနည်းငယ်သာ ပြောင်းလဲသည်။ Dependency များကို lock လုပ်ထားသည်။ | Model deployment (ဗားရှင်းများ သက်တမ်းကုန်၊ quota ပြောင်းရွှေ့)သွားနိုင်ပြီး tool endpoint များနှင့် vector store အကြောင်းအရာများလည်း ပြောင်းနိုင်သည်။ တူညီသော commit သည် နောက်တစ်ပတ်တွင် ကွဲပြားစွာ လုပ်ဆောင်နိုင်သဖြင့် အချိန်ဇယားအလိုက်လည်း စစ်ဆေးပါ ([Lesson 12](../lesson-12-production-monitoring/README.md)). |
| Deploy နှင့် release | Deploy လုပ်ခြင်းသည် release လုပ်ခြင်းပင် ဖြစ်သည်။ | `azd deploy` သည် မပြောင်းလဲနိုင်သော agent ဗားရှင်းအသစ်တစ်ခုကို ဖန်တီးသည်။ **ဗားရှင်း**. တစ်ခုကို pin မလုပ်ထားပါက agent ၏ endpoint သည် နောက်ဆုံးဗားရှင်းကို ပေးဆောင်သည်။ Release လုပ်ခြင်းသည် routing ပြောင်းလဲခြင်းဖြစ်သဖြင့် production ကို ဦးစွာ pin လုပ်ပါ။ |
| Rollback | ယခင် build ကို ပြန် deploy လုပ်သည်။ | Endpoint ကို ယခင်ဗားရှင်းတစ်ခုသို့ ညွှန်ပြသည်။ ဖျက်မပစ်မချင်း ဗားရှင်းများ ရှိနေပြီး ဗားရှင်းနံပါတ်များကို ပြန်လည်အသုံးမပြုပါ။ |
| Identity များ | Deployment identity တစ်ခုတည်း။ | Pipeline identity က deploy လုပ်သည်။ Agent တစ်ခုစီ၏ ကိုယ်ပိုင် identity က runtime တွင် model နှင့် tool များကို ခေါ်ယူသည်။ တစ်ခုစီကို လိုအပ်သည့် role များသာ ပေးပါ။ |
| Environment များ | မကြာခဏ slot အများအပြားပါသော app တစ်ခု။ | Learn က environment တစ်ခုစီအတွက် Foundry project တစ်ခုစီ အသုံးပြုရန် အကြံပြုသည်။ |
| Test တစ်ကြိမ် လုပ်ဆောင်ရန် ကုန်ကျစရိတ် | CPU မိနစ်များ။ | Model token များလည်း ပါဝင်သည်။ ဤသင်ခန်းစာ၏ replay တွင် အတန်းငါးတန်းပါ evaluation တစ်ခုအတွက် judge token ၁၀,၀၀၀ မှ ၁၂,၀၀၀ ခန့် အသုံးပြုပြီး တစ်မိနစ်ခန့် ကြာခဲ့သည်။ |

## ဤသင်ခန်းစာတွင် ပါဝင်သည့်အရာများ

| လမ်းကြောင်း | အကြောင်းအရာ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push လုပ်ရန် `main`သို့။ Build နှင့် test လုပ်၊ staging သို့ deploy လုပ်၊ smoke test လုပ်ပြီး approval ရပြီးနောက် production သို့ မြှင့်တင်ပါ။ |
| `workflows/evaluate-agent.yml` | Pull request gate။ လူတိုင်းအတွက် offline စစ်ဆေးမှုများ၊ တူညီသော repository မှ pull request များအတွက် live evaluation။ |
| `smoke-cases.json` | သင်တန်း၏ smoke workflow အသုံးပြုသည့်ပုံစံအတိုင်း ပြန်လည်လုပ်ဆောင်နိုင်သော smoke case ငါးခု။ |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Evaluation သတ်မှတ်ချက်နှင့် ၎င်း၏ အတန်းငါးတန်းပါ dataset။ |
| `evals/evidence.jq` | Allowlist မှ evidence artifact ကို တည်ဆောက်သဖြင့် agent အဖြေများသည် run အပြင်သို့ မထွက်ပါ။ |
| `rollback.md` | Rollback လုပ်ဆောင်ရန် လမ်းညွှန်။ |

Workflow များသည် ဤဖိုလ်ဒါတွင် ရှိပြီး `.github/workflows/`တွင် မရှိသောကြောင့် သင်တန်း repository တွင် မည်သည့်အခါမျှ မလုပ်ဆောင်ပါ။ အသုံးပြုရန် သင့်ကိုယ်ပိုင် repository ထဲသို့ ကူးယူပါ ([အဆင့် ၅](#step-5-copy-and-adapt-the-templates)).

## Pipeline ကို တစ်ချက်ကြည့်ခြင်း

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | နေရာ | အောက်ပါအခြေအနေဖြစ်ပါက pipeline ကို ရပ်တန့်သည် |
| --- | --- | --- |
| Unit test များ | `build-test`, `offline-checks` | Agent test တစ်ခုခု မအောင်မြင်ခြင်း၊ သို့မဟုတ် agent တွင် test မရှိခြင်း။ |
| `azd ai agent doctor --local-only` | `build-test` | Project သတ်မှတ်ချက် သို့မဟုတ် packaging ဖိုင်များ ပျက်နေခြင်း။ Azure သို့ sign-in မလုပ်ပါ။ |
| Smoke case များ | `deploy-staging`, `promote-production` | Deploy လုပ်ထားသော ဗားရှင်းက အဖြေမပေးခြင်း သို့မဟုတ် ၎င်း၏ အခန်းကဏ္ဍမှ ကျော်လွန်ခြင်း။ |
| Evaluation အောင်မြင်နှုန်း | `live-eval` | အတန်းများ၏ ၈၀ ရာခိုင်နှုန်းအောက်သာ အောင်မြင်ခြင်း။ |
| Environment approval | `evaluation`, `production` | လိုအပ်သော reviewer က အတည်မပြုရသေးခြင်း။ |
| ပေးဆောင်နေသော ဗားရှင်းကို စစ်ဆေးခြင်း | `promote-production` | Endpoint က ယခု မြှင့်တင်ထားသည့် ဗားရှင်းကို မပေးဆောင်ခြင်း။ |

## အဆင့် ၁: သင့်စက်တွင် စစ်ဆေးမှုများ လုပ်ဆောင်ပါ

job က `build-test` လုပ်ဆောင်သည့်အရာများကို လုပ်ဆောင်ပါ၊ သို့မှသာ pipeline အနီရောင်ဖြစ်သည့်အခါ အံ့အားသင့်စရာ မဖြစ်တော့ပါ။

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

ထို့နောက် offline project စစ်ဆေးမှုကို လုပ်ဆောင်ပါ။ Sign-in မလိုအပ်ပါ။ Placeholder တန်ဖိုးများက Foundry project တန်ဖိုးများအစား အသုံးပြုသည်။

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

အနည်းဆုံးစစ်ဆေးချက်တစ်ခု အောင်မြင်ပြီး မအောင်မြင်သည့်အရာ မရှိပါက command သည် 0 ဖြင့် ထွက်မည်။ စစ်ဆေးချက်တစ်ခုခု မအောင်မြင်ပါက 1 ဖြင့်၊ စစ်ဆေးချက်အားလုံး skip လုပ်ခံရပါက 2 ဖြင့် ထွက်မည်။ `azd env new` သည် environment အသစ်ကို default အဖြစ် သတ်မှတ်သဖြင့် ပြီးဆုံးသည့်အခါ `.azure/offline` ဖိုလ်ဒါကို ဖျက်ပြီး `azd env select <your-environment>` ကို လုပ်ဆောင်ကာ သင့်ကိုယ်ပိုင် environment သို့ ပြန်သွားပါ။

## အဆင့် ၂: Smoke case များကို ပြန်လည်လုပ်ဆောင်ပါ

`smoke-cases.json` သည် သင်တန်း၏ smoke workflow အသုံးပြုသည့်ဖိုင်နှင့် ပုံစံတူသည်။ Case တစ်ခုစီသည် agent ၏ Responses endpoint သို့ prompt တစ်ခု ပို့ပြီး ပြန်စာကို စစ်ဆေးသည်-

| စစ်ဆေးချက် | အဓိပ္ပာယ် |
| --- | --- |
| `status` | HTTP status သည် သတ်မှတ်ထားသည့်အတိုင်း ဖြစ်ရမည်။ |
| `contains_any` | စကားလုံးများထဲမှ အနည်းဆုံးတစ်လုံး ပါရမည်။ |
| `contains_all` | စကားလုံးအားလုံး ပါရမည်။ |
| `contains_none` | မည်သည့်စကားလုံးမျှ မပါရ။ |

စာလုံးအကြီးအသေးမခွဲဘဲ ကိုက်ညီမှုရှာဖွေသဖြင့် agent က အဖြေကို စကားလုံးပြောင်းသုံးသည့်အခါလည်း လက်ခံနိုင်သည်။ `save_response_id_as` နှင့် `use_previous_response_id` အလှည့်နှစ်ခုကို ချိတ်ဆက်ပြီး၊ ထိုနည်းဖြင့် `threading-turn-2` agent က သင်ပြောခဲ့သည့်အရာကို မှတ်မိကြောင်း စစ်ဆေးသည်။

Smoke case များကို နည်းနည်းနှင့် ကုန်ကျစရိတ်သက်သာအောင် ထားပါ။ ၎င်းတို့က agent အလုပ်လုပ်နေပြီး သတ်မှတ်ထားသည့် အတိုင်းအတာအတွင်း ရှိကြောင်း သက်သေပြသည်။ Evaluation က အရည်အသွေးကို အကဲဖြတ်သည်။

Pipeline သည် ဤ case များကို `JFolberth/ai-smoketest` action ဖြင့် လုပ်ဆောင်သည်။ တူညီသော runner script ကို တူညီသော commit တွင် pin လုပ်ပြီး သင့် laptop မှလည်း လုပ်ဆောင်နိုင်သည်။ ပထမဦးစွာ agent ကို deploy လုပ်ပြီး ဖန်တီးထားသည့် ဗားရှင်းကို ဖတ်ပါ-

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

အဆိုပါ `show` output တွင် id များ ပါဝင်သဖြင့် လိုအပ်သည့် field များကိုသာ ဖတ်ပါ- `name`, `version` နှင့် `status`.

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

ကို `--agent-version 1` တင်ပြထားသော ဗားရှင်း `show` ဖြင့် အစားထိုးပါ။ Endpoint က ပေးဆောင်နေသော ဗားရှင်းကို စမ်းသပ်ရန် flag ကို ချန်ထားပါ။ `FOUNDRY_PROJECT_ENDPOINT` ကို `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`ဟု သတ်မှတ်ပါ။ `smoke-tests.py` ပြီးသွားသည့်အခါ ဖျက်ပါ။ ၎င်းသည် download လုပ်ထားသော copy ဖြစ်ပြီး သင်ခန်းစာ၏ အစိတ်အပိုင်း မဟုတ်ပါ။

## အဆင့် ၃: GitHub ကို လျှို့ဝှက်ချက်မပါဘဲ Azure သို့ sign-in လုပ်ခွင့်ပေးပါ

OpenID Connect (OIDC) သည် workflow တစ်ခုကို သက်တမ်းတို GitHub token ကို Azure token အဖြစ် လဲလှယ်ခွင့်ပေးသည်။ စကားဝှက်သိမ်းထားစရာ မလိုပါ။ Azure က **federated credential** တစ်ခုကို ယုံကြည်ပြီး၊ ဤ repository မှ ဤ subject ဖြင့်လာသော token များသည် ဤ app အဖြစ် လုပ်ဆောင်နိုင်ကြောင်း သတ်မှတ်ထားသည်။ `azure/login` action က ထို token များကို လဲလှယ်ပေးသည်။ `azd config set auth.useAzCliAuth true` ထို့နောက် azd ကို ထို Azure CLI session ကို ပြန်လည်အသုံးပြုစေသည်။

Identity ဖန်တီးရန် နည်းလမ်းနှစ်မျိုး ရှိသည်-

| | `azd pipeline config` | ကိုယ်တိုင် (portal သို့မဟုတ် `az`) |
| --- | --- | --- |
| အားထုတ်ရမှု | အပြန်အလှန်ဆောင်ရွက်ရသည့် command တစ်ခုတည်း။ | အဆင့်များ ပိုများသည်။ |
| Role များ | ပုံမှန်အားဖြင့် Contributor နှင့် User Access Administrator ကို ပေးသည်။ `--principal-role` သည် role များကို ပြောင်းလဲသည်။ | Learn တွင် ဖော်ပြထားသည့်အရာများကို သင်ပေးရမည်- **Foundry User** နှင့် **Contributor** ကို Foundry project ပေါ်တွင် ပေးပါ။ |
| Federated credential များ | Branch နှင့် pull request subject များသာ။ | အသုံးပြုသည့် subject တစ်ခုစီ၊ environment များအပါအဝင် တစ်ခုစီအတွက် တစ်ခု။ |
| Variable များ | Repository variable များကို ရေးသတ်မှတ်ပေးသည်။ | သင်ကိုယ်တိုင် ရေးသတ်မှတ်ရသည်။ |
| သင့်တော်သောနေရာ | Sandbox subscription တစ်ခုတွင် လေ့လာခြင်း။ | မျှဝေသုံးစွဲသောနှင့် production subscription များ။ |

### ဘာကို `azd pipeline config` လုပ်ဆောင်သနည်း

`azd pipeline config` သည် အပြန်အလှန်လုပ်ဆောင်ရသည်။ azd က CI တွင် no-prompt mode ကို ကိုယ်တိုင်ဖွင့်သည့်အခါတောင် ၎င်းကို `--no-prompt`ဖြင့် မလုပ်ဆောင်နိုင်ပါ။ သင့် tenant ကို ပြောင်းလဲစေသောကြောင့် ဤသင်ခန်းစာတွင် **မ** လုပ်ဆောင်ခဲ့ပါ။ အောက်ပါဖော်ပြချက်သည် command help နှင့် azd 1.40.2 source မှ ရယူထားသည်။

```bash
azd pipeline config
```

Command သည်-

1. Microsoft Entra app registration နှင့် service principal တစ်ခုကို ဖန်တီးသည် သို့မဟုတ် ပြန်လည်အသုံးပြုသည် (`--principal-id`, `--principal-name`)။
2. ၎င်းထံသို့ role များ သတ်မှတ်ပေးသည်။ ပုံမှန်အားဖြင့် သင့် subscription ပေါ်တွင် Contributor နှင့် User Access Administrator ကို ပေးသဖြင့် deployment pipeline လိုအပ်သည်ထက် များစွာပိုသည်။
3. Issuer `https://token.actions.githubusercontent.com` နှင့် audience `api://AzureADTokenExchange`ကို အသုံးပြုသော federated credential များကို ထည့်ပေါင်းသည်။ Subject များမှာ `repo:<owner>/<repo>:pull_request`၊ သင့်လက်ရှိ branch နှင့် `main`.
4. Repository **variable များကို**, secret များမဟုတ်ဘဲ သတ်မှတ်ပေးသည်- `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` နှင့် `AZURE_CLIENT_ID`။ ဤ ID များသည် credential မဟုတ်ပါ။ Secret များကို `pipeline.secrets` အတွင်းမှသာ ရရှိသည် `azure.yaml`.
5. ။ `.github/workflows/azure-dev.yml` Repository တွင် starter `id-token: write`မရှိပါက ထည့်ပေးသည်။ ၎င်းတွင် pin မလုပ်ထားဘဲ အပေါ်ဆုံးအဆင့်ရှိ

၎င်းသည် **မ** GitHub environment များအတွက် federated credential များကို ဖန်တီးပေးပါ။ ပိုဟောင်းသော azd ကို အသုံးပြုခဲ့ပြီး သင့် Bicep သို့မဟုတ် Terraform parameter များတွင် quotation mark၊ backslash သို့မဟုတ် newline များ ပါဝင်ပါက၊ အဆိုပါတန်ဖိုးများကို သိမ်းဆည်းပုံကို ဤထုတ်ဝေမှုတွင် ပြောင်းလဲထားသောကြောင့် azd 1.40.2 သို့ အဆင့်မြှင့်ပြီးနောက် ၎င်းကို ထပ်မံလုပ်ဆောင်ပါ (ထုတ်ဝေမှုမှတ်စုများကို ကြည့်ရန် [ရင်းမြစ်များ](#sources)).

မသုံးပါနှင့် `--auth-type client-credentials` ဤ pipeline အတွက်။ ၎င်းသည် သက်တမ်းရှည်သော secret တစ်ခုကို ဖန်တီးပေးပြီး၊ OIDC က ရှောင်ရှားပေးသည့်အရာမှာ အတိအကျ ထိုအရာပင်ဖြစ်သည်။

### environment credential များ ထည့်ပါ

ကြေညာထားသော job တစ်ခု `environment:` သည် OIDC subject ကို ရရှိသည် `repo:<owner>/<repo>:environment:<name>`။ Template များရှိ environment သုံးခုစလုံးတွင် ကိုယ်ပိုင် federated credential တစ်ခုစီ လိုအပ်သည်-

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

ဤအရာကို `credential-production.json`အဖြစ် သိမ်းဆည်းပြီး၊ ကိုယ်ပိုင်အမည်နှင့် subject များဖြင့် ကျန်နှစ်ခုအတွက် ထပ်လုပ်ပါ။ ဤအဆင့်ကို သင်ခန်းစာအတွက် မလုပ်ဆောင်ခဲ့ပါ-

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

ထို့နောက် code ကို deploy လုပ်ရန် Learn မှ ဖော်ပြထားသော role များကို identity အား ပေးပါ၊ **Foundry User** နှင့် **Contributor**, တို့ကို ပစ်မှတ် Foundry project တွင် သတ်မှတ်ပါ။ သတ်မှတ်မှု၏ scope ကို subscription မဟုတ်ဘဲ project အထိသာ ကန့်သတ်ပါ။ Container deployment များတွင် Azure Container Registry role များ ထပ်လိုအပ်သည်။ Production အတွက် သီးခြား Foundry project တစ်ခုနှင့် ဖြစ်နိုင်လျှင် သီးခြား identity တစ်ခုကို အသုံးပြုပါ။

## အဆင့် 4- environment များနှင့် variable များ ဖန်တီးခြင်း

ဤနေရာတွင် environment များ ဖန်တီးပါ- **Settings** > **Environments**:

| Environment | အသုံးပြုသည့်နေရာ | ကာကွယ်မှု |
| --- | --- | --- |
| `evaluation` | Pull request ၏ တိုက်ရိုက်အကဲဖြတ်မှု | မဖြစ်မနေ သုံးသပ်အတည်ပြုရမည့်သူများ။ တူညီသော repository မှ pull request တစ်ခုသည် workflow file ကို ပြင်ဆင်နိုင်သောကြောင့် ဤအတည်ပြုချက်က သုံးသပ်မထားသော code ကို Azure သို့ မရောက်စေရန် ထိန်းချုပ်ပေးသည်။ |
| `staging` | Staging သို့ deploy လုပ်ရန် | Deployment branch များ- `main` သာ။ |
| `production` | Production သို့ တင်မြှင့်ရန် | မဖြစ်မနေ သုံးသပ်အတည်ပြုရမည့်သူများ (ခြောက်ဦးအထိ), **ကိုယ်တိုင် သုံးသပ်အတည်ပြုခြင်းကို တားဆီးရန်**, deployment branch များ- `main` သာ။ |

Job တစ်ခု၏ `environment:` သည် မည်သည့် environment ၏ variable နှင့် secret များကို ဖတ်မည်ကို ဆုံးဖြတ်ပြီး၊ environment secret များကိုလည်း အတည်ပြုချက်များ အောင်မြင်ပြီးမှသာ job ထံ ရောက်ရှိစေသည်။ ထို့ကြောင့် template များသည် environment တစ်ခုစီမှ Foundry တန်ဖိုးများကို ဖတ်သည်။ ခြွင်းချက်တစ်ခုမှာ `AGENT_EVAL_ENABLED`ဖြစ်သည်- `live-eval` job ၏ `if:` ကို environment ကို မသိရသေးမီ အကဲဖြတ်သောကြောင့် ထို switch ကို **repository** variable အဖြစ် သတ်မှတ်ရမည်။

ဤ variable များကို **တစ်ခုစီ၏** environment ထဲသို့ ၎င်း၏ကိုယ်ပိုင်တန်ဖိုးများဖြင့် ထည့်ပါ။ `gh variable set` သို့မဟုတ် settings စာမျက်နှာကို အသုံးပြုပါ-

| အမည် | တန်ဖိုး |
| --- | --- |
| `AZURE_CLIENT_ID` | App registration ၏ application (client) ID။ |
| `AZURE_TENANT_ID` | သင့် Entra tenant ID။ |
| `AZURE_SUBSCRIPTION_ID` | Foundry project ပါဝင်သော subscription။ |
| `AZURE_LOCATION` | Project ၏ region၊ ဥပမာ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Project ၏ Azure resource ID၊ `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ထို project အတွင်းရှိ model deployment အမည်၊ ဥပမာ `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 agent က ရှာဖွေသည့် vector store။ |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

ထို့နောက် တိုက်ရိုက်အကဲဖြတ်မှုကို ဖွင့်ပါ။ ဤ repository variable ကို သတ်မှတ်မထားမချင်း ၎င်းသည် ပိတ်ထားသည်-

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secret များလား၊ variable များလား။

| တန်ဖိုး | သိမ်းဆည်းရန် | အကြောင်းရင်း |
| --- | --- | --- |
| Client၊ tenant နှင့် subscription ID များ | Variable (သို့မဟုတ် သင့်အဖွဲ့အစည်းက နှစ်သက်ပါက environment secret အဖြစ်) | ၎င်းတို့သည် identity ကို ခွဲခြားသတ်မှတ်ပေးသည်။ ၎င်းတို့သည် credential များ မဟုတ်ပါ- federated credential ၏ subject က မည်သူ sign in လုပ်နိုင်သည်ကို ဆုံးဖြတ်သည်။ Template များသည် `secrets.X || vars.X`ကို ဖတ်သည်၊ ထို့ကြောင့် နှစ်မျိုးစလုံး အဆင်ပြေသည်။ |
| Foundry endpoint၊ project ID၊ model အမည် | Variable | ဖွဲ့စည်းသတ်မှတ်မှု။ |
| စကားဝှက်များ၊ key များ၊ client secret များ | မည်သည့်နေရာတွင်မျှ မထားပါ။ | OIDC က ၎င်းတို့ကို ဖယ်ရှားပေးသည်။ တစ်ခုခု ထည့်ပါက environment secret အဖြစ် သိမ်းဆည်းပြီး ဘယ်တော့မှ မထုတ်ပြပါနှင့်။ |

## အဆင့် 5- Template များကို ကူးယူပြီး လိုက်လျောညီထွေ ပြင်ဆင်ခြင်း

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

Push မလုပ်မီ ဤအရာများကို ပြောင်းလဲပါ-

| နေရာ | အရာ |
| --- | --- |
| `env:` ဖိုင်တစ်ခုစီ၏ အပေါ်ပိုင်းရှိ | `AGENT_DIR`, `SERVICE` (အတွင်းရှိ service အမည် `azure.yaml`), `SMOKE_CASES`နှင့် သတ်မှတ်ထားသော version များ။ |
| `paths:` စစ်ထုတ်မှုများ | Filter များက `env`ကို ဖတ်မရသောကြောင့် literal path များကိုလည်း ပြောင်းလဲပါ။ |
| `PASS_RATE`, `MAX_ROWS` | Gate threshold နှင့် dataset အရွယ်အစား ကန့်သတ်ချက်ကို `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` နှင့် သင့်ကိုယ်ပိုင် dataset။ |

Template များရှိ action တိုင်းကို version ကို နောက်ဆုံး comment အဖြစ် ဖော်ပြထားသော full commit SHA ဖြင့် သတ်မှတ်ထားသည်။ Pin တစ်ခုစီကို ကိုယ်တိုင်စစ်ဆေးပါ။ ဤ command သည် tag က ညွှန်းထားသော commit ကို ပြသသည်-

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

အတွက် `actions/checkout` တွင် `v7.0.1` ၎င်းသည် `3d3c42e5aac5ba805825da76410c181273ba90b1`ကို ပြသသည်၊ ၎င်းသည် template များရှိ တန်ဖိုးဖြစ်သည်။

## Deploy workflow အလုပ်လုပ်ပုံ

`deploy-hosted-agent.yml` သည် `main` agent၊ smoke case သို့မဟုတ် workflow ကို ပြောင်းလဲသည့် push တစ်ခုတွင်၊ ထို့အပြင် လိုအပ်သလိုလည်း လုပ်ဆောင်သည်။ ၎င်း၏ ထိပ်ဆုံးအဆင့် `permissions` များသည် ဗလာဖြစ်သည်။ Job တစ်ခုစီသည် လိုအပ်သည့်အရာများကိုသာ တောင်းဆိုပြီး deploy job နှစ်ခုသာ `id-token: write`.

### Build နှင့် စမ်းသပ်ခြင်း

`build-test` တွင် Azure ဝင်ရောက်ခွင့် မရှိပါ။ ၎င်းသည် agent ၏ dependency များကို ထည့်သွင်းပြီး unit test များကို လုပ်ဆောင်သည် (နှင့် test မရှိပါက အောင်မြင်မှုမပြုဘဲ ရပ်တန့်သည်၊ အကြောင်းမှာ test မရှိသော pipeline သည် မည်သည့်အရာကိုမျှ gate မလုပ်နိုင်သောကြောင့်ဖြစ်သည်)ကို စစ်ဆေးအတည်ပြုသည် `smoke-cases.json` ဖြင့် `jq`ထို့နောက် လုပ်ဆောင်သည် `azd ai agent doctor --local-only` placeholder တန်ဖိုးများဖြင့်။

### Staging သို့ deploy လုပ်ခြင်း

`deploy-staging` သည် `staging` environment အတွင်း တစ်ကြိမ်လျှင် တစ်ခုစီ လုပ်ဆောင်သည် (`cancel-in-progress: false`၊ ထို့ကြောင့် run အသစ်တစ်ခုက deployment ကို အလယ်တွင် ဖြတ်တောက်မည့်အစား စောင့်ဆိုင်းသည်)။ ၎င်းသည် OIDC ဖြင့် sign in လုပ်ပြီးနောက်-

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` သည် runner အသစ်တစ်ခုတွင် လုပ်ဆောင်သောကြောင့် workflow က agent ၏ `azure.yaml` လိုအပ်သမျှတန်ဖိုးများကို သတ်မှတ်ပေးသည်- tenant၊ project endpoint နှင့် ID၊ model deployment နှင့် vector store။ Workflow သည် `show` အောက်ရှိ ဖိုင်တစ်ခုထဲသို့ output ကို ရေးသားသည် `$RUNNER_TEMP` နှင့် version နှင့် status ကိုသာ ပြသသည်။ Status သည် `active`ဖြစ်ရမည်။ ထို့နောက် smoke case များကို အတိအကျ ထို version အပေါ်တွင် လုပ်ဆောင်သည်။

Deploy မလုပ်မီ workflow သည် `azure.yaml` ကို agent ၏ `.agentignore`တွင် စာရင်းသွင်းထားကြောင်း သေချာစေသည်။ azd သည် package များကို `azure.yaml` ဖယ်ထုတ်မထားလျှင် code နှင့်အတူ ထည့်သွင်းပြီး production job သည် runner ၏ workspace အတွင်းရှိ `azure.yaml` ကို ပြင်ဆင်သည်။ ဖယ်ထုတ်မထားပါက routing ပြောင်းလဲမှုတစ်ခုက package ကို ပြောင်းလဲစေပြီး version အသစ်တစ်ခု ဖန်တီးမည်။

### Production သို့ တင်မြှင့်ခြင်း

`promote-production` သည် သုံးသပ်သူတစ်ဦးကို စောင့်ဆိုင်းသည်။ Push လုပ်ပြီး နာရီများကြာမှ သုံးသပ်သူက အတည်ပြုနိုင်သောကြောင့် job သည် guard တစ်ခုဖြင့် စတင်သည်- `main` တွင် ဤ run က build လုပ်ခဲ့သည့် commit ထက် အသစ်သော commit ရှိပါက ၎င်းသည် ရပ်တန့်သည်။ အသစ်သော run ကိုသာ အတည်ပြုပါ။ ထို့နောက်-

1. **ယခု production က ပေးနေသော version ကို ရှာဖွေပါ.** Runner အသစ်တစ်ခုတွင် agent အတွက် azd state မရှိသောကြောင့် endpoint က မည်သည့် version ကို ပေးနေသည်ကို Foundry REST API ကို မေးသည်။ 404 ဖြစ်ပါက ဤသည် ပထမဆုံး release ဖြစ်သည်။
2. **Production ကို ထို version သို့ ချိတ်ဆက်ပါ.** Version selector က အခြားသတ်မှတ်မထားလျှင် endpoint သည် နောက်ဆုံး version ကို လိုက်နာပြီး `azd deploy` သည် selector ကို `azure.yaml`တွင် သတ်မှတ်ပေးသည်။ ထို့ကြောင့် job သည် လက်ရှိ version အတွက် 100 ရာခိုင်နှုန်း rule တစ်ခုကို `azure.yaml`ထဲသို့ ရေးပြီး၊ ထို့နောက် `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ကို လုပ်ဆောင်ကာ ရလဒ်ကို `azd ai agent endpoint show "$SERVICE" -o json`ဖြင့် စစ်ဆေးသည်။ Version အသစ်တစ်ခု မဖန်တီးပါ။
3. **Candidate ကို deploy လုပ်ပါ.** `azd deploy --no-prompt` သည် version အသစ်ကို ဖန်တီးသည်။ Production သည် selector ဖြင့် သတ်မှတ်ထားသော version ကို ဆက်လက်ပေးသည်။
4. **Candidate ကို smoke test လုပ်ပါ** version သတ်မှတ်ထားသော session မှတစ်ဆင့်။ Compute လုပ်ဆောင်နေစဉ် သတ်မှတ်ထားသော session သည် candidate ပေါ်တွင် ဆက်ရှိနေသည်။ လှုပ်ရှားမှုမရှိချိန် ကန့်သတ်ချက်ပြီးနောက် (ပုံမှန်အားဖြင့် 15 မိနစ်) ၎င်းသည် endpoint ၏ version ပေါ်တွင် ပြန်လည်စတင်သည်။
5. **တင်မြှင့်ရန်.** Candidate အတွက် 100 ရာခိုင်နှုန်း rule တစ်ခု ရေးပြီး `endpoint update` ကို ထပ်မံလုပ်ဆောင်ပါ။
6. **အတည်ပြုပါ.** Session မပါဘဲ ပို့သော request အသစ်တစ်ခုသည် တင်မြှင့်ထားသော version မှ ပြန်လာရမည်။ Response က ၎င်းကို `agent_reference.version`.
7. **Client များမြင်ရသည့်အတိုင်း ထပ်မံ smoke test လုပ်ပါ**, version မပါဘဲ
8. **မအောင်မြင်ပါက ပြန်လည်ရုပ်သိမ်းရန်.** တင်မြှင့်ပြီးနောက် အဆင့်တစ်ခုခု မအောင်မြင်ပါက job သည် ယခင် version ကို ပြန်လည်သတ်မှတ်သည်။ Candidate ကို ဘယ်တော့မှ ဖျက်မည်မဟုတ်ပါ။ ကြည့်ရန် [rollback.md](rollback.md).

အသေးစိတ်အချက် သုံးချက်သည် အရေးကြီးပြီး ဤသင်ခန်းစာအတွက် replay တွင်လည်း ၎င်းတို့တစ်ခုစီကို တွေ့ရှိခဲ့သည်-

- Selector သည် literal ဖြစ်သည်။ azd သည် `${VAR}` အတွင်းရှိ `agentEndpoint`ကို အစားထိုးမပေးသောကြောင့် job သည် runner ၏ workspace အတွင်းရှိ ဖိုင်ကို ပြင်ဆင်သည်။ ထိုပြင်ဆင်မှုကို commit လုပ်မည်မဟုတ်ပါ။
- Selector သည် 100 ရာခိုင်နှုန်းရှိသော rule တစ်ခုတည်းကိုသာ လက်ခံသည်။ Rule နှစ်ခုဖြင့် ခွဲခြားသတ်မှတ်မှုကို HTTP 400 ဖြင့် ပယ်ချခဲ့သောကြောင့် template များသည် traffic အားလုံးကို version တစ်ခုတည်းသို့ လမ်းကြောင်းပြောင်းသည်။
- ပထမဆုံး release ကို gate လုပ်၍မရပါ။ သတ်မှတ်ရန် version မရှိဘဲ ပုံမှန် selector သည် နောက်ဆုံး version ကို ပေးသည်။ သို့သော် အတည်ပြုချက်နှင့် staging smoke test က ၎င်းကို ကာကွယ်ပေးဆဲဖြစ်သည်။

## အဆင့် 6- အကဲဖြတ်မှုဖြင့် pull request များကို gate လုပ်ခြင်း

`evaluate-agent.yml` တွင် job နှစ်ခု ပါဝင်သည်။

**`offline-checks`** သည် fork များအပါအဝင် pull request အားလုံးအတွက် လုပ်ဆောင်သည်။ ၎င်းသည် agent ၏ test များကို လုပ်ဆောင်ခြင်း၊ smoke case များကို စစ်ဆေးအတည်ပြုခြင်း၊ evaluation definition တွင် agent target တစ်ခုနှင့် evaluator အနည်းဆုံးတစ်ခု ရှိကြောင်း စစ်ဆေးခြင်းတို့ကို လုပ်ဆောင်ပြီး dataset ဗလာဖြစ်ပါက၊ `query`မပါသော row တစ်ခုရှိပါက သို့မဟုတ် `MAX_ROWS` row ထက် ပိုများပါက မအောင်မြင်ကြောင်း ပြသည်။ Token များကို မသုံးစွဲပါ။

**`live-eval`** အောက်ပါအခြေအနေအားလုံး မှန်ကန်မှသာ `AGENT_EVAL_ENABLED` ဖြစ်သော `true`repository variable တန်ဖိုး

1. သည် တူညီသော repository မှ လာပြီး draft မဟုတ်သည့် pull request ဖြစ်ကာ၊ ရေးသားသူသည် Dependabot မဟုတ်သည့်အခါသာ လုပ်ဆောင်သည်။ Fork နှင့် Dependabot pull request များသည် secret များနှင့် OIDC token မရရှိသောကြောင့် ၎င်းထံသို့ ဘယ်တော့မှ မရောက်ပါ။ Job သည်- **Pull request ၏ code ကို** ယာယီ agent `<agent>-pr<number>-<run id>`အမည်ဖြင့် deploy လုပ်သည် `azure.yaml`၊ runner ၏
2. မိတ္တူအတွင်း service ကို အမည်အသစ်ပေးခြင်းဖြင့်။ Pull request တစ်ခုစီသည် ကိုယ်ပိုင် code ကို စမ်းသပ်ပြီး အမှန်တကယ် agent ကို မထိပါ။
3. ယာယီ agent ကို smoke test လုပ်သည်။ စျေးသက်သာသော request ငါးခုဖြင့် evaluation က judge token များ သုံးစွဲခြင်းမပြုမီ deployment အလုပ်လုပ်ကြောင်း သက်သေပြသည်။

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Run တစ်ခုစီအတွက် သီးသန့်အမည်တစ်ခုဖြင့် evaluation ကို မှတ်ပုံတင်ပြီး စတင်ကာ စောင့်ဆိုင်းသည်- **အထောက်အထား** artifact တစ်ခုကို `evals/evidence.jq`ဖြင့် တည်ဆောက်ကာ job ထဲသို့ အကျဉ်းချုပ်ဇယားတစ်ခု ရေးသားပြီး gate မအောင်မြင်ပါက စစ်ဆေးမှုကို မအောင်မြင်စေသည်။
5. မအောင်မြင်ခြင်း သို့မဟုတ် ပယ်ဖျက်ခြင်းဖြစ်သည့်အခါတွင်ပါ အမြဲတမ်း evaluation နှင့် ယာယီ agent ကို ဖျက်သည်-

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### အောင်မြင်နှုန်း အလုပ်လုပ်ပုံ

`--fail-on "pass-rate=0.8"` သည် အောင်မြင်သော row အရေအတွက်ကို row စုစုပေါင်းဖြင့် စားသည်။ မအောင်မြင်သော၊ error ဖြစ်သော၊ ကျော်သွားသော row အားလုံးကို run အတွက် အနုတ်လက္ခဏာအဖြစ် တွက်သောကြောင့် row တစ်ခု ပျက်စီးခြင်းသည် အဖြေတစ်ခု မှားခြင်းနှင့် အလားတူ အကျိုးသက်ရောက်သည်။

ရှိသော definition သည် `evals/azure.eval.yaml` ပါဝင်သည့် built-in `builtin.relevance` evaluator ကို အသုံးပြုပြီး အဖြေတစ်ခုစီကို 1 မှ 5 အထိ အမှတ်ပေးသည်။ Score သည် evaluator ၏ threshold ကို ပြည့်မီပါက row သည် အောင်မြင်သည်။ သင် `initializationParameters.threshold`မသတ်မှတ်ထားလျှင် threshold သည် 3 ဖြစ်သည်။ Replay တွင် evaluator တစ်ခုချင်းစီအတွက် သတ်မှတ်ထားသော threshold ကို လိုက်နာကြောင်း အတည်ပြုခဲ့သည်။ Judge model သည် `MODEL_DEPLOYMENT`မှ လာသောကြောင့် run အတွက် အခြား deployment မလိုအပ်ပါ။

Replay တွင် အသေးစိတ်အချက် နှစ်ခုကြောင့် အချိန်ကုန်ခဲ့သည်-

- **Response ကို `{{sample.output_text}}`.** သို့ map လုပ်ပါ `sample.output_items`မူလ mapping သည်
- **ကို ပို့သောကြောင့် agent က hosted MCP tool ကို ခေါ်သည့် row များတွင် error ဖြစ်သည်။ Error ဖြစ်သော row များသည် အောင်မြင်နှုန်းကို လျော့ကျစေသည်။.** `azd ai eval run start` ပထမဆုံး run အတွက် ID မဟုတ်ဘဲ evaluation အမည်ကို သုံးပါ `--eval <name>` သည် `--path`နှင့် `create` ကို လိုအပ်သည်။ Runner အသစ်၏

### သည် evaluation group အသစ်တစ်ခုကို အမြဲဖန်တီးသောကြောင့် run တစ်ခုစီတွင် ကိုယ်ပိုင်အမည်ရှိပြီး ၎င်းကို ဖျက်ပစ်သည်။

ထွက်ကုဒ်များ `azure.ai.evaluations` Learn က အရည်အသွေးချို့ယွင်းမှုနှင့် လုပ်ငန်းဆောင်ရွက်မှု မအောင်မြင်မှုတို့အတွက် command သည် 1 ဖြင့် ထွက်ကြောင်း ဖော်ပြသည်။ Replay တွင် azd 1.40.2 နှင့် **2** 1.0.0-beta.2 သည် အရည်အသွေးချို့ယွင်းမှုအတွက် **1** ဖြင့်၊ လုပ်ငန်းဆောင်ရွက်မှု အမှားအတွက်

### ဖြင့် ထွက်ခဲ့သည်။ Workflow သည် သုညမဟုတ်သော ထွက်ကုဒ်မှန်သမျှကို မအောင်မြင်မှုအဖြစ် သတ်မှတ်သောကြောင့် ထိုကွာခြားချက်အပေါ် မမူတည်ပါ။ သင့်ကိုယ်ပိုင် script များလည်း ထိုနည်းတူ လုပ်ဆောင်သင့်သည်။ အထောက်အထားတွင် ပါဝင်သည့်အရာများ

မူရင်း export တွင် agent ၏ အဖြေအပြည့်အစုံ၊ report link နှင့် အသုံးပြုသူအမည် ပါဝင်သောကြောင့် workflow က ၎င်းကို မည်သည့်အခါမျှ upload မလုပ်ပါ။ `evals/evidence.jq` ခွင့်ပြုစာရင်းထဲရှိ အချက်အလက်များကိုသာ ကူးယူသည်- gate ဆက်တင်များ၊ run အခြေအနေနှင့် အရေအတွက်များ၊ token အသုံးပြုမှု၊ ထို့ပြင် row တစ်ခုချင်းစီအတွက် query၊ agent ဗားရှင်း၊ evaluator၊ score၊ threshold၊ label နှင့် စာလုံး 300 အထိ ဖြတ်ထားသော judge အကြောင်းပြချက်တို့ ဖြစ်သည်။ အကြောင်းပြချက်တွင် အဖြေထဲမှ စကားလုံးအနည်းငယ်ကို ကိုးကားထားနိုင်သောကြောင့် artifact ကို အရေးကြီးအချက်အလက်အဖြစ် သတ်မှတ်ပါ။ ၎င်းကို 14 ရက်ကြာ သိမ်းထားသည်။ မူရင်းဖိုင်များကို cleanup အဆင့်တွင် ဖျက်ပစ်သည်။

### Gate ကို ကိုယ်တိုင်စမ်းသပ်ပါ

CI ကို ယုံကြည်မီ၊ သင် deploy လုပ်ထားသော agent တွင် gate ကို စမ်းသပ်ပါ။ `evals/azure.eval.yaml` ကို ဦးတည်ထားသည် `dev-onboarding`.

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

ကို ယူပါ `<run-id>` ၏ output မှ `run start` Gate ၏ exit code ကို `--arg gate_exit`. `export.json` တွင် အဖြေအပြည့်အစုံနှင့် report link ပါဝင်သောကြောင့် git-ignored လုပ်ထားသည်။ ပြီးသွားလျှင် ဖျက်ပါ။ PowerShell တွင် `"$FOUNDRY_PROJECT_ENDPOINT"` ကို `$env:FOUNDRY_PROJECT_ENDPOINT` ဖြင့် အစားထိုးပြီး `cd lesson-13-agent-cicd\evals`.

### အခြားရွေးချယ်စရာများ (Beta)

Learn တွင်လည်း `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)ကို ဖော်ပြထားပြီး၊ ၎င်းသည် agent id များကို `name:version`အဖြစ် လက်ခံသည်။ ၎င်းသည် **Beta**, ဖြစ်ပြီး ရွေ့လျားပြောင်းလဲနိုင်သော tag ဖြစ်သည်။ ဤသင်ခန်းစာတွင် ၎င်းကို မစမ်းသပ်ခဲ့ပါ။ အသုံးပြုမည်ဆိုလျှင် ဤနေရာရှိ အခြား action များကဲ့သို့ ပြန်လည်စစ်ဆေးထားသော commit တစ်ခုတွင် pin လုပ်ပါ။

### Evals API အကြောင်း မှတ်ချက်

OpenAI Python SDK က OpenAI platform ၏ Evals API ကို ပယ်ဖျက်တော့မည်ဖြစ်ပြီး 2026 ခုနှစ် နိုဝင်ဘာ 30 ရက်တွင် ပိတ်သိမ်းမည်ဟု အသိပေးချက်တစ်ခု ပြသသည်။ ဤသင်ခန်းစာအတွက် evaluation run များသည် 2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် အောင်မြင်ဆဲဖြစ်ပြီး၊ ထိုနေ့တွင် စစ်ဆေးခဲ့သော Learn စာမျက်နှာများသည် `azd ai eval` နှင့် GitHub Action တို့ကိုလည်း ပယ်ဖျက်မှုအကြောင်း မဖော်ပြထားပါ။ ဤသင်ခန်းစာသည် `azd ai eval`ကို အသုံးပြုထားပြီး၊ pipeline များအတွက် Learn က မှတ်တမ်းတင်ထားသော နည်းလမ်းဖြစ်သည်။ [ရင်းမြစ်များ](#sources) တွင်ရှိသော Learn စာမျက်နှာများကို ပြန်လည်ဖတ်ရှုပြီးမှ ၎င်းကို အခြေခံတည်ဆောက်ပါ၊ ပြောင်းလဲမှုများကိုလည်း စောင့်ကြည့်ပါ။

## Branch ကာကွယ်မှု

ကို `main` ရှိ **Settings** > **Branches** (သို့မဟုတ် ruleset တစ်ခုတွင် ကာကွယ်ပါ):

- ပေါင်းစည်းမီ pull request တင်ရန် မဖြစ်မနေလိုအပ်စေပြီး Code Owners ထံမှ ခွင့်ပြုချက်ရရန် သတ်မှတ်ပါ။ `CODEOWNERS` အတွက် `.github/workflows/` ထည့်သွင်းပါ၊ သို့မှသာ workflow ပြောင်းလဲမှုများကို pipeline ပိုင်ရှင်များက ပြန်လည်စစ်ဆေးရန် လိုအပ်မည်။
- အခြေအနေစစ်ဆေးမှုများကို မဖြစ်မနေလိုအပ်စေပါ **အော့ဖ်လိုင်းစစ်ဆေးမှုများ** နှင့် **pull request ၏ agent ကို အကဲဖြတ်ခြင်း**.
- ပေါင်းစည်းမီ branch များကို နောက်ဆုံးအခြေအနေအထိ အပ်ဒိတ်လုပ်ထားရန် လိုအပ်စေပါ။
- force push နှင့် ဖျက်ခြင်းများကို တားမြစ်ပါ။

လိုအပ်သော job တစ်ခုက **ကျော်သွားသည်ဟု** ဖော်ပြပါက `Success` ပေါင်းစည်းမှုကို မတားဆီးပါ။ ထိုနည်းဖြင့် fork pull request များ၊ draft pull request များနှင့် သတ်မှတ်မထားသော `AGENT_EVAL_ENABLED` တို့သည် live gate ကို ကျော်သွားနိုင်သည်။ Fork မှ ပံ့ပိုးမှုများအတွက် ပြောင်းလဲမှုကို စစ်ဆေးပြီးနောက် branch ကို သင့် repository သို့ push လုပ်ပါ။ ထိုအခါ pull request သည် တူညီသော repository မှဖြစ်လာပြီး gate ကို run လုပ်နိုင်မည်။ မရှိနေသော `AGENT_EVAL_ENABLED` ကို အောင်မြင်သည်ဟု မယူဆဘဲ ပိတ်ထားသော gate ဟု သတ်မှတ်ပါ။

## ကုန်ကျစရိတ် ထိန်းချုပ်မှု

| နည်းလမ်း | Template များတွင် အသုံးပြုပုံ |
| --- | --- |
| Path filter များ | Agent၊ evaluation၊ smoke case သို့မဟုတ် workflow ဖိုင် ပြောင်းလဲသည့်အခါမှသာ workflow နှစ်ခုလုံး run လုပ်သည်။ |
| Concurrency | Evaluation သည် pull request တစ်ခုတည်းအတွက် အဟောင်း run ကို ပယ်ဖျက်သည်။ Deploy job များက တန်းစီစောင့်ဆိုင်းသောကြောင့် deployment ကို အလယ်တွင် ဘယ်တော့မျှ ဖြတ်တောက်မည်မဟုတ်ပါ။ |
| ကျော်သွားရန် စည်းမျဉ်းများ | Draft pull request၊ fork pull request နှင့် Dependabot pull request များသည် live job ကို ဘယ်တော့မျှ မစတင်ပါ။ |
| ခလုတ်တစ်ခု | Live job သည် `AGENT_EVAL_ENABLED` ဖြစ်သည်အထိ ပိတ်ထားမည် `true`. |
| Row အရေအတွက် ကန့်သတ်ချက် | `MAX_ROWS` (25) token မသုံးမီ အော့ဖ်လိုင်း job ကို ရပ်တန့်စေသည်။ |
| ဒေတာအစုငယ်များ | Row ငါးခုပါသော evaluation တစ်ခုသည် judge token 10,000 မှ 12,000 ခန့် အသုံးပြုပြီး 50 မှ 75 စက္ကန့်ကြာသည်။ |

Judge ခေါ်ဆိုမှုများသည် deployment ၏ တစ်မိနစ်လျှင် token quota ထဲမှ ရေတွက်သည်။ ထို့ကြောင့် pull request နှစ်ခုကို တစ်ပြိုင်တည်း အကဲဖြတ်ပါက deployment အသေးစားတွင် HTTP 429 ရနိုင်သည်။ ထိုသို့ဖြစ်လျှင် CI အတွက် သီးခြား deployment တစ်ခု အသုံးပြုပါ။ Cleanup အဆင့်မရောက်မီ runner ပျက်သွားပါက ယာယီ agent နှင့် evaluation တို့ ကျန်ရှိနေမည်။ ကျန်ခဲ့သောအရာများကို အခါအားလျော်စွာ ရှင်းလင်းပါ- agent များကို `<agent>-pr<number>-<run id>`ဟု အမည်ပေးထားပြီး evaluation များကို `pr<number>-<run id>-<attempt>`ဟု အမည်ပေးထားသည်။ Evaluation တစ်ခုကို ဖျက်ခြင်းသည် ၎င်းဖတ်ရှုခဲ့သော dataset ကို မဖျက်ပါ။ ဤသင်ခန်းစာ၏ command များကို ပြန်လည်လုပ်ဆောင်ပြီးနောက် `eval-data-<timestamp>` နှင့် ကိုက်ညီသော row များရှိသည့် `evals/dataset.jsonl` အမည်ရှိ dataset များသည် project ထဲတွင် ကျန်ရှိနေသဖြင့် ၎င်းတို့ကိုလည်း ရှင်းလင်းပါ (ကို ကြည့်ပါ [ရှင်းလင်းခြင်း](#clean-up))။ Pull request gate များကို အချိန်ဇယားဖြင့် ပြန်မလုပ်ပါနှင့်။ ထုတ်လုပ်ရေးပတ်ဝန်းကျင်ကို အဆက်မပြတ် အကဲဖြတ်ခြင်းသည် [သင်ခန်းစာ 12](../lesson-12-production-monitoring/README.md).

## နောက်ပြန်ပြောင်းခြင်း

`rollback.md` သည် လုပ်ငန်းဆောင်ရွက်မှုလမ်းညွှန်ဖြစ်သည်။ အတိုချုပ်ဆိုရလျှင် rollback သည် routing ပြောင်းလဲခြင်းဖြစ်ပြီး redeploy လုပ်ခြင်းမဟုတ်ပါ။ Endpoint ကို နောက်ဆုံးကောင်းမွန်ခဲ့သော ဗားရှင်းသို့ pin လုပ်ရန် `azd ai agent endpoint update`ကို အသုံးပြုပြီး မည်သည့်ဗားရှင်းက အဖြေပေးနေသည်ကို အတည်ပြုပါ။ မကောင်းသောဗားရှင်းကို အလျင်စလို မဖျက်ပါနှင့်။ ဖျက်ခြင်းသည် rollback မဟုတ်ကြောင်း Learn က ရှင်းလင်းစွာ ဖော်ပြထားသည်။

## Pipeline ကို ပိုမိုလုံခြုံအောင် ပြုလုပ်ပါ

| လုပ်ဆောင်ရန် | အကြောင်းရင်း |
| --- | --- |
| Action တစ်ခုစီကို commit SHA အပြည့်အစုံဖြင့် pin လုပ်ပြီး နောက်ဆုံးတွင် comment အဖြစ် ဗားရှင်းထည့်ပါ | Tag များသည် ပြောင်းလဲနိုင်သည်။ အန္တရာယ်ရှိလာသော tag တစ်ခုသည် သင့် pipeline တွင် သင့်ခွင့်ပြုချက်များဖြင့် run လုပ်မည်။ |
| Dependabot ကို pin များ အပ်ဒိတ်လုပ်ခွင့်ပေးပါ | အောက်ပါ snippet ကို ကြည့်ပါ။ ၎င်းသည် SHA နှင့် comment ကို အတူတကွ အပ်ဒိတ်လုပ်သည်။ |
| Action များအတွက် commit SHA အပြည့်အစုံကို မဖြစ်မနေလိုအပ်စေသော repository policy ကို ဖွင့်ပါ | ထိုအခါ platform သည် ပြန်လည်စစ်ဆေးမှုအပေါ် မမှီခိုဘဲ pin မလုပ်ထားသော action ကို ပယ်ချမည်။ |
| `permissions: {}` အပေါ်ဆုံးတွင်၊ ထို့နောက် job တစ်ခုစီအလိုက် | မတောင်းဆိုထားသောအရာကို job တစ်ခုက မရရှိပါ။ `id-token: write` Azure သို့ sign in ဝင်သော job များတွင်သာ ပေါ်လာသည်။ |
| `persist-credentials: false` checkout အဆင့်တွင် | Job ၏ token ကို checkout လုပ်ထားသော repository ထဲတွင် မထားခဲ့ပါ။ |
| ဘယ်တော့မျှ မသုံးပါနှင့် `pull_request_target` pull request မှလာသော code နှင့်အတူ | ၎င်းသည် secrets များဖြင့် run လုပ်သည်။ ဤ template များတွင် `pull_request`. |
| ဘယ်တော့မျှ မထည့်ပါနှင့် `${{ github.event.* }}` စာသားကို `run:` | အတွင်း။ ယုံကြည်စိတ်ချမရသော title နှင့် branch အမည်များသည် shell code ဖြစ်သွားနိုင်သည်။ ၎င်းတို့ကို `env:`. |
| မထုတ်ပြပါနှင့် `azd env get-values` သို့မဟုတ် မူရင်း `azd ai agent show` output ကို | ၎င်းတို့တွင် id နှင့် endpoint များ ပါဝင်သည်။ လိုအပ်သော field နှစ်ခုကိုသာ ထုတ်ပြပါ။ |
| ID များကို step `env:` ဖျောက်၍မရသော block များအတွင်း မထားပါနှင့် | GitHub သည် step တစ်ခု၏ `env:` တန်ဖိုးများကို log ၏ အပေါ်ဆုံးတွင် ပြသသည်။ ထို့ကြောင့် template များသည် run ID များကို `$RUNNER_TEMP`. |
| တွင်ရှိသော ဖိုင်များမှတစ်ဆင့် ပေးပို့သည်။ ပြောင်းလဲမှုများကို `.github/workflows/` Code Owners မှတစ်ဆင့် ပြန်လည်စစ်ဆေးပါ | တူညီသော repository မှ pull request တစ်ခုသည် Azure ဝင်ရောက်ခွင့်ရရှိသော workflow ကို ပြင်ဆင်နိုင်သည်။ `evaluation` environment ၏ ခွင့်ပြုချက်သည် ဒုတိယထိန်းချုပ်မှုဖြစ်သည်။ |

Dependabot သည် `.github/workflows/`အောက်ရှိ workflow များကိုသာ ဖတ်ရှုသောကြောင့် template များကို အရင်ကူးယူပါ။ ၎င်းကို `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## ပြဿနာဖြေရှင်းခြင်း

| လက္ခဏာ | အကြောင်းရင်း | ဖြေရှင်းနည်း |
| --- | --- | --- |
| `azure/login` ဖြင့် မအောင်မြင်သည် `AADSTS70021`ကိုက်ညီသော federated identity မှတ်တမ်း မရှိပါ | Job ၏ OIDC subject အတွက် federated credential မရှိပါ။ `environment:` ကို အသုံးပြုသော job များတွင် environment subject ရှိပြီး၊ `azd pipeline config` သည် ၎င်းတို့ကို မဖန်တီးပေးပါ။ | အတွက် credential တစ်ခု ထည့်ပါ `repo:<owner>/<repo>:environment:<name>` ([အဆင့် 3](#add-the-environment-credentials)). |
| `azure/login` ID token မရနိုင်ပါ | Job တွင် `id-token: write`. | ခွင့်ပြုချက် မရှိပါ |
| `azd deploy` ထို job အတွက်သာ permission ကို ထည့်ပါ။ `azd ai agent delete` သို့မဟုတ် (ခွင့်ပြုချက်ဆိုင်ရာ အမှားဖြင့် မအောင်မြင်သည်) | ပုံမှန်အားဖြင့် HTTP 403 | Identity တွင် project အတွက် Foundry User သို့မဟုတ် Contributor အခန်းကဏ္ဍ မရှိပါ။ |
| `azd ai agent show` Project scope တွင် role နှစ်ခုစလုံးကို သတ်မှတ်ပါ။ | `show` အသစ်ဖန်တီးထားသော azd environment တွင် မအောင်မြင်ပါ `azd deploy` က ရေးသွင်းပေးသော တန်ဖိုးများကို ဖတ်ရှုသော်လည်း runner အသစ်တွင် ၎င်းတို့ မရှိသေးပါ။ | ကို `show` ပြီးနောက် `azd deploy` တူညီသော job တွင် run လုပ်ပါ။ `azd ai agent endpoint show` environment အသစ်တွင် အလုပ်လုပ်သည်။ |
| `azd ai agent doctor` (မပါဘဲ `--local-only`) တွင် မအောင်မြင်သည် **Hosted agent များ အသက်ဝင်နေသည်** | Agent ကို ထို project သို့ မ deploy လုပ်ရသေးပါ။ | ကို run လုပ်ပါ `azd deploy`။ Pipeline သည် `--local-only` ကိုသာ အသုံးပြုပြီးမှ deploy လုပ်သည်။ |
| "ပိုသစ်သော commit တစ်ခု ရောက်လာပါက ရပ်တန့်ပါ" | သင်သည် run အဟောင်းတစ်ခုကို အတည်ပြုခဲ့သည်၊ သို့မဟုတ် ပြန်လည် run လုပ်ခဲ့သည်။ | နောက်ဆုံး run ကို အတည်ပြုပါ။ Rollback သည် pin ကို ပြန်သတ်မှတ်ခြင်းဖြစ်ပြီး run ကို ပြန်လုပ်ခြင်းမဟုတ်ပါ ([rollback.md](rollback.md)). |
| Smoke case တစ်ခုသည် `contains_any` | တွင် မအောင်မြင်ပါ | အမှန်တကယ် regression ဖြစ်ခြင်း သို့မဟုတ် စကားအသုံးအနှုန်း ပြောင်းလဲသွားခြင်း ဖြစ်နိုင်သည်။ ([Job log ထဲရှိ အဖြေကိုဖတ်ပါ၊ သင့်ကွန်ပျူတာမှ တူညီသော case ကို run လုပ်ပါ](#step-2-replay-the-smoke-cases))အဆင့် 2 |
| ၊ ထို့နောက် ညွှန်ကြားချက်များကို ပြင်ဆင်ပါ သို့မဟုတ် စကားလုံးများကို ပိုမိုကျယ်ပြန့်စွာ လက်ခံပါ။ `errored` Evaluation တွင် | row ရှိသည် | Tool-call row များအတွက် ပုံမှန် response mapping သည် အမှားဖြစ်သည်။ `response` ကို `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` သို့ map လုပ်ပါ | တွင် မအောင်မြင်သည် `--path`. | ပထမ run အတွက် evaluation အမည်နှင့် |
| လိုအပ်သည်။ Workflow ကဲ့သို့ အမည်ကို ပေးပို့ပါ။ | Gate အဆင့်သည် 2 ဖြင့် ထွက်သည် (အရည်အသွေး သတ်မှတ်ချက်ကို ချိုးဖောက်ထားသည် [ကို ကြည့်ပါ](#exit-codes)). | Job summary ဇယားကိုဖတ်ပြီး agent သို့မဟုတ် threshold ကို ပြင်ဆင်ပါ။ |
| `azd ai eval` extension အခြေအနေကို ဖတ်၍မရကြောင်း သတိပေးသည် | `delete` သည် azd project အပြင်ဘက်တွင် run လုပ်ခဲ့သည်။ ဤသတိပေးချက်ကို လျစ်လျူရှုနိုင်သည်။ | ၎င်းကို လျစ်လျူရှုပါ။ Evaluation ကို ဖျက်ပြီးကြောင်း စစ်ဆေးပါ။ |
| Evaluation သည် HTTP 429 ရရှိသည် | Judge deployment ၏ quota ကုန်သွားသည်။ | စောင့်ပြီး ပြန် run လုပ်ပါ၊ quota တိုးပါ၊ သို့မဟုတ် CI အတွက် သီးခြား deployment အသုံးပြုပါ။ |
| "စမ်းသပ်မှု မရှိပါ/test_*.py" အမှား | Agent တွင် unit test မရှိပါ။ | Test များ ထည့်ပါ။ Test မရှိသော pipeline သည် မည်သည့်အရာကိုမျှ gate မလုပ်နိုင်ပါ။ |
| ကျန်ရှိနေသော agent များကို `<agent>-pr<number>-<run id>` | ဟု အမည်ပေးထားသည် | Cleanup အဆင့် မလုပ်ဆောင်ခဲ့ပါ။ |

## ၎င်းတို့ကို Foundry portal မှ ဖျက်ပါ။

လေ့ကျင့်ရန်အတွက် အမှန်တကယ် pipeline တစ်ခု တည်ဆောက်ခဲ့ပါက သင်ဖန်တီးထားသည့်အရာများကို ဖယ်ရှားပါ-

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

ပထမ command သည် `dev-onboarding` ဝန်ဆောင်မှုက `azure.yaml` တွင် ဖော်ပြထားသော agent ကို ၎င်း၏ ဗားရှင်းအားလုံးနှင့်အတူ ဖျက်သည်။ ၎င်းကို agent folder ထဲတွင် run လုပ်ပါ။ azd သည် service အမည်ကို `azure.yaml`မှ ရှာဖွေသောကြောင့် agent အမည်သည် service အမည်နှင့် မတူပါက ပယ်ချမည်။ ဗားရှင်းတစ်ခုကို ဖျက်ရန် `--version <number>` ကို ထည့်ပါ။ `azd ai eval delete` သည် evaluation နှင့် ၎င်း၏ run များကိုသာ ဖျက်ပြီး ဖတ်ရှုခဲ့သော dataset ကို မဖျက်ပါ။ `eval-data-<timestamp>` သင့် `evals/dataset.jsonl` နှင့် ကိုက်ညီသော row များရှိသည့် အမည်ရှိ dataset များသည် project ထဲတွင် ကျန်နေမည်ဖြစ်၍ စာရင်းပြုစုကာ ၎င်းတို့ကိုလည်း ဖျက်ပါ။ Dataset command များသည် သီးခြား Beta extension မှလာပြီး `azure.ai.dataset` ဖြစ်သည်။ [သင်ခန်းစာ 9](../lesson-9-agent-optimizer/README.md#clean-up) တွင် ၎င်းကို မည်သို့ထည့်သွင်းရမည်၊ command များနှင့် prefix အလိုက် ဖျက်မီ dataset ၏ row များကို စစ်ဆေးရန် အကြောင်းရင်းတို့ကို ဖော်ပြထားသည်။ ထို့နောက် **Settings** > **Environments** ရှိ environment များ၊ `AGENT_EVAL_ENABLED` variable ကို ဖျက်ပြီး ကူးယူထားသော workflow များကို ဖယ်ရှားပါ။ App registration ကို ဖျက်ပါက ၎င်း၏ federated credential များလည်း ဖျက်သွားမည်။

## အတည်ပြုစစ်ဆေးထားသည့်အရာများ

2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် azd 1.40.2၊ `azure.ai.agents` 1.3.1 နှင့် `azure.ai.evaluations` 1.0.0-beta.2 ဖြင့် စစ်ဆေးခဲ့သည် (**Beta**).

**Live စမ်းသပ်မှု** ကို ယာယီ Microsoft Foundry project တစ်ခုတွင် workflow များ run လုပ်သည့် command များကို developer identity ဖြင့် ကိုယ်တိုင် run လုပ်၍ စမ်းသပ်ခဲ့သည်-

- သင်ခန်းစာ 4 ၏ `azure.yaml` ကို ယာယီ folder တစ်ခုတွင် အသုံးပြုပြီး `azd ai agent init --template`ဖြင့်၊ ထို့နောက် `azd deploy --no-prompt`.
- Smoke case ငါးခု (ခုလုံး အောင်မြင်ခဲ့သည်)runner script မှတစ်ဆင့် [အဆင့် 2](#step-2-replay-the-smoke-cases) နှင့် [`rollback.md`](rollback.md)တွင်ရှိသော ရိုးရိုး request အဖြစ် bash နှင့် PowerShell နှစ်မျိုးလုံးဖြင့် စမ်းသပ်ခဲ့သည်။
- Endpoint ကို ဗားရှင်းတစ်ခုသို့ pin လုပ်ခြင်း၊ ဗားရှင်းအသစ် deploy လုပ်ခြင်း၊ မြှင့်တင်သတ်မှတ်ခြင်း၊ `agent_reference.version`မှတစ်ဆင့် ဝန်ဆောင်မှုပေးနေသော ဗားရှင်းကို စစ်ဆေးခြင်း၊ rollback လုပ်ခြင်းနှင့် `azd ai agent delete --version`.
- တို့ကို စမ်းသပ်ခဲ့သည် `.agentignore` ပြောင်းလဲမှု- သင်ခန်းစာ 4 ၏ ကိုယ်ပိုင် `.agentignore`, `azd package` သည် `azure.yaml` ကို code package ထဲသို့ ထည့်သွင်းသည်။ `azure.yaml` ကို ဖယ်ထုတ်ထားသောအခါ ဗားရှင်းရွေးချယ်မှုကို ပြောင်းပြီး `azd deploy --no-prompt` ကို ထပ် run လုပ်သော်လည်း ဗားရှင်းအသစ် မဖန်တီးခဲ့ပါ။
- Evaluation gate- `create`, `run start`, `run show --wait --fail-on`, `run output export`နှင့် `delete`တို့ကို အသုံးပြုပြီး evidence filter၊ evaluator တစ်ခုချင်းစီအတွက် threshold နှင့် exit code များအပါအဝင် စမ်းသပ်ခဲ့သည်။
- Pull request တစ်ခုစီအတွက် ယာယီ agent ဖန်တီးပြီး cleanup လုပ်သည့် လုပ်ငန်းစဉ်။
- `azd ai agent doctor --local-only` (7 ခု အောင်မြင်၊ 0 ခု မအောင်မြင်၊ 8 ခု ကျော်သွားသည်).

**အော့ဖ်လိုင်းတွင် စစ်ဆေးပြီး:** `tests/test_agent_cicd.py` workflow နှစ်ခုလုံးကို parse လုပ်ပြီး pin များ၊ ခွင့်ပြုချက်များ၊ trigger များ၊ smoke test များ၊ အကဲဖြတ်မှုဖိုင်များ၊ evidence filter နှင့် ဤ README ထဲရှိ command များနှင့် flag များကို စစ်ဆေးသည်။ `actionlint` ShellCheck 1.7.12 က template နှစ်ခုစလုံးအတွက် ပြဿနာမရှိကြောင်း ဖော်ပြခဲ့သည်။

**မလုပ်ဆောင်ရသေးပါ:**

- GitHub တွင် host လုပ်ထားသော workflow run တစ်ခုဖြစ်သဖြင့် environment approval များ၊ runner မှ OIDC ဖြင့် sign-in လုပ်ခြင်း၊ အတည်ပြုချက်ကို စောင့်နေစဉ် job ၏ concurrency အပြုအမူနှင့် artifact upload တို့ကို မစမ်းသပ်ရသေးပါ။
- `azd pipeline config` နှင့် `az ad app federated-credential create`။ ၎င်းတို့၏ ရှင်းလင်းချက်များသည် help စာသားနှင့် azd source မှ ရရှိထားသည်။
- အဆိုပါ `microsoft/ai-agent-evals` လုပ်ဆောင်ချက်။
- အနည်းဆုံးလိုအပ်သော Azure role များ။ ပြန်လည်လုပ်ဆောင်မှုတွင် developer identity တစ်ခုကို အသုံးပြုခဲ့သည်။
- agent တစ်ခုကို ဖျက်လိုက်ခြင်းဖြင့် ၎င်း၏ Entra agent identity ကိုလည်း ဖယ်ရှားသလားဆိုသည်။
- staging နှင့် production အတွက် သီးခြား project များ။ ပြန်လည်လုပ်ဆောင်မှုတွင် stage နှစ်ခုလုံးအတွက် project တစ်ခုတည်းကို အသုံးပြုခဲ့သည်။

## ရင်းမြစ်များ

- [CI ကို စတင်တပ်ဆင်ပါ/Azure Developer CLI ဖြင့် host လုပ်ထားသော agent များအတွက် CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (အစမ်းကြည့်ရှုမှု)
- [CI ကို စတင်တပ်ဆင်ပါ/host လုပ်ထားသော agent အတွက် CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action တွင် evaluation ကို မည်သို့ လုပ်ဆောင်မည်နည်း](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (အစမ်းကြည့်ရှုမှု)
- [azd CLI ဖြင့် agent evaluation များကို လုပ်ဆောင်ပါ](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (အစမ်းကြည့်ရှုမှု)
- [Microsoft Foundry evaluations extension အကြောင်း အကျဉ်းချုပ်](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI ဖြင့် host လုပ်ထားသော agent များကို production သို့ မြှင့်တင်ပါ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [host လုပ်ထားသော agent များကို စီမံခန့်ခွဲပါ](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry ရှိ agent ဖွံ့ဖြိုးတိုးတက်မှု ဘဝစက်ဝန်း](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service ရှိ host လုပ်ထားသော agent များ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [မော်ဒယ်များ အနားယူမည့် အချိန်ဇယား](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect ဖြင့် GitHub Actions မှ Azure သို့ အတည်ပြုဝင်ရောက်ပါ](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI/CD pipeline များအတွက် Azure Developer CLI ပံ့ပိုးမှုကို လေ့လာပါ/CD pipeline များ](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 ထုတ်ဝေမှု မှတ်စုများ](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect ဖြင့် လုံခြုံရေးကို ပိုမိုခိုင်မာစေခြင်းအကြောင်း](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [deployment အတွက် environment များကို စီမံခန့်ခွဲခြင်း](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [လုံခြုံစွာ အသုံးပြုရန် ကိုးကားချက်](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot ဖြင့် သင်၏ action များကို နောက်ဆုံးအခြေအနေတွင် ထားရှိခြင်း](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [job လုပ်ဆောင်မှုကို ထိန်းချုပ်ရန် condition များကို အသုံးပြုခြင်း](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) နှင့် [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## နောက်တစ်ဆင့်များ

- ထုတ်ဝေပြီးနောက် agent ကို စောင့်ကြည့်ပါ- [သင်ခန်းစာ 12: production စောင့်ကြည့်ခြင်း](../lesson-12-production-monitoring/README.md).
- နောက်ထုတ်ဝေမှုမတိုင်မီ trace များကို အသုံးပြုပြီး agent ကို တိုးတက်ကောင်းမွန်အောင် လုပ်ပါ- [သင်ခန်းစာ 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- agent အတွက် အချိန်ဇယားအတိုင်း လုပ်ဆောင်ရမည့်အလုပ်များကို လုပ်ဆောင်ပါ- [သင်ခန်းစာ 10: routines](../lesson-10-routines/README.md).
- agent ကို မှတ်ဉာဏ်နှင့် ကျွမ်းကျင်မှုများ ပေးပါ- [သင်ခန်းစာ 14: မှတ်ဉာဏ်နှင့် ကျွမ်းကျင်မှုများ](../lesson-14-memory-and-skills/README.md).
- deployment ကိုယ်တိုင်ကို ပြန်လည်သုံးသပ်ပါ- [သင်ခန်းစာ 4](../lesson-4-agentdeployment/README.md) နှင့် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->