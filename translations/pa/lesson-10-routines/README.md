# ਪਾਠ 10: ਰੂਟੀਨਾਂ ਨਾਲ ਏਜੰਟਾਂ ਨੂੰ ਸਮਾਂ-ਸਾਰਣੀ ਜਾਂ ਕਿਸੇ ਇਵੈਂਟ 'ਤੇ ਚਲਾਓ (ਪ੍ਰੀਵਿਊ)

> **ਪ੍ਰੀਵਿਊ.** ਰੂਟੀਨਾਂ ਅਤੇ `azd ai routine` ਐਕਸਟੈਂਸ਼ਨ ਦਾ ਪ੍ਰੀਵਿਊ ਚੱਲ ਰਿਹਾ ਹੈ ਅਤੇ ਇਹ ਬਦਲ ਸਕਦੇ ਹਨ। ਇਸ ਪਾਠ ਦੀ ਜਾਂਚ 10 ਦਸੰਬਰ 2026 ਨੂੰ Microsoft Learn ਅਤੇ ਲਾਈਵ ਸੇਵਾ ਨਾਲ ਕੀਤੀ ਗਈ ਸੀ (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

ਹੁਣ ਤੱਕ ਤੁਸੀਂ ਹਰ ਏਜੰਟ ਰਨ ਖੁਦ ਸ਼ੁਰੂ ਕੀਤਾ ਹੈ। ਇੱਕ **ਰੂਟੀਨ** Microsoft Foundry ਨੂੰ ਦੱਸਦੀ ਹੈ ਕਿ ਟ੍ਰਿਗਰ ਚੱਲਣ 'ਤੇ ਤੁਹਾਡੇ ਲਈ ਏਜੰਟ ਸ਼ੁਰੂ ਕਰੇ: ਕਿਸੇ ਨਿਰਧਾਰਤ ਸਮੇਂ 'ਤੇ, cron ਸਮਾਂ-ਸਾਰਣੀ ਅਨੁਸਾਰ, ਜਾਂ ਕੋਈ ਇਵੈਂਟ ਆਉਣ 'ਤੇ। ਇਸ ਪਾਠ ਵਿੱਚ ਤੁਸੀਂ ਇੱਕ ਛੋਟਾ "ਸਟੈਂਡਅੱਪ ਡਾਈਜੈਸਟ" ਏਜੰਟ ਬਣਾਉਂਦੇ ਹੋ, ਇਸਨੂੰ ਇੱਕ ਵਾਰ ਚੱਲਣ ਵਾਲੀ ਰੂਟੀਨ ਅਤੇ ਇੱਕ cron ਰੂਟੀਨ ਤੋਂ ਚਲਾਉਂਦੇ ਹੋ, ਰਨ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹੋ ਅਤੇ ਸਭ ਕੁਝ ਮਿਟਾਉਂਦੇ ਹੋ।

## ਕੀ ਪ੍ਰਮਾਣਿਤ ਕੀਤਾ ਗਿਆ

| ਭਾਗ | ਸਥਿਤੀ |
|------|--------|
| ਆਫ਼ਲਾਈਨ ਟੈਸਟ (`tests/test_routines.py`): YAML ਸਕੀਮਾ, cron ਦੀ ਘੱਟੋ-ਘੱਟ ਸੀਮਾ, ਹੈਲਪਰ ਲਾਜਿਕ, README ਕਮਾਂਡਾਂ, ਕੋਈ ਪਛਾਣਕਰਤਾ ਨਹੀਂ | ਸਥਾਨਕ ਤੌਰ 'ਤੇ ਪਾਸ; CI ਹਰ ਪੁੱਲ ਰਿਕਵੈਸਟ 'ਤੇ ਇਹ ਚਲਾਉਂਦਾ ਹੈ |
| Python SDK ਨਾਲ ਏਜੰਟ ਅਤੇ ਰੂਟੀਨਾਂ ਬਣਾਉਣਾ; ਇੱਕ ਵਾਰ ਚੱਲਣ ਵਾਲੀ ਰੂਟੀਨ ਅਤੇ ਇੱਕ `*/5` cron ਰੂਟੀਨ, ਦੋਵੇਂ ਚੱਲੀਆਂ ਅਤੇ ਪੂਰੀਆਂ ਹੋਈਆਂ; `enable`, `disable`, `dispatch`, `list`, `delete` | 10 ਦਸੰਬਰ 2026 ਨੂੰ ਲਾਈਵ ਰਨ |
| `azd ai routine create --file`, `show`, `delete` | ਲਾਈਵ ਰਨ। `list` ਰੂਟੀਨਾਂ ਮੌਜੂਦ ਹੋਣ ਦੇ ਬਾਵਜੂਦ "No routines found" ਵਾਪਸ ਕੀਤਾ; SDK ਵਰਤੋ `list` (ਵੇਖੋ [ਸਮੱਸਿਆ-ਨਿਵਾਰਣ](#troubleshooting)) |
| ਰੂਟੀਨ ਰਨ ਲਈ ਏਜੰਟ ਦਾ ਜਵਾਬ ਪੜ੍ਹਨਾ | **ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ.** ਰਨ ਰਿਕਾਰਡ ਇੱਕ `response_id`ਦਿੰਦਾ ਹੈ, ਪਰ ਸਾਡੇ ਟੈਸਟ ਵਿੱਚ Responses API ਤੋਂ ਇਸਨੂੰ ਪ੍ਰਾਪਤ ਕਰਨ 'ਤੇ 404 ਆਇਆ |
| ਇਵੈਂਟ ਟ੍ਰਿਗਰ (`github_issue`, Teams `custom`) | **ਨਹੀਂ ਚਲਾਇਆ.** ਇਨ੍ਹਾਂ ਲਈ GitHub ਜਾਂ Teams ਕਨੈਕਸ਼ਨ ਦੀ ਲੋੜ ਹੈ; Learn ਵਿੱਚੋਂ ਹੀ ਇਨ੍ਹਾਂ ਦਾ ਵਰਣਨ ਕੀਤਾ ਗਿਆ ਹੈ |
| `azd ai routine update`, ਅਤੇ `create` ਨਾਲ `--trigger/--at/--time-zone` ਫਲੈਗ | **ਲਾਈਵ ਨਹੀਂ ਚਲਾਇਆ** |

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

- ਸਮਝਾਓ ਕਿ ਰੂਟੀਨ ਕੀ ਹੈ ਅਤੇ ਕੀ ਨਹੀਂ।
- ਇੱਕ ਟ੍ਰਿਗਰ ਚੁਣੋ (ਇੱਕ ਵਾਰ, ਦੁਹਰਾਉਣ ਵਾਲਾ, ਇਵੈਂਟ) ਅਤੇ ਇਸ ਦੀਆਂ ਸੀਮਾਵਾਂ ਦੀ ਪਾਲਣਾ ਕਰੋ।
- ਰੂਟੀਨ ਨੂੰ YAML ਫ਼ਾਈਲ ਵਜੋਂ ਲਿਖੋ ਜਾਂ ਕਮਾਂਡ ਲਾਈਨ ਜਾਂ Python ਤੋਂ ਬਣਾਓ।
- ਰਨ ਦਾ ਇਤਿਹਾਸ ਪੜ੍ਹੋ, ਰੂਟੀਨ ਰੋਕੋ ਅਤੇ **ਇਸਨੂੰ ਮਿਟਾਓ** ਤਾਂ ਜੋ ਇਹ ਟੋਕਨ ਖਰਚਣਾ ਬੰਦ ਕਰ ਦੇਵੇ।

## ਲੋੜਾਂ

- ਪਾਠ 1-2 (ਇੱਕ ਪ੍ਰੋਂਪਟ ਏਜੰਟ) ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਕੇਸ ਲਈ, [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਅਤੇ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).
- ਇੱਕ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ, ਜਿਸ ਵਿੱਚ `gpt-5.1` ਡਿਪਲੋਇਮੈਂਟ ਹੋਵੇ, ਕਿਸੇ [ਸਮਰਥਿਤ ਖੇਤਰ ਵਿੱਚ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (UK West, Switzerland West, Japan West, UAE North ਜਾਂ Norway East ਨਹੀਂ).
- ਪ੍ਰੋਜੈਕਟ 'ਤੇ **Foundry User** ਭੂਮਿਕਾ (ਜਾਂ ਇਸ ਤੋਂ ਉੱਚੀ) ।
- Python 3.12+, Azure CLI (`az login`) ਅਤੇ Azure Developer CLI (`azd`) ਰੂਟੀਨਾਂ ਐਕਸਟੈਂਸ਼ਨ ਸਮੇਤ: `azd ext install azure.ai.routines`.

> **ਲਾਗਤ.** ਰੂਟੀਨ ਚੱਲਦੀ ਰਹਿੰਦੀ ਹੈ, ਅਤੇ ਹਰ ਵਾਰ ਮਾਡਲ ਚਲਾਉਂਦੀ ਹੈ, ਜਦ ਤੱਕ ਤੁਸੀਂ ਇਸਨੂੰ ਮਿਟਾ ਨਹੀਂ ਦਿੰਦੇ। ਤੁਹਾਡੇ ਵੱਲੋਂ ਬਣਾਈ ਹਰ ਰੂਟੀਨ ਮਿਟਾਓ। [ਸਾਫ਼-ਸਫ਼ਾਈ](#clean-up) ਭਾਗ ਤੁਹਾਡੇ ਧਿਆਨ ਵਿੱਚ ਪਹਿਲਾਂ ਆਉਣਾ ਚਾਹੀਦਾ ਹੈ, ਆਖ਼ਰੀ ਨਹੀਂ।

## 1. ਰੂਟੀਨ ਕੀ ਹੁੰਦੀ ਹੈ

ਰੂਟੀਨ ਇੱਕ ਸੰਭਾਲਿਆ ਹੋਇਆ ਨਿਯਮ ਹੈ: **ਇੱਕ ਟ੍ਰਿਗਰ** ਨਾਲ **ਇੱਕ ਕਾਰਵਾਈ**. ਟ੍ਰਿਗਰ ਚੱਲਣ 'ਤੇ, Foundry ਤੁਹਾਡੇ ਵੱਲੋਂ ਸੰਭਾਲੇ ਇਨਪੁੱਟ ਨਾਲ ਤੁਹਾਡੇ ਏਜੰਟ ਨੂੰ ਕਾਲ ਕਰਦਾ ਹੈ। ਰੂਟੀਨ ਇਹ ਨਹੀਂ ਹੈ:

| ਇਹ ਨਹੀਂ ਹੈ | ਕਿਉਂ |
|-----------|-----|
| ਇੱਕ [A2A](../lesson-7-multi-agent-a2a/README.md) ਕਾਲ | A2A ਵਿੱਚ ਇੱਕ ਏਜੰਟ ਤੁਹਾਡੇ ਉਡੀਕਦੇ ਹੋਏ ਦੂਜੇ ਏਜੰਟ ਨੂੰ ਕਾਲ ਕਰਦਾ ਹੈ। ਰੂਟੀਨ ਦਾ ਕੋਈ ਕਾਲਰ ਨਹੀਂ ਹੁੰਦਾ: ਬਾਅਦ ਵਿੱਚ ਪਲੇਟਫਾਰਮ ਕਾਲਰ ਹੁੰਦਾ ਹੈ। |
| ਤੁਹਾਡੀ ਮਸ਼ੀਨ 'ਤੇ CI ਜੌਬ ਜਾਂ cron | ਇਹ Foundry ਵਿੱਚ ਏਜੰਟ ਦੀ ਪਛਾਣ ਨਾਲ ਚੱਲਦੀ ਹੈ, ਭਾਵੇਂ ਤੁਹਾਡਾ ਲੈਪਟਾਪ ਬੰਦ ਹੋਵੇ। |
| ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਦਾ ਆਪਣਾ ਲੂਪ | ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਕਾਲ ਕੀਤੇ ਜਾਣ 'ਤੇ ਤੁਹਾਡਾ ਕੋਡ ਚਲਾਉਂਦਾ ਹੈ। ਰੂਟੀਨ ਫ਼ੈਸਲਾ ਕਰਦੀ ਹੈ *ਕਦੋਂ* ਇਸਨੂੰ ਕਾਲ ਕਰਨਾ ਹੈ। ਸਿਰਫ਼ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ ਰਿਮਾਈਂਡਰ ਟੂਲ ਏਜੰਟ ਨੂੰ ਖੁਦ ਆਪਣਾ ਸਮਾਂ ਨਿਰਧਾਰਤ ਕਰਨ ਦਿੰਦਾ ਹੈ। |

### ਟ੍ਰਿਗਰ

| ਟ੍ਰਿਗਰ `type` | ਚੱਲਣ ਦਾ ਮੌਕਾ | ਸੀਮਾਵਾਂ |
|----------------|-------|--------|
| `schedule` | 5-ਫੀਲਡ cron ਸਮੀਕਰਨ 'ਤੇ | ਰਨਾਂ ਵਿਚਕਾਰ ਘੱਟੋ-ਘੱਟ 5 ਮਿੰਟ (ਸੇਵਾ ਰੱਦ ਕਰਦੀ ਹੈ `*/2 * * * *`); `time_zone` ਲੋੜੀਂਦਾ (IANA ਜਾਂ Windows ਨਾਮ) |
| `timer` | ਇੱਕ ਵਾਰ, UTC ਆਫ਼ਸੈੱਟ ਵਾਲੇ ISO 8601 ਸਮੇਂ 'ਤੇ | ਇੱਕ ਵਾਰ ਹੀ; ਦੁਹਰਾਇਆ ਨਹੀਂ ਜਾਂਦਾ |
| `github_issue` | ਜਦੋਂ ਕੋਈ ਇਸ਼ੂ ਖੋਲ੍ਹਿਆ ਜਾਂ ਬੰਦ ਕੀਤਾ ਜਾਂਦਾ ਹੈ | GitHub ਕਨੈਕਸ਼ਨ, ਮਾਲਕ, ਰਿਪੋਜ਼ਟਰੀ ਅਤੇ `issue_event` |
| `custom` (Teams) | ਨਵੇਂ ਚੈਨਲ ਸੁਨੇਹੇ 'ਤੇ | Teams ਕਨੈਕਸ਼ਨ ਅਤੇ ਚੈਨਲ ਦੇ ਵੇਰਵਿਆਂ ਦੀ ਲੋੜ ਹੈ |

### ਕਾਰਵਾਈ, ਇਨਪੁੱਟ ਅਤੇ ਪਛਾਣ

- ਕਾਰਵਾਈ ਹੈ `invoke_agent_responses_api` (Responses ਪ੍ਰੋਟੋਕੋਲ) ਜਾਂ `invoke_agent_invocations_api`. ਟਾਰਗੇਟ ਦਾ ਨਾਮ ਇਨ੍ਹਾਂ ਵਿੱਚੋਂ ਬਿਲਕੁਲ ਇੱਕ ਨਾਲ ਦਿਓ `agent_name` ਜਾਂ `agent_endpoint_id`. ਪ੍ਰੋਂਪਟ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਕੰਮ ਕਰਦੇ ਹਨ; ਵਰਕਫ਼ਲੋ ਏਜੰਟ ਨਹੀਂ।
- `input` ਏਜੰਟ ਨੂੰ ਮਿਲਦਾ ਹੈ। ਇਵੈਂਟ ਟ੍ਰਿਗਰਾਂ ਲਈ ਇਵੈਂਟ ਪੇਲੋਡ ਇਸਦੀ ਥਾਂ ਲੈਂਦਾ ਹੈ।
- ਮੂਲ ਰੂਪ ਵਿੱਚ ਰੂਟੀਨ ਇਸ ਤਰ੍ਹਾਂ ਚੱਲਦੀ ਹੈ **ਏਜੰਟ ਦੀ ਪਛਾਣ**. `authorization.identity: creator` ਇਸਨੂੰ ਤੁਹਾਡੇ ਵਜੋਂ ਚਲਾਉਂਦੀ ਹੈ, ਪਰ ਤੁਸੀਂ ਇਹ ਸਿਰਫ਼ ਰੂਟੀਨ ਬਣਾਉਂਦੇ ਸਮੇਂ ਸੈੱਟ ਕਰ ਸਕਦੇ ਹੋ।
- ਅਸਫਲ ਡਿਸਪੈਚਾਂ ਨੂੰ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ (ਵੱਧ ਤੋਂ ਵੱਧ 5 ਕੋਸ਼ਿਸ਼ਾਂ). ਰਨ ਨੂੰ ਪੂਰਾ ਤਦ ਮੰਨਿਆ ਜਾਂਦਾ ਹੈ ਜਦੋਂ ਏਜੰਟ ਐਂਡਪੌਇੰਟ 2xx ਸਥਿਤੀ ਨਾਲ ਕਾਲ ਸਵੀਕਾਰ ਕਰ ਲੈਂਦਾ ਹੈ, ਨਾ ਕਿ ਜਦੋਂ ਏਜੰਟ ਆਪਣਾ ਕੰਮ ਪੂਰਾ ਕਰਦਾ ਹੈ।

### YAML ਫ਼ਾਈਲ ਜਾਂ ਕਮਾਂਡ ਲਾਈਨ?

| ਵਰਤੋ | ਕਦੋਂ |
|-----|------|
| ਇੱਕ YAML ਫ਼ਾਈਲ (`--file`, ਜਾਂ `manage_routines.py create FILE`) | ਜਿਸਦੀ ਸਮੀਖਿਆ ਹੋ ਸਕੇ, ਦੁਹਰਾਈ ਜਾ ਸਕੇ ਅਤੇ ਜਿਸਨੂੰ ਸੋਰਸ ਕੰਟਰੋਲ ਵਿੱਚ ਰੱਖਿਆ ਜਾ ਸਕੇ |
| ਫਲੈਗ (`azd ai routine create --trigger ...`) | ਇੱਕ ਤੇਜ਼ ਪ੍ਰਯੋਗ |

**ਫੀਲਡਾਂ ਦੇ ਨਾਮ ਟੂਲ ਅਨੁਸਾਰ ਵੱਖਰੇ ਹਨ.** ਵਿੱਚਲੀਆਂ ਫ਼ਾਈਲਾਂ [`routines/`](../../../lesson-10-routines/routines) camelCase ਨਾਮ ਵਰਤਦੀਆਂ ਹਨ `azd` ਦੀ ਉਮੀਦ ਕਰਦਾ ਹੈ (`cronExpression`, `timeZone`, `agentName`). `azd` ਰੱਦ ਕੀਤਾ ਗਿਆ snake_case ਵਿੱਚ `--file` ਸਾਡੇ ਟੈਸਟ ਵਿੱਚ। REST API ਅਤੇ Python SDK ਵਰਤਦੇ ਹਨ snake_case (`cron_expression`), ਇਸ ਲਈ `manage_routines.py` ਤੁਹਾਡੇ ਲਈ ਰੂਪਾਂਤਰਿਤ ਕਰਦਾ ਹੈ।

## 2. ਟारਗੇਟ ਏਜੰਟ ਬਣਾਓ

ਨਮੂਨਾ ਏਜੰਟ ਵਿੱਚ ਸਿਰਫ਼ ਹਦਾਇਤਾਂ ਹਨ: ਇਹ ਕੁਝ ਨੋਟਾਂ ਨੂੰ ਤਿੰਨ ਬੁਲੇਟਾਂ ਵਾਲੇ ਸਟੈਂਡਅੱਪ ਡਾਈਜੈਸਟ ਵਿੱਚ ਬਦਲਦਾ ਹੈ। ਐਂਡਪੌਇੰਟ ਸੈੱਟ ਕਰੋ, ਫਿਰ ਇਸਨੂੰ ਬਣਾਓ।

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

## 3. ਰੂਟੀਨ ਭੇਜੇ ਬਿਨਾਂ ਇਸਦਾ ਪ੍ਰੀਵਿਊ ਕਰੋ

`--dry-run` ਫ਼ਾਈਲ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ (cron ਦੀ ਘੱਟੋ-ਘੱਟ ਸੀਮਾ, ਸਮਾਂ ਖੇਤਰ, ਇੱਕ ਟ੍ਰਿਗਰ, ਇੱਕ ਏਜੰਟ ਫੀਲਡ) ਅਤੇ SDK ਬਾਡੀ ਪ੍ਰਿੰਟ ਕਰਦਾ ਹੈ। ਕੁਝ ਵੀ ਨਹੀਂ ਬਣਾਇਆ ਜਾਂਦਾ।

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. ਹੁਣ ਤੋਂ ਪੰਜ ਮਿੰਟ ਬਾਅਦ ਇੱਕ ਵਾਰ ਚਲਾਓ

`--run-in-minutes` ਫ਼ਾਈਲ ਦੀ ਪਲੇਸਹੋਲਡਰ ਮਿਤੀ ਨੂੰ UTC ਵਿੱਚ "ਹੁਣ ਤੋਂ N ਮਿੰਟ ਬਾਅਦ" ਨਾਲ ਬਦਲਦਾ ਹੈ।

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

ਬਣਾਉਣ ਤੋਂ ਤੁਰੰਤ ਬਾਅਦ, `runs` ਪਹਿਲਾਂ ਹੀ ਇੱਕ ਰਨ ਦਿਖਾਉਂਦਾ ਹੈ, `Running` ਪੜਾਅ ਵਿੱਚ `queued`। ਸਮਾਂ ਲੰਘਣ ਤੋਂ ਬਾਅਦ ਇਸਨੂੰ ਮੁੜ ਚਲਾਓ: ਇਹ ਬਣ ਜਾਂਦਾ ਹੈ `Finished` / `completed`, ਨਾਲ `attempt_source` `timer_delivery`, ਇੱਕ `response_id` ਅਤੇ ਇੱਕ `task_id`। ਸਾਡੇ ਟੈਸਟ ਵਿੱਚ ਰਨ ਆਪਣੇ ਟ੍ਰਿਗਰ ਸਮੇਂ ਤੋਂ ਲਗਭਗ ਇੱਕ ਸਕਿੰਟ ਬਾਅਦ ਖ਼ਤਮ ਹੋਇਆ।

ਰੂਟੀਨ ਨੂੰ ਮੰਗ 'ਤੇ ਚਲਾਓ `dispatch`; ਇਨਪੁੱਟ ਸਿਰਫ਼ ਇਸ ਰਨ 'ਤੇ ਲਾਗੂ ਹੁੰਦਾ ਹੈ:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. ਸਮਾਂ-ਸਾਰਣੀ ਅਨੁਸਾਰ ਚਲਾਓ, ਫਿਰ ਰੋਕੋ

ਹਫ਼ਤੇ ਦੇ ਦਿਨਾਂ ਵਾਲੀ ਰੂਟੀਨ ਬਣਾਓ, ਇਸਨੂੰ ਸੂਚੀਬੱਧ ਕਰੋ, ਫਿਰ ਅਯੋਗ ਅਤੇ ਮੁੜ ਯੋਗ ਕਰੋ। ਅਯੋਗ ਰੂਟੀਨ ਕਦੇ ਨਹੀਂ ਚੱਲਦੀ।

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

ਦੋ `*.disabled.yaml` ਫ਼ਾਈਲਾਂ ਵਿੱਚ ਬਣਾਈਆਂ ਰੂਟੀਨਾਂ ਦਿਖਾਈਆਂ ਗਈਆਂ ਹਨ `enabled: false`: ਇੱਕ ਸ਼ੁੱਕਰਵਾਰ ਸਮਾਪਤੀ-ਸਾਰ, ਅਤੇ ਇੱਕ ਜਿਸ ਵਿੱਚ `authorization.identity: creator`। ਇਨ੍ਹਾਂ ਨੂੰ ਅਯੋਗ ਬਣਾ ਕੇ ਬਣਾਓ, ਇਨ੍ਹਾਂ ਨੂੰ ਪੜ੍ਹੋ `show`, ਅਤੇ ਸਿਰਫ਼ ਉਦੋਂ ਯੋਗ ਕਰੋ ਜਦੋਂ ਤੁਹਾਡਾ ਇਰਾਦਾ ਹੋਵੇ।

## 6. ਇਹੀ ਕੰਮ `azd`

`azd` ਉਹੀ ਫ਼ਾਈਲਾਂ ਪੜ੍ਹਦਾ ਹੈ। ਕਮਾਂਡਾਂ ਲਈ ਪ੍ਰੋਜੈਕਟ ਐਂਡਪੌਇੰਟ ਦੀ ਲੋੜ ਹੈ (`-p`, ਜਾਂ `azd ai project set`) ਅਤੇ ਸਾਈਨ-ਇਨ ਕੀਤਾ ਹੋਇਆ `az` ਸੈਸ਼ਨ। ਹੌਲੀ ਮਸ਼ੀਨ 'ਤੇ ਪਹਿਲੀ ਕਾਲ ਸਾਈਨ-ਇਨ ਗਲਤੀ ਨਾਲ ਅਸਫਲ ਹੋ ਸਕਦੀ ਹੈ, ਜਦ ਤੱਕ Azure CLI ਟੋਕਨ ਕੈਸ਼ ਨਾ ਹੋ ਜਾਵੇ; ਚਲਾਓ `az account get-access-token` ਇੱਕ ਵਾਰ ਅਤੇ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ।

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

ਫਲੈਗ ਤੇਜ਼ ਪ੍ਰਯੋਗਾਂ ਲਈ ਹਨ, ਉਦਾਹਰਨ ਲਈ `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`। ਟ੍ਰਿਗਰ ਦੀ ਕਿਸਮ, ਕਾਰਵਾਈ ਦੀ ਕਿਸਮ ਅਤੇ ਡਿਸਪੈਚ ਪਛਾਣ ਸਿਰਫ਼ ਬਣਾਉਣ ਵੇਲੇ ਸੈੱਟ ਕੀਤੇ ਜਾ ਸਕਦੇ ਹਨ; `update` ਬਾਕੀ ਬਦਲਦਾ ਹੈ। ਚਲਾਓ `azd ai routine create --help` ਪੂਰੀ ਸੂਚੀ ਲਈ।

## ਸਾਫ਼-ਸਫ਼ਾਈ

ਮਿਟਾਓ **ਪਹਿਲਾਂ ਰੂਟੀਨਾਂ, ਫਿਰ ਏਜੰਟ**. ਪਿੱਛੇ ਰਹਿ ਗਈ ਰੂਟੀਨ ਅਜਿਹੇ ਏਜੰਟ ਨੂੰ ਚਲਾਉਂਦੀ ਰਹਿੰਦੀ ਹੈ ਜੋ ਹੁਣ ਮੌਜੂਦ ਨਹੀਂ, ਜਾਂ ਜੇ ਉਹ ਮੌਜੂਦ ਹੈ ਤਾਂ ਟੋਕਨ ਖਰਚਦੀ ਰਹਿੰਦੀ ਹੈ। ਜੋ ਨਾਮ ਕਦੇ ਬਣੇ ਹੀ ਨਹੀਂ, ਉਹ ਸਿਰਫ਼ "not found" ਦੱਸਦੇ ਹਨ।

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

`list` ਏਜੰਟ ਮਿਟਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਤੁਹਾਡੀਆਂ ਕੋਈ ਚੀਜ਼ਾਂ ਨਹੀਂ ਦਿਖਾਉਣਾ ਚਾਹੀਦਾ।

## ਆਫ਼ਲਾਈਨ ਹਿੱਸਿਆਂ ਦੀ ਜਾਂਚ ਕਰੋ

ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ: `python -m unittest discover -v -s tests -p test_routines.py`। ਇਸਨੂੰ Azure ਪਹੁੰਚ ਦੀ ਲੋੜ ਨਹੀਂ।

## ਸਮੱਸਿਆ-ਨਿਵਾਰਣ

| ਲੱਛਣ | ਕਾਰਨ ਅਤੇ ਹੱਲ |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | 5 ਮਿੰਟਾਂ ਤੋਂ ਘੱਟ ਦਾ cron ਅੰਤਰਾਲ। ਵਰਤੋ `*/5` ਜਾਂ ਇਸ ਤੋਂ ਹੌਲਾ। |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | ਤੁਸੀਂ `azd` ਬਣਾਉਣ ਵਾਲੀ ਕਮਾਂਡ ਨੂੰ ਇੱਕ snake_case ਫ਼ਾਈਲ ਦਿੱਤੀ। camelCase ਵਰਤੋ, ਜਾਂ ਇਸ ਨਾਲ ਬਣਾਓ `manage_routines.py`. |
| `azd` ਇਸ ਨਾਲ ਅਸਫਲ ਹੁੰਦਾ ਹੈ `AzureDeveloperCLICredential: exit status 1` | ਹੌਲਾ `az` ਟੋਕਨ ਪ੍ਰਾਪਤ ਕਰਨਾ। ਚਲਾਓ `az account get-access-token` ਇੱਕ ਵਾਰ, ਫਿਰ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ। |
| `azd ai routine list` "No routines found" ਦੱਸਦਾ ਹੈ | 1.0.0 ਵਿੱਚ ਦੇਖਿਆ ਗਿਆ, ਜਦੋਂ ਸੇਵਾ ਵਿੱਚ ਰੂਟੀਨਾਂ ਮੌਜੂਦ ਸਨ। ਵਰਤੋ `python manage_routines.py list`. |
| ਇੱਕ ਵਾਰ ਚੱਲਣ ਵਾਲੀ ਰੂਟੀਨ ਕਦੇ ਨਹੀਂ ਚੱਲਦੀ | `at` ਬੀਤੇ ਸਮੇਂ ਵਿੱਚ ਹੈ, ਇਸ ਵਿੱਚ UTC ਆਫ਼ਸੈੱਟ ਨਹੀਂ, ਜਾਂ ਰੂਟੀਨ ਅਯੋਗ ਹੈ। |
| ਰਨ ਦਾ `response_id` | ਪ੍ਰਾਪਤ ਕਰਦੇ ਸਮੇਂ 404 `runs` ਇਸ ਦੀ ਬਜਾਏ ਰਨ ਰਿਕਾਰਡ ਪੜ੍ਹੋ। |
| ਇਜਾਜ਼ਤ ਦੀ ਗਲਤੀ | ਤੁਹਾਨੂੰ ਪ੍ਰੋਜੈਕਟ 'ਤੇ Foundry User ਜਾਂ ਇਸ ਤੋਂ ਉੱਚੀ ਭੂਮਿਕਾ ਦੀ ਲੋੜ ਹੈ। |

## ਅਗਲੇ ਕਦਮ

- ਰੂਟੀਨ ਰਨ, ਲਾਗਤ ਅਤੇ ਅਸਫਲਤਾਵਾਂ ਦੀ ਨਿਗਰਾਨੀ ਕਰੋ [ਪਾਠ 12: ਉਤਪਾਦਨ ਨਿਗਰਾਨੀ](../lesson-12-production-monitoring/README.md).
- ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ ਕਾਲਾਂ ਨਾਲ ਤੁਲਨਾ ਕਰੋ [ਪਾਠ 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## ਸਰੋਤ

- [ਰੂਟੀਨਾਂ ਨਾਲ ਏਜੰਟ ਚਲਾਓ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ ਰਿਮਾਈਂਡਰ ਟੂਲ (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->