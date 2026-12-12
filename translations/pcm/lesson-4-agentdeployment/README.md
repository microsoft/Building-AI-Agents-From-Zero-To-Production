# Lesson 4: Agent Deployment wit Microsoft Foundry Hosted Agents + ChatKit

Dis lesson dey show how to deploy agent wey dey use tools go Microsoft Foundry as hosted agent, then create ChatKit-based frontend wey go interact wit am.

## Architecture

The hosted agent na **single `DevOnboardingAgent`** (wey dey run for `gpt-5.1`) wey dey answer developer-onboarding questions wit two hosted tools: **File Search** tool wey dey use employee-directory vector store, and **Microsoft Learn MCP** tool. ChatKit React frontend dey talk to FastAPI backend, wey dey call the agent through Foundry **Responses API**.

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

## Wetín You Need Before You Start

1. **Microsoft Foundry project** for region wey dey support hosted agents and the tools wey you go use
   (North Central US na the example for this course; check [current availability](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** wey don authenticate (`az login`)
3. **Azure Developer CLI** (`azd`) wit Microsoft Foundry extension for the deployment wey we recommend
4. **Python 3.13** for the hosted runtime (ChatKit dey support Python 3.12 too), and **Node.js 22.12+** for Vite
5. A `gpt-5.1` deployment and employee-directory vector store **for the same project**. Use the [course vector-store setup script](../../../setup_vector_store.py) if e necessary.
6. The **Foundry Project Manager** role to deploy, plus correct model and tool access for the agent identity. See [hosted agent permissions](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Quick Start

> **Why use hosted agent?** Prompt agent lets Foundry run one setup of model, instructions
> and supported tools; hosted agent dey run your own code and framework.
> This course still dey use Microsoft Agent Framework to control orchestration, dependencies and future
> handoffs, while Foundry dey manage hosting.
> The deployment wey follow start wit one onboarding agent wey dey use one tool, e no be the full multi-agent
> workflow from Lessons 2–3.
> Go back and check [Choosing an agent type in Lesson 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> before you choose runtime for your own situation.

### 1. Set Up Environment Variables

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Deploy the Hosted Agent

**Option A: Deploy source code wit `azd` (na the one we recommend; Docker or registry no dey needed).** Start for
`lesson-4-agentdeployment`. The manifest dey use the project and model wey don exist; no provision
new project just to run this sample. Wit `azd` 1.40.2 and the `azure.ai.agents` 1.3.1
extension, Python scaffold wey no dey interactively ask questions dey choose code deployment by default. For here, the template
don already choose am: `codeConfiguration` dey specify Python 3.13 and `main.py`. `azd deploy` upload
source code for remote build; e **no** build the Dockerfile wey dey beside am. The service
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) dey exclude virtual environment, `.env` files and
other local files from the upload. Deployment and invocation fit cost money.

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

Use fresh target directory for `init`; run the later `azd` commands and change the agent inside that
initialized copy. Use the project **resource ID** for `--project-id`, no be the HTTPS API endpoint.
The deployment dey read the `azd` environment, **no be** your lesson `.env`. Foundry dey add `FOUNDRY_PROJECT_ENDPOINT`;
the manifest dey provide model and vector-store values. Wait till your version show say e don
**active**, then set `HOSTED_AGENT_NAME` for the lesson `.env` to the **name of the deployed agent**
from `show`. If you reuse another person agent name, e go create version of their agent.
To check the endpoint, session files and logs, see [Operate a deployed hosted
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
See [hosting with Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Option B: Register your own Linux container.** Use registry wey already dey. You need permission to push
and the managed identity of the Foundry project need **AcrPull** (or **Container Registry Repository
Reader** for registry wey get ABAC enable). See [container requirements and permissions](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Set `IMAGE_URI` for the lesson `.env` to the registry login server, repository and unique tag.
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

Foundry dey create each registered version automatically. The optional [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
dey create only ACR and resource group; e no dey set up Foundry or assign registry roles.

### 3. Start the ChatKit Backend

For one **new terminal for repository root**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

The server dey load `../.env`. Visit `http://127.0.0.1:8001/health` to check local readiness
without calling Foundry. E dey use your developer identity and the default release of the named agent
when you send message. ChatKit dey keep its own local SQLite transcript and send recent messages
wit each turn.

### 4. Start the ChatKit Frontend

For another **new terminal for repository root**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Open `http://localhost:3000`. Vite dey proxy `/chatkit` go `127.0.0.1:8001`; if you change the
backend port, set `BACKEND_URL` when you start Vite. The two servers na **local demos for one user only**.
No expose the proxy or backend to other users. Production need authentication, user-specific
store context, same-origin `/chatkit` route, and public `VITE_CHATKIT_API_DOMAIN_KEY`
wey don register during frontend build. Browser need access to OpenAI ChatKit CDN too.

### 5. Test the Application

Open `http://localhost:3000` for your browser and try these questions:

**Employee Search:**
- "I just start work here! Has anybody work for Microsoft before?"
- "Who get experience wit Azure Functions?"

**Learning Resources:**
- "Create learning path for Kubernetes"
- "Which certifications I suppose pursue for cloud architecture?"

**Coding Help:**
- "Help me write Python code to connect to CosmosDB"
- "Show me how to create Azure Function"

**Questions wey need two tools:**
- "I dey start as cloud engineer. Who I suppose connect wit, and wetín I suppose learn?"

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

The hosted agent na **one agent** (`DevOnboardingAgent`, wey dey defined for `hosted-agent/main.py`) wey dey handle three onboarding areas. Instead of coordinating separate sub-agents, e dey provide each ability as tool (or e fit rely directly on the model):

| Ability | How e dey work | Tool |
|-----------|------------------|------|
| **Employee search and connections** | Foundry hosted File Search for the employee-directory vector store | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Learning and training** | Microsoft Learn MCP server (hosted MCP tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Coding assistance** | The `gpt-5.1` model dey handle am directly — no external tool | — |

Dem create the agent wit `Agent(client=client, ...)` and serve am for port 8088 wit
`ResponsesHostServer(agent).run()`. The host adapter dey handle Responses history; the model
client no dey also store duplicate transcript.

> **Design note.** Earlier versions of this lesson use `HandoffBuilder` multi-agent workflow (Triage → specialists). The version wey dem release na one agent wey dey use tools, and e easier to deploy and understand for onboarding-style Q&A. To see example of multi-agent orchestration and handoffs, check Lesson 2 and Lesson 3.

## Smoke Testing the Hosted Agent (CI Gate)

If hosted agent deploy "successfully," e only prove say control plane accept the
definition — e **no** prove say the agent dey answer. Missing dependency,
wrong model routing, or expired connection fit make agent show green but no dey respond.

This lesson include lightweight **smoke test** wey dey act as quick, low-cost check after deployment
gate. E dey use the [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action to POST prompts to the agent Foundry **Responses** endpoint
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
and check the text wey come back. E dey catch broken deployments, auth problems,
system-prompt changes, and threading problems within seconds.

> Smoke tests **no be** replacement for the full evaluations for
> [Lesson 3](../lesson-3-agent-evals/README.md) — dem dey work alongside am. Smoke tests dey
> answer *"whether the agent dey reachable, dey respond, and dey follow basic prompt expectations?"*;
> evaluations dey answer *"how good the response be?"*. Run the low-cost gate every time you deploy.

### Wetín dem dey test

The catalog dey for [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
and e dey test the agent three areas, prompt following and multi-turn threading:

| Test | Wetín e dey confirm |
|------|------------------|
| `reachability` | Agent dey respond wit non-empty text wey concern the topic |
| `employee-search` | File-search area dey return correct `200` (reply wey depend on data) |
| `learning-path` | Learning area dey repeat the topic and produce answer wey look like learning path |
| `coding-assistance` | Coding area dey return Python answer wey look like code |
| `prompt-adherence-offtopic` | Reply dey avoid specific cake-recipe words; na proxy, e no be quality evaluation |
| `threading-turn-1/2` | Conversation state dey remain between turns through `previous_response_id` |

### Run am for CI

The [Foundry course validation workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
dey check Python behavior, frontend builds, deployment packaging and documentation without Azure
account. See [Validate the samples](../README.md#validate-the-samples) for commands wey you fit run locally.
The Azure-connected smoke test dey separate: for Actions, choose **Foundry course validation → Run
workflow** for `main`, choose `hosted` and connect am to agent wey already dey exist. E dey send prompts wey cost money;
e no dey deploy resources.

Set these repository **variables** and **secrets** for the smoke job:

| Type | Name | Value |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Name of deployed agent (for example `dev-onboarding` — e suppose match your deployment) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federated identity for `azure/login` |

The runner identity need the **Foundry User** role for **Foundry project scope** for this
sample Responses and conversation operations. Dem use to call this role before **Azure AI User**;
the role ID no change. Use the role ID while dem dey roll out the rename:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Run am locally

You fit run the same catalog before you push. Get data-plane token wey scope dey set to
`https://ai.azure.com/` and point the runner to your deployment:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit codes: `0` every test pass, `1` assertion fail, `2` runner error (bad catalog / token).

## Wetín dem validate

Dem check am on 10 December 2026 against temporary Microsoft Foundry project wit `gpt-5.1` deployment.

| Step | Result |
|------|--------|
| `setup_vector_store.py` dey wait for indexing, then the agent dey answer questions about employee directory | Run am live |
| Hosted agent run locally: answer grounded in directory and coding answer | Run am live |
| Option A source deployment, `show`, `doctor`, two invocations for one session wey remember the first turn | Run am live wit earlier build of the `azure.ai.agents` extension (beta.22) and again wit `azd` 1.40.2 and `azure.ai.agents` 1.3.1 |
| Smoke cases for `hosted-agent/tests/smoke-tests.json` against the deployed agent | The first run pass 6 out of 7 because the agent answer request wey no concern the topic. Dem make the scope instructions for `main.py` stricter and replay pass 7 out of 7 after that, for both toolchains |
| ChatKit backend against the deployed agent: streamed reply, conversation replay after restart | Run am live wit only the earlier extension build. Dem build the frontend, but dem no use am through browser |
| `azd ai agent delete --force` | Run am live; dem remove the agent and its versions |
| Offline test dem (`hosted-agent` 2, `chatkit-server` 4), container build and `/readiness` probe | Test and container build dey pass for local; `/readiness` e dey return HTTP 200 and Docker health check dey pass. Dem don set these as pull-request CI checks; the rewritten workflow never run for GitHub yet |

**Dem never run am:** Option B (`deploy.py` push am go your own registry and register the image), the
manual GitHub Actions smoke job, and the GitHub-hosted CI container build.

## How to fix problem

### Agent no dey respond
- Make sure say dem don deploy the hosted agent and e dey run for Microsoft Foundry
- Check say `HOSTED_AGENT_NAME` match your deployment and say one release version dey **active**

### Vector store errors
- Make sure say `VECTOR_STORE_ID` set am correctly
- Check say the vector store get the employee data

### Authentication errors
- Run `az login` to refresh credentials
- Make sure say you get access to the Microsoft Foundry project

## Resources

- [Microsoft Foundry hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit examples wey you fit host yourself](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Test Microsoft Foundry Agents with GitHub Actions (blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Overview of Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and how hosted agents dey handle problems](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents wey Microsoft Copilot harness dey power for Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative agents and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [How Microsoft Agent Framework dey integrate with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Wetin to do next

For one **test agent wey na only for testing**, run `azd ai agent show --output json` inside the copy wey you don initialize
and confirm the name before you run am `azd ai agent delete --force`. This one dey delete **all versions**
and end the agent sessions. Remove any test conversations, the employee-directory
vector store **and the source file wey you upload separately** only if na you create dem for this exercise.
Remove any images wey you create. Delete one lab
resource group only after you confirm say e no get any shared projects, models or data. Stop the
local servers and delete `chatkit-server/chatkit_onboarding.db` if you no need the transcript again.

Your agent dey run for infrastructure wey Microsoft manage. To move am go enterprise production —
where you dey control where im data dey (data sovereignty, private networking, bring-your-own Azure
Cosmos DB / Storage / AI Search) and how you govern im tools — continue to
**[Lesson 5: Production Hosted Agents](../lesson-5-hosted-agents-production/README.md)**, wey
explain the important difference between **Hosted Agents** and **Capability Hosts**.

After you don deploy the agent, you fit still [run am on schedule with routines](../lesson-10-routines/README.md)
(preview) and [monitor am for production](../lesson-12-production-monitoring/README.md).
To use smoke tests and evaluations check changes, then promote one version wey you don test, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->