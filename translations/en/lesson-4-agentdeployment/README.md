# Lesson 4: Agent Deployment with Microsoft Foundry Hosted Agents + ChatKit

This lesson demonstrates how to deploy a tool-using agent to Microsoft Foundry as a hosted agent and create a ChatKit-based frontend to interact with it.

## Architecture

The hosted agent is a **single `DevOnboardingAgent`** (running on `gpt-5.1`) that answers developer-onboarding questions using two hosted tools: a **File Search** tool over the employee-directory vector store, and the **Microsoft Learn MCP** tool. A ChatKit React frontend talks to a FastAPI backend, which calls the agent through the Foundry **Responses API**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Prerequisites

1. **Microsoft Foundry project** in a region supporting hosted agents and the tools you use
   (North Central US is the course example; check [current availability](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** authenticated (`az login`)
3. **Azure Developer CLI** (`azd`) with the Microsoft Foundry extension for the recommended deployment
4. **Python 3.13** for the hosted runtime (ChatKit also supports Python 3.12), and **Node.js 22.12+** for Vite
5. A `gpt-5.1` deployment and an employee-directory vector store **in the same project**. Use the [course vector-store setup script](../../../setup_vector_store.py) if needed.
6. The **Foundry Project Manager** role to deploy, and appropriate model and tool access for the agent's identity. See [hosted agent permissions](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Quick Start

> **Why a hosted agent?** A prompt agent lets Foundry run a configuration of model, instructions
> and supported tools; a hosted agent runs your own code and framework.
> This course keeps ownership of Microsoft Agent Framework orchestration, dependencies and future
> handoffs while Foundry manages hosting.
> The deployment below starts with a single tool-using onboarding agent, not the full multi-agent
> workflow from Lessons 2–3.
> Revisit [Choosing an agent type in Lesson 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> before choosing a runtime for your own scenario.

### 1. Set Up Environment Variables

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Deploy the Hosted Agent

**Option A: Deploy source with `azd` (recommended; no Docker or registry required).** Start in
`lesson-4-agentdeployment`. The manifest uses the existing project and model; don't provision
a new project just to run this sample. With `azd` 1.40.2 and the `azure.ai.agents` 1.3.1
extension, a non-interactive Python scaffold defaults to code deployment. Here the template
already selects it: `codeConfiguration` specifies Python 3.13 and `main.py`. `azd deploy` uploads
source for a remote build; it does **not** build the adjacent Dockerfile. The service's
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) excludes the virtual environment, `.env` files and
other local artifacts from the upload. Deployments and invocations can incur charges.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Use a fresh target directory for `init`; run later `azd` commands and make agent changes in that
initialized copy. Use the project **resource ID** for `--project-id`, not its HTTPS API endpoint.
The deployment reads the `azd` environment, **not** your lesson `.env`. Foundry injects `FOUNDRY_PROJECT_ENDPOINT`;
the manifest supplies the model and vector-store values. Wait for your version to report
**active**, then set `HOSTED_AGENT_NAME` in the lesson `.env` to the **deployed agent name**
from `show`. Reusing somebody else's agent name would create a version of their agent.
To inspect the endpoint, session files and logs, see [Operate a deployed hosted
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
See [hosting with Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Option B: Register your own Linux container.** Use an existing registry. You need push access
and the Foundry project's managed identity needs **AcrPull** (or **Container Registry Repository
Reader** on an ABAC-enabled registry). See [container requirements and permissions](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Set `IMAGE_URI` in the lesson `.env` to the registry login server, repository and a unique tag.
From `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry provisions each registered version automatically. The optional [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
only creates an ACR and resource group; it does not configure Foundry or assign registry roles.

### 3. Start the ChatKit Backend

In a **new terminal at the repository root**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

The server loads `../.env`. Visit `http://127.0.0.1:8001/health` to check local readiness
without calling Foundry. It uses your developer identity and the named agent's default release
when you send a message. ChatKit keeps its own local SQLite transcript and sends recent messages
with each turn.

### 4. Start the ChatKit Frontend

In another **new terminal at the repository root**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Open `http://localhost:3000`. Vite proxies `/chatkit` to `127.0.0.1:8001`; if you change the
backend port, set `BACKEND_URL` when starting Vite. Both servers are **single-user local demos**.
Do not expose the proxy or backend to other users. Production needs authentication, a user-specific
store context, a same-origin `/chatkit` route, and a registered public `VITE_CHATKIT_API_DOMAIN_KEY`
at frontend build time. The browser also needs access to the OpenAI ChatKit CDN.

### 5. Test the Application

Open `http://localhost:3000` in your browser and try these queries:

**Employee Search:**
- "I'm new here! Has anyone worked at Microsoft?"
- "Who has experience with Azure Functions?"

**Learning Resources:**
- "Create a learning path for Kubernetes"
- "What certifications should I pursue for cloud architecture?"

**Coding Help:**
- "Help me write Python code for connecting to CosmosDB"
- "Show me how to create an Azure Function"

**Questions spanning two tools:**
- "I'm starting as a cloud engineer. Who should I connect with and what should I learn?"

## Project Structure

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## The Agent and Its Tools

The hosted agent is a **single agent** (`DevOnboardingAgent`, defined in `hosted-agent/main.py`) that handles three onboarding domains. Rather than orchestrating separate sub-agents, it exposes each capability as a tool (or relies on the model directly):

| Capability | How it's handled | Tool |
|-----------|------------------|------|
| **Employee search & connections** | Foundry hosted File Search over the employee-directory vector store | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Learning & training** | Microsoft Learn MCP server (hosted MCP tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Coding assistance** | Handled by the `gpt-5.1` model directly — no external tool | — |

The agent is created with `Agent(client=client, ...)` and served on port 8088 with
`ResponsesHostServer(agent).run()`. The host adapter handles Responses history; the inner model
client doesn't also store a duplicate transcript.

> **Design note.** Earlier drafts of this lesson used a `HandoffBuilder` multi-agent workflow (Triage → specialists). The shipped agent is a single tool-using agent, which is simpler to deploy and reason about for onboarding-style Q&A. For an example of multi-agent orchestration and handoffs, see Lesson 2 and Lesson 3.

## Smoke Testing the Hosted Agent (CI Gate)

Deploying a hosted agent "successfully" only proves the control plane accepted the
definition — it does **not** prove the agent actually answers. A missing dependency,
bad model routing, or an expired connection can leave a green-but-silent agent.

This lesson ships a lightweight **smoke test** that acts as a fast, cheap post-deploy
gate. It uses the [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action to POST prompts to the agent's Foundry **Responses** endpoint
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
and assert on the returned text. It catches broken deployments, auth regressions,
system-prompt drift, and threading breakage in seconds.

> Smoke tests are **not** a replacement for the full evaluations in
> [Lesson 3](../lesson-3-agent-evals/README.md) — they are a complement. Smoke tests
> answer *"is the agent reachable, responding, and following basic prompt expectations?"*;
> evaluations answer *"how good is the response?"*. Run the cheap gate on every deploy.

### What gets tested

The catalog lives at [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
and exercises the agent's three domains plus prompt adherence and multi-turn threading:

| Test | What it verifies |
|------|------------------|
| `reachability` | Agent responds with non-empty, on-scope text |
| `employee-search` | File-search domain returns a healthy `200` (reply is data-dependent) |
| `learning-path` | Learning domain echoes the topic and produces a path-style answer |
| `coding-assistance` | Coding domain returns a code-shaped Python answer |
| `prompt-adherence-offtopic` | Reply avoids specific cake-recipe terms; this is a proxy, not a quality evaluation |
| `threading-turn-1/2` | Conversation state is retained across turns via `previous_response_id` |

### Run it in CI

The [Foundry course validation workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
checks Python behavior, frontend builds, deployment packaging and documentation without an Azure
account. See [Validate the samples](../README.md#validate-the-samples) for the local commands.
The Azure-connected smoke test is separate: in Actions, choose **Foundry course validation → Run
workflow** on `main`, select `hosted` and point it at an existing agent. It sends billable prompts;
it does not deploy resources.

Configure these repository **variables** and **secrets** for the smoke job:

| Kind | Name | Value |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Deployed agent name (e.g. `dev-onboarding` — must match your deployment) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federated identity for `azure/login` |

The runner identity needs the **Foundry User** role at **Foundry project scope** for this
sample's Responses and conversation operations. This role was previously called **Azure AI User**;
its role ID is unchanged. Use the role ID during the rename rollout:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Run it locally

You can run the same catalog before pushing. Acquire a data-plane token scoped to
`https://ai.azure.com/` and point the runner at your deployment:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit codes: `0` all passed, `1` an assertion failed, `2` runner error (bad catalog / token).

## What is validated

Checked on 10 December 2026 against a throwaway Microsoft Foundry project with a `gpt-5.1` deployment.

| Step | Result |
|------|--------|
| `setup_vector_store.py` waits for indexing, then the agent answers employee-directory questions | Run live |
| Hosted agent run locally: grounded directory answer and a coding answer | Run live |
| Option A source deployment, `show`, `doctor`, two invocations in one session that recall the first turn | Run live with an earlier build of the `azure.ai.agents` extension (beta.22) and again with `azd` 1.40.2 and `azure.ai.agents` 1.3.1 |
| Smoke cases in `hosted-agent/tests/smoke-tests.json` against the deployed agent | The first run passed 6 of 7 because the agent answered an off-topic request. The scope instructions in `main.py` were tightened and the replay then passed 7 of 7, on both toolchains |
| ChatKit backend against the deployed agent: streamed reply, conversation replay across a restart | Run live with the earlier extension build only. The frontend was built, not driven through a browser |
| `azd ai agent delete --force` | Run live; the agent and its versions were removed |
| Offline tests (`hosted-agent` 2, `chatkit-server` 4), container build and `/readiness` probe | Tests and container build pass locally; `/readiness` returns HTTP 200 and the Docker health check passes. These are configured as pull-request CI checks; the rewritten workflow has not run on GitHub yet |

**Not run:** Option B (`deploy.py` pushing to your own registry and registering the image), the
manual GitHub Actions smoke job, and the GitHub-hosted CI container build.

## Troubleshooting

### Agent not responding
- Verify the hosted agent is deployed and running in Microsoft Foundry
- Check that `HOSTED_AGENT_NAME` matches your deployment and that a release version is **active**

### Vector store errors
- Ensure `VECTOR_STORE_ID` is set correctly
- Verify the vector store contains the employee data

### Authentication errors
- Run `az login` to refresh credentials
- Ensure you have access to the Microsoft Foundry project

## Resources

- [Microsoft Foundry hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit self-hosted examples](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Smoke Test Microsoft Foundry Agents with GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use the Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents powered by the Microsoft Copilot harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Role-based access control in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Next Steps

For a **dedicated test agent**, run `azd ai agent show --output json` in the initialized copy
and confirm the name before running `azd ai agent delete --force`. This deletes **all versions**
and terminates the agent's sessions. Remove any test conversations, the employee-directory
vector store **and its separately uploaded source file** only if you created them for this exercise.
Remove any images you created. Delete a dedicated lab
resource group only after confirming it contains no shared projects, models or data. Stop the
local servers and delete `chatkit-server/chatkit_onboarding.db` if you no longer need its transcript.

Your agent runs on Microsoft-managed infrastructure. To take it to enterprise production —
controlling where its data lives (data sovereignty, private networking, bring-your-own Azure
Cosmos DB / Storage / AI Search) and governing its tools — continue to
**[Lesson 5: Production Hosted Agents](../lesson-5-hosted-agents-production/README.md)**, which
explains the crucial difference between **Hosted Agents** and **Capability Hosts**.

Once the agent is deployed, you can also [run it on a schedule with routines](../lesson-10-routines/README.md)
(preview) and [monitor it in production](../lesson-12-production-monitoring/README.md).
To gate changes with smoke tests and evaluations, then promote a tested version, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->