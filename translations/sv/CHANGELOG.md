# Ändringslogg

Alla anmärkningsvärda ändringar i **Building AI Agents from Zero to Production** dokumenteras här.

Formatet baseras på [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Den här kursen är en levande läroplan snarare än ett versionshanterat programvarupaket, så posterna grupperas
efter datumet då en uppsättning ändringar infördes, snarare än efter ett semantiskt versionsnummer.

## 10 december 2026

- Tillagt [Lektion 8: Värdbaserade agenter i ditt eget AKS-kluster](./lesson-8-hosted-agents-on-aks/README.md)
  för **förhandsversionen av** alternativet att använda ett eget AKS-kluster. Det behandlar när du bör välja det, den gemensamma drifts-
  modellen och identiteter, begränsningarna i förhandsversionen (däribland att distribution av källkod inte stöds, så en
  containeravbildning krävs), nätverk och behörigheter samt en genomgång av hur du distribuerar, anropar och övervakar. Det
  innehåller en exempelagent baserad på en container med en `azure.yaml` som använder
  `agentHosting`, och ett offlineverktyg `aks_preflight.py` som kontrollerar ett AKS-kluster mot de
  dokumenterade kraven. En ny `aks-hosted-agents` färdighet och offline-tester ingår. Exempelagenten och dess containeravbildning
  kördes mot en aktiv `gpt-5.1` distribution utanför AKS.
  Klusterprovisionering, distribution till AKS och övervakning följer Microsoft Learn och det officiella
  exemplet och har inte körts från början till slut, eftersom de kräver en prenumeration med förhandsåtkomst och
  debiterbara Kata-noder.
- Tillagt en [övning med en sparad promptagent och en Microsoft Copilot-harness](./lesson-2-agent-development/saved-agents/README.md).
  Deltagare kan jämföra en versionshanterad promptdefinition, en harness i förhandsversion med en arbetsyta för filer per konversation
  och den befintliga värdbaserade Python-körmiljön. Harness-exemplet tillåter läsning och/skrivning
  av filer utan att aktivera skalkommandon, webbhämtning eller underagenter.
- De körbara exemplen har uppdaterats med kompatibla SDK-komponenter med fasta versioner. Registrering av DevUI,
  indexering i vektorlager, utvärderingsindata, värdbaserad distribution, uppspelning av ChatKit-konversationer,
  autentiserad Toolbox-identifiering och hantering av A2A-förfrågningar/och svar har korrigerats.
- Utökad [kursens CI](./README.md#validate-the-samples) från bytekompilering och länkar till ändrade dokument
  till tester av körningskontrakt, kontroller av frontend, containerbyggen som startar de värdbaserade agenterna i lektion 4
  och lektion 8 för AKS, kontroller av azd-definitioner och all Markdown som underhålls.
  Pull-begäranden och veckokörningar kräver inga Azure-autentiseringsuppgifter. Ett separat manuellt röktest kan
  riktas mot en befintlig värdbaserad distribution, en standardpromptdistribution eller en hanterad harnessdistribution. GitHub Actions-
  arbetsflöden kontrolleras med actionlint, inklusive distributions- och utvärderingsmallarna i lektion 13.
  Den första körningen på GitHub-hostad infrastruktur avslöjade två fel som inte upptäcktes lokalt: lychee 0.24 packade om
  sitt arkiv, så länkkontrollen byttes till `lychee-action` 2.9.0, och containerkontrollerna
  försöker nu igen vid alla anslutningsfel, eftersom Docker på Linux återställer en anslutning till en publicerad port
  tills servern i containern lyssnar.
- Dependabot har utökats från GitHub Actions till de sju uppsättningarna med fastlåsta Python-krav, ChatKit-
  frontend och containerbasavbildningarna. Uppdateringar grupperas i veckovisa pull-begäranden efter en
  sjudagars väntetid, så kursens valideringsarbetsflöde testar dem innan de sammanfogas.
- Den validerade verktygskedjan har uppdaterats till **azd 1.40.2** och tillägget **Foundry agents extension 1.3.1**
  (tidigare än `1.0.0-beta.22`). Pull-begäranden testar dessa fastlåsta versioner. Veckokörningen testar också
  den senaste azd-versionen och `azd ext install microsoft.foundry`, som är installationsvägen lektionerna
  lär ut, så en ny uppströmsversion upptäcks där innan den når deltagarna. Paketet
  `microsoft.foundry` innehåller inte Beta evaluations-tillägget
  (`azure.ai.evaluations`, som används av `azd ai eval`) eller Beta dataset-tillägget
  (`azure.ai.dataset`, som används av `azd ai dataset`); lektioner som behöver dem installerar dem uttryckligen.
  En ren installationskörning visade att datamängdskommandona i rensningen i lektion 9 inte klarade
  dokumentationskontrollen förrän det tillägget hade fastlåsts.
- Tillagda offline-tester av arkivets kontrakt (`tests/test_repository_contracts.py`). När CI-
  kontrollen kördes mot ett avsiktligt felaktigt manifest visade det sig att `azd ai agent doctor --local-only` inte
  verifierar att det finns en startpunkt för koddistribution, så testerna kontrollerar projektmappen, startpunkten, Dockerfile och dokumenterade variabler i varje azd-definition. De misslyckas också om en testsvit inte är
  kopplad till CI och söker igenom källkod efter utgångna modeller, äldre klienter och aktiva identifierare eller hemligheter.
  Varje regel bekräftades misslyckas vid en inlagd överträdelse utan att det matchade värdet skrevs ut.
  Varje regel bekräftades misslyckas vid en inlagd överträdelse utan att det matchade värdet skrevs ut.
- Tillagd en dokumentationskontroll, `.github/scripts/check_azd_docs.py`, som löser upp `azd` kommandon i
  Markdown-exempel och GitHub Actions- `run:` block utifrån den installerade CLI:ns `--help`, och misslyckas
  vid okända underkommandon eller flaggor. Den körs i CI mot tilläggsversionerna som är fastlåsta i
  `.github/azd-extensions.txt`, och varje vecka mot den senaste versionen, så att en omdöpt flagga upptäcks
  innan en deltagare stöter på den. Den sista lokala körningen, i en ren azd-konfiguration med endast de
  fastlåsta tilläggen, kontrollerade 337 kommandon (med 64 unika) utan inaktuella kommandon. Ett tidigare testdokument
  med sex inlagda fel fick alla sex rapporterade.
- Modellernas livscykel har dokumenterats och ett veckovis skydd har lagts till. Microsoft Learn anger att `gpt-5-codex` går ut
  den 17 mars 2027 och att `gpt-5.1` går ut den 13 juli 2027, så rot-README-filen och `AGENTS.md` anger nu detta och
  förklarar hur man byter till en nyare modell. `.github/scripts/check_model_lifecycle.py` läser Learns
  schema för utfasning, hittar alla modeller som nämns i källorna och varnar 180 dagar före utfasning samt
  misslyckas 60 dagar före. Den körs enligt det veckovisa schemat, inte vid pull-begäranden. Kursens modeller
  är oförändrade och kräver fortfarande ett beslut före dessa datum.
- Lektionerna 1–7 kördes mot ett aktivt Microsoft Foundry-projekt (`gpt-5.1`) och upptäckta problem åtgärdades.
  Klienten i lektion 7 läser nu A2A-agentkortet innan den anropar servern, och servern upprepar inte längre
  det slutliga svaret. Det första aktiva röktestet av den värdbaserade agenten i lektion 4 besvarade en
  fråga utanför ämnet, så instruktionerna om agentens avgränsning har skärpts och hela röktestsviten klaras nu. Ett
  exempel i lektion 2 som kräver en personlig GitHub-token kördes inte, och stegen i lektion 5 för att använda egen
  lagring och en kapabilitetsvärd kördes inte i en aktiv miljö.
- Tillagt [Lektion 9: Agentoptimering](./lesson-9-agent-optimizer/README.md) (i förhandsversion), med en
  utvärderingsdriven optimerings- och kandidatgranskningsloop. Den bästa kandidaten i den aktiva körningen förbättrade det uppmätta
  resultatet men överanpassades till den lilla datamängden, så lektionen kräver en utvärdering på undanhållna data före användning.
- Tillagt [Lektion 10: Rutiner](./lesson-10-routines/README.md) (i förhandsversion), med schemalagda och
  händelseutlösta agentkörningar, körningshistorik, livscykelhantering och rensning. Engångsrutiner och cron-rutiner med fem minuters intervall
  testades i en aktiv miljö; händelseutlösta flöden är dokumenterade men inte verifierade.
- Tillagt [Lektion 11: Röstagenter](./lesson-11-voice-agents/README.md), som behandlar den allmänt tillgängliga hanterade röst-
  vägen och gränserna för förhandsversionen kring realtid, telefoni och relaterade funktioner. Klienter för inskriven text och WAV
  testades i en aktiv miljö; en ren `azd deploy` installation och mikrofonindata är fortfarande overifierade.
- Tillagt [Lektion 12: Produktionsövervakning](./lesson-12-production-monitoring/README.md), som behandlar
  Application Insights-spårningar, KQL och kontinuerlig utvärdering. De slutliga filtrerade frågorna för körningar, volym och
  fel kördes om i en aktiv miljö och räknar agentens serverbaserade spann en gång.
- Tillagt [Lektion 13: CI//CD för agenter](./lesson-13-agent-cicd/README.md), med GitHub Actions-mallar
  för offlinekontroller vid pull-begäranden, röktester i staging, utvärderingsgrindar, befordran och återställning.
  Kommandona spelades upp mot ett tillfälligt projekt; varken en GitHub-hostad körning eller
  `azd pipeline config` kördes.
- Tillagt [Lektion 14: Minne och färdigheter](./lesson-14-memory-and-skills/README.md) (i förhandsversion), som behandlar
  minne mellan konversationer, användarisolering, minnesradering och versionshanterade, återanvändbara färdigheter. SDK-arbetsflödena
  testades i en aktiv miljö; `azd ai skill` CLI-åtgärderna är fortfarande overifierade.

## 2 december 2026

### Tillagt
- **Val av agenttyp** i lektion 1: Foundry-promptagenter, röstbaserade promptagenter och värdbaserade agenter;
  direkta anrop till Responses API; deklarativa Microsoft 365 Copilot-agenter och agenter med anpassad motor; samt
  Microsoft Copilot-harness som ett val av körmiljö, inte som ytterligare en agenttyp.
- Korta kopplingar i lektionerna 4–7 som förklarar varför Developer Onboarding Agent använder en värdbaserad
  agent, hur verktygslådor kan användas med olika agenttyper och hur inbyggda underagenter skiljer sig från nätverksanslutna A2A-motparter.
- En produktionsjämförelse, en punkt på checklistan för styrning av körmiljöer och en övning i scenarioklassificering
  i lektion 5, samt aktuella källänkar i varje lektion.

### Ändrat
- Uppdateringen har validerats mot Microsofts dokumentation den **2 december 2026**. Microsofts
  Copilot-harness i Foundry är fortfarande i **(förhandsversion)**, med val endast vid skapandet, utan stöd för
  egna modeller och utan rekommendation för produktion.
- Uppgraderingen i Copilot Studio har skilts från **(förhandsversionen)**, som skapar en ny harness-agent från en
  standardagent, till skillnad från Foundrys val av körmiljö som endast görs vid skapandet.
- Äldre vägledning har korrigerats: **Azure AI User → Foundry User**, kostnadsfri/alltid aktiv spårning →
  uttryckligen konfigurerad telemetri med möjliga avgifter, migrering pågår → det redan
  migrerade exemplet, och påståenden om Code Interpreter → det publicerade kodexemplet som endast använder modellen.
- Privat nätverk har skilts från det grundläggande valet av/standardlagring: BYO virtuella nätverk
  stöder båda. Skillnaden mellan Hosted Agent och Capability Host har bevarats.
- Tidigare utdrag ur Toolbox SDK har markerats som historiska eller illustrativa, och aktuella riktlinjer för hantering har länkats
  utan att ändra kodexempel eller fastlåsta beroenden. Det har förtydligats att migreringsguiden
  återger SDK-signaturerna från juli, inte de aktuella beroendeversionerna.
- Framtidsplatshållaren om värdalternativ i rot-README-filen har ersatts med en översikt över agenttyper, och
  vägledningen om att GitHub Models skulle upphöra har ändrats till dåtid.
- Flyttade ChatKit- och A2A-resurslänkar har reparerats, Learn-dokumentationen för MCP har länkats i stället för dess
  programmeringsgränssnitt, och en post om en icke-existerande implementeringsplan har tagits bort från lektion 4.

### Utfasat / Borttaget
- **Foundry-deklarativa arbetsflöden (i förhandsversion) upphörde den 1 december 2026.** Använd kodbaserad
  orkestrering med Microsoft Agent Framework i en värdbaserad agent. Detta innebär inte att Agent
  Framework-arbetsflöden upphör. Se [vägledningen för tjänstemigrering](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` är fortfarande en SDK-referens från juli 2026, inte en guide till ändringar av tjänsten.

## 13 juli 2026

### Tillagt
- **Hygien i arkivet inför offentlig delning** — härdning av `.gitignore` med särskilda avsnitt för
  Python / anteckningsböcker / hemligheter / och operativsystem (samt varianter av env-filer, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)samtidigt som alla `*.env.example`
  fortfarande versionshanteras. Tillagt den här `CHANGELOG.md`, en `AGENTS.md` bidragsgivar-/agentguide och kursens färdighets-
  filer.

### Ändrat
- Förberett arkivet för offentlig delning: personliga identifierare och identifierare för aktiva miljöer har rensats bort
  ((kontonamn, projekt, resursgrupper och identiteter)) från publicerad dokumentation, och den interna
  moderniserings-/gap-analysrapporten har flyttats ut ur arkivet (medan dess sammanfattning för deltagare finns i den här
  ändringsloggen).

## [2026 Foundry modernisation]

En fullständig teknisk uppdatering, terminologiuppdatering och läroplansuppdatering som anpassar kursen till
**Microsoft Foundry 2026-** plattformen. Se `MIGRATION-GUIDE.md` för information om migreringen på kodnivå.

### Tillagt
- **Lektion 5 – Värdbaserade agenter i produktion** (`lesson-5-hosted-agents-production/`): värdbaserade agenter jämfört med
  Capability Hosts, egen Cosmos DB / Storage, / AI Search, minne och beständighet för trådar,
  godkännandeflöden för Hosted MCP och en checklista för styrning.
- **Lektion 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): definiera verktyg en gång och styr dem
  centralt, samt ett körbart exempel på användning (`toolbox_agent.py`) som ansluter till en verktygslåda via en
  enda MCP-slutpunkt.
- **Lektion 7 – Fleragentsystem och A2A** (`lesson-7-multi-agent-a2a/`): exponera en agent via det öppna
  Agent-to-Agent- (protokollet) A2A (`a2a_server.py`) och använd en fjärragent som en motpart
  (`a2a_client.py`). Validerat aktivt från början till slut.
- **Agent för uppgiftsrekommendationer** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementerar scenario 2 i lektion 1 med GitHub-fjärrservern för MCP som verktyg.
- **Skript för konfiguration av vektorlager** (`setup_vector_store.py`): skapar och fyller vektorlagret
  som medarbetarsökningsagenten är beroende av (men som tidigare endast hänvisades till och saknades.).
- **CI-smoketest + statisk kontroll** (`.github/workflows/smoke-test-hosted-agent.yml`): ett `static` jobb kör
  `py_compile` och markdown-link-check vid varje PR/push; ett `smoke` jobb kör AI Smoke Test
  åtgärden mot en driftsatt värdagent (OIDC, `workflow_dispatch`).
- **Förutsättningar och installationsvägledning** lades till i varje lektion och i rotens README
  (Python 3.12+, `az login`, modellvägledning, kostnader och rensning).
- **Nytt flaggskeppsdokument**: `MIGRATION-GUIDE.md`.

### Ändrat
- **Omprofilering**: *Azure AI Foundry* → **Microsoft Foundry** genom hela kursen.
- **SDK-migrering** till det aktuella Microsoft Agent Framework-gränssnittet — exemplen använder nu
  `agent-framework` `1.2.0` med `FoundryChatClient` och **Responses API**, som ersätter
  tidigare `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mönster.
- **Låsta beroenden**: `requirements.txt` låser nu `agent-framework`, `agent-framework-foundry`
  och relaterade paket i stället för att installera förhandsversioner utan versionslås, vilket gör exemplen reproducerbara.
- **Miljövariabler** anpassades mellan `deploy.py`, `agent.yaml`, `main.py` och
  `.env.example` filerna.
- README-arkitekturdiagrammen och agentens/scenariokatalog skrevs om så att de stämmer överens med den levererade koden.

### Åtgärdat
- Den trasiga länken i rotens README till lektion 4 korrigerades (`lesson-4-agentdeployment`).
- Den tidigare tomma README-filen för lektion 3 skrevs (utvärderingar + observerbarhet).
- Ersatte det föråldrade `asyncio.get_event_loop().run_until_complete` mönstret i
  agenten för inlärningsrekommendationer.

### Föråldrat / Borttaget
- All användning av de utfasade **GPT-4o / GPT-4.1** modellerna togs bort. Chatt- och utvärderingsexemplen använder nu
  **gpt-5.1**; kodningsexemplen använder **gpt-5-codex**.
- Dokumenterade att **GitHub Models** kommer att avvecklas (30 juli 2026); kursen använder alla modeller
  via Microsoft Foundry och är inte beroende av GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->