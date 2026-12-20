# Roll back one hosted agent

Version of hosted agent no dey change, and dem no dey use version numbers again. So rollback na **routing change**: point the agent endpoint to the last good version. Dem no rebuild or deploy am again, and the bad version still dey available for checking wetin go wrong.

> **Status:** we check am on 10 December 2026 with azd 1.40.2 and the `azure.ai.agents` extension 1.3.1. Dem mark some parts of the Learn guidance for hosted-agent CI/CD as **(preview)**, so commands and output fit change. This runbook dey part of [Lesson 13](README.md).

## Before you start

You need three things:

- The **agent name** (the `name` name of the service inside `azure.yaml`) and the **service name** (the key under `services:`). For the lesson, dem be `dev-onboarding` for both. The `azd ai agent` commands use the service name. azd go stop with `no azure.ai.agent service named '<agent-name>' found in azure.yaml` when you give am agent name wey different from the service name. The request URLs below use the agent name.
- The **number of the last good version**. The job summary for the failed run show am as `Previous version`. You fit also read am for the Foundry portal.
- The azd environment for the stage wey you dey fix, wey you create with `azd env new` or select with `azd env select <environment>`, and credentials wey you don sign in with for the project.

## 1. Point the endpoint to the good version

The endpoint dey serve the newest version unless version selector talk otherwise. Add selector to the service for `azure.yaml`. Use one direct version number, one rule, and 100 percent of the traffic. azd no dey expand `${VAR}` references wey dey inside this block.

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

Apply am. This no dey create new version:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

The pipeline **Put the previous version back** step dey do the same thing by itself if any step after the promotion fail, and e dey show warning. That step only dey restore the previous version. E no dey ever delete the candidate.

## 2. Check wetin the endpoint dey serve

Read the selector again. The output suppose show one rule for the good version, at 100 percent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Then confirm with real request. Send one **wey no get** session, because session wey dem pin to one version go stay on that version while e dey run. The response go name the version wey answer am inside `agent_reference.version`:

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

Finally, run the smoke tests again the same way the pipeline dey do am ([Step 2 of the lesson](README.md#step-2-replay-the-smoke-cases)). Dem no send any version, so dem dey test the route wey your clients dey use.

## 3. Know who still dey use the bad version

- **New requests** dey follow the endpoint, so dem go reach the good version as soon as the update succeed.
- **Sessions wey dem pin to one version** go continue to run on am. After the idle timeout (15 minutes by default) that kind session go resume on the endpoint version.

## 4. Fix am for good

Pinning am again na temporary fix. Once you know the cause, send the fix through the pipeline:

1. Revert or fix the change for `main`. The pipeline go then deploy one **new** version, pin production to wetin dey live now, test the candidate with smoke tests, and promote am after approval.
2. No run the workflow run for old commit again. The first step dey stop on purpose when `main` get newer commit, so old run no fit ever overwrite newer release.
3. Write the version number and reason for the release record (the pull request or one issue). Dem no dey save manual re-pin for git, because the pipeline dey edit `azure.yaml` only for the runner copy.

## Delete bad version only for cleanup

Deleting version no be rollback, because e no change wetin the endpoint dey serve. Once you don pin the endpoint safely and you no need the version again, delete only that version:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Without `--version`, the command go delete the whole agent and all the versions wey e get. `--force` dey end active sessions and na the consent wey you need when you run with `--no-prompt`.

## When the route no dey change

| Wetin you notice | Wetin fit cause am | Wetin to do |
| --- | --- | --- |
| `endpoint update` dey ask you to confirm change | azd dey ask you to consent to change wey fit break things. `--force` dey skip the confirmation. | Read the message, then pass `--force` if na the change you mean to make. |
| `endpoint show` still dey show the bad version | The rule no save for the `azure.yaml` wey azd read. | Check say you dey inside the agent folder and the service name match, then update again. |
| Requests still dey come from the bad version | The caller dey use session wey dem pin to that version. | Start new session, or wait make the idle timeout reach. |
| `azd ai agent show` dey fail | E dey read values wey `azd deploy` dey write to the azd environment, and this environment never get any values yet. | Use `azd ai agent endpoint show`. E dey work for fresh environment. |
| The pipeline no restore the version | The failure happen before the promotion, so dem never move production. | Nothing to do. Check the endpoint to make sure. |

## See also

- [Lesson 13: Ship agents with CI/CD](README.md)
- [Manage hosted agents](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promote hosted agents to production with Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->