# Lezione 4: Distribuzione di agenti con Microsoft Foundry Hosted Agents + ChatKit

Questa lezione mostra come distribuire un agente che usa strumenti in Microsoft Foundry come agente ospitato e creare un frontend basato su ChatKit per interagirvi.

## Architettura

L'agente ospitato è un **singolo `DevOnboardingAgent`** (in esecuzione su `gpt-5.1`) che risponde alle domande sull'inserimento dei nuovi sviluppatori usando due strumenti ospitati: uno strumento **File Search** sull'archivio vettoriale della directory dei dipendenti e lo strumento **Microsoft Learn MCP** . Un frontend React con ChatKit comunica con un backend FastAPI, che richiama l'agente tramite la **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Prerequisiti

1. **Progetto Microsoft Foundry** in un'area che supporti gli agenti ospitati e gli strumenti utilizzati
   (North Central US è l'area usata nell'esempio del corso; verifica la [disponibilità attuale](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenticata (`az login`)
3. **Azure Developer CLI** (`azd`) con l'estensione Microsoft Foundry per la distribuzione consigliata
4. **Python 3.13** per il runtime ospitato (ChatKit supporta anche Python 3.12), e **Node.js 22.12+** per Vite
5. Una `gpt-5.1` distribuzione e un archivio vettoriale della directory dei dipendenti **nello stesso progetto**. Se necessario, usa lo [script di configurazione dell'archivio vettoriale del corso](../../../setup_vector_store.py) .
6. Il **ruolo Foundry Project Manager** per distribuire, oltre all'accesso appropriato al modello e agli strumenti per l'identità dell'agente. Consulta [le autorizzazioni degli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Avvio rapido

> **Perché un agente ospitato?** Un agente basato su prompt consente a Foundry di eseguire una configurazione di modello, istruzioni
> e strumenti supportati; un agente ospitato esegue il tuo codice e il tuo framework.
> Questo corso mantiene il controllo sull'orchestrazione di Microsoft Agent Framework, sulle dipendenze e sui futuri
> passaggi di consegne, mentre Foundry gestisce l'hosting.
> La distribuzione seguente parte da un singolo agente per l'onboarding che usa strumenti, non dal flusso di lavoro completo multi-agente
> delle lezioni 2–3.
> Consulta di nuovo [la scelta del tipo di agente nella lezione 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> prima di scegliere un runtime per il tuo scenario.

### 1. Configurare le variabili di ambiente

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Distribuire l'agente ospitato

**Opzione A: distribuire il sorgente con `azd` (consigliata; non sono necessari Docker o un registro).** Inizia da
`lesson-4-agentdeployment`. Il manifest usa il progetto e il modello esistenti; non creare
un nuovo progetto solo per eseguire questo esempio. Con `azd` 1.40.2 e l' `azure.ai.agents` 1.3.1
estensione, uno scaffold Python non interattivo usa per impostazione predefinita la distribuzione del codice. Qui il modello la
seleziona già: `codeConfiguration` specifica Python 3.13 e `main.py`. `azd deploy` carica
il sorgente per una compilazione remota; non **crea** il Dockerfile adiacente. Il file
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) esclude dall'upload l'ambiente virtuale, i `.env` file
e gli altri artefatti locali. Le distribuzioni e le chiamate possono comportare costi.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Usa una directory di destinazione nuova per `init`; esegui i comandi successivi `azd` e modifica l'agente in quella copia
inizializzata. Usa l'ID risorsa del progetto **risorsa** per `--project-id`, non il relativo endpoint API HTTPS.
La distribuzione legge l' `azd` ambiente, **non** la tua lezione `.env`. Foundry inserisce `FOUNDRY_PROJECT_ENDPOINT`;
; il manifest fornisce i valori del modello e dell'archivio vettoriale. Attendi che la tua versione risulti
**attiva**, quindi imposta `HOSTED_AGENT_NAME` nella lezione `.env` sul **nome dell'agente distribuito**
da `show`. Riutilizzare il nome dell'agente di un'altra persona creerebbe una versione del suo agente.
Per esaminare l'endpoint, i file di sessione e i log, consulta [Gestire un agente ospitato
distribuito](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Consulta [l'hosting con Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opzione B: registrare il proprio container Linux.** Usa un registro esistente. Servono autorizzazioni di push
e l'identità gestita del progetto Foundry deve avere il ruolo **AcrPull** (oppure **Container Registry Repository
Reader** in un registro abilitato per ABAC). Consulta [i requisiti e le autorizzazioni dei container](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Imposta `IMAGE_URI` nella lezione `.env` sul server di accesso al registro, sul repository e su un tag univoco.
Da `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry effettua automaticamente il provisioning di ogni versione registrata. Il file Bicep facoltativo [del registro](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
crea solo un ACR e un gruppo di risorse; non configura Foundry né assegna ruoli del registro.

### 3. Avviare il backend ChatKit

In un **nuovo terminale nella radice del repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Il server carica `../.env`. Visita `http://127.0.0.1:8001/health` per verificare che sia pronto localmente
senza chiamare Foundry. Quando invii un messaggio, usa la tua identità sviluppatore e la release predefinita dell'agente indicato
. ChatKit conserva la propria trascrizione locale SQLite e invia i messaggi recenti
a ogni turno.

### 4. Avviare il frontend ChatKit

In un altro **nuovo terminale nella radice del repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Apri `http://localhost:3000`. Vite inoltra le richieste tramite proxy `/chatkit` a `127.0.0.1:8001`; se cambi la porta del
backend, imposta `BACKEND_URL` all'avvio di Vite. Entrambi i server sono **demo locali per un singolo utente**.
Il backend accetta `/chatkit` richieste solo dall'origine esatta del browser
`http://localhost:3000` con un tipo di contenuto `application/json` . Le richieste con un'origine mancante,
`null`, o diversa vengono rifiutate, incluse le chiamate API da riga di comando senza origine.
Questi controlli delle richieste del browser non costituiscono autenticazione.
Non esporre il proxy o il backend ad altri utenti. In produzione servono autenticazione, un contesto di archivio specifico per utente, una route
same-origin `/chatkit` registrata e un `VITE_CHATKIT_API_DOMAIN_KEY`
pubblico registrato al momento della compilazione del frontend. Il browser deve inoltre poter accedere alla CDN di OpenAI ChatKit.

### 5. Testare l'applicazione

Apri `http://localhost:3000` nel browser e prova queste query:

**Ricerca dipendenti:**
- «Sono nuovo qui! Qualcuno ha lavorato in Microsoft?»
- «Chi ha esperienza con Azure Functions?»

**Risorse di apprendimento:**
- «Crea un percorso di apprendimento per Kubernetes»
- «Quali certificazioni dovrei conseguire per l'architettura cloud?»

**Assistenza alla programmazione:**
- «Aiutami a scrivere codice Python per connettermi a CosmosDB»
- «Mostrami come creare una Azure Function»

**Domande che riguardano due strumenti:**
- «Sto iniziando come ingegnere cloud. Con chi dovrei entrare in contatto e cosa dovrei imparare?»

## Struttura del progetto

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## L'agente e i suoi strumenti

L'agente ospitato è un **agente singolo** (`DevOnboardingAgent`, definito in `hosted-agent/main.py`) che gestisce tre ambiti di onboarding. Invece di orchestrare agenti secondari separati, espone ogni funzionalità come strumento (oppure si affida direttamente al modello):

| Funzionalità | Modalità di gestione | Strumento |
|-----------|------------------|------|
| **Ricerca dei dipendenti e contatti** | File Search ospitato in Foundry sull'archivio vettoriale della directory dei dipendenti | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Apprendimento e formazione** | Server Microsoft Learn MCP (strumento MCP ospitato) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Assistenza alla programmazione** | Gestita direttamente dal `gpt-5.1` modello — nessuno strumento esterno | — |

L'agente viene creato con `Agent(client=client, ...)` e servito sulla porta 8088 con
`ResponsesHostServer(agent).run()`. L'adattatore host gestisce la cronologia Responses; il client del modello interno
non memorizza anche una trascrizione duplicata.

> **Nota di progettazione.** Le prime bozze di questa lezione usavano un `HandoffBuilder` flusso di lavoro multi-agente (Triage → specialisti). L'agente distribuito è un singolo agente che usa strumenti, più semplice da distribuire e comprendere per domande e risposte sull'onboarding. Per un esempio di orchestrazione multi-agente e passaggi di consegne, consulta le lezioni 2 e 3.

## Test rapido dell'agente ospitato (Gate CI)

Distribuire un agente ospitato con esito «riuscito» dimostra solo che il piano di controllo ha accettato la
definizione: non **dimostra** che l'agente risponda davvero. Una dipendenza mancante,
un instradamento errato del modello o una connessione scaduta possono lasciare un agente apparentemente operativo ma silenzioso.

Questa lezione include un **test rapido** che funge da controllo post-distribuzione rapido ed economico
. Usa l' [azione GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
per inviare prompt tramite POST all'endpoint Foundry **Responses** dell'agente
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
e verificare il testo restituito. Rileva in pochi secondi distribuzioni non funzionanti, regressioni di autenticazione,
derive del prompt di sistema e problemi nella gestione dei turni.

> I test rapidi **non sono** un'alternativa alle valutazioni complete della
> [lezione 3](../lesson-3-agent-evals/README.md) : sono complementari. I test rapidi rispondono alla domanda
> l'agente è raggiungibile, risponde e rispetta le aspettative di base sui prompt? *"le valutazioni rispondono alla domanda?"*;
> quanto è buona la risposta *". Esegui questo controllo economico a ogni distribuzione.?"*. Esegui il controllo economico a ogni distribuzione.

### Cosa viene testato

Il catalogo si trova in [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
e verifica i tre ambiti dell'agente, oltre all'aderenza ai prompt e alla gestione dei turni multipli:

| Test | Cosa verifica |
|------|------------------|
| `reachability` | L'agente risponde con testo non vuoto e pertinente |
| `employee-search` | Il dominio di ricerca dei file restituisce una risposta valida `200` (la risposta dipende dai dati) |
| `learning-path` | Il dominio di apprendimento riprende l'argomento e produce una risposta strutturata come un percorso |
| `coding-assistance` | Il dominio di programmazione restituisce una risposta Python in forma di codice |
| `prompt-adherence-offtopic` | La risposta evita termini specifici relativi a ricette di torte; è un indicatore indiretto, non una valutazione della qualità |
| `threading-turn-1/2` | Lo stato della conversazione viene mantenuto tra i turni tramite `previous_response_id` |

### Esecuzione in CI

Il flusso di lavoro [di convalida del corso Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
verifica il comportamento Python, la compilazione del frontend, il packaging della distribuzione e la documentazione senza un account
Azure. Consulta [Convalidare gli esempi](../README.md#validate-the-samples) per i comandi locali.
Il test rapido connesso ad Azure è separato: in Actions, scegli **Convalida del corso Foundry → Esegui
flusso di lavoro** su `main`, seleziona `hosted` e indica un agente esistente. Invia prompt a pagamento;
non distribuisce risorse.

Configura queste **variabili** e questi **segreti** del repository per il processo di test rapido:

| Tipo | Nome | Valore |
|------|------|-------|
| Variabile | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabile | `HOSTED_AGENT_NAME` | Nome dell'agente distribuito (ad es. `dev-onboarding` — deve corrispondere alla tua distribuzione) |
| Segreto | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Identità federata OIDC per `azure/login` |

L'identità del runner necessita del ruolo **Foundry User** con ambito **del progetto Foundry** per le operazioni Responses e conversazioni di questo
esempio. In precedenza questo ruolo si chiamava **Azure AI User**;
; il suo ID ruolo non è cambiato. Durante la transizione della ridenominazione, usa l'ID ruolo:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Esecuzione in locale

Puoi eseguire lo stesso catalogo prima di inviare le modifiche. Ottieni un token del piano dati con ambito
`https://ai.azure.com/` e configura il runner per usare la tua distribuzione:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Codici di uscita: `0` tutti superati, `1` un'asserzione non superata, `2` errore del runner (catalogo non valido / token).

## Cosa è stato convalidato

Verificato il 10 dicembre 2026 su un progetto Microsoft Foundry temporaneo con una `gpt-5.1` distribuzione.

| Passaggio | Risultato |
|------|--------|
| `setup_vector_store.py` attende l'indicizzazione, poi l'agente risponde alle domande sulla directory dei dipendenti | Eseguito dal vivo |
| Esecuzione dell'agente ospitato in locale: risposta fondata sulla directory e risposta di programmazione | Eseguito dal vivo |
| Distribuzione del sorgente con l'opzione A, `show`, `doctor`, due chiamate nella stessa sessione che richiamano il primo turno | Eseguito dal vivo con una versione precedente dell' `azure.ai.agents` estensione (beta.22) e di nuovo con `azd` 1.40.2 e `azure.ai.agents` 1.3.1 |
| Casi di test rapidi in `hosted-agent/tests/smoke-tests.json` sull'agente distribuito | La prima esecuzione ne ha superati 6 su 7 perché l'agente ha risposto a una richiesta fuori tema. Le istruzioni sull'ambito in `main.py` sono state rese più rigorose e la successiva ripetizione ha superato tutti e 7 i test, con entrambi gli stack di strumenti |
| backend ChatKit con l'agente distribuito: risposta in streaming, riproduzione della conversazione dopo un riavvio | Esegui in tempo reale solo con la build precedente dell'estensione. Il frontend è stato compilato, ma non testato tramite browser |
| `azd ai agent delete --force` | Esegui in tempo reale; l'agente e le sue versioni sono stati rimossi |
| Test offline (`hosted-agent` 2, `chatkit-server` 4), compilazione del container e `/readiness` verifica | I test e la compilazione del container vengono superati localmente; `/readiness` restituisce HTTP 200 e il controllo di integrità Docker viene superato. Questi sono configurati come controlli CI per le pull request; il workflow riscritto non è ancora stato eseguito su GitHub |

**Non eseguito:** Opzione B (`deploy.py` caricamento nel proprio registro e registrazione dell'immagine), il
job manuale di smoke test di GitHub Actions e compilazione del container CI ospitata su GitHub.

## Risoluzione dei problemi

### L'agente non risponde
- Verifica che l'agente ospitato sia distribuito e in esecuzione in Microsoft Foundry
- Verifica che `HOSTED_AGENT_NAME` corrisponda alla distribuzione e che una versione di rilascio sia **attiva**

### Errori del vector store
- Assicurati che `VECTOR_STORE_ID` sia impostato correttamente
- Verifica che il vector store contenga i dati dei dipendenti

### Errori di autenticazione
- Esegui `az login` per aggiornare le credenziali
- Assicurati di avere accesso al progetto Microsoft Foundry

## Risorse

- [Agenti ospitati Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Esempi di OpenAI ChatKit self-hosted](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke test degli agenti Microsoft Foundry con GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usa l'harness Microsoft Copilot con gli agenti prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell'harness Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull'harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronta gli agenti dichiarativi e quelli con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controllo degli accessi basato sui ruoli in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Passaggi successivi

Per un **agente di test dedicato**, esegui `azd ai agent show --output json` nella copia inizializzata
e conferma il nome prima dell'esecuzione `azd ai agent delete --force`. Questo elimina **tutte le versioni**
e termina le sessioni dell'agente. Rimuovi eventuali conversazioni di test, il
vector store della directory dei dipendenti **e il relativo file sorgente caricato separatamente** solo se li hai creati per questo esercizio.
Rimuovi tutte le immagini che hai creato. Elimina un gruppo di risorse dedicato al laboratorio
solo dopo aver verificato che non contenga progetti, modelli o dati condivisi. Arresta i
server locali ed elimina `chatkit-server/chatkit_onboarding.db` se non hai più bisogno della relativa trascrizione.

Il tuo agente viene eseguito su un'infrastruttura gestita da Microsoft. Per portarlo in produzione aziendale —
controllando dove risiedono i suoi dati (residenza dei dati, rete privata, uso delle proprie risorse Azure
Cosmos DB / Storage / AI Search) e gestione dei suoi strumenti — continua con
**[Lezione 5: Agenti ospitati per la produzione](../lesson-5-hosted-agents-production/README.md)**, che
spiega la differenza fondamentale tra **Hosted Agents** e **Capability Hosts**.

Dopo aver distribuito l'agente, puoi anche [eseguirlo secondo una pianificazione con le routine](../lesson-10-routines/README.md)
(anteprima) e [monitorarlo in produzione](../lesson-12-production-monitoring/README.md).
Per applicare controlli alle modifiche con smoke test e valutazioni, e poi promuovere una versione verificata, consulta
[Lezione 13: CI/CD per gli agenti](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->