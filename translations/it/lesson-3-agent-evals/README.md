# Lezione 3: Valutazioni degli agenti con Microsoft Foundry

Benvenuti alla terza lezione del **"Creare agenti IA da zero alla produzione"** corso!

Nella [Lezione 2](../lesson-2-agent-development/README.md) hai creato degli agenti. In questa lezione
imparerai a rispondere a una domanda molto più difficile: **sono davvero efficaci?** Distribuire un agente che
funziona è facile; capire se instrada correttamente, si basa sui tuoi dati e usa i suoi
strumenti nel modo giusto è ciò che distingue una demo da un sistema di produzione.

In questa lezione vedremo:

- Perché la valutazione degli agenti è importante e in cosa differisce dai test tradizionali
- La differenza tra **osservabilità**, **test preliminari**, e **valutazioni**
- Il flusso di lavoro multi-agente che misureremo
- I **valutatori integrati di Microsoft Foundry** (rilevanza, aderenza ai dati, accuratezza delle chiamate agli strumenti, utilizzo dei risultati degli strumenti)
- Una procedura dettagliata della pipeline di valutazione in [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Come eseguirla e leggere i risultati

---

## Perché valutare gli agenti?

Un test unitario tradizionale verifica che `add(2, 2) == 4`. Gli agenti non funzionano così: la stessa
richiesta può produrre formulazioni diverse a ogni esecuzione, gli strumenti possono essere chiamati in ordini diversi e
spesso la «correttezza» è una questione di grado, non un valore booleano. Non è possibile verificare stringhe esatte.

Si valutano invece gli agenti in base a **dimensioni della qualità** usando *valutatori* (basati su modelli
chiamati anche «LLM-as-a-judge») oltre a controlli deterministici sull'uso degli strumenti. Questo permette di capire, ad esempio:

- La risposta affronta davvero la domanda? (**rilevanza**)
- La risposta è supportata dai dati recuperati oppure l'agente ha inventato informazioni? (**aderenza ai dati**)
- L'agente ha chiamato lo strumento giusto con gli argomenti corretti? (**accuratezza delle chiamate agli strumenti**)
- L'agente ha effettivamente usato i dati restituiti dallo strumento? (**utilizzo dei risultati degli strumenti**)

### Tre livelli complementari di qualità

Non sono tecniche in competizione: un agente di produzione le usa tutte e tre:

| Livello | Domanda a cui risponde | Costo | Quando viene eseguito | Trattato in |
|-------|--------------------|------|--------------|------------|
| **Osservabilità / e tracciamento** | *Che cosa ha fatto l'agente, passo dopo passo?* | Gratuito (sempre attivo) | Continuamente in produzione | Questa lezione |
| **Test preliminari** | *L'agente è raggiungibile e segue le istruzioni di base??* | Economico, pochi secondi | A ogni distribuzione | [Lezione 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Valutazioni** | *Quanto **sono buone** le risposte?* | Più lente, con costo calcolato in base all'uso del modello | Su richiesta / ogni notte / prima del rilascio | Questa lezione |

I test preliminari rispondono a «si è rotto?»; le valutazioni rispondono a «è efficace?». Servono entrambi.

---

## Prerequisiti

1. Completata la [Lezione 2](../lesson-2-agent-development/README.md) (agenti + archivio vettoriale).
2. Un progetto di **Microsoft Foundry** .
3. **Azure CLI** autenticata: `az login`.
4. **Python 3.12+** e le dipendenze del corso installate:

   ```bash
   pip install -r ../requirements.txt
   ```

5. Variabili d'ambiente (crea un file `.env` in questa cartella oppure esportale):

   | Variabile | Scopo |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Endpoint del progetto Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Gli agenti leggono il valore da `FoundryChatClient` **e** il codice ausiliario per la valutazione lo usa. |
   | `FOUNDRY_MODEL` | Distribuzione del modello su cui **vengono eseguiti gli** agenti (ad es. `gpt-5.1`). |
   | `VECTOR_STORE_ID` | Archivio vettoriale della rubrica dei dipendenti creato nella Lezione 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Distribuzione del modello usato **dai valutatori** (ha come valore predefinito `FOUNDRY_MODEL`, poi `gpt-5.1`) |

> Gli agenti usano `FoundryChatClient`, che legge la configurazione dalle variabili `FOUNDRY_`con prefisso
> . (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`)Il codice ausiliario per la valutazione nel cloud
> usa l'SDK `azure-ai-projects` e ripiega su `FOUNDRY_PROJECT_ENDPOINT` se
> `AZURE_AI_PROJECT_ENDPOINT` non è impostato: quindi le due `FOUNDRY_` variabili bastano per
> eseguire l'intera lezione.
>
> I valutatori sono a loro volta alimentati da un modello, quindi `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> determina quale distribuzione viene usata per la valutazione; non deve essere necessariamente lo stesso modello usato dai tuoi
> agenti.

---

## Il flusso di lavoro che valuteremo

Per valutare qualcosa, prima bisogna eseguirla. Questa lezione riutilizza il flusso di lavoro multi-agente **Developer Onboarding**
: un coordinatore di **smistamento** passa il lavoro a tre specialisti.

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

Il flusso di lavoro è realizzato con l'orchestrazione **handoff** del Microsoft Agent Framework. L'idea
fondamentale per la valutazione è che **ogni turno dell'agente viene salvato sul server** e identificato da un
`response_id`. Sono questi gli ID che forniamo al servizio di valutazione.

---

## La pipeline di valutazione, passo dopo passo

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementa una pipeline in sei passaggi. Ecco cosa fa ciascun passaggio
e perché.

### Passaggio 1 — Eseguire il flusso di lavoro e tenere traccia degli ID delle risposte

Il flusso di lavoro viene eseguito con `run_stream(...)`, e durante la ricezione degli eventi il codice registra gli
`response_id` e i `conversation_id` prodotti da ciascun agente. Le risposte salvate sono il materiale grezzo per la valutazione: si giudicano
risposte reali, simili a quelle di produzione, non risposte *rigenerate* e
artificiali.

### Passaggio 2 — Riepilogare i dati acquisiti

Un rapido riepilogo mostra quante risposte ha prodotto ciascun agente, così puoi verificare che il flusso di lavoro
abbia effettivamente coinvolto gli agenti che intendi valutare.

### Passaggio 3 — Recuperare le risposte finali

Per ogni agente, viene recuperata l'ultima `response_id` tramite il client
compatibile con OpenAI del progetto (`project_client.get_openai_client().responses.retrieve(...)`) per visualizzare in anteprima il
testo che verrà valutato.

### Passaggio 4 — Creare la valutazione

Viene creata una valutazione con quattro valutatori integrati di Foundry: **integrati**:

| Valutatore | `evaluator_name` | Che cosa misura |
|-----------|------------------|------------------|
| Rilevanza | `builtin.relevance` | La risposta soddisfa la richiesta dell'utente? |
| Aderenza ai dati | `builtin.groundedness` | La risposta è supportata dai dati recuperati dallo/strumento (e non è frutto di allucinazioni?)? |
| Accuratezza delle chiamate agli strumenti | `builtin.tool_call_accuracy` | Sono stati chiamati gli strumenti giusti con gli argomenti corretti? |
| Utilizzo dei risultati degli strumenti | `builtin.tool_output_utilization` | L'agente ha effettivamente usato nella risposta i risultati degli strumenti? |

Ogni valutatore viene inizializzato con la distribuzione specificata da `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Perché proprio questi quattro??** Rilevanza e aderenza ai dati misurano la *qualità della risposta*; i due valutatori relativi agli strumenti
> misurano il *comportamento agentico* : un aspetto che le metriche NLP tradizionali non colgono affatto. In un sistema multi-agente che usa strumenti, le metriche relative agli strumenti sono spesso il punto in cui si nascondono le regressioni più importanti.
> I valutatori relativi agli strumenti misurano il comportamento agentico, che le metriche NLP tradizionali non colgono affatto. In un sistema multi-agente che usa strumenti, è spesso nelle metriche relative agli strumenti che si nascondono le regressioni più importanti.

### Passaggio 5 — Eseguire la valutazione

Le `response_id`risposte acquisite `evals.runs.create(...)` vengono passate come origine dati. Il
servizio riproduce ogni risposta salvata applicando tutti i valutatori.

### Passaggio 6 — Monitorare e leggere i risultati

Il codice controlla l'esecuzione finché non è `completed` o `failed`, quindi stampa il numero dei risultati e un
**`report_url`** collegamento diretto al portale Foundry, dove puoi esaminare i punteggi di ogni metrica,
i conteggi/di esiti positivi e negativi e le singole risposte valutate.

---

## Esecuzione

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

Per impostazione predefinita, valuta la prima query di esempio
(`"I'm new here! Has anyone worked at Microsoft here?"`). Altre due query di esempio con intenti multipli
sono incluse in `run_evaluation_workflow()` : sostituisci la variabile `query` per provare scenari di instradamento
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

Le valutazioni indicano *quanto erano buone* le risposte; **l'osservabilità** indica *che cosa è successo*
per produrle: ogni passaggio tra agenti, chiamata agli strumenti, conteggio dei token e latenza. In Microsoft Foundry,
le esecuzioni degli agenti generano tracce OpenTelemetry che puoi visualizzare nel portale, e Agent Framework può
esportarle in Azure Monitor / Application Insights con una sola chiamata:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

Usa il tracciamento per **eseguire il debug di** un punteggio basso nella valutazione: se l'aderenza ai dati diminuisce, la traccia mostra
se lo strumento di ricerca nei file non ha restituito nulla oppure se ha restituito dati che l'agente ha poi ignorato (,
esattamente ciò che misura l'utilizzo dei risultati degli strumenti).

---

## Da «esecuzioni» a «efficacia»: come usarlo nella pratica

- **Verifica prima del rilascio..** Esegui valutazioni su un insieme fisso di query rappresentative prima di
  promuovere un nuovo prompt o modello. Confronta i punteggi con la versione precedente: considera un calo una
  regressione.
- **Indicatore di qualità notturno..** Pianifica la valutazione per rilevare eventuali derive dovute a modifiche dei dati o delle
  dipendenze.
- **Abbinala ai test preliminari..** Il [test preliminare della Lezione 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  è la verifica rapida a ogni distribuzione; le valutazioni sono la verifica di qualità più lenta e approfondita. Esegui il test economico
  a ogni merge e quello più costoso secondo una pianificazione o prima del rilascio.

---

## Nota sulla modernizzazione

Questo esempio è in fase di migrazione all'attuale superficie API di Foundry per Microsoft Agent Framework
(`agent_framework.foundry`). Se stai aggiornando il codice, consulta la
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) per le mappature verificate tra importazioni e client/prima e dopo
nel repository principale (ad esempio `AzureAIClient` -> `FoundryChatClient`, e per la creazione di strumenti ospitati tramite
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`). I concetti di valutazione e la pipeline in sei passaggi
descritti sopra non cambiano con questa migrazione.

---

## Risorse

- [Valutare modelli e applicazioni di IA generativa (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Valutatori integrati per l'IA generativa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Osservabilità in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orchestrazione handoff degli agenti](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->