# Lezione 3: Valutazioni degli agenti con Microsoft Foundry

Benvenuti alla terza lezione del **"Building AI Agents from Zero to Production"** corso!

Nella [Lezione 2](../lesson-2-agent-development/README.md) avete creato agenti. In questa lezione
imparerete a rispondere a una domanda molto più difficile: **sono davvero validi?** Distribuire un agente che
funziona è facile; sapere se instrada correttamente, rimane ancorato ai vostri dati e usa i suoi
strumenti nel modo corretto è ciò che distingue una demo da un sistema di produzione.

In questa lezione tratteremo:

- Perché la valutazione degli agenti è importante e in cosa differisce dai test tradizionali
- La differenza tra **osservabilità**, **test di fumo**, e **valutazioni**
- Il flusso di lavoro multi-agente che andremo a misurare
- I valutatori integrati di **Microsoft Foundry** (pertinenza, aderenza ai dati, accuratezza delle chiamate agli strumenti e utilizzo dell'output degli strumenti)
- Una guida passo passo alla pipeline di valutazione in [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Come eseguirla e leggere i risultati

---

## Perché valutare gli agenti?

Un test unitario tradizionale verifica che `add(2, 2) == 4`. Gli agenti non funzionano così: la stessa
richiesta può produrre formulazioni diverse a ogni esecuzione, gli strumenti possono essere chiamati in ordini diversi e
la «correttezza» è spesso una questione di grado, non un valore booleano. Non è possibile verificare stringhe esatte.

Valutate invece gli agenti in base a **dimensioni della qualità** utilizzando *valutatori* (basati su modelli,
chiamati anche «LLM-as-a-judge») oltre a controlli deterministici sull'uso degli strumenti. Questo vi permette di capire, per esempio:

- La risposta ha davvero affrontato la domanda? (**pertinenza**)
- La risposta è supportata dai dati recuperati o l'agente ha avuto un'allucinazione? (**aderenza ai dati**)
- L'agente ha chiamato lo strumento corretto con gli argomenti giusti? (**accuratezza delle chiamate agli strumenti**)
- L'agente ha effettivamente utilizzato ciò che ha restituito lo strumento? (**utilizzo dell'output degli strumenti**)

### Tre livelli di qualità complementari

Non sono tecniche in competizione: un agente di produzione le usa tutte e tre:

| Livello | Domanda a cui risponde | Costo | Quando viene eseguito | Trattato in |
|-------|--------------------|------|--------------|------------|
| **Osservabilità / e tracciamento** | *Che cosa ha fatto l'agente, passo dopo passo?* | L'acquisizione e la conservazione della telemetria possono comportare costi | Continuamente in produzione, dopo la configurazione | Questa lezione |
| **Test di fumo** | *L'agente è raggiungibile e segue le istruzioni di base??* | Una o più chiamate al modello in tempo reale | Manualmente dopo la distribuzione, in questo corso | [Lezione 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Valutazioni** | *Quanto **buone** sono le risposte?* | Più lente, con costi calcolati in base all'uso del modello | Su richiesta / ogni notte / prima del rilascio | Questa lezione |

I test di fumo rispondono a «si è rotto?»; le valutazioni rispondono a «è valido?». Servono entrambi.

---

## Prerequisiti

1. Completate la [Lezione 2](../lesson-2-agent-development/README.md) (agenti + archivio vettoriale).
2. Un progetto **Microsoft Foundry** con il ruolo **Foundry User** e una distribuzione di chat per il valutatore. Consultate i [prerequisiti per la valutazione nel cloud](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** autenticato: `az login`.
4. **Python 3.12+** e l'ambiente virtuale della Lezione 2 attivato. Dalla directory principale del repository:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Riutilizzate le variabili della directory principale del repository `.env`:

   | Variabile | Scopo |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | L'endpoint del progetto Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Letto dagli agenti da `FoundryChatClient` **e** dall'helper di valutazione. |
   | `FOUNDRY_MODEL` | Distribuzione del modello su cui **vengono eseguiti gli** agenti (ad es. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Distribuzione per le richieste di programmazione (il valore predefinito è `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | L'archivio vettoriale della directory dei dipendenti creato nella Lezione 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Distribuzione del modello usata **dai valutatori** (il valore predefinito è `FOUNDRY_MODEL`, quindi `gpt-5.1`) |

> Anche i valutatori sono basati su un modello, quindi `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> determina quale distribuzione esegue la valutazione: non deve necessariamente essere lo stesso modello usato dai vostri
> agenti.

---

## Il flusso di lavoro che valuteremo

Per valutare qualcosa, prima bisogna eseguirlo. Questa lezione riutilizza il flusso di lavoro **Developer Onboarding**
multi-agente: un coordinatore di **triage** passa il controllo a tre specialisti.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Il flusso di lavoro è realizzato con l'orchestrazione **handoff** di Microsoft Agent Framework. Il punto
chiave per la valutazione è che **ogni turno dell'agente viene salvato sul server** e identificato da un
`response_id`. Questi sono gli ID che passiamo al servizio di valutazione.

---

## La pipeline di valutazione, passo dopo passo

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementa una pipeline in sei fasi. Ecco cosa fa ogni fase
e perché.

### Passaggio 1 — Eseguire il flusso di lavoro e tenere traccia degli ID delle risposte

L'esempio passa `store=True` nelle opzioni predefinite di ciascun agente e avvia `workflow.run(query, stream=True)`. Per ogni agente, registra ogni `AgentResponseUpdate.response_id`distinto. Un ID di risposta identifica una singola risposta del modello salvata, non un'intera conversazione. Le risposte salvate sono il materiale grezzo
per la valutazione: si valutano risposte *reali* con caratteristiche simili a quelle di produzione, non risposte
rigenerate.

### Passaggio 2 — Riepilogare i dati acquisiti

Un breve riepilogo mostra quante risposte ha prodotto ciascun agente, così potete verificare che il flusso di lavoro
abbia effettivamente coinvolto gli agenti che intendete valutare.

### Passaggio 3 — Recuperare le risposte finali

Per ogni agente, l'ultimo `response_id` viene recuperato tramite il client
compatibile con OpenAI del progetto (`project_client.get_openai_client().responses.retrieve(...)`) per visualizzare in anteprima il
testo che verrà valutato.

### Passaggio 4 — Creare la valutazione

Una valutazione viene creata con quattro valutatori integrati di Foundry: **valutatori integrati di Foundry**:

| Valutatore | `evaluator_name` | Che cosa misura |
|-----------|------------------|------------------|
| Pertinenza | `builtin.relevance` | La risposta affronta la richiesta dell'utente? |
| Aderenza ai dati | `builtin.groundedness` | La risposta è supportata dai dati recuperati/dagli strumenti (e non è frutto di allucinazioni?)? |
| Accuratezza delle chiamate agli strumenti | `builtin.tool_call_accuracy` | Sono stati chiamati gli strumenti giusti con gli argomenti corretti? |
| Utilizzo dell'output degli strumenti | `builtin.tool_output_utilization` | L'agente ha effettivamente usato i risultati degli strumenti nella risposta? |

Ogni valutatore viene inizializzato con la distribuzione specificata da `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Perché proprio questi quattro??** Pertinenza e aderenza ai dati misurano la *qualità della risposta*; I due valutatori degli strumenti misurano il
> comportamento *agentico* — l'aspetto che le metriche NLP tradizionali non rilevano affatto. In un sistema
> multi-agente che usa strumenti, è spesso nelle metriche degli strumenti che si nascondono le regressioni più significative.

### Passaggio 5 — Eseguire la valutazione

Le `response_id`acquisite vengono passate a `evals.runs.create(...)` come origine dati. Il
servizio riproduce ogni risposta salvata attraverso ciascun valutatore.

### Passaggio 6 — Monitorare e leggere i risultati

Al termine, l'esempio stampa il numero di risultati e un
**`report_url`** collegamento diretto al portale Foundry, dove è possibile esaminare i punteggi per metrica,
i conteggi di superamento/e fallimento e le singole risposte valutate. Un'esecuzione fallita o annullata genera un errore. L'esempio interrompe il polling dopo 15 minuti, ma questo **non** annulla l'esecuzione nel cloud. Usate l'ID stampato per controllare il portale.

---

## Esecuzione

```bash
python lesson-3-agent-evals/agent-evals.py
```

Per impostazione predefinita, valuta la prima query di esempio
(`"I'm new here! Has anyone worked at Microsoft here?"`). Sono incluse altre due query di esempio, una per l'apprendimento e una per la programmazione
in `run_evaluation_workflow()` : sostituite la variabile `query` per provare scenari di instradamento
che coinvolgono più agenti in una singola esecuzione.

Flusso previsto nella console:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Osservabilità e tracciamento

Le valutazioni indicano *quanto erano valide* le risposte; **l'osservabilità** spiega *che cosa è successo*
per produrle. Lo script di valutazione usa gli ID delle risposte salvate, senza abilitare il tracciamento né richiedere una risorsa Application Insights. Per attivarlo, connettete Application Insights al progetto, installate l'esportatore facoltativo nell'ambiente virtuale e abilitatelo una sola volta in `create_agents`, subito dopo aver creato `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Usate il tracciamento per analizzare un punteggio basso: per esempio, l'agente addetto ai dipendenti ha utilizzato la ricerca di file? Non registrate contenuti sensibili quando lavorate con dati reali dei dipendenti. L'acquisizione e la conservazione della telemetria possono comportare costi.

---

## Da «funziona» a «è valido»: come usarlo nella pratica

- **Controllo prima del rilascio.** Eseguite valutazioni su un insieme fisso di query rappresentative prima di
  promuovere un nuovo prompt o modello. Confrontate i punteggi con quelli della versione precedente: considerate un calo una
  regressione.
- **Indicatore di qualità notturno.** Pianificate la valutazione per rilevare eventuali derive causate da modifiche ai dati o alle
  dipendenze.
- **Affiancate i test di fumo.** Eseguite il test di fumo della [Lezione 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  su un endpoint distribuito. Usate le valutazioni secondo una pianificazione o prima del rilascio per un controllo più approfondito della qualità; in questo corso nessuno dei due controlli in tempo reale viene eseguito automaticamente a ogni merge.

---

## Nota sulla compatibilità dell'SDK

L'esempio usa il client OpenAI associato al progetto e il contratto di valutazione delle [risposte salvate](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Seguite la procedura mantenendo le dipendenze fissate per il corso. Se una metrica specifica per uno strumento non ha un punteggio, verificate che la risposta includesse effettivamente una chiamata allo strumento o il relativo output; una risposta che contiene solo un passaggio di controllo non è completa.

La libreria client OpenAI potrebbe mostrare un avviso di deprecazione relativo all'API Evals di OpenAI. Questo esempio chiama **l'endpoint del vostro progetto Foundry**, e non `api.openai.com`; per il contratto del servizio Azure, consultate la guida a Microsoft Foundry riportata sopra.

---

## Prossimi passi

La valutazione non si ferma al lancio. [La Lezione 12](../lesson-12-production-monitoring/README.md) valuta il traffico in tempo reale con la valutazione continua, la [Lezione 9](../lesson-9-agent-optimizer/README.md) usa un set di dati di valutazione per migliorare automaticamente un agente in (anteprima), mentre la [Lezione 13](../lesson-13-agent-cicd/README.md) trasforma le valutazioni e i test di fumo in controlli per le richieste pull.

---

## Risorse

- [Valutare modelli e applicazioni di IA generativa (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Valutatori integrati per l'IA generativa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Osservabilità in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrazione handoff degli agenti](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Panoramica di Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti basati su prompt in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usare il framework Microsoft Copilot con gli agenti basati su prompt (anteprima)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Annuncio del framework Microsoft Copilot e resilienza degli agenti ospitati](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti basati sul framework Microsoft Copilot in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Confronto tra agenti dichiarativi e con motore personalizzato per Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrazione di Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Panoramica del tracciamento degli agenti e considerazioni sui costi](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->