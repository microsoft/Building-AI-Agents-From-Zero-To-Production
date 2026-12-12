# Run the same onboarding task with two Foundry prompt runtimes

A [saved prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) has a name and a version in your Foundry project. Foundry runs its instructions. This is different from a Lesson 2 DevUI sample, where Python orchestrates model calls, and from [Lesson 4's hosted agent](../../lesson-4-agentdeployment/README.md), where Foundry runs **your code**.

| Try this | What to look for |
| --- | --- |
| [Default prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | A versioned agent answers a checklist question. No container, custom orchestration or harness tools. |
| [Microsoft Copilot harness (preview)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Still a prompt agent. It can write the checklist to its managed workspace and read it on the next turn. No Docker image or local harness to run. |

## 1. Create a default prompt agent

Install the [root requirements](../../../../requirements.txt), sign in with `az login`, and copy [`.env.example`](../../../../.env.example) to `.env` in the repository root. Set `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL` to your **project** endpoint and **deployment name**. Your identity needs **Foundry User** access to that project.

From the repository root:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Look for `Created onboarding-…, version …` followed by a nonempty checklist. The script creates a uniquely named agent, starts a conversation, calls the agent's Responses endpoint, and deletes the conversation and sample agent on exit. The SDK's `allow_preview=True` enables the **agent-scoped client**; it does not enable the Copilot harness. This call incurs model usage. If you interrupt the process before cleanup, delete only the printed sample agent in Foundry.

## 2. Try the managed Copilot harness (public preview)

Use a **new agent name**: you cannot add or remove the harness by changing an existing agent version during this preview. Check the [supported regions and models](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) first. The deployment must support reasoning and tool calling; bring-your-own-model deployments aren't supported. This preview has no production SLA.

Use an **existing learning project** and model deployment. Install [azd and the Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), sign in with `azd auth login`, and open `managed-harness` in a terminal. Enable the preview for that shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

In Bash, use `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Set the azd environment explicitly: it is separate from the repository's Python `.env`. Replace the placeholders below with your existing values. If `onboarding-checklist` is already used, change the service's `name` in `azure.yaml` to a fresh name before deployment.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Check the published version: its definition should have `kind: prompt`, `harness.type: microsoft_copilot_preview`, and only file read/write enabled in the harness toolset. The example does not need shell, web access, subagents, or a tool connection.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Look for the file operations in the response trace, not just a claim that a file was written. In SDK output, they are `function_call` items such as `create` and `view`, each followed by a `function_call_output`. The second turn must use the **same conversation**. A new conversation gets a separate workspace and can't see the file; this is not durable document storage. In SDK code use the **agent's** Responses endpoint and an explicit conversation on every request. The project-level Responses endpoint is not interchangeable here.

Reading the checklist back as text is different from returning a downloadable file. To return generated files or use a Toolbox, the **agent identity** also needs Foundry User on the project; granting it only to the developer is not enough. This lab needs neither of those capabilities.

When finished, run `azd ai agent delete` in this example's directory. Review the target name at the confirmation prompt; do **not** delete the shared project or resource group. In a script, `--no-prompt` also needs `--force` as explicit consent. See [Use the Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) for current tool, file, identity and preview limits.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->