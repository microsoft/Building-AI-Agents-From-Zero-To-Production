# Aralin 7: Orkestrasyon ng Multi-Agent at Agent-to-Agent (A2A)

Ayon sa [Aralin 6](../lesson-6-toolbox/README.md) makakabuo ka ng mga tool na may pamamahala at mga naka-host na ahente.
Ngunit bihirang gumamit ang mga totoong system ng **iisang** ahente. Habang lumalaki ang saklaw, pinagsasama-sama mo ang **maraming** ahente — ang ilan ay
pag-aari mo, ang ilan ay pag-aari ng ibang mga team, at ang ilan ay tumatakbo sa ibang organisasyon. Tungkol ang araling ito sa
kung paano gumagana ang mga ahente **nang magkakasama**.

Nakakita ka na ng isang anyo ng disenyong multi-agent sa
[sa Aralin 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): ang **pattern ng handoff**
kung saan niruruta ng triage agent ang mga kahilingan sa mga espesyalista **sa loob ng iisang proseso**. Aakyat tayo sa araling ito
nang isang antas — tungo sa **Agent-to-Agent (A2A)**, ang bukas na protocol para sa mga ahenteng tumatakbo bilang mga independiyenteng
**serbisyong naka-network** at tumatawag sa isa't isa sa iba't ibang hangganan ng proseso, team, at organisasyon.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag ang pagkakaiba ng **orkestrasyong nasa proseso** (handoff/na mga workflow) at
  **komunikasyong Agent-to-Agent (A2A)** at piliin ang naaangkop na paraan.
- Ilarawan ang mga pangunahing bahagi ng A2A: **Agent Card**, **mga kasanayan**, **mga gawain**, at **pagtuklas**.
- **Ilantad** ang isang ahente ng Microsoft Agent Framework bilang serbisyong A2A gamit ang `A2AExecutor`.
- **Gumamit ng** remote na ahente bilang kapantay na naka-network gamit ang `A2AAgent`.
- Ilapat sa A2A ang mga konsiderasyon para sa enterprise: **seguridad, pagkakakilanlan, pamamahala, obserbabilidad, at gastos**.

---

## Mga Kinakailangan

1. Nakumpleto na ang [Aralin 2](../lesson-2-agent-development/README.md) (pagbuo at orkestrasyon ng ahente).
2. Para sa **server**, isang **proyektong Microsoft Foundry** na may `gpt-5-codex` deployment, at
   **Azure CLI** na naka-authenticate gamit ang `az login`. Hindi kailangan ng lokal na client ng mga kredensyal ng Azure.
3. **Python 3.12+** na may naka-install na mga dependency ng kurso (`python -m pip install -r requirements.txt`
   mula sa root ng repository). Ang `agent-framework-a2a` **adapter** ay prerelease; ginagamit ng halimbawa ang
   A2A Python SDK na 1.x, kasama ang `http-server` extra nito at ang Uvicorn para maghatid ng HTTP.
4. Itakda ang `FOUNDRY_PROJECT_ENDPOINT` sa root `.env`. Kung may custom na
   pangalan ang deployment mo para sa coding, itakda ang `FOUNDRY_CODING_MODEL` sa pangalang iyon; ang default ay `gpt-5-codex`.

---

## 1. Dalawang paraan ng pagtutulungan ng mga ahente

Walang iisang pattern para sa "multi-agent". Piliin ang tumutugma sa iyong **hangganan**:

| Pattern | Kung saan tumatakbo ang mga ahente | Paano sila nagkokonekta | Gamitin kapag |
|---------|------------------|------------------|----------|
| **Handoff / Workflow** (Aralin 2) | Iisang proseso, iisang codebase | Graph na nasa memorya (`HandoffBuilder`, `WorkflowBuilder`) | Pag-aari mo ang lahat ng ahente at sabay-sabay mo silang dine-deploy. |
| **Agent-to-Agent (A2A)** (araling ito) | Magkakahiwalay na serbisyo at lifecycle | Bukas na **protocol ng A2A** sa HTTP, at natutuklasan sa pamamagitan ng **mga Agent Card** | Pag-aari ng magkakaibang team ang mga ahente/o organisasyon, nagsi-scale nang magkakahiwalay, o isinulat gamit ang magkakaibang framework. |

Tumutukoy ang handoff sa **pagru-route sa loob ng isang application**. Tumutukoy ang A2A sa **pagsasama-sama ng mga ahente bilang
mga independiyenteng serbisyo** — katumbas ito sa mga ahente ng paglipat mula sa mga function call tungo sa mga microservice.

Ang custom na orkestrasyong multi-agent at mga peer na A2A na naka-network na bubuuin mo rito ay kabilang sa
**landas ng naka-host na ahente** sa Foundry; sinusuportahan din ng mga **custom engine agent ng Microsoft 365 Copilot** ang
mga sitwasyong agent-to-agent.
Ang Microsoft Copilot harness **(na nasa preview)** sa Foundry ay maaaring magtalaga ng gawain sa mga built-in na subagent, ngunit
hindi ito katulad ng hangganan ng mga peer na A2A na naka-network at dine-deploy nang magkakahiwalay.
Ang [pinamamahalaang A2A tool ng Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ay hiwalay na paraan para **tumawag sa** mga remote na ahente: `a2a` para sa protocol 1.0 ay karaniwang available na;
`a2a_preview` para sa protocol 0.3 ay nasa preview pa. Dito, ikaw mismo ang nagpapatakbo ng **server at client**;
at walang dine-deploy ang halimbawa.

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

> **Pinagsasama-sama ng mga ito ang.** orkestrador na binuo mo gamit ang `HandoffBuilder` maaaring magkaroon ng **mga remote na ahenteng A2A**
> bilang mga kalahok — pagruruta mula sa loob ng proseso patungo sa mga serbisyong maaaring tumakbo saanman.

---

## 2. Mga pangunahing bahagi ng A2A

Ang A2A ay isang **bukas na protocol** (na hindi espesipiko sa Microsoft), kaya magagamit ang isang A2A agent ng Microsoft
Agent Framework, LangGraph, custom na code, o stack ng ibang kumpanya. Mahalaga ang apat na konsepto:

- **Agent Card** — isang maliit na dokumentong JSON, na inilalathala sa
  `/.well-known/agent-card.json`, na naglalahad ng **pangalan, paglalarawan, URL, bersyon,
  mga kasanayan, at kakayahan ng ahente**. Ganito **natutuklasan** ng client kung ano ang magagawa ng isang remote na ahente.
- **Mga kasanayan** — ang mga idineklarang bagay na kayang gawin ng ahente (`id`, `name`, `description`, `tags`,
  `examples`). Ginagamit ito ng mga client (at modelo) upang pagpasyahan kung tatawagin ang ahente.
- **Mga gawain** — maaaring direktang magbalik ng mensahe ang isang serbisyo o subaybayan ang isang kahilingan bilang **gawain** (na isinumite →
  ginagawa → nakumpleto/nabigo). Sinusubaybayan ng server na ito ang mga gawain sa memorya at inilalathala ang
  naka-stream na teksto ng ahente bilang isang **artifact**: ang output na binabasa ng client mula sa nakumpletong gawain.
- **Pagtuklas** — kapag URL lang ang ibinigay sa client, kukunin nito ang Agent Card at malalaman kung paano tatawagin ang ahente.

---

## 3. Ilantad ang isang ahente bilang serbisyong A2A — `a2a_server.py`

Binalot ng bahaging **Build/serve** ang coding assistant gamit ang `A2AExecutor`. Sa
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` bahaging
idinideklara `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`nito ang: nalalaman ng client
kung saan magpapadala ng mensahe at kung paano ito ie-encode. Ikalawa, nagkakabit ang server ng dalawang ruta:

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

Pansinin na **hindi binago** — `A2AExecutor` ang code ng ahente; iniiaangkop lang ito sa protocol.
Pinananatili ng `FoundryTextExecutor` halimbawa ang isang detalye ng Responses stream: pinapalitan ng huling
snapshot ng teksto **ang** mga naka-stream na piraso sa halip na idagdag muli ang sagot sa hulihan.
Ang Agent Card ang dahilan kung bakit **natutuklasan ito** ng sinumang A2A client.

---

## 4. Gumamit ng remote na ahente — `a2a_client.py`

Ikinokonekta ng bahaging **Consume** ang sarili nito sa isang remote na ahente **sa pamamagitan ng URL**, , kinukuha ang Agent Card nito, at tinatawag ito
gaya mismo ng isang lokal na ahente. Tingnan ang [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Dito `url` ang base URL ng pinagkakatiwalaang server. Kung `url` lang ang ipapasa sa `A2AAgent` , bubuo ito ng
pinakamababang Agent Card sa halip na kunin ang nailathalang card.

Iyan ang buong punto ng A2A: mula sa pananaw ng tumatawag, kumikilos ang remote na ahente tulad ng iba pang
`agent_framework` ahente, kaya maaari mo itong idagdag sa isang workflow o ipasa rito ang gawain — kahit tumatakbo ito
sa ibang proseso at makina, at pag-aari ng ibang team.

### Patakbuhin ito mula simula hanggang dulo

Patakbuhin ang mga command na ito mula sa **root ng repository**, gamit ang environment ng kurso sa parehong terminal.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Makikita mong dumarating ang tugon ng coding assistant sa pamamagitan ng A2A protocol. Buksan ang
`http://localhost:9000/.well-known/agent-card.json` sa browser para makita ang inilathalang Agent Card.
Kung ginagamit na ang port 9000, palitan ang parehong `A2A_PORT` at `A2A_SERVER_URL` sa `.env`. Panatilihin ang `A2A_HOST`
sa loopback: walang **authentication ang demo**. . Ihinto ang server gamit ang Ctrl+C.

**Kung walang Azure:** patakbuhin ang `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Nagsisimula ang A2A
test ng server sa isang available na loopback port, natutuklasan ang Agent Card, at nagpapadala ng totoong
kahilingan sa JSON-RPC sa pamamagitan ng `A2AAgent`. Pinalitan lang ng deterministikong ahente ang ahenteng gumagamit ng modelo.

---

## 5. Mga konsiderasyon para sa enterprise

Nagdadala ang paggawa sa mga ahente bilang mga serbisyong naka-network ng mga konsiderasyong katulad ng sa anumang distributed system —
at may ilan pang partikular sa AI:

- **Pagkakakilanlan at pagpapatotoo.** Ang `security_schemes` at `security_requirements`
  **ng Agent Card ay naglalarawan**, ng pagpapatotoo, pero hindi ito ipinapatupad. Bago mag-deploy, ipatupad ang pagpapatotoo at
  pahintulutan ang gawain at mga context ID ng bawat tumatawag. Maaaring maglakip ng mga kredensyal ang mga client gamit ang
  `auth_interceptor`; gumamit ng HTTPS at mga pinagkakatiwalaang URL ng ahente para sa mga peer na naka-network.
- **Pamamahala.** Pagsamahin ang A2A sa [Toolbox ng Aralin 6](../lesson-6-toolbox/README.md): maaaring ilathala ang isang remote na
  ahente bilang **A2A tool** sa loob ng pinamamahalaang toolbox upang sentral na mailapat ang RBAC, paglalagay ng kredensyal,
  at mga patakaran ng guardrail.
- **Obserbabilidad.** Tumatawid na ngayon sa mga hangganan ng proseso ang isang kahilingan, kaya ipasa ang tracing sa buong tawag.
  Paganahin ang [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) sa **parehong** orkestrador
  at bawat remote na ahente upang makakuha ka ng iisang trace mula simula hanggang dulo.
- **Pagbabang-bersyon.** May `version`ang Agent Card. Ituring ito na parang API: ligtas ang mga dagdag na pagbabago;
  kailangan naman ng paglabag sa kontrata ng isang kasanayan ng bagong bersyon at palugit ng paglipat para sa mga consumer.
- **Pagiging maaasahan.** Maaaring magkahiwalay na pumalya ang mga remote na ahente. Magtakda ng mga timeout (`A2AAgent(timeout=...)`) at
  pangasiwaan ang bahagyang pagkabigo. `InMemoryTaskStore` Nawawala ang mga gawain kapag nag-restart; kailangan ng mga production replica ng
  pinagsasaluhang matibay na imbakan na may mga pagsusuri ng pagmamay-ari.
- **Gastos.** Maaaring magsagawa ang isang remote na ahente ng zero, isa, o ilang tawag sa modelo. Maaaring paramihin ng fan-out ang gastos sa
  token; mas piliing iruta sa **iisang** naaangkop na ahente kaysa mag-broadcast sa marami.

Para sa ahenteng dapat tumakbo sa ibang pagkakataon ayon sa iskedyul o event, sa halip na agad tumawag sa kapantay, tingnan ang
[Aralin 10: mga routine](../lesson-10-routines/README.md) (preview).

---

## Mga Praktikal na Ehersisyo

1. **Magdagdag ng ikalawang serbisyo.** Kopyahin ang `a2a_server.py` upang ilantad ang ahenteng **employee-search** sa port na
   9001, kasama ang sarili nitong Agent Card at mga kasanayan. Patakbuhin ang dalawa at hayaang tawagan ng client ang bawat isa.
2. **I-orkestra ang mga remote na peer.** Bumuo ng maliit na `HandoffBuilder` (o payak na router) na ang mga kalahok
   ay kinabibilangan ng dalawang `A2AAgent`s na tumuturo sa iyong dalawang serbisyo. Iruta ang query sa naaangkop na serbisyo.
3. **Seguruhin ito.** Magdagdag ng `auth_interceptor` sa client at hingin sa server ang bearer token.
   Ano ang masisira kapag wala ang token? Saan mo itatabi ang token sa production?
4. **Handoff kumpara sa A2A.** Sumulat ng dalawang maikling talata: kailan mo pananatilihin ang handoff na nasa proseso ng Aralin 2, at kailan makatwiran ang dagdag na pagiging kumplikado ng A2A?
   handoff, at kailan makatwiran ang dagdag na pagiging kumplikado ng A2A? Magbigay ng kongkretong halimbawa ng bawat isa.

---

## Mga Sanggunian

- [Mga self-hosted na A2A agent — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Mga kakayahan ng workflow at orkestrasyong multi-agent — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Espesipikasyon ng A2A protocol](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Kumonekta sa A2A endpoint mula sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng mga naka-host na ahente](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga ahenteng pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghahambing ng mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasyon ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kumonekta sa mga remote na A2A agent gamit ang Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Nakaraan:** [Aralin 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->