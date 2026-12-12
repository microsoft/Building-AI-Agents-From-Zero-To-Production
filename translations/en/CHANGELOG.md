# Changelog

All notable changes to **Building AI Agents from Zero to Production** are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This course is a living curriculum rather than a versioned software package, so entries are grouped
by the date a set of changes landed rather than by a semantic version number.

## 10 December 2026

- Added [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  for the **preview** bring-your-own-AKS option. It covers when to choose it, the shared operating
  model and identities, the preview limitations (including no source-code deployment, so a
  container image is required), networking and permissions, and a deploy, invoke and monitor
  walkthrough. It includes a container-based sample agent with an `azure.yaml` that uses
  `agentHosting`, and an offline `aks_preflight.py` tool that checks an AKS cluster against the
  documented requirements. A new `aks-hosted-agents` skill and offline tests are included. The
  sample agent and its container image were run against a live `gpt-5.1` deployment outside AKS.
  Cluster provisioning, deployment onto AKS and monitoring follow Microsoft Learn and the official
  sample and have not been run end to end, because they need a preview-enabled subscription and
  billable Kata nodes.
- Added a [saved prompt agent and Microsoft Copilot harness lab](./lesson-2-agent-development/saved-agents/README.md).
  Learners can compare a versioned prompt definition, a preview harness with a per-conversation
  file workspace, and the existing hosted Python runtime. The harness sample enables file read/write
  without enabling shell commands, web fetching or subagents.
- Updated the runnable samples to compatible, pinned SDK components. Corrected DevUI registration,
  vector-store indexing, evaluation inputs, hosted deployment, ChatKit conversation replay,
  authenticated Toolbox discovery and A2A request/response handling.
- Expanded [course CI](./README.md#validate-the-samples) from byte-compilation and changed-document
  links to runtime contract tests, frontend checks, container builds that start the Lesson 4 hosted
  and Lesson 8 AKS agents, azd definition checks, and all maintained Markdown.
  Pull requests and weekly runs need no Azure credentials. A separate manual smoke test can
  target an existing hosted, default prompt, or managed harness deployment. GitHub Actions
  workflows are linted with actionlint, including the Lesson 13 deployment and evaluation templates.
  The first GitHub-hosted run found two defects that local runs could not: lychee 0.24 repackaged
  its archive, so the link checker moved to `lychee-action` 2.9.0, and the container probes
  now retry any connection error, because Docker on Linux resets a connection to a published port
  until the server inside the container is listening.
- Extended Dependabot beyond GitHub Actions to the seven pinned Python requirement sets, the ChatKit
  frontend and the container base images. Updates are grouped into weekly pull requests, after a
  seven-day cooldown, so the course validation workflow tests them before they merge.
- Moved the validated toolchain to **azd 1.40.2** and the **Foundry agents extension 1.3.1**
  (previously `1.0.0-beta.22`). Pull requests test those pinned versions. The weekly run also tests
  the newest azd and `azd ext install microsoft.foundry`, which is the install path the lessons
  teach, so a new upstream release shows up there before it reaches learners. The
  `microsoft.foundry` bundle does not include the Beta evaluations extension
  (`azure.ai.evaluations`, used by `azd ai eval`) or the Beta dataset extension
  (`azure.ai.dataset`, used by `azd ai dataset`); lessons that need them install them explicitly.
  A clean-install run showed that the dataset commands in the Lesson 9 clean-up failed the
  documentation check until that extension was pinned.
- Added offline repository contract tests (`tests/test_repository_contracts.py`). Running the CI
  check against a deliberately broken manifest showed that `azd ai agent doctor --local-only` does
  not verify that a code-deploy entry point exists, so the tests check each azd definition's project
  folder, entry point, Dockerfile and documented variables. They also fail when a test suite is not
  wired into CI and scan sources for retired models, legacy clients and live identifiers or secrets.
  Each rule was confirmed to fail on a seeded violation without printing the matched value.
- Added a documentation check, `.github/scripts/check_azd_docs.py`, that resolves `azd` commands in
  Markdown examples and GitHub Actions `run:` blocks against the installed CLI's `--help`, and fails
  on an unknown subcommand or flag. It runs in CI against the extension versions pinned in
  `.github/azd-extensions.txt`, and weekly against the newest release, so a renamed flag is caught
  before a learner hits it. The final local run, in a clean azd configuration holding only the
  pinned extensions, checked 337 commands (64 distinct) with no stale commands. An earlier probe
  document with six seeded errors had all six reported.
- Documented the model lifecycle and added a weekly guard. Microsoft Learn lists `gpt-5-codex` retiring
  on 17 March 2027 and `gpt-5.1` on 13 July 2027, so the root README and `AGENTS.md` now say so and
  explain how to move to a newer model. `.github/scripts/check_model_lifecycle.py` reads Learn's
  retirement schedule, finds every model the sources name, and warns 180 days before a retirement and
  fails 60 days before. It runs on the weekly schedule rather than on pull requests. The course models
  themselves are unchanged and still need a decision before those dates.
- Ran Lessons 1–7 against a live Microsoft Foundry project (`gpt-5.1`) and fixed what that found.
  Lesson 7's client now reads the A2A Agent Card before it calls the server, and the server no longer
  repeats the final answer. The first live smoke run of the Lesson 4 hosted agent answered an
  off-topic request, so its scope instructions are stricter and the full smoke set now passes. One
  Lesson 2 sample that needs a personal GitHub token was not run, and Lesson 5's bring-your-own
  storage and capability host steps were not run live.
- Added [Lesson 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (preview), with an
  evaluation-driven optimization and candidate-review loop. The live winner improved the measured
  score but overfit the small dataset, so the lesson requires a held-out evaluation before use.
- Added [Lesson 10: Routines](./lesson-10-routines/README.md) (preview), with scheduled and
  event-triggered agent runs, run history, lifecycle management and cleanup. One-time and five-minute
  cron routines were exercised live; event-triggered paths remain documented but unverified.
- Added [Lesson 11: Voice Agents](./lesson-11-voice-agents/README.md), covering the GA managed voice
  path and the preview boundaries around realtime, telephony and related features. Typed-text and WAV
  clients were exercised live; a clean `azd deploy` and microphone input remain unverified.
- Added [Lesson 12: Production Monitoring](./lesson-12-production-monitoring/README.md), covering
  Application Insights traces, KQL and continuous evaluation. The final filtered runs, volume and
  errors queries were re-run live and count server-side agent spans once.
- Added [Lesson 13: CI/CD for Agents](./lesson-13-agent-cicd/README.md), with GitHub Actions templates
  for offline pull-request checks, staging smoke tests, evaluation gates, promotion and rollback.
  The commands were replayed against a throwaway project; neither a GitHub-hosted run nor
  `azd pipeline config` was run.
- Added [Lesson 14: Memory and Skills](./lesson-14-memory-and-skills/README.md) (preview), covering
  cross-conversation memory, user isolation, memory deletion and versioned reusable skills. The
  SDK workflows were exercised live; `azd ai skill` CLI operations remain unverified.

## 2nd December 2026

### Added
- **Choosing an agent type** in Lesson 1: Foundry prompt, voice-based prompt and hosted agents;
  direct Responses API calls; Microsoft 365 Copilot declarative and custom engine agents; and
  the Microsoft Copilot harness as a runtime choice, not another agent type.
- Short connections in Lessons 4–7 explaining why the Developer Onboarding Agent uses a hosted
  agent, how toolboxes span agent types, and how built-in subagents differ from networked A2A peers.
- A production comparison, runtime-governance checklist item and scenario-classification exercise
  in Lesson 5, plus current source links in every lesson.

### Changed
- Validated the refresh against Microsoft documentation on **2 December 2026**. The Microsoft
  Copilot harness in Foundry remains **(preview)**, with creation-only selection, no
  bring-your-own-model support and no production recommendation.
- Distinguished Copilot Studio's upgrade **(preview)**, which creates a new harness agent from a
  standard agent, from Foundry's creation-only runtime choice.
- Corrected legacy guidance: **Azure AI User → Foundry User**, free/always-on tracing →
  explicitly configured telemetry with potential charges, migration-in-progress → the already
  migrated sample, and Code Interpreter claims → the shipped model-only coding sample.
- Separated private networking from the basic/standard storage choice: BYO virtual networking
  supports both. Preserved the Hosted Agent vs Capability Host distinction.
- Flagged earlier Toolbox SDK excerpts as historical or illustrative and linked current management
  guidance without changing code samples or pinned dependencies. Clarified that the migration guide
  records July's SDK signatures rather than the current dependency versions.
- Replaced the root README's future hosting-options placeholder with the agent-type overview and
  changed GitHub Models retirement guidance to past tense.
- Repaired moved ChatKit and A2A resource links, linked Learn MCP documentation instead of its
  programmatic endpoint, and removed a nonexistent implementation-plan entry from Lesson 4.

### Deprecated / Removed
- **Foundry declarative workflows (preview) retired on 1 December 2026.** Use code-based
  orchestration with Microsoft Agent Framework in a hosted agent. This doesn't retire Agent
  Framework workflows. See the [service migration guidance](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` remains a July 2026 SDK reference, not a service-change guide.

## 13th July 2026

### Added
- **Repository hygiene for public sharing** — hardened `.gitignore` with a dedicated
  Python / notebooks / secrets / OS section (env-file variants, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), while keeping every `*.env.example`
  tracked. Added this `CHANGELOG.md`, an `AGENTS.md` contributor/agent guide, and course skill
  files.

### Changed
- Prepared the repository for public sharing: scrubbed personal and live-environment identifiers
  (account, project, resource-group and identity names) from published docs, and moved the internal
  modernisation/gap-analysis report out of the repository (its learner-facing summary lives in this
  changelog).

## [2026 Foundry modernisation]

A complete technical, terminology and curriculum refresh aligning the course with the
**Microsoft Foundry 2026** platform. See `MIGRATION-GUIDE.md` for the code-level migration details.

### Added
- **Lesson 5 – Production Hosted Agents** (`lesson-5-hosted-agents-production/`): Hosted Agents vs
  Capability Hosts, bring-your-own Cosmos DB / Storage / AI Search, memory and thread persistence,
  Hosted MCP approval workflows, and a governance checklist.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): define tools once and govern them
  centrally, plus a runnable consume sample (`toolbox_agent.py`) that reaches a toolbox through a
  single MCP endpoint.
- **Lesson 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): expose an agent over the open
  Agent-to-Agent (A2A) protocol (`a2a_server.py`) and consume a remote agent as a peer
  (`a2a_client.py`). Validated live end-to-end.
- **Task Recommendation Agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implements Lesson 1 Scenario 2 using the GitHub remote MCP server as a tool.
- **Vector-store setup script** (`setup_vector_store.py`): creates and populates the vector store
  that the employee-search agent depends on (previously referenced but missing).
- **CI smoke + static gate** (`.github/workflows/smoke-test-hosted-agent.yml`): a `static` job runs
  `py_compile` and markdown-link-check on every PR/push; a `smoke` job runs the AI Smoke Test
  action against a deployed hosted agent (OIDC, `workflow_dispatch`).
- **Prerequisites and setup guidance** added to every lesson and to the root README
  (Python 3.12+, `az login`, model guidance, cost & cleanup).
- **New flagship doc**: `MIGRATION-GUIDE.md`.

### Changed
- **Rebrand**: *Azure AI Foundry* → **Microsoft Foundry** throughout the course.
- **SDK migration** to the current Microsoft Agent Framework surface — samples now use
  `agent-framework` `1.2.0` with `FoundryChatClient` and the **Responses API**, replacing the
  earlier `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patterns.
- **Pinned dependencies**: `requirements.txt` now pins `agent-framework`, `agent-framework-foundry`
  and related packages instead of installing unpinned pre-releases, making samples reproducible.
- **Environment variables** aligned across `deploy.py`, `agent.yaml`, `main.py` and the
  `.env.example` files.
- README architecture diagrams and the agent/scenario catalogue rewritten to match the shipped code.

### Fixed
- Corrected the broken root-README link to Lesson 4 (`lesson-4-agentdeployment`).
- Authored the previously empty Lesson 3 README (evaluations + observability).
- Replaced the deprecated `asyncio.get_event_loop().run_until_complete` pattern in the
  learning-recommendation agent.

### Deprecated / Removed
- Removed all use of the retired **GPT-4o / GPT-4.1** models. Chat and evaluation samples now use
  **gpt-5.1**; coding samples use **gpt-5-codex**.
- Documented that **GitHub Models** is being retired (July 30, 2026); the course serves all models
  through Microsoft Foundry and does not depend on GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->