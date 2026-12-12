# Registro delle modifiche

Tutte le modifiche di rilievo a **Creare agenti IA da zero alla produzione** sono documentate qui.

Il formato si basa su [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Questo corso è un programma didattico in continua evoluzione, non un pacchetto software con versioni, quindi le voci sono raggruppate
per data di rilascio delle modifiche, anziché per numero di versione semantica.

## 10 dicembre 2026

- Aggiunto [Lezione 8: agenti ospitati nel proprio cluster AKS](./lesson-8-hosted-agents-on-aks/README.md)
  per l'opzione **di anteprima** BYO AKS. Illustra quando sceglierla, il modello operativo condiviso
  e le identità, i limiti dell'anteprima (inclusa l'impossibilità di distribuire codice sorgente: è quindi necessaria un'immagine
  contenitore), rete e autorizzazioni, oltre a una procedura dettagliata per distribuire, invocare e monitorare.
  Include un agente di esempio basato su contenitore con un `azure.yaml` che usa
  `agentHosting`, e uno strumento `aks_preflight.py` offline che verifica un cluster AKS rispetto ai requisiti documentati. Sono inclusi una nuova
  competenza `aks-hosted-agents` e test offline. L'agente di esempio e la relativa immagine contenitore sono stati eseguiti in una
  distribuzione attiva esterna ad AKS. `gpt-5.1` Il provisioning del cluster, la distribuzione in AKS e il monitoraggio seguono Microsoft Learn e gli
  esempi ufficiali; non sono stati eseguiti dall'inizio alla fine perché richiedono una sottoscrizione
  con anteprima abilitata e nodi Kata a pagamento.
  nodi Kata a pagamento.
- Aggiunto un [laboratorio sull'agente con prompt salvato e sull'harness Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Gli studenti possono confrontare una definizione di prompt con versione, un harness in anteprima con
  uno spazio di lavoro file per conversazione e il runtime Python ospitato esistente. L'esempio/scrittura
  dell'harness consente la lettura e la scrittura dei file, senza abilitare comandi shell, recupero dal Web o subagenti.
- Aggiornati gli esempi eseguibili con componenti SDK compatibili e bloccati a versioni specifiche. Corretti la registrazione DevUI,
  l'indicizzazione dell'archivio vettoriale, gli input di valutazione, la distribuzione ospitata, la riproduzione delle conversazioni ChatKit,
  l'individuazione autenticata di Toolbox e la gestione delle richieste/e delle risposte A2A.
- Ampliata [la CI del corso](./README.md#validate-the-samples) dalla compilazione dei byte e dai collegamenti nei documenti modificati
  ai test dei contratti di runtime, ai controlli frontend, alle compilazioni dei contenitori che avviano gli agenti ospitati della Lezione 4
  e gli agenti AKS della Lezione 8, ai controlli delle definizioni azd e a tutto il Markdown mantenuto.
  Le richieste pull e le esecuzioni settimanali non richiedono credenziali Azure. Un test manuale separato
  può essere rivolto a una distribuzione esistente di harness ospitato, predefinito o gestito. I workflow di GitHub Actions
  vengono controllati con actionlint, inclusi i modelli di distribuzione e valutazione della Lezione 13.
  La prima esecuzione su GitHub ha rilevato due difetti non individuabili localmente: lychee 0.24 ha riconfezionato
  il proprio archivio, quindi il controllo dei collegamenti è passato a `lychee-action` 2.9.0; inoltre, i controlli dei contenitori
  ora ritentano in caso di qualsiasi errore di connessione, perché Docker su Linux reimposta la connessione a una porta pubblicata
  finché il server all'interno del contenitore non è in ascolto.
- Esteso Dependabot oltre GitHub Actions ai sette insiemi bloccati di requisiti Python, al frontend ChatKit
  e alle immagini di base dei contenitori. Gli aggiornamenti sono raggruppati in richieste pull settimanali, dopo un
  periodo di attesa di sette giorni, così il workflow di convalida del corso li verifica prima dell'unione.
- Aggiornata la toolchain convalidata a **azd 1.40.2** e all'estensione **Foundry agents 1.3.1**
  (in precedenza. `1.0.0-beta.22`)Le richieste pull verificano queste versioni bloccate. L'esecuzione settimanale verifica anche
  la versione più recente di azd e `azd ext install microsoft.foundry`, il metodo d'installazione insegnato nelle lezioni,
  così una nuova versione upstream viene rilevata prima che raggiunga gli studenti. Il
  `microsoft.foundry` pacchetto non include l'estensione Beta evaluations
  (`azure.ai.evaluations`, usata da `azd ai eval`) né l'estensione Beta dataset
  (`azure.ai.dataset`, usata da `azd ai dataset`); le lezioni che ne hanno bisogno la installano esplicitamente.
  Un'installazione pulita ha mostrato che i comandi di pulizia del dataset nella Lezione 9 non superavano il
  controllo della documentazione finché l'estensione non è stata bloccata a una versione specifica.
- Aggiunti test offline dei contratti del repository (`tests/test_repository_contracts.py`). Eseguire il controllo CI
  su un manifest volutamente danneggiato ha mostrato che `azd ai agent doctor --local-only` non
  verifica l'esistenza di un punto d'ingresso per la distribuzione del codice; i test controllano quindi la cartella del progetto, il punto d'ingresso, il Dockerfile e le variabili documentate di ogni definizione azd.
  Inoltre, segnalano se una suite di test non è integrata nella CI e analizzano i sorgenti per trovare modelli ritirati, client legacy e identificatori o segreti attivi.
  Ogni regola è stata verificata introducendo una violazione di prova, senza stampare il valore corrispondente.
  Ogni regola è stata verificata introducendo una violazione di prova, senza stampare il valore corrispondente.
- Aggiunto un controllo della documentazione, `.github/scripts/check_azd_docs.py`, che risolve `azd` i comandi presenti negli esempi
  Markdown e nei blocchi di GitHub Actions `run:` rispetto alla CLI installata `--help`e segnala
  un sottocomando o un'opzione sconosciuti. Viene eseguito in CI con le versioni dell'estensione bloccate in
  `.github/azd-extensions.txt`, e ogni settimana con la versione più recente, così un'opzione rinominata viene rilevata
  prima che uno studente la incontri. L'ultima esecuzione locale, in una configurazione azd pulita che conteneva solo le
  estensioni bloccate, ha verificato 337 comandi (e 64 distinti) senza trovare comandi obsoleti. Una verifica precedente su un
  documento con sei errori inseriti a scopo di test li ha segnalati tutti.
- Documentato il ciclo di vita dei modelli e aggiunto un controllo settimanale. Microsoft Learn indica che `gpt-5-codex` verrà ritirato
  il 17 marzo 2027 e che `gpt-5.1` verrà ritirato il 13 luglio 2027; il README principale e `AGENTS.md` ora lo indicano e
  spiegano come passare a un modello più recente. `.github/scripts/check_model_lifecycle.py` legge il programma di
  ritiro di Learn, individua tutti i modelli citati nei sorgenti e avvisa 180 giorni prima del ritiro;
  segnala un errore 60 giorni prima. Viene eseguito secondo la pianificazione settimanale, non sulle richieste pull. I modelli del corso
  non sono stati modificati e richiedono ancora una decisione prima di quelle date.
- Eseguite le Lezioni 1–7 su un progetto Microsoft Foundry attivo (`gpt-5.1`) e corretti i problemi rilevati.
  Il client della Lezione 7 ora legge la scheda agente A2A prima di chiamare il server, e il server non ripete più
  la risposta finale. Il primo test live dell'agente ospitato della Lezione 4 ha risposto a una
  richiesta fuori tema, quindi le istruzioni sull'ambito sono state rese più rigorose e l'intera suite di test ora viene superata. Un
  esempio della Lezione 2 che richiede un token GitHub personale non è stato eseguito; inoltre, i passaggi BYO
  per l'archiviazione e l'host delle funzionalità della Lezione 5 non sono stati eseguiti in ambiente live.
- Aggiunto [Lezione 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (in anteprima), con un ciclo di
  ottimizzazione basata sulla valutazione e revisione dei candidati. Il candidato vincitore in ambiente live ha migliorato il
  punteggio misurato, ma si è adattato eccessivamente al piccolo dataset; la lezione richiede quindi una valutazione su dati tenuti da parte prima dell'uso.
- Aggiunto [Lezione 10: Routines](./lesson-10-routines/README.md) (in anteprima), con esecuzioni di agenti pianificate e
  attivate da eventi, cronologia delle esecuzioni, gestione del ciclo di vita e pulizia. Le routine una tantum e quelle cron di cinque minuti
  sono state provate in ambiente live; i percorsi attivati da eventi sono documentati ma non verificati.
- Aggiunto [Lezione 11: agenti vocali](./lesson-11-voice-agents/README.md), che illustra il percorso GA per la voce gestita
  e i limiti dell'anteprima relativi a realtime, telefonia e funzionalità correlate. I client per testo digitato e WAV
  sono stati provati in ambiente live; una configurazione pulita `azd deploy` e l'input da microfono restano da verificare.
- Aggiunto [Lezione 12: monitoraggio in produzione](./lesson-12-production-monitoring/README.md), che illustra
  le tracce di Application Insights, KQL e la valutazione continua. Le query finali filtrate per esecuzioni, volume ed
  errori sono state ripetute in ambiente live e contano una sola volta gli span degli agenti lato server.
- Aggiunto [Lezione 13: CI/CD per agenti](./lesson-13-agent-cicd/README.md), con modelli GitHub Actions
  per controlli offline delle richieste pull, test smoke in staging, soglie di valutazione, promozione e rollback.
  I comandi sono stati ripetuti su un progetto temporaneo; non è stata eseguita
  `azd pipeline config` né una run ospitata su GitHub.
- Aggiunto [Lezione 14: memoria e competenze](./lesson-14-memory-and-skills/README.md) (in anteprima), che illustra
  la memoria tra conversazioni, l'isolamento degli utenti, l'eliminazione della memoria e le competenze riutilizzabili con versione. I workflow
  dell'SDK sono stati provati in ambiente live; `azd ai skill` le operazioni CLI restano da verificare.

## 2 dicembre 2026

### Aggiunto
- **Scelta del tipo di agente** nella Lezione 1: agenti prompt Foundry, agenti prompt basati sulla voce e agenti ospitati;
  chiamate dirette alla Responses API; agenti dichiarativi e con motore personalizzato di Microsoft 365 Copilot; e
  l'harness Microsoft Copilot come scelta di runtime, non come ulteriore tipo di agente.
- Brevi collegamenti nelle Lezioni 4–7 spiegano perché il Developer Onboarding Agent usa un agente
  ospitato, come i toolbox si applicano a tipi di agenti diversi e in che modo i subagenti integrati differiscono dai peer A2A in rete.
- Un confronto per la produzione, una voce di checklist per la governance dei runtime e un esercizio di classificazione degli scenari
  nella Lezione 5, oltre a collegamenti a fonti aggiornate in ogni lezione.

### Modificato
- Convalidato l'aggiornamento rispetto alla documentazione Microsoft al **2 dicembre 2026**. L'harness Microsoft
  Copilot in Foundry resta in **(anteprima)**, con selezione disponibile solo in fase di creazione, senza supporto per
  modelli propri e senza raccomandazioni per l'uso in produzione.
- Distinta l'anteprima di aggiornamento di Copilot Studio **(in anteprima)**, che crea un nuovo agente harness a partire da un
  agente standard, dalla scelta di runtime disponibile solo in fase di creazione di Foundry.
- Corrette le indicazioni obsolete: **Azure AI User → Foundry User**, gratuito/tracciamento sempre attivo →
  telemetria configurata esplicitamente, con potenziali costi; migrazione in corso → esempio già
  migrato; affermazioni su Code Interpreter → esempio di programmazione distribuito, basato solo sul modello.
- Separata la rete privata dalla scelta di base dell'archiviazione/standard: la rete virtuale BYO
  supporta entrambe. Mantenuta la distinzione tra Hosted Agent e Capability Host.
- Segnalati come storici o illustrativi gli estratti precedenti dell'SDK Toolbox e aggiunti collegamenti alla documentazione
  aggiornata senza modificare esempi di codice né dipendenze bloccate. Chiarito che la guida alla migrazione
  riporta le firme dell'SDK di luglio, non le versioni attuali delle dipendenze.
- Sostituito il segnaposto sulle opzioni di hosting future nel README principale con una panoramica dei tipi di agenti e
  trasformate al passato le indicazioni sul ritiro di GitHub Models.
- Ripristinati i collegamenti alle risorse ChatKit e A2A spostate, collegata la documentazione MCP di Learn anziché il relativo
  endpoint programmatico e rimossa dalla Lezione 4 una voce inesistente del piano di implementazione.

### Deprecato / Rimosso
- **Workflow dichiarativi di Foundry (in anteprima) ritirati il 1° dicembre 2026.** Usare l'orchestrazione
  basata sul codice con Microsoft Agent Framework in un agente ospitato. Questo non comporta il ritiro dei workflow di Agent
  Framework. Consultare le [indicazioni sulla migrazione del servizio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` resta un riferimento all'SDK di luglio 2026, non una guida alle modifiche del servizio.

## 13 luglio 2026

### Aggiunto
- **Pulizia del repository per la condivisione pubblica** — rafforzato `.gitignore` con sezioni dedicate a
  Python / notebook / segreti / e sistemi operativi (varianti dei file env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), mantenendo tracciati tutti i `*.env.example`
  file. Aggiunti questo `CHANGELOG.md`, una `AGENTS.md` guida per i/collaboratori e file delle competenze del corso
  .

### Modificato
- Preparato il repository per la condivisione pubblica: rimossi dai documenti pubblicati identificatori personali e relativi ad ambienti live
  (come nomi di account, progetti, gruppi di risorse e identità) e spostato fuori dal repository il report interno di analisi delle
  lacune di/modernizzazione (; il riepilogo destinato agli studenti è disponibile in questo
  registro delle modifiche).

## [2026 Foundry modernisation]

Aggiornamento completo degli aspetti tecnici, terminologici e didattici, per allineare il corso alla piattaforma
**Microsoft Foundry 2026** . Vedere `MIGRATION-GUIDE.md` per i dettagli della migrazione a livello di codice.

### Aggiunto
- **Lezione 5 – Agenti ospitati per la produzione** (`lesson-5-hosted-agents-production/`): Hosted Agent e
  Capability Host, Cosmos DB personale / Storage / AI Search, memoria e persistenza dei thread,
  workflow di approvazione MCP ospitati e checklist di governance.
- **Lezione 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definire gli strumenti una sola volta e gestirli
  centralmente, con un esempio eseguibile per usarli (`toolbox_agent.py`) tramite un toolbox raggiunto attraverso un
  unico endpoint MCP.
- **Lezione 7 – Multi-agent e A2A** (`lesson-7-multi-agent-a2a/`): esporre un agente tramite il protocollo aperto
  Agent-to-Agent (A2A) e usare (`a2a_server.py`) un agente remoto come peer
  (`a2a_client.py`). Convalidato in ambiente live dall'inizio alla fine.
- **Agente per la raccomandazione di attività** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementa lo Scenario 2 della Lezione 1 usando il server MCP remoto di GitHub come strumento.
- **Script di configurazione dell'archivio vettoriale** (`setup_vector_store.py`): crea e popola l'archivio vettoriale
  da cui dipende l'agente per la ricerca dei dipendenti, (citato in precedenza ma mancante.).
- **Test smoke CI + gate statico** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` job viene eseguito
  `py_compile` e markdown-link-check a ogni PR/push; un `smoke` job esegue l'AI Smoke Test
  azione sull'agente ospitato già distribuito (OIDC, `workflow_dispatch`).
- **Prerequisiti e indicazioni per la configurazione** aggiunti a ogni lezione e al README radice
  (Python 3.12+, `az login`, indicazioni sui modelli, costi e pulizia).
- **Nuova guida di riferimento**: `MIGRATION-GUIDE.md`.

### Modifiche
- **Ridenominazione**: *Azure AI Foundry* → **Microsoft Foundry** in tutto il corso.
- **Migrazione SDK** alla superficie API attuale di Microsoft Agent Framework: gli esempi ora usano
  `agent-framework` `1.2.0` con `FoundryChatClient` e la **Responses API**, in sostituzione dei
  precedenti `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` modelli.
- **Dipendenze bloccate**: `requirements.txt` ora blocca le versioni di `agent-framework`, `agent-framework-foundry`
  e dei pacchetti correlati invece di installare versioni preliminari senza versioni bloccate, rendendo gli esempi riproducibili.
- **Variabili d'ambiente** allineate tra `deploy.py`, `agent.yaml`, `main.py` e i
  `.env.example` file.
- Diagrammi dell'architettura del README e il catalogo di scenari degli/agenti riscritto per corrispondere al codice distribuito.

### Correzioni
- Corretto il collegamento non funzionante nel README radice alla Lezione 4 (`lesson-4-agentdeployment`).
- Scritto il README della Lezione 3, prima vuoto (valutazioni + osservabilità).
- Sostituito il deprecato `asyncio.get_event_loop().run_until_complete` modello nell'
  agente di raccomandazione dell'apprendimento.

### Deprecato / Rimosso
- Rimosso ogni utilizzo dei modelli ritirati **GPT-4o / GPT-4.1** modelli. Gli esempi di chat e valutazione ora usano
  **gpt-5.1**; gli esempi di programmazione usano **gpt-5-codex**.
- Documentato che **GitHub Models** è in fase di ritiro (30 luglio 2026); il corso supporta tutti i modelli
  tramite Microsoft Foundry e non dipende da GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->