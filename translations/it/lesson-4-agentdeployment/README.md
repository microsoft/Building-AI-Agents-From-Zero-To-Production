# Lezione 4: Distribuzione di agenti ospitati in Microsoft Foundry + ChatKit

Questa lezione mostra come distribuire in Microsoft Foundry un agente che usa strumenti come agente ospitato e creare un frontend basato su ChatKit per interagirci.

## Architettura

L'agente ospitato è un **singolo `DevOnboardingAgent`** (in esecuzione su `gpt-5.1`) che risponde alle domande di onboarding degli sviluppatori utilizzando due strumenti ospitati: uno strumento **File Search** sull'archivio vettoriale della directory dei dipendenti e lo strumento **Microsoft Learn MCP** Un frontend React basato su ChatKit comunica con un backend FastAPI, che chiama l'agente tramite l'API **Responses**.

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

1. **Progetto Microsoft Foundry** in un'area che supporta gli agenti ospitati e gli strumenti che utilizzi
   (North Central US è l'area usata nell'esempio del corso; controlla la [disponibilità attuale](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autenticato (`az login`)
3. **Azure Developer CLI** (`azd`) con l'estensione Microsoft Foundry, per la distribuzione consigliata
4. **Python 3.13** per il runtime ospitato (ChatKit supporta anche Python 3.12), e **Node.js 22.12+** per Vite
5. Una `gpt-5.1` distribuzione e un archivio vettoriale della directory dei dipendenti **nello stesso progetto**. Se necessario, usa lo [script di configurazione dell'archivio vettoriale del corso](../../../setup_vector_store.py) .
6. Il ruolo **Foundry Project Manager** per distribuire, e l'accesso appropriato al modello e agli strumenti per l'identità dell'agente. Vedi [autorizzazioni per gli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Avvio rapido

> **Perché un agente ospitato?** Un agente basato su prompt consente a Foundry di eseguire una configurazione di modello, istruzioni
> e strumenti supportati; un agente ospitato esegue il tuo codice e framework.
> Questo corso mantiene il controllo dell'orchestrazione di Microsoft Agent Framework, delle dipendenze e dei futuri
> passaggi di consegne, mentre Foundry gestisce l'hosting.
> La distribuzione seguente inizia con un singolo agente di onboarding che usa strumenti, non con il flusso di lavoro
> multi-agente completo delle lezioni 2–3.
> Rivedi [Scegliere un tipo di agente nella Lezione 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> prima di scegliere un runtime per il tuo scenario.

### 1. Configurare le variabili di ambiente

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Distribuire l'agente ospitato

**Opzione A: distribuire il codice sorgente con `azd` (consigliato; non sono necessari Docker o un registro).** Inizia da
`lesson-4-agentdeployment`. Il manifest usa il progetto e il modello esistenti; non creare
un nuovo progetto solo per eseguire questo esempio. Con `azd` 1.40.2 e l'estensione `azure.ai.agents` 1.3.1
, uno scaffold Python non interattivo usa per impostazione predefinita la distribuzione del codice. Qui il modello
la seleziona già: `codeConfiguration` specifica Python 3.13 e `main.py`. `azd deploy` carica
il codice sorgente per una compilazione remota; non **compila** il Dockerfile adiacente. Il file
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) esclude dall'upload l'ambiente virtuale, i file `.env` e
gli altri artefatti locali. Le distribuzioni e le invocazioni possono comportare costi.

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

Usa una directory di destinazione nuova per `init`; esegui i comandi successivi `azd` e apporta le modifiche all'agente in quella copia
inizializzata. Usa l'ID risorsa del progetto **resource ID** per `--project-id`, non il relativo endpoint API HTTPS.
La distribuzione legge l'ambiente `azd` , **non** la tua lezione `.env`. Foundry inietta i valori; il manifest fornisce quelli del modello e dell'archivio vettoriale. Attendi che la tua versione risulti `FOUNDRY_PROJECT_ENDPOINT`;
attiva
**quindi imposta**, nella lezione `HOSTED_AGENT_NAME` il `.env` nome dell'agente distribuito **da**
. Riutilizzare il nome dell'agente di qualcun altro creerebbe una versione del suo agente. `show`Per esaminare l'endpoint, i file di sessione e i log, vedi
Gestire un agente ospitato distribuito [agente
Vedi](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
hosting con Agent Framework [Opzione B: registrare il proprio container Linux](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Usa un registro esistente. Devi poter eseguire il push.** e l'identità gestita del progetto Foundry deve avere
AcrPull **oppure** (Container Registry Repository **Reader
in un registro con ABAC abilitato** . Vedi)requisiti e autorizzazioni dei container [Imposta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
nella lezione `IMAGE_URI` il server di accesso, il repository e un tag univoco del registro. `.env` Da
Foundry effettua automaticamente il provisioning di ogni versione registrata. Il file Bicep facoltativo `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

del registro [crea solo un ACR e un gruppo di risorse; non configura Foundry né assegna ruoli nel registro.](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
3. Avviare il backend ChatKit

### In un

nuovo terminale dalla radice del repository **Il server carica**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

. Visita `../.env`per verificare che sia pronto in locale `http://127.0.0.1:8001/health` senza chiamare Foundry. Quando invii un messaggio, usa la tua identità sviluppatore e la release predefinita dell'agente specificato
. ChatKit conserva la propria trascrizione locale SQLite e invia i messaggi recenti
a ogni turno.
4. Avviare il frontend ChatKit

### In un altro

nuovo terminale dalla radice del repository **Apri**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

. Vite inoltra le richieste `http://localhost:3000`a `/chatkit` ; se modifichi la `127.0.0.1:8001`porta del backend, imposta
all'avvio di Vite. Entrambi i server sono `BACKEND_URL` demo locali per un singolo utente **Non esporre il proxy o il backend ad altri utenti. Per la produzione servono autenticazione, un contesto di archivio specifico per l'utente, una route**.
same-origin
e un valore pubblico `/chatkit` registrato in fase di compilazione del frontend. Anche il browser deve poter accedere alla CDN OpenAI ChatKit. `VITE_CHATKIT_API_DOMAIN_KEY`
5. Testare l'applicazione

### Apri

nel browser e prova queste query: `http://localhost:3000` Ricerca dipendenti

**«Sono nuovo qui:**
- Qualcuno ha lavorato in Microsoft?»! «Chi ha esperienza con Azure Functions?»
- Risorse per l'apprendimento

**«Crea un percorso di apprendimento per Kubernetes»:**
- «Quali certificazioni dovrei conseguire per l'architettura cloud?»
- Assistenza per la programmazione

**«Aiutami a scrivere codice Python per connettermi a CosmosDB»:**
- «Mostrami come creare una Azure Function»
- Domande che coinvolgono due strumenti

**«Sto iniziando come ingegnere cloud. Con chi dovrei entrare in contatto e cosa dovrei imparare?»:**
- Struttura del progetto

## L'agente e i suoi strumenti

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

## L'agente ospitato è un

agente singolo **, definito in** (`DevOnboardingAgent`che gestisce tre ambiti di onboarding. Anziché orchestrare sotto-agenti separati, espone ogni funzionalità come strumento `hosted-agent/main.py`) oppure si affida direttamente al modello (Funzionalità):

| Modalità di gestione | Strumento | Ricerca e contatti dei dipendenti |
|-----------|------------------|------|
| **File Search ospitato in Foundry sull'archivio vettoriale della directory dei dipendenti** | Apprendimento e formazione | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Server Microsoft Learn MCP** | strumento MCP ospitato (Assistenza alla programmazione) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Gestita direttamente dal** | modello — nessuno strumento esterno `gpt-5.1` L'agente viene creato con | — |

ed è servito sulla porta 8088 con `Agent(client=client, ...)` . L'adattatore host gestisce la cronologia di Responses; il client del modello interno
`ResponsesHostServer(agent).run()`non archivia anche una trascrizione duplicata.
Nota di progettazione

> **Le prime versioni di questa lezione utilizzavano un flusso di lavoro.** multi-agente `HandoffBuilder` Triage → specialisti (. L'agente distribuito è un singolo agente che usa strumenti, più semplice da distribuire e comprendere per domande e risposte di onboarding. Per un esempio di orchestrazione multi-agente e passaggi di consegne, vedi le lezioni 2 e 3.)Test di verifica dell'agente ospitato

## Gate CI (La distribuzione «riuscita» di un agente ospitato dimostra solo che il piano di controllo ha accettato la)

definizione — non
dimostra **che l'agente risponda davvero. Una dipendenza mancante,** un instradamento errato del modello o una connessione scaduta possono lasciare un agente apparentemente attivo ma silenzioso.
Questa lezione include un

test di verifica **leggero, che funge da gate post-distribuzione rapido ed economico** . Usa l'azione GitHub
AI Smoke Test [per inviare prompt POST all'endpoint Foundry](https://github.com/marketplace/actions/ai-smoke-test)
Responses **e verificare il testo restituito. In pochi secondi rileva distribuzioni non funzionanti, regressioni di autenticazione,** variazioni del prompt di sistema e problemi di threading.
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
I test di verifica
non

> sostituiscono le valutazioni complete della **Lezione 3** — le affiancano. I test di verifica
> [rispondono alla domanda](../lesson-3-agent-evals/README.md) l'agente è raggiungibile, risponde e rispetta le aspettative di base sui prompt
> le valutazioni rispondono alla domanda *"quanto è valida la risposta?"*;
> . Esegui il gate economico a ogni distribuzione. *"Cosa viene testato?"*. Il catalogo si trova in

### ed esercita i tre ambiti dell'agente, oltre all'aderenza ai prompt e al threading multi-turno:

Test [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
Cosa verifica

| L'agente risponde con testo pertinente e non vuoto | Il dominio di ricerca nei file restituisce una risposta valida |
|------|------------------|
| `reachability` | la risposta dipende dai dati |
| `employee-search` | Il dominio di apprendimento riprende l'argomento e produce una risposta strutturata come un percorso `200` (Il dominio di programmazione restituisce una risposta Python strutturata come codice) |
| `learning-path` | La risposta evita termini specifici relativi a ricette di torte; è un indicatore indiretto, non una valutazione della qualità |
| `coding-assistance` | Lo stato della conversazione viene mantenuto tra i turni tramite |
| `prompt-adherence-offtopic` | Esegui in CI |
| `threading-turn-1/2` | Il flusso di lavoro `previous_response_id` |

### di convalida del corso Foundry

verifica il comportamento Python, le build del frontend, il packaging della distribuzione e la documentazione, senza un account Azure. Vedi [Convalidare gli esempi](../../../.github/workflows/smoke-test-hosted-agent.yml)
per i comandi locali.
Il test di verifica collegato ad Azure è separato: in Actions, scegli [Convalida del corso Foundry → Esegui](../README.md#validate-the-samples) flusso di lavoro
su **, seleziona
e indicalo a un agente esistente. Invia prompt fatturabili;** non distribuisce risorse. `main`Configura queste `hosted` variabili
e

segreti **del repository per il processo di test:** Tipo **Nome** Valore

| Variabile | Variabile | Nome dell'agente distribuito |
|------|------|-------|
| ad es. | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| — deve corrispondere alla distribuzione | `HOSTED_AGENT_NAME` | Segreto (Identità federata OIDC per `dev-onboarding` L'identità del runner deve avere il ruolo) |
| Foundry User | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | a livello dell'ambito del progetto `azure/login` |

Foundry **per le operazioni Responses e conversazioni di questo** esempio. Questo ruolo era precedentemente chiamato **Azure AI User** il suo ID ruolo non è cambiato. Usa l'ID ruolo durante la transizione di denominazione:
Eseguilo in locale **Puoi eseguire lo stesso catalogo prima di effettuare il push. Acquisisci un token del piano dati con ambito**;
e indirizza il runner alla tua distribuzione:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Codici di uscita:

tutti superati,
`https://ai.azure.com/` un'asserzione non riuscita,

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

errore del runner `0` catalogo non valido `1` token `2` Cosa è stato convalidato (Verificato il 10 dicembre 2026 con un progetto Microsoft Foundry temporaneo e una distribuzione / .).

## Passaggio

Risultato `gpt-5.1` attende l'indicizzazione, quindi l'agente risponde alle domande sulla directory dei dipendenti

| Esecuzione live | Agente ospitato eseguito localmente: risposta fondata sulla directory e risposta di programmazione |
|------|--------|
| `setup_vector_store.py` Esecuzione live | Distribuzione del codice sorgente dell'opzione A, |
| , due invocazioni nella stessa sessione che richiamano il primo turno | Esecuzione live con una versione precedente dell'estensione |
| beta.22 `show`, `doctor`e di nuovo con | 1.40.2 e `azure.ai.agents` Casi di test in (sull'agente distribuito) La prima esecuzione ha superato 6 test su 7 perché l'agente ha risposto a una richiesta fuori tema. Le istruzioni sull'ambito in `azd` sono state rese più stringenti; la ripetizione ha quindi superato 7 test su 7, con entrambe le toolchain `azure.ai.agents` 1.3.1 |
| Backend ChatKit collegato all'agente distribuito: risposta in streaming, riproduzione della conversazione dopo un riavvio `hosted-agent/tests/smoke-tests.json` Esecuzione live solo con la versione precedente dell'estensione. Il frontend è stato compilato, ma non verificato tramite browser | Esecuzione live; l'agente e le relative versioni sono stati rimossi `main.py` «Esegui il test di verifica AI» |
| «Esegui il test di verifica AI» | «Esegui il test di verifica AI» |
| `azd ai agent delete --force` | «Esegui il test di verifica AI» |
| Test offline (`hosted-agent` 2, `chatkit-server` 4), build del container e `/readiness` probe | I test e la build del container vengono superati in locale; `/readiness` restituisce HTTP 200 e il controllo di integrità di Docker viene superato. Sono configurati come controlli CI per le pull request; il workflow riscritto non è ancora stato eseguito su GitHub |

**Non eseguito:** Opzione B (`deploy.py` eseguire il push nel proprio registro e registrare l'immagine), il
job di smoke test manuale di GitHub Actions e la build del container CI ospitata su GitHub.

## Risoluzione dei problemi

### L'agente non risponde
- Verifica che l'agente ospitato sia distribuito e in esecuzione in Microsoft Foundry
- Verifica che `HOSTED_AGENT_NAME` corrisponda alla tua distribuzione e che una versione di rilascio sia **attiva**

### Errori del vector store
- Assicurati che `VECTOR_STORE_ID` sia impostato correttamente
- Verifica che il vector store contenga i dati dei dipendenti

### Errori di autenticazione
- Esegui `az login` per aggiornare le credenziali
- Assicurati di avere accesso al progetto Microsoft Foundry

## Risorse

- [Agenti ospitati di Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Esempi di OpenAI ChatKit self-hosted](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke test degli agenti di Microsoft Foundry con GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare l'harness Microsoft Copilot con gli agenti prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio dell'harness Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sull'harness Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronto tra agenti dichiarativi e con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Controllo degli accessi in base al ruolo in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Passaggi successivi

Per un **agente di test dedicato**, esegui `azd ai agent show --output json` nella copia inizializzata
e conferma il nome prima di eseguirlo `azd ai agent delete --force`. In questo modo elimini **tutte le versioni**
e termini le sessioni dell'agente. Rimuovi tutte le conversazioni di test, il vector store della directory dei dipendenti
vector store **e il relativo file sorgente caricato separatamente** solo se li hai creati per questo esercizio.
Rimuovi le immagini che hai creato. Elimina un gruppo di risorse dedicato al
laboratorio solo dopo aver verificato che non contenga progetti, modelli o dati condivisi. Arresta i
server locali ed elimina `chatkit-server/chatkit_onboarding.db` se non hai più bisogno della relativa trascrizione.

Il tuo agente viene eseguito nell'infrastruttura gestita da Microsoft. Per portarlo in produzione aziendale —
controllando dove risiedono i suoi dati (sovranità dei dati, rete privata, uso delle proprie risorse Azure
Cosmos DB / Storage / AI Search) e governance dei suoi strumenti — continua con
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