# Lesson 2 Agent Development

For Lesson 1, you don match onboarding questions wit tools. For here, you go set up your first local agent, check one answer against the employee directory, and see how coordinator dey pass request give specialist.

## Tools and Setup Instructions

### Microsoft Foundry

Di samples dey run for your Python process and dey use [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) for model inference and hosted tools. To open their DevUI no mean say you don deploy an agent. Sending messages and storing files fit incur charges.

### OpenAI Models

Dem don set di agent code samples for dis course to use OpenAI models through [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Follow [Set up Microsoft Foundry resources](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) make you deploy `gpt-5.1` for chat. If na coding request, deploy `gpt-5-codex` for di same project. Write down di **deployment names**, wey no need make dem be di model names.

### Microsoft Agent Framework

As we talk before, we go dey use di [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) to create and manage our AI Agents.

From repository root, create virtual environment with **Python 3.12 or later** and activate am. Then install the course packages we don pin:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Authenticate with Azure

Di agents dey authenticate to Microsoft Foundry with your Azure CLI credentials
(`AzureCliCredential`), so you gats sign in before you run any sample:

```bash
az login
# If yu get pass one subscription, choose di one wey get your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Make sure say your account get di **Foundry User** role for di Foundry project so e fit build
and test agents. Before, dem bin dey call dis role **Azure AI User**; im role ID and main
permissions no change. Check [Foundry access control wey dey based on role](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
if di portal still dey show di old name while dem dey roll out di new name.

### Setup .env Variables

To run di code samples for dis course, you go need create `.env` file for inside root directory of di project.

To make am easy, you fit copy di `.env.example` file wey dem give:

```bash
cp .env.example .env
``` 

Fíll in dis deployment settings:

| Variable | Wetin e be | Where to find am |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Your Foundry **project** endpoint, wey dey end with `/api/projects/<project>` | Foundry portal → your project → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | The model deployment name wey your agents dey use (for example `gpt-5.1`) | Foundry portal → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | Deployment wey dem dey use for coding (default na `gpt-5-codex`) | Same project → **Models + endpoints** |

### Create di employee vector store

Di employee agent, di handoff workflow and Lesson 3 dey search employee directory wey dey inside one
Microsoft Foundry **vector store**. Create am once and copy di ID wey e print enter your `.env`
as `VECTOR_STORE_ID` (run am from di repository root make e pick up your `.env`):

```bash
python setup_vector_store.py
```

Both setup entry points dey upload di same [`data/employees.md`](../data/employees.md) go put am inside one new store; run only one. If you dey use your own storage account, check di [permissions for file search](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), wey include **Storage Blob Data Contributor** for uploads.

### Run sample

Each agent dey run hin own local DevUI. For example:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Open `http://localhost:8090`. If DevUI ask for bearer token, paste the **local DevUI token** from terminal, no be your Azure or GitHub credentials. Try “Who dey manage the AI Engineering Team?” and check the answer against [`data/employees.md`](../data/employees.md). Stop the server with Ctrl+C. Use the vector store again for Lesson 3; remove am and the uploaded file from the project when you finish the course.

## Di agents for dis lesson

Each sample na standalone agent wey dem build with Microsoft Agent Framework. Together dem
dey carry out di scenarios wey you design for [Lesson 1](../lesson-1-agent-design/README.md):

| Example | Scenario for Lesson 1 | Tool wey dem use | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenario 1 — Search for Employee | Foundry wey dem host **file search** ova vector store | 8090 |
| `task-recommendation-agent.py` | Scenario 2 — Task Recommendation | **GitHub MCP** server (MCP tool wey dem host) | 8095 |
| `azure-learning-agent.py` | Scenario 3 — Code Assistant (research) | **Microsoft Learn MCP** server (MCP tool wey dem host) | 8092 |
| `coding-agent.py` | Scenario 3 — Code Assistant (code) | Coding model direct; no Code Interpreter tool | 8093 |
| `learning-recommendation-agent.py` | Agent wey dey support | Learn MCP + reasoning | 8091 |
| `agent-orchestration.py` | E dey route questions about people, learning and coding (e no dey call GitHub) | Multi-agent **pass-over** coordination | 8094 |

To try handoff, start `python lesson-2-agent-development/agent-orchestration.py` and open port 8094. Ask: “Show me one Python example of an HTTP-triggered Azure Function.” Check whether triage hands off to the learning agent for documentation, then to the coding agent for a snippet. Review the code wey e generate before you run am yourself.

> **Note about Task Recommendation Agent.** `task-recommendation-agent.py` need one
> `GITHUB_PERSONAL_ACCESS_TOKEN` inside your `.env` (make one at
> <https://github.com/settings/personal-access-tokens/new>). E dey read the recent
> GitHub commits and open issues wey dey inside the repository wey you specify. Use fine-grained, wey no dey last long
> token wey get read-only **Contents** and **Issues** access only to the repositories wey you want.
> The agent dey forward the token through Foundry go GitHub. No paste am inside DevUI.

If you wan compare these agents wey dey run inside process with one resource wey get version for Foundry, continue go the [examples of saved prompt agent and Microsoft Copilot harness](./saved-agents/README.md). If you wan make user talk to agent instead of dey type, check [Lesson 11: voice agents](../lesson-11-voice-agents/README.md).

## Resources

- [Overview about Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use Microsoft Copilot harness wit prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and how hosted agents fit well](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents wey Microsoft Copilot harness power for Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative agents and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration wit Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Access control based on role for Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->