# Õppetund 13: Agendid CI-ga tarnesse/CD

Õppetundides 4 ja 5 juurutasite arendajate sisseelamisagendi käsitsi, kasutades `azd deploy`. Esimeseks väljalaskeks sobib see hästi. Kümnendaks enam mitte: keegi ei mäleta, milline versioon töötab, keegi ei käivita kontrolle uuesti ja vigane viiba muudatus jõuab kasutajateni enne, kui keegi seda märkab.

Selles õppetunnis lisate samale agendile tarnekonveieri. Iga tõmbetaotlust hinnatakse. Iga ühendamine ehitatakse, testitakse, juurutatakse testkeskkonda, läbib suitsutestid ja viiakse tootmisse alles pärast inimese heakskiitu. Saate kaks kopeerimisvalmis GitHub Actionsi töövoogu, suitsutestide faili, mida saate oma sülearvutis uuesti käivitada, väikese hindamise ja tagasipööramise juhendi.

> **Olek:** kontrollitud 10. detsembril 2026. Laiendus `azd ai eval` käsk (laiendus `azure.ai.evaluations` 1.0.0-beta.2) ja `microsoft/ai-agent-evals` GitHub Action on **beetaversioon**, ning Learn CI/CD-juhiste osad hostitud agentide kohta on märgitud **(eelvaateks)**. Käsud ja väljund võivad muutuda. Learn-lehed on loetletud jaotises [Allikad](#sources).

> **Valideeritu:** ühenduseta teste failis `tests/test_agent_cicd.py` ja `actionlint` kontrollivad mõlemat töövoomalli. Töövoogudes kasutatavad käsud käivitati käsitsi uuesti ajutises Microsoft Foundry projektis, kasutades azd 1.40.2 ja `azure.ai.agents` 1.3.1. **GitHubi hostitud töövoogu ei käivitatud ning `azd pipeline config` ei käivitatud.** Täielik loend on jaotises [Valideeritu](#what-is-validated).

## Õpieesmärgid

Pärast seda õppetundi oskate:

- Selgitada, mille poolest agendi tarnimine erineb tavalise rakenduse tarnimisest.
- Seadistada paroolita GitHubi ja Azure'i vaheline sisselogimine (OIDC)ning teada täpselt, mida `azd pipeline config` loob.
- Seada tõmbetaotlustele värav, mis nõuab hindamise läbimise määra `azd ai eval`.
- Juurutada testkeskkonda, käivitada suitsutestid ja viia muudatus heakskiidu järel tootmisse, suunamata liiklust testimata versioonile.
- Pöörata muudatus tagasi, suunates lõpp-punkti teadaolevalt heale versioonile.
- Hoida konveier odava, kahjutuna kahvlitest tulevate tõmbetaotluste jaoks ja kaitstuna tarneahela rünnakute eest.

## Eeltingimused

| Vaja läheb | Põhjus |
| --- | --- |
| Õppetunni 4 hostitud agent, mis on vähemalt korra juurutatud | Konveier juurutab `lesson-4-agentdeployment/hosted-agent`. |
| [Õppetund 3](../lesson-3-agent-evals/README.md) (hindamiste) | Värav kasutab uuesti kohtuniku hinnangul põhinevate hindajate ideed. |
| GitHubi hoidla, mida saate hallata, ning keskkonnad | Keskkondades hoitakse heakskiite ja etappidepõhiseid muutujaid. GitHub Free'i paketis on keskkonnad saadaval ainult avalike hoidlate jaoks. |
| Azure Developer CLI (`azd`) 1.40.2 või uuem | Mallides on fikseeritud versioon 1.40.2. |
| Laiendus `azure.ai.agents` laiendus (1.3.1) | Installige see käsuga `azd extension install azure.ai.agents --version 1.3.1`. |
| Laiendus `azure.ai.evaluations` laiendus (**beetaversioon**, 1.0.0-beta.2) | Installige see käsuga `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Laienduspakett `microsoft.foundry` ei sisalda seda, seega installige see eraldi. |
| Python 3.13 | Õppetunni 4 agendi testid käivitatakse CI-s Python 3.13-ga. |
| GitHub CLI (`gh`) | Seab muutujad ja kontrollib toimingute versioonide fikseerimist. |
| `jq` ja `yq` (valikuline) | Töövoo samme saab oma arvutis uuesti käivitada. Mallid kasutavad koopiaid, mis on juba GitHubi hostitud käituskeskkondades olemas. |
| Õigus luua Microsoft Entra rakenduse registreering ja määrata Foundry projektile rolle | OIDC vajab konveieri jaoks identiteeti. Kui te ei saa seda ise teha, pöörduge administraatori poole. |

Mallid loevad mudeli juurutuse nime muutujast `MODEL_DEPLOYMENT` ning kursusel kasutatakse `gpt-5.1` vestluse jaoks ja hindamise kohtunikuna. Mudelid eemaldatakse kasutuselt avaldatud ajakava järgi, seega vaadake [mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) enne, kui valite konveieri jaoks juurutuse, mis töötab mitu kuud.

## Mille poolest agendi tarnimine erineb rakenduse tarnimisest

Agendi konveieris on samad etapid nagu mujalgi: ehitamine, testimine, juurutamine ja väljalase. Erinev on see, mida iga etapp tagada saab.

| Küsimus | Tavalise rakenduse konveier | Agendi konveier |
| --- | --- | --- |
| Mida läbitud test tähendab | Sama sisend, sama väljund. Kontrollitakse nende võrdsust. | Sama viiba sõnastus on iga kord erinev. **Suitsutestide juhtumid** kontrollivad agendi töökorrasoleku ja sihtotstarbekohasuse tõendamiseks ligikaudseid, tõstutundetuid alamstringe. Hindamine **hindamine** hindab kvaliteeti: kohtunikmudel hindab vastuseid andmestiku põhjal ning väravaks on läbimise määr, mitte „kõik roheline”. |
| Mis muutub ilma koodimuudatuseta | Peaaegu mitte midagi: sõltuvused on lukustatud. | Mudelijuurutuse (versioonid eemaldatakse kasutuselt, kvoodid muutuvad), tööriistade lõpp-punktid ja vektorpoodide sisu. Sama koodiversioon võib järgmisel nädalal teisiti käituda, seega käivitage kontrolle ka ajakava alusel ([Õppetund 12](../lesson-12-production-monitoring/README.md)). |
| Juurutamine või väljalase | Juurutamine on väljalase. | `azd deploy` loob uue muutmatu agendi **versiooni**. Agendi lõpp-punkt teenindab uusimat versiooni, kui te just üht kindlat versiooni ei määra. Väljalase tähendab marsruutimise muutmist, seega määrake esmalt tootmisversioon. |
| Tagasipööramine | Juurutage vana järk uuesti. | Suunake lõpp-punkt vanemale versioonile. Versioonid säilivad seni, kuni need kustutate, ja versiooninumbreid ei kasutata kunagi uuesti. |
| Identiteedid | Üks juurutusidentiteet. | Konveieri identiteet teostab juurutamise. Iga agendi enda identiteet kutsub käitusajal mudeleid ja tööriistu. Andke igale identiteedile ainult vajalikud rollid. |
| Keskkonnad | Sageli üks rakendus mitme pesaga. | Learn soovitab igale keskkonnale eraldi Foundry projekti. |
| Testkäivituse maksumus | Protsessori minutid. | Ka mudeli tokenid. Selle õppetunni korduskäivituses kulus viierealisele hindamisele umbes 10 000–12 000 kohtunikutokenit ja ligikaudu minut. |

## Selle õppetunni sisu

| Töövoog | Kirjeldus |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Tõukamine harusse `main`: ehitamine ja testimine, testkeskkonda juurutamine, suitsutestid ning seejärel heakskiidu järel tootmisse viimine. |
| `workflows/evaluate-agent.yml` | Tõmbetaotluse värav: kõigile käivitatakse ühenduseta kontrollid, sama hoidla tõmbetaotlustele ka reaalajas hindamine. |
| `smoke-cases.json` | Viis uuesti käivitatavat suitsutesti juhtumit kursuse suitsutestide töövoo vormingus. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Hindamise määratlus ja selle viierealine andmestik. |
| `evals/evidence.jq` | Koostab tõendusmaterjali faili lubatud loendi põhjal, nii et agendi vastused ei lahku kunagi käivitusest. |
| `rollback.md` | Tagasipööramise juhend. |

Töövood asuvad selles kaustas, mitte hoidlas `.github/workflows/`, seega neid kursusehoidlas kunagi ei käivitata. Kasutamiseks kopeerige need oma hoidlasse ([5. samm](#step-5-copy-and-adapt-the-templates)).

## Konveieri ülevaade

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Värav | Asukoht | Konveier peatub, kui |
| --- | --- | --- |
| Ühikutestid | `build-test`, `offline-checks` | mõni agendi test ebaõnnestub või agendil pole teste. |
| `azd ai agent doctor --local-only` | `build-test` | projekti määratlus või pakkimisfailid on vigased. Azure'i sisselogimist pole vaja. |
| Suitsutestide juhtumid | `deploy-staging`, `promote-production` | juurutatud versioon ei vasta või väljub oma rolli piiridest. |
| Hindamise läbimise määr | `live-eval` | alla 80 protsendi ridadest läbib testi. |
| Keskkonna heakskiit | `evaluation`, `production` | nõutud ülevaataja pole heaks kiitnud. |
| Teenindatava versiooni kontroll | `promote-production` | lõpp-punkt ei teeninda äsja tootmisse viidud versiooni. |

## 1. samm: käivitage kontrollid oma arvutis

Käivitage samad toimingud, mida teeb `build-test` töö, et ebaõnnestunud konveier teid ootamatult ei üllataks.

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

Seejärel käivitage ühenduseta projekti kontroll. Sisselogimist pole vaja: Foundry projekti asemel kasutatakse kohatäitjaid.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Käsk väljub koodiga 0, kui vähemalt üks kontroll läbis ja ükski ei ebaõnnestunud; koodiga 1, kui mõni kontroll ebaõnnestus; ning koodiga 2, kui kõik kontrollid jäeti vahele. `azd env new` muudab uue keskkonna vaikekeskkonnaks, seega kustutage lõpetamisel kaust `.azure/offline` ja käivitage käsk `azd env select <your-environment>` et naasta enda keskkonna juurde.

## 2. samm: käivitage suitsutestide juhtumid uuesti

`smoke-cases.json` on sama vorminguga nagu fail, mida kasutab kursuse suitsutestide töövoog. Iga juhtum saadab viiba agendi Responses-lõpp-punkti ja kontrollib vastust:

| Kontroll | Tähendus |
| --- | --- |
| `status` | HTTP-olek peab vastama nõutule. |
| `contains_any` | Vähemalt üks sõnadest peab vastuses esinema. |
| `contains_all` | Kõik sõnad peavad vastuses esinema. |
| `contains_none` | Ükski sõna ei tohi vastuses esineda. |

Võrdlemisel eiratakse tõstutundlikkust, seega võib agent vastuse ümber sõnastada. `save_response_id_as` ja `use_previous_response_id` seovad kaks vooru kokku, nii nagu `threading-turn-2` kontrollib, kas agent mäletab, mida ütlesite.

Hoidke suitsutestide juhtumite arv väike ja kulud madalad. Need tõendavad, et agent töötab ja püsib oma rolli piires. Hindamine mõõdab kvaliteeti.

Konveier käivitab need juhtumid toiminguga `JFolberth/ai-smoketest` . Sama käivitusskripti saate oma sülearvutis käitada, fikseerides sama sissekande. Esmalt juurutage agent ja lugege loodud versiooni:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Käsu `show` väljund sisaldab ID-sid, seega lugege ainult vajalikke välju: `name`, `version` ja `status`.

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

Asendage `--agent-version 1` teatatud versiooniga `show` . Jätke lipp välja, et testida lõpp-punkti teenindatavat versiooni. Määrake `FOUNDRY_PROJECT_ENDPOINT` väärtuseks `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Kui olete lõpetanud, kustutage `smoke-tests.py` . See on allalaaditud koopia, mitte õppetunni osa.

## 3. samm: laske GitHubil Azure'i sisse logida ilma salajase võtmeta

OpenID Connect (OIDC) võimaldab töövoos vahetada lühiajalise GitHubi loa Azure'i loa vastu. Parooli pole vaja talletada. Azure usaldab **liitidentiteedi mandaati** mis ütleb: selle hoidla ja selle subjektiga tokenid võivad tegutseda selle rakendusena. Toiming `azure/login` teeb vahetuse. `azd config set auth.useAzCliAuth true` Seejärel paneb azd Azure CLI seanssi uuesti kasutama.

Identiteedi loomiseks on kaks võimalust:

| | `azd pipeline config` | Käsitsi (portaalis või `az`) |
| --- | --- | --- |
| Töömaht | Üks interaktiivne käsk. | Rohkem samme. |
| Rollid | Määrab vaikimisi tellimusele rollid Contributor ja User Access Administrator. `--principal-role` muudab rolle. | Määrate Learnis loetletud rollid: **Foundry User** ja **Contributor** Foundry projektis. |
| Liitidentiteedi mandaadid | Ainult haru- ja tõmbetaotluste subjektid. | Üks iga kasutatava subjekti jaoks, sealhulgas keskkondade jaoks. |
| Muutujad | Kirjutab hoidla muutujad. | Kirjutate need ise. |
| Sobib hästi | õppimiseks liivakasti tellimuses. | ühiskasutatavate ja tootmistellimuste jaoks. |

### Mida `azd pipeline config` teeb

`azd pipeline config` on interaktiivne. Seda ei saa käivitada koos lipuga `--no-prompt`, isegi kui azd lülitab CI-s ise viipade küsimise välja. Kuna see muudab teie rentnikku, siis see õppetund **ei** käivitanud seda. Alljärgnev kirjeldus põhineb käsu abiteabel ja azd 1.40.2 lähtekoodil.

```bash
azd pipeline config
```

Käsk:

1. loob või kasutab uuesti (`--principal-id`, `--principal-name`)Microsoft Entra rakenduse registreeringut ja teenusepõhimõtet.
2. Määrab sellele rollid. Vaikimisi on need Contributor ja User Access Administrator teie tellimuses, mida juurutuskonveier vajab palju vähem.
3. Lisab liitidentiteedi mandaadid väljastajaga `https://token.actions.githubusercontent.com` ja sihtrühmaga `api://AzureADTokenExchange`. Subjektideks on `repo:<owner>/<repo>:pull_request`, teie praegune haru ja `main`.
4. Seab hoidla **muutujad**, mitte saladused: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ja `AZURE_CLIENT_ID`. Need ID-d pole mandaadid. Saladused pärinevad ainult asukohast `pipeline.secrets` jaotises `azure.yaml`.
5. Lisab algse `.github/workflows/azure-dev.yml` kui teie hoidlas seda veel pole. See pole versioonile fikseeritud ning selle ülemisel tasemel on `id-token: write`, seega kasutage selle õppetunni malle.

See **ei** loo GitHubi keskkondade jaoks födereeritud mandaate. Kui kasutasid vanemat azd versiooni ja su Bicepi või Terraformi parameetrid sisaldavad jutumärke, kaldkriipse või reavahetusi, käivita see pärast azd versioonile 1.40.2 uuendamist uuesti, sest selles väljalaskes muudeti nende väärtuste talletamise viisi (vaata väljalaskemärkmeid jaotises [Allikad](#sources)).

Ära kasuta `--auth-type client-credentials` selle konveieri jaoks. See loob pika kehtivusajaga saladuse, mida OIDC just väldib.

### Lisa keskkonna mandaadid

Töö, mis määrab `environment:` saab OIDC subjekti `repo:<owner>/<repo>:environment:<name>`. Mallide kõik kolm keskkonda vajavad oma födereeritud mandaati:

| Töö | Keskkond | Subjekt |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salvesta see nimega `credential-production.json`, seejärel korda sama ülejäänud kahe puhul, kasutades kummagi enda nime ja subjekti. Seda sammu õppetunni käigus ei tehtud:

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

Seejärel anna identiteedile Learnis koodi juurutamiseks loetletud rollid, **Foundry User** ja **Contributor**, siht-Foundry projektis. Määra ulatuseks projekt, mitte tellimus. Konteinerite juurutamiseks on vaja Azure Container Registry lisarolle. Kasuta tootmiskeskkonna jaoks eraldi Foundry projekti ja võimaluse korral ka eraldi identiteeti.

## 4. samm: loo keskkonnad ja muutujad

Loo keskkonnad jaotises **Sätted** > **Keskkonnad**:

| Keskkond | Kasutuskoht | Kaitse |
| --- | --- | --- |
| `evaluation` | Tõmbetaotluse reaalajas hindamine | Nõutavad kinnitajad. Sama hoidla tõmbetaotlusega saab töövoo faili muuta, seega on see kinnitus kontroll, mis takistab läbivaatamata koodil Azure'i jõudmist. |
| `staging` | Juuruta testkeskkonda | Juurutusharud: `main` ainult. |
| `production` | Vii tootmiskeskkonda | Nõutavad kinnitajad (kuni kuus), **Keela enda töö kinnitamine**, juurutusharud: `main` ainult. |

Töö `environment:` määrab, millise keskkonna muutujaid ja saladusi see loeb, ning keskkonna saladused jõuavad tööni alles pärast kinnituste saamist. Seetõttu loevad mallid Foundry väärtused igast keskkonnast. Ainus erand on `AGENT_EVAL_ENABLED`: `live-eval` töö `if:` hinnatakse enne, kui selle keskkond on teada, seega peab see lüliti olema hoidla **muutuja** .

Lisa need muutujad **igasse** keskkonda, kasutades selle keskkonna enda väärtusi. Kasuta `gh variable set` või sätete lehte:

| Nimi | Väärtus |
| --- | --- |
| `AZURE_CLIENT_ID` | Rakenduse registreeringu rakenduse (kliendi) ID. |
| `AZURE_TENANT_ID` | Sinu Entra rentniku ID. |
| `AZURE_SUBSCRIPTION_ID` | Tellimus, milles asub Foundry projekt. |
| `AZURE_LOCATION` | Projekti regioon, näiteks `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projekti Azure'i ressursi ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | mudeli juurutuse nimi selles projektis, näiteks `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorpood, mida 4. õppetunni agent otsib. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Seejärel lülita reaalajas hindamine sisse. See on välja lülitatud, kuni määrad selle hoidlamuutuja:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Saladused või muutujad?

| Väärtus | Salvesta kujul | Põhjus |
| --- | --- | --- |
| Kliendi, rentniku ja tellimuse ID-d | Muutuja (või keskkonna saladusena, kui sinu organisatsioon seda eelistab) | Need tuvastavad identiteedi. Need ei ole mandaadid: födereeritud mandaadi subjekt määrab, kes saab sisse logida. Mallid loevad `secrets.X || vars.X`, seega sobib kumbki variant. |
| Foundry lõpp-punkt, projekti ID, mudeli nimi | Muutuja | Konfiguratsioon. |
| Paroolid, võtmed, kliendi saladused | Mitte kusagil. | OIDC kõrvaldab need. Kui lisad mõne, salvesta see keskkonna saladusena ja ära seda kunagi väljasta. |

## 5. samm: kopeeri mallid ja kohanda neid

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

Muuda enne üleslükkamist järgmist:

| Asukoht | Mida |
| --- | --- |
| `env:` iga faili alguses | `AGENT_DIR`, `SERVICE` (teenuse nimi failis `azure.yaml`), `SMOKE_CASES`ja fikseeritud versioonid. |
| `paths:` filtreid | Filtrid ei saa lugeda `env`, seega muuda ka sõnasõnalisi failiteid. |
| `PASS_RATE`, `MAX_ROWS` | Värava lävend ja andmestiku suuruse piirang failis `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ning enda andmestik. |

Iga mallis olev toiming on fikseeritud täieliku sissekandmise SHA-ga, mille versioon on toodud lõpus kommentaarina. Kontrolli iga fikseeritud versiooni ise. Käsk kuvab sissekande, millele silt viitab:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Käsku `actions/checkout` asukohas `v7.0.1` kuvab see `3d3c42e5aac5ba805825da76410c181273ba90b1`, mis on mallides kasutatav väärtus.

## Kuidas juurutamise töövoog töötab

`deploy-hosted-agent.yml` käivitub üleslükkamisel `main` , mis muudab agenti, suitsuteste või töövoogu, ning käsitsi käivitamisel. Töövoo ülataseme `permissions` on tühjad. Iga töö küsib ainult seda, mida vajab, ning ainult kaks juurutustööd saavad `id-token: write`.

### Ehita ja testi

`build-test` ei pääse Azure'ile ligi. See paigaldab agendi sõltuvused, käivitab selle ühiktestid (ja ebaõnnestub, kui teste pole, sest ilma testideta konveier ei kontrolli midagi), valideerib `smoke-cases.json` abil `jq`ja käivitab seejärel `azd ai agent doctor --local-only` kohatäiteväärtustega.

### Juuruta testkeskkonda

`deploy-staging` käivitub `staging` keskkonnas ükshaaval (`cancel-in-progress: false`, nii et uuem käivitus ootab ega katkesta juurutamist poole pealt). See logib sisse OIDC abil ja seejärel:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` käivitub uuel käivitajal, seega määrab töövoog kõik väärtused, mida agendi `azure.yaml` vajab: rentniku, projekti lõpp-punkti ja ID, mudeli juurutuse ning vektorpoe. Töövoog kirjutab `show` väljundi faili asukoha all `$RUNNER_TEMP` ning väljastab ainult versiooni ja oleku. Olek peab olema `active`. Seejärel käivitatakse suitsutestid täpselt selle versiooni vastu.

Enne juurutamist kontrollib töövoog, et `azure.yaml` oleks agendi failis `.agentignore`. azd pakendab `azure.yaml` koos koodiga, kui sa seda välja ei jäta, ning tootmistöö muudab käivitaja töökaustas faili `azure.yaml` . Ilma selle väljajätmiseta muudaks marsruudimuudatus paketti ja looks uue versiooni.

### Vii tootmiskeskkonda

`promote-production` ootab kinnitajat. Kinnitaja võib kinnitada alles mitu tundi pärast üleslükkamist, seega alustab töö kaitsemeetmega: kui `main` sisaldab uuemat sissekannet kui see, millest praegune käivitus ehitati, siis töö peatub. Kinnita selle asemel uuem käivitus. Seejärel:

1. **Leia praegune tootmiskeskkonna versioon.** Uuel käivitajal puudub agendi azd-olek, seega küsib töö Foundry REST API-lt, millist versiooni lõpp-punkt teenindab. 404 tähendab, et see on esimene väljalase.
2. **Kinnita tootmiskeskkonnas see versioon.** Lõpp-punkt kasutab uusimat versiooni, kui versioonivalija ei määra teisiti, ning `azd deploy` rakendab valijat failis `azure.yaml`. Seega kirjutab töö praegusele versioonile 100-protsendilise reegli faili `azure.yaml`, käivitab seejärel `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ja kontrollib tulemust käsuga `azd ai agent endpoint show "$SERVICE" -o json`. Uut versiooni ei looda.
3. **Juuruta kandidaat.** `azd deploy --no-prompt` loob uue versiooni. Tootmiskeskkond teenindab endiselt fikseeritud versiooni.
4. **Testi kandidaati suitsutestidega** versioonile fikseeritud seansi kaudu. Fikseeritud seanss kasutab kandidaati seni, kuni selle arvutus kestab. Pärast jõudeoleku ajalõppu (vaikimisi 15 minutit) jätkub seanss lõpp-punkti versiooniga.
5. **Vii tootmiskeskkonda.** Kirjuta kandidaadile 100-protsendiline reegel ja käivita `endpoint update` uuesti.
6. **Kontrolli.** Uus päring ilma seansita peab tulema ülendatud versioonist. Vastus näitab versiooni väljal `agent_reference.version`.
7. **Testi uuesti nii, nagu kliendid seda näevad**, ilma versioonita.
8. **Tõrke korral taasta eelmine versioon.** Kui mõni ülendamisjärgne samm ebaõnnestub, fikseerib töö uuesti eelmise versiooni. See ei kustuta kunagi kandidaati. Vaata [rollback.md](rollback.md).

Olulised on kolm üksikasja, mida selle õppetunni korduskäivitus kõiki kinnitas:

- Valija on sõnasõnaline. azd ei laienda `${VAR}` failis `agentEndpoint`, seega muudab töö faili käivitaja töökaustas. Muudatust ei salvestata kunagi sissekandena.
- Valija aktsepteerib üht 100-protsendilist reeglit. Kahe reegli vaheline jaotus lükati tagasi HTTP 400-ga, seega suunavad mallid kogu liikluse ühele versioonile.
- Esimest väljalaset ei saa väravaga kaitsta. Fikseeritavat versiooni pole ja vaikevalija teenindab uusimat versiooni. Kinnitamine ja testkeskkonna suitsutest kaitsevad seda siiski.

## 6. samm: sea tõmbetaotluste hindamine väravaks

`evaluate-agent.yml` sisaldab kaht tööd.

**`offline-checks`** käivitub iga tõmbetaotluse puhul, sealhulgas välisrepositooriumidest pärinevate puhul. See käivitab agendi testid, valideerib suitsutestid, kontrollib, et hindamise määratlusel oleks üks agendi sihtmärk ja vähemalt üks hindaja, ning ebaõnnestub, kui andmestik on tühi, sisaldab ilma `query`väljata rida või üle `MAX_ROWS` rea. See ei kuluta tokeneid.

**`live-eval`** käivitub ainult siis, kui kõik järgmised tingimused on täidetud: hoidla muutuja `AGENT_EVAL_ENABLED` on `true`, tõmbetaotlus pärineb samast hoidlast, see pole mustand ja autor pole Dependabot. Välisrepositooriumide ja Dependaboti tõmbetaotlused ei saa saladusi ega OIDC-luba, seega ei jõua need kunagi selle tööni. Töö:

1. Juurutab tõmbetaotluse koodi **ajutise agendina** nimega `<agent>-pr<number>-<run id>`, andes teenusele uue nime käivitaja koopias failist `azure.yaml`. Iga tõmbetaotlus testib oma koodi ega puuduta kunagi päris agenti.
2. Testib ajutist agenti suitsutestidega. Viis odavat päringut tõendavad, et juurutus töötab, enne kui hindamine kohtuniku tokeneid kulutab.
3. Registreerib hindamise käivitusele kordumatu nimega, käivitab selle ja ootab:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Koostab **tõendusmaterjali** artefakti käsuga `evals/evidence.jq`, kirjutab töö juurde kokkuvõtliku tabeli ja märgib kontrolli ebaõnnestunuks, kui värav ei läbinud.
5. Kustutab hindamise ja ajutise agendi alati, ka tõrke või tühistamise korral:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Kuidas läbimise määr töötab

`--fail-on "pass-rate=0.8"` jagab läbinud read kõigi ridade arvuga. Ebaõnnestunud, vigased ja vahele jäetud read lähevad kõik tulemuse arvestusse, seega maksab üks vigane rida sama palju kui üks vale vastus.

Määratlus failis `evals/azure.eval.yaml` kasutab sisseehitatud `builtin.relevance` hindajat, mis annab igale vastusele hinde 1 kuni 5. Rida läbib, kui selle hinne saavutab hindaja lävendi, mis on 3, kui sa ei määra `initializationParameters.threshold`. Korduskäivitus kinnitas, et hindajapõhist lävendit arvestatakse. Hindamismudel pärineb failist `MODEL_DEPLOYMENT`, seega pole käivitamiseks muud juurutust vaja.

Korduskäivituses kulus aega kahele üksikasjale:

- **Vasta vastus väljale `{{sample.output_text}}`.** Vaikimisi vastendus saadab `sample.output_items`, mis annab vea ridadel, kus agent kutsus majutatud MCP-tööriista. Vigased read lähevad läbimise määra arvestusse.
- **Kasuta esimese käivituse jaoks hindamise nime, mitte ID-d.** `azd ai eval run start` vajab `--eval <name>` ja `--path`. Uue käivitaja `create` loob alati uue hindamisrühma, mistõttu saab iga käivitus oma nime ja rühm kustutatakse.

### Väljumiskoodid

Learn ütleb, et käsk väljub koodiga 1 nii kvaliteediprobleemi kui ka töövea korral. Korduskäivitusel väljus azd 1.40.2 koos versiooniga `azure.ai.evaluations` 1.0.0-beta.2 koodiga **2** kvaliteediprobleemi korral ja **1** töövea korral. Töövoog käsitleb iga nullist erinevat väljumiskoodi tõrkena, seega pole see nende erinevustest sõltuv. Sinu enda skriptid peaksid tegema sama.

### Mida tõendusmaterjal sisaldab

Toorekspordis on agendi täielikud vastused, aruande link ja kasutajanimi, seega töövoog ei laadi seda kunagi üles. `evals/evidence.jq` kopeerib ainult lubatud loendi: värava sätted, käivituse oleku ja loendused, tokenite kasutuse ning iga rea kohta päringu, agendi versiooni, hindaja, skoori, lävendi, sildi ja kohtuniku põhjenduse, mis on kärbitud 300 märgini. Põhjendus võib tsiteerida mõnda sõna vastusest, seega käsitle seda faili tundlikuna. Seda säilitatakse 14 päeva. Toorfailid kustutatakse puhastamise etapis.

### Käivita värav ise

Enne CI usaldamist käivita värav juurutatud agendi vastu. `evals/azure.eval.yaml` sihtmärke `dev-onboarding`.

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

Võta `<run-id>` väljundist. Edasta värava väljumiskood käsule `run start` sisaldab täielikke vastuseid ja aruande linki, seega on see git-ignooritav. Kustuta see, kui oled lõpetanud. PowerShellis asenda `--arg gate_exit`. `export.json` väärtusega `"$FOUNDRY_PROJECT_ENDPOINT"` ja kasuta `$env:FOUNDRY_PROJECT_ENDPOINT` käsuga. `cd lesson-13-agent-cicd\evals`.

### Alternatiivid (Beeta)

Learn kirjeldab ka `microsoft/ai-agent-evals` GitHubi toimingut (`v3-beta`), mis võtab agendi ID-d `name:version`-dena. See on **beetaversioon**, see on muutuv silt ja selles õppetükis seda ei käivitatud. Kui otsustad selle kasutusele võtta, kinnita see üle vaadatud commit'ile nagu kõik teisedki siin kasutatavad toimingud.

### Märkus Evalsi API kohta

OpenAI Pythoni SDK kuvab teate, et OpenAI platvormi Evalsi API on aegunud ja suletakse 30. novembril 2026. Selle õppetüki hindamiskäivitused õnnestusid siiski 10. detsembril 2026 ning sel päeval kontrollitud Learn’i lehtedel `azd ai eval` ja GitHubi toimingu kohta aegumisest ei mainita. Selles õppetükis kasutatakse `azd ai eval`teed, mida Learn dokumenteerib torujuhtmete jaoks. Enne selle kasutamisele rajamist vaata [allikad](#sources) Learn’i lehed uuesti üle ja jälgi võimalikke muudatusi.

## Harukaitse

Kaitse `main` jaotises **Settings** > **Branches** (või reeglistikus):

- Nõua enne ühendamist tõmbetaotlust ja Code Ownersi heakskiitu. Lisa `CODEOWNERS` kirje `.github/workflows/` et töövoo muudatused vaataksid üle torujuhtme eest vastutajad.
- Nõua olekukontrolle **Võrguühenduseta kontrollid** ja **Hinda tõmbetaotluses olevat agenti**.
- Nõua enne ühendamist harude ajakohasust.
- Blokeeri sundlükke ja kustutamisi.

Nõutav töö, mis on **vahele jäetud** annab olekuks `Success` ega takista ühendamist. Nii pääsevad reaalajas väravast läbi kahvli tõmbetaotlused, mustandina tõmbetaotlused ja määramata `AGENT_EVAL_ENABLED` . Kahvlist tehtud kaastööde puhul vaata muudatus üle ja lükka haru seejärel oma hoidlasse, nii et tõmbetaotlus pärineb samast hoidlast ja värav käivitatakse. Käsitle puuduolevat `AGENT_EVAL_ENABLED` väljalülitatud väravana, mitte läbitud väravana.

## Kulude haldus

| Võte | Kuidas mallid seda kasutavad |
| --- | --- |
| Teefiltrid | Mõlemad töövood käivituvad ainult siis, kui agenti, hindamist, suitsuteste või töövoo faili muudetakse. |
| Samaaegsus | Hindamine tühistab sama tõmbetaotluse varasema käivituse. Juurutustööd pannakse järjekorda, et juurutust poole pealt ei katkestataks. |
| Vahelejätmise reeglid | Mustandina tõmbetaotlused, kahvli tõmbetaotlused ja Dependaboti tõmbetaotlused ei käivita kunagi reaalajas tööd. |
| Lüliti | Reaalajas töö jääb väljalülitatuks, kuni `AGENT_EVAL_ENABLED` on `true`. |
| Ridade ülempiir | `MAX_ROWS` (25) ebaõnnestub võrguühenduseta töö enne tokenite kulutamist. |
| Väikesed andmestikud | Viie reaga hindamine kasutas umbes 10 000–12 000 kohtuniku tokenit ja kestis 50–75 sekundit. |

Kohtuniku päringud lähevad juurutuse minutipõhise tokenikvoodi arvestusse, seega võivad kaks samal ajal hindamist käivitavat tõmbetaotlust väikeses juurutuses saada HTTP 429 veateate. Kui nii juhtub, kasuta CI jaoks eraldi juurutust. Kui käitaja sureb enne puhastusetappi, jäävad ajutine agent ja hindamine alles. Korista aeg-ajalt allesjäänud ressursid: agentide nimed on `<agent>-pr<number>-<run id>`ja hindamiste nimed `pr<number>-<run id>-<attempt>`. Hindamise kustutamine ei kustuta loetud andmestikku: pärast selle õppetüki käskude uuesti käivitamist olid projektis alles andmestikud nimega `eval-data-<timestamp>` mille read vastasid `evals/dataset.jsonl` — korista ka need ära (vt [Puhastamine](#clean-up)). Ära käivita tõmbetaotluse väravaid ajakava alusel uuesti. Tootmise pidev hindamine on [Õppetükk 12](../lesson-12-production-monitoring/README.md).

## Tagasipööramine

`rollback.md` on juhend. Lühidalt: tagasipööramine on marsruutimise muudatus, mitte kordusjuurutus. Määra lõpp-punkti versiooniks viimane toimiv versioon käsuga `azd ai agent endpoint update`ja seejärel kontrolli, milline versioon vastab. Ära kiirusta vigast versiooni kustutama. Learn ütleb sõnaselgelt, et kustutamine ei ole tagasipööramine.

## Tee torujuhe turvalisemaks

| Tava | Põhjus |
| --- | --- |
| Kinnita iga toiming täieliku commit SHA-ga ja lisa versioon lõpus kommentaarina | Sildid muutuvad. Ohustatud silt käivitub sinu torujuhtmes sinu õigustega. |
| Lase Dependabotil kinnitusi uuendada | Vaata allolevat koodinäidet. See uuendab korraga nii SHA-d kui ka kommentaari. |
| Lülita sisse hoidla reegel, mis nõuab toimingute puhul täielikku commit SHA-d | Seejärel lükkab platvorm kinnitamata toimingu tagasi, selle asemel et loota ülevaatusele. |
| `permissions: {}` töö alguses, seejärel iga töö jaoks eraldi | Töö ei saa midagi, mida ta pole küsinud. `id-token: write` esineb ainult töödes, mis logivad Azure'i sisse. |
| `persist-credentials: false` väljavõtte tegemisel | Töö tokenit ei jäeta väljavõetud hoidlasse. |
| Ära kunagi kasuta `pull_request_target` tõmbetaotlusest pärineva koodiga | See käivitatakse saladustega. Nendes mallides kasutatakse `pull_request`. |
| Ära kunagi pane `${{ github.event.* }}` teksti sisse `run:` | Usaldamata pealkirjad ja harude nimed muutuvad shelli koodiks. Anna need edasi käsu kaudu `env:`. |
| Ära väljasta `azd env get-values` ega toorest `azd ai agent show` väljundit | Need sisaldavad ID-sid ja lõpp-punkte. Kuva ainult kaks vajalikku välja. |
| Hoia ID-d eemal etapi `env:` plokkidest, mida ei saa peita | GitHub kuvab etapi `env:` väärtused logi alguses, seega edastavad mallid käivituse ID-d failide kaudu asukohas `$RUNNER_TEMP`. |
| Vaata muudatused üle `.github/workflows/` Code Ownersi kaudu | Sama hoidla tõmbetaotlus võib muuta töövoogu, millel on Azure'i juurdepääs. Keskkonna `evaluation` heakskiit on teine kaitsemeede. |

Dependabot loeb töövooge ainult asukohas `.github/workflows/`, seega kopeeri kõigepealt mallid. Salvesta see nimega `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Tõrkeotsing

| Sümptom | Põhjus | Lahendus |
| --- | --- | --- |
| `azure/login` ebaõnnestub teatega `AADSTS70021`, sobivat federatiivse identiteedi kirjet pole | Töö OIDC teema jaoks pole federatiivset mandaati. Tööd, mis kasutavad `environment:` kasutavad keskkonna teemat ja `azd pipeline config` neid ei loo. | Lisa mandaat jaoks `repo:<owner>/<repo>:environment:<name>` ([samm 3](#add-the-environment-credentials)). |
| `azure/login` ei saa ID-tokenit | Tööl puudub `id-token: write`. | Lisa õigus ainult sellele tööle. |
| `azd deploy` või `azd ai agent delete` ebaõnnestub autoriseerimisveaga (tavaliselt HTTP 403) | Identiteedil puudub projektis Foundry Useri või Contributor'i roll. | Määra mõlemad rollid projekti ulatuses. |
| `azd ai agent show` ebaõnnestub värskes azd-keskkonnas | `show` loeb väärtusi, mida `azd deploy` kirjutab azd-keskkonda, kuid värskel käitajal pole neid veel. | Käivita `show` pärast `azd deploy` samas töös. `azd ai agent endpoint show` töötab värskes keskkonnas. |
| `azd ai agent doctor` (ilma `--local-only`) ebaõnnestub käsuga **Hostitud agendid on aktiivsed** | Agent pole veel sellesse projekti juurutatud. | Käivita `azd deploy`. Torujuhe kasutab ainult `--local-only` enne juurutamist. |
| „Peata, kui uus commit on lisandunud” | Kiitsid heaks või käivitasid uuesti vanema käivituse. | Kiida heaks uusim käivitus. Tagasipööramine tähendab versiooni uuesti kinnitamist, mitte korduskäivitamist ([rollback.md](rollback.md)). |
| Suitsutest ebaõnnestub sammul `contains_any` | Tegu on kas tegeliku regressiooni või muutunud sõnastusega. | Loe töö logis vastust, käivita sama juhtum oma sülearvutist ([samm 2](#step-2-replay-the-smoke-cases))ja paranda seejärel juhiseid või laienda sobivaid sõnu. |
| Hindamisel on `errored` rida | Vaikimisi vastenduses tekib tööriistakutse ridade puhul viga. | Vastaendus `response` väärtusele `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ebaõnnestub | Esimesel käivitusel on vaja hindamise nime ja `--path`. | Edasta nimi, nagu töövoog teeb. |
| Värava etapp väljub koodiga 2 | Kvaliteedinõue jäi täitmata (vt [Väljumiskoodid](#exit-codes)). | Loe töö kokkuvõtte tabelit ja paranda seejärel agenti või lävendit. |
| `azd ai eval` hoiatab, et laienduse olekut ei saanud lugeda | `delete` käivitati väljaspool azd-projekti. Hoiatus on kahjutu. | Eira seda. Kontrolli, kas hindamine on kustutatud. |
| Hindamisel tekib HTTP 429 | Kohtuniku juurutuse kvoot on ammendatud. | Oota ja käivita uuesti, suurenda kvooti või kasuta CI jaoks eraldi juurutust. |
| „No tests/test_*.py” tõrge | Agendil pole ühikteste. | Lisa testid. Testideta torujuhe ei kontrolli midagi. |
| Allesjäänud agendid nimega `<agent>-pr<number>-<run id>` | Puhastusetappi ei käivitatud. | Kustuta need Foundry portaalis. |

## Puhastamine

Kui ehitasid harjutamiseks päris torujuhtme, eemalda loodud ressursid:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Esimene käsk kustutab agendi, mida `dev-onboarding` teenus `azure.yaml` kirjeldab, koos kõigi selle versioonidega. Käivita see agendi kaustas: azd otsib teenuse nime üles failist `azure.yaml`, seega lükatakse tagasi agendi nimi, mis erineb teenuse nimest. Lisa `--version <number>` ühe versiooni kustutamiseks. `azd ai eval delete` eemaldab hindamise ja selle käivitused, mitte loetud andmestikku. Andmestikud nimega `eval-data-<timestamp>` mille read vastavad sinu `evals/dataset.jsonl` jäävad projekti alles, seega loetle ja kustuta ka need. Andmestikukäsud pärinevad eraldi beeta `azure.ai.dataset` laiendusest ja [Õppetükk 9](../lesson-9-agent-optimizer/README.md#clean-up) näitab, kuidas see installida, milliseid käske kasutada ning miks tuleks enne eesliite järgi kustutamist andmestiku read üle kontrollida. Seejärel kustuta keskkonnad jaotises **Settings** > **Environments** ning muutuja `AGENT_EVAL_ENABLED` ja eemalda kopeeritud töövood. Rakenduse registreeringu kustutamisel eemaldatakse selle federatiivsed mandaadid.

## Mida valideeriti

Kontrollitud 10. detsembril 2026 versiooniga azd 1.40.2, `azure.ai.agents` versiooniga 1.3.1 ja `azure.ai.evaluations` versiooniga 1.0.0-beta.2 (**beeta**).

**Käivita reaalajas** ajutises Microsoft Foundry projektis, käivitades arendaja identiteediga käsitsi töövoogude käsud:

- Õppetüki 4 `azure.yaml` kasutuselevõtt ajutises kaustas käsuga `azd ai agent init --template`ning seejärel `azd deploy --no-prompt`.
- Viis suitsutesti (5 testi 5-st läbitud), nii käitamisskripti kaudu asukohas [samm 2](#step-2-replay-the-smoke-cases) kui ka lihtpäringuna asukohas [`rollback.md`](rollback.md), nii bashis kui ka PowerShellis.
- Lõpp-punkti versiooni määramine, uue versiooni juurutamine ja selle kasutuselevõtt, teenindatava versiooni kontrollimine käsu `agent_reference.version`kaudu, tagasipööramine ja `azd ai agent delete --version`.
- Muudatuse `.agentignore` muutmine: Õppetüki 4 enda `.agentignore`, `azd package` paigutab `azure.yaml` koodipaketti. Kui `azure.yaml` on välistatud, siis versioonivalija muutmine ja käsu `azd deploy --no-prompt` uuesti käivitamine uut versiooni ei loonud.
- Hindamisvärav: `create`, `run start`, `run show --wait --fail-on`, `run output export`ja `delete`, sh tõendite filter, hindajapõhine lävend ja väljumiskoodid.
- Tõmbetaotluse kohta ajutise agendi loomise voog koos puhastamisega.
- `azd ai agent doctor --local-only` (7 läbitud, 0 ebaõnnestunud, 8 vahele jäetud).

**Võrguühenduseta kontrollitud:** `tests/test_agent_cicd.py` parsib mõlemad töövood ning kontrollib kinnitatud versioone, õigusi, käivitajaid, suitsuteste, hindamisfaile, tõendite filtrit ning selles README-s olevaid käske ja lippe. `actionlint` ShellCheck 1.7.12 ei teatanud kummagi malli puhul probleemidest.

**Ei käivitatud:**

- GitHubi hostitud töövoo käivitamine, seega jäid testimata keskkonna kinnitused, OIDC-ga sisselogimine käitaja kaudu, samaaegsuskäitumine töö kinnituse ootel olles ja artefakti üleslaadimine.
- `azd pipeline config` ja `az ad app federated-credential create`. Nende kirjeldused pärinevad abitekstist ja azd lähtekoodist.
- See `microsoft/ai-agent-evals` toiming.
- Azure’i rollide minimaalne komplekt. Taasesituses kasutati arendaja identiteeti.
- Kas agendi kustutamine eemaldab ka selle Entra agendiidentiteedi.
- Eraldi testimis- ja tootmisprojektid. Taasesituses kasutati mõlemas etapis sama projekti.

## Allikad

- [CI seadistamine/CD majutatud agentidele Azure Developer CLI abil](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (eelvaade)
- [CI seadistamine/CD majutatud agendile](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Hindamise käivitamine GitHub Actionis](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (eelvaade)
- [Agendi hindamiste käivitamine azd CLI abil](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (eelvaade)
- [Microsoft Foundry hindamiste laienduse ülevaade](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Majutatud agentide tootmiskeskkonda juurutamine Azure Developer CLI abil](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Majutatud agentide haldamine](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agendi arenduse elutsükkel Microsoft Foundrys](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Majutatud agendid Foundry Agent Service’is](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Azure’isse autentimine GitHub Actionsist OpenID Connecti abil](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Tutvuge Azure Developer CLI toega CI/CD-konveierid](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 väljalaskemärkmed](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connecti turvalisuse tugevdamisest](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Juurutuskeskkondade haldamine](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Turvalise kasutamise juhend](https://docs.github.com/en/actions/reference/security/secure-use)
- [Toimingute ajakohasena hoidmine Dependaboti abil](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Tingimuste kasutamine töö käivitamise juhtimiseks](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ja [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Järgmised sammud

- Jälgige agenti pärast väljalaset: [Õppetund 12: tootmiskeskkonna jälgimine](../lesson-12-production-monitoring/README.md).
- Täiustage agenti enne järgmist väljalaset selle jälgede põhjal: [Õppetund 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Käivitage agendi jaoks ajastatud töid: [Õppetund 10: rutiinid](../lesson-10-routines/README.md).
- Lisage agendile mälu ja oskused: [Õppetund 14: mälu ja oskused](../lesson-14-memory-and-skills/README.md).
- Vaadake juurutus ise uuesti üle: [Õppetund 4](../lesson-4-agentdeployment/README.md) ja [Õppetund 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->