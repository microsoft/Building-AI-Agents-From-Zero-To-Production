# 10. lecke: Ügynökök futtatása ütemezetten vagy esemény hatására rutinokkal (előzetes verzió)

> **Előzetes verzió.** A rutinok és a `azd ai routine` bővítmény előzetes verzióban van, és változhat. Ezt a leckét 2026. december 10-én ellenőriztük a Microsoft Learn és az éles szolgáltatás alapján (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Eddig minden ügynökfuttatást te indítottál el. Egy **rutin** arra utasítja a Microsoft Foundryt, hogy egy eseményindító aktiválódásakor futtasson egy ügynököt: egy adott időpontban, cron-ütemezés szerint vagy egy esemény érkezésekor. Ebben a leckében létrehozol egy apró „standup-összefoglaló” ügynököt, futtatod egyszeri és cron-rutinnal, megvizsgálod a futásokat, majd mindent törölsz.

## Ellenőrzött elemek

| Rész | Állapot |
|------|--------|
| Offline tesztek (`tests/test_routines.py`): YAML-séma, cron minimális időköze, segédlogika, README-parancsok, azonosítók nélkül | Helyben sikeres; a CI minden pull requestnél lefuttatja őket |
| Az ügynök és a rutinok létrehozása a Python SDK-val; egy egyszeri rutin és egy `*/5` cron-rutin is aktiválódott és befejeződött; `enable`, `disable`, `dispatch`, `list`, `delete` | Éles futtatás: 2026. december 10. |
| `azd ai routine create --file`, `show`, `delete` | Éles futtatás. `list` a „No routines found” választ adta, pedig voltak rutinok; használd az SDK-t `list` (lásd [Hibaelhárítás](#troubleshooting)) |
| Az ügynök válaszának beolvasása egy rutinfuttatáshoz | **Nincs ellenőrizve.** A futásrekord megad egy `response_id`, de a Responses API-ból való lekérése a tesztünkben 404-es hibát adott |
| Eseményindítók (`github_issue`Teams `custom`) | **Nem futtattuk.** GitHub- vagy Teams-kapcsolatra van szükségük; csak a Learn alapján ismertetjük őket |
| `azd ai routine update`és `create` a következőkkel `--trigger/--at/--time-zone` jelzőkkel | **Élesben nem futtattuk** |

## Tanulási célok

- Magyarázd el, mi a rutin, és mi nem az.
- Válassz eseményindítót (egyszeri, ismétlődő, eseményalapú) és tartsd be a korlátait.
- Írj rutint YAML-fájlként, vagy hozd létre parancssorból vagy Pythonból.
- Olvasd el a futási előzményeket, szüneteltess egy rutint, és **töröld** hogy ne fogyasszon több tokent.

## Előfeltételek

- 1–2. lecke (egy promptügynök) és a hosztolt esethez [4. lecke](../lesson-4-agentdeployment/README.md) és [5. lecke](../lesson-5-hosted-agents-production/README.md).
- Egy Microsoft Foundry-projekt `gpt-5.1` telepítéssel, egy [támogatott régióban](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nem az Egyesült Királyság nyugati régiójában, Svájc nyugati régiójában, Japán nyugati régiójában, az Egyesült Arab Emírségek északi régiójában vagy Norvégia keleti régiójában).
- A projektben a **Foundry-felhasználó** szerepkör (vagy magasabb szintű szerepkör) szükséges.
- Python 3.12+, az Azure CLI (`az login`) és az Azure Developer CLI (`azd`) a routines bővítménnyel: `azd ext install azure.ai.routines`.

> **Költségek.** A rutin továbbra is aktiválódik, és minden aktiválódás futtatja a modellt, amíg nem törlöd. Törölj minden létrehozott rutint. A [Takarítás](#clean-up) szakaszra előre gondolj, ne utólag.

## 1. Mi az a rutin?

A rutin egy tárolt szabály: **egy eseményindító** plusz **egy művelet**. Az eseményindító aktiválódásakor a Foundry meghívja az ügynököt a tárolt bemenettel. A rutin nem:

| Nem ez | Miért |
|-----------|-----|
| Egy [A2A](../lesson-7-multi-agent-a2a/README.md) hívás | Az A2A során az egyik ügynök meghív egy másikat, miközben te vársz. A rutinnak nincs hívója: később maga a platform lesz az. |
| CI-feladat vagy a gépeden futó cron | A Foundryban fut, az ügynök identitásával, akkor is, ha a laptopod ki van kapcsolva. |
| A hosztolt ügynök saját ciklusa | A hosztolt ügynök a hívásakor futtatja a kódodat. A rutin dönti el, *mikor* hívja meg. A kizárólag hosztolt ügynököknél elérhető emlékeztetőeszköz ehelyett lehetővé teszi, hogy az ügynök ütemezze önmagát. |

### Eseményindítók

| Eseményindító `type` | Aktiválódás | Korlátok |
|----------------|-------|--------|
| `schedule` | Ötmezős cron-kifejezés szerint | Legalább 5 perc a futások között (a szolgáltatás elutasítja `*/2 * * * *`); `time_zone` szükséges (IANA- vagy Windows-név) |
| `timer` | Egyszer, ISO 8601-formátumú időpontban, UTC-eltolással | Egyszer fut le; nem ismétlődik |
| `github_issue` | Egy probléma megnyitásakor vagy lezárásakor | GitHub-kapcsolat, tulajdonos, adattár és `issue_event` |
| `custom` (Teams) | Új csatornaüzenet érkezésekor | Teams-kapcsolat és csatornaadatok szükségesek |

### Művelet, bemenet és identitás

- A művelet a `invoke_agent_responses_api` (Responses protokoll) vagy `invoke_agent_invocations_api`. Pontosan az egyik alábbi értékkel add meg a célt: `agent_name` vagy `agent_endpoint_id`. A promptügynökök és a hosztolt ügynökök működnek; a munkafolyamat-ügynökök nem.
- `input` az ügynök által kapott bemenet. Eseményindítóknál ezt az esemény hasznos adatai helyettesítik.
- Alapértelmezés szerint a rutin az **ügynök identitásával**. `authorization.identity: creator` futtatja, de ezt csak a rutin létrehozásakor állíthatod be.
- A sikertelen diszpécserhívásokat újrapróbálja (legfeljebb 5 alkalommal). A futás akkor minősül befejezettnek, amikor az ügynök végpontja 2xx állapotkóddal fogadja a hívást, nem pedig akkor, amikor az ügynök befejezi a munkáját.

### YAML-fájl vagy parancssor?

| Használj | Mikor |
|-----|------|
| YAML-fájlt (`--file`, vagy `manage_routines.py create FILE`) | Áttekinthető, megismételhető, verziókezelés alatt tartható |
| Jelzők (`azd ai routine create --trigger ...`) | Gyors kísérlet |

**Az eszközök mezőnevei eltérnek.** A [`routines/`](../../../lesson-10-routines/routines) a camelCase-neveket használják `azd` elvár (`cronExpression`, `timeZone`, `agentName`). `azd` elutasította snake_case a `--file` a tesztünkben. A REST API és a Python SDK ezt használja: snake_case (`cron_expression`), ezért `manage_routines.py` automatikusan átalakítja neked.

## 2. A célügynök létrehozása

A mintabeli ügynök csak utasításokat tartalmaz: néhány jegyzetből három felsoroláspontos standup-összefoglalót készít. Állítsd be a végpontot, majd hozd létre.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Rutin előzetes ellenőrzése küldés nélkül

`--dry-run` ellenőrzi a fájlt (a cron minimális időközét, az időzónát, az egyetlen eseményindítót és az egyetlen ügynökmezőt) és kiírja az SDK törzsét. Semmi nem jön létre.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Egyszeri futtatás öt perc múlva

`--run-in-minutes` a fájl helyőrző dátumát az aktuális UTC-idő plusz N percre cseréli.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Közvetlenül a létrehozás után, `runs` már egy futást mutat, `Running` állapotban `queued`. Az időpont letelte után ellenőrizd újra: ekkor `Finished` / `completed`lesz, és megjelenik a `attempt_source` `timer_delivery`, egy `response_id` és egy `task_id`. A tesztünkben a futás az eseményindító időpontja után körülbelül egy másodperccel ért véget.

Igény szerint is aktiválhatsz egy rutint ezzel: `dispatch`; a bemenet csak erre a futásra érvényes:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Ütemezett futtatás, majd szüneteltetés

Hozd létre a hétköznapokra szóló rutint, listázd, majd tiltsd le és engedélyezd újra. A letiltott rutin soha nem aktiválódik.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

A két `*.disabled.yaml` fájl rutinokat hoz létre a következőkkel: `enabled: false`: egy pénteki heti összefoglaló, a másik pedig ezt használja: `authorization.identity: creator`. Letiltott állapotban hozd létre őket, olvasd be a fájljaikat ezzel: `show`, és csak akkor engedélyezd őket, ha valóban ezt akarod.

## 6. Ugyanez a `azd`

`azd` ugyanazokat a fájlokat olvassa be. A parancsokhoz projekthelyi végpont kell (`-p`, vagy `azd ai project set`) és bejelentkezett `az` munkamenet. Lassú gépen az első hívás sikertelen lehet bejelentkezési hibával, amíg az Azure CLI tokenje gyorsítótárba nem kerül; futtasd egyszer, majd próbáld újra. `az account get-access-token` egyszer, majd próbáld újra.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

A jelzők gyors kísérletezésre valók, például `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Az eseményindító típusa, a művelet típusa és a diszpécser identitása csak létrehozáskor állítható be; `update` a többi beállítást módosítja. Futtasd ezt: `azd ai routine create --help` a teljes listáért.

## Takarítás

Először töröld a **rutinokat, majd az ügynököt**. A megmaradt rutin továbbra is aktiválódik egy már nem létező ügynöknél, vagy tokeneket fogyaszt, ha az ügynök még létezik. A létre nem hozott nevekre egyszerűen a „not found” üzenet érkezik.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` az ügynök törlése előtt nem mutathat semmit a saját elemeid közül.

## Offline részek tesztelése

A tárház gyökérkönyvtárából: `python -m unittest discover -v -s tests -p test_routines.py`. Nincs szükség Azure-hozzáférésre.

## Hibaelhárítás

| Jelenség | Ok és megoldás |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | A cron időköze 5 percnél rövidebb. Használj `*/5` legalább ekkora időközt. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | A `azd` létrehozási parancsnak egy snake_case fájlt adtál meg. Használj camelCase-neveket, vagy ezzel hozd létre: `manage_routines.py`. |
| `azd` a következő hibával tér vissza: `AzureDeveloperCLICredential: exit status 1` | Lassú `az` tokenlekérés. Futtasd ezt: `az account get-access-token` egyszer, majd próbáld újra. |
| `azd ai routine list` a „No routines found” üzenetet adja | Az 1.0.0-s verzióban tapasztaltuk, miközben a szolgáltatásban voltak rutinok. Használd ezt: `python manage_routines.py list`. |
| Az egyszeri rutin nem aktiválódik | `at` múltbeli időpontra van állítva, nincs UTC-eltolása, vagy a rutin le van tiltva. |
| 404-es hiba egy futás `response_id` | rekordjának lekérésekor. A tesztünkben tapasztaltuk; innen olvasd be a futásrekordot: `runs` helyett. |
| Engedélyhiba | A projekthez Foundry-felhasználói vagy magasabb szintű szerepkörre van szükséged. |

## Következő lépések

- Kövesd nyomon a rutinfutásokat, a költségeket és a hibákat itt: [12. lecke: éles környezet felügyelete](../lesson-12-production-monitoring/README.md).
- Hasonlítsd össze az ügynökök közötti hívásokkal itt: [7. lecke: A2A](../lesson-7-multi-agent-a2a/README.md).

## Források

- [Ügynökök futtatása rutinokkal (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Emlékeztetőeszköz hosztolt ügynökökhöz (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->