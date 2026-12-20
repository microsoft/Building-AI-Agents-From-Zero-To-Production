# Lekshon 9: Optimize yu agent wit Agent Optimizer (preview)

For [Lekshon 3](../lesson-3-agent-evals/README.md) yu don measure one agent. Now make Microsoft
Foundry **improve am for yu**. Di **agent optimizer** dey run yu agent against small test set,
e dey score di answers, suggest better configurations, score dem too, and tell yu which one win.
Yu go check di winner, apply am, and redeploy.

> **Preview.** Di agent optimizer and di `azd ai agent optimize` command dey for **preview**
> (Microsoft Learn check am on 10 December 2026). For yu, e mean say: commands, flags and output fit
> change from one release to anoda, di
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> apply, and dem fit need to allow am for yu subscription (Learn list HTTP 400 for
> `optimize` as “subscription not on allow list”). Pin yu tool versions and read
> `azd ai agent optimize --help` again before yu trust any flag. Evri run **dey call yu models and yu
> agent**, so dem dey cause charges.

> **Wetin dis repository validate.** Run am live on 10 December 2026 wit `azd` 1.40.2 and
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (direct flags, `gpt-5.1` for both
> models, 2 candidates), `status`, `status --candidate`, `list`, `download`, `apply`, one
> redeploy plus invoke di winner, and di clean-up commands (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **No verify live:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, and `cancel` for job wey dey run
> (cancel for job wey don finish dey return error). Offline tests check di commands, flags and sample files.

## Wetin you go learn

By di time dis lekshon finish, you go fit:

- Explain wetin di agent optimizer dey change (instructions, tool descriptions, model) and wetin e
  no dey change (yu code, tool logic, parameter types).
- Make hosted agent **ready for optimizer** wit `load_config()` and one `.agent_configs/baseline/` folder.
- Write small evaluation dataset wit criteria for each task and run di loop: baseline, dataset,
  evaluator, goal, candidates, status, apply or deploy, download, cancel and list.
- Read di results table and decide whether score increase real.
- Choose between **optimizing**, **editing di instructions by yourself** and **running evaluation for Lekshon 3**.

---

## Wetin you need before you start

1. [Lekshon 3](../lesson-3-agent-evals/README.md) (evaluations) and
   [Lekshon 4](../lesson-4-agentdeployment/README.md) (you don deploy hosted agent from source).
2. Microsoft Foundry project for region wey
   [hosted agents dey available](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Hosted-agent optimization dey available anywhere hosted agents dey, except Norway East.
3. Roles: **Foundry User** for di project (to deploy, invoke and run optimizations). To create
   project or model deployment, you need more (Owner, or Contributor plus role-assignment role).
4. One **`gpt-5.1` deployment** for di project. Dis lekshon use am for di agent, di *eval model*
   (dey score answers) and di *optimization model* (dey write candidates). Use `gpt-5.1` for all three.
   Check di [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   before you plan around any model.
5. Tools: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** and di
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Cost.** One run wit 8 tasks, 1 evaluator and 2 candidates go evaluate di agent on
   (1 baseline + 2 candidates) x 8 rows, and di judge dey score evri answer. Learn estimate formula
   dey inside [Agent optimizer cost and token usage](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Neither di estimate nor di portal figure be spending limit. Delete wetin you create (see
   [Clean up](#clean-up)).

> **Safety first.** During run, di optimizer **dey call yu agent tools for real**, wit di
> agent permissions. No ever optimize agent wey tools fit write, send or delete anything for
> real system. Di tools for dis lekshon only read fictional data wey dey memory.

---

## 1. Wetin di optimizer dey do (and wetin e no dey do)

You give di optimizer one **baseline** (di configuration wey yu agent dey load now), one **dataset**
(tasks wit checks), **evaluators** (how to score) and one **goal**. Then e go keep repeating dis:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| E dey change | E no dey change |
| --- | --- |
| **Instructions** (`instructions.md`) | Yu Python code, framework or hosting adapter |
| **Tool descriptions** and parameter descriptions (`tools.json`) | Tool logic, parameter types, defaults and required fields |
| **Skills** (one `skills/` folder, hosted agents only; dem no use am for dis lekshon) | Yu data, knowledge sources or infrastructure |
| **Model** (only if yu give am other deployments to search `--target-model`) | Di dataset and evaluators |

Yu agent dey call `load_config()` for startup. If no run dey active, e dey return di baseline; during
run, di service dey point di *same code* to one candidate, so yu no ever need edit code to try am.

### Which kind agent?

Di Learn overview talk say **prompt agents** dey get optimization from Foundry portal (for di **Optimize**
tab) and **hosted agents** from Azure Developer CLI. Dis lekshon use CLI, so di target na
one small **hosted agent**. Prompt agents no need code change and di portal dey show cost estimate
before yu submit, na good reason to try di portal for prompt agent later
([Quickstart: Optimize a prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimize, edit by hand, or evaluate?

| Situation | Use |
| --- | --- |
| You never know yet whether di agent good | One [Lekshon 3](../lesson-3-agent-evals/README.md) evaluation first. If you optimize without baseline wey you trust, na money waste. |
| One clear bug (wrong tone, one rule missing) | Edit di instructions yourself. E faster and free. |
| Plenty small weaknesses across tasks, or you wan try several rewrites and models fairly | Di optimizer: e test evri candidate on di same dataset. |
| Di weakness dey inside tool code, data or retrieval | Fix di code or data. Di optimizer only dey change wetin di model dey read. |
| Di agent don score near di top | No gain: Learn dey call gains under 0.03 “noise”. |

---

## 2. Di sample: onboarding agent wey we make weak on purpose

`onboarding-agent/` na small hosted agent for fictional company (Contoso). E get three
read-only tools (find colleagues, find learning path, get checklist). E baseline weak for
purpose so di optimizer get wetin to fix:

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

`main.py` na di whole integration:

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

Because di baseline instructions talk say “ten words or fewer”, di agent no fit list checklist or
return code wey go work, so how complete e be for each task `ground_truth` low. Na di gap wey di optimizer go close.

### Di dataset

Dataset na **JSONL**: one task for each line wit unique `name`, one `query`, and task-level
`criteria` (wey each be `name` plus specific, testable `instruction`). Di evaluators wey you choose go run on evri
task; di criteria dey add checks for each task.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Keep am to 3 to 10 tasks as you dey learn. Add edge cases (topic wey no dey known, request wey no dey within scope
request), because na there weak instructions dey fail.

---

## 3. Try am yourself

Run evriting from `lesson-9-agent-optimizer`. Use one **new agent name wey nobody don use before**. Foundry agents
get unique names inside project, so if you use name again e go create new version of dat agent.

### Step 1. Create azd project and deploy baseline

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

*Wetin we see: baseline dey answer short, ten words or fewer.*

> If `init` talk say you never log in or e try clone template from GitHub, run am inside
> one git repository (yu clone of dis course) and try again; wit `--debug` e work for us when
> di plain call no work. Na sign-in issue wey dey fail for our environment, no be documented behaviour.

### Step 2. Run di optimizer

Di simplest way na to pass dataset and evaluators direct. `builtin.task_adherence` dey judge
whether di agent do wetin dem ask am; `builtin.response_completeness` dey compare each answer wit di
row `ground_truth`, na dis one dey expose baseline wey answer too short.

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
| `--dataset` | One local JSONL file, or registered dataset as `name:version`. |
| `--evaluator` | One built-in or custom evaluator. Repeat di flag to add more. |
| `--eval-model` | Di model wey **dey score** answers. |
| `--optimize-model` | Di model wey **dey write** candidates (`gpt-5.1` for dis course). Na must. |
| `--goal` | `improve_quality` (default) or `reduce_cost`. |
| `--max-candidates` | How many candidates to generate. Learn: 2 dey take about 5 to 10 minutes; default na 5. |
| `--target-model` | Other deployments to search as serving model. Use am wit `--goal reduce_cost`. Dem go remove model wey same as di agent current model. |
| `--no-wait` | Submit and return operation ID instead of waiting. |

> `azd` 1.40.2 wit `azure.ai.agents` 1.3.1 **dey reject old agent `eval.yaml`**. If yu
> old notes mention am, create evaluation wit `azd ai eval init` (see
> [Create an evaluation dataset and evaluators](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> and pass `--eval <name>`, or use `--config` wit optimization request file.

### Step 3. Watch di run

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Run dey take around 8 to 16 minutes for 2 candidates on 8 tasks. Candidate fit show `-`
if di search stop before e finish validation; di run still go succeed.

### Step 4. Check one candidate

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Step 5. Apply di winner, check di diff, redeploy

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` dey write di candidate to `.agent_configs/<candidate-id>/` and `azd deploy` dey ship am.
`azd ai agent optimize deploy --candidate <candidate-id>` dey create di version direct through di
API without touching yu files. Learn recommend `apply` then `deploy` for anything wey pass quick
test, because then people fit review di change and e go dey for source control.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Step 6. Compare baseline and optimized

Invoke di same question again and compare am wit Step 1.

### Step 7. Manage runs

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` only dey work while job dey queued or in progress. `download` dey fetch file wey candidate
declare (for example, trace-analysis report); get di paths from
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Read di results

Real run from di validation (8 tasks, 2 evaluators, `--max-candidates 2`, around 16 minutes):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

How to read am:

- Score na combined value from 0.0 to 1.0. Learn dey treat gain wey no reach 0.03 as noise. This gain
  (+0.28) big, but e dey on **8 tasks**, so treat am as signal, no be proof.
- **Cost per task** matter. The winner cost about 2.7 times more per task pass the baseline.
- **Check the diff before you deploy.** The winning instructions grow from one line reach about 66
  and quoted names and answers wey dem take from the dataset. That na **overfitting to your test set**.
  Test the applied agent again on tasks wey the optimizer never see (one file wey you hold aside, or Lesson 3
  evaluation) before you ship am.
- If every candidate score below the baseline, no deploy am. Na valid result be that.
- When the baseline don already score 1.0, the work stop early ("all candidates don already get
  perfect scores"). Two validation runs show this: baseline wey don already satisfy the judge
  no get anything wey optimizer fit improve, so make the dataset harder or no optimize am.

Wetin we learn from the validation:

- `builtin.task_adherence` alone score terse baseline 1.0, because the agent follow im
  own instruction. To add `builtin.response_completeness` plus one `ground_truth` per row na wetin
  show the weakness. Choose evaluators wey measure the thing wey you wan improve.
- For the downloaded per-task results, the judge reasons no mention the task-level
  `criteria`, so no depend on dem alone; use `ground_truth` and evaluators.
- The tools-only candidate for one run score lower pass the baseline. Candidates fit worse.
- `apply` dey write `.agent_configs/<candidate>/`, one `baseline_opt_<job>` backup folder, and set
  `OPTIMIZATION_CANDIDATE_ID` under the service `env` inside `azure.yaml`, na so
  `load_config()` e choose the candidate after `azd deploy <service-name>`.
- The CLI dey rewrite `metadata.yaml` with the key `tool_file` (singular).
- `azd ai agent init` write your project endpoint inside `azure.yaml`; no put that file for source control.

---

## Clean up

Optimizer runs dey leave resources inside your project. Delete dem when you finish:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Run am from the azd project folder. `<service-name>` na the key under `services:` inside `azure.yaml`,
wey fit different from the deployed agent own `name:`. azd no accept agent name wey no also be
service name. Keep `--force` after you don call the agent: without am, the service fit return
HTTP 409 because sessions dey block the deletion.

The agent no be the only thing wey dem create. Each job dey also register one **evaluation**
(`agent_optimization_eval_...`), one `opt-inline-...` **dataset**, and one `eval-data-<timestamp>`
dataset for every evaluation run. For this lesson validation, three jobs leave 3 evaluations and
43 datasets (40 evaluation runs). The evaluation commands come from the `azure.ai.evaluations`
extension, and the dataset commands come from the separate `azure.ai.dataset` extension. Both na
**Beta**, and the `microsoft.foundry` package no include either one. Install dem, then delete the
leftovers from the azd project folder:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

When you delete evaluation, e remove the runs but e no remove the datasets, so delete both. Dem also use the `eval-data-`
prefix for datasets wey other `azd ai eval` workflows leave behind, for example for
[Lesson 13](../lesson-13-agent-cicd/README.md), so open dataset and check the rows and when dem create am
before you delete am by prefix. No get `optimize delete` command for 1.3.1, so jobs dey remain for
`optimize list` history.

---

## How to troubleshoot

| Symptom | Wetin likely cause am | How to fix am |
| --- | --- | --- |
| `optimize` return HTTP 400 | Subscription no dey allowed for the preview | Ask your Microsoft contact make dem give you access (Learn). |
| `legacy optimization/eval configuration is not supported` | One legacy agent `eval.yaml` or one `--config` file wey get top-level `agent` key | Use flags, `--eval`, or one current optimization request file. |
| `a dataset is required` / `at least one evaluator is required` | No get `--dataset` or `--evaluator` | Pass both. |
| `optimization_model ... required` | No get `--optimize-model` | Pass one deployed `gpt-5.1` model. |
| No config found when e start up | `.agent_configs/baseline` no dey deployed | Keep the folder beside `main.py` and no put am for `.agentignore`. |
| Job don stuck | Service problem | `azd ai agent optimize cancel <operation-id>` and try again. |
| HTTP 429 | Shared model quota | Wait and try again; use fewer rows and candidates. |

---

## Sources

- [Wetin be agent optimizer?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Make your agent ready for optimizer](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimize agent instructions, skills, tools, and models](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Create evaluation dataset and evaluators](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agent optimizer cost and token usage](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Quickstart: Optimize a hosted agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Next steps

- Go back to [Lesson 3: Agent evaluations](../lesson-3-agent-evals/README.md) to build stronger evaluators.
- Go on to [Lesson 12: Production monitoring](../lesson-12-production-monitoring/README.md) to monitor the optimized agent for production.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->