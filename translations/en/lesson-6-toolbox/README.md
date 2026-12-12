# Lesson 6: Microsoft Toolbox — Governed Tools for Agents

By [Lesson 5](../lesson-5-hosted-agents-production/README.md) your hosted agent runs in
production with the storage and governance posture your organisation needs. But look back at the
Lesson 4 agent: every tool was **hardcoded** into `main.py` — the Microsoft Learn MCP URL, the
file-search vector store, and so on. That works for one agent. It does **not** scale to an
organisation with dozens of agents and teams.

This lesson introduces **Microsoft Toolbox**: the way Foundry lets you define a curated set of
tools **once**, manage them **centrally**, and expose them to any agent through a **single,
governed endpoint**. The [Toolbox service is generally available](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
individual tools and client integrations can have a different release status.

## Learning Objectives

By the end of this lesson you will be able to:

- Explain the tool-sprawl problem Toolbox solves.
- Describe how to build, discover, consume, and govern toolbox tools.
- **Build** a toolbox version with the Foundry SDK.
- **Consume** a toolbox from a local Microsoft Agent Framework agent via one MCP endpoint.
- Use **versioning** to ship tool changes with no agent code changes or redeploys.
- Apply **governance**: RBAC, credential injection, and guardrail (RAI) policies.

---

## Prerequisites

1. Completed [Lesson 4](../lesson-4-agentdeployment/README.md) and ideally
   [Lesson 5](../lesson-5-hosted-agents-production/README.md).
2. A **Microsoft Foundry** project with permission to create and manage toolbox resources.
3. **Azure CLI** authenticated: `az login`. The sample requests tokens for
   `https://ai.azure.com/.default` using your developer identity.
4. **Python 3.12+** with the course dependencies installed (`python -m pip install -r requirements.txt`
   from the repository root).
5. A model deployment (for example `gpt-5.1`). In the root `.env`, set `FOUNDRY_PROJECT_ENDPOINT`
   to your project endpoint and `FOUNDRY_MODEL` to the **deployment name**.

---

## 1. The problem: tool sprawl

A single agent can depend on many tools — REST APIs, MCP servers, connectors, and flows — each
with its own authentication model and owning team. As you scale across an organisation:

- Teams **re-implement the same tools** independently.
- **Credentials get duplicated** across agents and repos.
- **Governance becomes inconsistent** — every agent enforces (or forgets) policy on its own.
- There's **little visibility** into what tools exist or who is using them.

Developers stall — not because the models aren't capable, but because **tool integration becomes
the bottleneck**.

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

Enterprises already have the infrastructure — gateways, credential vaults, policies, observability.
What was missing is a developer experience that packages it into something **reusable,
discoverable, and governed by default**. That is Toolbox.

---

## 2. What a Toolbox is

A **Toolbox** is a **managed Foundry resource**. You define a curated set of tools once, manage
them centrally in Foundry, and expose them through **a single MCP-compatible endpoint** that any
agent can consume. At runtime the platform handles **credential injection, token refresh, and
enterprise policy enforcement**.

Because a toolbox is a managed resource, you can add, remove, or reconfigure tools **without
changing code in your agent** — the agent always connects to the same endpoint.

The [Toolbox overview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
describes four ways to work with tools:

| Pillar | What it enables |
|--------|-----------------|
| **Build** | Select tools, configure their connections, and publish a version. |
| **Discover** | Use tool search to find relevant tools without listing every definition in each model request. |
| **Consume** | Connect an agent to one MCP-compatible endpoint to discover and call tools. |
| **Govern** | Manage access, policies, and version promotion centrally. |

The consumption surface is **open**: any MCP-compatible runtime or client can use a toolbox —
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio, or
custom code.

Toolboxes are shared across agent types, not reserved for hosted agents.
A prompt agent using the Microsoft Copilot harness **(preview)** can call a toolbox, but its own
instance identity needs the **Foundry User** role on the project, separately from your user role.
Assign that role only after the agent exists; see the
[harness identity prerequisites](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Tool types a toolbox can contain

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (preview), plus a
**Guardrail (RAI) policy** applied at the toolbox layer.

> **Tip:** Use distinct names and clear descriptions so the model can tell similar tools apart.
> Check the [toolbox guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> for support by tool, region, model, and client.

---

## 3. Build a toolbox

With the course's `azure-ai-projects` package, use `project.toolboxes.create_version` and a
toolbox-specific tool class. The following example publishes a version containing the read-only
Microsoft Learn documentation search. **Running it writes to your Foundry project**. If you already
have a toolbox, skip this step and use its consumer endpoint.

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

The public Learn MCP server doesn't need a downstream credential. For a protected server,
configure a Foundry **connection** and reference its `project_connection_id`; don't put an API
key in your agent. You can also manage toolboxes with the REST API, `azd`, or the Foundry Toolkit.

---

## 4. Consume a toolbox from your agent

A toolbox exposes an **MCP endpoint**. There are two patterns:

| Role | Endpoint | When to use |
|------|----------|-------------|
| **Toolbox consumer** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | Connect agents. Always serves the **default version**. |
| **Toolbox developer** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | Test a specific version before promoting it. |

> **Connect agents to the *consumer* endpoint.** Because it always serves the default version, you
> can promote new versions **without changing agent code or redeploying**.

### Connect the local agent

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) uses `FoundryToolbox`, supplied by the
prerelease `agent-framework-foundry-hosting` package. Unlike a hosted MCP tool invoked by the model service,
this adapter runs in your agent process. It authenticates **both** tool discovery and tool calls
and maps the toolbox's per-tool approval settings to Agent Framework approval requests.

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

Set these variables in your root `.env`. Use the trusted HTTPS endpoint of your own toolbox:
the adapter sends a Foundry bearer token to that URL.

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **Verify first.** Use an authenticated MCP client with the **version-specific** endpoint and
> `tools/list` to inspect the tool names. Listing proves discovery, not downstream access: test a
> read-only tool call before promoting the version.

### Run the consume sample

From the repository root:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

Open the local DevUI URL printed for port **8096**. If prompted, use the DevUI token printed in
your terminal; it is for this local session only. For the example above, ask “Search Microsoft
Learn for the prerequisites for a Foundry toolbox.” Review the tool name and arguments before
approving the search. If discovery or the call returns `401` or `403`, check which identity
accesses the toolbox and, separately, which connection accesses its downstream service.

To check the sample wiring **without Azure**, run `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
It uses a loopback MCP server and a synthetic token, not a Foundry project.

---

## 5. Versioning: ship tool changes safely

Toolbox versioning gives you explicit control over when changes take effect:

1. **Create** a new toolbox version with the updated tool set.
2. **Test** it against the version-specific (developer) endpoint.
3. **Promote** it to `default_version` when you're ready.

Every agent pointed at the **consumer** endpoint picks up the promoted version automatically — **no
code changes, no redeployment**. (The first version you create is auto-promoted to the default.)

This is the tool-governance equivalent of a blue/green deploy: you validate a change in isolation,
then flip the default for every consumer at once.

---

## 6. Governance: how Toolbox improves control

Toolbox is **governed by default**. The governance levers you should know:

- **RBAC.** Grant the **Foundry User** role on the toolbox's project to the **developer** who
  manages versions and, for OAuth flows, each **end user** whose identity is proxied.
  Prompt agents also need the assignment on their own instance identity. For hosted agents,
  verify the calling identity and connection's authentication requirements rather than assuming
  your developer permissions carry over to the runtime.
- **Centralised credentials.** Tool credentials live in Foundry **connections**, not in agent code
  or `.env` files. The platform injects them and refreshes tokens at runtime.
- **Guardrails (RAI policy).** Attach a named responsible-AI policy to a toolbox version via
  `policies.rai_config.rai_policy_name`. It runs at the **toolbox layer**, independently of any
  model-level content filter, screening tool inputs and outputs.
- **MCP approval.** `tools/list` reports the per-tool policy. The toolbox endpoint **does not**
  block `tools/call` for `require_approval="always"`: the **agent runtime** must pause and wait
  for the user's decision before each call. Don't override the adapter's metadata policy with a
  blanket “never require”. See [Enforce tool approval](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Private networking.** Toolbox supports virtual-network configurations for enterprises that
  keep traffic inside their network.
- **Visibility.** Because tools are catalogued centrally, you finally get an inventory of what
  exists and who consumes it.

---

## Hands-on exercises

1. **Refactor Lesson 4.** The Lesson 4 agent hardcodes the Microsoft Learn MCP tool. Sketch how you
   would move that tool into a `agent-tools` toolbox and repoint `main.py` at the toolbox consumer
   endpoint. What changes in `main.py`? What no longer lives there?
2. **Design a version bump.** You need to add a Web Search tool to a live toolbox used by five
   agents. Describe the create → test → promote sequence and explain why none of the five agents
   need redeploying.
3. **Pick the auth identities.** For a hosted agent that calls an OAuth-based MCP tool through a
   toolbox, list which identities need the **Foundry User** role and why.
4. **Guardrail placement.** Explain the difference between a model-level content filter and a
   toolbox guardrail, and give one scenario where you need the toolbox guardrail specifically.

---

## Related: skills

A toolbox shares **tools** (things an agent can call). A **skill** shares **instructions** (a versioned package of know-how an agent follows). [Lesson 14](../lesson-14-memory-and-skills/README.md) (preview) compares the two and shows how to create and version a skill.

---

## Resources

- [Create, test, and deploy a toolbox in Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Tool catalog — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry provider (tools)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Guardrails overview](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [Get started with Foundry in VS Code (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use the Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents powered by the Microsoft Copilot harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**Previous:** [Lesson 5 — Production Hosted Agents](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **Next:** [Lesson 7 — Multi-Agent & A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->