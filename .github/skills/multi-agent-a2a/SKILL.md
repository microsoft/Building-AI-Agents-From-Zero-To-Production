---
name: multi-agent-a2a
description: >-
  Help a learner compose agents as networked services using the open Agent-to-Agent (A2A) protocol —
  expose an agent as an A2A server and consume a remote agent as a peer. Use for Lesson 7 tasks:
  multi-agent orchestration and A2A client/server wiring.
---

# Multi-agent & A2A

Guidance for composing agents over the **Agent-to-Agent (A2A)** protocol (Lesson 7).

## Guardrails (always apply)
- Terminology: **A2A (Agent-to-Agent)** — an open protocol for agents to call each other as peers.
- The Python **adapter** `agent-framework-a2a` is prerelease. Use the pinned 1.x
  `a2a-sdk[http-server]` and Uvicorn. Don't use the 0.3 `A2AStarletteApplication` pattern.
- The [Foundry managed A2A tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
  is a separate integration: `a2a` (protocol 1.0) is GA; `a2a_preview` (0.3) remains preview.
- Set `A2A_HOST`, `A2A_PORT`, `A2A_SERVER_URL` for local HTTP. The server uses
  `FOUNDRY_PROJECT_ENDPOINT`, `az login`, and `FOUNDRY_CODING_MODEL` (default `gpt-5-codex`).
  Keep the unauthenticated sample on loopback.

## Concepts a learner should grasp
1. **Agents as services:** instead of one process holding every agent, each agent can be exposed
   over A2A and called remotely — enabling reuse, independent scaling and cross-team composition.
2. **Server vs client:** the server publishes an agent (with an agent card) over A2A; the client
   discovers and calls it as a peer using `A2AAgent`.
3. **Orchestration:** a coordinating agent can delegate sub-tasks to specialised remote agents.

## Worked example in this repo
- `lesson-7-multi-agent-a2a/a2a_server.py` — publishes a card with a JSON-RPC 1.0 interface
  and serves the agent with `A2AExecutor(agent, stream=True)` (default port 9000).
- `lesson-7-multi-agent-a2a/a2a_client.py` — consumes the remote agent as a peer and prints its
  response. It doesn't need Azure credentials for the local demo.

## How to help
- Start the server, then run the client; confirm `A2A_SERVER_URL` matches the server's host/port.
- Adapt the server's underlying agent (instructions/tools) rather than rewriting the A2A plumbing.
- Keep the preview caveat visible when advising on production use.

## Validate
- Offline: `python -m unittest discover -s tests -p test_toolbox_a2a.py`. The A2A test exercises
  card discovery, JSON-RPC, and the returned text artifact with a local deterministic agent.
- With an authorized Foundry project: start the sample server, then run the client in another
  terminal to verify Azure authentication and model output separately.

## References
- `lesson-7-multi-agent-a2a/README.md`
