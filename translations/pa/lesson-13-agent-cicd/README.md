# ਪਾਠ 13: CI ਨਾਲ ਏਜੰਟਾਂ ਨੂੰ ਸ਼ਿਪ ਕਰੋ/CD

ਪਾਠ 4 ਅਤੇ 5 ਵਿੱਚ ਤੁਸੀਂ Developer Onboarding ਏਜੰਟ ਨੂੰ ਹੱਥੀਂ ਡਿਪਲੌਇ ਕੀਤਾ ਸੀ `azd deploy`. ਇਹ ਪਹਿਲੀ ਰਿਲੀਜ਼ ਲਈ ਠੀਕ ਹੈ। ਦਸਵੀਂ ਲਈ ਨਹੀਂ: ਕਿਸੇ ਨੂੰ ਯਾਦ ਨਹੀਂ ਰਹਿੰਦਾ ਕਿ ਕਿਹੜਾ ਵਰਜਨ ਲਾਈਵ ਹੈ, ਕੋਈ ਜਾਂਚਾਂ ਮੁੜ ਨਹੀਂ ਚਲਾਉਂਦਾ, ਅਤੇ ਖ਼ਰਾਬ ਪ੍ਰੌਂਪਟ ਤਬਦੀਲੀ ਕਿਸੇ ਦੇ ਪੜ੍ਹਨ ਤੋਂ ਪਹਿਲਾਂ ਹੀ ਵਰਤੋਂਕਾਰਾਂ ਤੱਕ ਪਹੁੰਚ ਜਾਂਦੀ ਹੈ।

ਇਸ ਪਾਠ ਵਿੱਚ ਤੁਸੀਂ ਉਸੇ ਏਜੰਟ ਦੇ ਆਲੇ-ਦੁਆਲੇ ਇੱਕ ਪਾਈਪਲਾਈਨ ਬਣਾਉਂਦੇ ਹੋ। ਹਰ ਪੁੱਲ ਰਿਕਵੈਸਟ ਦੀ ਜਾਂਚ ਹੁੰਦੀ ਹੈ। ਹਰ ਮਰਜ ਬਣਾਇਆ ਜਾਂਦਾ ਹੈ, ਟੈਸਟ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਸਟੇਜਿੰਗ ਵਿੱਚ ਡਿਪਲੌਇ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਸਮੋਕ ਟੈਸਟ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਅਤੇ ਕਿਸੇ ਵਿਅਕਤੀ ਦੀ ਮਨਜ਼ੂਰੀ ਤੋਂ ਬਾਅਦ ਹੀ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਭੇਜਿਆ ਜਾਂਦਾ ਹੈ। ਤੁਹਾਨੂੰ ਕਾਪੀ ਕਰਨ ਲਈ ਤਿਆਰ ਦੋ GitHub Actions ਵਰਕਫਲੋ, ਇੱਕ ਸਮੋਕ-ਟੈਸਟ ਫ਼ਾਈਲ ਜਿਸ ਨੂੰ ਤੁਸੀਂ ਆਪਣੇ ਲੈਪਟਾਪ 'ਤੇ ਮੁੜ ਚਲਾ ਸਕਦੇ ਹੋ, ਇੱਕ ਛੋਟਾ ਮੁਲਾਂਕਣ, ਅਤੇ ਰੋਲਬੈਕ ਰਨਬੁੱਕ ਮਿਲਦੀ ਹੈ।

> **ਸਥਿਤੀ:** 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚਿਆ ਗਿਆ। `azd ai eval` ਕਮਾਂਡ (ਐਕਸਟੈਂਸ਼ਨ `azure.ai.evaluations` 1.0.0-beta.2) ਅਤੇ `microsoft/ai-agent-evals` GitHub Action **ਬੀਟਾ**, ਅਤੇ ਮੇਰੀ Learn CI/CD ਮਾਰਗਦਰਸ਼ਨ ਦੇ ਕੁਝ ਹਿੱਸੇ **(ਪ੍ਰੀਵਿਊ)**. ਕਮਾਂਡਾਂ ਅਤੇ ਆਉਟਪੁੱਟ ਬਦਲ ਸਕਦੇ ਹਨ। Learn ਪੰਨੇ [ਸਰੋਤ](#sources).

> **ਕੀ ਪ੍ਰਮਾਣਿਤ ਹੈ:** ਵਿੱਚ ਆਫ਼ਲਾਈਨ ਟੈਸਟ `tests/test_agent_cicd.py` ਅਤੇ `actionlint` ਦੋਵੇਂ ਵਰਕਫਲੋ ਟੈਂਪਲੇਟਾਂ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ। ਵਰਕਫਲੋ ਵੱਲੋਂ ਚਲਾਈਆਂ ਕਮਾਂਡਾਂ ਨੂੰ azd 1.40.2 ਅਤੇ `azure.ai.agents` 1.3.1. **ਨਾਲ ਇੱਕ ਅਸਥਾਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ ਹੱਥੀਂ ਮੁੜ ਚਲਾਇਆ ਗਿਆ। GitHub-hosted ਵਰਕਫਲੋ ਰਨ ਨਹੀਂ ਕੀਤਾ ਗਿਆ, ਅਤੇ `azd pipeline config` ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ.** ਪੂਰੀ ਸੂਚੀ ਇੱਥੇ ਹੈ [ਕੀ ਪ੍ਰਮਾਣਿਤ ਹੈ](#what-is-validated).

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਤੋਂ ਬਾਅਦ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਸਮਝਾਉਣਾ ਕਿ ਏਜੰਟ ਡਿਲਿਵਰ ਕਰਨਾ ਇੱਕ ਆਮ ਐਪ ਡਿਲਿਵਰ ਕਰਨ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰਾ ਹੈ।
- ਪਾਸਵਰਡ ਤੋਂ ਬਿਨਾਂ GitHub ਤੋਂ Azure ਸਾਈਨ-ਇਨ ਸੈੱਟ ਅੱਪ ਕਰਨਾ (OIDC), ਅਤੇ ਬਿਲਕੁਲ ਜਾਣਨਾ ਕਿ `azd pipeline config` ਕੀ ਬਣਾਉਂਦਾ ਹੈ।
- ਮੁਲਾਂਕਣ ਦੀ ਪਾਸ ਦਰ ਦੇ ਆਧਾਰ 'ਤੇ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਨੂੰ ਰੋਕਣਾ `azd ai eval`.
- ਸਟੇਜਿੰਗ ਵਿੱਚ ਡਿਪਲੌਇ ਕਰਨਾ, ਸਮੋਕ ਟੈਸਟ ਕਰਨਾ, ਅਤੇ ਮਨਜ਼ੂਰੀ ਦੇ ਪਿੱਛੇ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਭੇਜਣਾ—ਬਿਨਾਂ ਜਾਂਚੇ ਵਰਜਨ ਵੱਲ ਟ੍ਰੈਫ਼ਿਕ ਭੇਜੇ।
- ਐਂਡਪੌਇੰਟ ਨੂੰ ਜਾਣੇ-ਪਛਾਣੇ ਚੰਗੇ ਵਰਜਨ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਕੇ ਰੋਲਬੈਕ ਕਰਨਾ।
- ਪਾਈਪਲਾਈਨ ਨੂੰ ਘੱਟ ਖ਼ਰਚ ਵਾਲੀ, ਫੋਰਕ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਲਈ ਸੁਰੱਖਿਅਤ, ਅਤੇ ਸਪਲਾਈ-ਚੇਨ ਹਮਲਿਆਂ ਵਿਰੁੱਧ ਮਜ਼ਬੂਤ ਰੱਖਣਾ।

## ਪੂਰਵ-ਲੋੜਾਂ

| ਤੁਹਾਨੂੰ ਇਹ ਚਾਹੀਦਾ ਹੈ | ਕਿਉਂ |
| --- | --- |
| ਪਾਠ 4 ਦਾ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ, ਘੱਟੋ-ਘੱਟ ਇੱਕ ਵਾਰ ਡਿਪਲੌਇ ਕੀਤਾ ਹੋਇਆ | ਪਾਈਪਲਾਈਨ ਡਿਪਲੌਇ ਕਰਦੀ ਹੈ `lesson-4-agentdeployment/hosted-agent`. |
| [ਪਾਠ 3](../lesson-3-agent-evals/README.md) (ਮੁਲਾਂਕਣਾਂ) | ਗੇਟ ਜੱਜ-ਸਕੋਰ ਵਾਲੇ ਮੁਲਾਂਕਣਕਰਤਿਆਂ ਦੇ ਵਿਚਾਰ ਨੂੰ ਮੁੜ ਵਰਤਦਾ ਹੈ। |
| ਇੱਕ GitHub ਰਿਪੋਜ਼ਟਰੀ ਜਿਸ ਦਾ ਤੁਸੀਂ ਪ੍ਰਬੰਧਨ ਕਰ ਸਕੋ, ਅਤੇ ਜਿਸ ਵਿੱਚ environments ਹੋਣ | Environments ਵਿੱਚ ਮਨਜ਼ੂਰੀਆਂ ਅਤੇ ਹਰ ਪੜਾਅ ਦੇ ਵੇਰੀਏਬਲ ਰੱਖੇ ਜਾਂਦੇ ਹਨ। GitHub Free ਯੋਜਨਾ 'ਤੇ environments ਸਿਰਫ਼ ਜਨਤਕ ਰਿਪੋਜ਼ਟਰੀਆਂ ਲਈ ਉਪਲਬਧ ਹਨ। |
| Azure Developer CLI (`azd`) 1.40.2 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ ਵਰਜਨ | ਟੈਂਪਲੇਟ 1.40.2 ਨੂੰ ਨਿਰਧਾਰਤ ਕਰਦੇ ਹਨ। |
| ਦੀ `azure.ai.agents` ਐਕਸਟੈਂਸ਼ਨ (1.3.1) | ਇਸ ਨਾਲ ਇੰਸਟਾਲ ਕਰੋ `azd extension install azure.ai.agents --version 1.3.1`. |
| ਦੀ `azure.ai.evaluations` ਐਕਸਟੈਂਸ਼ਨ (**ਬੀਟਾ**, 1.0.0-beta.2) | ਇਸ ਨਾਲ ਇੰਸਟਾਲ ਕਰੋ `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. `microsoft.foundry` ਐਕਸਟੈਂਸ਼ਨ ਪੈਕੇਜ ਵਿੱਚ ਇਹ ਸ਼ਾਮਲ ਨਹੀਂ ਹੈ, ਇਸ ਲਈ ਇਸਨੂੰ ਸਪਸ਼ਟ ਤੌਰ 'ਤੇ ਇੰਸਟਾਲ ਕਰੋ। |
| Python 3.13 | ਪਾਠ 4 ਦੇ ਏਜੰਟ ਦੇ ਟੈਸਟ CI ਵਿੱਚ 3.13 'ਤੇ ਚੱਲਦੇ ਹਨ। |
| GitHub CLI (`gh`) | ਵੇਰੀਏਬਲ ਸੈੱਟ ਕਰਦਾ ਹੈ ਅਤੇ action pins ਦੀ ਪੁਸ਼ਟੀ ਕਰਦਾ ਹੈ। |
| `jq` ਅਤੇ `yq` (ਵਿਕਲਪਿਕ) | ਆਪਣੀ ਮਸ਼ੀਨ 'ਤੇ ਵਰਕਫਲੋ ਦੇ ਕਦਮ ਮੁੜ ਚਲਾਓ। ਟੈਂਪਲੇਟ GitHub-hosted runners ਵਿੱਚ ਪਹਿਲਾਂ ਤੋਂ ਮੌਜੂਦ ਕਾਪੀਆਂ ਵਰਤਦੇ ਹਨ। |
| Microsoft Entra ਐਪ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਬਣਾਉਣ ਅਤੇ Foundry ਪ੍ਰੋਜੈਕਟ 'ਤੇ ਰੋਲ ਨਿਰਧਾਰਤ ਕਰਨ ਦੀ ਇਜਾਜ਼ਤ | OIDC ਲਈ ਪਾਈਪਲਾਈਨ ਦੀ ਇੱਕ ਪਛਾਣ ਚਾਹੀਦੀ ਹੈ। ਜੇ ਤੁਸੀਂ ਇਹ ਨਹੀਂ ਕਰ ਸਕਦੇ ਤਾਂ ਪ੍ਰਬੰਧਕ ਨੂੰ ਪੁੱਛੋ। |

ਟੈਂਪਲੇਟ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ ਦਾ ਨਾਮ ਇੱਥੋਂ ਪੜ੍ਹਦੇ ਹਨ `MODEL_DEPLOYMENT` ਵੇਰੀਏਬਲ, ਅਤੇ ਕੋਰਸ ਵਰਤਦਾ ਹੈ `gpt-5.1` ਚੈਟ ਅਤੇ ਮੁਲਾਂਕਣ ਜੱਜ ਲਈ। ਮਾਡਲ ਪ੍ਰਕਾਸ਼ਿਤ ਸਮਾਂ-ਸਾਰਣੀ ਮੁਤਾਬਕ ਰਿਟਾਇਰ ਹੁੰਦੇ ਹਨ, ਇਸ ਲਈ ਵੇਖੋ [ਮਾਡਲ ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) ਇਹ ਚੁਣਨ ਤੋਂ ਪਹਿਲਾਂ ਕਿ ਕਈ ਮਹੀਨਿਆਂ ਤੱਕ ਚੱਲਣ ਵਾਲੀ ਪਾਈਪਲਾਈਨ ਲਈ ਕਿਹੜੀ ਡਿਪਲੌਇਮੈਂਟ ਵਰਤਣੀ ਹੈ।

## ਏਜੰਟ ਡਿਲਿਵਰੀ ਐਪ ਡਿਲਿਵਰੀ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰੀ ਹੈ

ਏਜੰਟ ਪਾਈਪਲਾਈਨ ਦੇ ਪੜਾਅ ਵੀ ਹੋਰ ਪਾਈਪਲਾਈਨਾਂ ਵਰਗੇ ਹੀ ਹਨ: ਬਣਾਉਣਾ, ਟੈਸਟ ਕਰਨਾ, ਡਿਪਲੌਇ ਕਰਨਾ, ਰਿਲੀਜ਼ ਕਰਨਾ। ਫ਼ਰਕ ਇਹ ਹੈ ਕਿ ਹਰ ਪੜਾਅ ਕੀ ਗਾਰੰਟੀ ਦੇ ਸਕਦਾ ਹੈ।

| ਚਿੰਤਾ | ਆਮ ਐਪ ਪਾਈਪਲਾਈਨ | ਏਜੰਟ ਪਾਈਪਲਾਈਨ |
| --- | --- | --- |
| ਪਾਸ ਹੋਏ ਟੈਸਟ ਦਾ ਕੀ ਮਤਲਬ ਹੈ | ਇੱਕੋ ਇਨਪੁੱਟ, ਇੱਕੋ ਆਉਟਪੁੱਟ। ਤੁਸੀਂ ਬਰਾਬਰੀ ਦੀ ਪੁਸ਼ਟੀ ਕਰਦੇ ਹੋ। | ਇੱਕੋ ਪ੍ਰੌਂਪਟ ਨੂੰ ਹਰ ਵਾਰ ਵੱਖਰੇ ਸ਼ਬਦਾਂ ਵਿੱਚ ਜਵਾਬ ਮਿਲਦਾ ਹੈ। **ਸਮੋਕ ਕੇਸ** ਏਜੰਟ ਦੇ ਚੱਲਣ ਅਤੇ ਆਪਣੇ ਦਾਇਰੇ ਵਿੱਚ ਹੋਣ ਦੀ ਪੁਸ਼ਟੀ ਲਈ ਢਿੱਲੇ, ਵੱਡੇ-ਛੋਟੇ ਅੱਖਰਾਂ ਤੋਂ ਬੇਪਰਵਾਹ ਸਬਸਟ੍ਰਿੰਗਾਂ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ। ਇੱਕ **ਮੁਲਾਂਕਣ** ਗੁਣਵੱਤਾ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ: ਇੱਕ ਜੱਜ ਮਾਡਲ ਡੇਟਾਸੈੱਟ ਉੱਤੇ ਜਵਾਬਾਂ ਨੂੰ ਰੇਟ ਕਰਦਾ ਹੈ, ਅਤੇ ਗੇਟ ਦੀ ਕਸੌਟੀ ਪਾਸ ਦਰ ਹੁੰਦੀ ਹੈ, ਨਾ ਕਿ “ਸਾਰੇ ਹਰੇ”। |
| ਕਮਿਟ ਤੋਂ ਬਿਨਾਂ ਕੀ ਬਦਲਦਾ ਹੈ | ਲਗਭਗ ਕੁਝ ਵੀ ਨਹੀਂ: ਨਿਰਭਰਤਾਵਾਂ ਲੌਕ ਹੁੰਦੀਆਂ ਹਨ। | ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ ਦੇ (ਵਰਜਨ ਰਿਟਾਇਰ ਹੁੰਦੇ ਹਨ, ਕੋਟਾ ਬਦਲਦਾ ਹੈ), ਟੂਲ ਐਂਡਪੌਇੰਟ ਅਤੇ ਵੈਕਟਰ ਸਟੋਰ ਦੀ ਸਮੱਗਰੀ ਵੀ ਬਦਲਦੀ ਹੈ। ਇੱਕੋ ਕਮਿਟ ਅਗਲੇ ਹਫ਼ਤੇ ਵੱਖਰਾ ਵਿਹਾਰ ਕਰ ਸਕਦਾ ਹੈ, ਇਸ ਲਈ ਸਮਾਂ-ਸਾਰਣੀ ਮੁਤਾਬਕ ਵੀ ਜਾਂਚਾਂ ਚਲਾਓ ([ਪਾਠ 12](../lesson-12-production-monitoring/README.md)). |
| ਡਿਪਲੌਇ ਬਨਾਮ ਰਿਲੀਜ਼ | ਡਿਪਲੌਇ ਹੀ ਰਿਲੀਜ਼ ਹੈ। | `azd deploy` ਇੱਕ ਨਵਾਂ, ਅਪਰਿਵਰਤਨਸ਼ੀਲ ਏਜੰਟ **ਵਰਜਨ**. ਏਜੰਟ ਦਾ ਐਂਡਪੌਇੰਟ ਸਭ ਤੋਂ ਨਵਾਂ ਵਰਜਨ ਦਿੰਦਾ ਹੈ, ਜਦ ਤੱਕ ਤੁਸੀਂ ਕਿਸੇ ਇੱਕ ਨੂੰ ਪਿੰਨ ਨਾ ਕਰੋ। ਰਿਲੀਜ਼ ਕਰਨਾ ਰੂਟਿੰਗ ਵਿੱਚ ਤਬਦੀਲੀ ਹੈ, ਇਸ ਲਈ ਪਹਿਲਾਂ ਪ੍ਰੋਡਕਸ਼ਨ ਨੂੰ ਪਿੰਨ ਕਰੋ। |
| ਰੋਲਬੈਕ | ਪੁਰਾਣੀ ਬਿਲਡ ਨੂੰ ਮੁੜ ਡਿਪਲੌਇ ਕਰੋ। | ਐਂਡਪੌਇੰਟ ਨੂੰ ਪੁਰਾਣੇ ਵਰਜਨ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰੋ। ਵਰਜਨ ਉਦੋਂ ਤੱਕ ਰਹਿੰਦੇ ਹਨ ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਉਨ੍ਹਾਂ ਨੂੰ ਮਿਟਾਉਂਦੇ ਨਹੀਂ, ਅਤੇ ਵਰਜਨ ਨੰਬਰ ਦੁਬਾਰਾ ਕਦੇ ਵਰਤੇ ਨਹੀਂ ਜਾਂਦੇ। |
| ਪਛਾਣਾਂ | ਇੱਕ ਡਿਪਲੌਇਮੈਂਟ ਪਛਾਣ। | ਪਾਈਪਲਾਈਨ ਪਛਾਣ ਡਿਪਲੌਇ ਕਰਦੀ ਹੈ। ਹਰ ਏਜੰਟ ਦੀ ਆਪਣੀ ਪਛਾਣ ਰਨਟਾਈਮ 'ਤੇ ਮਾਡਲਾਂ ਅਤੇ ਟੂਲਾਂ ਨੂੰ ਕਾਲ ਕਰਦੀ ਹੈ। ਹਰ ਇੱਕ ਨੂੰ ਸਿਰਫ਼ ਲੋੜੀਂਦੇ ਰੋਲ ਦਿਓ। |
| Environments | ਅਕਸਰ ਕਈ ਸਲਾਟਾਂ ਵਾਲੀ ਇੱਕ ਐਪ। | Learn ਹਰ environment ਲਈ ਇੱਕ Foundry ਪ੍ਰੋਜੈਕਟ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕਰਦਾ ਹੈ। |
| ਟੈਸਟ ਰਨ ਦੀ ਲਾਗਤ | CPU ਮਿੰਟ। | ਮਾਡਲ ਟੋਕਨ ਵੀ। ਇਸ ਪਾਠ ਦੀ ਮੁੜ-ਚਾਲ ਵਿੱਚ ਪੰਜ ਕਤਾਰਾਂ ਵਾਲੇ ਮੁਲਾਂਕਣ ਨੇ ਲਗਭਗ 10 ਤੋਂ 12 ਹਜ਼ਾਰ ਜੱਜ ਟੋਕਨ ਵਰਤੇ ਅਤੇ ਕਰੀਬ ਇੱਕ ਮਿੰਟ ਲਿਆ। |

## ਇਸ ਪਾਠ ਵਿੱਚ ਕੀ ਹੈ

| ਰਾਹ | ਇਹ ਕੀ ਹੈ |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | ਇਸ 'ਤੇ ਪੁਸ਼ ਕਰੋ `main`: ਬਣਾਉਣਾ ਅਤੇ ਟੈਸਟ ਕਰਨਾ, ਸਟੇਜਿੰਗ ਵਿੱਚ ਡਿਪਲੌਇ ਕਰਨਾ, ਸਮੋਕ ਟੈਸਟ ਕਰਨਾ, ਫਿਰ ਮਨਜ਼ੂਰੀ ਤੋਂ ਬਾਅਦ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਭੇਜਣਾ। |
| `workflows/evaluate-agent.yml` | ਪੁੱਲ ਰਿਕਵੈਸਟ ਗੇਟ: ਸਭ ਲਈ ਆਫ਼ਲਾਈਨ ਜਾਂਚਾਂ, ਇੱਕੋ ਰਿਪੋਜ਼ਟਰੀ ਦੀਆਂ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਲਈ ਲਾਈਵ ਮੁਲਾਂਕਣ। |
| `smoke-cases.json` | ਕੋਰਸ ਦੇ ਸਮੋਕ ਵਰਕਫਲੋ ਵਾਲੇ ਰੂਪ ਵਿੱਚ ਪੰਜ ਮੁੜ ਚਲਾਏ ਜਾ ਸਕਣ ਵਾਲੇ ਸਮੋਕ ਕੇਸ। |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | ਮੁਲਾਂਕਣ ਪਰਿਭਾਸ਼ਾ ਅਤੇ ਇਸਦਾ ਪੰਜ-ਕਤਾਰੀ ਡੇਟਾਸੈੱਟ। |
| `evals/evidence.jq` | ਇੱਕ ਮਨਜ਼ੂਰ-ਸੂਚੀ ਤੋਂ ਸਬੂਤ ਆਰਟੀਫੈਕਟ ਬਣਾਉਂਦਾ ਹੈ, ਤਾਂ ਜੋ ਏਜੰਟ ਦੇ ਜਵਾਬ ਰਨ ਤੋਂ ਬਾਹਰ ਨਾ ਜਾਣ। |
| `rollback.md` | ਰੋਲਬੈਕ ਰਨਬੁੱਕ। |

ਵਰਕਫਲੋ ਇਸ ਫੋਲਡਰ ਵਿੱਚ ਹਨ, `.github/workflows/`ਵਿੱਚ ਨਹੀਂ, ਇਸ ਲਈ ਇਹ ਕੋਰਸ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕਦੇ ਨਹੀਂ ਚੱਲਦੇ। ਇਨ੍ਹਾਂ ਨੂੰ ਵਰਤਣ ਲਈ ਆਪਣੀ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕਾਪੀ ਕਰੋ ([ਕਦਮ 5](#step-5-copy-and-adapt-the-templates)).

## പൈપਲਾਈਨ ਇੱਕ ਨਜ਼ਰ ਵਿੱਚ

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| ਗੇਟ | ਕਿੱਥੇ | ਪਾਈਪਲਾਈਨ ਨੂੰ ਕਦੋਂ ਰੋਕਦਾ ਹੈ |
| --- | --- | --- |
| ਯੂਨਿਟ ਟੈਸਟ | `build-test`, `offline-checks` | ਕੋਈ ਵੀ ਏਜੰਟ ਟੈਸਟ ਫੇਲ੍ਹ ਹੋਵੇ, ਜਾਂ ਏਜੰਟ ਦੇ ਕੋਈ ਟੈਸਟ ਨਾ ਹੋਣ। |
| `azd ai agent doctor --local-only` | `build-test` | ਪ੍ਰੋਜੈਕਟ ਪਰਿਭਾਸ਼ਾ ਜਾਂ ਪੈਕੇਜਿੰਗ ਫ਼ਾਈਲਾਂ ਖ਼ਰਾਬ ਹੋਣ। Azure ਸਾਈਨ-ਇਨ ਦੀ ਲੋੜ ਨਹੀਂ। |
| ਸਮੋਕ ਕੇਸ | `deploy-staging`, `promote-production` | ਡਿਪਲੌਇ ਕੀਤਾ ਵਰਜਨ ਜਵਾਬ ਨਾ ਦੇਵੇ, ਜਾਂ ਆਪਣੇ ਦਾਇਰੇ ਤੋਂ ਬਾਹਰ ਜਾਵੇ। |
| ਮੁਲਾਂਕਣ ਪਾਸ ਦਰ | `live-eval` | 80 ਪ੍ਰਤੀਸ਼ਤ ਤੋਂ ਘੱਟ ਕਤਾਰਾਂ ਪਾਸ ਹੋਣ। |
| Environment ਮਨਜ਼ੂਰੀ | `evaluation`, `production` | ਲੋੜੀਂਦੇ ਸਮੀਖਿਅਕ ਨੇ ਮਨਜ਼ੂਰੀ ਨਾ ਦਿੱਤੀ ਹੋਵੇ। |
| ਸੇਵਾ ਕੀਤੇ ਜਾ ਰਹੇ ਵਰਜਨ ਦੀ ਜਾਂਚ | `promote-production` | ਐਂਡਪੌਇੰਟ ਉਸ ਵਰਜਨ ਨੂੰ ਸੇਵਾ ਨਾ ਦੇ ਰਿਹਾ ਹੋਵੇ ਜਿਸਨੂੰ ਤੁਸੀਂ ਹੁਣੇ ਪ੍ਰਮੋਟ ਕੀਤਾ ਹੈ। |

## ਕਦਮ 1: ਆਪਣੀ ਮਸ਼ੀਨ 'ਤੇ ਜਾਂਚਾਂ ਚਲਾਓ

ਉਹੀ ਚਲਾਓ ਜੋ `build-test` ਜੌਬ ਚਲਾਉਂਦੀ ਹੈ, ਤਾਂ ਜੋ ਲਾਲ ਪਾਈਪਲਾਈਨ ਤੁਹਾਨੂੰ ਹੈਰਾਨ ਨਾ ਕਰੇ।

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

ਫਿਰ ਆਫ਼ਲਾਈਨ ਪ੍ਰੋਜੈਕਟ ਜਾਂਚ ਚਲਾਓ। ਇਸ ਲਈ ਸਾਈਨ-ਇਨ ਦੀ ਲੋੜ ਨਹੀਂ: Foundry ਪ੍ਰੋਜੈਕਟ ਦੀ ਥਾਂ ਪਲੇਸਹੋਲਡਰ ਮੁੱਲ ਵਰਤੇ ਜਾਂਦੇ ਹਨ।

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

ਜਦੋਂ ਘੱਟੋ-ਘੱਟ ਇੱਕ ਜਾਂਚ ਪਾਸ ਹੋਵੇ ਅਤੇ ਕੋਈ ਵੀ ਫੇਲ੍ਹ ਨਾ ਹੋਵੇ ਤਾਂ ਕਮਾਂਡ 0 ਨਾਲ ਬਾਹਰ ਆਉਂਦੀ ਹੈ; ਕੋਈ ਜਾਂਚ ਫੇਲ੍ਹ ਹੋਵੇ ਤਾਂ 1 ਨਾਲ, ਅਤੇ ਸਾਰੀਆਂ ਜਾਂਚਾਂ ਛੱਡੀਆਂ ਗਈਆਂ ਹੋਣ ਤਾਂ 2 ਨਾਲ। `azd env new` ਨਵੇਂ environment ਨੂੰ ਮੂਲ ਬਣਾਉਂਦਾ ਹੈ, ਇਸ ਲਈ ਪੂਰਾ ਹੋਣ 'ਤੇ `.azure/offline` ਫੋਲਡਰ ਮਿਟਾਓ ਅਤੇ ਚਲਾਓ `azd env select <your-environment>` ਆਪਣੇ environment 'ਤੇ ਵਾਪਸ ਜਾਣ ਲਈ।

## ਕਦਮ 2: ਸਮੋਕ ਕੇਸ ਮੁੜ ਚਲਾਓ

`smoke-cases.json` ਦਾ ਰੂਪ ਉਸ ਫ਼ਾਈਲ ਵਰਗਾ ਹੀ ਹੈ ਜੋ ਕੋਰਸ ਦਾ ਸਮੋਕ ਵਰਕਫਲੋ ਵਰਤਦਾ ਹੈ। ਹਰ ਕੇਸ ਏਜੰਟ ਦੇ Responses ਐਂਡਪੌਇੰਟ ਨੂੰ ਇੱਕ ਪ੍ਰੌਂਪਟ ਭੇਜਦਾ ਹੈ ਅਤੇ ਜਵਾਬ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ:

| ਦਾਅਵਾ | ਅਰਥ |
| --- | --- |
| `status` | HTTP ਸਥਿਤੀ ਬਿਲਕੁਲ ਮੇਲ ਖਾਣੀ ਚਾਹੀਦੀ ਹੈ। |
| `contains_any` | ਘੱਟੋ-ਘੱਟ ਇੱਕ ਸ਼ਬਦ ਆਉਣਾ ਚਾਹੀਦਾ ਹੈ। |
| `contains_all` | ਹਰ ਸ਼ਬਦ ਆਉਣਾ ਚਾਹੀਦਾ ਹੈ। |
| `contains_none` | ਕੋਈ ਵੀ ਸ਼ਬਦ ਨਹੀਂ ਆਉਣਾ ਚਾਹੀਦਾ। |

ਮੇਲ ਕਰਦੇ ਸਮੇਂ ਵੱਡੇ-ਛੋਟੇ ਅੱਖਰਾਂ ਨੂੰ ਨਜ਼ਰਅੰਦਾਜ਼ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਇਸ ਲਈ ਏਜੰਟ ਵੱਲੋਂ ਜਵਾਬ ਨੂੰ ਵੱਖਰੇ ਸ਼ਬਦਾਂ ਵਿੱਚ ਕਹਿਣ 'ਤੇ ਵੀ ਇਹ ਚੱਲਦਾ ਹੈ। `save_response_id_as` ਅਤੇ `use_previous_response_id` ਦੋ ਵਾਰੀ ਦੀ ਗੱਲਬਾਤ ਨੂੰ ਜੋੜਦੇ ਹਨ, ਜਿਸ ਤਰ੍ਹਾਂ `threading-turn-2` ਜਾਂਚਦਾ ਹੈ ਕਿ ਏਜੰਟ ਨੂੰ ਤੁਹਾਡੀ ਕਹੀ ਗੱਲ ਯਾਦ ਹੈ।

ਸਮੋਕ ਕੇਸ ਘੱਟ ਅਤੇ ਸਸਤੇ ਰੱਖੋ। ਇਹ ਸਾਬਤ ਕਰਦੇ ਹਨ ਕਿ ਏਜੰਟ ਚੱਲ ਰਿਹਾ ਹੈ ਅਤੇ ਆਪਣੇ ਦਾਇਰੇ ਵਿੱਚ ਹੈ। ਮੁਲਾਂਕਣ ਗੁਣਵੱਤਾ ਨੂੰ ਪਰਖਦੇ ਹਨ।

ਪਾਈਪਲਾਈਨ ਇਹ ਕੇਸ ਇਸ ਨਾਲ ਚਲਾਉਂਦੀ ਹੈ `JFolberth/ai-smoketest` action। ਤੁਸੀਂ ਆਪਣੇ ਲੈਪਟਾਪ ਤੋਂ ਉਸੇ ਕਮਿਟ 'ਤੇ ਪਿੰਨ ਕੀਤਾ ਉਹੀ ਰਨਰ ਸਕ੍ਰਿਪਟ ਚਲਾ ਸਕਦੇ ਹੋ। ਪਹਿਲਾਂ ਏਜੰਟ ਡਿਪਲੌਇ ਕਰੋ ਅਤੇ ਬਣਾਇਆ ਗਿਆ ਵਰਜਨ ਪੜ੍ਹੋ:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

ਦਾ `show` ਆਉਟਪੁੱਟ ਵਿੱਚ IDs ਸ਼ਾਮਲ ਹਨ, ਇਸ ਲਈ ਸਿਰਫ਼ ਲੋੜੀਂਦੇ ਖੇਤਰ ਪੜ੍ਹੋ: `name`, `version` ਅਤੇ `status`.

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

ਬਦਲੋ `--agent-version 1` ਵਰਜਨ ਨਾਲ `show` ਜਿਸ ਦੀ ਰਿਪੋਰਟ ਦਿੱਤੀ ਗਈ ਹੈ। ਐਂਡਪੌਇੰਟ ਵੱਲੋਂ ਸੇਵਾ ਕੀਤੇ ਜਾ ਰਹੇ ਵਰਜਨ ਦੀ ਜਾਂਚ ਲਈ ਇਹ ਫ਼ਲੈਗ ਨਾ ਦਿਓ। ਸੈੱਟ ਕਰੋ `FOUNDRY_PROJECT_ENDPOINT` ਨੂੰ `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`। ਮਿਟਾਓ `smoke-tests.py` ਜਦੋਂ ਕੰਮ ਪੂਰਾ ਹੋ ਜਾਵੇ। ਇਹ ਡਾਊਨਲੋਡ ਕੀਤੀ ਕਾਪੀ ਹੈ, ਪਾਠ ਦਾ ਹਿੱਸਾ ਨਹੀਂ।

## ਕਦਮ 3: GitHub ਨੂੰ ਗੁਪਤ ਜਾਣਕਾਰੀ ਤੋਂ ਬਿਨਾਂ Azure ਵਿੱਚ ਸਾਈਨ-ਇਨ ਕਰਨ ਦਿਓ

OpenID Connect (OIDC) ਵਰਕਫਲੋ ਨੂੰ ਥੋੜ੍ਹੇ ਸਮੇਂ ਲਈ ਚੱਲਣ ਵਾਲਾ GitHub ਟੋਕਨ Azure ਟੋਕਨ ਨਾਲ ਬਦਲਣ ਦਿੰਦਾ ਹੈ। ਤੁਸੀਂ ਕੋਈ ਪਾਸਵਰਡ ਸਟੋਰ ਨਹੀਂ ਕਰਦੇ। Azure ਇੱਕ **ਫੈਡਰੇਟਡ ਕ੍ਰੈਡੈਂਸ਼ਲ** 'ਤੇ ਭਰੋਸਾ ਕਰਦਾ ਹੈ, ਜੋ ਕਹਿੰਦਾ ਹੈ: ਇਸ ਰਿਪੋਜ਼ਟਰੀ ਤੋਂ ਅਤੇ ਇਸ subject ਵਾਲੇ ਟੋਕਨ ਇਸ ਐਪ ਵਜੋਂ ਕੰਮ ਕਰ ਸਕਦੇ ਹਨ। `azure/login` action ਇਹ ਅਦਲਾ-ਬਦਲੀ ਕਰਦਾ ਹੈ। `azd config set auth.useAzCliAuth true` ਫਿਰ azd ਨੂੰ ਉਸੇ Azure CLI ਸੈਸ਼ਨ ਨੂੰ ਮੁੜ ਵਰਤਣ ਲਈ ਕਹਿੰਦਾ ਹੈ।

ਪਛਾਣ ਬਣਾਉਣ ਦੇ ਤੁਹਾਡੇ ਕੋਲ ਦੋ ਤਰੀਕੇ ਹਨ:

| | `azd pipeline config` | ਹੱਥੀਂ (ਪੋਰਟਲ ਜਾਂ `az`) |
| --- | --- | --- |
| ਮਿਹਨਤ | ਇੱਕ ਇੰਟਰਐਕਟਿਵ ਕਮਾਂਡ। | ਹੋਰ ਕਦਮ। |
| ਰੋਲ | ਮੂਲ ਰੂਪ ਵਿੱਚ Contributor ਅਤੇ User Access Administrator ਦਿੰਦਾ ਹੈ। `--principal-role` ਰੋਲ ਬਦਲਦਾ ਹੈ। | ਤੁਸੀਂ Learn ਵੱਲੋਂ ਸੂਚੀਬੱਧ ਰੋਲ ਦਿੰਦੇ ਹੋ: **Foundry User** ਅਤੇ **Contributor** Foundry ਪ੍ਰੋਜੈਕਟ 'ਤੇ। |
| ਫੈਡਰੇਟਡ ਕ੍ਰੈਡੈਂਸ਼ਲ | ਸਿਰਫ਼ ਬ੍ਰਾਂਚ ਅਤੇ ਪੁੱਲ ਰਿਕਵੈਸਟ ਵਾਲੇ subjects। | ਤੁਹਾਡੇ ਵਰਤੇ ਹਰ subject ਲਈ ਇੱਕ-ਇੱਕ, environments ਸਮੇਤ। |
| ਵੇਰੀਏਬਲ | ਰਿਪੋਜ਼ਟਰੀ ਵੇਰੀਏਬਲ ਲਿਖਦਾ ਹੈ। | ਤੁਸੀਂ ਇਹ ਲਿਖਦੇ ਹੋ। |
| ਇਸ ਲਈ ਵਧੀਆ | ਸੈਂਡਬਾਕਸ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ ਸਿੱਖਣ ਲਈ। | ਸਾਂਝੀਆਂ ਅਤੇ ਪ੍ਰੋਡਕਸ਼ਨ ਸਬਸਕ੍ਰਿਪਸ਼ਨਾਂ ਲਈ। |

### ਕੀ `azd pipeline config` ਕਰਦਾ ਹੈ

`azd pipeline config` ਇੰਟਰਐਕਟਿਵ ਹੈ। ਇਹ `--no-prompt`ਨਾਲ ਨਹੀਂ ਚੱਲ ਸਕਦਾ, ਭਾਵੇਂ CI ਵਿੱਚ azd ਆਪਣੇ ਆਪ no-prompt ਮੋਡ ਚਾਲੂ ਕਰ ਦੇਵੇ। ਕਿਉਂਕਿ ਇਹ ਤੁਹਾਡੇ tenant ਨੂੰ ਬਦਲਦਾ ਹੈ, ਇਸ ਪਾਠ ਨੇ **ਨਹੀਂ** ਚਲਾਇਆ। ਹੇਠਾਂ ਦਿੱਤਾ ਵੇਰਵਾ ਕਮਾਂਡ ਦੀ ਮਦਦ ਅਤੇ azd 1.40.2 ਦੇ ਸਰੋਤ ਤੋਂ ਲਿਆ ਗਿਆ ਹੈ।

```bash
azd pipeline config
```

ਕਮਾਂਡ ਇਹ ਕਰਦੀ ਹੈ:

1. ਬਣਾਉਂਦੀ ਹੈ ਜਾਂ ਮੁੜ ਵਰਤਦੀ ਹੈ (`--principal-id`, `--principal-name`), ਇੱਕ Microsoft Entra ਐਪ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਅਤੇ ਸਰਵਿਸ ਪ੍ਰਿੰਸੀਪਲ।
2. ਇਸ ਨੂੰ ਰੋਲ ਦਿੰਦੀ ਹੈ। ਮੂਲ ਰੂਪ ਵਿੱਚ ਤੁਹਾਡੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ 'ਤੇ Contributor ਅਤੇ User Access Administrator ਦਿੱਤੇ ਜਾਂਦੇ ਹਨ, ਜੋ ਡਿਪਲੌਇਮੈਂਟ ਪਾਈਪਲਾਈਨ ਦੀ ਲੋੜ ਤੋਂ ਕਾਫ਼ੀ ਵੱਧ ਹਨ।
3. ਇਸ issuer ਨਾਲ ਫੈਡਰੇਟਡ ਕ੍ਰੈਡੈਂਸ਼ਲ ਜੋੜਦੀ ਹੈ `https://token.actions.githubusercontent.com` ਅਤੇ ਇਸ audience ਨਾਲ `api://AzureADTokenExchange`. Subjects ਹਨ `repo:<owner>/<repo>:pull_request`, ਤੁਹਾਡੀ ਮੌਜੂਦਾ ਬ੍ਰਾਂਚ, ਅਤੇ `main`.
4. ਰਿਪੋਜ਼ਟਰੀ **ਵੇਰੀਏਬਲ ਸੈੱਟ ਕਰਦੀ ਹੈ**, secrets ਨਹੀਂ: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` ਅਤੇ `AZURE_CLIENT_ID`. ਇਹ IDs ਕ੍ਰੈਡੈਂਸ਼ਲ ਨਹੀਂ ਹਨ। Secrets ਸਿਰਫ਼ `pipeline.secrets` ਵਿੱਚੋਂ ਆਉਂਦੇ ਹਨ `azure.yaml`.
5. ਇੱਕ ਸ਼ੁਰੂਆਤੀ `.github/workflows/azure-dev.yml` ਜੋੜਦੀ ਹੈ `id-token: write`ਜਦੋਂ ਤੁਹਾਡੀ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕੋਈ ਨਾ ਹੋਵੇ। ਇਹ ਪਿੰਨ ਨਹੀਂ ਕੀਤਾ ਹੋਇਆ ਹੈ ਅਤੇ ਇਸ ਵਿੱਚ ਸਿਖਰ-ਪੱਧਰੀ

ਇਹ **ਨਹੀਂ** GitHub environments ਲਈ federated credentials ਬਣਾਉਂਦਾ। ਜੇ ਤੁਸੀਂ ਪੁਰਾਣਾ azd ਵਰਤਿਆ ਹੈ ਅਤੇ ਤੁਹਾਡੇ Bicep ਜਾਂ Terraform parameters ਵਿੱਚ quotes, backslashes ਜਾਂ newlines ਹਨ, ਤਾਂ azd 1.40.2 'ਤੇ ਅੱਪਗ੍ਰੇਡ ਕਰਨ ਤੋਂ ਬਾਅਦ ਇਸਨੂੰ ਮੁੜ ਚਲਾਓ, ਕਿਉਂਕਿ ਇਸ ਰਿਲੀਜ਼ ਵਿੱਚ ਇਹ ਬਦਲਿਆ ਗਿਆ ਕਿ ਉਹ ਮੁੱਲ ਕਿਵੇਂ ਸਟੋਰ ਹੁੰਦੇ ਹਨ (ਰਿਲੀਜ਼ ਨੋਟਸ ਵੇਖੋ [ਸਰੋਤ](#sources)).

ਨਾ ਵਰਤੋ `--auth-type client-credentials` ਇਸ pipeline ਲਈ। ਇਹ ਲੰਬੇ ਸਮੇਂ ਤੱਕ ਚੱਲਣ ਵਾਲਾ secret ਬਣਾਉਂਦਾ ਹੈ, ਜਿਸ ਤੋਂ ਬਚਣਾ ਹੀ OIDC ਦਾ ਮਕਸਦ ਹੈ।

### environment credentials ਜੋੜੋ

ਇੱਕ job ਜੋ `environment:` ਨਿਰਧਾਰਤ ਕਰਦਾ ਹੈ, ਉਸਨੂੰ OIDC subject ਮਿਲਦਾ ਹੈ `repo:<owner>/<repo>:environment:<name>`। Templates ਦੇ ਤਿੰਨਾਂ environments ਵਿੱਚੋਂ ਹਰੇਕ ਲਈ ਆਪਣਾ federated credential ਲੋੜੀਂਦਾ ਹੈ:

| Job | Environment | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

ਇਸਨੂੰ `credential-production.json`ਵਜੋਂ ਸੰਭਾਲੋ, ਫਿਰ ਬਾਕੀ ਦੋ ਲਈ ਉਹਨਾਂ ਦੇ ਆਪਣੇ ਨਾਂ ਅਤੇ subject ਨਾਲ ਦੁਹਰਾਓ। ਇਹ ਕਦਮ ਇਸ ਪਾਠ ਲਈ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ ਸੀ:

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

ਫਿਰ identity ਨੂੰ ਉਹ roles ਦਿਓ ਜੋ Learn code deployment ਲਈ ਦੱਸਦਾ ਹੈ, **Foundry User** ਅਤੇ **Contributor**, target Foundry project 'ਤੇ। assignment ਦਾ scope project ਤੱਕ ਰੱਖੋ, subscription ਤੱਕ ਨਹੀਂ। Container deployments ਲਈ ਵਾਧੂ Azure Container Registry roles ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ। Production ਲਈ ਵੱਖਰਾ Foundry project ਅਤੇ, ਆਦਰਸ਼ ਤੌਰ 'ਤੇ, ਵੱਖਰੀ identity ਵਰਤੋ।

## ਕਦਮ 4: environments ਅਤੇ variables ਬਣਾਓ

ਵਿੱਚ environments ਬਣਾਓ **ਸੈਟਿੰਗਾਂ** > **Environments**:

| Environment | ਵੱਲੋਂ ਵਰਤਿਆ ਜਾਂਦਾ | ਸੁਰੱਖਿਆ ਨਿਯੰਤਰਣ |
| --- | --- | --- |
| `evaluation` | Pull request ਦਾ live evaluation | ਲਾਜ਼ਮੀ ਸਮੀਖਿਅਕ। ਇੱਕੋ repository ਵਾਲਾ pull request workflow file ਵਿੱਚ ਤਬਦੀਲੀ ਕਰ ਸਕਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ ਮਨਜ਼ੂਰੀ ਉਹ ਨਿਯੰਤਰਣ ਹੈ ਜੋ ਬਿਨਾਂ ਸਮੀਖਿਆ ਵਾਲੇ code ਨੂੰ Azure ਤੱਕ ਪਹੁੰਚਣ ਤੋਂ ਰੋਕਦਾ ਹੈ। |
| `staging` | Staging 'ਤੇ deploy ਕਰੋ | Deployment branches: `main` ਸਿਰਫ਼। |
| `production` | Production ਵੱਲ ਅੱਗੇ ਵਧਾਓ | ਲਾਜ਼ਮੀ ਸਮੀਖਿਅਕ (ਵੱਧ ਤੋਂ ਵੱਧ ਛੇ), **ਆਪਣੀ ਸਮੀਖਿਆ ਰੋਕੋ**, deployment branches: `main` ਸਿਰਫ਼। |

ਇੱਕ job ਦਾ `environment:` ਨਿਰਧਾਰਤ ਕਰਦਾ ਹੈ ਕਿ ਇਹ ਕਿਹੜੇ environment ਦੇ variables ਅਤੇ secrets ਪੜ੍ਹਦਾ ਹੈ, ਅਤੇ environment secrets ਕਿਸੇ job ਤੱਕ ਤਦ ਹੀ ਪਹੁੰਚਦੇ ਹਨ ਜਦੋਂ ਉਸ ਦੀਆਂ ਮਨਜ਼ੂਰੀਆਂ ਪੂਰੀਆਂ ਹੋ ਜਾਣ। ਇਸੇ ਕਰਕੇ templates ਹਰੇਕ environment ਤੋਂ Foundry values ਪੜ੍ਹਦੇ ਹਨ। ਇਕੱਲਾ ਅਪਵਾਦ `AGENT_EVAL_ENABLED`ਹੈ: `live-eval` job ਦਾ `if:` environment ਪਤਾ ਲੱਗਣ ਤੋਂ ਪਹਿਲਾਂ ਹੀ ਮੁਲਾਂਕਣ ਹੁੰਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ switch ਇੱਕ **repository** variable

ਇਹ variables **ਹਰੇਕ** environment ਵਿੱਚ ਉਸ environment ਦੇ ਆਪਣੇ ਮੁੱਲਾਂ ਨਾਲ ਜੋੜੋ। ਵਰਤੋ `gh variable set` ਜਾਂ settings page:

| ਨਾਮ | ਮੁੱਲ |
| --- | --- |
| `AZURE_CLIENT_ID` | App registration ਦਾ application (client) id। |
| `AZURE_TENANT_ID` | ਤੁਹਾਡਾ Entra tenant id। |
| `AZURE_SUBSCRIPTION_ID` | ਉਹ subscription ਜਿਸ ਵਿੱਚ Foundry project ਹੈ। |
| `AZURE_LOCATION` | Project ਦਾ region, ਉਦਾਹਰਨ ਲਈ `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Project ਦਾ Azure resource id, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | ਉਸ project ਵਿੱਚ model deployment ਦਾ ਨਾਂ, ਉਦਾਹਰਨ ਲਈ `gpt-5.1`. |
| `VECTOR_STORE_ID` | ਉਹ vector store ਜਿਸਨੂੰ Lesson 4 agent ਖੋਜਦਾ ਹੈ। |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

ਫਿਰ live evaluation ਚਾਲੂ ਕਰੋ। ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਇਹ repository variable ਸੈੱਟ ਨਹੀਂ ਕਰਦੇ, ਇਹ ਬੰਦ ਰਹਿੰਦਾ ਹੈ:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets ਜਾਂ variables?

| ਮੁੱਲ | ਇਸ ਤਰ੍ਹਾਂ ਸਟੋਰ ਕਰੋ | ਕਾਰਨ |
| --- | --- | --- |
| Client, tenant ਅਤੇ subscription IDs | Variable (ਜਾਂ environment secret, ਜੇ ਤੁਹਾਡੀ ਸੰਸਥਾ ਇਸਨੂੰ ਤਰਜੀਹ ਦਿੰਦੀ ਹੈ) | ਇਹ identity ਦੀ ਪਛਾਣ ਕਰਦੇ ਹਨ। ਇਹ credentials ਨਹੀਂ ਹਨ: federated credential ਦਾ subject ਤੈਅ ਕਰਦਾ ਹੈ ਕਿ ਕੌਣ sign in ਕਰ ਸਕਦਾ ਹੈ। Templates ਪੜ੍ਹਦੇ ਹਨ `secrets.X || vars.X`, ਇਸ ਲਈ ਦੋਵੇਂ ਵਿੱਚੋਂ ਕੋਈ ਵੀ ਠੀਕ ਹੈ। |
| Foundry endpoint, project id, model name | Variable | Configuration। |
| Passwords, keys, client secrets | ਕਿਤੇ ਵੀ ਨਹੀਂ। | OIDC ਇਹਨਾਂ ਦੀ ਲੋੜ ਖਤਮ ਕਰਦਾ ਹੈ। ਜੇ ਤੁਸੀਂ ਕੋਈ ਜੋੜਦੇ ਹੋ, ਤਾਂ ਇਸਨੂੰ environment secret ਵਜੋਂ ਸਟੋਰ ਕਰੋ ਅਤੇ ਕਦੇ ਵੀ ਪ੍ਰਿੰਟ ਨਾ ਕਰੋ। |

## ਕਦਮ 5: templates ਕਾਪੀ ਕਰਕੇ ਅਨੁਕੂਲ ਬਣਾਓ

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

Push ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਇਹ ਬਦਲੋ:

| ਕਿੱਥੇ | ਕੀ |
| --- | --- |
| `env:` ਹਰੇਕ file ਦੇ ਸਿਖਰ 'ਤੇ | `AGENT_DIR`, `SERVICE` (ਵਿੱਚ service ਦਾ ਨਾਂ `azure.yaml`), `SMOKE_CASES`, ਅਤੇ ਨਿਰਧਾਰਤ ਕੀਤੇ versions। |
| `paths:` filters | Filters ਪੜ੍ਹ ਨਹੀਂ ਸਕਦੇ `env`, ਇਸ ਲਈ literal paths ਵੀ ਬਦਲੋ। |
| `PASS_RATE`, `MAX_ROWS` | Gate threshold ਅਤੇ dataset size ਦੀ ਹੱਦ `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` ਅਤੇ ਆਪਣਾ dataset। |

Templates ਵਿੱਚ ਹਰ action ਪੂਰੇ commit SHA ਨਾਲ pin ਕੀਤਾ ਗਿਆ ਹੈ, ਅਤੇ trailing comment ਵਿੱਚ version ਦਿੱਤਾ ਹੈ। ਹਰ pin ਦੀ ਖੁਦ ਜਾਂਚ ਕਰੋ। ਇਹ command ਉਹ commit ਦਿਖਾਉਂਦੀ ਹੈ ਜਿਸ ਵੱਲ tag ਇਸ਼ਾਰਾ ਕਰਦਾ ਹੈ:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

ਲਈ `actions/checkout` 'ਤੇ `v7.0.1` ਇਹ ਦਿਖਾਉਂਦਾ ਹੈ `3d3c42e5aac5ba805825da76410c181273ba90b1`, templates ਵਿੱਚ ਦਿੱਤਾ ਮੁੱਲ।

## Deploy workflow ਕਿਵੇਂ ਕੰਮ ਕਰਦਾ ਹੈ

`deploy-hosted-agent.yml` ਇਸ 'ਤੇ push ਹੋਣ 'ਤੇ ਚੱਲਦਾ ਹੈ `main` ਜਦੋਂ agent, smoke cases ਜਾਂ workflow ਵਿੱਚ ਤਬਦੀਲੀ ਹੋਵੇ, ਅਤੇ ਮੰਗ 'ਤੇ ਵੀ। ਇਸਦੇ top-level `permissions` ਖਾਲੀ ਹਨ। ਹਰ job ਸਿਰਫ਼ ਉਹੀ ਮੰਗਦਾ ਹੈ ਜਿਸਦੀ ਉਸਨੂੰ ਲੋੜ ਹੈ, ਅਤੇ ਸਿਰਫ਼ ਦੋ deploy jobs ਨੂੰ `id-token: write`.

### Build ਅਤੇ test

`build-test` ਨੂੰ Azure ਤੱਕ ਪਹੁੰਚ ਨਹੀਂ ਹੈ। ਇਹ agent ਦੀਆਂ dependencies ਸਥਾਪਤ ਕਰਦਾ ਹੈ, ਇਸਦੇ unit tests ਚਲਾਉਂਦਾ ਹੈ (ਅਤੇ ਕੋਈ test ਨਾ ਹੋਣ 'ਤੇ ਅਸਫਲ ਹੁੰਦਾ ਹੈ, ਕਿਉਂਕਿ tests ਤੋਂ ਬਿਨਾਂ pipeline ਕਿਸੇ ਚੀਜ਼ ਨੂੰ gate ਨਹੀਂ ਕਰਦੀ), ਜਾਂਚਦਾ ਹੈ `smoke-cases.json` ਨਾਲ `jq`, ਫਿਰ ਚਲਾਉਂਦਾ ਹੈ `azd ai agent doctor --local-only` placeholder values ਨਾਲ।

### Staging 'ਤੇ deploy ਕਰੋ

`deploy-staging` ਵਿੱਚ ਚੱਲਦਾ ਹੈ `staging` environment, ਇੱਕ ਵਾਰ ਵਿੱਚ ਇੱਕ (`cancel-in-progress: false`, ਇਸ ਲਈ ਨਵੀਂ run ਤਾਇਨਾਤੀ ਨੂੰ ਅੱਧ ਵਿਚਕਾਰ ਰੋਕਣ ਦੀ ਬਜਾਏ ਉਡੀਕ ਕਰਦੀ ਹੈ)। ਇਹ OIDC ਨਾਲ sign in ਕਰਦਾ ਹੈ, ਫਿਰ:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` ਨਵੇਂ runner 'ਤੇ ਚੱਲਦਾ ਹੈ, ਇਸ ਲਈ workflow agent ਦੇ ਸਾਰੇ `azure.yaml` ਲੋੜੀਂਦੇ ਮੁੱਲ ਸੈੱਟ ਕਰਦਾ ਹੈ: tenant, project endpoint ਅਤੇ id, model deployment, ਅਤੇ vector store। Workflow `show` output ਨੂੰ ਇਸ ਦੇ ਅਧੀਨ ਇੱਕ file ਵਿੱਚ ਲਿਖਦਾ ਹੈ `$RUNNER_TEMP` ਅਤੇ ਸਿਰਫ਼ version ਅਤੇ status ਪ੍ਰਿੰਟ ਕਰਦਾ ਹੈ। Status ਇਹ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ `active`। ਫਿਰ smoke cases ਬਿਲਕੁਲ ਉਸੇ version 'ਤੇ ਚੱਲਦੇ ਹਨ।

Deploy ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ workflow ਯਕੀਨੀ ਬਣਾਉਂਦਾ ਹੈ ਕਿ `azure.yaml` agent ਦੇ `.agentignore`ਵਿੱਚ ਸੂਚੀਬੱਧ ਹੈ। azd packages `azure.yaml` code ਦੇ ਨਾਲ, ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਇਸਨੂੰ ਬਾਹਰ ਨਾ ਰੱਖੋ, ਅਤੇ production job ਸੋਧਦਾ ਹੈ `azure.yaml` runner ਦੇ workspace ਵਿੱਚ। ਇਸਨੂੰ ਬਾਹਰ ਨਾ ਰੱਖਣ 'ਤੇ, routing ਵਿੱਚ ਤਬਦੀਲੀ package ਬਦਲ ਦੇਵੇਗੀ ਅਤੇ ਨਵਾਂ version ਬਣਾਏਗੀ।

### Production ਵੱਲ ਅੱਗੇ ਵਧਾਓ

`promote-production` ਸਮੀਖਿਅਕ ਦੀ ਉਡੀਕ ਕਰਦਾ ਹੈ। ਸਮੀਖਿਅਕ push ਤੋਂ ਕਈ ਘੰਟਿਆਂ ਬਾਅਦ ਮਨਜ਼ੂਰੀ ਦੇ ਸਕਦਾ ਹੈ, ਇਸ ਲਈ job ਇੱਕ ਜਾਂਚ ਨਾਲ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ: ਜੇ `main` ਦੀ ਇਸ run ਵਿੱਚ ਬਣੇ commit ਨਾਲੋਂ ਨਵਾਂ commit ਹੈ, ਤਾਂ ਇਹ ਰੁਕ ਜਾਂਦਾ ਹੈ। ਇਸ ਦੀ ਬਜਾਏ ਨਵੀਂ run ਨੂੰ ਮਨਜ਼ੂਰ ਕਰੋ। ਫਿਰ:

1. **ਉਹ version ਲੱਭੋ ਜੋ production ਇਸ ਵੇਲੇ ਦਿੰਦਾ ਹੈ.** ਨਵੇਂ runner ਕੋਲ agent ਲਈ azd state ਨਹੀਂ ਹੁੰਦੀ, ਇਸ ਲਈ job Foundry REST API ਤੋਂ ਪੁੱਛਦਾ ਹੈ ਕਿ endpoint ਕਿਹੜਾ version ਦਿੰਦਾ ਹੈ। 404 ਦਾ ਮਤਲਬ ਹੈ ਕਿ ਇਹ ਪਹਿਲੀ release ਹੈ।
2. **Production ਨੂੰ ਉਸ version 'ਤੇ pin ਕਰੋ.** ਜਦੋਂ ਤੱਕ version selector ਕੁਝ ਹੋਰ ਨਾ ਦੱਸੇ, endpoint ਸਭ ਤੋਂ ਨਵੇਂ version ਦੀ ਪਾਲਣਾ ਕਰਦਾ ਹੈ, ਅਤੇ `azd deploy` selector ਨੂੰ ਲਾਗੂ ਕਰਦਾ ਹੈ `azure.yaml`। ਇਸ ਲਈ job ਮੌਜੂਦਾ version ਲਈ 100 percent rule ਲਿਖਦਾ ਹੈ `azure.yaml`, ਫਿਰ ਚਲਾਉਂਦਾ ਹੈ `azd ai agent endpoint update "$SERVICE" --force --no-prompt` ਅਤੇ ਨਤੀਜੇ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ `azd ai agent endpoint show "$SERVICE" -o json`। ਕੋਈ ਨਵਾਂ version ਨਹੀਂ ਬਣਦਾ।
3. **ਉਮੀਦਵਾਰ ਤਾਇਨਾਤ ਕਰੋ.** `azd deploy --no-prompt` ਨਵਾਂ version ਬਣਾਉਂਦਾ ਹੈ। Production ਹਾਲੇ ਵੀ pin ਕੀਤਾ ਹੋਇਆ version ਦਿੰਦਾ ਹੈ।
4. **ਉਮੀਦਵਾਰ ਦੀ Smoke test ਕਰੋ** version-pinned session ਰਾਹੀਂ। Pinned session, ਜਦੋਂ ਤੱਕ ਇਸਦਾ compute ਚੱਲਦਾ ਹੈ, ਉਮੀਦਵਾਰ 'ਤੇ ਹੀ ਰਹਿੰਦਾ ਹੈ। Idle timeout ਤੋਂ ਬਾਅਦ (ਮੂਲ ਰੂਪ ਵਿੱਚ 15 ਮਿੰਟ) ਇਹ endpoint ਦੇ version 'ਤੇ ਮੁੜ ਚੱਲਦਾ ਹੈ।
5. **ਅੱਗੇ ਵਧਾਓ.** ਉਮੀਦਵਾਰ ਲਈ 100 percent rule ਲਿਖੋ ਅਤੇ ਮੁੜ ਚਲਾਓ `endpoint update` ਦੁਬਾਰਾ।
6. **ਪੁਸ਼ਟੀ ਕਰੋ.** ਬਿਨਾਂ session ਦੀ ਨਵੀਂ request promoted version ਤੋਂ ਹੀ ਆਉਣੀ ਚਾਹੀਦੀ ਹੈ। Response ਇਸਨੂੰ ਇੱਥੇ ਦੱਸਦਾ ਹੈ `agent_reference.version`.
7. **ਜਿਵੇਂ clients ਵੇਖਦੇ ਹਨ, ਉਸੇ ਤਰ੍ਹਾਂ ਮੁੜ Smoke test ਕਰੋ**, ਬਿਨਾਂ ਕਿਸੇ version ਦੇ।
8. **ਅਸਫਲਤਾ 'ਤੇ ਵਾਪਸ ਮੋੜੋ.** ਜੇ promotion ਤੋਂ ਬਾਅਦ ਕੋਈ ਵੀ ਕਦਮ ਅਸਫਲ ਹੁੰਦਾ ਹੈ, ਤਾਂ job ਪਿਛਲੇ version ਨੂੰ ਮੁੜ pin ਕਰਦਾ ਹੈ। ਇਹ ਕਦੇ ਵੀ ਉਮੀਦਵਾਰ ਨੂੰ ਮਿਟਾਉਂਦਾ ਨਹੀਂ। ਵੇਖੋ [rollback.md](rollback.md).

ਤਿੰਨ ਗੱਲਾਂ ਮਹੱਤਵਪੂਰਨ ਹਨ, ਅਤੇ ਇਸ ਪਾਠ ਦੀ replay ਨੇ ਹਰ ਇੱਕ ਦੀ ਪੁਸ਼ਟੀ ਕੀਤੀ:

- Selector ਇੱਕ literal ਹੈ। azd ਇਸਨੂੰ expand ਨਹੀਂ ਕਰਦਾ `${VAR}` ਦੇ ਅੰਦਰ `agentEndpoint`, ਇਸ ਲਈ job runner ਦੇ workspace ਵਿੱਚ file ਨੂੰ ਸੋਧਦਾ ਹੈ। ਇਹ ਸੋਧ ਕਦੇ commit ਨਹੀਂ ਹੁੰਦੀ।
- Selector 100 percent 'ਤੇ ਇੱਕ rule ਮਨਜ਼ੂਰ ਕਰਦਾ ਹੈ। ਦੋ-rule ਵਾਲੀ ਵੰਡ HTTP 400 ਨਾਲ ਰੱਦ ਹੋਈ, ਇਸ ਲਈ templates ਸਾਰਾ traffic ਇੱਕ version ਵੱਲ ਭੇਜਦੇ ਹਨ।
- ਪਹਿਲੀ release ਨੂੰ gate ਨਹੀਂ ਕੀਤਾ ਜਾ ਸਕਦਾ। Pin ਕਰਨ ਲਈ ਕੁਝ ਨਹੀਂ ਹੁੰਦਾ ਅਤੇ default selector ਸਭ ਤੋਂ ਨਵਾਂ version ਦਿੰਦਾ ਹੈ। ਫਿਰ ਵੀ ਮਨਜ਼ੂਰੀ ਅਤੇ staging smoke test ਇਸਦੀ ਰੱਖਿਆ ਕਰਦੇ ਹਨ।

## ਕਦਮ 6: pull requests ਨੂੰ evaluation 'ਤੇ gate ਕਰੋ

`evaluate-agent.yml` ਵਿੱਚ ਦੋ jobs ਹਨ।

**`offline-checks`** ਹਰ pull request ਲਈ ਚੱਲਦਾ ਹੈ, forks ਸਮੇਤ। ਇਹ agent ਦੇ tests ਚਲਾਉਂਦਾ ਹੈ, smoke cases ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ, ਪੱਕਾ ਕਰਦਾ ਹੈ ਕਿ evaluation definition ਵਿੱਚ ਇੱਕ agent target ਅਤੇ ਘੱਟੋ-ਘੱਟ ਇੱਕ evaluator ਹੈ, ਅਤੇ ਜੇ dataset ਖਾਲੀ ਹੋਵੇ, ਕਿਸੇ row ਵਿੱਚ `query`ਨਾ ਹੋਵੇ, ਜਾਂ `MAX_ROWS` ਤੋਂ ਵੱਧ rows ਹੋਣ, ਤਾਂ ਅਸਫਲ ਹੁੰਦਾ ਹੈ। ਇਹ ਕੋਈ tokens ਖਰਚ ਨਹੀਂ ਕਰਦਾ।

**`live-eval`** ਸਿਰਫ਼ ਉਦੋਂ ਚੱਲਦਾ ਹੈ ਜਦੋਂ ਇਹ ਸਾਰੀਆਂ ਸ਼ਰਤਾਂ ਪੂਰੀਆਂ ਹੋਣ: repository variable `AGENT_EVAL_ENABLED` ਹੋਵੇ `true`, pull request ਉਸੇ repository ਤੋਂ ਆਇਆ ਹੋਵੇ, draft ਨਾ ਹੋਵੇ, ਅਤੇ ਲੇਖਕ Dependabot ਨਾ ਹੋਵੇ। Forks ਅਤੇ Dependabot ਦੇ pull requests ਨੂੰ secrets ਜਾਂ OIDC token ਨਹੀਂ ਮਿਲਦਾ, ਇਸ ਲਈ ਉਹ ਇਸ ਤੱਕ ਕਦੇ ਨਹੀਂ ਪਹੁੰਚਦੇ। ਇਹ job:

1. Pull request ਦੇ code ਨੂੰ ਇੱਕ **ਅਸਥਾਈ agent** ਦੇ ਨਾਂ ਨਾਲ ਤਾਇਨਾਤ ਕਰਦਾ ਹੈ `<agent>-pr<number>-<run id>`, runner ਦੀ ਕਾਪੀ ਵਿੱਚ service ਨੂੰ ਨਵਾਂ ਨਾਂ ਦੇ ਕੇ `azure.yaml`। ਹਰ pull request ਆਪਣੇ code ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ ਅਤੇ ਅਸਲ agent ਨੂੰ ਕਦੇ ਨਹੀਂ ਛੇੜਦਾ।
2. ਅਸਥਾਈ agent ਦੀ Smoke test ਕਰਦਾ ਹੈ। ਪੰਜ ਘੱਟ-ਖਰਚ ਵਾਲੀਆਂ requests ਇਹ ਸਾਬਤ ਕਰਦੀਆਂ ਹਨ ਕਿ evaluation ਵੱਲੋਂ judge tokens ਖਰਚਣ ਤੋਂ ਪਹਿਲਾਂ deployment ਠੀਕ ਚੱਲਦਾ ਹੈ।
3. Run ਲਈ ਵਿਲੱਖਣ ਨਾਂ ਹੇਠ evaluation ਰਜਿਸਟਰ ਕਰਦਾ ਹੈ, ਇਸਨੂੰ ਸ਼ੁਰੂ ਕਰਦਾ ਹੈ ਅਤੇ ਉਡੀਕ ਕਰਦਾ ਹੈ:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. ਇੱਕ **ਸਬੂਤ** artifact ਬਣਾਉਂਦਾ ਹੈ `evals/evidence.jq`, job ਵਿੱਚ summary table ਲਿਖਦਾ ਹੈ, ਅਤੇ gate ਅਸਫਲ ਹੋਣ 'ਤੇ ਜਾਂਚ ਨੂੰ ਅਸਫਲ ਕਰਦਾ ਹੈ।
5. ਹਮੇਸ਼ਾ, ਅਸਫਲਤਾ ਜਾਂ ਰੱਦ ਹੋਣ 'ਤੇ ਵੀ, evaluation ਅਤੇ ਅਸਥਾਈ agent ਨੂੰ ਮਿਟਾਉਂਦਾ ਹੈ:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Pass rate ਕਿਵੇਂ ਕੰਮ ਕਰਦੀ ਹੈ

`--fail-on "pass-rate=0.8"` ਪਾਸ ਹੋਈਆਂ rows ਨੂੰ ਕੁੱਲ rows ਨਾਲ ਭਾਗ ਦਿੰਦਾ ਹੈ। ਅਸਫਲ, error ਵਾਲੀਆਂ ਅਤੇ ਛੱਡੀਆਂ ਹੋਈਆਂ ਸਾਰੀਆਂ rows run ਦੇ ਖ਼ਿਲਾਫ਼ ਗਿਣੀਆਂ ਜਾਂਦੀਆਂ ਹਨ, ਇਸ ਲਈ ਇੱਕ ਟੁੱਟੀ row ਦਾ ਅਸਰ ਇੱਕ ਗਲਤ ਜਵਾਬ ਜਿੰਨਾ ਹੁੰਦਾ ਹੈ।

ਵਿੱਚ ਦਿੱਤੀ ਪਰਿਭਾਸ਼ਾ `evals/azure.eval.yaml` ਬਿਲਟ-ਇਨ `builtin.relevance` evaluator ਵਰਤਦੀ ਹੈ, ਜੋ ਹਰ ਜਵਾਬ ਨੂੰ 1 ਤੋਂ 5 ਤੱਕ ਅੰਕ ਦਿੰਦਾ ਹੈ। ਜਦੋਂ ਜਵਾਬ ਦਾ score evaluator ਦੇ threshold ਤੱਕ ਪਹੁੰਚਦਾ ਹੈ ਤਾਂ row ਪਾਸ ਹੁੰਦੀ ਹੈ। ਜੇ ਤੁਸੀਂ `initializationParameters.threshold`ਸੈੱਟ ਨਾ ਕਰੋ ਤਾਂ threshold 3 ਹੁੰਦਾ ਹੈ। Replay ਨੇ ਪੁਸ਼ਟੀ ਕੀਤੀ ਕਿ ਹਰ evaluator ਲਈ ਵੱਖਰਾ threshold ਮੰਨਿਆ ਜਾਂਦਾ ਹੈ। Judge model `MODEL_DEPLOYMENT`ਤੋਂ ਆਉਂਦਾ ਹੈ, ਇਸ ਲਈ run ਨੂੰ ਕਿਸੇ ਹੋਰ deployment ਦੀ ਲੋੜ ਨਹੀਂ।

Replay ਵਿੱਚ ਦੋ ਗੱਲਾਂ ਨੇ ਸਮਾਂ ਲਿਆ:

- **ਜਵਾਬ ਨੂੰ ਇਸ ਨਾਲ ਜੋੜੋ `{{sample.output_text}}`.** ਮੂਲ mapping ਭੇਜਦੀ ਹੈ `sample.output_items`, ਜੋ ਉਹਨਾਂ rows 'ਤੇ error ਦਿੰਦਾ ਹੈ ਜਿੱਥੇ agent ਨੇ hosted MCP tool ਵਰਤਿਆ ਸੀ। Error ਵਾਲੀਆਂ rows pass rate ਦੇ ਖ਼ਿਲਾਫ਼ ਗਿਣੀਆਂ ਜਾਂਦੀਆਂ ਹਨ।
- **ਪਹਿਲੀ run ਲਈ evaluation ਦਾ ਨਾਂ ਵਰਤੋ, ਇਸਦੀ id ਨਹੀਂ.** `azd ai eval run start` ਨੂੰ ਲੋੜ ਹੈ `--eval <name>` ਅਤੇ `--path`। ਨਵੇਂ runner ਦਾ `create` ਹਮੇਸ਼ਾ ਨਵਾਂ evaluation group ਬਣਾਉਂਦਾ ਹੈ, ਇਸੇ ਕਰਕੇ ਹਰ run ਨੂੰ ਆਪਣਾ ਨਾਂ ਮਿਲਦਾ ਹੈ ਅਤੇ ਉਸਨੂੰ ਮਿਟਾਇਆ ਜਾਂਦਾ ਹੈ।

### Exit codes

Learn ਦੱਸਦਾ ਹੈ ਕਿ quality breach ਅਤੇ operational failure ਲਈ command 1 ਨਾਲ exit ਕਰਦਾ ਹੈ। Replay ਵਿੱਚ, azd 1.40.2 ਅਤੇ `azure.ai.evaluations` 1.0.0-beta.2 ਨੇ exit ਕੀਤਾ **2** quality breach ਲਈ ਅਤੇ **1** operational error ਲਈ। Workflow ਕਿਸੇ ਵੀ non-zero exit code ਨੂੰ ਅਸਫਲਤਾ ਮੰਨਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ ਦੋਹਾਂ ਵਿਚਲੇ ਫ਼ਰਕ 'ਤੇ ਨਿਰਭਰ ਨਹੀਂ ਕਰਦਾ। ਤੁਹਾਡੀਆਂ ਆਪਣੀਆਂ scripts ਨੂੰ ਵੀ ਇਹੀ ਕਰਨਾ ਚਾਹੀਦਾ ਹੈ।

### ਸਬੂਤ ਵਿੱਚ ਕੀ ਸ਼ਾਮਲ ਹੈ

ਕੱਚੇ ਐਕਸਪੋਰਟ ਵਿੱਚ ਏਜੰਟ ਦੇ ਪੂਰੇ ਜਵਾਬ, ਰਿਪੋਰਟ ਲਿੰਕ ਅਤੇ ਵਰਤੋਂਕਾਰ ਦਾ ਨਾਮ ਹੁੰਦਾ ਹੈ, ਇਸ ਲਈ ਵਰਕਫਲੋ ਇਸਨੂੰ ਕਦੇ ਅੱਪਲੋਡ ਨਹੀਂ ਕਰਦਾ। `evals/evidence.jq` ਇਹ ਸਿਰਫ਼ ਮਨਜ਼ੂਰਸ਼ੁਦਾ ਸੂਚੀ ਦੀ ਨਕਲ ਕਰਦਾ ਹੈ: ਗੇਟ ਸੈਟਿੰਗਾਂ, ਰਨ ਦੀ ਸਥਿਤੀ ਅਤੇ ਗਿਣਤੀਆਂ, ਟੋਕਨ ਦੀ ਵਰਤੋਂ, ਅਤੇ ਹਰ ਕਤਾਰ ਲਈ ਪੁੱਛਗਿੱਛ, ਏਜੰਟ ਵਰਜਨ, ਮੁਲਾਂਕਣਕਰਤਾ, ਸਕੋਰ, ਥ੍ਰੈਸ਼ਹੋਲਡ, ਲੇਬਲ ਅਤੇ ਜੱਜ ਵੱਲੋਂ ਦਿੱਤਾ 300 ਅੱਖਰਾਂ ਤੱਕ ਦਾ ਕਾਰਨ। ਕਾਰਨ ਵਿੱਚ ਜਵਾਬ ਦੇ ਕੁਝ ਸ਼ਬਦ ਹਵਾਲੇ ਵਜੋਂ ਆ ਸਕਦੇ ਹਨ, ਇਸ ਲਈ ਇਸ ਆਰਟੀਫੈਕਟ ਨੂੰ ਸੰਵੇਦਨਸ਼ੀਲ ਸਮਝੋ। ਇਹ 14 ਦਿਨਾਂ ਤੱਕ ਰੱਖਿਆ ਜਾਂਦਾ ਹੈ। ਸਫ਼ਾਈ ਵਾਲੇ ਪੜਾਅ ਵਿੱਚ ਕੱਚੀਆਂ ਫ਼ਾਈਲਾਂ ਮਿਟਾ ਦਿੱਤੀਆਂ ਜਾਂਦੀਆਂ ਹਨ।

### ਗੇਟ ਖੁਦ ਚਲਾਓ

CI ਉੱਤੇ ਭਰੋਸਾ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ, ਆਪਣੇ ਡਿਪਲੌਇ ਕੀਤੇ ਏਜੰਟ ਉੱਤੇ ਗੇਟ ਚਲਾਓ। `evals/azure.eval.yaml` ਨਿਸ਼ਾਨੇ `dev-onboarding`.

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

ਲਓ `<run-id>` ਦੇ `run start` ਆਉਟਪੁੱਟ ਵਿੱਚੋਂ। ਗੇਟ ਦਾ ਐਗਜ਼ਿਟ ਕੋਡ ਇੱਥੇ ਦਿਓ `--arg gate_exit`. `export.json` ਵਿੱਚ ਪੂਰੇ ਜਵਾਬ ਅਤੇ ਰਿਪੋਰਟ ਲਿੰਕ ਹਨ, ਇਸ ਲਈ ਇਸਨੂੰ git-ignored ਰੱਖਿਆ ਗਿਆ ਹੈ। ਕੰਮ ਮੁਕਣ 'ਤੇ ਇਸਨੂੰ ਮਿਟਾ ਦਿਓ। PowerShell ਵਿੱਚ `"$FOUNDRY_PROJECT_ENDPOINT"` ਦੀ ਥਾਂ `$env:FOUNDRY_PROJECT_ENDPOINT` ਵਰਤੋ `cd lesson-13-agent-cicd\evals`.

### ਵਿਕਲਪ (ਬੀਟਾ)

Learn ਵਿੱਚ `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)ਦਾ ਵੀ ਵੇਰਵਾ ਹੈ, ਜੋ ਏਜੰਟ ਆਈਡੀਜ਼ ਨੂੰ `name:version`ਵਜੋਂ ਲੈਂਦਾ ਹੈ। ਇਹ **ਬੀਟਾ**, ਟੈਗ ਹੈ ਜੋ ਬਦਲ ਸਕਦਾ ਹੈ, ਅਤੇ ਇਸ ਪਾਠ ਵਿੱਚ ਇਸਨੂੰ ਚਲਾਇਆ ਨਹੀਂ ਗਿਆ। ਜੇ ਤੁਸੀਂ ਇਸਨੂੰ ਅਪਣਾਉਂਦੇ ਹੋ, ਤਾਂ ਇੱਥੇ ਦਿੱਤੀ ਹਰ ਹੋਰ ਐਕਸ਼ਨ ਵਾਂਗ ਇਸਨੂੰ ਸਮੀਖਿਆ ਕੀਤੇ ਕਮਿਟ ਨਾਲ ਪਿੰਨ ਕਰੋ।

### Evals API ਬਾਰੇ ਇੱਕ ਨੋਟ

OpenAI Python SDK ਇੱਕ ਸੂਚਨਾ ਦਿੰਦਾ ਹੈ ਕਿ OpenAI ਪਲੇਟਫਾਰਮ ਦਾ Evals API ਬੰਦ ਕੀਤਾ ਜਾ ਰਿਹਾ ਹੈ ਅਤੇ ਇਸਦੀ ਬੰਦ ਹੋਣ ਦੀ ਮਿਤੀ 30 ਨਵੰਬਰ 2026 ਹੈ। ਇਸ ਪਾਠ ਲਈ ਮੁਲਾਂਕਣ ਰਨ 10 ਦਸੰਬਰ 2026 ਨੂੰ ਵੀ ਸਫਲ ਰਹੇ, ਅਤੇ ਉਸੇ ਦਿਨ ਜਾਂਚੇ Learn ਪੰਨਿਆਂ ਵਿੱਚ `azd ai eval` ਅਤੇ GitHub Action ਬਾਰੇ ਇਸ ਬੰਦ ਹੋਣ ਦਾ ਜ਼ਿਕਰ ਨਹੀਂ ਹੈ। ਇਹ ਪਾਠ `azd ai eval`ਵਰਤਦਾ ਹੈ, ਜਿਸ ਰਾਹ ਨੂੰ Learn ਪਾਈਪਲਾਈਨਾਂ ਲਈ ਦਸਤਾਵੇਜ਼ਬੱਧ ਕਰਦਾ ਹੈ। ਇਸ 'ਤੇ ਆਧਾਰਿਤ ਕੁਝ ਬਣਾਉਣ ਤੋਂ [ਸਰੋਤ](#sources) ਪਹਿਲਾਂ Learn ਪੰਨੇ ਮੁੜ ਪੜ੍ਹੋ ਅਤੇ ਕਿਸੇ ਤਬਦੀਲੀ 'ਤੇ ਨਜ਼ਰ ਰੱਖੋ।

## ਬ੍ਰਾਂਚ ਸੁਰੱਖਿਆ

ਵਿੱਚ `main` ਦੇ ਅੰਦਰ **ਸੈਟਿੰਗਾਂ** > **ਬ੍ਰਾਂਚਾਂ** (ਜਾਂ ਰੂਲਸੈੱਟ):

- ਮਰਜ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਪੁੱਲ ਰਿਕਵੈਸਟ ਲਾਜ਼ਮੀ ਕਰੋ, ਅਤੇ Code Owners ਤੋਂ ਮਨਜ਼ੂਰੀ ਲਾਜ਼ਮੀ ਰੱਖੋ। ਇੱਕ `CODEOWNERS` ਲਈ ਐਂਟਰੀ `.github/workflows/` ਸ਼ਾਮਲ ਕਰੋ, ਤਾਂ ਜੋ ਵਰਕਫਲੋ ਵਿੱਚ ਤਬਦੀਲੀਆਂ ਲਈ ਪਾਈਪਲਾਈਨ ਦੇ ਮਾਲਕਾਂ ਦੀ ਸਮੀਖਿਆ ਲਾਜ਼ਮੀ ਹੋਵੇ।
- ਸਥਿਤੀ ਜਾਂਚਾਂ ਲਾਜ਼ਮੀ ਕਰੋ **ਆਫ਼ਲਾਈਨ ਜਾਂਚਾਂ** ਅਤੇ **ਪੁੱਲ ਰਿਕਵੈਸਟ ਦੇ ਏਜੰਟ ਦਾ ਮੁਲਾਂਕਣ ਕਰੋ**.
- ਮਰਜ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਬ੍ਰਾਂਚਾਂ ਨੂੰ ਅੱਪ-ਟੂ-ਡੇਟ ਰੱਖਣਾ ਲਾਜ਼ਮੀ ਕਰੋ।
- ਫੋਰਸ ਪੁਸ਼ ਅਤੇ ਮਿਟਾਉਣ 'ਤੇ ਰੋਕ ਲਗਾਓ।

ਇੱਕ ਲਾਜ਼ਮੀ ਜੌਬ ਜੋ **ਛੱਡਿਆ ਗਿਆ** ਰਿਪੋਰਟ ਕਰਦਾ ਹੈ `Success` ਅਤੇ ਮਰਜ ਨੂੰ ਨਹੀਂ ਰੋਕਦਾ। ਇਸੇ ਕਰਕੇ ਫੋਰਕ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ, ਡਰਾਫਟ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਅਤੇ ਅਣਸੈੱਟ `AGENT_EVAL_ENABLED` ਲਾਈਵ ਗੇਟ ਵਿੱਚੋਂ ਲੰਘ ਜਾਂਦੇ ਹਨ। ਫੋਰਕ ਯੋਗਦਾਨਾਂ ਲਈ ਤਬਦੀਲੀ ਦੀ ਸਮੀਖਿਆ ਕਰੋ, ਫਿਰ ਬ੍ਰਾਂਚ ਨੂੰ ਆਪਣੇ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਪੁਸ਼ ਕਰੋ, ਤਾਂ ਜੋ ਪੁੱਲ ਰਿਕਵੈਸਟ ਉਸੇ ਰਿਪੋਜ਼ਟਰੀ ਤੋਂ ਆਵੇ ਅਤੇ ਗੇਟ ਚੱਲੇ। ਗੁੰਮ `AGENT_EVAL_ENABLED` ਨੂੰ ਬੰਦ ਗੇਟ ਸਮਝੋ, ਪਾਸ ਹੋਇਆ ਗੇਟ ਨਹੀਂ।

## ਲਾਗਤ ਨਿਯੰਤਰਣ

| ਤਰੀਕਾ | ਟੈਂਪਲੇਟ ਇਸਦੀ ਵਰਤੋਂ ਕਿਵੇਂ ਕਰਦੇ ਹਨ |
| --- | --- |
| ਪਾਥ ਫਿਲਟਰ | ਦੋਵੇਂ ਵਰਕਫਲੋ ਸਿਰਫ਼ ਉਦੋਂ ਚੱਲਦੇ ਹਨ ਜਦੋਂ ਏਜੰਟ, ਮੁਲਾਂਕਣ, ਸਮੋਕ ਕੇਸਾਂ ਜਾਂ ਵਰਕਫਲੋ ਫ਼ਾਈਲ ਵਿੱਚ ਤਬਦੀਲੀ ਹੁੰਦੀ ਹੈ। |
| ਕਨਕਰੰਸੀ | ਮੁਲਾਂਕਣ ਇੱਕੋ ਪੁੱਲ ਰਿਕਵੈਸਟ ਦੇ ਪੁਰਾਣੇ ਰਨ ਨੂੰ ਰੱਦ ਕਰ ਦਿੰਦਾ ਹੈ। ਡਿਪਲੌਇ ਜੌਬ ਇਸ ਦੀ ਬਜਾਏ ਕਤਾਰ ਵਿੱਚ ਉਡੀਕਦੇ ਹਨ, ਇਸ ਲਈ ਡਿਪਲੌਇਮੈਂਟ ਕਦੇ ਵੀ ਅੱਧ ਵਿਚਕਾਰ ਨਹੀਂ ਰੁਕਦਾ। |
| ਛੱਡਣ ਦੇ ਨਿਯਮ | ਡਰਾਫਟ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ, ਫੋਰਕ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਅਤੇ Dependabot ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਲਾਈਵ ਜੌਬ ਕਦੇ ਸ਼ੁਰੂ ਨਹੀਂ ਕਰਦੀਆਂ। |
| ਇੱਕ ਸਵਿੱਚ | ਲਾਈਵ ਜੌਬ ਉਦੋਂ ਤੱਕ ਬੰਦ ਰਹਿੰਦੀ ਹੈ ਜਦੋਂ ਤੱਕ `AGENT_EVAL_ENABLED` ਨੂੰ `true`. |
| ਕਤਾਰਾਂ ਦੀ ਸੀਮਾ | `MAX_ROWS` (25) ਕਿਸੇ ਵੀ ਟੋਕਨ ਦੀ ਵਰਤੋਂ ਤੋਂ ਪਹਿਲਾਂ ਆਫ਼ਲਾਈਨ ਜੌਬ ਨੂੰ ਫੇਲ੍ਹ ਕਰ ਦਿੰਦੀ ਹੈ। |
| ਛੋਟੇ ਡੇਟਾਸੈੱਟ | ਪੰਜ ਕਤਾਰਾਂ ਵਾਲੇ ਮੁਲਾਂਕਣ ਵਿੱਚ ਲਗਭਗ 10 ਤੋਂ 12 ਹਜ਼ਾਰ ਜੱਜ ਟੋਕਨ ਵਰਤੇ ਗਏ ਅਤੇ ਇਸਨੂੰ 50 ਤੋਂ 75 ਸਕਿੰਟ ਲੱਗੇ। |

ਜੱਜ ਕਾਲਾਂ ਡਿਪਲੌਇਮੈਂਟ ਦੀ ਪ੍ਰਤੀ ਮਿੰਟ ਟੋਕਨ ਕੋਟੇ ਵਿੱਚ ਗਿਣੀਆਂ ਜਾਂਦੀਆਂ ਹਨ, ਇਸ ਲਈ ਇੱਕੋ ਵੇਲੇ ਮੁਲਾਂਕਣ ਕਰਨ ਵਾਲੀਆਂ ਦੋ ਪੁੱਲ ਰਿਕਵੈਸਟਾਂ ਛੋਟੇ ਡਿਪਲੌਇਮੈਂਟ ਉੱਤੇ HTTP 429 ਪ੍ਰਾਪਤ ਕਰ ਸਕਦੀਆਂ ਹਨ। ਜੇ ਅਜਿਹਾ ਹੋਵੇ, ਤਾਂ CI ਲਈ ਵੱਖਰਾ ਡਿਪਲੌਇਮੈਂਟ ਵਰਤੋ। ਜੇ ਸਫ਼ਾਈ ਵਾਲੇ ਪੜਾਅ ਤੋਂ ਪਹਿਲਾਂ ਰਨਰ ਬੰਦ ਹੋ ਜਾਵੇ, ਤਾਂ ਅਸਥਾਈ ਏਜੰਟ ਅਤੇ ਮੁਲਾਂਕਣ ਪਿੱਛੇ ਰਹਿ ਜਾਂਦੇ ਹਨ। ਸਮੇਂ-ਸਮੇਂ 'ਤੇ ਬਚੇ ਹੋਏ ਸਰੋਤ ਹਟਾਓ: ਏਜੰਟਾਂ ਦੇ ਨਾਮ `<agent>-pr<number>-<run id>`ਅਤੇ ਮੁਲਾਂਕਣਾਂ ਦੇ ਨਾਮ `pr<number>-<run id>-<attempt>`ਹੁੰਦੇ ਹਨ। ਮੁਲਾਂਕਣ ਮਿਟਾਉਣ ਨਾਲ ਉਹ ਡੇਟਾਸੈੱਟ ਨਹੀਂ ਮਿਟਦਾ ਜਿਸ ਤੋਂ ਇਸਨੇ ਪੜ੍ਹਿਆ ਸੀ: ਇਸ ਪਾਠ ਦੀਆਂ ਕਮਾਂਡਾਂ ਮੁੜ ਚਲਾਉਣ ਤੋਂ ਬਾਅਦ, ਨਾਮ ਵਾਲੇ ਡੇਟਾਸੈੱਟ `eval-data-<timestamp>` ਜਿਨ੍ਹਾਂ ਦੀਆਂ ਕਤਾਰਾਂ `evals/dataset.jsonl` ਨਾਲ ਮੇਲ ਖਾਂਦੀਆਂ ਸਨ, ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਹਾਲੇ ਵੀ ਮੌਜੂਦ ਸਨ, ਇਸ ਲਈ ਉਹ ਵੀ ਹਟਾਓ (ਵੇਖੋ [ਸਫ਼ਾਈ](#clean-up))। ਪੁੱਲ ਰਿਕਵੈਸਟ ਗੇਟਾਂ ਨੂੰ ਸ਼ਡਿਊਲ ਉੱਤੇ ਮੁੜ ਨਾ ਚਲਾਓ। ਪ੍ਰੋਡਕਸ਼ਨ ਦਾ ਲਗਾਤਾਰ ਮੁਲਾਂਕਣ [ਪਾਠ 12](../lesson-12-production-monitoring/README.md).

## ਵਾਪਸ ਰੋਲਬੈਕ

`rollback.md` ਰਨਬੁੱਕ ਹੈ। ਸੰਖੇਪ ਵਿੱਚ: ਰੋਲਬੈਕ ਰੂਟਿੰਗ ਵਿੱਚ ਤਬਦੀਲੀ ਹੈ, ਮੁੜ ਡਿਪਲੌਇ ਕਰਨਾ ਨਹੀਂ। ਐਂਡਪੌਇੰਟ ਨੂੰ ਆਖ਼ਰੀ ਠੀਕ ਵਰਜਨ ਉੱਤੇ ਪਿੰਨ ਕਰੋ `azd ai agent endpoint update`ਅਤੇ ਫਿਰ ਜਾਂਚੋ ਕਿ ਕਿਹੜਾ ਵਰਜਨ ਜਵਾਬ ਦੇ ਰਿਹਾ ਹੈ। ਖ਼ਰਾਬ ਵਰਜਨ ਨੂੰ ਕਾਹਲੀ ਵਿੱਚ ਨਾ ਮਿਟਾਓ। Learn ਸਪਸ਼ਟ ਕਰਦਾ ਹੈ ਕਿ ਮਿਟਾਉਣਾ ਰੋਲਬੈਕ ਨਹੀਂ ਹੈ।

## ਪਾਈਪਲਾਈਨ ਨੂੰ ਹੋਰ ਸੁਰੱਖਿਅਤ ਬਣਾਓ

| ਅਮਲ | ਕਿਉਂ |
| --- | --- |
| ਹਰ ਐਕਸ਼ਨ ਨੂੰ ਪੂਰੇ ਕਮਿਟ SHA ਨਾਲ ਪਿੰਨ ਕਰੋ ਅਤੇ ਅੰਤ ਵਿੱਚ ਟਿੱਪਣੀ ਵਿੱਚ ਵਰਜਨ ਦਿਓ | ਟੈਗ ਬਦਲਦੇ ਰਹਿੰਦੇ ਹਨ। ਜੇ ਟੈਗ ਨਾਲ ਛੇੜਛਾੜ ਹੋ ਜਾਵੇ, ਤਾਂ ਉਹ ਤੁਹਾਡੀਆਂ ਇਜਾਜ਼ਤਾਂ ਨਾਲ ਪਾਈਪਲਾਈਨ ਵਿੱਚ ਚੱਲੇਗਾ। |
| Dependabot ਨੂੰ ਪਿੰਨ ਅੱਪਡੇਟ ਕਰਨ ਦਿਓ | ਹੇਠਾਂ ਦਿੱਤਾ ਸਨਿੱਪਟ ਵੇਖੋ। ਇਹ SHA ਅਤੇ ਟਿੱਪਣੀ ਦੋਵਾਂ ਨੂੰ ਇਕੱਠੇ ਅੱਪਡੇਟ ਕਰਦਾ ਹੈ। |
| ਰਿਪੋਜ਼ਟਰੀ ਨੀਤੀ ਚਾਲੂ ਕਰੋ ਜੋ ਐਕਸ਼ਨਾਂ ਲਈ ਪੂਰੀ ਲੰਬਾਈ ਵਾਲੇ ਕਮਿਟ SHA ਲਾਜ਼ਮੀ ਕਰਦੀ ਹੈ | ਫਿਰ ਪਲੇਟਫਾਰਮ ਸਮੀਖਿਆ 'ਤੇ ਨਿਰਭਰ ਹੋਣ ਦੀ ਬਜਾਏ ਬਿਨਾਂ ਪਿੰਨ ਕੀਤੀ ਐਕਸ਼ਨ ਨੂੰ ਰੱਦ ਕਰਦਾ ਹੈ। |
| `permissions: {}` ਸਭ ਤੋਂ ਉੱਪਰ, ਫਿਰ ਹਰ ਜੌਬ ਲਈ | ਜੌਬ ਨੂੰ ਉਹ ਕੁਝ ਨਹੀਂ ਮਿਲਦਾ ਜਿਸਦੀ ਉਸਨੇ ਮੰਗ ਨਹੀਂ ਕੀਤੀ। `id-token: write` ਸਿਰਫ਼ ਉਨ੍ਹਾਂ ਜੌਬਾਂ ਵਿੱਚ ਹੁੰਦਾ ਹੈ ਜੋ Azure ਵਿੱਚ ਸਾਈਨ ਇਨ ਕਰਦੀਆਂ ਹਨ। |
| `persist-credentials: false` ਚੈਕਆਉਟ ਵੇਲੇ | ਜੌਬ ਦਾ ਟੋਕਨ ਚੈਕਆਉਟ ਕੀਤੀ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਨਹੀਂ ਛੱਡਿਆ ਜਾਂਦਾ। |
| ਕਦੇ ਵੀ ਨਾ ਵਰਤੋ `pull_request_target` ਪੁੱਲ ਰਿਕਵੈਸਟ ਦੇ ਕੋਡ ਨਾਲ | ਇਹ ਸੀਕ੍ਰੇਟਾਂ ਨਾਲ ਚੱਲਦਾ ਹੈ। ਇਹ ਟੈਂਪਲੇਟ ਵਰਤਦੇ ਹਨ `pull_request`. |
| ਕਦੇ ਨਾ ਰੱਖੋ `${{ github.event.* }}` ਟੈਕਸਟ ਨੂੰ `run:` | ਅਣਭਰੋਸੇਯੋਗ ਸਿਰਲੇਖ ਅਤੇ ਬ੍ਰਾਂਚ ਦੇ ਨਾਮ ਸ਼ੈੱਲ ਕੋਡ ਬਣ ਸਕਦੇ ਹਨ। ਉਹਨਾਂ ਨੂੰ ਇਸ ਰਾਹੀਂ ਦਿਓ `env:`. |
| ਪ੍ਰਿੰਟ ਨਾ ਕਰੋ `azd env get-values` ਜਾਂ ਕੱਚਾ `azd ai agent show` ਆਉਟਪੁੱਟ | ਉਹਨਾਂ ਵਿੱਚ ਆਈਡੀਜ਼ ਅਤੇ ਐਂਡਪੌਇੰਟ ਸ਼ਾਮਲ ਹੁੰਦੇ ਹਨ। ਲੋੜੀਂਦੇ ਦੋ ਫੀਲਡ ਹੀ ਪ੍ਰਿੰਟ ਕਰੋ। |
| ਆਈਡੀਜ਼ ਨੂੰ ਸਟੈਪ `env:` ਬਲਾਕਾਂ ਤੋਂ ਬਾਹਰ ਰੱਖੋ, ਜਿਨ੍ਹਾਂ ਨੂੰ ਤੁਸੀਂ ਲੁਕਾ ਨਹੀਂ ਸਕਦੇ | GitHub ਜੌਬ ਦੇ `env:` ਮੁੱਲਾਂ ਨੂੰ ਲੌਗ ਦੇ ਸ਼ੁਰੂ ਵਿੱਚ ਪ੍ਰਿੰਟ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਟੈਂਪਲੇਟ ਰਨ ਆਈਡੀਜ਼ ਨੂੰ `$RUNNER_TEMP`. |
| ਵਿੱਚ ਫ਼ਾਈਲਾਂ ਰਾਹੀਂ ਭੇਜਦੇ ਹਨ `.github/workflows/` ਵਿੱਚ ਤਬਦੀਲੀਆਂ ਦੀ ਸਮੀਖਿਆ Code Owners ਰਾਹੀਂ ਕਰੋ | ਉਸੇ ਰਿਪੋਜ਼ਟਰੀ ਦੀ ਪੁੱਲ ਰਿਕਵੈਸਟ Azure ਪਹੁੰਚ ਵਾਲੇ ਵਰਕਫਲੋ ਨੂੰ ਬਦਲ ਸਕਦੀ ਹੈ। `evaluation` ਇਨਵਾਇਰਨਮੈਂਟ ਦੀ ਮਨਜ਼ੂਰੀ ਦੂਜਾ ਨਿਯੰਤਰਣ ਹੈ। |

Dependabot ਸਿਰਫ਼ `.github/workflows/`ਹੇਠਾਂ ਵਾਲੇ ਵਰਕਫਲੋ ਪੜ੍ਹਦਾ ਹੈ, ਇਸ ਲਈ ਪਹਿਲਾਂ ਟੈਂਪਲੇਟ ਕਾਪੀ ਕਰੋ। ਇਸਨੂੰ ਇਸ ਤਰ੍ਹਾਂ ਸੰਭਾਲੋ `.github/dependabot.yml`:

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
| `azure/login` ਇਸ ਗਲਤੀ ਨਾਲ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ `AADSTS70021`, ਕੋਈ ਮੇਲ ਖਾਂਦਾ ਫੈਡਰੇਟਡ ਆਈਡੈਂਟਿਟੀ ਰਿਕਾਰਡ ਨਹੀਂ | ਜੌਬ ਦੇ OIDC ਸਬਜੈਕਟ ਲਈ ਕੋਈ ਫੈਡਰੇਟਡ ਕ੍ਰੈਡੈਂਸ਼ਲ ਨਹੀਂ ਹੈ। ਜਿਨ੍ਹਾਂ ਜੌਬਾਂ ਵਿੱਚ `environment:` ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ, ਉਹ ਇਨਵਾਇਰਨਮੈਂਟ ਸਬਜੈਕਟ ਵਰਤਦੀਆਂ ਹਨ, ਅਤੇ `azd pipeline config` ਉਹ ਕ੍ਰੈਡੈਂਸ਼ਲ ਨਹੀਂ ਬਣਾਉਂਦਾ। | ਇਸ ਲਈ ਇੱਕ ਕ੍ਰੈਡੈਂਸ਼ਲ ਜੋੜੋ `repo:<owner>/<repo>:environment:<name>` ([ਕਦਮ 3](#add-the-environment-credentials)). |
| `azure/login` ID ਟੋਕਨ ਪ੍ਰਾਪਤ ਨਹੀਂ ਕਰ ਸਕਦਾ | ਜੌਬ ਕੋਲ `id-token: write`. | ਦੀ ਇਜਾਜ਼ਤ ਨਹੀਂ ਹੈ। ਇਹ ਇਜਾਜ਼ਤ ਸਿਰਫ਼ ਉਸ ਜੌਬ ਨੂੰ ਦਿਓ। |
| `azd deploy` ਜਾਂ `azd ai agent delete` ਅਧਿਕਾਰ ਦੀ ਗਲਤੀ ਨਾਲ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ (ਆਮ ਤੌਰ 'ਤੇ HTTP 403) | ਆਈਡੈਂਟਿਟੀ ਕੋਲ ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ Foundry User ਜਾਂ Contributor ਦੀ ਭੂਮਿਕਾ ਨਹੀਂ ਹੈ। | ਪ੍ਰੋਜੈਕਟ ਪੱਧਰ 'ਤੇ ਦੋਵੇਂ ਭੂਮਿਕਾਵਾਂ ਦਿਓ। |
| `azd ai agent show` ਨਵੇਂ azd ਇਨਵਾਇਰਨਮੈਂਟ ਉੱਤੇ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ | `show` ਉਹ ਮੁੱਲ ਪੜ੍ਹਦਾ ਹੈ ਜੋ `azd deploy` azd ਇਨਵਾਇਰਨਮੈਂਟ ਵਿੱਚ ਲਿਖਦਾ ਹੈ, ਅਤੇ ਨਵੇਂ ਰਨਰ ਕੋਲ ਸ਼ੁਰੂ ਵਿੱਚ ਇਹ ਮੁੱਲ ਨਹੀਂ ਹੁੰਦੇ। | ਚਲਾਓ `show` ਤੋਂ ਬਾਅਦ `azd deploy` ਉਸੇ ਜੌਬ ਵਿੱਚ। `azd ai agent endpoint show` ਨਵੇਂ ਇਨਵਾਇਰਨਮੈਂਟ ਉੱਤੇ ਕੰਮ ਕਰਦਾ ਹੈ। |
| `azd ai agent doctor` (ਤੋਂ ਬਿਨਾਂ `--local-only`) ਉੱਤੇ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ **ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਸਰਗਰਮ ਹਨ** | ਏਜੰਟ ਹਾਲੇ ਉਸ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਡਿਪਲੌਇ ਨਹੀਂ ਕੀਤਾ ਗਿਆ। | ਚਲਾਓ `azd deploy`। ਪਾਈਪਲਾਈਨ ਸਿਰਫ਼ `--local-only` ਨੂੰ ਡਿਪਲੌਇ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਵਰਤਦੀ ਹੈ। |
| “ਜੇ ਨਵਾਂ ਕਮਿਟ ਆ ਗਿਆ ਹੋਵੇ ਤਾਂ ਰੋਕੋ” | ਤੁਸੀਂ ਪੁਰਾਣੇ ਰਨ ਨੂੰ ਮਨਜ਼ੂਰ ਕੀਤਾ ਜਾਂ ਮੁੜ ਚਲਾਇਆ। | ਨਵੇਂ ਰਨ ਨੂੰ ਮਨਜ਼ੂਰ ਕਰੋ। ਰੋਲਬੈਕ ਮੁੜ ਪਿੰਨ ਕਰਨਾ ਹੈ, ਮੁੜ ਚਲਾਉਣਾ ਨਹੀਂ ([rollback.md](rollback.md)). |
| ਇੱਕ ਸਮੋਕ ਕੇਸ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ `contains_any` | ਜਾਂ ਤਾਂ ਅਸਲ ਰਿਗ੍ਰੈਸ਼ਨ ਹੈ ਜਾਂ ਸ਼ਬਦਾਵਲੀ ਬਦਲ ਗਈ ਹੈ। | ਜੌਬ ਲੌਗ ਵਿੱਚ ਜਵਾਬ ਪੜ੍ਹੋ, ਆਪਣੇ ਲੈਪਟਾਪ ਤੋਂ ਉਹੀ ਕੇਸ ਚਲਾਓ ([ਕਦਮ 2](#step-2-replay-the-smoke-cases))ਫਿਰ ਹਦਾਇਤਾਂ ਠੀਕ ਕਰੋ ਜਾਂ ਮਨਜ਼ੂਰਸ਼ੁਦਾ ਸ਼ਬਦ ਵਧਾਓ। |
| ਮੁਲਾਂਕਣ ਵਿੱਚ `errored` ਕਤਾਰਾਂ ਹਨ | ਮੂਲ ਜਵਾਬ ਮੈਪਿੰਗ ਟੂਲ-ਕਾਲ ਵਾਲੀਆਂ ਕਤਾਰਾਂ ਉੱਤੇ ਗਲਤੀ ਦਿੰਦੀ ਹੈ। | ਮੈਪ ਕਰੋ `response` ਨੂੰ `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ | ਪਹਿਲੇ ਰਨ ਲਈ ਮੁਲਾਂਕਣ ਦਾ ਨਾਮ ਅਤੇ `--path`. | ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ। ਨਾਮ ਦਿਓ, ਜਿਵੇਂ ਵਰਕਫਲੋ ਕਰਦਾ ਹੈ। |
| ਗੇਟ ਸਟੈਪ ਐਗਜ਼ਿਟ ਕੋਡ 2 ਨਾਲ ਬਾਹਰ ਆਉਂਦਾ ਹੈ | ਗੁਣਵੱਤਾ ਦੀ ਉਲੰਘਣਾ (ਵੇਖੋ [ਐਗਜ਼ਿਟ ਕੋਡ](#exit-codes)). | ਜੌਬ ਦੀ ਸਾਰਾਂਸ਼-ਸਾਰਣੀ ਪੜ੍ਹੋ, ਫਿਰ ਏਜੰਟ ਜਾਂ ਥ੍ਰੈਸ਼ਹੋਲਡ ਠੀਕ ਕਰੋ। |
| `azd ai eval` ਚੇਤਾਵਨੀ ਦਿੰਦਾ ਹੈ ਕਿ ਐਕਸਟੈਂਸ਼ਨ ਦੀ ਸਥਿਤੀ ਪੜ੍ਹੀ ਨਹੀਂ ਜਾ ਸਕੀ | `delete` azd ਪ੍ਰੋਜੈਕਟ ਤੋਂ ਬਾਹਰ ਚੱਲਿਆ। ਇਹ ਚੇਤਾਵਨੀ ਨੁਕਸਾਨਰਹਿਤ ਹੈ। | ਇਸਨੂੰ ਅਣਡਿੱਠਾ ਕਰੋ। ਜਾਂਚੋ ਕਿ ਮੁਲਾਂਕਣ ਮਿਟ ਗਿਆ ਹੈ। |
| ਮੁਲਾਂਕਣ ਨੂੰ HTTP 429 ਮਿਲਦਾ ਹੈ | ਜੱਜ ਡਿਪਲੌਇਮੈਂਟ ਦਾ ਕੋਟਾ ਮੁੱਕ ਗਿਆ ਹੈ। | ਉਡੀਕ ਕਰੋ ਅਤੇ ਮੁੜ ਚਲਾਓ, ਕੋਟਾ ਵਧਾਓ, ਜਾਂ CI ਲਈ ਵੱਖਰਾ ਡਿਪਲੌਇਮੈਂਟ ਵਰਤੋ। |
| “ਕੋਈ ਟੈਸਟ ਨਹੀਂ/ਟੈਸਟ_*.py” ਗਲਤੀ | ਏਜੰਟ ਲਈ ਕੋਈ ਯੂਨਿਟ ਟੈਸਟ ਨਹੀਂ ਹਨ। | ਟੈਸਟ ਜੋੜੋ। ਬਿਨਾਂ ਟੈਸਟਾਂ ਵਾਲੀ ਪਾਈਪਲਾਈਨ ਕਿਸੇ ਚੀਜ਼ ਦੀ ਜਾਂਚ ਨਹੀਂ ਕਰਦੀ। |
| ਬਚੇ ਹੋਏ ਏਜੰਟਾਂ ਦੇ ਨਾਮ `<agent>-pr<number>-<run id>` | ਸਫ਼ਾਈ ਵਾਲਾ ਪੜਾਅ ਨਹੀਂ ਚੱਲਿਆ। | ਉਹਨਾਂ ਨੂੰ Foundry ਪੋਰਟਲ ਵਿੱਚ ਮਿਟਾਓ। |

## ਸਫ਼ਾਈ

ਜੇ ਤੁਸੀਂ ਅਭਿਆਸ ਲਈ ਅਸਲ ਪਾਈਪਲਾਈਨ ਬਣਾਈ ਸੀ, ਤਾਂ ਬਣਾਈਆਂ ਚੀਜ਼ਾਂ ਹਟਾਓ:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

ਪਹਿਲੀ ਕਮਾਂਡ ਉਸ ਏਜੰਟ ਨੂੰ ਮਿਟਾਉਂਦੀ ਹੈ ਜਿਸਦਾ `dev-onboarding` ਸੇਵਾ `azure.yaml` ਵਿੱਚ ਵਰਣਨ ਹੈ, ਅਤੇ ਉਸਦੇ ਸਾਰੇ ਵਰਜਨ ਵੀ। ਇਸਨੂੰ ਏਜੰਟ ਫੋਲਡਰ ਵਿੱਚ ਚਲਾਓ: azd ਸੇਵਾ ਦਾ ਨਾਮ `azure.yaml`ਵਿੱਚੋਂ ਲੱਭਦਾ ਹੈ, ਇਸ ਲਈ ਜੇ ਏਜੰਟ ਦਾ ਨਾਮ ਸੇਵਾ ਦੇ ਨਾਮ ਤੋਂ ਵੱਖਰਾ ਹੋਵੇ ਤਾਂ ਇਸਨੂੰ ਰੱਦ ਕਰ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ। ਜੋੜੋ `--version <number>` ਇੱਕ ਵਰਜਨ ਮਿਟਾਉਣ ਲਈ। `azd ai eval delete` ਮੁਲਾਂਕਣ ਅਤੇ ਉਸਦੇ ਰਨ ਮਿਟਾਉਂਦਾ ਹੈ, ਨਾ ਕਿ ਉਹ ਡੇਟਾਸੈੱਟ ਜਿਸ ਤੋਂ ਇਸਨੇ ਪੜ੍ਹਿਆ ਸੀ। ਨਾਮ ਵਾਲੇ ਡੇਟਾਸੈੱਟ `eval-data-<timestamp>` ਜਿਨ੍ਹਾਂ ਦੀਆਂ ਕਤਾਰਾਂ ਤੁਹਾਡੇ `evals/dataset.jsonl` ਨਾਲ ਮੇਲ ਖਾਂਦੀਆਂ ਹਨ, ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਰਹਿੰਦੇ ਹਨ, ਇਸ ਲਈ ਉਹਨਾਂ ਦੀ ਸੂਚੀ ਬਣਾਓ ਅਤੇ ਉਹਨਾਂ ਨੂੰ ਵੀ ਮਿਟਾਓ। ਡੇਟਾਸੈੱਟ ਕਮਾਂਡਾਂ ਵੱਖਰੀ Beta `azure.ai.dataset` ਐਕਸਟੈਂਸ਼ਨ ਤੋਂ ਆਉਂਦੀਆਂ ਹਨ, ਅਤੇ [ਪਾਠ 9](../lesson-9-agent-optimizer/README.md#clean-up) ਇਸਨੂੰ ਇੰਸਟਾਲ ਕਰਨ ਦਾ ਤਰੀਕਾ, ਕਮਾਂਡਾਂ ਅਤੇ ਪ੍ਰੀਫਿਕਸ ਨਾਲ ਡੇਟਾਸੈੱਟ ਮਿਟਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਉਸ ਦੀਆਂ ਕਤਾਰਾਂ ਜਾਂਚਣ ਦਾ ਕਾਰਨ ਦੱਸਦਾ ਹੈ। ਫਿਰ **ਸੈਟਿੰਗਾਂ** > **ਇਨਵਾਇਰਨਮੈਂਟਾਂ** ਵਿੱਚਲੇ `AGENT_EVAL_ENABLED` ਵੇਰੀਏਬਲ ਨੂੰ ਮਿਟਾਓ ਅਤੇ ਕਾਪੀ ਕੀਤੇ ਵਰਕਫਲੋ ਹਟਾਓ। ਐਪ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਮਿਟਾਉਣ ਨਾਲ ਇਸਦੇ ਫੈਡਰੇਟਡ ਕ੍ਰੈਡੈਂਸ਼ਲ ਵੀ ਮਿਟ ਜਾਂਦੇ ਹਨ।

## ਕੀ ਜਾਂਚਿਆ ਗਿਆ

10 ਦਸੰਬਰ 2026 ਨੂੰ azd 1.40.2 ਨਾਲ ਜਾਂਚਿਆ ਗਿਆ, `azure.ai.agents` 1.3.1 ਅਤੇ `azure.ai.evaluations` 1.0.0-beta.2 (**ਬੀਟਾ**).

**ਲਾਈਵ ਚਲਾਓ** ਇੱਕ ਅਸਥਾਈ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ, ਵਰਕਫਲੋ ਵੱਲੋਂ ਚਲਾਈਆਂ ਜਾਣ ਵਾਲੀਆਂ ਕਮਾਂਡਾਂ ਨੂੰ ਡਿਵੈਲਪਰ ਆਈਡੈਂਟਿਟੀ ਨਾਲ ਹੱਥੀਂ ਚਲਾ ਕੇ:

- ਪਾਠ 4 ਨੂੰ `azure.yaml` ਇੱਕ ਅਸਥਾਈ ਫੋਲਡਰ ਵਿੱਚ `azd ai agent init --template`ਨਾਲ ਅਪਣਾਇਆ, ਫਿਰ `azd deploy --no-prompt`.
- ਪੰਜ ਸਮੋਕ ਕੇਸ (5 ਵਿੱਚੋਂ 5 ਪਾਸ ਹੋਏ), ਦੋਵੇਂ [ਕਦਮ 2](#step-2-replay-the-smoke-cases) ਵਿੱਚ ਰਨਰ ਸਕ੍ਰਿਪਟ ਰਾਹੀਂ ਅਤੇ [`rollback.md`](rollback.md)ਵਿੱਚ ਸਧਾਰਨ ਬੇਨਤੀ ਵਜੋਂ, bash ਅਤੇ PowerShell ਵਿੱਚ।
- ਐਂਡਪੌਇੰਟ ਨੂੰ ਇੱਕ ਵਰਜਨ ਉੱਤੇ ਪਿੰਨ ਕਰਨਾ, ਨਵਾਂ ਵਰਜਨ ਡਿਪਲੌਇ ਕਰਨਾ, ਉਸਨੂੰ ਪ੍ਰਮੋਟ ਕਰਨਾ, ਦਿੱਸ ਰਹੇ ਵਰਜਨ ਦੀ ਜਾਂਚ `agent_reference.version`ਕਰਨਾ, ਰੋਲਬੈਕ ਕਰਨਾ, ਅਤੇ `azd ai agent delete --version`.
- ਮੁਲਾਂਕਣ `.agentignore` ਤਬਦੀਲੀ: ਪਾਠ 4 ਦੇ ਆਪਣੇ `.agentignore`, `azd package` ਨੂੰ `azure.yaml` ਕੋਡ ਪੈਕੇਜ ਵਿੱਚ ਰੱਖਦਾ ਹੈ। ਜਦੋਂ `azure.yaml` ਨੂੰ ਬਾਹਰ ਰੱਖਿਆ ਗਿਆ, ਵਰਜਨ ਚੋਣਕਰਤਾ ਬਦਲਣ ਅਤੇ `azd deploy --no-prompt` ਮੁੜ ਚਲਾਉਣ ਨਾਲ ਕੋਈ ਨਵਾਂ ਵਰਜਨ ਨਹੀਂ ਬਣਿਆ।
- ਮੁਲਾਂਕਣ ਗੇਟ: `create`, `run start`, `run show --wait --fail-on`, `run output export`, ਅਤੇ `delete`, ਜਿਸ ਵਿੱਚ ਸਬੂਤ ਫਿਲਟਰ, ਹਰ ਮੁਲਾਂਕਣਕਰਤਾ ਲਈ ਥ੍ਰੈਸ਼ਹੋਲਡ ਅਤੇ ਐਗਜ਼ਿਟ ਕੋਡ ਸ਼ਾਮਲ ਹਨ।
- ਹਰ ਪੁੱਲ ਰਿਕਵੈਸਟ ਲਈ ਅਸਥਾਈ ਏਜੰਟ ਵਾਲਾ ਪ੍ਰਵਾਹ, ਸਫ਼ਾਈ ਸਮੇਤ।
- `azd ai agent doctor --local-only` (7 ਪਾਸ, 0 ਫੇਲ੍ਹ, 8 ਛੱਡੇ ਗਏ).

**ਆਫ਼ਲਾਈਨ ਜਾਂਚਿਆ ਗਿਆ:** `tests/test_agent_cicd.py` ਦੋਹਾਂ ਵਰਕਫ਼ਲੋਜ਼ ਨੂੰ ਪਾਰਸ ਕਰਦਾ ਹੈ ਅਤੇ ਪਿੰਨਾਂ, ਇਜਾਜ਼ਤਾਂ, ਟ੍ਰਿਗਰਾਂ, ਸਮੋਕ ਟੈਸਟਾਂ, ਮੁਲਾਂਕਣ ਫ਼ਾਈਲਾਂ, ਸਬੂਤ ਫ਼ਿਲਟਰ, ਅਤੇ ਇਸ README ਵਿੱਚ ਦਿੱਤੀਆਂ ਕਮਾਂਡਾਂ ਅਤੇ ਫ਼ਲੈਗਾਂ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ। `actionlint` ShellCheck ਨਾਲ 1.7.12 ਨੇ ਦੋਹਾਂ ਟੈਮਪਲੇਟਾਂ ਲਈ ਕੋਈ ਸਮੱਸਿਆ ਨਹੀਂ ਦੱਸੀ।

**ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ:**

- GitHub-ਹੋਸਟ ਕੀਤੇ ਵਰਕਫ਼ਲੋ ਰਨ ਦੀ ਜਾਂਚ ਨਹੀਂ ਕੀਤੀ ਗਈ, ਇਸ ਲਈ ਵਾਤਾਵਰਣ ਮਨਜ਼ੂਰੀਆਂ, ਰਨਰ ਤੋਂ OIDC ਸਾਈਨ-ਇਨ, ਮਨਜ਼ੂਰੀ ਦੀ ਉਡੀਕ ਕਰਦੀ ਜੌਬ ਦੌਰਾਨ concurrency ਦਾ ਵਿਹਾਰ, ਅਤੇ ਆਰਟੀਫ਼ੈਕਟ ਅੱਪਲੋਡ ਦੀ ਜਾਂਚ ਨਹੀਂ ਹੋਈ।
- `azd pipeline config` ਅਤੇ `az ad app federated-credential create`. ਉਨ੍ਹਾਂ ਦੇ ਵੇਰਵੇ ਮਦਦ ਵਾਲੇ ਟੈਕਸਟ ਅਤੇ azd ਸਰੋਤ ਤੋਂ ਲਏ ਗਏ ਹਨ।
- ਇਹ `microsoft/ai-agent-evals` ਐਕਸ਼ਨ।
- Azure ਰੋਲਾਂ ਦਾ ਘੱਟੋ-ਘੱਟ ਸੈੱਟ। ਰੀਪਲੇਅ ਵਿੱਚ ਡਿਵੈਲਪਰ ਦੀ ਪਛਾਣ ਵਰਤੀ ਗਈ।
- ਕੀ ਕਿਸੇ agent ਨੂੰ ਮਿਟਾਉਣ ਨਾਲ ਉਸਦੀ Entra agent ਪਛਾਣ ਵੀ ਮਿਟ ਜਾਂਦੀ ਹੈ।
- ਸਟੇਜਿੰਗ ਅਤੇ ਪ੍ਰੋਡਕਸ਼ਨ ਲਈ ਵੱਖਰੇ ਪ੍ਰੋਜੈਕਟ। ਰੀਪਲੇਅ ਵਿੱਚ ਦੋਹਾਂ ਪੜਾਵਾਂ ਲਈ ਇੱਕੋ ਪ੍ਰੋਜੈਕਟ ਵਰਤਿਆ ਗਿਆ।

## ਸਰੋਤ

- [CI ਸੈੱਟ ਅੱਪ ਕਰੋ/Azure Developer CLI ਨਾਲ ਹੋਸਟ ਕੀਤੇ agents ਲਈ CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (ਪ੍ਰੀਵਿਊ)
- [ਹੋਸਟ ਕੀਤੇ agent ਲਈ CI/CD ਸੈੱਟ ਅੱਪ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [GitHub Action ਵਿੱਚ ਮੁਲਾਂਕਣ ਕਿਵੇਂ ਚਲਾਉਣਾ ਹੈ](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (ਪ੍ਰੀਵਿਊ)
- [azd CLI ਨਾਲ agent ਮੁਲਾਂਕਣ ਚਲਾਓ](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (ਪ੍ਰੀਵਿਊ)
- [Microsoft Foundry ਮੁਲਾਂਕਣ ਐਕਸਟੈਂਸ਼ਨ ਦੀ ਜਾਣ-ਪਛਾਣ](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Azure Developer CLI ਨਾਲ ਹੋਸਟ ਕੀਤੇ agents ਨੂੰ ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਭੇਜੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [ਹੋਸਟ ਕੀਤੇ agents ਦਾ ਪ੍ਰਬੰਧਨ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry ਵਿੱਚ agent ਵਿਕਾਸ ਜੀਵਨ-ਚੱਕਰ](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service ਵਿੱਚ ਹੋਸਟ ਕੀਤੇ agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [ਮਾਡਲ ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [OpenID Connect ਰਾਹੀਂ GitHub Actions ਤੋਂ Azure ਨਾਲ ਪ੍ਰਮਾਣਿਤ ਕਰੋ](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [CI ਲਈ Azure Developer CLI ਦੇ ਸਮਰਥਨ ਦੀ ਪੜਚੋਲ ਕਰੋ/CD ਪਾਈਪਲਾਈਨਾਂ](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 ਰਿਲੀਜ਼ ਨੋਟਸ](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [OpenID Connect ਨਾਲ ਸੁਰੱਖਿਆ ਮਜ਼ਬੂਤ ਕਰਨ ਬਾਰੇ](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [ਡਿਪਲੌਇਮੈਂਟ ਲਈ ਵਾਤਾਵਰਣਾਂ ਦਾ ਪ੍ਰਬੰਧਨ](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [ਸੁਰੱਖਿਅਤ ਵਰਤੋਂ ਸੰਦਰਭ](https://docs.github.com/en/actions/reference/security/secure-use)
- [Dependabot ਨਾਲ ਆਪਣੀਆਂ actions ਨੂੰ ਅੱਪ ਟੂ ਡੇਟ ਰੱਖਣਾ](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [ਜੌਬ ਚਲਾਉਣ ਨੂੰ ਨਿਯੰਤਰਿਤ ਕਰਨ ਲਈ ਸ਼ਰਤਾਂ ਦੀ ਵਰਤੋਂ](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) ਅਤੇ [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## ਅਗਲੇ ਕਦਮ

- ਰਿਲੀਜ਼ ਤੋਂ ਬਾਅਦ agent ਦੀ ਨਿਗਰਾਨੀ ਕਰੋ: [ਪਾਠ 12: ਪ੍ਰੋਡਕਸ਼ਨ ਨਿਗਰਾਨੀ](../lesson-12-production-monitoring/README.md).
- ਅਗਲੀ ਰਿਲੀਜ਼ ਤੋਂ ਪਹਿਲਾਂ agent ਦੇ ਟ੍ਰੇਸਾਂ ਤੋਂ ਇਸਨੂੰ ਬਿਹਤਰ ਬਣਾਓ: [ਪਾਠ 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- ਆਪਣੇ agent ਉੱਤੇ ਨਿਰਧਾਰਤ ਸਮੇਂ ਵਾਲੇ ਕੰਮ ਚਲਾਓ: [ਪਾਠ 10: ਰੂਟੀਨਾਂ](../lesson-10-routines/README.md).
- agent ਨੂੰ ਮੈਮੋਰੀ ਅਤੇ ਹੁਨਰ ਦਿਓ: [ਪਾਠ 14: ਮੈਮੋਰੀ ਅਤੇ ਹੁਨਰ](../lesson-14-memory-and-skills/README.md).
- ਡਿਪਲੌਇਮੈਂਟ ਦੀ ਮੁੜ ਸਮੀਖਿਆ ਕਰੋ: [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਅਤੇ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->