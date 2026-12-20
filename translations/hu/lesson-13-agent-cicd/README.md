# 13. lecke: Ügynökök szállítása CI/CD-vel/CD

A 4. és 5. leckében kézzel telepítetted a Developer Onboarding ügynököt `azd deploy`segítségével. Ez megfelelő az első kiadáshoz. A tizediknél már nem működik: senki sem emlékszik, melyik verzió van élesben, senki sem futtatja újra az ellenőrzéseket, és egy hibás promptmódosítás még azelőtt eljut a felhasználókhoz, hogy bárki elolvasná.

Ebben a leckében ugyanehhez az ügynökhöz folyamatot állítasz be. Minden pull requestet kiértékelünk. Minden összevonáskor elkészül a build, lefutnak a tesztek, megtörténik a staging környezetbe való telepítés és a smoke teszt, majd csak egy személy jóváhagyása után kerül éles környezetbe. Két azonnal felhasználható GitHub Actions-munkafolyamatot, egy laptopon újra lefuttatható smoke tesztfájlt, egy kisebb kiértékelést és egy visszaállítási útmutatót kapsz.

> **Állapot:** ellenőrizve: 2026. december 10-én. A `azd ai eval` command (bővítmény `azure.ai.evaluations` 1.0.0-beta.2) és a `microsoft/ai-agent-evals` GitHub Action **béta**, és a Learn CI/CD-útmutatásának egyes részei a hosztolt ügynökökhöz/előzetes verzióként vannak megjelölve **(előzetes verzió)**. A parancsok és a kimenetek változhatnak. A Learn-oldalak a [Források](#sources).

> **Ellenőrzött elemek:** az offline tesztek a `tests/test_agent_cicd.py` és a `actionlint` mindkét munkafolyamat-sablont ellenőrzik. A munkafolyamatok által futtatott parancsokat kézzel újra lefuttattuk egy eldobható Microsoft Foundry-projekten, az azd 1.40.2-es verziójával és `azure.ai.agents` 1.3.1. **GitHub által hosztolt munkafolyamat-futtatás nem történt, és a `azd pipeline config` nem lett futtatva.** A teljes lista itt található: [Ellenőrzött elemek](#what-is-validated).

## Tanulási célok

A lecke végére képes leszel a következőkre:

- Elmagyarázni, miben tér el egy ügynök szállítása egy hagyományos alkalmazás szállításától.
- Jelszó nélküli GitHub–Azure-bejelentkezés beállítása (OIDC), és pontosan tudni, mit hoz létre a `azd pipeline config` .
- A pull requestek letiltása, ha a kiértékelés sikerességi aránya nem megfelelő, a `azd ai eval`.
- segítségével.
- Telepítés staging környezetbe, smoke teszt futtatása, majd jóváhagyáshoz kötött élesítés úgy, hogy ne kerüljön forgalom nem tesztelt verzióra.
- Visszaállítás azzal, hogy a végpontot egy ismerten jól működő verzióra irányítod.

## A folyamat költségének alacsonyan tartása, a forkokból érkező pull requestek biztonságos kezelése és a szoftverellátási lánc elleni támadások kivédése.

| Előfeltételek | Amire szükséged lesz |
| --- | --- |
| A 4. lecke hosztolt ügynöke, legalább egyszer telepítve | A folyamat telepíti a következőt: `lesson-4-agentdeployment/hosted-agent`. |
| [3. lecke](../lesson-3-agent-evals/README.md) (kiértékelések) | Az ellenőrzési kapu az értékelőkkel pontozott bírók ötletét használja újra. |
| Egy általad felügyelhető GitHub-adattár, benne környezetekkel | A környezetek tárolják a jóváhagyásokat és a szakaszonkénti változókat. A GitHub Free csomagban a környezetek csak nyilvános adattárakhoz érhetők el. |
| Azure Developer CLI (`azd`) 1.40.2 vagy újabb | A sablonok az 1.40.2-es verziót rögzítik. |
| A `azure.ai.agents` bővítmény (1.3.1) | Telepítsd ezzel: `azd extension install azure.ai.agents --version 1.3.1`. |
| A `azure.ai.evaluations` bővítmény (**béta**, 1.0.0-beta.2) | Telepítsd ezzel: `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. A `microsoft.foundry` bővítménycsomag nem tartalmazza, ezért külön telepítsd. |
| Python 3.13 | A 4. lecke ügynökének tesztjei CI-ben a 3.13-as verzióval futnak. |
| GitHub CLI (`gh`) | Változókat állít be és ellenőrzi a műveletek verziórögzítését. |
| `jq` és `yq` (nem kötelező) | A munkafolyamat lépéseinek újrajátszása a gépeden. A sablonok a GitHub által hosztolt futtatókörnyezeteken már meglévő példányokat használják. |
| Jogosultság Microsoft Entra-alkalmazásregisztráció létrehozására és szerepkörök hozzárendelésére a Foundry-projekten | Az OIDC-hez identitás kell a folyamat számára. Ha erre nincs jogosultságod, kérj segítséget egy rendszergazdától. |

A sablonok a modelltelepítés nevét a `MODEL_DEPLOYMENT` változóból olvassák be, a kurzus pedig a következőt használja: `gpt-5.1` csevegéshez, a következőt pedig kiértékelő bíróként. A modelleket közzétett ütemterv szerint vonják ki, ezért ellenőrizd a [modellkivezetési ütemtervet](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) mielőtt olyan telepítést választasz a hónapokig futó folyamathoz.

## Miben tér el az ügynökök szállítása az alkalmazások szállításától

Az ügynökök folyamata ugyanazokból a szakaszokból áll, mint bármely más folyamat: build, teszt, telepítés, kiadás. Az változik, hogy az egyes szakaszok mit tudnak garantálni.

| Szempont | Hagyományos alkalmazás folyamata | Ügynök folyamata |
| --- | --- | --- |
| Mit jelent a sikeres teszt | Ugyanaz a bemenet, ugyanaz a kimenet. Az egyezést ellenőrzöd. | Ugyanarra a promptra minden alkalommal más megfogalmazás érkezik. **A smoke tesztesetek** laza, kis- és nagybetűket figyelmen kívül hagyó részszöveg-ellenőrzésekkel bizonyítják, hogy az ügynök működik és a szerepkörén belül marad. Egy **kiértékelés** a minőséget pontozza: egy bírómodell adatkészleten értékeli a válaszokat, az ellenőrzési kapu pedig sikerességi arányt vizsgál, nem azt, hogy „minden zöld”. |
| Mi változik commit nélkül | Szinte semmi: a függőségek rögzítettek. | A modelltelepítés (verziói kivezethetők, a kvóták változhatnak), továbbá változhatnak az eszközvégpontok és a vektortárak tartalmai. Ugyanaz a commit jövő héten másként viselkedhet, ezért ütemezetten is futtass ellenőrzéseket ([12. lecke](../lesson-12-production-monitoring/README.md)). |
| Telepítés vagy kiadás | A telepítés egyben a kiadás is. | `azd deploy` új, nem módosítható ügynökverziót hoz létre **verziót**. Az ügynök végpontja a legújabb verziót szolgálja ki, hacsak nem rögzítesz egyet. A kiadás útválasztási módosítás, ezért először rögzítsd az éles verziót. |
| Visszaállítás | A régi build újbóli telepítése. | Irányítsd a végpontot egy korábbi verzióra. A verziók addig megmaradnak, amíg nem törlöd őket, a verziószámokat pedig soha nem használják fel újra. |
| Identitások | Egyetlen telepítési identitás. | A folyamat identitása végzi a telepítést. Az egyes ügynökök saját identitásukkal hívják meg a modelleket és az eszközöket futásidőben. Mindegyiknek csak a szükséges szerepköröket add meg. |
| Környezetek | Gyakran egy alkalmazás több slot-tal. | A Learn környezetenként egy Foundry-projektet javasol. |
| Egy tesztfuttatás költsége | CPU-percek. | Modelltokenek is. A lecke újrajátszásakor egy ötsoros kiértékelés körülbelül 10–12 ezer bírói tokent használt, és nagyjából egy percig tartott. |

## Mi található ebben a leckében

| Útvonal | Tartalom |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push erre: `main`: build és tesztek, telepítés staging környezetbe, smoke teszt, majd jóváhagyás után éles környezetbe léptetés. |
| `workflows/evaluate-agent.yml` | Pull request-ellenőrzési kapu: offline ellenőrzések mindenkinek, élő kiértékelés pedig az ugyanabból az adattárból érkező pull requestekhez. |
| `smoke-cases.json` | Öt, újrajátszható smoke teszteset a kurzus smoke munkafolyamatában használt formátumban. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | A kiértékelés definíciója és ötsoros adatkészlete. |
| `evals/evidence.jq` | Engedélyezési listából állítja elő a bizonyítékokat tartalmazó artefaktumot, így az ügynök válaszai soha nem hagyják el a futtatást. |
| `rollback.md` | A visszaállítási útmutató. |

A munkafolyamatok ebben a mappában találhatók, nem a `.github/workflows/`mappában, ezért soha nem futnak a kurzus adattárában. Másold át őket a saját adattáradba a használatukhoz ([5. lépés](#step-5-copy-and-adapt-the-templates)).

## A folyamat áttekintése

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Ellenőrzési kapu | Hol | Mikor állítja le a folyamatot |
| --- | --- | --- |
| Egységtesztek | `build-test`, `offline-checks` | Bármelyik ügynökteszt hibát jelez, vagy az ügynöknek nincsenek tesztjei. |
| `azd ai agent doctor --local-only` | `build-test` | A projektdefiníció vagy a csomagolási fájlok hibásak. Nincs szükség Azure-bejelentkezésre. |
| Smoke tesztesetek | `deploy-staging`, `promote-production` | Egy telepített verzió nem válaszol, vagy kilép a szerepköréből. |
| Kiértékelési sikerességi arány | `live-eval` | A sorok kevesebb mint 80 százaléka sikeres. |
| Környezeti jóváhagyás | `evaluation`, `production` | Egy kötelező ellenőr még nem hagyta jóvá. |
| Kiszolgált verzió ellenőrzése | `promote-production` | A végpont nem az imént élesített verziót szolgálja ki. |

## 1. lépés: Futtasd az ellenőrzéseket a gépeden

Futtasd azt, amit a `build-test` feladat futtat, így a piros folyamat nem ér váratlanul.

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

Ezután futtasd az offline projektellenőrzést. Nem kell bejelentkezned: a Foundry-projekt helyén helyőrző értékeket használ.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

A parancs 0-val tér vissza, ha legalább egy ellenőrzés sikeres, és egyik sem sikertelen; 1-gyel, ha bármelyik ellenőrzés sikertelen; 2-vel pedig akkor, ha az összes ellenőrzést kihagyta. `azd env new` az új környezetet állítja be alapértelmezettként, ezért ha végeztél, töröld a `.azure/offline` mappát, és futtasd a `azd env select <your-environment>` parancsot, hogy visszatérj a saját környezetedhez.

## 2. lépés: Játszd újra a smoke teszteseteket

`smoke-cases.json` ugyanolyan formátumú, mint a kurzus smoke munkafolyamata által használt fájl. Minden teszteset promptot küld az ügynök Responses-végpontjára, majd ellenőrzi a választ:

| Ellenőrzés | Jelentés |
| --- | --- |
| `status` | A HTTP-állapotkódnak egyeznie kell. |
| `contains_any` | Legalább az egyik szónak szerepelnie kell. |
| `contains_all` | Minden szónak szerepelnie kell. |
| `contains_none` | Egyik szó sem szerepelhet. |

Az egyezés nem veszi figyelembe a kis- és nagybetűket, így az ügynök válaszának átfogalmazását is elviseli. `save_response_id_as` és `use_previous_response_id` két fordulót láncol össze, így a `threading-turn-2` ellenőrzi, hogy az ügynök emlékszik-e arra, amit mondtál.

A smoke tesztesetek száma legyen alacsony, és a futtatásuk legyen olcsó. Azt bizonyítják, hogy az ügynök működik és a szerepkörén belül marad. A kiértékelés a minőséget bírálja el.

A folyamat ezeket az eseteket a `JFolberth/ai-smoketest` művelettel futtatja. Ugyanezt a futtató szkriptet te is elindíthatod a laptopodon, ugyanahhoz a commithez rögzítve. Először telepítsd az ügynököt, és olvasd ki a létrehozott verziót:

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

Cseréld le a `--agent-version 1` értékre, a jelentett verzióval `show` jelentett verzióra. Ha a végpont által kiszolgált verziót szeretnéd tesztelni, hagyd ki a jelzőt. Állítsd a `FOUNDRY_PROJECT_ENDPOINT` értékét erre: `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Ha végeztél, töröld a `smoke-tests.py` mappát. Ez egy letöltött példány, nem része a leckének.

## 3. lépés: Jelentkezzen be a GitHub az Azure-ba titok nélkül

OpenID Connect (OIDC) lehetővé teszi, hogy egy munkafolyamat egy rövid élettartamú GitHub-tokent Azure-tokenre cseréljen. Nem kell jelszót tárolnod. Az Azure egy **összevont hitelesítő adatban** rögzíti, hogy az adott adattárból és ezzel a tárggyal érkező tokenek az adott alkalmazás nevében járhatnak el. A `azure/login` művelet végzi el a cserét. `azd config set auth.useAzCliAuth true` majd eléri, hogy az azd ugyanazt az Azure CLI-munkamenetet használja.

Az identitás létrehozására két lehetőséged van:

| | `azd pipeline config` | Kézi (portál vagy `az`) |
| --- | --- | --- |
| Ráfordítás | Egy interaktív parancs. | Több lépés. |
| Szerepkörök | Alapértelmezés szerint Contributor és User Access Administrator szerepkört ad. `--principal-role` módosítja a szerepköröket. | Te adod meg a Learn által felsoroltakat: **Foundry User** és **Contributor** a Foundry-projekten. |
| Összevont hitelesítő adatok | Csak az ágakhoz és pull requestekhez tartozó tárgyak. | Minden használt tárgyhoz egy, a környezeteket is beleértve. |
| Változók | Adattárváltozókat ír be. | Te írod be őket. |
| Mire alkalmas | Tesztkörnyezetben, tanuláshoz. | Megosztott és éles előfizetésekhez. |

### Amit a `azd pipeline config` végez

`azd pipeline config` interaktív. Nem futtatható a `--no-prompt`beállítással, még akkor sem, ha az azd CI-ben magától bekapcsolja a prompt nélküli módot. Mivel módosítja a bérlődet, ez a lecke **nem** futtatta. Az alábbi leírás a parancs súgóján és az azd 1.40.2-es verziójának forráskódján alapul.

```bash
azd pipeline config
```

A parancs:

1. létrehoz vagy újra felhasznál (`--principal-id`, `--principal-name`)egy Microsoft Entra-alkalmazásregisztrációt és szolgáltatásnevet.
2. Szerepköröket rendel hozzá. Alapértelmezés szerint Contributor és User Access Administrator szerepkört ad az előfizetésedhez, ami sokkal több annál, mint amire egy telepítési folyamatnak szüksége van.
3. Összevont hitelesítő adatokat ad hozzá a következő kiállítóval: `https://token.actions.githubusercontent.com` és a következő célközönséggel: `api://AzureADTokenExchange`. A tárgyak a következők: `repo:<owner>/<repo>:pull_request`, az aktuális ág, valamint `main`.
4. Beállítja az adattár **változóit**, , nem titkait: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` és `AZURE_CLIENT_ID`. Ezek az azonosítók nem hitelesítő adatok. Titkok csak innen származnak: `pipeline.secrets` itt: `azure.yaml`.
5. Hozzáad egy kiinduló `.github/workflows/azure-dev.yml` fájlt, ha az adattáradban még nincs ilyen. Nincs verzióhoz rögzítve, és legfelső szintű `id-token: write`eleme van, ezért inkább ennek a leckének a sablonjait használd.

Ez **nem** hoz létre GitHub-környezetekhez összevont hitelesítő adatokat. Ha régebbi azd-verziót használtál, és a Bicep- vagy Terraform-paramétereid idézőjeleket, fordított perjeleket vagy sortöréseket tartalmaznak, az azd 1.40.2-re frissítés után futtasd újra, mert a kiadás megváltoztatta ezen értékek tárolási módját (lásd a kiadási megjegyzéseket itt: [Források](#sources)).

Ne használd a `--auth-type client-credentials` kifejezést ehhez a folyamathoz. Hosszú élettartamú titkot hoz létre, pontosan azt, amit az OIDC elkerül.

### Környezeti hitelesítő adatok hozzáadása

Az a feladat, amely megadja a `environment:` környezetet, megkapja az OIDC-tárgyat `repo:<owner>/<repo>:environment:<name>`. A sablonokban szereplő mindhárom környezethez külön összevont hitelesítő adat szükséges:

| Feladat | Környezet | Tárgy |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Mentsd ezt ide: `credential-production.json`, majd ismételd meg a másik kettőnél a saját nevükkel és tárgyukkal. Ezt a lépést a lecke során nem hajtottuk végre:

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

Ezután add meg az identitásnak a Learn által a kód telepítéséhez felsorolt szerepköröket: **Foundry-felhasználó** és **Közreműködő**, a célként megadott Foundry-projekten. A hozzárendelés hatókörét a projektre, ne az előfizetésre állítsd. A tárolótelepítésekhez további Azure Container Registry-szerepkörök szükségesek. Éles környezethez külön Foundry-projektet, lehetőleg pedig külön identitást használj.

## 4. lépés: Környezetek és változók létrehozása

Hozd létre a környezeteket itt: **Beállítások** > **Környezetek**:

| Környezet | Használja | Védelem |
| --- | --- | --- |
| `evaluation` | A pull request éles kiértékelése | Kötelező jóváhagyók. Egy azonos tárolóból érkező pull request módosíthatja a munkafolyamat-fájlt, ezért ez a jóváhagyás akadályozza meg, hogy felülvizsgálatlan kód férjen hozzá az Azure-hoz. |
| `staging` | Telepítés az előkészítő környezetbe | Telepítési ágak: `main` csak. |
| `production` | Előléptetés éles környezetbe | Kötelező jóváhagyók (legfeljebb hat), **Önellenőrzés megakadályozása**, telepítési ágak: `main` csak. |

Egy feladat `environment:` határozza meg, hogy melyik környezet változóit és titkait olvassa be, a környezeti titkok pedig csak a jóváhagyások teljesülése után jutnak el a feladathoz. Ezért olvassák be a sablonok a Foundry-értékeket az egyes környezetekből. Az egyetlen kivétel a `AGENT_EVAL_ENABLED`: a `live-eval` feladat `if:` értékelése még azelőtt történik, hogy ismert lenne a környezete, ezért ennek a kapcsolónak **tárolói** változónak kell lennie.

Add hozzá ezeket a változókat **mindegyik** környezethez, az adott környezet saját értékeivel. Használd a `gh variable set` parancsot vagy a beállítások oldalát:

| Név | Érték |
| --- | --- |
| `AZURE_CLIENT_ID` | Az alkalmazásregisztráció alkalmazásának (ügyfél-) azonosítója. |
| `AZURE_TENANT_ID` | Az Entra-bérlő azonosítója. |
| `AZURE_SUBSCRIPTION_ID` | Az az előfizetés, amely a Foundry-projektet tartalmazza. |
| `AZURE_LOCATION` | A projekt régiója, például `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | A projekt Azure-erőforrás-azonosítója, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | A modelltelepítés neve a projektben, például `gpt-5.1`. |
| `VECTOR_STORE_ID` | Az a vektortár, amelyben a 4. lecke ügynöke keres. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Ezután kapcsold be az éles kiértékelést. Alapértelmezés szerint ki van kapcsolva, amíg be nem állítod ezt a tárolói változót:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Titkok vagy változók?

| Érték | Tárolási módja | Miért |
| --- | --- | --- |
| Ügyfél-, bérlő- és előfizetés-azonosítók | Változó (vagy környezeti titok, ha a szervezeted ezt részesíti előnyben) | Az identitást azonosítják. Nem hitelesítő adatok: azt, hogy ki jelentkezhet be, az összevont hitelesítő adat tárgya határozza meg. A sablonok beolvassák a `secrets.X || vars.X`értéket, tehát bármelyik megoldás megfelelő. |
| Foundry-végpont, projektazonosító, modellnév | Változó | Konfiguráció. |
| Jelszavak, kulcsok, ügyféltitkok | Sehol. | Az OIDC szükségtelenné teszi őket. Ha mégis hozzáadsz ilyet, környezeti titokként tárold, és soha ne írasd ki. |

## 5. lépés: Sablonok másolása és testreszabása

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

Módosítsd ezeket a feltöltés előtt:

| Hol | Mit |
| --- | --- |
| `env:` az egyes fájlok elején | `AGENT_DIR`, `SERVICE` (a szolgáltatás neve itt: `azure.yaml`), `SMOKE_CASES`, valamint a rögzített verziók. |
| `paths:` A szűrők | A szűrők nem tudják beolvasni a `env`értéket, ezért a literális elérési utakat is módosítsd. |
| `PASS_RATE`, `MAX_ROWS` | A küszöbérték és az adatkészlet méretkorlátja itt: `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` és a saját adatkészleted. |

A sablonok minden művelete teljes commit SHA-hoz van rögzítve, a verzió pedig a záró megjegyzésben szerepel. Ellenőrizd magad az egyes rögzítéseket. A parancs kiírja a címke által megadott commitot:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

A `actions/checkout` esetén `v7.0.1` ezt írja ki: `3d3c42e5aac5ba805825da76410c181273ba90b1`, a sablonokban szereplő értéket.

## A telepítési munkafolyamat működése

`deploy-hosted-agent.yml` fut, amikor olyan módosítás történik a következőre irányuló push során: `main` az ügynök, a smoke tesztesetek vagy a munkafolyamat, illetve igény szerint is. A legfelső szintű `permissions` beállítások üresek. Minden feladat csak ahhoz kér hozzáférést, amire szüksége van, és csak a két telepítési feladat kap `id-token: write`.

### Összeállítás és tesztelés

`build-test` nem fér hozzá az Azure-hoz. Telepíti az ügynök függőségeit, futtatja az egységteszteket (és sikertelen lesz, ha nincsenek ilyenek, mert tesztek nélkül semmit sem ellenőriz a folyamat), érvényesíti a `smoke-cases.json` értékét a `jq`segítségével, majd futtatja a `azd ai agent doctor --local-only` értéket helyettesítő értékekkel.

### Telepítés az előkészítő környezetbe

`deploy-staging` a `staging` környezetben fut, egyszerre csak egy példányban (`cancel-in-progress: false`, így egy újabb futás megvárja az előzőt, ahelyett hogy félbeszakítaná a telepítést). OIDC-vel jelentkezik be, majd:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` új futtatón fut, ezért a munkafolyamat beállítja az ügynök összes `azure.yaml` értékét: a bérlőt, a projekt végpontját és azonosítóját, a modelltelepítést és a vektortárat. A munkafolyamat a `show` kimenetét egy fájlba írja a következő alatt: `$RUNNER_TEMP` és csak a verziót és az állapotot írja ki. Az állapotnak `active`értékűnek kell lennie. Ezután a smoke tesztesetek pontosan ezen a verzión futnak.

A telepítés előtt a munkafolyamat ellenőrzi, hogy a `azure.yaml` szerepel-e az ügynök `.agentignore`listájában. Az azd-csomagok `azure.yaml` a kóddal együtt kerülnek be, hacsak ki nem zárod őket, az éles környezet feladata pedig módosítja a `azure.yaml` futtató munkaterületén. Kizárás nélkül egy útválasztási módosítás megváltoztatná a csomagot, és új verziót hozna létre.

### Előléptetés éles környezetbe

`promote-production` megvárja az ellenőr jóváhagyását. Az ellenőr órákkal a push után is jóváhagyhatja a módosítást, ezért a feladat egy ellenőrzéssel indul: ha a `main` újabb commitot tartalmaz annál, amelyet ez a futás összeállított, leáll. Helyette az újabb futást hagyd jóvá. Ezután:

1. **Megkeresi az éles környezetben jelenleg kiszolgált verziót.** Egy új futtatón nincs az ügynökhöz tartozó azd-állapot, ezért a feladat a Foundry REST API-tól kérdezi le, hogy melyik verziót szolgálja ki a végpont. A 404-es válasz azt jelenti, hogy ez az első kiadás.
2. **Az éles környezetet ehhez a verzióhoz rögzíti.** A végpont a legújabb verziót követi, hacsak egy verzióválasztó mást nem jelez, és a `azd deploy` alkalmazza a választót a `azure.yaml`fájlban. Ezért a feladat 100%-os szabályt ír az aktuális verzióhoz a `azure.yaml`fájlba, majd futtatja a `azd ai agent endpoint update "$SERVICE" --force --no-prompt` parancsot, az eredményt pedig ellenőrzi a `azd ai agent endpoint show "$SERVICE" -o json`segítségével. Nem jön létre új verzió.
3. **Telepíti a jelöltet.** `azd deploy --no-prompt` létrehozza az új verziót. Az éles környezet továbbra is a rögzített verziót szolgálja ki.
4. **Füsttesztet futtat a jelöltön** verzióhoz rögzített munkameneten keresztül. A rögzített munkamenet a számítás futása alatt a jelölten marad. A tétlenségi időkorlát után (alapértelmezés szerint 15 perc) a végpont verzióján folytatja.
5. **Előléptetés.** Írj 100%-os szabályt a jelölthöz, és futtasd újra a `endpoint update` parancsot.
6. **Ellenőrzés.** Az új, munkamenet nélküli kérésnek az előléptetett verziótól kell érkeznie. A válasz ezt itt jelenti: `agent_reference.version`.
7. **Újabb smoke teszt, az ügyfelek által látott módon**, verzió nélkül.
8. **Visszaállítás hiba esetén.** Ha az előléptetés utáni lépések bármelyike meghiúsul, a feladat ismét az előző verzióra rögzíti a rendszert. A jelöltet soha nem törli. Lásd: [rollback.md](rollback.md).

Három részlet fontos, és a lecke során végzett visszajátszás mindhármat igazolta:

- A választó literális érték. Az azd nem fejti ki a `${VAR}` értéket a `agentEndpoint`fájlban, ezért a feladat a fájlt a futtató munkaterületén szerkeszti. A módosítást soha nem véglegesíti commitként.
- A választó egyetlen, 100%-os szabályt fogad el. A két szabályra bontott felosztást HTTP 400-as hibával utasította el, ezért a sablonok az összes forgalmat egyetlen verzióra irányítják.
- Az első kiadás nem korlátozható. Nincs mit rögzíteni, az alapértelmezett választó pedig a legújabb verziót szolgálja ki. A jóváhagyás és az előkészítő környezetben végzett smoke teszt ettől még védelmet nyújt.

## 6. lépés: Pull requestek ellenőrzése kiértékeléssel

`evaluate-agent.yml` két feladatból áll.

**`offline-checks`** minden pull requestnél lefut, a forkokból érkezőknél is. Futtatja az ügynök tesztjeit, érvényesíti a smoke teszteseteket, ellenőrzi, hogy a kiértékelés definíciójában egy ügynökcél és legalább egy kiértékelő szerepel-e, továbbá sikertelen lesz, ha az adatkészlet üres, van benne olyan sor, amelyből hiányzik egy `query`érték, vagy a sorok száma meghaladja a `MAX_ROWS` értéket. Nem használ fel tokeneket.

**`live-eval`** csak akkor fut le, ha az alábbi feltételek mind teljesülnek: a tárolói változó `AGENT_EVAL_ENABLED` értéke `true`, a pull request ugyanabból a tárolóból érkezik, nem piszkozat, és a szerző nem Dependabot. A forkokból és a Dependabottól érkező pull requestek nem kapnak titkokat és OIDC-jogkivonatot, így soha nem érik el ezt a feladatot. A feladat:

1. A pull request kódját **ideiglenes ügynökként** telepíti, `<agent>-pr<number>-<run id>`néven, úgy, hogy a szolgáltatásnak új nevet ad a futtató `azure.yaml`másolatában. Minden pull request a saját kódját teszteli, és soha nem érinti a valódi ügynököt.
2. Smoke teszteket futtat az ideiglenes ügynökön. Öt olcsó kérés igazolja a telepítés működését, mielőtt a kiértékelés bírói tokeneket használna fel.
3. A futáshoz egyedi néven regisztrálja a kiértékelést, elindítja, majd megvárja az eredményt:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Létrehoz egy **bizonyítékokat tartalmazó** artefaktumot a `evals/evidence.jq`segítségével, összefoglaló táblázatot ír a feladatba, és sikertelenné teszi az ellenőrzést, ha a kapu megbukott.
5. Mindig – még hiba vagy megszakítás esetén is – törli a kiértékelést és az ideiglenes ügynököt:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Az átmenési arány számítása

`--fail-on "pass-rate=0.8"` a sikeres sorok számát elosztja az összes sor számával. A sikertelen, hibás és kihagyott sorok egyaránt rontják a futás eredményét, így egy hibás sor annyit számít, mint egy rossz válasz.

A definíció itt: `evals/azure.eval.yaml` a beépített `builtin.relevance` kiértékelőt használja, amely 1-től 5-ig pontozza az egyes válaszokat. Egy sor akkor sikeres, ha pontszáma eléri a kiértékelő küszöbértékét, amely 3, hacsak nem állítod be a `initializationParameters.threshold`értéket. A visszajátszás megerősítette, hogy a kiértékelőnkénti küszöbérték érvényesül. A bírómodell a `MODEL_DEPLOYMENT`értékből származik, ezért a futáshoz nincs szükség másik telepítésre.

A visszajátszás során két részlet sok időt vett igénybe:

- **A választ leképezni erre: `{{sample.output_text}}`.** Az alapértelmezett leképezés a következőt küldi: `sample.output_items`, ami hibát okoz azoknál a soroknál, ahol az ügynök a hosztolt MCP-eszközt hívta meg. A hibás sorok rontják az átmenési arányt.
- **Az első futtatásnál a kiértékelés nevét használd, ne az azonosítóját.** `azd ai eval run start` értékre van szüksége, valamint `--eval <name>` értékre `--path`. Az új futtató `create` mindig új kiértékelési csoportot hoz létre, ezért kap minden futás saját nevet, és törli azt.

### Kilépési kódok

A Learn szerint a parancs minőségi probléma és működési hiba esetén is 1-es kóddal lép ki. A visszajátszás során az azd 1.40.2 és a `azure.ai.evaluations` 1.0.0-beta.2 verziójú eszköz **2** kóddal lépett ki minőségi probléma esetén, működési hiba esetén pedig **1** kóddal. A munkafolyamat minden nem nulla kilépési kódot hibának tekint, így nem függ a különbségtől. A saját szkriptedben is így járj el.

### Mit tartalmaznak a bizonyítékok

A nyers export tartalmazza az ügynök teljes válaszait, egy jelentésre mutató hivatkozást és egy felhasználónevet, ezért a munkafolyamat soha nem tölti fel. `evals/evidence.jq` csak egy engedélyezőlistán szereplő adatokat másol át: a kapu beállításait, a futás állapotát és a darabszámokat, a tokenhasználatot, valamint minden sorból a lekérdezést, az ügynök verzióját, az értékelőt, a pontszámot, a küszöbértéket, a címkét és a bírói indoklás legfeljebb 300 karakteres részletét. Az indoklás idézhet néhány szót a válaszból, ezért az artefaktumot érzékeny adatként kell kezelni. 14 napig őrzi meg. A nyers fájlokat a takarítási lépés törli.

### Futtasd le te magad a kaput

Mielőtt megbízol a CI-ben, futtasd le a kaput az üzembe helyezett ügynökön. `evals/azure.eval.yaml` célértékként `dev-onboarding`.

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

Vedd át a `<run-id>` kimenetéből. Add át a kapu kilépési kódját a `run start` parancsnak. `--arg gate_exit`. `export.json` teljes válaszokat és egy jelentéshivatkozást tartalmaz, ezért a git figyelmen kívül hagyja. Ha végeztél, töröld. PowerShellben cseréld le a `"$FOUNDRY_PROJECT_ENDPOINT"` értékét erre: `$env:FOUNDRY_PROJECT_ENDPOINT` és használd a `cd lesson-13-agent-cicd\evals`.

### Alternatívák (Béta)

A Learn ismerteti a `microsoft/ai-agent-evals` GitHub Actiont (`v3-beta`)is, amely az ügynökazonosítókat veszi át `name:version`argumentumként. Ez **béta**, verziójú mozgó címke, és ezt a leckét nem futtattuk vele. Ha használod, rögzítsd egy ellenőrzött véglegesítéshez, ahogyan minden más műveletet is itt.

### Megjegyzés az Evals API-ról

Az OpenAI Python SDK értesítést jelenít meg arról, hogy az OpenAI platform Evals API-ja elavult, és 2026. november 30-án leáll. A lecke értékelési futásai 2026. december 10-én még sikeresen lefutottak, az aznap ellenőrzött Learn-oldalak pedig `azd ai eval` valamint a GitHub Action esetében sem említik az elavulást. Ez a lecke a `azd ai eval`használja, amelyet a Learn a folyamatokhoz dokumentál. Mielőtt erre építenél, olvasd át újra a Learn-oldalakat a [Források](#sources) között, és figyeld a változásokat.

## Ágvédelem

Védd le a `main` alatt található **Settings** > **Branches** (részt vagy egy szabálykészletet):

- Kötelező legyen az összevonás előtti pull request, és a Code Owners jóváhagyása. Adj hozzá egy `CODEOWNERS` bejegyzést ehhez: `.github/workflows/` így a munkafolyamat módosításaihoz a folyamatért felelősök jóváhagyása szükséges.
- Tedd kötelezővé az állapotellenőrzéseket: **Offline checks** és **Evaluate the pull request's agent**.
- Megköveteli, hogy az ágak naprakészek legyenek az összevonás előtt.
- Tiltsd le a kényszerített feltöltést és a törlést.

Egy kötelező feladat, amelynek állapota **skipped** állapotot jelent `Success` és nem akadályozza meg az összevonást. Így juthatnak át az élő kapun a forkból érkező pull requestek, a piszkozat-pull requestek és a még be nem állított `AGENT_EVAL_ENABLED` állapotúak. A forkból érkező közreműködések esetén ellenőrizd a módosítást, majd töltsd fel az ágat a saját tárolódba, hogy a pull request ugyanabból a tárolóból érkezzen, és lefusson rajta a kapu. A hiányzó `AGENT_EVAL_ENABLED` értéket kikapcsolt kapuként kezeld, ne sikeres ellenőrzésként.

## Költségszabályozás

| Eszköz | A sablonok használata |
| --- | --- |
| Elérési út szerinti szűrők | Mindkét munkafolyamat csak akkor fut le, ha módosul az ügynök, az értékelés, a smoke tesztesetek vagy a munkafolyamatfájl. |
| Párhuzamosság | Az értékelés megszakítja ugyanannak a pull requestnek egy korábbi futását. Az üzembe helyezési feladatok ehelyett sorba állnak, így egy üzembe helyezés sem szakad félbe. |
| Kihagyási szabályok | A piszkozat-pull requestek, a forkból érkező pull requestek és a Dependabot pull requestjei soha nem indítják el az éles feladatot. |
| Kapcsoló | Az éles feladat kikapcsolva marad, amíg a `AGENT_EVAL_ENABLED` értéke `true`. |
| Sorlimit | `MAX_ROWS` (25) még azelőtt meghiúsítja az offline feladatot, hogy tokeneket használna fel. |
| Kis adathalmazok | Egy öt sorból álló értékelés körülbelül 10–12 ezer bírói tokent használt fel, és 50–75 másodpercig tartott. |

A bírói hívások beleszámítanak az üzembe helyezés percenkénti tokenkvótájába, ezért két egyszerre értékelő pull request HTTP 429-es hibát kaphat egy kis kapacitású üzembe helyezésen. Ha ez történik, használj külön üzembe helyezést a CI-hez. Ha egy futtató a takarítási lépés előtt leáll, az ideiglenes ügynök és értékelés megmarad. Időnként takarítsd el a maradványokat: az ügynökök neve `<agent>-pr<number>-<run id>`, az értékeléseké pedig `pr<number>-<run id>-<attempt>`. Egy értékelés törlése nem törli az általa beolvasott adathalmazt: a lecke parancsainak újbóli futtatása után a projektben maradtak olyan adathalmazok, amelyek neve `eval-data-<timestamp>` megfelelt `evals/dataset.jsonl` a mintának, ezért azokat is takarítsd el (lásd: [Takarítás](#clean-up)). Ne ütemezz be pull request-kapukat. Az éles környezet folyamatos értékeléséről a [12. lecke](../lesson-12-production-monitoring/README.md).

## Visszaállítás

`rollback.md` az eljárásleírás. Röviden: a visszaállítás útválasztási módosítás, nem újratelepítés. Állítsd az útvonalat az utolsó jól működő verzióra a következővel: `azd ai agent endpoint update`, majd ellenőrizd, melyik verzió válaszol. Ne töröld elhamarkodottan a hibás verziót. A Learn egyértelművé teszi, hogy a törlés nem visszaállítás.

## A folyamat megerősítése

| Gyakorlat | Miért fontos |
| --- | --- |
| Rögzíts minden műveletet teljes véglegesítési SHA-val, a verziót a sor végén megjegyzésként feltüntetve | A címkék változhatnak. Egy feltört címke a te jogosultságaiddal fut a folyamatban. |
| Hagyd, hogy a Dependabot frissítse a rögzítéseket | Lásd az alábbi kódrészletet. Együtt frissíti az SHA-t és a megjegyzést. |
| Kapcsold be a tárolóházirendet, amely megköveteli, hogy a műveletek teljes hosszúságú véglegesítési SHA-val legyenek rögzítve | A platform így elutasítja a nem rögzített műveleteket, nem pedig az ellenőrzésre bízza a felismerésüket. |
| `permissions: {}` a fájl tetején, majd feladatonként | Egy feladat nem kap meg semmit, amit nem kért. `id-token: write` csak az Azure-ba bejelentkező feladatoknál jelenik meg. |
| `persist-credentials: false` a checkout során | A feladat tokenje nem marad a checkoutolt tárolóban. |
| Soha ne használd a `pull_request_target` pull request kódjával | Titkokkal fut. Ezek a sablonok a következőt használják: `pull_request`. |
| Soha ne helyezz `${{ github.event.* }}` szöveget a következőbe: `run:` | A nem megbízható címek és ágak nevei shellkóddá válhatnak. Add át őket a következőn keresztül: `env:`. |
| Ne írasd ki a `azd env get-values` vagy a nyers `azd ai agent show` kimenetet | Ezek azonosítókat és végpontokat tartalmaznak. Csak a szükséges két mezőt írasd ki. |
| Ne tedd az azonosítókat olyan lépés `env:` blokkjába, amelyet nem tudsz elrejteni | A GitHub a lépés `env:` értékeit a napló elején jeleníti meg, ezért a sablonok fájlokon keresztül adják át a futásazonosítókat a `$RUNNER_TEMP`. |
| A következő módosításainak felülvizsgálata: `.github/workflows/` Code Owners révén | Egy ugyanabból a tárolóból érkező pull request módosíthatja azt a munkafolyamatot, amely Azure-hozzáférést kap. A `evaluation` környezet jóváhagyása a második védelmi intézkedés. |

A Dependabot csak a `.github/workflows/`alatti munkafolyamatokat olvassa be, ezért előbb másold át a sablonokat. Mentsd ezt a következőként: `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Hibaelhárítás

| Jelenség | Ok | Javítás |
| --- | --- | --- |
| `azure/login` hibával leáll: `AADSTS70021`, nincs egyező összevont identitásrekord | A feladat OIDC-alanyához nincs összevont hitelesítő adat. A `environment:` értéket használó feladatok környezetalanyt kapnak, a `azd pipeline config` pedig nem hoz létre ilyeneket. | Adj hozzá hitelesítő adatot ehhez: `repo:<owner>/<repo>:environment:<name>` ([3. lépés](#add-the-environment-credentials)). |
| `azure/login` nem tud azonosító tokent lekérni | A feladatból hiányzik a `id-token: write`. | Engedélyt csak ehhez a feladathoz adj hozzá. |
| `azd deploy` vagy a `azd ai agent delete` engedélyezési hibával leáll (jellemzően HTTP 403-as hibával) | Az identitásnak nincs Foundry User vagy Contributor szerepköre a projekten. | Rendeld hozzá mindkét szerepkört a projekt hatókörében. |
| `azd ai agent show` friss azd környezetben meghiúsul | `show` azokat az értékeket olvassa be, amelyeket a `azd deploy` ír be az azd környezetbe, egy friss futtatóban pedig ezek még nem léteznek. | Futtasd ezt: `show` után `azd deploy` ugyanabban a feladatban. `azd ai agent endpoint show` friss környezetben is működik. |
| `azd ai agent doctor` (a következő nélkül: `--local-only`) meghiúsul ezen: **A hosztolt ügynökök aktívak** | Az ügynök még nincs üzembe helyezve abban a projektben. | Futtasd ezt: `azd deploy`. A folyamat csak a következőt használja: `--local-only` az üzembe helyezés előtt. |
| „Álljon le, ha újabb véglegesítés érkezett” | Egy korábbi futást hagytál jóvá vagy futtattál újra. | A legújabb futást hagyd jóvá. A visszaállítás újbóli rögzítés, nem újrafuttatás: ([rollback.md](rollback.md)). |
| Egy smoke teszteset meghiúsul ezen: `contains_any` | Vagy valódi regresszió történt, vagy megváltozott a megfogalmazás. | Olvasd el a feladatnaplóban a választ, futtasd le ugyanazt az esetet a saját gépeden ([a 2. lépésben](#step-2-replay-the-smoke-cases)), majd javítsd az utasításokat vagy bővítsd a megengedett szavak körét. |
| Az értékelésben `errored` sor van | Az alapértelmezett válaszleképezés hibát jelez az eszközhívást tartalmazó soroknál. | Képezd le a következőt: `response` erre: `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` hibával leáll | Az első futáshoz szükség van az értékelés nevére és a `--path`. | Add meg a nevet, ahogy a munkafolyamat teszi. |
| A kapulépés 2-es kóddal lép ki | Minőségi küszöbérték sérült (lásd: [Kilépési kódok](#exit-codes)). | Olvasd el a feladat összefoglaló táblázatát, majd javítsd az ügynököt vagy a küszöbértéket. |
| `azd ai eval` figyelmeztet, hogy nem sikerült beolvasni a bővítmény állapotát | `delete` azd-projekten kívül futott. A figyelmeztetés ártalmatlan. | Hagyd figyelmen kívül. Ellenőrizd, hogy az értékelés törlődött-e. |
| Az értékelés HTTP 429-es hibába ütközik | A bírói üzembe helyezés kvótája kimerült. | Várj, majd futtasd újra; emeld meg a kvótát, vagy használj külön üzembe helyezést a CI-hez. |
| „Nincs teszt/test_*.py” hiba | Az ügynökhöz nincsenek egységtesztek. | Adj hozzá teszteket. Tesztek nélkül a folyamat nem ellenőriz semmit. |
| Hátramaradt ügynökök neve: `<agent>-pr<number>-<run id>` | A takarítási lépés nem futott le. | Töröld őket a Foundry portálon. |

## Takarítás

Ha gyakorlásként valódi folyamatot építettél, távolítsd el, amit létrehoztál:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Az első parancs törli az ügynököt, amelyet a `dev-onboarding` szolgáltatás a `azure.yaml` dokumentációja ismertet, az összes verziójával együtt. Futtasd az ügynök mappájában: az azd a szolgáltatás nevét a `azure.yaml`fájlból keresi ki, ezért elutasítja, ha az ügynök neve eltér a szolgáltatás nevétől. Egy verzió törléséhez add hozzá a `--version <number>` kapcsolót. `azd ai eval delete` eltávolítja az értékelést és a futásait, de az általa beolvasott adathalmazt nem. Azok az adathalmazok, amelyek neve `eval-data-<timestamp>` és soraik megfelelnek a `evals/dataset.jsonl` mintának, a projektben maradnak, ezért listázd és töröld őket is. Az adathalmaz-parancsok a különálló Béta `azure.ai.dataset` bővítményből származnak, a [9. lecke](../lesson-9-agent-optimizer/README.md#clean-up) pedig bemutatja a telepítését, a parancsokat, valamint azt, hogy miért kell törlés előtt ellenőrizni egy adathalmaz sorait az előtagjuk alapján. Ezután töröld a környezeteket a **Settings** > **Environments** részben, valamint a `AGENT_EVAL_ENABLED` változót, és távolítsd el a bemásolt munkafolyamatokat. Az alkalmazásregisztráció törlésével az összevont hitelesítő adatok is törlődnek.

## Ellenőrzés

Ellenőrizve 2026. december 10-én, az azd 1.40.2, a `azure.ai.agents` 1.3.1 és a `azure.ai.evaluations` 1.0.0-beta.2 (**béta**).

**Élő futtatás** egy eldobható Microsoft Foundry-projekten, a munkafolyamatok által futtatott parancsok kézi végrehajtásával, fejlesztői identitással:

- A 4. lecke `azure.yaml` átvétele egy próbamappába ezzel: `azd ai agent init --template`, majd `azd deploy --no-prompt`.
- Az öt smoke teszteset (5/5 sikeres), mind a [2. lépésben](#step-2-replay-the-smoke-cases) használt futtató szkripttel, mind a [`rollback.md`](rollback.md)fájlban szereplő egyszerű kéréssel, bashben és PowerShellben.
- A végpont egy verzióra állítása, egy új verzió üzembe helyezése, előléptetése, a kiszolgált verzió ellenőrzése ezen keresztül: `agent_reference.version`, visszaállítás, majd `azd ai agent delete --version`.
- A `.agentignore` módosítás: a 4. lecke saját `.agentignore`, `azd package` a kódcsomagba teszi a `azure.yaml` használatával. Ha a `azure.yaml` kizárása után módosítjuk a verzióválasztót és ismét futtatjuk a `azd deploy --no-prompt` parancsot, nem jön létre új verzió.
- Az értékelési kapu: `create`, `run start`, `run show --wait --fail-on`, `run output export`, valamint `delete`, beleértve a bizonyítékok szűrőjét, értékelőnkénti küszöbértéket és a kilépési kódokat.
- A pull requestenkénti ideiglenesügynök-folyamat, takarítással együtt.
- `azd ai agent doctor --local-only` (7 sikeres, 0 sikertelen, 8 kihagyott).

**Offline ellenőrzés:** `tests/test_agent_cicd.py` mindkét munkafolyamatot feldolgozza, és ellenőrzi a rögzített verziókat, az engedélyeket, az indítókat, a smoke teszteseteket, az értékelési fájlokat, a bizonyítékszűrőt, valamint az ebben a README-ben szereplő parancsokat és kapcsolókat. `actionlint` A ShellCheck 1.7.12 egyik sablonban sem jelzett hibát.

**Nem futtattuk:**

- Egy GitHub által üzemeltetett munkafolyamat-futtatás, ezért a környezet jóváhagyásai, a futtatóból történő OIDC-bejelentkezés, a párhuzamosság viselkedése, amíg egy feladat jóváhagyásra vár, és az artefaktumok feltöltése nem tesztelt.
- `azd pipeline config` és `az ad app federated-credential create`. A leírásuk a súgószövegből és az azd forráskódjából származik.
- A `microsoft/ai-agent-evals` művelet.
- Az Azure-szerepkörök minimális készlete. Az újrajátszáshoz fejlesztői identitást használtunk.
- Hogy az ügynök törlése az Entra-ügynök identitását is eltávolítja-e.
- Külön előkészítő és éles projektek. Az újrajátszáshoz egyetlen projektet használtunk mindkét szakaszhoz.

## Források

- [CI beállítása/CD hosztolt ügynökökhöz az Azure Developer CLI használatával](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (előzetes verzió)
- [CI beállítása/CD hosztolt ügynökhöz](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Értékelés futtatása GitHub Actionben](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (előzetes verzió)
- [Ügynökértékelések futtatása az azd CLI-vel](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (előzetes verzió)
- [A Microsoft Foundry értékelési bővítményének áttekintése](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Hosztolt ügynökök éles környezetbe helyezése az Azure Developer CLI használatával](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Hosztolt ügynökök kezelése](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Az ügynökfejlesztés életciklusa a Microsoft Foundryban](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hosztolt ügynökök a Foundry Agent Service-ben](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Modellkivezetési ütemterv](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Hitelesítés az Azure-ba GitHub Actionsből OpenID Connect használatával](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Az Azure Developer CLI CI/CD-támogatásának megismerése/CD-folyamatok](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Az azd 1.40.2 kiadási megjegyzései](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [A biztonság megerősítése OpenID Connect használatával](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Telepítési környezetek kezelése](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Biztonságos használati útmutató](https://docs.github.com/en/actions/reference/security/secure-use)
- [A műveletek naprakészen tartása Dependabot használatával](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Feltételek használata a feladatok végrehajtásának szabályozására](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) és [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Következő lépések

- Kövesd nyomon az ügynököt a kiadás után: [12. lecke: éles környezetű monitorozás](../lesson-12-production-monitoring/README.md).
- A következő kiadás előtt javítsd az ügynököt a nyomkövetési adatai alapján: [9. lecke: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Futtass ütemezett feladatokat az ügynöködön: [10. lecke: rutinok](../lesson-10-routines/README.md).
- Adj memóriát és készségeket az ügynöknek: [14. lecke: memória és készségek](../lesson-14-memory-and-skills/README.md).
- Tekintsd át újra magát a telepítést: [4. lecke](../lesson-4-agentdeployment/README.md) és [5. lecke](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->