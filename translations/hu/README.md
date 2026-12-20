# MI-ügynökök építése a nulláról éles használatig

![MI-ügynökök építése a nulláról éles használatig](../../translated_images/hu/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Többnyelvű támogatás

#### A fordításokat karbantartja: [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arab](../ar/README.md) | [Bengáli](../bn/README.md) | [Bolgár](../bg/README.md) | [Burmai (Mianmar)](../my/README.md) | [Kínai (Egyszerűsített)](../zh-CN/README.md) | [Kínai (Hagyományos, Hongkong)](../zh-HK/README.md) | [Kínai (Hagyományos, Makaó)](../zh-MO/README.md) | [Kínai (Hagyományos, Tajvan)](../zh-TW/README.md) | [Horvát](../hr/README.md) | [Cseh](../cs/README.md) | [Dán](../da/README.md) | [Holland](../nl/README.md) | [Észt](../et/README.md) | [Finn](../fi/README.md) | [Francia](../fr/README.md) | [Német](../de/README.md) | [Görög](../el/README.md) | [Héber](../he/README.md) | [Hindi](../hi/README.md) | [Magyar](./README.md) | [Indonéz](../id/README.md) | [Olasz](../it/README.md) | [Japán](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreai](../ko/README.md) | [Litván](../lt/README.md) | [Maláj](../ms/README.md) | [Malajálam](../ml/README.md) | [Maráthi](../mr/README.md) | [Nepáli](../ne/README.md) | [Nigériai pidzsin](../pcm/README.md) | [Norvég](../no/README.md) | [Perzsa (Fárszi)](../fa/README.md) | [Lengyel](../pl/README.md) | [Portugál (Brazília)](../pt-BR/README.md) | [Portugál (Portugália)](../pt-PT/README.md) | [Pandzsábi (Gurmukhi)](../pa/README.md) | [Román](../ro/README.md) | [Orosz](../ru/README.md) | [Szerb (Cirill)](../sr/README.md) | [Szlovák](../sk/README.md) | [Szlovén](../sl/README.md) | [Spanyol](../es/README.md) | [Szuahéli](../sw/README.md) | [Svéd](../sv/README.md) | [Tagalog (Filippínó)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Török](../tr/README.md) | [Ukrán](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnámi](../vi/README.md)

> **Helyi klónozás?**
>
> Ez az adattár több mint 50 nyelvi fordítást tartalmaz, ami jelentősen növeli a letöltés méretét. A fordítások nélküli klónozáshoz használj sparse checkoutot:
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
> Így mindent megkapsz, amire a tanfolyam elvégzéséhez szükséged van, ráadásul sokkal gyorsabb letöltéssel.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Tanfolyam, amely az MI-ügynökök fejlesztési életciklusának alapjait tanítja

[![GitHub-licenc](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-közreműködők](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-problémák](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull requestek](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Várjuk a pull requesteket](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Kezdés

Ez a tanfolyam az MI-ügynökök építésének és üzembe helyezésének alapjait bemutató leckéket tartalmaz.

Minden lecke az előzőre épül, ezért azt javasoljuk, hogy az elejétől indulj, és haladj végig a tanfolyamon.

Ha többet szeretnél megtudni az MI-ügynökök témájáról, nézd meg az [MI-ügynökök kezdőknek tanfolyamot](https://aka.ms/ai-agents-beginners).

### Ismerkedj meg más tanulókkal, és kapj választ a kérdéseidre

Ha elakadsz, vagy kérdésed van az MI-ügynökök építésével kapcsolatban, csatlakozz a témának szentelt Discord-csatornánkhoz a [Microsoft Foundry Discordon](https://discord.gg/Kuaw3ktsu6).

### Amire szükséged lesz

Az 1. és 5. lecke a tervezési és éles környezetbeli döntésekre összpontosít. A többi lecke futtatható példákat tartalmaz. A következőt [elágaztathatod ezt az adattárat](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) hogy létrehozd a saját példányodat.

Ez a tanfolyam jelenleg a következőket használja:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — egy üzembe helyezett **GPT-5 sorozatú** modellel (például `gpt-5.1`). Ne **használj** kivezetett GPT-4o- vagy / GPT-4.1-modelleket.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — jelentkezz be a `az login` paranccsal bármelyik példa futtatása előtt
- **Python 3.12 vagy újabb**

Kezdés előtt győződj meg róla, hogy hozzáférsz ezekhez a szolgáltatásokhoz.

**A modellek életciklusa:** A Foundry-modellek előre közzétett ütemterv szerint kerülnek kivezetésre. 2026. december 10-i állapot szerint a Microsoft Learn a következőt jelöli meg: `gpt-5-codex` (a kódolási ügynök modelljének) kivezetési dátuma **2027. március 17.** és `gpt-5.1` dátumot **2027. július 13-án**; az újabb GPT-5- és GPT-6-modellek általánosan elérhetők. A legtöbb szöveges ügynököt használó példa egy környezeti változóból olvassa be az üzembe helyezés nevét, például `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` vagy `MODEL_DEPLOYMENT`; egyes példáknál kötelező megadni, mások alapértelmezett értéket használnak. Újabb modellre váltáshoz helyezd üzembe, majd módosítsd a példa változóját vagy a mentett ügynökkonfigurációt. Néhány jegyzék közvetlenül megadja a modellt, köztük a 8. lecke is: `azure.yaml`. Ellenőrizd a [modellek kivezetési ütemtervét](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) mielőtt nekikezdesz. Egy heti CI-ellenőrzés figyelmeztet, ha a tanfolyam által megnevezett modell kivezetése közeleg.

### Fejlesztés konténerben

A [devcontainer-konfiguráció](../../.devcontainer/devcontainer.json) nyilvános
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` lemezképet használ, és biztosítja a Python 3.12-t, a
Node.js 22-t, az Azure CLI-t és az Azure Developer CLI-t (`azd`), a Docker CLI-t, valamint a Python- és Bicep-
bővítményeket a VS Code-hoz. GitHub Codespacesben is működik. A `3-` előtag rögzíti a
lemezkép főverzióját; a `3.12` a Pythont a tanfolyam CI-je által használt verzióra rögzíti.
A konténer beállításához nincs szükség privát regiszterre vagy Azure-bejelentkezésre.

1. Helyi fejlesztéshez telepítsd a Docker Desktopot (vagy egy másik Docker-kompatibilis futtatókörnyezetet) és a VS Code **Dev Containers** bővítményét, majd indítsd el a Dockert.
2. Nyisd meg ezt az adattárat a VS Code-ban, és futtasd a **Dev Containers: Reopen in Container** parancsot a parancskatalógusból, vagy hozz létre egy Codespace-et az adattárhoz.
3. Várd meg, amíg a beállítás telepíti a gyökérkönyvtár Python-függőségeit a `/home/vscode/.venvs/course`mappába; ez automatikusan kiválasztódik a Pythonhoz és az új terminálokhoz. Ne aktiválj a gazda operációs rendszereden létrehozott virtuális környezetet.
4. Hozz létre egy gyökérkönyvtári `.env` fájlt innen: [`.env.example`](../../.env.example), őrizd meg a meglévő értékeket, majd add meg a Microsoft Foundry-projekted és -modelled beállításait.
5. Jelentkezz be a konténer termináljában a `az login --use-device-code`paranccsal. Az üzembe helyezési leckékhez futtasd ezt is: `azd auth login --use-device-code`.

A példák futtatásához kövesd a leckék utasításait. A DevUI portjai: **8090-8096**, az A2A
kiszolgálóportja **9000**, és a ChatKit-portok: **3000** és **8001** automatikusan továbbításra kerülnek.
A konténer beállítása nem indít el ügynököket, és nem hoz létre Azure-erőforrásokat.

A 4. leckéhez további háttérszolgáltatási, üzemeltetettügynök- és frontendfüggőségek szükségesek. Kövesd a hozzá tartozó
[beállítási útmutatót](./lesson-4-agentdeployment/README.md), és használj külön
virtuális környezetet a Python-komponensekhez, hogy mindegyik a saját függőségeit használja.
A frontendcsomagokat innen telepítsd: `npm ci`
a frontendkönyvtárából.

A fejlesztői konténer Python 3.12-es verziójával futtathatók a tanfolyam példái és a ChatKit. Magához a
üzemeltetett futtatókörnyezethez használd a Python 3.13-as Dockerfile-ját, vagy a lecke `azd` forráskódjából történő
üzembe helyezést; mindkettő a fejlesztői konténertől függetlenül választja ki a futtatókörnyezetet.

Böngészőből használt GitHub Codespaces esetén a frontendet annak a könyvtárából indítsd el,
és futtatáskor kifejezetten engedélyezd a továbbított gazdagépnevet:
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

A konténer a leckék 4. képének összeállításához hozzáfér a gazdagép Docker-démonjához. Csak
megbízható adattárakat nyiss meg benne, mert a Docker-hozzáférés irányítást biztosít a gazdagép démonja felett.
Az Azure-hitelesítő adatok nincsenek csatlakoztatva a gazdagépről; jelentkezz be újra a konténerben,
miután újjáépítetted. A meglévő `.env` fájlokat a konténer beállítása soha nem írja felül.

> **💰 Költségek és törlés.** A gyakorlati leckék valódi Azure-erőforrásokat hoznak létre — egy Microsoft Foundry-
> projektet, egy modelltelepítést, egy vektortárat, valamint (a 4–6. leckében) üzemeltetett ügynököket és eszközkészleteket.
> Ezek költségekkel járhatnak, amíg léteznek. Amikor befejezel egy leckét — vagy a teljes tanfolyamot — töröld a
> már nem szükséges erőforrásokat. A legegyszerűbb megoldás, ha mindent egy külön erőforrás-
> csoportba helyezel, majd a munka végeztével törlöd az egész csoportot:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Az egyes ügynököket, vektortárakat és eszközkészleteket a Foundry-portálról külön-külön is törölheted.

> **Megjegyzés a modellekről.** Ez a tanfolyam minden modellt a **Microsoft Foundry-n**. keresztül tesz elérhetővé. Nem **használja**
> a *GitHub Modelst*, , amelynek szolgáltatása 2026. július 30-án megszűnt **— ez volt a kivezetés dátuma.** A Microsoft Foundry a
> hivatalos átállási útvonal. Ha régebbi kódod a GitHub Modelst hívja, irányítsd át egy Foundry-
> modelltelepítésre.

Kezdd a [Ügynöktípus választása](./lesson-1-agent-design/README.md#choosing-an-agent-type)
anyaggal, amely összehasonlítja a Foundry promptügynökeit és üzemeltetett ügynökeit, a Microsoft Copilot harness **(előzetes verzióját)** a
Foundryban, valamint a Microsoft 365 Copilot-ügynököket. A tanfolyam a Developer Onboarding Agent
logikáját a kódodban tartja, miközben a Foundry kezeli annak éles környezetű üzemeltetését.

A kódbeli különbség megtekintéséhez futtasd a [mentett promptügynök és a felügyelt harness laborfeladatát](./lesson-2-agent-development/saved-agents/README.md). Az alapértelmezett promptügynök visszaad egy beilleszkedési ellenőrzőlistát. A harness-példa egy beszélgetési munkaterületre menti azt, majd a következő fordulóban visszaolvassa. Használd a [4. leckét](./lesson-4-agentdeployment/README.md) ehelyett, ha azt szeretnéd, hogy a Foundry a saját Python-folyamatodat futtassa. Modell, eszköz vagy előzetes verziójú futtatókörnyezet kiválasztása előtt ellenőrizd a [Foundry elérhetőségi táblázatát](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) .

## 🗃️ Leckék

| **Lecke**         | **Leírás**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Ügynöktervezés](./lesson-1-agent-design/README.md)       | Bevezetés a „Developer Onboarding” ügynök felhasználási esetébe, valamint a hatékony ügynökök tervezésébe  |
| [Ügynökfejlesztés](./lesson-2-agent-development/README.md)  | A Microsoft Agent Framework használatával (MAF)specializált ügynökökből álló készletet építünk az új fejlesztők beilleszkedésének támogatására.       |
| [Ügynökök kiértékelése](./lesson-3-agent-evals/README.md)  | A Microsoft Foundry segítségével megtudhatod, milyen jól teljesítenek az MI-ügynökeink, és hogyan javíthatsz rajtuk. |
| [Ügynökök üzembe helyezése](./lesson-4-agentdeployment/README.md)   | A Microsoft Foundry üzemeltetett ügynökeivel és az OpenAI ChatKittel megtudhatod, hogyan helyezhetsz üzembe egy MI-ügynököt éles környezetben.       |
| [Üzemeltetett ügynökök éles környezetben](./lesson-5-hosted-agents-production/README.md)   | Vigyen üzemeltetett ügynököt vállalati éles környezetbe: üzemeltetett ügynökök és képességgazdák, saját tárhely használata, memória és irányítás.       |
| [Microsoft eszköztár](./lesson-6-toolbox/README.md)   | Határozd meg egyszer az eszközöket, és kezeld őket központilag: hozz létre egy eszköztárat, használd egy ügynökből egyetlen MCP-végponton keresztül, és verziózd biztonságosan az eszközöket.       |
| [Többügynökös és A2A](./lesson-7-multi-agent-a2a/README.md)   | Állíts össze ügynököket hálózatba kapcsolt szolgáltatásokként: tegyél elérhetővé egy ügynököt a nyílt Agent-to-Agent (A2A) protokollon keresztül, és használj egy távoli ügynököt partnerként.       |
| [Üzemeltetett ügynökök a saját AKS-en (Előzetes verzió)](./lesson-8-hosted-agents-on-aks/README.md)   | Futtass üzemeltetett ügynököt egy általad kezelt Kubernetes-fürtön: használd a saját AKS-edet, az összehangolt üzemeltetési modellt, a fürt előzetes ellenőrzését és az üzembe helyezési útmutatót.       |
| [Agent Optimizer (Előzetes verzió)](./lesson-9-agent-optimizer/README.md)   | Fejlessz egy ügynököt értékelésvezérelt ciklussal: pontozd az alapállapotot, hagyd, hogy az Agent Optimizer jelölteket javasoljon, majd tekintsd át és alkalmazd a legjobbat.       |
| [Rutinok (Előzetes verzió)](./lesson-10-routines/README.md)   | Futtass egy ügynököt ütemezés szerint vagy esemény hatására, tekintsd meg a futási előzményeket, és töröld a rutinokat, hogy ne fogyasszanak több tokent.       |
| [Hangügynökök](./lesson-11-voice-agents/README.md)   | Adj hangot egy ügynöknek: hozz létre felügyelt hangügynököt, kommunikálj vele Pythonból mikrofon nélkül, és ismerd meg az eseményfolyamatot, a késleltetést és a biztonságot.       |
| [Éles környezetű monitorozás](./lesson-12-production-monitoring/README.md)   | Üzemeltesd az ügynököt az élesítés után: küldj nyomkövetéseket az Application Insightsba, kérdezd le őket KQL-lel, és pontozd az éles forgalmat folyamatos értékeléssel (előzetes verzió).       |
| [CI/ügynökök CD-je](./lesson-13-agent-cicd/README.md)   | Előzd meg az ügynökök visszaesését: futtass értékeléseket és füstteszteket a GitHub Actionsben, majd léptess elő éles környezetbe egy tesztelt verziót.       |
| [Memória és készségek (Előzetes verzió)](./lesson-14-memory-and-skills/README.md)   | Adj az ügynöknek beszélgetéseken átívelő, hosszú távú memóriát, és csomagolj újrafelhasználható, verziózott készségeket, amelyeket az ügynökökhöz rendelhetsz.       |


## A minták ellenőrzése

A [kurzusellenőrzési munkafolyamat](../../.github/workflows/smoke-test-hosted-agent.yml) pull requesteknél, a következő ágra történő pushoknál `main`és hetente fut. A heti futás a tárolón kívüli változásokat is észleli, beleértve a függőségeket, az új azd- vagy Foundry-bővítménykiadásokat és az áthelyezett dokumentációt. Ezeknek a feladatoknak hálózati hozzáférésre van szükségük a csomagok telepítéséhez, de **nincs szükség Azure-fiókra, modell üzembe helyezésére, PAT-re vagy valódi `.env`**.

| Ellenőrzés | Helyi reprodukálás |
| --- | --- |
| A Python-minták működése és az SDK-kompatibilitás | Használj **külön virtuális környezetet** a tároló gyökérkönyvtárában (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13-at, a futtatókörnyezetének megfelelően), és `lesson-4-agentdeployment/chatkit-server` (3.12). Mindegyikben futtasd a következőt: `python -m pip install -r requirements.txt`, `python -m pip check`, majd ezt: `python -m unittest discover -v -s tests`. |
| Fejlesztői tároló | A CI felépíti a teljes `.devcontainer` konfigurációt, beleértve annak funkcióit és a `postCreateCommand`t, majd futtatja a következőket: `python -m pip check` és a gyökérkönyvtár tesztcsomagját `vscode` ként a kurzus virtuális környezetében. A reprodukáláshoz építsd újra a fejlesztői tárolót a VS Code-ban vagy a Codespacesben, és futtasd ezeket az ellenőrzéseket a termináljában. A tároló szerződéses tesztjei azt is megkövetelik, hogy a Python-verziója megfeleljen a kurzus CI-mátrixának. |
| Tárolószerződések | A gyökérkönyvtár tesztcsomagjának része (`tests/test_repository_contracts.py`). Sikertelen, ha egy azd-definíció hiányzó belépési pontra, Dockerfile-ra vagy projektmappára hivatkozik, nem dokumentált változót olvas be, vagy olyan tesztcsomagja van, amelyet a CI nem futtat. A forrásokban elavult modelleket, régi klienseket, valamint éles azonosítókat és titkos adatokat is keres. |
| ChatKit frontend | A következő helyről: `lesson-4-agentdeployment/chatkit-server/frontend`futtasd a következőt: `npm ci` és `npm run build` Node.js 22-vel. |
| Üzembehelyezési csomagolás | A CI lefordítja az opcionális beállításjegyzékhez tartozó Bicep-fájlt, felépíti a 4. lecke üzemeltetett ügynökének és a 8. lecke AKS-ügynökének Docker-lemezképeit a rögzített követelményekből, és ellenőrzi a következőt: `/readiness` mindegyiken. A következőt futtatja: `azd ai agent doctor --local-only` nem irányítható tesztvégponttal minden egyes `azure.yaml` alkalommal a kurzus (üzemeltetett, felügyelt tesztkörnyezetében és az [AKS-en üzemeltetett](./lesson-8-hosted-agents-on-aks/README.md) jelenleg). A pull requestek rögzített azd- és bővítményverziókat használnak (`.github/azd-extensions.txt`); a heti futás a legújabb verziókat is telepíti a következővel: `azd ext install microsoft.foundry`. Nem helyez üzembe ügynököt. |
| Munkafolyamat-szintaxis | A CI actionlintet futtat a kurzus munkafolyamatán, valamint a 13. lecke üzembehelyezési és értékelési sablonjain. Helyben futtasd a következőt: `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentált azd-parancsok | `python .github/scripts/check_azd_docs.py` ellenőrzi a Markdown-példákat és a GitHub Actions `run:` blokkjait, és hibát jelez, ha egy `azd` parancs, alparancs vagy jelző hiányzik a telepített CLI-ből. Futtasd a következő bővítmények telepítése után: `.github/azd-extensions.txt`; bejelentkezés nem szükséges. |
| Modell-életciklus | A heti futás során a `python .github/scripts/check_model_lifecycle.py` összehasonlítja a forrásokban megnevezett összes modellt a [Learn kivezetési ütemtervével](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). 180 nappal a kivezetés előtt figyelmeztet, 60 nappal előtte pedig hibát jelez. |
| Dokumentáció és szintaxis | A CI lefordítja a nyomon követett Python-fájlokat, és ellenőrzi a forrás Markdown-fájlokban szereplő helyi útvonalakat, horgonyokat és nyilvános hivatkozásokat. A létrehozott fordításokat nem szerkesztjük. |

**Mihez szükséges az Azure?:** A helyi ellenőrzések nem tudják megállapítani, hogy egy modell elérhető-e a régiódban, egy identitás hozzáfér-e az adataidhoz, vagy az ügynök hasznos választ ad-e. Egy **meglévő** üzembe helyezés füstteszteléséhez futtasd a következőt: **Foundry-kurzus ellenőrzése → Munkafolyamat futtatása** a `main`helyen. Válaszd ki a következőt: `hosted`, `prompt`, vagy `harness` és add meg a megfelelő ügynök nevét. A prompt/tesztkörnyezet-ellenőrzés a mentett futtatókörnyezetet vizsgálja, promptot küld az ügynök hatókörére korlátozott Responses-végponton keresztül, megköveteli a nem üres, befejezett szöveges választ, majd törli a beszélgetést. Az üzemeltetett ellenőrzés a [4. lecke füstteszt-eseteit](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)használja. Egyik feladat sem helyez üzembe ügynököt.

Állítsd be a tároló változóját: `FOUNDRY_PROJECT_ENDPOINT`, valamint a titkos adatokat: `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` és `AZURE_SUBSCRIPTION_ID` egy ilyen [OIDC-vel föderált GitHub-identitáshoz](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) a következővel: **Foundry User** hozzáférés a tesztprojekthez. A modell- és eszközhívások költségekkel járhatnak. Használd a következőt: [3. lecke](./lesson-3-agent-evals/README.md) a minőség értékeléséhez; a sikeres füstteszt nem jelent minőségi pontszámot.

## 🎒 További kurzusok

Csapatunk további kurzusokat készít! Nézd meg:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j kezdőknek](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js kezdőknek](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain kezdőknek](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / ügynökök
[![AZD kezdőknek](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI kezdőknek](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP kezdőknek](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![AI-ügynökök kezdőknek](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatív MI-sorozat
[![Generatív MI kezdőknek](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatív MI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatív MI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatív MI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Alapvető tanulási anyagok
[![Gépi tanulás kezdőknek](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Adattudomány kezdőknek](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![MI kezdőknek](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kiberbiztonság kezdőknek](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Webfejlesztés kezdőknek](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT kezdőknek](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR-fejlesztés kezdőknek](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot-sorozat
[![Copilot MI-vel támogatott páros programozáshoz](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-kaland](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Közreműködés

A projekt örömmel fogadja a közreműködéseket és javaslatokat. A legtöbb közreműködéshez el kell fogadnod egy
Közreműködői licencszerződést (CLA-t) amelyben kijelented, hogy jogod van megadni, és ténylegesen meg is adod nekünk
a közreműködésed felhasználásának jogait. A részletekért látogass el ide: <https://cla.opensource.microsoft.com>.

Pull request beküldésekor egy CLA-bot automatikusan megállapítja, hogy szükséges-e megadnod
egy CLA-t, és ennek megfelelően jelöli meg a PR-t (például állapotellenőrzéssel vagy megjegyzéssel). Egyszerűen kövesd a
bot utasításait. Ezt csak egyszer kell megtenned az összes olyan tárolóban, amely a CLA-nkat használja.

A projekt elfogadta a [Microsoft nyílt forráskódú magatartási kódexét](https://opensource.microsoft.com/codeofconduct/).
További információért lásd a [Magatartási kódex GYIK-ját](https://opensource.microsoft.com/codeofconduct/faq/) vagy
vedd fel a kapcsolatot a [opencode@microsoft.com](mailto:opencode@microsoft.com) címen, ha további kérdésed vagy észrevételed van.

## Védjegyek

A projekt védjegyeket vagy emblémákat tartalmazhat projektekhez, termékekhez vagy szolgáltatásokhoz. A Microsoft védjegyeinek vagy emblémáinak engedélyezett használatára
a Microsoft
[védjegyekre és arculatra vonatkozó irányelvei](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
vonatkoznak, amelyeket be kell tartani. A Microsoft védjegyeinek vagy emblémáinak módosított projektverziókban történő használata nem keltheti azt a benyomást, hogy a Microsoft támogatja a projektet, és nem okozhat félreértést.
A harmadik felek védjegyeinek vagy emblémáinak használatára az adott harmadik felek irányelvei vonatkoznak.

## Segítség kérése

Ha elakadsz, vagy kérdésed van a MI-alkalmazások fejlesztésével kapcsolatban, csatlakozz:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Ha visszajelzést szeretnél adni a termékről, vagy hibába ütközöl fejlesztés közben, látogass el ide:

[![Microsoft Foundry fejlesztői fórum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->