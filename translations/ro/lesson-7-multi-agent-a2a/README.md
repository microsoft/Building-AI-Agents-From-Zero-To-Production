# Lecția 7&#58; Orchestrarea multi&#45;agent și Agent&#45;la&#45;Agent (A2A)

După [Lecția 6](../lesson-6-toolbox/README.md) puteți crea instrumente guvernate și agenți găzduiți&#46;
Dar sistemele reale rareori folosesc **un** singur agent&#46; Pe măsură ce vă extindeți, combinați **mai mulți** agenți — unii pe care îi
dețineți, alții deținuți de alte echipe, iar alții care rulează în întregime în alte organizații&#46; Această lecție este despre
cum lucrează agenții **împreună**.

Ați întâlnit deja o formă de proiectare multi&#45;agent în
[Lecția 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md)&#58; modelul de **transfer**
, în care un agent de triaj direcționează solicitările către specialiști **în cadrul unui singur proces**. Această lecție urcă
un nivel — la **Agent&#45;la&#45;Agent (A2A)**, protocolul deschis pentru agenții care rulează ca servicii independente
**conectate în rețea** și se apelează reciproc peste limitele proceselor, echipelor și organizațiilor&#46;

## Obiective de învățare

La sfârșitul acestei lecții, veți putea să&#58;

- Explicați diferența dintre **orchestrarea în proces** (fluxurile de lucru/de transfer) și
  **comunicarea (Agent&#45;la&#45;Agent)** A2A și să alegeți varianta potrivită&#46;
- Descrieți elementele de bază A2A&#58; **Cardul agentului**, **competențe**, **sarcini**, și **descoperire**.
- **Expuneți** un agent Microsoft Agent Framework ca serviciu A2A folosind `A2AExecutor`.
- **Consumați** un agent la distanță ca egal conectat în rețea folosind `A2AAgent`.
- Aplicați aspectele enterprise pentru A2A&#58; **securitate, identitate, guvernanță, observabilitate și costuri**.

---

## Cerințe preliminare

1. Ați parcurs [Lecția 2](../lesson-2-agent-development/README.md) (dezvoltarea și orchestrarea agenților).
2. Pentru **server**, un proiect **Microsoft Foundry** cu o `gpt-5-codex` implementare și
   **Azure CLI** autentificat cu `az login`&#46; Clientul local nu are nevoie de acreditări Azure&#46;
3. **Python 3.12+** cu dependențele cursului instalate (`python -m pip install -r requirements.txt`
   din rădăcina depozitului)&#46; Adaptorul `agent-framework-a2a` **este** în versiune preliminară; exemplul folosește
   SDK&#45;ul Python A2A 1&#46;x cu suplimentul `http-server` și Uvicorn pentru a furniza serviciul HTTP&#46;
4. Setați `FOUNDRY_PROJECT_ENDPOINT` în rădăcină `.env`&#46; Dacă implementarea de cod are un
   nume `FOUNDRY_CODING_MODEL` personalizat, setați `gpt-5-codex`.

---

## la acel nume; valoarea implicită este

1&#46; Două moduri în care agenții lucrează împreună **Nu există un singur model „multi&#45;agent”&#46; Alegeți&#45;l pe cel potrivit pentru**:

| limita | Model | Unde rulează agenții | Cum se conectează |
|---------|------------------|------------------|----------|
| **Folosiți când / Transfer** (Flux de lucru) | Lecția 2 | Un singur proces, o singură bază de cod (`HandoffBuilder`, `WorkflowBuilder`) | Graf în memorie |
| **Dețineți toți agenții și îi implementați împreună&#46; (Agent&#45;la&#45;Agent)** (A2A) | această lecție | Servicii separate, cicluri de viață separate **Deschis** protocolul A2A **peste HTTP, descoperit prin** | Cardurile agenților/Agenții sunt deținuți de echipe diferite |

organizațiile se extind independent sau sunt scrise folosind cadre de lucru diferite&#46; **Transferul se referă la**. direcționarea în interiorul unei aplicații **A2A se referă la
combinarea agenților ca** servicii independente

— echivalentul agenților pentru trecerea de la apeluri de funcții la microservicii&#46;
**Orchestrarea multi&#45;agent personalizată și agenții A2A conectați în rețea pe care îi creați aici se încadrează în** fluxul **de agenți găzduiți din Foundry; agenții de motor personalizat din Microsoft 365 Copilot** acceptă, de asemenea,
scenarii agent&#45;la&#45;agent&#46;
Componenta Microsoft Copilot **(în previzualizare)** din Foundry poate delega către subagenți încorporați, dar
aceasta nu reprezintă aceeași limită ca agenții A2A independenți, implementați separat și conectați în rețea&#46;
Instrumentul A2A gestionat de Foundry [instrumentul A2A gestionat](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
este o modalitate separată de a **apela** agenți la distanță&#58; `a2a` pentru protocolul
`a2a_preview` 1&#46;0 este disponibilă în general; **pentru protocolul 0&#46;3 rămâne în previzualizare&#46; Aici rulați chiar voi**;
serverul și clientul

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

> **niciunul nu este implementat de exemplu&#46;.** Se combină `HandoffBuilder` Un orchestrator pe care îl creați folosind **poate avea**
> agenți A2A la distanță

---

## ca participanți — direcționare în proces către servicii care pot rula oriunde&#46;

2&#46; Elementele de bază A2A **A2A este un** (protocol deschis)care nu este specific Microsoft
, așa că un agent A2A poate fi utilizat de Microsoft Agent Framework, LangGraph, cod personalizat sau stiva altei companii&#46; Contează patru concepte&#58;

- **Cardul agentului** — un mic document JSON, publicat la
  `/.well-known/agent-card.json`, care anunță **numele, descrierea, URL&#45;ul, versiunea,
  competențele și capacitățile agentului**. Așa **descoperă** un client ce poate face un agent la distanță&#46;
- **Competențe** — lucrurile declarate pe care le poate face agentul (`id`, `name`, `description`, `tags`,
  `examples`)&#46; Clienții (și modelele) le folosesc pentru a decide dacă să&#45;l apeleze&#46;
- **Sarcini** — un serviciu poate returna direct un mesaj sau poate urmări o solicitare ca **sarcină** (trimisă →
  în curs → finalizată/eșuată)&#46; Acest server urmărește sarcinile în memorie și publică textul transmis în flux de agent sub formă de
  artefact **un**: artefact
- **ieșirea pe care clientul o citește din sarcina finalizată&#46;** Descoperire

---

## — un client care primește doar un URL preia Cardul agentului și află cum să apeleze agentul&#46; `a2a_server.py`

3&#46; Expuneți un agent ca serviciu A2A — **Partea/de construire** și furnizare a serviciului învelește asistentul de programare cu `A2AExecutor`&#46; În
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` se fac două lucruri&#46; Mai întâi, Cardul agentului
declară `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`&#58; clientul
află atât unde să trimită un mesaj, cât și cum să&#45;l codifice&#46; În al doilea rând, serverul montează două rute&#58;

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

Observați că acel cod al agentului este **neschimbat** — `A2AExecutor` adaptează agentul existent la protocol&#46;
Metoda din exemplu `FoundryTextExecutor` păstrează un detaliu al fluxului Responses&#58; instantaneul final al
textului **înlocuiește** fragmentele transmise în flux, în loc să adauge răspunsul încă o dată&#46;
Cardul agentului îl face **descoperibil** pentru orice client A2A&#46;

---

## 4&#46; Consumați un agent la distanță — `a2a_client.py`

Partea **de consum** se conectează la un agent la distanță **folosind URL&#45;ul**, preia Cardul agentului și îl apelează
exact ca pe un agent local&#46; Consultați [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Aici `url` se află URL&#45;ul de bază al serverului de încredere&#46; Dacă se transmite doar `url` către `A2AAgent` , s&#45;ar construi
un card minimal în loc să se preia cel publicat&#46;

Acesta este întregul scop al A2A&#58; din perspectiva apelantului, un agent la distanță se comportă ca orice alt
`agent_framework` agent, așa că îl puteți integra într&#45;un flux de lucru sau îi puteți transfera o sarcină — chiar dacă rulează
într&#45;un alt proces, pe o altă mașină și este deținut de o altă echipă&#46;

### Rulați exemplul cap&#45;coadă

Rulați aceste comenzi din **rădăcina depozitului**, folosind mediul cursului în ambele terminale&#46;

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Veți vedea răspunsul asistentului de programare sosind prin protocolul A2A&#46; Deschideți
`http://localhost:9000/.well-known/agent-card.json` într&#45;un browser pentru a vedea Cardul agentului publicat&#46;
Dacă portul 9000 este ocupat, modificați atât `A2A_PORT` cât și `A2A_SERVER_URL` în `.env`&#46; Păstrați `A2A_HOST`
pe loopback&#58; demonstrația nu are **autentificare**. &#46; Opriți serverul cu Ctrl&#43;C&#46;

**Fără Azure:** rulați `python -m unittest discover -s tests -p test_toolbox_a2a.py`&#46; Testul A2A
pornește un server pe un port loopback disponibil, descoperă Cardul agentului și trimite o solicitare reală
JSON&#45;RPC prin `A2AAgent`&#46; Un agent determinist înlocuiește doar agentul bazat pe model&#46;

---

## 5&#46; Aspecte enterprise

Transformarea agenților în servicii conectate în rețea introduce aceleași preocupări ca orice sistem distribuit —
plus câteva specifice IA&#58;

- **Identitate și autentificare.** Câmpurile din Cardul agentului `security_schemes` și `security_requirements`
  **descriu**, , dar nu impun autentificarea&#46; Înainte de implementare, impuneți autentificarea și
  autorizați sarcina și ID&#45;urile contextului fiecărui apelant&#46; Clienții pot atașa acreditări folosind un
  `auth_interceptor`; folosiți HTTPS și URL&#45;uri de agent de încredere pentru participanții conectați în rețea&#46;
- **Guvernanță.** Combinați A2A cu [Toolbox din Lecția 6](../lesson-6-toolbox/README.md)&#58; un agent la distanță
  poate fi publicat ca **instrument A2A** într&#45;un toolbox guvernat, astfel încât RBAC, injectarea acreditărilor
  și politicile de protecție să se aplice centralizat&#46;
- **Observabilitate.** O solicitare traversează acum limitele proceselor, așadar propagați urmărirea pe tot parcursul apelului&#46;
  Activați [Observabilitatea Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) pentru **atât** orchestrator, cât și pentru fiecare agent la distanță, astfel încât să obțineți o singură urmărire cap&#45;coadă&#46;
  și fiecare agent la distanță pentru a obține o singură urmărire cap&#45;coadă&#46;
- **Gestionarea versiunilor.** Cardul agentului are un câmp `version`&#46; Tratați&#45;l ca pe o API&#58; modificările aditive sunt sigure;
  încălcarea contractului unei competențe necesită o versiune nouă și o perioadă de migrare pentru consumatori&#46;
- **Fiabilitate.** Agenții la distanță pot eșua independent&#46; Setați limite de timp (`A2AAgent(timeout=...)`) și
  gestionați eșecurile parțiale&#46; `InMemoryTaskStore` La repornire, se pierd sarcinile; replicile de producție au nevoie de
  un depozit comun și persistent, cu verificări ale proprietății&#46;
- **Cost.** Un agent la distanță poate efectua zero, unul sau mai multe apeluri către model&#46; Distribuirea solicitărilor poate multiplica
  cheltuielile cu tokenurile; preferați direcționarea către **un** agent potrivit în locul difuzării către mai mulți&#46;

Pentru un agent care ar trebui să ruleze ulterior, la un program sau la apariția unui eveniment, în loc să apeleze imediat un agent egal, consultați
[Lecția 10&#58; rutine](../lesson-10-routines/README.md) (previzualizare).

---

## Exerciții practice

1. **Adăugați un al doilea serviciu.** Copiați `a2a_server.py` pentru a expune agentul **employee-search** pe portul
   9001, cu propriul Card al agentului și propriile competențe&#46; Rulați&#45;le pe amândouă și apelați&#45;le pe fiecare de la un client&#46;
2. **Orchestrați agenți la distanță.** Construiți un mic `HandoffBuilder` (sau un router simplu) ai cărui participanți
   includ două `A2AAgent`s care indică spre cele două servicii&#46; Direcționați o interogare către agentul potrivit&#46;
3. **Securizați&#45;l.** Adăugați un `auth_interceptor` la client și solicitați un token bearer pe server&#46;
   Ce se întâmplă dacă lipsește tokenul? Unde ați stoca tokenul în producție?
4. **Transfer sau A2A.** Scrieți două paragrafe scurte&#58; când ați păstra transferul în proces din
   Lecția 2 și când se justifică complexitatea suplimentară a A2A? Dați câte un exemplu concret&#46;

---

## Resurse

- [Găzduiți autonom agenți A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Capacitățile fluxurilor de lucru și orchestrarea multi&#45;agent — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specificația protocolului A2A](https://a2a-protocol.org/)
- [SDK&#45;ul Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Conectarea la un punct final A2A din Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Prezentare generală Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți Prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Utilizarea componentei Microsoft Copilot cu agenți Prompt (previzualizare)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul componentei Microsoft Copilot și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe componenta Microsoft Copilot în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparați agenții declarativi și agenții cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Conectarea la agenți A2A la distanță cu Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Anterior:** [Lecția 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->