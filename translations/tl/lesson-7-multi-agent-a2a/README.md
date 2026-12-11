# Aralin 7: Orykestrasyon ng Maramihang Ahente at Ahente-sa-Ahente (A2A)

Ni [Aralin 6](../lesson-6-toolbox/README.md) maaari kang bumuo ng mga pinamamahalaang tool at naka-host na ahente.
Ngunit bihirang gumamit ng **iisang** ahente ang mga totoong system. Habang lumalaki ang saklaw, pinagsasama-sama mo ang **maraming** ahente — may mga
pag-aari mo, may pag-aari ng ibang team, at may tumatakbo sa iba pang organisasyon. Tungkol ang araling ito sa
kung paano nagtutulungan ang mga ahente **nang**.

Nakakita ka na ng isang anyo ng disenyo ng maraming ahente sa
[Aralin 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): ang pattern ng **paglilipat ng gawain**
, kung saan inililipat ng ahente ng triage ang gawain sa mga espesyalista **sa loob ng iisang proseso**. Isang antas pa ang tinatalakay ng araling ito
— ang **Ahente-sa-Ahente (A2A)**, bukas na protocol para sa mga ahenteng tumatakbo bilang mga hiwalay na
**serbisyo sa network** at tumatawag sa isa't isa sa iba't ibang proseso, team, at organisasyon.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag ang pagkakaiba ng **orkyestrasyon sa loob ng proseso** (na/daloy ng paglilipat ng gawain) at
  **komunikasyong Ahente-sa-Ahente ((A2A))** , at piliin ang angkop na paraan.
- Ilarawan ang mga pangunahing bahagi ng A2A: **Kard ng Ahente**, **mga kasanayan**, **mga gawain**, at **pagtuklas**.
- **Ipakita** ang isang ahente ng Microsoft Agent Framework bilang serbisyo ng A2A gamit ang `A2AExecutor`.
- **Gumamit ng** malayuang ahente bilang kapantay sa network gamit ang `A2AAgent`.
- Ilapat ang mga konsiderasyon ng enterprise sa A2A: **seguridad, pagkakakilanlan, pamamahala, obserbabilidad, at gastos**.

---

## Mga Kinakailangan

1. Nakumpleto na ang [Aralin 2](../lesson-2-agent-development/README.md) (pagbuo at orkyestrasyon ng mga ahente).
2. Para sa **server**, isang **proyekto sa Microsoft Foundry** na may `gpt-5-codex` deployment, at
   **Azure CLI** na naka-authenticate gamit ang `az login`. Hindi kailangan ng Azure credentials ng lokal na client.
3. **Python 3.12+** na may naka-install na mga dependency ng kurso (`python -m pip install -r requirements.txt`
   mula sa root directory ng repository). Nasa prerelease ang `agent-framework-a2a` **adapter** ; ginagamit ng sample ang
   A2A Python SDK 1.x kasama ang extra nito `http-server` at Uvicorn para maghatid ng HTTP.
4. Itakda ang `FOUNDRY_PROJECT_ENDPOINT` sa root directory `.env`. Kung may custom na
   pangalan ang coding deployment mo, itakda ang `FOUNDRY_CODING_MODEL` sa pangalang iyon; ang default ay `gpt-5-codex`.

---

## 1. Dalawang paraan ng pagtutulungan ng mga ahente

Walang iisang pattern para sa “maraming ahente.” Piliin ang naaayon sa iyong **hangganan**:

| Pattern | Kung saan tumatakbo ang mga ahente | Paano sila nagkokonekta | Gamitin kapag |
|---------|------------------|------------------|----------|
| **Paglilipat ng gawain / Daloy** (Aralin 2) | Iisang proseso, iisang codebase | Graph na nasa memorya (`HandoffBuilder`, `WorkflowBuilder`) | Pag-aari mo ang lahat ng ahente at sabay-sabay mo silang dine-deploy. |
| **Ahente-sa-Ahente (A2A)** (araling ito) | Magkakahiwalay na serbisyo, magkakahiwalay na lifecycle | Bukas na **protocol ng A2A** sa HTTP, at natutuklasan gamit ang **Mga Kard ng Ahente** | Pag-aari ng magkakaibang team ang mga ahente/o organisasyon, malaya silang lumalawak, o ginawa sila gamit ang magkakaibang framework. |

Tungkol ang paglilipat ng gawain sa **pag-ruta sa loob ng isang application**. Tungkol naman ang A2A sa **pagsasama-sama ng mga ahente bilang
mga hiwalay na serbisyo** — katumbas ito ng paglipat mula sa mga function call patungo sa mga microservice para sa mga ahente.

Ang custom na orkyestrasyon ng maraming ahente at mga A2A peer sa network na binubuo mo rito ay bahagi ng
**landas ng naka-host na ahente** sa Foundry; sinusuportahan din ng mga **custom engine agent ng Microsoft 365 Copilot** ang
mga sitwasyong ahente-sa-ahente.
Ang Microsoft Copilot harness **(na nasa preview)** sa Foundry ay maaaring magtalaga ng mga gawain sa mga built-in na subagent, ngunit
hindi ito katulad ng hangganan ng mga A2A peer sa network na dine-deploy nang magkakahiwalay.
Ang [pinamamahalaang A2A tool ng Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ay isa pang paraan para **tumawag sa** mga malayuang ahente: `a2a` para sa protocol 1.0 ay karaniwang magagamit na;
`a2a_preview` para sa protocol 0.3 ay nananatiling preview. Dito, ikaw mismo ang nagpapatakbo ng **server at client**;
at walang dine-deploy sa mga ito ang sample.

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

> **Pinagsasama nila.** Ang orkestra na binuo mo gamit ang `HandoffBuilder` ay maaaring magkaroon ng **malalayong A2A agent**
> bilang mga kalahok — nagra-route sa loob ng proseso patungo sa mga serbisyong maaaring tumakbo saanman.

---

## 2. Mga pangunahing bahagi ng A2A

Ang A2A ay isang **bukas na protocol** (na hindi partikular sa Microsoft), kaya magagamit ang isang A2A agent ng Microsoft
Agent Framework, LangGraph, custom na code, o stack ng ibang kumpanya. Mahalaga ang apat na konsepto:

- **Kard ng Ahente** — isang maliit na JSON document na inilalathala sa
  `/.well-known/agent-card.json`, na naglalarawan sa **pangalan, paglalarawan, URL, bersyon,
  mga kasanayan, at kakayahan ng ahente**. Ganito **natutuklasan** ng client ang mga kayang gawin ng malayuang ahente.
- **Mga Kasanayan** — mga idineklarang bagay na kayang gawin ng ahente (`id`, `name`, `description`, `tags`,
  `examples`). Ginagamit ito ng mga client (at modelo) para magpasya kung tatawagin ang ahente.
- **Mga Gawain** — maaaring direktang magbalik ng mensahe ang isang serbisyo o subaybayan ang isang kahilingan bilang **gawain** (na isinumite →
  isinasagawa → nakumpleto/o nabigo). Sinusubaybayan ng server na ito ang mga gawain sa memorya at inilalathala ang
  naka-stream na teksto ng ahente bilang **artifact**: ang output na binabasa ng client mula sa natapos na gawain.
- **Pagtuklas** — kung URL lang ang ibinigay sa client, kukunin nito ang Kard ng Ahente at malalaman kung paano tatawagin ang ahente.

---

## 3. Ilantad ang isang ahente bilang serbisyo ng A2A — `a2a_server.py`

Binalot ng **Build/serve** side ang coding assistant gamit ang `A2AExecutor`. Sa
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` dalawang bagay ang ginagawa ng Agent Card nito. Una,
idinideklara nito `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: nalalaman ng client
kung saan magpapadala ng mensahe at kung paano ito ie-encode. Ikalawa, naglalagay ang server ng dalawang ruta:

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

Pansinin na **hindi binago** — `A2AExecutor` ang code ng ahente; ibinabagay lang nito ang kasalukuyan mong ahente sa protocol.
Ang `FoundryTextExecutor` sample ay nagpapanatili ng isang detalye mula sa Responses stream: pinapalitan ng huling
snapshot ng teksto **ang** mga na-stream na piraso sa halip na idagdag muli ang sagot sa dulo.
Dahil sa Kard ng Ahente, nagiging **natutuklasan** ito ng anumang A2A client.

---

## 4. Gumamit ng malayuang ahente — `a2a_client.py`

Kumokonekta ang **Consume** side sa isang malayuang ahente **gamit ang URL**, at kinukuha ang Kard ng Ahente nito, saka ito tinatawag
gaya lang ng lokal na ahente. Tingnan ang [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Dito `url` naroon ang base URL ng pinagkakatiwalaang server. Kung `url` lang ang ipapasa sa `A2AAgent` , bubuo ito ng
minimal na card sa halip na kunin ang inilathalang card.

Iyan ang buong diwa ng A2A: mula sa panig ng tumatawag, kumikilos ang malayuang ahente gaya ng alinmang
`agent_framework` ahente, kaya maaari mo itong idagdag sa isang workflow o ilipat dito ang gawain — kahit tumatakbo ito
sa ibang proseso at makina, at pag-aari ng ibang team.

### Patakbuhin ito nang buo

Patakbuhin ang mga command na ito mula sa **root directory ng repository**, gamit ang environment ng kurso sa parehong terminal.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Makikita mong dumarating ang tugon ng coding assistant sa pamamagitan ng A2A protocol. Buksan ang
`http://localhost:9000/.well-known/agent-card.json` sa browser para makita ang inilathalang Kard ng Ahente.
Kung ginagamit na ang port 9000, palitan ang parehong `A2A_PORT` at `A2A_SERVER_URL` sa `.env`. Panatilihin ang `A2A_HOST`
sa loopback: walang **authentication ang demo**. . Ihinto ang server sa pamamagitan ng Ctrl+C.

**Kung walang Azure:** patakbuhin ang `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Sinisimulan ng A2A
test ang server sa isang bakanteng loopback port, tinutuklasan ang Kard ng Ahente, at nagpapadala ng totoong
kahilingan sa JSON-RPC sa pamamagitan ng `A2AAgent`. Pinalitan lang ng deterministic agent ang agent na gumagamit ng modelo.

---

## 5. Mga konsiderasyon para sa enterprise

Ipinapasok ng paggawa sa mga ahente bilang mga serbisyo sa network ang kaparehong mga konsiderasyon gaya ng anumang distributed system —
at may ilan pang partikular sa AI:

- **Pagkakakilanlan at authentication.** Inilalarawan ng `security_schemes` at `security_requirements`
  **Kard ng Ahente ang**, authentication pero hindi nila ito ipinapatupad. Bago mag-deploy, ipatupad ang authentication at
  pahintulutan ang gawain at mga context ID ng bawat tumatawag. Maaaring maglakip ng mga credential ang mga client gamit ang isang
  `auth_interceptor`; gumamit ng HTTPS at mga pinagkakatiwalaang URL ng ahente para sa mga peer sa network.
- **Pamamahala.** Pagsamahin ang A2A sa [Toolbox ng Aralin 6](../lesson-6-toolbox/README.md): maaaring ilathala ang isang malayuang
  ahente bilang **A2A tool** sa loob ng pinamamahalaang toolbox para mailapat sa isang sentrong lugar ang RBAC, pag-inject ng credential,
  at mga patakaran ng guardrail.
- **Obserbabilidad.** Tumatawid na ngayon sa mga hangganan ng proseso ang isang kahilingan, kaya ipasa ang tracing sa buong tawag.
  Paganahin ang [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) sa **parehong** orkestra at sa
  bawat malayuang ahente para makakuha ka ng iisang trace mula simula hanggang dulo.
- **Pagba-bersyon.** May `version`bersyon ang Kard ng Ahente. Ituring ito na parang API: ligtas ang mga dagdag na pagbabago;
  kailangan ng bagong bersyon at panahon para sa migration ng mga consumer ang mga pagbabagong sumisira sa kontrata ng kasanayan.
- **Pagiging Maaasahan.** Maaaring mabigo nang magkakahiwalay ang mga malayuang ahente. Magtakda ng mga timeout (`A2AAgent(timeout=...)`) at
  pangasiwaan ang mga bahagyang pagkabigo. `InMemoryTaskStore` Nawawala ang mga gawain kapag nagre-restart; kailangan ng mga production replica ng
  pinagsasaluhan at matibay na imbakan na may mga pagsusuri sa pagmamay-ari.
- **Gastos.** Maaaring gumawa ang isang malayuang ahente ng wala, isa, o ilang tawag sa modelo. Maaaring paramihin ng fan-out ang gastos sa
  token; mas piliing i-route sa **isang** angkop na ahente kaysa mag-broadcast sa marami.

Para sa ahenteng dapat tumakbo sa ibang pagkakataon ayon sa iskedyul o kaganapan sa halip na agad tumawag sa kapantay nito, tingnan ang
[Aralin 10: mga routine](../lesson-10-routines/README.md) (preview).

---

## Mga Praktikal na Ehersisyo

1. **Magdagdag ng pangalawang serbisyo.** Kopyahin ang `a2a_server.py` para ilantad ang **employee-search** agent sa port
   9001, kasama ang sarili nitong Kard ng Ahente at mga kasanayan. Patakbuhin silang dalawa at tumawag ang isang client sa bawat isa.
2. **I-orkestra ang mga malayuang peer.** Bumuo ng maliit na `HandoffBuilder` (o payak na router) na ang mga kalahok
   ay kinabibilangan ng dalawang `A2AAgent`s na tumuturo sa dalawang serbisyo mo. I-route ang query sa tamang serbisyo.
3. **Protektahan ito.** Magdagdag ng `auth_interceptor` sa client at hingin sa server ang bearer token.
   Ano ang masisira kapag nawawala ang token? Saan mo ito iimbak sa production?
4. **Paglilipat ng Gawain kumpara sa A2A.** Sumulat ng dalawang maikling talata: kailan mo pananatilihin ang paglilipat ng gawain sa loob ng proseso mula sa Aralin 2
   at kailan nabibigyang-katwiran ang dagdag na komplikasyon ng A2A? Magbigay ng kongkretong halimbawa para sa bawat isa.

---

## Mga Sanggunian

- [Mag-self-host ng mga A2A agent — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Mga kakayahan ng workflow at orkyestrasyon ng maraming ahente — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Espesipikasyon ng A2A protocol](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Kumonekta sa A2A endpoint mula sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng mga naka-host na ahente](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghambingin ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kumonekta sa malalayong A2A agent gamit ang Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Nakaraan:** [Aralin 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->