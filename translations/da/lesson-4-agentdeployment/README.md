# Lektion 4: Agentimplementering med Microsoft Foundry Hosted Agents + ChatKit

Denne lektion viser, hvordan du implementerer en agent, der bruger værktøjer, i Microsoft Foundry som en hostet agent og opretter en ChatKit-baseret frontend, der kan bruges til at interagere med den.

## Arkitektur

Den hostede agent er en **enkelt `DevOnboardingAgent`** (der kører på `gpt-5.1`) og besvarer spørgsmål om onboarding af udviklere ved hjælp af to hostede værktøjer: et **File Search** -værktøj i vektorlageret med medarbejderfortegnelsen og værktøjet **Microsoft Learn MCP** . En ChatKit-frontend i React kommunikerer med en FastAPI-backend, som kalder agenten via Foundry **Responses API**.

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

## Forudsætninger

1. **Microsoft Foundry-projekt** i en region, der understøtter hostede agenter og de værktøjer, du bruger
   (North Central US bruges som eksempel på kurset. Kontrollér [den aktuelle tilgængelighed](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** godkendt (`az login`)
3. **Azure Developer CLI** (`azd`) med Microsoft Foundry-udvidelsen til den anbefalede implementering
4. **Python 3.13** til det hostede runtime-miljø (ChatKit understøtter også Python 3.12), og **Node.js 22.12+** til Vite
5. En `gpt-5.1` implementering og et vektorlager med medarbejderfortegnelsen **i samme projekt**. Brug [kursets opsætningsscript til vektorlageret](../../../setup_vector_store.py) hvis det er nødvendigt.
6. Rollen **Foundry Project Manager** til implementering samt passende model- og værktøjsadgang for agentens identitet. Se [tilladelser for hostede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hurtig start

> **Hvorfor en hostet agent??** En prompt-agent lader Foundry køre en konfiguration af model, instruktioner
> og understøttede værktøjer. En hostet agent kører din egen kode og dit eget framework.
> På dette kursus bevarer du kontrollen over orkestrering med Microsoft Agent Framework, afhængigheder og fremtidige
> overdragelser, mens Foundry står for hosting.
> Implementeringen nedenfor starter med én agent til onboarding, der bruger værktøjer, ikke den fulde fleragent
> arbejdsgang fra lektion 2–3.
> Læs igen [Valg af agenttype i lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> før du vælger et runtime-miljø til dit eget scenarie.

### 1. Konfigurer miljøvariabler

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Implementer den hostede agent

**Mulighed A: Implementer kildekode med `azd` (anbefales; Docker eller et containerregister er ikke nødvendigt).** Start i
`lesson-4-agentdeployment`. Manifestet bruger det eksisterende projekt og den eksisterende model. Opret ikke
et nyt projekt bare for at køre dette eksempel. Med `azd` 1.40.2 og `azure.ai.agents` 1.3.1
udvidelsen bruger et ikke-interaktivt Python-skelet som standard kodeimplementering. Her har skabelonen allerede valgt denne metode:
angiver Python 3.13 og `codeConfiguration` overfører `main.py`. `azd deploy` kildekoden til et eksternt build. Den
angiver ikke, at **den tilstødende Dockerfile skal** bygges. Tjenestens
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) udelader det virtuelle miljø, `.env` filer
og andre lokale artefakter fra overførslen. Implementeringer og kald kan medføre omkostninger.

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

Brug en ny målkatalog til `init`. Kør senere `azd` kommandoer, og foretag ændringer i agenten i den
initialiserede kopi. Brug projektets **ressource-id** til `--project-id`, ikke dets HTTPS API-slutpunkt.
Implementeringen læser `azd` miljøet, **ikke** din lektion `.env`. Foundry indsætter `FOUNDRY_PROJECT_ENDPOINT`;
. Manifestet angiver model- og vektorlager-værdierne. Vent, indtil din version viser status
**aktiv**, og angiv derefter `HOSTED_AGENT_NAME` i lektionen `.env` til det **implementerede agentnavn**
fra `show`. Hvis du genbruger en andens agentnavn, opretter du en version af vedkommendes agent.
Se [Drift af en implementeret hostet
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Se også [hosting med Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Mulighed B: Registrer din egen Linux-container.** Brug et eksisterende register. Du skal have adgang til at pushe
og den administrerede identitet for Foundry-projektet skal have **AcrPull** (eller **Container Registry Repository
Reader** på et ABAC-aktiveret register). Se [containerkrav og tilladelser](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Angiv `IMAGE_URI` i lektionen `.env` til registerets loginserver, repository og et unikt tag.
Fra `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

klargør Foundry automatisk hver registreret version. Den valgfri [Bicep-fil til registeret](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
opretter kun et ACR og en ressourcegruppe. Den konfigurerer ikke Foundry eller tildeler registerroller.

### 3. Start ChatKit-backendenden

I en **ny terminal i repositoryets rod**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Indlæser serveren `../.env`. Gå til `http://127.0.0.1:8001/health` for at kontrollere, at den lokale tjeneste er klar
uden at kalde Foundry. Når du sender en meddelelse, bruger den din udvikleridentitet og standardversionen af den navngivne agent
. ChatKit gemmer sin egen lokale samtalehistorik i SQLite og sender de seneste meddelelser
med hver tur.

### 4. Start ChatKit-frontendenden

I en anden **ny terminal i repositoryets rod**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Åbn `http://localhost:3000`. Vite videresender anmodninger `/chatkit` til `127.0.0.1:8001`. Hvis du ændrer
backendporten, skal du angive `BACKEND_URL` når du starter Vite. Begge servere er **lokale demoer for én bruger**.
Eksponér ikke proxyen eller backendenden for andre brugere. Produktion kræver godkendelse, en brugerspecifik
lagerkontekst, en route med samme oprindelse `/chatkit` og en registreret offentlig `VITE_CHATKIT_API_DOMAIN_KEY`
ved byggetidspunktet for frontendenden. Browseren skal også have adgang til OpenAI ChatKit CDN.

### 5. Test programmet

Åbn `http://localhost:3000` i din browser, og prøv følgende forespørgsler:

**Medarbejdersøgning:**
- "Jeg er ny her! Har nogen arbejdet hos Microsoft?"
- "Hvem har erfaring med Azure Functions?"

**Læringsressourcer:**
- "Opret en læringssti for Kubernetes"
- "Hvilke certificeringer bør jeg tage inden for cloudarkitektur?"

**Hjælp til kodning:**
- "Hjælp mig med at skrive Python-kode til at oprette forbindelse til CosmosDB"
- "Vis mig, hvordan jeg opretter en Azure Function"

**Spørgsmål, der omfatter to værktøjer:**
- "Jeg begynder som cloudingeniør. Hvem bør jeg kontakte, og hvad bør jeg lære?"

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

## Agenten og dens værktøjer

Den hostede agent er en **enkelt agent** (`DevOnboardingAgent`, defineret i `hosted-agent/main.py`) , som håndterer tre onboardingområder. I stedet for at orkestrere separate underagenter stiller den hver funktion til rådighed som et værktøj (eller lader modellen håndtere den direkte):

| Funktion | Sådan håndteres det | Værktøj |
|-----------|------------------|------|
| **Medarbejdersøgning og kontakter** | Foundry-hostet File Search i vektorlageret med medarbejderfortegnelsen | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Læring og træning** | Microsoft Learn MCP-server (hostet MCP-værktøj) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodingshjælp** | Håndteres direkte af `gpt-5.1` modellen — intet eksternt værktøj | — |

Agenten oprettes med `Agent(client=client, ...)` og serveres på port 8088 med
`ResponsesHostServer(agent).run()`. Værtsadapteren håndterer historikken i Responses API; den indre model
klient gemmer ikke også en dubleret samtalehistorik.

> **Designtip.** Tidligere udkast til denne lektion brugte en `HandoffBuilder` fleragentarbejdsgang (Triage → specialister). Den udgivne agent er én agent, der bruger værktøjer, hvilket er enklere at implementere og ræsonnere over i forbindelse med spørgsmål og svar om onboarding. Se lektion 2 og lektion 3 for eksempler på orkestrering og overdragelser mellem flere agenter.

## Røgt test af den hostede agent (CI-kontrol)

En vellykket implementering af en hostet agent beviser kun, at kontrolplanet har accepteret
definitionen. Den **beviser ikke,** at agenten faktisk svarer. En manglende afhængighed,
forkert modelrouting eller en udløbet forbindelse kan betyde, at agenten ser ud til at være klar, men ikke svarer.

Denne lektion indeholder en letvægts **røgtest** som fungerer som en hurtig og billig kontrol efter implementering
. Den bruger handlingen [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
fra GitHub til at sende POST-anmodninger med prompter til agentens Foundry **Responses** slutpunkt
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
og kontrollere den returnerede tekst. Den opdager ødelagte implementeringer, godkendelsesregressioner,
afvigelser i systemprompten og problemer med trådhåndtering på få sekunder.

> Røgtest er **ikke** en erstatning for de fulde evalueringer i
> [lektion 3](../lesson-3-agent-evals/README.md) — de er et supplement. Røgtest
> besvarer spørgsmålet *"om agenten kan nås, svarer og følger grundlæggende forventninger til prompten?"*;
> . Evalueringer besvarer spørgsmålet *"om, hvor godt svaret er?"*. . Kør den billige kontrol ved hver implementering.

### Hvad testes

Kataloget findes i [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
og afprøver agentens tre domæner samt overholdelse af prompter og håndtering af flere ture:

| Test | Hvad den bekræfter |
|------|------------------|
| `reachability` | Agenten svarer med ikke-tom tekst, der holder sig til emnet |
| `employee-search` | Søgedomænet returnerer et velfungerende `200` (svar, der afhænger af data) |
| `learning-path` | Læringsdomænet gentager emnet og udarbejder et svar udformet som en læringssti |
| `coding-assistance` | Kodningsdomænet returnerer et Python-svar, der ligner kode |
| `prompt-adherence-offtopic` | Svaret undgår specifikke termer fra kageopskrifter. Dette er en proxy, ikke en kvalitetsvurdering |
| `threading-turn-1/2` | Samtaletilstanden bevares mellem ture via `previous_response_id` |

### Kør den i CI

Workflowen [til validering af Foundry-kurset](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontrollerer Python-funktionalitet, frontend-builds, implementeringspakker og dokumentation uden en Azure
konto. Se [Valider eksemplerne](../README.md#validate-the-samples) for lokale kommandoer.
Den Azure-forbundne røgtest er separat: Vælg **Foundry course validation → Run
workflow** på `main`, vælg `hosted` og angiv en eksisterende agent. Testen sender prompter, der faktureres for.
Den implementerer ikke ressourcer.

Konfigurer følgende repository- **variabler** og **hemmeligheder** til røgtestjobbet:

| Type | Navn | Værdi |
|------|------|-------|
| Variabel | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabel | `HOSTED_AGENT_NAME` | Implementeret agentnavn (f.eks. `dev-onboarding` — skal stemme overens med din implementering) |
| Hemmelighed | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-fødereret identitet til `azure/login` |

Runner-identiteten skal have rollen **Foundry User** på **Foundry-projektets omfang** til denne
eksempels Responses- og samtalehandlinger. Denne rolle hed tidligere **Azure AI User**;
. Rolle-id'et er uændret. Brug rolle-id'et, mens omdøbningen rulles ud:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kør den lokalt

Du kan køre det samme katalog, før du pusher. Hent et dataplannetoken, der er afgrænset til
`https://ai.azure.com/` og peg runneren på din implementering:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Afslutningskoder: `0` alle bestået, `1` en påstand mislykkedes, `2` runnerfejl (ugyldigt katalog / token).

## Hvad der er valideret

Kontrolleret den 10. december 2026 mod et midlertidigt Microsoft Foundry-projekt med en `gpt-5.1` implementering.

| Trin | Resultat |
|------|--------|
| `setup_vector_store.py` venter på indeksering, hvorefter agenten besvarer spørgsmål om medarbejderfortegnelsen | Kørsel live |
| Kørsel af hostet agent lokalt: forankret svar om medarbejderfortegnelsen og et kodningssvar | Kørsel live |
| Implementering af kildekode med mulighed A, `show`, `doctor`, to kald i én session, der husker den første tur | Kørsel live med en tidligere version af `azure.ai.agents` udvidelsen (beta.22) og igen med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 |
| Røgsager i `hosted-agent/tests/smoke-tests.json` mod den implementerede agent | Den første kørsel bestod 6 af 7 test, fordi agenten besvarede en anmodning, der var uden for emnet. Omfangsinstruktionerne i `main.py` blev præciseret, og gentagelsen bestod derefter 7 af 7 test med begge værktøjskæder |
| ChatKit-backend mod den implementerede agent: streamet svar, samtaleafspilning efter genstart | Kørsel live kun med den tidligere version af udvidelsen. Frontendenden blev bygget, men ikke afprøvet i en browser |
| `azd ai agent delete --force` | Kørsel live; agenten og dens versioner blev fjernet |
| Offline-tests (`hosted-agent` 2, `chatkit-server` 4), container-build og `/readiness` probe | Test og container-build består lokalt; `/readiness` returnerer HTTP 200, og Docker-sundhedskontrollen består. Disse er konfigureret som CI-kontroller for pull requests; det omskrevne workflow er endnu ikke kørt på GitHub |

**Ikke kørt:** Mulighed B (`deploy.py` push af imaget til dit eget registry og registrering af imaget), den
manuelle GitHub Actions-smokejob og container-buildet i GitHub-hostet CI.

## Fejlfinding

### Agenten svarer ikke
- Kontrollér, at den hostede agent er installeret og kører i Microsoft Foundry
- Kontrollér, at `HOSTED_AGENT_NAME` stemmer overens med din installation, og at en udgivelsesversion er **aktiv**

### Fejl i vektorbutikken
- Sørg for, at `VECTOR_STORE_ID` er indstillet korrekt
- Kontrollér, at vektorbutikken indeholder medarbejderdataene

### Godkendelsesfejl
- Kør `az login` for at opdatere legitimationsoplysningerne
- Sørg for, at du har adgang til Microsoft Foundry-projektet

## Ressourcer

- [Microsoft Foundry-hostede agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit-eksempler på selvhostede løsninger](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke-test Microsoft Foundry-agenter med GitHub Actions (blogindlæg)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harnessen med prompt-agenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harnessen og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefinerede motorer til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebaseret adgangskontrol i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Næste trin

Hvis du har en **dedikeret testagent**, skal du køre `azd ai agent show --output json` i den initialiserede kopi
og bekræfte navnet før kørsel `azd ai agent delete --force`. Dette sletter **alle versioner**
og afslutter agentens sessioner. Fjern eventuelle testsamtaler, medarbejderkartotekets
vektorbutik **og dens separat uploadede kildefil** kun hvis du oprettede dem til denne øvelse.
Fjern eventuelle billeder, du har oprettet. Slet kun en dedikeret
ressourcegruppe til laboratoriet, når du har bekræftet, at den ikke indeholder delte projekter, modeller eller data. Stop
de lokale servere, og slet `chatkit-server/chatkit_onboarding.db` hvis du ikke længere har brug for dens transskription.

Din agent kører på Microsoft-administreret infrastruktur. Hvis du vil bruge den i produktion i virksomhedsskala —
ved at styre, hvor dens data befinder sig (datasuverænitet, privat netværk og brug af din egen Azure
Cosmos DB / Storage / AI Search) og styre dens værktøjer — kan du fortsætte til
**[Lektion 5: Produktionsklare hostede agenter](../lesson-5-hosted-agents-production/README.md)**, som
forklarer den afgørende forskel mellem **Hosted Agents** og **Capability Hosts**.

Når agenten er installeret, kan du også [køre den efter en tidsplan med rutiner](../lesson-10-routines/README.md)
(forhåndsvisning) og [overvåge den i produktion](../lesson-12-production-monitoring/README.md).
Hvis du vil kontrollere ændringer med smoke-tests og evalueringer og derefter udrulle en testet version, kan du se
[Lektion 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->