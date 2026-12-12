# ਦੋ Foundry prompt runtimes ਨਾਲ ਇੱਕੋ onboarding ਕੰਮ ਚਲਾਓ

ਇੱਕ [ਸੇਵ ਕੀਤਾ prompt agent](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) ਦਾ ਤੁਹਾਡੇ Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਇੱਕ ਨਾਮ ਅਤੇ ਵਰਜਨ ਹੁੰਦਾ ਹੈ। Foundry ਇਸ ਦੀਆਂ ਹਦਾਇਤਾਂ ਚਲਾਉਂਦਾ ਹੈ। ਇਹ Lesson 2 ਦੇ DevUI ਨਮੂਨੇ ਤੋਂ ਵੱਖਰਾ ਹੈ, ਜਿੱਥੇ Python ਮਾਡਲ ਕਾਲਾਂ ਨੂੰ orchestrate ਕਰਦਾ ਹੈ, ਅਤੇ ਇਸ ਤੋਂ ਵੀ ਵੱਖਰਾ ਹੈ [Lesson 4 ਦਾ hosted agent](../../lesson-4-agentdeployment/README.md), ਜਿੱਥੇ Foundry ਚਲਾਉਂਦਾ ਹੈ **ਤੁਹਾਡਾ ਕੋਡ**.

| ਇਹ ਅਜ਼ਮਾਓ | ਧਿਆਨ ਦੇਣ ਵਾਲੀਆਂ ਗੱਲਾਂ |
| --- | --- |
| [ਡਿਫੌਲਟ prompt runtime](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | ਇੱਕ ਵਰਜਨ ਵਾਲਾ agent checklist ਸਵਾਲ ਦਾ ਜਵਾਬ ਦਿੰਦਾ ਹੈ। ਕੋਈ container, custom orchestration ਜਾਂ harness tools ਨਹੀਂ। |
| [Microsoft Copilot harness (ਜਨਤਕ ਪ੍ਰੀਵਿਊ)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | ਫਿਰ ਵੀ ਇਹ ਇੱਕ prompt agent ਹੈ। ਇਹ checklist ਨੂੰ ਆਪਣੇ managed workspace ਵਿੱਚ ਲਿਖ ਸਕਦਾ ਹੈ ਅਤੇ ਅਗਲੀ ਵਾਰੀ ਇਸਨੂੰ ਪੜ੍ਹ ਸਕਦਾ ਹੈ। ਚਲਾਉਣ ਲਈ ਕੋਈ Docker image ਜਾਂ local harness ਨਹੀਂ। |

## 1. ਇੱਕ ਡਿਫੌਲਟ prompt agent ਬਣਾਓ

ਇੰਸਟਾਲ ਕਰੋ [root requirements](../../../../requirements.txt), ਸਾਈਨ ਇਨ ਕਰੋ `az login`, ਅਤੇ ਕਾਪੀ ਕਰੋ [`.env.example`](../../../../.env.example) ਨੂੰ `.env` ਰਿਪੋਜ਼ਟਰੀ ਦੇ root ਵਿੱਚ। ਸੈੱਟ ਕਰੋ `FOUNDRY_PROJECT_ENDPOINT` ਅਤੇ `FOUNDRY_MODEL` ਨੂੰ ਆਪਣੇ **ਪ੍ਰੋਜੈਕਟ** endpoint ਅਤੇ **deployment name**. ਤੁਹਾਡੀ ਪਛਾਣ ਨੂੰ ਉਸ ਪ੍ਰੋਜੈਕਟ ਲਈ **Foundry User** ਪਹੁੰਚ ਦੀ ਲੋੜ ਹੈ।

ਰਿਪੋਜ਼ਟਰੀ ਦੇ root ਤੋਂ:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

ਇਹ ਲੱਭੋ `Created onboarding-…, version …` ਜਿਸ ਤੋਂ ਬਾਅਦ ਇੱਕ ਗੈਰ-ਖਾਲੀ checklist ਹੋਵੇ। ਇਹ script ਵਿਲੱਖਣ ਨਾਮ ਵਾਲਾ agent ਬਣਾਉਂਦੀ ਹੈ, ਇੱਕ conversation ਸ਼ੁਰੂ ਕਰਦੀ ਹੈ, agent ਦੇ Responses endpoint ਨੂੰ ਕਾਲ ਕਰਦੀ ਹੈ ਅਤੇ ਬੰਦ ਹੋਣ ਵੇਲੇ conversation ਅਤੇ ਨਮੂਨਾ agent ਨੂੰ ਮਿਟਾ ਦਿੰਦੀ ਹੈ। SDK ਦਾ `allow_preview=True` ਇਸਨੂੰ ਸਮਰੱਥ ਕਰਦਾ ਹੈ **agent-scoped client**; ਇਹ Copilot harness ਨੂੰ ਸਮਰੱਥ ਨਹੀਂ ਕਰਦਾ। ਇਸ ਕਾਲ ਨਾਲ ਮਾਡਲ ਦੀ ਵਰਤੋਂ ਹੁੰਦੀ ਹੈ। ਜੇ ਤੁਸੀਂ ਸਫ਼ਾਈ ਹੋਣ ਤੋਂ ਪਹਿਲਾਂ ਪ੍ਰਕਿਰਿਆ ਰੋਕ ਦਿਓ, ਤਾਂ Foundry ਵਿੱਚ ਸਿਰਫ਼ ਛਪੇ ਹੋਏ ਨਮੂਨਾ agent ਨੂੰ ਮਿਟਾਓ।

## 2. Managed Copilot harness ਅਜ਼ਮਾਓ (ਜਨਤਕ ਪ੍ਰੀਵਿਊ)

ਵਰਤੋ **ਨਵਾਂ agent ਨਾਮ**: ਇਸ ਪ੍ਰੀਵਿਊ ਦੌਰਾਨ ਮੌਜੂਦਾ agent ਵਰਜਨ ਨੂੰ ਬਦਲ ਕੇ ਤੁਸੀਂ harness ਜੋੜ ਜਾਂ ਹਟਾ ਨਹੀਂ ਸਕਦੇ। ਪਹਿਲਾਂ ਜਾਂਚੋ [ਸਮਰਥਿਤ ਖੇਤਰ ਅਤੇ ਮਾਡਲ](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) । Deployment ਵਿੱਚ reasoning ਅਤੇ tool calling ਦਾ ਸਮਰਥਨ ਹੋਣਾ ਲਾਜ਼ਮੀ ਹੈ; ਆਪਣੇ ਮਾਡਲ ਵਾਲੇ deployments ਸਮਰਥਿਤ ਨਹੀਂ ਹਨ। ਇਸ ਪ੍ਰੀਵਿਊ ਲਈ ਕੋਈ production SLA ਨਹੀਂ ਹੈ।

ਵਰਤੋ **ਮੌਜੂਦਾ learning ਪ੍ਰੋਜੈਕਟ** ਅਤੇ model deployment। ਇੰਸਟਾਲ ਕਰੋ [azd ਅਤੇ Foundry extensions](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), ਸਾਈਨ ਇਨ ਕਰੋ `azd auth login`, ਅਤੇ ਖੋਲ੍ਹੋ `managed-harness` ਟਰਮੀਨਲ ਵਿੱਚ। ਉਸ shell ਲਈ ਪ੍ਰੀਵਿਊ ਸਮਰੱਥ ਕਰੋ:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

Bash ਵਿੱਚ, ਵਰਤੋ `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`। azd ਵਾਤਾਵਰਨ ਨੂੰ ਸਪਸ਼ਟ ਤੌਰ 'ਤੇ ਸੈੱਟ ਕਰੋ: ਇਹ ਰਿਪੋਜ਼ਟਰੀ ਦੇ Python ਤੋਂ ਵੱਖਰਾ ਹੈ `.env`। ਹੇਠਾਂ ਦਿੱਤੇ placeholderਾਂ ਨੂੰ ਆਪਣੀਆਂ ਮੌਜੂਦਾ ਕਦਰਾਂ ਨਾਲ ਬਦਲੋ। ਜੇ `onboarding-checklist` ਪਹਿਲਾਂ ਹੀ ਵਰਤਿਆ ਜਾ ਰਿਹਾ ਹੈ, ਤਾਂ ਸੇਵਾ ਦਾ `name` ਨੂੰ `azure.yaml` deployment ਤੋਂ ਪਹਿਲਾਂ ਇੱਕ ਨਵੇਂ ਨਾਮ 'ਤੇ ਬਦਲੋ।

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

ਪ੍ਰਕਾਸ਼ਿਤ ਵਰਜਨ ਦੀ ਜਾਂਚ ਕਰੋ: ਇਸ ਦੀ ਪਰਿਭਾਸ਼ਾ ਵਿੱਚ ਇਹ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ `kind: prompt`, `harness.type: microsoft_copilot_preview`, ਅਤੇ harness toolset ਵਿੱਚ ਸਿਰਫ਼ ਫ਼ਾਈਲ ਪੜ੍ਹਨ/ਲਿਖਣ ਦੀ ਇਜਾਜ਼ਤ ਸਮਰੱਥ ਹੋਵੇ। ਉਦਾਹਰਨ ਲਈ shell, web access, subagents ਜਾਂ tool connection ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

ਜਵਾਬ ਦੇ trace ਵਿੱਚ ਫ਼ਾਈਲ ਕਾਰਵਾਈਆਂ ਲੱਭੋ, ਸਿਰਫ਼ ਇਹ ਦਾਅਵਾ ਨਹੀਂ ਕਿ ਫ਼ਾਈਲ ਲਿਖੀ ਗਈ। SDK ਆਉਟਪੁੱਟ ਵਿੱਚ, ਇਹ `function_call` ਵਰਗੀਆਂ ਚੀਜ਼ਾਂ ਹਨ `create` ਅਤੇ `view`, ਜਿਨ੍ਹਾਂ ਵਿੱਚੋਂ ਹਰ ਇੱਕ ਤੋਂ ਬਾਅਦ `function_call_output`ਹੁੰਦਾ ਹੈ। ਦੂਜੀ ਵਾਰੀ ਲਈ ਇਹੀ ਵਰਤੋ **ਉਹੀ conversation**. । ਨਵੀਂ conversation ਨੂੰ ਵੱਖਰਾ workspace ਮਿਲਦਾ ਹੈ ਅਤੇ ਉਹ ਫ਼ਾਈਲ ਨਹੀਂ ਦੇਖ ਸਕਦੀ; ਇਹ ਟਿਕਾਊ ਦਸਤਾਵੇਜ਼ ਸਟੋਰੇਜ ਨਹੀਂ ਹੈ। SDK ਕੋਡ ਵਿੱਚ ਹਰ ਬੇਨਤੀ ਲਈ **agent ਦਾ** Responses endpoint ਅਤੇ ਇੱਕ ਸਪਸ਼ਟ conversation ਵਰਤੋ। ਇੱਥੇ ਪ੍ਰੋਜੈਕਟ-ਪੱਧਰੀ Responses endpoint ਇਸ ਦੇ ਬਦਲੇ ਨਹੀਂ ਵਰਤਿਆ ਜਾ ਸਕਦਾ।

Checklist ਨੂੰ ਮੁੜ ਟੈਕਸਟ ਵਜੋਂ ਪੜ੍ਹਨਾ, ਡਾਊਨਲੋਡ ਕਰਨ ਯੋਗ ਫ਼ਾਈਲ ਵਾਪਸ ਕਰਨ ਤੋਂ ਵੱਖਰਾ ਹੈ। ਤਿਆਰ ਕੀਤੀਆਂ ਫ਼ਾਈਲਾਂ ਵਾਪਸ ਕਰਨ ਜਾਂ Toolbox ਵਰਤਣ ਲਈ, **agent ਦੀ ਪਛਾਣ** ਨੂੰ ਵੀ ਪ੍ਰੋਜੈਕਟ 'ਤੇ Foundry User ਦੀ ਲੋੜ ਹੈ; ਸਿਰਫ਼ developer ਨੂੰ ਇਹ ਦੇਣਾ ਕਾਫ਼ੀ ਨਹੀਂ। ਇਸ ਲੈਬ ਨੂੰ ਇਨ੍ਹਾਂ ਵਿੱਚੋਂ ਕਿਸੇ ਵੀ ਸਮਰੱਥਾ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।

ਮੁਕੰਮਲ ਹੋਣ 'ਤੇ, ਚਲਾਓ `azd ai agent delete` ਇਸ ਉਦਾਹਰਨ ਦੀ ਡਾਇਰੈਕਟਰੀ ਵਿੱਚ। ਪੁਸ਼ਟੀ ਵਾਲੇ prompt 'ਤੇ ਟਾਰਗੇਟ ਨਾਮ ਦੀ ਸਮੀਖਿਆ ਕਰੋ; **ਨਾ** ਸਾਂਝੇ ਪ੍ਰੋਜੈਕਟ ਜਾਂ resource group ਨੂੰ ਮਿਟਾਓ। ਕਿਸੇ script ਵਿੱਚ, `--no-prompt` ਨੂੰ ਇਸ ਤਰ੍ਹਾਂ ਵੀ ਲੋੜ ਹੈ `--force` ਸਪਸ਼ਟ ਸਹਿਮਤੀ ਵਜੋਂ। ਵੇਖੋ [Copilot harness ਵਰਤੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) ਮੌਜੂਦਾ tool, ਫ਼ਾਈਲ, ਪਛਾਣ ਅਤੇ ਪ੍ਰੀਵਿਊ ਸੀਮਾਵਾਂ ਲਈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->