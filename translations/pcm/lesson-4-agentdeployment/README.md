# Lesson 4: How to Deploy Agent with Microsoft Foundry Hosted Agents + ChatKit

Dis lesson show how to deploy agent wey dey use tools to Microsoft Foundry as hosted agent, and create frontend wey use ChatKit to interact wit am.

## Architecture

Di hosted agent na **single `DevOnboardingAgent`** (wey dey run for `gpt-5.1`) wey dey answer questions about how new developers fit start work, using two hosted tools: **File Search** tool wey dey search employee-directory vector store, and di **Microsoft Learn MCP** tool. ChatKit React frontend dey talk to FastAPI backend, wey dey call di agent through Foundry **Responses API**.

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

## Wetin You Need Before You Start

1. **Microsoft Foundry project** for region wey support hosted agents and di tools wey you go use
   (North Central US na di example for dis course; check [current availability](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** wey you don log into (`az login`)
3. **Azure Developer CLI** (`azd`) wey get Microsoft Foundry extension, na di one we recommend for deployment
4. **Python 3.13** for di hosted runtime (ChatKit still support Python 3.12), and **Node.js 22.12+** for Vite
5. One `gpt-5.1` deployment and employee-directory vector store **for di same project**. Use di [course vector-store setup script](../../../setup_vector_store.py) if you need am.
6. Di **Foundry Project Manager** role to deploy, plus correct model and tool access for di agent identity. See [hosted agent permissions](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Quick Start

> **Why use hosted agent?** Prompt agent dey make Foundry run model setup, instructions
> and supported tools; hosted agent dey run your own code and framework.
> Dis course make you still own Microsoft Agent Framework orchestration, dependencies and future
> handoffs, while Foundry manage di hosting.
> Di deployment wey dey below start wit one onboarding agent wey dey use tool, e no be di full multi-agent
> workflow from Lessons 2–3.
> Go back and check [Choosing an agent type in Lesson 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> before you choose runtime for your own use case.

### 1. Set Up Environment Variables

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Deploy di Hosted Agent

**Option A: Deploy source code with `azd` (na di one we recommend; Docker or registry no dey needed).** Start for
`lesson-4-agentdeployment`. Di manifest dey use di project and model wey don dey; no provision
new project just to run dis sample. With `azd` 1.40.2 and di `azure.ai.agents` 1.3.1
extension, Python scaffold wey no dey interact default to code deployment. For dis case, di template
don already choose am: `codeConfiguration` dey specify Python 3.13 and `main.py`. `azd deploy` upload
source code for remote build; e no dey **build** di Dockerfile wey dey beside am. Di service
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) dey leave out di virtual environment, `.env` files and
other local files from di upload. Deployment and invocation fit cost money.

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

Use fresh target directory for `init`; run di `azd` commands wey follow and make changes to agent inside dat
copy wey don initialize. Use di project **resource ID** for `--project-id`, no be HTTPS API endpoint.
Di deployment dey read di `azd` environment, **e no dey use** your lesson `.env`. Foundry go add `FOUNDRY_PROJECT_ENDPOINT`;
di manifest dey provide model and vector-store values. Wait make your version show say na
**active**, then set `HOSTED_AGENT_NAME` for di lesson `.env` to di **deployed agent name**
wey come from `show`. If you reuse another person agent name, e go create one version of dia agent.
To check endpoint, session files and logs, see [Operate a deployed hosted
agent](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
See [hosting with Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Option B: Register your own Linux container.** Use registry wey don dey. You need permission to push,
and managed identity for di Foundry project need **AcrPull** (or **Container Registry Repository
Reader** for registry wey use ABAC). See [container requirements and permissions](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Set `IMAGE_URI` for di lesson `.env` to di registry login server, repository and unique tag.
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

Foundry go provision each version wey you register automatically. Di optional [registry Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
na only ACR and resource group e create; e no dey set up Foundry or assign registry roles.

### 3. Start di ChatKit Backend

For **new terminal for repository root**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Di server go load `../.env`. Visit `http://127.0.0.1:8001/health` to check say e ready locally
without calling Foundry. E dey use your developer identity and default release for di agent wey you name
when you send message. ChatKit dey keep its own local SQLite transcript and send recent messages
with each turn.

### 4. Start di ChatKit Frontend

For another **new terminal for repository root**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Open `http://localhost:3000`. Vite dey proxy `/chatkit` go to `127.0.0.1:8001`; if you change di
backend port, set `BACKEND_URL` when you start Vite. Di two servers na **local demos for one user**.
Di backend dey accept `/chatkit` requests only from di exact browser origin
`http://localhost:3000` wey get `application/json` content type. Dem go reject requests wey no get Origin,
`null`, or get different Origin, including API calls from command line wey no get origin.
Dis browser request checks no be authentication.
No expose di proxy or backend to other users. Production need authentication, user-specific
store context, same-origin `/chatkit` route, and registered public `VITE_CHATKIT_API_DOMAIN_KEY`
for frontend build time. Browser still need access to OpenAI ChatKit CDN.

### 5. Test di Application

Open `http://localhost:3000` for your browser and try dis queries:

**Employee Search:**
- "I just start work here! Anybody don work for Microsoft before?"
- "Who get experience with Azure Functions?"

**Learning Resources:**
- "Create learning path for Kubernetes"
- "Which certifications I suppose pursue for cloud architecture?"

**Coding Help:**
- "Help me write Python code to connect to CosmosDB"
- "Show me how to create Azure Function"

**Questions wey involve two tools:**
- "I dey start as cloud engineer. Who I suppose connect with, and wetin I suppose learn?"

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

## Di Agent and Its Tools

Di hosted agent na **one agent** (`DevOnboardingAgent`, wey dem define for `hosted-agent/main.py`) wey dey handle three onboarding areas. Instead of coordinating separate sub-agents, e dey make each ability available as tool (or e fit rely directly on di model):

| Ability | How dem dey handle am | Tool |
|-----------|------------------|------|
| **Employee search and connections** | Foundry hosted File Search over employee-directory vector store | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Learning and training** | Microsoft Learn MCP server (hosted MCP tool) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Coding assistance** | Di `gpt-5.1` model dey handle am directly — no external tool | — |

Dem dey create di agent with `Agent(client=client, ...)` and serve am for port 8088 with
`ResponsesHostServer(agent).run()`. Di host adapter dey handle Responses history; di inner model
client no dey store another copy of di transcript.

> **Design note.** Earlier drafts of dis lesson use `HandoffBuilder` multi-agent workflow (Triage → specialists). Di agent wey dem ship na one agent wey dey use tools, wey make am simpler to deploy and understand for onboarding-style Q&A. For example of multi-agent orchestration and handoffs, see Lesson 2 and Lesson 3.

## Smoke Testing di Hosted Agent (CI Gate)

If hosted agent deploy "successfully", na only proof say control plane accept di
definition — e no **prove** say di agent dey actually answer. Missing dependency,
wrong model routing, or expired connection fit make agent show green but no answer.

Dis lesson get lightweight **smoke test** wey dey act as quick, cheap check after deployment
gate. E dey use di [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action to POST prompts to di agent Foundry **Responses** endpoint
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
and check di text wey e return. E dey catch deployment problems, authentication regression,
changes wey drift from system prompt, and threading problem within seconds.

> Smoke tests **no be** replacement for full evaluations for
> [Lesson 3](../lesson-3-agent-evals/README.md) — dem dey work together. Smoke tests dey
> answer dis question: *"can you reach di agent, e dey respond, and e dey follow basic prompt expectations?"*;
> evaluations dey answer dis one: *"how good di response be?"*. Run dis cheap check every time you deploy.

### Wetin dem dey test

Di catalog dey for [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
and e dey test di agent three areas, whether e follow prompt, and multi-turn threading:

| Test | Wetin e dey check |
|------|------------------|
| `reachability` | Agent dey answer with text wey no empty and stay on topic |
| `employee-search` | File-search area dey return correct `200` (answer wey depend on data) |
| `learning-path` | Learning area dey repeat di topic and produce answer wey look like learning path |
| `coding-assistance` | Coding area dey return Python answer wey resemble code |
| `prompt-adherence-offtopic` | Answer no dey use specific cake-recipe terms; dis na rough check, no be quality evaluation |
| `threading-turn-1/2` | Conversation state dey remain across turns through `previous_response_id` |

### Run am for CI

Di [Foundry course validation workflow](../../../.github/workflows/smoke-test-hosted-agent.yml)
dey check Python behavior, frontend builds, deployment packaging and documentation without Azure
account. See [Validate the samples](../README.md#validate-the-samples) for di local commands.
Azure-connected smoke test dey separate: for Actions, choose **Foundry course validation → Run
workflow** for `main`, choose `hosted` and point am to agent wey don dey. E go send prompts wey you go pay for;
e no dey deploy resources.

Set up dis repository **variables** and **secrets** for di smoke job:

| Type | Name | Value |
|------|------|-------|
| Variable | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Variable | `HOSTED_AGENT_NAME` | Deployed agent name (for example, `dev-onboarding` — e must match your deployment) |
| Secret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC federated identity for `azure/login` |

Runner identity need di **Foundry User** role for **Foundry project scope** for dis
sample Responses and conversation operations. Dem bin call dis role **Azure AI User**;
before; di role ID no change. Use di role ID while dem dey roll out di new name:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Run am locally

You fit run di same catalog before you push. Get data-plane token wey scope to
`https://ai.azure.com/` and point di runner to your deployment:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Exit codes: `0` all pass, `1` one assertion fail, `2` runner error (bad catalog / token).

## Wetin dem validate

Dem check am on 10 December 2026 against temporary Microsoft Foundry project wey get `gpt-5.1` deployment.

| Step | Result |
|------|--------|
| `setup_vector_store.py` e wait make indexing finish, then agent dey answer employee-directory questions | Run for real |
| Run hosted agent locally: answer about directory wey get evidence, and coding answer | Run for real |
| Option A source deployment, `show`, `doctor`, two invocations for one session wey remember di first turn | Run for real with earlier build of di `azure.ai.agents` extension (beta.22) and again with `azd` 1.40.2 and `azure.ai.agents` 1.3.1 |
| Smoke test cases for `hosted-agent/tests/smoke-tests.json` against di deployed agent | Di first run pass 6 out of 7 because di agent answer one request wey no relate to di topic. Dem make di scope instructions for `main.py` stricter, then di replay pass 7 out of 7 with both toolchains |
| ChatKit backend tó ń ṣiṣẹ́ pẹ̀lú agent tí a ti deploy: ìdáhùn tó ń wá díẹ̀díẹ̀, àti bí ìjíròrò ṣe ń padà lẹ́yìn restart | Ṣiṣẹ́ live pẹ̀lú build extension tó ti wà tẹ́lẹ̀ nìkan. A kọ frontend náà, ṣùgbọ́n a kò fi browser ṣiṣẹ́ lórí rẹ̀ |
| `azd ai agent delete --force` | Ṣiṣẹ́ live; a ti yọ agent náà àti àwọn version rẹ̀ kúrò |
| Àwọn test offline (`hosted-agent` 2, `chatkit-server` 4), build container àti `/readiness` probe | Àwọn test àti build container ń kọjá ní local; `/readiness` ó ń dá HTTP 200 padà, Docker health check náà sì ń kọjá. A ti ṣètò àwọn wọ̀nyí gẹ́gẹ́ bí PR CI checks; workflow tí a tún kọ kò tíì ṣiṣẹ́ lórí GitHub |

**A kò tíì ṣiṣẹ́:** Aṣàyàn B (`deploy.py` títẹ̀ sí registry tìrẹ àti fíforúkọsílẹ̀ image náà), àti
manual GitHub Actions smoke job, àti build container CI tí GitHub ń ṣiṣẹ́

## Bí a ṣe ń yanjú ìṣòro

### Agent kò dáhùn
- Ṣàyẹ̀wò pé a ti deploy hosted agent náà àti pé ó ń ṣiṣẹ́ ní Microsoft Foundry
- Ṣàyẹ̀wò pé `HOSTED_AGENT_NAME` bá deployment rẹ mu àti pé release version kan wà ní ipò **tó ń ṣiṣẹ́**

### Àwọn àṣìṣe vector store
- Rí i dájú pé `VECTOR_STORE_ID` ti ṣètò dáadáa
- Ṣàyẹ̀wò pé vector store náà ní data àwọn òṣìṣẹ́ nínú

### Àwọn àṣìṣe ìfìdí ìdánimọ̀
- Ṣiṣẹ́ `az login` láti tún àwọn credential ṣe
- Rí i dájú pé o ní àṣẹ láti wọlé sí project Microsoft Foundry náà

## Àwọn ohun èlò ìtọ́kasí

- [Àwọn hosted agent Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Àwọn àpẹẹrẹ OpenAI ChatKit tí a self-host](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [Fi GitHub Actions ṣe Smoke Test àwọn Microsoft Foundry Agent (àkọsílẹ̀ blog)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Àkótán Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agent nínú Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Lo Microsoft Copilot harness pẹ̀lú prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ìkéde Microsoft Copilot harness àti resilience àwọn hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Àwọn agent tí Microsoft Copilot harness ń ṣiṣẹ́ fún ní Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Fi àwọn declarative agent àti custom engine agent wé fún Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Ìsopọ̀ Microsoft Agent Framework pẹ̀lú Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ìṣàkóso àṣẹ gẹ́gẹ́ bí ipa nínú Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Àwọn ìgbésẹ̀ tó kàn

Fún **agent ìdánwò pàtó kan**, ṣiṣẹ́ `azd ai agent show --output json` ní inú copy tí a ti initialize
kí o sì jẹ́rìí sí orúkọ náà kí o tó ṣiṣẹ́ `azd ai agent delete --force`. Èyí yóò pa **gbogbo version**
kúrò, yóò sì fòpin sí sessions agent náà. Yọ gbogbo ìjíròrò ìdánwò kúrò, àti employee-directory
vector store **àti source file tí a upload lọ́tọ̀ rẹ̀** kìkì bí o bá dá wọn sílẹ̀ fún ìdánwò yìí.
Yọ gbogbo image tí o dá sílẹ̀ kúrò. Pa lab
resource group kan kìkì lẹ́yìn tó o ti jẹ́rìí pé kò ní shared project, model tàbí data kankan. Dá
server local dúró, kí o sì pa `chatkit-server/chatkit_onboarding.db` bí o kò bá nílò transcript rẹ̀ mọ́.

Agent rẹ ń ṣiṣẹ́ lórí infrastructure tí Microsoft ń ṣàkóso. Tó o bá fẹ́ mú un lọ sí production ilé-iṣẹ́ —
ṣíṣàkóso ibi tí data rẹ̀ ń gbé (data sovereignty, private networking, àti lílo Azure tìrẹ
Cosmos DB / Storage / AI Search) àti ṣíṣàkóso àwọn tool rẹ̀ — tẹ̀síwájú sí
**[Ẹ̀kọ́ 5: Àwọn Hosted Agent fún Production](../lesson-5-hosted-agents-production/README.md)**, èyí tí
ń ṣàlàyé ìyàtọ̀ pàtàkì tó wà láàárín **Hosted Agents** àti **Capability Hosts**.

Lẹ́yìn tí o bá ti deploy agent náà, o tún lè [ṣiṣẹ́ ẹ́ ní àkókò tí a ṣètò pẹ̀lú routines](../lesson-10-routines/README.md)
(preview) àti [ṣàkíyèsí rẹ̀ ní production](../lesson-12-production-monitoring/README.md).
Tó o bá fẹ́ lo smoke test àti evaluation láti ṣàyẹ̀wò àwọn àyípadà, lẹ́yìn náà gbé version tí a ti dán wò síwájú, wo
[Ẹ̀kọ́ 13: CI/CD fún Agents](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->