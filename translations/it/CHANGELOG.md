# Registro delle modifiche

Tutte le modifiche degne di nota a **Building AI Agents from Zero to Production** sono documentate qui.

Il formato si basa su [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Questo corso è un curriculum in continua evoluzione, non un pacchetto software con versioni, quindi le voci sono raggruppate
in base alla data in cui è stato integrato un insieme di modifiche, anziché in base a un numero di versione semantico.

## 11 dicembre 2026

- Aggiornata l'immagine di base pubblica del dev container a
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, mantenendo il runtime
  Python 3.12 del corso e il pin esplicito della versione principale dell'immagine.
- Aggiunta la copertura CI che compila l'intero dev container, esegue il comando di configurazione,
  verifica le dipendenze ed esegue la suite di test nella directory radice come `vscode` utente non root.
  Un test di contratto offline impedisce agli aggiornamenti dell'immagine di modificare silenziosamente Python
  senza aggiornare la matrice CI del corso.

## 10 dicembre 2026

- Aggiunta [Lezione 8: agent ospitati nel proprio cluster AKS](./lesson-8-hosted-agents-on-aks/README.md)
  per l'opzione **di anteprima** BYO AKS. Illustra quando sceglierla, il modello operativo condiviso
  e le identità, le limitazioni dell'anteprima (compresa l'assenza di distribuzione del codice sorgente, perciò è necessaria un'immagine
  container), rete e autorizzazioni, oltre a una procedura dettagliata per distribuire, invocare e monitorare il sistema
  guidata. Include un agente di esempio basato su container con un `azure.yaml` che usa
  `agentHosting`, e uno strumento offline `aks_preflight.py` che verifica un cluster AKS rispetto ai requisiti
  documentati. Sono inclusi una nuova `aks-hosted-agents` skill e test offline. L'
  agente di esempio e la sua immagine container sono stati eseguiti su una `gpt-5.1` distribuzione live esterna ad AKS.
  Il provisioning del cluster, la distribuzione in AKS e il monitoraggio seguono Microsoft Learn e l'esempio
  ufficiale e non sono stati eseguiti end-to-end, perché richiedono una sottoscrizione abilitata per l'anteprima e
  nodi Kata a pagamento.
- Aggiunto un [lab con agente basato su prompt salvato e harness Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Gli studenti possono confrontare una definizione di prompt con versione, un harness di anteprima con uno spazio di lavoro
  per file per conversazione e il runtime Python ospitato esistente. L'esempio dell'harness abilita la lettura e la/scrittura
  di file senza abilitare comandi shell, recupero dal Web o subagenti.
- Aggiornati gli esempi eseguibili con componenti SDK compatibili e bloccati a versioni specifiche. Corretta la registrazione DevUI,
  l'indicizzazione del vector store, gli input di valutazione, la distribuzione ospitata, la riproduzione delle conversazioni ChatKit,
  l'individuazione autenticata di Toolbox e la gestione delle richieste e delle/risposte A2A.
- Ampliata la [CI del corso](./README.md#validate-the-samples) dalla compilazione dei byte e dai link nei documenti modificati
  ai test di contratto del runtime, ai controlli del frontend, alle build dei container che avviano gli agenti ospitati della Lezione 4
  e AKS della Lezione 8, ai controlli delle definizioni azd e a tutti i file Markdown mantenuti.
  Le pull request e le esecuzioni settimanali non richiedono credenziali Azure. Un test smoke manuale separato può
  essere eseguito su una distribuzione esistente di harness ospitato, prompt predefinito o gestito. I workflow di GitHub Actions
  sono sottoposti a lint con actionlint, compresi i modelli di distribuzione e valutazione della Lezione 13.
  La prima esecuzione ospitata da GitHub ha rilevato due difetti non individuabili nelle esecuzioni locali: lychee 0.24 ha riconfezionato
  il proprio archivio, quindi il controllo dei link è passato a `lychee-action` 2.9.0, e i controlli dei container
  ora riprovano in caso di qualsiasi errore di connessione, perché Docker su Linux reimposta la connessione a una porta pubblicata
  finché il server all'interno del container non è in ascolto.
- Esteso Dependabot oltre GitHub Actions ai sette insiemi di requisiti Python bloccati a versioni specifiche, al frontend ChatKit
  e alle immagini di base dei container. Gli aggiornamenti vengono raggruppati in pull request settimanali, dopo un
  periodo di attesa di sette giorni, così che il workflow di convalida del corso li verifichi prima dell'unione.
- Aggiornata la toolchain convalidata a **azd 1.40.2** e all'estensione Foundry agents **1.3.1**
  (in precedenza `1.0.0-beta.22`). Le pull request testano queste versioni bloccate. L'esecuzione settimanale verifica anche
  la versione più recente di azd e `azd ext install microsoft.foundry`, il percorso di installazione che le lezioni
  insegnano, così una nuova release upstream viene rilevata prima che raggiunga gli studenti. Il
  `microsoft.foundry` bundle non include l'estensione Beta evaluations
  (`azure.ai.evaluations`, usata da `azd ai eval`) o l'estensione Beta dataset
  (`azure.ai.dataset`, usata da `azd ai dataset`); le lezioni che ne hanno bisogno le installano esplicitamente.
  Un'esecuzione con installazione pulita ha mostrato che i comandi dataset per la pulizia nella Lezione 9 non superavano il
  controllo della documentazione finché l'estensione non è stata bloccata a una versione specifica.
- Aggiunti test di contratto offline del repository (`tests/test_repository_contracts.py`). L'esecuzione del controllo CI
  su un manifest deliberatamente errato ha mostrato che `azd ai agent doctor --local-only` non
  verifica l'esistenza di un punto di ingresso per la distribuzione del codice, quindi i test controllano la cartella del progetto, il punto di ingresso, il Dockerfile e le variabili documentate di ogni definizione azd.
  Inoltre, falliscono se una suite di test non è collegata alla CI e analizzano il codice sorgente alla ricerca di modelli ritirati, client legacy e identificatori o segreti live.
  Ogni regola è stata verificata introducendo una violazione di prova, senza che il valore corrispondente venisse stampato.
  Aggiunto un controllo della documentazione,
- , che risolve i `.github/scripts/check_azd_docs.py`comandi negli `azd` esempi Markdown e nei blocchi
  di GitHub Actions `run:` rispetto alla `--help`CLI installata e fallisce
  in presenza di un sottocomando o flag sconosciuto. Viene eseguito in CI con le versioni dell'estensione bloccate in
  `.github/azd-extensions.txt`, e ogni settimana con la release più recente, così un flag rinominato viene rilevato
  prima che uno studente lo incontri. L'ultima esecuzione locale, in una configurazione azd pulita con solo le estensioni
  bloccate a versioni specifiche, ha controllato 337 comandi (e 64 comandi distinti) senza trovarne di obsoleti. Una verifica precedente su un
  documento con sei errori introdotti deliberatamente li ha segnalati tutti.
- Documentato il ciclo di vita dei modelli e aggiunta una verifica settimanale. Microsoft Learn indica che `gpt-5-codex` verrà ritirato
  il 17 marzo 2027 e che `gpt-5.1` verrà ritirato il 13 luglio 2027, quindi il README principale e `AGENTS.md` ora lo indicano e
  spiegano come passare a un modello più recente. `.github/scripts/check_model_lifecycle.py` legge il calendario dei
  ritiri di Learn, individua ogni modello menzionato nei sorgenti e avvisa 180 giorni prima del ritiro, mentre
  fallisce 60 giorni prima. Viene eseguito secondo la pianificazione settimanale, non sulle pull request. I modelli del corso
  non sono cambiati e richiedono comunque una decisione prima di tali date.
- Eseguite le Lezioni 1–7 su un progetto Microsoft Foundry live (`gpt-5.1`) e corretti i problemi rilevati.
  Il client della Lezione 7 ora legge l'Agent Card A2A prima di chiamare il server, e il server non ripete più
  la risposta finale. Il primo test smoke live dell'agente ospitato della Lezione 4 ha risposto a una richiesta
  fuori tema, quindi le istruzioni sul suo ambito sono più rigorose e l'intera serie di test smoke ora passa. Un
  esempio della Lezione 2 che richiede un token GitHub personale non è stato eseguito, così come i passaggi della Lezione 5 per
  lo storage BYO e l'host di funzionalità, che non sono stati testati live.
- Aggiunta [Lezione 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (in anteprima), con un ciclo di
  ottimizzazione basata sulla valutazione e revisione dei candidati. Il candidato vincitore live ha migliorato il
  punteggio misurato, ma si è adattato eccessivamente al piccolo dataset, quindi la lezione richiede una valutazione su dati esclusi prima dell'uso.
- Aggiunta [Lezione 10: Routine](./lesson-10-routines/README.md) (in anteprima), con esecuzioni degli agenti pianificate e
  attivate da eventi, cronologia delle esecuzioni, gestione del ciclo di vita e pulizia. Le routine una tantum e quelle cron di cinque minuti
  sono state testate live; i percorsi attivati da eventi sono documentati, ma non verificati.
- Aggiunta [Lezione 11: agent vocali](./lesson-11-voice-agents/README.md), che tratta il percorso vocale gestito GA
  e i limiti dell'anteprima per realtime, telefonia e funzionalità correlate. I client con testo digitato e WAV
  sono stati testati live; un `azd deploy` e l'input da microfono restano da verificare.
- Aggiunta [Lezione 12: monitoraggio in produzione](./lesson-12-production-monitoring/README.md), che tratta
  le tracce di Application Insights, KQL e la valutazione continua. Le query finali filtrate, sul volume e sugli
  errori sono state rieseguite live e conteggiano una sola volta gli span degli agenti lato server.
- Aggiunta [Lezione 13: CI/CD per gli agenti](./lesson-13-agent-cicd/README.md), con modelli GitHub Actions
  per controlli offline sulle pull request, test smoke di staging, verifiche di valutazione, promozione e rollback.
  I comandi sono stati rieseguiti su un progetto temporaneo; non sono stati eseguiti né un workflow ospitato da GitHub né
  `azd pipeline config` è stato avviato.
- Aggiunta [Lezione 14: memoria e skill](./lesson-14-memory-and-skills/README.md) (in anteprima), che tratta
  la memoria tra conversazioni, l'isolamento degli utenti, l'eliminazione della memoria e le skill riutilizzabili con versione. I workflow
  SDK sono stati testati live; le `azd ai skill` operazioni CLI restano da verificare.

## 2 dicembre 2026

### Aggiunta
- **Scelta del tipo di agente** nella Lezione 1: agenti prompt Foundry, agenti prompt vocali e agenti ospitati;
  chiamate dirette all'API Responses; agenti dichiarativi Microsoft 365 Copilot e agenti con motore personalizzato; e
  l'harness Microsoft Copilot come scelta di runtime, non come un altro tipo di agente.
- Brevi collegamenti nelle Lezioni 4–7 spiegano perché il Developer Onboarding Agent usa un agente
  ospitato, come le toolbox si estendono tra i tipi di agente e in cosa differiscono i subagenti integrati dai peer A2A in rete.
- Un confronto per la produzione, una voce della checklist sulla governance del runtime e un esercizio di classificazione degli scenari
  nella Lezione 5, oltre a link aggiornati alle fonti in ogni lezione.

### Modificato
- Verificato l'aggiornamento rispetto alla documentazione Microsoft del **2 dicembre 2026**. L'harness Microsoft
  Copilot in Foundry resta in **(anteprima)**, con selezione solo in fase di creazione, senza supporto per
  modelli BYO e senza raccomandazioni per l'uso in produzione.
- Distinta l'anteprima dell'aggiornamento di Copilot Studio **(in anteprima)**, che crea un nuovo agente harness da un
  agente standard, dalla scelta di runtime disponibile solo in fase di creazione di Foundry.
- Corrette le indicazioni legacy: **Azure AI User → Foundry User**, gratuito/tracciamento sempre attivo →
  telemetria configurata esplicitamente con potenziali costi, migrazione in corso → esempio già migrato
  e affermazioni su Code Interpreter → esempio di coding basato solo sul modello effettivamente distribuito.
- Separato il networking privato dalla scelta di base dello/storage standard: la rete virtuale BYO
  supporta entrambi. Mantenuta la distinzione tra Hosted Agent e Capability Host.
- Contrassegnati i precedenti estratti dell'SDK Toolbox come storici o illustrativi e aggiunte le indicazioni aggiornate sulla gestione
  senza modificare gli esempi di codice o le dipendenze bloccate a versioni specifiche. Chiarito che la guida alla migrazione
  riporta le firme SDK di luglio e non le versioni attuali delle dipendenze.
- Sostituito il segnaposto sulle future opzioni di hosting nel README principale con la panoramica dei tipi di agente e
  portate al passato le indicazioni sul ritiro di GitHub Models.
- Ripristinati i link alle risorse ChatKit e A2A spostate, collegata la documentazione MCP di Learn anziché il relativo
  endpoint programmatico e rimossa dalla Lezione 4 una voce inesistente del piano di implementazione.

### Deprecato / Rimossi
- **i workflow dichiarativi di Foundry (in anteprima) ritirati il 1° dicembre 2026.** Usare un'orchestrazione
  basata sul codice con Microsoft Agent Framework in un agente ospitato. Questo non ritira i workflow di Agent
  Framework. Vedere le [indicazioni sulla migrazione del servizio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` resta un riferimento SDK di luglio 2026, non una guida alle modifiche del servizio.

## 13 luglio 2026

### Aggiunta
- **Igiene del repository per la condivisione pubblica** — rafforzata la protezione di `.gitignore` con una sezione dedicata a
  Python / notebook / segreti / e sistemi operativi (varianti dei file env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), mantenendo ogni elemento `*.env.example`
  sotto controllo delle versioni. Aggiunti questo `CHANGELOG.md`, una guida `AGENTS.md` per i collaboratori/e una skill del corso
  nei file.

### Modificato
- Preparato il repository per la condivisione pubblica: rimossi gli identificatori personali e degli ambienti live
  (relativi ad account, progetti, gruppi di risorse e identità) dalla documentazione pubblicata e spostato il report interno di analisi delle lacune di
  modernizzazione/fuori dal repository (; il riepilogo rivolto agli studenti si trova in questo
  registro delle modifiche).

## [2026 Foundry modernisation]

Aggiornamento completo di aspetti tecnici, terminologia e curriculum, per allineare il corso alla piattaforma
**Microsoft Foundry 2026** . Vedere `MIGRATION-GUIDE.md` per i dettagli della migrazione a livello di codice.

### Aggiunta
- **Lezione 5 – agenti ospitati in produzione** (`lesson-5-hosted-agents-production/`): Hosted Agents e
  Capability Hosts, Cosmos DB BYO / Storage / AI Search, memoria e persistenza dei thread,
  workflow di approvazione per Hosted MCP e checklist di governance.
- **Lezione 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definire gli strumenti una sola volta e gestirli
  centralmente, con un esempio eseguibile per usarli (`toolbox_agent.py`) che raggiunge una toolbox tramite un
  singolo endpoint MCP.
- **Lezione 7 – Multi-Agent e A2A** (`lesson-7-multi-agent-a2a/`): esporre un agente tramite l'aperto
  protocollo (Agent-to-Agent) A2A (`a2a_server.py`) e usare un agente remoto come peer
  (`a2a_client.py`). Convalidato dal vivo end-to-end.
- **Agente di raccomandazione delle attività** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementa lo Scenario 2 della Lezione 1 usando il server MCP remoto di GitHub come strumento.
- **Script di configurazione dell'archivio vettoriale** (`setup_vector_store.py`): crea e popola l'archivio vettoriale
  da cui dipende l'agente di ricerca dei dipendenti (a cui si faceva riferimento in precedenza ma che mancava).
- **Smoke test CI + controllo statico** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` job esegue
  `py_compile` e markdown-link-check a ogni PR/push; un `smoke` job esegue l'azione AI Smoke Test
  su un agente ospitato e distribuito (OIDC, `workflow_dispatch`).
- **Prerequisiti e indicazioni per la configurazione** aggiunti a ogni lezione e al README principale
  (Python 3.12+, `az login`, indicazioni sui modelli, costi e pulizia).
- **Nuovo documento di riferimento**: `MIGRATION-GUIDE.md`.

### Modifiche
- **Rebranding**: *Azure AI Foundry* → **Microsoft Foundry** in tutto il corso.
- **Migrazione dell'SDK** all'attuale interfaccia di Microsoft Agent Framework: gli esempi ora usano
  `agent-framework` `1.2.0` con `FoundryChatClient` e l' **Responses API**, sostituendo gli
  schemi `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` precedenti.
- **Dipendenze con versioni bloccate**: `requirements.txt` ora fissa le versioni di `agent-framework`, `agent-framework-foundry`
  e dei pacchetti correlati invece di installare versioni preliminari senza versioni bloccate, rendendo riproducibili gli esempi.
- **Variabili d'ambiente** allineate tra `deploy.py`, `agent.yaml`, `main.py` e il
  `.env.example` file.
- Diagrammi dell'architettura nel README e il catalogo degli agenti/degli scenari riscritti per corrispondere al codice distribuito.

### Correzioni
- Corretto il collegamento non funzionante nel README principale alla Lezione 4 (`lesson-4-agentdeployment`).
- Scritto il README della Lezione 3, in precedenza vuoto (valutazioni + osservabilità).
- Sostituito il `asyncio.get_event_loop().run_until_complete` schema nell'
  agente di raccomandazione dell'apprendimento.

### Obsoleto / Rimosso
- Rimosso ogni utilizzo dei modelli **GPT-4o / GPT-4.1** . Gli esempi di chat e valutazione ora usano
  **gpt-5.1**; gli esempi di programmazione usano **gpt-5-codex**.
- Documentato che **GitHub Models** è in fase di dismissione (30 luglio 2026); il corso offre tutti i modelli
  tramite Microsoft Foundry e non dipende da GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->