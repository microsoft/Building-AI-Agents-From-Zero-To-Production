# ਦੋ Foundry ਪ੍ਰੋਂਪਟ ਰਨਟਾਈਮਾਂ ਨਾਲ ਉਹੀ ਆਨਬੋਰਡਿੰਗ ਕੰਮ ਚਲਾਓ

ਇੱਕ [ਸੇਵ ਕੀਤਾ ਪ੍ਰੋਂਪਟ ਏਜੰਟ](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ਦਾ ਤੁਹਾਡੇ Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਨਾਮ ਅਤੇ ਵਰਜਨ ਹੁੰਦਾ ਹੈ। Foundry ਇਸ ਦੀਆਂ ਹਦਾਇਤਾਂ ਚਲਾਉਂਦਾ ਹੈ। ਇਹ Lesson 2 DevUI ਨਮੂਨੇ ਤੋਂ ਵੱਖਰਾ ਹੈ, ਜਿੱਥੇ Python ਮਾਡਲ ਕਾਲਾਂ ਦਾ ਆਰਕੈਸਟ੍ਰੇਸ਼ਨ ਕਰਦਾ ਹੈ, ਅਤੇ [Lesson 4 ਦੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ](../../lesson-4-agentdeployment/README.md)ਤੋਂ ਵੀ ਵੱਖਰਾ ਹੈ, ਜਿੱਥੇ Foundry ਚਲਾਉਂਦਾ ਹੈ **ਤੁਹਾਡਾ ਕੋਡ**.

| ਇਹ ਅਜ਼ਮਾਓ | ਕੀ ਦੇਖਣਾ ਹੈ |
| --- | --- |
| [ਡਿਫ਼ਾਲਟ ਪ੍ਰੋਂਪਟ ਰਨਟਾਈਮ](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | ਵਰਜਨ ਵਾਲਾ ਏਜੰਟ ਇੱਕ ਜਾਂਚ-ਸੂਚੀ ਬਾਰੇ ਸਵਾਲ ਦਾ ਜਵਾਬ ਦਿੰਦਾ ਹੈ। ਕੋਈ ਕੰਟੇਨਰ, ਕਸਟਮ ਆਰਕੈਸਟ੍ਰੇਸ਼ਨ ਜਾਂ ਹਾਰਨੈੱਸ ਟੂਲ ਨਹੀਂ। |
| [Microsoft Copilot ਹਾਰਨੈੱਸ (ਪ੍ਰੀਵਿਊ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ਇਹ ਹਾਲੇ ਵੀ ਇੱਕ ਪ੍ਰੋਂਪਟ ਏਜੰਟ ਹੈ। ਇਹ ਜਾਂਚ-ਸੂਚੀ ਨੂੰ ਆਪਣੇ ਪ੍ਰਬੰਧਿਤ ਵਰਕਸਪੇਸ ਵਿੱਚ ਲਿਖ ਸਕਦਾ ਹੈ ਅਤੇ ਅਗਲੀ ਵਾਰੀ ਇਸਨੂੰ ਪੜ੍ਹ ਸਕਦਾ ਹੈ। ਚਲਾਉਣ ਲਈ ਕੋਈ Docker ਇਮੇਜ ਜਾਂ ਸਥਾਨਕ ਹਾਰਨੈੱਸ ਨਹੀਂ। |

## 1. ਡਿਫ਼ਾਲਟ ਪ੍ਰੋਂਪਟ ਏਜੰਟ ਬਣਾਓ

ਇੰਸਟਾਲ ਕਰੋ [ਰੂਟ ਦੀਆਂ ਲੋੜਾਂ](../../../../requirements.txt)ਸਾਈਨ ਇਨ ਕਰੋ `az login`ਅਤੇ ਕਾਪੀ ਕਰੋ [`.env.example`](../../../../.env.example) ਨੂੰ `.env` ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਵਿੱਚ। ਸੈੱਟ ਕਰੋ `FOUNDRY_PROJECT_ENDPOINT` ਅਤੇ `FOUNDRY_MODEL` ਨੂੰ ਆਪਣੇ **ਪ੍ਰੋਜੈਕਟ** ਐਂਡਪੋਇੰਟ ਅਤੇ **ਡਿਪਲੌਇਮੈਂਟ ਨਾਮ**. ਤੁਹਾਡੀ ਪਛਾਣ ਨੂੰ ਇਸ ਪ੍ਰੋਜੈਕਟ ਲਈ **Foundry User** ਪਹੁੰਚ ਦੀ ਲੋੜ ਹੈ।

ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ਇਹ ਲੱਭੋ `Created onboarding-…, version …` ਅਤੇ ਇਸ ਤੋਂ ਬਾਅਦ ਗ਼ੈਰ-ਖਾਲੀ ਜਾਂਚ-ਸੂਚੀ ਹੋਵੇ। ਸਕ੍ਰਿਪਟ ਵਿਲੱਖਣ ਨਾਮ ਵਾਲਾ ਏਜੰਟ ਬਣਾਉਂਦੀ ਹੈ, ਗੱਲਬਾਤ ਸ਼ੁਰੂ ਕਰਦੀ ਹੈ, ਏਜੰਟ ਦੇ Responses ਐਂਡਪੋਇੰਟ ਨੂੰ ਕਾਲ ਕਰਦੀ ਹੈ ਅਤੇ ਬਾਹਰ ਨਿਕਲਣ ਵੇਲੇ ਗੱਲਬਾਤ ਅਤੇ ਨਮੂਨਾ ਏਜੰਟ ਨੂੰ ਮਿਟਾ ਦਿੰਦੀ ਹੈ। SDK ਦਾ `allow_preview=True` ਇਸਨੂੰ ਸਮਰੱਥ ਕਰਦਾ ਹੈ **ਏਜੰਟ-ਸਕੋਪ ਵਾਲਾ ਕਲਾਇੰਟ**; ਇਹ Copilot ਹਾਰਨੈੱਸ ਨੂੰ ਸਮਰੱਥ ਨਹੀਂ ਕਰਦਾ। ਇਸ ਕਾਲ ਨਾਲ ਮਾਡਲ ਦੀ ਵਰਤੋਂ ਹੁੰਦੀ ਹੈ। ਜੇ ਤੁਸੀਂ ਸਫ਼ਾਈ ਹੋਣ ਤੋਂ ਪਹਿਲਾਂ ਪ੍ਰਕਿਰਿਆ ਰੋਕ ਦਿੰਦੇ ਹੋ, ਤਾਂ Foundry ਵਿੱਚ ਸਿਰਫ਼ ਛਪੇ ਹੋਏ ਨਮੂਨਾ ਏਜੰਟ ਨੂੰ ਮਿਟਾਓ।

## 2. ਪ੍ਰਬੰਧਿਤ Copilot ਹਾਰਨੈੱਸ ਅਜ਼ਮਾਓ (ਜਨਤਕ ਪ੍ਰੀਵਿਊ)

ਵਰਤੋ **ਨਵਾਂ ਏਜੰਟ ਨਾਮ**: ਇਸ ਪ੍ਰੀਵਿਊ ਦੌਰਾਨ ਮੌਜੂਦਾ ਏਜੰਟ ਵਰਜਨ ਨੂੰ ਬਦਲ ਕੇ ਹਾਰਨੈੱਸ ਜੋੜਿਆ ਜਾਂ ਹਟਾਇਆ ਨਹੀਂ ਜਾ ਸਕਦਾ। ਪਹਿਲਾਂ ਜਾਂਚੋ [ਸਮਰਥਿਤ ਖੇਤਰ ਅਤੇ ਮਾਡਲ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) । ਡਿਪਲੌਇਮੈਂਟ ਵਿੱਚ ਰੀਜ਼ਨਿੰਗ ਅਤੇ ਟੂਲ ਕਾਲਿੰਗ ਸਮਰਥਿਤ ਹੋਣੀ ਚਾਹੀਦੀ ਹੈ; ਆਪਣੇ ਮਾਡਲ ਵਾਲੇ ਡਿਪਲੌਇਮੈਂਟ ਸਮਰਥਿਤ ਨਹੀਂ ਹਨ। ਇਸ ਪ੍ਰੀਵਿਊ ਲਈ ਕੋਈ ਉਤਪਾਦਨ SLA ਨਹੀਂ ਹੈ।

ਵਰਤੋ **ਮੌਜੂਦਾ ਸਿੱਖਣ ਪ੍ਰੋਜੈਕਟ** ਅਤੇ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ। ਇੰਸਟਾਲ ਕਰੋ [azd ਅਤੇ Foundry ਐਕਸਟੈਂਸ਼ਨਾਂ](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)ਸਾਈਨ ਇਨ ਕਰੋ `azd auth login`ਅਤੇ ਟਰਮੀਨਲ ਵਿੱਚ ਖੋਲ੍ਹੋ `managed-harness` । ਉਸ ਸ਼ੈੱਲ ਲਈ ਪ੍ਰੀਵਿਊ ਸਮਰੱਥ ਕਰੋ:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash ਵਿੱਚ, ਵਰਤੋ `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`। azd ਵਾਤਾਵਰਣ ਨੂੰ ਸਪਸ਼ਟ ਤੌਰ 'ਤੇ ਸੈੱਟ ਕਰੋ: ਇਹ ਰਿਪੋਜ਼ਟਰੀ ਦੇ Python `.env`ਤੋਂ ਵੱਖਰਾ ਹੈ। ਹੇਠਾਂ ਦਿੱਤੇ ਪਲੇਸਹੋਲਡਰਾਂ ਨੂੰ ਆਪਣੇ ਮੌਜੂਦਾ ਮੁੱਲਾਂ ਨਾਲ ਬਦਲੋ। ਜੇ `onboarding-checklist` ਪਹਿਲਾਂ ਹੀ ਵਰਤਿਆ ਜਾ ਚੁੱਕਾ ਹੈ, ਤਾਂ ਸੇਵਾ ਦਾ `name` ਨੂੰ `azure.yaml` ਡਿਪਲੌਇਮੈਂਟ ਤੋਂ ਪਹਿਲਾਂ ਨਵੇਂ ਨਾਮ ਨਾਲ ਬਦਲੋ।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

ਪ੍ਰਕਾਸ਼ਿਤ ਵਰਜਨ ਦੀ ਜਾਂਚ ਕਰੋ: ਇਸ ਦੀ ਪਰਿਭਾਸ਼ਾ ਵਿੱਚ `kind: prompt`, `harness.type: microsoft_copilot_preview`ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ, ਅਤੇ ਹਾਰਨੈੱਸ ਟੂਲਸੈੱਟ ਵਿੱਚ ਸਿਰਫ਼ ਫ਼ਾਈਲ ਪੜ੍ਹਨ ਅਤੇ/ਲਿਖਣ ਦੀ ਸਮਰੱਥਾ ਚਾਲੂ ਹੋਣੀ ਚਾਹੀਦੀ ਹੈ। ਇਸ ਉਦਾਹਰਨ ਨੂੰ ਸ਼ੈੱਲ, ਵੈੱਬ ਪਹੁੰਚ, ਸਬਏਜੰਟਾਂ ਜਾਂ ਟੂਲ ਕਨੈਕਸ਼ਨ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ਜਵਾਬ ਦੇ ਟ੍ਰੇਸ ਵਿੱਚ ਫ਼ਾਈਲ ਕਾਰਵਾਈਆਂ ਲੱਭੋ, ਸਿਰਫ਼ ਇਹ ਦਾਅਵਾ ਨਹੀਂ ਕਿ ਫ਼ਾਈਲ ਲਿਖੀ ਗਈ ਸੀ। SDK ਆਉਟਪੁੱਟ ਵਿੱਚ, ਇਹ `function_call` ਵਰਗੀਆਂ ਆਈਟਮਾਂ ਹਨ `create` ਅਤੇ `view`; ਹਰ ਇੱਕ ਤੋਂ ਬਾਅਦ `function_call_output`ਹੁੰਦਾ ਹੈ। ਦੂਜੀ ਵਾਰੀ ਲਈ **ਉਹੀ ਗੱਲਬਾਤ**. ਵਰਤਣੀ ਲਾਜ਼ਮੀ ਹੈ। ਨਵੀਂ ਗੱਲਬਾਤ ਨੂੰ ਵੱਖਰਾ ਵਰਕਸਪੇਸ ਮਿਲਦਾ ਹੈ ਅਤੇ ਉਹ ਫ਼ਾਈਲ ਨਹੀਂ ਦੇਖ ਸਕਦੀ; ਇਹ ਸਥਾਈ ਦਸਤਾਵੇਜ਼ ਸਟੋਰੇਜ ਨਹੀਂ ਹੈ। SDK ਕੋਡ ਵਿੱਚ ਵਰਤੋ **ਦੇ** Responses ਐਂਡਪੋਇੰਟ ਅਤੇ ਹਰ ਬੇਨਤੀ ਉੱਤੇ ਸਪਸ਼ਟ ਗੱਲਬਾਤ। ਇੱਥੇ ਪ੍ਰੋਜੈਕਟ-ਪੱਧਰੀ Responses ਐਂਡਪੋਇੰਟ ਇਸ ਦਾ ਬਦਲ ਨਹੀਂ ਹੈ।

ਜਾਂਚ-ਸੂਚੀ ਨੂੰ ਲਿਖਤ ਵਜੋਂ ਮੁੜ ਪੜ੍ਹਨਾ, ਡਾਊਨਲੋਡ ਕਰਨ ਯੋਗ ਫ਼ਾਈਲ ਵਾਪਸ ਕਰਨ ਤੋਂ ਵੱਖਰਾ ਹੈ। ਤਿਆਰ ਕੀਤੀਆਂ ਫ਼ਾਈਲਾਂ ਵਾਪਸ ਕਰਨ ਜਾਂ Toolbox ਵਰਤਣ ਲਈ, **ਏਜੰਟ ਦੀ ਪਛਾਣ** ਨੂੰ ਵੀ ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ Foundry User ਦੀ ਭੂਮਿਕਾ ਦੀ ਲੋੜ ਹੈ; ਇਹ ਭੂਮਿਕਾ ਸਿਰਫ਼ ਡਿਵੈਲਪਰ ਨੂੰ ਦੇਣਾ ਕਾਫ਼ੀ ਨਹੀਂ ਹੈ। ਇਸ ਲੈਬ ਨੂੰ ਇਨ੍ਹਾਂ ਦੋਵਾਂ ਸਮਰੱਥਾਵਾਂ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।

ਮੁਕੰਮਲ ਹੋਣ 'ਤੇ ਚਲਾਓ `azd ai agent delete` ਇਸ ਉਦਾਹਰਨ ਦੀ ਡਾਇਰੈਕਟਰੀ ਵਿੱਚ। ਪੁਸ਼ਟੀਕਰਨ ਪ੍ਰੌਂਪਟ 'ਤੇ ਟਾਰਗੇਟ ਨਾਮ ਦੀ ਜਾਂਚ ਕਰੋ; **ਨਾ** ਸਾਂਝੇ ਪ੍ਰੋਜੈਕਟ ਜਾਂ ਸਰੋਤ ਸਮੂਹ ਨੂੰ ਮਿਟਾਓ। ਸਕ੍ਰਿਪਟ ਵਿੱਚ, `--no-prompt` ਨੂੰ ਵੀ `--force` ਸਪਸ਼ਟ ਸਹਿਮਤੀ ਵਜੋਂ ਲੋੜੀਂਦਾ ਹੈ। ਵੇਖੋ [Copilot ਹਾਰਨੈੱਸ ਦੀ ਵਰਤੋਂ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) ਮੌਜੂਦਾ ਟੂਲ, ਫ਼ਾਈਲ, ਪਛਾਣ ਅਤੇ ਪ੍ਰੀਵਿਊ ਸੀਮਾਵਾਂ ਲਈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->