# Változásnapló

A **Mesterségesintelligencia-ügynökök építése a nulláról az éles használatig** minden jelentős változását itt dokumentáljuk.

A formátum alapja a [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ez a kurzus folyamatosan fejlődő tananyag, nem pedig verziózott szoftvercsomag, ezért a bejegyzéseket
a változtatások életbe lépésének dátuma szerint csoportosítjuk, nem szemantikus verziószám alapján.

## 2026. december 11.

- Frissítettük a nyilvános fejlesztői konténer alaplemezképét erre:
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, miközben megőriztük a kurzus
  Python 3.12-es futtatókörnyezetét és a főverzió explicit rögzítését.
- CI-lefedettséget adtunk hozzá, amely felépíti a teljes fejlesztői konténert, futtatja a beállítóparancsát,
  ellenőrzi a függőségeket, és nem root felhasználóként futtatja a gyökérkönyvtár tesztcsomagját: `vscode` felhasználóként.
  Egy offline szerződéses teszt megakadályozza, hogy a lemezkép frissítései észrevétlenül módosítsák a Python-verziót
  a kurzus CI-mátrixának frissítése nélkül.

## 2026. december 10.

- Hozzáadtuk a következő leckét: [8. lecke: Üzemeltetett ügynökök a saját AKS-fürtödön](./lesson-8-hosted-agents-on-aks/README.md)
  az **előzetes verziójú** saját AKS-fürt használatára szolgáló lehetőséghez. Bemutatja, hogy mikor érdemes ezt választani, a közös üzemeltetési
  modellt és az identitásokat, az előzetes verzió korlátait (– többek között azt, hogy nincs forráskód-telepítés, ezért
  konténerlemezkép szükséges)–, a hálózatkezelést és az engedélyeket, valamint egy telepítési, meghívási és monitorozási
  útmutatót. Tartalmaz egy konténeralapú mintát is, amely egy `azure.yaml` fájlt használ
  `agentHosting`és egy offline `aks_preflight.py` eszközt, amely ellenőrzi, hogy egy AKS-fürt megfelel-e a
  dokumentált követelményeknek. Új `aks-hosted-agents` készség és offline tesztek is járnak hozzá. A
  mintaügynököt és konténerlemezképét éles `gpt-5.1` telepítésen is futtattuk, AKS-en kívül.
  A fürt kiépítése, az AKS-re történő telepítés és a monitorozás a Microsoft Learn és a hivatalos
  minta útmutatásait követi, de nem futtattuk végig az elejétől a végéig, mert ehhez előzetes verzióra jogosult előfizetés és
  díjköteles Kata-csomópontok szükségesek.
- Hozzáadtunk egy [mentett promptot használó ügynököt és Microsoft Copilot-harness labort](./lesson-2-agent-development/saved-agents/README.md).
  A tanulók összehasonlíthatnak egy verziózott promptdefiníciót, egy előzetes verziójú, beszélgetésenkénti
  fájl-munkaterülettel rendelkező harnesst, valamint a meglévő üzemeltetett Python-futtatókörnyezetet. A harnessminta lehetővé teszi a fájlok olvasását/és írását
  anélkül, hogy engedélyezné a rendszerhéj-parancsokat, a webes lekéréseket vagy az alügynököket.
- A futtatható mintákat kompatibilis, rögzített SDK-összetevőkre frissítettük. Javítottuk a DevUI regisztrációját,
  a vektortár indexelését, az értékelési bemeneteket, az üzemeltetett telepítést, a ChatKit-beszélgetések visszajátszását,
  a hitelesített Toolbox-felderítést és az A2A-kérés/és -válasz kezelését.
- Bővítettük a [kurzus CI-folyamatát](./README.md#validate-the-samples) a bájtkód-fordításon és a módosított dokumentumok
  hivatkozásain túl futásidejű szerződéses tesztekkel, frontend-ellenőrzésekkel, a 4. lecke üzemeltetett ügynökét és a 8. lecke AKS-ügynökeit elindító konténerépítésekkel,
  az azd-definíciók ellenőrzésével és az összes karbantartott Markdown-fájl vizsgálatával.
  A lekéréses kérelmekhez és a heti futtatásokhoz nincs szükség Azure-hitelesítő adatokra. Egy külön, manuálisan indítható füstteszt
  meglévő üzemeltetett, alapértelmezett promptot használó vagy felügyelt harness-telepítést is megcélozhat. A GitHub Actions
  munkafolyamatait az actionlint ellenőrzi, beleértve a 13. lecke telepítési és értékelési sablonjait is.
  Az első GitHubon üzemeltetett futtatás két olyan hibát talált, amelyet a helyi futtatások nem jeleztek: a lychee 0.24 újracsomagolta
  az archívumát, ezért a hivatkozásellenőrző erre váltott: `lychee-action` 2.9.0, a konténerellenőrzések pedig
  mostantól minden kapcsolódási hibánál újrapróbálkoznak, mert Linuxon a Docker visszautasítja a közzétett porthoz intézett kapcsolatot
  mindaddig, amíg a konténeren belüli kiszolgáló el nem kezd figyelni.
- A Dependabotot a GitHub Actionsen túl kiterjesztettük a hét rögzített Python-függőségi listára, a ChatKit
  frontendjére és a konténeralaplemezképekre is. A frissítések heti lekéréses kérelmekbe csoportosulnak, hét
  napos várakozási idő után, így a kurzus érvényesítési munkafolyamata még az összeolvasztásuk előtt teszteli őket.
- Az ellenőrzött eszközláncot erre frissítettük: **azd 1.40.2** és erre a **Foundry agents extension 1.3.1**
  (helyett az előző verzióra. A lekéréses kérelmek ezeket a rögzített verziókat tesztelik. A heti futtatás emellett teszteli `1.0.0-beta.22`)korábban. A heti futtatás emellett teszteli
  a legújabb azd-t és `azd ext install microsoft.foundry`-t is, amely az oktatott telepítési mód
  így az új upstream-kiadások még azelőtt megjelennek ott, hogy elérnék a tanulókat. A
  `microsoft.foundry` csomag nem tartalmazza a Beta evaluations bővítményt
  (`azure.ai.evaluations`, amelyet a `azd ai eval`) vagy a Beta dataset bővítményt
  (`azure.ai.dataset`, amelyet a `azd ai dataset`)használ; az ezeket igénylő leckék külön telepítik őket.
  A tiszta telepítést végző futtatás megmutatta, hogy a 9. lecke takarítási parancsai nem mentek át
  a dokumentáció-ellenőrzésen, amíg nem rögzítettük ezt a bővítményt.
- Offline adattár-szerződéses teszteket adtunk hozzá (`tests/test_repository_contracts.py`). A CI
  ellenőrzését egy szándékosan hibás jegyzéken futtatva kiderült, hogy az `azd ai agent doctor --local-only` nem
  ellenőrzi, hogy létezik-e kódtelepítési belépési pont; ezért a tesztek minden azd-definíciónál ellenőrzik a projekt
  mappáját, a belépési pontot, a Dockerfile-t és a dokumentált változókat. Hibát jeleznek akkor is, ha egy tesztcsomag nincs
  bekötve a CI-be, továbbá átvizsgálják a forrásokat elavult modellek, régi kliensek, valamint éles azonosítók és titkok után kutatva.
  Minden szabályról igazoltuk, hogy előre beültetett szabálysértés esetén hibát jelez, anélkül, hogy kiírná az egyező értéket.
- Dokumentáció-ellenőrzést adtunk hozzá, `.github/scripts/check_azd_docs.py`, amely feloldja a `azd` parancsokat a
  Markdown-példákban és a GitHub Actions `run:` blokkokban a telepített CLI `--help`verziója alapján, és hibát jelez
  ismeretlen alparancs vagy kapcsoló esetén. A CI-ben a
  `.github/azd-extensions.txt`rögzített bővítményverziókkal fut, hetente pedig a legújabb kiadással, így az átnevezett kapcsolókra fény derül
  mielőtt egy tanuló találkozna velük. Az utolsó helyi futtatás egy tiszta azd-konfigurációban, amely csak a
  rögzített bővítményeket tartalmazta, 337 parancsot ellenőrzött (64 különböző) elavult parancs nélkül. Egy korábbi próbafuttatás során egy hat előre beültetett hibát tartalmazó
  dokumentumnál mind a hat hibát jelezte.
- Dokumentáltuk a modellek életciklusát, és heti ellenőrzést adtunk hozzá. A Microsoft Learn szerint a `gpt-5-codex` kivezetés dátuma
  2027. március 17., a `gpt-5.1` kivezetésé pedig 2027. július 13., ezért a gyökér README és a `AGENTS.md` mostantól ezt is jelzi, és
  elmagyarázza, hogyan lehet újabb modellre váltani. `.github/scripts/check_model_lifecycle.py` beolvassa a Learn
  kivezetési ütemtervét, megkeresi a forrásokban említett összes modellt, és 180 nappal a kivezetés előtt figyelmeztet,
  60 nappal előtte pedig hibát jelez. Heti ütemezés szerint fut, nem a lekéréses kérelmeknél. A kurzusban használt modellek
  nem változtak, és a megadott dátumok előtt továbbra is döntést kell hozni róluk.
- Az 1–7. leckét éles Microsoft Foundry-projekten futtattuk (`gpt-5.1`) és kijavítottuk az így talált problémákat.
  A 7. lecke kliense most már beolvassa az A2A Agent Cardot, mielőtt meghívja a kiszolgálót, és a kiszolgáló többé nem
  ismétli meg a végső választ. A 4. lecke üzemeltetett ügynökének első éles füsttesztje egy
  témán kívüli kérésre válaszolt, ezért szigorítottuk a hatókörre vonatkozó utasításokat, és most már a teljes füstteszt-készlet sikeresen lefut. Az egyik,
  személyes GitHub-jogkivonatot igénylő 2. leckebeli mintát nem futtattuk le, az 5. lecke saját
  tárhelyre és képességgazdára vonatkozó lépéseit pedig nem teszteltük éles környezetben.
- Hozzáadtuk a következőt: [9. lecke: Ügynökoptimalizáló](./lesson-9-agent-optimizer/README.md) (előzetes verzió), egy
  értékelésvezérelt optimalizálási és jelöltáttekintési ciklussal. Az éles nyertes javította a mért
  pontszámot, de túltanult a kis adathalmazon, ezért a lecke használat előtt elkülönített értékelést ír elő.
- Hozzáadtuk a következőt: [10. lecke: Rutinok](./lesson-10-routines/README.md) (előzetes verzió), ütemezett és
  esemény által aktivált ügynökfuttatásokkal, futási előzményekkel, életciklus-kezeléssel és takarítással. Az egyszeri és az ötpercenként futó
  cron-rutinokat éles környezetben kipróbáltuk; az esemény által aktivált útvonalak dokumentálva vannak, de ellenőrzésük még nem történt meg.
- Hozzáadtuk a következőt: [11. lecke: Hangügynökök](./lesson-11-voice-agents/README.md), amely bemutatja az általánosan elérhető, felügyelt hangútvonalat
  és a valós idejű, telefonos és kapcsolódó funkciók előzetes verziójának korlátait. A gépelt szöveges és WAV-klienseket
  éles környezetben kipróbáltuk; egy tiszta `azd deploy` és a mikrofonbemenet ellenőrzése még nem történt meg.
- Hozzáadtuk a következőt: [12. lecke: Éles környezetű monitorozás](./lesson-12-production-monitoring/README.md), amely bemutatja az
  Application Insights nyomkövetéseit, a KQL-t és a folyamatos értékelést. Az utolsó, szűrt futtatások, valamint a mennyiségi és
  hibalekérdezések éles környezetben is lefutottak, és egyszer számolják a kiszolgálóoldali ügynöknyomokat.
- Hozzáadtuk a következőt: [13. lecke: CI/CD ügynökökhöz](./lesson-13-agent-cicd/README.md)GitHub Actions-sablonokkal
  offline lekéréseskérelem-ellenőrzésekhez, előkészítő környezeti füsttesztekhez, értékelési kapukhoz, előléptetéshez és visszaállításhoz.
  A parancsokat egy eldobható projekten futtattuk újra; sem GitHubon üzemeltetett futtatás, sem
  `azd pipeline config` nem történt.
- Hozzáadtuk a következőt: [14. lecke: Memória és készségek](./lesson-14-memory-and-skills/README.md) (előzetes verzió), bemutatva a
  beszélgetések közötti memóriát, a felhasználók elkülönítését, a memória törlését és a verziózott, újrafelhasználható készségeket. Az
  SDK-munkafolyamatokat éles környezetben kipróbáltuk; a `azd ai skill` CLI-műveletek ellenőrzése még nem történt meg.

## 2026. december 2.

### Hozzáadtuk
- **Az ügynöktípus kiválasztása** címet az 1. leckéhez: Foundry promptot használó, hangalapú promptot használó és üzemeltetett ügynökök;
  közvetlen Responses API-hívások; Microsoft 365 Copilot deklaratív és egyéni motorú ügynökök; valamint
  a Microsoft Copilot harness mint futtatókörnyezet-választás, nem pedig újabb ügynöktípus.
- Rövid kapcsolódó részek kerültek a 4–7. leckékbe, amelyek bemutatják, miért használ üzemeltetett
  ügynököt a Developer Onboarding Agent, hogyan működnek a segédeszköztárak több ügynöktípussal, és miben különböznek a beépített alügynökök a hálózaton keresztül kapcsolódó A2A-partnerektől.
- Egy éles környezetre vonatkozó összehasonlítás, egy futtatókörnyezet-irányítási ellenőrzőlista-elemmel és forgatókönyv-besorolási gyakorlattal
  került az 5. leckébe, továbbá minden leckébe aktuális forráshivatkozások.

### Módosítottuk
- A frissítést a Microsoft dokumentációja alapján ellenőriztük: **2026. december 2.**. A Microsoft
  Copilot harness a Foundryban továbbra is **(előzetes verziójú)**, – csak létrehozáskor választható, és nincs hozzá
  saját modell támogatása, ezért éles környezetben nem ajánlott.
- Megkülönböztettük a Copilot Studio frissítési **(előzetes verzióját)**, – amely egy új harnessügynököt hoz létre egy
  standard ügynökből – a Foundryban elérhető, csak létrehozáskor választható futtatókörnyezet-beállítástól.
- Javítottuk az elavult útmutatást: **Azure AI User → Foundry User**, díjmentes/mindig bekapcsolt nyomkövetés →
  kifejezetten beállítandó telemetria, amely költségekkel járhat; folyamatban lévő migráció → a már
  migrált minta; valamint a Code Interpreterre vonatkozó állítások → a mellékelt, kizárólag modellalapú kódolási minta.
- Elkülönítettük a privát hálózatkezelést az alap/standard tárolási lehetőségtől: a saját virtuális hálózat
  mindkettőt támogatja. Megőriztük az üzemeltetett ügynök és a képességgazda közötti különbségtételt.
- A korábbi Toolbox SDK-részleteket történeti vagy szemléltető anyagként jelöltük meg, és az aktuális kezelési
  útmutatásra mutató hivatkozást adtunk hozzá a kódminták és a rögzített függőségek módosítása nélkül. Pontosítottuk, hogy a migrációs útmutató
  a júliusi SDK-aláírásokat rögzíti, nem az aktuális függőségverziókat.
- A gyökér README jövőbeli üzemeltetési lehetőségekre vonatkozó helyőrzőjét az ügynöktípusok áttekintésére cseréltük, és
  a GitHub Models kivezetésére vonatkozó útmutatást múlt időbe tettük.
- Javítottuk az áthelyezett ChatKit- és A2A-erőforrásokra mutató hivatkozásokat, a programozható végpont helyett a Learn MCP-dokumentációjára hivatkoztunk,
  és eltávolítottunk egy nem létező megvalósításiterv-bejegyzést a 4. leckéből.

### Elavulttá vált / Eltávolítottuk
- **a Foundry deklaratív munkafolyamatait; (előzetes verzió) 2026. december 1-jén kivezetve.** Használj kódalapú
  vezénylést a Microsoft Agent Frameworkkel, üzemeltetett ügynökben. Ez nem jelenti az Agent
  Framework-munkafolyamatok kivezetését. Lásd a [szolgáltatás migrációs útmutatóját](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` továbbra is a 2026. júliusi SDK-ra vonatkozó hivatkozás, nem a szolgáltatás változásairól szóló útmutató.

## 2026. július 13.

### Hozzáadtuk
- **A nyilvános megosztásra szánt adattár higiéniáját** — megerősítettük a `.gitignore` rendszert egy külön
  Python- / jegyzetfüzetekre / titkokra / és operációsrendszer-specifikus beállításokra vonatkozó résszel (környezeti fájlvariánsokkal, miközben minden `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)követett fájl változatlan maradt. Hozzáadtuk ezt a `*.env.example`
  fájlt, egy `CHANGELOG.md`közreműködői `AGENTS.md` ügynök-útmutatót és a kurzuskészség/fájljait
  is.

### Módosítottuk
- Előkészítettük az adattárat a nyilvános megosztásra: eltávolítottuk a személyes és éles környezetre jellemző azonosítókat
  (– például fiók-, projekt-, erőforráscsoport- és identitásneveket –) a közzétett dokumentumokból, és áthelyeztük a belső
  modernizációs/hiányelemzési jelentést az adattáron kívülre (; a tanulóknak szánt összefoglalója ebben a
  változásnaplóban található).

## [2026 Foundry modernisation]

A kurzus teljes műszaki, terminológiai és tantervi frissítése, amely összehangolja azt a
**Microsoft Foundry 2026-os** platformmal. Lásd `MIGRATION-GUIDE.md` a kódszintű migráció részleteit.

### Hozzáadtuk
- **az 5. leckét – Éles környezetű, üzemeltetett ügynökök** (`lesson-5-hosted-agents-production/`): Üzemeltetett ügynökök és képességgazdák
  , saját Cosmos DB használata / tároláshoz / és AI Searchhez, memória és beszélgetésszálak megőrzése,
  üzemeltetett MCP-jóváhagyási munkafolyamatok és irányítási ellenőrzőlista.
- **a 6. leckét – Microsoft Toolbox** (`lesson-6-toolbox/`): az eszközök egyszeri definiálása és központi irányítása
  , valamint egy futtatható használati minta (`toolbox_agent.py`) amely egy eszköztáron keresztül érhető el
  egyetlen MCP-végponttal.
- **a 7. leckét – Többügynökös rendszerek és A2A** (`lesson-7-multi-agent-a2a/`): ügynök közzététele a nyílt
  Agent-to-Agent (A2A) protokollon keresztül (`a2a_server.py`) és távoli ügynök használata partnerként
  (`a2a_client.py`). Éles környezetben, a teljes folyamaton végig ellenőrizve.
- **Feladatokat ajánló ügynök** (`lesson-2-agent-development/task-recommendation-agent.py`):
  megvalósítja az 1. lecke 2. forgatókönyvét, a GitHub távoli MCP-kiszolgálóját eszközként használva.
- **Vektortár-beállító szkript** (`setup_vector_store.py`): létrehozza és feltölti a vektortárat
  amelytől az alkalmazottkereső ügynök függ (korábban említett, de hiányzó).
- **CI-füstteszt + statikus ellenőrzés** (`.github/workflows/smoke-test-hosted-agent.yml`): egy `static` feladat fut
  `py_compile` és a markdown-link-check minden PR/push esetén; egy `smoke` feladat futtatja az AI Smoke Test
  műveletet egy telepített, hosztolt ügynökön (OIDC-vel, `workflow_dispatch`).
- **Előfeltételek és beállítási útmutató** hozzáadva minden leckéhez és a gyökérkönyvtár README-fájljához
  (Python 3.12+, `az login`, modellre vonatkozó útmutató, költségek és takarítás).
- **Új kiemelt dokumentum**: `MIGRATION-GUIDE.md`.

### Módosítások
- **Márkaváltás**: *Azure AI Foundry* → **Microsoft Foundry** a teljes tananyagban.
- **SDK-migráció** a Microsoft Agent Framework aktuális API-felületére — a példák mostantól a
  `agent-framework` `1.2.0` használatával `FoundryChatClient` és a **Responses API**, felváltva a
  korábbi `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mintákat.
- **Rögzített függőségek**: `requirements.txt` mostantól rögzíti a verzióját a `agent-framework`, `agent-framework-foundry`
  és a kapcsolódó csomagokét a verzió nélküli előzetes kiadások telepítése helyett, így a példák reprodukálhatók.
- **Környezeti változók** összehangolva a `deploy.py`, `agent.yaml`, `main.py` és a
  `.env.example` fájlokban.
- A README architektúraábráit és az ügynökök/forgatókönyv-katalógusát átírtuk, hogy megfeleljen a kiadott kódnak.

### Javítva
- Kijavítottuk a gyökér-README-ben a 4. leckére mutató hibás hivatkozást (`lesson-4-agentdeployment`).
- Elkészítettük a korábban üres 3. lecke README-fájlját (kiértékelés + megfigyelhetőség).
- Lecseréltük az elavult `asyncio.get_event_loop().run_until_complete` mintát a
  tanulási ajánló ügynökben.

### Elavult / Eltávolítva
- Eltávolítottuk a már kivezetett **GPT-4o / GPT-4.1** modelleket. A csevegési és kiértékelési példák mostantól ezt használják:
  **gpt-5.1**; a kódolási példák ezt használják: **gpt-5-codex**.
- Dokumentáltuk, hogy a **GitHub Models** kivezetés alatt áll (2026. július 30-án); a tananyag minden modellt kiszolgál
  a Microsoft Foundryn keresztül, és nem függ a GitHub Modelstől.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->