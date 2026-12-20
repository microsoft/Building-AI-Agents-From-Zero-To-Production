# AGENTS.md

ਇਸ ਰਿਪੋਜ਼ਿਟਰੀ ਵਿੱਚ ਕੰਮ ਕਰਨ ਵਾਲੇ AI ਕੋਡਿੰਗ ਏਜੰਟਾਂ (ਅਤੇ ਮਨੁੱਖੀ ਯੋਗਦਾਨਕਾਰਾਂ) ਲਈ ਮਾਰਗਦਰਸ਼ਨ। ਜੇ ਤੁਸੀਂ ਇੱਕ
ਇੱਥੇ ਬਦਲਾਅ ਕਰਨ ਵਾਲਾ ਸੁਚਾਲਿਤ ਏਜੰਟ ਹੋ, ਤਾਂ ਸਭ ਤੋਂ ਪਹਿਲਾਂ ਇਸ ਫਾਇਲ ਨੂੰ ਪੜ੍ਹੋ ਅਤੇ ਇਸ ਦੀ ਪਾਲਣਾ ਕਰੋ।

## ਇਹ ਰਿਪੋਜ਼ਿਟਰੀ ਕੀ ਹੈ

**Building AI Agents from Zero to Production** ਇੱਕ Microsoft ਸਿੱਖਣ ਕੋਰਸ ਹੈ। ਇਹ ਵਿਕਾਸਕਰਤਿਆਂ ਨੂੰ
**Microsoft Foundry** 'ਤੇ AI ਏਜੰਟਾਂ ਨੂੰ ਡਿਜ਼ਾਈਨ, ਬਣਾਉਣ, ਮੁਲਾਂਕਣ, ਡਿਪਲੋਇ ਅਤੇ ਓਪਰੇਟ ਕਰਨ ਲਈ
**Microsoft Agent Framework (MAF)** ਦੀ ਵਰਤੋਂ ਕਰਨਾ ਸਿਖਾਉਂਦਾ ਹੈ। ਸਮੱਗਰੀ ਪਾਠਾਂ ਦੀ ਲੜੀ ਵਜੋਂ ਵਿਵਸਤਤ ਹੈ, ਹਰ ਇੱਕ
`README.md` ਅਤੇ ਚਲਾਉਣ ਯੋਗ Python ਨਮੂਨੇ।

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

ਮੁੱਖ ਦਸਤਾਵੇਜ਼: `README.md` (ਇਥੋਂ ਸ਼ੁਰੂ ਕਰੋ), `MIGRATION-GUIDE.md` (SDK ਮਾਈਗਰੇਸ਼ਨ ਵਿਵਰਣ), `CHANGELOG.md`.

## ਮਹੱਤਵਪੂਰਨ ਨਿਯਮ

1. **ਕਦੇ ਵੀ ਰਾਜ਼ ਕਮਿਟ ਨਾ ਕਰੋ.** ਸਿਰਫ਼ `*.env.example` ਫਾਈਲਾਂ ਟ੍ਰੈਕ ਕੀਤੀਆਂ ਜਾਂਦੀਆਂ ਹਨ; ਅਸਲ `.env` ਫਾਈਲਾਂ
   git-ignored ਹੁੰਦੀਆਂ ਹਨ। ਨਮੂਨਿਆਂ ਜਾਂ ਦਸਤਾਵੇਜ਼ਾਂ ਵਿੱਚ ਐਂਡਪੌਇੰਟ, ਕੁੰਜੀਆਂ, ਟੋਕਨ ਜਾਂ ਕਨੈਕਸ਼ਨ ਸਤਰਾਂ ਹਾਰਡਕੋਡ ਨਾ ਕਰੋ।
2. **ਨੂੰ ਨਾ ਛੂਹੋ `translations/` ਜਾਂ `translated_images/`.** ਇਹ ਆਪਣੇ ਆਪ ਇੱਕ
   ਅਨੁਵਾਦ ਵਾਲੀ GitHub Action ਦੁਆਰਾ ਬਣਾਏ ਜਾਂਦੇ ਹਨ। ਇਨ੍ਹਾਂ ਨੂੰ ਕਦੇ ਵੀ ਹੱਥੀਂ ਸੋਧੋ ਨਾ; ਸਰੋਤ ਤਬਦੀਲੀਆਂ ਸਿਰਫ਼ ਸਿਖਰ-ਪੱਧਰ ਦੀਆਂ ਪਾਠ
   ਫਾਈਲਾਂ ਵਿੱਚ ਹੀ ਕਰੋ।
3. **ਕੋਈ ਅਪ੍ਰਚਲਿਤ ਮਾਡਲ ਨਹੀਂ.** ਵਰਤੋ **`gpt-5.1`** ਚੈਟ/ਮੁਲਾਂਕਣ ਅਤੇ **`gpt-5-codex`** ਕੋਡਿੰਗ ਲਈ।
   ਬਿਲਕੁਲ **ਨਾ** ਸ਼ਾਮਲ ਕਰੋ `gpt-4o`, `gpt-4.1`, ਜਾਂ ਕੋਈ ਵੀ ਰਿਟਾਇਰ ਕੀਤਾ ਮਾਡਲ, ਅਤੇ ਵਰਤੋਂ ਨਾ ਕਰੋ *GitHub Models*
   (30 ਜੁਲਾਈ 2026 ਨੂੰ ਰਿਟਾਇਰ ਹੋਇਆ) — ਸਾਰੇ ਮਾਡਲ Microsoft Foundry ਰਾਹੀਂ ਉਪਲਬਧ ਕਰਵਾਏ ਜਾਂਦੇ ਹਨ। ਮਾਡਲ ਇਸ ਅਨੁਸਾਰ ਰਿਟਾਇਰ ਹੁੰਦੇ ਹਨ
   [Learn ਦੇ ਪ੍ਰਕਾਸ਼ਿਤ ਕਾਰਜਕ੍ਰਮ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 ਦਸੰਬਰ 2026 ਤੱਕ, `gpt-5-codex` 17 ਮਾਰਚ 2027 ਨੂੰ ਰਿਟਾਇਰ ਹੁੰਦਾ ਹੈ ਅਤੇ `gpt-5.1` 13 ਜੁਲਾਈ 2027 ਨੂੰ। ਹਫ਼ਤਾਵਾਰੀ
   `check_model_lifecycle.py` ਰਨ 180 ਦਿਨ ਪਹਿਲਾਂ ਚੇਤਾਵਨੀ ਦਿੰਦਾ ਹੈ ਅਤੇ 60 ਦਿਨ ਪਹਿਲਾਂ ਅਸਫਲ ਹੋ ਜਾਂਦਾ ਹੈ। ਅਜਿਹਾ ਹੋਣ 'ਤੇ, ਬਦਲਵੇਂ ਮਾਡਲ ਨੂੰ ਡਿਪਲੌਇ ਕਰੋ,
   ਡਿਫ਼ਾਲਟ ਬਦਲੋ, `.env.example` ਫਾਈਲਾਂ, `azure.yaml` ਅਤੇ ਦਸਤਾਵੇਜ਼ ਇਕੱਠੇ ਅੱਪਡੇਟ ਕਰੋ, ਅਤੇ ਮਰਜ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ
   ਪਾਠਾਂ ਦੀਆਂ ਲਾਈਵ ਜਾਂਚਾਂ ਦੁਹਰਾਓ।
4. **ਮੌਜੂਦਾ SDK ਇੰਟਰਫੇਸ ਵਰਤੋ.** ਨਮੂਨੇ ਵਿੱਚ ਪਿੰਨ ਕੀਤੇ Agent Framework ਕੰਪੋਨੈਂਟ ਪੈਕੇਜਾਂ ਨੂੰ ਨਿਸ਼ਾਨਾ ਬਣਾਉਂਦੇ ਹਨ `requirements.txt`
   ਦੇ ਨਾਲ `FoundryChatClient` ਅਤੇ **Responses API**. ਪੁਰਾਣੇ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ਤਰੀਕੇ ਮੁੜ ਨਾ ਲਿਆਓ।
5. **ਸ਼ਬਦਾਵਲੀ ਮੌਜੂਦਾ ਰੱਖੋ**: *Microsoft Foundry* ("Azure AI Foundry" ਨਹੀਂ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *ਆਪਣੇ AKS ਕਲੱਸਟਰ 'ਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ (BYO AKS, preview)*.

## ਸੈੱਟਅੱਪ

```bash
python -m venv .venv
# ਵਿੰਡੋਜ਼:  .venv\Scripts\Activate.ps1
# macOS/ਲਿਨਕਸ:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # ਸੈਂਪਲ ਤੁਹਾਡੀ ਡਿਵੈਲਪਰ ਆਈਡੈਂਟੀਟੀ ਨਾਲ ਪ੍ਰਮਾਣਿਕਤਾ ਕਰਦੇ ਹਨ
cp .env.example .env         # ਫਿਰ ਆਪਣਾ Foundry ਪ੍ਰੋਜੈਕਟ ਐਂਡਪਾਇੰਟ + ਮਾਡਲ ਭਰੋ
```

ਲੋੜਾਂ: **Python 3.12+**, **Azure CLI**, ਅਤੇ ਇੱਕ **Microsoft Foundry** ਪ੍ਰੋਜੈਕਟ ਤੱਕ ਪਹੁੰਚ
ਜਿਸ ਉੱਤੇ ਇੱਕ ਡਿਪਲੋਇਡ GPT-5-series ਮਾਡਲ ਹੋਵੇ। ਹਰ ਪਾਠ README ਆਪਣੀਆਂ ਜਰੂਰੀਆਂ ਸ਼ਰਤਾਂ ਅਤੇ env vars ਨੂੰ ਸੂਚੀਬੱਧ ਕਰਦਾ ਹੈ
ਇਹਦੀ ਲੋੜਾਂ ਲਈ (ਜਿੱਥੇ ਉਪਲਬਧ ਹੋਵੇ ਤਾਂ lesson-ਲੇਵਲ `.env.example` ਵੇਖੋ)।

## ਨਮੂਨੇ ਚਲਾਉਣਾ

ਜ਼ਿਆਦਾਤਰ lesson-2 ਨਮੂਨੇ ਇੱਕ ਸਮਰਪਿਤ ਪੋਰਟ 'ਤੇ ਲੋਕਲ **DevUI** ਲਾਂਚ ਕਰਦੇ ਹਨ (ਉਦਾਹਰਣ ਲਈ 8090–8096); A2A
ਸਰਵਰ ਪਾਠ 7 ਵਿੱਚ ਪੋਰਟ 9000 'ਤੇ ਸੁਣਦਾ ਹੈ। ਸਹੀ ਕਮਾਂਡ ਅਤੇ ਪੋਰਟ ਲਈ ਹਰ ਨਮੂਨੇ ਦੀ docstring/README ਚੈੱਕ ਕਰੋ।
ਕਿਉਂਕਿ ਨਮੂਨੇ ਲਾਈਵ Foundry endpoints ਨੂੰ ਕਾਲ ਕਰਦੇ ਹਨ, ਉਹਨਾਂ ਨੂੰ ਇੱਕ ਵੈਧ `.env` ਅਤੇ `az login` ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ।

## ਬਦਲਾਵਾਂ ਦੀ ਜਾਂਚ

ਵਰਤੋ [README ਵਿੱਚ ਦਿੱਤੀਆਂ ਪ੍ਰਮਾਣਿਕਤਾ ਕਮਾਂਡਾਂ](./README.md#validate-the-samples).
ਹਰ Python contract suite ਨੂੰ ਉਸਦੇ ਆਪਣੇ `requirements.txt`.

- **ਸਥਿਰ ਜਾਂਚ (ਕਮਿਟ ਤੋਂ ਪਹਿਲਾਂ ਪਾਸ ਹੋਣੀ ਲਾਜ਼ਮੀ ਹੈ):** ਹਰ ਨਮੂਨੇ ਨੂੰ ਬਾਈਟ-ਕੰਪਾਇਲ ਕਰੋ।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell ਵਿੱਚ:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown ਲਿੰਕ:** CI, lychee ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਸਾਰੇ ਸਰੋਤ Markdown ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ। ਸਥਾਨਕ ਐਂਕਰਾਂ ਨੂੰ ਆਫਲਾਈਨ ਜਾਂਚੋ
  ਅਤੇ ਜਨਤਕ ਲਿੰਕਾਂ ਨੂੰ `.github/lychee.toml`.
- **ਆਫਲਾਈਨ ਕੰਟਰੈਕਟ ਟੈਸਟ:** `tests/test_repository_contracts.py` ਜਦੋਂ ਕੋਈ azd ਬਿਲਡ ਨੂੰ ਫੇਲ੍ਹ ਕਰ ਦਿੰਦਾ ਹੈ
  `azure.yaml` ਕਿਸੇ ਗੈਰਮੌਜੂਦ ਪ੍ਰੋਜੈਕਟ, ਐਂਟਰੀ ਪੁਆਇੰਟ ਜਾਂ Dockerfile ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਦਾ ਹੈ, ਜਾਂ ਅਜਿਹਾ ਵੇਰੀਏਬਲ ਪੜ੍ਹਦਾ ਹੈ ਜਿਸਦਾ ਕੋਈ README ਜਾਂ
  `.env.example` ਦਸਤਾਵੇਜ਼ ਨਹੀਂ ਕਰਦਾ, ਜਾਂ ਜਦੋਂ ਕੋਈ ਟੈਸਟ ਸੂਟ CI ਮੈਟ੍ਰਿਕਸ ਵਿੱਚੋਂ ਗੁੰਮ ਹੋਵੇ। ਇਹ ਸਰੋਤਾਂ ਵਿੱਚ
  ਰਿਟਾਇਰ ਹੋਏ ਮਾਡਲਾਂ, ਪੁਰਾਣੇ ਕਲਾਇੰਟਾਂ, GitHub Models ਐਂਡਪੁਆਇੰਟਾਂ ਅਤੇ ਸਰਗਰਮ ਪਛਾਣਕਾਰਾਂ ਜਾਂ ਸੀਕ੍ਰਿਟਾਂ ਨੂੰ ਵੀ ਸਕੈਨ ਕਰਦਾ ਹੈ। ਇਸਦੇ
  ਸੁਨੇਹਿਆਂ ਵਿੱਚ ਮੇਲ ਖਾਂਦੀ ਕੀਮਤ ਨਹੀਂ, ਸਗੋਂ ਫ਼ਾਈਲ ਅਤੇ ਨਿਯਮ ਦਾ ਨਾਮ ਹੁੰਦਾ ਹੈ।
- **azd ਪਰਿਭਾਸ਼ਾਵਾਂ ਅਤੇ ਦਸਤਾਵੇਜ਼ਬੱਧ ਕਮਾਂਡਾਂ:** ਉਹ `manifests` CI ਜੌਬ ਸੂਚੀਬੱਧ azd ਐਕਸਟੈਂਸ਼ਨਾਂ ਨੂੰ ਇੰਸਟਾਲ ਕਰਦੀ ਹੈ
  ਵਿੱਚ `.github/azd-extensions.txt`, ਚਲਾਉਂਦੀ ਹੈ `azd ai agent doctor --local-only` ਹਰ `azure.yaml` ਉਸਨੂੰ
  ਲੱਭਦੀ ਹੈ, ਅਤੇ ਚਲਾਉਂਦੀ ਹੈ `python .github/scripts/check_azd_docs.py`, ਜੋ Markdown ਉਦਾਹਰਨਾਂ ਅਤੇ
  GitHub Actions `run:` ਬਲਾਕਾਂ ਵਿੱਚ `azd` ਉਹ ਕਮਾਂਡਾਂ, ਸਬਕਮਾਂਡਾਂ ਅਤੇ ਫਲੈਗ ਜੋ ਇੰਸਟਾਲ ਕੀਤੇ
  CLI ਵਿੱਚ ਮੌਜੂਦ ਨਹੀਂ ਹਨ। ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਵਿੱਚ ਪਿੰਨ ਕੀਤੇ azd ਅਤੇ
  ਐਕਸਟੈਂਸ਼ਨ ਵਰਜਨਾਂ ਦੀ ਵਰਤੋਂ ਹੁੰਦੀ ਹੈ; ਹਫ਼ਤਾਵਾਰੀ ਸ਼ਡਿਊਲ ਨਵੀਂ ਰਿਲੀਜ਼ ਵੀ ਚਲਾਉਂਦਾ ਹੈ (`azd ext install
  microsoft.foundry`), ਤਾਂ ਜੋ ਅੱਪਸਟ੍ਰੀਮ ਤਬਦੀਲੀ ਸਿੱਖਣ ਵਾਲਿਆਂ ਤੱਕ ਪਹੁੰਚਣ ਤੋਂ ਪਹਿਲਾਂ ਉੱਥੇ ਦਿਖਾਈ ਦੇਵੇ। ਇਹ ਲਿਖੋ
  `docs-check: skip` ਕੋਡ ਬਲਾਕ ਤੋਂ ਪਹਿਲਾਂ ਵਾਲੀ ਲਾਈਨ ਉੱਤੇ, ਤਾਂ ਜੋ ਰਿਟਾਇਰ ਹੋਈ ਕਮਾਂਡ ਦੀ ਜਾਣ-ਬੁੱਝ ਕੇ ਦਿੱਤੀ ਉਦਾਹਰਨ ਨੂੰ ਜਾਂਚ ਤੋਂ ਛੋਟ ਦਿੱਤੀ ਜਾ ਸਕੇ।
  ਸਥਾਨਕ ਤੌਰ 'ਤੇ ਉਹੀ ਐਕਸਟੈਂਸ਼ਨਾਂ ਇੰਸਟਾਲ ਕਰੋ, ਫਿਰ ਰਿਪੋਜ਼ਟਰੀ ਦੀ ਰੂਟ ਤੋਂ ਸਕ੍ਰਿਪਟ ਚਲਾਓ।
- **ਮਾਡਲ ਜੀਵਨ-ਚੱਕਰ:** ਹਫ਼ਤਾਵਾਰੀ ਸ਼ਡਿਊਲ ਅਤੇ ਹੱਥੀਂ ਚਲਾਏ ਜਾਣ ਵਾਲੇ ਰਨਾਂ ਉੱਤੇ (ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਉੱਤੇ ਨਹੀਂ, ਕਿਉਂਕਿ ਇਹ ਪੜ੍ਹਦਾ ਹੈ
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ਵਿੱਚ ਵਰਤੇ ਹਰ ਮਾਡਲ ਦਾ ਨਾਮ ਲੱਭਦਾ ਹੈ
  ਸਰੋਤਾਂ ਵਿੱਚ ਅਤੇ ਇਸਦੀ ਤੁਲਨਾ Learn ਦੇ ਰਿਟਾਇਰਮੈਂਟ ਸ਼ਡਿਊਲ ਨਾਲ ਕਰਦਾ ਹੈ। ਇਹ ਰਿਟਾਇਰਮੈਂਟ ਤੋਂ 180 ਦਿਨ ਪਹਿਲਾਂ ਚੇਤਾਵਨੀ ਦਿੰਦਾ ਹੈ ਅਤੇ ਫੇਲ੍ਹ ਹੋ ਜਾਂਦਾ ਹੈ
  ਰਿਟਾਇਰਮੈਂਟ ਤੋਂ 60 ਦਿਨ ਪਹਿਲਾਂ, ਜਾਂ ਮਾਡਲ ਦੇ ਰਿਟਾਇਰ ਹੋਣ ਤੋਂ ਬਾਅਦ। ਕੋਰਸ ਵੱਲੋਂ ਮਨਾਹੀ ਕੀਤੇ ਮਾਡਲਾਂ ਨੂੰ ਅਣਡਿੱਠਾ ਕੀਤਾ ਜਾਂਦਾ ਹੈ।
- **ਸਮੋਕ ਟੈਸਟ:** `.github/workflows/smoke-test-hosted-agent.yml` ਕਿਸੇ ਮੌਜੂਦਾ ਹੋਸਟ ਕੀਤੇ
  ਡਿਫ਼ਾਲਟ ਪ੍ਰੌਂਪਟ, ਜਾਂ ਪ੍ਰਬੰਧਿਤ harness ਡਿਪਲੌਇਮੈਂਟ ਨੂੰ (`workflow_dispatch` ਉੱਤੇ `main`, OIDC).
  PR ਜਾਂਚਾਂ ਲਈ Azure ਪ੍ਰਮਾਣ-ਪੱਤਰਾਂ ਜਾਂ ਡਿਪਲੌਇਮੈਂਟਾਂ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ। AKS ਹੋਸਟਿੰਗ ਪਾਠ
  (ਪਾਠ 8) ਸਿਰਫ਼ ਆਫਲਾਈਨ ਕਵਰ ਕੀਤਾ ਜਾਂਦਾ ਹੈ: ਯੂਨਿਟ ਟੈਸਟ ਅਤੇ `azd ai agent doctor --local-only`.

CI ਆਪਣੇ ਆਪ ਖੋਜ ਲੈਂਦਾ ਹੈ `.py` ਫ਼ਾਈਲਾਂ ਅਤੇ `azure.yaml` ਪਰਿਭਾਸ਼ਾਵਾਂ ਨੂੰ, ਇਸ ਲਈ ਨਵੇਂ ਨਮੂਨੇ ਵਰਕਫ਼ਲੋ ਵਿੱਚ ਸੋਧ ਕੀਤੇ ਬਿਨਾਂ ਹੀ ਕਵਰ ਹੋ ਜਾਂਦੇ ਹਨ
ਵਰਕਫ਼ਲੋ। ਇੱਕ ਨਵਾਂ ਟੈਸਟ ਸੂਟ (ਇੱਕ `tests/` ਫੋਲਡਰ, ਇੱਕ `requirements.txt`) ਨੂੰ ਇੱਕ ਐਂਟਰੀ ਦੀ ਲੋੜ ਹੈ
`python-samples` ਮੈਟ੍ਰਿਕਸ; ਕੰਟਰੈਕਟ ਟੈਸਟ ਉਦੋਂ ਤੱਕ ਫੇਲ੍ਹ ਰਹਿੰਦਾ ਹੈ ਜਦੋਂ ਤੱਕ ਇਸਨੂੰ ਸ਼ਾਮਲ ਨਹੀਂ ਕੀਤਾ ਜਾਂਦਾ। ਅਸਫਲ ਹੋਣ ਵਾਲਾ ਕੋਡ ਕਮਿਟ ਨਾ ਕਰੋ
`py_compile`.

## Commit ਰੀਤੀਆਂ

- ਧਿਆਨ ਕੇਂਦਰਿਤ commits ਲਿਖੋ ਜਿਨ੍ਹਾਂ ਦੇ ਸੁਨੇਹੇ ਸਪਸ਼ਟ ਅਤੇ ਹੁਕਮਵਾਧਕ ਹੋਣ।
- agent-ਸਹਾਇਤ commits 'ਤੇ co-author trailer ਸ਼ਾਮਿਲ ਕਰੋ:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- ਤਿਆਰ ਕੀਤੀਆਂ caches, virtual environments, ਜਾਂ `.env` ਫਾਈਲਾਂ (ਸਭ git-ignored) commit ਨਾ ਕਰੋ।

## ਖਾਸ ਬਦਲਾਅ ਕਿੱਥੇ ਕਰਨੇ ਹਨ

| ਤਬਦੀਲੀ | ਟਿਕਾਣਾ |
|--------|----------|
| ਕੋਰਸ ਦਾ ਬਿਰਤਾਂਤ / ਪਾਠ ਦੀ ਲਿਖਤ | `lesson-*/README.md` (ਸਿਰਫ਼ ਸਰੋਤ ਵਿੱਚ — ਕਦੇ ਵੀ ਨਹੀਂ `translations/`) |
| ਚੱਲਣਯੋਗ ਕੋਡ | `lesson-*/**.py`, `setup_vector_store.py` |
| ਨਿਰਭਰਤਾਵਾਂ | `requirements.txt` ਫ਼ਾਈਲਾਂ (ਵਰਜਨਾਂ ਨੂੰ ਪਿੰਨ ਕੀਤਾ ਰੱਖੋ). Dependabot ਸਮੂਹਬੱਧ ਹਫ਼ਤਾਵਾਰੀ ਅੱਪਡੇਟ ਖੋਲ੍ਹਦਾ ਹੈ; ਉਹਨਾਂ ਨੂੰ ਸਿਰਫ਼ ਉਦੋਂ ਮਰਜ ਕਰੋ ਜਦੋਂ ਕੋਰਸ ਵੈਲੀਡੇਸ਼ਨ ਵਰਕਫਲੋ ਪਾਸ ਹੋਵੇ |
| ਵਾਤਾਵਰਣ ਵੇਰੀਏਬਲਾਂ ਦਾ ਦਸਤਾਵੇਜ਼ੀਕਰਨ | `.env.example`, ਪਾਠ-ਪੱਧਰ ਦਾ `.env.example` |
| CI / ਸਥਿਰ ਗੇਟ | `.github/workflows/` |
| AI ਸਹਾਇਕਾਂ ਲਈ ਕੋਰਸ ਦੇ ਹੁਨਰ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->