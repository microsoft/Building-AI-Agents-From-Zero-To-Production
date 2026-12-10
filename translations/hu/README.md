# MI-ügynökök építése az alapoktól az éles üzemig

![MI-ügynökök építése az alapoktól az éles üzemig](../../translated_images/hu/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Többnyelvű támogatás

#### A fordítások karbantartásához használt eszköz: [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arab](../ar/README.md) | [Bengáli](../bn/README.md) | [Bolgár](../bg/README.md) | [Burmai (Mianmar)](../my/README.md) | [Kínai (Egyszerűsített)](../zh-CN/README.md) | [Kínai (Hagyományos, Hongkong)](../zh-HK/README.md) | [Kínai (Hagyományos, Makaó)](../zh-MO/README.md) | [Kínai (Hagyományos, Tajvan)](../zh-TW/README.md) | [Horvát](../hr/README.md) | [Cseh](../cs/README.md) | [Dán](../da/README.md) | [Holland](../nl/README.md) | [Észt](../et/README.md) | [Finn](../fi/README.md) | [Francia](../fr/README.md) | [Német](../de/README.md) | [Görög](../el/README.md) | [Héber](../he/README.md) | [Hindi](../hi/README.md) | [Magyar](./README.md) | [Indonéz](../id/README.md) | [Olasz](../it/README.md) | [Japán](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreai](../ko/README.md) | [Litván](../lt/README.md) | [Maláj](../ms/README.md) | [Malajálam](../ml/README.md) | [Maráthi](../mr/README.md) | [Nepáli](../ne/README.md) | [Nigériai pidzsin](../pcm/README.md) | [Norvég](../no/README.md) | [Perzsa (Fárszi)](../fa/README.md) | [Lengyel](../pl/README.md) | [Portugál (Brazília)](../pt-BR/README.md) | [Portugál (Portugália)](../pt-PT/README.md) | [Pandzsábi (Gurmukhi)](../pa/README.md) | [Román](../ro/README.md) | [Orosz](../ru/README.md) | [Szerb (Cirill)](../sr/README.md) | [Szlovák](../sk/README.md) | [Szlovén](../sl/README.md) | [Spanyol](../es/README.md) | [Szuahéli](../sw/README.md) | [Svéd](../sv/README.md) | [Tagalog (Filipínó)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Török](../tr/README.md) | [Ukrán](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnámi](../vi/README.md)

> **Inkább helyben klónoznád?**
>
> Ez az adattár több mint 50 nyelvi fordítást tartalmaz, ami jelentősen növeli a letöltés méretét. A fordítások nélküli klónozáshoz használj ritkított checkoutot:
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
> Így sokkal gyorsabb letöltéssel hozzájutsz mindenhez, amire a kurzus elvégzéséhez szükséged van.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kurzus az MI-ügynökök fejlesztési életciklusának alapjairól

[![GitHub-licenc](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![GitHub-közreműködők](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-ügyek](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull requestek](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Várjuk a pull requesteket](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Első lépések

A kurzus leckéi az MI-ügynökök építésének és üzembe helyezésének alapjait mutatják be.

Minden lecke az előzőre épül, ezért azt javasoljuk, hogy az elejétől haladj végig a kurzuson.

Ha többet szeretnél megtudni az MI-ügynökökről, nézd meg a következő kurzust: [MI-ügynökök kezdőknek](https://aka.ms/ai-agents-beginners).

### Ismerkedj meg más tanulókkal, és kapj választ a kérdéseidre

Ha elakadsz, vagy kérdésed van az MI-ügynökök építésével kapcsolatban, csatlakozz a dedikált Discord-csatornánkhoz itt: [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Amire szükséged lesz

Minden leckéhez tartozik egy helyben futtatható kódminta. Készíthetsz [forkot erről az adattárról](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) így saját másolatod lesz.

A kurzus jelenleg a következőket használja:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — egy projekt üzembe helyezett **GPT-5 sorozatú** modellel (például `gpt-5.1`). Ne **használd** a kivezetett GPT-4o / GPT-4.1 modelleket.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — jelentkezz be a `az login` paranccsal bármelyik minta futtatása előtt
- **Python 3.12 vagy újabb**

Kezdés előtt győződj meg arról, hogy hozzáférsz ezekhez a szolgáltatásokhoz.

> **💰 Költségek és takarítás.** A gyakorlati leckék valódi Azure-erőforrásokat hoznak létre: egy Microsoft Foundry
> projektet, egy modelltelepítést, egy vektortárolót, valamint (a 4–6. leckében) hosztolt ügynököket és eszköztárakat.
> Ezek fennállásuk alatt költségekkel járhatnak. Egy lecke vagy a kurzus befejezése után töröld
> a már nem szükséges erőforrásokat. A legegyszerűbb, ha mindent egy erre a célra létrehozott
> erőforráscsoportba helyezel, és a végén az egész csoportot törlöd:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Az egyes ügynököket, vektortárolókat és eszköztárakat a Foundry portálról is törölheted.

> **Megjegyzés a modellekről.** A kurzus minden modellt a következőn keresztül ér el: **Microsoft Foundry**. A kurzus **nem**
> használja a *GitHub Models*, szolgáltatást, amelynek kivezetése **2026. július 30-án** történik meg — a hivatalos átállási lehetőség a Microsoft Foundry.
> Ha régebbi kódod a GitHub Models szolgáltatást hívja, irányítsd át egy Foundryban
> telepített modellre.

Hamarosan további lehetőségek érkeznek a modellek hosztolásához és a kapcsolódó szolgáltatásokhoz. 

## 🗃️ Leckék

| **Lecke**         | **Leírás**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Ügynöktervezés](./lesson-1-agent-design/README.md)       | A „Fejlesztői beilleszkedés” ügynök használati esetének bemutatása és hatékony ügynökök tervezése  |
| [Ügynökfejlesztés](./lesson-2-agent-development/README.md)  | A Microsoft Agent Framework (MAF)használatával készíts speciális ügynököket az új fejlesztők beilleszkedésének segítésére.       |
| [Ügynökök értékelése](./lesson-3-agent-evals/README.md)  | A Microsoft Foundry segítségével mérd fel MI-ügynökeink teljesítményét, és ismerd meg a fejlesztésük lehetőségeit. |
| [Ügynökök üzembe helyezése](./lesson-4-agentdeployment/README.md)   | A Microsoft Foundry hosztolt ügynökei és az OpenAI ChatKit segítségével ismerd meg egy MI-ügynök éles üzembe helyezését.       |
| [Hosztolt ügynökök éles üzemben](./lesson-5-hosted-agents-production/README.md)   | Vigyél egy hosztolt ügynököt vállalati éles üzembe: Hosted Agents és Capability Hosts, saját tárhely, memória és irányítás.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Definiáld egyszer az eszközöket, és irányítsd őket központilag: készíts eszköztárat, használd azt egy ügynökből egyetlen MCP-végponton keresztül, és kezeld biztonságosan az eszközök verzióit.       |
| [Többügynökös rendszerek és A2A](./lesson-7-multi-agent-a2a/README.md)   | Állíts össze ügynököket hálózati szolgáltatásként: tedd elérhetővé az ügynököt a nyílt Agent-to-Agent (A2A) protokollon keresztül, és használj egy távoli ügynököt egyenrangú félként.       |


## 🎒 Egyéb kurzusok

Csapatunk más kurzusokat is készít! Nézd meg őket:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j kezdőknek](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js kezdőknek](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain kezdőknek](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Ügynökök
[![AZD kezdőknek](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI kezdőknek](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP kezdőknek](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MI-ügynökök kezdőknek](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatív MI-sorozat
[![Generatív MI kezdőknek](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatív MI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatív MI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatív MI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Alapozó kurzusok
[![Gépi tanulás kezdőknek](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Adattudomány kezdőknek](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![MI kezdőknek](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kiberbiztonság kezdőknek](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webfejlesztés kezdőknek](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT kezdőknek](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-fejlesztés kezdőknek](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-sorozat
[![Copilot MI-alapú páros programozáshoz](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot C#/.NET nyelvhez](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-kaland](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Közreműködés

A projekt örömmel fogadja a hozzájárulásokat és javaslatokat. A legtöbb hozzájáruláshoz el kell fogadnod egy
közreműködői licencszerződést (CLA) amelyben kijelented, hogy jogosult vagy megadni és ténylegesen meg is adod számunkra
a hozzájárulásod felhasználásához szükséges jogokat. Részletek: <https://cla.opensource.microsoft.com>.

Pull request beküldésekor egy CLA-bot automatikusan megállapítja, hogy szükséges-e
CLA-t elfogadnod, és ennek megfelelően jelöli a pull requestet (például állapotellenőrzéssel vagy megjegyzéssel). Egyszerűen kövesd
a bot utasításait. Ezt a CLA-t használó összes adattárban együttvéve csak egyszer kell megtenned.

A projekt a következő szabályzatot alkalmazza: [Microsoft nyílt forráskódú projektekre vonatkozó magatartási kódexe](https://opensource.microsoft.com/codeofconduct/).
További információért tekintsd meg a [magatartási kódex gyakori kérdéseit](https://opensource.microsoft.com/codeofconduct/faq/) vagy
további kérdésekkel és észrevételekkel fordulj az [opencode@microsoft.com](mailto:opencode@microsoft.com) címhez.

## Védjegyek

Ez a projekt projektek, termékek vagy szolgáltatások védjegyeit vagy logóit tartalmazhatja. A Microsoft
védjegyeinek vagy logóinak engedélyezett használatára az alábbi irányelvek vonatkoznak:
[A Microsoft védjegy- és márkahasználati irányelvei](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
A Microsoft védjegyeinek vagy emblémáinak használata a projekt módosított változataiban nem kelthet zavart, és nem sugallhatja a Microsoft támogatását.
Bármely harmadik fél védjegyeinek vagy emblémáinak használatára az adott harmadik felek irányelvei vonatkoznak.

## Segítség kérése

Ha elakad, vagy kérdése van az AI-alkalmazások fejlesztésével kapcsolatban, csatlakozzon:

[![Microsoft Foundry Discord](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Ha visszajelzést szeretne adni a termékről, vagy hibába ütközik a fejlesztés során, látogasson el ide:

[![Microsoft Foundry fejlesztői fórum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->