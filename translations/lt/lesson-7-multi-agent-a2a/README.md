# 7 pamoka: kelių agentų orkestravimas ir agentų tarpusavio ryšys (A2A)

Parengta pagal [6 pamoką](../lesson-6-toolbox/README.md) galite kurti valdomus įrankius ir priglobtus agentus.
Tačiau realiose sistemose retai naudojamas **vienas** agentas. Didėjant mastui, kuriate sistemas iš **daugelio** agentų — vieni priklauso
jums, kiti – kitoms komandoms, o dar kiti veikia visai kitose organizacijose. Šioje pamokoje aptarsime,
kaip agentai veikia **kartu**.

Vieną kelių agentų architektūros variantą jau matėte
[2 pamokoje `agent-orchestration.py`](../lesson-2-agent-development/README.md): tai **perdavimo**
šablonas, kai rūšiavimo agentas nukreipia užklausas specialistams **viename procese**. Šioje pamokoje pakilsime
vienu lygmeniu aukščiau — prie **agentų tarpusavio ryšio (A2A)**, atvirojo protokolo agentams, veikiantiems kaip nepriklausomos
**tinklo paslaugos** ir bendraujantiems tarpusavyje per procesų, komandų ir organizacijų ribas.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti skirtumą tarp **orkestravimo procese** (perdavimo/darbo eigų) ir
  **agentų tarpusavio ryšio (A2A)** komunikacijos bei pasirinkti tinkamą variantą.
- Apibūdinti pagrindinius A2A elementus: **agento kortelę**, **įgūdžius**, **užduotis**, ir **aptikimą**.
- **Pateikti** „Microsoft Agent Framework“ agentą kaip A2A paslaugą naudojant `A2AExecutor`.
- **Naudoti** nuotolinį agentą kaip tinklo mazgą naudojant `A2AAgent`.
- Taikyti A2A įmonių aplinkos principus: **saugą, tapatybę, valdymą, stebimumą ir sąnaudas**.

---

## Būtinos žinios

1. Baigta [2 pamoka](../lesson-2-agent-development/README.md) (agentų kūrimas ir orkestravimas).
2. Serveriui **serverio**, „Microsoft Foundry“ **projektas su** diegimu ir `gpt-5-codex` Azure CLI
   **autentifikuota naudojant** . Vietiniam klientui Azure kredencialų nereikia. `az login`Python 3.12
3. **su įdiegtomis kurso priklausomybėmis+** iš saugyklos šakninio katalogo (`python -m pip install -r requirements.txt`
   .)Adapteris `agent-framework-a2a` **yra išankstinės versijos; pavyzdyje naudojamas** 1.x A2A Python SDK su jo
   priedu ir „Uvicorn“ HTTP užklausoms aptarnauti. `http-server` Nustatykite
4. šakniniame kataloge `FOUNDRY_PROJECT_ENDPOINT` . Jei jūsų kodo diegimas turi pasirinktinį `.env`pavadinimą, nustatykite
   į tą pavadinimą; numatytoji reikšmė yra `FOUNDRY_CODING_MODEL` 1. Du agentų bendradarbiavimo būdai `gpt-5-codex`.

---

## Nėra vieno universalaus kelių agentų šablono. Pasirinkite tą, kuris atitinka jūsų

ribas **Šablonas**:

| Kur veikia agentai | Kaip jie sujungiami | Kada naudoti | Perdavimas |
|---------|------------------|------------------|----------|
| **Darbo eiga / 2 pamoka** (Vienas procesas, viena kodų bazė) | Atmintyje esantis grafas | Jums priklauso visi agentai ir diegiate juos kartu. (`HandoffBuilder`, `WorkflowBuilder`) | Agentų tarpusavio ryšys |
| **A2A (ši pamoka)** (Atskiri paslaugų komponentai, atskiri gyvavimo ciklai) | Atvirasis | A2A protokolas **per HTTP, aptinkamas naudojant** agento korteles **Agentai priklauso skirtingoms komandoms** | arba organizacijoms, plečiami nepriklausomai ar sukurti naudojant skirtingas sistemas./Perdavimas reiškia |

nukreipimą programos viduje **A2A reiškia**. agentų komponavimą kaip **nepriklausomas paslaugas
— agentams tai tas pats, kas perėjimas nuo funkcijų iškvietimų prie mikropaslaugų.** Čia kuriama pasirinktinė kelių agentų orkestracija ir tinkliniai A2A mazgai atitinka

priglobto agento
**kelią „Foundry“; „Microsoft 365 Copilot“** pasirinktinio modulio agentai **taip pat palaiko** agentų tarpusavio ryšio scenarijus.
„Microsoft Copilot“ aplinka
peržiūros versija **(„Foundry“ gali deleguoti užduotis integruotiems poagentams, tačiau)** tai nėra tas pats, kas nepriklausomai diegiami tinkliniai A2A mazgai.
„Foundry“
valdomas A2A įrankis [yra atskiras būdas](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
iškviesti **nuotolinius agentus:** 1.0 protokolui jau visuotinai prieinama; `a2a` 0.3 protokolo versija tebėra peržiūros. Čia patys paleisite
`a2a_preview` serverį ir klientą **— pavyzdyje jie nediegiami.**;
Jūsų kuriama orkestracija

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

> **Naudojant.** sukurta orkestravimo sistema gali turėti `HandoffBuilder` nuotolinius A2A agentus **kaip dalyvius — nukreipti užklausas procese į paslaugas, kurios gali veikti bet kur.**
> 2. Pagrindiniai A2A elementai

---

## A2A yra

atvirasis protokolas **nepriklausantis tik „Microsoft“** (, todėl A2A agentą gali naudoti „Microsoft)Agent Framework“, „LangGraph“, pasirinktinė programinė įranga ar kitos bendrovės platforma. Svarbios keturios sąvokos:
Agento kortelė

- **— nedidelis JSON dokumentas, paskelbtas adresu** , kuriame pateikiamas agento
  `/.well-known/agent-card.json`pavadinimas, aprašas, URL, versija, **įgūdžiai ir galimybės
  . Taip klientas**. sužino **ką gali atlikti nuotolinis agentas.** Įgūdžiai
- **— deklaruoti agento gebėjimai** . Klientai (`id`, `name`, `description`, `tags`,
  `examples`)ir modeliai (pagal juos nusprendžia, ar iškviesti agentą.) Užduotys
- **— paslauga gali iškart grąžinti pranešimą arba stebėti užklausą kaip** užduotį **pateikta →** (vykdoma → užbaigta
  nepavyko/. Šis serveris užduotis saugo atmintyje ir paskelbia agento)srautiniu būdu gautą tekstą kaip
  artefaktą **— išvestį, kurią klientas nuskaito iš užbaigtos užduoties.**: Aptikimas
- **— klientui tereikia URL: jis gauna agento kortelę ir sužino, kaip iškviesti agentą.** 3. Pateikite agentą kaip A2A paslaugą —

---

## Pusėje, skirtoje `a2a_server.py`

kurti ir **aptarnauti/esanti dalis apgaubia kodavimo asistentą naudodama** . Funkcija `A2AExecutor`atlieka du veiksmus. Pirma, agento kortelėje
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` deklaruojama
: klientas `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`sužino, kur siųsti pranešimą ir kaip jį užkoduoti. Antra, serveryje sukuriami du maršrutai:
Atkreipkite dėmesį, kad agento kodas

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

nepakeistas **pritaiko esamą agentą protokolui.** — `A2AExecutor` Pavyzdyje
išsaugota viena „Responses“ srauto ypatybė: galutinė `FoundryTextExecutor` teksto momentinė kopija
pakeičia **srautu perduotus fragmentus, o ne prideda atsakymą dar kartą.** Agento kortelė leidžia jį
aptikti **bet kuriam A2A klientui.** 4. Naudokite nuotolinį agentą —

---

## Dalis, skirta `a2a_client.py`

naudoti **nuotolinį agentą, prisijungia prie jo** pagal URL **, gauna agento kortelę ir jį iškviečia**, lygiai taip pat kaip vietinį agentą. Žr.
Čia [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

pateikiamas patikimo serverio bazinis URL. Nurodžius tik `url` būtų sukurta `url` minimali kortelė, o ne gauta paskelbta kortelė. `A2AAgent` Tokia ir yra A2A esmė: skambinančiojo pusėje nuotolinis agentas veikia kaip bet kuris kitas
agentas, todėl galite jį įtraukti į darbo eigą arba perduoti jam užduotį — nors jis veikia

kitame procese, kitame kompiuteryje ir priklauso kitai komandai.
`agent_framework` Paleiskite visą sprendimą
Šias komandas vykdykite iš

### saugyklos šakninio katalogo

naudodami kurso aplinką abiejuose terminaluose. **Pamatysite, kaip kodavimo asistento atsakymas gaunamas A2A protokolu. Naršyklėje atidarykite**, ir peržiūrėkite paskelbtą agento kortelę.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Jei 9000 prievadas užimtas, pakeiskite abu
`http://localhost:9000/.well-known/agent-card.json` ir
įrašus faile `A2A_PORT` . Palikite `A2A_SERVER_URL` loopback sąsajoje: demonstracijoje `.env`nėra autentifikavimo `A2A_HOST`
Sustabdykite serverį paspausdami Ctrl+C. **Be Azure**. paleiskite

**. A2A:** testas paleidžia serverį pasiekiamame loopback prievade, aptinka agento kortelę ir siunčia tikrą `python -m unittest discover -s tests -p test_toolbox_a2a.py`JSON-RPC užklausą per
. Modeliu pagrįstą agentą pakeičia deterministinis agentas.
5. Įmonių aplinkos aspektai `A2AAgent`Pavertus agentus tinklo paslaugomis iškyla tos pačios problemos kaip ir bet kurioje paskirstytoje sistemoje —

---

## taip pat ir kelios konkrečiai su DI susijusios problemos:

Tapatybė ir autentifikavimas
Agento kortelės laukai

- **ir.** aprašo autentifikavimą, `security_schemes` bet jo neužtikrina. Prieš diegdami įgyvendinkite autentifikavimą ir `security_requirements`
  **kiekvienam skambinančiajam autorizuokite užduoties ir konteksto ID. Klientai gali pridėti kredencialus naudodami**, ; naudokite HTTPS ir patikimus agentų URL tinklo mazgams.
  Valdymas
  `auth_interceptor`Derinkite A2A su
- **6 pamokos „Toolbox“.** : nuotolinį [agentą galima paskelbti kaip](../lesson-6-toolbox/README.md)A2A įrankį
  valdomame įrankių rinkinyje, kad RBAC, kredencialų įterpimas **ir apsaugos taisyklės būtų taikomos centralizuotai.** Stebimumas
  Užklausa dabar kerta procesų ribas, todėl perduokite sekimo duomenis per visą iškvietimą.
- **Įjunkite.** „Foundry Observability“
  ir „OpenTelemetry“ [abiem / —](../lesson-3-agent-evals/README.md) orkestratoriui ir kiekvienam nuotoliniam agentui — kad gautumėte vieną galinį sekimo įrašą. **Versijavimas** Agento kortelėje yra
  . Laikykite ją API: papildomi pakeitimai yra saugūs;
- **įgūdžio sutarties pakeitimui reikia naujos versijos ir migravimo laikotarpio naudotojams..** Patikimumas `version`Nuotoliniai agentai gali sugesti nepriklausomai. Nustatykite skirtąsias trukmes
  ir
- **tinkamai apdorokite dalinius gedimus..** Perkrovus prarandamos užduotys; gamybinėms kopijoms reikia (`A2AAgent(timeout=...)`) bendros, patvarios saugyklos su nuosavybės patikromis.
  Sąnaudos `InMemoryTaskStore` Nuotolinis agentas gali atlikti nulį, vieną arba kelis modelio iškvietimus. Užklausų išplatinimas gali padidinti žetonų
  sąnaudas; verčiau nukreipkite užklausą į
- **vieną.** tinkamą agentą, o ne siųskite ją daugeliui.
  Jei agentą norite paleisti vėliau pagal tvarkaraštį arba įvykį, o ne iškart iškviesti kitą agentą, žr. **10 pamoka: procedūros** peržiūros versija

Praktinės užduotys
[Pridėkite antrą paslaugą](../lesson-10-routines/README.md) (Nukopijuokite).

---

## ir pateikite

1. **darbuotojų paieškos.** agentą 9001 prievade su atskira agento kortele ir įgūdžiais. Paleiskite abu agentus ir nurodykite klientui iškviesti kiekvieną. `a2a_server.py` Orkestruokite nuotolinius mazgus **Sukurkite nedidelį** arba paprastą maršrutizatorių,
   kurio dalyviai
2. **apima du.** objektus, nurodančius į jūsų dvi paslaugas. Nukreipkite užklausą tinkamam agentui. `HandoffBuilder` (Apsaugokite sistemą) Pridėkite klientui
   ir reikalaukite, kad serveris pateiktų atpažinimo žetoną. `A2AAgent`Kas sugenda, jei žetono trūksta? Kur saugotumėte žetoną gamybinėje aplinkoje?
3. **Perdavimas ar A2A.** Parašykite dvi trumpas pastraipas: kada paliktumėte 2 pamokos perdavimą procese, `auth_interceptor` o kada verta rinktis sudėtingesnį A2A? Pateikite konkretų kiekvieno varianto pavyzdį.
   Ištekliai
4. **Savarankiškai talpinami A2A agentai — „Microsoft Agent Framework“.** Darbo eigos galimybės ir kelių agentų orkestravimas — „Microsoft Agent Framework“
   A2A protokolo specifikacija

---

## A2A Python SDK

- [Prisijungimas prie A2A galinio punkto iš „Foundry Agent Service“](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [„Foundry Agent Service“ apžvalga](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Raginimų agentai „Foundry Agent Service“](https://a2a-protocol.org/)
- [„Microsoft Copilot“ aplinkos naudojimas su raginimų agentais (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [peržiūros versija](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [„Microsoft Copilot“ aplinkos pristatymas ir priglobtų agentų atsparumas](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [„Microsoft Copilot“ aplinka pagrįsti agentai „Copilot Studio“](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Deklaratyviųjų ir pasirinktinio modulio agentų palyginimas „Microsoft 365 Copilot“ („Microsoft Agent Framework“ integracija su „Foundry Agent Service“)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Prisijungimas prie nuotolinių A2A agentų naudojant „Microsoft Agent Framework“](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Ankstesnė](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [6 pamoka — „Microsoft Toolbox“](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ankstesnė](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ankstesnė](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Ankstesnė:** [6 pamoka — „Microsoft Toolbox“](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->