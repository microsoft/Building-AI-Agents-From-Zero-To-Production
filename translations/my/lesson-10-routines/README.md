# သင်ခန်းစာ 10: routine များဖြင့် agent များကို အချိန်ဇယားအတိုင်း သို့မဟုတ် ဖြစ်ရပ်တစ်ခုဖြစ်ပေါ်သည့်အခါ လုပ်ဆောင်စေခြင်း (အစမ်းကြည့်ရှုမှု)

> **အစမ်းကြည့်ရှုမှု.** Routines နှင့် `azd ai routine` extension ကို အစမ်းကြည့်ရှုနေဆဲဖြစ်ပြီး ပြောင်းလဲနိုင်ပါသည်။ ဤသင်ခန်းစာကို 2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် Microsoft Learn နှင့် လက်ရှိဝန်ဆောင်မှုတို့ဖြင့် စစ်ဆေးထားပါသည် (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ယခုအချိန်အထိ agent တစ်ခုကို သင်ကိုယ်တိုင် စတင်လုပ်ဆောင်စေခဲ့သည်။ **routine** trigger တစ်ခုဖြစ်ပေါ်သည့်အခါ Microsoft Foundry က သင့်အစား agent တစ်ခုကို ခေါ်ယူလုပ်ဆောင်စေပါသည်။ အချိန်တစ်ခုတွင်ဖြစ်စေ၊ cron အချိန်ဇယားအတိုင်းဖြစ်စေ၊ ဖြစ်ရပ်တစ်ခုရောက်လာသည့်အခါဖြစ်စေ ဖြစ်နိုင်ပါသည်။ ဤသင်ခန်းစာတွင် “standup digest” agent အသေးစားတစ်ခုကို တည်ဆောက်ပြီး၊ တစ်ကြိမ်သုံး routine နှင့် cron routine တစ်ခုမှတစ်ဆင့် လုပ်ဆောင်ကာ၊ လုပ်ဆောင်မှုများကို စစ်ဆေးပြီး အားလုံးကို ဖျက်ပစ်မည်။

## စစ်ဆေးအတည်ပြုထားသည့်အရာများ

| အပိုင်း | အခြေအနေ |
|------|--------|
| အော့ဖ်လိုင်းစမ်းသပ်မှုများ (`tests/test_routines.py`): YAML schema၊ cron အနည်းဆုံးကန့်သတ်ချက်၊ helper logic၊ README ညွှန်ကြားချက်များ၊ identifier များမပါဝင်ခြင်း | စက်တွင်းတွင် အောင်မြင်သည်။ CI က pull request တိုင်းတွင် ၎င်းတို့ကို လုပ်ဆောင်သည် |
| Python SDK ဖြင့် agent နှင့် routine များဖန်တီးခြင်း၊ တစ်ကြိမ်သုံး routine နှင့် `*/5` cron routine တို့သည် တစ်ခုစီ trigger ဖြစ်ပြီး ပြီးဆုံးခဲ့သည်။ `enable`, `disable`, `dispatch`, `list`, `delete` | 2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် တိုက်ရိုက်လုပ်ဆောင်ထားသည် |
| `azd ai routine create --file`, `show`, `delete` | တိုက်ရိုက်လုပ်ဆောင်မှု။ `list` routine များရှိနေသော်လည်း “No routines found” ဟု ပြန်ပေးခဲ့သည်။ SDK ကို အသုံးပြု၍ `list` (ကြည့်ရန် [ပြဿနာဖြေရှင်းခြင်း](#troubleshooting)) |
| routine လုပ်ဆောင်မှုအတွက် agent ၏ပြန်ကြားချက်ကို ဖတ်ရှုခြင်း | **အတည်မပြုရသေးပါ.** လုပ်ဆောင်မှုမှတ်တမ်းတွင် `response_id`ပါဝင်သော်လည်း ကျွန်ုပ်တို့၏စမ်းသပ်မှုတွင် Responses API မှ ရယူသောအခါ 404 ပြန်ပေးခဲ့သည် |
| ဖြစ်ရပ် trigger များ (`github_issue`, Teams `custom`) | **မလုပ်ဆောင်ရသေးပါ.** ၎င်းတို့အတွက် GitHub သို့မဟုတ် Teams ချိတ်ဆက်မှုလိုအပ်ပြီး၊ Learn မှ အချက်အလက်များကိုသာ ဖော်ပြထားသည် |
| `azd ai routine update`, နှင့် `create` ဖြင့် `--trigger/--at/--time-zone` အလံများ | **တိုက်ရိုက်မစမ်းသပ်ရသေးပါ** |

## သင်ယူရမည့်ရည်မှန်းချက်များ

- routine ဆိုသည်မှာ ဘာလဲ၊ ဘာမဟုတ်ဘူးလဲဆိုသည်ကို ရှင်းပြပါ။
- trigger တစ်ခုကို ရွေးချယ်ပါ (တစ်ကြိမ်သုံး၊ ထပ်တလဲလဲ၊ ဖြစ်ရပ်) နှင့် ၎င်း၏ကန့်သတ်ချက်များကို လိုက်နာပါ။
- routine တစ်ခုကို YAML ဖိုင်အဖြစ်ရေးသားပါ၊ သို့မဟုတ် command line သို့မဟုတ် Python မှ ဖန်တီးပါ။
- လုပ်ဆောင်မှုမှတ်တမ်းကို ဖတ်ရှုပြီး routine တစ်ခုကို ခေတ္တရပ်တန့်ကာ **ဖျက်ပစ်ပါ** သို့မှသာ token များကုန်ကျမှုကို ရပ်တန့်နိုင်မည်။

## လိုအပ်ချက်များ

- သင်ခန်းစာ 1–2 (prompt agent တစ်ခု) နှင့် hosted အခြေအနေအတွက် [သင်ခန်းစာ 4](../lesson-4-agentdeployment/README.md) နှင့် [သင်ခန်းစာ 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry project တစ်ခုတွင် `gpt-5.1` deployment တစ်ခုရှိရမည်၊ [ပံ့ပိုးထားသော region](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West၊ Switzerland West၊ Japan West၊ UAE North သို့မဟုတ် Norway East မဟုတ်ရပါ).
- project တွင် **Foundry User** role (သို့မဟုတ် ပိုမြင့်သောအခွင့်အရေး) ရှိရမည်။
- Python 3.12 နှင့်အထက်၊ Azure CLI (`az login`) နှင့် routines extension ပါသော Azure Developer CLI (`azd`) တို့ လိုအပ်သည်။ `azd ext install azure.ai.routines`.

> **ကုန်ကျစရိတ်.** routine တစ်ခုသည် သင်ဖျက်ပစ်သည်အထိ ဆက်လက်လုပ်ဆောင်ပြီး၊ လုပ်ဆောင်မှုတိုင်းတွင် model ကို run လုပ်သည်။ သင်ဖန်တီးသော routine အားလုံးကို ဖျက်ပစ်ပါ။ [ရှင်းလင်းခြင်း](#clean-up) အပိုင်းကို နောက်ဆုံးမှမဟုတ်ဘဲ အစကတည်းက စိတ်ထဲထားပါ။

## 1. routine ဆိုသည်မှာ ဘာလဲ

routine ဆိုသည်မှာ သိမ်းဆည်းထားသော စည်းမျဉ်းတစ်ခုဖြစ်သည်။ **trigger တစ်ခု** နှင့် **လုပ်ဆောင်ချက်တစ်ခု**. trigger ဖြစ်ပေါ်သောအခါ Foundry သည် သိမ်းဆည်းထားသည့် input ကို အသုံးပြု၍ သင့် agent ကို ခေါ်ဆိုသည်။ routine သည် အောက်ပါတို့ မဟုတ်ပါ။

| ၎င်းသည် မဟုတ်ပါ | အကြောင်းရင်း |
|-----------|-----|
| တစ်ခု [A2A](../lesson-7-multi-agent-a2a/README.md) ခေါ်ဆိုမှု | A2A ဆိုသည်မှာ သင်စောင့်နေစဉ် agent တစ်ခုက အခြား agent တစ်ခုကို ခေါ်ဆိုခြင်းဖြစ်သည်။ routine တွင် ခေါ်ဆိုသူမရှိပါ။ နောက်ပိုင်းတွင် platform က ခေါ်ဆိုသူဖြစ်သည်။ |
| သင့်စက်ပေါ်ရှိ CI job သို့မဟုတ် cron | ၎င်းသည် Foundry တွင် agent ၏ identity ကို အသုံးပြုပြီး၊ သင့် laptop ပိတ်ထားသည့်အခါတွင်ပင် လုပ်ဆောင်သည်။ |
| hosted agent ၏ ကိုယ်ပိုင် loop | hosted agent တစ်ခုသည် ခေါ်ဆိုသောအခါ သင့် code ကို run လုပ်သည်။ routine က *ဘယ်အချိန်* ခေါ်ဆိုရမည်ကို ဆုံးဖြတ်သည်။ hosted agent အတွက်သာ ရနိုင်သော reminder tool က agent ကိုယ်တိုင် အချိန်ဇယားသတ်မှတ်နိုင်စေသည်။ |

### Trigger များ

| Trigger `type` | ဖြစ်ပေါ်ချိန် | ကန့်သတ်ချက်များ |
|----------------|-------|--------|
| `schedule` | field 5 ခုပါ cron expression အတိုင်း | လုပ်ဆောင်မှုများကြား အနည်းဆုံး 5 မိနစ်ခြားရမည် (ဝန်ဆောင်မှုက ပယ်ချသည် `*/2 * * * *`); `time_zone` လိုအပ်သည် (IANA သို့မဟုတ် Windows အမည်) |
| `timer` | UTC offset ပါသော ISO 8601 အချိန်တွင် တစ်ကြိမ် | တစ်ကြိမ်သာလုပ်ဆောင်ပြီး ထပ်မလုပ်ပါ |
| `github_issue` | issue တစ်ခု ဖွင့်သောအခါ သို့မဟုတ် ပိတ်သောအခါ | GitHub ချိတ်ဆက်မှု၊ owner၊ repository နှင့် `issue_event` |
| `custom` (Teams) | channel မက်ဆေ့ချ်အသစ်တစ်ခုတွင် | Teams ချိတ်ဆက်မှုနှင့် channel အသေးစိတ်များ လိုအပ်သည် |

### လုပ်ဆောင်ချက်၊ input နှင့် identity

- လုပ်ဆောင်ချက်မှာ `invoke_agent_responses_api` (Responses protocol) သို့မဟုတ် `invoke_agent_invocations_api`ဖြစ်သည်။ target ကို အောက်ပါတို့ထဲမှ တစ်ခုတည်းဖြင့် အတိအကျ သတ်မှတ်ပါ `agent_name` သို့မဟုတ် `agent_endpoint_id`ဖြင့် သတ်မှတ်ပါ။ Prompt agent နှင့် hosted agent များ အလုပ်လုပ်သော်လည်း workflow agent များ အလုပ်မလုပ်ပါ။
- `input` သည် agent လက်ခံရရှိမည့်အရာဖြစ်သည်။ ဖြစ်ရပ် trigger များအတွက် event payload က ၎င်းကို အစားထိုးသည်။
- ပုံမှန်အားဖြင့် routine သည် **agent ၏ identity**. `authorization.identity: creator` ကို အသုံးပြု၍ run လုပ်သည်။ သင်အနေဖြင့် routine ဖန်တီးသည့်အချိန်တွင်သာ ၎င်းကို သတ်မှတ်နိုင်သည်။
- မအောင်မြင်သော dispatch များကို (အကြိမ် 5 ကြိမ်အထိ)ပြန်လည်ကြိုးစားသည်။ agent endpoint က 2xx status ဖြင့် ခေါ်ဆိုမှုကို လက်ခံလိုက်သည့်အခါ run ကို ပြီးဆုံးပြီဟု သတ်မှတ်သည်။ agent ၏အလုပ်ပြီးဆုံးသည့်အချိန်တွင် မဟုတ်ပါ။

### YAML ဖိုင်လား၊ command line လား။

| အသုံးပြုပါ | အသုံးပြုသင့်သည့်အချိန် |
|-----|------|
| YAML ဖိုင် (`--file`သို့မဟုတ် `manage_routines.py create FILE`) | ပြန်လည်စစ်ဆေးနိုင်၊ ထပ်မံလုပ်ဆောင်နိုင်ပြီး source control တွင် သိမ်းထားနိုင်သည် |
| အလံများ (`azd ai routine create --trigger ...`) | အမြန်စမ်းသပ်မှုတစ်ခု |

**field အမည်များသည် tool အလိုက် ကွဲပြားသည်.** ရှိ ဖိုင်များသည် [`routines/`](../../../lesson-10-routines/routines) camelCase အမည်များကို အသုံးပြုသည် `azd` မျှော်လင့်ထားသည် (`cronExpression`, `timeZone`, `agentName`). `azd` ပယ်ချခဲ့သည် snake_case တွင် `--file` ကျွန်ုပ်တို့၏စမ်းသပ်မှုတွင်။ REST API နှင့် Python SDK တို့သည် snake_case (`cron_expression`)ကို အသုံးပြုသောကြောင့် `manage_routines.py` သည် သင့်အတွက် ပြောင်းလဲပေးသည်။

## 2. ပစ်မှတ် agent ကို ဖန်တီးပါ

နမူနာ agent တွင် ညွှန်ကြားချက်များသာ ပါဝင်သည်။ မှတ်စုအချို့ကို အချက်သုံးချက်ပါသော standup digest အဖြစ် ပြောင်းပေးသည်။ endpoint ကို သတ်မှတ်ပြီးနောက် ဖန်တီးပါ။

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

## 3. မပို့ဘဲ routine ကို အစမ်းကြည့်ပါ

`--dry-run` ဖိုင်ကို အတည်ပြုစစ်ဆေးပြီး (cron အနည်းဆုံးကန့်သတ်ချက်၊ အချိန်ဇုန်၊ trigger တစ်ခု၊ agent field တစ်ခု) တို့ကို ပြသသည်။ မည်သည့်အရာကိုမျှ ဖန်တီးမည်မဟုတ်ပါ။

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ယခုမှ ငါးမိနစ်အကြာတွင် တစ်ကြိမ်လုပ်ဆောင်ပါ

`--run-in-minutes` ဖိုင်ရှိ placeholder ရက်စွဲကို UTC အချိန်ဖြင့် “ယခုအချိန်မှ မိနစ် N အကြာ” ဟု အစားထိုးပေးသည်။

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

ဖန်တီးပြီးနောက် ချက်ချင်း `runs` လုပ်ဆောင်မှုတစ်ခုကို ပြသပြီးဖြစ်ကာ `Running` အဆင့်မှာ `queued`ဖြစ်သည်။ သတ်မှတ်ထားသောအချိန်ကျော်သွားပြီးနောက် ထပ်မံလုပ်ဆောင်ပါ။ ၎င်းသည် `Finished` / `completed`ဖြစ်လာပြီး `attempt_source` `timer_delivery`တစ်ခု၊ `response_id` တစ်ခုနှင့် `task_id`တစ်ခု ပါဝင်လာသည်။ ကျွန်ုပ်တို့၏စမ်းသပ်မှုတွင် run သည် trigger အချိန်ပြီးနောက် တစ်စက္ကန့်ခန့်အကြာတွင် ပြီးဆုံးခဲ့သည်။

အသုံးပြု၍ routine တစ်ခုကို လိုအပ်သည့်အချိန်တွင် စတင်လုပ်ဆောင်ပါ `dispatch`။ input သည် ဤ run အတွက်သာ သက်ရောက်သည်။

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. အချိန်ဇယားအတိုင်းလုပ်ဆောင်ပြီးနောက် ခေတ္တရပ်ပါ

အလုပ်လုပ်ရက်များအတွက် routine ကို ဖန်တီး၊ စာရင်းပြုစုပြီး၊ ထို့နောက် ပိတ်ပြီး ပြန်ဖွင့်ပါ။ ပိတ်ထားသော routine သည် မည်သည့်အခါမျှ မလုပ်ဆောင်ပါ။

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

ဖိုင်နှစ်ခုတွင် `*.disabled.yaml` ဖြင့် ဖန်တီးထားသော routine များကို ပြသသည် `enabled: false`: သောကြာနေ့အပတ်ချုပ်တစ်ခုနှင့်၊ `authorization.identity: creator`ကို အသုံးပြုထားသည့် နောက်တစ်ခုဖြစ်သည်။ ၎င်းတို့ကို ပိတ်ထားလျက်ဖန်တီးပြီး၊ `show`ဖြင့် ဖတ်ရှုကာ၊ လုပ်ဆောင်စေလိုသည့်အခါမှသာ ဖွင့်ပါ။

## 6. အလားတူလုပ်ဆောင်ရန် `azd`

`azd` သည် တူညီသောဖိုင်များကို ဖတ်ရှုသည်။ command များအတွက် project endpoint (`-p`သို့မဟုတ် `azd ai project set`) နှင့် လက်မှတ်ထိုးဝင်ထားသော `az` session လိုအပ်သည်။ စက်နှေးသည့်အခါ Azure CLI token ကို cache လုပ်ထားသည်အထိ ပထမခေါ်ဆိုမှုတွင် sign-in error ဖြစ်နိုင်သည်။ `az account get-access-token` ကို တစ်ကြိမ်လုပ်ဆောင်ပြီး ပြန်ကြိုးစားပါ။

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

အလံများကို အမြန်စမ်းသပ်မှုများအတွက် အသုံးပြုသည်၊ ဥပမာ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`။ trigger အမျိုးအစား၊ action အမျိုးအစားနှင့် dispatch identity တို့ကို ဖန်တီးချိန်တွင်သာ သတ်မှတ်နိုင်သည်။ `update` သည် ကျန်အရာများကို ပြောင်းလဲပေးသည်။ `azd ai routine create --help` အပြည့်အစုံကို ကြည့်ရန် လုပ်ဆောင်ပါ။

## ရှင်းလင်းခြင်း

အရင်ဆုံး ဖျက်ပါ **routine များကို၊ ထို့နောက် agent ကို**. ကျန်ခဲ့သော routine သည် မရှိတော့သော agent ကို ဆက်လက်ခေါ်ယူနေမည်၊ သို့မဟုတ် agent ရှိနေပါက token များကို ဆက်လက်ကုန်ကျစေမည်။ မဖန်တီးခဲ့သည့်အမည်များအတွက် “not found” ဟုသာ ပြသမည်။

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

`list` agent ကို မဖျက်မီ သင့်ပိုင်အရာများ မကျန်တော့ကြောင်း ပြသသင့်သည်။

## အော့ဖ်လိုင်းအပိုင်းများကို စမ်းသပ်ပါ

repository root မှ `python -m unittest discover -v -s tests -p test_routines.py`။ Azure အသုံးပြုခွင့် မလိုအပ်ပါ။

## ပြဿနာဖြေရှင်းခြင်း

| လက္ခဏာ | အကြောင်းရင်းနှင့် ဖြေရှင်းနည်း |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron ကြားကာလသည် 5 မိနစ်အောက်ဖြစ်သည်။ အသုံးပြုပါ `*/5` သို့မဟုတ် ပိုရှည်သောကြားကာလကို သတ်မှတ်ပါ။ |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | သင်သည် `azd` ဖန်တီးရန် command ကို snake_case ဖိုင်ဖြင့် ပေးခဲ့သည်။ camelCase ကို သုံးပါ၊ သို့မဟုတ် ၎င်းကို ဖန်တီးပါ `manage_routines.py`. |
| `azd` သည် `AzureDeveloperCLICredential: exit status 1` | နှေးကွေးနေသော `az` token ရယူမှုကြောင့် ဖြစ်သည်။ `az account get-access-token` ကို တစ်ကြိမ်လုပ်ဆောင်ပြီး ပြန်ကြိုးစားပါ။ |
| `azd ai routine list` က “No routines found” ဟု ပြသည် | ဝန်ဆောင်မှုတွင် routine များရှိနေသည့်အချိန် 1.0.0 တွင် ကြုံတွေ့ခဲ့သည်။ အသုံးပြုပါ `python manage_routines.py list`. |
| တစ်ကြိမ်သုံး routine သည် မည်သည့်အခါမျှ မလုပ်ဆောင်ပါ | `at` သည် အတိတ်အချိန်ဖြစ်နေခြင်း၊ UTC offset မပါခြင်း သို့မဟုတ် routine ပိတ်ထားခြင်းတို့ကြောင့် ဖြစ်နိုင်သည်။ |
| run ၏ `response_id` | ကို ရယူသည့်အခါ 404 ဖြစ်သည်။ ကျွန်ုပ်တို့၏စမ်းသပ်မှုတွင် ကြုံတွေ့ခဲ့သည်။ run မှတ်တမ်းကို `runs` မှ ဖတ်ပါ။ |
| ခွင့်ပြုချက်ဆိုင်ရာ အမှား | project တွင် Foundry User သို့မဟုတ် ပိုမြင့်သောအခွင့်အရေး လိုအပ်သည်။ |

## နောက်တစ်ဆင့်များ

- routine run များ၊ ကုန်ကျစရိတ်နှင့် မအောင်မြင်မှုများကို စောင့်ကြည့်ပါ [သင်ခန်းစာ 12: ထုတ်လုပ်မှုစောင့်ကြည့်ခြင်း](../lesson-12-production-monitoring/README.md).
- agent-to-agent ခေါ်ဆိုမှုများနှင့် နှိုင်းယှဉ်ပါ [သင်ခန်းစာ 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ရင်းမြစ်များ

- [routines ဖြင့် agent များကို လုပ်ဆောင်စေခြင်း (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [hosted agent များအတွက် Reminder tool (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->