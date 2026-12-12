# Leksjon 7: Orkestrering av flere agenter og agent-til-agent (A2A)

Etter [Leksjon 6](../lesson-6-toolbox/README.md) kan du bygge styrte verktøy og driftede agenter.
Men virkelige systemer bruker sjelden **én** agent. Etter hvert som systemet vokser, setter du sammen **mange** agenter – noen du
eier, noen som eies av andre team, og noen som kjører i helt andre organisasjoner. Denne leksjonen handler om
hvordan agenter samarbeider **med hverandre**.

Du møtte allerede én form for design med flere agenter i
[Leksjon 2s `agent-orchestration.py`](../lesson-2-agent-development/README.md): **overleverings**
mønsteret, der en triageagent videresender til spesialister **i én enkelt prosess**. Denne leksjonen går
ett nivå opp – til **agent-til-agent (A2A)**, den åpne protokollen for agenter som kjører som uavhengige
**nettverkstjenester** og kaller hverandre på tvers av prosess-, team- og organisasjonsgrenser.

## Læringsmål

Når du er ferdig med denne leksjonen, kan du:

- Forklare forskjellen mellom **orkestrering i prosessen** (overleverings/arbeidsflyter) og
  **agent-til-agent (A2A)** kommunikasjon, og velge riktig løsning.
- Beskrive A2A-byggesteinene: **Agent Card**, **ferdigheter**, **oppgaver**, og **oppdagelse**.
- **Eksponere** en Microsoft Agent Framework-agent som en A2A-tjeneste med `A2AExecutor`.
- **Bruke** en ekstern agent som en nettverkstilkoblet likestilt agent med `A2AAgent`.
- Bruke virksomhetshensyn for A2A: **sikkerhet, identitet, styring, observerbarhet og kostnader**.

---

## Forutsetninger

1. Fullført [Leksjon 2](../lesson-2-agent-development/README.md) (agentutvikling og orkestrering).
2. For **serveren**, et **Microsoft Foundry** prosjekt med en `gpt-5-codex` distribusjon, og
   **Azure CLI** autentisert med `az login`. Den lokale klienten trenger ikke Azure-legitimasjon.
3. **Python 3.12+** med kursavhengighetene installert (`python -m pip install -r requirements.txt`
   fra roten av repositoriet). Adapteren `agent-framework-a2a` **adapteren** er en forhåndsversjon; eksemplet bruker
   A2A Python SDK 1.x med tillegget `http-server` og Uvicorn til å levere HTTP.
4. Angi `FOUNDRY_PROJECT_ENDPOINT` i rotmappen `.env`. Hvis kodebasens distribusjon har et egendefinert
   navn, angir du `FOUNDRY_CODING_MODEL` til dette navnet; standardverdien er `gpt-5-codex`.

---

## 1. To måter agenter samarbeider på

Det finnes ikke ett enkelt mønster for «flere agenter». Velg det som passer til **grensen**:

| Mønster | Hvor agentene kjører | Hvordan de kobles sammen | Brukes når |
|---------|------------------|------------------|----------|
| **Overleverings / arbeidsflyt** (Leksjon 2) | Én prosess, én kodebase | Graf i minnet (`HandoffBuilder`, `WorkflowBuilder`) | Du eier alle agentene og distribuerer dem sammen. |
| **Agent-til-agent (A2A)** (denne leksjonen) | Separate tjenester med separate livssykluser | Åpen **A2A-protokoll** over HTTP, oppdaget via **Agent Cards** | Agentene eies av ulike team/organisasjoner, skalerer uavhengig eller er skrevet med ulike rammeverk. |

Overlevering handler om **ruting i en applikasjon**. A2A handler om **å sette sammen agenter som
uavhengige tjenester** – agentenes parallell til overgangen fra funksjonskall til mikrotjenester.

Den tilpassede orkestreringen med flere agenter og de nettverkstilkoblede A2A-agentene du bygger her, passer inn i
**driftet agent** banen i Foundry; Microsoft 365 Copilot **agenter med tilpasset motor** støtter også
agent-til-agent-scenarioer.
Microsoft Copilot-harnessen **(forhåndsversjonen)** i Foundry kan delegere til innebygde underagenter, men
det er ikke den samme grensen som mellom uavhengig distribuerte, nettverkstilkoblede A2A-agenter.
Foundrys [administrerte A2A-verktøy](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
er en annen måte å **kalle** eksterne agenter på: `a2a` for protokoll 1.0 er allment tilgjengelig;
`a2a_preview` for protokoll 0.3 er fortsatt i forhåndsversjon. Her kjører du **serveren og klienten selv**;
ingen av dem distribueres av eksemplet.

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

> **De settes sammen.** En orkestrator du bygger med `HandoffBuilder` kan ha **eksterne A2A-agenter**
> som deltakere – ruting i prosessen til tjenester som selv kan kjøre hvor som helst.

---

## 2. A2A-byggesteinene

A2A er en **åpen protokoll** (som ikke er spesifikk for Microsoft), så en A2A-agent kan brukes av Microsoft
Agent Framework, LangGraph, egendefinert kode eller en annen bedrifts plattform. Fire begreper er viktige:

- **Agent Card** – et lite JSON-dokument, publisert på
  `/.well-known/agent-card.json`, som oppgir agentens **navn, beskrivelse, URL, versjon,
  ferdigheter og funksjoner**. Slik **oppdager** en klient hva en ekstern agent kan gjøre.
- **Ferdigheter** – det agenten er oppgitt å kunne gjøre (`id`, `name`, `description`, `tags`,
  `examples`). Klienter (og modeller) bruker disse for å avgjøre om agenten skal kalles.
- **Oppgaver** – en tjeneste kan returnere en melding direkte eller følge en forespørsel som en **oppgave** (sendt →
  pågår → fullført/mislyktes). Denne serveren følger oppgaver i minnet og publiserer agentens
  strømmede tekst som et **artefakt**: utdataene som klienten leser fra den fullførte oppgaven.
- **Oppdagelse** – en klient som bare har fått en URL, henter Agent Card og finner ut hvordan agenten skal kalles.

---

## 3. Eksponer en agent som en A2A-tjeneste – `a2a_server.py`

Bygg **bygg/server** siden pakker kodeassistenten inn med `A2AExecutor`. I
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` gjør Agent Card to ting. Først
deklarerer det `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klienten
får vite både hvor meldingen skal sendes, og hvordan den skal kodes. Deretter monterer serveren to ruter:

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

Legg merke til at agentkoden er **uendret** — `A2AExecutor` tilpasser den eksisterende agenten din til protokollen.
Eksemplets `FoundryTextExecutor` bevarer én detalj fra Responses-strømmen: det endelige
øyeblikksbildet av teksten **erstatter** de strømmede fragmentene i stedet for å legge til svaret én gang til.
Agent Card gjør agenten **oppdagbar** for alle A2A-klienter.

---

## 4. Bruk en ekstern agent – `a2a_client.py`

Bruk **bruk** siden kobler seg til en ekstern agent **via URL**, henter Agent Card og kaller agenten
akkurat som en lokal agent. Se [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Her `url` er basis-URL-en til den klarerte serveren. Hvis du bare sender `url` til `A2AAgent` ville det blitt konstruert
et minimalt kort i stedet for å hente det publiserte kortet.

Det er hele poenget med A2A: Fra den som kaller agentens side oppfører en ekstern agent seg som enhver annen
`agent_framework` agent, så du kan sette den inn i en arbeidsflyt eller overlate en oppgave til den – selv om den kjører
i en annen prosess, på en annen maskin og eies av et annet team.

### Kjør hele eksemplet

Kjør disse kommandoene fra **roten av repositoriet**, med kursmiljøet i begge terminalene.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Du vil se svaret fra kodeassistenten komme via A2A-protokollen. Åpne
`http://localhost:9000/.well-known/agent-card.json` i en nettleser for å se det publiserte Agent Card.
Hvis port 9000 er opptatt, endrer du både `A2A_PORT` og `A2A_SERVER_URL` i `.env`. Behold `A2A_HOST`
på loopback-adressen: demonstrasjonen har **ingen autentisering**. Stopp serveren med Ctrl+C.

**Uten Azure:** kjør `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
testen starter en server på en tilgjengelig loopback-port, oppdager Agent Card og sender en faktisk
JSON-RPC-forespørsel via `A2AAgent`. En deterministisk agent erstatter bare den modellbaserte agenten.

---

## 5. Hensyn i virksomheter

Når agenter gjøres om til nettverkstjenester, oppstår de samme hensynene som i ethvert distribuert system –
pluss noen som er spesifikke for kunstig intelligens:

- **Identitet og autentisering.** Agent Cards `security_schemes` og `security_requirements`
  **beskriver**, men håndhever ikke autentisering. Før distribusjon må du håndheve autentisering og
  autorisere hver innringers oppgave- og kontekst-ID-er. Klienter kan legge ved legitimasjon med en
  `auth_interceptor`; bruk HTTPS og klarerte agent-URL-er for nettverkstilkoblede agenter.
- **Styring.** Kombiner A2A med [Verktøykassen i leksjon 6](../lesson-6-toolbox/README.md): en ekstern
  agent kan publiseres som et **A2A-verktøy** i en styrt verktøykasse, slik at RBAC, injisering av legitimasjon
  og retningslinjer for sikkerhetstiltak gjelder sentralt.
- **Observerbarhet.** En forespørsel krysser nå prosessgrenser, så sporingsinformasjon må videreføres gjennom hele kallet.
  Aktiver [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) på **både** orkestratoren
  og hver eksterne agent, slik at du får ett ende-til-ende-spor.
- **Versjonering.** Agent Card har et `version`. Behandle det som et API: bakoverkompatible tillegg er trygge;
  endringer som bryter en ferdighets kontrakt, krever en ny versjon og en overgangsperiode for brukerne.
- **Pålitelighet.** Eksterne agenter kan feile uavhengig av hverandre. Angi tidsavbrudd (`A2AAgent(timeout=...)`) og
  håndter delvise feil. `InMemoryTaskStore` mister oppgaver ved omstart; produksjonsreplikaer trenger
  et delt, varig lager med kontroller av eierskap.
- **Kostnader.** En ekstern agent kan gjøre null, ett eller flere modellkall. Flere parallelle kall kan mangedoble token
  forbruket; foretrekk ruting til **én** egnet agent fremfor å kringkaste til mange.

Hvis en agent skal kjøres senere etter en tidsplan eller hendelse i stedet for å kalle en annen agent umiddelbart, kan du se
[Leksjon 10: rutiner](../lesson-10-routines/README.md) (forhåndsversjon).

---

## Praktiske øvelser

1. **Legg til en tjeneste til.** Kopier `a2a_server.py` for å eksponere **employee-search** agenten på port
   9001 med eget Agent Card og egne ferdigheter. Kjør begge tjenestene, og la en klient kalle hver av dem.
2. **Orkestrer eksterne agenter.** Bygg en liten `HandoffBuilder` (eller en enkel ruter) der deltakerne
   omfatter to `A2AAgent`er som peker på de to tjenestene dine. Send en forespørsel til riktig agent.
3. **Sikre tjenesten.** Legg til en `auth_interceptor` i klienten, og krev et bearer-token på serveren.
   Hva går galt hvis tokenet mangler? Hvor ville du lagret tokenet i produksjon?
4. **Overlevering kontra A2A.** Skriv to korte avsnitt: Når ville du beholdt overlevering i prosessen fra
   leksjon 2, og når forsvarer den ekstra kompleksiteten ved A2A seg? Gi et konkret eksempel på hver.

---

## Ressurser

- [Egen drift av A2A-agenter – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Arbeidsflytfunksjoner og orkestrering med flere agenter – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokollspesifikasjon](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Koble til et A2A-endepunkt fra Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harnessen og robusthet for driftede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter med agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Koble til eksterne A2A-agenter med Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Forrige:** [Leksjon 6 – Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->