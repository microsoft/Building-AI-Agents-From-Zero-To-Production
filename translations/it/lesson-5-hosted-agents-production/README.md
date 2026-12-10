# Lezione 5: Agenti ospitati in produzione — archiviazione, memoria e governance

Nella [Lezione 4](../lesson-4-agentdeployment/README.md) hai distribuito l'agente di onboarding per sviluppatori
come **Hosted Agent di Microsoft Foundry** e gli hai anteposto un frontend ChatKit. Quella
lezione ha risposto alla domanda *"come si distribuisce un agente?"*. Questa lezione risponde alle domande successive
in un'azienda: **Dove vengono archiviati i dati del mio agente? Chi li controlla? Come posso soddisfare i requisiti di conformità,
rete e governance?**

L'idea più importante di questa lezione è la differenza tra un **Hosted Agent** e un
**Capability Host** — due concetti facili da confondere, ma che risolvono problemi completamente diversi
.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Spiegare cosa offre un **Hosted Agent** e cosa comporta (l'esecuzione gestita da Microsoft) e cosa **non**.
- Spiegare cos'è un **Capability Host** e quando è esattamente necessario.
- Scegliere tra **configurazione di base dell'agente** (archiviazione gestita da Microsoft) e **configurazione standard dell'agente**
  (risorse Azure di proprietà del cliente).
- Capire come vengono salvati **la cronologia delle conversazioni, i caricamenti di file e gli archivi vettoriali** e come
  reindirizzarli a Azure Cosmos DB, Azure Storage e Azure AI Search di tua proprietà.
- Applicare controlli di governance: sovranità dei dati, rete privata e **approvazione degli strumenti MCP ospitati**.

---

## Prerequisiti

1. Hai completato la [Lezione 4](../lesson-4-agentdeployment/README.md) — hai distribuito un agente ospitato.
2. Un progetto **Microsoft Foundry** e un account Azure con autorizzazioni per creare risorse
   (Cosmos DB, Storage, Azure AI Search) e assegnare ruoli nella sottoscrizione/e nel gruppo di risorse.
3. **Azure CLI** autenticato: `az login` (e `az account set --subscription <id>` se hai
   più di una sottoscrizione).
4. **Azure Developer CLI** (`azd`) installato — usato per il flusso di provisioning della configurazione standard.
5. **Python 3.12+** con le dipendenze del corso installate (`pip install -r ../requirements.txt`).
6. Una distribuzione di modello attuale e non ritirata (ad esempio `gpt-5.1`). Evita GPT-4o ritirato / e GPT-4.1.

> Questa lezione è per lo più concettuale e incentrata sul piano di controllo. Puoi leggerla tutta senza
> effettuare il provisioning di nulla, poi svolgere gli esercizi pratici quando sei pronto a configurare una
> configurazione standard.

---

## 1. Hosted Agent: cosa gestisce Foundry per te

Un **Hosted Agent** è un agente il cui *ambiente di esecuzione* è interamente gestito da Microsoft
Agent Service di Foundry. Quando distribuisci un Hosted Agent (come hai fatto nella Lezione 4), Foundry fornisce:

- **Risorse di calcolo** — l'ambiente di runtime che esegue il codice e gli strumenti dell'agente.
- **Scalabilità** — le repliche aumentano o diminuiscono in base al carico (vedi `agent.yaml` `scale` nella Lezione 4).
- **Identità** — un'identità gestita per l'agente, che gli consente di autenticarsi ad Azure senza segreti.
- **Osservabilità** — tracce e telemetria (vedi la sezione sull'osservabilità della Lezione 3).
- **Gestione delle sessioni** — thread/e conversazioni, così le chat a più turni «ricordano» i turni precedenti.

> **Punto chiave:** Non **è** necessario configurare un Capability Host semplicemente per *eseguire* un Hosted
> Agent. Un agente ospitato funziona subito sull'infrastruttura gestita da Microsoft.

---

## 2. Hosted Agent e Capability Host a confronto

**Hosted Agent e Capability Host risolvono problemi diversi.**

**Gli Hosted Agent** forniscono l'ambiente di esecuzione gestito da Microsoft, incluse risorse di calcolo, scalabilità,
identità, osservabilità e gestione delle sessioni. Non **è** necessario un Capability Host solo per eseguire
un Hosted Agent.

**I Capability Host** sono necessari solo quando vuoi che Agent Service usi risorse **di proprietà del cliente
anziché l'archiviazione gestita da Microsoft. Se ti va bene l'archiviazione** gestita da Microsoft
, la ricerca vettoriale e la persistenza delle conversazioni predefinite, **non è richiesta alcuna
configurazione di Capability Host.**

Se la tua organizzazione richiede **sovranità dei dati, rete privata, controlli di conformità o
l'archiviazione nelle risorse Azure Cosmos DB, Azure Storage Account e Azure AI Search di tua proprietà**, allora
configuri i Capability Host per connettere Agent Service a tali risorse.

In una frase:

> Un **Hosted Agent** riguarda *dove viene eseguito il tuo agente*. Un **Capability Host** riguarda *dove risiedono i dati
> del tuo agente*.

| Aspetto | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Risorse di calcolo / scalabilità / identità | ✅ Fornite | — |
| Osservabilità / tracce | ✅ Fornita | — |
| Gestione delle sessioni di conversazione e dei thread | ✅ Fornita | Reindirizza *dove vengono archiviati* |
| Dove viene archiviata la cronologia delle conversazioni | Gestita da Microsoft per impostazione predefinita | Il tuo Azure Cosmos DB |
| Dove vengono archiviati i file caricati | Gestita da Microsoft per impostazione predefinita | Il tuo Azure Storage Account |
| Dove vengono archiviati gli embedding vettoriali | Gestita da Microsoft per impostazione predefinita | Il tuo Azure AI Search |
| Necessario per eseguire un agente? | ✅ Sì (è *l'* host dell'agente) | ❌ No — facoltativo |
| Necessario per la sovranità dei dati / Archiviazione BYO? | ❌ Non è sufficiente da sola | ✅ Sì |

---

## 3. Configurazione di base e standard dell'agente

Foundry descrive le due configurazioni dei dati come **di base** e **standard** per la configurazione dell'agente.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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
- Strumenti interni per cui l'archiviazione gestita da Microsoft soddisfa le tue politiche di gestione dei dati.
- Vuoi il percorso più rapido per avere un agente funzionante con la minima infrastruttura.

### Quando serve la configurazione standard (Capability Host)

- **Sovranità dei dati** — tutti i dati dell'agente devono rimanere nella tua sottoscrizione Azure e nella relativa/area geografica.
- **Controllo di sicurezza** — devi usare i tuoi account di archiviazione, database e servizi di ricerca.
- **Conformità** — hai requisiti normativi o organizzativi relativi alla posizione dei dati.
- **Rete privata** — il traffico deve rimanere all'interno della tua rete virtuale (rete virtuale BYO).

> **Raccomandazione di Microsoft:** usa *account Foundry* separati/e progetti per la configurazione standard rispetto a quella
> di base. Evita di mescolare i tipi di configurazione nello stesso account Foundry.

---

## 4. Come funzionano i Capability Host

Un **Capability Host** è una sotto-risorsa che configuri a **due livelli**: l'account **Foundry**
e il progetto **Foundry**. Indica ad Agent Service dove archiviare ed elaborare i dati dell'agente:
cronologia delle conversazioni, caricamenti di file e archivi vettoriali.

Ci sono due regole fondamentali:

1. **Prima l'account, poi il progetto.** Non puoi creare un Capability Host a livello di progetto a meno che non esista già un
   Capability Host a livello di account.
2. **La configurazione non viene ereditata.** Il **progetto** Capability Host è quello che Agent Service
   consulta effettivamente per decidere quali risorse di archiviazione,/conversazione e/vettoriali usare. Le connessioni a livello di account
   non vengono *utilizzate* automaticamente da un progetto: il Capability Host del progetto deve
   farvi riferimento in modo esplicito.

### Connessioni necessarie per una configurazione standard

I Capability Host fanno riferimento a **connessioni** (create nell'account/o nel progetto) Foundry,
che puntano alle tue risorse Azure:

| Proprietà del Capability Host | Contenuti archiviati | Risorsa Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definizioni degli agenti e cronologia delle conversazioni | Azure Cosmos DB |
| `storageConnections` | Caricamenti di file / archiviazione BLOB | Azure Storage Account |
| `vectorStoreConnections` | Embedding vettoriali per il recupero/ricerca | Azure AI Search |
| `aiServicesConnections` *(facoltativo)* | Distribuzioni dei tuoi modelli | Azure OpenAI |

Ogni connessione deve avere `authType`, `category`, `target` (l'URL dell'endpoint del servizio **completo**, non l'
ID risorsa), e deve essere `metadata.ResourceId` (compilato l'ID risorsa Azure completo) , altrimenti Agent Service
non può risolvere la risorsa durante l'esecuzione.

### Configurazione dei Capability Host (piano di controllo)

Attualmente i Capability Host vengono gestiti tramite **l'API REST di Azure Resource Manager** (al momento non esiste un
SDK per la gestione dei Capability Host). Per prima cosa crea il Capability Host a livello di **account** :

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Poi crea il Capability Host a livello di **progetto** che fa riferimento alle tue connessioni:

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
> - **Un Capability Host per ambito.** Un secondo host nello stesso ambito restituisce `409 Conflict`.
> - **Nessun aggiornamento.** Per modificare la configurazione devi **eliminare e ricreare** il Capability Host.
> - **L'eliminazione è irreversibile.** Eliminando un Capability Host, gli agenti perdono l'accesso ai file,
>   alle conversazioni e agli archivi vettoriali a cui puntava.

### Verifica che funzioni

Dopo la configurazione, esegui una conversazione di test e verifica che:

- le conversazioni compaiano nel **tuo Azure Cosmos DB**.
- i file caricati compaiano nel **tuo account Azure Storage**.
- i dati vettoriali compaiano nell'indice **di Azure AI Search**.

---

## 5. Gestione della memoria e del contesto

La «gestione delle sessioni» (è una funzionalità di Hosted Agent) e «dove vengono archiviati i thread» (è una questione di
Capability Host) insieme forniscono al tuo agente **memoria**:

- Un **thread** (di conversazione) contiene i turni ordinati di una chat. Le chiamate dei thread dell'API Responses sono collegate
  tramite `previous_response_id` (come hai visto nei test di verifica della Lezione 4).
- Con la **configurazione di base**, lo stato delle conversazioni dei thread/risiede nell'archiviazione gestita da Microsoft.
- Con la **configurazione standard**, lo stesso stato viene salvato in modo persistente nel **tuo Azure Cosmos DB** tramite
  `threadStorageConnections` — offrendoti una cronologia delle conversazioni durevole, consultabile e sotto la tua sovranità.

Questa è la differenza tra un agente che «ricorda durante una sessione» e un sistema aziendale
in cui ogni conversazione viene conservata entro il tuo perimetro di conformità.

---

## 6. Elenco di controllo per governance e sicurezza

Usa questo elenco quando promuovi un agente ospitato da prototipo a produzione:

- [ ] **Scegli tra configurazione di base e standard** usando le domande della §3: documenta la decisione.
- [ ] **Sovranità dei dati:** se necessaria, configura i Capability Host in modo che la cronologia delle conversazioni
      ((Cosmos DB)), i file ((Storage))e i dati vettoriali ((AI Search)) rimangano nella tua sottoscrizione/e nella relativa area geografica.
- [ ] **Rete privata:** per la configurazione standard, limita il traffico con Bring Your Own Virtual
      Network, in modo che i dati non possano uscire dalla tua rete (aiuta a prevenire l'esfiltrazione dei dati).
- [ ] **RBAC:** concedi i privilegi minimi. Per creare Capability Host è necessario il ruolo **Contributor** nell'account
      Foundry; per assegnare l'accesso alle tue risorse Azure è necessario il ruolo **User Access Administrator**
      oppure **Owner**.
- [ ] **Governance degli strumenti MCP ospitati:** esamina ogni server MCP che l'agente può chiamare e imposta una
      **modalità di approvazione** (vedi §7). Non esporre mai un agente di produzione a uno strumento esterno non verificato.
- [ ] **Osservabilità:** verifica che le tracce e la/telemetria siano attive (Lezione 3) così potrai controllare le chiamate agli strumenti.
- [ ] **Costi:** le risorse BYO (Cosmos DB, AI Search, Storage) vengono addebitate alla *tua* sottoscrizione:
      dimensionale e monitorale. Nella configurazione di base, l'archiviazione è inclusa nel servizio gestito.

---

## 7. Strumenti MCP ospitati e flussi di approvazione

L'agente di onboarding per sviluppatori della Lezione 4 usa già uno **strumento MCP ospitato** — il
[server MCP di Microsoft Learn](https://learn.microsoft.com/api/mcp) — aggiunto con:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Il **Model Context Protocol ((MCP))** è uno standard aperto che permette a un agente di individuare e chiamare
strumenti esterni tramite un'interfaccia uniforme. **Gli strumenti MCP ospitati** consentono a Foundry di chiamare un server MCP per conto
dell'agente. In produzione sono importanti due leve di governance:

- **`approval_mode`** — stabilisce se chi effettua la/chiamata deve approvare ogni invocazione dello strumento.
  - `never_require` È comodo per un server attendibile e di sola lettura come Microsoft Learn.
  - Per i server che possono **scrivere** o accedere a sistemi sensibili, richiedi l'approvazione affinché la chiamata venga
    esaminata prima dell'esecuzione. Questo è il tuo **flusso di approvazione**.
- **Elenco di server consentiti** — collega solo server MCP che hai verificato e di cui ti fidi. Tratta un
  URL MCP come qualsiasi altra dipendenza di produzione.

> **Prova:** a modificare l'agente della Lezione 4 impostando il suo `approval_mode` per richiedere l'approvazione, quindi ridistribuiscilo e
> osserva come ora le chiamate agli strumenti si interrompono per richiedere conferma prima di essere eseguite.

---

## Esercizi pratici

1. **Classifica uno scenario.** Per ciascuno di questi casi, decidi se usare la configurazione *di base* o *standard* e motiva la scelta:
   (a) una demo a un hackathon, (b) un assistente per l'onboarding in ambito sanitario che gestisce dati personali, (c) un bot interno per le
   domande frequenti, (d) un agente bancario che deve conservare tutti i dati nell'area geografica prevista.
2. **Mappa l'archiviazione.** Per l'agente della Lezione 4, indica quale proprietà del Capability Host archivierebbe
   i suoi dati: (a) cronologia delle chat, (b) file dei dipendenti caricati, (c) embedding vettoriali.
3. **Progetta un flusso di approvazione.** Aggiungi all'agente un ipotetico strumento MCP «crea ticket Jira».
   Cosa `approval_mode` useresti e perché?
4. **Compromesso sui costi.** Scrivi due o tre frasi sulle implicazioni in termini di costi del passaggio dalla configurazione di base
   a quella standard per un agente con traffico elevato.

---

## Risorse

- [Capability Host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Configurazione standard dell'agente (prontezza aziendale integrata)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Usa le tue risorse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Configura l'ambiente dell'agente (base vs standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Configura la rete privata per Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Aggiungi una connessione al progetto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Server MCP di Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Protocollo Model Context](https://modelcontextprotocol.io/)

---

**Precedente:** [Lezione 4 — Distribuzione dell'agente](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Successivo:** [Lezione 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->