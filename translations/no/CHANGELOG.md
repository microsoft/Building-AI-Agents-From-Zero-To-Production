# Endringslogg

Alle bemerkelsesverdige endringer i **Building AI Agents from Zero to Production** dokumenteres her.

Formatet er basert på [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dette kurset er en levende læreplan, ikke en programvarepakke med versjonsnumre, så oppføringene grupperes
etter datoen endringene ble tatt i bruk, i stedet for etter et semantisk versjonsnummer.

## 11. desember 2026

- Oppdaterte det offentlige basisavbildet for dev-containeren til
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, samtidig som kursets
  Python 3.12-kjøretid og den eksplisitte hovedversjonslåsen for avbildet ble beholdt.
- La til CI-dekning som bygger hele dev-containeren, kjører oppsettskommandoen,
  kontrollerer avhengighetene og kjører rotens testpakke som den ikke-privilegerte `vscode` brukeren.
  En frakoblet kontrakttest hindrer at oppdateringer av avbildet endrer Python i stillhet
  uten at CI-matrisen for kurset oppdateres.

## 10. desember 2026

- La til [Leksjon 8: Vertede agenter i din egen AKS-klynge](./lesson-8-hosted-agents-on-aks/README.md)
  for **forhåndsversjonen av** alternativet der du bruker din egen AKS. Den dekker når du bør velge det, den delte drifts
  modellen og identitetene, begrensningene i forhåndsversjonen (inkludert at kildekode ikke kan distribueres, så et
  containeravbildning er nødvendig), nettverk og tillatelser, samt en gjennomgang av distribusjon, kjøring og overvåking
  . Den inneholder en eksempelagent basert på en container med en `azure.yaml` som bruker
  `agentHosting`, og et frakoblet `aks_preflight.py` verktøy som kontrollerer en AKS-klynge opp mot de
  dokumenterte kravene. En ny `aks-hosted-agents` ferdighet og frakoblede tester er inkludert. Eksempelagenten og
  containeravbildningen ble kjørt mot en aktiv `gpt-5.1` distribusjon utenfor AKS.
  Klyngeklargjøring, distribusjon til AKS og overvåking følger Microsoft Learn og det offisielle
  eksempelet, og er ikke kjørt fra start til slutt fordi det krever et abonnement med tilgang til forhåndsversjonen og
  fakturerbare Kata-noder.
- La til et laboratorium for [agenter med lagrede ledetekster og Microsoft Copilot-harness](./lesson-2-agent-development/saved-agents/README.md).
  Deltakerne kan sammenligne en versjonert ledetekstdefinisjon, et harness i forhåndsversjon med et
  filområde per samtale og den eksisterende vertede Python-kjøretiden. Harness-eksempelet gir mulighet til å lese/og skrive
  filer uten å aktivere skallkommandoer, netthenting eller underagenter.
- Oppdaterte kjørbare eksempler til kompatible SDK-komponenter med låste versjoner. Rettet registrering i DevUI,
  indeksering av vektorlagre, evalueringsinndata, vertet distribusjon, avspilling av ChatKit-samtaler,
  autentisert Toolbox-oppdagelse og håndtering av A2A-forespørsler/og -svar.
- Utvidet [CI for kurset](./README.md#validate-the-samples) fra bytekompilering og lenker i endrede dokumenter
  til kjøretidskontrakttester, kontroller av frontend, containerbygg som starter den vertede agenten i leksjon 4
  og AKS-agentene i leksjon 8, kontroller av azd-definisjoner og all vedlikeholdt Markdown.
  Pull-forespørsler og ukentlige kjøringer trenger ikke Azure-legitimasjon. En separat manuell røyketest kan
  rettes mot en eksisterende distribusjon av en vertet agent, standard ledetekst eller administrert harness. GitHub Actions
  arbeidsflyter kontrolleres med actionlint, inkludert malene for distribusjon og evaluering i leksjon 13.
  Den første kjøringen på GitHub-hostet infrastruktur avdekket to feil som lokale kjøringer ikke fant: lychee 0.24 pakket om
  arkivet sitt, så lenkekontrollen ble flyttet til `lychee-action` 2.9.0, og containerkontrollene
  prøver nå på nytt ved alle tilkoblingsfeil, fordi Docker på Linux tilbakestiller en tilkobling til en publisert port
  inntil serveren inne i containeren lytter.
- Utvidet Dependabot fra GitHub Actions til de sju Python-kravsettene med låste versjoner, ChatKit
  frontend og basisavbildningene for containere. Oppdateringer grupperes i ukentlige pull-forespørsler, etter en
  nedkjølingsperiode på sju dager, slik at arbeidsflyten for kursvalidering tester dem før de flettes inn.
- Flyttet den validerte verktøykjeden til **azd 1.40.2** og utvidelsen **Foundry agents extension 1.3.1**
  (som tidligere var `1.0.0-beta.22`). Pull-forespørsler tester disse låste versjonene. Den ukentlige kjøringen tester også
  den nyeste azd-versjonen og `azd ext install microsoft.foundry`, som er installasjonsmåten leksjonene
  lærer bort, slik at en ny oppstrømsversjon oppdages der før den når deltakerne. Pakken
  `microsoft.foundry` inneholder ikke Beta-utvidelsen for evalueringer
  (`azure.ai.evaluations`, som brukes av `azd ai eval`) eller Beta-utvidelsen for datasett
  (`azure.ai.dataset`, som brukes av `azd ai dataset`); leksjoner som trenger dem, installerer dem uttrykkelig.
  En kjøring med ren installasjon viste at oppryddingskommandoene for datasett i leksjon 9 ikke besto
  dokumentasjonskontrollen før utvidelsen ble låst til en bestemt versjon.
- La til frakoblede kontrakttester for repositoriet (`tests/test_repository_contracts.py`). Kjøring av CI
  kontrollen mot et manifest med vilje ødelagt viste at `azd ai agent doctor --local-only` ikke
  kontrollerer at det finnes et kodebasert distribusjonsinngangspunkt, så testene kontrollerer prosjekt
  mappen, inngangspunktet, Dockerfile-filen og de dokumenterte variablene i hver azd-definisjon. De feiler også hvis en testpakke ikke er
  koblet til CI, og skanner kilder etter utgåtte modeller, eldre klienter og aktive identifikatorer eller hemmeligheter.
  Det ble bekreftet at hver regel feiler ved et innlagt regelbrudd uten å skrive ut den samsvarende verdien.
- La til en dokumentasjonskontroll, `.github/scripts/check_azd_docs.py`, som løser opp `azd` kommandoer i
  Markdown-eksempler og GitHub Actions `run:` blokker mot den installerte CLI-ens `--help`, og feiler
  ved ukjente underkommandoer eller flagg. Den kjøres i CI mot utvidelsesversjonene som er låst i
  `.github/azd-extensions.txt`, og ukentlig mot den nyeste utgivelsen, slik at et omdøpt flagg fanges opp
  før en deltaker støter på det. Den siste lokale kjøringen, i en ren azd-konfigurasjon som bare inneholdt de
  låste utvidelsene, kontrollerte 337 kommandoer (fordelt på 64 ulike) uten foreldede kommandoer. En tidligere testkjøring
  med seks innlagte feil rapporterte alle seks.
- Dokumenterte modellens livssyklus og la til en ukentlig kontroll. Microsoft Learn oppgir at `gpt-5-codex` skal pensjoneres
  17. mars 2027 og `gpt-5.1` 13. juli 2027, så rotens README og `AGENTS.md` sier nå dette og
  forklarer hvordan man går over til en nyere modell. `.github/scripts/check_model_lifecycle.py` leser Learn sin
  pensjoneringsplan, finner alle modellene som er nevnt i kildene og varsler 180 dager før pensjonering, og
  feiler 60 dager før. Den kjøres etter den ukentlige planen, ikke på pull-forespørsler. Modellene i kurset
  er ikke endret og krever fortsatt en beslutning før disse datoene.
- Kjørte leksjon 1–7 mot et aktivt Microsoft Foundry-prosjekt (`gpt-5.1`) og rettet det som ble avdekket.
  Klienten i leksjon 7 leser nå A2A Agent Card før den kaller serveren, og serveren gjentar ikke lenger
  det endelige svaret. Den første aktive røyktesten av den vertede agenten i leksjon 4 besvarte en
  forespørsel utenfor temaet, så instruksjonene om omfang er strengere, og hele røyktestsettet består nå. Ett
  eksempel i leksjon 2 som krever et personlig GitHub-token, ble ikke kjørt, og trinnene for egen
  lagring og en kapabilitetsvert i leksjon 5 ble ikke kjørt mot et aktivt miljø.
- La til [Leksjon 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (i forhåndsversjon), med en
  evalueringsdrevet optimaliserings- og kandidatgjennomgangssløyfe. Vinneren i den aktive testen forbedret den målte
  poengsummen, men ble overtilpasset det lille datasettet, så leksjonen krever en evaluering mot et separat datasett før bruk.
- La til [Leksjon 10: Rutiner](./lesson-10-routines/README.md) (i forhåndsversjon), med planlagte og
  hendelsesutløste agentkjøringer, kjøringshistorikk, livssyklushåndtering og opprydding. Engangsrutiner og femminutters
  cron-rutiner ble testet mot et aktivt miljø; hendelsesutløste forløp er dokumentert, men ikke verifisert.
- La til [Leksjon 11: Taleagenter](./lesson-11-voice-agents/README.md), som dekker den allment tilgjengelige administrerte taleløsningen
  og grensene for forhåndsversjonen rundt sanntidsfunksjoner, telefoni og relaterte funksjoner. Klienter for skrevet tekst og WAV
  ble testet mot et aktivt miljø; en ren `azd deploy` og mikrofoninndata er fortsatt ikke verifisert.
- La til [Leksjon 12: Produksjonsovervåking](./lesson-12-production-monitoring/README.md), som dekker
  Application Insights-spor, KQL og kontinuerlig evaluering. De endelige filtrerte spørringene for kjøringer, volum og
  feil ble kjørt på nytt mot et aktivt miljø og teller agentsprang på serversiden én gang.
- La til [Leksjon 13: CI/CD for agenter](./lesson-13-agent-cicd/README.md), med GitHub Actions-maler
  for frakoblede kontroller av pull-forespørsler, røyktester i staging, evalueringsporter, forfremming og tilbakerulling.
  Kommandoene ble kjørt på nytt mot et midlertidig prosjekt; verken en kjøring på GitHub-hostet infrastruktur eller
  `azd pipeline config` ble kjørt.
- La til [Leksjon 14: Minne og ferdigheter](./lesson-14-memory-and-skills/README.md) (i forhåndsversjon), som dekker
  minne på tvers av samtaler, isolering av brukere, sletting av minner og versjonerte, gjenbrukbare ferdigheter. Arbeidsflytene i
  SDK-et ble testet mot et aktivt miljø; `azd ai skill` CLI-operasjoner er fortsatt ikke verifisert.

## 2. desember 2026

### La til
- **Valg av agenttype** i leksjon 1: Foundry-ledetekst, talebasert ledetekst og vertede agenter;
  direkte kall til Responses API; deklarative Microsoft 365 Copilot-agenter og agenter med egendefinert motor; og
  Microsoft Copilot-harness som et valg av kjøretid, ikke en egen agenttype.
- Korte koblinger i leksjon 4–7 som forklarer hvorfor Developer Onboarding Agent bruker en vertet
  agent, hvordan verktøykasser kan brukes på tvers av agenttyper, og hvordan innebygde underagenter skiller seg fra nettverkstilkoblede A2A-motparter.
- En produksjonssammenligning, et sjekkpunkt for styring av kjøretid og en øvelse i scenarioklassifisering
  i leksjon 5, samt oppdaterte kildelenker i hver leksjon.

### Endret
- Validerte oppdateringen mot Microsoft-dokumentasjonen fra **2. desember 2026**. Microsoft
  Copilot-harness i Foundry er fortsatt i **(forhåndsversjon)**, med valg kun ved opprettelse, uten støtte for
  egen modell og uten anbefaling for produksjonsbruk.
- Skilte oppgraderingen i Copilot Studio **(i forhåndsversjon)**, som oppretter en ny harness-agent fra en
  standardagent, fra valget av kjøretid i Foundry, som bare gjelder ved opprettelse.
- Rettet eldre veiledning: **Azure AI User → Foundry User**, gratis/alltid aktiv sporing →
  telemetri som må konfigureres eksplisitt og kan medføre kostnader, migrering pågår → det allerede
  migrerte eksempelet, og påstander om Code Interpreter → det leverte kodeeksempelet som bare bruker modellen.
- Skilte privat nettverk fra det grunnleggende/standardvalget for lagring: BYO virtuelt nettverk
  støtter begge deler. Beholdt skillet mellom Hosted Agent og Capability Host.
- Merket eldre Toolbox SDK-utdrag som historiske eller illustrerende og lenket til gjeldende administrasjons
  veiledning uten å endre kodeeksempler eller låste avhengigheter. Presiserte at migreringsveiledningen
  dokumenterer SDK-signaturene fra juli, ikke gjeldende avhengighetsversjoner.
- Erstattet plassholderen om fremtidige vertsalternativer i rotens README med en oversikt over agenttyper og
  endret veiledningen om pensjonering av GitHub Models til fortid.
- Reparerte lenker til flyttede ChatKit- og A2A-ressurser, lenket til Learn MCP-dokumentasjonen i stedet for dens
  programmerbare endepunkt, og fjernet en oppføring om en implementeringsplan som ikke finnes, fra leksjon 4.

### Avviklet / Fjernet
- **Foundry-deklarative arbeidsflyter (i forhåndsversjon) ble pensjonert 1. desember 2026.** Bruk kodebasert
  orkestrering med Microsoft Agent Framework i en vertet agent. Dette innebærer ikke at Agent
  Framework-arbeidsflyter avvikles. Se [veiledningen for tjenestemigrering](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` er fortsatt en SDK-referanse fra juli 2026, ikke en veiledning om tjenesteendringer.

## 13. juli 2026

### La til
- **Rydding i repositoriet for offentlig deling** — herdet `.gitignore` med egne avsnitt for
  Python / notatbøker / hemmeligheter / og operativsystem (varianter av env-filer, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), samtidig som alle `*.env.example`
  sporingsfiler ble beholdt. La til denne `CHANGELOG.md`, en `AGENTS.md` bidragsyter/agentveiledning og ferdighetsfil for kurset
  .

### Endret
- Klargjorde repositoriet for offentlig deling: fjernet personlige identifikatorer og identifikatorer for aktive miljøer
  (som kontonavn, prosjektnavn, ressursgruppenavn og identitetsnavn) fra publiserte dokumenter, og flyttet den interne
  moderniserings/rapporten om mangelanalyse ut av repositoriet (slik at sammendraget for kursdeltakere finnes i denne
  endringsloggen).

## [2026 Foundry modernisation]

En fullstendig teknisk oppdatering, begrepsoppdatering og læreplanoppdatering som tilpasser kurset til
**Microsoft Foundry 2026** plattformen. Se `MIGRATION-GUIDE.md` for detaljer om migreringen på kodenivå.

### La til
- **Leksjon 5 – Vertede agenter i produksjon** (`lesson-5-hosted-agents-production/`): Vertede agenter kontra
  Capability Hosts, egen Cosmos DB / Storage / AI Search, minne og vedvarende tråder,
  arbeidsflyter for godkjenning av Hosted MCP og en sjekkliste for styring.
- **Leksjon 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definer verktøy én gang og styr dem
  sentralt, i tillegg til et kjørbart eksempel på bruk (`toolbox_agent.py`) som kobler seg til en verktøykasse via ett
  MCP-endepunkt.
- **Leksjon 7 – Multi-Agent og A2A** (`lesson-7-multi-agent-a2a/`): eksponer en agent via den åpne
  Agent-to-Agent- (A2A-) protokollen (`a2a_server.py`) og bruk en ekstern agent som en motpart
  (`a2a_client.py`). Validert fra start til slutt mot et aktivt miljø.
- **Agent for oppgaveanbefaling** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementerer scenario 2 i leksjon 1 ved hjelp av GitHubs eksterne MCP-server som verktøy.
- **Oppsettskript for vektorlager** (`setup_vector_store.py`): oppretter og fyller vektorlageret
  som agenten for ansattsøk er avhengig av (som tidligere var referert til, men manglet).
- **CI-røyktest + statisk kontroll** (`.github/workflows/smoke-test-hosted-agent.yml`): en `static` jobb kjører
  `py_compile` og markdown-link-check ved hver PR/push; en `smoke` jobb kjører handlingen AI Smoke Test
  mot en distribuert, vertsbasert agent (OIDC, `workflow_dispatch`).
- **Forutsetninger og oppsettsveiledning** lagt til i hver leksjon og i rotens README
  (Python 3.12+, `az login`, veiledning om modeller, kostnader og opprydding).
- **Ny hoveddokumentasjon**: `MIGRATION-GUIDE.md`.

### Endret
- **Nytt navn**: *Azure AI Foundry* → **Microsoft Foundry** gjennom hele kurset.
- **SDK-migrering** til det gjeldende Microsoft Agent Framework-grensesnittet — eksemplene bruker nå
  `agent-framework` `1.2.0` med `FoundryChatClient` og **Responses API**, som erstatter
  tidligere `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mønstre.
- **Festede avhengigheter**: `requirements.txt` fester nå versjonene av `agent-framework`, `agent-framework-foundry`
  og relaterte pakker i stedet for å installere forhåndsutgaver uten fastsatt versjon, slik at eksemplene kan gjenskapes.
- **Miljøvariabler** samordnet på tvers av `deploy.py`, `agent.yaml`, `main.py` og
  `.env.example` filene.
- README-arkitekturdiagrammene og agentens/scenariokatalog er skrevet om for å samsvare med den leverte koden.

### Rettet
- Rettet den ødelagte lenken i rotens README til leksjon 4 (`lesson-4-agentdeployment`).
- Skrev README-en for leksjon 3, som tidligere var tom (evalueringer + observabilitet).
- Erstattet det utdaterte `asyncio.get_event_loop().run_until_complete` mønsteret i
  agenten for læringsanbefalinger.

### Utdatert / Fjernet
- Fjernet all bruk av de utgåtte **GPT-4o / GPT-4.1** modellene. Eksemplene for chat og evaluering bruker nå
  **gpt-5.1**; kodeeksemplene bruker **gpt-5-codex**.
- Dokumenterte at **GitHub Models** avvikles (30. juli 2026); kurset tilbyr alle modeller
  via Microsoft Foundry og er ikke avhengig av GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->