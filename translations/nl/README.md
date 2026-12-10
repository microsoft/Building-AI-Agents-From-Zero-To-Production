# AI-agenten bouwen van nul tot productie

![AI-agenten bouwen van nul tot productie](../../translated_images/nl/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Meertalige ondersteuning

#### Vertalingen onderhouden met [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabisch](../ar/README.md) | [Bengaals](../bn/README.md) | [Bulgaars](../bg/README.md) | [Birmaans (Myanmar)](../my/README.md) | [Chinees (vereenvoudigd)](../zh-CN/README.md) | [Chinees (traditioneel, Hongkong)](../zh-HK/README.md) | [Chinees (traditioneel, Macau)](../zh-MO/README.md) | [Chinees (traditioneel, Taiwan)](../zh-TW/README.md) | [Kroatisch](../hr/README.md) | [Tsjechisch](../cs/README.md) | [Deens](../da/README.md) | [Nederlands](./README.md) | [Ests](../et/README.md) | [Fins](../fi/README.md) | [Frans](../fr/README.md) | [Duits](../de/README.md) | [Grieks](../el/README.md) | [Hebreeuws](../he/README.md) | [Hindi](../hi/README.md) | [Hongaars](../hu/README.md) | [Indonesisch](../id/README.md) | [Italiaans](../it/README.md) | [Japans](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreaans](../ko/README.md) | [Litouws](../lt/README.md) | [Maleis](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepalees](../ne/README.md) | [Nigeriaans Pidgin](../pcm/README.md) | [Noors](../no/README.md) | [Perzisch (Farsi)](../fa/README.md) | [Pools](../pl/README.md) | [Portugees (Brazilië)](../pt-BR/README.md) | [Portugees (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Roemeens](../ro/README.md) | [Russisch](../ru/README.md) | [Servisch (Cyrillisch)](../sr/README.md) | [Slowaaks](../sk/README.md) | [Sloveens](../sl/README.md) | [Spaans](../es/README.md) | [Swahili](../sw/README.md) | [Zweeds](../sv/README.md) | [Tagalog (Filipijns)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thais](../th/README.md) | [Turks](../tr/README.md) | [Oekraïens](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamees](../vi/README.md)

> **Liever lokaal klonen?**
>
> Deze repository bevat vertalingen in meer dan 50 talen, waardoor de download aanzienlijk groter is. Gebruik sparse checkout om de repository zonder vertalingen te klonen:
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
> Hiermee krijg je alles wat je nodig hebt om de cursus te voltooien, met een veel snellere download.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Een cursus die je de basisbeginselen van de ontwikkelingscyclus van AI-agenten leert

[![GitHub-licentie](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub-bijdragers](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-problemen](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull-aanvragen](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Pull requests welkom](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Aan de slag

Deze cursus bevat lessen over de basisbeginselen van het bouwen en implementeren van AI-agenten.

Elke les bouwt voort op de vorige, dus we raden aan om bij het begin te beginnen en de lessen op volgorde te doorlopen.

Als je meer wilt ontdekken over onderwerpen rond AI-agenten, kun je de [cursus AI Agents For Beginners](https://aka.ms/ai-agents-beginners) bekijken.

### Ontmoet andere cursisten en krijg antwoord op je vragen

Als je vastloopt of vragen hebt over het bouwen van AI-agenten, word dan lid van ons speciale Discord-kanaal op [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Wat je nodig hebt

Elke les heeft een eigen codevoorbeeld dat je lokaal kunt uitvoeren. Je kunt deze repository [forken](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) om je eigen exemplaar te maken.

Deze cursus maakt momenteel gebruik van het volgende:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — een project met een geïmplementeerd model uit de **GPT-5-serie** (bijvoorbeeld `gpt-5.1`). Gebruik **niet** de verouderde modellen GPT-4o / GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — meld je aan met `az login` voordat je een voorbeeld uitvoert
- **Python 3.12 of hoger**

Zorg ervoor dat je toegang hebt tot deze services voordat je aan de slag gaat.

> **💰 Kosten en opruimen.** De praktische lessen maken echte Azure-resources aan — een Microsoft Foundry
> -project, een modelimplementatie, een vectorstore en (in lessen 4–6) gehoste agenten en toolboxes.
> Hier kunnen kosten aan verbonden zijn zolang ze bestaan. Verwijder na afloop van een les — of van de cursus — de
> resources die je niet meer nodig hebt. De eenvoudigste aanpak is om alles in een speciale resourcegroep te plaatsen
> en de hele groep te verwijderen wanneer je klaar bent:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Je kunt ook afzonderlijke agenten, vectorstores en toolboxes verwijderen via de Foundry-portal.

> **Opmerking over modellen.** Deze cursus gebruikt **Microsoft Foundry** voor alle modellen. Er wordt **geen**
> gebruikgemaakt van *GitHub Models*, dat op **30 juli 2026** wordt uitgefaseerd — Microsoft Foundry is het
> officiële migratiepad. Als je oudere code hebt die GitHub Models aanroept, richt deze dan in plaats daarvan op een Foundry-
> modelimplementatie.

Meer opties voor modelhosting en services volgen binnenkort.

## 🗃️ Lessen

| **Les**         | **Beschrijving**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentontwerp](./lesson-1-agent-design/README.md)       | Een inleiding tot onze usecase 'Developer Onboarding Agent' en het ontwerpen van effectieve agenten  |
| [Agentontwikkeling](./lesson-2-agent-development/README.md)  | Bouw met Microsoft Agent Framework (MAF) een reeks gespecialiseerde agenten die nieuwe ontwikkelaars helpen bij hun onboarding.       |
| [Agentenevaluaties](./lesson-3-agent-evals/README.md)  | Ontdek met Microsoft Foundry hoe goed onze AI-agenten presteren en hoe je ze kunt verbeteren. |
| [Agentimplementatie](./lesson-4-agentdeployment/README.md)   | Bekijk met gehoste agenten van Microsoft Foundry en OpenAI ChatKit hoe je een AI-agent in productie implementeert.       |
| [Gehoste agenten in productie](./lesson-5-hosted-agents-production/README.md)   | Breng een gehoste agent naar productie op ondernemingsniveau: gehoste agenten versus Capability Hosts, eigen opslag, geheugen en governance.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definieer tools eenmalig en beheer ze centraal: bouw een toolbox, gebruik deze vanuit een agent via één MCP-eindpunt en beheer toolversies veilig.       |
| [Multi-agent en A2A](./lesson-7-multi-agent-a2a/README.md)   | Stel agenten samen als netwerkdiensten: stel een agent beschikbaar via het open Agent-to-Agent-protocol (A2A) en gebruik een externe agent als peer.       |


## 🎒 Andere cursussen

Ons team maakt ook andere cursussen! Bekijk:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j voor beginners](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js voor beginners](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain voor beginners](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / agenten
[![AZD voor beginners](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI voor beginners](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP voor beginners](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI-agenten voor beginners](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatieve AI-serie
[![Generatieve AI voor beginners](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatieve AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatieve AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatieve AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Basiskennis
[![ML voor beginners](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datawetenschap voor beginners](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI voor beginners](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cyberbeveiliging voor beginners](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webontwikkeling voor beginners](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT voor beginners](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-ontwikkeling voor beginners](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-serie
[![Copilot voor programmeren in duo met AI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot voor C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-avontuur](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Bijdragen

Dit project staat open voor bijdragen en suggesties. Voor de meeste bijdragen moet je akkoord gaan met een
Contributor License Agreement (CLA), waarin je verklaart dat je het recht hebt om ons de rechten te verlenen om je bijdrage te gebruiken en dat ook daadwerkelijk doet.
Ga voor meer informatie naar <https://cla.opensource.microsoft.com>.

Wanneer je een pull request indient, bepaalt een CLA-bot automatisch of je een CLA moet aanleveren
en past de PR hierop aan (bijvoorbeeld met een statuscontrole of opmerking). Volg eenvoudigweg de instructies
van de bot. Je hoeft dit maar één keer te doen voor alle repositories die onze CLA gebruiken.

Dit project heeft de [Microsoft Open Source-gedragscode](https://opensource.microsoft.com/codeofconduct/) aangenomen.
Zie voor meer informatie de [Veelgestelde vragen over de gedragscode](https://opensource.microsoft.com/codeofconduct/faq/) of
neem bij aanvullende vragen of opmerkingen contact op met [opencode@microsoft.com](mailto:opencode@microsoft.com).

## Handelsmerken

Dit project kan handelsmerken of logo's bevatten voor projecten, producten of services. Geautoriseerd gebruik van handelsmerken of logo's van Microsoft
is onderworpen aan en moet voldoen aan
[de richtlijnen voor handelsmerken en merken van Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Gebruik van handelsmerken of logo's van Microsoft in aangepaste versies van dit project mag geen verwarring veroorzaken of de indruk wekken dat Microsoft de versie sponsort.
Elk gebruik van handelsmerken of logo's van derden valt onder het beleid van die derden.

## Hulp krijgen

Als je vastloopt of vragen hebt over het bouwen van AI-apps, word dan lid van:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Als je feedback over het product hebt of fouten tegenkomt tijdens het bouwen, ga dan naar:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dit document is vertaald met behulp van de AI vertaaldienst [Co-op Translator](https://github.com/Azure/co-op-translator). Hoewel we streven naar nauwkeurigheid, dient u er rekening mee te houden dat geautomatiseerde vertalingen fouten of onnauwkeurigheden kunnen bevatten. Het originele document in de oorspronkelijke taal moet worden beschouwd als de gezaghebbende bron. Voor kritieke informatie wordt professionele menselijke vertaling aanbevolen. Wij zijn niet aansprakelijk voor eventuele misverstanden of verkeerde interpretaties die voortvloeien uit het gebruik van deze vertaling.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->