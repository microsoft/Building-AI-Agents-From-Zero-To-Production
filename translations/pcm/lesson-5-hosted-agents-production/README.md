# Lesson 5: Hosted Agents wey dey Production — Storage, Memory & Governance

For [Lesson 4](../lesson-4-agentdeployment/README.md) you deploy Developer Onboarding
Agent as one **Microsoft Foundry Hosted Agent** and put one ChatKit frontend for am. That
lesson answer *"how I go ship one agent?"*. Dis lesson answer di questions wey come next
for enterprise: **Where dem dey store my agent data? Who dey control am? How I go meet compliance,
networking, and governance requirements?**

Di one most important idea for dis lesson na di difference between **Hosted Agent** and
**Capability Host** — two concepts wey easy to mix up but dem dey solve completely different
problems.

## Wetin You Go Learn

Before dis lesson finish, you go fit:

- Explain wetin **Hosted Agent** dey give you (execution wey Microsoft dey manage) and wetin e **no**.
- Choose who go own orchestration: prompt agent, di Microsoft Copilot harness **(wey dey preview)** for
  Foundry, or your hosted-agent code.
- Explain wetin **Capability Host** be and exactly when you need am.
- Choose between **basic agent setup** (storage wey Microsoft dey manage) and **standard agent setup**
  (your own Azure resources).
- Understand how dem dey save **conversation history, file uploads, and vector stores** and how
  to redirect dem go your own Azure Cosmos DB, Azure Storage, and Azure AI Search.
- Use governance controls: data sovereignty, private networking, and **approval for Hosted MCP tool**.

---

## Wetin You Need Before You Start

1. Finish [Lesson 4](../lesson-4-agentdeployment/README.md) — you don deploy one hosted agent.
2. One **Microsoft Foundry** project, and Azure account wey get permission to create resources
   (Cosmos DB, Storage, Azure AI Search) and assign roles for di subscription/resource group.
3. **Azure CLI** wey don authenticate: `az login` (and `az account set --subscription <id>` if you get
   more than one subscription).
4. If you follow di optional provisioning process, **Azure CLI with Bicep** and quota for
   di model, SKU and region wey you choose. You no need install any Python package for dis lesson.

> Dis lesson na mostly about concepts and control plane. You fit read am from beginning to end without
> provisioning anything, then use di hands-on exercises when you ready to configure
> standard setup.

---

## 1. Hosted Agents: wetin Foundry dey manage for you

One **Hosted Agent** na agent wey im *execution environment* Microsoft dey fully manage
Foundry Agent Service. When you deploy hosted agent (as you do for Lesson 4), Foundry dey provide:

- **Compute** — di runtime wey dey run your agent code and tools.
- **Compute sizing** — Foundry dey manage sandbox allocation; di `azure.yaml` requests
  for Lesson 4 na CPU and memory for each sandbox.
- **Identity** — one managed identity for di agent, so e fit authenticate to Azure without secrets.
- **Observability** — tracing and telemetry (check observability section for Lesson 3).
- **Session management** — di platform dey manage hosted sessions. People wey dey call am still need identify
  di conversation, join responses together or send di history wey next turn need.

> **Main point:** You **no** need configure Capability Host just to *run* one Hosted
> Agent. Hosted agent dey work straight away for infrastructure wey Microsoft dey manage.

> **Hosting option (preview).** By default Foundry dey manage di compute too. If your
> organisation must run agent workloads inside im own Kubernetes boundary, Foundry fit host
> di same container agent for one **AKS cluster wey you own**. Dat one mean say you go manage di cluster operations
> and some features go differ. See [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md).

### How to operate hosted agent wey you don deploy

From di **deployment directory wey you don initialize** for Lesson 4, check di version and di endpoint wey you fit call
. `show` dey report whether di version dey active; `endpoint show` dey report how clients fit
reach am. No one of di commands dey send model request.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Use di `agent_session_id` wey `create` return from `SESSION_ID` wey dey below (Bash). Dis session na
sandbox wey VM isolate, **e no be** transcript. Normally di first time you call am e go create one for you;
create one yourself when you need stage one file before di first request.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` dey release compute wey dey run and keep normal session files; `delete` dey permanently
remove di session and im files. No one of dem replace deleting Responses conversation.
Foundry dey scale **per session**, no be per replica: dem dey bill di CPU and RAM wey Lesson 4 allocate
for each active sandbox, including idle time until e suspend. Check [hosted-agent regional
availability and pricing](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
before you choose deployment region. You no need any preview switch for dis exercise.
To make agent run automatically for timer or event, see [Lesson 10: routines](../lesson-10-routines/README.md) (preview).
For pull-request evaluation gates, smoke tests, staged deployment and promotion, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent or Copilot harness?

For [Lesson 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), you choose agent type
before you choose deployment details. One **Hosted Agent** na about *where your agent dey run*, but
di type and runtime choice still decide **who go own orchestration**. Foundry hosting
no mean say your code no go define im control flow.

| Choice for Foundry | Who dey own orchestration? | Wetin you go maintain | Choose am when |
|---|---|---|---|
| **Prompt agent** | Foundry dey coordinate di configured model and supported tools | One versioned definition: model, instructions and tools | Configuration fit handle di task |
| **Prompt agent with Microsoft Copilot harness (wey dey preview)** | Microsoft dey operate di managed loop, tools, skills, sandbox workspace and built-in subagent delegation | Di prompt-agent definition and tools and skills wey dem review | You need multi-step tool, skill, file or command work without managing di runtime |
| **Hosted agent** | You own framework and application control flow; Foundry dey manage hosting | Code, container, dependencies, middleware and recovery behavior | You need custom state, branching, human approvals, handoffs or multi-agent orchestration |

Di harness na **runtime choice for prompt agent**, e no be another agent type. Dem dey invoke prompt agents
with or without harness through Responses API. Choose hosted agent if
you need change di framework, dependencies or process model instead of configuring di
managed loop. Long-running resilience for hosted agents become generally available on
**28 October 2026**; your application still need checkpoints and protection against duplicate actions.
E no go turn on just because you keep conversation.

> **Main point:** Microsoft Copilot harness for Foundry dey **(preview)**. Choose am only when you
> create di agent; you no fit switch one existing agent. E no support bring-your-own-model, and Microsoft no
> recommend dis preview runtime for production workloads.

Keep di data decision separate. **Capability Hosts** still decide where supported Agent Service
data dey, no matter which agent type you choose; dem no choose di orchestration engine.
Di harness conversation workspace no replace durable output storage, and
Capability Host no be switch to redirect every sandbox file or external tool data.
Check storage and approval boundary for every connected service.

Copilot Studio too get Microsoft Copilot harness alongside im standard harness.
Im natural-language authoring **(preview)**, skills, hooks, native Code Interpreter and memory
**(preview)** get their own support and usage-based Copilot Credits billing.
Studio upgrade **(preview)** dey create new harness agent from standard agent instead of
switching di existing agent in place.
No carry Foundry preview limits or billing assumptions go another platform.

---

## 3. Hosted Agents vs Capability Hosts

**Hosted Agents and Capability Hosts dey solve different problems.**

**Hosted Agents** dey provide execution environment wey Microsoft dey manage, including compute, scaling,
identity, observability and session management. You **no** need Capability Hosts just to run
one Hosted Agent.

**Capability Hosts** na only when you want Agent Service to use **resources wey customer own
instead of storage wey Microsoft dey manage. If you dey okay with default** storage wey Microsoft dey manage, vector search and conversation persistence,
you no need **configure Capability Host
at all.**

If your organisation require **data sovereignty, compliance controls or storage inside your own
Azure Cosmos DB, Azure Storage Account and Azure AI Search resources**, then
you go configure Capability Hosts to connect Agent Service to those resources.
Choose networking separately: basic or standard setup fit support private networking,
depending on di [networking requirements](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

One sentence summary:

> One **Hosted Agent** na about *where your agent dey run*. One **Capability Host** na about *where your
> agent data dey*.

| Matter | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Compute / scaling / identity | ✅ E dey provide | — |
| Observability / tracing | ✅ E dey provide | — |
| Conversation and thread session management | ✅ E dey provide | Redirects *where dem dey store am* |
| Where dem dey store conversation history | Microsoft dey manage am by default | Your Azure Cosmos DB |
| Where dem dey store uploaded files | Microsoft dey manage am by default | Your Azure Storage Account |
| Where dem dey store vector embeddings | Microsoft dey manage am by default | Your Azure AI Search |
| You need am to run agent? | Only if you choose hosted-agent type | ❌ No — e optional |
| You need am for data sovereignty / Your own storage? | ❌ E no enough by itself | ✅ Yes |

---

## 4. Basic vs Standard agent setup

Foundry dey describe di two data configurations as **basic** and **standard** agent setup.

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

### When to remain for basic setup (without Capability Host)

- Development, prototyping, and testing.
- Internal tools wey storage wey Microsoft dey manage satisfy your data-handling policy.
- You want di fastest way to get working agent with least infrastructure.

### When you need standard setup (Capability Hosts)

- **Data sovereignty** — supported Agent Service data must remain inside your Azure subscription/region.
- **Security control** — you must use your own storage accounts, databases, and search services.
- **Compliance** — you get regulatory or organisational requirements about where data dey.

Private networking alone no mean say you need standard setup. Both basic and standard setup dey support
your own virtual networks; standard setup additionally put supported agent data inside your resources.

> **Microsoft recommendation:** use *separate* Foundry accounts/projects for standard and
> basic setup. E no go migrate existing agent definitions, files, conversations and vector stores **when you
> switch** storage. No experiment with your working Lesson 4 project.

---

## 5. How Capability Hosts dey work

One **Capability Host** na sub-resource wey you configure for **two levels**: di Foundry **account**
and di Foundry **project**. E dey tell Agent Service where to store and process agent data:
conversation history, file uploads, and vector stores.

Two rules matter pass:

1. **Account first, then project.** You no fit create project capability host unless one
   account-level capability host don already exist.
2. **Configuration no dey inherit.** Di **project** capability host na wetin Agent Service
   really dey read to decide which storage/conversation/vector resources to use. Account-level
   connections *no dey* automatically used by project — project capability host must
   reference dem directly.

### Connections wey standard setup need

Capability hosts dey reference **connections** (wey you create for your Foundry account/project) wey dey point to
your Azure resources:

| Capability host property | Wetin e store | Your Azure resource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agent definitions + conversation history | Azure Cosmos DB |
| `storageConnections` | File uploads / blob storage | Azure Storage Account |
| `vectorStoreConnections` | Vector embeddings for retrieval/search | Azure AI Search |
| `aiServicesConnections` *(optional)* | Your own model deployments | Azure OpenAI |

Each connection must get `authType`, `category`, `target` (di service **endpoint URL**, no be di
resource ID), and `metadata.ResourceId` (full Azure resource ID) filled in, or Agent Service
no go fit find di resource when e dey run.

### How to configure capability hosts (control plane)

For new test environment, use di Microsoft [standard setup Bicep template](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
E dey provision or connect storage services, configure connections and role assignments,
and create capability hosts in di correct order. Read template parameters **before**
you deploy: choose di supported `gpt-5.1` model version and capacity for your region instead of
accepting default model, and check optional telemetry resources. Dis fit cost money
even if nobody call di agent. Use di [private-network setup](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
instead of public-network template when e necessary.

Di following **Azure Resource Manager** requests dey show only di two capability-host
resources; dem no **dey** create di backing services, permissions or connections. First
create di **account** capability host and wait make provisioning finish well:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Then create di **project** capability host wey dey use your connections:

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

> **Wetin you suppose remember:**
> - **Na one capability host per scope.** If you create another one for di same scope, e go return `409 Conflict`.
> - **No updates.** To change configuration, you gats **delete and create am again** di capability host.
> - **Deletion dey destructive.** If you delete capability host, agents no go fit access di files,
>   conversations, and vector stores wey e dey point to.

### Check say e dey work

After configuration, run test conversation and confirm say:

- Conversations dey show for **your Azure Cosmos DB**.
- Files wey you upload dey show for **your Azure Storage account**.
- Vector data dey show for **your Azure AI Search index**.

---

## 6. Memory & context management

"Session management" (na feature for Hosted Agent) and "where threads dey stored" (na concern for Capability Host
come together to give your agent) memory **A Foundry**:

- conversation **get chat items wey dey arranged. Or, Responses API fit** link calls together through
  , like di Lesson 4 smoke tests. Dis no be di `previous_response_id`same as storing any kind of process state or remembering all past chats.
  For
- basic setup **thread**, conversation state dey live for storage wey Microsoft dey manage./For
- standard setup **dat same state dey save to**, your Azure Cosmos DB **through** — so you get conversation history wey dey last, searchable, and under your control.
  `threadStorageConnections` Di Lesson 4

ChatKit thread **na separate record for di backend SQLite database. Di** recent items dey play again for di next request. Capability Host no dey
move dat **database, traces, MCP traffic or external tool data go inside Cosmos DB. Plan for those copies** separately when you dey design retention, access and deletion policies.
Long-term memory
preview

**One conversation fit remember one chat. To remember wetin user don talk (across separate conversations, use Foundry memory store, wey dem cover for).** Lesson 14
7. Governance & security checklist
[Use dis checklist when you dey move hosted agent from prototype go production:](../lesson-14-memory-and-skills/README.md).

---

## Write down di agent type and runtime choice

no put preview runtimes like di

- [ ] **Microsoft Copilot harness;** preview
      wey dey inside Foundry into production. **(Decide between basic and standard setup)** use di questions for §4 — write down di decision.
- [ ] **Data sovereignty** if na requirement, set up Capability Hosts make conversation history
- [ ] **Cosmos DB:** , files
      (Storage), and vectors (AI Search)remain for your subscription (region.) Private networking/choose supported BYO virtual-network configuration for basic or
- [ ] **standard setup, and check outbound dependencies instead of assuming say all tool traffic go remain:** inside your network.
      RBAC
      give only di least privilege needed. To create capability hosts, you need
- [ ] **Contributor:** for di **Foundry account; to give access to your Azure resources, you need** User Access Administrator
      or **Owner**
      Hosted MCP tool governance **check every MCP server wey your agent fit call and set an**.
- [ ] **approval mode:** see §8
      **. No ever expose external tool wey nobody don review to production agent.** (Observability)confirm say tracing
- [ ] **telemetry dey on:** Lesson 3/so you fit audit tool calls. (Cost) BYO resources
- [ ] **Cosmos DB, AI Search, Storage:** go charge (your) subscription — *set dia size and monitor dem. Basic setup include storage inside di managed service.* 8. Hosted MCP tools & approval workflows
      Di Developer Onboarding Agent for Lesson 4 already dey use

---

## Hosted MCP tool

— di **Microsoft Learn MCP server** — wey dem add wit:
[Di](https://learn.microsoft.com/en-us/training/support/mcp) Model Context Protocol

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

MCP **na open standard wey let agent find and call (external tools through one uniform interface.)** Hosted MCP tools
let Foundry call MCP server on di **agent behalf. Two governance controls matter for production:** — e control whether human
caller gats approve every tool call.

- **`approval_mode`** e dey convenient for trusted, read-only server like Microsoft Learn./For servers wey fit
  - `never_require` write
  - or reach sensitive systems, require approval make person **check am before e run. Na your** approval workflow
    Server allow-listing **— connect only MCP servers wey you don check and trust. Treat MCP**.
- **URL like any other production dependency.** Design exercise
  change di policy on paper to

> **. Where you go show:** di tool name and arguments, authenticate di person wey dey review am, and send dia approval or rejection `always_require`back to di agent? Di Lesson 4 text-only ChatKit adapter no
> dey
> implement dat round trip; **changing di flag alone no go create confirmation UI.** Wetin dem validate
> Dem check am on 10 December 2026 with

---

## 1.40.2 and

1.3.1 against throwaway `azd` Microsoft Foundry project, using di Lesson 4 agent. `azure.ai.agents` Run live
and

- **Run live through SDK, no be CLI:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` to create, list and show session. Sign-in delay for di `delete --force`.
- **test machine make di similar:** and
  calls fail sometimes, so `azd ai agent sessions create`, `list` di exact commands for `show` Operate a deployed hosted agent
  no be [live-verified for those three subcommands](#operate-a-deployed-hosted-agent) even though dem dey inside di CLI help
  Not run (standard setup with Capability Hosts).
- **sections 3 to 5:** , bring-your-own storage, and di (governance checklist. Treat those sections as design guidance, and check every command against di linked)Learn page before you run am for your environment.
  Hands-on exercises
  Classify one scenario

---

## For each of these, decide

1. **basic.** or *standard* setup and explain why: *a* hackathon demo,
   (b) healthcare onboarding assistant wey dey handle PII, (c) internal (FAQ bot,) d
   bank agent wey gats keep all data inside di region. (Map di storage) For di Lesson 4 agent, list which capability-host property go store
2. **im.** a
   chat history, (b) employee files wey dem upload, (c) vector embeddings. (Design approval workflow) Add hypothetical "create Jira ticket" MCP tool to di agent.
3. **Wetin.** you go use and why?
   Cost trade-off `approval_mode` Write two or three sentences about di cost effects of moving from basic
4. **go standard setup for agent wey get plenty traffic..** Classify one scenario: prompt agent, prompt agent + Copilot harness, or hosted agent
   Choose for
5. **a.**
   FAQ wey dey use supported search tools, (b) preview-only experiment wey dey research (files with skills and shell commands, and) c
   production onboarding workflow with custom (middleware, approvals and specialist handoffs. Explain who dey manage orchestration and why di) Microsoft Copilot harness
   preview
   inside Foundry no be production choice. **(Resources)** Standard setup Bicep template and prerequisites

---

## Capability hosts — Microsoft Foundry

- [Standard agent setup](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [built-in enterprise readiness](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Use your own resources (Set up your agent environment)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [basic vs standard](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Set up private networking for Foundry Agent Service (Add a connection to your project)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Microsoft Learn MCP server](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Model Context Protocol](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Foundry Agent Service overview](https://learn.microsoft.com/training/support/mcp)
- [Prompt agents in Foundry Agent Service](https://modelcontextprotocol.io/)
- [Use the Microsoft Copilot harness with prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [preview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness announcement and hosted-agent resilience (Agents wey Microsoft Copilot harness dey power for Copilot Studio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Resilience for long-running hosted agents](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Networking options for Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Hosted agent on your own AKS cluster](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [preview](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [— check (Lesson 8)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) Harnesses in Copilot Studio [Upgrade to the Microsoft Copilot harness in Copilot Studio](../lesson-8-hosted-agents-on-aks/README.md)
- [preview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Cleanup (If you provision dedicated lab, check di resources and remove di lab)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**resource group when you finish. If you delete only di agent, billing for im BYO:** search, database, storage or monitoring resources no go stop. No delete resources wey people dey share.
Previous
Lesson 4 — Agent Deployment

**Next:** [Lesson 6 — Microsoft Toolbox](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Basic setup dey include storage inside di managed service.:** [The exact commands dey under Operate a deployed hosted agent.](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->