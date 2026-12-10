---
name: foundry-routines
description: >-
  Help a learner run a Microsoft Foundry agent automatically from a trigger with routines
  (preview) — create one-time, recurring (cron) and event-based routines with `azd ai routine` or
  the azure-ai-projects beta SDK, inspect runs, pause, and always delete them. Use for Lesson 10
  tasks: scheduling an agent, routine YAML definitions, dispatch identity, and routine cost safety.
---

# Run agents on a schedule or an event with routines (preview)

Guidance for Lesson 10. A **routine** pairs one **trigger** (when) with one **action** (invoke one
Foundry agent). Foundry queues the call, runs the agent and stores a run record.

## Guardrails (always apply)
- **Preview.** Say so. Needs the `azure.ai.routines` azd extension or `azure-ai-projects` 2.11.0 with
  `AIProjectClient(..., allow_preview=True)` and `client.beta.routines`. Not available in UK West,
  Switzerland West, Japan West, UAE North or Norway East. Link the preview terms.
- **A routine keeps firing, and spending tokens, until it is deleted.** Show the delete command
  with every create command. Delete routines before the agent they call. Prefer `enabled: false`
  for examples and `disable` over leaving something unattended.
- Never put endpoints, subscription IDs, connection IDs or tokens in files. Use `<project-endpoint>`
  style placeholders; give the SDK the endpoint through `FOUNDRY_PROJECT_ENDPOINT`.
- Models: `gpt-5.1` for the target agent; read the deployment name from an environment variable.
- The CLI verb is singular: `azd ai routine`.

## Concepts a learner should grasp
1. **Triggers.** `schedule` (cron, minimum interval 5 minutes, needs `time_zone`), `timer` (one-shot,
   `at` is ISO 8601 with a UTC offset), `github_issue` (opened/closed, needs a connection) and
   `custom` with the `teams` provider. One trigger and one action per routine.
2. **Actions.** `invoke_agent_responses_api` (prompt agents and hosted agents with Responses; resume
   with `conversation`) and `invoke_agent_invocations_api` (hosted agents with Invocations; resume
   with `session_id`). Workflow agents are not supported. `action.input` is the prompt.
3. **Identity.** Default is the agent identity. `authorization.identity: creator` is a create-time
   opt-in and cannot be changed by update. Needs Foundry User or higher on the project.
4. **Not the same as** an A2A call (Lesson 7: a peer agent calls another agent on demand), a CI job
   (you own the runner), or a hosted agent's own loop (code you run). A routine only starts an agent.
5. **Acknowledged is not completed.** Dispatch means "enqueued"; read the run phase.

## Worked example in this repo
- `lesson-10-routines/standup_agent.py` — create, smoke-test and delete the tiny prompt agent.
- `lesson-10-routines/manage_routines.py` — create (with validation and `--dry-run`), list, show,
  runs, enable, disable, dispatch, delete through the SDK.
- `lesson-10-routines/routines/*.yaml` — cron, one-time, disabled and creator-identity definitions.

## How to help
- Start with: does this need a schedule or event, or should a person or another agent call it?
- Test with `dispatch` before waiting for a schedule. Inspect `run list` / `runs`.
- A rejected cron: check five fields, interval of at least five minutes, and a `time_zone`.
- Field-name drift: check the live `show` output before advising on field names.
- Finish every session with the routine delete, then the agent delete.

## Validate
- Offline: `python -m unittest -v tests.test_routines` from the repository root.
- Live steps need a preview-enabled project and are not exercised by CI.

## References
- `lesson-10-routines/README.md`
- [Automate agents with routines](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
