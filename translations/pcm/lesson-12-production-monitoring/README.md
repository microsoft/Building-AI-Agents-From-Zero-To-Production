# Lesson 12: Monitor agents for production (tracing, KQL, continuous evaluation)

> **Status:** checked 10 December 2026. Server-side tracing don generally dey available; client-side
> tracing, continuous evaluation and Evaluation Alerts dey **(preview)**. Steps we run
> for live Microsoft Foundry project dey listed for **Wetin we validate**.

[Lesson 3](../lesson-3-agent-evals/README.md) teach you how to evaluate agent before launch and
introduce observability. This lesson na about **after launch**: you go find out wetin real users
dey experience, how fast e dey and how much e dey cost, and whether quality dey drop, without you reading logs by hand.

## Wetin you go learn

- Connect workspace-based **Application Insights** resource to Foundry project so every agent run go produce traces.
- Add **client-side tracing** (preview) so your own code and agent run go share one trace ID.
- Use **KQL**: query the telemetry for recent runs, latency percentiles, error rate, token usage and cost.
- Attach **continuous evaluation rule** (preview) so dem go score sample of live responses automatically, then read the scores.
- Know wetin `azd ai agent monitor` dey (hosted agents only) and where alerts dey come in.

## Wetin you need before you start

- Finish Lessons 1-3; get Microsoft Foundry project wey get `gpt-5.1` deployment; `az login` finish.
- Python 3.12+ and `pip install -r requirements.txt` for repository root, plus
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Permission to create Application Insights resource and Log Analytics workspace, **Log Analytics Reader**
  for dem to run queries, and **Foundry User** for managed identity of the project (wey evaluation rules need).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` and fill the placeholders.

## 1. Connect Application Insights to the project

Create Log Analytics workspace and workspace-based Application Insights resource, then connect am:
for Foundry portal, choose **Operate > Admin** (or **Build > Agents > Traces**) and **Connect** one
Application Insights resource. Server-side traces for prompt and hosted agents go flow automatically after dat;
you no need add any code.

The portal dey do am with one click. To use script, create the resources with `az`, then add project
connection wey get category `AppInsights` (the connection na child of the project for ARM):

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

Put the connection string inside `.env` as `APPLICATIONINSIGHTS_CONNECTION_STRING` and the component ARM id as
`APPINSIGHTS_RESOURCE_ID`. When you create App Insights resource, e go also create *Failure Anomalies* smart-detector
alert rule for your resource group; remember am for [Clean up](#clean-up).

## 2. Create agent and send traces

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (client-side tracing, **preview**) go set up Azure Monitor exporter, ask three
questions through project Responses endpoint and print **Trace ID**. Requests must pass through
project endpoint with `agent_reference`, otherwise continuous evaluation no go see dem.
Dem no dey record prompts and answers **at all** unless you pass `--record-content`; use am only for development.
`--entra-auth` exports with your Entra identity instead of the connection-string key (we no verify am live).

E fit take some minutes before telemetry show for Application Insights. Wait once, then run query. Just after you
connect Application Insights, the service fit take several minutes before e start routing server-side spans there:
for the live check, the first three runs we send immediately after connecting produce client-side spans only, but
runs we send later produce both. If server-side spans no dey show, send more questions after small wait.

## 3. Query telemetry with KQL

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

The prices above na placeholders; use the current figures from Foundry pricing page.
Agent spans dey enter `dependencies` table. The fields wey the queries use, and we observe all of dem for live run:

| Field for `customDimensions` | Meaning |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Which agent and version produce the span |
| `gen_ai.request.model`, `gen_ai.response.model` | Model wey we request and model wey answer (the response get date suffix) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens for each model call, on `chat` spans |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Connect trace to conversation or response |

Two things wey fit surprise people:

- **Each run dey show two times.** The service dey emit `invoke_agent <name>:<version>` and, when you use client-side tracing,
  your process dey emit `invoke_agent <name>`. The service span get `gen_ai.agent.version`; the run, volume and
  queries for errors dey keep only that one so each run count once.
- **Model names get date suffix** (for example `gpt-5.1-2025-11-13`), so group by model, no be by deployment name.

Wetin we observe for live run (3 questions): `chat` p50 na about 1.7 s, service `invoke_agent` p50 na about 2.5 s, and
266 input plus 505 output tokens. The error query no return any rows because nothing fail. Queries for tool-call
failures (`execute_tool`) follow the same pattern, but we **no verify am live**: the demo agent no get tools.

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

The rule dey run on `responseCompleted`, sample some percentage of responses (`--sampling-rate`) and limit cost with
`--max-hourly-runs` (the service default na 100 runs per hour). Each response wey e sample become one evaluation
run wey the evaluators score (default: relevance, task adherence, violence). Use low sampling rate for real
traffic. One `scheduled` variant (`--interval-hours`, `--max-traces`) dey score recent traces on schedule; e dey
**preview** and we **no verify am live**.

Live result: three responses produce three completed runs. The agent correctly
refuse the request wey no relate to the topic, and e score 1.0 for relevance and fail that threshold. This remind us to read failures before we
act on dem: refusal fit be the correct thing to do.

**Which API??** The course use `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
because na wetin the Learn continuous-evaluation page document today. The OpenAI SDK print
`DeprecationWarning` we say Evals API don deprecate, and Learn no mention am. Check the page again
before you build on top of this; this lesson no dey guess replacement.

## 5. Watch live logs with `azd ai agent monitor`

For **hosted** agent (Lessons 4, 5 and 8) you fit stream container logs:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

E no work for the prompt agent for this lesson. We check the flags against `azd ai agent monitor
--help` (azd agents 1.3.1) but we **no verify the command live**.

## 6. Alerts and dashboard (wetin come next)

We no verify am live, except say creating Application Insights also create *Failure Anomalies* alert rule.
The Foundry **Build > Agents > Monitor** tab dey show recurring evaluations, scheduled red teaming (preview)
and Evaluation Alerts (preview). Azure Monitor alert rules wey use your own KQL (for example, error rate wey pass
one threshold) na the next step; build dem from the queries for `kql_queries.py`.

## Wetin we validate

We validate am on 10 December 2026 with azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 and openai 3.63.0, against live project:
creating the resources, project connection, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` and `errors` with the final filter on `gen_ai.agent.version`, we check am
against raw count of both span types; `trace`, `latency` and `tokens` for an earlier run),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) and clean up.
The `errors` query no return any rows because nothing fail, so we no test the failure path live.
**We no verify am live:** the scheduled rule, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
tool-call failure queries, alert rules and portal views. The offline tests for
`tests/test_production_monitoring.py` no need network.

## Clean up

Delete dem in this order. Delete scheduled rules first so dem stop charging:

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

| Problem | Solution |
|---|---|
| Queries no return any rows | Wait some minutes after the run; check the time window and `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Machine slow; set `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Evaluation runs finish as failed | Call the agent through project Responses endpoint with `agent_reference`. |
| Dem deny evaluation rule | Give the project managed identity **Foundry User** for the Foundry resource. |
| Query dey forbidden | Add **Log Analytics Reader** (and Privileged Monitoring Data Reader for protected tables). |
| HTTP 429 from query API | The helper dey wait small before e retry; make the window smaller. |
| Counts look like say dem double | You dey count client and service spans; filter on `gen_ai.agent.version`. |

## Sources

- [Set up tracing for Foundry agents](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Client-side tracing (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Continuous and scheduled evaluation (preview)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Monitor agents dashboard](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Wetin to do next

- Use these signals to improve agent for [Lesson 9](../../../lesson-9-agent-optimizer).
- Use evaluation to gate releases and ship safely for [Lesson 13](../../../lesson-13-agent-cicd).
- Schedule recurring or event-driven runs with [Lesson 10: routines](../lesson-10-routines/README.md) (preview).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->