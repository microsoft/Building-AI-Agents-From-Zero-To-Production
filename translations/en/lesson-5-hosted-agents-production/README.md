# Lesson 5: Production Hosted Agents — Storage, Memory & Governance

In [Lesson 4](../lesson-4-agentdeployment/README.md) you deployed the Developer Onboarding
Agent as a **Microsoft Foundry Hosted Agent** and put a ChatKit frontend in front of it. That
lesson answered *"how do I ship an agent?"*. This lesson answers the questions that come next
in an enterprise: **Where is my agent's data stored? Who controls it? How do I meet compliance,
networking, and governance requirements?**

The single most important idea in this lesson is the difference between a **Hosted Agent** and a
**Capability Host** — two concepts that are easy to confuse but solve completely different
problems.

## Learning Objectives

By the end of this lesson you will be able to:

- Explain what a **Hosted Agent** gives you (Microsoft-managed execution) and what it does **not**.
- Choose who owns orchestration: a prompt agent, the Microsoft Copilot harness **(preview)** in
  Foundry, or your hosted-agent code.
- Explain what a **Capability Host** is and precisely when you need one.
- Choose between **basic agent setup** (Microsoft-managed storage) and **standard agent setup**
  (bring-your-own Azure resources).
- Understand how **conversation history, file uploads, and vector stores** are persisted, and how
  to redirect them to your own Azure Cosmos DB, Azure Storage, and Azure AI Search.
- Apply governance controls: data sovereignty, private networking, and **Hosted MCP tool approval**.

---

## Prerequisites

1. Completed [Lesson 4](../lesson-4-agentdeployment/README.md) — you have a hosted agent deployed.
2. A **Microsoft Foundry** project, and an Azure account with permission to create resources
   (Cosmos DB, Storage, Azure AI Search) and assign roles in the subscription/resource group.
3. **Azure CLI** authenticated: `az login` (and `az account set --subscription <id>` if you have
   more than one subscription).
4. If you follow the optional provisioning procedure, **Azure CLI with Bicep** and quota for
   the chosen model, SKU and region. No Python package installation is required for this lesson.

> This lesson is mostly conceptual and control-plane focused. You can read it end-to-end without
> provisioning anything, then use the hands-on exercises when you are ready to configure a
> standard setup.

---

## 1. Hosted Agents: what Foundry manages for you

A **Hosted Agent** is an agent whose *execution environment* is fully managed by Microsoft
Foundry Agent Service. When you deploy a hosted agent (as you did in Lesson 4), Foundry provides:

- **Compute** — the runtime that executes your agent code and tools.
- **Compute sizing** — Foundry manages sandbox allocation; Lesson 4's `azure.yaml` requests
  CPU and memory for each sandbox.
- **Identity** — a managed identity for the agent, so it authenticates to Azure without secrets.
- **Observability** — tracing and telemetry (see Lesson 3's observability section).
- **Session management** — the platform manages hosted sessions. Callers must still identify
  the conversation, chain responses or send the history needed for the next turn.

> **Key point:** You do **not** need to configure a Capability Host simply to *run* a Hosted
> Agent. A hosted agent works out of the box on Microsoft-managed infrastructure.

> **Hosting option (preview).** By default Foundry also operates the compute. If your
> organisation must run agent workloads inside its own Kubernetes boundary, Foundry can host
> the same container agent on an **AKS cluster you own**. That moves cluster operations to you
> and has feature differences. See [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operate a deployed hosted agent

From the **initialized deployment directory** in Lesson 4, inspect the version and its callable
endpoint. `show` reports whether the version is active; `endpoint show` reports how clients can
reach it. Neither command sends a model request.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Use the `agent_session_id` returned by `create` for `SESSION_ID` below (Bash). This session is
a VM-isolated sandbox, **not** a transcript. Normally the first invocation creates one for you;
create one explicitly when you need to stage a file before the first request.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` releases running compute and preserves an ordinary session's files; `delete` permanently
removes the session and its files. Neither is a substitute for deleting a Responses conversation.
Foundry scales **per session**, not per replica: the Lesson 4 CPU and RAM allocation is billed
for each active sandbox, including idle time until suspension. Check [hosted-agent regional
availability and pricing](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
before choosing a deployment region. No preview switches are needed for this exercise.
To invoke the agent automatically on a timer or event, see [Lesson 10: routines](../lesson-10-routines/README.md) (preview).
For pull-request evaluation gates, smoke tests, staged deployment and promotion, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent or Copilot harness?

In [Lesson 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), you chose an agent type
before choosing deployment details. A **Hosted Agent** is about *where your agent runs*, but
the type and runtime choice also establish **who owns the orchestration**. Foundry hosting
your code doesn't mean Foundry defines its control flow.

| Choice in Foundry | Who owns orchestration? | What you maintain | Choose it when |
|---|---|---|---|
| **Prompt agent** | Foundry coordinates the configured model and supported tools | A versioned definition: model, instructions and tools | Configuration covers the task |
| **Prompt agent with Microsoft Copilot harness (preview)** | Microsoft operates the managed loop, tools, skills, sandbox workspace and built-in subagent delegation | The prompt-agent definition and reviewed tools and skills | You need multi-step tool, skill, file or command work without operating the runtime |
| **Hosted agent** | You own framework and application control flow; Foundry manages hosting | Code, container, dependencies, middleware and recovery behavior | You need custom state, branching, human approvals, handoffs or multi-agent orchestration |

The harness is a **runtime choice for a prompt agent**, not another agent type. Prompt agents
with or without the harness are invoked through the Responses API. Choose a hosted agent if
you need to change the framework, dependencies or process model rather than configure the
managed loop. Long-running resilience for hosted agents became generally available on
**28 October 2026**; your application still needs checkpoints and duplicate-action protection.
It isn't enabled merely by retaining a conversation.

> **Key point:** The Microsoft Copilot harness in Foundry is **(preview)**. Select it only at
> agent creation; switching an existing agent isn't supported. Bring-your-own-model isn't
> supported, and Microsoft doesn't recommend this preview runtime for production workloads.

Keep the data decision separate. **Capability Hosts** still decide where supported Agent Service
data lives, whichever agent type you choose; they don't select the orchestration engine.
The harness's conversation workspace isn't a replacement for durable output storage, and a
Capability Host isn't a switch for redirecting every sandbox file or external tool's data.
Review each connected service's storage and approval boundary.

Copilot Studio also offers the Microsoft Copilot harness alongside its standard harness.
Its natural-language authoring **(preview)**, skills, hooks, native Code Interpreter and memory
**(preview)** have their own support and usage-based Copilot Credits billing.
Studio's upgrade **(preview)** creates a new harness agent from a standard agent rather than
switching the existing agent in place.
Don't transfer Foundry's preview constraints or billing assumptions to another platform.

---

## 3. Hosted Agents vs Capability Hosts

**Hosted Agents and Capability Hosts solve different problems.**

**Hosted Agents** provide the Microsoft-managed execution environment, including compute, scaling,
identity, observability and session management. You do **not** need Capability Hosts simply to run
a Hosted Agent.

**Capability Hosts** are only required when you want Agent Service to use **customer-owned
resources** instead of Microsoft-managed storage. If you are happy with the default
Microsoft-managed storage, vector search and conversation persistence, **no Capability Host
configuration is required.**

If your organisation requires **data sovereignty, compliance controls or storage in your own
Azure Cosmos DB, Azure Storage Account and Azure AI Search resources**, then
you configure Capability Hosts to connect Agent Service to those resources.
Choose networking separately: private networking is supported with basic or standard setup,
subject to the [networking requirements](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

In one sentence:

> A **Hosted Agent** is about *where your agent runs*. A **Capability Host** is about *where your
> agent's data lives*.

| Concern | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Compute / scaling / identity | ✅ Provided | — |
| Observability / tracing | ✅ Provided | — |
| Conversation & thread session management | ✅ Provided | Redirects *where it is stored* |
| Where conversation history is stored | Microsoft-managed by default | Your Azure Cosmos DB |
| Where uploaded files are stored | Microsoft-managed by default | Your Azure Storage Account |
| Where vector embeddings are stored | Microsoft-managed by default | Your Azure AI Search |
| Required to run an agent? | Only if you choose the hosted-agent type | ❌ No — optional |
| Required for data sovereignty / BYO storage? | ❌ Not sufficient alone | ✅ Yes |

---

## 4. Basic vs Standard agent setup

Foundry describes the two data configurations as **basic** and **standard** agent setup.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### When to stay on basic setup (no Capability Host)

- Development, prototyping, and testing.
- Internal tools where Microsoft-managed storage satisfies your data-handling policy.
- You want the fastest path to a working agent with the least infrastructure.

### When you need standard setup (Capability Hosts)

- **Data sovereignty** — supported Agent Service data must remain in your Azure subscription/region.
- **Security control** — you must use your own storage accounts, databases, and search services.
- **Compliance** — you have regulatory or organizational requirements about where data lives.

Private networking alone doesn't require standard setup. Both basic and standard setup support
BYO virtual networks; standard setup additionally places supported agent data in your resources.

> **Recommendation from Microsoft:** use *separate* Foundry accounts/projects for standard vs
> basic setup. Existing agent definitions, files, conversations and vector stores **are not
> migrated** when you switch storage. Do not experiment on your working Lesson 4 project.

---

## 5. How Capability Hosts work

A **Capability Host** is a sub-resource you configure at **two scopes**: the Foundry **account**
and the Foundry **project**. It tells Agent Service where to store and process agent data:
conversation history, file uploads, and vector stores.

Two rules matter most:

1. **Account before project.** You cannot create a project capability host unless an
   account-level capability host already exists.
2. **No inheritance of configuration.** The **project** capability host is what Agent Service
   actually reads to decide which storage/conversation/vector resources to use. Account-level
   connections are *not* automatically used by a project — the project capability host must
   reference them explicitly.

### Connections a standard setup needs

Capability hosts reference **connections** (created in your Foundry account/project) that point at
your Azure resources:

| Capability host property | Stores | Your Azure resource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agent definitions + conversation history | Azure Cosmos DB |
| `storageConnections` | File uploads / blob storage | Azure Storage Account |
| `vectorStoreConnections` | Vector embeddings for retrieval/search | Azure AI Search |
| `aiServicesConnections` *(optional)* | Your own model deployments | Azure OpenAI |

Each connection must have `authType`, `category`, `target` (the service **endpoint URL**, not the
resource ID), and `metadata.ResourceId` (the full Azure resource ID) populated, or Agent Service
cannot resolve the resource at runtime.

### Configuring the capability hosts (control plane)

For a new test environment, use Microsoft's [standard setup Bicep template](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
It provisions or connects the storage services, configures the connections and role assignments,
and creates the capability hosts in the required order. Read the template's parameters **before**
deploying: select the supported `gpt-5.1` model version and capacity for your region rather than
accepting a default model, and review the optional telemetry resources. This can incur charges
even if nobody invokes the agent. Use the [private-network setup](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
instead of the public-network template when required.

The following **Azure Resource Manager** requests illustrate just the two capability-host
resources; they do **not** create the backing services, permissions or connections. First
create the **account** capability host and wait for successful provisioning:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Then create the **project** capability host that references your connections:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Constraints to remember:**
> - **One capability host per scope.** A second one at the same scope returns `409 Conflict`.
> - **No updates.** To change configuration you must **delete and recreate** the capability host.
> - **Deletion is destructive.** Deleting a capability host removes agents' access to the files,
>   conversations, and vector stores it pointed at.

### Verify it works

After configuration, run a test conversation and confirm that:

- Conversations appear in **your Azure Cosmos DB**.
- Uploaded files appear in **your Azure Storage account**.
- Vector data appears in **your Azure AI Search index**.

---

## 6. Memory & context management

"Session management" (a Hosted Agent feature) and "where threads are stored" (a Capability Host
concern) combine to give your agent **memory**:

- A Foundry **conversation** holds ordered chat items. Alternatively the Responses API can
  chain calls via `previous_response_id`, as in the Lesson 4 smoke tests. This is not the
  same as storing arbitrary process state or remembering all past chats.
- On **basic setup**, thread/conversation state lives in Microsoft-managed storage.
- On **standard setup**, that same state is persisted to **your Azure Cosmos DB** via
  `threadStorageConnections` — giving you durable, queryable, sovereign conversation history.

The Lesson 4 **ChatKit thread** is a separate record in the backend's SQLite database. Its
recent items are replayed on the next request. A Capability Host does **not** move that
database, traces, MCP traffic or external tool data into Cosmos DB. Account for those copies
separately when designing retention, access and deletion policies.

**Long-term memory (preview).** A conversation remembers one chat. To remember a user's facts
across separate conversations, use a Foundry memory store, covered in
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Governance & security checklist

Use this checklist when promoting a hosted agent from prototype to production:

- [ ] **Document the agent type and runtime choice;** don't put preview runtimes such as the
      Microsoft Copilot harness **(preview)** in Foundry into production.
- [ ] **Decide basic vs standard setup** using the questions in §4 — document the decision.
- [ ] **Data sovereignty:** if required, configure Capability Hosts so conversation history
      (Cosmos DB), files (Storage), and vectors (AI Search) stay in your subscription/region.
- [ ] **Private networking:** choose a supported BYO virtual-network configuration for basic or
      standard setup, and review outbound dependencies rather than assuming all tool traffic stays
      inside your network.
- [ ] **RBAC:** grant least privilege. Creating capability hosts needs **Contributor** on the
      Foundry account; assigning access to your Azure resources needs **User Access Administrator**
      or **Owner**.
- [ ] **Hosted MCP tool governance:** review every MCP server your agent can call and set an
      **approval mode** (see §8). Never expose an unreviewed external tool to a production agent.
- [ ] **Observability:** confirm tracing/telemetry is on (Lesson 3) so you can audit tool calls.
- [ ] **Cost:** BYO resources (Cosmos DB, AI Search, Storage) are billed to *your* subscription —
      size and monitor them. Basic setup folds storage into the managed service.

---

## 8. Hosted MCP tools & approval workflows

The Developer Onboarding Agent in Lesson 4 already uses a **Hosted MCP tool** — the
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) — added with:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

The **Model Context Protocol (MCP)** is an open standard that lets an agent discover and call
external tools over a uniform interface. **Hosted MCP tools** let Foundry call an MCP server on the
agent's behalf. Two governance levers matter in production:

- **`approval_mode`** — controls whether a human/caller must approve each tool invocation.
  - `never_require` is convenient for a trusted, read-only server like Microsoft Learn.
  - For servers that can **write** or reach sensitive systems, require approval so a call is
    reviewed before it executes. This is your **approval workflow**.
- **Server allow-listing** — only connect MCP servers you have reviewed and trust. Treat an MCP
  URL like any other production dependency.

> **Design exercise:** change the policy on paper to `always_require`. Where would you show
> the tool name and arguments, authenticate the reviewer, and send their approval or rejection
> back to the agent? Lesson 4's text-only ChatKit adapter does **not** implement that round trip;
> changing the flag alone won't create a confirmation UI.

---

## What is validated

Checked on 10 December 2026 with `azd` 1.40.2 and `azure.ai.agents` 1.3.1 against a throwaway
Microsoft Foundry project, using the Lesson 4 agent.

- **Run live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` and `delete --force`.
- **Run live through the SDK, not the CLI:** creating, listing and showing a session. Sign-in latency on the
  test machine made the equivalent `azd ai agent sessions create`, `list` and `show` calls fail intermittently, so
  the exact commands in [Operate a deployed hosted agent](#operate-a-deployed-hosted-agent) are not
  live-verified for those three subcommands (they do exist in the CLI help).
- **Not run:** a standard setup with Capability Hosts (sections 3 to 5), bring-your-own storage, and the
  governance checklist. Treat those sections as design guidance, and check each command against the linked
  Learn page before you run it in your environment.

---

## Hands-on exercises

1. **Classify a scenario.** For each of these, decide *basic* or *standard* setup and justify it:
   (a) a hackathon demo, (b) a healthcare onboarding assistant handling PII, (c) an internal
   FAQ bot, (d) a bank agent that must keep all data in-region.
2. **Map the storage.** For the Lesson 4 agent, list which capability-host property would store
   its (a) chat history, (b) uploaded employee files, (c) vector embeddings.
3. **Design an approval workflow.** Add a hypothetical "create Jira ticket" MCP tool to the agent.
   What `approval_mode` would you use and why?
4. **Cost trade-off.** Write two or three sentences on the cost implications of moving from basic
   to standard setup for a high-traffic agent.
5. **Classify a scenario: prompt agent, prompt agent + Copilot harness, or hosted agent.**
   Choose for (a) an FAQ using supported search tools, (b) a preview-only experiment that researches
   files with skills and shell commands, and (c) a production onboarding workflow with custom
   middleware, approvals and specialist handoffs. Explain who owns orchestration and why the
   Microsoft Copilot harness **(preview)** in Foundry isn't a production choice.

---

## Resources

- [Standard setup Bicep template and prerequisites](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard agent setup (built-in enterprise readiness)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Use your own resources](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Set up your agent environment (basic vs standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Set up private networking for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Add a connection to your project](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use the Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents powered by the Microsoft Copilot harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Resilience for long-running hosted agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Networking options for Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent on your own AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — see [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Upgrade to the Microsoft Copilot harness in Copilot Studio (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Cleanup:** If you provisioned a dedicated lab, review its resources and remove the lab
resource group when finished. Deleting only the agent does not stop billing for its BYO
search, database, storage or monitoring resources. Do not delete shared resources.

**Previous:** [Lesson 4 — Agent Deployment](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Next:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->