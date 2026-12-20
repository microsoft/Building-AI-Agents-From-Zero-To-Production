# Lezione 12: Monitorare gli agenti in produzione (tracciamento, KQL, valutazione continua)

> **Stato:** verificato il 10 dicembre 2026. Il tracciamento lato server è generalmente disponibile; quello lato client
> il tracciamento, la valutazione continua e gli avvisi di valutazione sono in **(anteprima)**. I passaggi eseguiti
> su un progetto Microsoft Foundry attivo sono elencati in **Elementi convalidati**.

[La lezione 3](../lesson-3-agent-evals/README.md) ti ha insegnato a valutare un agente prima del lancio e
ha introdotto l'osservabilità. Questa lezione riguarda ciò che accade **dopo il lancio**: scopri cosa vivono gli utenti reali
quanto è rapido e costoso e se la qualità peggiora, senza dover leggere i log manualmente.

## Cosa imparerai

- Connettere una risorsa **Application Insights** basata su un'area di lavoro a un progetto Foundry, in modo che ogni esecuzione dell'agente generi tracce.
- Aggiungere il **tracciamento lato client** (in anteprima) per condividere lo stesso ID di traccia tra il codice e l'esecuzione dell'agente.
- Interrogare i dati telemetrici con **KQL**: per visualizzare esecuzioni recenti, percentili di latenza, tasso di errore, utilizzo dei token e costi.
- Associare una **regola di valutazione continua** (in anteprima) per assegnare automaticamente un punteggio a un campione delle risposte in tempo reale e poi esaminare i punteggi.
- Sapere cosa fanno gli `azd ai agent monitor` e dove si inseriscono gli avvisi (solo gli agenti ospitati) .

## Prerequisiti

- Lezioni 1-3 completate; un progetto Microsoft Foundry con una `gpt-5.1` distribuzione; `az login` completato.
- Python 3.12+ e `pip install -r requirements.txt` nella radice del repository, oltre a
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Autorizzazioni per creare una risorsa Application Insights e un'area di lavoro Log Analytics, **Log Analytics Reader**
  su queste risorse per eseguire query e **Foundry User** per l'identità gestita del progetto (necessaria alle regole di valutazione).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` e compilare i segnaposto.

## 1. Connettere Application Insights al progetto

Crea un'area di lavoro Log Analytics e una risorsa Application Insights basata su un'area di lavoro, quindi connettile:
nel portale Foundry scegli **Operazioni > Amministrazione** (oppure **Crea > Agenti > Tracce**) e **Connetti** una risorsa
Application Insights. Le tracce lato server per agenti di prompt e ospitati vengono quindi inviate automaticamente;
non devi aggiungere codice.

Il portale esegue questa operazione con un solo clic. Per automatizzarla con uno script, crea le risorse con `az`e poi aggiungi una connessione al progetto
di categoria `AppInsights` (la connessione è una risorsa figlio del progetto in ARM):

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
`APPINSIGHTS_RESOURCE_ID`. La creazione della risorsa App Insights crea anche una regola di avviso *Failure Anomalies* di rilevamento intelligente
nel gruppo di risorse; ricordati di includerla in [Pulizia](#clean-up).

## 2. Creare l'agente e generare tracce

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (il tracciamento lato client, **in anteprima**) configura l'esportatore di Azure Monitor, pone tre
domande tramite l'endpoint Responses del progetto e stampa un **ID di traccia**. Le richieste devono passare attraverso l'endpoint del
progetto con un `agent_reference`, altrimenti la valutazione continua non può rilevarle.
I prompt e le risposte **non** vengono registrati, a meno che non passi `--record-content`; usalo solo in fase di sviluppo.
`--entra-auth` esporta usando la tua identità Entra anziché la chiave della stringa di connessione (non verificato in tempo reale).

I dati telemetrici impiegano alcuni minuti per comparire in Application Insights. Attendi una volta, poi esegui la query. Subito dopo aver
connesso Application Insights, il servizio può impiegare alcuni minuti per iniziare a instradare gli span lato server:
nel controllo dal vivo, le prime tre esecuzioni avviate subito dopo la connessione hanno prodotto solo span lato client, mentre
quelle avviate più tardi ne hanno prodotti di entrambi i tipi. Se mancano gli span lato server, invia altre domande dopo una breve attesa.

## 3. Interrogare i dati telemetrici con KQL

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

I prezzi riportati sopra sono segnaposto; usa i valori aggiornati nella pagina dei prezzi di Foundry.
Gli span dell'agente vengono inseriti nella tabella `dependencies` . I campi utilizzati dalle query, tutti osservati durante un'esecuzione dal vivo:

| Campo in `customDimensions` | Significato |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Quale agente e versione hanno prodotto lo span |
| `gen_ai.request.model`, `gen_ai.response.model` | Modello richiesto e modello che ha risposto (la risposta include un suffisso con la data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Token per chiamata al modello, sugli `chat` span |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Associare una traccia a una conversazione o a una risposta |

Due aspetti sorprendono spesso:

- **Ogni esecuzione compare due volte.** Il servizio genera `invoke_agent <name>:<version>` e, con il tracciamento lato client,
  il tuo processo genera `invoke_agent <name>`. Lo span del servizio ha `gen_ai.agent.version`; le query su esecuzioni, volume e
  errori mantengono solo quello, così ogni esecuzione viene conteggiata una volta.
- **I nomi dei modelli hanno un suffisso con la data** (ad esempio `gpt-5.1-2025-11-13`), quindi raggruppa per modello, non per nome della distribuzione.

Osservato durante l'esecuzione dal vivo (3 domande): `chat` p50 di circa 1,7 s, servizio `invoke_agent` p50 di circa 2,5 s e
266 token di input più 505 di output. La query degli errori non ha restituito righe perché non si è verificato alcun errore. Le query sugli errori di chiamata agli strumenti
per gli errori (`execute_tool`) sono scritte allo stesso modo, ma **non sono state verificate dal vivo**: l'agente demo non ha strumenti.

## 4. Assegnare punteggi al traffico in tempo reale con la valutazione continua (in anteprima)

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
a cui gli evaluator assegnano un punteggio (impostazione predefinita: pertinenza, aderenza all'attività, violenza). Usa una percentuale di campionamento bassa nel
traffico. Una `scheduled` variante (`--interval-hours`, `--max-traces`) assegna periodicamente un punteggio alle tracce recenti; è
**in anteprima** e **non è stata verificata dal vivo**.

Risultato dal vivo: tre risposte hanno prodotto tre esecuzioni completate. La richiesta fuori tema che l'agente ha correttamente
rifiutato ha ottenuto 1,0 per la pertinenza e non ha superato la soglia. Questo ricorda di esaminare gli errori prima di
intervenire: un rifiuto può essere la risposta giusta.

**Quale API?** Il corso usa `openai_client.evals.create` più `project_client.evaluation_rules.create_or_update`
perché è ciò che la pagina Learn sulla valutazione continua documenta attualmente. L'SDK OpenAI stampa un messaggio
`DeprecationWarning` che indica che l'API Evals è deprecata, e Learn non ne fa menzione. Ricontrolla la pagina
prima di basarti su questa soluzione; questa lezione non ipotizza un'alternativa.

## 5. Monitorare i log in tempo reale con `azd ai agent monitor`

Per un agente **ospitato** nelle (lezioni 4, 5 e 8) puoi trasmettere in streaming i log del contenitore:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Non funziona con l'agente di prompt di questa lezione. I flag sono stati controllati con `azd ai agent monitor
--help` (azd agents 1.3.1) ma il comando **non è stato verificato dal vivo**.

## 6. Avvisi e dashboard (cosa fare poi)

Non verificato dal vivo, tranne per il fatto che la creazione di Application Insights genera anche una regola di avviso *Failure Anomalies* .
La scheda **Crea > Agenti > Monitoraggio** di Foundry mostra le valutazioni ricorrenti, il red teaming pianificato (in anteprima)
e gli avvisi di valutazione (in anteprima). Le regole di avviso di Azure Monitor basate sulle tue query KQL (ad esempio un tasso di errore superiore a
una soglia) sono il passaggio successivo; creale a partire dalle query in `kql_queries.py`.

## Elementi convalidati

Convalidato il 10 dicembre 2026 con azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 e openai 3.63.0, su un progetto attivo:
creazione delle risorse, connessione al progetto, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` e `errors` con il filtro finale su `gen_ai.agent.version`, verificato
rispetto al conteggio non filtrato di entrambi i tipi di span; `trace`, `latency` e `tokens` durante un'esecuzione precedente),
`create_evaluation_rule.py` (evaluator, continuous, list, results, pause, resume, delete) e pulizia.
La `errors` query non ha restituito righe perché non si è verificato alcun errore, quindi il relativo percorso di errore non è stato testato dal vivo.
**Non verificato dal vivo:** la regola pianificata, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
le query sugli errori di chiamata agli strumenti, le regole di avviso e le visualizzazioni del portale. I test offline in
`tests/test_production_monitoring.py` non richiedono una connessione di rete.

## Pulizia

Elimina gli elementi nell'ordine seguente. Prima le regole pianificate, così smettono di generare costi:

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
| Le query non restituiscono righe | Attendi qualche minuto dopo l'esecuzione; verifica l'intervallo di tempo e `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Macchina lenta; imposta `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Le esecuzioni di valutazione terminano con un errore | Chiama l'agente tramite l'endpoint Responses del progetto con un `agent_reference`. |
| Accesso negato alla regola di valutazione | Assegna all'identità gestita del progetto il ruolo **Foundry User** nella risorsa Foundry. |
| Query non autorizzata | Aggiungi **Log Analytics Reader** (e Privileged Monitoring Data Reader per le tabelle protette). |
| Errore HTTP 429 dall'API di query | La funzione helper attende e riprova; riduci l'intervallo. |
| I conteggi sembrano raddoppiati | Stai conteggiando gli span lato client e lato servizio; filtra su `gen_ai.agent.version`. |

## Fonti

- [Configurare il tracciamento per gli agenti Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracciamento lato client (in anteprima)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Valutazione continua e pianificata (in anteprima)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Dashboard di monitoraggio degli agenti](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Passaggi successivi

- Usa questi segnali per migliorare l'agente nella [lezione 9](../../../lesson-9-agent-optimizer).
- Impedisci il rilascio se le valutazioni non sono superate e distribuisci in sicurezza nella [lezione 13](../../../lesson-13-agent-cicd).
- Pianifica esecuzioni ricorrenti o basate su eventi con [lezione 10: routine](../lesson-10-routines/README.md) (in anteprima).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->