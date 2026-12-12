# သင်ခန်းစာ 12: ထုတ်လုပ်မှုပတ်ဝန်းကျင်ရှိ agent များကို စောင့်ကြည့်ခြင်း (tracing, KQL, စဉ်ဆက်မပြတ် အကဲဖြတ်ခြင်း)

> **အခြေအနေ:** 2026 ဒီဇင်ဘာ 10 ရက်တွင် စစ်ဆေးခဲ့သည်။ Server-side tracing ကို ယေဘုယျအသုံးပြုနိုင်ပြီဖြစ်ပြီး client-side
> tracing၊ စဉ်ဆက်မပြတ် အကဲဖြတ်ခြင်းနှင့် Evaluation Alerts တို့မှာ **(အစမ်းသုံး)**. လုပ်ဆောင်ခဲ့သော အဆင့်များ
> တိုက်ရိုက်အသုံးပြုနေသော Microsoft Foundry ပရောဂျက်တွင် စမ်းသပ်ခဲ့သည့်အရာများကို **အတည်ပြုထားသည့်အရာများ**.

[သင်ခန်းစာ 3](../lesson-3-agent-evals/README.md) တွင် agent တစ်ခုကို စတင်မဖြန့်ချိမီ အကဲဖြတ်နည်းနှင့်
စောင့်ကြည့်နိုင်မှုကို မိတ်ဆက်ခဲ့သည်။ ဤသင်ခန်းစာတွင် **စတင်ဖြန့်ချိပြီးနောက်**: အမှန်တကယ်အသုံးပြုသူများ ကြုံတွေ့ရသည့်အရာများ၊ မည်မျှမြန်ဆန်ပြီး ကုန်ကျစရိတ်မည်မျှရှိသည်၊ အရည်အသွေးကျဆင်းလာခြင်းရှိမရှိတို့ကို
မှတ်တမ်းများကို ကိုယ်တိုင်ဖတ်ရှုစရာမလိုဘဲ သိရှိနိုင်ပုံကို လေ့လာမည်။

## သင်ယူရမည့်အကြောင်းအရာများ

- workspace အခြေပြု **Application Insights** ရင်းမြစ်ကို Foundry ပရောဂျက်တစ်ခုနှင့် ချိတ်ဆက်ပြီး agent လုပ်ဆောင်မှုတိုင်းအတွက် trace များထုတ်ပေးစေခြင်း။
- ထည့်သွင်းခြင်း **client-side tracing** (အစမ်းသုံး) သင့်ကိုယ်ပိုင်ကုဒ်နှင့် agent လုပ်ဆောင်မှုတို့က trace ID တစ်ခုတည်းကို မျှဝေစေရန်။
- တယ်လီမီတာကို **KQL**: ဖြင့် မေးမြန်းပြီး လတ်တလောလုပ်ဆောင်မှုများ၊ latency ရာခိုင်နှုန်းအဆင့်များ၊ အမှားနှုန်း၊ token အသုံးပြုမှုနှင့် ကုန်ကျစရိတ်တို့ကို ကြည့်ရှုခြင်း။
- ချိတ်ဆက်ခြင်း **စဉ်ဆက်မပြတ် အကဲဖြတ်မှုစည်းမျဉ်း** (အစမ်းသုံး) တိုက်ရိုက်တုံ့ပြန်မှုအချို့ကို အလိုအလျောက် အမှတ်ပေးစေပြီး ရလဒ်များကို ဖတ်ရှုခြင်း။
- ဘာလုပ်သည်ကို `azd ai agent monitor` လုပ်ဆောင်သည် (hosted agent များအတွက်သာ) နှင့် သတိပေးချက်များကို မည်သည့်နေရာတွင် အသုံးပြုသည်ကို သိရှိခြင်း။

## ကြိုတင်လိုအပ်ချက်များ

- သင်ခန်းစာ 1–3 ပြီးထားပြီး `gpt-5.1` deployment ပါဝင်သော `az login` Microsoft Foundry ပရောဂျက်တစ်ခု ပြီးစီးထားရန်။
- Python 3.12 နှင့်အထက်၊ `pip install -r requirements.txt` repository ၏ root တွင် ရှိရမည်ဖြစ်ပြီး၊ ထို့အပြင်
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights ရင်းမြစ်နှင့် Log Analytics workspace ဖန်တီးခွင့်၊ **Log Analytics Reader**
  မေးမြန်းမှုများ လုပ်ဆောင်ရန် ၎င်းတို့တွင် ရှိရမည်ဖြစ်ပြီး၊ **Foundry User** ပရောဂျက်၏ managed identity အတွက် (အကဲဖြတ်မှုစည်းမျဉ်းများက လိုအပ်သည်).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` placeholder များကို ဖြည့်သွင်းရန်။

## 1. Application Insights ကို ပရောဂျက်နှင့် ချိတ်ဆက်ခြင်း

Log Analytics workspace နှင့် workspace အခြေပြု Application Insights ရင်းမြစ်တစ်ခု ဖန်တီးပြီး ချိတ်ဆက်ပါ-
Foundry ပေါ်တယ်တွင် **Operate > Admin** (သို့မဟုတ် **Build > Agents > Traces**) သို့ သွားပြီး **ချိတ်ဆက်ရန်** ကို ရွေးချယ်ကာ
Application Insights ရင်းမြစ်တစ်ခုကို ရွေးပါ။ Prompt နှင့် hosted agent များအတွက် server-side trace များသည် အလိုအလျောက် ပို့ဆောင်လာမည်ဖြစ်ပြီး၊
ကုဒ်ထည့်ရန် မလိုပါ။

ပေါ်တယ်တွင် တစ်ချက်နှိပ်ရုံဖြင့် ပြုလုပ်နိုင်သည်။ Script ဖြင့်လုပ်ရန် ရင်းမြစ်များကို ဖန်တီးပါ `az`၊ ထို့နောက် ပရောဂျက်
အမျိုးအစားရှိ ချိတ်ဆက်မှုတစ်ခုကို ထည့်ပါ `AppInsights` (ဤချိတ်ဆက်မှုသည် ARM တွင် ပရောဂျက်၏ အောက်ခံတစ်ခုဖြစ်သည်):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

ချိတ်ဆက်မှု string ကို `.env` ထဲတွင် `APPLICATIONINSIGHTS_CONNECTION_STRING` အဖြစ်၊ component ၏ ARM ID ကို
`APPINSIGHTS_RESOURCE_ID`အဖြစ် ထည့်ပါ။ App Insights ရင်းမြစ်ကို ဖန်တီးသည့်အခါ *Failure Anomalies* smart-detector
သတိပေးချက်စည်းမျဉ်းတစ်ခုလည်း သင့် resource group ထဲတွင် ဖန်တီးပေးသည်။ ၎င်းကို [ရှင်းလင်းခြင်း](#clean-up).

## 2. Agent ဖန်တီးပြီး trace များ ထုတ်ပေးခြင်း

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (client-side tracing၊ **အစမ်းသုံး**) သည် Azure Monitor exporter ကို စီစဉ်ပေးပြီး
ပရောဂျက်၏ Responses endpoint မှတစ်ဆင့် မေးခွန်းသုံးခု မေးကာ **Trace ID**. တစ်ခုကို ပြသသည်။ တောင်းဆိုမှုများကို
project endpoint မှတစ်ဆင့် ပို့ရမည်ဖြစ်ပြီး၊ `agent_reference`မဟုတ်ပါက စဉ်ဆက်မပြတ် အကဲဖြတ်မှုက ၎င်းတို့ကို မမြင်နိုင်ပါ။
Prompt များနှင့် အဖြေများကို **မ** သင် `--record-content`ကို ဖြည့်သွင်းထားမှသာ မှတ်တမ်းတင်မည်။ ၎င်းကို ဖွံ့ဖြိုးတိုးတက်ရေးကာလတွင်သာ အသုံးပြုပါ။
`--entra-auth` connection-string key အစား သင့် Entra identity ကို အသုံးပြုပြီး export လုပ်သည် (တိုက်ရိုက်စမ်းသပ်အတည်ပြုထားခြင်း မရှိပါ).

တယ်လီမီတာများ Application Insights တွင် ပေါ်လာရန် မိနစ်အနည်းငယ် ကြာနိုင်သည်။ တစ်ကြိမ်စောင့်ပြီးနောက် မေးမြန်းပါ။ Application Insights ကို
ချိတ်ဆက်ပြီးနောက် service က server-side span များကို ၎င်းထံ စတင်ပို့ရန် မိနစ်အနည်းငယ် ကြာနိုင်သည်-
တိုက်ရိုက်စစ်ဆေးမှုတွင် ချိတ်ဆက်ပြီးချင်း ပို့ခဲ့သည့် ပထမဆုံးလုပ်ဆောင်မှုသုံးခု၌ client-side span များသာ ပါဝင်ခဲ့ပြီး၊
နောက်ပိုင်း ပို့သည့်လုပ်ဆောင်မှုများတွင် နှစ်မျိုးစလုံး ပါဝင်ခဲ့သည်။ Server-side span များ မပေါ်ပါက ခဏစောင့်ပြီးနောက် မေးခွန်းများ ထပ်ပို့ပါ။

## 3. KQL ဖြင့် တယ်လီမီတာကို မေးမြန်းခြင်း

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

အထက်ပါစျေးနှုန်းများသည် ဥပမာအတွက်သာဖြစ်သည်။ Foundry စျေးနှုန်းစာမျက်နှာရှိ လက်ရှိကိန်းဂဏန်းများကို အသုံးပြုပါ။
Agent span များသည် `dependencies` ဇယားထဲသို့ ရောက်ရှိသည်။ မေးမြန်းမှုများတွင် အသုံးပြုသည့် အကွက်များကို တိုက်ရိုက်လုပ်ဆောင်မှုတစ်ခုတွင် တွေ့ရှိခဲ့သည်-

| ရှိ အကွက် `customDimensions` | အဓိပ္ပာယ် |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | မည်သည့် agent နှင့် မည်သည့်ဗားရှင်းက span ကို ထုတ်ပေးခဲ့သည် |
| `gen_ai.request.model`, `gen_ai.response.model` | တောင်းဆိုထားသည့် မော်ဒယ်နှင့် အဖြေပေးခဲ့သည့် မော်ဒယ် (တုံ့ပြန်မှုတွင် ရက်စွဲနောက်ဆက်တွဲ ပါဝင်သည်) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | မော်ဒယ်ခေါ်ဆိုမှုတစ်ခုစီအတွက် token အရေအတွက်၊ `chat` span များတွင် |
| `gen_ai.conversation.id`, `gen_ai.response.id` | trace တစ်ခုကို စကားဝိုင်းတစ်ခု သို့မဟုတ် တုံ့ပြန်မှုတစ်ခုနှင့် ချိတ်ဆက်ပါ |

လူအများ အံ့အားသင့်စေတတ်သည့် အချက်နှစ်ချက်-

- **လုပ်ဆောင်မှုတစ်ခုစီသည် နှစ်ကြိမ်ပေါ်လာသည်.** Service က `invoke_agent <name>:<version>` ကို ထုတ်ပေးပြီး client-side tracing သုံးထားပါက
  သင့် process က `invoke_agent <name>`ကို ထုတ်ပေးသည်။ Service span တွင် `gen_ai.agent.version`ပါဝင်သည်။ လုပ်ဆောင်မှု၊ ပမာဏနှင့်
  အမှားဆိုင်ရာ မေးမြန်းမှုများတွင် လုပ်ဆောင်မှုတစ်ခုကို တစ်ကြိမ်သာ ရေတွက်နိုင်ရန် ထိုတစ်ခုကိုသာ ယူသည်။
- **မော်ဒယ်အမည်များတွင် ရက်စွဲနောက်ဆက်တွဲ ပါဝင်သည်** (ဥပမာ `gpt-5.1-2025-11-13`)ဖြစ်သည်။ ထို့ကြောင့် deployment အမည်ဖြင့်မဟုတ်ဘဲ မော်ဒယ်အလိုက် အုပ်စုဖွဲ့ပါ။

တိုက်ရိုက်လုပ်ဆောင်မှုတွင် တွေ့ရှိခဲ့သည် (မေးခွန်း 3 ခု): `chat` p50 သည် 1.7 စက္ကန့်ခန့်၊ service `invoke_agent` p50 သည် 2.5 စက္ကန့်ခန့်၊ နှင့်
input token 266 ခုနှင့် output token 505 ခု ဖြစ်သည်။ အမှားတစ်ခုမျှ မဖြစ်ခဲ့သောကြောင့် အမှားမေးမြန်းမှုတွင် အတန်းများ ပြန်မရခဲ့ပါ။ Tool-call
အမှားမေးမြန်းမှုများ (`execute_tool`) ကိုလည်း အလားတူ ရေးသားထားသော်လည်း **တိုက်ရိုက်စမ်းသပ်အတည်ပြုထားခြင်း မရှိပါ**: ဒီမို agent တွင် tool များ မပါရှိပါ။

## 4. စဉ်ဆက်မပြတ် အကဲဖြတ်မှုဖြင့် တိုက်ရိုက်အသုံးပြုမှုကို အမှတ်ပေးခြင်း (အစမ်းသုံး)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

စည်းမျဉ်းသည် `responseCompleted`တွင် အလုပ်လုပ်ပြီး တုံ့ပြန်မှုများ၏ ရာခိုင်နှုန်းတစ်ခုကို နမူနာယူကာ (`--sampling-rate`) ဖြင့် ကုန်ကျစရိတ်ကို ကန့်သတ်သည်
`--max-hourly-runs` (service ၏ ပုံမှန်တန်ဖိုးမှာ တစ်နာရီလျှင် လုပ်ဆောင်မှု 100 ခု ဖြစ်သည်)။ နမူနာယူထားသည့် တုံ့ပြန်မှုတစ်ခုစီသည် အကဲဖြတ်မှု
တစ်ခုဖြစ်လာပြီး အကဲဖြတ်သူများက အမှတ်ပေးသည် (ပုံမှန်အားဖြင့် relevance၊ task adherence၊ violence)တို့ဖြင့် အမှတ်ပေးသည်။ တိုက်ရိုက်အသုံးပြုမှုတွင် နမူနာယူနှုန်း နိမ့်နိမ့်ထားပါ။
တစ်ခု `scheduled` variant (`--interval-hours`, `--max-traces`) သည် လတ်တလော trace များကို အချိန်ဇယားအတိုင်း အမှတ်ပေးသည်။ ၎င်းသည်
**အစမ်းသုံး** ဖြစ်ပြီး **တိုက်ရိုက်စမ်းသပ်အတည်ပြုထားခြင်း မရှိပါ**.

တိုက်ရိုက်ရလဒ်- တုံ့ပြန်မှုသုံးခုမှ ပြီးစီးသည့် လုပ်ဆောင်မှုသုံးခု ရရှိခဲ့သည်။ Agent က မှန်ကန်စွာ
ငြင်းဆိုခဲ့သည့် မသက်ဆိုင်သော တောင်းဆိုမှုသည် relevance တွင် 1.0 ရရှိပြီး သတ်မှတ်ချက်မပြည့်မီခဲ့သည်။ ထို့ကြောင့် မလုပ်ဆောင်မီ အမှားများကို ဖတ်ရှုရန်
သတိပေးချက်တစ်ခုဖြစ်သည်။ ငြင်းဆိုခြင်းသည် မှန်ကန်သော အပြုအမူ ဖြစ်နိုင်သည်။

**မည်သည့် API ကို အသုံးပြုသနည်း။?** ဤသင်တန်းတွင် `openai_client.evals.create` နှင့် `project_client.evaluation_rules.create_or_update`
ကို အသုံးပြုသည်၊ အကြောင်းမှာ ယနေ့တွင် Learn ၏ စဉ်ဆက်မပြတ် အကဲဖြတ်မှုစာမျက်နှာက အဲဒါကို မှတ်တမ်းပြုထားသောကြောင့် ဖြစ်သည်။ OpenAI SDK က
`DeprecationWarning` Evals API သည် အသုံးပြုမှုရပ်ဆိုင်းထားကြောင်း သတိပေးချက်ကို ပြသပြီး Learn တွင်လည်း ၎င်းကို ဖော်ပြထားခြင်းမရှိပါ။ စာမျက်နှာကို
ဤအပေါ် အခြေခံ၍ တည်ဆောက်ခြင်းမပြုမီ ပြန်လည်စစ်ဆေးပါ။ ဤသင်ခန်းစာတွင် အစားထိုးနည်းလမ်းကို ခန့်မှန်းမထားပါ။

## 5. တိုက်ရိုက်မှတ်တမ်းများကို `azd ai agent monitor`

ဖြင့် ကြည့်ရှုခြင်း **hosted** agent တစ်ခုအတွက် (သင်ခန်းစာ 4၊ 5 နှင့် 8 တွင်) container log များကို stream လုပ်နိုင်သည်-

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ဤသင်ခန်းစာရှိ prompt agent အတွက် အလုပ်မလုပ်ပါ။ Flag များကို `azd ai agent monitor
--help` (azd agents 1.3.1) နှင့် တိုက်ဆိုင်စစ်ဆေးခဲ့သော်လည်း command ကို **တိုက်ရိုက်စမ်းသပ်အတည်ပြုထားခြင်း မရှိပါ**.

## 6. သတိပေးချက်များနှင့် ဒက်ရှ်ဘုတ် (နောက်တစ်ဆင့်)

Application Insights ဖန်တီးသည့်အခါ *Failure Anomalies* သတိပေးချက်စည်းမျဉ်းတစ်ခုလည်း ဖန်တီးပေးသည်မှလွဲ၍ တိုက်ရိုက်စမ်းသပ်အတည်ပြုထားခြင်း မရှိပါ။
Foundry ၏ **Build > Agents > Monitor** တဘ်တွင် ထပ်တလဲလဲ အကဲဖြတ်မှုများ၊ အချိန်ဇယားဖြင့် red teaming ပြုလုပ်ခြင်း (အစမ်းသုံး)
နှင့် Evaluation Alerts (အစမ်းသုံး)တို့ကို ပြသသည်။ သင့်ကိုယ်ပိုင် KQL ပေါ်တွင် Azure Monitor သတိပေးချက်စည်းမျဉ်းများ၊ (ဥပမာ အမှားနှုန်းသည်
သတ်မှတ်ချက်တစ်ခုကို ကျော်လွန်ခြင်း) တို့သည် နောက်တစ်ဆင့်ဖြစ်သည်။ ၎င်းတို့ကို `kql_queries.py`.

## အတည်ပြုထားသည့်အရာများ

2026 ဒီဇင်ဘာ 10 ရက်တွင် azd agents 1.3.1၊ azure-ai-projects 2.11.0၊
azure-monitor-opentelemetry 1.8.12၊ azure-monitor-query 2.0.0 နှင့် openai 3.63.0 တို့ဖြင့် တိုက်ရိုက်ပရောဂျက်တစ်ခုတွင် အတည်ပြုခဲ့သည်-
ရင်းမြစ်များနှင့် ပရောဂျက်ချိတ်ဆက်မှုကို ဖန်တီးခြင်း၊ `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` နှင့် `errors` တွင် နောက်ဆုံး filter ထည့်ခြင်း `gen_ai.agent.version`တို့ကို စစ်ဆေးခဲ့သည်
span အမျိုးအစားနှစ်မျိုးစလုံး၏ မူရင်းအရေအတွက်နှင့် တိုက်ဆိုင်စစ်ဆေးခြင်း၊ `trace`, `latency` နှင့် `tokens` အစောပိုင်းလုပ်ဆောင်မှုတစ်ခုတွင်),
`create_evaluation_rule.py` (evaluators၊ continuous၊ list၊ results၊ pause၊ resume၊ delete) နှင့် ရှင်းလင်းခြင်းတို့ကို စစ်ဆေးခဲ့သည်။
အဆိုပါ `errors` မေးမြန်းမှုတွင် အမှားတစ်ခုမျှ မဖြစ်ခဲ့သောကြောင့် အတန်းများ မပြန်လာခဲ့ပါ။ ထို့ကြောင့် အမှားဖြစ်ပွားသည့် လမ်းကြောင်းကို တိုက်ရိုက်စမ်းသပ်မထားပါ။
**တိုက်ရိုက်စမ်းသပ်အတည်ပြုထားခြင်း မရှိပါ:** အချိန်ဇယားသတ်မှတ်ထားသော စည်းမျဉ်း၊ `--entra-auth`, `--record-content`, `azd ai agent monitor`,
tool-call အမှားမေးမြန်းမှုများ၊ သတိပေးချက်စည်းမျဉ်းများနှင့် ပေါ်တယ်မြင်ကွင်းများ။
`tests/test_production_monitoring.py` ရှိ အော့ဖ်လိုင်းစမ်းသပ်မှုများအတွက် ကွန်ရက်မလိုအပ်ပါ။

## ရှင်းလင်းခြင်း

ဤအစီအစဉ်အတိုင်း ဖျက်ပါ။ ကုန်ကျစရိတ်ဆက်မဖြစ်စေရန် အချိန်ဇယားသတ်မှတ်ထားသော စည်းမျဉ်းများကို အရင်ဖျက်ပါ-

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## ပြဿနာဖြေရှင်းခြင်း

| လက္ခဏာ | ဖြေရှင်းနည်း |
|---|---|
| မေးမြန်းမှုများတွင် အတန်းမပြန်လာပါ | လုပ်ဆောင်ပြီးနောက် မိနစ်အနည်းငယ် စောင့်ပါ။ အချိန်အပိုင်းအခြားနှင့် `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ကို စစ်ဆေးပါ။ စက်နှေးနေပါက `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| အကဲဖြတ်မှုလုပ်ဆောင်မှုများ မအောင်မြင်ဘဲ ပြီးဆုံးသည် | agent ကို project Responses endpoint မှတစ်ဆင့် `agent_reference`. |
| အကဲဖြတ်မှုစည်းမျဉ်းကို ခွင့်မပြုပါ | ပရောဂျက်၏ managed identity ကို **Foundry User** အခွင့်အရေးပေးပါ။ |
| မေးမြန်းမှုကို ခွင့်မပြုပါ | ထည့်ပါ **Log Analytics Reader** (နှင့် ကာကွယ်ထားသောဇယားများအတွက် Privileged Monitoring Data Reader ကို). |
| မေးမြန်းမှု API မှ HTTP 429 ပြန်လာသည် | အကူအညီပေးသည့်အရာက စောင့်ဆိုင်းပြီး ပြန်လည်ကြိုးစားသည်။ အချိန်အပိုင်းအခြားကို လျှော့ပါ။ |
| အရေအတွက်များ နှစ်ဆဖြစ်နေသည် | client နှင့် service span နှစ်မျိုးစလုံးကို ရေတွက်နေခြင်းဖြစ်သည်။ `gen_ai.agent.version`. |

## အရင်းအမြစ်များ

- [Foundry agent များအတွက် tracing စနစ်ထည့်သွင်းခြင်း](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Client-side tracing (အစမ်းသုံး)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [စဉ်ဆက်မပြတ်နှင့် အချိန်ဇယားသတ်မှတ်ထားသော အကဲဖြတ်မှု (အစမ်းသုံး)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agent စောင့်ကြည့်ရေးဒက်ရှ်ဘုတ်](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## နောက်တစ်ဆင့်များ

- ဤအချက်ပြများကို အသုံးပြုပြီး agent ကို တိုးတက်ကောင်းမွန်အောင်လုပ်ပါ [သင်ခန်းစာ 9](../../../lesson-9-agent-optimizer).
- အကဲဖြတ်မှုများဖြင့် release များကို စစ်ဆေးကာ လုံခြုံစွာ ဖြန့်ချိပါ [သင်ခန်းစာ 13](../../../lesson-13-agent-cicd).
- ထပ်တလဲလဲ သို့မဟုတ် ဖြစ်ရပ်အခြေပြု လုပ်ဆောင်မှုများကို အချိန်ဇယားသတ်မှတ်ပါ [သင်ခန်းစာ 10: routines](../lesson-10-routines/README.md) (အစမ်းသုံး).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->