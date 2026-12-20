# AGENTS.md

Îndrumări pentru agenții de codare AI (și colaboratorii umani) care lucrează în acest depozit. Dacă ești un
agent automatizat care face modificări aici, citește mai întâi acest fișier și respectă-l.

## Despre acest depozit

**Building AI Agents from Zero to Production** este un curs de învățare Microsoft. Acesta îi învață pe dezvoltatori
să proiecteze, să construiască, să evalueze, să implementeze și să opereze agenți AI pe **Microsoft Foundry** folosind
**Microsoft Agent Framework (MAF)**. Conținutul este organizat ca o succesiune de lecții, fiecare cu un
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

Documentația rădăcină: `README.md` (începeți de aici), `MIGRATION-GUIDE.md` (detalii despre migrarea SDK-ului), `CHANGELOG.md`.

## Reguli de bază

1. **Nu comiteți secrete.** Sunt urmărite doar `*.env.example` fișierele sunt urmărite; fișierele reale `.env` sunt
   ignorate de git. Nu introduceți în codul demonstrativ sau în documentație endpointuri, chei, tokenuri ori șiruri de conexiune hardcodate.
2. **Nu modificați `translations/` sau `translated_images/`.** Acestea sunt generate automat de o
   Acțiune GitHub de traducere. Nu le editați niciodată manual; faceți modificările sursă numai în fișierele lecțiilor de la nivelul superior
   fișiere.
3. **Fără modele depreciate.** Folosiți **`gpt-5.1`** pentru chat/evaluare și **`gpt-5-codex`** pentru codare.
   Nu **introduceți** utilizați `gpt-4o`, `gpt-4.1`, niciun model retras și nu *GitHub Models*
   (retras la 30 iulie 2026) — toate modelele sunt furnizate prin Microsoft Foundry. Modelele se retrag conform
   [calendarului publicat de Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   începând cu 10 decembrie 2026, `gpt-5-codex` se retrage la 17 martie 2027 și `gpt-5.1` la 13 iulie 2027. Verificarea săptămânală
   `check_model_lifecycle.py` avertizează cu 180 de zile înainte și eșuează cu 60 de zile înainte. Când se întâmplă acest lucru, implementați
   înlocuitorul, modificați valorile implicite, `.env.example` fișierele `azure.yaml` și documentația împreună și repetați
   verificările live ale lecțiilor înainte de îmbinare.
4. **Folosiți suprafața actuală a SDK-ului.** Exemplele vizează pachetele componente Agent Framework fixate în `requirements.txt`
   cu `FoundryChatClient` și cu **Responses API**. Nu reintroduceți vechile
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` tipare.
5. **Păstrați terminologia actuală**: *Microsoft Foundry* (nu Azure AI Foundry), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agent găzduit în propriul cluster AKS (BYO AKS, previzualizare)*.

## Configurare

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Cerințe: **Python 3.12+**, plus **Azure CLI**, și acces la un **Microsoft Foundry** proiect
cu un model din seria GPT-5 implementat. README-ul fiecărei lecții enumeră propriile cerințe preliminare și variabilele de mediu
de care are nevoie (consultați documentația la nivel de lecție `.env.example` dacă există).

## Rularea exemplelor

Majoritatea exemplelor din lecția 2 lansează un **DevUI** pe un port dedicat (de exemplu 8090–8096); serverul A2A
din lecția 7 ascultă pe portul 9000. Verificați docstring-ul fiecărui exemplu/README pentru comanda exactă
și portul. Deoarece exemplele apelează endpointuri Foundry live, au nevoie de un `.env` valid și `az login`.

## Validarea modificărilor

Folosiți [comenzile de validare din README](./README.md#validate-the-samples).
Rulați fiecare suită de teste contractuale Python în mediul propriu `requirements.txt`.

- **Verificarea statică (trebuie să treacă înainte de comitere):** compilează bytecode-ul pentru fiecare exemplu.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  În Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Linkuri Markdown:** CI verifică tot Markdown-ul sursă folosind lychee. Verificați ancorele locale offline
  și linkurile publice cu `.github/lychee.toml`.
- **Teste contractuale offline:** `tests/test_repository_contracts.py` eșuează compilarea când un azd
  `azure.yaml` indică un proiect, un punct de intrare sau un Dockerfile lipsă, citește o variabilă pe care niciun README sau
  `.env.example` document nu o documentează, ori când lipsește o suită de teste din matricea CI. De asemenea, scanează sursele pentru
  modele retrase, clienți vechi, endpointuri GitHub Models și identificatori live sau secrete. Mesajele sale
  indică fișierul și regula, niciodată valoarea potrivită.
- **Definiții azd și comenzi documentate:** Sarcina `manifests` instalează extensiile azd enumerate
  în `.github/azd-extensions.txt`rulează `azd ai agent doctor --local-only` la fiecare `azure.yaml` pe care
  găsește și rulează `python .github/scripts/check_azd_docs.py`care verifică exemplele Markdown și
  GitHub Actions `run:` blochează pentru `azd` comenzi, subcomenzi și fanioane care lipsesc din CLI-ul instalat
  CLI-ul. Pull request-urile folosesc versiunile fixate de azd și
  extensiilor; programarea săptămânală rulează și cea mai nouă versiune (`azd ext install
  microsoft.foundry`), astfel încât o modificare din upstream să apară acolo înainte să ajungă la cursanți. Puneți
  `docs-check: skip` pe linia dinaintea unui bloc de cod pentru a excepta un exemplu intenționat de comandă retrasă.
  Instalați local aceleași extensii, apoi rulați scriptul din rădăcina depozitului.
- **Ciclul de viață al modelelor:** la rulările săptămânale și manuale (nu la pull request-uri, deoarece citește
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` găsește fiecare nume de model utilizat în
  surse și îl compară cu calendarul de retragere de pe Learn. Avertizează cu 180 de zile înainte de retragere și eșuează
  cu 60 de zile înainte sau după retragerea unui model. Modelele interzise de curs sunt ignorate.
- **Test de fum:** `.github/workflows/smoke-test-hosted-agent.yml` poate invoca o implementare găzduită existentă, un
  prompt implicit sau o implementare harness gestionată (`workflow_dispatch` pe `main`, OIDC).
  Pentru verificările PR nu sunt necesare acreditări sau implementări Azure. Lecția despre găzduirea AKS
  (Lecția 8) este acoperită doar offline: teste unitare și `azd ai agent doctor --local-only`.

CI descoperă automat `.py` fișierele și `azure.yaml` definițiile, astfel încât noile exemple sunt acoperite fără a edita
fluxul de lucru. O nouă suită de teste (într-un `tests/` director lângă un `requirements.txt`) are nevoie de o intrare în
`python-samples` matrice; testul contractual eșuează până la adăugarea ei. Nu comiteți cod care nu trece
`py_compile`.

## Convenții de commit

- Faceți commit-uri focalizate, cu mesaje clare, la imperativ.
- Includeți trailerul de coautor în commit-urile asistate de agent:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nu comiteți cache-uri generate, medii virtuale sau `.env` fișiere (toate ignorate de git).

## Unde să faceți anumite modificări

| Modificare | Locație |
|--------|----------|
| Narațiunea cursului / textul lecției | `lesson-*/README.md` (doar sursa — niciodată `translations/`) |
| Cod executabil | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependențe | `requirements.txt` fișiere (păstrați versiunile fixate). Dependabot deschide actualizări grupate săptămânal; îmbinați-le numai când fluxul de validare a cursului trece |
| Documentația variabilelor de mediu | `.env.example`, la nivel de lecție `.env.example` |
| CI / verificare statică | `.github/workflows/` |
| Competențe de curs pentru asistenții AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->