# Ændringslog

Alle bemærkelsesværdige ændringer i **Building AI Agents from Zero to Production** dokumenteres her.

Formatet er baseret på [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dette kursus er et levende pensum snarere end en versionsstyret softwarepakke, så posterne grupperes
efter datoen, hvor et sæt ændringer blev tilføjet, snarere end efter et semantisk versionsnummer.

## 11. december 2026

- Opdaterede det offentlige basisimage til udviklingscontaineren til
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, samtidig med at kursets
  Python 3.12-runtime og den eksplicitte fastlåsning af image-major-versionen blev bevaret.
- Tilføjede CI-dækning, der bygger hele udviklingscontaineren, kører dens opsætningskommando,
  kontrollerer afhængigheder og kører testsuiten i roden som den ikke-privilegerede `vscode` bruger.
  En offline-kontrakttest forhindrer imageopdateringer i lydløst at ændre Python
  uden at opdatere kursets CI-matrix.

## 10. december 2026

- Tilføjede [Lektion 8: Hostede agenter på din egen AKS-klynge](./lesson-8-hosted-agents-on-aks/README.md)
  til **preview-** muligheden med egen AKS. Den gennemgår, hvornår man skal vælge den, den fælles driftsmodel
  og identiteterne, begrænsningerne i preview-versionen (herunder ingen udrulning af kildekode, så der kræves et
  containerimage), netværk og tilladelser samt en gennemgang af udrulning, aktivering og overvågning
  . Den indeholder en eksempelagent baseret på en container med en `azure.yaml` som bruger
  `agentHosting`, samt et offline `aks_preflight.py` værktøj, der kontrollerer en AKS-klynge i forhold til de
  dokumenterede krav. Der medfølger en ny `aks-hosted-agents` færdighed og offline-tests. Den
  eksempelagent og dens containerimage blev kørt mod en aktiv `gpt-5.1` udrulning uden for AKS.
  Klyngeklargøring, udrulning til AKS og overvågning følger Microsoft Learn og det officielle
  eksempel og er ikke blevet kørt fra start til slut, da de kræver et abonnement med preview-adgang og
  betalingspligtige Kata-noder.
- Tilføjede et [laboratorium med en gemt promptagent og Microsoft Copilot-harness](./lesson-2-agent-development/saved-agents/README.md).
  Eleverne kan sammenligne en versionsstyret promptdefinition, et preview-harness med et filarbejdsområde pr.
  samtale og den eksisterende hostede Python-runtime. Harness-eksemplet giver mulighed for at læse/og skrive
  filer uden at aktivere shell-kommandoer, webhentning eller underagenter.
- Opdaterede de kørbare eksempler til kompatible, fastlåste SDK-komponenter. Rettede DevUI-registrering,
  vektorbutiksindeksering, evalueringsinput, hostet udrulning, genafspilning af ChatKit-samtaler,
  godkendt Toolbox-registrering og håndtering af A2A-anmodnings/svar.
- Udvidede [kursets CI](./README.md#validate-the-samples) fra bytekompilering og links i ændrede dokumenter
  til runtime-kontrakttests, frontend-kontroller, containerbygninger, der starter de hostede agenter fra Lektion 4
  og AKS-agenten fra Lektion 8, kontroller af azd-definitioner samt al vedligeholdt Markdown.
  Pull requests og ugentlige kørsler kræver ingen Azure-legitimationsoplysninger. En separat manuel smoke-test kan
  målrettes en eksisterende udrulning af et hostet standardprompt- eller managed harness-agent. GitHub Actions-
  arbejdsgange lintes med actionlint, herunder skabelonerne til udrulning og evaluering i Lektion 13.
  Den første GitHub-hostede kørsel fandt to fejl, som lokale kørsler ikke kunne finde: lychee 0.24 ompakkede
  sit arkiv, så linkkontrollen blev ændret til `lychee-action` 2.9.0, og containerproberne
  forsøger nu igen ved enhver forbindelsesfejl, fordi Docker på Linux nulstiller en forbindelse til en publiceret port
  indtil serveren inde i containeren lytter.
- Udvidede Dependabot ud over GitHub Actions til de syv fastlåste Python-kravsæt, ChatKit-
  frontend og basisimages til containerne. Opdateringer grupperes i ugentlige pull requests efter en
  syvdages afkølingsperiode, så kursets valideringsarbejdsgang tester dem, før de flettes ind.
- Flyttede det validerede værktøjssæt til **azd 1.40.2** og **Foundry agents-udvidelsen 1.3.1**
  (tidligere `1.0.0-beta.22`). Pull requests tester disse fastlåste versioner. Den ugentlige kørsel tester også
  den nyeste azd og `azd ext install microsoft.foundry`, som er installationsmetoden, lektionerne
  underviser i, så en ny upstream-udgivelse vises dér, før den når eleverne. Den
  `microsoft.foundry` pakke indeholder ikke Beta evaluations-udvidelsen
  (`azure.ai.evaluations`, der bruges af `azd ai eval`) eller Beta dataset-udvidelsen
  (`azure.ai.dataset`, der bruges af `azd ai dataset`); lektioner, der har brug for dem, installerer dem eksplicit.
  En kørsel med en ren installation viste, at oprydningskommandoerne for datasæt i Lektion 9 ikke bestod
  dokumentationskontrollen, før udvidelsen blev fastlåst.
- Tilføjede offline-kontrakttests for repositoryet (`tests/test_repository_contracts.py`). Kørsel af CI-
  kontrollen mod et bevidst defekt manifest viste, at `azd ai agent doctor --local-only` ikke
  kontrollerer, om der findes et indgangspunkt til kodeudrulning, så testene kontrollerer projekt
  mappen, indgangspunktet, Dockerfile og dokumenterede variabler for hver azd-definition. De fejler også, hvis en testpakke ikke er
  koblet til CI, og scanner kilder for udgåede modeller, ældre klienter og aktive identifikatorer eller hemmeligheder.
  Det blev bekræftet, at hver regel fejler ved en indlagt overtrædelse uden at udskrive den fundne værdi.
- Tilføjede et dokumentationstjek, `.github/scripts/check_azd_docs.py`, som løser `azd` kommandoer i
  Markdown-eksempler og GitHub Actions- `run:` blokke i forhold til den installerede CLI's `--help`og fejler
  ved en ukendt underkommando eller et ukendt flag. Det køres i CI mod de udvidelsesversioner, der er fastlåst i
  `.github/azd-extensions.txt`, og ugentligt mod den nyeste udgivelse, så et omdøbt flag fanges
  før en elev støder på det. Den sidste lokale kørsel kontrollerede i en ren azd-konfiguration med kun de
  fastlåste udvidelser 337 kommandoer (med 64 forskellige) og ingen forældede kommandoer. En tidligere test
  af et dokument med seks indlagte fejl rapporterede alle seks.
- Dokumenterede modellens livscyklus og tilføjede en ugentlig kontrol. Microsoft Learn angiver, at `gpt-5-codex` udgår
  den 17. marts 2027, og at `gpt-5.1` udgår den 13. juli 2027, så README-filen i roden og `AGENTS.md` oplyser nu dette og
  forklarer, hvordan man skifter til en nyere model. `.github/scripts/check_model_lifecycle.py` læser Learn's
  udfasningsplan, finder alle de modeller, der nævnes i kilderne, og advarer 180 dage før udfasning samt
  fejler 60 dage før. Den køres efter den ugentlige plan i stedet for ved pull requests. Kursets modeller
  er uændrede og kræver stadig en beslutning inden disse datoer.
- Kørte Lektion 1–7 mod et aktivt Microsoft Foundry-projekt (`gpt-5.1`) og rettede det, som testen afdækkede.
  Klienten i Lektion 7 læser nu A2A Agent Card, før den kalder serveren, og serveren gentager ikke længere
  det endelige svar. Den første aktive smoke-test af den hostede agent i Lektion 4 besvarede en
  anmodning uden for emnet, så dens omfangsinstruktioner er strengere, og hele smoke-testsættet består nu. Et
  eksempel i Lektion 2, der kræver et personligt GitHub-token, blev ikke kørt, og Lektion 5's trin for egen
  lagring og capability host blev ikke kørt live.
- Tilføjede [Lektion 9: Agentoptimering](./lesson-9-agent-optimizer/README.md) (preview-version), med en
  evalueringsdrevet optimerings- og kandidatgennemgangssløjfe. Den bedste kandidat forbedrede den målte
  score live, men overtilpassede det lille datasæt, så lektionen kræver en evaluering på et holdout-datasæt før brug.
- Tilføjede [Lektion 10: Rutiner](./lesson-10-routines/README.md) (preview-version), med planlagte og
  hændelsesudløste agentkørsler, kørselsoversigt, livscyklusstyring og oprydning. Engangsrutiner og cron-rutiner med fem minutters interval
  blev afprøvet live; de hændelsesudløste forløb er dokumenteret, men ikke verificeret.
- Tilføjede [Lektion 11: Stemmeagenter](./lesson-11-voice-agents/README.md), der dækker den GA-administrerede stemme
  sti og preview-begrænsningerne omkring realtime, telefoni og relaterede funktioner. Klienter med indtastet tekst og WAV
  blev afprøvet live; en ren `azd deploy` og mikrofoninput er fortsat ikke verificeret.
- Tilføjede [Lektion 12: Produktionsovervågning](./lesson-12-production-monitoring/README.md), der dækker
  Application Insights-spor, KQL og løbende evaluering. De endelige filtrerede forespørgsler efter kørsler, volumen og
  fejl blev kørt live igen og tæller server-side agent-spænd én gang.
- Tilføjede [Lektion 13: CI//CD for agenter](./lesson-13-agent-cicd/README.md), med GitHub Actions-skabeloner
  til offlinekontroller af pull requests, smoke-tests i staging, evalueringsporte, promovering og tilbagerulning.
  Kommandoerne blev genafspillet mod et midlertidigt projekt; hverken en GitHub-hostet kørsel eller
  `azd pipeline config` blev kørt.
- Tilføjede [Lektion 14: Hukommelse og færdigheder](./lesson-14-memory-and-skills/README.md) (preview-version), der dækker
  hukommelse på tværs af samtaler, brugeradskillelse, sletning af hukommelse og versionsstyrede genanvendelige færdigheder. SDK-
  arbejdsgangene blev afprøvet live; `azd ai skill` CLI-handlinger er fortsat ikke verificeret.

## 2. december 2026

### Tilføjede
- **Valg af agenttype** i Lektion 1: Foundry-promptagenter, stemmestyrede promptagenter og hostede agenter;
  direkte kald til Responses API; deklarative Microsoft 365 Copilot-agenter og agenter med brugerdefineret motor; samt
  Microsoft Copilot-harness som et runtimevalg, ikke en anden agenttype.
- Korte forbindelser i Lektion 4–7, der forklarer, hvorfor Developer Onboarding Agent bruger en hostet
  agent, hvordan værktøjskasser spænder over agenttyper, og hvordan indbyggede underagenter adskiller sig fra netværksforbundne A2A-peers.
- En produktionssammenligning, et tjeklistepunkt for runtime-styring og en øvelse i scenarieklassificering
  i Lektion 5 samt aktuelle kildelinks i hver lektion.

### Ændrede
- Validerede opdateringen mod Microsofts dokumentation pr. **2. december 2026**. Microsofts
  Copilot-harness i Foundry er fortsat i **(preview)**, med valg kun ved oprettelse, uden understøttelse af
  egen model og uden anbefaling til produktion.
- Adskilte Copilot Studios opgraderings- **(preview)**, som opretter en ny harness-agent fra en
  standardagent, fra Foundrys runtimevalg, der kun foretages ved oprettelse.
- Rettede ældre vejledning: **Azure AI User → Foundry User**, gratis/altid aktiv sporing →
  telemetri, der skal konfigureres eksplicit og kan medføre omkostninger, migrering i gang → det allerede
  migrerede eksempel og påstande om Code Interpreter → det leverede kodeeksempel, der kun bruger modellen.
- Adskilte privat netværk fra det grundlæggende/valg af standardlager: BYO virtuelt netværk
  understøtter begge dele. Bevarede skellet mellem Hosted Agent og Capability Host.
- Markerede tidligere uddrag af Toolbox SDK som historiske eller illustrative og linkede til aktuel
  administrationsvejledning uden at ændre kodeeksempler eller fastlåste afhængigheder. Præciserede, at migreringsvejledningen
  dokumenterer SDK-signaturerne fra juli, ikke de aktuelle afhængighedsversioner.
- Erstattede pladsholderen om fremtidige hostingmuligheder i README-filen i roden med en oversigt over agenttyper og
  ændrede vejledningen om udfasning af GitHub Models til datid.
- Reparerede flyttede ChatKit- og A2A-ressourcelinks, linkede til Learn MCP-dokumentation i stedet for dens
  programmeringsmæssige endpoint og fjernede en ikke-eksisterende post om implementeringsplanen fra Lektion 4.

### Forældet / Fjernet
- **Foundry-deklarative arbejdsgange (preview) udgik den 1. december 2026.** Brug kodebaseret
  orkestrering med Microsoft Agent Framework i en hostet agent. Dette udfaser ikke Agent
  Framework-arbejdsgange. Se [vejledningen til tjenestemigrering](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` er fortsat en SDK-reference fra juli 2026, ikke en vejledning om ændringer i tjenesten.

## 13. juli 2026

### Tilføjede
- **Repository-hygiejne til offentlig deling** — hærdede `.gitignore` med dedikerede afsnit om
  Python / notesbøger / hemmeligheder / og operativsystemer (varianter af env-filer `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), samtidig med at alle `*.env.example`
  blev sporet. Tilføjede denne `CHANGELOG.md`, en `AGENTS.md` bidragyder/agentvejledning og kursusfærdigheds
  filer.

### Ændrede
- Forberedte repositoryet til offentlig deling: fjernede personlige identifikatorer og identifikatorer for aktive miljøer
  (for konti, projekter, ressourcegrupper og identiteter) fra offentliggjorte dokumenter og flyttede den interne
  moderniserings/gap-analyserapport ud af repositoryet (dens elevrettede opsummering findes i denne
  ændringslog).

## [2026 Foundry modernisation]

En komplet teknisk opdatering af terminologi og pensum, der bringer kurset på linje med
**Microsoft Foundry 2026-** platformen. Se `MIGRATION-GUIDE.md` for detaljer om migreringen på kodeniveau.

### Tilføjede
- **Lektion 5 – Hostede agenter i produktion** (`lesson-5-hosted-agents-production/`): Hostede agenter kontra
  Capability Hosts, egen Cosmos DB / Storage / AI Search, hukommelse og trådlagring,
  godkendelsesarbejdsgange for hostet MCP og en tjekliste for styring.
- **Lektion 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definér værktøjer én gang, og styr dem
  centralt, med et kørbart eksempel på forbrug (`toolbox_agent.py`) der når en værktøjskasse via ét
  MCP-endpoint.
- **Lektion 7 – Multi-Agent og A2A** (`lesson-7-multi-agent-a2a/`): eksponér en agent via den åbne
  Agent-to-Agent- (A2A-) protokol (`a2a_server.py`) og brug en ekstern agent som peer
  (`a2a_client.py`). Valideret live fra start til slut.
- **Opgaveanbefalingsagent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementerer Lektion 1, Scenarie 2 ved hjælp af GitHubs eksterne MCP-server som værktøj.
- **Opsætningsscript til vektorlager** (`setup_vector_store.py`): opretter og udfylder vektorlageret
  som medarbejdersøgningsagenten er afhængig af (tidligere omtalt, men manglede).
- **CI-smoketest + statisk kontrol** (`.github/workflows/smoke-test-hosted-agent.yml`): et `static` job kører
  `py_compile` og markdown-link-check ved hver PR/push; et `smoke` job kører AI Smoke Test
  handlingen mod en implementeret, hostet agent (OIDC, `workflow_dispatch`).
- **Forudsætninger og vejledning til opsætning** føjet til hver lektion og til rodens README
  (Python 3.12+, `az login`, vejledning om modeller, omkostninger og oprydning).
- **Nyt hoveddokument**: `MIGRATION-GUIDE.md`.

### Ændret
- **Omdøbning**: *Azure AI Foundry* → **Microsoft Foundry** i hele kurset.
- **SDK-migrering** til den aktuelle Microsoft Agent Framework-overflade — eksemplerne bruger nu
  `agent-framework` `1.2.0` med `FoundryChatClient` og den **Responses API**, i stedet for
  tidligere `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstre.
- **Fastlåste afhængigheder**: `requirements.txt` fastlåser nu `agent-framework`, `agent-framework-foundry`
  og relaterede pakker i stedet for at installere versioner af pre-release-pakker uden fastlåste versioner, så eksemplerne kan genskabes reproducerbart.
- **Miljøvariabler** afstemt på tværs af `deploy.py`, `agent.yaml`, `main.py` og
  `.env.example` filerne.
- README'ens arkitekturdiagrammer og agentens/scenarieoversigt omskrevet, så den stemmer overens med den leverede kode.

### Rettet
- Rettede det ødelagte link fra rodens README til Lektion 4 (`lesson-4-agentdeployment`).
- Skrev den tidligere tomme README til Lektion 3 (evalueringer + observerbarhed).
- Erstattede det forældede `asyncio.get_event_loop().run_until_complete` mønster i
  agenten til læringsanbefalinger.

### Forældet / Fjernet
- Fjernede al brug af de udfasede **GPT-4o / GPT-4.1** modeller. Chat- og evalueringseksempler bruger nu
  **gpt-5.1**; kodeeksempler bruger **gpt-5-codex**.
- Dokumenterede, at **GitHub Models** udfases (30. juli 2026); kurset stiller alle modeller til rådighed
  via Microsoft Foundry og er ikke afhængigt af GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->