# Lesson 9: Optimize your agent with Agent Optimizer (preview)

In [Lesson 3](../lesson-3-agent-evals/README.md) you measured an agent. Now you let Microsoft
Foundry **improve it for you**. The **agent optimizer** runs your agent against a small test set,
scores the answers, proposes better configurations, scores those too, and tells you which one won.
You review the winner, apply it, and redeploy.

> **Preview.** The agent optimizer and the `azd ai agent optimize` command are in **preview**
> (Microsoft Learn checked 10 December 2026). For you that means: commands, flags and output can
> change between releases, the
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> apply, and your subscription may need to be allowed for it (Learn lists an HTTP 400 on
> `optimize` as "subscription not on allow list"). Pin your tool versions and re-read
> `azd ai agent optimize --help` before you rely on a flag. Every run **calls your models and your
> agent**, so it incurs charges.

> **What is validated in this repository.** Run live on 10 December 2026 with `azd` 1.40.2 and
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direct flags, `gpt-5.1` for both
> models, 2 candidates), `status`, `status --candidate`, `list`, `download`, `apply`, a
> redeploy plus invoke of the winner, and the clean-up commands (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Not live-verified:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, and `cancel` on a running job
> (cancel on a finished job returns an error). Offline tests check the commands, flags and sample files.

## Learning objectives

By the end of this lesson you will be able to:

- Explain what the agent optimizer changes (instructions, tool descriptions, model) and what it
  never changes (your code, tool logic, parameter types).
- Make a hosted agent **optimizer-ready** with `load_config()` and a `.agent_configs/baseline/` folder.
- Write a tiny evaluation dataset with task-level criteria and run the loop: baseline, dataset,
  evaluator, goal, candidates, status, apply or deploy, download, cancel and list.
- Read the results table and decide whether a score gain is real.
- Choose between **optimizing**, **editing the instructions yourself** and **running a Lesson 3 evaluation**.

---

## Prerequisites

1. [Lesson 3](../lesson-3-agent-evals/README.md) (evaluations) and
   [Lesson 4](../lesson-4-agentdeployment/README.md) (you deployed a hosted agent from source).
2. A Microsoft Foundry project in a region where
   [hosted agents are available](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Hosted-agent optimization is available everywhere hosted agents are, except Norway East.
3. Roles: **Foundry User** on the project (to deploy, invoke and run optimizations). Creating a
   project or a model deployment needs more (Owner, or Contributor plus a role-assignment role).
4. A **`gpt-5.1` deployment** in the project. This lesson uses it for the agent, the *eval model*
   (scores answers) and the *optimization model* (writes candidates). Use `gpt-5.1` for all three.
   Check the [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   before you plan around a model.
5. Tools: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** and the
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Cost.** One run with 8 tasks, 1 evaluator and 2 candidates evaluates the agent on
   (1 baseline + 2 candidates) x 8 rows, and the judge scores every answer. Learn's estimate formula
   is in [Agent optimizer cost and token usage](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Neither the estimate nor the portal figure is a spending limit. Delete what you create (see
   [Clean up](#clean-up)).

> **Safety first.** During a run the optimizer **calls your agent's tools for real**, with the
> agent's permissions. Never optimize an agent whose tools write, send or delete anything in a
> real system. The tools in this lesson only read fictional in-memory data.

---

## 1. What the optimizer does (and does not do)

You give the optimizer a **baseline** (the configuration your agent loads today), a **dataset**
(tasks with checks), **evaluators** (how to score) and a **goal**. It then loops:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| It changes | It does not change |
| --- | --- |
| **Instructions** (`instructions.md`) | Your Python code, framework or hosting adapter |
| **Tool descriptions** and parameter descriptions (`tools.json`) | Tool logic, parameter types, defaults and required fields |
| **Skills** (a `skills/` folder, hosted agents only; not used in this lesson) | Your data, knowledge sources or infrastructure |
| **Model** (only if you give it other deployments to search with `--target-model`) | The dataset and evaluators |

Your agent calls `load_config()` at start-up. With no run active it returns the baseline; during a
run the service points the *same code* at a candidate, so you never edit code to try one.

### Which agent type?

The Learn overview says **prompt agents** are optimized from the Foundry portal (the **Optimize**
tab) and **hosted agents** from the Azure Developer CLI. This lesson uses the CLI, so the target is
a small **hosted agent**. Prompt agents need no code change and the portal shows a cost estimate
before you submit, which is a good reason to try the portal for a prompt agent later
([Quickstart: Optimize a prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimize, edit by hand, or evaluate?

| Situation | Use |
| --- | --- |
| You do not know yet whether the agent is good | A [Lesson 3](../lesson-3-agent-evals/README.md) evaluation first. Optimizing without a baseline you trust wastes money. |
| One clear bug (wrong tone, a missing rule) | Edit the instructions yourself. It is faster and free. |
| Many small weaknesses across tasks, or you want to try several rewrites and models fairly | The optimizer: it tests every candidate on the same dataset. |
| The weakness is in tool code, data or retrieval | Fix the code or data. The optimizer only changes what the model reads. |
| The agent already scores near the top | Nothing to gain: Learn calls gains under 0.03 "noise". |

---

## 2. The sample: a deliberately weak onboarding agent

`onboarding-agent/` is a small hosted agent for a fictional company (Contoso). It has three
read-only tools (find colleagues, find a learning path, get a checklist). Its baseline is weak on
purpose so the optimizer has something to fix:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` is the whole integration:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Because the baseline instructions say "ten words or fewer", the agent cannot list a checklist or
return working code, so completeness against each task's `ground_truth` is low. That is the gap the optimizer closes.

### The dataset

A dataset is **JSONL**: one task per line with a unique `name`, a `query`, and optional task-level
`criteria` (each a `name` plus a specific, testable `instruction`). The evaluators you choose run on every
task; the criteria add per-task checks.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Keep it to 3 to 10 tasks while you learn. Include edge cases (an unknown topic, an out-of-scope
request), because that is where weak instructions fail.

---

## 3. Hands-on

Run everything from `lesson-9-agent-optimizer`. Use a **new, unique agent name**. Foundry agents
are unique by name inside a project, so reusing a name creates a new version of that agent.

### Step 1. Create the azd project and deploy the baseline

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Observed: the baseline answers tersely, in ten words or fewer.*

> If `init` says you are not logged in or tries to clone a template from GitHub, run it inside
> a git repository (your clone of this course) and retry; with `--debug` it succeeded for us when
> the plain call did not. This was a flaky sign-in in our environment, not a documented behaviour.

### Step 2. Run the optimizer

The simplest form passes the dataset and evaluators directly. `builtin.task_adherence` judges
whether the agent did what was asked; `builtin.response_completeness` compares each answer with the
row's `ground_truth`, which is what exposes a too-terse baseline.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flag | Meaning |
| --- | --- |
| `--dataset` | A local JSONL file, or a registered dataset as `name:version`. |
| `--evaluator` | A built-in or custom evaluator. Repeat the flag to add more. |
| `--eval-model` | The model that **scores** answers. |
| `--optimize-model` | The model that **writes** candidates (`gpt-5.1` in this course). Required. |
| `--goal` | `improve_quality` (default) or `reduce_cost`. |
| `--max-candidates` | How many candidates to generate. Learn: 2 takes about 5 to 10 minutes; the default is 5. |
| `--target-model` | Other deployments to search as the serving model. Use it with `--goal reduce_cost`. A model equal to the agent's current one is dropped. |
| `--no-wait` | Submit and return the operation ID instead of waiting. |

> `azd` 1.40.2 with `azure.ai.agents` 1.3.1 **rejects the legacy agent `eval.yaml`**. If your
> older notes mention it, create an evaluation with `azd ai eval init` (see
> [Create an evaluation dataset and evaluators](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> and pass `--eval <name>`, or use `--config` with an optimization request file.

### Step 3. Watch the run

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

A run takes roughly 8 to 16 minutes for 2 candidates on 8 tasks. A candidate can show `-`
if the search stalls before it finishes validation; the run still succeeds.

### Step 4. Review a candidate

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Step 5. Apply the winner, review the diff, redeploy

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` writes the candidate to `.agent_configs/<candidate-id>/` and `azd deploy` ships it.
`azd ai agent optimize deploy --candidate <candidate-id>` creates the version directly through the
API without touching your files. Learn recommends `apply` then `deploy` for anything beyond a quick
test, because the change is then reviewable and in source control.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Step 6. Compare baseline and optimized

Invoke the same question again and compare with Step 1.

### Step 7. Manage runs

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` only works while a job is queued or in progress. `download` fetches a file a candidate
declares (for example a trace-analysis report); get the paths from
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Read the results

Real run from the validation (8 tasks, 2 evaluators, `--max-candidates 2`, about 16 minutes):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

How to read it:

- The score is a composite from 0.0 to 1.0. Learn treats gains under 0.03 as noise. This gain
  (+0.28) is large, but it is on **8 tasks**, so treat it as a signal, not proof.
- **Cost per task** matters. The winner costs about 2.7 times more per task than the baseline.
- **Review the diff before you deploy.** The winning instructions grew from one line to about 66
  and quoted names and answers taken from the dataset. That is **overfitting to your test set**.
  Re-test the applied agent on tasks the optimizer never saw (a held-out file, or a Lesson 3
  evaluation) before you ship it.
- If every candidate scores below the baseline, do not deploy. That is a valid result.
- When the baseline already scores 1.0, the job stops early ("all candidates already achieve
  perfect scores"). Two validation runs showed this: a baseline that already satisfies the judge
  gives the optimizer nothing to improve, so make the dataset harder or skip optimizing.

Practical findings from the validation:

- `builtin.task_adherence` alone scored a terse baseline 1.0, because the agent did follow its
  own instruction. Adding `builtin.response_completeness` plus a `ground_truth` per row is what
  exposed the weakness. Pick evaluators that measure the thing you want to improve.
- In the downloaded per-task results the judge rationales did not cite the task-level
  `criteria`, so do not rely on them alone; use `ground_truth` and evaluators.
- The tools-only candidate in one run scored lower than the baseline. Candidates can be worse.
- `apply` writes `.agent_configs/<candidate>/`, a `baseline_opt_<job>` backup folder, and sets
  `OPTIMIZATION_CANDIDATE_ID` under the service `env` in `azure.yaml`, which is how
  `load_config()` picks the candidate after `azd deploy <service-name>`.
- The CLI rewrites `metadata.yaml` using the key `tool_file` (singular).
- `azd ai agent init` wrote your project endpoint into `azure.yaml`; keep that file out of source control.

---

## Clean up

Optimizer runs leave resources in your project. Delete them when you finish:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Run it from the azd project folder. `<service-name>` is the key under `services:` in `azure.yaml`,
which can differ from the deployed agent's `name:`. azd rejects an agent name that is not also a
service name. Keep `--force` once the agent has been invoked: without it the service can answer
HTTP 409 because sessions block the deletion.

The agent is not the only thing created. Each job also registers an **evaluation**
(`agent_optimization_eval_...`), one `opt-inline-...` **dataset**, and one `eval-data-<timestamp>`
dataset for every evaluation run. In this lesson's validation, three jobs left 3 evaluations and
43 datasets (40 evaluation runs). The evaluation commands come from the `azure.ai.evaluations`
extension and the dataset commands from the separate `azure.ai.dataset` extension. Both are
**Beta**, and the `microsoft.foundry` package includes neither. Install them, then delete the
leftovers from the azd project folder:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Deleting an evaluation removes its runs but not its datasets, so delete both. The `eval-data-`
prefix is also used for datasets that other `azd ai eval` workflows leave behind, for example in
[Lesson 13](../lesson-13-agent-cicd/README.md), so open a dataset and check its rows and creation
time before you delete by prefix. There is no `optimize delete` command in 1.3.1, so jobs stay in
`optimize list` history.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `optimize` returns HTTP 400 | Subscription not allowed for the preview | Ask your Microsoft contact for access (Learn). |
| `legacy optimization/eval configuration is not supported` | A legacy agent `eval.yaml` or a `--config` file with a top-level `agent` key | Use flags, `--eval`, or a current optimization request file. |
| `a dataset is required` / `at least one evaluator is required` | Missing `--dataset` or `--evaluator` | Pass both. |
| `optimization_model ... required` | No `--optimize-model` | Pass a deployed `gpt-5.1` model. |
| No config found at start-up | `.agent_configs/baseline` is not deployed | Keep the folder next to `main.py` and out of `.agentignore`. |
| Job stuck | Service issue | `azd ai agent optimize cancel <operation-id>` and retry. |
| HTTP 429 | Shared model quota | Wait and retry; use fewer rows and candidates. |

---

## Sources

- [What is the agent optimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Make your agent optimizer-ready](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimize agent instructions, skills, tools, and models](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Create an evaluation dataset and evaluators](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agent optimizer cost and token usage](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Quickstart: Optimize a hosted agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Next steps

- Back to [Lesson 3: Agent evaluations](../lesson-3-agent-evals/README.md) to build stronger evaluators.
- On to [Lesson 12: Production monitoring](../lesson-12-production-monitoring/README.md) to watch the optimized agent in production.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->