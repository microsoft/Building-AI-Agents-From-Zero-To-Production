# Ændringslog

Alle bemærkelsesværdige ændringer i **Opbygning af AI-agenter fra bunden til produktion** dokumenteres her.

Formatet er baseret på [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dette kursus er et levende pensum snarere end en softwarepakke med versionsnumre, så poster grupperes
efter datoen, hvor et sæt ændringer blev indført, snarere end efter et semantisk versionsnummer.

## 10. december 2026

- Tilføjet [Lektion 8: Hostede agenter på din egen AKS-klynge](./lesson-8-hosted-agents-on-aks/README.md)
  til **preview-** medbring-din-egen-AKS-muligheden. Den gennemgår, hvornår den bør vælges, den fælles driftsmodel
  og identiteter, begrænsningerne ved preview-funktionen (herunder at implementering af kildekode ikke er understøttet, så der kræves et
  containerimage), netværk og tilladelser samt en gennemgang af implementering, kald og overvågning
  trin for trin. Den indeholder en eksempelagent baseret på en container med en `azure.yaml` der bruger
  `agentHosting`, samt et offline `aks_preflight.py` værktøj, der kontrollerer en AKS-klynge i forhold til de
  dokumenterede krav. Der medfølger en ny `aks-hosted-agents` kompetence og offline-tests. Den
  eksempelagent og dens containerimage blev kørt mod en aktiv `gpt-5.1` implementering uden for AKS.
  Klyngeklargøring, implementering på AKS og overvågning følger Microsoft Learn og det officielle
  eksempel og er ikke kørt fra start til slut, da det kræver et abonnement med aktiveret preview og
  fakturerbare Kata-noder.
- Tilføjet en [lab om gemte promptagenter og Microsoft Copilot-harnesser](./lesson-2-agent-development/saved-agents/README.md).
  Deltagerne kan sammenligne en versionsstyret promptdefinition, en preview-harness med et
  filområde pr. samtale og det eksisterende hostede Python-runtime. Harness-eksemplet giver mulighed for at læse filer/og skrive til dem
  uden at aktivere shell-kommandoer, webhentning eller underagenter.
- Opdateret de kørbare eksempler, så de bruger kompatible SDK-komponenter med fastlåste versioner. Rettet registrering af DevUI,
  indeksering af vektorlager, evalueringsinput, hostet implementering, afspilning af ChatKit-samtaler,
  godkendt Toolbox-opdagelse og håndtering af A2A-anmodnings/og -svar.
- Udvidet [kursets CI](./README.md#validate-the-samples) fra bytekompilering og links i ændrede dokumenter
  til runtimekontrakttests, frontendkontroller, containerbygninger, der starter de hostede agenter fra lektion 4
  og lektion 8 på AKS, kontroller af azd-definitioner og al vedligeholdt Markdown.
  Pull requests og ugentlige kørsler kræver ikke Azure-legitimationsoplysninger. En separat manuel smoke-test kan
  rettes mod en eksisterende hostet implementering, en standardprompt eller en administreret harness-implementering. GitHub Actions
  workflows kontrolleres med actionlint, herunder skabelonerne til implementering og evaluering i lektion 13.
  Den første kørsel på GitHub-hostede runners fandt to fejl, som lokale kørsler ikke kunne finde: lychee 0.24 ompakker
  sit arkiv, så linkkontrollen blev flyttet til `lychee-action` 2.9.0, og containerproberne
  prøver nu igen ved alle forbindelsesfejl, fordi Docker på Linux nulstiller en forbindelse til en publiceret port,
  indtil serveren inde i containeren lytter.
- Udvidet Dependabot fra GitHub Actions til også at omfatte de syv fastlåste Python-kravsæt, ChatKit
  frontend og containerbasisaftryk. Opdateringer samles i ugentlige pull requests efter en
  syvdages nedkølingsperiode, så kursets valideringsworkflow tester dem, før de flettes ind.
- Flyttet den validerede værktøjskæde til **azd 1.40.2** og **Foundry agents-udvidelsen 1.3.1**
  (tidligere `1.0.0-beta.22`). Pull requests tester disse fastlåste versioner. Den ugentlige kørsel tester også
  den nyeste azd og `azd ext install microsoft.foundry`, som er den installationsmetode, lektionerne
  underviser i, så en ny upstream-udgivelse vises dér, før den når kursisterne. Den
  `microsoft.foundry` samlede pakke indeholder ikke Beta evaluations-udvidelsen
  (`azure.ai.evaluations`, der bruges af `azd ai eval`) eller Beta dataset-udvidelsen
  (`azure.ai.dataset`, der bruges af `azd ai dataset`); lektioner, der har brug for dem, installerer dem eksplicit.
  En ren installation viste, at datasætskommandoerne i oprydningen i lektion 9 ikke bestod
  dokumentationskontrollen, før denne udvidelse blev fastlåst.
- Tilføjet offlinekontrakttests for repositoryet (`tests/test_repository_contracts.py`). Kørsel af CI
  kontrollen mod et bevidst fejlbehæftet manifest viste, at `azd ai agent doctor --local-only` ikke
  kontrollerer, om der findes et indgangspunkt til kodeimplementering, så testene kontrollerer hver azd-definitions projekt
  mappe, indgangspunkt, Dockerfile og dokumenterede variabler. De fejler også, hvis en testpakke ikke er
  tilsluttet CI, og scanner kilder efter udfasede modeller, ældre klienter samt aktive identifikatorer eller hemmeligheder.
  Det blev bekræftet, at hver regel fejler ved en indlagt overtrædelse uden at udskrive den værdi, der blev fundet.
- Tilføjet en dokumentationskontrol, `.github/scripts/check_azd_docs.py`, der opløser `azd` kommandoer i
  Markdown-eksempler og GitHub Actions `run:` blokke i forhold til den installerede CLI's `--help`, og fejler
  ved en ukendt underkommando eller et ukendt flag. Den kører i CI mod de udvidelsesversioner, der er fastlåst i
  `.github/azd-extensions.txt`, og ugentligt mod den nyeste udgivelse, så et omdøbt flag opdages
  før en kursist støder på det. Den sidste lokale kørsel i en ren azd-konfiguration, der kun indeholdt de
  fastlåste udvidelser, kontrollerede 337 kommandoer (med 64 forskellige) og ingen forældede kommandoer. En tidligere test af et
  dokument med seks indlagte fejl rapporterede alle seks.
- Dokumenteret modellivscyklussen og tilføjet en ugentlig kontrol. Microsoft Learn angiver, at `gpt-5-codex` udgår
  den 17. marts 2027, og at `gpt-5.1` udgår den 13. juli 2027, så README-filen i roden og `AGENTS.md` siger nu dette og
  forklarer, hvordan man skifter til en nyere model. `.github/scripts/check_model_lifecycle.py` læser Learn's
  udfasningsplan, finder alle modeller, der nævnes i kilderne, og advarer 180 dage før udfasning samt
  fejler 60 dage før. Den kører efter den ugentlige tidsplan og ikke ved pull requests. Kursets modeller
  er ikke ændret og kræver stadig en beslutning inden disse datoer.
- Kørt lektion 1–7 mod et aktivt Microsoft Foundry-projekt (`gpt-5.1`) og rettet de problemer, der blev fundet.
  Klienten i lektion 7 læser nu A2A-agentkortet, før den kalder serveren, og serveren gentager ikke længere
  det endelige svar. Den første aktive smoke-test af den hostede agent i lektion 4 besvarede en
  anmodning uden for emnet, så instruktionerne om agentens omfang er blevet strammet, og hele smoke-testpakken består nu. Ét
  eksempel i lektion 2, der kræver et personligt GitHub-token, blev ikke kørt, og lektion 5's trin til medbring-din-egen
  lagring og capability-host blev ikke kørt aktivt.
- Tilføjet [Lektion 9: Agentoptimering](./lesson-9-agent-optimizer/README.md) (preview), med en
  optimerings- og kandidatanmeldelsesløkke drevet af evaluering. Den aktive vinder forbedrede den målte
  score, men overtilpassede det lille datasæt, så lektionen kræver en evaluering på tilbageholdte data før brug.
- Tilføjet [Lektion 10: Rutiner](./lesson-10-routines/README.md) (preview), med planlagte og
  hændelsesudløste agentkørsler, kørselsoversigt, livscyklusstyring og oprydning. Rutiner, der kørte én gang og hvert femte minut,
  blev afprøvet aktivt; hændelsesudløste forløb er fortsat dokumenteret, men ikke verificeret.
- Tilføjet [Lektion 11: Stemmeagenter](./lesson-11-voice-agents/README.md), der dækker den GA-administrerede stemme
  sti og preview-begrænsningerne for realtid, telefoni og relaterede funktioner. Klienter med indtastet tekst og WAV
  blev afprøvet aktivt; en ren `azd deploy` og input fra mikrofon er fortsat ikke verificeret.
- Tilføjet [Lektion 12: Produktionsovervågning](./lesson-12-production-monitoring/README.md), der dækker
  Application Insights-spor, KQL og løbende evaluering. De endelige filtrerede forespørgsler for kørsler, mængde og
  fejl blev kørt igen aktivt og tæller serversidens agent-spænd én gang.
- Tilføjet [Lektion 13: CI/CD for agenter](./lesson-13-agent-cicd/README.md), med GitHub Actions-skabeloner
  til offlinekontroller af pull requests, smoke-tests i staging, evalueringsporte, promovering og tilbagerulning.
  Kommandoerne blev afspillet mod et midlertidigt projekt; hverken en GitHub-hostet kørsel eller
  `azd pipeline config` blev kørt.
- Tilføjet [Lektion 14: Hukommelse og kompetencer](./lesson-14-memory-and-skills/README.md) (preview), der dækker
  hukommelse på tværs af samtaler, brugeradskillelse, sletning af hukommelse og versionsstyrede, genbrugelige kompetencer. SDK-arbejdsgangene
  blev afprøvet aktivt; `azd ai skill` CLI-handlinger er fortsat ikke verificeret.

## 2. december 2026

### Tilføjet
- **Valg af agenttype** i lektion 1: Foundry-promptagenter, stemmebaserede promptagenter og hostede agenter;
  direkte kald til Responses API; deklarative Microsoft 365 Copilot-agenter og agenter med brugerdefineret motor; samt
  Microsoft Copilot-harness som et valg af runtime, ikke som endnu en agenttype.
- Korte forbindelser i lektion 4–7, der forklarer, hvorfor Developer Onboarding Agent bruger en hostet
  agent, hvordan værktøjskasser fungerer på tværs af agenttyper, og hvordan indbyggede underagenter adskiller sig fra netværksforbundne A2A-peers.
- En produktionssammenligning, et punkt på tjeklisten for runtime-styring og en øvelse i scenarieklassificering
  i lektion 5 samt aktuelle kildelinks i alle lektioner.

### Ændret
- Valideret opdateringen mod Microsofts dokumentation pr. den **2. december 2026**. Microsoft
  Copilot-harness i Foundry er fortsat **(i preview)**, med valg kun ved oprettelse, ingen understøttelse af
  medbring-din-egen-model og ingen anbefaling til produktion.
- Skelnede mellem opgraderingsfunktionen i Copilot Studio **(i preview)**, som opretter en ny harness-agent ud fra en
  standardagent, og Foundrys valg af runtime, som kun kan foretages ved oprettelse.
- Rettede ældre vejledning: **Azure AI User → Foundry User**, gratis/altid aktiv sporing →
  telemetri, der konfigureres eksplicit og kan medføre gebyrer; migrering i gang → det allerede
  migrerede eksempel; og påstande om Code Interpreter → det leverede kodningseksempel, der kun bruger modellen.
- Adskilte privat netværk fra det grundlæggende valg af/standardlager: BYO-virtuelt netværk
  understøtter begge dele. Bevarede skellet mellem Hosted Agent og Capability Host.
- Markerede tidligere uddrag fra Toolbox SDK som historiske eller illustrative og linkede til aktuel administrations
  vejledning uden at ændre kodeeksempler eller fastlåste afhængigheder. Præciserede, at migrationsvejledningen
  registrerer SDK-signaturerne fra juli og ikke de aktuelle afhængighedsversioner.
- Erstattede pladsholderen om fremtidige hostingmuligheder i README-filen i roden med oversigten over agenttyper og
  ændrede vejledningen om udfasning af GitHub Models til datid.
- Reparerede flyttede links til ChatKit- og A2A-ressourcer, linkede til Learn MCP-dokumentationen i stedet for dens
  programmeringsmæssige endepunkt og fjernede en post om en implementeringsplan, som ikke fandtes, fra lektion 4.

### Udfaset / Fjernet
- **Foundry-deklarative workflows (i preview) udfaset den 1. december 2026.** Brug kodebaseret
  orkestrering med Microsoft Agent Framework i en hostet agent. Dette udfaser ikke Agent
  Framework-workflows. Se [vejledningen til tjenestemigrering](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` er fortsat en SDK-reference fra juli 2026, ikke en vejledning om ændringer af tjenesten.

## 13. juli 2026

### Tilføjet
- **Klare retningslinjer for deling af repositoryet offentligt** — sikret `.gitignore` med dedikerede afsnit om
  Python / notesbøger / hemmeligheder / og operativsystemer (varianter af env-filer, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)samtidig med at alle `*.env.example`
  filer under versionsstyring blev bevaret. Tilføjet denne `CHANGELOG.md`, en `AGENTS.md` bidragyder/agentvejledning og kursuskompetence
  filer.

### Ændret
- Forberedte repositoryet til offentlig deling: fjernede personlige identifikatorer og identifikatorer fra aktive miljøer
  (for konti, projekter, ressourcegrupper og identiteter) fra offentliggjorte dokumenter og flyttede den interne
  moderniserings/gap-analyserapport ud af repositoryet (— dens kursistrettede opsummering findes i denne
  ændringslog).

## [2026 Foundry modernisation]

En komplet teknisk opdatering, opdatering af terminologi og pensum, der bringer kurset på linje med
**Microsoft Foundry 2026** platformen. Se `MIGRATION-GUIDE.md` for oplysninger om migreringen på kodeniveau.

### Tilføjet
- **Lektion 5 – Hostede agenter i produktion** (`lesson-5-hosted-agents-production/`): hostede agenter kontra
  Capability Hosts, medbring-din-egen Cosmos DB / Storage / AI Search, hukommelse og trådlagring,
  godkendelsesworkflows for hostet MCP samt en tjekliste for styring.
- **Lektion 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definér værktøjer én gang, og administrer dem
  centralt, samt et kørbart eksempel på brug (`toolbox_agent.py`) der når en værktøjskasse via et
  enkelt MCP-endepunkt.
- **Lektion 7 – Multi-Agent og A2A** (`lesson-7-multi-agent-a2a/`): gør en agent tilgængelig via den åbne
  Agent-to-Agent- (A2A) protokol (`a2a_server.py`) og brug en ekstern agent som peer
  (`a2a_client.py`). Valideret aktivt fra start til slut.
- **Opgaveanbefalingsagent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementerer scenarie 2 fra lektion 1 ved hjælp af GitHub-fjernserveren til MCP som værktøj.
- **Script til opsætning af vektorlager** (`setup_vector_store.py`): opretter og udfylder vektorlageret,
  som medarbejdersøgeagenten afhænger af, (men som tidligere kun var nævnt og manglede.).
- **CI-smoketest + statisk gate** (`.github/workflows/smoke-test-hosted-agent.yml`): et `static` job kører
  `py_compile` og markdown-link-check ved hver PR/push; et `smoke` job kører AI Smoke Test
  actionen mod en udrullet hostet agent (OIDC, `workflow_dispatch`).
- **Forudsætninger og opsætningsvejledning** tilføjet til hver lektion og til rodens README
  (Python 3.12+, `az login`, vejledning om modeller, omkostninger og oprydning).
- **Nyt hoveddokument**: `MIGRATION-GUIDE.md`.

### Ændret
- **Omdøbning**: *Azure AI Foundry* → **Microsoft Foundry** gennem hele kurset.
- **SDK-migrering** til den aktuelle Microsoft Agent Framework-grænseflade — eksemplerne bruger nu
  `agent-framework` `1.2.0` med `FoundryChatClient` og **Responses API**, i stedet for
  tidligere `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstre.
- **Fastlåste afhængigheder**: `requirements.txt` fastlåser nu versionerne af `agent-framework`, `agent-framework-foundry`
  og relaterede pakker i stedet for at installere forhåndsudgivelser uden fastlåste versioner, så eksemplerne kan genskabes pålideligt.
- **Miljøvariabler** afstemt på tværs af `deploy.py`, `agent.yaml`, `main.py` og
  `.env.example` filerne.
- README-arkitekturdiagrammerne og agentens/scenariekatalog er omskrevet, så det stemmer overens med den leverede kode.

### Rettet
- Rettede det ødelagte link i rodens README til lektion 4 (`lesson-4-agentdeployment`).
- Skrev README'en til lektion 3, som tidligere var tom (evalueringer + observerbarhed).
- Erstattede det udfasede `asyncio.get_event_loop().run_until_complete` mønster i
  agenten til læringsanbefalinger.

### Udfaset / Fjernet
- Fjernede al brug af de udfasede **GPT-4o / GPT-4.1** modeller. Chat- og evalueringseksempler bruger nu
  **gpt-5.1**; kodeeksempler bruger **gpt-5-codex**.
- Dokumenterede, at **GitHub Models** udfases (30. juli 2026); kurset understøtter alle modeller
  via Microsoft Foundry og er ikke afhængigt af GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->