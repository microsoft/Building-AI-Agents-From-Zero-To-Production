# Lezione 7: orchestrazione multi-agente e da agente ad agente (A2A)

Dopo [la Lezione 6](../lesson-6-toolbox/README.md) puoi creare strumenti governati e agenti ospitati.
Ma i sistemi reali raramente usano un **solo** agente. Con la crescita, componi **molti** agenti: alcuni sono di tua
proprietà, altri appartengono ad altri team e altri ancora operano in organizzazioni completamente diverse. Questa lezione tratta di
come collaborano gli agenti **tra loro**.

Hai già incontrato una forma di progettazione multi-agente nella
[Lezione 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): il modello di **passaggio di consegne**
, in cui un agente di triage indirizza le richieste agli specialisti **all'interno di un unico processo**. In questa lezione saliamo
di un livello, fino alla comunicazione **da agente ad agente (A2A)**, il protocollo aperto per agenti che operano come servizi
**connessi in rete** e si chiamano a vicenda attraverso confini di processo, team e organizzazione.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Spiegare la differenza tra **orchestrazione in-process** (i flussi di lavoro con passaggio di consegne/e) la comunicazione
  **da agente ad agente (A2A)** e scegliere quella giusta.
- Descrivere gli elementi costitutivi di A2A: **Agent Card**, **competenze**, **attività**, e **individuazione**.
- **Esporre** un agente Microsoft Agent Framework come servizio A2A con `A2AExecutor`.
- **Usare** un agente remoto come peer connesso in rete con `A2AAgent`.
- Applicare ad A2A le considerazioni di livello aziendale relative a: **sicurezza, identità, governance, osservabilità e costi**.

---

## Prerequisiti

1. Aver completato [la Lezione 2](../lesson-2-agent-development/README.md) (sviluppo e orchestrazione di agenti).
2. Per il **server**, un **progetto Microsoft Foundry** con una `gpt-5-codex` distribuzione e
   **Azure CLI** con autenticazione eseguita tramite `az login`. Il client locale non richiede credenziali Azure.
3. **Python 3.12+** con le dipendenze del corso installate (`python -m pip install -r requirements.txt`
   dalla radice del repository). L' `agent-framework-a2a` **adattatore** è in anteprima; l'esempio usa
   l'SDK Python A2A 1.x con il relativo extra `http-server` e Uvicorn per esporre il servizio HTTP.
4. Imposta `FOUNDRY_PROJECT_ENDPOINT` nella directory principale `.env`. Se la distribuzione del modello di programmazione ha un nome
   personalizzato, imposta `FOUNDRY_CODING_MODEL` con quel nome; il valore predefinito è `gpt-5-codex`.

---

## 1. Due modi per far collaborare gli agenti

Non esiste un unico modello «multi-agente». Scegli quello che corrisponde al tuo **contesto**:

| Modello | Dove operano gli agenti | Come si connettono | Da usare quando |
|---------|------------------|------------------|----------|
| **Passaggio di consegne / Flusso di lavoro** (Lezione 2) | Un processo, una base di codice | Grafo in memoria (`HandoffBuilder`, `WorkflowBuilder`) | Possiedi tutti gli agenti e li distribuisci insieme. |
| **Da agente ad agente (A2A)** (questa lezione) | Servizi separati, cicli di vita separati | Protocollo A2A **aperto** tramite HTTP, con individuazione attraverso le **Agent Card** | Gli agenti appartengono a team diversi/organizzazioni, si dimensionano in modo indipendente o sono realizzati con framework diversi. |

Il passaggio di consegne riguarda **l'instradamento all'interno di un'applicazione**. A2A riguarda la **composizione degli agenti come
servizi indipendenti** : l'equivalente, per gli agenti, del passaggio dalle chiamate di funzione ai microservizi.

L'orchestrazione multi-agente personalizzata e i peer A2A connessi in rete che realizzi qui rientrano nel percorso degli
**agenti ospitati** in Foundry; gli agenti del motore personalizzato **di Microsoft 365 Copilot** supportano anche
scenari da agente ad agente.
L'ambiente Microsoft Copilot **(in anteprima)** in Foundry può delegare a sottoagenti integrati, ma
questo non corrisponde allo stesso modello di agenti A2A connessi in rete e distribuiti in modo indipendente.
Lo strumento A2A gestito di [Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
è un modo distinto per **chiamare** agenti remoti: `a2a` per il protocollo 1.0 è disponibile a livello generale;
`a2a_preview` per il protocollo 0.3 è ancora in anteprima. Qui esegui tu stesso il **server e il client**;
nessuno dei due viene distribuito dall'esempio.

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

> **Possono essere composti.** Un orchestratore che realizzi con `HandoffBuilder` può includere **agenti A2A remoti**
> come partecipanti: l'instradamento in-process verso servizi che possono essere eseguiti ovunque.

---

## 2. Gli elementi costitutivi di A2A

A2A è un **protocollo aperto** (non specifico di Microsoft), quindi un agente A2A può essere usato da Microsoft
Agent Framework, LangGraph, codice personalizzato o lo stack di un'altra azienda. Sono importanti quattro concetti:

- **Agent Card** : un breve documento JSON, pubblicato in
  `/.well-known/agent-card.json`, che dichiara il **nome, la descrizione, l'URL e la versione dell'agente,
  le competenze e le funzionalità**. In questo modo un client **individua** le capacità di un agente remoto.
- **Competenze** : le attività che l'agente dichiara di poter svolgere (`id`, `name`, `description`, `tags`,
  `examples`). I client (e i modelli) le usano per decidere se chiamarlo.
- **Attività** : un servizio può restituire direttamente un messaggio oppure registrare una richiesta come **attività** (inviata →
  in elaborazione → completata/non riuscita). Questo server tiene traccia delle attività in memoria e pubblica il testo trasmesso in streaming dall'agente come
  artefatto **:**: l'output che il client legge dall'attività completata.
- **Individuazione** : dato solo un URL, il client recupera l'Agent Card e sa come chiamare l'agente.

---

## 3. Esposizione di un agente come servizio A2A — `a2a_server.py`

Il lato **di creazione e/di servizio** avvolge l'assistente di programmazione con `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` sono presenti due funzionalità. Per prima cosa, la relativa Agent Card
dichiara `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: il client
scopre sia dove inviare un messaggio, sia come codificarlo. In secondo luogo, il server espone due route:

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

Nota che il codice dell'agente è **invariato** — `A2AExecutor` adatta al protocollo l'agente che già possiedi.
L' `FoundryTextExecutor` esempio conserva un dettaglio del flusso Responses: lo snapshot finale del
testo **sostituisce** i frammenti trasmessi in streaming invece di aggiungere una seconda volta la risposta.
L'Agent Card permette di **individuare l'agente** da qualsiasi client A2A.

---

## 4. Uso di un agente remoto — `a2a_client.py`

Il lato **di utilizzo** si connette a un agente remoto **tramite URL**, ne recupera l'Agent Card e lo chiama
proprio come un agente locale. Vedi [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Qui `url` è riportato l'URL di base del server attendibile. Passando solo `url` a `A2AAgent` si creerebbe
una scheda minima invece di recuperare quella pubblicata.

Questo è il punto centrale di A2A: dal lato del chiamante, un agente remoto si comporta come qualsiasi altro
`agent_framework` agente, quindi puoi inserirlo in un flusso di lavoro o passargli il controllo, anche se viene eseguito
in un processo diverso, su un'altra macchina e appartiene a un altro team.

### Esecuzione completa

Esegui questi comandi dalla **radice del repository**, usando l'ambiente del corso in entrambi i terminali.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Vedrai arrivare la risposta dell'assistente di programmazione tramite il protocollo A2A. Apri
`http://localhost:9000/.well-known/agent-card.json` in un browser per vedere l'Agent Card pubblicata.
Se la porta 9000 è occupata, modifica sia `A2A_PORT` sia `A2A_SERVER_URL` in `.env`. Mantieni `A2A_HOST`
su loopback: la demo è priva di **autenticazione**. Arresta il server con Ctrl+C.

**Senza Azure:** esegui `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Il test A2A
avvia un server su una porta loopback disponibile, individua l'Agent Card e invia una vera richiesta
JSON-RPC tramite `A2AAgent`. Solo l'agente basato sul modello viene sostituito con un agente deterministico.

---

## 5. Considerazioni di livello aziendale

Trasformare gli agenti in servizi connessi in rete comporta le stesse considerazioni di qualsiasi sistema distribuito,
oltre ad alcune specifiche dell'IA:

- **Identità e autenticazione.** I campi dell'Agent Card `security_schemes` e `security_requirements`
  **descrivono**, l'autenticazione, ma non la applicano. Prima della distribuzione, applica l'autenticazione e
  autorizza gli ID delle attività e del contesto di ogni chiamante. I client possono allegare credenziali con un
  `auth_interceptor`; usa HTTPS e URL di agenti attendibili per i peer connessi in rete.
- **Governance.** Combina A2A con [il Toolbox della Lezione 6](../lesson-6-toolbox/README.md): un agente remoto
  può essere pubblicato come **strumento A2A** all'interno di un toolbox governato, così che RBAC, l'iniezione di credenziali
  e i criteri di protezione vengano applicati centralmente.
- **Osservabilità.** Ora una richiesta attraversa confini di processo, quindi propaga le tracce durante la chiamata.
  Abilita [l'osservabilità di Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) su **entrambi** gli elementi:
  l'orchestratore e ciascun agente remoto, così da ottenere una singola traccia end-to-end.
- **Controllo delle versioni.** L'Agent Card include un `version`. Trattala come un'API: le modifiche compatibili per aggiunta sono sicure;
  la modifica incompatibile del contratto di una competenza richiede una nuova versione e un periodo di migrazione per i consumer.
- **Affidabilità.** Gli agenti remoti possono non essere disponibili indipendentemente. Imposta timeout (`A2AAgent(timeout=...)`) e
  gestisci gli errori parziali. `InMemoryTaskStore` perde le attività al riavvio; le repliche di produzione richiedono
  un archivio condiviso e persistente con controlli di titolarità.
- **Costi.** Un agente remoto può effettuare zero, una o più chiamate al modello. La diramazione può moltiplicare il consumo di
  token; è preferibile indirizzare la richiesta a **un** solo agente adatto, invece di trasmetterla a molti.

Per un agente da eseguire in un secondo momento secondo una pianificazione o un evento, anziché chiamare subito un peer, consulta
[Lezione 10: routine](../lesson-10-routines/README.md) (anteprima).

---

## Esercizi pratici

1. **Aggiungi un secondo servizio.** Copia `a2a_server.py` per esporre l'agente **employee-search** sulla porta
   9001, con la propria Agent Card e le proprie competenze. Avvia entrambi i servizi e fai in modo che un client chiami ciascuno di essi.
2. **Orchestra peer remoti.** Crea un piccolo `HandoffBuilder` (router semplice) i cui partecipanti
   includano due `A2AAgent`istanze che puntano ai tuoi due servizi. Instrada una richiesta a quello corretto.
3. **Proteggilo.** Aggiungi un `auth_interceptor` al client e richiedi un bearer token sul server.
   Cosa succede se il token manca? Dove lo conserveresti in produzione?
4. **Passaggio di consegne o A2A.** Scrivi due brevi paragrafi: quando manterresti il passaggio di consegne in-process della
   Lezione 2 e quando è giustificata la complessità aggiuntiva di A2A? Fornisci un esempio concreto per ciascun caso.

---

## Risorse

- [Agenti A2A self-hosted — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Funzionalità dei flussi di lavoro e orchestrazione multi-agente — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifica del protocollo A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Connessione a un endpoint A2A da Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati su prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uso dell'ambiente Microsoft Copilot con agenti basati su prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell'ambiente Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull'ambiente Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronto tra agenti dichiarativi e agenti con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Connessione ad agenti A2A remoti con Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Precedente:** [Lezione 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->