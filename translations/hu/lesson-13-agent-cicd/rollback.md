# Hosztolt agent visszaállítása

A hosztolt agent verziója nem módosítható, és a verziószámokat soha nem használják fel újra. A visszaállítás ezért egy **útválasztási módosítás**: az agent végpontját az utolsó hibátlan verzióra irányítja. Semmi sem épül újra és nem kerül újbóli telepítésre, a hibás verzió pedig diagnosztikai célokra továbbra is elérhető.

> **Állapot:** ellenőrizve: 2026. december 10-én, az azd 1.40.2 és a `azure.ai.agents` 1.3.1-es bővítménnyel. A hosztolt agentek CI-/CD-folyamatról szóló Learn-útmutató egyes részei **(előzetes verziójúként)**, vannak megjelölve, ezért a parancsok és a kimenetek változhatnak. Ez a műveleti útmutató a [13. leckéhez](README.md).

## Mielőtt elkezdenéd

Három dologra lesz szükséged:

- Az **agent neve** (a `name` szolgáltatás `azure.yaml`) és a **szolgáltatás neve** (a következő alatti kulcs: `services:`). A leckében ezek `dev-onboarding` mindkettőnél ugyanazok. A `azd ai agent` parancsok a szolgáltatás nevét várják. Az azd leáll, és `no azure.ai.agent service named '<agent-name>' found in azure.yaml` üzenetet jelenít meg, ha olyan agentnevet adsz meg, amely eltér a szolgáltatás nevétől. Az alábbi kérések URL-jei az agent nevét használják.
- Az **utolsó hibátlan verzió száma**. A sikertelen futtatás feladatának összefoglalója itt sorolja fel: `Previous version`. A Foundry portálon is megtekintheted.
- Annak a szakasznak az azd-környezete, amelyet javítasz; ezt a következővel hoztad létre: `azd env new` vagy a következővel választottad ki: `azd env select <environment>`, továbbá a projekthez tartozó bejelentkezési adatok.

## 1. Irányítsd a végpontot a hibátlan verzióra

A végpont a legújabb verziót szolgálja ki, kivéve, ha egy verzióválasztó mást ír elő. Adj választót a szolgáltatáshoz a következőben: `azure.yaml`. Használj konkrét verziószámot, egyetlen szabályt és a forgalom 100 százalékát. Az azd nem oldja fel a `${VAR}` hivatkozásokat ebben a blokkban.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Alkalmazd. Ezzel nem jön létre új verzió:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

A folyamat **Az előző verzió visszaállítása** lépése automatikusan ugyanezt teszi, ha az előléptetés utáni lépés sikertelen, és figyelmeztetést jelenít meg. Ez a lépés csak az előző verziót állítja vissza. A jelöltet soha nem törli.

## 2. Ellenőrizd, mit szolgál ki a végpont

Olvasd vissza a választót. A kimenetnek egyetlen, a hibátlan verzióra vonatkozó szabályt kell mutatnia, 100 százalékos forgalommal:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Ezután erősítsd meg egy valódi kéréssel. Küldj egy **munkamenet nélküli kérést** mert a verzióhoz rögzített munkamenet ugyanazt a verziót használja, amíg a hozzá tartozó számítási erőforrás fut. A válasz a következőben nevezi meg a kiszolgáló verziót: `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Végül futtasd újra a smoke teszteseteket ugyanúgy, ahogy a folyamat teszi ([a lecke 2. lépésében](README.md#step-2-replay-the-smoke-cases)). Ezek nem küldenek verziót, így azt az útvonalat tesztelik, amelyet az ügyfeleid használnak.

## 3. Tudd meg, ki használja még a hibás verziót

- **Az új kérések** a végpontot követik, így a frissítés sikeres végrehajtása után már a hibátlan verzióhoz jutnak el.
- **A verzióhoz rögzített munkamenetek** azon futnak tovább. A tétlenségi időkorlát letelte után (alapértelmezés szerint 15 perc) az ilyen munkamenet a végpont verzióján folytatódik.

## 4. Végleges javítás

A végpont újbóli rögzítése csak ideiglenes megoldás. Ha már ismered az okot, a javítást a folyamaton keresztül telepítsd:

1. Állítsd vissza vagy javítsd ki a módosítást a következőn: `main`. A folyamat ezután egy **új** verziót telepít, a produkciót az éppen éles verzióra rögzíti, smoke teszteket futtat a jelöltön, majd jóváhagyás után előlépteti.
2. Ne futtasd újra egy régebbi commit munkafolyamat-futtatását. Az első lépése szándékosan leáll, ha a `main` kód újabb commitot tartalmaz, ezért egy elavult futtatás soha nem írhat felül újabb kiadást.
3. Írd be a verziószámot és az okot a kiadási nyilvántartásba (a lekéréses kérelembe vagy egy issue-ba). A végpont kézi újbóli rögzítése nem kerül a gitbe, mert a folyamat a `azure.yaml` fájlt csak a futtató környezet saját példányában módosítja.

## A hibás verziót csak utólagos takarításként töröld

Egy verzió törlése nem visszaállítás, mert nem módosítja, hogy mit szolgál ki a végpont. Miután a végpont biztonságosan a megfelelő verzióra van rögzítve, és a verzióra már nincs szükség, csak azt a verziót töröld:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

A `--version`nélkül a parancs törli az egész agentet és annak összes verzióját. `--force` lezárja az aktív munkameneteket, és hozzájárulásként kötelező, ha a következővel futtatod: `--no-prompt`.

## Ha az útvonal nem változik

| Tünet | Valószínű ok | Teendő |
| --- | --- | --- |
| `endpoint update` módosítás megerősítését kéri | Az azd egy kompatibilitástörő módosításhoz kér hozzájárulást. `--force` kihagyja a megerősítést. | Olvasd el az üzenetet, majd add meg a következőt: `--force` ha a módosítást valóban végre akarod hajtani. |
| `endpoint show` továbbra is a hibás verziót sorolja fel | A szabály nem lett mentve abba a `azure.yaml` fájlba, amelyet az azd beolvasott. | Ellenőrizd, hogy az agent mappájában vagy-e, és a szolgáltatás neve egyezik-e, majd frissítsd újra. |
| A kérések továbbra is a hibás verzióról érkeznek | A hívó egy ehhez a verzióhoz rögzített munkamenetet használ. | Indíts új munkamenetet, vagy várd meg a tétlenségi időkorlát leteltét. |
| `azd ai agent show` sikertelen | Olyan értékeket olvas be, amelyeket a `azd deploy` ír az azd-környezetbe, ebben a környezetben pedig még nincsenek ilyen értékek. | Használd a következőt: `azd ai agent endpoint show`. Ez új környezetben is működik. |
| A folyamat nem állította vissza a verziót | A hiba az előléptetés előtt történt, így a produkciót nem állították át. | Nincs teendő. Ellenőrzésképpen nézd meg a végpontot. |

## Lásd még

- [13. lecke: Agentek kiadása CI-/CD-vel](README.md)
- [Hosztolt agentek kezelése](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Hosztolt agentek előléptetése produkciós környezetbe az Azure Developer CLI-vel](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->