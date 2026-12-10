# Jurnal de modificări

Toate modificările importante aduse cursului **Building AI Agents from Zero to Production** sunt documentate aici.

Formatul se bazează pe [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Acest curs este un curriculum în continuă evoluție, nu un pachet software cu versiuni, astfel că intrările sunt grupate
după data la care au fost introduse modificările, nu după un număr de versiune semantică.

## 13 iulie 2026

### Adăugate
- **Igiena repository-ului pentru partajarea publică** — a fost consolidat `.gitignore` cu o secțiune dedicată pentru
  Python / notebook-uri / secrete / sistemul de operare (variante de fișiere de mediu, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), păstrând totodată fiecare `*.env.example`
  sub urmărire. Au fost adăugate acest `CHANGELOG.md`, un ghid pentru `AGENTS.md` contributori/agenți și fișierele de competențe
  ale cursului.

### Modificate
- Repository-ul a fost pregătit pentru partajarea publică: au fost eliminate din documentația publicată elementele de identificare personale și ale mediului de producție
  (numele conturilor, proiectelor, grupurilor de resurse și identităților) , iar raportul intern de
  modernizare/analiză a lacunelor a fost mutat în afara repository-ului (rezumatul său destinat cursanților se găsește în acest
  jurnal de modificări).

## [2026 Foundry modernisation]

O actualizare completă a aspectelor tehnice, terminologiei și curriculumului, care aliniază cursul la
**Microsoft Foundry 2026** . Consultați `MIGRATION-GUIDE.md` pentru detalii despre migrarea la nivel de cod.

### Adăugate
- **Lecția 5 – Agenți găzduiți în producție** (`lesson-5-hosted-agents-production/`): Hosted Agents comparativ cu
  Capability Hosts, utilizarea propriilor instanțe Cosmos DB / Storage / AI Search, persistența memoriei și a firelor de conversație,
  fluxuri de lucru pentru aprobarea Hosted MCP și o listă de verificare pentru guvernanță.
- **Lecția 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definirea instrumentelor o singură dată și administrarea lor
  centralizată, plus un exemplu executabil de utilizare (`toolbox_agent.py`) care accesează un toolbox printr-un
  singur endpoint MCP.
- **Lecția 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): expunerea unui agent prin protocolul deschis
  Agent-to-Agent (A2A) de comunicare (`a2a_server.py`) și utilizarea unui agent la distanță ca partener egal
  (`a2a_client.py`). Validat integral în mediul live.
- **Task Recommendation Agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementează scenariul 2 din lecția 1, folosind serverul MCP la distanță GitHub ca instrument.
- **Script de configurare a depozitului de vectori** (`setup_vector_store.py`): creează și populează depozitul de vectori
  de care depinde agentul de căutare a angajaților (menționat anterior, dar absent).
- **Test de verificare rapidă CI și verificare statică** (`.github/workflows/smoke-test-hosted-agent.yml`): o sarcină `static` rulează
  `py_compile` și markdown-link-check la fiecare PR/push; o sarcină `smoke` rulează acțiunea AI Smoke Test
  asupra unui agent găzduit și implementat (OIDC, `workflow_dispatch`).
- **Cerințe preliminare și instrucțiuni de configurare** adăugate la fiecare lecție și în README-ul rădăcină
  (Python 3.12+, `az login`, recomandări privind modelele, costuri și curățare).
- **Document nou principal**: `MIGRATION-GUIDE.md`.

### Modificate
- **Redenumire**: *Azure AI Foundry* → **Microsoft Foundry** în întregul curs.
- **Migrarea SDK-ului** la interfața actuală Microsoft Agent Framework — exemplele folosesc acum
  `agent-framework` `1.2.0` împreună cu `FoundryChatClient` și **Responses API**, înlocuind
  modelele anterioare `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
- **Dependențe fixate**: `requirements.txt` fixează acum versiunile pentru `agent-framework`, `agent-framework-foundry`
  și pachetele conexe în loc să instaleze versiuni preliminare nefixate, permițând reproducerea exemplelor.
- **Variabilele de mediu** au fost aliniate între `deploy.py`, `agent.yaml`, `main.py` și fișierele
  `.env.example` .
- Diagramele de arhitectură din README și catalogul de scenarii/ale agenților au fost rescrise pentru a corespunde codului livrat.

### Corectate
- A fost corectat linkul nefuncțional din README-ul rădăcină către lecția 4 (`lesson-4-agentdeployment`).
- A fost redactat README-ul anterior gol al lecției 3 (evaluări și observabilitate).
- A fost înlocuit modelul învechit `asyncio.get_event_loop().run_until_complete` din agentul
  de recomandare pentru învățare.

### Depreciate / Eliminate
- A fost eliminată orice utilizare a modelelor retrase **GPT-4o / GPT-4.1** . Exemplele de chat și evaluare folosesc acum
  **gpt-5.1**; exemplele de programare folosesc **gpt-5-codex**.
- S-a documentat faptul că **GitHub Models** urmează să fie retras (30 iulie 2026); cursul pune la dispoziție toate modelele
  prin Microsoft Foundry și nu depinde de GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->