# Lesson 10: Run agents on schedule or when event happen with routines (preview)

> **Preview.** Routines and the `azd ai routine` extension dey preview and fit change. Dem check dis lesson against Microsoft Learn and di live service on 10 December 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Up till now, na you dey start every agent run. A **routine** dey tell Microsoft Foundry make e call agent for you when trigger fire: for one time, for cron schedule, or when event come. For dis lesson, you go build small "standup digest" agent, run am from one-time routine and cron routine, check di runs, and delete everything.

## Wetin dem verify

| Part | Status |
|------|--------|
| Offline tests (`tests/test_routines.py`): YAML schema, cron minimum, helper logic, README commands, no identifiers | E pass locally; CI dey run dem for every pull request |
| Create agent and routines with Python SDK; one-time routine and `*/5` cron routine each fire and finish; `enable`, `disable`, `dispatch`, `list`, `delete` | Live run on 10 December 2026 |
| `azd ai routine create --file`, `show`, `delete` | Live run. `list` return "No routines found" even though routines dey; use di SDK `list` (see [Troubleshooting](#troubleshooting)) |
| Read agent reply for routine run | **No verify.** Di run record get `response_id`, but when we try fetch am from Responses API e return 404 for our test |
| Event triggers (`github_issue`, Teams `custom`) | **No run.** Dem need GitHub or Teams connection; na Learn alone we use describe dem |
| `azd ai routine update`, and `create` with `--trigger/--at/--time-zone` flags | **No live run** |

## Wetin you go learn

- Explain wetin routine be, and wetin e no be.
- Choose trigger (one-time, recurring, event) and follow di limits.
- Write routine as YAML file or create am from command line or Python.
- Read run history, pause routine, and **delete am** so e go stop to spend tokens.

## Wetin you need first

- Lessons 1-2 (prompt agent) and, for hosted case, [Lesson 4](../lesson-4-agentdeployment/README.md) and [Lesson 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry project wey get `gpt-5.1` deployment, for one [supported region](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (no be UK West, Switzerland West, Japan West, UAE North or Norway East).
- Di **Foundry User** role (or higher) for di project.
- Python 3.12+, Azure CLI (`az login`) and Azure Developer CLI (`azd`) wey get routines extension: `azd ext install azure.ai.routines`.

> **Cost.** Routine go keep firing, and every time e fire e go run model, until you delete am. Delete every routine wey you create. Put di [Clean up](#clean-up) section for front of your mind, no be last.

## 1. Wetin routine be

Routine na rule wey dem store: **one trigger** plus **one action**. When trigger fire, Foundry dey call your agent with di input wey you store. Routine no be:

| E no be | Why |
|-----------|-----|
| An [A2A](../lesson-7-multi-agent-a2a/README.md) call | A2A na one agent dey call another one while you dey wait. Routine no get caller: na di platform go be caller, later. |
| CI job or cron for your machine | E dey run for Foundry, with agent identity, even when your laptop off. |
| Hosted agent own loop | Hosted agent dey run your code when person call am. Routine decide *when* to call am. Di reminder tool wey hosted agent alone fit use, dey allow agent schedule itself instead. |

### Triggers

| Trigger `type` | Wen e fire | Limits |
|----------------|-------|--------|
| `schedule` | For 5-field cron expression | At least 5 minutes between runs (di service go reject am `*/2 * * * *`); `time_zone` needed (IANA or Windows name) |
| `timer` | Once, for ISO 8601 time with UTC offset | Na one time only; e no dey repeat |
| `github_issue` | When person open or close issue | E need GitHub connection, owner, repository and `issue_event` |
| `custom` (Teams) | When new message enter channel | E need Teams connection and channel details |

### Action, input and identity

- Di action na `invoke_agent_responses_api` (Responses protocol) or `invoke_agent_invocations_api`. Name di target with exactly one of `agent_name` or `agent_endpoint_id`. Prompt and hosted agents dey work; workflow agents no dey work.
- `input` na wetin di agent go receive. For event triggers, event payload go replace am.
- By default, routine dey run as **agent identity**. `authorization.identity: creator` dey run am as you, but you fit set am only when you create routine.
- Dem dey retry dispatch wey fail (up to 5 attempts). Dem dey mark run complete when agent endpoint accept di call with 2xx status, no be when di agent finish im work.

### YAML file abi command line?

| Use | When |
|-----|------|
| YAML file (`--file`, or `manage_routines.py create FILE`) | Easy to review, repeat, and put for source control |
| Flags (`azd ai routine create --trigger ...`) | Quick experiment |

**Field names dey different for each tool.** Di files for [`routines/`](../../../lesson-10-routines/routines) dey use camelCase names `azd` dey expect (`cronExpression`, `timeZone`, `agentName`). `azd` reject snake_case inside `--file` for our test. REST API and Python SDK dey use snake_case (`cron_expression`), so `manage_routines.py` dey convert am for you.

## 2. Create target agent

Di sample agent na instructions only: e dey turn small notes into three-bullet standup digest. Set endpoint, then create am.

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

## 3. Preview routine without sending am

`--dry-run` dey validate di file (cron minimum, time zone, one trigger, one agent field) and print di SDK body. E no create anything.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Run once, five minutes from now

`--run-in-minutes` dey replace placeholder date for file with "now plus N minutes" for UTC.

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

Immediately after creation, `runs` dey already show one run, `Running` wey dey for phase `queued`. Run am again after di time pass: e go become `Finished` / `completed`, with `attempt_source` `timer_delivery`, one `response_id` and one `task_id`. For our test, di run end around one second after im trigger time.

Fire routine anytime with `dispatch`; input na only for dis run:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Run on schedule, then pause am

Create weekday routine, list am, then disable am and enable am again. Disabled routine no dey fire.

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

Di two `*.disabled.yaml` files show routines wey dem create with `enabled: false`: Friday wrap-up, and one wey dey use `authorization.identity: creator`. Create dem disabled, read dem with `show`, and enable dem only when you really mean am.

## 6. Do di same with `azd`

`azd` dey read di same files. Di commands need project endpoint (`-p`, or `azd ai project set`) and session wey person sign in `az` For slow machine, first call fit fail with sign-in error until Azure CLI token dey cached; run `az account get-access-token` once and try again.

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

Flags na for quick experiments, for example `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. You fit set trigger type, action type and dispatch identity only when you create am; `update` dey change di rest. Run `azd ai routine create --help` for full list.

## Clean up

Delete **routines first, then di agent**. Routine wey you leave behind go keep firing at agent wey no dey again, or go keep spending tokens if e dey. Names wey dem never create go simply report "not found".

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

`list` suppose show say nothing wey belong to you dey before you delete agent.

## Test di offline parts

From repository root: `python -m unittest discover -v -s tests -p test_routines.py`. E no need Azure access.

## Troubleshooting

| Problem | Cause and fix |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron interval wey less than 5 minutes. Use `*/5` or slower. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | You give di `azd` create command a snake_case file. Use camelCase, or create am with `manage_routines.py`. |
| `azd` fail with `AzureDeveloperCLICredential: exit status 1` | Slow `az` token fetch. Run `az account get-access-token` once, then try again. |
| `azd ai routine list` dey say "No routines found" | Dem see am for 1.0.0 while service get routines. Use `python manage_routines.py list`. |
| One-time routine no dey fire | `at` dey in the past, no get UTC offset, or routine dey disabled. |
| 404 when fetching run `response_id` | Dem see am for our test; read run record from `runs` instead. |
| Permission error | You need Foundry User or higher for di project. |

## Wetin to do next

- Watch routine runs, cost and failures for [Lesson 12: production monitoring](../lesson-12-production-monitoring/README.md).
- Compare am with agent-to-agent calls for [Lesson 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Sources

- [Run agents with routines (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Reminder tool for hosted agents (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->