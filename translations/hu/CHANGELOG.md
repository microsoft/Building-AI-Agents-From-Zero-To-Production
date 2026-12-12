# Változásnapló

Az összes jelentős változás a&#40;z&#41; **MI&#45;ügynökök építése a nulláról az éles használatig** itt van dokumentálva&#46;

A formátum alapja a [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ez a kurzus folyamatosan fejlődő tananyag, nem pedig verziózott szoftvercsomag, ezért a bejegyzéseket
a változtatások megjelenésének dátuma szerint csoportosítjuk, nem szemantikus verziószám alapján&#46;

## 2026&#46; december 10&#46;

- Hozzáadva [8&#46; lecke&#58; Saját AKS&#45;fürtön üzemeltetett ügynökök](./lesson-8-hosted-agents-on-aks/README.md)
  a&#40;z&#41; **előzetes verziójú** saját AKS&#45;fürt használatára vonatkozó lehetőséghez&#46; Bemutatja, mikor érdemes ezt választani, a megosztott működési
  modellt és az identitásokat, az előzetes verzió korlátait (köztük azt, hogy forráskód telepítése nem lehetséges, ezért
  konténerképre van szükség), továbbá a hálózatkezelést és az engedélyeket, valamint a telepítés, a meghívás és a megfigyelés
  folyamatát&#46; Tartalmaz egy konténeralapú mintául szolgáló ügynököt, amely egy `azure.yaml` fájlt használ
  `agentHosting`, továbbá egy offline `aks_preflight.py` eszközt, amely ellenőrzi, hogy egy AKS&#45;fürt megfelel&#45;e a
  dokumentált követelményeknek&#46; Új `aks-hosted-agents` képesség és offline tesztek is készültek&#46; A
  mintául szolgáló ügynököt és a hozzá tartozó konténerképet egy AKS&#45;en kívüli, éles `gpt-5.1` telepítésen futtattuk&#46;
  A fürt kiépítése, az AKS&#45;re történő telepítés és a megfigyelés a Microsoft Learn és a hivatalos
  minta útmutatását követi, de nem futtattuk végig a teljes folyamatot, mert ehhez előzetes verziót engedélyező előfizetésre és
  díjköteles Kata&#45;csomópontokra van szükség&#46;
- Hozzáadva egy [mentett promptot használó ügynököt és egy Microsoft Copilot&#45;harness laborfeladatot](./lesson-2-agent-development/saved-agents/README.md).
  A tanulók összehasonlíthatják a verziózott promptdefiníciót, a beszélgetésenkénti
  fájl&#45;munkaterülettel rendelkező előzetes verziójú harness&#45;mintát, valamint a meglévő, üzemeltetett Python&#45;futtatókörnyezetet&#46; A harness&#45;minta lehetővé teszi a fájlok olvasását és/írását
  anélkül, hogy engedélyezné a shellparancsokat, a webes adatlekérést vagy az alügynököket&#46;
- A futtatható mintákat kompatibilis, rögzített verziójú SDK&#45;összetevőkre frissítettük&#46; Javítottuk a DevUI regisztrációját,
  a vektortár indexelését, az értékelési bemeneteket, az üzemeltetett telepítést, a ChatKit&#45;beszélgetések visszajátszását, a
  hitelesített Toolbox&#45;felderítést és az A2A&#45;kérések/és &#45;válaszok kezelését&#46;
- Kibővítettük [a kurzus CI&#45;folyamatát](./README.md#validate-the-samples) a bájtkód&#45;fordítási és a módosított dokumentumokra mutató hivatkozások ellenőrzésétől
  futtatókörnyezeti szerződéses tesztekkel, frontend&#45;ellenőrzésekkel, valamint a 4&#46; és a 8&#46; lecke üzemeltetett ügynökeit elindító
  konténer&#45;összeállításokkal, az azd&#45;definíciók ellenőrzésével és az összes karbantartott Markdown&#45;fájl ellenőrzésével&#46;
  A lekéréses kérelmekhez és a heti futtatásokhoz nincs szükség Azure&#45;hitelesítő adatokra&#46; Külön, manuálisan indítható füstteszt
  célozhat meglévő, üzemeltetett, alapértelmezett promptot használó vagy felügyelt harness&#45;telepítést&#46; A GitHub Actions
  munkafolyamatait az actionlint ellenőrzi, beleértve a 13&#46; lecke telepítési és értékelési sablonjait is&#46;
  Az első GitHub által üzemeltetett futtatás két olyan hibát talált, amelyet a helyi futtatások nem jeleztek&#58; a lychee 0&#46;24 újracsomagolta
  az archívumát, ezért a hivatkozás&#45;ellenőrzőt erre állítottuk át&#58; `lychee-action` 2&#46;9&#46;0; a konténerek állapotellenőrzései pedig
  mostantól minden kapcsolódási hibánál újrapróbálkoznak, mert a Linuxon futó Docker visszautasítja a közzétett portra irányuló kapcsolatot,
  amíg a konténeren belüli kiszolgáló el nem indul&#46;
- A Dependabotot a GitHub Actionsen túl kiterjesztettük a hét rögzített Python&#45;függőségi készletre, a ChatKit
  frontendjére és a konténeralapképekre&#46; A frissítések heti lekéréses kérelmekbe kerülnek, hétnapos
  várakozási idő után, így a kurzus ellenőrzési munkafolyamata a beolvasztásuk előtt teszteli őket&#46;
- Az ellenőrzött eszközkészlet verzióját erre frissítettük&#58; **azd 1.40.2** és erre a **Foundry agents extension 1.3.1**
  (korábban rögzített verziók helyett `1.0.0-beta.22`)&#46; A lekéréses kérelmek ezeket a rögzített verziókat tesztelik&#46; A heti futtatás emellett a
  legújabb azd&#45;t és a `azd ext install microsoft.foundry`verziót is teszteli, vagyis azt a telepítési módot, amelyet a leckék
  tanítanak, így egy új kiadás még azelőtt megjelenik itt, hogy eljutna a tanulókhoz&#46; A
  `microsoft.foundry` csomag nem tartalmazza a Beta evaluations bővítményt
  (`azure.ai.evaluations`, amelyet a&#40;z&#41; `azd ai eval`) használ, illetve a Beta dataset bővítményt
  (`azure.ai.dataset`, amelyet a&#40;z&#41; `azd ai dataset`)használ; az ezeket igénylő leckék külön telepítik őket&#46;
  A tiszta telepítéses futtatás során kiderült, hogy a 9&#46; lecke takarítási parancsai addig nem mentek át a
  dokumentáció&#45;ellenőrzésen, amíg ezt a bővítményt nem rögzítettük&#46;
- Hozzáadtunk offline szerződéses teszteket a tárházhoz (`tests/test_repository_contracts.py`)&#46; A CI
  ellenőrzésének szándékosan hibás jegyzékfájllal történő futtatása megmutatta, hogy az `azd ai agent doctor --local-only` nem
  ellenőrzi, létezik&#45;e kódtelepítési belépési pont, ezért a tesztek ellenőrzik minden azd&#45;definíció projektmappáját,
  belépési pontját, Dockerfile&#45;fájlját és dokumentált változóit&#46; Akkor is hibát jeleznek, ha egy tesztcsomag nincs
  bekötve a CI&#45;be, és a forrásokban elavult modelleket, régi klienseket, illetve éles azonosítókat vagy titkokat keresnek&#46;
  Minden szabályról igazoltuk, hogy egy előre beültetett szabálysértés esetén hibát jelez, anélkül hogy kiírná az egyező értéket&#46;
- Hozzáadtunk egy dokumentáció&#45;ellenőrzést, `.github/scripts/check_azd_docs.py`, amely feloldja a `azd` parancsokat a
  Markdown&#45;példákban és a GitHub Actions `run:` blokkokban, az éppen telepített CLI `--help`alapján, és hibát jelez
  ismeretlen alparancs vagy jelző esetén&#46; A CI&#45;ben a&#40;z&#41;
  `.github/azd-extensions.txt`rögzített bővítményverziókkal fut, hetente pedig a legújabb kiadással, így az átnevezett jelzők felismerhetők
  még azelőtt, hogy a tanuló használni próbálná őket&#46; Az utolsó helyi futtatás egy tiszta azd&#45;konfigurációban, amely csak a
  rögzített bővítményeket tartalmazta, 337 parancsot (és 64 különböző) parancsot ellenőrzött elavult parancsok nélkül&#46; Egy korábbi próbafuttatás során egy olyan
  dokumentum mind a hat előre beültetett hibáját jelezte&#46;
- Dokumentáltuk a modellek életciklusát, és heti ellenőrzést adtunk hozzá&#46; A Microsoft Learn szerint a&#40;z&#41; `gpt-5-codex` modell 2027&#46; március 17&#45;én kerül kivezetésre, a&#40;z&#41;
  pedig 2027&#46; július 13&#45;án, ezért a gyökérszintű README és a `gpt-5.1` fájl most már ezt jelzi, és `AGENTS.md` elmagyarázza, hogyan lehet újabb modellre váltani&#46;
  beolvassa a Learn `.github/scripts/check_model_lifecycle.py` kivezetési ütemtervét, megkeresi a forrásokban megnevezett összes modellt, és 180 nappal a kivezetés előtt figyelmeztet,
  60 nappal előtte pedig hibát jelez&#46; Heti ütemezés szerint fut, nem a lekéréses kérelmek ellenőrzésekor&#46; A kurzus modelljei
  nem változtak, és a megadott időpontok előtt továbbra is döntést kell hozni róluk&#46;
  Az 1–7&#46; leckét egy éles Microsoft Foundry&#45;projekten futtattuk
- és kijavítottuk a feltárt hibákat&#46; (`gpt-5.1`) A 7&#46; lecke kliense most az A2A Agent Card alapján hívja meg a kiszolgálót, a kiszolgáló pedig többé nem
  ismétli meg a végső választ&#46; A 4&#46; lecke üzemeltetett ügynökének első éles füsttesztje egy témán kívüli
  kérésre válaszolt, ezért szigorítottuk a hatókörre vonatkozó utasításokat, és most már a teljes füstteszt&#45;készlet sikeresen lefut&#46; Egy olyan
  2&#46; leckebeli mintát, amelyhez személyes GitHub&#45;token kell, nem futtattunk le, és az 5&#46; lecke saját
  tárhelyre és képességgazdagépre vonatkozó lépéseit sem teszteltük éles környezetben&#46;
  Hozzáadva
- a 9&#46; lecke&#58; Agent Optimizer [előzetes verzióval](./lesson-9-agent-optimizer/README.md) (, valamint egy)értékelésvezérelt optimalizálási és jelölt&#45;áttekintési ciklussal&#46; Az éles környezetben győztes megoldás javította a mért
  pontszámot, de túlilleszkedett a kis adatkészletre, ezért a lecke használat előtt elkülönített értékelést ír elő&#46;
  Hozzáadva
- a 10&#46; lecke&#58; Rutinok [előzetes verzióval](./lesson-10-routines/README.md) (, ütemezett és)esemény által aktivált ügynökfuttatásokkal, futtatási előzményekkel, életciklus&#45;kezeléssel és takarítással&#46; Az egyszeri és az ötpercenkénti
  cron&#45;rutinokat éles környezetben teszteltük; az esemény által aktivált útvonalak dokumentáltak, de ellenőrizetlenek maradtak&#46;
  Hozzáadva
- a 11&#46; lecke&#58; Hangügynökök [, amely a GA felügyelt hang](./lesson-11-voice-agents/README.md)útvonalát, valamint a valós idejű funkciók, a telefonálás és a kapcsolódó szolgáltatások előzetes verziós korlátait mutatja be&#46; A begépelt szöveget és a WAV&#45;fájlokat használó
  klienseket éles környezetben teszteltük; a tiszta
  és a mikrofonbemenet továbbra is ellenőrizetlen&#46; `azd deploy` Hozzáadva
- a 12&#46; lecke&#58; Éles környezeti megfigyelés [, amely az](./lesson-12-production-monitoring/README.md)Application Insights&#45;nyomkövetéseket, a KQL&#45;t és a folyamatos értékelést mutatja be&#46; Az utolsó szűrt futtatásokat, a mennyiségi és
  a hibákra vonatkozó lekérdezéseket újra lefuttattuk éles környezetben; ezek egyszer számolják a kiszolgálóoldali ügynöknyomokat&#46;
  Hozzáadva
- a 13&#46; lecke&#58; CI [ügynököknek szánt CD&#45;folyamattal/, valamint GitHub Actions&#45;sablonokkal](./lesson-13-agent-cicd/README.md)az offline lekéréses kérelmek ellenőrzéséhez, az átmeneti környezetben végzett füsttesztekhez, az értékelési kapukhoz, az előléptetéshez és a visszaállításhoz&#46;
  A parancsokat egy eldobható projekten játszottuk vissza; sem GitHub által üzemeltetett futtatást, sem
  futtatást nem végeztünk&#46;
  `azd pipeline config` Hozzáadva
- a 14&#46; lecke&#58; Memória és képességek [előzetes verzióval](./lesson-14-memory-and-skills/README.md) (, amely a)beszélgetések közötti memóriát, a felhasználók elkülönítését, a memória törlését és a verziózott, újrafelhasználható képességeket mutatja be&#46; Az
  SDK&#45;munkafolyamatokat éles környezetben teszteltük; a&#40;z&#41;
  CLI&#45;műveletek ellenőrizetlenek maradtak&#46; `azd ai skill` 2026&#46; december 2&#46;

## Hozzáadva

### az ügynöktípus kiválasztását
- **az 1&#46; leckéhez&#58; Foundry promptot használó, hangalapú promptot használó és üzemeltetett ügynökök;** közvetlen Responses API&#45;hívások; Microsoft 365 Copilot deklaratív és egyéni motort használó ügynökök; valamint
  a Microsoft Copilot harness mint futtatókörnyezeti választás, nem pedig egy újabb ügynöktípus&#46;
  Rövid kapcsolódó magyarázatok a 4–7&#46; leckében arról, hogy a Developer Onboarding Agent miért üzemeltetett
- ügynököt használ, hogyan működnek a szerszámosládák több ügynöktípuson átívelően, és miben különböznek a beépített alügynökök a hálózaton keresztül kapcsolódó A2A&#45;társügynököktől&#46;
  Éles környezeti összehasonlítás, a futtatókörnyezet irányítására vonatkozó ellenőrzőlista&#45;elem és forgatókönyv&#45;osztályozási gyakorlat
- az 5&#46; leckében, továbbá minden leckében aktuális forráshivatkozások&#46;
  Módosítva

### A frissítés ellenőrzése a Microsoft dokumentációja alapján
- 2026&#46; december 2&#45;án **A Microsoft**. Copilot harness a Foundryban továbbra is
  előzetes verziójú **(, a kiválasztás csak létrehozáskor lehetséges, nincs)**, saját modell használatára vonatkozó támogatás, és éles környezetben sem ajánlott&#46;
  Megkülönböztettük a Copilot Studio frissítési
- előzetes verzióját **(, amely új harness&#45;ügynököt hoz létre egy)**, standard ügynökből, a Foundry kizárólag létrehozáskor elérhető futtatókörnyezeti választásától&#46;
  Javítottuk az elavult útmutatást&#58;
- Azure AI User → Foundry User **az ingyenes**, állandó nyomkövetés helyett →/kifejezetten konfigurált, esetlegesen díjköteles telemetria; az áttelepítés alatt álló minta helyett → a már
  áttelepített minta; a Code Interpreterre vonatkozó állítások helyett → a közzétett, kizárólag modellt használó kódolási minta&#46;
  A privát hálózatkezelést különválasztottuk az alap
- standard tárolási lehetőségtől&#58; a saját virtuális hálózat használata/mindkettőt támogatja&#46; Megőriztük az üzemeltetett ügynök és a Capability Host közötti különbségtételt&#46;
  A Toolbox SDK korábbi részleteit történeti vagy szemléltető jellegűként jelöltük meg, és hozzájuk fűztük az aktuális felügyeleti
- útmutatót, a kódminták és a rögzített függőségek módosítása nélkül&#46; Tisztáztuk, hogy az áttelepítési útmutató
  a júliusi SDK&#45;aláírásokat rögzíti, nem az aktuális függőségverziókat&#46;
  A gyökérszintű README jövőbeli üzemeltetési lehetőségekre vonatkozó helyőrzőjét az ügynöktípusok áttekintésére cseréltük, és
- a GitHub Models kivezetésére vonatkozó útmutatást múlt időbe tettük&#46;
  Javítottuk az áthelyezett ChatKit&#45; és A2A&#45;erőforrásokra mutató hivatkozásokat, a programozható végpont helyett a Learn MCP&#45;dokumentációjára hivatkoztunk,
- és eltávolítottunk egy nem létező megvalósítási tervet a 4&#46; leckéből&#46;
  Elavult

### Eltávolítva / a Foundry deklaratív munkafolyamatai
- **előzetes verziója (2026&#46; december 1&#45;jén kivezetésre került&#46;) Használjon kódalapú.** vezénylést a Microsoft Agent Frameworkkel, üzemeltetett ügynökben&#46; Ez nem jelenti az Agent
  Framework munkafolyamatainak kivezetését&#46; Lásd a
  szolgáltatás áttelepítésére vonatkozó útmutatót [továbbra is a 2026&#46; júliusi SDK&#45;ra vonatkozó hivatkozás, nem pedig a szolgáltatás változásairól szóló útmutató&#46;](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 2026&#46; július 13&#46;

## Hozzáadva

### a tárház nyilvános megosztásra való előkészítését
- **— megerősítettük a&#40;z&#41;** dedikált `.gitignore` Python&#45;
  jegyzetfüzetekre / titkokra / és operációs rendszerekre vonatkozó részt / a környezetifájl&#45;változatokkal együtt, (, miközben az összes `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)verziókövetés alatt maradt&#46; Hozzáadtuk ezt a `*.env.example`
  fájlt, egy `CHANGELOG.md`közreműködői `AGENTS.md` ügynökökről szóló útmutatót, valamint a kurzus képességeinek/fájljait&#46;
  Módosítva

### Előkészítettük a tárházat a nyilvános megosztásra&#58; eltávolítottuk a személyes és éles környezeti azonosítókat
- — a fiók&#45;, projekt&#45;, erőforráscsoport&#45; és identitásneveket —
  (a közzétett dokumentációból, és áthelyeztük a belső) modernizációs
  hiányelemzési jelentést a tárházon kívülre/&#46; A tanulóknak szánt összefoglalója ebben a (változásnaplóban található&#46;
  Teljes körű műszaki, terminológiai és tantervi frissítés, amely a kurzust a).

## [2026 Foundry modernisation]

Microsoft Foundry 2026&#45;os
**platformhoz igazítja&#46; A kód szintű áttelepítés részleteit lásd itt&#58;** Hozzáadva `MIGRATION-GUIDE.md` 5&#46; lecke – Éles környezetben üzemeltetett ügynökök

### &#58; üzemeltetett ügynökök és Capability Hostok
- **, saját Cosmos DB használata** (`lesson-5-hosted-agents-production/`)Storage
  AI Search, memória&#45; és beszélgetésszál&#45;megőrzés, / üzemeltetett MCP&#45;jóváhagyási munkafolyamatok és irányítási ellenőrzőlista&#46; / 6&#46; lecke – Microsoft Toolbox
  &#58; eszközök egyszeri meghatározása és központi felügyelete,
- **valamint egy futtatható példa a használatukra,** (`lesson-6-toolbox/`)amely egyetlen MCP&#45;végponton keresztül éri el a szerszámosládát&#46;
  7&#46; lecke – Többügynökös rendszerek és A2A (`toolbox_agent.py`) &#58; ügynök közzététele a nyílt
  Agent&#45;to&#45;Agent
- **A2A** (`lesson-7-multi-agent-a2a/`)protokollon keresztül,
  és egy távoli ügynök társként való használata (&#46; Éles környezetben, elejétől a végéig ellenőrizve&#46;) Feladat&#45;ajánló ügynök (`a2a_server.py`) az 1&#46; lecke 2&#46; forgatókönyvét valósítja meg, eszközként használva a GitHub távoli MCP&#45;kiszolgálóját&#46;
  (`a2a_client.py`)Vektortárat beállító parancsfájl
- **&#58; létrehozza és feltölti a vektortárat** (`lesson-2-agent-development/task-recommendation-agent.py`):
  , amelyre az alkalmazottakat kereső ügynök támaszkodik
- **korábban hivatkozott rá, de hiányzott&#46;** (`setup_vector_store.py`)Karbantartási feladatok&#58;
  az útmutató hiányzó elemeinek pótlása&#46; (Korábban említett, de hiányzó).
- **CI-füstteszt + statikus ellenőrzés** (`.github/workflows/smoke-test-hosted-agent.yml`): egy `static` CI-feladat fut
  `py_compile` és markdown-link-check minden PR-en/push esetén; egy `smoke` CI-feladat futtatja az AI Smoke Testet
  műveletet egy telepített, hosztolt ügynökön (OIDC-vel, `workflow_dispatch`).
- **Előfeltételek és útmutató a beállításhoz** minden leckéhez és a gyökér README-hez hozzáadva
  (Python 3.12+, `az login`, modellútmutatóval, költségekkel és takarítással).
- **Új kiemelt dokumentum**: `MIGRATION-GUIDE.md`.

### Változások
- **Márkanévváltás**: *Azure AI Foundry* → **Microsoft Foundry** a kurzus egészében.
- **SDK-migráció** az aktuális Microsoft Agent Framework felületre — a minták mostantól ezt használják
  `agent-framework` `1.2.0` a `FoundryChatClient` és a **Responses API**, amely felváltja a
  korábbi `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mintákat.
- **Rögzített függőségek**: `requirements.txt` mostantól rögzíti `agent-framework`, `agent-framework-foundry`
  és a kapcsolódó csomagokat használja a rögzítetlen előzetes kiadások telepítése helyett, így a minták reprodukálhatók.
- **Környezeti változók** összehangolva a `deploy.py`, `agent.yaml`, `main.py` és a
  `.env.example` fájlokban.
- A README architektúradiagramjai és az ügynök/forgatókönyv-katalógusa átírva, hogy megfeleljen a kiadott kódnak.

### Javítva
- Javítottuk a gyökér README-ben a 4. leckére mutató hibás hivatkozást (`lesson-4-agentdeployment`).
- Megírtuk a korábban üres 3. lecke README-fájlját (értékelések + megfigyelhetőség).
- A már elavult `asyncio.get_event_loop().run_until_complete` mintát lecseréltük a
  tanulási javaslatokat adó ügynökben.

### Elavult / Eltávolítva
- Teljesen eltávolítottuk a már kivezetett **GPT-4o / GPT-4.1** modellek használatát. A csevegési és értékelési minták mostantól ezt használják:
  **gpt-5.1**; a kódolási minták pedig ezt használják: **gpt-5-codex**.
- Dokumentáltuk, hogy a **GitHub Models** kivezetése folyamatban van (2026. július 30-án); a kurzus minden modellt kiszolgál
  a Microsoft Foundryn keresztül, és nem függ a GitHub Modelstől.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->