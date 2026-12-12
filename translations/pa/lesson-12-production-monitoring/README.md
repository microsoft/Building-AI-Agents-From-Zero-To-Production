# ਪਾਠ 12: ਉਤਪਾਦਨ ਵਿੱਚ ਏਜੰਟਾਂ ਦੀ ਨਿਗਰਾਨੀ (ਟ੍ਰੇਸਿੰਗ, KQL, ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ)

> **ਸਥਿਤੀ:** 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚਿਆ ਗਿਆ। ਸਰਵਰ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ ਆਮ ਤੌਰ 'ਤੇ ਉਪਲਬਧ ਹੈ; ਕਲਾਇੰਟ-ਸਾਈਡ
> ਟ੍ਰੇਸਿੰਗ, ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਅਤੇ ਮੁਲਾਂਕਣ ਚੇਤਾਵਨੀਆਂ **(ਪੂਰਵਦਰਸ਼ਨ)**. ਚਲਾਏ ਗਏ ਕਦਮ
> ਲਾਈਵ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਦੇ **ਕੀ ਪ੍ਰਮਾਣਿਤ ਕੀਤਾ ਗਿਆ ਹੈ**.

[ਪਾਠ 3](../lesson-3-agent-evals/README.md) ਨੇ ਤੁਹਾਨੂੰ ਸ਼ੁਰੂਆਤ ਤੋਂ ਪਹਿਲਾਂ ਏਜੰਟ ਦਾ ਮੁਲਾਂਕਣ ਕਰਨਾ ਸਿਖਾਇਆ ਸੀ ਅਤੇ
ਨਿਗਰਾਨੀ ਬਾਰੇ ਜਾਣੂ ਕਰਵਾਇਆ ਸੀ। ਇਹ ਪਾਠ **ਸ਼ੁਰੂਆਤ ਤੋਂ ਬਾਅਦ**: ਤੁਹਾਨੂੰ ਪਤਾ ਲੱਗਦਾ ਹੈ ਕਿ ਅਸਲ ਵਰਤੋਂਕਾਰ
ਕੀ ਅਨੁਭਵ ਕਰਦੇ ਹਨ, ਇਹ ਕਿੰਨਾ ਤੇਜ਼ ਅਤੇ ਮਹਿੰਗਾ ਹੈ, ਅਤੇ ਕੀ ਗੁਣਵੱਤਾ ਵਿੱਚ ਗਿਰਾਵਟ ਆਉਂਦੀ ਹੈ—ਬਿਨਾਂ ਹੱਥੀਂ ਲੌਗ ਪੜ੍ਹੇ।

## ਤੁਸੀਂ ਕੀ ਸਿੱਖੋਗੇ

- ਵਰਕਸਪੇਸ-ਅਧਾਰਿਤ **Application Insights** ਸਰੋਤ ਨੂੰ Foundry ਪ੍ਰੋਜੈਕਟ ਨਾਲ ਜੋੜੋ ਤਾਂ ਜੋ ਹਰ ਏਜੰਟ ਰਨ ਟ੍ਰੇਸ ਤਿਆਰ ਕਰੇ।
- ਸ਼ਾਮਲ ਕਰੋ **ਕਲਾਇੰਟ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ** (ਪੂਰਵਦਰਸ਼ਨ) ਤਾਂ ਜੋ ਤੁਹਾਡਾ ਆਪਣਾ ਕੋਡ ਅਤੇ ਏਜੰਟ ਰਨ ਇੱਕੋ ਟ੍ਰੇਸ ID ਸਾਂਝੀ ਕਰਨ।
- ਟੈਲੀਮੈਟਰੀ ਦੀ ਪੁੱਛਗਿੱਛ ਕਰੋ **KQL**: ਹਾਲੀਆ ਰਨ, ਲੇਟੈਂਸੀ ਪਰਸੈਂਟਾਈਲ, ਗਲਤੀ ਦਰ, ਟੋਕਨ ਵਰਤੋਂ ਅਤੇ ਲਾਗਤ।
- ਜੋੜੋ **ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਨਿਯਮ** (ਪੂਰਵਦਰਸ਼ਨ) ਤਾਂ ਜੋ ਲਾਈਵ ਜਵਾਬਾਂ ਦੇ ਨਮੂਨੇ ਦਾ ਆਪਣੇ-ਆਪ ਮੁਲਾਂਕਣ ਹੋਵੇ, ਫਿਰ ਸਕੋਰ ਪੜ੍ਹੋ।
- ਜਾਣੋ ਕਿ `azd ai agent monitor` ਕੀ ਕਰਦਾ ਹੈ (ਸਿਰਫ਼ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ) ਅਤੇ ਚੇਤਾਵਨੀਆਂ ਕਿੱਥੇ ਲਾਗੂ ਹੁੰਦੀਆਂ ਹਨ।

## ਪੂਰਵ-ਲੋੜਾਂ

- ਪਾਠ 1-3 ਪੂਰੇ; Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਜਿਸ ਵਿੱਚ `gpt-5.1` ਡਿਪਲੋਇਮੈਂਟ ਹੋਵੇ; `az login` ਪੂਰਾ।
- Python 3.12+ ਅਤੇ `pip install -r requirements.txt` ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ 'ਤੇ, ਨਾਲ ਹੀ
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Application Insights ਸਰੋਤ ਅਤੇ Log Analytics ਵਰਕਸਪੇਸ ਬਣਾਉਣ ਦੇ ਅਧਿਕਾਰ, **Log Analytics Reader**
  ਉਨ੍ਹਾਂ 'ਤੇ ਪੁੱਛਗਿੱਛਾਂ ਚਲਾਉਣ ਲਈ, ਅਤੇ **Foundry User** ਪ੍ਰੋਜੈਕਟ ਦੀ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ ਲਈ (ਜੋ ਮੁਲਾਂਕਣ ਨਿਯਮਾਂ ਲਈ ਲੋੜੀਂਦੀ ਹੈ).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ਅਤੇ ਪਲੇਸਹੋਲਡਰ ਭਰੋ।

## 1. Application Insights ਨੂੰ ਪ੍ਰੋਜੈਕਟ ਨਾਲ ਜੋੜੋ

Log Analytics ਵਰਕਸਪੇਸ ਅਤੇ ਵਰਕਸਪੇਸ-ਅਧਾਰਿਤ Application Insights ਸਰੋਤ ਬਣਾਓ, ਫਿਰ ਇਸਨੂੰ ਜੋੜੋ:
Foundry ਪੋਰਟਲ ਵਿੱਚ ਚੁਣੋ **ਸੰਚਾਲਨ > ਪ੍ਰਬੰਧਨ** (ਜਾਂ **ਬਣਾਓ > ਏਜੰਟ > ਟ੍ਰੇਸ**) ਅਤੇ **ਜੋੜੋ** ਇੱਕ
Application Insights ਸਰੋਤ। ਪ੍ਰੋਂਪਟ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ ਸਰਵਰ-ਸਾਈਡ ਟ੍ਰੇਸ ਫਿਰ ਆਪਣੇ-ਆਪ ਭੇਜੇ ਜਾਂਦੇ ਹਨ;
ਤੁਹਾਨੂੰ ਕੋਈ ਕੋਡ ਜੋੜਨ ਦੀ ਲੋੜ ਨਹੀਂ।

ਪੋਰਟਲ ਇਹ ਕੰਮ ਇੱਕ ਕਲਿੱਕ ਵਿੱਚ ਕਰਦਾ ਹੈ। ਇਸਨੂੰ ਸਕ੍ਰਿਪਟ ਰਾਹੀਂ ਕਰਨ ਲਈ, ਸਰੋਤ ਬਣਾਓ `az`ਫਿਰ ਇੱਕ ਪ੍ਰੋਜੈਕਟ
ਸ਼੍ਰੇਣੀ ਦਾ `AppInsights` (ਕਨੈਕਸ਼ਨ ਜੋੜੋ: ਇਹ ARM ਵਿੱਚ ਪ੍ਰੋਜੈਕਟ ਦਾ ਚਾਈਲਡ ਹੁੰਦਾ ਹੈ):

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
`APPINSIGHTS_RESOURCE_ID`ਵਜੋਂ। App Insights ਸਰੋਤ ਬਣਾਉਣ ਨਾਲ ਇੱਕ *ਅਸਫਲਤਾ ਅਸੰਗਤੀਆਂ* ਸਮਾਰਟ-ਡਿਟੈਕਟਰ
ਚੇਤਾਵਨੀ ਨਿਯਮ ਵੀ ਤੁਹਾਡੇ ਸਰੋਤ ਸਮੂਹ ਵਿੱਚ ਬਣਦਾ ਹੈ; ਇਸਨੂੰ ਇੱਥੇ ਯਾਦ ਰੱਖੋ [ਸਫ਼ਾਈ](#clean-up).

## 2. ਏਜੰਟ ਬਣਾਓ ਅਤੇ ਟ੍ਰੇਸ ਜਾਰੀ ਕਰੋ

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
ਪ੍ਰੋਜੈਕਟ ਐਂਡਪੌਇੰਟ, ਜਿਸ ਵਿੱਚ `agent_reference`ਹੋਵੇ, ਨਹੀਂ ਤਾਂ ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਉਨ੍ਹਾਂ ਨੂੰ ਨਹੀਂ ਦੇਖ ਸਕੇਗਾ।
ਪ੍ਰੋਂਪਟ ਅਤੇ ਜਵਾਬ **ਨਹੀਂ** ਰਿਕਾਰਡ ਕੀਤੇ ਜਾਂਦੇ, ਜਦ ਤੱਕ ਤੁਸੀਂ `--record-content`ਨਹੀਂ ਦਿੰਦੇ; ਇਸਨੂੰ ਸਿਰਫ਼ ਵਿਕਾਸ ਦੌਰਾਨ ਵਰਤੋ।
`--entra-auth` ਕਨੈਕਸ਼ਨ-ਸਟ੍ਰਿੰਗ ਕੁੰਜੀ ਦੀ ਬਜਾਏ ਤੁਹਾਡੀ Entra ਪਛਾਣ ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਐਕਸਪੋਰਟ ਕਰਦਾ ਹੈ (ਲਾਈਵ ਤੌਰ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ ਕੀਤਾ ਗਿਆ).

ਟੈਲੀਮੈਟਰੀ ਨੂੰ Application Insights ਵਿੱਚ ਦਿਖਣ ਲਈ ਕੁਝ ਮਿੰਟ ਲੱਗਦੇ ਹਨ। ਇੱਕ ਵਾਰ ਉਡੀਕ ਕਰੋ, ਫਿਰ ਪੁੱਛਗਿੱਛ ਕਰੋ। ਤੁਹਾਡੇ
Application Insights ਜੋੜਨ ਤੋਂ ਤੁਰੰਤ ਬਾਅਦ, ਸੇਵਾ ਨੂੰ ਸਰਵਰ-ਸਾਈਡ ਸਪੈਨ ਉੱਥੇ ਭੇਜਣੇ ਸ਼ੁਰੂ ਕਰਨ ਲਈ ਕਈ ਮਿੰਟ ਲੱਗ ਸਕਦੇ ਹਨ:
ਲਾਈਵ ਜਾਂਚ ਵਿੱਚ, ਜੋੜਨ ਤੋਂ ਤੁਰੰਤ ਬਾਅਦ ਭੇਜੇ ਗਏ ਪਹਿਲੇ ਤਿੰਨ ਰਨ ਵਿੱਚ ਸਿਰਫ਼ ਕਲਾਇੰਟ-ਸਾਈਡ ਸਪੈਨ ਸਨ, ਅਤੇ
ਬਾਅਦ ਵਿੱਚ ਭੇਜੇ ਗਏ ਰਨ ਵਿੱਚ ਦੋਵੇਂ ਕਿਸਮਾਂ ਦੇ ਸਪੈਨ ਸਨ। ਜੇ ਸਰਵਰ-ਸਾਈਡ ਸਪੈਨ ਨਾ ਹੋਣ, ਤਾਂ ਥੋੜ੍ਹੀ ਦੇਰ ਬਾਅਦ ਹੋਰ ਸਵਾਲ ਭੇਜੋ।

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
ਏਜੰਟ ਸਪੈਨ ਇਸ ਸਾਰਣੀ ਵਿੱਚ ਆਉਂਦੇ ਹਨ `dependencies` । ਪੁੱਛਗਿੱਛਾਂ ਵਿੱਚ ਵਰਤੇ ਗਏ ਖੇਤਰ, ਜੋ ਸਾਰੇ ਲਾਈਵ ਰਨ ਵਿੱਚ ਦੇਖੇ ਗਏ:

| ਵਿੱਚ ਖੇਤਰ `customDimensions` | ਅਰਥ |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | ਕਿਹੜੇ ਏਜੰਟ ਅਤੇ ਸੰਸਕਰਣ ਨੇ ਸਪੈਨ ਤਿਆਰ ਕੀਤਾ |
| `gen_ai.request.model`, `gen_ai.response.model` | ਮੰਗਿਆ ਗਿਆ ਮਾਡਲ ਅਤੇ ਜਵਾਬ ਦੇਣ ਵਾਲਾ ਮਾਡਲ (ਜਵਾਬ ਵਿੱਚ ਮਿਤੀ ਦਾ ਪਿਛੇਤਰ ਹੁੰਦਾ ਹੈ) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | ਹਰ ਮਾਡਲ ਕਾਲ ਲਈ ਟੋਕਨ, `chat` ਸਪੈਨਾਂ 'ਤੇ |
| `gen_ai.conversation.id`, `gen_ai.response.id` | ਟ੍ਰੇਸ ਨੂੰ ਗੱਲਬਾਤ ਜਾਂ ਜਵਾਬ ਨਾਲ ਜੋੜੋ |

ਦੋ ਗੱਲਾਂ ਲੋਕਾਂ ਨੂੰ ਹੈਰਾਨ ਕਰਦੀਆਂ ਹਨ:

- **ਹਰ ਰਨ ਦੋ ਵਾਰ ਦਿਖਾਈ ਦਿੰਦਾ ਹੈ.** ਸੇਵਾ ਜਾਰੀ ਕਰਦੀ ਹੈ `invoke_agent <name>:<version>` ਅਤੇ, ਕਲਾਇੰਟ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ ਨਾਲ,
  ਤੁਹਾਡੀ ਪ੍ਰਕਿਰਿਆ ਜਾਰੀ ਕਰਦੀ ਹੈ `invoke_agent <name>`। ਸੇਵਾ ਸਪੈਨ ਵਿੱਚ `gen_ai.agent.version`ਹੁੰਦਾ ਹੈ; ਰਨ, ਵਾਲਿਊਮ ਅਤੇ
  ਗਲਤੀ ਵਾਲੀਆਂ ਪੁੱਛਗਿੱਛਾਂ ਵਿੱਚ ਸਿਰਫ਼ ਉਹੀ ਰੱਖਿਆ ਜਾਂਦਾ ਹੈ ਤਾਂ ਜੋ ਹਰ ਰਨ ਦੀ ਗਿਣਤੀ ਇੱਕ ਵਾਰ ਹੋਵੇ।
- **ਮਾਡਲ ਦੇ ਨਾਂਵਾਂ ਵਿੱਚ ਮਿਤੀ ਦਾ ਪਿਛੇਤਰ ਹੁੰਦਾ ਹੈ** (ਉਦਾਹਰਨ ਲਈ `gpt-5.1-2025-11-13`), ਇਸ ਲਈ ਡਿਪਲੋਇਮੈਂਟ ਦੇ ਨਾਂ ਦੀ ਬਜਾਏ ਮਾਡਲ ਅਨੁਸਾਰ ਸਮੂਹ ਬਣਾਓ।

ਲਾਈਵ ਰਨ ਵਿੱਚ ਦੇਖਿਆ ਗਿਆ (3 ਸਵਾਲ): `chat` p50 ਲਗਭਗ 1.7 ਸਕਿੰਟ, ਸੇਵਾ `invoke_agent` p50 ਲਗਭਗ 2.5 ਸਕਿੰਟ, ਅਤੇ
266 ਇਨਪੁੱਟ ਅਤੇ 505 ਆਉਟਪੁੱਟ ਟੋਕਨ। ਗਲਤੀ ਵਾਲੀ ਪੁੱਛਗਿੱਛ ਨੇ ਕੋਈ ਕਤਾਰ ਨਹੀਂ ਦਿੱਤੀ ਕਿਉਂਕਿ ਕੁਝ ਵੀ ਅਸਫਲ ਨਹੀਂ ਹੋਇਆ। ਟੂਲ-ਕਾਲ
ਅਸਫਲਤਾ ਵਾਲੀਆਂ ਪੁੱਛਗਿੱਛਾਂ (`execute_tool`) ਇਸੇ ਤਰੀਕੇ ਨਾਲ ਲਿਖੀਆਂ ਜਾਂਦੀਆਂ ਹਨ ਪਰ **ਲਾਈਵ ਤੌਰ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ ਕੀਤੀਆਂ ਗਈਆਂ**: ਡੈਮੋ ਏਜੰਟ ਕੋਲ ਕੋਈ ਟੂਲ ਨਹੀਂ ਹਨ।

## 4. ਨਿਰੰਤਰ ਮੁਲਾਂਕਣ ਨਾਲ ਲਾਈਵ ਟ੍ਰੈਫਿਕ ਦਾ ਸਕੋਰ ਕਰੋ (ਪੂਰਵਦਰਸ਼ਨ)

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

ਨਿਯਮ ਚਾਲੂ ਹੁੰਦਾ ਹੈ `responseCompleted`, ਜਵਾਬਾਂ ਦਾ ਇੱਕ ਪ੍ਰਤੀਸ਼ਤ ਨਮੂਨਾ ਲੈਂਦਾ ਹੈ (`--sampling-rate`) ਅਤੇ ਲਾਗਤ ਨੂੰ ਸੀਮਿਤ ਕਰਦਾ ਹੈ
`--max-hourly-runs` (ਸੇਵਾ ਦਾ ਡਿਫਾਲਟ ਇੱਕ ਘੰਟੇ ਵਿੱਚ 100 ਰਨ ਹੈ). ਹਰ ਨਮੂਨਾ ਲਿਆ ਜਵਾਬ ਇੱਕ ਮੁਲਾਂਕਣ
ਰਨ ਬਣ ਜਾਂਦਾ ਹੈ ਜਿਸਦਾ ਮੁਲਾਂਕਣਕਰਤਿਆਂ ਵੱਲੋਂ ਸਕੋਰ ਕੀਤਾ ਜਾਂਦਾ ਹੈ (ਡਿਫਾਲਟ: ਪ੍ਰਸੰਗਿਕਤਾ, ਕਾਰਜ-ਪਾਲਣਾ, ਹਿੰਸਾ). ਅਸਲ
ਟ੍ਰੈਫਿਕ ਵਿੱਚ ਘੱਟ ਨਮੂਨਾ ਦਰ ਵਰਤੋ। ਇੱਕ `scheduled` ਵੈਰੀਐਂਟ (`--interval-hours`, `--max-traces`) ਟਾਈਮਰ 'ਤੇ ਹਾਲੀਆ ਟ੍ਰੇਸ ਦਾ ਸਕੋਰ ਕਰਦਾ ਹੈ; ਇਹ
**ਪੂਰਵਦਰਸ਼ਨ** ਵਿੱਚ ਹੈ ਅਤੇ **ਲਾਈਵ ਤੌਰ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ ਕੀਤਾ ਗਿਆ**.

ਲਾਈਵ ਨਤੀਜਾ: ਤਿੰਨ ਜਵਾਬਾਂ ਨਾਲ ਤਿੰਨ ਮੁਕੰਮਲ ਰਨ ਬਣੇ। ਵਿਸ਼ੇ ਤੋਂ ਬਾਹਰਲੀ ਬੇਨਤੀ, ਜਿਸ ਨੂੰ ਏਜੰਟ ਨੇ ਠੀਕ ਤਰੀਕੇ ਨਾਲ
ਇਨਕਾਰ ਕੀਤਾ, ਉਸਨੂੰ ਪ੍ਰਸੰਗਿਕਤਾ 'ਤੇ 1.0 ਸਕੋਰ ਮਿਲਿਆ ਅਤੇ ਉਹ ਉਸ ਹੱਦ 'ਤੇ ਅਸਫਲ ਰਹੀ। ਇਹ ਯਾਦ ਦਿਵਾਉਂਦਾ ਹੈ ਕਿ ਕਾਰਵਾਈ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ
ਅਸਫਲਤਾਵਾਂ ਨੂੰ ਪੜ੍ਹੋ: ਇਨਕਾਰ ਕਰਨਾ ਸਹੀ ਵਿਹਾਰ ਹੋ ਸਕਦਾ ਹੈ।

**ਕਿਹੜੀ API?** ਕੋਰਸ ਵਰਤਦਾ ਹੈ `openai_client.evals.create` ਦੇ ਨਾਲ `project_client.evaluation_rules.create_or_update`
ਕਿਉਂਕਿ ਅੱਜ Learn ਦਾ ਨਿਰੰਤਰ-ਮੁਲਾਂਕਣ ਪੰਨਾ ਇਹੀ ਦਰਜ ਕਰਦਾ ਹੈ। OpenAI SDK ਇੱਕ ਸੁਨੇਹਾ ਦਿਖਾਉਂਦਾ ਹੈ
`DeprecationWarning` ਕਿ Evals API ਬਰਤਰਫ਼ ਕੀਤੀ ਜਾ ਚੁੱਕੀ ਹੈ, ਅਤੇ Learn ਇਸਦਾ ਜ਼ਿਕਰ ਨਹੀਂ ਕਰਦਾ। ਪੰਨੇ ਨੂੰ ਮੁੜ ਜਾਂਚੋ
ਇਸ 'ਤੇ ਨਿਰਭਰ ਹੋ ਕੇ ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ; ਇਹ ਪਾਠ ਕਿਸੇ ਬਦਲ ਦਾ ਅਨੁਮਾਨ ਨਹੀਂ ਲਗਾਉਂਦਾ।

## 5. ਨਾਲ ਲਾਈਵ ਲੌਗ ਦੇਖੋ `azd ai agent monitor`

ਇੱਕ **ਹੋਸਟ ਕੀਤੇ** ਏਜੰਟ ਲਈ (ਪਾਠ 4, 5 ਅਤੇ 8) ਤੁਸੀਂ ਕੰਟੇਨਰ ਲੌਗ ਸਟ੍ਰੀਮ ਕਰ ਸਕਦੇ ਹੋ:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

ਇਹ ਇਸ ਪਾਠ ਦੇ ਪ੍ਰੋਂਪਟ ਏਜੰਟ ਲਈ ਕੰਮ ਨਹੀਂ ਕਰਦਾ। ਫਲੈਗਾਂ ਦੀ ਜਾਂਚ `azd ai agent monitor
--help` (azd agents 1.3.1) ਦੇ ਖ਼ਿਲਾਫ਼ ਕੀਤੀ ਗਈ ਸੀ, ਪਰ ਕਮਾਂਡ **ਲਾਈਵ ਤੌਰ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ ਕੀਤੀ ਗਈ**.

## 6. ਚੇਤਾਵਨੀਆਂ ਅਤੇ ਡੈਸ਼ਬੋਰਡ (ਅੱਗੇ ਕਿੱਥੇ)

ਲਾਈਵ ਤੌਰ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ ਕੀਤਾ ਗਿਆ, ਸਿਵਾਏ ਇਸਦੇ ਕਿ Application Insights ਬਣਾਉਣ ਨਾਲ ਇੱਕ *ਅਸਫਲਤਾ ਅਸੰਗਤੀ* ਚੇਤਾਵਨੀ ਨਿਯਮ ਵੀ ਬਣਦਾ ਹੈ।
Foundry ਦਾ **ਬਣਾਓ > ਏਜੰਟ > ਨਿਗਰਾਨੀ** ਟੈਬ ਵਿੱਚ ਦੁਹਰਾਏ ਜਾਂਦੇ ਮੁਲਾਂਕਣ, ਤਹਿ ਕੀਤੀ ਰੈੱਡ-ਟੀਮਿੰਗ (ਪੂਰਵਦਰਸ਼ਨ)
ਅਤੇ ਮੁਲਾਂਕਣ ਚੇਤਾਵਨੀਆਂ (ਪੂਰਵਦਰਸ਼ਨ). ਤੁਹਾਡੀਆਂ ਆਪਣੀਆਂ KQL ਪੁੱਛਗਿੱਛਾਂ 'ਤੇ Azure Monitor ਦੇ ਚੇਤਾਵਨੀ ਨਿਯਮ (ਉਦਾਹਰਨ ਲਈ, ਗਲਤੀ ਦਰ ਇਸ ਤੋਂ ਵੱਧ
ਇੱਕ ਹੱਦ) ਅਗਲਾ ਕਦਮ ਹਨ; ਇਨ੍ਹਾਂ ਨੂੰ ਇੱਥੇ ਦਿੱਤੀਆਂ ਪੁੱਛਗਿੱਛਾਂ ਤੋਂ ਬਣਾਓ `kql_queries.py`.

## ਕੀ ਪ੍ਰਮਾਣਿਤ ਕੀਤਾ ਗਿਆ ਹੈ

10 ਦਸੰਬਰ 2026 ਨੂੰ azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ਅਤੇ openai 3.63.0 ਨਾਲ, ਇੱਕ ਲਾਈਵ ਪ੍ਰੋਜੈਕਟ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਕੀਤਾ ਗਿਆ:
ਸਰੋਤਾਂ, ਪ੍ਰੋਜੈਕਟ ਕਨੈਕਸ਼ਨ ਦੀ ਰਚਨਾ, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ਅਤੇ `errors` 'ਤੇ ਅੰਤਿਮ ਫਿਲਟਰ ਨਾਲ `gen_ai.agent.version`, ਜਾਂਚਿਆ ਗਿਆ
ਦੋਵੇਂ ਕਿਸਮਾਂ ਦੇ ਸਪੈਨਾਂ ਦੀ ਕੁੱਲ ਗਿਣਤੀ ਨਾਲ; `trace`, `latency` ਅਤੇ `tokens` ਪਹਿਲਾਂ ਵਾਲੇ ਇੱਕ ਰਨ ਵਿੱਚ),
`create_evaluation_rule.py` (ਮੁਲਾਂਕਣਕਰਤਾ, continuous, list, results, pause, resume, delete) ਅਤੇ ਸਫ਼ਾਈ।
ਇਸ `errors` ਪੁੱਛਗਿੱਛ ਨੇ ਕੋਈ ਕਤਾਰ ਨਹੀਂ ਦਿੱਤੀ ਕਿਉਂਕਿ ਕੁਝ ਵੀ ਅਸਫਲ ਨਹੀਂ ਹੋਇਆ, ਇਸ ਲਈ ਇਸਦਾ ਅਸਫਲਤਾ ਵਾਲਾ ਰਸਤਾ ਲਾਈਵ ਤੌਰ 'ਤੇ ਜਾਂਚਿਆ ਨਹੀਂ ਗਿਆ।
**ਲਾਈਵ ਤੌਰ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ ਕੀਤਾ ਗਿਆ:** ਤਹਿ ਕੀਤਾ ਨਿਯਮ, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
ਟੂਲ-ਕਾਲ ਅਸਫਲਤਾ ਪੁੱਛਗਿੱਛਾਂ, ਚੇਤਾਵਨੀ ਨਿਯਮਾਂ ਅਤੇ ਪੋਰਟਲ ਦ੍ਰਿਸ਼ਾਂ ਦੀ।
`tests/test_production_monitoring.py` ਵਿੱਚ ਔਫਲਾਈਨ ਜਾਂਚਾਂ ਲਈ ਨੈੱਟਵਰਕ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।

## ਸਫ਼ਾਈ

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
| ਪੁੱਛਗਿੱਛਾਂ ਵਿੱਚ ਕੋਈ ਕਤਾਰ ਨਹੀਂ ਆਉਂਦੀ | ਰਨ ਤੋਂ ਬਾਅਦ ਕੁਝ ਮਿੰਟ ਉਡੀਕੋ; ਸਮਾਂ-ਅੰਤਰਾਲ ਅਤੇ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋ `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | ਕੰਪਿਊਟਰ ਹੌਲਾ ਹੈ; ਸੈੱਟ ਕਰੋ `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| ਮੁਲਾਂਕਣ ਰਨ ਅਸਫਲ ਹੋ ਕੇ ਮੁੱਕਦੇ ਹਨ | ਏਜੰਟ ਨੂੰ ਪ੍ਰੋਜੈਕਟ Responses ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਕਾਲ ਕਰੋ, ਜਿਸ ਵਿੱਚ ਇੱਕ `agent_reference`. |
| ਮੁਲਾਂਕਣ ਨਿਯਮ ਲਈ ਇਜਾਜ਼ਤ ਨਹੀਂ ਮਿਲਦੀ | ਪ੍ਰੋਜੈਕਟ ਦੀ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ ਨੂੰ ਦਿਓ **Foundry User** Foundry ਸਰੋਤ 'ਤੇ। |
| ਪੁੱਛਗਿੱਛ ਮਨਾਹੀ ਹੈ | ਸ਼ਾਮਲ ਕਰੋ **Log Analytics Reader** (ਅਤੇ ਸੁਰੱਖਿਅਤ ਸਾਰਣੀਆਂ ਲਈ Privileged Monitoring Data Reader). |
| ਪੁੱਛਗਿੱਛ API ਤੋਂ HTTP 429 | ਸਹਾਇਕ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਉਡੀਕਦਾ ਹੈ; ਸਮਾਂ-ਅੰਤਰਾਲ ਘਟਾਓ। |
| ਗਿਣਤੀਆਂ ਦੁੱਗਣੀਆਂ ਲੱਗਦੀਆਂ ਹਨ | ਤੁਸੀਂ ਕਲਾਇੰਟ ਅਤੇ ਸੇਵਾ ਦੇ ਸਪੈਨ ਗਿਣ ਰਹੇ ਹੋ; ਇਸ 'ਤੇ ਫਿਲਟਰ ਲਗਾਓ `gen_ai.agent.version`. |

## ਸਰੋਤ

- [Foundry ਏਜੰਟਾਂ ਲਈ ਟ੍ਰੇਸਿੰਗ ਸੈੱਟ ਅੱਪ ਕਰੋ](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [ਕਲਾਇੰਟ-ਸਾਈਡ ਟ੍ਰੇਸਿੰਗ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [ਨਿਰੰਤਰ ਅਤੇ ਤਹਿ ਕੀਤਾ ਮੁਲਾਂਕਣ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [ਏਜੰਟ ਨਿਗਰਾਨੀ ਡੈਸ਼ਬੋਰਡ](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## ਅਗਲੇ ਕਦਮ

- ਏਜੰਟ ਨੂੰ ਬਿਹਤਰ ਬਣਾਉਣ ਲਈ ਇਹ ਸੰਕੇਤ ਵਰਤੋ [ਪਾਠ 9](../../../lesson-9-agent-optimizer).
- ਮੁਲਾਂਕਣਾਂ ਦੇ ਆਧਾਰ 'ਤੇ ਰਿਲੀਜ਼ਾਂ ਨੂੰ ਮਨਜ਼ੂਰੀ ਦਿਓ ਅਤੇ ਸੁਰੱਖਿਅਤ ਤਰੀਕੇ ਨਾਲ ਭੇਜੋ [ਪਾਠ 13](../../../lesson-13-agent-cicd).
- ਨਿਯਮਿਤ ਜਾਂ ਇਵੈਂਟ-ਚਾਲਿਤ ਰਨ ਤਹਿ ਕਰੋ [ਪਾਠ 10: ਰੁਟੀਨ](../lesson-10-routines/README.md) (ਪੂਰਵਦਰਸ਼ਨ).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->