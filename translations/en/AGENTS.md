# AGENTS.md

Guidance for AI coding agents (and human contributors) working in this repository. If you are an
automated agent making changes here, read this file first and follow it.

## What this repository is

**Building AI Agents from Zero to Production** is a Microsoft learning course. It teaches developers
to design, build, evaluate, deploy and operate AI agents on **Microsoft Foundry** using the
**Microsoft Agent Framework (MAF)**. The content is organised as a sequence of lessons, each with a
`README.md` and runnable Python samples.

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

Root docs: `README.md` (start here), `MIGRATION-GUIDE.md` (SDK migration detail), `CHANGELOG.md`.

## Golden rules

1. **Never commit secrets.** Only `*.env.example` files are tracked; real `.env` files are
   git-ignored. Do not hardcode endpoints, keys, tokens, or connection strings in samples or docs.
2. **Do not touch `translations/` or `translated_images/`.** These are generated automatically by a
   translation GitHub Action. Never hand-edit them; make source changes in the top-level lesson
   files only.
3. **No deprecated models.** Use **`gpt-5.1`** for chat/eval and **`gpt-5-codex`** for coding.
   Do **not** introduce `gpt-4o`, `gpt-4.1`, or any retired model, and do not use *GitHub Models*
   (retired July 30, 2026) — all models are served through Microsoft Foundry. Models retire on
   [Learn's published schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   as of 10 December 2026, `gpt-5-codex` retires on 17 March 2027 and `gpt-5.1` on 13 July 2027. The weekly
   `check_model_lifecycle.py` run warns 180 days ahead and fails 60 days ahead. When it does, deploy the
   replacement, change the defaults, `.env.example` files, `azure.yaml` and docs together, and repeat the
   lessons' live checks before merging.
4. **Use the current SDK surface.** Samples target the Agent Framework component packages pinned in `requirements.txt`
   with `FoundryChatClient` and the **Responses API**. Do not reintroduce the older
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patterns.
5. **Keep terminology current**: *Microsoft Foundry* (not "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hosted agent on your own AKS cluster (BYO AKS, preview)*.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Requirements: **Python 3.12+**, the **Azure CLI**, and access to a **Microsoft Foundry** project
with a deployed GPT-5-series model. Each lesson README lists its own prerequisites and the env vars
it needs (see the lesson-level `.env.example` where present).

## Running samples

Most lesson-2 samples launch a local **DevUI** on a dedicated port (for example 8090–8096); the A2A
server in lesson 7 listens on port 9000. Check each sample's docstring/README for the exact command
and port. Because samples call live Foundry endpoints, they need a valid `.env` and `az login`.

## Validating changes

Use the [validation commands in the README](./README.md#validate-the-samples).
Run each Python contract suite in the environment for its own `requirements.txt`.

- **Static gate (must pass before commit):** byte-compile every sample.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  On Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown links:** CI checks all source Markdown using lychee. Check local anchors offline
  and public links with `.github/lychee.toml`.
- **Offline contract tests:** `tests/test_repository_contracts.py` fails the build when an azd
  `azure.yaml` points at a missing project, entry point or Dockerfile, reads a variable no README or
  `.env.example` documents, or when a test suite is missing from the CI matrix. It also scans sources for
  retired models, legacy clients, GitHub Models endpoints and live identifiers or secrets. Its
  messages name the file and rule, never the matched value.
- **azd definitions and documented commands:** the `manifests` CI job installs the azd extensions listed
  in `.github/azd-extensions.txt`, runs `azd ai agent doctor --local-only` on every `azure.yaml` it
  finds, and runs `python .github/scripts/check_azd_docs.py`, which checks Markdown examples and
  GitHub Actions `run:` blocks for `azd` commands, subcommands and flags missing from the installed
  CLI. Pull requests use the pinned azd and
  extension versions; the weekly schedule also runs the newest release (`azd ext install
  microsoft.foundry`), so an upstream change shows up there before it reaches learners. Put
  `docs-check: skip` on the line before a code block to exempt a deliberate example of a retired command.
  Locally, install the same extensions, then run the script from the repository root.
- **Model lifecycle:** on the weekly schedule and manual runs (not on pull requests, because it reads
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` finds every model name used in the
  sources and compares it with Learn's retirement schedule. It warns 180 days before retirement and fails
  60 days before, or once a model is retired. Models the course forbids are ignored.
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` can invoke an existing hosted,
  default prompt, or managed harness deployment (`workflow_dispatch` on `main`, OIDC).
  No Azure credentials or deployments are required for the PR checks. The AKS hosting lesson
  (Lesson 8) is covered offline only: unit tests and `azd ai agent doctor --local-only`.

CI auto-discovers `.py` files and `azure.yaml` definitions, so new samples are covered without editing
the workflow. A new test suite (a `tests/` folder next to a `requirements.txt`) needs one entry in the
`python-samples` matrix; the contract test fails until it is added. Do not commit code that fails
`py_compile`.

## Commit conventions

- Write focused commits with clear, imperative messages.
- Include the co-author trailer on agent-assisted commits:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Do not commit generated caches, virtual environments, or `.env` files (all git-ignored).

## Where to make specific changes

| Change | Location |
|--------|----------|
| Course narrative / lesson text | `lesson-*/README.md` (source only — never `translations/`) |
| Runnable code | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependencies | `requirements.txt` files (keep versions pinned). Dependabot opens grouped weekly updates; merge them only when the course validation workflow passes |
| Env var documentation | `.env.example`, lesson-level `.env.example` |
| CI / static gate | `.github/workflows/` |
| Course skills for AI assistants | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->