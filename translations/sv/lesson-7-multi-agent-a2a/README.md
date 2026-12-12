# Lektion 7: Orkestrering av flera agenter och agent-till-agent (A2A)

Av [Lektion 6](../lesson-6-toolbox/README.md) kan du skapa styrda verktyg och värdbaserade agenter.
Men verkliga system använder sällan **en** agent. När du skalar upp kombinerar du **många** agenter — vissa
äger du, vissa ägs av andra team och vissa körs i helt andra organisationer. Den här lektionen handlar om
hur agenter arbetar **tillsammans**.

Du har redan stött på en form av design med flera agenter i
[Lektion 2:s `agent-orchestration.py`](../lesson-2-agent-development/README.md): mönstret **för överlämning**
där en triage-agent dirigerar till specialister **inom en enda process**. Den här lektionen går
en nivå upp — till **Agent-till-agent (A2A)**, det öppna protokollet för agenter som körs som oberoende
**nätverksanslutna tjänster** och anropar varandra över process-, team- och organisationsgränser.

## Lärandemål

I slutet av den här lektionen kommer du att kunna:

- Förklara skillnaden mellan **orkestrering i processen** (överlämnings-/arbetsflöden) och
  **Agent-till-agent- (A2A-)** kommunikation och välja rätt alternativ.
- Beskriva A2A:s byggstenar: **Agentkort**, **färdigheter**, **uppgifter**, och **identifiering**.
- **Exponera** en Microsoft Agent Framework-agent som en A2A-tjänst med `A2AExecutor`.
- **Använda** en fjärragent som nätverksansluten motpart med `A2AAgent`.
- Tillämpa företagshänsyn på A2A: **säkerhet, identitet, styrning, observerbarhet och kostnad**.

---

## Förkunskaper

1. Slutfört [Lektion 2](../lesson-2-agent-development/README.md) (agentutveckling och orkestrering).
2. För **servern**, ett **Microsoft Foundry** projekt med en `gpt-5-codex` distribution och
   **Azure CLI** autentiserad med `az login`. Den lokala klienten behöver inte Azure-autentiseringsuppgifter.
3. **Python 3.12+** med kursens beroenden installerade (`python -m pip install -r requirements.txt`
   från lagringsplatsens rotkatalog). `agent-framework-a2a` **adaptern** är en förhandsversion; exemplet använder
   A2A Python SDK 1.x med dess `http-server` extra och Uvicorn för att tillhandahålla HTTP.
4. Ange `FOUNDRY_PROJECT_ENDPOINT` i rotkatalogen `.env`. Om din kodningsdistribution har ett anpassat
   namn anger du `FOUNDRY_CODING_MODEL` som det namnet; standardvärdet är `gpt-5-codex`.

---

## 1. Två sätt för agenter att samarbeta

Det finns inget enda mönster för flera agenter. Välj det som passar din **gräns**:

| Mönster | Var agenter körs | Hur de ansluter | Använd när |
|---------|------------------|------------------|----------|
| **Överlämnings- / arbetsflöde** (Lektion 2) | En process, en kodbas | Graf i minnet (`HandoffBuilder`, `WorkflowBuilder`) | Du äger alla agenter och distribuerar dem tillsammans. |
| **Agent-till-agent (A2A)** (den här lektionen) | Separata tjänster, separata livscykler | Öppet **A2A-protokoll** via HTTP, identifierade med **Agentkort** | Agenter ägs av olika team/organisationer, skalas oberoende av varandra eller är skrivna i olika ramverk. |

Överlämning handlar om **routning i ett program**. A2A handlar om **att komponera agenter som
oberoende tjänster** — motsvarigheten för agenter till att gå från funktionsanrop till mikrotjänster.

Den anpassade orkestreringen med flera agenter och de nätverksanslutna A2A-motparter som du bygger här passar in i
**sökvägen för** värdbaserade agenter **anpassade motoragenter** i Microsoft 365 Copilot
stöder också agent-till-agent-scenarier.
Microsoft Copilot-harnessen **(förhandsversionen)** i Foundry kan delegera till inbyggda underagenter, men
det är inte samma gräns som för oberoende distribuerade, nätverksanslutna A2A-motparter.
Foundrys [hanterade A2A-verktyg](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
är ett separat sätt att **anropa** fjärragenter: `a2a` för protokoll 1.0 är allmänt tillgängligt;
`a2a_preview` för protokoll 0.3 är fortfarande en förhandsversion. Här kör du **servern och klienten själv**;
ingendera distribueras av exemplet.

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

> **De kan komponeras.** En orkestrator som du bygger med `HandoffBuilder` kan ha **fjärrbaserade A2A-agenter**
> som deltagare — routning inom processen till tjänster som själva kan köras var som helst.

---

## 2. A2A:s byggstenar

A2A är ett **öppet protokoll** (som inte är specifikt för Microsoft), så en A2A-agent kan användas av Microsoft
Agent Framework, LangGraph, anpassad kod eller ett annat företags teknikstack. Fyra begrepp är viktiga:

- **Agentkort** — ett litet JSON-dokument som publiceras på
  `/.well-known/agent-card.json`och annonserar agentens **namn, beskrivning, URL, version,
  färdigheter och funktioner**. Det är så en klient **upptäcker** vad en fjärragent kan göra.
- **Färdigheter** — det som agenten deklareras kunna göra (`id`, `name`, `description`, `tags`,
  `examples`). Klienter (och modeller) använder dessa för att avgöra om de ska anropa agenten.
- **Uppgifter** — en tjänst kan returnera ett meddelande direkt eller spåra en begäran som en **uppgift** (inskickad →
  pågår → slutförd/misslyckad). Den här servern spårar uppgifter i minnet och publicerar agentens
  strömmande text som en **artefakt**: utdata som klienten läser från den slutförda uppgiften.
- **Identifiering** — en klient som bara får en URL hämtar agentkortet och får veta hur agenten ska anropas.

---

## 3. Exponera en agent som en A2A-tjänst — `a2a_server.py`

Sidan **Bygg/server** omsluter kodningsassistenten med `A2AExecutor`. I
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` gör två saker. För det första
deklarerar `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`dess agentkort: klienten
får veta både vart ett meddelande ska skickas och hur det ska kodas. För det andra monterar servern två rutter:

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

Lägg märke till att agentkoden är **oförändrad** — `A2AExecutor` anpassar din befintliga agent till protokollet.
Exemplets `FoundryTextExecutor` bevarar en detalj i Responses-strömmen: den slutliga
textögonblicksbilden **ersätter** de strömmade fragmenten i stället för att lägga till svaret en andra gång.
Agentkortet gör agenten **identifierbar** för alla A2A-klienter.

---

## 4. Använda en fjärragent — `a2a_client.py`

Sidan **Använd** ansluter till en fjärragent **via URL**, hämtar dess agentkort och anropar den
precis som en lokal agent. Se [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Här `url` är den betrodda serverns bas-URL. Om du bara skickar `url` till `A2AAgent` skulle ett minimalt kort skapas
i stället för att det publicerade kortet hämtas.

Det är hela poängen med A2A: ur anroparens perspektiv fungerar en fjärragent som vilken annan
`agent_framework` agent som helst, så du kan lägga in den i ett arbetsflöde eller lämna över till den — trots att den körs
i en annan process, på en annan dator och ägs av ett annat team.

### Kör hela flödet

Kör de här kommandona från **lagringsplatsens rotkatalog**, med kursmiljön i båda terminalerna.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Du ser kodningsassistentens svar komma via A2A-protokollet. Öppna
`http://localhost:9000/.well-known/agent-card.json` i en webbläsare för att se det publicerade agentkortet.
Om port 9000 är upptagen ändrar du både `A2A_PORT` och `A2A_SERVER_URL` i `.env`. Behåll `A2A_HOST`
på loopback: demonstrationen har **ingen autentisering**. Stoppa servern med Ctrl+C.

**Utan Azure:** kör `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A-
testet startar en server på en tillgänglig loopback-port, identifierar agentkortet och skickar en riktig
JSON-RPC-begäran via `A2AAgent`. En deterministisk agent ersätter endast den modellbaserade agenten.

---

## 5. Företagshänsyn

När agenter blir nätverksanslutna tjänster uppstår samma frågor som i alla distribuerade system —
plus några som är specifika för AI:

- **Identitet och autentisering.** Agentkortets `security_schemes` och `security_requirements`
  **beskriver**, men tillämpar inte autentisering. Innan distribution ska du tillämpa autentisering och
  auktorisera varje anropares uppgifts- och kontext-ID:n. Klienter kan bifoga autentiseringsuppgifter med en
  `auth_interceptor`; använd HTTPS och betrodda agent-URL:er för nätverksanslutna motparter.
- **Styrning.** Kombinera A2A med [verktygslådan från lektion 6](../lesson-6-toolbox/README.md): en fjärr-
  agent kan publiceras som ett **A2A-verktyg** i en styrd verktygslåda så att RBAC, injicering av autentiseringsuppgifter
  och skyddsprinciper tillämpas centralt.
- **Observerbarhet.** En begäran passerar nu processgränser, så spårning måste föras vidare genom hela anropet.
  Aktivera [Foundry-observerbarhet / OpenTelemetry](../lesson-3-agent-evals/README.md) för **både** både
  orkestratorn och varje fjärragent, så att du får en enda spårning från början till slut.
- **Versionshantering.** Agentkortet har en `version`. Behandla det som ett API: ändringar som lägger till funktioner är säkra;
  om en färdighets kontrakt ändras på ett inkompatibelt sätt krävs en ny version och en migreringsperiod för användarna.
- **Tillförlitlighet.** Fjärragenter kan fallera oberoende av varandra. Ange tidsgränser (`A2AAgent(timeout=...)`) och
  hantera partiella fel. `InMemoryTaskStore` förlorar uppgifter vid omstart; produktionsrepliker behöver
  ett gemensamt, beständigt lager med kontroller av ägarskap.
- **Kostnad.** En fjärragent kan göra noll, ett eller flera modellanrop. Utskick till flera agenter kan mångdubbla token-
  kostnaden; föredra att dirigera till **en** lämplig agent framför att sända ut till många.

Om en agent ska köras senare enligt ett schema eller vid en händelse i stället för att anropa en motpart direkt kan du läsa
[Lektion 10: rutiner](../lesson-10-routines/README.md) (förhandsversion).

---

## Praktiska övningar

1. **Lägg till en andra tjänst.** Kopiera `a2a_server.py` för att exponera **employee-search** agenten på port
   9001 med ett eget agentkort och egna färdigheter. Kör båda och låt en klient anropa var och en.
2. **Orkestrera fjärrmotparter.** Bygg en liten `HandoffBuilder` (eller en vanlig router) vars deltagare
   omfattar två `A2AAgent`s som pekar på dina två tjänster. Dirigera en fråga till rätt tjänst.
3. **Skydda den.** Lägg till en `auth_interceptor` hos klienten och kräv en bearer-token på servern.
   Vad slutar fungera om token saknas? Var skulle du lagra token i produktion?
4. **Överlämning jämfört med A2A.** Skriv två korta stycken: när skulle du behålla överlämning inom processen från
   lektion 2, och när är A2A:s extra komplexitet motiverad? Ge ett konkret exempel på vartdera.

---

## Resurser

- [A2A-agenter med egen värd – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Arbetsflödesfunktioner och orkestrering av flera agenter – Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifikation för A2A-protokollet](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Ansluta till en A2A-slutpunkt från Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använda Microsoft Copilot-harnessen med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelande om Microsoft Copilot-harnessen och motståndskraft hos värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämföra deklarativa agenter och anpassade motoragenter för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework-integrering med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ansluta till fjärrbaserade A2A-agenter med Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Föregående:** [Lektion 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->