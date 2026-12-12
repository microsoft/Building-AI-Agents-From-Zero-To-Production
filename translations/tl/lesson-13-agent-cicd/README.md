# Aralin 13: Mag-ship ng mga agent gamit ang CI/CD

Sa Mga Aralin 4 at 5, manu-mano mong dineploy ang Developer Onboarding agent gamit ang `azd deploy`. Gumagana iyon para sa unang release. Hindi ito gagana sa ikasampu: walang nakakaalala kung aling bersyon ang live, walang muling nagpapatakbo ng mga pagsusuri, at nakakarating sa mga user ang maling pagbabago sa prompt bago pa ito mabasa ng sinuman.

Sa araling ito, lalagyan mo ng pipeline ang parehong agent. Susuriin ang bawat pull request. Bawat merge ay bubuuin, susubukan, ide-deploy sa staging, sasailalim sa smoke test, at ipo-promote sa production kapag inaprubahan lamang ng isang tao. Makakakuha ka ng dalawang handang-kopyahing GitHub Actions workflow, isang smoke-test file na maaari mong muling patakbuhin sa laptop, isang maliit na evaluation, at gabay sa rollback.

> **Katayuan:** sinuri noong 10 Disyembre 2026. Ang `azd ai eval` command (extension `azure.ai.evaluations` 1.0.0-beta.2) at ang `microsoft/ai-agent-evals` GitHub Action ay **Beta**, at minarkahan bilang/preview **(preview)**. Maaaring magbago ang mga command at output. Nakalista sa [Mga Pinagmulan](#sources).

> **Mga napatunayan:** Ang mga offline na pagsusuri sa `tests/test_agent_cicd.py` at `actionlint` ay sumusuri sa parehong workflow template. Manu-manong muling pinatakbo ang mga command ng workflow sa isang pansamantalang proyekto ng Microsoft Foundry gamit ang azd 1.40.2 at `azure.ai.agents` 1.3.1. **Walang workflow na pinatakbo sa GitHub-hosted runner, at hindi pinatakbo ang `azd pipeline config` ay hindi pinatakbo.** Nasa [Mga napatunayan](#what-is-validated).

## Mga layunin sa pagkatuto

Pagkatapos ng araling ito, magagawa mong:

- Ipaliwanag kung paano naiiba ang paghahatid ng agent sa paghahatid ng karaniwang app.
- Mag-set up ng walang-password na pag-sign in mula GitHub patungong Azure (OIDC), at alamin kung ano mismo ang nililikha ng `azd pipeline config` .
- I-gate ang mga pull request batay sa pass rate ng evaluation gamit ang `azd ai eval`.
- Mag-deploy sa staging, magsagawa ng smoke test, at mag-promote sa production kapag may pag-apruba, nang hindi nagpapadala ng trapiko sa hindi pa nasusubukang bersyon.
- Mag-rollback sa pamamagitan ng pagturo sa endpoint sa isang bersyong alam na gumagana.
- Panatilihing mura ang pipeline, ligtas para sa mga pull request mula sa fork, at pinatibay laban sa mga pag-atake sa supply chain.

## Mga kinakailangan

| Kailangan mo ng | Bakit |
| --- | --- |
| Ang naka-host na agent mula sa Aralin 4, na na-deploy kahit isang beses | Idine-deploy ng pipeline ang `lesson-4-agentdeployment/hosted-agent`. |
| [Aralin 3](../lesson-3-agent-evals/README.md) (mga evaluation) | Muling ginagamit ng gate ang ideya ng mga evaluator na binibigyan ng marka ng judge. |
| Isang GitHub repository na maaari mong pangasiwaan, na may mga environment | Nasa mga environment ang mga pag-apruba at variable para sa bawat yugto. Sa GitHub Free plan, para lang sa mga pampublikong repository ang mga environment. |
| Azure Developer CLI (`azd`) 1.40.2 o mas bago | Naka-pin sa mga template ang 1.40.2. |
| Ang `azure.ai.agents` extension (1.3.1) | I-install ito gamit ang `azd extension install azure.ai.agents --version 1.3.1`. |
| Ang `azure.ai.evaluations` extension (**Beta**, 1.0.0-beta.2) | I-install ito gamit ang `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Hindi ito kasama sa package ng `microsoft.foundry` extension, kaya tahasan itong i-install. |
| Python 3.13 | Tumatakbo sa 3.13 sa CI ang mga pagsusuri ng agent mula sa Aralin 4. |
| GitHub CLI (`gh`) | Nagtatakda ng mga variable at nagbe-verify ng mga pin ng action. |
| `jq` at `yq` (opsyonal) | Muling patakbuhin ang mga hakbang ng workflow sa iyong makina. Ginagamit ng mga template ang mga kopyang mayroon na sa mga GitHub-hosted runner. |
| Pahintulot na gumawa ng Microsoft Entra app registration at magtalaga ng mga role sa proyekto ng Foundry | Nangangailangan ang OIDC ng pagkakakilanlan para sa pipeline. Magtanong sa administrator kung hindi mo ito magawa. |

Binabasa ng mga template ang pangalan ng model deployment mula sa `MODEL_DEPLOYMENT` variable, at ginagamit ng kurso ang `gpt-5.1` para sa chat at sa evaluation judge. Inaalis sa serbisyo ang mga modelo ayon sa naka-publikong iskedyul, kaya tingnan ang [iskedyul ng pag-alis sa serbisyo ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) bago pumili ng deployment para sa pipeline na tatakbo nang ilang buwan.

## Paano naiiba ang paghahatid ng agent sa paghahatid ng app

Kapareho ng sa iba pang pipeline ang mga yugto ng pipeline ng agent: build, test, deploy, release. Nagbabago ang maipapangako ng bawat yugto.

| Usapin | Pipeline ng karaniwang app | Pipeline ng agent |
| --- | --- | --- |
| Kahulugan ng pumasa sa pagsusuri | Parehong input, parehong output. Tinitiyak mong magkapareho ang mga ito. | Iba-iba ang pagkakasulat ng sagot sa parehong prompt sa bawat pagkakataon. **Mga smoke case** ay nagpapatunay na gumagana at nasa saklaw ang agent sa pamamagitan ng maluwag at hindi sensitibo sa laki ng titik na pagtutugma ng mga substring. Samantalang ang isang **evaluation** ay nagbibigay ng marka sa kalidad: sinusuri ng modelong judge ang mga sagot sa isang dataset, at pass rate ang batayan ng gate, hindi ang kundisyong “lahat ay berde.” |
| Mga nagbabago kahit walang commit | Halos wala: naka-lock ang mga dependency. | Nagbabago ang mga bersyon ng model deployment (nawawala sa serbisyo, nagbabago ang quota), mga endpoint ng tool, at mga nilalaman ng vector store. Maaaring mag-iba ang kilos ng parehong commit sa susunod na linggo, kaya magpatakbo rin ng mga pagsusuri ayon sa iskedyul ([Aralin 12](../lesson-12-production-monitoring/README.md)). |
| Pag-deploy kumpara sa pag-release | Ang pag-deploy ang siyang release. | `azd deploy` lumilikha ng bago at hindi nababagong bersyon ng agent **bersyon**. Bilang default, inihahatid ng endpoint ng agent ang pinakabagong bersyon maliban kung naka-pin ang isa. Pagbabago sa routing ang pag-release, kaya i-pin muna ang production. |
| Rollback | Muling i-deploy ang lumang build. | Ituro ang endpoint sa mas lumang bersyon. Nananatili ang mga bersyon hanggang burahin mo ang mga ito, at hindi kailanman muling ginagamit ang mga numero ng bersyon. |
| Mga pagkakakilanlan | Iisang pagkakakilanlan sa deployment. | Ang pagkakakilanlan ng pipeline ang nagde-deploy. Tumatawag sa mga modelo at tool habang tumatakbo ang sariling pagkakakilanlan ng bawat agent. Ibigay lamang sa bawat isa ang mga role na kailangan nito. |
| Mga environment | Madalas ay iisang app na may ilang slot. | Inirerekomenda ng Learn ang isang proyekto ng Foundry para sa bawat environment. |
| Gastos ng isang test run | Mga minuto ng CPU. | Pati mga token ng modelo. Gumamit ang evaluation na may limang row ng humigit-kumulang 10 hanggang 12 libong token ng judge at umabot nang halos isang minuto sa muling pagpapatakbo para sa araling ito. |

## Nilalaman ng araling ito

| Landas | Nilalaman |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push sa `main`: buuin at subukan, i-deploy sa staging, magsagawa ng smoke test, pagkatapos ay i-promote sa production kapag naaprubahan. |
| `workflows/evaluate-agent.yml` | Pull request gate: mga offline na pagsusuri para sa lahat, at live na evaluation para sa mga pull request mula sa parehong repository. |
| `smoke-cases.json` | Limang smoke case na maaaring muling patakbuhin, ayon sa format na ginagamit ng smoke workflow ng kurso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Depinisyon ng evaluation at dataset nito na may limang row. |
| `evals/evidence.jq` | Binubuo ang artifact ng ebidensiya mula sa allowlist, kaya hindi lumalabas sa run ang mga sagot ng agent. |
| `rollback.md` | Gabay sa rollback. |

Nasa folder na ito ang mga workflow, hindi sa `.github/workflows/`, kaya hindi kailanman tumatakbo ang mga ito sa repository ng kurso. Kopyahin ang mga ito sa sarili mong repository para magamit ([hakbang 5](#step-5-copy-and-adapt-the-templates)).

## Pangkalahatang-ideya ng pipeline

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Saan | Pinatitigil ang pipeline kapag |
| --- | --- | --- |
| Mga unit test | `build-test`, `offline-checks` | May bumagsak na anumang pagsusuri ng agent, o walang pagsusuri ang agent. |
| `azd ai agent doctor --local-only` | `build-test` | Sira ang depinisyon ng proyekto o mga file ng packaging. Walang pag-sign in sa Azure. |
| Mga smoke case | `deploy-staging`, `promote-production` | Hindi sumasagot ang naka-deploy na bersyon, o lumalabas ito sa saklaw ng tungkulin nito. |
| Pass rate ng evaluation | `live-eval` | Mas mababa sa 80 porsiyento ng mga row ang pumasa. |
| Pag-apruba sa environment | `evaluation`, `production` | Hindi pa nagbibigay ng pag-apruba ang kinakailangang tagasuri. |
| Pagsusuri sa inihahatid na bersyon | `promote-production` | Hindi inihahatid ng endpoint ang bersyong kaka-promote mo lang. |

## Hakbang 1: Patakbuhin ang mga pagsusuri sa iyong makina

Patakbuhin ang ginagawa ng `build-test` job, para hindi ka mabigla sa bagsak na pipeline.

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

Pagkatapos, patakbuhin ang offline na pagsusuri ng proyekto. Hindi ito nangangailangan ng pag-sign in: ginagamit ang mga placeholder bilang pamalit sa proyekto ng Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Lumalabas ang command na may 0 kapag may kahit isang pagsusuring pumasa at walang bumagsak, 1 kapag may anumang bumagsak, at 2 kapag nalaktawan ang lahat ng pagsusuri. `azd env new` ginagawang default ang bagong environment, kaya kapag tapos ka na, burahin ang folder na `.azure/offline` at patakbuhin ang `azd env select <your-environment>` para makabalik sa sarili mong environment.

## Hakbang 2: Muling patakbuhin ang mga smoke case

`smoke-cases.json` kapareho ng format ng file na ginagamit ng smoke workflow ng kurso. Nagpapadala ang bawat case ng prompt sa Responses endpoint ng agent at sinusuri ang tugon:

| Pagsusuri | Kahulugan |
| --- | --- |
| `status` | Dapat tumugma ang HTTP status. |
| `contains_any` | Dapat lumitaw ang kahit isa sa mga salita. |
| `contains_all` | Dapat lumitaw ang lahat ng salita. |
| `contains_none` | Hindi dapat lumitaw ang alinman sa mga salita. |

Hindi isinasaalang-alang ng pagtutugma ang laki ng titik, kaya natitiis nito ang pagbabago ng pagkakasabi ng sagot ng agent. `save_response_id_as` at `use_previous_response_id` nagdurugtong ng dalawang turn, gaya ng ginagawa ng `threading-turn-2` para matiyak na naaalala ng agent ang sinabi mo.

Panatilihing kakaunti at mura ang mga smoke case. Pinatutunayan ng mga ito na gumagana at nasa saklaw ang agent. Sinusuri naman ng evaluation ang kalidad.

Pinapatakbo ng pipeline ang mga case na ito gamit ang `JFolberth/ai-smoketest` action. Maaari mong patakbuhin ang parehong runner script na naka-pin sa parehong commit mula sa laptop mo. I-deploy muna ang agent at basahin ang bersyong ginawa nito:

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

Palitan ang `--agent-version 1` ng iniulat na bersyon `show` . Iwanang wala ang flag para subukan ang bersyong inihahatid ng endpoint. Itakda ang `FOUNDRY_PROJECT_ENDPOINT` sa `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Burahin ang `smoke-tests.py` kapag tapos ka na. Na-download na kopya ito, hindi bahagi ng aralin.

## Hakbang 3: Papag-sign in-in ang GitHub sa Azure nang walang lihim

OpenID Connect (OIDC) nagbibigay-daan sa workflow na ipalit ang panandaliang GitHub token sa Azure token. Hindi ka mag-iimbak ng password. Pinagkakatiwalaan ng Azure ang isang **pederal na kredensyal** na nagsasaad na maaaring kumilos bilang app na ito ang mga token mula sa repositoryong ito at may subject na ito. Isinasagawa ng `azure/login` action ang pagpapalitang ito. `azd config set auth.useAzCliAuth true` Pagkatapos, pinapagamit nito sa azd ang session ng Azure CLI.

May dalawang paraan para gawin ang pagkakakilanlan:

| | `azd pipeline config` | Manu-mano (portal o `az`) |
| --- | --- | --- |
| Pagsisikap | Isang interactive na command. | Mas maraming hakbang. |
| Mga role | Bilang default, nagtatalaga ng Contributor at User Access Administrator. `--principal-role` nagbabago sa mga role. | Ikaw ang magtatalaga ng mga nakalista sa Learn: **Foundry User** at **Contributor** sa proyekto ng Foundry. |
| Mga pederal na kredensyal | Mga subject na branch at pull request lamang. | Isa para sa bawat subject na ginagamit mo, kabilang ang mga environment. |
| Mga variable | Isinusulat ang mga variable sa repository. | Ikaw ang magsusulat ng mga ito. |
| Angkop para sa | Pag-aaral sa sandbox subscription. | Mga subscription na pinagsasaluhan at pang-production. |

### Ang ginagawa ng `azd pipeline config` ay

`azd pipeline config` interactive. Hindi ito maaaring patakbuhin gamit ang `--no-prompt`, kahit pa awtomatikong i-on ng azd ang no-prompt mode sa CI. Dahil binabago nito ang iyong tenant, hindi ito **talagang** pinatakbo sa araling ito. Nagmula ang paglalarawan sa ibaba sa tulong ng command at sa source ng azd 1.40.2.

```bash
azd pipeline config
```

Ang command ay:

1. Gumagawa o muling gumagamit ng (`--principal-id`, `--principal-name`), Microsoft Entra app registration at service principal.
2. Nagtatalaga rito ng mga role. Bilang default, Contributor at User Access Administrator ang itinatalaga sa subscription mo, na higit na marami kaysa sa kailangan ng deployment pipeline.
3. Nagdaragdag ng mga pederal na kredensyal na may issuer na `https://token.actions.githubusercontent.com` at audience na `api://AzureADTokenExchange`. Ang mga subject ay `repo:<owner>/<repo>:pull_request`, ang kasalukuyan mong branch, at `main`.
4. Nagtatakda ng mga **variable**, sa repository, hindi mga lihim: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` at `AZURE_CLIENT_ID`. Hindi mga kredensyal ang mga ID na ito. Mula lamang sa `pipeline.secrets` sa `azure.yaml`.
5. Nagdaragdag ng panimulang `.github/workflows/azure-dev.yml` kapag wala pa nito ang repository mo. Hindi ito naka-pin at may top-level `id-token: write`, kaya sa halip ay gamitin ang mga template sa araling ito.

Hindi nito **ginagawa** lumilikha ng mga federated credential para sa mga GitHub environment. Kung gumamit ka ng mas lumang azd at may mga quote, backslash o newline ang mga parameter mo sa Bicep o Terraform, patakbuhin itong muli pagkatapos mag-upgrade sa azd 1.40.2, dahil binago ng release kung paano iniimbak ang mga value na iyon (tingnan ang mga tala sa release sa [Mga Pinagmulan](#sources)).

Huwag gamitin `--auth-type client-credentials` para sa pipeline na ito. Lumilikha ito ng pangmatagalang secret, na siyang mismong iniiwasan ng OIDC.

### Idagdag ang mga credential ng environment

Ang isang job na nagdedeklara ng `environment:` ay nakakakuha ng OIDC subject `repo:<owner>/<repo>:environment:<name>`. Kailangan ng bawat isa sa tatlong environment sa mga template ang sarili nitong federated credential:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

I-save ito bilang `credential-production.json`, pagkatapos ay ulitin para sa dalawa pa gamit ang kani-kanilang pangalan at subject. Hindi isinagawa ang hakbang na ito para sa aralin:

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

Pagkatapos, bigyan ang identity ng mga role na tinukoy ng Learn para sa pag-deploy ng code, **Foundry User** at **Contributor**, sa target na Foundry project. Limitahan ang saklaw ng pagtatalaga sa project, hindi sa subscription. Nangangailangan ng mga karagdagang Azure Container Registry role ang mga container deployment. Gumamit ng hiwalay na Foundry project, at kung maaari ay hiwalay na identity, para sa production.

## Hakbang 4: Gumawa ng mga environment at variable

Gumawa ng mga environment sa **Mga Setting** > **Mga Environment**:

| Environment | Ginagamit ng | Proteksiyon |
| --- | --- | --- |
| `evaluation` | Ang live na evaluation ng pull request | Mga kinakailangang reviewer. Maaaring baguhin ng pull request mula sa iisang repository ang workflow file, kaya ang pag-apruba ang pananggalang na pumipigil sa hindi nasuring code na maka-access sa Azure. |
| `staging` | I-deploy sa staging | Mga branch ng deployment: `main` lamang. |
| `production` | I-promote sa production | Mga kinakailangang reviewer (hanggang anim), **Pigilan ang sariling pagsusuri**, Mga branch ng deployment: `main` lamang. |

Ang `environment:` ng isang job ang nagpapasya kung saang environment ito kukuha ng mga variable at secret, at maaabot lang ng isang job ang mga secret ng environment kapag nakapasa na ito sa mga pag-apruba. Kaya kinukuha ng mga template ang mga value ng Foundry mula sa bawat environment. Ang tanging eksepsiyon ay `AGENT_EVAL_ENABLED`: ang `live-eval` ng job `if:` ay sinusuri bago malaman ang environment nito, kaya dapat itong **repository** variable.

Idagdag ang mga variable na ito sa **bawat** environment, gamit ang mga value para mismo sa environment na iyon. Gamitin ang `gh variable set` o ang pahina ng mga setting:

| Pangalan | Value |
| --- | --- |
| `AZURE_CLIENT_ID` | Ang application (client) ID ng pagpaparehistro ng app. |
| `AZURE_TENANT_ID` | Ang tenant ID mo sa Entra. |
| `AZURE_SUBSCRIPTION_ID` | Ang subscription na naglalaman ng Foundry project. |
| `AZURE_LOCATION` | Ang rehiyon ng project, halimbawa `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Ang Azure resource ID ng project, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Ang pangalan ng model deployment sa project na iyon, halimbawa `gpt-5.1`. |
| `VECTOR_STORE_ID` | Ang vector store na hinahanap ng agent sa Aralin 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Pagkatapos, i-on ang live na evaluation. Naka-off ito hangga't hindi mo itinatakda ang variable na ito ng repository:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Mga secret ba o variable?

| Value | I-imbak bilang | Dahilan |
| --- | --- | --- |
| Mga client, tenant at subscription ID | Variable (o isang secret ng environment kung iyon ang mas gusto ng organisasyon mo) | Tinutukoy ng mga ito ang identity. Hindi mga credential ang mga ito: ang subject ng federated credential ang nagpapasya kung sino ang makakapag-sign in. Kinukuha ng mga template ang `secrets.X || vars.X`, kaya puwedeng alinman sa dalawa. |
| Foundry endpoint, project ID, pangalan ng modelo | Variable | Configuration. |
| Mga password, key, client secret | Huwag iimbak kahit saan. | Inaalis ng OIDC ang pangangailangan sa mga ito. Kung magdadagdag ka ng isa, iimbak ito bilang secret ng environment at huwag itong ilimbag kailanman. |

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

| Lokasyon | Ano |
| --- | --- |
| `env:` sa itaas ng bawat file | `AGENT_DIR`, `SERVICE` (ang pangalan ng serbisyo sa `azure.yaml`), `SMOKE_CASES`, at ang mga naka-pin na bersyon. |
| `paths:` mga filter | Hindi mababasa ng mga filter ang `env`, kaya baguhin din ang mga literal na path. |
| `PASS_RATE`, `MAX_ROWS` | Ang threshold ng gate at ang limitasyon sa laki ng dataset sa `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` at ang sarili mong dataset. |

Naka-pin ang bawat aksiyon sa mga template sa isang buong commit SHA, kasama ang bersyon sa komento sa dulo. Suriin mo mismo ang bawat pin. Inililimbag ng command ang commit na tinutukoy ng tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para sa `actions/checkout` sa `v7.0.1` inililimbag nito ang `3d3c42e5aac5ba805825da76410c181273ba90b1`, ang value sa mga template.

## Paano gumagana ang deployment workflow

`deploy-hosted-agent.yml` tumatakbo kapag may push sa `main` na nagbabago sa agent, sa mga smoke case o sa workflow, at kapag pinatakbo kapag hinihingi. Walang laman ang mga `permissions` nasa pinakamataas na antas. Humihingi lang ang bawat job ng mga pahintulot na kailangan nito, at ang dalawang deploy job lang ang nakakakuha ng `id-token: write`.

### Bumuo at sumubok

`build-test` ay walang access sa Azure. Ini-install nito ang mga dependency ng agent, pinapatakbo ang mga unit test nito (at pumapalya kapag walang test, dahil walang anumang nasasala ang pipeline na walang test), bine-validate ang `smoke-cases.json` gamit ang `jq`, pagkatapos ay pinapatakbo ang `azd ai agent doctor --local-only` gamit ang mga placeholder value.

### I-deploy sa staging

`deploy-staging` tumatakbo sa `staging` environment, nang paisa-isa (`cancel-in-progress: false`, kaya naghihintay ang mas bagong run sa halip na maputol sa gitna ang deployment). Nagla-sign in ito gamit ang OIDC, pagkatapos ay:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` tumatakbo sa bagong runner, kaya itinatakda ng workflow ang lahat ng value na kailangan ng `azure.yaml` agent: ang tenant, project endpoint at ID, model deployment, at vector store. Isinusulat ng workflow ang output ng `show` sa isang file sa ilalim ng `$RUNNER_TEMP` at bersyon at status lang ang inililimbag. Dapat ay `active`. Pagkatapos, pinapatakbo ang mga smoke case sa eksaktong bersyong iyon.

Bago mag-deploy, tinitiyak ng workflow na nakalista ang `azure.yaml` sa `.agentignore`ng agent. Ipinapakete ng azd ang `azure.yaml` kasama ng code maliban kung aalisin mo ito, at binabago ng production job ang `azure.yaml` sa workspace ng runner. Kung hindi ito aalisin, babaguhin ng pagbabago sa routing ang package at gagawa ng bagong bersyon.

### I-promote sa production

`promote-production` naghihintay ng reviewer. Maaaring aprubahan ito ng reviewer ilang oras pagkatapos ng push, kaya nagsisimula ang job sa isang pananggalang: kung `main` ay may mas bagong commit kaysa sa binuo ng run na ito, hihinto ito. Sa halip, aprubahan ang mas bagong run. Pagkatapos:

1. **Hanapin ang kasalukuyang bersyong ginagamit ng production.** Walang azd state para sa agent ang bagong runner, kaya itinatanong ng job sa Foundry REST API kung aling bersyon ang ginagamit ng endpoint. Nangangahulugan ang 404 na ito ang unang release.
2. **I-pin ang production sa bersyong iyon.** Sinusundan ng endpoint ang pinakabagong bersyon maliban kung may bersiyong pinili ng selector, at `azd deploy` inilalapat ang selector sa `azure.yaml`. Kaya nagsusulat ang job ng 100 porsiyentong panuntunan para sa kasalukuyang bersyon sa `azure.yaml`, pagkatapos ay pinapatakbo ang `azd ai agent endpoint update "$SERVICE" --force --no-prompt` at sinusuri ang resulta gamit ang `azd ai agent endpoint show "$SERVICE" -o json`. Walang ginagawang bagong bersyon.
3. **I-deploy ang kandidato.** `azd deploy --no-prompt` ang bagong bersyon. Patuloy na ginagamit ng production ang naka-pin na bersyon.
4. **Subukan ang kandidato gamit ang smoke test** sa pamamagitan ng session na naka-pin sa isang bersyon. Nananatili ang naka-pin na session sa kandidato habang tumatakbo ang compute nito. Pagkatapos ng idle timeout (na 15 minuto bilang default) magpapatuloy ito sa bersyon ng endpoint.
5. **I-promote.** Sumulat ng 100 porsiyentong panuntunan para sa kandidato at patakbuhin muli ang `endpoint update` .
6. **Beripikahin.** Dapat magmula sa na-promote na bersyon ang isang bagong request na walang session. Iniuulat ito ng tugon sa `agent_reference.version`.
7. **Magsagawa ulit ng smoke test gaya ng pagtingin ng mga client dito**, nang walang bersyon.
8. **I-undo kapag pumalya.** Kung pumalya ang alinmang hakbang pagkatapos ng pag-promote, muling ipinipin ng job ang dating bersyon. Hindi nito kailanman binubura ang kandidato. Tingnan ang [rollback.md](rollback.md).

Mahalaga ang tatlong detalyeng ito, at napansin ang bawat isa sa replay para sa araling ito:

- Literal ang selector. Hindi pinapalitan ng azd ang `${VAR}` sa loob ng `agentEndpoint`, kaya ine-edit ng job ang file sa workspace ng runner. Hindi kailanman kino-commit ang pagbabagong ito.
- Tumatanggap ang selector ng iisang panuntunan sa 100 porsiyento. Tinanggihan ng HTTP 400 ang paghahati sa dalawang panuntunan, kaya niruruta ng mga template ang lahat ng trapiko sa iisang bersyon.
- Hindi masasalang ang unang release. Walang bersyong maaaring i-pin, at ang pinakabagong bersyon ang ginagamit ng default selector. Pinoprotektahan pa rin ito ng pag-apruba at ng smoke test sa staging.

## Hakbang 6: Isalang ang mga pull request sa evaluation

`evaluate-agent.yml` ay may dalawang job.

**`offline-checks`** tumatakbo sa bawat pull request, kasama ang mga mula sa fork. Pinapatakbo nito ang mga test ng agent, bine-validate ang mga smoke case, tinitiyak na iisang agent target at kahit isang evaluator ang nasa depinisyon ng evaluation, at pumapalya kung walang laman ang dataset, may row na walang `query`, o may higit sa `MAX_ROWS` row. Wala itong ginagastos na token.

**`live-eval`** tumatakbo lang kapag totoo ang lahat ng sumusunod: ang variable ng repository na `AGENT_EVAL_ENABLED` ay `true`, galing sa parehong repository ang pull request, hindi ito draft, at hindi Dependabot ang gumawa nito. Walang nakakuhang secret o OIDC token ang mga pull request mula sa fork at Dependabot, kaya hindi sila kailanman umaabot dito. Ginagawa ng job ang sumusunod:

1. Ine-deploy ang code ng pull request bilang isang **pansamantalang agent** na pinangalanang `<agent>-pr<number>-<run id>`, sa pamamagitan ng pagbibigay sa serbisyo ng bagong pangalan sa kopya ng `azure.yaml`ng runner. Sinusubok ng bawat pull request ang sarili nitong code at hindi nito kailanman ginagalaw ang totoong agent.
2. Sinusubukan gamit ang smoke test ang pansamantalang agent. Pinatutunayan ng limang murang request na gumagana ang deployment bago gumastos ng mga token para sa hurado ang evaluation.
3. Inirerehistro ang evaluation gamit ang pangalang natatangi sa run, sinisimulan ito, at hinihintay:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Bumubuo ng **artifact ng ebidensiya** gamit ang `evals/evidence.jq`, nagsusulat ng talahanayan ng buod sa job, at pinapabagsak ang check kapag pumalya ang gate.
5. Palaging binubura ang evaluation at pansamantalang agent, kahit pumalya o nakansela:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Paano gumagana ang pass rate

`--fail-on "pass-rate=0.8"` hinahati ang bilang ng mga row na pumasa sa kabuuang bilang ng mga row. Ibinabawas sa resulta ang mga pumalya, nag-error at nilaktawang row, kaya kasing laki ng epekto ng isang maling sagot ang epekto ng isang sirang row.

Ginagamit ng depinisyon sa `evals/azure.eval.yaml` ang built-in na `builtin.relevance` evaluator, na nagbibigay ng markang 1 hanggang 5 sa bawat sagot. Pumapasa ang isang row kapag naabot ng marka nito ang threshold ng evaluator, na 3 maliban kung itatakda mo ang `initializationParameters.threshold`. Pinatunayan ng replay na sinusunod ang threshold ng bawat evaluator. Galing sa `MODEL_DEPLOYMENT`ang modelong hurado, kaya hindi kailangan ng run ng iba pang deployment.

Dalawang detalye ang kumain ng oras sa replay:

- **I-map ang tugon sa `{{sample.output_text}}`.** Ipinapadala ng default na mapping ang `sample.output_items`, na nagdudulot ng error sa mga row kung saan tinawag ng agent ang naka-host na MCP tool. Ibinabawas sa pass rate ang mga row na nag-error.
- **Gamitin ang pangalan ng evaluation, hindi ang ID nito, sa unang run.** `azd ai eval run start` nangangailangan ng `--eval <name>` at `--path`. Palaging gumagawa ng bagong evaluation group ang `create` ng bagong runner, kaya may sarili itong pangalan ang bawat run at binubura ito.

### Mga exit code

Sinasabi ng Learn na nag-e-exit ang command gamit ang 1 para sa paglabag sa kalidad at para sa pagkabigo sa operasyon. Sa replay, nag-exit ang azd 1.40.2 gamit ang `azure.ai.evaluations` 1.0.0-beta.2 gamit ang **2** kapag may paglabag sa kalidad at **1** kapag may error sa operasyon. Itinuturing ng workflow na pagkabigo ang anumang non-zero exit code, kaya hindi ito nakadepende sa pagkakaiba. Dapat ganoon din ang gawin ng sarili mong mga script.

### Ano ang laman ng ebidensiya

Taglay ng raw export ang buong sagot ng agent, link ng ulat, at pangalan ng user, kaya hindi ito ina-upload ng workflow. `evals/evidence.jq` mga pinapayagang item lamang ang kinokopya: mga setting ng gate, status at bilang ng mga run, paggamit ng token, at para sa bawat row, ang query, bersyon ng agent, evaluator, score, threshold, label, at dahilan ng judge na pinutol sa 300 character. Maaaring sumipi ang dahilan ng ilang salita mula sa sagot, kaya ituring na sensitibo ang artifact. Pinananatili ito sa loob ng 14 na araw. Tinatanggal ang mga raw file sa hakbang ng paglilinis.

### Patakbuhin mismo ang gate

Bago magtiwala sa CI, patakbuhin ang gate laban sa naka-deploy mong agent. `evals/azure.eval.yaml` mga target `dev-onboarding`.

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

Kunin ang `<run-id>` mula sa output ng `run start` ipasa ang exit code ng gate sa `--arg gate_exit`. `export.json` naglalaman ng buong sagot at link ng ulat, kaya hindi ito isinasama sa Git. Tanggalin ito kapag tapos ka na. Sa PowerShell, palitan ang `"$FOUNDRY_PROJECT_ENDPOINT"` ng `$env:FOUNDRY_PROJECT_ENDPOINT` at gamitin ang `cd lesson-13-agent-cicd\evals`.

### Mga alternatibo (Beta)

Inilalarawan din ng Learn ang `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), na kumukuha ng mga agent ID bilang `name:version`. Nasa **Beta**, ito, at hindi ito pinatakbo sa araling ito. Kung gagamitin mo ito, i-pin ito sa isang nasuring commit gaya ng iba pang action dito.

### Paalala tungkol sa Evals API

Nagpapakita ang OpenAI Python SDK ng abisong hindi na ginagamit ang Evals API ng OpenAI platform, at itatakda ang petsa ng pagsasara sa 30 Nobyembre 2026. Matagumpay pa ring tumakbo ang mga evaluation para sa araling ito noong 10 Disyembre 2026, at hindi binabanggit ng mga pahina ng Learn para sa `azd ai eval` at sa GitHub Action, na sinuri sa araw na iyon, ang paghinto sa paggamit nito. Ginagamit ng araling ito ang `azd ai eval`, ang paraang inilalarawan ng Learn para sa mga pipeline. Basahin muli ang mga pahina ng Learn sa [Mga pinagmulan](#sources) bago mo ito gamitin bilang batayan, at bantayan kung may pagbabago.

## Proteksyon sa branch

Protektahan ang `main` sa **Settings** > **Branches** (o ruleset):

- Atasan ang pull request bago mag-merge, at hingin ang pag-apruba ng Code Owners. Magdagdag ng `CODEOWNERS` entry para sa `.github/workflows/` para masuri ng mga may-ari ng pipeline ang mga pagbabago sa workflow.
- Atasan ang mga pagsusuring pang-status **Mga offline na pagsusuri** at **Suriin ang agent ng pull request**.
- Atasan na maging napapanahon ang mga branch bago mag-merge.
- Harangin ang force push at pagtanggal.

Ang kinakailangang job na **nilaktawan** ay nag-uulat ng `Success` at hindi humahadlang sa pag-merge. Dahil dito, nakakalusot sa live gate ang mga pull request mula sa fork, draft na pull request, at mga hindi naka-set na `AGENT_EVAL_ENABLED` Para sa mga kontribusyon mula sa fork, suriin ang pagbabago, pagkatapos ay i-push ang branch sa repository mo para magmula sa parehong repository ang pull request at mapatakbo nito ang gate. Ituring na nakapatay ang gate, hindi bilang pumasa, kung walang `AGENT_EVAL_ENABLED` .

## Pagkontrol sa gastos

| Paraan | Paano ito ginagamit ng mga template |
| --- | --- |
| Mga filter ng path | Tumatakbo lang ang dalawang workflow kapag nagbago ang agent, evaluation, smoke case, o workflow file. |
| Concurrency | Kinakansela ng evaluation ang mas lumang run ng parehong pull request. Sa halip, pumipila ang mga deploy job para hindi maputol sa kalagitnaan ang isang deployment. |
| Mga tuntunin sa paglaktaw | Hindi sinisimulan ng mga draft na pull request, pull request mula sa fork, at Dependabot pull request ang live job. |
| Isang switch | Nananatiling naka-off ang live job hangga't hindi `AGENT_EVAL_ENABLED` ay `true`. |
| Limitasyon sa bilang ng row | `MAX_ROWS` (25) bigo ang offline job bago gumamit ng anumang token. |
| Maliliit na dataset | Gumamit ang limang-row na evaluation ng humigit-kumulang 10 hanggang 12 libong judge token at tumagal nang 50 hanggang 75 segundo. |

Ibinibilang ang mga tawag sa judge sa quota na token-bawat-minuto ng deployment, kaya maaaring makakuha ng HTTP 429 ang dalawang pull request na sabay na nag-e-evaluate sa isang maliit na deployment. Gumamit ng hiwalay na deployment para sa CI kung mangyari ito. Kung mamatay ang runner bago ang hakbang ng paglilinis, maiiwan ang pansamantalang agent at evaluation. Paminsan-minsang linisin ang mga naiwan: pinapangalanan ang mga agent bilang `<agent>-pr<number>-<run id>`, at ang mga evaluation bilang `pr<number>-<run id>-<attempt>`. Hindi tinatanggal ng pagtanggal ng evaluation ang dataset na binasa nito: pagkatapos patakbuhin muli ang mga command sa araling ito, naroon pa rin sa project ang mga dataset na pinangalanang `eval-data-<timestamp>` na tumugma sa `evals/dataset.jsonl` , kaya linisin din ang mga iyon (tingnan ang [Paglilinis](#clean-up)). Huwag mag-iskedyul ng muling pagpapatakbo ng mga gate ng pull request. Ang tuloy-tuloy na evaluation ng production ay [Aralin 12](../lesson-12-production-monitoring/README.md).

## Mag-rollback

`rollback.md` ang runbook. Sa madaling salita: pagbabago sa routing ang rollback, hindi muling pag-deploy. I-pin ang endpoint sa huling maayos na bersyon gamit ang `azd ai agent endpoint update`, pagkatapos ay tiyakin kung aling bersyon ang sumasagot. Huwag magmadaling magtanggal ng sirang bersyon. Malinaw na sinasabi ng Learn na hindi rollback ang pagtanggal.

## Patibayin ang pipeline

| Gawain | Bakit |
| --- | --- |
| I-pin ang bawat action sa buong commit SHA nito, at ilagay ang bersyon sa panghuling komento | Nagbabago ang mga tag. Kapag nakompromiso ang isang tag, tatakbo ito sa pipeline mo gamit ang mga pahintulot mo. |
| Ipa-update sa Dependabot ang mga pin | Tingnan ang snippet sa ibaba. Magkasabay nitong ina-update ang SHA at ang komento. |
| Paganahin ang patakaran ng repository na nag-aatas ng buong-habang commit SHA para sa mga action | Dahil dito, tinatanggihan ng platform ang mga hindi naka-pin na action sa halip na umasa sa pagsusuri. |
| `permissions: {}` sa itaas, at pagkatapos ay bawat job | Walang makukuha ang isang job na hindi nito hiniling. `id-token: write` lumalabas lamang sa mga job na nag-sign in sa Azure. |
| `persist-credentials: false` sa checkout | Hindi naiiwan ang token ng job sa naka-checkout na repository. |
| Huwag kailanman gamitin ang `pull_request_target` kasama ng code mula sa pull request | Tumatakbo ito nang may mga secret. Ginagamit ng mga template na ito ang `pull_request`. |
| Huwag kailanman maglagay ng `${{ github.event.* }}` teksto sa loob ng `run:` | Nagiging shell code ang mga hindi pinagkakatiwalaang pamagat at pangalan ng branch. Ipasa ang mga ito sa pamamagitan ng `env:`. |
| Huwag ilimbag ang `azd env get-values` o ang raw na `azd ai agent show` output | May kasama itong mga ID at endpoint. Ilimbag lamang ang dalawang field na kailangan mo. |
| Panatilihing wala sa mga step `env:` block na hindi mo maitatago ang mga ID | Inililimbag ng GitHub sa itaas ng log ng isang step ang mga `env:` value nito, kaya ipinapasa ng mga template ang mga run ID sa pamamagitan ng mga file sa `$RUNNER_TEMP`. |
| Suriin ang mga pagbabago sa `.github/workflows/` sa pamamagitan ng Code Owners | Maaaring baguhin ng pull request mula sa parehong repository ang workflow na may access sa Azure. Ang `evaluation` pag-apruba sa environment ang pangalawang pananggalang. |

Binabasa lamang ng Dependabot ang mga workflow sa ilalim ng `.github/workflows/`, kaya kopyahin muna ang mga template. I-save ito bilang `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Pag-troubleshoot

| Sintomas | Dahilan | Solusyon |
| --- | --- | --- |
| `azure/login` bumibigo sa `AADSTS70021`, walang tumutugmang tala ng federated identity | Walang federated credential na tumutugma sa OIDC subject ng job. Gumagamit ng environment subject ang mga job na may `environment:` , at hindi gumagawa ng mga iyon ang `azd pipeline config` . | Magdagdag ng credential para sa `repo:<owner>/<repo>:environment:<name>` ([hakbang 3](#add-the-environment-credentials)). |
| `azure/login` hindi makakuha ng ID token | Walang `id-token: write`. | ang job. Idagdag lamang ang pahintulot sa job na iyon. |
| `azd deploy` o `azd ai agent delete` bumibigo dahil sa error ng awtorisasyon (karaniwang HTTP 403) | Walang Foundry User o Contributor role ang identity sa project. | Italaga ang parehong role sa antas ng project. |
| `azd ai agent show` bumibigo sa bagong azd environment | `show` binabasa ang mga value na `azd deploy` isinusulat sa azd environment, at wala pa ang mga iyon sa bagong runner. | Patakbuhin ang `show` pagkatapos ng `azd deploy` sa parehong job. `azd ai agent endpoint show` gumagana sa bagong environment. |
| `azd ai agent doctor` (nang walang `--local-only`) bumibigo sa **Aktibo ang mga naka-host na agent** | Hindi pa na-deploy ang agent sa project na iyon. | Patakbuhin ang `azd deploy`. Ginagamit lamang ng pipeline ang `--local-only` bago mag-deploy. |
| “Huminto kung may mas bagong commit na naidagdag” | Inaprubahan o muling pinatakbo mo ang mas lumang run. | Aprubahan ang pinakabagong run. Ang rollback ay muling pag-pin, hindi muling pagpapatakbo ([rollback.md](rollback.md)). |
| Bumibigo ang smoke case sa `contains_any` | Maaaring tunay na regression ito o nagbago ang pananalita. | Basahin ang tugon sa log ng job, patakbuhin ang parehong case mula sa laptop mo ([hakbang 2](#step-2-replay-the-smoke-cases)), pagkatapos ay ayusin ang mga tagubilin o palawakin ang mga salitang tinatanggap. |
| May `errored` row ang evaluation | Nagkakaroon ng error ang default na pagmamapa ng tugon sa mga row na may tool call. | Imapa ang `response` sa `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` bumibigo | Kailangan ang pangalan ng evaluation at `--path`. | sa unang run. Ipasa ang pangalan gaya ng ginagawa ng workflow. |
| Lumalabas ang hakbang ng gate na may exit code 2 | May paglabag sa kalidad (tingnan ang [Mga exit code](#exit-codes)). | Basahin ang talahanayan ng buod ng job, pagkatapos ay ayusin ang agent o ang threshold. |
| `azd ai eval` nagbibigay ng babala na hindi mabasa ang state ng extension | `delete` ay pinatakbo sa labas ng azd project. Walang masamang epekto ang babala. | Huwag pansinin ito. Tiyaking nawala na ang evaluation. |
| Nakakakuha ng HTTP 429 ang evaluation | Naubos na ang quota ng deployment ng judge. | Maghintay at patakbuhin muli, dagdagan ang quota, o gumamit ng hiwalay na deployment para sa CI. |
| “Walang test/test_*.py” na error | Walang unit test ang agent. | Magdagdag ng mga test. Walang nababantayang anuman ang pipeline kung walang test. |
| Mga naiwan na agent na pinangalanang `<agent>-pr<number>-<run id>` | Hindi tumakbo ang hakbang ng paglilinis. | Tanggalin ang mga ito sa Foundry portal. |

## Paglilinis

Kung gumawa ka ng tunay na pipeline para magsanay, alisin ang ginawa mo:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Tinatanggal ng unang command ang agent na inilalarawan ng `dev-onboarding` service sa `azure.yaml` , kasama ang lahat ng bersyon nito. Patakbuhin ito sa folder ng agent: hinahanap ng azd ang pangalan ng service sa `azure.yaml`, kaya tatanggihan nito ang pangalan ng agent na naiiba sa pangalan ng service. Idagdag ang `--version <number>` para magtanggal ng isang bersyon. `azd ai eval delete` Tinatanggal ng `eval-data-<timestamp>` ang evaluation at mga run nito, hindi ang dataset na binasa nito. Nananatili sa project ang mga dataset na pinangalanang `evals/dataset.jsonl` na ang mga row ay tumutugma sa iyong `azure.ai.dataset` , kaya ilista at tanggalin din ang mga iyon. Nagmumula sa hiwalay na Beta [extension ang mga command para sa dataset, at ipinapakita ng](../lesson-9-agent-optimizer/README.md#clean-up) Aralin 9 **kung paano ito i-install, ang mga command, at kung bakit dapat suriin ang mga row ng dataset bago magtanggal batay sa prefix nito. Pagkatapos, tanggalin ang mga environment sa** > **Settings** Environments `AGENT_EVAL_ENABLED` at ang variable, at alisin ang mga kinopyang workflow. Kapag tinanggal ang app registration, matatanggal din ang mga federated credential nito.

## Ano ang napatunayan

Sinuri noong 10 Disyembre 2026 gamit ang azd 1.40.2, `azure.ai.agents` 1.3.1 at `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Patakbuhin nang live** laban sa isang pansamantalang Microsoft Foundry project, sa pamamagitan ng manu-manong pagpapatakbo ng mga command na pinapatakbo ng mga workflow gamit ang developer identity:

- Pag-angkop sa `azure.yaml` ng Aralin 4 sa isang pansamantalang folder gamit ang `azd ai agent init --template`, pagkatapos ay `azd deploy --no-prompt`.
- Ang limang smoke case (5 sa 5 ang pumasa), kapwa sa pamamagitan ng runner script sa [Hakbang 2](#step-2-replay-the-smoke-cases) at bilang payak na request sa [`rollback.md`](rollback.md), sa bash at PowerShell.
- Pag-pin sa endpoint sa isang bersyon, pag-deploy ng bagong bersyon, pag-promote rito, pagsuri sa inihahatid na bersyon sa pamamagitan ng `agent_reference.version`, pag-rollback, at `azd ai agent delete --version`.
- Ang `.agentignore` pagbabago: inilalagay ng sariling `.agentignore`, `azd package` ng Aralin 4 ang `azure.yaml` sa code package. Nang hindi isinama ang `azure.yaml` , walang bagong bersyong nalikha nang baguhin ang selector ng bersyon at patakbuhin muli ang `azd deploy --no-prompt` .
- Ang evaluation gate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, at `delete`, kabilang ang filter ng ebidensya, threshold bawat evaluator, at mga exit code.
- Ang daloy na gumagawa ng pansamantalang agent para sa bawat pull request, kasama ang paglilinis.
- `azd ai agent doctor --local-only` (7 ang pumasa, 0 ang bumagsak, 8 ang nilaktawan).

**Sinuri nang offline:** `tests/test_agent_cicd.py` sinusuri ang parehong workflow at tinitingnan ang mga pin, pahintulot, trigger, smoke test, evaluation file, filter ng ebidensiya, at mga command at flag sa README na ito. `actionlint` Walang iniulat na anuman ang ShellCheck 1.7.12 para sa alinman sa mga template.

**Hindi pinatakbo:**

- Hindi pa nasusubukan ang pagpapatakbo ng workflow na naka-host sa GitHub, kaya hindi pa nasusubukan ang mga pag-apruba sa environment, pag-sign in sa OIDC mula sa isang runner, gawi ng concurrency habang naghihintay ng pag-apruba ang isang trabaho, at pag-upload ng artifact.
- `azd pipeline config` at `az ad app federated-credential create`. Mula sa help text at source code ng azd ang mga paglalarawan ng mga ito.
- Ang `microsoft/ai-agent-evals` Action.
- Ang pinakamababang hanay ng mga role sa Azure. Gumamit ang replay ng pagkakakilanlan ng developer.
- Kung inaalis din ng pagtanggal ng agent ang pagkakakilanlan nito bilang Entra agent.
- Magkahiwalay na staging at production project. Isang project ang ginamit ng replay para sa parehong stage.

## Mga Pinagmulan

- [Pag-set up ng CI/CD para sa mga naka-host na agent gamit ang Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (preview)
- [Pag-set up ng CI/CD para sa naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Paano magpatakbo ng evaluation sa GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (preview)
- [Magpatakbo ng mga evaluation ng agent gamit ang azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (preview)
- [Pangkalahatang-ideya ng extension ng mga evaluation sa Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [I-promote sa production ang mga naka-host na agent gamit ang Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Pamahalaan ang mga naka-host na agent](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Lifecycle ng pagbuo ng agent sa Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Mga naka-host na agent sa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Iskedyul ng pagretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Mag-authenticate sa Azure mula sa GitHub Actions gamit ang OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Tuklasin ang suporta ng Azure Developer CLI para sa CI/Mga pipeline ng CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Mga tala sa release ng azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Tungkol sa pagpapalakas ng seguridad gamit ang OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Pamamahala ng mga environment para sa deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Sanggunian sa ligtas na paggamit](https://docs.github.com/en/actions/reference/security/secure-use)
- [Panatilihing napapanahon ang iyong mga action gamit ang Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Paggamit ng mga kondisyon para kontrolin ang pagpapatakbo ng trabaho](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) at [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Mga susunod na hakbang

- Subaybayan ang agent pagkatapos ng release: [Aralin 12: pagsubaybay sa production](../lesson-12-production-monitoring/README.md).
- Pagandahin ang agent batay sa mga trace nito bago ang susunod na release: [Aralin 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Magpatakbo ng naka-iskedyul na gawain para sa iyong agent: [Aralin 10: mga routine](../lesson-10-routines/README.md).
- Bigyan ng memorya at mga kasanayan ang agent: [Aralin 14: memorya at mga kasanayan](../lesson-14-memory-and-skills/README.md).
- Balikan ang mismong deployment: [Aralin 4](../lesson-4-agentdeployment/README.md) at [Aralin 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->