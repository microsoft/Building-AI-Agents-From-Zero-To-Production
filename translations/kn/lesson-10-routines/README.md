# ಪಾಠ 10: routines ಬಳಸಿ ಏಜೆಂಟ್‌ಗಳನ್ನು ವೇಳಾಪಟ್ಟಿ ಅಥವಾ ಈವೆಂಟ್‌ನಂತೆ ರನ್ ಮಾಡಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)

> **ಪೂರ್ವವೀಕ್ಷಣೆ.** routines ಮತ್ತು `azd ai routine` ವಿಸ್ತರಣೆ ಪೂರ್ವವೀಕ್ಷಣೆಯಲ್ಲಿವೆ ಮತ್ತು ಬದಲಾಗಬಹುದು. ಈ ಪಾಠವನ್ನು 10 ಡಿಸೆಂಬರ್ 2026ರಂದು Microsoft Learn ಮತ್ತು ಲೈವ್ ಸೇವೆಯೊಂದಿಗೆ ಪರಿಶೀಲಿಸಲಾಗಿದೆ (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ಇಲ್ಲಿಯವರೆಗೆ ನೀವು ಪ್ರತಿ ಏಜೆಂಟ್ ರನ್ ಅನ್ನು ನೀವೇ ಪ್ರಾರಂಭಿಸಿದ್ದೀರಿ. ಒಂದು **routine** ಟ್ರಿಗರ್ ಸಕ್ರಿಯಗೊಂಡಾಗ ನಿಮಗಾಗಿ ಏಜೆಂಟ್ ಅನ್ನು ಆಹ್ವಾನಿಸುವಂತೆ Microsoft Foundryಗೆ ತಿಳಿಸುತ್ತದೆ: ನಿಗದಿತ ಸಮಯದಲ್ಲಿ, cron ವೇಳಾಪಟ್ಟಿಯಂತೆ ಅಥವಾ ಈವೆಂಟ್ ಬಂದಾಗ. ಈ ಪಾಠದಲ್ಲಿ ನೀವು ಚಿಕ್ಕದಾದ "standup digest" ಏಜೆಂಟ್ ಅನ್ನು ನಿರ್ಮಿಸಿ, ಒಂದು-ಬಾರಿಯ routine ಮತ್ತು cron routine ಮೂಲಕ ಅದನ್ನು ರನ್ ಮಾಡಿ, ರನ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸಿ, ಎಲ್ಲವನ್ನೂ ಅಳಿಸುತ್ತೀರಿ.

## ಪರಿಶೀಲಿಸಿದ ಅಂಶಗಳು

| ಭಾಗ | ಸ್ಥಿತಿ |
|------|--------|
| ಆಫ್‌ಲೈನ್ ಪರೀಕ್ಷೆಗಳು (`tests/test_routines.py`): YAML schema, ಕನಿಷ್ಠ cron ಅಂತರ, ಸಹಾಯಕ ಲಾಜಿಕ್, README ಆಜ್ಞೆಗಳು, ಯಾವುದೇ ಗುರುತಿಸುವಿಕೆಗಳಿಲ್ಲ | ಸ್ಥಳೀಯವಾಗಿ ಪಾಸ್; CI ಪ್ರತಿ pull requestನಲ್ಲಿ ಅವುಗಳನ್ನು ರನ್ ಮಾಡುತ್ತದೆ |
| Python SDK ಬಳಸಿ ಏಜೆಂಟ್ ಮತ್ತು routines ರಚಿಸುವುದು; ಒಂದು-ಬಾರಿಯ routine ಮತ್ತು ಒಂದು `*/5` cron routine ಎರಡೂ ಸಕ್ರಿಯಗೊಂಡು ಪೂರ್ಣಗೊಂಡವು; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 ಡಿಸೆಂಬರ್ 2026ರಂದು ಲೈವ್ ರನ್ ಮಾಡಲಾಗಿದೆ |
| `azd ai routine create --file`, `show`, `delete` | ಲೈವ್ ರನ್. `list` routines ಇದ್ದಾಗಲೂ "ಯಾವುದೇ routines ಕಂಡುಬಂದಿಲ್ಲ" ಎಂದು ಹಿಂತಿರುಗಿಸಿತು; SDK ಬಳಸಿ `list` (ನೋಡಿ [ದೋಷನಿವಾರಣೆ](#troubleshooting)) |
| routine ರನ್‌ಗಾಗಿ ಏಜೆಂಟ್‌ನ ಉತ್ತರವನ್ನು ಓದುವುದು | **ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ.** ರನ್ ದಾಖಲೆಯು `response_id`ಅನ್ನು ನೀಡುತ್ತದೆ, ಆದರೆ Responses APIಯಿಂದ ಅದನ್ನು ಪಡೆಯಲು ಪ್ರಯತ್ನಿಸಿದಾಗ ನಮ್ಮ ಪರೀಕ್ಷೆಯಲ್ಲಿ 404 ಬಂದಿತು |
| ಈವೆಂಟ್ ಟ್ರಿಗರ್‌ಗಳು (`github_issue`, Teams `custom`) | **ರನ್ ಮಾಡಿಲ್ಲ.** ಅವುಗಳಿಗೆ GitHub ಅಥವಾ Teams ಸಂಪರ್ಕದ ಅಗತ್ಯವಿದೆ; ಅವುಗಳನ್ನು Learn ಮಾಹಿತಿಯ ಆಧಾರದ ಮೇಲೆ ಮಾತ್ರ ವಿವರಿಸಲಾಗಿದೆ |
| `azd ai routine update`, ಮತ್ತು `create` ಇದರೊಂದಿಗೆ `--trigger/--at/--time-zone` ಫ್ಲ್ಯಾಗ್‌ಗಳು | **ಲೈವ್‌ನಲ್ಲಿ ರನ್ ಮಾಡಿಲ್ಲ** |

## ಕಲಿಕೆಯ ಉದ್ದೇಶಗಳು

- routine ಎಂದರೇನು ಮತ್ತು ಅದು ಏನಲ್ಲ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.
- ಟ್ರಿಗರ್ ಆಯ್ಕೆಮಾಡಿ (ಒಂದು-ಬಾರಿ, ಮರುಕಳಿಸುವ, ಈವೆಂಟ್) ಆಯ್ಕೆಮಾಡಿ ಅದರ ಮಿತಿಗಳನ್ನು ಪಾಲಿಸಿ.
- YAML ಫೈಲ್‌ನಂತೆ routine ಬರೆಯಿರಿ ಅಥವಾ ಅದನ್ನು ಆಜ್ಞಾ ಸಾಲಿನಿಂದ ಅಥವಾ Python ಮೂಲಕ ರಚಿಸಿ.
- ರನ್ ಇತಿಹಾಸವನ್ನು ಓದಿ, routine ಅನ್ನು ವಿರಾಮಗೊಳಿಸಿ ಮತ್ತು **ಅದನ್ನು ಅಳಿಸಿ** ಇದರಿಂದ ಟೋಕನ್‌ಗಳ ಬಳಕೆ ನಿಲ್ಲುತ್ತದೆ.

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

- ಪಾಠಗಳು 1-2 (ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್) ಮತ್ತು, ಹೋಸ್ಟ್ ಮಾಡಿದ ಪರಿಸರಕ್ಕಾಗಿ, [ಪಾಠ 4](../lesson-4-agentdeployment/README.md) ಮತ್ತು [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್, ಇದರಲ್ಲಿ `gpt-5.1` ಡೆಪ್ಲಾಯ್‌ಮೆಂಟ್ ಇರಬೇಕು; ಅದು [ಬೆಂಬಲಿತ ಪ್ರದೇಶದಲ್ಲಿರಬೇಕು](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North ಅಥವಾ Norway East ಅಲ್ಲ).
- ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ **Foundry User** ಪಾತ್ರ (ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚಿನದು) ಹೊಂದಿರಬೇಕು.
- Python 3.12+, Azure CLI (`az login`) ಮತ್ತು routines ವಿಸ್ತರಣೆಯಿರುವ Azure Developer CLI: (`azd`) ಇವುಗಳೊಂದಿಗೆ: `azd ext install azure.ai.routines`.

> **ವೆಚ್ಚ.** ನೀವು ಅದನ್ನು ಅಳಿಸುವವರೆಗೆ routine ಸಕ್ರಿಯಗೊಳ್ಳುತ್ತಲೇ ಇರುತ್ತದೆ ಮತ್ತು ಪ್ರತಿ ಬಾರಿ ಸಕ್ರಿಯಗೊಂಡಾಗಲೂ ಮಾದರಿಯನ್ನು ರನ್ ಮಾಡುತ್ತದೆ. ನೀವು ರಚಿಸುವ ಪ್ರತಿಯೊಂದು routine ಅನ್ನು ಅಳಿಸಿ. ನಿಮ್ಮ ಮನಸ್ಸಿನಲ್ಲಿ ಮೊದಲು ಬರಬೇಕಾದದ್ದು [ಸ್ವಚ್ಛಗೊಳಿಸುವಿಕೆ](#clean-up) ವಿಭಾಗ; ಕೊನೆಯಲ್ಲಿ ಅಲ್ಲ.

## 1. routine ಎಂದರೇನು

routine ಎಂದರೆ ಸಂಗ್ರಹಿತ ನಿಯಮವೊಂದು: **ಒಂದು ಟ್ರಿಗರ್** ಜೊತೆಗೆ **ಒಂದು ಕ್ರಿಯೆ**. ಟ್ರಿಗರ್ ಸಕ್ರಿಯಗೊಂಡಾಗ, ನೀವು ಸಂಗ್ರಹಿಸಿದ ಇನ್‌ಪುಟ್‌ನೊಂದಿಗೆ Foundry ನಿಮ್ಮ ಏಜೆಂಟ್ ಅನ್ನು ಕರೆಯುತ್ತದೆ. routine ಎಂದರೆ ಇವುಗಳಲ್ಲ:

| ಅದು ಅಲ್ಲ | ಏಕೆ |
|-----------|-----|
| ಒಂದು [A2A](../lesson-7-multi-agent-a2a/README.md) ಕರೆ | A2A ಎಂದರೆ ನೀವು ಕಾಯುತ್ತಿರುವಾಗ ಒಂದು ಏಜೆಂಟ್ ಮತ್ತೊಂದನ್ನು ಕರೆಯುವುದು. routineಗೆ ಕರೆಮಾಡುವವರು ಇರುವುದಿಲ್ಲ: ನಂತರ ಪ್ಲಾಟ್‌ಫಾರ್ಮೇ ಕರೆಮಾಡುತ್ತದೆ. |
| ನಿಮ್ಮ ಯಂತ್ರದಲ್ಲಿನ CI ಕೆಲಸ ಅಥವಾ cron | ನಿಮ್ಮ ಲ್ಯಾಪ್‌ಟಾಪ್ ಆಫ್ ಆಗಿದ್ದರೂ, ಏಜೆಂಟ್‌ನ ಗುರುತನ್ನು ಬಳಸಿಕೊಂಡು ಅದು Foundryಯಲ್ಲಿ ರನ್ ಆಗುತ್ತದೆ. |
| ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ನ ಸ್ವಂತ ಲೂಪ್ | ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗೆ ಕರೆ ಬಂದಾಗ ಅದು ನಿಮ್ಮ ಕೋಡ್ ಅನ್ನು ರನ್ ಮಾಡುತ್ತದೆ. ಅದನ್ನು *ಯಾವಾಗ* ಕರೆಯಬೇಕೆಂದು routine ನಿರ್ಧರಿಸುತ್ತದೆ. ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳಿಗೆ ಮಾತ್ರ ಇರುವ reminder tool, ಏಜೆಂಟ್‌ಗೇ ತನ್ನ ವೇಳಾಪಟ್ಟಿಯನ್ನು ನಿಗದಿಪಡಿಸಲು ಅನುಮತಿಸುತ್ತದೆ. |

### ಟ್ರಿಗರ್‌ಗಳು

| ಟ್ರಿಗರ್ `type` | ಸಕ್ರಿಯಗೊಳ್ಳುವ ಸಮಯ | ಮಿತಿಗಳು |
|----------------|-------|--------|
| `schedule` | 5-ಕ್ಷೇತ್ರಗಳ cron ಅಭಿವ್ಯಕ್ತಿಯಲ್ಲಿ | ರನ್‌ಗಳ ನಡುವೆ ಕನಿಷ್ಠ 5 ನಿಮಿಷಗಳು (ಸೇವೆ ತಿರಸ್ಕರಿಸುತ್ತದೆ `*/2 * * * *`); `time_zone` ಅಗತ್ಯವಿರುವ (IANA ಅಥವಾ Windows ಹೆಸರನ್ನು) |
| `timer` | UTC ಆಫ್‌ಸೆಟ್ ಇರುವ ISO 8601 ಸಮಯದಲ್ಲಿ ಒಮ್ಮೆ | ಒಂದು ಬಾರಿ ಮಾತ್ರ; ಮರುಕಳಿಸುವುದಿಲ್ಲ |
| `github_issue` | ಒಂದು issue ತೆರೆಯಲ್ಪಟ್ಟಾಗ ಅಥವಾ ಮುಚ್ಚಲ್ಪಟ್ಟಾಗ | GitHub ಸಂಪರ್ಕ, owner, repository ಮತ್ತು `issue_event` |
| `custom` (Teams) | ಹೊಸ channel ಸಂದೇಶ ಬಂದಾಗ | Teams ಸಂಪರ್ಕ ಮತ್ತು channel ವಿವರಗಳ ಅಗತ್ಯವಿದೆ |

### ಕ್ರಿಯೆ, ಇನ್‌ಪುಟ್ ಮತ್ತು ಗುರುತು

- ಕ್ರಿಯೆಯು `invoke_agent_responses_api` (Responses ಪ್ರೋಟೋಕಾಲ್) ಅಥವಾ `invoke_agent_invocations_api`ಆಗಿದೆ. ಇವುಗಳಲ್ಲಿ ಒಂದನ್ನೇ ನಿಖರವಾಗಿ ಬಳಸಿ ಗುರಿಯನ್ನು ಹೆಸರಿಸಿ: `agent_name` ಅಥವಾ `agent_endpoint_id`. Prompt ಮತ್ತು hosted ಏಜೆಂಟ್‌ಗಳು ಕೆಲಸ ಮಾಡುತ್ತವೆ; workflow ಏಜೆಂಟ್‌ಗಳು ಕೆಲಸ ಮಾಡುವುದಿಲ್ಲ.
- `input` ಏಜೆಂಟ್ ಸ್ವೀಕರಿಸುವುದೇ ಆಗಿದೆ. ಈವೆಂಟ್ ಟ್ರಿಗರ್‌ಗಳಿಗೆ, ಈವೆಂಟ್‌ನ payload ಇದನ್ನು ಬದಲಿಸುತ್ತದೆ.
- ಪೂರ್ವನಿಯೋಜಿತವಾಗಿ routine ರನ್ ಆಗುವುದು **ಏಜೆಂಟ್‌ನ ಗುರುತಿನಲ್ಲಿ**. `authorization.identity: creator` ಅದನ್ನು ನಿಮ್ಮ ಗುರುತಿನಲ್ಲಿ ರನ್ ಮಾಡುತ್ತದೆ; ಆದರೆ routine ರಚಿಸುವಾಗ ಮಾತ್ರ ನೀವು ಇದನ್ನು ಹೊಂದಿಸಬಹುದು.
- ವಿಫಲವಾದ dispatchಗಳನ್ನು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಲಾಗುತ್ತದೆ (ಗರಿಷ್ಠ 5 ಪ್ರಯತ್ನಗಳವರೆಗೆ). ಏಜೆಂಟ್ ತನ್ನ ಕೆಲಸವನ್ನು ಮುಗಿಸಿದಾಗಲ್ಲ, ಏಜೆಂಟ್ endpoint 2xx ಸ್ಥಿತಿಯೊಂದಿಗೆ ಕರೆಯನ್ನು ಸ್ವೀಕರಿಸಿದಾಗ ರನ್ ಪೂರ್ಣಗೊಂಡಂತೆ ಗುರುತಿಸಲಾಗುತ್ತದೆ.

### YAML ಫೈಲೋ ಅಥವಾ ಆಜ್ಞಾ ಸಾಲೋ?

| ಬಳಸಿ | ಯಾವಾಗ |
|-----|------|
| YAML ಫೈಲ್ (`--file`, ಅಥವಾ `manage_routines.py create FILE`) | ಪರಿಶೀಲಿಸಲು ಸುಲಭ, ಮರುಬಳಕೆ ಮಾಡಬಹುದು, source controlನಲ್ಲಿ ಇರಿಸಬಹುದು |
| ಫ್ಲ್ಯಾಗ್‌ಗಳು (`azd ai routine create --trigger ...`) | ತ್ವರಿತ ಪ್ರಯೋಗ |

**ಪರಿಕರಗಳ ಪ್ರಕಾರ ಕ್ಷೇತ್ರದ ಹೆಸರುಗಳು ಭಿನ್ನವಾಗಿರುತ್ತವೆ.** ಇಲ್ಲಿನ ಫೈಲ್‌ಗಳು [`routines/`](../../../lesson-10-routines/routines) camelCase ಹೆಸರುಗಳನ್ನು ಬಳಸುತ್ತವೆ `azd` ನಿರೀಕ್ಷಿಸುತ್ತದೆ (`cronExpression`, `timeZone`, `agentName`). `azd` ತಿರಸ್ಕರಿಸಲಾಗಿದೆ snake_case ನಲ್ಲಿ `--file` ನಮ್ಮ ಪರೀಕ್ಷೆಯಲ್ಲಿ. REST API ಮತ್ತು Python SDK ಬಳಸುವುದು snake_case (`cron_expression`), ಆದ್ದರಿಂದ `manage_routines.py` ನಿಮಗಾಗಿ ಪರಿವರ್ತಿಸುತ್ತದೆ.

## 2. ಗುರಿ ಏಜೆಂಟ್ ರಚಿಸಿ

ಮಾದರಿ ಏಜೆಂಟ್ ಸೂಚನೆಗಳನ್ನು ಮಾತ್ರ ಹೊಂದಿದೆ: ಅದು ಕೆಲವು ಟಿಪ್ಪಣಿಗಳನ್ನು ಮೂರು ಬುಲೆಟ್‌ಗಳ standup digest ಆಗಿ ಪರಿವರ್ತಿಸುತ್ತದೆ. endpoint ಹೊಂದಿಸಿ, ನಂತರ ಅದನ್ನು ರಚಿಸಿ.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. ಕಳುಹಿಸದೆ routine ಪೂರ್ವವೀಕ್ಷಿಸಿ

`--dry-run` ಫೈಲ್ ಅನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ (ಕನಿಷ್ಠ cron ಅಂತರ, time zone, ಒಂದು ಟ್ರಿಗರ್, ಒಂದು ಏಜೆಂಟ್ ಕ್ಷೇತ್ರ) ಮತ್ತು SDK body ಅನ್ನು ಮುದ್ರಿಸುತ್ತದೆ. ಯಾವುದನ್ನೂ ರಚಿಸುವುದಿಲ್ಲ.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ಈಗಿನಿಂದ ಐದು ನಿಮಿಷಗಳ ನಂತರ ಒಮ್ಮೆ ರನ್ ಮಾಡಿ

`--run-in-minutes` ಫೈಲ್‌ನ placeholder ದಿನಾಂಕವನ್ನು UTCಯಲ್ಲಿ "ಈಗಿನಿಂದ N ನಿಮಿಷಗಳ ನಂತರ" ಎಂದು ಬದಲಿಸುತ್ತದೆ.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

ರಚಿಸಿದ ತಕ್ಷಣ, `runs` ಈಗಾಗಲೇ ಒಂದು ರನ್ ತೋರಿಸುತ್ತದೆ, `Running` ಸ್ಥಿತಿಯಲ್ಲಿ `queued`. ಸಮಯ ಕಳೆದ ಬಳಿಕ ಮತ್ತೆ ರನ್ ಮಾಡಿ: ಅದು `Finished` / `completed`ಆಗುತ್ತದೆ, ಜೊತೆಗೆ `attempt_source` `timer_delivery`, ಒಂದು `response_id` ಮತ್ತು ಒಂದು `task_id`. ನಮ್ಮ ಪರೀಕ್ಷೆಯಲ್ಲಿ, ಟ್ರಿಗರ್ ಸಮಯದ ಸುಮಾರು ಒಂದು ಸೆಕೆಂಡ್ ನಂತರ ರನ್ ಮುಗಿಯಿತು.

ಇದನ್ನು ಬಳಸಿ routine ಅನ್ನು ಬೇಡಿಕೆಯ ಮೇರೆಗೆ ಸಕ್ರಿಯಗೊಳಿಸಿ `dispatch`; ಇನ್‌ಪುಟ್ ಈ ರನ್‌ಗೆ ಮಾತ್ರ ಅನ್ವಯಿಸುತ್ತದೆ:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ರನ್ ಮಾಡಿ, ನಂತರ ವಿರಾಮಗೊಳಿಸಿ

ವಾರದ ದಿನಗಳ routine ರಚಿಸಿ, ಅದನ್ನು ಪಟ್ಟಿ ಮಾಡಿ, ನಂತರ ನಿಷ್ಕ್ರಿಯಗೊಳಿಸಿ ಮತ್ತು ಮರುಸಕ್ರಿಯಗೊಳಿಸಿ. ನಿಷ್ಕ್ರಿಯಗೊಳಿಸಿದ routine ಎಂದಿಗೂ ಸಕ್ರಿಯಗೊಳ್ಳುವುದಿಲ್ಲ.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

ಎರಡು `*.disabled.yaml` ಫೈಲ್‌ಗಳು ಇದನ್ನು ಬಳಸಿ ರಚಿಸಿದ routines ಅನ್ನು ತೋರಿಸುತ್ತವೆ `enabled: false`: ಶುಕ್ರವಾರದ ವಾರಾಂತ್ಯ ಸಾರಾಂಶ, ಮತ್ತು ಇದನ್ನು ಬಳಸುವ ಒಂದು `authorization.identity: creator`. ಅವುಗಳನ್ನು ನಿಷ್ಕ್ರಿಯ ಸ್ಥಿತಿಯಲ್ಲಿ ರಚಿಸಿ, ಇದನ್ನು ಬಳಸಿ ಓದಿ `show`, ಮತ್ತು ನೀವು ಉದ್ದೇಶಿಸಿದಾಗ ಮಾತ್ರ ಸಕ್ರಿಯಗೊಳಿಸಿ.

## 6. ಇದನ್ನೇ ಇದರಿಂದ ಮಾಡಿ `azd`

`azd` ಅದೇ ಫೈಲ್‌ಗಳನ್ನು ಓದುತ್ತದೆ. ಆಜ್ಞೆಗಳಿಗೆ ಪ್ರಾಜೆಕ್ಟ್ endpoint ಅಗತ್ಯವಿದೆ (`-p`, ಅಥವಾ `azd ai project set`) ಮತ್ತು ಸೈನ್ ಇನ್ ಆಗಿರುವ `az` ಸೆಷನ್. ನಿಧಾನವಾದ ಯಂತ್ರದಲ್ಲಿ Azure CLI ಟೋಕನ್ cache ಆಗುವವರೆಗೆ ಸೈನ್-ಇನ್ ದೋಷದಿಂದ ಮೊದಲ ಕರೆ ವಿಫಲವಾಗಬಹುದು; ಒಮ್ಮೆ ರನ್ ಮಾಡಿ `az account get-access-token` ಮತ್ತು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

ಫ್ಲ್ಯಾಗ್‌ಗಳು ತ್ವರಿತ ಪ್ರಯೋಗಗಳಿಗೆ, ಉದಾಹರಣೆಗೆ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ಟ್ರಿಗರ್ ಪ್ರಕಾರ, ಕ್ರಿಯೆಯ ಪ್ರಕಾರ ಮತ್ತು dispatch ಗುರುತನ್ನು ರಚಿಸುವಾಗ ಮಾತ್ರ ಹೊಂದಿಸಬಹುದು; `update` ಉಳಿದವುಗಳನ್ನು ಬದಲಿಸುತ್ತದೆ. ಸಂಪೂರ್ಣ ಪಟ್ಟಿಗಾಗಿ ರನ್ ಮಾಡಿ `azd ai routine create --help` .

## ಸ್ವಚ್ಛಗೊಳಿಸುವಿಕೆ

ಅಳಿಸಿ **ಮೊದಲು routines ಅನ್ನು, ನಂತರ ಏಜೆಂಟ್ ಅನ್ನು**. ಉಳಿದಿರುವ routine, ಅಸ್ತಿತ್ವದಲ್ಲಿಲ್ಲದ ಏಜೆಂಟ್‌ಗೆ ಕರೆ ಮಾಡುವುದನ್ನು ಮುಂದುವರಿಸುತ್ತದೆ; ಅಥವಾ ಏಜೆಂಟ್ ಇದ್ದರೆ ಟೋಕನ್‌ಗಳನ್ನು ಬಳಸುತ್ತಲೇ ಇರುತ್ತದೆ. ರಚನೆಯಾಗದ ಹೆಸರುಗಳಿಗೆ ಸರಳವಾಗಿ "ಕಂಡುಬಂದಿಲ್ಲ" ಎಂದು ವರದಿಯಾಗುತ್ತದೆ.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` ಏಜೆಂಟ್ ಅನ್ನು ಅಳಿಸುವ ಮೊದಲು ನಿಮ್ಮ ಯಾವುದೇ ಅಂಶಗಳು ಕಾಣಿಸಬಾರದು.

## ಆಫ್‌ಲೈನ್ ಭಾಗಗಳನ್ನು ಪರೀಕ್ಷಿಸಿ

repository ಮೂಲದಿಂದ: `python -m unittest discover -v -s tests -p test_routines.py`. ಇದಕ್ಕೆ Azure ಪ್ರವೇಶದ ಅಗತ್ಯವಿಲ್ಲ.

## ದೋಷನಿವಾರಣೆ

| ಲಕ್ಷಣ | ಕಾರಣ ಮತ್ತು ಪರಿಹಾರ |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron ಅಂತರ 5 ನಿಮಿಷಕ್ಕಿಂತ ಕಡಿಮೆ. ಇದನ್ನು ಬಳಸಿ `*/5` ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚು ಅಂತರವಿರುವ ಮೌಲ್ಯ. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | ನೀವು `azd` ರಚನೆ ಆಜ್ಞೆಗೆ ಒಂದು snake_case ಫೈಲ್ ನೀಡಿದ್ದೀರಿ. camelCase ಬಳಸಿ, ಅಥವಾ ಇದನ್ನು ಬಳಸಿ ರಚಿಸಿ `manage_routines.py`. |
| `azd` ಇದು ವಿಫಲವಾಗುತ್ತದೆ `AzureDeveloperCLICredential: exit status 1` | ನಿಧಾನವಾದ `az` ಟೋಕನ್ ಪಡೆಯುವಿಕೆ. ಒಮ್ಮೆ ರನ್ ಮಾಡಿ `az account get-access-token` ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. |
| `azd ai routine list` "ಯಾವುದೇ routines ಕಂಡುಬಂದಿಲ್ಲ" ಎಂದು ಹೇಳುತ್ತದೆ | ಸೇವೆಯಲ್ಲಿ routines ಇದ್ದಾಗಲೂ 1.0.0ರಲ್ಲಿ ಕಂಡುಬಂದಿದೆ. ಇದನ್ನು ಬಳಸಿ `python manage_routines.py list`. |
| ಒಂದು-ಬಾರಿಯ routine ಎಂದಿಗೂ ಸಕ್ರಿಯಗೊಳ್ಳುವುದಿಲ್ಲ | `at` ಹಿಂದಿನ ಸಮಯದಲ್ಲಿದೆ, UTC ಆಫ್‌ಸೆಟ್ ಇಲ್ಲ ಅಥವಾ routine ನಿಷ್ಕ್ರಿಯವಾಗಿದೆ. |
| ರನ್‌ನ `response_id` | ಪಡೆಯುವಾಗ 404 `runs` ನಮ್ಮ ಪರೀಕ್ಷೆಯಲ್ಲಿ ಕಂಡುಬಂದಿದೆ; ಬದಲಾಗಿ ರನ್ ದಾಖಲೆಯನ್ನು ಇಲ್ಲಿಂದ ಓದಿ |
| ಅನುಮತಿ ದೋಷ | ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ ನಿಮಗೆ Foundry User ಪಾತ್ರ ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚಿನ ಪಾತ್ರದ ಅಗತ್ಯವಿದೆ. |

## ಮುಂದಿನ ಹಂತಗಳು

- ಇಲ್ಲಿ routine ರನ್‌ಗಳು, ವೆಚ್ಚ ಮತ್ತು ವೈಫಲ್ಯಗಳನ್ನು ಗಮನಿಸಿ [ಪಾಠ 12: ಉತ್ಪಾದನಾ ಮೇಲ್ವಿಚಾರಣೆ](../lesson-12-production-monitoring/README.md).
- ಏಜೆಂಟ್‌ನಿಂದ ಏಜೆಂಟ್‌ಗೆ ಕರೆಗಳನ್ನು ಇದರೊಂದಿಗೆ ಹೋಲಿಸಿ [ಪಾಠ 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ಮೂಲಗಳು

- [routines ಬಳಸಿ ಏಜೆಂಟ್‌ಗಳನ್ನು ರನ್ ಮಾಡಿ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ಹೋಸ್ಟ್ ಮಾಡಿದ ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ reminder tool (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->