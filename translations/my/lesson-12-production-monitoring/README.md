# သင်ခန်းစာ 12: ထုတ်လုပ်မှုပတ်ဝန်းကျင်ရှိ agent များကို စောင့်ကြည့်ခြင်း (tracing၊ KQL၊ စဉ်ဆက်မပြတ် အကဲဖြတ်ခြင်း)

> **အခြေအနေ:** 2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် စစ်ဆေးအတည်ပြုပြီး။ Server-side tracing ကို ယေဘုယျအသုံးပြုနိုင်ပြီဖြစ်သည်။ Client-side
> tracing၊ စဉ်ဆက်မပြတ် အကဲဖြတ်ခြင်းနှင့် Evaluation Alerts တို့မှာ **(အစမ်းသုံး)**. လုပ်ဆောင်ခဲ့သော အဆင့်များ
> အသုံးပြုနေသော Microsoft Foundry project တစ်ခုနှင့် **အတည်ပြုထားသည့်အရာများ**.

[သင်ခန်းစာ 3](../lesson-3-agent-evals/README.md) တွင် စတင်မလွှင့်တင်မီ agent တစ်ခုကို အကဲဖြတ်နည်းကို သင်ကြားခဲ့ပြီး
observability ကို မိတ်ဆက်ခဲ့သည်။ ဤသင်ခန်းစာတွင် **လွှင့်တင်ပြီးနောက်**: တကယ့်အသုံးပြုသူများ ကြုံတွေ့ရသည့်အရာများ၊ မည်မျှမြန်ဆန်ပြီး ကုန်ကျစရိတ်မည်မျှရှိသည်၊ အရည်အသွေးကျဆင်းလာခြင်း ရှိမရှိတို့ကို
မှတ်တမ်းများကို ကိုယ်တိုင်ဖတ်စရာမလိုဘဲ သိရှိနိုင်ပုံကို လေ့လာမည်။

## သင်ယူရမည့်အရာများ

- workspace-based **Application Insights** ရင်းမြစ်တစ်ခုကို Foundry project နှင့် ချိတ်ဆက်ခြင်းဖြင့် agent လုပ်ဆောင်မှုတိုင်းတွင် traces များ ထုတ်ပေးစေခြင်း။
- ထည့်သွင်းခြင်း **client-side tracing** (အစမ်းသုံး) သင့်ကိုယ်ပိုင်ကုဒ်နှင့် agent လုပ်ဆောင်မှုတို့တွင် trace ID တစ်ခုတည်းကို မျှဝေစေခြင်း။
- telemetry ကို **KQL**: ဖြင့် ရှာဖွေခြင်း။ လတ်တလောလုပ်ဆောင်မှုများ၊ latency ရာခိုင်နှုန်းကိန်းများ၊ အမှားနှုန်း၊ token အသုံးပြုမှုနှင့် ကုန်ကျစရိတ်။
- ချိတ်ဆက်ခြင်း **စဉ်ဆက်မပြတ် အကဲဖြတ်မှု စည်းမျဉ်း** (အစမ်းသုံး) ဖြင့် အသုံးပြုနေသောတုံ့ပြန်မှုများထဲမှ နမူနာတစ်ခုကို အလိုအလျောက် အမှတ်ပေးစေပြီးနောက် ရမှတ်များကို ဖတ်ရှုခြင်း။
- ဘာလုပ်သည်ကို သိရှိခြင်း `azd ai agent monitor` လုပ်သည် (hosted agent များအတွက်သာ) နှင့် သတိပေးချက်များကို မည်သည့်နေရာတွင် အသုံးပြုရမည်ကို သိရှိခြင်း။

## လိုအပ်ချက်များ

- သင်ခန်းစာ 1-3 ပြီးစီးထားပြီး၊ Microsoft Foundry project တစ်ခုတွင် `gpt-5.1` deployment တစ်ခုရှိရမည်။ `az login` ပြီးစီးထားရမည်။
- Python 3.12+ နှင့် `pip install -r requirements.txt` repository ၏ root လမ်းကြောင်းတွင် ရှိရမည်၊ ထို့အပြင်
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights ရင်းမြစ်နှင့် Log Analytics workspace တစ်ခု ဖန်တီးခွင့်၊ **Log Analytics Reader**
  အခွင့်အရေးဖြင့် query များ လုပ်ဆောင်ခွင့်၊ ထို့အပြင် **Foundry User** project ၏ managed identity အတွက် (အကဲဖြတ်မှုစည်းမျဉ်းများတွင် လိုအပ်သည်).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` နှင့် placeholder များကို ဖြည့်သွင်းပါ။

## 1. Application Insights ကို project နှင့် ချိတ်ဆက်ခြင်း

Log Analytics workspace နှင့် workspace-based Application Insights ရင်းမြစ်တစ်ခု ဖန်တီးပြီး ချိတ်ဆက်ပါ။
Foundry portal တွင် **Operate > Admin** (သို့မဟုတ် **Build > Agents > Traces**) ကို ရွေးပြီး **Connect** ကိုနှိပ်ကာ
Application Insights ရင်းမြစ်တစ်ခုကို ရွေးပါ။ ထို့နောက် prompt နှင့် hosted agent များအတွက် server-side traces များ အလိုအလျောက် စီးဝင်လာမည်။
ကုဒ်ထည့်ရန် မလိုပါ။

Portal တွင် တစ်ချက်နှိပ်ရုံဖြင့် လုပ်ဆောင်နိုင်သည်။ Script ဖြင့်လုပ်ဆောင်ရန် ရင်းမြစ်များကို `az`ဖြင့် ဖန်တီးပြီး project
အမျိုးအစားရှိ connection တစ်ခု `AppInsights` (connection သည် ARM တွင် project ၏ child ဖြစ်သည်):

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

connection string ကို `.env` အဖြစ် `APPLICATIONINSIGHTS_CONNECTION_STRING` နှင့် component ၏ ARM ID ကို
`APPINSIGHTS_RESOURCE_ID`အဖြစ် ထည့်ပါ။ App Insights ရင်းမြစ်ကို ဖန်တီးသည့်အခါတွင်လည်း *Failure Anomalies* smart-detector
သတိပေးချက်စည်းမျဉ်းတစ်ခုကို သင့် resource group တွင် ဖန်တီးပေးသည်။ ၎င်းကို [ရှင်းလင်းခြင်း](#clean-up).

## 2. Agent ဖန်တီးပြီး traces ထုတ်ပေးခြင်း

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (client-side tracing၊ **အစမ်းသုံး**) သည် Azure Monitor exporter ကို ပြင်ဆင်ပေးပြီး မေးခွန်းသုံးခုကို
project Responses endpoint မှတစ်ဆင့် မေးမြန်းကာ **Trace ID**. တစ်ခုကို ပရင့်ထုတ်သည်။ တောင်းဆိုချက်များကို
project endpoint မှတစ်ဆင့် ပေးပို့ရမည်ဖြစ်ပြီး `agent_reference`မပါလျှင် စဉ်ဆက်မပြတ် အကဲဖြတ်မှုက ၎င်းတို့ကို မမြင်နိုင်ပါ။
Prompt များနှင့် အဖြေများကို **မ** မှတ်တမ်းတင်ပါ၊ မဟုတ်ပါက `--record-content`ကို ဖြည့်သွင်းရမည်။ ၎င်းကို development အတွင်းတွင်သာ အသုံးပြုပါ။
`--entra-auth` connection-string key အစား သင့် Entra identity ဖြင့် export လုပ်သည် (အသုံးပြုနေသောအခြေအနေတွင် စစ်ဆေးအတည်မပြုရသေးပါ).

Telemetry များ Application Insights တွင် ပေါ်လာရန် မိနစ်အနည်းငယ် ကြာနိုင်သည်။ တစ်ကြိမ်စောင့်ပြီးနောက် query လုပ်ပါ။ Application Insights ကို
ချိတ်ဆက်ပြီးနောက် server-side span များကို ၎င်းထံ စတင်ပို့ရန် ဝန်ဆောင်မှုက မိနစ်အနည်းငယ် ကြာနိုင်သည်။
အသုံးပြုနေသောအခြေအနေ စမ်းသပ်မှုတွင် ချိတ်ဆက်ပြီးနောက် ချက်ချင်းပို့ခဲ့သော ပထမဆုံးလုပ်ဆောင်မှု သုံးခု၌ client-side span များသာ ပါဝင်ခဲ့ပြီး
နောက်ပိုင်းပို့ခဲ့သော လုပ်ဆောင်မှုများတွင် နှစ်မျိုးစလုံး ပါဝင်ခဲ့သည်။ Server-side span များ မရှိပါက ခဏစောင့်ပြီးနောက် မေးခွန်းများ ထပ်ပို့ပါ။

## 3. Telemetry ကို KQL ဖြင့် ရှာဖွေခြင်း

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

အထက်ပါဈေးနှုန်းများမှာ placeholder များဖြစ်သည်။ Foundry ဈေးနှုန်းစာမျက်နှာမှ လက်ရှိကိန်းဂဏန်းများကို အသုံးပြုပါ။
Agent span များသည် `dependencies` ဇယားထဲတွင် ရောက်ရှိလာသည်။ Query များတွင် အသုံးပြုသည့် အကွက်များကို အသုံးပြုနေသော လုပ်ဆောင်မှုတွင် အားလုံးတွေ့ရှိခဲ့သည်။

| အကွက်၊ `customDimensions` | အဓိပ္ပာယ် |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | မည်သည့် agent နှင့် ဗားရှင်းက span ကို ထုတ်ပေးခဲ့သည် |
| `gen_ai.request.model`, `gen_ai.response.model` | တောင်းဆိုထားသော model နှင့် အဖြေပေးခဲ့သော model (တုံ့ပြန်ချက်တွင် ရက်စွဲနောက်ဆက်ပါရှိသည်) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | model ခေါ်ဆိုမှုတစ်ခုစီအတွက် token အရေအတွက်၊ `chat` span များပေါ်တွင် |
| `gen_ai.conversation.id`, `gen_ai.response.id` | trace တစ်ခုကို conversation သို့မဟုတ် response တစ်ခုနှင့် ချိတ်ဆက်ခြင်း |

လူများကို အံ့အားသင့်စေသည့်အချက် နှစ်ခုရှိသည်။

- **လုပ်ဆောင်မှုတစ်ခုစီသည် နှစ်ကြိမ်ပေါ်လာသည်။.** ဝန်ဆောင်မှုက `invoke_agent <name>:<version>` ကို ထုတ်ပေးပြီး၊ client-side tracing သုံးသည့်အခါ
  သင့်လုပ်ငန်းစဉ်က `invoke_agent <name>`ကို ထုတ်ပေးသည်။ ဝန်ဆောင်မှု span တွင် `gen_ai.agent.version`ရှိသည်။ လုပ်ဆောင်မှု၊ ပမာဏနှင့်
  အမှားဆိုင်ရာ query များတွင် လုပ်ဆောင်မှုတစ်ခုစီကို တစ်ကြိမ်သာ ရေတွက်စေရန် ထိုတစ်ခုတည်းကိုသာ ထည့်သွင်းသည်။
- **Model အမည်များတွင် ရက်စွဲနောက်ဆက်ပါသည်၊** (ဥပမာ `gpt-5.1-2025-11-13`)ဖြစ်သည်။ ထို့ကြောင့် deployment အမည်အလိုက်မဟုတ်ဘဲ model အလိုက် အုပ်စုဖွဲ့ပါ။

အသုံးပြုနေသော လုပ်ဆောင်မှုတွင် တွေ့ရှိခဲ့သည် (မေးခွန်း 3 ခုအတွက်): `chat` p50 သည် 1.7 စက္ကန့်ခန့်၊ service `invoke_agent` p50 သည် 2.5 စက္ကန့်ခန့်၊ ထို့အပြင်
input token 266 ခုနှင့် output token 505 ခု ရှိခဲ့သည်။ ဘာမှမအောင်မြင်ခဲ့သောကြောင့် အမှား query တွင် ရလဒ်အတန်း မရှိပါ။ Tool-call
အမှားဆိုင်ရာ query များ (`execute_tool`) ကိုလည်း ထိုနည်းအတိုင်း ရေးထားသော်လည်း **အသုံးပြုနေသောအခြေအနေတွင် စစ်ဆေးအတည်မပြုရသေးပါ**: demo agent တွင် tool များ မရှိပါ။

## 4. စဉ်ဆက်မပြတ် အကဲဖြတ်မှုဖြင့် အသုံးပြုနေသော traffic ကို အမှတ်ပေးခြင်း (အစမ်းသုံး)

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

စည်းမျဉ်းသည် `responseCompleted`တွင် အလုပ်လုပ်ပြီး တုံ့ပြန်မှုများ၏ ရာခိုင်နှုန်းတစ်ခုကို နမူနာယူကာ (`--sampling-rate`) ဖြင့် ကုန်ကျစရိတ်ကို ကန့်သတ်သည်။
`--max-hourly-runs` (ဝန်ဆောင်မှု၏ မူလသတ်မှတ်ချက်မှာ တစ်နာရီလျှင် လုပ်ဆောင်မှု 100 ခုဖြစ်သည်။)နမူနာယူထားသော တုံ့ပြန်မှုတစ်ခုစီသည် အကဲဖြတ်သူများက အမှတ်ပေးသော အကဲဖြတ်မှု
လုပ်ဆောင်မှုတစ်ခု ဖြစ်လာသည် (မူလသတ်မှတ်ချက်: သက်ဆိုင်မှု၊ လုပ်ငန်းတာဝန်လိုက်နာမှု၊ အကြမ်းဖက်မှု)။ လက်တွေ့
traffic တွင် နမူနာယူနှုန်း နိမ့်နိမ့်ထားပါ။ `scheduled` မူကွဲတစ်ခုသည် (`--interval-hours`, `--max-traces`) အချိန်ဇယားအတိုင်း လတ်တလော traces များကို အမှတ်ပေးသည်။ ၎င်းသည်
**အစမ်းသုံး** ဖြစ်ပြီး **အသုံးပြုနေသောအခြေအနေတွင် စစ်ဆေးအတည်မပြုရသေးပါ။**.

အသုံးပြုနေသောရလဒ်: တုံ့ပြန်မှု သုံးခုမှ ပြီးစီးသော လုပ်ဆောင်မှု သုံးခု ထွက်ပေါ်လာသည်။ Agent က မှန်ကန်စွာ
ငြင်းဆိုခဲ့သော သက်ဆိုင်မှုမရှိသည့် တောင်းဆိုချက်သည် သက်ဆိုင်မှုအတွက် 1.0 ရမှတ်ရပြီး ထိုသတ်မှတ်ချက်ကို မပြည့်မီခဲ့သည်။ မလုပ်ဆောင်မီ အမှားများကို ဖတ်ရှုရန်
ဤအချက်က သတိပေးနေသည်။ ငြင်းဆိုခြင်းသည် သင့်လျော်သော အပြုအမူဖြစ်နိုင်သည်။

**ဘယ် API ကို?** သင်တန်းတွင် `openai_client.evals.create` နှင့် `project_client.evaluation_rules.create_or_update`
ကို အသုံးပြုထားသည်၊ အကြောင်းမှာ Learn ၏ စဉ်ဆက်မပြတ်အကဲဖြတ်မှု စာမျက်နှာတွင် ယနေ့ဖော်ပြထားသည်မှာ ထိုအရာဖြစ်သောကြောင့် ဖြစ်သည်။ OpenAI SDK က
`DeprecationWarning` Evals API ကို အသုံးမပြုတော့ကြောင်း သတိပေးချက်တစ်ခု ထုတ်ပေးသော်လည်း Learn တွင် ၎င်းကို ဖော်ပြမထားပါ။ တည်ဆောက်မှုမစမီ စာမျက်နှာကို
ပြန်လည်စစ်ဆေးပါ။ ဤသင်ခန်းစာတွင် အစားထိုးနည်းကို ခန့်မှန်းမပြောပါ။

## 5. အသုံးပြုနေသော မှတ်တမ်းများကို `azd ai agent monitor`

ဖြင့် စောင့်ကြည့်ခြင်း။ **hosted** agent တစ်ခုအတွက် (သင်ခန်းစာ 4၊ 5 နှင့် 8 တွင်) container မှတ်တမ်းများကို တိုက်ရိုက်ထုတ်လွှင့်နိုင်သည်။

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ဤသင်ခန်းစာရှိ prompt agent အတွက် ၎င်းသည် အလုပ်မလုပ်ပါ။ Flag များကို `azd ai agent monitor
--help` (azd agents 1.3.1) နှင့် တိုက်ဆိုင်စစ်ဆေးခဲ့သော်လည်း command ကို **အသုံးပြုနေသောအခြေအနေတွင် စစ်ဆေးအတည်မပြုရသေးပါ။**.

## 6. သတိပေးချက်များနှင့် dashboard (နောက်တစ်ဆင့်မှာ)

Application Insights ဖန်တီးခြင်းက *Failure Anomalies* သတိပေးချက်စည်းမျဉ်းကိုလည်း ဖန်တီးပေးကြောင်းမှလွဲ၍ အသုံးပြုနေသောအခြေအနေတွင် စစ်ဆေးအတည်မပြုရသေးပါ။
Foundry ၏ **Build > Agents > Monitor** တဘ်တွင် ထပ်တလဲလဲလုပ်ဆောင်သည့် အကဲဖြတ်မှုများ၊ အချိန်ဇယားဖြင့် red teaming လုပ်ဆောင်မှုများကို (အစမ်းသုံး)
နှင့် Evaluation Alerts များကို (အစမ်းသုံး)ပြသသည်။ သင့်ကိုယ်ပိုင် KQL query များအပေါ် အခြေခံသော Azure Monitor သတိပေးချက်စည်းမျဉ်းများ၊ (ဥပမာ အမှားနှုန်းသည်
သတ်မှတ်ချက်တစ်ခုထက် ကျော်လွန်ခြင်း) တို့သည် နောက်တစ်ဆင့်ဖြစ်သည်။ ၎င်းတို့ကို `kql_queries.py`.

## အတည်ပြုထားသည့်အရာများ

2026 ခုနှစ် ဒီဇင်ဘာ 10 ရက်တွင် azd agents 1.3.1၊ azure-ai-projects 2.11.0၊
azure-monitor-opentelemetry 1.8.12၊ azure-monitor-query 2.0.0 နှင့် openai 3.63.0 ကို အသုံးပြုပြီး အသုံးပြုနေသော project တစ်ခုတွင် အတည်ပြုခဲ့သည်။
ရင်းမြစ်များ၊ project connection၊ `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` နှင့် `errors` တွင် နောက်ဆုံး filter တပ်ဆင်ခြင်းတို့ကို ဖန်တီးခဲ့ပြီး `gen_ai.agent.version`နှစ်မျိုးစလုံးရှိ span များ၏ raw count နှင့် စစ်ဆေးခဲ့သည်။
raw count နှင့် `trace`, `latency` တို့ကို `tokens` အစောပိုင်းလုပ်ဆောင်မှုတစ်ခုတွင် စစ်ဆေးခဲ့သည်။),
`create_evaluation_rule.py` (evaluators၊ continuous၊ list၊ results၊ pause၊ resume၊ delete) နှင့် ရှင်းလင်းခြင်းတို့။
ထို `errors` query တွင် ဘာမှမအောင်မြင်ခဲ့သောကြောင့် ရလဒ်အတန်း မရှိခဲ့ပြီး အမှားဖြစ်သည့်အခြေအနေကို အသုံးပြုနေသောအခြေအနေတွင် မစမ်းသပ်ခဲ့ပါ။
**အသုံးပြုနေသောအခြေအနေတွင် စစ်ဆေးအတည်မပြုရသေးပါ:** အချိန်ဇယားဆွဲထားသည့် စည်းမျဉ်း၊ `--entra-auth`, `--record-content`, `azd ai agent monitor`,
tool-call အမှားဆိုင်ရာ query များ၊ သတိပေးချက်စည်းမျဉ်းများနှင့် portal မြင်ကွင်းများ။
`tests/test_production_monitoring.py` ရှိ offline စမ်းသပ်မှုများတွင် ကွန်ရက်မလိုပါ။

## ရှင်းလင်းခြင်း

ဤအစီအစဉ်အတိုင်း ဖျက်ပါ။ ငွေကုန်ကျမှုရပ်တန့်စေရန် အချိန်ဇယားဆွဲထားသော စည်းမျဉ်းများကို အရင်ဖျက်ပါ။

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
| Query များတွင် ရလဒ်အတန်း မရှိပါ | လုပ်ဆောင်ပြီးနောက် မိနစ်အနည်းငယ် စောင့်ပါ။ အချိန်အပိုင်းအခြားနှင့် `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ကို စစ်ဆေးပါ။ စက်နှေးပါက `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| အကဲဖြတ်မှုလုပ်ဆောင်ချက်များသည် မအောင်မြင်ဘဲ ပြီးဆုံးသည် | agent ကို project Responses endpoint မှတစ်ဆင့် `agent_reference`. |
| ဖြင့် ခေါ်ပါ။ အကဲဖြတ်မှုစည်းမျဉ်းကို ခွင့်မပြုပါ | project managed identity ကို **Foundry User** အခွင့်အရေးပေးပါ။ Foundry ရင်းမြစ်တွင် |
| Query ကို ပိတ်ပင်ထားသည် | ထည့်ပါ **Log Analytics Reader** (နှင့် ကာကွယ်ထားသော ဇယားများအတွက် Privileged Monitoring Data Reader ကို). |
| Query API မှ HTTP 429 ပြန်လာသည် | အကူအညီပေးသည့်စနစ်က စောင့်ဆိုင်းချိန်ကို တိုးမြှင့်ပြီး ထပ်ကြိုးစားသည်။ အချိန်အပိုင်းအခြားကို လျှော့ပါ။ |
| အရေအတွက်များ နှစ်ဆဖြစ်နေသည် | client span နှင့် service span နှစ်မျိုးလုံးကို ရေတွက်နေခြင်းဖြစ်သည်။ `gen_ai.agent.version`. |

## တွင် filter လုပ်ပါ။

- [Foundry agent များအတွက် tracing ကို ပြင်ဆင်ခြင်း](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Client-side tracing (အစမ်းသုံး)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [စဉ်ဆက်မပြတ်နှင့် အချိန်ဇယားဆွဲထားသော အကဲဖြတ်မှု (အစမ်းသုံး)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agent စောင့်ကြည့်ရေး dashboard](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## နောက်တစ်ဆင့်များ

- ဤအချက်ပြများကို အသုံးပြုပြီး agent ကို [သင်ခန်းစာ 9](../../../lesson-9-agent-optimizer).
- တွင် တိုးတက်ကောင်းမွန်စေပါ။ အကဲဖြတ်မှုရလဒ်များအပေါ် မူတည်၍ ထုတ်ဝေမှုများကို အတည်ပြုကာ လုံခြုံစွာ ထုတ်ဝေရန် [သင်ခန်းစာ 13](../../../lesson-13-agent-cicd).
- ဖြင့် ထပ်တလဲလဲ သို့မဟုတ် ဖြစ်ရပ်အလိုက် လုပ်ဆောင်မှုများကို အချိန်ဇယားဆွဲရန် [သင်ခန်းစာ 10: လုပ်ရိုးလုပ်စဉ်များ](../lesson-10-routines/README.md) (အစမ်းသုံး).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->