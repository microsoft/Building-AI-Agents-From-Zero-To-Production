# Hosted agent visszaállítása

A hosted agent verziói nem módosíthatók, a verziószámokat pedig soha nem használják fel újra. A visszaállítás ezért **útválasztási módosítás**: az agent végpontját az utolsó megfelelő verzióra irányítja. Semmi sem épül újra vagy kerül újbóli üzembe helyezésre, a hibás verzió pedig diagnosztikai célból továbbra is elérhető marad.

> **Állapot:** ellenőrizve 2026. december 10-én, az azd 1.40.2-es verziójával és a `azure.ai.agents` 1.3.1-es bővítménnyel. A Learn hosted-agent CI/CD-útmutatásának egyes részei előzetesként vannak megjelölve **(előzetes)**, ezért a parancsok és a kimenet változhatnak. Ez az útmutató a [13. leckéhez](README.md).

## Mielőtt elkezded

Három dologra lesz szükséged:

- Az **agent neve** (a `name` szolgáltatás `azure.yaml`) és a **szolgáltatás neve** (a(z) `services:`). A leckében mindkettőnél ez szerepel: `dev-onboarding` mindkettőnél. A `azd ai agent` parancsok a szolgáltatás nevét várják. Az azd leáll, és a következő hibát jelzi: `no azure.ai.agent service named '<agent-name>' found in azure.yaml` ha olyan agentnevet adsz meg, amely eltér a szolgáltatás nevétől. Az alábbi kérés-URL-ek az agent nevét használják.
- Az **utolsó megfelelő verzió száma**. A sikertelen futtatás feladat-összefoglalója itt sorolja fel: `Previous version`. A Foundry portálon is megtekintheted.
- A javítandó szakaszhoz tartozó azd-környezet, amelyet a következő paranccsal hoztál létre: `azd env new` vagy a következő paranccsal választottál ki: `azd env select <environment>`, valamint a projekthez bejelentkezett hitelesítő adatok.

## 1. Rögzítsd a végpontot a megfelelő verzióra

A végpont a legújabb verziót szolgálja ki, kivéve, ha egy verzióválasztó mást ír elő. Adj hozzá egy választót a szolgáltatáshoz itt: `azure.yaml`. Használj konkrét verziószámot, egyetlen szabályt és a forgalom 100 százalékát. Az azd nem bontja ki a `${VAR}` hivatkozásokat ezen a blokkon belül.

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

Alkalmazd a módosítást. Ezzel nem jön létre új verzió:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

A folyamat **Az előző verzió visszaállítása** lépése automatikusan ugyanezt teszi, ha az előléptetés utáni lépés sikertelen, és figyelmeztetést jelenít meg. Ez a lépés csak az előző verziót állítja vissza. A jelölt verziót soha nem törli.

## 2. Ellenőrizd, mit szolgál ki a végpont

Olvasd vissza a választót. A kimenetnek egyetlen, a megfelelő verzióra vonatkozó, 100 százalékos szabályt kell mutatnia:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Ezután ellenőrizd egy valódi kéréssel. Küldj egy **nélküli** kérést, mert a verzióhoz rögzített munkamenet mindaddig azon a verzión marad, amíg a hozzá tartozó számítási kapacitás fut. A válasz itt nevezi meg a kiszolgáló verziót: `agent_reference.version`:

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

Végül futtasd újra a smoke teszteseteket úgy, ahogy a folyamat teszi: ([a lecke 2. lépése](README.md#step-2-replay-the-smoke-cases)). Ezek nem adnak meg verziót, így azt az útvonalat tesztelik, amelyet az ügyfeleid használnak.

## 3. Tudd meg, ki használja még a hibás verziót

- **Az új kérések** a végpontot követik, így a frissítés sikeres végrehajtása után rögtön a megfelelő verzióhoz jutnak.
- **A verzióhoz rögzített munkamenetek** továbbra is azon futnak. A tétlenségi időkorlát letelte után (alapértelmezés szerint 15 perc) az ilyen munkamenet a végpont verzióján folytatódik.

## 4. Javítsd ki véglegesen

A verzió ismételt rögzítése csak átmeneti megoldás. Miután kiderítetted az okot, a folyamaton keresztül telepítsd a javítást:

1. Vond vissza vagy javítsd ki a módosítást itt: `main`. A folyamat ezután telepít egy **új** verziót, az éles környezetet az éppen aktív verzióra rögzíti, smoke tesztekkel ellenőrzi a jelöltet, majd jóváhagyás után előlépteti.
2. Ne futtasd újra egy régebbi véglegesítés munkafolyamatát. Az első lépése szándékosan leáll, ha a `main` helyen újabb véglegesítés található, így egy elavult futtatás soha nem írhat felül egy újabb kiadást.
3. Írd be a verziószámot és az okot a kiadási nyilvántartásba (a lekéréses kérelembe vagy egy hibajegybe). A verzió kézi újbóli rögzítése nem kerül be a gitbe, mert a folyamat a `azure.yaml` futtató saját példányában szerkeszt.

## A hibás verziót csak takarításként töröld

Egy verzió törlése nem jelent visszaállítást, mert nem változtatja meg, hogy mit szolgál ki a végpont. Miután biztonságosan rögzítetted a végpontot, és már nincs szükség a verzióra, csak azt a verziót töröld:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

A `--version`nélkül a parancs a teljes agentet és annak összes verzióját törli. `--force` lezárja az aktív munkameneteket, és beleegyezésként szükséges, ha a következővel futtatod: `--no-prompt`.

## Ha nem változik az útvonal

| Tünet | Valószínű ok | Teendő |
| --- | --- | --- |
| `endpoint update` megerősítést kér egy módosításhoz | az azd beleegyezést kér egy kompatibilitástörő módosításhoz. `--force` kihagyja a megerősítést. | Olvasd el az üzenetet, majd add meg a következőt: `--force` ha valóban ezt a módosítást szeretnéd. |
| `endpoint show` továbbra is a hibás verziót sorolja fel | A szabály nem lett elmentve abba a `azure.yaml` amit az azd beolvasott. | Ellenőrizd, hogy az agent mappájában vagy-e, és hogy a szolgáltatás neve egyezik-e, majd frissítsd újra. |
| A kérések továbbra is a hibás verzióból érkeznek | A hívó fél az adott verzióhoz rögzített munkamenetet használ. | Indíts új munkamenetet, vagy várd meg a tétlenségi időkorlátot. |
| `azd ai agent show` meghiúsul | Olyan értékeket olvas be, amelyeket a `azd deploy` ír az azd-környezetbe, ebben a környezetben pedig még nincsenek ilyen értékek. | Használd ezt: `azd ai agent endpoint show`. Ez új környezetben is működik. |
| A folyamat nem állította vissza a verziót | A hiba az előléptetés előtt történt, így az éles környezetet soha nem állították át. | Nincs teendő. A biztonság kedvéért ellenőrizd a végpontot. |

## Lásd még

- [13. lecke: Agentek szállítása CI/CD-vel/CD](README.md)
- [Hosted agentek kezelése](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Hosted agentek előléptetése éles környezetbe az Azure Developer CLI használatával](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->