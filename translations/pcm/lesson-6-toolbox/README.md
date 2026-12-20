# Lesson 6: Microsoft Toolbox — Tools wey Agents fit Use under Governance

From [Lesson 5](../lesson-5-hosted-agents-production/README.md) your hosted agent dey run for
production with the storage and governance setup wey your organisation need. But look back at the
Lesson 4 agent: every tool na **hardcoded** inside `main.py` — the Microsoft Learn MCP URL, the
file-search vector store, and so on. E dey work for one agent. But e **no** fit scale to
organisation wey get plenty agents and teams.

This lesson introduce **Microsoft Toolbox**: the way Foundry dey let you define selected
tools **once**, manage dem **for one central place**, and make any agent fit use dem through one **single,
endpoint wey get governance**. The [Toolbox service don generally available](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
individual tools and client integrations fit get different release status.

## Wetin You Go Learn

By the end of this lesson, you go fit:

- Explain the tool-sprawl problem wey Toolbox dey solve.
- Describe how to build, find, use, and govern toolbox tools.
- **Build** one toolbox version with the Foundry SDK.
- **Use** one toolbox from local Microsoft Agent Framework agent through one MCP endpoint.
- Use **versioning** to release tool changes without changing agent code or redeploying am.
- Apply **governance**: RBAC, credential injection, and guardrail (RAI) policies.

---

## Wetin You Need Before You Start

1. Don complete [Lesson 4](../lesson-4-agentdeployment/README.md) and e go better if you don do
   [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. One **Microsoft Foundry** project wey you get permission to create and manage toolbox resources.
3. **Azure CLI** wey don authenticate: `az login`. The sample dey request tokens for
   `https://ai.azure.com/.default` using your developer identity.
4. **Python 3.12+** with the course dependencies installed (`python -m pip install -r requirements.txt`
   from the repository root).
5. One model deployment (for example `gpt-5.1`). For the root `.env`, set `FOUNDRY_PROJECT_ENDPOINT`
   to your project endpoint and `FOUNDRY_MODEL` to the **deployment name**.

---

## 1. The problem: tool sprawl

One agent fit depend on many tools — REST APIs, MCP servers, connectors, and flows — and each one get
im own authentication method and team wey dey responsible. As you scale across an organisation:

- Teams dey **build the same tools again** one by one.
- **Credentials dey get copied** across agents and repos.
- **Governance dey inconsistent** — every agent dey enforce (or forget) policy by itself.
- E **hard to see** which tools dey or who dey use dem.

Developers dey get stuck — no be because the models no sabi, but because **tool integration don become
the main blockage**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

Enterprises already get the infrastructure — gateways, credential vaults, policies, observability.
Wetin dey miss na developer experience wey go package am as something **wey dem fit use again,
find, and govern by default**. Na Toolbox be that.

---

## 2. Wetin Toolbox be

One **Toolbox** na one **Foundry resource wey dem manage**. You define selected tools once, manage
dem centrally for Foundry, and make dem available through **one MCP-compatible endpoint** wey any
agent fit use. When e dey run, the platform dey handle **credential injection, token refresh, and
enforcement of enterprise policies**.

Because toolbox na resource wey dem manage, you fit add, remove, or reconfigure tools **without
changing code for your agent** — the agent dey connect to the same endpoint every time.

The [Toolbox overview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
explain four ways to work with tools:

| Pillar | Wetin e dey make possible |
|--------|-----------------|
| **Build** | Choose tools, configure how dem connect, and publish one version. |
| **Find** | Use tool search to find useful tools without listing every definition for each model request. |
| **Use** | Connect agent to one MCP-compatible endpoint to find and call tools. |
| **Govern** | Manage access, policies, and version promotion from one central place. |

The consumption surface dey **open**: any MCP-compatible runtime or client fit use toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, or
custom code.

Different agent types fit share toolboxes; dem no dey only for hosted agents.
Prompt agent wey dey use Microsoft Copilot harness **(preview)** fit call toolbox, but im own
instance identity need the **Foundry User** role for the project, separate from your user role.
Assign that role only after the agent don exist; see the
[harness identity prerequisites](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Kinds of tools wey toolbox fit contain

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (preview), plus one
**Guardrail (RAI) policy** wey dem apply for toolbox level.

> **Tip:** Use different names and clear descriptions so the model fit tell similar tools apart.
> Check the [toolbox guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> to see which tools, regions, models, and clients dem support.

---

## 3. Build one toolbox

With the course `azure-ai-projects` package, use `project.toolboxes.create_version` and one
tool class wey na only for toolbox. The example wey follow dey publish one version wey contain read-only
Microsoft Learn documentation search. **If you run am, e go write to your Foundry project**. If you already
get toolbox, skip this step and use im consumer endpoint.

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

The public Learn MCP server no need downstream credential. For server wey get protection,
configure one Foundry **connection** and refer to am with im `project_connection_id`; no put API
key for your agent. You fit also manage toolboxes with REST API, `azd`, or the Foundry Toolkit.

---

## 4. Use toolbox from your agent

Toolbox dey provide one **MCP endpoint**. Two patterns dey:

| Role | Endpoint | When to use am |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Connect agents. E dey always serve the **default version**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test one particular version before you promote am. |

> **Connect agents to the *consumer* endpoint.** Because e dey always serve the default version, you
> fit promote new versions **without changing agent code or redeploying am**.

### Connect the local agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) dey use `FoundryToolbox`, wey the
prerelease `agent-framework-foundry-hosting` package provide. E different from hosted MCP tool wey model service call;
this adapter dey run inside your agent process. E dey authenticate **both** tool discovery and tool calls
and map the toolbox settings for each tool’s approval to Agent Framework approval requests.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Set these variables for your root `.env`. Use the trusted HTTPS endpoint for your own toolbox:
the adapter dey send Foundry bearer token to that URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Check am first.** Use authenticated MCP client with the **version-specific** endpoint and
> `tools/list` to check the tool names. Listing show say discovery work, no be downstream access: test one
> read-only tool call before you promote the version.

### Run the consume sample

From the repository root:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Open the local DevUI URL wey dem print for port **8096**. If e ask, use the DevUI token wey dem print for
your terminal; na only for this local session. For the example above, ask “Search Microsoft
Learn for the prerequisites for a Foundry toolbox.” Check the tool name and arguments before
you approve the search. If discovery or the call return `401` or `403`, check which identity dey
access the toolbox and, separately, which connection dey access im downstream service.

To check how the sample connect **without Azure**, run `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
E dey use loopback MCP server and synthetic token, no be Foundry project.

---

## 5. Versioning: release tool changes safely

Toolbox versioning give you clear control over when changes go take effect:

1. **Create** new toolbox version with the updated set of tools.
2. **Test** am against the version-specific (developer) endpoint.
3. **Promote** am to `default_version` when you ready.

Every agent wey dey point to the **consumer** endpoint go automatically start using the version wey dem promote — **no
code changes, no redeployment**. (The first version wey you create go automatically become the default.)

This na tool-governance version of blue/green deploy: you check one change by itself,
then change the default for all consumers at once.

---

## 6. Governance: how Toolbox dey improve control

Toolbox dey **get governance by default**. These na the governance controls wey you suppose know:

- **RBAC.** Give the **Foundry User** role for the toolbox project to the **developer** wey
  dey manage versions and, for OAuth flows, each **end user** wey dem dey use im identity as proxy.
  Prompt agents also need the role for their own instance identity. For hosted agents,
  check the calling identity and connection authentication requirements; no assume say
  your developer permissions go carry over to runtime.
- **Credentials for one central place.** Tool credentials dey inside Foundry **connections**, no be inside agent code
  or `.env` files. The platform dey add dem and refresh tokens while e dey run.
- **Guardrails (RAI policy).** Attach one named responsible-AI policy to toolbox version through
  `policies.rai_config.rai_policy_name`. E dey run for the **toolbox layer**, separate from any
  model-level content filter, and e dey check tool inputs and outputs.
- **MCP approval.** `tools/list` show the policy for each tool. The toolbox endpoint **no**
  block `tools/call` for `require_approval="always"`: the **agent runtime** must pause and wait
  for the user to decide before each call. No override the adapter metadata policy with one
  general “never require”. See [Enforce tool approval](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Private networking.** Toolbox dey support virtual-network setups for enterprises wey
  want make traffic remain inside their network.
- **Visibility.** Because tools dey listed for one central place, you finally get list of wetin
  dey and who dey use am.

---

## Practical exercises

1. **Refactor Lesson 4.** The Lesson 4 agent hardcode Microsoft Learn MCP tool. Plan how you
   go move that tool enter one `agent-tools` toolbox and change `main.py` to point to toolbox consumer
   endpoint. Wetin go change for `main.py`? Wetin no go dey there again?
2. **Plan one version update.** You need add Web Search tool to live toolbox wey five
   agents dey use. Describe the create → test → promote sequence and explain why none of the five agents
   need redeploy.
3. **Choose the auth identities.** For hosted agent wey dey call OAuth-based MCP tool through
   toolbox, list the identities wey need the **Foundry User** role and explain why.
4. **Where to put the guardrail.** Explain the difference between model-level content filter and
   toolbox guardrail, and give one example of when na toolbox guardrail you specifically need.

---

## Related: skills

Toolbox dey share **tools** (things wey agent fit call). One **skill** dey share **instructions** (one versioned package of knowledge wey agent dey follow). [Lesson 14](../lesson-14-memory-and-skills/README.md) (preview) compare the two and show how to create and version skill.

---

## Resources

- [Create, test, and deploy toolbox for Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Tool catalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Guardrails overview](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Start using Foundry for VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents wey Microsoft Copilot harness dey power for Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Wetin come before:** [Lesson 5 — Agents wey dem host for production](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Wetin dey next:** [Multi-Agent & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->