# AGENTS.md

AI ಕೋಡಿಂಗ್ ಏಜೆಂಟ್‌ಗಳಿಗೆ ಮಾರ್ಗದರ್ಶನ (ಮತ್ತು ಮಾನವ ಕೊಡುಗೆದಾರರಿಗೆ) ಈ ರೆಪೊಸಿಟರಿಯಲ್ಲಿ ಕೆಲಸ ಮಾಡುವವರಿಗೆ. ನೀವು ಇಲ್ಲಿ ಬದಲಾವಣೆಗಳನ್ನು ಮಾಡುತ್ತಿರುವ
ಸ್ವಯಂಚಾಲಿತ ಏಜೆಂಟ್ ಆಗಿದ್ದರೆ, ಮೊದಲು ಈ ಫೈಲ್ ಓದಿ ಅದನ್ನು ಅನುಸರಿಸಿ.

## ಈ ರೆಪೊಸಿಟರಿ ಏನು

**Building AI Agents from Zero to Production** Microsoft‌ನ ಕಲಿಕಾ ಕೋರ್ಸ್ ಆಗಿದೆ. ಇದು ಡೆವಲಪರ್‌ಗಳಿಗೆ
AI ಏಜೆಂಟ್‌ಗಳನ್ನು ವಿನ್ಯಾಸಗೊಳಿಸಲು, ನಿರ್ಮಿಸಲು, ಮೌಲ್ಯಮಾಪನ ಮಾಡಲು, ನಿಯೋಜಿಸಲು ಮತ್ತು ನಿರ್ವಹಿಸಲು **Microsoft Foundry** ನಲ್ಲಿ ಈ ಕೆಳಗಿನದನ್ನು ಬಳಸಿ ಕಲಿಸುತ್ತದೆ:
**Microsoft Agent Framework (MAF)**. ವಿಷಯವನ್ನು ಪಾಠಗಳ ಸರಣಿಯಾಗಿ ಆಯೋಜಿಸಲಾಗಿದೆ; ಪ್ರತಿಯೊಂದರಲ್ಲೂ ಒಂದು
`README.md` ಮತ್ತು ಚಲಾಯಿಸಬಹುದಾದ Python ಮಾದರಿಗಳಿವೆ.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

ಮೂಲ ಡಾಕ್ಯುಮೆಂಟ್‌ಗಳು: `README.md` (ಇಲ್ಲಿಂದ ಪ್ರಾರಂಭಿಸಿ), `MIGRATION-GUIDE.md` (SDK ವಲಸೆಯ ವಿವರ), `CHANGELOG.md`.

## ಪ್ರಮುಖ ನಿಯಮಗಳು

1. **ರಹಸ್ಯಗಳನ್ನು ಎಂದಿಗೂ ಕಮಿಟ್ ಮಾಡಬೇಡಿ.** ಕೇವಲ `*.env.example` ಫೈಲ್‌ಗಳನ್ನು ಟ್ರ್ಯಾಕ್ ಮಾಡಲಾಗುತ್ತದೆ; ನಿಜವಾದ `.env` ಫೈಲ್‌ಗಳನ್ನು
   git ನಿರ್ಲಕ್ಷಿಸುತ್ತದೆ. ಮಾದರಿಗಳಲ್ಲಿ ಅಥವಾ ಡಾಕ್ಯುಮೆಂಟ್‌ಗಳಲ್ಲಿ ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳು, ಕೀಗಳು, ಟೋಕನ್‌ಗಳು ಅಥವಾ ಸಂಪರ್ಕ ಸ್ಟ್ರಿಂಗ್‌ಗಳನ್ನು ಹಾರ್ಡ್‌ಕೋಡ್ ಮಾಡಬೇಡಿ.
2. **ಇವುಗಳನ್ನು ಮುಟ್ಟಬೇಡಿ: `translations/` ಅಥವಾ `translated_images/`.** ಇವುಗಳನ್ನು ಅನುವಾದಕ್ಕಾಗಿ ಇರುವ
   GitHub Action ಸ್ವಯಂಚಾಲಿತವಾಗಿ ರಚಿಸುತ್ತದೆ. ಇವುಗಳನ್ನು ಎಂದಿಗೂ ಕೈಯಾರೆ ಸಂಪಾದಿಸಬೇಡಿ; ಮೂಲ ಬದಲಾವಣೆಗಳನ್ನು ಉನ್ನತ ಮಟ್ಟದ ಪಾಠದ
   ಫೈಲ್‌ಗಳಲ್ಲಿ ಮಾತ್ರ ಮಾಡಿ.
3. **ಅಸಮ್ಮತ ಮಾದರಿಗಳನ್ನು ಬಳಸಬೇಡಿ.** ಬಳಸಿ: **`gpt-5.1`** ಚಾಟ್‌ಗೆ/ಮೌಲ್ಯಮಾಪನಕ್ಕೆ ಮತ್ತು **`gpt-5-codex`** ಕೋಡಿಂಗ್‌ಗೆ.
   ಇವುಗಳನ್ನು **ಬೇಡ** ಪರಿಚಯಿಸುವುದು: `gpt-4o`, `gpt-4.1`, ಅಥವಾ ನಿವೃತ್ತಗೊಳಿಸಲಾದ ಯಾವುದೇ ಮಾದರಿಯನ್ನು; ಹಾಗೆಯೇ ಇದನ್ನು ಬಳಸಬೇಡಿ: *GitHub Models*
   (ಜುಲೈ 30, 2026 ರಂದು ನಿವೃತ್ತಿಯಾಗಲಿದೆ) — ಎಲ್ಲ ಮಾದರಿಗಳನ್ನು Microsoft Foundry ಮೂಲಕ ಒದಗಿಸಲಾಗುತ್ತದೆ.
4. **ಪ್ರಸ್ತುತ SDK ಇಂಟರ್‌ಫೇಸ್ ಬಳಸಿ.** ಮಾದರಿಗಳು ಇದನ್ನು ಗುರಿಯಾಗಿರಿಸುತ್ತವೆ: `agent-framework` (ಇದರಲ್ಲಿ ಆವೃತ್ತಿಯನ್ನು ನಿಗದಿಪಡಿಸಲಾಗಿದೆ: `requirements.txt`)
   ಇದರೊಂದಿಗೆ: `FoundryChatClient` ಮತ್ತು **Responses API**. ಹಳೆಯ
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` ಮಾದರಿಗಳನ್ನು ಮತ್ತೆ ಪರಿಚಯಿಸಬೇಡಿ.
5. **ಪರಿಭಾಷೆಯನ್ನು ಪ್ರಸ್ತುತವಾಗಿರಿಸಿ**: *Microsoft Foundry* ("Azure AI Foundry" ಅಲ್ಲ), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## ಸೆಟಪ್

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

ಅವಶ್ಯಕತೆಗಳು: **Python 3.12+**, ಈ **Azure CLI**, ಮತ್ತು ಒಂದು **Microsoft Foundry** ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ಪ್ರವೇಶ
ಅದರಲ್ಲಿ ನಿಯೋಜಿಸಲಾದ GPT-5 ಸರಣಿಯ ಮಾದರಿ ಇರಬೇಕು. ಪ್ರತಿ ಪಾಠದ README ತನ್ನ ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳನ್ನು ಮತ್ತು ಪರಿಸರ ಚರಗಳನ್ನು ಪಟ್ಟಿ ಮಾಡುತ್ತದೆ
ಅದಕ್ಕೆ ಅಗತ್ಯವಿರುವ (ಪಾಠ ಮಟ್ಟದಲ್ಲಿರುವುದನ್ನು ನೋಡಿ: `.env.example` ಲಭ್ಯವಿದ್ದಲ್ಲಿ).

## ಮಾದರಿಗಳನ್ನು ಚಲಾಯಿಸುವುದು

lesson-2ರ ಹೆಚ್ಚಿನ ಮಾದರಿಗಳು ಸ್ಥಳೀಯ **DevUI** ಅನ್ನು ಮೀಸಲಾದ ಪೋರ್ಟ್‌ನಲ್ಲಿ ಪ್ರಾರಂಭಿಸುತ್ತವೆ (ಉದಾಹರಣೆಗೆ 8090–8096); A2A
lesson 7ರ ಸರ್ವರ್ ಪೋರ್ಟ್ 9000ರಲ್ಲಿ ಆಲಿಸುತ್ತದೆ. ನಿಖರವಾದ ಕಮಾಂಡ್‌ಗಾಗಿ ಪ್ರತಿ ಮಾದರಿಯ docstring/README ಪರಿಶೀಲಿಸಿ
ಮತ್ತು ಪೋರ್ಟ್‌ಗಾಗಿ. ಮಾದರಿಗಳು ಸಕ್ರಿಯ Foundry ಎಂಡ್‌ಪಾಯಿಂಟ್‌ಗಳನ್ನು ಕರೆಯುವುದರಿಂದ, ಅವುಗಳಿಗೆ ಮಾನ್ಯವಾದ `.env` ಮತ್ತು ಅಗತ್ಯವಿದೆ: `az login`.

## ಬದಲಾವಣೆಗಳನ್ನು ಮೌಲ್ಯೀಕರಿಸುವುದು

ಯುನಿಟ್-ಟೆಸ್ಟ್ ಸೂಟ್ ಇಲ್ಲ; ಮೌಲ್ಯೀಕರಣವು ಸ್ಟ್ಯಾಟಿಕ್ ಮತ್ತು ಲೈವ್ ಆಗಿದೆ:

- **ಸ್ಟ್ಯಾಟಿಕ್ ಪರಿಶೀಲನೆ (ಕಮಿಟ್ ಮಾಡುವ ಮೊದಲು ಉತ್ತೀರ್ಣವಾಗಬೇಕು):** ಪ್ರತಿ ಮಾದರಿಯನ್ನು ಬೈಟ್-ಕಂಪೈಲ್ ಮಾಡಿ.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShell‌ನಲ್ಲಿ:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown ಲಿಂಕ್‌ಗಳು:** CIಯ `static` ಜಾಬ್ ಇದನ್ನು ಚಲಾಯಿಸುತ್ತದೆ: `markdown-link-check`
  (ಕಾನ್ಫಿಗರೇಶನ್: `.github/workflows/markdown-link-check-config.json`). ಯಾವುದೇ ಹೊಸ ಬಾಹ್ಯ ಲಿಂಕ್‌ಗಳು
  ತೆರೆಯುತ್ತವೆ ಎಂದು ಪರಿಶೀಲಿಸಿ (HTTP 200).
- **ಸ್ಮೋಕ್ ಟೆಸ್ಟ್:** `.github/workflows/smoke-test-hosted-agent.yml` AI Smoke Test action ಅನ್ನು ಚಲಾಯಿಸುತ್ತದೆ
  ನಿಯೋಜಿಸಲಾದ hosted agent ವಿರುದ್ಧ (`workflow_dispatch`, OIDC). ಲೈವ್ ಏಜೆಂಟ್ ರನ್‌ಗಳಿಗೆ Azure ಪ್ರವೇಶದ ಅಗತ್ಯವಿದೆ.

CI (`static` ಜಾಬ್) ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಪತ್ತೆಹಚ್ಚುತ್ತದೆ: `.py` ಫೈಲ್‌ಗಳನ್ನು, ಆದ್ದರಿಂದ ಹೊಸ ಮಾದರಿಗಳನ್ನು ಸಂಪಾದಿಸದೆಯೇ ಒಳಗೊಳ್ಳಲಾಗುತ್ತದೆ:
ವರ್ಕ್‌ಫ್ಲೋ. ಇದರಲ್ಲಿ ವಿಫಲವಾಗುವ ಕೋಡ್ ಅನ್ನು ಕಮಿಟ್ ಮಾಡಬೇಡಿ: `py_compile`.

## ಕಮಿಟ್ ಸಂಪ್ರದಾಯಗಳು

- ಸ್ಪಷ್ಟವಾದ, ಆಜ್ಞಾರ್ಥಕ ಸಂದೇಶಗಳೊಂದಿಗೆ ನಿರ್ದಿಷ್ಟ ಉದ್ದೇಶದ ಕಮಿಟ್‌ಗಳನ್ನು ಬರೆಯಿರಿ.
- ಏಜೆಂಟ್ ಸಹಾಯದಿಂದ ಮಾಡಿದ ಕಮಿಟ್‌ಗಳಲ್ಲಿ ಸಹ-ಲೇಖಕರ ಟ್ರೇಲರ್ ಸೇರಿಸಿ:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- ರಚಿಸಲಾದ ಕ್ಯಾಶ್‌ಗಳು, ವರ್ಚುವಲ್ ಎನ್ವಿರಾನ್ಮೆಂಟ್‌ಗಳು ಅಥವಾ `.env` ಫೈಲ್‌ಗಳನ್ನು ಕಮಿಟ್ ಮಾಡಬೇಡಿ (ಎಲ್ಲವನ್ನೂ git ನಿರ್ಲಕ್ಷಿಸುತ್ತದೆ).

## ನಿರ್ದಿಷ್ಟ ಬದಲಾವಣೆಗಳನ್ನು ಎಲ್ಲಿ ಮಾಡಬೇಕು

| ಬದಲಾವಣೆ | ಸ್ಥಳ |
|--------|----------|
| ಕೋರ್ಸ್ ವಿವರಣೆ / ಪಾಠದ ಪಠ್ಯ | `lesson-*/README.md` (ಮೂಲ ಮಾತ್ರ — ಎಂದಿಗೂ ಇದಲ್ಲ: `translations/`) |
| ಚಲಾಯಿಸಬಹುದಾದ ಕೋಡ್ | `lesson-*/**.py`, `setup_vector_store.py` |
| ಅವಲಂಬನೆಗಳು | `requirements.txt` (ಆವೃತ್ತಿಗಳನ್ನು ನಿಗದಿಪಡಿಸಿ) |
| ಪರಿಸರ ಚರದ ಡಾಕ್ಯುಮೆಂಟೇಶನ್ | `.env.example`, ಪಾಠದ ಮಟ್ಟದಲ್ಲಿ `.env.example` |
| CI / ಸ್ಟ್ಯಾಟಿಕ್ ಪರಿಶೀಲನೆ | `.github/workflows/` |
| AI ಸಹಾಯಕರಿಗೆ ಕೋರ್ಸ್ ಕೌಶಲ್ಯಗಳು | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->