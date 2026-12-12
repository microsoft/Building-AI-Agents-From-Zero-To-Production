# Lezione 10: Eseguire agenti secondo una pianificazione o un evento con le routine (anteprima)

> **Anteprima.** Le routine e l'estensione `azd ai routine` sono in anteprima e possono cambiare. Questa lezione è stata verificata rispetto a Microsoft Learn e al servizio live il 10 dicembre 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Finora avviavi tu ogni esecuzione dell'agente. Una **routine** indica a Microsoft Foundry di richiamare un agente quando si attiva un trigger: a un'ora specifica, secondo una pianificazione cron o quando arriva un evento. In questa lezione crei un piccolo agente «riepilogo stand-up», lo esegui con una routine una tantum e una routine cron, esamini le esecuzioni ed elimini tutto.

## Elementi verificati

| Parte | Stato |
|------|--------|
| Test offline (`tests/test_routines.py`): schema YAML, intervallo cron minimo, logica helper, comandi README, nessun identificatore | Superati in locale; CI li esegue a ogni pull request |
| Creazione dell'agente e delle routine con l'SDK Python; una routine una tantum e una `*/5` routine cron si sono attivate e concluse entrambe; `enable`, `disable`, `dispatch`, `list`, `delete` | Esecuzione live il 10 dicembre 2026 |
| `azd ai routine create --file`, `show`, `delete` | Esecuzione live. `list` ha restituito «Nessuna routine trovata» mentre erano presenti delle routine; usa l'SDK `list` (consulta [Risoluzione dei problemi](#troubleshooting)) |
| Lettura della risposta dell'agente per un'esecuzione di routine | **Non verificato.** Il record dell'esecuzione fornisce un `response_id`, ma il recupero tramite Responses API ha restituito 404 nel nostro test |
| Trigger di eventi (`github_issue`, Teams `custom`) | **Non eseguito.** Richiedono una connessione GitHub o Teams; sono descritti solo sulla base di Learn |
| `azd ai routine update`, e `create` con `--trigger/--at/--time-zone` flag | **Non eseguito live** |

## Obiettivi di apprendimento

- Spiegare che cos'è una routine e cosa non è.
- Scegliere un trigger (una tantum, ricorrente, evento) e rispettarne i limiti.
- Scrivere una routine in un file YAML o crearla dalla riga di comando o con Python.
- Consultare la cronologia delle esecuzioni, sospendere una routine e **eliminarla** per smettere di consumare token.

## Prerequisiti

- Lezioni 1-2 (un agente basato su prompt) e, per il caso ospitato, [Lezione 4](../lesson-4-agentdeployment/README.md) e [Lezione 5](../lesson-5-hosted-agents-production/README.md).
- Un progetto Microsoft Foundry con un `gpt-5.1` deployment, in una [area geografica supportata](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (non UK West, Switzerland West, Japan West, UAE North o Norway East).
- Il ruolo **Foundry User** o superiore (o superiore) nel progetto.
- Python 3.12+, Azure CLI (`az login`) e Azure Developer CLI (`azd`) con l'estensione routines: `azd ext install azure.ai.routines`.

> **Costi.** Una routine continua ad attivarsi e ogni attivazione esegue il modello, finché non la elimini. Elimina tutte le routine che crei. La sezione [Pulizia](#clean-up) deve essere la prima cosa a cui pensi, non l'ultima.

## 1. Che cos'è una routine

Una routine è una regola memorizzata: **un trigger** più **un'azione**. Quando si attiva il trigger, Foundry richiama l'agente con l'input memorizzato. Una routine non è:

| Non è | Perché |
|-----------|-----|
| Una chiamata [A2A](../lesson-7-multi-agent-a2a/README.md) a un agente | A2A è un agente che ne chiama un altro mentre aspetti. Una routine non ha un chiamante: il chiamante è la piattaforma, in un momento successivo. |
| Un job CI o un cron sul tuo computer | Viene eseguita in Foundry, con l'identità dell'agente, anche quando il portatile è spento. |
| Il ciclo dell'agente ospitato | Un agente ospitato esegue il tuo codice quando viene chiamato. Una routine decide *quando* chiamarlo. Lo strumento di promemoria, disponibile solo per gli agenti ospitati, consente invece a un agente di pianificare autonomamente le proprie esecuzioni. |

### Trigger

| Trigger `type` | Si attiva | Limiti |
|----------------|-------|--------|
| `schedule` | Con un'espressione cron a 5 campi | Almeno 5 minuti tra un'esecuzione e l'altra (il servizio rifiuta `*/2 * * * *`); `time_zone` obbligatorio (nome IANA o Windows) |
| `timer` | Una volta, a un'ora in formato ISO 8601 con offset UTC | Una sola esecuzione; non si ripete |
| `github_issue` | Quando un problema viene aperto o chiuso | Richiede una connessione GitHub, un proprietario, un repository e `issue_event` |
| `custom` (Teams) | Per un nuovo messaggio in un canale | Richiede una connessione Teams e i dettagli del canale |

### Azione, input e identità

- L'azione è `invoke_agent_responses_api` (protocollo Responses) oppure `invoke_agent_invocations_api`. Specifica la destinazione usando esattamente uno tra `agent_name` e `agent_endpoint_id`. Gli agenti basati su prompt e quelli ospitati funzionano; gli agenti workflow no.
- `input` è ciò che riceve l'agente. Per i trigger di eventi, il payload dell'evento lo sostituisce.
- Per impostazione predefinita, la routine viene eseguita con l'identità dell' **agente**. `authorization.identity: creator` la esegue come te, ma puoi impostarla solo quando crei la routine.
- I dispatch non riusciti vengono ritentati (fino a 5 tentativi). Un'esecuzione viene contrassegnata come completata quando l'endpoint dell'agente accetta la chiamata con uno stato 2xx, non quando l'agente termina il proprio lavoro.

### File YAML o riga di comando?

| Usa | Quando |
|-----|------|
| Un file YAML (`--file`, oppure `manage_routines.py create FILE`) | Esaminabile, ripetibile, inseribile nel controllo del codice sorgente |
| Flag (`azd ai routine create --trigger ...`) | Un esperimento rapido |

**I nomi dei campi variano a seconda dello strumento.** I file in [`routines/`](../../../lesson-10-routines/routines) usano i nomi camelCase `azd` si aspetta (`cronExpression`, `timeZone`, `agentName`). `azd` rifiutati snake_case in `--file` nel nostro test. REST API e SDK Python usano snake_case (`cron_expression`), quindi `manage_routines.py` converte per te.

## 2. Crea l'agente di destinazione

L'agente di esempio contiene solo istruzioni: trasforma alcuni appunti in un riepilogo stand-up di tre punti. Imposta l'endpoint, quindi crealo.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Visualizza in anteprima una routine senza inviarla

`--dry-run` convalida il file (intervallo cron minimo, fuso orario, un trigger, un campo agente) e stampa il corpo della richiesta dell'SDK. Non viene creato nulla.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Eseguila una volta, tra cinque minuti

`--run-in-minutes` sostituisce la data segnaposto del file con «ora più N minuti» in UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Subito dopo la creazione, `runs` mostra già un'esecuzione, `Running` nella fase `queued`. Eseguila di nuovo dopo che è trascorso l'orario: diventa `Finished` / `completed`, con `attempt_source` `timer_delivery`, un `response_id` e un `task_id`. Nel nostro test, l'esecuzione è terminata circa un secondo dopo l'orario di attivazione.

Attiva una routine su richiesta con `dispatch`; l'input si applica solo a questa esecuzione:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Esegui secondo una pianificazione, poi sospendila

Crea la routine per i giorni feriali, elencala, quindi disabilitala e riabilitala. Una routine disabilitata non si attiva mai.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

I due `*.disabled.yaml` file mostrano routine create con `enabled: false`: un riepilogo del venerdì e una che usa `authorization.identity: creator`. Creale disabilitate, leggile con `show`, e abilita solo quelle che vuoi effettivamente usare.

## 6. Lo stesso con `azd`

`azd` legge gli stessi file. I comandi richiedono l'endpoint di un progetto (`-p`, oppure `azd ai project set`) e una sessione autenticata `az` . Su una macchina lenta, la prima chiamata può non riuscire con un errore di accesso finché il token di Azure CLI non viene memorizzato nella cache; esegui `az account get-access-token` una volta e riprova.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

I flag servono per esperimenti rapidi, ad esempio `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Il tipo di trigger, il tipo di azione e l'identità di dispatch possono essere impostati solo al momento della creazione; `update` modifica il resto. Esegui `azd ai routine create --help` per l'elenco completo.

## Pulizia

Elimina **prima le routine, poi l'agente**. Una routine lasciata attiva continua a richiamare un agente che non esiste più oppure continua a consumare token se l'agente esiste. I nomi per cui non è mai stata creata una risorsa restituiscono semplicemente «non trovato».

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` dovrebbe mostrare che non è rimasto nulla di tuo prima che elimini l'agente.

## Verifica le parti offline

Dalla radice del repository: `python -m unittest discover -v -s tests -p test_routines.py`. Non richiede accesso ad Azure.

## Risoluzione dei problemi

| Sintomo | Causa e soluzione |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervallo cron inferiore a 5 minuti. Usa `*/5` o un intervallo maggiore. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Hai passato al comando `azd` di creazione un file snake_case . Usa camelCase oppure crealo con `manage_routines.py`. |
| `azd` non riesce con `AzureDeveloperCLICredential: exit status 1` | Recupero lento del `az` token. Esegui `az account get-access-token` una volta, poi riprova. |
| `azd ai routine list` dice «Nessuna routine trovata» | Rilevato nella versione 1.0.0 mentre il servizio aveva delle routine. Usa `python manage_routines.py list`. |
| Una routine una tantum non si attiva mai | `at` è nel passato, non ha un offset UTC oppure la routine è disabilitata. |
| 404 durante il recupero del `response_id` | rilevato nel nostro test; leggi invece il record dell'esecuzione da `runs` . |
| Errore di autorizzazione | Devi avere il ruolo Foundry User o superiore nel progetto. |

## Passaggi successivi

- Monitora le esecuzioni delle routine, i costi e gli errori in [Lezione 12: monitoraggio in produzione](../lesson-12-production-monitoring/README.md).
- Confronta con le chiamate da agente ad agente in [Lezione 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Fonti

- [Eseguire agenti con le routine (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Strumento di promemoria per agenti ospitati (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->