# Lecția 7: Orchestrarea multi-agent și comunicarea agent-la-agent (A2A)

În [Lecția 6](../lesson-6-toolbox/README.md) poți crea instrumente guvernate și agenți găzduiți.
Dar sistemele reale rareori folosesc **un** agent. Pe măsură ce scalezi, compui **mai mulți** agenți — unii pe care îi
deții, unii deținuți de alte echipe, iar alții care rulează în organizații complet diferite. Această lecție este despre
cum lucrează agenții **împreună**.

Ai întâlnit deja o formă de proiectare multi-agent în
[Lecția 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): modelul de **transfer**
, în care un agent de triaj direcționează către specialiști **într-un singur proces**. Această lecție urcă
un nivel — la **comunicarea agent-la-agent (A2A)**, protocolul deschis pentru agenți care rulează ca
**servicii conectate în rețea** și apelează unii la alții peste granițele proceselor, echipelor și organizațiilor.

## Obiective de învățare

La sfârșitul acestei lecții vei putea:

- Explica diferența dintre **orchestrarea în proces** (și fluxurile de lucru cu/transfer) și
  **comunicarea agent-la-agent (A2A)** , precum și să o alegi pe cea potrivită.
- Descrie elementele de bază A2A: **Agent Card**, **competențe**, **sarcini**, și **descoperire**.
- **Expune** un agent Microsoft Agent Framework ca serviciu A2A cu `A2AExecutor`.
- **Folosește** un agent la distanță ca egal conectat în rețea cu `A2AAgent`.
- Aplică cerințele de întreprindere pentru A2A: **securitate, identitate, guvernanță, observabilitate și cost**.

---

## Cerințe preliminare

1. Ai parcurs [Lecția 2](../lesson-2-agent-development/README.md) (dezvoltarea și orchestrarea agenților).
2. Pentru **server**, un **proiect Microsoft Foundry** cu o `gpt-5-codex` implementare și
   **Azure CLI** autentificat cu `az login`. Clientul local nu are nevoie de acreditări Azure.
3. **Python 3.12+** cu dependențele cursului instalate (`python -m pip install -r requirements.txt`
   din rădăcina depozitului). `agent-framework-a2a` **Adaptorul** este în versiune preliminară; exemplul folosește
   SDK-ul Python A2A 1.x cu extra `http-server` și Uvicorn pentru a furniza HTTP.
4. Setează `FOUNDRY_PROJECT_ENDPOINT` în rădăcină `.env`. Dacă implementarea ta de codare are un nume personalizat, setează
   la acel nume; valoarea implicită este `FOUNDRY_CODING_MODEL` valoarea implicită este `gpt-5-codex`.

---

## 1. Două moduri în care agenții lucrează împreună

Nu există un singur model „multi-agent”. Alege-l pe cel care corespunde **graniței**:

| Model | Unde rulează agenții | Cum se conectează | Când se folosește |
|---------|------------------|------------------|----------|
| **Transfer / Flux de lucru** (Lecția 2) | Un proces, o bază de cod | Graf în memorie (`HandoffBuilder`, `WorkflowBuilder`) | Deții toți agenții și îi implementezi împreună. |
| **Comunicare agent-la-agent (A2A)** (această lecție) | Servicii separate, cicluri de viață separate | Protocolul deschis **A2A** prin HTTP, descoperiți prin intermediul **Agent Cards** | Agenții sunt deținuți de echipe diferite/organizațiile scalează independent sau sunt scriși în cadre de lucru diferite. |

Transferul se referă la **direcționarea în interiorul unei aplicații**. A2A se referă la **compunerea agenților ca
servicii independente** — echivalentul pentru agenți al trecerii de la apeluri de funcții la microservicii.

Orchestrarea personalizată multi-agent și agenții A2A conectați în rețea pe care îi creezi aici se încadrează în
**calea agenților găzduiți** din Foundry; Microsoft 365 Copilot **agenții cu motor personalizat** acceptă, de asemenea,
scenarii agent-la-agent.
Mediul Microsoft Copilot **(în versiune preliminară)** din Foundry poate delega către subagenți încorporați, dar
aceasta nu este aceeași limită ca în cazul agenților A2A conectați în rețea și implementați independent.
Instrumentul A2A gestionat [din Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
este o modalitate separată de a **apela** agenți la distanță: `a2a` pentru protocolul 1.0 este disponibilă în general;
`a2a_preview` pentru protocolul 0.3 rămâne în versiune preliminară. Aici rulezi **singur serverul și clientul**;
niciunul nu este implementat de exemplu.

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

> **Ei se compun.** Un orchestrator pe care îl creezi cu `HandoffBuilder` poate avea **agenți A2A la distanță**
> ca participanți — direcționând în proces către servicii care pot rula oriunde.

---

## 2. Elementele de bază A2A

A2A este un **protocol deschis** (care nu este specific Microsoft), așadar un agent A2A poate fi folosit de Microsoft
Agent Framework, LangGraph, cod personalizat sau stiva altei companii. Contează patru concepte:

- **Agent Card** — un mic document JSON, publicat la
  `/.well-known/agent-card.json`, care prezintă **numele, descrierea, adresa URL, versiunea,
  competențele și capabilitățile agentului**. Așa **descoperă clientul** ce poate face un agent la distanță.
- **Competențe** — lucrurile declarate pe care le poate face agentul (`id`, `name`, `description`, `tags`,
  `examples`). Clienții (și modelele) le folosesc pentru a decide dacă să îl apeleze.
- **Sarcini** — un serviciu poate returna direct un mesaj sau poate urmări o solicitare ca **sarcină** (trimisă →
  în curs → finalizată/eșuată). Acest server urmărește sarcinile în memorie și publică textul transmis în flux de agent ca
  un artefact **—**: rezultatul pe care clientul îl citește din sarcina finalizată.
- **Descoperire** — un client căruia i se furnizează doar o adresă URL preia Agent Card și află cum să apeleze agentul.

---

## 3. Expune un agent ca serviciu A2A — `a2a_server.py`

Partea **de creare și/furnizare** încapsulează asistentul de codare cu `A2AExecutor`. În
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` face două lucruri. Mai întâi, Agent Card-ul său
declară `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: clientul
află atât unde să trimită un mesaj, cât și cum să îl codifice. În al doilea rând, serverul montează două rute:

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

Observă că codul agentului este **neschimbat** — `A2AExecutor` adaptează agentul existent la protocol.
Implementarea exemplului `FoundryTextExecutor` păstrează un detaliu al fluxului Responses:
instantaneul final al textului **înlocuiește** fragmentele transmise în flux, în loc să adauge răspunsul încă o dată.
Agent Card-ul îl face **descoperibil** pentru orice client A2A.

---

## 4. Folosește un agent la distanță — `a2a_client.py`

Partea de **utilizare** se conectează la un agent la distanță **prin URL**, preia Agent Card-ul și îl apelează
exact ca pe un agent local. Vezi [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Aici `url` este adresa URL de bază a serverului de încredere. Dacă transmiți doar `url` către `A2AAgent` s-ar construi
un card minimal în loc să fie preluat cel publicat.

Acesta este întregul scop al A2A: din perspectiva celui care îl apelează, un agent la distanță se comportă ca orice alt
`agent_framework` agent, așa că îl poți introduce într-un flux de lucru sau îi poți transfera sarcina — chiar dacă rulează
într-un proces diferit, pe o mașină diferită și este deținut de o altă echipă.

### Rulează totul de la un capăt la altul

Rulează aceste comenzi din **rădăcina depozitului**, folosind mediul cursului în ambele terminale.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Vei vedea răspunsul asistentului de codare sosind prin protocolul A2A. Deschide
`http://localhost:9000/.well-known/agent-card.json` într-un browser pentru a vedea Agent Card-ul publicat.
Dacă portul 9000 este ocupat, schimbă atât `A2A_PORT` cât și `A2A_SERVER_URL` în `.env`. Păstrează `A2A_HOST`
pe interfața loopback: demonstrația nu are **autentificare**. Oprește serverul cu Ctrl+C.

**Fără Azure:** rulează `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Testul A2A
pornește un server pe un port loopback disponibil, descoperă Agent Card-ul și trimite o solicitare
JSON-RPC reală prin `A2AAgent`. Un agent determinist înlocuiește doar agentul bazat pe model.

---

## 5. Cerințe de întreprindere

Transformarea agenților în servicii conectate în rețea introduce aceleași preocupări ca orice sistem distribuit —
plus câteva specifice inteligenței artificiale:

- **Identitate și autentificare.** Câmpurile Agent Card `security_schemes` și `security_requirements`
  **descriu**, dar nu impun autentificarea. Înainte de implementare, impune autentificarea și
  autorizează ID-urile sarcinilor și ale contextelor fiecărui apelant. Clienții pot atașa acreditări folosind un
  `auth_interceptor`; folosește HTTPS și adrese URL de încredere pentru agenții conectați în rețea.
- **Guvernanță.** Combină A2A cu [Toolbox-ul din Lecția 6](../lesson-6-toolbox/README.md): un agent la distanță
  poate fi publicat ca **instrument A2A** într-un toolbox guvernat, astfel încât RBAC, injectarea acreditărilor,
  și politicile de protecție să se aplice centralizat.
- **Observabilitate.** O solicitare traversează acum granițele proceselor, așadar propagă urmărirea de-a lungul apelului.
  Activează [Observabilitatea Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) pe **ambele** —
  orchestrator și fiecare agent la distanță — ca să obții o singură urmărire de la un capăt la altul.
- **Versiuni.** Agent Card-ul are o `version`. Trateaz-o ca pe o API: modificările aditive sunt sigure;
  modificarea incompatibilă a contractului unei competențe necesită o versiune nouă și o perioadă de migrare pentru consumatori.
- **Fiabilitate.** Agenții la distanță pot eșua independent. Setează perioade de expirare (`A2AAgent(timeout=...)`) și
  gestionează eșecurile parțiale. `InMemoryTaskStore` pierde sarcinile la repornire; replicile de producție au nevoie de
  un depozit comun și durabil, cu verificări ale proprietății.
- **Cost.** Un agent la distanță poate face zero, unul sau mai multe apeluri către model. Distribuirea solicitării poate multiplica
  cheltuielile; preferă direcționarea către **un** agent potrivit în loc să difuzezi către mulți.

Pentru un agent care ar trebui să ruleze mai târziu, conform unui program sau eveniment, în loc să apeleze imediat un alt agent, consultă
[Lecția 10: rutine](../lesson-10-routines/README.md) (în versiune preliminară).

---

## Exerciții practice

1. **Adaugă un al doilea serviciu.** Copiază `a2a_server.py` pentru a expune agentul **employee-search** pe portul
   9001, cu propriul Agent Card și propriile competențe. Rulează-le pe amândouă și apelează-le pe fiecare de la un client.
2. **Orchestrează agenți la distanță.** Construiește un `HandoffBuilder` (router simplu) ai cărui participanți
   includ două `A2AAgent`s care indică spre cele două servicii. Direcționează o solicitare către agentul potrivit.
3. **Securizează-l.** Adaugă un `auth_interceptor` la client și solicită un token bearer pe server.
   Ce se întâmplă dacă tokenul lipsește? Unde ai stoca tokenul în producție?
4. **Transfer sau A2A.** Scrie două paragrafe scurte: când ai păstra transferul în proces din
   Lecția 2 și când se justifică complexitatea suplimentară a A2A? Oferă câte un exemplu concret.

---

## Resurse

- [Agenți A2A găzduiți local — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Capabilitățile fluxurilor de lucru și orchestrarea multi-agent — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specificația protocolului A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Conectarea la un punct final A2A din Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Prezentare generală a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenți prompt în Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Folosește mediul Microsoft Copilot cu agenți prompt (în versiune preliminară)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunțul Microsoft Copilot harness și reziliența agenților găzduiți](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenți bazați pe Microsoft Copilot harness în Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compararea agenților declarativi cu cei cu motor personalizat pentru Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrarea Microsoft Agent Framework cu Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Conectarea la agenți A2A la distanță cu Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Anterior:** [Lecția 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->