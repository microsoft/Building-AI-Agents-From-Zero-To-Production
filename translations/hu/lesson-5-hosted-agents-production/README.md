# 5. lecke: Éles üzemű, hosztolt ügynökök — tárolás, memória és irányítás

A [4. leckében](../lesson-4-agentdeployment/README.md) üzembe helyezted a fejlesztői beléptetést segítő
ügynököt **Microsoft Foundry Hosted Agentként** , és ChatKit-kezelőfelületet kapcsoltál hozzá. Az a
lecke arra adott választ, hogy *"hogyan helyezzek üzembe egy ügynököt?"*. Ez a lecke az ezután felmerülő kérdésekre ad választ
egy vállalati környezetben: **Hol tárolódnak az ügynököm adatai? Ki felügyeli őket? Hogyan felelhetek meg a megfelelőségi,
hálózati és irányítási követelményeknek?**

A lecke legfontosabb gondolata a különbség a következő két fogalom között: **hosztolt ügynök** és
**Capability Host** — két könnyen összetéveszthető fogalom, amelyek teljesen különböző
problémákat oldanak meg.

## Tanulási célok

A lecke végére képes leszel a következőkre:

- Elmagyarázni, mit biztosít egy **hosztolt ügynök** számodra (a Microsoft által felügyelt végrehajtást) és mit nem **biztosít**.
- Kiválasztani, hogy ki feleljen az összehangolásért: egy promptügynök, a Microsoft Copilot-kezelő **(előzetes verziója)** a
  Foundryban, vagy a hosztolt ügynököd kódja.
- Elmagyarázni, hogy mi a **Capability Host** és pontosan mikor van rá szükséged.
- Választani az alábbiak között: **alapszintű ügynökbeállítás** (a Microsoft által felügyelt tárolással) és **standard ügynökbeállítás**
  (saját Azure-erőforrásokkal).
- Megérteni, hogyan történik a **beszélgetési előzmények, fájlfeltöltések és vektortárak** megőrzése, és hogyan
  irányíthatod át ezeket a saját Azure Cosmos DB-, Azure Storage- és Azure AI Search-erőforrásaidba.
- Irányítási szabályozások alkalmazása: adatszuverenitás, privát hálózatkezelés és **hosztolt MCP-eszközök jóváhagyása**.

---

## Előfeltételek

1. Elvégezted a [4. leckét](../lesson-4-agentdeployment/README.md) — üzembe helyeztél egy hosztolt ügynököt.
2. Egy **Microsoft Foundry-projekt** és egy Azure-fiók, amelyben jogosultságod van erőforrások létrehozására
   (Cosmos DB, Storage, Azure AI Search) és szerepkörök hozzárendelésére az előfizetésben/és az erőforráscsoportban.
3. **Azure CLI** hitelesítve: `az login` (és `az account set --subscription <id>` ha több
   előfizetésed van).
4. Ha követed az opcionális erőforrás-kiépítési eljárást, **Azure CLI-re és Bicepre** van szükséged, valamint kvótára a
   kiválasztott modellhez, termékváltozathoz és régióhoz. Ehhez a leckéhez nem kell Python-csomagot telepíteni.

> Ez a lecke főként fogalmi kérdésekkel és a vezérlősíkkal foglalkozik. Az egészet végigolvashatod anélkül, hogy
> bármit kiépítenél, majd elvégezheted a gyakorlati feladatokat, amikor készen állsz egy
> standard beállítás konfigurálására.

---

## 1. Hosztolt ügynökök: mit kezel helyetted a Foundry

A **hosztolt ügynök** olyan ügynök, amelynek *végrehajtási környezetét* teljes egészében a Microsoft felügyeli
a Foundry Agent Service-ben. Amikor üzembe helyezel egy hosztolt ügynököt (ahogyan a 4. leckében tetted), a Foundry biztosítja a következőket:

- **Számítási kapacitás** — az ügynökkódot és az eszközöket futtató környezet.
- **A számítási kapacitás méretezése** — a Foundry kezeli a sandboxok kiosztását; a 4. lecke `azure.yaml` kérései
  sandboxonként határozzák meg a CPU- és memóriamennyiséget.
- **Identitás** — felügyelt identitás az ügynök számára, így titkok nélkül hitelesítheti magát az Azure-ban.
- **Megfigyelhetőség** — nyomkövetés és telemetria (lásd a 3. lecke megfigyelhetőségről szóló részét).
- **Munkamenet-kezelés** — a platform kezeli a hosztolt munkameneteket. A hívóknak továbbra is meg kell adniuk
  a beszélgetést, össze kell fűzniük a válaszokat, vagy el kell küldeniük a következő körhöz szükséges előzményeket.

> **Fontos tudnivaló:** Nincs **szükséged** Capability Host konfigurálására pusztán azért, hogy *futtass* egy hosztolt
> ügynököt. A hosztolt ügynök azonnal használható a Microsoft által felügyelt infrastruktúrán.

> **Üzemeltetési lehetőség (előzetes verzió).** Alapértelmezés szerint a Foundry a számítási kapacitást is üzemelteti. Ha a
> szervezetednek a saját Kubernetes-környezetén belül kell futtatnia az ügynökterheléseket, a Foundry ugyanazt a konténeres ügynököt egy saját tulajdonú
> AKS-fürtön **is üzemeltetheti.**. Ezzel a fürt üzemeltetése rád hárul,
> és a funkciók köre is eltér. Lásd: [8. lecke](../lesson-8-hosted-agents-on-aks/README.md).

### Üzembe helyezett hosztolt ügynök működtetése

A **4. leckében inicializált üzembehelyezési könyvtárból** vizsgáld meg a verziót és a meghívható
végpontot. `show` jelzi, hogy a verzió aktív-e; `endpoint show` megmutatja, hogyan tudják az ügyfelek
elérni. Egyik parancs sem küld modellkérést.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Használd az alábbi parancsok által `agent_session_id` visszaadott értéket `create` az `SESSION_ID` alábbi Bash-példában (Bash)Ez a munkamenet
virtuális géptől elszigetelt sandbox, **nem** átirat. Általában az első meghívás automatikusan létrehoz egyet;
hozz létre egyet kifejezetten, ha az első kérés előtt fájlt kell előkészítened.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` felszabadítja a futó számítási kapacitást, és megőrzi a szokásos munkamenet fájljait; a `delete` véglegesen
eltávolítja a munkamenetet és a fájljait. Egyik sem helyettesíti a Responses-beszélgetés törlését.
A Foundry méretezése **munkamenetenként**, történik, nem replikánként: a 4. leckében megadott CPU- és RAM-kiosztás díjköteles
minden aktív sandbox esetén, a felfüggesztésig tartó tétlen időt is beleértve. Ellenőrizd a [hosztolt ügynökök régiónkénti
elérhetőségét és díjszabását](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
az üzembe helyezési régió kiválasztása előtt. Ehhez a gyakorlathoz nincs szükség előzetes verziójú kapcsolókra.
Ha az ügynököt időzítő vagy esemény alapján automatikusan szeretnéd meghívni, lásd: [10. lecke: rutinok](../lesson-10-routines/README.md) (előzetes verzió).
Lekéréses kérelmek kiértékelési kapuihoz, füsttesztekhez, szakaszos üzembe helyezéshez és előléptetéshez lásd:
[13. lecke: CI/és CD ügynökökhöz](../lesson-13-agent-cicd/README.md).

---

## 2. Hosztolt ügynök, promptügynök vagy Copilot-kezelő?

Az [1. leckében](../lesson-1-agent-design/README.md#choosing-an-agent-type)az üzembe helyezési részletek kiválasztása előtt kiválasztottad az ügynök típusát. Egy
hosztolt ügynök **esetében az a kérdés,** hol fut az ügynököd, *de*, a típus- és futtatókörnyezet-választás azt is meghatározza,
ki felel az összehangolásért. **A Foundry üzemelteti,**. de a kódod irányítja a vezérlési folyamatot.
Hogyan történik az összehangolás?

| A Foundryban választható lehetőség | Ki felel az összehangolásért? | Mit kell karbantartanod? | Akkor válaszd, ha |
|---|---|---|---|
| **Promptügynök** | A Foundry hangolja össze a konfigurált modellt és a támogatott eszközöket. | Verziózott definíció: modell, utasítások és eszközök | A feladatot lefedi a konfiguráció |
| **Promptügynök Microsoft Copilot-kezelővel (előzetes verzió)** | A Microsoft működteti a felügyelt ciklust, az eszközöket, a képességeket, a sandbox-munkaterületet és a beépített alügynök-delegálást. | A promptügynök definíciója, valamint az ellenőrzött eszközök és képességek | Többlépéses eszköz-, képesség-, fájl- vagy parancsvégrehajtásra van szükséged a futtatókörnyezet üzemeltetése nélkül |
| **Hosztolt ügynök** | Te felelsz a keretrendszerért és az alkalmazás vezérlési folyamatáért; a Foundry kezeli az üzemeltetést | Kód, konténer, függőségek, köztes szoftverek és helyreállítási viselkedés | Egyéni állapotra, elágazásokra, emberi jóváhagyásokra, átadásokra vagy több ügynök összehangolására van szükséged |

A kezelő egy **promptügynök-futtatókörnyezet**, választási lehetősége, nem egy másik ügynöktípus. A promptügynököket
kezelővel vagy anélkül is a Responses API-n keresztül kell meghívni. Akkor válassz hosztolt ügynököt, ha
a felügyelt ciklus konfigurálása helyett a keretrendszert, a függőségeket vagy a folyamatmodellt kell módosítanod. A hosztolt ügynökök hosszú ideig futó feladatainak hibatűrése
2026. október 28-án
**általánosan elérhetővé vált;**; az alkalmazásodnak továbbra is szüksége van ellenőrzőpontokra és a műveletek megkettőződése elleni védelemre.
Ezt nem lehet pusztán egy beszélgetés megőrzésével engedélyezni.

> **Fontos tudnivaló:** A Foundry Microsoft Copilot-kezelője **(előzetes verzió)**. Csak
> az ügynök létrehozásakor válaszd ki; a meglévő ügynök átváltása nem támogatott. Saját modell használata nem
> támogatott, és a Microsoft nem javasolja ezt az előzetes verziójú futtatókörnyezetet éles terhelésekhez.

Az adatokkal kapcsolatos döntést külön kezeld. **A Capability Hostok** továbbra is meghatározzák, hogy az Agent Service által támogatott
adatok hol tárolódnak, bármilyen ügynöktípust is választasz; nem ők választják ki az összehangolási motort.
A kezelő beszélgetési munkaterülete nem helyettesíti a tartós kimenettárolást, a
Capability Host pedig nem szolgál az összes sandboxfájl vagy külső eszköz adatainak átirányítására.
Ellenőrizd minden csatlakoztatott szolgáltatás tárolási és jóváhagyási határait.

A Copilot Studio a standard kezelő mellett Microsoft Copilot-kezelőt is kínál.
Természetes nyelvű szerkesztési funkciója, **(előzetes verziójú)**, képességei, hookjai, natív Code Interpreter-funkciója és memóriája
**(előzetes verziójú)** funkciók, amelyekhez saját támogatás és használatalapú Copilot Credits számlázás tartozik.
A Studio frissítési **(előzetes verziójú)** funkciója standard ügynökből hoz létre új kezelővel működő ügynököt, ahelyett hogy
helyben átváltaná a meglévő ügynököt.
Ne vidd át a Foundry előzetes verziójára vonatkozó korlátozásait vagy számlázási feltevéseit egy másik platformra.

---

## 3. Hosztolt ügynökök és Capability Hostok

**A hosztolt ügynökök és a Capability Hostok különböző problémákat oldanak meg.**

**A hosztolt ügynökök** biztosítják a Microsoft által felügyelt végrehajtási környezetet, beleértve a számítási kapacitást, a méretezést,
az identitást, a megfigyelhetőséget és a munkamenet-kezelést. Nincs **szükséged** Capability Hostokra pusztán egy hosztolt ügynök
futtatásához.

**Capability Hostokra** csak akkor van szükség, ha azt szeretnéd, hogy az Agent Service **ügyfél tulajdonában lévő
erőforrásokat** használjon a Microsoft által felügyelt tárolás helyett. Ha megfelel az alapértelmezett, Microsoft által felügyelt
tárolás, vektorkeresés és beszélgetés-megőrzés, **nincs szükség Capability Host
konfigurálására.**

Ha a szervezeted számára követelmény az **adatszuverenitás, a megfelelőségi szabályozás vagy az adatok saját
Azure Cosmos DB-, Azure Storage-fiók- és Azure AI Search-erőforrásokban való tárolása,**, akkor
Capability Hostokat kell konfigurálnod ahhoz, hogy az Agent Service csatlakozzon ezekhez az erőforrásokhoz.
A hálózati beállításokról külön dönts: a privát hálózatkezelés alap- és standard beállítás esetén is támogatott,
a [hálózati követelményektől függően](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Röviden:

> A **hosztolt ügynök** arra vonatkozik, *hol fut az ügynököd.*. A **Capability Host** arra vonatkozik, *hogy hol találhatók az
> ügynököd adatai.*.

| Szempont | Hosztolt ügynök | Capability Host |
|---------|--------------|-----------------|
| Számítási kapacitás, / méretezés, / identitás | ✅ Biztosított | — |
| Megfigyelhetőség, / nyomkövetés | ✅ Biztosított | — |
| Beszélgetés- és szálmunkamenet-kezelés | ✅ Biztosított | Átirányítás *a tárolási helyre* |
| A beszélgetési előzmények tárolási helye | Alapértelmezés szerint a Microsoft kezeli | A saját Azure Cosmos DB-d |
| A feltöltött fájlok tárolási helye | Alapértelmezés szerint a Microsoft kezeli | A saját Azure Storage-fiókod |
| A vektorbeágyazások tárolási helye | Alapértelmezés szerint a Microsoft kezeli | A saját Azure AI Search-erőforrásod |
| Szükséges az ügynök futtatásához? | Csak akkor, ha a hosztoltügynök-típust választod | ❌ Nem — opcionális |
| Adatszuverenitási követelmény / Saját tároló használata? | ❌ Önmagában nem elegendő | ✅ Igen |

---

## 4. Alapszintű és standard ügynökbeállítás

A Foundry az adatkonfigurációk két típusát a következőképpen nevezi: **alapszintű** és **standard** ügynökbeállítás.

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

### Mikor maradj az alapszintű beállításnál (Capability Host nélkül)

- Fejlesztés, prototípuskészítés és tesztelés.
- Belső eszközök, ahol a Microsoft által felügyelt tárolás megfelel az adatkezelési szabályzatodnak.
- A leggyorsabb úton szeretnél működő ügynököt, a lehető legkevesebb infrastruktúrával.

### Mikor van szükséged standard beállításra (Capability Hostok)

- **Adatszuverenitás** — az Agent Service által támogatott adatoknak az Azure-előfizetésed/régiójában kell maradniuk.
- **Biztonsági szabályozás** — saját tárfiókokat, adatbázisokat és keresési szolgáltatásokat kell használnod.
- **Megfelelőség** — szabályozási vagy szervezeti követelményeid határozzák meg, hol tárolhatók az adatok.

A privát hálózatkezelés önmagában nem teszi szükségessé a standard beállítást. Az alapszintű és a standard beállítás is támogatja a
saját virtuális hálózatok használatát; a standard beállítás emellett a támogatott ügynökadatokat is a saját erőforrásaidban tárolja.

> **A Microsoft ajánlása:** használj *külön* Foundry-fiókokat és/projekteket a standard és az
> alapszintű beállításhoz. A meglévő ügynökdefiníciók, fájlok, beszélgetések és vektortárak **nem
> kerülnek át** a tároló módosításakor. Ne kísérletezz a működő, 4. leckében létrehozott projekteden.

---

## 5. A Capability Hostok működése

A **Capability Host** egy alerőforrás, amelyet **két hatókörben**: konfigurálsz: a Foundry- **fiókban**
és a Foundry- **projektben.**. Meghatározza, hol tárolja és dolgozza fel az Agent Service az ügynök adatait:
a beszélgetési előzményeket, a fájlfeltöltéseket és a vektortárakat.

Két szabály különösen fontos:

1. **Előbb a fiók, aztán a projekt.** Nem hozhatsz létre projekt-szintű Capability Hostot, amíg nincs
   fiókszintű Capability Host.
2. **A konfiguráció nem öröklődik.** A **projekt** Capability Hostja az, amelyet az Agent Service
   ténylegesen használ annak eldöntéséhez, hogy mely tárolási,/beszélgetési és/vektorerőforrásokat használja. A fiókszintű
   kapcsolatokat *nem* használja automatikusan a projekt — a projekt Capability Hostjának
   kifejezetten hivatkoznia kell rájuk.

### Standard beállításhoz szükséges kapcsolatok

A Capability Hostok olyan **kapcsolatokra hivatkoznak,** (amelyeket a Foundry-fiókodban vagy/projektedben) hoztál létre, és amelyek
az Azure-erőforrásaidra mutatnak:

| A Capability Host tulajdonsága | Tárolja | A saját Azure-erőforrásod |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Ügynökdefiníciók és beszélgetési előzmények | Azure Cosmos DB |
| `storageConnections` | Fájlfeltöltések / blobtároló | Azure Storage-fiók |
| `vectorStoreConnections` | Lekéréshez használt vektorbeágyazások/keresési index | Azure AI Search |
| `aiServicesConnections` *(opcionális)* | Saját modelltelepítések | Azure OpenAI |

Minden kapcsolatnál meg kell adni a szolgáltatás `authType`, `category`, `target` (végpontjának **URL-címét,**, nem pedig az
erőforrás-azonosítót,)valamint `metadata.ResourceId` (a teljes Azure-erőforrás-azonosítót;) ellenkező esetben az Agent Service
futásidőben nem tudja feloldani az erőforrást.

### A Capability Hostok konfigurálása (a vezérlősíkon)

Új tesztkörnyezethez használd a Microsoft [standard beállítású Bicep-sablonját](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Ez kiépíti vagy összekapcsolja a tárolási szolgáltatásokat, konfigurálja a kapcsolatokat és a szerepkör-hozzárendeléseket,
valamint a szükséges sorrendben létrehozza a Capability Hostokat. Olvasd el a sablon paramétereit **az üzembe**
helyezés előtt: válaszd ki a régiódban támogatott `gpt-5.1` modellverziót és kapacitást, ne fogadj el alapértelmezett modellt, és tekintsd át az opcionális telemetria-erőforrásokat. Ezek költségeket okozhatnak
akkor is, ha senki sem hívja meg az ügynököt. Használd a
privát hálózatot alkalmazó beállítást [a nyilvános hálózati sablon](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
helyett, ha erre van szükség.

Az alábbi **Azure Resource Manager** -kérések csak a képességgazda két
erőforrását mutatják be; ezek **nem** hozzák létre a mögöttes szolgáltatásokat, engedélyeket vagy kapcsolatokat. Először hozza létre a
majd hozza létre a **fiók** Capability Hostot, és várja meg a sikeres kiépítést:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Ezután hozza létre a **projekt** Capability Hostot, amely a kapcsolataira hivatkozik:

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

> **Ne feledje a korlátozásokat:**
> - **Hatókörönként egy Capability Host.** A második, azonos hatókörű példány létrehozása a következő hibát eredményezi: `409 Conflict`.
> - **Nincsenek frissítések.** A konfiguráció módosításához törölnie kell, majd újra létre kell hoznia **törölni és újra létrehozni** a Capability Hostot.
> - **A törlés visszafordíthatatlan.** A Capability Host törlése megszünteti az ügynökök hozzáférését az általa használt fájlokhoz,
>   beszélgetésekhez és vektortárakhoz.

### Ellenőrizze a működést

A konfigurálás után futtasson egy tesztbeszélgetést, és ellenőrizze a következőket:

- A beszélgetések megjelennek az **Azure Cosmos DB-ben**.
- A feltöltött fájlok megjelennek az **Azure Storage-fiókjában**.
- A vektoradatok megjelennek az **Azure AI Search-indexében**.

---

## 6. Memória- és kontextuskezelés

A „munkamenet-kezelés” (a Hosted Agent egyik funkciója,) valamint az, hogy „hol tárolódnak a szálak”, (a Capability Host
témája) együtt biztosítják az ügynök **memóriáját**:

- A Foundry **beszélgetés** rendezett csevegési elemeket tárol. Alternatív megoldásként a Responses API-val
  láncolhatja a hívásokat a `previous_response_id`segítségével, ahogyan a 4. lecke füsttesztjeiben is. Ez nem
  azonos az önkényes folyamatállapot tárolásával vagy az összes korábbi csevegés megjegyzésével.
- Az **alapszintű beállításban**, a szál/beszélgetési állapota a Microsoft által kezelt tárhelyen található.
- A **standard beállításban**, ugyanez az állapot a **Azure Cosmos DB-be** kerül
  `threadStorageConnections` — így tartós, lekérdezhető és az Ön felügyelete alatt álló beszélgetési előzményeket biztosít.

A 4. lecke **ChatKit-szála** külön rekord a háttérrendszer SQLite-adatbázisában. A
legutóbbi elemeket a rendszer a következő kéréskor újrajátssza. A Capability Host nem **helyezi át** ezt az
adatbázist, a nyomkövetéseket, az MCP-forgalmat vagy a külső eszközök adatait a Cosmos DB-be. Az adatmegőrzési, hozzáférési és törlési szabályzatok kialakításakor ezeknek a másolatoknak a kezeléséről is
külön gondoskodjon.

**Hosszú távú memória (előzetes verzió).** Egy beszélgetés egy csevegésre emlékszik. Ha azt szeretné, hogy az ügynök különálló beszélgetéseken
átívelően is megjegyezze a felhasználó adatait, használjon Foundry-memóriatárat; erről a
[14. leckében](../lesson-14-memory-and-skills/README.md).

---

## 7. Irányítási és biztonsági ellenőrzőlista

A hosztolt ügynök prototípusból éles környezetbe helyezésekor használja ezt az ellenőrzőlistát:

- [ ] **Dokumentálja az ügynök típusát és a futtatókörnyezet kiválasztását;** ne helyezzen éles környezetbe olyan előzetes verziójú futtatókörnyezeteket, mint a
      Microsoft Copilot harness **(előzetes verziója)** a Foundryban.
- [ ] **Döntsön az alapszintű és a standard beállítás között** a 4. szakaszban szereplő kérdések alapján, és dokumentálja a döntést.
- [ ] **Adatszuverenitás:** ha erre szükség van, úgy konfigurálja a Capability Hostokat, hogy a beszélgetési előzmények
      (a Cosmos DB-ben,)a fájlok (a Storage-ban,)a vektorok pedig (az AI Searchben) az Ön előfizetésében/és régiójában maradjanak.
- [ ] **Privát hálózatkezelés:** válasszon támogatott, saját virtuális hálózatot használó konfigurációt az alapszintű vagy
      standard beállításhoz, és vizsgálja felül a kimenő függőségeket; ne feltételezze, hogy az eszközforgalom teljes egészében
      a hálózatán belül marad.
- [ ] **RBAC:** adja meg a legkisebb szükséges jogosultságot. Capability Hostok létrehozásához a **Contributor** szerepkör szükséges a
      Foundry-fiókon; az Azure-erőforrásokhoz való hozzáférés kiosztásához pedig a **User Access Administrator**
      vagy az **Owner**.
- [ ] **szerepkör szükséges.:** Vizsgálja felül az összes MCP-kiszolgálót, amelyet az ügynök meghívhat, és állítson be
      **jóváhagyási módot** (lásd a 8. szakaszt). Soha ne tegyen elérhetővé felül nem vizsgált külső eszközt éles ügynök számára.
- [ ] **Megfigyelhetőség:** ellenőrizze, hogy a nyomkövetés/és a telemetria be van-e kapcsolva (a 3. leckében) az eszközhívások auditálásához.
- [ ] **Költség:** A saját erőforrások ((Cosmos DB, AI Search, Storage)) számlázása az *Ön* előfizetésére történik —
      méretezze és figyelje őket. Az alapszintű beállítás a tárhelyet a felügyelt szolgáltatásba foglalja.

---

## 8. Hosztolt MCP-eszközök és jóváhagyási munkafolyamatok

A 4. leckében szereplő Developer Onboarding Agent már használ egy **Hosted MCP-eszközt** — a
[Microsoft Learn MCP-kiszolgálót](https://learn.microsoft.com/en-us/training/support/mcp) — amelyet a következő paranccsal adtunk hozzá:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

A **Model Context Protocol ((MCP))** nyílt szabvány, amely lehetővé teszi az ügynökök számára az egységes felületen keresztüli eszközfelderítést és -hívást.
A külső **Hosted MCP-eszközök** lehetővé teszik, hogy a Foundry MCP-kiszolgálót hívjon az
ügynök nevében. Éles környezetben két irányítási eszköz különösen fontos:

- **`approval_mode`** — meghatározza, hogy az emberi/hívónak jóvá kell-e hagynia az egyes eszközhívásokat.
  - `never_require` Megbízható, csak olvasási jogosultságú kiszolgálók, például a Microsoft Learn esetében kényelmes megoldás.
  - Az olyan kiszolgálók esetében, amelyek **írhatnak** vagy érzékeny rendszereket érhetnek el, követeljen meg jóváhagyást, hogy a hívást
    végrehajtás előtt felülvizsgálják. Ez az Ön **jóváhagyási munkafolyamata.**.
- **Kiszolgáló-engedélyezési lista** — csak olyan MCP-kiszolgálókat csatlakoztasson, amelyeket felülvizsgált és megbízhatónak ítélt. Az MCP
  URL-címét ugyanúgy kezelje, mint bármely más éles környezeti függőséget.

> **Tervezési feladat:** papíron módosítsa a házirendet erre: `always_require`. Hol jelenítené meg
> az eszköz nevét és argumentumait, hogyan hitelesítené a felülvizsgálót, és miként küldené vissza a jóváhagyását vagy elutasítását
> az ügynöknek? A 4. lecke csak szöveget kezelő ChatKit-adaptere nem **valósítja meg** ezt a kétirányú folyamatot;
> a jelző egyszerű módosítása önmagában nem hoz létre megerősítési felületet.

---

## Ellenőrzött elemek

Ellenőrizve 2026. december 10-én a `azd` 1.40.2-es és a `azure.ai.agents` 1.3.1-es verzióval egy eldobható
Microsoft Foundry-projekten, a 4. lecke ügynökét használva.

- **Élőben futtatva:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` és `delete --force`.
- **Élő futtatás az SDK-val, nem a CLI-vel:** munkamenet létrehozása, listázása és megjelenítése. A tesztgépen tapasztalt bejelentkezési késleltetés miatt az ennek megfelelő
  parancsok `azd ai agent sessions create`, `list` és `show` hívások időnként sikertelenek voltak, ezért
  a [Üzembe helyezett hosztolt ügynök működtetése](#operate-a-deployed-hosted-agent) részben szereplő pontos parancsokat
  ennél a három alparancsnál nem (ellenőriztük élőben;).
- **a CLI súgójában azonban szerepelnek.:** Nem futtattuk: standard beállítás Capability Hostokkal, (a 3–5. szakasz)saját tárhelyet használó megoldásával és az
  irányítási ellenőrzőlistával. Ezeket a szakaszokat tervezési útmutatóként kezelje, és minden parancsot ellenőrizzen a hivatkozott
  Learn-oldalon, mielőtt futtatná a saját környezetében.

---

## Gyakorlati feladatok

1. **Eset besorolása.** Mindegyik esetnél döntse el, hogy *alapszintű* vagy *standard* beállítást választana, és indokolja meg:
   (a)) hackathon-bemutató, (b)) személyes azonosításra alkalmas adatokat kezelő egészségügyi bevezetési asszisztens, (c)) belső
   GYIK-bot, (d)) banki ügynök, amelynek minden adatot a régión belül kell tartania.
2. **A tárhely feltérképezése.** A 4. lecke ügynöke esetén sorolja fel, melyik Capability Host-tulajdonság tárolná az
   ügynök (a)) csevegési előzményeit, (b)) a feltöltött alkalmazotti fájlokat, (c)) a vektorbeágyazásokat.
3. **Jóváhagyási munkafolyamat megtervezése.** Adjon az ügynökhöz egy feltételezett „Jira-jegy létrehozása” MCP-eszközt.
   Mit `approval_mode` használna, és miért?
4. **Költségbeli kompromisszum.** Írjon két-három mondatot arról, milyen költségvonzata van annak, ha egy nagy forgalmú ügynököt alapszintűről
   standard beállításra állít át.
5. **Eset besorolása: promptügynök, promptügynök + Copilot harness vagy hosztolt ügynök.**
   Válasszon az alábbiakhoz: (a)) támogatott keresőeszközöket használó GYIK, (b)) előzetes verzióban elérhető kísérlet, amely készségek és rendszerhéj-parancsok segítségével kutat
   fájlokban, és (c)) éles környezetű bevezetési munkafolyamat egyéni
   köztes réteggel, jóváhagyásokkal és szakértői átadásokkal. Magyarázza el, ki felel a vezénylésért, és miért nem éles környezeti megoldás a
   Microsoft Copilot harness **(előzetes verziója)** a Foundryban.

---

## Források

- [Standard beállításhoz készült Bicep-sablon és előfeltételek](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hostok — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard ügynökbeállítás (beépített, nagyvállalati használatra való felkészültség)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Saját erőforrások használata](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Az ügynökkörnyezet beállítása (alapszintű vagy standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privát hálózatkezelés beállítása a Foundry Agent Service-hez](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Kapcsolat hozzáadása a projekthez](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-kiszolgáló](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [A Foundry Agent Service áttekintése](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [A Microsoft Copilot harness használata promptügynökökkel (előzetes verzió)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [A Microsoft Copilot harness bejelentése és a hosztolt ügynökök rugalmassága](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [A Microsoft Copilot harness által működtetett ügynökök a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [A Microsoft 365 Copilot deklaratív és egyéni motorú ügynökeinek összehasonlítása](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [A Microsoft Agent Framework integrálása a Foundry Agent Service-szel](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Hosszú ideig futó hosztolt ügynökök rugalmassága](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Hálózatkezelési lehetőségek a Foundry Agent Service-hez](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosztolt ügynök saját AKS-fürtön (előzetes verzió)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — lásd: [8. lecke](../lesson-8-hosted-agents-on-aks/README.md)
- [Harness-ek a Copilot Studióban](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Frissítés a Microsoft Copilot harnessre a Copilot Studióban (előzetes verzió)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Takarítás:** Ha külön laborfeladatot állított be, tekintse át annak erőforrásait, és a labor befejezése után törölje a
labor
erőforráscsoportját. Csak az ügynök törlése nem állítja le a saját keresési, adatbázis-, tárhely- vagy megfigyelési erőforrásainak számlázását. A megosztott erőforrásokat ne törölje.

**Előző:** [4. lecke — Ügynök üzembe helyezése](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Következő:** [6. lecke — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->