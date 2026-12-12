# Les 7: Orkestratie van meerdere agents en Agent-to-Agent (A2A)

Door [Les 6](../lesson-6-toolbox/README.md) kun je beheerde tools en gehoste agents bouwen.
Maar echte systemen gebruiken zelden **één** agent. Naarmate je opschaalt, combineer je **meerdere** agents — sommige zijn van
jou, sommige van andere teams en sommige draaien zelfs in andere organisaties. Deze les gaat over
hoe agents **samenwerken**.

Je hebt al kennisgemaakt met één vorm van multi-agentontwerp in
[Les 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): het **overdrachtspatroon**
waarbij een triage-agent doorverwijst naar specialisten **binnen één proces**. Deze les gaat
een niveau hoger — naar **Agent-to-Agent (A2A)**, het open protocol voor agents die als onafhankelijke
**netwerkservices** draaien en elkaar aanroepen over grenzen van processen, teams en organisaties heen.

## Leerdoelen

Aan het einde van deze les kun je:

- het verschil uitleggen tussen **orkestratie binnen een proces** (overdrachts/workflows) en
  **Agent-to-Agent (A2A)** communicatie, en de juiste optie kiezen.
- De bouwstenen van A2A beschrijven: **Agent Card**, **vaardigheden**, **taken**, en **detectie**.
- **Een** agent van Microsoft Agent Framework beschikbaar stellen als A2A-service met `A2AExecutor`.
- **Een** externe agent gebruiken als netwerkpeer met `A2AAgent`.
- Zakelijke aandachtspunten toepassen op A2A: **beveiliging, identiteit, governance, waarneembaarheid en kosten**.

---

## Vereisten

1. Voltooi [Les 2](../lesson-2-agent-development/README.md) (agentontwikkeling en orkestratie).
2. Voor de **server**, een **Microsoft Foundry** project met een `gpt-5-codex` implementatie en
   **Azure CLI** geauthenticeerd met `az login`. De lokale client heeft geen Azure-referenties nodig.
3. **Python 3.12+** met de cursusafhankelijkheden geïnstalleerd (`python -m pip install -r requirements.txt`
   vanuit de hoofdmap van de repository). De `agent-framework-a2a` **adapter** is een prerelease; het voorbeeld gebruikt
   de A2A Python SDK 1.x met de `http-server` extra en Uvicorn om HTTP aan te bieden.
4. Stel `FOUNDRY_PROJECT_ENDPOINT` in de hoofdmap in `.env`. Als je code-implementatie een aangepaste
   naam heeft, stel `FOUNDRY_CODING_MODEL` in op die naam; de standaardwaarde is `gpt-5-codex`.

---

## 1. Twee manieren waarop agents samenwerken

Er is niet één patroon voor "multi-agent". Kies het patroon dat past bij je **grens**:

| Patroon | Waar agents draaien | Hoe ze verbinding maken | Gebruiken wanneer |
|---------|------------------|------------------|----------|
| **Overdracht / workflow** (Les 2) | Eén proces, één codebase | Grafiek in het geheugen (`HandoffBuilder`, `WorkflowBuilder`) | Je beheert alle agents en implementeert ze samen. |
| **Agent-to-Agent (A2A)** (deze les) | Afzonderlijke services, afzonderlijke levenscycli | Open **A2A-protocol** via HTTP, gevonden met behulp van **Agent Cards** | Agents zijn eigendom van verschillende teams/of organisaties, schalen onafhankelijk op of zijn geschreven met verschillende frameworks. |

Overdracht gaat over **routering binnen een toepassing**. A2A gaat over **het samenstellen van agents als
onafhankelijke services** — de agentvariant van de overstap van functieaanroepen naar microservices.

De aangepaste multi-agentorkestratie en netwerkverbonden A2A-peers die je hier bouwt, passen in het
**pad voor gehoste agents** in Foundry; Microsoft 365 Copilot **aangepaste engine-agents** ondersteunen ook
agent-to-agentscenario's.
De Microsoft Copilot-harnas **(preview)** in Foundry kan delegeren aan ingebouwde subagents, maar
dat is niet dezelfde grens als die van onafhankelijk geïmplementeerde, netwerkverbonden A2A-peers.
Foundry's [beheerde A2A-tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
is een afzonderlijke manier om **aan te roepen** externe agents: `a2a` voor protocol 1.0 is algemeen beschikbaar;
`a2a_preview` voor protocol 0.3 blijft in preview. Hier voer je de **server en client zelf uit**;
geen van beide wordt door het voorbeeld geïmplementeerd.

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

> **Ze kunnen worden samengesteld.** Een orkestrator die je bouwt met `HandoffBuilder` kan **externe A2A-agents**
> als deelnemers hebben — routering binnen het proces naar services die zelf overal kunnen draaien.

---

## 2. De bouwstenen van A2A

A2A is een **open protocol** (dat niet specifiek is voor Microsoft), dus een A2A-agent kan worden gebruikt door Microsoft
Agent Framework, LangGraph, aangepaste code of de stack van een ander bedrijf. Vier concepten zijn van belang:

- **Agent Card** — een klein JSON-document, gepubliceerd op
  `/.well-known/agent-card.json`, dat de **naam, beschrijving, URL, versie,
  vaardigheden en mogelijkheden van de agent bekendmaakt**. Zo **ontdekt** een client wat een externe agent kan doen.
- **Vaardigheden** — de gedeclareerde dingen die de agent kan doen (`id`, `name`, `description`, `tags`,
  `examples`). Clients (en modellen) gebruiken deze om te bepalen of ze de agent moeten aanroepen.
- **Taken** — een service kan een bericht rechtstreeks retourneren of een aanvraag bijhouden als **taak** (ingediend →
  bezig → voltooid/mislukt). Deze server houdt taken in het geheugen bij en publiceert de
  gestreamde tekst als een **artefact**: de uitvoer die de client uit de voltooide taak leest.
- **Detectie** — een client die alleen een URL krijgt, haalt de Agent Card op en weet dan hoe de agent moet worden aangeroepen.

---

## 3. Een agent beschikbaar stellen als A2A-service — `a2a_server.py`

De **bouw-/server-** zijde verpakt de codeerassistent met `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` doet twee dingen. Ten eerste
declareert `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`de Agent Card: de client
ontdekt zo waarheen een bericht moet worden verzonden en hoe het moet worden gecodeerd. Ten tweede koppelt de server twee routes:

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

De agentcode is **ongewijzigd** — `A2AExecutor` past je bestaande agent aan het protocol aan.
Het `FoundryTextExecutor` voorbeeld behoudt één detail van de Responses-stream: de uiteindelijke
tekstsnapshot **vervangt** de gestreamde fragmenten, in plaats van het antwoord er een tweede keer aan toe te voegen.
Dankzij de Agent Card is de agent **vindbaar** voor elke A2A-client.

---

## 4. Een externe agent gebruiken — `a2a_client.py`

De **gebruiken-** zijde maakt verbinding met een externe agent **via URL**, haalt de Agent Card op en roept de agent aan
precies zoals een lokale agent. Zie [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Hier `url` staat de basis-URL van de vertrouwde server. Alleen `url` doorgeven `A2AAgent` zou
een minimale kaart maken in plaats van de gepubliceerde op te halen.

Dat is het hele idee achter A2A: voor de aanroeper gedraagt een externe agent zich als elke andere
`agent_framework` agent, zodat je die in een workflow kunt opnemen of de taak eraan kunt overdragen — ook al draait die
in een ander proces, op een andere machine en is die eigendom van een ander team.

### Voer het van begin tot eind uit

Voer deze opdrachten uit vanuit de **hoofdmap van de repository**, met de cursusomgeving in beide terminals.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Je ziet het antwoord van de codeerassistent binnenkomen via het A2A-protocol. Open
`http://localhost:9000/.well-known/agent-card.json` in een browser om de gepubliceerde Agent Card te bekijken.
Als poort 9000 bezet is, wijzig dan zowel `A2A_PORT` als `A2A_SERVER_URL` in `.env`. Houd `A2A_HOST`
op loopback: de demo heeft **geen verificatie**. Stop de server met Ctrl+C.

**Zonder Azure:** voer `python -m unittest discover -s tests -p test_toolbox_a2a.py`uit. De A2A-
test start een server op een beschikbare loopback-poort, vindt de Agent Card en verzendt een echte
JSON-RPC-aanvraag via `A2AAgent`. Alleen de agent die door een model wordt aangestuurd, wordt vervangen door een deterministische agent.

---

## 5. Zakelijke aandachtspunten

Wanneer je agents omzet in netwerkservices, krijg je dezelfde aandachtspunten als bij elk gedistribueerd systeem —
plus enkele die specifiek zijn voor AI:

- **Identiteit en verificatie.** De `security_schemes` en `security_requirements`
  **van de Agent Card beschrijven**, maar dwingen verificatie niet af. Dwing vóór implementatie verificatie af en
  autoriseer de taak- en context-ID's van elke aanroeper. Clients kunnen referenties toevoegen met een
  `auth_interceptor`; gebruik HTTPS en vertrouwde agent-URL's voor netwerkpeers.
- **Governance.** Combineer A2A met [de Toolbox van les 6](../lesson-6-toolbox/README.md): een externe
  agent kan worden gepubliceerd als een **A2A-tool** binnen een beheerde toolbox, zodat RBAC, het injecteren van referenties,
  en guardrailbeleid centraal worden toegepast.
- **Waarneembaarheid.** Een aanvraag overschrijdt nu procesgrenzen, dus geef tracing door tijdens de aanroep.
  Schakel [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) in op **zowel** de
  orkestrator als elke externe agent, zodat je één end-to-end-trace krijgt.
- **Versiebeheer.** De Agent Card heeft een `version`. Behandel deze als een API: wijzigingen die iets toevoegen zijn veilig;
  als je het contract van een vaardigheid verbreekt, is een nieuwe versie en een migratieperiode voor gebruikers nodig.
- **Betrouwbaarheid.** Externe agents kunnen onafhankelijk van elkaar uitvallen. Stel time-outs in (`A2AAgent(timeout=...)`) en
  handel gedeeltelijke storingen af. `InMemoryTaskStore` Bij een herstart gaan taken verloren; productiereplica's hebben
  een gedeelde, persistente opslag met eigendomscontroles nodig.
- **Kosten.** Een externe agent kan nul, één of meerdere modelaanroepen doen. Uitwaaieren kan het token-
  verbruik vermenigvuldigen; stuur liever door naar **één** geschikte agent dan naar veel agents tegelijk uit te zenden.

Zie
[Les 10: routines](../lesson-10-routines/README.md) (preview).

---

## Praktische oefeningen

1. **Een tweede service toevoegen.** Kopieer `a2a_server.py` om de **employee-search** agent op poort
   9001 beschikbaar te stellen, met een eigen Agent Card en vaardigheden. Voer beide uit en laat een client ze allebei aanroepen.
2. **Externe peers orkestreren.** Bouw een kleine `HandoffBuilder` (of gewone router) waarvan de deelnemers
   twee `A2AAgent`s bevatten die naar je twee services verwijzen. Stuur een vraag door naar de juiste agent.
3. **Beveilig de verbinding.** Voeg een `auth_interceptor` toe aan de client en vereis een bearer-token op de server.
   Wat gaat er mis als het token ontbreekt? Waar zou je het token in productie opslaan?
4. **Overdracht versus A2A.** Schrijf twee korte alinea's: wanneer zou je de overdracht binnen het proces uit Les 2
   gebruiken en wanneer is de extra complexiteit van A2A gerechtvaardigd? Geef voor elk een concreet voorbeeld.

---

## Bronnen

- [A2A-agents zelf hosten — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Workflowmogelijkheden en orkestratie van meerdere agents — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specificatie van het A2A-protocol](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Verbinding maken met een A2A-eindpunt vanuit Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Het Microsoft Copilot-harnas gebruiken met prompt-agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van Microsoft Copilot-harnas en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents aangedreven door het Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve en aangepaste engine-agents voor Microsoft 365 Copilot vergelijken](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Verbinding maken met externe A2A-agents met Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Vorige:** [Les 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->