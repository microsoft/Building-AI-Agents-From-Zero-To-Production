---
name: agent-cicd
description: >-
  Help a learner ship a Microsoft Foundry hosted agent through CI/CD — GitHub Actions with OIDC
  sign-in, an evaluation gate on pull requests, staging then approved production promotion, and
  rollback by agent version. Use for Lesson 13 tasks: workflow templates, azd pipeline config,
  azd ai eval gates, smoke tests, branch protection and hardening the pipeline.
---

# Ship agents with CI/CD

Guidance for taking a hosted agent from a pull request to production with a pipeline that tests
behaviour, not only code (Lesson 13).

## Guardrails (always apply)
- **Pin every action to a full 40-character commit SHA** with the version in a trailing comment,
  and check each SHA against the repository (`gh api repos/<owner>/<repo>/commits/<tag> --jq .sha`).
  Tags and branches can move.
- **Least privilege.** Set `permissions: {}` at the top of the workflow, then `contents: read` per
  job. Grant `id-token: write` only to a job that signs in to Azure, and nowhere else.
- **Untrusted code never meets a secret.** Do not use `pull_request_target`, `workflow_run` or
  `issue_comment` to run code from a pull request. Fork pull requests and Dependabot get the
  offline checks only; the live evaluation job runs for same-repository, non-draft pull requests
  after the `evaluation` environment's reviewers approve.
- **Never echo identity or results.** No `azd env get-values`, `set -x`, `printenv`, run ids, report
  URLs or raw model answers in a log or artifact. Upload an allow-listed evidence file, not the
  raw export. Pass `${{ }}` values to scripts through `env:`, never inline in `run:`.
- **Do not run `azd pipeline config` for the learner.** It creates or reuses a Microsoft Entra
  application and service principal, assigns roles on the subscription, writes federated
  credentials and repository variables, and adds a starter workflow. Explain it, show the
  command, and let the learner decide. It is interactive and fails under `--no-prompt`. Since azd
  1.40.2 it must be re-run to refresh variables that older versions escaped.
- **Beta features are labelled Beta.** `azd ai eval` ships in the `azure.ai.evaluations` extension
  (Beta). The `microsoft.foundry` meta-package does not include it, so install it by name in
  every pipeline and pin the version.
- **Any non-zero exit from `azd ai eval run show --fail-on` is a failed gate.** Help text and Learn
  say a quality breach exits 1; the beta extension was observed exiting 2.
- Models: `gpt-5.1` for chat and as the evaluation judge, `gpt-5-codex` for coding. Models retire
  on a published schedule, so point learners at the model retirement schedule. Do not use GitHub
  Models, which is retired.
- Terminology: **Microsoft Foundry**, **hosted agent**, **azd** (Azure Developer CLI) — not
  "Azure AI Foundry". No subscription, tenant, client or resource IDs, project endpoints or
  tokens in files, issues or pull requests; use placeholders such as `<project-endpoint>`.

## Concepts a learner should grasp
1. **Agents are non-deterministic.** The same prompt does not return the same text, so a unit test
   that compares strings is the wrong tool. Use an evaluation (a judge scores each answer) with a
   pass-rate threshold, plus a few smoke cases with loose assertions.
2. **Evaluation is the test.** Gate the pull request on `--fail-on "pass-rate=0.8"`: the share of
   rows that passed, where errored and skipped rows count against the run. Keep the dataset small
   (cost) and the evaluator mapping on `{{sample.output_text}}`.
3. **Drift has more sources than code.** The model, its quota, tool endpoints and the data an agent
   searches can change with no commit. Re-run the smoke cases on a schedule, not only on a push.
4. **Agent versions are immutable.** Every deploy that changes the package creates a new version;
   numbers are never reused. A rollback is a routing change on the agent endpoint, not a redeploy.
5. **Identities.** The pipeline identity (federated credential, no secret), the developer identity,
   and the agent's own identity are different. Give the pipeline identity the minimum roles to
   deploy and delete, and keep the roles for production separate from staging.
6. **Promotion is a sequence, not a switch.** Build and test offline, deploy to staging, smoke test,
   wait for a human approval, pin production to its current version, deploy the candidate beside it,
   smoke test it by version, move traffic, smoke test as clients see it, and put the previous
   version back if anything fails.
7. **Cost control.** Path filters, concurrency groups that cancel superseded evaluations, a row cap
   on the dataset, short artifact retention, and an `always()` cleanup of per-pull-request agents.

## Worked example in this repo
- `lesson-13-agent-cicd/workflows/deploy-hosted-agent.yml` — build and test, staging through
  OIDC, a replayable smoke test, then manual-approval promotion to production with rollback.
- `lesson-13-agent-cicd/workflows/evaluate-agent.yml` — a pull-request gate: offline checks for
  everyone, then an ephemeral agent and evaluation that fails below the pass rate.
- `lesson-13-agent-cicd/smoke-cases.json`, `evals/` (definition, dataset, evidence filter) and
  `rollback.md`.
- `.github/workflows/smoke-test-hosted-agent.yml` — this repository's own pipeline (static,
  python-samples, manifests, and a manual live smoke job using OIDC). It is the model for the
  offline half of the lesson.
- Templates live in the lesson folder on purpose, so they never run in the course repository.

## How to help
- Start with the decision: what must be true before a change reaches users? Then map each
  condition to a gate (offline check, evaluation, smoke case, human approval).
- For OIDC, explain the three parts: the federated credential on an Entra application, the role
  assignment, and the `azure/login` step with `id-token: write`. Show the subject for the
  environment (`repo:<owner>/<repo>:environment:<name>`) and have the learner create it.
- When a deploy fails, read the failed step first. Typical causes: a missing repository variable,
  a federated credential whose subject does not match the environment, a role that has not
  propagated, a model deployment name or quota, or an old run blocked by the newer-commit guard.
- When the evaluation gate fails, open the evidence file: look at which rows failed and the
  evaluator's reason, then decide whether the agent or the dataset is wrong. Do not lower the
  threshold to turn a check green.
- Remind the learner to turn on branch protection with the offline checks as required checks, and
  to remember that a skipped job passes a required check.
- Remind the learner to delete billable agents, evaluations and federated credentials they created.

## Validate
- Offline: `python -m unittest discover -v -s tests -p test_agent_cicd.py` from the repository
  root. It parses both templates (pins, permissions, triggers, step order, guards), checks the
  smoke cases and evaluation files, and compares every azd command and flag with the real help.
- Lint the templates with `actionlint` (set `ACTIONLINT` to its path if it is not on the PATH).
- Check the agent manifest locally with `azd ai agent doctor --local-only`.
- A GitHub-hosted run and `azd pipeline config` are not exercised by this repository's CI.

## References
- `lesson-13-agent-cicd/README.md` and `lesson-13-agent-cicd/rollback.md`
- [Set up CI/CD for hosted agents with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli)
- [How to run an evaluation in GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action)
- [Run agent evaluations with the azd CLI](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation)
- [Promote hosted agents to production with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
