# Lesson 10: Run agents on a schedule or an event with routines (preview)

> **Preview.** Routines and the `azd ai routine` extension are in preview and can change. This lesson was checked against Microsoft Learn and the live service on 10 December 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

So far you started every agent run yourself. A **routine** tells Microsoft Foundry to invoke an agent for you when a trigger fires: at a time, on a cron schedule, or when an event arrives. In this lesson you build a tiny "standup digest" agent, run it from a one-time routine and a cron routine, inspect the runs, and delete everything.

## What is validated

| Part | Status |
|------|--------|
| Offline tests (`tests/test_routines.py`): YAML schema, cron minimum, helper logic, README commands, no identifiers | Pass locally; CI runs them on every pull request |
| Creating the agent and routines with the Python SDK; a one-time routine and a `*/5` cron routine each fired and finished; `enable`, `disable`, `dispatch`, `list`, `delete` | Run live on 10 December 2026 |
| `azd ai routine create --file`, `show`, `delete` | Run live. `list` returned "No routines found" while routines existed; use the SDK `list` (see [Troubleshooting](#troubleshooting)) |
| Reading the agent's reply for a routine run | **Not verified.** The run record gives a `response_id`, but fetching it from the Responses API returned 404 in our test |
| Event triggers (`github_issue`, Teams `custom`) | **Not run.** They need a GitHub or Teams connection; they are described from Learn only |
| `azd ai routine update`, and `create` with `--trigger/--at/--time-zone` flags | **Not run live** |

## Learning objectives

- Explain what a routine is, and what it is not.
- Choose a trigger (one-time, recurring, event) and respect its limits.
- Write a routine as a YAML file or create it from the command line or Python.
- Read run history, pause a routine, and **delete it** so it stops spending tokens.

## Prerequisites

- Lessons 1-2 (a prompt agent) and, for the hosted case, [Lesson 4](../lesson-4-agentdeployment/README.md) and [Lesson 5](../lesson-5-hosted-agents-production/README.md).
- A Microsoft Foundry project with a `gpt-5.1` deployment, in a [supported region](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (not UK West, Switzerland West, Japan West, UAE North or Norway East).
- The **Foundry User** role (or higher) on the project.
- Python 3.12+, the Azure CLI (`az login`) and the Azure Developer CLI (`azd`) with the routines extension: `azd ext install azure.ai.routines`.

> **Cost.** A routine keeps firing, and every firing runs the model, until you delete it. Delete every routine you create. The [Clean up](#clean-up) section comes first in your mind, not last.

## 1. What a routine is

A routine is a stored rule: **one trigger** plus **one action**. When the trigger fires, Foundry calls your agent with the input you stored. A routine is not:

| It is not | Why |
|-----------|-----|
| An [A2A](../lesson-7-multi-agent-a2a/README.md) call | A2A is one agent calling another while you wait. A routine has no caller: the platform is the caller, later. |
| A CI job or cron on your machine | It runs in Foundry, with the agent's identity, even when your laptop is off. |
| The hosted agent's own loop | A hosted agent runs your code when called. A routine decides *when* to call it. The hosted-agent-only reminder tool lets an agent schedule itself instead. |

### Triggers

| Trigger `type` | Fires | Limits |
|----------------|-------|--------|
| `schedule` | On a 5-field cron expression | At least 5 minutes between runs (the service rejects `*/2 * * * *`); `time_zone` required (IANA or Windows name) |
| `timer` | Once, at an ISO 8601 time with a UTC offset | One shot; it does not repeat |
| `github_issue` | When an issue is opened or closed | Needs a GitHub connection, owner, repository and `issue_event` |
| `custom` (Teams) | On a new channel message | Needs a Teams connection and channel details |

### Action, input and identity

- The action is `invoke_agent_responses_api` (Responses protocol) or `invoke_agent_invocations_api`. Name the target with exactly one of `agent_name` or `agent_endpoint_id`. Prompt and hosted agents work; workflow agents do not.
- `input` is what the agent receives. For event triggers the event payload replaces it.
- By default the routine runs as the **agent's identity**. `authorization.identity: creator` runs it as you, but you can set it only when you create the routine.
- Failed dispatches are retried (up to 5 attempts). A run is marked complete when the agent endpoint accepts the call with a 2xx status, not when the agent finishes its work.

### YAML file or command line?

| Use | When |
|-----|------|
| A YAML file (`--file`, or `manage_routines.py create FILE`) | Reviewable, repeatable, goes in source control |
| Flags (`azd ai routine create --trigger ...`) | A quick experiment |

**Field names differ by tool.** The files in [`routines/`](../../../lesson-10-routines/routines) use the camelCase names `azd` expects (`cronExpression`, `timeZone`, `agentName`). `azd` rejected snake_case in `--file` in our test. The REST API and Python SDK use snake_case (`cron_expression`), so `manage_routines.py` converts for you.

## 2. Create the target agent

The sample agent is instructions only: it turns a few notes into a three-bullet standup digest. Set the endpoint, then create it.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Preview a routine without sending it

`--dry-run` validates the file (cron minimum, time zone, one trigger, one agent field) and prints the SDK body. Nothing is created.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Run once, five minutes from now

`--run-in-minutes` replaces the file's placeholder date with "now plus N minutes" in UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Right after creation, `runs` already shows one run, `Running` in phase `queued`. Run it again after the time passes: it becomes `Finished` / `completed`, with `attempt_source` `timer_delivery`, a `response_id` and a `task_id`. In our test the run ended about one second after its trigger time.

Fire a routine on demand with `dispatch`; the input applies to this run only:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Run on a schedule, then pause it

Create the weekday routine, list it, then disable and re-enable it. A disabled routine never fires.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

The two `*.disabled.yaml` files show routines created with `enabled: false`: a Friday wrap-up, and one using `authorization.identity: creator`. Create them disabled, read them with `show`, and enable only when you mean it.

## 6. The same with `azd`

`azd` reads the same files. The commands need a project endpoint (`-p`, or `azd ai project set`) and a signed-in `az` session. On a slow machine the first call can fail with a sign-in error until the Azure CLI token is cached; run `az account get-access-token` once and retry.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Flags are for quick experiments, for example `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. The trigger type, action type and dispatch identity can only be set at creation; `update` changes the rest. Run `azd ai routine create --help` for the full list.

## Clean up

Delete **routines first, then the agent**. A routine left behind keeps firing at an agent that no longer exists, or keeps spending tokens if it does. Names that never got created simply report "not found".

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` should show nothing of yours before you delete the agent.

## Test the offline parts

From the repository root: `python -m unittest discover -v -s tests -p test_routines.py`. It needs no Azure access.

## Troubleshooting

| Symptom | Cause and fix |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron interval under 5 minutes. Use `*/5` or slower. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | You gave the `azd` create command a snake_case file. Use camelCase, or create it with `manage_routines.py`. |
| `azd` fails with `AzureDeveloperCLICredential: exit status 1` | Slow `az` token fetch. Run `az account get-access-token` once, then retry. |
| `azd ai routine list` says "No routines found" | Seen in 1.0.0 while the service had routines. Use `python manage_routines.py list`. |
| A one-time routine never fires | `at` is in the past, has no UTC offset, or the routine is disabled. |
| 404 when fetching a run's `response_id` | Seen in our test; read the run record from `runs` instead. |
| Permission error | You need Foundry User or higher on the project. |

## Next steps

- Watch routine runs, cost and failures in [Lesson 12: production monitoring](../lesson-12-production-monitoring/README.md).
- Compare with agent-to-agent calls in [Lesson 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Sources

- [Run agents with routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Reminder tool for hosted agents (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->