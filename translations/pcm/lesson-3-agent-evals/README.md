# Leson 3: Agent Evaluation wit Microsoft Foundry

Welcome to di third lesson for di **"Building AI Agents from Zero to Production"** course!

For [Lesson 2](../lesson-2-agent-development/README.md) you build agents. For dis lesson, you
go learn how to answer one much harder question: **dem good at all?** To ship agent wey
dey run easy; to know whether e dey route well, e dey stick to your data, and e dey use im
tools well na wetin separate demo from production system.

For dis lesson we go cover:

- Why agent evaluation matter and how e different from traditional testing
- Di difference between **observability**, **smoke tests**, and **evaluations**
- Di multi-agent workflow wey we go measure
- Di built-in **Microsoft Foundry evaluators** (relevance, groundedness, tool-call accuracy, tool-output utilization)
- Step-by-step walkthrough of di evaluation pipeline for [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- How to run am and read di results

---

## Why make we evaluate agents?

Traditional unit test dey assert say `add(2, 2) == 4`. Agents no dey work like dat — di same
prompt fit produce different wording every run, dem fit call tools for different order, and
wetin count as "correct" often get different levels instead of na true or false. You no fit assert exact strings.

Instead, you dey evaluate agents across **quality dimensions** using model-based *evaluators* (wey dem
dey also call "LLM-as-a-judge") plus deterministic checks on tool usage. Dis one dey tell you things like:

- Answer really address di question? (**relevance**)
- Di answer get support from di data wey dem retrieve, or agent hallucinate? (**groundedness**)
- Agent call di correct tool wit di correct arguments? (**tool-call accuracy**)
- Agent really use wetin di tool return? (**tool-output utilization**)

### Three quality layers wey complement each oda

Dem no dey compete wit each oda — production agent dey use all three:

| Layer | Question wey e dey answer | Cost | When e dey run | Wetin we cover for |
|-------|--------------------|------|--------------|------------|
| **Observability / tracing** | *Wetin agent do, step by step?* | Telemetry ingestion and retention fit cost money | Continuously for production, after setup | Dis lesson |
| **Smoke tests** | *Agent dey reachable and e dey follow im basic prompt??* | One or more live model calls | Manually after deployment for dis course | [Lesson 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluations** | *How **good** responses be?* | Slower, model-metered | On demand / every night / before release | Dis lesson |

Smoke tests answer "e break?"; evaluations answer "e good?" You need both.

---

## Wetin you need first

1. Finish [Lesson 2](../lesson-2-agent-development/README.md) (agents + vector store).
2. A **Microsoft Foundry** project wey get di **Foundry User** role and chat deployment for di judge. Check di [cloud evaluation prerequisites](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** don authenticate: `az login`.
4. **Python 3.12+** and di Lesson 2 virtual environment don activate. From di repository root:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Use again di repository-root `.env`:

   | Variable | Purpose |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Your Foundry project endpoint (`https://<account>.services.ai.azure.com/api/projects/<project>`). Di agents dey read am from `FoundryChatClient` **and** di evaluation helper. |
   | `FOUNDRY_MODEL` | Model deployment wey di **agents** dey run on (for example, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Deployment for coding requests (dey use as default `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Di employee-directory vector store wey dem create for Lesson 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Model deployment wey dem use **for di evaluators** (dey use as default `FOUNDRY_MODEL`, then `gpt-5.1`) |

> Di evaluators self dey use model, so `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> na dis one dey control which deployment dey do di judging — e no need be di same model wey your
> agents dey use.

---

## Di workflow wey we dey evaluate

To evaluate something, first you need run am. Dis lesson dey use again di **Developer Onboarding**
multi-agent workflow: one **triage** coordinator dey hand off work to three specialists.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Dem build di workflow wit Microsoft Agent Framework **handoff** orchestration. Di main
idea for evaluation na say **dem dey save every agent turn on di server** and identify am wit one
`response_id`. Na those IDs we dey give di evaluation service.

---

## Di evaluation pipeline, step by step

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) dey use pipeline wey get six steps. See wetin each step dey do
and why.

### Step 1 — Run di workflow and track response IDs

Di sample dey pass `store=True` for each agent default options and e dey run `workflow.run(query, stream=True)`. For each agent, e dey record each different `AgentResponseUpdate.response_id`. Response ID dey identify one stored model response, no be di whole conversation. Di saved responses na raw
material for evaluation — you dey grade *real* responses wey resemble production, no be responses wey dem generate again
.

### Step 2 — Summarise wetin dem capture

Quick summary dey print how many responses each agent produce, so you fit confirm say di workflow
really use di agents wey you plan to grade.

### Step 3 — Fetch di final responses

For each agent, dem retrieve di last `response_id` through di project OpenAI-compatible
client (`project_client.get_openai_client().responses.retrieve(...)`) so you fit preview di
text wey dem go judge.

### Step 4 — Create di evaluation

Dem create evaluation wit four **built-in Foundry evaluators**:

| Evaluator | `evaluator_name` | Wetin e dey measure |
|-----------|------------------|------------------|
| Relevance | `builtin.relevance` | Di response address wetin di user ask? |
| Groundedness | `builtin.groundedness` | Di response get support from di data dem retrieve/from tools (instead of na hallucination)? |
| Tool-call accuracy | `builtin.tool_call_accuracy` | Dem call di correct tools wit di correct arguments? |
| Tool-output utilization | `builtin.tool_output_utilization` | Agent really use di tool results for im answer? |

Dem initialise each evaluator wit di deployment wey `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Why na these four?** Relevance and groundedness dey measure *answer quality*; di two tool
> evaluators dey measure *agent behaviour* — na di part wey traditional NLP metrics no dey measure at all. For
> system wey dey use tools and multiple agents, tool metrics na often where real regressions dey hide.

### Step 5 — Run di evaluation

Dem pass di captured `response_id`s to `evals.runs.create(...)` as di data source. Di
service dey replay every stored response through all evaluators.

### Step 6 — Monitor and read results

When e finish, di sample dey print di result counts and one
**`report_url`** — direct link go Foundry portal wey you fit check scores for each metric,
pass/and fail counts, plus individual responses wey dem judge. If di run fail or dem cancel am, e go raise error. Di sample stop polling after 15 minutes; e no **cancel** di cloud run. Use di ID wey e print to check di portal.

---

## Run am

```bash
python lesson-3-agent-evals/agent-evals.py
```

By default, e dey evaluate di first example query
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dem include two more example queries for learning and coding
inside `run_evaluation_workflow()` — change di `query` variable to try routing scenarios
wey go exercise more agents for one run.

Expected console flow:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observability and tracing

Evaluations dey tell you *how good* di responses be; **observability** dey tell you *wetin happen*
wey produce dem. Di evaluation script dey use stored response IDs and e no enable tracing or need Application Insights resource. If you wan enable am, connect Application Insights to di project, install di optional exporter for your virtual environment, and enable am once for `create_agents`, just after you don create `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Use tracing to investigate bad score: for example, employee agent call file search at all? No record sensitive content if na real employee data. Telemetry ingestion and retention fit cost money.

---

## From "runs" to "good": how to use am for practice

- **Pre-release gate.** Run evaluations against fixed set of queries wey represent real use before
  you promote new prompt or model. Compare scores wit di previous version — treat any drop as
  regression.
- **Nightly quality signal.** Schedule evaluation to catch drift wey data or dependency
  changes cause.
- **Pair am wit smoke tests.** Run di [Lesson 4 smoke test](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  against deployed endpoint. Use evaluations on schedule or before release for deeper quality check; for dis course, neither live check dey run automatically for every merge.

---

## SDK compatibility note

Di sample dey use di project-scoped OpenAI client and di [stored response evaluation contract](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Keep di course pinned dependencies when you follow di walkthrough. If tool-specific metric no get score, check whether di response really contain tool call or im output; reply wey only hand off no be complete answer.

Di OpenAI client library fit show deprecation warning about OpenAI Evals API. Dis sample dey call **your Foundry project endpoint**, no be `api.openai.com`; use di Microsoft Foundry guide above for di Azure service contract.

---

## Wetin to do next

Evaluation no stop after launch. [Lesson 12](../lesson-12-production-monitoring/README.md) dey score live traffic wit continuous evaluation, [Lesson 9](../lesson-9-agent-optimizer/README.md) dey use evaluation dataset to improve agent automatically (preview), and [Lesson 13](../lesson-13-agent-cicd/README.md) dey turn evaluations and smoke tests into pull request gates.

---

## Resources

- [Evaluate generative AI models and applications (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Built-in evaluators for generative AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observability in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Agent handoff orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use di Microsoft Copilot harness wit prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents wey Microsoft Copilot harness power for Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration wit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Agent tracing overview and cost considerations](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->