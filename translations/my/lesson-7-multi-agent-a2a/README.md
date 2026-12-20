# သင်ခန်းစာ ၇: Multi-Agent Orchestration နှင့် Agent-to-Agent (A2A)

ရေးသားသူ [သင်ခန်းစာ ၆](../lesson-6-toolbox/README.md) စီမံခန့်ခွဲမှုစည်းမျဉ်းများနှင့်အညီ အသုံးပြုနိုင်သော ကိရိယာများနှင့် hosted agent များကို တည်ဆောက်နိုင်သည်။
သို့သော် လက်တွေ့စနစ်များတွင် **တစ်ခုတည်းသော** agent ကို အသုံးပြုခဲသည်။ အရွယ်အစားကြီးလာသည်နှင့်အမျှ **အများအပြားသော** agent များကို ပေါင်းစပ်အသုံးပြုရသည် — အချို့ကို သင်
ပိုင်ဆိုင်ပြီး အချို့ကို အခြားအဖွဲ့များက ပိုင်ဆိုင်ကာ အချို့မှာ လုံးဝအခြားအဖွဲ့အစည်းများတွင် လုပ်ဆောင်နေသည်။ ဤသင်ခန်းစာတွင်
agent များ အတူတကွ **လုပ်ဆောင်ပုံ**.

အရင်က multi-agent ဒီဇိုင်းပုံစံတစ်မျိုးကို
[သင်ခန်းစာ ၂ ၏ `agent-orchestration.py`](../lesson-2-agent-development/README.md)မှာ တွေ့ဖူးပြီးဖြစ်သည် — ၎င်းမှာ **လွှဲပြောင်းပေးသည့်**
ပုံစံဖြစ်ပြီး triage agent က အထူးပြု agent များထံ လမ်းကြောင်းပေးပို့သည် **လုပ်ငန်းစဉ်တစ်ခုတည်းအတွင်း**. ဤသင်ခန်းစာတွင် ပိုမို
မြင့်မားသော အဆင့်တစ်ခု — **Agent-to-Agent (A2A)**, လွတ်လပ်စွာ လုပ်ဆောင်နေသော agent များအတွက် ဖွင့်လှစ်ထားသည့် protocol ဖြစ်ပြီး
**ကွန်ရက်ပေါ်ရှိ ဝန်ဆောင်မှုများ** အဖြစ် လုပ်ငန်းစဉ်၊ အဖွဲ့နှင့် အဖွဲ့အစည်းနယ်နိမိတ်များကို ဖြတ်ကျော်၍ အချင်းချင်းခေါ်ဆိုနိုင်သည်။

## သင်ယူမှုရည်မှန်းချက်များ

ဤသင်ခန်းစာအပြီးတွင် သင်သည် အောက်ပါတို့ကို လုပ်ဆောင်နိုင်မည်ဖြစ်သည်-

- အောက်ပါတို့၏ ကွာခြားချက်ကို ရှင်းပြပါ- **လုပ်ငန်းစဉ်အတွင်း orchestration** (handoff/workflow များ) နှင့်
  **Agent-to-Agent (A2A)** ဆက်သွယ်မှု၊ ထို့နောက် သင့်လျော်သည့်နည်းလမ်းကို ရွေးချယ်ပါ။
- A2A ၏ အခြေခံအစိတ်အပိုင်းများကို ဖော်ပြပါ- **Agent Card**, **ကျွမ်းကျင်မှုများ**, **လုပ်ငန်းတာဝန်များ**, နှင့် **ရှာဖွေတွေ့ရှိမှု**.
- **ဖော်ထုတ်အသုံးပြုနိုင်အောင် ပြုလုပ်ပါ** Microsoft Agent Framework agent ကို A2A ဝန်ဆောင်မှုအဖြစ် `A2AExecutor`.
- **အသုံးပြုပါ** ကွန်ရက်ပေါ်ရှိ peer အဖြစ် remote agent ကို `A2AAgent`.
- A2A တွင် လုပ်ငန်းအဆင့်ဆိုင်ရာ ကိစ္စရပ်များကို အသုံးချပါ- **လုံခြုံရေး၊ အထောက်အထား၊ စီမံခန့်ခွဲမှု၊ စောင့်ကြည့်လေ့လာနိုင်မှုနှင့် ကုန်ကျစရိတ်**.

---

## ကြိုတင်လိုအပ်ချက်များ

1. ပြီးမြောက်ထားရမည် [သင်ခန်းစာ ၂](../lesson-2-agent-development/README.md) (agent တည်ဆောက်ခြင်းနှင့် orchestration).
2. အတွက် **ဆာဗာ**, တစ်ခု **Microsoft Foundry** ပရောဂျက်တစ်ခုနှင့် `gpt-5-codex` deployment တစ်ခု၊ ထို့အပြင်
   **Azure CLI** ဖြင့် အထောက်အထားစစ်ဆေးပြီးဖြစ်ရမည် `az login`. စက်တွင်း client အတွက် Azure အထောက်အထားများ မလိုအပ်ပါ။
3. **Python 3.12+** သင်တန်း၏ dependencies များ ထည့်သွင်းထားပြီး (`python -m pip install -r requirements.txt`
   repository ၏ root မှ)။ `agent-framework-a2a` **adapter** သည် prerelease ဖြစ်သည်။ နမူနာတွင်
   1.x A2A Python SDK ၏ `http-server` extra နှင့် Uvicorn ကို အသုံးပြုပြီး HTTP ကို ဆောင်ရွက်ပေးသည်။
4. သတ်မှတ်ပါ `FOUNDRY_PROJECT_ENDPOINT` root ထဲတွင် `.env`။ သင့် coding deployment တွင် စိတ်ကြိုက်
   အမည်ရှိပါက `FOUNDRY_CODING_MODEL` ကို ထိုအမည်အဖြစ် သတ်မှတ်ပါ။ မူလအမည်မှာ `gpt-5-codex`.

---

## ၁။ Agent များ အတူတကွ လုပ်ဆောင်နိုင်သည့် နည်းလမ်းနှစ်မျိုး

“multi-agent” ပုံစံတစ်မျိုးတည်း မရှိပါ။ သင့် **နယ်နိမိတ်**:

| ပုံစံ | agent များ လုပ်ဆောင်သည့်နေရာ | ချိတ်ဆက်ပုံ | အသုံးပြုသင့်သည့်အချိန် |
|---------|------------------|------------------|----------|
| **Handoff / Workflow** (သင်ခန်းစာ ၂) | လုပ်ငန်းစဉ်တစ်ခု၊ codebase တစ်ခု | မှတ်ဉာဏ်အတွင်းရှိ graph (`HandoffBuilder`, `WorkflowBuilder`) | agent အားလုံးကို သင်ပိုင်ဆိုင်ပြီး အတူတကွ deploy လုပ်သည်။ |
| **Agent-to-Agent (A2A)** (ဤသင်ခန်းစာ) | သီးခြားဝန်ဆောင်မှုများ၊ သီးခြားလည်ပတ်သက်တမ်းများ | ဖွင့်လှစ်ထားသော **A2A protocol** HTTP ပေါ်မှ၊ ရှာဖွေတွေ့ရှိရာတွင် အသုံးပြုသည့် **Agent Card များမှတစ်ဆင့်** | agent များကို မတူညီသောအဖွဲ့များက ပိုင်ဆိုင်သည်/သို့မဟုတ် အဖွဲ့အစည်းများက ပိုင်ဆိုင်ပြီး၊ လွတ်လပ်စွာ အရွယ်ချဲ့နိုင်ကာ မတူညီသော framework များဖြင့် ရေးသားထားသည်။ |

Handoff သည် **အက်ပလီကေးရှင်းအတွင်း လမ်းကြောင်းပေးပို့ခြင်း**. ဖြစ်ပြီး A2A သည် **agent များကို
သီးခြားဝန်ဆောင်မှုများ** အဖြစ် ပေါင်းစပ်အသုံးပြုခြင်းဖြစ်သည် — function call များမှ microservice များသို့ ကူးပြောင်းခြင်းနှင့် ဆင်တူသည်။

ဤနေရာတွင် သင်တည်ဆောက်မည့် စိတ်ကြိုက် multi-agent orchestration နှင့် ကွန်ရက်ချိတ်ဆက် A2A peer များသည် Foundry ၏
**hosted-agent** လမ်းကြောင်းတွင် ပါဝင်သည်။ Microsoft 365 Copilot **custom engine agent များ** သည်လည်း
agent-to-agent အခြေအနေများကို ပံ့ပိုးပေးသည်။
Microsoft Copilot harness **(အစမ်းသုံး)** Foundry တွင် built-in subagent များထံ တာဝန်လွှဲပေးနိုင်သော်လည်း
၎င်းသည် သီးခြား deploy လုပ်ထားပြီး ကွန်ရက်ချိတ်ဆက်ထားသော A2A peer များ၏ နယ်နိမိတ်နှင့် မတူပါ။
Foundry ၏ [စီမံခန့်ခွဲထားသော A2A ကိရိယာ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
သည် remote agent များကို **ခေါ်ဆိုရန်** သီးခြားနည်းလမ်းတစ်ခုဖြစ်သည်- `a2a` protocol 1.0 အတွက် ယေဘုယျအသုံးပြုနိုင်ပြီဖြစ်ပြီး
`a2a_preview` protocol 0.3 အတွက်မူ အစမ်းသုံးအဆင့်တွင် ရှိနေဆဲဖြစ်သည်။ ဤနေရာတွင် သင်ကိုယ်တိုင် **ဆာဗာနှင့် client ကို လုပ်ဆောင်သည်**;
နမူနာက ၎င်းတို့ကို deploy မလုပ်ပါ။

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

> **၎င်းတို့ကို ပေါင်းစပ်အသုံးပြုသည်.** သင်တည်ဆောက်သော orchestrator သည် `HandoffBuilder` ထည့်သွင်းထားနိုင်သည် **remote A2A agent များကို**
> ပါဝင်သူများအဖြစ် — လုပ်ငန်းစဉ်အတွင်း လမ်းကြောင်းပေးပို့ရာမှ မည်သည့်နေရာတွင်မဆို လုပ်ဆောင်နေသော ဝန်ဆောင်မှုများထံသို့။

---

## ၂။ A2A ၏ အခြေခံအစိတ်အပိုင်းများ

A2A သည် **ဖွင့်လှစ်ထားသော protocol** (ဖြစ်ပြီး Microsoft သီးသန့်မဟုတ်ပါ)၊ ထို့ကြောင့် A2A agent ကို Microsoft
Agent Framework၊ LangGraph၊ စိတ်ကြိုက် code သို့မဟုတ် အခြားကုမ္ပဏီ၏ stack မှ အသုံးပြုနိုင်သည်။ အရေးကြီးသော အယူအဆလေးခုမှာ-

- **Agent Card** — agent ၏ အချက်အလက်များကို ကြော်ငြာဖော်ပြသည့် JSON စာရွက်စာတမ်းငယ်တစ်ခုဖြစ်ပြီး
  `/.well-known/agent-card.json`နေရာတွင် ထုတ်ပြန်ထားကာ agent ၏ **အမည်၊ ဖော်ပြချက်၊ URL၊ ဗားရှင်း၊
  ကျွမ်းကျင်မှုများနှင့် စွမ်းဆောင်ရည်များကို ကြေညာသည်**. ဤနည်းဖြင့် client က **ရှာဖွေသိရှိ** ၍ remote agent က ဘာလုပ်နိုင်သည်ကို သိရှိသည်။
- **ကျွမ်းကျင်မှုများ** — agent လုပ်ဆောင်နိုင်သည့်အရာများကို ကြေညာထားခြင်း (`id`, `name`, `description`, `tags`,
  `examples`). Client များ (နှင့် model များ) သည် ၎င်းတို့ကို အသုံးပြု၍ ထို agent ကို ခေါ်သင့်မသင့် ဆုံးဖြတ်သည်။
- **လုပ်ငန်းတာဝန်များ** — ဝန်ဆောင်မှုတစ်ခုသည် message ကို တိုက်ရိုက်ပြန်ပေးနိုင်သလို တောင်းဆိုချက်တစ်ခုကို **လုပ်ငန်းတာဝန်** (တစ်ခုအဖြစ် တင်သွင်းပြီးနောက် →
  လုပ်ဆောင်နေသည် → ပြီးစီးသည်/သို့မဟုတ် မအောင်မြင်ပါ)အဖြစ်လည်း ခြေရာခံနိုင်သည်။ ဤဆာဗာသည် လုပ်ငန်းတာဝန်များကို မှတ်ဉာဏ်အတွင်း ခြေရာခံပြီး agent ၏
  stream လုပ်ထားသော စာသားကို **artifact**: အဖြစ် ထုတ်ပြန်သည် — ပြီးစီးသွားသော လုပ်ငန်းတာဝန်မှ client က ဖတ်ယူသည့် ရလဒ်ဖြစ်သည်။
- **ရှာဖွေတွေ့ရှိမှု** — URL တစ်ခုသာ ရရှိထားသော client သည် Agent Card ကို ရယူပြီး agent ကို မည်သို့ခေါ်ဆိုရမည်ကို သိရှိသည်။

---

## ၃။ Agent ကို A2A ဝန်ဆောင်မှုအဖြစ် ဖော်ထုတ်ခြင်း — `a2a_server.py`

အဆိုပါ **တည်ဆောက်ခြင်း/ဆောင်ရွက်ပေးခြင်း** ဘက်သည် coding assistant ကို `A2AExecutor`ဖြင့် ပတ်လည်ထုပ်ပိုးထားသည်။
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` တွင် ၎င်း၏ Agent Card သည်
ကြေညာသည် `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`— client သည်
message ကို မည်သည့်နေရာသို့ ပို့ရမည်နှင့် မည်သို့ encode လုပ်ရမည်ийг хоёуланг нь သိရှိသည်။ ဒုгаарт၊ ဆာဗာသည် route နှစ်ခုကို ချိတ်ဆက်ပေးသည်-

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

agent code သည် **မပြောင်းလဲကြောင်း** — `A2AExecutor` သတိပြုပါ — သင့်ရှိပြီးသား agent ကို protocol နှင့် ကိုက်ညီအောင် ပြုပြင်ပေးသည်။
နမူနာ၏ `FoundryTextExecutor` သည် Responses stream ၏ အသေးစိတ်တစ်ခုကို ထိန်းသိမ်းထားသည်- နောက်ဆုံး
စာသား snapshot သည် **အစားထိုးသည်** အဖြေကို ဒုတိယအကြိမ် ထပ်မပေါင်းဘဲ stream လုပ်ထားသော အပိုင်းအစများကို။
Agent Card ကြောင့် ၎င်းကို **ရှာဖွေတွေ့ရှိနိုင်ပြီး** မည်သည့် A2A client မဆို အသုံးပြုနိုင်သည်။

---

## ၄။ Remote agent ကို အသုံးပြုခြင်း — `a2a_client.py`

အဆိုပါ **အသုံးပြုခြင်း** ဘက်သည် remote agent တစ်ခုနှင့် ချိတ်ဆက်သည် **URL ဖြင့်**, ၎င်း၏ Agent Card ကို ရယူပြီး ၎င်းကို ခေါ်ဆိုသည်
စက်တွင်း agent တစ်ခုကဲ့သို့ပင်။ ကြည့်ပါ [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

ဤနေရာတွင် `url` ယုံကြည်စိတ်ချရသော ဆာဗာ၏ အခြေခံ URL ဖြစ်သည်။ `url` ကိုသာ `A2AAgent` ပေးပို့ပါက
ထုတ်ပြန်ထားသော card ကို ရယူမည့်အစား အနည်းဆုံး card တစ်ခုကို တည်ဆောက်မည်ဖြစ်သည်။

ဒါကပဲ A2A ရဲ့ အဓိကရည်ရွယ်ချက်ဖြစ်သည်- ခေါ်ဆိုသူဘက်မှကြည့်လျှင် remote agent သည် အခြား
`agent_framework` agent တစ်ခုကဲ့သို့ အလုပ်လုပ်သဖြင့် workflow ထဲ ထည့်နိုင်သလို ၎င်းထံ handoff လုပ်နိုင်သည် — ၎င်းသည် လုပ်ဆောင်နေသော်လည်း
မတူညီသော process၊ မတူညီသောစက်နှင့် မတူညီသောအဖွဲ့၏ ပိုင်ဆိုင်မှုအောက်တွင် ဖြစ်သည်။

### အစမှအဆုံး လုပ်ဆောင်ကြည့်ပါ

ဤ command များကို **repository root**, မှ terminal နှစ်ခုလုံးတွင် သင်တန်းပတ်ဝန်းကျင်ကို အသုံးပြုပြီး လုပ်ဆောင်ပါ။

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

coding assistant ၏ တုံ့ပြန်မှုကို A2A protocol မှတစ်ဆင့် ရောက်လာသည်ကို တွေ့ရမည်။ ထုတ်ပြန်ထားသော Agent Card ကို ကြည့်ရန် browser တွင်
`http://localhost:9000/.well-known/agent-card.json` ကို ဖွင့်ပါ။
port 9000 ကို အသုံးပြုနေပါက `A2A_PORT` နှင့် `A2A_SERVER_URL` တို့ကို `.env`တွင် ပြောင်းလဲပါ။ `A2A_HOST`
ကို loopback တွင်သာထားပါ- ဒီသရုပ်ပြတွင် **အထောက်အထားစစ်ဆေးမှု မရှိပါ**. Ctrl+C ဖြင့် ဆာဗာကို ရပ်ပါ။

**Azure မရှိဘဲ:** လုပ်ဆောင်ပါ `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
စမ်းသပ်မှုသည် ရရှိနိုင်သော loopback port တစ်ခုတွင် ဆာဗာကို စတင်ကာ Agent Card ကို ရှာဖွေပြီး တကယ့်
JSON-RPC တောင်းဆိုချက်ကို `A2AAgent`မှတစ်ဆင့် ပို့သည်။ model ကို အသုံးပြုသော agent တစ်ခုတည်းကိုသာ သတ်မှတ်ရလဒ်ပေးသည့် agent ဖြင့် အစားထိုးထားသည်။

---

## ၅။ လုပ်ငန်းအဆင့်ဆိုင်ရာ ကိစ္စရပ်များ

Agent များကို ကွန်ရက်ဝန်ဆောင်မှုများအဖြစ် ပြောင်းလဲခြင်းသည် ဖြန့်ဝေထားသော စနစ်တိုင်းတွင် ရှိသည့် ကိစ္စရပ်များကို ဖြစ်ပေါ်စေသည် —
ထို့အပြင် AI အတွက် သီးသန့်အချက်အချို့လည်း ရှိသည်-

- **အထောက်အထားနှင့် အတည်ပြုခြင်း.** Agent Card ရှိ `security_schemes` နှင့် `security_requirements`
  **တို့သည်**, အတည်ပြုခြင်းအကြောင်း ဖော်ပြသော်လည်း လက်တွေ့အတည်မပြုပါ။ Deploy မလုပ်မီ အတည်ပြုခြင်းကို မဖြစ်မနေဆောင်ရွက်စေပြီး
  ခေါ်ဆိုသူတစ်ဦးချင်းစီ၏ လုပ်ငန်းတာဝန်နှင့် context ID များကို ခွင့်ပြုချက်စစ်ဆေးပါ။ Client များသည် အထောက်အထားများကို
  `auth_interceptor`တစ်ခုဖြင့် ပူးတွဲနိုင်သည်။ ကွန်ရက်ချိတ်ဆက် peer များအတွက် HTTPS နှင့် ယုံကြည်စိတ်ချရသော agent URL များကို အသုံးပြုပါ။
- **စီမံခန့်ခွဲမှု.** A2A ကို [သင်ခန်းစာ ၆ ၏ Toolbox](../lesson-6-toolbox/README.md)နှင့် ပေါင်းစပ်ပါ- remote
  agent တစ်ခုကို **A2A ကိရိယာ** အဖြစ် စီမံခန့်ခွဲထားသော toolbox အတွင်း ထုတ်ပြန်နိုင်ပြီး RBAC၊ အထောက်အထားထည့်သွင်းမှု၊
  နှင့် ကာကွယ်ရေးမူဝါဒများကို ဗဟိုမှ သက်ရောက်စေသည်။
- **စောင့်ကြည့်လေ့လာနိုင်မှု.** တောင်းဆိုချက်တစ်ခုသည် ယခုအခါ process နယ်နိမိတ်များကို ဖြတ်ကျော်ရသဖြင့် ခေါ်ဆိုမှုတစ်လျှောက် tracing အချက်အလက်ကို ဆက်လက်ပေးပို့ပါ။
  ဖွင့်ပါ [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) ကို **နှစ်ဖက်လုံးတွင်** ဖြစ်သော
  orchestrator နှင့် remote agent တစ်ခုစီတွင် ဖွင့်ထားပါက အစမှအဆုံး trace တစ်ခုတည်းကို ရရှိမည်။
- **ဗားရှင်းထိန်းသိမ်းခြင်း.** Agent Card တွင် `version`တစ်ခု ရှိသည်။ API တစ်ခုကဲ့သို့ သဘောထားပါ- ထပ်ဖြည့်ပြောင်းလဲမှုများသည် ဘေးကင်းသော်လည်း
  ကျွမ်းကျင်မှုတစ်ခု၏ သဘောတူညီချက်ကို ချိုးဖောက်ပါက ဗားရှင်းအသစ်နှင့် အသုံးပြုသူများအတွက် ပြောင်းရွှေ့ကာလ လိုအပ်သည်။
- **ယုံကြည်စိတ်ချရမှု.** Remote agent များသည် သီးခြားစီ ချို့ယွင်းနိုင်သည်။ အချိန်ကုန်ဆုံးမှုကို သတ်မှတ်ပြီး (`A2AAgent(timeout=...)`) နှင့်
  တစ်စိတ်တစ်ပိုင်း ချို့ယွင်းမှုများကို ကိုင်တွယ်ပါ။ `InMemoryTaskStore` ပြန်လည်စတင်ချိန်တွင် လုပ်ငန်းတာဝန်များ ပျောက်ဆုံးသွားသည်။ ထုတ်လုပ်မှုပတ်ဝန်းကျင်ရှိ replica များအတွက်
  ပိုင်ဆိုင်မှုစစ်ဆေးမှုပါဝင်သော မျှဝေသုံးစွဲနိုင်သည့် တာရှည်ခံ storage တစ်ခု လိုအပ်သည်။
- **ကုန်ကျစရိတ်.** Remote agent တစ်ခုသည် model ကို တစ်ကြိမ်မျှမခေါ်ခြင်း၊ တစ်ကြိမ်ခေါ်ခြင်း သို့မဟုတ် အကြိမ်များစွာခေါ်ခြင်း ဖြစ်နိုင်သည်။ Fan-out လုပ်ခြင်းသည် token
  ကုန်ကျစရိတ်ကို များပြားစေနိုင်သည်။ အများအပြားထံ တစ်ပြိုင်နက်ပို့မည့်အစား **သင့်လျော်သော** agent တစ်ခုထံ လမ်းကြောင်းပေးပို့ခြင်းကို ဦးစားပေးပါ။

peer တစ်ခုကို ချက်ချင်းခေါ်မည့်အစား အချိန်ဇယား သို့မဟုတ် ဖြစ်ရပ်တစ်ခုအပေါ် မူတည်၍ နောက်မှ လုပ်ဆောင်စေလိုသော agent အတွက်
[သင်ခန်းစာ ၁၀: routines](../lesson-10-routines/README.md) (အစမ်းသုံး).

---

## လက်တွေ့လေ့ကျင့်ခန်းများ

1. **ဒုတိယဝန်ဆောင်မှုတစ်ခု ထည့်ပါ.** ကူးယူပါ `a2a_server.py` ဖြင့် **employee-search** agent ကို port
   9001 တွင် ၎င်း၏ Agent Card နှင့် skills များဖြင့် ဖော်ထုတ်ပါ။ နှစ်ခုလုံးကို လုပ်ဆောင်ပြီး client တစ်ခုစီက နှစ်ခုစလုံးကို ခေါ်ဆိုစေပါ။
2. **Remote peer များကို စီစဉ်ညှိနှိုင်းပါ.** အသေးစား `HandoffBuilder` (သို့မဟုတ် ရိုးရိုး router တစ်ခု) ဖြစ်ပြီး ပါဝင်သူများတွင်
   နှစ်ခု ပါဝင်စေပါ `A2AAgent`s များကို သင့်ဝန်ဆောင်မှုနှစ်ခုသို့ ညွှန်ပြထားပါ။ မေးခွန်းတစ်ခုကို သင့်လျော်သည့်တစ်ခုထံ လမ်းကြောင်းပေးပို့ပါ။
3. **လုံခြုံအောင် ပြုလုပ်ပါ.** တစ်ခုကို `auth_interceptor` client ထဲသို့ ထည့်ပြီး ဆာဗာတွင် bearer token ကို မဖြစ်မနေလိုအပ်စေပါ။
   token မရှိပါက ဘာတွေ ပျက်သွားမည်နည်း။ ထုတ်လုပ်မှုပတ်ဝန်းကျင်တွင် token ကို မည်သည့်နေရာ၌ သိမ်းဆည်းမည်နည်း။
4. **Handoff နှင့် A2A.** စာပိုဒ်တိုနှစ်ပိုဒ်ရေးပါ- သင်ခန်းစာ ၂ ၏ လုပ်ငန်းစဉ်အတွင်း
   handoff ကို မည်သည့်အခါ ဆက်သုံးမည်၊ A2A ၏ ထပ်တိုးရှုပ်ထွေးမှုသည် မည်သည့်အခါ ထိုက်တန်မည်နည်း။ တစ်ခုစီအတွက် တိကျသော ဥပမာတစ်ခု ပေးပါ။

---

## အရင်းအမြစ်များ

- [A2A agent များကို ကိုယ်တိုင် host လုပ်ခြင်း — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Workflow စွမ်းရည်များနှင့် multi-agent orchestration — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A protocol သတ်မှတ်ချက်](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service မှ A2A endpoint တစ်ခုသို့ ချိတ်ဆက်ခြင်း](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service အကြောင်း](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ရှိ prompt agent များ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt agent များနှင့် Microsoft Copilot harness ကို အသုံးပြုခြင်း (အစမ်းသုံး)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ကြေညာချက်နှင့် hosted-agent ခံနိုင်ရည်ရှိမှု](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ရှိ Microsoft Copilot harness ဖြင့် လုပ်ဆောင်သော agent များ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot အတွက် declarative agent နှင့် custom engine agent များကို နှိုင်းယှဉ်ခြင်း](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework နှင့် Foundry Agent Service ပေါင်းစည်းမှု](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework ဖြင့် remote A2A agent များသို့ ချိတ်ဆက်ခြင်း](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**ယခင်:** [သင်ခန်းစာ ၆ — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ပြောကြားချက်**
ဤစာတမ်းကို AI ဘာသာပြန်ဝန်ဆောင်မှု [Co-op Translator](https://github.com/Azure/co-op-translator) အသုံးပြု၍ ဘာသာပြန်ထားပါသည်။ ကျွန်ုပ်တို့သည် တိကျမှန်ကန်မှုအတွက် ကြိုးပမ်းနေသော်လည်း၊ စက်ကိရိယာဘာသာပြန်ခြင်းများတွင် အမှားများ သို့မဟုတ် မှားယွင်းချက်များ ပါဝင်နိုင်ကြောင်း သတိပြုပါရန် လိုအပ်ပါသည်။ မူလစာတမ်းကို မူရင်းဘာသာဖြင့်သာ ယုံကြည်စိတ်ချရသော အချက်အလက်အဖြစ် သတ်မှတ်သင့်သည်။ အရေးကြီးသည့် သတင်းအချက်အလက်များအတွက် ပရော်ဖက်ရှင်နယ် လူသားဘာသာပြန်သူဝန်ဆောင်မှုကို အကြံပြုပါသည်။ ဤဘာသာပြန်ချက်ကို အသုံးပြုခြင်းမှ ဖြစ်ပေါ်လာသော နားလည်မှုကွာခြားမှုများ သို့မဟုတ် မမှန်ကန်သော အသုံးပြုမှုများအတွက် ကျွန်ုပ်တို့ တာဝန်မခံပါ။
<!-- CO-OP TRANSLATOR DISCLAIMER END -->