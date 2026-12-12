# Change log

All di important changes wey happen to **Building AI Agents from Zero to Production** dey documented for here.

Di format follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Dis course na curriculum wey dey change over time, no be software package wey dey use version numbers, so we group entries
by di date wey each set of changes land, instead of by semantic version number.

## 10 December 2026

- Add [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  for di **preview** bring-your-own-AKS option. E explain when to choose am, di shared operating
  model and identities, di preview limits (including say e no dey deploy source code, so you need
  container image), networking and permissions, plus walkthrough for deployment, invocation and monitoring
  E get sample agent wey use container, plus an `azure.yaml` wey dey use
  `agentHosting`, and offline `aks_preflight.py` tool wey dey check AKS cluster against di
  documented requirements. E include new `aks-hosted-agents` skill and offline tests. Di
  sample agent and im container image run against live `gpt-5.1` deployment wey no dey on AKS.
  Cluster provisioning, deployment to AKS and monitoring follow Microsoft Learn and di official
  sample, but dem no run am from start to finish because dem need subscription wey get preview access and
  Kata nodes wey dey incur charges.
- Add one [saved prompt agent and Microsoft Copilot harness lab](./lesson-2-agent-development/saved-agents/README.md).
  Learners fit compare prompt definition wey get version control, preview harness wey get workspace for each conversation, and di existing hosted Python runtime. Di harness sample dey allow file read
  and/write
  without enabling shell commands, web fetching or subagents.
- Update di runnable samples to SDK components wey dey compatible and pinned. Fix DevUI registration,
  vector-store indexing, evaluation inputs, hosted deployment, ChatKit conversation replay,
  authenticated Toolbox discovery and A2A request/and response handling.
- Expand [course CI](./README.md#validate-the-samples) from byte-compilation and links to changed documents
  to runtime contract tests, frontend checks, container builds wey start Lesson 4 hosted agent
  and Lesson 8 AKS agents, azd definition checks, and all Markdown wey we maintain.
  Pull requests and weekly runs no need Azure credentials. Separate manual smoke test fit
  target hosted, default prompt, or managed harness deployment wey don already dey. GitHub Actions
  workflows dey lint with actionlint, including Lesson 13 deployment and evaluation templates.
  Di first run hosted by GitHub discover two problems wey local runs no fit find: lychee 0.24 repackage
  im archive, so di link checker move to `lychee-action` 2.9.0, and di container probes
  now dey retry any connection error because Docker for Linux dey reset connection to published port
  until di server inside di container don start to listen.
- Extend Dependabot beyond GitHub Actions reach di seven pinned Python requirement sets, di ChatKit
  frontend and di container base images. E dey group updates into weekly pull requests, after
  seven-day cooldown, so course validation workflow fit test dem before dem merge.
- Move di validated toolchain to **azd 1.40.2** and di **Foundry agents extension 1.3.1**
  (wey dey use before `1.0.0-beta.22`). Pull requests dey test those pinned versions. Di weekly run still dey test
  di newest azd and `azd ext install microsoft.foundry`, wey be di installation method wey lessons
  dey teach, so any new upstream release go show for there before learners begin to use am. Di
  `microsoft.foundry` bundle no include Beta evaluations extension
  (`azure.ai.evaluations`, wey `azd ai eval`) or Beta dataset extension
  (`azure.ai.dataset`, wey `azd ai dataset`)dey use; lessons wey need dem go install dem by demself.
  Clean-install run show say dataset commands for Lesson 9 cleanup fail di
  documentation check until we pin dat extension.
- Add offline repository contract tests (`tests/test_repository_contracts.py`). When we run di CI
  check against manifest wey we break on purpose, e show say `azd ai agent doctor --local-only` no dey
  check whether code-deploy entry point dey, so di tests dey check each azd definition project
  folder, entry point, Dockerfile and documented variables. Dem still fail if test suite no dey
  connected to CI, and scan source for retired models, old clients, or live identifiers and secrets.
  We confirm say each rule dey fail for violation we plant, without printing di matching value.
- Add documentation check, `.github/scripts/check_azd_docs.py`, wey dey resolve `azd` commands for
  Markdown examples and GitHub Actions `run:` blocks against di installed CLI `--help`and fail
  if e find unknown subcommand or flag. E dey run for CI against extension versions pinned for
  `.github/azd-extensions.txt`, and every week against di newest release, so dem go catch renamed flag
  before learner reach am. Di final local run, inside clean azd configuration wey only get
  pinned extensions, check 337 commands (wey get 64 different) without any old commands. One earlier probe
  document wey get six planted errors report all six.
- Document model lifecycle and add weekly guard. Microsoft Learn list `gpt-5-codex` wey dey retire
  on 17 March 2027 and `gpt-5.1` on 13 July 2027, so di root README and `AGENTS.md` now talk am and
  explain how to move to newer model. `.github/scripts/check_model_lifecycle.py` dey read Learn
  retirement schedule, find every model wey di sources mention, and warn 180 days before retirement and
  fail 60 days before. E dey run weekly, no be for pull requests. Di course models
  no change and still need decision before those dates.
- Run Lessons 1–7 against live Microsoft Foundry project (`gpt-5.1`) and fix wetin we find.
  Lesson 7 client now dey read A2A Agent Card before e call server, and server no longer
  dey repeat di final answer. Di first live smoke run for Lesson 4 hosted agent answer request wey
  no relate to topic, so we make di scope instructions stricter and di full smoke set now pass. We no run
  one Lesson 2 sample wey need personal GitHub token, and we no run Lesson 5 bring-your-own
  storage and capability host steps live.
- Add [Lesson 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (preview), wey get
  optimization and candidate-review loop wey evaluation dey guide. Di live winner improve di measured
  score but overfit di small dataset, so di lesson require held-out evaluation before use.
- Add [Lesson 10: Routines](./lesson-10-routines/README.md) (preview), wey get scheduled and
  event-triggered agent runs, run history, lifecycle management and cleanup. We test one-time and five-minute
  cron routines live; event-triggered paths still dey documented but we never verify dem.
- Add [Lesson 11: Voice Agents](./lesson-11-voice-agents/README.md), wey cover di GA managed voice
  path and preview limits around realtime, telephony and related features. We test typed-text and WAV
  clients live; clean `azd deploy` and microphone input still never verify.
- Add [Lesson 12: Production Monitoring](./lesson-12-production-monitoring/README.md), wey cover
  Application Insights traces, KQL and continuous evaluation. We run di final filtered runs, volume and
  errors queries live again, and dem count server-side agent spans once.
- Add [Lesson 13: CI/CD for Agents](./lesson-13-agent-cicd/README.md), wey get GitHub Actions templates
  for offline pull-request checks, staging smoke tests, evaluation gates, promotion and rollback.
  We replay di commands against throwaway project; we no run GitHub-hosted run or
  `azd pipeline config` live.
- Add [Lesson 14: Memory and Skills](./lesson-14-memory-and-skills/README.md) (preview), wey cover
  memory across conversations, user isolation, memory deletion and reusable skills wey get versions. Di
  SDK workflows run live; `azd ai skill` CLI operations still never verify.

## 2 December 2026

### Add
- **Choosing an agent type** for Lesson 1: Foundry prompt, voice-based prompt and hosted agents;
  direct Responses API calls; Microsoft 365 Copilot declarative and custom engine agents; and
  Microsoft Copilot harness as runtime choice, no be another agent type.
- Short connections for Lessons 4–7 wey explain why Developer Onboarding Agent dey use hosted
  agent, how toolboxes fit work across agent types, and how built-in subagents dey different from networked A2A peers.
- Production comparison, runtime-governance checklist item and scenario-classification exercise
  for Lesson 5, plus current source links for every lesson.

### Change
- Check di refresh against Microsoft documentation wey dey dated **2 December 2026**. Di Microsoft
  Copilot harness for Foundry still dey **(preview)**, with selection only when dem create am, no
  bring-your-own-model support and no recommendation for production.
- Make difference clear between Copilot Studio upgrade **(preview)**, wey dey create new harness agent from
  standard agent, and Foundry creation-only runtime choice.
- Correct old guidance: **Azure AI User → Foundry User**, free/always-on tracing →
  telemetry wey dem configure by hand and wey fit cost money, migration-in-progress → sample wey don already
  migrate, and Code Interpreter claims → coding sample wey don ship and only use model.
- Separate private networking from basic/standard storage choice: BYO virtual networking
  support both. Keep di difference between Hosted Agent and Capability Host.
- Mark earlier Toolbox SDK excerpts as historical or examples, and link current management
  guidance without changing code samples or pinned dependencies. Make am clear say migration guide
  record SDK signatures from July, no be current dependency versions.
- Replace future hosting-options placeholder for root README with agent-type overview and
  change GitHub Models retirement guidance to past tense.
- Fix ChatKit and A2A resource links wey don move, link Learn MCP documentation instead of im
  programmatic endpoint, and remove implementation-plan entry wey no dey from Lesson 4.

### Deprecated / Remove
- **Foundry declarative workflows (preview) retire on 1 December 2026.** Use code-based
  orchestration with Microsoft Agent Framework inside hosted agent. This no mean say Agent
  Framework workflows don retire. See di [service migration guidance](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` still be SDK reference from July 2026, no be guide for service changes.

## 13 July 2026

### Add
- **Repository hygiene for public sharing** — secure `.gitignore` am with special
  Python / notebooks / secrets / OS section (env-file variants, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), while still keeping every `*.env.example`
  tracked. Add dis `CHANGELOG.md`, one `AGENTS.md` contributor/agent guide, and course skill
  files.

### Change
- Prepare repository for public sharing: remove personal and live-environment identifiers
  ((account, project, resource-group and identity names)) from published docs, and move internal
  modernisation/gap-analysis report out of repository (summary for learners dey inside dis
  changelog).

## [2026 Foundry modernisation]

Complete technical, terminology and curriculum refresh wey align course with
**Microsoft Foundry 2026** platform. See `MIGRATION-GUIDE.md` for details about code-level migration.

### Add
- **Lesson 5 – Production Hosted Agents** (`lesson-5-hosted-agents-production/`): Hosted Agents vs
  Capability Hosts, bring-your-own Cosmos DB / Storage / AI Search, memory and thread persistence,
  Hosted MCP approval workflows, and governance checklist.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): define tools once and govern dem
  from one place, plus runnable consume sample (`toolbox_agent.py`) wey reach toolbox through
  one MCP endpoint.
- **Lesson 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): expose agent through open
  Agent-to-Agent (A2A) protocol (`a2a_server.py`) and use remote agent as peer
  (`a2a_client.py`). We validate am live from end to end.
- **Task Recommendation Agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  dey implement Lesson 1 Scenario 2 using GitHub remote MCP server as tool.
- **Vector-store setup script** (`setup_vector_store.py`): create and populate vector store
  wey employee-search agent depend on (wey dem mention before but e no dey there.).
- **CI smoke + static gate** (`.github/workflows/smoke-test-hosted-agent.yml`): one `static` job dey run
  `py_compile` and markdown-link-check for every PR/push; one `smoke` job dey run the AI Smoke Test
  action for one deployed hosted agent (OIDC, `workflow_dispatch`).
- **Things wey you need and setup guide** don add am to every lesson and the root README
  (Python 3.12+, `az login`, guide about models, cost & cleanup).
- **New main doc**: `MIGRATION-GUIDE.md`.

### Wetin don change
- **Brand change**: *Azure AI Foundry* → **Microsoft Foundry** throughout the course.
- **SDK migration** go the current Microsoft Agent Framework surface — samples now dey use
  `agent-framework` `1.2.0` with `FoundryChatClient` and the **Responses API**, wey replace the
  earlier `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patterns.
- **Dependencies wey dem pin**: `requirements.txt` now dey pin `agent-framework`, `agent-framework-foundry`
  and related packages instead of installing pre-releases wey dem no pin, so people fit reproduce the samples.
- **Environment variables** don align across `deploy.py`, `agent.yaml`, `main.py` and the
  `.env.example` files.
- README architecture diagrams and the agent/scenario catalogue don rewrite to match the code wey dem ship.

### Don fix
- Don correct the broken root-README link to Lesson 4 (`lesson-4-agentdeployment`).
- Don write the Lesson 3 README wey empty before (evaluations + observability).
- Don replace the deprecated `asyncio.get_event_loop().run_until_complete` pattern for the
  learning-recommendation agent.

### Deprecated / Removed
- Don remove every use of the retired **GPT-4o / GPT-4.1** models. Chat and evaluation samples now dey use
  **gpt-5.1**; coding samples dey use **gpt-5-codex**.
- Don document say **GitHub Models** dem dey retire (July 30, 2026); the course dey serve all models
  through Microsoft Foundry and no depend on GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->