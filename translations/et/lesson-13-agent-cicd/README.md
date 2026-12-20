# 13&#46; õppetund&#58; agentide tarnimine CI&#45;ga/CD

4&#46; ja 5&#46; õppetunnis juurutasid arendajate sisseelamise agendi käsitsi, kasutades `azd deploy`&#46; See sobib esimeseks väljalaskeks&#46; Kümnendaks enam mitte&#58; keegi ei mäleta, milline versioon on aktiivne, keegi ei käivita kontrolle uuesti ja halb prompti muudatus jõuab kasutajateni enne, kui keegi seda märkab&#46;

Selles õppetunnis lisad samale agendile torujuhtme&#46; Iga tõmbetaotlust hinnatakse&#46; Iga liitmine ehitatakse, testitakse, juurutatakse lavastuskeskkonda, suitsutestitakse ning viiakse tootmiskeskkonda alles pärast inimese heakskiitu&#46; Saad kaks kopeerimiseks valmis GitHub Actionsi töövoogu, suitsutestide faili, mida saad sülearvutis uuesti käivitada, väikese hindamise ja tagasipööramise juhendi&#46;

> **Olek:** kontrollitud 10&#46; detsembril 2026&#46; Laienduse `azd ai eval` käsk (versioon `azure.ai.evaluations` 1.0.0-beta.2) ja `microsoft/ai-agent-evals` GitHub Action on **beetaversioonis**, ning osa Learn CI/CD&#45;juhistest hostitud agentide kohta on märgitud **(eelversiooniks)**. Käsud ja väljundid võivad muutuda&#46; Learn&#45;lehed on loetletud jaotises [Allikad](#sources).

> **Mis on valideeritud:** jaotises olevad võrguühenduseta testid `tests/test_agent_cicd.py` ja `actionlint` kontrollivad mõlemat töövoomalli&#46; Töövoogudes käivitatavad käsud käivitati käsitsi uuesti ajutise Microsoft Foundry projekti vastu, kasutades azd 1&#46;40&#46;2 ja `azure.ai.agents` 1.3.1. **GitHubi hostitud töövoogu ei käivitatud ning `azd pipeline config` ei käivitatud.** Täielik loetelu on jaotises [Mis on valideeritud](#what-is-validated).

## Õpieesmärgid

Pärast seda õppetundi oskad&#58;

- selgitada, mille poolest erineb agendi tarne tavalise rakenduse tarnimisest&#46;
- seadistada paroolivaba GitHubi ja Azure&#39;i vahelise sisselogimise (OIDC)ning täpselt teada, mida loob `azd pipeline config` &#46;
- seada tõmbetaotluste läbimine sõltuvusse hindamise läbimismäärast, kasutades `azd ai eval`.
- juurutada lavastuskeskkonda, teha suitsutesti ja viia muudatus pärast heakskiitu tootmiskeskkonda, saatmata liiklust testimata versioonile&#46;
- pöörata muudatuse tagasi, suunates lõpp&#45;punkti teadaolevalt heale versioonile&#46;
- hoida torujuhe odava ja kahvlitest tehtud tõmbetaotlustele ohutuna ning kaitsta seda tarneahela rünnete eest&#46;

## Eeltingimused

| Vajad | Põhjus |
| --- | --- |
| 4&#46; õppetunni hostitud agenti, mis on vähemalt korra juurutatud | Torujuhe juurutab `lesson-4-agentdeployment/hosted-agent`. |
| [3&#46; õppetund](../lesson-3-agent-evals/README.md) (hindamised) | Värav kasutab kohtuniku hinnanguga hindajate ideed&#46; |
| GitHubi hoidlat, mida saad hallata, ning keskkondi | Keskkondades hoitakse heakskiite ja etappide kaupa muutujaid&#46; GitHub Free&#39;i paketis on keskkonnad saadaval ainult avalikele hoidlatele&#46; |
| Azure Developer CLI (`azd`) 1&#46;40&#46;2 või uuem | Mallides on versioon 1&#46;40&#46;2 fikseeritud&#46; |
| Laienduse `azure.ai.agents` versioon (1.3.1) | Paigalda see käsuga `azd extension install azure.ai.agents --version 1.3.1`. |
| Laienduse `azure.ai.evaluations` versioon (**beetaversioonis**, 1.0.0-beta.2) | Paigalda see käsuga `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`&#46; Laienduspakett `microsoft.foundry` ei sisalda seda, seega paigalda see selgesõnaliselt&#46; |
| Python 3.13 | 4&#46; õppetunni agendi testid käitatakse CI&#45;s versiooniga 3&#46;13&#46; |
| GitHub CLI (`gh`) | Määrab muutujad ja kontrollib tegevuste versiooniviiteid&#46; |
| `jq` ja `yq` (valikuline) | Käivita töövoo etapid uuesti oma arvutis&#46; Mallid kasutavad koopiaid, mis on juba GitHubi hostitud käituskeskkondades&#46; |
| Õigus luua Microsoft Entra rakenduse registreering ning määrata rolle Foundry projektis | OIDC vajab torujuhtme jaoks identiteeti&#46; Kui sa ei saa seda ise luua, küsi administraatorilt&#46; |

Mallid loevad mudeli juurutuse nime muutujast `MODEL_DEPLOYMENT` ning kursusel kasutatakse `gpt-5.1` vestluse jaoks ja hindamise kohtunikumudelina&#46; Mudelid aeguvad avaldatud ajakava järgi, seega vaata [mudelite aegumise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) enne, kui valid torujuhtme jaoks juurutuse, mis peab töötama mitu kuud&#46;

## Mille poolest erineb agendi tarne rakenduse tarnest

Agendi torujuhtmel on samad etapid mis igal teisel&#58; ehitamine, testimine, juurutamine ja väljalase&#46; Muutub see, mida iga etapp tagada saab&#46;

| Teema | Tavalise rakenduse torujuhe | Agendi torujuhe |
| --- | --- | --- |
| Mida tähendab testi läbimine | Sama sisend, sama väljund&#46; Kontrollid võrdsust&#46; | Sama prompt annab iga kord erineva sõnastuse&#46; **Suitsutestide juhtumid** kontrollivad lõdvalt, tõstutundetult alamsõnede olemasolu, et tõestada agendi toimimist ja oma rollis püsimist&#46; Kvaliteeti hindab **hindamine** &#58; kohtunikumudel hindab vastuseid andmestiku alusel ning väravaks on läbimismäär, mitte „kõik roheline”&#46; |
| Mis muutub ilma koodimuudatuseta | Peaaegu mitte midagi&#58; sõltuvused on lukustatud&#46; | Mudelijuurutuste (versioonid aeguvad, kvoodid muutuvad), tööriistade lõpp&#45;punktid ja vektorsalvede sisu muutuvad&#46; Sama koodimuudatus võib järgmisel nädalal käituda teisiti, seega käivita kontrolle ka ajakava alusel ([12&#46; õppetund](../lesson-12-production-monitoring/README.md)). |
| Juurutamine ja väljalase | Juurutamine ongi väljalase&#46; | `azd deploy` loob uue muutumatu agendi **versiooni**. Agendi lõpp&#45;punkt teenindab uusimat versiooni, kui sa ei määra kindlat versiooni&#46; Väljalase tähendab marsruutimise muutmist, seega määra enne tootmisversioon&#46; |
| Tagasipööramine | Juuruta vana järk uuesti&#46; | Suuna lõpp&#45;punkt vanemale versioonile&#46; Versioonid säilivad, kuni need kustutad, ning versiooninumbreid ei kasutata kunagi uuesti&#46; |
| Identiteedid | Üks juurutamisidentiteet&#46; | Torujuhtme identiteet juurutab&#46; Iga agendi enda identiteet kutsub käitusajal mudeleid ja tööriistu&#46; Anna igale identiteedile ainult vajalikud rollid&#46; |
| Keskkonnad | Sageli üks rakendus mitme pesaga&#46; | Learn soovitab kasutada iga keskkonna jaoks eraldi Foundry projekti&#46; |
| Testkäivituse maksumus | Protsessori minutid&#46; | Ka mudeli tokenid&#46; Selle õppetunni taaskäivituses kasutas viierealine hindamine umbes 10 000–12 000 kohtunikutokenit ja kestis umbes minuti&#46; |

## Mida see õppetund sisaldab

| Tee | Sisu |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Tõuka muudatus harusse `main`&#58; ehita ja testi, juuruta lavastuskeskkonda, tee suitsutest ning vii seejärel pärast heakskiitu tootmiskeskkonda&#46; |
| `workflows/evaluate-agent.yml` | Tõmbetaotluse värav&#58; võrguühenduseta kontrollid kõigile, reaalajas hindamine sama hoidla tõmbetaotlustele&#46; |
| `smoke-cases.json` | Viis taaskäivitatavat suitsutesti, samas vormingus, mida kasutab kursuse suitsutestide töövoog&#46; |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Hindamise määratlus ja selle viierealine andmestik&#46; |
| `evals/evidence.jq` | Koostab lubatud failide loendi põhjal tõendite artefakti, nii et agendi vastused ei lahku kunagi töövoo käivitusest&#46; |
| `rollback.md` | Tagasipööramise juhend&#46; |

Töövood asuvad selles kaustas, mitte kaustas `.github/workflows/`, seega ei käivitata neid kunagi kursuse hoidlas&#46; Kasutamiseks kopeeri need enda hoidlasse ([5&#46; samm](#step-5-copy-and-adapt-the-templates)).

## Torujuhe lühidalt

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Värav | Asukoht | Torujuhe peatub, kui |
| --- | --- | --- |
| Ühiktestid | `build-test`, `offline-checks` | mõni agendi test ebaõnnestub või agendil puuduvad testid&#46; |
| `azd ai agent doctor --local-only` | `build-test` | projekti määratlus või pakendifailid on vigased&#46; Azure&#39;i sisselogimist pole vaja&#46; |
| Suitsutestide juhud | `deploy-staging`, `promote-production` | juurutatud versioon ei vasta või väljub oma rollist&#46; |
| Hindamise läbimismäär | `live-eval` | alla 80 protsendi ridadest läbib&#46; |
| Keskkonna heakskiit | `evaluation`, `production` | nõutav ülevaataja pole heaks kiitnud&#46; |
| Teenindatava versiooni kontroll | `promote-production` | lõpp&#45;punkt ei teeninda just äsja kasutusele võetud versiooni&#46; |

## 1&#46; samm&#58; käivita kontrollid oma arvutis

Käivita sama, mida teeb `build-test` töö, et ebaõnnestuv torujuhe ei tuleks üllatusena&#46;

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

Seejärel käivita võrguühenduseta projektikontroll&#46; Sisselogimist pole vaja&#58; Foundry projekti asemel kasutatakse kohatäitja väärtusi&#46;

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Käsk tagastab koodi 0, kui vähemalt üks kontroll läbis ja ükski ei ebaõnnestunud; 1, kui mõni kontroll ebaõnnestus; ja 2, kui kõik kontrollid jäeti vahele&#46; `azd env new` muudab uue keskkonna vaikekeskkonnaks, nii et kui oled lõpetanud, kustuta kaust `.azure/offline` ja käivita `azd env select <your-environment>` , et taastada enda keskkond&#46;

## 2&#46; samm&#58; käivita suitsutestide juhud uuesti

`smoke-cases.json` on sama vorminguga nagu fail, mida kursuse suitsutestide töövoog kasutab&#46; Iga juht saadab agendi Responses&#45;lõpp&#45;punkti prompti ja kontrollib vastust&#58;

| Kontroll | Tähendus |
| --- | --- |
| `status` | HTTP&#45;olek peab vastama nõutule&#46; |
| `contains_any` | Vähemalt üks sõnadest peab esinema&#46; |
| `contains_all` | Kõik sõnad peavad esinema&#46; |
| `contains_none` | Ükski sõnadest ei tohi esineda&#46; |

Võrdlemisel eiratakse tõstutundlikkust, seega sobib ka see, kui agent vastuse teisiti sõnastab&#46; `save_response_id_as` ja `use_previous_response_id` aheldavad kaks vooru, nii kontrollib `threading-turn-2` kas agent mäletab, mida sa ütlesid&#46;

Hoia suitsutestide juhud vähesed ja odavad&#46; Need tõestavad, et agent töötab ja püsib oma rollis&#46; Hindamine kontrollib kvaliteeti&#46;

Torujuhe käivitab need juhud `JFolberth/ai-smoketest` tegevusega&#46; Sama käivitusskripti saad käivitada sülearvutis, kinnitatuna samale sissekandele&#46; Esmalt juuruta agent ja vaata, millise versiooni see lõi&#58;

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Käsu `show` väljund sisaldab ID&#45;sid, seega loe ainult vajalikke välju&#58; `name`, `version` ja `status`.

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

Asenda `--agent-version 1` teatatud versiooniga `show` &#46; Jäta lipp välja, et testida lõpp&#45;punkti teenindatavat versiooni&#46; Määra `FOUNDRY_PROJECT_ENDPOINT` väärtuseks `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`&#46; Kui oled lõpetanud, kustuta `smoke-tests.py` &#46; See on allalaaditud koopia, mitte õppetunni osa&#46;

## 3&#46; samm&#58; lase GitHubil Azure&#39;i sisse logida ilma salasõnata

OpenID Connect (OIDC) võimaldab töövool vahetada lühiajalise GitHubi tokeni Azure&#39;i tokeni vastu&#46; Sa ei salvesta parooli&#46; Azure usaldab **föderatiivset identimisteavet** , mis ütleb&#58; selle hoidla selle teemaga tokenid võivad tegutseda selle rakendusena&#46; Vahetuse teeb `azure/login` tegevus&#46; `azd config set auth.useAzCliAuth true` Seejärel paneb azd Azure CLI seanssi taaskasutama&#46;

Identiteedi loomiseks on kaks võimalust&#58;

| | `azd pipeline config` | Käsitsi (portaalis või `az`) |
| --- | --- | --- |
| Vaev | Üks interaktiivne käsk&#46; | Rohkem samme&#46; |
| Rollid | Määrab vaikimisi tellimusele rollid Contributor ja User Access Administrator&#46; `--principal-role` muudab rolle&#46; | Määrad ise Learnis loetletud rollid&#58; **Foundry User** ja **Contributor** Foundry projektis&#46; |
| Föderatiivsed identimisteabed | Ainult haru ja tõmbetaotluse teemad&#46; | Üks iga kasutatava teema kohta, sealhulgas keskkondade jaoks&#46; |
| Muutujad | Kirjutab hoidla muutujad&#46; | Kirjutad need ise&#46; |
| Sobib | õppimiseks liivakasti tellimuses&#46; | jagatud ja tootmistellimuste jaoks&#46; |

### Mida `azd pipeline config` teeb

`azd pipeline config` on interaktiivne&#46; Seda ei saa käivitada koos lipuga `--no-prompt`, isegi kui azd lülitab CI&#45;s ise sisse viipadeta režiimi&#46; Kuna see muudab sinu rentnikku, siis selles õppetunnis seda **ei** käivitatud&#46; Alljärgnev kirjeldus pärineb käsu abitekstist ja azd 1&#46;40&#46;2 lähtekoodist&#46;

```bash
azd pipeline config
```

Käsk&#58;

1. loob või taaskasutab (`--principal-id`, `--principal-name`)Microsoft Entra rakenduse registreeringu ja teenuse põhinime&#46;
2. Määrab sellele rollid&#46; Vaikimisi on need Contributor ja User Access Administrator kogu tellimuses, mis on juurutustorule vajalikust palju rohkem&#46;
3. Lisab föderatiivse identimisteabe väljastajaga `https://token.actions.githubusercontent.com` ja sihtrühmaga `api://AzureADTokenExchange`&#46; Teemad on `repo:<owner>/<repo>:pull_request`, sinu praegune haru ja `main`.
4. Määrab hoidla **muutujad**, , mitte saladused&#58; `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ja `AZURE_CLIENT_ID`&#46; Need ID&#45;d pole identimisandmed&#46; Saladused pärinevad ainult kohast `pipeline.secrets` jaotises `azure.yaml`.
5. Lisab algse `.github/workflows/azure-dev.yml` faili, kui hoidlas seda pole&#46; Selle versioon pole fikseeritud ja sellel on ülemise taseme `id-token: write`, seega kasuta selle asemel selle õppetunni malle&#46;

See **ei** loo GitHubi keskkondadele federatiivseid mandaate. Kui kasutasid vanemat azd versiooni ja sinu Bicepi või Terraformi parameetrid sisaldavad jutumärke, kaldkriipse või reavahetusi, käivita see pärast versioonile azd 1.40.2 üleminekut uuesti, sest selles versioonis muudeti nende väärtuste salvestamise viisi (vaata väljalaskemärkmeid jaotises [Allikad](#sources)).

Ära kasuta `--auth-type client-credentials` selle torujuhtme jaoks. See loob pika kehtivusajaga saladuse, mida OIDC just väldib.

### Lisa keskkonna mandaadid

Töö, milles on deklareeritud `environment:` saab OIDC subjekti `repo:<owner>/<repo>:environment:<name>`. Mallide kõigi kolme keskkonna jaoks on vaja eraldi federatiivset mandaati:

| Töö | Keskkond | Subjekt |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Salvesta see nimega `credential-production.json`, seejärel korda seda kahe ülejäänud keskkonna puhul, kasutades nende nimesid ja subjekte. Seda sammu õppematerjali jaoks ei käivitatud:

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

Seejärel anna identiteedile rollid, mida Learn loetleb koodi juurutamiseks: **Foundry User** ja **Contributor**, sihiks oleval Foundry projektil. Määra roll projektile, mitte tellimusele. Konteinerite juurutamine vajab Azure Container Registry lisarolle. Kasuta tootmiskeskkonna jaoks eraldi Foundry projekti ja võimaluse korral ka eraldi identiteeti.

## 4. samm: keskkondade ja muutujate loomine

Loo keskkonnad jaotises **Seaded** > **Keskkonnad**:

| Keskkond | Kasutuskoht | Kaitse |
| --- | --- | --- |
| `evaluation` | Tõmbetaotluse reaalajas hindamine | Nõutavad ülevaatajad. Samast hoidlast pärit tõmbetaotlusega saab töövoofaili muuta, seega takistab just see heakskiit üle vaatamata koodi juurdepääsu Azure'ile. |
| `staging` | Juurutus ettevalmistuskeskkonda | Juurutusharud: `main` ainult. |
| `production` | Juurutus tootmiskeskkonda | Nõutavad ülevaatajad (kuni kuus), **Keela enda tehtud ülevaatus**, juurutusharud: `main` ainult. |

Töö `environment:` määrab, millise keskkonna muutujaid ja saladusi see loeb, ning keskkonna saladused jõuavad töösse alles pärast heakskiidu saamist. Seepärast loevad mallid Foundry väärtusi igast keskkonnast. Üks erand on `AGENT_EVAL_ENABLED`: `live-eval` töö `if:` hinnatakse enne keskkonna kindlakstegemist, seega peab see lüliti olema hoidla **muutuja** .

Lisa need muutujad **igasse** keskkonda, kasutades selle keskkonna väärtusi. Kasuta `gh variable set` või seadete lehte:

| Nimi | Väärtus |
| --- | --- |
| `AZURE_CLIENT_ID` | Rakenduse registreeringu rakenduse (kliendi) ID. |
| `AZURE_TENANT_ID` | Sinu Entra rentniku ID. |
| `AZURE_SUBSCRIPTION_ID` | Tellimus, milles asub Foundry projekt. |
| `AZURE_LOCATION` | Projekti piirkond, näiteks `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projekti Azure'i ressursi ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | selles projektis juurutatud mudeli nimi, näiteks `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorpood, mida 4. õppetüki agent otsib. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Seejärel lülita reaalajas hindamine sisse. See on välja lülitatud, kuni määrad selle hoidla muutuja:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Saladused või muutujad?

| Väärtus | Salvesta kui | Põhjus |
| --- | --- | --- |
| Kliendi, rentniku ja tellimuse ID-d | Muutuja (või keskkonna saladus, kui teie organisatsioon seda eelistab) | Need identifitseerivad identiteedi. Need pole mandaadid: federatiivse mandaadi subjekt määrab, kes saab sisse logida. Mallid loevad `secrets.X || vars.X`, seega sobivad mõlemad. |
| Foundry lõpp-punkt, projekti ID, mudeli nimi | Muutuja | Konfiguratsioon. |
| Paroolid, võtmed, kliendi saladused | Mitte kusagil. | OIDC kõrvaldab need. Kui lisad mõne, salvesta see keskkonna saladusena ja ära kunagi väljasta seda. |

## 5. samm: mallide kopeerimine ja kohandamine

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

Muuda neid enne üleslükkamist:

| Asukoht | Mida |
| --- | --- |
| `env:` iga faili alguses | `AGENT_DIR`, `SERVICE` (teenuse nimi failis `azure.yaml`), `SMOKE_CASES`ja fikseeritud versioonid. |
| `paths:` filtreerib | Filtrid ei saa lugeda `env`, seega muuda ka sõnasõnalisi teid. |
| `PASS_RATE`, `MAX_ROWS` | lävend ja andmestiku suuruse ülempiir failis `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ning sinu enda andmestik. |

Kõik mallides kasutatavad toimingud on fikseeritud täieliku commit-SHA-ga, mille järel on kommentaaris versioon. Kontrolli iga fikseeringut ise. Käsk väljastab commiti, millele silt osutab:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Käsu `actions/checkout` jaoks `v7.0.1` väljastatakse `3d3c42e5aac5ba805825da76410c181273ba90b1`, mallides kasutatav väärtus.

## Kuidas juurutuse töövoog toimib

`deploy-hosted-agent.yml` käivitub üleslükkamisel `main` , mis muudab agenti, suitsuteste või töövoogu, ning käsitsi käivitamisel. Ülataseme `permissions` on tühjad. Iga töö küsib ainult vajalikke õigusi ja ainult kaks juurutustööd saavad `id-token: write`.

### Järk ja testimine

`build-test` ei pääse Azure'ile ligi. See paigaldab agendi sõltuvused, käivitab selle ühiktestid (ja ebaõnnestub, kui teste pole, sest testideta torujuhe ei kontrolli midagi), valideerib `smoke-cases.json` käsuga `jq`ja seejärel käivitab `azd ai agent doctor --local-only` kohatäiteväärtustega.

### Juurutus ettevalmistuskeskkonda

`deploy-staging` käivitub keskkonnas `staging` , üks korraga (`cancel-in-progress: false`, nii et uuem käivitus ootab, selle asemel et juurutus pooleli katkestada). See logib sisse OIDC-ga ja seejärel:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` käivitub uues käitajas, seega määrab töövoog kõik väärtused, mida agendi `azure.yaml` vajab: rentniku, projekti lõpp-punkti ja ID, mudelijuurutuse ning vektorpoe. Töövoog kirjutab `show` väljundi faili asukohas `$RUNNER_TEMP` ning väljastab ainult versiooni ja oleku. Oleku väärtus peab olema `active`. Seejärel käivitatakse suitsutestid täpselt selle versiooni vastu.

Enne juurutamist kontrollib töövoog, et `azure.yaml` oleks agendi `.agentignore`loendis. azd pakib `azure.yaml` koos koodiga, kui sa seda ei välista, ja tootmistöö muudab `azure.yaml` käitaja tööruumis. Ilma välistuseta muudaks marsruutimise muudatus paketti ja looks uue versiooni.

### Juurutus tootmiskeskkonda

`promote-production` ootab ülevaataja heakskiitu. Ülevaataja võib heaks kiita mitu tundi pärast üleslükkamist, seega alustab töö kaitsekontrolliga: kui `main` sisaldab uuemat commit'i kui see, mille see käivitus koostas, siis töö peatub. Kiida selle asemel uuem käivitus heaks. Seejärel:

1. **Leia versioon, mida tootmine praegu teenindab.** Uues käitajas pole agendi azd olekut, seega küsib töö Foundry REST API-lt, millist versiooni lõpp-punkt teenindab. 404 tähendab, et see on esimene väljalase.
2. **Fikseeri tootmiskeskkonna versioon.** Lõpp-punkt kasutab uusimat versiooni, kui versioonivalikuga pole määratud teisiti, ning `azd deploy` rakendab valiku failis `azure.yaml`. Seega kirjutab töö praeguse versiooni jaoks 100-protsendilise reegli faili `azure.yaml`, seejärel käivitab `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ja kontrollib tulemust käsuga `azd ai agent endpoint show "$SERVICE" -o json`. Uut versiooni ei looda.
3. **Juuruta kandidaat.** `azd deploy --no-prompt` loob uue versiooni. Tootmiskeskkond teenindab endiselt fikseeritud versiooni.
4. **Testi kandidaati suitsutestidega** versioonile fikseeritud seansi kaudu. Fikseeritud seanss jääb kandidaadile, kuni selle arvutus töötab. Pärast jõudeoleku ajalõppu (vaikimisi 15 minutit) jätkub töö lõpp-punkti versiooniga.
5. **Vii üle.** Kirjuta kandidaadi jaoks 100-protsendiline reegel ja käivita `endpoint update` uuesti.
6. **Kontrolli.** Uue päringu vastus ilma seansita peab tulema üle viidud versioonilt. Vastuses näidatakse versiooni väljal `agent_reference.version`.
7. **Testi uuesti nii, nagu kliendid seda näevad**, ilma versiooni määramata.
8. **Tõrke korral taasta.** Kui mõni etapp pärast üleviimist ebaõnnestub, fikseerib töö uuesti eelmise versiooni. See ei kustuta kunagi kandidaati. Vt [rollback.md](rollback.md).

Olulised on kolm üksikasja, mida selle õppematerjali korduskäivitus kõiki kinnitas:

- Valik on sõnasõnaline. azd ei asenda `${VAR}` failis `agentEndpoint`, seega muudab töö faili käitaja tööruumis. Muudatust ei lisata kunagi commit'i.
- Valik lubab ainult üht reeglit 100 protsendiga. Kahe reegliga jaotus lükati tagasi HTTP 400 veaga, seega suunavad mallid kogu liikluse ühele versioonile.
- Esimest väljalaset ei saa piirata. Pole midagi, mille versiooni fikseerida, ja vaikevalik teenindab uusimat versiooni. Heakskiit ja ettevalmistuskeskkonna suitsutest kaitsevad seda siiski.

## 6. samm: tõmbetaotluste hindamise kontrollvärav

`evaluate-agent.yml` sisaldab kahte tööd.

**`offline-checks`** käivitub iga tõmbetaotluse korral, sealhulgas väliste hoidlate puhul. See käivitab agendi testid, valideerib suitsutestid, kontrollib, et hindamise määratluses oleks üks agendi sihtmärk ja vähemalt üks hindaja, ning ebaõnnestub, kui andmestik on tühi, sisaldab rida ilma `query`-ta või sisaldab rohkem kui `MAX_ROWS` rida. See ei kasuta tokeneid.

**`live-eval`** käivitub ainult siis, kui kõik järgmised tingimused on täidetud: hoidla muutuja `AGENT_EVAL_ENABLED` on `true`, tõmbetaotlus pärineb samast hoidlast, see pole mustand ja autor pole Dependabot. Väliste hoidlate ning Dependaboti tõmbetaotlustele ei anta saladusi ega OIDC-luba, seega need ei jõua kunagi selle tööni. Töö:

1. Juurutab tõmbetaotluse koodi kui **ajutise agendi** nimega `<agent>-pr<number>-<run id>`, andes teenusele käitaja failis `azure.yaml`uue nime. Iga tõmbetaotlus testib oma koodi ega puuduta kunagi päris agenti.
2. Testib ajutist agenti suitsutestidega. Viis odavat päringut tõestavad, et juurutus toimib, enne kui hindamine hakkab kohtuniku tokeneid kulutama.
3. Registreerib hindamise käivitusele ainulaadse nimega, käivitab selle ja ootab:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Koostab **tõendusmaterjali** artefakti käsuga `evals/evidence.jq`, kirjutab töö kokkuvõttesse tabeli ning muudab kontrolli nurjumise korral ebaõnnestunuks.
5. Kustutab alati, ka nurjumise või tühistamise korral, hindamise ja ajutise agendi:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Kuidas läbimise määr toimib

`--fail-on "pass-rate=0.8"` jagab läbinud read ridade koguarvuga. Nurjunud, veaga lõppenud ja vahele jäetud read lähevad kõik arvesse, nii et üks vigane rida mõjutab tulemust sama palju kui üks vale vastus.

Määratlus failis `evals/azure.eval.yaml` kasutab sisseehitatud `builtin.relevance` hindajat, mis hindab iga vastust skaalal 1 kuni 5. Rida läbib kontrolli, kui selle hinne vastab hindaja lävendile, mis on 3, kui sa ei määra teisiti failis `initializationParameters.threshold`. Korduskäivitus kinnitas, et hindajapõhist lävendit arvestatakse. Kohtuniku mudel pärineb failist `MODEL_DEPLOYMENT`, seega ei vaja käivitus muud juurutust.

Korduskäivitusel võtsid aega kaks üksikasja:

- **Vasta teisendus väärtusele `{{sample.output_text}}`.** Vaikimisi teisendus saadab `sample.output_items`, mis põhjustab vea nende ridade puhul, kus agent kasutas majutatud MCP-tööriista. Veaga read lähevad läbimise määra arvestusse.
- **Kasuta esimesel käivitusel hindamise nime, mitte ID-d.** `azd ai eval run start` vajab `--eval <name>` ja `--path`. Uue käitaja `create` loob alati uue hindamisrühma, mistõttu saab iga käivitus oma nime ja kustutab selle.

### Väljumiskoodid

Learn ütleb, et käsk väljub koodiga 1 nii kvaliteedinõude rikkumise kui ka töövea korral. Korduskäivitusel väljusid azd 1.40.2 ja `azure.ai.evaluations` 1.0.0-beta.2 koodiga **2** kvaliteedinõude rikkumise korral ja **1** töövea korral. Töövoog käsitleb iga nullist erinevat väljumiskoodi veana, seega ei sõltu see nende eristamisest. Ka sinu skriptid peaksid sama tegema.

### Mida tõendusmaterjal sisaldab

Tooreksport sisaldab agendi kõiki vastuseid, aruande linki ja kasutajanime, seega töövoog ei laadi seda kunagi üles&#46; `evals/evidence.jq` kopeerib ainult lubatud loendi&#58; värava sätted, käituse olek ja arvud, tokenite kasutus ning iga rea puhul päring, agendi versioon, hindaja, skoor, lävend, silt ja kohtuniku põhjendus, mis on kärbitud 300 märgini&#46; Põhjendus võib tsiteerida mõnda sõna vastusest, seega käsitle artefakti tundlikuna&#46; Seda hoitakse 14 päeva&#46; Toorfailid kustutatakse puhastusetapis&#46;

### Käivita värav ise

Enne CI usaldamist käivita värav juurutatud agendi vastu&#46; `evals/azure.eval.yaml` sihtmärke `dev-onboarding`.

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

Võta `<run-id>` väljundist&#46; Edasta värava lõpetamiskood käsule `run start` sisaldab kõiki vastuseid ja aruande linki, seega lisatakse see git&#45;ignoori loendisse&#46; Kustuta see, kui oled lõpetanud&#46; PowerShellis asenda `--arg gate_exit`. `export.json` väärtusega `"$FOUNDRY_PROJECT_ENDPOINT"` ja kasuta `$env:FOUNDRY_PROJECT_ENDPOINT` Alternatiivid `cd lesson-13-agent-cicd\evals`.

### Beeta (Learn kirjeldab ka)

GitHubi toimingut `microsoft/ai-agent-evals` , mis võtab agendi ID&#45;d (`v3-beta`)&#46; See on `name:version`Beeta **, see on muutuv silt ja selles õppetunnis seda ei käivitatud&#46; Kui võtad selle kasutusele, kinnita see kontrollitud commit&#39;i külge nagu kõik teisedki siinsed toimingud&#46;**, Märkus Evals API kohta

### OpenAI Pythoni SDK kuvab teate, et OpenAI platvormi Evals API on aegunud ja suletakse 30&#46; novembril 2026&#46; Selle õppetunni hindamiskäivitused õnnestusid siiski 10&#46; detsembril 2026 ning sel päeval kontrollitud Learn&#39;i lehed

ja GitHubi toiming ei maini aegumist&#46; See õppetund kasutab `azd ai eval` &#45;d, mida Learn kirjeldab torujuhtmete jaoks&#46; Enne selle põhjal tegutsemist vaata Learn&#39;i lehed jaotises `azd ai eval`Allikad [uuesti üle ning jälgi muudatusi&#46;](#sources) Harureeglite kaitse

## Kaitse

jaotises `main` Sätted **Harud** > **või reeglistikuga** (&#58;):

- Nõua enne ühendamist tõmbetaotlust ning Code Ownersi heakskiitu&#46; Lisa `CODEOWNERS` kirje `.github/workflows/` , et töövoo muudatused vaataksid üle torujuhtme eest vastutajad&#46;
- Nõua olekukontrolle **Võrguühenduseta kontrollid** ja **Hinda tõmbetaotluse agenti**.
- Nõua enne ühendamist, et harud oleksid ajakohased&#46;
- Blokeeri sundedastused ja kustutamised&#46;

Nõutud töö, mis on **vahele jäetud** annab olekuks `Success` ega blokeeri ühendamist&#46; Nii pääsevad elava värava kaudu läbi hargnemiskohast pärinevad tõmbetaotlused, mustandina esitatud tõmbetaotlused ja määramata `AGENT_EVAL_ENABLED` &#46; Hargnemiskohast pärinevate kaastööde puhul vaata muudatus üle ja edasta haru seejärel oma hoidlasse, nii et tõmbetaotlus pärineks samast hoidlast ja käivitaks värava&#46; Käsitle puuduolevat `AGENT_EVAL_ENABLED` väljalülitatud väravana, mitte läbitud väravana&#46;

## Kulude ohjamine

| Meede | Kuidas mallid seda kasutavad |
| --- | --- |
| Teepõhised filtrid | Mõlemad töövood käivituvad ainult siis, kui agent, hindamine, suitsutestid või töövoo fail muutub&#46; |
| Samaaegsus | Hindamine tühistab sama tõmbetaotluse vanema käituse&#46; Juurutustööd aga pannakse järjekorda, nii et juurutust ei katkestata poole pealt&#46; |
| Vahelejätmise reeglid | Mustandina esitatud tõmbetaotlused, hargnemiskohast pärinevad tõmbetaotlused ja Dependaboti tõmbetaotlused ei käivita kunagi elavat tööd&#46; |
| Lüliti | Elav töö jääb välja lülitatuks, kuni `AGENT_EVAL_ENABLED` on `true`. |
| Ridade ülempiir | `MAX_ROWS` (25) nurjub võrguühenduseta töö enne tokenite kulutamist&#46; |
| Väikesed andmestikud | Viie reaga hindamine kasutas umbes 10 000–12 000 kohtunikutokenit ja kestis 50–75 sekundit&#46; |

Kohtuniku päringud lähevad arvesse juurutuse minutipõhise tokenikvoodi puhul, nii et kaks korraga hindatavat tõmbetaotlust võivad väikeses juurutuses saada HTTP 429&#46; Kui see juhtub, kasuta CI jaoks eraldi juurutust&#46; Kui käitaja sureb enne puhastusetappi, jäävad ajutine agent ja hindamine alles&#46; Korista aeg&#45;ajalt ülejäägid&#58; agentide nimed on `<agent>-pr<number>-<run id>`ja hindamiste nimed `pr<number>-<run id>-<attempt>`&#46; Hindamise kustutamine ei kustuta loetud andmestikku&#58; pärast selle õppetunni käskude uuesti käivitamist jäid projekti andmestikud nimedega `eval-data-<timestamp>` , mis vastasid tingimusele `evals/dataset.jsonl` , alles, seega korista ka need ära (vaata [jaotist Puhastamine](#clean-up))&#46; Ära käivita tõmbetaotluste väravaid ajakava alusel uuesti&#46; Tootmise pidev hindamine on [12&#46; õppetund](../lesson-12-production-monitoring/README.md).

## Tagasipööramine

`rollback.md` on käitusjuhend&#46; Lühidalt&#58; tagasipööramine on suunamismuudatus, mitte uuesti juurutamine&#46; Suuna lõpp&#45;punkt viimasele heale versioonile käsuga `azd ai agent endpoint update`ja seejärel kontrolli, milline versioon vastab&#46; Ära kiirusta halva versiooni kustutamisega&#46; Learn ütleb selgesõnaliselt, et kustutamine ei ole tagasipööramine&#46;

## Tee torujuhe turvalisemaks

| Praktika | Põhjus |
| --- | --- |
| Kinnita iga toiming täieliku commit&#39;i SHA&#45;ga ja lisa versioon lõppu kommentaarina | Sildid muutuvad&#46; Ohustatud silt käivitub sinu torujuhtmes sinu õigustega&#46; |
| Luba Dependabotil kinnitusi uuendada | Vaata allolevat koodilõiku&#46; See uuendab koos nii SHA&#45;d kui ka kommentaari&#46; |
| Lülita sisse hoidla reegel, mis nõuab toimingutelt täieliku pikkusega commit&#39;i SHA&#45;sid | Seejärel lükkab platvorm kinnitamata toimingu tagasi, selle asemel et loota ülevaatusele&#46; |
| `permissions: {}` ülaosas ja seejärel iga töö jaoks | Töö ei saa midagi, mida ta pole küsinud&#46; `id-token: write` esineb ainult Azure&#39;i sisselogimist vajavates töödes&#46; |
| `persist-credentials: false` väljalogimisel | Töö luba ei jää väljavõetud hoidlasse&#46; |
| Ära kunagi kasuta `pull_request_target` tõmbetaotlusest pärineva koodiga | See käivitatakse saladustega&#46; Need mallid kasutavad `pull_request`. |
| Ära kunagi pane `${{ github.event.* }}` teksti sisse `run:` | Ebausaldusväärsed pealkirjad ja harunimed muutuvad shellikoodiks&#46; Edasta need kujul `env:`. |
| Ära väljasta `azd env get-values` ega toorest `azd ai agent show` väljundit | Need sisaldavad ID&#45;sid ja lõpp&#45;punkte&#46; Väljasta kaks vajalikku välja&#46; |
| Hoia ID&#45;d sammu `env:` plokkidest eemal, kui neid ei saa peita | GitHub prindib sammu `env:` väärtused logi alguses, seega edastavad mallid käituse ID&#45;sid failide kaudu kaustas `$RUNNER_TEMP`. |
| Vaata muudatused üle kaustas `.github/workflows/` Code Ownersi kaudu | Sama hoidla tõmbetaotlus võib muuta töövoogu, mis saab Azure&#39;i juurdepääsu&#46; Keskkonna `evaluation` heakskiit on teine kaitsemeede&#46; |

Dependabot loeb töövooge ainult asukohast `.github/workflows/`, seega kopeeri esmalt mallid&#46; Salvesta see failina `.github/dependabot.yml`:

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
| `azure/login` nurjub veaga `AADSTS70021`, sobivat liitidentiteedi kirjet ei leitud | Töö OIDC subjektile pole liitmandaati&#46; Töödes, kus kasutatakse `environment:` , kasutatakse keskkonna subjekti, ning `azd pipeline config` ei loo neid&#46; | Lisa mandaat juhisele `repo:<owner>/<repo>:environment:<name>` ([3&#46; samm](#add-the-environment-credentials)). |
| `azure/login` ei saa ID&#45;luba hankida | Tööl puudub `id-token: write`. | &#46; Lisa õigus ainult sellele tööle&#46; |
| `azd deploy` või `azd ai agent delete` nurjub autoriseerimisveaga (tavaliselt HTTP 403) | Identiteedil puudub projektis Foundry Useri või Contributor&#39;i roll&#46; | Määra mõlemad rollid projekti ulatuses&#46; |
| `azd ai agent show` nurjub värskes azd&#45;keskkonnas | `show` loeb väärtusi, mille `azd deploy` kirjutab azd&#45;keskkonda, ja värskel käitajal neid veel pole&#46; | Käivita `show` pärast `azd deploy` samas töös&#46; `azd ai agent endpoint show` töötab värskes keskkonnas&#46; |
| `azd ai agent doctor` (ilma `--local-only`) nurjub järgmises olekus **Majutatud agendid on aktiivsed** | Agent pole sellesse projekti veel juurutatud&#46; | Käivita `azd deploy`&#46; Torujuhe kasutab ainult `--local-only` enne juurutamist&#46; |
| „Peata, kui uuem commit on saabunud“ | Kinnitasid või käivitasid uuesti vanema käituse&#46; | Kinnita uusim käitus&#46; Tagasipööramine tähendab uuesti kinnitamist, mitte uuesti käivitamist ([rollback.md](rollback.md)). |
| Suitsutest nurjub aadressil `contains_any` | Tegu on kas tegeliku regressiooni või muutunud sõnastusega&#46; | Loe vastust töö logis, käivita sama juhtum oma sülearvutist ([2&#46; samm](#step-2-replay-the-smoke-cases))ning seejärel paranda juhiseid või laienda lubatud sõnastust&#46; |
| Hindamisel on `errored` rida | Vaikimisi vastenduses tekib tööriistakutsega ridade puhul tõrge&#46; | Vastaendage `response` väärtusele `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` nurjub | Esimesel käivitusel on vaja hindamise nime ja `--path`. | Edasta nimi, nagu töövoog seda teeb&#46; |
| Värava samm väljub koodiga 2 | Kvaliteedinõude rikkumine (vaata [jaotist Väljumiskoodid](#exit-codes)). | Loe töö kokkuvõtte tabelit ja paranda seejärel agenti või lävendit&#46; |
| `azd ai eval` hoiatab, et laienduse olekut ei saanud lugeda | `delete` käivitati väljaspool azd&#45;projekti&#46; Hoiatus on ohutu&#46; | Eira seda&#46; Kontrolli, et hindamine oleks kustutatud&#46; |
| Hindamine saab HTTP 429 | Kohtuniku juurutuse kvoot on ammendatud&#46; | Oota ja käivita uuesti, suurenda kvooti või kasuta CI jaoks eraldi juurutust&#46; |
| „Testid puuduvad/test_*.py“ tõrge | Agendil pole ühikteste&#46; | Lisa testid&#46; Testideta torujuhe ei piira midagi&#46; |
| Allesjäänud agendid nimega `<agent>-pr<number>-<run id>` | Puhastusetapp ei käivitunud&#46; | Kustuta need Foundry portaalis&#46; |

## Puhastamine

Kui ehitasid harjutamiseks päris torujuhtme, eemalda loodud ressursid&#58;

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Esimene käsk kustutab agendi, mida `dev-onboarding` teenus `azure.yaml` kirjeldab, koos kõigi selle versioonidega&#46; Käivita see agendi kaustas&#58; azd otsib teenuse nime üles failist `azure.yaml`, seega lükatakse tagasi agendi nimi, mis erineb teenuse nimest&#46; Lisa `--version <number>` ühe versiooni kustutamiseks&#46; `azd ai eval delete` eemaldab hindamise ja selle käitused, mitte loetud andmestikku&#46; Andmestikud nimega `eval-data-<timestamp>` , mille ridadele vastab sinu `evals/dataset.jsonl` , jäävad projekti, seega loetle ja kustuta ka need&#46; Andmestiku käsud pärinevad eraldi Beeta `azure.ai.dataset` laiendusest ning [9&#46; õppetund](../lesson-9-agent-optimizer/README.md#clean-up) näitab, kuidas see paigaldada, millised käsud on olemas ja miks tuleb enne eesliite alusel kustutamist andmestiku read üle vaadata&#46; Seejärel kustuta keskkonnad jaotises **Sätted** > **Keskkonnad** ning `AGENT_EVAL_ENABLED` muutuja ja eemalda kopeeritud töövood&#46; Rakenduse registreeringu kustutamine eemaldab selle liitmandaadid&#46;

## Mida kontrolliti

Kontrollitud 10&#46; detsembril 2026 versiooniga azd 1&#46;40&#46;2, `azure.ai.agents` versiooniga 1&#46;3&#46;1 ja `azure.ai.evaluations` versiooniga 1&#46;0&#46;0&#45;beta&#46;2 (**Beeta**).

**Käivita päriselt** äraviskamiseks mõeldud Microsoft Foundry projektis, käivitades töövoogude käsud käsitsi arendaja identiteediga&#58;

- 4&#46; õppetunni kasutuselevõtt `azure.yaml` ajutisesse kausta käsuga `azd ai agent init --template`ja seejärel `azd deploy --no-prompt`.
- Viis suitsutesti (5 testi 5&#45;st läbitud), nii käitusskriptiga asukohas [2&#46; samm](#step-2-replay-the-smoke-cases) kui ka tavalise päringuna asukohas [`rollback.md`](rollback.md), nii bashis kui ka PowerShellis&#46;
- Lõpp&#45;punkti kinnitamine versioonile, uue versiooni juurutamine, selle edendamine, teenindatava versiooni kontrollimine asukohas `agent_reference.version`, tagasipööramine ja `azd ai agent delete --version`.
- Muudatus `.agentignore` &#58; 4&#46; õppetunni enda `.agentignore`, `azd package` lisab `azure.yaml` koodipaketti&#46; Kui `azure.yaml` oli välistatud, ei loonud versioonivaliku muutmine ja uuesti käivitamine `azd deploy --no-prompt` uut versiooni&#46;
- Hindamisvärav&#58; `create`, `run start`, `run show --wait --fail-on`, `run output export`ja `delete`, sealhulgas tõendite filter, hindajapõhine lävend ja väljumiskoodid&#46;
- Ajutise agendi voog iga tõmbetaotluse jaoks koos puhastamisega&#46;
- `azd ai agent doctor --local-only` (7 läbitud, 0 nurjunud, 8 vahele jäetud).

**Võrguühenduseta kontrollitud:** `tests/test_agent_cicd.py` parsib mõlemad töövood ning kontrollib versioonilukke, õigusi, käivitajaid, kiirteste, hindamisfaile, tõendite filtrit ning selles README-s toodud käske ja lippe. `actionlint` Versioon 1.7.12 ei andnud ShellCheckis kummagi malli kohta ühtegi teadet.

**Käivitamata:**

- GitHubi majutatud töövoo käivitust, seega pole testitud keskkonna kinnitusi, OIDC kaudu jooksutajast sisselogimist, samaaegsuskäitumist töö kinnituse ootel olles ega artefakti üleslaadimist.
- `azd pipeline config` ja `az ad app federated-credential create`. Nende kirjeldused pärinevad abitekstist ja azd lähtekoodist.
- Selle `microsoft/ai-agent-evals` toimingu.
- Azure'i rollide minimaalne komplekt. Taasesituses kasutati arendaja identiteeti.
- Kas agendi kustutamine eemaldab ka selle Entra agendiidentiteedi.
- Eraldi lavastus- ja tootmisprojektid. Taasesituses kasutati mõlema etapi jaoks sama projekti.

## Allikad

- [CI seadistamine/CD majutatud agentide jaoks Azure Developer CLI abil](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (eelvaade)
- [CI seadistamine/CD majutatud agendi jaoks](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Hindamise käivitamine GitHub Actionis](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (eelvaade)
- [Agendihindamiste käivitamine azd CLI-ga](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (eelvaade)
- [Microsoft Foundry hindamislaienduse ülevaade](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Majutatud agentide viimine tootmiskeskkonda Azure Developer CLI abil](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Majutatud agentide haldamine](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agendi arendustsükkel Microsoft Foundrys](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Majutatud agendid Foundry Agent Service'is](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Azure'is autentimine GitHub Actionsist OpenID Connecti abil](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Azure Developer CLI CI toe uurimine/CD konveierid](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 väljalaskemärkmed](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connecti abil turvalisuse tugevdamisest](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Juurutuskeskkondade haldamine](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Turvalise kasutamise teatmik](https://docs.github.com/en/actions/reference/security/secure-use)
- [Toimingute ajakohasena hoidmine Dependaboti abil](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Töö käivitamise tingimuste kasutamine](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ja [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Järgmised sammud

- Jälgi agenti pärast väljalaset: [12. õppetund: tootmiskeskkonna seire](../lesson-12-production-monitoring/README.md).
- Täienda agenti jälgede põhjal enne järgmist väljalaset: [9. õppetund: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Käivita agendiga ajastatud töid: [10. õppetund: rutiinid](../lesson-10-routines/README.md).
- Lisa agendile mälu ja oskused: [14. õppetund: mälu ja oskused](../lesson-14-memory-and-skills/README.md).
- Vaata juurutus ise uuesti üle: [4. õppetund](../lesson-4-agentdeployment/README.md) ja [5. õppetund](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->