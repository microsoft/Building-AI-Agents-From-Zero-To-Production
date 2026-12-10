# Bygg AI-agenter från grunden till produktion

![Bygg AI-agenter från grunden till produktion](../../translated_images/sv/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Stöd för flera språk

#### Översättningar hanteras med [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabiska](../ar/README.md) | [Bengali](../bn/README.md) | [Bulgariska](../bg/README.md) | [Burmesiska (Myanmar)](../my/README.md) | [Kinesiska (förenklad)](../zh-CN/README.md) | [Kinesiska (traditionell, Hongkong)](../zh-HK/README.md) | [Kinesiska (traditionell, Macao)](../zh-MO/README.md) | [Kinesiska (traditionell, Taiwan)](../zh-TW/README.md) | [Kroatiska](../hr/README.md) | [Tjeckiska](../cs/README.md) | [Danska](../da/README.md) | [Nederländska](../nl/README.md) | [Estniska](../et/README.md) | [Finska](../fi/README.md) | [Franska](../fr/README.md) | [Tyska](../de/README.md) | [Grekiska](../el/README.md) | [Hebreiska](../he/README.md) | [Hindi](../hi/README.md) | [Ungerska](../hu/README.md) | [Indonesiska](../id/README.md) | [Italienska](../it/README.md) | [Japanska](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreanska](../ko/README.md) | [Litauiska](../lt/README.md) | [Malajiska](../ms/README.md) | [Malayalam](../ml/README.md) | [Marathi](../mr/README.md) | [Nepali](../ne/README.md) | [Nigeriansk pidgin](../pcm/README.md) | [Norska](../no/README.md) | [Persiska (farsi)](../fa/README.md) | [Polska](../pl/README.md) | [Portugisiska (Brasilien)](../pt-BR/README.md) | [Portugisiska (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Rumänska](../ro/README.md) | [Ryska](../ru/README.md) | [Serbiska (kyrilliska)](../sr/README.md) | [Slovakiska](../sk/README.md) | [Slovenska](../sl/README.md) | [Spanska](../es/README.md) | [Swahili](../sw/README.md) | [Svenska](./README.md) | [Tagalog (filippinska)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thailändska](../th/README.md) | [Turkiska](../tr/README.md) | [Ukrainska](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamesiska](../vi/README.md)

> **Föredrar du att klona lokalt?**
>
> Det här kodarkivet innehåller översättningar till fler än 50 språk, vilket ökar nedladdningsstorleken avsevärt. Om du vill klona utan översättningar använder du en sparse checkout:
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
> Då får du allt du behöver för att genomföra kursen med en mycket snabbare nedladdning.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## En kurs som lär dig grunderna i livscykeln för utveckling av AI-agenter

[![GitHub-licens](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub-bidragsgivare](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-ärenden](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull-förfrågningar](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![PR:er välkomnas](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Kom igång

Den här kursen innehåller lektioner som täcker grunderna i att bygga och distribuera AI-agenter.

Varje lektion bygger vidare på den föregående, så vi rekommenderar att du börjar från början och arbetar dig igenom kursen till slutet.

Om du vill utforska fler ämnen om AI-agenter kan du gå till [kursen AI Agents For Beginners](https://aka.ms/ai-agents-beginners).

### Träffa andra kursdeltagare och få svar på dina frågor

Om du kör fast eller har frågor om att bygga AI-agenter kan du gå med i vår särskilda Discord-kanal på [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Vad du behöver

Varje lektion har ett eget kodexempel som du kan köra lokalt. Du kan [förgrena det här kodarkivet](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) för att skapa en egen kopia.

Den här kursen använder för närvarande följande:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — ett projekt med en distribuerad modell i **GPT-5-serien** (till exempel `gpt-5.1`). Använd **inte** de utgångna modellerna GPT-4o / GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — logga in med `az login` innan du kör något exempel
- **Python 3.12 eller senare**

Se till att du har åtkomst till dessa tjänster innan du börjar.

> **💰 Kostnader och rensning.** De praktiska lektionerna skapar riktiga Azure-resurser — ett Microsoft Foundry
>-projekt, en modelldistribution, ett vektorlager och (i lektion 4–6) värdbaserade agenter och verktygslådor.
> Dessa kan medföra kostnader så länge de finns kvar. När du är klar med en lektion — eller kursen — tar du bort de
> resurser du inte längre behöver. Det enklaste sättet är att lägga allt i en dedikerad resursgrupp
> och ta bort hela gruppen när du är klar:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Du kan också ta bort enskilda agenter, vektorlager och verktygslådor från Foundry-portalen.

> **Obs om modeller.** Den här kursen använder **Microsoft Foundry** för alla modeller. Den använder **inte**
> *GitHub Models*, som tas ur bruk den **30 juli 2026** — Microsoft Foundry är den
> officiella migreringsvägen. Om du har äldre kod som anropar GitHub Models kan du i stället rikta den mot en Foundry-
> modelldistribution.

Fler alternativ för modellvärdtjänster och tjänster kommer snart.

## 🗃️ Lektioner

| **Lektion**         | **Beskrivning**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentdesign](./lesson-1-agent-design/README.md)       | En introduktion till vårt användningsfall ”Introduktion för utvecklare” och hur man utformar effektiva agenter  |
| [Agentutveckling](./lesson-2-agent-development/README.md)  | Bygg med Microsoft Agent Framework (MAF) en uppsättning specialiserade agenter som hjälper nya utvecklare att komma igång.       |
| [Agentutvärderingar](./lesson-3-agent-evals/README.md)  | Ta reda på med Microsoft Foundry hur väl våra AI-agenter presterar och hur du kan förbättra dem. |
| [Agentdistribution](./lesson-4-agentdeployment/README.md)   | Se hur du distribuerar en AI-agent till produktion med värdbaserade agenter i Microsoft Foundry och OpenAI ChatKit.       |
| [Värdbaserade agenter i produktion](./lesson-5-hosted-agents-production/README.md)   | Ta en värdbaserad agent till företagsproduktion: värdbaserade agenter kontra kapabilitetsvärdar, egen lagring, minne och styrning.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definiera verktyg en gång och styr dem centralt: bygg en verktygslåda, använd den från en agent via en enda MCP-slutpunkt och versionshantera verktyg på ett säkert sätt.       |
| [Flera agenter och A2A](./lesson-7-multi-agent-a2a/README.md)   | Sätt samman agenter som nätverkstjänster: exponera en agent via det öppna Agent-to-Agent-protokollet (A2A) och använd en fjärragent som en jämlik part.       |


## 🎒 Andra kurser

Vårt team skapar fler kurser! Ta en titt på:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j för nybörjare](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js för nybörjare](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain för nybörjare](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / agenter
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
 
### Grundläggande lärande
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
[![Copilot-äventyret](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Bidra

Det här projektet välkomnar bidrag och förslag.  De flesta bidrag kräver att du godkänner ett
Contributor License Agreement (CLA) där du intygar att du har rätt att bevilja oss rättigheterna
att använda ditt bidrag och faktiskt gör det. Mer information finns på <https://cla.opensource.microsoft.com>.

När du skickar in en pull-begäran avgör en CLA-bot automatiskt om du behöver tillhandahålla
en CLA och markerar PR:en därefter (t.ex. med en statuskontroll eller kommentar). Följ helt enkelt instruktionerna
från boten. Du behöver bara göra detta en gång för alla kodarkiv som använder vår CLA.

Det här projektet har antagit [Microsofts uppförandekod för öppen källkod](https://opensource.microsoft.com/codeofconduct/).
Mer information finns i [vanliga frågor om uppförandekoden](https://opensource.microsoft.com/codeofconduct/faq/), eller
kontakta [opencode@microsoft.com](mailto:opencode@microsoft.com) om du har fler frågor eller kommentarer.

## Varumärken

Det här projektet kan innehålla varumärken eller logotyper för projekt, produkter eller tjänster. Auktoriserad användning av Microsofts
varumärken eller logotyper omfattas av och måste följa
[Microsofts riktlinjer för varumärken och profil](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Användning av Microsofts varumärken eller logotyper i modifierade versioner av det här projektet får inte orsaka förvirring eller antyda att Microsoft står bakom projektet.
All användning av tredje parts varumärken eller logotyper omfattas av dessa tredje parters policyer.

## Få hjälp

Om du kör fast eller har frågor om att bygga AI-appar kan du gå med i:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Om du har synpunkter på produkten eller stöter på fel när du bygger kan du besöka:

[![Microsoft Foundry Developer Forum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Ansvarsfriskrivning**:
Detta dokument har översatts med hjälp av AI-översättningstjänsten [Co-op Translator](https://github.com/Azure/co-op-translator). Även om vi strävar efter noggrannhet, var vänlig notera att automatiska översättningar kan innehålla fel eller brister. Det ursprungliga dokumentet på dess modersmål bör betraktas som den auktoritativa källan. För kritisk information rekommenderas professionell mänsklig översättning. Vi ansvarar inte för några missförstånd eller feltolkningar som uppstår till följd av användningen av denna översättning.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->