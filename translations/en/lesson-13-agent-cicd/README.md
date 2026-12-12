# Lesson 13: Ship agents with CI/CD

In Lessons 4 and 5 you deployed the Developer Onboarding agent by hand with `azd deploy`. That works for a first release. It does not work for the tenth: nobody remembers which version is live, nobody re-runs the checks, and a bad prompt change reaches users before anyone reads it.

In this lesson you put a pipeline around the same agent. Every pull request is evaluated. Every merge is built, tested, deployed to staging, smoke tested, and promoted to production only after a person approves it. You get two copy-ready GitHub Actions workflows, a smoke-test file you can replay on your laptop, a small evaluation, and a rollback runbook.

> **Status:** checked 10 December 2026. The `azd ai eval` command (extension `azure.ai.evaluations` 1.0.0-beta.2) and the `microsoft/ai-agent-evals` GitHub Action are **Beta**, and parts of the Learn CI/CD guidance for hosted agents are marked **(preview)**. Commands and output can change. The Learn pages are listed in [Sources](#sources).

> **What is validated:** the offline tests in `tests/test_agent_cicd.py` and `actionlint` check both workflow templates. The commands the workflows run were replayed by hand against a throwaway Microsoft Foundry project with azd 1.40.2 and `azure.ai.agents` 1.3.1. **No GitHub-hosted workflow run was made, and `azd pipeline config` was not run.** The full list is in [What is validated](#what-is-validated).

## Learning objectives

After this lesson you can:

- Explain how delivering an agent differs from delivering an ordinary app.
- Set up passwordless GitHub-to-Azure sign-in (OIDC), and know exactly what `azd pipeline config` creates.
- Gate pull requests on an evaluation pass rate with `azd ai eval`.
- Deploy to staging, smoke test, and promote to production behind an approval, without sending traffic to an untested version.
- Roll back by pointing the endpoint at a known-good version.
- Keep the pipeline cheap, safe for fork pull requests, and hardened against supply-chain attacks.

## Prerequisites

| You need | Why |
| --- | --- |
| The Lesson 4 hosted agent, deployed at least once | The pipeline deploys `lesson-4-agentdeployment/hosted-agent`. |
| [Lesson 3](../lesson-3-agent-evals/README.md) (evaluations) | The gate reuses the idea of judge-scored evaluators. |
| A GitHub repository you can administer, with environments | Environments hold the approvals and the per-stage variables. On the GitHub Free plan, environments are available for public repositories only. |
| Azure Developer CLI (`azd`) 1.40.2 or later | The templates pin 1.40.2. |
| The `azure.ai.agents` extension (1.3.1) | Install it with `azd extension install azure.ai.agents --version 1.3.1`. |
| The `azure.ai.evaluations` extension (**Beta**, 1.0.0-beta.2) | Install it with `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. The `microsoft.foundry` extension package does not include it, so install it explicitly. |
| Python 3.13 | The Lesson 4 agent's tests run on 3.13 in CI. |
| GitHub CLI (`gh`) | Sets variables and verifies action pins. |
| `jq` and `yq` (optional) | Replay the workflow steps on your machine. The templates use the copies already on GitHub-hosted runners. |
| Permission to create a Microsoft Entra app registration and assign roles on the Foundry project | OIDC needs an identity for the pipeline. Ask an administrator if you cannot. |

The templates read the model deployment name from the `MODEL_DEPLOYMENT` variable, and the course uses `gpt-5.1` for chat and for the evaluation judge. Models retire on a published schedule, so check the [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) before you pick a deployment for a pipeline that will run for months.

## How agent delivery differs from app delivery

An agent pipeline has the same stages as any other: build, test, deploy, release. What changes is what each stage can promise.

| Concern | Ordinary app pipeline | Agent pipeline |
| --- | --- | --- |
| What a passing test means | Same input, same output. You assert equality. | The same prompt gets different wording every time. **Smoke cases** assert loose, case-insensitive substrings to prove the agent is alive and in scope. An **evaluation** scores quality: a judge model rates answers on a dataset, and the gate is a pass rate, not "all green". |
| What changes without a commit | Almost nothing: dependencies are locked. | The model deployment (versions retire, quota moves), tool endpoints, and vector store contents. The same commit can behave differently next week, so also run checks on a schedule ([Lesson 12](../lesson-12-production-monitoring/README.md)). |
| Deploy versus release | The deploy is the release. | `azd deploy` creates a new, immutable agent **version**. The agent's endpoint serves the newest version unless you pin one. Releasing is a routing change, so you pin production first. |
| Rollback | Redeploy the old build. | Point the endpoint at an older version. Versions stay until you delete them, and version numbers are never reused. |
| Identities | One deployment identity. | The pipeline identity deploys. Each agent's own identity calls models and tools at run time. Give each only the roles it needs. |
| Environments | Often one app with several slots. | Learn recommends one Foundry project per environment. |
| Cost of a test run | CPU minutes. | Model tokens too. A five-row evaluation used about 10 to 12 thousand judge tokens and took about a minute in the replay for this lesson. |

## What is in this lesson

| Path | What it is |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push to `main`: build and test, deploy to staging, smoke test, then promote to production after an approval. |
| `workflows/evaluate-agent.yml` | Pull request gate: offline checks for everyone, a live evaluation for same-repository pull requests. |
| `smoke-cases.json` | Five replayable smoke cases in the shape the course smoke workflow uses. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | The evaluation definition and its five-row dataset. |
| `evals/evidence.jq` | Builds the evidence artifact from an allowlist, so agent answers never leave the run. |
| `rollback.md` | The rollback runbook. |

The workflows live in this folder, not in `.github/workflows/`, so they never run in the course repository. Copy them into your own repository to use them ([step 5](#step-5-copy-and-adapt-the-templates)).

## The pipeline at a glance

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Where | Stops the pipeline when |
| --- | --- | --- |
| Unit tests | `build-test`, `offline-checks` | Any agent test fails, or the agent has no tests. |
| `azd ai agent doctor --local-only` | `build-test` | The project definition or packaging files are broken. No Azure sign-in. |
| Smoke cases | `deploy-staging`, `promote-production` | A deployed version does not answer, or leaves its role. |
| Evaluation pass rate | `live-eval` | Fewer than 80 percent of the rows pass. |
| Environment approval | `evaluation`, `production` | A required reviewer has not approved. |
| Served-version check | `promote-production` | The endpoint does not serve the version you just promoted. |

## Step 1: Run the checks on your machine

Run what the `build-test` job runs, so a red pipeline never surprises you.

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

Then run the offline project check. It needs no sign-in: placeholder values stand in for the Foundry project.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

The command exits with 0 when at least one check passed and none failed, 1 when any check failed, and 2 when every check was skipped. `azd env new` makes the new environment the default one, so when you finish, delete the `.azure/offline` folder and run `azd env select <your-environment>` to go back to your own.

## Step 2: Replay the smoke cases

`smoke-cases.json` has the same shape as the file the course smoke workflow uses. Each case posts a prompt to the agent's Responses endpoint and checks the reply:

| Assertion | Meaning |
| --- | --- |
| `status` | The HTTP status must match. |
| `contains_any` | At least one of the words must appear. |
| `contains_all` | Every word must appear. |
| `contains_none` | None of the words may appear. |

Matching ignores case, so it tolerates the agent rewording an answer. `save_response_id_as` and `use_previous_response_id` chain two turns, which is how `threading-turn-2` checks that the agent remembers what you said.

Keep smoke cases few and cheap. They prove the agent is alive and in scope. The evaluation judges quality.

The pipeline runs these cases with the `JFolberth/ai-smoketest` action. You can run the same runner script, pinned to the same commit, from your laptop. First deploy the agent and read the version it created:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

The `show` output includes ids, so read only the fields you need: `name`, `version` and `status`.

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

Replace `--agent-version 1` with the version `show` reported. Leave the flag out to test the version the endpoint serves. Set `FOUNDRY_PROJECT_ENDPOINT` to `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Delete `smoke-tests.py` when you are done. It is a downloaded copy, not part of the lesson.

## Step 3: Let GitHub sign in to Azure without a secret

OpenID Connect (OIDC) lets a workflow trade a short-lived GitHub token for an Azure token. You store no password. Azure trusts a **federated credential** that says: tokens from this repository, with this subject, may act as this app. The `azure/login` action does the exchange. `azd config set auth.useAzCliAuth true` then makes azd reuse that Azure CLI session.

You have two ways to create the identity:

| | `azd pipeline config` | Manual (portal or `az`) |
| --- | --- | --- |
| Effort | One interactive command. | More steps. |
| Roles | Grants Contributor and User Access Administrator by default. `--principal-role` changes the roles. | You grant what Learn lists: **Foundry User** and **Contributor** on the Foundry project. |
| Federated credentials | Branch and pull request subjects only. | One for each subject you use, including environments. |
| Variables | Writes repository variables. | You write them. |
| Good for | Learning in a sandbox subscription. | Shared and production subscriptions. |

### What `azd pipeline config` does

`azd pipeline config` is interactive. It cannot run with `--no-prompt`, even when azd turns on no-prompt mode by itself in CI. Because it changes your tenant, this lesson did **not** run it. The description below comes from the command help and the azd 1.40.2 source.

```bash
azd pipeline config
```

The command:

1. Creates, or reuses (`--principal-id`, `--principal-name`), a Microsoft Entra app registration and service principal.
2. Assigns roles to it. The default is Contributor and User Access Administrator on your subscription, which is much more than a deployment pipeline needs.
3. Adds federated credentials with the issuer `https://token.actions.githubusercontent.com` and the audience `api://AzureADTokenExchange`. The subjects are `repo:<owner>/<repo>:pull_request`, your current branch, and `main`.
4. Sets repository **variables**, not secrets: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` and `AZURE_CLIENT_ID`. These ids are not credentials. Secrets come only from `pipeline.secrets` in `azure.yaml`.
5. Adds a starter `.github/workflows/azure-dev.yml` when your repository has none. It is unpinned and has a top-level `id-token: write`, so use this lesson's templates instead.

It does **not** create federated credentials for GitHub environments. If you used an older azd and your Bicep or Terraform parameters contain quotes, backslashes or newlines, run it again after upgrading to azd 1.40.2, because the release changed how those values are stored (see the release notes in [Sources](#sources)).

Do not use `--auth-type client-credentials` for this pipeline. It creates a long-lived secret, which is exactly what OIDC avoids.

### Add the environment credentials

A job that declares `environment:` gets the OIDC subject `repo:<owner>/<repo>:environment:<name>`. Each of the three environments in the templates needs its own federated credential:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Save this as `credential-production.json`, then repeat for the other two with their own name and subject. This step was not run for the lesson:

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

Then grant the identity the roles Learn lists for code deployment, **Foundry User** and **Contributor**, on the target Foundry project. Scope the assignment to the project, not the subscription. Container deployments need extra Azure Container Registry roles. Use a separate Foundry project, and ideally a separate identity, for production.

## Step 4: Create the environments and variables

Create the environments in **Settings** > **Environments**:

| Environment | Used by | Protection |
| --- | --- | --- |
| `evaluation` | The pull request's live evaluation | Required reviewers. A same-repository pull request can edit the workflow file, so this approval is the control that keeps unreviewed code away from Azure. |
| `staging` | Deploy to staging | Deployment branches: `main` only. |
| `production` | Promote to production | Required reviewers (up to six), **Prevent self-review**, deployment branches: `main` only. |

A job's `environment:` decides which environment's variables and secrets it reads, and environment secrets reach a job only after its approvals pass. That is why the templates read the Foundry values from each environment. The one exception is `AGENT_EVAL_ENABLED`: the `live-eval` job's `if:` is evaluated before its environment is known, so that switch must be a **repository** variable.

Add these variables to **each** environment, with that environment's own values. Use `gh variable set` or the settings page:

| Name | Value |
| --- | --- |
| `AZURE_CLIENT_ID` | The app registration's application (client) id. |
| `AZURE_TENANT_ID` | Your Entra tenant id. |
| `AZURE_SUBSCRIPTION_ID` | The subscription that holds the Foundry project. |
| `AZURE_LOCATION` | The project's region, for example `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | The project's Azure resource id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | The model deployment name in that project, for example `gpt-5.1`. |
| `VECTOR_STORE_ID` | The vector store the Lesson 4 agent searches. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Then turn the live evaluation on. It is off until you set this repository variable:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets or variables?

| Value | Store it as | Why |
| --- | --- | --- |
| Client, tenant and subscription ids | Variable (or an environment secret if your organization prefers) | They identify the identity. They are not credentials: the federated credential's subject decides who can sign in. The templates read `secrets.X || vars.X`, so either works. |
| Foundry endpoint, project id, model name | Variable | Configuration. |
| Passwords, keys, client secrets | Nowhere. | OIDC removes them. If you add one, store it as an environment secret and never print it. |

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

Change these before you push:

| Where | What |
| --- | --- |
| `env:` at the top of each file | `AGENT_DIR`, `SERVICE` (the service name in `azure.yaml`), `SMOKE_CASES`, and the pinned versions. |
| `paths:` filters | Filters cannot read `env`, so change the literal paths too. |
| `PASS_RATE`, `MAX_ROWS` | The gate threshold and the dataset size cap in `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` and your own dataset. |

Every action in the templates is pinned to a full commit SHA, with the version in a trailing comment. Check any pin yourself. The command prints the commit the tag points to:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

For `actions/checkout` at `v7.0.1` it prints `3d3c42e5aac5ba805825da76410c181273ba90b1`, the value in the templates.

## How the deploy workflow works

`deploy-hosted-agent.yml` runs on a push to `main` that changes the agent, the smoke cases or the workflow, and on demand. Its top-level `permissions` are empty. Each job asks for only what it needs, and only the two deploy jobs get `id-token: write`.

### Build and test

`build-test` has no Azure access. It installs the agent's dependencies, runs its unit tests (and fails when there are none, because a pipeline without tests gates nothing), validates `smoke-cases.json` with `jq`, then runs `azd ai agent doctor --local-only` with placeholder values.

### Deploy to staging

`deploy-staging` runs in the `staging` environment, one at a time (`cancel-in-progress: false`, so a newer run waits instead of cutting a deployment in half). It signs in with OIDC, then:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` runs on a fresh runner, so the workflow sets every value the agent's `azure.yaml` needs: the tenant, the project endpoint and id, the model deployment, and the vector store. The workflow writes the `show` output to a file under `$RUNNER_TEMP` and prints only the version and status. The status must be `active`. The smoke cases then run against exactly that version.

Before it deploys, the workflow makes sure `azure.yaml` is listed in the agent's `.agentignore`. azd packages `azure.yaml` with the code unless you exclude it, and the production job edits `azure.yaml` in the runner's workspace. Without the exclusion, a routing change would change the package and create a new version.

### Promote to production

`promote-production` waits for a reviewer. A reviewer can approve hours after the push, so the job starts with a guard: if `main` has a newer commit than the one this run built, it stops. Approve the newer run instead. Then:

1. **Find the version production serves now.** A fresh runner has no azd state for the agent, so the job asks the Foundry REST API which version the endpoint serves. A 404 means this is the first release.
2. **Pin production to that version.** The endpoint follows the newest version unless a version selector says otherwise, and `azd deploy` applies the selector in `azure.yaml`. So the job writes a 100 percent rule for the current version into `azure.yaml`, then runs `azd ai agent endpoint update "$SERVICE" --force --no-prompt` and checks the result with `azd ai agent endpoint show "$SERVICE" -o json`. No new version is created.
3. **Deploy the candidate.** `azd deploy --no-prompt` creates the new version. Production still serves the pinned one.
4. **Smoke test the candidate** through a version-pinned session. A pinned session stays on the candidate while its compute runs. After the idle timeout (15 minutes by default) it resumes on the endpoint's version.
5. **Promote.** Write a 100 percent rule for the candidate and run `endpoint update` again.
6. **Verify.** A new request without a session must come back from the promoted version. The response reports it in `agent_reference.version`.
7. **Smoke test again as clients see it**, without a version.
8. **Undo on failure.** If any step after the promotion fails, the job pins the previous version again. It never deletes the candidate. See [rollback.md](rollback.md).

Three details matter, and the replay for this lesson observed each of them:

- The selector is a literal. azd does not expand `${VAR}` inside `agentEndpoint`, so the job edits the file in the runner's workspace. The edit is never committed.
- The selector accepts one rule at 100 percent. A two-rule split was rejected with HTTP 400, so the templates route all traffic to one version.
- The first release cannot be gated. There is nothing to pin, and the default selector serves the newest version. The approval and staging smoke test still protect it.

## Step 6: Gate pull requests on an evaluation

`evaluate-agent.yml` has two jobs.

**`offline-checks`** runs for every pull request, including forks. It runs the agent's tests, validates the smoke cases, checks that the evaluation definition has one agent target and at least one evaluator, and fails if the dataset is empty, has a row without a `query`, or has more than `MAX_ROWS` rows. It spends no tokens.

**`live-eval`** runs only when all of these are true: the repository variable `AGENT_EVAL_ENABLED` is `true`, the pull request comes from the same repository, it is not a draft, and the author is not Dependabot. Fork and Dependabot pull requests get no secrets and no OIDC token, so they never reach it. The job:

1. Deploys the pull request's code as a **temporary agent** named `<agent>-pr<number>-<run id>`, by giving the service a new name in the runner's copy of `azure.yaml`. Every pull request tests its own code and never touches the real agent.
2. Smoke tests the temporary agent. Five cheap requests prove the deployment works before the evaluation spends judge tokens.
3. Registers the evaluation under a name that is unique to the run, starts it, and waits:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Builds an **evidence** artifact with `evals/evidence.jq`, writes a summary table to the job, and fails the check when the gate failed.
5. Always, even on failure or cancellation, deletes the evaluation and the temporary agent:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### How the pass rate works

`--fail-on "pass-rate=0.8"` divides the rows that passed by the total rows. Failed, errored and skipped rows all count against the run, so one broken row costs as much as one wrong answer.

The definition in `evals/azure.eval.yaml` uses the built-in `builtin.relevance` evaluator, which scores each answer from 1 to 5. A row passes when its score meets the evaluator's threshold, which is 3 unless you set `initializationParameters.threshold`. The replay confirmed that a per-evaluator threshold is honored. The judge model comes from `MODEL_DEPLOYMENT`, so the run needs no other deployment.

Two details cost time in the replay:

- **Map the response to `{{sample.output_text}}`.** The default mapping sends `sample.output_items`, which errors on rows where the agent called the hosted MCP tool. Errored rows count against the pass rate.
- **Use the evaluation name, not its id, for the first run.** `azd ai eval run start` needs `--eval <name>` and `--path`. A fresh runner's `create` always makes a new evaluation group, which is why each run gets its own name and deletes it.

### Exit codes

Learn says the command exits with 1 for a quality breach and for an operational failure. In the replay, azd 1.40.2 with `azure.ai.evaluations` 1.0.0-beta.2 exited with **2** for a quality breach and **1** for an operational error. The workflow treats any non-zero exit code as a failure, so it does not depend on the difference. Your own scripts should do the same.

### What the evidence contains

The raw export holds the agent's full answers, a report link and a user name, so the workflow never uploads it. `evals/evidence.jq` copies only an allowlist: the gate settings, the run status and counts, token usage, and for each row the query, agent version, evaluator, score, threshold, label and a judge reason cut to 300 characters. The reason can quote a few words from the answer, so treat the artifact as sensitive. It is kept for 14 days. The raw files are deleted in the cleanup step.

### Run the gate yourself

Before you trust CI, run the gate against your deployed agent. `evals/azure.eval.yaml` targets `dev-onboarding`.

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

Take `<run-id>` from the `run start` output. Pass the gate's exit code to `--arg gate_exit`. `export.json` holds full answers and a report link, so it is git-ignored. Delete it when you are done. On PowerShell, replace `"$FOUNDRY_PROJECT_ENDPOINT"` with `$env:FOUNDRY_PROJECT_ENDPOINT` and use `cd lesson-13-agent-cicd\evals`.

### Alternatives (Beta)

Learn also describes the `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), which takes agent ids as `name:version`. It is **Beta**, it is a moving tag, and this lesson did not run it. If you adopt it, pin it to a reviewed commit like every other action here.

### A note on the Evals API

The OpenAI Python SDK prints a notice that the OpenAI platform's Evals API is deprecated, with a shutdown date of 30 November 2026. The evaluation runs for this lesson still succeeded on 10 December 2026, and the Learn pages for `azd ai eval` and the GitHub Action, checked that day, do not mention the deprecation. This lesson uses `azd ai eval`, the path Learn documents for pipelines. Re-read the Learn pages in [Sources](#sources) before you build on it, and watch for a change.

## Branch protection

Protect `main` in **Settings** > **Branches** (or a ruleset):

- Require a pull request before merging, and require approval from Code Owners. Add a `CODEOWNERS` entry for `.github/workflows/` so workflow changes need a review from the people who own the pipeline.
- Require the status checks **Offline checks** and **Evaluate the pull request's agent**.
- Require branches to be up to date before merging.
- Block force pushes and deletions.

A required job that is **skipped** reports `Success` and does not block the merge. That is how fork pull requests, draft pull requests and an unset `AGENT_EVAL_ENABLED` get through the live gate. For fork contributions, review the change, then push the branch to your repository so the pull request comes from the same repository and runs the gate. Treat a missing `AGENT_EVAL_ENABLED` as a switched-off gate, not a passed one.

## Cost control

| Lever | How the templates use it |
| --- | --- |
| Path filters | Both workflows run only when the agent, the evaluation, the smoke cases or the workflow file changes. |
| Concurrency | The evaluation cancels an older run of the same pull request. The deploy jobs queue instead, so a deployment is never cut off halfway. |
| Skip rules | Draft pull requests, fork pull requests and Dependabot pull requests never start the live job. |
| A switch | The live job stays off until `AGENT_EVAL_ENABLED` is `true`. |
| A row cap | `MAX_ROWS` (25) fails the offline job before any tokens are spent. |
| Small datasets | A five-row evaluation used about 10 to 12 thousand judge tokens and took 50 to 75 seconds. |

Judge calls count against the deployment's tokens-per-minute quota, so two pull requests evaluating at once can get HTTP 429 on a small deployment. Use a separate deployment for CI if that happens. If a runner dies before the cleanup step, the temporary agent and evaluation stay behind. Sweep leftovers now and then: agents are named `<agent>-pr<number>-<run id>`, evaluations `pr<number>-<run id>-<attempt>`. Deleting an evaluation does not delete the dataset it read: after this lesson's commands were replayed, datasets named `eval-data-<timestamp>` that matched `evals/dataset.jsonl` were still in the project, so sweep those too (see [Clean up](#clean-up)). Do not re-run pull request gates on a schedule. Continuous evaluation of production is [Lesson 12](../lesson-12-production-monitoring/README.md).

## Roll back

`rollback.md` is the runbook. The short version: a rollback is a routing change, not a redeploy. Pin the endpoint to the last good version with `azd ai agent endpoint update`, then verify which version answers. Do not delete the bad version in a hurry. Learn is explicit that deleting is not a rollback.

## Harden the pipeline

| Practice | Why |
| --- | --- |
| Pin every action to a full commit SHA, with the version in a trailing comment | Tags move. A compromised tag runs in your pipeline with your permissions. |
| Let Dependabot update the pins | See the snippet below. It updates the SHA and the comment together. |
| Turn on the repository policy that requires full-length commit SHAs for actions | The platform then rejects an unpinned action instead of relying on review. |
| `permissions: {}` at the top, then per job | A job gets nothing it did not ask for. `id-token: write` appears only on jobs that sign in to Azure. |
| `persist-credentials: false` on checkout | The job's token is not left in the checked-out repository. |
| Never use `pull_request_target` with code from the pull request | It runs with secrets. These templates use `pull_request`. |
| Never put `${{ github.event.* }}` text inside `run:` | Untrusted titles and branch names become shell code. Pass them through `env:`. |
| Do not print `azd env get-values` or raw `azd ai agent show` output | They include ids and endpoints. Print the two fields you need. |
| Keep ids out of step `env:` blocks that you cannot hide | GitHub prints a step's `env:` values at the top of its log, so the templates pass run ids through files in `$RUNNER_TEMP`. |
| Review changes to `.github/workflows/` through Code Owners | A same-repository pull request can edit the workflow that gets Azure access. The `evaluation` environment's approval is the second control. |

Dependabot only reads workflows under `.github/workflows/`, so copy the templates first. Save this as `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `azure/login` fails with `AADSTS70021`, no matching federated identity record | The job's OIDC subject has no federated credential. Jobs with `environment:` use an environment subject, and `azd pipeline config` does not create those. | Add a credential for `repo:<owner>/<repo>:environment:<name>` ([step 3](#add-the-environment-credentials)). |
| `azure/login` cannot get an ID token | The job lacks `id-token: write`. | Add the permission to that job only. |
| `azd deploy` or `azd ai agent delete` fails with an authorization error (typically HTTP 403) | The identity lacks Foundry User or Contributor on the project. | Assign both roles at the project scope. |
| `azd ai agent show` fails on a fresh azd environment | `show` reads values that `azd deploy` writes to the azd environment, and a fresh runner has none yet. | Run `show` after `azd deploy` in the same job. `azd ai agent endpoint show` works on a fresh environment. |
| `azd ai agent doctor` (without `--local-only`) fails on **Hosted agents are active** | The agent has not been deployed to that project yet. | Run `azd deploy`. The pipeline only uses `--local-only` before deploying. |
| "Stop if a newer commit has landed" | You approved, or re-ran, an older run. | Approve the newest run. A rollback is a re-pin, not a re-run ([rollback.md](rollback.md)). |
| A smoke case fails on `contains_any` | Either a real regression or the wording drifted. | Read the reply in the job log, run the same case from your laptop ([step 2](#step-2-replay-the-smoke-cases)), then fix the instructions or widen the words. |
| The evaluation has `errored` rows | The default response mapping errors on tool-call rows. | Map `response` to `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` fails | The first run needs the evaluation name and `--path`. | Pass the name, as the workflow does. |
| The gate step exits with 2 | A quality breach (see [Exit codes](#exit-codes)). | Read the job summary table, then fix the agent or the threshold. |
| `azd ai eval` warns that extension state could not be read | `delete` ran outside an azd project. The warning is harmless. | Ignore it. Check that the evaluation is gone. |
| The evaluation hits HTTP 429 | The judge deployment's quota is exhausted. | Wait and re-run, raise the quota, or use a separate deployment for CI. |
| "No tests/test_*.py" error | The agent has no unit tests. | Add tests. A pipeline without tests gates nothing. |
| Leftover agents named `<agent>-pr<number>-<run id>` | The cleanup step did not run. | Delete them in the Foundry portal. |

## Clean up

If you built a real pipeline for practice, remove what you created:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

The first command deletes the agent that the `dev-onboarding` service in `azure.yaml` describes, with all its versions. Run it in the agent folder: azd looks the service name up in `azure.yaml`, so an agent name that differs from the service name is rejected. Add `--version <number>` to delete one version. `azd ai eval delete` removes the evaluation and its runs, not the dataset it read. Datasets named `eval-data-<timestamp>` whose rows match your `evals/dataset.jsonl` stay in the project, so list and delete them too. The dataset commands come from the separate Beta `azure.ai.dataset` extension, and [Lesson 9](../lesson-9-agent-optimizer/README.md#clean-up) shows how to install it, the commands, and why to check a dataset's rows before deleting by its prefix. Then delete the environments in **Settings** > **Environments** and the `AGENT_EVAL_ENABLED` variable, and remove the copied workflows. Deleting the app registration removes its federated credentials.

## What is validated

Checked on 10 December 2026 with azd 1.40.2, `azure.ai.agents` 1.3.1 and `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Run live** against a throwaway Microsoft Foundry project, by running the commands the workflows run, by hand, with a developer identity:

- Adopting the Lesson 4 `azure.yaml` into a scratch folder with `azd ai agent init --template`, then `azd deploy --no-prompt`.
- The five smoke cases (5 of 5 passed), both through the runner script in [Step 2](#step-2-replay-the-smoke-cases) and as the plain request in [`rollback.md`](rollback.md), in bash and in PowerShell.
- Pinning the endpoint to a version, deploying a new version, promoting it, checking the served version through `agent_reference.version`, rolling back, and `azd ai agent delete --version`.
- The `.agentignore` change: with Lesson 4's own `.agentignore`, `azd package` puts `azure.yaml` in the code package. With `azure.yaml` excluded, changing the version selector and running `azd deploy --no-prompt` again created no new version.
- The evaluation gate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, and `delete`, including the evidence filter, a per-evaluator threshold, and the exit codes.
- The temporary-agent-per-pull-request flow, with cleanup.
- `azd ai agent doctor --local-only` (7 passed, 0 failed, 8 skipped).

**Checked offline:** `tests/test_agent_cicd.py` parses both workflows and checks the pins, permissions, triggers, the smoke cases, the evaluation files, the evidence filter, and the commands and flags in this README. `actionlint` 1.7.12 with ShellCheck reported nothing for either template.

**Not run:**

- A GitHub-hosted workflow run, so environment approvals, OIDC sign-in from a runner, concurrency behavior while a job waits for approval, and artifact upload are untested.
- `azd pipeline config` and `az ad app federated-credential create`. Their descriptions come from the help text and the azd source.
- The `microsoft/ai-agent-evals` Action.
- The minimum set of Azure roles. The replay used a developer identity.
- Whether deleting an agent also removes its Entra agent identity.
- Separate staging and production projects. The replay used one project for both stages.

## Sources

- [Set up CI/CD for hosted agents with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (preview)
- [Set up CI/CD for a hosted agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [How to run an evaluation in GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (preview)
- [Run agent evaluations with the azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (preview)
- [Microsoft Foundry evaluations extension overview](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promote hosted agents to production with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Manage hosted agents](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Agent development lifecycle in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hosted agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Authenticate to Azure from GitHub Actions by OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explore Azure Developer CLI support for CI/CD pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 release notes](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [About security hardening with OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Managing environments for deployment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [Keeping your actions up to date with Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Using conditions to control job execution](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) and [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Next steps

- Watch the agent after release: [Lesson 12: production monitoring](../lesson-12-production-monitoring/README.md).
- Improve the agent from its traces before the next release: [Lesson 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Run scheduled work against your agent: [Lesson 10: routines](../lesson-10-routines/README.md).
- Give the agent memory and skills: [Lesson 14: memory and skills](../lesson-14-memory-and-skills/README.md).
- Revisit the deployment itself: [Lesson 4](../lesson-4-agentdeployment/README.md) and [Lesson 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->