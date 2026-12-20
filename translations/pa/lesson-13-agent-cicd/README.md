# ਪਾਠ 13: CI ਨਾਲ ਏਜੰਟ ਭੇਜੋ/CD

ਪਾਠ 4 ਅਤੇ 5 ਵਿੱਚ ਤੁਸੀਂ Developer Onboarding ਏਜੰਟ ਨੂੰ ਹੱਥੀਂ ਤੈਨਾਤ ਕੀਤਾ ਸੀ `azd deploy`ਨਾਲ। ਪਹਿਲੀ ਰਿਲੀਜ਼ ਲਈ ਇਹ ਠੀਕ ਹੈ। ਦਸਵੀਂ ਵਾਰ ਇਹ ਨਹੀਂ ਚੱਲਦਾ: ਕਿਸੇ ਨੂੰ ਯਾਦ ਨਹੀਂ ਰਹਿੰਦਾ ਕਿ ਕਿਹੜਾ ਵਰਜਨ ਲਾਈਵ ਹੈ, ਕੋਈ ਜਾਂਚਾਂ ਮੁੜ ਨਹੀਂ ਚਲਾਉਂਦਾ, ਅਤੇ ਖਰਾਬ ਪ੍ਰੋਂਪਟ ਬਦਲਾਅ ਕਿਸੇ ਦੇ ਪੜ੍ਹਨ ਤੋਂ ਪਹਿਲਾਂ ਹੀ ਵਰਤੋਂਕਾਰਾਂ ਤੱਕ ਪਹੁੰਚ ਜਾਂਦਾ ਹੈ।

ਇਸ ਪਾਠ ਵਿੱਚ ਤੁਸੀਂ ਉਸੇ ਏਜੰਟ ਦੇ ਆਲੇ-ਦੁਆਲੇ ਇੱਕ ਪਾਈਪਲਾਈਨ ਬਣਾਉਂਦੇ ਹੋ। ਹਰ ਪੁਲ ਰਿਕਵੈਸਟ ਦੀ ਜਾਂਚ ਹੁੰਦੀ ਹੈ। ਹਰ ਮਰਜ ਬਣਾਇਆ ਜਾਂਦਾ ਹੈ, ਟੈਸਟ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਸਟੇਜਿੰਗ ਵਿੱਚ ਤੈਨਾਤ ਹੁੰਦਾ ਹੈ, ਸਮੋਕ ਟੈਸਟ ਹੁੰਦਾ ਹੈ, ਅਤੇ ਕਿਸੇ ਵਿਅਕਤੀ ਦੀ ਮਨਜ਼ੂਰੀ ਤੋਂ ਬਾਅਦ ਹੀ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਭੇਜਿਆ ਜਾਂਦਾ ਹੈ। ਤੁਹਾਨੂੰ ਤੁਰੰਤ ਕਾਪੀ ਕਰਨ ਲਈ ਤਿਆਰ GitHub Actions ਦੇ ਦੋ ਵਰਕਫਲੋ, ਆਪਣੇ ਲੈਪਟਾਪ ਉੱਤੇ ਮੁੜ ਚਲਾਈ ਜਾ ਸਕਣ ਵਾਲੀ ਸਮੋਕ-ਟੈਸਟ ਫ਼ਾਈਲ, ਇੱਕ ਛੋਟਾ ਮੁਲਾਂਕਣ, ਅਤੇ ਰੋਲਬੈਕ ਰਨਬੁੱਕ ਮਿਲਦੀ ਹੈ।

> **ਸਥਿਤੀ:** 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚਿਆ ਗਿਆ। `azd ai eval` ਕਮਾਂਡ (ਐਕਸਟੈਂਸ਼ਨ `azure.ai.evaluations` 1.0.0-beta.2) ਅਤੇ `microsoft/ai-agent-evals` GitHub Action **ਬੀਟਾ**, ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ Learn CI/CD ਮਾਰਗਦਰਸ਼ਨ ਦੇ ਕੁਝ ਹਿੱਸੇ **(ਪ੍ਰੀਵਿਊ)**. ਵਜੋਂ ਦਰਸਾਏ ਗਏ ਹਨ। ਕਮਾਂਡਾਂ ਅਤੇ ਆਉਟਪੁੱਟ ਬਦਲ ਸਕਦੇ ਹਨ। Learn ਦੇ ਪੰਨੇ [ਸਰੋਤਾਂ](#sources).

> **ਵਿੱਚ ਦਿੱਤੇ ਹਨ।:** ਵਿੱਚ ਔਫ਼ਲਾਈਨ ਟੈਸਟ `tests/test_agent_cicd.py` ਅਤੇ `actionlint` ਦੋਵੇਂ ਵਰਕਫਲੋ ਟੈਂਪਲੇਟਾਂ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ। ਵਰਕਫਲੋ ਵੱਲੋਂ ਚਲਾਈਆਂ ਜਾਣ ਵਾਲੀਆਂ ਕਮਾਂਡਾਂ ਨੂੰ azd 1.40.2 ਅਤੇ `azure.ai.agents` 1.3.1. **ਨਾਲ ਇੱਕ ਅਸਥਾਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ ਹੱਥੀਂ ਮੁੜ ਚਲਾਇਆ ਗਿਆ। ਕੋਈ GitHub-hosted ਵਰਕਫਲੋ ਰਨ ਨਹੀਂ ਕੀਤਾ ਗਿਆ, ਅਤੇ `azd pipeline config` ਨੂੰ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ।.** ਪੂਰੀ ਸੂਚੀ [ਵੈਧਤਾ ਜਾਂਚ](#what-is-validated).

## ਵਿੱਚ ਹੈ।

ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

- ਇਸ ਪਾਠ ਤੋਂ ਬਾਅਦ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:
- ਸਮਝਾਓ ਕਿ ਏਜੰਟ ਭੇਜਣਾ ਇੱਕ ਆਮ ਐਪ ਭੇਜਣ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰਾ ਹੈ। (OIDC)ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਬਿਨਾਂ ਪਾਸਵਰਡ ਦੇ GitHub ਤੋਂ Azure ਸਾਈਨ-ਇਨ ਸੈੱਟ ਅੱਪ ਕਰੋ, ਅਤੇ ਜਾਣੋ ਕਿ `azd pipeline config` ਕੀ ਬਣਾਉਂਦਾ ਹੈ।
- ਮੁਲਾਂਕਣ ਦੀ ਪਾਸ ਦਰ ਨਾਲ ਪੁਲ ਰਿਕਵੈਸਟਾਂ ਨੂੰ ਰੋਕੋ `azd ai eval`.
- ਸਟੇਜਿੰਗ ਵਿੱਚ ਤੈਨਾਤ ਕਰੋ, ਸਮੋਕ ਟੈਸਟ ਕਰੋ ਅਤੇ ਮਨਜ਼ੂਰੀ ਤੋਂ ਬਾਅਦ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਭੇਜੋ, ਬਿਨਾਂ ਜਾਂਚੇ ਵਰਜਨ ਵੱਲ ਟ੍ਰੈਫ਼ਿਕ ਭੇਜੇ।
- ਐਂਡਪੌਇੰਟ ਨੂੰ ਜਾਣੇ-ਪਛਾਣੇ ਚੰਗੇ ਵਰਜਨ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਕੇ ਰੋਲਬੈਕ ਕਰੋ।
- ਪਾਈਪਲਾਈਨ ਨੂੰ ਘੱਟ ਖ਼ਰਚ ਵਾਲੀ, ਫੋਰਕ ਪੁਲ ਰਿਕਵੈਸਟਾਂ ਲਈ ਸੁਰੱਖਿਅਤ, ਅਤੇ ਸਪਲਾਈ-ਚੇਨ ਹਮਲਿਆਂ ਤੋਂ ਮਜ਼ਬੂਤ ਰੱਖੋ।

## ਪੂਰਵ-ਲੋੜਾਂ

| ਤੁਹਾਨੂੰ ਇਹ ਚਾਹੀਦਾ ਹੈ | ਕਿਉਂ |
| --- | --- |
| ਪਾਠ 4 ਦਾ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ, ਘੱਟੋ-ਘੱਟ ਇੱਕ ਵਾਰ ਤੈਨਾਤ ਕੀਤਾ ਹੋਇਆ | ਪਾਈਪਲਾਈਨ ਤੈਨਾਤ ਕਰਦੀ ਹੈ `lesson-4-agentdeployment/hosted-agent`. |
| [ਪਾਠ 3](../lesson-3-agent-evals/README.md) (ਮੁਲਾਂਕਣਾਂ) | ਗੇਟ, ਜੱਜ-ਸਕੋਰ ਵਾਲੇ ਮੁਲਾਂਕਣਕਾਰਾਂ ਦੇ ਵਿਚਾਰ ਨੂੰ ਮੁੜ ਵਰਤਦਾ ਹੈ। |
| ਇੱਕ GitHub ਰਿਪੋਜ਼ਟਰੀ ਜਿਸ ਦਾ ਪ੍ਰਬੰਧਨ ਤੁਸੀਂ ਕਰ ਸਕੋ, ਅਤੇ ਜਿਸ ਵਿੱਚ ਵਾਤਾਵਰਣ ਹੋਣ | ਵਾਤਾਵਰਣਾਂ ਵਿੱਚ ਮਨਜ਼ੂਰੀਆਂ ਅਤੇ ਹਰ ਪੜਾਅ ਦੇ ਵੇਰੀਏਬਲ ਹੁੰਦੇ ਹਨ। GitHub Free ਯੋਜਨਾ ਉੱਤੇ ਵਾਤਾਵਰਣ ਸਿਰਫ਼ ਜਨਤਕ ਰਿਪੋਜ਼ਟਰੀਆਂ ਲਈ ਉਪਲਬਧ ਹਨ। |
| Azure Developer CLI (`azd`) 1.40.2 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ | ਟੈਂਪਲੇਟ 1.40.2 ਨੂੰ ਪਿੰਨ ਕਰਦੇ ਹਨ। |
| ਇਹ `azure.ai.agents` ਐਕਸਟੈਂਸ਼ਨ (1.3.1) | ਇਸ ਨਾਲ ਇੰਸਟਾਲ ਕਰੋ `azd extension install azure.ai.agents --version 1.3.1`. |
| ਇਹ `azure.ai.evaluations` ਐਕਸਟੈਂਸ਼ਨ (**ਬੀਟਾ**, 1.0.0-beta.2) | ਇਸ ਨਾਲ ਇੰਸਟਾਲ ਕਰੋ `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. `microsoft.foundry` ਐਕਸਟੈਂਸ਼ਨ ਪੈਕੇਜ ਵਿੱਚ ਇਹ ਸ਼ਾਮਲ ਨਹੀਂ ਹੈ, ਇਸ ਲਈ ਇਸ ਨੂੰ ਸਪਸ਼ਟ ਤੌਰ 'ਤੇ ਇੰਸਟਾਲ ਕਰੋ। |
| Python 3.13 | ਪਾਠ 4 ਦੇ ਏਜੰਟ ਦੇ ਟੈਸਟ CI ਵਿੱਚ 3.13 ਉੱਤੇ ਚੱਲਦੇ ਹਨ। |
| GitHub CLI (`gh`) | ਵੇਰੀਏਬਲ ਸੈੱਟ ਕਰਦਾ ਹੈ ਅਤੇ ਐਕਸ਼ਨ ਪਿੰਨਾਂ ਦੀ ਪੁਸ਼ਟੀ ਕਰਦਾ ਹੈ। |
| `jq` ਅਤੇ `yq` (ਵਿਕਲਪਿਕ) | ਆਪਣੇ ਕੰਪਿਊਟਰ ਉੱਤੇ ਵਰਕਫਲੋ ਦੇ ਪੜਾਅ ਮੁੜ ਚਲਾਓ। ਟੈਂਪਲੇਟ, GitHub-hosted ਰਨਰਾਂ ਉੱਤੇ ਪਹਿਲਾਂ ਤੋਂ ਮੌਜੂਦ ਕਾਪੀਆਂ ਵਰਤਦੇ ਹਨ। |
| Microsoft Entra ਐਪ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਬਣਾਉਣ ਅਤੇ Foundry ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ ਭੂਮਿਕਾਵਾਂ ਦੇਣ ਦੀ ਇਜਾਜ਼ਤ | OIDC ਲਈ ਪਾਈਪਲਾਈਨ ਦੀ ਪਛਾਣ ਲੋੜੀਂਦੀ ਹੈ। ਜੇ ਤੁਸੀਂ ਇਹ ਨਹੀਂ ਕਰ ਸਕਦੇ, ਤਾਂ ਪ੍ਰਸ਼ਾਸਕ ਨੂੰ ਪੁੱਛੋ। |

ਟੈਂਪਲੇਟ ਮਾਡਲ ਤੈਨਾਤੀ ਦਾ ਨਾਮ ਇੱਥੋਂ ਪੜ੍ਹਦੇ ਹਨ `MODEL_DEPLOYMENT` ਵੇਰੀਏਬਲ ਤੋਂ, ਅਤੇ ਕੋਰਸ ਵਰਤਦਾ ਹੈ `gpt-5.1` ਚੈਟ ਲਈ ਅਤੇ ਮੁਲਾਂਕਣ ਜੱਜ ਲਈ। ਮਾਡਲ ਪ੍ਰਕਾਸ਼ਿਤ ਸਮਾਂ-ਸਾਰਣੀ ਅਨੁਸਾਰ ਬੰਦ ਕੀਤੇ ਜਾਂਦੇ ਹਨ, ਇਸ ਲਈ [ਮਾਡਲ ਬੰਦ ਹੋਣ ਦੀ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ਉਸ ਪਾਈਪਲਾਈਨ ਲਈ ਤੈਨਾਤੀ ਚੁਣਨ ਤੋਂ ਪਹਿਲਾਂ ਦੇਖੋ ਜੋ ਕਈ ਮਹੀਨਿਆਂ ਤੱਕ ਚੱਲੇਗੀ।

## ਏਜੰਟ ਭੇਜਣਾ ਐਪ ਭੇਜਣ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰਾ ਹੈ

ਏਜੰਟ ਪਾਈਪਲਾਈਨ ਦੇ ਪੜਾਅ ਵੀ ਹੋਰ ਪਾਈਪਲਾਈਨਾਂ ਵਰਗੇ ਹੀ ਹਨ: ਬਣਾਉਣਾ, ਟੈਸਟ ਕਰਨਾ, ਤੈਨਾਤ ਕਰਨਾ, ਰਿਲੀਜ਼ ਕਰਨਾ। ਫ਼ਰਕ ਇਹ ਹੈ ਕਿ ਹਰ ਪੜਾਅ ਕੀ ਭਰੋਸਾ ਦੇ ਸਕਦਾ ਹੈ।

| ਮੁੱਦਾ | ਆਮ ਐਪ ਪਾਈਪਲਾਈਨ | ਏਜੰਟ ਪਾਈਪਲਾਈਨ |
| --- | --- | --- |
| ਪਾਸ ਹੋਏ ਟੈਸਟ ਦਾ ਮਤਲਬ | ਇੱਕੋ ਇਨਪੁੱਟ, ਇੱਕੋ ਆਉਟਪੁੱਟ। ਤੁਸੀਂ ਬਰਾਬਰੀ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹੋ। | ਇੱਕੋ ਪ੍ਰੋਂਪਟ ਨੂੰ ਹਰ ਵਾਰ ਵੱਖਰੇ ਸ਼ਬਦਾਂ ਵਿੱਚ ਜਵਾਬ ਮਿਲਦਾ ਹੈ। **ਸਮੋਕ ਕੇਸ** ਏਜੰਟ ਦੇ ਚਾਲੂ ਹੋਣ ਅਤੇ ਆਪਣੇ ਦਾਇਰੇ ਵਿੱਚ ਰਹਿਣ ਦੀ ਪੁਸ਼ਟੀ ਕਰਨ ਲਈ ਢਿੱਲੇ, ਅੱਖਰਾਂ ਦੇ ਵੱਡੇ-ਛੋਟੇ ਰੂਪ ਤੋਂ ਬੇਪਰਵਾਹ ਸਬਸਟ੍ਰਿੰਗਾਂ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ। ਇੱਕ **ਮੁਲਾਂਕਣ** ਗੁਣਵੱਤਾ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ: ਇੱਕ ਜੱਜ ਮਾਡਲ ਡੇਟਾਸੈੱਟ ਉੱਤੇ ਜਵਾਬਾਂ ਨੂੰ ਦਰਜਾ ਦਿੰਦਾ ਹੈ, ਅਤੇ ਗੇਟ ਦੀ ਕਸੌਟੀ ਪਾਸ ਦਰ ਹੁੰਦੀ ਹੈ, ਨਾ ਕਿ "ਸਭ ਹਰੇ"। |
| ਕਮਿਟ ਤੋਂ ਬਿਨਾਂ ਕੀ ਬਦਲਦਾ ਹੈ | ਲਗਭਗ ਕੁਝ ਵੀ ਨਹੀਂ: ਨਿਰਭਰਤਾਵਾਂ ਲੌਕ ਹਨ। | ਮਾਡਲ ਤੈਨਾਤੀ ਦੇ (ਵਰਜਨ ਬੰਦ ਹੁੰਦੇ ਹਨ, ਕੋਟਾ ਬਦਲਦਾ ਹੈ), ਟੂਲ ਐਂਡਪੌਇੰਟ ਅਤੇ ਵੈਕਟਰ ਸਟੋਰ ਦੀ ਸਮੱਗਰੀ ਵੀ ਬਦਲਦੀ ਹੈ। ਇੱਕੋ ਕਮਿਟ ਅਗਲੇ ਹਫ਼ਤੇ ਵੱਖਰਾ ਵਿਹਾਰ ਕਰ ਸਕਦਾ ਹੈ, ਇਸ ਲਈ ਸਮਾਂ-ਸਾਰਣੀ ਅਨੁਸਾਰ ਵੀ ਜਾਂਚਾਂ ਚਲਾਓ ([ਪਾਠ 12](../lesson-12-production-monitoring/README.md)). |
| ਤੈਨਾਤੀ ਬਨਾਮ ਰਿਲੀਜ਼ | ਤੈਨਾਤੀ ਹੀ ਰਿਲੀਜ਼ ਹੈ। | `azd deploy` ਇੱਕ ਨਵਾਂ, ਅਪਰਿਵਰਤਨਸ਼ੀਲ ਏਜੰਟ **ਵਰਜਨ**. ਬਣਾਉਂਦਾ ਹੈ। ਜਦ ਤੱਕ ਤੁਸੀਂ ਕਿਸੇ ਵਰਜਨ ਨੂੰ ਪਿੰਨ ਨਹੀਂ ਕਰਦੇ, ਏਜੰਟ ਦਾ ਐਂਡਪੌਇੰਟ ਸਭ ਤੋਂ ਨਵਾਂ ਵਰਜਨ ਦਿੰਦਾ ਹੈ। ਰਿਲੀਜ਼ ਕਰਨਾ ਰੂਟਿੰਗ ਵਿੱਚ ਤਬਦੀਲੀ ਹੈ, ਇਸ ਲਈ ਪਹਿਲਾਂ ਪ੍ਰੋਡਕਸ਼ਨ ਨੂੰ ਪਿੰਨ ਕਰੋ। |
| ਰੋਲਬੈਕ | ਪੁਰਾਣੀ ਬਿਲਡ ਮੁੜ ਤੈਨਾਤ ਕਰੋ। | ਐਂਡਪੌਇੰਟ ਨੂੰ ਪੁਰਾਣੇ ਵਰਜਨ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰੋ। ਵਰਜਨ ਉਦੋਂ ਤੱਕ ਰਹਿੰਦੇ ਹਨ ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਉਨ੍ਹਾਂ ਨੂੰ ਮਿਟਾਉਂਦੇ ਨਹੀਂ, ਅਤੇ ਵਰਜਨ ਨੰਬਰ ਕਦੇ ਵੀ ਮੁੜ ਵਰਤੇ ਨਹੀਂ ਜਾਂਦੇ। |
| ਪਛਾਣਾਂ | ਇੱਕ ਤੈਨਾਤੀ ਪਛਾਣ। | ਪਾਈਪਲਾਈਨ ਪਛਾਣ ਤੈਨਾਤ ਕਰਦੀ ਹੈ। ਹਰ ਏਜੰਟ ਦੀ ਆਪਣੀ ਪਛਾਣ ਰਨਟਾਈਮ ਉੱਤੇ ਮਾਡਲਾਂ ਅਤੇ ਟੂਲਾਂ ਨੂੰ ਕਾਲ ਕਰਦੀ ਹੈ। ਹਰ ਇੱਕ ਨੂੰ ਸਿਰਫ਼ ਲੋੜੀਂਦੀਆਂ ਭੂਮਿਕਾਵਾਂ ਦਿਓ। |
| ਵਾਤਾਵਰਣ | ਅਕਸਰ ਕਈ ਸਲਾਟਾਂ ਵਾਲੀ ਇੱਕ ਐਪ। | Learn ਹਰ ਵਾਤਾਵਰਣ ਲਈ ਇੱਕ Foundry ਪ੍ਰੋਜੈਕਟ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕਰਦਾ ਹੈ। |
| ਟੈਸਟ ਰਨ ਦੀ ਲਾਗਤ | CPU ਮਿੰਟ। | ਮਾਡਲ ਟੋਕਨ ਵੀ। ਇਸ ਪਾਠ ਦੇ ਮੁੜ ਚਲਾਏ ਟੈਸਟ ਵਿੱਚ ਪੰਜ ਕਤਾਰਾਂ ਵਾਲੇ ਮੁਲਾਂਕਣ ਨੇ ਲਗਭਗ 10 ਤੋਂ 12 ਹਜ਼ਾਰ ਜੱਜ ਟੋਕਨ ਵਰਤੇ ਅਤੇ ਕਰੀਬ ਇੱਕ ਮਿੰਟ ਲਿਆ। |

## ਇਸ ਪਾਠ ਵਿੱਚ ਕੀ ਹੈ

| ਮਾਰਗ | ਇਹ ਕੀ ਹੈ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | ਇਸ ਵੱਲ ਪੁਸ਼ ਕਰੋ `main`: ਬਣਾਓ ਅਤੇ ਟੈਸਟ ਕਰੋ, ਸਟੇਜਿੰਗ ਵਿੱਚ ਤੈਨਾਤ ਕਰੋ, ਸਮੋਕ ਟੈਸਟ ਕਰੋ, ਫਿਰ ਮਨਜ਼ੂਰੀ ਤੋਂ ਬਾਅਦ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਭੇਜੋ। |
| `workflows/evaluate-agent.yml` | ਪੁਲ ਰਿਕਵੈਸਟ ਗੇਟ: ਸਭ ਲਈ ਔਫ਼ਲਾਈਨ ਜਾਂਚਾਂ, ਅਤੇ ਉਸੇ ਰਿਪੋਜ਼ਟਰੀ ਦੀਆਂ ਪੁਲ ਰਿਕਵੈਸਟਾਂ ਲਈ ਲਾਈਵ ਮੁਲਾਂਕਣ। |
| `smoke-cases.json` | ਕੋਰਸ ਦੇ ਸਮੋਕ ਵਰਕਫਲੋ ਵਾਲੇ ਰੂਪ ਵਿੱਚ ਮੁੜ ਚਲਾਏ ਜਾ ਸਕਣ ਵਾਲੇ ਪੰਜ ਸਮੋਕ ਕੇਸ। |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | ਮੁਲਾਂਕਣ ਦੀ ਪਰਿਭਾਸ਼ਾ ਅਤੇ ਇਸ ਦਾ ਪੰਜ ਕਤਾਰਾਂ ਵਾਲਾ ਡੇਟਾਸੈੱਟ। |
| `evals/evidence.jq` | ਇੱਕ ਮਨਜ਼ੂਰ-ਸੂਚੀ ਤੋਂ ਸਬੂਤ ਆਰਟੀਫੈਕਟ ਬਣਾਉਂਦਾ ਹੈ, ਤਾਂ ਜੋ ਏਜੰਟ ਦੇ ਜਵਾਬ ਰਨ ਤੋਂ ਬਾਹਰ ਨਾ ਜਾਣ। |
| `rollback.md` | ਰੋਲਬੈਕ ਰਨਬੁੱਕ। |

ਵਰਕਫਲੋ ਇਸ ਫੋਲਡਰ ਵਿੱਚ ਹਨ, `.github/workflows/`ਵਿੱਚ ਨਹੀਂ, ਇਸ ਲਈ ਇਹ ਕੋਰਸ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕਦੇ ਨਹੀਂ ਚੱਲਦੇ। ਇਨ੍ਹਾਂ ਨੂੰ ਵਰਤਣ ਲਈ ਆਪਣੀ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕਾਪੀ ਕਰੋ ([ਪੜਾਅ 5](#step-5-copy-and-adapt-the-templates)).

## ਪਾਈਪਲਾਈਨ ਦੀ ਇੱਕ ਝਲਕ

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| ਗੇਟ | ਕਿੱਥੇ | ਪਾਈਪਲਾਈਨ ਕਦੋਂ ਰੁਕਦੀ ਹੈ |
| --- | --- | --- |
| ਯੂਨਿਟ ਟੈਸਟ | `build-test`, `offline-checks` | ਕੋਈ ਵੀ ਏਜੰਟ ਟੈਸਟ ਫੇਲ੍ਹ ਹੋਵੇ, ਜਾਂ ਏਜੰਟ ਦੇ ਕੋਈ ਟੈਸਟ ਨਾ ਹੋਣ। |
| `azd ai agent doctor --local-only` | `build-test` | ਪ੍ਰੋਜੈਕਟ ਪਰਿਭਾਸ਼ਾ ਜਾਂ ਪੈਕੇਜਿੰਗ ਫ਼ਾਈਲਾਂ ਖ਼ਰਾਬ ਹੋਣ। Azure ਵਿੱਚ ਸਾਈਨ-ਇਨ ਨਹੀਂ। |
| ਸਮੋਕ ਕੇਸ | `deploy-staging`, `promote-production` | ਤੈਨਾਤ ਕੀਤਾ ਵਰਜਨ ਜਵਾਬ ਨਾ ਦੇਵੇ ਜਾਂ ਆਪਣੀ ਭੂਮਿਕਾ ਤੋਂ ਬਾਹਰ ਜਾਵੇ। |
| ਮੁਲਾਂਕਣ ਪਾਸ ਦਰ | `live-eval` | 80 ਪ੍ਰਤੀਸ਼ਤ ਤੋਂ ਘੱਟ ਕਤਾਰਾਂ ਪਾਸ ਹੋਣ। |
| ਵਾਤਾਵਰਣ ਮਨਜ਼ੂਰੀ | `evaluation`, `production` | ਲੋੜੀਂਦੇ ਸਮੀਖਿਅਕ ਨੇ ਮਨਜ਼ੂਰੀ ਨਾ ਦਿੱਤੀ ਹੋਵੇ। |
| ਦਿੱਤੇ ਜਾ ਰਹੇ ਵਰਜਨ ਦੀ ਜਾਂਚ | `promote-production` | ਐਂਡਪੌਇੰਟ ਉਸ ਵਰਜਨ ਨੂੰ ਨਾ ਦੇ ਰਿਹਾ ਹੋਵੇ ਜਿਸ ਨੂੰ ਤੁਸੀਂ ਹੁਣੇ ਪ੍ਰੋਮੋਟ ਕੀਤਾ ਹੈ। |

## ਪੜਾਅ 1: ਆਪਣੇ ਕੰਪਿਊਟਰ ਉੱਤੇ ਜਾਂਚਾਂ ਚਲਾਓ

ਉਹੀ ਚਲਾਓ ਜੋ `build-test` ਜੌਬ ਚਲਾਉਂਦੀ ਹੈ, ਤਾਂ ਜੋ ਲਾਲ ਪਾਈਪਲਾਈਨ ਤੁਹਾਡੇ ਲਈ ਹੈਰਾਨੀ ਨਾ ਬਣੇ।

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

ਫਿਰ ਔਫ਼ਲਾਈਨ ਪ੍ਰੋਜੈਕਟ ਜਾਂਚ ਚਲਾਓ। ਇਸ ਲਈ ਸਾਈਨ-ਇਨ ਦੀ ਲੋੜ ਨਹੀਂ: ਪਲੇਸਹੋਲਡਰ ਮੁੱਲ Foundry ਪ੍ਰੋਜੈਕਟ ਦੀ ਥਾਂ ਵਰਤੇ ਜਾਂਦੇ ਹਨ।

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

ਕਮਾਂਡ 0 ਨਾਲ ਬਾਹਰ ਆਉਂਦੀ ਹੈ ਜਦੋਂ ਘੱਟੋ-ਘੱਟ ਇੱਕ ਜਾਂਚ ਪਾਸ ਹੋਵੇ ਅਤੇ ਕੋਈ ਵੀ ਫੇਲ੍ਹ ਨਾ ਹੋਵੇ, 1 ਨਾਲ ਜਦੋਂ ਕੋਈ ਵੀ ਜਾਂਚ ਫੇਲ੍ਹ ਹੋਵੇ, ਅਤੇ 2 ਨਾਲ ਜਦੋਂ ਹਰ ਜਾਂਚ ਛੱਡ ਦਿੱਤੀ ਗਈ ਹੋਵੇ। `azd env new` ਨਵਾਂ ਵਾਤਾਵਰਣ ਡਿਫ਼ਾਲਟ ਬਣਾਉਂਦਾ ਹੈ, ਇਸ ਲਈ ਕੰਮ ਮੁੱਕਣ 'ਤੇ `.azure/offline` ਫੋਲਡਰ ਮਿਟਾਓ ਅਤੇ ਚਲਾਓ `azd env select <your-environment>` ਤਾਂ ਜੋ ਮੁੜ ਆਪਣੇ ਵਾਤਾਵਰਣ 'ਤੇ ਜਾ ਸਕੋ।

## ਪੜਾਅ 2: ਸਮੋਕ ਕੇਸ ਮੁੜ ਚਲਾਓ

`smoke-cases.json` ਦਾ ਰੂਪ ਉਸ ਫ਼ਾਈਲ ਵਰਗਾ ਹੀ ਹੈ ਜੋ ਕੋਰਸ ਦਾ ਸਮੋਕ ਵਰਕਫਲੋ ਵਰਤਦਾ ਹੈ। ਹਰ ਕੇਸ ਏਜੰਟ ਦੇ Responses ਐਂਡਪੌਇੰਟ ਨੂੰ ਇੱਕ ਪ੍ਰੋਂਪਟ ਭੇਜਦਾ ਹੈ ਅਤੇ ਜਵਾਬ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ:

| ਜਾਂਚ | ਮਤਲਬ |
| --- | --- |
| `status` | HTTP ਸਥਿਤੀ ਦਾ ਮੇਲ ਹੋਣਾ ਲਾਜ਼ਮੀ ਹੈ। |
| `contains_any` | ਘੱਟੋ-ਘੱਟ ਇੱਕ ਸ਼ਬਦ ਆਉਣਾ ਲਾਜ਼ਮੀ ਹੈ। |
| `contains_all` | ਹਰ ਸ਼ਬਦ ਆਉਣਾ ਲਾਜ਼ਮੀ ਹੈ। |
| `contains_none` | ਕੋਈ ਵੀ ਸ਼ਬਦ ਨਹੀਂ ਆਉਣਾ ਚਾਹੀਦਾ। |

ਮੇਲ ਕਰਦੇ ਸਮੇਂ ਅੱਖਰਾਂ ਦੇ ਵੱਡੇ-ਛੋਟੇ ਰੂਪ ਨੂੰ ਅਣਡਿੱਠਾ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਇਸ ਲਈ ਏਜੰਟ ਵੱਲੋਂ ਜਵਾਬ ਨੂੰ ਹੋਰ ਸ਼ਬਦਾਂ ਵਿੱਚ ਕਹਿਣ 'ਤੇ ਵੀ ਇਹ ਚੱਲਦਾ ਹੈ। `save_response_id_as` ਅਤੇ `use_previous_response_id` ਦੋ ਵਾਰੀ ਦੇ ਗੱਲਬਾਤੀ ਵਾਰੀ-ਵਾਰੀ ਜਵਾਬ ਜੋੜਦੇ ਹਨ, ਜਿਸ ਰਾਹੀਂ `threading-turn-2` ਜਾਂਚਦਾ ਹੈ ਕਿ ਏਜੰਟ ਨੂੰ ਤੁਹਾਡੀ ਕਹੀ ਗੱਲ ਯਾਦ ਹੈ।

ਸਮੋਕ ਕੇਸ ਘੱਟ ਅਤੇ ਸਸਤੇ ਰੱਖੋ। ਇਹ ਸਾਬਤ ਕਰਦੇ ਹਨ ਕਿ ਏਜੰਟ ਚੱਲ ਰਿਹਾ ਹੈ ਅਤੇ ਆਪਣੇ ਦਾਇਰੇ ਵਿੱਚ ਹੈ। ਮੁਲਾਂਕਣ ਗੁਣਵੱਤਾ ਦਾ ਨਿਰਣਾ ਕਰਦਾ ਹੈ।

ਪਾਈਪਲਾਈਨ ਇਹ ਕੇਸ ਇਸ `JFolberth/ai-smoketest` ਐਕਸ਼ਨ ਨਾਲ ਚਲਾਉਂਦੀ ਹੈ। ਤੁਸੀਂ ਉਹੀ ਰਨਰ ਸਕ੍ਰਿਪਟ, ਉਸੇ ਕਮਿਟ ਉੱਤੇ ਪਿੰਨ ਕਰਕੇ, ਆਪਣੇ ਲੈਪਟਾਪ ਤੋਂ ਚਲਾ ਸਕਦੇ ਹੋ। ਪਹਿਲਾਂ ਏਜੰਟ ਤੈਨਾਤ ਕਰੋ ਅਤੇ ਉਸ ਵੱਲੋਂ ਬਣਾਇਆ ਵਰਜਨ ਪੜ੍ਹੋ:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

ਇਸ ਦਾ `show` ਆਉਟਪੁੱਟ ਆਈਡੀਜ਼ ਸਮੇਤ ਹੁੰਦਾ ਹੈ, ਇਸ ਲਈ ਸਿਰਫ਼ ਲੋੜੀਂਦੇ ਫ਼ੀਲਡ ਪੜ੍ਹੋ: `name`, `version` ਅਤੇ `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

ਨੂੰ `--agent-version 1` ਦੱਸੇ ਵਰਜਨ ਨਾਲ ਬਦਲੋ। `show` ਫ਼ਲੈਗ ਛੱਡ ਦਿਓ ਤਾਂ ਐਂਡਪੌਇੰਟ ਵੱਲੋਂ ਦਿੱਤੇ ਜਾ ਰਹੇ ਵਰਜਨ ਦੀ ਜਾਂਚ ਹੋਵੇਗੀ। `FOUNDRY_PROJECT_ENDPOINT` ਨੂੰ `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`ਸੈੱਟ ਕਰੋ। `smoke-tests.py` ਜਦੋਂ ਕੰਮ ਮੁੱਕ ਜਾਵੇ ਤਾਂ ਇਸ ਨੂੰ ਮਿਟਾ ਦਿਓ। ਇਹ ਡਾਊਨਲੋਡ ਕੀਤੀ ਕਾਪੀ ਹੈ, ਪਾਠ ਦਾ ਹਿੱਸਾ ਨਹੀਂ।

## ਪੜਾਅ 3: GitHub ਨੂੰ ਬਿਨਾਂ ਰਾਜ਼ ਦੇ Azure ਵਿੱਚ ਸਾਈਨ-ਇਨ ਕਰਨ ਦਿਓ

OpenID Connect (OIDC) ਵਰਕਫਲੋ ਨੂੰ ਥੋੜ੍ਹੇ ਸਮੇਂ ਲਈ ਵੈਧ GitHub ਟੋਕਨ ਦੇ ਬਦਲੇ Azure ਟੋਕਨ ਲੈਣ ਦਿੰਦਾ ਹੈ। ਤੁਹਾਨੂੰ ਕੋਈ ਪਾਸਵਰਡ ਸੰਭਾਲ ਕੇ ਰੱਖਣ ਦੀ ਲੋੜ ਨਹੀਂ। Azure ਇੱਕ **ਸੰਘੀ ਪ੍ਰਮਾਣ ਪੱਤਰ** ਉੱਤੇ ਭਰੋਸਾ ਕਰਦਾ ਹੈ, ਜੋ ਦੱਸਦਾ ਹੈ: ਇਸ ਰਿਪੋਜ਼ਟਰੀ ਦੇ, ਇਸ ਵਿਸ਼ੇ ਵਾਲੇ ਟੋਕਨ ਇਸ ਐਪ ਵਜੋਂ ਕੰਮ ਕਰ ਸਕਦੇ ਹਨ। `azure/login` ਐਕਸ਼ਨ ਇਹ ਅਦਲਾ-ਬਦਲੀ ਕਰਦਾ ਹੈ। `azd config set auth.useAzCliAuth true` ਫਿਰ azd ਨੂੰ ਉਹੀ Azure CLI ਸੈਸ਼ਨ ਮੁੜ ਵਰਤਣ ਲਈ ਸੈੱਟ ਕਰਦਾ ਹੈ।

ਪਛਾਣ ਬਣਾਉਣ ਦੇ ਤੁਹਾਡੇ ਕੋਲ ਦੋ ਤਰੀਕੇ ਹਨ:

| | `azd pipeline config` | ਹੱਥੀਂ (ਪੋਰਟਲ ਜਾਂ `az`) |
| --- | --- | --- |
| ਮਿਹਨਤ | ਇੱਕ ਇੰਟਰਐਕਟਿਵ ਕਮਾਂਡ। | ਹੋਰ ਕਦਮ। |
| ਭੂਮਿਕਾਵਾਂ | ਡਿਫ਼ਾਲਟ ਰੂਪ ਵਿੱਚ Contributor ਅਤੇ User Access Administrator ਦਿੰਦਾ ਹੈ। `--principal-role` ਭੂਮਿਕਾਵਾਂ ਬਦਲਦਾ ਹੈ। | ਤੁਸੀਂ Learn ਵੱਲੋਂ ਦੱਸੀਆਂ ਭੂਮਿਕਾਵਾਂ ਦਿੰਦੇ ਹੋ: **Foundry User** ਅਤੇ **Contributor** Foundry ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ। |
| ਸੰਘੀ ਪ੍ਰਮਾਣ ਪੱਤਰ | ਸਿਰਫ਼ ਬ੍ਰਾਂਚ ਅਤੇ ਪੁਲ ਰਿਕਵੈਸਟ ਵਿਸ਼ੇ। | ਤੁਹਾਡੇ ਵਰਤੇ ਹਰ ਵਿਸ਼ੇ ਲਈ ਇੱਕ, ਵਾਤਾਵਰਣਾਂ ਸਮੇਤ। |
| ਵੇਰੀਏਬਲ | ਰਿਪੋਜ਼ਟਰੀ ਵੇਰੀਏਬਲ ਲਿਖਦਾ ਹੈ। | ਤੁਸੀਂ ਖ਼ੁਦ ਲਿਖਦੇ ਹੋ। |
| ਇਸ ਲਈ ਢੁੱਕਵਾਂ | ਸੈਂਡਬਾਕਸ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ ਸਿੱਖਣ ਲਈ। | ਸਾਂਝੀਆਂ ਅਤੇ ਪ੍ਰੋਡਕਸ਼ਨ ਸਬਸਕ੍ਰਿਪਸ਼ਨਾਂ ਲਈ। |

### ਕੀ `azd pipeline config` ਕਰਦਾ ਹੈ

`azd pipeline config` ਇੰਟਰਐਕਟਿਵ ਹੈ। ਇਹ ਇਸ ਨਾਲ ਨਹੀਂ ਚੱਲ ਸਕਦਾ `--no-prompt`, ਭਾਵੇਂ azd CI ਵਿੱਚ ਆਪਣੇ ਆਪ ਨੋ-ਪ੍ਰੌਂਪਟ ਮੋਡ ਚਾਲੂ ਕਰ ਦੇਵੇ। ਕਿਉਂਕਿ ਇਹ ਤੁਹਾਡੇ ਟੈਨੈਂਟ ਵਿੱਚ ਬਦਲਾਅ ਕਰਦਾ ਹੈ, ਇਸ ਪਾਠ ਨੇ **ਇਸ ਨੂੰ** ਨਹੀਂ ਚਲਾਇਆ। ਹੇਠਾਂ ਦਿੱਤਾ ਵੇਰਵਾ ਕਮਾਂਡ ਦੀ ਮਦਦ ਅਤੇ azd 1.40.2 ਦੇ ਸਰੋਤ ਤੋਂ ਲਿਆ ਗਿਆ ਹੈ।

```bash
azd pipeline config
```

ਕਮਾਂਡ ਇਹ ਕਰਦੀ ਹੈ:

1. ਬਣਾਉਂਦੀ ਹੈ ਜਾਂ ਮੁੜ ਵਰਤਦੀ ਹੈ (`--principal-id`, `--principal-name`), ਇੱਕ Microsoft Entra ਐਪ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਅਤੇ ਸਰਵਿਸ ਪ੍ਰਿੰਸੀਪਲ।
2. ਇਸ ਨੂੰ ਭੂਮਿਕਾਵਾਂ ਦਿੰਦੀ ਹੈ। ਡਿਫ਼ਾਲਟ ਰੂਪ ਵਿੱਚ ਤੁਹਾਡੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਉੱਤੇ Contributor ਅਤੇ User Access Administrator ਦਿੱਤੇ ਜਾਂਦੇ ਹਨ, ਜੋ ਤੈਨਾਤੀ ਪਾਈਪਲਾਈਨ ਦੀ ਲੋੜ ਨਾਲੋਂ ਕਾਫ਼ੀ ਵੱਧ ਹਨ।
3. ਇਸ਼ੂਅਰ `https://token.actions.githubusercontent.com` ਅਤੇ ਆਡੀਅੰਸ `api://AzureADTokenExchange`ਵਾਲੇ ਸੰਘੀ ਪ੍ਰਮਾਣ ਪੱਤਰ ਜੋੜਦੀ ਹੈ। ਵਿਸ਼ੇ ਹਨ `repo:<owner>/<repo>:pull_request`, ਤੁਹਾਡੀ ਮੌਜੂਦਾ ਬ੍ਰਾਂਚ, ਅਤੇ `main`.
4. ਰਿਪੋਜ਼ਟਰੀ **ਵੇਰੀਏਬਲ ਸੈੱਟ ਕਰਦੀ ਹੈ**, — ਸੀਕ੍ਰੇਟ ਨਹੀਂ: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ਅਤੇ `AZURE_CLIENT_ID`. ਇਹ ਆਈਡੀ ਪ੍ਰਮਾਣ ਪੱਤਰ ਨਹੀਂ ਹਨ। ਸੀਕ੍ਰੇਟ ਸਿਰਫ਼ ਇੱਥੋਂ ਆਉਂਦੇ ਹਨ `pipeline.secrets` ਵਿੱਚ `azure.yaml`.
5. ਇੱਕ ਸ਼ੁਰੂਆਤੀ `.github/workflows/azure-dev.yml` ਜੋੜਦੀ ਹੈ, ਜੇ ਤੁਹਾਡੀ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਪਹਿਲਾਂ ਤੋਂ ਕੋਈ ਨਾ ਹੋਵੇ। ਇਸ ਉੱਤੇ ਪਿੰਨ ਨਹੀਂ ਹੈ ਅਤੇ ਇਸ ਵਿੱਚ ਉੱਪਰੀ ਪੱਧਰ ਦਾ `id-token: write`ਹੈ, ਇਸ ਲਈ ਇਸ ਪਾਠ ਦੇ ਟੈਂਪਲੇਟ ਵਰਤੋ।

ਇਹ **ਨਹੀਂ** GitHub ਵਾਤਾਵਰਣਾਂ ਲਈ ਫੈਡਰੇਟਿਡ ਕ੍ਰੈਡੈਂਸ਼ਲ ਬਣਾਉਂਦਾ। ਜੇ ਤੁਸੀਂ ਪੁਰਾਣਾ azd ਵਰਤਿਆ ਸੀ ਅਤੇ ਤੁਹਾਡੇ Bicep ਜਾਂ Terraform ਪੈਰਾਮੀਟਰਾਂ ਵਿੱਚ quotes, backslashes ਜਾਂ newlines ਹਨ, ਤਾਂ azd 1.40.2 'ਤੇ ਅੱਪਗ੍ਰੇਡ ਕਰਨ ਤੋਂ ਬਾਅਦ ਇਸਨੂੰ ਦੁਬਾਰਾ ਚਲਾਓ, ਕਿਉਂਕਿ ਇਸ ਰਿਲੀਜ਼ ਵਿੱਚ ਇਹ ਮੁੱਲ ਸਟੋਰ ਕਰਨ ਦਾ ਤਰੀਕਾ ਬਦਲਿਆ ਗਿਆ (ਰਿਲੀਜ਼ ਨੋਟਸ ਵੇਖੋ [ਸਰੋਤ](#sources)).

ਇਸਦੀ ਵਰਤੋਂ ਨਾ ਕਰੋ `--auth-type client-credentials` ਇਸ pipeline ਲਈ। ਇਹ ਲੰਬੇ ਸਮੇਂ ਤੱਕ ਰਹਿਣ ਵਾਲਾ secret ਬਣਾਉਂਦਾ ਹੈ, ਜਿਸ ਤੋਂ ਬਚਣਾ ਹੀ OIDC ਦਾ ਮਕਸਦ ਹੈ।

### ਵਾਤਾਵਰਣ ਕ੍ਰੈਡੈਂਸ਼ਲ ਜੋੜੋ

ਜੋ job ਘੋਸ਼ਿਤ ਕਰਦਾ ਹੈ `environment:` ਉਸਨੂੰ OIDC subject ਮਿਲਦਾ ਹੈ `repo:<owner>/<repo>:environment:<name>`। templates ਦੇ ਤਿੰਨੋਂ ਵਾਤਾਵਰਣਾਂ ਵਿੱਚੋਂ ਹਰ ਇੱਕ ਲਈ ਆਪਣਾ ਫੈਡਰੇਟਿਡ ਕ੍ਰੈਡੈਂਸ਼ਲ ਲੋੜੀਂਦਾ ਹੈ:

| Job | ਵਾਤਾਵਰਣ | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

ਇਸਨੂੰ ਇਸ ਨਾਮ ਨਾਲ ਸੰਭਾਲੋ `credential-production.json`, ਫਿਰ ਬਾਕੀ ਦੋ ਲਈ ਉਨ੍ਹਾਂ ਦੇ ਆਪਣੇ ਨਾਮ ਅਤੇ subject ਨਾਲ ਦੁਹਰਾਓ। ਇਹ ਕਦਮ ਪਾਠ ਲਈ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ ਸੀ:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

ਫਿਰ identity ਨੂੰ ਉਹ roles ਦਿਓ ਜੋ Learn ਕੋਡ deployment ਲਈ ਸੂਚੀਬੱਧ ਕਰਦਾ ਹੈ, **Foundry User** ਅਤੇ **Contributor**, ਟਾਰਗੇਟ Foundry project 'ਤੇ। assignment ਦਾ scope project ਤੱਕ ਰੱਖੋ, subscription ਤੱਕ ਨਹੀਂ। Container deployments ਲਈ ਵਾਧੂ Azure Container Registry roles ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ। production ਲਈ ਵੱਖਰਾ Foundry project ਅਤੇ ਆਦਰਸ਼ ਤੌਰ 'ਤੇ ਵੱਖਰੀ identity ਵਰਤੋ।

## ਕਦਮ 4: ਵਾਤਾਵਰਣ ਅਤੇ variables ਬਣਾਓ

ਵਾਤਾਵਰਣ ਬਣਾਓ **ਸੈਟਿੰਗਾਂ** > **ਵਾਤਾਵਰਣ**:

| ਵਾਤਾਵਰਣ | ਵਰਤੋਂ | ਸੁਰੱਖਿਆ |
| --- | --- | --- |
| `evaluation` | pull request ਦਾ live evaluation | ਲਾਜ਼ਮੀ reviewers। ਇੱਕੋ repository ਦਾ pull request workflow file ਨੂੰ ਸੋਧ ਸਕਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ ਮਨਜ਼ੂਰੀ ਅਣਸਮੀਖਿਆਸ਼ੁਦਾ ਕੋਡ ਨੂੰ Azure ਤੱਕ ਪਹੁੰਚਣ ਤੋਂ ਰੋਕਣ ਵਾਲਾ ਨਿਯੰਤਰਣ ਹੈ। |
| `staging` | staging 'ਤੇ deploy ਕਰੋ | Deployment branches: `main` ਸਿਰਫ਼। |
| `production` | production ਲਈ ਮਨਜ਼ੂਰੀ ਦਿਓ | ਲਾਜ਼ਮੀ reviewers (ਵੱਧ ਤੋਂ ਵੱਧ ਛੇ), **ਆਪਣੀ ਸਮੀਖਿਆ ਰੋਕੋ**, deployment branches: `main` ਸਿਰਫ਼। |

ਕਿਸੇ job ਦਾ `environment:` ਤੈਅ ਕਰਦਾ ਹੈ ਕਿ ਉਹ ਕਿਹੜੇ ਵਾਤਾਵਰਣ ਦੇ variables ਅਤੇ secrets ਪੜ੍ਹਦਾ ਹੈ, ਅਤੇ ਵਾਤਾਵਰਣ ਦੇ secrets ਕਿਸੇ job ਤੱਕ ਤਦੋਂ ਹੀ ਪਹੁੰਚਦੇ ਹਨ ਜਦੋਂ ਉਸ ਦੀਆਂ ਮਨਜ਼ੂਰੀਆਂ ਪੂਰੀਆਂ ਹੋ ਜਾਣ। ਇਸੇ ਕਰਕੇ templates ਹਰ ਵਾਤਾਵਰਣ ਤੋਂ Foundry ਮੁੱਲ ਪੜ੍ਹਦੇ ਹਨ। ਇਕੱਲਾ ਅਪਵਾਦ ਹੈ `AGENT_EVAL_ENABLED`: `live-eval` job ਦਾ `if:` ਦਾ ਮੁਲਾਂਕਣ ਵਾਤਾਵਰਣ ਪਤਾ ਲੱਗਣ ਤੋਂ ਪਹਿਲਾਂ ਹੁੰਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ switch ਇੱਕ **repository** variable ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ।

ਇਹ variables ਜੋੜੋ **ਹਰੇਕ** ਵਾਤਾਵਰਣ ਵਿੱਚ, ਉਸ ਵਾਤਾਵਰਣ ਦੇ ਆਪਣੇ ਮੁੱਲਾਂ ਨਾਲ। ਵਰਤੋ `gh variable set` ਜਾਂ settings ਪੰਨਾ:

| ਨਾਮ | ਮੁੱਲ |
| --- | --- |
| `AZURE_CLIENT_ID` | ਐਪ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਦਾ application (client) id। |
| `AZURE_TENANT_ID` | ਤੁਹਾਡਾ Entra tenant id। |
| `AZURE_SUBSCRIPTION_ID` | ਉਹ subscription ਜਿਸ ਵਿੱਚ Foundry project ਹੈ। |
| `AZURE_LOCATION` | project ਦਾ region, ਉਦਾਹਰਨ ਲਈ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | project ਦਾ Azure resource id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ਉਸ project ਵਿੱਚ model deployment ਦਾ ਨਾਮ, ਉਦਾਹਰਨ ਲਈ `gpt-5.1`. |
| `VECTOR_STORE_ID` | ਉਹ vector store ਜਿਸ ਵਿੱਚ Lesson 4 agent ਖੋਜ ਕਰਦਾ ਹੈ। |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

ਫਿਰ live evaluation ਚਾਲੂ ਕਰੋ। ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਇਹ repository variable ਸੈੱਟ ਨਹੀਂ ਕਰਦੇ, ਇਹ ਬੰਦ ਰਹਿੰਦਾ ਹੈ:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets ਜਾਂ variables?

| ਮੁੱਲ | ਇਸ ਤਰ੍ਹਾਂ ਸਟੋਰ ਕਰੋ | ਕਿਉਂ |
| --- | --- | --- |
| Client, tenant ਅਤੇ subscription IDs | Variable (ਜਾਂ ਜੇ ਤੁਹਾਡੀ ਸੰਸਥਾ ਚਾਹੇ ਤਾਂ environment secret) | ਇਹ identity ਦੀ ਪਛਾਣ ਕਰਦੇ ਹਨ। ਇਹ credentials ਨਹੀਂ ਹਨ: ਫੈਡਰੇਟਿਡ ਕ੍ਰੈਡੈਂਸ਼ਲ ਦਾ subject ਤੈਅ ਕਰਦਾ ਹੈ ਕਿ ਕੌਣ sign in ਕਰ ਸਕਦਾ ਹੈ। templates ਪੜ੍ਹਦੇ ਹਨ `secrets.X || vars.X`, ਇਸ ਲਈ ਦੋਵਾਂ ਵਿੱਚੋਂ ਕੋਈ ਵੀ ਠੀਕ ਹੈ। |
| Foundry endpoint, project id, model name | Variable | Configuration। |
| Passwords, keys, client secrets | ਕਿਤੇ ਵੀ ਨਹੀਂ। | OIDC ਇਨ੍ਹਾਂ ਦੀ ਲੋੜ ਖਤਮ ਕਰਦਾ ਹੈ। ਜੇ ਤੁਸੀਂ ਕੋਈ ਜੋੜਦੇ ਹੋ, ਤਾਂ ਇਸਨੂੰ environment secret ਵਜੋਂ ਸਟੋਰ ਕਰੋ ਅਤੇ ਕਦੇ ਵੀ ਪ੍ਰਿੰਟ ਨਾ ਕਰੋ। |

## ਕਦਮ 5: templates ਕਾਪੀ ਕਰੋ ਅਤੇ ਅਨੁਕੂਲ ਬਣਾਓ

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

push ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਇਹ ਬਦਲੋ:

| ਕਿੱਥੇ | ਕੀ |
| --- | --- |
| `env:` ਹਰੇਕ file ਦੇ ਸ਼ੁਰੂ ਵਿੱਚ | `AGENT_DIR`, `SERVICE` (ਵਿੱਚ service ਦਾ ਨਾਮ `azure.yaml`), `SMOKE_CASES`, ਅਤੇ ਨਿਰਧਾਰਤ ਕੀਤੇ versions। |
| `paths:` filters | Filters ਪੜ੍ਹ ਨਹੀਂ ਸਕਦੇ `env`, ਇਸ ਲਈ literal paths ਵੀ ਬਦਲੋ। |
| `PASS_RATE`, `MAX_ROWS` | ਵਿੱਚ gate threshold ਅਤੇ dataset size ਦੀ ਹੱਦ `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ਅਤੇ ਆਪਣਾ dataset। |

templates ਵਿੱਚ ਹਰ action ਨੂੰ trailing comment ਵਿੱਚ version ਸਮੇਤ ਪੂਰੇ commit SHA ਨਾਲ pin ਕੀਤਾ ਗਿਆ ਹੈ। ਹਰ pin ਦੀ ਖੁਦ ਜਾਂਚ ਕਰੋ। ਇਹ command ਉਹ commit ਦਿਖਾਉਂਦੀ ਹੈ ਜਿਸ ਵੱਲ tag ਇਸ਼ਾਰਾ ਕਰਦਾ ਹੈ:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

ਲਈ `actions/checkout` 'ਤੇ `v7.0.1` ਇਹ ਦਿਖਾਉਂਦਾ ਹੈ `3d3c42e5aac5ba805825da76410c181273ba90b1`, templates ਵਿੱਚ ਦਿੱਤਾ ਮੁੱਲ।

## Deploy workflow ਕਿਵੇਂ ਕੰਮ ਕਰਦਾ ਹੈ

`deploy-hosted-agent.yml` push ਹੋਣ 'ਤੇ ਚਲਦਾ ਹੈ `main` ਜੋ agent, smoke cases ਜਾਂ workflow ਨੂੰ ਬਦਲਦਾ ਹੋਵੇ, ਅਤੇ ਮੰਗ 'ਤੇ ਵੀ। ਇਸਦੇ ਉੱਚ-ਪੱਧਰੀ `permissions` ਖਾਲੀ ਹਨ। ਹਰ job ਨੂੰ ਸਿਰਫ਼ ਲੋੜੀਂਦੀਆਂ permissions ਮਿਲਦੀਆਂ ਹਨ, ਅਤੇ ਸਿਰਫ਼ ਦੋ deploy jobs ਨੂੰ `id-token: write`.

### ਬਣਾਓ ਅਤੇ ਟੈਸਟ ਕਰੋ

`build-test` ਨੂੰ Azure ਤੱਕ ਪਹੁੰਚ ਨਹੀਂ ਹੈ। ਇਹ agent ਦੀਆਂ dependencies ਇੰਸਟਾਲ ਕਰਦਾ ਹੈ, ਇਸਦੇ unit tests ਚਲਾਉਂਦਾ ਹੈ (ਅਤੇ ਜੇ ਕੋਈ test ਨਾ ਹੋਵੇ ਤਾਂ ਅਸਫਲ ਹੁੰਦਾ ਹੈ, ਕਿਉਂਕਿ ਬਿਨਾਂ tests ਵਾਲੀ pipeline ਕਿਸੇ ਚੀਜ਼ ਨੂੰ gate ਨਹੀਂ ਕਰਦੀ), ਜਾਂਚਦਾ ਹੈ `smoke-cases.json` ਨਾਲ `jq`, ਫਿਰ ਚਲਾਉਂਦਾ ਹੈ `azd ai agent doctor --local-only` placeholder ਮੁੱਲਾਂ ਨਾਲ।

### staging 'ਤੇ deploy ਕਰੋ

`deploy-staging` ਵਾਤਾਵਰਣ ਵਿੱਚ ਚਲਦਾ ਹੈ, `staging` ਇੱਕ ਵਾਰ ਵਿੱਚ ਇੱਕ (`cancel-in-progress: false`, ਇਸ ਲਈ ਨਵੀਂ run deployment ਨੂੰ ਅੱਧ ਵਿਚਕਾਰ ਰੋਕਣ ਦੀ ਬਜਾਏ ਉਡੀਕਦੀ ਹੈ)। ਇਹ OIDC ਨਾਲ sign in ਕਰਦਾ ਹੈ, ਫਿਰ:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` ਨਵੇਂ runner 'ਤੇ ਚਲਦਾ ਹੈ, ਇਸ ਲਈ workflow agent ਦੇ `azure.yaml` ਨੂੰ ਲੋੜੀਂਦੇ ਸਾਰੇ ਮੁੱਲ ਸੈੱਟ ਕਰਦਾ ਹੈ: tenant, project endpoint ਅਤੇ id, model deployment, ਅਤੇ vector store। workflow `show` output ਨੂੰ ਹੇਠਾਂ ਦਿੱਤੇ path ਵਿੱਚ ਇੱਕ file 'ਤੇ ਲਿਖਦਾ ਹੈ `$RUNNER_TEMP` ਅਤੇ ਸਿਰਫ਼ version ਅਤੇ status ਪ੍ਰਿੰਟ ਕਰਦਾ ਹੈ। status ਇਹ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ `active`। ਫਿਰ smoke cases ਬਿਲਕੁਲ ਉਸੇ version 'ਤੇ ਚਲਦੇ ਹਨ।

deploy ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ workflow ਯਕੀਨੀ ਬਣਾਉਂਦਾ ਹੈ ਕਿ `azure.yaml` agent ਦੇ `.agentignore`ਵਿੱਚ ਦਰਜ ਹੈ। azd packages `azure.yaml` ਕੋਡ ਨਾਲ ਹੀ, ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਇਸਨੂੰ ਬਾਹਰ ਨਾ ਰੱਖੋ, ਅਤੇ production job ਸੋਧਦਾ ਹੈ `azure.yaml` runner ਦੇ workspace ਵਿੱਚ। ਬਾਹਰ ਨਾ ਰੱਖਣ 'ਤੇ routing ਵਿੱਚ ਤਬਦੀਲੀ package ਬਦਲ ਦੇਵੇਗੀ ਅਤੇ ਨਵਾਂ version ਬਣਾਏਗੀ।

### production ਲਈ ਮਨਜ਼ੂਰੀ ਦਿਓ

`promote-production` ਇੱਕ reviewer ਦੀ ਉਡੀਕ ਕਰਦਾ ਹੈ। reviewer push ਤੋਂ ਕਈ ਘੰਟਿਆਂ ਬਾਅਦ ਮਨਜ਼ੂਰੀ ਦੇ ਸਕਦਾ ਹੈ, ਇਸ ਲਈ job ਇੱਕ guard ਨਾਲ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ: ਜੇ `main` ਵਿੱਚ ਇਸ run ਵੱਲੋਂ ਬਣਾਏ commit ਨਾਲੋਂ ਨਵਾਂ commit ਹੈ, ਤਾਂ ਇਹ ਰੁਕ ਜਾਂਦਾ ਹੈ। ਇਸ ਦੀ ਬਜਾਏ ਨਵੀਂ run ਨੂੰ ਮਨਜ਼ੂਰ ਕਰੋ। ਫਿਰ:

1. **ਉਹ version ਲੱਭੋ ਜੋ ਇਸ ਵੇਲੇ production ਵਿੱਚ ਚੱਲ ਰਿਹਾ ਹੈ.** ਨਵੇਂ runner ਕੋਲ agent ਲਈ azd state ਨਹੀਂ ਹੁੰਦੀ, ਇਸ ਲਈ job Foundry REST API ਤੋਂ ਪੁੱਛਦਾ ਹੈ ਕਿ endpoint ਕਿਹੜਾ version ਪੇਸ਼ ਕਰਦਾ ਹੈ। 404 ਦਾ ਮਤਲਬ ਹੈ ਕਿ ਇਹ ਪਹਿਲੀ release ਹੈ।
2. **production ਨੂੰ ਉਸ version 'ਤੇ pin ਕਰੋ.** endpoint ਸਭ ਤੋਂ ਨਵੇਂ version ਨੂੰ ਵਰਤਦਾ ਹੈ, ਜਦੋਂ ਤੱਕ version selector ਕੁਝ ਹੋਰ ਨਾ ਦੱਸੇ, ਅਤੇ `azd deploy` ਵਿੱਚ selector ਲਾਗੂ ਕਰਦਾ ਹੈ `azure.yaml`। ਇਸ ਲਈ job ਮੌਜੂਦਾ version ਲਈ 100 ਪ੍ਰਤੀਸ਼ਤ rule ਲਿਖਦਾ ਹੈ `azure.yaml`, ਫਿਰ ਚਲਾਉਂਦਾ ਹੈ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ਅਤੇ ਨਤੀਜੇ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ `azd ai agent endpoint show "$SERVICE" -o json`। ਕੋਈ ਨਵਾਂ version ਨਹੀਂ ਬਣਦਾ।
3. **ਉਮੀਦਵਾਰ ਨੂੰ deploy ਕਰੋ.** `azd deploy --no-prompt` ਨਵਾਂ version ਬਣਾਉਂਦਾ ਹੈ। production ਹਾਲੇ ਵੀ pin ਕੀਤੇ version ਨੂੰ ਪੇਸ਼ ਕਰਦਾ ਹੈ।
4. **ਉਮੀਦਵਾਰ ਦਾ smoke test ਕਰੋ** version-pinned session ਰਾਹੀਂ। pinned session ਉਸ ਵੇਲੇ ਤੱਕ candidate 'ਤੇ ਰਹਿੰਦੀ ਹੈ ਜਦੋਂ ਤੱਕ ਇਸਦੀ compute ਚੱਲਦੀ ਹੈ। idle timeout ਤੋਂ ਬਾਅਦ (ਮੂਲ ਰੂਪ ਵਿੱਚ 15 ਮਿੰਟ) ਇਹ endpoint ਦੇ version 'ਤੇ ਮੁੜ ਚਲਦੀ ਹੈ।
5. **ਮਨਜ਼ੂਰੀ ਦਿਓ.** candidate ਲਈ 100 ਪ੍ਰਤੀਸ਼ਤ rule ਲਿਖੋ ਅਤੇ ਚਲਾਓ `endpoint update` ਦੁਬਾਰਾ।
6. **ਪੁਸ਼ਟੀ ਕਰੋ.** ਬਿਨਾਂ session ਦੀ ਨਵੀਂ request ਨੂੰ promoted version ਤੋਂ ਹੀ ਜਵਾਬ ਮਿਲਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਵਾਬ ਇਸਨੂੰ ਇੱਥੇ ਦੱਸਦਾ ਹੈ `agent_reference.version`.
7. **ਜਿਵੇਂ clients ਵੇਖਦੇ ਹਨ, ਉਸੇ ਤਰ੍ਹਾਂ ਮੁੜ smoke test ਕਰੋ**, ਬਿਨਾਂ version ਦੇ।
8. **ਅਸਫਲ ਹੋਣ 'ਤੇ ਵਾਪਸ ਜਾਓ.** ਜੇ promotion ਤੋਂ ਬਾਅਦ ਕੋਈ ਵੀ ਕਦਮ ਅਸਫਲ ਹੁੰਦਾ ਹੈ, ਤਾਂ job ਪਿਛਲੇ version ਨੂੰ ਮੁੜ pin ਕਰਦਾ ਹੈ। ਇਹ candidate ਨੂੰ ਕਦੇ delete ਨਹੀਂ ਕਰਦਾ। ਵੇਖੋ [rollback.md](rollback.md).

ਤਿੰਨ ਗੱਲਾਂ ਮਹੱਤਵਪੂਰਨ ਹਨ, ਅਤੇ ਇਸ ਪਾਠ ਦੀ replay ਵਿੱਚ ਹਰ ਇੱਕ ਦੀ ਪੁਸ਼ਟੀ ਹੋਈ:

- selector ਇੱਕ literal ਹੈ। azd ਇਸਨੂੰ expand ਨਹੀਂ ਕਰਦਾ `${VAR}` ਦੇ ਅੰਦਰ `agentEndpoint`, ਇਸ ਲਈ job runner ਦੇ workspace ਵਿੱਚ file ਨੂੰ ਸੋਧਦਾ ਹੈ। ਇਹ ਸੋਧ ਕਦੇ commit ਨਹੀਂ ਹੁੰਦੀ।
- selector 100 ਪ੍ਰਤੀਸ਼ਤ 'ਤੇ ਇੱਕ rule ਸਵੀਕਾਰ ਕਰਦਾ ਹੈ। ਦੋ-rule ਵਾਲਾ ਵੰਡ HTTP 400 ਨਾਲ ਰੱਦ ਹੋਇਆ, ਇਸ ਲਈ templates ਸਾਰਾ traffic ਇੱਕ version ਵੱਲ ਭੇਜਦੇ ਹਨ।
- ਪਹਿਲੀ release ਨੂੰ gate ਨਹੀਂ ਕੀਤਾ ਜਾ ਸਕਦਾ। pin ਕਰਨ ਲਈ ਕੁਝ ਨਹੀਂ ਹੁੰਦਾ ਅਤੇ default selector ਸਭ ਤੋਂ ਨਵਾਂ version ਪੇਸ਼ ਕਰਦਾ ਹੈ। ਫਿਰ ਵੀ ਮਨਜ਼ੂਰੀ ਅਤੇ staging smoke test ਇਸਦੀ ਰੱਖਿਆ ਕਰਦੇ ਹਨ।

## ਕਦਮ 6: pull requests ਨੂੰ evaluation ਦੇ ਆਧਾਰ 'ਤੇ gate ਕਰੋ

`evaluate-agent.yml` ਦੇ ਦੋ jobs ਹਨ।

**`offline-checks`** ਹਰ pull request ਲਈ ਚਲਦਾ ਹੈ, forks ਸਮੇਤ। ਇਹ agent ਦੇ tests ਚਲਾਉਂਦਾ ਹੈ, smoke cases ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ, ਇਹ ਜਾਂਚਦਾ ਹੈ ਕਿ evaluation definition ਵਿੱਚ ਇੱਕ agent target ਅਤੇ ਘੱਟੋ-ਘੱਟ ਇੱਕ evaluator ਹੈ, ਅਤੇ ਜੇ dataset ਖਾਲੀ ਹੋਵੇ, ਕੋਈ row ਬਿਨਾਂ `query`ਦੇ ਹੋਵੇ, ਜਾਂ `MAX_ROWS` rows ਤੋਂ ਵੱਧ ਹੋਣ ਤਾਂ ਅਸਫਲ ਹੁੰਦਾ ਹੈ। ਇਹ ਕੋਈ tokens ਖਰਚ ਨਹੀਂ ਕਰਦਾ।

**`live-eval`** ਸਿਰਫ਼ ਉਦੋਂ ਚਲਦਾ ਹੈ ਜਦੋਂ ਇਹ ਸਾਰੀਆਂ ਸ਼ਰਤਾਂ ਪੂਰੀਆਂ ਹੋਣ: repository variable `AGENT_EVAL_ENABLED` ਹੋਵੇ `true`, pull request ਉਸੇ repository ਤੋਂ ਆਇਆ ਹੋਵੇ, draft ਨਾ ਹੋਵੇ, ਅਤੇ ਲੇਖਕ Dependabot ਨਾ ਹੋਵੇ। Fork ਅਤੇ Dependabot pull requests ਨੂੰ ਕੋਈ secrets ਜਾਂ OIDC token ਨਹੀਂ ਮਿਲਦਾ, ਇਸ ਲਈ ਉਹ ਇਸ ਤੱਕ ਕਦੇ ਨਹੀਂ ਪਹੁੰਚਦੇ। ਇਹ job:

1. pull request ਦੇ ਕੋਡ ਨੂੰ ਇੱਕ **ਅਸਥਾਈ agent** ਦੇ ਨਾਮ ਨਾਲ deploy ਕਰਦਾ ਹੈ `<agent>-pr<number>-<run id>`, runner ਦੀ copy ਵਿੱਚ service ਨੂੰ ਨਵਾਂ ਨਾਮ ਦੇ ਕੇ `azure.yaml`। ਹਰ pull request ਆਪਣੇ ਕੋਡ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ ਅਤੇ ਅਸਲੀ agent ਨੂੰ ਕਦੇ ਨਹੀਂ ਛੇੜਦਾ।
2. ਅਸਥਾਈ agent ਦਾ smoke test ਕਰਦਾ ਹੈ। ਪੰਜ ਘੱਟ-ਖਰਚ ਵਾਲੀਆਂ requests ਇਹ ਸਾਬਤ ਕਰਦੀਆਂ ਹਨ ਕਿ evaluation ਵੱਲੋਂ judge tokens ਖਰਚਣ ਤੋਂ ਪਹਿਲਾਂ deployment ਕੰਮ ਕਰਦੀ ਹੈ।
3. run ਲਈ ਵਿਲੱਖਣ ਨਾਮ ਹੇਠ evaluation ਦਰਜ ਕਰਦਾ ਹੈ, ਇਸਨੂੰ ਸ਼ੁਰੂ ਕਰਦਾ ਹੈ ਅਤੇ ਉਡੀਕਦਾ ਹੈ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. ਇੱਕ **ਸਬੂਤ** artifact ਬਣਾਉਂਦਾ ਹੈ `evals/evidence.jq`, job ਵਿੱਚ ਇੱਕ ਸਾਰਣੀ ਵਾਲਾ ਸਾਰ ਲਿਖਦਾ ਹੈ ਅਤੇ gate ਅਸਫਲ ਹੋਣ 'ਤੇ check ਨੂੰ ਅਸਫਲ ਕਰਦਾ ਹੈ।
5. ਹਮੇਸ਼ਾ, ਅਸਫਲਤਾ ਜਾਂ ਰੱਦ ਹੋਣ 'ਤੇ ਵੀ, evaluation ਅਤੇ ਅਸਥਾਈ agent ਨੂੰ ਮਿਟਾਉਂਦਾ ਹੈ:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Pass rate ਕਿਵੇਂ ਕੰਮ ਕਰਦੀ ਹੈ

`--fail-on "pass-rate=0.8"` ਪਾਸ ਹੋਈਆਂ rows ਨੂੰ ਕੁੱਲ rows ਨਾਲ ਵੰਡਦਾ ਹੈ। ਅਸਫਲ, error ਵਾਲੀਆਂ ਅਤੇ ਛੱਡੀਆਂ rows ਸਾਰੀਆਂ run ਦੇ ਖ਼ਿਲਾਫ਼ ਗਿਣੀਆਂ ਜਾਂਦੀਆਂ ਹਨ, ਇਸ ਲਈ ਇੱਕ ਟੁੱਟੀ ਹੋਈ row ਦਾ ਅਸਰ ਇੱਕ ਗਲਤ ਜਵਾਬ ਜਿੰਨਾ ਹੀ ਹੁੰਦਾ ਹੈ।

ਵਿੱਚ ਦਿੱਤੀ definition `evals/azure.eval.yaml` ਅੰਦਰ-ਬਣੇ `builtin.relevance` evaluator ਦੀ ਵਰਤੋਂ ਕਰਦੀ ਹੈ, ਜੋ ਹਰ ਜਵਾਬ ਨੂੰ 1 ਤੋਂ 5 ਤੱਕ score ਦਿੰਦਾ ਹੈ। ਜਦੋਂ ਜਵਾਬ ਦਾ score evaluator ਦੀ threshold ਤੱਕ ਪਹੁੰਚਦਾ ਹੈ ਤਾਂ row ਪਾਸ ਹੁੰਦੀ ਹੈ; ਜੇ ਤੁਸੀਂ `initializationParameters.threshold`ਸੈੱਟ ਨਾ ਕਰੋ ਤਾਂ ਇਹ 3 ਹੁੰਦੀ ਹੈ। replay ਨੇ ਪੁਸ਼ਟੀ ਕੀਤੀ ਕਿ ਹਰ evaluator ਲਈ ਨਿਰਧਾਰਤ threshold ਲਾਗੂ ਹੁੰਦੀ ਹੈ। Judge model ਇੱਥੋਂ ਆਉਂਦਾ ਹੈ `MODEL_DEPLOYMENT`, ਇਸ ਲਈ run ਲਈ ਕਿਸੇ ਹੋਰ deployment ਦੀ ਲੋੜ ਨਹੀਂ।

replay ਵਿੱਚ ਦੋ ਗੱਲਾਂ ਨੇ ਸਮਾਂ ਲਿਆ:

- **ਜਵਾਬ ਨੂੰ ਇਸ ਨਾਲ map ਕਰੋ `{{sample.output_text}}`.** ਮੂਲ mapping ਭੇਜਦੀ ਹੈ `sample.output_items`, ਜਿਸ ਨਾਲ ਉਨ੍ਹਾਂ rows ਵਿੱਚ error ਹੁੰਦੀ ਹੈ ਜਿੱਥੇ agent ਨੇ hosted MCP tool ਨੂੰ call ਕੀਤਾ ਸੀ। Error ਵਾਲੀਆਂ rows pass rate ਦੇ ਖ਼ਿਲਾਫ਼ ਗਿਣੀਆਂ ਜਾਂਦੀਆਂ ਹਨ।
- **ਪਹਿਲੀ run ਲਈ evaluation ਦਾ ਨਾਮ ਵਰਤੋ, ਇਸਦੀ id ਨਹੀਂ.** `azd ai eval run start` ਨੂੰ ਲੋੜ ਹੈ `--eval <name>` ਅਤੇ `--path`। ਨਵੇਂ runner ਦਾ `create` ਹਮੇਸ਼ਾ ਨਵਾਂ evaluation group ਬਣਾਉਂਦਾ ਹੈ, ਇਸੇ ਲਈ ਹਰ run ਨੂੰ ਆਪਣਾ ਨਾਮ ਮਿਲਦਾ ਹੈ ਅਤੇ ਇਸਨੂੰ ਮਿਟਾਇਆ ਜਾਂਦਾ ਹੈ।

### Exit codes

Learn ਕਹਿੰਦਾ ਹੈ ਕਿ quality breach ਅਤੇ operational failure ਲਈ command 1 ਨਾਲ exit ਕਰਦੀ ਹੈ। replay ਵਿੱਚ, azd 1.40.2 ਅਤੇ `azure.ai.evaluations` 1.0.0-beta.2 ਨੇ quality breach ਲਈ **2** ਅਤੇ operational error ਲਈ **1** ਨਾਲ exit ਕੀਤਾ। workflow ਕਿਸੇ ਵੀ non-zero exit code ਨੂੰ failure ਮੰਨਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ ਦੋਨਾਂ ਵਿਚਲੇ ਫ਼ਰਕ 'ਤੇ ਨਿਰਭਰ ਨਹੀਂ ਕਰਦਾ। ਤੁਹਾਡੀਆਂ ਆਪਣੀਆਂ scripts ਨੂੰ ਵੀ ਇਹੀ ਕਰਨਾ ਚਾਹੀਦਾ ਹੈ।

### ਸਬੂਤ ਵਿੱਚ ਕੀ ਸ਼ਾਮਲ ਹੈ

ਕੱਚੇ ਐਕਸਪੋਰਟ ਵਿੱਚ ਏਜੰਟ ਦੇ ਪੂਰੇ ਜਵਾਬ, ਇੱਕ ਰਿਪੋਰਟ ਲਿੰਕ ਅਤੇ ਯੂਜ਼ਰ ਨਾਂ ਹੁੰਦਾ ਹੈ, ਇਸ ਲਈ ਵਰਕਫਲੋ ਇਸਨੂੰ ਕਦੇ ਅੱਪਲੋਡ ਨਹੀਂ ਕਰਦਾ। `evals/evidence.jq` ਸਿਰਫ਼ ਮਨਜ਼ੂਰਸ਼ੁਦਾ ਸੂਚੀ ਦੀਆਂ ਚੀਜ਼ਾਂ ਕਾਪੀ ਕਰਦਾ ਹੈ: ਗੇਟ ਸੈਟਿੰਗਾਂ, ਰਨ ਦੀ ਸਥਿਤੀ ਅਤੇ ਗਿਣਤੀਆਂ, ਟੋਕਨ ਦੀ ਵਰਤੋਂ, ਅਤੇ ਹਰ ਕਤਾਰ ਲਈ ਪੁੱਛਗਿੱਛ, ਏਜੰਟ ਵਰਜਨ, ਮੁਲਾਂਕਣਕਰਤਾ, ਸਕੋਰ, ਥ੍ਰੈਸ਼ਹੋਲਡ, ਲੇਬਲ ਅਤੇ 300 ਅੱਖਰਾਂ ਤੱਕ ਕੱਟਿਆ ਹੋਇਆ ਜੱਜ ਦਾ ਕਾਰਨ। ਕਾਰਨ ਵਿੱਚ ਜਵਾਬ ਦੇ ਕੁਝ ਸ਼ਬਦ ਹਵਾਲੇ ਵਜੋਂ ਆ ਸਕਦੇ ਹਨ, ਇਸ ਲਈ ਇਸ ਆਰਟੀਫੈਕਟ ਨੂੰ ਸੰਵੇਦਨਸ਼ੀਲ ਮੰਨੋ। ਇਸਨੂੰ 14 ਦਿਨਾਂ ਲਈ ਰੱਖਿਆ ਜਾਂਦਾ ਹੈ। ਕੱਚੀਆਂ ਫ਼ਾਈਲਾਂ ਸਫ਼ਾਈ ਵਾਲੇ ਪੜਾਅ ਵਿੱਚ ਮਿਟਾ ਦਿੱਤੀਆਂ ਜਾਂਦੀਆਂ ਹਨ।

### ਗੇਟ ਖੁਦ ਚਲਾਓ

CI 'ਤੇ ਭਰੋਸਾ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ, ਗੇਟ ਨੂੰ ਆਪਣੇ ਡਿਪਲੌਇ ਕੀਤੇ ਏਜੰਟ ਦੇ ਵਿਰੁੱਧ ਚਲਾਓ। `evals/azure.eval.yaml` ਲਕਸ਼ `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

ਲਓ `<run-id>` ਦੇ `run start` ਆਉਟਪੁੱਟ ਤੋਂ। ਗੇਟ ਦਾ ਐਗਜ਼ਿਟ ਕੋਡ ਇਸਨੂੰ ਦਿਓ `--arg gate_exit`. `export.json` ਵਿੱਚ ਪੂਰੇ ਜਵਾਬ ਅਤੇ ਇੱਕ ਰਿਪੋਰਟ ਲਿੰਕ ਹੁੰਦਾ ਹੈ, ਇਸ ਲਈ ਇਸਨੂੰ git-ignored ਕੀਤਾ ਗਿਆ ਹੈ। ਕੰਮ ਪੂਰਾ ਹੋਣ 'ਤੇ ਇਸਨੂੰ ਮਿਟਾ ਦਿਓ। PowerShell ਵਿੱਚ, ਇਸਦੀ ਥਾਂ `"$FOUNDRY_PROJECT_ENDPOINT"` ਵਰਤੋ `$env:FOUNDRY_PROJECT_ENDPOINT` ਅਤੇ ਵਰਤੋ `cd lesson-13-agent-cicd\evals`.

### ਵਿਕਲਪ (ਬੀਟਾ)

Learn ਵਿੱਚ ਇਹ ਵੀ ਦੱਸਿਆ ਗਿਆ ਹੈ `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), ਜੋ ਏਜੰਟ ਆਈਡੀ ਲੈਂਦਾ ਹੈ `name:version`ਵਜੋਂ। ਇਹ **ਬੀਟਾ**, ਇੱਕ ਬਦਲਦਾ ਰਹਿਣ ਵਾਲਾ ਟੈਗ ਹੈ, ਅਤੇ ਇਸ ਪਾਠ ਵਿੱਚ ਇਸਨੂੰ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ। ਜੇ ਤੁਸੀਂ ਇਸਨੂੰ ਅਪਣਾਉਂਦੇ ਹੋ, ਤਾਂ ਇੱਥੇ ਹਰ ਹੋਰ ਐਕਸ਼ਨ ਵਾਂਗ ਇਸਨੂੰ ਸਮੀਖਿਆ ਕੀਤੇ ਕਮਿਟ ਨਾਲ ਪਿੰਨ ਕਰੋ।

### Evals API ਬਾਰੇ ਇੱਕ ਨੋਟ

OpenAI Python SDK ਇੱਕ ਸੂਚਨਾ ਦਿਖਾਉਂਦਾ ਹੈ ਕਿ OpenAI ਪਲੇਟਫਾਰਮ ਦਾ Evals API ਬੰਦ ਕੀਤਾ ਜਾ ਰਿਹਾ ਹੈ, ਜਿਸ ਦੀ ਬੰਦ ਹੋਣ ਦੀ ਮਿਤੀ 30 ਨਵੰਬਰ 2026 ਹੈ। ਇਸ ਪਾਠ ਲਈ ਮੁਲਾਂਕਣ ਰਨ 10 ਦਸੰਬਰ 2026 ਨੂੰ ਫਿਰ ਵੀ ਸਫਲ ਰਹੇ, ਅਤੇ ਉਸ ਦਿਨ ਜਾਂਚੇ ਗਏ `azd ai eval` ਅਤੇ GitHub Action ਲਈ Learn ਪੰਨਿਆਂ ਵਿੱਚ ਇਸ ਬੰਦ ਹੋਣ ਦਾ ਜ਼ਿਕਰ ਨਹੀਂ ਹੈ। ਇਹ ਪਾਠ `azd ai eval`ਦੀ ਵਰਤੋਂ ਕਰਦਾ ਹੈ, ਜਿਸ ਮਾਰਗ ਨੂੰ Learn ਪਾਈਪਲਾਈਨਾਂ ਲਈ ਦਰਜ ਕਰਦਾ ਹੈ। ਇਸ 'ਤੇ ਅਮਲ ਕਰਨ ਤੋਂ [ਸਰੋਤ](#sources) ਪਹਿਲਾਂ Learn ਪੰਨੇ ਮੁੜ ਪੜ੍ਹੋ, ਅਤੇ ਕਿਸੇ ਤਬਦੀਲੀ 'ਤੇ ਨਜ਼ਰ ਰੱਖੋ।

## ਬ੍ਰਾਂਚ ਸੁਰੱਖਿਆ

ਸੁਰੱਖਿਅਤ ਕਰੋ `main` ਵਿੱਚ **ਸੈਟਿੰਗਾਂ** > **ਬ੍ਰਾਂਚਾਂ** (ਜਾਂ ਨਿਯਮ-ਸੈੱਟ):

- ਮਰਜ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਪੁੱਲ ਰਿਕਵੈਸਟ ਲਾਜ਼ਮੀ ਕਰੋ, ਅਤੇ Code Owners ਤੋਂ ਮਨਜ਼ੂਰੀ ਲਾਜ਼ਮੀ ਕਰੋ। ਇੱਕ `CODEOWNERS` ਐਂਟਰੀ ਸ਼ਾਮਲ ਕਰੋ `.github/workflows/` ਤਾਂ ਜੋ ਵਰਕਫਲੋ ਵਿੱਚ ਤਬਦੀਲੀਆਂ ਲਈ ਪਾਈਪਲਾਈਨ ਦੇ ਮਾਲਕਾਂ ਵੱਲੋਂ ਸਮੀਖਿਆ ਲਾਜ਼ਮੀ ਹੋਵੇ।
- ਸਟੇਟਸ ਚੈੱਕ ਲਾਜ਼ਮੀ ਕਰੋ **ਆਫ਼ਲਾਈਨ ਜਾਂਚਾਂ** ਅਤੇ **ਪੁੱਲ ਰਿਕਵੈਸਟ ਦੇ ਏਜੰਟ ਦਾ ਮੁਲਾਂਕਣ ਕਰੋ**.
- ਮਰਜ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਬ੍ਰਾਂਚਾਂ ਨੂੰ ਅੱਪ ਟੂ ਡੇਟ ਰੱਖਣਾ ਲਾਜ਼ਮੀ ਕਰੋ।
- ਫੋਰਸ ਪੁਸ਼ ਅਤੇ ਮਿਟਾਉਣ 'ਤੇ ਰੋਕ ਲਗਾਓ।

ਇੱਕ ਲਾਜ਼ਮੀ ਜੌਬ ਜੋ **ਛੱਡੀ ਗਈ** ਦਿਖਾਉਂਦੀ ਹੈ `Success` ਅਤੇ ਮਰਜ ਨੂੰ ਨਹੀਂ ਰੋਕਦੀ। ਇਸੇ ਕਰਕੇ ਫੋਰਕ ਪੁੱਲ ਰਿਕਵੈਸਟ, ਡਰਾਫ਼ਟ ਪੁੱਲ ਰਿਕਵੈਸਟ ਅਤੇ ਅਣ-ਸੈੱਟ `AGENT_EVAL_ENABLED` ਲਾਈਵ ਗੇਟ ਵਿੱਚੋਂ ਲੰਘ ਜਾਂਦੇ ਹਨ। ਫੋਰਕ ਯੋਗਦਾਨਾਂ ਲਈ, ਤਬਦੀਲੀ ਦੀ ਸਮੀਖਿਆ ਕਰੋ, ਫਿਰ ਬ੍ਰਾਂਚ ਨੂੰ ਆਪਣੇ ਰਿਪੋਜ਼ਟਰੀ 'ਤੇ ਪੁਸ਼ ਕਰੋ ਤਾਂ ਜੋ ਪੁੱਲ ਰਿਕਵੈਸਟ ਉਸੇ ਰਿਪੋਜ਼ਟਰੀ ਤੋਂ ਆਵੇ ਅਤੇ ਗੇਟ ਚੱਲੇ। ਗੁੰਮ `AGENT_EVAL_ENABLED` ਨੂੰ ਬੰਦ ਗੇਟ ਸਮਝੋ, ਪਾਸ ਹੋਇਆ ਗੇਟ ਨਹੀਂ।

## ਲਾਗਤ ਕੰਟਰੋਲ

| ਉਪਾਅ | ਟੈਂਪਲੇਟ ਇਸਨੂੰ ਕਿਵੇਂ ਵਰਤਦੇ ਹਨ |
| --- | --- |
| ਪਾਥ ਫ਼ਿਲਟਰ | ਦੋਵੇਂ ਵਰਕਫਲੋ ਸਿਰਫ਼ ਉਦੋਂ ਚੱਲਦੇ ਹਨ ਜਦੋਂ ਏਜੰਟ, ਮੁਲਾਂਕਣ, ਸਮੋਕ ਕੇਸਾਂ ਜਾਂ ਵਰਕਫਲੋ ਫ਼ਾਈਲ ਵਿੱਚ ਤਬਦੀਲੀ ਹੁੰਦੀ ਹੈ। |
| ਸਮਕਾਲੀਤਾ | ਮੁਲਾਂਕਣ ਉਸੇ ਪੁੱਲ ਰਿਕਵੈਸਟ ਦਾ ਪੁਰਾਣਾ ਰਨ ਰੱਦ ਕਰ ਦਿੰਦਾ ਹੈ। ਡਿਪਲੌਇ ਜੌਬਾਂ ਇਸ ਦੀ ਬਜਾਏ ਕਤਾਰ ਵਿੱਚ ਲੱਗਦੀਆਂ ਹਨ, ਇਸ ਲਈ ਡਿਪਲੌਇਮੈਂਟ ਕਦੇ ਅੱਧ ਵਿਚਾਲੇ ਨਹੀਂ ਰੁਕਦੀ। |
| ਛੱਡਣ ਦੇ ਨਿਯਮ | ਡਰਾਫ਼ਟ ਪੁੱਲ ਰਿਕਵੈਸਟ, ਫੋਰਕ ਪੁੱਲ ਰਿਕਵੈਸਟ ਅਤੇ Dependabot ਪੁੱਲ ਰਿਕਵੈਸਟ ਕਦੇ ਵੀ ਲਾਈਵ ਜੌਬ ਸ਼ੁਰੂ ਨਹੀਂ ਕਰਦੀਆਂ। |
| ਇੱਕ ਸਵਿੱਚ | ਲਾਈਵ ਜੌਬ ਉਦੋਂ ਤੱਕ ਬੰਦ ਰਹਿੰਦੀ ਹੈ ਜਦੋਂ ਤੱਕ `AGENT_EVAL_ENABLED` ਹੋਵੇ `true`. |
| ਕਤਾਰਾਂ ਦੀ ਹੱਦ | `MAX_ROWS` (25) ਕੋਈ ਟੋਕਨ ਖਰਚਣ ਤੋਂ ਪਹਿਲਾਂ ਆਫ਼ਲਾਈਨ ਜੌਬ ਨੂੰ ਅਸਫਲ ਕਰ ਦਿੰਦੀ ਹੈ। |
| ਛੋਟੇ ਡੇਟਾਸੈੱਟ | ਪੰਜ ਕਤਾਰਾਂ ਵਾਲੇ ਮੁਲਾਂਕਣ ਵਿੱਚ ਜੱਜ ਦੇ ਲਗਭਗ 10 ਤੋਂ 12 ਹਜ਼ਾਰ ਟੋਕਨ ਵਰਤੇ ਗਏ ਅਤੇ ਇਸਨੂੰ 50 ਤੋਂ 75 ਸਕਿੰਟ ਲੱਗੇ। |

ਜੱਜ ਕਾਲਾਂ ਡਿਪਲੌਇਮੈਂਟ ਦੇ tokens-per-minute ਕੋਟੇ ਵਿੱਚ ਗਿਣੀਆਂ ਜਾਂਦੀਆਂ ਹਨ, ਇਸ ਲਈ ਇੱਕੋ ਸਮੇਂ ਮੁਲਾਂਕਣ ਕਰਨ ਵਾਲੀਆਂ ਦੋ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਛੋਟੀ ਡਿਪਲੌਇਮੈਂਟ 'ਤੇ HTTP 429 ਪ੍ਰਾਪਤ ਕਰ ਸਕਦੀਆਂ ਹਨ। ਜੇ ਅਜਿਹਾ ਹੋਵੇ ਤਾਂ CI ਲਈ ਵੱਖਰੀ ਡਿਪਲੌਇਮੈਂਟ ਵਰਤੋ। ਜੇ ਸਫ਼ਾਈ ਪੜਾਅ ਤੋਂ ਪਹਿਲਾਂ ਰਨਰ ਬੰਦ ਹੋ ਜਾਵੇ, ਤਾਂ ਅਸਥਾਈ ਏਜੰਟ ਅਤੇ ਮੁਲਾਂਕਣ ਪਿੱਛੇ ਰਹਿ ਜਾਂਦੇ ਹਨ। ਸਮੇਂ-ਸਮੇਂ 'ਤੇ ਬਚੇ ਹੋਏ ਆਈਟਮਾਂ ਦੀ ਸਫ਼ਾਈ ਕਰੋ: ਏਜੰਟਾਂ ਦੇ ਨਾਂ `<agent>-pr<number>-<run id>`ਹੁੰਦੇ ਹਨ, ਮੁਲਾਂਕਣਾਂ ਦੇ ਨਾਂ `pr<number>-<run id>-<attempt>`ਹੁੰਦੇ ਹਨ। ਮੁਲਾਂਕਣ ਮਿਟਾਉਣ ਨਾਲ ਉਹ ਡੇਟਾਸੈੱਟ ਨਹੀਂ ਮਿਟਦਾ ਜਿਸਨੂੰ ਇਸਨੇ ਪੜ੍ਹਿਆ ਸੀ: ਇਸ ਪਾਠ ਦੇ ਕਮਾਂਡਾਂ ਮੁੜ ਚਲਾਉਣ ਤੋਂ ਬਾਅਦ, ਉਹਨਾਂ ਨਾਂਵਾਂ ਵਾਲੇ ਡੇਟਾਸੈੱਟ `eval-data-<timestamp>` ਜੋ `evals/dataset.jsonl` ਨਾਲ ਮੇਲ ਖਾਂਦੇ ਸਨ, ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਮੌਜੂਦ ਸਨ; ਇਸ ਲਈ ਉਹਨਾਂ ਦੀ ਵੀ ਸਫ਼ਾਈ ਕਰੋ (ਵੇਖੋ [ਸਾਫ਼ ਕਰੋ](#clean-up)). ਪੁੱਲ ਰਿਕਵੈਸਟ ਗੇਟਾਂ ਨੂੰ ਸਮਾਂ-ਸਾਰਣੀ ਅਨੁਸਾਰ ਮੁੜ ਨਾ ਚਲਾਓ। ਪ੍ਰੋਡਕਸ਼ਨ ਦਾ ਲਗਾਤਾਰ ਮੁਲਾਂਕਣ [ਪਾਠ 12](../lesson-12-production-monitoring/README.md).

## ਵਾਪਸ ਲਿਆਓ

`rollback.md` ਰਨਬੁੱਕ ਹੈ। ਸੰਖੇਪ ਵਿੱਚ: ਵਾਪਸੀ ਇੱਕ ਰੂਟਿੰਗ ਤਬਦੀਲੀ ਹੈ, ਮੁੜ ਡਿਪਲੌਇਮੈਂਟ ਨਹੀਂ। ਐਂਡਪੌਇੰਟ ਨੂੰ ਆਖ਼ਰੀ ਠੀਕ ਵਰਜਨ 'ਤੇ ਪਿੰਨ ਕਰੋ `azd ai agent endpoint update`ਨਾਲ, ਫਿਰ ਪੁਸ਼ਟੀ ਕਰੋ ਕਿ ਕਿਹੜਾ ਵਰਜਨ ਜਵਾਬ ਦੇ ਰਿਹਾ ਹੈ। ਖ਼ਰਾਬ ਵਰਜਨ ਨੂੰ ਜਲਦੀ ਵਿੱਚ ਨਾ ਮਿਟਾਓ। Learn ਸਪਸ਼ਟ ਕਰਦਾ ਹੈ ਕਿ ਮਿਟਾਉਣਾ ਵਾਪਸੀ ਨਹੀਂ ਹੈ।

## ਪਾਈਪਲਾਈਨ ਨੂੰ ਹੋਰ ਸੁਰੱਖਿਅਤ ਬਣਾਓ

| ਅਮਲ | ਕਾਰਨ |
| --- | --- |
| ਹਰ ਐਕਸ਼ਨ ਨੂੰ ਪੂਰੇ ਕਮਿਟ SHA ਨਾਲ ਪਿੰਨ ਕਰੋ, ਅਤੇ ਅੰਤ ਵਿੱਚ ਟਿੱਪਣੀ ਵਿੱਚ ਵਰਜਨ ਦਿਓ | ਟੈਗ ਬਦਲਦੇ ਰਹਿੰਦੇ ਹਨ। ਸਮਝੌਤਾ ਕੀਤਾ ਹੋਇਆ ਟੈਗ ਤੁਹਾਡੀਆਂ ਇਜਾਜ਼ਤਾਂ ਨਾਲ ਤੁਹਾਡੀ ਪਾਈਪਲਾਈਨ ਵਿੱਚ ਚੱਲਦਾ ਹੈ। |
| Dependabot ਤੋਂ ਪਿੰਨਾਂ ਨੂੰ ਅੱਪਡੇਟ ਕਰਵਾਓ | ਹੇਠਾਂ ਦਿੱਤਾ ਸਨਿੱਪਟ ਵੇਖੋ। ਇਹ SHA ਅਤੇ ਟਿੱਪਣੀ ਦੋਵਾਂ ਨੂੰ ਇਕੱਠੇ ਅੱਪਡੇਟ ਕਰਦਾ ਹੈ। |
| ਉਹ ਰਿਪੋਜ਼ਟਰੀ ਨੀਤੀ ਚਾਲੂ ਕਰੋ ਜੋ ਐਕਸ਼ਨਾਂ ਲਈ ਪੂਰੇ-ਲੰਬਾਈ ਵਾਲੇ ਕਮਿਟ SHA ਲਾਜ਼ਮੀ ਕਰਦੀ ਹੈ | ਫਿਰ ਪਲੇਟਫਾਰਮ ਸਮੀਖਿਆ 'ਤੇ ਨਿਰਭਰ ਕਰਨ ਦੀ ਬਜਾਏ ਬਿਨਾਂ ਪਿੰਨ ਕੀਤੇ ਐਕਸ਼ਨ ਨੂੰ ਰੱਦ ਕਰਦਾ ਹੈ। |
| `permissions: {}` ਸਭ ਤੋਂ ਉੱਪਰ, ਫਿਰ ਹਰ ਜੌਬ ਲਈ | ਜੌਬ ਨੂੰ ਉਹੀ ਮਿਲਦਾ ਹੈ ਜਿਸ ਦੀ ਉਸਨੇ ਮੰਗ ਕੀਤੀ ਹੋਵੇ। `id-token: write` ਸਿਰਫ਼ Azure ਵਿੱਚ ਸਾਈਨ ਇਨ ਕਰਨ ਵਾਲੀਆਂ ਜੌਬਾਂ 'ਤੇ ਦਿਖਾਈ ਦਿੰਦਾ ਹੈ। |
| `persist-credentials: false` ਚੈੱਕਆਉਟ ਸਮੇਂ | ਜੌਬ ਦਾ ਟੋਕਨ ਚੈੱਕਆਉਟ ਕੀਤੀ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਨਹੀਂ ਛੱਡਿਆ ਜਾਂਦਾ। |
| ਕਦੇ ਨਾ ਵਰਤੋ `pull_request_target` ਪੁੱਲ ਰਿਕਵੈਸਟ ਦੇ ਕੋਡ ਨਾਲ | ਇਹ ਸੀਕ੍ਰੇਟਾਂ ਨਾਲ ਚੱਲਦਾ ਹੈ। ਇਹ ਟੈਂਪਲੇਟ ਵਰਤਦੇ ਹਨ `pull_request`. |
| ਕਦੇ ਨਾ ਰੱਖੋ `${{ github.event.* }}` ਟੈਕਸਟ ਨੂੰ `run:` | ਭਰੋਸੇਯੋਗ ਨਾ ਹੋਣ ਵਾਲੇ ਸਿਰਲੇਖ ਅਤੇ ਬ੍ਰਾਂਚ ਨਾਂ ਸ਼ੈੱਲ ਕੋਡ ਬਣ ਜਾਂਦੇ ਹਨ। ਉਹਨਾਂ ਨੂੰ ਇੱਥੋਂ ਭੇਜੋ `env:`. |
| ਪ੍ਰਿੰਟ ਨਾ ਕਰੋ `azd env get-values` ਜਾਂ ਕੱਚੇ `azd ai agent show` ਆਉਟਪੁੱਟ ਨੂੰ | ਉਹਨਾਂ ਵਿੱਚ ਆਈਡੀ ਅਤੇ ਐਂਡਪੌਇੰਟ ਹੁੰਦੇ ਹਨ। ਲੋੜੀਂਦੇ ਦੋ ਫ਼ੀਲਡ ਹੀ ਪ੍ਰਿੰਟ ਕਰੋ। |
| ਆਈਡੀ ਨੂੰ ਸਟੈਪ `env:` ਬਲਾਕਾਂ ਤੋਂ ਬਾਹਰ ਰੱਖੋ, ਜਿਨ੍ਹਾਂ ਨੂੰ ਤੁਸੀਂ ਲੁਕਾ ਨਹੀਂ ਸਕਦੇ | GitHub ਜੌਬ ਦੇ `env:` ਮੁੱਲ ਇਸਦੀ ਲੌਗ ਦੇ ਸਿਖਰ 'ਤੇ ਪ੍ਰਿੰਟ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਟੈਂਪਲੇਟ ਰਨ ਆਈਡੀ ਨੂੰ ਫ਼ਾਈਲਾਂ ਰਾਹੀਂ ਭੇਜਦੇ ਹਨ `$RUNNER_TEMP`. |
| ਵਿੱਚ ਤਬਦੀਲੀਆਂ ਦੀ ਸਮੀਖਿਆ ਕਰੋ `.github/workflows/` Code Owners ਰਾਹੀਂ | ਉਸੇ ਰਿਪੋਜ਼ਟਰੀ ਦੀ ਪੁੱਲ ਰਿਕਵੈਸਟ ਉਹ ਵਰਕਫਲੋ ਬਦਲ ਸਕਦੀ ਹੈ ਜਿਸਨੂੰ Azure ਦੀ ਪਹੁੰਚ ਮਿਲਦੀ ਹੈ। `evaluation` ਵਾਤਾਵਰਣ ਦੀ ਮਨਜ਼ੂਰੀ ਦੂਜਾ ਕੰਟਰੋਲ ਹੈ। |

Dependabot ਸਿਰਫ਼ ਇੱਥੇ ਮੌਜੂਦ ਵਰਕਫਲੋ ਪੜ੍ਹਦਾ ਹੈ `.github/workflows/`, ਇਸ ਲਈ ਪਹਿਲਾਂ ਟੈਂਪਲੇਟ ਕਾਪੀ ਕਰੋ। ਇਸਨੂੰ ਇਸ ਨਾਂ ਨਾਲ ਸੇਵ ਕਰੋ `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## ਸਮੱਸਿਆ-ਨਿਵਾਰਣ

| ਲੱਛਣ | ਕਾਰਨ | ਹੱਲ |
| --- | --- | --- |
| `azure/login` ਇਸ ਨਾਲ ਅਸਫਲ ਹੁੰਦਾ ਹੈ `AADSTS70021`, ਕੋਈ ਮੇਲ ਖਾਂਦਾ ਫੈਡਰੇਟਿਡ ਆਈਡੈਂਟਿਟੀ ਰਿਕਾਰਡ ਨਹੀਂ | ਜੌਬ ਦੇ OIDC subject ਲਈ ਕੋਈ ਫੈਡਰੇਟਿਡ credential ਨਹੀਂ ਹੈ। ਜਿਹੜੀਆਂ ਜੌਬਾਂ `environment:` ਵਰਤਦੀਆਂ ਹਨ, ਉਹ environment subject ਵਰਤਦੀਆਂ ਹਨ, ਅਤੇ `azd pipeline config` ਉਹ ਨਹੀਂ ਬਣਾਉਂਦਾ। | ਇਸ ਲਈ ਇੱਕ credential ਸ਼ਾਮਲ ਕਰੋ `repo:<owner>/<repo>:environment:<name>` ([ਪੜਾਅ 3](#add-the-environment-credentials)). |
| `azure/login` ID token ਪ੍ਰਾਪਤ ਨਹੀਂ ਕਰ ਸਕਦਾ | ਜੌਬ ਕੋਲ ਇਹ ਇਜਾਜ਼ਤ ਨਹੀਂ ਹੈ `id-token: write`. | ਇਹ ਇਜਾਜ਼ਤ ਸਿਰਫ਼ ਉਸ ਜੌਬ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰੋ। |
| `azd deploy` ਜਾਂ `azd ai agent delete` ਅਧਿਕਾਰ-ਸਬੰਧੀ ਗਲਤੀ ਨਾਲ ਅਸਫਲ ਹੁੰਦਾ ਹੈ (ਆਮ ਤੌਰ 'ਤੇ HTTP 403) | ਆਈਡੈਂਟਿਟੀ ਕੋਲ ਪ੍ਰੋਜੈਕਟ 'ਤੇ Foundry User ਜਾਂ Contributor ਦੀ ਭੂਮਿਕਾ ਨਹੀਂ ਹੈ। | ਪ੍ਰੋਜੈਕਟ ਦੇ ਸਕੋਪ 'ਤੇ ਦੋਵੇਂ ਭੂਮਿਕਾਵਾਂ ਦਿਓ। |
| `azd ai agent show` ਨਵੇਂ azd ਵਾਤਾਵਰਣ 'ਤੇ ਅਸਫਲ ਹੁੰਦਾ ਹੈ | `show` ਉਹ ਮੁੱਲ ਪੜ੍ਹਦਾ ਹੈ ਜੋ `azd deploy` azd ਵਾਤਾਵਰਣ ਵਿੱਚ ਲਿਖਦਾ ਹੈ, ਅਤੇ ਨਵੇਂ ਰਨਰ ਕੋਲ ਹਾਲੇ ਇਹ ਮੁੱਲ ਨਹੀਂ ਹੁੰਦੇ। | ਚਲਾਓ `show` ਦੇ ਬਾਅਦ `azd deploy` ਉਸੇ ਜੌਬ ਵਿੱਚ। `azd ai agent endpoint show` ਨਵੇਂ ਵਾਤਾਵਰਣ 'ਤੇ ਕੰਮ ਕਰਦਾ ਹੈ। |
| `azd ai agent doctor` (ਤੋਂ ਬਿਨਾਂ `--local-only`) ਇਸ 'ਤੇ ਅਸਫਲ ਹੁੰਦਾ ਹੈ **ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਸਰਗਰਮ ਹਨ** | ਏਜੰਟ ਹਾਲੇ ਉਸ ਪ੍ਰੋਜੈਕਟ 'ਤੇ ਡਿਪਲੌਇ ਨਹੀਂ ਕੀਤਾ ਗਿਆ। | ਚਲਾਓ `azd deploy`. ਪਾਈਪਲਾਈਨ ਸਿਰਫ਼ ਇਸਦੀ ਵਰਤੋਂ ਕਰਦੀ ਹੈ `--local-only` ਡਿਪਲੌਇ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ। |
| “ਜੇ ਨਵਾਂ ਕਮਿਟ ਆ ਗਿਆ ਹੋਵੇ ਤਾਂ ਰੋਕੋ” | ਤੁਸੀਂ ਪੁਰਾਣੇ ਰਨ ਨੂੰ ਮਨਜ਼ੂਰ ਕੀਤਾ ਜਾਂ ਮੁੜ ਚਲਾਇਆ। | ਨਵੇਂ ਰਨ ਨੂੰ ਮਨਜ਼ੂਰ ਕਰੋ। ਵਾਪਸੀ ਮੁੜ ਪਿੰਨ ਕਰਨਾ ਹੈ, ਮੁੜ ਚਲਾਉਣਾ ਨਹੀਂ ([rollback.md](rollback.md)). |
| ਸਮੋਕ ਕੇਸ ਇਸ 'ਤੇ ਅਸਫਲ ਹੁੰਦਾ ਹੈ `contains_any` | ਜਾਂ ਤਾਂ ਅਸਲ ਰਿਗ੍ਰੈਸ਼ਨ ਹੈ ਜਾਂ ਸ਼ਬਦਾਵਲੀ ਬਦਲ ਗਈ ਹੈ। | ਜੌਬ ਲੌਗ ਵਿੱਚ ਜਵਾਬ ਪੜ੍ਹੋ, ਆਪਣੇ ਲੈਪਟਾਪ ਤੋਂ ਉਹੀ ਕੇਸ ਚਲਾਓ ([ਪੜਾਅ 2](#step-2-replay-the-smoke-cases)), ਫਿਰ ਹਦਾਇਤਾਂ ਠੀਕ ਕਰੋ ਜਾਂ ਸ਼ਬਦਾਂ ਦੀ ਹੱਦ ਵਧਾਓ। |
| ਮੁਲਾਂਕਣ ਵਿੱਚ `errored` ਕਤਾਰਾਂ ਹਨ | ਮੂਲ ਜਵਾਬ ਮੈਪਿੰਗ ਟੂਲ-ਕਾਲ ਵਾਲੀਆਂ ਕਤਾਰਾਂ 'ਤੇ ਗਲਤੀ ਦਿੰਦੀ ਹੈ। | ਮੈਪ ਕਰੋ `response` ਨੂੰ `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ਅਸਫਲ ਹੁੰਦਾ ਹੈ | ਪਹਿਲੇ ਰਨ ਲਈ ਮੁਲਾਂਕਣ ਦਾ ਨਾਂ ਅਤੇ `--path`. | ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ। ਵਰਕਫਲੋ ਵਾਂਗ ਨਾਂ ਦਿਓ। |
| ਗੇਟ ਪੜਾਅ 2 ਨਾਲ ਬਾਹਰ ਨਿਕਲਦਾ ਹੈ | ਗੁਣਵੱਤਾ ਦੀ ਉਲੰਘਣਾ (ਵੇਖੋ [ਐਗਜ਼ਿਟ ਕੋਡ](#exit-codes)). | ਜੌਬ ਦੀ ਸਾਰਣੀ ਪੜ੍ਹੋ, ਫਿਰ ਏਜੰਟ ਜਾਂ ਥ੍ਰੈਸ਼ਹੋਲਡ ਠੀਕ ਕਰੋ। |
| `azd ai eval` ਚੇਤਾਵਨੀ ਦਿੰਦਾ ਹੈ ਕਿ ਐਕਸਟੈਂਸ਼ਨ ਦੀ ਸਥਿਤੀ ਪੜ੍ਹੀ ਨਹੀਂ ਜਾ ਸਕੀ | `delete` azd ਪ੍ਰੋਜੈਕਟ ਤੋਂ ਬਾਹਰ ਚੱਲਿਆ ਸੀ। ਇਹ ਚੇਤਾਵਨੀ ਨੁਕਸਾਨਰਹਿਤ ਹੈ। | ਇਸਨੂੰ ਅਣਡਿੱਠਾ ਕਰੋ। ਜਾਂਚੋ ਕਿ ਮੁਲਾਂਕਣ ਮਿਟ ਗਿਆ ਹੈ। |
| ਮੁਲਾਂਕਣ ਨੂੰ HTTP 429 ਮਿਲਦਾ ਹੈ | ਜੱਜ ਡਿਪਲੌਇਮੈਂਟ ਦਾ ਕੋਟਾ ਖ਼ਤਮ ਹੋ ਗਿਆ ਹੈ। | ਉਡੀਕ ਕਰੋ ਅਤੇ ਮੁੜ ਚਲਾਓ, ਕੋਟਾ ਵਧਾਓ ਜਾਂ CI ਲਈ ਵੱਖਰੀ ਡਿਪਲੌਇਮੈਂਟ ਵਰਤੋ। |
| “ਕੋਈ ਟੈਸਟ/ਟੈਸਟ_*.py” ਗਲਤੀ | ਏਜੰਟ ਕੋਲ ਯੂਨਿਟ ਟੈਸਟ ਨਹੀਂ ਹਨ। | ਟੈਸਟ ਸ਼ਾਮਲ ਕਰੋ। ਟੈਸਟਾਂ ਤੋਂ ਬਿਨਾਂ ਪਾਈਪਲਾਈਨ ਕਿਸੇ ਚੀਜ਼ ਨੂੰ ਗੇਟ ਨਹੀਂ ਕਰਦੀ। |
| ਬਚੇ ਹੋਏ ਏਜੰਟਾਂ ਦੇ ਨਾਂ `<agent>-pr<number>-<run id>` | ਸਫ਼ਾਈ ਪੜਾਅ ਨਹੀਂ ਚੱਲਿਆ। | ਉਹਨਾਂ ਨੂੰ Foundry ਪੋਰਟਲ ਵਿੱਚ ਮਿਟਾਓ। |

## ਸਾਫ਼ ਕਰੋ

ਜੇ ਤੁਸੀਂ ਅਭਿਆਸ ਲਈ ਅਸਲ ਪਾਈਪਲਾਈਨ ਬਣਾਈ ਸੀ, ਤਾਂ ਬਣਾਈਆਂ ਚੀਜ਼ਾਂ ਹਟਾਓ:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

ਪਹਿਲੀ ਕਮਾਂਡ ਉਸ ਏਜੰਟ ਨੂੰ ਮਿਟਾਉਂਦੀ ਹੈ ਜਿਸਦਾ `dev-onboarding` ਸੇਵਾ `azure.yaml` ਵਰਣਨ ਕਰਦੀ ਹੈ, ਇਸਦੇ ਸਾਰੇ ਵਰਜਨਾਂ ਸਮੇਤ। ਇਸਨੂੰ ਏਜੰਟ ਫੋਲਡਰ ਵਿੱਚ ਚਲਾਓ: azd ਸੇਵਾ ਦਾ ਨਾਂ ਇੱਥੋਂ ਲੱਭਦਾ ਹੈ `azure.yaml`, ਇਸ ਲਈ ਜੇ ਏਜੰਟ ਦਾ ਨਾਂ ਸੇਵਾ ਦੇ ਨਾਂ ਤੋਂ ਵੱਖਰਾ ਹੋਵੇ ਤਾਂ ਇਹ ਰੱਦ ਹੋ ਜਾਂਦਾ ਹੈ। ਇੱਕ ਵਰਜਨ ਮਿਟਾਉਣ ਲਈ `--version <number>` ਸ਼ਾਮਲ ਕਰੋ। `azd ai eval delete` ਮੁਲਾਂਕਣ ਅਤੇ ਇਸਦੇ ਰਨ ਮਿਟਾਉਂਦਾ ਹੈ, ਨਾ ਕਿ ਉਹ ਡੇਟਾਸੈੱਟ ਜਿਸਨੂੰ ਇਸਨੇ ਪੜ੍ਹਿਆ ਸੀ। ਉਹਨਾਂ ਨਾਂਵਾਂ ਵਾਲੇ ਡੇਟਾਸੈੱਟ `eval-data-<timestamp>` ਜਿਨ੍ਹਾਂ ਦੀਆਂ ਕਤਾਰਾਂ ਤੁਹਾਡੇ `evals/dataset.jsonl` ਨਾਲ ਮੇਲ ਖਾਂਦੀਆਂ ਹਨ, ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਰਹਿੰਦੇ ਹਨ, ਇਸ ਲਈ ਉਹਨਾਂ ਦੀ ਸੂਚੀ ਬਣਾਓ ਅਤੇ ਉਹਨਾਂ ਨੂੰ ਵੀ ਮਿਟਾਓ। ਡੇਟਾਸੈੱਟ ਕਮਾਂਡਾਂ ਵੱਖਰੀ ਬੀਟਾ `azure.ai.dataset` ਐਕਸਟੈਂਸ਼ਨ ਤੋਂ ਆਉਂਦੀਆਂ ਹਨ, ਅਤੇ [ਪਾਠ 9](../lesson-9-agent-optimizer/README.md#clean-up) ਇਸਨੂੰ ਇੰਸਟਾਲ ਕਰਨ, ਕਮਾਂਡਾਂ ਚਲਾਉਣ ਅਤੇ ਪ੍ਰੀਫ਼ਿਕਸ ਰਾਹੀਂ ਮਿਟਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਡੇਟਾਸੈੱਟ ਦੀਆਂ ਕਤਾਰਾਂ ਜਾਂਚਣ ਦਾ ਕਾਰਨ ਦੱਸਦਾ ਹੈ। ਫਿਰ ਇੱਥੇ ਵਾਤਾਵਰਣ ਮਿਟਾਓ **ਸੈਟਿੰਗਾਂ** > **ਵਾਤਾਵਰਣ** ਅਤੇ `AGENT_EVAL_ENABLED` ਵੇਰੀਏਬਲ, ਅਤੇ ਕਾਪੀ ਕੀਤੇ ਵਰਕਫਲੋ ਹਟਾਓ। ਐਪ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਮਿਟਾਉਣ ਨਾਲ ਇਸਦੇ ਫੈਡਰੇਟਿਡ credentials ਵੀ ਮਿਟ ਜਾਂਦੇ ਹਨ।

## ਕੀ ਜਾਂਚਿਆ ਗਿਆ

10 ਦਸੰਬਰ 2026 ਨੂੰ azd 1.40.2 ਨਾਲ ਜਾਂਚਿਆ ਗਿਆ, `azure.ai.agents` 1.3.1 ਅਤੇ `azure.ai.evaluations` 1.0.0-beta.2 (**ਬੀਟਾ**).

**ਲਾਈਵ ਚਲਾਓ** ਇੱਕ ਅਸਥਾਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਦੇ ਵਿਰੁੱਧ, ਵਰਕਫਲੋ ਵੱਲੋਂ ਚਲਾਈਆਂ ਜਾਣ ਵਾਲੀਆਂ ਕਮਾਂਡਾਂ ਨੂੰ ਡਿਵੈਲਪਰ ਆਈਡੈਂਟਿਟੀ ਨਾਲ ਹੱਥੀਂ ਚਲਾ ਕੇ:

- ਪਾਠ 4 ਦਾ ਅਪਣਾਉਣਾ `azure.yaml` ਇੱਕ ਅਸਥਾਈ ਫੋਲਡਰ ਵਿੱਚ `azd ai agent init --template`ਨਾਲ, ਫਿਰ `azd deploy --no-prompt`.
- ਪੰਜ ਸਮੋਕ ਕੇਸ (5 ਵਿੱਚੋਂ 5 ਪਾਸ ਹੋਏ), ਦੋਵੇਂ ਰਨਰ ਸਕ੍ਰਿਪਟ ਰਾਹੀਂ [ਪੜਾਅ 2](#step-2-replay-the-smoke-cases) ਅਤੇ ਇੱਥੇ ਸਧਾਰਨ ਬੇਨਤੀ ਵਜੋਂ [`rollback.md`](rollback.md), bash ਅਤੇ PowerShell ਵਿੱਚ।
- ਐਂਡਪੌਇੰਟ ਨੂੰ ਇੱਕ ਵਰਜਨ 'ਤੇ ਪਿੰਨ ਕਰਨਾ, ਨਵਾਂ ਵਰਜਨ ਡਿਪਲੌਇ ਕਰਨਾ, ਇਸਨੂੰ ਪ੍ਰਮੋਟ ਕਰਨਾ, ਸਰਵ ਕੀਤੇ ਵਰਜਨ ਦੀ ਜਾਂਚ ਕਰਨਾ `agent_reference.version`ਰਾਹੀਂ, ਵਾਪਸ ਲਿਆਉਣਾ, ਅਤੇ `azd ai agent delete --version`.
- ਦਾ `.agentignore` ਬਦਲਾਅ: ਪਾਠ 4 ਦੇ ਆਪਣੇ `.agentignore`, `azd package` ਨੂੰ ਕੋਡ ਪੈਕੇਜ ਵਿੱਚ ਰੱਖਦਾ ਹੈ। `azure.yaml` ਨੂੰ ਬਾਹਰ ਰੱਖਣ ਨਾਲ, ਵਰਜਨ ਚੋਣਕਾਰ ਬਦਲਣ ਅਤੇ `azure.yaml` ਨੂੰ ਮੁੜ ਚਲਾਉਣ 'ਤੇ `azd deploy --no-prompt` ਕੋਈ ਨਵਾਂ ਵਰਜਨ ਨਹੀਂ ਬਣਿਆ।
- ਮੁਲਾਂਕਣ ਗੇਟ: `create`, `run start`, `run show --wait --fail-on`, `run output export`, ਅਤੇ `delete`, ਜਿਸ ਵਿੱਚ ਸਬੂਤ ਫ਼ਿਲਟਰ, ਹਰ ਮੁਲਾਂਕਣਕਰਤਾ ਲਈ ਥ੍ਰੈਸ਼ਹੋਲਡ ਅਤੇ ਐਗਜ਼ਿਟ ਕੋਡ ਸ਼ਾਮਲ ਹਨ।
- ਹਰ ਪੁੱਲ ਰਿਕਵੈਸਟ ਲਈ ਅਸਥਾਈ ਏਜੰਟ ਵਾਲਾ ਵਰਕਫਲੋ, ਸਫ਼ਾਈ ਸਮੇਤ।
- `azd ai agent doctor --local-only` (7 ਪਾਸ, 0 ਅਸਫਲ, 8 ਛੱਡੇ ਗਏ).

**ਆਫ਼ਲਾਈਨ ਜਾਂਚਿਆ:** `tests/test_agent_cicd.py` ਦੋਵੇਂ ਵਰਕਫ਼ਲੋਜ਼ ਨੂੰ ਪਾਰਸ ਕਰਦਾ ਹੈ ਅਤੇ ਇਸ README ਵਿੱਚ ਪਿੰਨਾਂ, ਇਜਾਜ਼ਤਾਂ, ਟ੍ਰਿਗਰਾਂ, ਸਮੋਕ ਟੈਸਟਾਂ, ਮੁਲਾਂਕਣ ਫ਼ਾਈਲਾਂ, ਸਬੂਤ ਫ਼ਿਲਟਰ ਅਤੇ ਕਮਾਂਡਾਂ ਤੇ ਫ਼ਲੈਗਾਂ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ। `actionlint` ShellCheck 1.7.12 ਨੇ ਦੋਵਾਂ ਟੈਮਪਲੇਟਾਂ ਲਈ ਕੋਈ ਸਮੱਸਿਆ ਨਹੀਂ ਦੱਸੀ।

**ਨਹੀਂ ਚਲਾਇਆ:**

- GitHub-ਹੋਸਟ ਕੀਤਾ ਵਰਕਫ਼ਲੋ ਰਨ ਨਹੀਂ ਕੀਤਾ ਗਿਆ, ਇਸ ਲਈ ਵਾਤਾਵਰਣ ਮਨਜ਼ੂਰੀਆਂ, ਰਨਰ ਤੋਂ OIDC ਸਾਈਨ-ਇਨ, ਮਨਜ਼ੂਰੀ ਦੀ ਉਡੀਕ ਦੌਰਾਨ ਜੌਬ ਦਾ ਸਮਕਾਲੀ ਵਿਹਾਰ ਅਤੇ ਆਰਟੀਫੈਕਟ ਅੱਪਲੋਡ ਦੀ ਜਾਂਚ ਨਹੀਂ ਹੋਈ।
- `azd pipeline config` ਅਤੇ `az ad app federated-credential create`। ਉਨ੍ਹਾਂ ਦੇ ਵੇਰਵੇ ਮਦਦ ਟੈਕਸਟ ਅਤੇ azd ਸਰੋਤ ਤੋਂ ਲਏ ਗਏ ਹਨ।
- ਇਹ `microsoft/ai-agent-evals` ਐਕਸ਼ਨ।
- Azure ਭੂਮਿਕਾਵਾਂ ਦਾ ਘੱਟੋ-ਘੱਟ ਸਮੂਹ। ਦੁਹਰਾਈ ਵਿੱਚ ਡਿਵੈਲਪਰ ਦੀ ਪਛਾਣ ਵਰਤੀ ਗਈ।
- ਕੀ ਕਿਸੇ ਏਜੰਟ ਨੂੰ ਮਿਟਾਉਣ ਨਾਲ ਉਸਦੀ Entra ਏਜੰਟ ਪਛਾਣ ਵੀ ਹਟ ਜਾਂਦੀ ਹੈ।
- ਸਟੇਜਿੰਗ ਅਤੇ ਪ੍ਰੋਡਕਸ਼ਨ ਲਈ ਵੱਖਰੇ ਪ੍ਰੋਜੈਕਟ। ਦੁਹਰਾਈ ਵਿੱਚ ਦੋਵਾਂ ਪੜਾਵਾਂ ਲਈ ਇੱਕੋ ਪ੍ਰੋਜੈਕਟ ਵਰਤਿਆ ਗਿਆ।

## ਸਰੋਤ

- [CI ਸੈੱਟ ਅੱਪ ਕਰੋ/Azure Developer CLI ਨਾਲ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (ਪੂਰਵਦਰਸ਼ਨ)
- [CI ਸੈੱਟ ਅੱਪ ਕਰੋ/ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਲਈ CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action ਵਿੱਚ ਮੁਲਾਂਕਣ ਕਿਵੇਂ ਚਲਾਉਣਾ ਹੈ](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (ਪੂਰਵਦਰਸ਼ਨ)
- [azd CLI ਨਾਲ ਏਜੰਟ ਦੇ ਮੁਲਾਂਕਣ ਚਲਾਓ](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (ਪੂਰਵਦਰਸ਼ਨ)
- [Microsoft Foundry ਮੁਲਾਂਕਣ ਐਕਸਟੈਂਸ਼ਨ ਦੀ ਜਾਣ-ਪਛਾਣ](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI ਨਾਲ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਨੂੰ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਪ੍ਰਮੋਟ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry ਵਿੱਚ ਏਜੰਟ ਵਿਕਾਸ ਜੀਵਨ-ਚੱਕਰ](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service ਵਿੱਚ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [ਮਾਡਲਾਂ ਦੀ ਰਿਟਾਇਰਮੈਂਟ ਦਾ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect ਰਾਹੀਂ GitHub Actions ਤੋਂ Azure ਵਿੱਚ ਪ੍ਰਮਾਣਿਤ ਕਰੋ](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI ਲਈ Azure Developer CLI ਦੀ ਸਹਾਇਤਾ ਬਾਰੇ ਜਾਣੋ/CD ਪਾਈਪਲਾਈਨਾਂ](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 ਰਿਲੀਜ਼ ਨੋਟਸ](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect ਨਾਲ ਸੁਰੱਖਿਆ ਸਖ਼ਤ ਕਰਨ ਬਾਰੇ](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [ਤੈਨਾਤੀ ਲਈ ਵਾਤਾਵਰਣਾਂ ਦਾ ਪ੍ਰਬੰਧਨ](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [ਸੁਰੱਖਿਅਤ ਵਰਤੋਂ ਲਈ ਹਵਾਲਾ](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot ਨਾਲ ਆਪਣੀਆਂ ਕਾਰਵਾਈਆਂ ਨੂੰ ਅੱਪ ਟੂ ਡੇਟ ਰੱਖਣਾ](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [ਜੌਬ ਚਲਾਉਣ ਨੂੰ ਨਿਯੰਤਰਿਤ ਕਰਨ ਲਈ ਸ਼ਰਤਾਂ ਦੀ ਵਰਤੋਂ](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ਅਤੇ [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## ਅਗਲੇ ਕਦਮ

- ਰਿਲੀਜ਼ ਤੋਂ ਬਾਅਦ ਏਜੰਟ ਦੀ ਨਿਗਰਾਨੀ ਕਰੋ: [ਪਾਠ 12: ਪ੍ਰੋਡਕਸ਼ਨ ਨਿਗਰਾਨੀ](../lesson-12-production-monitoring/README.md).
- ਅਗਲੀ ਰਿਲੀਜ਼ ਤੋਂ ਪਹਿਲਾਂ ਏਜੰਟ ਦੇ ਟ੍ਰੇਸ ਤੋਂ ਉਸਨੂੰ ਬਿਹਤਰ ਬਣਾਓ: [ਪਾਠ 9: ਏਜੰਟ ਆਪਟੀਮਾਈਜ਼ਰ](../lesson-9-agent-optimizer/README.md).
- ਆਪਣੇ ਏਜੰਟ ਲਈ ਨਿਯਤ ਕੰਮ ਚਲਾਓ: [ਪਾਠ 10: ਰੁਟੀਨ](../lesson-10-routines/README.md).
- ਏਜੰਟ ਨੂੰ ਯਾਦਦਾਸ਼ਤ ਅਤੇ ਹੁਨਰ ਦਿਓ: [ਪਾਠ 14: ਯਾਦਦਾਸ਼ਤ ਅਤੇ ਹੁਨਰ](../lesson-14-memory-and-skills/README.md).
- ਤੈਨਾਤੀ ਉੱਤੇ ਮੁੜ ਵਿਚਾਰ ਕਰੋ: [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਅਤੇ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->