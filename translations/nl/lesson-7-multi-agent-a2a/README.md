# Les 7: Orkestratie van meerdere agents en agent-naar-agent (A2A)

Door [Les 6](../lesson-6-toolbox/README.md) kunt u beheerde tools en gehoste agents bouwen.
Maar echte systemen gebruiken zelden **één** agent. Naarmate u opschaalt, stelt u **meerdere** agents samen — sommige zijn van
uzelf, sommige van andere teams en sommige draaien zelfs in andere organisaties. Deze les gaat over
hoe agents werken **samen**.

U hebt al één vorm van ontwerp met meerdere agents gezien in
[Les 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): het **overdrachts**
patroon waarbij een triage-agent doorstuurt naar specialisten **binnen één proces**. Deze les gaat
een niveau hoger — naar **Agent-to-Agent (A2A)**, het open protocol voor agents die draaien als onafhankelijke
**netwerkservices** en elkaar aanroepen over grenzen van processen, teams en organisaties heen.

## Leerdoelen

Aan het einde van deze les kunt u:

- Het verschil uitleggen tussen **orkestratie binnen een proces** (overdracht/workflows) en
  **Agent-to-Agent (A2A)** communicatie beschrijven en de juiste kiezen.
- De bouwstenen van A2A beschrijven: **Agent Card**, **vaardigheden**, **taken**, en **detectie**.
- **Een** Microsoft Agent Framework-agent beschikbaar maken als A2A-service met `A2AExecutor`.
- **Een** externe agent gebruiken als netwerkpeer met `A2AAgent`.
- Bedrijfsoverwegingen toepassen op A2A: **beveiliging, identiteit, governance, observeerbaarheid en kosten**.

---

## Vereisten

1. Voltooi [Les 2](../lesson-2-agent-development/README.md) (ontwikkeling en orkestratie van agents).
2. Voor de **server**, een **Microsoft Foundry** project met een `gpt-5-codex` implementatie en
   **Azure CLI** geverifieerd met `az login`. De lokale client heeft geen Azure-referenties nodig.
3. **Python 3.12+** met de cursusafhankelijkheden geïnstalleerd (`python -m pip install -r requirements.txt`
   vanuit de hoofdmap van de repository). De `agent-framework-a2a` **adapter** is prerelease; het voorbeeld gebruikt
   de A2A Python SDK 1.x met de `http-server` extra en Uvicorn om HTTP beschikbaar te maken.
4. Stel `FOUNDRY_PROJECT_ENDPOINT` in de hoofdmap in `.env`. Als uw code-implementatie een aangepaste
   naam heeft, stelt u `FOUNDRY_CODING_MODEL` in op die naam; de standaard is `gpt-5-codex`.

---

## 1. Twee manieren waarop agents samenwerken

Er bestaat niet één patroon voor 'multi-agent'. Kies het patroon dat past bij uw **grens**:

| Patroon | Waar agents draaien | Hoe ze verbinding maken | Gebruik wanneer |
|---------|------------------|------------------|----------|
| **Overdracht / workflow** (Les 2) | Eén proces, één codebase | Grafiek in geheugen (`HandoffBuilder`, `WorkflowBuilder`) | U bent eigenaar van alle agents en implementeert ze samen. |
| **Agent-to-Agent (A2A)** (deze les) | Afzonderlijke services, afzonderlijke levenscycli | Open **A2A-protocol** via HTTP, ontdekt via **Agent Cards** | Agents zijn eigendom van verschillende teams/organisaties, schalen onafhankelijk op of zijn geschreven met verschillende frameworks. |

Overdracht gaat over **routering binnen een toepassing**. A2A gaat over **agents samenstellen als
onafhankelijke services** — het equivalent van agents van de overgang van functieaanroepen naar microservices.

De aangepaste orkestratie met meerdere agents en netwerkgebonden A2A-peers die u hier bouwt, passen bij het
**gehoste-agent** pad in Foundry; Microsoft 365 Copilot **agents met aangepaste engine** ondersteunen ook
agent-naar-agent-scenario's.
Het Microsoft Copilot-harnas **(preview)** in Foundry kan delegeren aan ingebouwde subagents, maar
dat is niet dezelfde grens als die van onafhankelijk geïmplementeerde, netwerkgebonden A2A-peers.
Foundry's [beheerde A2A-tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
is een aparte manier om **aan te roepen** externe agents: `a2a` voor protocol 1.0 is algemeen beschikbaar;
`a2a_preview` voor protocol 0.3 blijft in preview. Hier voert u de **server en client zelf uit**;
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

> **Ze kunnen worden samengesteld.** Een orchestrator die u bouwt met `HandoffBuilder` kan **externe A2A-agents**
> als deelnemers hebben — routering binnen het proces naar services die zelf overal kunnen draaien.

---

## 2. De bouwstenen van A2A

A2A is een **open protocol** (dat niet specifiek is voor Microsoft), dus een A2A-agent kan worden gebruikt door Microsoft
Agent Framework, LangGraph, aangepaste code of de stack van een ander bedrijf. Vier concepten zijn belangrijk:

- **Agent Card** — een klein JSON-document, gepubliceerd op
  `/.well-known/agent-card.json`dat de **naam, beschrijving, URL, versie,
  vaardigheden en mogelijkheden**. Zo **ontdekt** een client wat een externe agent kan.
- **Vaardigheden** — de gedeclareerde dingen die de agent kan doen (`id`, `name`, `description`, `tags`,
  `examples`). Clients (en modellen) gebruiken deze om te bepalen of ze de agent aanroepen.
- **Taken** — een service kan een bericht direct retourneren of een aanvraag volgen als een **taak** (ingediend →
  bezig → voltooid/mislukt). Deze server houdt taken in het geheugen bij en publiceert de
  gestreamde tekst als een **artefact**: de uitvoer die de client uit de voltooide taak leest.
- **Detectie** — een client met alleen een URL haalt de Agent Card op en weet hoe de agent moet worden aangeroepen.

---

## 3. Een agent beschikbaar maken als A2A-service — `a2a_server.py`

De **Build/serve** zijde verpakt de codeerassistent met `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` doet twee dingen. Ten eerste
declareert `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`de Agent Card: de client
leert zowel waar een bericht naartoe moet als hoe het moet worden gecodeerd. Ten tweede koppelt de server twee routes:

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

Merk op dat de agentcode **ongewijzigd** — `A2AExecutor` uw bestaande agent aan het protocol aanpast.
De `FoundryTextExecutor` van het voorbeeld behoudt één detail van de Responses-stream: de uiteindelijke
tekstsnapshot **vervangt** de gestreamde fragmenten in plaats van het antwoord een tweede keer toe te voegen.
De Agent Card maakt de agent **vindbaar** voor elke A2A-client.

---

## 4. Een externe agent gebruiken — `a2a_client.py`

De **Consume** zijde maakt verbinding met een externe agent **via URL**, haalt diens Agent Card op en roept die aan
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

Hier `url` is de basis-URL van de vertrouwde server. Alleen `url` doorgeven aan `A2AAgent` zou
een minimale kaart maken in plaats van de gepubliceerde kaart op te halen.

Dat is het hele idee van A2A: vanuit het perspectief van de aanroeper gedraagt een externe agent zich als elke andere
`agent_framework` agent, zodat u deze in een workflow kunt opnemen of ernaar kunt doorsturen — ook al draait deze
in een ander proces, op een andere machine en is deze eigendom van een ander team.

### Voer het van begin tot eind uit

Voer deze opdrachten uit vanuit de **hoofdmap van de repository**, met de cursusomgeving in beide terminals.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

U ziet het antwoord van de codeerassistent binnenkomen via het A2A-protocol. Open
`http://localhost:9000/.well-known/agent-card.json` in een browser om de gepubliceerde Agent Card te bekijken.
Als poort 9000 bezet is, wijzigt u zowel `A2A_PORT` als `A2A_SERVER_URL` in `.env`. Houd `A2A_HOST`
op loopback: de demo heeft **geen verificatie**. Stop de server met Ctrl+C.

**Zonder Azure:** voer uit `python -m unittest discover -s tests -p test_toolbox_a2a.py`. De A2A
test start een server op een beschikbare loopback-poort, haalt de Agent Card op en verstuurt een echte
JSON-RPC-aanvraag via `A2AAgent`. Een deterministische agent vervangt alleen de modelgestuurde agent.

---

## 5. Bedrijfsoverwegingen

Door agents om te zetten in netwerkservices ontstaan dezelfde aandachtspunten als bij elk gedistribueerd systeem —
plus enkele AI-specifieke:

- **Identiteit en verificatie.** De Agent Card-velden `security_schemes` en `security_requirements`
  **beschrijven**, maar dwingen verificatie niet af. Dwing verificatie af voordat u implementeert en
  autoriseer de taak- en context-ID's van elke aanroeper. Clients kunnen referenties toevoegen met een
  `auth_interceptor`; gebruik HTTPS en vertrouwde agent-URL's voor netwerkpeers.
- **Governance.** Combineer A2A met [de Toolbox van les 6](../lesson-6-toolbox/README.md): een externe
  agent kan worden gepubliceerd als een **A2A-tool** binnen een beheerde toolbox, zodat RBAC, injectie van referenties,
  en guardrailbeleid centraal worden toegepast.
- **Observeerbaarheid.** Een aanvraag overschrijdt nu procesgrenzen, dus geef tracing door tijdens de aanroep.
  Schakel [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) in op **zowel** de
  orchestrator als elke externe agent, zodat u één end-to-end-trace krijgt.
- **Versiebeheer.** De Agent Card bevat een `version`. Behandel deze als een API: uitbreidingen zijn veilig;
  voor wijzigingen die het contract van een vaardigheid breken, is een nieuwe versie en een migratieperiode voor gebruikers nodig.
- **Betrouwbaarheid.** Externe agents kunnen onafhankelijk uitvallen. Stel time-outs in (`A2AAgent(timeout=...)`) en
  verwerk gedeeltelijke storingen. `InMemoryTaskStore` verliest taken bij een herstart; productiereplica's hebben
  een gedeelde, duurzame opslag met eigendomscontroles nodig.
- **Kosten.** Een externe agent kan nul, één of meerdere modelaanroepen doen. Fan-out kan het tokenverbruik
  vermenigvuldigen; geef de voorkeur aan routering naar **één** geschikte agent in plaats van het bericht naar veel agents te sturen.

Zie voor een agent die later volgens een schema of gebeurtenis moet draaien in plaats van direct een peer aan te roepen
[Les 10: routines](../lesson-10-routines/README.md) (preview).

---

## Praktische oefeningen

1. **Een tweede service toevoegen.** Kopieer `a2a_server.py` om de **employee-search** agent beschikbaar te maken op poort
   9001 met een eigen Agent Card en vaardigheden. Voer beide uit en laat een client elk ervan aanroepen.
2. **Externe peers orkestreren.** Bouw een kleine `HandoffBuilder` (of eenvoudige router) waarvan de deelnemers
   twee `A2AAgent`s bevatten die naar uw twee services verwijzen. Routeer een query naar de juiste service.
3. **Beveilig de verbinding.** Voeg een `auth_interceptor` toe aan de client en vereis een bearer-token op de server.
   Wat gaat er mis als het token ontbreekt? Waar zou u het token in productie opslaan?
4. **Overdracht versus A2A.** Schrijf twee korte alinea's: wanneer zou u de overdracht binnen het proces uit Les 2 behouden,
   en wanneer is de extra complexiteit van A2A gerechtvaardigd? Geef van elk een concreet voorbeeld.

---

## Bronnen

- [A2A-agents zelf hosten — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Workflowmogelijkheden en orkestratie met meerdere agents — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protocolspecificatie](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Verbinding maken met een A2A-eindpunt vanuit Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Het Microsoft Copilot-harnas gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van het Microsoft Copilot-harnas en veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents aangestuurd door het Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine voor Microsoft 365 Copilot vergelijken](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework-integratie met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Verbinding maken met externe A2A-agents met Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Vorige:** [Les 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->