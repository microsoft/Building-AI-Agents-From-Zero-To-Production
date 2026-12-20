# 13 pamoka. Agentų diegimas naudojant CI/CD

4 ir 5 pamokose Developer Onboarding agentą įdiegėte rankiniu būdu naudodami `azd deploy`. Tai tinka pirmajam leidimui. Dešimtajam tai nebetinka: niekas neprisimena, kuri versija veikia, niekas iš naujo nevykdo patikrų, o dėl netinkamo raginimo pakeitimo nukenčia naudotojai dar prieš kam nors jį perskaičius.

Šioje pamokoje tam pačiam agentui sukursite konvejerį. Įvertinamas kiekvienas traukimo užklausos pakeitimas. Kiekvienas sujungimas sukompiliuojamas, išbandomas, įdiegiamas į parengimo aplinką, patikrinamas dūminiais testais ir perkeliamas į gamybinę aplinką tik žmogui patvirtinus. Gaunate du paruoštus kopijuoti GitHub Actions darbo sekų šablonus, dūminių testų failą, kurį galite pakartotinai paleisti savo nešiojamajame kompiuteryje, nedidelį vertinimą ir grąžinimo į ankstesnę versiją instrukciją.

> **Būsena:** patikrinta 2026 m. gruodžio 10 d. Komanda `azd ai eval` komanda (plėtinys `azure.ai.evaluations` 1.0.0-beta.2) ir `microsoft/ai-agent-evals` „GitHub Action“ yra **beta versijos**, o kai kurios „Learn“ CI/CD gairių, skirtų nuomojamiems agentams, dalys pažymėtos kaip **(peržiūros versija)**. Komandos ir jų išvestis gali keistis. „Learn“ puslapiai išvardyti skiltyje [Šaltiniai](#sources).

> **Kas patikrinta:** neprisijungus vykdomi testai aplanke `tests/test_agent_cicd.py` ir `actionlint` patikrina abu darbo sekų šablonus. Darbo sekų vykdomos komandos rankiniu būdu išbandytos su laikinu Microsoft Foundry projektu naudojant azd 1.40.2 ir `azure.ai.agents` 1.3.1. **„GitHub“ priglobtoje aplinkoje darbo seka nebuvo paleista, o `azd pipeline config` nebuvo paleista.** Visas sąrašas pateiktas skiltyje [Kas patikrinta](#what-is-validated).

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, kuo agento pristatymas skiriasi nuo įprastos programos pristatymo.
- Nustatyti slaptažodžio nereikalaujantį „GitHub“ ir „Azure“ prisijungimą (OIDC), ir tiksliai žinoti, ką `azd pipeline config` sukuria.
- Nustatyti traukimo užklausų patvirtinimo sąlygą pagal vertinimo išlaikymo rodiklį naudojant `azd ai eval`.
- Įdiegti į parengimo aplinką, atlikti dūminį testą ir, gavus patvirtinimą, perkelti į gamybinę aplinką, nesiunčiant srauto į neišbandytą versiją.
- Grąžinti ankstesnę versiją, nukreipiant galinį punktą į žinomą veikiančią versiją.
- Užtikrinti, kad konvejeris būtų nebrangus, saugus traukimo užklausoms iš šakučių ir apsaugotas nuo tiekimo grandinės atakų.

## Būtinosios sąlygos

| Jums reikia | Kodėl |
| --- | --- |
| 4 pamokoje sukurtas nuomojamas agentas, įdiegtas bent kartą | Konvejeris įdiegia `lesson-4-agentdeployment/hosted-agent`. |
| [3 pamokos](../lesson-3-agent-evals/README.md) (vertinimus) | Sąlyga pakartotinai naudoja vertintojų, kurių balus skiria teisėjas, idėją. |
| „GitHub“ saugyklos, kurią galite administruoti, ir aplinkų | Aplinkose laikomi patvirtinimai ir kiekvieno etapo kintamieji. „GitHub Free“ plane aplinkos galimos tik viešose saugyklose. |
| Azure Developer CLI (`azd`) 1.40.2 arba naujesnė | Šablonuose nurodyta 1.40.2 versija. |
| „ `azure.ai.agents` plėtinys (1.3.1) | Įdiekite jį naudodami `azd extension install azure.ai.agents --version 1.3.1`. |
| „ `azure.ai.evaluations` plėtinys (**Beta versija**, 1.0.0-beta.2) | Įdiekite jį naudodami `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. „ `microsoft.foundry` plėtinio“ pakete jo nėra, todėl įdiekite atskirai. |
| Python 3.13 | 4 pamokos agento testai CI aplinkoje vykdomi naudojant 3.13 versiją. |
| „GitHub CLI“ (`gh`) | Nustato kintamuosius ir patikrina veiksmų versijų prisegimą. |
| `jq` ir `yq` (pasirinktinai) | Pakartotinai paleiskite darbo sekos veiksmus savo kompiuteryje. Šablonuose naudojamos kopijos, jau įdiegtos „GitHub“ priglobtuose vykdymo įrenginiuose. |
| Leidimas sukurti Microsoft Entra programos registraciją ir priskirti vaidmenis Foundry projektui | OIDC reikia konvejerio tapatybės. Jei negalite to padaryti, kreipkitės į administratorių. |

Šablonai modelio diegimo pavadinimą nuskaito iš `MODEL_DEPLOYMENT` kintamojo, o kurse naudojamas `gpt-5.1` pokalbiams ir vertinimo teisėjui. Modelių naudojimas nutraukiamas pagal paskelbtą tvarkaraštį, todėl prieš pasirinkdami diegimą mėnesius veiksiančiam konvejeriui patikrinkite [modelių naudojimo nutraukimo tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) .

## Kuo agento pristatymas skiriasi nuo programos pristatymo

Agentų konvejerį, kaip ir bet kurį kitą, sudaro tie patys etapai: kompiliavimas, testavimas, diegimas, išleidimas. Skiriasi tai, ką kiekvienas etapas gali garantuoti.

| Klausimas | Įprastos programos konvejeris | Agento konvejeris |
| --- | --- | --- |
| Ką reiškia sėkmingai išlaikytas testas | Ta pati įvestis, ta pati išvestis. Tikrinama, ar jos sutampa. | Tas pats raginimas kaskart pateikia skirtingai suformuluotą atsakymą. **Dūminių testų atvejais** tikrinama, ar yra apytikriai sutampančių, didžiųjų ir mažųjų raidžių neskiriančių poaibių, kurie įrodo, kad agentas veikia ir neperžengia savo paskirties ribų. O **vertinimas** įvertina kokybę: teisėjo modelis įvertina atsakymus duomenų rinkinyje, o sąlyga yra išlaikytų atvejų dalis, ne „visi žali“ rezultatai. |
| Kas pasikeičia be kodo pakeitimo | Beveik nieko: priklausomybės užfiksuotos. | Modelio diegimo (versijų naudojimas nutraukiamas, keičiasi kvotos), įrankių galiniai punktai ir vektorinės saugyklos turinys. Tas pats kodo pakeitimas kitą savaitę gali veikti kitaip, todėl taip pat vykdykite patikras pagal tvarkaraštį ([12 pamoka](../lesson-12-production-monitoring/README.md)). |
| Diegimas ir išleidimas | Diegimas yra išleidimas. | `azd deploy` sukuria naują nekintamą agento **versiją**. Agento galinis punktas aptarnauja naujausią versiją, nebent nurodote konkrečią. Išleidimas yra maršrutizavimo pakeitimas, todėl pirmiausia nurodykite gamybinę versiją. |
| Grąžinimas į ankstesnę versiją | Iš naujo įdiekite seną kompiliuotą versiją. | Nukreipkite galinį punktą į senesnę versiją. Versijos išlieka, kol jų neištrinate, o versijų numeriai niekada nenaudojami pakartotinai. |
| Tapatybės | Viena diegimo tapatybė. | Konvejerio tapatybė diegia. Kiekvieno agento tapatybė vykdymo metu iškviečia modelius ir įrankius. Kiekvienai jų suteikite tik būtinus vaidmenis. |
| Aplinkos | Dažnai viena programa su keliais lizdais. | „Learn“ rekomenduoja kiekvienai aplinkai naudoti atskirą Foundry projektą. |
| Testo vykdymo kaina | Procesoriaus minutės. | Taip pat ir modelio žetonai. Vertinant penkias eilutes šios pamokos bandyme sunaudota apie 10–12 tūkstančių teisėjo žetonų, o vertinimas užtruko maždaug minutę. |

## Kas įtraukta į šią pamoką

| Kelias | Kas tai |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Siunčiama į `main`: kompiliuojama ir testuojama, įdiegiama į parengimo aplinką, atliekamas dūminis testas, o gavus patvirtinimą perkeliama į gamybinę aplinką. |
| `workflows/evaluate-agent.yml` | Traukimo užklausų sąlyga: visiems atliekamos neprisijungus vykdomos patikros, o tos pačios saugyklos traukimo užklausoms – tiesioginis vertinimas. |
| `smoke-cases.json` | Penki pakartotinai paleidžiami dūminių testų atvejai, atitinkantys kurso dūminių testų darbo sekos formatą. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Vertinimo aprašas ir penkių eilučių duomenų rinkinys. |
| `evals/evidence.jq` | Sukuria įrodymų artefaktą iš leidžiamų duomenų sąrašo, todėl agento atsakymai nepalieka vykdymo aplinkos. |
| `rollback.md` | Grąžinimo į ankstesnę versiją instrukcija. |

Darbo sekos yra šiame aplanke, o ne `.github/workflows/`, todėl jos niekada nevykdomos kurso saugykloje. Norėdami jas naudoti, nukopijuokite į savo saugyklą ([5 veiksmas](#step-5-copy-and-adapt-the-templates)).

## Konvejeris trumpai

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Sąlyga | Kur | Konvejeris sustabdomas, kai |
| --- | --- | --- |
| Vienetiniai testai | `build-test`, `offline-checks` | Nepavyksta bet kuris agento testas arba agentas neturi testų. |
| `azd ai agent doctor --local-only` | `build-test` | Projekto aprašas arba pakavimo failai yra netinkami. Prisijungti prie „Azure“ nereikia. |
| Dūminių testų atvejai | `deploy-staging`, `promote-production` | Įdiegta versija neatsako arba peržengia savo paskirties ribas. |
| Vertinimo išlaikymo rodiklis | `live-eval` | Išlaiko mažiau nei 80 procentų eilučių. |
| Aplinkos patvirtinimas | `evaluation`, `production` | Privalomas peržiūrėtojas nepatvirtino. |
| Aptarnaujamos versijos patikra | `promote-production` | Galinis punktas neaptarnauja ką tik perkeltos versijos. |

## 1 veiksmas. Vykdykite patikras savo kompiuteryje

vykdoma tai, ką atlieka `build-test` užduotis, kad raudonas konvejerio rezultatas niekada nebūtų staigmena.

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

Tada vykdykite projekto patikrą neprisijungę. Prisijungti nereikia: vietoj Foundry projekto naudojamos rezervuotosios reikšmės.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Komanda baigiama kodu 0, kai bent viena patikra sėkminga ir nė viena nepavyksta, kodu 1, kai nepavyksta bent viena patikra, ir kodu 2, kai visos patikros praleidžiamos. `azd env new` naują aplinką nustato kaip numatytąją, todėl baigę ištrinkite aplanką `.azure/offline` ir vykdykite `azd env select <your-environment>` kad grįžtumėte prie savo aplinkos.

## 2 veiksmas. Pakartotinai vykdykite dūminių testų atvejus

`smoke-cases.json` yra tokio pat formato kaip failas, kurį naudoja kurso dūminių testų darbo seka. Kiekvienas atvejis siunčia raginimą į agento „Responses“ galinį punktą ir patikrina atsakymą:

| Tikrinti | Reikšmė |
| --- | --- |
| `status` | HTTP būsenos kodas turi sutapti. |
| `contains_any` | Turi būti bent vienas iš žodžių. |
| `contains_all` | Turi būti visi žodžiai. |
| `contains_none` | Negali būti nė vieno iš žodžių. |

Lyginant neatsižvelgiama į raidžių dydį, todėl agentas gali atsakymą suformuluoti kitaip. `save_response_id_as` ir `use_previous_response_id` sujungia du ėjimus – taip `threading-turn-2` patikrina, ar agentas prisimena, ką pasakėte.

Dūminių testų atvejų turi būti nedaug, o jų vykdymas – nebrangus. Jie įrodo, kad agentas veikia ir neperžengia savo paskirties ribų. Kokybę vertina vertinimas.

Konvejeris šiuos atvejus vykdo naudodamas `JFolberth/ai-smoketest` veiksmą. Tą patį vykdymo scenarijų, prisegtą prie to paties įrašo, galite paleisti savo nešiojamajame kompiuteryje. Pirmiausia įdiekite agentą ir nuskaitykite jo sukurtą versiją:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Komandos `show` išvestyje yra identifikatorių, todėl nuskaitykite tik reikalingus laukus: `name`, `version` ir `status`.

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

Pakeiskite `--agent-version 1` nurodyta versija `show` versija. Jei vėliavėlės nenurodysite, bus testuojama galinio punkto aptarnaujama versija. Nustatykite `FOUNDRY_PROJECT_ENDPOINT` į `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Baigę ištrinkite `smoke-tests.py` . Tai atsisiųsta kopija, o ne pamokos dalis.

## 3 veiksmas. Leiskite „GitHub“ prisijungti prie „Azure“ be slaptojo rakto

„OpenID Connect“ (OIDC) leidžia darbo sekai iškeisti trumpalaikį „GitHub“ prieigos raktą į „Azure“ prieigos raktą. Jums nereikia saugoti slaptažodžio. „Azure“ pasitiki **federacine kredencialo informacija** , kuri nurodo: iš šios saugyklos ir su šia tema gauti prieigos raktai gali veikti kaip ši programa. „ `azure/login` veiksmas atlieka šį apsikeitimą. `azd config set auth.useAzCliAuth true` tada nurodo azd pakartotinai naudoti tą „Azure CLI“ seansą.

Yra du būdai sukurti tapatybę:

| | `azd pipeline config` | Rankiniu būdu (portale arba `az`) |
| --- | --- | --- |
| Pastangos | Viena interaktyvi komanda. | Daugiau veiksmų. |
| Vaidmenys | Pagal numatytuosius nustatymus priskiriami „Contributor“ ir „User Access Administrator“ vaidmenys. `--principal-role` keičia vaidmenis. | Priskiriate tai, ką nurodo „Learn“: **„Foundry User“** ir **„Contributor“** Foundry projektui. |
| Federaciniai kredencialai | Tik šakos ir traukimo užklausos temos. | Po vieną kiekvienai naudojamai temai, įskaitant aplinkas. |
| Kintamieji | Įrašo saugyklos kintamuosius. | Juos įrašote patys. |
| Tinka | mokantis bandomojoje prenumeratoje. | Bendroms ir gamybinėms prenumeratoms. |

### Ką `azd pipeline config` atlieka

`azd pipeline config` vykdoma interaktyviai. Jos negalima paleisti naudojant `--no-prompt`, net jei azd CI aplinkoje savaime įjungia raginimų nepateikiantį režimą. Kadangi tai keičia jūsų nuomotoją, šioje pamokoje **nebuvo** vykdoma. Toliau pateiktas aprašas sudarytas pagal komandos žinyną ir azd 1.40.2 šaltinio kodą.

```bash
azd pipeline config
```

Komanda:

1. sukuria arba pakartotinai naudoja (`--principal-id`, `--principal-name`)Microsoft Entra programos registraciją ir paslaugos pagrindą.
2. Priskiria jai vaidmenis. Pagal numatytuosius nustatymus jūsų prenumeratoje priskiriami „Contributor“ ir „User Access Administrator“ vaidmenys – tai gerokai daugiau, nei reikia diegimo konvejeriui.
3. Prideda federacinius kredencialus, kurių išdavėjas yra `https://token.actions.githubusercontent.com` o auditorija – `api://AzureADTokenExchange`. Temos yra `repo:<owner>/<repo>:pull_request`, dabartinė šaka ir `main`.
4. Nustato saugyklos **kintamuosius**, , o ne slaptuosius raktus: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ir `AZURE_CLIENT_ID`. Šie ID nėra kredencialai. Slaptieji raktai gaunami tik iš `pipeline.secrets` aplanke `azure.yaml`.
5. Prideda pradinį `.github/workflows/azure-dev.yml` failą, jei saugykloje jo nėra. Jis nėra prisegtas prie konkrečios versijos ir turi aukščiausio lygio `id-token: write`, todėl naudokite šios pamokos šablonus.

Tai **nesukuria** federacinių kredencialų „GitHub“ aplinkoms. Jei naudojote senesnę azd versiją, o Bicep arba Terraform parametruose yra kabučių, pasvirųjų brūkšnių ar naujų eilučių, atnaujinę azd paleiskite jį dar kartą į 1.40.2, nes šiame leidime pakeistas šių reikšmių saugojimo būdas (žr. leidimo pastabas skiltyje [Šaltiniai](#sources)).

Nenaudokite `--auth-type client-credentials` šiam konvejeriui. Jis sukuria ilgalaikę paslaptį, kurios OIDC kaip tik padeda išvengti.

### Pridėkite aplinkų kredencialus

Užduotis, kurioje nurodyta `environment:` gauna OIDC temą `repo:<owner>/<repo>:environment:<name>`. Kiekvienai iš trijų šablonuose esančių aplinkų reikia atskiro federacinio kredencialo:

| Užduotis | Aplinka | Tema |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Išsaugokite tai kaip `credential-production.json`, tada pakartokite kitiems dviem, nurodydami atskirą jų pavadinimą ir temą. Šis veiksmas pamokoje nebuvo atliktas:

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

Tada priskirkite tapatybei vaidmenis, kuriuos „Learn“ nurodo kodo diegimui, **Foundry User** ir **Contributor**, tiksliniame „Foundry“ projekte. Priskirkite vaidmenį projektui, o ne prenumeratai. Diegiant konteinerius reikia papildomų „Azure Container Registry“ vaidmenų. Gamybai naudokite atskirą „Foundry“ projektą ir, idealiu atveju, atskirą tapatybę.

## 4 veiksmas: sukurkite aplinkas ir kintamuosius

Sukurkite aplinkas skiltyje **Parametrai** > **Aplinkos**:

| Aplinka | Naudojama | Apsauga |
| --- | --- | --- |
| `evaluation` | Tiesioginis pull request vertinimas | Privalomi tvirtintojai. Toje pačioje saugykloje esantis pull request gali pakeisti darbo eigos failą, todėl šis patvirtinimas neleidžia neperžiūrėtam kodui pasiekti „Azure“. |
| `staging` | Diegti į parengimo aplinką | Diegimo šakos: `main` tik. |
| `production` | Perkelti į gamybinę aplinką | Privalomi tvirtintojai (iki šešių), **Neleisti tvirtinti pačiam**, diegimo šakos: `main` tik. |

Užduoties `environment:` nustato, kurios aplinkos kintamuosius ir paslaptis ji skaito, o aplinkos paslaptys užduočiai pasiekiamos tik po to, kai patvirtinami jos patvirtinimai. Todėl šablonai „Foundry“ reikšmes skaito iš kiekvienos aplinkos. Vienintelė išimtis yra `AGENT_EVAL_ENABLED`: `live-eval` užduoties `if:` įvertinamas dar nežinant jos aplinkos, todėl šis jungiklis turi būti **saugyklos** kintamasis.

Pridėkite šiuos kintamuosius prie **kiekvienos** aplinkos, kiekvienai nurodydami jos reikšmes. Naudokite `gh variable set` arba parametrų puslapį:

| Pavadinimas | Reikšmė |
| --- | --- |
| `AZURE_CLIENT_ID` | Programos registracijos programos (kliento) ID. |
| `AZURE_TENANT_ID` | Jūsų „Entra“ nuomotojo ID. |
| `AZURE_SUBSCRIPTION_ID` | Prenumerata, kurioje yra „Foundry“ projektas. |
| `AZURE_LOCATION` | Projekto regionas, pavyzdžiui, `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Projekto „Azure“ ištekliaus ID, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | modelio diegimo pavadinimas šiame projekte, pavyzdžiui, `gpt-5.1`. |
| `VECTOR_STORE_ID` | vektorių saugykla, kurios ieško 4 pamokos agentas. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Tada įjunkite tiesioginį vertinimą. Pagal numatytuosius nustatymus jis išjungtas, kol nenustatysite šio saugyklos kintamojo:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Paslaptys ar kintamieji?

| Reikšmė | Saugoti kaip | Kodėl |
| --- | --- | --- |
| Kliento, nuomotojo ir prenumeratos ID | Kintamasis (arba aplinkos paslaptis, jei taip pageidauja jūsų organizacija) | Jie nurodo tapatybę. Tai nėra kredencialai: federacinio kredencialo tema nusprendžia, kas gali prisijungti. Šablonai skaito `secrets.X || vars.X`, todėl tinka abu variantai. |
| „Foundry“ galinis punktas, projekto ID, modelio pavadinimas | Kintamasis | Konfigūracija. |
| Slaptažodžiai, raktai, klientų paslaptys | Niekur. | OIDC leidžia jų atsisakyti. Jei pridedate tokią paslaptį, saugokite ją kaip aplinkos paslaptį ir niekada jos neišveskite. |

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

Prieš išsiųsdami pakeitimus, pakeiskite šias reikšmes:

| Kur | Ką |
| --- | --- |
| `env:` kiekvieno failo viršuje | `AGENT_DIR`, `SERVICE` (paslaugos pavadinimą faile `azure.yaml`), `SMOKE_CASES`, taip pat fiksuotas versijas. |
| `paths:` filtrai | Filtrai negali skaityti `env`, todėl pakeiskite ir tiesiogiai nurodytus kelius. |
| `PASS_RATE`, `MAX_ROWS` | vertinimo slenkstį ir duomenų rinkinio dydžio ribą faile `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ir savo duomenų rinkinį. |

Kiekvienas šablonuose naudojamas veiksmas fiksuotas pagal visą commit SHA, o versija nurodyta pabaigos komentare. Patys patikrinkite kiekvieną fiksuotą versiją. Komanda išveda commit, į kurį nurodo žyma:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Komandai `actions/checkout` ties `v7.0.1` išvedama `3d3c42e5aac5ba805825da76410c181273ba90b1`, šablonuose naudojama reikšmė.

## Kaip veikia diegimo darbo eiga

`deploy-hosted-agent.yml` paleidžiama išsiuntus pakeitimus į `main` kurie pakeičia agentą, dūmų testų atvejus arba darbo eigą, taip pat ją paleidus pagal poreikį. Aukščiausio lygio `permissions` yra tuščios. Kiekviena užduotis prašo tik to, ko jai reikia, o tik dvi diegimo užduotys gauna `id-token: write`.

### Kūrimas ir testavimas

`build-test` neturi prieigos prie „Azure“. Ji įdiegia agento priklausomybes, paleidžia vienetų testus (ir nepavyksta, jei testų nėra, nes konvejeris be testų nieko netikrina), patikrina `smoke-cases.json` naudodama `jq`, tada paleidžia `azd ai agent doctor --local-only` su vietaženklio reikšmėmis.

### Diegti į parengimo aplinką

`deploy-staging` vykdoma `staging` aplinkoje, po vieną diegimą vienu metu (`cancel-in-progress: false`, todėl naujesnis paleidimas laukia, užuot nutraukęs diegimą per vidurį). Ji prisijungia naudodama OIDC, tada:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` vykdoma naujame vykdymo aplinkos egzemplioriuje, todėl darbo eiga nustato visas agento reikšmes, kurių reikia `azure.yaml` : nuomotoją, projekto galinį punktą ir ID, modelio diegimą bei vektorių saugyklą. Darbo eiga įrašo `show` išvestį į failą aplanke `$RUNNER_TEMP` ir išveda tik versiją bei būseną. Būsena turi būti `active`. Tada dūmų testų atvejai vykdomi būtent su ta versija.

Prieš diegdama darbo eiga patikrina, ar `azure.yaml` yra įtrauktas į agento `.agentignore`. azd supakuoja `azure.yaml` kartu su kodu, nebent jį išskiriate, o gamybinė užduotis redaguoja `azure.yaml` vykdymo aplinkos darbo srityje. Jei jo neišskirsite, maršrutizavimo pakeitimas pakeis paketą ir sukurs naują versiją.

### Perkelti į gamybinę aplinką

`promote-production` laukia tvirtintojo. Tvirtintojas gali patvirtinti praėjus kelioms valandoms po pakeitimų išsiuntimo, todėl užduotis pradedama apsaugine patikra: jei `main` turi naujesnį commit nei tas, iš kurio šiame paleidime sukurtas paketas, užduotis sustabdoma. Vietoj jos patvirtinkite naujesnį paleidimą. Tada:

1. **Raskite šiuo metu gamyboje teikiamą versiją.** Naujas vykdymo aplinkos egzempliorius neturi agento azd būsenos, todėl užduotis per „Foundry REST API“ teiraujasi, kurią versiją teikia galinis punktas. 404 reiškia, kad tai pirmasis leidimas.
2. **Fiksuokite gamybos aplinką ties šia versija.** Galinis punktas naudoja naujausią versiją, nebent versijos parinkiklis nurodo kitaip, o `azd deploy` pritaiko parinkiklį faile `azure.yaml`. Todėl užduotis įrašo 100 procentų srauto taisyklę dabartinei versijai faile `azure.yaml`, tada paleidžia `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ir patikrina rezultatą naudodama `azd ai agent endpoint show "$SERVICE" -o json`. Nauja versija nesukuriama.
3. **Įdiekite kandidatinę versiją.** `azd deploy --no-prompt` sukuria naują versiją. Gamybinė aplinka vis dar teikia fiksuotą versiją.
4. **Išbandykite kandidatinę versiją** naudodami sesiją, kurios versija fiksuota. Tokia sesija lieka kandidatinėje versijoje, kol vykdomas jos skaičiavimas. Pasibaigus neveikimo laikui (pagal numatytuosius nustatymus 15 minučių) ji tęsiama naudojant galinio punkto versiją.
5. **Perkelkite į gamybinę aplinką.** Įrašykite kandidatinės versijos 100 procentų srauto taisyklę ir dar kartą paleiskite `endpoint update` .
6. **Patikrinkite.** Nauja užklausa be sesijos turi būti apdorota perkeltos į gamybinę aplinką versijos. Atsakyme jos versija nurodoma lauke `agent_reference.version`.
7. **Dar kartą atlikite dūmų testą taip, kaip jį mato klientai**, be versijos.
8. **Atšaukite pakeitimus, jei nepavyko.** Jei po perkėlimo į gamybinę aplinką nepavyksta atlikti kurio nors veiksmo, užduotis vėl fiksuoja ankstesnę versiją. Kandidatinė versija niekada neištrinama. Žr. [rollback.md](rollback.md).

Svarbios trys detalės, ir atliekant šios pamokos pakartojimą buvo pastebėtos visos trys:

- Parinkiklis yra tiesioginė reikšmė. azd neišplečia `${VAR}` faile `agentEndpoint`, todėl užduotis redaguoja failą vykdymo aplinkos darbo srityje. Pakeitimas niekada neįrašomas į commit.
- Parinkiklis priima vieną taisyklę, kuriai skiriama 100 procentų srauto. Dviejų taisyklių padalijimas buvo atmestas pateikus HTTP 400, todėl šablonai visą srautą nukreipia į vieną versiją.
- Pirmojo leidimo neįmanoma apsaugoti šia patikra. Nėra versijos, kurią būtų galima fiksuoti, o numatytasis parinkiklis naudoja naujausią versiją. Patvirtinimas ir parengimo aplinkos dūmų testas vis tiek suteikia apsaugą.

## 6 veiksmas: nustatykite pull request vertinimo patikrą

`evaluate-agent.yml` turi dvi užduotis.

**`offline-checks`** vykdoma kiekvienam pull request, įskaitant iš išorinių šakučių. Ji paleidžia agento testus, patikrina dūmų testų atvejus, įsitikina, kad vertinimo apibrėžtyje yra vienas agento tikslas ir bent vienas vertintojas, ir nepavyksta, jei duomenų rinkinys tuščias, jame yra eilutė be `query`arba daugiau nei `MAX_ROWS` eilučių. Ji nenaudoja žetonų.

**`live-eval`** vykdoma tik tada, kai tenkinamos visos šios sąlygos: saugyklos kintamasis `AGENT_EVAL_ENABLED` yra `true`, pull request pateiktas iš tos pačios saugyklos, tai nėra juodraštis, o autorius nėra „Dependabot“. Išorinių šakučių ir „Dependabot“ pull request negauna paslapčių ir OIDC prieigos rakto, todėl ši užduotis jiems niekada nevykdoma. Užduotis:

1. Įdiegia pull request kodą kaip **laikiną agentą** pavadinimu `<agent>-pr<number>-<run id>`, paslaugai suteikdama naują pavadinimą vykdymo aplinkos kopijoje `azure.yaml`. Kiekvienas pull request išbando savo kodą ir niekada neliečia tikrojo agento.
2. Atlieka laikino agento dūmų testus. Penkios nebrangios užklausos patvirtina, kad diegimas veikia, prieš vertinimui išleidžiant vertinimo žetonus.
3. Užregistruoja vertinimą su unikaliu šio paleidimo pavadinimu, jį pradeda ir laukia:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Sukuria **įrodymų** artefaktą naudodama `evals/evidence.jq`, įrašo suvestinės lentelę į užduoties išvestį ir pažymi patikrą kaip nepavykusią, jei vertinimo patikra nepavyko.
5. Visada, net ir įvykus klaidai ar atšaukus vykdymą, ištrina vertinimą ir laikiną agentą:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Kaip apskaičiuojamas išlaikytų atvejų rodiklis

`--fail-on "pass-rate=0.8"` padalija išlaikytų eilučių skaičių iš bendro eilučių skaičiaus. Nepavykusios, klaidingos ir praleistos eilutės mažina paleidimo rezultatą, todėl viena sugadinta eilutė kainuoja tiek pat, kiek vienas neteisingas atsakymas.

Apibrėžtyje faile `evals/azure.eval.yaml` naudojamas integruotasis `builtin.relevance` vertintojas, kuris kiekvieną atsakymą įvertina nuo 1 iki 5. Eilutė laikoma išlaikyta, kai jos įvertis pasiekia vertintojo slenkstį, kuris yra 3, nebent nustatote `initializationParameters.threshold`. Pakartojimas patvirtino, kad paisoma atskiro vertintojo slenksčio. Vertinimo modelis parenkamas iš `MODEL_DEPLOYMENT`, todėl paleidimui nereikia jokio kito diegimo.

Atliekant pakartojimą laiko užėmė dvi detalės:

- **Susiekite atsakymą su `{{sample.output_text}}`.** Numatytasis susiejimas siunčia `sample.output_items`, todėl eilučių, kuriose agentas iškvietė priglobtą MCP įrankį, apdorojimas baigiasi klaida. Klaidingos eilutės mažina išlaikytų atvejų rodiklį.
- **Pirmajam paleidimui naudokite vertinimo pavadinimą, o ne jo ID.** `azd ai eval run start` reikia `--eval <name>` ir `--path`. Naujo vykdymo aplinkos egzemplioriaus `create` visada sukuria naują vertinimo grupę, todėl kiekvienam paleidimui suteikiamas atskiras pavadinimas, o grupė ištrinama.

### Išėjimo kodai

„Learn“ nurodo, kad komanda grąžina 1 ir esant kokybės pažeidimui, ir įvykus veikimo klaidai. Atliekant pakartojimą, azd 1.40.2 su `azure.ai.evaluations` 1.0.0-beta.2 grąžino **2** esant kokybės pažeidimui ir **1** įvykus veikimo klaidai. Darbo eiga bet kurį nenulinį išėjimo kodą laiko klaida, todėl nepriklauso nuo šio skirtumo. Tą patį turėtų daryti ir jūsų scenarijai.

### Kas pateikiama įrodymuose

Neapdorotame eksporte yra visi agento atsakymai, ataskaitos nuoroda ir naudotojo vardas, todėl darbo eiga jo niekada neįkelia. `evals/evidence.jq` kopijuoja tik leidžiamų reikšmių sąrašą: vartų nustatymus, vykdymo būseną ir skaičius, žetonų naudojimą, o kiekvienai eilutei – užklausą, agento versiją, vertintoją, balą, slenkstį, žymą ir iki 300 simbolių sutrumpintą teisėjo paaiškinimą. Paaiškinime gali būti cituojami keli atsakymo žodžiai, todėl laikykite šį artefaktą jautriu. Jis saugomas 14 dienų. Neapdoroti failai ištrinami valymo veiksme.

### Paleiskite vartus patys

Prieš pasitikėdami CI, paleiskite vartus savo įdiegtame agente. `evals/azure.eval.yaml` taikinius `dev-onboarding`.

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

Paimkite `<run-id>` iš `run start` išvesties. Perduokite vartų išėjimo kodą į `--arg gate_exit`. `export.json` saugomi visi atsakymai ir ataskaitos nuoroda, todėl failas neįtraukiamas į git. Baigę jį ištrinkite. „PowerShell“ aplinkoje pakeiskite `"$FOUNDRY_PROJECT_ENDPOINT"` į `$env:FOUNDRY_PROJECT_ENDPOINT` ir naudokite `cd lesson-13-agent-cicd\evals`.

### Alternatyvos (Beta)

Learn taip pat aprašo `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), kuri priima agentų ID kaip `name:version`. Ji yra **Beta**, tai kintanti žyma, o šioje pamokoje ji nebuvo paleista. Jei ją pasirinksite, kaip ir kiekvieną kitą čia naudojamą veiksmą, pririškite prie peržiūrėtos revizijos.

### Pastaba apie Evals API

„OpenAI Python SDK“ pateikia pranešimą, kad „OpenAI“ platformos Evals API nebenaudojama ir bus išjungta 2026 m. lapkričio 30 d. Šios pamokos vertinimai 2026 m. gruodžio 10 d. vis dar buvo sėkmingi, o tą dieną patikrintuose Learn puslapiuose apie `azd ai eval` ir GitHub Action šis nebenaudojimas neminimas. Šioje pamokoje naudojama `azd ai eval`, t. y. Learn dokumentuojamas dujotiekių būdas. Prieš pradėdami juo remtis, dar kartą perskaitykite Learn puslapius skiltyje [Šaltiniai](#sources) ir stebėkite, ar neatsirado pakeitimų.

## Šakų apsauga

Apsaugokite `main` skiltyje **Settings** > **Branches** (arba taisyklių rinkinyje):

- Reikalaukite, kad prieš sujungiant būtų pateikta ištraukimo užklausa ir ją patvirtintų kodo savininkai. Pridėkite `CODEOWNERS` įrašą, skirtą `.github/workflows/` , kad darbo eigos pakeitimus peržiūrėtų už dujotiekį atsakingi žmonės.
- Reikalaukite būsenos patikrų **Neprisijungus atliekamos patikros** ir **Įvertinti ištraukimo užklausos agentą**.
- Reikalaukite, kad prieš sujungiant šakos būtų atnaujintos.
- Blokuokite priverstinį išsiuntimą ir ištrynimą.

Privalomas darbas, kuris yra **praleistas** pateikia būseną `Success` ir netrukdo sujungti. Taip šakų ištraukimo užklausos, juodraštinės ištraukimo užklausos ir nenustatytas `AGENT_EVAL_ENABLED` praslysta pro tiesioginio veikimo vartus. Jei prisidedama iš šakos, peržiūrėkite pakeitimą, tada nusiųskite šaką į savo saugyklą, kad ištraukimo užklausa būtų iš tos pačios saugyklos ir vartai būtų paleisti. Trūkstamą `AGENT_EVAL_ENABLED` laikykite išjungtais vartais, o ne sėkmingu patikrinimu.

## Išlaidų kontrolė

| Priemonė | Kaip ją naudoja šablonai |
| --- | --- |
| Kelio filtrai | Abi darbo eigos vykdomos tik tada, kai pakeičiamas agentas, vertinimas, dūmų testų atvejai arba darbo eigos failas. |
| Lygiagretumo valdymas | Vertinimo eiga atšaukia senesnį tos pačios ištraukimo užklausos vykdymą. Diegimo užduotys eilėje laukia, todėl diegimas niekada nenutraukiamas pusiaukelėje. |
| Praleidimo taisyklės | Juodraštinės ištraukimo užklausos, iš šakų pateiktos užklausos ir „Dependabot“ užklausos niekada nepaleidžia tiesioginio darbo. |
| Jungiklis | Tiesioginis darbas lieka išjungtas, kol `AGENT_EVAL_ENABLED` yra `true`. |
| Eilučių riba | `MAX_ROWS` (25) sustabdo neprisijungus vykdomą užduotį dar neišleidus žetonų. |
| Maži duomenų rinkiniai | Penkių eilučių vertinimas sunaudojo apie 10–12 tūkst. teisėjo žetonų ir truko 50–75 sekundes. |

Teisėjo iškvietimai įskaičiuojami į diegimo žetonų per minutę kvotą, todėl du vienu metu vykdomi ištraukimo užklausų vertinimai mažame diegime gali gauti HTTP 429. Jei taip nutinka, CI naudokite atskirą diegimą. Jei vykdyklė nustoja veikti prieš valymo veiksmą, laikinas agentas ir vertinimas lieka. Retkarčiais pašalinkite likučius: agentai pavadinami `<agent>-pr<number>-<run id>`, vertinimai – `pr<number>-<run id>-<attempt>`. Ištrynus vertinimą, jo naudotas duomenų rinkinys neištrinamas: pakartojus šios pamokos komandas, projekte vis dar buvo duomenų rinkinių, pavadintų `eval-data-<timestamp>` ir atitinkančių `evals/dataset.jsonl` , todėl pašalinkite ir juos (žr. [Valymas](#clean-up)). Nenumatykite ištraukimo užklausų vartų pakartotinio paleidimo pagal tvarkaraštį. Nuolatinis gamybinės aplinkos vertinimas aprašytas [12 pamokoje](../lesson-12-production-monitoring/README.md).

## Atšaukimas

`rollback.md` yra veiksmų vadovas. Trumpai tariant, atšaukimas yra maršruto pakeitimas, o ne pakartotinis diegimas. Nustatykite galinį tašką į paskutinę gerą versiją naudodami `azd ai agent endpoint update`, tada patikrinkite, kuri versija atsako. Neskubėkite ištrinti netinkamos versijos. Learn aiškiai nurodo, kad ištrynimas nėra atšaukimas.

## Sustiprinkite dujotiekį

| Praktika | Kodėl |
| --- | --- |
| Prisekite kiekvieną veiksmą prie visos revizijos SHA, o versiją nurodykite gale esančiame komentare | Žymos kinta. Pažeista žyma jūsų dujotiekyje veikia su jūsų teisėmis. |
| Leiskite „Dependabot“ atnaujinti prisegtas versijas | Žr. toliau pateiktą fragmentą. Jis kartu atnaujina SHA ir komentarą. |
| Įjunkite saugyklos strategiją, reikalaujančią veiksmams naudoti viso ilgio revizijų SHA | Tada platforma atmeta neprisekamą veiksmą, užuot pasikliovusi peržiūra. |
| `permissions: {}` viršuje, tada kiekvienai užduočiai atskirai | Užduotis negauna nieko, ko neprašė. `id-token: write` rodomas tik Azure autentifikuojamose užduotyse. |
| `persist-credentials: false` atliekant išsiregistravimą | Užduoties prieigos raktas nelieka išsiregistruotoje saugykloje. |
| Niekada nenaudokite `pull_request_target` su ištraukimo užklausos kodu | Jis vykdomas su paslaptimis. Šiuose šablonuose naudojama `pull_request`. |
| Niekada nedėkite `${{ github.event.* }}` teksto į `run:` | Nepatikimi pavadinimai ir šakų vardai tampa „shell“ kodu. Perduokite juos per `env:`. |
| Nespausdinkite `azd env get-values` ar neapdorotos `azd ai agent show` išvesties | Juose yra ID ir galiniai taškai. Spausdinkite tik du reikalingus laukus. |
| Nelaikykite ID žingsnio `env:` blokuose, kurių negalite paslėpti | „GitHub“ žingsnio `env:` reikšmes spausdina žurnalo pradžioje, todėl šablonai vykdymo ID perduoda per failus, esančius `$RUNNER_TEMP`. |
| Peržiūrėkite pakeitimus, atliekamus `.github/workflows/` naudodami kodo savininkus | Toje pačioje saugykloje esanti ištraukimo užklausa gali pakeisti darbo eigą, kuriai suteikta prieiga prie Azure. Aplinkos `evaluation` patvirtinimas yra antroji kontrolės priemonė. |

„Dependabot“ nuskaito tik darbo eigas, esančias `.github/workflows/`, todėl pirmiausia nukopijuokite šablonus. Išsaugokite tai kaip `.github/dependabot.yml`:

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
| `azure/login` nepavyksta ir pateikiama klaida `AADSTS70021`, nerastas atitinkantis federuotosios tapatybės įrašas | Užduoties OIDC objektas neturi federuotosios kredencialų įrašo. Užduotims, kuriose naudojama `environment:` , naudojamas aplinkos objektas, o `azd pipeline config` tokių įrašų nesukuria. | Pridėkite kredencialą, skirtą `repo:<owner>/<repo>:environment:<name>` ([3 veiksmui](#add-the-environment-credentials)). |
| `azure/login` nepavyksta gauti ID žetono | Užduočiai trūksta `id-token: write`. | Suteikite leidimą tik tai užduočiai. |
| `azd deploy` arba `azd ai agent delete` nepavyksta dėl autorizavimo klaidos (paprastai HTTP 403) | Tapatybei projekte nesuteiktas „Foundry User“ arba „Contributor“ vaidmuo. | Priskirkite abu vaidmenis projekto aprėpties lygiu. |
| `azd ai agent show` nepavyksta naujoje azd aplinkoje | `show` nuskaito reikšmes, kurias `azd deploy` įrašo į azd aplinką, o nauja vykdyklė jų dar neturi. | Paleiskite `show` po `azd deploy` toje pačioje užduotyje. `azd ai agent endpoint show` veikia naujoje aplinkoje. |
| `azd ai agent doctor` (be `--local-only`) nepavyksta, kai **priglobti agentai yra aktyvūs** | Agentas dar neįdiegtas šiame projekte. | Paleiskite `azd deploy`. Prieš diegiant dujotiekyje naudojamas tik `--local-only` . |
| „Sustabdyti, jei atsirado naujesnė revizija“ | Patvirtinote arba iš naujo paleidote senesnį vykdymą. | Patvirtinkite naujausią vykdymą. Atšaukimas atliekamas iš naujo pririšant versiją, o ne pakartotinai paleidžiant ([rollback.md](rollback.md)). |
| Dūmų testo atvejis nepavyksta ties `contains_any` | Arba įvyko tikra regresija, arba pasikeitė formuluotė. | Perskaitykite atsakymą užduoties žurnale, paleiskite tą patį atvejį iš savo kompiuterio ([2 veiksmą](#step-2-replay-the-smoke-cases)), tada pataisykite instrukcijas arba išplėskite atpažįstamų žodžių sąrašą. |
| Vertinime yra `errored` eilučių | Numatytasis atsakymų susiejimas pateikia klaidą įrankio iškvietimo eilutėse. | Susiekite `response` su `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` nepavyksta | Pirmą kartą vykdant reikia vertinimo pavadinimo ir `--path`. | Perduokite pavadinimą, kaip tai daro darbo eiga. |
| Vartų veiksmas baigiasi kodu 2 | Kokybės reikalavimai neįvykdyti (žr. [Išėjimo kodai](#exit-codes)). | Perskaitykite užduoties suvestinės lentelę, tada pataisykite agentą arba slenkstį. |
| `azd ai eval` įspėja, kad nepavyko perskaityti plėtinio būsenos | `delete` buvo paleista ne azd projekte. Įspėjimo galima nepaisyti. | Nepaisykite jo. Patikrinkite, ar vertinimas ištrintas. |
| Vertinimas gauna HTTP 429 | Išeikvota teisėjo diegimo kvota. | Palaukite ir paleiskite iš naujo, padidinkite kvotą arba CI naudokite atskirą diegimą. |
| „Nėra testų/test_*.py“ klaida | Agentas neturi vienetinių testų. | Pridėkite testų. Be testų dujotiekis nieko netikrina. |
| Likę agentai, pavadinti `<agent>-pr<number>-<run id>` | Valymo veiksmas nebuvo vykdomas. | Ištrinkite juos „Foundry“ portale. |

## Valymas

Jei praktikos tikslais sukūrėte tikrą dujotiekį, pašalinkite sukurtus išteklius:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Pirmoji komanda ištrina agentą, kurį `dev-onboarding` paslauga `azure.yaml` aprašo, su visomis jo versijomis. Vykdykite ją agento aplanke: azd ieško paslaugos pavadinimo `azure.yaml`, todėl atmetamas agento pavadinimas, kuris skiriasi nuo paslaugos pavadinimo. Norėdami ištrinti vieną versiją, pridėkite `--version <number>` . `azd ai eval delete` pašalina vertinimą ir jo vykdymus, bet ne naudotą duomenų rinkinį. Duomenų rinkiniai, pavadinti `eval-data-<timestamp>` ir kurių eilutės atitinka jūsų `evals/dataset.jsonl` , lieka projekte, todėl išvardykite ir ištrinkite juos. Duomenų rinkinių komandos pateikiamos atskirame „Beta“ `azure.ai.dataset` plėtinyje, o [9 pamokoje](../lesson-9-agent-optimizer/README.md#clean-up) parodoma, kaip jį įdiegti, kokias komandas naudoti ir kodėl prieš trinant pagal prefiksą reikia patikrinti duomenų rinkinio eilutes. Tada ištrinkite aplinkas skiltyje **Settings** > **Environments** ir `AGENT_EVAL_ENABLED` kintamąjį, tada pašalinkite nukopijuotas darbo eigas. Panaikinus programos registraciją, pašalinami ir jos federuotosios kredencialai.

## Kas patikrinta

Patikrinta 2026 m. gruodžio 10 d. naudojant azd 1.40.2, `azure.ai.agents` 1.3.1 ir `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Tiesioginis veikimas** laikinuose „Microsoft Foundry“ projektuose: rankiniu būdu paleidžiant komandas, kurias vykdo darbo eigos, naudojant kūrėjo tapatybę:

- Pritaikyta 4 pamokos `azure.yaml` laikinajame aplanke su `azd ai agent init --template`, tada `azd deploy --no-prompt`.
- Penki dūmų testo atvejai (5 iš 5 sėkmingi), naudojant ir vykdyklės scenarijų, pateiktą [2 veiksme](#step-2-replay-the-smoke-cases) , ir įprastą užklausą, esančią [`rollback.md`](rollback.md), „bash“ ir „PowerShell“ aplinkose.
- Galinis taškas pririštas prie versijos, įdiegta nauja versija, ji paaukštinta, pateikiama versija patikrinta per `agent_reference.version`, atliktas atšaukimas ir `azd ai agent delete --version`.
- Įvertinimo `.agentignore` pakeitimas: 4 pamokos nuosavas `.agentignore`, `azd package` įtraukia `azure.yaml` į kodo paketą. Kai `azure.yaml` neįtrauktas, pakeitus versijos parinkiklį ir vėl paleidus `azd deploy --no-prompt` , nauja versija nebuvo sukurta.
- Vertinimo vartai: `create`, `run start`, `run show --wait --fail-on`, `run output export`, ir `delete`, įskaitant įrodymų filtrą, kiekvieno vertintojo slenkstį ir išėjimo kodus.
- Laikino agento kūrimo kiekvienai ištraukimo užklausai eiga su valymu.
- `azd ai agent doctor --local-only` (7 sėkmingi, 0 nesėkmingų, 8 praleisti).

**Patikrinta neprisijungus:** `tests/test_agent_cicd.py` išanalizuoja abi darbo eigas ir patikrina prisegtas versijas, teises, aktyviklius, greituosius bandymus, vertinimo failus, įrodymų filtrą ir šiame README pateiktas komandas bei vėliavėles. `actionlint` 1.7.12 versija su ShellCheck nepranešė apie problemas nė viename šablone.

**Nevykdyta:**

- GitHub priglobtos darbo eigos vykdymas, todėl nepatikrinti aplinkos patvirtinimai, OIDC prisijungimas iš vykdyklės, lygiagretumo elgsena, kol užduotis laukia patvirtinimo, ir artefaktų įkėlimas.
- `azd pipeline config` ir `az ad app federated-credential create`. Jų aprašai paimti iš pagalbos teksto ir azd šaltinio.
- Šis `microsoft/ai-agent-evals` veiksmas.
- Minimalus „Azure“ vaidmenų rinkinys. Pakartotiniam paleidimui naudota kūrėjo tapatybė.
- Ar ištrynus agentą pašalinama ir jo „Entra“ agento tapatybė.
- Atskiros parengimo ir gamybinės aplinkos. Pakartotiniam paleidimui abiem etapams naudotas tas pats projektas.

## Šaltiniai

- [CI nustatymas/CD priglobtiems agentams naudojant Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (peržiūros versija)
- [CI nustatymas/CD priglobtam agentui](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Kaip vykdyti vertinimą GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (peržiūros versija)
- [Vykdykite agentų vertinimus naudodami azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (peržiūros versija)
- [Microsoft Foundry vertinimų plėtinio apžvalga](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Perkelkite priglobtus agentus į gamybinę aplinką naudodami Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Priglobtų agentų valdymas](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agentų kūrimo ciklas Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Priglobti agentai Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Modelių naudojimo nutraukimo tvarkaraštis](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autentifikuokitės Azure iš GitHub Actions naudodami OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Susipažinkite su Azure Developer CLI palaikymu CI/ir CD konvejeriams](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 leidimo pastabos](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Apie saugos sustiprinimą naudojant OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Diegimo aplinkų valdymas](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Saugaus naudojimo nuoroda](https://docs.github.com/en/actions/reference/security/secure-use)
- [Kaip nuolat atnaujinti veiksmus naudojant Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Sąlygų naudojimas užduočių vykdymui valdyti](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ir [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Tolesni veiksmai

- Stebėkite agentą po išleidimo: [12 pamoka: gamybinės aplinkos stebėjimas](../lesson-12-production-monitoring/README.md).
- Prieš kitą išleidimą tobulinkite agentą pagal jo pėdsakus: [9 pamoka: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Vykdykite suplanuotas užduotis su savo agentu: [10 pamoka: procedūros](../lesson-10-routines/README.md).
- Suteikite agentui atmintį ir įgūdžių: [14 pamoka: atmintis ir įgūdžiai](../lesson-14-memory-and-skills/README.md).
- Peržiūrėkite patį diegimą: [4 pamoka](../lesson-4-agentdeployment/README.md) ir [5 pamoka](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->