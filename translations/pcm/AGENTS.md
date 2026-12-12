# AGENTS.md

Guidance for AI coding agents (and people wey dey contribute) wey dey work for dis repository. If you be
automated agent wey dey make changes here, read dis file first and follow am.

## Wetin dis repository be

**Building AI Agents from Zero to Production** na Microsoft learning course. E dey teach developers
how to design, build, evaluate, deploy and operate AI agents for **Microsoft Foundry** wey dey use di
**Microsoft Agent Framework (MAF)**. Di content dey arranged as lesson sequence, and each lesson get
`README.md` and Python samples wey fit run.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Root docs: `README.md` (start here), `MIGRATION-GUIDE.md` (SDK migration details), `CHANGELOG.md`.

## Golden rules

1. **No ever commit secrets.** Na only `*.env.example` files dem dey track; real `.env` files no dey
   git-ignored. No hardcode endpoints, keys, tokens, or connection strings inside samples or docs.
2. **No touch `translations/` or `translated_images/`.** Dem dey generate automatically by one
   translation GitHub Action. No ever edit dem by hand; make changes to di source only for top-level lesson
   files.
3. **No use models wey dem don retire.** Use **`gpt-5.1`** for chat/eval and **`gpt-5-codex`** for coding.
   No **ever** bring in `gpt-4o`, `gpt-4.1`, or any model wey dem don retire, and no use *GitHub Models*
   (wey dem retire July 30, 2026) — dem dey serve all models through Microsoft Foundry. Dem dey retire models according to
   [Learn schedule wey dem publish](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   as of 10 December 2026, `gpt-5-codex` dem go retire on 17 March 2027 and `gpt-5.1` on 13 July 2027. Di weekly
   `check_model_lifecycle.py` run dey warn 180 days before and dey fail 60 days before. Wen dis happen, deploy di
   replacement, change di defaults, `.env.example` files, `azure.yaml` and docs together, then do di
   live checks for di lessons again before merging.
4. **Use di SDK wey current now.** Samples dey target Agent Framework component packages wey dem pin for `requirements.txt`
   wey get `FoundryChatClient` and di **Responses API**. No bring back di older
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patterns.
5. **Make terminology current**: *Microsoft Foundry* (no be "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hosted agent for your own AKS cluster (BYO AKS, preview)*.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Wetin you need: **Python 3.12+**, di **Azure CLI**, and access to one **Microsoft Foundry** project
wey get GPT-5-series model wey dem don deploy. README for each lesson dey list wetin you need and di env vars
wey e need (check di lesson-level `.env.example` if e dey).

## How to run samples

Most samples for lesson 2 dey start local **DevUI** for one dedicated port (for example 8090–8096); di A2A
server for lesson 7 dey listen for port 9000. Check docstring for each sample/and README to see di exact command
and port. Since samples dey call live Foundry endpoints, dem need valid `.env` and `az login`.

## How to validate changes

Use di [validation commands for README](./README.md#validate-the-samples).
Run each Python contract suite inside di environment wey belong to am `requirements.txt`.

- **Static gate (must pass before commit):** byte-compile every sample.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  For Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown links:** CI dey check all source Markdown with lychee. Check local anchors offline
  and public links with `.github/lychee.toml`.
- **Offline contract tests:** `tests/test_repository_contracts.py` dey fail di build if azd
  `azure.yaml` dey point to project, entry point, or Dockerfile wey no dey, dey read variable wey no README or
  `.env.example` dey document, or if test suite no dey inside di CI matrix. E still dey scan sources for
  models wey dem don retire, legacy clients, GitHub Models endpoints, and live identifiers or secrets. Di
  messages dey name di file and rule, dem no dey show di matched value.
- **azd definitions and commands wey dem document:** di `manifests` CI job dey install di azd extensions wey dem list
  inside `.github/azd-extensions.txt`, dey run `azd ai agent doctor --local-only` for every `azure.yaml` wey e
  find, and dey run `python .github/scripts/check_azd_docs.py`, wey dey check Markdown examples and
  GitHub Actions `run:` blocks for `azd` commands, subcommands and flags wey no dey for di installed
  CLI. Pull requests dey use pinned azd and
  extension versions; di weekly schedule dey run di newest release too (`azd ext install
  microsoft.foundry`), so any upstream change go show for there before e reach learners. Put
  `docs-check: skip` for di line before code block to exempt example wey deliberately show command wey dem don retire.
  For your local setup, install di same extensions, then run di script from di repository root.
- **Model lifecycle:** for di weekly schedule and manual runs (no be for pull requests, because e dey read
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` dey find every model name wey dem use for di
  sources and compare am with Learn retirement schedule. E dey warn 180 days before retirement and dey fail
  60 days before, or once dem don retire di model. E dey ignore models wey di course no allow.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` fit call existing hosted,
  default prompt, or managed harness deployment (`workflow_dispatch` for `main`, OIDC).
  You no need Azure credentials or deployments for PR checks. Di AKS hosting lesson
  (Lesson 8) dem dey cover am offline only: unit tests and `azd ai agent doctor --local-only`.

CI dey auto-discover `.py` files and `azure.yaml` definitions, so dem go cover new samples without editing
di workflow. New test suite (for one `tests/` folder beside one `requirements.txt`) need one entry for di
`python-samples` matrix; di contract test go fail until dem add am. No commit code wey dey fail
`py_compile`.

## Commit conventions

- Make focused commits with clear, direct messages.
- Add di co-author trailer to commits wey agent help with:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- No commit generated caches, virtual environments, or `.env` files (wey git don ignore).

## Where to make particular changes

| Change | Location |
|--------|----------|
| Course narrative / lesson text | `lesson-*/README.md` (source only — never `translations/`) |
| Code wey fit run | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependencies | `requirements.txt` files (keep versions pinned). Dependabot dey open grouped weekly updates; merge dem only wen course validation workflow pass |
| Env var documentation | `.env.example`, lesson-level `.env.example` |
| CI / static gate | `.github/workflows/` |
| Course skills for AI assistants | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->