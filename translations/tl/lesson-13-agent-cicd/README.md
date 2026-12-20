# Aralin 13: Mag-deploy ng mga agent gamit ang CI/CD

Sa Aralin 4 at 5, mano-mano mong dineploy ang Developer Onboarding agent gamit ang `azd deploy`. Gumagana iyon para sa unang release. Hindi ito gagana sa ikasampu: walang nakaaalala kung aling bersyon ang live, walang muling nagpapatakbo ng mga pagsusuri, at nakararating sa mga user ang maling pagbabago sa prompt bago pa ito mabasa ng sinuman.

Sa araling ito, maglalagay ka ng pipeline sa paligid ng parehong agent. Sinusuri ang bawat pull request. Binubuo, sinusubukan, dine-deploy sa staging, sinusubok gamit ang smoke test, at ipinopromote sa production ang bawat merge pagkatapos lamang aprubahan ito ng isang tao. Makakakuha ka ng dalawang workflow ng GitHub Actions na handa nang kopyahin, isang smoke-test file na maaari mong patakbuhin muli sa laptop mo, isang maliit na evaluation, at isang runbook para sa rollback.

> **Katayuan:** sinuri noong Disyembre 10, 2026. Ang `azd ai eval` command (extension `azure.ai.evaluations` 1.0.0-beta.2) at ang `microsoft/ai-agent-evals` GitHub Action ay **Beta**, at minarkahang/preview **(preview)**. Maaaring magbago ang mga command at output. Nakalista ang mga pahina ng Learn sa [Mga Source](#sources).

> **Ano ang napatunayan:** sinusuri ng offline tests sa `tests/test_agent_cicd.py` at `actionlint` ang dalawang template ng workflow. Manu-manong muling pinatakbo ang mga command ng workflow sa isang pansamantalang Microsoft Foundry project gamit ang azd 1.40.2 at `azure.ai.agents` 1.3.1. **Walang pinatakbong workflow na naka-host sa GitHub, at `azd pipeline config` ay hindi pinatakbo.** Nasa [Ano ang napatunayan](#what-is-validated).

## Mga layunin sa pagkatuto

Pagkatapos ng araling ito, magagawa mong:

- Ipaliwanag kung paano naiiba ang paghahatid ng agent sa paghahatid ng karaniwang app.
- Mag-set up ng pag-sign in mula GitHub papuntang Azure nang walang password (OIDC), at malaman kung ano mismo ang `azd pipeline config` lumilikha.
- Harangan ang mga pull request kapag hindi pumasa ang pass rate ng evaluation gamit ang `azd ai eval`.
- Mag-deploy sa staging, magsagawa ng smoke test, at mag-promote sa production kapag may pag-apruba, nang hindi nagdadala ng trapiko sa hindi pa nasusubukang bersyon.
- Mag-rollback sa pamamagitan ng pag-point sa endpoint sa isang kilalang maayos na bersyon.
- Panatilihing mura ang pipeline, ligtas para sa mga pull request mula sa fork, at pinatibay laban sa mga pag-atake sa supply chain.

## Mga kinakailangan

| Kailangan mo ng | Bakit |
| --- | --- |
| Naka-host na agent mula sa Aralin 4, kahit minsan nang na-deploy | Dine-deploy ng pipeline ang `lesson-4-agentdeployment/hosted-agent`. |
| [Aralin 3](../lesson-3-agent-evals/README.md) (mga evaluation) | Muling ginagamit ng gate ang ideya ng mga evaluator na may score mula sa judge. |
| GitHub repository na maaari mong pangasiwaan, na may mga environment | Nasa mga environment ang mga pag-apruba at variable para sa bawat yugto. Sa GitHub Free plan, para lamang sa mga pampublikong repository ang mga environment. |
| Azure Developer CLI (`azd`) 1.40.2 o mas bago | Naka-pin ang 1.40.2 sa mga template. |
| Ang `azure.ai.agents` extension (1.3.1) | I-install ito gamit ang `azd extension install azure.ai.agents --version 1.3.1`. |
| Ang `azure.ai.evaluations` extension (**Beta**, 1.0.0-beta.2) | I-install ito gamit ang `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Hindi ito kasama sa `microsoft.foundry` extension package, kaya tahasan mo itong i-install. |
| Python 3.13 | Tumatakbo sa 3.13 sa CI ang mga test ng agent mula sa Aralin 4. |
| GitHub CLI (`gh`) | Nagtatakda ng mga variable at nagpapatunay sa mga pin ng action. |
| `jq` at `yq` (opsyonal) | Muling patakbuhin ang mga hakbang ng workflow sa iyong makina. Ginagamit ng mga template ang mga kopyang nasa mga runner na naka-host sa GitHub. |
| Pahintulot na gumawa ng Microsoft Entra app registration at magtalaga ng mga role sa Foundry project | Kailangan ng OIDC ng identity para sa pipeline. Humingi ng tulong sa administrator kung hindi mo ito magawa. |

Kinukuha ng mga template ang pangalan ng deployment ng modelo mula sa variable na `MODEL_DEPLOYMENT` , at ginagamit ng kurso ang `gpt-5.1` para sa chat at sa evaluation judge. Nagreretiro ang mga modelo ayon sa inilathalang iskedyul, kaya tingnan ang [iskedyul ng pagreretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) bago pumili ng deployment para sa pipeline na tatakbo nang ilang buwan.

## Paano naiiba ang paghahatid ng agent sa paghahatid ng app

Pareho ang mga yugto ng pipeline ng agent sa iba pang pipeline: buuin, subukan, i-deploy, i-release. Ang nagbabago ay ang maipapangako ng bawat yugto.

| Usapin | Pipeline ng karaniwang app | Pipeline ng agent |
| --- | --- | --- |
| Kahulugan ng pumapasang test | Parehong input, parehong output. Tinitiyak mong magkapareho ang mga ito. | Iba-iba ang pagkakabuo ng sagot sa parehong prompt sa bawat pagkakataon. **Mga smoke case** gumagamit ng maluwag at hindi sensitibo sa laki ng titik na pagtutugma ng mga substring upang patunayang aktibo at nasa saklaw ang agent. Samantala, ang **evaluation** ay sumusukat sa kalidad: binibigyan ng score ng judge model ang mga sagot sa isang dataset, at pass rate ang batayan ng gate, hindi ang “pumasa ang lahat.” |
| Mga nagbabago nang walang commit | Halos wala: naka-lock ang mga dependency. | Nagbabago ang deployment ng modelo (nagre-retire ang mga bersyon, nagbabago ang quota), mga endpoint ng tool, at laman ng vector store. Maaaring mag-iba ang asal ng parehong commit sa susunod na linggo, kaya magpatakbo rin ng mga pagsusuri ayon sa iskedyul ([Aralin 12](../lesson-12-production-monitoring/README.md)). |
| Pag-deploy kumpara sa pag-release | Ang pag-deploy na rin ang release. | `azd deploy` lumilikha ng bagong agent na hindi na mababago **bersyon**. Inihahatid ng endpoint ng agent ang pinakabagong bersyon maliban kung magtatakda ka ng partikular na bersyon. Pagbabago sa routing ang pag-release, kaya itakda muna ang production sa partikular na bersyon. |
| Rollback | Muling i-deploy ang lumang build. | Ituro ang endpoint sa mas lumang bersyon. Nananatili ang mga bersyon hanggang burahin mo ang mga ito, at hindi na muling ginagamit ang mga numero ng bersyon. |
| Mga identity | Isang deployment identity. | Nagde-deploy ang identity ng pipeline. Tumatawag naman sa mga modelo at tool habang tumatakbo ang sariling identity ng bawat agent. Ibigay lamang sa bawat isa ang mga role na kailangan nito. |
| Mga environment | Madalas, iisang app na may ilang slot. | Inirerekomenda ng Learn ang isang Foundry project para sa bawat environment. |
| Gastos ng pagpapatakbo ng test | Mga minuto ng CPU. | Mga token din ng modelo. Gumamit ang evaluation na may limang row ng humigit-kumulang 10 hanggang 12 libong judge token at tumagal nang halos isang minuto sa muling pagpapatakbo para sa araling ito. |

## Nilalaman ng araling ito

| Path | Ano ito |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | I-push sa `main`: buuin at subukan, i-deploy sa staging, magsagawa ng smoke test, at pagkatapos ay i-promote sa production kapag may pag-apruba. |
| `workflows/evaluate-agent.yml` | Gate para sa pull request: offline na mga pagsusuri para sa lahat, at live na evaluation para sa mga pull request mula sa parehong repository. |
| `smoke-cases.json` | Limang smoke case na maaaring patakbuhin muli, ayon sa anyong ginagamit ng smoke workflow ng kurso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Kahulugan ng evaluation at dataset nito na may limang row. |
| `evals/evidence.jq` | Binubuo ang artifact ng ebidensiya mula sa allowlist, kaya hindi umaalis sa run ang mga sagot ng agent. |
| `rollback.md` | Runbook para sa rollback. |

Nasa folder na ito ang mga workflow, hindi sa `.github/workflows/`, kaya hindi kailanman tumatakbo ang mga ito sa repository ng kurso. Kopyahin ang mga ito sa sarili mong repository para magamit ([hakbang 5](#step-5-copy-and-adapt-the-templates)).

## Sulyap sa pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Kung saan | Pinatitigil ang pipeline kapag |
| --- | --- | --- |
| Mga unit test | `build-test`, `offline-checks` | May pumalyang test ng agent, o walang test ang agent. |
| `azd ai agent doctor --local-only` | `build-test` | Sira ang kahulugan ng project o ang mga packaging file. Walang pag-sign in sa Azure. |
| Mga smoke case | `deploy-staging`, `promote-production` | Hindi sumasagot ang naka-deploy na bersyon, o lumalabas ito sa tungkulin nito. |
| Pass rate ng evaluation | `live-eval` | Mas mababa sa 80 porsiyento ng mga row ang pumasa. |
| Pag-apruba sa environment | `evaluation`, `production` | Hindi pa nagbibigay ng pag-apruba ang kinakailangang reviewer. |
| Pagsusuri sa inihahatid na bersyon | `promote-production` | Hindi inihahatid ng endpoint ang bersyong kaka-promote mo lang. |

## Hakbang 1: Patakbuhin ang mga pagsusuri sa sarili mong makina

Patakbuhin ang mga ginagawa ng `build-test` job, para hindi ka mabigla sa pumalyang pipeline.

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

Pagkatapos, patakbuhin ang offline na pagsusuri ng project. Hindi nito kailangan ng pag-sign in: nagsisilbing pamalit sa Foundry project ang mga placeholder value.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Lumalabas ang command na may 0 kapag may kahit isang pagsusuring pumasa at walang bumagsak, 1 kapag may pumalyang pagsusuri, at 2 kapag nilaktawan ang lahat ng pagsusuri. `azd env new` ginagawang default ang bagong environment, kaya kapag tapos ka na, burahin ang `.azure/offline` folder at patakbuhin ang `azd env select <your-environment>` para bumalik sa sarili mong environment.

## Hakbang 2: Muling patakbuhin ang mga smoke case

`smoke-cases.json` kapareho ang ayos nito ng file na ginagamit ng smoke workflow ng kurso. Nagpapadala ang bawat case ng prompt sa Responses endpoint ng agent at sinusuri ang sagot:

| Pagpapatunay | Kahulugan |
| --- | --- |
| `status` | Dapat tumugma ang HTTP status. |
| `contains_any` | Dapat lumitaw ang kahit isa sa mga salita. |
| `contains_all` | Dapat lumitaw ang bawat salita. |
| `contains_none` | Hindi dapat lumitaw ang alinman sa mga salita. |

Hindi sensitibo sa laki ng titik ang pagtutugma, kaya tinatanggap nito ang ibang pagkakabuo ng sagot ng agent. `save_response_id_as` at `use_previous_response_id` pinagdudugtong ang dalawang turn, gaya ng ginagawa ng `threading-turn-2` para matiyak na naaalala ng agent ang sinabi mo.

Kaunti at mura lamang dapat ang mga smoke case. Pinatutunayan ng mga ito na aktibo at nasa saklaw ang agent. Ang evaluation naman ang sumusukat sa kalidad.

Pinapatakbo ng pipeline ang mga case na ito gamit ang `JFolberth/ai-smoketest` action. Maaari mong patakbuhin ang parehong runner script sa laptop mo, na naka-pin sa parehong commit. I-deploy muna ang agent at basahin ang bersyong ginawa nito:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Kasama sa output ng `show` ang mga ID, kaya basahin lamang ang mga field na kailangan mo: `name`, `version` at `status`.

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

Palitan ang `--agent-version 1` ng iniulat na bersyon `show` . Alisin ang flag para subukan ang bersyong inihahatid ng endpoint. Itakda ang `FOUNDRY_PROJECT_ENDPOINT` sa `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Burahin ang `smoke-tests.py` kapag tapos ka na. Kopyang na-download ito, hindi bahagi ng aralin.

## Hakbang 3: Mag-sign in sa Azure ang GitHub nang walang lihim

OpenID Connect (OIDC) nagbibigay-daan sa workflow na ipagpalit ang panandaliang GitHub token sa Azure token. Wala kang itinatagong password. Pinagkakatiwalaan ng Azure ang isang **federated credential** na nagsasaad na maaaring umakto bilang app na ito ang mga token mula sa repository na ito at may subject na ito. Isinasagawa ng `azure/login` action ang palitang ito. `azd config set auth.useAzCliAuth true` Pagkatapos, ipinagamit nito sa azd ang kasalukuyang Azure CLI session.

May dalawang paraan para gumawa ng identity:

| | `azd pipeline config` | Manu-mano (portal o `az`) |
| --- | --- | --- |
| Pagsisikap | Isang interactive na command. | Mas maraming hakbang. |
| Mga role | Bilang default, nagtatalaga ito ng Contributor at User Access Administrator. `--principal-role` nagbabago sa mga role. | Ikaw ang magtatalaga ng mga nakalista sa Learn: **Foundry User** at **Contributor** sa Foundry project. |
| Mga federated credential | Mga subject para lamang sa branch at pull request. | Isa para sa bawat subject na gagamitin mo, kasama ang mga environment. |
| Mga variable | Nagsusulat ito ng mga variable sa repository. | Ikaw ang magsusulat ng mga ito. |
| Angkop para sa | Pag-aaral sa isang sandbox subscription. | Mga shared at production subscription. |

### Ang `azd pipeline config` ginagawa

`azd pipeline config` ay interactive. Hindi ito maaaring patakbuhin gamit ang `--no-prompt`, kahit pa awtomatikong i-on ng azd ang no-prompt mode sa CI. Dahil binabago nito ang tenant mo, hindi **ito** pinatakbo sa araling ito. Mula sa command help at sa source ng azd 1.40.2 ang paglalarawang nasa ibaba.

```bash
azd pipeline config
```

Ang command ay:

1. Gumagawa o muling gumagamit ng (`--principal-id`, `--principal-name`), isang Microsoft Entra app registration at service principal.
2. Nagtatalaga rito ng mga role. Bilang default, Contributor at User Access Administrator ang ibinibigay nito sa subscription mo, na higit na marami kaysa kailangan ng deployment pipeline.
3. Nagdaragdag ng mga federated credential na may issuer na `https://token.actions.githubusercontent.com` at audience na `api://AzureADTokenExchange`. Ang mga subject ay `repo:<owner>/<repo>:pull_request`, ang kasalukuyang branch mo, at `main`.
4. Itinatakda ang mga **variable**, ng repository, hindi mga secret: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` at `AZURE_CLIENT_ID`. Hindi mga credential ang mga ID na ito. Sa `pipeline.secrets` sa `azure.yaml`.
5. Nagdaragdag ng panimulang `.github/workflows/azure-dev.yml` kapag wala pa nito ang repository mo. Hindi ito naka-pin at may top-level na `id-token: write`, kaya gamitin na lang ang mga template ng araling ito.

Hindi ito **lumilikha** ng mga federated credential para sa mga GitHub environment. Kung gumamit ka ng mas lumang azd at may mga panipi, backslash o bagong linya sa mga parameter ng Bicep o Terraform mo, patakbuhin itong muli pagkatapos mag-upgrade sa azd 1.40.2, dahil binago ng release kung paano iniimbak ang mga value na iyon (tingnan ang mga tala sa release sa [Mga Pinagmulan](#sources)).

Huwag gamitin ang `--auth-type client-credentials` para sa pipeline na ito. Lumilikha ito ng pangmatagalang lihim, na siyang mismong iniiwasan ng OIDC.

### Idagdag ang mga credential ng environment

Ang isang job na nagdedeklara ng `environment:` ay nakakakuha ng OIDC subject `repo:<owner>/<repo>:environment:<name>`. Kailangan ng bawat isa sa tatlong environment sa mga template ang sarili nitong federated credential:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

I-save ito bilang `credential-production.json`, pagkatapos ay ulitin para sa dalawa pa gamit ang sarili nilang pangalan at subject. Hindi isinagawa ang hakbang na ito para sa aralin:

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

Pagkatapos, bigyan ang identity ng mga role na nakalista sa Learn para sa pag-deploy ng code, **Foundry User** at **Contributor**, sa target na Foundry project. Itakda ang saklaw ng assignment sa project, hindi sa subscription. Nangangailangan ng mga karagdagang Azure Container Registry role ang mga container deployment. Gumamit ng hiwalay na Foundry project, at kung maaari ay hiwalay ding identity, para sa production.

## Hakbang 4: Gumawa ng mga environment at variable

Gumawa ng mga environment sa **Mga Setting** > **Mga Environment**:

| Environment | Ginagamit ng | Proteksyon |
| --- | --- | --- |
| `evaluation` | Ang live na evaluation ng pull request | Mga kinakailangang reviewer. Maaaring baguhin ng pull request mula sa iisang repository ang workflow file, kaya ang pag-apruba ang pananggalang para hindi mapunta sa Azure ang hindi nasuring code. |
| `staging` | I-deploy sa staging | Mga branch ng deployment: `main` lamang. |
| `production` | I-promote sa production | Mga kinakailangang reviewer (hanggang anim), **Pigilan ang sariling pagrerepaso**, Mga branch ng deployment: `main` lamang. |

Ang `environment:` ng job ang nagpapasya kung aling mga variable at lihim ng environment ang babasahin nito, at makukuha lang ng job ang mga lihim ng environment kapag nakapasa na ito sa mga pag-apruba. Kaya kinukuha ng mga template ang mga value ng Foundry mula sa bawat environment. Ang tanging eksepsiyon ay `AGENT_EVAL_ENABLED`: ang `live-eval` ng job `if:` ay sinusuri bago malaman ang environment nito, kaya dapat itong **variable ng** repository.

Idagdag ang mga variable na ito sa **bawat** environment, gamit ang mga sariling value ng environment na iyon. Gamitin ang `gh variable set` o ang pahina ng mga setting:

| Pangalan | Halaga |
| --- | --- |
| `AZURE_CLIENT_ID` | Ang application (client) ID ng app registration. |
| `AZURE_TENANT_ID` | Ang tenant ID mo sa Entra. |
| `AZURE_SUBSCRIPTION_ID` | Ang subscription na kinaroroonan ng Foundry project. |
| `AZURE_LOCATION` | Ang rehiyon ng project, halimbawa `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Ang Azure resource ID ng project, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Ang pangalan ng model deployment sa project na iyon, halimbawa `gpt-5.1`. |
| `VECTOR_STORE_ID` | Ang vector store na hinahanap ng ahente sa Lesson 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Pagkatapos, i-on ang live evaluation. Naka-off ito hanggang itakda mo ang variable ng repository na ito:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Mga lihim o variable?

| Halaga | Itabi bilang | Bakit |
| --- | --- | --- |
| Mga ID ng client, tenant at subscription | Variable (o lihim ng environment kung iyon ang gusto ng organisasyon mo) | Tinutukoy ng mga ito ang identity. Hindi mga credential ang mga ito: ang subject ng federated credential ang nagpapasya kung sino ang makakapag-sign in. Binabasa ng mga template ang `secrets.X || vars.X`, kaya puwede ang alinman. |
| Foundry endpoint, project ID, pangalan ng modelo | Variable | Configuration. |
| Mga password, key, lihim ng client | Wala saanman. | Inaalis ng OIDC ang pangangailangan sa mga ito. Kung magdadagdag ka ng isa, itabi ito bilang lihim ng environment at huwag kailanman ipakita. |

## Hakbang 5: Kopyahin at iangkop ang mga template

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

Baguhin ang mga ito bago ka mag-push:

| Saan | Ano |
| --- | --- |
| `env:` sa itaas ng bawat file | `AGENT_DIR`, `SERVICE` (ang pangalan ng serbisyo sa `azure.yaml`), `SMOKE_CASES`, at ang mga naka-pin na bersyon. |
| `paths:` mga filter | Hindi mababasa ng mga filter ang `env`, kaya baguhin din ang mga literal na path. |
| `PASS_RATE`, `MAX_ROWS` | Ang threshold ng gate at ang limitasyon sa laki ng dataset sa `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` at ang sarili mong dataset. |

Naka-pin ang bawat aksyon sa mga template sa isang buong commit SHA, at nakalagay ang bersyon sa komentong nasa hulihan. Suriin mo mismo ang bawat pin. Ipinapakita ng command ang commit na tinutukoy ng tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para sa `actions/checkout` sa `v7.0.1` ipinapakita nito ang `3d3c42e5aac5ba805825da76410c181273ba90b1`, ang value sa mga template.

## Paano gumagana ang deploy workflow

`deploy-hosted-agent.yml` tumatakbo kapag may push sa `main` na nagbabago sa ahente, mga smoke case o workflow, at kapag manu-manong pinatakbo. Walang laman ang mga top-level `permissions` . Tanging ang kailangan lang ng bawat job ang hinihingi nito, at ang dalawang deploy job lang ang nakakakuha ng `id-token: write`.

### Bumuo at sumubok

`build-test` ay walang access sa Azure. Ini-install nito ang mga dependency ng ahente, pinapatakbo ang mga unit test nito (at pumapalya kapag walang test, dahil walang nagagawa ang pipeline na walang test na pagharang), bine-validate ang `smoke-cases.json` gamit ang `jq`, pagkatapos ay pinapatakbo ang `azd ai agent doctor --local-only` gamit ang mga placeholder value.

### I-deploy sa staging

`deploy-staging` tumatakbo sa `staging` environment, nang paisa-isa (`cancel-in-progress: false`, kaya naghihintay ang mas bagong run sa halip na maputol sa gitna ang isang deployment). Nag-sign in ito gamit ang OIDC, pagkatapos ay:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` tumatakbo sa bagong runner, kaya itinatakda ng workflow ang bawat value na kailangan ng ahente `azure.yaml` : ang tenant, endpoint at ID ng project, model deployment, at vector store. Isinusulat ng workflow ang output ng `show` sa isang file sa ilalim ng `$RUNNER_TEMP` at bersyon at status lang ang ipinapakita. Dapat ay `active`ang status. Pagkatapos, pinapatakbo ang mga smoke case laban sa eksaktong bersyong iyon.

Bago mag-deploy, tinitiyak ng workflow na nakalista ang `azure.yaml` sa `.agentignore`ng ahente. Ipinapakete ng azd `azure.yaml` kasama ng code maliban kung ibukod mo ito, at ine-edit ng production job ang `azure.yaml` sa workspace ng runner. Kung hindi ito ibubukod, babaguhin ng pagbabago sa routing ang package at gagawa ng bagong bersyon.

### I-promote sa production

`promote-production` naghihintay ng reviewer. Maaaring mag-apruba ang reviewer ilang oras pagkatapos ng push, kaya nagsisimula ang job sa isang pagsusuri: kung may mas bagong commit ang `main` kaysa sa ginawa ng run na ito, hihinto ito. Sa halip, aprubahan ang mas bagong run. Pagkatapos:

1. **Hanapin ang bersyong kasalukuyang inihahatid ng production.** Walang azd state para sa ahente ang bagong runner, kaya tinatanong ng job sa Foundry REST API kung aling bersyon ang inihahatid ng endpoint. Ibig sabihin ng 404, ito ang unang release.
2. **I-pin ang production sa bersyong iyon.** Sinusunod ng endpoint ang pinakabagong bersyon maliban kung may ibang itinatakda ang version selector, at `azd deploy` inilalapat ang selector sa `azure.yaml`. Kaya nagsusulat ang job ng 100 porsiyentong tuntunin para sa kasalukuyang bersyon sa `azure.yaml`, pagkatapos ay pinapatakbo ang `azd ai agent endpoint update "$SERVICE" --force --no-prompt` at sinusuri ang resulta gamit ang `azd ai agent endpoint show "$SERVICE" -o json`. Walang ginagawang bagong bersyon.
3. **I-deploy ang kandidato.** `azd deploy --no-prompt` ang gumagawa ng bagong bersyon. Patuloy na inihahatid ng production ang naka-pin na bersyon.
4. **Subukan ang kandidato gamit ang smoke test** sa pamamagitan ng session na naka-pin sa bersyon. Nananatili ang naka-pin na session sa kandidato habang tumatakbo ang compute nito. Pagkalipas ng idle timeout na (15 minuto bilang default) magpapatuloy ito sa bersyon ng endpoint.
5. **I-promote.** Magsulat ng 100 porsiyentong tuntunin para sa kandidato at patakbuhin muli ang `endpoint update` .
6. **Beripikahin.** Dapat manggaling sa na-promote na bersyon ang tugon sa bagong kahilingang walang session. Iniulat ng tugon ang bersyon sa `agent_reference.version`.
7. **Ulitin ang smoke test gaya ng pagtingin dito ng mga kliyente**, nang walang bersyon.
8. **I-undo kapag pumalya.** Kung pumalya ang anumang hakbang pagkatapos ng pag-promote, muling ipi-pin ng job ang dating bersyon. Hindi nito kailanman buburahin ang kandidato. Tingnan ang [rollback.md](rollback.md).

Mahalaga ang tatlong detalyeng ito, at nakita ang bawat isa sa mga ito sa replay para sa araling ito:

- Literal ang selector. Hindi ine-expand ng azd ang `${VAR}` sa loob ng `agentEndpoint`, kaya ine-edit ng job ang file sa workspace ng runner. Hindi kailanman kino-commit ang pag-edit.
- Tumatanggap ang selector ng iisang tuntunin na 100 porsiyento. Tinanggihan ang paghahati sa dalawang tuntunin na may HTTP 400, kaya inililihis ng mga template ang lahat ng trapiko sa iisang bersyon.
- Hindi puwedeng lagyan ng gate ang unang release. Walang bersyong mapi-pin, at inihahatid ng default selector ang pinakabagong bersyon. Pinoprotektahan pa rin ito ng pag-apruba at smoke test sa staging.

## Hakbang 6: Lagyan ng gate ang mga pull request gamit ang evaluation

`evaluate-agent.yml` ay may dalawang job.

**`offline-checks`** tumatakbo sa bawat pull request, kabilang ang mga mula sa fork. Pinapatakbo nito ang mga test ng ahente, bine-validate ang mga smoke case, tinitiyak na may isang target na ahente at kahit isang evaluator ang depinisyon ng evaluation, at pumapalya kung walang laman ang dataset, may row na walang `query`, o may lampas sa `MAX_ROWS` na row. Wala itong ginagastos na token.

**`live-eval`** tumatakbo lamang kapag totoo ang lahat ng sumusunod: ang variable ng repository na `AGENT_EVAL_ENABLED` ay `true`, mula sa iisang repository ang pull request, hindi ito draft, at hindi Dependabot ang may-akda. Walang lihim at OIDC token ang mga pull request mula sa fork at Dependabot, kaya hindi kailanman naaabot ng mga ito ang job na ito. Ang job ay:

1. Nagde-deploy ng code ng pull request bilang **pansamantalang ahente** na pinangalanang `<agent>-pr<number>-<run id>`, sa pamamagitan ng pagbibigay sa serbisyo ng bagong pangalan sa kopya ng `azure.yaml`ng runner. Sinusubukan ng bawat pull request ang sarili nitong code at hindi kailanman ginagalaw ang totoong ahente.
2. Sinusubukan ang pansamantalang ahente gamit ang smoke test. Pinatutunayan ng limang murang kahilingan na gumagana ang deployment bago gumastos ng mga token para sa evaluator ang evaluation.
3. Inirerehistro ang evaluation gamit ang pangalang natatangi sa run, sinisimulan ito, at hinihintay:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bumubuo ng **artifact ng ebidensiya** gamit ang `evals/evidence.jq`, nagsusulat ng talahanayan ng buod sa job, at pinapabagsak ang check kapag pumalya ang gate.
5. Palaging binubura, kahit pumalya o nakansela, ang evaluation at pansamantalang ahente:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Paano gumagana ang pass rate

`--fail-on "pass-rate=0.8"` hinahati ang bilang ng mga row na pumasa sa kabuuang bilang ng mga row. Lahat ng pumalya, nag-error at nalaktawang row ay ibinibilang laban sa run, kaya kasinglaki ng isang maling sagot ang epekto ng isang sirang row.

Ginagamit ng depinisyon sa `evals/azure.eval.yaml` ang built-in na `builtin.relevance` evaluator, na nagbibigay ng iskor na 1 hanggang 5 sa bawat sagot. Pumapasa ang isang row kapag umabot ang iskor nito sa threshold ng evaluator, na 3 maliban kung itakda mo ang `initializationParameters.threshold`. Kinumpirma ng replay na iginagalang ang threshold ng bawat evaluator. Mula sa `MODEL_DEPLOYMENT`ang modelong panghusga, kaya hindi kailangan ng run ng iba pang deployment.

Dalawang detalye ang gumugol ng oras sa replay:

- **Itugma ang tugon sa `{{sample.output_text}}`.** Ipinapadala ng default na mapping ang `sample.output_items`, na nagkakaroon ng error sa mga row kung saan tinawag ng ahente ang naka-host na MCP tool. Ibinibilang ang mga row na nag-error laban sa pass rate.
- **Gamitin ang pangalan ng evaluation, hindi ang ID nito, sa unang run.** `azd ai eval run start` ay nangangailangan ng `--eval <name>` at `--path`. Palaging gumagawa ng bagong evaluation group ang `create` ng bagong runner, kaya may sariling pangalan ang bawat run at binubura nito ang group.

### Mga exit code

Ayon sa Learn, lumalabas ang command na may 1 kapag may paglabag sa kalidad at kapag may operasyonal na pagkabigo. Sa replay, lumabas ang azd 1.40.2 kasama ang `azure.ai.evaluations` 1.0.0-beta.2 na may **2** kapag may paglabag sa kalidad at **1** kapag may operasyonal na error. Itinuturing ng workflow na pagkabigo ang anumang non-zero exit code, kaya hindi ito umaasa sa pagkakaiba. Dapat ganoon din ang gawin ng sarili mong mga script.

### Ano ang laman ng ebidensiya

Nasa raw export ang buong mga sagot ng agent, link ng ulat at username, kaya hindi ito kailanman ina-upload ng workflow. `evals/evidence.jq` kinokopya lang ang mga pinapahintulutang field: mga setting ng gate, status at bilang ng run, paggamit ng token, at para sa bawat row, ang query, bersyon ng agent, evaluator, score, threshold, label at dahilan ng judge na pinaikli sa 300 character. Maaaring sumipi ng ilang salita mula sa sagot ang dahilan, kaya ituring na sensitibo ang artifact. Itinatago ito nang 14 na araw. Binubura ang mga raw file sa hakbang ng paglilinis.

### Ikaw mismo ang magpatakbo ng gate

Bago ka magtiwala sa CI, patakbuhin ang gate laban sa naka-deploy mong agent. `evals/azure.eval.yaml` mga target `dev-onboarding`.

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

Kunin ang `<run-id>` mula sa output ng `run start` Ipasa ang exit code ng gate sa `--arg gate_exit`. `export.json` naglalaman ng buong mga sagot at link ng ulat, kaya hindi ito isinasama sa git. Burahin ito kapag tapos ka na. Sa PowerShell, palitan ang `"$FOUNDRY_PROJECT_ENDPOINT"` ng `$env:FOUNDRY_PROJECT_ENDPOINT` at gamitin ang `cd lesson-13-agent-cicd\evals`.

### Mga alternatibo (Beta)

Inilalarawan din ng Learn ang `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), na kumukuha ng mga agent ID bilang `name:version`. Nasa **Beta**, ito, at maaaring magbago ang tag nito; hindi ito pinatakbo sa araling ito. Kung gagamitin mo ito, i-pin ito sa nasuring commit gaya ng lahat ng iba pang action dito.

### Paalala tungkol sa Evals API

Nagpapakita ang OpenAI Python SDK ng paunawang hindi na ginagamit ang Evals API ng OpenAI platform at isasara ito sa Nobyembre 30, 2026. Matagumpay pa ring naisagawa ang mga evaluation run para sa araling ito noong Disyembre 10, 2026, at walang binabanggit na paghinto sa paggamit ang mga pahina ng Learn tungkol sa `azd ai eval` at sa GitHub Action nang tingnan ang mga ito sa araw na iyon. Ginagamit ng araling ito ang `azd ai eval`, ang paraang idinodokumento ng Learn para sa mga pipeline. Basahin muli ang mga pahina ng Learn sa [Mga Pinagmulan](#sources) bago mo ito gamitin bilang batayan, at bantayan kung may pagbabago.

## Proteksyon ng branch

Protektahan ang `main` sa **Settings** > **Branches** (o sa isang ruleset):

- Atasan ang paggawa ng pull request bago mag-merge, at hingin ang pag-apruba ng Code Owners. Magdagdag ng `CODEOWNERS` entry para sa `.github/workflows/` upang masuri ng mga may-ari ng pipeline ang mga pagbabago sa workflow.
- Atasan ang mga status check **Mga offline na check** at **Suriin ang agent ng pull request**.
- Atasan na napapanahon ang mga branch bago mag-merge.
- Harangin ang force push at pagbura.

Ang kinakailangang job na **nilaktawan** ay nag-uulat ng `Success` at hindi pumipigil sa pag-merge. Dahil dito, nakakalusot sa live gate ang mga pull request mula sa fork, mga draft na pull request at mga pull request na walang nakatakdang `AGENT_EVAL_ENABLED` Para sa mga kontribusyong mula sa fork, suriin ang pagbabago, pagkatapos ay i-push ang branch sa repository mo upang magmula sa repositoryong iyon ang pull request at mapatakbo ang gate. Ituring na nakapatay ang gate kapag wala ang `AGENT_EVAL_ENABLED` , hindi bilang matagumpay na gate.

## Pagkontrol sa gastos

| Paraan | Paano ito ginagamit ng mga template |
| --- | --- |
| Mga filter ng path | Tumatakbo lang ang dalawang workflow kapag may pagbabago sa agent, evaluation, mga smoke case o file ng workflow. |
| Concurrency | Kinakansela ng evaluation ang mas lumang run ng parehong pull request. Sa halip, pumipila ang mga deploy job para hindi maputol sa kalagitnaan ang deployment. |
| Mga panuntunan sa paglaktaw | Hindi pinasisimulan ng mga draft na pull request, pull request mula sa fork at Dependabot pull request ang live job. |
| Isang switch | Nananatiling naka-off ang live job hanggang `AGENT_EVAL_ENABLED` ay `true`. |
| Limitasyon ng bilang ng row | `MAX_ROWS` (25) nabibigo sa offline job bago gumamit ng anumang token. |
| Maliliit na dataset | Gumamit ng humigit-kumulang 10 hanggang 12 libong judge token ang five-row evaluation at tumagal nang 50 hanggang 75 segundo. |

Binibilang ang mga judge call sa quota ng deployment na tokens-per-minute, kaya maaaring magbalik ng HTTP 429 ang isang maliit na deployment kapag sabay na nag-e-evaluate ang dalawang pull request. Gumamit ng hiwalay na deployment para sa CI kung mangyari iyon. Kung mamatay ang runner bago ang hakbang ng paglilinis, maiiwan ang pansamantalang agent at evaluation. Paminsan-minsan, linisin ang mga naiwan: pinapangalanan ang mga agent na `<agent>-pr<number>-<run id>`, at ang mga evaluation na `pr<number>-<run id>-<attempt>`. Hindi binubura ng pagbura ng evaluation ang dataset na binasa nito: matapos muling patakbuhin ang mga command sa araling ito, naiwan sa proyekto ang mga dataset na pinangalanang `eval-data-<timestamp>` na tumutugma sa `evals/dataset.jsonl` , kaya linisin din ang mga iyon (tingnan ang [Paglilinis](#clean-up)). Huwag magtakda ng iskedyul para muling patakbuhin ang mga gate ng pull request. Ang tuluy-tuloy na evaluation ng production ay [Aralin 12](../lesson-12-production-monitoring/README.md).

## Ibalik sa dating bersyon

`rollback.md` ang runbook. Sa madaling salita: ang rollback ay pagbabago ng routing, hindi muling pag-deploy. I-pin ang endpoint sa huling maayos na bersyon gamit ang `azd ai agent endpoint update`, pagkatapos ay tiyakin kung aling bersyon ang sumasagot. Huwag magmadaling burahin ang sirang bersyon. Malinaw na sinasabi ng Learn na hindi rollback ang pagbura.

## Patibayin ang pipeline

| Gawain | Bakit |
| --- | --- |
| I-pin ang bawat action sa buong commit SHA, at ilagay ang bersyon sa trailing comment | Nagbabago ang mga tag. Kung nakompromiso ang tag, tatakbo ito sa pipeline mo nang may mga pahintulot mo. |
| Payagang i-update ng Dependabot ang mga pin | Tingnan ang snippet sa ibaba. Sabay nitong ina-update ang SHA at ang comment. |
| Paganahin ang patakaran sa repository na nag-aatas ng buong haba ng commit SHA para sa mga action | Dahil dito, tatanggihan ng platform ang action na hindi naka-pin sa halip na umasa sa pagsusuri. |
| `permissions: {}` sa itaas, at pagkatapos ay para sa bawat job | Walang makukuha ang job na hindi nito hiniling. `id-token: write` lumalabas lang sa mga job na nagsa-sign in sa Azure. |
| `persist-credentials: false` sa checkout | Hindi naiiwan ang token ng job sa na-check-out na repository. |
| Huwag kailanman gamitin ang `pull_request_target` kasama ng code mula sa pull request | Tumatakbo ito nang may mga secret. Ginagamit ng mga template na ito ang `pull_request`. |
| Huwag kailanman maglagay ng `${{ github.event.* }}` na text sa loob ng `run:` | Maaaring maging shell code ang mga hindi pinagkakatiwalaang pamagat at pangalan ng branch. Ipasa ang mga ito sa pamamagitan ng `env:`. |
| Huwag i-print ang `azd env get-values` o raw na `azd ai agent show` output | May mga ID at endpoint ang mga ito. I-print lang ang dalawang field na kailangan mo. |
| Huwag ilagay ang mga ID sa mga step `env:` block na hindi mo maitatago | Ini-print ng GitHub ang mga `env:` value ng isang step sa itaas ng log nito, kaya ipinapasa ng mga template ang mga run ID sa pamamagitan ng mga file sa `$RUNNER_TEMP`. |
| Suriin ang mga pagbabago sa `.github/workflows/` sa pamamagitan ng Code Owners | Maaaring baguhin ng pull request mula sa parehong repository ang workflow na nakakakuha ng access sa Azure. Ang pag-apruba para sa `evaluation` environment ang ikalawang pananggalang. |

Mga workflow lang sa ilalim ng `.github/workflows/`ang binabasa ng Dependabot, kaya kopyahin muna ang mga template. I-save ito bilang `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Pag-troubleshoot

| Sintomas | Sanhi | Solusyon |
| --- | --- | --- |
| `azure/login` nabibigo sa `AADSTS70021`, walang tumutugmang tala ng federated identity | Walang federated credential para sa OIDC subject ng job. Gumagamit ng environment subject ang mga job na may `environment:` , at hindi gumagawa ng mga iyon ang `azd pipeline config` . | Magdagdag ng credential para sa `repo:<owner>/<repo>:environment:<name>` ([hakbang 3](#add-the-environment-credentials)). |
| `azure/login` hindi makakuha ng ID token | Walang pahintulot ang job na `id-token: write`. | Idagdag ang pahintulot sa job na iyon lang. |
| `azd deploy` o `azd ai agent delete` nabibigo dahil sa error sa pahintulot (karaniwang HTTP 403) | Walang Foundry User o Contributor role ang identity sa proyekto. | Italaga ang dalawang role sa saklaw ng proyekto. |
| `azd ai agent show` nabibigo sa bagong azd environment | `show` nagbabasa ng mga value na `azd deploy` isinusulat sa azd environment, at wala pa ang mga iyon sa bagong runner. | Patakbuhin ang `show` pagkatapos ng `azd deploy` sa iisang job. `azd ai agent endpoint show` gumagana sa bagong environment. |
| `azd ai agent doctor` (nang walang `--local-only`) nabibigo sa **Aktibo ang mga naka-host na agent** | Hindi pa naide-deploy ang agent sa proyektong iyon. | Patakbuhin ang `azd deploy`. Ginagamit lang ng pipeline ang `--local-only` bago mag-deploy. |
| “Huminto kung may mas bagong commit na naidagdag” | Inaprubahan o muling pinatakbo mo ang mas lumang run. | Aprubahan ang pinakabagong run. Ang rollback ay muling pag-pin, hindi muling pagpapatakbo ([rollback.md](rollback.md)). |
| May smoke case na nabibigo sa `contains_any` | Maaaring totoong regression ito o nagbago ang pananalita. | Basahin ang tugon sa log ng job, patakbuhin ang parehong case mula sa laptop mo ([hakbang 2](#step-2-replay-the-smoke-cases)), pagkatapos ay ayusin ang mga tagubilin o palawakin ang mga salitang tinatanggap. |
| May `errored` row ang evaluation | Nagkakaroon ng error ang default na response mapping sa mga row na tool-call. | Imapa ang `response` sa `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` nabibigo | Kailangan ang pangalan ng evaluation at `--path`. | sa unang run. Ipasa ang pangalan gaya ng ginagawa ng workflow. |
| Nagtatapos ang hakbang ng gate sa exit code 2 | May paglabag sa kalidad (tingnan ang [Mga exit code](#exit-codes)). | Basahin ang talahanayan ng buod ng job, pagkatapos ay ayusin ang agent o ang threshold. |
| `azd ai eval` nagbibigay-babala na hindi nabasa ang extension state | `delete` pinatakbo sa labas ng azd project. Hindi nakapipinsala ang babala. | Huwag pansinin ito. Tiyaking nabura na ang evaluation. |
| Nagbabalik ng HTTP 429 ang evaluation | Naubos na ang quota ng judge deployment. | Maghintay at muling patakbuhin, itaas ang quota, o gumamit ng hiwalay na deployment para sa CI. |
| “Walang test/test_*.py” error | Walang unit test ang agent. | Magdagdag ng mga test. Walang nasasala ang pipeline na walang test. |
| Mga natirang agent na pinangalanang `<agent>-pr<number>-<run id>` | Hindi tumakbo ang hakbang ng paglilinis. | Burahin ang mga ito sa Foundry portal. |

## Paglilinis

Kung gumawa ka ng totoong pipeline bilang pagsasanay, alisin ang mga ginawa mo:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Binubura ng unang command ang agent na inilalarawan ng `dev-onboarding` service sa `azure.yaml` , kasama ang lahat ng bersyon nito. Patakbuhin ito sa folder ng agent: hinahanap ng azd ang pangalan ng service sa `azure.yaml`, kaya tatanggihan ang pangalan ng agent na naiiba sa pangalan ng service. Idagdag ang `--version <number>` para magbura ng isang bersyon. `azd ai eval delete` binubura ang evaluation at mga run nito, hindi ang dataset na binasa nito. Mga dataset na pinangalanang `eval-data-<timestamp>` na ang mga row ay tumutugma sa `evals/dataset.jsonl` ay mananatili sa proyekto, kaya ilista at burahin din ang mga iyon. Galing sa hiwalay na Beta ang mga command para sa dataset `azure.ai.dataset` extension, at ipinapakita ng [Aralin 9](../lesson-9-agent-optimizer/README.md#clean-up) kung paano ito i-install, ang mga command at kung bakit dapat suriin ang mga row ng dataset bago magbura batay sa prefix nito. Pagkatapos, burahin ang mga environment sa **Settings** > **Environments** at ang variable na `AGENT_EVAL_ENABLED` , at alisin ang mga kinopyang workflow. Kapag binura ang app registration, matatanggal ang mga federated credential nito.

## Ano ang napatunayan

Sinuri noong Disyembre 10, 2026 gamit ang azd 1.40.2, `azure.ai.agents` 1.3.1 at `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Patakbuhin nang live** laban sa pansamantalang Microsoft Foundry project, sa pamamagitan ng manu-manong pagpapatakbo gamit ang developer identity ng mga command na pinapatakbo ng mga workflow:

- Pag-aangkop sa `azure.yaml` ng Aralin 4 sa pansamantalang folder gamit ang `azd ai agent init --template`, pagkatapos ay `azd deploy --no-prompt`.
- Ang limang smoke case (5 sa 5 ang pumasa), kapwa sa pamamagitan ng runner script sa [Hakbang 2](#step-2-replay-the-smoke-cases) at bilang payak na request sa [`rollback.md`](rollback.md), sa bash at PowerShell.
- Pag-pin sa endpoint sa isang bersyon, pag-deploy ng bagong bersyon, pag-promote rito, pagsuri sa naiserbeng bersyon sa pamamagitan ng `agent_reference.version`, pag-rollback, at `azd ai agent delete --version`.
- Ang `.agentignore` pagbabago: inilalagay ng sariling `.agentignore`, `azd package` ng Aralin 4 ang `azure.yaml` sa code package. Nang hindi isinama ang `azure.yaml` , walang bagong bersyong ginawa sa pagbabago ng version selector at muling pagpapatakbo ng `azd deploy --no-prompt` .
- Ang evaluation gate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, at `delete`, kasama ang evidence filter, threshold para sa bawat evaluator at mga exit code.
- Ang workflow ng pansamantalang agent para sa bawat pull request, kasama ang paglilinis.
- `azd ai agent doctor --local-only` (7 ang pumasa, 0 ang nabigo, 8 ang nilaktawan).

**Sinuri nang offline:** `tests/test_agent_cicd.py` Pina-parse ang dalawang workflow at sinusuri ang mga pin, pahintulot, trigger, smoke test, evaluation file, filter ng ebidensiya, at mga command at flag sa README na ito. `actionlint` Walang iniulat ang bersyong 1.7.12 ng ShellCheck para sa alinman sa dalawang template.

**Hindi pinatakbo:**

- Hindi nasubukan ang pagpapatakbo ng workflow na naka-host sa GitHub, kaya hindi nasubukan ang mga pag-apruba sa kapaligiran, pag-sign in sa OIDC mula sa runner, gawi ng concurrency habang naghihintay ng pag-apruba ang isang job, at pag-upload ng artifact.
- `azd pipeline config` at `az ad app federated-credential create`. Mula sa help text at source ng azd ang mga paglalarawan ng mga ito.
- Ang `microsoft/ai-agent-evals` Action.
- Ang pinakamababang hanay ng mga Azure role. Gumamit ang replay ng pagkakakilanlan ng developer.
- Kung inaalis din ng pagtanggal sa isang agent ang pagkakakilanlan nito bilang Entra agent.
- Magkahiwalay na staging at production project. Iisang project ang ginamit ng replay para sa dalawang stage.

## Mga mapagkukunan

- [Mag-set up ng CI/CD para sa mga naka-host na agent gamit ang Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (preview)
- [Mag-set up ng CI/CD para sa isang naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Paano magpatakbo ng evaluation sa GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (preview)
- [Magpatakbo ng mga evaluation ng agent gamit ang azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (preview)
- [Pangkalahatang-ideya ng extension ng Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [I-promote sa production ang mga naka-host na agent gamit ang Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Pamahalaan ang mga naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Siklo ng pag-develop ng agent sa Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Mga naka-host na agent sa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Iskedyul ng pagreretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Mag-authenticate sa Azure mula sa GitHub Actions gamit ang OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Tuklasin ang suporta ng Azure Developer CLI para sa CI/Mga pipeline ng CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Mga tala sa release ng azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Tungkol sa pagpapahigpit ng seguridad gamit ang OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Pamamahala ng mga kapaligiran para sa deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Sanggunian sa ligtas na paggamit](https://docs.github.com/en/actions/reference/security/secure-use)
- [Panatilihing napapanahon ang iyong mga action gamit ang Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Paggamit ng mga kondisyon para kontrolin ang pagpapatakbo ng job](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) at [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Mga susunod na hakbang

- Subaybayan ang agent pagkatapos ng release: [Aralin 12: pagsubaybay sa production](../lesson-12-production-monitoring/README.md).
- Pagbutihin ang agent batay sa mga trace nito bago ang susunod na release: [Aralin 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Magpatakbo ng naka-iskedyul na gawain para sa iyong agent: [Aralin 10: mga routine](../lesson-10-routines/README.md).
- Bigyan ang agent ng memory at mga kasanayan: [Aralin 14: memory at mga kasanayan](../lesson-14-memory-and-skills/README.md).
- Balikan ang mismong deployment: [Aralin 4](../lesson-4-agentdeployment/README.md) at [Aralin 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->