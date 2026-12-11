# ಪಾಠ 10: ರೂಟೀನ್‌ಗಳು ಅಥವಾ ಈವೆಂಟ್ ಮೂಲಕ ಏಜೆಂಟ್‌ಗಳನ್ನು ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ರನ್ ಮಾಡುವುದು (ಪೂರ್ವವೀಕ್ಷಣೆ)

> **ಪೂರ್ವವೀಕ್ಷಣೆ.** ರೂಟೀನ್‌ಗಳು ಮತ್ತು `azd ai routine` ಎಕ್ಸ್‌ಟೆನ್ಷನ್ ಪೂರ್ವವೀಕ್ಷಣೆಯಲ್ಲಿವೆ ಮತ್ತು ಬದಲಾಗಬಹುದು. ಈ ಪಾಠವನ್ನು 10 ಡಿಸೆಂಬರ್ 2026ರಂದು Microsoft Learn ಮತ್ತು ಲೈವ್ ಸೇವೆಯ ಮಾಹಿತಿಯೊಂದಿಗೆ ಪರಿಶೀಲಿಸಲಾಗಿದೆ (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ಇಲ್ಲಿಯವರೆಗೆ ನೀವು ಪ್ರತಿ ಏಜೆಂಟ್ ರನ್ ಅನ್ನು ನೀವೇ ಪ್ರಾರಂಭಿಸಿದ್ದೀರಿ. ಒಂದು **ರೂಟೀನ್** ಟ್ರಿಗರ್ ಸಕ್ರಿಯವಾದಾಗ ನಿಮಗಾಗಿ ಏಜೆಂಟ್ ಅನ್ನು ಆಹ್ವಾನಿಸುವಂತೆ Microsoft Foundryಗೆ ತಿಳಿಸುತ್ತದೆ: ನಿಗದಿತ ಸಮಯದಲ್ಲಿ, ಕ್ರಾನ್ ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ಅಥವಾ ಈವೆಂಟ್ ಬಂದಾಗ. ಈ ಪಾಠದಲ್ಲಿ ನೀವು ಚಿಕ್ಕದಾದ "ಸ್ಟ್ಯಾಂಡ್‌ಅಪ್ ಸಾರಾಂಶ" ಏಜೆಂಟ್ ಅನ್ನು ನಿರ್ಮಿಸಿ, ಒಂದು-ಬಾರಿಯ ರೂಟೀನ್ ಮತ್ತು ಕ್ರಾನ್ ರೂಟೀನ್‌ನಿಂದ ಅದನ್ನು ರನ್ ಮಾಡಿ, ರನ್‌ಗಳನ್ನು ಪರಿಶೀಲಿಸಿ, ಎಲ್ಲವನ್ನೂ ಅಳಿಸುತ್ತೀರಿ.

## ಪರಿಶೀಲನೆಯ ಫಲಿತಾಂಶಗಳು

| ಭಾಗ | ಸ್ಥಿತಿ |
|------|--------|
| ಆಫ್‌ಲೈನ್ ಪರೀಕ್ಷೆಗಳು (`tests/test_routines.py`): YAML ಸ್ಕೀಮಾ, ಕ್ರಾನ್‌ನ ಕನಿಷ್ಠ ಅವಧಿ, ಸಹಾಯಕ ಲಾಜಿಕ್, README ಕಮಾಂಡ್‌ಗಳು, ಯಾವುದೇ ಐಡೆಂಟಿಫೈಯರ್‌ಗಳಿಲ್ಲ | ಸ್ಥಳೀಯವಾಗಿ ಪಾಸ್ ಆಗಿವೆ; ಪ್ರತಿ ಪುಲ್ ರಿಕ್ವೆಸ್ಟ್‌ನಲ್ಲಿ CI ಅವುಗಳನ್ನು ರನ್ ಮಾಡುತ್ತದೆ |
| Python SDK ಬಳಸಿ ಏಜೆಂಟ್ ಮತ್ತು ರೂಟೀನ್‌ಗಳನ್ನು ರಚಿಸುವುದು; ಒಂದು-ಬಾರಿಯ ರೂಟೀನ್ ಮತ್ತು `*/5` ಕ್ರಾನ್ ರೂಟೀನ್ ಎರಡೂ ಚಾಲನೆಗೊಂಡು ಪೂರ್ಣಗೊಂಡವು; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 ಡಿಸೆಂಬರ್ 2026ರಂದು ಲೈವ್‌ನಲ್ಲಿ ರನ್ ಮಾಡಲಾಗಿದೆ |
| `azd ai routine create --file`, `show`, `delete` | ಲೈವ್ ರನ್. `list` ರೂಟೀನ್‌ಗಳು ಇದ್ದಾಗಲೂ "No routines found" ಎಂದು ತೋರಿಸಿತು; SDK ಬಳಸಿ `list` (ನೋಡಿ [ದೋಷನಿವಾರಣೆ](#troubleshooting)) |
| ರೂಟೀನ್ ರನ್‌ಗಾಗಿ ಏಜೆಂಟ್‌ನ ಉತ್ತರವನ್ನು ಓದುವುದು | **ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ.** ರನ್ ದಾಖಲೆಯಲ್ಲಿ `response_id`ಇರುತ್ತದೆ, ಆದರೆ ನಮ್ಮ ಪರೀಕ್ಷೆಯಲ್ಲಿ Responses APIನಿಂದ ಅದನ್ನು ಪಡೆಯಲು ಪ್ರಯತ್ನಿಸಿದಾಗ 404 ಹಿಂತಿರುಗಿಸಿತು |
| ಈವೆಂಟ್ ಟ್ರಿಗರ್‌ಗಳು (`github_issue`Teams `custom`) | **ರನ್ ಮಾಡಲಾಗಿಲ್ಲ.** ಅವುಗಳಿಗೆ GitHub ಅಥವಾ Teams ಸಂಪರ್ಕ ಬೇಕು; ಅವುಗಳನ್ನು Learn ಮಾಹಿತಿಯ ಆಧಾರದ ಮೇಲೆ ಮಾತ್ರ ವಿವರಿಸಲಾಗಿದೆ |
| `azd ai routine update`ಮತ್ತು `create` ಜೊತೆ `--trigger/--at/--time-zone` ಫ್ಲ್ಯಾಗ್‌ಗಳು | **ಲೈವ್‌ನಲ್ಲಿ ರನ್ ಮಾಡಲಾಗಿಲ್ಲ** |

## ಕಲಿಕೆಯ ಉದ್ದೇಶಗಳು

- ರೂಟೀನ್ ಎಂದರೇನು ಮತ್ತು ಅದು ಏನಲ್ಲ ಎಂಬುದನ್ನು ವಿವರಿಸಿ.
- ಟ್ರಿಗರ್ ಆಯ್ಕೆಮಾಡಿ (ಒಂದು-ಬಾರಿ, ಮರುಕಳಿಸುವ, ಈವೆಂಟ್) ಮತ್ತು ಅದರ ಮಿತಿಗಳನ್ನು ಪಾಲಿಸಿ.
- ರೂಟೀನ್ ಅನ್ನು YAML ಫೈಲ್ ಆಗಿ ಬರೆಯಿರಿ ಅಥವಾ ಕಮಾಂಡ್ ಲೈನ್ ಅಥವಾ Pythonನಿಂದ ರಚಿಸಿ.
- ರನ್ ಇತಿಹಾಸವನ್ನು ಓದಿ, ರೂಟೀನ್ ಅನ್ನು ವಿರಾಮಗೊಳಿಸಿ ಮತ್ತು **ಅದನ್ನು ಅಳಿಸಿ** ಇದರಿಂದ ಟೋಕನ್‌ಗಳ ಬಳಕೆ ನಿಲ್ಲುತ್ತದೆ.

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

- ಪಾಠಗಳು 1-2 (ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್) ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಸಂದರ್ಭಕ್ಕಾಗಿ, [ಪಾಠ 4](../lesson-4-agentdeployment/README.md) ಮತ್ತು [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ `gpt-5.1` ಡೆಪ್ಲಾಯ್‌ಮೆಂಟ್, ಈ [ಬೆಂಬಲಿತ ಪ್ರದೇಶದಲ್ಲಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North ಅಥವಾ Norway East ಅಲ್ಲ).
- ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ **Foundry User** ಪಾತ್ರ (ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚಿನದು) ಇರಬೇಕು.
- Python 3.12+, Azure CLI (`az login`) ಮತ್ತು Azure Developer CLI (`azd`) ರೂಟೀನ್‌ಗಳ ಎಕ್ಸ್‌ಟೆನ್ಷನ್‌ನೊಂದಿಗೆ: `azd ext install azure.ai.routines`.

> **ವೆಚ್ಚ.** ನೀವು ಅದನ್ನು ಅಳಿಸುವವರೆಗೆ ರೂಟೀನ್ ಪ್ರತಿ ಬಾರಿ ಸಕ್ರಿಯವಾಗುತ್ತಲೇ ಇರುತ್ತದೆ ಮತ್ತು ಪ್ರತಿಯೊಂದು ಸಕ್ರಿಯಗೊಳ್ಳುವಿಕೆಯೂ ಮಾದರಿಯನ್ನು ರನ್ ಮಾಡುತ್ತದೆ. ನೀವು ರಚಿಸುವ ಪ್ರತಿಯೊಂದು ರೂಟೀನ್ ಅನ್ನು ಅಳಿಸಿ. ಮೊದಲು ಮನಸ್ಸಿಗೆ ಬರಬೇಕಾದದ್ದು [ಸ್ವಚ್ಛಗೊಳಿಸುವಿಕೆ](#clean-up) ವಿಭಾಗವೇ ಹೊರತು ಕೊನೆಯಲ್ಲಿ ಅಲ್ಲ.

## 1. ರೂಟೀನ್ ಎಂದರೇನು

ರೂಟೀನ್ ಒಂದು ಸಂಗ್ರಹಿಸಲಾದ ನಿಯಮ: **ಒಂದು ಟ್ರಿಗರ್** ಜೊತೆಗೆ **ಒಂದು ಕ್ರಿಯೆ**. ಟ್ರಿಗರ್ ಸಕ್ರಿಯವಾದಾಗ, ನೀವು ಸಂಗ್ರಹಿಸಿದ ಇನ್‌ಪುಟ್‌ನೊಂದಿಗೆ Foundry ನಿಮ್ಮ ಏಜೆಂಟ್‌ಗೆ ಕರೆ ಮಾಡುತ್ತದೆ. ರೂಟೀನ್ ಎಂದರೆ ಇವುಗಳಲ್ಲ:

| ಇದು ಅಲ್ಲ | ಏಕೆ |
|-----------|-----|
| ಒಂದು [A2A](../lesson-7-multi-agent-a2a/README.md) ಕರೆ | A2A ಎಂದರೆ ನೀವು ಕಾಯುತ್ತಿರುವಾಗ ಒಂದು ಏಜೆಂಟ್ ಮತ್ತೊಂದಕ್ಕೆ ಕರೆ ಮಾಡುವುದು. ರೂಟೀನ್‌ಗೆ ಕರೆ ಮಾಡುವವರಿಲ್ಲ: ನಂತರ ಪ್ಲಾಟ್‌ಫಾರ್ಮ್‌ವೇ ಕರೆ ಮಾಡುತ್ತದೆ. |
| ನಿಮ್ಮ ಯಂತ್ರದಲ್ಲಿನ CI ಕೆಲಸ ಅಥವಾ ಕ್ರಾನ್ | ಇದು Foundryಯಲ್ಲಿ, ಏಜೆಂಟ್‌ನ ಗುರುತನ್ನು ಬಳಸಿ, ನಿಮ್ಮ ಲ್ಯಾಪ್‌ಟಾಪ್ ಆಫ್ ಆಗಿದ್ದರೂ ರನ್ ಆಗುತ್ತದೆ. |
| ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ನ ಸ್ವಂತ ಲೂಪ್ | ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ಗೆ ಕರೆ ಮಾಡಿದಾಗ ಅದು ನಿಮ್ಮ ಕೋಡ್ ಅನ್ನು ರನ್ ಮಾಡುತ್ತದೆ. ರೂಟೀನ್ ನಿರ್ಧರಿಸುವುದು *ಯಾವಾಗ* ಅದಕ್ಕೆ ಕರೆ ಮಾಡಬೇಕೆಂಬುದನ್ನು. ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ಗಳಿಗೆ ಮಾತ್ರ ಇರುವ ರಿಮೈಂಡರ್ ಟೂಲ್ ಏಜೆಂಟ್‌ಗೆ ಬದಲಾಗಿ ತಾನೇ ವೇಳಾಪಟ್ಟಿ ಮಾಡುವ ಅವಕಾಶ ನೀಡುತ್ತದೆ. |

### ಟ್ರಿಗರ್‌ಗಳು

| ಟ್ರಿಗರ್ `type` | ಸಕ್ರಿಯವಾಗುವುದು | ಮಿತಿಗಳು |
|----------------|-------|--------|
| `schedule` | 5 ಕ್ಷೇತ್ರಗಳ ಕ್ರಾನ್ ಅಭಿವ್ಯಕ್ತಿಯಲ್ಲಿ | ರನ್‌ಗಳ ನಡುವೆ ಕನಿಷ್ಠ 5 ನಿಮಿಷಗಳ ಅಂತರ (ಸೇವೆ ತಿರಸ್ಕರಿಸುತ್ತದೆ `*/2 * * * *`); `time_zone` ಅಗತ್ಯವಿರುವ (IANA ಅಥವಾ Windows ಹೆಸರು) |
| `timer` | UTC ಆಫ್‌ಸೆಟ್‌ನೊಂದಿಗೆ ISO 8601 ಸಮಯದಲ್ಲಿ ಒಮ್ಮೆ | ಒಮ್ಮೆ ಮಾತ್ರ; ಮರುಕಳಿಸುವುದಿಲ್ಲ |
| `github_issue` | ಸಮಸ್ಯೆಯನ್ನು ತೆರೆಯುವಾಗ ಅಥವಾ ಮುಚ್ಚುವಾಗ | GitHub ಸಂಪರ್ಕ, ಮಾಲೀಕರು, ರೆಪೊಸಿಟರಿ ಮತ್ತು `issue_event` |
| `custom` (Teams) | ಹೊಸ ಚಾನಲ್ ಸಂದೇಶ ಬಂದಾಗ | Teams ಸಂಪರ್ಕ ಮತ್ತು ಚಾನಲ್ ವಿವರಗಳು ಬೇಕು |

### ಕ್ರಿಯೆ, ಇನ್‌ಪುಟ್ ಮತ್ತು ಗುರುತು

- ಕ್ರಿಯೆಯು `invoke_agent_responses_api` (Responses ಪ್ರೋಟೋಕಾಲ್) ಅಥವಾ `invoke_agent_invocations_api`. ಗುರಿಯನ್ನು ಈ ಕೆಳಗಿನವುಗಳಲ್ಲಿ ಒಂದನ್ನು ಮಾತ್ರ ಬಳಸಿ ನಿಖರವಾಗಿ ಹೆಸರಿಸಿ: `agent_name` ಅಥವಾ `agent_endpoint_id`. ಪ್ರಾಂಪ್ಟ್ ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ಗಳು ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತವೆ; ವರ್ಕ್‌ಫ್ಲೋ ಏಜೆಂಟ್‌ಗಳು ಕಾರ್ಯನಿರ್ವಹಿಸುವುದಿಲ್ಲ.
- `input` ಏಜೆಂಟ್ ಸ್ವೀಕರಿಸುವ ಇನ್‌ಪುಟ್. ಈವೆಂಟ್ ಟ್ರಿಗರ್‌ಗಳಿಗೆ ಈವೆಂಟ್ ಪೇಲೋಡ್ ಅದನ್ನು ಬದಲಾಯಿಸುತ್ತದೆ.
- ಪೂರ್ವನಿಯೋಜಿತವಾಗಿ ರೂಟೀನ್ ರನ್ ಆಗುವುದು **ಏಜೆಂಟ್‌ನ ಗುರುತಿನಲ್ಲಿ**. `authorization.identity: creator` ಅದನ್ನು ನಿಮ್ಮ ಗುರುತಿನಲ್ಲಿ ರನ್ ಮಾಡುತ್ತದೆ, ಆದರೆ ರೂಟೀನ್ ರಚಿಸುವಾಗ ಮಾತ್ರ ನೀವು ಇದನ್ನು ಹೊಂದಿಸಬಹುದು.
- ವಿಫಲವಾದ ಡಿಸ್ಪ್ಯಾಚ್‌ಗಳನ್ನು ಮರುಪ್ರಯತ್ನಿಸಲಾಗುತ್ತದೆ (ಗರಿಷ್ಠ 5 ಪ್ರಯತ್ನಗಳವರೆಗೆ). ಏಜೆಂಟ್ ತನ್ನ ಕೆಲಸವನ್ನು ಮುಗಿಸಿದಾಗಲ್ಲ, 2xx ಸ್ಥಿತಿಯೊಂದಿಗೆ ಏಜೆಂಟ್ ಎಂಡ್‌ಪಾಯಿಂಟ್ ಕರೆಯನ್ನು ಸ್ವೀಕರಿಸಿದಾಗ ರನ್ ಪೂರ್ಣಗೊಂಡಂತೆ ಗುರುತಿಸಲಾಗುತ್ತದೆ.

### YAML ಫೈಲ್ ಅಥವಾ ಕಮಾಂಡ್ ಲೈನ್?

| ಬಳಸಿ | ಯಾವಾಗ |
|-----|------|
| YAML ಫೈಲ್ (`--file`, ಅಥವಾ `manage_routines.py create FILE`) | ಪರಿಶೀಲಿಸಲು ಸುಲಭ, ಪುನರಾವರ್ತಿಸಬಹುದಾದ, ಮೂಲ ಕೋಡ್ ನಿಯಂತ್ರಣದಲ್ಲಿ ಇರಿಸಬಹುದಾದ |
| ಫ್ಲ್ಯಾಗ್‌ಗಳು (`azd ai routine create --trigger ...`) | ತ್ವರಿತ ಪ್ರಯೋಗ |

**ಕ್ಷೇತ್ರಗಳ ಹೆಸರುಗಳು ಟೂಲ್‌ನಿಂದ ಟೂಲ್‌ಗೆ ಬದಲಾಗುತ್ತವೆ.** ಇಲ್ಲಿರುವ ಫೈಲ್‌ಗಳು [`routines/`](../../../lesson-10-routines/routines) camelCase ಹೆಸರುಗಳನ್ನು ಬಳಸುತ್ತವೆ `azd` ನಿರೀಕ್ಷಿಸುತ್ತದೆ (`cronExpression`, `timeZone`, `agentName`). `azd` ತಿರಸ್ಕರಿಸಲಾಯಿತು snake_case ನಲ್ಲಿ `--file` ನಮ್ಮ ಪರೀಕ್ಷೆಯಲ್ಲಿ. REST API ಮತ್ತು Python SDK ಬಳಸುವುದು snake_case (`cron_expression`), ಆದ್ದರಿಂದ `manage_routines.py` ನಿಮಗಾಗಿ ಪರಿವರ್ತಿಸುತ್ತದೆ.

## 2. ಗುರಿ ಏಜೆಂಟ್ ರಚಿಸಿ

ಮಾದರಿ ಏಜೆಂಟ್ ಸೂಚನೆಗಳನ್ನು ಮಾತ್ರ ಹೊಂದಿದೆ: ಕೆಲವು ಟಿಪ್ಪಣಿಗಳನ್ನು ಮೂರು ಬುಲೆಟ್‌ಗಳಿರುವ ಸ್ಟ್ಯಾಂಡ್‌ಅಪ್ ಸಾರಾಂಶವಾಗಿ ಪರಿವರ್ತಿಸುತ್ತದೆ. ಎಂಡ್‌ಪಾಯಿಂಟ್ ಹೊಂದಿಸಿ, ನಂತರ ಅದನ್ನು ರಚಿಸಿ.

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

## 3. ಕಳುಹಿಸದೆ ರೂಟೀನ್‌ನ ಪೂರ್ವವೀಕ್ಷಣೆ ನೋಡಿ

`--dry-run` ಫೈಲ್ ಅನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ (ಕ್ರಾನ್‌ನ ಕನಿಷ್ಠ ಅವಧಿ, ಸಮಯ ವಲಯ, ಒಂದು ಟ್ರಿಗರ್, ಒಂದು ಏಜೆಂಟ್ ಕ್ಷೇತ್ರ) ಮತ್ತು SDK ಬಾಡಿಯನ್ನು ತೋರಿಸುತ್ತದೆ. ಯಾವುದನ್ನೂ ರಚಿಸುವುದಿಲ್ಲ.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ಐದು ನಿಮಿಷಗಳ ನಂತರ ಒಮ್ಮೆ ರನ್ ಮಾಡಿ

`--run-in-minutes` ಫೈಲ್‌ನಲ್ಲಿರುವ ಪ್ಲೇಸ್‌ಹೋಲ್ಡರ್ ದಿನಾಂಕವನ್ನು UTCಯಲ್ಲಿ "ಈಗಿನಿಂದ N ನಿಮಿಷಗಳ ನಂತರ" ಎಂದು ಬದಲಾಯಿಸುತ್ತದೆ.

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

ರಚಿಸಿದ ತಕ್ಷಣ, `runs` ಈಗಾಗಲೇ ಒಂದು ರನ್ ತೋರಿಸುತ್ತದೆ, `Running` ಹಂತದಲ್ಲಿ `queued`. ಸಮಯ ಕಳೆದ ನಂತರ ಮತ್ತೆ ರನ್ ಮಾಡಿ: ಅದು `Finished` / `completed`ಆಗುತ್ತದೆ, ಜೊತೆಗೆ `attempt_source` `timer_delivery`, ಒಂದು `response_id` ಮತ್ತು ಒಂದು `task_id`. ನಮ್ಮ ಪರೀಕ್ಷೆಯಲ್ಲಿ ರನ್ ಅದರ ಟ್ರಿಗರ್ ಸಮಯದ ಸುಮಾರು ಒಂದು ಸೆಕೆಂಡ್ ನಂತರ ಮುಗಿಯಿತು.

ಬೇಡಿಕೆಯ ಮೇರೆಗೆ ರೂಟೀನ್ ಅನ್ನು ಸಕ್ರಿಯಗೊಳಿಸಿ `dispatch`; ಇನ್‌ಪುಟ್ ಈ ರನ್‌ಗೆ ಮಾತ್ರ ಅನ್ವಯಿಸುತ್ತದೆ:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. ವೇಳಾಪಟ್ಟಿಯಲ್ಲಿ ರನ್ ಮಾಡಿ, ನಂತರ ವಿರಾಮಗೊಳಿಸಿ

ವಾರದ ದಿನಗಳ ರೂಟೀನ್ ರಚಿಸಿ, ಅದನ್ನು ಪಟ್ಟಿ ಮಾಡಿ, ನಂತರ ನಿಷ್ಕ್ರಿಯಗೊಳಿಸಿ ಮತ್ತು ಮತ್ತೆ ಸಕ್ರಿಯಗೊಳಿಸಿ. ನಿಷ್ಕ್ರಿಯಗೊಳಿಸಿದ ರೂಟೀನ್ ಎಂದಿಗೂ ಸಕ್ರಿಯವಾಗುವುದಿಲ್ಲ.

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

ಎರಡು `*.disabled.yaml` ಫೈಲ್‌ಗಳು ಬಳಸಿ ರಚಿಸಿದ ರೂಟೀನ್‌ಗಳನ್ನು ತೋರಿಸುತ್ತವೆ `enabled: false`: ಶುಕ್ರವಾರದ ವಾರಾಂತ್ಯದ ಸಾರಾಂಶ ಮತ್ತು `authorization.identity: creator`ಬಳಸುವ ಒಂದು. ಅವುಗಳನ್ನು ನಿಷ್ಕ್ರಿಯ ಸ್ಥಿತಿಯಲ್ಲಿ ರಚಿಸಿ, ಅವುಗಳನ್ನು ಓದಲು `show`ಬಳಸಿ, ಮತ್ತು ನೀವು ಉದ್ದೇಶಿಸಿದಾಗ ಮಾತ್ರ ಸಕ್ರಿಯಗೊಳಿಸಿ.

## 6. ಇದರೊಂದಿಗೆ ಅದೇ ರೀತಿ `azd`

`azd` ಅದೇ ಫೈಲ್‌ಗಳನ್ನು ಓದುತ್ತದೆ. ಕಮಾಂಡ್‌ಗಳಿಗೆ ಪ್ರಾಜೆಕ್ಟ್ ಎಂಡ್‌ಪಾಯಿಂಟ್ ಬೇಕು (`-p`, ಅಥವಾ `azd ai project set`) ಮತ್ತು ಸೈನ್ ಇನ್ ಆಗಿರುವ `az` ಸೆಷನ್. ನಿಧಾನಗತಿಯ ಯಂತ್ರದಲ್ಲಿ, Azure CLI ಟೋಕನ್ ಕ್ಯಾಶ್ ಆಗುವವರೆಗೆ ಸೈನ್-ಇನ್ ದೋಷದಿಂದ ಮೊದಲ ಕರೆ ವಿಫಲವಾಗಬಹುದು; `az account get-access-token` ಒಮ್ಮೆ ರನ್ ಮಾಡಿ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.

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

ತ್ವರಿತ ಪ್ರಯೋಗಗಳಿಗಾಗಿ ಫ್ಲ್ಯಾಗ್‌ಗಳನ್ನು ಬಳಸಬಹುದು, ಉದಾಹರಣೆಗೆ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. ಟ್ರಿಗರ್ ಪ್ರಕಾರ, ಕ್ರಿಯೆ ಪ್ರಕಾರ ಮತ್ತು ಡಿಸ್ಪ್ಯಾಚ್ ಗುರುತನ್ನು ರಚಿಸುವಾಗ ಮಾತ್ರ ಹೊಂದಿಸಬಹುದು; `update` ಉಳಿದವುಗಳನ್ನು ಬದಲಾಯಿಸುತ್ತದೆ. ಸಂಪೂರ್ಣ ಪಟ್ಟಿಗಾಗಿ ರನ್ ಮಾಡಿ `azd ai routine create --help` .

## ಸ್ವಚ್ಛಗೊಳಿಸುವಿಕೆ

ಅಳಿಸಿ **ಮೊದಲು ರೂಟೀನ್‌ಗಳನ್ನು, ನಂತರ ಏಜೆಂಟ್ ಅನ್ನು**. ಬಿಟ್ಟುಹೋದ ರೂಟೀನ್ ಅಸ್ತಿತ್ವದಲ್ಲಿಲ್ಲದ ಏಜೆಂಟ್‌ಗೆ ಕರೆ ಮಾಡುತ್ತಲೇ ಇರುತ್ತದೆ, ಅಥವಾ ಅದು ಅಸ್ತಿತ್ವದಲ್ಲಿದ್ದರೆ ಟೋಕನ್‌ಗಳನ್ನು ಬಳಸುತ್ತಲೇ ಇರುತ್ತದೆ. ರಚನೆಯೇ ಆಗದ ಹೆಸರುಗಳಿಗೆ ಸರಳವಾಗಿ "not found" ಎಂದು ವರದಿಯಾಗುತ್ತದೆ.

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

`list` ಏಜೆಂಟ್ ಅನ್ನು ಅಳಿಸುವ ಮೊದಲು ನಿಮ್ಮದಾದ ಯಾವುದೂ ಇಲ್ಲ ಎಂದು ತೋರಿಸಬೇಕು.

## ಆಫ್‌ಲೈನ್ ಭಾಗಗಳನ್ನು ಪರೀಕ್ಷಿಸಿ

ರೆಪೊಸಿಟರಿಯ ರೂಟ್‌ನಿಂದ: `python -m unittest discover -v -s tests -p test_routines.py`. ಇದಕ್ಕೆ Azure ಪ್ರವೇಶದ ಅಗತ್ಯವಿಲ್ಲ.

## ದೋಷನಿವಾರಣೆ

| ಲಕ್ಷಣ | ಕಾರಣ ಮತ್ತು ಪರಿಹಾರ |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | ಕ್ರಾನ್ ಮಧ್ಯಂತರ 5 ನಿಮಿಷಕ್ಕಿಂತ ಕಡಿಮೆಯಿದೆ. ಇದನ್ನು ಬಳಸಿ `*/5` ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚು ಸಮಯದ ಮಧ್ಯಂತರ ಬಳಸಿ. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | ನೀವು `azd` ರಚನೆ ಕಮಾಂಡ್‌ಗೆ ಒಂದು snake_case ಫೈಲ್ ನೀಡಿದ್ದೀರಿ. camelCase ಬಳಸಿ, ಅಥವಾ ಇದನ್ನು ಬಳಸಿ ರಚಿಸಿ `manage_routines.py`. |
| `azd` ಇದರೊಂದಿಗೆ ವಿಫಲವಾಗುತ್ತದೆ `AzureDeveloperCLICredential: exit status 1` | ನಿಧಾನವಾದ `az` ಟೋಕನ್ ಪಡೆಯುವಿಕೆ. ರನ್ ಮಾಡಿ `az account get-access-token` ಒಮ್ಮೆ, ನಂತರ ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ. |
| `azd ai routine list` "No routines found" ಎಂದು ಹೇಳುತ್ತದೆ | ಸೇವೆಯಲ್ಲಿ ರೂಟೀನ್‌ಗಳಿದ್ದಾಗ 1.0.0ರಲ್ಲಿ ಕಂಡುಬಂದಿದೆ. ಇದನ್ನು ಬಳಸಿ `python manage_routines.py list`. |
| ಒಂದು-ಬಾರಿಯ ರೂಟೀನ್ ಎಂದಿಗೂ ಸಕ್ರಿಯವಾಗುವುದಿಲ್ಲ | `at` ಹಿಂದಿನ ಸಮಯದಲ್ಲಿದೆ, UTC ಆಫ್‌ಸೆಟ್ ಇಲ್ಲ, ಅಥವಾ ರೂಟೀನ್ ನಿಷ್ಕ್ರಿಯವಾಗಿದೆ. |
| ರನ್‌ನ `response_id` | ಪಡೆಯುವಾಗ 404 `runs` ಬದಲಿಗೆ ರನ್ ದಾಖಲೆಯನ್ನು ಓದಿ. |
| ಅನುಮತಿ ದೋಷ | ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ ನಿಮಗೆ Foundry User ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೆಚ್ಚಿನ ಪಾತ್ರದ ಅಗತ್ಯವಿದೆ. |

## ಮುಂದಿನ ಹಂತಗಳು

- ರೂಟೀನ್ ರನ್‌ಗಳು, ವೆಚ್ಚ ಮತ್ತು ವೈಫಲ್ಯಗಳನ್ನು ಇಲ್ಲಿ ಗಮನಿಸಿ [ಪಾಠ 12: ಉತ್ಪಾದನಾ ಮೇಲ್ವಿಚಾರಣೆ](../lesson-12-production-monitoring/README.md).
- ಏಜೆಂಟ್‌ನಿಂದ ಏಜೆಂಟ್‌ಗೆ ಕರೆಗಳನ್ನು ಇದರೊಂದಿಗೆ ಹೋಲಿಸಿ [ಪಾಠ 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ಮೂಲಗಳು

- [ರೂಟೀನ್‌ಗಳೊಂದಿಗೆ ಏಜೆಂಟ್‌ಗಳನ್ನು ರನ್ ಮಾಡಿ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ ರಿಮೈಂಡರ್ ಟೂಲ್ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->