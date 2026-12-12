# 13. lecke: Ügynökök szállítása CI/CD-vel/CI

A 4. és 5. leckében kézzel telepítetted a Developer Onboarding ügynököt a következővel: `azd deploy`. Ez megfelelő az első kiadáshoz. A tizediknél már nem: senki sem emlékszik, melyik verzió van élesben, senki sem futtatja újra az ellenőrzéseket, és egy rossz promptmódosítás eljut a felhasználókhoz, mielőtt bárki elolvasná.

Ebben a leckében folyamatot állítasz be ugyanehhez az ügynökhöz. Minden pull requestet kiértékelünk. Minden összevonás után készül egy build, lefutnak a tesztek, megtörténik az éles előtti környezetbe telepítés és a smoke teszt, majd csak emberi jóváhagyás után kerül sor az éles környezetbe való előléptetésre. Két azonnal használható GitHub Actions-munkafolyamatot, egy laptopon újra lefuttatható smoke tesztfájlt, egy kis kiértékelést és egy visszaállítási útmutatót kapsz.

> **Állapot:** ellenőrizve: 2026. december 10. A `azd ai eval` parancsbővítmény (bővítmény `azure.ai.evaluations` 1.0.0-beta.2) és a `microsoft/ai-agent-evals` GitHub Action **béta**, és a Learn CI/CD-útmutató egyes, hosztolt ügynökökre vonatkozó részei **(előzetes verzióként)**. vannak megjelölve. A parancsok és a kimenet változhatnak. A Learn-oldalak itt találhatók: [Források](#sources).

> **Mi lett ellenőrizve:** az offline tesztek a `tests/test_agent_cicd.py` és a `actionlint` mindkét munkafolyamat-sablont ellenőrzik. A munkafolyamatok által futtatott parancsokat kézzel újra lefuttattuk egy eldobható Microsoft Foundry-projekten, az azd 1.40.2-es verziójával és a `azure.ai.agents` 1.3.1. **Nem futtattunk GitHub által hosztolt munkafolyamatot, és a `azd pipeline config` nem lett futtatva.** A teljes lista itt található: [Mi lett ellenőrizve](#what-is-validated).

## Tanulási célok

A lecke után képes leszel:

- Elmagyarázni, miben különbözik egy ügynök szállítása egy hagyományos alkalmazás szállításától.
- Jelszó nélküli GitHub–Azure-bejelentkezést beállítani (OIDC), és pontosan tudni, mit `azd pipeline config` hoz létre.
- A pull requesteket egy kiértékelési megfelelési arányhoz kötni a következővel: `azd ai eval`.
- Éles előtti környezetbe telepíteni, smoke tesztet futtatni, majd jóváhagyás után éles környezetbe előléptetni, anélkül hogy teszteletlen verzióra irányítanád a forgalmat.
- Visszaállítani úgy, hogy a végpontot egy ismerten jól működő verzióra állítod.
- A folyamat költségét alacsonyan tartani, biztonságossá tenni a forkokból érkező pull requestek kezelését, és védekezni az ellátásilánc-támadások ellen.

## Előfeltételek

| Szükséged lesz a következőkre: | Miért |
| --- | --- |
| A 4. lecke hosztolt ügynöke, legalább egyszer telepítve | A folyamat ezt telepíti: `lesson-4-agentdeployment/hosted-agent`. |
| [3. lecke](../lesson-3-agent-evals/README.md) (kiértékelések) | A kapu a bíró által pontozott kiértékelők ötletét használja újra. |
| Egy általad felügyelhető GitHub-adattárra, környezetekkel | A környezetek tárolják a jóváhagyásokat és a szakaszonkénti változókat. A GitHub Free csomagban a környezetek csak nyilvános adattárakhoz érhetők el. |
| Azure Developer CLI (`azd`) 1.40.2 vagy újabb verzió | A sablonok az 1.40.2-es verziót rögzítik. |
| A `azure.ai.agents` bővítmény (1.3.1) | Telepítsd ezzel: `azd extension install azure.ai.agents --version 1.3.1`. |
| A `azure.ai.evaluations` bővítmény (**béta**, 1.0.0-beta.2) | Telepítsd ezzel: `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. A `microsoft.foundry` bővítménycsomag nem tartalmazza, ezért külön telepítsd. |
| Python 3.13 | A 4. lecke ügynökének tesztjei a CI-ben a 3.13-as verzióval futnak. |
| GitHub CLI (`gh`) | Beállítja a változókat, és ellenőrzi a műveletek rögzített verzióit. |
| `jq` és `yq` (nem kötelező) | A munkafolyamat lépéseit futtasd újra a gépeden. A sablonok a GitHub által hosztolt futtatókon már rendelkezésre álló példányokat használják. |
| Jogosultság Microsoft Entra-appregisztráció létrehozására és szerepkörök hozzárendelésére a Foundry-projekten | Az OIDC-hez szükség van egy, a folyamathoz tartozó identitásra. Ha nem rendelkezel a szükséges jogosultsággal, kérj meg egy rendszergazdát. |

A sablonok a modelltelepítés nevét a `MODEL_DEPLOYMENT` változóból olvassák be, a kurzus pedig a következőt használja `gpt-5.1` csevegéshez és a kiértékelés bírájaként. A modellek közzétett ütemezés szerint vonulnak ki, ezért ellenőrizd a [modellek kivezetési ütemtervét](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) mielőtt olyan telepítést választasz egy hónapokig futó folyamathoz.

## Miben különbözik az ügynökök szállítása az alkalmazások szállításától

Az ügynökfolyamat ugyanazokból a szakaszokból áll, mint bármely másik: build, teszt, telepítés, kiadás. Az változik, hogy az egyes szakaszok mit garantálhatnak.

| Szempont | Hagyományos alkalmazásfolyamat | Ügynökfolyamat |
| --- | --- | --- |
| Mit jelent a sikeres teszt | Ugyanaz a bemenet, ugyanaz a kimenet. Az egyenlőséget ellenőrzöd. | Ugyanazt a promptot minden alkalommal másképp fogalmazza meg. **A smoke tesztesetek** laza, kis- és nagybetűket figyelmen kívül hagyó részsztringeket ellenőriznek annak igazolására, hogy az ügynök működik és a hatókörén belül marad. Egy **kiértékelés** a minőséget pontozza: egy bírómodell egy adathalmazon értékeli a válaszokat, a kapu pedig megfelelési arányt vizsgál, nem azt, hogy „minden zöld”. |
| Mi változik commit nélkül | Szinte semmi: a függőségek rögzítettek. | A modelltelepítés (verziói kivezetésre kerülnek, a kvóta változhat), változhatnak az eszközvégpontok és a vektortár tartalma is. Ugyanaz a commit a jövő héten másképp viselkedhet, ezért ütemezetten is futtass ellenőrzéseket ([12. lecke](../lesson-12-production-monitoring/README.md)). |
| Telepítés vagy kiadás | A telepítés egyben a kiadás is. | `azd deploy` új, megváltoztathatatlan ügynökverziót hoz létre **verziót**. Az ügynök végpontja a legújabb verziót szolgálja ki, hacsak nem rögzítesz egy adott verziót. A kiadás egy útválasztási módosítás, ezért előbb rögzítsd az éles verziót. |
| Visszaállítás | Telepítsd újra a régi buildet. | Irányítsd a végpontot egy korábbi verzióra. A verziók addig megmaradnak, amíg nem törlöd őket, a verziószámokat pedig soha nem használja fel újra a rendszer. |
| Identitások | Egyetlen telepítési identitás. | A folyamat identitása telepít. Minden ügynök saját identitása hívja meg futásidőben a modelleket és eszközöket. Mindegyiknek csak a szükséges szerepköröket add meg. |
| Környezetek | Gyakran egyetlen alkalmazás több hellyel. | A Learn környezetenként egy Foundry-projektet javasol. |
| Egy tesztfuttatás költsége | CPU-percek. | Modell-tokenek is. A lecke újrafuttatásakor az ötsoros kiértékelés körülbelül 10–12 ezer bírói tokent használt, és nagyjából egy percig tartott. |

## Mi található ebben a leckében

| Útvonal | Tartalom |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push ide: `main`: build és teszt, telepítés az éles előtti környezetbe, smoke teszt, majd jóváhagyás után előléptetés az éles környezetbe. |
| `workflows/evaluate-agent.yml` | Pull requestkapu: offline ellenőrzések mindenki számára, élő kiértékelés az ugyanabból az adattárból érkező pull requestekhez. |
| `smoke-cases.json` | Öt újrafuttatható smoke teszteset, a kurzus smoke munkafolyamatának megfelelő formátumban. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | A kiértékelés definíciója és ötsoros adathalmaza. |
| `evals/evidence.jq` | Engedélyezési listából állítja össze a bizonyítékokat tartalmazó csomagot, így az ügynök válaszai soha nem hagyják el a futtatási környezetet. |
| `rollback.md` | A visszaállítási útmutató. |

A munkafolyamatok ebben a mappában találhatók, nem a `.github/workflows/`mappában, ezért soha nem futnak a kurzus adattárában. Használatukhoz másold őket a saját adattáradba ([5. lépés](#step-5-copy-and-adapt-the-templates)).

## A folyamat áttekintése

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Kapuzás | Hol | Mikor állítja le a folyamatot |
| --- | --- | --- |
| Egységtesztek | `build-test`, `offline-checks` | Bármelyik ügynökteszt hibát jelez, vagy az ügynöknek nincsenek tesztjei. |
| `azd ai agent doctor --local-only` | `build-test` | A projektdefiníció vagy a csomagolási fájlok hibásak. Nincs Azure-bejelentkezés. |
| Smoke tesztesetek | `deploy-staging`, `promote-production` | Egy telepített verzió nem válaszol, vagy kilép a szerepköréből. |
| A kiértékelés megfelelési aránya | `live-eval` | A sorok kevesebb mint 80 százaléka felel meg. |
| Környezeti jóváhagyás | `evaluation`, `production` | Egy kötelező jóváhagyó még nem hagyta jóvá. |
| Kiszolgált verzió ellenőrzése | `promote-production` | A végpont nem azt a verziót szolgálja ki, amelyet éppen előléptettél. |

## 1. lépés: Futtasd az ellenőrzéseket a saját gépeden

Futtasd azt, amit a `build-test` feladat futtat, hogy egy piros folyamat ne érjen váratlanul.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Ezután futtasd az offline projektellenőrzést. Ehhez nem kell bejelentkezni: a Foundry-projekt helyett helyőrző értékeket használ.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

A parancs 0-val tér vissza, ha legalább egy ellenőrzés sikeres volt, és egyik sem hibázott; 1-gyel, ha bármelyik ellenőrzés hibázott; 2-vel pedig, ha az összes ellenőrzés kimaradt. `azd env new` az új környezetet teszi alapértelmezetté, ezért a befejezés után töröld a `.azure/offline` mappát, majd futtasd a `azd env select <your-environment>` parancsot, hogy visszatérj a saját környezetedhez.

## 2. lépés: Futtasd újra a smoke teszteseteket

`smoke-cases.json` formátuma megegyezik a kurzus smoke munkafolyamata által használt fájléval. Minden teszteset egy promptot küld az ügynök Responses-végpontjára, majd ellenőrzi a választ:

| Ellenőrzés | Jelentés |
| --- | --- |
| `status` | A HTTP-állapotkódnak egyeznie kell. |
| `contains_any` | A szavak közül legalább az egyiknek szerepelnie kell. |
| `contains_all` | Minden szónak szerepelnie kell. |
| `contains_none` | Egyik szó sem szerepelhet. |

Az egyezésvizsgálat nem tesz különbséget kis- és nagybetűk között, így elviseli, ha az ügynök másképp fogalmazza meg a választ. `save_response_id_as` és `use_previous_response_id` két fordulót láncol össze, így ellenőrzi a `threading-turn-2` az ügynök emlékszik arra, amit mondtál.

Legyen kevés és olcsó a smoke teszteset. Ezek bizonyítják, hogy az ügynök működik és a hatókörén belül marad. A minőséget a kiértékelés bírálja el.

A folyamat ezeket az eseteket a következővel futtatja: `JFolberth/ai-smoketest` művelet. Ugyanezt a futtató szkriptet a laptopodról is elindíthatod, azonos commitra rögzítve. Először telepítsd az ügynököt, és olvasd ki az általa létrehozott verziót:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

A `show` kimenet azonosítókat is tartalmaz, ezért csak a szükséges mezőket olvasd ki: `name`, `version` és `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Cseréld le a `--agent-version 1` helyére a verziót, amelyet `show` jelentett. Hagyd el a jelzőt, ha a végpont által kiszolgált verziót szeretnéd tesztelni. Állítsd a `FOUNDRY_PROJECT_ENDPOINT` értékét erre: `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Töröld a `smoke-tests.py` mappát, amikor végeztél. Ez egy letöltött példány, nem része a leckének.

## 3. lépés: Jelentkeztesd be a GitHubot az Azure-ba titok nélkül

OpenID Connect (Az OIDC) lehetővé teszi, hogy egy munkafolyamat egy rövid élettartamú GitHub-jogkivonatot Azure-jogkivonatra cseréljen. Nem kell jelszót tárolnod. Az Azure egy **összevont hitelesítő adatban** bízik meg, amely kimondja: az ebből az adattárból, ezzel a tárggyal érkező tokenek ezzel az alkalmazással működhetnek. A `azure/login` művelet végzi el a cserét. `azd config set auth.useAzCliAuth true` majd ráveszi az azd-t, hogy ugyanazt az Azure CLI-munkamenetet használja.

Az identitás létrehozására két lehetőséged van:

| | `azd pipeline config` | Kézi (portál vagy `az`) |
| --- | --- | --- |
| Ráfordítás | Egy interaktív parancs. | Több lépés. |
| Szerepkörök | Alapértelmezés szerint Contributor és User Access Administrator szerepkört ad. `--principal-role` módosítja a szerepköröket. | Te adod meg a Learn által felsoroltakat: **Foundry User** és **Contributor** a Foundry-projekten. |
| Összevont hitelesítő adatok | Csak ágakhoz és pull requestekhez tartozó tárgyak. | Egy minden használt tárgyhoz, beleértve a környezeteket is. |
| Változók | Adattári változókat ír be. | Te írod be őket. |
| Ideális | tanuláshoz, teszt-előfizetésben. | megosztott és éles előfizetésekhez. |

### Amit a `azd pipeline config` végez,

`azd pipeline config` interaktív. Nem futtatható a `--no-prompt`használatával, még akkor sem, ha az azd önállóan bekapcsolja a CI-ben a prompt nélküli módot. Mivel módosítja a bérlőt, ez a lecke **nem** futtatta. Az alábbi leírás a parancs súgójából és az azd 1.40.2-es verziójának forráskódjából származik.

```bash
azd pipeline config
```

A parancs:

1. Létrehoz vagy újra felhasznál egy (`--principal-id`, `--principal-name`)Microsoft Entra-appregisztrációt és szolgáltatásnevet.
2. Szerepköröket rendel hozzá. Alapértelmezés szerint Contributor és User Access Administrator szerepkört ad az előfizetésen, ami jóval több annál, mint amire egy telepítési folyamatnak szüksége van.
3. Összevont hitelesítő adatokat ad hozzá a következő kibocsátóval: `https://token.actions.githubusercontent.com` és a következő célközönséggel: `api://AzureADTokenExchange`. A tárgyak: `repo:<owner>/<repo>:pull_request`, az aktuális ág és `main`.
4. Beállítja az adattári **változókat**, , nem titkokat: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` és `AZURE_CLIENT_ID`. Ezek az azonosítók nem hitelesítő adatok. Titkok csak innen származhatnak: `pipeline.secrets` a következőben `azure.yaml`.
5. Hozzáad egy kezdő `.github/workflows/azure-dev.yml` fájlt, ha az adattárban még nincs ilyen. Nincs verzióra rögzítve, és legfelső szintű `id-token: write`részt tartalmaz, ezért inkább ennek a leckének a sablonjait használd.

Ez **nem** hoz létre GitHub-környezetekhez használható összevont hitelesítő adatokat. Ha régebbi azd-verziót használtál, és a Bicep- vagy Terraform-paramétereid idézőjeleket, fordított perjeleket vagy sortöréseket tartalmaznak, az azd 1.40.2-re frissítés után futtasd újra, mert a kiadás megváltoztatta ezen értékek tárolási módját (lásd a kiadási megjegyzéseket itt: [Források](#sources)).

Ne használd a `--auth-type client-credentials` értéket ehhez a folyamathoz. Hosszan érvényes titkot hoz létre, éppen azt, amit az OIDC elkerül.

### Környezeti hitelesítő adatok hozzáadása

Az a feladat, amely deklarálja a `environment:` értéket, az OIDC-tárgyat kapja meg `repo:<owner>/<repo>:environment:<name>`. A sablonok mindhárom környezetéhez saját összevont hitelesítő adat szükséges:

| Feladat | Környezet | Tárgy |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Mentsd ezt ide: `credential-production.json`, majd ismételd meg a másik kettőnél is, a saját nevükkel és tárgyukkal. Ezt a lépést a lecke során nem hajtottuk végre:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Ezután add meg az identitásnak a Learn által a kód telepítéséhez felsorolt szerepköröket: **Foundry-felhasználó** és **Közreműködő**, a célként megadott Foundry-projekten. A hozzárendelés hatóköre a projekt legyen, ne az előfizetés. A tárolóalapú telepítésekhez további Azure Container Registry-szerepkörök szükségesek. Használj külön Foundry-projektet, és lehetőleg külön identitást az éles környezethez.

## 4. lépés: Környezetek és változók létrehozása

Hozd létre a környezeteket itt: **Beállítások** > **Környezetek**:

| Környezet | Használja | Védelem |
| --- | --- | --- |
| `evaluation` | A lekéréses kérelem élő kiértékelése | Kötelező jóváhagyók. Az ugyanabban a tárolóban lévő lekéréses kérelem módosíthatja a munkafolyamat-fájlt, ezért ez a jóváhagyás akadályozza meg, hogy az át nem vizsgált kód eljusson az Azure-ba. |
| `staging` | Telepítés az előkészítési környezetbe | Telepítési ágak: `main` csak. |
| `production` | Előléptetés éles környezetbe | Kötelező jóváhagyók (legfeljebb hat), **Saját módosítás jóváhagyásának megakadályozása**, telepítési ágak: `main` csak. |

Egy feladat `environment:` határozza meg, hogy melyik környezet változóit és titkait olvassa be, a környezeti titkok pedig csak a jóváhagyások teljesülése után válnak elérhetővé a feladat számára. Ezért olvassák be a sablonok az egyes környezetekből a Foundry-értékeket. Az egyetlen kivétel a `AGENT_EVAL_ENABLED`: a `live-eval` feladat `if:` értékelése még azelőtt történik, hogy a környezet ismertté válna, ezért ennek a kapcsolónak **tárolói** változónak kell lennie.

Add hozzá ezeket a változókat **mindegyik** környezethez, az adott környezet saját értékeivel. Használd a `gh variable set` parancsot vagy a beállítások oldalát:

| Név | Érték |
| --- | --- |
| `AZURE_CLIENT_ID` | Az alkalmazásregisztráció alkalmazásának (ügyfél-) azonosítója. |
| `AZURE_TENANT_ID` | Az Entra-bérlőd azonosítója. |
| `AZURE_SUBSCRIPTION_ID` | Az előfizetés, amelyben a Foundry-projekt található. |
| `AZURE_LOCATION` | A projekt régiója, például `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | A projekt Azure-erőforrás-azonosítója, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | A projekt modelltelepítésének neve, például `gpt-5.1`. |
| `VECTOR_STORE_ID` | Az a vektortár, amelyben a 4. lecke ügynöke keres. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Ezután kapcsold be az élő kiértékelést. Kikapcsolt állapotban marad, amíg be nem állítod ezt a tárolói változót:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Titkok vagy változók?

| Érték | Tárold így: | Miért? |
| --- | --- | --- |
| Ügyfél-, bérlő- és előfizetés-azonosítók | Változó (vagy környezeti titok, ha ezt részesíti előnyben a szervezeted) | Az identitást azonosítják. Nem hitelesítő adatok: a bejelentkezésre jogosultak körét az összevont hitelesítő adat tárgya határozza meg. A sablonok ezt olvassák be: `secrets.X || vars.X`, ezért bármelyik megoldás megfelelő. |
| Foundry-végpont, projektazonosító, modellnév | Változó | Konfiguráció. |
| Jelszavak, kulcsok, ügyféltitkok | Sehol. | Az OIDC megszünteti ezek szükségességét. Ha mégis hozzáadsz egyet, tárold környezeti titokként, és soha ne írasd ki. |

## 5. lépés: A sablonok másolása és testreszabása

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Módosítsd ezeket feltöltés előtt:

| Hol | Mit |
| --- | --- |
| `env:` minden fájl tetején | `AGENT_DIR`, `SERVICE` (a szolgáltatás nevét itt: `azure.yaml`), `SMOKE_CASES`, valamint a rögzített verziókat. |
| `paths:` szűrők | A szűrők nem tudják beolvasni a `env`értékét, ezért a szó szerinti elérési utakat is módosítsd. |
| `PASS_RATE`, `MAX_ROWS` | A kapu küszöbértéke és az adathalmaz méretkorlátja itt található: `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` és a saját adathalmazod. |

A sablonokban minden művelet teljes commit SHA-val van rögzítve, a verzió pedig záró megjegyzésben szerepel. Ellenőrizd magad az egyes rögzítéseket. A parancs kiírja azt a commitot, amelyre a címke mutat:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

A következőhöz: `actions/checkout` itt: `v7.0.1` a kimenet `3d3c42e5aac5ba805825da76410c181273ba90b1`értéket adja, amely a sablonokban szerepel.

## A telepítési munkafolyamat működése

`deploy-hosted-agent.yml` push esetén fut le a következőre: `main` amely módosítja az ügynököt, a füstteszteseteket vagy a munkafolyamatot, továbbá igény szerint is. A legfelső szintű `permissions` üres. Minden feladat csak ahhoz kér hozzáférést, amire szüksége van, és csak a két telepítési feladat kap `id-token: write`.

### Összeállítás és tesztelés

`build-test` nem fér hozzá az Azure-hoz. Telepíti az ügynök függőségeit, futtatja az egységteszteket (és akkor is hibát jelez, ha nincsenek, mert tesztek nélkül semmit sem ellenőriz a folyamat), ellenőrzi `smoke-cases.json` a `jq`majd futtatja `azd ai agent doctor --local-only` helyőrző értékekkel.

### Telepítés az előkészítési környezetbe

`deploy-staging` a `staging` környezetben fut, egyszerre csak egy példányban (`cancel-in-progress: false`, így az újabb futás várakozik ahelyett, hogy félbeszakítana egy telepítést). OIDC-vel jelentkezik be, majd:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` új futtatón fut, ezért a munkafolyamat beállítja az ügynök összes `azure.yaml` értékét: a bérlőt, a projekt végpontját és azonosítóját, a modelltelepítést és a vektortárat. A munkafolyamat kiírja a `show` kimenetét egy fájlba itt: `$RUNNER_TEMP` és csak a verziót, valamint az állapotot írja ki. Az állapotnak ennek kell lennie: `active`. Ezután a füsttesztesetek pontosan ezen a verzión futnak.

A telepítés előtt a munkafolyamat ellenőrzi, hogy a `azure.yaml` szerepel-e az ügynök `.agentignore`listájában. Az azd csomagolja `azure.yaml` a kódot, hacsak ki nem zárod, az éles környezetet kezelő feladat pedig módosítja a következőt: `azure.yaml` a futtató munkaterületén. Kizárás nélkül egy útválasztási módosítás megváltoztatná a csomagot, és új verziót hozna létre.

### Előléptetés éles környezetbe

`promote-production` jóváhagyóra vár. A jóváhagyó órákkal a push után is jóváhagyhat, ezért a feladat egy ellenőrzéssel indul: ha a `main` újabb commitot tartalmaz annál, mint amit ez a futás összeállított, leáll. Inkább az újabb futást hagyd jóvá. Ezután:

1. **Keresd meg, hogy jelenleg melyik verziót szolgálja ki az éles környezet.** Egy új futtatón nincs az ügynökhöz tartozó azd-állapot, ezért a feladat a Foundry REST API-tól kérdezi meg, hogy a végpont melyik verziót szolgálja ki. A 404-es válasz azt jelenti, hogy ez az első kiadás.
2. **Rögzítsd az éles környezetet erre a verzióra.** A végpont a legújabb verziót követi, kivéve, ha egy verzióválasztó mást ír elő, az `azd deploy` pedig ezt a választót alkalmazza itt: `azure.yaml`. Ezért a feladat 100 százalékos szabályt ír az aktuális verzióhoz a következőbe: `azure.yaml`, majd futtatja a `azd ai agent endpoint update "$SERVICE" --force --no-prompt` parancsot, és ellenőrzi az eredményt ezzel: `azd ai agent endpoint show "$SERVICE" -o json`. Nem jön létre új verzió.
3. **Telepítsd a jelöltet.** `azd deploy --no-prompt` létrehozza az új verziót. Az éles környezet továbbra is a rögzített verziót szolgálja ki.
4. **Teszteld a jelöltet füstteszttel** verzióhoz rögzített munkameneten keresztül. A rögzített munkamenet a számítás futása alatt végig a jelöltet használja. A tétlenségi időkorlát letelte után (alapértelmezés szerint 15 perc) a végpont verzióján folytatódik.
5. **Léptesd elő.** Írj 100 százalékos szabályt a jelölt verzióhoz, majd futtasd újra a `endpoint update` parancsot.
6. **Ellenőrizd.** Egy új kérésnek, munkamenet nélkül, az előléptetett verzióból kell érkeznie. A válasz itt jelenti a verziót: `agent_reference.version`.
7. **Ismételd meg a füsttesztet úgy, ahogy az ügyfelek látják**, verzió megadása nélkül.
8. **Vond vissza, ha hiba történik.** Ha az előléptetés utáni bármelyik lépés meghiúsul, a feladat ismét az előző verzióra rögzíti a végpontot. A jelöltet soha nem törli. Lásd: [rollback.md](rollback.md).

Három részlet fontos, és a lecke során végzett ismételt futtatás mindhármat igazolta:

- A választó literális érték. Az azd nem bontja ki a `${VAR}` értéket ezen belül: `agentEndpoint`, ezért a feladat a fájlt a futtató munkaterületén módosítja. A módosítás soha nem kerül commitba.
- A választó egyetlen, 100 százalékos szabályt fogad el. A két szabályra osztott változatot HTTP 400-as hibával utasította el, ezért a sablonok az összes forgalmat egyetlen verzióra irányítják.
- Az első kiadást nem lehet kapuval védeni. Nincs olyan verzió, amelyre rögzíthetnénk, az alapértelmezett választó pedig a legújabb verziót szolgálja ki. A jóváhagyás és az előkészítési környezetben futó füstteszt így is védelmet nyújt.

## 6. lépés: Lekéréses kérelmek ellenőrzése kiértékeléssel

`evaluate-agent.yml` két feladatból áll.

**`offline-checks`** minden lekéréses kérelemnél lefut, a külső tárolókból érkezőknél is. Futtatja az ügynök tesztjeit, ellenőrzi a füstteszteseteket, megnézi, hogy a kiértékelés definíciója egy ügynökcélt és legalább egy kiértékelőt tartalmaz-e, és hibát jelez, ha az adathalmaz üres, van benne olyan sor, amelyből hiányzik egy `query`érték, vagy több mint `MAX_ROWS` sort tartalmaz. Nem használ fel tokeneket.

**`live-eval`** csak akkor fut le, ha mindegyik feltétel teljesül: a tároló változója `AGENT_EVAL_ENABLED` be van `true`állítva, a lekéréses kérelem ugyanabból a tárolóból érkezik, nem piszkozat, és a szerzője nem Dependabot. A külső tárolókból érkező és a Dependabot által létrehozott lekéréses kérelmek nem kapnak titkokat vagy OIDC-jogkivonatot, így soha nem jutnak el hozzá. A feladat:

1. a lekéréses kérelem kódját egy **ideiglenes ügynökként** nevű szolgáltatásban telepíti `<agent>-pr<number>-<run id>`, azzal, hogy új nevet ad a szolgáltatásnak a következő futtatón lévő másolatában: `azure.yaml`. Minden lekéréses kérelem a saját kódját teszteli, és soha nem érinti a valódi ügynököt.
2. Füstteszteli az ideiglenes ügynököt. Öt olcsó kérés bizonyítja, hogy a telepítés működik, mielőtt a kiértékelés bírói tokeneket használna fel.
3. Egyedi neven regisztrálja a kiértékelést az adott futáshoz, elindítja, majd megvárja:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Létrehoz egy **bizonyítékot tartalmazó** artefaktumot ezzel: `evals/evidence.jq`, összefoglaló táblázatot ír a feladathoz, és hibásnak jelöli az ellenőrzést, ha a kapu sikertelen.
5. Hiba vagy megszakítás esetén is mindig törli a kiértékelést és az ideiglenes ügynököt:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### A sikerességi arány működése

`--fail-on "pass-rate=0.8"` a sikeres sorok számát elosztja az összes sor számával. A sikertelen, hibás és kihagyott sorok egyaránt rontják a futás eredményét, így egy hibás sor ugyanannyit számít, mint egy rossz válasz.

A definíció itt: `evals/azure.eval.yaml` a beépített `builtin.relevance` kiértékelőt használja, amely 1-től 5-ig pontozza a válaszokat. Egy sor akkor sikeres, ha az eléri a kiértékelő küszöbértékét, amely alapértelmezés szerint 3, hacsak nem állítod be a következőt: `initializationParameters.threshold`. Az ismételt futtatás igazolta, hogy a kiértékelőnkénti küszöbérték érvényesül. A bírói modell innen származik: `MODEL_DEPLOYMENT`, ezért a futáshoz nincs szükség másik telepítésre.

Az ismételt futtatás során két részlet időveszteséget okozott:

- **Rendeld hozzá a választ a következőhöz: `{{sample.output_text}}`.** Az alapértelmezett leképezés a következőt küldi: `sample.output_items`, ami hibát okoz azoknál a soroknál, amelyekben az ügynök a hosztolt MCP-eszközt hívta meg. A hibás sorok rontják a sikerességi arányt.
- **Az első futtatásnál a kiértékelés nevét használd, ne az azonosítóját.** `azd ai eval run start` szüksége van erre: `--eval <name>` és erre: `--path`. Egy új futtató `create` minden alkalommal új kiértékelési csoportot hoz létre, ezért kap minden futás saját nevet, és ezért törli azt.

### Kilépési kódok

A Learn szerint a parancs 1-es kóddal lép ki minőségi hiányosság és működési hiba esetén is. Az ismételt futtatásban az azd 1.40.2 és a `azure.ai.evaluations` 1.0.0-beta.2 verzióval a minőségi hiányosság kimeneti kódja **2** volt, **1** pedig a működési hibáé. A munkafolyamat minden nem nulla kilépési kódot hibának tekint, ezért nem függ a két eset közötti különbségtől. A saját szkriptedben is járj el így.

### Mit tartalmaz a bizonyíték

A nyers export tartalmazza az ügynök teljes válaszait, egy jelentésre mutató hivatkozást és egy felhasználónevet, ezért a munkafolyamat soha nem tölti fel&#46; `evals/evidence.jq` csak az engedélyezőlistán szereplő adatokat másolja át&#58; a kapubeállításokat, a futás állapotát és a darabszámokat, a tokenhasználatot, valamint soronként a lekérdezést, az ügynök verzióját, az értékelőt, a pontszámot, a küszöbértéket, a címkét és a legfeljebb 300 karakteres bírói indoklást&#46; Az indoklás idézhet néhány szót a válaszból, ezért kezeld bizalmas adatként az artefaktumot&#46; 14 napig őrzi meg&#46; A nyers fájlokat a takarítási lépés törli&#46;

### Futtasd le magad a kaput

Mielőtt megbízol a CI&#45;ben, futtasd le a kaput a telepített ügynöködön&#46; `evals/azure.eval.yaml` célokat `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Vedd át a `<run-id>` kimenetéből&#46; Add át a kapu kilépési kódját a `run start` kimenetből&#46; `--arg gate_exit`. `export.json` teljes válaszokat és jelentéshivatkozást tartalmaz, ezért a Git figyelmen kívül hagyja&#46; Ha végeztél, töröld&#46; PowerShellben cseréld le a `"$FOUNDRY_PROJECT_ENDPOINT"` erre&#58; `$env:FOUNDRY_PROJECT_ENDPOINT` és használd a `cd lesson-13-agent-cicd\evals`.

### Alternatívák (Béta)

A Learn emellett ismerteti a következőt&#58; `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), amely az ügynökazonosítókat veszi át `name:version`ként&#46; Ez **Béta**, mozgó címke, és ezt a leckét nem futtattuk vele&#46; Ha használod, rögzítsd egy felülvizsgált commitra, ahogy minden más itt használt műveletet is&#46;

### Megjegyzés az Evals API&#45;ról

Az OpenAI Python SDK értesítést jelenít meg arról, hogy az OpenAI platform Evals API&#45;ja elavult, és 2026&#46; november 30&#45;án megszűnik&#46; A leckében szereplő kiértékelések 2026&#46; december 10&#45;én még sikeresen lefutottak, az aznap ellenőrzött Learn&#45;oldalak pedig `azd ai eval` és a GitHub Action esetében sem említik az elavulást&#46; Ez a lecke a `azd ai eval`útvonalat használja, amelyet a Learn a folyamatokhoz dokumentál&#46; Mielőtt erre építenél, olvasd el újra a Learn&#45;oldalakat a [Források](#sources) részben, és figyeld, nem történik&#45;e változás&#46;

## Ágvédelem

Védd le a `main` a **Beállítások** > **Ágak** (részben vagy egy szabálykészlettel):

- Követeld meg az egyesítés előtti pull requestet, és a Code Owners jóváhagyását&#46; Adj hozzá egy `CODEOWNERS` bejegyzést a `.github/workflows/` fájlhoz, hogy a munkafolyamat módosításait a folyamatért felelősöknek is felül kelljen vizsgálniuk&#46;
- Követeld meg az állapotellenőrzéseket **Offline ellenőrzések** és **A pull request ügynökének kiértékelése**.
- Követeld meg, hogy az ágak naprakészek legyenek az egyesítés előtt&#46;
- Tiltsd le a kényszerített feltöltést és a törlést&#46;

Egy kötelező feladat, amely **kihagyásra kerül** állapotot jelez `Success` és nem akadályozza meg az egyesítést&#46; Emiatt jutnak át az éles kapun a forkból érkező pull requestek, a piszkozat pull requestek és a be nem állított `AGENT_EVAL_ENABLED` is&#46; Forkból érkező hozzájárulásoknál vizsgáld felül a módosítást, majd töltsd fel az ágat a saját tárolódba, hogy a pull request ugyanabból a tárolóból érkezzen, és lefusson a kapu&#46; A hiányzó `AGENT_EVAL_ENABLED` értéket kikapcsolt kapuként kezeld, ne sikeres kapuként&#46;

## Költségszabályozás

| Eszköz | A sablonok használata |
| --- | --- |
| Útvonalszűrők | Mindkét munkafolyamat csak akkor fut le, ha az ügynök, a kiértékelés, a smoke tesztesetek vagy a munkafolyamat&#45;fájl módosul&#46; |
| Párhuzamosság | A kiértékelés megszakítja ugyanannak a pull requestnek egy korábbi futását&#46; A telepítési feladatok ehelyett sorba állnak, így a telepítés soha nem szakad félbe&#46; |
| Kihagyási szabályok | A piszkozat pull requestek, a forkból érkező pull requestek és a Dependabot pull requestek soha nem indítják el az éles feladatot&#46; |
| Kapcsoló | Az éles feladat kikapcsolva marad, amíg a `AGENT_EVAL_ENABLED` be nem `true`. |
| Sorkorlát | `MAX_ROWS` (25) el nem bukik az offline feladat, mielőtt tokeneket használna&#46; |
| Kis adathalmazok | Egy ötsoros kiértékelés körülbelül 10–12 ezer bírói tokent használt fel, és 50–75 másodpercig tartott&#46; |

A bírói hívások beleszámítanak a telepítés percenkénti tokenkvótájába, ezért két egyidejűleg kiértékelt pull request HTTP 429&#45;es hibát kaphat egy kis telepítésen&#46; Ha ez történik, használj külön telepítést a CI&#45;hez&#46; Ha egy futtató a takarítási lépés előtt leáll, az ideiglenes ügynök és a kiértékelés megmarad&#46; Időnként töröld a hátramaradt elemeket&#58; az ügynökök neve `<agent>-pr<number>-<run id>`, a kiértékeléseké pedig `pr<number>-<run id>-<attempt>`&#46; Egy kiértékelés törlése nem törli az általa olvasott adathalmazt&#58; a lecke parancsainak újbóli futtatása után a `eval-data-<timestamp>` nevű adathalmazok, amelyek sorai megfeleltek a `evals/dataset.jsonl` feltételnek, továbbra is a projektben maradtak, ezért ezeket is töröld (lásd&#58; [Takarítás](#clean-up))&#46; Ne futtass ütemezetten újra pull request kapukat&#46; Az éles környezet folyamatos kiértékelése a [12&#46; lecke](../lesson-12-production-monitoring/README.md).

## Visszaállítás

`rollback.md` című útmutató a követendő eljárás&#46; Röviden&#58; a visszaállítás útváltoztatás, nem újratelepítés&#46; Állítsd a végpontot az utolsó jó verzióra a `azd ai agent endpoint update`használatával, majd ellenőrizd, melyik verzió válaszol&#46; Ne töröld elhamarkodottan a hibás verziót&#46; A Learn kifejezetten kimondja, hogy a törlés nem visszaállítás&#46;

## A folyamat megerősítése

| Gyakorlat | Miért fontos |
| --- | --- |
| Rögzíts minden műveletet teljes commit SHA&#45;val, a verziót pedig záró megjegyzésben tüntesd fel | A címkék változhatnak&#46; Egy feltört címke a te jogosultságaiddal fut a folyamatodban&#46; |
| Állítsd be a Dependabotot a rögzítések frissítésére | Lásd az alábbi kódrészletet&#46; A SHA&#45;t és a megjegyzést együtt frissíti&#46; |
| Kapcsold be azt a tárolószabályzatot, amely megköveteli a műveletek teljes hosszúságú commit SHA&#45;val való rögzítését | A platform így elutasítja a nem rögzített műveleteket, ahelyett hogy a felülvizsgálatra hagyatkozna&#46; |
| `permissions: {}` a fájl tetején, majd feladatonként | Egy feladat nem kap meg semmit, amit nem kért&#46; `id-token: write` csak azokon a feladatokon jelenik meg, amelyek bejelentkeznek az Azure&#45;ba&#46; |
| `persist-credentials: false` a checkout során | A feladat tokenje nem marad a checkoutolt tárolóban&#46; |
| Soha ne használj `pull_request_target` pull requestből származó kóddal | Ez titkokkal fut&#46; Ezek a sablonok a `pull_request`. |
| Soha ne illessz be `${{ github.event.* }}` szöveget a `run:` | A nem megbízható címek és ágnevek shellkóddá válhatnak&#46; Add át őket a `env:`. |
| Ne írd ki a `azd env get-values` vagy a nyers `azd ai agent show` kimenetet | Ezek azonosítókat és végpontokat tartalmaznak&#46; Csak a szükséges két mezőt írd ki&#46; |
| Tartsd távol az azonosítókat a lépések `env:` olyan blokkjaiból, amelyeket nem tudsz elrejteni | A GitHub a lépés `env:` értékeit a napló elején jeleníti meg, ezért a sablonok fájlokon keresztül adják át a futásazonosítókat a `$RUNNER_TEMP`. |
| Felülvizsgálás&#58; `.github/workflows/` módosítások a Code Owners közreműködésével | Egy ugyanabból a tárolóból származó pull request módosíthatja azt a munkafolyamatot, amely Azure&#45;hozzáférést kap&#46; A `evaluation` környezet jóváhagyása a második védelmi intézkedés&#46; |

A Dependabot csak a `.github/workflows/`alatti munkafolyamatokat olvassa be, ezért először másold át a sablonokat&#46; Mentsd ezt a következőként&#58; `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Hibaelhárítás

| Tünet | Ok | Megoldás |
| --- | --- | --- |
| `azure/login` hibával leáll&#58; `AADSTS70021`, nincs megfelelő összevont identitásrekord | A feladat OIDC&#45;tárgyához nem tartozik összevont hitelesítő adat&#46; A `environment:` környezetet használó feladatok környezeti tárgyat kapnak, a `azd pipeline config` pedig nem hoz létre ilyeneket&#46; | Adj hozzá hitelesítő adatot a `repo:<owner>/<repo>:environment:<name>` ([3&#46; lépésben](#add-the-environment-credentials)). |
| `azure/login` nem tud ID&#45;tokent szerezni | A feladatból hiányzik a `id-token: write`. | Jogosultságot csak ehhez a feladathoz adj hozzá&#46; |
| `azd deploy` vagy `azd ai agent delete` engedélyezési hibával leáll (jellemzően HTTP 403&#45;as hibával) | Az identitásnak nincs Foundry User vagy Contributor szerepköre a projekten&#46; | Rendeld hozzá mindkét szerepkört a projekt hatókörében&#46; |
| `azd ai agent show` friss azd&#45;környezetben hibát jelez | `show` olyan értékeket olvas, amelyeket a `azd deploy` ír az azd&#45;környezetbe, egy friss futtatóban pedig még nincsenek ilyenek&#46; | Futtasd a `show` parancsot a `azd deploy` után, ugyanabban a feladatban&#46; `azd ai agent endpoint show` friss környezetben működik&#46; |
| `azd ai agent doctor` (nélkül `--local-only`) hibát jelez a következőn&#58; **A hosztolt ügynökök aktívak** | Az ügynök még nincs telepítve az adott projektbe&#46; | Futtasd a `azd deploy`parancsot&#46; A folyamat csak a `--local-only` parancsot használja a telepítés előtt&#46; |
| „Állj le, ha újabb commit érkezett” | Egy régebbi futást hagytál jóvá vagy indítottál újra&#46; | A legújabb futást hagyd jóvá&#46; A visszaállítás újrarögzítés, nem újrafuttatás&#46; ([rollback.md](rollback.md)). |
| Egy smoke teszteset hibát jelez a `contains_any` | Lehet valódi regresszió, vagy megváltozott a megfogalmazás&#46; | Olvasd el a választ a feladatnaplóban, futtasd ugyanazt az esetet a saját gépeden ([2&#46; lépés](#step-2-replay-the-smoke-cases))szerint, majd javítsd az utasításokat vagy bővítsd a megengedett szavakat&#46; |
| A kiértékelésben `errored` sor van | Az alapértelmezett válaszleképezés hibát jelez az eszközhívási soroknál&#46; | Képezd le a `response` értékét erre&#58; `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` hibát jelez | Az első futásnál szükség van a kiértékelés nevére és a `--path`. | értékre&#46; Add meg a nevet, ahogy a munkafolyamat teszi&#46; |
| A kapulépés 2&#45;es kóddal lép ki | Minőségi probléma (lásd&#58; [Kilépési kódok](#exit-codes)). | Olvasd el a feladat összefoglaló táblázatát, majd javítsd az ügynököt vagy a küszöbértéket&#46; |
| `azd ai eval` figyelmeztet, hogy nem sikerült beolvasni a bővítmény állapotát | `delete` azd&#45;projekten kívül futott&#46; A figyelmeztetés ártalmatlan&#46; | Hagyd figyelmen kívül&#46; Ellenőrizd, hogy a kiértékelés törlődött&#45;e&#46; |
| A kiértékelés HTTP 429&#45;es hibába ütközik | A bírói telepítés kvótája kimerült&#46; | Várj, majd futtasd újra, növeld a kvótát, vagy használj külön telepítést a CI&#45;hez&#46; |
| „Nincsenek tesztek/test_*.py” hiba | Az ügynöknek nincsenek egységtesztjei&#46; | Adj hozzá teszteket&#46; Tesztek nélkül a folyamat semmit sem ellenőriz&#46; |
| Hátramaradt, ilyen nevű ügynökök&#58; `<agent>-pr<number>-<run id>` | A takarítási lépés nem futott le&#46; | Töröld őket a Foundry portálon&#46; |

## Takarítás

Ha gyakorlásként valódi folyamatot építettél, távolítsd el, amit létrehoztál&#58;

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Az első parancs törli azt az ügynököt, amelyet a `dev-onboarding` szolgáltatás a `azure.yaml` leírása szerint hoz létre, annak összes verziójával együtt&#46; Futtasd az ügynök mappájában&#58; az azd a szolgáltatás nevét keresi ki a `azure.yaml`fájlból, ezért elutasítja, ha az ügynök neve eltér a szolgáltatás nevétől&#46; Adj hozzá egy `--version <number>` kapcsolót egyetlen verzió törléséhez&#46; `azd ai eval delete` eltávolítja a kiértékelést és a futásait, az általa olvasott adathalmazt viszont nem&#46; Azok az adathalmazok, amelyek neve `eval-data-<timestamp>` és soraik megfelelnek a `evals/dataset.jsonl` feltételnek, továbbra is a projektben maradnak, ezért listázd és töröld őket is&#46; Az adathalmaz&#45;parancsok a különálló Béta `azure.ai.dataset` bővítményből származnak, a [9&#46; lecke](../lesson-9-agent-optimizer/README.md#clean-up) pedig bemutatja a telepítését, a parancsokat, valamint azt, hogy miért kell ellenőrizni az adathalmaz sorait, mielőtt előtag alapján törölnéd&#46; Ezután töröld a környezeteket a **Beállítások** > **Környezetek** részben, valamint a `AGENT_EVAL_ENABLED` változót, és távolítsd el a bemásolt munkafolyamatokat&#46; Az alkalmazásregisztráció törlése az összevont hitelesítő adatokat is eltávolítja&#46;

## Ellenőrzött működés

2026&#46; december 10&#45;én ellenőrizve&#58; azd 1&#46;40&#46;2, `azure.ai.agents` 1&#46;3&#46;1 és `azure.ai.evaluations` 1.0.0-beta.2 (**Béta**).

**Éles futtatás** egy eldobható Microsoft Foundry&#45;projekten, a munkafolyamatok által végrehajtott parancsokat fejlesztői identitással, kézzel futtatva&#58;

- A 4&#46; lecke `azure.yaml` alkalmazása egy munkamappában a `azd ai agent init --template`használatával, majd `azd deploy --no-prompt`.
- Az öt smoke teszteset (5/5 sikeres), mind a futtató parancsfájlján keresztül a [2&#46; lépésben](#step-2-replay-the-smoke-cases) , mind egyszerű kérésként a [`rollback.md`](rollback.md)fájlban, bash és PowerShell alatt&#46;
- A végpont verzióhoz rögzítése, új verzió telepítése, előléptetése, a kiszolgált verzió ellenőrzése a `agent_reference.version`segítségével, visszaállítása, majd `azd ai agent delete --version`.
- A kiértékelési kapu&#58; `.agentignore` változás&#58; a 4&#46; lecke saját `.agentignore`, `azd package` értéke a kódcsomagba `azure.yaml` helyezte&#46; A `azure.yaml` kizárása után a verzióválasztó módosítása és a `azd deploy --no-prompt` újbóli futtatása nem hozott létre új verziót&#46;
- A kapu kiértékelése&#58; `create`, `run start`, `run show --wait --fail-on`, `run output export`és `delete`, beleértve a bizonyítékszűrőt, az értékelőnkénti küszöbértéket és a kilépési kódokat&#46;
- A pull requestenként ideiglenes ügynököt létrehozó folyamat, takarítással együtt&#46;
- `azd ai agent doctor --local-only` (7 sikeres, 0 sikertelen, 8 kihagyott).

**Offline ellenőrizve:** `tests/test_agent_cicd.py` mindkét munkafolyamatot elemzi, és ellenőrzi a rögzített verziókat, az engedélyeket, az eseményindítókat, a smoke teszteseteket, az értékelési fájlokat, a bizonyítékok szűrőjét, valamint a README-ben szereplő parancsokat és jelzőket. `actionlint` Az 1.7.12-es verzió a ShellCheckkel együtt egyik sablonban sem jelzett problémát.

**Nem futtattam le:**

- A GitHub által üzemeltetett munkafolyamat-futtatást, ezért a környezet jóváhagyásai, a futtatóból történő OIDC-bejelentkezés, a párhuzamosság viselkedése, miközben egy feladat jóváhagyásra vár, valamint az összetevők feltöltése nincs tesztelve.
- `azd pipeline config` és `az ad app federated-credential create`. A leírásuk a súgószövegből és az azd forráskódjából származik.
- A `microsoft/ai-agent-evals` művelet.
- Az Azure-szerepkörök minimális készlete. Az újrajátszáshoz egy fejlesztői identitást használtam.
- Nem tudni, hogy egy ügynök törlése az Entra-ügynökidentitását is eltávolítja-e.
- Külön előkészítési és éles projektek. Az újrajátszáshoz mindkét szakaszban ugyanazt a projektet használtam.

## Források

- [CI beállítása/CD üzemeltetett ügynökökhöz az Azure Developer CLI-vel](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (előzetes verzió)
- [CI beállítása/CD üzemeltetett ügynökhöz](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Értékelés futtatása GitHub Actionben](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (előzetes verzió)
- [Ügynökértékelések futtatása az azd CLI-vel](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (előzetes verzió)
- [A Microsoft Foundry értékelési bővítményének áttekintése](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Üzemeltetett ügynökök éles környezetbe léptetése az Azure Developer CLI-vel](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Üzemeltetett ügynökök kezelése](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Az ügynökfejlesztés életciklusa a Microsoft Foundryban](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Üzemeltetett ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Modellek kivezetési ütemterve](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Hitelesítés az Azure-ba GitHub Actionsből OpenID Connect használatával](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Az Azure Developer CLI CI-támogatásának feltérképezése/CD-folyamatok](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Az azd 1.40.2 kiadási megjegyzései](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Tudnivalók az OpenID Connect használatával végzett biztonsági megerősítésről](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Üzembe helyezési környezetek kezelése](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Biztonságos használati útmutató](https://docs.github.com/en/actions/reference/security/secure-use)
- [A műveletek naprakészen tartása a Dependabottal](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Feltételek használata a feladat-végrehajtás szabályozásához](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) és [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Következő lépések

- A kiadás után figyelje az ügynököt: [12. lecke: éles környezet felügyelete](../lesson-12-production-monitoring/README.md).
- A következő kiadás előtt javítsa az ügynököt a nyomkövetési adatai alapján: [9. lecke: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Futtasson ütemezett feladatokat az ügynökön: [10. lecke: rutinok](../lesson-10-routines/README.md).
- Adjon memóriát és készségeket az ügynöknek: [14. lecke: memória és készségek](../lesson-14-memory-and-skills/README.md).
- Tekintse át újra magát az üzembe helyezést: [4. lecke](../lesson-4-agentdeployment/README.md) és [5. lecke](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->