# Lezione 5: agenti ospitati in produzione — archiviazione, memoria e governance

In [Lezione 4](../lesson-4-agentdeployment/README.md) hai distribuito l'agente Developer Onboarding
come **agente ospitato di Microsoft Foundry** e gli hai affiancato un frontend ChatKit. Questa
lezione ha risposto alla domanda *"come posso distribuire un agente?"*. Questa lezione risponde alle domande che vengono dopo
in un'azienda: **Dove vengono archiviati i dati del mio agente? Chi li controlla? Come soddisfo i requisiti di conformità,
rete e governance?**

L'idea più importante di questa lezione è la differenza tra un **agente ospitato** e un
**host di funzionalità** — due concetti che è facile confondere, ma che risolvono problemi completamente diversi
.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Spiegare cosa offre un **agente ospitato** con (esecuzione gestita da Microsoft) e cosa **non**.
- Scegliere chi gestisce l'orchestrazione: un agente basato su prompt, il runtime Microsoft Copilot **(in anteprima)** in
  Foundry o il codice del tuo agente ospitato.
- Spiegare cos'è un **host di funzionalità** e quando ne hai bisogno, con precisione.
- Scegliere tra la **configurazione di base dell'agente** (archiviazione gestita da Microsoft) e la **configurazione standard dell'agente**
  (uso di risorse Azure proprie).
- Comprendere come vengono salvati **la cronologia delle conversazioni, i file caricati e gli archivi vettoriali** e come
  reindirizzarli ai tuoi Azure Cosmos DB, Azure Storage e Azure AI Search.
- Applicare controlli di governance: sovranità dei dati, rete privata e approvazione degli strumenti MCP **degli agenti ospitati**.

---

## Prerequisiti

1. Completamento della [Lezione 4](../lesson-4-agentdeployment/README.md) — hai distribuito un agente ospitato.
2. Un progetto **Microsoft Foundry** e un account Azure con autorizzazioni per creare risorse
   (Cosmos DB, Storage, Azure AI Search) e assegnare ruoli nella sottoscrizione/e nel gruppo di risorse.
3. **Azure CLI** autenticato: `az login` (e `az account set --subscription <id>` se hai
   più di una sottoscrizione).
4. Se segui la procedura facoltativa di provisioning, **Azure CLI con Bicep** e una quota per
   il modello, lo SKU e l'area scelti. Per questa lezione non è necessario installare pacchetti Python.

> Questa lezione è perlopiù concettuale e incentrata sul piano di controllo. Puoi leggerla dall'inizio alla fine senza
> effettuare il provisioning di alcuna risorsa, quindi svolgere gli esercizi pratici quando sei pronto a configurare una
> configurazione standard.

---

## 1. Agenti ospitati: cosa gestisce Foundry per te

Un **agente ospitato** è un agente il cui *ambiente di esecuzione* è interamente gestito da Microsoft
Agent Service di Foundry. Quando distribuisci un agente ospitato (come hai fatto nella Lezione 4), Foundry fornisce:

- **Calcolo** — il runtime che esegue il codice e gli strumenti del tuo agente.
- **Dimensionamento del calcolo** — Foundry gestisce l'allocazione delle sandbox; le `azure.yaml` richieste
  della Lezione 4 specificano CPU e memoria per ogni sandbox.
- **Identità** — un'identità gestita per l'agente, così può autenticarsi ad Azure senza segreti.
- **Osservabilità** — tracciamento e telemetria (consulta la sezione sull'osservabilità della Lezione 3).
- **Gestione delle sessioni** — la piattaforma gestisce le sessioni degli agenti ospitati. I chiamanti devono comunque identificare
  la conversazione, concatenare le risposte o inviare la cronologia necessaria per il turno successivo.

> **Punto chiave:** Non **è necessario** configurare un host di funzionalità solo per *eseguire* un
> agente ospitato. Un agente ospitato funziona subito con l'infrastruttura gestita da Microsoft.

> **Opzione di hosting (in anteprima).** Per impostazione predefinita, Foundry gestisce anche il calcolo. Se la tua
> organizzazione deve eseguire i carichi di lavoro degli agenti all'interno del proprio perimetro Kubernetes, Foundry può ospitare
> lo stesso agente containerizzato in un **cluster AKS di tua proprietà**. In questo caso, la gestione del cluster è a tuo carico
> e alcune funzionalità sono diverse. Vedi la [Lezione 8](../lesson-8-hosted-agents-on-aks/README.md).

### Gestire un agente ospitato distribuito

Dalla **directory di distribuzione inizializzata** della Lezione 4, esamina la versione e il relativo
endpoint richiamabile. `show` indica se la versione è attiva; `endpoint show` indica in che modo i client possono
raggiungerla. Nessuno dei due comandi invia una richiesta al modello.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Usa il `agent_session_id` restituito da `create` per eseguire `SESSION_ID` quanto segue (Bash). Questa sessione è una
sandbox isolata in una VM, **non** una trascrizione. Normalmente la prima invocazione ne crea una;
creane una esplicitamente quando devi predisporre un file prima della prima richiesta.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` rilascia il calcolo in esecuzione e conserva i file di una sessione normale; `delete` rimuove
definitivamente la sessione e i relativi file. Nessuno dei due sostituisce l'eliminazione di una conversazione Responses.
Foundry scala **per sessione,**, non per replica: l'allocazione di CPU e RAM della Lezione 4 viene fatturata
per ogni sandbox attiva, incluso il tempo di inattività fino alla sospensione. Verifica la [disponibilità regionale degli agenti ospitati
e i prezzi](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
prima di scegliere un'area di distribuzione. Per questo esercizio non servono opzioni di anteprima.
Per invocare automaticamente l'agente in base a una pianificazione o a un evento, vedi [Lezione 10: routine](../lesson-10-routines/README.md) (in anteprima).
Per controlli di valutazione delle pull request, test smoke, distribuzione graduale e promozione, vedi
[Lezione 13: CI/CD per agenti](../lesson-13-agent-cicd/README.md).

---

## 2. Agente ospitato, agente basato su prompt o runtime Copilot?

Nella [Lezione 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), hai scelto un tipo di agente
prima di scegliere i dettagli di distribuzione. Un **agente ospitato** riguarda *dove viene eseguito il tuo agente*, ma
la scelta del tipo e del runtime determina anche **chi gestisce l'orchestrazione**. L'hosting in Foundry
non implica che sia Foundry a definire il flusso di controllo del tuo codice.

| Scelta in Foundry | Chi gestisce l'orchestrazione? | Cosa devi mantenere | Sceglilo quando |
|---|---|---|---|
| **Agente basato su prompt** | Foundry coordina il modello configurato e gli strumenti supportati | Una definizione con versione: modello, istruzioni e strumenti | La configurazione è sufficiente per l'attività |
| **Agente basato su prompt con runtime Microsoft Copilot (in anteprima)** | Microsoft gestisce il ciclo, gli strumenti, le competenze, l'area di lavoro sandbox e la delega integrata ai subagenti | La definizione dell'agente basato su prompt e gli strumenti e le competenze verificati | Ti serve svolgere attività articolate con strumenti, competenze, file o comandi senza gestire il runtime |
| **Agente ospitato** | Gestisci tu il framework e il flusso di controllo dell'applicazione; Foundry gestisce l'hosting | Codice, container, dipendenze, middleware e comportamento di ripristino | Ti servono stato personalizzato, diramazioni, approvazioni umane, passaggi di consegne o orchestrazione multiagente |

Il runtime è una **scelta per un agente basato su prompt**, non un altro tipo di agente. Gli agenti basati su prompt
con o senza runtime, vengono invocati tramite l'API Responses. Scegli un agente ospitato se
devi modificare il framework, le dipendenze o il modello di processo anziché configurare il
ciclo gestito. La resilienza a lunga esecuzione per gli agenti ospitati è diventata generalmente disponibile il
**28 ottobre 2026**; la tua applicazione necessita comunque di checkpoint e protezione dalle azioni duplicate.
Non si attiva semplicemente conservando una conversazione.

> **Punto chiave:** Il runtime Microsoft Copilot in Foundry è **(in anteprima)**. Selezionalo solo durante la
> creazione dell'agente; non è possibile passare a questo runtime con un agente esistente. Non è supportato l'uso di modelli propri e Microsoft sconsiglia questo runtime in anteprima per i carichi di lavoro di produzione.
> (vuoto)

Tieni distinta la scelta relativa ai dati. **Gli host di funzionalità** determinano comunque dove risiedono i dati supportati di Agent Service,
indipendentemente dal tipo di agente scelto; non selezionano il motore di orchestrazione.
L'area di lavoro delle conversazioni del runtime non sostituisce l'archiviazione persistente dei risultati e un
host di funzionalità non è un interruttore per reindirizzare ogni file della sandbox o i dati degli strumenti esterni.
Verifica i confini di archiviazione e approvazione di ogni servizio connesso.

Copilot Studio offre anche il runtime Microsoft Copilot oltre al proprio runtime standard.
La creazione in linguaggio naturale **(in anteprima)**, di competenze, hook, Code Interpreter nativo e memoria
**(in anteprima)** prevede un supporto distinto e la fatturazione a consumo in Copilot Credits.
L'aggiornamento in anteprima di Studio **(in anteprima)** crea un nuovo agente con runtime partendo da un agente standard, anziché
modificare direttamente quello esistente.
Non trasferire i vincoli o le ipotesi di fatturazione dell'anteprima di Foundry a un'altra piattaforma.

---

## 3. Agenti ospitati e host di funzionalità

**Gli agenti ospitati e gli host di funzionalità risolvono problemi diversi.**

**Gli agenti ospitati** forniscono l'ambiente di esecuzione gestito da Microsoft, che include calcolo, scalabilità,
identità, osservabilità e gestione delle sessioni. Per eseguire un agente ospitato **non** servono host di funzionalità
semplicemente per eseguire l'agente.

**Gli host di funzionalità** sono necessari solo se vuoi che Agent Service utilizzi **risorse di tua
proprietà** anziché l'archiviazione gestita da Microsoft. Se ti va bene l'archiviazione, la ricerca vettoriale e la persistenza delle conversazioni gestite da Microsoft,
non è necessaria alcuna **configurazione dell'host di funzionalità
..**

Se la tua organizzazione richiede **la sovranità dei dati, controlli di conformità o l'archiviazione in risorse Azure Cosmos DB, Azure Storage Account e Azure AI Search
di tua proprietà,**, allora
configura gli host di funzionalità per connettere Agent Service a tali risorse.
Scegli separatamente la rete: la rete privata è supportata con la configurazione di base o standard,
nel rispetto dei [requisiti di rete](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

In una frase:

> Un **agente ospitato** riguarda *dove viene eseguito il tuo agente*. . Un **host di funzionalità** riguarda *dove risiedono i dati del tuo
> agente*.

| Aspetto | Agente ospitato | Host di funzionalità |
|---------|--------------|-----------------|
| Calcolo / scalabilità / identità | ✅ Forniti | — |
| Osservabilità / tracciamento | ✅ Fornita | — |
| Gestione delle sessioni di conversazioni e thread | ✅ Fornita | Reindirizza *la posizione di archiviazione* |
| Dove viene archiviata la cronologia delle conversazioni | Gestita da Microsoft per impostazione predefinita | Il tuo Azure Cosmos DB |
| Dove vengono archiviati i file caricati | Gestita da Microsoft per impostazione predefinita | Il tuo Azure Storage Account |
| Dove vengono archiviati gli embedding vettoriali | Gestiti da Microsoft per impostazione predefinita | Il tuo Azure AI Search |
| Necessario per eseguire un agente? | Solo se scegli il tipo di agente ospitato | ❌ No — facoltativo |
| Necessario per la sovranità dei dati / Archiviazione propria? | ❌ Non basta da sola | ✅ Sì |

---

## 4. Configurazione di base o standard dell'agente

Foundry definisce le due configurazioni dei dati come **di base** e **standard** dell'agente.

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

### Quando mantenere la configurazione di base (nessun host di funzionalità)

- Sviluppo, prototipazione e test.
- Strumenti interni per i quali l'archiviazione gestita da Microsoft soddisfa i criteri di gestione dei dati.
- Vuoi il modo più rapido per ottenere un agente funzionante con il minimo di infrastruttura.

### Quando serve la configurazione standard (host di funzionalità)

- **Sovranità dei dati** — i dati supportati di Agent Service devono rimanere nella sottoscrizione Azure e nell'area/geografica prescelta.
- **Controllo della sicurezza** — devi usare i tuoi account di archiviazione, database e servizi di ricerca.
- **Conformità** — hai requisiti normativi o organizzativi relativi alla posizione dei dati.

La rete privata da sola non richiede la configurazione standard. Sia la configurazione di base sia quella standard supportano
reti virtuali proprie; la configurazione standard colloca inoltre i dati supportati dell'agente nelle tue risorse.

> **Raccomandazione di Microsoft:** usa *account* e progetti Foundry separati/per la configurazione standard rispetto a quella di
> base. Le definizioni degli agenti, i file, le conversazioni e gli archivi vettoriali esistenti **non vengono
> migrati** quando cambi archiviazione. Non fare esperimenti sul progetto funzionante della Lezione 4.

---

## 5. Funzionamento degli host di funzionalità

Un **host di funzionalità** è una sottorisorsa che configuri a **due ambiti:**: account **Foundry**
e progetto **Foundry.**. Indica ad Agent Service dove archiviare ed elaborare i dati dell'agente:
cronologia delle conversazioni, file caricati e archivi vettoriali.

Le due regole più importanti sono:

1. **Account prima del progetto.** Non puoi creare un host di funzionalità a livello di progetto se non esiste già un host di funzionalità
   a livello di account.
2. **La configurazione non viene ereditata.** Agent Service legge effettivamente l'host di funzionalità del **progetto** per stabilire quali risorse di archiviazione,
   conversazione/e/vettoriali utilizzare. Le
   connessioni *a livello di account non vengono* utilizzate automaticamente dal progetto: l'host di funzionalità del progetto deve
   farvi riferimento in modo esplicito.

### Connessioni necessarie per la configurazione standard

Gli host di funzionalità fanno riferimento alle **connessioni** (create nell'account Foundry o nel/progetto) che puntano alle
tue risorse Azure:

| Proprietà dell'host di funzionalità | Contenuto archiviato | Risorsa Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definizioni degli agenti e cronologia delle conversazioni | Azure Cosmos DB |
| `storageConnections` | File caricati / archiviazione blob | Azure Storage Account |
| `vectorStoreConnections` | Embedding vettoriali per il recupero/ricerca | Azure AI Search |
| `aiServicesConnections` *(facoltativo)* | Distribuzioni dei tuoi modelli | Azure OpenAI |

Ogni connessione deve includere `authType`, `category`, `target` (l'endpoint del servizio **URL**, non l'
ID risorsa)e `metadata.ResourceId` (l'ID completo della risorsa Azure) compilati, altrimenti Agent Service
non può risolvere la risorsa in fase di esecuzione.

### Configurazione degli host di funzionalità (nel piano di controllo)

Per un nuovo ambiente di test, usa il [modello Bicep di Microsoft per la configurazione standard](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Esegue il provisioning o connette i servizi di archiviazione, configura le connessioni e le assegnazioni di ruolo
e crea gli host di funzionalità nell'ordine richiesto. Esamina i parametri del modello **prima di**
distribuirlo: seleziona la `gpt-5.1` versione e la capacità del modello supportate per la tua area, anziché
accettare un modello predefinito, e verifica le risorse di telemetria facoltative. Potrebbero comportare costi
anche se nessuno invoca l'agente. Usa la configurazione di [rete privata](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
anziché il modello di rete pubblica, quando necessario.

Le seguenti **Azure Resource Manager** richieste illustrano soltanto i due host di funzionalità
risorse; non **creano** i servizi di supporto, le autorizzazioni o le connessioni. Per prima cosa
crea l'host di funzionalità dell' **account** e attendi che il provisioning venga completato correttamente:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Quindi crea l'host di funzionalità del **progetto** che fa riferimento alle tue connessioni:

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
> - **L'eliminazione è distruttiva.** L'eliminazione di un host di funzionalità rimuove l'accesso degli agenti ai file, alle
>   conversazioni e agli archivi vettoriali a cui era collegato.

### Verifica che funzioni

Dopo la configurazione, esegui una conversazione di prova e verifica che:

- Le conversazioni compaiano in **Azure Cosmos DB**.
- I file caricati compaiano nell'account **Azure Storage**.
- I dati vettoriali compaiano nell'indice **Azure AI Search**.

---

## 6. Gestione della memoria e del contesto

La «gestione delle sessioni» (una funzionalità di Hosted Agent) e «dove vengono archiviati i thread» (una questione relativa a Capability Host
si combinano per fornire all'agente) la **memoria**:

- Una **conversazione** di Foundry contiene elementi di chat ordinati. In alternativa, l'API Responses può
  concatenare le chiamate tramite `previous_response_id`, come nei test smoke della lezione 4. Non è la
  stessa cosa che archiviare uno stato di processo arbitrario o ricordare tutte le chat precedenti.
- Nella **configurazione basic**, lo stato della/conversazione del thread risiede nell'archiviazione gestita da Microsoft.
- Nella **configurazione standard**, lo stesso stato viene reso persistente in **Azure Cosmos DB** tramite
  `threadStorageConnections` — ottenendo una cronologia delle conversazioni durevole, consultabile e sovrana.

Il **thread ChatKit** della lezione 4 è un record separato nel database SQLite del backend. I suoi
elementi recenti vengono riprodotti alla richiesta successiva. Un Capability Host non **sposta** quel
database, le tracce, il traffico MCP o i dati degli strumenti esterni in Cosmos DB. Tieni conto separatamente di queste copie
quando definisci i criteri di conservazione, accesso ed eliminazione.

**Memoria a lungo termine (anteprima).** Una conversazione ricorda una chat. Per ricordare le informazioni di un utente
tra conversazioni diverse, usa un archivio di memoria di Foundry, illustrato nella
[lezione 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Lista di controllo per governance e sicurezza

Usa questa lista di controllo quando promuovi un agente ospitato dal prototipo alla produzione:

- [ ] **Documenta il tipo di agente e la scelta del runtime;** non usare in produzione runtime in anteprima come il
      framework Microsoft Copilot **(in anteprima)** in Foundry.
- [ ] **Scegli tra configurazione basic e standard** usando le domande della §4 e documenta la decisione.
- [ ] **Sovranità dei dati:** se necessaria, configura i Capability Host in modo che la cronologia delle conversazioni
      (Cosmos DB)i file (Storage)e i vettori (AI Search) rimangano nella regione/della tua sottoscrizione.
- [ ] **Rete privata:** scegli una configurazione di rete virtuale BYO supportata per la configurazione basic o
      standard e verifica le dipendenze in uscita, anziché presumere che tutto il traffico degli strumenti rimanga
      all'interno della tua rete.
- [ ] **RBAC:** concedi i privilegi minimi. Per creare Capability Host serve il ruolo **Contributor** nell'account
      Foundry; per assegnare l'accesso alle risorse Azure serve il ruolo **User Access Administrator**
      oppure **Owner**.
- [ ] **Governance degli strumenti MCP ospitati:** esamina ogni server MCP che l'agente può chiamare e imposta una
      **modalità di approvazione** (vedi §8). Non esporre mai a un agente di produzione uno strumento esterno non esaminato.
- [ ] **Osservabilità:** verifica che la tracciatura/e la telemetria siano attive (lezione 3) per poter controllare le chiamate agli strumenti.
- [ ] **Costi:** Le risorse BYO (Cosmos DB, AI Search, Storage) vengono addebitate alla *tua* sottoscrizione —
      dimensionale e monitora. La configurazione basic include l'archiviazione nel servizio gestito.

---

## 8. Strumenti MCP ospitati e flussi di approvazione

L'agente per l'onboarding degli sviluppatori della lezione 4 usa già uno **strumento MCP ospitato** — il server MCP di
[Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — aggiunto con:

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

- **`approval_mode`** — determina se chi effettua la chiamata deve/approvare ogni invocazione dello strumento.
  - `never_require` è pratico per un server affidabile e di sola lettura come Microsoft Learn.
  - Per i server che possono **scrivere** o accedere a sistemi sensibili, richiedi l'approvazione affinché la chiamata venga
    esaminata prima dell'esecuzione. Questo è il tuo **flusso di approvazione**.
- **Inserimento dei server in una lista consentita** — collega solo server MCP che hai esaminato e di cui ti fidi. Considera un URL MCP
  come qualsiasi altra dipendenza di produzione.

> **Esercizio di progettazione:** modifica sulla carta i criteri in `always_require`. Dove mostreresti
> il nome e gli argomenti dello strumento, autenticheresti il revisore e invieresti la sua approvazione o il rifiuto
> all'agente? L'adattatore ChatKit solo testuale della lezione 4 non **implementa** questo ciclo di andata e ritorno;
> modificare solo il flag non crea un'interfaccia di conferma.

---

## Verifiche effettuate

Verificato il 10 dicembre 2026 con `azd` 1.40.2 e `azure.ai.agents` 1.3.1 su un progetto
Microsoft Foundry temporaneo, usando l'agente della lezione 4.

- **Eseguito in ambiente reale:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` e `delete --force`.
- **Esegui in ambiente reale tramite SDK, non CLI:** la creazione, l'elenco e la visualizzazione di una sessione. La latenza di accesso sulla
  macchina di `azd ai agent sessions create`, `list` test ha fatto sì che le chiamate equivalenti a `show` e
  fallissero in modo intermittente; di conseguenza, [i comandi esatti in](#operate-a-deployed-hosted-agent) Gestire un agente ospitato distribuito
  non sono (stati verificati in ambiente reale per questi tre sottocomandi).
- **sono però presenti nella guida della CLI:** Non eseguito (una configurazione standard con Capability Host)sezioni da 3 a 5
  , archiviazione BYO e lista di controllo per la governance. Considera queste sezioni come indicazioni progettuali e verifica ogni comando nella pagina Learn collegata
  prima di eseguirlo nel tuo ambiente.

---

## Esercizi pratici

1. **Classifica uno scenario.** Per ciascuno dei seguenti casi, scegli la configurazione *basic* oppure *standard* e motiva la scelta:
   (a) una demo per un hackathon, (b) un assistente per l'onboarding in ambito sanitario che gestisce dati personali, (c) un bot FAQ
   interno, (d) un agente bancario che deve mantenere tutti i dati nella regione.
2. **Mappa l'archiviazione.** Per l'agente della lezione 4, indica quale proprietà dell'host di funzionalità archivierebbe
   la sua (a) cronologia chat, (b) i file dei dipendenti caricati, (c) gli embedding vettoriali.
3. **Progetta un flusso di approvazione.** Aggiungi all'agente un ipotetico strumento MCP «crea ticket Jira».
   Quale `approval_mode` useresti e perché?
4. **Compromesso sui costi.** Scrivi due o tre frasi sulle implicazioni di costo del passaggio dalla configurazione basic
   a quella standard per un agente con traffico elevato.
5. **Classifica uno scenario: agente prompt, agente prompt + framework Copilot o agente ospitato.**
   Scegli per (a) una FAQ che usa strumenti di ricerca supportati, (b) un esperimento disponibile solo in anteprima che analizza
   file con competenze e comandi shell e (c) un flusso di onboarding in produzione con middleware personalizzato, approvazioni e passaggi a specialisti. Spiega chi gestisce l'orchestrazione e perché il
   framework Microsoft Copilot
   in anteprima **(in Foundry non è una scelta adatta alla produzione.)** Risorse

---

## Modello Bicep e prerequisiti per la configurazione standard

- [Capability Host — Microsoft Foundry](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Configurazione standard degli agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [prontezza aziendale integrata (Usa risorse proprie)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Configura l'ambiente dell'agente](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [basic o standard (Configura la rete privata per Foundry Agent Service)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Aggiungi una connessione al progetto](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Server MCP Microsoft Learn](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Model Context Protocol](https://learn.microsoft.com/training/support/mcp)
- [Panoramica di Foundry Agent Service](https://modelcontextprotocol.io/)
- [Agenti prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Usa il framework Microsoft Copilot con gli agenti prompt](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [anteprima (Annuncio del framework Microsoft Copilot e resilienza degli agenti ospitati)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Agenti basati sul framework Microsoft Copilot in Copilot Studio](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Confronto tra agenti dichiarativi e con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Resilienza per agenti ospitati di lunga durata](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Opzioni di rete per Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Agente ospitato nel proprio cluster AKS](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [anteprima (— vedi)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) lezione 8 [Framework in Copilot Studio](../lesson-8-hosted-agents-on-aks/README.md)
- [Passa al framework Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [anteprima (Pulizia)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Se hai effettuato il provisioning di un ambiente di laboratorio dedicato, esamina le risorse ed elimina il gruppo di risorse:** del laboratorio al termine. Eliminare solo l'agente non interrompe la fatturazione delle risorse BYO di
ricerca, database, archiviazione o monitoraggio. Non eliminare le risorse condivise.
Precedente

**Lezione 4 — Distribuzione degli agenti:** [Successiva](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Lezione 6 — Strumenti Microsoft:** [Lezione 6 — Strumenti Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->