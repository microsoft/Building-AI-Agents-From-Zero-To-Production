# ಪಾಠ 12: ಉತ್ಪಾದನೆಯಲ್ಲಿ ಏಜೆಂಟ್‌ಗಳನ್ನು ಮೇಲ್ವಿಚಾರಣೆ ಮಾಡುವುದು (ಟ್ರೇಸಿಂಗ್, KQL, ನಿರಂತರ ಮೌಲ್ಯಮಾಪನ)

> **ಸ್ಥಿತಿ:** 10 ಡಿಸೆಂಬರ್ 2026ರಂದು ಪರಿಶೀಲಿಸಲಾಗಿದೆ. ಸರ್ವರ್-ಸೈಡ್ ಟ್ರೇಸಿಂಗ್ ಸಾಮಾನ್ಯ ಲಭ್ಯತೆಯಲ್ಲಿದೆ; ಕ್ಲೈಂಟ್-ಸೈಡ್
> ಟ್ರೇಸಿಂಗ್, ನಿರಂತರ ಮೌಲ್ಯಮಾಪನ ಮತ್ತು ಮೌಲ್ಯಮಾಪನ ಎಚ್ಚರಿಕೆಗಳು **(ಪೂರ್ವವೀಕ್ಷಣೆ)**. ನಡೆಸಿದ ಹಂತಗಳು
> ಲೈವ್ Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ **ಏನನ್ನು ಮೌಲ್ಯೀಕರಿಸಲಾಗಿದೆ**.

[ಪಾಠ 3](../lesson-3-agent-evals/README.md) ಪ್ರಾರಂಭಿಸುವ ಮೊದಲು ಏಜೆಂಟ್ ಅನ್ನು ಮೌಲ್ಯಮಾಪನ ಮಾಡುವುದನ್ನು ನಿಮಗೆ ಕಲಿಸಿತು ಮತ್ತು
ಅವಲೋಕನವನ್ನು ಪರಿಚಯಿಸಿತು. ಈ ಪಾಠವು **ಪ್ರಾರಂಭಿಸಿದ ನಂತರ**: ನಿಜವಾದ ಬಳಕೆದಾರರು ಏನನ್ನು
ಅನುಭವಿಸುತ್ತಾರೆ, ಅದು ಎಷ್ಟು ವೇಗವಾಗಿದೆ ಮತ್ತು ಎಷ್ಟು ವೆಚ್ಚವಾಗುತ್ತದೆ, ಹಾಗೂ ಗುಣಮಟ್ಟದಲ್ಲಿ ಏರುಪೇರು ಆಗುತ್ತಿದೆಯೇ ಎಂಬುದನ್ನು ಲಾಗ್‌ಗಳನ್ನು ಕೈಯಾರೆ ಓದದೆ ತಿಳಿದುಕೊಳ್ಳುವುದರ ಕುರಿತು.

## ನೀವು ಏನು ಕಲಿಯುವಿರಿ

- ಕಾರ್ಯಸ್ಥಳ-ಆಧಾರಿತ **Application Insights** ಸಂಪನ್ಮೂಲವನ್ನು Foundry ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ಸಂಪರ್ಕಿಸಿ; ಹೀಗೆ ಪ್ರತಿ ಏಜೆಂಟ್ ರನ್ ಟ್ರೇಸ್‌ಗಳನ್ನು ಉತ್ಪಾದಿಸುತ್ತದೆ.
- ನಿಮ್ಮದೇ ಕೋಡ್ ಮತ್ತು ಏಜೆಂಟ್ ರನ್ ಒಂದೇ ಟ್ರೇಸ್ ID ಹಂಚಿಕೊಳ್ಳುವಂತೆ **ಕ್ಲೈಂಟ್-ಸೈಡ್ ಟ್ರೇಸಿಂಗ್** (ಪೂರ್ವವೀಕ್ಷಣೆ) ಸೇರಿಸಿ.
- ಟೆಲಿಮೆಟ್ರಿಯನ್ನು **KQL**: ಬಳಸಿ ಪ್ರಶ್ನಿಸಿ: ಇತ್ತೀಚಿನ ರನ್‌ಗಳು, ಲೇಟೆನ್ಸಿ ಪರ್ಸೆಂಟೈಲ್‌ಗಳು, ದೋಷದ ಪ್ರಮಾಣ, ಟೋಕನ್ ಬಳಕೆ ಮತ್ತು ವೆಚ್ಚ.
- ಒಂದು **ನಿರಂತರ ಮೌಲ್ಯಮಾಪನ ನಿಯಮ** (ಪೂರ್ವವೀಕ್ಷಣೆ) ಸೇರಿಸಿ; ಆಗ ಲೈವ್ ಪ್ರತಿಕ್ರಿಯೆಗಳ ಮಾದರಿಯನ್ನು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಅಂಕೀಕರಿಸಲಾಗುತ್ತದೆ, ನಂತರ ಆ ಅಂಕಗಳನ್ನು ಓದಿ.
- ಏನು `azd ai agent monitor` ಮಾಡುತ್ತದೆ (ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ಗಳಿಗೆ ಮಾತ್ರ) ಮತ್ತು ಎಚ್ಚರಿಕೆಗಳು ಎಲ್ಲಿ ಬರುತ್ತವೆ ಎಂಬುದನ್ನು ತಿಳಿಯಿರಿ.

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

- ಪಾಠಗಳು 1–3 ಮುಗಿದಿರಬೇಕು; ಇದರೊಂದಿಗೆ Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್ ಮತ್ತು `gpt-5.1` ಡಿಪ್ಲಾಯ್‌ಮೆಂಟ್ ಇರಬೇಕು; `az login` ಮುಗಿದಿರಬೇಕು.
- Python 3.12+ ಮತ್ತು `pip install -r requirements.txt` ರೆಪೊಸಿಟರಿಯ ಮೂಲ ಡೈರೆಕ್ಟರಿಯಲ್ಲಿ ಇರಬೇಕು; ಜೊತೆಗೆ
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights ಸಂಪನ್ಮೂಲ ಮತ್ತು Log Analytics ಕಾರ್ಯಸ್ಥಳವನ್ನು ರಚಿಸುವ ಹಕ್ಕುಗಳು, **Log Analytics Reader**
  ಪ್ರಶ್ನೆಗಳನ್ನು ಚಲಾಯಿಸಲು ಅವುಗಳ ಮೇಲೆ, ಮತ್ತು **Foundry User** ಪ್ರಾಜೆಕ್ಟ್‌ನ ನಿರ್ವಹಿತ ಗುರುತಿಗಾಗಿ (ಮೌಲ್ಯಮಾಪನ ನಿಯಮಗಳಿಗೆ ಅಗತ್ಯವಿದೆ).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ಮತ್ತು ಪ್ಲೇಸ್‌ಹೋಲ್ಡರ್‌ಗಳನ್ನು ಭರ್ತಿ ಮಾಡಿ.

## 1. Application Insights ಅನ್ನು ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ಸಂಪರ್ಕಿಸಿ

Log Analytics ಕಾರ್ಯಸ್ಥಳ ಮತ್ತು ಕಾರ್ಯಸ್ಥಳ-ಆಧಾರಿತ Application Insights ಸಂಪನ್ಮೂಲವನ್ನು ರಚಿಸಿ, ನಂತರ ಅದನ್ನು ಸಂಪರ್ಕಿಸಿ:
Foundry ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಆಯ್ಕೆಮಾಡಿ **ಕಾರ್ಯಾಚರಣೆ > ನಿರ್ವಹಣೆ** (ಅಥವಾ **ಬಿಲ್ಡ್ > ಏಜೆಂಟ್‌ಗಳು > ಟ್ರೇಸ್‌ಗಳು**) ಮತ್ತು **ಸಂಪರ್ಕಿಸಿ** ಒಂದು
Application Insights ಸಂಪನ್ಮೂಲ. ನಂತರ ಪ್ರಾಂಪ್ಟ್ ಮತ್ತು ಹೋಸ್ಟ್ ಮಾಡಲಾದ ಏಜೆಂಟ್‌ಗಳ ಸರ್ವರ್-ಸೈಡ್ ಟ್ರೇಸ್‌ಗಳು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಹರಿಯುತ್ತವೆ;
ನೀವು ಯಾವುದೇ ಕೋಡ್ ಸೇರಿಸಬೇಕಿಲ್ಲ.

ಪೋರ್ಟಲ್ ಇದನ್ನು ಒಂದೇ ಕ್ಲಿಕ್‌ನಲ್ಲಿ ಮಾಡುತ್ತದೆ. ಇದನ್ನು ಸ್ಕ್ರಿಪ್ಟ್ ಮೂಲಕ ಮಾಡಲು, ಸಂಪನ್ಮೂಲಗಳನ್ನು ಬಳಸಿ ರಚಿಸಿ `az`, ನಂತರ ಪ್ರಾಜೆಕ್ಟ್
ವರ್ಗದ ಸಂಪರ್ಕವನ್ನು ಸೇರಿಸಿ `AppInsights` (ಸಂಪರ್ಕವು ARM‌ನಲ್ಲಿ ಪ್ರಾಜೆಕ್ಟ್‌ನ ಚೈಲ್ಡ್ ಆಗಿರುತ್ತದೆ):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

ಸಂಪರ್ಕ ಸ್ಟ್ರಿಂಗ್ ಅನ್ನು ಇದರಲ್ಲಿ ಇರಿಸಿ `.env` ಹೀಗೆ `APPLICATIONINSIGHTS_CONNECTION_STRING` ಮತ್ತು ಕಾಂಪೊನೆಂಟ್‌ನ ARM ID ಅನ್ನು ಹೀಗೆ ಇರಿಸಿ
`APPINSIGHTS_RESOURCE_ID`. App Insights ಸಂಪನ್ಮೂಲವನ್ನು ರಚಿಸುವಾಗ ನಿಮ್ಮ ಸಂಪನ್ಮೂಲ ಗುಂಪಿನಲ್ಲಿ *ವೈಫಲ್ಯ ವೈಪರೀತ್ಯಗಳು* ಸ್ಮಾರ್ಟ್-ಡಿಟೆಕ್ಟರ್
ಎಚ್ಚರಿಕೆ ನಿಯಮವೂ ರಚನೆಯಾಗುತ್ತದೆ; ಅದನ್ನು [ಸ್ವಚ್ಛಗೊಳಿಸಿ](#clean-up).

## 2. ಏಜೆಂಟ್ ರಚಿಸಿ ಮತ್ತು ಟ್ರೇಸ್‌ಗಳನ್ನು ಹೊರಸೂಸಿ

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ಕ್ಲೈಂಟ್-ಸೈಡ್ ಟ್ರೇಸಿಂಗ್, **ಪೂರ್ವವೀಕ್ಷಣೆ**) Azure Monitor ಎಕ್ಸ್‌ಪೋರ್ಟರ್ ಅನ್ನು ಸಂರಚಿಸುತ್ತದೆ, ಮೂರು
ಪ್ರಶ್ನೆಗಳನ್ನು ಪ್ರಾಜೆಕ್ಟ್‌ನ Responses ಎಂಡ್‌ಪಾಯಿಂಟ್ ಮೂಲಕ ಕೇಳಿ, ಒಂದು **ಟ್ರೇಸ್ ID**. ವಿನಂತಿಗಳು
ಎಂಡ್‌ಪಾಯಿಂಟ್ ಮೂಲಕವೇ ಹೋಗಬೇಕು ಮತ್ತು ಅದರಲ್ಲಿ `agent_reference`ಇಲ್ಲದಿದ್ದರೆ ನಿರಂತರ ಮೌಲ್ಯಮಾಪನಕ್ಕೆ ಅವು ಕಾಣಿಸುವುದಿಲ್ಲ.
ಪ್ರಾಂಪ್ಟ್‌ಗಳು ಮತ್ತು ಉತ್ತರಗಳನ್ನು **ರೆಕಾರ್ಡ್** ಮಾಡಲಾಗುವುದಿಲ್ಲ; ನೀವು `--record-content`ನೀಡದಿದ್ದರೆ. ಇದನ್ನು ಅಭಿವೃದ್ಧಿಯಲ್ಲಿದ್ದಾಗ ಮಾತ್ರ ಬಳಸಿ.
`--entra-auth` ಸಂಪರ್ಕ-ಸ್ಟ್ರಿಂಗ್ ಕೀ ಬದಲಿಗೆ ನಿಮ್ಮ Entra ಗುರುತನ್ನು ಬಳಸಿ ಎಕ್ಸ್‌ಪೋರ್ಟ್ ಮಾಡುತ್ತದೆ (ಲೈವ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ).

Application Insights‌ನಲ್ಲಿ ಟೆಲಿಮೆಟ್ರಿ ಕಾಣಿಸಿಕೊಳ್ಳಲು ಕೆಲವು ನಿಮಿಷಗಳು ಬೇಕಾಗುತ್ತವೆ. ಒಮ್ಮೆ ಕಾಯ್ದು, ನಂತರ ಪ್ರಶ್ನಿಸಿ. ನೀವು
Application Insights ಅನ್ನು ಸಂಪರ್ಕಿಸಿದ ತಕ್ಷಣ, ಸರ್ವರ್-ಸೈಡ್ ಸ್ಪ್ಯಾನ್‌ಗಳನ್ನು ಅದಕ್ಕೆ ರವಾನಿಸಲು ಸೇವೆ ಆರಂಭವಾಗಲು ಹಲವು ನಿಮಿಷಗಳು ಬೇಕಾಗಬಹುದು:
ಲೈವ್ ಪರಿಶೀಲನೆಯಲ್ಲಿ, ಸಂಪರ್ಕಿಸಿದ ತಕ್ಷಣ ಕಳುಹಿಸಿದ ಮೊದಲ ಮೂರು ರನ್‌ಗಳಲ್ಲಿ ಕ್ಲೈಂಟ್-ಸೈಡ್ ಸ್ಪ್ಯಾನ್‌ಗಳು ಮಾತ್ರ ಬಂದವು, ಆದರೆ
ನಂತರ ಕಳುಹಿಸಿದ ರನ್‌ಗಳಲ್ಲಿ ಎರಡೂ ವಿಧದ ಸ್ಪ್ಯಾನ್‌ಗಳು ಬಂದವು. ಸರ್ವರ್-ಸೈಡ್ ಸ್ಪ್ಯಾನ್‌ಗಳು ಕಾಣಿಸದಿದ್ದರೆ, ಸ್ವಲ್ಪ ಕಾದು ಇನ್ನಷ್ಟು ಪ್ರಶ್ನೆಗಳನ್ನು ಕಳುಹಿಸಿ.

## 3. KQL ಬಳಸಿ ಟೆಲಿಮೆಟ್ರಿಯನ್ನು ಪ್ರಶ್ನಿಸಿ

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

ಮೇಲಿನ ಬೆಲೆಗಳು ಕೇವಲ ಪ್ಲೇಸ್‌ಹೋಲ್ಡರ್‌ಗಳು; Foundry ಬೆಲೆಗಳ ಪುಟದಲ್ಲಿರುವ ಪ್ರಸ್ತುತ ಅಂಕಿಗಳನ್ನು ಬಳಸಿ.
ಏಜೆಂಟ್ ಸ್ಪ್ಯಾನ್‌ಗಳು `dependencies` ಟೇಬಲ್‌ನಲ್ಲಿ ಸೇರುತ್ತವೆ. ಪ್ರಶ್ನೆಗಳು ಬಳಸುವ, ಲೈವ್ ರನ್‌ನಲ್ಲಿ ಗಮನಿಸಿದ ಎಲ್ಲ ಕ್ಷೇತ್ರಗಳು:

| ಇದರಲ್ಲಿನ ಕ್ಷೇತ್ರ `customDimensions` | ಅರ್ಥ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | ಯಾವ ಏಜೆಂಟ್ ಮತ್ತು ಆವೃತ್ತಿ ಸ್ಪ್ಯಾನ್ ಅನ್ನು ಉತ್ಪಾದಿಸಿತು |
| `gen_ai.request.model`, `gen_ai.response.model` | ಕೇಳಿದ ಮಾದರಿ ಮತ್ತು ಉತ್ತರಿಸಿದ ಮಾದರಿ (ಪ್ರತಿಕ್ರಿಯೆಯಲ್ಲಿ ದಿನಾಂಕದ ಪ್ರತ್ಯಯ ಇರುತ್ತದೆ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ಪ್ರತಿ ಮಾದರಿ ಕರೆಗಿನ ಟೋಕನ್‌ಗಳು, `chat` ಸ್ಪ್ಯಾನ್‌ಗಳಲ್ಲಿ |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ಟ್ರೇಸ್ ಅನ್ನು ಸಂಭಾಷಣೆ ಅಥವಾ ಪ್ರತಿಕ್ರಿಯೆಯೊಂದಿಗೆ ಜೋಡಿಸಿ |

ಜನರಿಗೆ ಆಶ್ಚರ್ಯ ಉಂಟುಮಾಡುವ ಎರಡು ಸಂಗತಿಗಳು:

- **ಪ್ರತಿ ರನ್ ಎರಡು ಬಾರಿ ಕಾಣಿಸುತ್ತದೆ.** ಸೇವೆಯು `invoke_agent <name>:<version>` ಅನ್ನು ಹೊರಸೂಸುತ್ತದೆ ಮತ್ತು ಕ್ಲೈಂಟ್-ಸೈಡ್ ಟ್ರೇಸಿಂಗ್ ಇದ್ದಾಗ,
  ನಿಮ್ಮ ಪ್ರಕ್ರಿಯೆಯು `invoke_agent <name>`ಅನ್ನು ಹೊರಸೂಸುತ್ತದೆ. ಸೇವೆಯ ಸ್ಪ್ಯಾನ್‌ನಲ್ಲಿ `gen_ai.agent.version`ಇರುತ್ತದೆ; ರನ್, ಪ್ರಮಾಣ ಮತ್ತು
  ದೋಷದ ಪ್ರಶ್ನೆಗಳು ಪ್ರತಿ ರನ್ ಅನ್ನು ಒಮ್ಮೆ ಮಾತ್ರ ಎಣಿಸಲು ಆ ಸ್ಪ್ಯಾನ್ ಅನ್ನು ಮಾತ್ರ ಬಳಸುತ್ತವೆ.
- **ಮಾದರಿಯ ಹೆಸರುಗಳಲ್ಲಿ ದಿನಾಂಕದ ಪ್ರತ್ಯಯ ಇರುತ್ತದೆ** (ಉದಾಹರಣೆಗೆ `gpt-5.1-2025-11-13`), ಆದ್ದರಿಂದ ಡಿಪ್ಲಾಯ್‌ಮೆಂಟ್ ಹೆಸರಿನ ಬದಲು ಮಾದರಿಯ ಆಧಾರದಲ್ಲಿ ಗುಂಪುಮಾಡಿ.

ಲೈವ್ ರನ್‌ನಲ್ಲಿ ಗಮನಿಸಿದದ್ದು (3 ಪ್ರಶ್ನೆಗಳು): `chat` p50 ಸುಮಾರು 1.7 ಸೆಕೆಂಡ್, ಸೇವೆಯ `invoke_agent` p50 ಸುಮಾರು 2.5 ಸೆಕೆಂಡ್, ಮತ್ತು
266 ಇನ್‌ಪುಟ್ ಹಾಗೂ 505 ಔಟ್‌ಪುಟ್ ಟೋಕನ್‌ಗಳು. ಯಾವುದೂ ವಿಫಲವಾಗದ ಕಾರಣ ದೋಷದ ಪ್ರಶ್ನೆಯು ಯಾವುದೇ ಸಾಲುಗಳನ್ನು ಹಿಂತಿರುಗಿಸಲಿಲ್ಲ. ಟೂಲ್-ಕಾಲ್
ವೈಫಲ್ಯದ ಪ್ರಶ್ನೆಗಳನ್ನು (`execute_tool`) ಅದೇ ರೀತಿಯಲ್ಲಿ ಬರೆಯಲಾಗಿದೆ, ಆದರೆ ಅವುಗಳನ್ನು **ಲೈವ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ**: ಡೆಮೊ ಏಜೆಂಟ್‌ನಲ್ಲಿ ಯಾವುದೇ ಟೂಲ್‌ಗಳಿಲ್ಲ.

## 4. ನಿರಂತರ ಮೌಲ್ಯಮಾಪನದಿಂದ ಲೈವ್ ಟ್ರಾಫಿಕ್‌ಗೆ ಅಂಕ ನೀಡಿ (ಪೂರ್ವವೀಕ್ಷಣೆ)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

ನಿಯಮವು ಯಾವಾಗ ಕಾರ್ಯಗತಗೊಳ್ಳುತ್ತದೆ ಎಂದರೆ `responseCompleted`ಪ್ರತಿಕ್ರಿಯೆಗಳ ನಿರ್ದಿಷ್ಟ ಶೇಕಡಾವಾರು ಮಾದರಿಯನ್ನು ತೆಗೆದುಕೊಳ್ಳುತ್ತದೆ (`--sampling-rate`) ಮತ್ತು ಇದರ ಮೂಲಕ ವೆಚ್ಚಕ್ಕೆ ಮಿತಿ ವಿಧಿಸುತ್ತದೆ
`--max-hourly-runs` (ಸೇವೆಯ ಡೀಫಾಲ್ಟ್ ಪ್ರತಿ ಗಂಟೆಗೆ 100 ರನ್‌ಗಳು). ಮಾದರಿಯಾಗಿ ಆಯ್ಕೆಯಾದ ಪ್ರತಿ ಪ್ರತಿಕ್ರಿಯೆಯು ಒಂದು ಮೌಲ್ಯಮಾಪನ
ರನ್ ಆಗುತ್ತದೆ; ಅದಕ್ಕೆ ಮೌಲ್ಯಮಾಪಕರು ಅಂಕ ನೀಡುತ್ತಾರೆ (ಡೀಫಾಲ್ಟ್: ಪ್ರಸ್ತುತತೆ, ಕಾರ್ಯ ಪಾಲನೆ, ಹಿಂಸಾಚಾರ). ನೈಜ
ಟ್ರಾಫಿಕ್‌ನಲ್ಲಿ ಕಡಿಮೆ ಮಾದರಿ ದರ ಬಳಸಿ. ಒಂದು `scheduled` ವೇರಿಯಂಟ್ (`--interval-hours`, `--max-traces`) ಇತ್ತೀಚಿನ ಟ್ರೇಸ್‌ಗಳಿಗೆ ಟೈಮರ್ ಆಧಾರದಲ್ಲಿ ಅಂಕ ನೀಡುತ್ತದೆ; ಇದು
**ಪೂರ್ವವೀಕ್ಷಣೆಯಲ್ಲಿದೆ** ಮತ್ತು ಇದನ್ನು **ಲೈವ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ**.

ಲೈವ್ ಫಲಿತಾಂಶ: ಮೂರು ಪ್ರತಿಕ್ರಿಯೆಗಳಿಂದ ಮೂರು ಪೂರ್ಣಗೊಂಡ ರನ್‌ಗಳು ಬಂದವು. ಏಜೆಂಟ್ ಸರಿಯಾಗಿ
ನಿರಾಕರಿಸಿದ ವಿಷಯೇತರ ವಿನಂತಿಗೆ ಪ್ರಸ್ತುತತೆಯಲ್ಲಿ 1.0 ಅಂಕ ಬಂದು, ಆ ಮಿತಿ ಪರೀಕ್ಷೆಯಲ್ಲಿ ವಿಫಲವಾಯಿತು. ವೈಫಲ್ಯಗಳ ಮೇಲೆ ಕ್ರಮ ಕೈಗೊಳ್ಳುವ ಮೊದಲು ಅವನ್ನು ಓದಬೇಕು ಎಂಬುದನ್ನು ಇದು ನೆನಪಿಸುತ್ತದೆ:
ನಿರಾಕರಿಸುವುದೇ ಸರಿಯಾದ ವರ್ತನೆಯಾಗಿರಬಹುದು.

**ಯಾವ API?** ಕೋರ್ಸ್ ಬಳಸುವುದು `openai_client.evals.create` ಜೊತೆಗೆ `project_client.evaluation_rules.create_or_update`
ಏಕೆಂದರೆ ಇಂದು Learn‌ನ ನಿರಂತರ ಮೌಲ್ಯಮಾಪನ ಪುಟದಲ್ಲಿ ಅದನ್ನೇ ದಾಖಲಿಸಲಾಗಿದೆ. OpenAI SDK ಒಂದು
`DeprecationWarning` Evals API ಅನ್ನು ಅಪ್ರಚಲಿತಗೊಳಿಸಲಾಗಿದೆ ಎಂದು ತೋರಿಸುತ್ತದೆ, ಮತ್ತು Learn ಅದನ್ನು ಉಲ್ಲೇಖಿಸುವುದಿಲ್ಲ. ಪುಟವನ್ನು ಮತ್ತೆ ಪರಿಶೀಲಿಸಿ
ಇದರ ಆಧಾರದಲ್ಲಿ ನಿರ್ಮಿಸುವ ಮೊದಲು; ಬದಲಿಗೆ ಯಾವುದನ್ನು ಬಳಸಬೇಕೆಂದು ಈ ಪಾಠ ಊಹಿಸುವುದಿಲ್ಲ.

## 5. ಇದರೊಂದಿಗೆ ಲೈವ್ ಲಾಗ್‌ಗಳನ್ನು ವೀಕ್ಷಿಸಿ `azd ai agent monitor`

ಒಂದು **ಹೋಸ್ಟ್ ಮಾಡಲಾದ** ಏಜೆಂಟ್‌ಗಾಗಿ (ಪಾಠಗಳು 4, 5 ಮತ್ತು 8ರಲ್ಲಿ) ನೀವು ಕಂಟೇನರ್ ಲಾಗ್‌ಗಳನ್ನು ಸ್ಟ್ರೀಮ್ ಮಾಡಬಹುದು:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ಈ ಪಾಠದಲ್ಲಿನ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗೆ ಇದು ಕೆಲಸ ಮಾಡುವುದಿಲ್ಲ. ಫ್ಲ್ಯಾಗ್‌ಗಳನ್ನು `azd ai agent monitor
--help` (azd agents 1.3.1) ಗೆ ಹೋಲಿಸಿ ಪರಿಶೀಲಿಸಲಾಯಿತು, ಆದರೆ ಆಜ್ಞೆಯನ್ನು **ಲೈವ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ**.

## 6. ಎಚ್ಚರಿಕೆಗಳು ಮತ್ತು ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ (ಮುಂದೇನು)

ಲೈವ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸದಿದ್ದರೂ, Application Insights ರಚಿಸುವಾಗ ಒಂದು *ವೈಫಲ್ಯ ವೈಪರೀತ್ಯಗಳ* ಎಚ್ಚರಿಕೆ ನಿಯಮವೂ ರಚನೆಯಾಗುತ್ತದೆ.
Foundryಯ **ಬಿಲ್ಡ್ > ಏಜೆಂಟ್‌ಗಳು > ಮೇಲ್ವಿಚಾರಣೆ** ಟ್ಯಾಬ್‌ನಲ್ಲಿ ಮರುಕಳಿಸುವ ಮೌಲ್ಯಮಾಪನಗಳು, ನಿಗದಿತ ರೆಡ್ ಟೀಮಿಂಗ್ (ಪೂರ್ವವೀಕ್ಷಣೆ)
ಮತ್ತು ಮೌಲ್ಯಮಾಪನ ಎಚ್ಚರಿಕೆಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)ಕಾಣಿಸುತ್ತವೆ. ನಿಮ್ಮದೇ KQL (ಉದಾಹರಣೆಗೆ, ದೋಷದ ಪ್ರಮಾಣವು
ಒಂದು ಮಿತಿಗಿಂತ ಹೆಚ್ಚಿರುವುದು) ಆಧಾರಿತ Azure Monitor ಎಚ್ಚರಿಕೆ ನಿಯಮಗಳು ಮುಂದಿನ ಹಂತ; ಅವನ್ನು ಇಲ್ಲಿನ ಪ್ರಶ್ನೆಗಳಿಂದ `kql_queries.py`.

## ಏನನ್ನು ಮೌಲ್ಯೀಕರಿಸಲಾಗಿದೆ

10 ಡಿಸೆಂಬರ್ 2026ರಂದು azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ಮತ್ತು openai 3.63.0 ಬಳಸಿ, ಲೈವ್ ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ ಮೌಲ್ಯೀಕರಿಸಲಾಗಿದೆ:
ಸಂಪನ್ಮೂಲಗಳು, ಪ್ರಾಜೆಕ್ಟ್ ಸಂಪರ್ಕವನ್ನು ರಚಿಸುವುದು, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ಮತ್ತು `errors` ನಲ್ಲಿ ಅಂತಿಮ ಫಿಲ್ಟರ್‌ನೊಂದಿಗೆ `gen_ai.agent.version`, ಪರಿಶೀಲಿಸಲಾಗಿದೆ
ಎರಡೂ ವಿಧದ ಸ್ಪ್ಯಾನ್‌ಗಳ ಕಚ್ಚಾ ಎಣಿಕೆಗೆ ಹೋಲಿಸಿ; `trace`, `latency` ಮತ್ತು `tokens` ಹಿಂದಿನ ರನ್‌ನಲ್ಲಿ),
`create_evaluation_rule.py` (ಮೌಲ್ಯಮಾಪಕರು, ನಿರಂತರ, ಪಟ್ಟಿ, ಫಲಿತಾಂಶಗಳು, ವಿರಾಮ, ಪುನರಾರಂಭ, ಅಳಿಸುವಿಕೆ) ಮತ್ತು ಸ್ವಚ್ಛಗೊಳಿಸುವಿಕೆ.
ಈ `errors` ಪ್ರಶ್ನೆಯು ಯಾವುದೇ ಸಾಲುಗಳನ್ನು ಹಿಂತಿರುಗಿಸಲಿಲ್ಲ; ಯಾವುದೂ ವಿಫಲವಾಗದ ಕಾರಣ ಅದರ ವೈಫಲ್ಯದ ಮಾರ್ಗವನ್ನು ಲೈವ್‌ನಲ್ಲಿ ಪರೀಕ್ಷಿಸಲಾಗಿಲ್ಲ.
**ಲೈವ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ:** ನಿಗದಿತ ನಿಯಮ, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ಟೂಲ್-ಕಾಲ್ ವೈಫಲ್ಯದ ಪ್ರಶ್ನೆಗಳು, ಎಚ್ಚರಿಕೆ ನಿಯಮಗಳು ಮತ್ತು ಪೋರ್ಟಲ್ ವೀಕ್ಷಣೆಗಳು. ಇದರಲ್ಲಿನ ಆಫ್‌ಲೈನ್ ಪರೀಕ್ಷೆಗಳಿಗೆ
`tests/test_production_monitoring.py` ನೆಟ್‌ವರ್ಕ್ ಅಗತ್ಯವಿಲ್ಲ.

## ಸ್ವಚ್ಛಗೊಳಿಸುವಿಕೆ

ಈ ಕ್ರಮದಲ್ಲಿ ಅಳಿಸಿ. ಬಿಲ್ಲಿಂಗ್ ನಿಲ್ಲಿಸಲು ಮೊದಲು ನಿಗದಿತ ನಿಯಮಗಳನ್ನು ಅಳಿಸಿ:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## ಸಮಸ್ಯೆ ನಿವಾರಣೆ

| ಲಕ್ಷಣ | ಪರಿಹಾರ |
|---|---|
| ಪ್ರಶ್ನೆಗಳು ಯಾವುದೇ ಸಾಲುಗಳನ್ನು ಹಿಂತಿರುಗಿಸುವುದಿಲ್ಲ | ರನ್ ನಂತರ ಕೆಲವು ನಿಮಿಷ ಕಾಯಿರಿ; ಸಮಯದ ವ್ಯಾಪ್ತಿಯನ್ನು ಮತ್ತು `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ಯಂತ್ರ ನಿಧಾನವಾಗಿದ್ದರೆ; ಇದನ್ನು ಹೊಂದಿಸಿ `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| ಮೌಲ್ಯಮಾಪನ ರನ್‌ಗಳು ವಿಫಲವಾಗಿ ಮುಗಿಯುತ್ತವೆ | ಪ್ರಾಜೆಕ್ಟ್‌ನ Responses ಎಂಡ್‌ಪಾಯಿಂಟ್ ಮೂಲಕ ಏಜೆಂಟ್‌ಗೆ ಕರೆ ಮಾಡಿ ಮತ್ತು `agent_reference`. |
| ಮೌಲ್ಯಮಾಪನ ನಿಯಮಕ್ಕೆ ಅನುಮತಿ ನಿರಾಕರಿಸಲಾಗಿದೆ | ಪ್ರಾಜೆಕ್ಟ್‌ನ ನಿರ್ವಹಿತ ಗುರುತಿಗೆ **Foundry User** Foundry ಸಂಪನ್ಮೂಲದಲ್ಲಿ ನೀಡಿ. |
| ಪ್ರಶ್ನೆಗೆ ಅನುಮತಿ ನಿರಾಕರಿಸಲಾಗಿದೆ | ಸೇರಿಸಿ **Log Analytics Reader** (ಮತ್ತು ಸಂರಕ್ಷಿತ ಟೇಬಲ್‌ಗಳಿಗೆ Privileged Monitoring Data Reader). |
| ಪ್ರಶ್ನೆ APIಯಿಂದ HTTP 429 | ಸಹಾಯಕವು ಕಾಯುವ ಅವಧಿಯನ್ನು ಹೆಚ್ಚಿಸಿ ಮರುಪ್ರಯತ್ನಿಸುತ್ತದೆ; ಸಮಯದ ವ್ಯಾಪ್ತಿಯನ್ನು ಕಡಿಮೆ ಮಾಡಿ. |
| ಎಣಿಕೆಗಳು ದ್ವಿಗುಣವಾಗಿ ಕಾಣುತ್ತವೆ | ನೀವು ಕ್ಲೈಂಟ್ ಮತ್ತು ಸೇವೆಯ ಸ್ಪ್ಯಾನ್‌ಗಳನ್ನು ಎಣಿಸುತ್ತಿದ್ದೀರಿ; ಇದನ್ನು ಆಧರಿಸಿ ಫಿಲ್ಟರ್ ಮಾಡಿ `gen_ai.agent.version`. |

## ಮೂಲಗಳು

- [Foundry ಏಜೆಂಟ್‌ಗಳಿಗೆ ಟ್ರೇಸಿಂಗ್ ಹೊಂದಿಸಿ](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ಕ್ಲೈಂಟ್-ಸೈಡ್ ಟ್ರೇಸಿಂಗ್ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [ನಿರಂತರ ಮತ್ತು ನಿಗದಿತ ಮೌಲ್ಯಮಾಪನ (ಪೂರ್ವವೀಕ್ಷಣೆ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ಏಜೆಂಟ್‌ಗಳ ಮೇಲ್ವಿಚಾರಣಾ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## ಮುಂದಿನ ಹಂತಗಳು

- ಇದರಲ್ಲಿನ ಏಜೆಂಟ್ ಅನ್ನು ಸುಧಾರಿಸಲು ಈ ಸಂಕೇತಗಳನ್ನು ಬಳಸಿ [ಪಾಠ 9](../../../lesson-9-agent-optimizer).
- ಮೌಲ್ಯಮಾಪನಗಳ ಆಧಾರದಲ್ಲಿ ಬಿಡುಗಡೆಗಳನ್ನು ಅನುಮೋದಿಸಿ, ಸುರಕ್ಷಿತವಾಗಿ ಬಿಡುಗಡೆ ಮಾಡಿ; ಇದನ್ನು [ಪಾಠ 13](../../../lesson-13-agent-cicd).
- ಇದರೊಂದಿಗೆ ಮರುಕಳಿಸುವ ಅಥವಾ ಈವೆಂಟ್-ಚಾಲಿತ ರನ್‌ಗಳನ್ನು ನಿಗದಿಪಡಿಸಿ [ಪಾಠ 10: ರೂಟೀನ್‌ಗಳು](../lesson-10-routines/README.md) (ಪೂರ್ವವೀಕ್ಷಣೆ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->