# Lektion 4: Agentdistribution med Microsoft Foundry Hosted Agents + ChatKit

I den här lektionen visas hur du distribuerar en agent som använder verktyg till Microsoft Foundry som en värdbaserad agent och skapar ett ChatKit-baserat frontend-gränssnitt för att interagera med den.

## Arkitektur

Den värdbaserade agenten är en **enda `DevOnboardingAgent`** (som körs på `gpt-5.1`) som besvarar frågor om introduktion för utvecklare med hjälp av två värdbaserade verktyg: ett **File Search** -verktyg över vektordatabasen för medarbetarkatalogen och verktyget **Microsoft Learn MCP** . Ett ChatKit React-frontend-gränssnitt kommunicerar med en FastAPI-backend, som anropar agenten via Foundrys **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Förutsättningar

1. **Microsoft Foundry-projekt** i en region som stöder värdbaserade agenter och de verktyg du använder
   (North Central US används som exempel i kursen. Kontrollera [aktuell tillgänglighet](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autentiserat (`az login`)
3. **Azure Developer CLI** (`azd`) med Microsoft Foundry-tillägget för rekommenderad distribution
4. **Python 3.13** för den värdbaserade körmiljön (ChatKit stöder även Python 3.12)och **Node.js 22.12+** för Vite
5. En `gpt-5.1` distribution och en vektordatabas för medarbetarkatalogen **i samma projekt**. Använd [kursens konfigurationsskript för vektordatabasen](../../../setup_vector_store.py) vid behov.
6. Rollen **Foundry Project Manager** för att distribuera, samt lämplig modell- och verktygsåtkomst för agentens identitet. Se [behörigheter för värdbaserade agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Snabbstart

> **Varför en värdbaserad agent??** En promptagent låter Foundry köra en konfiguration av modell, instruktioner
> och verktyg som stöds. En värdbaserad agent kör din egen kod och ditt eget ramverk.
> I den här kursen behåller du kontrollen över orkestreringen med Microsoft Agent Framework, beroenden och framtida
> överlämningar, medan Foundry hanterar värdtjänsten.
> Distributionen nedan börjar med en enda agent som använder verktyg för introduktion, inte det fullständiga arbetsflödet med flera agenter
> från lektion 2–3.
> Läs igenom [Välja agenttyp i lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> innan du väljer körmiljö för ditt eget scenario.

### 1. Konfigurera miljövariabler

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Distribuera den värdbaserade agenten

**Alternativ A: Distribuera källkod med `azd` (rekommenderas; Docker eller register behövs inte).** Börja i
`lesson-4-agentdeployment`. Manifestet använder det befintliga projektet och modellen. Skapa inte
ett nytt projekt enbart för att köra det här exemplet. Med `azd` 1.40.2 och `azure.ai.agents` 1.3.1
tillägget använder en icke-interaktiv Python-stomme som standard koddistribution. Här har mallen redan valt det:
anger Python 3.13 och `codeConfiguration` laddar upp `main.py`. `azd deploy` källkoden för en fjärrversionering. Den bygger inte den intilliggande Dockerfile-filen. Tjänstens
utelämnar den virtuella miljön, **filer** och
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) andra lokala artefakter från uppladdningen. Distributioner och anrop kan medföra kostnader. `.env` Använd en ny målkatalog för
; kör senare

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

kommandon och gör ändringar i agenten i den `init`initierade kopian. Använd projektets `azd` resurs-ID
för **inte dess HTTPS API-slutpunkt.** Distributionen läser `--project-id`miljövariablerna,
inte `azd` din lektions- **. Foundry injicerar** modell- och vektordatabasvärdena från manifestet. Vänta tills din version rapporterar `.env`aktiv `FOUNDRY_PROJECT_ENDPOINT`;
och ange sedan
**i lektionen**, som `HOSTED_AGENT_NAME` namnet på den distribuerade agenten `.env` från **. Om du återanvänder någon annans agentnamn skapar du en version av den personens agent.**
Information om hur du granskar slutpunkten, sessionsfilerna och loggarna finns i `show`Hantera en distribuerad värdbaserad
agent [Se
värdtjänst med Agent Framework](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Alternativ B: Registrera en egen Linux-container [Använd ett befintligt register. Du behöver behörighet att skicka upp avbildningar,](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**och den hanterade identiteten för Foundry-projektet behöver.** AcrPull
eller **Container Registry Repository** (Reader **i ett register med ABAC aktiverat
. Se** containerkrav och behörigheter)Ange [i lektionen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
registerinloggningsservern, lagringsplatsen och en unik tagg. `IMAGE_URI` Från `.env` etablerar Foundry varje registrerad version automatiskt. Den valfria
Bicep-filen för registret `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

skapar endast ett ACR och en resursgrupp; den konfigurerar inte Foundry eller tilldelar registerroller. [3. Starta ChatKit-backendservern](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
I en

### ny terminal i lagringsplatsens rotkatalog

Servern läser in **. Besök**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

för att kontrollera att den lokala tjänsten är redo `../.env`utan att anropa Foundry. När du skickar ett meddelande använder den din utvecklaridentitet och den namngivna agentens standardversion. `http://127.0.0.1:8001/health` ChatKit lagrar sin egen lokala SQLite-transkription och skickar de senaste meddelandena
med varje tur.
4. Starta ChatKit-frontend-servern
I en annan

### ny terminal i lagringsplatsens rotkatalog

Öppna **. Vite proxar**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

till `http://localhost:3000`. Om du ändrar `/chatkit` backendporten anger du `127.0.0.1:8001`när du startar Vite. Båda servrarna är
lokala demonstrationer för en enda användare `BACKEND_URL` Backendservern accepterar **endast förfrågningar från exakt samma webbläsarursprung**.
med en `/chatkit` innehållstyp. Förfrågningar där Origin saknas, är
`http://localhost:3000` eller skiljer sig avvisas, även API-anrop från kommandoraden utan angivet ursprung. `application/json` Dessa kontroller av webbläsarförfrågningar är inte autentisering.
`null`Exponera inte proxyn eller backendservern för andra användare. Produktion kräver autentisering, en användarspecifik
lagringskontext, en sökväg med samma ursprung och en registrerad offentlig
vid byggtillfället för frontend. Webbläsaren behöver också åtkomst till OpenAI ChatKit CDN.
5. Testa programmet `/chatkit` Öppna `VITE_CHATKIT_API_DOMAIN_KEY`
i webbläsaren och prova följande frågor:

### Sökning efter medarbetare

”Jag är ny här `http://localhost:3000` Har någon arbetat på Microsoft?”

**”Vem har erfarenhet av Azure Functions?”:**
- Utbildningsresurser! ”Skapa en utbildningsplan för Kubernetes”
- ”Vilka certifieringar bör jag ta för molnarkitektur?”

**Kodningshjälp:**
- ”Hjälp mig att skriva Python-kod för att ansluta till CosmosDB”
- ”Visa mig hur jag skapar en Azure Function”

**Frågor som omfattar två verktyg:**
- ”Jag börjar som molningenjör. Vem bör jag ta kontakt med och vad bör jag lära mig?”
- Projektstruktur

**Agenten och dess verktyg:**
- Den värdbaserade agenten är en

## enda agent

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## , definierad i

som hanterar tre introduktionsområden. I stället för att orkestrera separata underagenter exponerar den varje funktion som ett verktyg **eller förlitar sig direkt på modellen** (`DevOnboardingAgent`Funktion `hosted-agent/main.py`) Hantering (Verktyg):

| Sökning efter medarbetare och kontakter | Foundry-värdbaserad File Search över vektordatabasen för medarbetarkatalogen | Lärande och utbildning |
|-----------|------------------|------|
| **Microsoft Learn MCP-server** | värdbaserat MCP-verktyg | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Kodningshjälp** | Hanteras av (modellen direkt — inget externt verktyg) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Agenten skapas med** | och körs på port 8088 med `gpt-5.1` . Värdadaptern hanterar Responses-historiken; den inre modellen | — |

klienten lagrar inte också en duplicerad transkription. `Agent(client=client, ...)` Designanteckning
`ResponsesHostServer(agent).run()`Tidigare utkast till den här lektionen använde ett
arbetsflöde med flera agenter

> **Triage → specialister.** . Den levererade agenten är en enda agent som använder verktyg, vilket är enklare att distribuera och resonera kring för frågor och svar om introduktion. Se lektion 2 och lektion 3 för exempel på orkestrering och överlämningar mellan flera agenter. `HandoffBuilder` Röktest av den värdbaserade agenten (CI-kontroll)Att distribuera en värdbaserad agent ”utan fel” visar bara att kontrollplanet har godkänt

## definitionen — det (bevisar inte)

att agenten faktiskt svarar. Ett beroende som saknas,
felaktig modellroutning eller en utgången anslutning kan leda till en agent som ser felfri ut men inte svarar. **I den här lektionen ingår ett enkelt** röktest
som fungerar som en snabb och billig kontroll efter distributionen. Det använder åtgärden

AI Smoke Test **GitHub Action för att skicka POST-förfrågningar med prompter till agentens Foundry-** Responses
slutpunkt [och kontrollera den returnerade texten. Det upptäcker trasiga distributioner, problem med autentisering,](https://github.com/marketplace/actions/ai-smoke-test)
avvikelser i systemprompten och problem med trådhantering på några sekunder. **Röktester är** inte
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
en ersättning för de fullständiga utvärderingarna i
lektion 3

> — de kompletterar dem. Röktester besvarar frågan: **är agenten nåbar, svarar den och följer den grundläggande förväntningar på prompten** utvärderingar besvarar frågan:
> [hur bra är svaret](../lesson-3-agent-evals/README.md) . Kör den billiga kontrollen vid varje distribution.
> Vad som testas *"Katalogen finns i?"*;
> och testar agentens tre områden samt följsamhet till prompten och konversationer med flera turer: *"Test?"*. Vad det verifierar

### Agenten svarar med text som inte är tom och håller sig till ämnet

Domänen för filsökning ger ett fungerande [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
svar som bygger på data

| Lärandedomänen återger ämnet och ger ett svar i form av en utbildningsväg | Kodningsdomänen ger ett Python-svar med kodstruktur |
|------|------------------|
| `reachability` | Svaret undviker specifika termer för kakrecept; detta är en indirekt kontroll, inte en kvalitetsutvärdering |
| `employee-search` | Konversationstillståndet bevaras mellan turer via `200` (Kör det i CI) |
| `learning-path` | Arbetsflödet |
| `coding-assistance` | för validering av Foundry-kursen |
| `prompt-adherence-offtopic` | kontrollerar Python-beteende, frontend-byggen, distributionspaketering och dokumentation utan ett Azure- |
| `threading-turn-1/2` | konto. Se `previous_response_id` |

### Validera exemplen

för lokala kommandon. [Röktestet som ansluter till Azure körs separat: välj](../../../.github/workflows/smoke-test-hosted-agent.yml)
Foundry course validation → Run
workflow [på](../README.md#validate-the-samples) , välj
och ange en befintlig agent. Testet skickar prompter som kan debiteras; **det distribuerar inte resurser.
Konfigurera följande lagringsplats-** variabler `main`och `hosted` hemligheter
för röktestjobbet:

Typ **Namn** Värde **Variabel** Variabel

| Distribuerat agentnamn | t.ex. | — måste matcha din distribution |
|------|------|-------|
| Hemlighet | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| OIDC-federerad identitet för | `HOSTED_AGENT_NAME` | Körningsidentiteten behöver rollen (Foundry User `dev-onboarding` på) |
| omfånget för Foundry-projektet | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | för Responses- och konversationsåtgärderna i det här `azure/login` |

exemplet. Rollen hette tidigare **Azure AI User** roll-ID:t är oförändrat. Använd roll-ID:t under namnändringen: **Kör det lokalt** Du kan köra samma katalog innan du skickar upp ändringarna. Hämta en dataplans-token med omfånget
och ange din distribution för körningen: **Avslutskoder:**;
alla godkända,

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### ett påstående misslyckades,

körningsfel
`https://ai.azure.com/` felaktig katalog

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

token `0` Vad som har validerats `1` Kontrollerat den 10 december 2026 mot ett tillfälligt Microsoft Foundry-projekt med en `2` distribution. (Steg / Resultat).

## väntar på indexering och besvarar sedan frågor om medarbetarkatalogen

Körs live `gpt-5.1` Värdbaserad agent körd lokalt: grundat katalogsvar och kodningssvar

| Körs live | Källdistribution enligt alternativ A, |
|------|--------|
| `setup_vector_store.py` , två anrop i en session som återkallar information från den första turen | Körs live med en tidigare version av |
| tillägget | beta.22 |
| och igen med `show`, `doctor`1.40.2 och | Röktestfall i `azure.ai.agents` mot den distribuerade agenten (Den första körningen klarade 6 av 7 eftersom agenten besvarade en fråga utanför ämnet. Omfångsinstruktionerna i) stramades åt och omkörningen klarade därefter 7 av 7 i båda verktygskedjorna `azd` Värdbaserad agent `azure.ai.agents` 1.3.1 |
| begäranden `hosted-agent/tests/smoke-tests.json` för | Begränsningar `main.py` som stöds |
| ChatKit-backend mot den distribuerade agenten: strömmat svar, återspelning av konversation efter omstart | Körs live endast med den tidigare tilläggsversionen. Frontenden byggdes, men testades inte via en webbläsare |
| `azd ai agent delete --force` | Körs live; agenten och dess versioner togs bort |
| Offline-tester (`hosted-agent` 2, `chatkit-server` 4), containerbygge och `/readiness` probe | Tester och containerbygge fungerar lokalt; `/readiness` returnerar HTTP 200 och Docker-hälsokontrollen godkänns. Dessa är konfigurerade som CI-kontroller för pull-förfrågningar; det omskrivna arbetsflödet har ännu inte körts på GitHub |

**Kördes inte:** Alternativ B (`deploy.py` skicka avbildningen till ditt eget register och registrera avbildningen), det
manuella smoke-testjobbet i GitHub Actions och containerbygget i GitHub-värdbaserad CI.

## Felsökning

### Agenten svarar inte
- Kontrollera att den värdbaserade agenten är distribuerad och körs i Microsoft Foundry
- Kontrollera att `HOSTED_AGENT_NAME` stämmer överens med din distribution och att en versionsutgåva är **aktiv**

### Fel i vektorlagret
- Se till att `VECTOR_STORE_ID` är korrekt inställt
- Kontrollera att vektorlagret innehåller medarbetardata

### Autentiseringsfel
- Kör `az login` för att uppdatera autentiseringsuppgifterna
- Se till att du har åtkomst till Microsoft Foundry-projektet

## Resurser

- [Värdbaserade agenter i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Exempel på självhostad OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action för AI-smoketester](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoketest av Microsoft Foundry-agenter med GitHub Actions (blogg)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Presentation av Microsoft Copilot-harnessen och motståndskraft hos värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollbaserad åtkomstkontroll i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Nästa steg

För en **dedikerad testagent**, kör `azd ai agent show --output json` i den initierade kopian
och bekräfta namnet innan du kör `azd ai agent delete --force`. Detta tar bort **alla versioner**
och avslutar agentens sessioner. Ta bort eventuella testkonversationer, medarbetarkatalogens
vektorlagring **och dess separat uppladdade källfil** endast om du skapade dem för den här övningen.
Ta bort eventuella avbildningar som du skapat. Ta bort en dedikerad labb-
resursgrupp först när du har bekräftat att den inte innehåller några delade projekt, modeller eller data. Stoppa de
lokala servrarna och ta bort `chatkit-server/chatkit_onboarding.db` om du inte längre behöver dess transkription.

Din agent körs på infrastruktur som hanteras av Microsoft. Om du vill ta den till företagsproduktion —
kontroll över var dess data lagras (datasuveränitet, privat nätverk, ta med egen Azure
Cosmos DB / Storage / AI Search) och styrning av dess verktyg — fortsätt till
**[Lektion 5: Värdbaserade agenter för produktion](../lesson-5-hosted-agents-production/README.md)**, som
förklarar den avgörande skillnaden mellan **värdbaserade agenter** och **Capability Hosts**.

När agenten har distribuerats kan du också [köra den enligt ett schema med rutiner](../lesson-10-routines/README.md)
(förhandsversion) och [övervaka den i produktion](../lesson-12-production-monitoring/README.md).
Om du vill använda smoketester och utvärderingar för att godkänna ändringar och sedan befordra en testad version läser du
[Lektion 13: CI/CD för agenter](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->