# Lektion 7: Orkestrering af flere agenter og agent-til-agent (A2A)

Med [Lektion 6](../lesson-6-toolbox/README.md) kan du opbygge styrede værktøjer og hostede agenter.
Men virkelige systemer bruger sjældent **én** agent. Når du skalerer, sammensætter du **mange** agenter — nogle
ejer du, nogle ejes af andre teams, og nogle kører i helt andre organisationer. Denne lektion handler om
hvordan agenter arbejder **sammen**.

Du har allerede mødt én form for design med flere agenter i
[Lektion 2's `agent-orchestration.py`](../lesson-2-agent-development/README.md): **overdragelsesmønsteret**
, hvor en triageagent videresender til specialister **i én og samme proces**. Denne lektion går
ét niveau op — til **agent-til-agent (A2A)**, , den åbne protokol for agenter, der kører som uafhængige
**netværksbaserede tjenester** og kalder hinanden på tværs af proces-, team- og organisationsgrænser.

## Læringsmål

Når du har gennemført denne lektion, kan du:

- Forklare forskellen mellem **orkestrering i processen** (overdragelses/arbejdsgange) og
  **agent-til-agent (A2A)** kommunikation og vælge den rigtige løsning.
- Beskrive A2A-byggestenene: **Agent Card**, **færdigheder**, **opgaver**, og **opdagelse**.
- **Eksponere** en Microsoft Agent Framework-agent som en A2A-tjeneste med `A2AExecutor`.
- **Forbruge** en ekstern agent som en netværksbaseret peer med `A2AAgent`.
- Anvende virksomhedshensyn på A2A: **sikkerhed, identitet, styring, observerbarhed og omkostninger**.

---

## Forudsætninger

1. Gennemført [Lektion 2](../lesson-2-agent-development/README.md) (udvikling og orkestrering af agenter).
2. Til **serveren**, et **Microsoft Foundry** projekt med en `gpt-5-codex` installation, og
   **Azure CLI** godkendt med `az login`. Den lokale klient behøver ikke Azure-legitimationsoplysninger.
3. **Python 3.12+** med kursets afhængigheder installeret (`python -m pip install -r requirements.txt`
   fra rodmappen i lageret). `agent-framework-a2a` **Adapteren** er en forhåndsudgave; eksemplet bruger
   A2A Python SDK 1.x med dens `http-server` ekstraudstyr samt Uvicorn til at levere HTTP.
4. Angiv `FOUNDRY_PROJECT_ENDPOINT` i roden `.env`. Hvis din kodeinstallation har et brugerdefineret
   navn, skal du angive `FOUNDRY_CODING_MODEL` til det navn; standarden er `gpt-5-codex`.

---

## 1. To måder, agenter arbejder sammen på

Der findes ikke ét enkelt mønster for flere agenter. Vælg det, der passer til din **grænse**:

| Mønster | Hvor agenterne kører | Hvordan de forbindes | Bruges når |
|---------|------------------|------------------|----------|
| **Overdragelses / arbejdsgang** (Lektion 2) | Én proces, én kodebase | Graf i hukommelsen (`HandoffBuilder`, `WorkflowBuilder`) | Du ejer alle agenterne og udruller dem samlet. |
| **Agent-til-agent (A2A)** (denne lektion) | Separate tjenester, separate livscyklusser | Åben **A2A-protokol** via HTTP, opdaget gennem **Agent Cards** | Agenter ejes af forskellige teams/eller organisationer, skaleres uafhængigt eller er skrevet i forskellige frameworks. |

Overdragelse handler om **routing i en applikation**. A2A handler om **at sammensætte agenter som
uafhængige tjenester** — agenternes pendant til at gå fra funktionskald til mikrotjenester.

Den brugerdefinerede orkestrering af flere agenter og de netværksbaserede A2A-peers, du bygger her, passer ind i
**stien for hostede agenter** i Foundry; Microsoft 365 Copilots **agenter med brugerdefineret engine** understøtter også
agent-til-agent-scenarier.
Microsoft Copilot-harnessen **(forhåndsvisning)** i Foundry kan delegere til indbyggede underagenter, men
det er ikke den samme grænse som uafhængigt udrullede, netværksbaserede A2A-peers.
Foundrys [administrerede A2A-værktøj](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
er en separat måde at **kalde** eksterne agenter på: `a2a` for protokol 1.0 er generelt tilgængelig;
`a2a_preview` for protokol 0.3 er fortsat i forhåndsvisning. Her kører du selv **serveren og klienten**;
ingen af dem udrulles af eksemplet.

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

> **De kan sammensættes.** En orkestrator, du bygger med `HandoffBuilder` kan have **eksterne A2A-agenter**
> som deltagere — routing i processen til tjenester, der selv kan køre hvor som helst.

---

## 2. A2A-byggestenene

A2A er en **åben protokol** (ikke specifik for Microsoft), så en A2A-agent kan bruges af Microsoft
Agent Framework, LangGraph, brugerdefineret kode eller en anden virksomheds stack. Fire begreber er vigtige:

- **Agent Card** — et lille JSON-dokument, udgivet på
  `/.well-known/agent-card.json`, som annoncerer agentens **navn, beskrivelse, URL, version,
  færdigheder og funktioner**. Sådan **opdager** en klient, hvad en ekstern agent kan gøre.
- **Færdigheder** — det, agenten erklæret kan udføre (`id`, `name`, `description`, `tags`,
  `examples`). Klienter (og modeller) bruger disse til at afgøre, om de skal kalde agenten.
- **Opgaver** — en tjeneste kan returnere en meddelelse direkte eller følge en anmodning som en **opgave** (indsendt →
  igangværende → fuldført/mislykkedes). Denne server holder styr på opgaver i hukommelsen og udgiver agentens
  streamede tekst som et **artefakt**: det output, klienten læser fra den fuldførte opgave.
- **Opdagelse** — en klient, der kun får en URL, henter Agent Card og finder ud af, hvordan agenten skal kaldes.

---

## 3. Eksponér en agent som en A2A-tjeneste — `a2a_server.py`

Siden **til opbygning/og servering** indpakker kodningsassistenten med `A2AExecutor`. I
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` gør to ting. Først
erklærer `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`dets Agent Card
: klienten får både at vide, hvor en meddelelse skal sendes, og hvordan den skal kodes. Dernæst monterer serveren to ruter:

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

Bemærk, at agentkoden er **uændret** — `A2AExecutor` tilpasser din eksisterende agent til protokollen.
Eksemplets `FoundryTextExecutor` bevarer én detalje fra Responses-streamen: det endelige
øjebliksbillede af teksten **erstatter** de streamede fragmenter i stedet for at tilføje svaret endnu en gang.
Agent Card gør den **mulig at opdage** for enhver A2A-klient.

---

## 4. Forbrug en ekstern agent — `a2a_client.py`

Siden **til forbrug** forbinder til en ekstern agent **via URL**, henter dens Agent Card og kalder den
præcis som en lokal agent. Se [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Her `url` er basis-URL'en for den betroede server. Hvis du kun angiver `url` til `A2AAgent` ville der blive oprettet
et minimalt kort i stedet for at hente det offentliggjorte.

Det er hele pointen med A2A: set fra den kaldende parts side opfører en ekstern agent sig som enhver anden
`agent_framework` agent, så du kan føje den til en arbejdsgang eller overdrage en opgave til den — selvom den kører
i en anden proces, på en anden maskine og ejes af et andet team.

### Kør det fra start til slut

Kør disse kommandoer fra **roden af lageret**, med kursusmiljøet i begge terminaler.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Du vil se kodningsassistentens svar ankomme via A2A-protokollen. Åbn
`http://localhost:9000/.well-known/agent-card.json` i en browser for at se det offentliggjorte Agent Card.
Hvis port 9000 er optaget, skal du ændre både `A2A_PORT` og `A2A_SERVER_URL` i `.env`. Behold `A2A_HOST`
på loopback: Demonstrationen har **ingen godkendelse**. Stop serveren med Ctrl+C.

**Uden Azure:** kør `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A-
testen starter en server på en tilgængelig loopback-port, opdager Agent Card og sender en reel
JSON-RPC-anmodning via `A2AAgent`. Kun den modelbaserede agent erstattes af en deterministisk agent.

---

## 5. Hensyn i virksomheden

Når agenter bliver netværksbaserede tjenester, opstår de samme hensyn som i ethvert distribueret system —
samt nogle få, der er særlige for AI:

- **Identitet og godkendelse.** Agent Cards `security_schemes` og `security_requirements`
  **beskriver**, godkendelse, men håndhæver den ikke. Før udrulning skal du håndhæve godkendelse og
  godkende hver opkalders opgave- og kontekst-id'er. Klienter kan vedhæfte legitimationsoplysninger med en
  `auth_interceptor`; brug HTTPS og betroede agent-URL'er til netværksbaserede peers.
- **Styring.** Kombinér A2A med [Værktøjskassen fra lektion 6](../lesson-6-toolbox/README.md): en ekstern
  agent kan udgives som et **A2A-værktøj** i en styret værktøjskasse, så RBAC, indsættelse af legitimationsoplysninger
  og politikker for sikkerhedsforanstaltninger anvendes centralt.
- **Observerbarhed.** En anmodning krydser nu procesgrænser, så viderefør sporing på tværs af kaldet.
  Aktivér [Foundry-observerbarhed / OpenTelemetry](../lesson-3-agent-evals/README.md) på **både** både
  orkestratoren og hver ekstern agent, så du får én samlet sporing fra start til slut.
- **Versionering.** Agent Card har en `version`. Behandl det som et API: tilføjelser er sikre;
  hvis en færdigheds kontrakt ændres på en måde, der bryder kompatibiliteten, kræves en ny version og en migrationsperiode for brugerne.
- **Pålidelighed.** Eksterne agenter fejler uafhængigt af hinanden. Angiv tidsgrænser (`A2AAgent(timeout=...)`) og
  håndtér delvise fejl. `InMemoryTaskStore` mister opgaver ved genstart; produktionsreplikaer har brug for
  et fælles, holdbart lager med ejerskabskontrol.
- **Omkostninger.** En ekstern agent kan foretage nul, ét eller flere modelkald. Udsendelse til flere agenter kan mangedoble token-
  forbruget; foretræk routing til **én** egnet agent frem for at udsende til mange.

Hvis en agent skal køre senere efter en tidsplan eller hændelse i stedet for straks at kalde en peer, kan du se
[Lektion 10: rutiner](../lesson-10-routines/README.md) (forhåndsvisning).

---

## Praktiske øvelser

1. **Tilføj en tjeneste mere.** Kopiér `a2a_server.py` for at eksponere **medarbejdersøgnings** agenten på port
   9001 med sit eget Agent Card og sine egne færdigheder. Kør begge, og få en klient til at kalde hver af dem.
2. **Orkestrér eksterne peers.** Byg en lille `HandoffBuilder` (eller almindelig router) hvis deltagere
   omfatter to `A2AAgent`s, der peger på dine to tjenester. Send en forespørgsel til den rette.
3. **Sikr den.** Tilføj en `auth_interceptor` til klienten, og kræv et bearer-token på serveren.
   Hvad går galt, hvis tokenet mangler? Hvor ville du opbevare tokenet i produktion?
4. **Overdragelse kontra A2A.** Skriv to korte afsnit: Hvornår ville du beholde overdragelsen i processen fra lektion 2, og hvornår er den ekstra kompleksitet ved
   A2A berettiget? Giv et konkret eksempel på begge dele.

---

## Ressourcer

- [Selvhostede A2A-agenter — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Arbejdsgangsfunktioner og orkestrering af flere agenter — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A-protokolspecifikation](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Opret forbindelse til et A2A-slutpunkt fra Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harnessen med prompt-agenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harnessen og modstandsdygtighed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter, der drives af Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefineret engine til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework-integration med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Opret forbindelse til eksterne A2A-agenter med Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Forrige:** [Lektion 6 — Microsoft-værktøjskassen](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->