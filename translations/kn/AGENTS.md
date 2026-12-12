# AGENTS.md

AI ಕೋಡಿಂಗ್ ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ ಮಾರ್ಗದರ್ಶನ (ಮತ್ತು ಮಾನವ ಕೊಡುಗೆದಾರರಿಗಾಗಿ) ಈ ರೆಪೊಸಿಟರಿಯಲ್ಲಿ ಕೆಲಸ ಮಾಡುತ್ತಿರುವ
ನೀವು ಇಲ್ಲಿ ಬದಲಾವಣೆಗಳನ್ನು ಮಾಡುತ್ತಿರುವ ಸ್ವಯಂಚಾಲಿತ ಏಜೆಂಟ್ ಆಗಿದ್ದರೆ, ಮೊದಲು ಈ ಫೈಲ್ ಅನ್ನು ಓದಿ ಮತ್ತು ಅದರ ಸೂಚನೆಗಳನ್ನು ಪಾಲಿಸಿ.

## ಈ ರೆಪೊಸಿಟರಿ ಏನು

**ಶೂನ್ಯದಿಂದ ಉತ್ಪಾದನೆಯವರೆಗೆ AI ಏಜೆಂಟ್‌ಗಳನ್ನು ನಿರ್ಮಿಸುವುದು** Microsoftನ ಕಲಿಕಾ ಕೋರ್ಸ್ ಆಗಿದೆ. ಇದು ಡೆವಲಪರ್‌ಗಳಿಗೆ
AI ಏಜೆಂಟ್‌ಗಳನ್ನು ವಿನ್ಯಾಸಗೊಳಿಸಲು, ನಿರ್ಮಿಸಲು, ಮೌಲ್ಯಮಾಪನ ಮಾಡಲು, ನಿಯೋಜಿಸಲು ಮತ್ತು ನಿರ್ವಹಿಸಲು **Microsoft Foundry** ನಲ್ಲಿ
**Microsoft Agent Framework (MAF)**. ವಿಷಯವು ಪಾಠಗಳ ಸರಣಿಯಾಗಿ ಸಂಘಟಿತವಾಗಿದೆ; ಪ್ರತಿಯೊಂದರಲ್ಲೂ
`README.md` ಮತ್ತು ಕಾರ್ಯಗತಗೊಳಿಸಬಹುದಾದ Python ಮಾದರಿಗಳಿವೆ.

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

1. **ರಹಸ್ಯಗಳನ್ನು ಎಂದಿಗೂ ಕಮಿಟ್ ಮಾಡಬೇಡಿ.** ಕೇವಲ `*.env.example` ಫೈಲ್‌ಗಳನ್ನು ಟ್ರ್ಯಾಕ್ ಮಾಡಲಾಗುತ್ತದೆ; ನಿಜವಾದ `.env` ಫೈಲ್‌ಗಳನ್ನು
   git ನಿರ್ಲಕ್ಷಿಸುತ್ತದೆ. ಮಾದರಿಗಳು ಅಥವಾ ಡಾಕ್ಯುಮೆಂಟ್‌ಗಳಲ್ಲಿ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು, ಕೀಗಳು, ಟೋಕನ್‌ಗಳು ಅಥವಾ ಸಂಪರ್ಕ ಸ್ಟ್ರಿಂಗ್‌ಗಳನ್ನು ಹಾರ್ಡ್‌ಕೋಡ್ ಮಾಡಬೇಡಿ.
2. **ಇವುಗಳನ್ನು ಬದಲಾಯಿಸಬೇಡಿ `translations/` ಅಥವಾ `translated_images/`.** ಇವುಗಳನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ರಚಿಸುವುದು
   ಅನುವಾದ GitHub Action. ಇವುಗಳನ್ನು ಎಂದಿಗೂ ಕೈಯಾರೆ ಸಂಪಾದಿಸಬೇಡಿ; ಮೂಲ ಬದಲಾವಣೆಗಳನ್ನು ಮೇಲ್ಮಟ್ಟದ ಪಾಠದ
   ಫೈಲ್‌ಗಳಲ್ಲಿ ಮಾತ್ರ ಮಾಡಿ.
3. **ಹಳೆಯದಾದ ಮಾದರಿಗಳನ್ನು ಬಳಸಬೇಡಿ.** ಬಳಸಿ **`gpt-5.1`** ಚಾಟ್‌ಗಾಗಿ/ಮತ್ತು ಮೌಲ್ಯಮಾಪನಕ್ಕಾಗಿ **`gpt-5-codex`** ಮತ್ತು ಕೋಡಿಂಗ್‌ಗಾಗಿ.
   ಪರಿಚಯಿಸಬೇಡಿ **ಹಳೆಯದಾದ** ಮಾದರಿಗಳನ್ನು `gpt-4o`, `gpt-4.1`ಅಥವಾ ನಿವೃತ್ತಿಗೊಳಿಸಲಾದ ಯಾವುದೇ ಮಾದರಿಯನ್ನು; ಹಾಗೆಯೇ ಬಳಸಬೇಡಿ *GitHub Models*
   (2026ರ ಜುಲೈ 30ರಂದು ನಿವೃತ್ತಿಗೊಳಿಸಲಾಯಿತು) — ಎಲ್ಲಾ ಮಾದರಿಗಳನ್ನು Microsoft Foundry ಮೂಲಕ ಒದಗಿಸಲಾಗುತ್ತದೆ. ಮಾದರಿಗಳು ನಿವೃತ್ತಿಯಾಗುವುದು
   [Learn ಪ್ರಕಟಿಸಿರುವ ವೇಳಾಪಟ್ಟಿಯ ಪ್ರಕಾರ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   2026ರ ಡಿಸೆಂಬರ್ 10ರಂತೆ, `gpt-5-codex` 2027ರ ಮಾರ್ಚ್ 17ರಂದು ನಿವೃತ್ತಿಯಾಗುತ್ತದೆ ಮತ್ತು `gpt-5.1` 2027ರ ಜುಲೈ 13ರಂದು. ವಾರದ
   `check_model_lifecycle.py` ರನ್ 180 ದಿನಗಳ ಮುಂಚಿತವಾಗಿ ಎಚ್ಚರಿಕೆ ನೀಡುತ್ತದೆ ಮತ್ತು 60 ದಿನಗಳ ಮುಂಚಿತವಾಗಿ ವಿಫಲವಾಗುತ್ತದೆ. ಹಾಗಾದಾಗ,
   ಪರ್ಯಾಯವನ್ನು ನಿಯೋಜಿಸಿ, ಡೀಫಾಲ್ಟ್‌ಗಳನ್ನು ಬದಲಾಯಿಸಿ, `.env.example` ಫೈಲ್‌ಗಳು, `azure.yaml` ಮತ್ತು ಡಾಕ್ಯುಮೆಂಟ್‌ಗಳನ್ನು ಒಟ್ಟಿಗೆ ನವೀಕರಿಸಿ; ವಿಲೀನಗೊಳಿಸುವ ಮೊದಲು
   ಪಾಠಗಳ ಲೈವ್ ಪರಿಶೀಲನೆಗಳನ್ನು ಮರುಮಾಡಿ.
4. **ಪ್ರಸ್ತುತ SDK ಇಂಟರ್ಫೇಸ್ ಬಳಸಿ.** ಮಾದರಿಗಳು ಇಲ್ಲಿ ಪಿನ್ ಮಾಡಿರುವ Agent Framework ಘಟಕ ಪ್ಯಾಕೇಜ್‌ಗಳನ್ನು ಗುರಿಯಾಗಿರಿಸಿವೆ `requirements.txt`
   ಇದರೊಂದಿಗೆ `FoundryChatClient` ಮತ್ತು **Responses API**. ಹಳೆಯ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ವಿನ್ಯಾಸಗಳನ್ನು ಮರುಪರಿಚಯಿಸಬೇಡಿ.
5. **ಪ್ರಸ್ತುತ ಪರಿಭಾಷೆಯನ್ನು ಉಳಿಸಿಕೊಳ್ಳಿ**: *Microsoft Foundry* (“Azure AI Foundry” ಅಲ್ಲ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *ನಿಮ್ಮದೇ AKS ಕ್ಲಸ್ಟರ್‌ನಲ್ಲಿರುವ hosted agent (ನಿಮ್ಮದೇ AKS, ಪೂರ್ವವೀಕ್ಷಣೆ)*.

## ಸೆಟಪ್

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

ಅವಶ್ಯಕತೆಗಳು: **Python 3.12+**, ಮತ್ತು **Azure CLI**, ಹಾಗೂ ಇದಕ್ಕೆ ಪ್ರವೇಶ **Microsoft Foundry** ಪ್ರಾಜೆಕ್ಟ್
ನಿಯೋಜಿಸಲಾದ GPT-5 ಸರಣಿಯ ಮಾದರಿಯೊಂದಿಗೆ. ಪ್ರತಿಯೊಂದು ಪಾಠದ README ತನ್ನದೇ ಆದ ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳನ್ನು ಮತ್ತು ಅಗತ್ಯವಿರುವ ಪರಿಸರ ಚರಗಳನ್ನು ಪಟ್ಟಿ ಮಾಡುತ್ತದೆ
ಅದಕ್ಕೆ ಅಗತ್ಯವಿರುವ (ಪಾಠದ ಮಟ್ಟದ `.env.example` ಲಭ್ಯವಿದ್ದರೆ).

## ಮಾದರಿಗಳನ್ನು ಚಲಾಯಿಸುವುದು

ಹೆಚ್ಚಿನ lesson-2 ಮಾದರಿಗಳು ಸ್ಥಳೀಯ **DevUI** ನಿಗದಿತ ಪೋರ್ಟ್‌ನಲ್ಲಿ (ಉದಾಹರಣೆಗೆ 8090–8096); lesson 7ರ A2A
ಸರ್ವರ್ ಪೋರ್ಟ್ 9000ರಲ್ಲಿ ಕೇಳುತ್ತದೆ. ನಿಖರವಾದ ಆಜ್ಞೆಗಾಗಿ ಪ್ರತಿಯೊಂದು ಮಾದರಿಯ ಡಾಕ್ಸ್‌ಸ್ಟ್ರಿಂಗ್/ಮತ್ತು ಪೋರ್ಟ್‌ಗಾಗಿ README ಪರಿಶೀಲಿಸಿ
ಮತ್ತು ಪೋರ್ಟ್. ಮಾದರಿಗಳು ಲೈವ್ Foundry ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳನ್ನು ಕರೆಯುವುದರಿಂದ, ಅವುಗಳಿಗೆ ಮಾನ್ಯವಾದ `.env` ಮತ್ತು ಅಗತ್ಯವಿದೆ `az login`.

## ಬದಲಾವಣೆಗಳನ್ನು ಮೌಲ್ಯೀಕರಿಸುವುದು

ಬಳಸಿ [READMEಯಲ್ಲಿನ ಮೌಲ್ಯೀಕರಣ ಆಜ್ಞೆಗಳು](./README.md#validate-the-samples).
ಪ್ರತಿಯೊಂದು Python ಒಪ್ಪಂದ ಪರೀಕ್ಷಾ ಸೂಟ್ ಅನ್ನು ಅದರದೇ ಪರಿಸರದಲ್ಲಿ ಚಲಾಯಿಸಿ `requirements.txt`.

- **ಸ್ಥಿರ ಪರಿಶೀಲನೆ (ಕಮಿಟ್ ಮಾಡುವ ಮೊದಲು ಯಶಸ್ವಿಯಾಗಿರಬೇಕು):** ಪ್ರತಿಯೊಂದು ಮಾದರಿಯನ್ನೂ ಬೈಟ್-ಕಂಪೈಲ್ ಮಾಡಿ.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellನಲ್ಲಿ:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown ಲಿಂಕ್‌ಗಳು:** CI lychee ಬಳಸಿ ಎಲ್ಲಾ ಮೂಲ Markdown ಅನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ. ಸ್ಥಳೀಯ ಆಂಕರ್‌ಗಳನ್ನು ಆಫ್‌ಲೈನ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ
  ಮತ್ತು ಸಾರ್ವಜನಿಕ ಲಿಂಕ್‌ಗಳನ್ನು ಇದರೊಂದಿಗೆ `.github/lychee.toml`.
- **ಆಫ್‌ಲೈನ್ ಒಪ್ಪಂದ ಪರೀಕ್ಷೆಗಳು:** `tests/test_repository_contracts.py` azd
  `azure.yaml` ಒಂದು ಅಸ್ತಿತ್ವದಲ್ಲಿಲ್ಲದ ಪ್ರಾಜೆಕ್ಟ್, ಎಂಟ್ರಿ ಪಾಯಿಂಟ್ ಅಥವಾ Dockerfile ಅನ್ನು ಸೂಚಿಸಿದಾಗ, README ಅಥವಾ
  `.env.example` ಯಾವುದೂ ದಾಖಲಿಸದ ಚರವನ್ನು ಓದಿದಾಗ, ಅಥವಾ ಪರೀಕ್ಷಾ ಸೂಟ್ CI ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ನಲ್ಲಿ ಇಲ್ಲದಿದ್ದಾಗ ಬಿಲ್ಡ್ ವಿಫಲವಾಗುತ್ತದೆ. ಇದು ಮೂಲಗಳಲ್ಲಿನ
  ನಿವೃತ್ತ ಮಾದರಿಗಳು, ಹಳೆಯ ಕ್ಲೈಂಟ್‌ಗಳು, GitHub Models ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು ಮತ್ತು ಲೈವ್ ಗುರುತಿಸುವಿಕೆಗಳು ಅಥವಾ ರಹಸ್ಯಗಳನ್ನೂ ಸ್ಕ್ಯಾನ್ ಮಾಡುತ್ತದೆ. ಇದರ
  ಸಂದೇಶಗಳು ಫೈಲ್ ಮತ್ತು ನಿಯಮದ ಹೆಸರನ್ನು ತಿಳಿಸುತ್ತವೆ; ಹೊಂದಿಕೆಯಾದ ಮೌಲ್ಯವನ್ನು ಎಂದಿಗೂ ತೋರಿಸುವುದಿಲ್ಲ.
- **azd ವ್ಯಾಖ್ಯಾನಗಳು ಮತ್ತು ದಾಖಲಿಸಲಾದ ಆಜ್ಞೆಗಳು:** ದಿ `manifests` CI ಕೆಲಸವು ಪಟ್ಟಿ ಮಾಡಲಾದ azd ವಿಸ್ತರಣೆಗಳನ್ನು ಸ್ಥಾಪಿಸುತ್ತದೆ
  ಇಲ್ಲಿ `.github/azd-extensions.txt`ಚಲಾಯಿಸುತ್ತದೆ `azd ai agent doctor --local-only` ಪ್ರತಿ ಬಾರಿ `azure.yaml` ಅದನ್ನು
  ಕಂಡುಹಿಡಿದಾಗ ಚಲಾಯಿಸುತ್ತದೆ; ಜೊತೆಗೆ `python .github/scripts/check_azd_docs.py`ಅನ್ನೂ ಚಲಾಯಿಸುತ್ತದೆ. ಇದು Markdown ಉದಾಹರಣೆಗಳು ಮತ್ತು
  GitHub Actions `run:` ಬ್ಲಾಕ್‌ಗಳಲ್ಲಿನ `azd` ಸ್ಥಾಪಿಸಲಾದ CLIಯಲ್ಲಿ ಇಲ್ಲದ ಆಜ್ಞೆಗಳು, ಉಪಆಜ್ಞೆಗಳು ಮತ್ತು ಫ್ಲ್ಯಾಗ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ. ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್‌ಗಳು ಪಿನ್ ಮಾಡಲಾದ azd ಮತ್ತು
  ವಿಸ್ತರಣೆ ಆವೃತ್ತಿಗಳನ್ನು ಬಳಸುತ್ತವೆ; ವಾರದ ವೇಳಾಪಟ್ಟಿಯು ಇತ್ತೀಚಿನ ಬಿಡುಗಡೆಯನ್ನೂ ಚಲಾಯಿಸುತ್ತದೆ
  ಆದ್ದರಿಂದ, ಅಪ್‌ಸ್ಟ್ರೀಮ್ ಬದಲಾವಣೆ ಕಲಿಯುವವರನ್ನು ತಲುಪುವ ಮೊದಲು ಅಲ್ಲಿ ಕಾಣಿಸಿಕೊಳ್ಳುತ್ತದೆ. ಇರಿಸಿ (`azd ext install
  microsoft.foundry`)ಕೋಡ್ ಬ್ಲಾಕ್‌ಗೆ ಮುಂಚಿನ ಸಾಲಿನಲ್ಲಿ
  `docs-check: skip` ನಿವೃತ್ತ ಆಜ್ಞೆಯ ಉದ್ದೇಶಪೂರ್ವಕ ಉದಾಹರಣೆಗೆ ವಿನಾಯಿತಿ ನೀಡಲು.
  ಸ್ಥಳೀಯವಾಗಿ, ಅದೇ ವಿಸ್ತರಣೆಗಳನ್ನು ಸ್ಥಾಪಿಸಿ, ನಂತರ ರೆಪೊಸಿಟರಿಯ ಮೂಲದಿಂದ ಸ್ಕ್ರಿಪ್ಟ್ ಚಲಾಯಿಸಿ.
- **ಮಾದರಿಯ ಜೀವನಚಕ್ರ:** ವಾರದ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ಕೈಯಾರೆ ಚಲಾಯಿಸುವಿಕೆಗಳಲ್ಲಿ (ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್‌ಗಳಲ್ಲಿ ಅಲ್ಲ; ಏಕೆಂದರೆ ಇದು ಓದುತ್ತದೆ
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` ಬಳಸಿರುವ ಪ್ರತಿಯೊಂದು ಮಾದರಿಯ ಹೆಸರನ್ನು ಪತ್ತೆಹಚ್ಚುತ್ತದೆ
  ಮೂಲಗಳು ಮತ್ತು ಅವುಗಳನ್ನು Learnನ ನಿವೃತ್ತಿ ವೇಳಾಪಟ್ಟಿಯೊಂದಿಗೆ ಹೋಲಿಸುತ್ತದೆ. ನಿವೃತ್ತಿಗೆ 180 ದಿನಗಳ ಮೊದಲು ಎಚ್ಚರಿಕೆ ನೀಡುತ್ತದೆ ಮತ್ತು
  60 ದಿನಗಳ ಮೊದಲು ಅಥವಾ ಮಾದರಿ ನಿವೃತ್ತಿಯಾದಾಗ ವಿಫಲವಾಗುತ್ತದೆ. ಕೋರ್ಸ್‌ನಲ್ಲಿ ನಿಷೇಧಿಸಲಾದ ಮಾದರಿಗಳನ್ನು ನಿರ್ಲಕ್ಷಿಸಲಾಗುತ್ತದೆ.
- **ಸ್ಮೋಕ್ ಪರೀಕ್ಷೆ:** `.github/workflows/smoke-test-hosted-agent.yml` ಅಸ್ತಿತ್ವದಲ್ಲಿರುವ hosted ಅನ್ನು ಬಳಸಬಹುದು,
  ಡೀಫಾಲ್ಟ್ ಪ್ರಾಂಪ್ಟ್ ಅಥವಾ ನಿರ್ವಹಿತ harness ನಿಯೋಜನೆಯನ್ನು (`workflow_dispatch` ಇಲ್ಲಿ `main`, OIDC).
  ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್ ಪರಿಶೀಲನೆಗಳಿಗೆ Azure ರುಜುವಾತುಗಳು ಅಥವಾ ನಿಯೋಜನೆಗಳ ಅಗತ್ಯವಿಲ್ಲ. AKS ಹೋಸ್ಟಿಂಗ್ ಪಾಠವನ್ನು
  (ಪಾಠ 8) ಆಫ್‌ಲೈನ್‌ನಲ್ಲಷ್ಟೇ ಒಳಗೊಂಡಿದೆ: ಘಟಕ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು `azd ai agent doctor --local-only`.

CI ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಪತ್ತೆಹಚ್ಚುತ್ತದೆ `.py` ಫೈಲ್‌ಗಳು ಮತ್ತು `azure.yaml` ವ್ಯಾಖ್ಯಾನಗಳನ್ನು; ಆದ್ದರಿಂದ ಹೊಸ ಮಾದರಿಗಳನ್ನು ಸೇರಿಸಿದಾಗ
ವರ್ಕ್‌ಫ್ಲೋವನ್ನು ಸಂಪಾದಿಸದೆಯೇ ಅವುಗಳ ವ್ಯಾಪ್ತಿಗೆ ಬರುತ್ತವೆ. ಹೊಸ ಪರೀಕ್ಷಾ ಸೂಟ್‌ಗೆ (ಒಂದು `tests/` ಫೋಲ್ಡರ್, ಅದರ ಪಕ್ಕದಲ್ಲಿರುವ `requirements.txt`) ಗೆ ಒಂದು ನಮೂದು ಅಗತ್ಯವಿದೆ
`python-samples` ಮ್ಯಾಟ್ರಿಕ್ಸ್‌ನಲ್ಲಿ; ಅದನ್ನು ಸೇರಿಸುವವರೆಗೆ ಒಪ್ಪಂದ ಪರೀಕ್ಷೆ ವಿಫಲವಾಗುತ್ತದೆ. ವಿಫಲವಾಗುವ ಕೋಡ್ ಅನ್ನು ಕಮಿಟ್ ಮಾಡಬೇಡಿ
`py_compile`.

## ಕಮಿಟ್ ಸಂಪ್ರದಾಯಗಳು

- ಸ್ಪಷ್ಟವಾದ, ಆಜ್ಞಾರ್ಥಕ ಸಂದೇಶಗಳೊಂದಿಗೆ ನಿರ್ದಿಷ್ಟ ಉದ್ದೇಶದ ಕಮಿಟ್‌ಗಳನ್ನು ಬರೆಯಿರಿ.
- ಏಜೆಂಟ್‌ನ ಸಹಾಯದಿಂದ ಮಾಡಿದ ಕಮಿಟ್‌ಗಳಲ್ಲಿ ಸಹ-ಲೇಖಕ ಟ್ರೇಲರ್ ಸೇರಿಸಿ:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
ರಚಿಸಲಾದ ಕ್ಯಾಶ್‌ಗಳು, ವರ್ಚುವಲ್ ಪರಿಸರಗಳು ಅಥವಾ `.env` ಫೈಲ್‌ಗಳನ್ನು ಕಮಿಟ್ ಮಾಡಬೇಡಿ (ಇವೆಲ್ಲವೂ git ನಿರ್ಲಕ್ಷಿಸುವ ಫೈಲ್‌ಗಳು).

## ನಿರ್ದಿಷ್ಟ ಬದಲಾವಣೆಗಳನ್ನು ಎಲ್ಲಿ ಮಾಡಬೇಕು

| ಬದಲಾವಣೆ | ಸ್ಥಳ |
|--------|----------|
| ಕೋರ್ಸ್‌ನ ನಿರೂಪಣೆ / ಪಾಠದ ಪಠ್ಯ | `lesson-*/README.md` (ಮೂಲ ಮಾತ್ರ — ಎಂದಿಗೂ `translations/`) |
| ಚಲಾಯಿಸಬಹುದಾದ ಕೋಡ್ | `lesson-*/**.py`, `setup_vector_store.py` |
| ಅವಲಂಬನೆಗಳು | `requirements.txt` ಫೈಲ್‌ಗಳು (ಆವೃತ್ತಿಗಳನ್ನು ಪಿನ್ ಮಾಡಿಯೇ ಇರಿಸಿ). Dependabot ಪ್ರತಿ ವಾರ ಗುಂಪುಗೊಳಿಸಿದ ನವೀಕರಣಗಳನ್ನು ತೆರೆಯುತ್ತದೆ; ಕೋರ್ಸ್ ಮೌಲ್ಯೀಕರಣ ವರ್ಕ್‌ಫ್ಲೋ ಯಶಸ್ವಿಯಾದಾಗ ಮಾತ್ರ ಅವುಗಳನ್ನು ವಿಲೀನಗೊಳಿಸಿ |
| ಪರಿಸರ ಚರಗಳ ಡಾಕ್ಯುಮೆಂಟೇಶನ್ | `.env.example`, ಪಾಠದ ಮಟ್ಟದ `.env.example` |
| CI / ಸ್ಥಿರ ಪರಿಶೀಲನೆ | `.github/workflows/` |
| AI ಸಹಾಯಕರಿಗಾಗಿ ಕೋರ್ಸ್ ಕೌಶಲ್ಯಗಳು | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->