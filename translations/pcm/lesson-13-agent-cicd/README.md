# Lesson 13: Release agents with CI/CD

For Lessons 4 and 5, you deploy the Developer Onboarding agent by hand wit `azd deploy`. Dat one dey work for first release. E no dey work for the tenth one: nobody go remember which version dey live, nobody go run the checks again, and one bad prompt change fit reach users before anybody read am.

For dis lesson, you go put pipeline around the same agent. Dem go check every pull request. Dem go build, test, deploy to staging, run smoke test, and promote every merge to production only after person approve am. You go get two GitHub Actions workflows wey you fit copy straight, one smoke-test file wey you fit run again for your laptop, small evaluation, and rollback runbook.

> **Status:** checked 10 December 2026. The `azd ai eval` command (extension `azure.ai.evaluations` 1.0.0-beta.2) and the `microsoft/ai-agent-evals` GitHub Action dey **Beta**, and some parts of the Learn CI/CD guidance for hosted agents get label say **(preview)**. Commands and output fit change. Dem list the Learn pages for [Sources](#sources).

> **Wetin dem validate:** the offline tests for `tests/test_agent_cicd.py` and `actionlint` check both workflow templates. Dem run the workflow commands by hand against one temporary Microsoft Foundry project wit azd 1.40.2 and `azure.ai.agents` 1.3.1. **Dem no run any GitHub-hosted workflow, and dem no run `azd pipeline config` dem no run am.** Full list dey for [Wetin dem validate](#what-is-validated).

## Wetin you go learn

After dis lesson, you go fit:

- Explain how to deliver agent different from how to deliver ordinary app.
- Set password-free GitHub-to-Azure sign-in wit (OIDC), and know exactly wetin `azd pipeline config` dey create.
- Make pull requests pass only if evaluation pass rate reach the required level wit `azd ai eval`.
- Deploy to staging, run smoke test, and promote to production only after approval, without sending traffic to version wey nobody test.
- Roll back by pointing the endpoint to version wey you know say good.
- Make the pipeline cheap, safe for pull requests from forks, and strong against supply-chain attacks.

## Wetin you need before you start

| You need | Why |
| --- | --- |
| The Lesson 4 hosted agent, wey you don deploy at least once | The pipeline go deploy `lesson-4-agentdeployment/hosted-agent`. |
| [Lesson 3](../lesson-3-agent-evals/README.md) (evaluations) | The gate dey reuse the idea of evaluators scored by judge. |
| One GitHub repository wey you fit administer, with environments | Environments dey hold approvals and variables for each stage. For GitHub Free plan, environments dey available only for public repositories. |
| Azure Developer CLI (`azd`) 1.40.2 or newer | The templates lock am to 1.40.2. |
| The `azure.ai.agents` extension (1.3.1) | Install am wit `azd extension install azure.ai.agents --version 1.3.1`. |
| The `azure.ai.evaluations` extension (**Beta**, 1.0.0-beta.2) | Install am wit `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. The `microsoft.foundry` extension package no come wit am, so install am by yourself. |
| Python 3.13 | The Lesson 4 agent tests dey run on 3.13 for CI. |
| GitHub CLI (`gh`) | E dey set variables and check action pins. |
| `jq` and `yq` (optional) | Run the workflow steps again for your own machine. The templates use the copies wey don already dey for GitHub-hosted runners. |
| Permission to create Microsoft Entra app registration and assign roles for the Foundry project | OIDC need identity for the pipeline. Ask administrator if you no fit create am. |

The templates dey read the model deployment name from the `MODEL_DEPLOYMENT` variable, and the course dey use `gpt-5.1` for chat and for evaluation judge. Dem dey retire models according to published schedule, so check the [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) before you choose deployment for pipeline wey go run for plenty months.

## How agent delivery different from app delivery

Agent pipeline get the same stages like any other one: build, test, deploy, release. Wetin change na wetin each stage fit promise.

| Concern | Ordinary app pipeline | Agent pipeline |
| --- | --- | --- |
| Wetin passing test mean | Same input, same output. You dey check say dem equal. | The same prompt dey get different wording every time. **Smoke cases** dey check loose, case-insensitive parts of the text to show say the agent dey alive and dey stay within its role. One **evaluation** dey score quality: judge model dey rate answers on dataset, and the gate na pass rate, no be say "everything green". |
| Wetin fit change without commit | Almost nothing: dependencies dey locked. | The model deployment (versions dey retire, quota dey move), tool endpoints, and vector store contents. The same commit fit behave different next week, so run checks on schedule too ([Lesson 12](../lesson-12-production-monitoring/README.md)). |
| Deploy versus release | The deploy na the release. | `azd deploy` dey create new, unchangeable agent **version**. The agent endpoint dey serve the newest version unless you pin one. To release am, na routing change, so pin production first. |
| Rollback | Deploy the old build again. | Point the endpoint to older version. Versions go stay until you delete dem, and dem no dey reuse version numbers. |
| Identities | One deployment identity. | The pipeline identity dey deploy. Each agent get its own identity to call models and tools while e dey run. Give each one only the roles wey e need. |
| Environments | Most times na one app with different slots. | Learn dey recommend one Foundry project for each environment. |
| Cost of one test run | CPU minutes. | Model tokens too. One evaluation with five rows use about 10 to 12 thousand judge tokens, and take about one minute when dem run am again for this lesson. |

## Wetin dey inside dis lesson

| Path | Wetin e be |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push to `main`: build and test, deploy to staging, run smoke test, then promote to production after approval. |
| `workflows/evaluate-agent.yml` | Pull request gate: offline checks for everybody, and live evaluation for pull requests from the same repository. |
| `smoke-cases.json` | Five smoke cases wey you fit run again, with the same format wey the course smoke workflow dey use. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | The evaluation definition and its dataset with five rows. |
| `evals/evidence.jq` | E dey build evidence artifact from allowlist, so agent answers no go comot the run. |
| `rollback.md` | The rollback runbook. |

The workflows dey inside dis folder, no be inside `.github/workflows/`, so dem no go run for the course repository. Copy dem into your own repository to use dem ([step 5](#step-5-copy-and-adapt-the-templates)).

## The pipeline at a glance

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Where | Wetin go stop the pipeline |
| --- | --- | --- |
| Unit tests | `build-test`, `offline-checks` | Any agent test fail, or the agent no get tests. |
| `azd ai agent doctor --local-only` | `build-test` | The project definition or packaging files no work. No Azure sign-in needed. |
| Smoke cases | `deploy-staging`, `promote-production` | One deployed version no answer, or e comot from its role. |
| Evaluation pass rate | `live-eval` | Less than 80 percent of the rows pass. |
| Environment approval | `evaluation`, `production` | One required reviewer never approve am. |
| Served-version check | `promote-production` | The endpoint no dey serve the version wey you just promote. |

## Step 1: Run the checks for your machine

Run the same things wey the `build-test` job dey run, so red pipeline no go catch you by surprise.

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

Then run the offline project check. E no need sign-in: placeholder values dey stand in for the Foundry project.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

The command go exit with 0 when at least one check pass and no check fail, 1 when any check fail, and 2 when every check skip. `azd env new` dey make the new environment become the default one, so when you finish, delete the `.azure/offline` folder and run `azd env select <your-environment>` to return to your own one.

## Step 2: Run the smoke cases again

`smoke-cases.json` get the same format as the file wey the course smoke workflow dey use. Each case dey send prompt to the agent Responses endpoint and check the reply:

| Assertion | Meaning |
| --- | --- |
| `status` | The HTTP status must match. |
| `contains_any` | At least one of the words must show up. |
| `contains_all` | Every word must show up. |
| `contains_none` | None of the words fit show up. |

Matching no dey mind uppercase or lowercase, so e fit handle when the agent use different words for the answer. `save_response_id_as` and `use_previous_response_id` dey chain two turns, na so `threading-turn-2` dey check say the agent remember wetin you talk.

Make smoke cases few and cheap. Dem show say the agent dey alive and dey stay within its role. The evaluation dey judge quality.

The pipeline dey run these cases wit the `JFolberth/ai-smoketest` action. You fit run the same runner script, pinned to the same commit, from your laptop. First deploy the agent and read the version wey e create:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

The `show` output get IDs inside, so read only the fields wey you need: `name`, `version` and `status`.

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

Replace `--agent-version 1` with the version wey dem `show` report. Leave out the flag to test the version wey the endpoint dey serve. Set `FOUNDRY_PROJECT_ENDPOINT` to `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Delete `smoke-tests.py` when you finish. Na downloaded copy, e no dey inside the lesson.

## Step 3: Make GitHub sign in to Azure without secret

OpenID Connect (OIDC) dey allow workflow exchange short-lived GitHub token for Azure token. You no store any password. Azure dey trust one **federated credential** wey dey talk say: tokens from dis repository, with dis subject, fit act as dis app. The `azure/login` action dey do the exchange. `azd config set auth.useAzCliAuth true` Then e dey make azd use that Azure CLI session again.

You get two ways to create the identity:

| | `azd pipeline config` | Manual (portal or `az`) |
| --- | --- | --- |
| Effort | One interactive command. | More steps. |
| Roles | By default e dey give Contributor and User Access Administrator roles. `--principal-role` dey change the roles. | You dey give the roles wey Learn list: **Foundry User** and **Contributor** for the Foundry project. |
| Federated credentials | Only branch and pull request subjects. | One for each subject wey you use, environments join. |
| Variables | E dey write repository variables. | Na you go write dem. |
| Good for | Learning inside sandbox subscription. | Shared and production subscriptions. |

### Wetin `azd pipeline config` dey

`azd pipeline config` na interactive. E no fit run wit `--no-prompt`, even when azd dey turn on no-prompt mode by itself for CI. Because e dey change your tenant, dis lesson **no** run am. The command help and azd 1.40.2 source na where the description below come from.

```bash
azd pipeline config
```

The command dey:

1. Create, or reuse (`--principal-id`, `--principal-name`), Microsoft Entra app registration and service principal.
2. E dey assign roles to am. By default, na Contributor and User Access Administrator for your subscription, wey pass wetin deployment pipeline need by far.
3. E dey add federated credentials with issuer `https://token.actions.githubusercontent.com` and audience `api://AzureADTokenExchange`. The subjects na `repo:<owner>/<repo>:pull_request`, your current branch, and `main`.
4. Set repository **variables**, no be secrets: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` and `AZURE_CLIENT_ID`. These IDs no be credentials. Secrets dey come only from `pipeline.secrets` inside `azure.yaml`.
5. E dey add starter `.github/workflows/azure-dev.yml` when your repository no get one. E no pin the version and e get top-level `id-token: write`, so use the templates for dis lesson instead.

E **no** create federated credentials for GitHub environments. If you use older azd and your Bicep or Terraform parameters get quotes, backslashes or newlines, run am again after you upgrade to azd 1.40.2, because the release change how those values dey stored (check the release notes for [Sources](#sources)).

No use `--auth-type client-credentials` for this pipeline. E dey create secret wey go last long, na exactly wetin OIDC dey avoid.

### Add the environment credentials

Job wey declare `environment:` go get OIDC subject `repo:<owner>/<repo>:environment:<name>`. Each of the three environments for the templates need im own federated credential:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Save am as `credential-production.json`, then repeat am for the other two with their own name and subject. We no run this step for the lesson:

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

Then give the identity the roles wey Learn list for code deployment, **Foundry User** and **Contributor**, for the target Foundry project. Limit the assignment to the project, no be the subscription. Container deployments need extra Azure Container Registry roles. Use separate Foundry project, and if possible, separate identity, for production.

## Step 4: Create the environments and variables

Create the environments for **Settings** > **Environments**:

| Environment | Used by | Protection |
| --- | --- | --- |
| `evaluation` | The pull request live evaluation | Required reviewers. Pull request wey come from the same repository fit edit the workflow file, so na this approval dey stop code wey nobody review from reaching Azure. |
| `staging` | Deploy to staging | Deployment branches: `main` only. |
| `production` | Promote to production | Required reviewers (up to six), **Prevent self-review**, deployment branches: `main` only. |

Job `environment:` dey decide which environment variables and secrets e go read, and environment secrets fit reach job only after e pass approval. Na why the templates dey read Foundry values from each environment. The one exception na `AGENT_EVAL_ENABLED`: the `live-eval` job `if:` dey check am before e know the environment, so that switch must be **repository** variable.

Add these variables to **each** environment, with the values for that environment. Use `gh variable set` or the settings page:

| Name | Value |
| --- | --- |
| `AZURE_CLIENT_ID` | The app registration application (client) id. |
| `AZURE_TENANT_ID` | Your Entra tenant id. |
| `AZURE_SUBSCRIPTION_ID` | The subscription wey hold the Foundry project. |
| `AZURE_LOCATION` | The project region, for example `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | The project Azure resource id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | The model deployment name for that project, for example `gpt-5.1`. |
| `VECTOR_STORE_ID` | The vector store wey the Lesson 4 agent dey search. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Then turn on the live evaluation. E go dey off until you set this repository variable:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets or variables?

| Value | Store am as | Why |
| --- | --- | --- |
| Client, tenant and subscription ids | Variable (or environment secret if na wetin your organization prefer) | Dem dey identify the identity. Dem no be credentials: the federated credential subject dey decide who fit sign in. The templates dey read `secrets.X || vars.X`, so any of the two go work. |
| Foundry endpoint, project id, model name | Variable | Configuration. |
| Passwords, keys, client secrets | No place. | OIDC dey remove dem. If you add any one, store am as environment secret and no ever print am. |

## Step 5: Copy and adapt the templates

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

Change these things before you push:

| Where | Wetin |
| --- | --- |
| `env:` for the top of each file | `AGENT_DIR`, `SERVICE` (the service name for `azure.yaml`), `SMOKE_CASES`, and the pinned versions. |
| `paths:` filters | Filters no fit read `env`, so change the literal paths too. |
| `PASS_RATE`, `MAX_ROWS` | The gate threshold and dataset size cap for `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` and your own dataset. |

Every action for the templates get pin to full commit SHA, with the version for trailing comment. Check every pin by yourself. The command go print the commit wey the tag point to:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

For `actions/checkout` at `v7.0.1` e print `3d3c42e5aac5ba805825da76410c181273ba90b1`, the value for the templates.

## How the deploy workflow dey work

`deploy-hosted-agent.yml` dey run when person push changes to `main` wey change the agent, the smoke cases or the workflow, and when person start am manually. The top-level `permissions` empty. Each job dey ask only for wetin e need, and na only the two deploy jobs get `id-token: write`.

### Build and test

`build-test` no get access to Azure. E dey install the agent dependencies, run the unit tests (and fail if no test dey, because pipeline wey no get tests no dey gate anything), validate `smoke-cases.json` with `jq`, then run `azd ai agent doctor --local-only` with placeholder values.

### Deploy to staging

`deploy-staging` dey run for the `staging` environment, one at a time (`cancel-in-progress: false`, so newer run go wait instead of cutting deployment for middle). E go sign in with OIDC, then:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` dey run for fresh runner, so the workflow set every value wey the agent `azure.yaml` need: the tenant, project endpoint and id, model deployment, and vector store. The workflow dey write the `show` output to file under `$RUNNER_TEMP` and print only the version and status. The status must be `active`. Then the smoke cases go run against exactly that version.

Before e deploy, the workflow dey make sure say `azure.yaml` dey listed for the agent `.agentignore`. azd dey package `azure.yaml` together with the code unless you exclude am, and the production job dey edit `azure.yaml` for the runner workspace. If you no exclude am, routing change go change the package and create new version.

### Promote to production

`promote-production` go wait for reviewer. Reviewer fit approve hours after the push, so the job start with check: if `main` get newer commit pass the one wey this run build, e go stop. Approve the newer run instead. Then:

1. **Find the version wey production dey serve now.** Fresh runner no get azd state for the agent, so the job dey ask Foundry REST API which version the endpoint dey serve. 404 mean say na the first release be this.
2. **Pin production to that version.** The endpoint dey follow the newest version unless version selector talk otherwise, and `azd deploy` dey apply the selector for `azure.yaml`. So the job dey write 100 percent rule for the current version inside `azure.yaml`, then run `azd ai agent endpoint update "$SERVICE" --force --no-prompt` and check the result with `azd ai agent endpoint show "$SERVICE" -o json`. E no create new version.
3. **Deploy the candidate.** `azd deploy --no-prompt` dey create the new version. Production still dey serve the pinned one.
4. **Smoke test the candidate** through session wey pin to a version. Pinned session go stay on the candidate while im compute dey run. After idle timeout (15 minutes by default) e go continue with the endpoint version.
5. **Promote.** Write 100 percent rule for the candidate and run `endpoint update` again.
6. **Verify.** New request wey no get session must come back from the version wey dem promote. The response dey report am for `agent_reference.version`.
7. **Smoke test again as clients dey see am**, without version.
8. **Undo if e fail.** If any step after the promotion fail, the job go pin the previous version again. E no ever delete the candidate. Check [rollback.md](rollback.md).

Three details matter, and the replay for this lesson see each one:

- The selector na literal. azd no dey expand `${VAR}` inside `agentEndpoint`, so the job dey edit the file for the runner workspace. Nobody dey commit the edit.
- The selector dey accept one rule at 100 percent. Dem reject split with two rules with HTTP 400, so the templates dey route all traffic to one version.
- Dem no fit gate the first release. Nothing dey to pin, and the default selector dey serve the newest version. The approval and staging smoke test still dey protect am.

## Step 6: Gate pull requests with evaluation

`evaluate-agent.yml` get two jobs.

**`offline-checks`** dey run for every pull request, including forks. E dey run the agent tests, validate the smoke cases, check say the evaluation definition get one agent target and at least one evaluator, and fail if dataset empty, get row wey no get `query`, or get more than `MAX_ROWS` rows. E no dey use any token.

**`live-eval`** dey run only when all these things true: the repository variable `AGENT_EVAL_ENABLED` set to `true`, the pull request come from the same repository, e no be draft, and Dependabot no be the author. Fork and Dependabot pull requests no get secrets or OIDC token, so dem no go reach am. The job:

1. Deploy the pull request code as **temporary agent** wey dem name `<agent>-pr<number>-<run id>`, by giving the service new name inside the runner copy of `azure.yaml`. Every pull request dey test im own code and no ever touch the real agent.
2. Smoke test the temporary agent. Five cheap requests dey prove say the deployment dey work before the evaluation use judge tokens.
3. Register the evaluation with name wey unique to the run, start am, and wait:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Build **evidence** artifact with `evals/evidence.jq`, write summary table for the job, and fail the check if the gate fail.
5. Always, even if e fail or dem cancel am, delete the evaluation and temporary agent:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### How the pass rate dey work

`--fail-on "pass-rate=0.8"` dey divide the rows wey pass by the total number of rows. Failed, errored and skipped rows all count against the run, so one broken row cost as much as one wrong answer.

The definition for `evals/azure.eval.yaml` dey use the built-in `builtin.relevance` evaluator, wey dey score each answer from 1 to 5. Row pass when im score reach the evaluator threshold, wey be 3 unless you set `initializationParameters.threshold`. The replay confirm say e dey honor per-evaluator threshold. The judge model come from `MODEL_DEPLOYMENT`, so the run no need any other deployment.

Two details waste time for the replay:

- **Map the response to `{{sample.output_text}}`.** The default mapping dey send `sample.output_items`, wey dey error for rows where the agent call the hosted MCP tool. Errored rows dey count against the pass rate.
- **Use the evaluation name, no be im id, for the first run.** `azd ai eval run start` need `--eval <name>` and `--path`. Fresh runner `create` dey always create new evaluation group, na why each run get im own name and delete am.

### Exit codes

Learn talk say the command go exit with 1 for quality breach and operational failure. For the replay, azd 1.40.2 with `azure.ai.evaluations` 1.0.0-beta.2 exit with **2** for quality breach and **1** for operational error. The workflow dey treat any non-zero exit code as failure, so e no depend on the difference. Make your own scripts do the same.

### Wetin the evidence get

Raw export get all the agent answers, one report link and one user name, so the workflow no dey upload am. `evals/evidence.jq` e copy only wetin dey allowlist: gate settings, run status and counts, token usage, and for each row, the query, agent version, evaluator, score, threshold, label and judge reason wey dem cut to 300 characters. The reason fit quote small words from the answer, so treat the artifact like sensitive thing. Dem keep am for 14 days. Dem delete the raw files for cleanup step.

### Run the gate by yourself

Before you trust CI, run the gate against the agent wey you don deploy. `evals/azure.eval.yaml` targets `dev-onboarding`.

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

Take `<run-id>` from the `run start` output. Pass the gate exit code give `--arg gate_exit`. `export.json` get full answers and one report link, so Git ignore am. Delete am when you don finish. For PowerShell, replace `"$FOUNDRY_PROJECT_ENDPOINT"` with `$env:FOUNDRY_PROJECT_ENDPOINT` and use `cd lesson-13-agent-cicd\evals`.

### Other options (Beta)

Learn still describe the `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), wey dey take agent ids as `name:version`. E dey **Beta**, na tag wey fit change, and dem no run am for this lesson. If you use am, pin am to one commit wey dem don review, like every other action for here.

### Small note about Evals API

The OpenAI Python SDK dey show notice say OpenAI platform Evals API don dey deprecated, and e go shut down on 30 November 2026. The evaluation runs for this lesson still work well on 10 December 2026, and the Learn pages for `azd ai eval` and the GitHub Action, wey dem check that day, no mention the deprecation. This lesson dey use `azd ai eval`, na the way wey Learn document for pipelines. Read the Learn pages again for [Sources](#sources) before you build on top am, and watch out for any change.

## Branch protection

Protect `main` for **Settings** > **Branches** (or one ruleset):

- Make pull request approval compulsory before merge, and make Code Owners approval compulsory. Add one `CODEOWNERS` entry for `.github/workflows/` so people wey own the pipeline go need review workflow changes.
- Make the status checks compulsory **Offline checks** and **Evaluate the pull request agent**.
- Make branches up to date before merge compulsory.
- Block force pushes and deletions.

One required job wey **dem skip** go show `Success` and e no go block the merge. Na so pull requests from forks, draft pull requests and pull requests wey no set `AGENT_EVAL_ENABLED` fit pass the live gate. For contributions from forks, review the change, then push the branch go your repository so the pull request come from the same repository and run the gate. Treat missing `AGENT_EVAL_ENABLED` like gate wey dem switch off, no be one wey pass.

## Control cost

| Method | How the templates dey use am |
| --- | --- |
| Path filters | Both workflows go run only when agent, evaluation, smoke cases or workflow file change. |
| Concurrency | The evaluation go cancel older run for the same pull request. Deploy jobs go queue instead, so deployment no go stop halfway. |
| Skip rules | Draft pull requests, fork pull requests and Dependabot pull requests no dey start the live job. |
| One switch | The live job go remain off until `AGENT_EVAL_ENABLED` na `true`. |
| Row limit | `MAX_ROWS` (25) go fail the offline job before dem spend any tokens. |
| Small datasets | One evaluation with five rows use about 10 to 12 thousand judge tokens and take 50 to 75 seconds. |

Judge calls dey count for the deployment tokens-per-minute limit, so two pull requests wey dey do evaluation at once fit get HTTP 429 on small deployment. If that one happen, use another deployment for CI. If runner die before cleanup step, the temporary agent and evaluation go remain. Check for old ones once in a while: agent names na `<agent>-pr<number>-<run id>`, evaluation names `pr<number>-<run id>-<attempt>`. If you delete evaluation, e no go delete the dataset wey e read: after dem run this lesson commands again, datasets wey dem name `eval-data-<timestamp>` and wey rows match `evals/dataset.jsonl` still dey inside the project, so check and delete those ones too (see [Clean up](#clean-up)). No dey run pull request gates on schedule. Continuous evaluation for production na [Lesson 12](../lesson-12-production-monitoring/README.md).

## Roll back

`rollback.md` na the runbook. Short version be say: rollback na routing change, no be redeploy. Pin the endpoint to the last good version with `azd ai agent endpoint update`, then check which version dey answer. No rush delete the bad version. Learn talk am clear say deletion no be rollback.

## Make the pipeline more secure

| Practice | Why |
| --- | --- |
| Pin every action to full commit SHA, and put the version inside comment for the end | Tags fit change. If tag don compromise, e go run for your pipeline with your permissions. |
| Make Dependabot update the pins | Check the snippet down here. E dey update SHA and comment together. |
| Turn on the repository policy wey require full-length commit SHAs for actions | Then the platform go reject action wey no get pin, instead of depending on review. |
| `permissions: {}` for top, then for each job | Job no go get anything wey e no ask for. `id-token: write` go show only for jobs wey sign in to Azure. |
| `persist-credentials: false` for checkout | The job token no go stay for the repository wey dem check out. |
| No ever use `pull_request_target` with code from the pull request | E dey run with secrets. These templates dey use `pull_request`. |
| No ever put `${{ github.event.* }}` text inside `run:` | Titles and branch names wey no trusted fit turn to shell code. Pass dem through `env:`. |
| No print `azd env get-values` or raw `azd ai agent show` output | Dem include ids and endpoints. Print only the two fields wey you need. |
| Keep ids out of step `env:` blocks wey you no fit hide | GitHub dey print the step `env:` values for the top of its log, so the templates dey pass run ids through files inside `$RUNNER_TEMP`. |
| Review changes to `.github/workflows/` through Code Owners | Pull request from the same repository fit edit the workflow wey dey get Azure access. The `evaluation` environment approval na the second control. |

Dependabot dey only read workflows inside `.github/workflows/`, so copy the templates first. Save this as `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## How to fix problems

| Wetin you see | Wetin cause am | How to fix am |
| --- | --- | --- |
| `azure/login` no work and show `AADSTS70021`, no matching federated identity record | The job OIDC subject no get federated credential. Jobs wey get `environment:` dey use environment subject, and `azd pipeline config` no dey create those ones. | Add credential for `repo:<owner>/<repo>:environment:<name>` ([step 3](#add-the-environment-credentials)). |
| `azure/login` no fit get ID token | The job no get `id-token: write`. | Add the permission to that job only. |
| `azd deploy` or `azd ai agent delete` no work and show authorization error (usually HTTP 403) | The identity no get Foundry User or Contributor role for the project. | Give both roles at the project scope. |
| `azd ai agent show` no work for fresh azd environment | `show` dey read values wey `azd deploy` dey write to azd environment, and fresh runner no get dem yet. | Run `show` after `azd deploy` for the same job. `azd ai agent endpoint show` dey work for fresh environment. |
| `azd ai agent doctor` (without `--local-only`) no work for **Hosted agents dey active** | Dem never deploy the agent to that project yet. | Run `azd deploy`. The pipeline dey only use `--local-only` before e deploy. |
| "Stop if newer commit don land" | You approve or run older one again. | Approve the newest run. Rollback mean pin am again, no be run am again ([rollback.md](rollback.md)). |
| One smoke case no pass for `contains_any` | Either real regression happen or the wording change small. | Read the reply for the job log, run the same case from your laptop ([step 2](#step-2-replay-the-smoke-cases)), then fix the instructions or make the words wey fit pass wider. |
| The evaluation get `errored` rows | The default response mapping dey return errors for tool-call rows. | Map `response` to `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` no work | The first run need the evaluation name and `--path`. | Pass the name, the same way the workflow dey do am. |
| The gate step stop with exit code 2 | Quality problem (see [Exit codes](#exit-codes)). | Read the job summary table, then fix the agent or threshold. |
| `azd ai eval` show warning say e no fit read extension state | `delete` run outside azd project. The warning no cause problem. | Ignore am. Check say dem don remove the evaluation. |
| The evaluation get HTTP 429 | The judge deployment quota don finish. | Wait and run again, increase the quota, or use another deployment for CI. |
| "No tests/test_*.py" error | The agent no get unit tests. | Add tests. Pipeline wey no get tests no dey check anything. |
| Agent wey remain, with names like `<agent>-pr<number>-<run id>` | The cleanup step no run. | Delete dem for Foundry portal. |

## Clean up

If you build real pipeline for practice, remove wetin you create:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

The first command dey delete the agent wey the `dev-onboarding` service for `azure.yaml` describe, together with all its versions. Run am inside agent folder: azd dey find service name inside `azure.yaml`, so e go reject agent name wey no match service name. Add `--version <number>` to delete one version. `azd ai eval delete` dey remove evaluation and its runs, but e no remove the dataset wey e read. Datasets wey dem name `eval-data-<timestamp>` and wey rows match your `evals/dataset.jsonl` go remain inside project, so list and delete dem too. The dataset commands dey come from separate Beta `azure.ai.dataset` extension, and [Lesson 9](../lesson-9-agent-optimizer/README.md#clean-up) show how to install am, the commands, and why you suppose check the dataset rows before you delete am by prefix. Then delete the environments inside **Settings** > **Environments** and the `AGENT_EVAL_ENABLED` variable, and remove the workflows wey you copy. If you delete the app registration, e go remove its federated credentials.

## Wetin dem check

Dem check am on 10 December 2026 with azd 1.40.2, `azure.ai.agents` 1.3.1 and `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Run am live** against one throwaway Microsoft Foundry project, by running the same commands wey workflows dey run, by hand, with developer identity:

- Use the Lesson 4 `azure.yaml` inside one scratch folder with `azd ai agent init --template`, then `azd deploy --no-prompt`.
- The five smoke cases (5 of 5 pass), both through runner script inside [Step 2](#step-2-replay-the-smoke-cases) and as normal request inside [`rollback.md`](rollback.md), for bash and PowerShell.
- Pin endpoint to one version, deploy new version, promote am, check the version dey serve through `agent_reference.version`, roll back, and `azd ai agent delete --version`.
- The `.agentignore` change: with Lesson 4 own `.agentignore`, `azd package` put `azure.yaml` inside the code package. With `azure.yaml` removed, changing the version selector and running `azd deploy --no-prompt` again no create new version.
- The evaluation gate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, and `delete`, including evidence filter, threshold for each evaluator, and exit codes.
- The flow wey create one temporary agent for each pull request, and clean am up.
- `azd ai agent doctor --local-only` (7 pass, 0 fail, 8 skip).

**Dem check am offline:** `tests/test_agent_cicd.py` e parse both workflows and check the pins, permissions, triggers, the smoke cases, the evaluation files, the evidence filter, and the commands and flags wey dey this README. `actionlint` 1.7.12 with ShellCheck no report anything for either template.

**Dem no run am:**

- A GitHub-hosted workflow run, so dem no test environment approvals, OIDC sign-in from a runner, concurrency behavior while job dey wait for approval, and artifact upload.
- `azd pipeline config` and `az ad app federated-credential create`. Their descriptions come from the help text and the azd source.
- Di `microsoft/ai-agent-evals` Action.
- The minimum set of Azure roles. Dem use developer identity for the replay.
- Whether deleting an agent also removes its Entra agent identity.
- Separate staging and production projects. Dem use one project for both stages for the replay.

## Sources

- [Set up CI/CD for hosted agents with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (preview)
- [Set up CI/CD for one hosted agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [How to run evaluation inside GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (preview)
- [Run agent evaluations with the azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (preview)
- [Overview of the Microsoft Foundry evaluations extension](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promote hosted agents go production with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Manage hosted agents](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agent development lifecycle for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hosted agents for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Authenticate to Azure from GitHub Actions with OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explore Azure Developer CLI support for CI/CD pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 release notes](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [About security hardening with OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Manage environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [Keep your actions up to date with Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Use conditions to control job execution](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) and [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Next steps

- Watch the agent after release: [Lesson 12: production monitoring](../lesson-12-production-monitoring/README.md).
- Improve the agent from its traces before the next release: [Lesson 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Run scheduled work against your agent: [Lesson 10: routines](../lesson-10-routines/README.md).
- Give the agent memory and skills: [Lesson 14: memory and skills](../lesson-14-memory-and-skills/README.md).
- Go over the deployment itself again: [Lesson 4](../lesson-4-agentdeployment/README.md) and [Lesson 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->