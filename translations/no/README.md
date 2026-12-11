# Bygging av AI-agenter fra grunnen av til produksjon

![Bygging av AI-agenter fra grunnen av til produksjon](../../translated_images/no/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Støtte for flere språk

#### Oversettelser vedlikeholdes med [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisk](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgarsk](../bg/README.md) | [Burmesisk (Myanmar)](../my/README.md) | [Kinesisk (Forenklet)](../zh-CN/README.md) | [Kinesisk (Tradisjonell, Hongkong)](../zh-HK/README.md) | [Kinesisk (Tradisjonell, Macao)](../zh-MO/README.md) | [Kinesisk (Tradisjonell, Taiwan)](../zh-TW/README.md) | [Kroatisk](../hr/README.md) | [Tsjekkisk](../cs/README.md) | [Dansk](../da/README.md) | [Nederlandsk](../nl/README.md) | [Estisk](../et/README.md) | [Finsk](../fi/README.md) | [Fransk](../fr/README.md) | [Tysk](../de/README.md) | [Gresk](../el/README.md) | [Hebraisk](../he/README.md) | [Hindi](../hi/README.md) | [Ungarsk](../hu/README.md) | [Indonesisk](../id/README.md) | [Italiensk](../it/README.md) | [Japansk](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreansk](../ko/README.md) | [Litauisk](../lt/README.md) | [Malayisk](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigeriansk pidgin](../pcm/README.md) | [Norsk](./README.md) | [Persisk (Farsi)](../fa/README.md) | [Polsk](../pl/README.md) | [Portugisisk (Brasil)](../pt-BR/README.md) | [Portugisisk (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumensk](../ro/README.md) | [Russisk](../ru/README.md) | [Serbisk (Kyrillisk)](../sr/README.md) | [Slovakisk](../sk/README.md) | [Slovensk](../sl/README.md) | [Spansk](../es/README.md) | [Swahili](../sw/README.md) | [Svensk](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Tyrkisk](../tr/README.md) | [Ukrainsk](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesisk](../vi/README.md)

> **Foretrekker du å klone lokalt??**
>
> Dette repositoriet inneholder oversettelser til over 50 språk, noe som øker nedlastingsstørrelsen betydelig. Hvis du vil klone uten oversettelsene, kan du bruke sparse checkout:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Da får du alt du trenger for å fullføre kurset, med en mye raskere nedlasting.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Et kurs som lærer deg grunnprinsippene i livssyklusen for utvikling av AI-agenter

[![GitHub-lisens](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-bidragsytere](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-saker](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pullforespørsler](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR-er ønskes velkommen](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Kom i gang

Dette kurset inneholder leksjoner om grunnprinsippene for å bygge og distribuere AI-agenter.

Hver leksjon bygger videre på den forrige, så vi anbefaler at du begynner fra starten og jobber deg gjennom kurset til slutten.

Hvis du vil utforske flere emner om AI-agenter, kan du ta en titt på [kurset AI-agenter for nybegynnere](https://aka.ms/ai-agents-beginners).

### Møt andre deltakere og få svar på spørsmålene dine

Hvis du står fast eller har spørsmål om å bygge AI-agenter, kan du bli med i vår egen Discord-kanal på [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Dette trenger du

Leksjon 1 og 5 fokuserer på beslutninger om design og produksjon. De andre leksjonene inneholder kjørbare eksempler. Du kan [lage en fork av dette repositoriet](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) for å opprette din egen kopi.

Dette kurset bruker for øyeblikket følgende:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — et prosjekt med en distribuert **GPT-5-modellserie** modell (for eksempel `gpt-5.1`). Ikke **bruk** de utgåtte GPT-4o- og / GPT-4.1-modellene.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — logg på med `az login` før du kjører eksempler
- **Python 3.12 eller nyere**

Sørg for at du har tilgang til disse tjenestene før du begynner.

**Modellens livssyklus:** Modeller i Foundry fases ut etter en offentliggjort tidsplan. Per 10. desember 2026 oppgir Microsoft Learn at modellen til `gpt-5-codex` (kodeagenten) fases ut **17. mars 2027** og `gpt-5.1` den **13. juli 2027**; er nyere GPT-5- og GPT-6-modeller generelt tilgjengelige. De fleste eksemplene på tekstagenter leser distribusjonsnavnet fra en miljøvariabel, for eksempel `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` eller `MODEL_DEPLOYMENT`; noen krever den, mens andre har en standardverdi. Hvis du vil bytte til en nyere modell, distribuerer du den og endrer variabelen i eksempelet eller den lagrede agentkonfigurasjonen. Noen få manifester angir en modell direkte, blant annet i leksjon 8 `azure.yaml`. Sjekk [tidsplanen for utfasing av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) før du begynner. En ukentlig CI-kontroll varsler når en modell som er nevnt i dette kurset, nærmer seg utfasing.

### Utvikling i en container

Konfigurasjonen for [devcontainer](../../.devcontainer/devcontainer.json) inneholder Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI samt utvidelser for Python og Bicep
for VS Code. Den fungerer også i GitHub Codespaces.

1. For lokal utvikling installerer du Docker Desktop (eller et annet Docker-kompatibelt kjøremiljø) og utvidelsen **Dev Containers** for VS Code, og starter deretter Docker.
2. Åpne dette repositoriet i VS Code og kjør **Dev Containers: Reopen in Container** fra kommandopaletten, eller opprett en Codespace for repositoriet.
3. Vent til oppsettet installerer Python-kravene i roten i `/home/vscode/.venvs/course`, som velges automatisk for Python og nye terminaler. Ikke aktiver et virtuelt miljø som er opprettet på vertsoperativsystemet ditt.
4. Opprett en `.env` i roten fra [`.env.example`](../../.env.example), behold eventuelle eksisterende verdier, og fyll inn prosjekt- og modellinnstillingene for Microsoft Foundry.
5. Logg på i containerterminalen med `az login --use-device-code`. For distribusjonsleksjonene kjører du også `azd auth login --use-device-code`.

Følg instruksjonene i leksjonen for å kjøre eksemplene. DevUI-portene **8090-8096**, A2A-porten
serverporten **9000**, og ChatKit-portene **3000** og **8001** videresendes automatisk.
Ingen agenter startes, og ingen Azure-ressurser klargjøres under oppsettet av containeren.

Leksjon 4 har flere avhengigheter for backend, vertsbaserte agenter og frontend. Følg
[oppsettinstruksjonene](./lesson-4-agentdeployment/README.md), og bruk separate
virtuelle miljøer for Python-komponentene, slik at hver komponent bruker sine egne krav.
Installer frontend-pakkene med `npm ci`
fra frontend-katalogen.

Python 3.12 i utviklingscontaineren kan kjøre kurseksemplene og ChatKit. For
selve det vertsbaserte kjøremiljøet bruker du Dockerfile-filen for Python 3.13 eller `azd` kildekode
for leksjonens distribusjon; begge velger kjøremiljø uavhengig av utviklingscontaineren.

Når du bruker GitHub Codespaces i en nettleser, starter du frontend fra denne katalogen
med vertsnavnet den har fått videresendt, uttrykkelig tillatt ved å kjøre
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Containeren har tilgang til Docker-demonen på vertsmaskinen, slik at den kan bygge bilder for leksjon 4. Åpne bare
klarerte repositorier i den, fordi Docker-tilgang gir kontroll over demonen på vertsmaskinen.
Azure-legitimasjonen monteres ikke fra vertsmaskinen; logg på på nytt inne i containeren
etter at den er gjenoppbygd. Eksisterende `.env` filer overskrives aldri av containeroppsettet.

> **💰 Kostnader og opprydding.** De praktiske leksjonene oppretter faktiske Azure-ressurser — et Microsoft Foundry-
> prosjekt, en modelldistribusjon, et vektorregister og (i leksjon 4–6) vertsbaserte agenter og verktøykasser.
> Disse kan medføre kostnader så lenge de finnes. Når du er ferdig med en leksjon — eller kurset — sletter du
> ressursene du ikke lenger trenger. Den enkleste løsningen er å legge alt i en egen ressursgruppe
> og slette hele gruppen når du er ferdig:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kan også slette individuelle agenter, vektorregistre og verktøykasser fra Foundry-portalen.

> **Merknad om modeller.** Dette kurset tilbyr alle modeller gjennom **Microsoft Foundry**. Det **bruker ikke**
> tjenesten *GitHub Models*, som ble faset ut **30. juli 2026** — Microsoft Foundry er den
> offisielle migreringsveien. Hvis du har eldre kode som kaller GitHub Models, peker du den mot en modelldistribusjon i Foundry
> i stedet.

Start med [Å velge en agenttype](./lesson-1-agent-design/README.md#choosing-an-agent-type)
for å sammenligne Foundry-promptagenter og vertsbaserte agenter, Microsoft Copilot-harnessen **(i forhåndsversjon)** i
Foundry og Microsoft 365 Copilot-agenter. Kurset beholder logikken til Developer Onboarding Agent
i koden din, mens Foundry håndterer produksjonsdriften.

Hvis du vil se forskjellen i kode, kjører du [laboratorieøvelsen med den lagrede promptagenten og den administrerte harnessen](./lesson-2-agent-development/saved-agents/README.md). Standardpromptagenten returnerer en sjekkliste for introduksjon. Harnesseksempelet lagrer den i et samtalearbeidsområde og henter den frem igjen i neste tur. Bruk [leksjon 4](./lesson-4-agentdeployment/README.md) i stedet når du trenger at Foundry kjører din egen Python-prosess. Sjekk [tilgjengelighetstabellen for Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) før du velger en modell, et verktøy eller et kjøremiljø i forhåndsversjon.

## 🗃️ Leksjoner

| **Leksjon**         | **Beskrivelse**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentdesign](./lesson-1-agent-design/README.md)       | En introduksjon til brukstilfellet vårt «Developer Onboarding»-agent og hvordan du utformer effektive agenter  |
| [Agentutvikling](./lesson-2-agent-development/README.md)  | Bruk Microsoft Agent Framework (MAF)til å bygge et sett med spesialiserte agenter som hjelper nye utviklere med å komme i gang.       |
| [Evaluering av agenter](./lesson-3-agent-evals/README.md)  | Bruk Microsoft Foundry til å finne ut hvor godt AI-agentene våre presterer, og hvordan de kan forbedres. |
| [Distribusjon av agenter](./lesson-4-agentdeployment/README.md)   | Se hvordan du distribuerer en AI-agent til produksjon ved hjelp av vertsbaserte agenter i Microsoft Foundry og OpenAI ChatKit.       |
| [Vertsbaserte agenter for produksjon](./lesson-5-hosted-agents-production/README.md)   | Ta en vertsbasert agent inn i bedriftsproduksjon: vertsbaserte agenter kontra kapabilitetsverter, egen lagring, minne og styring.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definer verktøy én gang og styr dem sentralt: bygg en verktøykasse, bruk den fra en agent via ett MCP-endepunkt, og versjoner verktøy på en trygg måte.       |
| [Fleragenter og A2A](./lesson-7-multi-agent-a2a/README.md)   | Sett sammen agenter som nettverkstjenester: eksponer en agent via den åpne Agent-to-Agent (A2A) -protokollen, og bruk en ekstern agent som en likeverdig part.       |
| [Vertsbaserte agenter på din egen AKS (Forhåndsversjon)](./lesson-8-hosted-agents-on-aks/README.md)   | Kjør en vertsbasert agent på en Kubernetes-klynge du drifter: bruk din egen AKS, den delte driftsmodellen, en forhåndskontroll av klyngen og en gjennomgang av utrullingen.       |
| [Agentoptimalisering (Forhåndsversjon)](./lesson-9-agent-optimizer/README.md)   | Forbedre en agent med en evalueringsdrevet prosess: mål en grunnlinje, la Agent Optimizer foreslå kandidater, og gå deretter gjennom og ta i bruk den beste.       |
| [Rutiner (Forhåndsversjon)](./lesson-10-routines/README.md)   | Kjør en agent etter en tidsplan eller som svar på en hendelse, les kjøringshistorikken, og slett rutiner slik at de slutter å bruke tokens.       |
| [Taleagenter](./lesson-11-voice-agents/README.md)   | Gi en agent en stemme: opprett en administrert taleagent, snakk med den fra Python uten mikrofon, og gå gjennom hendelsesflyten, forsinkelsen og sikkerheten.       |
| [Produksjonsovervåking](./lesson-12-production-monitoring/README.md)   | Drift en agent etter lansering: send sporingsdata til Application Insights, spør etter dem med KQL, og vurder live-trafikk med kontinuerlig evaluering (forhåndsversjon).       |
| [CI/CD for agenter](./lesson-13-agent-cicd/README.md)   | Hindre at agenter får dårligere resultater: kjør evalueringer og røykprøver i GitHub Actions, og sett en testet versjon i produksjon.       |
| [Minne og ferdigheter (Forhåndsversjon)](./lesson-14-memory-and-skills/README.md)   | Gi en agent langtidsminne på tvers av samtaler, og pakk gjenbrukbare, versjonerte ferdigheter som du knytter til agenter.       |


## Valider eksemplene

Arbeidsflyten for validering av [kurset](../../.github/workflows/smoke-test-hosted-agent.yml) kjøres ved pull-forespørsler, push-hendelser til `main`og ukentlig. Den ukentlige kjøringen fanger opp endringer utenfor dette repositoriet, inkludert avhengigheter, nye azd- eller Foundry-utvidelsesutgivelser og dokumentasjon som er flyttet. Disse jobbene trenger nettverkstilgang for å installere pakker, men **ingen Azure-konto, modelldistribusjon, PAT eller ekte `.env`**.

| Kontroll | Gjenskap lokalt |
| --- | --- |
| Python-eksemplenes virkemåte og SDK-kompatibilitet | Bruk et **separat virtuelt miljø** i rotkatalogen til repositoriet (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, i samsvar med kjøretidsmiljøet)og `lesson-4-agentdeployment/chatkit-server` (3.12). Kjør `python -m pip install -r requirements.txt`, `python -m pip check`i hvert av dem, og deretter `python -m unittest discover -v -s tests`. |
| Kontrakter for repositoriet | En del av testserien i rotkatalogen (`tests/test_repository_contracts.py`). Den feiler når en azd-definisjon peker på et manglende startpunkt, en manglende Dockerfile eller prosjektmappe, leser en udokumentert variabel eller har en testserie som CI ikke kjører. Den skanner også kildekoden etter utgåtte modeller, eldre klienter og aktive identifikatorer eller hemmeligheter. |
| ChatKit-grensesnittet | Kjør `lesson-4-agentdeployment/chatkit-server/frontend`og `npm ci` fra `npm run build` med Node.js 22. |
| Pakking for utrulling | CI kompilerer den valgfrie Bicep-konfigurasjonen for registeret, bygger Docker-avbildningene for den vertsbaserte agenten i leksjon 4 og AKS-agenten i leksjon 8 ut fra de fastlåste kravene, og tester `/readiness` for hver. Den kjører `azd ai agent doctor --local-only` med et ikke-rutbart testendepunkt for hver `azure.yaml` i kurset (vertsbasert, administrert testmiljø og [vertsbasert på AKS](./lesson-8-hosted-agents-on-aks/README.md) for øyeblikket). Pull-forespørsler bruker fastlåste versjoner av azd og utvidelsene (`.github/azd-extensions.txt`); den ukentlige kjøringen installerer også de nyeste versjonene med `azd ext install microsoft.foundry`. Den distribuerer ikke en agent. |
| Syntaks for arbeidsflyter | CI kjører actionlint på kursarbeidsflyten og distribusjons- og evalueringismalene i leksjon 13. Kjør `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumenterte azd-kommandoer | `python .github/scripts/check_azd_docs.py` kontrollerer Markdown-eksempler og GitHub Actions `run:` blokker og feiler dersom en `azd` kommando, underkommando eller et flagg ikke finnes i den installerte CLI-en. Kjør den etter at du har installert utvidelsene som er oppført i `.github/azd-extensions.txt`; den krever ingen innlogging. |
| Modellens livssyklus | I den ukentlige kjøringen `python .github/scripts/check_model_lifecycle.py` sammenligner hver modell som er nevnt i kildekoden, med [avviklingsplanen i Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Den varsler 180 dager før avvikling og feiler 60 dager før. |
| Dokumentasjon og syntaks | CI kompilerer sporede Python-filer og kontrollerer lokale baner, ankerlenker og offentlige lenker i Markdown-kildefilene. Genererte oversettelser redigeres ikke. |

**Hva krever Azure:** Lokale kontroller kan ikke fastslå om en modell er tilgjengelig i regionen din, om en identitet kan lese dataene dine, eller om en agent gir et nyttig svar. For å røykprøve en **eksisterende** distribusjon kjører du **Validering av Foundry-kurset → Kjør arbeidsflyt** på `main`. Velg `hosted`, `prompt`eller `harness` og oppgi det tilhørende agentnavnet. Ledetekst-/kontrollen i testmiljøet verifiserer den lagrede kjøretiden, sender en ledetekst via agentens omfangsbegrensede Responses-endepunkt, krever fullført, ikke-tom tekst og rydder opp i samtalen. Den vertsbaserte kontrollen bruker [røykprøvene fra leksjon 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Ingen av jobbene distribuerer en agent.

Konfigurer repositorievariabelen `FOUNDRY_PROJECT_ENDPOINT`og hemmelighetene `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` og `AZURE_SUBSCRIPTION_ID` for en [GitHub-identitet føderert med OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) med **Foundry User-** tilgang til testprosjektet. Modell- og verktøykall kan medføre kostnader. Bruk [leksjon 3](./lesson-3-agent-evals/README.md) for kvalitetsevaluering; en vellykket røykprøve er ikke en kvalitetsvurdering.

## 🎒 Andre kurs

Teamet vårt lager andre kurs! Ta en titt:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j for nybegynnere](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js for nybegynnere](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain for nybegynnere](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenter
[![AZD for nybegynnere](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI for nybegynnere](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP for nybegynnere](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI-agenter for nybegynnere](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generativ AI-serien
[![Generativ AI for nybegynnere](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Grunnleggende læring
[![Maskinlæring for nybegynnere](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datavitenskap for nybegynnere](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI for nybegynnere](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersikkerhet for nybegynnere](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webutvikling for nybegynnere](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT for nybegynnere](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-utvikling for nybegynnere](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-serien
[![Copilot for AI-assistert programmering](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot for C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-eventyr](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Bidra

Dette prosjektet ønsker bidrag og forslag velkommen. De fleste bidrag krever at du godtar en
bidragsyterlisensavtale (CLA) der du erklærer at du har rett til, og faktisk gir oss,
rettighetene til å bruke bidraget ditt. Du finner mer informasjon på <https://cla.opensource.microsoft.com>.

Når du sender inn en pull-forespørsel, avgjør en CLA-bot automatisk om du må oppgi
en CLA, og merker pull-forespørselen på riktig måte (f.eks. statuskontroll eller kommentar). Følg ganske enkelt instruksjonene
fra boten. Du trenger bare å gjøre dette én gang for alle repositorier som bruker CLA-en vår.

Dette prosjektet har innført [Microsofts retningslinjer for åpen kildekode](https://opensource.microsoft.com/codeofconduct/).
Du finner mer informasjon i [vanlige spørsmål om retningslinjene for god oppførsel](https://opensource.microsoft.com/codeofconduct/faq/) eller
ved å kontakte [opencode@microsoft.com](mailto:opencode@microsoft.com) hvis du har flere spørsmål eller kommentarer.

## Varemerker

Dette prosjektet kan inneholde varemerker eller logoer for prosjekter, produkter eller tjenester. Autorisert bruk av Microsofts
varemerker eller logoer er underlagt og må følge
[Microsofts retningslinjer for varemerker og merkevarebruk](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Bruk av Microsofts varemerker eller logoer i endrede versjoner av dette prosjektet må ikke skape forvirring eller antyde at Microsoft står bak prosjektet.
All bruk av tredjeparts varemerker eller logoer er underlagt retningslinjene til de aktuelle tredjepartene.

## Få hjelp

Hvis du står fast eller har spørsmål om utvikling av AI-apper, kan du bli med i:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Hvis du har tilbakemeldinger om produktet eller oppdager feil mens du utvikler, kan du besøke:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->