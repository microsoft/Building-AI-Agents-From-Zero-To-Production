# Lesson 7: Orchestration for Multi-Agent & Agent-to-Agent (A2A)

From [Lesson 6](../lesson-6-toolbox/README.md) you fit build tools wey get rules and hosted agents.
But real systems hardly dey use **one** agent. As you dey scale, you go combine **plenty** agents — some wey na you
own, some wey other teams own, and some wey dey run for other organizations. This lesson na about
how agents dey work **together**.

You don already see one kind multi-agent design for
[Lesson 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): the **handoff**
pattern, wey triage agent dey route work go specialists **inside one process**. This lesson go take am
one level higher — go **Agent-to-Agent (A2A)**, the open protocol for agents wey dey run as independent
**network services** and dey call each other across process, team, and organization boundaries.

## Wetín You Go Learn

By the time you finish this lesson, you go fit:

- Explain the difference between **orchestration inside one process** (handoff/workflows) and
  **Agent-to-Agent (A2A)** communication, and choose the correct one.
- Describe the A2A building blocks: **Agent Card**, **skills**, **tasks**, and **discovery**.
- **Make** Microsoft Agent Framework agent available as A2A service with `A2AExecutor`.
- **Use** remote agent as network peer with `A2AAgent`.
- Apply enterprise concerns to A2A: **security, identity, governance, observability, and cost**.

---

## Wetin You Need Before You Start

1. Don finish [Lesson 2](../lesson-2-agent-development/README.md) (agent development & orchestration).
2. For the **server**, a **Microsoft Foundry** project wey get a `gpt-5-codex` deployment, and
   **Azure CLI** wey don authenticate with `az login`. Local client no need Azure credentials.
3. **Python 3.12+** wey get the course dependencies installed (`python -m pip install -r requirements.txt`
   from the repository root). The `agent-framework-a2a` **adapter** still dey prerelease; the sample dey use
   the 1.x A2A Python SDK with im `http-server` extra and Uvicorn to serve HTTP.
4. Set `FOUNDRY_PROJECT_ENDPOINT` for the root `.env`. If your coding deployment get custom
   name, set `FOUNDRY_CODING_MODEL` to that name; the default na `gpt-5-codex`.

---

## 1. Two ways wey agents fit work together

No be one single "multi-agent" pattern dey. Choose the one wey match your **boundary**:

| Pattern | Where agents dey run | How dem dey connect | Use am when |
|---------|------------------|------------------|----------|
| **Handoff / Workflow** (Lesson 2) | One process, one codebase | In-memory graph (`HandoffBuilder`, `WorkflowBuilder`) | Na you own all the agents and deploy dem together. |
| **Agent-to-Agent (A2A)** (this lesson) | Separate services, separate lifecycles | Open **A2A protocol** over HTTP, wey dem discover through **Agent Cards** | Agents belong to different teams/organizations, dey scale by themselves, or dem use different frameworks. |

Handoff na about **routing inside one application**. A2A na about **combining agents as
independent services** — na the agent version of moving from function calls go microservices.

The custom multi-agent orchestration and networked A2A peers wey you build here fit enter the
**hosted-agent** path for Foundry; Microsoft 365 Copilot **custom engine agents** too dey support
agent-to-agent scenarios.
The Microsoft Copilot harness **(preview)** for Foundry fit hand work to built-in subagents, but
that no be the same boundary as independently deployed, networked A2A peers.
Foundry's [managed A2A tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
na another way to **call** remote agents: `a2a` for protocol 1.0 dey generally available;
`a2a_preview` for protocol 0.3 still dey preview. Here, na you run the **server and client yourself**;
and the sample no deploy either one.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Dem fit work together.** An orchestrator wey you build with `HandoffBuilder` fit get **remote A2A agents**
> as participants — in-process routing go services wey fit dey run anywhere.

---

## 2. The A2A building blocks

A2A na **open protocol** (wey no belong only to Microsoft), so Microsoft
Agent Framework, LangGraph, custom code, or another company stack fit use an A2A agent. Four concepts matter:

- **Agent Card** — small JSON document, wey dem publish for
  `/.well-known/agent-card.json`, wey show the agent **name, description, URL, version,
  skills, and capabilities**. Na so client **dey discover** wetin remote agent fit do.
- **Skills** — the things wey agent declare say e fit do (`id`, `name`, `description`, `tags`,
  `examples`). Clients (and models) dey use dem decide whether to call am.
- **Tasks** — service fit return message straight or track request as **task** (submitted →
  working → completed/failed). This server dey track tasks for memory and publish the agent
  streamed text as an **artifact**: the output wey client dey read from completed task.
- **Discovery** — client wey get only URL go fetch the Agent Card and know how to call the agent.

---

## 3. Make agent available as A2A service — `a2a_server.py`

The **Build/serve** side dey wrap the coding assistant with `A2AExecutor`. For
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` e do two things. First, im Agent Card
dey declare `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: client
go learn both where to send message and how to encode am. Second, server dey set up two routes:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Notice say the agent code **no change** — `A2AExecutor` dey adapt your existing agent to the protocol.
The sample `FoundryTextExecutor` dey preserve one detail of the Responses stream: the final
text snapshot **dey replace** the streamed fragments, instead of adding the answer again.
The Agent Card na wetin make am **easy to discover** for any A2A client.

---

## 4. Use a remote agent — `a2a_client.py`

The **Consume** side dey connect to remote agent **with URL**, dey fetch im Agent Card, and call am
exactly like local agent. See [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Here `url` na the trusted server base URL. If you pass only `url` to `A2AAgent` e go create
one basic card instead of fetching the published one.

Na the whole point of A2A be that: from caller side, remote agent dey behave like any other
`agent_framework` agent, so you fit add am to workflow or hand work give am — even though e dey run
for another process, another machine, and another team own am.

### Run am from start to finish

Run these commands from the **repository root**, and use the course environment for both terminals.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

You go see the coding assistant response arrive through A2A protocol. Open
`http://localhost:9000/.well-known/agent-card.json` for browser to see the published Agent Card.
If port 9000 dey busy, change both `A2A_PORT` and `A2A_SERVER_URL` for `.env`. Keep `A2A_HOST`
on loopback: the demo no get **authentication**. Stop the server with Ctrl+C.

**Without Azure:** run `python -m unittest discover -s tests -p test_toolbox_a2a.py`. The A2A
test dey start server on available loopback port, discover the Agent Card, and send real
JSON-RPC request through `A2AAgent`. Deterministic agent dey replace only the agent wey use model.

---

## 5. Enterprise concerns

When agents turn to network services, dem bring the same concerns as any distributed system —
plus some concerns wey belong specially to AI:

- **Identity & authentication.** The Agent Card `security_schemes` and `security_requirements`
  **describe**, but dem no enforce authentication. Before you deploy am, enforce authentication and
  authorize each caller task and context IDs. Clients fit attach credentials with an
  `auth_interceptor`; use HTTPS and trusted agent URLs for network peers.
- **Governance.** Join A2A with [Lesson 6's Toolbox](../lesson-6-toolbox/README.md): you fit publish remote
  agent as an **A2A tool** inside governed toolbox so RBAC, credential injection,
  and guardrail policies apply from one central place.
- **Observability.** Request now dey cross process boundaries, so carry tracing through the whole call.
  Enable [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) for **both** the
  orchestrator and every remote agent so you get one trace from start to finish.
- **Versioning.** The Agent Card get `version`. Treat am like API: additions dey safe;
  if skill contract change in a way wey break things, e need new version and migration period for users.
- **Reliability.** Remote agents fit fail by themselves. Set timeouts (`A2AAgent(timeout=...)`) and
  handle partial failure. `InMemoryTaskStore` E dey lose tasks when e restart; production replicas need
  shared, durable store with ownership checks.
- **Cost.** Remote agent fit make zero, one, or plenty model calls. Fan-out fit multiply token
  spending; better route work to **one** agent wey fit the need instead of sending am to plenty agents.

If agent suppose run later based on schedule or event, instead of calling peer straight away, see
[Lesson 10: routines](../lesson-10-routines/README.md) (preview).

---

## Practical exercises

1. **Add second service.** Copy `a2a_server.py` to make the **employee-search** agent available on port
   9001 with its own Agent Card and skills. Run both services, then make client call each one.
2. **Coordinate remote peers.** Build small `HandoffBuilder` (or plain router) wey participants
   include two `A2AAgent`s pointing to your two services. Route query go the correct one.
3. **Secure am.** Add an `auth_interceptor` to the client and require bearer token for the server.
   Wetin go fail if token no dey? Where you go keep token for production?
4. **Handoff vs A2A.** Write two short paragraphs: when you go keep Lesson 2 in-process
   handoff, and when A2A extra complexity make sense? Give one clear example for each.

---

## Resources

- [Self-host A2A agents — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Workflow capabilities and multi-agent orchestration — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A protocol specification](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Connect to an A2A endpoint from Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service overview](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Use the Microsoft Copilot harness with prompt agents (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness announcement and hosted-agent resilience](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agents powered by the Microsoft Copilot harness in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Compare declarative and custom engine agents for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integration with Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Connect to remote A2A agents with Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Previous:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->