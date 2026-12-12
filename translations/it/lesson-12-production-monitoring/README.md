# Lezione 12: Monitorare gli agenti in produzione (tracing, KQL, valutazione continua)

> **Stato:** verificato il 10 dicembre 2026. Il tracing lato server è generalmente disponibile; il tracing lato client
> il tracing, la valutazione continua e gli Avvisi di valutazione sono in **(anteprima)**. Passaggi eseguiti
> su un progetto Microsoft Foundry live sono elencati in **Cosa è stato convalidato**.

[Lezione 3](../lesson-3-agent-evals/README.md) ti ha insegnato a valutare un agente prima del lancio e
ha introdotto l'osservabilità. Questa lezione riguarda il **dopo il lancio**: scopri cosa gli utenti reali
sperimentano, quanto è rapido e costoso e se la qualità peggiora, senza leggere manualmente i log.

## Cosa imparerai

- Collegare una risorsa **Application Insights** basata su un'area di lavoro a un progetto Foundry, in modo che ogni esecuzione dell'agente generi tracce.
- Aggiungere il **tracing lato client** (in anteprima) così il tuo codice e l'esecuzione dell'agente condividono lo stesso ID di traccia.
- Interrogare i dati di telemetria con **KQL**: per esaminare esecuzioni recenti, percentili di latenza, tasso di errore, uso dei token e costi.
- Associare una **regola di valutazione continua** (in anteprima) per valutare automaticamente un campione delle risposte live e poi esaminare i punteggi.
- Sapere cosa `azd ai agent monitor` fa (solo per gli agenti ospitati) e come si inseriscono gli avvisi.

## Prerequisiti

- Lezioni 1-3 completate; un progetto Microsoft Foundry con un `gpt-5.1` deployment; `az login` completato.
- Python 3.12+ e `pip install -r requirements.txt` nella radice del repository, oltre a
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Autorizzazioni per creare una risorsa Application Insights e un'area di lavoro Log Analytics, **Log Analytics Reader**
  su entrambe per eseguire query e **Foundry User** per l'identità gestita del progetto (necessaria per le regole di valutazione).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` e compilare i segnaposto.

## 1. Collegare Application Insights al progetto

Crea un'area di lavoro Log Analytics e una risorsa Application Insights basata su un'area di lavoro, quindi collegale:
nel portale Foundry scegli **Operazioni > Amministrazione** (oppure **Compila > Agenti > Tracce**) e **Connetti** una risorsa
Application Insights. Le tracce lato server per agenti prompt e ospitati vengono quindi inviate automaticamente;
non devi aggiungere codice.

Il portale esegue questa operazione con un solo clic. Per automatizzarla con uno script, crea le risorse con `az`, quindi aggiungi una connessione di progetto
di categoria `AppInsights` (la connessione è una risorsa figlia del progetto in ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Inserisci la stringa di connessione in `.env` come `APPLICATIONINSIGHTS_CONNECTION_STRING` e l'ID ARM del componente come
`APPINSIGHTS_RESOURCE_ID`. La creazione della risorsa App Insights crea anche un avviso *Anomalie di errore* di rilevamento intelligente
nel gruppo di risorse; ricordati di includerlo in [Pulizia](#clean-up).

## 2. Creare l'agente e generare tracce

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (il tracing lato client, **in anteprima**) configura l'esportatore di Azure Monitor, pone tre
domande tramite l'endpoint Responses del progetto e stampa un **ID di traccia**. Le richieste devono passare attraverso l'endpoint
del progetto con un `agent_reference`, altrimenti la valutazione continua non può intercettarle.
I prompt e le risposte **non** vengono registrati a meno che tu non passi `--record-content`; usalo solo in fase di sviluppo.
`--entra-auth` esporta usando la tua identità Entra invece della chiave della stringa di connessione (non verificato dal vivo).

I dati di telemetria impiegano alcuni minuti per comparire in Application Insights. Attendi una volta, poi esegui la query. Subito dopo aver
collegato Application Insights, il servizio può impiegare diversi minuti per iniziare a instradarvi gli span lato server:
durante il test live, le prime tre esecuzioni avviate subito dopo il collegamento hanno generato solo span lato client, mentre
quelle avviate in seguito ne hanno generati di entrambi i tipi. Se mancano gli span lato server, invia altre domande dopo una breve attesa.

## 3. Interrogare i dati di telemetria con KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

I prezzi qui sopra sono segnaposto; usa i valori correnti indicati nella pagina dei prezzi di Foundry.
Gli span degli agenti vengono inseriti nella tabella `dependencies` . I campi utilizzati dalle query, tutti osservati durante un'esecuzione live:

| Campo in `customDimensions` | Significato |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Quale agente e quale versione hanno generato lo span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modello richiesto e modello che ha risposto (la risposta riporta un suffisso con la data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token per chiamata al modello, sugli span `chat` span |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Collega una traccia a una conversazione o a una risposta |

Due aspetti sorprendono spesso:

- **Ogni esecuzione compare due volte..** Il servizio genera `invoke_agent <name>:<version>` e, con il tracing lato client,
  il tuo processo genera `invoke_agent <name>`. Lo span del servizio ha `gen_ai.agent.version`; le query sulle esecuzioni, sul volume e sugli
  errori mantengono solo quello, così ogni esecuzione viene conteggiata una sola volta.
- **I nomi dei modelli includono un suffisso con la data** (per esempio `gpt-5.1-2025-11-13`), quindi raggruppa per modello, non per nome della distribuzione.

Osservato nell'esecuzione live (3 domande): `chat` p50 di circa 1,7 s, servizio `invoke_agent` p50 di circa 2,5 s e
266 token di input più 505 di output. La query sugli errori non ha restituito righe perché non si sono verificati errori. Le query sui malfunzionamenti delle chiamate agli strumenti
per i malfunzionamenti (`execute_tool`) sono scritte allo stesso modo, ma **non sono state verificate dal vivo**: l'agente demo non ha strumenti.

## 4. Valutare il traffico live con la valutazione continua (in anteprima)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

La regola si attiva su `responseCompleted`, campiona una percentuale di risposte (`--sampling-rate`) e limita i costi con
`--max-hourly-runs` (il valore predefinito del servizio è 100 esecuzioni all'ora). Ogni risposta campionata diventa un'esecuzione di valutazione
valutata dagli evaluator (per impostazione predefinita: pertinenza, aderenza al compito, violenza). Usa una percentuale di campionamento bassa nel
traffico. Una `scheduled` variante (`--interval-hours`, `--max-traces`) valuta le tracce recenti a intervalli regolari; è
**in anteprima** e non è stata **verificata dal vivo**.

Risultato live: tre risposte hanno prodotto tre esecuzioni completate. La richiesta fuori tema che l'agente ha correttamente
rifiutato ha ottenuto 1,0 per la pertinenza e non ha superato tale soglia. Questo ricorda di esaminare gli errori prima di
agire di conseguenza: un rifiuto può essere la risposta giusta.

**Quale API?** Il corso usa `openai_client.evals.create` più `project_client.evaluation_rules.create_or_update`
perché è quella documentata attualmente nella pagina Learn sulla valutazione continua. L'SDK OpenAI stampa un avviso
`DeprecationWarning` che l'API Evals è deprecata, e Learn non ne fa menzione. Ricontrolla la pagina
prima di basarti su questa soluzione; questa lezione non ipotizza un'alternativa.

## 5. Monitorare i log live con `azd ai agent monitor`

Per un agente **ospitato** delle (Lezioni 4, 5 e 8) puoi trasmettere in streaming i log del container:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Non funziona per l'agente prompt di questa lezione. I flag sono stati verificati con `azd ai agent monitor
--help` (azd agents 1.3.1) ma il comando non è stato **verificato dal vivo**.

## 6. Avvisi e dashboard (prossimi passi)

Non verificato dal vivo, tranne per il fatto che la creazione di Application Insights crea anche una regola di avviso *Anomalie di errore* .
La scheda **Compila > Agenti > Monitoraggio** di Foundry mostra le valutazioni ricorrenti, il red teaming pianificato (in anteprima)
e gli Avvisi di valutazione (in anteprima). Le regole di avviso di Azure Monitor basate sulle tue query KQL (per esempio, un tasso di errore superiore a
una soglia) sono il passo successivo; creale a partire dalle query in `kql_queries.py`.

## Cosa è stato convalidato

Convalidato il 10 dicembre 2026 con azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 e openai 3.63.0, su un progetto live:
creazione delle risorse, connessione al progetto, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` e `errors` con il filtro finale su `gen_ai.agent.version`, confrontato
con un conteggio grezzo di entrambi i tipi di span; `trace`, `latency` e `tokens` in un'esecuzione precedente),
`create_evaluation_rule.py` (evaluator, continuous, list, results, pause, resume, delete) e pulizia.
La query `errors` non ha restituito righe perché non si sono verificati errori, quindi il relativo percorso di errore non è stato testato dal vivo.
**Non verificato dal vivo:** la regola pianificata, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
le query sui malfunzionamenti delle chiamate agli strumenti, le regole di avviso e le viste del portale. I test offline in
`tests/test_production_monitoring.py` non richiedono una connessione di rete.

## Pulizia

Elimina gli elementi in questo ordine. Prima le regole pianificate, così smettono di generare costi:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Risoluzione dei problemi

| Sintomo | Soluzione |
|---|---|
| Le query non restituiscono righe | Attendi alcuni minuti dopo l'esecuzione; verifica l'intervallo di tempo e `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | La macchina è lenta; imposta `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Le esecuzioni di valutazione terminano con errore | Chiama l'agente tramite l'endpoint Responses del progetto con un `agent_reference`. |
| Accesso negato alla regola di valutazione | Assegna all'identità gestita del progetto **Foundry User** sulla risorsa Foundry. |
| Query non autorizzata | Aggiungi **Log Analytics Reader** (e Privileged Monitoring Data Reader per le tabelle protette). |
| HTTP 429 dall'API di query | La funzione helper attende e riprova; riduci l'intervallo. |
| I conteggi sembrano raddoppiati | Stai conteggiando gli span lato client e lato servizio; filtra su `gen_ai.agent.version`. |

## Fonti

- [Configurare il tracing per gli agenti Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracing lato client (in anteprima)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Valutazione continua e pianificata (in anteprima)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard di monitoraggio degli agenti](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Passaggi successivi

- Usa questi segnali per migliorare l'agente nella [Lezione 9](../../../lesson-9-agent-optimizer).
- Blocca le release in base alle valutazioni e distribuisci in sicurezza nella [Lezione 13](../../../lesson-13-agent-cicd).
- Pianifica esecuzioni ricorrenti o attivate da eventi con [Lezione 10: routine](../lesson-10-routines/README.md) (in anteprima).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->