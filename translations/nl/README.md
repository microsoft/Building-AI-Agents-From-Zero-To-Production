# AI-agenten bouwen van nul tot productie

![AI-agenten bouwen van nul tot productie](../../translated_images/nl/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Meertalige ondersteuning

#### Vertalingen onderhouden met [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisch](../ar/README.md) | [Bengaals](../bn/README.md) | [Bulgaars](../bg/README.md) | [Birmees (Myanmar)](../my/README.md) | [Chinees (Vereenvoudigd)](../zh-CN/README.md) | [Chinees (Traditioneel, Hongkong)](../zh-HK/README.md) | [Chinees (Traditioneel, Macau)](../zh-MO/README.md) | [Chinees (Traditioneel, Taiwan)](../zh-TW/README.md) | [Kroatisch](../hr/README.md) | [Tsjechisch](../cs/README.md) | [Deens](../da/README.md) | [Nederlands](./README.md) | [Ests](../et/README.md) | [Fins](../fi/README.md) | [Frans](../fr/README.md) | [Duits](../de/README.md) | [Grieks](../el/README.md) | [Hebreeuws](../he/README.md) | [Hindi](../hi/README.md) | [Hongaars](../hu/README.md) | [Indonesisch](../id/README.md) | [Italiaans](../it/README.md) | [Japans](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreaans](../ko/README.md) | [Litouws](../lt/README.md) | [Maleis](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalees](../ne/README.md) | [Nigeriaans pidgin](../pcm/README.md) | [Noors](../no/README.md) | [Perzisch (Farsi)](../fa/README.md) | [Pools](../pl/README.md) | [Portugees (Brazilië)](../pt-BR/README.md) | [Portugees (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Roemeens](../ro/README.md) | [Russisch](../ru/README.md) | [Servisch (Cyrillisch)](../sr/README.md) | [Slowaaks](../sk/README.md) | [Sloveens](../sl/README.md) | [Spaans](../es/README.md) | [Swahili](../sw/README.md) | [Zweeds](../sv/README.md) | [Tagalog (Filipijns)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Turks](../tr/README.md) | [Oekraïens](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamees](../vi/README.md)

> **Liever lokaal klonen?**
>
> Deze repository bevat vertalingen in meer dan 50 talen, waardoor de download aanzienlijk groter wordt. Gebruik sparse checkout om te klonen zonder de vertalingen:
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
> Zo krijg je alles wat je nodig hebt om de cursus te volgen, met een veel snellere download.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Een cursus over de grondbeginselen van de ontwikkelingscyclus van AI-agenten

[![GitHub-licentie](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-bijdragers](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-issues](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull-aanvragen](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR's welkom](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Aan de slag

Deze cursus bevat lessen over de grondbeginselen van het bouwen en implementeren van AI-agenten.

Elke les bouwt voort op de vorige. Daarom raden we aan om bij het begin te starten en de lessen op volgorde tot het einde te doorlopen.

Als je meer wilt weten over onderwerpen rond AI-agenten, kun je de [Cursus AI-agenten voor beginners](https://aka.ms/ai-agents-beginners).

### Ontmoet andere cursisten en krijg antwoord op je vragen

Loop je vast of heb je vragen over het bouwen van AI-agenten? Word dan lid van ons speciale Discord-kanaal in de [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Wat je nodig hebt

Les 1 en 5 richten zich op ontwerp- en productieoverwegingen. De overige lessen bevatten uitvoerbare voorbeelden. Je kunt [een fork van deze repository maken](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) om je eigen kopie te maken.

Deze cursus gebruikt momenteel het volgende:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — een project met een geïmplementeerd **GPT-5-serie** model (bijvoorbeeld `gpt-5.1`). Gebruik **niet** de uitgefaseerde GPT-4o- en / GPT-4.1-modellen.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — meld je aan met `az login` voordat je een voorbeeld uitvoert
- **Python 3.12 of hoger**

Zorg dat je toegang hebt tot deze services voordat je aan de slag gaat.

**Modellevenscyclus:** Foundry-modellen worden volgens een gepubliceerd schema uitgefaseerd. Op 10 december 2026 vermeldt Microsoft Learn dat `gpt-5-codex` (het model van de codeeragent) wordt uitgefaseerd op **17 maart 2027** en `gpt-5.1` op **13 juli 2027**; nieuwere GPT-5- en GPT-6-modellen algemeen beschikbaar zijn. De meeste voorbeelden van tekstagenten lezen de implementatienaam uit een omgevingsvariabele zoals `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` of `MODEL_DEPLOYMENT`; sommige vereisen deze variabele, terwijl andere een standaardwaarde gebruiken. Als je wilt overstappen op een nieuwer model, implementeer je dit en wijzig je de variabele van het voorbeeld of de opgeslagen agentconfiguratie. In enkele manifesten wordt een model rechtstreeks ingesteld, zoals in les 8: `azure.yaml`. Controleer het [uitfaseringsschema van modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) voordat je begint. Een wekelijkse CI-controle waarschuwt wanneer een model dat in deze cursus wordt genoemd bijna wordt uitgefaseerd.

### Ontwikkelen in een container

De [devcontainer-configuratie](../../.devcontainer/devcontainer.json) gebruikt de openbare
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` image en bevat Python 3.12,
Node.js 22, Azure CLI en Azure Developer CLI (`azd`), Docker CLI en de Python- en Bicep-
extensies voor VS Code. De configuratie werkt ook in GitHub Codespaces. Het `3-` voorvoegsel legt de hoofdversie van de
image vast; `3.12` legt Python vast op de versie die wordt gebruikt door de cursus-CI.
Voor het instellen van de container is geen privaat register of aanmelding bij Azure nodig.

1. Installeer voor lokale ontwikkeling Docker Desktop (of een andere Docker-compatibele runtime) en de VS Code-extensie **Dev Containers** , en start vervolgens Docker.
2. Open deze repository in VS Code en voer **Dev Containers: Reopen in Container** uit via het opdrachtenpalet, of maak een Codespace voor de repository.
3. Wacht tot de installatie de Python-vereisten in de hoofdmap installeert, `/home/vscode/.venvs/course`, die automatisch wordt geselecteerd voor Python en nieuwe terminals. Activeer geen virtuele omgeving die op je hostbesturingssysteem is aangemaakt.
4. Maak een `.env` in de hoofdmap op basis van [`.env.example`](../../.env.example), behoud eventuele bestaande waarden en vul de instellingen voor je Microsoft Foundry-project en model in.
5. Meld je in de terminal van de container aan met `az login --use-device-code`. Voer voor implementatielessen ook uit `azd auth login --use-device-code`.

Volg de instructies in de les om voorbeelden uit te voeren. De poorten van DevUI **8090-8096**, en de A2A-
serverpoort **9000**, en de ChatKit-poorten **3000** en **8001** worden automatisch doorgestuurd.
Tijdens het instellen van de container worden geen agents gestart en geen Azure-resources ingericht.

Les 4 heeft aanvullende afhankelijkheden voor de backend, gehoste agent en frontend. Volg de
[installatie-instructies](./lesson-4-agentdeployment/README.md), en gebruik afzonderlijke
virtuele omgevingen voor de Python-onderdelen, zodat elk onderdeel zijn eigen vereisten gebruikt.
Installeer frontendpakketten met `npm ci`
vanuit de frontendmap.

Met Python 3.12 in de devcontainer kun je de cursusvoorbeelden en ChatKit uitvoeren. Voor de
gehoste runtime zelf gebruik je de Python 3.13-Dockerfile of de `azd` broncode-
implementatie van de les; beide selecteren de runtime onafhankelijk van de devcontainer.

Start je de frontend in GitHub Codespaces via de browser, dan voer je deze vanuit die map uit
en geef je expliciet toestemming voor de doorgestuurde hostnaam door het volgende uit te voeren
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

De devcontainer heeft toegang tot de Docker-daemon van de host om images voor les 4 te bouwen. Open er alleen
vertrouwde repositories in, omdat Docker-toegang controle over de daemon van de host geeft.
Azure-referenties worden niet vanuit je host gekoppeld; meld je na het opnieuw bouwen
opnieuw aan in de container. Bestaande `.env` bestanden worden tijdens het instellen van de container nooit overschreven.

> **💰 Kosten en opschonen.** In de praktijklessen worden echte Azure-resources aangemaakt: een Microsoft Foundry-
> project, een modelimplementatie, een vectorstore en (in de lessen 4–6) gehoste agents en toolboxes.
> Deze kunnen kosten met zich meebrengen zolang ze bestaan. Verwijder na afloop van een les — of de cursus — de
> resources die je niet meer nodig hebt. De eenvoudigste aanpak is om alles in een speciale resourcegroep te plaatsen
> en de hele groep te verwijderen wanneer je klaar bent:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Je kunt ook afzonderlijke agents, vectorstores en toolboxes verwijderen vanuit de Foundry-portal.

> **Opmerking over modellen.** Deze cursus gebruikt voor alle modellen **Microsoft Foundry**. en **niet**
> de service *GitHub Models*, , die op **30 juli 2026** is uitgefaseerd — Microsoft Foundry is het
> officiële migratiepad. Als je oudere code hebt die GitHub Models aanroept, richt die dan op een Foundry-
> modelimplementatie.

Begin met [Een agenttype kiezen](./lesson-1-agent-design/README.md#choosing-an-agent-type)
om Foundry-promptagents en gehoste agents, het Microsoft Copilot-harnas **((preview))** in
Foundry en Microsoft 365 Copilot-agents te vergelijken. De cursus houdt de
logica van de Developer Onboarding Agent in je code, terwijl Foundry de hosting in productie beheert.

Voer de volgende uit om het verschil in code te zien: [lab met de opgeslagen promptagent en het beheerde harnas](./lesson-2-agent-development/saved-agents/README.md). De standaardpromptagent retourneert een onboardingchecklist. Het harnasvoorbeeld slaat deze op in een gesprekswerkruimte en leest hem tijdens de volgende beurt weer uit. Gebruik [Les 4](./lesson-4-agentdeployment/README.md) in plaats daarvan als je wilt dat Foundry je eigen Python-proces uitvoert. Controleer de [beschikbaarheidstabel van Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) voordat je een model, tool of previewruntime kiest.

## 🗃️ Lessen

| **Les**         | **Beschrijving**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentontwerp](./lesson-1-agent-design/README.md)       | Een kennismaking met onze usecase voor de Developer Onboarding-agent en het ontwerpen van effectieve agents  |
| [Agentontwikkeling](./lesson-2-agent-development/README.md)  | Met behulp van het Microsoft Agent Framework (MAF)bouw je een reeks gespecialiseerde agents die nieuwe ontwikkelaars helpen met hun onboarding.       |
| [Agentenevaluaties](./lesson-3-agent-evals/README.md)  | Ontdek met Microsoft Foundry hoe goed onze AI-agenten presteren en hoe je ze kunt verbeteren. |
| [Agentimplementatie](./lesson-4-agentdeployment/README.md)   | Ontdek met gehoste agents van Microsoft Foundry en OpenAI ChatKit hoe je een AI-agent in productie implementeert.       |
| [Gehoste agents in productie](./lesson-5-hosted-agents-production/README.md)   | Breng een gehoste agent naar productie op ondernemingsniveau: Hosted Agents versus Capability Hosts, je eigen opslag gebruiken, geheugen en governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definieer tools één keer en beheer ze centraal: bouw een toolbox, gebruik die vanuit een agent via één MCP-eindpunt en versieer tools veilig.       |
| [Multi-agent en A2A](./lesson-7-multi-agent-a2a/README.md)   | Stel agents samen als netwerkservices: stel een agent beschikbaar via het open Agent-to-Agent- (A2A) -protocol en gebruik een externe agent als peer.       |
| [Gehoste agents op je eigen AKS (Preview)](./lesson-8-hosted-agents-on-aks/README.md)   | Voer een gehoste agent uit op een Kubernetes-cluster dat je beheert: je eigen AKS, het gedeelde bedrijfsmodel, een preflightcontrole voor het cluster en een implementatiewalkthrough.       |
| [Agent Optimizer (Preview)](./lesson-9-agent-optimizer/README.md)   | Verbeter een agent met een evaluatiegestuurde cyclus: beoordeel een baseline, laat Agent Optimizer kandidaten voorstellen en bekijk en pas vervolgens de beste kandidaat toe.       |
| [Routines (Preview)](./lesson-10-routines/README.md)   | Voer een agent volgens een schema of als reactie op een gebeurtenis uit, bekijk de uitvoeringsgeschiedenis en verwijder routines zodat ze geen tokens meer verbruiken.       |
| [Spraakagents](./lesson-11-voice-agents/README.md)   | Geef een agent een stem: maak een beheerde spraakagent, praat ermee vanuit Python zonder microfoon en behandel de gebeurtenissenstroom, latentie en beveiliging.       |
| [Productiemonitoring](./lesson-12-production-monitoring/README.md)   | Beheer een agent na de lancering: stuur traces naar Application Insights, doorzoek ze met KQL en beoordeel live verkeer met doorlopende evaluatie (preview).       |
| [CI/CD voor agents](./lesson-13-agent-cicd/README.md)   | Voorkom dat agents achteruitgaan: voer evaluaties en rooktests uit in GitHub Actions en promoot een geteste versie naar productie.       |
| [Geheugen en vaardigheden (Preview)](./lesson-14-memory-and-skills/README.md)   | Geef een agent langetermijngeheugen voor gesprekken en bundel herbruikbare, versiebeheerde vaardigheden die je aan agents koppelt.       |


## De voorbeelden valideren

De [validatieworkflow van de cursus](../../.github/workflows/smoke-test-hosted-agent.yml) wordt uitgevoerd bij pull-aanvragen, pushes naar `main`en wekelijks. De wekelijkse uitvoering vangt wijzigingen buiten deze opslagplaats op, waaronder afhankelijkheden, nieuwe releases van azd of Foundry-extensies en gewijzigde documentatie. Deze taken hebben netwerktoegang nodig om pakketten te installeren, maar **geen Azure-account, modelimplementatie, PAT of echte `.env`**.

| Controleren | Lokaal reproduceren |
| --- | --- |
| Gedrag van Python-voorbeelden en SDK-compatibiliteit | Gebruik een **afzonderlijke virtuele omgeving** in de hoofdmap van de opslagplaats (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, overeenkomstig de runtime), en `lesson-4-agentdeployment/chatkit-server` (3.12). Voer in elk ervan `python -m pip install -r requirements.txt`, `python -m pip check`uit en voer vervolgens `python -m unittest discover -v -s tests`. |
| Dev-container | CI bouwt de volledige `.devcontainer` configuratie, inclusief de functies en `postCreateCommand`, en voert vervolgens `python -m pip check` en de testsuite in de hoofdmap uit als `vscode` in de virtuele omgeving van de cursus. Bouw de dev-container opnieuw in VS Code of Codespaces en voer deze controles uit in de terminal om dit te reproduceren. Voor de contracttests van de opslagplaats moet de Python-versie ook overeenkomen met de CI-matrix van de cursus. |
| Contracten van de opslagplaats | Onderdeel van de testsuite in de hoofdmap (`tests/test_repository_contracts.py`). De test mislukt wanneer een azd-definitie verwijst naar een ontbrekend toegangspunt, Dockerfile of projectmap, een niet-gedocumenteerde variabele uitleest of een testsuite heeft die niet door CI wordt uitgevoerd. Ook wordt de broncode gescand op verouderde modellen, verouderde clients en actieve id's of geheimen. |
| ChatKit-frontend | Voer vanuit `lesson-4-agentdeployment/chatkit-server/frontend`uit `npm ci` en `npm run build` met Node.js 22. |
| Implementatieverpakking | CI compileert de optionele Bicep van het register, bouwt de Docker-images van de gehoste agent in les 4 en de AKS-agent in les 8 met hun vastgepinde vereisten en controleert `/readiness` op elk daarvan. Het voert `azd ai agent doctor --local-only` uit met een niet-routeerbaar test-eindpunt bij elke `azure.yaml` in de cursus (gehoste, beheerde testomgeving en [door AKS gehoste](./lesson-8-hosted-agents-on-aks/README.md) vandaag). Pull-aanvragen gebruiken vastgepinde versies van azd en extensies (`.github/azd-extensions.txt`); de wekelijkse uitvoering installeert ook de nieuwste versies met `azd ext install microsoft.foundry`. Er wordt geen agent geïmplementeerd. |
| Syntaxis van workflows | CI voert actionlint uit op de workflow van de cursus en de implementatie- en evaluatiesjablonen van les 13. Voer lokaal uit `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Gedocumenteerde azd-opdrachten | `python .github/scripts/check_azd_docs.py` controleert Markdown-voorbeelden en GitHub Actions `run:` blokken en mislukt wanneer een `azd` opdracht, subopdracht of vlag ontbreekt in de geïnstalleerde CLI. Voer dit uit nadat je de extensies hebt geïnstalleerd die worden vermeld in `.github/azd-extensions.txt`; aanmelden is niet nodig. |
| Levenscyclus van modellen | Tijdens de wekelijkse uitvoering `python .github/scripts/check_model_lifecycle.py` wordt elk model dat in de bronnen wordt genoemd vergeleken met [het uitfaseringsschema van Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Er wordt 180 dagen voor uitfasering een waarschuwing gegeven en 60 dagen ervoor mislukt de test. |
| Documentatie en syntaxis | CI compileert bijgehouden Python-bestanden en controleert lokale paden, ankers en openbare links in de bron-Markdown. Gegenereerde vertalingen worden niet bewerkt. |

**Waarvoor Azure nodig is:** Met lokale controles kan niet worden vastgesteld of een model beschikbaar is in je regio, een identiteit je gegevens kan lezen of een agent een bruikbaar antwoord geeft. Voer een rooktest uit op een **bestaande** implementatie met **Foundry-cursusvalidatie → Workflow uitvoeren** op `main`. Kies `hosted`, `prompt`, of `harness` en geef de bijbehorende agentnaam op. De/controle van de harness controleert de opgeslagen runtime, stuurt een prompt via het Responses-eindpunt van de agent en vereist voltooide, niet-lege tekst; daarna wordt het gesprek opgeruimd. De gehoste controle gebruikt de [rooktestgevallen van les 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Geen van beide taken implementeert een agent.

Configureer de variabele van de opslagplaats `FOUNDRY_PROJECT_ENDPOINT`en geheimen `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` en `AZURE_SUBSCRIPTION_ID` voor een [met OIDC gefedereerde GitHub-identiteit](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) met **Foundry User** toegang tot het testproject. Aanroepen van modellen en tools kunnen kosten met zich meebrengen. Gebruik [les 3](./lesson-3-agent-evals/README.md) voor kwaliteitsevaluatie; een geslaagde rooktest is geen kwaliteitsscore.

## 🎒 Andere cursussen

Ons team maakt ook andere cursussen! Bekijk:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j voor beginners](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js voor beginners](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain voor beginners](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agents
[![AZD voor beginners](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI voor beginners](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP voor beginners](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI-agents voor beginners](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatieve AI-serie
[![Generatieve AI voor beginners](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatieve AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatieve AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatieve AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Kernleertrajecten
[![ML voor beginners](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datawetenschap voor beginners](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI voor beginners](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cyberbeveiliging voor beginners](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webontwikkeling voor beginners](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT voor beginners](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-ontwikkeling voor beginners](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-serie
[![Copilot voor AI-ondersteund programmeren](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot voor C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-avontuur](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Bijdragen

Bijdragen en suggesties zijn welkom bij dit project. Voor de meeste bijdragen moet je akkoord gaan met een
Contributor License Agreement (CLA) waarin je verklaart dat je het recht hebt om ons
de rechten te verlenen om je bijdrage te gebruiken, en dat je dit ook daadwerkelijk doet. Ga voor meer informatie naar <https://cla.opensource.microsoft.com>.

Wanneer je een pull-aanvraag indient, bepaalt een CLA-bot automatisch of je
een CLA moet verstrekken en voorziet de pull-aanvraag van de juiste aanduiding (bijvoorbeeld een statuscontrole of opmerking). Volg gewoon de instructies
van de bot. Dit hoef je maar één keer te doen voor alle opslagplaatsen die onze CLA gebruiken.

Dit project heeft de [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/).
aangenomen. Zie voor meer informatie de [FAQ over de gedragscode](https://opensource.microsoft.com/codeofconduct/faq/) of
neem contact op met [opencode@microsoft.com](mailto:opencode@microsoft.com) als je nog vragen of opmerkingen hebt.

## Handelsmerken

Dit project kan handelsmerken of logo's bevatten voor projecten, producten of diensten. Geautoriseerd gebruik van handelsmerken of logo's van Microsoft
is onderworpen aan en moet voldoen aan
[de richtlijnen voor handelsmerken en merkgebruik van Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Gebruik van handelsmerken of logo's van Microsoft in aangepaste versies van dit project mag geen verwarring veroorzaken of de indruk wekken dat Microsoft de versie sponsort.
Elk gebruik van handelsmerken of logo's van derden valt onder het beleid van die derde partijen.

## Hulp krijgen

Loop je vast of heb je vragen over het bouwen van AI-apps? Neem dan deel aan:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Ga voor productfeedback of meldingen van fouten tijdens het bouwen naar:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->