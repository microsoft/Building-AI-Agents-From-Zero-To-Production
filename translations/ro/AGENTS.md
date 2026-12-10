# AGENTS.md

Ghid pentru agenții de programare AI (și contribuitorii umani) care lucrează în acest depozit. Dacă ești un
agent automatizat care face modificări aici, citește mai întâi acest fișier și respectă-l.

## Despre acest depozit

**Construirea agenților AI de la zero până în producție** este un curs de învățare Microsoft. Îi învață pe dezvoltatori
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
```

Documentația de la rădăcină: `README.md` (începeți de aici), `MIGRATION-GUIDE.md` (detalii despre migrarea SDK-ului), `CHANGELOG.md`.

## Reguli de aur

1. **Nu comite niciodată secrete.** Doar `*.env.example` fișierele sunt urmărite de git; fișierele `.env` reale sunt
   ignorate de git. Nu codifica direct în exemple sau documentație endpointuri, chei, tokenuri sau șiruri de conexiune.
2. **Nu modifica `translations/` sau `translated_images/`.** Acestea sunt generate automat de o
   acțiune GitHub de traducere. Nu le edita niciodată manual; fă modificările sursă doar în fișierele
   lecțiilor de la nivelul superior.
3. **Nu folosi modele depreciate.** Folosește **`gpt-5.1`** pentru conversații/pentru evaluare și **`gpt-5-codex`** pentru generarea de cod.
   Nu **introduce** niciodată `gpt-4o`, `gpt-4.1`, niciun alt model retras și nu folosi *GitHub Models*
   (care se retrage pe 30 iulie 2026) — toate modelele sunt furnizate prin Microsoft Foundry.
4. **Folosește interfața SDK actuală.** Exemplele vizează `agent-framework` (fixat în `requirements.txt`)
   cu `FoundryChatClient` și **Responses API**. Nu reintroduce tiparele mai vechi
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` .
5. **Folosește terminologia actuală**: *Microsoft Foundry* (nu „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Configurare

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Cerințe: **Python 3.12++**, instrumentul **Azure CLI**, și acces la un proiect **Microsoft Foundry** cu
un model din seria GPT-5 implementat. README-ul fiecărei lecții enumeră propriile cerințe preliminare și variabilele de mediu
de care are nevoie (consultă `.env.example` de la nivelul lecției, dacă există).

## Rularea exemplelor

Majoritatea exemplelor din lecția 2 lansează o interfață locală **DevUI** pe un port dedicat (de exemplu, 8090–8096); A2A
Serverul din lecția 7 ascultă pe portul 9000. Verifică docstring-ul fiecărui exemplu/și README-ul pentru comanda exactă
și portul. Deoarece exemplele apelează endpointuri Foundry active, au nevoie de o valoare validă `.env` și `az login`.

## Validarea modificărilor

Nu există o suită de teste unitare; validarea este statică și live:

- **Verificare statică (trebuie să treacă înainte de commit):** compilează fiecare exemplu în bytecode.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  În Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Linkuri Markdown:** jobul CI `static` rulează `markdown-link-check`
  (configurația: `.github/workflows/markdown-link-check-config.json`)Verifică dacă noile linkuri externe
  returnează (HTTP 200).
- **Test de verificare rapidă:** `.github/workflows/smoke-test-hosted-agent.yml` rulează acțiunea AI Smoke Test
  împotriva unui agent găzduit implementat (`workflow_dispatch`, OIDC)). Rulările live ale agenților necesită acces la Azure.

Jobul (`static` CI) descoperă automat `.py` fișierele, astfel că noile exemple sunt incluse fără a modifica fluxul de lucru. Nu comite cod care nu trece
verificarea. `py_compile`.

## Convenții pentru commit-uri

- Fă commit-uri cu scop clar și mesaje concise, formulate la imperativ.
- Include trailerul de coautor în commit-urile asistate de agenți:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nu comite cache-uri generate, medii virtuale sau `.env` fișiere (toate ignorate de git).

## Unde să faci anumite modificări

| Modificare | Locație |
|--------|----------|
| Narațiunea cursului / textul lecției | `lesson-*/README.md` (doar sursa — niciodată `translations/`) |
| Cod executabil | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependențe | `requirements.txt` (păstrează versiunile fixate) |
| Documentația variabilelor de mediu | `.env.example`, la nivelul lecției `.env.example` |
| CI / verificare statică | `.github/workflows/` |
| Competențe de curs pentru asistenții AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->