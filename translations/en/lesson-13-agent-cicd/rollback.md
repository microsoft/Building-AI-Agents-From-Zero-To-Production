# Roll back a hosted agent

A hosted agent version is immutable, and version numbers are never reused. A rollback is therefore a **routing change**: point the agent's endpoint at the last good version. Nothing is rebuilt or redeployed, and the bad version stays available for diagnosis.

> **Status:** checked 10 December 2026 with azd 1.40.2 and the `azure.ai.agents` extension 1.3.1. Parts of the Learn guidance for hosted-agent CI/CD are marked **(preview)**, so commands and output can change. This runbook is part of [Lesson 13](README.md).

## Before you start

You need three things:

- The **agent name** (the `name` of the service in `azure.yaml`) and the **service name** (the key under `services:`). In the lesson they are `dev-onboarding` for both. The `azd ai agent` commands take the service name. azd stops with `no azure.ai.agent service named '<agent-name>' found in azure.yaml` when you give it an agent name that differs from the service name. The request URLs below use the agent name.
- The **last good version number**. The failed run's job summary lists it as `Previous version`. You can also read it in the Foundry portal.
- The azd environment for the stage you are fixing, created with `azd env new` or selected with `azd env select <environment>`, and signed-in credentials for the project.

## 1. Pin the endpoint to the good version

The endpoint serves the newest version unless a version selector says otherwise. Add a selector to the service in `azure.yaml`. Use a literal version number, a single rule, and 100 percent of the traffic. azd does not expand `${VAR}` references inside this block.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Apply it. This does not create a new version:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

The pipeline's **Put the previous version back** step does the same thing automatically when a step after the promotion fails, and it reports a warning. That step only restores the previous version. It never deletes the candidate.

## 2. Check what the endpoint serves

Read the selector back. The output must show one rule, for the good version, at 100 percent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Then confirm with a real request. Send one **without** a session, because a session that is pinned to a version stays on that version while its compute runs. The response names the version that answered in `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Finally, replay the smoke cases the same way the pipeline does ([Step 2 of the lesson](README.md#step-2-replay-the-smoke-cases)). They send no version, so they test the route your clients use.

## 3. Understand who is still on the bad version

- **New requests** follow the endpoint, so they reach the good version as soon as the update succeeds.
- **Sessions pinned to a version** keep running on it. After the idle timeout (15 minutes by default) such a session resumes on the endpoint's version.

## 4. Fix it for good

A re-pin is a stopgap. When you know the cause, ship the fix through the pipeline:

1. Revert or fix the change on `main`. The pipeline then deploys a **new** version, pins production to whatever is live now, smoke tests the candidate, and promotes it after approval.
2. Do not re-run the workflow run of an older commit. Its first step stops on purpose when `main` has a newer commit, so a stale run can never overwrite a newer release.
3. Write the version number and the reason in the release record (the pull request or an issue). A manual re-pin is not stored in git, because the pipeline edits `azure.yaml` only in the runner's copy.

## Delete a bad version only as cleanup

Deleting a version is not a rollback, because it does not change what the endpoint serves. Once the endpoint is safely pinned and the version is no longer needed, delete just that version:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Without `--version`, the command deletes the whole agent and all of its versions. `--force` ends active sessions and is required as consent when you run with `--no-prompt`.

## When the route will not move

| Symptom | Likely cause | What to do |
| --- | --- | --- |
| `endpoint update` asks you to confirm a change | azd asks for consent to a breaking change. `--force` skips the confirmation. | Read the message, then pass `--force` if the change is the one you intend. |
| `endpoint show` still lists the bad version | The rule was not saved in the `azure.yaml` that azd read. | Check you are in the agent folder and the service name matches, then update again. |
| Requests still come from the bad version | The caller is using a session pinned to that version. | Start a new session, or wait for the idle timeout. |
| `azd ai agent show` fails | It reads values that `azd deploy` writes to the azd environment, and this environment has none yet. | Use `azd ai agent endpoint show`. It works on a fresh environment. |
| The pipeline did not restore the version | The failure happened before the promotion, so production was never moved. | Nothing to do. Check the endpoint to be sure. |

## See also

- [Lesson 13: Ship agents with CI/CD](README.md)
- [Manage hosted agents](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promote hosted agents to production with the Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->