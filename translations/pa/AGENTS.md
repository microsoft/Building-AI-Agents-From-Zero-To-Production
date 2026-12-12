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

1. **ਕਦੇ ਵੀ ਰਾਜ਼ ਕਮਿਟ ਨਾ ਕਰੋ.** ਸਿਰਫ਼ `*.env.example` ਫ਼ਾਈਲਾਂ ਟ੍ਰੈਕ ਕੀਤੀਆਂ ਜਾਂਦੀਆਂ ਹਨ; ਅਸਲ `.env` ਫ਼ਾਈਲਾਂ ਨੂੰ
   git-ignored ਕੀਤਾ ਜਾਂਦਾ ਹੈ। ਸੈਂਪਲਾਂ ਜਾਂ ਦਸਤਾਵੇਜ਼ਾਂ ਵਿੱਚ ਐਂਡਪੁਆਇੰਟ, ਕੁੰਜੀਆਂ, ਟੋਕਨ ਜਾਂ ਕਨੈਕਸ਼ਨ ਸਤਰਾਂ ਹਾਰਡਕੋਡ ਨਾ ਕਰੋ।
2. **ਨੂੰ ਨਾ ਛੇੜੋ `translations/` ਜਾਂ `translated_images/`.** ਇਹ ਆਪਣੇ-ਆਪ ਬਣਾਏ ਜਾਂਦੇ ਹਨ
   ਅਨੁਵਾਦ GitHub Action ਵੱਲੋਂ। ਇਨ੍ਹਾਂ ਨੂੰ ਕਦੇ ਵੀ ਹੱਥੀਂ ਸੋਧੋ ਨਾ; ਸਰੋਤ ਵਿੱਚ ਤਬਦੀਲੀਆਂ ਸਿਰਫ਼ ਸਭ ਤੋਂ ਉੱਪਰਲੇ ਪੱਧਰ ਦੀਆਂ ਪਾਠ-ਸਮੱਗਰੀ ਵਾਲੀਆਂ
   ਫ਼ਾਈਲਾਂ ਵਿੱਚ ਕਰੋ।
3. **ਬਰਤਰਫ਼ ਕੀਤੇ ਮਾਡਲ ਨਹੀਂ.** ਵਰਤੋ **`gpt-5.1`** ਚੈਟ/ਮੁਲਾਂਕਣ ਲਈ ਅਤੇ **`gpt-5-codex`** ਕੋਡਿੰਗ ਲਈ।
   ਨਾ **ਕਰੋ** ਸ਼ਾਮਲ `gpt-4o`, `gpt-4.1`ਜਾਂ ਕੋਈ ਵੀ ਬਰਤਰਫ਼ ਕੀਤਾ ਮਾਡਲ, ਅਤੇ *GitHub Models*
   (30 ਜੁਲਾਈ, 2026 ਨੂੰ ਬਰਤਰਫ਼ ਕੀਤੇ ਗਏ) — ਸਾਰੇ ਮਾਡਲ Microsoft Foundry ਰਾਹੀਂ ਉਪਲਬਧ ਕਰਵਾਏ ਜਾਂਦੇ ਹਨ। ਮਾਡਲ ਇਸ ਮੁਤਾਬਕ ਬਰਤਰਫ਼ ਹੁੰਦੇ ਹਨ
   [Learn ਦੇ ਪ੍ਰਕਾਸ਼ਿਤ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10 ਦਸੰਬਰ, 2026 ਤੱਕ, `gpt-5-codex` 17 ਮਾਰਚ, 2027 ਨੂੰ ਬਰਤਰਫ਼ ਹੁੰਦਾ ਹੈ ਅਤੇ `gpt-5.1` 13 ਜੁਲਾਈ, 2027 ਨੂੰ। ਹਫ਼ਤਾਵਾਰੀ
   `check_model_lifecycle.py` ਰਨ 180 ਦਿਨ ਪਹਿਲਾਂ ਚੇਤਾਵਨੀ ਦਿੰਦਾ ਹੈ ਅਤੇ 60 ਦਿਨ ਪਹਿਲਾਂ ਅਸਫਲ ਹੋ ਜਾਂਦਾ ਹੈ। ਅਜਿਹਾ ਹੋਣ 'ਤੇ, ਬਦਲਵਾਂ ਲਾਗੂ ਕਰੋ, ਡਿਫ਼ਾਲਟ ਬਦਲੋ,
   ਫ਼ਾਈਲਾਂ ਬਦਲੋ, `.env.example` ਅਤੇ ਦਸਤਾਵੇਜ਼ਾਂ ਨੂੰ ਇਕੱਠੇ ਅੱਪਡੇਟ ਕਰੋ, ਅਤੇ ਮਰਜ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ `azure.yaml` ਪਾਠਾਂ ਦੀਆਂ ਲਾਈਵ ਜਾਂਚਾਂ
   ਦੁਹਰਾਓ।
4. **ਮੌਜੂਦਾ SDK ਇੰਟਰਫ਼ੇਸ ਵਰਤੋ.** ਸੈਂਪਲ Agent Framework ਦੇ ਕੰਪੋਨੈਂਟ ਪੈਕੇਜਾਂ ਨੂੰ ਟਾਰਗੇਟ ਕਰਦੇ ਹਨ, ਜਿਨ੍ਹਾਂ ਦੇ ਵਰਜਨ `requirements.txt`
   ਵਿੱਚ ਨਿਰਧਾਰਤ ਹਨ `FoundryChatClient` ਦੇ ਨਾਲ ਅਤੇ **Responses API**. ਪੁਰਾਣੇ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ਤਰੀਕਿਆਂ ਨੂੰ ਮੁੜ ਸ਼ਾਮਲ ਨਾ ਕਰੋ।
5. **ਸ਼ਬਦਾਵਲੀ ਨੂੰ ਮੌਜੂਦਾ ਰੱਖੋ**: *Microsoft Foundry* ("Azure AI Foundry" ਨਹੀਂ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *ਤੁਹਾਡੇ ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ (BYO AKS, ਪੂਰਵਦਰਸ਼ਨ)*.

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

ਚਲਾਓ [README ਵਿੱਚ ਦਿੱਤੀਆਂ ਜਾਂਚ ਕਮਾਂਡਾਂ](./README.md#validate-the-samples).
ਹਰੇਕ Python ਕੰਟਰੈਕਟ ਸੂਟ ਨੂੰ ਉਸਦੇ ਆਪਣੇ `requirements.txt`.

- **ਸਥਿਰ ਜਾਂਚ (ਕਮਿਟ ਤੋਂ ਪਹਿਲਾਂ ਪਾਸ ਹੋਣੀ ਲਾਜ਼ਮੀ ਹੈ):** ਹਰ ਨਮੂਨੇ ਨੂੰ ਬਾਈਟ-ਕੰਪਾਇਲ ਕਰੋ।
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell ਵਿੱਚ:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown ਲਿੰਕ:** CI lychee ਨਾਲ ਸਾਰੇ ਸਰੋਤ Markdown ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ। ਸਥਾਨਕ ਐਂਕਰਾਂ ਦੀ ਔਫਲਾਈਨ ਜਾਂਚ ਕਰੋ
  ਅਤੇ ਜਨਤਕ ਲਿੰਕਾਂ ਦੀ ਜਾਂਚ ਕਰੋ `.github/lychee.toml`.
- **ਔਫਲਾਈਨ ਕਾਂਟ੍ਰੈਕਟ ਟੈਸਟ:** `tests/test_repository_contracts.py` ਬਿਲਡ ਨੂੰ ਫੇਲ ਕਰਦੇ ਹਨ ਜਦੋਂ ਕੋਈ azd
  `azure.yaml` ਕਿਸੇ ਗੁੰਮ ਪ੍ਰੋਜੈਕਟ, ਐਂਟਰੀ ਪੁਆਇੰਟ ਜਾਂ Dockerfile ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਦਾ ਹੈ, ਜਾਂ ਅਜਿਹਾ ਵੇਰੀਏਬਲ ਪੜ੍ਹਦਾ ਹੈ ਜਿਸਨੂੰ ਕੋਈ README ਜਾਂ
  `.env.example` ਦਸਤਾਵੇਜ਼ਬੱਧ ਨਹੀਂ ਕਰਦਾ, ਜਾਂ ਜਦੋਂ CI ਮੈਟ੍ਰਿਕਸ ਵਿੱਚ ਕੋਈ ਟੈਸਟ ਸੂਟ ਗੁੰਮ ਹੁੰਦਾ ਹੈ। ਇਹ ਸਰੋਤਾਂ ਵਿੱਚ
  ਰਿਟਾਇਰ ਕੀਤੇ ਮਾਡਲਾਂ, ਪੁਰਾਣੇ ਕਲਾਇੰਟਾਂ, GitHub Models ਐਂਡਪੌਇੰਟਾਂ ਅਤੇ ਸਰਗਰਮ ਪਛਾਣ-ਸੂਚਕਾਂ ਜਾਂ ਰਾਜ਼ਾਂ ਦੀ ਵੀ ਜਾਂਚ ਕਰਦੇ ਹਨ। ਇਸਦੇ
  ਸੁਨੇਹੇ ਫ਼ਾਈਲ ਅਤੇ ਨਿਯਮ ਦਾ ਨਾਮ ਦਿੰਦੇ ਹਨ, ਪਰ ਮੇਲ ਖਾਧਾ ਮੁੱਲ ਕਦੇ ਨਹੀਂ।
- **azd ਪਰਿਭਾਸ਼ਾਵਾਂ ਅਤੇ ਦਸਤਾਵੇਜ਼ਬੱਧ ਕਮਾਂਡਾਂ:** ਇਹ `manifests` CI ਜੌਬ azd ਐਕਸਟੈਂਸ਼ਨਾਂ ਇੰਸਟਾਲ ਕਰਦਾ ਹੈ ਜੋ ਸੂਚੀਬੱਧ ਹਨ
  ਵਿੱਚ `.github/azd-extensions.txt`, ਚਲਾਉਂਦਾ ਹੈ `azd ai agent doctor --local-only` ਹਰ `azure.yaml` ਜਿਸਨੂੰ ਇਹ
  ਲੱਭਦਾ ਹੈ, ਅਤੇ ਚਲਾਉਂਦਾ ਹੈ `python .github/scripts/check_azd_docs.py`, ਜੋ Markdown ਉਦਾਹਰਨਾਂ ਅਤੇ
  GitHub Actions `run:` ਬਲਾਕਾਂ ਵਿੱਚ `azd` ਉਹ ਕਮਾਂਡਾਂ, ਸਬਕਮਾਂਡਾਂ ਅਤੇ ਫਲੈਗ ਜੋ ਇੰਸਟਾਲ ਕੀਤੇ
  CLI ਵਿੱਚ ਮੌਜੂਦ ਨਹੀਂ ਹਨ। ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਵਿੱਚ ਪਿਨ ਕੀਤੇ azd ਅਤੇ
  ਐਕਸਟੈਂਸ਼ਨ ਵਰਜਨਾਂ ਦੀ ਵਰਤੋਂ ਹੁੰਦੀ ਹੈ; ਹਫ਼ਤਾਵਾਰੀ ਸ਼ਡਿਊਲ ਨਵੀਨਤਮ ਰਿਲੀਜ਼ ਵੀ ਚਲਾਉਂਦਾ ਹੈ (`azd ext install
  microsoft.foundry`)ਜਾਣ-ਬੁੱਝ ਕੇ ਦਿੱਤੀ ਪੁਰਾਣੀ ਕਮਾਂਡ ਦੀ ਉਦਾਹਰਨ ਨੂੰ ਛੋਟ ਦੇਣ ਲਈ ਇਸਨੂੰ
  `docs-check: skip` ਕੋਡ ਬਲਾਕ ਤੋਂ ਪਹਿਲਾਂ ਵਾਲੀ ਲਾਈਨ 'ਤੇ ਰੱਖੋ।
  ਸਥਾਨਕ ਤੌਰ 'ਤੇ, ਉਹੀ ਐਕਸਟੈਂਸ਼ਨਾਂ ਇੰਸਟਾਲ ਕਰੋ, ਫਿਰ ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ ਸਕ੍ਰਿਪਟ ਚਲਾਓ।
- **ਮਾਡਲ ਜੀਵਨ-ਚੱਕਰ:** ਹਫ਼ਤਾਵਾਰੀ ਸ਼ਡਿਊਲ ਅਤੇ ਹੱਥੀਂ ਚਲਾਏ ਜਾਣ ਵਾਲੇ ਰਨ ਵਿੱਚ (ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਵਿੱਚ ਨਹੀਂ, ਕਿਉਂਕਿ ਇਹ
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ਹਰ ਮਾਡਲ ਨਾਮ ਲੱਭਦਾ ਹੈ ਜੋ
  ਸਰੋਤਾਂ ਵਿੱਚ ਵਰਤਿਆ ਗਿਆ ਹੈ ਅਤੇ ਇਸਦੀ ਤੁਲਨਾ Learn ਦੇ ਰਿਟਾਇਰਮੈਂਟ ਸ਼ਡਿਊਲ ਨਾਲ ਕਰਦਾ ਹੈ। ਇਹ ਰਿਟਾਇਰਮੈਂਟ ਤੋਂ 180 ਦਿਨ ਪਹਿਲਾਂ ਚੇਤਾਵਨੀ ਦਿੰਦਾ ਹੈ ਅਤੇ ਫੇਲ ਕਰਦਾ ਹੈ
  60 ਦਿਨ ਪਹਿਲਾਂ, ਜਾਂ ਮਾਡਲ ਰਿਟਾਇਰ ਹੋਣ 'ਤੇ। ਕੋਰਸ ਵੱਲੋਂ ਮਨਾਹੀ ਕੀਤੇ ਮਾਡਲਾਂ ਨੂੰ ਅਣਡਿੱਠਾ ਕੀਤਾ ਜਾਂਦਾ ਹੈ।
- **ਸਮੋਕ ਟੈਸਟ:** `.github/workflows/smoke-test-hosted-agent.yml` ਕਿਸੇ ਮੌਜੂਦਾ ਹੋਸਟ ਕੀਤੀ ਸੇਵਾ ਨੂੰ ਸੱਦ ਸਕਦਾ ਹੈ,
  ਡਿਫ਼ਾਲਟ ਪ੍ਰੌਮਪਟ, ਜਾਂ managed harness ਡਿਪਲੌਇਮੈਂਟ ਨੂੰ (`workflow_dispatch` ਉੱਤੇ `main`, OIDC).
  PR ਜਾਂਚਾਂ ਲਈ Azure ਪ੍ਰਮਾਣ-ਪੱਤਰਾਂ ਜਾਂ ਡਿਪਲੌਇਮੈਂਟਾਂ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ। AKS ਹੋਸਟਿੰਗ ਪਾਠ
  (ਪਾਠ 8) ਸਿਰਫ਼ ਔਫਲਾਈਨ ਕਵਰ ਕੀਤਾ ਜਾਂਦਾ ਹੈ: ਯੂਨਿਟ ਟੈਸਟ ਅਤੇ `azd ai agent doctor --local-only`.

CI ਆਪਣੇ ਆਪ ਖੋਜ ਲੈਂਦਾ ਹੈ `.py` ਫਾਈਲਾਂ ਅਤੇ `azure.yaml` ਪਰਿਭਾਸ਼ਾਵਾਂ, ਇਸ ਲਈ ਨਵੇਂ ਨਮੂਨੇ ਸੋਧ ਕੀਤੇ ਬਿਨਾਂ ਸ਼ਾਮਲ ਹੋ ਜਾਂਦੇ ਹਨ
ਵਰਕਫਲੋ। ਇੱਕ ਨਵਾਂ ਟੈਸਟ ਸੂਟ (ਇੱਕ `tests/` ਫੋਲਡਰ ਦੇ ਕੋਲ ਇੱਕ `requirements.txt`) ਨੂੰ ਮੈਟ੍ਰਿਕਸ ਵਿੱਚ ਇੱਕ ਐਂਟਰੀ ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ
`python-samples` ਮੈਟ੍ਰਿਕਸ; ਕਾਂਟ੍ਰੈਕਟ ਟੈਸਟ ਇਸ ਨੂੰ ਜੋੜੇ ਜਾਣ ਤੱਕ ਫੇਲ੍ਹ ਰਹਿੰਦਾ ਹੈ। ਉਸ ਕੋਡ ਨੂੰ ਕਮਿਟ ਨਾ ਕਰੋ ਜੋ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ
`py_compile`.

## Commit ਰੀਤੀਆਂ

- ਧਿਆਨ ਕੇਂਦਰਿਤ commits ਲਿਖੋ ਜਿਨ੍ਹਾਂ ਦੇ ਸੁਨੇਹੇ ਸਪਸ਼ਟ ਅਤੇ ਹੁਕਮਵਾਧਕ ਹੋਣ।
- agent-ਸਹਾਇਤ commits 'ਤੇ co-author trailer ਸ਼ਾਮਿਲ ਕਰੋ:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- ਤਿਆਰ ਕੀਤੀਆਂ caches, virtual environments, ਜਾਂ `.env` ਫਾਈਲਾਂ (ਸਭ git-ignored) commit ਨਾ ਕਰੋ।

## ਖਾਸ ਬਦਲਾਅ ਕਿੱਥੇ ਕਰਨੇ ਹਨ

| ਬਦਲਾਅ | ਟਿਕਾਣਾ |
|--------|----------|
| ਕੋਰਸ ਦਾ ਵਰਣਨ / ਪਾਠ-ਲਿਖਤ | `lesson-*/README.md` (ਸਿਰਫ਼ ਸਰੋਤ — ਕਦੇ ਵੀ ਨਹੀਂ `translations/`) |
| ਚਲਾਉਣਯੋਗ ਕੋਡ | `lesson-*/**.py`, `setup_vector_store.py` |
| ਨਿਰਭਰਤਾਵਾਂ | `requirements.txt` ਫ਼ਾਈਲਾਂ (ਵਰਜਨਾਂ ਨੂੰ ਨਿਸ਼ਚਿਤ ਰੱਖੋ)। Dependabot ਹਫ਼ਤਾਵਾਰੀ ਸਮੂਹਬੱਧ ਅੱਪਡੇਟ ਖੋਲ੍ਹਦਾ ਹੈ; ਉਹਨਾਂ ਨੂੰ ਸਿਰਫ਼ ਤਦੋਂ ਮਰਜ ਕਰੋ ਜਦੋਂ ਕੋਰਸ ਦੀ ਵੈਲੀਡੇਸ਼ਨ ਵਰਕਫ਼ਲੋ ਪਾਸ ਹੋਵੇ |
| ਵਾਤਾਵਰਣ ਵੇਰੀਏਬਲ ਦਸਤਾਵੇਜ਼ੀਕਰਨ | `.env.example`, ਪਾਠ-ਪੱਧਰੀ `.env.example` |
| CI / ਸਥਿਰ ਜਾਂਚ-ਦਰਵਾਜ਼ਾ | `.github/workflows/` |
| AI ਸਹਾਇਕਾਂ ਲਈ ਕੋਰਸ ਹੁਨਰ | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->