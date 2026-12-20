# Leksjon 4: Agentutrulling med Microsoft Foundry Hosted Agents + ChatKit

Denne leksjonen viser hvordan du distribuerer en agent som bruker verktøy, til Microsoft Foundry som en driftet agent, og oppretter en ChatKit-basert frontend for å samhandle med den.

## Arkitektur

Den driftede agenten er en **enkeltstående `DevOnboardingAgent`** (som kjører på `gpt-5.1`) og besvarer spørsmål om introduksjon av utviklere ved hjelp av to driftede verktøy: et **File Search** -verktøy over vektorlageret for ansattkatalogen, og **Microsoft Learn MCP** -verktøyet. En ChatKit React-frontend kommuniserer med en FastAPI-backend, som kaller agenten gjennom Foundrys **Responses API**.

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

## Forutsetninger

1. **Microsoft Foundry-prosjekt** i en region som støtter driftede agenter og verktøyene du bruker
   (North Central US er eksempelet i kurset; sjekk [gjeldende tilgjengelighet](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autentisert (`az login`)
3. **Azure Developer CLI** (`azd`) med Microsoft Foundry-utvidelsen for anbefalt utrulling
4. **Python 3.13** for det driftede kjøremiljøet (ChatKit støtter også Python 3.12), og **Node.js 22.12+** for Vite
5. En `gpt-5.1` utrulling og et vektorlager for ansattkatalogen **i samme prosjekt**. Bruk [oppsettsskriptet for kursets vektorlager](../../../setup_vector_store.py) ved behov.
6. Rollen **Foundry Project Manager** for å distribuere, og nødvendig tilgang til modeller og verktøy for agentens identitet. Se [tillatelser for driftede agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hurtigstart

> **Hvorfor en driftet agent?** En prompt-agent lar Foundry kjøre en konfigurasjon av modellen, instruksjonene
> og støttede verktøy; en driftet agent kjører din egen kode og ditt rammeverk.
> Dette kurset beholder eierskapet til orkestrering med Microsoft Agent Framework, avhengigheter og fremtidige
> overleveringer, mens Foundry håndterer driften.
> Utrullingen nedenfor starter med én introduksjonsagent som bruker verktøy, ikke hele fleragent
> arbeidsflyten fra leksjon 2–3.
> Gå tilbake til [Valg av agenttype i leksjon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> før du velger kjøremiljø for ditt eget scenario.

### 1. Konfigurer miljøvariabler

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Distribuer den driftede agenten

**Alternativ A: Distribuer kildekode med `azd` (anbefalt; Docker eller register er ikke nødvendig).** Start i
`lesson-4-agentdeployment`. Manifestet bruker det eksisterende prosjektet og modellen; ikke klargjør
et nytt prosjekt bare for å kjøre dette eksempelet. Med `azd` 1.40.2 og `azure.ai.agents` 1.3.1
utvidelsen bruker en ikke-interaktiv Python-stillasmal som standard kodeutrulling. Her har malen
allerede valgt dette: `codeConfiguration` angir Python 3.13 og `main.py`. `azd deploy` laster opp
kildekode for et eksternt bygg; den **bygger ikke** den tilhørende Dockerfile. Tjenestens
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) utelater det virtuelle miljøet, `.env` filer og
andre lokale artefakter fra opplastingen. Utrullinger og kall kan medføre kostnader.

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

Bruk en ny målkatalog for `init`; kjør senere `azd` kommandoer og gjør agentendringer i den
initialiserte kopien. Bruk prosjektets **ressurs-ID** for `--project-id`, ikke HTTPS API-endepunktet.
Utrullingen leser `azd` miljøet, **ikke** leksjonen din `.env`. Foundry setter inn `FOUNDRY_PROJECT_ENDPOINT`;
manifestet oppgir modell- og vektorlagerverdiene. Vent til versjonen din viser statusen
**aktiv**, og angi deretter `HOSTED_AGENT_NAME` i leksjonen `.env` som **navnet på den distribuerte agenten**
fra `show`. Hvis du bruker en annens agentnavn, opprettes en versjon av agenten deres.
Se [Drift av en distribuert driftet
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Se [drift med Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Alternativ B: Registrer din egen Linux-beholder.** Bruk et eksisterende register. Du trenger skrivetilgang
og den administrerte identiteten til Foundry-prosjektet trenger **AcrPull** (eller **Container Registry Repository
Reader** på et register med ABAC aktivert). Se [krav til beholdere og tillatelser](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Angi `IMAGE_URI` i leksjonen `.env` til registerets påloggingsserver, repository og en unik tagg.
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

klargjør Foundry hver registrerte versjon automatisk. Den valgfrie [register-Bicep-filen](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
oppretter bare et ACR og en ressursgruppe; den konfigurerer ikke Foundry eller tildeler registerroller.

<a id="3-start-the-chatkit-backend"></a>

### 3. Start ChatKit-backend

I en **ny terminal i repository-roten**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Serveren laster inn `../.env`. Gå til `http://127.0.0.1:8001/health` for å kontrollere lokal beredskap
uten å kalle Foundry. Den bruker utvikleridentiteten din og standardutgaven til den navngitte agenten
når du sender en melding. ChatKit lagrer samtalehistorikken lokalt i sin egen SQLite-database og sender de siste meldingene
med hver samtalerunde.

### 4. Start ChatKit-frontend

I en annen **ny terminal i repository-roten**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Åpne `http://localhost:3000`. Vite videresender forespørsler `/chatkit` til `127.0.0.1:8001`; hvis du endrer
backend-porten, angir du `BACKEND_URL` når du starter Vite. Begge serverne er **lokale demoer for én bruker**.
Backenden godtar `/chatkit` forespørsler bare fra den nøyaktige nettleseropprinnelsen
`http://localhost:3000` med en `application/json` innholdstype. Forespørsler uten Origin,
`null`eller med en annen Origin, avvises, også API-kall fra kommandolinjen uten Origin.
Disse kontrollene av nettleserforespørsler er ikke autentisering.
Ikke eksponer proxyen eller backenden for andre brukere. Produksjonsbruk krever autentisering, en brukerspesifikk
lagerkontekst, en rute med samme opprinnelse `/chatkit` og en registrert offentlig `VITE_CHATKIT_API_DOMAIN_KEY`
ved bygging av frontenden. Nettleseren må også ha tilgang til OpenAI ChatKit CDN.

### 5. Test applikasjonen

Åpne `http://localhost:3000` i nettleseren din, og prøv disse spørsmålene:

**Søk etter ansatte:**
- «Jeg er ny her! Har noen jobbet hos Microsoft?»
- «Hvem har erfaring med Azure Functions?»

**Læringsressurser:**
- «Lag en læringsplan for Kubernetes»
- «Hvilke sertifiseringer bør jeg ta for skyarkitektur?»

**Kodehjelp:**
- «Hjelp meg med å skrive Python-kode for å koble til CosmosDB»
- «Vis meg hvordan jeg oppretter en Azure Function»

**Spørsmål som dekker to verktøy:**
- «Jeg begynner som skyingeniør. Hvem bør jeg ta kontakt med, og hva bør jeg lære?»

## Prosjektstruktur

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

## Agenten og verktøyene dens

Den driftede agenten er en **enkeltstående agent** (`DevOnboardingAgent`, definert i `hosted-agent/main.py`) som håndterer tre introduksjonsområder. I stedet for å orkestrere separate underagenter tilbyr den hver funksjon som et verktøy (eller overlater oppgaven direkte til modellen):

| Funksjon | Hvordan den håndteres | Verktøy |
|-----------|------------------|------|
| **Søk etter ansatte og kontakter** | Foundry File Search driftet over vektorlageret for ansattkatalogen | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Læring og opplæring** | Microsoft Learn MCP-server (driftet MCP-verktøy) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodehjelp** | Håndteres direkte av `gpt-5.1` modellen – ingen eksterne verktøy | — |

Agenten opprettes med `Agent(client=client, ...)` og kjøres på port 8088 med
`ResponsesHostServer(agent).run()`. Vertstilpasningen håndterer Responses-historikken; den indre modell
klienten lagrer ikke også en duplisert samtalehistorikk.

> **Merknad om utformingen.** Tidligere utkast til denne leksjonen brukte en `HandoffBuilder` fleragentarbeidsflyt (Triage → spesialister). Den publiserte agenten er én agent som bruker verktøy, noe som er enklere å distribuere og forstå for spørsmål og svar om introduksjon. Se leksjon 2 og leksjon 3 for et eksempel på fleragentorkestrering og overleveringer.

<a id="smoke-testing-the-hosted-agent-ci-gate"></a>

## Røyktesting av den driftede agenten (CI-kontroll)

At en driftet agent er distribuert «vellykket», viser bare at kontrollplanet godtok
definisjonen – det **beviser ikke** at agenten faktisk svarer. En manglende avhengighet,
feil modellruting eller en utløpt tilkobling kan føre til en agent som ser vellykket ut, men er taus.

Denne leksjonen inneholder en lettvekts **røyktest** som fungerer som en rask og rimelig kontroll etter utrulling
. Den bruker [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub-handlingen til å sende POST-forespørsler med spørsmål til agentens Foundry **Responses** -endepunkt
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
og kontrollere den returnerte teksten. Den oppdager ødelagte utrullinger, regresjoner i autentisering,
avvik i systemprompten og problemer med trådbehandling på sekunder.

> Røyktester er **ikke** en erstatning for de fullstendige evalueringene i
> [leksjon 3](../lesson-3-agent-evals/README.md) – de er et supplement. Røyktester
> besvarer spørsmålet *"om agenten kan nås, svarer og følger grunnleggende forventninger til prompten?"*;
> mens evalueringer besvarer spørsmålet *"om hvor godt svaret er?"*. Kjør den rimelige kontrollen ved hver utrulling.

### Hva testes

Katalogen ligger på [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
og tester agentens tre områder, i tillegg til at den kontrollerer at prompten følges og at flerturnussamtaler fungerer:

| Test | Hva den bekrefter |
|------|------------------|
| `reachability` | Agenten svarer med tekst som ikke er tom og holder seg til temaet |
| `employee-search` | Filsøkeområdet returnerer et velfungerende `200` (svar som avhenger av data) |
| `learning-path` | Læringsområdet gjentar emnet og gir et svar i form av en læringsplan |
| `coding-assistance` | Kodeområdet returnerer et Python-svar som ligner kode |
| `prompt-adherence-offtopic` | Svaret unngår bestemte ord knyttet til kakeoppskrifter; dette er en indirekte kontroll, ikke en kvalitetsvurdering |
| `threading-turn-1/2` | Samtaletilstanden beholdes mellom turene via `previous_response_id` |

### Kjør den i CI

Arbeidsflyten for [validering av Foundry-kurset](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontrollerer Python-funksjonalitet, bygging av frontend, utrullingspakking og dokumentasjon uten en Azure
konto. Se [Valider eksemplene](../README.md#validate-the-samples) for lokale kommandoer.
Den Azure-tilkoblede røyktesten er separat: Velg **Validering av Foundry-kurset → Kjør
arbeidsflyt** i `main`, velg `hosted` og angi en eksisterende agent. Den sender fakturerbare spørsmål;
den distribuerer ikke ressurser.

Konfigurer disse repository- **variablene** og **hemmelighetene** for røyktestjobben:

| Type | Navn | Verdi |
|------|------|-------|
| Variabel | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabel | `HOSTED_AGENT_NAME` | Navnet på distribuert agent (f.eks. `dev-onboarding` — må samsvare med utrullingen din) |
| Hemmelighet | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-føderert identitet for `azure/login` |

Kjøreridentiteten trenger rollen **Foundry User** på **omfanget til Foundry-prosjektet** for denne
Responses- og samtaleoperasjonene i eksempelet. Denne rollen het tidligere **Azure AI User**;
rolle-ID-en er uendret. Bruk rolle-ID-en mens navneendringen rulles ut:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kjør den lokalt

Du kan kjøre den samme katalogen før du sender endringene. Skaff et dataplankart begrenset til
`https://ai.azure.com/` og angi utrullingen din for kjøreren:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Avslutningskoder: `0` alt bestått, `1` en kontroll feilet, `2` feil i kjøreren (ugyldig katalog / token).

## Hva som er validert

Kontrollert 10. desember 2026 mot et midlertidig Microsoft Foundry-prosjekt med en `gpt-5.1` utrulling.

| Trinn | Resultat |
|------|--------|
| `setup_vector_store.py` venter på indeksering, og deretter besvarer agenten spørsmål om ansattkatalogen | Kjørte mot aktiv tjeneste |
| Kjøring av driftet agent lokalt: forankret katalogsvar og et kodesvar | Kjørte mot aktiv tjeneste |
| Kildekodeutrulling med alternativ A, `show`, `doctor`, to kall i én økt som husker første tur | Kjørte mot aktiv tjeneste med en tidligere versjon av `azure.ai.agents` utvidelsen (beta.22) og på nytt med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 |
| Røyktesttilfeller i `hosted-agent/tests/smoke-tests.json` mot den distribuerte agenten | Den første kjøringen besto 6 av 7 fordi agenten svarte på en forespørsel utenfor temaet. Omfangsinstruksjonene i `main.py` ble strammet inn, og den nye kjøringen besto deretter 7 av 7 på begge verktøykjedene |
| ChatKit-backend mot den utrullede agenten: strømmende svar, avspill av samtaler etter omstart | Kjør live bare med den tidligere utvidelsesversjonen. Frontend ble bygget, men ikke kjørt gjennom en nettleser |
| `azd ai agent delete --force` | Kjør live; agenten og versjonene dens ble fjernet |
| Frakoblede tester (`hosted-agent` 2, `chatkit-server` 4), containerbygging og `/readiness` probe | Tester og containerbygging lykkes lokalt; `/readiness` returnerer HTTP 200, og Docker-helsesjekken lykkes. Disse er konfigurert som CI-kontroller for pull-forespørsler; den omskrevne arbeidsflyten har ennå ikke kjørt på GitHub |

**Ikke kjørt:** Alternativ B (`deploy.py` å sende til ditt eget register og registrere avbildningen), den
manuelle GitHub Actions-røyketestjobben og den GitHub-hostede containerbyggingen i CI.

## Feilsøking

### Agenten svarer ikke
- Kontroller at den hostede agenten er distribuert og kjører i Microsoft Foundry
- Kontroller at `HOSTED_AGENT_NAME` samsvarer med distribusjonen din, og at en versjon er **aktiv**

### Feil med vektorbutikken
- Kontroller at `VECTOR_STORE_ID` er riktig angitt
- Kontroller at vektorbutikken inneholder medarbeiderdataene

### Autentiseringsfeil
- Kjør `az login` for å oppdatere legitimasjonen
- Kontroller at du har tilgang til Microsoft Foundry-prosjektet

## Ressurser

- [Hostede agenter i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Eksempler på selvhostet OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Røyketest av Microsoft Foundry-agenter med GitHub Actions (blogginnlegg)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring om Microsoft Copilot-harnessen og robusthet for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med egendefinert motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrasjon mellom Microsoft Agent Framework og Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebasert tilgangskontroll i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Neste trinn

For en **dedikert testagent**, kjør `azd ai agent show --output json` i den initialiserte kopien
og bekreft navnet før du kjører `azd ai agent delete --force`. Dette sletter **alle versjoner**
og avslutter agentens økter. Fjern eventuelle testsamtaler, medarbeiderkatalogens
vektorbutikk **og den separat opplastede kildefilen** bare hvis du opprettet dem for denne øvelsen.
Fjern eventuelle avbildninger du opprettet. Slett en dedikert laboratorie-
ressursgruppe bare etter at du har kontrollert at den ikke inneholder delte prosjekter, modeller eller data. Stopp
de lokale serverne og slett `chatkit-server/chatkit_onboarding.db` hvis du ikke lenger trenger transkripsjonen.

Agenten din kjører på infrastruktur som administreres av Microsoft. Hvis du vil ta den i bruk i en virksomhet i produksjon –
og kontrollere hvor dataene lagres (datasuverenitet, privat nettverk, bruk av egen Azure
Cosmos DB / Storage / AI Search) og styring av verktøyene – fortsett til
**[Leksjon 5: Hostede agenter for produksjon](../lesson-5-hosted-agents-production/README.md)**, som
forklarer den viktige forskjellen mellom **Hosted Agents** og **Capability Hosts**.

Når agenten er distribuert, kan du også [kjøre den etter en tidsplan med rutiner](../lesson-10-routines/README.md)
(forhåndsversjon) og [overvåke den i produksjon](../lesson-12-production-monitoring/README.md).
Hvis du vil kontrollere endringer med røyketester og evalueringer, og deretter promotere en testet versjon, kan du se
[Leksjon 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->