# Wetin don change

All di important changes wey concern **Building AI Agents from Zero to Production** dey documented for here.

Di format follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dis course na curriculum wey dey grow, no be software package wey get version numbers, so we group entries
by di date wey each set of changes land, no be by semantic version number.

## 11 December 2026

- Refresh di public dev-container base image go
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, while e still dey use di course
  Python 3.12 runtime and di clear image-major pin.
- Add CI coverage wey build di complete dev container, run im setup command,
  check dependencies and run di root test suite as user wey no be root `vscode` user.
  One offline contract test dey make sure say image updates no go change Python quietly
  without updating di course CI matrix.

## 10 December 2026

- Add [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  for di **preview** bring-your-own-AKS option. E explain when to choose am, di shared operating
  model and identities, di preview limits (including say e no dey deploy source code, so dem need
  container image), networking and permissions, plus walkthrough for deploy, invoke and monitor
  . E get sample agent wey use container and an `azure.yaml` wey dey use
  `agentHosting`, plus offline `aks_preflight.py` tool wey dey check AKS cluster against di
  documented requirements. Dem include new `aks-hosted-agents` skill and offline tests. Di
  sample agent and im container image run against live `gpt-5.1` deployment outside AKS.
  Cluster provisioning, deployment to AKS and monitoring follow Microsoft Learn and di official
  sample, but dem no run am end to end because dem need subscription wey get preview access and
  Kata nodes wey dem dey charge for.
- Add [saved prompt agent and Microsoft Copilot harness lab](./lesson-2-agent-development/saved-agents/README.md).
  Learners fit compare prompt definition wey get version, preview harness wey get file workspace for each conversation,
  and di existing hosted Python runtime. Di harness sample allow file read/and write
  but e no allow shell commands, web fetching or subagents.
- Update runnable samples make SDK components compatible and pinned. Fix DevUI registration,
  vector-store indexing, evaluation inputs, hosted deployment, ChatKit conversation replay,
  authenticated Toolbox discovery and how A2A requests/and responses dey handled.
- Expand [course CI](./README.md#validate-the-samples) from byte-compilation and links to changed documents
  go runtime contract tests, frontend checks, container builds wey start Lesson 4 hosted agent
  and Lesson 8 AKS agent, azd definition checks, and all maintained Markdown.
  Pull requests and weekly runs no need Azure credentials. Separate manual smoke test fit
  target existing hosted, default prompt, or managed harness deployment. GitHub Actions
  workflows dey lint with actionlint, including Lesson 13 deployment and evaluation templates.
  Di first GitHub-hosted run find two bugs wey local runs no fit find: lychee 0.24 repackage
  im archive, so dem change di link checker go `lychee-action` 2.9.0, and di container probes
  now dey retry any connection error, because Docker for Linux dey reset connection to published port
  until di server inside di container don dey listen.
- Extend Dependabot pass GitHub Actions reach di seven pinned Python requirement sets, di ChatKit
  frontend and container base images. Dem dey group updates as weekly pull requests, after
  seven-day wait, so di course validation workflow fit test dem before dem merge.
- Move di validated toolchain go **azd 1.40.2** and di **Foundry agents extension 1.3.1**
  (wey dem use before `1.0.0-beta.22`). Pull requests dey test those pinned versions. Di weekly run still dey test
  di newest azd and `azd ext install microsoft.foundry`, wey na di installation method wey di lessons
  dey teach, so new upstream release go show there before e reach learners. Di
  `microsoft.foundry` bundle no get Beta evaluations extension
  (`azure.ai.evaluations`, wey `azd ai eval`) or Beta dataset extension
  (`azure.ai.dataset`, wey `azd ai dataset`); lessons wey need dem dey install dem directly.
  One clean-install run show say dataset commands for Lesson 9 cleanup no pass di
  documentation check until dem pin that extension.
- Add offline repository contract tests (`tests/test_repository_contracts.py`). When dem run di CI
  check against manifest wey dem break on purpose, e show say `azd ai agent doctor --local-only` no
  dey check whether code-deploy entry point dey, so di tests dey check project folder, entry point, Dockerfile and documented variables for each azd definition. Dem still fail if dem no connect
  test suite to CI, and dem scan source for old models, legacy clients and live identifiers or secrets.
  Each rule don confirm say e dey fail when dem add violation on purpose, without printing di value wey match.
  Add documentation check,
- , wey dey resolve `.github/scripts/check_azd_docs.py`commands wey dey inside `azd` Markdown examples and GitHub Actions
  blocks against di installed CLI `run:` commands, and e dey fail `--help`if e find unknown subcommand or flag. E dey run for CI against extension versions wey dem pin inside
  , and every week against di newest release, so dem fit catch renamed flag
  `.github/azd-extensions.txt`before learner encounter am. Di final local run, for clean azd configuration wey get only di
  pinned extensions, check 337 commands
  wey get 64 different (and no old commands. One earlier test) document wey get six errors added on purpose report all six.
  Document di model lifecycle and add weekly guard. Microsoft Learn list say
- dey retire `gpt-5-codex` on 17 March 2027 and
  on 13 July 2027, so di root README and `gpt-5.1` now dey mention am and `AGENTS.md` explain how to move go newer model.
  dey read Learn `.github/scripts/check_model_lifecycle.py` retirement schedule, find every model wey sources mention, and warn 180 days before retirement and
  fail 60 days before. E dey run on weekly schedule, no be for pull requests. Di course models
  no change and still need decision before those dates.
  Run Lessons 1–7 against live Microsoft Foundry project
- and fix wetin we find. (`gpt-5.1`) Lesson 7 client now dey read A2A Agent Card before e call server, and server no longer
  dey repeat final answer. Di first live smoke run of Lesson 4 hosted agent answer one
  request wey no relate, so dem make im scope instructions stricter and di full smoke set now dey pass. One
  Lesson 2 sample wey need personal GitHub token no run, and Lesson 5 bring-your-own
  storage and capability host steps no run live.
  Add
- Lesson 9: Agent Optimizer [preview](./lesson-9-agent-optimizer/README.md) (, wey get)evaluation-driven optimization and candidate-review loop. Di live winner improve di measured
  score but overfit di small dataset, so di lesson require held-out evaluation before use.
  Add
- Lesson 10: Routines [preview](./lesson-10-routines/README.md) (, wey get scheduled and)event-triggered agent runs, run history, lifecycle management and cleanup. Dem test one-time and five-minute
  cron routines live; dem document event-triggered paths but dem no verify dem.
  Add
- Lesson 11: Voice Agents [, wey cover GA managed voice](./lesson-11-voice-agents/README.md)path and preview limits for realtime, telephony and related features. Dem test typed-text and WAV
  clients live; clean
  and microphone input still no verify. `azd deploy` Add
- Lesson 12: Production Monitoring [, wey cover](./lesson-12-production-monitoring/README.md)Application Insights traces, KQL and continuous evaluation. Dem run di final filtered runs, volume and
  errors queries again live, and dem count server-side agent spans once.
  Add
- Lesson 13: CI [CD for Agents/, wey get GitHub Actions templates](./lesson-13-agent-cicd/README.md)for offline pull-request checks, staging smoke tests, evaluation gates, promotion and rollback.
  Dem replay di commands against temporary project; dem no run am for GitHub-hosted environment and
  dem no run
  `azd pipeline config` .
- Add [Lesson 14: Memory and Skills](./lesson-14-memory-and-skills/README.md) (preview), wey cover
  memory across conversations, user isolation, memory deletion and reusable skills wey get version. Dem
  test SDK workflows live; `azd ai skill` dem never verify CLI operations.

## 2 December 2026

### Add
- **How to choose agent type** for Lesson 1: Foundry prompt, voice-based prompt and hosted agents;
  direct Responses API calls; Microsoft 365 Copilot declarative and custom engine agents; and
  Microsoft Copilot harness as runtime choice, no be another agent type.
- Short explanations for Lessons 4–7 about why Developer Onboarding Agent dey use hosted
  agent, how toolboxes fit different agent types, and how built-in subagents differ from A2A peers wey use network.
- One production comparison, one runtime-governance checklist item and one scenario-classification exercise
  for Lesson 5, plus current source links for every lesson.

### Change
- Check di refresh against Microsoft documentation on **2 December 2026**. Di Microsoft
  Copilot harness for Foundry still dey **(preview)**, and selection dey happen only during creation, e no get
  bring-your-own-model support and dem no recommend am for production.
- Make clear di difference between Copilot Studio upgrade **(preview)**, wey dey create new harness agent from
  standard agent, and Foundry choice of runtime wey happen only during creation.
- Correct old guidance: **Azure AI User → Foundry User**, free/always-on tracing →
  telemetry wey dem configure directly and wey fit cost money, migration in progress → sample wey don already
  migrate, and Code Interpreter claims → coding sample wey ship with model only.
- Separate private networking from di basic/standard storage choice: BYO virtual networking
  fit support both. Keep di difference between Hosted Agent and Capability Host.
- Mark older Toolbox SDK excerpts as historical or examples, and link current management
  guidance without changing code samples or pinned dependencies. Explain say migration guide
  record SDK signatures from July, no be current dependency versions.
- Replace future hosting-options placeholder for root README with agent-type overview and
  change GitHub Models retirement guidance to past tense.
- Fix ChatKit and A2A resource links wey don move, link Learn MCP documentation instead of im
  programmatic endpoint, and remove implementation-plan entry wey no dey from Lesson 4.

### Deprecated / Remove
- **Foundry declarative workflows (preview) wey retire on 1 December 2026.** Use code-based
  orchestration with Microsoft Agent Framework inside hosted agent. Dis no mean say dem retire Agent
  Framework workflows. See di [service migration guidance](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` still dey serve as July 2026 SDK reference, no be guide for service changes.

## 13 July 2026

### Add
- **Repository hygiene for public sharing** — harden `.gitignore` am with one special
  Python / notebooks / secrets / OS section (versions of env files, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)while dem keep every `*.env.example`
  file wey dey tracked. Add dis `CHANGELOG.md`, one `AGENTS.md` contributor/agent guide and course skill
  files.

### Change
- Prepare repository for public sharing: remove personal and live-environment identifiers
  (like account, project, resource-group and identity names) from published docs, and move internal
  modernisation/gap-analysis report comot from repository (while summary for learners dey inside dis
  changelog).

## [2026 Foundry modernisation]

One complete technical, terminology and curriculum refresh wey align di course with
**Microsoft Foundry 2026** platform. See `MIGRATION-GUIDE.md` for details about code-level migration.

### Add
- **Lesson 5 – Production Hosted Agents** (`lesson-5-hosted-agents-production/`): Hosted Agents vs
  Capability Hosts, bring-your-own Cosmos DB / Storage / AI Search, memory and thread persistence,
  Hosted MCP approval workflows, and governance checklist.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): define tools once and manage dem
  from one place, plus runnable sample wey dey use (`toolbox_agent.py`) toolbox through one
  MCP endpoint.
- **Lesson 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): make agent available through open
  Agent-to-Agent (A2A) protocol (`a2a_server.py`) and use remote agent as peer
  (`a2a_client.py`). Dem don test am live from start to finish.
- **Agent wey dey recommend task** (`lesson-2-agent-development/task-recommendation-agent.py`):
  dey implement Lesson 1 Scenario 2, using GitHub remote MCP server as tool.
- **Script wey dey set up vector store** (`setup_vector_store.py`): e dey create and fill vector store
  wey employee-search agent depend on (wey dem mention before but no dey there).
- **CI smoke test + static gate** (`.github/workflows/smoke-test-hosted-agent.yml`): one `static` job dey run
  `py_compile` plus markdown-link-check for every PR/push; one `smoke` job dey run AI Smoke Test
  action against hosted agent wey dem don deploy (OIDC, `workflow_dispatch`).
- **Wetin you need and setup guide** wey dem add to every lesson and root README
  (Python 3.12+, `az login`, model guide, cost and cleanup).
- **New main doc**: `MIGRATION-GUIDE.md`.

### Wetin change
- **Change of brand**: *Azure AI Foundry* → **Microsoft Foundry** for di whole course.
- **SDK migration** go the current Microsoft Agent Framework setup — samples don dey use
  `agent-framework` `1.2.0` together wit `FoundryChatClient` and di **Responses API**, wey replace di
  old `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patterns.
- **Dependencies wey dem pin**: `requirements.txt` now dey pin `agent-framework`, `agent-framework-foundry`
  and related packages instead of installing pre-release versions wey dem no pin, so samples go dey produce the same results.
- **Environment variables** wey dem align across `deploy.py`, `agent.yaml`, `main.py` and di
  `.env.example` files.
- README architecture diagrams and di agent/scenario catalogue wey dem rewrite to match the code wey dem ship.

### Fixed
- Dem correct the broken link for root README to Lesson 4 (`lesson-4-agentdeployment`).
- Dem write the Lesson 3 README wey bin empty before (evaluation + observability).
- Dem replace the deprecated `asyncio.get_event_loop().run_until_complete` pattern for di
  learning-recommendation agent.

### Deprecated / Removed
- Dem remove all use of the retired **GPT-4o / GPT-4.1** models. Chat and evaluation samples now dey use
  **gpt-5.1**; coding samples dey use **gpt-5-codex**.
- Dem explain say **GitHub Models** dem go retire am (July 30, 2026); di course dey provide all models
  through Microsoft Foundry and e no depend on GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->