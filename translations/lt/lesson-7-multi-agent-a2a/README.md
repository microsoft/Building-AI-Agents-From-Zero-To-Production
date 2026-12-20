# 7 pamoka: kelių agentų orkestravimas ir agentų tarpusavio sąveika (A2A)

Autorius [6 pamokoje](../lesson-6-toolbox/README.md) galite kurti valdomus įrankius ir priglobtus agentus.
Tačiau realiose sistemose retai naudojamas **vienas** agentas. Didėjant mastui, kuriate sistemas iš **daugelio** agentų — vieni iš jų
priklauso jums, kiti – kitoms komandoms, dar kiti veikia visai kitose organizacijose. Šioje pamokoje aptariama,
kaip agentai veikia **kartu**.

Vieną kelių agentų projektavimo būdą jau matėte
[2 pamokos `agent-orchestration.py`](../lesson-2-agent-development/README.md): **perdavimo**
šabloną, pagal kurį pirminio rūšiavimo agentas nukreipia užklausas specialistams **viename procese**. Šioje pamokoje žengiame
vienu lygmeniu aukščiau — prie **agentų tarpusavio sąveikos (A2A)**, atvirojo protokolo, skirto agentams, veikiantiems kaip nepriklausomos
**tinklo paslaugos** ir bendraujantiems vieniems su kitais per procesų, komandų ir organizacijų ribas.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, kuo skiriasi **orkestravimas procese** (perdavimo/darbo eigos) ir
  **agentų tarpusavio sąveika (A2A)** bei pasirinkti tinkamą būdą.
- Apibūdinti A2A pagrindinius elementus: **agento kortelę**, **įgūdžius**, **užduotis**, ir **aptikimą**.
- **Atverti** Microsoft Agent Framework agentą kaip A2A paslaugą naudojant `A2AExecutor`.
- **Naudoti** nuotolinį agentą kaip tinklo lygiavertį mazgą naudojant `A2AAgent`.
- Taikyti A2A įmonėms aktualius aspektus: **saugą, tapatybę, valdymą, stebimumą ir sąnaudas**.

---

## Būtinosios sąlygos

1. Baigta [2 pamoka](../lesson-2-agent-development/README.md) (agentų kūrimas ir orkestravimas).
2. Serveriui **serverio**, Microsoft Foundry **projekto su** diegimu, taip pat `gpt-5-codex` Azure CLI
   **autentifikuota naudojant** . Vietiniam klientui nereikia Azure kredencialų. `az login`Python 3.12
3. **su įdiegtomis kurso priklausomybėmis+** iš saugyklos šakninio katalogo (`python -m pip install -r requirements.txt`
   .)Adapteris `agent-framework-a2a` **yra išankstinės versijos; pavyzdyje naudojamas** A2A Python SDK 1.x su jo
   papildiniu ir Uvicorn, skirtu HTTP užklausoms aptarnauti. `http-server` Nustatykite
4. šakniniame kataloge `FOUNDRY_PROJECT_ENDPOINT` . Jei jūsų kodavimo diegimas turi pasirinktinį `.env`pavadinimą, nustatykite
   į tą pavadinimą; numatytoji reikšmė yra `FOUNDRY_CODING_MODEL` 1. Du būdai, kaip agentai veikia kartu `gpt-5-codex`.

---

## Nėra vieno universalaus kelių agentų šablono. Pasirinkite tą, kuris atitinka jūsų

ribas **Šablonas**:

| Kur veikia agentai | Kaip jie sujungiami | Kada naudoti | Perdavimas |
|---------|------------------|------------------|----------|
| **Darbo eiga / 2 pamoka** (Vienas procesas, viena kodų bazė) | Atmintyje laikomas grafas | Jūs valdote visus agentus ir diegiate juos kartu. (`HandoffBuilder`, `WorkflowBuilder`) | Agentų tarpusavio sąveika |
| **A2A (ši pamoka)** (Atskiros paslaugos, atskiri gyvavimo ciklai) | Atvirasis | A2A protokolas **per HTTP, aptinkamas naudojant** agento korteles **Agentai priklauso skirtingoms komandoms** | ir organizacijoms, plečiami nepriklausomai arba sukurti naudojant skirtingas sistemas./Perdavimas – tai |

maršrutizavimas programoje **A2A – tai**. agentų komponavimas kaip **nepriklausomų paslaugų
— agentams pritaikytas perėjimo nuo funkcijų iškvietimų prie mikropaslaugų atitikmuo.** Čia kuriamas pasirinktinis kelių agentų orkestravimas ir A2A lygiaverčiai tinklo mazgai dera su Foundry

priglobto agento
**keliu; Microsoft 365 Copilot** pasirinktinio variklio agentai **taip pat palaiko** agentų tarpusavio sąveikos scenarijus.
Microsoft Copilot aplinka
peržiūros **(versijoje)** Foundry gali deleguoti užduotis įtaisytiesiems pavaldiesiems agentams, tačiau
tai nėra ta pati riba kaip nepriklausomai diegiami tinklo A2A lygiaverčiai mazgai.
Foundry [valdoma A2A priemonė](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
yra atskiras būdas **iškviesti** nuotolinius agentus: `a2a` protokolo 1.0 versija yra visuotinai prieinama;
`a2a_preview` protokolo 0.3 versija tebėra peržiūros stadijos. Čia serverį ir klientą paleidžiate **patys**;
pavyzdyje nė vienas jų nediegiamas.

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

> **Jie gali būti komponuojami.** Jūsų sukurtas orkestratorius, naudojantis `HandoffBuilder` gali turėti **nuotolinius A2A agentus**
> kaip dalyvius — maršrutizavimas procese nukreipiamas į paslaugas, kurios pačios gali veikti bet kur.

---

## 2. A2A pagrindiniai elementai

A2A yra **atvirasis protokolas** (nepriklausantis vien Microsoft), todėl A2A agentą gali naudoti Microsoft
Agent Framework, LangGraph, pasirinktinis kodas ar kitos įmonės sistema. Svarbios keturios sąvokos:

- **Agento kortelė** — nedidelis JSON dokumentas, skelbiamas adresu
  `/.well-known/agent-card.json`, kuriame pateikiami agento **pavadinimas, aprašas, URL, versija,
  įgūdžiai ir galimybės**. Taip klientas **sužino** ką gali atlikti nuotolinis agentas.
- **Įgūdžiai** — deklaruojami veiksmai, kuriuos gali atlikti agentas (`id`, `name`, `description`, `tags`,
  `examples`). Klientai (ir modeliai) remdamiesi jais nusprendžia, ar iškviesti agentą.
- **Užduotys** — paslauga gali iškart grąžinti pranešimą arba sekti užklausą kaip **užduotį** (pateiktą →
  vykdomą → užbaigtą/nesėkmingą). Šis serveris užduotis seka atmintyje ir agento
  srautu perduodamą tekstą paskelbia kaip **artefaktą**: užbaigtos užduoties išvestį, kurią nuskaito klientas.
- **Aptikimas** — klientui užtenka URL, kad jis gautų agento kortelę ir sužinotų, kaip iškviesti agentą.

---

## 3. Agento pateikimas kaip A2A paslaugos — `a2a_server.py`

Pateikimo **kūrimo/pusė apgaubia kodavimo asistentą naudodama** . `A2AExecutor`Agentas
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` atlieka du dalykus. Pirma, jo agento kortelė
deklaruoja `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klientas
sužino ir kur siųsti pranešimą, ir kaip jį užkoduoti. Antra, serveryje įdiegiami du maršrutai:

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

Atkreipkite dėmesį, kad agento kodas **nepakeistas** — `A2AExecutor` pritaiko jūsų esamą agentą protokolui.
Pavyzdys `FoundryTextExecutor` išsaugo vieną Responses srauto detalę: galutinė
teksto kopija **pakeičia** srautu perduotus fragmentus, užuot atsakymą pridėjusi antrą kartą.
Agento kortelė leidžia jį **aptikti** bet kuriam A2A klientui.

---

## 4. Nuotolinio agento naudojimas — `a2a_client.py`

Naudojimo **naudojimo** pusė prisijungia prie nuotolinio agento **pagal URL**, , gauna jo agento kortelę ir iškviečia jį
lygiai taip pat kaip vietinį agentą. Žr. [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Čia `url` nurodomas patikimo serverio bazinis URL. Nurodžius tik `url` parametrą `A2AAgent` būtų sukurta
minimali kortelė, o ne gauta paskelbtoji.

Tokia ir yra A2A esmė: iškviečiančiojo požiūriu nuotolinis agentas veikia kaip bet kuris kitas
`agent_framework` agentas, todėl galite įtraukti jį į darbo eigą arba perduoti jam užduotį — nors jis veikia
kitame procese ir kitame kompiuteryje, o jį valdo kita komanda.

### Paleiskite nuo pradžios iki pabaigos

Šias komandas vykdykite iš **saugyklos šakninio katalogo**, abiejuose terminaluose naudodami kurso aplinką.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Pamatysite, kaip kodavimo asistento atsakymas perduodamas A2A protokolu. Atidarykite
`http://localhost:9000/.well-known/agent-card.json` naršyklėje, kad pamatytumėte paskelbtą agento kortelę.
Jei 9000 prievadas užimtas, pakeiskite ir `A2A_PORT` ir `A2A_SERVER_URL` parametrus faile `.env`. Palikite `A2A_HOST`
pririštą prie ciklinio adreso: demonstracinėje versijoje **nėra autentifikavimo**. Sustabdykite serverį paspausdami Ctrl+C.

**Be Azure:** vykdykite `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
testas paleidžia serverį prieinamame ciklinio adreso prievade, aptinka agento kortelę ir išsiunčia tikrą
JSON-RPC užklausą per `A2AAgent`. Tik modeliu paremtas agentas pakeičiamas deterministiniu agentu.

---

## 5. Įmonėms aktualūs aspektai

Pavertus agentus tinklo paslaugomis, kyla tie patys rūpesčiai kaip ir bet kurioje paskirstytoje sistemoje —
taip pat keletas specifinių dirbtinio intelekto aspektų:

- **Tapatybė ir autentifikavimas.** Agento kortelės laukai `security_schemes` ir `security_requirements`
  **aprašo**, autentifikavimą, bet jo neužtikrina. Prieš diegdami užtikrinkite autentifikavimą ir
  įgaliokite kiekvieną skambinantįjį vykdyti užduotį bei naudoti konteksto ID. Klientai gali pridėti kredencialus naudodami
  `auth_interceptor`; tinklo lygiaverčiams mazgams naudokite HTTPS ir patikimus agentų URL.
- **Valdymas.** Derinkite A2A su [6 pamokos įrankių dėže](../lesson-6-toolbox/README.md): nuotolinį
  agentą galima paskelbti kaip **A2A įrankį** valdomoje įrankių dėžėje, kad RBAC, kredencialų įterpimas
  ir apsaugos strategijos būtų taikomos centralizuotai.
- **Stebimumas.** Užklausa dabar kerta procesų ribas, todėl perduokite sekimo duomenis per visą iškvietimo grandinę.
  Įjunkite [Foundry stebimumą / OpenTelemetry](../lesson-3-agent-evals/README.md) naudodami **ir** orkestratoriui, ir
  kiekvienam nuotoliniam agentui, kad gautumėte vieną vientisą seką nuo pradžios iki pabaigos.
- **Versijavimas.** Agento kortelėje yra `version`laukas. Laikykite ją API: papildomi pakeitimai yra saugūs;
  pakeitus įgūdžio sutartį, reikia naujos versijos ir migravimo laikotarpio vartotojams.
- **Patikimumas.** Nuotoliniai agentai gali sugesti nepriklausomai vienas nuo kito. Nustatykite skirtąsias laiko trukmes (`A2AAgent(timeout=...)`) ir
  tvarkykite dalinius gedimus. `InMemoryTaskStore` Paleidus iš naujo, prarandamos užduotys; gamybinėms kopijoms reikia
  bendros patvarios saugyklos su nuosavybės patikromis.
- **Sąnaudos.** Nuotolinis agentas gali atlikti nulį, vieną ar kelis modelio iškvietimus. Lygiagretus iškvietimas gali padauginti žetonų
  sąnaudas; verčiau nukreipkite užklausą tinkamam **vienam** agentui, o ne siųskite ją daugeliui.

Jei agentas turėtų veikti vėliau pagal tvarkaraštį ar įvykį, o ne iškart iškviesti kitą agentą, žr.
[10 pamoką: procedūros](../lesson-10-routines/README.md) (peržiūros).

---

## Praktinės užduotys

1. **Pridėkite antrą paslaugą.** Nukopijuokite `a2a_server.py` ir pateikite **darbuotojų paieškos** agentą 9001 prievade su atskira agento kortele ir įgūdžiais. Paleiskite abu agentus ir nurodykite klientui iškviesti kiekvieną iš jų.
   Nuotolinių lygiaverčių mazgų orkestravimas
2. **Sukurkite nedidelį.** arba paprastą maršrutizatorių `HandoffBuilder` (, kurio dalyviai) apima du
   objektus, nurodančius į jūsų dvi paslaugas. Nukreipkite užklausą tinkamam agentui. `A2AAgent`Apsaugokite sistemą
3. **Pridėkite.** klientui ir reikalaukite, kad serveris pateiktų prieigos raktą. `auth_interceptor` Kas neveikia, jei rakto trūksta? Kur saugotumėte jį gamybinėje aplinkoje?
   Perdavimas ar A2A
4. **Parašykite dvi trumpas pastraipas: kada naudotumėte 2 pamokos perdavimą.** procese, o kada pateisinamas papildomas A2A sudėtingumas? Pateikite konkretų kiekvieno atvejo pavyzdį.
   Ištekliai

---

## Savarankiškai priglobti A2A agentai — Microsoft Agent Framework

- [Darbo eigos galimybės ir kelių agentų orkestravimas — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [A2A protokolo specifikacija](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A Python SDK](https://a2a-protocol.org/)
- [Prisijungimas prie A2A galinio punkto iš Foundry Agent Service (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Raginimų agentai Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Microsoft Copilot aplinkos naudojimas su raginimų agentais](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [peržiūra (Microsoft Copilot aplinkos pranešimas ir priglobtų agentų atsparumas)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot aplinkos teikiami agentai Copilot Studio](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Deklaratyviųjų ir pasirinktinio variklio agentų palyginimas Microsoft 365 Copilot](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft Agent Framework integracija su Foundry Agent Service](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Prisijungimas prie nuotolinių A2A agentų naudojant Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ankstesnė](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**6 pamoka — Microsoft įrankių dėžė:** [6 pamoka — Microsoft įrankių dėžė](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->