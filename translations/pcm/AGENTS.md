# AGENTS.md

Guidance for AI coding agents (and human contributors) wey dey work for this repository. If you be one
automated agent wey dey make changes here, read this file first and follow am.

## Wetin dey inside this repository

**Building AI Agents from Zero to Production** na Microsoft learning course. E dey teach developers
how to design, build, evaluate, deploy and operate AI agents for **Microsoft Foundry** using the
**Microsoft Agent Framework (MAF)**. The content dey arranged as lessons wey follow one another, each with one
`README.md` and Python samples wey you fit run.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Root docs: `README.md` (start here), `MIGRATION-GUIDE.md` (SDK migration details), `CHANGELOG.md`.

## Important rules

1. **No ever commit secrets.** Na only `*.env.example` files dey tracked; real `.env` files dey
   git-ignored. No hardcode endpoints, keys, tokens, or connection strings for samples or docs.
2. **No touch `translations/` or `translated_images/`.** Translation GitHub Action dey generate these files
   automatically. No ever edit them by hand; make changes for source only inside the top-level lesson
   files.
3. **No use deprecated models.** Use **`gpt-5.1`** for chat/eval and **`gpt-5-codex`** for coding.
   No **introduce** `gpt-4o`, `gpt-4.1`, or any model wey dem don retire, and no use *GitHub Models*
   (wey dem go retire July 30, 2026) — na Microsoft Foundry dey serve all models.
4. **Use the current SDK features.** Samples dey target `agent-framework` (pinned for `requirements.txt`)
   with `FoundryChatClient` and the **Responses API**. No bring back the older
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patterns.
5. **Make sure terminology dey current**: *Microsoft Foundry* (no be "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Requirements: **Python 3.12+**, the **Azure CLI**, and access to one **Microsoft Foundry** project
wey get deployed GPT-5-series model. README for each lesson list the things wey e need and the env vars
wey e need (see the lesson-level `.env.example` where e dey).

## How to run samples

Most samples for lesson 2 dey start local **DevUI** for one dedicated port (for example 8090–8096); the A2A
server for lesson 7 dey listen for port 9000. Check the docstring/README for each sample to know the exact command
and port. Since samples dey call live Foundry endpoints, dem need valid `.env` and `az login`.

## How to check changes

No unit-test suite dey; validation na static + live:

- **Static gate (e must pass before commit):** byte-compile every sample.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  For Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown links:** the CI `static` job dey run `markdown-link-check`
  (config: `.github/workflows/markdown-link-check-config.json`). Check say any new external links
  dey open (HTTP 200).
- **Smoke test:** `.github/workflows/smoke-test-hosted-agent.yml` dey run the AI Smoke Test action
  against one deployed hosted agent (`workflow_dispatch`, OIDC). To run live agent, you need Azure access.

CI (`static` job) dey automatically find `.py` files, so new samples go get included without editing the
workflow. No commit code wey fail `py_compile`.

## Commit rules

- Write focused commits with clear, imperative messages.
- Add the co-author trailer to commits wey agent assist:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- No commit generated caches, virtual environments, or `.env` files (all git-ignored).

## Where to make particular changes

| Change | Location |
|--------|----------|
| Course narrative / lesson text | `lesson-*/README.md` (source only — never `translations/`) |
| Code wey you fit run | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependencies | `requirements.txt` (keep versions pinned) |
| Env var documentation | `.env.example`, lesson-level `.env.example` |
| CI / static gate | `.github/workflows/` |
| Course skills for AI assistants | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->