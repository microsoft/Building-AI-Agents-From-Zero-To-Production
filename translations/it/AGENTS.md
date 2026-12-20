# AGENTS.md

Guida per gli agenti di programmazione IA (e per i collaboratori umani) che lavorano in questo repository. Se sei un
agente automatizzato che apporta modifiche qui, leggi prima questo file e segui le istruzioni.

## Informazioni su questo repository

**Building AI Agents from Zero to Production** è un corso di Microsoft per l'apprendimento. Insegna agli sviluppatori
a progettare, creare, valutare, distribuire e gestire agenti IA su **Microsoft Foundry** utilizzando
**Microsoft Agent Framework (MAF)**. I contenuti sono organizzati in una serie di lezioni, ciascuna con un
`README.md` e campioni Python eseguibili.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Documentazione principale: `README.md` (inizia da qui), `MIGRATION-GUIDE.md` (dettagli sulla migrazione dell'SDK), `CHANGELOG.md`.

## Regole fondamentali

1. **Non eseguire mai il commit di segreti.** Solo `*.env.example` file sono tracciati; i file `.env` sono
   ignorati da git. Non inserire endpoint, chiavi, token o stringhe di connessione hardcoded negli esempi o nella documentazione.
2. **Non modificare `translations/` né `translated_images/`.** Questi vengono generati automaticamente da un'azione GitHub di
   traduzione. Non modificarli mai manualmente; apporta modifiche solo ai file delle lezioni sorgente di primo livello.
   file
3. **Nessun modello deprecato.** Usa **`gpt-5.1`** per la chat/la valutazione e **`gpt-5-codex`** per la programmazione.
   Non **introdurre** modelli `gpt-4o`, `gpt-4.1`, né alcun modello ritirato, e non utilizzare *GitHub Models*
   (ritirato il 30 luglio 2026) — tutti i modelli sono distribuiti tramite Microsoft Foundry. I modelli vengono ritirati secondo il
   [calendario pubblicato da Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   al 10 dicembre 2026, `gpt-5-codex` verrà ritirato il 17 marzo 2027 e `gpt-5.1` il 13 luglio 2027. L'esecuzione settimanale di
   `check_model_lifecycle.py` avvisa con 180 giorni di anticipo e fallisce con 60 giorni di anticipo. Quando accade, distribuisci il
   sostituto, modifica i valori predefiniti, `.env.example` i file `azure.yaml` e la documentazione contemporaneamente, quindi ripeti i
   controlli dal vivo delle lezioni prima del merge.
4. **Usa l'interfaccia SDK attuale.** Gli esempi usano i pacchetti dei componenti Agent Framework fissati in `requirements.txt`
   con `FoundryChatClient` e le **Responses API**. Non reintrodurre i vecchi
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` modelli.
5. **Mantieni aggiornata la terminologia**: *Microsoft Foundry* (non "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agente ospitato sul proprio cluster AKS (Bring Your Own AKS, anteprima)*.

## Configurazione

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Requisiti: **Python 3.12+**, l' **Azure CLI**, e l'accesso a un **progetto Microsoft Foundry** con un modello della serie GPT-5 distribuito. Il README di ogni lezione elenca i propri prerequisiti e le variabili d'ambiente
necessarie
per la lezione (consulta il README della lezione `.env.example` se presente).

## Esecuzione degli esempi

La maggior parte degli esempi della lezione 2 avvia un **DevUI** su una porta dedicata (ad esempio, da 8090 a 8096); il server A2A
della lezione 7 è in ascolto sulla porta 9000. Controlla la docstring di ogni esempio/e il README per conoscere il comando esatto
e la porta. Poiché gli esempi chiamano endpoint Foundry attivi, è necessario un `.env` valido e `az login`.

## Convalida delle modifiche

Usa i [comandi di convalida nel README](./README.md#validate-the-samples).
Esegui ogni suite di test dei contratti Python nel proprio ambiente `requirements.txt`.

- **Controllo statico (deve essere superato prima del commit):** compila tutti gli esempi in bytecode.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  In Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Collegamenti Markdown:** CI controlla tutto il Markdown sorgente con lychee. Verifica offline gli ancoraggi locali
  e i collegamenti pubblici con `.github/lychee.toml`.
- **Test dei contratti offline:** `tests/test_repository_contracts.py` fallisce la compilazione quando un azd
  `azure.yaml` punta a un progetto, punto di ingresso o Dockerfile mancante, legge una variabile non documentata da alcun README o
  `.env.example` non documenta, oppure quando manca una suite di test dalla matrice CI. Inoltre, esamina i sorgenti alla ricerca di
  modelli ritirati, client legacy, endpoint GitHub Models e identificatori attivi o segreti. I suoi
  messaggi indicano il file e la regola, mai il valore trovato.
- **Definizioni azd e comandi documentati:** Il `manifests` processo CI installa le estensioni azd elencate
  in `.github/azd-extensions.txt`, esegue `azd ai agent doctor --local-only` su ogni `azure.yaml` che
  individua ed esegue `python .github/scripts/check_azd_docs.py`, che controlla gli esempi Markdown e i
  blocchi GitHub Actions `run:` per verificare la presenza di `azd` comandi, sottocomandi e flag mancanti nella versione installata della
  CLI. Le pull request usano le versioni fissate di azd e delle
  estensioni; anche la pianificazione settimanale usa la versione più recente (`azd ext install
  microsoft.foundry`), così le modifiche a monte vengono rilevate lì prima di raggiungere gli studenti. Inserisci
  `docs-check: skip` nella riga prima di un blocco di codice per esentare un esempio intenzionale di un comando ritirato.
  In locale, installa le stesse estensioni, quindi esegui lo script dalla radice del repository.
- **Ciclo di vita dei modelli:** nelle esecuzioni pianificate settimanali e in quelle manuali (non nelle pull request, perché legge
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` individua tutti i nomi dei modelli usati nei
  sorgenti e li confronta con il calendario dei ritiri di Learn. Avvisa 180 giorni prima del ritiro e fallisce
  60 giorni prima o quando un modello è ritirato. I modelli vietati dal corso vengono ignorati.
- **Test di smoke:** `.github/workflows/smoke-test-hosted-agent.yml` può richiamare un deployment ospitato esistente,
  un prompt predefinito o un deployment gestito di harness (`workflow_dispatch` su `main`, OIDC).
  Per i controlli delle pull request non sono necessarie credenziali o distribuzioni di Azure. La lezione sull'hosting AKS
  (Lezione 8) è coperta solo offline: test unitari e `azd ai agent doctor --local-only`.

CI rileva automaticamente i `.py` file e le `azure.yaml` definizioni, quindi i nuovi esempi sono coperti senza modificare
il workflow. Una nuova suite di test (in una `tests/` cartella accanto a un `requirements.txt`) richiede una voce nella
`python-samples` matrice; il test dei contratti fallisce finché non viene aggiunta. Non eseguire il commit di codice che non supera
`py_compile`.

## Convenzioni per i commit

- Crea commit mirati con messaggi chiari e all'imperativo.
- Includi il trailer del coautore nei commit assistiti da agenti:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Non eseguire il commit di cache generate, ambienti virtuali o `.env` file (tutti ignorati da git).

## Dove apportare modifiche specifiche

| Modifica | Posizione |
|--------|----------|
| Narrazione del corso / testo delle lezioni | `lesson-*/README.md` (solo nei sorgenti — mai `translations/`) |
| Codice eseguibile | `lesson-*/**.py`, `setup_vector_store.py` |
| Dipendenze | `requirements.txt` file (mantieni le versioni fissate). Dependabot apre aggiornamenti settimanali raggruppati; integrali solo quando il workflow di convalida del corso viene superato |
| Documentazione delle variabili d'ambiente | `.env.example`, a livello di lezione `.env.example` |
| CI / controllo statico | `.github/workflows/` |
| Competenze del corso per gli assistenti IA | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Questo documento è stato tradotto utilizzando il servizio di traduzione AI [Co-op Translator](https://github.com/Azure/co-op-translator). Sebbene ci impegniamo per garantire la precisione, si prega di notare che le traduzioni automatizzate possono contenere errori o imprecisioni. Il documento originale nella sua lingua nativa deve essere considerato la fonte autorevole. Per informazioni critiche, si raccomanda una traduzione professionale effettuata da un essere umano. Non siamo responsabili per eventuali malintesi o interpretazioni errate derivanti dall’uso di questa traduzione.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->