# AGENTS.md

Guida per gli agenti di codifica AI (e per i collaboratori umani) che lavorano in questo repository. Se sei un
agente automatizzato che apporta modifiche qui, leggi prima questo file e segui queste indicazioni.

## Cos'è questo repository

**Building AI Agents from Zero to Production** è un corso formativo Microsoft. Insegna agli sviluppatori
a progettare, creare, valutare, distribuire e gestire agenti AI su **Microsoft Foundry** utilizzando
**Microsoft Agent Framework (MAF)**. Il contenuto è organizzato in una sequenza di lezioni, ciascuna con un
`README.md` e campioni Python eseguibili.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Documentazione principale: `README.md` (inizia da qui), `MIGRATION-GUIDE.md` (dettagli sulla migrazione dell'SDK), `CHANGELOG.md`.

## Regole fondamentali

1. **Non eseguire mai il commit di segreti.** Solo `*.env.example` file sono tracciati; i file `.env` reali sono
   ignorati da git. Non inserire endpoint, chiavi, token o stringhe di connessione direttamente negli esempi o nella documentazione.
2. **Non modificare `translations/` né `translated_images/`.** Questi vengono generati automaticamente da un'azione GitHub di traduzione. Non modificarli manualmente; apporta le modifiche sorgente solo nei file delle lezioni al livello principale.
   file
   soltanto.
3. **Nessun modello deprecato.** Usa **`gpt-5.1`** per la chat/la valutazione e **`gpt-5-codex`** per la programmazione.
   Non **introdurre** modelli `gpt-4o`, `gpt-4.1`, né alcun modello ritirato, e non usare *GitHub Models*
   (il cui ritiro è previsto per il 30 luglio 2026) — tutti i modelli sono forniti tramite Microsoft Foundry.
4. **Usa l'attuale interfaccia dell'SDK.** Gli esempi usano `agent-framework` (fissato in `requirements.txt`)
   con `FoundryChatClient` e l' **Responses API**. Non reintrodurre i vecchi
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` schemi.
5. **Mantieni aggiornata la terminologia**: *Microsoft Foundry* (non «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Configurazione

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Requisiti: **Python 3.12+**, il **Azure CLI**, e l'accesso a un progetto **Microsoft Foundry** progetto
con un modello della serie GPT-5 distribuito. Il README di ogni lezione elenca i propri prerequisiti e le variabili d'ambiente
necessarie (consulta il README della lezione `.env.example` se disponibile).

## Esecuzione degli esempi

La maggior parte degli esempi della lezione 2 avvia una **DevUI** su una porta dedicata (per esempio 8090–8096); il server A2A
è in ascolto sulla porta 9000 nella lezione 7. Controlla la docstring di ogni esempio/e il README per il comando esatto
e la porta. Poiché gli esempi chiamano endpoint live di Foundry, necessitano di un `.env` e `az login`.

## Convalida delle modifiche

Non esiste una suite di test unitari; la convalida è statica e live:

- **Controllo statico (deve essere superato prima del commit):** compila in bytecode ogni esempio.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  In Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Link Markdown:** il job CI `static` esegue `markdown-link-check`
  (configurazione: `.github/workflows/markdown-link-check-config.json`). Verifica che i nuovi link esterni
  si risolvano (HTTP 200).
- **Test di smoke:** `.github/workflows/smoke-test-hosted-agent.yml` esegue l'azione AI Smoke Test
  su un agente ospitato distribuito (`workflow_dispatch`, OIDC). Le esecuzioni live degli agenti richiedono l'accesso ad Azure.

Il job CI (`static` job) individua automaticamente `.py` file, così i nuovi esempi vengono inclusi senza modificare il
workflow. Non eseguire il commit di codice che non supera i controlli `py_compile`.

## Convenzioni di commit

- Crea commit circoscritti con messaggi chiari e all'imperativo.
- Includi il trailer co-author nei commit assistiti da agenti:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Non eseguire il commit di cache generate, ambienti virtuali o `.env` file (tutti ignorati da git).

## Dove apportare modifiche specifiche

| Modifica | Posizione |
|--------|----------|
| Narrazione del corso / testo della lezione | `lesson-*/README.md` (solo nei sorgenti — mai `translations/`) |
| Codice eseguibile | `lesson-*/**.py`, `setup_vector_store.py` |
| Dipendenze | `requirements.txt` (mantieni le versioni bloccate) |
| Documentazione delle variabili d'ambiente | `.env.example`, a livello di lezione `.env.example` |
| CI / controllo statico | `.github/workflows/` |
| Competenze del corso per gli assistenti AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->