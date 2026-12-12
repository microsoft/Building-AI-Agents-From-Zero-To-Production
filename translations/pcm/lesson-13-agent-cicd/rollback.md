# Roll back hosted agent

Version wey hosted agent get no dey change, and dem no dey use version numbers again. So rollback na **routing change**: point agent endpoint to di last version wey dey work well. Dem no rebuild or redeploy am, and di bad version still dey available make you find out wetin happen.

> **Status:** Dem check am on 10 December 2026 wit azd 1.40.2 and di `azure.ai.agents` extension 1.3.1. Some parts of di Learn guidance for hosted-agent CI/CD dey marked as **(preview)**, so commands and output fit change. Dis runbook na part of [Lesson 13](README.md).

## Before you start

You need three things:

- Di **agent name** (di `name` wey service get for `azure.yaml`) and di **service name** (di key wey dey under `services:`). For di lesson dem na `dev-onboarding` di same for both. Di `azd ai agent` commands dey use service name. azd go stop wit `no azure.ai.agent service named '<agent-name>' found in azure.yaml` if you give am agent name wey no be di same as service name. Di request URLs wey dey below use agent name.
- Di **last good version number**. Di failed run job summary list am as `Previous version`. You fit also read am for Foundry portal.
- Di azd environment for di stage wey you dey fix, wey you create wit `azd env new` or choose wit `azd env select <environment>`, and credentials wey don sign in for di project.

## 1. Pin di endpoint to di good version

Di endpoint dey serve di newest version unless version selector talk say otherwise. Add selector to di service for `azure.yaml`. Use version number wey no go change, one rule, and 100 percent of di traffic. azd no dey expand `${VAR}` references inside dis block.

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

Apply am. Dis one no dey create new version:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Di pipeline **Put di previous version back** step dey do di same thing by itself if any step after promotion fail, and e dey show warning. Dat step only dey restore di previous version. E no dey ever delete di candidate.

## 2. Check wetin di endpoint dey serve

Read di selector again. Di output suppose show one rule for di good version, wit 100 percent:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Den confirm am wit real request. Send one **wey no get** session, because session wey don pin to one version go stay on dat version while e dey run. Di response dey name di version wey answer for `agent_reference.version`:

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

Last, replay di smoke cases di same way wey di pipeline dey do am ([Step 2 of di lesson](README.md#step-2-replay-the-smoke-cases)). Dem no send any version, so dem dey test di route wey your clients dey use.

## 3. Understand who still dey use di bad version

- **New requests** dey follow di endpoint, so dem go reach di good version as soon as di update succeed.
- **Sessions wey don pin to one version** go continue to run on am. After di idle timeout (15 minutes by default) dat kind session go resume on di endpoint version.

## 4. Fix am well-well

To pin am again na temporary solution. Once you know di cause, send di fix through di pipeline:

1. Revert or fix di change for `main`. Di pipeline go then deploy **new** version, pin production to wetin dey live at dat time, smoke test di candidate, and promote am after approval.
2. No run di workflow run for old commit again. E first step dey stop on purpose wen `main` get newer commit, so old run no fit ever replace newer release.
3. Write di version number and di reason for di release record (di pull request or one issue). Manual re-pin no dey saved for git, because di pipeline dey edit `azure.yaml` only for di runner copy.

## Delete bad version only as cleanup

To delete version no be rollback, because e no dey change wetin di endpoint dey serve. Once di endpoint don pin safely and you no need di version again, delete only dat version:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Without `--version`, di command go delete di whole agent and all di versions wey e get. `--force` dey end active sessions and na consent wey you must give wen you run am wit `--no-prompt`.

## Wen di route no dey change

| Symptom | Wetin fit cause am | Wetin to do |
| --- | --- | --- |
| `endpoint update` dey ask you to confirm change | azd dey ask make you agree to change wey fit break something. `--force` dey skip di confirmation. | Read di message, then pass `--force` if na di change wey you intend to make. |
| `endpoint show` still dey list di bad version | Dem no save di rule inside di `azure.yaml` wey azd read. | Check say you dey inside di agent folder and di service name match, then update am again. |
| Requests still dey come from di bad version | Di caller dey use session wey don pin to dat version. | Start new session, or wait make idle timeout reach. |
| `azd ai agent show` dey fail | E dey read values wey `azd deploy` dey write to di azd environment, and dis environment never get any yet. | Use `azd ai agent endpoint show`. E dey work for fresh environment. |
| Di pipeline no restore di version | Di failure happen before promotion, so dem never move production. | No need do anything. Check di endpoint to make sure. |

## See also

- [Lesson 13: Ship agents wit CI/CD](README.md)
- [Manage hosted agents](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promote hosted agents to production wit Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->