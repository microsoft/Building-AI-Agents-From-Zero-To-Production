# AGENTS.md

Richtlijnen voor AI-codeeragenten (en menselijke bijdragers) die in deze repository werken. Als je een
geautomatiseerde agent bent die hier wijzigingen aanbrengt, lees dit bestand eerst en volg het op.

## Wat deze repository is

**AI-agenten bouwen van nul tot productie** is een Microsoft-leercursus. Het leert ontwikkelaars
om AI-agenten te ontwerpen, bouwen, evalueren, inzetten en beheren op **Microsoft Foundry** met behulp van het
**Microsoft Agent Framework (MAF)**. De inhoud is georganiseerd als een reeks lessen, elk met een
`README.md` en uitvoerbare Python-voorbeelden.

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

Hoofddocumenten: `README.md` (begin hier), `MIGRATION-GUIDE.md` (details SDK-migratie), `CHANGELOG.md`.

## Gouden regels

1. **Commit nooit geheimen.** Alleen `*.env.example` bestanden worden bijgehouden; echte `.env` bestanden worden
   door Git genegeerd. Hardcodeer geen endpoints, sleutels, tokens of verbindingsreeksen in voorbeelden of documentatie.
2. **Wijzig geen `translations/` of `translated_images/`.** Deze worden automatisch gegenereerd door een
   GitHub Action voor vertaling. Bewerk ze nooit handmatig; breng wijzigingen in de bron alleen aan in de lesbestanden op het hoogste niveau
   bestanden.
3. **Geen verouderde modellen.** Gebruik **`gpt-5.1`** voor chat/evaluatie en **`gpt-5-codex`** voor programmeren.
   Introduceer **geen** modellen als `gpt-4o`, `gpt-4.1`, of een ander uitgefaseerd model, en gebruik geen *GitHub Models*
   (uitgefaseerd op 30 juli 2026) — alle modellen worden aangeboden via Microsoft Foundry. Modellen worden uitgefaseerd volgens
   [het gepubliceerde schema van Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   per 10 december 2026, `gpt-5-codex` wordt uitgefaseerd op 17 maart 2027 en `gpt-5.1` op 13 juli 2027. De wekelijkse
   `check_model_lifecycle.py` uitvoering waarschuwt 180 dagen van tevoren en mislukt 60 dagen van tevoren. Wanneer dat gebeurt, implementeer je de
   vervanging, wijzig je de standaardwaarden, `.env.example` bestanden, `azure.yaml` en documentatie samen, en herhaal je de
   live controles van de lessen voordat je samenvoegt.
4. **Gebruik de huidige SDK-interface.** Voorbeelden zijn gericht op de componentpakketten van Agent Framework die zijn vastgezet in `requirements.txt`
   met `FoundryChatClient` en de **Responses API**. Introduceer de oudere
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patronen niet opnieuw.
5. **Houd de terminologie actueel**: *Microsoft Foundry* (niet "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *gehoste agent op je eigen AKS-cluster (BYO AKS, preview)*.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # voorbeelden authenticeren met uw ontwikkelaarsidentiteit
cp .env.example .env         # vul vervolgens uw Foundry-projectendpoint + model in
```

Vereisten: **Python 3.12+**, de **Azure CLI**, en toegang tot een **Microsoft Foundry**-project
met een ingezet GPT-5-seriemodel. Elke les-README vermeldt zijn eigen vereisten en de omgevingsvariabelen
die het nodig heeft (zie het `.env.example` op lesniveau waar aanwezig).

## Voorbeelden uitvoeren

De meeste les-2 voorbeelden starten een lokale **DevUI** op een speciale poort (bijvoorbeeld 8090–8096); de A2A
server in les 7 luistert op poort 9000. Controleer de docstring/README van elk voorbeeld voor het exacte commando
en poort. Omdat voorbeelden live Foundry-endpoints aanroepen, hebben ze een geldig `.env` en `az login` nodig.

## Wijzigingen valideren

Gebruik de [validatiecommando's in de README](./README.md#validate-the-samples).
Voer elke Python-contractsuite uit in de omgeving voor de bijbehorende `requirements.txt`.

- **Statische controle (moet slagen voordat er wordt gecommit):** byte-compileer elk voorbeeld.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  In Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-links:** CI controleert alle bronbestanden in Markdown met lychee. Controleer lokale ankers offline
  en openbare links met `.github/lychee.toml`.
- **Offline contracttests:** `tests/test_repository_contracts.py` laten de build mislukken wanneer een azd
  `azure.yaml` verwijst naar een ontbrekend project, entrypoint of Dockerfile, of een variabele leest die in geen enkele README of
  `.env.example` documentatie wordt vermeld, of wanneer een testsuite ontbreekt in de CI-matrix. Ook worden bronnen gescand op
  verouderde modellen, legacy-clients, GitHub Models-eindpunten en echte identificatiegegevens of geheimen. De
  meldingen vermelden het bestand en de regel, nooit de gevonden waarde.
- **azd-definities en gedocumenteerde opdrachten:** de `manifests` CI-taak installeert de azd-extensies die worden vermeld
  in `.github/azd-extensions.txt`, voert `azd ai agent doctor --local-only` uit voor elke `azure.yaml` die
  wordt gevonden, en voert `python .github/scripts/check_azd_docs.py`uit, dat Markdown-voorbeelden en
  GitHub Actions `run:` blokken controleert op `azd` opdrachten, subopdrachten en vlaggen die ontbreken in de geïnstalleerde
  Pull requests gebruiken de vastgezette versies van azd en
  extensies; volgens de wekelijkse planning wordt ook de nieuwste release uitgevoerd (`azd ext install
  microsoft.foundry`), zodat een wijziging upstream daar zichtbaar wordt voordat die de cursisten bereikt. Plaats
  `docs-check: skip` op de regel vóór een codeblok om een bewust voorbeeld van een verouderde opdracht uit te sluiten.
  Installeer lokaal dezelfde extensies en voer het script vervolgens uit vanuit de hoofdmap van de repository.
- **Levenscyclus van modellen:** volgens de wekelijkse planning en bij handmatige uitvoeringen (niet bij pull requests, omdat deze
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` alle modelnamen vindt die in de
  bronnen worden gebruikt en deze vergelijkt met het uitfaseringsschema van Learn. Er wordt 180 dagen voor uitfasering gewaarschuwd en de controle faalt
  60 dagen ervoor of zodra een model is uitgefaseerd. Modellen die de cursus verbiedt, worden genegeerd.
- **Smoketest:** `.github/workflows/smoke-test-hosted-agent.yml` kan een bestaande gehoste,
  standaardprompt of beheerde harness-implementatie (`workflow_dispatch` op `main`, met OIDC).
  Voor PR-controles zijn geen Azure-referenties of implementaties vereist. De les over AKS-hosting
  (Les 8) wordt alleen offline behandeld: unit-tests en `azd ai agent doctor --local-only`.

CI ontdekt automatisch `.py` bestanden en `azure.yaml` definities, zodat nieuwe voorbeelden worden meegenomen zonder aanpassingen
aan de workflow. Een nieuwe testsuite (een `tests/` map naast een `requirements.txt`) heeft één vermelding nodig in de
`python-samples` matrix; de contracttest mislukt totdat deze is toegevoegd. Commit geen code die niet slaagt
`py_compile`.

## Commitconventies

- Schrijf gefocuste commits met duidelijke, imperatieve berichten.
- Voeg de co-auteur trailer toe bij agent-ondersteunde commits:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Commit geen gegenereerde caches, virtuele omgevingen of `.env`-bestanden (allemaal genegeerd door git).

## Waar specifieke wijzigingen aan te brengen

| Wijziging | Locatie |
|--------|----------|
| Cursusverhaal / lestekst | `lesson-*/README.md` (alleen broncode — nooit `translations/`) |
| Uitvoerbare code | `lesson-*/**.py`, `setup_vector_store.py` |
| Afhankelijkheden | `requirements.txt` bestanden (versies vastgepind houden). Dependabot opent wekelijks gegroepeerde updates; voeg ze alleen samen als de validatieworkflow van de cursus slaagt |
| Documentatie voor omgevingsvariabelen | `.env.example`, op lesniveau `.env.example` |
| CI / statische controle | `.github/workflows/` |
| Cursusvaardigheden voor AI-assistenten | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->