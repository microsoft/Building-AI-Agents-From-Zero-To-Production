# Lektion 4: Udrulning af agenter med Microsoft Foundry Hosted Agents + ChatKit

Denne lektion viser, hvordan du udruller en agent, der bruger værktøjer, til Microsoft Foundry som en hostet agent og opretter en ChatKit-baseret frontend, der kan interagere med den.

## Arkitektur

Den hostede agent er en **enkelt `DevOnboardingAgent`** (der kører på `gpt-5.1`) som besvarer spørgsmål om introduktion af udviklere ved hjælp af to hostede værktøjer: et **filsøgnings** værktøj over vektorlageret med medarbejderfortegnelsen og værktøjet **Microsoft Learn MCP** En React-frontend med ChatKit kommunikerer med en FastAPI-backend, som kalder agenten via Foundrys **Responses API**.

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
   (North Central US er eksemplet i kurset; tjek [den aktuelle tilgængelighed](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** godkendt (`az login`)
3. **Azure Developer CLI** (`azd`) med Microsoft Foundry-udvidelsen til den anbefalede udrulning
4. **Python 3.13** til det hostede runtime-miljø (ChatKit understøtter også Python 3.12), og **Node.js 22.12+** til Vite
5. En `gpt-5.1` udrulning og et vektorlager med medarbejderfortegnelsen **i det samme projekt**. Brug [kursets opsætningsscript til vektorlageret](../../../setup_vector_store.py) hvis det er nødvendigt.
6. Rollen **Foundry Project Manager** til udrulning samt passende model- og værktøjsadgang for agentens identitet. Se [tilladelser for hostede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hurtig start

> **Hvorfor en hostet agent?** En promptagent lader Foundry køre en konfiguration af modellen, instruktioner
> og understøttede værktøjer; en hostet agent kører din egen kode og dit eget framework.
> Dette kursus bevarer ejerskabet over orkestrering med Microsoft Agent Framework, afhængigheder og fremtidige
> overdragelser, mens Foundry står for hosting.
> Udrulningen nedenfor begynder med en enkelt agent til introduktion, der bruger værktøjer, ikke den fulde multiagent
> arbejdsgang fra lektion 2–3.
> Læs igen [Valg af agenttype i lektion 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> før du vælger et runtime-miljø til dit eget scenarie.

### 1. Konfigurer miljøvariabler

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Udrul den hostede agent

**Mulighed A: Udrul kildekoden med `azd` (anbefalet; Docker eller et register er ikke nødvendigt).** Start i
`lesson-4-agentdeployment`. Manifestet bruger det eksisterende projekt og den eksisterende model; klargør ikke
et nyt projekt kun for at køre dette eksempel. Med `azd` 1.40.2 og `azure.ai.agents` 1.3.1
udvidelsen vælger en ikke-interaktiv Python-stilladsopsætning som standard kodeudrulning. Her har skabelonen
allerede valgt den: `codeConfiguration` angiver Python 3.13 og `main.py`. `azd deploy` overfører
kildekode til en fjernkompilering; den **bygger** ikke den tilstødende Dockerfile. Tjenestens
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) udelukker det virtuelle miljø, `.env` filer og
andre lokale artefakter fra overførslen. Udrulninger og kald kan medføre omkostninger.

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

Brug en ny målmappesti til `init`; kør senere `azd` kommandoer, og foretag agentændringer i den
initialiserede kopi. Brug projektets **ressource-id** til `--project-id`, ikke dets HTTPS API-slutpunkt.
Udrulningen læser `azd` miljøet, **ikke** din lektion `.env`. Foundry indsætter `FOUNDRY_PROJECT_ENDPOINT`;
manifestet angiver model- og vektorlager-værdierne. Vent, indtil din version viser status
**aktiv**, og angiv derefter `HOSTED_AGENT_NAME` i lektionen `.env` til **navnet på den udrullede agent**
fra `show`. Hvis du genbruger en andens agentnavn, opretter du en version af vedkommendes agent.
Se [Betjening af en udrullet hostet
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Se [hosting med Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Mulighed B: Registrer din egen Linux-container.** Brug et eksisterende register. Du skal have adgang til at pushe
og den administrerede identitet for Foundry-projektet skal have **AcrPull** (eller **Container Registry Repository
Reader** på et ABAC-aktiveret register). Se [containerkrav og tilladelser](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Angiv `IMAGE_URI` i lektionen `.env` til registrets loginserver, lager og et entydigt tag.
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

klargør Foundry automatisk hver registreret version. Den valgfrie [Bicep-skabelon til registeret](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
opretter kun et ACR og en ressourcegruppe; den konfigurerer ikke Foundry eller tildeler registerroller.

<a id="3-start-the-chatkit-backend"></a>

### 3. Start ChatKit-backenden

I en **ny terminal i rodmappen til projektarkivet**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Serveren indlæser `../.env`. Besøg `http://127.0.0.1:8001/health` for at kontrollere, at den lokale tjeneste er klar
uden at kalde Foundry. Den bruger din udvikleridentitet og agentens navngivne standardudgivelse
når du sender en besked. ChatKit gemmer sin egen lokale SQLite-samtalehistorik og sender de seneste beskeder
med hver tur.

### 4. Start ChatKit-frontend'en

I en anden **ny terminal i rodmappen til projektarkivet**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Åbn `http://localhost:3000`. Vite videresender `/chatkit` til `127.0.0.1:8001`; hvis du ændrer
backendens port, skal du angive `BACKEND_URL` når du starter Vite. Begge servere er **lokale demonstrationer for én bruger**.
Backenden accepterer kun `/chatkit` anmodninger fra den præcise browseroprindelse
`http://localhost:3000` med en `application/json` indholdstype. Anmodninger, hvor Origin mangler, er
`null`eller er anderledes, afvises, herunder API-kald fra kommandolinjen uden en oprindelse.
Disse kontroller af browseranmodninger er ikke godkendelse.
Eksponér ikke proxyen eller backenden for andre brugere. Produktionsbrug kræver godkendelse, en brugerspecifik
lagerkontekst, en rute med samme oprindelse `/chatkit` og en registreret offentlig `VITE_CHATKIT_API_DOMAIN_KEY`
ved frontendens byggetidspunkt. Browseren skal også have adgang til OpenAI ChatKit CDN.

### 5. Test applikationen

Åbn `http://localhost:3000` i din browser, og prøv disse forespørgsler:

**Medarbejdersøgning:**
- "Jeg er ny her! Har nogen arbejdet hos Microsoft?"
- "Hvem har erfaring med Azure Functions?"

**Læringsressourcer:**
- "Lav en læringssti for Kubernetes"
- "Hvilke certificeringer bør jeg tage inden for cloudarkitektur?"

**Hjælp til kodning:**
- "Hjælp mig med at skrive Python-kode til at oprette forbindelse til CosmosDB"
- "Vis mig, hvordan jeg opretter en Azure Function"

**Spørgsmål, der omfatter to værktøjer:**
- "Jeg starter som cloudtekniker. Hvem bør jeg tage kontakt til, og hvad bør jeg lære?"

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

Den hostede agent er en **enkelt agent** (`DevOnboardingAgent`, defineret i `hosted-agent/main.py`) , der håndterer tre introduktionsområder. I stedet for at orkestrere separate underagenter stiller den hver funktion til rådighed som et værktøj (eller lader modellen håndtere det direkte):

| Funktion | Håndtering | Værktøj |
|-----------|------------------|------|
| **Medarbejdersøgning og kontakter** | Foundry-hostet filsøgning over vektorlageret med medarbejderfortegnelsen | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Læring og uddannelse** | Microsoft Learn MCP-server (hostet MCP-værktøj) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodeassistance** | Håndteres direkte af `gpt-5.1` modellen — intet eksternt værktøj | — |

Agenten oprettes med `Agent(client=client, ...)` og kører på port 8088 med
`ResponsesHostServer(agent).run()`. Værtsadapteren håndterer historikken i Responses; den indre model
klient gemmer ikke også en kopi af samtalehistorikken.

> **Designbemærkning.** Tidligere udkast til denne lektion brugte en `HandoffBuilder` multiagent-arbejdsgang (Triage → specialister). Den leverede agent er en enkelt agent, der bruger værktøjer, hvilket er enklere at udrulle og forstå til spørgsmål og svar om introduktion. Se lektion 2 og lektion 3 for et eksempel på multiagentorkestrering og overdragelser.

<a id="smoke-testing-the-hosted-agent-ci-gate"></a>

## Røgt test af den hostede agent (CI-gate)

En vellykket udrulning af en hostet agent beviser kun, at kontrolplanet accepterede
definitionen — den beviser **ikke** at agenten rent faktisk svarer. En manglende afhængighed,
forkert modelrouting eller en udløbet forbindelse kan efterlade en agent, der ser ud til at være i orden, men er tavs.

Denne lektion indeholder en letvægts **røgtest** , der fungerer som en hurtig og billig kontrol efter udrulning
. Den bruger [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action til at sende POST-prompter til agentens Foundry **Responses** slutpunkt
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
og kontrollere den returnerede tekst. Den fanger ødelagte udrulninger, regressioner i godkendelse,
afvigelser i systemprompten og problemer med trådning på få sekunder.

> Røgtests er **ikke** en erstatning for de fulde evalueringer i
> [lektion 3](../lesson-3-agent-evals/README.md) — de supplerer dem. Røgtests
> besvarer spørgsmålet *"om agenten kan nås, svarer og følger grundlæggende forventninger til prompten?"*;
> evalueringer besvarer spørgsmålet *"om hvor godt svaret er?"*. Kør den billige kontrol ved hver udrulning.

### Hvad testes

Kataloget findes i [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
og tester agentens tre områder samt promptoverholdelse og samtaletrådning over flere ture:

| Test | Hvad den kontrollerer |
|------|------------------|
| `reachability` | Agenten svarer med ikke-tom tekst, der holder sig til emnet |
| `employee-search` | Filsøgningsområdet returnerer et sundt `200` (svar afhænger af data) |
| `learning-path` | Læringsområdet gentager emnet og giver et svar i form af en læringssti |
| `coding-assistance` | Kodeområdet returnerer et Python-svar, der ligner kode |
| `prompt-adherence-offtopic` | Svaret undgår specifikke termer fra kageopskrifter; dette er en stedfortræder, ikke en kvalitetsvurdering |
| `threading-turn-1/2` | Samtaletilstanden bevares på tværs af ture via `previous_response_id` |

### Kør den i CI

Den [valideringsarbejdsgang for Foundry-kurset](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontrollerer Python-adfærd, frontend-builds, udrulningspakning og dokumentation uden en Azure
konto. Se [Valider eksemplerne](../README.md#validate-the-samples) for de lokale kommandoer.
Den Azure-tilsluttede røgtest er separat: Vælg **Validering af Foundry-kurset → Kør
arbejdsgang** i `main`, vælg `hosted` og peg den mod en eksisterende agent. Den sender prompts, der faktureres;
den udruller ikke ressourcer.

Konfigurer disse **variabler** og **hemmeligheder** i projektarkivet til røgtestjobbet:

| Type | Navn | Værdi |
|------|------|-------|
| Variabel | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabel | `HOSTED_AGENT_NAME` | Navnet på den udrullede agent (f.eks. `dev-onboarding` — skal svare til din udrulning) |
| Hemmelighed | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-fødereret identitet til `azure/login` |

Runner-identiteten skal have rollen **Foundry User** på **Foundry-projektets omfang** til denne
Responses- og samtalehandling i eksemplet. Denne rolle hed tidligere **Azure AI User**;
dens rolle-id er uændret. Brug rolle-id'et under omdøbningen:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kør den lokalt

Du kan køre det samme katalog, før du pusher. Hent et dataplatformtoken med omfang til
`https://ai.azure.com/` og peg runneren mod din udrulning:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Afslutningskoder: `0` alle bestået, `1` en påstandstest mislykkedes, `2` runnerfejl (forkert katalog / token).

## Hvad der er valideret

Kontrolleret den 10. december 2026 mod et midlertidigt Microsoft Foundry-projekt med en `gpt-5.1` udrulning.

| Trin | Resultat |
|------|--------|
| `setup_vector_store.py` venter på indeksering, hvorefter agenten besvarer spørgsmål om medarbejderfortegnelsen | Kør live |
| Kørsel af hostet agent lokalt: forankret svar fra fortegnelsen og et kodesvar | Kør live |
| Kildeudrulning med mulighed A, `show`, `doctor`, to kald i én session, der genkalder den første tur | Kør live med en tidligere build af `azure.ai.agents` udvidelsen (beta.22) og igen med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 |
| Røgtesttilfælde i `hosted-agent/tests/smoke-tests.json` mod den udrullede agent | Den første kørsel bestod 6 ud af 7, fordi agenten besvarede en forespørgsel uden for emnet. Omfangsinstruktionerne i `main.py` blev skærpet, og gentagelsen bestod derefter 7 ud af 7 på begge værktøjskæder |
| ChatKit-backend mod den udrullede agent: streamet svar, genafspilning af samtale efter en genstart | Kør live kun med den tidligere udgave af udvidelsen. Frontenden blev bygget, men ikke afprøvet i en browser |
| `azd ai agent delete --force` | Kør live; agenten og dens versioner blev fjernet |
| Offline-tests (`hosted-agent` 2, `chatkit-server` 4), containerbygning og `/readiness` testprobe | Tests og containerbygning består lokalt; `/readiness` returnerer HTTP 200, og Docker-tilstandskontrollen består. Disse er konfigureret som CI-kontroller for pull requests; den omskrevne arbejdsgang er endnu ikke kørt på GitHub |

**Ikke kørt:** Mulighed B (`deploy.py` at sende til dit eget containerregister og registrere containerafbildningen), det
manuelle GitHub Actions-smoketestjob og containerbygningen i GitHub-hosted CI.

## Fejlfinding

### Agenten svarer ikke
- Kontrollér, at den hostede agent er udrullet og kører i Microsoft Foundry
- Kontrollér, at `HOSTED_AGENT_NAME` stemmer overens med din udrulning, og at en udgivelsesversion er **aktiv**

### Fejl i vektorlageret
- Sørg for, at `VECTOR_STORE_ID` er angivet korrekt
- Kontrollér, at vektorlageret indeholder medarbejderdataene

### Godkendelsesfejl
- Kør `az login` for at opdatere legitimationsoplysningerne
- Sørg for, at du har adgang til Microsoft Foundry-projektet

## Ressourcer

- [Microsoft Foundry-hostede agenter](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Eksempler på selvhostet OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoketest af Microsoft Foundry-agenter med GitHub Actions (blogindlæg)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Oversigt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Brug Microsoft Copilot-harnessen med prompt-agenter (forhåndsvisning)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Meddelelse om Microsoft Copilot-harnessen og robusthed for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet af Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med brugerdefineret motor til Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integration af Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebaseret adgangskontrol i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Næste trin

For en **dedikeret testagent**, kør `azd ai agent show --output json` i den initialiserede kopi
og bekræft navnet, før du kører `azd ai agent delete --force`. Dette sletter **alle versioner**
og afslutter agentens sessioner. Fjern eventuelle testsamtaler, medarbejderkatalogets
vektorlager **og dets separat uploadede kildefil** kun hvis du oprettede dem til denne øvelse.
Fjern eventuelle afbildninger, du har oprettet. Slet kun en dedikeret laboratorie-
ressourcegruppe, når du har bekræftet, at den ikke indeholder delte projekter, modeller eller data. Stop de
lokale servere, og slet `chatkit-server/chatkit_onboarding.db` hvis du ikke længere har brug for dens transskription.

Din agent kører på infrastruktur, der administreres af Microsoft. Hvis du vil bruge den i virksomhedsproduktion —
og kontrollere, hvor dens data befinder sig (datasuverænitet, privat netværk, medbring din egen Azure
Cosmos DB / Storage / AI Search) og styre dens værktøjer — kan du fortsætte til
**[Lektion 5: Hostede agenter i produktion](../lesson-5-hosted-agents-production/README.md)**, som
forklarer den afgørende forskel mellem **Hosted Agents** og **Capability Hosts**.

Når agenten er udrullet, kan du også [køre den efter en tidsplan med rutiner](../lesson-10-routines/README.md)
(forhåndsvisning) og [overvåge den i produktion](../lesson-12-production-monitoring/README.md).
Hvis du vil bruge smoketests og evalueringer til at kontrollere ændringer og derefter udrulle en testet version, kan du se
[Lektion 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->