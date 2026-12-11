# Leksjon 4: Agentdistribusjon med Microsoft Foundry Hosted Agents + ChatKit

Denne leksjonen viser hvordan du distribuerer en agent som bruker verktøy, til Microsoft Foundry som en vertsbasert agent, og oppretter en ChatKit-basert frontend for å samhandle med den.

## Arkitektur

Den vertsbaserte agenten er en **enkel `DevOnboardingAgent`** (som kjører på `gpt-5.1`) og besvarer spørsmål om onboarding for utviklere ved hjelp av to vertsbaserte verktøy: et **File Search** verktøy over vektorlageret for ansattkatalogen, og **Microsoft Learn MCP** verktøyet. En ChatKit-frontend i React snakker med en FastAPI-backend, som kaller agenten via Foundrys **Responses API**.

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

1. **Microsoft Foundry-prosjekt** i en region som støtter vertsbaserte agenter og verktøyene du bruker
   (North Central US er eksemplet i kurset; sjekk [gjeldende tilgjengelighet](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** autentisert (`az login`)
3. **Azure Developer CLI** (`azd`) med Microsoft Foundry-utvidelsen for anbefalt distribusjon
4. **Python 3.13** for det vertsbaserte kjøremiljøet (ChatKit støtter også Python 3.12), og **Node.js 22.12+** for Vite
5. En `gpt-5.1` distribusjon og et vektorlager for ansattkatalogen **i samme prosjekt**. Bruk [kursets oppsettskript for vektorlageret](../../../setup_vector_store.py) hvis nødvendig.
6. Rollen **Foundry Project Manager** for å distribuere, samt riktig modell- og verktøytilgang for agentens identitet. Se [tillatelser for vertsbaserte agenter](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Hurtigstart

> **Hvorfor en vertsbasert agent?** En promptagent lar Foundry kjøre en konfigurasjon av modellen, instruksjoner
> og støttede verktøy; en vertsbasert agent kjører din egen kode og ditt eget rammeverk.
> Dette kurset beholder eierskapet til Microsoft Agent Framework-orkestrering, avhengigheter og framtidige
> overleveringer, mens Foundry administrerer vertstjenesten.
> Distribusjonen nedenfor starter med én onboarding-agent som bruker verktøy, ikke den fullstendige fleragentarbeidsflyten
> fra leksjon 2–3.
> Se på nytt [Valg av agenttype i leksjon 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> før du velger et kjøremiljø for ditt eget scenario.

### 1. Konfigurer miljøvariabler

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Distribuer den vertsbaserte agenten

**Alternativ A: Distribuer kildekoden med `azd` (anbefalt; ingen Docker eller register kreves).** Start i
`lesson-4-agentdeployment`. Manifestet bruker det eksisterende prosjektet og modellen; ikke klargjør
et nytt prosjekt bare for å kjøre dette eksemplet. Med `azd` 1.40.2 og `azure.ai.agents` 1.3.1
utvidelsen velger et ikke-interaktivt Python-skjelett som standard kodedistribusjon. Her er dette allerede valgt i malen:
angir Python 3.13 og `codeConfiguration` laster opp `main.py`. `azd deploy` kildekode for et eksternt bygg; den
bygger **ikke** den tilhørende Dockerfile-filen. Tjenestens
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) utelater det virtuelle miljøet, `.env` filer og
andre lokale artefakter fra opplastingen. Distribusjoner og aktiveringer kan medføre kostnader.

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

Bruk en ny målkatalog for `init`; kjør senere `azd` kommandoer og gjør endringer i agenten i denne
initialiserte kopien. Bruk prosjektets **ressurs-ID** for `--project-id`, ikke HTTPS-API-endepunktet.
Distribusjonen leser fra `azd` miljøet, **ikke** leksjonen din `.env`. Foundry setter inn `FOUNDRY_PROJECT_ENDPOINT`;
manifestet angir verdiene for modellen og vektorlageret. Vent til versjonen din rapporterer
**aktiv**, og angi deretter `HOSTED_AGENT_NAME` i leksjonen `.env` til **navnet på den distribuerte agenten**
fra `show`. Hvis du bruker navnet på en annen persons agent, oppretter du en ny versjon av agenten deres.
Se [Drift av en distribuert vertsbasert
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Se [vertsdrift med Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Alternativ B: Registrer din egen Linux-beholder.** Bruk et eksisterende register. Du trenger tilgang til å pushe
og den administrerte identiteten til Foundry-prosjektet trenger **AcrPull** (eller **Container Registry Repository
Reader** på et register som er aktivert for ABAC). Se [krav til beholdere og tillatelser](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Angi `IMAGE_URI` i leksjonen `.env` til registerets påloggingsserver, et repository og en unik tagg.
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

klargjør Foundry hver registrerte versjon automatisk. Den valgfrie [Bicep-koden for registeret](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
oppretter bare et ACR og en ressursgruppe; den konfigurerer ikke Foundry eller tilordner registerroller.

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
uten å kalle Foundry. Når du sender en melding, bruker den utvikleridentiteten din og standardversjonen av den navngitte agenten
. ChatKit lagrer sin egen lokale SQLite-samtalelogg og sender de siste meldingene
med hver tur.

### 4. Start ChatKit-frontend

I en annen **ny terminal i repository-roten**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Åpne `http://localhost:3000`. Vite videresender forespørsler fra `/chatkit` til `127.0.0.1:8001`; hvis du endrer
backend-porten, angir du `BACKEND_URL` når du starter Vite. Begge serverne er **lokale demoer for én bruker**.
Ikke eksponer proxyen eller backenden for andre brukere. Produksjon krever autentisering, en brukerspesifikk
lagerkontekst, en rute med samme opprinnelse `/chatkit` og en registrert offentlig `VITE_CHATKIT_API_DOMAIN_KEY`
ved bygging av frontenden. Nettleseren må også ha tilgang til OpenAI ChatKit CDN.

### 5. Test applikasjonen

Åpne `http://localhost:3000` i nettleseren og prøv disse spørsmålene:

**Ansattsøk:**
- «Jeg er ny her! Har noen jobbet hos Microsoft?»
- «Hvem har erfaring med Azure Functions?»

**Læringsressurser:**
- «Lag en læringsplan for Kubernetes»
- «Hvilke sertifiseringer bør jeg ta for skyarkitektur?»

**Kodehjelp:**
- «Hjelp meg med å skrive Python-kode for tilkobling til CosmosDB»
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

Den vertsbaserte agenten er en **enkeltagent** (`DevOnboardingAgent`, definert i `hosted-agent/main.py`) som håndterer tre onboardingområder. I stedet for å orkestrere separate underagenter, tilbyr den hver funksjon som et verktøy (eller bruker modellen direkte):

| Funksjon | Håndtering | Verktøy |
|-----------|------------------|------|
| **Ansattsøk og kontakter** | Vertsbasert Foundry File Search over vektorlageret for ansattkatalogen | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Læring og opplæring** | Microsoft Learn MCP-server (vertsbasert MCP-verktøy) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Kodehjelp** | Håndteres av `gpt-5.1` modellen direkte — ikke noe eksternt verktøy | — |

Agenten opprettes med `Agent(client=client, ...)` og kjøres på port 8088 med
`ResponsesHostServer(agent).run()`. Vertadapteren håndterer Responses-historikken; den indre modellklienten
lagrer ikke også en duplisert samtalelogg.

> **Merknad om utforming.** Tidligere utkast til denne leksjonen brukte en `HandoffBuilder` fleragentarbeidsflyt (Triage → spesialister). Den ferdige agenten er én agent som bruker verktøy, noe som er enklere å distribuere og forstå for spørsmål og svar om onboarding. Du finner et eksempel på fleragentorkestrering og overleveringer i leksjon 2 og leksjon 3.

## Røyketest av den vertsbaserte agenten (CI-sjekk)

At en vertsbasert agent er distribuert «med hell», beviser bare at kontrollplanet godtok
definisjonen — det **beviser ikke** at agenten faktisk svarer. En manglende avhengighet,
feil ruting av modellen eller en utløpt tilkobling kan føre til at agenten ser aktiv ut, men ikke svarer.

Denne leksjonen inneholder en lettvekts **røyketest** som fungerer som en rask og rimelig kontroll etter distribusjon
. Den bruker [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub-handlingen til å sende POST-forespørsler med ledetekster til agentens Foundry **Responses** endepunkt
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
og kontrollere den returnerte teksten. Den oppdager ødelagte distribusjoner, regresjoner i autentisering,
avvik fra systemprompten og problemer med tråder på få sekunder.

> Røyktester er **ikke** en erstatning for de fullstendige evalueringene i
> [leksjon 3](../lesson-3-agent-evals/README.md) — de utfyller dem. Røyktester
> besvarer spørsmålet *"om agenten er tilgjengelig, svarer og følger grunnleggende forventninger til prompten?"*;
> evalueringer besvarer spørsmålet *"om hvor godt svaret er?"*. Kjør den rimelige kontrollen ved hver distribusjon.

### Hva som testes

Katalogen ligger i [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
og tester agentens tre domener, i tillegg til at den kontrollerer at prompten følges og at samtaler med flere turer fungerer:

| Test | Hva den kontrollerer |
|------|------------------|
| `reachability` | Agenten svarer med tekst som ikke er tom og holder seg til temaet |
| `employee-search` | File Search-domenet gir et fungerende `200` (svar som er avhengig av data) |
| `learning-path` | Læringsdomenet gjentar emnet og gir et svar utformet som en læringsplan |
| `coding-assistance` | Kodedomenet gir et Python-svar som ligner kode |
| `prompt-adherence-offtopic` | Svaret unngår bestemte ord knyttet til kakeoppskrifter; dette er en indikator, ikke en kvalitetsvurdering |
| `threading-turn-1/2` | Samtaletilstanden bevares mellom turene via `previous_response_id` |

### Kjør den i CI

Arbeidsflyten [for validering av Foundry-kurset](../../../.github/workflows/smoke-test-hosted-agent.yml)
kontrollerer Python-funksjonalitet, bygging av frontend, pakking for distribusjon og dokumentasjon uten en Azure
konto. Se [Valider eksemplene](../README.md#validate-the-samples) for lokale kommandoer.
Røyktesten som kobler til Azure, er separat: Velg **Validering av Foundry-kurset → Kjør
arbeidsflyt** på `main`, velg `hosted` og angi en eksisterende agent. Den sender prompts som medfører kostnader;
den distribuerer ikke ressurser.

Konfigurer disse repository- **variablene** og **hemmelighetene** for røyktestjobben:

| Type | Navn | Verdi |
|------|------|-------|
| Variabel | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variabel | `HOSTED_AGENT_NAME` | Navnet på den distribuerte agenten (f.eks. `dev-onboarding` — må samsvare med distribusjonen din) |
| Hemmelighet | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC-føderert identitet for `azure/login` |

Kjøreridentiteten trenger rollen **Foundry User** på omfanget **for Foundry-prosjektet** for denne
Responses- og samtaleoperasjonene i eksemplet. Denne rollen het tidligere **Azure AI User**;
rolle-ID-en er uendret. Bruk rolle-ID-en mens navneendringen rulles ut:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Kjør den lokalt

Du kan kjøre den samme katalogen før du pusher. Hent et dataflyttoken med omfanget
`https://ai.azure.com/` og angi distribusjonen din for kjøreren:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Avslutningskoder: `0` alle bestått, `1` en kontroll mislyktes, `2` feil i kjøreren (ugyldig katalog / token).

## Hva som er validert

Kontrollert 10. desember 2026 mot et midlertidig Microsoft Foundry-prosjekt med en `gpt-5.1` distribusjon.

| Trinn | Resultat |
|------|--------|
| `setup_vector_store.py` venter på indeksering, og agenten besvarer deretter spørsmål om ansattkatalogen | Kjørt live |
| Vertsbasert agent kjørt lokalt: forankret katalogsvar og et kodesvar | Kjørt live |
| Alternativ A, kodedistribusjon, `show`, `doctor`, to aktiveringer i én økt som husker den første turen | Kjørt live med en tidligere versjon av `azure.ai.agents` utvidelsen (beta.22) og på nytt med `azd` 1.40.2 og `azure.ai.agents` 1.3.1 |
| Røyktesttilfeller i `hosted-agent/tests/smoke-tests.json` mot den distribuerte agenten | Den første kjøringen besto 6 av 7 tester fordi agenten svarte på en forespørsel utenfor temaet. Omfangsinstruksjonene i `main.py` ble strammet inn, og den gjentatte testen besto deretter 7 av 7 med begge verktøykjedene |
| ChatKit-backend mot den distribuerte agenten: strømmet svar, avspilling av samtalen etter omstart | Kjørt live kun med den tidligere versjonen av utvidelsen. Frontenden ble bygget, men ikke testet via en nettleser |
| `azd ai agent delete --force` | Kjørt live; agenten og versjonene av den ble fjernet |
| Frakoblede tester (`hosted-agent` 2, `chatkit-server` 4), containerbygging og `/readiness` probe | Tester og containerbygging består lokalt; `/readiness` returnerer HTTP 200, og Docker-helsesjekken består. Disse er konfigurert som CI-kontroller for pull-forespørsler; den omskrevne arbeidsflyten har ennå ikke kjørt på GitHub |

**Ikke kjørt:** Alternativ B (`deploy.py` å pushe til ditt eget register og registrere avbildningen), den
manuelle smoke-jobben for GitHub Actions og den GitHub-hostede CI-containerbyggingen.

## Feilsøking

### Agenten svarer ikke
- Kontroller at den hostede agenten er distribuert og kjører i Microsoft Foundry
- Kontroller at `HOSTED_AGENT_NAME` samsvarer med distribusjonen din, og at en utgivelsesversjon er **aktiv**

### Feil i vektorlageret
- Kontroller at `VECTOR_STORE_ID` er riktig angitt
- Kontroller at vektorlageret inneholder medarbeiderdataene

### Autentiseringsfeil
- Kjør `az login` for å oppdatere legitimasjonen
- Kontroller at du har tilgang til Microsoft Foundry-prosjektet

## Ressurser

- [Hostede agenter i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Selvhostede eksempler på OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [GitHub-handlingen AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke-test Microsoft Foundry-agenter med GitHub Actions (blogg)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Oversikt over Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agenter i Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Bruk Microsoft Copilot-harnessen med prompt-agenter (forhåndsversjon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Kunngjøring av Microsoft Copilot-harnessen og robusthet for hostede agenter](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenter drevet av Microsoft Copilot-harnessen i Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Sammenlign deklarative agenter og agenter med tilpasset motor for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integrering av Microsoft Agent Framework med Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Rollebasert tilgangskontroll i Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Neste trinn

For en **dedikert testagent**, kjør `azd ai agent show --output json` i den initialiserte kopien
og bekreft navnet før du kjører den `azd ai agent delete --force`. Dette sletter **alle versjoner**
og avslutter agentens økter. Fjern eventuelle testsamtaler, medarbeiderkatalogens
vektorlager **og den separat opplastede kildefilen** bare hvis du opprettet dem for denne øvelsen.
Fjern eventuelle avbildninger du opprettet. Slett en dedikert lab-
ressursgruppe bare etter at du har bekreftet at den ikke inneholder delte prosjekter, modeller eller data. Stopp de
lokale serverne, og slett `chatkit-server/chatkit_onboarding.db` hvis du ikke lenger trenger transkripsjonen.

Agenten kjører på infrastruktur som administreres av Microsoft. Hvis du vil ta den i bruk i en bedriftsproduksjon –
og kontrollere hvor dataene lagres (datasuverenitet, privat nettverk, egne Azure-
Cosmos DB / Storage / AI Search) og styre verktøyene – kan du fortsette til
**[Leksjon 5: Produksjonsklare hostede agenter](../lesson-5-hosted-agents-production/README.md)**, som
forklarer den viktige forskjellen mellom **hostede agenter** og **Capability Hosts**.

Når agenten er distribuert, kan du også [kjøre den etter en tidsplan med rutiner](../lesson-10-routines/README.md)
(forhåndsversjon) og [overvåke den i produksjon](../lesson-12-production-monitoring/README.md).
Hvis du vil kontrollere endringer med smoke-tester og evalueringer og deretter lansere en testet versjon, kan du se
[Leksjon 13: CI/CD for agenter](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->