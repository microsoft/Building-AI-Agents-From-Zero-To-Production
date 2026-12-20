# Lezione 14: Memoria a lungo termine e competenze riutilizzabili per gli agenti Foundry (anteprima)

> **Stato: anteprima. Informazioni aggiornate al 10 dicembre 2026.** Gli archivi di memoria, lo strumento di ricerca della memoria, le competenze Foundry
> e l'harness Microsoft Copilot sono tutte funzionalità in anteprima. Nomi, limiti e aree geografiche possono
> cambiare. Consulta le [Condizioni supplementari per l'utilizzo delle anteprime di Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Cosa imparerai

- In che modo un **archivio di memoria** conserva informazioni su un utente tra una conversazione e l'altra e in che modo differisce dall'archiviazione delle
  conversazioni in [Lezione 5](../lesson-5-hosted-agents-production/README.md).
- Come definire l'ambito della memoria per utente, collegarla a un agente con lo strumento di ricerca della memoria ed eliminare le memorie di un
  utente.
- Come creare una **competenza** (un `SKILL.md` pacchetto)con versione, pubblicare la versione 2 e collegare una versione bloccata
  a un agente.
- In che modo le competenze differiscono dagli strumenti e dai server MCP regolati nella [Lezione 6](../lesson-6-toolbox/README.md).

## Prerequisiti

| Requisito | Dettagli |
|------|--------|
| Progetto Foundry | Progetto Microsoft Foundry in un'area che supporta la memoria (e l'harness Copilot per la fase di collegamento della competenza). Consulta le pagine Learn in [Fonti](#sources). |
| Ruolo | Foundry User nel progetto |
| Modello di chat | Una `gpt-5.1` distribuzione (`FOUNDRY_MODEL`) |
| Modello di embedding | Una distribuzione di embedding nello stesso progetto (`MEMORY_EMBEDDING_MODEL`). L'esempio di Learn usa `text-embedding-3-small`. Verifica il calendario di ritiro dei modelli prima di scegliere. |
| Strumenti | Python 3.12+, Azure CLI con accesso effettuato (`az login`), `azd` 1.40.2 o versione successiva con l'estensione `azure.ai.skills` 1.0.1 |
| Pacchetti | `pip install -r requirements.txt` (usa `azure-ai-projects` 2.11.0) |
| Costi | La distribuzione di embedding, le chiamate al modello e l'estrazione della memoria sono a pagamento. Mantieni ridotta la capacità e pulisci al termine. |

## 1. Concetti

### Memoria e cronologia delle conversazioni

| | Archiviazione delle conversazioni (Lezione 5) | Archivio di memoria (questa lezione, anteprima) | Cronologia archiviata autonomamente |
|---|---|---|---|
| Contiene | Ogni turno di una conversazione | Informazioni utente distillate, riepiloghi e istruzioni apprese | Ciò che progetti |
| Durata | Una conversazione | Tra conversazioni, indicizzata per `scope` | Finché non la elimini |
| Estrazione | Nessuna (riproduzione) | Gestita automaticamente da un modello di chat, poi incorporata per la ricerca | La scrivi tu |
| Richiede | Un ID conversazione | Modello di chat, modello di embedding, ambito per utente | Un database e codice di recupero |
| Eliminazione | Elimina la conversazione | `delete_scope` per un utente oppure elimina l'archivio | Il tuo codice |

Usa la memoria per le informazioni che l'agente ha *appreso* su una persona. Usa Foundry IQ o AI Search per le conoscenze aziendali selezionate
e la ricerca nei file per i documenti dell'utente.

### Competenze, strumenti e MCP

| | Strumento o server MCP ([Lezione 6](../lesson-6-toolbox/README.md)) | Competenza (questa lezione, anteprima) |
|---|---|---|
| Che cos'è | Un endpoint richiamabile che *esegue* un'attività | Una cartella con un `SKILL.md` che indica al modello *come* eseguire un'attività |
| Controllo delle versioni | Versioni della cassetta degli strumenti | Versioni immutabili delle competenze più un'impostazione predefinita modificabile |
| Esegue codice | Sì, sul server | No, sono istruzioni (più eventuali file di riferimento) |

Una competenza può essere bloccata in un agente prompt che usa l'harness Microsoft Copilot (anteprima), collegata a
una cassetta degli strumenti o scaricata in un progetto agente.

## 2. Memoria

### Creare la distribuzione di embedding

Un archivio di memoria richiede una distribuzione di embedding. Creane una nel tuo account Foundry (le distribuzioni sono associate
all'account, non alla sottoscrizione). La capacità 1 è sufficiente per questa lezione. Se `Standard` non è disponibile
nella tua area, usa `GlobalStandard`.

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

Copia `.env.example`, compilalo ed esportalo. Esempio per una sessione:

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

`setup` crea l'archivio di memoria (`MemoryStoreDefaultDefinition` con i modelli di chat ed embedding,
profilo utente e riepilogo chat abilitati) e un agente prompt con `MemorySearchPreviewTool`. L'ambito dello strumento
è `{{$userId}}`, che Foundry compila usando l'intestazione `x-memory-user-id` inviata a ogni chiamata.

`demo` esegue tre conversazioni:

1. Alice dice di essere vegetariana, che le piace il caffè tostato scuro e che lavora con Python.
2. Lo script attende **una volta** (predefinito 70 s) perché l'estrazione è asincrona e limitata da
   `update_delay`.
3. Una conversazione completamente nuova per Alice chiede cosa ordinare. L'agente ricorda le sue informazioni.
4. Una nuova conversazione per Bob pone la stessa domanda. L'agente non sa nulla di lui.

Output osservato (abbreviato):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Esaminare ed eliminare le memorie di un utente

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

I cinque elementi includevano informazioni del profilo, un riepilogo chat e due *procedurali* elementi (apprese
istruzioni). La memoria procedurale è attiva per impostazione predefinita, quindi aspettati più delle sole informazioni che hai inserito.

### Privacy e sicurezza

- Gli archivi di memoria contengono dati personali. Informa gli utenti su cosa viene conservato e fornisci loro un modo per eliminarlo
  (`delete_scope` per utente; l'eliminazione dell'archivio è irreversibile).
- Usa `user_profile_details` per escludere i dati sensibili e `default_ttl_seconds` (impostato alla creazione)
  per la scadenza automatica.
- La memoria può essere avvelenata tramite prompt injection. Usa Content Safety ed esegui test avversariali.
- Limiti: 100 ambiti per archivio e 10.000 memorie per ambito. Non supportato con una VNet.

## 3. Competenze

Le due versioni della competenza in questa cartella sono `skills/dev-onboarding/v1` e `v2`. La versione 2 aggiunge un passaggio obbligatorio di
formazione sulla sicurezza. Ogni cartella contiene un `SKILL.md` con `name` e `description` front
matter (entrambi senza virgolette; il nome usa lettere minuscole, cifre e trattini, massimo 64 caratteri).

### Con azd

Il gruppo di comandi è `azd ai skill` (singolare). Il front matter `name` deve corrispondere al nome della competenza,
quindi usa una copia della cartella il cui `name` corrisponde alla competenza che crei.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` non modifica mai una versione esistente; crea quella successiva. `--set-default-version` imposta l'
impostazione predefinita per il ripristino.

### Con l'SDK

`manage_skill.py` usa `project.beta.skills`. Comprimi la cartella (con `SKILL.md` nella
radice)dell'archivio, verifica il nome e caricala.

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

Il caricamento di una versione l'ha anche impostata come predefinita; esegui `default` quando vuoi ripristinare la versione precedente.

### Collegare a un agente e porre una domanda

Il collegamento richiede un'area e un progetto che supportino l'harness Microsoft Copilot (anteprima). Blocca una
versione, così l'agente non cambia quando cambia l'impostazione predefinita:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

La risposta ha seguito la lista di controllo della competenza, incluso il passaggio di sicurezza della versione 2. Gli agenti harness sono
raggiungibili solo tramite il proprio endpoint agente e richiedono una conversazione a ogni chiamata, gestita da
`ask` .

## 4. Pulizia

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Elimina l'agente competenza con l'API agents (`force`), quindi elimina la distribuzione di embedding:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Risoluzione dei problemi

| Sintomo | Soluzione |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Usa `--sku-name GlobalStandard`. |
| La seconda sessione di Alice non richiama le informazioni | L'estrazione è asincrona. Attendi più a lungo di `MEMORY_UPDATE_DELAY`oppure aumenta `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` non riesce con un errore di autenticazione | azd gestisce autonomamente l'accesso: esegui `azd auth login`. Lo script SDK usa `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Usa `get_openai_client(agent_name=...)` come `manage_skill.py ask` fa anche. |
| `conversation parameter is required` | Crea prima una conversazione e passane l'ID. |
| Caricamento della competenza rifiutato | Senza virgolette `name` e `description`, il nome deve corrispondere al nome della competenza, massimo 512 file. |

## Cosa è stato convalidato

**Verificato dal vivo (10 dicembre 2026, progetto temporaneo, Stati Uniti centro-settentrionali):** creazione della distribuzione di embedding,
archivio di memoria e agente; richiamo tra conversazioni per un utente e isolamento per un altro;
`search_memories`, `delete_scope`, eliminazione dell'archivio e dell'agente; creazione della competenza SDK, seconda versione, elenco delle
versioni, cambio dell'impostazione predefinita, collegamento a un agente harness Copilot, una `ask`e eliminazione della distribuzione di embedding
.

**Non verificato dal vivo:** i `azd ai skill` comandi (l'autenticazione azd non è riuscita nell'ambiente di test
quindi sono stati verificati offline solo consultando la guida della CLI), `azd ai skill download`, e
il collegamento di una competenza a una cassetta degli strumenti.

**Verifiche offline:** `tests/test_memory_and_skills.py` controlla il front matter e le versioni della competenza, i comandi
README e gli helper di esempio, senza rete.

## Fonti

- [Memoria in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Creare e usare la memoria](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Competenze](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Usare strumenti e competenze con l'harness Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Calendario di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formato Agent Skills](https://agentskills.io)

## Passaggi successivi

Torna a [Lezione 5](../lesson-5-hosted-agents-production/README.md) per l'archiviazione delle conversazioni, oppure
vai [Lezione 6](../lesson-6-toolbox/README.md) per governare gli strumenti e collegare competenze a una cassetta degli strumenti.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->