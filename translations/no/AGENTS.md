# AGENTS.md

Veiledning for AI-kodeagenter (og menneskelige bidragsytere) som arbeider
Hvis du er en automatisert agent som gjør endringer her, les denne filen først og følg den.

## Hva dette repositoriet inneholder

**Building AI Agents from Zero to Production** er et Microsoft-læringskurs. Det lærer utviklere
å utforme, bygge, evaluere, distribuere og drifte AI-agenter på **Microsoft Foundry** ved hjelp av
**Microsoft Agent Framework (MAF)**. Innholdet er organisert som en serie leksjoner, hver med en
`README.md` og kjørbare Python-eksempler.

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

Dokumentasjon i roten: `README.md` (start her), `MIGRATION-GUIDE.md` (detaljer om SDK-migrering), `CHANGELOG.md`.

## Grunnregler

1. **Aldri sjekk inn hemmeligheter.** Bare `*.env.example` filer spores; faktiske `.env` filer ignoreres av
   git. Ikke hardkod endepunkter, nøkler, tokener eller tilkoblingsstrenger i eksempler eller dokumentasjon.
2. **Ikke endre `translations/` eller `translated_images/`.** Disse genereres automatisk av en
   oversettelseshandling i GitHub. Ikke rediger dem manuelt; gjør bare kildeendringer i leksjonsfilene på øverste nivå.
   filer.
3. **Ingen utdaterte modeller.** Bruk **`gpt-5.1`** til chat/evaluering og **`gpt-5-codex`** til koding.
   Ikke **noen** introduser `gpt-4o`, `gpt-4.1`, eller noen utgått modell, og ikke bruk *GitHub Models*
   (ble utfaset 30. juli 2026) — alle modeller leveres gjennom Microsoft Foundry. Modeller fases ut i henhold til
   [den publiserte tidsplanen på Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   per 10. desember 2026, `gpt-5-codex` går ut 17. mars 2027 og `gpt-5.1` 13. juli 2027. Den ukentlige
   `check_model_lifecycle.py` kjøringen varsler 180 dager i forveien og feiler 60 dager i forveien. Når det skjer, distribuer
   erstatningen, endre standardverdiene, `.env.example` filene `azure.yaml` og dokumentasjonen samlet, og gjenta
   de aktive kontrollene i leksjonene før sammenslåing.
4. **Bruk det gjeldende SDK-grensesnittet.** Eksemplene er rettet mot Agent Framework-komponentpakkene som er låst til versjoner i `requirements.txt`
   med `FoundryChatClient` og **Responses API**. Ikke gjeninnfør de eldre
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstrene.
5. **Bruk oppdatert terminologi**: *Microsoft Foundry* (ikke «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *vertsbasert agent i din egen AKS-klynge (BYO AKS, forhåndsversjon)*.

## Oppsett

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Krav: **Python 3.12+**, Azure CLI **Azure CLI**, og tilgang til et **Microsoft Foundry** prosjekt
med en distribuert modell i GPT-5-serien. README-filen for hver leksjon viser egne forutsetninger og miljøvariablene
den trenger (se leksjonsnivåets `.env.example` der det finnes).

## Kjøre eksempler

De fleste eksemplene i leksjon 2 starter en lokal **DevUI** på en egen port (for eksempel 8090–8096); A2A
serveren i leksjon 7 lytter på port 9000. Sjekk docstringen i hvert eksempel/og README-filen for nøyaktig kommando
og port. Siden eksemplene kaller aktive Foundry-endepunkter, trenger de en gyldig `.env` og `az login`.

## Validere endringer

Bruk [valideringskommandoene i README-filen](./README.md#validate-the-samples).
Kjør hver Python-kontrakttestserie i miljøet for dens egen `requirements.txt`.

- **Statisk kontroll (må bestås før innsjekking):** bytekompiler hvert eksempel.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  I Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-koblinger:** CI kontrollerer all kildemarkdown ved hjelp av lychee. Kontroller lokale ankere uten nett
  og offentlige koblinger med `.github/lychee.toml`.
- **Kontrakttester uten nett:** `tests/test_repository_contracts.py` bygget hvis en azd
  `azure.yaml` peker på et manglende prosjekt, startpunkt eller Dockerfile, leser en variabel som ingen README-fil eller
  `.env.example` dokumenterer, eller hvis en testserie mangler fra CI-matrisen. Den søker også i kildene etter
  utgåtte modeller, eldre klienter, GitHub Models-endepunkter og aktive identifikatorer eller hemmeligheter. Meldingene
  viser filen og regelen, aldri den samsvarende verdien.
- **azd-definisjoner og dokumenterte kommandoer:** CI-jobben `manifests` installerer azd-utvidelsene som er oppført
  i `.github/azd-extensions.txt`kjører `azd ai agent doctor --local-only` for hver `azure.yaml` den
  finner, og kjører `python .github/scripts/check_azd_docs.py`, som kontrollerer Markdown-eksempler og
  GitHub Actions `run:` blokker for `azd` kommandoer, underkommandoer og flagg som mangler i den installerte
  CLI-en. Pull-forespørsler bruker de låste versjonene av azd og
  utvidelsene; den ukentlige tidsplanen kjører også den nyeste versjonen (`azd ext install
  microsoft.foundry`), slik at en endring oppstrøms oppdages der før den når kursdeltakerne. Sett
  `docs-check: skip` på linjen før en kodeblokk for å unnta et tilsiktet eksempel på en utgått kommando.
  Installer de samme utvidelsene lokalt, og kjør deretter skriptet fra repositoriets rot.
- **Modellens livssyklus:** på den ukentlige tidsplanen og ved manuelle kjøringer (ikke på pull-forespørsler, fordi den leser
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` finner hvert modellnavn som brukes i
  kildene og sammenligner det med Learn sin utfasingstidsplan. Den varsler 180 dager før utfasing og feiler
  60 dager før, eller når en modell er utgått. Modeller som kurset forbyr, ignoreres.
- **Røyktest:** `.github/workflows/smoke-test-hosted-agent.yml` kan starte en eksisterende driftet,
  standardprompt eller administrert harness-distribusjon (`workflow_dispatch` på `main`, OIDC).
  PR-kontrollene krever ingen Azure-legitimasjon eller distribusjoner. Leksjonen om AKS-vertsdrift
  (Leksjon 8) dekkes bare uten nett: med enhetstester og `azd ai agent doctor --local-only`.

CI finner automatisk `.py` filer og `azure.yaml` definisjoner, slik at nye eksempler dekkes uten å redigere
arbeidsflyten. En ny testserie (en `tests/` mappe ved siden av en `requirements.txt`) trenger én oppføring i
`python-samples` matrisen; kontrakttesten feiler til den er lagt til. Ikke sjekk inn kode som ikke består
`py_compile`.

## Retningslinjer for innsjekkinger

- Lag fokuserte innsjekkinger med tydelige, handlingsorienterte meldinger.
- Ta med medforfatterlinjen i agentassisterte innsjekkinger:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Ikke sjekk inn genererte hurtigbuffere, virtuelle miljøer eller `.env` filer (alle ignoreres av git).

## Hvor du gjør bestemte endringer

| Endring | Plassering |
|--------|----------|
| Kursfortelling / leksjonstekst | `lesson-*/README.md` (bare kilder — aldri `translations/`) |
| Kjørbar kode | `lesson-*/**.py`, `setup_vector_store.py` |
| Avhengigheter | `requirements.txt` filer (hold versjonene låst). Dependabot oppretter grupperte ukentlige oppdateringer; slå dem bare sammen når kursvalideringsarbeidsflyten består |
| Dokumentasjon av miljøvariabler | `.env.example`, på leksjonsnivå `.env.example` |
| CI / statisk kontroll | `.github/workflows/` |
| Kursferdigheter for AI-assistenter | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->