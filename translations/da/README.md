# Byg AI-agenter fra bunden til produktion

![Byg AI-agenter fra bunden til produktion](../../translated_images/da/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Understøttelse af flere sprog

#### Oversættelser vedligeholdes med [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisk](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgarsk](../bg/README.md) | [Burmesisk (Myanmar)](../my/README.md) | [Kinesisk (Forenklet)](../zh-CN/README.md) | [Kinesisk (Traditionelt, Hongkong)](../zh-HK/README.md) | [Kinesisk (Traditionelt, Macao)](../zh-MO/README.md) | [Kinesisk (Traditionelt, Taiwan)](../zh-TW/README.md) | [Kroatisk](../hr/README.md) | [Tjekkisk](../cs/README.md) | [Dansk](./README.md) | [Hollandsk](../nl/README.md) | [Estisk](../et/README.md) | [Finsk](../fi/README.md) | [Fransk](../fr/README.md) | [Tysk](../de/README.md) | [Græsk](../el/README.md) | [Hebraisk](../he/README.md) | [Hindi](../hi/README.md) | [Ungarsk](../hu/README.md) | [Indonesisk](../id/README.md) | [Italiensk](../it/README.md) | [Japansk](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreansk](../ko/README.md) | [Litauisk](../lt/README.md) | [Malajisk](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalesisk](../ne/README.md) | [Nigeriansk pidgin](../pcm/README.md) | [Norsk](../no/README.md) | [Persisk (Farsi)](../fa/README.md) | [Polsk](../pl/README.md) | [Portugisisk (Brasilien)](../pt-BR/README.md) | [Portugisisk (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumænsk](../ro/README.md) | [Russisk](../ru/README.md) | [Serbisk (Kyrillisk)](../sr/README.md) | [Slovakisk](../sk/README.md) | [Slovensk](../sl/README.md) | [Spansk](../es/README.md) | [Swahili](../sw/README.md) | [Svensk](../sv/README.md) | [Tagalog (Filippinsk)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Tyrkisk](../tr/README.md) | [Ukrainsk](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesisk](../vi/README.md)

> **Foretrækker du at klone lokalt?**
>
> Dette lager indeholder oversættelser til over 50 sprog, hvilket øger downloadstørrelsen betydeligt. Hvis du vil klone uden oversættelser, skal du bruge sparse checkout:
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
> Så får du alt, hvad du skal bruge for at gennemføre kurset, med en meget hurtigere download.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Et kursus, der lærer dig det grundlæggende i AI-agenters udviklingslivscyklus

[![GitHub-licens](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](../../LICENSE)
[![GitHub-bidragydere](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-issues](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull requests](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Vi byder PR'er velkommen](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Kom godt i gang

Dette kursus indeholder lektioner, der gennemgår det grundlæggende i at bygge og udrulle AI-agenter.

Hver lektion bygger videre på den foregående, så vi anbefaler, at du begynder fra starten og arbejder dig frem til slutningen.

Hvis du vil udforske flere emner om AI-agenter, kan du se [Kursus om AI-agenter for begyndere](https://aka.ms/ai-agents-beginners).

### Mød andre kursister, og få svar på dine spørgsmål

Hvis du går i stå eller har spørgsmål om at bygge AI-agenter, kan du deltage i vores dedikerede Discord-kanal på [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

<a id="what-you-need"></a>

### Det skal du bruge

Lektion 1 og 5 fokuserer på design- og produktionsbeslutninger. De øvrige lektioner indeholder eksempler, der kan køres. Du kan [forke dette lager](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) for at oprette din egen kopi.

Dette kursus bruger i øjeblikket følgende:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — et projekt med en udrullet **GPT-5-serie** model (for eksempel `gpt-5.1`). Brug **ikke** de udfasede GPT-4o- / eller GPT-4.1-modeller.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — log ind med `az login` før du kører et eksempel
- **Python 3.12 eller nyere**

Sørg for, at du har adgang til disse tjenester, før du går i gang.

**Modellernes livscyklus:** Foundry-modeller udfases efter en offentliggjort tidsplan. Pr. 10. december 2026 angiver Microsoft Learn, at `gpt-5-codex` (kodningsagentens model) udfases den **17. marts 2027** og `gpt-5.1` den **13. juli 2027**; nyere GPT-5- og GPT-6-modeller er generelt tilgængelige. De fleste eksempler på tekstagenter læser udrulningsnavnet fra en miljøvariabel, f.eks. `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` eller `MODEL_DEPLOYMENT`; nogle kræver den, mens andre har en standardværdi. Hvis du vil skifte til en nyere model, skal du udrulle den og ændre eksemplets variabel eller den gemte agentkonfiguration. Nogle få manifestfiler angiver en model direkte, herunder `azure.yaml`i lektion 8. Se [tidsplanen for modeludfasning](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) før du går i gang. Et ugentligt CI-tjek advarer, når en model, der nævnes i dette kursus, nærmer sig udfasning.

### Udvikling i en container

Den [devcontainer-konfiguration](../../.devcontainer/devcontainer.json) bruger det offentligt tilgængelige
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` image og indeholder Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI samt Python- og Bicep-
udvidelser til VS Code. Den fungerer også i GitHub Codespaces. `3-` præfikset fastlåser
imagens overordnede version; `3.12` fastlåser Python til den version, der bruges af kursets CI.
Opsætning af containeren kræver hverken et privat register eller login til Azure.

1. Til lokal udvikling skal du installere Docker Desktop (eller et andet Docker-kompatibelt runtime-miljø) samt VS Code-udvidelsen **Dev Containers** og derefter starte Docker.
2. Åbn dette lager i VS Code, og kør **Dev Containers: Genåbn i container** fra kommandopaletten, eller opret et Codespace til lageret.
3. Vent på, at opsætningen installerer Python-afhængighederne fra roden i `/home/vscode/.venvs/course`, som automatisk vælges til Python og nye terminaler. Aktivér ikke et virtuelt miljø, der er oprettet på dit værtsoperativsystem.
4. Opret en `.env` i roden fra [`.env.example`](../../.env.example), og bevar eventuelle eksisterende værdier. Udfyld derefter indstillingerne for dit Microsoft Foundry-projekt og din model.
5. Log ind i containerens terminal med `az login --use-device-code`. Til lektioner om udrulning skal du også køre `azd auth login --use-device-code`.

Følg instruktionerne i lektionen for at køre eksemplerne. DevUI-portene **8090-8096**, A2A-
serverporten **9000**, og ChatKit-portene **3000** og **8001** videresendes automatisk.
Der startes ingen agenter, og der klargøres ingen Azure-ressourcer under opsætningen af containeren.

Lektion 4 har yderligere afhængigheder til backend, hostede agenter og frontend. Følg dens
[installationsvejledning](./lesson-4-agentdeployment/README.md), og brug separate
virtuelle miljøer til dens Python-komponenter, så hver komponent bruger sine egne afhængigheder.
Installer frontend-pakker med `npm ci`
fra dens frontend-mappe.

Python 3.12 i udviklingscontaineren kan køre kursets eksempler og ChatKit. Til selve den
hostede runtime skal du bruge dens Python 3.13-Dockerfile eller lektionens `azd` kilde-
udrulning; begge vælger runtime uafhængigt af udviklingscontaineren.

Når du bruger browserbaserede GitHub Codespaces, skal du starte frontend fra den pågældende mappe
med dens videresendte værtsnavn udtrykkeligt tilladt ved at køre
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Containeren har adgang til Docker-dæmonen på værten, så den kan bygge images til lektion 4. Åbn kun
lagre, du har tillid til, i containeren, da Docker-adgang giver kontrol over værtens dæmon.
Azure-legitimationsoplysninger monteres ikke fra din vært; log ind igen inde i containeren
efter genopbygning. Eksisterende `.env` filer overskrives aldrig af opsætningen af containeren.

> **💰 Omkostninger og oprydning.** De praktiske lektioner opretter rigtige Azure-ressourcer — et Microsoft Foundry-
> projekt, en modeludrulning, et vektorbaseret lager og (i lektion 4–6) hostede agenter og værktøjskasser.
> Disse kan medføre omkostninger, så længe de findes. Når du er færdig med en lektion — eller kurset — skal du slette de
> ressourcer, du ikke længere har brug for. Den enkleste metode er at placere alt i en dedikeret ressource-
> gruppe og slette hele gruppen, når du er færdig:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kan også slette enkelte agenter, vektorbaserede lagre og værktøjskasser fra Foundry-portalen.

> **Bemærkning om modeller.** Dette kursus bruger **Microsoft Foundry**. til at levere alle modeller. Det **bruger ikke**
> modeller fra *GitHub Models*, , som blev udfaset den **30. juli 2026** — Microsoft Foundry er den
> officielle migrationsvej. Hvis du har ældre kode, der kalder GitHub Models, skal du i stedet pege den mod en Foundry-
> modeludrulning.

Begynd med [Valg af agenttype](./lesson-1-agent-design/README.md#choosing-an-agent-type)
for at sammenligne Foundry-prompt- og hostede agenter, Microsoft Copilot-harnessen **(i forhåndsvisning)** i
Foundry samt Microsoft 365 Copilot-agenter. Kurset holder Developer Onboarding Agents
logik i din kode, mens Foundry står for produktionshosting.

Kør [laboratoriet med den gemte promptagent og den administrerede harness](./lesson-2-agent-development/saved-agents/README.md). Standardpromptagenten returnerer en onboarding-tjekliste. Harness-eksemplet gemmer den i et samtalearbejdsområde og læser den tilbage ved næste tur. Brug [lektion 4](./lesson-4-agentdeployment/README.md) i stedet, når du har brug for, at Foundry kører din egen Python-proces. Se [Foundrys tilgængelighedstabel](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) før du vælger en model, et værktøj eller et runtime-miljø i forhåndsvisning.

## 🗃️ Lektioner

| **Lektion**         | **Beskrivelse**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentdesign](./lesson-1-agent-design/README.md)       | En introduktion til vores anvendelsestilfælde med en "Developer Onboarding"-agent, og hvordan man designer effektive agenter  |
| [Agentudvikling](./lesson-2-agent-development/README.md)  | Ved hjælp af Microsoft Agent Framework (MAF)opbygger du et sæt specialiserede agenter, der hjælper nye udviklere med onboarding.       |
| [Agentevalueringer](./lesson-3-agent-evals/README.md)  | Find ud af, hvor godt vores AI-agenter klarer sig, og hvordan de kan forbedres, ved hjælp af Microsoft Foundry. |
| [Agentudrulning](./lesson-4-agentdeployment/README.md)   | Se, hvordan du udruller en AI-agent til produktion ved hjælp af Microsoft Foundry-hostede agenter og OpenAI ChatKit.       |
| [Produktionshostede agenter](./lesson-5-hosted-agents-production/README.md)   | Tag en hostet agent hele vejen til virksomhedsproduktion: hostede agenter kontra kapabilitetsværter, egen lagring, hukommelse og styring.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definér værktøjer én gang, og administrér dem centralt: byg en værktøjskasse, brug den fra en agent via ét MCP-slutpunkt, og versionsstyr værktøjer sikkert.       |
| [Multiagent og A2A](./lesson-7-multi-agent-a2a/README.md)   | Sammensæt agenter som netværksbaserede tjenester: eksponér en agent via den åbne Agent-to-Agent- (A2A) -protokol, og brug en ekstern agent som en peer.       |
| [Hostede agenter på dit eget AKS (Forhåndsvisning)](./lesson-8-hosted-agents-on-aks/README.md)   | Kør en hostet agent på en Kubernetes-klynge, du selv administrerer: medbring dit eget AKS, den fælles driftsmodel, en forhåndskontrol af klyngen og en gennemgang af implementeringen.       |
| [Agent Optimizer (Forhåndsvisning)](./lesson-9-agent-optimizer/README.md)   | Forbedr en agent med en evalueringsdrevet proces: bedøm en baseline, lad Agent Optimizer foreslå kandidater, og gennemgå og anvend derefter den bedste.       |
| [Rutiner (Forhåndsvisning)](./lesson-10-routines/README.md)   | Kør en agent efter en tidsplan eller som reaktion på en hændelse, læs kørselsoversigten, og slet rutiner, så de holder op med at bruge tokens.       |
| [Stemmeagenter](./lesson-11-voice-agents/README.md)   | Giv en agent en stemme: opret en administreret stemmeagent, tal med den fra Python uden mikrofon, og gennemgå hændelsesforløbet, ventetiden og sikkerheden.       |
| [Produktionsovervågning](./lesson-12-production-monitoring/README.md)   | Drift af en agent efter lanceringen: send sporingsdata til Application Insights, forespørg på dem med KQL, og bedøm live trafik med løbende evaluering (forhåndsvisning).       |
| [CI/CD til agenter](./lesson-13-agent-cicd/README.md)   | Undgå, at agenter går tilbage: kør evalueringer og smoke tests i GitHub Actions, og promover en testet version til produktion.       |
| [Hukommelse og færdigheder (Forhåndsvisning)](./lesson-14-memory-and-skills/README.md)   | Giv en agent langtidshukommelse på tværs af samtaler, og pak genbrugelige, versionsstyrede færdigheder, som du knytter til agenter.       |


<a id="validate-the-samples"></a>

## Validér eksemplerne

Arbejdsgangen [til validering af kurset](../../.github/workflows/smoke-test-hosted-agent.yml) kører ved pull requests, pushes til `main`, og ugentligt. Den ugentlige kørsel fanger ændringer uden for dette repo, herunder afhængigheder, nye udgivelser af azd eller Foundry-udvidelser samt flyttet dokumentation. Disse jobs kræver netværksadgang for at installere pakker, men **ingen Azure-konto, modelimplementering, PAT eller ægte `.env`**.

| Kontrol | Genskab lokalt |
| --- | --- |
| adfærd for Python-eksempler og SDK-kompatibilitet | Brug et **separat virtuelt miljø** i roden af repository'et (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, som svarer til dets runtime), og `lesson-4-agentdeployment/chatkit-server` (3.12). Kør i hver af dem `python -m pip install -r requirements.txt`, `python -m pip check`, derefter `python -m unittest discover -v -s tests`. |
| Dev-container | CI bygger hele `.devcontainer` konfigurationen, inklusive dens funktioner og `postCreateCommand`, og kører derefter `python -m pip check` og testpakken i roden som `vscode` i kursets virtuelle miljø. Genskab dette ved at genopbygge dev-containeren i VS Code eller Codespaces og køre disse kontroller i dens terminal. Repository'ets kontrakttest kræver også, at dets Python-version stemmer overens med kursets CI-matrix. |
| Repository-kontrakter | En del af testpakken i roden (`tests/test_repository_contracts.py`). Den fejler, hvis en azd-definition henviser til et manglende indgangspunkt, en Dockerfile eller en projektmappe, læser en udokumenteret variabel eller har en testpakke, som CI ikke kører. Den scanner også kilder efter udgåede modeller, ældre klienter og aktive identifikatorer eller hemmeligheder. |
| ChatKit-frontend | Fra `lesson-4-agentdeployment/chatkit-server/frontend`køres `npm ci` og `npm run build` med Node.js 22. |
| Pakning til implementering | CI kompilerer den valgfrie registry-Bicep, bygger Docker-aftryk til Lesson 4's hostede agent og Lesson 8's AKS-agent ud fra deres fastlåste afhængigheder og tester `/readiness` på hver af dem. Den kører `azd ai agent doctor --local-only` med et ikke-routbart testslutpunkt ved hver `azure.yaml` i kursets (hostede, administrerede harness og [AKS-hostede](./lesson-8-hosted-agents-on-aks/README.md) i dag). Pull requests bruger fastlåste versioner af azd og udvidelser (`.github/azd-extensions.txt`); den ugentlige kørsel installerer også de nyeste med `azd ext install microsoft.foundry`. Den implementerer ikke en agent. |
| Workflow-syntaks | CI kører actionlint på kursets workflow og Lesson 13's skabeloner til implementering og evaluering. Kør lokalt `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumenterede azd-kommandoer | `python .github/scripts/check_azd_docs.py` kontrollerer Markdown-eksempler og GitHub Actions- `run:` blokke og fejler, hvis en `azd` kommando, underkommando eller et flag mangler i den installerede CLI. Kør det efter installation af udvidelserne, der er angivet i `.github/azd-extensions.txt`; det kræver ikke login. |
| Modellivscyklus | I den ugentlige kørsel `python .github/scripts/check_model_lifecycle.py` sammenligner alle modeller, der er nævnt i kilderne, med [Learn's tidsplan for udfasning](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Den advarer 180 dage før udfasning og fejler 60 dage før. |
| Dokumentation og syntaks | CI kompilerer sporede Python-filer og kontrollerer lokale stier, ankre og offentlige links i kildens Markdown. Genererede oversættelser redigeres ikke. |

**Hvad kræver Azure:** Lokale kontroller kan ikke fastslå, om en model er tilgængelig i din region, om en identitet kan læse dine data, eller om en agent giver et brugbart svar. Hvis du vil smoke-teste en **eksisterende** implementering, skal du køre **Foundry-kursusvalidering → Kør workflow** på `main`. Vælg `hosted`, `prompt`, eller `harness` og angiv det tilsvarende agentnavn. Prompt-/harness-kontrollen bekræfter det gemte runtime-miljø, sender en prompt via agentens Responses-slutpunkt, kræver en fuldført besked med ikke-tom tekst og rydder op i samtalen. Den hostede kontrol bruger [Lesson 4's smoke test-tilfælde](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Ingen af jobbene implementerer en agent.

Konfigurér repository-variablen `FOUNDRY_PROJECT_ENDPOINT`, og hemmelighederne `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` og `AZURE_SUBSCRIPTION_ID` for en [GitHub-identitet, der er federeret via OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) med **Foundry User** adgang til testprojektet. Model- og værktøjskald kan medføre omkostninger. Brug [Lesson 3](./lesson-3-agent-evals/README.md) til kvalitetsevaluering; en vellykket smoke test er ikke en kvalitetsvurdering.

## 🎒 Andre kurser

Vores team udarbejder andre kurser! Se også:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j for begyndere](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js for begyndere](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain for begyndere](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenter
[![AZD for begyndere](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI for begyndere](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP for begyndere](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI-agenter for begyndere](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generativ AI-serie
[![Generativ AI for begyndere](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Grundlæggende læring
[![Maskinlæring for begyndere](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datavidenskab for begyndere](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI for begyndere](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersikkerhed for begyndere](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webudvikling for begyndere](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT for begyndere](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-udvikling for begyndere](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-serie
[![Copilot til AI-parprogrammering](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot til C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-eventyr](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Bidrag

Dette projekt tager imod bidrag og forslag. De fleste bidrag kræver, at du accepterer en
Contributor License Agreement (CLA) og erklærer, at du har ret til og faktisk giver os
rettighederne til at bruge dit bidrag. Du kan finde flere oplysninger på <https://cla.opensource.microsoft.com>.

Når du indsender en pull request, afgør en CLA-bot automatisk, om du skal indsende
en CLA, og tilføjer relevante oplysninger til PR'en (f.eks. statuskontrol eller kommentar). Følg blot vejledningen
fra botten. Du skal kun gøre dette én gang på tværs af alle repositories, der bruger vores CLA.

Dette projekt har tilsluttet sig [Microsofts adfærdskodeks for open source](https://opensource.microsoft.com/codeofconduct/).
Du kan få flere oplysninger i [ofte stillede spørgsmål om adfærdskodeksen](https://opensource.microsoft.com/codeofconduct/faq/) eller
kontakte [opencode@microsoft.com](mailto:opencode@microsoft.com) med yderligere spørgsmål eller kommentarer.

## Varemærker

Dette projekt kan indeholde varemærker eller logoer for projekter, produkter eller tjenester. Autoriseret brug af Microsofts
varemærker eller logoer er underlagt og skal overholde
[Microsofts retningslinjer for varemærker og brand](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Brug af Microsofts varemærker eller logoer i ændrede versioner af dette projekt må ikke skabe forvirring eller antyde, at Microsoft står som sponsor.
Al brug af tredjeparts varemærker eller logoer er underlagt de pågældende tredjeparters politikker.

<a id="getting-help"></a>

## Få hjælp

Hvis du går i stå eller har spørgsmål om at bygge AI-apps, kan du deltage i:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Hvis du har feedback om produktet eller støder på fejl under udviklingen, kan du besøge:

[![Microsoft Foundry-udviklerforum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfraskrivelse**:
Dette dokument er blevet oversat ved hjælp af AI-oversættelsestjenesten [Co-op Translator](https://github.com/Azure/co-op-translator). Selvom vi bestræber os på nøjagtighed, skal du være opmærksom på, at automatiserede oversættelser kan indeholde fejl eller unøjagtigheder. Det originale dokument på dets oprindelige sprog bør betragtes som den autoritative kilde. For kritisk information anbefales professionel menneskelig oversættelse. Vi påtager os intet ansvar for misforståelser eller fejltolkninger, der opstår som følge af brugen af denne oversættelse.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->