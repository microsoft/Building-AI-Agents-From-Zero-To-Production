# Lesson 12: Monitor agents in production (tracing, KQL, continuous evaluation)

> **Status:** checked 10 December 2026. Server-side tracing is generally available; client-side
> tracing, continuous evaluation and Evaluation Alerts are **(preview)**. Steps that were run
> against a live Microsoft Foundry project are listed in **What is validated**.

[Lesson 3](../lesson-3-agent-evals/README.md) taught you to evaluate an agent before launch and
introduced observability. This lesson is about **after launch**: you find out what real users
experience, how fast and how expensive it is, and whether quality drifts, without reading logs by hand.

## What you'll learn

- Connect a workspace-based **Application Insights** resource to a Foundry project so every agent run produces traces.
- Add **client-side tracing** (preview) so your own code and the agent run share one trace ID.
- Query the telemetry with **KQL**: recent runs, latency percentiles, error rate, token usage and cost.
- Attach a **continuous evaluation rule** (preview) so a sample of live responses is scored automatically, then read the scores.
- Know what `azd ai agent monitor` does (hosted agents only) and where alerts fit.

## Prerequisites

- Lessons 1-3 done; a Microsoft Foundry project with a `gpt-5.1` deployment; `az login` done.
- Python 3.12+ and `pip install -r requirements.txt` at the repository root, plus
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Rights to create an Application Insights resource and a Log Analytics workspace, **Log Analytics Reader**
  on them to run queries, and **Foundry User** for the project's managed identity (needed by evaluation rules).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` and fill in the placeholders.

## 1. Connect Application Insights to the project

Create a Log Analytics workspace and a workspace-based Application Insights resource, then connect it:
in the Foundry portal choose **Operate > Admin** (or **Build > Agents > Traces**) and **Connect** an
Application Insights resource. Server-side traces for prompt and hosted agents then flow automatically;
you add no code.

The portal does this in one click. To script it, create the resources with `az`, then add a project
connection of category `AppInsights` (the connection is a child of the project in ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Put the connection string in `.env` as `APPLICATIONINSIGHTS_CONNECTION_STRING` and the component's ARM id as
`APPINSIGHTS_RESOURCE_ID`. Creating the App Insights resource also creates a *Failure Anomalies* smart-detector
alert rule in your resource group; remember it in [Clean up](#clean-up).

## 2. Create the agent and emit traces

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (client-side tracing, **preview**) configures the Azure Monitor exporter, asks three
questions through the project Responses endpoint and prints a **Trace ID**. Requests must go through the
project endpoint with an `agent_reference`, otherwise continuous evaluation cannot see them.
Prompts and answers are **not** recorded unless you pass `--record-content`; use that only in development.
`--entra-auth` exports with your Entra identity instead of the connection-string key (not live-verified).

Telemetry takes a few minutes to appear in Application Insights. Wait once, then query. Right after you
connect Application Insights, the service can take several minutes to start routing server-side spans to it:
in the live check, the first three runs sent straight after connecting produced client-side spans only, and
runs sent later produced both. If the server-side spans are missing, send more questions after a short wait.

## 3. Query the telemetry with KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

The prices above are placeholders; use the current figures from the Foundry pricing page.
Agent spans land in the `dependencies` table. The fields the queries use, all observed in a live run:

| Field in `customDimensions` | Meaning |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Which agent and version produced the span |
| `gen_ai.request.model`, `gen_ai.response.model` | Model asked for and model that answered (the response carries a date suffix) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens per model call, on `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Join a trace to a conversation or a response |

Two things that surprise people:

- **Each run appears twice.** The service emits `invoke_agent <name>:<version>` and, with client-side tracing,
  your process emits `invoke_agent <name>`. The service span has `gen_ai.agent.version`; the run, volume and
  error queries keep only that one so each run is counted once.
- **Model names carry a date suffix** (for example `gpt-5.1-2025-11-13`), so group by model, not by deployment name.

Observed on the live run (3 questions): `chat` p50 about 1.7 s, service `invoke_agent` p50 about 2.5 s, and
266 input plus 505 output tokens. The error query returned no rows because nothing failed. Tool-call
failure queries (`execute_tool`) are written the same way but were **not live-verified**: the demo agent has no tools.

## 4. Score live traffic with continuous evaluation (preview)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

The rule fires on `responseCompleted`, samples a percentage of responses (`--sampling-rate`) and caps cost with
`--max-hourly-runs` (the service default is 100 runs an hour). Each sampled response becomes one evaluation
run scored by the evaluators (default: relevance, task adherence, violence). Use a low sampling rate in real
traffic. A `scheduled` variant (`--interval-hours`, `--max-traces`) scores recent traces on a timer; it is
**preview** and was **not live-verified**.

Live result: three responses produced three completed runs. The off-topic request the agent correctly
refused scored 1.0 on relevance and failed that threshold. That is a reminder to read failures before you
act on them: a refusal can be the right behaviour.

**Which API?** The course uses `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
because that is what the Learn continuous-evaluation page documents today. The OpenAI SDK prints a
`DeprecationWarning` that the Evals API is deprecated, and Learn does not mention it. Re-check the page
before you build on this; this lesson does not guess a replacement.

## 5. Watch live logs with `azd ai agent monitor`

For a **hosted** agent (Lessons 4, 5 and 8) you can stream container logs:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

It does not work for the prompt agent in this lesson. The flags were checked against `azd ai agent monitor
--help` (azd agents 1.3.1) but the command was **not live-verified**.

## 6. Alerts and the dashboard (where next)

Not live-verified, except that creating Application Insights also creates a *Failure Anomalies* alert rule.
The Foundry **Build > Agents > Monitor** tab shows recurring evaluations, scheduled red teaming (preview)
and Evaluation Alerts (preview). Azure Monitor alert rules on your own KQL (for example error rate above
a threshold) are the next step; build them from the queries in `kql_queries.py`.

## What is validated

Validated on 10 December 2026 with azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 and openai 3.63.0, against a live project:
creating the resources, the project connection, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` and `errors` with the final filter on `gen_ai.agent.version`, checked
against a raw count of both span kinds; `trace`, `latency` and `tokens` on an earlier run),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) and cleanup.
The `errors` query returned no rows because nothing failed, so its failure path was not exercised live.
**Not live-verified:** the scheduled rule, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
tool-call failure queries, alert rules and the portal views. The offline tests in
`tests/test_production_monitoring.py` need no network.

## Clean up

Delete in this order. Scheduled rules first so they stop billing:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Troubleshooting

| Symptom | Fix |
|---|---|
| Queries return no rows | Wait a few minutes after the run; confirm the time window and `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Slow machine; set `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Evaluation runs end as failed | Call the agent through the project Responses endpoint with an `agent_reference`. |
| Evaluation rule is denied | Give the project managed identity **Foundry User** on the Foundry resource. |
| Query is forbidden | Add **Log Analytics Reader** (and Privileged Monitoring Data Reader for protected tables). |
| HTTP 429 from the query API | The helper backs off and retries; reduce the window. |
| Counts look doubled | You are counting client and service spans; filter on `gen_ai.agent.version`. |

## Sources

- [Set up tracing for Foundry agents](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Client-side tracing (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Continuous and scheduled evaluation (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Monitor agents dashboard](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Next steps

- Use these signals to improve the agent in [Lesson 9](../../../lesson-9-agent-optimizer).
- Gate releases on evaluations and ship safely in [Lesson 13](../../../lesson-13-agent-cicd).
- Schedule recurring or event-driven runs with [Lesson 10: routines](../lesson-10-routines/README.md) (preview).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->