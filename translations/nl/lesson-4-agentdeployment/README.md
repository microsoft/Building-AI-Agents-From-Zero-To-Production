# Les 4: Agentimplementatie met Microsoft Foundry Hosted Agents + ChatKit

Deze les laat zien hoe je een agent die tools gebruikt als hosted agent implementeert in Microsoft Foundry en een op ChatKit gebaseerde frontend maakt om ermee te communiceren.

## Architectuur

De hosted agent is een **enkele `DevOnboardingAgent`** (die draait op `gpt-5.1`) en onboardingvragen van ontwikkelaars beantwoordt met twee gehoste tools: een **File Search** tool op basis van de vector store van de werknemersdirectory en de **Microsoft Learn MCP** tool. Een React-frontend met ChatKit communiceert met een FastAPI-backend, die de agent aanroept via de Foundry **Responses API**.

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

## Vereisten

1. **Microsoft Foundry-project** in een regio die hosted agents en de tools die je gebruikt ondersteunt
   (North Central US is het voorbeeld in de cursus; controleer de [huidige beschikbaarheid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** waarmee je bent aangemeld (`az login`)
3. **Azure Developer CLI** (`azd`) met de Microsoft Foundry-extensie voor de aanbevolen implementatie
4. **Python 3.13** voor de gehoste runtime (ChatKit ondersteunt ook Python 3.12), en **Node.js 22.12+** voor Vite
5. Een `gpt-5.1` implementatie en een vector store van de werknemersdirectory **in hetzelfde project**. Gebruik indien nodig het [script voor het instellen van de vector store van de cursus](../../../setup_vector_store.py) .
6. De **rol Foundry Project Manager** om te implementeren, plus de juiste model- en tooltoegang voor de identiteit van de agent. Zie [machtigingen voor hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Snel aan de slag

> **Waarom een hosted agent?** Met een promptagent kan Foundry een configuratie uitvoeren van een model, instructies
> en ondersteunde tools; een hosted agent voert je eigen code en framework uit.
> In deze cursus behoud je het beheer over de orkestratie en afhankelijkheden van Microsoft Agent Framework, en over toekomstige
> overdrachten, terwijl Foundry de hosting beheert.
> De onderstaande implementatie begint met één agent voor onboarding die tools gebruikt, niet met de volledige workflow met meerdere agents
> uit les 2 en 3.
> Raadpleeg opnieuw [Een agenttype kiezen in les 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> voordat je een runtime kiest voor je eigen scenario.

### 1. Omgevingsvariabelen instellen

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. De hosted agent implementeren

**Optie A: Broncode implementeren met `azd` (aanbevolen; Docker of een register is niet nodig).** Begin bij
`lesson-4-agentdeployment`. Het manifest gebruikt het bestaande project en model; maak geen nieuw project
alleen om dit voorbeeld uit te voeren. Met `azd` 1.40.2 en de `azure.ai.agents` 1.3.1
extensie wordt bij een niet-interactieve Python-scaffold standaard gekozen voor code-implementatie. De template
kiest deze optie al: `codeConfiguration` specificeert Python 3.13 en `main.py`. `azd deploy` uploadt
de broncode voor een externe build; het **bouwt** het naastgelegen Dockerfile niet. De
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) van de service sluit de virtuele omgeving, `.env` bestanden en
andere lokale artefacten uit van de upload. Aan implementaties en aanroepen kunnen kosten verbonden zijn.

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

Gebruik een nieuwe doelmap voor `init`; voer latere `azd` opdrachten uit en wijzig de agent in die
geïnitialiseerde kopie. Gebruik de **resource-id** van het project voor `--project-id`, niet het HTTPS API-eindpunt ervan.
De implementatie leest de `azd` omgeving, **niet** die van je les `.env`. Foundry injecteert `FOUNDRY_PROJECT_ENDPOINT`;
de model- en vector-storewaarden die in het manifest staan. Wacht tot je versie de status
**actief**, heeft en stel daarna `HOSTED_AGENT_NAME` in de les in `.env` op de **naam van de geïmplementeerde agent**
uit `show`. Als je de agentnaam van iemand anders hergebruikt, maak je een versie van diens agent.
Raadpleeg voor informatie over het eindpunt, sessiebestanden en logboeken [Een geïmplementeerde hosted
agent beheren](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Zie [Hosting met Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Optie B: Je eigen Linux-container registreren.** Gebruik een bestaand register. Je hebt push-toegang nodig
en de beheerde identiteit van het Foundry-project heeft **AcrPull** (of **Container Registry Repository
Reader** op een register met ABAC). Zie [containervereisten en machtigingen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Stel `IMAGE_URI` in de les in `.env` op de aanmeldingsserver, repository en een unieke tag van het register.
Vanuit `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

richt Foundry elke geregistreerde versie automatisch in. De optionele [Bicep voor het register](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
maakt alleen een ACR en resourcegroep aan; hiermee worden Foundry niet geconfigureerd en geen rollen voor het register toegewezen.

### 3. De ChatKit-backend starten

Open een **nieuwe terminal in de hoofdmap van de repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

De server laadt `../.env`. Ga naar `http://127.0.0.1:8001/health` om te controleren of de lokale omgeving gereed is
zonder Foundry aan te roepen. De server gebruikt je ontwikkelaarsidentiteit en de standaardrelease van de agent met de opgegeven naam
wanneer je een bericht verstuurt. ChatKit bewaart zelf een lokaal SQLite-transcript en verstuurt recente berichten
bij elke beurt.

### 4. De ChatKit-frontend starten

Open een andere **nieuwe terminal in de hoofdmap van de repository**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Open `http://localhost:3000`. Vite stuurt proxyverzoeken door `/chatkit` naar `127.0.0.1:8001`; als je de
backendpoort wijzigt, stel dan `BACKEND_URL` in wanneer je Vite start. Beide servers zijn **lokale demo's voor één gebruiker**.
De backend accepteert `/chatkit` alleen verzoeken van de exacte browseroorsprong
`http://localhost:3000` met een `application/json` contenttype. Verzoeken met een ontbrekende,
`null`of afwijkende Origin worden geweigerd, inclusief API-aanroepen vanaf de opdrachtregel zonder Origin.
Deze controles van browserverzoeken zijn geen verificatie.
Stel de proxy of backend niet bloot aan andere gebruikers. Voor productie zijn verificatie, een gebruikersspecifieke
storecontext, een route van dezelfde oorsprong `/chatkit` en een geregistreerde publieke `VITE_CHATKIT_API_DOMAIN_KEY`
nodig tijdens het bouwen van de frontend. De browser moet ook toegang hebben tot de OpenAI ChatKit-CDN.

### 5. De toepassing testen

Open `http://localhost:3000` in je browser en probeer deze vragen:

**Zoeken naar werknemers:**
- "Ik ben hier nieuw! Heeft iemand bij Microsoft gewerkt?"
- "Wie heeft ervaring met Azure Functions?"

**Leermiddelen:**
- "Maak een leertraject voor Kubernetes"
- "Welke certificeringen moet ik behalen voor cloudarchitectuur?"

**Hulp bij programmeren:**
- "Help me Python-code te schrijven om verbinding te maken met CosmosDB"
- "Laat zien hoe ik een Azure Function maak"

**Vragen die twee tools omvatten:**
- "Ik begin als cloud engineer. Met wie moet ik contact opnemen en wat moet ik leren?"

## Projectstructuur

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

## De agent en zijn tools

De hosted agent is een **enkele agent** (`DevOnboardingAgent`, gedefinieerd in `hosted-agent/main.py`) die drie onboardingdomeinen afhandelt. In plaats van afzonderlijke subagents te orkestreren, biedt de agent elke mogelijkheid als tool aan (of vertrouwt hij rechtstreeks op het model):

| Mogelijkheid | Afhandeling | Tool |
|-----------|------------------|------|
| **Werknemers zoeken en contacten leggen** | Door Foundry gehoste File Search op basis van de vector store van de werknemersdirectory | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Leren en trainingen** | Microsoft Learn MCP-server (gehoste MCP-tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Hulp bij programmeren** | Afgehandeld door het `gpt-5.1` model zelf — geen externe tool | — |

De agent wordt gemaakt met `Agent(client=client, ...)` en uitgevoerd op poort 8088 met
`ResponsesHostServer(agent).run()`. De hostadapter verwerkt de Responses-geschiedenis; de interne model
client slaat niet ook nog een dubbel transcript op.

> **Ontwerpnotitie.** In eerdere versies van deze les werd gebruikgemaakt van een `HandoffBuilder` workflow met meerdere agents (Triage → specialisten). De geleverde agent is één agent die tools gebruikt; die is eenvoudiger te implementeren en te begrijpen voor vraag-en-antwoordscenario's rond onboarding. Zie les 2 en les 3 voor voorbeelden van orkestratie met meerdere agents en overdrachten.

## De hosted agent testen (CI-poort)

Een hosted agent 'succesvol' implementeren bewijst alleen dat het besturingsvlak de
definitie heeft geaccepteerd — het **bewijst** niet dat de agent daadwerkelijk antwoord geeft. Een ontbrekende afhankelijkheid,
onjuiste modelroutering of verlopen verbinding kan ervoor zorgen dat de agent wel actief lijkt, maar niet reageert.

Deze les bevat een eenvoudige **rooktest** als snelle, goedkope controle na de implementatie
. De test gebruikt de [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action om prompts via POST naar het Foundry **Responses** eindpunt van de agent te sturen
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
en beweringen over de geretourneerde tekst te controleren. Zo worden defecte implementaties, problemen met verificatie,
afwijkingen in systeemprompts en problemen met threading binnen enkele seconden opgespoord.

> Rooktests zijn **geen** vervanging voor de volledige evaluaties in
> [les 3](../lesson-3-agent-evals/README.md) — ze vormen een aanvulling. Rooktests
> beantwoorden de vraag: *"is de agent bereikbaar, reageert hij en voldoet hij aan basale promptverwachtingen?"*;
> evaluaties beantwoorden de vraag: *"hoe goed is het antwoord?"*. Voer de goedkope controle uit bij elke implementatie.

### Wat wordt getest

De catalogus staat in [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
en test de drie domeinen van de agent, naast promptnaleving en communicatie over meerdere beurten:

| Test | Wat wordt gecontroleerd |
|------|------------------|
| `reachability` | De agent reageert met niet-lege tekst die binnen het onderwerp blijft |
| `employee-search` | Het File Search-domein geeft een bruikbare `200` (reactie die afhankelijk is van gegevens) |
| `learning-path` | Het leerdomein herhaalt het onderwerp en geeft een antwoord in de vorm van een leertraject |
| `coding-assistance` | Het programmeerdomein geeft een Python-antwoord in de vorm van code |
| `prompt-adherence-offtopic` | Het antwoord bevat geen specifieke termen voor cakerecepten; dit is een benadering, geen kwaliteitsevaluatie |
| `threading-turn-1/2` | De gespreksstatus blijft behouden tussen beurten via `previous_response_id` |

### Uitvoeren in CI

De [validatieworkflow voor de Foundry-cursus](../../../.github/workflows/smoke-test-hosted-agent.yml)
controleert Python-gedrag, frontendbuilds, implementatiepakketten en documentatie zonder een Azure
account. Zie [De voorbeelden valideren](../README.md#validate-the-samples) voor de lokale opdrachten.
De rooktest met verbinding naar Azure staat hier los van: kies in Actions **Foundry-cursusvalidatie → Workflow uitvoeren
workflow** op `main`, selecteer `hosted` en geef een bestaande agent op. De test verstuurt prompts waaraan kosten verbonden zijn;
er worden geen resources geïmplementeerd.

Configureer de volgende repository- **variabelen** en **geheimen** voor de rooktesttaak:

| Type | Naam | Waarde |
|------|------|-------|
| Variabele | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabele | `HOSTED_AGENT_NAME` | Naam van de geïmplementeerde agent (bijv. `dev-onboarding` — moet overeenkomen met je implementatie) |
| Geheim | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-federatieve identiteit voor `azure/login` |

De identiteit van de runner heeft de rol **Foundry User** nodig op het niveau van de **Foundry-projectscope** voor de Responses- en gespreksbewerkingen van dit
voorbeeld. Deze rol heette eerder **Azure AI User**;
de rol-id is ongewijzigd. Gebruik de rol-id tijdens de overgang naar de nieuwe naam:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Lokaal uitvoeren

Je kunt dezelfde catalogus uitvoeren voordat je wijzigingen pusht. Haal een dataplane-token op met de scope
`https://ai.azure.com/` en wijs de runner naar je implementatie:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Afsluitcodes: `0` alles geslaagd, `1` een bewering is mislukt, `2` fout van de runner (ongeldige catalogus / token).

## Wat is gevalideerd

Gecontroleerd op 10 december 2026 met een tijdelijk Microsoft Foundry-project met een `gpt-5.1` implementatie.

| Stap | Resultaat |
|------|--------|
| `setup_vector_store.py` wacht tot het indexeren is voltooid; daarna beantwoordt de agent vragen over de werknemersdirectory | Live uitgevoerd |
| Hosted agent lokaal uitgevoerd: onderbouwd directoryantwoord en programmeerantwoord | Live uitgevoerd |
| Bronimplementatie van optie A, `show`, `doctor`, twee aanroepen in één sessie die de eerste beurt ophalen | Live uitgevoerd met een eerdere build van de `azure.ai.agents` extensie (beta.22) en opnieuw met `azd` 1.40.2 en `azure.ai.agents` 1.3.1 |
| Rooktestgevallen in `hosted-agent/tests/smoke-tests.json` tegen de geïmplementeerde agent | De eerste uitvoering slaagde voor 6 van de 7 tests omdat de agent een verzoek buiten het onderwerp beantwoordde. De scope-instructies in `main.py` werden aangescherpt; bij de nieuwe uitvoering slaagden vervolgens alle 7 tests op beide toolchains. |
| ChatKit-backend tegen de geïmplementeerde agent: gestreamd antwoord, gesprek opnieuw afspelen na een herstart | Alleen live uitgevoerd met de eerdere extensieversie. De frontend is gebouwd, maar niet via een browser getest |
| `azd ai agent delete --force` | Live uitgevoerd; de agent en de versies ervan zijn verwijderd |
| Offlinetests (`hosted-agent` 2, `chatkit-server` 4), containerbuild en `/readiness` probe | Tests en containerbuild slagen lokaal; `/readiness` geeft HTTP 200 en de Docker-statuscontrole slaagt. Dit is ingesteld als CI-controles voor pull requests; de herschreven workflow is nog niet op GitHub uitgevoerd |

**Niet uitgevoerd:** Optie B (`deploy.py` de afbeelding naar je eigen register pushen en registreren), de
handmatige smoke-testtaak in GitHub Actions en de containerbuild van de door GitHub gehoste CI.

## Probleemoplossing

### Agent reageert niet
- Controleer of de gehoste agent is geïmplementeerd en actief is in Microsoft Foundry
- Controleer of `HOSTED_AGENT_NAME` overeenkomt met je implementatie en of een releaseversie **actief is**

### Fouten in de vectorstore
- Zorg dat `VECTOR_STORE_ID` correct is ingesteld
- Controleer of de vectorstore de werknemersgegevens bevat

### Verificatiefouten
- Voer `az login` uit om de referenties te vernieuwen
- Zorg dat je toegang hebt tot het Microsoft Foundry-project

## Resources

- [Gehoste agents van Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Zelfgehoste voorbeelden van OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub Action voor AI-smoketests](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoketest van Microsoft Foundry-agents met GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Overzicht van Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptagents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [De Microsoft Copilot-harnas gebruiken met promptagents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Aankondiging van het Microsoft Copilot-harnas en de veerkracht van gehoste agents](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents aangedreven door het Microsoft Copilot-harnas in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Declaratieve agents en agents met een aangepaste engine vergelijken voor Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integratie van Microsoft Agent Framework met Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Op rollen gebaseerd toegangsbeheer in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Volgende stappen

Voor een **speciaal toegewezen testagent**, voer `azd ai agent show --output json` uit in de geïnitialiseerde kopie
en bevestig de naam voordat je `azd ai agent delete --force`uitvoert. Hiermee verwijder je **alle versies**
en beëindig je de sessies van de agent. Verwijder eventuele testgesprekken, de employee-directory-
vectorstore **en het afzonderlijk geüploade bronbestand** alleen als je deze voor deze oefening hebt aangemaakt.
Verwijder eventuele afbeeldingen die je hebt aangemaakt. Verwijder een speciaal toegewezen lab-
resourcegroep alleen nadat je hebt bevestigd dat deze geen gedeelde projecten, modellen of gegevens bevat. Stop de
lokale servers en verwijder `chatkit-server/chatkit_onboarding.db` als je het transcript niet meer nodig hebt.

Je agent draait op infrastructuur die door Microsoft wordt beheerd. Wil je deze inzetten voor bedrijfsproductie —
en bepalen waar de gegevens worden opgeslagen (soevereiniteit van gegevens, privénetwerken, je eigen Azure-
Cosmos DB / Storage / AI Search) en het beheer van de tools — ga dan verder met
**[Les 5: Gehoste agents voor productie](../lesson-5-hosted-agents-production/README.md)**, waarin
het cruciale verschil wordt uitgelegd tussen **Hosted Agents** en **Capability Hosts**.

Zodra de agent is geïmplementeerd, kun je deze ook [volgens een schema uitvoeren met routines](../lesson-10-routines/README.md)
(preview) en [in productie bewaken](../lesson-12-production-monitoring/README.md).
Zie voor het afschermen van wijzigingen met smoketests en evaluaties en het vervolgens promoveren van een geteste versie
[Les 13: CI/CD voor agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->