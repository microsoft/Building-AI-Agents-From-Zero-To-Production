# 14. lecke: Hosszú távú memória és újrafelhasználható készségek a Foundry-ügynökökhöz (előzetes verzió)

> **Állapot: előzetes verzió. A Learn ellenőrzésének dátuma: 2026. december 10..** A memóriatárak, a memóriakereső eszköz, a Foundry
> készségek és a Microsoft Copilot-harness mind előzetes verziójú funkciók. Nevük, korlátaik és régióik
> változhatnak. Tekintse meg a [Microsoft Azure előzetes verzióira vonatkozó kiegészítő használati feltételeket](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Amit megtudhat

- Hogyan **memóriatár** őriz meg felhasználói tényeket a beszélgetések között, és ez miben különbözik a
  beszélgetések tárolásától a [5. leckében](../lesson-5-hosted-agents-production/README.md).
- Hogyan korlátozhatja a memóriát felhasználónként, csatolhatja egy ügynökhöz a memóriakereső eszközzel, és törölheti a
  felhasználó memóriáit.
- Hogyan hozhat létre egy **skillt** (verziózott `SKILL.md` csomagot), teheti közzé a 2. verziót, és csatolhat egy rögzített
  verziót egy ügynökhöz.
- Miben különböznek a skillek az Ön által a [6. leckében](../lesson-6-toolbox/README.md).

## szabályozott eszközöktől és MCP-kiszolgálóktól

| Előfeltétel | Részletek |
|------|--------|
| Foundry-projekt | Microsoft Foundry-projekt a memóriát támogató régióban (és a Copilot-harness a skillcsatolási lépéshez). Ellenőrizze a Learn oldalain, hogy [Források](#sources). |
| Szerepkör | Foundry User szerepkör a projekten |
| Csevegési modell | Egy `gpt-5.1` telepítés (`FOUNDRY_MODEL`) |
| Beágyazási modell | Beágyazási telepítés ugyanabban a projektben (`MEMORY_EMBEDDING_MODEL`). A Learn példája `text-embedding-3-small`. A választás előtt ellenőrizze a modellkivezetési ütemtervet. |
| Eszközök | Python 3.12+, bejelentkezett Azure CLI (`az login`), `azd` 1.40.2-es vagy újabb verzió a `azure.ai.skills` 1.0.1-es bővítménnyel |
| Csomagok | `pip install -r requirements.txt` (használja a `azure-ai-projects` 2.11.0) |
| Költség | A beágyazási telepítés, a modellhívások és a memória kinyerése díjköteles. Tartsa alacsonyan a kapacitást, és a végén törölje az erőforrásokat. |

## 1. Alapfogalmak

### Memória és beszélgetési előzmények

| | Beszélgetések tárolása (5. lecke) | Memóriatár (ez a lecke, előzetes verzió) | Saját maga által tárolt előzmények |
|---|---|---|---|
| Tárolja | egy beszélgetés minden fordulóját | Tömörített felhasználói tényeket, összefoglalókat és megtanult utasításokat | Amit Ön megtervez |
| Élettartam | Egy beszélgetés | Beszélgetéseken átívelően, egy `scope` | kulcs alapján, amíg nem törli |
| Kinyerés | Nincs (visszajátszás) | Automatikusan végzi egy csevegési modell, majd beágyazás készül a kereséshez | Ön írja meg |
| Szükséges | Egy beszélgetésazonosító | Csevegési modell, beágyazási modell, felhasználónkénti hatókör | Adatbázis és lekérési kód |
| Törlés | A beszélgetés törlése | `delete_scope` egy felhasználó esetében, vagy a tár törlése | Az Ön kódja |

A memóriát olyan tényekhez használja, amelyeket az ügynök *tanult meg* egy személyről. A válogatott tartalmakhoz használja a Foundry IQ-t vagy az AI Searchöt,
a felhasználó saját dokumentumaihoz pedig a fájlkeresést.

### Skillek, eszközök és MCP

| | Eszköz vagy MCP-kiszolgáló ([6. lecke](../lesson-6-toolbox/README.md)) | Skill (ez a lecke, előzetes verzió) |
|---|---|---|
| Mi ez | Egy meghívható végpont, amely *elvégez* valamit | Egy mappa egy `SKILL.md` fájllal, amely megmondja a modellnek, *hogyan* végezzen el valamit |
| Verziózás | Eszközkészlet-verziók | Változtathatatlan skillverziók és egy módosítható alapértelmezett verzió |
| Futtat kódot | Igen, a kiszolgálón | Nem, ez utasítás (és opcionális referenc fájlok együttese) |

A skill rögzíthető egy, a Microsoft Copilot-harnesst használó promptügynökön (előzetes verzió)állapotban, csatolható egy
eszközkészlethez, vagy letölthető egy ügynökprojektbe.

## 2. Memória

### A beágyazási telepítés létrehozása

A memóriatárhoz beágyazási telepítés szükséges. Hozzon létre egyet a Foundry-fiókjában; (a telepítések a fiókhoz tartoznak,
nem az előfizetéshez). Ehhez a leckéhez elegendő az 1-es kapacitás. Ha `Standard` nem érhető el
az Ön régiójában, használja a `GlobalStandard`.

**PowerShellt**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash-t**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### A környezet beállítása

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

### A tár és az ügynök létrehozása, majd a bemutató futtatása

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` létrehozza a memóriatárat (`MemoryStoreDefaultDefinition` az Ön csevegési és beágyazási modelljeivel,
engedélyezett felhasználói profillal és csevegési összefoglalóval,) valamint egy promptügynökkel, amelynek a `MemorySearchPreviewTool`beállítása. Az eszköz
hatóköre `{{$userId}}`, amelyet a Foundry a `x-memory-user-id` minden híváskor elküldött fejlécből tölt ki.

`demo` három beszélgetést futtat:

1. Alice elmondja, hogy vegetáriánus, szereti a sötét pörkölésű kávét, és Pythonban dolgozik.
2. A szkript vár **egyszer** (az alapértelmezett 70 másodpercet) az aszinkron kinyerés és a
   `update_delay`.
3. Egy teljesen új beszélgetésben Alice azt kérdezi, mit rendeljen. Az ügynök felidézi a róla tárolt tényeket.
4. Egy új beszélgetésben Bob teszi fel ugyanezt a kérdést. Az ügynök semmit sem tud róla.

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

Az öt elem között felhasználói tények, egy beszélgetési összefoglaló és két *eljárási* elem volt (tanult
utasításokból). Az eljárási memória alapértelmezés szerint be van kapcsolva, ezért a beírt tényeken felül másra is számíthat.

### Adatvédelem és biztonság

- A memóriatárak személyes adatokat tárolnak. Tájékoztassa a felhasználókat arról, hogy mi marad meg, és biztosítson lehetőséget a törlésére
  (`delete_scope` felhasználónként; a tár törlése nem vonható vissza).
- Használja a `user_profile_details` lehetőséget az érzékeny adatok kizárására, és a `default_ttl_seconds` (létrehozáskor beállított)
  értéket az automatikus lejárathoz.
- A memóriát promptinjektálással meg lehet mérgezni. Használja a Content Safetyt, és végezzen ellenséges teszteket.
- Korlátok: táranként 100 hatókör és hatókörönként 10 000 memória. VNet-környezetben nem támogatott.

## 3. Skillek

A mappában lévő két skillverzió `skills/dev-onboarding/v1` és `v2`. A 2. verzió egy
kötelező biztonsági képzési lépéssel bővül. Minden mappában van egy `SKILL.md` fájl, amely `name` és `description` előlapi
metaadatokat (tartalmaz (mindkettő idézőjelek nélkül); a név kisbetűkből, számjegyekből és kötőjelekből állhat, legfeljebb 64 karakter hosszú lehet).

### az azd használatával

A parancscsoport neve `azd ai skill` (egyes számú). Az előlapi metaadatban szereplő `name` értéknek meg kell egyeznie a skill nevével,
ezért a létrehozandó skill nevének megfelelő mappamásolatot `name` használja.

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

`update` soha nem módosít meglévő verziót; a következő verziót hozza létre. `--set-default-version` a
alapértelmezett verziót módosítja visszaállításhoz.

### Az SDK használatával

`manage_skill.py` a `project.beta.skills`parancsot használja. Tömöríti a mappát, (a `SKILL.md` fájllal az archívum
gyökerében), ellenőrzi a nevet, majd feltölti.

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

Egy verzió feltöltése egyben alapértelmezetté is tette azt, ezért a visszaállításhoz futtassa a `default` parancsot.

### Csatolás egy ügynökhöz és kérdezés

A csatoláshoz olyan régióra és projektre van szükség, amely támogatja a Microsoft Copilot-harnesst (előzetes verzióban). Rögzítsen egy
verziót, hogy az ügynök ne váltson át az alapértelmezett módosításakor:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

A válasz követte a skill ellenőrzőlistáját, beleértve a 2. verzió biztonsági lépését is. A harness-ügynökök
csak a saját ügynökvégpontjukon keresztül érhetők el, és minden híváshoz beszélgetésre van szükségük, amit a
`ask` kezel.

## 4. Takarítás

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Törölje a skillügynököt az agents API-val (`force`), majd törölje a beágyazási telepítést:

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

| Tünet | Javítás |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Használja a `--sku-name GlobalStandard`. |
| Alice második munkamenete nem idézi fel a korábbiakat | A kinyerés aszinkron. Várjon tovább, mint `MEMORY_UPDATE_DELAY`, vagy növelje a `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` hitelesítési hibával meghiúsul | azd saját bejelentkezést használ: futtassa a `azd auth login`parancsot. Az SDK-szkript a `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Használja a `get_openai_client(agent_name=...)` értéket `manage_skill.py ask` is. |
| `conversation parameter is required` | Először hozzon létre egy beszélgetést, és adja meg annak azonosítóját. |
| A skill feltöltését elutasította a rendszer | Idézőjelek nélkül szerepeljen `name` és `description`, a név egyezzen meg a skill nevével; legfeljebb 512 fájl lehet. |

## Ellenőrzések

**Élőben ellenőrizve (2026. december 10., ideiglenes projekt, Észak-Közép-USA):** a beágyazási telepítés,
a memóriatár és az ügynök létrehozása; felidézés a beszélgetések között egy felhasználónál, valamint elkülönítés egy másik felhasználónál;
`search_memories`, `delete_scope`, a tár és az ügynök törlése; SDK-val skill létrehozása, második verzió létrehozása, listázás,
verziók, alapértelmezett verzió váltása, csatolás Copilot-harness-ügynökhöz, egy `ask`és törlés; a beágyazási
telepítés törlése.

**Nem ellenőrizve élőben:** az `azd ai skill` parancsok (az azd-hitelesítés nem működött a tesztelési
környezetben, ezért csak a CLI súgója alapján, offline ellenőriztük őket), `azd ai skill download`, valamint
a skill eszközkészlethez csatolása.

**Offline:** `tests/test_memory_and_skills.py` ellenőriztük a skill előlapi metaadatait és verzióit, a README
parancsait és a mintasegédeket, hálózati kapcsolat nélkül.

## Források

- [Memória a Foundry Agent Service-ben](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Memória létrehozása és használata](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skillek](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Eszközök és skillek használata a Copilot-harnessszel](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Modellkivezetési ütemterv](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills-formátum](https://agentskills.io)

## Következő lépések

Térjen vissza ide: [5. lecke](../lesson-5-hosted-agents-production/README.md) a beszélgetések tárolásáról szóló részért, vagy
lépjen tovább a [6. leckére](../lesson-6-toolbox/README.md) az eszközök szabályozásához és a skillek eszközkészlethez csatolásához.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->