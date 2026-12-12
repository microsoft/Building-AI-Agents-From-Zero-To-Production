# 13 pamoka: agentų pristatymas naudojant CI/CD

4 ir 5 pamokose „Developer Onboarding“ agentą įdiegėte rankiniu būdu su `azd deploy`. Tai tinka pirmajam leidimui. Dešimtajam – ne: niekas neprisimena, kuri versija veikia, niekas pakartotinai neatlieka patikrų, o pakeitus netinkamą raginimą jis pasiekia naudotojus dar niekam jo neperskaičius.

Šioje pamokoje tam pačiam agentui sukursite konvejerį. Įvertinamas kiekvienas ištraukimo prašymas. Kiekvienas sujungimas sukuria versiją, ją išbando, įdiegia į tarpinę aplinką, atlieka dūmų testą ir perkelia į gamybinę aplinką tik žmogui patvirtinus. Gausite du paruoštus naudoti „GitHub Actions“ darbo eigų šablonus, dūmų testų failą, kurį galėsite pakartoti savo kompiuteryje, nedidelį vertinimo rinkinį ir grąžinimo į ankstesnę versiją instrukcijas.

> **Būsena:** patikrinta 2026 m. gruodžio 10 d. „ `azd ai eval` komandos (plėtinys `azure.ai.evaluations` 1.0.0-beta.2) “ ir „ `microsoft/ai-agent-evals` GitHub Action“ yra **beta versijos**, o kai kurios „Learn“ CI/CD gairių, skirtų priglobtiems agentams, dalys pažymėtos kaip **(peržiūros versija)**. Komandos ir jų išvestis gali keistis. „Learn“ puslapiai išvardyti skiltyje [Šaltiniai](#sources).

> **Kas patikrinta:** „ `tests/test_agent_cicd.py` “ ir `actionlint` “ neprisijungus atliekami testai patikrina abu darbo eigų šablonus. Darbo eigose vykdomos komandos buvo rankiniu būdu pakartotos laikino „Microsoft Foundry“ projekto aplinkoje su azd 1.40.2 ir `azure.ai.agents` 1.3.1. **„GitHub“ priglobta darbo eiga nebuvo vykdyta, o `azd pipeline config` nebuvo paleista.** Visas sąrašas pateiktas skiltyje [Kas patikrinta](#what-is-validated).

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, kuo agento pristatymas skiriasi nuo įprastos programos pristatymo.
- Nustatyti slaptažodžio nereikalaujantį „GitHub“ ir „Azure“ prisijungimą (OIDC)ir tiksliai žinoti, ką sukuria `azd pipeline config` .
- Reikalauti, kad ištraukimo prašymai atitiktų vertinimo išlaikymo rodiklio slenkstį, naudojant `azd ai eval`.
- Įdiegti į tarpinę aplinką, atlikti dūmų testą ir perkelti į gamybinę aplinką tik gavus patvirtinimą, neperduodant srauto į neišbandytą versiją.
- Grąžinti ankstesnę versiją, nukreipiant galinį punktą į žinomą veikiančią versiją.
- Užtikrinti, kad konvejeris būtų nebrangus, saugus išsišakojusių saugyklų ištraukimo prašymams ir apsaugotas nuo tiekimo grandinės atakų.

## Būtinosios sąlygos

| Jums reikia | Kodėl |
| --- | --- |
| 4 pamokos priglobto agento, įdiegto bent kartą | Konvejeris įdiegia `lesson-4-agentdeployment/hosted-agent`. |
| [3 pamokos](../lesson-3-agent-evals/README.md) (vertinimus) | Vartai pakartotinai naudoja vertintuvų, kurių balus skiria vertintojas, idėją. |
| „GitHub“ saugyklos, kurią galite administruoti, ir aplinkų | Aplinkose nustatomi patvirtinimai ir kiekvieno etapo kintamieji. „GitHub Free“ plane aplinkos prieinamos tik viešoms saugykloms. |
| „Azure Developer CLI“ (`azd`) 1.40.2 arba naujesnė versija | Šablonuose nurodyta 1.40.2 versija. |
| „ `azure.ai.agents` “ plėtinys (1.3.1) | Įdiekite jį naudodami `azd extension install azure.ai.agents --version 1.3.1`. |
| „ `azure.ai.evaluations` “ plėtinys (**Beta versija**, 1.0.0-beta.2) | Įdiekite jį naudodami `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. „ `microsoft.foundry` “ plėtinio pakete jo nėra, todėl įdiekite jį atskirai. |
| Python 3.13 | 4 pamokos agento testai CI aplinkoje vykdomi naudojant 3.13 versiją. |
| „GitHub CLI“ (`gh`) | Nustato kintamuosius ir patikrina veiksmų versijų fiksavimą. |
| `jq` ir `yq` (pasirinktinai) | Pakartokite darbo eigos veiksmus savo kompiuteryje. Šablonuose naudojamos kopijos, jau esančios „GitHub“ priglobtuose vykdymo įrenginiuose. |
| Teisės sukurti „Microsoft Entra“ programos registraciją ir priskirti vaidmenis „Foundry“ projektui | OIDC reikalinga konvejerio tapatybė. Jei negalite jos sukurti, kreipkitės į administratorių. |

Šablonai modelio diegimo pavadinimą nuskaito iš kintamojo `MODEL_DEPLOYMENT` o kurse pokalbiams naudojamas `gpt-5.1` ir vertinimo vertintojui. Modeliai nutraukiami pagal paskelbtą tvarkaraštį, todėl prieš pasirinkdami modelį konvejeriui, kuris veiks kelis mėnesius, patikrinkite [modelių nutraukimo tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) .

## Kuo agento pristatymas skiriasi nuo programos pristatymo

Agentų konvejerio etapai tokie patys kaip bet kurio kito: kūrimas, testavimas, diegimas, leidimas. Skiriasi tai, ką galima užtikrinti kiekviename etape.

| Aspektas | Įprastos programos konvejeris | Agento konvejeris |
| --- | --- | --- |
| Ką reiškia, kad testas išlaikytas | Ta pati įvestis, ta pati išvestis. Tikrinate, ar jos sutampa. | Tas pats raginimas kaskart suformuluojamas skirtingai. **Dūmų testo atvejais** tikrinamos apytikslės, didžiųjų ir mažųjų raidžių neskiriančios poeilutės, kad būtų įrodyta, jog agentas veikia ir neperžengia savo paskirties ribų. O **vertinimas** matuoja kokybę: vertinimo modelis įvertina atsakymus duomenų rinkinyje, o vartų kriterijus yra išlaikymo rodiklis, ne „viskas žalia“. |
| Kas pasikeičia neatlikus pakeitimo | Beveik nieko: priklausomybės užfiksuotos. | Modelių diegimų (versijų galiojimas baigiasi, keičiasi kvotos), įrankių galiniai punktai ir vektorių saugyklų turinys. Ta pati įrašo versija kitą savaitę gali veikti kitaip, todėl taip pat periodiškai atlikite patikras ([12 pamoka](../lesson-12-production-monitoring/README.md)). |
| Diegimas ir leidimas | Diegimas yra leidimas. | `azd deploy` sukuria naują nekintamą agento **versiją**. Agento galinis punktas aptarnauja naujausią versiją, nebent ją užfiksuojate. Leidimas – tai maršrutizavimo pakeitimas, todėl pirmiausia užfiksuokite gamybinę versiją. |
| Grąžinimas į ankstesnę versiją | Iš naujo įdiegti ankstesnę versiją. | Nukreipti galinį punktą į ankstesnę versiją. Versijos lieka tol, kol jas panaikinate, o versijų numeriai niekada nenaudojami pakartotinai. |
| Tapatybės | Viena diegimo tapatybė. | Konvejerio tapatybė diegia. Kiekvieno agento tapatybė vykdymo metu iškviečia modelius ir įrankius. Kiekvienai tapatybei suteikite tik jai reikalingus vaidmenis. |
| Aplinkos | Dažnai viena programa su keliais lizdais. | „Learn“ rekomenduoja kiekvienai aplinkai naudoti atskirą „Foundry“ projektą. |
| Testavimo vykdymo kaina | CPU minutės. | Taip pat modelio žetonai. Šios pamokos pakartotiniam vykdymui skirtame penkių eilučių vertinime sunaudota apie 10–12 tūkstančių vertintojo žetonų, o vykdymas truko apie minutę. |

## Kas įtraukta į šią pamoką

| Kelias | Kas tai |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Perduoti į `main`: sukurti ir išbandyti, įdiegti į tarpinę aplinką, atlikti dūmų testą, tada po patvirtinimo perkelti į gamybinę aplinką. |
| `workflows/evaluate-agent.yml` | Ištraukimo prašymų vartai: neprisijungus atliekamos patikros visiems, tiesioginis vertinimas – ištraukimo prašymams iš tos pačios saugyklos. |
| `smoke-cases.json` | Penki pakartotinai vykdomi dūmų testų atvejai, tokio pat formato, kokį naudoja kurso dūmų testų darbo eiga. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Vertinimo apibrėžtis ir penkių eilučių duomenų rinkinys. |
| `evals/evidence.jq` | Sukuria įrodymų artefaktą iš leidžiamų failų sąrašo, todėl agento atsakymai niekada nepalieka vykdymo aplinkos. |
| `rollback.md` | Grąžinimo į ankstesnę versiją instrukcijos. |

Darbo eigos yra šiame aplanke, o ne `.github/workflows/`, todėl jos niekada nevykdomos kurso saugykloje. Norėdami jas naudoti, nukopijuokite į savo saugyklą ([5 veiksmas](#step-5-copy-and-adapt-the-templates)).

## Konvejeris trumpai

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Vartai | Kur | Konvejeris sustabdomas, kai |
| --- | --- | --- |
| Vienetų testai | `build-test`, `offline-checks` | Nepavyksta bet kuris agento testas arba agentas neturi testų. |
| `azd ai agent doctor --local-only` | `build-test` | Sugadintas projekto apibrėžties arba pakavimo failas. Prisijungti prie „Azure“ nereikia. |
| Dūmų testo atvejai | `deploy-staging`, `promote-production` | Įdiegta versija neatsako arba nukrypsta nuo savo paskirties. |
| Vertinimo išlaikymo rodiklis | `live-eval` | Mažiau nei 80 procentų eilučių išlaiko vertinimą. |
| Aplinkos patvirtinimas | `evaluation`, `production` | Reikalingas tikrintojas dar nepatvirtino. |
| Aptarnaujamos versijos patikra | `promote-production` | Galinis punktas neaptarnauja ką tik perkeltos versijos. |

## 1 veiksmas: atlikite patikras savo kompiuteryje

Paleiskite tai, ką vykdo `build-test` užduotis, kad raudonas konvejeris niekada jūsų nenustebintų.

**„PowerShell“**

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

Tada atlikite neprisijungus vykdomą projekto patikrą. Prisijungti nereikia: „Foundry“ projekto vietaženkliai atstoja tikrąsias reikšmes.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Komanda baigia darbą su kodu 0, jei bent viena patikra išlaikyta ir nė viena nepatyrė nesėkmės; su kodu 1, jei bent viena patikra nepavyko; ir su kodu 2, jei visos patikros praleistos. `azd env new` naują aplinką nustato kaip numatytąją, todėl baigę ištrinkite aplanką `.azure/offline` ir paleiskite `azd env select <your-environment>` , kad grįžtumėte prie savo aplinkos.

## 2 veiksmas: pakartokite dūmų testo atvejus

`smoke-cases.json` yra tokios pat struktūros kaip failas, kurį naudoja kurso dūmų testų darbo eiga. Kiekvienas atvejis pateikia raginimą agento „Responses“ galiniam punktui ir patikrina atsakymą:

| Tikrinimas | Reikšmė |
| --- | --- |
| `status` | HTTP būsena turi sutapti. |
| `contains_any` | Turi būti bent vienas iš nurodytų žodžių. |
| `contains_all` | Turi būti visi nurodyti žodžiai. |
| `contains_none` | Neturi būti nė vieno nurodyto žodžio. |

Lyginant nepaisoma didžiųjų ir mažųjų raidžių, todėl agentas gali atsakymą suformuluoti kitaip. `save_response_id_as` „ `use_previous_response_id` “ sujungia du ėjimus – taip `threading-turn-2` patikrina, ar agentas prisimena, ką jam pasakėte.

Dūmų testo atvejų turėkite nedaug, kad jie būtų nebrangūs. Jie įrodo, kad agentas veikia ir neperžengia savo paskirties ribų. Vertinant tikrinama kokybė.

Konvejeris šiuos atvejus vykdo naudodamas veiksmą `JFolberth/ai-smoketest` . Tą patį vykdymo scenarijų, užfiksavę tą pačią įrašo versiją, galite paleisti savo kompiuteryje. Pirmiausia įdiekite agentą ir nuskaitykite jo sukurtą versiją:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

„ `show` “ išvestyje yra identifikatorių, todėl nuskaitykite tik reikalingus laukus: `name`, `version` ir `status`.

**„PowerShell“**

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

Pakeiskite `--agent-version 1` nurodyta versija `show` . Jei norite patikrinti galinio punkto aptarnaujamą versiją, vėliavėlės nenurodykite. Nustatykite `FOUNDRY_PROJECT_ENDPOINT` į `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Baigę panaikinkite `smoke-tests.py` . Tai atsisiųsta kopija, o ne pamokos dalis.

## 3 veiksmas: leiskite „GitHub“ prisijungti prie „Azure“ be slapto rakto

„OpenID Connect“ (OIDC) leidžia darbo eigai „GitHub“ trumpalaikį prieigos raktą iškeisti į „Azure“ prieigos raktą. Slaptažodžio saugoti nereikia. „Azure“ pasitiki **federaciniu kredencialu** , kuriame nurodyta: šios saugyklos prieigos raktai su šia tema gali veikti kaip ši programa. Veiksmas `azure/login` atlieka apsikeitimą. `azd config set auth.useAzCliAuth true` tada nurodo azd pakartotinai naudoti tą „Azure CLI“ seansą.

Tapatybę galite sukurti dviem būdais:

| | `azd pipeline config` | Rankiniu būdu (portale arba `az`) |
| --- | --- | --- |
| Pastangos | Viena interaktyvi komanda. | Daugiau veiksmų. |
| Vaidmenys | Pagal numatytuosius nustatymus suteikiami „Contributor“ ir „User Access Administrator“ vaidmenys. `--principal-role` pakeičia vaidmenis. | Suteikiate tuos, kuriuos nurodo „Learn“: **„Foundry User“** ir **„Contributor“** „Foundry“ projekte. |
| Federaciniai kredencialai | Tik šakos ir ištraukimo prašymo temos. | Po vieną kiekvienai naudojamai temai, įskaitant aplinkas. |
| Kintamieji | Įrašo saugyklos kintamuosius. | Juos įrašote patys. |
| Tinka | mokymuisi bandomojoje prenumeratoje. | Bendroms ir gamybinėms prenumeratoms. |

### Ką `azd pipeline config` atlieka

`azd pipeline config` yra interaktyvi. Jos negalima vykdyti su `--no-prompt`, net jei azd pats CI aplinkoje įjungia režimą be raginimų. Kadangi ši komanda keičia jūsų nuomotoją, šioje pamokoje jos **ne** vykdėme. Toliau pateiktas aprašas paimtas iš komandos žinyno ir azd 1.40.2 šaltinio kodo.

```bash
azd pipeline config
```

Komanda:

1. sukuria arba pakartotinai panaudoja (`--principal-id`, `--principal-name`)„Microsoft Entra“ programos registraciją ir paslaugos pagrindinį objektą.
2. Priskiria jai vaidmenis. Pagal numatytuosius nustatymus prenumeratoje suteikiami „Contributor“ ir „User Access Administrator“ vaidmenys – konvejeriui diegti tai gerokai daugiau, nei reikia.
3. Prideda federacinius kredencialus su teikėju `https://token.actions.githubusercontent.com` ir auditorija `api://AzureADTokenExchange`. Temos yra `repo:<owner>/<repo>:pull_request`, dabartinė šaka ir `main`.
4. Nustato saugyklos **kintamuosius**, , o ne slaptus raktus: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ir `AZURE_CLIENT_ID`. Šie ID nėra kredencialai. Slaptieji raktai pateikiami tik iš `pipeline.secrets` „ `azure.yaml`.
5. Prideda pradinį `.github/workflows/azure-dev.yml` failą, jei saugykloje jo nėra. Jame neužfiksuota veiksmo versija ir yra aukščiausio lygio `id-token: write`, todėl vietoj jo naudokite šios pamokos šablonus.

Ji **nesukuria** federuotųjų kredencialų, skirtų „GitHub“ aplinkoms. Jei naudojote senesnę azd versiją, o jūsų Bicep arba Terraform parametruose yra kabučių, pasvirųjų brūkšnių arba naujų eilučių, atnaujinę iki azd 1.40.2 paleiskite dar kartą, nes šiame leidime pakeistas tokių reikšmių saugojimo būdas (žr. leidimo pastabas skiltyje [Šaltiniai](#sources)).

Nenaudokite `--auth-type client-credentials` šiam konvejeriui. Jis sukuria ilgalaikę paslaptį, kurios kaip tik išvengiama naudojant OIDC.

### Pridėkite aplinkų kredencialus

Užduotis, kurioje nurodyta `environment:` gauna OIDC temą `repo:<owner>/<repo>:environment:<name>`. Kiekvienai iš trijų šablonuose esančių aplinkų reikia atskiro federuotojo kredencialo:

| Užduotis | Aplinka | Tema |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Išsaugokite tai kaip `credential-production.json`, tada pakartokite su kitų dviejų aplinkų pavadinimais ir temomis. Šis veiksmas pamokoje nebuvo vykdomas:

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

Tada priskirkite tapatybei vaidmenis, kuriuos „Learn“ nurodo kodo diegimui, **Foundry User** ir **Contributor**, tiksliniame „Foundry“ projekte. Priskirkite vaidmenį projektui, o ne prenumeratai. Konteinerių diegimui reikia papildomų „Azure Container Registry“ vaidmenų. Gamybinei aplinkai naudokite atskirą „Foundry“ projektą ir, jei įmanoma, atskirą tapatybę.

## 4 veiksmas: sukurkite aplinkas ir kintamuosius

Sukurkite aplinkas skiltyje **Parametrai** > **Aplinkos**:

| Aplinka | Naudojama | Apsauga |
| --- | --- | --- |
| `evaluation` | Tiesioginis ištraukimo užklausos įvertinimas | Privalomi tikrintojai. Ištraukimo užklausa iš tos pačios saugyklos gali pakeisti darbo eigos failą, todėl šis patvirtinimas neleidžia neperžiūrėtam kodui pasiekti „Azure“. |
| `staging` | Diegti į parengimo aplinką | Diegimo šakos: `main` tik. |
| `production` | Perkelti į gamybinę aplinką | Privalomi tikrintojai (iki šešių), **Neleisti savęs peržiūrėti**, diegimo šakos: `main` tik. |

Užduoties `environment:` nustato, kurios aplinkos kintamuosius ir paslaptis ji skaito; aplinkos paslaptys užduotį pasiekia tik patvirtinus jos vykdymą. Todėl šablonai „Foundry“ reikšmes skaito iš kiekvienos aplinkos. Vienintelė išimtis – `AGENT_EVAL_ENABLED`: `live-eval` užduoties `if:` įvertinama dar nežinant jos aplinkos, todėl šis jungiklis turi būti saugyklos **kintamasis** .

Pridėkite šiuos kintamuosius prie **kiekvienos** aplinkos, naudodami tai aplinkai skirtas reikšmes. Naudokite `gh variable set` arba parametrų puslapį:

| Pavadinimas | Reikšmė |
| --- | --- |
| `AZURE_CLIENT_ID` | Programos registracijos programos (kliento) ID. |
| `AZURE_TENANT_ID` | Jūsų „Entra“ nuomotojo ID. |
| `AZURE_SUBSCRIPTION_ID` | Prenumerata, kurioje yra „Foundry“ projektas. |
| `AZURE_LOCATION` | Projekto regionas, pavyzdžiui, `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projekto „Azure“ ištekliaus ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Modelio diegimo pavadinimas tame projekte, pavyzdžiui, `gpt-5.1`. |
| `VECTOR_STORE_ID` | Vektorių saugykla, kurioje „Lesson 4“ agentas atlieka paiešką. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Tada įjunkite tiesioginį vertinimą. Jis išjungtas, kol nenustatysite šio saugyklos kintamojo:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Paslaptys ar kintamieji?

| Reikšmė | Saugoti kaip | Kodėl |
| --- | --- | --- |
| Kliento, nuomotojo ir prenumeratos ID | Kintamasis (arba aplinkos paslaptis, jei jūsų organizacija teikia pirmenybę tokiam būdui) | Jie nurodo tapatybę. Tai nėra kredencialai: kas gali prisijungti, nustato federuotojo kredencialo tema. Šablonai skaito `secrets.X || vars.X`, todėl tinka abu variantai. |
| „Foundry“ galinis punktas, projekto ID, modelio pavadinimas | Kintamasis | Konfigūracija. |
| Slaptažodžiai, raktai, kliento paslaptys | Niekur. | OIDC jų nebereikia. Jei vis dėlto pridedate, saugokite kaip aplinkos paslaptį ir niekada jos nespausdinkite. |

## 5 veiksmas: nukopijuokite ir pritaikykite šablonus

**„PowerShell“**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Prieš perkeldami pakeitimus į saugyklą, pakeiskite šias reikšmes:

| Kur | Kas |
| --- | --- |
| `env:` kiekvieno failo viršuje | `AGENT_DIR`, `SERVICE` (paslaugos pavadinimą faile `azure.yaml`), `SMOKE_CASES`, taip pat prisegtas versijas. |
| `paths:` filtrai | Filtrai negali nuskaityti `env`, todėl pakeiskite ir tiesioginius kelių įrašus. |
| `PASS_RATE`, `MAX_ROWS` | vartų slenkstį ir duomenų rinkinio dydžio ribą faile `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ir savo duomenų rinkinį. |

Kiekvienas šablonuose naudojamas veiksmas prisegtas prie viso įvykdymo SHA, o versija nurodyta pabaigos komentare. Patys patikrinkite kiekvieną prisegtą versiją. Komanda parodo įvykdymą, į kurį nukreipia žyma:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Jei naudojate `actions/checkout` su `v7.0.1` parodoma `3d3c42e5aac5ba805825da76410c181273ba90b1`, šablonuose naudojama reikšmė.

## Kaip veikia diegimo darbo eiga

`deploy-hosted-agent.yml` vykdoma perkėlus pakeitimus į šaką `main` kai pakeičiamas agentas, dūmų testų atvejai arba darbo eiga, taip pat pareikalavus. Aukščiausio lygio `permissions` yra tušti. Kiekviena užduotis prašo tik jai reikalingų teisių, o tik dvi diegimo užduotys gauna `id-token: write`.

### Kompiliavimas ir testavimas

`build-test` neturi prieigos prie „Azure“. Ji įdiegia agento priklausomybes, vykdo jo vienetų testus (ir nutrūksta, jei testų nėra, nes konvejeris be testų nieko nekontroliuoja), patikrina `smoke-cases.json` naudodama `jq`, tada vykdo `azd ai agent doctor --local-only` su vietaženklio reikšmėmis.

### Diegti į parengimo aplinką

`deploy-staging` vykdoma `staging` aplinkoje, po vieną (`cancel-in-progress: false`, todėl naujesnis vykdymas laukia, užuot nutraukęs diegimą įpusėjus). Ji prisijungia naudodama OIDC, tada:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` vykdoma naujame vykdyklės egzemplioriuje, todėl darbo eiga nustato visas agentui reikalingas reikšmes `azure.yaml` : nuomotoją, projekto galinį punktą ir ID, modelio diegimą bei vektorių saugyklą. Darbo eiga įrašo `show` išvestį į failą, esantį po `$RUNNER_TEMP` ir išveda tik versiją bei būseną. Būsena turi būti `active`. Tada dūmų testai vykdomi būtent su ta versija.

Prieš diegdama darbo eiga patikrina, ar `azure.yaml` yra įtraukta į agento `.agentignore`sąrašą. azd supakuoja `azure.yaml` kartu su kodu, nebent jį neįtraukiate, o gamybinės aplinkos užduotis pakeičia `azure.yaml` vykdyklės darbo srityje. Jei jo neįtrauksite, maršrutizavimo pakeitimas pakeis paketą ir sukurs naują versiją.

### Perkelti į gamybinę aplinką

`promote-production` laukia tikrintojo. Tikrintojas gali patvirtinti praėjus kelioms valandoms po pakeitimų perkėlimo, todėl užduotis pradeda veikti su apsauginiu patikrinimu: jei `main` yra naujesnis įvykdymas už tą, kurį ši vykdymo eiga sukūrė, ji sustoja. Patvirtinkite naujesnę vykdymo eigą. Tada:

1. **Raskite šiuo metu gamybinėje aplinkoje teikiamą versiją.** Naujame vykdyklės egzemplioriuje nėra agento azd būsenos, todėl užduotis per „Foundry REST API“ užklausia, kurią versiją teikia galinis punktas. 404 reiškia, kad tai pirmasis leidimas.
2. **Prisekite gamybinę aplinką prie tos versijos.** Galinis punktas naudoja naujausią versiją, nebent versijų parinkiklis nurodo kitaip, o `azd deploy` pritaiko parinkiklį faile `azure.yaml`. Todėl užduotis faile įrašo 100 procentų taisyklę, skirtą dabartinei versijai, į `azure.yaml`, tada vykdo `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ir patikrina rezultatą naudodama `azd ai agent endpoint show "$SERVICE" -o json`. Nauja versija nesukuriama.
3. **Įdiekite bandomąją versiją.** `azd deploy --no-prompt` sukuria naują versiją. Gamybinė aplinka ir toliau teikia prisegtą versiją.
4. **Išbandykite bandomąją versiją** naudodami prie konkrečios versijos prisegtą sesiją. Prisegta sesija naudoja bandomąją versiją, kol veikia jos skaičiavimo ištekliai. Pasibaigus neveiklumo laikui (pagal numatytuosius nustatymus – 15 minučių) ji vėl naudoja galinio punkto versiją.
5. **Perkelkite į gamybinę aplinką.** Įrašykite 100 procentų taisyklę bandomajai versijai ir dar kartą paleiskite `endpoint update` .
6. **Patikrinkite.** Nauja užklausa be sesijos turi gauti atsakymą iš perkeltos versijos. Atsakyme ji nurodoma lauke `agent_reference.version`.
7. **Dar kartą atlikite dūmų testą taip, kaip tai darytų klientai**, be versijos nurodymo.
8. **Atšaukite pakeitimus, jei įvyko klaida.** Jei po perkėlimo nepavyksta atlikti kurio nors veiksmo, užduotis vėl prisega ankstesnę versiją. Bandomoji versija niekada neištrinama. Žr. [rollback.md](rollback.md).

Svarbios trys detalės – pamokos pakartojimo metu pastebėtos visos trys:

- Parinkiklis yra tiesioginė reikšmė. azd neišplečia `${VAR}` faile `agentEndpoint`, todėl užduotis pakeičia failą vykdyklės darbo srityje. Pakeitimas niekada neperkeliamas į saugyklą.
- Parinkiklis priima vieną taisyklę, kurios reikšmė yra 100 procentų. Dviejų taisyklių skaidinys buvo atmestas su HTTP 400, todėl šablonai visą srautą nukreipia į vieną versiją.
- Pirmojo leidimo negalima apsaugoti šiuo patikrinimu. Nėra versijos, kurią būtų galima prisegti, o pagal numatytuosius nustatymus parinkiklis naudoja naujausią versiją. Patvirtinimas ir parengimo aplinkos dūmų testas vis tiek suteikia apsaugą.

## 6 veiksmas: reikalaukite vertinimo ištraukimo užklausose

`evaluate-agent.yml` turi dvi užduotis.

**`offline-checks`** vykdoma kiekvienai ištraukimo užklausai, įskaitant užklausas iš išorinių šakučių. Ji vykdo agento testus, patikrina dūmų testų atvejus, įsitikina, kad vertinimo apraše yra vienas agento tikslas ir bent vienas vertintojas, ir nutraukia darbą, jei duomenų rinkinys tuščias, jame yra eilutė be `query`arba eilučių yra daugiau nei `MAX_ROWS` . Ji nenaudoja žetonų.

**`live-eval`** vykdoma tik kai tenkinamos visos šios sąlygos: saugyklos kintamasis `AGENT_EVAL_ENABLED` yra `true`, ištraukimo užklausa pateikta iš tos pačios saugyklos, ji nėra juodraštinė, o autorius nėra „Dependabot“. Ištraukimo užklausos iš išorinių šakučių ir „Dependabot“ užklausos negauna paslapčių ar OIDC žetono, todėl niekada nepasiekia šios užduoties. Ji:

1. Įdiegia ištraukimo užklausos kodą kaip **laikiną agentą** pavadinimu `<agent>-pr<number>-<run id>`, suteikdama paslaugai naują pavadinimą vykdyklės kopijoje `azure.yaml`. Kiekviena ištraukimo užklausa išbando savo kodą ir niekada neliečia tikrojo agento.
2. Atlieka laikinojo agento dūmų testus. Penkios nebrangios užklausos patvirtina, kad diegimas veikia, prieš vertinimui sunaudojant vertinimo žetonus.
3. Užregistruoja vertinimą vykdymui unikaliu pavadinimu, jį paleidžia ir laukia:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Sukuria **įrodymų** artefaktą su `evals/evidence.jq`, įrašo suvestinės lentelę į užduoties rezultatus ir pažymi patikrą kaip nepavykusią, jei vartų patikra nepraėjo.
5. Visada, net jei užduotis nepavyksta arba atšaukiama, ištrina vertinimą ir laikinąjį agentą:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Kaip apskaičiuojamas išlaikytų vertinimų rodiklis

`--fail-on "pass-rate=0.8"` apskaičiuoja išlaikytų eilučių dalį nuo visų eilučių. Nepavykusios, klaidingos ir praleistos eilutės įskaičiuojamos į rezultatą, todėl viena sugedusi eilutė turi tokį pat poveikį kaip vienas neteisingas atsakymas.

Apraše faile `evals/azure.eval.yaml` naudojamas įtaisytasis `builtin.relevance` vertintojas, kuris kiekvieną atsakymą įvertina nuo 1 iki 5. Eilutė išlaikoma, kai jos įvertis pasiekia vertintojo slenkstį, kuris yra 3, nebent nustatote `initializationParameters.threshold`. Pakartojimas patvirtino, kad kiekvienam vertintojui nustatytas slenkstis taikomas. Vertinimo modelis nurodomas faile `MODEL_DEPLOYMENT`, todėl vykdymui nereikia kito diegimo.

Per pakartojimą laiko pareikalavo dvi detalės:

- **Susiekite atsakymą su `{{sample.output_text}}`.** Pagal numatytąjį susiejimą siunčiama `sample.output_items`, todėl eilutės, kuriose agentas iškvietė priglobtą MCP įrankį, sukelia klaidą. Klaidingos eilutės mažina išlaikytų vertinimų rodiklį.
- **Pirmajam vykdymui naudokite vertinimo pavadinimą, o ne jo ID.** `azd ai eval run start` reikia `--eval <name>` ir `--path`. Naujo vykdyklės egzemplioriaus `create` visada sukuria naują vertinimų grupę, todėl kiekvienam vykdymui suteikiamas atskiras pavadinimas, o grupė ištrinama.

### Išėjimo kodai

„Learn“ nurodo, kad komanda grąžina 1 ir už kokybės pažeidimą, ir už veikimo klaidą. Pakartojimo metu azd 1.40.2 su `azure.ai.evaluations` 1.0.0-beta.2 grąžino **2** už kokybės pažeidimą, o **1** už veikimo klaidą. Darbo eiga bet kokį nenulinį išėjimo kodą laiko klaida, todėl skirtumas jai nesvarbus. Taip turėtų elgtis ir jūsų scenarijai.

### Kas įtraukiama į įrodymus

Neapdorotame eksporte yra visi agento atsakymai, ataskaitos nuoroda ir naudotojo vardas, todėl darbo eiga jo niekada neįkelia. `evals/evidence.jq` kopijuoja tik leidžiamų duomenų sąrašą: vartų nustatymus, vykdymo būseną ir skaičius, žetonų naudojimą, o kiekvienai eilutei – užklausą, agento versiją, vertintoją, balą, ribą, žymą ir teisėjo priežastį, sutrumpintą iki 300 simbolių. Priežastyje gali būti pacituoti keli atsakymo žodžiai, todėl šį artefaktą laikykite jautriu. Jis saugomas 14 dienų. Neapdoroti failai ištrinami valymo veiksme.

### Paleiskite vartus patys

Prieš pasitikėdami CI, paleiskite vartus su įdiegtu agentu. `evals/azure.eval.yaml` tikslus `dev-onboarding`.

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

Paimkite `<run-id>` iš `run start` išvesties. Perduokite vartų išėjimo kodą į `--arg gate_exit`. `export.json` yra visi atsakymai ir ataskaitos nuoroda, todėl šis failas įtrauktas į .gitignore. Baigę jį ištrinkite. Naudodami PowerShell, pakeiskite `"$FOUNDRY_PROJECT_ENDPOINT"` į `$env:FOUNDRY_PROJECT_ENDPOINT` ir naudokite `cd lesson-13-agent-cicd\evals`.

### Alternatyvos (Beta)

Learn taip pat aprašo `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), kuri priima agentų ID kaip `name:version`. Tai **Beta**, tai kintanti žyma, o šioje pamokoje ši veiksena nebuvo paleista. Jei ją naudosite, kaip ir bet kurią kitą čia naudojamą veikseną, prisegkite prie peržiūrėtos įvykdyties SHA.

### Pastaba apie Evals API

OpenAI Python SDK pateikia pranešimą, kad OpenAI platformos Evals API nebenaudojama, o jos išjungimo data – 2026 m. lapkričio 30 d. Šios pamokos vertinimai 2026 m. gruodžio 10 d. vis dar buvo sėkmingi, o tą dieną patikrintuose Learn puslapiuose, skirtuose `azd ai eval` ir GitHub Action, apie API atsisakymą neužsimenama. Šioje pamokoje naudojamas `azd ai eval`, t. y. kelias, kurį Learn dokumentuoja dujotiekiams. Prieš pradėdami tuo remtis, dar kartą peržiūrėkite Learn puslapius, esančius skiltyje [Šaltiniai](#sources) , ir stebėkite, ar neatsirado pakeitimų.

## Šakų apsauga

Apsaugokite `main` skiltyje **Nustatymai** > **Šakos** (arba taisyklių rinkinyje):

- Reikalaukite, kad prieš sujungiant būtų pateikta ištraukimo užklausa ir gautas Code Owners patvirtinimas. Pridėkite `CODEOWNERS` įrašą, skirtą `.github/workflows/` kad darbo eigos pakeitimus peržiūrėtų už dujotiekį atsakingi žmonės.
- Reikalaukite būsenos patikrų **Patikros neprisijungus** ir **Įvertinti ištraukimo užklausos agentą**.
- Reikalaukite, kad prieš sujungiant šakos būtų atnaujintos.
- Blokuokite priverstinį siuntimą ir ištrynimą.

Privaloma užduotis, kuri yra **praleista** praneša būseną `Success` ir netrukdo sujungti. Taip tiesioginių vartų patikra apeinama išsišakojusių saugyklų ištraukimo užklausose, juodraštinėse ištraukimo užklausose ir tada, kai `AGENT_EVAL_ENABLED` nenustatytas. Išsišakojusių saugyklų atveju peržiūrėkite pakeitimą, tada nusiųskite šaką į savo saugyklą, kad ištraukimo užklausa būtų iš tos pačios saugyklos ir vartai būtų paleisti. Trūkstamą `AGENT_EVAL_ENABLED` laikykite išjungtais vartais, o ne sėkmingu patikrinimu.

## Išlaidų kontrolė

| Priemonė | Kaip ji naudojama šablonuose |
| --- | --- |
| Kelio filtrai | Abi darbo eigos vykdomos tik tada, kai pasikeičia agentas, vertinimas, dūmų testų atvejai arba darbo eigos failas. |
| Lygiagretumo valdymas | Vertinimo eiga atšaukia senesnį tos pačios ištraukimo užklausos vykdymą. Diegimo užduotys įtraukiamos į eilę, todėl diegimas niekada nenutraukiamas įpusėjęs. |
| Praleidimo taisyklės | Juodraštinės ištraukimo užklausos, išsišakojusių saugyklų ištraukimo užklausos ir Dependabot ištraukimo užklausos niekada nepaleidžia tiesioginės užduoties. |
| Jungiklis | Tiesioginė užduotis lieka išjungta, kol `AGENT_EVAL_ENABLED` yra `true`. |
| Eilučių limitas | `MAX_ROWS` (25) sustabdo užduotį neprisijungus dar prieš išleidžiant žetonus. |
| Maži duomenų rinkiniai | Penkių eilučių vertinimui prireikė maždaug 10–12 tūkst. teisėjo žetonų, o jis truko 50–75 sekundes. |

Teisėjo iškvietimai įskaičiuojami į diegimo žetonų per minutę kvotą, todėl dvi tuo pačiu metu vykdomos ištraukimo užklausos, kai atliekamas vertinimas, mažame diegime gali gauti HTTP 429 klaidą. Jei taip nutinka, CI naudokite atskirą diegimą. Jei vykdyklė sugenda prieš valymo veiksmą, laikinas agentas ir vertinimas lieka. Kartkartėmis pašalinkite likučius: agentai pavadinti `<agent>-pr<number>-<run id>`, vertinimai – `pr<number>-<run id>-<attempt>`. Ištrynus vertinimą, jo skaitytas duomenų rinkinys neištrinamas: pakartotinai įvykdžius šios pamokos komandas, projekte vis dar buvo duomenų rinkinių, pavadintų `eval-data-<timestamp>` ir atitinkančių `evals/dataset.jsonl` , todėl pašalinkite ir juos (žr. [Valymas](#clean-up)). Nepaleiskite ištraukimo užklausų vartų pagal tvarkaraštį. Nuolatinis gamybinės aplinkos vertinimas aptariamas [12 pamokoje](../lesson-12-production-monitoring/README.md).

## Atšaukimas

`rollback.md` aprašytas veiksmų vadove. Trumpai tariant, atšaukimas yra maršrutizavimo pakeitimas, o ne pakartotinis diegimas. Prisekite galinį tašką prie paskutinės tinkamos versijos naudodami `azd ai agent endpoint update`, tada patikrinkite, kuri versija atsako. Neskubėkite ištrinti netinkamos versijos. Learn aiškiai nurodo, kad ištrynimas nėra atšaukimas.

## Sustiprinkite dujotiekį

| Praktika | Kodėl |
| --- | --- |
| Prisekite kiekvieną veikseną prie viso įvykdyties SHA, o versiją nurodykite gale esančiame komentare | Žymos keičiasi. Pažeista žyma jūsų leidimais vykdo kodą dujotiekyje. |
| Leiskite Dependabot atnaujinti prisegimus | Žr. toliau pateiktą fragmentą. Jis kartu atnaujina SHA ir komentarą. |
| Įjunkite saugyklos politiką, reikalaujančią naudoti viso ilgio įvykdyties SHA veiksenoms | Tuomet platforma atmeta nepriseką veikseną, užuot pasikliovusi peržiūra. |
| `permissions: {}` viršuje, o tada kiekvienoje užduotyje | Užduotis negauna nieko, ko nepaprašė. `id-token: write` rodoma tik užduotyse, kurios prisijungia prie Azure. |
| `persist-credentials: false` atlikdami checkout | Užduoties žetonas nelieka išsiregistruotoje saugykloje. |
| Niekada nenaudokite `pull_request_target` su ištraukimo užklausos kodu | Ji vykdoma naudojant paslaptis. Šiuose šablonuose naudojama `pull_request`. |
| Niekada nedėkite `${{ github.event.* }}` teksto į `run:` | Nepatikimi pavadinimai ir šakų vardai gali tapti apvalkalo kodu. Perduokite juos per `env:`. |
| Nespausdinkite `azd env get-values` arba neapdorotos `azd ai agent show` išvesties | Juose yra ID ir galinių punktų. Spausdinkite tik du jums reikalingus laukus. |
| Laikykite ID atokiau nuo veiksmų `env:` blokų, kurių negalite paslėpti | GitHub kiekvieno veiksmo `env:` reikšmes spausdina žurnalo pradžioje, todėl šablonuose vykdymo ID perduodami per failus, esančius `$RUNNER_TEMP`. |
| Peržiūrėkite pakeitimus, susijusius su `.github/workflows/` per Code Owners | Toje pačioje saugykloje esanti ištraukimo užklausa gali pakeisti darbo eigą, kuriai suteikta prieiga prie Azure. Aplinkos `evaluation` patvirtinimas yra antroji kontrolės priemonė. |

Dependabot nuskaito tik darbo eigas, esančias `.github/workflows/`, todėl pirmiausia nukopijuokite šablonus. Išsaugokite tai kaip `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Trikčių šalinimas

| Požymis | Priežastis | Sprendimas |
| --- | --- | --- |
| `azure/login` nepavyksta, pateikiama klaida `AADSTS70021`, nerastas atitinkamas federuotosios tapatybės įrašas | Užduoties OIDC subjektas neturi federuotųjų kredencialų. Užduotys, kuriose naudojama `environment:` naudoja aplinkos subjektą, o `azd pipeline config` tokių kredencialų nesukuria. | Pridėkite kredencialą, skirtą `repo:<owner>/<repo>:environment:<name>` ([3 veiksmui](#add-the-environment-credentials)). |
| `azure/login` nepavyksta gauti ID žetono | Užduočiai trūksta `id-token: write`. | Pridėkite šį leidimą tik tai užduočiai. |
| `azd deploy` arba `azd ai agent delete` nepavyksta dėl autorizavimo klaidos (paprastai HTTP 403) | Tapatybei nesuteiktas Foundry User arba Contributor vaidmuo projekte. | Priskirkite abu vaidmenis projekto apimtyje. |
| `azd ai agent show` nepavyksta naujoje azd aplinkoje | `show` nuskaito reikšmes, kurias `azd deploy` įrašo į azd aplinką, o naujoje vykdyklėje jų dar nėra. | Paleiskite `show` po `azd deploy` toje pačioje užduotyje. `azd ai agent endpoint show` veikia naujoje aplinkoje. |
| `azd ai agent doctor` (be `--local-only`) nepavyksta **Priglobti agentai aktyvūs** | Agentas dar nebuvo įdiegtas tame projekte. | Paleiskite `azd deploy`. Dujotiekyje naudojama tik `--local-only` prieš diegimą. |
| „Sustabdyti, jei atsirado naujesnis įvykdymas“ | Patvirtinote arba iš naujo paleidote senesnį vykdymą. | Patvirtinkite naujausią vykdymą. Atšaukiama prisegant kitą versiją, o ne paleidžiant iš naujo ([rollback.md](rollback.md)). |
| Dūmų testo atvejis nepavyksta ties `contains_any` | Arba įvyko tikra regresija, arba pasikeitė formuluotė. | Perskaitykite atsakymą užduoties žurnale, paleiskite tą patį atvejį savo kompiuteryje ([2 veiksmą](#step-2-replay-the-smoke-cases)), tada pataisykite instrukcijas arba praplėskite atpažįstamų žodžių sąrašą. |
| Vertinime yra `errored` eilučių | Numatytasis atsakymo susiejimas pateikia klaidų eilutėse su įrankių iškvietimais. | Susiekite `response` su `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` nepavyksta | Pirmajam vykdymui reikia vertinimo pavadinimo ir `--path`. | Perduokite pavadinimą, kaip tai daro darbo eiga. |
| Vartų veiksmas baigiasi išėjimo kodu 2 | Kokybės pažeidimas (žr. [Išėjimo kodai](#exit-codes)). | Perskaitykite darbo suvestinės lentelę, tada pataisykite agentą arba ribą. |
| `azd ai eval` įspėja, kad nepavyko perskaityti plėtinio būsenos | `delete` buvo paleista ne azd projekte. Įspėjimo galima nepaisyti. | Nepaisykite jo. Patikrinkite, ar vertinimas ištrintas. |
| Vertinimas gauna HTTP 429 | Išeikvota teisėjo diegimo kvota. | Palaukite ir paleiskite dar kartą, padidinkite kvotą arba CI naudokite atskirą diegimą. |
| „Nėra testų/test_*.py“ klaida | Agentas neturi vienetinių testų. | Pridėkite testų. Du dujotiekis be testų nieko netikrina. |
| Likę agentai pavadinti `<agent>-pr<number>-<run id>` | Valymo veiksmas nebuvo įvykdytas. | Ištrinkite juos Foundry portale. |

## Valymas

Jei praktikai sukūrėte tikrą dujotiekį, pašalinkite sukurtus išteklius:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Pirmoji komanda ištrina agentą, kurį aprašo `dev-onboarding` paslauga, esanti `azure.yaml` su visomis jo versijomis. Vykdykite ją agento aplanke: azd ieško paslaugos pavadinimo faile `azure.yaml`, todėl agento pavadinimas, kuris skiriasi nuo paslaugos pavadinimo, bus atmestas. Pridėkite `--version <number>` kad ištrintumėte vieną versiją. `azd ai eval delete` pašalina vertinimą ir jo vykdymus, bet ne jo skaitytą duomenų rinkinį. Duomenų rinkiniai, pavadinti `eval-data-<timestamp>` kurių eilutės atitinka jūsų `evals/dataset.jsonl` lieka projekte, todėl juos taip pat išvardykite ir ištrinkite. Duomenų rinkinių komandos pateikiamos atskirame Beta `azure.ai.dataset` plėtinyje, o [9 pamokoje](../lesson-9-agent-optimizer/README.md#clean-up) parodoma, kaip jį įdiegti, kokias komandas naudoti ir kodėl prieš ištrinant pagal prefiksą reikia patikrinti duomenų rinkinio eilutes. Tada ištrinkite aplinkas skiltyje **Nustatymai** > **Aplinkos** ir `AGENT_EVAL_ENABLED` kintamąjį, o nukopijuotas darbo eigas pašalinkite. Ištrynus programos registraciją, pašalinami ir jos federuotieji kredencialai.

## Kas patikrinta

Patikrinta 2026 m. gruodžio 10 d. naudojant azd 1.40.2, `azure.ai.agents` 1.3.1 ir `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Paleiskite tiesioginėje aplinkoje** su bandomuoju Microsoft Foundry projektu: rankiniu būdu, naudojant kūrėjo tapatybę, vykdant komandas, kurias vykdo darbo eigos:

- Pritaikius 4 pamokos `azure.yaml` į laikiną aplanką su `azd ai agent init --template`, tada `azd deploy --no-prompt`.
- Penki dūmų testo atvejai (5 iš 5 sėkmingi), tiek per vykdyklės scenarijų, esantį [2 veiksme](#step-2-replay-the-smoke-cases) , tiek kaip paprastą užklausą, esančią [`rollback.md`](rollback.md), naudojant bash ir PowerShell.
- Galinis punktas buvo prisegtas prie versijos, įdiegta nauja versija, ji iškelta į pagrindinę, per `agent_reference.version`patikrinta aptarnaujama versija, atliktas atšaukimas ir `azd ai agent delete --version`.
- Vertinimo vartai: `.agentignore` pakeitimas: pačios 4 pamokos `.agentignore`, `azd package` įdeda `azure.yaml` į kodo paketą. Kai `azure.yaml` neįtrauktas, pakeitus versijos parinkiklį ir dar kartą paleidus `azd deploy --no-prompt` nebuvo sukurta nauja versija.
- Laikino agento kiekvienai ištraukimo užklausai eiga su valymu. `create`, `run start`, `run show --wait --fail-on`, `run output export`, ir `delete`, įskaitant įrodymų filtrą, kiekvienam vertintojui taikomą ribą ir išėjimo kodus.
- Laikino agento kiekvienai ištraukimo užklausai eiga su valymu.
- `azd ai agent doctor --local-only` (7 pavyko, 0 nepavyko, 8 praleisti).

**Patikrinta neprisijungus prie interneto:** `tests/test_agent_cicd.py` išnagrinėja abi darbo eigas ir patikrina fiksuotas versijas, teises, aktyviklius, dūminius bandymus, vertinimo failus, įrodymų filtrą ir šiame README nurodytas komandas bei vėliavėles. `actionlint` 1.7.12 versija ir ShellCheck neaptiko jokių problemų nė viename šablone.

**Nepaleista:**

- GitHub priglobtos darbo eigos vykdymas, todėl nepatikrinti aplinkos patvirtinimai, prisijungimas naudojant OIDC iš vykdyklės, lygiagretumo elgsena laukiant darbo patvirtinimo ir artefaktų įkėlimas.
- `azd pipeline config` ir `az ad app federated-credential create`. Jų aprašai pateikti pagal žinyno tekstą ir azd šaltinio kodą.
- Šis `microsoft/ai-agent-evals` veiksmas.
- Minimalus „Azure“ vaidmenų rinkinys. Pakartotiniam paleidimui naudota kūrėjo tapatybė.
- Ar panaikinus agentą panaikinama ir jo „Entra“ agento tapatybė.
- Atskiri parengimo ir gamybos projektai. Pakartotiniam paleidimui abiem etapams naudotas vienas projektas.

## Šaltiniai

- [CI/CD nustatymas priglobtiems agentams naudojant „Azure Developer CLI“](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (peržiūros versija)
- [CI/CD nustatymas priglobtam agentui](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Kaip vykdyti vertinimą naudojant „GitHub Action“](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (peržiūros versija)
- [Vykdyti agentų vertinimus naudojant azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (peržiūros versija)
- [„Microsoft Foundry“ vertinimų plėtinio apžvalga](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Perkelti priglobtus agentus į gamybą naudojant „Azure Developer CLI“](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Tvarkyti priglobtus agentus](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agentų kūrimo gyvavimo ciklas „Microsoft Foundry“](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Priglobti agentai „Foundry Agent Service“](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Modelių naudojimo nutraukimo tvarkaraštis](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentifikuotis „Azure“ iš „GitHub Actions“ naudojant „OpenID Connect“](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Išnagrinėkite „Azure Developer CLI“ CI/CD konvejerių palaikymą](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 leidimo pastabos](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Apie saugos sustiprinimą naudojant „OpenID Connect“](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Diegimo aplinkų valdymas](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Saugaus naudojimo nuoroda](https://docs.github.com/en/actions/reference/security/secure-use)
- [Nuolat atnaujinkite savo veiksmus naudodami „Dependabot“](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Sąlygų naudojimas darbo vykdymui valdyti](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ir [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Tolesni veiksmai

- Stebėkite agentą po išleidimo: [12 pamoka: gamybos stebėsena](../lesson-12-production-monitoring/README.md).
- Prieš kitą leidimą patobulinkite agentą pagal jo pėdsakus: [9 pamoka: „Agent Optimizer“](../lesson-9-agent-optimizer/README.md).
- Vykdykite suplanuotas užduotis savo agentui: [10 pamoka: procedūros](../lesson-10-routines/README.md).
- Suteikite agentui atmintį ir įgūdžių: [14 pamoka: atmintis ir įgūdžiai](../lesson-14-memory-and-skills/README.md).
- Dar kartą peržiūrėkite patį diegimą: [4 pamoka](../lesson-4-agentdeployment/README.md) ir [5 pamoka](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->