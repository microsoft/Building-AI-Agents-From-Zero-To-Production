# AGENTS.md

Îndrumări pentru agenții de codare AI (și colaboratorii umani) care lucrează în acest depozit. Dacă sunteți un agent automatizat care face modificări aici, citiți mai întâi acest fișier și urmați-l.
și urmați-l.

## Ce este acest depozit

**Building AI Agents from Zero to Production** este un curs Microsoft. Acesta îi învață pe dezvoltatori
să proiecteze, să construiască, să evalueze, să implementeze și să opereze agenți AI pe **Microsoft Foundry** folosind
**Microsoft Agent Framework (MAF)**. Conținutul este organizat ca o serie de lecții, fiecare cu
`README.md` și exemple Python executabile.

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

Documentația principală: `README.md` (începeți de aici), `MIGRATION-GUIDE.md` (detalii despre migrarea SDK-ului), `CHANGELOG.md`.

## Reguli de bază

1. **Nu comiteți niciodată secrete.** Doar `*.env.example` fișierele sunt urmărite; fișierele reale `.env` sunt
   ignorate de git. Nu codificați direct endpointuri, chei, tokenuri sau șiruri de conexiune în exemple sau documentație.
2. **Nu modificați `translations/` sau `translated_images/`.** Acestea sunt generate automat de o
   acțiune GitHub de traducere. Nu le editați niciodată manual; faceți modificări sursă numai în fișierele lecțiilor de nivel superior
   fișiere.
3. **Fără modele depreciate.** Folosiți **`gpt-5.1`** pentru chat/pentru evaluare și **`gpt-5-codex`** pentru codare.
   Nu **introduceți** modele `gpt-4o`, `gpt-4.1`, sau orice model retras și nu utilizați *GitHub Models*
   (retras la 30 iulie 2026) — toate modelele sunt furnizate prin Microsoft Foundry. Modelele sunt retrase conform
   [calendarului publicat de Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   la data de 10 decembrie 2026, `gpt-5-codex` este retras la 17 martie 2027, iar `gpt-5.1` la 13 iulie 2027. Rularea săptămânală
   `check_model_lifecycle.py` avertizează cu 180 de zile înainte și eșuează cu 60 de zile înainte. Când se întâmplă acest lucru, implementați modelul
   înlocuitor, modificați valorile implicite, `.env.example` fișierele `azure.yaml` și documentația împreună, apoi repetați verificările live ale
   lecțiilor înainte de a îmbina modificările.
4. **Folosiți interfața SDK actuală.** Exemplele vizează pachetele componente Agent Framework fixate în `requirements.txt`
   cu `FoundryChatClient` și **Responses API**. Nu reintroduceți vechile modele
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` de utilizare.
5. **Păstrați terminologia actuală**: *Microsoft Foundry* (nu „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agent găzduit pe propriul cluster AKS (BYO AKS, previzualizare)*.

## Configurare

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Cerințe: **Python 3.12+**, Azure CLI **Azure CLI**, și acces la un proiect **Microsoft Foundry** proiect
cu un model din seria GPT-5 implementat. README-ul fiecărei lecții enumeră propriile cerințe preliminare și variabilele de mediu
de care are nevoie (consultați README-ul lecției `.env.example` dacă este disponibil).

## Rularea exemplelor

Majoritatea exemplelor din lecția 2 pornesc local **DevUI** pe un port dedicat (de exemplu, 8090–8096); serverul A2A
din lecția 7 ascultă pe portul 9000. Consultați docstring-ul fiecărui exemplu/și README-ul pentru comanda exactă
și portul. Deoarece exemplele apelează endpointuri Foundry live, au nevoie de un `.env` valid și `az login`.

## Validarea modificărilor

Folosiți [comenzile de validare din README](./README.md#validate-the-samples).
Rulați fiecare suită de teste contractuale Python în mediul propriu `requirements.txt`.

- **Verificarea statică (trebuie să treacă înainte de comitere):** compilați fiecare exemplu în octeți.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  În Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Linkuri Markdown:** CI verifică tot Markdown-ul sursă folosind lychee. Verificați local ancorele offline
  și linkurile publice cu `.github/lychee.toml`.
- **Teste contractuale offline:** `tests/test_repository_contracts.py` eșuează compilarea când un
  `azure.yaml` indică un proiect, un punct de intrare sau un Dockerfile lipsă, citește o variabilă pe care niciun README sau
  `.env.example` nu o documentează sau când o suită de teste lipsește din matricea CI. De asemenea, scanează sursele pentru
  modele retrase, clienți vechi, endpointuri GitHub Models și identificatori live sau secrete. Mesajele sale
  indică fișierul și regula, niciodată valoarea găsită.
- **Definiții azd și comenzi documentate:** Lucrarea CI `manifests` instalează extensiile azd enumerate
  în `.github/azd-extensions.txt`, rulează `azd ai agent doctor --local-only` pentru fiecare `azure.yaml` pe care
  o găsește și rulează `python .github/scripts/check_azd_docs.py`, care verifică exemplele Markdown și
  GitHub Actions `run:` blochează `azd` comenzile, subcomenzile și opțiunile care lipsesc din
  CLI-ul instalat. Cererile de extragere folosesc versiunile fixate de azd și
  ale extensiilor; programarea săptămânală rulează și cea mai nouă versiune (`azd ext install
  microsoft.foundry`), astfel încât o modificare în amonte să fie observată acolo înainte să ajungă la cursanți. Puneți
  `docs-check: skip` pe linia dinaintea unui bloc de cod pentru a excepta un exemplu intenționat de comandă retrasă.
  Local, instalați aceleași extensii, apoi rulați scriptul din rădăcina depozitului.
- **Ciclul de viață al modelelor:** în programarea săptămânală și la rulările manuale (nu la cererile de extragere, deoarece citește
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` găsește fiecare nume de model folosit în
  surse și îl compară cu calendarul de retragere Learn. Emite un avertisment cu 180 de zile înainte de retragere și eșuează cu
  60 de zile înainte sau după retragerea unui model. Modelele interzise de curs sunt ignorate.
- **Test de fum:** `.github/workflows/smoke-test-hosted-agent.yml` poate invoca o implementare găzduită existentă,
  un prompt implicit sau o implementare de tip harness gestionată (`workflow_dispatch` pe `main`, OIDC).
  Pentru verificările PR nu sunt necesare acreditări Azure sau implementări. Lecția despre găzduirea AKS
  (Lecția 8) este acoperită doar offline: teste unitare și `azd ai agent doctor --local-only`.

CI descoperă automat `.py` fișierele și `azure.yaml` definițiile, astfel încât noile exemple sunt acoperite fără a modifica
fluxul de lucru. O nouă suită de teste (într-un `tests/` dosar alături de un `requirements.txt`) are nevoie de o intrare în
`python-samples` matrice; testul contractual eșuează până când aceasta este adăugată. Nu comiteți codul dacă nu trece
`py_compile`.

## Convenții pentru comiteri

- Scrieți comiteri bine delimitate, cu mesaje clare, formulate ca instrucțiuni.
- Includeți trailerul de coautor în comiterile asistate de agent:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nu comiteți cache-uri generate, medii virtuale sau `.env` fișiere (toate ignorate de git).

## Unde se fac anumite modificări

| Modificare | Locație |
|--------|----------|
| Narațiunea cursului / textul lecției | `lesson-*/README.md` (numai sursa — niciodată `translations/`) |
| Cod executabil | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependențe | `requirements.txt` fișiere (păstrați versiunile fixate). Dependabot deschide actualizări săptămânale grupate; îmbinați-le numai dacă fluxul de validare al cursului trece |
| Documentația variabilelor de mediu | `.env.example`, la nivelul lecției `.env.example` |
| CI / verificarea statică | `.github/workflows/` |
| Competențe de curs pentru asistenții AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->