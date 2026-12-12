# သင်ခန်းစာ ၉: Agent Optimizer ဖြင့် သင့် agent ကို ပိုမိုကောင်းမွန်အောင်ပြုလုပ်ခြင်း (အစမ်းကြည့်ရှုမှု)

သင်ခန်းစာ [သင်ခန်းစာ ၃](../lesson-3-agent-evals/README.md) တွင် agent တစ်ခုကို တိုင်းတာခဲ့သည်။ ယခု Microsoft ကို
Foundry **သင့်အတွက် ပိုမိုကောင်းမွန်အောင် လုပ်ဆောင်စေမည်**. ဤ **agent optimizer** သည် သင့် agent ကို စမ်းသပ်ဒေတာအစုငယ်တစ်ခုဖြင့် လုပ်ဆောင်ကာ
အဖြေများကို အမှတ်ပေးပြီး ပိုမိုကောင်းမွန်သော ဖွဲ့စည်းပုံများကို အဆိုပြုကာ ၎င်းတို့ကိုလည်း အမှတ်ပေးပြီး အနိုင်ရသည့်တစ်ခုကို ပြောပြသည်။
အနိုင်ရသည့်တစ်ခုကို သင်စစ်ဆေးပြီး အသုံးပြုကာ ပြန်လည်ဖြန့်ချိနိုင်သည်။

> **အစမ်းကြည့်ရှုမှု.** agent optimizer နှင့် `azd ai agent optimize` command သည် **အစမ်းကြည့်ရှုမှု**
> (Microsoft Learn ကို ၂၀၂၆ ဒီဇင်ဘာ ၁၀ ရက်တွင် စစ်ဆေးထားသည်). သင့်အတွက်ဆိုလိုသည်မှာ command များ၊ flag များနှင့် output များသည်
> ထုတ်ဝေမှုတစ်ခုနှင့်တစ်ခုအကြား ပြောင်းလဲနိုင်ပြီး
> [Microsoft Azure အစမ်းကြည့်ရှုမှုများအတွက် ထပ်ဆောင်းအသုံးပြုမှုစည်းမျဉ်းများ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> သက်ဆိုင်ကာ သင့် subscription ကို အသုံးပြုခွင့်စာရင်းတွင် ထည့်သွင်းထားရန် လိုအပ်နိုင်သည် (Learn တွင် HTTP 400 ကို
> `optimize` "subscription not on allow list" ဟု ဖော်ပြထားသည်). flag တစ်ခုကို အားကိုးအသုံးမပြုမီ သင့် tool ဗားရှင်းများကို သတ်မှတ်ပိတ်ထားပြီး
> `azd ai agent optimize --help` ကို ပြန်ဖတ်ပါ။ လုပ်ဆောင်မှုတိုင်းသည် **သင့် model များနှင့် သင့်
> agent**, ကို ခေါ်သုံးသဖြင့် ကုန်ကျစရိတ်ရှိသည်။

> **ဤ repository တွင် အတည်ပြုထားသည့်အရာများ.** ၂၀၂၆ ဒီဇင်ဘာ ၁၀ ရက်တွင် `azd` 1.40.2 နှင့်
> `azure.ai.agents` 1.3.1 တို့ဖြင့် init၊ deploy၊ invoke၊ `optimize` (တိုက်ရိုက် flag များ၊ `gpt-5.1` နှစ်မျိုးစလုံးအတွက်
> model များ၊ candidate ၂ ခု), `status`, `status --candidate`, `list`, `download`, `apply`،
> အနိုင်ရသူကို ပြန်လည်ဖြန့်ချိပြီး invoke လုပ်ခြင်းနှင့် ရှင်းလင်းရေး command များ (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **တိုက်ရိုက်စမ်းသပ်အတည်မပြုထား:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`ပြီး၊ `cancel` လုပ်ဆောင်နေသော job တစ်ခုတွင်
> (ပြီးဆုံးပြီးသော job ကို cancel လုပ်လျှင် error ပြန်ရသည်). အော့ဖ်လိုင်းစမ်းသပ်မှုများက command များ၊ flag များနှင့် နမူနာဖိုင်များကို စစ်ဆေးသည်။

## သင်ယူရမည့်ရည်မှန်းချက်များ

ဤသင်ခန်းစာပြီးဆုံးချိန်တွင် သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည်ဖြစ်သည်။

- agent optimizer က ဘာတွေကို ပြောင်းလဲသည်ကို ရှင်းပြခြင်း (ညွှန်ကြားချက်များ၊ tool ဖော်ပြချက်များ၊ model) နှင့် ၎င်းက
  ဘယ်တော့မှ မပြောင်းလဲသည်ကို (သင့်ကုဒ်၊ tool လုပ်ဆောင်ပုံ၊ ပါရာမီတာအမျိုးအစားများ).
- hosted agent တစ်ခုကို **optimizer အသုံးပြုနိုင်အောင်** ပြင်ဆင်ခြင်း `load_config()` နှင့် `.agent_configs/baseline/` ဖိုလ်ဒါတစ်ခု။
- လုပ်ငန်းအဆင့်သတ်မှတ်ချက်များပါဝင်သည့် သေးငယ်သော အကဲဖြတ်ဒေတာအစုတစ်ခုရေးပြီး baseline၊ dataset၊
  evaluator၊ goal၊ candidate များ၊ အခြေအနေ၊ အသုံးပြုခြင်း သို့မဟုတ် deploy လုပ်ခြင်း၊ ဒေါင်းလုဒ်လုပ်ခြင်း၊ cancel လုပ်ခြင်းနှင့် စာရင်းကြည့်ခြင်းတို့ပါဝင်သည့် လုပ်ငန်းစဉ်ကို လုပ်ဆောင်ခြင်း။
- ရလဒ်ဇယားကိုဖတ်ပြီး အမှတ်တိုးတက်မှုသည် အမှန်တကယ်ဟုတ်မဟုတ် ဆုံးဖြတ်ခြင်း။
- အောက်ပါတို့အကြား ရွေးချယ်ခြင်း **ပိုမိုကောင်းမွန်အောင်လုပ်ခြင်း**, **ညွှန်ကြားချက်များကို ကိုယ်တိုင်တည်းဖြတ်ခြင်း** နှင့် **သင်ခန်းစာ ၃ အကဲဖြတ်မှုကို လုပ်ဆောင်ခြင်း**.

---

## ကြိုတင်လိုအပ်ချက်များ

1. [သင်ခန်းစာ ၃](../lesson-3-agent-evals/README.md) (အကဲဖြတ်မှုများ) နှင့်
   [သင်ခန်းစာ ၄](../lesson-4-agentdeployment/README.md) (တွင် source မှ hosted agent တစ်ခုကို deploy လုပ်ခဲ့ပြီးဖြစ်သည်).
2. အောက်ပါအခြေအနေရှိသော ဒေသတစ်ခုတွင် Microsoft Foundry project တစ်ခု
   [hosted agent များ ရရှိနိုင်သည့်](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   hosted agent များရရှိနိုင်သည့် နေရာတိုင်းတွင် hosted-agent optimization ရရှိနိုင်သည်၊ Norway East မှလွဲ၍။
3. အခန်းကဏ္ဍများ: **Foundry User** project ပေါ်တွင် (deploy၊ invoke နှင့် optimization လုပ်ဆောင်ရန်).
   project သို့မဟုတ် model deployment တစ်ခုဖန်တီးရန် ပိုမိုမြင့်မားသော (Owner၊ သို့မဟုတ် အခန်းကဏ္ဍသတ်မှတ်ပေးနိုင်သည့် အခန်းကဏ္ဍနှင့်အတူ Contributor).
4. တစ်ခု **`gpt-5.1` deployment** project အတွင်း။ ဤသင်ခန်းစာတွင် agent အတွက် ၎င်းကို အသုံးပြုပြီး *အကဲဖြတ် model*
   (အဖြေများကို အမှတ်ပေးသည်) နှင့် *optimization model* (candidate များရေးသားသည်). သုံးခုစလုံးအတွက် `gpt-5.1` ကို အသုံးပြုပါ။
   model [ရပ်ဆိုင်းမည့်အချိန်ဇယား](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   ကို စစ်ဆေးပြီးမှ model တစ်ခုအပေါ် အခြေခံ၍ စီစဉ်ပါ။
5. ကိရိယာများ: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** နှင့်
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`)၊ Python 3.12 နှင့်အထက်။
6. **ကုန်ကျစရိတ်.** လုပ်ငန်းတာဝန် ၈ ခု၊ evaluator ၁ ခုနှင့် candidate ၂ ခုပါသော လုပ်ဆောင်မှုတစ်ကြိမ်တွင် agent ကို အောက်ပါအတိုင်း အကဲဖြတ်သည်။
   (baseline ၁ ခု + candidate ၂ ခု) x အတန်း ၈ ခု၊ ထို့နောက် judge က အဖြေတိုင်းကို အမှတ်ပေးသည်။ Learn ၏ ခန့်မှန်းတွက်ချက်မှုဖော်မြူလာ
   ကို [Agent optimizer ကုန်ကျစရိတ်နှင့် token အသုံးပြုမှု](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   တွင် ဖော်ပြထားသည်။ ခန့်မှန်းချက်ဖြစ်စေ portal တွင်ပြသသည့်ပမာဏဖြစ်စေ အသုံးစရိတ်ကန့်သတ်ချက်မဟုတ်ပါ။ သင်ဖန်တီးထားသမျှကို ဖျက်ပစ်ပါ (ကြည့်ရန်
   [ရှင်းလင်းခြင်း](#clean-up)).

> **ဘေးကင်းရေးကို ဦးစားပေးပါ.** လုပ်ဆောင်နေစဉ် optimizer သည် **သင့် agent ၏ tool များကို အမှန်တကယ် ခေါ်သုံးသည်**, ထိုအခါ
> agent ၏ ခွင့်ပြုချက်များကို အသုံးပြုသည်။ အမှန်တကယ်စနစ်တစ်ခုအတွင်းရှိ အရာတစ်ခုကို ရေးသားခြင်း၊ ပေးပို့ခြင်း သို့မဟုတ် ဖျက်ခြင်းလုပ်ဆောင်နိုင်သော tool များရှိသည့် agent ကို ဘယ်တော့မှ optimize မလုပ်ပါနှင့်။
> ဤသင်ခန်းစာရှိ tool များသည် မှတ်ဉာဏ်အတွင်းရှိ စိတ်ကူးယဉ်ဒေတာများကိုသာ ဖတ်သည်။

---

## ၁။ Optimizer က ဘာလုပ်သလဲ (နှင့် ဘာမလုပ်သလဲ)

သင်သည် optimizer ကို အောက်ပါတို့ ပေးသည် **baseline** (သင့် agent လက်ရှိတင်သွင်းအသုံးပြုနေသော ဖွဲ့စည်းပုံ)၊ **ဒေတာအစု**
(စစ်ဆေးချက်များပါသည့် လုပ်ငန်းတာဝန်များ), **evaluator များ** (အမှတ်ပေးပုံ) နှင့် **ရည်မှန်းချက်**. ထို့နောက် ၎င်းသည် ထပ်ခါတလဲလဲ လုပ်ဆောင်သည်-

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| ၎င်းက ပြောင်းလဲသည် | ၎င်းက မပြောင်းလဲပါ |
| --- | --- |
| **ညွှန်ကြားချက်များ** (`instructions.md`) | သင့် Python ကုဒ်၊ framework သို့မဟုတ် hosting adapter |
| **Tool ဖော်ပြချက်များ** နှင့် ပါရာမီတာဖော်ပြချက်များ (`tools.json`) | Tool လုပ်ဆောင်ပုံ၊ ပါရာမီတာအမျိုးအစားများ၊ မူလတန်ဖိုးများနှင့် မဖြစ်မနေလိုအပ်သော အကွက်များ |
| **Skills** (တစ်ခု `skills/` ဖိုလ်ဒါ၊ hosted agent များအတွက်သာဖြစ်ပြီး ဤသင်ခန်းစာတွင် အသုံးမပြုပါ) | သင့်ဒေတာ၊ အသိပညာရင်းမြစ်များ သို့မဟုတ် အခြေခံအဆောက်အအုံ |
| **Model** (ရှာဖွေရန် အခြား deployment များကို သင်ပေးထားမှသာ `--target-model`) | ဒေတာအစုနှင့် evaluator များ |

သင့် agent သည် `load_config()` စတင်ချိန်တွင် ခေါ်သုံးသည်။ လုပ်ဆောင်မှုမရှိချိန်တွင် baseline ကို ပြန်ပေးပြီး၊
လုပ်ဆောင်နေစဉ် ဝန်ဆောင်မှုက *တူညီသောကုဒ်* ကို candidate တစ်ခုနှင့် တွဲပေးသဖြင့် စမ်းသပ်ရန် ကုဒ်ကို ဘယ်တော့မှ တည်းဖြတ်စရာမလိုပါ။

### ဘယ် agent အမျိုးအစားလဲ။

Learn ၏ အကျဉ်းချုပ်အရ **prompt agent များ** ကို Foundry portal မှ optimize လုပ်သည် (— **Optimize**
တဘ်မှတစ်ဆင့် —) နှင့် **hosted agent များ** ကို Azure Developer CLI မှတစ်ဆင့် optimize လုပ်သည်။ ဤသင်ခန်းစာတွင် CLI ကိုအသုံးပြုသဖြင့် ပစ်မှတ်မှာ
သေးငယ်သော **hosted agent**. ဖြစ်သည်။ prompt agent များအတွက် ကုဒ်ပြောင်းလဲရန်မလိုဘဲ ပေးပို့မီ portal တွင် ကုန်ကျစရိတ်ခန့်မှန်းချက်ကို ပြသပေးသည်
ထို့ကြောင့် နောက်ပိုင်းတွင် prompt agent အတွက် portal ကို စမ်းကြည့်သင့်သည့် အကြောင်းကောင်းတစ်ခုဖြစ်သည်
([အမြန်စတင်လမ်းညွှန်: prompt agent တစ်ခုကို Optimize လုပ်ခြင်း](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimize လုပ်မလား၊ ကိုယ်တိုင်တည်းဖြတ်မလား၊ အကဲဖြတ်မလား။

| အခြေအနေ | အသုံးပြုရန် |
| --- | --- |
| agent က ကောင်းမကောင်းကို သင်မသိသေးပါ | တစ်ခု [သင်ခန်းစာ ၃](../lesson-3-agent-evals/README.md) အကဲဖြတ်မှုကို ဦးစွာလုပ်ပါ။ ယုံကြည်ရသော baseline မရှိဘဲ optimize လုပ်ခြင်းသည် ငွေဖြုန်းရာရောက်သည်။ |
| ရှင်းလင်းသော ချို့ယွင်းချက်တစ်ခု (လေသံမမှန်ခြင်း၊ စည်းမျဉ်းတစ်ခု ပျောက်နေခြင်း) | ညွှန်ကြားချက်များကို ကိုယ်တိုင်တည်းဖြတ်ပါ။ ပိုမြန်ပြီး အခမဲ့ဖြစ်သည်။ |
| လုပ်ငန်းတာဝန်များစွာတွင် အားနည်းချက်အသေးစားများစွာရှိခြင်း၊ သို့မဟုတ် ပြန်လည်ရေးသားမှုနှင့် model အများအပြားကို မျှမျှတတ စမ်းသပ်လိုခြင်း | Optimizer ကိုသုံးပါ- candidate တစ်ခုစီကို ဒေတာအစုတစ်ခုတည်းဖြင့် စမ်းသပ်ပေးသည်။ |
| အားနည်းချက်သည် tool ကုဒ်၊ ဒေတာ သို့မဟုတ် retrieval တွင်ရှိခြင်း | ကုဒ် သို့မဟုတ် ဒေတာကို ပြင်ပါ။ Optimizer သည် model ဖတ်သည့်အရာကိုသာ ပြောင်းလဲသည်။ |
| agent သည် အမှတ်အများဆုံးနှင့် နီးကပ်စွာ ရရှိထားပြီးဖြစ်သည် | ရရှိစရာမရှိပါ- Learn က 0.03 အောက်ရှိ တိုးတက်မှုကို "noise" ဟု သတ်မှတ်သည်။ |

---

## ၂။ နမူနာ: ရည်ရွယ်ချက်ရှိရှိ အားနည်းအောင်ပြုလုပ်ထားသော onboarding agent

`onboarding-agent/` သည် စိတ်ကူးယဉ်ကုမ္ပဏီတစ်ခုအတွက် အသေးစား hosted agent တစ်ခုဖြစ်သည် (Contoso). ၎င်းတွင်
ဖတ်ရန်သာ tool သုံးခုရှိသည် (လုပ်ဖော်ကိုင်ဖက်များကို ရှာဖွေခြင်း၊ သင်ယူမှုလမ်းကြောင်းတစ်ခု ရှာဖွေခြင်း၊ စစ်ဆေးရန်စာရင်းတစ်ခု ရယူခြင်း). ၎င်း၏ baseline သည် အောက်ပါအချက်တွင် အားနည်းသည်
ထို့ကြောင့် optimizer တွင် ပြုပြင်စရာတစ်ခု ရှိနေသည်-

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` သည် ပေါင်းစည်းမှုတစ်ခုလုံးဖြစ်သည်-

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

baseline ညွှန်ကြားချက်များတွင် "စကားလုံးဆယ်လုံး သို့မဟုတ် ထိုထက်နည်းရမည်" ဟု ဆိုထားသောကြောင့် agent သည် စစ်ဆေးရန်စာရင်းကို မဖော်ပြနိုင်သလို
အသုံးပြုနိုင်သည့်ကုဒ်ကိုလည်း ပြန်မပေးနိုင်ပါ။ ထို့ကြောင့် လုပ်ငန်းတာဝန်တစ်ခုစီအတွက် ပြည့်စုံမှု `ground_truth` နိမ့်နေသည်။ ၎င်းသည် optimizer က ဖြေရှင်းပေးမည့် ကွာဟချက်ဖြစ်သည်။

### ဒေတာအစု

ဒေတာအစုတစ်ခုသည် **JSONL**: လိုင်းတစ်ကြောင်းလျှင် လုပ်ငန်းတာဝန်တစ်ခုစီပါဝင်ပြီး သီးခြားဖြစ်သော `name`၊ `query`နှင့် ရွေးချယ်နိုင်သော လုပ်ငန်းတာဝန်အဆင့်
`criteria` (တစ်ခုစီပါဝင်သည် `name` ထို့အပြင် သီးခြား၊ စမ်းသပ်နိုင်သော `instruction`)တစ်ခုဖြစ်သည်။ သင်ရွေးချယ်ထားသော evaluator များသည်
လုပ်ငန်းတာဝန်တိုင်းတွင် အလုပ်လုပ်ပြီး၊ စံနှုန်းများက လုပ်ငန်းတာဝန်တစ်ခုစီအတွက် စစ်ဆေးချက်များကို ထပ်ဖြည့်ပေးသည်။

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

သင်ယူနေစဉ် လုပ်ငန်းတာဝန် ၃ ခုမှ ၁၀ ခုအထိသာ ထားပါ။ အစွန်းအခြေအနေများကို ထည့်သွင်းပါ (မသိသောအကြောင်းအရာတစ်ခု၊ သတ်မှတ်နယ်ပယ်ပြင်ပမှ
တောင်းဆိုချက်တစ်ခု)အဘယ်ကြောင့်ဆိုသော် ညွှန်ကြားချက်အားနည်းသည့်အခါတွင် ထိုနေရာ၌ပင် ကျရှုံးတတ်သောကြောင့်ဖြစ်သည်။

---

## ၃။ လက်တွေ့လုပ်ဆောင်ခြင်း

အရာအားလုံးကို `lesson-9-agent-optimizer`မှ လုပ်ဆောင်ပါ။ **ထူးခြားပြီး အသစ်သော agent အမည်**. Foundry agent များ
သည် project တစ်ခုအတွင်း အမည်တစ်ခုစီ ထူးခြားရသဖြင့် အမည်ဟောင်းကို ပြန်သုံးလျှင် ထို agent ၏ ဗားရှင်းအသစ်တစ်ခု ဖန်တီးမည်ဖြစ်သည်။

### အဆင့် ၁။ azd project ဖန်တီးပြီး baseline ကို deploy လုပ်ပါ

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*တွေ့ရှိချက်: baseline သည် တိုတိုတုတ်တုတ်၊ စကားလုံးဆယ်လုံး သို့မဟုတ် ထိုထက်နည်းသော အဖြေများကို ပေးသည်.*

> အကယ်၍ `init` က သင် login မဝင်ရသေးဟု ပြောခြင်း သို့မဟုတ် GitHub မှ template တစ်ခုကို clone လုပ်ရန် ကြိုးစားခြင်းရှိပါက ၎င်းကို အောက်ပါနေရာအတွင်း လုပ်ဆောင်ပါ
> git repository တစ်ခု (ဤသင်တန်း၏ clone) ထို့နောက် ထပ်ကြိုးစားပါ။ `--debug` ဖြင့် ကျွန်ုပ်တို့အတွက် အောင်မြင်ခဲ့သည်
> ပုံမှန်ခေါ်ဆိုမှုတစ်ခုတည်းဖြင့် မအောင်မြင်ခဲ့ပါ။ ၎င်းသည် ကျွန်ုပ်တို့၏ပတ်ဝန်းကျင်တွင် login ဝင်ခြင်း မတည်ငြိမ်ခဲ့ခြင်းဖြစ်ပြီး မှတ်တမ်းတင်ထားသော အပြုအမူမဟုတ်ပါ။

### အဆင့် ၂။ Optimizer ကို လုပ်ဆောင်ပါ

အရိုးရှင်းဆုံးပုံစံမှာ ဒေတာအစုနှင့် evaluator များကို တိုက်ရိုက်ပေးခြင်းဖြစ်သည်။ `builtin.task_adherence` က အကဲဖြတ်သည်
agent က တောင်းဆိုထားသည့်အတိုင်း လုပ်ဆောင်ခဲ့မခဲ့ကို၊ `builtin.response_completeness` အဖြေတစ်ခုစီကို
အတန်း၏ `ground_truth`နှင့် နှိုင်းယှဉ်ပေးသည်။ ထိုအရာက အလွန်တိုတောင်းသော baseline ကို ဖော်ထုတ်ပေးသည်။

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flag | အဓိပ္ပာယ် |
| --- | --- |
| `--dataset` | ပြည်တွင်း JSONL ဖိုင်တစ်ခု သို့မဟုတ် `name:version`. |
| `--evaluator` | အဖြစ် မှတ်ပုံတင်ထားသော dataset တစ်ခု |
| `--eval-model` | အဖြေများကို အမှတ်ပေးသည့် **model** ။ |
| `--optimize-model` | candidate များကို **ရေးသားသည့်** model (`gpt-5.1` ဤသင်တန်းတွင်). မဖြစ်မနေလိုအပ်သည်။ |
| `--goal` | `improve_quality` (မူလတန်ဖိုး) သို့မဟုတ် `reduce_cost`. |
| `--max-candidates` | ဖန်တီးမည့် candidate အရေအတွက်။ Learn အရ ၂ ခုသည် ၅ မိနစ်မှ ၁၀ မိနစ်ခန့်ကြာပြီး မူလတန်ဖိုးမှာ ၅ ဖြစ်သည်။ |
| `--target-model` | ဝန်ဆောင်မှုပေးသည့် model အဖြစ် ရှာဖွေရန် အခြား deployment များ။ ၎င်းကို `--goal reduce_cost`နှင့် တွဲသုံးပါ။ agent ၏ လက်ရှိ model နှင့်တူညီသော model ကို ဖယ်ရှားသည်။ |
| `--no-wait` | စောင့်ဆိုင်းမနေဘဲ တင်သွင်းပြီး operation ID ကို ပြန်ပေးသည်။ |

> `azd` 1.40.2 တွင် `azure.ai.agents` 1.3.1 **အသုံးမပြုတော့သော agent ကို ပယ်ချသည် `eval.yaml`**. သင့်
> မှတ်စုဟောင်းများတွင် ဖော်ပြထားပါက `azd ai eval init` (ကြည့်ရန်
> [အကဲဖြတ်ဒေတာအစုနှင့် evaluator များ ဖန်တီးခြင်း](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ဖြင့် အကဲဖြတ်မှုတစ်ခုဖန်တီးပြီး `--eval <name>`ကို ပေးပါ၊ သို့မဟုတ် `--config` optimization တောင်းဆိုချက်ဖိုင်တစ်ခုနှင့်အတူ အသုံးပြုပါ။

### အဆင့် ၃။ လုပ်ဆောင်မှုကို စောင့်ကြည့်ပါ

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

လုပ်ငန်းတာဝန် ၈ ခုတွင် candidate ၂ ခုအတွက် လုပ်ဆောင်မှုတစ်ခုသည် ၈ မိနစ်မှ ၁၆ မိနစ်ခန့် ကြာသည်။ စစ်ဆေးမှုအတည်ပြုခြင်း မပြီးမီ ရှာဖွေမှုရပ်တန့်သွားပါက candidate တစ်ခုတွင် `-`
ကို ပြနိုင်သော်လည်း လုပ်ဆောင်မှုသည် အောင်မြင်ဆဲဖြစ်သည်။

### အဆင့် ၄။ Candidate တစ်ခုကို စစ်ဆေးပါ

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### အဆင့် ၅။ အနိုင်ရသူကို အသုံးပြုပြီး ကွာခြားချက်ကို စစ်ဆေးကာ ပြန်လည် deploy လုပ်ပါ

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` သည် candidate ကို `.agent_configs/<candidate-id>/` ထဲသို့ ရေးသားပြီး `azd deploy` ၎င်းကို ဖြန့်ချိသည်။
`azd ai agent optimize deploy --candidate <candidate-id>` သည် သင့်ဖိုင်များကို မထိဘဲ
API မှတစ်ဆင့် ဗားရှင်းကို တိုက်ရိုက်ဖန်တီးသည်။ Learn က အောက်ပါအတိုင်း အကြံပြုသည် `apply` ထို့နောက် `deploy` အမြန်စမ်းသပ်မှုထက် ကျော်လွန်သည့်အရာအားလုံးအတွက်
အကြောင်းမှာ ပြောင်းလဲမှုကို ထို့နောက် စစ်ဆေးနိုင်ပြီး source control တွင် ထည့်သွင်းနိုင်သောကြောင့်ဖြစ်သည်။

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### အဆင့် ၆။ Baseline နှင့် optimized ဗားရှင်းကို နှိုင်းယှဉ်ပါ

တူညီသောမေးခွန်းကို ထပ်မံ invoke လုပ်ပြီး အဆင့် ၁ နှင့် နှိုင်းယှဉ်ပါ။

### အဆင့် ၇။ လုပ်ဆောင်မှုများကို စီမံပါ

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` သည် job ကို တန်းစီထားစဉ် သို့မဟုတ် လုပ်ဆောင်နေစဉ်တွင်သာ အလုပ်လုပ်သည်။ `download` သည် candidate က
ဖော်ပြထားသော ဖိုင်တစ်ခုကို ရယူသည် (ဥပမာ trace-analysis အစီရင်ခံစာ); လမ်းကြောင်းများကို
`status <operation-id> --candidate <candidate-id> --output json`.

---

## ၄။ ရလဒ်များကို ဖတ်ခြင်း

အတည်ပြုစမ်းသပ်မှုမှ အမှန်တကယ်လုပ်ဆောင်မှု (လုပ်ငန်းတာဝန် ၈ ခု၊ evaluator ၂ ခု၊ `--max-candidates 2`၊ ၁၆ မိနစ်ခန့်):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

ဖတ်ရှုနည်း:

- ရမှတ်သည် 0.0 မှ 1.0 အတွင်းရှိ ပေါင်းစပ်ရမှတ်ဖြစ်သည်။ Learn တွင် 0.03 အောက် တိုးတက်မှုကို ဆူညံသံအဖြစ် သတ်မှတ်သည်။ ဤတိုးတက်မှု
  (+0.28) သည် ကြီးမားသော်လည်း **လုပ်ငန်း 8 ခု**, အပေါ်သာ ဖြစ်သောကြောင့် သက်သေမဟုတ်ဘဲ အချက်ပြမှုအဖြစ်သာ သဘောထားပါ။
- **လုပ်ငန်းတစ်ခုလျှင် ကုန်ကျစရိတ်** သည်လည်း အရေးကြီးသည်။ အနိုင်ရသူသည် အခြေခံအဆင့်ထက် လုပ်ငန်းတစ်ခုလျှင် 2.7 ဆခန့် ပိုကုန်ကျသည်။
- **မဖြန့်ချိမီ ကွာခြားချက်များကို ပြန်လည်စစ်ဆေးပါ.** အနိုင်ရသည့် ညွှန်ကြားချက်များသည် တစ်ကြောင်းမှ 66 ကြောင်းခန့်အထိ ရှည်လာခဲ့ပြီး
  ဒေတာအစုမှ ကူးယူထားသော အမည်များနှင့် အဖြေများကို ကိုးကားဖော်ပြထားသည်။ ယင်းသည် **သင့်စမ်းသပ်ဒေတာအစုနှင့် အလွန်အကျွံ ကိုက်ညီအောင် ပြုလုပ်ထားခြင်း**.
  ဖြစ်သည်။ အသုံးချထားသော agent ကို optimizer မတွေ့ဖူးသည့် လုပ်ငန်းများဖြင့် ပြန်လည်စမ်းသပ်ပါ (သီးခြားထားသော ဖိုင်တစ်ခု သို့မဟုတ် Lesson 3 ၏
  အကဲဖြတ်မှု) ဖြင့် စမ်းသပ်ပြီးမှ ဖြန့်ချိပါ။
- ကိုယ်စားလှယ်လောင်းအားလုံး၏ ရမှတ်သည် အခြေခံအဆင့်ထက် နိမ့်နေပါက မဖြန့်ချိပါနှင့်။ ယင်းသည်လည်း မှန်ကန်သော ရလဒ်တစ်ခုဖြစ်သည်။
- အခြေခံအဆင့်၏ ရမှတ်က 1.0 ဖြစ်နေပြီးသားဆိုလျှင် လုပ်ငန်းသည် စောစီးစွာ ရပ်သွားသည် ("ကိုယ်စားလှယ်လောင်းအားလုံးက
  ပြီးပြည့်စုံသော ရမှတ်များ ရရှိပြီးသားဖြစ်သောကြောင့်")ဖြစ်သည်။ အတည်ပြုစမ်းသပ်မှု နှစ်ကြိမ်တွင် ယင်းကို တွေ့ခဲ့ရသည်။ အကဲဖြတ်သူ၏ သတ်မှတ်ချက်ကို အခြေခံအဆင့်က ပြည့်မီပြီးသားဖြစ်ပါက
  optimizer တွင် တိုးတက်အောင်လုပ်စရာ မရှိတော့ပါ။ ထို့ကြောင့် ဒေတာအစုကို ပိုခက်ခဲအောင် ပြုလုပ်ပါ၊ သို့မဟုတ် အကောင်းဆုံးဖြစ်အောင် ပြုပြင်ခြင်းကို မလုပ်ပါနှင့်။

အတည်ပြုစမ်းသပ်မှုမှ လက်တွေ့ကျသော တွေ့ရှိချက်များမှာ-

- `builtin.task_adherence` တစ်ခုတည်းဖြင့်ပင် တိုတိုတုတ်တုတ်ရှိသော အခြေခံအဆင့်ကို 1.0 ရမှတ်ရစေခဲ့သည်။ အကြောင်းမှာ agent သည် ၎င်း၏
  ကိုယ်ပိုင်ညွှန်ကြားချက်ကို လိုက်နာခဲ့သောကြောင့် ဖြစ်သည်။ ထပ်ထည့်လိုက်သော `builtin.response_completeness` နှင့် `ground_truth` တစ်ကြောင်းစီအတွက် ထည့်သွင်းခြင်းကသာ
  အားနည်းချက်ကို ဖော်ထုတ်နိုင်ခဲ့သည်။ တိုးတက်စေလိုသည့်အရာကို တိုင်းတာနိုင်မည့် အကဲဖြတ်သူများကို ရွေးချယ်ပါ။
- ဒေါင်းလုဒ်လုပ်ထားသော လုပ်ငန်းတစ်ခုချင်းစီ၏ ရလဒ်များတွင် အကဲဖြတ်သူ၏ အကြောင်းပြချက်များက လုပ်ငန်းအဆင့်ရှိ
  `criteria`ကို ကိုးကားဖော်ပြခြင်း မရှိခဲ့ပါ။ ထို့ကြောင့် ၎င်းတို့ကိုသာ အားမကိုးဘဲ `ground_truth` နှင့် အကဲဖြတ်သူများကို အသုံးပြုပါ။
- တစ်ကြိမ်တွင် ကိရိယာများသာပါဝင်သော ကိုယ်စားလှယ်လောင်း၏ ရမှတ်သည် အခြေခံအဆင့်ထက် နိမ့်ခဲ့သည်။ ကိုယ်စားလှယ်လောင်းများ၏ စွမ်းဆောင်ရည် ပိုဆိုးနိုင်သည်။
- `apply` ရေးသားသည် `.agent_configs/<candidate>/`, `baseline_opt_<job>` အရန်ဖိုင်တွဲတစ်ခု၊ ထို့နောက်
  `OPTIMIZATION_CANDIDATE_ID` ဝန်ဆောင်မှုအောက်တွင် `env` ထဲသို့ သတ်မှတ်ပေးပြီး `azure.yaml`၊ ထိုနည်းဖြင့်
  `load_config()` သည် `azd deploy <service-name>`.
- CLI က ပြန်လည်ရေးသားသည် `metadata.yaml` သော့ကို အသုံးပြု၍ `tool_file` (အနည်းကိန်း).
- `azd ai agent init` တွင် သင့်ပရောဂျက်၏ endpoint ကို ရေးသားထည့်သွင်းခဲ့သည် `azure.yaml`; ထိုဖိုင်ကို source control ထဲ မထည့်ပါနှင့်။

---

## ရှင်းလင်းခြင်း

Optimizer လုပ်ဆောင်မှုများသည် သင့်ပရောဂျက်ထဲတွင် အရင်းအမြစ်များ ကျန်ရစ်စေသည်။ ပြီးသွားလျှင် ၎င်းတို့ကို ဖျက်ပါ-

```bash
azd ai agent delete <service-name> --force --no-prompt
```

azd ပရောဂျက်ဖိုင်တွဲမှ ၎င်းကို လုပ်ဆောင်ပါ။ `<service-name>` သည် အောက်ရှိ သော့ဖြစ်သည် `services:` တွင် `azure.yaml`,
ဖြန့်ချိထားသော agent ၏ `name:`နှင့် ကွဲပြားနိုင်သည်။ azd သည် agent အမည်နှင့် မတူညီသော
ဝန်ဆောင်မှုအမည်ကို လက်မခံပါ။ `--force` ကို agent ကို ခေါ်သုံးပြီးနောက် မဖျက်ပါနှင့်။ ၎င်းမရှိပါက ဝန်ဆောင်မှုသည်
HTTP 409 ကို ပြန်ပေးနိုင်သည်၊ အကြောင်းမှာ session များက ဖျက်ခြင်းကို တားဆီးထားသောကြောင့် ဖြစ်သည်။

ဖန်တီးသည့်အရာမှာ agent တစ်ခုတည်း မဟုတ်ပါ။ အလုပ်တစ်ခုစီသည် **အကဲဖြတ်မှုတစ်ခု**
(`agent_optimization_eval_...`)၊ `opt-inline-...` **ဒေတာအစုတစ်ခု**, နှင့် `eval-data-<timestamp>`
အကဲဖြတ်မှု လုပ်ဆောင်မှုတစ်ခုစီအတွက် ဒေတာအစုတစ်ခုကိုလည်း မှတ်ပုံတင်သည်။ ဤသင်ခန်းစာ၏ အတည်ပြုစမ်းသပ်မှုတွင် အလုပ် 3 ခုက အကဲဖြတ်မှု 3 ခုနှင့်
ဒေတာအစု 43 ခု (အကဲဖြတ်မှု လုပ်ဆောင်မှု 40 ခု)ကျန်ရစ်စေခဲ့သည်။ အကဲဖြတ်မှုဆိုင်ရာ အမိန့်များသည် `azure.ai.evaluations`
extension မှလာပြီး ဒေတာအစုဆိုင်ရာ အမိန့်များမှာ သီးခြား `azure.ai.dataset` extension မှလာသည်။ နှစ်ခုလုံးသည်
**Beta**, ဖြစ်ပြီး `microsoft.foundry` package တွင် တစ်ခုမျှ မပါဝင်ပါ။ ၎င်းတို့ကို ထည့်သွင်းပြီးနောက်
azd ပရောဂျက်ဖိုင်တွဲမှ ကျန်ရှိသည့်အရာများကို ဖျက်ပါ-

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

အကဲဖြတ်မှုတစ်ခုကို ဖျက်လိုက်ပါက ၎င်း၏ လုပ်ဆောင်မှုများကို ဖယ်ရှားသော်လည်း ဒေတာအစုများကို မဖယ်ရှားပါ။ ထို့ကြောင့် နှစ်မျိုးလုံးကို ဖျက်ပါ။ `eval-data-`
ရှေ့ဆက်စာလုံးကို အခြား `azd ai eval` လုပ်ငန်းစဉ်များက ချန်ထားခဲ့သော ဒေတာအစုများတွင်လည်း အသုံးပြုထားသည်။ ဥပမာ
[Lesson 13](../lesson-13-agent-cicd/README.md)တွင် ဖြစ်သည်။ ထို့ကြောင့် ရှေ့ဆက်စာလုံးဖြင့် မဖျက်မီ ဒေတာအစုတစ်ခုကို ဖွင့်ပြီး ၎င်း၏ အတန်းများနှင့် ဖန်တီးသည့်
အချိန်ကို စစ်ဆေးပါ။ ဗားရှင်း 1.3.1 တွင် `optimize delete` အမိန့် မရှိသဖြင့် အလုပ်များသည်
`optimize list` မှတ်တမ်းထဲတွင် ကျန်ရှိနေမည်။

---

## ပြဿနာဖြေရှင်းခြင်း

| လက္ခဏာ | ဖြစ်နိုင်သော အကြောင်းရင်း | ဖြေရှင်းနည်း |
| --- | --- | --- |
| `optimize` က HTTP 400 ကို ပြန်ပေးသည် | အစမ်းသုံးဗားရှင်းအတွက် စာရင်းသွင်းမှုကို ခွင့်မပြုထားပါ | အသုံးပြုခွင့်ရရန် Microsoft ကို ဆက်သွယ်ပါ (Learn). |
| `legacy optimization/eval configuration is not supported` | အဟောင်းဖြစ်သော agent `eval.yaml` သို့မဟုတ် `--config` ထိပ်ဆုံးအဆင့်တွင် `agent` သော့ပါဝင်သည့် ဖိုင် | အလံများကို အသုံးပြုပါ၊ `--eval`သို့မဟုတ် လက်ရှိ optimization request ဖိုင်ကို အသုံးပြုပါ။ |
| `a dataset is required` / `at least one evaluator is required` | မရှိပါ `--dataset` သို့မဟုတ် `--evaluator` | နှစ်ခုလုံးကို ပေးပို့ပါ။ |
| `optimization_model ... required` | မရှိပါ `--optimize-model` | ဖြန့်ချိထားသော `gpt-5.1` မော်ဒယ်ကို ပေးပို့ပါ။ |
| စတင်ချိန်တွင် config မတွေ့ပါ | `.agent_configs/baseline` ကို ဖြန့်ချိထားခြင်း မရှိပါ | ဖိုင်တွဲကို `main.py` ၏ ဘေးတွင်ထားပြီး `.agentignore`. |
| အလုပ် ရပ်တန့်နေသည် | ဝန်ဆောင်မှုပြဿနာ | `azd ai agent optimize cancel <operation-id>` ပြီး ပြန်ကြိုးစားပါ။ |
| HTTP 429 | မျှဝေသုံးစွဲသည့် မော်ဒယ် quota | ခဏစောင့်ပြီး ပြန်ကြိုးစားပါ။ အတန်းနှင့် ကိုယ်စားလှယ်လောင်း အရေအတွက်ကို လျှော့သုံးပါ။ |

---

## ရင်းမြစ်များ

- [Agent optimizer ဆိုတာ ဘာလဲ။](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [သင့် agent ကို optimizer အတွက် အဆင်သင့်ဖြစ်အောင် ပြုလုပ်ပါ](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Agent ညွှန်ကြားချက်များ၊ ကျွမ်းကျင်မှုများ၊ ကိရိယာများနှင့် မော်ဒယ်များကို အကောင်းဆုံးဖြစ်အောင် ပြုပြင်ပါ](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [အကဲဖြတ်မှု ဒေတာအစုနှင့် အကဲဖြတ်သူများကို ဖန်တီးပါ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agent optimizer ကုန်ကျစရိတ်နှင့် token အသုံးပြုမှု](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [အမြန်စတင်ရန်- hosted agent ကို အကောင်းဆုံးဖြစ်အောင် ပြုပြင်ပါ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## နောက်တစ်ဆင့်များ

- ပြန်သွားရန်- [Lesson 3: Agent အကဲဖြတ်မှုများ](../lesson-3-agent-evals/README.md) ပိုမိုကောင်းမွန်သော အကဲဖြတ်သူများကို တည်ဆောက်ရန်။
- ဆက်သွားရန်- [Lesson 12: ထုတ်လုပ်မှုပတ်ဝန်းကျင် စောင့်ကြည့်ခြင်း](../lesson-12-production-monitoring/README.md) ထုတ်လုပ်မှုပတ်ဝန်းကျင်ရှိ အကောင်းဆုံးပြုပြင်ထားသော agent ကို စောင့်ကြည့်ရန်။

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->