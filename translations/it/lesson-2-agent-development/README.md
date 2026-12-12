# Lezione 2 Sviluppo Agenti

Nella Lezione 1 hai associato le domande di onboarding agli strumenti. Qui configurerai il tuo primo agente locale, verificherai una risposta confrontandola con la directory dei dipendenti e vedrai come un coordinatore affida una richiesta a uno specialista.

## Strumenti e Istruzioni per la Configurazione

### Microsoft Foundry

Gli esempi vengono eseguiti nel tuo processo Python e utilizzano [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) per l'inferenza dei modelli e gli strumenti ospitati. Aprire la relativa DevUI non distribuisce un agente. L'invio di messaggi e l'archiviazione di file possono comportare costi.

### Modelli OpenAI

Gli esempi di codice degli agenti in questo corso sono configurati per usare i modelli OpenAI tramite [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Segui [Configura le risorse di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) per distribuire `gpt-5.1` per la chat. Per le richieste di programmazione, distribuisci anche `gpt-5-codex` nello stesso progetto. Annota i **nomi delle distribuzioni**, che non devono necessariamente coincidere con i nomi dei modelli.

### Microsoft Agent Framework

Come menzionato prima, useremo il [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) sia per creare che per orchestrare i nostri Agenti AI.

Dalla directory radice del repository, crea un ambiente virtuale con **Python 3.12 o versioni successive** e attivalo. Poi installa le versioni fissate dei pacchetti del corso:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autenticazione con Azure

Gli agenti si autenticano su Microsoft Foundry usando le tue credenziali Azure CLI
(`AzureCliCredential`), quindi devi effettuare il login prima di eseguire qualsiasi esempio:

```bash
az login
# Se hai più di un abbonamento, seleziona quello con il tuo progetto Foundry:
az account set --subscription "<your-subscription-id>"
```

Assicurati che al tuo account sia assegnato il ruolo **Foundry User** nel progetto Foundry, così da poter creare
e testare gli agenti. Questo ruolo era precedentemente denominato **Azure AI User**; il relativo ID del ruolo e le autorizzazioni principali
non sono cambiati. Consulta [Controllo degli accessi basato sui ruoli di Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
se il portale mostra ancora il vecchio nome durante il rilascio graduale della ridenominazione.

### Configura le variabili .env

Per eseguire gli esempi di codice in questo corso, devi creare un file `.env` nella directory radice di questo progetto.

Per facilitare puoi copiare il file `.env.example` fornito:

```bash
cp .env.example .env
``` 

Compila queste impostazioni di distribuzione:

| Variabile | Che cos'è | Dove trovarla |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Il tuo **progetto** endpoint, che termina con `/api/projects/<project>` | Portale Foundry → il tuo progetto → **Panoramica** → *Endpoint* |
| `FOUNDRY_MODEL` | Il nome della distribuzione del modello su cui vengono eseguiti i tuoi agenti (ad esempio `gpt-5.1`) | Portale Foundry → **Modelli + endpoint** |
| `FOUNDRY_CODING_MODEL` | Distribuzione usata per la programmazione (è impostato per impostazione predefinita su `gpt-5-codex`) | Stesso progetto → **Modelli + endpoint** |

### Crea il vettore store dipendenti

L'agente per i dipendenti, il flusso di lavoro di handoff e la Lezione 3 cercano una directory dei dipendenti contenuta in un
Microsoft Foundry **archivio vettoriale**. Crealo una volta e copia l'ID che stampa nel tuo `.env`
come `VECTOR_STORE_ID` (esegui dalla radice del repository, così rileva il tuo `.env`):

```bash
python setup_vector_store.py
```

Entrambi i punti di accesso alla configurazione caricano lo stesso [`data/employees.md`](../data/employees.md) in un nuovo archivio; utilizzane solo uno. Se usi il tuo account di archiviazione, verifica le [autorizzazioni di ricerca dei file](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluse **Storage Blob Data Contributor** per i caricamenti.

### Esegui un esempio

Ogni agente esegue la propria DevUI locale. Per esempio:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Apri `http://localhost:8090`. Se DevUI richiede un token bearer, incolla il **token DevUI locale** dal terminale, non le tue credenziali Azure o GitHub. Prova «Chi gestisce il team di AI Engineering?» e verifica la risposta rispetto a [`data/employees.md`](../data/employees.md). Arresta il server con Ctrl+C. Riutilizza l’archivio vettoriale per la Lezione 3; rimuovilo insieme al file caricato dal progetto al termine del corso.

## Gli agenti in questa lezione

Ogni esempio è un agente standalone costruito con il Microsoft Agent Framework. Insieme
implementano gli scenari che hai progettato in [Lezione 1](../lesson-1-agent-design/README.md):

| Esempio | Scenario della lezione 1 | Strumento utilizzato | Porta |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Ricerca dipendenti | Ospitato su Foundry **ricerca di file** su un archivio vettoriale | 8090 |
| `task-recommendation-agent.py` | Scenario 2 — Consigli sulle attività | **GitHub MCP** server (strumento MCP ospitato) | 8095 |
| `azure-learning-agent.py` | Scenario 3 — Assistente di programmazione (ricerca) | **Microsoft Learn MCP** server (strumento MCP ospitato) | 8092 |
| `coding-agent.py` | Scenario 3 — Assistente di programmazione (programmazione) | Modello di programmazione direttamente; nessuno strumento Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente di supporto | Learn MCP + ragionamento | 8091 |
| `agent-orchestration.py` | Smista le domande su persone, apprendimento e programmazione (non chiama GitHub) | Multi-agente **passaggio di consegne** orchestrazione | 8094 |

Per provare un passaggio di consegne, avvia `python lesson-2-agent-development/agent-orchestration.py` e apri la porta 8094. Chiedi «Mostrami un esempio Python di una funzione di Azure attivata tramite HTTP». Verifica che il triage passi all’agente di apprendimento per la documentazione, poi all’agente di programmazione per uno snippet. Esamina il codice generato prima di eseguirlo tu stesso.

> **Nota sull'agente di raccomandazione delle attività.** `task-recommendation-agent.py` ha bisogno di un
> `GITHUB_PERSONAL_ACCESS_TOKEN` nel tuo `.env` (creane uno all'indirizzo
> <https://github.com/settings/personal-access-tokens/new>). Legge i recenti
> commit GitHub e le issue aperte nel repository specificato. Usa un token
> con accesso in sola lettura a **Contents** e **Issues** solo nei repository desiderati.
> L'agente inoltra il token tramite Foundry a GitHub. Non incollarlo in DevUI.

Per confrontare questi agenti in-process con una risorsa con versionamento in Foundry, continua con gli esempi di [agenti con prompt salvati e harness di Microsoft Copilot](./saved-agents/README.md). Per consentire a un utente di parlare con un agente invece di digitare, consulta [Lezione 11: agenti vocali](../lesson-11-voice-agents/README.md).

## Risorse

- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati su prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare l'harness Microsoft Copilot con gli agenti basati su prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell'harness Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull'harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confrontare gli agenti dichiarativi e gli agenti con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controllo degli accessi in base al ruolo in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->