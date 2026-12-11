# Lesson 7: Multi-Agent Orchestration & Agent-to-Agent (A2A)

By [Lesson 6](../lesson-6-toolbox/README.md) you can build governed tools and hosted agents.
But real systems rarely use **one** agent. As you scale, you compose **many** agents — some you
own, some owned by other teams, some running in other organisations entirely. This lesson is about
how agents work **together**.

You already met one form of multi-agent design in
[Lesson 2's `agent-orchestration.py`](../lesson-2-agent-development/README.md): the **handoff**
pattern, where a triage agent routes to specialists **inside a single process**. This lesson goes
one level up — to **Agent-to-Agent (A2A)**, the open protocol for agents that run as independent
**networked services** and call each other across process, team, and organisational boundaries.

## Learning Objectives

By the end of this lesson you will be able to:

- Explain the difference between **in-process orchestration** (handoff/workflows) and
  **Agent-to-Agent (A2A)** communication, and choose the right one.
- Describe the A2A building blocks: **Agent Card**, **skills**, **tasks**, and **discovery**.
- **Expose** a Microsoft Agent Framework agent as an A2A service with `A2AExecutor`.
- **Consume** a remote agent as a networked peer with `A2AAgent`.
- Apply enterprise concerns to A2A: **security, identity, governance, observability, and cost**.

---

## Prerequisites

1. Completed [Lesson 2](../lesson-2-agent-development/README.md) (agent development & orchestration).
2. For the **server**, a **Microsoft Foundry** project with a `gpt-5-codex` deployment, and
   **Azure CLI** authenticated with `az login`. The local client doesn't need Azure credentials.
3. **Python 3.12+** with the course dependencies installed (`python -m pip install -r requirements.txt`
   from the repository root). The `agent-framework-a2a` **adapter** is prerelease; the sample uses
   the 1.x A2A Python SDK with its `http-server` extra and Uvicorn to serve HTTP.
4. Set `FOUNDRY_PROJECT_ENDPOINT` in the root `.env`. If your coding deployment has a custom
   name, set `FOUNDRY_CODING_MODEL` to that name; the default is `gpt-5-codex`.

---

## 1. Two ways agents work together

There is no single "multi-agent" pattern. Pick the one that matches your **boundary**:

| Pattern | Where agents run | How they connect | Use when |
|---------|------------------|------------------|----------|
| **Handoff / Workflow** (Lesson 2) | One process, one codebase | In-memory graph (`HandoffBuilder`, `WorkflowBuilder`) | You own all the agents and deploy them together. |
| **Agent-to-Agent (A2A)** (this lesson) | Separate services, separate lifecycles | Open **A2A protocol** over HTTP, discovered via **Agent Cards** | Agents are owned by different teams/orgs, scale independently, or are written in different frameworks. |

Handoff is about **routing inside an application**. A2A is about **composing agents as
independent services** — the agent equivalent of moving from function calls to microservices.

The custom multi-agent orchestration and networked A2A peers you build here fit the
**hosted-agent** path in Foundry; Microsoft 365 Copilot **custom engine agents** also support
agent-to-agent scenarios.
The Microsoft Copilot harness **(preview)** in Foundry can delegate to built-in subagents, but
that isn't the same boundary as independently deployed, networked A2A peers.
Foundry's [managed A2A tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
is a separate way to **call** remote agents: `a2a` for protocol 1.0 is generally available;
`a2a_preview` for protocol 0.3 remains preview. Here you run the **server and client yourself**;
neither is deployed by the sample.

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

> **They compose.** An orchestrator you build with `HandoffBuilder` can have **remote A2A agents**
> as participants — in-process routing to services that themselves run anywhere.

---

## 2. The A2A building blocks

A2A is an **open protocol** (not Microsoft-specific), so an A2A agent can be consumed by Microsoft
Agent Framework, LangGraph, custom code, or another company's stack. Four concepts matter:

- **Agent Card** — a small JSON document, published at
  `/.well-known/agent-card.json`, that advertises the agent's **name, description, URL, version,
  skills, and capabilities**. This is how a client **discovers** what a remote agent can do.
- **Skills** — the declared things the agent can do (`id`, `name`, `description`, `tags`,
  `examples`). Clients (and models) use these to decide whether to call it.
- **Tasks** — a service can return a message directly or track a request as a **task** (submitted →
  working → completed/failed). This server tracks tasks in memory and publishes the agent's
  streamed text as an **artifact**: the output the client reads from the completed task.
- **Discovery** — a client given only a URL fetches the Agent Card and knows how to call the agent.

---

## 3. Expose an agent as an A2A service — `a2a_server.py`

The **Build/serve** side wraps the coding assistant with `A2AExecutor`. In
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` does two things. First, its Agent Card
declares `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: the client
learns both where to send a message and how to encode it. Second, the server mounts two routes:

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

Notice the agent code is **unchanged** — `A2AExecutor` adapts your existing agent to the protocol.
The sample's `FoundryTextExecutor` preserves one detail of the Responses stream: the final
text snapshot **replaces** the streamed fragments rather than appending the answer a second time.
The Agent Card is what makes it **discoverable** to any A2A client.

---

## 4. Consume a remote agent — `a2a_client.py`

The **Consume** side connects to a remote agent **by URL**, fetches its Agent Card, and calls it
exactly like a local agent. See [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Here `url` is the trusted server's base URL. Passing only `url` to `A2AAgent` would construct
a minimal card rather than fetch the published one.

That's the whole point of A2A: from the caller's side a remote agent behaves like any other
`agent_framework` agent, so you can drop it into a workflow or hand off to it — even though it runs
in a different process, on a different machine, owned by a different team.

### Run it end to end

Run these commands from the **repository root**, using the course environment in both terminals.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

You'll see the coding assistant's response arrive over the A2A protocol. Open
`http://localhost:9000/.well-known/agent-card.json` in a browser to see the published Agent Card.
If port 9000 is busy, change both `A2A_PORT` and `A2A_SERVER_URL` in `.env`. Keep `A2A_HOST`
on loopback: the demo has **no authentication**. Stop the server with Ctrl+C.

**Without Azure:** run `python -m unittest discover -s tests -p test_toolbox_a2a.py`. The A2A
test starts a server on an available loopback port, discovers the Agent Card, and sends a real
JSON-RPC request through `A2AAgent`. A deterministic agent replaces only the model-backed agent.

---

## 5. Enterprise concerns

Turning agents into networked services introduces the same concerns as any distributed system —
plus a few AI-specific ones:

- **Identity & authentication.** The Agent Card's `security_schemes` and `security_requirements`
  **describe**, but do not enforce, authentication. Before deploying, enforce authentication and
  authorize each caller's task and context IDs. Clients can attach credentials with an
  `auth_interceptor`; use HTTPS and trusted agent URLs for networked peers.
- **Governance.** Combine A2A with [Lesson 6's Toolbox](../lesson-6-toolbox/README.md): a remote
  agent can be published as an **A2A tool** inside a governed toolbox so RBAC, credential injection,
  and guardrail policies apply centrally.
- **Observability.** A request now crosses process boundaries, so propagate tracing across the call.
  Enable [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) on **both** the
  orchestrator and each remote agent so you get one end-to-end trace.
- **Versioning.** The Agent Card has a `version`. Treat it like an API: additive changes are safe;
  breaking a skill's contract needs a new version and a migration window for consumers.
- **Reliability.** Remote agents fail independently. Set timeouts (`A2AAgent(timeout=...)`) and
  handle partial failure. `InMemoryTaskStore` loses tasks on restart; production replicas need
  a shared, durable store with ownership checks.
- **Cost.** A remote agent can make zero, one, or several model calls. Fan-out can multiply token
  spend; prefer routing to **one** suitable agent over broadcasting to many.

For an agent that should run later on a schedule or event rather than call a peer immediately, see
[Lesson 10: routines](../lesson-10-routines/README.md) (preview).

---

## Hands-on exercises

1. **Add a second service.** Copy `a2a_server.py` to expose the **employee-search** agent on port
   9001 with its own Agent Card and skills. Run both, and have a client call each.
2. **Orchestrate remote peers.** Build a small `HandoffBuilder` (or plain router) whose participants
   include two `A2AAgent`s pointing at your two services. Route a query to the right one.
3. **Secure it.** Add an `auth_interceptor` to the client and require a bearer token on the server.
   What breaks if the token is missing? Where would you store the token in production?
4. **Handoff vs A2A.** Write two short paragraphs: when would you keep the Lesson 2 in-process
   handoff, and when is the extra complexity of A2A justified? Give a concrete example of each.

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
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->