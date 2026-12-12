# Somo la 13: Kusafirisha mawakala kwa kutumia CI/CD/CD

Katika Masomo ya 4 na 5 ulisambaza wakala wa Developer Onboarding mwenyewe kwa kutumia `azd deploy`. Hilo linafaa kwa toleo la kwanza. Halifai kwa toleo la kumi: hakuna anayekumbuka ni toleo gani linalotumika, hakuna anayerudia ukaguzi, na mabadiliko mabaya ya prompt huwafikia watumiaji kabla mtu yeyote hajayasoma.

Katika somo hili utaweka pipeline kuzunguka wakala huyo huyo. Kila ombi la kuvuta hukaguliwa. Kila muunganisho hujengwa, hujaribiwa, husambazwa kwenye staging, hukaguliwa kwa majaribio ya haraka, na hupandishwa kwenye production tu baada ya mtu kuidhinisha. Utapata workflows mbili za GitHub Actions zilizo tayari kunakiliwa, faili la majaribio ya haraka unaloweza kurudia kwenye kompyuta yako ya mkononi, tathmini ndogo, na mwongozo wa kurejesha toleo la awali.

> **Hali:** imekaguliwa tarehe 10 Desemba 2026. Kiendelezi cha `azd ai eval` amri (kiendelezi `azure.ai.evaluations` 1.0.0-beta.2) na `microsoft/ai-agent-evals` GitHub Action ziko katika **Beta**, na sehemu za mwongozo wa Learn wa CI/CD kwa mawakala wanaopangishwa zimewekewa alama ya **(hakiki)**. Amri na matokeo yanaweza kubadilika. Kurasa za Learn zimeorodheshwa katika [Vyanzo](#sources).

> **Kilichothibitishwa:** majaribio ya nje ya mtandao katika `tests/test_agent_cicd.py` na `actionlint` hukagua violezo vyote viwili vya workflow. Amri zinazoendeshwa na workflows zilijaribiwa tena kwa mkono dhidi ya mradi wa Microsoft Foundry wa majaribio, kwa kutumia azd 1.40.2 na `azure.ai.agents` 1.3.1. **Hakuna workflow iliyotekelezwa kwenye GitHub-hosted runners, na `azd pipeline config` haikuendeshwa.** Orodha kamili imo katika [Kilichothibitishwa](#what-is-validated).

## Malengo ya kujifunza

Baada ya somo hili utaweza:

- Kueleza jinsi usambazaji wa wakala unavyotofautiana na usambazaji wa programu ya kawaida.
- Kuweka uthibitishaji usiohitaji nenosiri kati ya GitHub na Azure (OIDC), na kujua hasa kile kinachoundwa na `azd pipeline config` .
- Kuzuia maombi ya kuvuta yasipite isipokuwa kiwango cha ufaulu wa tathmini kipite kwa kutumia `azd ai eval`.
- Kusambaza kwenye staging, kufanya jaribio la haraka, na kupandisha kwenye production baada ya idhini, bila kuelekeza trafiki kwenye toleo ambalo halijajaribiwa.
- Kurejesha toleo la awali kwa kuelekeza endpoint kwenye toleo linalojulikana kuwa zuri.
- Kudhibiti gharama ya pipeline, kuifanya iwe salama kwa maombi ya kuvuta kutoka forks, na kuilinda dhidi ya mashambulizi ya mnyororo wa ugavi.

## Masharti ya awali

| Unahitaji | Sababu |
| --- | --- |
| Wakala wa Lesson 4 uliopangishwa, ambao umesambazwa angalau mara moja | Pipeline husambaza `lesson-4-agentdeployment/hosted-agent`. |
| [Lesson 3](../lesson-3-agent-evals/README.md) (tathmini) | Kizuizi kinatumia tena wazo la wakadiriaji wanaopata alama kutoka kwa majaji. |
| Hazina ya GitHub unayoweza kusimamia, pamoja na mazingira | Mazingira huhifadhi idhini na vigezo vya kila hatua. Kwenye mpango wa GitHub Free, mazingira yanapatikana kwa hazina za umma pekee. |
| Azure Developer CLI (`azd`) 1.40.2 au toleo jipya zaidi | Violezo vimefungia toleo la 1.40.2. |
| Kiendelezi cha `azure.ai.agents` kiendelezi (1.3.1) | Sakinisha kwa kutumia `azd extension install azure.ai.agents --version 1.3.1`. |
| Kiendelezi cha `azure.ai.evaluations` kiendelezi (**Beta**, 1.0.0-beta.2) | Sakinisha kwa kutumia `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Kifurushi cha kiendelezi `microsoft.foundry` hakijumuishi, kwa hiyo kisakinishe waziwazi. |
| Python 3.13 | Majaribio ya wakala wa Lesson 4 huendeshwa kwa 3.13 kwenye CI. |
| GitHub CLI (`gh`) | Huweka vigezo na kuthibitisha pini za action. |
| `jq` na `yq` (si lazima) | Rudia hatua za workflow kwenye kompyuta yako. Violezo vinatumia nakala zilizopo tayari kwenye GitHub-hosted runners. |
| Ruhusa ya kuunda usajili wa programu ya Microsoft Entra na kukabidhi majukumu kwenye mradi wa Foundry | OIDC inahitaji utambulisho wa pipeline. Muombe msimamizi akusaidie ikiwa huwezi. |

Violezo husoma jina la uwekaji wa modeli kutoka kwenye kigezo cha `MODEL_DEPLOYMENT` , na kozi hutumia `gpt-5.1` kwa mazungumzo na kwa mwamuzi wa tathmini. Modeli huondolewa kulingana na ratiba iliyochapishwa, kwa hiyo angalia [ratiba ya kuondoa modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) kabla ya kuchagua uwekaji wa pipeline itakayoendeshwa kwa miezi mingi.

## Jinsi usambazaji wa wakala unavyotofautiana na usambazaji wa programu

Pipeline ya wakala ina hatua zilezile kama pipeline nyingine yoyote: jenga, jaribu, sambaza, toa. Kinachobadilika ni kile ambacho kila hatua inaweza kuhakikisha.

| Suala | Pipeline ya programu ya kawaida | Pipeline ya wakala |
| --- | --- | --- |
| Maana ya jaribio kufaulu | Ingizo lilelile, matokeo yaleyale. Unathibitisha kuwa yanafanana. | Prompt ileile hutoa maneno tofauti kila mara. **Majaribio ya haraka** hutumia sehemu za maandishi zinazokubali tofauti, bila kujali herufi kubwa au ndogo, ili kuthibitisha kuwa wakala anafanya kazi na anabaki ndani ya wigo wake. Tathmini **hukadiria** ubora: modeli ya mwamuzi hukadiria majibu kwenye mkusanyiko wa data, na kizuizi hutegemea kiwango cha ufaulu, si "kila kitu kijani". |
| Kinachobadilika bila commit | Karibu hakuna: vitegemezi vimefungwa. | Uwekaji wa modeli (huondolewa baada ya muda, mgao hubadilika), endpoint za zana na yaliyomo kwenye hifadhi ya vekta. Commit ileile inaweza kutenda tofauti wiki ijayo, kwa hiyo pia endesha ukaguzi kwa ratiba ([Lesson 12](../lesson-12-production-monitoring/README.md)). |
| Kusambaza dhidi ya kutoa | Usambazaji ndio utoaji wenyewe. | `azd deploy` huunda toleo jipya la wakala lisiloweza kubadilishwa **toleo**. Endpoint ya wakala hutumia toleo jipya zaidi isipokuwa uweke toleo maalum. Kutoa toleo ni mabadiliko ya uelekezaji, kwa hiyo kwanza weka toleo maalum la production. |
| Kurejesha toleo la awali | Sambaza tena build ya zamani. | Elekeza endpoint kwenye toleo la zamani zaidi. Matoleo hubaki hadi uyafute, na nambari za matoleo hazitumiki tena. |
| Vitambulisho | Utambulisho mmoja wa usambazaji. | Utambulisho wa pipeline husambaza. Utambulisho wa kila wakala wenyewe huitisha modeli na zana wakati wa utekelezaji. Mpe kila mmoja majukumu anayohitaji tu. |
| Mazingira | Mara nyingi programu moja yenye nafasi kadhaa. | Learn inapendekeza mradi mmoja wa Foundry kwa kila mazingira. |
| Gharama ya utekelezaji wa jaribio | Dakika za CPU. | Pia tokeni za modeli. Tathmini ya safu tano ilitumia takribani tokeni 10,000 hadi 12,000 za mwamuzi na ilichukua takribani dakika moja katika jaribio lililorudiwa la somo hili. |

## Yaliyomo katika somo hili

| Njia | Ni nini |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push hadi `main`: jenga na ujaribu, sambaza kwenye staging, fanya jaribio la haraka, kisha pandisha kwenye production baada ya idhini. |
| `workflows/evaluate-agent.yml` | Kizuizi cha ombi la kuvuta: ukaguzi wa nje ya mtandao kwa kila mtu, tathmini ya moja kwa moja kwa maombi ya kuvuta kutoka kwenye hazina hiyo hiyo. |
| `smoke-cases.json` | Majaribio matano ya haraka yanayoweza kurudiwa, katika muundo unaotumiwa na workflow ya majaribio ya haraka ya kozi. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Ufafanuzi wa tathmini na mkusanyiko wake wa data wa safu tano. |
| `evals/evidence.jq` | Hujenga kifaa cha ushahidi kutoka kwenye orodha iliyoruhusiwa, ili majibu ya wakala yasiondoke kwenye utekelezaji. |
| `rollback.md` | Mwongozo wa kurejesha toleo la awali. |

Workflows ziko kwenye folda hii, si ndani ya `.github/workflows/`, kwa hiyo hazitaendeshwa kamwe katika hazina ya kozi. Nakili kwenye hazina yako ili kuzitumia ([hatua ya 5](#step-5-copy-and-adapt-the-templates)).

## Muhtasari wa pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Kizuizi | Mahali | Pipeline husimama wakati |
| --- | --- | --- |
| Majaribio ya vitengo | `build-test`, `offline-checks` | Jaribio lolote la wakala linaposhindwa, au wakala hana majaribio. |
| `azd ai agent doctor --local-only` | `build-test` | Ufafanuzi wa mradi au faili za ufungashaji zimeharibika. Hakuna kuingia kwenye Azure. |
| Majaribio ya haraka | `deploy-staging`, `promote-production` | Toleo lililosambazwa halijibu, au linatoka nje ya jukumu lake. |
| Kiwango cha ufaulu wa tathmini | `live-eval` | Chini ya asilimia 80 ya safu zimefaulu. |
| Idhini ya mazingira | `evaluation`, `production` | Mkaguzi anayehitajika hajaidhinisha. |
| Ukaguzi wa toleo linalotolewa | `promote-production` | Endpoint haitoi toleo ulilopandisha hivi punde. |

## Hatua ya 1: Endesha ukaguzi kwenye kompyuta yako

Endesha kile ambacho job ya `build-test` huendesha, ili pipeline ikishindwa isikushangaze.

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

Kisha endesha ukaguzi wa mradi wa nje ya mtandao. Huhitaji kuingia: thamani za kishikilia nafasi hutumika badala ya mradi wa Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Amri hutoka kwa msimbo 0 ikiwa angalau ukaguzi mmoja umefaulu na hakuna uliofeli, 1 ikiwa ukaguzi wowote umefeli, na 2 ikiwa ukaguzi wote umerukwa. `azd env new` huweka mazingira mapya kuwa chaguomsingi, kwa hiyo ukimaliza, futa folda ya `.azure/offline` na uendeshe `azd env select <your-environment>` ili urudi kwenye mazingira yako mwenyewe.

## Hatua ya 2: Rudia majaribio ya haraka

`smoke-cases.json` ina muundo sawa na faili linalotumiwa na workflow ya majaribio ya haraka ya kozi. Kila jaribio hutuma prompt kwenye endpoint ya Responses ya wakala na hukagua jibu:

| Uthibitishaji | Maana |
| --- | --- |
| `status` | Msimbo wa hali ya HTTP lazima ulingane. |
| `contains_any` | Angalau mojawapo ya maneno lazima yaonekane. |
| `contains_all` | Kila neno lazima lionekane. |
| `contains_none` | Hakuna kati ya maneno yanayopaswa kuonekana. |

Ulinganishaji hauzingatii herufi kubwa au ndogo, kwa hiyo unavumilia wakala kubadilisha maneno ya jibu. `save_response_id_as` na `use_previous_response_id` huunganisha zamu mbili, ndiyo njia ambayo `threading-turn-2` hukagua kuwa wakala anakumbuka ulichosema.

Usiwe na majaribio mengi ya haraka, na yawe nafuu. Yanathibitisha kuwa wakala anafanya kazi na yuko ndani ya wigo wake. Tathmini hukadiria ubora.

Pipeline huendesha majaribio haya kwa kutumia `JFolberth/ai-smoketest` action. Unaweza kuendesha hati hiyo hiyo ya runner, iliyofungwa kwenye commit ileile, kutoka kwenye kompyuta yako ya mkononi. Kwanza sambaza wakala na usome toleo alilounda:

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

Badilisha `--agent-version 1` kwa toleo lililoripotiwa na `show` . Acha bendera hii ikiwa unataka kujaribu toleo linalotolewa na endpoint. Weka `FOUNDRY_PROJECT_ENDPOINT` kuwa `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Futa `smoke-tests.py` ukimaliza. Hii ni nakala iliyopakuliwa, si sehemu ya somo.

## Hatua ya 3: Ruhusu GitHub iingie kwenye Azure bila siri

OpenID Connect (OIDC) huruhusu workflow kubadilisha tokeni ya GitHub ya muda mfupi kuwa tokeni ya Azure. Huhifadhi nenosiri lolote. Azure huamini **kitambulisho kilichounganishwa** kinachosema: tokeni kutoka kwenye hazina hii, zenye subject hii, zinaweza kutenda kama programu hii. Action ya `azure/login` hufanya ubadilishanaji huo. `azd config set auth.useAzCliAuth true` kisha hufanya azd itumie tena kipindi hicho cha Azure CLI.

Una njia mbili za kuunda utambulisho:

| | `azd pipeline config` | Kwa mkono (portal au `az`) |
| --- | --- | --- |
| Jitihada | Amri moja ya mwingiliano. | Hatua zaidi. |
| Majukumu | Hukabidhi Contributor na User Access Administrator kwa chaguomsingi. `--principal-role` hubadilisha majukumu. | Unakabidhi majukumu yaliyoorodheshwa na Learn: **Foundry User** na **Contributor** kwenye mradi wa Foundry. |
| Vitambulisho vilivyounganishwa | Subjects za tawi na ombi la kuvuta pekee. | Kimoja kwa kila subject unayotumia, ikiwemo mazingira. |
| Vigezo | Huandika vigezo vya hazina. | Wewe mwenyewe huviandika. |
| Inafaa kwa | Kujifunza kwenye usajili wa sandbox. | Usajili wa pamoja na wa production. |

### Amri ya `azd pipeline config` hufanya nini

`azd pipeline config` ina mwingiliano. Haiwezi kuendeshwa kwa kutumia `--no-prompt`, hata azd inapowasha hali ya kutohitaji vidokezo yenyewe katika CI. Kwa kuwa hubadilisha tenant yako, somo hili **haliku** iendesha. Maelezo hapa chini yametokana na usaidizi wa amri na msimbo wa chanzo wa azd 1.40.2.

```bash
azd pipeline config
```

Amri hii:

1. Huunda au kutumia tena (`--principal-id`, `--principal-name`), usajili wa programu ya Microsoft Entra na service principal.
2. Hukabidhi majukumu kwake. Chaguomsingi ni Contributor na User Access Administrator kwenye usajili wako, ambayo ni zaidi sana ya mahitaji ya pipeline ya usambazaji.
3. Huongeza vitambulisho vilivyounganishwa vyenye mtoa huduma `https://token.actions.githubusercontent.com` na hadhira `api://AzureADTokenExchange`. Subjects ni `repo:<owner>/<repo>:pull_request`, tawi lako la sasa, na `main`.
4. Huunda vigezo vya **hazina**, si siri: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` na `AZURE_CLIENT_ID`. Vitambulisho hivi si taarifa za uthibitishaji. Siri hutoka tu kwenye `pipeline.secrets` katika `azure.yaml`.
5. Huongeza faili la kuanzia la `.github/workflows/azure-dev.yml` ikiwa hazina yako haina. Halijawekewa pini na lina `id-token: write`ya kiwango cha juu, kwa hiyo tumia violezo vya somo hili badala yake.

Haitoi **kabisa** vitambulisho vya uthibitishaji vilivyounganishwa kwa mazingira ya GitHub. Ikiwa ulitumia azd ya zamani na vigezo vyako vya Bicep au Terraform vina alama za nukuu, mikwaju ya nyuma au mistari mipya, iendeshe tena baada ya kusasisha hadi azd 1.40.2, kwa sababu toleo hilo lilibadilisha jinsi thamani hizo zinavyohifadhiwa (tazama maelezo ya toleo katika [Vyanzo](#sources)).

Usitumie `--auth-type client-credentials` kwa pipeline hii. Huunda siri inayodumu kwa muda mrefu, jambo ambalo OIDC huepusha kabisa.

### Ongeza vitambulisho vya mazingira

Kazi inayotangaza `environment:` hupata mada ya OIDC `repo:<owner>/<repo>:environment:<name>`. Kila moja ya mazingira matatu katika violezo inahitaji kitambulisho chake cha uthibitishaji kilichounganishwa:

| Kazi | Mazingira | Mada |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Hifadhi hii kama `credential-production.json`, kisha urudie kwa yale mengine mawili ukitumia jina na mada yake. Hatua hii haikutekelezwa kwa somo hili:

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

Kisha ipe utambulisho majukumu ambayo Learn inaorodhesha kwa ajili ya uenezaji wa msimbo, **Mtumiaji wa Foundry** na **Mchangiaji**, kwenye mradi lengwa wa Foundry. Weka upeo wa jukumu kwenye mradi, si kwenye usajili. Uenezaji wa kontena unahitaji majukumu ya ziada ya Azure Container Registry. Tumia mradi tofauti wa Foundry, na ikiwezekana utambulisho tofauti, kwa ajili ya uzalishaji.

## Hatua ya 4: Unda mazingira na vigeu

Unda mazingira katika **Mipangilio** > **Mazingira**:

| Mazingira | Hutumika na | Ulinzi |
| --- | --- | --- |
| `evaluation` | Tathmini ya moja kwa moja ya ombi la kuvuta | Wakaguzi wanaohitajika. Ombi la kuvuta kutoka kwenye hazina hiyo hiyo linaweza kuhariri faili ya mtiririko wa kazi, kwa hiyo idhini hii ndiyo udhibiti unaozuia msimbo ambao haujakaguliwa kufikia Azure. |
| `staging` | Sambaza kwenye mazingira ya majaribio | Matawi ya uenezaji: `main` pekee. |
| `production` | Pandisha kwenye uzalishaji | Wakaguzi wanaohitajika (hadi sita), **Zuia kujikagua mwenyewe**, Matawi ya uenezaji: `main` pekee. |

Ya kazi `environment:` huamua vigeu na siri za mazingira gani itasoma, na siri za mazingira hufikishwa kwa kazi baada tu ya idhini zake kupita. Ndiyo sababu violezo husoma thamani za Foundry kutoka katika kila mazingira. Isipokuwa pekee ni `AGENT_EVAL_ENABLED`: `live-eval` ya kazi `if:` hutathminiwa kabla mazingira yake hayajajulikana, kwa hiyo swichi hiyo lazima iwe **ya hazina** .

Ongeza vigeu hivi kwenye **kila** mazingira, ukitumia thamani zake zenyewe. Tumia `gh variable set` au ukurasa wa mipangilio:

| Jina | Thamani |
| --- | --- |
| `AZURE_CLIENT_ID` | ya programu ya usajili wa programu (mteja) . |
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

Kisha washa tathmini ya moja kwa moja. Haijawashwa hadi uweke kigeu hiki cha hazina:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Siri au vigeu?

| Thamani | Hifadhi kama | Sababu |
| --- | --- | --- |
| Vitambulisho vya mteja, mpangaji na usajili | Kigeu (au siri ya mazingira ikiwa shirika lako linapendelea) | Hutambulisha utambulisho. Si vitambulisho vya kuingia: mada ya kitambulisho kilichounganishwa ndiyo huamua nani anaweza kuingia. Violezo husoma `secrets.X || vars.X`, kwa hiyo vyote vinafaa. |
| Mwisho wa Foundry, kitambulisho cha mradi, jina la modeli | Kigeu | Usanidi. |
| Manenosiri, funguo, siri za mteja | Hakuna mahali. | OIDC huziondoa. Ukiongeza moja, ihifadhi kama siri ya mazingira na usiichapishe kamwe. |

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

Badilisha haya kabla ya kusukuma:

| Mahali | Kitu gani |
| --- | --- |
| `env:` mwanzoni mwa kila faili | `AGENT_DIR`, `SERVICE` (jina la huduma katika `azure.yaml`), `SMOKE_CASES`, na matoleo yaliyofungwa. |
| `paths:` vichujio | Vichujio haviwezi kusoma `env`, kwa hiyo badilisha pia njia zilizoandikwa moja kwa moja. |
| `PASS_RATE`, `MAX_ROWS` | Kizingiti cha lango na kikomo cha ukubwa wa mkusanyiko wa data katika `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` na mkusanyiko wako wa data. |

Kila kitendo katika violezo kimefungwa kwenye SHA kamili ya commit, huku toleo likitajwa kwenye maoni ya mwisho. Kagua kila alama wewe mwenyewe. Amri hii huchapisha commit ambayo lebo inaelekeza:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Kwa `actions/checkout` katika `v7.0.1` huchapisha `3d3c42e5aac5ba805825da76410c181273ba90b1`, thamani iliyo kwenye violezo.

## Jinsi mtiririko wa kazi wa uenezaji unavyofanya kazi

`deploy-hosted-agent.yml` huendeshwa baada ya msukumo kwenye `main` unaobadilisha wakala, kesi za majaribio ya haraka au mtiririko wa kazi, na pia kwa kuanzishwa unapohitaji. Vigeu vya kiwango cha juu `permissions` ni tupu. Kila kazi huomba tu ruhusa inazohitaji, na ni kazi mbili tu za uenezaji hupata `id-token: write`.

### Jenga na ujaribu

`build-test` haina ufikiaji wa Azure. Husakinisha vitegemezi vya wakala, huendesha majaribio yake ya kitengo (na hushindwa iwapo hakuna, kwa sababu pipeline isiyo na majaribio haizuii chochote), huthibitisha `smoke-cases.json` kwa kutumia `jq`, kisha huendesha `azd ai agent doctor --local-only` kwa kutumia thamani za kishikilia nafasi.

### Sambaza kwenye mazingira ya majaribio

`deploy-staging` huendeshwa katika mazingira ya `staging` , moja baada ya nyingine (`cancel-in-progress: false`, kwa hiyo uendeshaji mpya husubiri badala ya kukatiza uenezaji katikati). Hujiingiza kwa OIDC, kisha:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` huendeshwa kwenye runner mpya kabisa, kwa hiyo mtiririko wa kazi huweka kila thamani inayohitajiwa na `azure.yaml` wakala: mpangaji, mwisho wa mradi na kitambulisho chake, uwekaji wa modeli na hifadhi ya vekta. Mtiririko wa kazi huandika matokeo ya `show` kwenye faili iliyo chini ya `$RUNNER_TEMP` na huchapisha toleo na hali pekee. Hali lazima iwe `active`. Kisha kesi za majaribio ya haraka huendeshwa dhidi ya toleo hilo hilo.

Kabla ya kusambaza, mtiririko wa kazi huhakikisha kwamba `azure.yaml` imeorodheshwa kwenye `.agentignore`ya wakala. azd hupakia `azure.yaml` pamoja na msimbo isipokuwa uiondoe, na kazi ya uzalishaji huhariri `azure.yaml` katika nafasi ya kazi ya runner. Bila uondoaji huo, mabadiliko ya uelekezaji yangebadilisha kifurushi na kuunda toleo jipya.

### Pandisha kwenye uzalishaji

`promote-production` husubiri mkaguzi. Mkaguzi anaweza kuidhinisha saa kadhaa baada ya msukumo, kwa hiyo kazi huanza kwa ukaguzi wa kuzuia: ikiwa `main` ina commit mpya zaidi kuliko ile iliyojengwa na uendeshaji huu, kazi husimama. Badala yake, idhinisha uendeshaji mpya zaidi. Kisha:

1. **Tafuta toleo linalotolewa sasa na uzalishaji.** Runner mpya haina hali ya azd ya wakala, kwa hiyo kazi huuliza API ya REST ya Foundry ni toleo gani linalotolewa na mwisho huo. Jibu la 404 humaanisha huu ni utoaji wa kwanza.
2. **Funga uzalishaji kwenye toleo hilo.** Mwisho hufuata toleo jipya zaidi isipokuwa kichaguzi cha toleo kibainishe vinginevyo, na `azd deploy` hutumia kichaguzi hicho katika `azure.yaml`. Kwa hiyo kazi huandika sheria ya asilimia 100 ya toleo la sasa kwenye `azure.yaml`, kisha huendesha `azd ai agent endpoint update "$SERVICE" --force --no-prompt` na hukagua matokeo kwa kutumia `azd ai agent endpoint show "$SERVICE" -o json`. Hakuna toleo jipya linaloundwa.
3. **Sambaza toleo linalojaribiwa.** `azd deploy --no-prompt` huunda toleo jipya. Uzalishaji bado hutoa toleo lililofungwa.
4. **Jaribu toleo linalojaribiwa kwa majaribio ya haraka** kupitia kipindi kilichofungwa kwenye toleo. Kipindi kilichofungwa hubaki kwenye toleo linalojaribiwa wakati kompyuta yake inaendesha. Baada ya muda wa kutotumika (dakika 15 kwa chaguo-msingi) hurejea kwenye toleo la mwisho.
5. **Pandisha.** Andika sheria ya asilimia 100 ya toleo linalojaribiwa na uendeshe `endpoint update` tena.
6. **Thibitisha.** Ombi jipya bila kipindi lazima lirudishwe kutoka kwenye toleo lililopandishwa. Jibu huliripoti katika `agent_reference.version`.
7. **Jaribu tena kwa majaribio ya haraka jinsi wateja wanavyoliona**, bila toleo.
8. **Rejesha mabadiliko iwapo kutatokea hitilafu.** Hatua yoyote ikishindwa baada ya kupandisha, kazi hufunga tena toleo la awali. Haifuti kamwe toleo linalojaribiwa. Tazama [rollback.md](rollback.md).

Mambo matatu ni muhimu, na uendeshaji wa somo hili ulithibitisha kila moja:

- Kichaguzi ni maandishi halisi. azd haipanui `${VAR}` ndani ya `agentEndpoint`, kwa hiyo kazi huhariri faili katika nafasi ya kazi ya runner. Mabadiliko hayo hayafanywi commit kamwe.
- Kichaguzi hukubali sheria moja ya asilimia 100. Mgawanyo wa sheria mbili ulikataliwa kwa HTTP 400, kwa hiyo violezo huelekeza trafiki yote kwenye toleo moja.
- Utoaji wa kwanza hauwezi kuwekwa kwenye lango. Hakuna toleo la kufunga, na kichaguzi chaguomsingi hutoa toleo jipya zaidi. Idhini na majaribio ya haraka ya mazingira ya majaribio bado huilinda.

## Hatua ya 6: Weka lango la maombi ya kuvuta kwenye tathmini

`evaluate-agent.yml` ina kazi mbili.

**`offline-checks`** huendeshwa kwa kila ombi la kuvuta, yakiwemo yale kutoka kwenye nakala-fork. Huendesha majaribio ya wakala, huthibitisha kesi za majaribio ya haraka, hukagua kwamba ufafanuzi wa tathmini una lengwa moja la wakala na angalau kitathmini kimoja, na hushindwa ikiwa mkusanyiko wa data hauna chochote, una safu isiyo na `query`, au una zaidi ya safu `MAX_ROWS` . Haitumii tokeni.

**`live-eval`** huendeshwa tu ikiwa masharti haya yote yametimizwa: kigeu cha hazina `AGENT_EVAL_ENABLED` ni `true`, ombi la kuvuta limetoka kwenye hazina hiyo hiyo, si rasimu, na mwandishi si Dependabot. Maombi ya kuvuta kutoka kwenye nakala-fork na ya Dependabot hayapati siri wala tokeni ya OIDC, kwa hiyo hayafikii kazi hiyo kamwe. Kazi hii:

1. Husambaza msimbo wa ombi la kuvuta kama wakala wa **muda mfupi** aitwaye `<agent>-pr<number>-<run id>`, kwa kuipa huduma jina jipya katika nakala ya `azure.yaml`iliyo kwenye runner. Kila ombi la kuvuta hujaribu msimbo wake na haligusi kamwe wakala halisi.
2. Hujaribu wakala wa muda mfupi kwa majaribio ya haraka. Maombi matano ya gharama nafuu huthibitisha kwamba uenezaji unafanya kazi kabla tathmini haijatumia tokeni za majaji.
3. Husajili tathmini kwa jina la kipekee kwa uendeshaji huo, huianzisha na kusubiri:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Huunda kifaa cha **ushahidi** kwa kutumia `evals/evidence.jq`, huandika jedwali la muhtasari kwenye kazi, na hushindwa ukaguzi iwapo lango limeshindwa.
5. Kila mara, hata ikitokea hitilafu au kughairiwa, hufuta tathmini na wakala wa muda mfupi:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Jinsi kiwango cha ufaulu kinavyohesabiwa

`--fail-on "pass-rate=0.8"` hugawa idadi ya safu zilizofaulu kwa jumla ya safu. Safu zilizofeli, zilizopata hitilafu na zilizorukwa zote huhesabiwa kuwa za kuathiri uendeshaji, kwa hiyo safu moja yenye hitilafu hugharimu sawa na jibu moja lisilo sahihi.

Ufafanuzi katika `evals/azure.eval.yaml` hutumia kitathmini kilichojengewa ndani cha `builtin.relevance` , ambacho hukadiria kila jibu kwa alama ya 1 hadi 5. Safu hufaulu alama yake inapofikia kizingiti cha kitathmini, ambacho ni 3 isipokuwa uweke `initializationParameters.threshold`. Uendeshaji ulithibitisha kwamba kizingiti cha kila kitathmini kinazingatiwa. Modeli ya hakimu hutoka kwenye `MODEL_DEPLOYMENT`, kwa hiyo uendeshaji hauhitaji uwekaji mwingine.

Mambo mawili yalichukua muda katika uendeshaji:

- **Panga jibu liwe `{{sample.output_text}}`.** Mpangilio chaguomsingi hutuma `sample.output_items`, jambo linalosababisha hitilafu kwenye safu ambazo wakala ulitumia zana ya MCP iliyopangishwa. Safu zenye hitilafu huhesabiwa kuwa za kuathiri kiwango cha ufaulu.
- **Tumia jina la tathmini, si kitambulisho chake, kwa uendeshaji wa kwanza.** `azd ai eval run start` huhitaji `--eval <name>` na `--path`. Runner mpya `create` huunda kikundi kipya cha tathmini kila mara, ndiyo maana kila uendeshaji hupata jina lake na kukifuta.

### Misimbo ya kutoka

Learn inasema amri hutoka na 1 kwa ukiukaji wa ubora na kwa hitilafu ya kiutendaji. Katika uendeshaji, azd 1.40.2 ikiwa na `azure.ai.evaluations` 1.0.0-beta.2 ilitoka na **2** kwa ukiukaji wa ubora na **1** kwa hitilafu ya kiutendaji. Mtiririko wa kazi huchukulia msimbo wowote wa kutoka usio sifuri kuwa hitilafu, kwa hiyo hautegemei tofauti hiyo. Hati zako zifanye vivyo hivyo.

### Yaliyomo kwenye ushahidi

Hamisho ghafi lina majibu kamili ya wakala, kiungo cha ripoti na jina la mtumiaji, kwa hiyo mtiririko wa kazi haupakii kamwe. `evals/evidence.jq` unakili tu orodha iliyoruhusiwa: mipangilio ya lango, hali na hesabu za uendeshaji, matumizi ya tokeni, na kwa kila safu mlalo swali, toleo la wakala, mtathmini, alama, kizingiti, lebo na sababu ya hakimu iliyokatwa hadi herufi 300. Sababu inaweza kunukuu maneno machache kutoka kwenye jibu, kwa hiyo lichukulie faili hilo kama nyeti. Linahifadhiwa kwa siku 14. Faili ghafi hufutwa katika hatua ya usafishaji.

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

Chukua `<run-id>` kutoka kwenye matokeo ya `run start` Pitisha msimbo wa kutoka wa lango kwa `--arg gate_exit`. `export.json` lina majibu kamili na kiungo cha ripoti, kwa hiyo limepuuzwa na git. Lifute ukimaliza. Kwenye PowerShell, badilisha `"$FOUNDRY_PROJECT_ENDPOINT"` kwa `$env:FOUNDRY_PROJECT_ENDPOINT` na utumie `cd lesson-13-agent-cicd\evals`.

### Njia mbadala (Beta)

Learn pia inaeleza kuhusu `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), inayopokea vitambulisho vya wakala kama `name:version`. Ni **Beta**, ni lebo inayobadilika, na somo hili halikuiendesha. Ukiamua kuitumia, ibandike kwenye commit iliyokaguliwa kama hatua nyingine yoyote hapa.

### Dokezo kuhusu API ya Evals

OpenAI Python SDK huonyesha taarifa kwamba API ya Evals ya jukwaa la OpenAI imepitwa na wakati, pamoja na tarehe ya kuzimwa ya 30 Novemba 2026. Uendeshaji wa tathmini wa somo hili bado ulifaulu tarehe 10 Desemba 2026, na kurasa za Learn za `azd ai eval` na GitHub Action, zilizokaguliwa siku hiyo, hazitaji kuondolewa kwa matumizi. Somo hili linatumia `azd ai eval`, njia ambayo Learn inaeleza kwa mabomba ya uendeshaji. Soma tena kurasa za Learn katika [Vyanzo](#sources) kabla ya kuitumia kama msingi, na fuatilia mabadiliko.

## Ulinzi wa tawi

Linda `main` katika **Settings** > **Branches** (au seti ya sheria):

- Lazimisha ombi la kuvuta mabadiliko kabla ya kuunganisha, na uhitaji idhini kutoka kwa Code Owners. Ongeza ingizo la `CODEOWNERS` kwa `.github/workflows/` ili mabadiliko ya mtiririko wa kazi yapitiwe na watu wanaomiliki bomba la uendeshaji.
- Lazimisha ukaguzi wa hali **Ukaguzi wa nje ya mtandao** na **Tathmini wakala wa ombi la kuvuta mabadiliko**.
- Lazimisha matawi kusasishwa kabla ya kuunganisha.
- Zuia kulazimisha kusukuma mabadiliko na kufuta.

Kazi inayohitajika ambayo **imerukwa** inaripoti `Success` na haizuii muunganisho. Hivyo ndivyo maombi ya kuvuta mabadiliko kutoka kwenye fork, maombi ya rasimu ya kuvuta mabadiliko na `AGENT_EVAL_ENABLED` isiyowekwa hupita kwenye lango la moja kwa moja. Kwa michango kutoka kwenye fork, kagua mabadiliko, kisha sukuma tawi kwenye hazina yako ili ombi la kuvuta mabadiliko litoke kwenye hazina hiyo hiyo na liendeshe lango. Chukulia `AGENT_EVAL_ENABLED` isiyokuwepo kama lango lililozimwa, si lililofaulu.

## Udhibiti wa gharama

| Mbinu | Jinsi violezo vinavyoitumia |
| --- | --- |
| Vichujio vya njia | Mitiririko yote miwili ya kazi huendeshwa tu wakati wakala, tathmini, hali za majaribio ya haraka au faili la mtiririko wa kazi linabadilika. |
| Uendeshaji kwa wakati mmoja | Tathmini hughairi uendeshaji wa zamani wa ombi lilelile la kuvuta mabadiliko. Kazi za kupeleka huwekwa kwenye foleni badala yake, ili upelekaji usikatizwe katikati. |
| Sheria za kuruka | Maombi ya rasimu ya kuvuta mabadiliko, maombi ya kuvuta mabadiliko kutoka kwenye fork na maombi ya Dependabot ya kuvuta mabadiliko kamwe hayaanzishi kazi ya moja kwa moja. |
| Swichi | Kazi ya moja kwa moja hubaki imezimwa hadi `AGENT_EVAL_ENABLED` iwe `true`. |
| Kikomo cha safu mlalo | `MAX_ROWS` (25) husababisha kazi ya nje ya mtandao kushindwa kabla ya tokeni zozote kutumika. |
| Seti ndogo za data | Tathmini ya safu mlalo tano ilitumia takribani tokeni 10 hadi 12 elfu za hakimu na ilichukua sekunde 50 hadi 75. |

Miito ya hakimu huhesabiwa katika kiwango cha tokeni kwa dakika cha upelekaji, kwa hiyo maombi mawili ya kuvuta mabadiliko yakitathminiwa kwa wakati mmoja yanaweza kupata HTTP 429 kwenye upelekaji mdogo. Tumia upelekaji tofauti kwa CI hilo likitokea. Ikiwa runner itazimika kabla ya hatua ya usafishaji, wakala na tathmini za muda hubaki. Fagia vilivyosalia mara kwa mara: mawakala huitwa `<agent>-pr<number>-<run id>`, tathmini `pr<number>-<run id>-<attempt>`. Kufuta tathmini hakufuti seti ya data iliyoisoma: baada ya amri za somo hili kuendeshwa tena, seti za data zilizoitwa `eval-data-<timestamp>` ambazo safu mlalo zake zililingana na `evals/dataset.jsonl` bado zilikuwa kwenye mradi, kwa hiyo zifagie pia (angalia [Usafishaji](#clean-up)). Usirudie kuendesha lango la ombi la kuvuta mabadiliko kwa ratiba. Tathmini endelevu ya uzalishaji ni [Somo la 12](../lesson-12-production-monitoring/README.md).

## Rudisha nyuma

`rollback.md` ndiyo mwongozo wa uendeshaji. Kwa kifupi: kurudisha nyuma ni mabadiliko ya uelekezaji, si kupeleka upya. Bandika endpoint kwenye toleo la mwisho lililokuwa zuri kwa kutumia `azd ai agent endpoint update`, kisha hakikisha ni toleo gani linalojibu. Usifute toleo baya kwa haraka. Learn inaeleza wazi kuwa kufuta si kurudisha nyuma.

## Imarisha bomba la uendeshaji

| Mazoezi | Sababu |
| --- | --- |
| Bandika kila kitendo kwenye SHA kamili ya commit, pamoja na toleo kwenye maoni ya mwisho | Lebo hubadilika. Lebo iliyoingiliwa huendeshwa kwenye bomba lako ikiwa na ruhusa zako. |
| Ruhusu Dependabot isasishe SHA zilizobandikwa | Tazama kijisehemu hapa chini. Husasisha SHA na maoni pamoja. |
| Washa sera ya hazina inayohitaji SHA kamili za commit kwa vitendo | Kisha jukwaa hukataa kitendo kisichobandikwa badala ya kutegemea ukaguzi. |
| `permissions: {}` juu, kisha kwa kila kazi | Kazi haipati chochote ambacho haikuomba. `id-token: write` huonekana tu kwenye kazi zinazoingia kwenye Azure. |
| `persist-credentials: false` kwenye checkout | Tokeni ya kazi haiachwi kwenye hazina iliyofanyiwa checkout. |
| Usitumie kamwe `pull_request_target` pamoja na msimbo kutoka kwenye ombi la kuvuta mabadiliko | Huendeshwa ikiwa na siri. Violezo hivi hutumia `pull_request`. |
| Usiweke kamwe `${{ github.event.* }}` maandishi ndani ya `run:` | Majina yasiyoaminika na majina ya matawi huwa msimbo wa shell. Yapitishe kupitia `env:`. |
| Usichapishe `azd env get-values` au `azd ai agent show` matokeo ghafi | Yana vitambulisho na endpoint. Chapisha sehemu mbili unazohitaji. |
| Weka vitambulisho nje ya vizuizi vya hatua `env:` ambavyo huwezi kuficha | GitHub huchapisha thamani za `env:` hatua mwanzoni mwa kumbukumbu yake, kwa hiyo violezo hupitisha vitambulisho vya uendeshaji kupitia faili katika `$RUNNER_TEMP`. |
| Pitia mabadiliko ya `.github/workflows/` kupitia Code Owners | Ombi la kuvuta mabadiliko kutoka kwenye hazina hiyo hiyo linaweza kuhariri mtiririko wa kazi unaopata ufikiaji wa Azure. Uidhinishaji wa mazingira `evaluation` ndio udhibiti wa pili. |

Dependabot husoma tu mitiririko ya kazi iliyo chini ya `.github/workflows/`, kwa hiyo nakili violezo kwanza. Hifadhi hili kama `.github/dependabot.yml`:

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
| `azure/login` inashindwa kwa `AADSTS70021`, hakuna rekodi ya utambulisho wa shirikisho inayolingana | Subject ya OIDC ya kazi haina kitambulisho cha shirikisho. Kazi zinazotumia `environment:` hutumia subject ya mazingira, na `azd pipeline config` haiundi hizo. | Ongeza kitambulisho cha `repo:<owner>/<repo>:environment:<name>` ([hatua ya 3](#add-the-environment-credentials)). |
| `azure/login` haiwezi kupata tokeni ya kitambulisho | Kazi haina `id-token: write`. | Ongeza ruhusa hiyo kwenye kazi hiyo pekee. |
| `azd deploy` au `azd ai agent delete` inashindwa kwa hitilafu ya uidhinishaji (kwa kawaida HTTP 403) | Utambulisho hauna jukumu la Foundry User au Contributor kwenye mradi. | Weka majukumu yote mawili katika upeo wa mradi. |
| `azd ai agent show` inashindwa kwenye mazingira mapya ya azd | `show` husoma thamani ambazo `azd deploy` huandika kwenye mazingira ya azd, na runner mpya bado haina thamani hizo. | Endesha `show` baada ya `azd deploy` katika kazi hiyo hiyo. `azd ai agent endpoint show` hufanya kazi kwenye mazingira mapya. |
| `azd ai agent doctor` (bila `--local-only`) inashindwa kwenye **Mawakala wa host wamewashwa** | Wakala bado hajapelekwa kwenye mradi huo. | Endesha `azd deploy`. Bomba la uendeshaji hutumia tu `--local-only` kabla ya kupeleka. |
| "Simama ikiwa commit mpya imewasili" | Umeidhinisha au kuendesha tena uendeshaji wa zamani. | Idhinisha uendeshaji mpya zaidi. Kurudisha nyuma ni kubandika tena, si kuendesha tena ([rollback.md](rollback.md)). |
| Hali ya jaribio la haraka inashindwa kwenye `contains_any` | Huenda kuna hitilafu halisi au maneno yamebadilika. | Soma jibu kwenye kumbukumbu ya kazi, endesha hali hiyo hiyo kutoka kwenye kompyuta yako ([hatua ya 2](#step-2-replay-the-smoke-cases)), kisha rekebisha maagizo au panua maneno yanayokubaliwa. |
| Tathmini ina `errored` safu mlalo | Ramani chaguomsingi ya majibu hutoa hitilafu kwenye safu mlalo za miito ya zana. | Ramani `response` kwa `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` inashindwa | Uendeshaji wa kwanza unahitaji jina la tathmini na `--path`. | Pitisha jina, kama mtiririko wa kazi unavyofanya. |
| Hatua ya lango hutoka kwa msimbo 2 | Ukiukaji wa ubora (tazama [Misimbo ya kutoka](#exit-codes)). | Soma jedwali la muhtasari wa kazi, kisha rekebisha wakala au kizingiti. |
| `azd ai eval` inaonya kuwa hali ya kiendelezi haikuweza kusomwa | `delete` iliendeshwa nje ya mradi wa azd. Onyo hilo halina madhara. | Lipuuzie. Hakikisha tathmini imeondolewa. |
| Tathmini inapata HTTP 429 | Kiwango cha upelekaji wa hakimu kimekwisha. | Subiri kisha endesha tena, ongeza kiwango cha juu, au tumia upelekaji tofauti kwa CI. |
| "Hakuna majaribio/ya majaribio_*.py" hitilafu | Wakala hauna majaribio ya unit. | Ongeza majaribio. Bomba la uendeshaji lisilo na majaribio halizuii chochote. |
| Mawakala waliobaki walioitwa `<agent>-pr<number>-<run id>` | Hatua ya usafishaji haikuendeshwa. | Wafute kwenye tovuti ya Foundry. |

## Usafishaji

Ikiwa ulitengeneza bomba halisi la uendeshaji kwa mazoezi, ondoa ulichounda:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Amri ya kwanza hufuta wakala ambaye `dev-onboarding` huduma katika `azure.yaml` inaeleza, pamoja na matoleo yake yote. Iendeshe kwenye folda ya wakala: azd hutafuta jina la huduma katika `azure.yaml`, kwa hiyo jina la wakala lisilolingana na jina la huduma hukataliwa. Ongeza `--version <number>` ili kufuta toleo moja. `azd ai eval delete` huondoa tathmini na uendeshaji wake, si seti ya data iliyoisoma. Seti za data zilizoitwa `eval-data-<timestamp>` ambazo safu mlalo zake zinalingana na `evals/dataset.jsonl` hubaki kwenye mradi, kwa hiyo ziorodheshe na uzifute pia. Amri za seti za data zinatoka kwenye kiendelezi tofauti cha Beta, na `azure.ai.dataset` na [Somo la 9](../lesson-9-agent-optimizer/README.md#clean-up) inaonyesha jinsi ya kukisakinisha, amri hizo, na kwa nini ukague safu mlalo za seti ya data kabla ya kuifuta kwa kiambishi awali chake. Kisha futa mazingira katika **Settings** > **Environments** na kigezo cha `AGENT_EVAL_ENABLED` , kisha ondoa mitiririko ya kazi uliyonakili. Kufuta usajili wa programu huondoa vitambulisho vyake vya shirikisho.

## Yaliyothibitishwa

Yalikaguliwa tarehe 10 Desemba 2026 kwa azd 1.40.2, `azure.ai.agents` 1.3.1 na `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Endesha moja kwa moja** dhidi ya mradi wa majaribio wa Microsoft Foundry, kwa kuendesha mwenyewe amri ambazo mitiririko ya kazi huendesha, kwa kutumia utambulisho wa msanidi programu:

- Kutumia `azure.yaml` ya Somo la 4 kwenye folda ya majaribio kwa kutumia `azd ai agent init --template`, kisha `azd deploy --no-prompt`.
- Hali tano za majaribio ya haraka (5 kati ya 5 zilifaulu), kupitia hati ya runner katika [Hatua ya 2](#step-2-replay-the-smoke-cases) na kama ombi la kawaida katika [`rollback.md`](rollback.md), kwenye bash na PowerShell.
- Kubandika endpoint kwenye toleo, kupeleka toleo jipya, kulikuza, kukagua toleo linalotolewa kupitia `agent_reference.version`, kurudisha nyuma, na `azd ai agent delete --version`.
- Mabadiliko ya `.agentignore` : kutumia `.agentignore`, `azd package` yake ya Somo la 4 huweka `azure.yaml` kwenye kifurushi cha msimbo. Kwa `azure.yaml` ikiwa imeondolewa, kubadilisha kiteuzi cha toleo na kuendesha `azd deploy --no-prompt` tena hakukuunda toleo jipya.
- Lango la tathmini: `create`, `run start`, `run show --wait --fail-on`, `run output export`, na `delete`, ikijumuisha kichujio cha ushahidi, kizingiti kwa kila mtathmini, na misimbo ya kutoka.
- Mtiririko wa wakala wa muda kwa kila ombi la kuvuta mabadiliko, pamoja na usafishaji.
- `azd ai agent doctor --local-only` (7 zilifaulu, 0 zilishindwa, 8 zilirukwa).

**Imekaguliwa bila mtandao:** `tests/test_agent_cicd.py` huchanganua mitiririko yote miwili ya kazi na hukagua matoleo yaliyobandikwa, ruhusa, vichochezi, matukio ya majaribio ya haraka, faili za tathmini, kichujio cha ushahidi, pamoja na amri na alama zake katika README. `actionlint` 1.7.12 na ShellCheck hazikuripoti matatizo yoyote kwa kiolezo chochote.

**Haijaendeshwa:**

- Uendeshaji wa mtiririko wa kazi kwenye GitHub, kwa hiyo uidhinishaji wa mazingira, kuingia kwa OIDC kutoka kwa runner, tabia ya uendeshaji wa pamoja wakati kazi inasubiri idhini, na upakiaji wa vizalia haujajaribiwa.
- `azd pipeline config` na `az ad app federated-credential create`. Maelezo yake yametokana na maandishi ya usaidizi na msimbo chanzo wa azd.
- Kiendelezi cha `microsoft/ai-agent-evals` Action.
- Seti ya chini kabisa ya majukumu ya Azure. Jaribio la marudio lilitumia utambulisho wa msanidi programu.
- Iwapo kufuta wakala pia huondoa utambulisho wake wa wakala wa Entra.
- Miradi tofauti ya staging na uzalishaji. Jaribio la marudio lilitumia mradi mmoja kwa hatua zote mbili.

## Vyanzo

- [Sanidi CI/CD ya mawakala wanaopangishwa kwa kutumia Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (hakikisho)
- [Sanidi CI/CD ya wakala anayepangishwa](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Jinsi ya kuendesha tathmini katika GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (hakikisho)
- [Endesha tathmini za mawakala kwa kutumia CLI ya azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (hakikisho)
- [Muhtasari wa kiendelezi cha tathmini za Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Pandisha mawakala wanaopangishwa hadi uzalishaji kwa kutumia Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Dhibiti mawakala wanaopangishwa](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Mzunguko wa maisha ya uundaji wa mawakala katika Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Mawakala wanaopangishwa katika Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Ratiba ya kusitisha matumizi ya miundo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Thibitisha utambulisho kwenye Azure kutoka GitHub Actions kwa kutumia OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Chunguza usaidizi wa Azure Developer CLI kwa CI/mabomba ya CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Vidokezo vya toleo la azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Kuhusu kuimarisha usalama kwa kutumia OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Kudhibiti mazingira ya upelekaji](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Marejeleo ya matumizi salama](https://docs.github.com/en/actions/reference/security/secure-use)
- [Kusasisha actions zako kwa kutumia Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Kutumia masharti kudhibiti utekelezaji wa kazi](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) na [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Hatua zinazofuata

- Fuatilia wakala baada ya kutolewa: [Somo la 12: ufuatiliaji wa uzalishaji](../lesson-12-production-monitoring/README.md).
- Boresha wakala kutokana na vifuatiliaji vyake kabla ya toleo linalofuata: [Somo la 9: Kiboreshaji cha Wakala](../lesson-9-agent-optimizer/README.md).
- Endesha kazi zilizoratibiwa dhidi ya wakala wako: [Somo la 10: taratibu](../lesson-10-routines/README.md).
- Mpe wakala kumbukumbu na ujuzi: [Somo la 14: kumbukumbu na ujuzi](../lesson-14-memory-and-skills/README.md).
- Kagua tena upelekaji wenyewe: [Somo la 4](../lesson-4-agentdeployment/README.md) na [Somo la 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->