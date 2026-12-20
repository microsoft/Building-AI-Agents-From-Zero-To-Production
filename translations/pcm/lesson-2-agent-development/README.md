# Lesson 2: Agent Development

For Lesson 1, you map onboarding questions to tools. For here, you go set up your first local agent, check one answer against the employee directory, and see how coordinator dey pass request give specialist.

## Tools and Setup Instructions

### Microsoft Foundry

The samples dey run inside your Python process and dey use [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) for model inference and hosted tools. To open their DevUI no mean say you don deploy agent. Sending messages and storing files fit bring charges.

### OpenAI Models

The agent code samples for this course don set up to use OpenAI models through [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Follow [Set up Microsoft Foundry resources](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) to deploy `gpt-5.1` for chat. For coding requests, deploy `gpt-5-codex` for the same project too. Write down the **deployment names**, wey no need to be the model names.

### Microsoft Agent Framework

As we don talk before, we go use [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) to create and coordinate our AI Agents.

From the repository root, create virtual environment with **Python 3.12 or later** and activate am. Then install the course packages we don pin:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Sign in to Azure

The agents dey sign in to Microsoft Foundry with your Azure CLI credentials
(`AzureCliCredential`), so you gats sign in before you run any sample:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Make sure say your account get the **Foundry User** role for the Foundry project so e fit build
and test agents. Before, dem dey call this role **Azure AI User**; the role ID and the main
permissions never change. See [Foundry role-based access control](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
if the portal still dey show the old name while dem dey change am.

### Set up .env Variables

To run the code samples for this course, you go need create `.env` file for the root directory of this project. 

To make am easier, you fit copy the `.env.example` file we provide:

```bash
cp .env.example .env
``` 

Fill these deployment settings:

| Variable | Wetin e be | Where to find am |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Your Foundry **project** endpoint, wey end with `/api/projects/<project>` | Foundry portal → your project → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | The model deployment name wey your agents dey use (for example `gpt-5.1`) | Foundry portal → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | Deployment wey dem use for coding (e dey use `gpt-5-codex`) | as default **Same project →** |

### Models + endpoints

Create the employee vector store
The employee agent, the handoff workflow, and Lesson 3 search an employee directory wey dey inside **Microsoft Foundry**. vector store `.env`
Create am once and copy the ID wey e print enter your `VECTOR_STORE_ID` (as `.env`):

```bash
python setup_vector_store.py
```

run from the repository root so e go pick up your [`data/employees.md`](../data/employees.md) Both setup entry points dey upload the same [to one new store; run only one. If you use your own storage account, check the](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)file search permissions **, including** Storage Blob Data Contributor

### for uploads.

Run one sample

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Each agent get its own local DevUI. For example: `http://localhost:8090`Open **. If DevUI ask for bearer token, paste the** local DevUI token [`data/employees.md`](../data/employees.md)wey dey the terminal, no be your Azure or GitHub credentials. Try “Who manages the AI Engineering Team?” and check the answer against

## . Stop the server with Ctrl+C. Use the same vector store for Lesson 3; when you finish the course, remove am and the file wey you upload from the project.

The agents for this lesson
Each sample na standalone agent wey dem build with Microsoft Agent Framework. Together, dem [dey do the scenarios wey you design for](../lesson-1-agent-design/README.md):

| Lesson 1 | Sample | Lesson 1 scenario | Tool wey dem use |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Port | Scenario 1 — Employee Search **Foundry hosted** file search | 8090 |
| `task-recommendation-agent.py` | over one vector store | **Scenario 2 — Task Recommendation** GitHub MCP (server) | 8095 |
| `azure-learning-agent.py` | hosted MCP tool (Scenario 3 — Code Assistant) | **research** Microsoft Learn MCP (server) | 8092 |
| `coding-agent.py` | hosted MCP tool (Scenario 3 — Code Assistant) | code | 8093 |
| `learning-recommendation-agent.py` | Coding model directly; no Code Interpreter tool | Supporting agent | 8091 |
| `agent-orchestration.py` | Learn MCP + reasoning (E dey route questions about people, learning, and coding) | e no call GitHub **Multi-agent** handoff | 8094 |

orchestration `python lesson-2-agent-development/agent-orchestration.py` To try handoff, start

> **and open port 8094. Ask “Show me a Python example of an HTTP-triggered Azure Function.” Check whether triage pass am to the learning agent for documentation, then to the coding agent for a snippet. Review the code wey e generate before you run am yourself..** `task-recommendation-agent.py` Note about the Task Recommendation Agent
> `GITHUB_PERSONAL_ACCESS_TOKEN` e need one `.env` (inside your
> <https://github.com/settings/personal-access-tokens/new>)create one for
> . E dey read the developer’s recent
> GitHub commits and open issues for the repository wey you specify. Use fine-grained, short-lived **token with read-only** Contents **and** Issues
> access only to the repositories wey you want.

The agent dey forward the token through Foundry go GitHub. No paste am for DevUI. [To compare these in-process agents with one versioned resource for Foundry, continue go](./saved-agents/README.md)saved prompt agent and Microsoft Copilot harness examples [. To let user talk to agent instead of typing, see](../lesson-11-voice-agents/README.md).

## Lesson 11: voice agents

- [Resources](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agents for Foundry Agent Service (Use Microsoft Copilot harness with prompt agents)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [preview](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Agents wey Microsoft Copilot harness power for Copilot Studio](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->