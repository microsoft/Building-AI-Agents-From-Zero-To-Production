# Lezione 7: orchestrazione multi-agente e comunicazione da agente ad agente (A2A)

Con [Lezione 6](../lesson-6-toolbox/README.md) puoi creare strumenti governati e agenti ospitati.
Ma i sistemi reali raramente usano un **solo** agente. Man mano che aumenti la scala, componi **molti** agenti: alcuni di tua proprietà,
altri di altri team e altri ancora in esecuzione in organizzazioni completamente diverse. Questa lezione spiega
come gli agenti lavorano **insieme**.

Hai già incontrato una forma di progettazione multi-agente in
[Lezione 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): il modello di **passaggio di controllo**
in cui un agente di triage indirizza le richieste agli specialisti **all'interno di un singolo processo**. Questa lezione sale
di un livello: parla della **comunicazione da agente ad agente (A2A)**, il protocollo aperto per gli agenti eseguiti come servizi indipendenti
**connessi in rete** che si chiamano tra loro oltre i confini di processi, team e organizzazioni.

## Obiettivi didattici

Al termine di questa lezione sarai in grado di:

- Spiegare la differenza tra **orchestrazione in-process** (passaggio di controllo/flussi di lavoro) e
  **comunicazione da agente ad agente (A2A)** e scegliere l'approccio più adatto.
- Descrivere gli elementi costitutivi di A2A: **Agent Card**, **competenze**, **attività**, e **individuazione**.
- **Esporre** un agente Microsoft Agent Framework come servizio A2A con `A2AExecutor`.
- **Usare** un agente remoto come peer connesso in rete con `A2AAgent`.
- Applicare ad A2A le considerazioni aziendali relative a: **sicurezza, identità, governance, osservabilità e costi**.

---

## Prerequisiti

1. Aver completato [Lezione 2](../lesson-2-agent-development/README.md) (sviluppo e orchestrazione di agenti).
2. Per il **server**, un **progetto Microsoft Foundry** con una `gpt-5-codex` distribuzione e
   **Azure CLI** autenticata con `az login`. Il client locale non necessita delle credenziali di Azure.
3. **Python 3.12+** con le dipendenze del corso installate (`python -m pip install -r requirements.txt`
   dalla directory principale del repository). L' `agent-framework-a2a` **adattatore** è in anteprima; l'esempio usa
   l'SDK Python A2A 1.x con l'extra `http-server` e Uvicorn per esporre il servizio HTTP.
4. Imposta `FOUNDRY_PROJECT_ENDPOINT` nella directory principale `.env`. Se la distribuzione di coding ha un
   nome, impostalo su `FOUNDRY_CODING_MODEL` ; il valore predefinito è `gpt-5-codex`.

---

## 1. Due modi in cui gli agenti collaborano

Non esiste un unico modello «multi-agente». Scegli quello più adatto al tuo **contesto**:

| Modello | Dove vengono eseguiti gli agenti | Come si connettono | Da usare quando |
|---------|------------------|------------------|----------|
| **Passaggio di controllo / Flusso di lavoro** (Lezione 2) | Un processo, una codebase | Grafo in memoria (`HandoffBuilder`, `WorkflowBuilder`) | Possiedi tutti gli agenti e li distribuisci insieme. |
| **Comunicazione da agente ad agente (A2A)** (questa lezione) | Servizi separati, cicli di vita separati | Protocollo **A2A aperto** su HTTP, individuati tramite **Agent Card** | Gli agenti appartengono a team diversi/o organizzazioni, si scalano in modo indipendente o sono scritti con framework diversi. |

Il passaggio di controllo riguarda l' **instradamento all'interno di un'applicazione**. A2A riguarda la **composizione degli agenti come
servizi indipendenti** — l'equivalente, per gli agenti, del passaggio dalle chiamate di funzione ai microservizi.

L'orchestrazione multi-agente personalizzata e i peer A2A connessi in rete che crei qui si basano sul
**percorso degli agenti ospitati** in Foundry; gli agenti **con motore personalizzato di Microsoft 365 Copilot** supportano anche
scenari da agente ad agente.
Il runtime Microsoft Copilot **(in anteprima)** in Foundry può delegare a sottoagenti integrati, ma
non si tratta dello stesso confine di peer A2A indipendenti, distribuiti e connessi in rete.
Lo [strumento A2A gestito](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
di Foundry è un modo distinto per **chiamare** agenti remoti: `a2a` per il protocollo 1.0 è disponibile a livello generale;
`a2a_preview` per il protocollo 0.3 è ancora in anteprima. Qui esegui direttamente il **server e il client**;
e nessuno dei due viene distribuito dall'esempio.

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

> **Si compongono.** Un orchestratore creato con `HandoffBuilder` può includere **agenti A2A remoti**
> come partecipanti: instradamento in-process verso servizi che possono essere eseguiti ovunque.

---

## 2. Gli elementi costitutivi di A2A

A2A è un **protocollo aperto** (non specifico di Microsoft), quindi un agente A2A può essere usato da Microsoft
Agent Framework, LangGraph, codice personalizzato o lo stack di un'altra azienda. Sono importanti quattro concetti:

- **Agent Card** — un piccolo documento JSON, pubblicato in
  `/.well-known/agent-card.json`, che pubblicizza il **nome, la descrizione, l'URL, la versione,
  le competenze e le funzionalità dell'agente**. In questo modo un client **individua** le capacità di un agente remoto.
- **Competenze** — le attività dichiarate che l'agente è in grado di svolgere (`id`, `name`, `description`, `tags`,
  `examples`). I client (e i modelli) le usano per decidere se chiamarlo.
- **Attività** — un servizio può restituire direttamente un messaggio o tenere traccia di una richiesta come **attività** (inviata →
  in corso → completata/non riuscita). Questo server tiene traccia delle attività in memoria e pubblica il
  testo trasmesso in streaming come **artefatto**: l'output che il client legge dall'attività completata.
- **Individuazione** — a un client basta un URL per recuperare l'Agent Card e sapere come chiamare l'agente.

---

## 3. Esporre un agente come servizio A2A — `a2a_server.py`

Il lato **di compilazione/e di pubblicazione** avvolge l'assistente di coding con `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` vengono svolte due operazioni. Innanzitutto, la relativa Agent Card
dichiara `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: il client
scopre sia dove inviare un messaggio sia come codificarlo. In secondo luogo, il server monta due route:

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

Nota che il codice dell'agente è **invariato** — `A2AExecutor` adatta l'agente esistente al protocollo.
Il `FoundryTextExecutor` dell'esempio conserva un dettaglio dello stream Responses: lo snapshot
del testo finale **sostituisce** i frammenti trasmessi in streaming, invece di aggiungere una seconda volta la risposta.
L'Agent Card rende l'agente **individuabile** da qualsiasi client A2A.

---

## 4. Usare un agente remoto — `a2a_client.py`

Il lato **di utilizzo** si connette a un agente remoto **tramite URL**, ne recupera l'Agent Card e lo chiama
esattamente come un agente locale. Vedi [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Qui `url` l'URL di base del server attendibile. Passando solo `url` a `A2AAgent` si creerebbe
una scheda minima, anziché recuperare quella pubblicata.

Questo è il punto centrale di A2A: dal lato del chiamante un agente remoto si comporta come qualsiasi altro
`agent_framework` agente, quindi puoi inserirlo in un flusso di lavoro o passargli il controllo, anche se viene eseguito
in un processo diverso, su un'altra macchina e appartiene a un altro team.

### Esegui tutto il flusso

Esegui questi comandi dalla **directory principale del repository**, usando l'ambiente del corso in entrambi i terminali.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Vedrai arrivare la risposta dell'assistente di coding tramite il protocollo A2A. Apri
`http://localhost:9000/.well-known/agent-card.json` in un browser per visualizzare l'Agent Card pubblicata.
Se la porta 9000 è occupata, modifica sia `A2A_PORT` sia `A2A_SERVER_URL` in `.env`. Mantieni `A2A_HOST`
sull'interfaccia loopback: la demo non prevede **autenticazione**. Arresta il server con Ctrl+C.

**Senza Azure:** esegui `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Il test A2A
avvia un server su una porta loopback disponibile, individua l'Agent Card e invia una vera richiesta
JSON-RPC tramite `A2AAgent`. Solo l'agente basato sul modello viene sostituito da un agente deterministico.

---

## 5. Considerazioni aziendali

Trasformare gli agenti in servizi connessi in rete introduce le stesse problematiche di qualsiasi sistema distribuito,
oltre ad alcune specifiche dell'IA:

- **Identità e autenticazione.** dell'Agent Card `security_schemes` e `security_requirements`
  **descrivono**, l'autenticazione, ma non la impongono. Prima della distribuzione, imponi l'autenticazione e
  autorizza gli ID di attività e contesto di ogni chiamante. I client possono allegare le credenziali con un
  `auth_interceptor`; usa HTTPS e URL di agenti attendibili per i peer connessi in rete.
- **Governance.** Combina A2A con [Toolbox della lezione 6](../lesson-6-toolbox/README.md): un agente remoto
  può essere pubblicato come **strumento A2A** all'interno di una toolbox governata, così RBAC, inserimento delle credenziali
  e criteri di protezione vengono applicati centralmente.
- **Osservabilità.** Ora una richiesta attraversa i confini tra processi, quindi propaga il tracing lungo tutta la chiamata.
  Abilita [l'osservabilità di Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) su **entrambi** l'
  orchestratore e ogni agente remoto, per ottenere una traccia end-to-end unica.
- **Versionamento.** L'Agent Card ha una `version`. Considerala come un'API: le modifiche additive sono sicure;
  la modifica incompatibile del contratto di una competenza richiede una nuova versione e un periodo di migrazione per i client.
- **Affidabilità.** Gli agenti remoti possono non funzionare indipendentemente. Imposta timeout (`A2AAgent(timeout=...)`) e
  gestisci gli errori parziali. `InMemoryTaskStore` perde le attività al riavvio; le repliche di produzione necessitano di
  un archivio condiviso e persistente con controlli di proprietà.
- **Costi.** Un agente remoto può effettuare zero, una o più chiamate al modello. La distribuzione delle richieste può moltiplicare il consumo di token;
  preferisci indirizzare la richiesta a **un** agente adatto anziché trasmetterla a molti.

Per un agente che dovrebbe essere eseguito più tardi in base a una pianificazione o a un evento, invece di chiamare subito un peer, consulta
[Lezione 10: routine](../lesson-10-routines/README.md) (anteprima).

---

## Esercizi pratici

1. **Aggiungi un secondo servizio.** Copia `a2a_server.py` per esporre l'agente **employee-search** sulla porta
   9001, con una propria Agent Card e le proprie competenze. Avvia entrambi i servizi e fai chiamare ciascuno da un client.
2. **Orchestra peer remoti.** Crea un piccolo `HandoffBuilder` (router semplice) i cui partecipanti
   includano due `A2AAgent`che puntano ai tuoi due servizi. Indirizza una richiesta a quello giusto.
3. **Proteggilo.** Aggiungi un `auth_interceptor` al client e richiedi un token bearer sul server.
   Cosa succede se manca il token? Dove lo memorizzeresti in produzione?
4. **Passaggio di controllo o A2A.** Scrivi due brevi paragrafi: quando manterresti il
   passaggio di controllo in-process della lezione 2 e quando è giustificata la complessità aggiuntiva di A2A? Fai un esempio concreto per ciascun caso.

---

## Risorse

- [Agenti A2A self-hosted — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Funzionalità dei flussi di lavoro e orchestrazione multi-agente — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specifiche del protocollo A2A](https://a2a-protocol.org/)
- [SDK Python A2A (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Connettersi a un endpoint A2A da Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati su prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare il runtime Microsoft Copilot con agenti basati su prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio del runtime Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sul runtime Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronto tra agenti dichiarativi e agenti con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Connettersi ad agenti A2A remoti con Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Precedente:** [Lezione 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->