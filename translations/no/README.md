# Bygging av AI-agenter fra grunnen av til produksjon

![Bygging av AI-agenter fra grunnen av til produksjon](../../translated_images/no/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Støtte for flere språk

#### Oversettelser vedlikeholdes med [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisk](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgarsk](../bg/README.md) | [Burmesisk (Myanmar)](../my/README.md) | [Kinesisk (Forenklet)](../zh-CN/README.md) | [Kinesisk (Tradisjonell, Hongkong)](../zh-HK/README.md) | [Kinesisk (Tradisjonell, Macao)](../zh-MO/README.md) | [Kinesisk (Tradisjonell, Taiwan)](../zh-TW/README.md) | [Kroatisk](../hr/README.md) | [Tsjekkisk](../cs/README.md) | [Dansk](../da/README.md) | [Nederlandsk](../nl/README.md) | [Estisk](../et/README.md) | [Finsk](../fi/README.md) | [Fransk](../fr/README.md) | [Tysk](../de/README.md) | [Gresk](../el/README.md) | [Hebraisk](../he/README.md) | [Hindi](../hi/README.md) | [Ungarsk](../hu/README.md) | [Indonesisk](../id/README.md) | [Italiensk](../it/README.md) | [Japansk](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreansk](../ko/README.md) | [Litauisk](../lt/README.md) | [Malayisk](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigeriansk pidgin](../pcm/README.md) | [Norsk](./README.md) | [Persisk (Farsi)](../fa/README.md) | [Polsk](../pl/README.md) | [Portugisisk (Brasil)](../pt-BR/README.md) | [Portugisisk (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumensk](../ro/README.md) | [Russisk](../ru/README.md) | [Serbisk (Kyrillisk)](../sr/README.md) | [Slovakisk](../sk/README.md) | [Slovensk](../sl/README.md) | [Spansk](../es/README.md) | [Swahili](../sw/README.md) | [Svensk](../sv/README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Tyrkisk](../tr/README.md) | [Ukrainsk](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesisk](../vi/README.md)

> **Foretrekker du å klone lokalt?**
>
> Dette depotet inneholder oversettelser til over 50 språk, noe som øker nedlastingsstørrelsen betydelig. Hvis du vil klone uten oversettelsene, kan du bruke sparse checkout:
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
> Dette gir deg alt du trenger for å fullføre kurset, med en mye raskere nedlasting.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Et kurs som lærer deg det grunnleggende om livssyklusen for utvikling av AI-agenter

[![GitHub-lisens](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](../../LICENSE)
[![GitHub-bidragsytere](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-saker](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pullforespørsler](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR-er ønskes velkommen](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Kom i gang

Dette kurset inneholder leksjoner som dekker det grunnleggende om å bygge og distribuere AI-agenter.

Hver leksjon bygger på den forrige, så vi anbefaler at du begynner fra starten og arbeider deg gjennom hele kurset.

Hvis du vil utforske flere emner om AI-agenter, kan du ta en titt på [kurset AI Agents For Beginners](https://aka.ms/ai-agents-beginners).

### Møt andre elever og få svar på spørsmålene dine

Hvis du står fast eller har spørsmål om å bygge AI-agenter, kan du bli med i den dedikerte Discord-kanalen vår på [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

<a id="what-you-need"></a>

### Dette trenger du

Leksjon 1 og 5 handler om design- og produksjonsvalg. De andre leksjonene inneholder kjørbare eksempler. Du kan [lage en fork av dette depotet](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) for å opprette din egen kopi.

Dette kurset bruker for øyeblikket følgende:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) – et prosjekt med en distribuert **GPT-5-serie** modell (for eksempel `gpt-5.1`). Ikke **bruk** de utgåtte GPT-4o- / og GPT-4.1-modellene.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) – logg på med `az login` før du kjører eksempler
- **Python 3.12 eller nyere**

Sørg for at du har tilgang til disse tjenestene før du begynner.

**Modellens livssyklus:** Modeller i Foundry fases ut etter en publisert tidsplan. Per 10. desember 2026 oppgir Microsoft Learn at `gpt-5-codex` (modellen for kodingsagenten) fases ut **17. mars 2027** og `gpt-5.1` den **13. juli 2027**; nyere GPT-5- og GPT-6-modeller er generelt tilgjengelige. De fleste eksemplene med tekstagenter leser distribusjonsnavnet fra en miljøvariabel, for eksempel `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` eller `MODEL_DEPLOYMENT`; noen krever den, mens andre bruker en standardverdi. Hvis du vil bytte til en nyere modell, distribuerer du den og endrer variabelen i eksempelet eller den lagrede agentkonfigurasjonen. Noen få manifester angir en modell direkte, blant annet `azure.yaml`i leksjon 8. Sjekk [tidsplanen for utfasing av modeller](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) før du begynner. En ukentlig CI-kontroll varsler når en modell som nevnes i dette kurset, nærmer seg utfasing.

### Utvikling i en container

Konfigurasjonen for [devcontainer](../../.devcontainer/devcontainer.json) bruker den offentlige
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` avbildningen og inneholder Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI samt Python- og Bicep-
utvidelser for VS Code. Den fungerer også i GitHub Codespaces. Prefikset `3-` låser hovedversjonen av
avbildningen; `3.12` låser Python til versjonen som brukes av kursenes CI.
Containeroppsettet krever verken et privat register eller Azure-pålogging.

1. For lokal utvikling installerer du Docker Desktop (eller et annet Docker-kompatibelt kjøremiljø) og VS Code-utvidelsen **Dev Containers** , og starter deretter Docker.
2. Åpne dette depotet i VS Code, og kjør **Dev Containers: Reopen in Container** fra kommandopaletten, eller opprett et Codespace for depotet.
3. Vent mens oppsettet installerer rotens Python-avhengigheter i `/home/vscode/.venvs/course`, som velges automatisk for Python og nye terminaler. Ikke aktiver et virtuelt miljø som er opprettet på vertens operativsystem.
4. Opprett en rotfil `.env` fra [`.env.example`](../../.env.example), behold eventuelle eksisterende verdier, og fyll inn innstillingene for Microsoft Foundry-prosjektet og modellen din.
5. Logg på i containerterminalen med `az login --use-device-code`. For distribusjonsleksjonene kjører du også `azd auth login --use-device-code`.

Følg instruksjonene i leksjonen for å kjøre eksemplene. DevUI-porter **8090-8096**, A2A-
serverporten **9000**, og ChatKit-portene **3000** og **8001** videresendes automatisk.
Ingen agenter startes, og ingen Azure-ressurser klargjøres under containeroppsettet.

Leksjon 4 har flere avhengigheter for backend, vertsbaserte agenter og frontend. Følg
[oppsettinstruksjonene](./lesson-4-agentdeployment/README.md), og bruk separate
virtuelle miljøer for Python-komponentene, slik at hver komponent bruker sine egne avhengigheter.
Installer frontend-pakker med `npm ci`
fra frontend-katalogen.

Python 3.12 i utviklingscontaineren kan kjøre kurseksemplene og ChatKit. For selve
vertsbaserte kjøremiljøet bruker du Python 3.13-Dockerfilen eller `azd` kilde-
distribusjonen i leksjonen; begge velger kjøremiljø uavhengig av utviklingscontaineren.

Når du bruker GitHub Codespaces i nettleseren, starter du frontend fra den katalogen
og angir den videresendte verten eksplisitt som tillatt ved å kjøre
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Containeren har tilgang til vertens Docker-demon for å bygge avbildninger for leksjon 4. Åpne bare
klarerte depoter i den, siden Docker-tilgang gir kontroll over vertens demon.
Azure-legitimasjonen din monteres ikke fra verten. Logg på på nytt inne i containeren
etter at du har bygget den på nytt. Eksisterende `.env` filer overskrives aldri av containeroppsettet.

> **💰 Kostnader og opprydding.** De praktiske leksjonene oppretter faktiske Azure-ressurser – et Microsoft Foundry-
> prosjekt, en modelldistribusjon, et vektorregister og (i leksjon 4–6) vertsbaserte agenter og verktøykasser.
> Disse kan medføre kostnader så lenge de finnes. Når du er ferdig med en leksjon – eller kurset – sletter du
> ressursene du ikke lenger trenger. Den enkleste løsningen er å samle alt i en egen ressurs
> gruppe og slette hele gruppen når du er ferdig:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kan også slette enkeltagenter, vektorregistre og verktøykasser fra Foundry-portalen.

> **Merknad om modeller.** Dette kurset tilbyr alle modeller gjennom **Microsoft Foundry**. Det **bruker ikke**
> GitHub Models *, som ble avviklet*, 30. juli 2026 **– Microsoft Foundry er den** offisielle migreringsveien. Hvis du har eldre kode som kaller GitHub Models, peker du den mot en
> modelldistribusjon i Foundry i stedet.
> Begynn med

Velge en agenttype [for å sammenligne Foundry-promptagenter og vertsbaserte agenter, Microsoft Copilot-harnessen](./lesson-1-agent-design/README.md#choosing-an-agent-type)
forhåndsversjon **(i)** Foundry og Microsoft 365 Copilot-agenter. Kurset beholder
logikken til Developer Onboarding Agent i koden din, mens Foundry håndterer produksjonsdriften.
Hvis du vil se forskjellen i koden, kjører du

laboratorieøvelsen med den lagrede promptagenten og den administrerte harnessen [. Standardpromptagenten returnerer en sjekkliste for introduksjon. Eksempelet med harnessen lagrer den i et samtalearbeidsområde og henter den frem igjen i neste tur. Bruk](./lesson-2-agent-development/saved-agents/README.md)leksjon 4 [i stedet når du trenger at Foundry kjører din egen Python-prosess. Sjekk](./lesson-4-agentdeployment/README.md) tilgjengelighetstabellen for Foundry [før du velger en modell, et verktøy eller et kjøremiljø i forhåndsversjon.](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 🗃️ Leksjoner

## Leksjon

| **Beskrivelse**         | **Agentdesign**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [En introduksjon til bruksområdet vårt «Developer Onboarding Agent» og hvordan du utformer effektive agenter](./lesson-1-agent-design/README.md)       | Agentutvikling  |
| [Ved hjelp av Microsoft Agent Framework](./lesson-2-agent-development/README.md)  | MAF (bygger du et sett med spesialiserte agenter som hjelper nye utviklere med å komme i gang.)Evaluering av agenter       |
| [Bruk Microsoft Foundry for å finne ut hvor godt AI-agentene våre fungerer, og hvordan vi kan forbedre dem.](./lesson-3-agent-evals/README.md)  | Agentdistribusjon |
| [Bruk vertsbaserte agenter i Microsoft Foundry og OpenAI ChatKit for å se hvordan du setter en AI-agent i produksjon.](./lesson-4-agentdeployment/README.md)   | Vertsbaserte agenter i produksjon       |
| [Ta en vertsbasert agent til produksjon for bedrifter: vertsbaserte agenter kontra funksjonsverter, egen lagring, minne og styring.](./lesson-5-hosted-agents-production/README.md)   | Ta en vertsbasert agent til produksjon for bedrifter: vertsbaserte agenter kontra funksjonsverter, egen lagring, minne og styring.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definer verktøy én gang og styr dem sentralt: bygg en verktøykasse, bruk den fra en agent via ett MCP-endepunkt, og versjoner verktøy på en trygg måte.       |
| [Flere agenter og A2A](./lesson-7-multi-agent-a2a/README.md)   | Sett sammen agenter som nettverkstilkoblede tjenester: eksponer en agent via den åpne Agent-to-Agent (A2A) -protokollen, og bruk en ekstern agent som en likestilt part.       |
| [Vertsbaserte agenter på din egen AKS (Forhåndsvisning)](./lesson-8-hosted-agents-on-aks/README.md)   | Kjør en vertsbasert agent på en Kubernetes-klynge du drifter: bruk din egen AKS, den delte driftsmodellen, en forhåndskontroll av klyngen og en gjennomgang av distribusjonen.       |
| [Agent Optimizer (Forhåndsvisning)](./lesson-9-agent-optimizer/README.md)   | Forbedre en agent med en evalueringsdrevet arbeidsflyt: gi en grunnlinje en poengsum, la Agent Optimizer foreslå kandidater, og gå deretter gjennom og ta i bruk den beste.       |
| [Rutiner (Forhåndsvisning)](./lesson-10-routines/README.md)   | Kjør en agent etter en tidsplan eller som svar på en hendelse, les kjøringshistorikken, og slett rutiner slik at de slutter å bruke token.       |
| [Stemmeagenter](./lesson-11-voice-agents/README.md)   | Gi en agent en stemme: opprett en administrert stemmeagent, snakk med den fra Python uten mikrofon, og gå gjennom hendelsesflyten, ventetiden og sikkerheten.       |
| [Produksjonsovervåking](./lesson-12-production-monitoring/README.md)   | Drift en agent etter lansering: send sporinger til Application Insights, spør etter dem med KQL, og gi direkte trafikk poengsummer med kontinuerlig evaluering (forhåndsvisning).       |
| [CI/CD for agenter](./lesson-13-agent-cicd/README.md)   | Hindre at agenter blir dårligere: kjør evalueringer og røykprøver i GitHub Actions, og promoter en testet versjon til produksjon.       |
| [Minne og ferdigheter (Forhåndsvisning)](./lesson-14-memory-and-skills/README.md)   | Gi en agent langtidsminne på tvers av samtaler, og pakk gjenbrukbare, versjonerte ferdigheter som du knytter til agenter.       |


<a id="validate-the-samples"></a>

## Valider eksemplene

Arbeidsflyten for [validering av kurset](../../.github/workflows/smoke-test-hosted-agent.yml) kjører på pull-forespørsler, push-hendelser til `main`og ukentlig. Den ukentlige kjøringen fanger opp endringer utenfor dette repositoriet, inkludert avhengigheter, nye azd- eller Foundry-utvidelsesversjoner og flyttet dokumentasjon. Disse jobbene trenger nettverkstilgang for å installere pakker, men **ingen Azure-konto, modelldistribusjon, PAT eller ekte `.env`**.

| Kontroller | Gjenskap lokalt |
| --- | --- |
| oppførselen til Python-eksemplene og SDK-kompatibilitet | Bruk et **separat virtuelt miljø** i roten av repositoriet (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, i samsvar med kjøretidsmiljøet)og `lesson-4-agentdeployment/chatkit-server` (3.12). Kjør `python -m pip install -r requirements.txt`, `python -m pip check`i hvert av dem, og kjør deretter `python -m unittest discover -v -s tests`. |
| Dev-container | CI bygger hele `.devcontainer` konfigurasjonen, inkludert funksjonene og `postCreateCommand`og kjører deretter `python -m pip check` samt rotens testpakke som `vscode` i det virtuelle kursmiljøet. Gjenskap dette ved å bygge dev-containeren på nytt i VS Code eller Codespaces og kjøre kontrollene i terminalen. Kontrakttestene for repositoriet krever også at Python-versjonen samsvarer med CI-matrisen for kurset. |
| Repo-kontrakter | En del av rotens testpakke (`tests/test_repository_contracts.py`). Testen feiler hvis en azd-definisjon viser til et manglende startpunkt, en Dockerfile eller prosjektmappe, leser en udokumentert variabel eller har en testpakke som CI ikke kjører. Den skanner også kildene etter utgåtte modeller, eldre klienter og aktive identifikatorer eller hemmeligheter. |
| ChatKit-grensesnitt | Fra `lesson-4-agentdeployment/chatkit-server/frontend`kjør `npm ci` og `npm run build` med Node.js 22. |
| Pakking for distribusjon | CI kompilerer den valgfrie register-Bicep-en, bygger Docker-avbildningene for den vertsbaserte agenten i leksjon 4 og AKS-agenten i leksjon 8 fra de fastlåste kravene, og tester `/readiness` for hver av dem. Den kjører `azd ai agent doctor --local-only` med et ikke-rutbart testendepunkt på hver `azure.yaml` i kursets (vertsbaserte, administrerte testmiljø og [AKS-vertsbaserte](./lesson-8-hosted-agents-on-aks/README.md) i dag). Pull-forespørsler bruker fastlåste azd- og utvidelsesversjoner (`.github/azd-extensions.txt`); den ukentlige kjøringen installerer også den nyeste versjonen med `azd ext install microsoft.foundry`. Den distribuerer ikke en agent. |
| Syntaks for arbeidsflyter | CI kjører actionlint på arbeidsflyten for kurset og distribusjons- og evalueringmalene i leksjon 13. Kjør lokalt `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumenterte azd-kommandoer | `python .github/scripts/check_azd_docs.py` kontrollerer Markdown-eksempler og GitHub Actions `run:` blokker og feiler hvis en `azd` kommando, underkommando eller et flagg mangler i den installerte CLI-en. Kjør dette etter at du har installert utvidelsene som er oppført i `.github/azd-extensions.txt`; innlogging er ikke nødvendig. |
| Modellens livssyklus | I den ukentlige kjøringen `python .github/scripts/check_model_lifecycle.py` sammenligner hver modell som er nevnt i kildene med [avviklingsplanen i Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Den varsler 180 dager før avvikling og feiler 60 dager før. |
| Dokumentasjon og syntaks | CI kompilerer Python-filer som spores, og kontrollerer lokale baner, ankerlenker og offentlige lenker i kildens Markdown. Genererte oversettelser redigeres ikke. |

**Dette krever Azure:** Lokale kontroller kan ikke fastslå om en modell er tilgjengelig i regionen din, om en identitet kan lese dataene dine, eller om en agent gir et nyttig svar. Hvis du vil røykprøve en **eksisterende** distribusjon, kjør **Foundry-kursvalidering → Kjør arbeidsflyt** på `main`. Velg `hosted`, `prompt`, eller `harness` og oppgi det tilhørende agentnavnet. Prompt-/testmiljøkontrollen bekrefter det lagrede kjøremiljøet, sender en prompt gjennom agentens omfangsbegrensede Responses-endepunkt, krever fullført svar med tekst som ikke er tom, og rydder opp i samtalen. Den vertsbaserte kontrollen bruker [røykprøvene i leksjon 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Ingen av jobbene distribuerer en agent.

Konfigurer repositorievariabelen `FOUNDRY_PROJECT_ENDPOINT`og hemmelighetene `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` og `AZURE_SUBSCRIPTION_ID` for en [GitHub-identitet med OIDC-føderering](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) med **Foundry User** -tilgang til testprosjektet. Modell- og verktøykall kan medføre kostnader. Bruk [leksjon 3](./lesson-3-agent-evals/README.md) for kvalitetsvurdering; en vellykket røykprøve er ikke en kvalitetspoengsum.

## 🎒 Andre kurs

Teamet vårt lager andre kurs! Ta en titt på:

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
 
### Generativ AI-serie
[![Generativ AI for nybegynnere](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Kjerneopplæring
[![Maskinlæring for nybegynnere](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datavitenskap for nybegynnere](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI for nybegynnere](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersikkerhet for nybegynnere](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Nettutvikling for nybegynnere](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT for nybegynnere](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-utvikling for nybegynnere](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-serien
[![Copilot for AI-assistert programmering](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot for C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-eventyret](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Bidra

Dette prosjektet ønsker bidrag og forslag velkommen. De fleste bidrag krever at du godtar en
Contributor License Agreement (CLA) der du erklærer at du har rett til å gi oss
rettighetene til å bruke bidraget ditt. Du finner mer informasjon på <https://cla.opensource.microsoft.com>.

Når du sender inn en pull-forespørsel, vil en CLA-robot automatisk avgjøre om du må oppgi
en CLA og merke pull-forespørselen på riktig måte (for eksempel med en statuskontroll eller kommentar). Følg instruksjonene
fra roboten. Du trenger bare å gjøre dette én gang for alle repositorier som bruker CLA-en vår.

Dette prosjektet følger [Microsofts retningslinjer for god oppførsel i åpen kildekode](https://opensource.microsoft.com/codeofconduct/).
Du finner mer informasjon i [ofte stilte spørsmål om retningslinjene for god oppførsel](https://opensource.microsoft.com/codeofconduct/faq/) eller ved å
kontakte [opencode@microsoft.com](mailto:opencode@microsoft.com) hvis du har flere spørsmål eller kommentarer.

## Varemerker

Dette prosjektet kan inneholde varemerker eller logoer for prosjekter, produkter eller tjenester. Autorisert bruk av Microsofts
varemerker eller logoer er underlagt og må følge
[Microsofts retningslinjer for varemerker og merkevarebruk](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Bruk av Microsofts varemerker eller logoer i endrede versjoner av dette prosjektet må ikke skape forvirring eller antyde at Microsoft står som sponsor.
All bruk av varemerker eller logoer fra tredjeparter er underlagt retningslinjene til de aktuelle tredjepartene.

<a id="getting-help"></a>

## Få hjelp

Hvis du står fast eller har spørsmål om å lage AI-apper, kan du bli med i:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Hvis du har tilbakemeldinger om produktet eller oppdager feil mens du bygger, kan du gå til:

[![Microsoft Foundry-utviklerforum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokumentet er oversatt ved hjelp av AI-oversettelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selv om vi streber etter nøyaktighet, vær oppmerksom på at automatiske oversettelser kan inneholde feil eller unøyaktigheter. Det opprinnelige dokumentet på originalspråket skal betraktes som den autoritative kilden. For kritisk informasjon anbefales profesjonell menneskelig oversettelse. Vi er ikke ansvarlige for eventuelle misforståelser eller feiltolkninger som oppstår ved bruk av denne oversettelsen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->