# Lezione 5: Agenti ospitati in produzione — archiviazione, memoria e governance

In [Lezione 4](../lesson-4-agentdeployment/README.md) hai distribuito l'Agente di onboarding per sviluppatori
come **Hosted Agent di Microsoft Foundry** e gli hai affiancato un frontend ChatKit. Quella
lezione ha risposto alla domanda *"come si distribuisce un agente?"*. Questa lezione risponde alle domande successive
in un contesto aziendale: **Dove vengono archiviati i dati del mio agente? Chi li controlla? Come soddisfo i requisiti di conformità,
rete e governance?**

L'idea più importante di questa lezione è la differenza tra un **Hosted Agent** e un
**Capability Host** — due concetti facili da confondere, ma che risolvono problemi completamente diversi
.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Spiegare cosa offre un **Hosted Agent** con (esecuzione gestita da Microsoft) e cosa **non**.
- Scegliere chi gestisce l'orchestrazione: un agente basato su prompt, il framework Microsoft Copilot **(in anteprima)** in
  Foundry o il codice del tuo agente ospitato.
- Spiegare cos'è un **Capability Host** e quando è necessario.
- Scegliere tra la **configurazione di base dell'agente** (con archiviazione gestita da Microsoft) e la **configurazione standard dell'agente**
  (con risorse Azure personali).
- Comprendere come vengono salvati **la cronologia delle conversazioni, i file caricati e gli archivi vettoriali** e come
  reindirizzarli ad Azure Cosmos DB, Azure Storage e Azure AI Search personali.
- Applicare controlli di governance: sovranità dei dati, rete privata e **approvazione degli strumenti MCP ospitati**.

---

## Prerequisiti

1. Completato [Lezione 4](../lesson-4-agentdeployment/README.md) — hai distribuito un agente ospitato.
2. Un progetto **Microsoft Foundry** e un account Azure con autorizzazioni per creare risorse
   (Cosmos DB, Storage, Azure AI Search) e assegnare ruoli nella sottoscrizione/e nel gruppo di risorse.
3. **Azure CLI** autenticata: `az login` (e `az account set --subscription <id>` se hai
   più di una sottoscrizione).
4. Se segui la procedura facoltativa di provisioning, **Azure CLI con Bicep** e una quota disponibile per
   il modello, lo SKU e l'area scelti. Per questa lezione non è necessario installare pacchetti Python.

> Questa lezione è principalmente concettuale e incentrata sul piano di controllo. Puoi leggerla dall'inizio alla fine senza
> effettuare il provisioning, quindi svolgere gli esercizi pratici quando sei pronto a configurare una
> configurazione standard.

---

## 1. Agenti ospitati: cosa gestisce Foundry al posto tuo

Un **Hosted Agent** è un agente il cui *ambiente di esecuzione* è interamente gestito da Microsoft
Foundry Agent Service. Quando distribuisci un agente ospitato (come hai fatto nella Lezione 4), Foundry fornisce:

- **Risorse di calcolo** — l'ambiente di esecuzione che esegue il codice e gli strumenti del tuo agente.
- **Dimensionamento delle risorse di calcolo** — Foundry gestisce l'allocazione delle sandbox; le `azure.yaml` richieste
  della Lezione 4 specificano CPU e memoria per ogni sandbox.
- **Identità** — un'identità gestita per l'agente, che gli consente di autenticarsi ad Azure senza segreti.
- **Osservabilità** — tracciamento e telemetria (consulta la sezione sull'osservabilità della Lezione 3).
- **Gestione delle sessioni** — la piattaforma gestisce le sessioni ospitate. I chiamanti devono comunque identificare
  la conversazione, concatenare le risposte o inviare la cronologia necessaria per il turno successivo.

> **Punto chiave:** Non **è** necessario configurare un Capability Host semplicemente per *eseguire* un Hosted
> Agent. Un agente ospitato funziona subito con l'infrastruttura gestita da Microsoft.

> **Opzione di hosting (anteprima).** Per impostazione predefinita, Foundry gestisce anche le risorse di calcolo. Se la tua
> organizzazione deve eseguire i carichi di lavoro degli agenti all'interno del proprio perimetro Kubernetes, Foundry può ospitare
> lo stesso agente containerizzato in un **cluster AKS di tua proprietà**. In questo caso, la gestione del cluster spetta a te
> e alcune funzionalità differiscono. Consulta [Lezione 8](../lesson-8-hosted-agents-on-aks/README.md).

### Gestire un agente ospitato distribuito

Dalla **directory di distribuzione inizializzata** nella Lezione 4, controlla la versione e il relativo endpoint
invocabile. `show` indica se la versione è attiva; `endpoint show` indica come i client possono
raggiungerla. Nessuno dei due comandi invia una richiesta al modello.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Usa il valore `agent_session_id` restituito da `create` per il comando `SESSION_ID` qui sotto (Bash). Questa sessione è
una sandbox isolata in una VM, **non** una trascrizione. Di solito la prima invocazione ne crea una;
creane una esplicitamente se devi predisporre un file prima della prima richiesta.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` rilascia le risorse di calcolo in esecuzione e conserva i file di una sessione ordinaria; `delete` elimina
la sessione e i relativi file in modo permanente. Nessuno dei due comandi sostituisce l'eliminazione di una conversazione Responses.
Foundry dimensiona le risorse **per sessione**, e non per replica: le risorse CPU e RAM allocate nella Lezione 4 vengono fatturate
per ogni sandbox attiva, compreso il tempo di inattività fino alla sospensione. Verifica la [disponibilità regionale degli agenti ospitati
e i prezzi](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
prima di scegliere un'area di distribuzione. Per questo esercizio non servono opzioni di anteprima.
Per invocare automaticamente l'agente secondo una pianificazione o al verificarsi di un evento, consulta [Lezione 10: routine](../lesson-10-routines/README.md) (in anteprima).
Per i controlli di valutazione delle pull request, i test di integrità, la distribuzione graduale e la promozione, consulta
[Lezione 13: CI/e CD per gli agenti](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted Agent, agente basato su prompt o framework Copilot?

Nella [Lezione 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), hai scelto un tipo di agente
prima di scegliere i dettagli di distribuzione. Un **Hosted Agent** riguarda *dove viene eseguito il tuo agente*, ma
la scelta del tipo e dell'ambiente di esecuzione determina anche **chi gestisce l'orchestrazione**. Il fatto che Foundry lo ospiti
non significa che Foundry definisca il flusso di controllo del tuo codice.

| Scelta in Foundry | Chi gestisce l'orchestrazione? | Cosa gestisci tu | Sceglilo quando |
|---|---|---|---|
| **Agente basato su prompt** | Foundry coordina il modello configurato e gli strumenti supportati | Una definizione con versione: modello, istruzioni e strumenti | La configurazione è sufficiente per l'attività |
| **Agente basato su prompt con framework Microsoft Copilot (in anteprima)** | Microsoft gestisce il ciclo di esecuzione, gli strumenti, le competenze, l'area di lavoro sandbox e la delega integrata ai sottoagenti | La definizione dell'agente basato su prompt e gli strumenti e le competenze verificati | Servono operazioni articolate con strumenti, competenze, file o comandi senza gestire l'ambiente di esecuzione |
| **Hosted Agent** | Gestisci tu il framework e il flusso di controllo dell'applicazione; Foundry gestisce l'hosting | Codice, container, dipendenze, middleware e comportamento di ripristino | Servono stato personalizzato, ramificazioni, approvazioni umane, passaggi di consegne o orchestrazione multi-agente |

Il framework è una **scelta dell'ambiente di esecuzione per un agente basato su prompt**, non un altro tipo di agente. Gli agenti basati su prompt,
con o senza framework, vengono invocati tramite l'API Responses. Scegli un Hosted Agent se
devi modificare il framework, le dipendenze o il modello di processo anziché configurare il
ciclo gestito. La resilienza a esecuzione prolungata per gli Hosted Agent è diventata disponibile a livello generale il
**28 ottobre 2026**; la tua applicazione deve comunque gestire checkpoint e protezione dalle azioni duplicate.
Non si attiva semplicemente mantenendo una conversazione.

> **Punto chiave:** Il framework Microsoft Copilot in Foundry è in **(anteprima)**. Selezionalo solo durante la
> creazione dell'agente; non è possibile passare a questo framework con un agente esistente. Il modello personalizzato non è
> supportato e Microsoft sconsiglia questo ambiente di esecuzione in anteprima per i carichi di lavoro di produzione.

Tieni distinta la decisione relativa ai dati. **I Capability Host** determinano comunque dove risiedono i dati supportati di Agent Service,
indipendentemente dal tipo di agente scelto; non selezionano il motore di orchestrazione.
L'area di lavoro delle conversazioni del framework non sostituisce l'archiviazione persistente dei risultati e un
Capability Host non è un interruttore che reindirizza i file delle sandbox o i dati degli strumenti esterni.
Esamina i limiti di archiviazione e approvazione di ogni servizio connesso.

Copilot Studio offre anche il framework Microsoft Copilot oltre al suo framework standard.
La creazione tramite linguaggio naturale, **(in anteprima,)**, le competenze, gli hook, Code Interpreter nativo e la memoria
**(in anteprima)** hanno condizioni di supporto proprie e una fatturazione basata sull'utilizzo in Copilot Credits.
L'aggiornamento di Studio, **(in anteprima,)** crea un nuovo agente basato sul framework partendo da un agente standard, invece di
convertire sul posto l'agente esistente.
Non trasferire i vincoli o le ipotesi di fatturazione dell'anteprima di Foundry a un'altra piattaforma.

---

## 3. Hosted Agent e Capability Host a confronto

**Gli Hosted Agent e i Capability Host risolvono problemi diversi.**

**Gli Hosted Agent** forniscono l'ambiente di esecuzione gestito da Microsoft, comprese risorse di calcolo, scalabilità,
identità, osservabilità e gestione delle sessioni. Non **è** necessario usare Capability Host solo per eseguire
un Hosted Agent.

**I Capability Host** sono necessari solo se vuoi che Agent Service utilizzi **risorse di proprietà del cliente
anziché** l'archiviazione gestita da Microsoft. Se ti va bene l'archiviazione, la ricerca vettoriale e la persistenza delle conversazioni gestite da Microsoft,
non serve configurare alcun Capability Host **configurazione non
è necessaria.**

Se la tua organizzazione richiede **sovranità dei dati, controlli di conformità o archiviazione nelle proprie risorse
Azure Cosmos DB, account Azure Storage e Azure AI Search**, allora
configura i Capability Host per connettere Agent Service a tali risorse.
Scegli separatamente le impostazioni di rete: la rete privata è supportata con la configurazione di base o standard,
nel rispetto dei [requisiti di rete](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

In una frase:

> Un **Hosted Agent** riguarda *dove viene eseguito il tuo agente*. Un **Capability Host** riguarda *dove risiedono i dati
> del tuo agente*.

| Aspetto | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Risorse di calcolo / scalabilità / identità | ✅ Fornite | — |
| Osservabilità / tracciamento | ✅ Fornita | — |
| Gestione delle sessioni di conversazione e thread | ✅ Fornita | Reindirizza *il luogo in cui sono archiviati* |
| Dove viene archiviata la cronologia delle conversazioni | Gestita da Microsoft per impostazione predefinita | Il tuo Azure Cosmos DB |
| Dove vengono archiviati i file caricati | Gestiti da Microsoft per impostazione predefinita | Il tuo account Azure Storage |
| Dove vengono archiviati gli embedding vettoriali | Gestiti da Microsoft per impostazione predefinita | Il tuo Azure AI Search |
| Necessario per eseguire un agente? | Solo se scegli il tipo Hosted Agent | ❌ No — facoltativo |
| Necessario per la sovranità dei dati / Archiviazione personale? | ❌ Non è sufficiente da solo | ✅ Sì |

---

## 4. Configurazione di base e standard dell'agente

Foundry descrive le due configurazioni dei dati come **di base** e **standard** per la configurazione dell'agente.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Quando mantenere la configurazione di base (senza Capability Host)

- Sviluppo, prototipazione e test.
- Strumenti interni per cui l'archiviazione gestita da Microsoft soddisfa i criteri di gestione dei dati.
- Vuoi il percorso più rapido per ottenere un agente funzionante con il minimo di infrastruttura.

### Quando serve la configurazione standard (Capability Host)

- **Sovranità dei dati** — i dati supportati di Agent Service devono rimanere nella tua sottoscrizione Azure e nella relativa/area.
- **Controllo della sicurezza** — devi usare i tuoi account di archiviazione, database e servizi di ricerca.
- **Conformità** — hai requisiti normativi o organizzativi riguardo alla posizione dei dati.

La rete privata da sola non richiede la configurazione standard. Sia la configurazione di base sia quella standard supportano
le reti virtuali personali; la configurazione standard colloca inoltre i dati supportati dell'agente nelle tue risorse.

> **Raccomandazione di Microsoft:** usa *account* e progetti Foundry separati per la configurazione standard e quella/di
> base. Le definizioni degli agenti, i file, le conversazioni e gli archivi vettoriali esistenti **non
> vengono migrati** quando si cambia archiviazione. Non fare esperimenti nel progetto funzionante della Lezione 4.

---

## 5. Come funzionano i Capability Host

Un **Capability Host** è una sotto-risorsa che configuri a **due livelli**: l'account **Foundry**
e il progetto **Foundry**. Indica ad Agent Service dove archiviare ed elaborare i dati dell'agente:
cronologia delle conversazioni, file caricati e archivi vettoriali.

Le due regole più importanti sono:

1. **Prima l'account, poi il progetto.** Non puoi creare un Capability Host a livello di progetto se non esiste già un
   Capability Host a livello di account.
2. **La configurazione non viene ereditata.** Il Capability Host a livello di **progetto** è quello che Agent Service
   consulta effettivamente per stabilire quali risorse di archiviazione,/conversazione e/vettoriali utilizzare. Le
   connessioni a livello di account *non* vengono utilizzate automaticamente da un progetto: il Capability Host del progetto deve
   farvi riferimento esplicitamente.

### Connessioni necessarie per la configurazione standard

I Capability Host fanno riferimento a **connessioni** (create nell'account Foundry o nel/progetto) che puntano alle
tue risorse Azure:

| Proprietà del Capability Host | Contenuto archiviato | Risorsa Azure personale |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definizioni degli agenti e cronologia delle conversazioni | Azure Cosmos DB |
| `storageConnections` | File caricati / archiviazione BLOB | Account Azure Storage |
| `vectorStoreConnections` | Embedding vettoriali per il recupero/ricerca | Azure AI Search |
| `aiServicesConnections` *(facoltativo)* | Distribuzioni dei modelli personali | Azure OpenAI |

Ogni connessione deve avere `authType`, `category`, `target` (l'URL dell'endpoint **del servizio**, non l'
ID risorsa)e deve contenere `metadata.ResourceId` (l'ID completo della risorsa Azure) altrimenti Agent Service
non può risolvere la risorsa durante l'esecuzione.

### Configurazione dei Capability Host (nel piano di controllo)

Per un nuovo ambiente di test, usa il modello Bicep di Microsoft per la [configurazione standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Esegue il provisioning dei servizi di archiviazione o vi si connette, configura le connessioni e le assegnazioni di ruolo
e crea i Capability Host nell'ordine richiesto. Leggi i parametri del modello **prima**
di distribuirlo: seleziona la `gpt-5.1` versione del modello e la capacità supportate per la tua area, invece di
accettare un modello predefinito, e controlla le risorse di telemetria facoltative. Potrebbero esserci addebiti
anche se nessuno invoca l'agente. Se necessario, usa la [configurazione di rete privata](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
anziché il modello con rete pubblica.

Le seguenti **Azure Resource Manager** richieste mostrano solo i due host di funzionalità
risorse; non **creano** i servizi di supporto, le autorizzazioni o le connessioni. Per prima cosa
crea l'host di funzionalità dell' **account** e attendi il completamento corretto del provisioning:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Poi crea l'host di funzionalità del **progetto** che fa riferimento alle tue connessioni:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Vincoli da ricordare:**
> - **Un solo host di funzionalità per ambito.** Un secondo host nello stesso ambito restituisce `409 Conflict`.
> - **Nessun aggiornamento.** Per modificare la configurazione devi **eliminare e ricreare** l'host di funzionalità.
> - **L'eliminazione è distruttiva.** L'eliminazione di un host di funzionalità rimuove l'accesso degli agenti ai file,
>   alle conversazioni e agli archivi vettoriali a cui puntava.

### Verifica che funzioni

Dopo la configurazione, esegui una conversazione di prova e verifica che:

- le conversazioni appaiano nel **tuo Azure Cosmos DB**.
- i file caricati appaiano nel **tuo account Azure Storage**.
- i dati vettoriali appaiano nel **tuo indice Azure AI Search**.

---

## 6. Gestione della memoria e del contesto

«Gestione delle sessioni» (una funzionalità di Hosted Agent) e «dove sono archiviati i thread» (un host di funzionalità
si) combinano per fornire al tuo agente una **memoria**:

- Una **conversazione** di Foundry contiene elementi di chat ordinati. In alternativa, l'API Responses può
  concatenare chiamate tramite `previous_response_id`, come nei test di base della lezione 4. Non è la
  stessa cosa che archiviare uno stato di processo arbitrario o ricordare tutte le chat passate.
- Con la **configurazione di base**, lo stato della conversazione del/thread
- Con la **configurazione standard**, lo stesso stato viene salvato in modo persistente nel **tuo Azure Cosmos DB** tramite
  `threadStorageConnections` — fornendoti una cronologia delle conversazioni durevole, consultabile e sovrana.

Il **thread di ChatKit** della lezione 4 è un record separato nel database SQLite del backend. I suoi
elementi recenti vengono riprodotti alla richiesta successiva. Un host di funzionalità non **sposta** quel
database, le tracce, il traffico MCP o i dati degli strumenti esterni in Cosmos DB. Considera separatamente queste copie
quando definisci i criteri di conservazione, accesso ed eliminazione.

**Memoria a lungo termine (anteprima).** Una conversazione ricorda una chat. Per ricordare i dati di un utente
tra conversazioni separate, usa un archivio di memoria di Foundry, descritto nella
[Lezione 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Lista di controllo per governance e sicurezza

Usa questa lista di controllo quando promuovi un agente ospitato da prototipo a produzione:

- [ ] **Documenta il tipo di agente e la scelta del runtime;** non mettere in produzione runtime in anteprima come l'
      harness Microsoft Copilot **(in anteprima)** in Foundry.
- [ ] **Scegli tra configurazione di base e standard** usando le domande della §4 e documenta la decisione.
- [ ] **Sovranità dei dati:** se necessario, configura gli host di funzionalità in modo che la cronologia delle conversazioni
      (Cosmos DB)i file (Storage)e i vettori (AI Search) rimangano nella regione/della tua sottoscrizione.
- [ ] **Rete privata:** scegli una configurazione di rete virtuale BYO supportata per la configurazione di base o
      standard e verifica le dipendenze in uscita, invece di presumere che tutto il traffico degli strumenti rimanga
      all'interno della tua rete.
- [ ] **RBAC:** concedi i privilegi minimi. Per creare host di funzionalità occorre il ruolo **Contributor** sull'account
      Foundry; per assegnare l'accesso alle risorse di Azure occorre il ruolo **User Access Administrator**
      o **Owner**.
- [ ] **Governance degli strumenti MCP ospitati:** esamina ogni server MCP che l'agente può chiamare e imposta una
      **modalità di approvazione** (vedi §8). Non esporre mai a un agente di produzione uno strumento esterno non esaminato.
- [ ] **Osservabilità:** verifica che il tracing/e la telemetria siano attivi (nella lezione 3) per poter controllare le chiamate agli strumenti.
- [ ] **Costi:** Le risorse BYO (Cosmos DB, AI Search, Storage) vengono fatturate alla *tua* sottoscrizione —
      dimensionale e monitorale. Nella configurazione di base, l'archiviazione è inclusa nel servizio gestito.

---

## 8. Strumenti MCP ospitati e flussi di lavoro di approvazione

L'agente di onboarding per sviluppatori della lezione 4 usa già uno **strumento MCP ospitato** — il
[server MCP di Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — aggiunto con:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Il **Model Context Protocol (MCP)** è uno standard aperto che consente a un agente di individuare e chiamare
strumenti esterni tramite un'interfaccia uniforme. **Gli strumenti MCP ospitati** consentono a Foundry di chiamare un server MCP per conto dell'
agente. In produzione sono importanti due leve di governance:

- **`approval_mode`** — controlla se una persona/deve approvare ogni invocazione dello strumento.
  - `never_require` è comodo per un server attendibile e di sola lettura come Microsoft Learn.
  - Per i server che possono **scrivere** o accedere a sistemi sensibili, richiedi l'approvazione affinché la chiamata venga
    esaminata prima dell'esecuzione. Questo è il tuo **flusso di lavoro di approvazione**.
- **Elenco di server consentiti** — connettiti solo ai server MCP che hai esaminato e ritieni attendibili. Tratta un URL MCP
  come qualsiasi altra dipendenza di produzione.

> **Esercizio di progettazione:** modifica la policy sulla carta in `always_require`. Dove mostreresti
> il nome e gli argomenti dello strumento, autenticheresti il revisore e invieresti la sua approvazione o il rifiuto
> all'agente? L'adattatore ChatKit solo testo della lezione 4 non **implementa** questo ciclo di andata e ritorno;
> modificare solo il flag non crea un'interfaccia di conferma.

---

## Cosa è stato convalidato

Verificato il 10 dicembre 2026 con `azd` 1.40.2 e `azure.ai.agents` 1.3.1 su un progetto Microsoft Foundry temporaneo, usando l'agente della lezione 4.
un progetto Microsoft Foundry temporaneo, usando l'agente della lezione 4.

- **Eseguito dal vivo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` e `delete --force`.
- **eseguito dal vivo tramite SDK, non CLI,:** creando, elencando e visualizzando una sessione. La latenza di accesso nella
  macchina di test ha fatto sì che le chiamate equivalenti `azd ai agent sessions create`, `list` e `show` fallissero a intermittenza; pertanto,
  i comandi esatti descritti in [Gestire un agente ospitato distribuito](#operate-a-deployed-hosted-agent) non sono stati
  verificati dal vivo per questi tre sottocomandi (ma sono presenti nella guida della CLI).
- **Non eseguito:** una configurazione standard con host di funzionalità (nelle sezioni da 3 a 5), archiviazione BYO e lista di controllo per la governance. Considera queste sezioni come indicazioni di progettazione e controlla ogni comando nella pagina di
  Learn collegata
  prima di eseguirlo nel tuo ambiente.

---

## Esercizi pratici

1. **Classifica uno scenario.** Per ciascuno dei seguenti casi, scegli la configurazione *di base* o *standard* e motiva la scelta:
   (a) una demo di un hackathon, (b) un assistente per l'onboarding in ambito sanitario che gestisce dati personali, (c) un bot FAQ
   interno, (d) un agente bancario che deve mantenere tutti i dati nella regione.
2. **Mappa l'archiviazione.** Per l'agente della lezione 4, indica quale proprietà dell'host di funzionalità archivierebbe
   la (a) cronologia delle chat, (b) i file dei dipendenti caricati, (c) gli embedding vettoriali.
3. **Progetta un flusso di lavoro di approvazione.** Aggiungi all'agente un ipotetico strumento MCP «crea un ticket Jira».
   Cosa `approval_mode` useresti e perché?
4. **Compromesso sui costi.** Scrivi due o tre frasi sulle implicazioni sui costi del passaggio dalla configurazione di base
   a quella standard per un agente con traffico elevato.
5. **Classifica uno scenario: agente basato su prompt, agente basato su prompt + harness Copilot oppure agente ospitato.**
   Scegli per (a) una FAQ che usa strumenti di ricerca supportati, (b) un esperimento disponibile solo in anteprima che ricerca
   file usando competenze e comandi shell, e (c) un flusso di lavoro di onboarding in produzione con middleware personalizzato,
   approvazioni e passaggi a specialisti. Spiega chi gestisce l'orchestrazione e perché l'
   harness Microsoft Copilot **(in anteprima)** in Foundry non è adatto alla produzione.

---

## Risorse

- [Modello Bicep per la configurazione standard e prerequisiti](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Host di funzionalità — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configurazione standard degli agenti (predisposizione aziendale integrata)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Usare risorse proprie](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configurare l'ambiente dell'agente (configurazione di base e standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configurare la rete privata per Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Aggiungere una connessione al progetto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server MCP di Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati su prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare l'harness Microsoft Copilot con agenti basati su prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell'harness Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull'harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confrontare agenti dichiarativi e con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resilienza per agenti ospitati di lunga durata](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opzioni di rete per Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Agente ospitato nel proprio cluster AKS (anteprima)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — vedi [Lezione 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Eseguire l'aggiornamento all'harness Microsoft Copilot in Copilot Studio (anteprima)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Pulizia:** Se hai predisposto un laboratorio dedicato, esamina le risorse ed elimina il gruppo di risorse del laboratorio
al termine. Eliminare solo l'agente non interrompe la fatturazione delle risorse BYO di
ricerca, database, archiviazione o monitoraggio. Non eliminare le risorse condivise.

**Precedente:** [Lezione 4 — Distribuzione degli agenti](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Successiva:** [Lezione 6 — Strumenti Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->