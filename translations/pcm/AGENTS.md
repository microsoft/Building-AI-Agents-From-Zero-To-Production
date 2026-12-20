# AGENTS.md

Guidance for AI coding agents (and human contributors) wey dey work for dis repository. If you be
automated agent wey wan make changes here, read dis file first and follow wetin e talk.

## Wetin dis repository be

**Building AI Agents from Zero to Production** na Microsoft learning course. E dey teach developers
how to design, build, evaluate, deploy and operate AI agents for **Microsoft Foundry** wey dey use
**Microsoft Agent Framework (MAF)**. Di content dey arranged as lessons one after another, and each one get
`README.md` plus runnable Python samples.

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

Root docs: `README.md` (start from here), `MIGRATION-GUIDE.md` (SDK migration details), `CHANGELOG.md`.

## Golden rules

1. **No commit secrets.** Na only `*.env.example` files dey tracked; real `.env` files dey
   git-ignored. No hardcode endpoints, keys, tokens, or connection strings for samples or docs.
2. **No touch `translations/` or `translated_images/`.** GitHub Action dey generate dese automatically. No ever edit dem by hand; make source changes only inside di top-level lesson
   files.
   files only.
3. **No deprecated models.** Use **`gpt-5.1`** for chat/for eval and **`gpt-5-codex`** for coding.
   No **ever** introduce `gpt-4o`, `gpt-4.1`, or any model wey dem don retire, and no use *GitHub Models*
   (wey dem retire on July 30, 2026) — dem dey serve all models through Microsoft Foundry. Dem dey retire models according to
   [Learn published schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   as of 10 December 2026, `gpt-5-codex` go retire on 17 March 2027 and `gpt-5.1` on 13 July 2027. Di weekly
   `check_model_lifecycle.py` run dey warn 180 days before and fail 60 days before. Wen dat happen, deploy di
   replacement, change di defaults, `.env.example` files, `azure.yaml` and docs together, then repeat di
   lessons' live checks before you merge.
4. **Use di current SDK surface.** Samples dey target di Agent Framework component packages wey dem pin for `requirements.txt`
   wit `FoundryChatClient` and di **Responses API**. No bring back di older
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patterns.
5. **Keep terminology current**: *Microsoft Foundry* (no be "Azure AI Foundry"), *Microsoft Agent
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
wey get one deployed GPT-5-series model. README for each lesson dey list wetin you need and di env vars
wey e need (check di lesson-level `.env.example` if e dey).

## Run samples

Most lesson-2 samples dey start one local **DevUI** for one dedicated port (for example 8090–8096); di A2A
server for lesson 7 dey listen for port 9000. Check each sample docstring/and README to see di exact command
and port. Since samples dey call live Foundry endpoints, dem need one valid `.env` and `az login`.

## Check changes

Use di [validation commands for README](./README.md#validate-the-samples).
Run each Python contract suite inside di environment wey e belong to `requirements.txt`.

- **Static gate (must pass before you commit):** byte-compile every sample.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  For Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown links:** CI dey check all source Markdown wit lychee. Check local anchors offline
  and public links wit `.github/lychee.toml`.
- **Offline contract tests:** `tests/test_repository_contracts.py` dey fail di build if one azd
  `azure.yaml` dey point to project, entry point or Dockerfile wey no dey, read variable wey no README or
  `.env.example` document, or if test suite no dey for di CI matrix. E still dey scan sources for
  models wey dem retire, legacy clients, GitHub Models endpoints and live identifiers or secrets. Di
  messages dey name di file and rule, but dem no dey show di matching value.
- **azd definitions and commands wey docs mention:** di `manifests` CI job dey install di azd extensions wey dem list
  inside `.github/azd-extensions.txt`, dey run `azd ai agent doctor --local-only` for every `azure.yaml` wey e
  find, and dey run `python .github/scripts/check_azd_docs.py`, wey dey check Markdown examples and
  GitHub Actions `run:` dey block `azd` commands, subcommands and flags wey no dey for di installed
  CLI. Pull requests dey use di azd and
  extension versions wey dem pin; di weekly schedule still dey run di newest release (`azd ext install
  microsoft.foundry`), so any change upstream go show for there before e reach learners. Put
  `docs-check: skip` for di line before one code block to exempt deliberate example of command wey dem don retire.
  For your local machine, install di same extensions, then run di script from di repository root.
- **Model lifecycle:** for di weekly schedule and manual runs (no be for pull requests, because e dey read
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` dey find every model name wey dem use for di
  sources and compare am wit Learn retirement schedule. E dey warn 180 days before retirement and fail
  60 days before, or once dem don retire di model. E dey ignore models wey di course no allow.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` fit call existing hosted,
  default prompt, or managed harness deployment (`workflow_dispatch` for `main`, OIDC).
  PR checks no need Azure credentials or deployments. Di AKS hosting lesson
  (Lesson 8) na offline checks only: unit tests and `azd ai agent doctor --local-only`.

CI dey automatically discover `.py` files and `azure.yaml` definitions, so dem cover new samples without editing
di workflow. Any new test suite (wey get one `tests/` folder beside one `requirements.txt`) need one entry for di
`python-samples` matrix; di contract test go fail until dem add am. No commit code wey no pass
`py_compile`.

## Commit rules

- Make focused commits wit clear, direct messages.
- Add di co-author trailer for commits wey agent assist:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- No commit generated caches, virtual environments, or `.env` files (wey all git-ignored).

## Where to make specific changes

| Change | Location |
|--------|----------|
| Course narrative / lesson text | `lesson-*/README.md` (source only — no ever `translations/`) |
| Runnable code | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependencies | `requirements.txt` files (keep versions pinned). Dependabot dey open grouped weekly updates; merge dem only wen di course validation workflow pass |
| Env var documentation | `.env.example`, lesson-level `.env.example` |
| CI / static gate | `.github/workflows/` |
| Course skills for AI assistants | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->