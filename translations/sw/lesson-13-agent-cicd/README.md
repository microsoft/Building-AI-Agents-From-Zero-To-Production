# Somo la 13: Sambaza mawakala kwa CI/CD

Katika Masomo ya 4 na 5 ulisambaza wakala wa Developer Onboarding kwa mikono ukitumia `azd deploy`. Hilo linafaa kwa toleo la kwanza. Halifai kwa toleo la kumi: hakuna anayekumbuka ni toleo gani linalotumika, hakuna anayeendesha ukaguzi tena, na mabadiliko mabaya ya kidokezo huwafikia watumiaji kabla mtu yeyote hajayasoma.

Katika somo hili unaweka bomba la uwasilishaji kuzunguka wakala huyo huyo. Kila ombi la kuvuta hukaguliwa. Kila muunganisho hujengwa, hujaribiwa, husambazwa kwenye mazingira ya majaribio, hukaguliwa kwa majaribio ya haraka, na hupelekwa kwenye uzalishaji tu baada ya mtu kuidhinisha. Unapata mitiririko miwili ya GitHub Actions iliyo tayari kunakiliwa, faili ya majaribio ya haraka unayoweza kuendesha tena kwenye kompyuta yako, tathmini ndogo, na mwongozo wa kurejesha toleo la awali.

> **Hali:** imekaguliwa tarehe 10 Desemba 2026. Kiendelezi cha `azd ai eval` amri (cha `azure.ai.evaluations` 1.0.0-beta.2) na `microsoft/ai-agent-evals` GitHub Action viko katika **Beta**, na sehemu za mwongozo wa Learn kuhusu CI/CD kwa mawakala wanaopangishwa zimewekewa alama ya **(hakiki)**. Amri na matokeo yanaweza kubadilika. Kurasa za Learn zimeorodheshwa katika [Vyanzo](#sources).

> **Kilichothibitishwa:** majaribio ya nje ya mtandao katika `tests/test_agent_cicd.py` na `actionlint` hukagua violezo vyote viwili vya mtiririko wa kazi. Amri ambazo mitiririko ya kazi huendesha zilijaribiwa tena kwa mikono dhidi ya mradi wa Microsoft Foundry wa muda kwa kutumia azd 1.40.2 na `azure.ai.agents` 1.3.1. **Hakuna uendeshaji wa mtiririko wa kazi uliotekelezwa kwenye GitHub-hosted, na `azd pipeline config` haikuendeshwa.** Orodha kamili imo katika [Kilichothibitishwa](#what-is-validated).

## Malengo ya kujifunza

Baada ya somo hili utaweza:

- Kueleza tofauti kati ya kusambaza wakala na kusambaza programu ya kawaida.
- Kuweka uthibitishaji usiohitaji nenosiri kati ya GitHub na Azure (OIDC), na kujua hasa kile ambacho `azd pipeline config` huunda.
- Kuzuia maombi ya kuvuta yasipite hadi kiwango cha ufaulu wa tathmini kifikiwe kwa kutumia `azd ai eval`.
- Kusambaza kwenye mazingira ya majaribio, kufanya majaribio ya haraka, na kupeleka kwenye uzalishaji baada ya idhini, bila kuelekeza trafiki kwenye toleo ambalo halijajaribiwa.
- Kurejesha toleo la awali kwa kuelekeza endpoint kwenye toleo linalojulikana kuwa zuri.
- Kuweka gharama ya bomba la uwasilishaji chini, kulinda maombi ya kuvuta kutoka fork, na kulifanya liwe imara dhidi ya mashambulizi ya mnyororo wa ugavi.

## Mahitaji ya awali

| Unahitaji | Sababu |
| --- | --- |
| Wakala wa Lesson 4 uliopangishwa, uliosambazwa angalau mara moja | Bomba la uwasilishaji husambaza `lesson-4-agentdeployment/hosted-agent`. |
| [Lesson 3](../lesson-3-agent-evals/README.md) (tathmini) | Kizuizi kinatumia tena wazo la tathmini zinazopata alama kutoka kwa jaji. |
| Hazina ya GitHub unayoweza kusimamia, yenye mazingira | Mazingira huhifadhi idhini na vigeu vya kila hatua. Kwenye mpango wa GitHub Free, mazingira yanapatikana kwa hazina za umma pekee. |
| Azure Developer CLI (`azd`) 1.40.2 au toleo jipya zaidi | Violezo vimefungia toleo la 1.40.2. |
| Kiendelezi cha `azure.ai.agents` amri (1.3.1) | kisakinishe kwa kutumia `azd extension install azure.ai.agents --version 1.3.1`. |
| Kiendelezi cha `azure.ai.evaluations` amri (**Beta**, 1.0.0-beta.2) | kisakinishe kwa kutumia `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Kifurushi cha kiendelezi cha `microsoft.foundry` amri hakikijumuishi, kwa hiyo kisakinishe waziwazi. |
| Python 3.13 | Majaribio ya wakala wa Lesson 4 huendeshwa kwenye 3.13 katika CI. |
| GitHub CLI (`gh`) | Huweka vigeu na kuthibitisha pini za action. |
| `jq` na `yq` (si lazima) | Endesha tena hatua za mtiririko wa kazi kwenye kompyuta yako. Violezo hutumia nakala ambazo tayari zipo kwenye GitHub-hosted runners. |
| Ruhusa ya kuunda usajili wa programu ya Microsoft Entra na kugawa majukumu kwenye mradi wa Foundry | OIDC inahitaji utambulisho wa bomba la uwasilishaji. Muulize msimamizi ikiwa huwezi kufanya hivyo. |

Violezo husoma jina la uwekaji wa modeli kutoka kwenye kigeu cha `MODEL_DEPLOYMENT` , na kozi hutumia `gpt-5.1` kwa gumzo na kwa jaji wa tathmini. Modeli huondolewa kwa ratiba iliyochapishwa, kwa hiyo angalia [ratiba ya kuondolewa kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) kabla ya kuchagua uwekaji wa bomba la uwasilishaji litakaloendeshwa kwa miezi kadhaa.

## Tofauti kati ya uwasilishaji wa wakala na uwasilishaji wa programu

Bomba la uwasilishaji la wakala lina hatua zilezile kama jingine lolote: jenga, jaribu, sambaza, achia. Kinachobadilika ni kile ambacho kila hatua inaweza kuhakikisha.

| Jambo linalozingatiwa | Bomba la uwasilishaji la programu ya kawaida | Bomba la uwasilishaji la wakala |
| --- | --- | --- |
| Maana ya jaribio kufaulu | Ingizo lilelile, matokeo yaleyale. Unathibitisha usawa. | Kidokezo kilekile hupata maneno tofauti kila mara. **Majaribio ya haraka** hutumia vishazi visivyobana masharti, visivyojali ukubwa wa herufi, kuthibitisha kuwa wakala anafanya kazi na yuko ndani ya wigo. Tathmini ya **ubora** hupima ubora: modeli ya jaji hukadiria majibu kwenye seti ya data, na kizuizi hutegemea kiwango cha ufaulu, si “vyote vimefaulu”. |
| Kinachobadilika bila commit | Karibu hakuna: vitegemezi vimefungwa. | Matoleo ya uwekaji wa modeli (huondolewa, mgao wa kiasi hubadilika), endpoint za zana na maudhui ya hifadhi ya vekta. Commit ileile inaweza kufanya kazi tofauti wiki ijayo, kwa hiyo pia endesha ukaguzi kwa ratiba ([Lesson 12](../lesson-12-production-monitoring/README.md)). |
| Kusambaza dhidi ya kuachia | Usambazaji ndio uachiaji. | `azd deploy` huunda toleo jipya lisilobadilika la wakala **toleo**. Endpoint ya wakala hutoa toleo jipya zaidi isipokuwa ulifunge kwenye toleo maalum. Kuachia ni mabadiliko ya uelekezaji, kwa hiyo kwanza funga uzalishaji kwenye toleo maalum. |
| Kurejesha toleo la awali | Sambaza tena muundo wa zamani. | Elekeza endpoint kwenye toleo la zamani. Matoleo hubaki hadi uyafute, na nambari za matoleo hazitumiki tena. |
| Vitambulisho | Utambulisho mmoja wa usambazaji. | Utambulisho wa bomba la uwasilishaji husambaza. Utambulisho wa kila wakala wenyewe hupiga modeli na zana wakati wa utekelezaji. Mpe kila mmoja majukumu anayohitaji tu. |
| Mazingira | Mara nyingi programu moja yenye nafasi kadhaa. | Learn inapendekeza mradi mmoja wa Foundry kwa kila mazingira. |
| Gharama ya uendeshaji wa jaribio | Dakika za CPU. | Pia tokeni za modeli. Tathmini ya mistari mitano ilitumia takriban tokeni elfu 10 hadi 12 za jaji na ilichukua takriban dakika moja ilipoendeshwa tena kwa somo hili. |

## Yaliyomo katika somo hili

| Njia | Ni nini |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push hadi `main`: jenga na jaribu, sambaza kwenye mazingira ya majaribio, fanya jaribio la haraka, kisha peleka kwenye uzalishaji baada ya idhini. |
| `workflows/evaluate-agent.yml` | Kizuizi cha ombi la kuvuta: ukaguzi wa nje ya mtandao kwa kila mtu, tathmini ya moja kwa moja kwa maombi ya kuvuta kutoka hazina hiyo hiyo. |
| `smoke-cases.json` | Majaribio matano ya haraka yanayoweza kuendeshwa tena, katika muundo unaotumiwa na mtiririko wa kazi wa majaribio ya haraka wa kozi. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Ufafanuzi wa tathmini na seti yake ya data yenye mistari mitano. |
| `evals/evidence.jq` | Huunda kifaa cha ushahidi kutoka kwenye orodha iliyoruhusiwa, ili majibu ya wakala yasitoke nje ya uendeshaji. |
| `rollback.md` | Mwongozo wa kurejesha toleo la awali. |

Mitiririko ya kazi imo kwenye folda hii, si katika `.github/workflows/`, kwa hiyo haiendeshwi kamwe katika hazina ya kozi. Inakili kwenye hazina yako ili kuitumia ([hatua ya 5](#step-5-copy-and-adapt-the-templates)).

## Muhtasari wa bomba la uwasilishaji

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Kizuizi | Mahali | Husimamisha bomba la uwasilishaji wakati |
| --- | --- | --- |
| Majaribio ya unit | `build-test`, `offline-checks` | Jaribio lolote la wakala linapofeli, au wakala hana majaribio. |
| `azd ai agent doctor --local-only` | `build-test` | Ufafanuzi wa mradi au faili za kifurushi zimeharibika. Hakuna kuingia kwenye Azure. |
| Majaribio ya haraka | `deploy-staging`, `promote-production` | Toleo lililosambazwa lisipojibu, au likitoka nje ya jukumu lake. |
| Kiwango cha ufaulu wa tathmini | `live-eval` | Chini ya asilimia 80 ya mistari inapofaulu. |
| Idhini ya mazingira | `evaluation`, `production` | Mkaguzi anayehitajika asipoidhinisha. |
| Ukaguzi wa toleo linalotolewa | `promote-production` | Endpoint isipotoa toleo ambalo umeliweka hivi punde. |

## Hatua ya 1: Endesha ukaguzi kwenye kompyuta yako

Endesha yale ambayo kazi ya `build-test` huendesha, ili bomba la uwasilishaji likishindwa lisiwe jambo la kushtukiza.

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

Kisha endesha ukaguzi wa mradi wa nje ya mtandao. Hauhitaji kuingia: thamani za kishikilia nafasi hutumika badala ya mradi wa Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Amri hutoka kwa 0 ikiwa angalau ukaguzi mmoja umefaulu na hakuna uliofeli, 1 ikiwa ukaguzi wowote umefeli, na 2 ikiwa ukaguzi wote umerukwa. `azd env new` huweka mazingira mapya kuwa chaguo-msingi, kwa hiyo ukimaliza, futa folda ya `.azure/offline` na uendeshe `azd env select <your-environment>` ili kurudi kwenye mazingira yako mwenyewe.

## Hatua ya 2: Endesha tena majaribio ya haraka

`smoke-cases.json` ina muundo sawa na faili inayotumiwa na mtiririko wa kazi wa majaribio ya haraka wa kozi. Kila jaribio hutuma kidokezo kwenye endpoint ya Responses ya wakala na hukagua jibu:

| Uthibitishaji | Maana |
| --- | --- |
| `status` | Msimbo wa hali ya HTTP lazima ulingane. |
| `contains_any` | Angalau mojawapo ya maneno lazima lionekane. |
| `contains_all` | Kila neno lazima lionekane. |
| `contains_none` | Hakuna hata mojawapo ya maneno yanayopaswa kuonekana. |

Ulinganishaji haujali ukubwa wa herufi, kwa hiyo unavumilia wakala kuandika upya jibu kwa maneno tofauti. `save_response_id_as` na `use_previous_response_id` huunganisha zamu mbili, kama vile `threading-turn-2` hukagua kuwa wakala anakumbuka ulichosema.

Weka majaribio ya haraka machache na ya gharama ndogo. Yanathibitisha kuwa wakala anafanya kazi na yuko ndani ya wigo. Tathmini hukadiria ubora.

Bomba la uwasilishaji huendesha majaribio haya kwa kutumia action ya `JFolberth/ai-smoketest` . Unaweza kuendesha hati ileile ya runner, iliyofungwa kwenye commit ileile, kutoka kwenye kompyuta yako. Kwanza sambaza wakala na usome toleo alilounda:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Matokeo ya `show` yanajumuisha vitambulisho, kwa hiyo soma sehemu unazohitaji tu: `name`, `version` na `status`.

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

Badilisha `--agent-version 1` kwa toleo lililoripotiwa na `show` . Acha alama hiyo ikiwa hutaki kujaribu toleo ambalo endpoint inatoa. Weka `FOUNDRY_PROJECT_ENDPOINT` kuwa `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Futa `smoke-tests.py` ukimaliza. Hii ni nakala iliyopakuliwa, si sehemu ya somo.

## Hatua ya 3: Ruhusu GitHub iingie kwenye Azure bila siri

OpenID Connect (OIDC) huruhusu mtiririko wa kazi kubadilisha tokeni ya GitHub ya muda mfupi kuwa tokeni ya Azure. Huhifadhi nenosiri lolote. Azure huamini **kitambulisho kilichounganishwa** kinachosema: tokeni kutoka kwenye hazina hii, zenye mada hii, zinaweza kutenda kama programu hii. Action ya `azure/login` hufanya ubadilishanaji huo. `azd config set auth.useAzCliAuth true` kisha hufanya azd itumie tena kipindi hicho cha Azure CLI.

Una njia mbili za kuunda utambulisho:

| | `azd pipeline config` | Kwa mikono (portal au `az`) |
| --- | --- | --- |
| Jitihada | Amri moja shirikishi. | Hatua zaidi. |
| Majukumu | Hutoa Contributor na User Access Administrator kwa chaguo-msingi. `--principal-role` hubadilisha majukumu. | Unatoa yale yaliyoorodheshwa na Learn: **Foundry User** na **Contributor** kwenye mradi wa Foundry. |
| Vitambulisho vilivyounganishwa | Mada za branch na ombi la kuvuta pekee. | Kimoja kwa kila mada unayotumia, pamoja na mazingira. |
| Vigeu | Huandika vigeu vya hazina. | Unaviandika mwenyewe. |
| Inafaa kwa | Kujifunza kwenye usajili wa sandbox. | Usajili wa pamoja na wa uzalishaji. |

### Amri ya `azd pipeline config` hufanya

`azd pipeline config` mambo kwa njia shirikishi. Haiwezi kuendeshwa kwa kutumia `--no-prompt`, hata wakati azd yenyewe inawasha hali ya kutohitaji majibu kwenye CI. Kwa kuwa hubadilisha mpangaji wako, somo hili **haliku** iendesha. Maelezo yaliyo hapa chini yametokana na usaidizi wa amri na msimbo chanzo wa azd 1.40.2.

```bash
azd pipeline config
```

Amri hii:

1. Huunda, au kutumia tena (`--principal-id`, `--principal-name`), usajili wa programu ya Microsoft Entra na principal ya huduma.
2. Hukabidhi majukumu kwake. Chaguo-msingi ni Contributor na User Access Administrator kwenye usajili wako, ambayo ni mengi zaidi ya mahitaji ya bomba la uwasilishaji.
3. Huongeza vitambulisho vilivyounganishwa vyenye mtoaji `https://token.actions.githubusercontent.com` na hadhira `api://AzureADTokenExchange`. Mada ni `repo:<owner>/<repo>:pull_request`, branch yako ya sasa, na `main`.
4. Huweka vigeu vya hazina **si siri:**, na `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` na `AZURE_CLIENT_ID`. Vitambulisho hivi si taarifa za uthibitishaji. Siri hutoka tu kwenye `pipeline.secrets` katika `azure.yaml`.
5. Huongeza kiolezo cha mwanzo cha `.github/workflows/azure-dev.yml` ikiwa hazina yako haina kiolezo. Hakijawekwa pini na kina `id-token: write`ya kiwango cha juu, kwa hiyo tumia violezo vya somo hili badala yake.

Inashindwa **kutengeneza** vitambulisho vya shirikisho kwa mazingira ya GitHub. Ikiwa ulitumia azd ya zamani na vigezo vyako vya Bicep au Terraform vina alama za kunukuu, mikwaju ya nyuma au mistari mipya, iendeshe tena baada ya kusasisha hadi azd 1.40.2, kwa sababu toleo hili lilibadilisha jinsi thamani hizo zinavyohifadhiwa (tazama madokezo ya toleo katika [Vyanzo](#sources)).

Usitumie `--auth-type client-credentials` kwa bomba hili. Hutengeneza siri ya muda mrefu, jambo ambalo OIDC huepuka kabisa.

### Ongeza vitambulisho vya mazingira

Kazi inayotangaza `environment:` hupata mada ya OIDC `repo:<owner>/<repo>:environment:<name>`. Kila moja ya mazingira matatu katika violezo inahitaji kitambulisho chake cha shirikisho:

| Kazi | Mazingira | Mada |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Hifadhi hii kama `credential-production.json`, kisha rudia kwa mazingira mengine mawili ukitumia jina na mada yake. Hatua hii haikuendeshwa kwa somo hili:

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

Kisha ipe utambulisho majukumu ambayo Learn inaorodhesha kwa uwekaji wa msimbo, **Foundry User** na **Contributor**, kwenye mradi lengwa wa Foundry. Weka jukumu kwenye mradi, si kwenye usajili. Uwekaji wa kontena unahitaji majukumu ya ziada ya Azure Container Registry. Tumia mradi tofauti wa Foundry, na ikiwezekana utambulisho tofauti, kwa uzalishaji.

## Hatua ya 4: Unda mazingira na vigezo

Unda mazingira katika **Mipangilio** > **Mazingira**:

| Mazingira | Hutumika na | Ulinzi |
| --- | --- | --- |
| `evaluation` | Tathmini ya moja kwa moja ya ombi la kuvuta | Wakaguzi wanaohitajika. Ombi la kuvuta kutoka hazina hiyo hiyo linaweza kuhariri faili ya mtiririko wa kazi, kwa hivyo idhini hii ndiyo udhibiti unaozuia msimbo ambao haujakaguliwa kufikia Azure. |
| `staging` | Weka kwenye jukwaa la majaribio | Matawi ya uwekaji: `main` pekee. |
| `production` | Pandisha hadi uzalishaji | Wakaguzi wanaohitajika (hadi sita), **Zuia kujikagua mwenyewe**, Matawi ya uwekaji: `main` pekee. |

Ya kazi `environment:` huamua ni vigezo na siri za mazingira gani inasoma, na siri za mazingira hufikia kazi tu baada ya idhini zake kupita. Ndiyo maana violezo husoma thamani za Foundry kutoka kwa kila mazingira. Isipokuwa pekee ni `AGENT_EVAL_ENABLED`: ya `live-eval` kazi `if:` hutathminiwa kabla mazingira yake hayajajulikana, kwa hivyo swichi hiyo lazima iwe **hazina** kigezo.

Ongeza vigezo hivi kwenye **kila** mazingira, ukitumia thamani zake za mazingira hayo. Tumia `gh variable set` au ukurasa wa mipangilio:

| Jina | Thamani |
| --- | --- |
| `AZURE_CLIENT_ID` | Kitambulisho cha programu cha usajili wa programu (mteja) . |
| `AZURE_TENANT_ID` | Kitambulisho cha mpangaji wako wa Entra. |
| `AZURE_SUBSCRIPTION_ID` | Usajili unaohifadhi mradi wa Foundry. |
| `AZURE_LOCATION` | Eneo la mradi, kwa mfano `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Kitambulisho cha rasilimali ya Azure cha mradi, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Jina la uwekaji wa modeli katika mradi huo, kwa mfano `gpt-5.1`. |
| `VECTOR_STORE_ID` | Hifadhi ya vekta ambayo wakala wa Somo la 4 hutafuta. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Kisha washa tathmini ya moja kwa moja. Imezimwa hadi uweke kigezo hiki cha hazina:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Siri au vigezo?

| Thamani | Ihifadhi kama | Kwa nini |
| --- | --- | --- |
| Vitambulisho vya mteja, mpangaji na usajili | Kigezo (au siri ya mazingira ikiwa shirika lako linapendelea) | Vinabainisha utambulisho. Si vitambulisho vya kuingia: mada ya kitambulisho cha shirikisho ndiyo huamua anayeweza kuingia. Violezo husoma `secrets.X || vars.X`, kwa hivyo vyote vinafaa. |
| Mwisho wa Foundry, kitambulisho cha mradi, jina la modeli | Kigezo | Usanidi. |
| Manenosiri, funguo, siri za mteja | Hakuna mahali. | OIDC huziondoa. Ukiongeza mojawapo, ihifadhi kama siri ya mazingira na usiichapishe kamwe. |

## Hatua ya 5: Nakili na urekebishe violezo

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

Badilisha hivi kabla ya kusukuma:

| Mahali | Nini |
| --- | --- |
| `env:` juu ya kila faili | `AGENT_DIR`, `SERVICE` (jina la huduma katika `azure.yaml`), `SMOKE_CASES`, na matoleo yaliyofungwa. |
| `paths:` vichujio | Vichujio haviwezi kusoma `env`, kwa hivyo badilisha pia njia halisi. |
| `PASS_RATE`, `MAX_ROWS` | Kizingiti cha lango na kikomo cha ukubwa wa seti ya data katika `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` na seti yako ya data. |

Kila kitendo katika violezo kimefungwa kwenye SHA kamili ya commit, huku toleo likitajwa kwenye maoni ya mwisho. Kagua kila pin mwenyewe. Amri huchapisha commit ambayo tag inaelekeza:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Kwa `actions/checkout` katika `v7.0.1` huchapisha `3d3c42e5aac5ba805825da76410c181273ba90b1`, thamani iliyo kwenye violezo.

## Jinsi mtiririko wa kazi wa uwekaji unavyofanya kazi

`deploy-hosted-agent.yml` huendeshwa msimbo unaposukumwa kwenye `main` ambayo hubadilisha wakala, kesi za majaribio ya haraka au mtiririko wa kazi, na pia inapohitajika. Ya kiwango cha juu `permissions` ni tupu. Kila kazi huomba tu ruhusa inayohitaji, na kazi mbili tu za uwekaji hupata `id-token: write`.

### Jenga na ujaribu

`build-test` haina ufikiaji wa Azure. Husakinisha vitegemezi vya wakala, huendesha majaribio yake ya vitengo (na hushindwa ikiwa hakuna majaribio, kwa sababu bomba lisilo na majaribio halizuii chochote), huthibitisha `smoke-cases.json` kwa `jq`, kisha huendesha `azd ai agent doctor --local-only` kwa kutumia thamani za nafasi.

### Weka kwenye jukwaa la majaribio

`deploy-staging` huendeshwa katika mazingira ya `staging` , moja kwa wakati (`cancel-in-progress: false`, kwa hivyo uendeshaji mpya husubiri badala ya kukatiza uwekaji katikati). Huingia kwa kutumia OIDC, kisha:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` huendeshwa kwenye kitekelezaji kipya, kwa hivyo mtiririko wa kazi huweka kila thamani ambayo wakala `azure.yaml` anahitaji: mpangaji, mwisho na kitambulisho cha mradi, uwekaji wa modeli na hifadhi ya vekta. Mtiririko wa kazi huandika matokeo ya `show` kwenye faili chini ya `$RUNNER_TEMP` na huchapisha toleo na hali pekee. Hali lazima iwe `active`. Kisha kesi za majaribio ya haraka huendeshwa dhidi ya toleo hilo hilo haswa.

Kabla ya uwekaji, mtiririko wa kazi huhakikisha kuwa `azure.yaml` imeorodheshwa katika `.agentignore`ya wakala. Vifurushi vya azd `azure.yaml` msimbo isipokuwa ukiiondoa, na kazi ya uzalishaji huhariri `azure.yaml` katika eneo la kazi la kitekelezaji. Bila kuiondoa, mabadiliko ya uelekezaji yangebadilisha kifurushi na kuunda toleo jipya.

### Pandisha hadi uzalishaji

`promote-production` husubiri mkaguzi. Mkaguzi anaweza kuidhinisha saa kadhaa baada ya kusukuma, kwa hivyo kazi huanza kwa ukaguzi wa tahadhari: ikiwa `main` ina commit mpya zaidi kuliko ile iliyojengwa na uendeshaji huu, husimama. Idhinisha uendeshaji mpya zaidi badala yake. Kisha:

1. **Tafuta toleo linalohudumia uzalishaji sasa.** Kitekelezaji kipya hakina hali ya azd ya wakala, kwa hivyo kazi huuliza API ya Foundry REST ni toleo gani linalohudumiwa na mwisho. 404 humaanisha huu ni toleo la kwanza.
2. **Funga uzalishaji kwenye toleo hilo.** Mwisho hufuata toleo jipya zaidi isipokuwa kichagua toleo kibainishe vinginevyo, na `azd deploy` hutumia kichagua toleo katika `azure.yaml`. Kwa hivyo kazi huandika kanuni ya asilimia 100 ya toleo la sasa kwenye `azure.yaml`, kisha huendesha `azd ai agent endpoint update "$SERVICE" --force --no-prompt` na hukagua matokeo kwa kutumia `azd ai agent endpoint show "$SERVICE" -o json`. Hakuna toleo jipya linaloundwa.
3. **Weka toleo lengwa.** `azd deploy --no-prompt` huunda toleo jipya. Uzalishaji bado huhudumia toleo lililofungwa.
4. **Jaribu toleo lengwa kwa majaribio ya haraka** kupitia kipindi kilichofungwa kwenye toleo. Kipindi kilichofungwa hubaki kwenye toleo lengwa wakati kompyuta yake inaendesha. Baada ya muda wa kutotumika (dakika 15 kwa chaguo-msingi) huendelea kwenye toleo la mwisho.
5. **Pandisha.** Andika kanuni ya asilimia 100 ya toleo lengwa na uendeshe `endpoint update` tena.
6. **Thibitisha.** Ombi jipya bila kipindi lazima lijibiwe na toleo lililopandishwa. Jibu huliripoti katika `agent_reference.version`.
7. **Fanya majaribio ya haraka tena jinsi wateja wanavyoliona**, bila toleo.
8. **Rejesha mabadiliko ikishindwa.** Hatua yoyote ikishindwa baada ya kupandisha, kazi hufunga tena toleo la awali. Haifuti kamwe toleo lengwa. Tazama [rollback.md](rollback.md).

Mambo matatu ni muhimu, na uchezaji upya wa somo hili ulithibitisha kila moja:

- Kichagua toleo ni maandishi halisi. azd haipanui `${VAR}` ndani ya `agentEndpoint`, kwa hivyo kazi huhariri faili katika eneo la kazi la kitekelezaji. Hariri hiyo haiwasilishwi kamwe kwenye commit.
- Kichagua toleo hukubali kanuni moja ya asilimia 100. Mgawanyo wa kanuni mbili ulikataliwa kwa HTTP 400, kwa hivyo violezo huelekeza trafiki yote kwenye toleo moja.
- Toleo la kwanza haliwezi kufungiwa kwa lango. Hakuna toleo la kufunga, na kichagua chaguo-msingi huhudumia toleo jipya zaidi. Idhini na jaribio la haraka la jukwaa la majaribio bado hulilinda.

## Hatua ya 6: Weka lango la maombi ya kuvuta kwenye tathmini

`evaluate-agent.yml` ina kazi mbili.

**`offline-checks`** huendeshwa kwa kila ombi la kuvuta, pamoja na yale kutoka kwenye forks. Huendesha majaribio ya wakala, huthibitisha kesi za majaribio ya haraka, hukagua kuwa ufafanuzi wa tathmini una lengo moja la wakala na angalau mtathmini mmoja, na hushindwa ikiwa seti ya data ni tupu, ina safu isiyo na `query`, au ina zaidi ya `MAX_ROWS` safu. Haitumii tokeni.

**`live-eval`** huendeshwa tu ikiwa masharti haya yote yametimizwa: kigezo cha hazina `AGENT_EVAL_ENABLED` ni `true`, ombi la kuvuta limetoka kwenye hazina hiyo hiyo, si rasimu, na mwandishi si Dependabot. Maombi ya kuvuta kutoka fork na Dependabot hayapati siri wala tokeni ya OIDC, kwa hivyo hayafiki hapo kamwe. Kazi hii:

1. Huweka msimbo wa ombi la kuvuta kama **wakala wa muda** unaoitwa `<agent>-pr<number>-<run id>`, kwa kuipa huduma jina jipya katika nakala ya `azure.yaml`ya kitekelezaji. Kila ombi la kuvuta hujaribu msimbo wake lenyewe na haligusi kamwe wakala halisi.
2. Hujaribu wakala wa muda kwa majaribio ya haraka. Maombi matano ya gharama nafuu huthibitisha kuwa uwekaji unafanya kazi kabla tathmini haijatumia tokeni za mwamuzi.
3. Husajili tathmini kwa jina la kipekee kwa uendeshaji huo, huianzisha na kusubiri:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Huunda **ushahidi** kifaa cha `evals/evidence.jq`, huandika jedwali la muhtasari kwenye kazi, na hufanya ukaguzi ushindwe ikiwa lango limeshindwa.
5. Kila mara, hata ikishindwa au kughairiwa, hufuta tathmini na wakala wa muda:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Jinsi kiwango cha kufaulu kinavyofanya kazi

`--fail-on "pass-rate=0.8"` hugawa safu zilizofaulu kwa jumla ya safu. Safu zilizoshindwa, zilizo na hitilafu na zilizoachwa kurukwa zote huhesabiwa dhidi ya uendeshaji, kwa hivyo safu moja iliyovunjika hugharimu sawa na jibu moja lisilo sahihi.

Ufafanuzi katika `evals/azure.eval.yaml` hutumia mtathmini wa ndani `builtin.relevance` , ambaye hupima kila jibu kuanzia 1 hadi 5. Safu hufaulu pale alama yake inapofikia kizingiti cha mtathmini, ambacho ni 3 isipokuwa uweke `initializationParameters.threshold`. Uchezaji upya ulithibitisha kuwa kizingiti cha mtathmini binafsi kinazingatiwa. Modeli ya mwamuzi hutoka kwenye `MODEL_DEPLOYMENT`, kwa hivyo uendeshaji hauhitaji uwekaji mwingine.

Mambo mawili yalichukua muda katika uchezaji upya:

- **Ramani jibu kwenye `{{sample.output_text}}`.** Ramani chaguo-msingi hutuma `sample.output_items`, jambo linalosababisha hitilafu kwenye safu ambapo wakala uliita zana ya MCP iliyopangishwa. Safu zenye hitilafu huhesabiwa dhidi ya kiwango cha kufaulu.
- **Tumia jina la tathmini, si kitambulisho chake, kwa uendeshaji wa kwanza.** `azd ai eval run start` inahitajika `--eval <name>` na `--path`. `create` ya kitekelezaji kipya huunda kikundi kipya cha tathmini kila mara, ndiyo maana kila uendeshaji hupata jina lake na kukifuta.

### Misimbo ya kutoka

Learn inasema amri hutoka na 1 kwa ukiukaji wa ubora na hitilafu ya kiutendaji. Katika uchezaji upya, azd 1.40.2 pamoja na `azure.ai.evaluations` 1.0.0-beta.2 ilitoka na **2** kwa ukiukaji wa ubora na **1** kwa hitilafu ya kiutendaji. Mtiririko wa kazi huchukulia msimbo wowote usio sifuri wa kutoka kama kushindwa, kwa hivyo hautegemei tofauti hiyo. Hati zako binafsi zinapaswa kufanya vivyo hivyo.

### Yaliyomo kwenye ushahidi

Hamishio ghafi lina majibu kamili ya wakala, kiungo cha ripoti na jina la mtumiaji, kwa hivyo mtiririko wa kazi haupaki kamwe. `evals/evidence.jq` hunakili orodha iliyoruhusiwa pekee: mipangilio ya lango, hali na idadi za uendeshaji, matumizi ya tokeni, na kwa kila safu hoja, toleo la wakala, kitathmini, alama, kizingiti, lebo na sababu ya mwamuzi iliyokatwa hadi herufi 300. Sababu inaweza kunukuu maneno machache kutoka kwenye jibu, kwa hivyo chukulia kisanii hicho kuwa nyeti. Huhifadhiwa kwa siku 14. Faili ghafi hufutwa katika hatua ya usafishaji.

### Endesha lango mwenyewe

Kabla ya kuamini CI, endesha lango dhidi ya wakala wako uliowekwa. `evals/azure.eval.yaml` malengo `dev-onboarding`.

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

Chukua `<run-id>` kutoka kwenye matokeo ya `run start` Wasilisha msimbo wa kutoka wa lango kwa `--arg gate_exit`. `export.json` ina majibu kamili na kiungo cha ripoti, kwa hivyo imepuuzwa na git. Ifute ukimaliza. Kwenye PowerShell, badilisha `"$FOUNDRY_PROJECT_ENDPOINT"` kwa `$env:FOUNDRY_PROJECT_ENDPOINT` na utumie `cd lesson-13-agent-cicd\evals`.

### Njia nyingine (Beta)

Learn pia inaeleza `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), inayopokea vitambulisho vya wakala kama `name:version`. Ni **Beta**, ni lebo inayobadilika, na somo hili halikuendesha. Ukiichagua, ibandike kwenye commit iliyokaguliwa kama kila action nyingine hapa.

### Dokezo kuhusu Evals API

OpenAI Python SDK huonyesha notisi kwamba Evals API ya jukwaa la OpenAI imeacha kutumika, na tarehe ya kuzimwa ni 30 Novemba 2026. Uendeshaji wa tathmini wa somo hili bado ulifaulu tarehe 10 Desemba 2026, na kurasa za Learn za `azd ai eval` na GitHub Action, zilizokaguliwa siku hiyo, hazitaji kuacha kutumika. Somo hili linatumia `azd ai eval`, njia ambayo Learn huandika kwa ajili ya pipeline. Soma tena kurasa za Learn katika [Vyanzo](#sources) kabla ya kuitumia, na fuatilia mabadiliko.

## Ulinzi wa tawi

Linda `main` katika **Mipangilio** > **Matawi** (au seti ya sheria):

- Lazimisha ombi la kuvuta kabla ya kuunganisha, na uhitaji idhini kutoka kwa Wamiliki wa Msimbo. Ongeza ingizo la `CODEOWNERS` kwa `.github/workflows/` ili mabadiliko ya mtiririko wa kazi yahitaji ukaguzi kutoka kwa watu wanaomiliki pipeline.
- Lazimisha ukaguzi wa hali **Ukaguzi wa nje ya mtandao** na **Tathmini wakala wa ombi la kuvuta**.
- Lazimisha matawi kusasishwa kabla ya kuunganisha.
- Zuia kusukuma kwa nguvu na kufuta.

Kazi inayohitajika ambayo **imerukwa** huonyesha `Success` na haizuii kuunganisha. Hivi ndivyo maombi ya kuvuta kutoka kwenye fork, maombi ya kuvuta ya rasimu na `AGENT_EVAL_ENABLED` isiyowekwa hupita kwenye lango la moja kwa moja. Kwa michango kutoka kwenye fork, kagua mabadiliko, kisha sukuma tawi kwenye hazina yako ili ombi la kuvuta litoke kwenye hazina hiyo hiyo na liendeshe lango. Chukulia kukosekana kwa `AGENT_EVAL_ENABLED` kama lango lililozimwa, si lililofaulu.

## Udhibiti wa gharama

| Mbinu | Jinsi violezo vinavyoitumia |
| --- | --- |
| Vichujio vya njia | Mitiririko yote miwili ya kazi huendeshwa tu wakala, tathmini, visa vya ukaguzi wa haraka au faili la mtiririko wa kazi vinapobadilika. |
| Uendeshaji sambamba | Tathmini hughairi uendeshaji wa zamani wa ombi lilelile la kuvuta. Kazi za uwekaji kwenye mazingira ya uzalishaji huwekwa kwenye foleni badala yake, ili uwekaji usikatizwe katikati. |
| Sheria za kuruka | Maombi ya kuvuta ya rasimu, maombi ya kuvuta kutoka kwenye fork na maombi ya kuvuta ya Dependabot hayaanzishi kamwe kazi ya moja kwa moja. |
| Swichi | Kazi ya moja kwa moja hubaki imezimwa hadi `AGENT_EVAL_ENABLED` iwe `true`. |
| Kikomo cha safu | `MAX_ROWS` (25) hufeli kazi ya nje ya mtandao kabla tokeni zozote hazijatumika. |
| Seti ndogo za data | Tathmini ya safu tano ilitumia takriban tokeni 10 hadi 12 elfu za mwamuzi na kuchukua sekunde 50 hadi 75. |

Simu za mwamuzi huhesabiwa kwenye kiwango cha tokeni kwa dakika cha uwekaji, kwa hivyo maombi mawili ya kuvuta yakitathminiwa kwa wakati mmoja yanaweza kupata HTTP 429 kwenye uwekaji mdogo. Tumia uwekaji tofauti kwa CI hilo likitokea. Ikiwa runner itazimika kabla ya hatua ya usafishaji, wakala na tathmini za muda hubaki. Fagia vilivyosalia mara kwa mara: mawakala huitwa `<agent>-pr<number>-<run id>`, tathmini `pr<number>-<run id>-<attempt>`. Kufuta tathmini hakufuti seti ya data iliyosomwa: baada ya amri za somo hili kutekelezwa tena, seti za data zilizoitwa `eval-data-<timestamp>` ambazo safu zake zililingana na `evals/dataset.jsonl` bado zilikuwa kwenye mradi, kwa hivyo zifagie pia (tazama [Safisha](#clean-up)). Usiendeshe tena lango za ombi la kuvuta kwa ratiba. Tathmini endelevu ya uzalishaji ni [Somo la 12](../lesson-12-production-monitoring/README.md).

## Rejesha toleo la awali

`rollback.md` ndiyo mwongozo wa uendeshaji. Kwa kifupi: kurejesha toleo la awali ni mabadiliko ya uelekezaji, si uwekaji upya. Bandika endpoint kwenye toleo la mwisho lililokuwa zuri kwa kutumia `azd ai agent endpoint update`, kisha thibitisha ni toleo gani linalojibu. Usifute toleo baya kwa haraka. Learn inasema wazi kwamba kufuta si kurejesha toleo la awali.

## Imarisha pipeline

| Mazoezi | Sababu |
| --- | --- |
| Bandika kila action kwenye SHA kamili ya commit, huku ukiweka toleo kwenye maoni ya mwisho | Lebo hubadilika. Lebo iliyoingiliwa hutekelezwa kwenye pipeline yako ikiwa na ruhusa zako. |
| Ruhusu Dependabot isasishe vibandiko | Tazama kijisehemu hapa chini. Husasisha SHA na maoni pamoja. |
| Washa sera ya hazina inayohitaji SHA za commit zenye urefu kamili kwa actions | Kisha jukwaa hukataa action isiyobandikwa badala ya kutegemea ukaguzi. |
| `permissions: {}` juu, kisha kwa kila kazi | Kazi haipati chochote ambacho haijaomba. `id-token: write` huonekana tu kwenye kazi zinazoingia kwenye Azure. |
| `persist-credentials: false` kwenye checkout | Tokeni ya kazi haiachwi kwenye hazina iliyokaguliwa. |
| Usitumie kamwe `pull_request_target` na msimbo kutoka kwenye ombi la kuvuta | Hutekelezwa ikiwa na siri. Violezo hivi vinatumia `pull_request`. |
| Usiweke kamwe `${{ github.event.* }}` maandishi ndani ya `run:` | Majina ya mada na matawi yasiyoaminika huwa msimbo wa shell. Yapitishie kupitia `env:`. |
| Usichapishe `azd env get-values` au matokeo ghafi ya `azd ai agent show` matokeo | Yana vitambulisho na endpoint. Chapisha sehemu mbili unazohitaji. |
| Weka vitambulisho nje ya vizuizi vya `env:` hatua ambavyo huwezi kuficha | GitHub huchapisha thamani za `env:` hatua juu ya kumbukumbu yake, kwa hivyo violezo hupitisha vitambulisho vya uendeshaji kupitia faili katika `$RUNNER_TEMP`. |
| Kagua mabadiliko ya `.github/workflows/` kupitia Wamiliki wa Msimbo | Ombi la kuvuta kutoka kwenye hazina hiyo hiyo linaweza kuhariri mtiririko wa kazi unaopata ruhusa za Azure. Idhini ya mazingira ya `evaluation` ndiyo udhibiti wa pili. |

Dependabot husoma mitiririko ya kazi iliyo chini ya `.github/workflows/`pekee, kwa hivyo nakili violezo kwanza. Hifadhi hii kama `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Utatuzi wa matatizo

| Dalili | Sababu | Suluhisho |
| --- | --- | --- |
| `azure/login` hufeli kwa `AADSTS70021`, hakuna rekodi ya utambulisho wa shirikisho inayolingana | Mada ya OIDC ya kazi haina kitambulisho cha shirikisho. Kazi zinazotumia `environment:` hutumia mada ya mazingira, na `azd pipeline config` haiundi hizo. | Ongeza kitambulisho cha `repo:<owner>/<repo>:environment:<name>` ([hatua ya 3](#add-the-environment-credentials)). |
| `azure/login` haiwezi kupata tokeni ya kitambulisho | Kazi haina `id-token: write`. | Ongeza ruhusa hiyo kwenye kazi hiyo pekee. |
| `azd deploy` au `azd ai agent delete` hufeli kwa hitilafu ya uidhinishaji (kwa kawaida HTTP 403) | Utambulisho hauna jukumu la Foundry User au Contributor kwenye mradi. | Weka majukumu yote mawili katika upeo wa mradi. |
| `azd ai agent show` hufeli kwenye mazingira mapya ya azd | `show` husoma thamani ambazo `azd deploy` huandika kwenye mazingira ya azd, na runner mpya bado haina thamani hizo. | Endesha `show` baada ya `azd deploy` katika kazi hiyo hiyo. `azd ai agent endpoint show` hufanya kazi kwenye mazingira mapya. |
| `azd ai agent doctor` (bila `--local-only`) hufeli kwenye **Mawakala wa mwenyeji wako hai** | Wakala bado hajawekwa kwenye mradi huo. | Endesha `azd deploy`. Pipeline hutumia tu `--local-only` kabla ya uwekaji. |
| "Simama ikiwa commit mpya imewasili" | Uliidhinisha, au uliendesha tena, uendeshaji wa zamani. | Idhinisha uendeshaji wa hivi karibuni. Kurejesha toleo la awali ni kubandika tena, si kuendesha tena ([rollback.md](rollback.md)). |
| Kisa cha ukaguzi wa haraka hufeli kwenye `contains_any` | Huenda kuna hitilafu halisi au maneno yamebadilika. | Soma jibu kwenye kumbukumbu ya kazi, endesha kisa kilekile kutoka kwenye kompyuta yako ([hatua ya 2](#step-2-replay-the-smoke-cases)), kisha rekebisha maagizo au panua maneno yanayokubaliwa. |
| Tathmini ina `errored` safu | Ulinganifu chaguomsingi wa majibu huleta hitilafu kwenye safu za miito ya zana. | Linganisha `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` hufeli | Uendeshaji wa kwanza unahitaji jina la tathmini na `--path`. | Pitisha jina hilo kama mtiririko wa kazi unavyofanya. |
| Hatua ya lango hutoka kwa msimbo 2 | Ukiukaji wa ubora (tazama [Misimbo ya kutoka](#exit-codes)). | Soma jedwali la muhtasari wa kazi, kisha rekebisha wakala au kizingiti. |
| `azd ai eval` huonya kwamba hali ya kiendelezi haikuweza kusomwa | `delete` iliendeshwa nje ya mradi wa azd. Onyo hilo halina madhara. | Puuza. Hakikisha tathmini imeondolewa. |
| Tathmini inapata HTTP 429 | Kiwango cha uwekaji wa mwamuzi kimekwisha. | Subiri na uendeshe tena, ongeza kiwango, au tumia uwekaji tofauti kwa CI. |
| "Hakuna majaribio/jaribio_*.py" hitilafu | Wakala hana majaribio ya kitengo. | Ongeza majaribio. Pipeline isiyo na majaribio haidhibiti chochote. |
| Mawakala waliosalia huitwa `<agent>-pr<number>-<run id>` | Hatua ya usafishaji haikuendeshwa. | Wafute kwenye tovuti ya Foundry. |

## Safisha

Ikiwa ulijenga pipeline halisi kwa mazoezi, ondoa ulichounda:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Amri ya kwanza hufuta wakala ambaye huduma ya `dev-onboarding` katika `azure.yaml` inaeleza, pamoja na matoleo yake yote. Iendeshe kwenye folda ya wakala: azd hutafuta jina la huduma katika `azure.yaml`, kwa hivyo jina la wakala lisilo sawa na jina la huduma hukataliwa. Ongeza `--version <number>` ili kufuta toleo moja. `azd ai eval delete` huondoa tathmini na uendeshaji wake, si seti ya data iliyosomwa. Seti za data zilizoitwa `eval-data-<timestamp>` ambazo safu zake zinalingana na `evals/dataset.jsonl` hubaki kwenye mradi, kwa hivyo ziorodheshe na uzifute pia. Amri za seti za data zinatoka kwenye kiendelezi tofauti cha Beta, na `azure.ai.dataset` na [Somo la 9](../lesson-9-agent-optimizer/README.md#clean-up) huonyesha jinsi ya kukisakinisha, amri zake, na kwa nini unapaswa kuangalia safu za seti ya data kabla ya kufuta kwa kiambishi awali chake. Kisha futa mazingira katika **Mipangilio** > **Mazingira** na kigezo cha `AGENT_EVAL_ENABLED` , kisha ondoa mitiririko ya kazi uliyonakili. Kufuta usajili wa programu huondoa vitambulisho vyake vya shirikisho.

## Kilichothibitishwa

Ilijaribiwa tarehe 10 Desemba 2026 kwa azd 1.40.2, `azure.ai.agents` 1.3.1 na `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Endesha moja kwa moja** dhidi ya mradi wa majaribio wa Microsoft Foundry, kwa kutekeleza mwenyewe amri zinazoendeshwa na mitiririko ya kazi, kwa kutumia utambulisho wa msanidi programu:

- Kupitisha Somo la 4 `azure.yaml` kwenye folda ya majaribio kwa kutumia `azd ai agent init --template`, kisha `azd deploy --no-prompt`.
- Visa vitano vya ukaguzi wa haraka (5 kati ya 5 vilifaulu), kupitia hati ya runner katika [Hatua ya 2](#step-2-replay-the-smoke-cases) na kama ombi la kawaida katika [`rollback.md`](rollback.md), kwenye bash na PowerShell.
- Kubandika endpoint kwenye toleo, kuweka toleo jipya, kulitangaza, kukagua toleo linalotolewa kupitia `agent_reference.version`, kurejesha toleo la awali, na `azd ai agent delete --version`.
- Lango la tathmini: `.agentignore` mabadiliko: kwa kutumia `.agentignore`, `azd package` yake ya Somo la 4 `azure.yaml` huweka `azure.yaml` kwenye kifurushi cha msimbo. Bila `azd deploy --no-prompt` iliyotengwa, kubadilisha kiteuzi cha toleo na kuendesha tena
- hakukuunda toleo jipya. `create`, `run start`, `run show --wait --fail-on`, `run output export`Mtiririko wa wakala wa muda kwa kila ombi la kuvuta, pamoja na usafishaji. `delete`, na
- , ikijumuisha kichujio cha ushahidi, kizingiti kwa kila kitathmini, na misimbo ya kutoka.
- `azd ai agent doctor --local-only` (7 zimefaulu, 0 zimefeli, 8 zimerukwa).

**Imekaguliwa nje ya mtandao:** `tests/test_agent_cicd.py` huchanganua mtiririko wote wa kazi na hukagua pini, ruhusa, vichochezi, majaribio ya msingi, faili za tathmini, kichujio cha ushahidi, na amri na alama za chaguo katika README hii. `actionlint` 1.7.12 haikuripoti chochote na ShellCheck kwa violezo vyote viwili.

**Haijaendeshwa:**

- Uendeshaji wa mtiririko wa kazi unaopangishwa na GitHub, kwa hivyo uidhinishaji wa mazingira, kuingia kwa OIDC kutoka kwa runner, tabia ya concurrency wakati kazi inasubiri kuidhinishwa, na upakiaji wa artifact havijajaribiwa.
- `azd pipeline config` na `az ad app federated-credential create`. Maelezo yake yametokana na maandishi ya usaidizi na msimbo wa chanzo wa azd.
- Kitendo cha `microsoft/ai-agent-evals` Action.
- Seti ya chini kabisa ya majukumu ya Azure. Uendeshaji wa majaribio ulitumia utambulisho wa msanidi programu.
- Iwapo kufuta wakala pia huondoa utambulisho wake wa wakala wa Entra.
- Miradi tofauti ya staging na production. Uendeshaji wa majaribio ulitumia mradi mmoja kwa hatua zote mbili.

## Vyanzo

- [Sanidi CI/CD ya mawakala wanaopangishwa kwa kutumia Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (hakiki)
- [Sanidi CI/CD ya wakala anayepangishwa](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Jinsi ya kuendesha tathmini katika GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (hakiki)
- [Endesha tathmini za mawakala kwa kutumia CLI ya azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (hakiki)
- [Muhtasari wa kiendelezi cha tathmini za Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Hamishia mawakala wanaopangishwa kwenye production kwa kutumia Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Dhibiti mawakala wanaopangishwa](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Mzunguko wa maisha ya uundaji wa wakala katika Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Mawakala wanaopangishwa katika Huduma ya Wakala ya Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Ratiba ya kustaafishwa kwa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Thibitisha utambulisho wa Azure kutoka GitHub Actions kwa kutumia OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Chunguza usaidizi wa Azure Developer CLI kwa CI/mabomba ya CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Vidokezo vya toleo la azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Kuhusu kuimarisha usalama kwa kutumia OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Kusimamia mazingira ya uwekaji](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Marejeleo ya matumizi salama](https://docs.github.com/en/actions/reference/security/secure-use)
- [Kusasisha vitendo vyako kwa kutumia Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Kutumia masharti kudhibiti utekelezaji wa kazi](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) na [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Hatua zinazofuata

- Fuatilia wakala baada ya kutolewa: [Somo la 12: ufuatiliaji wa production](../lesson-12-production-monitoring/README.md).
- Boresha wakala kutokana na traces zake kabla ya toleo lijalo: [Somo la 9: Kiboreshaji cha Wakala](../lesson-9-agent-optimizer/README.md).
- Endesha kazi zilizopangwa kwa wakala wako: [Somo la 10: taratibu](../lesson-10-routines/README.md).
- Mpe wakala kumbukumbu na ujuzi: [Somo la 14: kumbukumbu na ujuzi](../lesson-14-memory-and-skills/README.md).
- Pitia upya uwekaji wenyewe: [Somo la 4](../lesson-4-agentdeployment/README.md) na [Somo la 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->