# AGENTS.md

Vejledning til AI-kodeagenter (og menneskelige bidragydere), der arbejder i dette repository. Hvis du er en
automatiseret agent, der laver ændringer her, skal du læse denne fil først og følge den.

## Hvad dette repository er

**Building AI Agents from Zero to Production** er et Microsoft læringskursus. Det lærer udviklere
at designe, bygge, evaluere, implementere og drive AI-agentersystemer på **Microsoft Foundry** ved hjælp af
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

Rod-dokumenter: `README.md` (start her), `MIGRATION-GUIDE.md` (SDK-migrationsdetaljer), `CHANGELOG.md`.

## Gyldne regler

1. **Commit aldrig hemmeligheder.** Kun `*.env.example` filer spores; rigtige `.env` filer er
   udeladt af Git. Indkod ikke endpoints, nøgler, tokens eller forbindelsesstrenge direkte i eksempler eller dokumentation.
2. **Rør ikke ved `translations/` eller `translated_images/`.** Disse genereres automatisk af en
   oversættelses-GitHub Action. Rediger dem aldrig manuelt; foretag kun kildeændringer i lektionens
   filer på øverste niveau.
3. **Ingen forældede modeller.** Brug **`gpt-5.1`** til chattevaluering/evaluering og **`gpt-5-codex`** til kodning.
   Gør **ikke** indføre `gpt-4o`, `gpt-4.1`, eller nogen udfaset model, og brug ikke *GitHub Models*
   (blev udfaset den 30. juli 2026) — alle modeller leveres via Microsoft Foundry. Modeller udfases i henhold til
   [Learns offentliggjorte tidsplan](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   pr. 10. december 2026, `gpt-5-codex` udfases den 17. marts 2027 og `gpt-5.1` den 13. juli 2027. Den ugentlige
   `check_model_lifecycle.py` kørsel advarer 180 dage i forvejen og fejler 60 dage i forvejen. Når det sker, skal du udrulle
   erstatningen, ændre standardindstillingerne, `.env.example` filerne, `azure.yaml` og dokumentationen sammen og gentage
   lektionernes livekontroller før sammenfletning.
4. **Brug den aktuelle SDK-grænseflade.** Eksemplerne er målrettet Agent Framework-komponentpakkerne, der er fastlåst i `requirements.txt`
   med `FoundryChatClient` og den **Responses API**. Genindfør ikke de ældre
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstre.
5. **Hold terminologien opdateret**: *Microsoft Foundry* (ikke "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostet agent i din egen AKS-klynge (BYO AKS, forhåndsvisning)*.

## Opsætning

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # prøver autentificerer med din udvikleridentitet
cp .env.example .env         # udfyld derefter dit Foundry projekt-endpoint + model
```

Krav: **Python 3.12+**, **Azure CLI** og adgang til et **Microsoft Foundry** projekt
med en implementeret GPT-5-serie model. Hver lektion README angiver sine egne forudsætninger og de miljø-variabler
den behøver (se lektionens `.env.example`, hvor det findes).

## Kørsel af eksempler

De fleste lektion-2 eksempler starter en lokal **DevUI** på en dedikeret port (for eksempel 8090–8096); A2A
serveren i lektion 7 lytter på port 9000. Tjek hvert eksempels docstring/README for præcis kommando
og port. Fordi eksempler kalder live Foundry endpoints, kræver de en gyldig `.env` og `az login`.

## Validering af ændringer

Brug de [valideringskommandoer i README](./README.md#validate-the-samples).
Kør hver Python-kontrakttestpakke i det miljø, der bruges til dens egen `requirements.txt`.

- **Statisk kontrol (skal bestås før commit):** bytekompilér alle eksempler.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  I Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-links:** CI kontrollerer al Markdown-kildetekst med lychee. Kontrollér lokale ankre offline
  og offentlige links med `.github/lychee.toml`.
- **Offline-kontrakttests:** `tests/test_repository_contracts.py` får builden til at fejle, når en azd
  `azure.yaml` peger på et manglende projekt, entrypoint eller Dockerfile, læser en variabel, som ingen README eller
  `.env.example` dokumenterer, eller når en testpakke mangler i CI-matricen. Den scanner også kilderne efter
  udfasede modeller, ældre klienter, GitHub Models-endpoints og aktive identifikatorer eller hemmeligheder. Dens
  meddelelser angiver filen og reglen, aldrig den fundne værdi.
- **azd-definitioner og dokumenterede kommandoer:** den `manifests` CI-jobbet installerer de azd-udvidelser, der er angivet
  i `.github/azd-extensions.txt`, kører `azd ai agent doctor --local-only` på hver `azure.yaml` den
  finder og kører `python .github/scripts/check_azd_docs.py`, som kontrollerer Markdown-eksempler og
  GitHub Actions `run:` blokerer for `azd` kommandoer, underkommandoer og flag, der mangler i den installerede
  CLI. Pull requests bruger de fastlåste versioner af azd og
  udvidelserne; den ugentlige plan kører også den nyeste udgivelse (`azd ext install
  microsoft.foundry`), så en ændring upstream vises dér, før den når kursisterne. Sæt
  `docs-check: skip` på linjen før en kodeblok for at undtage et bevidst eksempel på en udfaset kommando.
  Lokalt skal du installere de samme udvidelser og derefter køre scriptet fra repository-roden.
- **Modellivscyklus:** på den ugentlige plan og ved manuelle kørsler (ikke på pull requests, fordi den læser
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` finder hvert modelnavn, der bruges i
  kilderne og sammenligner det med Learns udfasningsplan. Den advarer 180 dage før udfasning og fejler
  60 dage før eller når en model er udfaset. Modeller, som kurset forbyder, ignoreres.
- **Smoke-test:** `.github/workflows/smoke-test-hosted-agent.yml` kan kalde en eksisterende hostet,
  standardprompt eller administreret harness-udrulning (`workflow_dispatch` på `main`, OIDC).
  Der kræves ingen Azure-legitimationsoplysninger eller udrulninger til PR-kontrollerne. AKS-hostinglektionen
  (Lektion 8) dækkes kun offline: enhedstests og `azd ai agent doctor --local-only`.

CI finder automatisk `.py` filer og `azure.yaml` definitioner, så nye eksempler dækkes uden at redigere
workflowet. En ny testpakke (en `tests/` mappe ved siden af en `requirements.txt`) skal have én post i
`python-samples` matrixen; kontrakttesten fejler, indtil den er tilføjet. Commit ikke kode, der fejler
`py_compile`.

## Commit-konventioner

- Skriv fokuserede commits med klare, imperativ-formulerede beskeder.
- Inkluder medforfatter-sporingslinjen på agent-assisterede commits:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Commit ikke genererede caches, virtuelle miljøer eller `.env` filer (alle git-ignorert).

## Hvor man skal lave specifikke ændringer

| Ændring | Placering |
|--------|----------|
| Kursusfortælling / lektionstekst | `lesson-*/README.md` (kun kilde — aldrig `translations/`) |
| Kørbar kode | `lesson-*/**.py`, `setup_vector_store.py` |
| Afhængigheder | `requirements.txt` filer (fastlås versionerne). Dependabot åbner grupperede ugentlige opdateringer; flet dem kun, når kursets valideringsworkflow består |
| Dokumentation for miljøvariabler | `.env.example`, på lektionsniveau `.env.example` |
| CI / statisk kontrol | `.github/workflows/` |
| Kursusfærdigheder for AI-assistenter | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->