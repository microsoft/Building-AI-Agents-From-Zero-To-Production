# ਪਾਠ 12: ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਏਜੰਟਾਂ ਦੀ ਨਿਗਰਾਨੀ (ਟ੍ਰੇਸਿੰਗ, KQL, ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ)

> **ਸਥਿਤੀ:** 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚਿਆ ਗਿਆ। ਸਰਵਰ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ ਆਮ ਤੌਰ 'ਤੇ ਉਪਲਬਧ ਹੈ; ਕਲਾਇੰਟ-ਸਾਈਡ
> ਟ੍ਰੇਸਿੰਗ, ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਅਤੇ Evaluation Alerts **(ਪੂਰਵਦਰਸ਼ਨ)**. ਜੋ ਕਦਮ ਚਲਾਏ ਗਏ ਸਨ
> ਲਾਈਵ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਦੇ ਖ਼ਿਲਾਫ਼, ਉਹ ਇੱਥੇ ਦਿੱਤੇ ਹਨ **ਕੀ ਜਾਂਚਿਆ ਗਿਆ**.

[ਪਾਠ 3](../lesson-3-agent-evals/README.md) ਤੁਹਾਨੂੰ ਏਜੰਟ ਨੂੰ ਲਾਂਚ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਉਸਦਾ ਮੁਲਾਂਕਣ ਕਰਨਾ ਸਿਖਾਇਆ ਸੀ ਅਤੇ
ਨਿਰੀਖਣਯੋਗਤਾ ਬਾਰੇ ਜਾਣੂ ਕਰਵਾਇਆ ਸੀ। ਇਹ ਪਾਠ ਇਸ ਬਾਰੇ ਹੈ ਕਿ **ਲਾਂਚ ਤੋਂ ਬਾਅਦ**: ਤੁਹਾਨੂੰ ਪਤਾ ਲੱਗੇ ਕਿ ਅਸਲ ਵਰਤੋਂਕਾਰ ਕੀ
ਅਨੁਭਵ ਕਰਦੇ ਹਨ, ਇਹ ਕਿੰਨਾ ਤੇਜ਼ ਅਤੇ ਕਿੰਨਾ ਮਹਿੰਗਾ ਹੈ, ਅਤੇ ਕੀ ਗੁਣਵੱਤਾ ਵਿੱਚ ਗਿਰਾਵਟ ਆਉਂਦੀ ਹੈ—ਬਿਨਾਂ ਹੱਥੀਂ ਲੌਗ ਪੜ੍ਹੇ।

## ਤੁਸੀਂ ਕੀ ਸਿੱਖੋਗੇ

- ਇੱਕ ਵਰਕਸਪੇਸ-ਆਧਾਰਿਤ **Application Insights** ਸਰੋਤ ਨੂੰ Foundry ਪ੍ਰੋਜੈਕਟ ਨਾਲ ਜੋੜੋ, ਤਾਂ ਜੋ ਹਰ ਏਜੰਟ ਰਨ ਟ੍ਰੇਸ ਤਿਆਰ ਕਰੇ।
- ਸ਼ਾਮਲ ਕਰੋ **ਕਲਾਇੰਟ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ** (ਪੂਰਵਦਰਸ਼ਨ) ਤਾਂ ਜੋ ਤੁਹਾਡਾ ਆਪਣਾ ਕੋਡ ਅਤੇ ਏਜੰਟ ਰਨ ਇੱਕੋ ਟ੍ਰੇਸ ID ਸਾਂਝੀ ਕਰਨ।
- ਟੈਲੀਮੈਟਰੀ ਨੂੰ **KQL**: ਨਾਲ ਪੁੱਛਗਿੱਛ ਕਰੋ—ਹਾਲੀਆ ਰਨ, ਲੇਟੈਂਸੀ ਪਰਸੈਂਟਾਈਲ, ਗਲਤੀ ਦਰ, ਟੋਕਨ ਵਰਤੋਂ ਅਤੇ ਲਾਗਤ।
- ਜੋੜੋ **ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਨਿਯਮ** (ਪੂਰਵਦਰਸ਼ਨ) ਤਾਂ ਜੋ ਲਾਈਵ ਜਵਾਬਾਂ ਦੇ ਨਮੂਨੇ ਨੂੰ ਆਪਣੇ ਆਪ ਅੰਕ ਦਿੱਤੇ ਜਾਣ, ਫਿਰ ਉਹ ਅੰਕ ਪੜ੍ਹੋ।
- ਜਾਣੋ ਕਿ `azd ai agent monitor` ਕੀ ਕਰਦਾ ਹੈ (ਸਿਰਫ਼ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ) ਅਤੇ ਚੇਤਾਵਨੀਆਂ ਕਿੱਥੇ ਕੰਮ ਆਉਂਦੀਆਂ ਹਨ।

## ਮੁੱਢਲੀਆਂ ਲੋੜਾਂ

- ਪਾਠ 1-3 ਪੂਰੇ ਕੀਤੇ ਹੋਣ; ਇੱਕ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ, ਜਿਸ ਵਿੱਚ `gpt-5.1` ਡਿਪਲੌਇਮੈਂਟ ਹੋਵੇ; `az login` ਪੂਰਾ।
- Python 3.12+ ਅਤੇ `pip install -r requirements.txt` ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਮੁੱਖ ਫੋਲਡਰ ਵਿੱਚ, ਨਾਲ ਹੀ
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights ਸਰੋਤ ਅਤੇ Log Analytics ਵਰਕਸਪੇਸ ਬਣਾਉਣ ਦੇ ਅਧਿਕਾਰ, **Log Analytics Reader**
  ਉਨ੍ਹਾਂ 'ਤੇ ਪੁੱਛਗਿੱਛਾਂ ਚਲਾਉਣ ਲਈ, ਅਤੇ **Foundry User** ਪ੍ਰੋਜੈਕਟ ਦੀ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ ਲਈ (ਜਿਸਦੀ ਮੁਲਾਂਕਣ ਨਿਯਮਾਂ ਨੂੰ ਲੋੜ ਹੈ).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ਅਤੇ ਪਲੇਸਹੋਲਡਰ ਭਰੋ।

## 1. Application Insights ਨੂੰ ਪ੍ਰੋਜੈਕਟ ਨਾਲ ਜੋੜੋ

ਇੱਕ Log Analytics ਵਰਕਸਪੇਸ ਅਤੇ ਵਰਕਸਪੇਸ-ਆਧਾਰਿਤ Application Insights ਸਰੋਤ ਬਣਾਓ, ਫਿਰ ਇਸਨੂੰ ਜੋੜੋ:
Foundry ਪੋਰਟਲ ਵਿੱਚ **ਸੰਚਾਲਨ > ਪ੍ਰਬੰਧਕ** (ਜਾਂ **ਬਣਾਓ > ਏਜੰਟ > ਟ੍ਰੇਸ**) ਚੁਣੋ ਅਤੇ **ਜੋੜੋ** ਇੱਕ
Application Insights ਸਰੋਤ। ਇਸ ਤੋਂ ਬਾਅਦ ਪ੍ਰੌੰਪਟ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ ਸਰਵਰ-ਸਾਈਡ ਟ੍ਰੇਸ ਆਪਣੇ ਆਪ ਭੇਜੇ ਜਾਂਦੇ ਹਨ;
ਤੁਹਾਨੂੰ ਕੋਈ ਕੋਡ ਜੋੜਨ ਦੀ ਲੋੜ ਨਹੀਂ।

ਪੋਰਟਲ ਇਹ ਕੰਮ ਇੱਕ ਕਲਿੱਕ ਵਿੱਚ ਕਰਦਾ ਹੈ। ਇਸਨੂੰ ਸਕ੍ਰਿਪਟ ਰਾਹੀਂ ਕਰਨ ਲਈ, ਸਰੋਤ ਬਣਾਓ `az`ਨਾਲ, ਫਿਰ ਇੱਕ ਪ੍ਰੋਜੈਕਟ
ਕਨੈਕਸ਼ਨ ਸ਼੍ਰੇਣੀ ਦਾ `AppInsights` (ਕਨੈਕਸ਼ਨ ARM ਵਿੱਚ ਪ੍ਰੋਜੈਕਟ ਦਾ ਚਾਈਲਡ ਹੁੰਦਾ ਹੈ):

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

ਕਨੈਕਸ਼ਨ ਸਟ੍ਰਿੰਗ ਇੱਥੇ ਰੱਖੋ `.env` ਵਜੋਂ `APPLICATIONINSIGHTS_CONNECTION_STRING` ਅਤੇ ਕੰਪੋਨੈਂਟ ਦੀ ARM ID ਇੱਥੇ
`APPINSIGHTS_RESOURCE_ID`। App Insights ਸਰੋਤ ਬਣਾਉਣ ਨਾਲ ਤੁਹਾਡੇ ਸਰੋਤ ਸਮੂਹ ਵਿੱਚ ਇੱਕ *Failure Anomalies* ਸਮਾਰਟ-ਡਿਟੈਕਟਰ
ਚੇਤਾਵਨੀ ਨਿਯਮ ਵੀ ਬਣਦਾ ਹੈ; ਇਸਨੂੰ ਇੱਥੇ ਯਾਦ ਰੱਖੋ [ਸਾਫ਼-ਸਫ਼ਾਈ](#clean-up).

## 2. ਏਜੰਟ ਬਣਾਓ ਅਤੇ ਟ੍ਰੇਸ ਭੇਜੋ

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (ਕਲਾਇੰਟ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ, **ਪੂਰਵਦਰਸ਼ਨ**) Azure Monitor ਐਕਸਪੋਰਟਰ ਨੂੰ ਕੌਂਫਿਗਰ ਕਰਦਾ ਹੈ, ਤਿੰਨ
ਸਵਾਲ ਪ੍ਰੋਜੈਕਟ ਦੇ Responses ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਪੁੱਛਦਾ ਹੈ ਅਤੇ **ਟ੍ਰੇਸ ID**. ਬੇਨਤੀਆਂ ਇਸ ਰਾਹੀਂ ਜਾਣੀਆਂ ਚਾਹੀਦੀਆਂ ਹਨ
ਇੱਕ ਵਾਲਾ ਪ੍ਰੋਜੈਕਟ ਐਂਡਪੌਇੰਟ `agent_reference`ਨਹੀਂ ਤਾਂ ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਉਨ੍ਹਾਂ ਨੂੰ ਨਹੀਂ ਦੇਖ ਸਕਦਾ।
ਪ੍ਰੌੰਪਟ ਅਤੇ ਜਵਾਬ **ਨਹੀਂ** ਰਿਕਾਰਡ ਕੀਤੇ ਜਾਂਦੇ, ਜਦ ਤੱਕ ਤੁਸੀਂ `--record-content`ਪਾਸ ਨਾ ਕਰੋ; ਇਸਨੂੰ ਸਿਰਫ਼ ਵਿਕਾਸ ਦੌਰਾਨ ਵਰਤੋ।
`--entra-auth` ਕਨੈਕਸ਼ਨ-ਸਟ੍ਰਿੰਗ ਕੁੰਜੀ ਦੀ ਬਜਾਏ ਤੁਹਾਡੀ Entra ਪਛਾਣ ਨਾਲ ਨਿਰਯਾਤ ਕਰਦਾ ਹੈ (ਲਾਈਵ ਜਾਂਚਿਆ ਨਹੀਂ ਗਿਆ).

ਟੈਲੀਮੈਟਰੀ ਨੂੰ Application Insights ਵਿੱਚ ਦਿਖਣ ਲਈ ਕੁਝ ਮਿੰਟ ਲੱਗਦੇ ਹਨ। ਇੱਕ ਵਾਰ ਉਡੀਕ ਕਰੋ, ਫਿਰ ਪੁੱਛਗਿੱਛ ਕਰੋ। ਤੁਹਾਡੇ
Application Insights ਜੋੜਨ ਤੋਂ ਤੁਰੰਤ ਬਾਅਦ, ਸੇਵਾ ਨੂੰ ਸਰਵਰ-ਸਾਈਡ ਸਪੈਨ ਇਸ ਵੱਲ ਭੇਜਣ ਸ਼ੁਰੂ ਕਰਨ ਵਿੱਚ ਕਈ ਮਿੰਟ ਲੱਗ ਸਕਦੇ ਹਨ:
ਲਾਈਵ ਜਾਂਚ ਵਿੱਚ, ਜੋੜਨ ਤੋਂ ਤੁਰੰਤ ਬਾਅਦ ਭੇਜੇ ਪਹਿਲੇ ਤਿੰਨ ਰਨ ਵਿੱਚ ਸਿਰਫ਼ ਕਲਾਇੰਟ-ਸਾਈਡ ਸਪੈਨ ਸਨ, ਅਤੇ
ਬਾਅਦ ਵਿੱਚ ਭੇਜੇ ਰਨ ਵਿੱਚ ਦੋਵੇਂ ਕਿਸਮਾਂ ਦੇ ਸਪੈਨ ਸਨ। ਜੇ ਸਰਵਰ-ਸਾਈਡ ਸਪੈਨ ਨਾ ਦਿਸਣ, ਤਾਂ ਥੋੜ੍ਹੀ ਦੇਰ ਉਡੀਕਣ ਤੋਂ ਬਾਅਦ ਹੋਰ ਸਵਾਲ ਭੇਜੋ।

## 3. KQL ਨਾਲ ਟੈਲੀਮੈਟਰੀ ਦੀ ਪੁੱਛਗਿੱਛ ਕਰੋ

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

ਉੱਪਰ ਦਿੱਤੀਆਂ ਕੀਮਤਾਂ ਸਿਰਫ਼ ਪਲੇਸਹੋਲਡਰ ਹਨ; Foundry ਕੀਮਤ ਪੰਨੇ ਤੋਂ ਮੌਜੂਦਾ ਅੰਕੜੇ ਵਰਤੋ।
ਏਜੰਟ ਸਪੈਨ ਇਸ ਟੇਬਲ ਵਿੱਚ ਆਉਂਦੇ ਹਨ `dependencies` । ਪੁੱਛਗਿੱਛਾਂ ਵਿੱਚ ਵਰਤੇ ਖੇਤਰ, ਜੋ ਸਾਰੇ ਲਾਈਵ ਰਨ ਵਿੱਚ ਵੇਖੇ ਗਏ:

| ਵਿੱਚ ਖੇਤਰ `customDimensions` | ਅਰਥ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | ਕਿਹੜੇ ਏਜੰਟ ਅਤੇ ਵਰਜ਼ਨ ਨੇ ਸਪੈਨ ਤਿਆਰ ਕੀਤਾ |
| `gen_ai.request.model`, `gen_ai.response.model` | ਮਾਡਲ ਜਿਸਨੂੰ ਪੁੱਛਿਆ ਗਿਆ ਅਤੇ ਜਿਸਨੇ ਜਵਾਬ ਦਿੱਤਾ (ਜਵਾਬ ਵਿੱਚ ਮਿਤੀ ਦਾ ਪਿਛੇਤਰ ਹੁੰਦਾ ਹੈ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ਹਰ ਮਾਡਲ ਕਾਲ ਲਈ ਟੋਕਨ, `chat` ਸਪੈਨਾਂ ਉੱਤੇ |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ਟ੍ਰੇਸ ਨੂੰ ਗੱਲਬਾਤ ਜਾਂ ਜਵਾਬ ਨਾਲ ਜੋੜੋ |

ਦੋ ਗੱਲਾਂ ਲੋਕਾਂ ਨੂੰ ਹੈਰਾਨ ਕਰਦੀਆਂ ਹਨ:

- **ਹਰ ਰਨ ਦੋ ਵਾਰ ਦਿਸਦਾ ਹੈ।.** ਸੇਵਾ ਭੇਜਦੀ ਹੈ `invoke_agent <name>:<version>` ਅਤੇ, ਕਲਾਇੰਟ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ ਨਾਲ,
  ਤੁਹਾਡੀ ਪ੍ਰਕਿਰਿਆ ਭੇਜਦੀ ਹੈ `invoke_agent <name>`। ਸੇਵਾ ਸਪੈਨ ਵਿੱਚ `gen_ai.agent.version`ਹੁੰਦਾ ਹੈ; ਰਨ, ਮਾਤਰਾ ਅਤੇ
  ਗਲਤੀ ਵਾਲੀਆਂ ਪੁੱਛਗਿੱਛਾਂ ਵਿੱਚ ਹਰ ਰਨ ਨੂੰ ਸਿਰਫ਼ ਇੱਕ ਵਾਰ ਗਿਣਣ ਲਈ ਸਿਰਫ਼ ਉਹੀ ਰੱਖਿਆ ਜਾਂਦਾ ਹੈ।
- **ਮਾਡਲ ਦੇ ਨਾਵਾਂ ਨਾਲ ਮਿਤੀ ਦਾ ਪਿਛੇਤਰ ਹੁੰਦਾ ਹੈ** (ਉਦਾਹਰਨ ਲਈ `gpt-5.1-2025-11-13`), ਇਸ ਲਈ ਮਾਡਲ ਅਨੁਸਾਰ ਸਮੂਹ ਬਣਾਓ, ਡਿਪਲੌਇਮੈਂਟ ਨਾਮ ਅਨੁਸਾਰ ਨਹੀਂ।

ਲਾਈਵ ਰਨ ਵਿੱਚ ਵੇਖਿਆ ਗਿਆ (3 ਸਵਾਲ): `chat` p50 ਲਗਭਗ 1.7 ਸਕਿੰਟ, ਸੇਵਾ `invoke_agent` p50 ਲਗਭਗ 2.5 ਸਕਿੰਟ, ਅਤੇ
266 ਇਨਪੁੱਟ ਅਤੇ 505 ਆਉਟਪੁੱਟ ਟੋਕਨ। ਗਲਤੀ ਵਾਲੀ ਪੁੱਛਗਿੱਛ ਨੇ ਕੋਈ ਕਤਾਰ ਨਹੀਂ ਦਿੱਤੀ ਕਿਉਂਕਿ ਕੁਝ ਵੀ ਅਸਫਲ ਨਹੀਂ ਹੋਇਆ। ਟੂਲ-ਕਾਲ
ਅਸਫਲਤਾ ਪੁੱਛਗਿੱਛਾਂ (`execute_tool`) ਇਸੇ ਤਰੀਕੇ ਨਾਲ ਲਿਖੀਆਂ ਜਾਂਦੀਆਂ ਹਨ, ਪਰ ਉਨ੍ਹਾਂ ਦੀ **ਲਾਈਵ ਜਾਂਚ ਨਹੀਂ ਹੋਈ**: ਡੈਮੋ ਏਜੰਟ ਕੋਲ ਕੋਈ ਟੂਲ ਨਹੀਂ ਹਨ।

## 4. ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਨਾਲ ਲਾਈਵ ਟ੍ਰੈਫ਼ਿਕ ਨੂੰ ਅੰਕ ਦਿਓ (ਪੂਰਵਦਰਸ਼ਨ)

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

ਨਿਯਮ ਇਸ ਵੇਲੇ ਚਾਲੂ ਹੁੰਦਾ ਹੈ `responseCompleted`, ਜਵਾਬਾਂ ਦਾ ਇੱਕ ਪ੍ਰਤੀਸ਼ਤ ਨਮੂਨੇ ਵਜੋਂ ਲੈਂਦਾ ਹੈ (`--sampling-rate`) ਅਤੇ ਲਾਗਤ ਦੀ ਹੱਦ ਇਸ ਨਾਲ ਰੱਖਦਾ ਹੈ
`--max-hourly-runs` (ਸੇਵਾ ਦਾ ਮੂਲ ਸੈੱਟਅੱਪ ਇੱਕ ਘੰਟੇ ਵਿੱਚ 100 ਰਨ ਹੈ). ਹਰ ਨਮੂਨੇ ਵਾਲਾ ਜਵਾਬ ਇੱਕ ਮੁਲਾਂਕਣ
ਰਨ ਬਣ ਜਾਂਦਾ ਹੈ, ਜਿਸਨੂੰ ਮੁਲਾਂਕਣਕਰਤਾ ਅੰਕ ਦਿੰਦੇ ਹਨ (ਮੂਲ ਰੂਪ ਵਿੱਚ: ਸਾਰਥਕਤਾ, ਕਾਰਜ-ਪਾਲਣਾ, ਹਿੰਸਾ). ਅਸਲ
ਟ੍ਰੈਫ਼ਿਕ ਵਿੱਚ ਘੱਟ ਨਮੂਨਾ ਦਰ ਵਰਤੋ। ਇੱਕ `scheduled` ਵੇਰੀਐਂਟ (`--interval-hours`, `--max-traces`) ਟਾਈਮਰ ਦੇ ਆਧਾਰ 'ਤੇ ਹਾਲੀਆ ਟ੍ਰੇਸਾਂ ਨੂੰ ਅੰਕ ਦਿੰਦਾ ਹੈ; ਇਹ
**ਪੂਰਵਦਰਸ਼ਨ** ਹੈ ਅਤੇ ਇਸਦੀ **ਲਾਈਵ ਜਾਂਚ ਨਹੀਂ ਹੋਈ**.

ਲਾਈਵ ਨਤੀਜਾ: ਤਿੰਨ ਜਵਾਬਾਂ ਨੇ ਤਿੰਨ ਪੂਰੇ ਹੋਏ ਰਨ ਬਣਾਏ। ਵਿਸ਼ੇ ਤੋਂ ਬਾਹਰ ਵਾਲੀ ਬੇਨਤੀ, ਜਿਸਨੂੰ ਏਜੰਟ ਨੇ ਸਹੀ ਤਰ੍ਹਾਂ
ਇਨਕਾਰ ਕੀਤਾ ਸੀ, ਉਸਨੂੰ ਸਾਰਥਕਤਾ ਵਿੱਚ 1.0 ਅੰਕ ਮਿਲਿਆ ਅਤੇ ਉਹ ਉਸ ਹੱਦ 'ਤੇ ਅਸਫਲ ਰਹੀ। ਇਹ ਯਾਦ ਦਿਵਾਉਂਦਾ ਹੈ ਕਿ ਕਾਰਵਾਈ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ
ਅਸਫਲਤਾਵਾਂ ਪੜ੍ਹੋ: ਇਨਕਾਰ ਕਰਨਾ ਸਹੀ ਵਿਹਾਰ ਹੋ ਸਕਦਾ ਹੈ।

**ਕਿਹੜਾ API?** ਕੋਰਸ ਵਰਤਦਾ ਹੈ `openai_client.evals.create` ਨਾਲ `project_client.evaluation_rules.create_or_update`
ਕਿਉਂਕਿ ਅੱਜ Learn ਦਾ ਨਿਰੰਤਰ-ਮੁਲਾਂਕਣ ਪੰਨਾ ਇਹੀ ਦਸਤਾਵੇਜ਼ ਕਰਦਾ ਹੈ। OpenAI SDK ਇਹ ਸੁਨੇਹਾ ਦਿਖਾਉਂਦਾ ਹੈ
`DeprecationWarning` ਕਿ Evals API ਬਰਤਰਫ਼ ਹੈ, ਅਤੇ Learn ਇਸਦਾ ਜ਼ਿਕਰ ਨਹੀਂ ਕਰਦਾ। ਪੰਨੇ ਨੂੰ ਦੁਬਾਰਾ ਜਾਂਚੋ
ਇਸ 'ਤੇ ਨਿਰਭਰ ਹੋ ਕੇ ਕੁਝ ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ; ਇਹ ਪਾਠ ਕਿਸੇ ਬਦਲ ਦੀ ਅਟਕਲ ਨਹੀਂ ਲਗਾਉਂਦਾ।

## 5. ਲਾਈਵ ਲੌਗ ਇੱਥੇ ਵੇਖੋ `azd ai agent monitor`

ਇੱਕ **ਹੋਸਟ ਕੀਤੇ** ਏਜੰਟ ਲਈ (ਪਾਠ 4, 5 ਅਤੇ 8 ਵਿੱਚ) ਤੁਸੀਂ ਕੰਟੇਨਰ ਲੌਗ ਸਟ੍ਰੀਮ ਕਰ ਸਕਦੇ ਹੋ:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ਇਹ ਇਸ ਪਾਠ ਦੇ ਪ੍ਰੌੰਪਟ ਏਜੰਟ ਲਈ ਕੰਮ ਨਹੀਂ ਕਰਦਾ। ਫਲੈਗਾਂ ਦੀ ਜਾਂਚ ਕੀਤੀ ਗਈ ਸੀ `azd ai agent monitor
--help` (azd agents 1.3.1 ਨਾਲ) ਪਰ ਕਮਾਂਡ ਦੀ **ਲਾਈਵ ਜਾਂਚ ਨਹੀਂ ਹੋਈ**.

## 6. ਚੇਤਾਵਨੀਆਂ ਅਤੇ ਡੈਸ਼ਬੋਰਡ (ਅੱਗੇ ਕਿੱਥੇ)

ਲਾਈਵ ਜਾਂਚ ਨਹੀਂ ਹੋਈ, ਸਿਵਾਏ ਇਸਦੇ ਕਿ Application Insights ਬਣਾਉਣ ਨਾਲ ਇੱਕ *Failure Anomalies* ਚੇਤਾਵਨੀ ਨਿਯਮ ਵੀ ਬਣਦਾ ਹੈ।
Foundry ਦਾ **ਬਣਾਓ > ਏਜੰਟ > ਨਿਗਰਾਨੀ** ਟੈਬ ਵਿੱਚ ਮੁੜ-ਮੁੜ ਹੋਣ ਵਾਲੇ ਮੁਲਾਂਕਣ, ਤਹਿ ਕੀਤੀ ਰੈੱਡ ਟੀਮਿੰਗ (ਪੂਰਵਦਰਸ਼ਨ)
ਅਤੇ Evaluation Alerts (ਪੂਰਵਦਰਸ਼ਨ)। ਤੁਹਾਡੀਆਂ ਆਪਣੀਆਂ KQL ਪੁੱਛਗਿੱਛਾਂ ਉੱਤੇ Azure Monitor ਚੇਤਾਵਨੀ ਨਿਯਮ, (ਉਦਾਹਰਨ ਲਈ ਗਲਤੀ ਦਰ ਇਸ ਤੋਂ ਵੱਧ ਹੋਵੇ
ਇੱਕ ਹੱਦ) ਅਗਲਾ ਕਦਮ ਹਨ; ਇਨ੍ਹਾਂ ਨੂੰ ਇੱਥੇ ਦਿੱਤੀਆਂ ਪੁੱਛਗਿੱਛਾਂ ਤੋਂ ਬਣਾਓ `kql_queries.py`.

## ਕੀ ਜਾਂਚਿਆ ਗਿਆ

10 ਦਸੰਬਰ 2026 ਨੂੰ azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ਅਤੇ openai 3.63.0 ਨਾਲ, ਇੱਕ ਲਾਈਵ ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ ਜਾਂਚਿਆ ਗਿਆ:
ਸਰੋਤ ਬਣਾਉਣਾ, ਪ੍ਰੋਜੈਕਟ ਕਨੈਕਸ਼ਨ, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ਅਤੇ `errors` ਆਖ਼ਰੀ ਫਿਲਟਰ ਨਾਲ `gen_ai.agent.version`, ਜਾਂਚਿਆ ਗਿਆ
ਦੋਵੇਂ ਕਿਸਮਾਂ ਦੇ ਸਪੈਨਾਂ ਦੀ ਕੁੱਲ ਗਿਣਤੀ ਦੇ ਮੁਕਾਬਲੇ; `trace`, `latency` ਅਤੇ `tokens` ਪਿਛਲੇ ਰਨ ਵਿੱਚ),
`create_evaluation_rule.py` (ਮੁਲਾਂਕਣਕਰਤਾ, continuous, list, results, pause, resume, delete) ਅਤੇ ਸਾਫ਼-ਸਫ਼ਾਈ।
ਇਸ `errors` ਪੁੱਛਗਿੱਛ ਨੇ ਕੋਈ ਕਤਾਰ ਨਹੀਂ ਦਿੱਤੀ ਕਿਉਂਕਿ ਕੁਝ ਵੀ ਅਸਫਲ ਨਹੀਂ ਹੋਇਆ, ਇਸ ਲਈ ਅਸਫਲਤਾ ਵਾਲੇ ਮਾਰਗ ਦੀ ਲਾਈਵ ਜਾਂਚ ਨਹੀਂ ਹੋਈ।
**ਲਾਈਵ ਜਾਂਚ ਨਹੀਂ ਹੋਈ:** ਤਹਿ ਕੀਤਾ ਨਿਯਮ, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ਟੂਲ-ਕਾਲ ਅਸਫਲਤਾ ਪੁੱਛਗਿੱਛਾਂ, ਚੇਤਾਵਨੀ ਨਿਯਮ ਅਤੇ ਪੋਰਟਲ ਦ੍ਰਿਸ਼।
`tests/test_production_monitoring.py` ਵਿੱਚ ਆਫ਼ਲਾਈਨ ਟੈਸਟਾਂ ਲਈ ਨੈੱਟਵਰਕ ਦੀ ਲੋੜ ਨਹੀਂ।

## ਸਾਫ਼-ਸਫ਼ਾਈ

ਇਸ ਕ੍ਰਮ ਵਿੱਚ ਮਿਟਾਓ। ਪਹਿਲਾਂ ਤਹਿ ਕੀਤੇ ਨਿਯਮ, ਤਾਂ ਜੋ ਉਨ੍ਹਾਂ ਲਈ ਬਿਲਿੰਗ ਰੁਕ ਜਾਵੇ:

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

## ਸਮੱਸਿਆ-ਨਿਵਾਰਣ

| ਲੱਛਣ | ਹੱਲ |
|---|---|
| ਪੁੱਛਗਿੱਛਾਂ ਵਿੱਚ ਕੋਈ ਕਤਾਰ ਨਹੀਂ ਆਉਂਦੀ | ਰਨ ਤੋਂ ਬਾਅਦ ਕੁਝ ਮਿੰਟ ਉਡੀਕੋ; ਸਮਾਂ-ਸੀਮਾ ਅਤੇ ਇਸਦੀ ਪੁਸ਼ਟੀ ਕਰੋ `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ਮਸ਼ੀਨ ਹੌਲੀ ਹੈ; ਸੈੱਟ ਕਰੋ `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| ਮੁਲਾਂਕਣ ਰਨ ਅਸਫਲ ਹੋ ਕੇ ਮੁੱਕਦੇ ਹਨ | ਏਜੰਟ ਨੂੰ ਪ੍ਰੋਜੈਕਟ ਦੇ Responses ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਇਸ ਨਾਲ ਕਾਲ ਕਰੋ `agent_reference`. |
| ਮੁਲਾਂਕਣ ਨਿਯਮ ਦੀ ਇਜਾਜ਼ਤ ਨਹੀਂ ਮਿਲਦੀ | ਪ੍ਰੋਜੈਕਟ ਦੀ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ ਨੂੰ ਦਿਓ **Foundry User** Foundry ਸਰੋਤ ਉੱਤੇ। |
| ਪੁੱਛਗਿੱਛ ਮਨਾਹੀ ਹੈ | ਸ਼ਾਮਲ ਕਰੋ **Log Analytics Reader** (ਅਤੇ ਸੁਰੱਖਿਅਤ ਟੇਬਲਾਂ ਲਈ Privileged Monitoring Data Reader). |
| ਪੁੱਛਗਿੱਛ API ਤੋਂ HTTP 429 | ਸਹਾਇਕ ਪਿੱਛੇ ਹਟ ਕੇ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰਦਾ ਹੈ; ਸਮਾਂ-ਸੀਮਾ ਘਟਾਓ। |
| ਗਿਣਤੀਆਂ ਦੁੱਗਣੀਆਂ ਦਿਸਦੀਆਂ ਹਨ | ਤੁਸੀਂ ਕਲਾਇੰਟ ਅਤੇ ਸੇਵਾ ਦੇ ਸਪੈਨ ਗਿਣ ਰਹੇ ਹੋ; ਇਸ ਉੱਤੇ ਫਿਲਟਰ ਲਗਾਓ `gen_ai.agent.version`. |

## ਸਰੋਤ

- [Foundry ਏਜੰਟਾਂ ਲਈ ਟ੍ਰੇਸਿੰਗ ਸੈੱਟ ਅੱਪ ਕਰੋ](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ਕਲਾਇੰਟ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [ਨਿਰੰਤਰ ਅਤੇ ਤਹਿ ਕੀਤਾ ਮੁਲਾਂਕਣ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ਏਜੰਟ ਨਿਗਰਾਨੀ ਡੈਸ਼ਬੋਰਡ](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## ਅਗਲੇ ਕਦਮ

- ਏਜੰਟ ਨੂੰ ਬਿਹਤਰ ਬਣਾਉਣ ਲਈ ਇਹ ਸੰਕੇਤ ਵਰਤੋ [ਪਾਠ 9](../../../lesson-9-agent-optimizer).
- ਮੁਲਾਂਕਣਾਂ ਦੇ ਆਧਾਰ 'ਤੇ ਰਿਲੀਜ਼ਾਂ ਨੂੰ ਮਨਜ਼ੂਰ ਕਰੋ ਅਤੇ ਸੁਰੱਖਿਅਤ ਢੰਗ ਨਾਲ ਜਾਰੀ ਕਰੋ [ਪਾਠ 13](../../../lesson-13-agent-cicd).
- ਮੁੜ-ਮੁੜ ਜਾਂ ਇਵੈਂਟ-ਚਾਲਿਤ ਰਨ ਤਹਿ ਕਰੋ [ਪਾਠ 10: ਰੁਟੀਨ](../lesson-10-routines/README.md) (ਪੂਰਵਦਰਸ਼ਨ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->