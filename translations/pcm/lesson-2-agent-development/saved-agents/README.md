# Run the same onboarding task wit two Foundry prompt runtimes

Wan [prompt agent we save](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) get name and version for inside your Foundry project. Foundry dey run im instructions. This different from one Lesson 2 DevUI sample, where Python dey arrange model calls, and from [Lesson 4 hosted agent](../../lesson-4-agentdeployment/README.md), where Foundry dey run **your code**.

| Try this | Wetin to look for |
| --- | --- |
| [Default prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Versioned agent dey answer checklist question. No container, custom orchestration or harness tools. |
| [Microsoft Copilot harness (preview)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Na still prompt agent. E fit write checklist go im managed workspace and read am for the next turn. No Docker image or local harness to run. |

## 1. Create default prompt agent

Install the [root requirements](../../../../requirements.txt), sign in with `az login`, and copy [`.env.example`](../../../../.env.example) go `.env` inside the repository root. Set `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL` go your **project** endpoint and **deployment name**. Your identity need **Foundry User** access to that project.

From the repository root:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Look for `Created onboarding-…, version …` wey follow am, make e be checklist wey no empty. The script dey create agent wey get unique name, start conversation, call the agent's Responses endpoint, and delete the conversation and sample agent when e finish. The SDK `allow_preview=True` dey enable the **agent-scoped client**; but e no enable the Copilot harness. This call go use model. If you stop the process before e clean up, delete only the sample agent wey e print for Foundry.

## 2. Try the managed Copilot harness (public preview)

Use **new agent name**: you no fit add or remove the harness by changing existing agent version during this preview. Check the [supported regions and models](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) first. The deployment must support reasoning and tool calling; deployments wey use your own model no dey supported. This preview no get production SLA.

Use **existing learning project** and model deployment. Install [azd and the Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), sign in with `azd auth login`, and open `managed-harness` for terminal. Enable the preview for that shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

For Bash, use `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Set the azd environment by yourself: e dey separate from the repository Python `.env`. Replace the placeholders below with the values you already get. If `onboarding-checklist` don already dey used, change the service `name` inside `azure.yaml` go fresh name before deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Check the published version: im definition suppose get `kind: prompt`, `harness.type: microsoft_copilot_preview`, and na only file read/write dey enabled for the harness toolset. The example no need shell, web access, subagents, or tool connection.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Look for the file operations for the response trace, no be only claim say dem write file. For SDK output, dem be `function_call` items like `create` and `view`, each one followed by `function_call_output`. The second turn must use the **same conversation**. New conversation go get separate workspace and e no fit see the file; this no be durable document storage. For SDK code, use the **agent** Responses endpoint and one explicit conversation for every request. The project-level Responses endpoint no fit replace am here.

Reading the checklist back as text different from returning downloadable file. To return generated files or use Toolbox, the **agent identity** still need Foundry User for the project; e no enough to grant am only to the developer. This lab no need any of those capabilities.

When you don finish, run `azd ai agent delete` for this example directory. Check the target name for the confirmation prompt; no **ever** delete the shared project or resource group. For script, `--no-prompt` still need `--force` as explicit consent. See [Use the Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) for the current limits for tools, files, identity and preview.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->