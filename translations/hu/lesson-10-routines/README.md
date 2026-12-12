# 10. lecke: Ügynökök futtatása ütemezés vagy esemény alapján rutinokkal (előzetes verzió)

> **Előzetes verzió.** A rutinok és a `azd ai routine` bővítmény előzetes verzióban érhető el, ezért változhat. Ezt a leckét 2026. december 10-én ellenőriztük a Microsoft Learn és az éles szolgáltatás alapján (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Eddig minden ügynökfuttatást te indítottál el. Egy **rutin** arra utasítja a Microsoft Foundryt, hogy egy eseményindító aktiválódásakor hívjon meg egy ügynököt: egy adott időpontban, cron-ütemezés szerint vagy egy esemény beérkezésekor. Ebben a leckében létrehozol egy apró „standup-összefoglaló” ügynököt, elindítod egyszeri és cron-rutinból, megvizsgálod a futtatásokat, majd mindent törölsz.

## Ellenőrzött elemek

| Rész | Állapot |
|------|--------|
| Offline tesztek (`tests/test_routines.py`): YAML-séma, a cron minimális időköze, segédlogika, README-parancsok, azonosítók nélkül | Helyben sikeresek; a CI minden pull requestnél lefuttatja őket |
| Az ügynök és a rutinok létrehozása a Python SDK-val; egy egyszeri rutin és egy `*/5` cron-rutin is aktiválódott és befejeződött; `enable`, `disable`, `dispatch`, `list`, `delete` | Éles futtatás: 2026. december 10. |
| `azd ai routine create --file`, `show`, `delete` | Éles futtatás. `list` „No routines found” üzenetet adott vissza, miközben léteztek rutinok; használd az SDK-t `list` (lásd [Hibaelhárítás](#troubleshooting)) |
| Az ügynök válaszának beolvasása rutinfuttatáshoz | **Nem ellenőrzött.** A futtatási rekord tartalmaz egy `response_id`-t, de a Responses API-ból való lekérése a tesztünkben 404-es hibát adott |
| Eseményindítók (`github_issue`Teams `custom`) | **Nem futtattuk.** GitHub- vagy Teams-kapcsolatra van szükségük; csak a Learn alapján ismertetjük őket |
| `azd ai routine update`és `create` a `--trigger/--at/--time-zone` jelzőkkel | **Élesben nem futtattuk** |

## Tanulási célok

- Magyarázd el, mi a rutin, és mi nem az.
- Válassz eseményindítót (egyszeri, ismétlődő, eseményalapú) és tartsd be a korlátait.
- Írj rutint YAML-fájlként, vagy hozd létre a parancssorból vagy Pythonból.
- Olvasd el a futtatási előzményeket, szüneteltess egy rutint, és **töröld** hogy ne fogyasszon több tokent.

## Előfeltételek

- 1–2. lecke (egy promptalapú ügynök) és hosztolt esetben a [4. lecke](../lesson-4-agentdeployment/README.md) és [5. lecke](../lesson-5-hosted-agents-production/README.md).
- Egy Microsoft Foundry-projekt, amelyhez tartozik egy `gpt-5.1` üzembe helyezés egy [támogatott régióban](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nem az Egyesült Királyság nyugati, Svájc nyugati, Japán nyugati, Egyesült Arab Emírségek északi vagy Norvégia keleti régiójában).
- A projektben a **Foundry User** szerepkör (vagy magasabb) .
- Python 3.12+, az Azure CLI (`az login`) és az Azure Developer CLI (`azd`) a routines bővítménnyel: `azd ext install azure.ai.routines`.

> **Költségek.** Egy rutin folyamatosan aktiválódik, és minden aktiválódás futtatja a modellt, amíg nem törlöd. Törölj minden létrehozott rutint. A [Takarítás](#clean-up) szakasznak először jusson eszedbe, ne utoljára.

## 1. Mi az a rutin?

A rutin egy tárolt szabály: **egy eseményindító** plusz **egy művelet**. Az eseményindító aktiválódásakor a Foundry meghívja az ügynököt a tárolt bemenettel. A rutin nem:

| Nem ez | Miért |
|-----------|-----|
| Egy [A2A](../lesson-7-multi-agent-a2a/README.md) hívás | Az A2A esetében az egyik ügynök meghív egy másikat, miközben te várakozol. A rutinnak nincs hívója: később a platform hívja meg. |
| CI-feladat vagy cron a saját gépeden | A Foundryban fut, az ügynök identitásával, akkor is, ha a laptopod ki van kapcsolva. |
| A hosztolt ügynök saját ciklusa | A hosztolt ügynök a kódodat futtatja, amikor meghívják. A rutin dönti el, *mikor* hívja meg. A csak hosztolt ügynököknél használható emlékeztetőeszközzel ehelyett az ügynök ütemezheti saját magát. |

### Eseményindítók

| Eseményindító `type` | Aktiválódás | Korlátok |
|----------------|-------|--------|
| `schedule` | Ötmezős cron-kifejezés esetén | A futtatások között legalább 5 percnek kell eltelnie (a szolgáltatás elutasítja `*/2 * * * *`); `time_zone` kötelező (IANA- vagy Windows-név) |
| `timer` | Egyszer, ISO 8601 szerinti időpontban, UTC-eltolással | Egyszeri; nem ismétlődik |
| `github_issue` | Amikor egy hibajegyet megnyitnak vagy lezárnak | GitHub-kapcsolatot, tulajdonost, adattárat és `issue_event` |
| `custom` (Teamst) | Új csatornaüzenet érkezésekor | Teams-kapcsolat és csatornaadatok szükségesek |

### Művelet, bemenet és identitás

- A művelet `invoke_agent_responses_api` (Responses-protokoll) vagy `invoke_agent_invocations_api`. A célt pontosan az egyik alábbi értékkel nevezd meg: `agent_name` vagy `agent_endpoint_id`. A promptalapú és a hosztolt ügynökök működnek; a munkafolyamat-ügynökök nem.
- `input` az ügynök által kapott adat. Eseményindítóknál az esemény hasznos adatai helyettesítik ezt.
- Alapértelmezés szerint a rutin az **ügynök identitásával**. `authorization.identity: creator` futtatja, de ezt csak a rutin létrehozásakor állíthatod be.
- A sikertelen kézbesítési kísérleteket újrapróbálja (legfeljebb 5 alkalommal). A futtatás akkor lesz befejezettként megjelölve, amikor az ügynök végpontja 2xx állapotkóddal elfogadja a hívást, nem pedig akkor, amikor az ügynök befejezi a munkáját.

### YAML-fájl vagy parancssor?

| Ezt használd: | Mikor |
|-----|------|
| YAML-fájl (`--file`vagy `manage_routines.py create FILE`) | Áttekinthető, megismételhető, verziókezelés alatt tartható |
| Jelzők (`azd ai routine create --trigger ...`) | Gyors kísérlet |

**Az eszközök mezőnevei eltérnek.** A fájlok a [`routines/`](../../../lesson-10-routines/routines) camelCase neveket használják `azd` ezt várja (`cronExpression`, `timeZone`, `agentName`). `azd` elutasítva snake_case formában `--file` a tesztünkben. A REST API és a Python SDK snake_case (`cron_expression`)-t használ, így a `manage_routines.py` automatikusan átalakítja.

## 2. A célügynök létrehozása

A példában szereplő ügynök csak utasításokat tartalmaz: néhány jegyzetből három felsoroláspontos standup-összefoglalót készít. Állítsd be a végpontot, majd hozd létre az ügynököt.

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

## 3. Rutin előzetes megtekintése küldés nélkül

`--dry-run` érvényesíti a fájlt (a cron minimális időköze, az időzóna, egy eseményindító, egy ügynökmező) és kiírja az SDK törzsét. Nem jön létre semmi.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Egyszeri futtatás öt perc múlva

`--run-in-minutes` a fájl helyőrző dátumát „most plusz N percre” cseréli UTC-ben.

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

Közvetlenül a létrehozás után a `runs` már egy futtatást mutat, `Running` a következő fázisban: `queued`. Futtasd újra az időpont letelte után: ekkor `Finished` / `completed`lesz, a következőkkel: `attempt_source` `timer_delivery`, egy `response_id` és egy `task_id`. A tesztünkben a futtatás körülbelül egy másodperccel az eseményindító időpontja után ért véget.

Igény szerint aktiválj egy rutint a `dispatch`használatával; a bemenet csak erre a futtatásra érvényes:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Ütemezett futtatás, majd szüneteltetés

Hozd létre a hétköznapokra szóló rutint, listázd ki, majd tiltsd le, és engedélyezd újra. A letiltott rutin sosem aktiválódik.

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

A két `*.disabled.yaml` fájl a következőkkel létrehozott rutinokat mutatja: `enabled: false`: egy pénteki heti összefoglaló és egy, amely ezt használja: `authorization.identity: creator`. Letiltott állapotban hozd létre őket, olvasd be a `show`segítségével, és csak akkor engedélyezd őket, ha valóban szükséges.

## 6. Ugyanez a `azd`

`azd` ugyanazokat a fájlokat olvassa be. A parancsokhoz projektvégpont szükséges (`-p`, vagy `azd ai project set`) és egy bejelentkezett `az` munkamenet. Lassú gépen az első hívás bejelentkezési hibával meghiúsulhat, amíg az Azure CLI hozzáférési jogkivonata gyorsítótárba nem kerül; futtasd egyszer, `az account get-access-token` majd próbáld újra.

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

A jelzők gyors kísérletekhez valók, például `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Az eseményindító típusa, a művelet típusa és a kézbesítési identitás csak létrehozáskor állítható be; a `update` a többi beállítást módosítja. Futtasd a `azd ai routine create --help` parancsot a teljes listáért.

## Takarítás

Először töröld a **rutinokat, majd az ügynököt**. A megmaradt rutin továbbra is olyan ügynököt hív, amely már nem létezik, vagy tovább fogyasztja a tokeneket, ha az ügynök még megvan. A létre sem hozott neveknél egyszerűen a „not found” üzenet jelenik meg.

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

`list` az ügynök törlése előtt azt kell mutatnia, hogy nincs semmid.

## Offline részek tesztelése

A tároló gyökérkönyvtárából: `python -m unittest discover -v -s tests -p test_routines.py`. Ehhez nincs szükség Azure-hozzáférésre.

## Hibaelhárítás

| Jelenség | Ok és megoldás |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | A cron időköze 5 percnél rövidebb. Használj `*/5` értéket vagy hosszabbat. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | A `azd` létrehozási parancsnak egy snake_case fájlt adtál meg. Használj camelCase-t, vagy ezzel hozd létre: `manage_routines.py`. |
| `azd` hibaüzenettel meghiúsul `AzureDeveloperCLICredential: exit status 1` | Lassú `az` jogkivonat-lekérés. Futtasd egyszer a `az account get-access-token` parancsot, majd próbáld újra. |
| `azd ai routine list` „No routines found” üzenetet ad | Az 1.0.0-s verzióban tapasztaltuk, miközben a szolgáltatásban voltak rutinok. Használd a `python manage_routines.py list`. |
| Az egyszeri rutin nem aktiválódik | `at` múltbeli időpontra esik, nincs UTC-eltolása, vagy a rutin le van tiltva. |
| 404-es hiba egy futtatás `response_id` | lekérésekor `runs` A tesztünkben tapasztaltuk; helyette olvasd be a futtatási rekordot innen: |
| Engedélyezési hiba | A projekthez Foundry User vagy magasabb szerepkör szükséges. |

## Következő lépések

- A rutinfuttatások, költségek és hibák figyelése itt: [12. lecke: éles környezet felügyelete](../lesson-12-production-monitoring/README.md).
- Ügynökök közötti hívások összehasonlítása itt: [7. lecke: A2A](../lesson-7-multi-agent-a2a/README.md).

## Források

- [Ügynökök futtatása rutinokkal (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Emlékeztetőeszköz hosztolt ügynökökhöz (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->