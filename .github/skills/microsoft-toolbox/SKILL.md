---
name: microsoft-toolbox
description: >-
  Help a learner use Microsoft Toolbox to define tools once and govern them centrally, then consume
  a toolbox from an agent through a single MCP endpoint. Use for Lesson 6 tasks: tool discovery,
  registration, governance, and versioning.
---

# Microsoft Toolbox

Guidance for centralised tool governance (Lesson 6).

## Guardrails (always apply)
- Terminology: **Microsoft Toolbox** (define/govern tools centrally), consumed by agents over an
  **MCP** endpoint. The Toolbox service is generally available; don't infer the release status
  of individual tools or SDK adapters from the service's status.
- **Build:** the pinned `azure-ai-projects` supports `project.toolboxes.create_version` with
  `MCPToolboxTool` and other toolbox-specific models. Check individual feature and region support.
- **Consume:** use `agent_framework.foundry.FoundryToolbox` (from the pinned prerelease
  `agent-framework-foundry-hosting` package). Set `TOOLBOX_ENDPOINT` to your own toolbox's
  trusted HTTPS consumer endpoint in `.env`; the local sample uses `az login`.

## Concepts a learner should grasp
1. **Why a toolbox:** define a tool once, govern it centrally (access, versioning, approvals), and
   let many agents consume it — instead of each agent re-implementing tools.
2. **Consume via one MCP endpoint:** an agent points at the toolbox's MCP endpoint and gets its
   governed tools, rather than wiring each tool individually.
3. **Governance & versioning:** validate each new version against its version-specific endpoint
   before promoting it. The unversioned endpoint follows the default version.
4. **Approval:** the MCP endpoint reports, but does not enforce, `require_approval`. Let the
   adapter read tool metadata; don't disable approval globally. The runtime must collect a
   decision before a tool call that requires approval.

## Worked example in this repo
- `lesson-6-toolbox/toolbox_agent.py` is the **consume** sample: it reaches a toolbox through a
  single MCP endpoint and uses its tools. Use it as the reference.

## How to help
- Start from `toolbox_agent.py`; adapt the toolbox endpoint.
- For create/manage, use the SDK example in Lesson 6 or the tooling in the
  [Foundry guide](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox).
- Distinguish permission to access the toolbox from the connection used to reach each tool.

## Validate
- Offline: `python -m unittest discover -s tests -p test_toolbox_a2a.py` (from the repo root)
  checks authenticated discovery and approval metadata with a synthetic credential and loopback server.
- Live: run `toolbox_agent.py` against the configured toolbox; review and approve a read-only tool
  call in DevUI. Offline checks do not verify Azure RBAC or downstream permissions.

## References
- `lesson-6-toolbox/README.md`
