# သင်ခန်းစာ 10: routines ဖြင့် အေးဂျင့်များကို သတ်မှတ်အချိန်ဇယား သို့မဟုတ် ဖြစ်ရပ်တစ်ခုအပေါ် လုပ်ဆောင်စေခြင်း (အစမ်းကြည့်ရှုမှု)

> **အစမ်းကြည့်ရှုမှု.** Routines နှင့် `azd ai routine` extension တို့ကို အစမ်းကြည့်ရှုနိုင်ပြီး ပြောင်းလဲနိုင်ပါသည်။ ဤသင်ခန်းစာကို Microsoft Learn နှင့် တိုက်ရိုက်ဝန်ဆောင်မှုဖြင့် 2026 ခုနှစ် ဒီဇင်ဘာလ 10 ရက်နေ့တွင် စစ်ဆေးထားသည် (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ယခုအထိ အေးဂျင့်တစ်ခုစီကို သင်ကိုယ်တိုင် စတင်လုပ်ဆောင်စေခဲ့သည်။ **routine** သည် trigger တစ်ခု ဖြစ်ပေါ်သောအခါ—သတ်မှတ်အချိန်တွင်၊ cron အချိန်ဇယားအတိုင်း သို့မဟုတ် ဖြစ်ရပ်တစ်ခု ရောက်လာသောအခါ—Microsoft Foundry ကိုယ်စား အေးဂျင့်တစ်ခုကို လုပ်ဆောင်စေရန် ညွှန်ကြားပေးသည်။ ဤသင်ခန်းစာတွင် "standup digest" အေးဂျင့်ငယ်တစ်ခု တည်ဆောက်ပြီး တစ်ကြိမ်သုံး routine နှင့် cron routine တို့မှတစ်ဆင့် လုပ်ဆောင်စေကာ လုပ်ဆောင်မှုများကို စစ်ဆေးပြီး အားလုံးကို ဖျက်ပစ်မည်။

## အတည်ပြုစစ်ဆေးထားသည့်အရာများ

| အပိုင်း | အခြေအနေ |
|------|--------|
| အော့ဖ်လိုင်းစမ်းသပ်မှုများ (`tests/test_routines.py`): YAML schema၊ cron အနည်းဆုံးကြားကာလ၊ helper logic၊ README ညွှန်ကြားချက်များ၊ identifier များမပါဝင်မှု | စက်တွင်းတွင် အောင်မြင်သည်။ CI က pull request တိုင်းတွင် ၎င်းတို့ကို လုပ်ဆောင်စစ်ဆေးသည် |
| Python SDK ကို အသုံးပြု၍ အေးဂျင့်နှင့် routines များ ဖန်တီးခြင်း။ တစ်ကြိမ်သုံး routine နှင့် `*/5` cron routine တို့ တစ်ခုစီ အလုပ်လုပ်ပြီး ပြီးဆုံးခဲ့သည်။ `enable`, `disable`, `dispatch`, `list`, `delete` | 2026 ခုနှစ် ဒီဇင်ဘာလ 10 ရက်နေ့တွင် တိုက်ရိုက်လုပ်ဆောင်စစ်ဆေးထားသည် |
| `azd ai routine create --file`, `show`, `delete` | တိုက်ရိုက်လုပ်ဆောင်စစ်ဆေးမှု။ `list` routines ရှိနေသော်လည်း "No routines found" ဟု ပြန်ပေးခဲ့သည်။ SDK ကို အသုံးပြုပါ `list` (ကြည့်ရန် [ပြဿနာဖြေရှင်းခြင်း](#troubleshooting)) |
| routine လုပ်ဆောင်မှုတစ်ခုအတွက် အေးဂျင့်၏အဖြေကို ဖတ်ခြင်း | **အတည်မပြုရသေး.** လုပ်ဆောင်မှုမှတ်တမ်းတွင် `response_id`ပါရှိသော်လည်း ကျွန်ုပ်တို့ စမ်းသပ်ရာတွင် Responses API မှ ရယူသောအခါ 404 ပြန်လာခဲ့သည် |
| ဖြစ်ရပ် trigger များ (`github_issue`, Teams `custom`) | **မလုပ်ဆောင်ရသေး.** ၎င်းတို့အတွက် GitHub သို့မဟုတ် Teams ချိတ်ဆက်မှု လိုအပ်ပြီး Learn ကိုသာ ကိုးကားဖော်ပြထားသည် |
| `azd ai routine update`, နှင့် `create` ဖြင့် `--trigger/--at/--time-zone` အလံများ | **တိုက်ရိုက်စစ်ဆေးမထားပါ** |

## သင်ယူရမည့် ရည်မှန်းချက်များ

- routine ဆိုသည်မှာ ဘာလဲ၊ ဘာမဟုတ်လဲ ရှင်းပြပါ။
- trigger တစ်ခုကို ရွေးချယ်ပါ (တစ်ကြိမ်သုံး၊ ထပ်တလဲလဲ၊ ဖြစ်ရပ်) နှင့် ၎င်း၏ကန့်သတ်ချက်များကို လိုက်နာပါ။
- routine တစ်ခုကို YAML ဖိုင်အဖြစ် ရေးသားပါ၊ သို့မဟုတ် command line သို့မဟုတ် Python မှ ဖန်တီးပါ။
- လုပ်ဆောင်မှုမှတ်တမ်းကို ဖတ်ပါ၊ routine တစ်ခုကို ခေတ္တရပ်ပါ၊ **ဖျက်ပါ** သို့မှသာ token များ သုံးစွဲခြင်း ရပ်တန့်မည်။

## လိုအပ်ချက်များ

- သင်ခန်းစာ 1-2 (prompt အေးဂျင့်တစ်ခု) နှင့် hosted အသုံးပြုမှုအတွက် [သင်ခန်းစာ 4](../lesson-4-agentdeployment/README.md) နှင့် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry ပရောဂျက်တစ်ခုနှင့် `gpt-5.1` deployment တစ်ခု၊ [ပံ့ပိုးထားသော ဒေသ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West၊ Switzerland West၊ Japan West၊ UAE North သို့မဟုတ် Norway East မဟုတ်ရပါ).
- ပရောဂျက်တွင် **Foundry User** ရာထူး (သို့မဟုတ် ထို့ထက်မြင့်သော) ခွင့်ပြုချက်။
- Python 3.12+၊ Azure CLI (`az login`) နှင့် Azure Developer CLI (`azd`) routines extension ပါဝင်သော: `azd ext install azure.ai.routines`.

> **ကုန်ကျစရိတ်.** routine တစ်ခုကို ဖျက်မပစ်မချင်း အကြိမ်တိုင်း အလုပ်လုပ်နေမည်ဖြစ်ပြီး အကြိမ်တိုင်းတွင် မော်ဒယ်ကို လုပ်ဆောင်စေသည်။ သင်ဖန်တီးထားသော routine တိုင်းကို ဖျက်ပါ။ [ရှင်းလင်းခြင်း](#clean-up) အပိုင်းကို နောက်ဆုံးမှမဟုတ်ဘဲ အရင်ဆုံး စိတ်ထဲထားပါ။

## 1. routine ဆိုသည်မှာ ဘာလဲ

routine ဆိုသည်မှာ သိမ်းဆည်းထားသော စည်းမျဉ်းတစ်ခုဖြစ်သည်- **trigger တစ်ခု** နှင့် **လုပ်ဆောင်ချက်တစ်ခု**. trigger အလုပ်လုပ်သောအခါ Foundry သည် သင်သိမ်းဆည်းထားသော input ဖြင့် အေးဂျင့်ကို ခေါ်ယူသည်။ routine သည် အောက်ပါတို့ မဟုတ်ပါ-

| မဟုတ်သောအရာ | အကြောင်းရင်း |
|-----------|-----|
| တစ်ခု [A2A](../lesson-7-multi-agent-a2a/README.md) ခေါ်ဆိုမှု | A2A ဆိုသည်မှာ သင်စောင့်နေစဉ် အေးဂျင့်တစ်ခုက အခြားအေးဂျင့်တစ်ခုကို ခေါ်ဆိုခြင်းဖြစ်သည်။ routine တွင် ခေါ်ဆိုသူမရှိပါ။ နောက်ပိုင်းတွင် ပလက်ဖောင်းက ခေါ်ဆိုသူဖြစ်သည်။ |
| သင့်စက်ရှိ CI job သို့မဟုတ် cron | ၎င်းသည် သင့်လက်ပ်တော့ပိတ်ထားချိန်တွင်ပင် အေးဂျင့်၏အထောက်အထားကို အသုံးပြု၍ Foundry တွင် လုပ်ဆောင်သည်။ |
| hosted agent ၏ ကိုယ်ပိုင် loop | hosted agent ကို ခေါ်သောအခါ သင့်ကုဒ်ကို လုပ်ဆောင်သည်။ routine က ၎င်းကို ခေါ်ဆိုမည့် *အချိန်* ကို ဆုံးဖြတ်သည်။ hosted-agent-only reminder tool ကသာ အေးဂျင့်တစ်ခုကို ကိုယ်တိုင်အချိန်ဇယားဆွဲစေသည်။ |

### Trigger များ

| Trigger `type` | အလုပ်လုပ်ပုံ | ကန့်သတ်ချက်များ |
|----------------|-------|--------|
| `schedule` | 5-field cron expression တစ်ခုဖြင့် | လုပ်ဆောင်မှုများကြား အနည်းဆုံး 5 မိနစ် (ဝန်ဆောင်မှုက ပယ်ချသည် `*/2 * * * *`); `time_zone` လိုအပ်သော (IANA သို့မဟုတ် Windows အမည်) |
| `timer` | UTC offset ပါသော ISO 8601 အချိန်တစ်ခုတွင် တစ်ကြိမ် | တစ်ကြိမ်သာ လုပ်ဆောင်သည်။ ထပ်မလုပ်ပါ |
| `github_issue` | issue တစ်ခု ဖွင့်သောအခါ သို့မဟုတ် ပိတ်သောအခါ | GitHub ချိတ်ဆက်မှု၊ owner၊ repository နှင့် `issue_event` |
| `custom` (Teams) | ချန်နယ်မက်ဆေ့ချ်အသစ်တစ်ခု ရောက်လာသောအခါ | Teams ချိတ်ဆက်မှုနှင့် ချန်နယ်အသေးစိတ် လိုအပ်သည် |

### လုပ်ဆောင်ချက်၊ input နှင့် အထောက်အထား

- လုပ်ဆောင်ချက်မှာ `invoke_agent_responses_api` (Responses protocol) သို့မဟုတ် `invoke_agent_invocations_api`ဖြစ်သည်။ ပစ်မှတ်ကို အောက်ပါတို့အနက် တစ်ခုတည်းဖြင့် အတိအကျ သတ်မှတ်ပါ- `agent_name` သို့မဟုတ် `agent_endpoint_id`။ Prompt နှင့် hosted အေးဂျင့်များ အလုပ်လုပ်သော်လည်း workflow အေးဂျင့်များ မလုပ်ပါ။
- `input` သည် အေးဂျင့် လက်ခံရရှိမည့်အရာဖြစ်သည်။ ဖြစ်ရပ် trigger များအတွက် ဖြစ်ရပ် payload က ၎င်းကို အစားထိုးသည်။
- ပုံမှန်အားဖြင့် routine သည် **အေးဂျင့်၏အထောက်အထား**. `authorization.identity: creator` အဖြစ် လုပ်ဆောင်သော်လည်း routine ဖန်တီးသည့်အချိန်တွင်သာ ၎င်းကို သင်သတ်မှတ်နိုင်သည်။
- မအောင်မြင်သော dispatch များကို (အကြိမ်ရေ 5 ကြိမ်အထိ)ပြန်လည်ကြိုးစားသည်။ အေးဂျင့်က ၎င်း၏အလုပ် ပြီးဆုံးသည့်အချိန်တွင်မဟုတ်ဘဲ 2xx status ဖြင့် အေးဂျင့် endpoint က ခေါ်ဆိုမှုကို လက်ခံသည့်အခါ လုပ်ဆောင်မှုကို ပြီးစီးကြောင်း သတ်မှတ်သည်။

### YAML ဖိုင်လား၊ command line လား။

| အသုံးပြုရန် | အသုံးပြုသည့်အချိန် |
|-----|------|
| YAML ဖိုင် (`--file`, သို့မဟုတ် `manage_routines.py create FILE`) | ပြန်လည်စစ်ဆေးနိုင်၊ ထပ်မံလုပ်ဆောင်နိုင်ပြီး source control တွင် ထည့်သွင်းနိုင်သည် |
| အလံများ (`azd ai routine create --trigger ...`) | အမြန်စမ်းသပ်မှုတစ်ခု |

**ကိရိယာအလိုက် field အမည်များ ကွဲပြားသည်.** ရှိ ဖိုင်များသည် [`routines/`](../../../lesson-10-routines/routines) camelCase အမည်များကို အသုံးပြုသည် `azd` က မျှော်လင့်ထားသည် (`cronExpression`, `timeZone`, `agentName`). `azd` ပယ်ချခံခဲ့ရသည် snake_case တွင် `--file` ကျွန်ုပ်တို့ စမ်းသပ်ရာ၌။ REST API နှင့် Python SDK တို့က snake_case (`cron_expression`)ကို အသုံးပြုသောကြောင့် `manage_routines.py` သင့်အတွက် ပြောင်းလဲပေးသည်။

## 2. ပစ်မှတ်အေးဂျင့်ကို ဖန်တီးပါ

နမူနာအေးဂျင့်တွင် ညွှန်ကြားချက်များသာ ပါဝင်သည်- မှတ်စုအနည်းငယ်ကို အချက်သုံးချက်ပါ standup digest အဖြစ် ပြောင်းပေးသည်။ endpoint ကို သတ်မှတ်ပြီးနောက် ၎င်းကို ဖန်တီးပါ။

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. မပို့ဘဲ routine ကို အစမ်းကြည့်ရှုပါ

`--dry-run` ဖိုင်ကို အတည်ပြုစစ်ဆေးပြီး (cron အနည်းဆုံးကြားကာလ၊ အချိန်ဇုန်၊ trigger တစ်ခု၊ agent field တစ်ခု) ကို စစ်ဆေးကာ SDK body ကို ပုံနှိပ်ပြသည်။ မည်သည့်အရာမျှ ဖန်တီးမထားပါ။

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ယခုမှ ငါးမိနစ်အကြာတွင် တစ်ကြိမ်လုပ်ဆောင်ပါ

`--run-in-minutes` ဖိုင်ရှိ placeholder ရက်စွဲကို UTC အချိန်အရ "ယခုအချိန်မှ N မိနစ်အကြာ" ဖြင့် အစားထိုးသည်။

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

ဖန်တီးပြီးချင်း၊ `runs` လုပ်ဆောင်မှုတစ်ခုကို ပြသနေပြီး၊ `Running` အဆင့် `queued`တွင် ရှိသည်။ သတ်မှတ်ချိန်ကျော်ပြီးနောက် ထပ်မံလုပ်ဆောင်ကြည့်ပါ။ ထိုအခါ ၎င်းသည် `Finished` / `completed`ဖြစ်လာပြီး၊ `attempt_source` `timer_delivery`တစ်ခု၊ `response_id` တစ်ခုနှင့် `task_id`ပါဝင်မည်။ ကျွန်ုပ်တို့ စမ်းသပ်ရာတွင် လုပ်ဆောင်မှုသည် trigger အချိန်ပြီးနောက် တစ်စက္ကန့်ခန့်အကြာတွင် ပြီးဆုံးခဲ့သည်။

အသုံးပြု၍ routine တစ်ခုကို လိုအပ်သလို အချိန်မရွေး လုပ်ဆောင်ပါ `dispatch`။ input သည် ဤလုပ်ဆောင်မှုအတွက်သာ သက်ရောက်သည်-

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. အချိန်ဇယားအတိုင်း လုပ်ဆောင်ပြီး ခေတ္တရပ်ပါ

အပတ်ရက်များအတွက် routine ကို ဖန်တီးပြီး စာရင်းပြကာ၊ ထို့နောက် ပိတ်ပြီး ပြန်ဖွင့်ပါ။ ပိတ်ထားသော routine သည် မည်သည့်အခါမျှ အလုပ်မလုပ်ပါ။

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

နှစ်ခုသော `*.disabled.yaml` ဖိုင်များတွင် `enabled: false`ဖြင့် ဖန်တီးထားသော routines များကို ပြထားသည်- သောကြာနေ့အပတ်ချုပ်တစ်ခုနှင့်၊ `authorization.identity: creator`ကို အသုံးပြုသော တစ်ခု။ ၎င်းတို့ကို ပိတ်ထားသည့်အခြေအနေဖြင့် ဖန်တီးပြီး `show`ဖြင့် ဖတ်ရှုပါ။ လိုအပ်သည့်အခါမှသာ ဖွင့်ပါ။

## 6. အလားတူကို `azd`

`azd` က အဆိုပါဖိုင်များကို ဖတ်ရှုသည်။ ဤ command များအတွက် project endpoint (`-p`, သို့မဟုတ် `azd ai project set`) နှင့် အကောင့်ဝင်ထားသော `az` session လိုအပ်သည်။ စက်နှေးနေပါက Azure CLI token ကို cache လုပ်ပြီးသည်အထိ ပထမဆုံးခေါ်ဆိုမှုသည် အကောင့်ဝင်ခြင်းဆိုင်ရာ အမှားဖြင့် မအောင်မြင်နိုင်သည်။ `az account get-access-token` တစ်ကြိမ်လုပ်ဆောင်ပြီး ပြန်ကြိုးစားပါ။

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

အလံများသည် အမြန်စမ်းသပ်မှုများအတွက် ဖြစ်သည်။ ဥပမာ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`။ trigger အမျိုးအစား၊ လုပ်ဆောင်ချက်အမျိုးအစားနှင့် dispatch identity တို့ကို ဖန်တီးချိန်တွင်သာ သတ်မှတ်နိုင်သည်။ `update` က ကျန်အရာများကို ပြောင်းလဲပေးသည်။ အပြည့်အစုံစာရင်းအတွက် `azd ai routine create --help` ကို လုပ်ဆောင်ပါ။

## ရှင်းလင်းခြင်း

အရင်ဆုံး ဖျက်ပါ **routines များကို၊ ထို့နောက် အေးဂျင့်ကို**. ကျန်ရစ်သော routine တစ်ခုသည် မရှိတော့သော အေးဂျင့်ထံ ဆက်လက်အလုပ်လုပ်နေနိုင်ပြီး၊ အေးဂျင့်ရှိနေပါက token များကို ဆက်လက်သုံးစွဲနိုင်သည်။ မဖန်တီးဖြစ်ခဲ့သော အမည်များအတွက် "not found" ဟုသာ ပြသည်။

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` အေးဂျင့်ကို မဖျက်မီ သင့်ပိုင်ပစ္စည်းများ မရှိကြောင်း ပြသသင့်သည်။

## အော့ဖ်လိုင်းအပိုင်းများကို စမ်းသပ်ပါ

repository ၏ root မှ- `python -m unittest discover -v -s tests -p test_routines.py`. Azure အသုံးပြုခွင့် မလိုအပ်ပါ။

## ပြဿနာဖြေရှင်းခြင်း

| လက္ခဏာ | အကြောင်းရင်းနှင့် ဖြေရှင်းနည်း |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron ကြားကာလသည် 5 မိနစ်အောက်ဖြစ်သည်။ `*/5` သို့မဟုတ် ထို့ထက်နှေးအောင် အသုံးပြုပါ။ |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | သင်သည် `azd` ဖန်တီးရန် command ကို snake_case ဖိုင် ပေးခဲ့သည်။ camelCase ကို အသုံးပြုပါ၊ သို့မဟုတ် ၎င်းကို `manage_routines.py`. |
| `azd` ဖြင့် ဖန်တီးပါ။ `AzureDeveloperCLICredential: exit status 1` | နှေးကွေးသော `az` token ရယူမှု။ `az account get-access-token` တစ်ကြိမ်လုပ်ဆောင်ပြီးနောက် ပြန်ကြိုးစားပါ။ |
| `azd ai routine list` "No routines found" ဟု ပြသည် | ဝန်ဆောင်မှုတွင် routines ရှိနေစဉ် 1.0.0 တွင် တွေ့ရှိခဲ့သည်။ အသုံးပြုပါ `python manage_routines.py list`. |
| တစ်ကြိမ်သုံး routine သည် အလုပ်မလုပ်ပါ | `at` သည် အတိတ်အချိန်ဖြစ်နေခြင်း၊ UTC offset မပါခြင်း သို့မဟုတ် routine ကို ပိတ်ထားခြင်း ဖြစ်နိုင်သည်။ |
| လုပ်ဆောင်မှုတစ်ခု၏ `response_id` | ကို ရယူရာတွင် 404 `runs` ကျွန်ုပ်တို့၏စမ်းသပ်မှုတွင် တွေ့ခဲ့သည်။ လုပ်ဆောင်မှုမှတ်တမ်းကို ဤနေရာမှ ဖတ်ပါ |
| အစား။ | ပရောဂျက်တွင် Foundry User သို့မဟုတ် ထို့ထက်မြင့်သော ခွင့်ပြုချက် လိုအပ်သည်။ |

## နောက်တစ်ဆင့်များ

- routine လုပ်ဆောင်မှုများ၊ ကုန်ကျစရိတ်နှင့် မအောင်မြင်မှုများကို စောင့်ကြည့်ရန် [သင်ခန်းစာ 12: ထုတ်လုပ်ရေးစောင့်ကြည့်ခြင်း](../lesson-12-production-monitoring/README.md).
- အေးဂျင့်အချင်းချင်း ခေါ်ဆိုမှုများနှင့် နှိုင်းယှဉ်ရန် [သင်ခန်းစာ 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ရင်းမြစ်များ

- [routines ဖြင့် အေးဂျင့်များကို လုပ်ဆောင်စေခြင်း (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [hosted agents အတွက် Reminder tool (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->