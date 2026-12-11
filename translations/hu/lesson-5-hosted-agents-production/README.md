# 5. lecke: Éles környezetben futó hosztolt ügynökök — tárhely, memória és irányítás

A(z) [4. lecke](../lesson-4-agentdeployment/README.md) részben telepítetted a Fejlesztői bevezetési
ügynököt **Microsoft Foundry hosztolt ügynökként** , és ChatKit-felületet helyeztél elé. Ez a
lecke arra a kérdésre adott választ, hogy *"hogyan tegyek közzé egy ügynököt?"*. Ez a lecke a következő kérdésekre ad választ
nagyvállalati környezetben: **Hol tárolják az ügynököm adatait? Ki rendelkezik felettük? Hogyan felelhetek meg a megfelelőségi,
hálózati és irányítási követelményeknek?**

A lecke legfontosabb gondolata a különbség a **hosztolt ügynök** és a
**Capability Host** között — két könnyen összetéveszthető fogalomról van szó, amelyek teljesen eltérő
problémákat oldanak meg.

## Tanulási célok

A lecke végére képes leszel a következőkre:

- Elmagyarázni, mit nyújt egy **hosztolt ügynök** számodra (a Microsoft által felügyelt végrehajtási környezet) és mit **nem**.
- Kiválasztani, hogy ki feleljen a vezérlésért: egy promptalapú ügynök, a Microsoft Copilot **(előzetes verziójú)** Foundry-beli
  keretrendszere vagy a hosztolt ügynök kódja.
- Elmagyarázni, hogy mi az a **Capability Host** és pontosan mikor van rá szükség.
- Választani a következők között: **alapvető ügynökbeállítás** (Microsoft által felügyelt tárhellyel) és **standard ügynökbeállítás**
  (saját Azure-erőforrásokkal).
- Megérteni, hogyan marad meg a **beszélgetési előzmény, a fájlfeltöltések és a vektortárak** , és hogyan
  irányíthatók át a saját Azure Cosmos DB-, Azure Storage- és Azure AI Search-erőforrásaidba.
- Irányítási szabályozók alkalmazása: adatszuverenitás, privát hálózatkezelés és **a hosztolt MCP-eszközök jóváhagyása**.

---

## Előfeltételek

1. Elvégezted a [4. leckét](../lesson-4-agentdeployment/README.md) — telepítettél egy hosztolt ügynököt.
2. Egy **Microsoft Foundry** projekt, valamint egy Azure-fiók, amelyben van jogosultság erőforrások létrehozására
   (Cosmos DB-, Storage- és Azure AI Search-erőforrásokhoz) és szerepkörök hozzárendelésére az előfizetésben/és az erőforráscsoportban.
3. **Azure CLI** hitelesítve: `az login` (és `az account set --subscription <id>` ha több
   előfizetésed is van).
4. Ha követed az opcionális kiépítési eljárást, szükséged lesz **Azure CLI-re és Bicep-re** valamint kvótára a
   kiválasztott modellhez, termékváltozathoz és régióhoz. Ehhez a leckéhez nem kell Python-csomagot telepíteni.

> Ez a lecke főként fogalmi kérdésekkel és a vezérlősíkkal foglalkozik. Végigolvashatod anélkül, hogy bármit is
> kiépítenél, majd elvégezheted a gyakorlati feladatokat, amikor készen állsz egy
> standard beállítás konfigurálására.

---

## 1. Hosztolt ügynökök: mit kezel helyetted a Foundry

A(z) **hosztolt ügynök** olyan ügynök, amelynek *végrehajtási környezetét* teljes egészében a Microsoft felügyeli
a Foundry Agent Service-ben. Hosztolt ügynök telepítésekor (ahogyan a 4. leckében tetted), a Foundry a következőket biztosítja:

- **Számítási kapacitás** — az ügynökkódot és -eszközöket futtató környezet.
- **A számítási kapacitás méretezése** — a Foundry kezeli a tesztkörnyezetek lefoglalását; a 4. lecke `azure.yaml` kérései
  minden tesztkörnyezethez CPU-t és memóriát igényelnek.
- **Identitás** — felügyelt identitás az ügynöknek, így titkos kódok nélkül hitelesíthető az Azure-ban.
- **Megfigyelhetőség** — nyomkövetés és telemetria (lásd a 3. lecke megfigyelhetőségről szóló részét).
- **Munkamenet-kezelés** — a platform kezeli a hosztolt munkameneteket. A hívóknak továbbra is meg kell adniuk
  a beszélgetést, láncba kell fűzniük a válaszokat, vagy el kell küldeniük a következő fordulóhoz szükséges előzményeket.

> **Fontos tudnivaló:** Nincs **szükség** Capability Host konfigurálására pusztán ahhoz, hogy *futtass* egy hosztolt
> ügynököt. A hosztolt ügynök azonnal működik a Microsoft által felügyelt infrastruktúrán.

> **Tárhelyszolgáltatási lehetőség (előzetes verzió).** Alapértelmezés szerint a Foundry a számítási kapacitást is üzemelteti. Ha a
> szervezetednek saját Kubernetes-környezetében kell futtatnia az ügynökök számítási feladatait, a Foundry ugyanazt a konténeres ügynököt egy általad birtokolt
> AKS-fürtön is üzemeltetheti **Ez a fürt üzemeltetését rád hárítja**. és a funkciók köre is eltérő. Lásd:
> 8. lecke [106](../lesson-8-hosted-agents-on-aks/README.md).

### Telepített hosztolt ügynök működtetése

A **inicializált telepítési könyvtárból** a 4. leckében vizsgáld meg a verziót és annak meghívható
végpontját. `show` jelzi, hogy a verzió aktív-e; `endpoint show` pedig azt mutatja meg, hogyan érhetik el az ügyfelek.
Egyik parancs sem küld modellkérést.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Az alábbiakban használd a `agent_session_id` által visszaadott értéket `create` a `SESSION_ID` parancsnál (Bash)környezetben. Ez a munkamenet
VM-szinten elkülönített tesztkörnyezet, **nem** átirat. Általában az első meghívás létrehoz egyet;
hozz létre egyet explicit módon, ha az első kérés előtt fájlt kell előkészítened.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` felszabadítja a futó számítási kapacitást, és megőrzi egy szokásos munkamenet fájljait; a `delete` véglegesen
eltávolítja a munkamenetet és annak fájljait. Egyik sem helyettesíti a Responses-beszélgetés törlését.
A Foundry méretezése **munkamenetenként történik,**, nem replikánként: a 4. leckében megadott CPU- és RAM-kapacitás díjköteles
minden aktív tesztkörnyezet esetén, az üresjárati időt is beleértve, amíg fel nem függesztik. Ellenőrizd a [hosztolt ügynökök regionális
elérhetőségét és árait](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
mielőtt telepítési régiót választasz. Ehhez a gyakorlathoz nincs szükség előzetes verziójú kapcsolókra.
Az ügynök időzítő vagy esemény alapján történő automatikus meghívásához lásd: [10. lecke: rutinok](../lesson-10-routines/README.md) (előzetes verzió).
A lekéréses kérelmek értékelési kapuihoz, a füsttesztekhez, a fokozatos telepítéshez és az előléptetéshez lásd:
[13. lecke: CI/és CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

---

## 2. Hosztolt ügynök, promptalapú ügynök vagy Copilot-keretrendszer?

Az [1. leckében](../lesson-1-agent-design/README.md#choosing-an-agent-type)az ügynöktípus kiválasztása megelőzte a telepítési részletek megadását. Egy
hosztolt ügynök **azt határozza meg,** hol fut az ügynököd *, de*, a típus és a futtatókörnyezet kiválasztása azt is meghatározza,
ki felel a vezérlésért **A Foundry általi üzemeltetés**. nem jelenti azt, hogy a Foundry határozza meg a vezérlési folyamatot.
Választási lehetőség a Foundryban

| Ki felel a vezérlésért? | Mit tartasz karban? | Mikor válaszd? | Promptalapú ügynök |
|---|---|---|---|
| **A Foundry hangolja össze a konfigurált modellt és a támogatott eszközöket** | Verziózott definíció: modell, utasítások és eszközök | A feladatot lefedi a konfiguráció | Promptalapú ügynök Microsoft Copilot-keretrendszerrel |
| **előzetes verzió (A Microsoft működteti a felügyelt ciklust, az eszközöket, a képességeket, a tesztkörnyezetet és a beépített alügynök-delegálást)** | A promptalapú ügynök definícióját, valamint az ellenőrzött eszközöket és képességeket | Többlépéses eszköz-, képesség-, fájl- vagy parancsműveletekre van szükséged a futtatókörnyezet üzemeltetése nélkül | Hosztolt ügynök |
| **Te felelsz a keretrendszerért és az alkalmazás vezérlési folyamatáért; a Foundry az üzemeltetést kezeli** | A kódot, a tárolót, a függőségeket, a köztes rétegeket és a helyreállítási viselkedést | Egyéni állapotra, elágaztatásra, emberi jóváhagyásokra, átadásokra vagy több ügynök vezérlésére van szükséged | A keretrendszer egy |

futtatókörnyezet-választás promptalapú ügynökhöz, **nem egy másik ügynöktípus. A promptalapú ügynököket**, a keretrendszerrel vagy anélkül is a Responses API-n keresztül hívják meg. Válassz hosztolt ügynököt, ha
a felügyelt ciklus konfigurálása helyett a keretrendszert, a függőségeket vagy a folyamatmodellt kell módosítanod. A hosztolt ügynökök hosszú ideig futó feladatainak hibatűrése
2026. október 28-án vált általánosan elérhetővé
az alkalmazásodnak továbbra is szüksége van ellenőrzőpontokra és a duplikált műveletek elleni védelemre.
**Ez nem aktiválódik pusztán attól, hogy megőrzöl egy beszélgetést.**; Fontos tudnivaló
A Foundry Microsoft Copilot-keretrendszere

> **előzetes verziójú:** Csak **(ügynök létrehozásakor válaszd; meglévő ügynök átállítása nem támogatott. Saját modell használata)**. nem támogatott, és a Microsoft nem ajánlja ezt az előzetes verziójú futtatókörnyezetet éles számítási feladatokhoz.
> Az adatokról szóló döntést kezeld külön.
> A Capability Hostek továbbra is meghatározzák, hogy hol találhatók az Agent Service által támogatott

adatok, függetlenül a választott ügynöktípustól; nem ők választják ki a vezérlési motort. **A keretrendszer beszélgetési munkaterülete nem helyettesíti a tartós kimenettárolást, és egy** Capability Host nem kapcsoló az összes tesztkörnyezeti fájl vagy külső eszköz adatainak átirányítására.
Ellenőrizd minden csatlakoztatott szolgáltatás tárhelyét és jóváhagyási határait.
A Copilot Studio a Microsoft Copilot-keretrendszert is kínálja a standard keretrendszer mellett.
A természetes nyelvű szerkesztés
előzetes verziójú

képességeinek, hookjainak, natív Code Interpreterének és memóriájának
előzetes verziójú **(funkcióihoz külön támogatás és használatalapú Copilot Credits-számlázás tartozik.)**, A Studio frissítési
**(előzetes verziójú)** funkciója egy új keretrendszeres ügynököt hoz létre a standard ügynökből, nem pedig
helyben állítja át a meglévő ügynököt. **(Ne vidd át a Foundry előzetes verziójára vonatkozó korlátozásait vagy számlázási feltételezéseit egy másik platformra.)** 3. Hosztolt ügynökök és Capability Hostek
A hosztolt ügynökök és a Capability Hostek különböző problémákat oldanak meg
A hosztolt ügynökök

---

## a Microsoft által felügyelt végrehajtási környezetet biztosítják, beleértve a számítási kapacitást, a méretezést,

**az identitást, a megfigyelhetőséget és a munkamenet-kezelést. Nincs.**

**szükség** Capability Hostekre pusztán egy hosztolt
ügynök futtatásához. **Capability Hostekre** csak akkor van szükség, ha azt szeretnéd, hogy az Agent Service
az ügyfél tulajdonában lévő

**erőforrásokat** használja **a Microsoft által felügyelt tárhely helyett. Ha megfelel az alapértelmezett
Microsoft által felügyelt tárhely, vektorkeresés és beszélgetésmegőrzés,** nincs szükség
Capability Host **konfigurálására
Ha a szervezeted előírja az.**

adatszuverenitást, a megfelelőségi szabályozók érvényesítését vagy az adatok saját **Azure Cosmos DB-, Azure Storage-fiók- és Azure AI Search-erőforrásaidban történő tárolását,
akkor**, a Capability Hostek konfigurálásával csatlakoztathatod az Agent Service-t ezekhez az erőforrásokhoz.
A hálózatkezelésről külön dönts: az alap és a standard beállítás is támogatja a privát hálózatkezelést,
a
hálózati követelményeknek [megfelelően](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Röviden:

> A **hosztolt ügynök** arról szól, *hol fut az ügynököd*. A **Capability Host** pedig arról, *hogy hol találhatók az
> ügynököd adatai*.

| Szempont | Hosztolt ügynök | Capability Host |
|---------|--------------|-----------------|
| Számítási kapacitás, / méretezés, / identitás | ✅ Biztosított | — |
| Megfigyelhetőség, / nyomkövetés | ✅ Biztosított | — |
| Beszélgetés- és szálmunkamenet-kezelés | ✅ Biztosított | Átirányítja *a tárolás helyét* |
| Hol tárolják a beszélgetési előzményeket? | Alapértelmezés szerint a Microsoft kezeli | A saját Azure Cosmos DB-d |
| Hol tárolják a feltöltött fájlokat? | Alapértelmezés szerint a Microsoft kezeli | A saját Azure Storage-fiókod |
| Hol tárolják a vektorbeágyazásokat? | Alapértelmezés szerint a Microsoft kezeli | A saját Azure AI Search-erőforrásod |
| Szükséges egy ügynök futtatásához? | Csak ha a hosztoltügynök-típust választod | ❌ Nem — opcionális |
| Szükséges az adatszuverenitáshoz / Saját tárhely használata? | ❌ Önmagában nem elegendő | ✅ Igen |

---

## 4. Alap és standard ügynökbeállítás

A Foundry ezt a két adatkonfigurációt a következőként írja le: **alap** és **standard** ügynökbeállítás.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Mikor maradj az alapbeállításnál (Capability Host nélkül)

- Fejlesztés, prototípuskészítés és tesztelés.
- Belső eszközök, ahol a Microsoft által felügyelt tárhely megfelel az adatkezelési szabályzatodnak.
- A lehető leggyorsabban szeretnél működő ügynököt létrehozni, a lehető legkevesebb infrastruktúrával.

### Mikor van szükség standard beállításra (Capability Hostek)

- **Adatszuverenitás** — az Agent Service által támogatott adatoknak az Azure-előfizetésed/régiójában kell maradniuk.
- **Biztonsági szabályozás** — saját tárfiókokat, adatbázisokat és keresési szolgáltatásokat kell használnod.
- **Megfelelőség** — szabályozási vagy szervezeti előírások határozzák meg, hol tárolhatók az adatok.

A privát hálózatkezelés önmagában nem teszi szükségessé a standard beállítást. Az alap és a standard beállítás is támogatja a
saját virtuális hálózatok használatát; a standard beállítás emellett az erőforrásaidban helyezi el az Agent Service által támogatott adatokat.

> **A Microsoft ajánlása:** használj *külön* Foundry-fiókokat/és projekteket a standard, illetve az
> alapbeállításhoz. A meglévő ügynökdefiníciók, fájlok, beszélgetések és vektortárak **nem
> kerülnek át** a tárhely megváltoztatásakor. Ne a 4. leckében létrehozott, működő projekteden kísérletezz.

---

## 5. A Capability Hostek működése

A **Capability Host** olyan alerőforrás, amelyet két hatókörben konfigurálsz: **két szinten**: a Foundry- **fiókban**
és a Foundry- **projektben**. Megadja az Agent Service-nek, hol tárolja és dolgozza fel az ügynök adatait:
a beszélgetési előzményeket, a fájlfeltöltéseket és a vektortárakat.

Két szabály különösen fontos:

1. **A fiókszint megelőzi a projektszintet.** Nem hozhatsz létre projektszintű Capability Hostet, ha még nincs
   fiókszintű Capability Host.
2. **A konfiguráció nem öröklődik.** Az **a projektszintű** Capability Host az, amelyből az Agent Service
   ténylegesen kiolvassa, hogy mely tárhelyet, beszélgetési/és/vektorerőforrásokat használja. A fiókszintű
   kapcsolatokat *nem* használja fel automatikusan a projekt — a projektszintű Capability Hostnek
   kifejezetten hivatkoznia kell rájuk.

### A standard beállításhoz szükséges kapcsolatok

A Capability Hostek olyan **kapcsolatokra** (hivatkoznak, amelyeket a Foundry-fiókodban vagy/projektedben) hoztál létre, és amelyek a
saját Azure-erőforrásaidra mutatnak:

| Capability Host tulajdonsága | Tárolja | A saját Azure-erőforrásod |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Ügynökdefiníciók és beszélgetési előzmények | Azure Cosmos DB |
| `storageConnections` | Fájlfeltöltések / blobtároló | Azure Storage-fiók |
| `vectorStoreConnections` | Visszakereséshez használt vektorbeágyazások/keresés | Azure AI Search |
| `aiServicesConnections` *(opcionális)* | Saját modelltelepítések | Azure OpenAI |

Minden kapcsolatnál meg kell adni a szolgáltatás `authType`, `category`, `target` (végpontjának **URL-címét,**, nem pedig az
erőforrás-azonosítót), és ki kell tölteni `metadata.ResourceId` (a teljes Azure-erőforrás-azonosítót) , különben az Agent Service
futásidőben nem tudja feloldani az erőforrást.

### A Capability Hostek konfigurálása (a vezérlősíkon)

Új tesztkörnyezethez használd a Microsoft [standard beállításhoz készült Bicep-sablonját](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Kiépíti vagy csatlakoztatja a társzolgáltatásokat, konfigurálja a kapcsolatokat és a szerepkör-hozzárendeléseket,
és a szükséges sorrendben létrehozza a Capability Hosteket. A telepítés előtt olvasd el a sablon paramétereit, **és**
válaszd ki a támogatott `gpt-5.1` modellverziót és kapacitást a régiódhoz, ne fogadj el alapértelmezett modellt, valamint ellenőrizd az opcionális telemetria-erőforrásokat. Ezek költségekkel járhatnak
akkor is, ha senki sem hívja meg az ügynököt. Használd a
privát hálózatot beállító [sablont](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
a nyilvános hálózatot használó sablon helyett, ha erre van szükség.

A következő **Azure Resource Manager** kérés csupán a két képességgazda-erőforrást szemlélteti
erőforrásokat hoz létre; ezek **nem** hozzák létre a mögöttes szolgáltatásokat, engedélyeket vagy kapcsolatokat. Először
hozd létre a **fiók** képességgazdáját, és várd meg a sikeres üzembe helyezést:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Ezután hozd létre a **projekt** képességgazdáját, amely a kapcsolataidra hivatkozik:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Ne feledd a korlátozásokat:**
> - **Hatókörönként egy képességgazda.** Egy második azonos hatókörű példány hibát ad `409 Conflict`.
> - **Nincs frissítés.** A konfiguráció módosításához törölnöd kell, majd újra létre kell hoznod **törölni és újra létrehozni** a képességgazdát.
> - **A törlés visszafordíthatatlan.** A képességgazda törlésével az ügynökök elveszítik a hozzáférést azokhoz a fájlokhoz,
>   beszélgetésekhez és vektortárakhoz, amelyekre hivatkozott.

### Ellenőrizd, hogy működik-e

A konfigurálás után futtass egy tesztbeszélgetést, és ellenőrizd, hogy:

- a beszélgetések megjelennek az **Azure Cosmos DB-adatbázisodban**.
- a feltöltött fájlok megjelennek az **Azure Storage-fiókodban**.
- a vektoradatok megjelennek az **Azure AI Search-indexedben**.

---

## 6. Memória és kontextus kezelése

„Munkamenet-kezelés” (a Hosted Agent egyik funkciója) és a „hol tárolódnak a szálak” (egy Capability Host
kérdésével) együttesen biztosítják az ügynök **memóriáját**:

- Egy Foundry- **beszélgetés** rendezett csevegési elemeket tartalmaz. Másik lehetőségként a Responses API-val
  láncba fűzhetők a hívások a következőn keresztül: `previous_response_id`, ahogy a 4. lecke füsttesztjeiben is. Ez nem
  ugyanaz, mint tetszőleges folyamatállapot tárolása vagy az összes korábbi csevegés megjegyzése.
- Az **alapbeállításnál**, a szál/beszélgetési állapota a Microsoft által kezelt tárhelyen található.
- A **standard beállításnál**, ugyanez az állapot ide kerül: **az Azure Cosmos DB-adatbázisodba** a következőn keresztül:
  `threadStorageConnections` — így tartós, lekérdezhető, az adatok feletti ellenőrzést biztosító beszélgetési előzményt kapsz.

A 4. lecke **ChatKit-szála** külön rekord a háttérrendszer SQLite-adatbázisában. A
legutóbbi elemek a következő kéréskor újra lejátszódnak. A Capability Host **nem** helyezi át ezt az
adatbázist, nyomkövetési adatokat, MCP-forgalmat vagy külső eszközök adatait a Cosmos DB-be. Az adatmegőrzési, hozzáférési és törlési szabályzatok kialakításakor külön számolj ezekkel a másolatokkal.
Az adatmegőrzési, hozzáférési és törlési szabályzatok kialakításakor külön számolj ezekkel a másolatokkal.

**Hosszú távú memória (előzetes verzió).** Egy beszélgetés egy csevegésre emlékszik. Ha a felhasználó adataira
különböző beszélgetéseken át is emlékezni szeretnél, használj Foundry-memóriatárat; erről a
[14. leckében](../lesson-14-memory-and-skills/README.md).

---

## 7. Irányítási és biztonsági ellenőrzőlista

Ezt az ellenőrzőlistát használd, amikor egy üzemeltetett ügynököt prototípusból éles környezetbe helyezel:

- [ ] **Dokumentáld az ügynök típusát és a futtatókörnyezet kiválasztását;** ne használj éles környezetben olyan előzetes verziójú futtatókörnyezeteket, mint a
      Microsoft Copilot harness **(előzetes verzió)** a Foundryban.
- [ ] **Döntsd el, hogy alap vagy standard beállítást használsz** a 4. szakasz kérdései alapján — dokumentáld a döntést.
- [ ] **Adatszuverenitás:** ha szükséges, konfiguráld úgy a Capability Hostokat, hogy a beszélgetési előzmények
      (a Cosmos DB-ben)a fájlok a (Storage-ban)a vektorok pedig az (AI Searchben) az előfizetéseden belül/maradjanak.
- [ ] **Privát hálózatkezelés:** válassz az alap vagy standard beállításhoz támogatott, saját virtuális hálózatot használó konfigurációt,
      és vizsgáld meg a kimenő függőségeket ahelyett, hogy feltételeznéd, minden eszközforgalom a hálózatodon
      belül marad.
- [ ] **RBAC:** a legkisebb jogosultság elvét alkalmazd. Képességgazdák létrehozásához szükséges a **Contributor** szerepkör a
      Foundry-fiókon; az Azure-erőforrásaidhoz való hozzáférés kiosztásához pedig szükséges a **User Access Administrator**
      vagy az **Owner**.
- [ ] **Üzemeltetett MCP-eszközök irányítása:** vizsgálj felül minden MCP-kiszolgálót, amelyet az ügynököd meghívhat, és állíts be egy
      **jóváhagyási módot** (lásd a 8. szakaszt). Soha ne tegyél elérhetővé felül nem vizsgált külső eszközt éles ügynök számára.
- [ ] **Megfigyelhetőség:** ellenőrizd, hogy a nyomkövetés/és a telemetria be van kapcsolva (a 3. leckében) az eszközhívások auditálásához.
- [ ] **Költség:** A saját erőforrások ((Cosmos DB, AI Search, Storage)) számlázása az *előfizetésedet* terheli —
      méretezd és figyeld őket. Az alapbeállítás a tárhelyet a felügyelt szolgáltatásba foglalja.

---

## 8. Üzemeltetett MCP-eszközök és jóváhagyási munkafolyamatok

A 4. leckében szereplő Developer Onboarding Agent már használ egy **Hosted MCP-eszközt** — a
[Microsoft Learn MCP-kiszolgálót](https://learn.microsoft.com/en-us/training/support/mcp) — amelyet ezzel adtunk hozzá:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

A **Model Context Protocol ((MCP))** egy nyílt szabvány, amely lehetővé teszi az ügynök számára, hogy egységes felületen fedezzen fel és hívjon meg
külső eszközöket. **A Hosted MCP-eszközök** lehetővé teszik a Foundry számára, hogy az ügynök nevében meghívjon egy MCP-kiszolgálót. Éles környezetben két irányítási eszköz fontos:
Éles környezetben két irányítási eszköz fontos:

- **`approval_mode`** — ez szabályozza, hogy az emberi/hívónak jóvá kell-e hagynia minden eszközhívást.
  - `never_require` megbízható, csak olvasási jogosultságú kiszolgálókhoz, például a Microsoft Learnhez kényelmes.
  - Az olyan kiszolgálóknál, amelyek képesek **írni** vagy érzékeny rendszereket elérni, követelj meg jóváhagyást, hogy a hívást
    végrehajtás előtt felülvizsgálják. Ez a te **jóváhagyási munkafolyamatod**.
- **Kiszolgáló-engedélyezőlista** — csak olyan MCP-kiszolgálókhoz csatlakozz, amelyeket felülvizsgáltál és megbízhatónak találsz. Az MCP
  URL-címét kezeld ugyanúgy, mint bármely más éles környezeti függőséget.

> **Tervezési feladat:** papíron módosítsd a szabályzatot erre: `always_require`. Hol jelenítenéd meg
> az eszköz nevét és argumentumait, hogyan hitelesítenéd a felülvizsgálót, és hogyan küldenéd vissza a jóváhagyását vagy elutasítását
> az ügynöknek? A 4. lecke szövegalapú ChatKit-adaptere **nem** valósítja meg ezt a oda-vissza kommunikációt;
> a jelző egyszerű átállítása nem hoz létre megerősítési felületet.

---

## Amit ellenőriztünk

Ellenőrzés dátuma: 2026. december 10.; az alábbi verziókkal: `azd` 1.40.2 és `azure.ai.agents` 1.3.1 egy eldobható
Microsoft Foundry-projektben, a 4. lecke ügynökével.

- **Élő teszt:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` és `delete --force`.
- **Élő teszt az SDK-n keresztül, nem a CLI-vel:** munkamenet létrehozásával, listázásával és megjelenítésével. A tesztgép bejelentkezési késleltetése miatt az ezeknek megfelelő
  tesztrendszer `azd ai agent sessions create`, `list` és `show` hívások időnként sikertelenek voltak, ezért
  a pontos parancsok az [Üzemeltetett ügynök telepítése](#operate-a-deployed-hosted-agent) esetében nem
  voltak élőben ellenőrizve erre a három alparancsra (de szerepelnek a CLI súgójában).
- **Nem teszteltük:** a standard beállítást Capability Hostokkal (a 3–5. szakaszban), a saját tárhely használatát és az
  irányítási ellenőrzőlistát. Ezeket a szakaszokat tervezési útmutatásként kezeld, és futtatás előtt ellenőrizd az egyes parancsokat a hivatkozott
  Learn-oldalon a saját környezetedben.

---

## Gyakorlati feladatok

1. **Eset besorolása.** Mindegyik esetnél döntsd el, hogy *alap* vagy *standard* beállítást választanál, és indokold meg:
   (a) hackathondemó, (b) személyes adatokat kezelő egészségügyi bevezető asszisztens, (c) belső
   GYIK-bot, (d) olyan banki ügynök, amelynek minden adatot a régión belül kell tartania.
2. **A tárhely feltérképezése.** A 4. lecke ügynöke esetében sorold fel, mely képességgazda-tulajdonság tárolná
   az ügynök (a) csevegési előzményeit, (b) a feltöltött munkavállalói fájlokat, (c) a vektorbeágyazásokat.
3. **Jóváhagyási munkafolyamat tervezése.** Adj az ügynökhöz egy feltételezett „Jira-jegy létrehozása” MCP-eszközt.
   Mit `approval_mode` használnál, és miért?
4. **Költségbeli kompromisszum.** Írj két-három mondatot arról, milyen költségvonzata van annak, ha nagy forgalmú ügynöknél az alap
   beállításról standard beállításra váltasz.
5. **Eset besorolása: promptügynök, promptügynök + Copilot harness vagy üzemeltetett ügynök.**
   Válassz az alábbiakhoz: (a) támogatott keresőeszközöket használó GYIK, (b) olyan, kizárólag előzetes verzióban elérhető kísérlet, amely készségek és shellparancsok segítségével kutat
   fájlokban, illetve (c) éles környezetben futó bevezetési munkafolyamat egyedi
   köztes réteggel, jóváhagyásokkal és szakterületi átadásokkal. Magyarázd el, ki felel a vezénylésért, és miért nem éles környezetbe való választás a
   Microsoft Copilot harness **(előzetes verziója)** a Foundryban.

---

## Erőforrások

- [Standard beállításhoz használható Bicep-sablon és előfeltételek](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hostok — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard ügynökbeállítás (beépített vállalati felkészültség)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Saját erőforrások használata](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Az ügynökkörnyezet beállítása (alap és standard beállítás)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privát hálózatkezelés beállítása a Foundry Agent Service-hez](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Kapcsolat hozzáadása a projekthez](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-kiszolgáló](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és az üzemeltetett ügynökök rugalmassága](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A Microsoft 365 Copilot deklaratív és egyedi motorú ügynökeinek összehasonlítása](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrálása a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Hosszú ideig futó üzemeltetett ügynökök rugalmassága](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [A Foundry Agent Service hálózatkezelési lehetőségei](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Üzemeltetett ügynök saját AKS-fürtön (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — lásd: [8. lecke](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness-ek a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Frissítés a Microsoft Copilot harnessre a Copilot Studióban (előzetes verzió)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Takarítás:** Ha külön laborkörnyezetet hoztál létre, tekintsd át az erőforrásait, és a labor befejezése után töröld a labor
erőforráscsoportját. Ha csak az ügynököt törlöd, a saját
keresési, adatbázis-, tárhely- és felügyeleti erőforrásai továbbra is számlázódnak. A megosztott erőforrásokat ne töröld.

**Előző:** [4. lecke — Ügynök üzembe helyezése](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Következő:** [6. lecke — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->