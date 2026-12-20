# 1. lecke: MI-ügynökök tervezése

Ebben a leckében egy asszisztenst tervezel egy fejlesztő munkahelyi első hetére. Kiválasztod az ügynök típusát, eldöntöd, ki felel a szakértők közötti irányításért, és minden betanulási feladathoz hozzárendeled a szükséges eszközöket és adatokat.

> **Mielőtt elkezded a kurzust.** Ez az első lecke elméleti jellegű — nincs futtatható kód.
> A [2. leckétől](../lesson-2-agent-development/README.md) kezdve szükséged lesz egy **Azure
> előfizetésre** és hozzáférésre a **Microsoft Foundry**, szolgáltatáshoz, valamint egy üzembe helyezett **`gpt-5.1` modellre**
> (`gpt-5-codex` kódolási feladatokhoz), **Python 3.12-re+**, és az **Azure CLI-re**
> (`az login`). A teljes [listát és a hivatkozásokat](../README.md#what-you-need) a kurzus README-fájljában találod.
> Lásd a kurzus README-fájlját.

## Mik azok az MI-ügynökök?

![Mik azok az MI-ügynökök?](../../../translated_images/hu/what-are-ai-agents.47a544a1d03481ab.webp)

Az ügynök egy modellt és utasításokat használ annak eldöntésére, hogyan hajtson végre egy feladatot. Ha például egy új munkatárs megkérdezi: „Ki irányítja a csapatomat?”, az alkalmazotti ügynöknek ki kell keresnie a választ, nem pedig találgatnia.

- **Modell és utasítások:** A modell értelmezi a kérést; az utasításai ismertetik a feladatát, és azt, mikor kell lekérdeznie a címtárat.
- **Eszközök:** Az eszköz lehetővé teszi, hogy az ügynök a modellen kívül is végrehajtson valamit, például fájlban keressen, vagy API-n keresztül lekérdezze a nyitott hibajegyeket.
- **Beszélgetési állapot:** Az állapot megőrzi a kontextust a fordulók között. Ha valamit külön beszélgetések között is meg akarunk jegyezni, ahhoz kifejezett tárolási és visszakeresési megoldás szükséges; ez nem történik meg automatikusan.

## Ügynöktípus választása

Az eszközök kiválasztása előtt döntsd el, hogy az ügynök mekkora részét kell neked felügyelned. A Microsoft minden platformon különböző ügynöktípusokat
határoz meg, ezért a Foundry promptügynöke és a Microsoft 365 deklaratív ügynöke
nem felcserélhető elnevezések. Indulj ki ebből az éles környezetre vonatkozó kérdésből: **ki felel a vezérlésért
és a futtatókörnyezetért — a Microsoft vagy te?** A vezérlési logika választja ki a következő modellhívást,
eszközt, szakértőt vagy jóváhagyási lépést. A felügyelt üzemeltetés nem feltétlenül jelenti azt, hogy a Microsofté ez a
logika: a hosztolt ügynök a kódodat a Foundry által felügyelt infrastruktúrán futtatja.

### Indulj ki a platformból és a felelősségi határokból

Ezzel az áttekintéssel igazítsd a szükséges vezérlés mértékét a betanulási helyzethez, ahelyett, hogy
alapértelmezés szerint a legrugalmasabb lehetőséget választanád.

| Platform és lehetőség | Amit te biztosítasz | Ki felel a vezérlésért és a végrehajtásért? | Akkor válaszd, ha |
|---|---|---|---|
| **Foundry Agent Service: promptügynök** | Modell, utasítások és támogatott eszközök, verziózott konfigurációként mentve | A Foundry futtatja az ügynököt, és összehangolja a modellt és az eszközöket; te a Responses API-n keresztül hívod meg | Az utasítások és a támogatott eszközök elegendőek a feladathoz, és nincs szükség egyedi futtatókörnyezeti kódra |
| **Foundry Agent Service: hangalapú promptügynök** | A hangügynök konfigurációja | A Foundry kezeli a vezérlést; az ügyfelek a Voice Live-on keresztül csatlakoznak | Valós idejű beszédalapú interakcióra van szükséged a hangvezérlés saját üzemeltetése nélkül |
| **Foundry Agent Service: hosztolt ügynök** | A kódod és a keretrendszered konténerbe csomagolva | Az alkalmazáslogika a te felelősséged; a Foundry biztosítja a végpontot, az identitást, a skálázást, a munkameneteket és a megfigyelhetőséget | Egyedi vezérlésre, köztes rétegre, állapotra, elágazásokra, emberi jóváhagyásokra vagy többügynökös folyamatokra van szükséged |
| **Microsoft 365 Copilot: deklaratív ügynök** | Utasítások, tudás és műveletek | A Copilot biztosítja a vezérlést és a modelleket; nincs szükség külön motor üzemeltetésére | A Copilotot a meglévő vezérlési és Microsoft 365-ös szabályozási keretein belül szeretnéd bővíteni |
| **Microsoft 365 Copilot: egyedi motorral működő ügynök** | A modelljeid és a vezérlésed | Te felelsz a motorért, az üzemeltetést pedig a Microsoft 365-ön kívül oldod meg | Összetett vagy autonóm munkafolyamatokra, illetve ügynökök közötti együttműködésre van szükséged |

Ez a kurzus a **Microsoft Foundryt**. Egy hosztolt ügynök használhatja a Microsoft Agent Frameworköt,
a LangGraphot, az OpenAI Agents SDK-t vagy más keretrendszert; az üzembe helyezés határát a konténer jelöli ki,
nem követelmény tehát egy adott vezérlési könyvtár használata. A hosztolt
ügynökök hosszú ideig futó működésének ellenálló képessége általánosan elérhetővé vált **2026. október 28-án**. Ez az elérhetőség nem tesz automatikusan minden
alkalmazást ellenállóvá: a helyreállítást és az ismételt műveletek kezelését is tervezd meg.

A **Responses API közvetlen meghívása** egy másik lehetőség, ha az alkalmazásod kezeli az
ügynök definícióját, és nincs szükséged mentett ügynökerőforrásra. Ne keverd össze ezt a megközelítést egy
verziózott promptügynök vagy hosztolt alkalmazás üzembe helyezésével. A Foundry deklaratív munkafolyamatai (előzetes verziója) kivezetésre került
2026. **december 1-jén**; új egyedi munkafolyamatokhoz használj kódalapú vezérlést a Microsoft
Agent Frameworkkel, hosztolt ügynökben.

### A Microsoft Copilot harnessre futtatókörnyezeti választásként tekints

A **Microsoft Copilot harness** Microsoft által felügyelt ügynökciklust biztosít. A folyamat előrehaladtával kiválasztja a lépéseket,
eszközöket hív meg, újrafelhasználható képességeket alkalmaz, fájlokkal dolgozik egy elkülönített környezetben, és
korlátozott feladatokat delegál beépített alügynököknek. Ez nem egy negyedik Foundry-ügynöktípus.

A Foundryban a harness **2026. október 28-án nyilvános előzetes verzióba került**. Akkor válaszd, ha egy
**promptügynökre** van szükséged, amely több lépésben képes eszközökkel, képességekkel, fájlokkal vagy parancsokkal dolgozni, anélkül, hogy a
csapatodnak kellene működtetnie a vezérlési ciklust. Az erőforrás továbbra is promptügynök marad, amely az ügynökspecifikus
Responses API-végponton keresztül hívható meg. Képességei közé tartoznak a fájlrendszer-, shell-, webes lekérdezési és alügynök-
eszközök, a mappákba csomagolt `SKILL.md` képességek, valamint a kompatibilis MCP-eszközök. Minden beszélgetéshez külön
elkülönített munkaterület tartozik.

> **Fontos tudnivaló:** A Foundryban csak az ügynök **(előzetes verziójú)** létrehozásakor válaszd ki a Microsoft Copilot harness-t;
> meglévő ügynöknél nem lehet átváltani. Saját modell használata
> nem támogatott ebben a futtatókörnyezetben. A Microsoft nem javasolja az előzetes verziót éles környezetben való használatra.

Hasonlítsd össze a két futtatókörnyezetet a [mentett ügynökös laborban](../lesson-2-agent-development/saved-agents/README.md):
először kérj egy alapértelmezett promptügynöktől ellenőrzőlistát, majd kérd meg a harness-t, hogy mentse el, és a következő fordulóban olvassa be.

A Copilot Studio is kínálja a Microsoft Copilot harness-t a szokásos harness mellett.
A természetes nyelvű létrehozás **(előzetes verziója)** felváltja a témák explicit megadását; a képességek váltják fel
a prompteszközöket, az eseménykezelők pedig a témákat az életciklus viselkedésének szabályozásában. A rendszer natív Code
Interpretert és memóriát **(előzetes verzióban)**, is tartalmaz, használatalapú számlázással a **Copilot Creditsben**.
A Studio frissítési **(előzetes verziója)** lehetővé teszi, hogy szabványos ügynökből új harness-ügynököt hozz létre; ne
feltételezd, hogy a Foundry kiválasztási korlátozásai minden platformon ugyanúgy érvényesek.

### A gyártási döntéseket külön kezeld

Válaszd a Microsoft által felügyelt ciklust, ha az általa támogatott viselkedés elegendő. Válassz hosztolt ügynököt,
ha neked kell kezelned a keretrendszert, a vezérlést, a köztes réteget, a függőségeket vagy a folyamatmodellt.
Mindkét esetben üzembe helyezés előtt vizsgáld felül az identitásokat, az eszközengedélyeket, a jóváhagyási határokat, a nyomkövetést és a költségeket.
A felügyelt futtatókörnyezet nem szünteti meg a felelősségedet az eszközeid működéséért.

A Microsoft 365-öt használók számára a deklaratív ügynökök öröklik a Microsoft 365 biztonsági, megfelelőségi és
felelős MI-vel kapcsolatos szabályozását. Az egyedi motorral működő ügynökök nagyobb ellenőrzést biztosítanak, a motor biztonságáért
és megfelelőségéért viszont te felelsz. A Foundry-ügynökök a Microsoft
Teamsben és a Microsoft 365 Copilotban is közzétehetők: az, hogy a felhasználók hol találkoznak egy ügynökkel, nem határozza meg, ki felel a motorjáért.

> **Fontos tudnivaló:** Azt szeretnéd, hogy a Microsoft futtassa a döntési ciklust? Válassz deklaratív ügynököt vagy Foundry-
> promptügynököt; a Copilot harness **(előzetes verzióját)** csak akkor vedd fontolóra a Foundryban, ha elfogadod az
> előzetes verzió feltételeit. Saját magad akarod kezelni a ciklust? Válassz egyedi motorral működő ügynököt vagy Foundry-hosztolt ügynököt.

### Miért használ ez a kurzus hosztolt ügynököt?

A fejlesztői betanulási ügynököd a következő feladatköröket fogja össze: **munkatársak keresése**, **feladatok ajánlása** és
**kódolási segítség** A Microsoft Agent Framework segítségével te kezeled az irányítást,
az átadásokat és a többügynökös vezérlést, ahelyett, hogy egy rögzített, felügyelt ciklustól függenél. **Ezért
helyezünk üzembe hosztolt ügynököt a 4. leckében.** Ez az üzembe helyezés szándékosan egyetlen, eszközöket használó
ügynökkel indul, amely a munkatársak keresését, a tanulást és a kódolást kezeli, nem pedig a teljes szakértői munkafolyamatot; a 2–3. lecke
az átadásokat tanítja meg, a 7. lecke pedig hálózatba kapcsolt társügynököket ad hozzá. A hosztolt ügynök lehetővé teszi, hogy később egyedi
vezérlést alakíts ki anélkül, hogy magadnak kellene kezelned az üzemeltetési infrastruktúrát.

## MI-ügynökünk felhasználási esete

![Mit építünk?](../../../translated_images/hu/what-are-we-building.1ff3b9a752eb8570.webp)

Ebben a kurzusban egy olyan MI-ügynök alkalmazást építünk, amely segíti az új fejlesztők betanulását az MI-ügynökök fejlesztésével foglalkozó csapatunkban.!

Mielőtt bármilyen fejlesztési munkába kezdenénk, egy sikeres MI-ügynök alkalmazás létrehozásának első lépése annak egyértelmű meghatározása, hogy a felhasználóktól milyen módon várjuk el, hogy az MI-ügynökeinkkel dolgozzanak.

Ehhez az alkalmazáshoz a következő esetekkel foglalkozunk:

**1. eset**:  Egy új munkatárs csatlakozik a szervezetünkhöz, és többet szeretne megtudni a csapatáról, valamint arról, hogyan léphet kapcsolatba a tagjaival.

**2. eset:** Egy új munkatárs tudni szeretné, mi lenne számára a legjobb első feladat.

**3. eset:** Egy új munkatárs tananyagokat és kódmintákat szeretne gyűjteni, hogy elkezdhesse a feladat elvégzését.

## Az eszközök és szolgáltatások azonosítása

Most, hogy meghatároztuk ezeket az eseteket, következő lépésként rendeljük hozzájuk azokat az eszközöket és szolgáltatásokat, amelyekre az MI-ügynökeinknek szükségük lesz a feladatok elvégzéséhez.

Ez a folyamat a kontextusmérnökség kategóriájába tartozik, hiszen arra összpontosítunk, hogy MI-ügynökeink a megfelelő időben a megfelelő kontextust kapják a feladatok elvégzéséhez.

Haladjunk végig az eseteken egyenként, és alkalmazzunk jó ügynöki tervezési gyakorlatokat az egyes ügynökök feladatának, eszközeinek és elvárt eredményeinek felsorolásával.

![Ügynöktervezés](../../../translated_images/hu/agent-design.07edb7ae37f47803.webp)

### 2. eset – Feladatajánló ügynök

**Feladat** -   Válaszoljon a szervezet munkatársaival kapcsolatos kérdésekre, például a belépés dátumáról, a jelenlegi csapatról, a tartózkodási helyről és az utolsó pozícióról.

**Eszközök** - Az aktuális munkatársi lista és szervezeti ábra adattára

**Eredmények** - Képes az adattárból információkat lekérni, hogy válaszoljon általános, szervezettel kapcsolatos és konkrét, munkatársakra vonatkozó kérdésekre.

### 2. eset – Feladatajánló ügynök

**Feladat** - Az új munkatárs fejlesztői tapasztalata alapján javasoljon 1–3 olyan hibajegyet, amelyen az új munkatárs dolgozhat.

**Eszközök** - GitHub MCP Server nyitott hibajegyek lekéréséhez és a fejlesztői profil összeállításához

**Eredmények** - Párosítsa a fejlesztő legutóbbi, látható commitjait az általa megadott adattár nyitott hibajegyeivel. Ha az elérhető előzmények túl rövidek az ajánláshoz, magyarázza el, mi hiányzik.

### 3. eset – Kódolási asszisztens ügynök

**Feladat** - A „Feladatajánló” ügynök által ajánlott nyitott hibajegyek alapján kutasson, biztosítson forrásokat, és készítsen kódrészleteket a munkatárs segítségére.

**Eszközök** - Microsoft Learn MCP források kereséséhez; kódolási modell egyedi kódrészletek előállításához.

**Eredmények** - Ha további kódolási segítséget kérsz, a munkafolyamat a Microsoft Learn MCP segítségével
forrásokat keres, majd átadja a feladatot a Kódolási ügynöknek, hogy magyarázatokkal ellátott kódrészleteket készítsen.
A mellékelt kódolási példa a modellel generál kódot; nem futtatja azt a Code
Interpreterben.

## Ügynökalkalmazásunk megtervezése

Most, hogy meghatároztuk az egyes ügynököket, készítsünk egy architektúra-ábrát, amely segít megérteni, hogyan működnek együtt, illetve külön-külön az egyes ügynökök a feladattól függően:

![Ügynökarchitektúra](../../../translated_images/hu/agent-architecture.4fd5efa371e77a3c.webp)

A 2. leckében a GitHub-feladatajánló külön fut. Ha kutatási vagy kódolási segítséget szeretnél, másold be az ajánlott hibajegyet a betanulási munkafolyamatba. Maga a munkafolyamat a munkatársakért, a tanulásért és a kódolásért felelős szakértők között irányítja a feladatokat.

## Következő lépések

Most, hogy megterveztük az egyes ügynököket és az ügynökrendszerünket, folytassuk a következő leckével, amelyben kifejlesztjük ezeket az ügynököket.!

## Források

- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és a hosztolt ügynökök ellenálló képessége](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A Microsoft 365 Copilot deklaratív és egyedi motorral működő ügynökeinek összehasonlítása](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrálása a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [A Foundry deklaratív munkafolyamatainak kivezetése és az átállás](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [A hosztolt ügynökök hosszú ideig tartó működésének ellenálló képessége](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Következő:** [2. lecke — Ügynökfejlesztés](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->