# ਪਾਠ 6: Microsoft Toolbox — ਏਜੰਟਾਂ ਲਈ ਨਿਯੰਤਰਿਤ ਟੂਲ

ਵੱਲੋਂ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md) ਵਿੱਚ ਤੁਹਾਡਾ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਚੱਲਦਾ ਹੈ
ਉਤਪਾਦਨ ਵਿੱਚ, ਤੁਹਾਡੀ ਸੰਸਥਾ ਦੀਆਂ ਲੋੜਾਂ ਅਨੁਸਾਰ ਸਟੋਰੇਜ ਅਤੇ ਗਵਰਨੈਂਸ ਪ੍ਰਬੰਧਾਂ ਨਾਲ। ਪਰ
ਪਾਠ 4 ਦੇ ਏਜੰਟ ਨੂੰ ਯਾਦ ਕਰੋ: ਹਰ ਟੂਲ **ਹਾਰਡਕੋਡ ਕੀਤਾ ਗਿਆ ਸੀ** ਵਿੱਚ `main.py` — Microsoft Learn MCP URL,
ਫ਼ਾਈਲ-ਖੋਜ ਵੈਕਟਰ ਸਟੋਰ ਆਦਿ। ਇਹ ਇੱਕ ਏਜੰਟ ਲਈ ਠੀਕ ਹੈ। ਪਰ ਇਹ **ਨਹੀਂ** ਵੱਡੇ ਪੱਧਰ 'ਤੇ ਕਈ ਏਜੰਟਾਂ ਅਤੇ ਟੀਮਾਂ ਵਾਲੀ
ਸੰਸਥਾ ਲਈ ਕਾਰਗਰ ਨਹੀਂ।

ਇਸ ਪਾਠ ਵਿੱਚ **Microsoft Toolbox**: ਦੀ ਜਾਣ-ਪਛਾਣ ਕਰਾਈ ਗਈ ਹੈ—ਇਹ Foundry ਦਾ ਉਹ ਤਰੀਕਾ ਹੈ ਜਿਸ ਨਾਲ ਤੁਸੀਂ ਚੁਣੇ ਹੋਏ
ਟੂਲਾਂ **ਨੂੰ ਇੱਕ ਵਾਰ ਪਰਿਭਾਸ਼ਿਤ ਕਰਦੇ ਹੋ,**, ਉਨ੍ਹਾਂ ਦਾ ਪ੍ਰਬੰਧਨ **ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਕਰਦੇ ਹੋ,**, ਅਤੇ ਕਿਸੇ ਵੀ ਏਜੰਟ ਲਈ ਉਨ੍ਹਾਂ ਨੂੰ ਇੱਕ **ਸਾਂਝੇ
ਨਿਯੰਤਰਿਤ ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਉਪਲਬਧ ਕਰਾਉਂਦੇ ਹੋ।**. ਇਹ [Toolbox ਸੇਵਾ ਆਮ ਤੌਰ 'ਤੇ ਉਪਲਬਧ ਹੈ](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
ਵਿਅਕਤੀਗਤ ਟੂਲਾਂ ਅਤੇ ਕਲਾਇੰਟ ਇੰਟੀਗ੍ਰੇਸ਼ਨਾਂ ਦੀ ਰਿਲੀਜ਼ ਸਥਿਤੀ ਵੱਖਰੀ ਹੋ ਸਕਦੀ ਹੈ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਸਮਝਾਉਣਾ ਕਿ Toolbox ਕਿਹੜੀ ਟੂਲ-ਭੀੜ ਦੀ ਸਮੱਸਿਆ ਹੱਲ ਕਰਦਾ ਹੈ।
- ਦੱਸਣਾ ਕਿ Toolbox ਟੂਲ ਕਿਵੇਂ ਬਣਾਉਣੇ, ਖੋਜਣੇ, ਵਰਤਣੇ ਅਤੇ ਨਿਯੰਤਰਿਤ ਕਰਨੇ ਹਨ।
- **ਬਣਾਓ** Foundry SDK ਨਾਲ Toolbox ਦਾ ਇੱਕ ਵਰਜਨ।
- **ਵਰਤੋ** ਇੱਕ MCP ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਸਥਾਨਕ Microsoft Agent Framework ਏਜੰਟ ਤੋਂ Toolbox।
- ਵਰਤੋਂ **ਵਰਜਨਿੰਗ** ਏਜੰਟ ਕੋਡ ਵਿੱਚ ਬਦਲਾਅ ਜਾਂ ਮੁੜ ਤੈਨਾਤੀ ਤੋਂ ਬਿਨਾਂ ਟੂਲ ਬਦਲਾਅ ਜਾਰੀ ਕਰਨ ਲਈ।
- ਲਾਗੂ ਕਰੋ **ਗਵਰਨੈਂਸ**: RBAC, ਪ੍ਰਮਾਣ-ਪੱਤਰ ਇੰਜੈਕਸ਼ਨ ਅਤੇ ਸੁਰੱਖਿਆ-ਸੀਮਾ (RAI) ਨੀਤੀਆਂ।

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. ਪੂਰਾ ਕੀਤਾ ਹੋਵੇ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਅਤੇ ਆਦਰਸ਼ ਤੌਰ 'ਤੇ
   [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).
2. ਇੱਕ **Microsoft Foundry** ਪ੍ਰੋਜੈਕਟ, ਜਿਸ ਵਿੱਚ Toolbox ਸਰੋਤ ਬਣਾਉਣ ਅਤੇ ਪ੍ਰਬੰਧਨ ਦੀ ਇਜਾਜ਼ਤ ਹੋਵੇ।
3. **Azure CLI** ਪ੍ਰਮਾਣਿਤ ਹੋਵੇ: `az login`. ਨਮੂਨਾ ਇਸ ਲਈ ਟੋਕਨ ਮੰਗਦਾ ਹੈ
   `https://ai.azure.com/.default` ਤੁਹਾਡੀ ਡਿਵੈਲਪਰ ਪਛਾਣ ਦੀ ਵਰਤੋਂ ਕਰਕੇ।
4. **Python 3.12+** ਕੋਰਸ ਦੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਇੰਸਟਾਲ ਕੀਤੀਆਂ ਹੋਣ (`python -m pip install -r requirements.txt`
   ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ).
5. ਇੱਕ ਮਾਡਲ ਤੈਨਾਤੀ (ਉਦਾਹਰਨ ਲਈ `gpt-5.1`). ਰੂਟ ਵਿੱਚ `.env`ਨੂੰ ਸੈੱਟ ਕਰੋ `FOUNDRY_PROJECT_ENDPOINT`
   ਆਪਣੇ ਪ੍ਰੋਜੈਕਟ ਐਂਡਪੌਇੰਟ 'ਤੇ ਅਤੇ `FOUNDRY_MODEL` ਨੂੰ **ਤੈਨਾਤੀ ਦੇ ਨਾਮ 'ਤੇ**.

---

## 1. ਸਮੱਸਿਆ: ਟੂਲਾਂ ਦੀ ਭੀੜ

ਇੱਕ ਏਜੰਟ ਕਈ ਟੂਲਾਂ—REST API, MCP ਸਰਵਰਾਂ, ਕਨੈਕਟਰਾਂ ਅਤੇ ਫ਼ਲੋਆਂ—'ਤੇ ਨਿਰਭਰ ਹੋ ਸਕਦਾ ਹੈ; ਹਰ ਇੱਕ
ਦਾ ਆਪਣਾ ਪ੍ਰਮਾਣੀਕਰਨ ਤਰੀਕਾ ਅਤੇ ਮਾਲਕ ਟੀਮ ਹੁੰਦੀ ਹੈ। ਜਦੋਂ ਤੁਸੀਂ ਸੰਸਥਾ ਵਿੱਚ ਇਸਨੂੰ ਵਧਾਉਂਦੇ ਹੋ:

- ਟੀਮਾਂ **ਉਹੀ ਟੂਲ ਮੁੜ ਲਾਗੂ ਕਰਦੀਆਂ ਹਨ** ਆਪਣੇ ਤੌਰ 'ਤੇ।
- **ਪ੍ਰਮਾਣ-ਪੱਤਰਾਂ ਦੀ ਨਕਲ** ਏਜੰਟਾਂ ਅਤੇ ਰਿਪੋਜ਼ਟਰੀਆਂ ਵਿੱਚ ਬਣ ਜਾਂਦੀ ਹੈ।
- **ਗਵਰਨੈਂਸ ਅਸੰਗਤ ਹੋ ਜਾਂਦੀ ਹੈ** — ਹਰ ਏਜੰਟ ਆਪਣੇ ਤੌਰ 'ਤੇ ਨੀਤੀ ਲਾਗੂ ਕਰਦਾ ਹੈ (ਜਾਂ ਭੁੱਲ ਜਾਂਦਾ ਹੈ) .
- ਇਸ ਤੋਂ ਇਲਾਵਾ, **ਬਹੁਤ ਘੱਟ ਦਿੱਖ** ਹੁੰਦੀ ਹੈ ਕਿ ਕਿਹੜੇ ਟੂਲ ਮੌਜੂਦ ਹਨ ਜਾਂ ਉਨ੍ਹਾਂ ਨੂੰ ਕੌਣ ਵਰਤ ਰਿਹਾ ਹੈ।

ਡਿਵੈਲਪਰਾਂ ਦਾ ਕੰਮ ਅਟਕ ਜਾਂਦਾ ਹੈ—ਮਾਡਲਾਂ ਦੀ ਸਮਰੱਥਾ ਕਰਕੇ ਨਹੀਂ, ਸਗੋਂ ਇਸ ਲਈ ਕਿ **ਟੂਲ ਇੰਟੀਗ੍ਰੇਸ਼ਨ
ਰੁਕਾਵਟ ਬਣ ਜਾਂਦੀ ਹੈ**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

ਉਦਯੋਗਾਂ ਕੋਲ ਪਹਿਲਾਂ ਹੀ ਗੇਟਵੇ, ਪ੍ਰਮਾਣ-ਪੱਤਰ ਵਾਲਟ, ਨੀਤੀਆਂ ਅਤੇ ਨਿਗਰਾਨੀ ਵਰਗਾ ਬੁਨਿਆਦੀ ਢਾਂਚਾ ਹੁੰਦਾ ਹੈ।
ਜਿਸ ਚੀਜ਼ ਦੀ ਕਮੀ ਸੀ, ਉਹ ਡਿਵੈਲਪਰ ਅਨੁਭਵ ਸੀ ਜੋ ਇਸਨੂੰ ਕਿਸੇ **ਮੁੜ ਵਰਤਣਯੋਗ,
ਖੋਜਣਯੋਗ ਅਤੇ ਮੂਲ ਰੂਪ ਵਿੱਚ ਨਿਯੰਤਰਿਤ ਚੀਜ਼ ਵਿੱਚ ਸਮੇਟੇ**. ਇਹੀ Toolbox ਹੈ।

---

## 2. Toolbox ਕੀ ਹੈ

ਇੱਕ **Toolbox** ਇੱਕ **ਪ੍ਰਬੰਧਿਤ Foundry ਸਰੋਤ**. ਹੈ। ਤੁਸੀਂ ਚੁਣੇ ਹੋਏ ਟੂਲਾਂ ਦਾ ਸਮੂਹ ਇੱਕ ਵਾਰ ਪਰਿਭਾਸ਼ਿਤ ਕਰਦੇ ਹੋ, ਉਨ੍ਹਾਂ ਦਾ ਪ੍ਰਬੰਧਨ
Foundry ਵਿੱਚ ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਕਰਦੇ ਹੋ ਅਤੇ ਉਨ੍ਹਾਂ ਨੂੰ **ਇੱਕ MCP-ਅਨੁਕੂਲ ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਉਪਲਬਧ ਕਰਾਉਂਦੇ ਹੋ** ਜਿਸਨੂੰ ਕੋਈ ਵੀ
ਏਜੰਟ ਵਰਤ ਸਕਦਾ ਹੈ। ਰਨਟਾਈਮ 'ਤੇ ਪਲੇਟਫਾਰਮ **ਪ੍ਰਮਾਣ-ਪੱਤਰ ਇੰਜੈਕਸ਼ਨ, ਟੋਕਨ ਤਾਜ਼ਾ ਕਰਨਾ ਅਤੇ
ਉਦਯੋਗਿਕ ਨੀਤੀਆਂ ਲਾਗੂ ਕਰਨਾ ਸੰਭਾਲਦਾ ਹੈ**.

ਕਿਉਂਕਿ Toolbox ਇੱਕ ਪ੍ਰਬੰਧਿਤ ਸਰੋਤ ਹੈ, ਤੁਸੀਂ ਟੂਲ ਜੋੜ, ਹਟਾ ਜਾਂ ਮੁੜ ਸੰਰਚਿਤ ਕਰ ਸਕਦੇ ਹੋ **ਬਿਨਾਂ
ਆਪਣੇ ਏਜੰਟ ਦਾ ਕੋਡ ਬਦਲੇ** — ਏਜੰਟ ਹਮੇਸ਼ਾ ਉਸੇ ਐਂਡਪੌਇੰਟ ਨਾਲ ਜੁੜਦਾ ਹੈ।

ਇਹ [Toolbox ਬਾਰੇ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ਟੂਲਾਂ ਨਾਲ ਕੰਮ ਕਰਨ ਦੇ ਚਾਰ ਤਰੀਕੇ ਦੱਸਦੀ ਹੈ:

| ਮੁੱਖ ਕੰਮ | ਇਹ ਕੀ ਸਮਰੱਥ ਕਰਦਾ ਹੈ |
|--------|-----------------|
| **ਬਣਾਉਣਾ** | ਟੂਲ ਚੁਣੋ, ਉਨ੍ਹਾਂ ਦੇ ਕਨੈਕਸ਼ਨ ਸੰਰਚਿਤ ਕਰੋ ਅਤੇ ਇੱਕ ਵਰਜਨ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰੋ। |
| **ਖੋਜਣਾ** | ਹਰ ਮਾਡਲ ਬੇਨਤੀ ਵਿੱਚ ਹਰ ਪਰਿਭਾਸ਼ਾ ਦੀ ਸੂਚੀ ਦਿੱਤੇ ਬਿਨਾਂ ਢੁਕਵੇਂ ਟੂਲ ਲੱਭਣ ਲਈ ਟੂਲ ਖੋਜ ਵਰਤੋ। |
| **ਵਰਤਣਾ** | ਟੂਲ ਖੋਜਣ ਅਤੇ ਕਾਲ ਕਰਨ ਲਈ ਇੱਕ MCP-ਅਨੁਕੂਲ ਐਂਡਪੌਇੰਟ ਨਾਲ ਏਜੰਟ ਜੋੜੋ। |
| **ਨਿਯੰਤਰਿਤ ਕਰਨਾ** | ਪਹੁੰਚ, ਨੀਤੀਆਂ ਅਤੇ ਵਰਜਨ ਤਰੱਕੀ ਦਾ ਕੇਂਦਰੀ ਪ੍ਰਬੰਧਨ ਕਰੋ। |

ਵਰਤੋਂ ਦਾ ਇੰਟਰਫੇਸ **ਖੁੱਲ੍ਹਾ ਹੈ**: ਕੋਈ ਵੀ MCP-ਅਨੁਕੂਲ ਰਨਟਾਈਮ ਜਾਂ ਕਲਾਇੰਟ Toolbox ਵਰਤ ਸਕਦਾ ਹੈ—
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ਜਾਂ
ਕਸਟਮ ਕੋਡ।

Toolbox ਵੱਖ-ਵੱਖ ਕਿਸਮਾਂ ਦੇ ਏਜੰਟਾਂ ਨਾਲ ਸਾਂਝੇ ਕੀਤੇ ਜਾ ਸਕਦੇ ਹਨ; ਇਹ ਸਿਰਫ਼ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ ਨਹੀਂ ਹਨ।
Microsoft Copilot harness ਵਰਤਣ ਵਾਲਾ prompt agent **(ਪ੍ਰੀਵਿਊ)** Toolbox ਨੂੰ ਕਾਲ ਕਰ ਸਕਦਾ ਹੈ, ਪਰ ਉਸਦੀ ਆਪਣੀ
ਇੰਸਟੈਂਸ ਪਛਾਣ ਲਈ ਪ੍ਰੋਜੈਕਟ 'ਤੇ **Foundry User** ਭੂਮਿਕਾ ਲੋੜੀਂਦੀ ਹੈ, ਤੁਹਾਡੀ ਵਰਤੋਂਕਾਰ ਭੂਮਿਕਾ ਤੋਂ ਵੱਖਰੇ ਤੌਰ 'ਤੇ।
ਇਹ ਭੂਮਿਕਾ ਏਜੰਟ ਬਣਨ ਤੋਂ ਬਾਅਦ ਹੀ ਦਿਓ; ਵੇਖੋ
[harness ਪਛਾਣ ਦੀਆਂ ਪੂਰਵ-ਲੋੜਾਂ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox ਵਿੱਚ ਸ਼ਾਮਲ ਹੋ ਸਕਣ ਵਾਲੀਆਂ ਟੂਲ ਕਿਸਮਾਂ

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill ਹਵਾਲੇ (ਪ੍ਰੀਵਿਊ), ਨਾਲ ਹੀ
**Guardrail (RAI) ਨੀਤੀ** ਜੋ Toolbox ਪੱਧਰ 'ਤੇ ਲਾਗੂ ਕੀਤੀ ਜਾਂਦੀ ਹੈ।

> **ਸੁਝਾਅ:** ਮਿਲਦੇ-ਜੁਲਦੇ ਟੂਲਾਂ ਵਿੱਚ ਫ਼ਰਕ ਸਮਝਣ ਲਈ ਮਾਡਲ ਨੂੰ ਸਪਸ਼ਟ ਵਰਣਨ ਅਤੇ ਵੱਖਰੇ ਨਾਮ ਦਿਓ।
> ਵੇਖੋ [Toolbox ਗਾਈਡ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ਟੂਲ, ਖੇਤਰ, ਮਾਡਲ ਅਤੇ ਕਲਾਇੰਟ ਅਨੁਸਾਰ ਸਹਾਇਤਾ ਲਈ।

---

## 3. Toolbox ਬਣਾਓ

ਕੋਰਸ ਦੇ `azure-ai-projects` ਪੈਕੇਜ ਨਾਲ, ਵਰਤੋ `project.toolboxes.create_version` ਅਤੇ ਇੱਕ
Toolbox-ਵਿਸ਼ੇਸ਼ ਟੂਲ ਕਲਾਸ। ਹੇਠਾਂ ਦਿੱਤਾ ਉਦਾਹਰਨ ਸਿਰਫ਼ ਪੜ੍ਹਨ-ਯੋਗ
Microsoft Learn ਦਸਤਾਵੇਜ਼ ਖੋਜ ਸਮੇਤ ਵਰਜਨ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਦਾ ਹੈ। **ਇਸਨੂੰ ਚਲਾਉਣ ਨਾਲ ਤੁਹਾਡੇ Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਲਿਖਿਆ ਜਾਂਦਾ ਹੈ**. ਜੇ ਤੁਹਾਡੇ ਕੋਲ ਪਹਿਲਾਂ ਹੀ
Toolbox ਹੈ, ਤਾਂ ਇਹ ਕਦਮ ਛੱਡੋ ਅਤੇ ਉਸਦਾ ਖਪਤਕਾਰ ਐਂਡਪੌਇੰਟ ਵਰਤੋ।

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

ਜਨਤਕ Learn MCP ਸਰਵਰ ਨੂੰ ਹੇਠਾਂਲੀ ਸੇਵਾ ਲਈ ਪ੍ਰਮਾਣ-ਪੱਤਰ ਦੀ ਲੋੜ ਨਹੀਂ। ਸੁਰੱਖਿਅਤ ਸਰਵਰ ਲਈ,
Foundry **ਕਨੈਕਸ਼ਨ** ਸੰਰਚਿਤ ਕਰੋ ਅਤੇ ਉਸਦਾ ਹਵਾਲਾ ਦਿਓ `project_connection_id`; ਆਪਣੇ ਏਜੰਟ ਵਿੱਚ API
ਕੁੰਜੀ ਨਾ ਰੱਖੋ। ਤੁਸੀਂ REST API ਨਾਲ ਵੀ Toolbox ਦਾ ਪ੍ਰਬੰਧਨ ਕਰ ਸਕਦੇ ਹੋ, `azd`, ਜਾਂ Foundry Toolkit ਨਾਲ।

---

## 4. ਆਪਣੇ ਏਜੰਟ ਤੋਂ Toolbox ਵਰਤੋ

Toolbox ਇੱਕ **MCP ਐਂਡਪੌਇੰਟ**. ਉਪਲਬਧ ਕਰਾਉਂਦਾ ਹੈ। ਇਸਦੇ ਦੋ ਤਰੀਕੇ ਹਨ:

| ਭੂਮਿਕਾ | ਐਂਡਪੌਇੰਟ | ਕਦੋਂ ਵਰਤਣਾ ਹੈ |
|------|----------|-------------|
| **Toolbox ਖਪਤਕਾਰ** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ਏਜੰਟ ਜੋੜੋ। ਹਮੇਸ਼ਾ **ਮੂਲ ਵਰਜਨ**. |
| **Toolbox ਡਿਵੈਲਪਰ** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ਤਰੱਕੀ ਦੇਣ ਤੋਂ ਪਹਿਲਾਂ ਕਿਸੇ ਖਾਸ ਵਰਜਨ ਦੀ ਜਾਂਚ ਕਰੋ। |

> **ਏਜੰਟਾਂ ਨੂੰ *ਖਪਤਕਾਰ* ਐਂਡਪੌਇੰਟ ਨਾਲ ਜੋੜੋ.** ਕਿਉਂਕਿ ਇਹ ਹਮੇਸ਼ਾ ਮੂਲ ਵਰਜਨ ਦਿੰਦਾ ਹੈ, ਤੁਸੀਂ
> ਨਵੇਂ ਵਰਜਨਾਂ ਨੂੰ ਅੱਗੇ ਲਿਆ ਸਕਦੇ ਹੋ **ਏਜੰਟ ਕੋਡ ਬਦਲੇ ਜਾਂ ਮੁੜ ਤੈਨਾਤ ਕੀਤੇ ਬਿਨਾਂ**.

### ਸਥਾਨਕ ਏਜੰਟ ਨੂੰ ਜੋੜੋ

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ਵਰਤਦਾ ਹੈ `FoundryToolbox`, ਜੋ
ਪ੍ਰੀ-ਰਿਲੀਜ਼ `agent-framework-foundry-hosting` ਪੈਕੇਜ ਵੱਲੋਂ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ। ਮਾਡਲ ਸੇਵਾ ਵੱਲੋਂ ਚਲਾਏ ਜਾਂਦੇ ਹੋਸਟ ਕੀਤੇ MCP ਟੂਲ ਤੋਂ ਵੱਖਰਾ,
ਇਹ ਅਡੈਪਟਰ ਤੁਹਾਡੇ ਏਜੰਟ ਦੀ ਪ੍ਰਕਿਰਿਆ ਵਿੱਚ ਚੱਲਦਾ ਹੈ। ਇਹ ਪ੍ਰਮਾਣਿਤ ਕਰਦਾ ਹੈ **ਦੋਵਾਂ ਨੂੰ—** ਟੂਲ ਖੋਜ ਅਤੇ ਟੂਲ ਕਾਲਾਂ ਨੂੰ
ਅਤੇ Toolbox ਦੀ ਹਰ ਟੂਲ ਲਈ ਮਨਜ਼ੂਰੀ ਸੈਟਿੰਗ ਨੂੰ Agent Framework ਦੀਆਂ ਮਨਜ਼ੂਰੀ ਬੇਨਤੀਆਂ ਨਾਲ ਜੋੜਦਾ ਹੈ।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

ਇਹ ਵੇਰੀਏਬਲ ਆਪਣੇ ਰੂਟ ਵਿੱਚ ਸੈੱਟ ਕਰੋ `.env`. ਆਪਣੇ Toolbox ਦਾ ਭਰੋਸੇਯੋਗ HTTPS ਐਂਡਪੌਇੰਟ ਵਰਤੋ:
ਅਡੈਪਟਰ ਉਸ URL ਨੂੰ Foundry bearer ਟੋਕਨ ਭੇਜਦਾ ਹੈ।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **ਪਹਿਲਾਂ ਜਾਂਚੋ.** ਇੱਕ ਪ੍ਰਮਾਣਿਤ MCP ਕਲਾਇੰਟ ਵਰਤੋ, ਜਿਸ ਵਿੱਚ **ਵਰਜਨ-ਵਿਸ਼ੇਸ਼** ਐਂਡਪੌਇੰਟ ਹੋਵੇ ਅਤੇ
> `tools/list` ਟੂਲ ਨਾਮਾਂ ਦੀ ਜਾਂਚ ਕਰੋ। ਸੂਚੀ ਮਿਲਣ ਨਾਲ ਖੋਜ ਸਾਬਤ ਹੁੰਦੀ ਹੈ, ਹੇਠਾਂਲੀ ਪਹੁੰਚ ਨਹੀਂ: ਵਰਜਨ ਨੂੰ ਅੱਗੇ ਲਿਆਉਣ ਤੋਂ ਪਹਿਲਾਂ
> ਕਿਸੇ ਸਿਰਫ਼-ਪੜ੍ਹਨ ਵਾਲੇ ਟੂਲ ਦੀ ਕਾਲ ਦੀ ਜਾਂਚ ਕਰੋ।

### ਵਰਤੋਂ ਵਾਲਾ ਨਮੂਨਾ ਚਲਾਓ

ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

ਪੋਰਟ ਲਈ ਛਪਿਆ ਸਥਾਨਕ DevUI URL ਖੋਲ੍ਹੋ **8096**. ਜੇ ਪੁੱਛਿਆ ਜਾਵੇ, ਤਾਂ
ਆਪਣੇ ਟਰਮੀਨਲ ਵਿੱਚ ਛਪਿਆ DevUI ਟੋਕਨ ਵਰਤੋ; ਇਹ ਸਿਰਫ਼ ਇਸ ਸਥਾਨਕ ਸੈਸ਼ਨ ਲਈ ਹੈ। ਉੱਪਰ ਦਿੱਤੇ ਉਦਾਹਰਨ ਲਈ ਪੁੱਛੋ, “Microsoft
Learn ਵਿੱਚ Foundry Toolbox ਦੀਆਂ ਪੂਰਵ-ਲੋੜਾਂ ਖੋਜੋ।” ਮਨਜ਼ੂਰੀ ਦੇਣ ਤੋਂ ਪਹਿਲਾਂ ਟੂਲ ਦਾ ਨਾਮ ਅਤੇ ਆਰਗੂਮੈਂਟ ਵੇਖੋ। ਜੇ ਖੋਜ ਜਾਂ ਕਾਲ
ਵਾਪਸ ਕਰੇ, `401` ਜਾਂ `403`ਜਾਂਚੋ ਕਿ ਕਿਹੜੀ ਪਛਾਣ
Toolbox ਤੱਕ ਪਹੁੰਚਦੀ ਹੈ ਅਤੇ ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਕਿਹੜਾ ਕਨੈਕਸ਼ਨ ਉਸਦੀ ਹੇਠਾਂਲੀ ਸੇਵਾ ਤੱਕ ਪਹੁੰਚਦਾ ਹੈ।

ਨਮੂਨੇ ਦੀ ਵਾਇਰਿੰਗ ਜਾਂਚਣ ਲਈ **Azure ਤੋਂ ਬਿਨਾਂ**, ਚਲਾਓ `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
ਇਹ loopback MCP ਸਰਵਰ ਅਤੇ ਕਾਲਪਨਿਕ ਟੋਕਨ ਵਰਤਦਾ ਹੈ, Foundry ਪ੍ਰੋਜੈਕਟ ਨਹੀਂ।

---

## 5. ਵਰਜਨਿੰਗ: ਟੂਲ ਬਦਲਾਅ ਸੁਰੱਖਿਅਤ ਢੰਗ ਨਾਲ ਜਾਰੀ ਕਰੋ

Toolbox ਵਰਜਨਿੰਗ ਤੁਹਾਨੂੰ ਇਹ ਸਪਸ਼ਟ ਨਿਯੰਤਰਣ ਦਿੰਦੀ ਹੈ ਕਿ ਬਦਲਾਅ ਕਦੋਂ ਲਾਗੂ ਹੋਣ:

1. **ਬਣਾਓ** ਅੱਪਡੇਟ ਕੀਤੇ ਟੂਲ-ਸਮੂਹ ਨਾਲ Toolbox ਦਾ ਨਵਾਂ ਵਰਜਨ।
2. **ਜਾਂਚੋ** ਇਸਨੂੰ ਵਰਜਨ-ਵਿਸ਼ੇਸ਼ (ਡਿਵੈਲਪਰ) ਐਂਡਪੌਇੰਟ 'ਤੇ।
3. **ਤਰੱਕੀ ਦਿਓ** ਇਸਨੂੰ `default_version` ਜਦੋਂ ਤੁਸੀਂ ਤਿਆਰ ਹੋਵੋ।

ਹਰ ਏਜੰਟ ਜੋ **ਖਪਤਕਾਰ** ਐਂਡਪੌਇੰਟ ਨਾਲ ਜੁੜਿਆ ਹੈ, ਆਪਣੇ ਆਪ ਤਰੱਕੀ ਦਿੱਤੇ ਵਰਜਨ 'ਤੇ ਚਲਾ ਜਾਂਦਾ ਹੈ— **ਕੋਈ
ਕੋਡ ਬਦਲਾਅ ਨਹੀਂ, ਮੁੜ ਤੈਨਾਤੀ ਨਹੀਂ**. (ਤੁਹਾਡਾ ਬਣਾਇਆ ਪਹਿਲਾ ਵਰਜਨ ਆਪਣੇ ਆਪ ਮੂਲ ਵਰਜਨ ਬਣ ਜਾਂਦਾ ਹੈ।)

ਇਹ ਟੂਲ-ਗਵਰਨੈਂਸ ਵਿੱਚ ਨੀਲੇ/-ਹਰੇ ਤੈਨਾਤੀ ਵਰਗਾ ਹੈ: ਤੁਸੀਂ ਬਦਲਾਅ ਨੂੰ ਅਲੱਗ ਤੌਰ 'ਤੇ ਪਰਖਦੇ ਹੋ,
ਫਿਰ ਸਾਰੇ ਖਪਤਕਾਰਾਂ ਲਈ ਇੱਕੋ ਵਾਰ ਮੂਲ ਵਰਜਨ ਬਦਲ ਦਿੰਦੇ ਹੋ।

---

## 6. ਗਵਰਨੈਂਸ: Toolbox ਨਿਯੰਤਰਣ ਕਿਵੇਂ ਸੁਧਾਰਦਾ ਹੈ

Toolbox **ਮੂਲ ਰੂਪ ਵਿੱਚ ਨਿਯੰਤਰਿਤ ਹੈ**. ਗਵਰਨੈਂਸ ਦੇ ਉਹ ਸਾਧਨ ਜਿਨ੍ਹਾਂ ਬਾਰੇ ਤੁਹਾਨੂੰ ਪਤਾ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ:

- **RBAC.** ਇਹ ਭੂਮਿਕਾ ਦਿਓ **Foundry User** Toolbox ਦੇ ਪ੍ਰੋਜੈਕਟ 'ਤੇ, ਉਸ **ਡਿਵੈਲਪਰ** ਨੂੰ ਜੋ
  ਵਰਜਨਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਦਾ ਹੈ ਅਤੇ OAuth ਪ੍ਰਵਾਹਾਂ ਲਈ, ਹਰ **ਅੰਤਿਮ ਵਰਤੋਂਕਾਰ** ਨੂੰ, ਜਿਸਦੀ ਪਛਾਣ ਪ੍ਰੌਕਸੀ ਰਾਹੀਂ ਵਰਤੀ ਜਾਂਦੀ ਹੈ।
  Prompt agentਾਂ ਨੂੰ ਆਪਣੀ ਇੰਸਟੈਂਸ ਪਛਾਣ 'ਤੇ ਵੀ ਇਹ ਭੂਮਿਕਾ ਚਾਹੀਦੀ ਹੈ। ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ,
  ਇਹ ਨਾ ਮੰਨੋ ਕਿ ਤੁਹਾਡੀਆਂ ਡਿਵੈਲਪਰ ਇਜਾਜ਼ਤਾਂ ਰਨਟਾਈਮ 'ਤੇ ਵੀ ਲਾਗੂ ਹੋਣਗੀਆਂ; ਕਾਲ ਕਰਨ ਵਾਲੀ ਪਛਾਣ ਅਤੇ ਕਨੈਕਸ਼ਨ ਦੀਆਂ ਪ੍ਰਮਾਣੀਕਰਨ ਲੋੜਾਂ
  ਜਾਂਚੋ।
- **ਕੇਂਦਰੀਕ੍ਰਿਤ ਪ੍ਰਮਾਣ-ਪੱਤਰ.** ਟੂਲ ਦੇ ਪ੍ਰਮਾਣ-ਪੱਤਰ Foundry **ਕਨੈਕਸ਼ਨਾਂ**, ਵਿੱਚ ਰਹਿੰਦੇ ਹਨ,
  ਨਾ ਕਿ `.env` ਏਜੰਟ ਕੋਡ ਜਾਂ ਫ਼ਾਈਲਾਂ ਵਿੱਚ। ਪਲੇਟਫਾਰਮ ਰਨਟਾਈਮ 'ਤੇ ਉਨ੍ਹਾਂ ਨੂੰ ਇੰਜੈਕਟ ਕਰਦਾ ਅਤੇ ਟੋਕਨ ਤਾਜ਼ਾ ਕਰਦਾ ਹੈ।
- **ਸੁਰੱਖਿਆ-ਸੀਮਾਵਾਂ (RAI ਨੀਤੀ).** ਇਸ ਰਾਹੀਂ Toolbox ਵਰਜਨ ਨਾਲ ਨਾਮ ਵਾਲੀ ਜ਼ਿੰਮੇਵਾਰ-AI ਨੀਤੀ ਜੋੜੋ
  `policies.rai_config.rai_policy_name`. ਇਹ **Toolbox ਪੱਧਰ**, 'ਤੇ ਲਾਗੂ ਹੁੰਦੀ ਹੈ, ਕਿਸੇ ਵੀ
  ਮਾਡਲ-ਪੱਧਰੀ ਸਮੱਗਰੀ ਫ਼ਿਲਟਰ ਤੋਂ ਸੁਤੰਤਰ ਹੋ ਕੇ, ਅਤੇ ਟੂਲ ਇਨਪੁੱਟ ਤੇ ਆਉਟਪੁੱਟ ਦੀ ਜਾਂਚ ਕਰਦੀ ਹੈ।
- **MCP ਮਨਜ਼ੂਰੀ.** `tools/list` ਹਰ ਟੂਲ ਲਈ ਨੀਤੀ ਦੀ ਰਿਪੋਰਟ ਕਰਦੀ ਹੈ। Toolbox ਐਂਡਪੌਇੰਟ **ਨਹੀਂ**
  ਰੋਕਦਾ `tools/call` ਇਸਨੂੰ `require_approval="always"`ਲਈ: **ਏਜੰਟ ਰਨਟਾਈਮ** ਨੂੰ ਹਰ ਕਾਲ ਤੋਂ ਪਹਿਲਾਂ ਰੁਕ ਕੇ ਉਡੀਕ ਕਰਨੀ
  ਚਾਹੀਦੀ ਹੈ, ਜਦੋਂ ਤੱਕ ਵਰਤੋਂਕਾਰ ਫ਼ੈਸਲਾ ਨਾ ਕਰੇ। ਅਡੈਪਟਰ ਦੀ ਮੈਟਾਡਾਟਾ ਨੀਤੀ ਨੂੰ “ਕਦੇ ਵੀ ਲੋੜੀਂਦੀ ਨਹੀਂ” ਨਾਲ ਨਾ ਬਦਲੋ। ਵੇਖੋ
  ਇਹ ਵੀ [ਟੂਲ ਮਨਜ਼ੂਰੀ ਲਾਗੂ ਕਰੋ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **ਨਿੱਜੀ ਨੈੱਟਵਰਕਿੰਗ.** Toolbox ਉਦਯੋਗਾਂ ਲਈ ਵਰਚੁਅਲ-ਨੈੱਟਵਰਕ ਸੰਰਚਨਾਵਾਂ ਦਾ ਸਮਰਥਨ ਕਰਦਾ ਹੈ, ਜੋ
  ਟ੍ਰੈਫ਼ਿਕ ਨੂੰ ਆਪਣੇ ਨੈੱਟਵਰਕ ਦੇ ਅੰਦਰ ਰੱਖਦੇ ਹਨ।
- **ਦਿੱਖ.** ਕਿਉਂਕਿ ਟੂਲ ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਸੂਚੀਬੱਧ ਹੁੰਦੇ ਹਨ, ਹੁਣ ਤੁਹਾਨੂੰ ਇਹ ਪਤਾ ਲੱਗਦਾ ਹੈ ਕਿ ਕੀ
  ਮੌਜੂਦ ਹੈ ਅਤੇ ਕੌਣ ਇਸਨੂੰ ਵਰਤਦਾ ਹੈ।

---

## ਅਭਿਆਸ

1. **ਪਾਠ 4 ਨੂੰ ਮੁੜ ਤਿਆਰ ਕਰੋ.** ਪਾਠ 4 ਦਾ ਏਜੰਟ Microsoft Learn MCP ਟੂਲ ਨੂੰ ਹਾਰਡਕੋਡ ਕਰਦਾ ਹੈ। ਰੂਪਰੇਖਾ ਬਣਾਓ ਕਿ ਤੁਸੀਂ ਇਸ ਟੂਲ ਨੂੰ ਕਿਵੇਂ
   ਇੱਕ `agent-tools` Toolbox ਵਿੱਚ ਲਿਜਾ ਕੇ ਮੁੜ ਨਿਰਦੇਸ਼ਿਤ ਕਰੋਗੇ `main.py` Toolbox ਖਪਤਕਾਰ
   ਐਂਡਪੌਇੰਟ ਵੱਲ। ਕਿਹੜੀਆਂ ਚੀਜ਼ਾਂ ਬਦਲਣਗੀਆਂ `main.py`? ਹੁਣ ਉੱਥੇ ਕੀ ਨਹੀਂ ਰਹੇਗਾ?
2. **ਵਰਜਨ ਅੱਪਗ੍ਰੇਡ ਦੀ ਯੋਜਨਾ ਬਣਾਓ.** ਤੁਹਾਨੂੰ ਪੰਜ
   ਏਜੰਟਾਂ ਵੱਲੋਂ ਵਰਤੇ ਜਾ ਰਹੇ ਚਾਲੂ Toolbox ਵਿੱਚ Web Search ਟੂਲ ਜੋੜਨਾ ਹੈ। ਬਣਾਉਣ → ਜਾਂਚਣ → ਤਰੱਕੀ ਦੇਣ ਦੀ ਲੜੀ ਸਮਝਾਓ ਅਤੇ ਦੱਸੋ ਕਿ ਪੰਜਾਂ ਵਿੱਚੋਂ ਕਿਸੇ ਵੀ ਏਜੰਟ ਨੂੰ
   ਮੁੜ ਤੈਨਾਤ ਕਰਨ ਦੀ ਲੋੜ ਕਿਉਂ ਨਹੀਂ।
3. **ਪ੍ਰਮਾਣੀਕਰਨ ਪਛਾਣਾਂ ਚੁਣੋ.** OAuth-ਅਧਾਰਿਤ MCP ਟੂਲ ਨੂੰ
   Toolbox ਰਾਹੀਂ ਕਾਲ ਕਰਨ ਵਾਲੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਲਈ, ਉਹਨਾਂ ਪਛਾਣਾਂ ਦੀ ਸੂਚੀ ਦਿਓ ਜਿਨ੍ਹਾਂ ਨੂੰ **Foundry User** ਭੂਮਿਕਾ ਚਾਹੀਦੀ ਹੈ ਅਤੇ ਇਸਦਾ ਕਾਰਨ ਦੱਸੋ।
4. **ਸੁਰੱਖਿਆ-ਸੀਮਾ ਕਿੱਥੇ ਲਾਗੂ ਹੁੰਦੀ ਹੈ.** ਮਾਡਲ-ਪੱਧਰੀ ਸਮੱਗਰੀ ਫ਼ਿਲਟਰ ਅਤੇ
   Toolbox ਸੁਰੱਖਿਆ-ਸੀਮਾ ਵਿੱਚ ਫ਼ਰਕ ਸਮਝਾਓ ਅਤੇ ਇੱਕ ਅਜਿਹੀ ਸਥਿਤੀ ਦੱਸੋ ਜਿੱਥੇ ਖਾਸ ਤੌਰ 'ਤੇ Toolbox ਸੁਰੱਖਿਆ-ਸੀਮਾ ਦੀ ਲੋੜ ਹੋਵੇ।

---

## ਸੰਬੰਧਿਤ: skills

Toolbox ਸਾਂਝੇ ਕਰਦਾ ਹੈ **ਟੂਲ** (ਉਹ ਚੀਜ਼ਾਂ ਜਿਨ੍ਹਾਂ ਨੂੰ ਏਜੰਟ ਕਾਲ ਕਰ ਸਕਦਾ ਹੈ). ਇੱਕ **skill** ਸਾਂਝਾ ਕਰਦੀ ਹੈ **ਹਦਾਇਤਾਂ** (ਜਾਣਕਾਰੀ ਦਾ ਵਰਜਨਬੱਧ ਪੈਕੇਜ, ਜਿਸਦੀ ਪਾਲਣਾ ਏਜੰਟ ਕਰਦਾ ਹੈ). [ਪਾਠ 14](../lesson-14-memory-and-skills/README.md) (ਪ੍ਰੀਵਿਊ) ਦੋਵਾਂ ਦੀ ਤੁਲਨਾ ਕਰਦਾ ਹੈ ਅਤੇ skill ਬਣਾਉਣ ਤੇ ਵਰਜਨ ਕਰਨ ਦਾ ਤਰੀਕਾ ਦਿਖਾਉਂਦਾ ਹੈ।

---

## ਸਰੋਤ

- [Foundry ਵਿੱਚ Toolbox ਬਣਾਓ, ਜਾਂਚੋ ਅਤੇ ਤੈਨਾਤ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ਟੂਲ ਕੈਟਾਲਾਗ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry ਪ੍ਰਦਾਤਾ (ਟੂਲ)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Guardrails ਬਾਰੇ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code ਵਿੱਚ Foundry ਨਾਲ ਸ਼ੁਰੂਆਤ ਕਰੋ (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service ਬਾਰੇ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ prompt agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agentਾਂ ਨਾਲ Microsoft Copilot harness ਵਰਤੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ਦਾ ਐਲਾਨ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਦੀ ਲਚਕ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness ਨਾਲ ਸੰਚਾਲਿਤ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework ਦਾ Foundry Agent Service ਨਾਲ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**ਪਿਛਲਾ:** [ਪਾਠ 5 — ਪ੍ਰੋਡਕਸ਼ਨ ਵਿੱਚ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **ਅਗਲਾ:** [ਪਾਠ 7 — ਬਹੁ-ਏਜੰਟ ਅਤੇ A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->