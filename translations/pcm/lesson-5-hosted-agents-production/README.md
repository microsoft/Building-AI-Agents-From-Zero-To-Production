# Lesson 5: Hosted Agents wey dem dey use for production — Storage, Memory & Governance

For [Lesson 4](../lesson-4-agentdeployment/README.md) you don deploy the Developer Onboarding
Agent as one **Microsoft Foundry Hosted Agent** and put ChatKit frontend for am. That
lesson answer *"how I go take release agent?"*. This lesson dey answer di questions wey come next
for enterprise: **Where dem dey store my agent data? Who dey control am? How I go meet compliance,
networking, and governance requirements?**

The one most important idea for this lesson na di difference between **Hosted Agent** and
**Capability Host** — two ideas wey people fit mix up easily, but wey dey solve completely different
problems.

## Wetin You Go Learn

By the time you finish this lesson, you go fit:

- Explain wetin **Hosted Agent** dey give you (execution wey Microsoft dey manage) and wetin e **no**.
- Choose who go own orchestration: prompt agent, the Microsoft Copilot harness **(preview)** for
  Foundry, or your hosted-agent code.
- Explain wetin **Capability Host** be and exactly when you need am.
- Choose between **basic agent setup** (storage wey Microsoft dey manage) and **standard agent setup**
  (Azure resources wey you bring yourself).
- Understand how **conversation history, file uploads, and vector stores** dey stay saved, and how
  to redirect dem go your own Azure Cosmos DB, Azure Storage, and Azure AI Search.
- Use governance controls: where data dey stay, private networking, and **Hosted MCP tool approval**.

---

## Wetin You Need Before

1. Don finish [Lesson 4](../lesson-4-agentdeployment/README.md) — you don deploy hosted agent.
2. One **Microsoft Foundry** project, and Azure account wey get permission to create resources
   (Cosmos DB, Storage, Azure AI Search) and assign roles for the subscription/resource group.
3. **Azure CLI** wey you don authenticate: `az login` (and `az account set --subscription <id>` if you get
   more than one subscription).
4. If you follow the optional provisioning procedure, **Azure CLI with Bicep** and quota for
   the model, SKU and region wey you choose. You no need install any Python package for this lesson.

> This lesson na mostly about concepts and control plane. You fit read am from beginning to end without
> provision anything, then use the hands-on exercises when you ready to configure
> standard setup.

---

## 1. Hosted Agents: wetin Foundry dey manage for you

One **Hosted Agent** na agent wey e *execution environment* Microsoft dey manage completely
Foundry Agent Service. When you deploy hosted agent (as you do for Lesson 4), Foundry dey provide:

- **Compute** — runtime wey dey run your agent code and tools.
- **Compute sizing** — Foundry dey manage sandbox allocation; the `azure.yaml` requests
  for Lesson 4 na CPU and memory for each sandbox.
- **Identity** — managed identity for the agent, so e fit authenticate to Azure without secrets.
- **Observability** — tracing and telemetry (check observability section for Lesson 3).
- **Session management** — platform dey manage hosted sessions. Callers still need identify
  the conversation, join responses together or send the history wey next turn need.

> **Main point:** You **no** need configure Capability Host just to *run* Hosted
> Agent. Hosted agent dey work straight away for infrastructure wey Microsoft dey manage.

> **Hosting option (preview).** By default, Foundry dey manage the compute too. If your
> organisation must run agent workloads inside e own Kubernetes boundary, Foundry fit host
> the same container agent for one **AKS cluster wey you own**. That one go make you handle cluster operations
> and e get some feature differences. See [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md).

### Operate hosted agent wey you don deploy

From the **deployment directory wey you initialize** for Lesson 4, check the version and the callable
endpoint. `show` dey show whether the version dey active; `endpoint show` dey show how clients fit
reach am. No be any of these commands dey send model request.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Use the `agent_session_id` wey e return from `create` for `SESSION_ID` below (Bash). This session na
sandbox wey VM isolate, **no be** transcript. Normally, the first time you run am, e go create one for you;
create one by yourself when you need put file inside before the first request.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` dey release compute wey dey run and keep ordinary session files; `delete` forever
dey remove the session and e files. None of dem replace deleting Responses conversation.
Foundry dey scale **for each session**, no be for each replica: dem dey bill the CPU and RAM allocation from Lesson 4
for each sandbox wey dey active, even when e idle until e suspend. Check [regional availability for hosted-agent
and pricing](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
before you choose deployment region. You no need any preview switch for this exercise.
To make agent run by itself for one timer or event, see [Lesson 10: routines](../lesson-10-routines/README.md) (preview).
To set up pull-request evaluation gates, smoke tests, staged deployment and promotion, see
[Lesson 13: CI/CD for Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent or Copilot harness?

For [Lesson 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), you choose agent type
before you choose deployment details. One **Hosted Agent** na about *where your agent dey run*, but
the type and runtime wey you choose dey also decide **who go own the orchestration**. Foundry hosting
no mean say Foundry dey decide how your code go flow.

| Choice for Foundry | Who dey own orchestration? | Wetin you go maintain | Choose am when |
|---|---|---|---|
| **Prompt agent** | Foundry dey coordinate the model and supported tools wey you configure | One versioned definition: model, instructions and tools | Configuration fit handle the task |
| **Prompt agent with Microsoft Copilot harness (preview)** | Microsoft dey run the managed loop, tools, skills, sandbox workspace and built-in subagent delegation | The prompt-agent definition and tools and skills wey dem review | You need work with tools, skills, files or commands over many steps without managing the runtime |
| **Hosted agent** | You own the framework and application control flow; Foundry dey manage hosting | Code, container, dependencies, middleware and recovery behavior | You need custom state, branching, human approvals, handoffs or orchestration for many agents |

The harness na **runtime choice for prompt agent**, e no be another agent type. Prompt agents
with or without the harness, dem dey call through Responses API. Choose hosted agent if
you need change the framework, dependencies or process model instead of configuring
managed loop. Long-running resilience for hosted agents become generally available on
**28 October 2026**; your application still need checkpoints and protection against duplicate actions.
E no go turn on just because you keep conversation.

> **Main point:** The Microsoft Copilot harness for Foundry dey **(preview)**. Choose am only when you
> create agent; you no fit switch existing agent. E no support bring-your-own-model, and Microsoft no
> recommend this preview runtime for production workloads.

Keep the data decision separate. **Capability Hosts** still decide where supported Agent Service
data dey stay, whichever agent type you choose; dem no choose orchestration engine.
The harness conversation workspace no replace permanent output storage, and
Capability Host no be switch wey go redirect every sandbox file or external tool data.
Check the storage and approval boundary for each service wey you connect.

Copilot Studio get Microsoft Copilot harness too, alongside e standard harness.
E natural-language authoring **(preview)**, skills, hooks, native Code Interpreter and memory
**(preview)** get their own support and usage-based Copilot Credits billing.
Studio upgrade **(preview)** dey create new harness agent from standard agent instead of
switching the existing agent in place.
No use Foundry preview limits or billing assumptions for another platform.

---

## 3. Hosted Agents and Capability Hosts

**Hosted Agents and Capability Hosts dey solve different problems.**

**Hosted Agents** dey provide execution environment wey Microsoft dey manage, including compute, scaling,
identity, observability and session management. You **no** need Capability Hosts just to run
Hosted Agent.

**Capability Hosts** na only when you want Agent Service to use **resources wey
customer own** instead of storage wey Microsoft dey manage. If the default
storage wey Microsoft dey manage, vector search and conversation persistence suit you, **you no need configure
Capability Host.**

If your organisation require **data sovereignty, compliance controls or storage inside your own
Azure Cosmos DB, Azure Storage Account and Azure AI Search resources**, then
you go configure Capability Hosts to connect Agent Service to those resources.
Choose networking separately: private networking dey work with basic or standard setup,
as long as you meet the [networking requirements](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

To talk am for one sentence:

> One **Hosted Agent** na about *where your agent dey run*. One **Capability Host** na about *where your
> agent data dey stay*.

| Wetin you concern about | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Compute / scaling / identity | ✅ Dem provide am | — |
| Observability / tracing | ✅ Dem provide am | — |
| Conversation and thread session management | ✅ Dem provide am | Redirects *where dem dey store am* |
| Where conversation history dey stay | Microsoft dey manage by default | Your Azure Cosmos DB |
| Where uploaded files dey stay | Microsoft dey manage by default | Your Azure Storage Account |
| Where vector embeddings dey stay | Microsoft dey manage by default | Your Azure AI Search |
| You need am to run agent? | Only if you choose hosted-agent type | ❌ No — na optional |
| You need am for data sovereignty / Bring your own storage? | ❌ E no enough by itself | ✅ Yes |

---

## 4. Basic or Standard agent setup

Foundry dey describe the two data configurations as **basic** and **standard** agent setup.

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

### When to stay with basic setup (without Capability Host)

- For development, prototyping, and testing.
- For internal tools when storage wey Microsoft dey manage follow your data-handling policy.
- You want make agent work quick, with small infrastructure as possible.

### When you need standard setup (Capability Hosts)

- **Data sovereignty** — supported Agent Service data must remain inside your Azure subscription/region.
- **Security control** — you must use your own storage accounts, databases, and search services.
- **Compliance** — you get regulatory or organisational rules about where data dey stay.

Private networking by itself no mean say you need standard setup. Both basic and standard setup support
BYO virtual networks; standard setup also dey put supported agent data inside your resources.

> **Microsoft recommendation:** use *separate* Foundry accounts/projects for standard and
> basic setup. Existing agent definitions, files, conversations and vector stores **no dey
> migrate** when you change storage. No experiment with your working Lesson 4 project.

---

## 5. How Capability Hosts dey work

One **Capability Host** na sub-resource wey you configure for **two levels**: the Foundry **account**
and the Foundry **project**. E dey tell Agent Service where to store and process agent data:
conversation history, file uploads, and vector stores.

Two rules matter pass:

1. **Account before project.** You no fit create project capability host unless one
   account-level capability host dey already.
2. **Configuration no dey carry over.** The **project** capability host na wetin Agent Service
   really dey read to decide which storage/conversation/vector resources to use. Account-level
   connections *no dey* automatically enter project — the project capability host must
   refer to dem clearly.

### Connections wey standard setup need

Capability hosts dey refer to **connections** (wey you create for your Foundry account/or project) wey point to
your Azure resources:

| Capability host property | Wetin e store | Your Azure resource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agent definitions and conversation history | Azure Cosmos DB |
| `storageConnections` | File uploads / blob storage | Azure Storage Account |
| `vectorStoreConnections` | Vector embeddings for retrieval/search | Azure AI Search |
| `aiServicesConnections` *(optional)* | Your own model deployments | Azure OpenAI |

Each connection must get `authType`, `category`, `target` (the service **endpoint URL**, no be the
resource ID), and `metadata.ResourceId` (the full Azure resource ID) filled in, otherwise Agent Service
no fit find the resource when e run.

### How to configure the capability hosts (control plane)

For new test environment, use the Bicep template wey Microsoft [make for standard setup](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
E dey provision or connect storage services, configure connections and role assignments,
and create capability hosts in the correct order. Read the template parameters **before**
you deploy: choose the supported `gpt-5.1` model version and capacity for your region instead of
accepting default model, and check optional telemetry resources. This fit cost money
even if nobody call the agent. Use the [private-network setup](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
instead of the public-network template when you need am.

De following **Azure Resource Manager** requests dey show only the two capability-host
resources; dem no **dey** create the backing services, permissions or connections. First
create the **account** capability host and wait make provisioning succeed:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Den create the **project** capability host wey dey reference your connections:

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

> **Things wey you suppose remember:**
> - **One capability host for each scope.** If you create another one for the same scope, e go return `409 Conflict`.
> - **No updates.** To change configuration, you must **delete am and create am again** the capability host.
> - **Deletion dey remove things.** If you delete capability host, e go remove agents' access to the files,
>   conversations, and vector stores wey e dey point to.

### Check say e dey work

After configuration, run test conversation and confirm say:

- Conversations dey show for **your Azure Cosmos DB**.
- Files wey you upload dey show for **your Azure Storage account**.
- Vector data dey show for **your Azure AI Search index**.

---

## 6. Memory & context management

"Session management" (na Hosted Agent feature) and "where threads dey stored" (na Capability Host
matter) join together to give your agent **memory**:

- A Foundry **conversation** get chat items wey follow order. Another option na make Responses API
  link calls through `previous_response_id`, like for the Lesson 4 smoke tests. This no be
  the same as storing any kind of process state or remembering all past chats.
- For **basic setup**, thread/conversation state dey for storage wey Microsoft manage.
- For **standard setup**, dem dey save that same state for **your Azure Cosmos DB** through
  `threadStorageConnections` — so you go get conversation history wey go last, easy to query, and under your control.

The Lesson 4 **ChatKit thread** na separate record for the backend SQLite database. E
dey replay the recent items for the next request. Capability Host no dey **move** that
database, traces, MCP traffic or data from external tools go inside Cosmos DB. Plan for those copies
separately when you dey design retention, access and deletion policies.

**Long-term memory (preview).** Conversation fit remember one chat. To remember facts about user
across different conversations, use Foundry memory store, wey Lesson 14 cover
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Governance & security checklist

Use this checklist when you dey move hosted agent from prototype go production:

- [ ] **Write down the agent type and runtime wey you choose;** no use preview runtimes like
      Microsoft Copilot harness **(preview)** for Foundry for production.
- [ ] **Choose basic or standard setup** use the questions for §4 — write down your decision.
- [ ] **Data sovereignty:** if na requirement, set up Capability Hosts so conversation history
      (Cosmos DB), files (Storage), and vectors (AI Search) go remain inside your subscription/region.
- [ ] **Private networking:** choose supported BYO virtual-network configuration for basic or
      standard setup, and check outbound dependencies instead of assuming say all tool traffic go stay
      inside your network.
- [ ] **RBAC:** give only the access wey dem need. To create capability hosts, person need **Contributor** for the
      Foundry account; to give access to your Azure resources, person need **User Access Administrator**
      or **Owner**.
- [ ] **Hosted MCP tool governance:** check every MCP server wey your agent fit call and set
      **approval mode** (see §8). No expose external tool wey nobody don review to production agent.
- [ ] **Observability:** confirm say tracing/telemetry dey on (Lesson 3) so you fit audit tool calls.
- [ ] **Cost:** BYO resources (Cosmos DB, AI Search, Storage) dem dey bill to *your* subscription —
      choose the right size and monitor dem. Basic setup include storage inside the managed service.

---

## 8. Hosted MCP tools & approval workflows

The Developer Onboarding Agent for Lesson 4 already dey use **Hosted MCP tool** — na the
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) — wey dem add with:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

The **Model Context Protocol (MCP)** na open standard wey let agent find and call
external tools through one standard interface. **Hosted MCP tools** let Foundry call MCP server on
behalf of the agent. Two governance controls matter for production:

- **`approval_mode`** — e control whether human/caller gats approve every tool invocation.
  - `never_require` E dey convenient for trusted, read-only server like Microsoft Learn.
  - For servers wey fit **write** or reach sensitive systems, require approval so dem go
    review am before e run. Na your **approval workflow**.
- **Server allow-listing** — connect only MCP servers wey you don review and trust. Treat MCP
  URL like any other production dependency.

> **Design exercise:** change the policy on paper to `always_require`. Where you go show
> the tool name and arguments, authenticate the person wey dey review, and send their approval or rejection
> back to the agent? Lesson 4 text-only ChatKit adapter no **dey** handle that round trip;
> changing only the flag no go create confirmation UI.

---

## Wetin we check

We check am on 10 December 2026 with `azd` 1.40.2 and `azure.ai.agents` 1.3.1 against temporary
Microsoft Foundry project, using the Lesson 4 agent.

- **Run am live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` and `delete --force`.
- **Run am live through the SDK, no be the CLI:** to create, list and show session. Sign-in delay for the
  test machine make the matching `azd ai agent sessions create`, `list` and `show` calls fail sometimes, so
  the exact commands for [Operate a deployed hosted agent](#operate-a-deployed-hosted-agent) no be
  live-verified for those three subcommands (dem dey the CLI help).
- **We no run am:** a standard setup with Capability Hosts (sections 3 to 5), bring-your-own storage, and the
  governance checklist. Treat those sections as design advice, and check each command against the Learn page we link
  before you run am for your environment.

---

## Hands-on exercises

1. **Classify one scenario.** For each of these, decide whether na *basic* or *standard* setup, and explain why:
   (a) hackathon demo, (b) healthcare onboarding assistant wey dey handle PII, (c) internal
   FAQ bot, (d) bank agent wey gats keep all data inside the region.
2. **Map the storage.** For the Lesson 4 agent, list which capability-host property go store
   im (a) chat history, (b) employee files wey person upload, (c) vector embeddings.
3. **Design approval workflow.** Add hypothetical "create Jira ticket" MCP tool to the agent.
   Wetin `approval_mode` you go use, and why?
4. **Cost trade-off.** Write two or three sentences about wetin e go cost to move from basic
   go standard setup for agent wey get plenty traffic.
5. **Classify one scenario: prompt agent, prompt agent + Copilot harness, or hosted agent.**
   Choose for (a) FAQ wey dey use supported search tools, (b) experiment wey only preview fit handle, wey dey research
   files with skills and shell commands, and (c) production onboarding workflow wey get custom
   middleware, approvals and specialist handoffs. Explain who dey control orchestration and why the
   Microsoft Copilot harness **(preview)** for Foundry no be production choice.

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

**Cleanup:** If you set up dedicated lab, check its resources and delete the lab
resource group when you finish. If you delete only the agent, billing for its BYO
search, database, storage or monitoring resources no go stop. No delete resources wey people dey share.

**Previous:** [Lesson 4 — Agent Deployment](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Next:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->