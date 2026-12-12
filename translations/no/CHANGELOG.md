# Endringslogg

Alle bemerkelsesverdige endringer i **Building AI Agents from Zero to Production** er dokumentert her.

Formatet er basert på [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dette kurset er en levende læreplan snarere enn en programvarepakke med versjonsnumre, så oppføringene grupperes
etter datoen da et sett med endringer ble publisert, snarere enn etter et semantisk versjonsnummer.

## 10. desember 2026

- Lagt til [Leksjon 8: Drift av agenter på din egen AKS-klynge](./lesson-8-hosted-agents-on-aks/README.md)
  for **forhåndsversjonen av** alternativet der du bruker din egen AKS-klynge. Den dekker når du bør velge det, den delte driftsmodellen
  og identitetene, begrensningene i forhåndsversjonen (inkludert at kode ikke kan distribueres direkte, så et
  containeravtrykk kreves), nettverk og tillatelser samt en gjennomgang av utrulling, bruk og overvåking
  gjennomgang. Den inkluderer en eksempelagent basert på en container, med en `azure.yaml` som bruker
  `agentHosting`, samt et frakoblet `aks_preflight.py` verktøy som kontrollerer en AKS-klynge mot de
  dokumenterte kravene. En ny `aks-hosted-agents` ferdighet og frakoblede tester er inkludert. Den
  eksempelagenten og containeravtrykket ble kjørt mot en aktiv `gpt-5.1` utrulling utenfor AKS.
  Klyngeklargjøring, utrulling til AKS og overvåking følger Microsoft Learn og det offisielle
  eksempelet, og er ikke kjørt fra start til slutt fordi de krever et abonnement med tilgang til forhåndsversjonen og
  fakturerbare Kata-noder.
- Lagt til en [lab for agenter med lagrede ledetekster og Microsoft Copilot-harness](./lesson-2-agent-development/saved-agents/README.md).
  Deltakerne kan sammenligne en versjonsstyrt ledetekstdefinisjon, en forhåndsversjon av et harness med et
  filområde per samtale og det eksisterende vertsbaserte Python-kjøremiljøet. Harness-eksempelet tillater lesing og/skriving
  av filer uten å aktivere skallkommandoer, nettinnhenting eller underagenter.
- Oppdaterte de kjørbare eksemplene med kompatible, låste SDK-komponenter. Rettet registrering av DevUI,
  indeksering av vektorlagre, evalueringsinndata, vertsbasert utrulling, avspilling av ChatKit-samtaler,
  autentisert Toolbox-oppdagelse og håndtering av A2A-forespørsler/og -svar.
- Utvidet [CI for kurset](./README.md#validate-the-samples) fra bytekompilering og lenker i endrede dokumenter
  til kjøretidstester av kontrakter, frontend-kontroller, containerbygg som starter de vertsbaserte agentene fra leksjon 4
  og leksjon 8 på AKS, kontroller av azd-definisjoner og all vedlikeholdt Markdown.
  Pull-forespørsler og ukentlige kjøringer trenger ikke Azure-legitimasjon. En separat manuell røyktest kan
  kjøres mot en eksisterende utrulling av en vertsbasert agent, en standardagent for ledetekster eller et administrert harness. GitHub Actions-
  arbeidsflyter kontrolleres med actionlint, inkludert malene for utrulling og evaluering i leksjon 13.
  Den første kjøringen på GitHub-hostede kjøremiljøer avdekket to feil som lokale kjøringer ikke fant: lychee 0.24 pakket om
  arkivet, så lenkekontrollen ble flyttet til `lychee-action` 2.9.0, og containerkontrollene
  prøver nå på nytt ved alle tilkoblingsfeil, fordi Docker på Linux tilbakestiller en tilkobling til en publisert port
  fram til serveren inne i containeren lytter.
- Utvidet Dependabot fra GitHub Actions til de sju låste Python-avhengighetssettene, ChatKit-
  frontend-koden og containergrunnavtrykkene. Oppdateringer grupperes i ukentlige pull-forespørsler etter en
  nedkjølingsperiode på sju dager, slik at valideringsarbeidsflyten for kurset tester dem før de flettes inn.
- Oppgraderte den validerte verktøykjeden til **azd 1.40.2** og **Foundry agents-utvidelsen 1.3.1**
  (tidligere `1.0.0-beta.22`). Pull-forespørsler tester disse låste versjonene. Den ukentlige kjøringen tester også
  den nyeste azd-versjonen og `azd ext install microsoft.foundry`, som er installasjonsmåten leksjonene
  lærer bort, slik at en ny oppstrømsversjon dukker opp der før den når deltakerne. Pakken
  `microsoft.foundry` inkluderer ikke Beta evaluations-utvidelsen
  (`azure.ai.evaluations`, som brukes av `azd ai eval`) eller Beta dataset-utvidelsen
  (`azure.ai.dataset`, som brukes av `azd ai dataset`); leksjoner som trenger dem, installerer dem eksplisitt.
  En ren installasjon viste at datasettkommandoene for opprydding i leksjon 9 ikke besto
  dokumentasjonskontrollen før utvidelsen ble låst til en bestemt versjon.
- La til frakoblede tester av depotkontrakter (`tests/test_repository_contracts.py`). Kjøring av CI-
  kontrollen mot et bevisst ødelagt manifest viste at `azd ai agent doctor --local-only` ikke
  kontrollerer at et inngangspunkt for kodeutrulling finnes, så testene kontrollerer prosjektmappen,
  inngangspunktet, Dockerfile-filen og de dokumenterte variablene i hver azd-definisjon. De feiler også hvis en testpakke ikke er
  koblet til CI, og skanner kildekoden etter utgåtte modeller, eldre klienter og aktive identifikatorer eller hemmeligheter.
  Det ble bekreftet at hver regel feiler ved et forhåndsinnlagt brudd, uten å skrive ut verdien som ble funnet.
- La til en dokumentasjonskontroll, `.github/scripts/check_azd_docs.py`, som løser opp `azd` kommandoer i
  Markdown-eksempler og GitHub Actions- `run:` blokker mot den installerte CLI-ens `--help`, og feiler
  ved en ukjent underkommando eller et ukjent flagg. Den kjøres i CI mot utvidelsesversjonene som er låst i
  `.github/azd-extensions.txt`, og ukentlig mot den nyeste utgaven, slik at et omdøpt flagg oppdages
  før en deltaker støter på det. Den siste lokale kjøringen, med en ren azd-konfigurasjon som bare inneholdt de
  låste utvidelsene, kontrollerte 337 kommandoer (med 64 ulike) og ingen utdaterte kommandoer. En tidligere test med et
  dokument som inneholdt seks forhåndsinnlagte feil, rapporterte alle seks.
- Dokumenterte modellens livssyklus og la til en ukentlig kontroll. Microsoft Learn oppgir at `gpt-5-codex` avvikles
  17. mars 2027 og at `gpt-5.1` avvikles 13. juli 2027, så rot-README-filen og `AGENTS.md` opplyser nå om dette og
  forklarer hvordan man går over til en nyere modell. `.github/scripts/check_model_lifecycle.py` leser Learn sin
  avviklingsplan, finner alle modellene som er nevnt i kildekoden, og varsler 180 dager før en avvikling og
  feiler 60 dager før. Den kjøres etter den ukentlige planen, ikke ved pull-forespørsler. Modellene i kurset
  er uendret, og det må fortsatt tas en beslutning før disse datoene.
- Kjørte leksjon 1–7 mot et aktivt Microsoft Foundry-prosjekt (`gpt-5.1`) og rettet det som ble avdekket.
  Klienten i leksjon 7 leser nå A2A Agent Card før den kaller serveren, og serveren gjentar ikke lenger
  det endelige svaret. Den første aktive røyktesten av den vertsbaserte agenten fra leksjon 4 besvarte en
  forespørsel utenfor temaet, så instruksjonene for agentens virkeområde er strengere, og hele røyktestpakken består nå. Ett
  eksempel fra leksjon 2 som krever et personlig GitHub-token, ble ikke kjørt, og trinnene i leksjon 5 for å bruke egen
  lagring og en kapabilitetsvert ble ikke kjørt i et aktivt miljø.
- Lagt til [Leksjon 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (forhåndsversjonen), med en
  evalueringsdrevet sløyfe for optimalisering og gjennomgang av kandidater. Den beste kandidaten ga bedre målt
  poengsum, men ble overtilpasset det lille datasettet, så leksjonen krever en evaluering mot holdte data før bruk.
- Lagt til [Leksjon 10: Rutiner](./lesson-10-routines/README.md) (forhåndsversjonen), med planlagte og
  hendelsesutløste agentkjøringer, kjøringshistorikk, livssyklusstyring og opprydding. Engangsrutiner og cron-rutiner hvert femte minutt
  ble testet i et aktivt miljø; hendelsesutløste forløp er dokumentert, men ikke verifisert.
- Lagt til [Leksjon 11: Taleagenter](./lesson-11-voice-agents/README.md), som dekker den generelt tilgjengelige administrerte talebanen
  og grensene for forhåndsversjonen av sanntidsfunksjoner, telefoni og relaterte funksjoner. Klienter for skrevet tekst og WAV
  ble testet i et aktivt miljø; en ren `azd deploy` og mikrofoninndata er fortsatt ikke verifisert.
- Lagt til [Leksjon 12: Produksjonsovervåking](./lesson-12-production-monitoring/README.md), som dekker
  Application Insights-spor, KQL og kontinuerlig evaluering. De siste filtrerte spørringene for kjøringer, volum og
  feil ble kjørt på nytt i et aktivt miljø og teller serverbaserte agentspenn én gang.
- Lagt til [Leksjon 13: CI/og CD for agenter](./lesson-13-agent-cicd/README.md), med GitHub Actions-maler
  for frakoblede kontroller av pull-forespørsler, røyktester i staging, evalueringsporter, promotering og tilbakerulling.
  Kommandoene ble kjørt på nytt mot et midlertidig prosjekt; verken en GitHub-vertet kjøring eller
  `azd pipeline config` ble kjørt.
- Lagt til [Leksjon 14: Minne og ferdigheter](./lesson-14-memory-and-skills/README.md) (forhåndsversjonen), som dekker
  minne på tvers av samtaler, isolering av brukere, sletting av minne og versjonsstyrte, gjenbrukbare ferdigheter. Arbeidsflytene i
  SDK-en ble testet i et aktivt miljø; `azd ai skill` CLI-operasjoner er fortsatt ikke verifisert.

## 2. desember 2026

### Lagt til
- **Valg av agenttype** i leksjon 1: Foundry-ledetekst-, stemmebaserte ledetekst- og vertsbaserte agenter;
  direkte kall til Responses API; deklarative agenter og agenter med egendefinert motor i Microsoft 365 Copilot; og
  Microsoft Copilot-harness som et valg av kjøremiljø, ikke en egen agenttype.
- Korte koblinger i leksjon 4–7 som forklarer hvorfor Developer Onboarding Agent bruker en vertsbasert
  agent, hvordan verktøykasser fungerer på tvers av agenttyper, og hvordan innebygde underagenter skiller seg fra A2A-motparter over nettverket.
- En produksjonssammenligning, et sjekkpunkt for styring av kjøremiljøer og en øvelse i scenarioklassifisering
  i leksjon 5, samt oppdaterte kildelenker i hver leksjon.

### Endret
- Validerte oppdateringen mot Microsoft-dokumentasjonen per **2. desember 2026**. Microsoft
  Copilot-harness i Foundry er fortsatt i **(forhåndsversjon)**, med valg kun ved opprettelse, uten støtte for
  egen modell og uten anbefaling for produksjonsbruk.
- Skilte oppgraderingsfunksjonen i Copilot Studio sin **(forhåndsversjon)**, som oppretter en ny harness-agent fra en
  standardagent, fra Foundrys valg av kjøremiljø, som bare er tilgjengelig ved opprettelse.
- Korrigerte eldre veiledning: **Azure AI User → Foundry User**, gratis/alltid-på-sporing →
  eksplisitt konfigurert telemetri med mulige kostnader, migrering pågår → det allerede
  migrerte eksempelet, og påstander om Code Interpreter → det leverte kodeeksempelet som bare bruker modellen.
- Skilte privat nettverk fra det grunnleggende/valget av standardlagring: BYO-virtuelt nettverk
  støtter begge deler. Beholdt skillet mellom vertsbasert agent og kapabilitetsvert.
- Merket tidligere utdrag fra Toolbox SDK som historiske eller illustrative, og lenket til gjeldende veiledning for
  administrasjon uten å endre kodeeksempler eller låste avhengigheter. Presiserte at migreringsveiledningen
  dokumenterer SDK-signaturene fra juli, ikke gjeldende avhengighetsversjoner.
- Erstattet plassholderen om framtidige vertsalternativer i rot-README-filen med en oversikt over agenttyper, og
  endret veiledningen om avviklingen av GitHub Models til fortid.
- Reparerte flyttede ChatKit- og A2A-ressurslenker, lenket til Learn MCP-dokumentasjonen i stedet for det
  programmatiske endepunktet og fjernet en oppføring om en implementeringsplan som ikke finnes, fra leksjon 4.

### Avviklet / Fjernet
- **deklarative Foundry-arbeidsflyter (forhåndsversjonen) avviklet 1. desember 2026.** Bruk kodebasert
  orkestrering med Microsoft Agent Framework i en vertsbasert agent. Dette betyr ikke at Agent
  Framework-arbeidsflyter avvikles. Se [veiledningen for tjenestemigrering](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` er fortsatt en SDK-referanse fra juli 2026, ikke en veiledning om tjenesteendringer.

## 13. juli 2026

### Lagt til
- **Rydding i depotet for offentlig deling** – herdet `.gitignore` med egne avsnitt for
  Python / notatbøker / hemmeligheter / og operativsystem (varianter av env-filer, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), samtidig som alle `*.env.example`
  forble sporingsstyrte. La til denne `CHANGELOG.md`, en `AGENTS.md` bidragsyter-/agentveiledning og kursferdighet
  filer.

### Endret
- Klargjorde depotet for offentlig deling: fjernet personlige identifikatorer og identifikatorer fra aktive miljøer
  (som kontonavn, prosjektnavn, ressursgruppenavn og identitetsnavn) fra publiserte dokumenter, og flyttet den interne
  moderniserings-/gap-analyserapporten ut av depotet (Det deltakerrettede sammendraget av rapporten finnes i denne
  endringsloggen).

## [2026 Foundry modernisation]

En fullstendig teknisk oppdatering, terminologioppdatering og læreplanoppdatering som tilpasser kurset til
**Microsoft Foundry 2026-** plattformen. Se `MIGRATION-GUIDE.md` for detaljer om migreringen på kodenivå.

### Lagt til
- **Leksjon 5 – Vertsbaserte agenter i produksjon** (`lesson-5-hosted-agents-production/`): vertsbaserte agenter kontra
  kapabilitetsverter, bruk av egen Cosmos DB- / lagring / AI Search, minne og trådlagring,
  godkjenningsarbeidsflyter for vertsbasert MCP og en sjekkliste for styring.
- **Leksjon 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definer verktøy én gang og styr dem
  sentralt, samt et kjørbart eksempel på bruk (`toolbox_agent.py`) som kobler til en verktøykasse via ett
  MCP-endepunkt.
- **Leksjon 7 – Fleragentløsninger og A2A** (`lesson-7-multi-agent-a2a/`): gjør en agent tilgjengelig via den åpne
  Agent-to-Agent- (A2A-) protokollen (`a2a_server.py`) og bruk en ekstern agent som en motpart
  (`a2a_client.py`). Validert fra start til slutt i et aktivt miljø.
- **Agent for oppgaveanbefalinger** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementerer scenario 2 i leksjon 1 ved å bruke den eksterne GitHub MCP-serveren som et verktøy.
- **Oppsettskript for vektorlagre** (`setup_vector_store.py`): oppretter og fyller vektorlaget
  som agentsystemet for medarbeidersøk er avhengig av (tidligere omtalt, men manglet).
- **CI-smoke-test + statisk kontroll** (`.github/workflows/smoke-test-hosted-agent.yml`): en `static` jobb kjører
  `py_compile` og markdown-link-check ved hver PR/push; en `smoke` jobb kjører AI Smoke Test
  handlingen mot en utrullet vertsbasert agent (OIDC, `workflow_dispatch`).
- **Forutsetninger og veiledning for oppsett** lagt til i hver leksjon og i rot-README-filen
  (Python 3.12+, `az login`, veiledning om modeller, kostnader og opprydding).
- **Nytt hoveddokument**: `MIGRATION-GUIDE.md`.

### Endret
- **Omprofilering**: *Azure AI Foundry* → **Microsoft Foundry** gjennom hele kurset.
- **SDK-migrering** til det nåværende Microsoft Agent Framework-grensesnittet – eksemplene bruker nå
  `agent-framework` `1.2.0` med `FoundryChatClient` og **Responses API**, som erstatter
  tidligere `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstre.
- **Fastlåste avhengigheter**: `requirements.txt` låser nå fast `agent-framework`, `agent-framework-foundry`
  og relaterte pakker i stedet for å installere forhåndsversjoner uten fastlåste versjoner, slik at eksemplene kan gjenskapes.
- **Miljøvariabler** samordnet på tvers av `deploy.py`, `agent.yaml`, `main.py` og
  `.env.example` filene.
- README-arkitekturdiagrammene og agentens/scenariokatalog er skrevet om for å samsvare med den leverte koden.

### Rettet
- Rettet den ugyldige lenken til leksjon 4 i rot-README-filen (`lesson-4-agentdeployment`).
- Skrev README-filen for leksjon 3, som tidligere var tom (evalueringer + observerbarhet).
- Erstattet det utdaterte `asyncio.get_event_loop().run_until_complete` mønsteret i
  agenten for læringsanbefalinger.

### Avviklet / Fjernet
- Fjernet all bruk av de utgåtte **GPT-4o / GPT-4.1** modellene. Chat- og evalueringseksemplene bruker nå
  **gpt-5.1**; kodeeksemplene bruker **gpt-5-codex**.
- Dokumentert at **GitHub Models** avvikles (30. juli 2026); kurset tilbyr alle modellene
  via Microsoft Foundry og er ikke avhengig av GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->