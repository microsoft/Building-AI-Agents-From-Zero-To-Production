# Sviluppo di agenti — Lezione 2

Nella Lezione 1 hai associato le domande di onboarding agli strumenti. Qui configurerai il tuo primo agente locale, verificherai una risposta confrontandola con la directory dei dipendenti e vedrai come un coordinatore inoltra una richiesta a uno specialista.

## Strumenti e istruzioni per la configurazione

### Microsoft Foundry

Gli esempi vengono eseguiti nel tuo processo Python e usano [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) per l'inferenza dei modelli e gli strumenti ospitati. Aprire la relativa DevUI non distribuisce un agente. L'invio di messaggi e l'archiviazione di file possono comportare costi.

### Modelli OpenAI

Gli esempi di codice degli agenti in questo corso sono configurati per usare modelli OpenAI tramite [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Segui le istruzioni in [Configurare le risorse di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) per distribuire `gpt-5.1` per la chat. Per le richieste di programmazione, distribuisci anche `gpt-5-codex` nello stesso progetto. Annota i **nomi delle distribuzioni**, che non devono necessariamente coincidere con i nomi dei modelli.

### Microsoft Agent Framework

Come accennato in precedenza, useremo [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) sia per creare sia per orchestrare i nostri agenti IA.

Dalla radice del repository, crea un ambiente virtuale con **Python 3.12 o versioni successive** e attivalo. Poi installa i pacchetti del corso con versioni bloccate:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Esegui l'autenticazione con Azure

Gli agenti eseguono l'autenticazione a Microsoft Foundry usando le tue credenziali dell'interfaccia della riga di comando di Azure
(`AzureCliCredential`), quindi devi accedere prima di eseguire qualsiasi esempio:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Assicurati che il tuo account disponga del ruolo **Foundry User** nel progetto Foundry, in modo da poter creare
e testare gli agenti. In precedenza questo ruolo si chiamava **Azure AI User**; il relativo ID ruolo e le autorizzazioni principali
non sono cambiati. Vedi [Controllo degli accessi in base al ruolo di Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
se durante la distribuzione della nuova denominazione il portale mostra ancora il nome precedente.

### Configurare le variabili .env

Per eseguire gli esempi di codice di questo corso, dovrai creare un `.env` file nella directory radice di questo progetto. 

Per semplificare, puoi copiare il file fornito `.env.example` file:

```bash
cp .env.example .env
``` 

Compila queste impostazioni di distribuzione:

| Variabile | Descrizione | Dove trovarla |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Endpoint del progetto **Foundry** che termina con `/api/projects/<project>` | Portale Foundry → il tuo progetto → **Panoramica** → *Endpoint* |
| `FOUNDRY_MODEL` | Il nome della distribuzione del modello usata dagli agenti (ad esempio `gpt-5.1`) | Portale Foundry → **Modelli + endpoint** |
| `FOUNDRY_CODING_MODEL` | Distribuzione usata per la programmazione (il valore predefinito è `gpt-5-codex`) | Stesso progetto → **Modelli + endpoint** |

### Creare l'archivio vettoriale dei dipendenti

L'agente per i dipendenti, il flusso di lavoro di passaggio e la Lezione 3 cercano informazioni in una directory dei dipendenti archiviata in un
archivio vettoriale **di Microsoft Foundry**. Crealo una sola volta e copia l'ID che stampa nel tuo `.env`
come `VECTOR_STORE_ID` (esegui dalla radice del repository, in modo che carichi il tuo `.env`):

```bash
python setup_vector_store.py
```

Entrambi i metodi di configurazione caricano lo stesso [`data/employees.md`](../data/employees.md) in un nuovo archivio; eseguine solo uno. Se usi un account di archiviazione personale, verifica le [autorizzazioni di ricerca file](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluso il ruolo **Storage Blob Data Contributor** per i caricamenti.

### Eseguire un esempio

Ogni agente esegue la propria DevUI locale. Per esempio:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Apri `http://localhost:8090`. Se DevUI richiede un token bearer, incolla il **token DevUI locale** dal terminale, non le credenziali Azure o GitHub. Prova «Chi gestisce il team di AI Engineering?» e verifica la risposta confrontandola con [`data/employees.md`](../data/employees.md). Arresta il server con Ctrl+C. Riutilizza l'archivio vettoriale per la Lezione 3; al termine del corso, rimuovilo insieme al file caricato dal progetto.

## Gli agenti di questa lezione

Ogni esempio è un agente autonomo creato con Microsoft Agent Framework. Insieme
implementano gli scenari progettati nella [Lezione 1](../lesson-1-agent-design/README.md):

| Esempio | Scenario della Lezione 1 | Strumento usato | Porta |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Ricerca dipendenti | Hosted di Foundry **ricerca file** su un archivio vettoriale | 8090 |
| `task-recommendation-agent.py` | Scenario 2 — Raccomandazione di attività | **server MCP di GitHub** server (strumento MCP ospitato) | 8095 |
| `azure-learning-agent.py` | Scenario 3 — Assistente di programmazione (ricerca) | **server MCP di Microsoft Learn** server (strumento MCP ospitato) | 8092 |
| `coding-agent.py` | Scenario 3 — Assistente di programmazione (programmazione) | Modello di programmazione direttamente; nessuno strumento Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente di supporto | Learn MCP + ragionamento | 8091 |
| `agent-orchestration.py` | Instrada le domande su persone, apprendimento e programmazione (non chiama GitHub) | orchestrazione **multiagente** con passaggio | 8094 |

Per provare un passaggio, avvia `python lesson-2-agent-development/agent-orchestration.py` e apri la porta 8094. Chiedi «Mostrami un esempio Python di una funzione di Azure attivata tramite HTTP». Verifica che il triage passi la richiesta all'agente di apprendimento per la documentazione e poi all'agente di programmazione per uno snippet. Esamina il codice generato prima di eseguirlo.

> **Nota sull'agente di raccomandazione di attività.** `task-recommendation-agent.py` richiede un
> `GITHUB_PERSONAL_ACCESS_TOKEN` nel tuo `.env` (creane uno all'indirizzo
> <https://github.com/settings/personal-access-tokens/new>). Legge i
> commit recenti di GitHub e i problemi aperti nel repository specificato. Usa un token con autorizzazioni granulari e di breve durata,
> con accesso in sola lettura a **Contents** e **Issues** solo per i repository desiderati.
> L'agente inoltra il token a GitHub tramite Foundry. Non incollarlo in DevUI.

Per confrontare questi agenti eseguiti nel processo con una risorsa con versione in Foundry, passa agli esempi di [agente con prompt salvato e harness Microsoft Copilot](./saved-agents/README.md). Per consentire a un utente di parlare con un agente invece di digitare, vedi [Lezione 11: agenti vocali](../lesson-11-voice-agents/README.md).

## Risorse

- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti con prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare l'harness Microsoft Copilot con gli agenti con prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell'harness Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull'harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronto tra agenti dichiarativi e ad motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controllo degli accessi in base al ruolo in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->