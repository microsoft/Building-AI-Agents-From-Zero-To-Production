# AGENTS.md

Vejledning til AI-kodeagenter (og menneskelige bidragydere) der arbejder i dette repository. Hvis du er en
automatiseret agent, der foretager ændringer her, skal du læse denne fil først og følge den.

## Hvad dette repository indeholder

**Building AI Agents from Zero to Production** er et Microsoft-læringskursus. Det lærer udviklere
at designe, bygge, evaluere, implementere og drive AI-agenter på **Microsoft Foundry** ved hjælp af
**Microsoft Agent Framework (MAF)**. Indholdet er organiseret som en række lektioner, hver med en
`README.md` og kørbare Python-eksempler.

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

Dokumenter i roden: `README.md` (start her), `MIGRATION-GUIDE.md` (SDK-migrationsdetaljer), `CHANGELOG.md`.

## Grundregler

1. **Commit aldrig hemmeligheder.** Kun `*.env.example` filer spores; faktiske `.env` filer er
   ignoreret af git. Hardkod ikke endpoints, nøgler, tokens eller forbindelsesstrenge i eksempler eller dokumentation.
2. **Rør ikke ved `translations/` eller `translated_images/`.** Disse genereres automatisk af en
   oversættelses-GitHub-handling. Rediger dem aldrig manuelt; foretag kun kildeændringer i lektionernes
   filer på øverste niveau.
3. **Ingen forældede modeller.** Brug **`gpt-5.1`** til chat/evaluering og **`gpt-5-codex`** til kodning.
   Brug **ikke** indfør `gpt-4o`, `gpt-4.1`, eller nogen udfaset model, og brug ikke *GitHub Models*
   (udfaset 30. juli 2026) — alle modeller leveres via Microsoft Foundry. Modeller udfases i henhold til
   [Learn's offentliggjorte tidsplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   pr. 10. december 2026, `gpt-5-codex` udfases den 17. marts 2027 og `gpt-5.1` den 13. juli 2027. Den ugentlige
   `check_model_lifecycle.py` kørsel advarer 180 dage i forvejen og fejler 60 dage i forvejen. Når det sker, skal du implementere
   erstatningen, ændre standardindstillingerne, `.env.example` filerne, `azure.yaml` og dokumentationen samlet, og gentage
   lektionernes livekontroller før sammenlægning.
4. **Brug den aktuelle SDK-grænseflade.** Eksemplerne målretter Agent Framework-komponentpakkerne, der er fastlåst i `requirements.txt`
   med `FoundryChatClient` og **Responses API**. Genindfør ikke de ældre
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstre.
5. **Hold terminologien opdateret**: *Microsoft Foundry* (ikke "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hosted agent on your own AKS cluster (BYO AKS, preview)*.

## Opsætning

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Krav: **Python 3.12+**, og **Azure CLI**, adgang til et **Microsoft Foundry** projekt
med en implementeret GPT-5-seriemodel. README-filen for hver lektion angiver dens egne forudsætninger og de miljøvariabler,
den har brug for (se lektionens `.env.example` hvis det findes).

## Kørsel af eksempler

De fleste eksempler i lektion 2 starter en lokal **DevUI** på en dedikeret port (for eksempel 8090–8096); A2A-
serveren i lektion 7 lytter på port 9000. Se hver prøves docstring/README for den nøjagtige kommando
og port. Da eksemplerne kalder aktive Foundry-endpoints, kræver de en gyldig `.env` og `az login`.

## Validering af ændringer

Brug [valideringskommandoerne i README](./README.md#validate-the-samples).
Kør hver Python-kontrakttestpakke i miljøet for dens egen `requirements.txt`.

- **Statisk kontrol (skal bestås før commit):** bytekompilér hvert eksempel.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  I Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-links:** CI kontrollerer al kilde-Markdown med lychee. Kontrollér lokale ankre offline
  og offentlige links med `.github/lychee.toml`.
- **Offline-kontrakttest:** `tests/test_repository_contracts.py` fejler bygningen, når en azd
  `azure.yaml` peger på et manglende projekt, indgangspunkt eller Dockerfile, læser en variabel, som ingen README eller
  `.env.example` dokumenterer, eller når en testpakke mangler i CI-matricen. Den scanner også kilder for
  udfasede modeller, ældre klienter, GitHub Models-endpoints og aktive identifikatorer eller hemmeligheder. Dens
  meddelelser angiver filen og reglen, aldrig den matchede værdi.
- **azd-definitioner og dokumenterede kommandoer:** Den `manifests` CI-jobbet installerer azd-udvidelserne, der er angivet
  i `.github/azd-extensions.txt`, kører `azd ai agent doctor --local-only` for hver `azure.yaml` den
  finder, og kører `python .github/scripts/check_azd_docs.py`, som kontrollerer Markdown-eksempler og
  GitHub Actions `run:` kontrollerer `azd` kommandoer, underkommandoer og flag, der mangler i den installerede
  CLI. Pull requests bruger de fastlåste azd- og
  udvidelsesversioner; den ugentlige tidsplan kører også den nyeste udgivelse (`azd ext install
  microsoft.foundry`), så en ændring opstrøms vises dér, før den når kursisterne. Sæt
  `docs-check: skip` på linjen før en kodeblok for at undtage et bevidst eksempel på en udfaset kommando.
  Installer lokalt de samme udvidelser, og kør derefter scriptet fra repository-roden.
- **Model-livscyklus:** på den ugentlige tidsplan og ved manuelle kørsler (ikke ved pull requests, fordi den læser
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` finder hvert modelnavn, der bruges i
  kilderne, og sammenligner det med Learn's udfasningsplan. Den advarer 180 dage før udfasning og fejler
  60 dage før eller når en model er udfaset. Modeller, som kurset forbyder, ignoreres.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` kan aktivere en eksisterende hostet,
  standardprompt eller administreret harness-implementering (`workflow_dispatch` på `main`, OIDC).
  Der kræves ingen Azure-legitimationsoplysninger eller implementeringer til PR-kontrollerne. AKS-hostinglektionen
  (Lektion 8) dækkes kun offline: enhedstests og `azd ai agent doctor --local-only`.

CI finder automatisk `.py` filer og `azure.yaml` definitioner, så nye eksempler dækkes uden at redigere
arbejdsgangen. En ny testpakke (en `tests/` mappe ved siden af en `requirements.txt`) kræver én post i
`python-samples` matricen; kontrakttesten fejler, indtil den tilføjes. Commit ikke kode, der fejler
`py_compile`.

## Commit-konventioner

- Skriv fokuserede commits med tydelige, imperativt formulerede meddelelser.
- Medtag co-author-traileren på agentassisterede commits:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Commit ikke genererede caches, virtuelle miljøer eller `.env` filer (alle ignoreres af git).

## Hvor specifikke ændringer skal foretages

| Ændring | Placering |
|--------|----------|
| Kursusfortælling / lektionstekst | `lesson-*/README.md` (kun kilde — aldrig `translations/`) |
| Kørbar kode | `lesson-*/**.py`, `setup_vector_store.py` |
| Afhængigheder | `requirements.txt` filer (hold versionerne fastlåst). Dependabot åbner grupperede ugentlige opdateringer; flet dem kun, når kursusvalideringsarbejdsgangen består |
| Dokumentation af miljøvariabler | `.env.example`, på lektionsniveau `.env.example` |
| CI / statisk kontrol | `.github/workflows/` |
| Kursusfærdigheder for AI-assistenter | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->