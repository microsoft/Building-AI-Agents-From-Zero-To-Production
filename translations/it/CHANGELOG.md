# Registro delle modifiche

Tutte le modifiche degne di nota a **Building AI Agents from Zero to Production** sono documentate qui.

Il formato si basa su [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Questo corso è un programma didattico in continua evoluzione, non un pacchetto software con versioni, quindi le voci sono raggruppate
in base alla data in cui è stato introdotto un insieme di modifiche, anziché in base a un numero di versione semantico.

## 13 luglio 2026

### Aggiunto
- **Pulizia del repository per la condivisione pubblica** — rafforzata `.gitignore` con una sezione dedicata a
  Python / notebook / segreti / sistemi operativi (varianti dei file env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), mantenendo ogni `*.env.example`
  tracciato. Aggiunti questo `CHANGELOG.md`, una `AGENTS.md` guida per i collaboratori/e le competenze del corso per gli agenti
  file.

### Modificato
- Preparato il repository per la condivisione pubblica: rimossi dagli identificatori personali e degli ambienti attivi
  (nomi di account, progetti, gruppi di risorse e identità) dalla documentazione pubblicata e spostato il report interno di analisi delle lacune della
  modernizzazione/fuori dal repository (il relativo riepilogo per gli studenti è disponibile in questo
  registro delle modifiche).

## [2026 Foundry modernisation]

Un aggiornamento completo degli aspetti tecnici, della terminologia e del programma didattico, in linea con la piattaforma
**Microsoft Foundry 2026** . Consulta `MIGRATION-GUIDE.md` per i dettagli della migrazione a livello di codice.

### Aggiunto
- **Lezione 5 – Agenti hosted per la produzione** (`lesson-5-hosted-agents-production/`): agenti Hosted rispetto a
  Capability Hosts, Cosmos DB Storage personale / Storage / AI Search, memoria e persistenza dei thread,
  flussi di approvazione per Hosted MCP e una checklist di governance.
- **Lezione 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definizione centralizzata e governance degli strumenti
  centralmente, oltre a un esempio eseguibile di utilizzo (`toolbox_agent.py`) che accede a una toolbox tramite un
  singolo endpoint MCP.
- **Lezione 7 – Multi-agente e A2A** (`lesson-7-multi-agent-a2a/`): esporre un agente tramite il protocollo aperto
  Agent-to-Agent (A2A) protocollo (`a2a_server.py`) e utilizzare un agente remoto come peer
  (`a2a_client.py`). Convalidato dal vivo end-to-end.
- **Agente per la raccomandazione di attività** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementa lo Scenario 2 della Lezione 1 usando il server MCP remoto di GitHub come strumento.
- **Script di configurazione del vector store** (`setup_vector_store.py`): crea e popola il vector store
  da cui dipende l'agente di ricerca dei dipendenti (menzionato in precedenza ma mancante).
- **Test smoke CI e controllo statico** (`.github/workflows/smoke-test-hosted-agent.yml`): un `static` job esegue
  `py_compile` e markdown-link-check a ogni PR/e push; un `smoke` job esegue l'azione AI Smoke Test
  su un agente hosted distribuito (OIDC, `workflow_dispatch`).
- **Prerequisiti e istruzioni di configurazione** aggiunti a ogni lezione e al README principale
  (Python 3.12+, `az login`, indicazioni sui modelli, costi e pulizia).
- **Nuovo documento di riferimento**: `MIGRATION-GUIDE.md`.

### Modificato
- **Ridenominazione**: *Azure AI Foundry* → **Microsoft Foundry** in tutto il corso.
- **Migrazione dell'SDK** all'interfaccia corrente di Microsoft Agent Framework: gli esempi ora utilizzano
  `agent-framework` `1.2.0` con `FoundryChatClient` e l'API **Responses API**, al posto dei
  precedenti `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` schemi.
- **Dipendenze bloccate a versioni specifiche**: `requirements.txt` ora blocca `agent-framework`, `agent-framework-foundry`
  e i pacchetti correlati, invece di installare versioni preliminari senza vincoli, rendendo riproducibili gli esempi.
- **Variabili d'ambiente** uniformate tra `deploy.py`, `agent.yaml`, `main.py` e i
  `.env.example` file.
- I diagrammi dell'architettura nel README e il catalogo degli scenari degli agenti/riscritti per corrispondere al codice rilasciato.

### Corretto
- Corretto il collegamento non funzionante nel README principale alla Lezione 4 (`lesson-4-agentdeployment`).
- Scritto il README della Lezione 3, che in precedenza era vuoto (valutazioni e osservabilità).
- Sostituito il modello deprecato `asyncio.get_event_loop().run_until_complete` con il modello
  nell'agente di raccomandazione dell'apprendimento.

### Deprecato / Rimosso
- Rimosso ogni utilizzo dei modelli **GPT-4o / GPT-4.1** . Gli esempi di chat e valutazione ora utilizzano
  **gpt-5.1**; gli esempi di programmazione utilizzano **gpt-5-codex**.
- Documentato che **GitHub Models** verrà ritirato il (30 luglio 2026); il corso utilizza tutti i modelli
  tramite Microsoft Foundry e non dipende da GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->