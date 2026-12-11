# 14. lecke: Hosszú távú memória és újrafelhasználható készségek a Foundry-ügynökök számára (előzetes verzió)

> **Állapot: előzetes verzió. A Learn ellenőrzése 2026. december 10-én történt.** A memóriatárolók, a memóriakereső eszköz, a Foundry
> készségek és a Microsoft Copilot harness mind előzetes verziójú funkciók. A nevük, korlátaik és az elérhető régiók
> változhatnak. Tekintse meg a [Microsoft Azure előzetes verzióira vonatkozó kiegészítő használati feltételeket](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## A lecke végére megtanulja

- Hogyan **memóriatároló** őrzi meg a felhasználó adatait a beszélgetések között, és miben különbözik ez a
  beszélgetési adatok tárolásától a(z) [5. leckében](../lesson-5-hosted-agents-production/README.md).
- Hogyan korlátozható a memória felhasználónként, hogyan csatolható egy ügynökhöz a memóriakereső eszközzel, és hogyan törölhetők a
  felhasználó memóriái.
- Hogyan hozható létre egy **készség** (verziózott `SKILL.md` csomag), hogyan tehető közzé a 2. verzió, és hogyan csatolható egy rögzített
  verzió egy ügynökhöz.
- Miben különböznek a készségek az általad felügyelt eszközöktől és MCP-kiszolgálóktól a(z) [6. leckében](../lesson-6-toolbox/README.md).

## Előfeltételek

| Szükséges | Részletek |
|------|--------|
| Foundry-projekt | Microsoft Foundry-projekt olyan régióban, amely támogatja a memóriát (és a Copilot harnesst a készség csatolásához). Ellenőrizze a Learn oldalain a(z) [Források](#sources). |
| Szerepkör | Foundry User a projekten |
| Csevegési modell | Egy `gpt-5.1` üzembe helyezés (`FOUNDRY_MODEL`) |
| Beágyazási modell | Egy beágyazási üzembe helyezés ugyanabban a projektben (`MEMORY_EMBEDDING_MODEL`). A Learn példája ezt használja: `text-embedding-3-small`. A modell kiválasztása előtt ellenőrizze a modellkivezetési ütemtervet. |
| Eszközök | Python 3.12+, bejelentkezett Azure CLI (`az login`), `azd` 1.40.2-es vagy újabb verzió, a(z) `azure.ai.skills` 1.0.1-es bővítménnyel |
| Csomagok | `pip install -r requirements.txt` (használja `azure-ai-projects` 2.11.0) |
| Költség | A beágyazási üzembe helyezés, a modellhívások és a memória kinyerése számlázott. Tartsa alacsonyan a kapacitást, és a végén törölje az erőforrásokat. |

## 1. Alapfogalmak

### Memória és beszélgetési előzmények

| | Beszélgetéstárolás (5. lecke) | Memóriatároló (ez a lecke, előzetes verzió) | Saját tárolású előzmények |
|---|---|---|---|
| Tárolja | egy beszélgetés minden fordulóját | a felhasználóról leszűrt tényeket, összefoglalókat és megtanult utasításokat | amit Ön megtervez |
| Élettartam | Egy beszélgetés | Beszélgetések között, egy `scope` | azonosítóhoz rendelve, amíg nem törli |
| Kinyerés | Nincs (újrajátszás) | A csevegési modell automatikusan elvégzi, majd kereséshez beágyazás készül | Ön írja meg |
| Szükséges | beszélgetésazonosító | csevegési modell, beágyazási modell, felhasználónkénti hatókör | adatbázis és visszakeresési kód |
| Törlés | A beszélgetés törlése | `delete_scope` egy felhasználónál, vagy a tároló törlése | Az Ön kódja |

A memóriát olyan tényekhez használja, amelyeket az ügynök *megtanult* egy személyről. A válogatott
céges tudáshoz használja a Foundry IQ-t vagy az AI Search szolgáltatást, a felhasználó saját dokumentumainak kereséséhez pedig a fájlkeresést.

### Készségek, eszközök és MCP

| | Eszköz vagy MCP-kiszolgáló ([6. lecke](../lesson-6-toolbox/README.md)) | Készség (ez a lecke, előzetes verzió) |
|---|---|---|
| Mi ez? | Egy meghívható végpont, amely *elvégez* valamit | Egy mappa, benne egy `SKILL.md` fájllal, amely megmondja a modellnek, *hogyan* végezzen el valamit |
| Verziókezelés | Az eszköztár verziói | Megváltoztathatatlan készségverziók és egy módosítható alapértelmezett verzió |
| Kódot futtat | Igen, a kiszolgálón | Nem, ez utasításokat tartalmaz (és opcionális referenciafájlokat) |

A készség rögzíthető egy Microsoft Copilot harnesst használó promptügynökhöz (előzetes verzióban), csatolható egy
eszköztárhoz, vagy letölthető egy ügynökprojektbe.

## 2. Memória

### A beágyazási üzembe helyezés létrehozása

A memóriatárolóhoz beágyazási üzembe helyezés szükséges. Hozzon létre egyet a Foundry-fiókjában (az üzembe helyezések a fiókhoz tartoznak, nem
az előfizetéshez). Ehhez a leckéhez elegendő az 1-es kapacitás. Ha a(z) `Standard` nem érhető el
az Ön régiójában, használja a(z) `GlobalStandard`.

**PowerShellt**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**basht**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Környezeti változók beállítása

Másolja ki `.env.example`, töltse ki, és exportálja. Példa egy munkamenethez:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### A tároló és az ügynök létrehozása, majd a bemutató futtatása

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` létrehozza a memóriatárolót (`MemoryStoreDefaultDefinition` a csevegési és beágyazási modellekkel,
engedélyezett felhasználói profillal és csevegési összefoglalóval,) valamint egy promptügynökkel, amelynek `MemorySearchPreviewTool`van. Az eszköz
hatóköre `{{$userId}}`, amelyet a Foundry az Ön által minden híváskor elküldött `x-memory-user-id` fejlécből tölt ki.

`demo` három beszélgetést futtat:

1. Alice elmondja, hogy vegetáriánus, szereti a sötét pörkölésű kávét, és Pythonban dolgozik.
2. A szkript vár **egyszer** (az alapértelmezett 70 másodpercet) mert a kinyerés aszinkron, és a rendszer késleltetve, összevonva végzi a műveleteket.
   `update_delay`.
3. Egy vadonatúj beszélgetésben Alice megkérdezi, mit rendeljen. Az ügynök felidézi a rá vonatkozó tényeket.
4. Egy új beszélgetésben Bob ugyanezt kérdezi. Az ügynök semmit sem tud róla.

Megfigyelt kimenet (rövidítve):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Felhasználói memóriák megtekintése és törlése

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Az öt elem között szerepelt felhasználói profiladat, egy csevegési összefoglaló és két *eljárási* elem (megtanult
utasítások). Az eljárási memória alapértelmezés szerint be van kapcsolva, ezért a beírt tényeken kívül más elemekre is számíthat.

### Adatvédelem és biztonság

- A memóriatárolók személyes adatokat tárolnak. Tájékoztassa a felhasználókat a tárolt adatokról, és biztosítson lehetőséget azok törlésére
  (`delete_scope` felhasználónként; a tároló törlése visszafordíthatatlan).
- Használja a(z) `user_profile_details` érzékeny adatok kizárására, és a(z) `default_ttl_seconds` (létrehozáskor beállított)
  értéket az automatikus lejárathoz.
- A memóriát promptinjektálással meg lehet mérgezni. Használja a Content Safety szolgáltatást, és végezzen ellenséges teszteket.
- Korlátok: tárolónként 100 hatókör és hatókörönként 10 000 memória. VNet használatával nem támogatott.

## 3. Készségek

A mappában található két készségverzió: `skills/dev-onboarding/v1` és `v2`. A 2. verzió egy
kötelező biztonsági képzési lépéssel egészül ki. Minden mappában van egy `SKILL.md` a következővel: `name` és `description` elöl
található metaadat (mindkettő idézőjelek nélkül; a név kisbetűkből, számjegyekből és kötőjelekből áll, legfeljebb 64 karakter hosszú).

### Az azd használatával

A parancscsoport neve `azd ai skill` (egyes számú). Az elöl található metaadat `name` értékének meg kell egyeznie a készség nevével,
ezért a mappa olyan másolatát használja, amelynek `name` neve megegyezik a létrehozandó készség nevével.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` soha nem módosít meglévő verziót; létrehozza a következő verziót. `--set-default-version` beállítja az
alapértelmezett verziót visszaállítás esetén.

### Az SDK használatával

`manage_skill.py` használja a(z) `project.beta.skills`parancsot. A mappát tömöríti (úgy, hogy a(z) `SKILL.md` az archívum
gyökérkönyvtárában legyen), ellenőrzi a nevet, majd feltölti.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

A verzió feltöltése egyben alapértelmezetté is tette, ezért futtassa a(z) `default` parancsot, ha vissza szeretne állni egy korábbi verzióra.

### Csatolás ügynökhöz és kipróbálás

A csatoláshoz olyan régió és projekt szükséges, amely támogatja a Microsoft Copilot harnesst (előzetes verzióban). Rögzítsen egy
verziót, hogy az ügynök ne váltson, amikor az alapértelmezett verzió megváltozik:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

A válasz követte a készség ellenőrzőlistáját, beleértve a 2. verzió biztonsági lépését is. A harness ügynökök
csak a saját ügynökvégpontjukon keresztül érhetők el, és minden híváshoz beszélgetés szükséges; ezt a következő kezeli:
`ask` .

## 4. Tisztítás

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Törölje a készségügynököt az agents API-val (`force`), majd törölje a beágyazási üzembe helyezést:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Hibaelhárítás

| Jelenség | Javítás |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Használja a(z) `--sku-name GlobalStandard`. |
| Alice második munkamenete nem idézi fel az adatokat | A kinyerés aszinkron. Várjon tovább, mint `MEMORY_UPDATE_DELAY`, vagy növelje a(z) `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` hitelesítési hibával meghiúsul | azd külön bejelentkezési állapotot használ: futtassa a(z) `azd auth login`parancsot. Az SDK-szkript a következőt használja: `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Használja a(z) `get_openai_client(agent_name=...)` értéket a(z) `manage_skill.py ask` helyett. |
| `conversation parameter is required` | Először hozzon létre egy beszélgetést, és adja át az azonosítóját. |
| A készség feltöltését elutasította a rendszer | Idézőjelek nélkül szerepeljen a(z) `name` és a(z) `description`, a név egyezzen meg a készség nevével, és legfeljebb 512 fájl legyen. |

## Ellenőrzés

**Élőben ellenőrizve (2026. december 10., eldobható projekt, North Central US):** beágyazási üzembe helyezés létrehozása,
memóriatároló és ügynök létrehozása; egy felhasználó beszélgetései közötti felidézés, valamint egy másik felhasználó elkülönítése;
`search_memories`, `delete_scope`; tároló és ügynök törlése; SDK-s készség létrehozása, második verzió, listázás,
verziók, alapértelmezett verzió váltása, csatolás Copilot harness ügynökhöz, egy `ask`, valamint a beágyazási
üzembe helyezés törlése.

**Élőben nem ellenőrizve:** a(z) `azd ai skill` parancsok (azd-hitelesítés nem működött a teszt
környezetben, ezért csak offline, a CLI súgója alapján ellenőriztük őket), `azd ai skill download`, továbbá
a készség eszköztárhoz csatolása.

**Offline:** `tests/test_memory_and_skills.py` ellenőrzi a készség metaadatait és verzióit, a README
parancsait és a segédprogram-mintákat hálózati kapcsolat nélkül.

## Források

- [Memória a Foundry Agent Service-ben](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Memória létrehozása és használata](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Készségek](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Eszközök és készségek használata a Copilot harness segítségével](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modellkivezetési ütemterv](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills formátum](https://agentskills.io)

## Következő lépések

Lépjen vissza ide: [5. lecke](../lesson-5-hosted-agents-production/README.md) a beszélgetések tárolásáról, vagy
lépjen tovább ide: [6. lecke](../lesson-6-toolbox/README.md) az eszközök felügyeletéről és a készségek eszköztárhoz csatolásáról.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->