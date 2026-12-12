# 1. lecke: MI-ügynökök tervezése

Ebben a leckében egy olyan asszisztenst tervezel, amely egy fejlesztő első munkahetét segíti. Kiválasztod az ügynök típusát, eldöntöd, ki felel a szakértők közötti útválasztásért, és minden bevezető feladathoz hozzárendeled a szükséges eszközöket és adatokat.

> **Mielőtt elkezded a kurzust.** Ez az első lecke elméleti jellegű — nincs futtatandó kód.
> A [2. lecke](../lesson-2-agent-development/README.md) kezdetétől a következőkre lesz szükséged: egy **Azure
> előfizetésre** hozzáféréssel a **Microsoft Foundryhoz**, egy telepített **`gpt-5.1` modellre**
> (`gpt-5-codex` kódolási feladatokhoz), **Python 3.12-re+**, és az **Azure CLI-re**
> (`az login`). A teljes [Szükséges elemek](../README.md#what-you-need) listáját és hivatkozásait a kurzus README-fájljában találod.
> a listát és a hivatkozásokat.

## Mik azok az MI-ügynökök?

![Mik azok az MI-ügynökök?](../../../translated_images/hu/what-are-ai-agents.47a544a1d03481ab.webp)

Az ügynök egy modell és utasítások segítségével dönti el, hogyan hajtson végre egy feladatot. Ha például egy új munkatárs megkérdezi: „Ki a csapatom vezetője?”, a munkatársi ügynöknek ki kell keresnie a választ, nem pedig találgatnia.

- **Modell és utasítások:** A modell értelmezi a kérést; az utasítások ismertetik a feladatát és azt, mikor kell lekérdeznie a címtárat.
- **Eszközök:** Az eszköz lehetővé teszi, hogy az ügynök a modellen kívül is műveleteket hajtson végre, például fájlban keressen, vagy egy API-n keresztül lekérdezze a nyitott problémákat.
- **Beszélgetési állapot:** Az állapot megőrzi a kontextust a fordulók között. Ha különálló beszélgetésekben is meg akarunk őrizni valamit, ahhoz kifejezetten meg kell tervezni a tárolást és a visszakeresést; ez nem történik meg automatikusan.

## Ügynöktípus kiválasztása

Az eszközök kiválasztása előtt döntsd el, hogy az ügynök mekkora részéért szeretnél felelősséget vállalni. A Microsoft az egyes platformokon belül különböző ügynöktípusokat
ismertet, ezért a Foundry promptügynöke és a Microsoft 365 deklaratív ügynöke
nem felcserélhető elnevezések. Indulj ki ebből az éles környezetre vonatkozó kérdésből: **ki felel a vezérlésért
és a futtatókörnyezetért — a Microsoft vagy te?** A vezérlés az a logika, amely kiválasztja a következő modellhívást,
eszközt, szakértőt vagy jóváhagyási lépést. A felügyelt üzemeltetés nem jelenti feltétlenül azt, hogy a Microsoft felel ezért a
logikáért: az üzemeltetett ügynök a kódodat futtatja a Foundry által felügyelt infrastruktúrán.

### Indulj ki a platformból és a felelősségi határokból

Ezzel az áttekintéssel igazítsd az irányítás mértékét a bevezetési helyzethez, ahelyett, hogy
alapértelmezés szerint a legrugalmasabb megoldást választanád.

| Platform és lehetőség | Amit biztosítasz | Ki felel a vezérlésért és a végrehajtásért? | Akkor válaszd, ha |
|---|---|---|---|
| **Foundry Agent Service: promptügynök** | Egy modell, utasítások és támogatott eszközök, verziózott konfigurációként mentve | A Foundry futtatja az ügynököt, és összehangolja a modelljét és eszközeit; a Responses API-n keresztül hívod meg | A feladatot az utasítások és a támogatott eszközök lefedik, egyedi futtatókörnyezeti kód nélkül |
| **Foundry Agent Service: hangalapú promptügynök** | A hangügynök konfigurációja | A Foundry kezeli a vezérlést; az ügyfelek a Voice Live-on keresztül csatlakoznak | Valós idejű, beszédalapú interakcióra van szükséged a hangvezérlés saját üzemeltetése nélkül |
| **Foundry Agent Service: üzemeltetett ügynök** | A kódod és keretrendszered, konténerként csomagolva | Te felelsz az alkalmazáslogikáért; a Foundry biztosítja a végpontot, az identitást, a skálázást, a munkameneteket és a megfigyelhetőséget | Egyedi vezérlésre, köztes rétegre, állapotra, elágazásokra, emberi jóváhagyásokra vagy többügynökös folyamatokra van szükséged |
| **Microsoft 365 Copilot: deklaratív ügynök** | Utasítások, tudás és műveletek | A Copilot biztosítja a vezérlőt és a modelleket, további motor üzemeltetése nélkül | A Copilotot a meglévő vezérlési és Microsoft 365-ös szabályozási keretén belül szeretnéd bővíteni |
| **Microsoft 365 Copilot: egyedi motorú ügynök** | A modelljeid és a vezérlésed | Te felelsz a motorért, és a Microsoft 365-ön kívüli üzemeltetésről is te gondoskodsz | Összetett vagy autonóm munkafolyamatokra, illetve ügynökök közötti együttműködésre van szükséged |

Ez a kurzus a **Microsoft Foundryt**. használja. Az üzemeltetett ügynök használhatja a Microsoft Agent Frameworköt,
a LangGraphot, az OpenAI Agents SDK-t vagy más keretrendszert; a konténer a telepítés határa,
nem pedig egy adott vezérlési könyvtár használatának követelménye. Az üzemeltetett
ügynökök hosszan futó, hibatűrő működése 2026. október **28-án**. vált általánosan elérhetővé. Ez az elérhetőség nem tesz automatikusan minden
alkalmazást hibatűrővé: a helyreállítást és a műveletek ismétlődésének kezelését is tervezd meg.

A **Responses API közvetlen** hívása is egy lehetőség, ha az alkalmazásod kezeli az
ügynök definícióját, és nincs szüksége mentett ügynökerőforrásra. Ne keverd össze ezt a mintát egy
verziózott promptügynök vagy egy üzemeltetett alkalmazás telepítésével. A Foundry deklaratív munkafolyamatai (előzetes verziója) megszűnt
2026. **december 1-jén**; ; új egyedi munkafolyamatokhoz használj kódalapú vezérlést a Microsoft
Agent Frameworkkel, üzemeltetett ügynökben.

### A Microsoft Copilot harnessre futtatókörnyezet-választásként tekints

A **Microsoft Copilot harness** Microsoft által felügyelt ügynökhurkot biztosít. A folyamat előrehaladtával kiválasztja a lépéseket,
eszközöket hív meg, újrafelhasználható képességeket alkalmaz, fájlokkal dolgozik egy homokozóban, és
körülhatárolt feladatokat delegál beépített alügynököknek. Ez nem egy negyedik Foundry-ügynöktípus.

A Foundryban a harness **2026. október 28-án nyilvános előzetes verzióba lépett**. Olyan
**promptügynökhöz** válaszd, amelynek több lépésből álló eszköz-, képesség-, fájl- vagy parancsvégrehajtásra van szüksége anélkül, hogy a
csapatodnak kellene működtetnie a vezérlőhurkot. Az erőforrás továbbra is promptügynök marad, amelyet a saját
Responses API-végpontján keresztül hívsz meg. A képességei közé tartoznak a fájlrendszer-, shell-, webes lekérdezési és alügynök-
eszközök, mappákba csomagolt képességek, valamint a kompatibilis MCP-eszközök. Minden beszélgetéshez `SKILL.md` külön homokozóba zárt munkaterület tartozik.
külön homokozóba zárt munkaterület tartozik.

> **Fontos tudnivaló:** A Foundryban csak az ügynök **(előzetes verziójú)** létrehozásakor válaszd ki a Microsoft Copilot harness-t; meglévő ügynöknél a váltás nem támogatott.
> A saját modellek használata ebben a futtatókörnyezetben nem támogatott.
> A Microsoft éles számítási feladatokhoz nem javasolja az előzetes verzió használatát.

Hasonlítsd össze a két futtatókörnyezetet a [mentett ügynököt bemutató gyakorlati feladatban](../lesson-2-agent-development/saved-agents/README.md):
először kérj egy alapértelmezett promptügynöktől ellenőrzőlistát, majd kérd meg a harness-t, hogy mentse el, és a következő fordulóban olvassa vissza.

A Copilot Studio is kínál Microsoft Copilot harness-t a standard harness mellett.
A természetes nyelvű szerkesztés **(előzetes verziója)** felváltja a témák kifejezett szerkesztését; a képességek felváltják a
prompteszközöket, a hookok pedig az életciklus-viselkedést szabályozó témákat. Beépített Code
Interpretert és memóriafunkciót **(előzetes verzióban)**, tartalmaz, használatalapú számlázással, a **Copilot Creditsben**.
A Studio frissítési **(előzetes verziója)** standard ügynökből új harness-ügynököt hozhat létre; ne
feltételezd, hogy a Foundry kiválasztási korlátai ugyanígy érvényesek minden platformon.

### A fejlesztési és éles környezeti döntéseket kezeld külön

Válassz Microsoft által felügyelt vezérlőhurkot, ha az általa támogatott működés elegendő. Válassz üzemeltetett ügynököt,
ha neked kell felelned a keretrendszerért, a vezérlésért, a köztes rétegért, a függőségekért vagy a folyamatmodellért.
Mindkét esetben ellenőrizd az identitásokat, az eszközök jogosultságait, a jóváhagyási határokat, a nyomkövetést és a költségeket a
telepítés előtt. A felügyelt futtatókörnyezet nem mentesít az eszközeid működéséért viselt felelősség alól.

A Microsoft 365-felhasználók deklaratív ügynökei öröklik a Microsoft 365 biztonsági, megfelelőségi és
felelős MI-vel kapcsolatos vezérlőit. Az egyedi motorú ügynökök nagyobb irányítást adnak, de a motor biztonságáért
és megfelelőségéért viselt felelősség nálad marad. A Foundry-ügynökök a Microsoft
Teamsben és a Microsoft 365 Copilotban is közzétehetők: az, hogy hol találkoznak a felhasználók az ügynökkel, nem határozza meg, ki felel a motorjáért.

> **Fontos tudnivaló:** Azt szeretnéd, hogy a Microsoft működtesse a döntési hurkot? Válassz deklaratív ügynököt vagy Foundry
> promptügynököt; a Copilot harness **(előzetes verzióját)** a Foundryban csak az előzetes verzió feltételeinek elfogadása után vedd fontolóra.
> Saját magad szeretnéd működtetni a hurkot? Válassz egyedi motorú vagy Foundryban üzemeltetett ügynököt.

### Miért üzemeltetett ügynököt használ ez a kurzus?

A fejlesztők bevezetését segítő ügynököd a következő feladatköröket fogja össze: **Munkatárskeresés**, **Feladatajánlás** és
**Kódolási asszisztens** A Microsoft Agent Framework lehetővé teszi, hogy te irányítsd az útválasztást,
az átadásokat és a többügynökös vezérlést, ahelyett, hogy egy rögzített, felügyelt huroktól függnél. **Ezért
telepítünk üzemeltetett ügynököt a 4. leckében..** A telepítés szándékosan egyetlen, eszközöket használó
ügynökkel indul, amely a munkatársak keresését, a tanulást és a kódolást kezeli, nem pedig a teljes szakértői munkafolyamatot; a 2–3. lecke
az átadásokat tanítja meg, a 7. lecke pedig hálózatba kapcsolt társügynököket ad hozzá. Az üzemeltetett ügynök lehetővé teszi a továbblépést az egyedi
vezérlés felé anélkül, hogy magadnak kellene kezelned az üzemeltetési infrastruktúrát.

## MI-ügynökös felhasználási esetünk

![Mit építünk?](../../../translated_images/hu/what-are-we-building.1ff3b9a752eb8570.webp)

Ebben a kurzusban egy olyan MI-ügynökalkalmazást fogunk építeni, amely segíti az új fejlesztők beilleszkedését az MI-ügynökök fejlesztésével foglalkozó csapatunkba.!

Mielőtt bármilyen fejlesztési munkába kezdenénk, egy sikeres MI-ügynökalkalmazás létrehozásának első lépése világos forgatókönyvek meghatározása arról, hogyan szeretnénk, hogy a felhasználók az MI-ügynökeinkkel dolgozzanak.

Ehhez az alkalmazáshoz a következő forgatókönyveket használjuk:

**1. forgatókönyv**:  Új munkatárs csatlakozik a szervezetünkhöz, és többet szeretne megtudni a csapatáról, valamint arról, hogyan veheti fel a kapcsolatot a tagjaival.

**2. forgatókönyv:** Egy új munkatárs tudni szeretné, mi lenne a legjobb első feladat, amellyel elkezdheti a munkát.

**3. forgatókönyv:** Egy új munkatárs olyan tanulási forrásokat és kódmintákat szeretne gyűjteni, amelyek segítik a feladat elvégzésének megkezdésében.

## Az eszközök és szolgáltatások meghatározása

Most, hogy összeállítottuk ezeket a forgatókönyveket, a következő lépés annak meghatározása, hogy MI-ügynökeinknek milyen eszközökre és szolgáltatásokra lesz szükségük a feladatok elvégzéséhez.

Ez a folyamat a kontextustervezés kategóriájába tartozik, mivel arra összpontosítunk, hogy MI-ügynökeink a megfelelő időben a megfelelő kontextussal rendelkezzenek a feladatok elvégzéséhez.

Haladjunk végig a forgatókönyveken egyenként, és tervezzük meg megfelelően az ügynököket: soroljuk fel mindegyik ügynök feladatát, eszközeit és a kívánt eredményeket.

![Ügynöktervezés](../../../translated_images/hu/agent-design.07edb7ae37f47803.webp)

### 1. forgatókönyv – Munkatárskereső ügynök

**Feladat** -   Válaszoljon a szervezet munkatársaival kapcsolatos kérdésekre, például a belépés dátumára, a jelenlegi csapatra, a helyszínre és a legutóbbi pozícióra vonatkozóan.

**Eszközök** - Az aktuális munkatársi lista és a szervezeti ábra adattára

**Eredmények** - Képes információkat lekérni az adattárból, hogy általános szervezeti kérdésekre és konkrét munkatársakkal kapcsolatos kérdésekre válaszoljon.

### 2. forgatókönyv – Feladatajánló ügynök

**Feladat** - Az új munkatárs fejlesztői tapasztalatai alapján javasoljon 1–3 olyan problémát, amelyen az új munkatárs dolgozhat.

**Eszközök** - GitHub MCP Server a nyitott problémák lekéréséhez és fejlesztői profil készítéséhez

**Eredmények** - Hasonlítsa össze a fejlesztő legutóbbi, nyilvánosan látható commitjait az általa megadott adattár nyitott problémáival. Ha a rendelkezésre álló előzmény túl rövid ahhoz, hogy ajánlást lehessen tenni, magyarázza el, mi hiányzik.

### 3. forgatókönyv – Kódolási asszisztens ügynök

**Feladat** - A Feladatajánló ügynök által ajánlott nyitott problémák alapján kutasson fel forrásokat, és készítsen kódrészleteket a munkatárs segítségére.

**Eszközök** - Microsoft Learn MCP a források megkereséséhez; kódolási modell egyedi kódrészletek készítéséhez.

**Eredmények** - Ha további kódolási segítséget kérsz, a munkafolyamat a Microsoft Learn MCP segítségével
megkeresi a forrásokat, majd átadja a feladatot a Kódolási ügynöknek, amely magyarázatokkal ellátott kódrészleteket készít.
A mellékelt kódolási példa a modellel kódot generál; a Code Interpreterben
nem futtatja le azt a kódot.

## Ügynökalkalmazásunk architektúrájának megtervezése

Most, hogy meghatároztuk az egyes ügynökeinket, készítsünk egy architektúra- diagramot, amely segít megérteni, hogyan működnek együtt és külön-külön az egyes ügynökök a feladattól függően:

![Ügynökarchitektúra](../../../translated_images/hu/agent-architecture.4fd5efa371e77a3c.webp)

A 2. leckében a GitHub-feladatokat ajánló ügynök külön fut. Ha segítséget szeretnél a probléma kutatásához vagy a kódoláshoz, másold be az ajánlott problémát a bevezetési munkafolyamatba. Maga a munkafolyamat a munkatársi, tanulási és kódolási szakértők között irányítja a feladatokat.

## Következő lépések

Most, hogy megterveztük az egyes ügynököket és az ügynökrendszerünket, térjünk át a következő leckére, ahol kifejlesztjük ezeket az ügynököket.!

## Források

- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és az üzemeltetett ügynökök hibatűrő működése](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A Microsoft 365 Copilot deklaratív és egyedi motorú ügynökeinek összehasonlítása](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrációja a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [A Foundry deklaratív munkafolyamatainak megszüntetése és migrálása](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Hibatűrés hosszan futó, üzemeltetett ügynököknél](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Következő:** [2. lecke — Ügynökfejlesztés](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->