# သင်ခန်းစာ ၇: Multi-Agent Orchestration နှင့် Agent-to-Agent (A2A)

ရေးသားသူ [သင်ခန်းစာ ၆](../lesson-6-toolbox/README.md) စီမံအုပ်ချုပ်မှုရှိသော tools များနှင့် hosted agents များကို တည်ဆောက်နိုင်ပါသည်။
သို့သော် လက်တွေ့စနစ်များတွင် **agent တစ်ခု** တည်းကို သုံးလေ့မရှိပါ။ အရွယ်အစားချဲ့ထွင်လာသည်နှင့်အမျှ **agent အများအပြား** ကို ပေါင်းစပ်အသုံးပြုရသည် — အချို့ကို သင်
ပိုင်ဆိုင်ပြီး၊ အချို့ကို အခြားအဖွဲ့များက ပိုင်ဆိုင်ကာ၊ အချို့မှာ အခြားအဖွဲ့အစည်းများတွင် လုပ်ဆောင်နေကြသည်။ ဤသင်ခန်းစာတွင်
agents များ မည်သို့ **အတူတကွ လုပ်ဆောင်ကြသည်**.

သင်သည် multi-agent ဒီဇိုင်းပုံစံတစ်မျိုးကို
[သင်ခန်းစာ ၂ `agent-orchestration.py`](../lesson-2-agent-development/README.md)တွင် တွေ့ခဲ့ပြီးဖြစ်သည် — ၎င်းမှာ **တာဝန်လွှဲပြောင်းခြင်း**
ပုံစံဖြစ်ပြီး triage agent က အထူးပြု agent များထံ လမ်းကြောင်းညွှန်ပေးသည် **လုပ်ငန်းစဉ်တစ်ခုတည်းအတွင်း**. ဤသင်ခန်းစာတွင်
တစ်ဆင့်မြင့်သည့်အဆင့်သို့ — **Agent-to-Agent (A2A)**, သီးခြားလွတ်လပ်စွာ လုပ်ဆောင်သော agent များအတွက် ဖွင့်လှစ်ထားသည့် protocol ဖြစ်ပြီး
**ကွန်ရက်ချိတ်ဆက်ဝန်ဆောင်မှုများ** ဖြစ်သည့် agent များကို လုပ်ငန်းစဉ်၊ အဖွဲ့နှင့် အဖွဲ့အစည်း နယ်နိမိတ်များကို ဖြတ်ကျော်၍ အချင်းချင်းခေါ်ယူနိုင်စေသည်။

## သင်ယူမှုရည်မှန်းချက်များ

ဤသင်ခန်းစာအပြီးတွင် သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်ပါမည်-

- ကွာခြားချက်ကို ရှင်းပြရန် **လုပ်ငန်းစဉ်အတွင်း orchestration** (တာဝန်လွှဲပြောင်းခြင်း/လုပ်ငန်းစဉ်များ) နှင့်
  **Agent-to-Agent (A2A)** ဆက်သွယ်မှုတို့အကြား ကွာခြားချက်ကို ရှင်းပြပြီး သင့်လျော်သည့်နည်းလမ်းကို ရွေးချယ်ရန်။
- A2A ၏ အခြေခံအစိတ်အပိုင်းများဖြစ်သော **Agent Card**, **ကျွမ်းကျင်မှုများ**, **လုပ်ငန်းတာဝန်များ**, နှင့် **ရှာဖွေတွေ့ရှိမှု**.
- **ထုတ်ဖော်ပြသရန်** Microsoft Agent Framework agent တစ်ခုကို A2A ဝန်ဆောင်မှုအဖြစ် `A2AExecutor`.
- **အသုံးပြုရန်** အဝေးမှ agent တစ်ခုကို ကွန်ရက်ချိတ်ဆက်ထားသော ပူးတွဲလုပ်ဆောင်သူအဖြစ် `A2AAgent`.
- A2A တွင် လုပ်ငန်းအဆင့်ဆိုင်ရာကိစ္စများကို **လုံခြုံရေး၊ အထောက်အထား၊ စီမံအုပ်ချုပ်မှု၊ စောင့်ကြည့်နိုင်မှုနှင့် ကုန်ကျစရိတ်**.

---

## ကြိုတင်လိုအပ်ချက်များ

1. ပြီးဆုံးထားရန် [သင်ခန်းစာ ၂](../lesson-2-agent-development/README.md) (agent ဖွံ့ဖြိုးတည်ဆောက်ခြင်းနှင့် orchestration).
2. အတွက် **ဆာဗာ**, တစ်ခု **Microsoft Foundry** ပရောဂျက်တစ်ခုနှင့် `gpt-5-codex` deployment တစ်ခု၊ ထို့အပြင်
   **Azure CLI** ဖြင့် အထောက်အထားအတည်ပြုထားရန် `az login`. စက်တွင်း client တွင် Azure အထောက်အထားများ မလိုအပ်ပါ။
3. **Python 3.12+** သင်ခန်းစာ၏ dependency များ ထည့်သွင်းထားပြီး (`python -m pip install -r requirements.txt`
   repository ၏ အမြစ်လမ်းကြောင်းမှ)ဖြစ်သည်။ `agent-framework-a2a` **adapter** သည် prerelease အဆင့်ဖြစ်သည်။ ဤနမူနာတွင်
   1.x A2A Python SDK ၏ `http-server` အပိုအစိတ်အပိုင်းနှင့် Uvicorn ကို အသုံးပြု၍ HTTP ဝန်ဆောင်မှုပေးသည်။
4. သတ်မှတ်ပါ `FOUNDRY_PROJECT_ENDPOINT` အမြစ်လမ်းကြောင်းတွင် `.env`။ သင့် coding deployment တွင် စိတ်ကြိုက်
   အမည်ရှိပါက၊ `FOUNDRY_CODING_MODEL` ကို ထိုအမည်အဖြစ် သတ်မှတ်ပါ။ မူလအမည်မှာ `gpt-5-codex`.

---

## ၁။ Agents များ အတူတကွလုပ်ဆောင်သည့် နည်းလမ်းနှစ်မျိုး

“multi-agent” ပုံစံတစ်မျိုးတည်း မရှိပါ။ သင့် **နယ်နိမိတ်**:

| ပုံစံ | Agents များ လုပ်ဆောင်သည့်နေရာ | ချိတ်ဆက်ပုံ | အသုံးပြုရန်အချိန် |
|---------|------------------|------------------|----------|
| **တာဝန်လွှဲပြောင်းခြင်း / လုပ်ငန်းစဉ်** (သင်ခန်းစာ ၂) | လုပ်ငန်းစဉ်တစ်ခု၊ codebase တစ်ခု | မှတ်ဉာဏ်အတွင်းရှိ graph (`HandoffBuilder`, `WorkflowBuilder`) | Agent အားလုံးကို သင်ပိုင်ဆိုင်ပြီး အတူတကွ deploy လုပ်သည်။ |
| **Agent-to-Agent (A2A)** (ဤသင်ခန်းစာ) | သီးခြားဝန်ဆောင်မှုများ၊ သီးခြား lifecycle များ | ဖွင့်လှစ်ထားသော **A2A protocol** HTTP ပေါ်တွင်၊ **Agent Card များ** | မှတစ်ဆင့် ရှာဖွေတွေ့ရှိနိုင်သည်/Agent များကို မတူညီသောအဖွဲ့များက ပိုင်ဆိုင်ခြင်း၊ အဖွဲ့အစည်းများအလိုက် သီးခြားအရွယ်အစားချဲ့ထွင်ခြင်း သို့မဟုတ် မတူညီသော framework များဖြင့် ရေးသားထားခြင်း။ |

တာဝန်လွှဲပြောင်းခြင်းသည် **အက်ပ်တစ်ခုအတွင်း လမ်းကြောင်းညွှန်ခြင်း**. ဖြစ်ပြီး A2A သည် **agent များကို
သီးခြားဝန်ဆောင်မှုများအဖြစ်** ပေါင်းစပ်ခြင်းဖြစ်သည် — function ခေါ်ဆိုမှုများမှ microservices သို့ ပြောင်းလဲခြင်းနှင့် ဆင်တူသည်။

ဤနေရာတွင် သင်တည်ဆောက်မည့် စိတ်ကြိုက် multi-agent orchestration နှင့် ကွန်ရက်ချိတ်ဆက် A2A ပူးတွဲလုပ်ဆောင်သူများသည် Foundry ရှိ
**hosted-agent** လမ်းကြောင်းနှင့် ကိုက်ညီသည်။ Microsoft 365 Copilot ၏ **custom engine agents** များကလည်း
agent-to-agent အခြေအနေများကို ပံ့ပိုးသည်။
Microsoft Copilot harness **(အစမ်းသုံး)** သည် Foundry တွင် ပါဝင်ပြီးသား subagent များထံ တာဝန်လွှဲနိုင်သော်လည်း
၎င်းသည် သီးခြား deploy လုပ်ထားပြီး ကွန်ရက်ချိတ်ဆက်ထားသော A2A ပူးတွဲလုပ်ဆောင်သူများ၏ နယ်နိမိတ်နှင့် မတူပါ။
Foundry ၏ [စီမံခန့်ခွဲထားသော A2A tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
သည် အဝေးရှိ agent များကို **ခေါ်ဆိုရန်** သီးခြားနည်းလမ်းတစ်ခုဖြစ်သည်- `a2a` protocol 1.0 အတွက်ကို ယေဘုယျအသုံးပြုနိုင်ပြီဖြစ်ပြီး၊
`a2a_preview` protocol 0.3 အတွက်မှာ အစမ်းသုံးအဆင့်ဖြစ်သည်။ ဤနေရာတွင် **ဆာဗာနှင့် client ကို သင်ကိုယ်တိုင် လုပ်ဆောင်ရသည်**;
နမူနာက တစ်ခုမျှ deploy မလုပ်ပေးပါ။

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **၎င်းတို့ကို ပေါင်းစပ်အသုံးပြုနိုင်သည်.** သင်တည်ဆောက်သော orchestrator တွင် `HandoffBuilder` ပါဝင်နိုင်သည် **အဝေးရှိ A2A agent များ**
> ပါဝင်သူများအဖြစ် — ဝန်ဆောင်မှုများသို့ လုပ်ငန်းစဉ်အတွင်း လမ်းကြောင်းညွှန်ပေးပြီး ထိုဝန်ဆောင်မှုများကို မည်သည့်နေရာတွင်မဆို လုပ်ဆောင်စေနိုင်သည်။

---

## ၂။ A2A ၏ အခြေခံအစိတ်အပိုင်းများ

A2A သည် **ဖွင့်လှစ်ထားသော protocol** (ဖြစ်ပြီး Microsoft သီးသန့်မဟုတ်ပါ)ထို့ကြောင့် A2A agent တစ်ခုကို Microsoft
Agent Framework၊ LangGraph၊ စိတ်ကြိုက် code သို့မဟုတ် အခြားကုမ္ပဏီ၏ stack မှ အသုံးပြုနိုင်သည်။ အရေးကြီးသည့်အယူအဆ လေးခုမှာ-

- **Agent Card** — agent ၏ အချက်အလက်များကို ဖော်ပြထားသည့် JSON စာတမ်းငယ်တစ်ခုဖြစ်ပြီး၊ ထုတ်ပြန်ထားသောလိပ်စာမှာ
  `/.well-known/agent-card.json`ဖြစ်သည်။ ၎င်းတွင် agent ၏ **အမည်၊ ဖော်ပြချက်၊ URL၊ ဗားရှင်း၊
  ကျွမ်းကျင်မှုများနှင့် လုပ်ဆောင်နိုင်စွမ်းများ ပါဝင်သည်**. ဤနည်းဖြင့် client က **ရှာဖွေသိရှိသည်** အဝေးရှိ agent တစ်ခုက မည်သည့်အရာများ လုပ်ဆောင်နိုင်ကြောင်း။
- **ကျွမ်းကျင်မှုများ** — agent က လုပ်ဆောင်နိုင်ကြောင်း ကြေညာထားသောအရာများ (`id`, `name`, `description`, `tags`,
  `examples`)ဖြစ်သည်။ Client များသည် (မော်ဒယ်များနှင့်အတူ) ၎င်းတို့ကို အသုံးပြုပြီး agent ကို ခေါ်သင့်မသင့် ဆုံးဖြတ်သည်။
- **လုပ်ငန်းတာဝန်များ** — ဝန်ဆောင်မှုတစ်ခုသည် message ကို တိုက်ရိုက်ပြန်ပို့နိုင်သလို တောင်းဆိုချက်ကို **လုပ်ငန်းတာဝန်** (အဖြစ် တင်သွင်းပြီးနောက် →
  လုပ်ဆောင်နေသည် → ပြီးစီးသည်/သို့မဟုတ် မအောင်မြင်ပါ)။ ဤဆာဗာသည် လုပ်ငန်းတာဝန်များကို မှတ်ဉာဏ်အတွင်း ခြေရာခံပြီး agent ၏
  stream လုပ်ထားသောစာသားကို **artifact**: အဖြစ် ထုတ်ပြန်သည် — ပြီးစီးသည့်လုပ်ငန်းတာဝန်မှ client က ဖတ်ရှုရသည့် ရလဒ်ဖြစ်သည်။
- **ရှာဖွေတွေ့ရှိမှု** — URL တစ်ခုသာပေးထားသော client သည် Agent Card ကို ရယူပြီး agent ကို မည်သို့ခေါ်ဆိုရမည်ကို သိရှိသည်။

---

## ၃။ Agent တစ်ခုကို A2A ဝန်ဆောင်မှုအဖြစ် ထုတ်ဖော်ပြသခြင်း — `a2a_server.py`

တည်ဆောက်ရန် **တည်ဆောက်ခြင်း/ဝန်ဆောင်မှုပေးခြင်း** талбарသည် coding assistant ကို `A2AExecutor`ээр бүрхэнэ. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` Agent Card нь хоёр зүйл хийнэ. Эхлээд
ကြေညာသည် `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: client က
message ကို ဘယ်နေရာသို့ပို့ရမည်နှင့် ၎င်းကို မည်သို့ encode လုပ်ရမည်ကို သိရှိစေသည်။ ဒုတိယအနေဖြင့် ဆာဗာက route နှစ်ခုကို တပ်ဆင်ပေးသည်-

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

agent code သည် **မပြောင်းလဲကြောင်း** — `A2AExecutor` သတိပြုပါ။ adapter က သင့်ရှိပြီးသား agent ကို protocol နှင့် ကိုက်ညီအောင် ပြုလုပ်ပေးသည်။
နမူနာ၏ `FoundryTextExecutor` သည် Responses stream ၏ အသေးစိတ်တစ်ခုကို ထိန်းသိမ်းထားသည်- နောက်ဆုံး
စာသား snapshot **သည်** အဖြေကို ဒုတိယအကြိမ် ထပ်ပေါင်းထည့်မည့်အစား stream မှ အပိုင်းအစများကို အစားထိုးသည်။
Agent Card ကြောင့် ၎င်းကို **ရှာဖွေတွေ့ရှိနိုင်ပြီး** မည်သည့် A2A client မဆို အသုံးပြုနိုင်သည်။

---

## ၄။ အဝေးရှိ agent တစ်ခုကို အသုံးပြုခြင်း — `a2a_client.py`

အသုံးပြုရန် **အသုံးပြုခြင်း** ဘက်သည် အဝေးရှိ agent တစ်ခုနှင့် ချိတ်ဆက်သည် **URL မှတစ်ဆင့်**, ၎င်း၏ Agent Card ကို ရယူကာ ၎င်းကို
ဒေသတွင်း agent တစ်ခုကဲ့သို့ပင် ခေါ်ဆိုသည်။ ကြည့်ရန် [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

ဤနေရာတွင် `url` ယုံကြည်စိတ်ချရသော ဆာဗာ၏ အခြေခံ URL ဖြစ်သည်။ `url` ကို `A2AAgent` သာ ဖြတ်သန်းပေးပါက
ထုတ်ပြန်ထားသည့် card ကို ရယူမည့်အစား အနည်းဆုံး card တစ်ခုကို တည်ဆောက်မည်ဖြစ်သည်။

ဤသည် A2A ၏ အဓိကရည်ရွယ်ချက်ဖြစ်သည်- ခေါ်ဆိုသူဘက်မှကြည့်လျှင် အဝေးရှိ agent တစ်ခုသည် အခြားမည်သည့်
`agent_framework` agent မဆိုကဲ့သို့ လုပ်ဆောင်သည်။ ထို့ကြောင့် ၎င်းကို workflow ထဲ ထည့်နိုင်သလို တာဝန်လွှဲနိုင်သည် — ၎င်းသည်
အခြားလုပ်ငန်းစဉ်၊ အခြားစက်တစ်လုံးတွင် အခြားအဖွဲ့က ပိုင်ဆိုင်၍ လုပ်ဆောင်နေသော်လည်း။

### အစမှအဆုံး လုပ်ဆောင်ကြည့်ပါ

ဤ command များကို **repository ၏ အမြစ်လမ်းကြောင်း**, မှ terminal နှစ်ခုစလုံးတွင် သင်ခန်းစာ၏ ပတ်ဝန်းကျင်ကို အသုံးပြု၍ လုပ်ဆောင်ပါ။

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

coding assistant ၏ တုံ့ပြန်ချက်ကို A2A protocol မှတစ်ဆင့် ရရှိလာသည်ကို တွေ့ရပါမည်။ ထုတ်ပြန်ထားသော Agent Card ကိုကြည့်ရန် browser တွင်
`http://localhost:9000/.well-known/agent-card.json` ကို ဖွင့်ပါ။
port 9000 ကို အသုံးပြုနေပါက `A2A_PORT` နှင့် `A2A_SERVER_URL` ထဲရှိ `.env`ကို နှစ်နေရာစလုံးတွင် ပြောင်းပါ။ `A2A_HOST`
ကို loopback ပေါ်တွင်သာ ထားပါ- ဤသရုပ်ပြတွင် **အထောက်အထားစစ်ဆေးမှု မရှိပါ**. Ctrl+C ဖြင့် ဆာဗာကို ရပ်ပါ။

**Azure မရှိပါက:** လုပ်ဆောင်ရန် `python -m unittest discover -s tests -p test_toolbox_a2a.py`။ A2A
စမ်းသပ်မှုသည် အသုံးပြုနိုင်သော loopback port တစ်ခုတွင် ဆာဗာကို စတင်ပြီး Agent Card ကို ရှာဖွေကာ တကယ့်
JSON-RPC တောင်းဆိုမှုတစ်ခုကို `A2AAgent`မှတစ်ဆင့် ပေးပို့သည်။ မော်ဒယ်ကို အခြေခံထားသော agent တစ်ခုတည်းကိုသာ အဆုံးအဖြတ်တူညီသော agent ဖြင့် အစားထိုးထားသည်။

---

## ၅။ လုပ်ငန်းအဆင့်ဆိုင်ရာ ကိစ္စများ

Agent များကို ကွန်ရက်ချိတ်ဆက်ဝန်ဆောင်မှုများအဖြစ် ပြောင်းလဲခြင်းသည် ဖြန့်ဝေစနစ်တိုင်းတွင် ရှိသည့် တူညီသောကိစ္စများကို ဖြစ်ပေါ်စေသည် —
AI အတွက် သီးသန့်ကိစ္စအချို့လည်း ပါဝင်သည်-

- **အထောက်အထားနှင့် အထောက်အထားစစ်ဆေးခြင်း.** Agent Card ရှိ `security_schemes` နှင့် `security_requirements`
  **တို့သည်**, အထောက်အထားစစ်ဆေးမှုကို ဖော်ပြသော်လည်း အတည်မပြုပါ။ Deploy မလုပ်မီ အထောက်အထားစစ်ဆေးမှုကို အတည်ပြုလုပ်ဆောင်ပြီး
  ခေါ်ဆိုသူတစ်ဦးချင်းစီ၏ လုပ်ငန်းတာဝန်နှင့် context ID များအတွက် ခွင့်ပြုချက်စစ်ဆေးပါ။ Client များသည် အထောက်အထားများကို
  `auth_interceptor`ဖြင့် ထည့်သွင်းပေးနိုင်သည်။ ကွန်ရက်ချိတ်ဆက်ပူးတွဲလုပ်ဆောင်သူများအတွက် HTTPS နှင့် ယုံကြည်စိတ်ချရသော agent URL များကို အသုံးပြုပါ။
- **စီမံအုပ်ချုပ်မှု.** A2A ကို [သင်ခန်းစာ ၆ ၏ Toolbox](../lesson-6-toolbox/README.md)နှင့် ပေါင်းစပ်ပါ- အဝေးရှိ
  agent တစ်ခုကို **A2A tool** အဖြစ် စီမံအုပ်ချုပ်ထားသော toolbox အတွင်း ထုတ်ပြန်နိုင်သည်။ ထိုအခါ RBAC၊ အထောက်အထားထည့်သွင်းပေးခြင်း
  နှင့် guardrail မူဝါဒများကို ဗဟိုမှ သက်ရောက်စေနိုင်သည်။
- **စောင့်ကြည့်နိုင်မှု.** တောင်းဆိုမှုသည် ယခုအခါ လုပ်ငန်းစဉ်နယ်နိမိတ်များကို ဖြတ်ကျော်သွားသောကြောင့် ခေါ်ဆိုမှုတစ်လျှောက် tracing ကို ဆက်လက်ပေးပို့ပါ။
  ဖွင့်ပါ [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) ကို **နှစ်ဖက်စလုံးတွင်** —
  orchestrator နှင့် အဝေးရှိ agent တစ်ခုချင်းစီတွင် ဖွင့်ထားပါက အစမှအဆုံး trace တစ်ခုတည်းကို ရရှိမည်ဖြစ်သည်။
- **ဗားရှင်းသတ်မှတ်ခြင်း.** Agent Card တွင် `version`ပါရှိသည်။ ၎င်းကို API တစ်ခုကဲ့သို့ သဘောထားပါ- ထပ်တိုးပြောင်းလဲမှုများသည် ဘေးကင်းသော်လည်း
  ကျွမ်းကျင်မှုတစ်ခု၏ စာချုပ်ကို ချိုးဖောက်သည့်ပြောင်းလဲမှုအတွက် ဗားရှင်းအသစ်နှင့် အသုံးပြုသူများအတွက် ပြောင်းရွှေ့ကာလ လိုအပ်သည်။
- **ယုံကြည်စိတ်ချရမှု.** အဝေးရှိ agent များသည် သီးခြားစီ ချို့ယွင်းနိုင်သည်။ အချိန်ကုန်ဆုံးမှုကို သတ်မှတ်ပြီး (`A2AAgent(timeout=...)`) နှင့်
  တစ်စိတ်တစ်ပိုင်းချို့ယွင်းမှုကို ကိုင်တွယ်ပါ။ `InMemoryTaskStore` ပြန်လည်စတင်ပါက လုပ်ငန်းတာဝန်များ ပျောက်ဆုံးသည်။ ထုတ်လုပ်မှုပတ်ဝန်းကျင်ရှိ replica များအတွက်
  ပိုင်ဆိုင်မှုစစ်ဆေးမှုပါသော မျှဝေသုံး၊ အမြဲတမ်းသိမ်းဆည်းနိုင်သည့် store တစ်ခု လိုအပ်သည်။
- **ကုန်ကျစရိတ်.** အဝေးရှိ agent တစ်ခုသည် model ခေါ်ဆိုမှု သုညကြိမ်၊ တစ်ကြိမ် သို့မဟုတ် အကြိမ်များစွာ ပြုလုပ်နိုင်သည်။ Fan-out လုပ်ခြင်းက token
  အသုံးစရိတ်ကို တိုးစေနိုင်သည်။ ထို့ကြောင့် အများအပြားထံ ဖြန့်ပို့ခြင်းထက် **သင့်လျော်သော** agent တစ်ခုထံ လမ်းကြောင်းညွှန်ပေးခြင်းကို ဦးစားပေးပါ။

ပူးတွဲလုပ်ဆောင်သူကို ချက်ချင်းမခေါ်ဘဲ အချိန်ဇယား သို့မဟုတ် event အလိုက် နောက်မှ လုပ်ဆောင်စေလိုပါက ကြည့်ရန်
[သင်ခန်းစာ ၁၀: routines](../lesson-10-routines/README.md) (အစမ်းသုံး).

---

## လက်တွေ့လေ့ကျင့်ခန်းများ

1. **ဒုတိယဝန်ဆောင်မှုတစ်ခု ထည့်ပါ.** ကူးယူပါ `a2a_server.py` ကို အသုံးပြုပြီး **employee-search** agent ကို port
   9001 တွင် ၎င်း၏ကိုယ်ပိုင် Agent Card နှင့် ကျွမ်းကျင်မှုများဖြင့် ထုတ်ဖော်ပြသပါ။ နှစ်ခုစလုံးကို လုပ်ဆောင်ပြီး client ကို တစ်ခုစီခေါ်စေပါ။
2. **အဝေးရှိ ပူးတွဲလုပ်ဆောင်သူများကို orchestration လုပ်ပါ.** သေးငယ်သော `HandoffBuilder` (သို့မဟုတ် ရိုးရိုး router တစ်ခုကို) တည်ဆောက်ပြီး ၎င်း၏ပါဝင်သူများတွင်
   နှစ်ခုကို `A2AAgent`သင့်ဝန်ဆောင်မှုနှစ်ခုကို ညွှန်ပြသော s များအဖြစ် ထည့်ပါ။ မေးခွန်းတစ်ခုကို သင့်လျော်သည့်နေရာသို့ လမ်းကြောင်းညွှန်ပါ။
3. **လုံခြုံအောင်ပြုလုပ်ပါ.** တစ်ခုကို `auth_interceptor` client ထဲသို့ ထည့်ပြီး ဆာဗာတွင် bearer token လိုအပ်စေပါ။
   token မရှိပါက မည်သည့်အရာ ပျက်သွားမည်နည်း။ ထုတ်လုပ်မှုပတ်ဝန်းကျင်တွင် token ကို မည်သည့်နေရာ၌ သိမ်းဆည်းမည်နည်း။
4. **တာဝန်လွှဲပြောင်းခြင်းနှင့် A2A.** စာပိုဒ်တိုနှစ်ပိုဒ်ရေးပါ- သင်ခန်းစာ ၂ မှ လုပ်ငန်းစဉ်အတွင်း
   တာဝန်လွှဲပြောင်းမှုကို မည်သည့်အခါ ဆက်သုံးမည်နည်း၊ A2A ၏ ပိုမိုရှုပ်ထွေးမှုကို မည်သည့်အခါ လက်ခံသင့်သနည်း။ တစ်ခုစီအတွက် လက်တွေ့ဥပမာတစ်ခု ပေးပါ။

---

## အရင်းအမြစ်များ

- [ကိုယ်တိုင် host လုပ်ထားသော A2A agent များ — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Workflow စွမ်းရည်များနှင့် multi-agent orchestration — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A protocol သတ်မှတ်ချက်](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service မှ A2A endpoint သို့ ချိတ်ဆက်ခြင်း](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service အကြောင်း](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ရှိ prompt agent များ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness ကို prompt agent များနှင့် အသုံးပြုခြင်း (အစမ်းသုံး)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted-agent ခံနိုင်ရည်](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness အသုံးပြုသော agent များ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative နှင့် custom engine agent များကို နှိုင်းယှဉ်ခြင်း](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework နှင့် Foundry Agent Service ပေါင်းစည်းမှု](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework ဖြင့် အဝေးရှိ A2A agent များသို့ ချိတ်ဆက်ခြင်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**ယခင်:** [သင်ခန်းစာ ၆ — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->