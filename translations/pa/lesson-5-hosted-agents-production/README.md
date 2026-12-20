# ਪਾਠ 5: ਪ੍ਰੋਡਕਸ਼ਨ Hosted Agents — ਸਟੋਰੇਜ, ਮੈਮੋਰੀ ਅਤੇ ਗਵਰਨੈਂਸ

ਵਿੱਚ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਤੁਸੀਂ Developer Onboarding
Agent ਨੂੰ ਇੱਕ **Microsoft Foundry Hosted Agent** ਵਜੋਂ ਡਿਪਲੌਇ ਕੀਤਾ ਅਤੇ ਇਸ ਦੇ ਸਾਹਮਣੇ ChatKit ਫਰੰਟਐਂਡ ਰੱਖਿਆ। ਉਸ
ਪਾਠ ਵਿੱਚ ਜਵਾਬ ਮਿਲਿਆ ਸੀ *"ਮੈਂ ਇੱਕ agent ਕਿਵੇਂ ਸ਼ਿਪ ਕਰਾਂ?"*. ਇਹ ਪਾਠ ਅਗਲੇ ਸਵਾਲਾਂ ਦੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ
ਕਿਸੇ ਐਂਟਰਪ੍ਰਾਈਜ਼ ਵਿੱਚ: **ਮੇਰੇ agent ਦਾ ਡੇਟਾ ਕਿੱਥੇ ਸਟੋਰ ਹੁੰਦਾ ਹੈ? ਇਸ ਨੂੰ ਕੌਣ ਕੰਟਰੋਲ ਕਰਦਾ ਹੈ? ਮੈਂ ਪਾਲਣਾ,
ਨੈੱਟਵਰਕਿੰਗ ਅਤੇ ਗਵਰਨੈਂਸ ਦੀਆਂ ਲੋੜਾਂ ਕਿਵੇਂ ਪੂਰੀਆਂ ਕਰਾਂ?**

ਇਸ ਪਾਠ ਦਾ ਸਭ ਤੋਂ ਮਹੱਤਵਪੂਰਨ ਵਿਚਾਰ ਇੱਕ **Hosted Agent** ਅਤੇ ਇੱਕ
**Capability Host** ਵਿਚਲਾ ਫ਼ਰਕ ਹੈ—ਇਹ ਦੋ ਧਾਰਨਾਵਾਂ ਆਸਾਨੀ ਨਾਲ ਗਲਤਫ਼ਹਮੀ ਪੈਦਾ ਕਰ ਸਕਦੀਆਂ ਹਨ, ਪਰ ਬਿਲਕੁਲ ਵੱਖਰੀਆਂ
ਸਮੱਸਿਆਵਾਂ ਹੱਲ ਕਰਦੀਆਂ ਹਨ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਸਮਝਾਉਣਾ ਕਿ ਇੱਕ **Hosted Agent** ਤੁਹਾਨੂੰ ਕੀ ਦਿੰਦਾ ਹੈ (Microsoft ਵੱਲੋਂ ਪ੍ਰਬੰਧਿਤ ਐਗਜ਼ਿਕਿਊਸ਼ਨ) ਅਤੇ ਇਹ ਕੀ **ਨਹੀਂ**.
- ਚੁਣਨਾ ਕਿ ਆਰਕੈਸਟ੍ਰੇਸ਼ਨ ਦਾ ਮਾਲਕ ਕੌਣ ਹੋਵੇਗਾ: prompt agent, Microsoft Copilot harness **(ਪ੍ਰੀਵਿਊ)** ਵਿੱਚ
  Foundry, ਜਾਂ ਤੁਹਾਡਾ hosted-agent ਕੋਡ।
- ਸਮਝਾਉਣਾ ਕਿ ਇੱਕ **Capability Host** ਕੀ ਹੈ ਅਤੇ ਤੁਹਾਨੂੰ ਇਸ ਦੀ ਬਿਲਕੁਲ ਕਦੋਂ ਲੋੜ ਹੁੰਦੀ ਹੈ।
- ਇਨ੍ਹਾਂ ਵਿੱਚੋਂ ਚੁਣਨਾ **ਬੁਨਿਆਦੀ agent ਸੈੱਟਅੱਪ** (Microsoft ਵੱਲੋਂ ਪ੍ਰਬੰਧਿਤ ਸਟੋਰੇਜ) ਅਤੇ **ਮਿਆਰੀ agent ਸੈੱਟਅੱਪ**
  (ਆਪਣੇ Azure ਸਰੋਤ ਲਿਆਓ).
- ਸਮਝਣਾ ਕਿ ਕਿਵੇਂ **ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ, ਫ਼ਾਈਲ ਅੱਪਲੋਡ ਅਤੇ ਵੈਕਟਰ ਸਟੋਰ** ਸੰਭਾਲੇ ਜਾਂਦੇ ਹਨ, ਅਤੇ ਕਿਵੇਂ
  ਉਨ੍ਹਾਂ ਨੂੰ ਆਪਣੇ Azure Cosmos DB, Azure Storage ਅਤੇ Azure AI Search ਵੱਲ ਭੇਜਣਾ ਹੈ।
- ਗਵਰਨੈਂਸ ਕੰਟਰੋਲ ਲਾਗੂ ਕਰਨਾ: ਡੇਟਾ ਸਰਬਭੌਮਤਾ, ਪ੍ਰਾਈਵੇਟ ਨੈੱਟਵਰਕਿੰਗ ਅਤੇ **Hosted MCP ਟੂਲ ਦੀ ਮਨਜ਼ੂਰੀ**.

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. ਪੂਰਾ ਕੀਤਾ ਹੋਇਆ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) — ਤੁਸੀਂ ਇੱਕ hosted agent ਡਿਪਲੌਇ ਕਰ ਚੁੱਕੇ ਹੋ।
2. ਇੱਕ **Microsoft Foundry** ਪ੍ਰੋਜੈਕਟ ਅਤੇ ਸਰੋਤ ਬਣਾਉਣ ਦੀ ਇਜਾਜ਼ਤ ਵਾਲਾ Azure ਖਾਤਾ
   (Cosmos DB, Storage, Azure AI Search) ਅਤੇ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ ਰੋਲ ਨਿਰਧਾਰਤ ਕਰਨ ਦੀ ਇਜਾਜ਼ਤ/ਰਿਸੋਰਸ ਗਰੁੱਪ।
3. **Azure CLI** ਪ੍ਰਮਾਣਿਤ: `az login` (ਅਤੇ `az account set --subscription <id>` ਜੇ ਤੁਹਾਡੇ ਕੋਲ
   ਇੱਕ ਤੋਂ ਵੱਧ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਹਨ).
4. ਜੇ ਤੁਸੀਂ ਵਿਕਲਪਿਕ ਪ੍ਰੋਵੀਜ਼ਨਿੰਗ ਵਿਧੀ ਅਪਣਾਉਂਦੇ ਹੋ, ਤਾਂ **Bicep ਵਾਲਾ Azure CLI** ਅਤੇ
   ਚੁਣੇ ਹੋਏ ਮਾਡਲ, SKU ਅਤੇ ਖੇਤਰ ਲਈ ਕੋਟਾ। ਇਸ ਪਾਠ ਲਈ Python ਪੈਕੇਜ ਇੰਸਟਾਲ ਕਰਨ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।

> ਇਹ ਪਾਠ ਮੁੱਖ ਤੌਰ 'ਤੇ ਧਾਰਨਾਤਮਕ ਹੈ ਅਤੇ ਕੰਟਰੋਲ ਪਲੇਨ 'ਤੇ ਕੇਂਦਰਿਤ ਹੈ। ਤੁਸੀਂ ਕੁਝ ਵੀ
> ਪ੍ਰੋਵੀਜ਼ਨ ਕੀਤੇ ਬਿਨਾਂ ਇਸ ਨੂੰ ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਪੜ੍ਹ ਸਕਦੇ ਹੋ, ਫਿਰ ਜਦੋਂ ਤਿਆਰ ਹੋਵੋ ਤਾਂ
> ਮਿਆਰੀ ਸੈੱਟਅੱਪ ਲਈ ਹੱਥੀਂ ਅਭਿਆਸ ਵਰਤ ਸਕਦੇ ਹੋ।

---

## 1. Hosted Agents: Foundry ਤੁਹਾਡੇ ਲਈ ਕੀ ਪ੍ਰਬੰਧਿਤ ਕਰਦਾ ਹੈ

ਇੱਕ **Hosted Agent** ਉਹ agent ਹੁੰਦਾ ਹੈ ਜਿਸ ਦਾ *ਐਗਜ਼ਿਕਿਊਸ਼ਨ ਵਾਤਾਵਰਣ* ਪੂਰੀ ਤਰ੍ਹਾਂ Microsoft ਵੱਲੋਂ ਪ੍ਰਬੰਧਿਤ ਹੁੰਦਾ ਹੈ
Foundry Agent Service ਵੱਲੋਂ। ਜਦੋਂ ਤੁਸੀਂ hosted agent ਡਿਪਲੌਇ ਕਰਦੇ ਹੋ (ਜਿਵੇਂ ਤੁਸੀਂ ਪਾਠ 4 ਵਿੱਚ ਕੀਤਾ ਸੀ), Foundry ਇਹ ਮੁਹੱਈਆ ਕਰਦਾ ਹੈ:

- **ਕੰਪਿਊਟ** — ਉਹ ਰਨਟਾਈਮ ਜੋ ਤੁਹਾਡੇ agent ਕੋਡ ਅਤੇ ਟੂਲ ਚਲਾਉਂਦਾ ਹੈ।
- **ਕੰਪਿਊਟ ਦਾ ਆਕਾਰ** — Foundry ਸੈਂਡਬਾਕਸ ਦੀ ਵੰਡ ਪ੍ਰਬੰਧਿਤ ਕਰਦਾ ਹੈ; ਪਾਠ 4 ਦੀਆਂ `azure.yaml` ਬੇਨਤੀਆਂ
  ਹਰ ਸੈਂਡਬਾਕਸ ਲਈ CPU ਅਤੇ ਮੈਮੋਰੀ ਦੀਆਂ ਬੇਨਤੀਆਂ ਕਰਦੀਆਂ ਹਨ।
- **ਪਛਾਣ** — agent ਲਈ managed identity, ਤਾਂ ਜੋ ਇਹ secrets ਤੋਂ ਬਿਨਾਂ Azure ਨਾਲ ਪ੍ਰਮਾਣਿਤ ਹੋ ਸਕੇ।
- **ਨਿਰੀਖਣਯੋਗਤਾ** — ਟ੍ਰੇਸਿੰਗ ਅਤੇ ਟੈਲੀਮੈਟਰੀ (ਪਾਠ 3 ਦਾ observability ਭਾਗ ਵੇਖੋ).
- **ਸੈਸ਼ਨ ਪ੍ਰਬੰਧਨ** — ਪਲੇਟਫ਼ਾਰਮ hosted sessions ਦਾ ਪ੍ਰਬੰਧ ਕਰਦਾ ਹੈ। ਕਾਲ ਕਰਨ ਵਾਲਿਆਂ ਨੂੰ ਫਿਰ ਵੀ
  ਗੱਲਬਾਤ ਦੀ ਪਛਾਣ ਕਰਨੀ, ਜਵਾਬਾਂ ਦੀ ਲੜੀ ਜੋੜਨੀ ਜਾਂ ਅਗਲੀ ਵਾਰੀ ਲਈ ਲੋੜੀਂਦਾ ਇਤਿਹਾਸ ਭੇਜਣਾ ਪਵੇਗਾ।

> **ਮੁੱਖ ਗੱਲ:** ਤੁਹਾਨੂੰ **ਨਹੀਂ** ਸਿਰਫ਼ ਇੱਕ Hosted *Agent* ਚਲਾਉਣ ਲਈ Capability Host ਕੌਂਫ਼ਿਗਰ ਕਰਨ ਦੀ ਲੋੜ ਨਹੀਂ।
> Hosted agent Microsoft-ਪ੍ਰਬੰਧਿਤ ਇਨਫ੍ਰਾਸਟ੍ਰਕਚਰ 'ਤੇ ਬਿਨਾਂ ਵਾਧੂ ਸੈੱਟਅੱਪ ਦੇ ਕੰਮ ਕਰਦਾ ਹੈ।

> **ਹੋਸਟਿੰਗ ਵਿਕਲਪ (ਪ੍ਰੀਵਿਊ).** ਮੂਲ ਰੂਪ ਵਿੱਚ Foundry ਕੰਪਿਊਟ ਵੀ ਚਲਾਉਂਦਾ ਹੈ। ਜੇ ਤੁਹਾਡੀ
> ਸੰਸਥਾ ਨੂੰ agent ਵਰਕਲੋਡ ਆਪਣੇ Kubernetes ਸੀਮਾ-ਖੇਤਰ ਦੇ ਅੰਦਰ ਚਲਾਉਣੇ ਲਾਜ਼ਮੀ ਹਨ, ਤਾਂ Foundry
> ਉਸੇ container agent ਨੂੰ ਤੁਹਾਡੇ ਮਾਲਕੀ ਵਾਲੇ **AKS ਕਲੱਸਟਰ 'ਤੇ ਹੋਸਟ ਕਰ ਸਕਦਾ ਹੈ**. ਇਸ ਨਾਲ ਕਲੱਸਟਰ ਦੇ ਕਾਰਜਾਂ ਦੀ ਜ਼ਿੰਮੇਵਾਰੀ ਤੁਹਾਡੇ ਕੋਲ ਆ ਜਾਂਦੀ ਹੈ
> ਅਤੇ ਕੁਝ ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਵੱਖਰੀਆਂ ਹੁੰਦੀਆਂ ਹਨ। ਵੇਖੋ [ਪਾਠ 8](../lesson-8-hosted-agents-on-aks/README.md).

### ਡਿਪਲੌਇ ਕੀਤੇ hosted agent ਦਾ ਸੰਚਾਲਨ

ਪਾਠ 4 ਦੀ **ਸ਼ੁਰੂ ਕੀਤੀ ਡਿਪਲੌਇਮੈਂਟ ਡਾਇਰੈਕਟਰੀ** ਵਿੱਚੋਂ, ਵਰਜਨ ਅਤੇ ਇਸ ਦੇ ਕਾਲ ਕੀਤੇ ਜਾ ਸਕਣ ਵਾਲੇ
ਐਂਡਪੌਇੰਟ ਦੀ ਜਾਂਚ ਕਰੋ। `show` ਦੱਸਦਾ ਹੈ ਕਿ ਵਰਜਨ ਸਰਗਰਮ ਹੈ ਜਾਂ ਨਹੀਂ; `endpoint show` ਦੱਸਦਾ ਹੈ ਕਿ ਕਲਾਇੰਟ ਇਸ ਤੱਕ ਕਿਵੇਂ
ਪਹੁੰਚ ਸਕਦੇ ਹਨ। ਦੋਹਾਂ ਵਿੱਚੋਂ ਕੋਈ ਕਮਾਂਡ ਮਾਡਲ ਨੂੰ ਬੇਨਤੀ ਨਹੀਂ ਭੇਜਦੀ।

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

ਇਸ ਦੀ ਵਰਤੋਂ ਕਰੋ `agent_session_id` ਵੱਲੋਂ ਵਾਪਸ ਕੀਤੇ `create` ਨੂੰ `SESSION_ID` ਹੇਠਾਂ (Bash)ਲਈ। ਇਹ ਸੈਸ਼ਨ
VM-ਅਲੱਗ ਕੀਤਾ ਸੈਂਡਬਾਕਸ ਹੈ, **ਨਹੀਂ** ਟ੍ਰਾਂਸਕ੍ਰਿਪਟ। ਆਮ ਤੌਰ 'ਤੇ ਪਹਿਲੀ ਵਾਰ ਚਲਾਉਣ 'ਤੇ ਤੁਹਾਡੇ ਲਈ ਇੱਕ ਬਣ ਜਾਂਦਾ ਹੈ;
ਪਹਿਲੀ ਬੇਨਤੀ ਤੋਂ ਪਹਿਲਾਂ ਫ਼ਾਈਲ ਰੱਖਣੀ ਹੋਵੇ ਤਾਂ ਸਪਸ਼ਟ ਤੌਰ 'ਤੇ ਇੱਕ ਬਣਾਓ।

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` ਚੱਲ ਰਹੇ ਕੰਪਿਊਟ ਸਰੋਤ ਛੱਡਦਾ ਹੈ ਅਤੇ ਆਮ ਸੈਸ਼ਨ ਦੀਆਂ ਫ਼ਾਈਲਾਂ ਸੰਭਾਲਦਾ ਹੈ; `delete` ਪੱਕੇ ਤੌਰ 'ਤੇ
ਸੈਸ਼ਨ ਅਤੇ ਇਸ ਦੀਆਂ ਫ਼ਾਈਲਾਂ ਮਿਟਾ ਦਿੰਦਾ ਹੈ। ਦੋਹਾਂ ਵਿੱਚੋਂ ਕੋਈ ਵੀ Responses ਗੱਲਬਾਤ ਮਿਟਾਉਣ ਦਾ ਬਦਲ ਨਹੀਂ ਹੈ।
Foundry ਸਕੇਲ ਕਰਦਾ ਹੈ **ਹਰ ਸੈਸ਼ਨ ਮੁਤਾਬਕ**, ਹਰ ਰੈਪਲਿਕਾ ਮੁਤਾਬਕ ਨਹੀਂ: ਪਾਠ 4 ਵਿੱਚ ਨਿਰਧਾਰਤ CPU ਅਤੇ RAM ਲਈ ਬਿਲਿੰਗ ਹੁੰਦੀ ਹੈ
ਹਰ ਸਰਗਰਮ ਸੈਂਡਬਾਕਸ ਲਈ, ਸੁਸਤ ਸਮੇਂ ਸਮੇਤ, ਜਦ ਤੱਕ ਇਹ ਮੁਅੱਤਲ ਨਾ ਹੋ ਜਾਵੇ। ਜਾਂਚੋ [hosted-agent ਦੀ ਖੇਤਰੀ
ਉਪਲਬਧਤਾ ਅਤੇ ਕੀਮਤ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
ਡਿਪਲੌਇਮੈਂਟ ਖੇਤਰ ਚੁਣਨ ਤੋਂ ਪਹਿਲਾਂ। ਇਸ ਅਭਿਆਸ ਲਈ ਕਿਸੇ ਪ੍ਰੀਵਿਊ ਸਵਿੱਚ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।
ਟਾਈਮਰ ਜਾਂ ਇਵੈਂਟ 'ਤੇ agent ਨੂੰ ਆਪਣੇ ਆਪ ਕਾਲ ਕਰਨ ਲਈ ਵੇਖੋ [ਪਾਠ 10: ਰੂਟੀਨ](../lesson-10-routines/README.md) (ਪ੍ਰੀਵਿਊ).
pull-request ਮੁਲਾਂਕਣ ਗੇਟਾਂ, smoke tests, ਪੜਾਅਵਾਰ ਡਿਪਲੌਇਮੈਂਟ ਅਤੇ ਪ੍ਰਮੋਸ਼ਨ ਲਈ ਵੇਖੋ
[ਪਾਠ 13: CI/Agents ਲਈ CD](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent ਜਾਂ Copilot harness?

ਵਿੱਚ [ਪਾਠ 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), ਤੁਸੀਂ ਡਿਪਲੌਇਮੈਂਟ ਦੇ ਵੇਰਵੇ ਚੁਣਨ ਤੋਂ ਪਹਿਲਾਂ agent ਦੀ ਕਿਸਮ ਚੁਣੀ ਸੀ। ਇੱਕ
Hosted Agent **ਦਾ ਸਬੰਧ ਇਸ ਨਾਲ ਹੈ ਕਿ** ਤੁਹਾਡਾ agent ਕਿੱਥੇ ਚੱਲਦਾ ਹੈ *ਪਰ*, ਕਿਸਮ ਅਤੇ ਰਨਟਾਈਮ ਦੀ ਚੋਣ ਇਹ ਵੀ ਤੈਅ ਕਰਦੀ ਹੈ ਕਿ
ਆਰਕੈਸਟ੍ਰੇਸ਼ਨ ਦਾ ਮਾਲਕ ਕੌਣ ਹੈ **Foundry ਹੋਸਟਿੰਗ**. ਦਾ ਮਤਲਬ ਇਹ ਨਹੀਂ ਕਿ ਤੁਹਾਡੇ ਕੰਟਰੋਲ ਦਾ ਪ੍ਰਵਾਹ Foundry ਤੈਅ ਕਰਦਾ ਹੈ।
Foundry ਵਿੱਚ ਚੋਣ

| ਆਰਕੈਸਟ੍ਰੇਸ਼ਨ ਦਾ ਮਾਲਕ ਕੌਣ? | ਤੁਸੀਂ ਕੀ ਸੰਭਾਲਦੇ ਹੋ | ਇਹ ਕਦੋਂ ਚੁਣਨਾ ਹੈ | Prompt agent |
|---|---|---|---|
| **Foundry ਕੌਂਫ਼ਿਗਰ ਕੀਤੇ ਮਾਡਲ ਅਤੇ ਸਮਰਥਿਤ ਟੂਲਾਂ ਦਾ ਤਾਲਮੇਲ ਕਰਦਾ ਹੈ** | ਵਰਜਨਬੱਧ ਪਰਿਭਾਸ਼ਾ: ਮਾਡਲ, ਹਦਾਇਤਾਂ ਅਤੇ ਟੂਲ | ਜਦੋਂ ਕੰਮ ਲਈ ਕੌਂਫ਼ਿਗਰੇਸ਼ਨ ਕਾਫ਼ੀ ਹੋਵੇ | Microsoft Copilot harness ਵਾਲਾ prompt agent |
| **ਪ੍ਰੀਵਿਊ (Microsoft ਪ੍ਰਬੰਧਿਤ ਲੂਪ, ਟੂਲ, ਸਕਿੱਲ, ਸੈਂਡਬਾਕਸ ਵਰਕਸਪੇਸ ਅਤੇ ਅੰਦਰੂਨੀ subagent delegation ਚਲਾਉਂਦਾ ਹੈ)** | prompt-agent ਪਰਿਭਾਸ਼ਾ ਅਤੇ ਸਮੀਖਿਆ ਕੀਤੇ ਟੂਲ ਤੇ ਸਕਿੱਲ | ਜਦੋਂ ਤੁਹਾਨੂੰ ਰਨਟਾਈਮ ਚਲਾਏ ਬਿਨਾਂ ਕਈ ਪੜਾਵਾਂ ਵਾਲੇ ਟੂਲ, ਸਕਿੱਲ, ਫ਼ਾਈਲ ਜਾਂ ਕਮਾਂਡ ਦੇ ਕੰਮ ਦੀ ਲੋੜ ਹੋਵੇ | Hosted agent |
| **ਤੁਸੀਂ ਫਰੇਮਵਰਕ ਅਤੇ ਐਪਲੀਕੇਸ਼ਨ ਕੰਟਰੋਲ ਫ਼ਲੋ ਦੇ ਮਾਲਕ ਹੋ; Foundry ਹੋਸਟਿੰਗ ਪ੍ਰਬੰਧਿਤ ਕਰਦਾ ਹੈ** | ਕੋਡ, ਕੰਟੇਨਰ, ਨਿਰਭਰਤਾਵਾਂ, middleware ਅਤੇ ਰਿਕਵਰੀ ਵਿਹਾਰ | ਜਦੋਂ ਤੁਹਾਨੂੰ ਕਸਟਮ ਸਟੇਟ, ਬ੍ਰਾਂਚਿੰਗ, ਮਨੁੱਖੀ ਮਨਜ਼ੂਰੀਆਂ, ਹੈਂਡਆਫ਼ ਜਾਂ ਬਹੁ-agent ਆਰਕੈਸਟ੍ਰੇਸ਼ਨ ਦੀ ਲੋੜ ਹੋਵੇ | harness ਇੱਕ |

prompt agent ਲਈ ਰਨਟਾਈਮ ਚੋਣ ਹੈ **ਕੋਈ ਹੋਰ agent ਕਿਸਮ ਨਹੀਂ। Prompt agents**, harness ਨਾਲ ਜਾਂ ਇਸ ਤੋਂ ਬਿਨਾਂ Responses API ਰਾਹੀਂ ਕਾਲ ਕੀਤੇ ਜਾਂਦੇ ਹਨ। ਜੇ
ਤੁਹਾਨੂੰ ਪ੍ਰਬੰਧਿਤ ਲੂਪ ਨੂੰ ਕੌਂਫ਼ਿਗਰ ਕਰਨ ਦੀ ਬਜਾਏ ਫਰੇਮਵਰਕ, ਨਿਰਭਰਤਾਵਾਂ ਜਾਂ ਪ੍ਰੋਸੈਸ ਮਾਡਲ ਬਦਲਣਾ
ਹੋਵੇ ਤਾਂ hosted agent ਚੁਣੋ। Hosted agents ਲਈ ਲੰਬੇ ਸਮੇਂ ਤੱਕ ਚੱਲਣ ਵਾਲੀ ਲਚਕਤਾ
28 ਅਕਤੂਬਰ 2026 ਨੂੰ ਆਮ ਤੌਰ 'ਤੇ ਉਪਲਬਧ ਹੋਈ
**ਫਿਰ ਵੀ ਤੁਹਾਡੀ ਐਪਲੀਕੇਸ਼ਨ ਨੂੰ ਚੈਕਪੌਇੰਟ ਅਤੇ ਦੁਹਰੀ ਕਾਰਵਾਈ ਤੋਂ ਸੁਰੱਖਿਆ ਦੀ ਲੋੜ ਹੈ।**; ਸਿਰਫ਼ ਗੱਲਬਾਤ ਬਰਕਰਾਰ ਰੱਖਣ ਨਾਲ ਇਹ ਚਾਲੂ ਨਹੀਂ ਹੁੰਦੀ।
ਮੁੱਖ ਗੱਲ

> **Foundry ਵਿੱਚ Microsoft Copilot harness:** ਪ੍ਰੀਵਿਊ **(ਹੈ। ਇਸ ਨੂੰ ਸਿਰਫ਼)**. agent ਬਣਾਉਣ ਵੇਲੇ ਹੀ ਚੁਣੋ; ਮੌਜੂਦਾ agent 'ਤੇ ਬਦਲਾਅ ਸਮਰਥਿਤ ਨਹੀਂ ਹੈ। ਆਪਣਾ ਮਾਡਲ ਲਿਆਉਣਾ
> ਸਮਰਥਿਤ ਨਹੀਂ ਹੈ, ਅਤੇ Microsoft ਪ੍ਰੋਡਕਸ਼ਨ ਵਰਕਲੋਡ ਲਈ ਇਸ ਪ੍ਰੀਵਿਊ ਰਨਟਾਈਮ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਨਹੀਂ ਕਰਦਾ।
> ਡੇਟਾ ਸੰਬੰਧੀ ਫ਼ੈਸਲੇ ਨੂੰ ਵੱਖਰਾ ਰੱਖੋ।

Capability Hosts **ਹਾਲੇ ਵੀ ਇਹ ਤੈਅ ਕਰਦੇ ਹਨ ਕਿ Agent Service ਦਾ ਸਮਰਥਿਤ** ਡੇਟਾ ਕਿੱਥੇ ਰਹਿੰਦਾ ਹੈ, ਤੁਸੀਂ ਜੋ ਵੀ agent ਕਿਸਮ ਚੁਣੋ; ਇਹ ਆਰਕੈਸਟ੍ਰੇਸ਼ਨ ਇੰਜਣ ਨਹੀਂ ਚੁਣਦੇ।
harness ਦਾ ਗੱਲਬਾਤ ਵਰਕਸਪੇਸ ਟਿਕਾਊ ਆਉਟਪੁੱਟ ਸਟੋਰੇਜ ਦਾ ਬਦਲ ਨਹੀਂ ਹੈ, ਅਤੇ
Capability Host ਹਰ ਸੈਂਡਬਾਕਸ ਫ਼ਾਈਲ ਜਾਂ ਬਾਹਰੀ ਟੂਲ ਦਾ ਡੇਟਾ ਦੂਜੇ ਪਾਸੇ ਭੇਜਣ ਵਾਲਾ ਸਵਿੱਚ ਨਹੀਂ ਹੈ।
ਹਰ ਜੁੜੀ ਸੇਵਾ ਦੀ ਸਟੋਰੇਜ ਅਤੇ ਮਨਜ਼ੂਰੀ ਸੀਮਾ ਦੀ ਸਮੀਖਿਆ ਕਰੋ।
Copilot Studio ਆਪਣੇ ਮਿਆਰੀ harness ਦੇ ਨਾਲ Microsoft Copilot harness ਵੀ ਪੇਸ਼ ਕਰਦਾ ਹੈ।

ਇਸ ਦੀ ਕੁਦਰਤੀ-ਭਾਸ਼ਾ ਲੇਖਨ ਵਿਸ਼ੇਸ਼ਤਾ
ਪ੍ਰੀਵਿਊ **(ਸਕਿੱਲ, hooks, native Code Interpreter ਅਤੇ ਮੈਮੋਰੀ)**, ਪ੍ਰੀਵਿਊ
**(ਦੇ ਆਪਣੇ ਸਮਰਥਨ ਨਿਯਮ ਅਤੇ ਵਰਤੋਂ-ਅਧਾਰਿਤ Copilot Credits ਬਿਲਿੰਗ ਹਨ।)** Studio ਦਾ upgrade
ਪ੍ਰੀਵਿਊ **(ਮੌਜੂਦਾ agent ਨੂੰ ਥਾਂ 'ਤੇ ਬਦਲਣ ਦੀ ਬਜਾਏ ਮਿਆਰੀ agent ਤੋਂ ਇੱਕ ਨਵਾਂ harness agent)** ਬਣਾਉਂਦਾ ਹੈ।
Foundry ਦੀਆਂ ਪ੍ਰੀਵਿਊ ਪਾਬੰਦੀਆਂ ਜਾਂ ਬਿਲਿੰਗ ਸੰਬੰਧੀ ਧਾਰਨਾਵਾਂ ਕਿਸੇ ਹੋਰ ਪਲੇਟਫ਼ਾਰਮ 'ਤੇ ਲਾਗੂ ਨਾ ਕਰੋ।
3. Hosted Agents ਬਨਾਮ Capability Hosts

---

## Hosted Agents ਅਤੇ Capability Hosts ਵੱਖਰੀਆਂ ਸਮੱਸਿਆਵਾਂ ਹੱਲ ਕਰਦੇ ਹਨ

**Hosted Agents.**

**Microsoft-ਪ੍ਰਬੰਧਿਤ ਐਗਜ਼ਿਕਿਊਸ਼ਨ ਵਾਤਾਵਰਣ ਦਿੰਦੇ ਹਨ, ਜਿਸ ਵਿੱਚ ਕੰਪਿਊਟ, ਸਕੇਲਿੰਗ,** ਪਛਾਣ, ਨਿਰੀਖਣਯੋਗਤਾ ਅਤੇ ਸੈਸ਼ਨ ਪ੍ਰਬੰਧਨ ਸ਼ਾਮਲ ਹਨ। Hosted Agent
ਚਲਾਉਣ ਲਈ ਤੁਹਾਨੂੰ Capability Hosts ਦੀ **ਲੋੜ** ਨਹੀਂ ਹੈ।
Capability Hosts

**ਸਿਰਫ਼ ਉਦੋਂ ਲੋੜੀਂਦੇ ਹਨ ਜਦੋਂ ਤੁਸੀਂ ਚਾਹੁੰਦੇ ਹੋ ਕਿ Agent Service** ਗਾਹਕ-ਮਾਲਕੀ ਵਾਲੇ **ਸਰੋਤ
Microsoft-ਪ੍ਰਬੰਧਿਤ ਸਟੋਰੇਜ ਦੀ ਬਜਾਏ ਵਰਤੇ। ਜੇ ਤੁਸੀਂ ਮੂਲ** Microsoft-ਪ੍ਰਬੰਧਿਤ ਸਟੋਰੇਜ, ਵੈਕਟਰ ਖੋਜ ਅਤੇ ਗੱਲਬਾਤ ਦੀ ਸਥਾਈ ਸੰਭਾਲ ਨਾਲ ਸੰਤੁਸ਼ਟ ਹੋ, ਤਾਂ
ਕਿਸੇ Capability Host **ਦੀ ਕੌਂਫ਼ਿਗਰੇਸ਼ਨ ਦੀ ਲੋੜ ਨਹੀਂ
ਜੇ ਤੁਹਾਡੀ ਸੰਸਥਾ ਨੂੰ.**

ਡੇਟਾ ਸਰਬਭੌਮਤਾ, ਪਾਲਣਾ ਕੰਟਰੋਲ ਜਾਂ ਆਪਣੇ **Azure Cosmos DB, Azure Storage Account ਅਤੇ Azure AI Search ਸਰੋਤਾਂ ਵਿੱਚ ਸਟੋਰੇਜ
ਦੀ ਲੋੜ ਹੈ,**, ਤਾਂ
Agent Service ਨੂੰ ਉਨ੍ਹਾਂ ਸਰੋਤਾਂ ਨਾਲ ਜੋੜਨ ਲਈ Capability Hosts ਕੌਂਫ਼ਿਗਰ ਕਰੋ।
ਨੈੱਟਵਰਕਿੰਗ ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਚੁਣੋ: ਬੁਨਿਆਦੀ ਜਾਂ ਮਿਆਰੀ ਸੈੱਟਅੱਪ ਨਾਲ ਪ੍ਰਾਈਵੇਟ ਨੈੱਟਵਰਕਿੰਗ ਸਮਰਥਿਤ ਹੈ,
ਪਰ ਇਹ [ਨੈੱਟਵਰਕਿੰਗ ਲੋੜਾਂ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

ਇੱਕ ਵਾਕ ਵਿੱਚ:

> ਇੱਕ **Hosted Agent** ਦਾ ਸਬੰਧ ਇਸ ਨਾਲ ਹੈ ਕਿ *ਤੁਹਾਡਾ agent ਕਿੱਥੇ ਚੱਲਦਾ ਹੈ*. ਇੱਕ **Capability Host** ਦਾ ਸਬੰਧ ਇਸ ਨਾਲ ਹੈ ਕਿ *ਤੁਹਾਡੇ
> agent ਦਾ ਡੇਟਾ ਕਿੱਥੇ ਰਹਿੰਦਾ ਹੈ*.

| ਚਿੰਤਾ ਦਾ ਵਿਸ਼ਾ | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| ਕੰਪਿਊਟ / ਸਕੇਲਿੰਗ / ਪਛਾਣ | ✅ ਮੁਹੱਈਆ | — |
| ਨਿਰੀਖਣਯੋਗਤਾ / ਟ੍ਰੇਸਿੰਗ | ✅ ਮੁਹੱਈਆ | — |
| ਗੱਲਬਾਤ ਅਤੇ ਥ੍ਰੈੱਡ ਸੈਸ਼ਨ ਪ੍ਰਬੰਧਨ | ✅ ਮੁਹੱਈਆ | ਦੂਜੇ ਸਥਾਨ 'ਤੇ ਭੇਜਦਾ ਹੈ *ਜਿੱਥੇ ਇਹ ਸਟੋਰ ਹੁੰਦਾ ਹੈ* |
| ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ ਕਿੱਥੇ ਸਟੋਰ ਹੁੰਦਾ ਹੈ | ਮੂਲ ਰੂਪ ਵਿੱਚ Microsoft ਵੱਲੋਂ ਪ੍ਰਬੰਧਿਤ | ਤੁਹਾਡਾ Azure Cosmos DB |
| ਅੱਪਲੋਡ ਕੀਤੀਆਂ ਫ਼ਾਈਲਾਂ ਕਿੱਥੇ ਸਟੋਰ ਹੁੰਦੀਆਂ ਹਨ | ਮੂਲ ਰੂਪ ਵਿੱਚ Microsoft ਵੱਲੋਂ ਪ੍ਰਬੰਧਿਤ | ਤੁਹਾਡਾ Azure Storage Account |
| ਵੈਕਟਰ embeddings ਕਿੱਥੇ ਸਟੋਰ ਹੁੰਦੀਆਂ ਹਨ | ਮੂਲ ਰੂਪ ਵਿੱਚ Microsoft ਵੱਲੋਂ ਪ੍ਰਬੰਧਿਤ | ਤੁਹਾਡਾ Azure AI Search |
| Agent ਚਲਾਉਣ ਲਈ ਲੋੜੀਂਦਾ? | ਸਿਰਫ਼ ਜੇ ਤੁਸੀਂ hosted-agent ਕਿਸਮ ਚੁਣਦੇ ਹੋ | ❌ ਨਹੀਂ — ਵਿਕਲਪਿਕ |
| ਡੇਟਾ ਸਰਬਭੌਮਤਾ ਲਈ ਲੋੜੀਂਦਾ / ਆਪਣੀ ਸਟੋਰੇਜ ਲਿਆਉਣਾ? | ❌ ਇਕੱਲਾ ਕਾਫ਼ੀ ਨਹੀਂ | ✅ ਹਾਂ |

---

## 4. ਬੁਨਿਆਦੀ ਬਨਾਮ ਮਿਆਰੀ agent ਸੈੱਟਅੱਪ

Foundry ਡੇਟਾ ਦੀਆਂ ਦੋ ਕੌਂਫ਼ਿਗਰੇਸ਼ਨਾਂ ਨੂੰ **ਬੁਨਿਆਦੀ** ਅਤੇ **ਮਿਆਰੀ** agent ਸੈੱਟਅੱਪ ਕਹਿੰਦਾ ਹੈ।

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### ਬੁਨਿਆਦੀ ਸੈੱਟਅੱਪ ਕਦੋਂ ਵਰਤਣਾ ਹੈ (ਕੋਈ Capability Host ਨਹੀਂ)

- ਵਿਕਾਸ, ਪ੍ਰੋਟੋਟਾਈਪ ਬਣਾਉਣਾ ਅਤੇ ਟੈਸਟਿੰਗ।
- ਅੰਦਰੂਨੀ ਟੂਲ, ਜਿੱਥੇ Microsoft-ਪ੍ਰਬੰਧਿਤ ਸਟੋਰੇਜ ਤੁਹਾਡੀ ਡੇਟਾ-ਸੰਭਾਲ ਨੀਤੀ ਨੂੰ ਪੂਰਾ ਕਰਦੀ ਹੋਵੇ।
- ਜਦੋਂ ਤੁਸੀਂ ਘੱਟ ਤੋਂ ਘੱਟ ਇਨਫ੍ਰਾਸਟ੍ਰਕਚਰ ਨਾਲ ਕਾਰਜਸ਼ੀਲ agent ਬਣਾਉਣ ਦਾ ਸਭ ਤੋਂ ਤੇਜ਼ ਤਰੀਕਾ ਚਾਹੁੰਦੇ ਹੋ।

### ਮਿਆਰੀ ਸੈੱਟਅੱਪ ਕਦੋਂ ਲੋੜੀਂਦਾ ਹੈ (Capability Hosts)

- **ਡੇਟਾ ਸਰਬਭੌਮਤਾ** — Agent Service ਦਾ ਸਮਰਥਿਤ ਡੇਟਾ ਤੁਹਾਡੀ Azure ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਦੇ/ਖੇਤਰ ਵਿੱਚ ਹੀ ਰਹਿਣਾ ਲਾਜ਼ਮੀ ਹੈ।
- **ਸੁਰੱਖਿਆ ਕੰਟਰੋਲ** — ਤੁਹਾਨੂੰ ਆਪਣੇ ਸਟੋਰੇਜ ਖਾਤੇ, ਡੇਟਾਬੇਸ ਅਤੇ ਖੋਜ ਸੇਵਾਵਾਂ ਵਰਤਣੀਆਂ ਲਾਜ਼ਮੀ ਹਨ।
- **ਪਾਲਣਾ** — ਤੁਹਾਡੀਆਂ ਰੈਗੂਲੇਟਰੀ ਜਾਂ ਸੰਸਥਾਗਤ ਲੋੜਾਂ ਇਹ ਤੈਅ ਕਰਦੀਆਂ ਹਨ ਕਿ ਡੇਟਾ ਕਿੱਥੇ ਰਹੇ।

ਸਿਰਫ਼ ਪ੍ਰਾਈਵੇਟ ਨੈੱਟਵਰਕਿੰਗ ਲਈ ਮਿਆਰੀ ਸੈੱਟਅੱਪ ਦੀ ਲੋੜ ਨਹੀਂ। ਬੁਨਿਆਦੀ ਅਤੇ ਮਿਆਰੀ, ਦੋਵੇਂ ਸੈੱਟਅੱਪ
BYO virtual networks ਦਾ ਸਮਰਥਨ ਕਰਦੇ ਹਨ; ਮਿਆਰੀ ਸੈੱਟਅੱਪ ਇਸ ਤੋਂ ਇਲਾਵਾ ਸਮਰਥਿਤ agent ਡੇਟਾ ਤੁਹਾਡੇ ਸਰੋਤਾਂ ਵਿੱਚ ਰੱਖਦਾ ਹੈ।

> **Microsoft ਦੀ ਸਿਫ਼ਾਰਸ਼:** ਵਰਤੋ *ਵੱਖਰੇ* Foundry ਖਾਤੇ/ਮਿਆਰੀ ਅਤੇ
> ਬੁਨਿਆਦੀ ਸੈੱਟਅੱਪ ਲਈ ਪ੍ਰੋਜੈਕਟ। ਜਦੋਂ ਤੁਸੀਂ ਸਟੋਰੇਜ ਬਦਲਦੇ ਹੋ ਤਾਂ ਮੌਜੂਦਾ agent ਪਰਿਭਾਸ਼ਾਵਾਂ, ਫ਼ਾਈਲਾਂ, ਗੱਲਬਾਤਾਂ ਅਤੇ ਵੈਕਟਰ ਸਟੋਰ **ਨਹੀਂ
> ਮਾਈਗ੍ਰੇਟ ਹੁੰਦੇ** । ਆਪਣੇ ਚੱਲ ਰਹੇ ਪਾਠ 4 ਪ੍ਰੋਜੈਕਟ 'ਤੇ ਪ੍ਰਯੋਗ ਨਾ ਕਰੋ।

---

## 5. Capability Hosts ਕਿਵੇਂ ਕੰਮ ਕਰਦੇ ਹਨ

ਇੱਕ **Capability Host** ਇੱਕ ਉਪ-ਸਰੋਤ ਹੈ ਜਿਸ ਨੂੰ ਤੁਸੀਂ **ਦੋ ਸਕੋਪਾਂ**: Foundry **ਖਾਤੇ**
ਅਤੇ Foundry **ਪ੍ਰੋਜੈਕਟ**. 'ਤੇ ਕੌਂਫ਼ਿਗਰ ਕਰਦੇ ਹੋ। ਇਹ Agent Service ਨੂੰ ਦੱਸਦਾ ਹੈ ਕਿ agent ਡੇਟਾ ਕਿੱਥੇ ਸਟੋਰ ਅਤੇ ਪ੍ਰੋਸੈਸ ਕਰਨਾ ਹੈ:
ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ, ਫ਼ਾਈਲ ਅੱਪਲੋਡ ਅਤੇ ਵੈਕਟਰ ਸਟੋਰ।

ਦੋ ਨਿਯਮ ਸਭ ਤੋਂ ਵੱਧ ਮਹੱਤਵ ਰੱਖਦੇ ਹਨ:

1. **ਪ੍ਰੋਜੈਕਟ ਤੋਂ ਪਹਿਲਾਂ ਖਾਤਾ.** ਤੁਸੀਂ ਪ੍ਰੋਜੈਕਟ capability host ਨਹੀਂ ਬਣਾ ਸਕਦੇ, ਜਦ ਤੱਕ
   ਖਾਤਾ-ਪੱਧਰੀ capability host ਪਹਿਲਾਂ ਤੋਂ ਮੌਜੂਦ ਨਾ ਹੋਵੇ।
2. **ਕੌਂਫ਼ਿਗਰੇਸ਼ਨ ਵਿਰਾਸਤ ਵਿੱਚ ਨਹੀਂ ਮਿਲਦੀ.** Agent Service ਅਸਲ ਵਿੱਚ **ਪ੍ਰੋਜੈਕਟ** capability host ਪੜ੍ਹਦਾ ਹੈ ਤਾਂ ਜੋ ਇਹ ਤੈਅ ਕਰੇ ਕਿ ਕਿਹੜੇ ਸਟੋਰੇਜ
   ਗੱਲਬਾਤ ਅਤੇ/ਵੈਕਟਰ ਸਰੋਤ ਵਰਤਣੇ ਹਨ। ਖਾਤਾ-ਪੱਧਰੀ/ਕਨੈਕਸ਼ਨ
   ਆਪਣੇ ਆਪ *ਨਹੀਂ* ਕਿਸੇ ਪ੍ਰੋਜੈਕਟ ਵੱਲੋਂ ਵਰਤੇ ਜਾਂਦੇ—ਪ੍ਰੋਜੈਕਟ capability host ਵਿੱਚ
   ਉਨ੍ਹਾਂ ਦਾ ਸਪਸ਼ਟ ਹਵਾਲਾ ਦੇਣਾ ਲਾਜ਼ਮੀ ਹੈ।

### ਮਿਆਰੀ ਸੈੱਟਅੱਪ ਲਈ ਲੋੜੀਂਦੇ ਕਨੈਕਸ਼ਨ

Capability hosts ਉਹਨਾਂ **ਕਨੈਕਸ਼ਨਾਂ ਦਾ ਹਵਾਲਾ ਦਿੰਦੇ ਹਨ** (ਜੋ ਤੁਹਾਡੇ Foundry ਖਾਤੇ/ਜਾਂ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਬਣਾਏ ਗਏ ਹੋਣ) ਅਤੇ ਜਿਹੜੇ
ਤੁਹਾਡੇ Azure ਸਰੋਤਾਂ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਦੇ ਹੋਣ:

| Capability host ਦੀ ਵਿਸ਼ੇਸ਼ਤਾ | ਕੀ ਸਟੋਰ ਕਰਦਾ ਹੈ | ਤੁਹਾਡਾ Azure ਸਰੋਤ |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agent ਪਰਿਭਾਸ਼ਾਵਾਂ ਅਤੇ ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ | Azure Cosmos DB |
| `storageConnections` | ਫ਼ਾਈਲ ਅੱਪਲੋਡ / blob ਸਟੋਰੇਜ | Azure Storage Account |
| `vectorStoreConnections` | ਪ੍ਰਾਪਤੀ ਲਈ ਵੈਕਟਰ embeddings/ਖੋਜ | Azure AI Search |
| `aiServicesConnections` *(ਵਿਕਲਪਿਕ)* | ਤੁਹਾਡੀਆਂ ਆਪਣੀਆਂ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟਾਂ | Azure OpenAI |

ਹਰ ਕਨੈਕਸ਼ਨ ਵਿੱਚ ਇਹ ਹੋਣਾ ਲਾਜ਼ਮੀ ਹੈ `authType`, `category`, `target` (ਸੇਵਾ ਦਾ **ਐਂਡਪੌਇੰਟ URL**, ਨਾ ਕਿ
ਰਿਸੋਰਸ ID), ਅਤੇ `metadata.ResourceId` (ਪੂਰੀ Azure ਰਿਸੋਰਸ ID) ਭਰੀ ਹੋਈ ਹੋਣੀ ਚਾਹੀਦੀ ਹੈ, ਨਹੀਂ ਤਾਂ Agent Service
ਰਨਟਾਈਮ 'ਤੇ ਸਰੋਤ ਲੱਭ ਨਹੀਂ ਸਕੇਗਾ।

### Capability hosts ਦੀ ਕੌਂਫ਼ਿਗਰੇਸ਼ਨ (ਕੰਟਰੋਲ ਪਲੇਨ)

ਨਵੇਂ ਟੈਸਟ ਵਾਤਾਵਰਣ ਲਈ Microsoft ਦਾ [ਮਿਆਰੀ ਸੈੱਟਅੱਪ Bicep ਟੈਂਪਲੇਟ ਵਰਤੋ](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
ਇਹ ਸਟੋਰੇਜ ਸੇਵਾਵਾਂ ਪ੍ਰੋਵੀਜ਼ਨ ਕਰਦਾ ਜਾਂ ਉਨ੍ਹਾਂ ਨਾਲ ਜੁੜਦਾ ਹੈ, ਕਨੈਕਸ਼ਨ ਅਤੇ ਰੋਲ ਅਸਾਈਨਮੈਂਟ ਕੌਂਫ਼ਿਗਰ ਕਰਦਾ ਹੈ,
ਅਤੇ ਲੋੜੀਂਦੇ ਕ੍ਰਮ ਵਿੱਚ capability hosts ਬਣਾਉਂਦਾ ਹੈ। ਟੈਂਪਲੇਟ ਦੇ ਪੈਰਾਮੀਟਰ **ਇਸ ਤੋਂ**
ਪਹਿਲਾਂ ਪੜ੍ਹੋ: ਸਮਰਥਿਤ `gpt-5.1` ਮਾਡਲ ਵਰਜਨ ਅਤੇ ਆਪਣੇ ਖੇਤਰ ਦੀ ਸਮਰੱਥਾ ਚੁਣੋ, ਇਸ ਦੀ ਬਜਾਏ ਕਿ
ਮੂਲ ਮਾਡਲ ਸਵੀਕਾਰ ਕਰੋ, ਅਤੇ ਵਿਕਲਪਿਕ ਟੈਲੀਮੈਟਰੀ ਸਰੋਤਾਂ ਦੀ ਸਮੀਖਿਆ ਕਰੋ। ਇਸ ਨਾਲ ਖ਼ਰਚਾ ਆ ਸਕਦਾ ਹੈ
ਭਾਵੇਂ ਕੋਈ ਵੀ agent ਨੂੰ ਕਾਲ ਨਾ ਕਰੇ। ਲੋੜ ਪੈਣ 'ਤੇ [ਪ੍ਰਾਈਵੇਟ-ਨੈੱਟਵਰਕ ਸੈੱਟਅੱਪ](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
ਜਨਤਕ-ਨੈੱਟਵਰਕ ਟੈਂਪਲੇਟ ਦੀ ਬਜਾਏ ਵਰਤੋ।

ਹੇਠ ਲਿਖੀਆਂ **Azure Resource Manager** ਬੇਨਤੀਆਂ ਸਿਰਫ਼ ਦੋ capability-host
ਸਰੋਤਾਂ ਨੂੰ ਦਰਸਾਉਂਦੀਆਂ ਹਨ; ਇਹ **ਨਹੀਂ** ਬੈਕਿੰਗ ਸੇਵਾਵਾਂ, ਅਨੁਮਤੀਆਂ ਜਾਂ ਕਨੈਕਸ਼ਨ ਬਣਾਉਂਦੀਆਂ। ਪਹਿਲਾਂ
ਬਣਾਓ **ਖਾਤਾ** capability host ਅਤੇ ਸਫਲ ਪ੍ਰੋਵਿਜ਼ਨਿੰਗ ਦੀ ਉਡੀਕ ਕਰੋ:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

ਫਿਰ ਬਣਾਓ **ਪ੍ਰੋਜੈਕਟ** capability host, ਜੋ ਤੁਹਾਡੇ ਕਨੈਕਸ਼ਨਾਂ ਦਾ ਹਵਾਲਾ ਦਿੰਦਾ ਹੈ:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **ਯਾਦ ਰੱਖਣ ਵਾਲੀਆਂ ਪਾਬੰਦੀਆਂ:**
> - **ਹਰ scope ਲਈ ਇੱਕ capability host.** ਉਸੇ scope ਵਿੱਚ ਦੂਜਾ ਬਣਾਉਣ 'ਤੇ ਇਹ ਵਾਪਸ ਕਰਦਾ ਹੈ `409 Conflict`.
> - **ਕੋਈ ਅੱਪਡੇਟ ਨਹੀਂ.** ਸੰਰਚਨਾ ਬਦਲਣ ਲਈ ਤੁਹਾਨੂੰ **capability host ਨੂੰ ਮਿਟਾ ਕੇ ਦੁਬਾਰਾ ਬਣਾਉਣਾ** ਪਵੇਗਾ।
> - **ਮਿਟਾਉਣਾ ਵਿਨਾਸ਼ਕਾਰੀ ਹੈ.** capability host ਮਿਟਾਉਣ ਨਾਲ ਏਜੰਟਾਂ ਦੀਆਂ ਫ਼ਾਈਲਾਂ ਤੱਕ ਪਹੁੰਚ ਹਟ ਜਾਂਦੀ ਹੈ,
>   ਉਹਨਾਂ ਗੱਲਬਾਤਾਂ ਅਤੇ ਵੈਕਟਰ ਸਟੋਰਾਂ ਤੱਕ ਵੀ, ਜਿਨ੍ਹਾਂ ਵੱਲ ਇਹ ਇਸ਼ਾਰਾ ਕਰਦਾ ਸੀ।

### ਜਾਂਚੋ ਕਿ ਇਹ ਕੰਮ ਕਰਦਾ ਹੈ

ਸੰਰਚਨਾ ਤੋਂ ਬਾਅਦ, ਇੱਕ ਟੈਸਟ ਗੱਲਬਾਤ ਚਲਾਓ ਅਤੇ ਪੁਸ਼ਟੀ ਕਰੋ ਕਿ:

- ਗੱਲਬਾਤਾਂ ਇੱਥੇ ਦਿਖਾਈ ਦਿੰਦੀਆਂ ਹਨ **ਤੁਹਾਡੇ Azure Cosmos DB ਵਿੱਚ**.
- ਅੱਪਲੋਡ ਕੀਤੀਆਂ ਫ਼ਾਈਲਾਂ ਇੱਥੇ ਦਿਖਾਈ ਦਿੰਦੀਆਂ ਹਨ **ਤੁਹਾਡੇ Azure Storage ਖਾਤੇ ਵਿੱਚ**.
- ਵੈਕਟਰ ਡੇਟਾ ਇੱਥੇ ਦਿਖਾਈ ਦਿੰਦਾ ਹੈ **ਤੁਹਾਡੇ Azure AI Search ਇੰਡੈਕਸ ਵਿੱਚ**.

---

## 6. ਮੈਮੋਰੀ ਅਤੇ ਸੰਦਰਭ ਪ੍ਰਬੰਧਨ

"ਸੈਸ਼ਨ ਪ੍ਰਬੰਧਨ" (Hosted Agent ਦੀ ਵਿਸ਼ੇਸ਼ਤਾ) ਅਤੇ "ਥ੍ਰੈੱਡ ਕਿੱਥੇ ਸਟੋਰ ਕੀਤੇ ਜਾਂਦੇ ਹਨ" (Capability Host ਦੀ
ਚਿੰਤਾ) ਮਿਲ ਕੇ ਤੁਹਾਡੇ ਏਜੰਟ ਨੂੰ **ਮੈਮੋਰੀ**:

- ਇੱਕ Foundry **ਗੱਲਬਾਤ** ਵਿੱਚ ਕ੍ਰਮਬੱਧ ਚੈਟ ਆਈਟਮ ਹੁੰਦੇ ਹਨ। ਇਸ ਦੇ ਵਿਕਲਪ ਵਜੋਂ Responses API
  ਰਾਹੀਂ ਕਾਲਾਂ ਨੂੰ ਲੜੀਵਾਰ ਜੋੜ ਸਕਦੀ ਹੈ `previous_response_id`, ਜਿਵੇਂ Lesson 4 ਦੇ ਸਮੋਕ ਟੈਸਟਾਂ ਵਿੱਚ। ਇਹ
  ਮਨਮਾਨੀ ਪ੍ਰਕਿਰਿਆ ਸਥਿਤੀ ਸਟੋਰ ਕਰਨ ਜਾਂ ਪਿਛਲੀਆਂ ਸਾਰੀਆਂ ਚੈਟਾਂ ਯਾਦ ਰੱਖਣ ਵਰਗਾ ਨਹੀਂ ਹੈ।
- ਵਿੱਚ **ਮੂਲ ਸੈਟਅੱਪ**, ਥ੍ਰੈੱਡ/ਦੀ ਗੱਲਬਾਤ ਸਥਿਤੀ Microsoft-ਪ੍ਰਬੰਧਿਤ ਸਟੋਰੇਜ ਵਿੱਚ ਰਹਿੰਦੀ ਹੈ।
- ਵਿੱਚ **ਮਿਆਰੀ ਸੈਟਅੱਪ**, ਉਹੀ ਸਥਿਤੀ ਇੱਥੇ ਸੁਰੱਖਿਅਤ ਕੀਤੀ ਜਾਂਦੀ ਹੈ **ਤੁਹਾਡੇ Azure Cosmos DB ਵਿੱਚ** ਰਾਹੀਂ
  `threadStorageConnections` — ਜਿਸ ਨਾਲ ਤੁਹਾਨੂੰ ਟਿਕਾਊ, ਪੁੱਛਗਿੱਛ-ਯੋਗ ਅਤੇ ਤੁਹਾਡੇ ਨਿਯੰਤਰਣ ਹੇਠ ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ ਮਿਲਦਾ ਹੈ।

Lesson 4 ਦਾ **ChatKit ਥ੍ਰੈੱਡ** ਬੈਕਐਂਡ ਦੇ SQLite ਡੇਟਾਬੇਸ ਵਿੱਚ ਇੱਕ ਵੱਖਰਾ ਰਿਕਾਰਡ ਹੈ। ਇਸ ਦੇ
ਹਾਲੀਆ ਆਈਟਮਾਂ ਅਗਲੀ ਬੇਨਤੀ 'ਤੇ ਮੁੜ ਚਲਾਈਆਂ ਜਾਂਦੀਆਂ ਹਨ। Capability Host **ਨਹੀਂ** ਉਸ
ਡੇਟਾਬੇਸ, ਟ੍ਰੇਸ, MCP ਟ੍ਰੈਫ਼ਿਕ ਜਾਂ ਬਾਹਰੀ ਟੂਲ ਡੇਟਾ ਨੂੰ Cosmos DB ਵਿੱਚ ਲਿਜਾਂਦਾ। ਰਿਟੈਨਸ਼ਨ, ਪਹੁੰਚ ਅਤੇ ਮਿਟਾਉਣ ਦੀਆਂ ਨੀਤੀਆਂ ਬਣਾਉਂਦੇ ਸਮੇਂ ਉਹਨਾਂ ਕਾਪੀਆਂ ਦਾ
ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਹਿਸਾਬ ਰੱਖੋ।

**ਲੰਬੇ ਸਮੇਂ ਦੀ ਮੈਮੋਰੀ (ਪੂਰਵਦਰਸ਼ਨ).** ਇੱਕ ਗੱਲਬਾਤ ਇੱਕ ਚੈਟ ਯਾਦ ਰੱਖਦੀ ਹੈ। ਵੱਖ-ਵੱਖ ਗੱਲਬਾਤਾਂ ਦੌਰਾਨ ਵਰਤੋਂਕਾਰ ਦੇ ਤੱਥ ਯਾਦ ਰੱਖਣ ਲਈ
Foundry memory store ਵਰਤੋ, ਜਿਸ ਬਾਰੇ
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. ਪ੍ਰਸ਼ਾਸਨ ਅਤੇ ਸੁਰੱਖਿਆ ਜਾਂਚ-ਸੂਚੀ

ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਨੂੰ ਪ੍ਰੋਟੋਟਾਈਪ ਤੋਂ ਉਤਪਾਦਨ ਵਿੱਚ ਲਿਜਾਂਦੇ ਸਮੇਂ ਇਹ ਜਾਂਚ-ਸੂਚੀ ਵਰਤੋ:

- [ ] **ਏਜੰਟ ਦੀ ਕਿਸਮ ਅਤੇ ਰਨਟਾਈਮ ਦੀ ਚੋਣ ਦਰਜ ਕਰੋ;** ਪੂਰਵਦਰਸ਼ਨ ਵਾਲੇ ਰਨਟਾਈਮ, ਜਿਵੇਂ
      Microsoft Copilot harness **(ਪੂਰਵਦਰਸ਼ਨ)** ਨੂੰ Foundry ਵਿੱਚ ਉਤਪਾਦਨ ਲਈ ਨਾ ਵਰਤੋ।
- [ ] **ਮੂਲ ਅਤੇ ਮਿਆਰੀ ਸੈਟਅੱਪ ਵਿੱਚੋਂ ਚੁਣੋ** §4 ਦੇ ਸਵਾਲਾਂ ਦੀ ਮਦਦ ਨਾਲ — ਫ਼ੈਸਲਾ ਦਰਜ ਕਰੋ।
- [ ] **ਡੇਟਾ ਸੰਪ੍ਰਭੁਤਾ:** ਜੇ ਲੋੜ ਹੋਵੇ, ਤਾਂ Capability Hosts ਨੂੰ ਇਸ ਤਰ੍ਹਾਂ ਸੰਰਚਿਤ ਕਰੋ ਕਿ ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ
      (Cosmos DB)ਵਿੱਚ, ਫ਼ਾਈਲਾਂ (Storage)ਵਿੱਚ ਅਤੇ ਵੈਕਟਰ (AI Search) ਤੁਹਾਡੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ/ਦੇ ਖੇਤਰ ਵਿੱਚ ਹੀ ਰਹਿਣ।
- [ ] **ਨਿੱਜੀ ਨੈੱਟਵਰਕਿੰਗ:** ਮੂਲ ਜਾਂ
      ਮਿਆਰੀ ਸੈਟਅੱਪ ਲਈ ਸਮਰਥਿਤ BYO ਵਰਚੁਅਲ-ਨੈੱਟਵਰਕ ਸੰਰਚਨਾ ਚੁਣੋ ਅਤੇ ਇਹ ਮੰਨਣ ਦੀ ਬਜਾਏ ਕਿ ਸਾਰਾ ਟੂਲ ਟ੍ਰੈਫ਼ਿਕ ਤੁਹਾਡੇ ਨੈੱਟਵਰਕ ਦੇ ਅੰਦਰ ਰਹਿੰਦਾ ਹੈ, ਬਾਹਰ ਜਾਣ ਵਾਲੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਦੀ ਸਮੀਖਿਆ ਕਰੋ
      ਕਿ ਇਹ ਤੁਹਾਡੇ ਨੈੱਟਵਰਕ ਦੇ ਅੰਦਰ ਹੀ ਰਹਿੰਦਾ ਹੈ।
- [ ] **RBAC:** ਘੱਟੋ-ਘੱਟ ਲੋੜੀਂਦੀਆਂ ਅਨੁਮਤੀਆਂ ਦਿਓ। Capability Hosts ਬਣਾਉਣ ਲਈ **Contributor** ਦੀ ਭੂਮਿਕਾ
      Foundry ਖਾਤੇ 'ਤੇ ਲੋੜੀਂਦੀ ਹੈ; ਤੁਹਾਡੇ Azure ਸਰੋਤਾਂ ਤੱਕ ਪਹੁੰਚ ਦੇਣ ਲਈ **User Access Administrator**
      ਜਾਂ **Owner**.
- [ ] **ਹੋਸਟ ਕੀਤੇ MCP ਟੂਲ ਦਾ ਪ੍ਰਸ਼ਾਸਨ:** ਹਰੇਕ MCP ਸਰਵਰ ਦੀ ਸਮੀਖਿਆ ਕਰੋ ਜਿਸਨੂੰ ਤੁਹਾਡਾ ਏਜੰਟ ਕਾਲ ਕਰ ਸਕਦਾ ਹੈ ਅਤੇ ਇੱਕ
      **ਮਨਜ਼ੂਰੀ ਮੋਡ** (§8 ਵੇਖੋ)ਸੈੱਟ ਕਰੋ। ਕਿਸੇ ਅਣ-ਸਮੀਖਿਆ ਕੀਤੇ ਬਾਹਰੀ ਟੂਲ ਨੂੰ ਉਤਪਾਦਨ ਏਜੰਟ ਸਾਹਮਣੇ ਕਦੇ ਨਾ ਰੱਖੋ।
- [ ] **ਨਿਗਰਾਨੀਯੋਗਤਾ:** ਪੁਸ਼ਟੀ ਕਰੋ ਕਿ ਟ੍ਰੇਸਿੰਗ/ਟੈਲੀਮੈਟਰੀ ਚਾਲੂ ਹੈ (Lesson 3 ਵਿੱਚ) ਤਾਂ ਜੋ ਤੁਸੀਂ ਟੂਲ ਕਾਲਾਂ ਦਾ ਆਡਿਟ ਕਰ ਸਕੋ।
- [ ] **ਲਾਗਤ:** BYO ਸਰੋਤਾਂ (Cosmos DB, AI Search, Storage) ਦਾ ਬਿਲ *ਤੁਹਾਡੀ* ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਨੂੰ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ —
      ਉਹਨਾਂ ਦਾ ਆਕਾਰ ਨਿਰਧਾਰਤ ਕਰੋ ਅਤੇ ਨਿਗਰਾਨੀ ਕਰੋ। ਮੂਲ ਸੈਟਅੱਪ ਵਿੱਚ ਸਟੋਰੇਜ ਪ੍ਰਬੰਧਿਤ ਸੇਵਾ ਵਿੱਚ ਸ਼ਾਮਲ ਹੁੰਦੀ ਹੈ।

---

## 8. ਹੋਸਟ ਕੀਤੇ MCP ਟੂਲ ਅਤੇ ਮਨਜ਼ੂਰੀ ਵਰਕਫ਼ਲੋ

Lesson 4 ਦਾ Developer Onboarding Agent ਪਹਿਲਾਂ ਹੀ ਇੱਕ **Hosted MCP tool** ਵਰਤਦਾ ਹੈ —
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) — ਜਿਸਨੂੰ ਇਸ ਤਰ੍ਹਾਂ ਜੋੜਿਆ ਗਿਆ ਹੈ:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

ਇਹ **Model Context Protocol (MCP)** ਇੱਕ ਖੁੱਲ੍ਹਾ ਮਿਆਰ ਹੈ ਜੋ ਏਜੰਟ ਨੂੰ ਖੋਜ ਕਰਨ ਅਤੇ ਕਾਲ ਕਰਨ ਦਿੰਦਾ ਹੈ
ਇਕਸਾਰ ਇੰਟਰਫ਼ੇਸ ਰਾਹੀਂ ਬਾਹਰੀ ਟੂਲਾਂ ਨੂੰ। **ਹੋਸਟ ਕੀਤੇ MCP ਟੂਲ** Foundry ਨੂੰ ਇੱਕ MCP ਸਰਵਰ ਨੂੰ
ਏਜੰਟ ਦੀ ਥਾਂ ਕਾਲ ਕਰਨ ਦਿੰਦੇ ਹਨ। ਉਤਪਾਦਨ ਵਿੱਚ ਪ੍ਰਸ਼ਾਸਨ ਦੇ ਦੋ ਸਾਧਨ ਮਹੱਤਵਪੂਰਨ ਹਨ:

- **`approval_mode`** — ਇਹ ਨਿਯੰਤਰਿਤ ਕਰਦਾ ਹੈ ਕਿ ਕੀ ਮਨੁੱਖੀ/ਕਾਲ ਕਰਨ ਵਾਲੇ ਨੂੰ ਹਰ ਟੂਲ ਕਾਲ ਦੀ ਮਨਜ਼ੂਰੀ ਦੇਣੀ ਲਾਜ਼ਮੀ ਹੈ।
  - `never_require` Microsoft Learn ਵਰਗੇ ਭਰੋਸੇਯੋਗ, ਸਿਰਫ਼-ਪੜ੍ਹਨ ਵਾਲੇ ਸਰਵਰ ਲਈ ਸੁਵਿਧਾਜਨਕ ਹੈ।
  - ਜਿਹੜੇ ਸਰਵਰ **ਲਿਖ** ਸਕਦੇ ਹਨ ਜਾਂ ਸੰਵੇਦਨਸ਼ੀਲ ਸਿਸਟਮਾਂ ਤੱਕ ਪਹੁੰਚ ਸਕਦੇ ਹਨ, ਉਹਨਾਂ ਲਈ ਮਨਜ਼ੂਰੀ ਲਾਜ਼ਮੀ ਕਰੋ ਤਾਂ ਜੋ ਕਾਲ
    ਚੱਲਣ ਤੋਂ ਪਹਿਲਾਂ ਸਮੀਖਿਆ ਕੀਤੀ ਜਾਵੇ। ਇਹ ਤੁਹਾਡਾ **ਮਨਜ਼ੂਰੀ ਵਰਕਫ਼ਲੋ**.
- **ਸਰਵਰ ਅਨੁਮਤੀ-ਸੂਚੀ** — ਸਿਰਫ਼ ਉਹਨਾਂ MCP ਸਰਵਰਾਂ ਨਾਲ ਜੁੜੋ ਜਿਨ੍ਹਾਂ ਦੀ ਤੁਸੀਂ ਸਮੀਖਿਆ ਕੀਤੀ ਹੈ ਅਤੇ ਜਿਨ੍ਹਾਂ 'ਤੇ ਭਰੋਸਾ ਕਰਦੇ ਹੋ। MCP
  URL ਨੂੰ ਕਿਸੇ ਹੋਰ ਉਤਪਾਦਨ ਨਿਰਭਰਤਾ ਵਾਂਗ ਸਮਝੋ।

> **ਡਿਜ਼ਾਈਨ ਅਭਿਆਸ:** ਕਾਗਜ਼ 'ਤੇ ਨੀਤੀ ਨੂੰ ਬਦਲ ਕੇ `always_require`ਕਰੋ। ਤੁਸੀਂ ਕਿੱਥੇ ਦਿਖਾਓਗੇ
> ਟੂਲ ਦਾ ਨਾਮ ਅਤੇ ਆਰਗੂਮੈਂਟ, ਸਮੀਖਿਅਕ ਦੀ ਪਛਾਣ ਦੀ ਪੁਸ਼ਟੀ ਕਿਵੇਂ ਕਰੋਗੇ ਅਤੇ ਉਸਦੀ ਮਨਜ਼ੂਰੀ ਜਾਂ ਅਸਵੀਕਾਰਤਾ
> ਏਜੰਟ ਨੂੰ ਕਿਵੇਂ ਭੇਜੋਗੇ? Lesson 4 ਦਾ ਸਿਰਫ਼-ਟੈਕਸਟ ChatKit ਅਡੈਪਟਰ ਇਸ ਰਾਊਂਡ ਟ੍ਰਿਪ ਨੂੰ **ਲਾਗੂ** ਨਹੀਂ ਕਰਦਾ;
> ਸਿਰਫ਼ ਫ਼ਲੈਗ ਬਦਲਣ ਨਾਲ ਪੁਸ਼ਟੀਕਰਨ UI ਨਹੀਂ ਬਣੇਗਾ।

---

## ਕੀ ਪ੍ਰਮਾਣਿਤ ਕੀਤਾ ਗਿਆ

10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚਿਆ ਗਿਆ, `azd` 1.40.2 ਅਤੇ `azure.ai.agents` 1.3.1 ਨਾਲ, ਇੱਕ ਅਸਥਾਈ
Microsoft Foundry ਪ੍ਰੋਜੈਕਟ ਅਤੇ Lesson 4 ਏਜੰਟ ਵਰਤ ਕੇ।

- **ਸਿੱਧਾ ਚਲਾਇਆ:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ਅਤੇ `delete --force`.
- **CLI ਦੀ ਬਜਾਏ SDK ਰਾਹੀਂ ਸਿੱਧਾ ਚਲਾਓ:** ਸੈਸ਼ਨ ਬਣਾਉਣ, ਸੂਚੀਬੱਧ ਕਰਨ ਅਤੇ ਦਿਖਾਉਣ ਲਈ। ਟੈਸਟ ਮਸ਼ੀਨ 'ਤੇ ਸਾਈਨ-ਇਨ ਵਿੱਚ ਦੇਰੀ ਕਾਰਨ ਬਰਾਬਰ ਦੀਆਂ
  ਕਾਲਾਂ `azd ai agent sessions create`, `list` ਅਤੇ `show` ਵਾਰ-ਵਾਰ ਅਸਫਲ ਹੋਈਆਂ, ਇਸ ਲਈ
  ਵਿੱਚ ਦਿੱਤੀਆਂ ਸਹੀ ਕਮਾਂਡਾਂ [ਤੈਨਾਤ ਕੀਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਨੂੰ ਚਲਾਉਣਾ](#operate-a-deployed-hosted-agent) ਉਹਨਾਂ ਤਿੰਨ ਸਬਕਮਾਂਡਾਂ ਲਈ
  ਸਿੱਧੇ ਤੌਰ 'ਤੇ ਪ੍ਰਮਾਣਿਤ ਨਹੀਂ ਹਨ (ਹਾਲਾਂਕਿ ਉਹ CLI ਮਦਦ ਵਿੱਚ ਮੌਜੂਦ ਹਨ).
- **ਨਹੀਂ ਚਲਾਇਆ:** Capability Hosts ਵਾਲਾ ਮਿਆਰੀ ਸੈਟਅੱਪ (ਭਾਗ 3 ਤੋਂ 5)ਵਿੱਚ, ਆਪਣਾ ਸਟੋਰੇਜ ਲਿਆਉਣਾ ਅਤੇ
  ਪ੍ਰਸ਼ਾਸਨ ਜਾਂਚ-ਸੂਚੀ ਸ਼ਾਮਲ ਹਨ। ਇਹਨਾਂ ਭਾਗਾਂ ਨੂੰ ਡਿਜ਼ਾਈਨ ਮਾਰਗਦਰਸ਼ਨ ਸਮਝੋ ਅਤੇ ਆਪਣੇ ਵਾਤਾਵਰਣ ਵਿੱਚ ਚਲਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਹਰ ਕਮਾਂਡ ਨੂੰ ਲਿੰਕ ਕੀਤੇ
  Learn ਪੰਨੇ ਨਾਲ ਮਿਲਾ ਕੇ ਜਾਂਚੋ।

---

## ਹੱਥੀਂ ਕਰਨ ਵਾਲੇ ਅਭਿਆਸ

1. **ਸਥਿਤੀ ਦਾ ਵਰਗੀਕਰਨ ਕਰੋ.** ਹਰ ਸਥਿਤੀ ਲਈ ਫ਼ੈਸਲਾ ਕਰੋ ਕਿ ਇਹ *ਮੂਲ* ਜਾਂ *ਮਿਆਰੀ* ਸੈਟਅੱਪ ਹੈ ਅਤੇ ਕਾਰਨ ਦੱਸੋ:
   (a) ਇੱਕ ਹੈਕਾਥਾਨ ਡੈਮੋ, (b) PII ਸੰਭਾਲਣ ਵਾਲਾ ਸਿਹਤ ਸੰਭਾਲ ਆਨਬੋਰਡਿੰਗ ਸਹਾਇਕ, (c) ਇੱਕ ਅੰਦਰੂਨੀ
   FAQ ਬੋਟ, (d) ਇੱਕ ਬੈਂਕ ਏਜੰਟ ਜਿਸਨੂੰ ਸਾਰਾ ਡੇਟਾ ਖੇਤਰ ਦੇ ਅੰਦਰ ਰੱਖਣਾ ਲਾਜ਼ਮੀ ਹੈ।
2. **ਸਟੋਰੇਜ ਦਾ ਨਕਸ਼ਾ ਬਣਾਓ.** Lesson 4 ਦੇ ਏਜੰਟ ਲਈ, ਦੱਸੋ ਕਿ ਕਿਹੜੀ capability-host ਵਿਸ਼ੇਸ਼ਤਾ ਇਹ ਸਟੋਰ ਕਰੇਗੀ
   ਇਸਦਾ (a) ਚੈਟ ਇਤਿਹਾਸ, (b) ਅੱਪਲੋਡ ਕੀਤੀਆਂ ਕਰਮਚਾਰੀ ਫ਼ਾਈਲਾਂ, (c) ਵੈਕਟਰ ਐਂਬੈਡਿੰਗਾਂ।
3. **ਮਨਜ਼ੂਰੀ ਵਰਕਫ਼ਲੋ ਡਿਜ਼ਾਈਨ ਕਰੋ.** ਏਜੰਟ ਵਿੱਚ ਇੱਕ ਕਾਲਪਨਿਕ "Jira ਟਿਕਟ ਬਣਾਓ" MCP ਟੂਲ ਸ਼ਾਮਲ ਕਰੋ।
   ਤੁਸੀਂ `approval_mode` ਕੀ ਵਰਤੋਗੇ ਅਤੇ ਕਿਉਂ?
4. **ਲਾਗਤ ਦਾ ਸਮਝੌਤਾ.** ਉੱਚ ਟ੍ਰੈਫ਼ਿਕ ਵਾਲੇ ਏਜੰਟ ਲਈ ਮੂਲ ਤੋਂ
   ਮਿਆਰੀ ਸੈਟਅੱਪ ਵੱਲ ਜਾਣ ਦੇ ਲਾਗਤੀ ਅਸਰਾਂ ਬਾਰੇ ਦੋ ਜਾਂ ਤਿੰਨ ਵਾਕ ਲਿਖੋ।
5. **ਸਥਿਤੀ ਦਾ ਵਰਗੀਕਰਨ ਕਰੋ: prompt agent, prompt agent + Copilot harness ਜਾਂ hosted agent.**
   ਇਹਨਾਂ ਲਈ ਚੁਣੋ: (a) ਸਮਰਥਿਤ ਖੋਜ ਟੂਲ ਵਰਤਣ ਵਾਲਾ FAQ, (b) ਇੱਕ ਸਿਰਫ਼-ਪੂਰਵਦਰਸ਼ਨ ਪ੍ਰਯੋਗ ਜੋ ਖੋਜ ਕਰਦਾ ਹੈ
   skills ਅਤੇ shell ਕਮਾਂਡਾਂ ਨਾਲ ਫ਼ਾਈਲਾਂ ਵਿੱਚ, ਅਤੇ (c) ਕਸਟਮ ਵਾਲਾ ਉਤਪਾਦਨ ਆਨਬੋਰਡਿੰਗ ਵਰਕਫ਼ਲੋ
   ਮਿਡਲਵੇਅਰ, ਮਨਜ਼ੂਰੀਆਂ ਅਤੇ ਮਾਹਰਾਂ ਵੱਲ ਹਵਾਲਿਆਂ ਨਾਲ। ਸਮਝਾਓ ਕਿ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ ਦੀ ਜ਼ਿੰਮੇਵਾਰੀ ਕਿਸਦੀ ਹੈ ਅਤੇ ਕਿਉਂ
   Microsoft Copilot harness **(ਪੂਰਵਦਰਸ਼ਨ)** Foundry ਵਿੱਚ ਉਤਪਾਦਨ ਲਈ ਢੁੱਕਵਾਂ ਵਿਕਲਪ ਨਹੀਂ ਹੈ।

---

## ਸਰੋਤ

- [ਮਿਆਰੀ ਸੈਟਅੱਪ Bicep ਟੈਂਪਲੇਟ ਅਤੇ ਪੂਰਵ-ਲੋੜਾਂ](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [ਮਿਆਰੀ ਏਜੰਟ ਸੈਟਅੱਪ (ਬਿਲਟ-ਇਨ ਐਂਟਰਪ੍ਰਾਈਜ਼ ਤਿਆਰੀ)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [ਆਪਣੇ ਸਰੋਤ ਵਰਤੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [ਆਪਣਾ ਏਜੰਟ ਵਾਤਾਵਰਣ ਸੈੱਟ ਅੱਪ ਕਰੋ (ਮੂਲ ਬਨਾਮ ਮਿਆਰੀ)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service ਲਈ ਨਿੱਜੀ ਨੈੱਟਵਰਕਿੰਗ ਸੈੱਟ ਅੱਪ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [ਆਪਣੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਕਨੈਕਸ਼ਨ ਜੋੜੋ](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service ਦੀ ਜਾਣ-ਪਛਾਣ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [prompt agents ਨਾਲ Microsoft Copilot harness ਵਰਤੋ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ਦੀ ਘੋਸ਼ਣਾ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦੀ ਲਚਕੀਲਤਾ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness ਨਾਲ ਚੱਲਣ ਵਾਲੇ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ declarative ਅਤੇ custom engine ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ਨਾਲ Microsoft Agent Framework ਦਾ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [ਲੰਬੇ ਸਮੇਂ ਤੱਕ ਚੱਲਣ ਵਾਲੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦੀ ਲਚਕੀਲਤਾ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service ਲਈ ਨੈੱਟਵਰਕਿੰਗ ਵਿਕਲਪ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [ਆਪਣੇ AKS ਕਲੱਸਟਰ 'ਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — ਵੇਖੋ [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio ਵਿੱਚ harnesses](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness 'ਤੇ ਅੱਪਗ੍ਰੇਡ ਕਰੋ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**ਸਫ਼ਾਈ:** ਜੇ ਤੁਸੀਂ ਖ਼ਾਸ ਲੈਬ ਬਣਾਈ ਸੀ, ਤਾਂ ਇਸਦੇ ਸਰੋਤਾਂ ਦੀ ਸਮੀਖਿਆ ਕਰੋ ਅਤੇ ਲੈਬ ਦਾ
ਸਰੋਤ ਸਮੂਹ ਕੰਮ ਮੁਕੰਮਲ ਹੋਣ 'ਤੇ ਮਿਟਾਓ। ਸਿਰਫ਼ ਏਜੰਟ ਮਿਟਾਉਣ ਨਾਲ ਇਸਦੇ BYO
ਖੋਜ, ਡੇਟਾਬੇਸ, ਸਟੋਰੇਜ ਜਾਂ ਨਿਗਰਾਨੀ ਸਰੋਤਾਂ ਦਾ ਬਿਲ ਆਉਣਾ ਬੰਦ ਨਹੀਂ ਹੁੰਦਾ। ਸਾਂਝੇ ਸਰੋਤ ਨਾ ਮਿਟਾਓ।

**ਪਿਛਲਾ:** [Lesson 4 — ਏਜੰਟ ਤੈਨਾਤੀ](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **ਅਗਲਾ:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->