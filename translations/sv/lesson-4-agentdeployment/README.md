# Lektion 4: Agentdistribution med Microsoft Foundry Hosted Agents + ChatKit

I den här lektionen visas hur du distribuerar en agent som använder verktyg till Microsoft Foundry som en hostad agent och skapar ett ChatKit-baserat gränssnitt för att interagera med den.

## Arkitektur

Den hostade agenten är en **enda `DevOnboardingAgent`** (som körs på `gpt-5.1`) och besvarar frågor om introduktion av utvecklare med hjälp av två hostade verktyg: ett **File Search-** verktyg över vektordatabasen för medarbetarkatalogen och verktyget **Microsoft Learn MCP** . Ett React-gränssnitt med ChatKit kommunicerar med en FastAPI-backend, som anropar agenten via Foundrys **Responses API**.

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

1. **Microsoft Foundry-projekt** i en region som stöder hostade agenter och de verktyg du använder
   (North Central US används i kursens exempel; kontrollera [aktuell tillgänglighet](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autentiserat (`az login`)
3. **Azure Developer CLI** (`azd`) med Microsoft Foundry-tillägget för rekommenderad distribution
4. **Python 3.13** för den hostade körmiljön (ChatKit stöder även Python 3.12)och **Node.js 22.12+** för Vite
5. En `gpt-5.1` distribution och en vektordatabas för medarbetarkatalogen **i samma projekt**. Använd [kursens skript för konfigurering av vektordatabasen](../../../setup_vector_store.py) vid behov.
6. Rollen **Foundry Project Manager** för att distribuera, samt lämplig åtkomst till modeller och verktyg för agentens identitet. Se [behörigheter för hostade agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Snabbstart

> **Varför en hostad agent?** Med en promptagent kan Foundry köra en konfiguration av modell, instruktioner
> och verktyg som stöds; en hostad agent kör din egen kod och ditt eget ramverk.
> I den här kursen behåller du kontrollen över Microsoft Agent Framework-orkestrering, beroenden och framtida
> överlämningar, medan Foundry hanterar värdtjänsten.
> Distributionen nedan börjar med en enda introduktionsagent som använder verktyg, inte det fullständiga arbetsflödet med flera agenter
> från lektion 2–3.
> Läs på nytt [Välja agenttyp i lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> innan du väljer en körmiljö för ditt eget scenario.

### 1. Konfigurera miljövariabler

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Distribuera den hostade agenten

**Alternativ A: Distribuera källkod med `azd` (rekommenderas; ingen Docker eller containerregister krävs).** Börja i
`lesson-4-agentdeployment`. Manifestet använder det befintliga projektet och modellen; etablera inte
ett nytt projekt bara för att köra det här exemplet. Med `azd` 1.40.2 och `azure.ai.agents` 1.3.1
tillägget väljer en icke-interaktiv Python-stomme koddistribution som standard. Mallen väljer redan det här alternativet:
anger Python 3.13 och `codeConfiguration` laddar upp `main.py`. `azd deploy` källkod för en fjärrversion; den
bygger **inte** den intilliggande Dockerfile-filen. Tjänstens
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) utelämnar den virtuella miljön, `.env` filer och
andra lokala artefakter från uppladdningen. Distributioner och anrop kan medföra kostnader.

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

Använd en ny målkatalog för `init`; kör senare `azd` kommandon och gör agentändringar i den
initierade kopian. Använd projektets **resurs-ID** för `--project-id`, inte dess HTTPS API-slutpunkt.
Distributionen läser `azd` miljön, **inte** din lektion `.env`. Foundry injicerar `FOUNDRY_PROJECT_ENDPOINT`;
manifestet tillhandahåller modell- och vektordatabasvärdena. Vänta tills din version rapporterar
**aktiv**, och ange sedan `HOSTED_AGENT_NAME` i lektionen `.env` till den **distribuerade agentens namn**
från `show`. Om du återanvänder någon annans agentnamn skapas en version av den personens agent.
Information om hur du granskar slutpunkten, sessionsfilerna och loggarna finns i [Hantera en distribuerad hostad
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Se [värdtjänster med Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Alternativ B: Registrera en egen Linux-container.** Använd ett befintligt register. Du behöver skrivbehörighet
och den hanterade identiteten för Foundry-projektet behöver **AcrPull** (eller **Container Registry Repository
Reader** i ett ABAC-aktiverat register). Se [containerkrav och behörigheter](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Ange `IMAGE_URI` i lektionen `.env` till registrets inloggningsserver, lagringsplats och en unik tagg.
Från `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

etablerar Foundry automatiskt varje registrerad version. Den valfria [Bicep-filen för registret](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
skapar endast ett ACR och en resursgrupp; den konfigurerar inte Foundry eller tilldelar registerroller.

### 3. Starta ChatKit-backenden

I en **ny terminal i lagringsplatsens rotkatalog**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Servern läser in `../.env`. Besök `http://127.0.0.1:8001/health` för att kontrollera lokal beredskap
utan att anropa Foundry. När du skickar ett meddelande använder den din utvecklaridentitet och standardversionen för den namngivna agenten
. ChatKit lagrar sin egen lokala SQLite-transkription och skickar de senaste meddelandena
med varje tur.

### 4. Starta ChatKit-gränssnittet

I en annan **ny terminal i lagringsplatsens rotkatalog**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Öppna `http://localhost:3000`. Vite proxar `/chatkit` till `127.0.0.1:8001`; om du ändrar
backendporten anger du `BACKEND_URL` när du startar Vite. Båda servrarna är **lokala demonstrationer för en enda användare**.
Exponera inte proxyn eller backend-servern för andra användare. Produktion kräver autentisering, en användarspecifik
lagringskontext, en same-origin- `/chatkit` väg och en registrerad offentlig `VITE_CHATKIT_API_DOMAIN_KEY`
vid byggtillfället för gränssnittet. Webbläsaren behöver också åtkomst till OpenAI ChatKit CDN.

### 5. Testa programmet

Öppna `http://localhost:3000` i webbläsaren och prova följande frågor:

**Sökning efter medarbetare:**
- ”Jag är ny här! Har någon arbetat på Microsoft?”
- ”Vem har erfarenhet av Azure Functions?”

**Lärresurser:**
- ”Skapa en utbildningsväg för Kubernetes”
- ”Vilka certifieringar bör jag ta för molnarkitektur?”

**Kodningshjälp:**
- ”Hjälp mig skriva Python-kod för att ansluta till CosmosDB”
- ”Visa hur jag skapar en Azure Function”

**Frågor som omfattar två verktyg:**
- ”Jag börjar som molningenjör. Vem bör jag ta kontakt med och vad bör jag lära mig?”

## Projektstruktur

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

## Agenten och dess verktyg

Den hostade agenten är en **enda agent** (`DevOnboardingAgent`, definierad i `hosted-agent/main.py`) som hanterar tre introduktionsområden. I stället för att orkestrera separata underagenter gör den varje funktion tillgänglig som ett verktyg (eller förlitar sig direkt på modellen):

| Funktion | Hantering | Verktyg |
|-----------|------------------|------|
| **Sökning efter medarbetare och kontakter** | Foundry-hostad File Search över vektordatabasen för medarbetarkatalogen | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Lärande och utbildning** | Microsoft Learn MCP-server (hostat MCP-verktyg) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodningshjälp** | Hanteras direkt av `gpt-5.1` modellen – inget externt verktyg | — |

Agenten skapas med `Agent(client=client, ...)` och körs på port 8088 med
`ResponsesHostServer(agent).run()`. Värdadaptern hanterar Responses-historiken; den inre modell-
klienten lagrar inte också en dubblett av transkriptionen.

> **Designnotering.** Tidigare utkast till den här lektionen använde ett `HandoffBuilder` arbetsflöde med flera agenter (Triage → specialister). Den levererade agenten är en enda agent som använder verktyg, vilket gör den enklare att distribuera och förstå för frågor och svar om introduktion. Se lektion 2 och lektion 3 för exempel på orkestrering med flera agenter och överlämningar.

## Röktest av den hostade agenten (CI-grind)

En ”lyckad” distribution av en hostad agent visar bara att kontrollplanet godtog
definitionen – den **bevisar** inte att agenten faktiskt svarar. Ett saknat beroende,
felaktig modellroutning eller en utgången anslutning kan leda till en agent som ser frisk ut men inte svarar.

Den här lektionen innehåller ett enkelt **röktest** som fungerar som en snabb och billig kontroll efter distributionen
. Det använder [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action för att skicka POST-begäranden med frågor till agentens Foundry- **Responses-** slutpunkt
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
och verifiera den returnerade texten. Det upptäcker trasiga distributioner, regressionsfel i autentisering,
förändringar i systemprompten och problem med trådhantering på några sekunder.

> Röktester **är inte** en ersättning för de fullständiga utvärderingarna i
> [lektion 3](../lesson-3-agent-evals/README.md) – de kompletterar dem. Röktester
> besvarar frågan *"om agenten går att nå, svarar och följer grundläggande förväntningar på prompten?"*;
> medan utvärderingar besvarar frågan *"hur bra svaret är?"*. . Kör den billiga kontrollen vid varje distribution.

### Vad som testas

Katalogen finns i [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
och testar agentens tre områden samt följsamhet till prompten och konversationer med flera turer:

| Test | Vad det verifierar |
|------|------------------|
| `reachability` | Agenten svarar med text som inte är tom och håller sig till ämnet |
| `employee-search` | File Search-området returnerar ett fungerande `200` (svar som bygger på data) |
| `learning-path` | Lärandeområdet upprepar ämnet och skapar ett svar i form av en utbildningsväg |
| `coding-assistance` | Kodningsområdet returnerar ett Python-svar som liknar kod |
| `prompt-adherence-offtopic` | Svaret undviker specifika termer för tårtrecept; detta är en indikator, inte en kvalitetsutvärdering |
| `threading-turn-1/2` | Konversationstillståndet bevaras mellan turerna via `previous_response_id` |

### Kör det i CI

Arbetsflödet [för validering av Foundry-kursen](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontrollerar Python-beteende, byggen av gränssnittet, distributionspaketering och dokumentation utan ett Azure-
konto. Se [Validera exemplen](../README.md#validate-the-samples) för de lokala kommandona.
Det Azure-anslutna röktestet körs separat: välj **Validering av Foundry-kursen → Kör
arbetsflöde** på `main`, välj `hosted` och ange en befintlig agent. Testet skickar frågor som medför kostnader;
det distribuerar inga resurser.

Konfigurera följande lagringsplats- **variabler** och **hemligheter** för röktestjobbet:

| Typ | Namn | Värde |
|------|------|-------|
| Variabel | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabel | `HOSTED_AGENT_NAME` | Den distribuerade agentens namn (t.ex. `dev-onboarding` — måste stämma med din distribution) |
| Hemlighet | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-federerad identitet för `azure/login` |

Körningsidentiteten behöver rollen **Foundry User** med omfattningen **Foundry-projektet** för det här
exemplets Responses- och konversationsåtgärder. Rollen kallades tidigare **Azure AI User**;
roll-ID:t är oförändrat. Använd roll-ID:t under namnbytesövergången:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kör det lokalt

Du kan köra samma katalog innan du skickar ändringarna. Skaffa en dataplanstoken med omfattningen
`https://ai.azure.com/` och rikta körningen mot din distribution:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Avslutningskoder: `0` alla godkända, `1` ett påstående misslyckades, `2` körningsfel (felaktig katalog / token).

## Vad som har validerats

Kontrollerat den 10 december 2026 mot ett tillfälligt Microsoft Foundry-projekt med en `gpt-5.1` distribution.

| Steg | Resultat |
|------|--------|
| `setup_vector_store.py` väntar på indexering och besvarar sedan frågor om medarbetarkatalogen | Körs live |
| Hostad agent körd lokalt: ett förankrat katalogsvar och ett kodningssvar | Körs live |
| Källkodsdistribution med alternativ A, `show`, `doctor`, två anrop i en session som återkallar den första turen | Körs live med en tidigare version av `azure.ai.agents` tillägget (beta.22) och återigen med `azd` 1.40.2 och `azure.ai.agents` 1.3.1 |
| Röktestfall i `hosted-agent/tests/smoke-tests.json` mot den distribuerade agenten | Den första körningen klarade 6 av 7 eftersom agenten besvarade en fråga utanför ämnet. Omfångsinstruktionerna i `main.py` skärptes och omkörningen klarade sedan 7 av 7 med båda verktygskedjorna |
| ChatKit-backend mot den distribuerade agenten: strömmat svar och återspelning av konversationen efter en omstart | Körs live endast med den tidigare versionen av tillägget. Gränssnittet byggdes men testades inte i en webbläsare |
| `azd ai agent delete --force` | Körs live; agenten och dess versioner togs bort |
| Offline-tester (`hosted-agent` 2, `chatkit-server` 4), containerbygge och `/readiness` sond | Tester och containerbygge fungerar lokalt; `/readiness` returnerar HTTP 200 och Docker-hälsokontrollen godkänns. Dessa är konfigurerade som CI-kontroller för pull-begäranden; det omskrivna arbetsflödet har ännu inte körts på GitHub |

**Kördes inte:** Alternativ B (`deploy.py` att skicka avbildningen till ditt eget containerregister och registrera den), det
manuella smoke-testjobbet i GitHub Actions och containerbygget i GitHub-värdbaserad CI.

## Felsökning

### Agenten svarar inte
- Kontrollera att den värdbaserade agenten har distribuerats och körs i Microsoft Foundry
- Kontrollera att `HOSTED_AGENT_NAME` stämmer överens med din distribution och att en releaseversion är **aktiv**

### Vektorbutiksfel
- Kontrollera att `VECTOR_STORE_ID` är korrekt inställt
- Kontrollera att vektorbutiken innehåller medarbetardata

### Autentiseringsfel
- Kör `az login` för att uppdatera autentiseringsuppgifterna
- Kontrollera att du har åtkomst till Microsoft Foundry-projektet

## Resurser

- [Värdbaserade agenter i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Självhostade exempel för OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub-åtgärden AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke-testa Microsoft Foundry-agenter med GitHub Actions (blogginlägg)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Översikt över Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Använd Microsoft Copilot-harnessen med promptagenter (förhandsversion)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tillkännagivande av Microsoft Copilot-harnessen och motståndskraft hos värdbaserade agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter som drivs av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Jämför deklarativa agenter och agenter med anpassad motor för Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollbaserad åtkomstkontroll i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Nästa steg

För en **dedikerad testagent**, kör `azd ai agent show --output json` i den initierade kopian
och bekräfta namnet innan du kör `azd ai agent delete --force`. Detta tar bort **alla versioner**
och avslutar agentens sessioner. Ta bort eventuella testkonversationer, medarbetarkatalogens
vektorbutik **och dess separat uppladdade källfil** endast om du skapade dem för den här övningen.
Ta bort eventuella avbildningar som du har skapat. Ta bort en dedikerad labb-
resursgrupp först när du har bekräftat att den inte innehåller några delade projekt, modeller eller data. Stoppa de
lokala servrarna och ta bort `chatkit-server/chatkit_onboarding.db` om du inte längre behöver transkriptet.

Din agent körs på infrastruktur som hanteras av Microsoft. Om du vill använda den i en företagsproduktionsmiljö och
styra var dess data lagras (datasuveränitet, privat nätverk, eget Azure
Cosmos DB / Storage / AI Search) och styra dess verktyg – fortsätt till
**[Lektion 5: Värdbaserade agenter i produktion](../lesson-5-hosted-agents-production/README.md)**, där
förklaras den avgörande skillnaden mellan **värdbaserade agenter** och **kapabilitetsvärdar**.

När agenten har distribuerats kan du också [köra den enligt ett schema med rutiner](../lesson-10-routines/README.md)
(förhandsversion) och [övervaka den i produktion](../lesson-12-production-monitoring/README.md).
Information om hur du kan styra ändringar med smoke-tester och utvärderingar och sedan befordra en testad version finns i
[Lektion 13: CI/CD för agenter](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->