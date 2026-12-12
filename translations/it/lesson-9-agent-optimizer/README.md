# Lezione 9: Ottimizza il tuo agente con Agent Optimizer (anteprima)

Nella [Lezione 3](../lesson-3-agent-evals/README.md) hai misurato un agente. Ora lasci che Microsoft
Foundry **lo migliori per te**. L' **ottimizzatore di agenti** esegue il tuo agente su un piccolo set di test,
valuta le risposte, propone configurazioni migliori, valuta anche quelle e ti dice qual è la migliore.
Esamini la configurazione vincente, la applichi e la ridistribuisci.

> **Anteprima.** L'ottimizzatore di agenti e il comando `azd ai agent optimize` sono in **anteprima**
> (Microsoft Learn consultato il 10 dicembre 2026). Per te significa che comandi, flag e output possono
> cambiare da una versione all'altra; si applicano i
> [Termini supplementari per l'utilizzo delle anteprime di Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> e potrebbe essere necessario autorizzare l'abbonamento (Learn segnala un HTTP 400 con
> `optimize` come "subscription not on allow list"). Fissa le versioni degli strumenti e rileggi
> `azd ai agent optimize --help` prima di fare affidamento su un flag. Ogni esecuzione **richiama i tuoi modelli e il tuo
> agente**, e comporta quindi dei costi.

> **Cosa viene convalidato in questo repository.** Eseguito dal vivo il 10 dicembre 2026 con `azd` 1.40.2 e
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (flag diretti, `gpt-5.1` per entrambi i
> modelli, 2 candidati), `status`, `status --candidate`, `list`, `download`, `apply`, una
> ridistribuzione, seguita da un'invocazione del candidato vincente, e i comandi di pulizia (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Non verificato dal vivo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, e `cancel` su un processo in esecuzione
> (cancel su un processo già terminato restituisce un errore). I test offline verificano i comandi, i flag e i file di esempio.

## Obiettivi di apprendimento

Al termine di questa lezione sarai in grado di:

- Spiegare cosa modifica l'ottimizzatore di agenti: (istruzioni, descrizioni degli strumenti, modello) e cosa
  non modifica mai: (il tuo codice, la logica degli strumenti, i tipi dei parametri).
- Preparare un agente ospitato **per l'ottimizzatore** con `load_config()` e una cartella `.agent_configs/baseline/` .
- Scrivere un piccolo set di dati di valutazione con criteri a livello di attività ed eseguire il ciclo: baseline, set di dati,
  valutatore, obiettivo, candidati, stato, applicazione o distribuzione, download, annullamento ed elenco.
- Leggere la tabella dei risultati e decidere se un miglioramento del punteggio è reale.
- Scegliere tra **ottimizzare,**, **modificare personalmente le istruzioni** e **eseguire una valutazione della Lezione 3**.

---

## Prerequisiti

1. [Lezione 3](../lesson-3-agent-evals/README.md) (valutazioni) e
   [Lezione 4](../lesson-4-agentdeployment/README.md) (hai distribuito un agente ospitato dal codice sorgente).
2. Un progetto Microsoft Foundry in un'area geografica in cui sono disponibili
   [gli agenti ospitati](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   L'ottimizzazione degli agenti ospitati è disponibile ovunque siano disponibili gli agenti ospitati, tranne che in Norway East.
3. Ruoli: **Foundry User** nel progetto (per distribuire, invocare ed eseguire ottimizzazioni). Per creare un
   progetto o una distribuzione di modelli occorre un ruolo superiore: (Owner oppure Contributor insieme a un ruolo per l'assegnazione dei ruoli).
4. Una **`gpt-5.1` distribuzione** nel progetto. Questa lezione la usa per l'agente, il *modello di valutazione*
   (valuta le risposte) e il *modello di ottimizzazione* (genera i candidati). Usa `gpt-5.1` per tutti e tre.
   Controlla la [pianificazione del ritiro dei modelli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   prima di basarti su un modello.
5. Strumenti: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** e l'estensione
   **`azure.ai.agents` 1.3.1** dell'interfaccia (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Costi.** Un'esecuzione con 8 attività, 1 valutatore e 2 candidati valuta l'agente su
   (1 baseline + 2 candidati) x 8 righe, e il valutatore assegna un punteggio a ogni risposta. La formula di stima di Learn
   si trova in [Costo e utilizzo dei token di Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Né la stima né la cifra nel portale costituiscono un limite di spesa. Elimina ciò che crei; (vedi
   [Pulizia](#clean-up)).

> **Prima la sicurezza.** Durante un'esecuzione, l'ottimizzatore **richiama davvero gli strumenti del tuo agente,**, con le autorizzazioni dell'
> agente. Non ottimizzare mai un agente i cui strumenti scrivono, inviano o eliminano dati in un
> sistema reale. Gli strumenti di questa lezione leggono solo dati fittizi conservati in memoria.

---

## 1. Cosa fa l'ottimizzatore (e cosa non fa)

Fornisci all'ottimizzatore una **baseline,** (la configurazione caricata oggi dal tuo agente), un **set di dati,**
(attività con controlli,), **valutatori,** (il modo in cui assegnare i punteggi) e un **obiettivo.**. Quindi ripete questo ciclo:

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
| **Le istruzioni** (`instructions.md`) | Il codice Python, il framework o l'adattatore di hosting |
| **Le descrizioni degli strumenti** e dei parametri (`tools.json`) | La logica degli strumenti, i tipi di parametri, i valori predefiniti e i campi obbligatori |
| **Le competenze** (una `skills/` cartella, solo per gli agenti ospitati; non viene usata in questa lezione) | I tuoi dati, le fonti di conoscenza o l'infrastruttura |
| **Il modello** (solo se gli fornisci altre distribuzioni da esaminare `--target-model`) | Il set di dati e i valutatori |

Il tuo agente richiama `load_config()` all'avvio. Se non è in corso alcuna esecuzione, restituisce la baseline; durante un'
esecuzione, il servizio indirizza lo *stesso codice* verso un candidato, quindi non devi mai modificare il codice per provarne uno.

### Quale tipo di agente?

La panoramica di Learn afferma che gli **agenti basati su prompt** si ottimizzano dal portale Foundry, nella (scheda **Optimize**
e che gli) agenti ospitati **si ottimizzano tramite Azure Developer CLI. Questa lezione usa l'interfaccia della riga di comando, quindi l'obiettivo è** un piccolo
agente ospitato **.**. Gli agenti basati su prompt non richiedono modifiche al codice e il portale mostra una stima dei costi
prima dell'invio; è un buon motivo per provare in seguito il portale con un agente basato su prompt
([Avvio rapido: ottimizzare un agente basato su prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Ottimizzare, modificare a mano o valutare?

| Situazione | Usa |
| --- | --- |
| Non sai ancora se l'agente è valido | Prima una valutazione di [Lezione 3](../lesson-3-agent-evals/README.md) . Ottimizzare senza una baseline affidabile è uno spreco di denaro. |
| Un singolo problema evidente: (tono sbagliato, una regola mancante) | . Modifica personalmente le istruzioni. È più veloce e gratuito. |
| Molte piccole carenze in diverse attività, oppure vuoi provare in modo equo diverse riscritture e modelli | L'ottimizzatore: verifica ogni candidato sullo stesso set di dati. |
| Il problema riguarda il codice degli strumenti, i dati o il recupero delle informazioni | Correggi il codice o i dati. L'ottimizzatore modifica solo ciò che legge il modello. |
| L'agente ha già un punteggio vicino al massimo | Non c'è nulla da guadagnare: Learn considera "rumore" i miglioramenti inferiori a 0,03. |

---

## 2. L'esempio: un agente di onboarding volutamente debole

`onboarding-agent/` è un piccolo agente ospitato per un'azienda fittizia, (Contoso). Ha tre strumenti
di sola lettura: (trovare colleghi, trovare un percorso di apprendimento, ottenere una lista di controllo). La sua baseline è debole sul
proprio scopo, così l'ottimizzatore ha qualcosa da correggere:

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

Poiché le istruzioni di baseline dicono «dieci parole o meno», l'agente non può elencare una lista di controllo né
restituire codice funzionante, quindi la completezza rispetto ai criteri di ogni attività `ground_truth` è bassa. È questa la lacuna che l'ottimizzatore colma.

### Il set di dati

Un set di dati è un file **JSONL**: con un'attività per riga, un `name`identificatore `query`e, facoltativamente, criteri a livello di attività
`criteria` (ciascuno un `name` criterio specifico e verificabile `instruction`). I valutatori selezionati vengono eseguiti su ogni
attività; i criteri aggiungono controlli per ciascuna attività.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Durante l'apprendimento, limitati a 3-10 attività. Includi casi limite, (come un argomento sconosciuto o una richiesta fuori ambito,
perché)è proprio in questi casi che le istruzioni deboli falliscono.

---

## 3. Esercitazione pratica

Esegui tutto da `lesson-9-agent-optimizer`. Usa un nome di agente **nuovo e univoco**. . Gli agenti Foundry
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

*Osservazione: la baseline risponde in modo conciso, usando dieci parole o meno.*

> Se `init` indica che non hai effettuato l'accesso o tenta di clonare un modello da GitHub, eseguilo all'interno di
> un repository git, (il clone di questo corso,) e riprova; con `--debug` nel nostro caso ha funzionato quando
> la chiamata semplice non è riuscita. Nel nostro ambiente l'accesso era instabile; non si tratta di un comportamento documentato.

### Passaggio 2. Esegui l'ottimizzatore

La forma più semplice passa direttamente il set di dati e i valutatori. `builtin.task_adherence` valuta
se l'agente ha fatto quanto richiesto; `builtin.response_completeness` confronta ogni risposta con i criteri della
riga, `ground_truth`ed è questo che mette in luce una baseline troppo concisa.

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
| `--dataset` | Un file JSONL locale o un set di dati registrato, ad esempio `name:version`. |
| `--evaluator` | Un valutatore integrato o personalizzato. Ripeti il flag per aggiungerne altri. |
| `--eval-model` | Il modello che **valuta** le risposte. |
| `--optimize-model` | Il modello che **genera** i candidati (`gpt-5.1` in questo corso). Obbligatorio. |
| `--goal` | `improve_quality` (predefinito) oppure `reduce_cost`. |
| `--max-candidates` | Quanti candidati generare. Secondo Learn, 2 richiedono circa 5-10 minuti; il valore predefinito è 5. |
| `--target-model` | Altre distribuzioni da esaminare come modello di servizio. Usalo insieme a `--goal reduce_cost`. I modelli uguali a quello attualmente usato dall'agente vengono esclusi. |
| `--no-wait` | Invia l'operazione e restituisci l'ID invece di attendere. |

> `azd` La versione 1.40.2 con `azure.ai.agents` 1.3.1 **rifiuta l'agente legacy `eval.yaml`**. . Se i tuoi
> appunti precedenti ne parlano, crea una valutazione con `azd ai eval init` (consulta
> [Creare un set di dati di valutazione e i valutatori](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> e passa `--eval <name>`, oppure usa `--config` con un file di richiesta di ottimizzazione.

### Passaggio 3. Segui l'esecuzione

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Con 2 candidati e 8 attività, un'esecuzione dura circa 8-16 minuti. Un candidato può mostrare `-`
se la ricerca si blocca prima di terminare la convalida; l'esecuzione ha comunque esito positivo.

### Passaggio 4. Esamina un candidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Passaggio 5. Applica il vincitore, esamina le differenze e ridistribuisci

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` scrive il candidato in `.agent_configs/<candidate-id>/` e lo `azd deploy` distribuisce.
`azd ai agent optimize deploy --candidate <candidate-id>` crea la versione direttamente tramite l'API senza modificare i tuoi file. Learn consiglia
e poi `apply` per qualsiasi operazione che vada oltre un test `deploy` veloce,
perché così la modifica può essere esaminata e inclusa nel controllo del codice sorgente.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Passaggio 6. Confronta la baseline e la versione ottimizzata

Invoca di nuovo la stessa domanda e confronta il risultato con il Passaggio 1.

### Passaggio 7. Gestisci le esecuzioni

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funziona solo mentre un processo è in coda o in corso. `download` recupera un file che un candidato
dichiara, (ad esempio un report di analisi delle tracce); ricava i percorsi da
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Leggere i risultati

Esecuzione reale della convalida: (8 attività, 2 valutatori, `--max-candidates 2`, circa 16 minuti):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Come interpretarli:

- Il punteggio è un valore composito compreso tra 0,0 e 1,0. Learn considera rumore i miglioramenti inferiori a 0,03. Questo miglioramento
  (+0.28) è notevole, ma riguarda **8 attività**, quindi consideralo un segnale, non una prova.
- **Costo per attività** è importante. Il vincitore costa circa 2,7 volte di più per attività rispetto alla baseline.
- **Esamina le differenze prima della distribuzione.** Le istruzioni vincenti sono passate da una riga a circa 66
  e includono nomi e risposte citati e presi dal dataset. Questo è **overfitting sul set di test**.
  Verifica di nuovo l’agente aggiornato su attività che l’ottimizzatore non ha mai visto (un file di test, oppure una valutazione della Lezione 3
  di valutazione) prima di distribuirlo.
- Se tutti i candidati ottengono un punteggio inferiore alla baseline, non distribuirli. È un risultato valido.
- Quando la baseline ottiene già 1,0, il processo si interrompe in anticipo («tutti i candidati ottengono già
  punteggi perfetti»). Due esecuzioni di convalida lo hanno dimostrato: una baseline che soddisfa già i criteri di valutazione
  non lascia nulla da migliorare all’ottimizzatore, quindi rendi il dataset più difficile oppure evita l’ottimizzazione.

Risultati pratici della convalida:

- `builtin.task_adherence` da solo ha assegnato 1,0 a una baseline concisa, perché l’agente ha effettivamente seguito le proprie
  istruzioni. Aggiungere `builtin.response_completeness` più un `ground_truth` per riga è ciò che
  ha fatto emergere il problema. Scegli valutatori che misurino ciò che vuoi migliorare.
- Nei risultati scaricati per attività, le motivazioni del valutatore non citavano il livello di attività
  `criteria`, quindi non fare affidamento solo su di esse; usa `ground_truth` e i valutatori.
- In un’esecuzione, il candidato basato solo sugli strumenti ha ottenuto un punteggio inferiore alla baseline. I candidati possono essere peggiori.
- `apply` scrive `.agent_configs/<candidate>/`, una cartella di `baseline_opt_<job>` backup e imposta
  `OPTIMIZATION_CANDIDATE_ID` nel servizio `env` in `azure.yaml`, ed è così che
  `load_config()` seleziona il candidato dopo `azd deploy <service-name>`.
- La CLI riscrive `metadata.yaml` usando la chiave `tool_file` (al singolare).
- `azd ai agent init` ha scritto l’endpoint del progetto in `azure.yaml`; non includere quel file nel controllo del codice sorgente.

---

## Pulizia

Le esecuzioni dell’ottimizzatore lasciano risorse nel progetto. Eliminale al termine:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Eseguilo dalla cartella del progetto azd. `<service-name>` è la chiave in `services:` in `azure.yaml`,
che può essere diversa da quella dell’agente distribuito `name:`. azd rifiuta un nome di agente che non sia anche il nome di un
servizio. Mantieni `--force` dopo aver richiamato l’agente: senza questa impostazione, il servizio può rispondere con
HTTP 409 perché le sessioni impediscono l’eliminazione.

L’agente non è l’unica risorsa creata. Ogni processo registra anche una **valutazione**
(`agent_optimization_eval_...`), un `opt-inline-...` **dataset**, e un `eval-data-<timestamp>`
dataset per ogni esecuzione di valutazione. Nella convalida di questa lezione, tre processi hanno lasciato 3 valutazioni e
43 dataset (40 esecuzioni di valutazione). I comandi per le valutazioni provengono dall’estensione `azure.ai.evaluations`
e i comandi per i dataset dall’estensione separata `azure.ai.dataset` . Entrambe sono in
**Beta**, e il `microsoft.foundry` pacchetto non include nessuna delle due. Installale, quindi elimina gli
elementi rimasti dalla cartella del progetto azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

L’eliminazione di una valutazione rimuove le sue esecuzioni, ma non i relativi dataset, quindi elimina entrambi. Il prefisso `eval-data-`
viene usato anche per i dataset lasciati da altri `azd ai eval` flussi di lavoro, per esempio in
[Lezione 13](../lesson-13-agent-cicd/README.md), quindi apri un dataset e controlla le righe e l’ora di creazione
prima di eliminarlo in base al prefisso. Nella versione 1.3.1 non esiste il comando `optimize delete` , quindi i processi restano nella
`optimize list` cronologia.

---

## Risoluzione dei problemi

| Sintomo | Causa probabile | Soluzione |
| --- | --- | --- |
| `optimize` restituisce HTTP 400 | Abbonamento non autorizzato per l’anteprima | Chiedi al tuo referente Microsoft di concederti l’accesso (Learn). |
| `legacy optimization/eval configuration is not supported` | Un agente legacy `eval.yaml` o un file `--config` con una chiave di primo livello `agent` Usa i flag, | oppure `--eval`un file di richiesta di ottimizzazione aggiornato. |
| `a dataset is required` / `at least one evaluator is required` | Manca `--dataset` o `--evaluator` | Specificali entrambi. |
| `optimization_model ... required` | Nessun `--optimize-model` | Specifica un modello `gpt-5.1` distribuito. |
| Nessuna configurazione trovata all’avvio | `.agent_configs/baseline` non è distribuito | Tieni la cartella accanto a `main.py` e fuori da `.agentignore`. |
| Processo bloccato | Problema del servizio | `azd ai agent optimize cancel <operation-id>` e riprova. |
| HTTP 429 | Quota del modello condiviso | Attendi e riprova; usa meno righe e candidati. |

---

## Fonti

- [Che cos’è l’ottimizzatore di agenti?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Prepara il tuo agente per l’ottimizzazione](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Ottimizza le istruzioni, le competenze, gli strumenti e i modelli dell’agente](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Crea un dataset di valutazione e i relativi valutatori](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Costi e uso dei token dell’ottimizzatore di agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Guida introduttiva: ottimizza un agente ospitato](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Passaggi successivi

- Torna a [Lezione 3: Valutazioni degli agenti](../lesson-3-agent-evals/README.md) per creare valutatori più efficaci.
- Continua con [Lezione 12: Monitoraggio in produzione](../lesson-12-production-monitoring/README.md) per monitorare l’agente ottimizzato in produzione.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->