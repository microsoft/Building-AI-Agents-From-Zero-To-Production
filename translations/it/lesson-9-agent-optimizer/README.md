# Lezione 9: Ottimizza il tuo agente con Agent Optimizer (anteprima)

Nella [Lezione 3](../lesson-3-agent-evals/README.md) hai misurato un agente. Ora lasci che Microsoft
Foundry **lo migliori per te**. L' **ottimizzatore di agenti** esegue l'agente su un piccolo set di test,
valuta le risposte, propone configurazioni migliori, valuta anche quelle e ti dice quale ha vinto.
Esamini la configurazione vincente, la applichi e la ridistribuisci.

> **Anteprima.** L'ottimizzatore di agenti e il comando `azd ai agent optimize` sono in **anteprima**
> (Microsoft Learn consultato il 10 dicembre 2026). Per te questo significa che comandi, flag e output possono
> cambiare da una versione all'altra; si applicano le
> [Condizioni supplementari per l'utilizzo delle anteprime di Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> e potrebbe essere necessario autorizzare la sottoscrizione (Learn segnala un HTTP 400 con
> `optimize` come «sottoscrizione non inclusa nell'elenco di autorizzazione»). Fissa le versioni degli strumenti e rileggi
> `azd ai agent optimize --help` prima di fare affidamento su un flag. Ogni esecuzione **invoca i tuoi modelli e il tuo
> agente**, e quindi comporta dei costi.

> **Cosa è stato convalidato in questo repository.** Esecuzione live il 10 dicembre 2026 con `azd` 1.40.2 e
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (flag diretti, `gpt-5.1` per entrambi i
> modelli, 2 candidati), `status`, `status --candidate`, `list`, `download`, `apply`, una
> ridistribuzione seguita dall'invocazione del candidato vincente e i comandi di pulizia (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Non verificato live:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, né `cancel` su un'esecuzione in corso
> (annullare un'esecuzione completata restituisce un errore). I test offline controllano i comandi, i flag e i file di esempio.

## Obiettivi didattici

Al termine di questa lezione sarai in grado di:

- Spiegare cosa modifica l'ottimizzatore di agenti (le istruzioni, le descrizioni degli strumenti, il modello) e cosa
  non modifica mai (il tuo codice, la logica degli strumenti, i tipi di parametri).
- Preparare un agente ospitato **per l'ottimizzatore** con `load_config()` e una cartella `.agent_configs/baseline/` .
- Scrivere un piccolo set di dati di valutazione con criteri a livello di attività ed eseguire il ciclo: baseline, set di dati,
  valutatore, obiettivo, candidati, stato, applicazione o distribuzione, download, annullamento ed elenco.
- Leggere la tabella dei risultati e decidere se un aumento del punteggio è reale.
- Scegliere tra **ottimizzare**, **modificare autonomamente le istruzioni** ed **eseguire una valutazione della Lezione 3**.

---

## Prerequisiti

1. [Lezione 3](../lesson-3-agent-evals/README.md) (valutazioni) e la
   [Lezione 4](../lesson-4-agentdeployment/README.md) (hai distribuito un agente ospitato dal codice sorgente).
2. Un progetto Microsoft Foundry in un'area geografica in cui
   [sono disponibili gli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   L'ottimizzazione degli agenti ospitati è disponibile ovunque siano disponibili gli agenti ospitati, tranne che in Norvegia Est.
3. Ruoli: **Foundry User** nel progetto (per distribuire, invocare ed eseguire ottimizzazioni). La creazione di un
   progetto o di una distribuzione di modelli richiede un ruolo aggiuntivo: (Owner oppure Contributor insieme a un ruolo per l'assegnazione dei ruoli).
4. Una **`gpt-5.1` distribuzione** nel progetto. In questa lezione viene usata per l'agente, il *modello di valutazione*
   (valuta le risposte) e il *modello di ottimizzazione* (genera i candidati). Usa `gpt-5.1` per tutti e tre.
   Controlla il [programma di ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   prima di pianificare l'uso di un modello.
5. Strumenti: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** e l'estensione
   **`azure.ai.agents` 1.3.1** ; Python 3.12 o versione successiva. (`azd extension install azure.ai.agents`)Costi.
6. **Costo.** Un'esecuzione con 8 attività, 1 valutatore e 2 candidati valuta l'agente su
   (1 baseline + 2 candidati) x 8 righe, e il valutatore assegna un punteggio a ogni risposta. La formula di stima di Learn
   si trova in [Costo e utilizzo dei token di Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Né la stima né il valore mostrato nel portale costituiscono un limite di spesa. Elimina ciò che crei (vedi
   [Pulizia](#clean-up)).

> **Prima la sicurezza.** Durante un'esecuzione, l'ottimizzatore **invoca realmente gli strumenti del tuo agente**, con le
> autorizzazioni dell'agente. Non ottimizzare mai un agente i cui strumenti scrivono, inviano o eliminano dati in un
> sistema reale. Gli strumenti di questa lezione leggono solo dati fittizi conservati in memoria.

---

## 1. Cosa fa l'ottimizzatore (e cosa non fa)

Fornisci all'ottimizzatore una **baseline** (la configurazione caricata oggi dall'agente), un **set di dati**
(con attività e controlli), **valutatori** (per assegnare un punteggio) e un **obiettivo**. Quindi esegue un ciclo:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Modifica | Non modifica |
| --- | --- |
| **le istruzioni** (`instructions.md`) | il codice Python, il framework o l'adattatore di hosting |
| **le descrizioni degli strumenti** e dei parametri (`tools.json`) | la logica degli strumenti, i tipi di parametri, i valori predefiniti e i campi obbligatori |
| **le competenze** (una `skills/` cartella; solo per gli agenti ospitati, non usata in questa lezione) | i dati, le origini di conoscenza o l'infrastruttura |
| **il modello** (solo se gli fornisci altre distribuzioni da esaminare `--target-model`) | il set di dati e i valutatori |

L'agente carica `load_config()` all'avvio. Se non è in corso alcuna esecuzione, restituisce la baseline; durante un'
esecuzione, il servizio punta lo *stesso codice* a un candidato, quindi non devi mai modificare il codice per provarne uno.

### Quale tipo di agente?

La panoramica di Learn afferma che gli **agenti prompt** si ottimizzano dal portale Foundry (nella **scheda Ottimizza**
e che gli) agenti ospitati **si ottimizzano da Azure Developer CLI. Questa lezione usa la CLI, quindi l'obiettivo è** un piccolo
agente ospitato **.**. Per gli agenti prompt non servono modifiche al codice e il portale mostra una stima dei costi
prima dell'invio: un buon motivo per provare il portale in seguito con un agente prompt
([Guida introduttiva: ottimizzare un agente prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Ottimizzare, modificare manualmente o valutare?

| Situazione | Usa |
| --- | --- |
| Non sai ancora se l'agente è valido | Prima una [valutazione della Lezione 3](../lesson-3-agent-evals/README.md) . Ottimizzare senza una baseline affidabile è uno spreco di denaro. |
| Un singolo problema evidente (tono sbagliato, una regola mancante) | Modifica tu stesso le istruzioni. È più rapido e gratuito. |
| Molte piccole carenze in diverse attività oppure vuoi provare equamente più riscritture e modelli | L'ottimizzatore: verifica ogni candidato sullo stesso set di dati. |
| Il problema riguarda il codice degli strumenti, i dati o il recupero delle informazioni | Correggi il codice o i dati. L'ottimizzatore modifica solo ciò che legge il modello. |
| L'agente ottiene già un punteggio vicino al massimo | Non c'è nulla da migliorare: secondo Learn, i miglioramenti inferiori a 0.03 sono «rumore». |

---

## 2. L'esempio: un agente di onboarding volutamente debole

`onboarding-agent/` è un piccolo agente ospitato per un'azienda fittizia (Contoso). Dispone di tre strumenti
di sola lettura (per trovare colleghi, individuare un percorso formativo e ottenere una lista di controllo). La baseline è debole intenzionalmente
perché l'ottimizzatore abbia qualcosa da correggere:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` costituisce l'intera integrazione:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Poiché le istruzioni della baseline dicono «dieci parole o meno», l'agente non può elencare una lista di controllo né
restituire codice funzionante, quindi la completezza rispetto a ciascun criterio dell'attività `ground_truth` è bassa. È questa la lacuna che l'ottimizzatore colma.

### Il set di dati

Un set di dati è un file **JSONL**: con un'attività per riga, ciascuna con un `name`univoco, un `query`e criteri facoltativi a livello di attività
`criteria` (ciascuno è un `name` più un criterio specifico e verificabile `instruction`). I valutatori scelti vengono eseguiti per ogni
attività; i criteri aggiungono controlli per ciascuna attività.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Durante l'apprendimento, limitati a 3-10 attività. Includi casi limite (un argomento sconosciuto, una richiesta fuori ambito
come richiesta), perché è in questi casi che le istruzioni deboli falliscono.

---

## 3. Esercitazione pratica

Esegui tutto da `lesson-9-agent-optimizer`. Usa un nome di agente **nuovo e univoco**. Gli agenti Foundry
hanno nomi univoci all'interno di un progetto, quindi riutilizzare un nome crea una nuova versione di quell'agente.

### Passaggio 1. Crea il progetto azd e distribuisci la baseline

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Risultato osservato: la baseline risponde in modo conciso, con dieci parole o meno.*

> Se `init` indica che non hai effettuato l'accesso o tenta di clonare un modello da GitHub, eseguilo all'interno di
> un repository git (il clone di questo corso) e riprova; con `--debug` ha funzionato nel nostro caso, mentre
> la chiamata semplice non è riuscita. Nel nostro ambiente si è trattato di un accesso instabile, non di un comportamento documentato.

### Passaggio 2. Esegui l'ottimizzatore

La forma più semplice passa direttamente il set di dati e i valutatori. `builtin.task_adherence` stabilisce
se l'agente ha fatto quanto richiesto; `builtin.response_completeness` confronta ogni risposta con i criteri della
riga `ground_truth`, mettendo così in luce una baseline troppo concisa.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flag | Significato |
| --- | --- |
| `--dataset` | Un file JSONL locale oppure un set di dati registrato come `name:version`. |
| `--evaluator` | Un valutatore predefinito o personalizzato. Ripeti il flag per aggiungerne altri. |
| `--eval-model` | Il modello che **valuta le** risposte. |
| `--optimize-model` | Il modello che **genera i** candidati (`gpt-5.1` in questo corso). Obbligatorio. |
| `--goal` | `improve_quality` (predefinito) oppure `reduce_cost`. |
| `--max-candidates` | Numero di candidati da generare. Learn: 2 richiedono circa 5-10 minuti; il valore predefinito è 5. |
| `--target-model` | Altre distribuzioni da esaminare come modello di servizio. Usalo con `--goal reduce_cost`. Un modello identico a quello attuale dell'agente viene escluso. |
| `--no-wait` | Invia la richiesta e restituisce l'ID dell'operazione senza attendere. |

> `azd` 1.40.2 con `azure.ai.agents` 1.3.1 **rifiuta il parametro legacy agent `eval.yaml`**. Se le tue
> note meno recenti lo menzionano, crea una valutazione con `azd ai eval init` (vedi
> [Creare un set di dati di valutazione e i valutatori](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> e passa `--eval <name>`, oppure usa `--config` con un file di richiesta di ottimizzazione.

### Passaggio 3. Segui l'esecuzione

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Con 2 candidati e 8 attività, un'esecuzione richiede circa 8-16 minuti. Un candidato può risultare `-`
se la ricerca si blocca prima di completare la convalida; l'esecuzione può comunque riuscire.

### Passaggio 4. Esamina un candidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Passaggio 5. Applica il candidato vincente, esamina le differenze e ridistribuisci

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` scrive il candidato in `.agent_configs/<candidate-id>/` e lo `azd deploy` distribuisce.
`azd ai agent optimize deploy --candidate <candidate-id>` crea direttamente la versione tramite l'API senza modificare i tuoi file. Learn consiglia di
poi `apply` per tutto ciò che va oltre una prova rapida, `deploy` perché la modifica sarà quindi verificabile e inclusa nel controllo del codice sorgente.
Passaggio 6. Confronta la baseline e la versione ottimizzata

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Invoca di nuovo la stessa domanda e confronta il risultato con quello del passaggio 1.

Passaggio 7. Gestisci le esecuzioni

### funziona solo mentre un processo è in coda o in corso.

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` recupera un file che un candidato `download` dichiara
per esempio un rapporto di analisi delle tracce (; ricava i percorsi da)4. Leggi i risultati
`status <operation-id> --candidate <candidate-id> --output json`.

---

## Esecuzione reale durante la convalida

8 attività, 2 valutatori, (circa 16 minuti `--max-candidates 2`Come leggere i risultati:):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

.

- Il punteggio è un valore composito compreso tra 0,0 e 1,0. Learn considera rumore gli incrementi inferiori a 0,03. Questo incremento
  (+0.28) è elevato, ma riguarda **8 attività**, quindi consideralo un segnale, non una prova.
- **Costo per attività** è importante. Il vincitore costa circa 2,7 volte di più per attività rispetto alla baseline.
- **Controlla le differenze prima di distribuire.** Le istruzioni vincenti sono passate da una riga a circa 66
  e includono nomi e risposte citati dal set di dati. Questo è **un adattamento eccessivo al set di test**.
  Ripeti il test dell'agente con le istruzioni applicate su attività che l'ottimizzatore non ha mai visto (un file di test separato o una Lezione 3 di
  valutazione) prima di distribuirlo.
- Se tutti i candidati ottengono un punteggio inferiore alla baseline, non distribuirli. È un risultato valido.
- Se la baseline ottiene già 1,0, il processo si interrompe in anticipo («tutti i candidati raggiungono già
  punteggi perfetti»). Due esecuzioni di convalida lo hanno dimostrato: una baseline che soddisfa già i criteri di valutazione
  non lascia nulla da migliorare all'ottimizzatore, quindi rendi più difficile il set di dati oppure non eseguire l'ottimizzazione.

Risultati pratici della convalida:

- `builtin.task_adherence` da solo ha assegnato 1,0 a una baseline concisa, perché l'agente ha seguito la propria
  istruzione. Aggiungere `builtin.response_completeness` più un `ground_truth` per riga è ciò che
  ha messo in luce il punto debole. Scegli valutatori che misurino ciò che vuoi migliorare.
- Nei risultati scaricati per attività, le motivazioni del valutatore non citavano il
  `criteria`, quindi non fare affidamento solo su di esse; usa `ground_truth` e valutatori.
- In un'esecuzione, il candidato basato solo sugli strumenti ha ottenuto un punteggio inferiore alla baseline. I candidati possono essere peggiori.
- `apply` scrive `.agent_configs/<candidate>/`, una `baseline_opt_<job>` e imposta
  `OPTIMIZATION_CANDIDATE_ID` sotto il servizio `env` in `azure.yaml`, ed è così che
  `load_config()` seleziona il candidato in seguito `azd deploy <service-name>`.
- La CLI riscrive `metadata.yaml` usando la chiave `tool_file` (singolare).
- `azd ai agent init` ha scritto l'endpoint del progetto in `azure.yaml`; non includere quel file nel controllo del codice sorgente.

---

## Pulizia

Le esecuzioni dell'ottimizzatore lasciano risorse nel progetto. Eliminale al termine:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Eseguilo dalla cartella del progetto azd. `<service-name>` è la chiave in `services:` in `azure.yaml`,
che può essere diversa da quella dell'agente distribuito `name:`. azd rifiuta un nome agente che non sia anche un
nome di servizio. Mantieni `--force` dopo aver richiamato l'agente: senza di esso, il servizio può rispondere con
HTTP 409 perché le sessioni impediscono l'eliminazione.

L'agente non è l'unica risorsa creata. Ogni processo registra anche una **valutazione**
(`agent_optimization_eval_...`), un `opt-inline-...` **dataset**, e un `eval-data-<timestamp>`
dataset per ogni esecuzione di valutazione. Nella convalida di questa lezione, tre processi hanno lasciato 3 valutazioni e
43 dataset (40 esecuzioni di valutazione). I comandi di valutazione provengono dall'estensione `azure.ai.evaluations`
e i comandi per i dataset dall'estensione separata `azure.ai.dataset` . Entrambe sono
**Beta**, e il `microsoft.foundry` pacchetto non include né l'una né l'altra. Installale, poi elimina gli
elementi residui dalla cartella del progetto azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

L'eliminazione di una valutazione rimuove le relative esecuzioni, ma non i dataset, quindi elimina entrambi. Il `eval-data-`
prefisso viene usato anche per i dataset lasciati da altri `azd ai eval` flussi di lavoro, ad esempio nella
[Lezione 13](../lesson-13-agent-cicd/README.md), quindi apri un dataset e controlla le righe e la data di creazione
prima di eliminarlo in base al prefisso. Non esiste il `optimize delete` comando nella versione 1.3.1, quindi i processi rimangono nella
`optimize list` cronologia.

---

## Risoluzione dei problemi

| Sintomo | Causa probabile | Soluzione |
| --- | --- | --- |
| `optimize` restituisce HTTP 400 | La sottoscrizione non è autorizzata per l'anteprima | Chiedi al tuo referente Microsoft di concederti l'accesso (Learn). |
| `legacy optimization/eval configuration is not supported` | Un agente legacy `eval.yaml` oppure un `--config` file con una chiave `agent` di primo livello | Usa i flag, `--eval`oppure un file di richiesta di ottimizzazione aggiornato. |
| `a dataset is required` / `at least one evaluator is required` | Manca `--dataset` oppure `--evaluator` | Passa entrambi. |
| `optimization_model ... required` | Nessun `--optimize-model` | Passa un modello `gpt-5.1` distribuito. |
| Nessuna configurazione trovata all'avvio | `.agent_configs/baseline` non è distribuito | Mantieni la cartella accanto a `main.py` e al di fuori di `.agentignore`. |
| Processo bloccato | Problema del servizio | `azd ai agent optimize cancel <operation-id>` e riprova. |
| HTTP 429 | Quota del modello condivisa | Attendi e riprova; usa meno righe e candidati. |

---

## Fonti

- [Che cos'è l'ottimizzatore di agenti?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Preparare l'agente per l'ottimizzatore](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Ottimizzare le istruzioni, le competenze, gli strumenti e i modelli dell'agente](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Creare un set di dati di valutazione e i valutatori](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Costi dell'ottimizzatore di agenti e uso dei token](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Guida rapida: ottimizzare un agente ospitato](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Passaggi successivi

- Torna a [Lezione 3: valutazioni degli agenti](../lesson-3-agent-evals/README.md) per creare valutatori più efficaci.
- Prosegui con [Lezione 12: monitoraggio in produzione](../lesson-12-production-monitoring/README.md) per monitorare l'agente ottimizzato in produzione.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->