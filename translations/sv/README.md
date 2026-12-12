# Bygg AI-agenter från grunden till produktion

![Bygg AI-agenter från grunden till produktion](../../translated_images/sv/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Stöd för flera språk

#### Översättningar underhålls med [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabiska](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgariska](../bg/README.md) | [Burmesiska (Myanmar)](../my/README.md) | [Kinesiska (Förenklad)](../zh-CN/README.md) | [Kinesiska (Traditionell, Hongkong)](../zh-HK/README.md) | [Kinesiska (Traditionell, Macao)](../zh-MO/README.md) | [Kinesiska (Traditionell, Taiwan)](../zh-TW/README.md) | [Kroatiska](../hr/README.md) | [Tjeckiska](../cs/README.md) | [Danska](../da/README.md) | [Nederländska](../nl/README.md) | [Estniska](../et/README.md) | [Finska](../fi/README.md) | [Franska](../fr/README.md) | [Tyska](../de/README.md) | [Grekiska](../el/README.md) | [Hebreiska](../he/README.md) | [Hindi](../hi/README.md) | [Ungerska](../hu/README.md) | [Indonesiska](../id/README.md) | [Italienska](../it/README.md) | [Japanska](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreanska](../ko/README.md) | [Litauiska](../lt/README.md) | [Malajiska](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigeriansk pidgin](../pcm/README.md) | [Norska](../no/README.md) | [Persiska (Farsi)](../fa/README.md) | [Polska](../pl/README.md) | [Portugisiska (Brasilien)](../pt-BR/README.md) | [Portugisiska (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumänska](../ro/README.md) | [Ryska](../ru/README.md) | [Serbiska (Kyrilliska)](../sr/README.md) | [Slovakiska](../sk/README.md) | [Slovenska](../sl/README.md) | [Spanska](../es/README.md) | [Swahili](../sw/README.md) | [Svenska](./README.md) | [Tagalog (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thailändska](../th/README.md) | [Turkiska](../tr/README.md) | [Ukrainska](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesiska](../vi/README.md)

> **Föredrar du att klona lokalt??**
>
> Det här arkivet innehåller översättningar till över 50 språk, vilket ökar nedladdningens storlek avsevärt. Klona utan översättningarna genom att använda en sparse checkout:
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
> Då får du allt du behöver för att genomföra kursen, med en mycket snabbare nedladdning.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## En kurs som lär dig grunderna i livscykeln för utveckling av AI-agenter

[![GitHub-licens](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-bidragsgivare](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-ärenden](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pullförfrågningar](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR:ar välkomnas](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Kom igång

Kursen innehåller lektioner som tar upp grunderna i att bygga och distribuera AI-agenter.

Varje lektion bygger vidare på den föregående, så vi rekommenderar att du börjar från början och arbetar dig igenom kursen till slutet.

Om du vill utforska fler ämnen om AI-agenter kan du gå kursen [AI-agenter för nybörjare](https://aka.ms/ai-agents-beginners).

### Träffa andra kursdeltagare och få svar på dina frågor

Om du kör fast eller har frågor om att bygga AI-agenter kan du gå med i vår särskilda Discord-kanal på [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Det här behöver du

Lektion 1 och 5 fokuserar på design- och produktionsbeslut. De övriga lektionerna innehåller körbara exempel. Du kan [skapa en egen fork av det här arkivet](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) för att skapa en egen kopia.

Kursen använder för närvarande följande:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — ett projekt med en distribuerad **GPT-5-serie** modell (till exempel `gpt-5.1`). **Använd inte** de utfasade GPT-4o- och / GPT-4.1-modellerna.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — logga in med `az login` innan du kör något exempel
- **Python 3.12 eller senare**

Kontrollera att du har åtkomst till de här tjänsterna innan du börjar.

**Modellernas livscykel:** Modeller i Foundry fasas ut enligt ett publicerat schema. Den 10 december 2026 anger Microsoft Learn att `gpt-5-codex` (kodningsagentens modell) fasas ut den **17 mars 2027** och `gpt-5.1` den **13 juli 2027**; är nyare GPT-5- och GPT-6-modeller allmänt tillgängliga. De flesta exempel på textagenter hämtar distributionsnamnet från en miljövariabel, till exempel `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` eller `MODEL_DEPLOYMENT`; vissa kräver den, medan andra har ett standardvärde. Om du vill byta till en nyare modell distribuerar du den och ändrar variabeln i exemplet eller den sparade agentkonfigurationen. Några manifest anger modellen direkt, däribland den i lektion 8: `azure.yaml`. Kontrollera [schemat för modellernas utfasning](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) innan du börjar. En veckovis CI-kontroll varnar när en modell som nämns i kursen närmar sig utfasning.

### Utveckla i en container

Konfigurationen för [devcontainer](../../.devcontainer/devcontainer.json) tillhandahåller Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI samt Python- och Bicep-
tillägg för VS Code. Den fungerar också i GitHub Codespaces.

1. För lokal utveckling installerar du Docker Desktop (eller en annan Docker-kompatibel körmiljö) och tillägget **Dev Containers** för VS Code och startar sedan Docker.
2. Öppna det här arkivet i VS Code och kör **Dev Containers: Reopen in Container** från kommandopaletten, eller skapa en Codespace för arkivet.
3. Vänta medan installationsprogrammet installerar Python-kraven i arkivets rotkatalog i `/home/vscode/.venvs/course`, som väljs automatiskt för Python och nya terminaler. Aktivera inte en virtuell miljö som skapats på värdoperativsystemet.
4. Skapa en `.env` i rotkatalogen från [`.env.example`](../../.env.example), och bevara eventuella befintliga värden. Fyll sedan i uppgifterna för ditt Microsoft Foundry-projekt och dina modellinställningar.
5. Logga in i containerns terminal med `az login --use-device-code`. Kör även `azd auth login --use-device-code`.

för distributionslektionerna. Portarna för DevUI **8090-8096**, och A2A-servern
samt portarna för ChatKit **9000**, och **3000** vidarebefordras **8001** automatiskt.
Inga agenter startas och inga Azure-resurser skapas under konfigurationen av containern.

Lektion 4 har ytterligare beroenden för backend, värdbaserade agenter och frontend. Följ dess
[installationsanvisningar](./lesson-4-agentdeployment/README.md), och använd separata
virtuella miljöer för Python-komponenterna så att var och en använder sina egna krav.
Installera frontend-paketen med `npm ci`
från dess frontend-katalog.

Python 3.12 i utvecklingscontainern kan köra kursens exempel och ChatKit. För
själva den värdbaserade körmiljön använder du dess Python 3.13-Dockerfile eller lektionens `azd` källkod
för distributionen; båda väljer körmiljö oberoende av utvecklingscontainern.

När du använder webbläsarbaserade GitHub Codespaces startar du frontend från den katalogen
och anger uttryckligen att dess vidarebefordrade värdnamn är tillåtet genom att köra
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Containern kan komma åt värdens Docker-daemon för att skapa avbildningar för lektion 4. Öppna endast
betrodda arkiv i containern, eftersom Docker-åtkomst ger kontroll över värdens daemon.
Azure-autentiseringsuppgifter monteras inte från värden. Logga in på nytt i containern
när du har återskapat den. Befintliga `.env` filer skrivs aldrig över vid konfiguration av containern.

> **💰 Kostnader och rensning.** De praktiska lektionerna skapar verkliga Azure-resurser — ett Microsoft Foundry-
> projekt, en modelldistribution, ett vektorarkiv samt (i lektion 4–6) värdbaserade agenter och verktygslådor.
> Dessa kan medföra kostnader så länge de finns kvar. När du är klar med en lektion — eller kursen — tar du bort de
> resurser du inte längre behöver. Enklast är att placera allt i en särskild resursgrupp
> och ta bort hela gruppen när du är klar:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kan också ta bort enskilda agenter, vektorarkiv och verktygslådor från Foundry-portalen.

> **Om modeller.** Kursen använder **Microsoft Foundry**. för alla modeller. **Den använder inte**
> GitHub Models, *som fasades ut*, den **30 juli 2026** — Microsoft Foundry är den
> officiella migreringsvägen. Om du har äldre kod som anropar GitHub Models riktar du den i stället till en modelldistribution i Foundry.
> i stället.

Börja med [Välja en agenttyp](./lesson-1-agent-design/README.md#choosing-an-agent-type)
för att jämföra promptagenter och värdbaserade agenter i Foundry, Microsoft Copilot-harnessen **((förhandsversion))** i
Foundry och Microsoft 365 Copilot-agenter. Kursen behåller Developer Onboarding Agent-
logiken i din kod medan Foundry hanterar dess produktionsvärdmiljö.

Kör [laboration med sparad promptagent och hanterad harness](./lesson-2-agent-development/saved-agents/README.md)för att se skillnaden i koden. Standardpromptagenten returnerar en introduktionschecklista. Harness-exemplet sparar den i en konversationsarbetsyta och läser tillbaka den i nästa tur. Använd [lektion 4](./lesson-4-agentdeployment/README.md) i stället när du vill att Foundry ska köra din egen Python-process. Kontrollera [tabellen över tillgänglighet i Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) innan du väljer modell, verktyg eller körmiljö i förhandsversion.

## 🗃️ Lektioner

| **Lektion**         | **Beskrivning**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentdesign](./lesson-1-agent-design/README.md)       | En introduktion till användningsfallet med vår ”Developer Onboarding”-agent och hur man utformar effektiva agenter  |
| [Agentutveckling](./lesson-2-agent-development/README.md)  | Med Microsoft Agent Framework ((MAF))bygger du en uppsättning specialiserade agenter som hjälper nya utvecklare att komma igång.       |
| [Agentutvärderingar](./lesson-3-agent-evals/README.md)  | Med Microsoft Foundry tar du reda på hur väl våra AI-agenter presterar och hur de kan förbättras. |
| [Agentdistribution](./lesson-4-agentdeployment/README.md)   | Med Microsoft Foundrys värdbaserade agenter och OpenAI ChatKit får du se hur du distribuerar en AI-agent till produktion.       |
| [Värdbaserade agenter i produktion](./lesson-5-hosted-agents-production/README.md)   | Ta en värdbaserad agent till företagsproduktion: värdbaserade agenter kontra kapabilitetsvärdar, egen lagring, minne och styrning.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definiera verktyg en gång och styr dem centralt: bygg en verktygslåda, använd den från en agent via en enda MCP-slutpunkt och versionshantera verktygen på ett säkert sätt.       |
| [Multiagent och A2A](./lesson-7-multi-agent-a2a/README.md)   | Sätt samman agenter som nätverkstjänster: exponera en agent via det öppna Agent-to-Agent (A2A) -protokollet och använd en fjärragent som jämbördig part.       |
| [Värdbaserade agenter på ditt eget AKS (Förhandsversion)](./lesson-8-hosted-agents-on-aks/README.md)   | Kör en värdbaserad agent på ett Kubernetes-kluster som du hanterar: ta med ditt eget AKS, den delade driftsmodellen, en förkontroll av klustret och en genomgång av distributionen.       |
| [Agentoptimerare (Förhandsversion)](./lesson-9-agent-optimizer/README.md)   | Förbättra en agent med en utvärderingsdriven loop: poängsätt en baslinje, låt Agent Optimizer föreslå kandidater och granska och tillämpa sedan den bästa.       |
| [Rutiner (Förhandsversion)](./lesson-10-routines/README.md)   | Kör en agent enligt ett schema eller som svar på en händelse, läs körningshistoriken och ta bort rutiner så att de slutar förbruka token.       |
| [Röstagenter](./lesson-11-voice-agents/README.md)   | Ge en agent en röst: skapa en hanterad röstagent, prata med den från Python utan mikrofon och gå igenom händelseflödet, fördröjningen och säkerheten.       |
| [Produktionsövervakning](./lesson-12-production-monitoring/README.md)   | Driftsätt en agent efter lanseringen: skicka spårningar till Application Insights, fråga efter dem med KQL och poängsätt live-trafik med kontinuerlig utvärdering (förhandsversion).       |
| [CI/CD för agenter](./lesson-13-agent-cicd/README.md)   | Förhindra att agenter försämras: kör utvärderingar och röktester i GitHub Actions och befordra en testad version till produktion.       |
| [Minne och färdigheter (Förhandsversion)](./lesson-14-memory-and-skills/README.md)   | Ge en agent långtidsminne mellan konversationer och paketera återanvändbara, versionshanterade färdigheter som du kopplar till agenter.       |


## Validera exemplen

Valideringsarbetsflödet för [kursen](../../.github/workflows/smoke-test-hosted-agent.yml) körs vid pull-begäranden, pushar till `main`och varje vecka. Veckokörningen fångar upp ändringar utanför det här lagringsutrymmet, inklusive beroenden, nya azd- eller Foundry-tilläggsversioner och ändrad dokumentation. De här jobben behöver nätverksåtkomst för att installera paket, men **inget Azure-konto, ingen modelldistribution, ingen PAT eller någon riktig `.env`**.

| Kontroll | Återskapa lokalt |
| --- | --- |
| Beteende hos Python-exempel och SDK-kompatibilitet | Använd en **separat virtuell miljö** i lagringsplatsens rot (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, som matchar dess körningsmiljö)och `lesson-4-agentdeployment/chatkit-server` (3.12). Kör i var och en `python -m pip install -r requirements.txt`, `python -m pip check`och sedan `python -m unittest discover -v -s tests`. |
| Kontrakt för lagringsplatsen | En del av rotsviten (`tests/test_repository_contracts.py`). Den misslyckas när en azd-definition pekar på en saknad startpunkt, Dockerfile eller projektmapp, läser en odokumenterad variabel eller har en testsvit som CI inte kör. Den söker även igenom källfiler efter utfasade modeller, äldre klienter och aktiva identifierare eller hemligheter. |
| ChatKit-gränssnitt | Från `lesson-4-agentdeployment/chatkit-server/frontend`kör du `npm ci` och `npm run build` med Node.js 22. |
| Paketera för distribution | CI kompilerar den valfria register-Bicep-konfigurationen, bygger Docker-avbildningarna för den värdbaserade agenten i lektion 4 och AKS-agenten i lektion 8 från deras låsta beroenden och testar `/readiness` för var och en. Den kör `azd ai agent doctor --local-only` med en icke-routbar testslutpunkt på varje `azure.yaml` i kursen (värdbaserad, hanterad testmiljö och [AKS-värdbaserad](./lesson-8-hosted-agents-on-aks/README.md) för närvarande). Pull-begäranden använder låsta versioner av azd och tilläggen (`.github/azd-extensions.txt`); veckokörningen installerar även den senaste versionen med `azd ext install microsoft.foundry`. Den distribuerar ingen agent. |
| Arbetsflödessyntax | CI kör actionlint på kursens arbetsflöde och distributions- och utvärderingsmallarna i lektion 13. Kör lokalt `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumenterade azd-kommandon | `python .github/scripts/check_azd_docs.py` kontrollerar Markdown-exempel och GitHub Actions `run:` block och misslyckas om ett `azd` kommando, underkommando eller flagga saknas i det installerade CLI:t. Kör det när du har installerat tilläggen som anges i `.github/azd-extensions.txt`; det kräver ingen inloggning. |
| Modellernas livscykel | I veckokörningen `python .github/scripts/check_model_lifecycle.py` jämförs alla modeller som nämns i källorna med [Microsoft Learns schema för utfasning](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Den varnar 180 dagar före utfasning och misslyckas 60 dagar före. |
| Dokumentation och syntax | CI kompilerar spårade Python-filer och kontrollerar lokala sökvägar, ankare och offentliga länkar i källans Markdown. Genererade översättningar redigeras inte. |

**Vad kräver Azure:** Lokala kontroller kan inte fastställa om en modell är tillgänglig i din region, om en identitet kan läsa dina data eller om en agent ger ett användbart svar. Om du vill röktesta en **befintlig** distribution kör du **Validering av Foundry-kursen → Kör arbetsflöde** på `main`Välj `hosted`, `prompt`eller `harness` och ange motsvarande agentnamn. Prompten/kontrolleras av testmiljön genom att den sparade körningsmiljön verifieras, en prompt skickas via agentens Responses-slutpunkt och ett slutfört svar med text krävs, varefter konversationen rensas. Den värdbaserade kontrollen använder [rökfallen från lektion 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Inget av jobben distribuerar en agent.

Konfigurera lagringsplatsvariabeln `FOUNDRY_PROJECT_ENDPOINT`och hemligheterna `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` och `AZURE_SUBSCRIPTION_ID` för en [GitHub-identitet federerad med OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) med **Foundry User** -åtkomst till testprojektet. Modell- och verktygsanrop kan medföra kostnader. Använd [lektion 3](./lesson-3-agent-evals/README.md) för kvalitetsutvärdering; ett lyckat röktest är inte ett kvalitetsbetyg.

## 🎒 Andra kurser

Vårt team skapar andra kurser! Kolla in:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j för nybörjare](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js för nybörjare](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain för nybörjare](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agenter
[![AZD för nybörjare](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI för nybörjare](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP för nybörjare](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI-agenter för nybörjare](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generativ AI-serien
[![Generativ AI för nybörjare](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generativ AI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Grundläggande utbildning
[![Maskininlärning för nybörjare](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Datavetenskap för nybörjare](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![AI för nybörjare](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Cybersäkerhet för nybörjare](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webbutveckling för nybörjare](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT för nybörjare](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-utveckling för nybörjare](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-serien
[![Copilot för AI-parprogrammering](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot för C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-äventyr](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Bidra

Det här projektet välkomnar bidrag och förslag. För de flesta bidrag måste du godkänna ett
licensavtal för bidragsgivare (CLA) som intygar att du har rätt att, och faktiskt gör, ge oss
rättigheterna att använda ditt bidrag. Mer information finns på <https://cla.opensource.microsoft.com>.

När du skickar in en pull-begäran avgör en CLA-bot automatiskt om du behöver tillhandahålla
ett CLA och markerar pull-begäran på lämpligt sätt (till exempel med en statuskontroll eller kommentar). Följ bara instruktionerna
som boten ger. Du behöver bara göra detta en gång för alla lagringsplatser som använder vårt CLA.

Det här projektet har antagit [Microsofts uppförandekod för öppen källkod](https://opensource.microsoft.com/codeofconduct/).
Mer information finns i [vanliga frågor om uppförandekoden](https://opensource.microsoft.com/codeofconduct/faq/) eller
kontakta [opencode@microsoft.com](mailto:opencode@microsoft.com) om du har ytterligare frågor eller kommentarer.

## Varumärken

Det här projektet kan innehålla varumärken eller logotyper för projekt, produkter eller tjänster. Auktoriserad användning av Microsofts
varumärken eller logotyper regleras av och måste följa
[Microsofts riktlinjer för varumärken och profilering](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Användning av Microsofts varumärken eller logotyper i ändrade versioner av det här projektet får inte skapa förvirring eller antyda att Microsoft står bakom projektet.
All användning av tredje parts varumärken eller logotyper omfattas av respektive tredje parts policyer.

## Få hjälp

Om du kör fast eller har frågor om att skapa AI-appar kan du gå med i:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Om du har synpunkter på produkten eller stöter på fel när du utvecklar, besök:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->