# AGENTS.md

AI ಕೋಡಿಂಗ್ ಏಜೆಂಟ್‌ಗಳಿಗೆ ಮಾರ್ಗದರ್ಶನ (ಮತ್ತು ಮಾನವ ಕೊಡುಗೆದಾರರಿಗೆ) ಈ ರೆಪೊಸಿಟರಿಯಲ್ಲಿ ಕೆಲಸ ಮಾಡುತ್ತಿರುವ
ಇಲ್ಲಿ ಬದಲಾವಣೆಗಳನ್ನು ಮಾಡುತ್ತಿರುವ ಸ್ವಯಂಚಾಲಿತ ಏಜೆಂಟ್ ಆಗಿದ್ದರೆ, ಮೊದಲು ಈ ಫೈಲ್ ಓದಿ ಮತ್ತು ಅದರ ಸೂಚನೆಗಳನ್ನು ಅನುಸರಿಸಿ.

## ಈ ರೆಪೊಸಿಟರಿ ಏನು

**AI ಏಜೆಂಟ್‌ಗಳನ್ನು ಶೂನ್ಯದಿಂದ ಉತ್ಪಾದನೆಯವರೆಗೆ ನಿರ್ಮಿಸುವುದು** Microsoft ಕಲಿಕಾ ಕೋರ್ಸ್ ಆಗಿದೆ. ಇದು ಡೆವಲಪರ್‌ಗಳಿಗೆ
AI ಏಜೆಂಟ್‌ಗಳನ್ನು ವಿನ್ಯಾಸಗೊಳಿಸುವುದು, ನಿರ್ಮಿಸುವುದು, ಮೌಲ್ಯಮಾಪನ ಮಾಡುವುದು, ನಿಯೋಜಿಸುವುದು ಮತ್ತು ನಿರ್ವಹಿಸುವುದನ್ನು ಕಲಿಸುತ್ತದೆ **Microsoft Foundry** ಅನ್ನು ಬಳಸಿಕೊಂಡು
**Microsoft Agent Framework (MAF)**. ವಿಷಯವು ಪಾಠಗಳ ಸರಣಿಯಾಗಿ ಜೋಡಿಸಲಾಗಿದೆ; ಪ್ರತಿಯೊಂದರಲ್ಲೂ
`README.md` ಮತ್ತು ಚಲಾಯಿಸಬಹುದಾದ Python ಮಾದರಿಗಳಿವೆ.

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

ಮೂಲ ಡಾಕ್ಯುಮೆಂಟ್‌ಗಳು: `README.md` (ಇಲ್ಲಿಂದ ಪ್ರಾರಂಭಿಸಿ), `MIGRATION-GUIDE.md` (SDK ವಲಸೆಯ ವಿವರಗಳು), `CHANGELOG.md`.

## ಸುವರ್ಣ ನಿಯಮಗಳು

1. **ರಹಸ್ಯಗಳನ್ನು ಎಂದಿಗೂ ಕಮಿಟ್ ಮಾಡಬೇಡಿ.** ಕೇವಲ `*.env.example` ಫೈಲ್‌ಗಳನ್ನು ಮಾತ್ರ ಟ್ರ್ಯಾಕ್ ಮಾಡಲಾಗುತ್ತದೆ; ನಿಜವಾದ `.env` ಫೈಲ್‌ಗಳನ್ನು
   git-ignored ಮಾಡಲಾಗಿದೆ. ಮಾದರಿಗಳು ಅಥವಾ ಡಾಕ್ಯುಮೆಂಟ್‌ಗಳಲ್ಲಿ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು, ಕೀಗಳು, ಟೋಕನ್‌ಗಳು ಅಥವಾ ಸಂಪರ್ಕ ಸ್ಟ್ರಿಂಗ್‌ಗಳನ್ನು ಹಾರ್ಡ್‌ಕೋಡ್ ಮಾಡಬೇಡಿ.
2. **ಇವುಗಳನ್ನು ಮುಟ್ಟಬೇಡಿ `translations/` ಅಥವಾ `translated_images/`.** ಇವುಗಳನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ರಚಿಸಲಾಗುತ್ತದೆ
   ಅನುವಾದ GitHub Action ಮೂಲಕ. ಇವುಗಳನ್ನು ಕೈಯಾರೆ ಸಂಪಾದಿಸಬೇಡಿ; ಮೂಲ ಬದಲಾವಣೆಗಳನ್ನು ಉನ್ನತ ಮಟ್ಟದ ಪಾಠದ
   ಫೈಲ್‌ಗಳಲ್ಲಿ ಮಾತ್ರ ಮಾಡಿ.
3. **ಹಳೆಯದಾದ ಮಾದರಿಗಳಿಲ್ಲ.** ಇದನ್ನು ಬಳಸಿ **`gpt-5.1`** ಚಾಟ್‌ಗಾಗಿ/ಮೌಲ್ಯಮಾಪನ ಮತ್ತು **`gpt-5-codex`** ಕೋಡಿಂಗ್‌ಗಾಗಿ.
   ಯಾವುದೇ **ಹಳೆಯದಾದ** ಮಾದರಿಗಳನ್ನು ಪರಿಚಯಿಸಬೇಡಿ `gpt-4o`, `gpt-4.1`, ಅಥವಾ ನಿವೃತ್ತಿಗೊಂಡ ಯಾವುದೇ ಮಾದರಿಯನ್ನು ಬಳಸಬೇಡಿ; ಹಾಗೆಯೇ *GitHub Models*
   (ಜುಲೈ 30, 2026ರಂದು ನಿವೃತ್ತಿಗೊಂಡಿತು) — ಎಲ್ಲಾ ಮಾದರಿಗಳನ್ನು Microsoft Foundry ಮೂಲಕ ಒದಗಿಸಲಾಗುತ್ತದೆ. ಮಾದರಿಗಳು
   [Learn ಪ್ರಕಟಿಸಿದ ವೇಳಾಪಟ್ಟಿಯ ಪ್ರಕಾರ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   ಡಿಸೆಂಬರ್ 10, 2026ರ ಸ್ಥಿತಿಗೆ, `gpt-5-codex` ಮಾರ್ಚ್ 17, 2027ರಂದು ನಿವೃತ್ತಿಯಾಗುತ್ತದೆ ಮತ್ತು `gpt-5.1` ಜುಲೈ 13, 2027ರಂದು ನಿವೃತ್ತಿಯಾಗುತ್ತದೆ. ವಾರದ
   `check_model_lifecycle.py` ರನ್ 180 ದಿನಗಳ ಮುಂಚಿತವಾಗಿ ಎಚ್ಚರಿಸುತ್ತದೆ ಮತ್ತು 60 ದಿನಗಳ ಮುಂಚಿತವಾಗಿ ವಿಫಲವಾಗುತ್ತದೆ. ಹೀಗೆ ಸಂಭವಿಸಿದಾಗ,
   ಬದಲಿಯನ್ನು ನಿಯೋಜಿಸಿ, ಡೀಫಾಲ್ಟ್‌ಗಳನ್ನು ಬದಲಾಯಿಸಿ, `.env.example` ಫೈಲ್‌ಗಳನ್ನು, `azure.yaml` ಮತ್ತು ಡಾಕ್ಯುಮೆಂಟ್‌ಗಳನ್ನು ಒಟ್ಟಿಗೆ ನವೀಕರಿಸಿ, ವಿಲೀನಗೊಳಿಸುವ ಮೊದಲು
   ಪಾಠಗಳ ಲೈವ್ ಪರಿಶೀಲನೆಗಳನ್ನು ಮರುಚಾಲನೆ ಮಾಡಿ.
4. **ಪ್ರಸ್ತುತ SDK ಮೇಲ್ಮೈಯನ್ನು ಬಳಸಿ.** ಮಾದರಿಗಳು ಇದರಲ್ಲಿ ಪಿನ್ ಮಾಡಿರುವ Agent Framework ಘಟಕ ಪ್ಯಾಕೇಜ್‌ಗಳನ್ನು ಗುರಿಯಾಗಿರಿಸಿಕೊಳ್ಳುತ್ತವೆ `requirements.txt`
   ಇದರೊಂದಿಗೆ `FoundryChatClient` ಮತ್ತು **Responses API**. ಹಳೆಯ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ಪ್ಯಾಟರ್ನ್‌ಗಳನ್ನು ಮರಳಿ ಪರಿಚಯಿಸಬೇಡಿ.
5. **ಪರಿಭಾಷೆಯನ್ನು ಪ್ರಸ್ತುತವಾಗಿರಿಸಿ**: *Microsoft Foundry* ("Azure AI Foundry" ಅಲ್ಲ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿ ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್ (ನಿಮ್ಮದೇ AKS ಬಳಸಿ, ಪೂರ್ವವೀಕ್ಷಣೆ)*.

## ಸೆಟಪ್

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

ಅವಶ್ಯಕತೆಗಳು: **Python 3.12+**, ಇದು **Azure CLI**, ಮತ್ತು ಪ್ರವೇಶ **Microsoft Foundry** ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ
ನಿಯೋಜಿಸಲಾದ GPT-5-ಸರಣಿಯ ಮಾದರಿಯೊಂದಿಗೆ. ಪ್ರತಿಯೊಂದು ಪಾಠದ README ತನ್ನದೇ ಆದ ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು ಮತ್ತು ಅಗತ್ಯವಿರುವ ಪರಿಸರ ವೇರಿಯಬಲ್‌ಗಳನ್ನು ಪಟ್ಟಿ ಮಾಡುತ್ತದೆ
ಅದಕ್ಕೆ ಬೇಕಾಗುವ (ಪಾಠದ ಮಟ್ಟದ `.env.example` ಇದ್ದರೆ ನೋಡಿ).

## ಮಾದರಿಗಳನ್ನು ಚಲಾಯಿಸುವುದು

ಹೆಚ್ಚಿನ lesson-2 ಮಾದರಿಗಳು ಸ್ಥಳೀಯ **DevUI** ನಿರ್ದಿಷ್ಟ ಪೋರ್ಟ್‌ನಲ್ಲಿ ಪ್ರಾರಂಭಿಸುತ್ತವೆ (ಉದಾಹರಣೆಗೆ 8090–8096); lesson 7ರ A2A
ಸರ್ವರ್ ಪೋರ್ಟ್ 9000ರಲ್ಲಿ ಆಲಿಸುತ್ತದೆ. ನಿಖರವಾದ ಆಜ್ಞೆಗಾಗಿ ಪ್ರತಿ ಮಾದರಿಯ ಡಾಕ್‌ಸ್ಟ್ರಿಂಗ್/README ಮತ್ತು ಪೋರ್ಟ್ ಪರಿಶೀಲಿಸಿ
ಮತ್ತು ಪೋರ್ಟ್. ಮಾದರಿಗಳು ಲೈವ್ Foundry ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳನ್ನು ಕರೆಯುವುದರಿಂದ, ಅವುಗಳಿಗೆ ಮಾನ್ಯವಾದ `.env` ಮತ್ತು `az login`.

## ಬದಲಾವಣೆಗಳನ್ನು ಮೌಲ್ಯೀಕರಿಸುವುದು

ಬಳಸಿ [READMEಯಲ್ಲಿನ ಮೌಲ್ಯೀಕರಣ ಆಜ್ಞೆಗಳು](./README.md#validate-the-samples).
ಪ್ರತಿಯೊಂದು Python ಕಾಂಟ್ರಾಕ್ಟ್ ಟೆಸ್ಟ್ ಸೂಟ್ ಅನ್ನು ಅದರದೇ ಪರಿಸರದಲ್ಲಿ ಚಲಾಯಿಸಿ `requirements.txt`.

- **ಸ್ಥಿರ ಪರಿಶೀಲನೆ (ಕಮಿಟ್ ಮಾಡುವ ಮೊದಲು ಯಶಸ್ವಿಯಾಗಿರಬೇಕು):** ಪ್ರತಿಯೊಂದು ಮಾದರಿಯನ್ನು ಬೈಟ್-ಕಂಪೈಲ್ ಮಾಡಿ.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell‌ನಲ್ಲಿ:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown ಲಿಂಕ್‌ಗಳು:** CI ಎಲ್ಲಾ ಮೂಲ Markdown ಅನ್ನು lychee ಬಳಸಿ ಪರಿಶೀಲಿಸುತ್ತದೆ. ಸ್ಥಳೀಯ ಆಂಕರ್‌ಗಳನ್ನು ಆಫ್‌ಲೈನ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ
  ಮತ್ತು ಸಾರ್ವಜನಿಕ ಲಿಂಕ್‌ಗಳನ್ನು `.github/lychee.toml`.
- **ಆಫ್‌ಲೈನ್ ಕಾಂಟ್ರಾಕ್ಟ್ ಪರೀಕ್ಷೆಗಳು:** `tests/test_repository_contracts.py` azd
  `azure.yaml` ತಪ್ಪಾದ ಪ್ರಾಜೆಕ್ಟ್, ಎಂಟ್ರಿ ಪಾಯಿಂಟ್ ಅಥವಾ Dockerfile ಅನ್ನು ಸೂಚಿಸಿದಾಗ, READMEಯಲ್ಲಿ ವಿವರಿಸದ ವೇರಿಯಬಲ್ ಅನ್ನು ಓದಿದಾಗ ಅಥವಾ
  `.env.example` CI ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ನಲ್ಲಿ ಟೆಸ್ಟ್ ಸೂಟ್ ಇಲ್ಲದಿದ್ದಾಗ, ಬಿಲ್ಡ್ ವಿಫಲಗೊಳ್ಳುತ್ತದೆ. ಇದು ಮೂಲಗಳಲ್ಲಿ
  ನಿವೃತ್ತಿಗೊಂಡ ಮಾದರಿಗಳು, ಲೆಗಸಿ ಕ್ಲೈಂಟ್‌ಗಳು, GitHub Models ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು ಮತ್ತು ಲೈವ್ ಐಡೆಂಟಿಫೈಯರ್‌ಗಳು ಅಥವಾ ರಹಸ್ಯಗಳನ್ನೂ ಹುಡುಕುತ್ತದೆ. ಇದರ
  ಸಂದೇಶಗಳು ಫೈಲ್ ಮತ್ತು ನಿಯಮವನ್ನು ಹೆಸರಿಸುತ್ತವೆ; ಹೊಂದಿಕೆಯಾದ ಮೌಲ್ಯವನ್ನು ಎಂದಿಗೂ ತೋರಿಸುವುದಿಲ್ಲ.
- **azd ವ್ಯಾಖ್ಯಾನಗಳು ಮತ್ತು ಡಾಕ್ಯುಮೆಂಟ್ ಮಾಡಲಾದ ಆಜ್ಞೆಗಳು:** ಇದನ್ನು `manifests` CI ಜಾಬ್‌ನಲ್ಲಿ ಪಟ್ಟಿ ಮಾಡಲಾದ azd ವಿಸ್ತರಣೆಗಳನ್ನು ಸ್ಥಾಪಿಸಲಾಗುತ್ತದೆ
  ಇದರಲ್ಲಿ `.github/azd-extensions.txt`ಚಲಾಯಿಸುತ್ತದೆ `azd ai agent doctor --local-only` ಪ್ರತಿಯೊಂದು `azure.yaml` ಅದು ಕಂಡುಕೊಳ್ಳುವಲ್ಲಿ
  ಮತ್ತು ಚಲಾಯಿಸುತ್ತದೆ `python .github/scripts/check_azd_docs.py`, ಇದು Markdown ಉದಾಹರಣೆಗಳು ಮತ್ತು
  GitHub Actions `run:` ನಲ್ಲಿರುವ `azd` ಸ್ಥಾಪಿಸಲಾದ CLIಯಲ್ಲಿ ಇಲ್ಲದ ಆಜ್ಞೆಗಳು, ಉಪಆಜ್ಞೆಗಳು ಮತ್ತು ಫ್ಲ್ಯಾಗ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ
  ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್‌ಗಳು ಪಿನ್ ಮಾಡಲಾದ azd ಮತ್ತು
  ವಿಸ್ತರಣೆ ಆವೃತ್ತಿಗಳನ್ನು ಬಳಸುತ್ತವೆ; ವಾರದ ವೇಳಾಪಟ್ಟಿಯು ಇತ್ತೀಚಿನ ಬಿಡುಗಡೆಯನ್ನೂ ಚಲಾಯಿಸುತ್ತದೆ (`azd ext install
  microsoft.foundry`), ಆದ್ದರಿಂದ ಅಪ್‌ಸ್ಟ್ರೀಮ್ ಬದಲಾವಣೆ ಕಲಿಯುವವರನ್ನು ತಲುಪುವ ಮೊದಲೇ ಅಲ್ಲಿ ಗೋಚರಿಸುತ್ತದೆ. ನಿವೃತ್ತಿಗೊಂಡ ಆಜ್ಞೆಯ ಉದ್ದೇಶಪೂರ್ವಕ ಉದಾಹರಣೆಯನ್ನು ವಿನಾಯಿತಿ ಮಾಡಲು, ಕೋಡ್ ಬ್ಲಾಕ್‌ಗೆ ಮುಂಚಿನ ಸಾಲಿನಲ್ಲಿ
  `docs-check: skip` ಇದನ್ನು ಇರಿಸಿ.
  ಸ್ಥಳೀಯವಾಗಿ, ಅದೇ ವಿಸ್ತರಣೆಗಳನ್ನು ಸ್ಥಾಪಿಸಿ; ನಂತರ ರೆಪೊಸಿಟರಿಯ ಮೂಲದಿಂದ ಸ್ಕ್ರಿಪ್ಟ್ ಚಲಾಯಿಸಿ.
- **ಮಾದರಿಗಳ ಜೀವನಚಕ್ರ:** ವಾರದ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ಕೈಯಾರೆ ಚಲಾಯಿಸುವಿಕೆಗಳಲ್ಲಿ (ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್‌ಗಳಲ್ಲಿ ಅಲ್ಲ; ಏಕೆಂದರೆ ಇದು
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ಮಾದರಿ ಹೆಸರುಗಳನ್ನು ಹುಡುಕುತ್ತದೆ
  ಮೂಲಗಳಲ್ಲಿ ಬಳಸಿರುವ ಪ್ರತಿಯೊಂದು ಮಾದರಿ ಹೆಸರನ್ನು ಕಂಡುಹಿಡಿದು, Learn‌ನ ನಿವೃತ್ತಿ ವೇಳಾಪಟ್ಟಿಯೊಂದಿಗೆ ಹೋಲಿಸುತ್ತದೆ. ನಿವೃತ್ತಿಗೆ 180 ದಿನಗಳ ಮೊದಲು ಎಚ್ಚರಿಸುತ್ತದೆ ಮತ್ತು
  60 ದಿನಗಳ ಮೊದಲು ಅಥವಾ ಮಾದರಿ ನಿವೃತ್ತಿಯಾದಾಗ ವಿಫಲಗೊಳ್ಳುತ್ತದೆ. ಕೋರ್ಸ್ ನಿಷೇಧಿಸಿರುವ ಮಾದರಿಗಳನ್ನು ನಿರ್ಲಕ್ಷಿಸಲಾಗುತ್ತದೆ.
- **ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆ:** `.github/workflows/smoke-test-hosted-agent.yml` ಈಗಾಗಲೇ ಇರುವ ಹೋಸ್ಟ್ ಮಾಡಲಾದ,
  ಡೀಫಾಲ್ಟ್ ಪ್ರಾಂಪ್ಟ್ ಅಥವಾ ನಿರ್ವಹಿತ ಹಾರ್ನೆಸ್ ನಿಯೋಜನೆಯನ್ನು ಕರೆಸಬಹುದು (`workflow_dispatch` ಇದರಲ್ಲಿ `main`, OIDC).
  PR ಪರಿಶೀಲನೆಗಳಿಗೆ Azure ರುಜುವಾತುಗಳು ಅಥವಾ ನಿಯೋಜನೆಗಳ ಅಗತ್ಯವಿಲ್ಲ. AKS ಹೋಸ್ಟಿಂಗ್ ಪಾಠ
  (ಪಾಠ 8) ಆಫ್‌ಲೈನ್‌ನಲ್ಲಷ್ಟೇ ಒಳಗೊಂಡಿದೆ: ಯೂನಿಟ್ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು `azd ai agent doctor --local-only`.

CI ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಪತ್ತೆಹಚ್ಚುತ್ತದೆ `.py` ಫೈಲ್‌ಗಳು ಮತ್ತು `azure.yaml` ವ್ಯಾಖ್ಯಾನಗಳನ್ನು; ಆದ್ದರಿಂದ ಹೊಸ ಮಾದರಿಗಳನ್ನು ಸೇರಿಸಲು
ವರ್ಕ್‌ಫ್ಲೋವನ್ನು ಸಂಪಾದಿಸುವ ಅಗತ್ಯವಿಲ್ಲ. ಹೊಸ ಟೆಸ್ಟ್ ಸೂಟ್‌ಗೆ (ಒಂದು `tests/` ಫೋಲ್ಡರ್‌ನ ಪಕ್ಕದಲ್ಲಿರುವ `requirements.txt`) ನಲ್ಲಿ ಒಂದು ನಮೂದು ಬೇಕು
`python-samples` ಮ್ಯಾಟ್ರಿಕ್ಸ್; ಅದನ್ನು ಸೇರಿಸುವವರೆಗೆ ಕಾಂಟ್ರಾಕ್ಟ್ ಪರೀಕ್ಷೆ ವಿಫಲಗೊಳ್ಳುತ್ತದೆ. ವಿಫಲವಾಗುವ ಕೋಡ್ ಅನ್ನು ಕಮಿಟ್ ಮಾಡಬೇಡಿ
`py_compile`.

## ಕಮಿಟ್ ಸಂಪ್ರದಾಯಗಳು

- ಸ್ಪಷ್ಟವಾದ, ಆಜ್ಞಾರ್ಥಕ ಸಂದೇಶಗಳೊಂದಿಗೆ ಕೇಂದ್ರೀಕೃತ ಕಮಿಟ್‌ಗಳನ್ನು ಬರೆಯಿರಿ.
- ಏಜೆಂಟ್‌ನ ನೆರವಿನಿಂದ ಮಾಡಿದ ಕಮಿಟ್‌ಗಳಲ್ಲಿ ಸಹ-ಲೇಖಕರ ಟ್ರೇಲರ್ ಸೇರಿಸಿ:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
ರಚಿಸಲಾದ ಕ್ಯಾಶ್‌ಗಳು, ವರ್ಚುವಲ್ ಪರಿಸರಗಳು ಅಥವಾ `.env` ಫೈಲ್‌ಗಳನ್ನು ಕಮಿಟ್ ಮಾಡಬೇಡಿ (ಎಲ್ಲವನ್ನೂ git-ignored ಮಾಡಲಾಗಿದೆ).

## ನಿರ್ದಿಷ್ಟ ಬದಲಾವಣೆಗಳನ್ನು ಎಲ್ಲಿ ಮಾಡಬೇಕು

| ಬದಲಾವಣೆ | ಸ್ಥಳ |
|--------|----------|
| ಕೋರ್ಸ್‌ನ ನಿರೂಪಣೆ / ಪಾಠದ ಪಠ್ಯ | `lesson-*/README.md` (ಮೂಲ ಮಾತ್ರ — ಎಂದಿಗೂ `translations/`) |
| ಚಲಾಯಿಸಬಹುದಾದ ಕೋಡ್ | `lesson-*/**.py`, `setup_vector_store.py` |
| ಅವಲಂಬನೆಗಳು | `requirements.txt` ಫೈಲ್‌ಗಳು (ಆವೃತ್ತಿಗಳನ್ನು ಪಿನ್ ಮಾಡಿಯೇ ಇರಿಸಿ). Dependabot ವಾರಕ್ಕೊಮ್ಮೆ ಗುಂಪುಗೊಳಿಸಿದ ನವೀಕರಣಗಳನ್ನು ತೆರೆಯುತ್ತದೆ; ಕೋರ್ಸ್ ಮೌಲ್ಯೀಕರಣ ವರ್ಕ್‌ಫ್ಲೋ ಯಶಸ್ವಿಯಾದಾಗ ಮಾತ್ರ ಅವುಗಳನ್ನು ವಿಲೀನಗೊಳಿಸಿ |
| ಪರಿಸರ ವೇರಿಯಬಲ್‌ಗಳ ಡಾಕ್ಯುಮೆಂಟೇಶನ್ | `.env.example`, ಪಾಠದ ಮಟ್ಟದ `.env.example` |
| CI / ಸ್ಥಿರ ಪರಿಶೀಲನೆ | `.github/workflows/` |
| AI ಸಹಾಯಕರಿಗಾಗಿ ಕೋರ್ಸ್ ಕೌಶಲ್ಯಗಳು | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->