# Lesson 6: Microsoft Toolbox — Tools wey dem dey govern for Agents

Na [Lesson 5](../lesson-5-hosted-agents-production/README.md) your hosted agent dey run for
production wit di storage and governance style wey your organisation need. But look back at di
Lesson 4 agent: every tool dey **hardcode** inside `main.py` — di Microsoft Learn MCP URL, di
file-search vector store, and so on. Dat one dey work for one agent. E no **go** fit scale reach
organisation wey get dozens of agents and teams.

Dis lesson introduce **Microsoft Toolbox**: di way Foundry dey allow you define curated set of
tools **once**, manage dem **from one central place**, and make any agent fit use dem through one **single,
endpoint wey dem govern**. Di [Toolbox service dey generally available](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
but individual tools and client integrations fit get different release status.

## Learning Objectives

By di time you finish dis lesson, you go fit:

- Explain di tool-sprawl problem wey Toolbox dey solve.
- Describe how to build, find, use, and govern toolbox tools.
- **Build** one toolbox version wit Foundry SDK.
- **Use** toolbox from local Microsoft Agent Framework agent through one MCP endpoint.
- Use **versioning** to release tool changes without changing agent code or redeploying am.
- Apply **governance**: RBAC, credential injection, and guardrail (RAI) policies.

---

## Prerequisites

1. Don finish [Lesson 4](../lesson-4-agentdeployment/README.md) and e better make you don finish
   [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. One **Microsoft Foundry** project wey you get permission to create and manage toolbox resources.
3. **Azure CLI** wey don authenticate: `az login`. Di sample dey request tokens for
   `https://ai.azure.com/.default` using your developer identity.
4. **Python 3.12+** wit di course dependencies installed (`python -m pip install -r requirements.txt`
   from di repository root).
5. One model deployment (for example `gpt-5.1`). For di root `.env`, set `FOUNDRY_PROJECT_ENDPOINT`
   to your project endpoint and `FOUNDRY_MODEL` to di **deployment name**.

---

## 1. Di problem: tool sprawl

One agent fit depend on plenty tools — REST APIs, MCP servers, connectors, and flows — and each one
get im own authentication model and team wey own am. As you scale across organisation:

- Teams **dey build di same tools again** by demself.
- **Credentials dey duplicate** across agents and repos.
- **Governance no dey consistent** — every agent dey enforce (or forget) policy on im own.
- E **hard to see** which tools dey or who dey use dem.

Developers dey get stuck — no be because di models no sabi, but because **tool integration don become
di bottleneck**.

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

Enterprises don already get di infrastructure — gateways, credential vaults, policies, observability.
Wetin dey miss na developer experience wey go package am into someting **wey you fit reuse,
wey you fit find, and wey dem govern by default**. Na so Toolbox dey work.

---

## 2. Wetin Toolbox be

One **Toolbox** na **managed Foundry resource**. You define curated set of tools once, manage
dem centrally for Foundry, and make dem available through **one MCP-compatible endpoint** wey any
agent fit use. As e dey run, di platform dey handle **credential injection, token refresh, and
enterprise policy enforcement**.

Since toolbox na managed resource, you fit add, remove, or reconfigure tools **without
changing code for your agent** — di agent dey connect to di same endpoint all di time.

Di [Toolbox overview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
explain four ways to work wit tools:

| Pillar | Wetin e dey allow you do |
|--------|-----------------|
| **Build** | Choose tools, configure how dem connect, and publish one version. |
| **Discover** | Use tool search to find tools wey relevant without listing every definition for each model request. |
| **Consume** | Connect agent to one MCP-compatible endpoint to find and call tools. |
| **Govern** | Manage access, policies, and version promotion from one central place. |

Di consumption surface na **open**: any MCP-compatible runtime or client fit use toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, or
custom code.

Different agent types fit share Toolboxes; no be only hosted agents fit use dem.
One prompt agent wey dey use Microsoft Copilot harness **(preview)** fit call toolbox, but im own
instance identity need di **Foundry User** role for di project, separate from your user role.
Assign dat role only after di agent don exist; see di
[harness identity prerequisites](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tool types wey toolbox fit contain

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (preview), plus one
**Guardrail (RAI) policy** wey dem apply for toolbox level.

> **Tip:** Use different names and clear descriptions so di model fit tell similar tools apart.
> Check di [toolbox guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> to see support by tool, region, model, and client.

---

## 3. Build toolbox

Wit di course `azure-ai-projects` package, use `project.toolboxes.create_version` and one
tool class wey specific to toolbox. Di example wey follow dey publish one version wey get read-only
Microsoft Learn documentation search. **If you run am, e go write to your Foundry project**. If you don already
get toolbox, skip dis step and use im consumer endpoint.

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

Di public Learn MCP server no need downstream credential. For protected server,
configure Foundry **connection** and refer to am wit `project_connection_id`; no put API
key inside your agent. You fit manage toolboxes wit REST API too, `azd`, or Foundry Toolkit.

---

## 4. Use toolbox from your agent

Toolbox dey expose one **MCP endpoint**. Two patterns dey:

| Role | Endpoint | When to use am |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Connect agents. E dey always serve di **default version**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test one particular version before you promote am. |

> **Connect agents to di *consumer* endpoint.** Since e dey always serve di default version, you
> fit promote new versions **without changing agent code or redeploying am**.

### Connect di local agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) dey use `FoundryToolbox`, wey di
prerelease `agent-framework-foundry-hosting` package provide. E different from hosted MCP tool wey model service call;
dis adapter dey run inside your agent process. E authenticate **both** tool discovery and tool calls
and map toolbox per-tool approval settings to Agent Framework approval requests.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Set dese variables for your root `.env`. Use trusted HTTPS endpoint for your own toolbox:
di adapter dey send Foundry bearer token go dat URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Verify am first.** Use authenticated MCP client wit di **version-specific** endpoint and
> `tools/list` to check di tool names. Listing show say discovery work, e no prove downstream access: test one
> read-only tool call before you promote di version.

### Run di consume sample

From di repository root:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Open di local DevUI URL wey e print for port **8096**. If e ask, use di DevUI token wey e print for
your terminal; na only for dis local session. For di example above, ask “Search Microsoft
Learn for di prerequisites for Foundry toolbox.” Check di tool name and arguments before
you approve di search. If discovery or di call return `401` or `403`, check which identity dey
access di toolbox and, separately, which connection dey access im downstream service.

To check di sample setup **without Azure**, run `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
E dey use loopback MCP server and synthetic token, no be Foundry project.

---

## 5. Versioning: release tool changes safely

Toolbox versioning dey give you clear control over when changes go take effect:

1. **Create** new toolbox version wit di updated tool set.
2. **Test** am against di version-specific (developer) endpoint.
3. **Promote** am to `default_version` when you don ready.

Every agent wey point to di **consumer** endpoint go automatically get di promoted version — **no
code changes, no redeployment**. (Di first version wey you create dey automatically become default.)

Na di tool-governance version of blue/green deploy: you validate change by itself,
then change di default for every consumer at once.

---

## 6. Governance: how Toolbox dey improve control

Toolbox dey **govern by default**. Na dese governance controls you need to know:

- **RBAC.** Give di **Foundry User** role for di toolbox project to di **developer** wey
  dey manage versions and, for OAuth flows, each **end user** wey dem dey proxy im identity.
  Prompt agents need di assignment for dem own instance identity too. For hosted agents,
  check di calling identity and connection authentication requirements; no assume say
  your developer permissions go carry over to runtime.
- **Centralised credentials.** Tool credentials dey inside Foundry **connections**, no be inside agent code
  or `.env` files. Di platform dey inject dem and refresh tokens as e dey run.
- **Guardrails (RAI policy).** Attach named responsible-AI policy to toolbox version through
  `policies.rai_config.rai_policy_name`. E dey run for di **toolbox layer**, separate from any
  model-level content filter, and e dey screen tool inputs and outputs.
- **MCP approval.** `tools/list` dey report di policy for each tool. Di toolbox endpoint **no**
  block `tools/call` for `require_approval="always"`: di **agent runtime** must pause and wait
  for di user to decide before each call. No override di adapter metadata policy wit one
  blanket “never require”. See [Enforce tool approval](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Private networking.** Toolbox dey support virtual-network configurations for enterprises wey
  want make traffic remain inside dia network.
- **Visibility.** Since dem dey catalogue tools from one central place, you go finally get list of wetin
  dey and who dey use am.

---

## Hands-on exercises

1. **Refactor Lesson 4.** Di Lesson 4 agent hardcodes Microsoft Learn MCP tool. Sketch how you
   go move dat tool enter `agent-tools` toolbox and point `main.py` to di toolbox consumer
   endpoint. Wetin go change for `main.py`? Wetin no go dey there again?
2. **Plan version update.** You need add Web Search tool to live toolbox wey five
   agents dey use. Describe di create → test → promote steps and explain why none of di five agents
   need redeployment.
3. **Choose authentication identities.** For hosted agent wey dey call OAuth-based MCP tool through
   toolbox, list di identities wey need di **Foundry User** role and explain why.
4. **Where to put guardrail.** Explain di difference between model-level content filter and
   toolbox guardrail, and give one situation wey specifically need toolbox guardrail.

---

## Related: skills

Toolbox dey share **tools** (things wey agent fit call). One **skill** dey share **instructions** (one versioned package of know-how wey agent dey follow). [Lesson 14](../lesson-14-memory-and-skills/README.md) (preview) compare di two and show how to create and version skill.

---

## Resources

- [Create, test, and deploy toolbox for Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Tool catalogue — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Guardrails overview](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Start using Foundry for VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use Microsoft Copilot harness wit prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents wey Microsoft Copilot harness dey power for Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents wey dey for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [How Microsoft Agent Framework connect with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Wetin dey before:** [Lesson 5 — Agents wey dem host for production](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Wetin dey next:** [Lesson 7 — Multi-Agent & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->