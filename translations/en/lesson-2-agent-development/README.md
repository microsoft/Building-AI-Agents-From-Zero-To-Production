# Lesson 2 Agent Development

In Lesson 1, you mapped onboarding questions to tools. Here, you'll configure your first local agent, verify an answer against the employee directory, and see how a coordinator hands off a request to a specialist.

## Tools and Setup Instructions

### Microsoft Foundry

The samples run in your Python process and use [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) for model inference and hosted tools. Opening their DevUI does not deploy an agent. Sending messages and storing files can incur charges.

### OpenAI Models

The agent code samples in this course are set up to use OpenAI models through [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Follow [Set up Microsoft Foundry resources](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) to deploy `gpt-5.1` for chat. For coding requests, also deploy `gpt-5-codex` in the same project. Record the **deployment names**, which need not be the model names.

### Microsoft Agent Framework

As mentioned earlier, we will be using the [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) to both create and orchestrate our AI Agents.

From the repository root, create a virtual environment with **Python 3.12 or later** and activate it. Then install the pinned course packages:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Authenticate with Azure

The agents authenticate to Microsoft Foundry using your Azure CLI credentials
(`AzureCliCredential`), so you must sign in before running any sample:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Make sure your account has the **Foundry User** role on the Foundry project so it can build
and test agents. This role was previously called **Azure AI User**; its role ID and core
permissions are unchanged. See [Foundry role-based access control](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
if the portal still displays the old name during the rename rollout.

### Setup .env Variables

To run the code samples in this course, you will need to create a `.env` file in the root directory of this project. 

To make it easier, you can copy the provided `.env.example` file:

```bash
cp .env.example .env
``` 

Fill in these deployment settings:

| Variable | What it is | Where to find it |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Your Foundry **project** endpoint, ending in `/api/projects/<project>` | Foundry portal → your project → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | The model deployment name your agents run on (for example `gpt-5.1`) | Foundry portal → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | Deployment used for coding (defaults to `gpt-5-codex`) | Same project → **Models + endpoints** |

### Create the employee vector store

The employee agent, the handoff workflow and Lesson 3 search an employee directory held in a
Microsoft Foundry **vector store**. Create it once and copy the ID it prints into your `.env`
as `VECTOR_STORE_ID` (run from the repository root so it picks up your `.env`):

```bash
python setup_vector_store.py
```

Both setup entry points upload the same [`data/employees.md`](../data/employees.md) to a new store; run only one. If you use your own storage account, check the [file search permissions](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), including **Storage Blob Data Contributor** for uploads.

### Run a sample

Each agent runs its own local DevUI. For example:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Open `http://localhost:8090`. If DevUI asks for a bearer token, paste the **local DevUI token** from the terminal, not your Azure or GitHub credentials. Try “Who manages the AI Engineering Team?” and check the answer against [`data/employees.md`](../data/employees.md). Stop the server with Ctrl+C. Reuse the vector store for Lesson 3; remove it and the uploaded file from the project when you finish the course.

## The agents in this lesson

Each sample is a standalone agent built with the Microsoft Agent Framework. Together they
implement the scenarios you designed in [Lesson 1](../lesson-1-agent-design/README.md):

| Sample | Lesson 1 scenario | Tool used | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Employee Search | Foundry hosted **file search** over a vector store | 8090 |
| `task-recommendation-agent.py` | Scenario 2 — Task Recommendation | **GitHub MCP** server (hosted MCP tool) | 8095 |
| `azure-learning-agent.py` | Scenario 3 — Code Assistant (research) | **Microsoft Learn MCP** server (hosted MCP tool) | 8092 |
| `coding-agent.py` | Scenario 3 — Code Assistant (code) | Coding model directly; no Code Interpreter tool | 8093 |
| `learning-recommendation-agent.py` | Supporting agent | Learn MCP + reasoning | 8091 |
| `agent-orchestration.py` | Routes people, learning and coding questions (does not call GitHub) | Multi-agent **handoff** orchestration | 8094 |

To try a handoff, start `python lesson-2-agent-development/agent-orchestration.py` and open port 8094. Ask “Show me a Python example of an HTTP-triggered Azure Function.” Look for triage to hand off to the learning agent for documentation, then to the coding agent for a snippet. Review the generated code before running it yourself.

> **Note on the Task Recommendation Agent.** `task-recommendation-agent.py` needs a
> `GITHUB_PERSONAL_ACCESS_TOKEN` in your `.env` (create one at
> <https://github.com/settings/personal-access-tokens/new>). It reads a developer's recent
> GitHub commits and open issues in the repository you specify. Use a fine-grained, short-lived
> token with read-only **Contents** and **Issues** access to only the desired repositories.
> The agent forwards the token through Foundry to GitHub. Do not paste it into DevUI.

To compare these in-process agents with a versioned resource in Foundry, continue to the [saved prompt agent and Microsoft Copilot harness examples](./saved-agents/README.md). To let a user talk to an agent instead of typing, see [Lesson 11: voice agents](../lesson-11-voice-agents/README.md).

## Resources

- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use the Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents powered by the Microsoft Copilot harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Role-based access control in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->