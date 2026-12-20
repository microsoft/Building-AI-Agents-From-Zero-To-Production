# Ändringslogg

Alla anmärkningsvärda ändringar i **Building AI Agents from Zero to Production** dokumenteras här.

Formatet bygger på [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Den här kursen är en levande läroplan snarare än ett versionshanterat programvarupaket, så poster grupperas
efter datumet då en uppsättning ändringar infördes, snarare än efter ett semantiskt versionsnummer.

## 11 december 2026

- Uppdaterade den offentliga dev-container-baskopian till
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, samtidigt som kursens
  Python 3.12-körtid och den uttryckliga huvudversionslåsningen av avbildningen behölls.
- Lade till CI-täckning som bygger hela dev-containern, kör dess installationskommando,
  kontrollerar beroenden och kör rottestsviten som den icke-root- `vscode` användaren.
  Ett offline-kontraktstest förhindrar att uppdateringar av avbildningen i tysthet ändrar Python
  utan att kursens CI-matris uppdateras.

## 10 december 2026

- Lade till [Lektion 8: Värdbaserade agenter i ditt eget AKS-kluster](./lesson-8-hosted-agents-on-aks/README.md)
  för **förhandsversionens** alternativ där du tar med ditt eget AKS. Avsnittet behandlar när du bör välja det, den gemensamma drift-
  modellen och identiteterna, begränsningarna i förhandsversionen (inklusive att källkod inte kan distribueras, så en
  containeravbildning krävs), nätverk och behörigheter samt en genomgång av distribution, anrop och övervakning
  . Det innehåller en exempelagent som bygger på en container och har en `azure.yaml` som använder
  `agentHosting`, samt ett offline- `aks_preflight.py` verktyg som kontrollerar ett AKS-kluster mot de
  dokumenterade kraven. En ny `aks-hosted-agents` färdighet och offline-tester ingår. Exempelagenten och dess containeravbildning kördes mot en aktiv
  distribution utanför AKS. `gpt-5.1` Klusteretablering, distribution till AKS och övervakning följer Microsoft Learn och det officiella
  exemplet, och har inte körts från början till slut eftersom de kräver en prenumeration med förhandsversionen aktiverad och
  fakturerbara Kata-noder.
  Lade till ett
- labb med en sparad promptagent och Microsoft Copilot-harness [Deltagarna kan jämföra en versionshanterad promptdefinition, en harness i förhandsversion med en filarbetsyta per konversation och den befintliga värdbaserade Python-körtiden. Harness-exemplet aktiverar läsning av filer](./lesson-2-agent-development/saved-agents/README.md).
  och skrivning
  utan att aktivera skalkommandon, hämtning från webben eller underagenter./Uppdaterade körbara exempel till kompatibla SDK-komponenter med låsta versioner. Korrigerade DevUI-registrering,
  indexering av vektorlager, utvärderingsindata, värdbaserad distribution, ChatKit-återuppspelning av konversationer,
- autentiserad Toolbox-identifiering och hantering av A2A-begäran
  och svar.
  Utökade/kursens CI
- från bytekompilering och länkar i ändrade dokument [till kontraktstester vid körning, frontendkontroller, containerbyggen som startar de värdbaserade agenterna i lektion 4](./README.md#validate-the-samples) och AKS-agenten i lektion 8, kontroller av azd-definitioner och all underhållen Markdown.
  Pull requests och veckokörningar kräver inga Azure-autentiseringsuppgifter. Ett separat manuellt röktest kan
  riktas mot en befintlig värdbaserad distribution, en standardprompt eller en hanterad harness-distribution. GitHub Actions
  arbetsflöden kontrolleras med actionlint, inklusive mallarna för distribution och utvärdering i lektion 13.
  Den första GitHub-värdbaserade körningen upptäckte två fel som inte syntes lokalt: lychee 0.24 paketerade om
  sitt arkiv, så länkkontrollen uppdaterades till
  2.9.0, och containerkontrollerna
  försöker nu igen vid alla anslutningsfel, eftersom Docker på Linux återställer en anslutning till en publicerad port `lychee-action` tills servern i containern lyssnar.
  Utökade Dependabot från GitHub Actions till att även omfatta de sju låsta Python-kravuppsättningarna, ChatKit-
  frontenddelen och containerbasavbildningarna. Uppdateringar grupperas i veckovisa pull requests efter en
- sju dagar lång väntetid, så att kursens valideringsarbetsflöde testar dem innan de slås samman.
  Flyttade den validerade verktygskedjan till
  azd 1.40.2
- och tillägget Foundry agents **1.3.1** som tidigare var förhandsversion. Pull requests testar de låsta versionerna. Veckokörningen testar också **den senaste versionen av azd och**
  (, som är installationsvägen lektionerna `1.0.0-beta.22`)lär ut, så en ny uppströmsversion upptäcks där innan den når deltagarna. Paketet
  innehåller inte tillägget Beta evaluations `azd ext install microsoft.foundry`, som används av
  eller tillägget Beta dataset
  `microsoft.foundry` , som används av
  (`azure.ai.evaluations`; lektioner som behöver dem installerar dem uttryckligen. `azd ai eval`) En ren installation visade att datamängdskommandona i städningen i lektion 9 inte klarade
  (`azure.ai.dataset`dokumentationskontrollen förrän tillägget låstes till en version. `azd ai dataset`)Lade till offline-kontraktstester för arkivet
  . När CI-
  kontrollen kördes mot ett avsiktligt felaktigt manifest visade det sig att
- inte (`tests/test_repository_contracts.py`)verifierar att det finns en startpunkt för koddistribution, så testerna kontrollerar projektmapp, startpunkt, Dockerfile och dokumenterade variabler för varje azd-definition. De misslyckas också om en testsvit inte är
  kopplad till CI och söker igenom källfiler efter utgångna modeller, äldre klienter och aktiva identifierare eller hemligheter. `azd ai agent doctor --local-only` Varje regel verifierades genom att den fick misslyckas vid en inlagd överträdelse, utan att det matchade värdet skrevs ut.
  Lade till en dokumentationskontroll,
  , som löser upp
  kommandon i
  Markdown-exempel och GitHub Actions-
- block mot den installerade CLI:ns `.github/scripts/check_azd_docs.py`och misslyckas `azd` vid okända underkommandon eller flaggor. Den körs i CI mot tilläggsversionerna som låsts i
  och varje vecka mot den senaste versionen, så att en omdöpt flagga upptäcks `run:` innan en deltagare stöter på den. Den sista lokala körningen, i en ren azd-konfiguration med endast de `--help`låsta tilläggen installerade, kontrollerade 337 kommandon
  64 unika
  `.github/azd-extensions.txt`utan föråldrade kommandon. En tidigare kontroll av ett
  dokument med sex inlagda fel rapporterade alla sex.
  Dokumenterade modellernas livscykel och lade till en veckovis kontroll. Microsoft Learn anger att (ska tas ur bruk) den 17 mars 2027 och att
  ska tas ur bruk den 13 juli 2027, så rotens README och
- anger nu detta och `gpt-5-codex` förklarar hur man byter till en nyare modell.
  läser Lessons `gpt-5.1` schema för avveckling, hittar alla modeller som nämns i källfilerna och varnar 180 dagar före avveckling samt `AGENTS.md` misslyckas 60 dagar före. Den körs enligt veckoschemat, inte vid pull requests. Kursens modeller
  är oförändrade och kräver fortfarande ett beslut före dessa datum. `.github/scripts/check_model_lifecycle.py` Körde lektionerna 1–7 mot ett aktivt Microsoft Foundry-projekt
  och åtgärdade de problem som upptäcktes.
  Klienten i lektion 7 läser nu A2A Agent Card innan den anropar servern, och servern upprepar inte längre
  det slutliga svaret. Det första aktiva röktestet av den värdbaserade agenten i lektion 4 besvarade en
- fråga utanför ämnet, så dess instruktioner om omfattningen är striktare och hela röktestsviten klaras nu. Ett (`gpt-5.1`) exempel i lektion 2 som kräver en personlig GitHub-token kördes inte, och stegen i lektion 5 för att ta med egen
  lagring och värd för funktioner kördes inte live.
  Lade till
  Lektion 9: Agentoptimerare
  i förhandsversion
  , med en optimerings- och kandidatgranskningsslinga som drivs av utvärdering. Den vinnande lösningen förbättrade det uppmätta
- resultatet men överanpassades till den lilla datamängden, så lektionen kräver en utvärdering på en separat testmängd före användning. [Lade till](./lesson-9-agent-optimizer/README.md) (Lektion 10: Rutiner)i förhandsversion
  , med schemalagda och
  händelseutlösta agentkörningar, körningshistorik, livscykelhantering och rensning. Engångsrutiner och cron-rutiner med fem minuters intervall
- testades live; de händelseutlösta vägarna är dokumenterade men inte verifierade. [Lade till](./lesson-10-routines/README.md) (Lektion 11: Röstagenter), som behandlar den allmänt tillgängliga hanterade röst-
  vägen och gränserna för förhandsversionen av realtid, telefoni och relaterade funktioner. Klienter för inmatad text och WAV
  testades live; en ren
- distribution och mikrofoninmatning är fortfarande overifierade. [Lade till](./lesson-11-voice-agents/README.md)Lektion 12: Produktionsövervakning
  , som behandlar
  Application Insights-spårningar, KQL och kontinuerlig utvärdering. De slutliga filtrerade frågorna för körningar, volym och `azd deploy` fel kördes om live och räknar serverbaserade agentspann endast en gång.
- Lade till [Lektion 13: CI](./lesson-12-production-monitoring/README.md)CD för agenter
  , med GitHub Actions-mallar
  för offlinekontroller av pull requests, röktester i staging, utvärderingsgrindar, befordran och återställning.
- Kommandona spelades upp mot ett tillfälligt projekt; varken en GitHub-värdbaserad körning eller [genomfördes./Lade till](./lesson-13-agent-cicd/README.md)Lektion 14: Minne och färdigheter
  i förhandsversion
  , som behandlar
  `azd pipeline config` minne mellan konversationer, användarisolering, borttagning av minne och versionshanterade, återanvändbara färdigheter. SDK-arbetsflödena
- testades live; [CLI-åtgärderna är fortfarande overifierade.](./lesson-14-memory-and-skills/README.md) (2 december 2026)Lade till
  Välja agenttyp
  i lektion 1: Foundry-prompt-, röstbaserade prompt- och värdbaserade agenter; `azd ai skill` direkta anrop till Responses API; deklarativa Microsoft 365 Copilot-agenter och agenter med anpassad motor; samt

## Microsoft Copilot-harnessen som ett val av körtid, inte som ytterligare en agenttyp.

### Korta kopplingar i lektionerna 4–7 som förklarar varför Developer Onboarding Agent använder en värdbaserad
- **agent, hur verktygslådor fungerar mellan agenttyper och hur inbyggda underagenter skiljer sig från nätverksanslutna A2A-motparter.** En produktionsjämförelse, en punkt i checklistan för styrning av körtider och en övning i scenarioklassificering
  i lektion 5, plus aktuella källänkar i varje lektion.
  Ändrade
- Validerade uppdateringen mot Microsofts dokumentation den
  2 december 2026
- Microsofts
  Copilot-harness i Foundry är fortfarande i

### förhandsversion
- med val endast vid skapandet, utan stöd för **egna modeller och utan rekommendation för produktion.**. Skilde Copilot Studios uppgraderings-
  förhandsversion **(som skapar en ny harness-agent från en)**, standardagent, från Foundrys val av körtid som endast görs vid skapandet.
  Korrigerade äldre vägledning:
- Azure AI User → Foundry User **(kostnadsfri)**, alltid aktiv spårning →
  uttryckligen konfigurerad telemetri med möjliga avgifter, migrering pågår → det redan
- migrerade exemplet och påståenden om Code Interpreter → det medföljande kodexemplet som endast använder modeller. **Skilde privat nätverk från det grundläggande valet av**, standardlagring: BYO-virtuellt nätverk/stöder båda. Bevarade skillnaden mellan värdbaserad agent och värd för funktioner.
  Markerade tidigare utdrag ur Toolbox SDK som historiska eller illustrativa och länkade till aktuell vägledning för hantering utan att ändra kodexempel eller låsta beroenden. Förtydligade att migreringsguiden
  återger SDK-signaturerna från juli, inte de aktuella beroendeversionerna.
- Ersatte platshållaren om framtida värdalternativ i rotens README med en översikt över agenttyper och/ändrade vägledningen om att GitHub Models tas ur bruk till dåtid.
  Reparerade flyttade resurslänkar för ChatKit och A2A, länkade till Learn-dokumentationen för MCP i stället för dess
- programmeringsgränssnitt och tog bort en icke-existerande post om implementeringsplan från lektion 4.
  Utfasad
  Tog bort
- deklarativa Foundry-arbetsflöden
  i förhandsversion
- som togs ur bruk den 1 december 2026
  Använd kodbaserad

### orkestrering med Microsoft Agent Framework i en värdbaserad agent. Detta innebär inte att Agent / Framework-arbetsflöden tas ur bruk. Se
- **vägledningen om migrering av tjänsten (är fortfarande en SDK-referens från juli 2026, inte en vägledning om tjänsteändringar.) 13 juli 2026.** Lade till
  Hygien i arkivet inför offentlig delning
  – skyddade [med särskilda avsnitt för](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` Python

## anteckningsböcker

### hemligheter
- **och operativsystem** varianter av env-filer, samtidigt som alla `.gitignore` spårade filer behölls. Lade till den här
  , en / agentguide för / bidragsgivare / och kursens färdighetsfiler. (Ändrade `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)Förberedde arkivet för offentlig delning: rensade bort personliga identifierare och identifierare från aktiva miljöer `*.env.example`
  som kontonamn, projektnamn, resursgruppsnamn och identitetsnamn `CHANGELOG.md`från publicerad dokumentation och flyttade den interna `AGENTS.md` moderniseringen/gap-analysrapporten ut ur arkivet
  ; sammanfattningen för kursdeltagare finns i den här

### ändringsloggen
- En fullständig teknisk uppdatering, terminologi- och läroplansuppdatering som anpassar kursen till
  (Microsoft Foundry 2026-) plattformen. Se
  för information om migreringen på kodnivå./Lade till (Lektion 5 – Värdbaserade agenter i produktion
  : Värdbaserade agenter jämfört med).

## [2026 Foundry modernisation]

värdar för funktioner, ta med egen Cosmos DB-
**lagring** AI Search, minne och beständighet för trådar, `MIGRATION-GUIDE.md` godkännandearbetsflöden för värdbaserad MCP och en styrningschecklista.

### Lektion 6 – Microsoft Toolbox
- **: definiera verktyg en gång och styr dem** (`lesson-5-hosted-agents-production/`)centralt, samt ett körbart exempel på användning
  som når en verktygslåda via en / enda MCP-slutpunkt. / Lektion 7 – Multi-Agent och A2A
  : exponera en agent via det öppna
- **Agent-till-agent-** (`lesson-6-toolbox/`)protokollet
  A2A (`toolbox_agent.py`) och använd en fjärragent som en motpart
  . Validerat live från början till slut.
- **Lade till** (`lesson-7-multi-agent-a2a/`)Lektion 5 – Värdbaserade agenter i produktion
  : Värdbaserade agenter jämfört med (värdar för funktioner, ta med egen Cosmos DB-) lagring (`a2a_server.py`) AI Search, minne och beständighet för trådar,
  (`a2a_client.py`)godkännandearbetsflöden för värdbaserad MCP och en styrningschecklista.
- **Agent för uppgiftsrekommendation** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementerar scenario 2 i lektion 1 med GitHubs fjärranslutna MCP-server som verktyg.
- **Skript för konfiguration av vektorlager** (`setup_vector_store.py`): skapar och fyller vektorlagret
  som medarbetarsökningsagenten är beroende av (som tidigare nämnts men saknades).
- **CI-smoketest + statisk kontroll** (`.github/workflows/smoke-test-hosted-agent.yml`): ett `static` jobb kör
  `py_compile` och markdown-link-check vid varje PR/push; ett `smoke` jobb kör åtgärden AI Smoke Test
  mot en driftsatt agent på en värdtjänst (OIDC, `workflow_dispatch`).
- **Förutsättningar och installationsanvisningar** har lagts till i varje lektion och i README-filen i roten
  (Python 3.12+, `az login`, vägledning om modeller, kostnader och rensning).
- **Nytt huvuddokument**: `MIGRATION-GUIDE.md`.

### Ändrat
- **Namnbyte**: *Azure AI Foundry* → **Microsoft Foundry** genom hela kursen.
- **SDK-migrering** till det aktuella Microsoft Agent Framework-gränssnittet – exemplen använder nu
  `agent-framework` `1.2.0` med `FoundryChatClient` och **Responses API**, som ersätter de
  tidigare `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mönstren.
- **Fastlåsta beroenden**: `requirements.txt` låser nu fast `agent-framework`, `agent-framework-foundry`
  och relaterade paket i stället för att installera förhandsversioner utan fastställda versioner, vilket gör exemplen reproducerbara.
- **Miljövariabler** har anpassats mellan `deploy.py`, `agent.yaml`, `main.py` och
  `.env.example` filerna.
- README-arkitekturdiagrammen och agentens/scenariokatalog har skrivits om så att de stämmer med den levererade koden.

### Åtgärdat
- Den trasiga länken i README-filen i roten till lektion 4 har korrigerats (`lesson-4-agentdeployment`).
- Den tidigare tomma README-filen för lektion 3 har skapats (utvärderingar + observerbarhet).
- Ersatte det föråldrade `asyncio.get_event_loop().run_until_complete` mönstret i
  agenten för inlärningsrekommendationer.

### Föråldrat / Borttaget
- All användning av den utfasade **GPT-4o / GPT-4.1** modellerna har tagits bort. Chatt- och utvärderingsexemplen använder nu
  **gpt-5.1**; kodningsexemplen använder **gpt-5-codex**.
- Dokumenterade att **GitHub Models** kommer att fasas ut (30 juli 2026); kursen använder alla modeller
  via Microsoft Foundry och är inte beroende av GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->