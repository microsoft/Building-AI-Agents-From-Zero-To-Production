# MI-ügynökök építése a nulláról éles környezetig

![MI-ügynökök építése a nulláról éles környezetig](../../translated_images/hu/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Többnyelvű támogatás

#### A fordítások karbantartója: [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arab](../ar/README.md) | [Bengáli](../bn/README.md) | [Bolgár](../bg/README.md) | [Burmai (Mianmar)](../my/README.md) | [Kínai (Egyszerűsített)](../zh-CN/README.md) | [Kínai (Hagyományos, Hongkong)](../zh-HK/README.md) | [Kínai (Hagyományos, Makaó)](../zh-MO/README.md) | [Kínai (Hagyományos, Tajvan)](../zh-TW/README.md) | [Horvát](../hr/README.md) | [Cseh](../cs/README.md) | [Dán](../da/README.md) | [Holland](../nl/README.md) | [Észt](../et/README.md) | [Finn](../fi/README.md) | [Francia](../fr/README.md) | [Német](../de/README.md) | [Görög](../el/README.md) | [Héber](../he/README.md) | [Hindi](../hi/README.md) | [Magyar](./README.md) | [Indonéz](../id/README.md) | [Olasz](../it/README.md) | [Japán](../ja/README.md) | [Kannada](../kn/README.md) | [Khmer](../km/README.md) | [Koreai](../ko/README.md) | [Litván](../lt/README.md) | [Maláj](../ms/README.md) | [Malajálam](../ml/README.md) | [Maráthi](../mr/README.md) | [Nepáli](../ne/README.md) | [Nigériai pidzsin](../pcm/README.md) | [Norvég](../no/README.md) | [Perzsa (Fárszi)](../fa/README.md) | [Lengyel](../pl/README.md) | [Portugál (Brazília)](../pt-BR/README.md) | [Portugál (Portugália)](../pt-PT/README.md) | [Pandzsábi (Gurmukhi)](../pa/README.md) | [Román](../ro/README.md) | [Orosz](../ru/README.md) | [Szerb (Cirill)](../sr/README.md) | [Szlovák](../sk/README.md) | [Szlovén](../sl/README.md) | [Spanyol](../es/README.md) | [Szuahéli](../sw/README.md) | [Svéd](../sv/README.md) | [Tagalog (Filippínó)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Thai](../th/README.md) | [Török](../tr/README.md) | [Ukrán](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnámi](../vi/README.md)

> **Helyi klónozás előnyben?**
>
> Ez a tároló több mint 50 nyelvi fordítást tartalmaz, ami jelentősen növeli a letöltés méretét. Fordítások nélküli klónozáshoz használj ritkított checkoutot:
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
> Így mindent megkapsz, amire szükséged van a kurzus elvégzéséhez, jóval gyorsabb letöltéssel.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kurzus, amely az MI-ügynökök fejlesztési életciklusának alapjait tanítja

[![GitHub-licenc](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub-közreműködők](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub-problémák](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub-pull kérések](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Várjuk a PR-eket](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Kezdés

Ez a kurzus az MI-ügynökök létrehozásának és üzembe helyezésének alapjait bemutató leckéket tartalmaz.

Minden lecke az előzőre épül, ezért azt javasoljuk, hogy az elejétől indulj, és haladj végig a kurzuson.

Ha többet szeretnél megtudni az MI-ügynökökről, nézd meg az alábbi kurzust: [MI-ügynökök kezdőknek kurzus](https://aka.ms/ai-agents-beginners).

### Ismerkedj meg más tanulókkal, és kapj választ a kérdéseidre

Ha elakadsz, vagy kérdésed van az MI-ügynökök létrehozásával kapcsolatban, csatlakozz az erre a célra létrehozott Discord-csatornánkhoz a [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Amire szükséged lesz

Az 1. és az 5. lecke a tervezési és éles környezeti döntésekre összpontosít. A többi lecke futtatható példákat tartalmaz. Készíthetsz [saját forkot ebből a tárolóból](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) saját példány létrehozásához.

A kurzus jelenleg a következőket használja:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — egy telepített **GPT-5-sorozatú** modellel rendelkező projekt (például `gpt-5.1`). Ne **használj** elavult GPT-4o- vagy / GPT-4.1-modelleket.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — jelentkezz be a következővel: `az login` mielőtt bármelyik példát futtatnád
- **Python 3.12 vagy újabb**

Kezdés előtt győződj meg arról, hogy hozzáférsz ezekhez a szolgáltatásokhoz.

**Modell-életciklus:** A Foundry-modellverziók előre közzétett ütemezés szerint vonulnak ki. 2026. december 10-i állapot szerint a Microsoft Learn a következőt jelzi: `gpt-5-codex` (a kódolóügynök modelljének) kivezetése **2027. március 17-én** és `gpt-5.1` a következő modellé **2027. július 13-án**; az újabb GPT-5- és GPT-6-modellek általánosan elérhetők. A legtöbb szöveges ügynököt használó példa egy környezeti változóból olvassa be az üzembe helyezés nevét, például a `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` vagy a `MODEL_DEPLOYMENT`értékét; néhány esetben ez kötelező, más esetekben van alapértelmezett érték. Újabb modellre való váltáshoz helyezd üzembe az új modellt, majd módosítsd a példa változóját vagy az elmentett ügynökkonfigurációt. Néhány jegyzék közvetlenül adja meg a modellt, ilyen például a 8. lecke `azure.yaml`fájlja. A kezdés előtt ellenőrizd a [modellverziók kivezetési ütemtervét](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) . Heti CI-ellenőrzés figyelmeztet, ha a kurzusban megnevezett modell kivezetése közeleg.

### Fejlesztés konténerben

A [devcontainer-konfiguráció](../../.devcontainer/devcontainer.json) Python 3.12-t,
Node.js 22-t, Azure CLI-t, Azure Developer CLI-t (`azd`), Docker CLI-t, valamint Python- és Bicep-bővítményeket biztosít
a VS Code-hoz. A GitHub Codespacesben is működik.

1. Helyi fejlesztéshez telepítsd a Docker Desktopot (vagy egy másik, Dockerrel kompatibilis futtatókörnyezetet) és a VS Code **Dev Containers** bővítményét, majd indítsd el a Dockert.
2. Nyisd meg ezt a tárolót a VS Code-ban, majd futtasd a következőt: **Dev Containers: Újranyitás konténerben** a parancskatalógusból, vagy hozz létre Codespace-et a tárolóhoz.
3. Várd meg, amíg a beállítás telepíti a gyökérkönyvtár Python-függőségeit ebbe: `/home/vscode/.venvs/course`, amelyet a rendszer automatikusan kiválaszt a Pythonhoz és az új terminálokhoz. Ne aktiválj a gazda operációs rendszeren létrehozott virtuális környezetet.
4. Hozz létre egy gyökérszintű `.env` fájlt a következőből: [`.env.example`](../../.env.example), a meglévő értékek megőrzésével, majd töltsd ki a Microsoft Foundry-projekt és -modell beállításait.
5. A konténer termináljában jelentkezz be ezzel: `az login --use-device-code`. Az üzembe helyezési leckékhez futtasd ezt is: `azd auth login --use-device-code`.

A példák futtatásához kövesd a leckék utasításait. A DevUI-portok: **8090-8096**, az A2A
szerverportja, **9000**, valamint a ChatKit-portok **3000** és **8001** automatikusan továbbításra kerülnek.
A konténer beállítása során nem indulnak el ügynökök, és nem jönnek létre Azure-erőforrások.

A 4. leckéhez további háttérszolgáltatási, üzemeltetett ügynöki és előtér-függőségekre van szükség. Kövesd a leckében található
[beállítási útmutatót](./lesson-4-agentdeployment/README.md), és használj külön
virtuális környezetet a Python-összetevőkhöz, hogy mindegyik a saját függőségeit használja.
Az előtér csomagjait a következő paranccsal telepítsd: `npm ci`
az előtér könyvtárából.

A fejlesztői konténer Python 3.12-es verziójával futtathatók a kurzus példái és a ChatKit. Magához az
üzemeltetett futtatókörnyezethez használd a Python 3.13-as Dockerfile-ját vagy a lecke `azd` forráskódjának
üzembe helyezését; mindkettő a fejlesztői konténertől függetlenül választja ki a futtatókörnyezetet.

Böngészőből használt GitHub Codespaces esetén innen indítsd el az előtér alkalmazást:
a továbbított gazdagépnevet kifejezetten engedélyező paranccsal:
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

A konténer hozzáfér a gazdagép Docker-démonjához, így össze tudja állítani a 4. lecke lemezképeit. Csak
megbízható tárolókat nyiss meg benne, mert a Dockerhez való hozzáférés irányítást biztosít a gazdagép démonja felett.
A gazdagépen tárolt Azure-hitelesítő adatok nincsenek csatlakoztatva a konténerhez; annak újjáépítése
után jelentkezz be újra a konténerben. A meglévő `.env` fájlokat a konténer beállítása soha nem írja felül.

> **💰 Költségek és törlés.** A gyakorlati leckék valódi Azure-erőforrásokat hoznak létre: egy Microsoft Foundry-
> projektet, egy modelltelepítést, egy vektortárat, valamint (a 4–6. leckében) üzemeltetett ügynököket és eszközkészleteket.
> Ezek használatuk alatt költségekkel járhatnak. Amikor befejezel egy leckét vagy a teljes kurzust, töröld a
> már nem szükséges erőforrásokat. A legegyszerűbb megoldás, ha mindent egy külön erőforrás-
> csoportba teszel, majd a munka végeztével az egész csoportot törlöd:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Az egyes ügynököket, vektortárakat és eszközkészleteket külön-külön is törölheted a Foundry portálján.

> **Megjegyzés a modellekről.** Ez a kurzus minden modellt a **Microsoft Foundry**. szolgáltatáson keresztül tesz elérhetővé. Nem **használja a**
> következőt: *GitHub Models,*, amelyet 2026. július 30-án vezettek ki. **— A Microsoft Foundry a** hivatalos migrációs útvonal. Ha régebbi kódod a GitHub Modelst hívja meg, irányítsd át egy Foundry-
> modelltelepítésre.
> helyette.

Kezdd ezzel: [Az ügynöktípus kiválasztása](./lesson-1-agent-design/README.md#choosing-an-agent-type)
a Foundry promptügynökeinek és üzemeltetett ügynökeinek, a Microsoft Copilot keretrendszerének **(előzetes verzióját)** a Foundryban, valamint a Microsoft 365 Copilot-ügynököket hasonlítja össze. A kurzus a Developer Onboarding Agent
logikáját a kódodban tartja, miközben a Foundry gondoskodik az éles környezetbeli üzemeltetésről.
A kódbeli különbség megtekintéséhez futtasd a

elmentett promptügynököt és a felügyelt keretrendszer laborfeladatát [. Az alapértelmezett promptügynök bevezetési ellenőrzőlistát ad vissza. A keretrendszeres példa elmenti azt egy beszélgetési munkaterületre, majd a következő fordulóban visszaolvassa. Használd inkább a](./lesson-2-agent-development/saved-agents/README.md)4. leckét [ha azt szeretnéd, hogy a Foundry futtassa a saját Python-folyamatodat. Modell, eszköz vagy előzetes verziójú futtatókörnyezet kiválasztása előtt ellenőrizd a](./lesson-4-agentdeployment/README.md) Foundry rendelkezésre állási táblázatát [.](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 🗃️ Leckék

## Lecke

| **Leírás**         | **Ügynöktervezés**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Bevezetés a „Developer Onboarding” ügynök használati esetébe, valamint a hatékony ügynökök tervezésébe](./lesson-1-agent-design/README.md)       | Ügynökfejlesztés  |
| [A Microsoft Agent Framework használatával](./lesson-2-agent-development/README.md)  | MAF (segítségével hozz létre specializált ügynökökből álló csoportot, hogy segítsd az új fejlesztők beilleszkedését.)Ügynökök értékelése       |
| [A Microsoft Foundry segítségével megtudhatod, milyen jól teljesítenek az MI-ügynökeink, és hogyan javíthatod őket.](./lesson-3-agent-evals/README.md)  | Ügynökök üzembe helyezése |
| [A Microsoft Foundry üzemeltetett ügynökeivel és az OpenAI ChatKittel megtudhatod, hogyan helyezhetsz üzembe éles környezetben egy MI-ügynököt.](./lesson-4-agentdeployment/README.md)   | Éles környezetben üzemeltetett ügynökök       |
| [Juttass el egy üzemeltetett ügynököt a vállalati éles környezetbe: üzemeltetett ügynökök vagy képességgazdák, saját tárhely használata, memória és irányítás.](./lesson-5-hosted-agents-production/README.md)   | Microsoft Toolbox       |
| [Határozd meg az eszközöket egyszer, és kezeld őket központilag: hozz létre eszközkészletet, használd egy ügynökből egyetlen MCP-végponton keresztül, és verziózd biztonságosan az eszközöket.](./lesson-6-toolbox/README.md)   | Eszközök központi kezelése: hozz létre eszközkészletet, csatlakoztasd ügynökhöz egyetlen MCP-végponton keresztül, és verziózd biztonságosan az eszközöket.       |
| [Többügynökös rendszerek és A2A](./lesson-7-multi-agent-a2a/README.md)   | Ügynökök hálózati szolgáltatásként való összeállítása: tegyen közzé egy ügynököt a nyílt Agent-to-Agent (A2A) protokollon keresztül, és használjon partnerként egy távoli ügynököt.       |
| [Saját AKS-en üzemeltetett ügynökök (Előzetes verzió)](./lesson-8-hosted-agents-on-aks/README.md)   | Futtasson üzemeltetett ügynököt egy Ön által kezelt Kubernetes-fürtön: saját AKS, megosztott üzemeltetési modell, fürttelepítés előtti ellenőrzés és részletes telepítési útmutató.       |
| [Agent Optimizer (Előzetes verzió)](./lesson-9-agent-optimizer/README.md)   | Fejlesszen egy ügynököt értékelésvezérelt folyamattal: pontozzon egy alapállapotot, kérje fel az Agent Optimizer eszközt jelöltek javaslatára, majd tekintse át és alkalmazza a legjobbat.       |
| [Rutinok (Előzetes verzió)](./lesson-10-routines/README.md)   | Futtasson ügynököt ütemezés szerint vagy eseményre válaszul, tekintse meg a futási előzményeket, és törölje a rutinokat, hogy ne fogyasszanak több tokent.       |
| [Hangügynökök](./lesson-11-voice-agents/README.md)   | Adjon hangot egy ügynöknek: hozzon létre felügyelt hangügynököt, beszéljen vele Pythonból mikrofon nélkül, és ismerje meg az eseményfolyamot, a késleltetést és a biztonságot.       |
| [Éles környezet felügyelete](./lesson-12-production-monitoring/README.md)   | Üzemeltesse az ügynököt az élesítés után: küldjön nyomkövetéseket az Application Insightsba, kérdezze le őket KQL-lel, és értékelje az élő forgalmat folyamatos kiértékeléssel (előzetes verzió).       |
| [CI/ügynökök CD-je](./lesson-13-agent-cicd/README.md)   | Előzze meg az ügynökök visszaesését: futtasson értékeléseket és füstteszteket a GitHub Actionsben, majd léptessen elő egy tesztelt verziót éles környezetbe.       |
| [Memória és készségek (Előzetes verzió)](./lesson-14-memory-and-skills/README.md)   | Adjon az ügynöknek beszélgetéseken átívelő, hosszú távú memóriát, és csomagoljon újrafelhasználható, verziózott készségeket, amelyeket az ügynökökhöz rendelhet.       |


## A példák ellenőrzése

A [kurzusellenőrzési munkafolyamat](../../.github/workflows/smoke-test-hosted-agent.yml) pull requestek, pushok a következőkre `main`, valamint heti rendszerességgel fut. A heti futás a repón kívüli változásokat is észleli, többek között a függőségeket, az új azd- vagy Foundry-bővítményverziókat, valamint az áthelyezett dokumentációt. Ezeknek a feladatoknak hálózati hozzáférésre van szükségük a csomagok telepítéséhez, de **nincs szükség Azure-fiókra, modelltelepítésre, PAT-re vagy valódi `.env`**.

| Ellenőrzés | Helyi reprodukálás |
| --- | --- |
| A Python-példák működése és az SDK-kompatibilitás | Használjon **külön virtuális környezetet** a repó gyökérkönyvtárában (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, a futtatókörnyezetnek megfelelően), és `lesson-4-agentdeployment/chatkit-server` (3.12). Mindegyikben futtassa a következőt: `python -m pip install -r requirements.txt`, `python -m pip check`, majd ezt: `python -m unittest discover -v -s tests`. |
| Repót érintő követelmények | A gyökérszintű tesztcsomag része (`tests/test_repository_contracts.py`). Hibát jelez, ha egy azd-definíció hiányzó belépési pontra, Dockerfile-ra vagy projektmappára hivatkozik, nem dokumentált változót olvas be, vagy olyan tesztcsomaggal rendelkezik, amelyet a CI nem futtat. A forrásokban emellett elavult modelleket, régi klienseket, valamint éles azonosítókat és titkokat is keres. |
| ChatKit frontend | Innen: `lesson-4-agentdeployment/chatkit-server/frontend`, futtassa a következőt: `npm ci` és `npm run build` Node.js 22 használatával. |
| Telepítési csomagok | A CI lefordítja az opcionális registry Bicep-kódját, elkészíti a 4. lecke üzemeltetett és a 8. lecke AKS-ügynökének Docker-rendszerképeit a rögzített követelményeik alapján, és ellenőrzi a következőt: `/readiness` mindegyiken. A CI a következővel fut: `azd ai agent doctor --local-only` nem útválasztható tesztvégponttal minden `azure.yaml` a kurzusban szereplő (üzemeltetett, felügyelt tesztkörnyezet és [AKS-en üzemeltetett](./lesson-8-hosted-agents-on-aks/README.md) jelenleg). A pull requestek rögzített azd- és bővítményverziókat használnak (`.github/azd-extensions.txt`); a heti futás emellett a legújabb verziót is telepíti ezzel: `azd ext install microsoft.foundry`. Ügynököt nem telepít. |
| Munkafolyamat szintaxisa | A CI az actionlinttel ellenőrzi a kurzus munkafolyamatát, valamint a 13. lecke telepítési és értékelési sablonjait. Helyileg futtassa a következőt: `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentált azd-parancsok | `python .github/scripts/check_azd_docs.py` ellenőrzi a Markdown-példákat és a GitHub Actions `run:` blokkjait, és hibát jelez, ha egy `azd` parancs, alparancs vagy jelző nem található a telepített CLI-ben. Futtassa az itt felsorolt bővítmények telepítése után: `.github/azd-extensions.txt`; bejelentkezés nem szükséges. |
| Modell-életciklus | A heti futás során a következő: `python .github/scripts/check_model_lifecycle.py` összeveti a forrásokban megnevezett összes modellt a [Learn kivezetési ütemtervével](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). A kivezetés előtt 180 nappal figyelmeztet, 60 nappal előtte pedig hibát jelez. |
| Dokumentáció és szintaxis | A CI lefordítja a nyomon követett Python-fájlokat, és ellenőrzi a forrás Markdown-fájlok helyi útvonalait, horgonyait és nyilvános hivatkozásait. A generált fordításokat nem szerkeszti. |

**Mihez szükséges az Azure?:** a helyi ellenőrzések nem tudják megállapítani, hogy egy modell elérhető-e az Ön régiójában, egy identitás hozzáfér-e az adataihoz, illetve hasznos választ ad-e egy ügynök. Egy **meglévő** telepítés füstteszteléséhez futtassa a következőt: **Foundry kurzusellenőrzése → Munkafolyamat futtatása** ezen: `main`Válassza a következőt: `hosted`, `prompt`, vagy a következőt: `harness` , és adja meg a megfelelő ügynök nevét. A prompt/tesztkörnyezet-ellenőrzés megvizsgálja az elmentett futtatókörnyezetet, promptot küld az ügynök hatókörére korlátozott Responses-végpontján keresztül, megköveteli, hogy a válasz befejezett és nem üres szöveg legyen, majd törli a beszélgetést. Az üzemeltetett ellenőrzés a [4. lecke füstteszt-eseteit](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)használja. Egyik feladat sem telepít ügynököt.

Állítsa be a repó változóját: `FOUNDRY_PROJECT_ENDPOINT`, valamint a titkokat: `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` és `AZURE_SUBSCRIPTION_ID` a következőhöz: [OIDC-vel összevont GitHub-identitás](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) , amely rendelkezik **Foundry User** jogosultsággal a tesztprojekthez. A modell- és eszközhívások költségekkel járhatnak. A minőség értékeléséhez használja a következőt: [3. lecke](./lesson-3-agent-evals/README.md) ; a sikeres füstteszt nem jelent minőségi pontszámot.

## 🎒 További kurzusok

Csapatunk további kurzusokat is készít! Tekintse meg őket:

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
[![Copilot C#-hoz#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot-kaland](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Közreműködés

A projekt örömmel fogadja a közreműködéseket és javaslatokat. A legtöbb közreműködéshez el kell fogadnia egy
Közreműködői licencszerződést (CLA) amelyben kijelenti, hogy jogosult arra, és ténylegesen meg is teszi, hogy megadja nekünk
a közreműködése felhasználásának jogait. Részletekért látogasson el ide: <https://cla.opensource.microsoft.com>.

Pull request beküldésekor egy CLA-bot automatikusan megállapítja, hogy szükséges-e benyújtania
egy CLA-t, és ennek megfelelően jelöli meg a PR-t (például állapotellenőrzéssel vagy megjegyzéssel). Egyszerűen kövesse az
a bot által adott utasításokat. Ezt csak egyszer kell megtennie az összes olyan repó esetében, amely a CLA-nkat használja.

Ez a projekt elfogadta a [Microsoft nyílt forráskódú magatartási kódexét](https://opensource.microsoft.com/codeofconduct/).
További információért tekintse meg a [Magatartási kódex GYIK-jét](https://opensource.microsoft.com/codeofconduct/faq/) vagy
lépjen kapcsolatba velünk a következő címen: [opencode@microsoft.com](mailto:opencode@microsoft.com) ha további kérdése vagy megjegyzése van.

## Védjegyek

A projekt más projektek, termékek vagy szolgáltatások védjegyeit vagy emblémáit tartalmazhatja. A Microsoft
védjegyeinek vagy emblémáinak engedélyezett használatára a következők vonatkoznak, és be kell tartani
[a Microsoft védjegy- és arculati irányelveit](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
A Microsoft védjegyeinek vagy emblémáinak e projekt módosított változataiban való használata nem kelthet félreértést, és nem sugallhatja a Microsoft támogatását.
A harmadik felek védjegyeinek vagy emblémáinak használatára az adott harmadik felek irányelvei vonatkoznak.

## Segítség kérése

Ha elakad, vagy kérdése van MI-alkalmazások készítésével kapcsolatban, csatlakozzon:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Ha visszajelzése van a termékről, vagy hibába ütközik fejlesztés közben, látogasson el ide:

[![Microsoft Foundry fejlesztői fórum](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->