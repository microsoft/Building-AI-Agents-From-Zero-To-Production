# Lezione 14: Memoria a lungo termine e competenze riutilizzabili per gli agenti Foundry (anteprima)

> **Stato: anteprima. Verificato in Learn il 10 dicembre 2026.** Gli archivi di memoria, lo strumento di ricerca della memoria, le competenze Foundry
> e l'harness Microsoft Copilot sono tutte funzionalità in anteprima. Nomi, limiti e aree geografiche possono
> cambiare. Consulta le [Condizioni supplementari per l'utilizzo delle anteprime di Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Cosa imparerai

- In che modo un **archivio di memoria** conserva informazioni su un utente tra una conversazione e l'altra e in cosa differisce dall'archiviazione delle
  conversazioni della [Lezione 5](../lesson-5-hosted-agents-production/README.md).
- Come definire l'ambito della memoria per utente, associarla a un agente con lo strumento di ricerca della memoria ed eliminare i ricordi di un
  utente.
- Come creare una **competenza** (un pacchetto `SKILL.md` con versione), pubblicare la versione 2 e associare a un agente una versione
  specifica.
- In cosa le competenze differiscono dagli strumenti e dai server MCP regolamentati nella [Lezione 6](../lesson-6-toolbox/README.md).

## Prerequisiti

| Requisito | Dettagli |
|------|--------|
| Progetto Foundry | Progetto Microsoft Foundry in un'area che supporta la memoria (e l'harness Copilot per il passaggio di associazione della competenza). Consulta le pagine Learn in [Fonti](#sources). |
| Ruolo | Foundry User nel progetto |
| Modello di chat | Una `gpt-5.1` distribuzione (`FOUNDRY_MODEL`) |
| Modello di embedding | Una distribuzione di embedding nello stesso progetto (`MEMORY_EMBEDDING_MODEL`). L'esempio di Learn usa `text-embedding-3-small`. Consulta il calendario di ritiro dei modelli prima di scegliere. |
| Strumenti | Python 3.12+, Azure CLI con accesso effettuato (`az login`), `azd` 1.40.2 o versione successiva con l'estensione `azure.ai.skills` 1.0.1 |
| Pacchetti | `pip install -r requirements.txt` (usa `azure-ai-projects` 2.11.0) |
| Costi | La distribuzione di embedding, le chiamate al modello e l'estrazione della memoria sono fatturate. Mantieni ridotta la capacità e pulisci tutto al termine. |

## 1. Concetti

### Memoria e cronologia delle conversazioni

| | Archiviazione delle conversazioni (Lezione 5) | Archivio di memoria (questa lezione, anteprima) | Cronologia archiviata autonomamente |
|---|---|---|---|
| Contiene | Ogni turno di una conversazione | Informazioni utente distillate, riepiloghi e istruzioni apprese | Quello che progetti |
| Durata | Una conversazione | Tra conversazioni, con chiave `scope` | Finché non lo elimini |
| Estrazione | Nessuna (riproduzione) | Eseguita automaticamente da un modello di chat, poi incorporata per la ricerca | La scrivi tu |
| Richiede | Un ID conversazione | Un modello di chat, un modello di embedding e un ambito per utente | Un database e codice di recupero |
| Eliminazione | Elimina la conversazione | `delete_scope` per un utente oppure elimina l'archivio | Il tuo codice |

Usa la memoria per le informazioni che l'agente ha *appreso* su una persona. Usa Foundry IQ o AI Search per le informazioni aziendali curate
e la ricerca nei file per i documenti personali dell'utente.

### Competenze, strumenti e MCP a confronto

| | Strumento o server MCP ([Lezione 6](../lesson-6-toolbox/README.md)) | Competenza (questa lezione, anteprima) |
|---|---|---|
| Che cos'è | Un endpoint richiamabile che *esegue* un'operazione | Una cartella con un file `SKILL.md` che spiega al modello *come* eseguire un'operazione |
| Gestione delle versioni | Versioni della toolbox | Versioni immutabili della competenza e un'impostazione predefinita modificabile |
| Esegue codice | Sì, sul server | No, contiene istruzioni (e file di riferimento facoltativi) |

Una competenza può essere fissata in un prompt agent che usa l'harness Microsoft Copilot (anteprima), associata a
una toolbox o scaricata in un progetto agente.

## 2. Memoria

### Creare la distribuzione di embedding

Un archivio di memoria richiede una distribuzione di embedding. Creane una nel tuo account Foundry (le distribuzioni risiedono nell'account
e non nella sottoscrizione). Per questa lezione è sufficiente una capacità pari a 1. Se `Standard` non è disponibile
nella tua area geografica, usa `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Impostare l'ambiente

Copia `.env.example`, compila i campi ed esporta le variabili. Ecco un esempio per una sessione:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Creare l'archivio e l'agente, quindi eseguire la demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` crea l'archivio di memoria (`MemoryStoreDefaultDefinition` con i modelli di chat e di embedding,
con il profilo utente e il riepilogo della chat abilitati) e un prompt agent con `MemorySearchPreviewTool`. L'ambito dello strumento
è `{{$userId}}`, che Foundry compila usando l'intestazione `x-memory-user-id` inviata a ogni chiamata.

`demo` esegue tre conversazioni:

1. Alice dice di essere vegetariana, di preferire il caffè tostato scuro e di lavorare con Python.
2. Lo script attende **una volta** (70 s per impostazione predefinita) perché l'estrazione è asincrona e soggetta a debounce da parte di
   `update_delay`.
3. Una conversazione completamente nuova con Alice chiede cosa ordinare. L'agente ricorda le sue informazioni.
4. Una nuova conversazione con Bob pone la stessa domanda. L'agente non sa nulla di lui.

Output osservato (abbreviato):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Esaminare ed eliminare i ricordi di un utente

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

I cinque elementi includevano informazioni del profilo, un riepilogo della chat e due *procedurali* elementi (istruzioni
apprese). La memoria procedurale è attiva per impostazione predefinita, quindi aspettati più delle sole informazioni inserite.

### Privacy e sicurezza

- Gli archivi di memoria contengono dati personali. Informa gli utenti sui dati conservati e consenti loro di eliminarli
  (`delete_scope` per utente; l'eliminazione dell'archivio è irreversibile).
- Usa `user_profile_details` per escludere i dati sensibili e `default_ttl_seconds` (impostato al momento della creazione)
  per la scadenza automatica.
- La memoria può essere avvelenata tramite prompt injection. Usa Content Safety ed esegui test avversari.
- Limiti: 100 ambiti per archivio e 10.000 ricordi per ambito. Non supportato con una VNet.

## 3. Competenze

Le due versioni della competenza in questa cartella sono `skills/dev-onboarding/v1` e `v2`. La versione 2 aggiunge un passaggio obbligatorio di formazione sulla sicurezza. Ogni cartella contiene un file
con `SKILL.md` e `name` front matter `description` con entrambi i valori non racchiusi tra virgolette; il nome deve contenere lettere minuscole, cifre e trattini, per un massimo di 64 caratteri
Con azd (Il gruppo di comandi è al singolare. Il front matter).

### deve corrispondere al nome della competenza,

quindi usa una copia della cartella il cui `azd ai skill` (corrisponde alla competenza che crei.)PowerShell `name` bash
non modifica mai una versione esistente: crea quella successiva. `name` sposta l'impostazione

**predefinita per il rollback.**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**Con l'SDK**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` usa `--set-default-version` . Comprimi la cartella in un file ZIP
con

### nella radice dell'archivio

`manage_skill.py` , verifica il nome e caricala. `project.beta.skills`Il caricamento di una versione la imposta anche come predefinita, quindi esegui (quando vuoi ripristinare una versione precedente. `SKILL.md` Associare a un agente e porre una domanda
L'associazione richiede un'area geografica e un progetto che supportino l'harness Microsoft Copilot)anteprima

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

. Fissa una `default` versione in modo che l'agente non cambi quando cambia quella predefinita:

### La risposta ha seguito la lista di controllo della competenza, compreso il passaggio sulla sicurezza della versione 2. Gli agenti harness sono

raggiungibili solo tramite il proprio endpoint agente e richiedono una conversazione a ogni chiamata, cosa che (gestisce.)4. Pulizia
Elimina l'agente della competenza con l'API agents

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

, quindi elimina la distribuzione di embedding:
PowerShell
`ask` bash

## Risoluzione dei problemi

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Sintomo (`force`)Soluzione

**Usa**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**La seconda sessione di Alice non richiama le informazioni**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## L'estrazione è asincrona. Attendi più a lungo di

| oppure aumenta | non riesce con un errore di autenticazione |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | azd mantiene un proprio accesso: esegui `--sku-name GlobalStandard`. |
| . Lo script SDK usa | Usa `MEMORY_UPDATE_DELAY`come `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` fa anche. | Crea prima una conversazione e passane l'ID. `azd auth login`Caricamento della competenza rifiutato `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Senza virgolette `get_openai_client(agent_name=...)` e `manage_skill.py ask` , il nome corrisponde a quello della competenza e sono consentiti al massimo 512 file. |
| `conversation parameter is required` | Cosa è stato convalidato |
| Verificato dal vivo | 10 dicembre 2026, progetto temporaneo, Stati Uniti centro-settentrionali `name` creazione della distribuzione di embedding, `description`archivio di memoria e agente; richiamo tra conversazioni per un utente e isolamento per un altro; |

## eliminazione di archivio e agente; creazione di una competenza con l'SDK, seconda versione, elenco delle

**versioni, modifica dell'impostazione predefinita, associazione a un agente harness Copilot, un (e l'eliminazione della distribuzione di embedding.):** Non verificato dal vivo
i
`search_memories`, `delete_scope`comandi
L'autenticazione azd non è riuscita nell'ambiente di test `ask`quindi sono stati verificati offline solo consultando la guida della CLI
e

**l'associazione di una competenza a una toolbox.:** Verifiche offline `azd ai skill` controlla il front matter e le versioni della competenza, i comandi del README (e gli helper di esempio, senza connessione di rete.
Fonti), `azd ai skill download`Memoria in Foundry Agent Service
Creare e usare la memoria

**Competenze:** `tests/test_memory_and_skills.py` Usare strumenti e competenze con l'harness Copilot
Calendario di ritiro dei modelli

## Formato Agent Skills

- [Passaggi successivi](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Torna a](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Lezione 5](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [per l'archiviazione delle conversazioni, oppure](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [vai a](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Lezione 6](https://agentskills.io)

## per gestire gli strumenti e associare competenze a una toolbox.

Go back to [Lesson 5](../lesson-5-hosted-agents-production/README.md) for conversation storage, or
to [Lesson 6](../lesson-6-toolbox/README.md) to govern tools and attach skills to a toolbox.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->