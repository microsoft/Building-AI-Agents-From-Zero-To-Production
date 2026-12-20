# ਪਾਠ 6: Microsoft Toolbox — ਏਜੰਟਾਂ ਲਈ ਨਿਯੰਤਰਿਤ ਟੂਲ

ਵੱਲੋਂ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md) ਵਿੱਚ ਤੁਹਾਡਾ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਚੱਲਦਾ ਹੈ
ਉਤਪਾਦਨ ਵਿੱਚ, ਤੁਹਾਡੀ ਸੰਸਥਾ ਲਈ ਲੋੜੀਂਦੀ ਸਟੋਰੇਜ ਅਤੇ ਗਵਰਨੈਂਸ ਵਿਵਸਥਾ ਦੇ ਨਾਲ। ਪਰ
ਪਾਠ 4 **ਹਾਰਡਕੋਡ** ਕੀਤਾ ਗਿਆ ਸੀ `main.py` — Microsoft Learn MCP URL,
ਫਾਈਲ-ਖੋਜ ਵੈਕਟਰ ਸਟੋਰ ਆਦਿ। ਇਹ ਇੱਕ ਏਜੰਟ ਲਈ ਕੰਮ ਕਰਦਾ ਹੈ। ਪਰ ਇਹ **ਨਹੀਂ** ਕਰਦਾ
ਦਰਜਨਾਂ ਏਜੰਟਾਂ ਅਤੇ ਟੀਮਾਂ ਵਾਲੀ ਸੰਸਥਾ ਤੱਕ ਫੈਲਦਾ।

ਇਹ ਪਾਠ ਪੇਸ਼ ਕਰਦਾ ਹੈ **Microsoft Toolbox**: ਇਹ ਉਹ ਤਰੀਕਾ ਹੈ ਜਿਸ ਨਾਲ Foundry ਤੁਹਾਨੂੰ ਇੱਕ ਚੁਣਿਆ ਹੋਇਆ ਸਮੂਹ ਪਰਿਭਾਸ਼ਿਤ ਕਰਨ ਦਿੰਦਾ ਹੈ
ਟੂਲਾਂ ਦਾ **ਇੱਕ ਵਾਰ**, ਉਨ੍ਹਾਂ ਦਾ ਪ੍ਰਬੰਧਨ **ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ**, ਅਤੇ ਕਿਸੇ ਵੀ ਏਜੰਟ ਨੂੰ ਇੱਕੋ **ਨਿਯੰਤਰਿਤ
ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਉਪਲਬਧ ਕਰਵਾਉਣ ਦਿੰਦਾ ਹੈ**. ਇਹ [Toolbox ਸੇਵਾ ਆਮ ਤੌਰ 'ਤੇ ਉਪਲਬਧ ਹੈ](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
ਵਿਅਕਤੀਗਤ ਟੂਲਾਂ ਅਤੇ ਕਲਾਇੰਟ ਇੰਟੀਗ੍ਰੇਸ਼ਨਾਂ ਦੀ ਰਿਲੀਜ਼ ਸਥਿਤੀ ਵੱਖਰੀ ਹੋ ਸਕਦੀ ਹੈ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- Toolbox ਵੱਲੋਂ ਹੱਲ ਕੀਤੀ ਜਾਂਦੀ ਟੂਲਾਂ ਦੇ ਫੈਲਾਅ ਦੀ ਸਮੱਸਿਆ ਸਮਝਾਉਣਾ।
- ਟੂਲਬਾਕਸ ਟੂਲ ਬਣਾਉਣ, ਖੋਜਣ, ਵਰਤਣ ਅਤੇ ਗਵਰਨ ਕਰਨ ਦਾ ਤਰੀਕਾ ਦੱਸਣਾ।
- **ਬਣਾਉਣਾ** Foundry SDK ਨਾਲ ਟੂਲਬਾਕਸ ਵਰਜਨ।
- **ਵਰਤਣਾ** ਇੱਕ MCP ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਸਥਾਨਕ Microsoft Agent Framework ਏਜੰਟ ਤੋਂ ਟੂਲਬਾਕਸ।
- ਵਰਤੋਂ **ਵਰਜਨਿੰਗ** ਏਜੰਟ ਕੋਡ ਬਦਲੇ ਜਾਂ ਮੁੜ ਡਿਪਲੌਏ ਕੀਤੇ ਬਿਨਾਂ ਟੂਲਾਂ ਦੇ ਬਦਲਾਅ ਜਾਰੀ ਕਰਨ ਲਈ।
- ਲਾਗੂ ਕਰਨਾ **ਗਵਰਨੈਂਸ**: RBAC, ਕ੍ਰੈਡੈਂਸ਼ਲ ਇੰਜੈਕਸ਼ਨ ਅਤੇ ਗਾਰਡਰੇਲ (RAI) ਨੀਤੀਆਂ।

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. ਪੂਰਾ ਕੀਤਾ ਹੋਵੇ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਅਤੇ ਚੰਗਾ ਹੋਵੇਗਾ ਜੇ
   [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).
2. ਇੱਕ **Microsoft Foundry** ਪ੍ਰੋਜੈਕਟ, ਜਿਸ ਵਿੱਚ ਟੂਲਬਾਕਸ ਸਰੋਤ ਬਣਾਉਣ ਅਤੇ ਪ੍ਰਬੰਧਨ ਕਰਨ ਦੀ ਇਜਾਜ਼ਤ ਹੋਵੇ।
3. **Azure CLI** ਪ੍ਰਮਾਣਿਤ ਹੋਵੇ: `az login`. ਨਮੂਨਾ ਇਸ ਲਈ ਟੋਕਨ ਮੰਗਦਾ ਹੈ
   `https://ai.azure.com/.default` ਤੁਹਾਡੀ ਡਿਵੈਲਪਰ ਪਛਾਣ ਦੀ ਵਰਤੋਂ ਕਰਦੇ ਹੋਏ।
4. **Python 3.12+** ਕੋਰਸ ਦੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਇੰਸਟਾਲ ਕੀਤੀਆਂ ਹੋਣ (`python -m pip install -r requirements.txt`
   ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ).
5. ਇੱਕ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ (ਉਦਾਹਰਨ ਲਈ `gpt-5.1`). ਰੂਟ ਵਿੱਚ `.env`ਸੈੱਟ ਕਰੋ `FOUNDRY_PROJECT_ENDPOINT`
   ਆਪਣੇ ਪ੍ਰੋਜੈਕਟ ਐਂਡਪੌਇੰਟ ਲਈ ਅਤੇ `FOUNDRY_MODEL` ਨੂੰ **ਡਿਪਲੌਇਮੈਂਟ ਨਾਮ**.

---

## 1. ਸਮੱਸਿਆ: ਟੂਲਾਂ ਦਾ ਫੈਲਾਅ

ਇੱਕ ਏਜੰਟ ਕਈ ਟੂਲਾਂ—REST API, MCP ਸਰਵਰ, ਕਨੈਕਟਰ ਅਤੇ ਫਲੋ—'ਤੇ ਨਿਰਭਰ ਹੋ ਸਕਦਾ ਹੈ, ਅਤੇ ਹਰੇਕ
ਦਾ ਆਪਣਾ ਪ੍ਰਮਾਣੀਕਰਨ ਮਾਡਲ ਅਤੇ ਮਾਲਕ ਟੀਮ ਹੁੰਦੀ ਹੈ। ਜਿਵੇਂ ਤੁਸੀਂ ਸੰਸਥਾ ਵਿੱਚ ਪੈਮਾਨਾ ਵਧਾਉਂਦੇ ਹੋ:

- ਟੀਮਾਂ **ਉਹੀ ਟੂਲ ਮੁੜ ਬਣਾਉਂਦੀਆਂ ਹਨ** ਆਪਣੇ ਪੱਧਰ 'ਤੇ।
- **ਕ੍ਰੈਡੈਂਸ਼ਲ ਦੀ ਨਕਲ ਬਣ ਜਾਂਦੀ ਹੈ** ਏਜੰਟਾਂ ਅਤੇ ਰਿਪੋਜ਼ ਵਿੱਚ।
- **ਗਵਰਨੈਂਸ ਅਸੰਗਤ ਹੋ ਜਾਂਦੀ ਹੈ** — ਹਰ ਏਜੰਟ ਖੁਦ (ਲਾਗੂ ਕਰਦਾ ਹੈ ਜਾਂ ਭੁੱਲ ਜਾਂਦਾ ਹੈ) ਨੀਤੀ ਨੂੰ।
- ਇੱਥੇ **ਬਹੁਤ ਘੱਟ ਦਿੱਖ** ਹੁੰਦੀ ਹੈ ਕਿ ਕਿਹੜੇ ਟੂਲ ਮੌਜੂਦ ਹਨ ਜਾਂ ਉਨ੍ਹਾਂ ਨੂੰ ਕੌਣ ਵਰਤ ਰਿਹਾ ਹੈ।

ਡਿਵੈਲਪਰ ਅਟਕ ਜਾਂਦੇ ਹਨ—ਇਸ ਲਈ ਨਹੀਂ ਕਿ ਮਾਡਲ ਸਮਰੱਥ ਨਹੀਂ, ਸਗੋਂ ਇਸ ਲਈ ਕਿ **ਟੂਲ ਇੰਟੀਗ੍ਰੇਸ਼ਨ
ਰੁਕਾਵਟ ਬਣ ਜਾਂਦਾ ਹੈ**.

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

ਉੱਦਮਾਂ ਕੋਲ ਪਹਿਲਾਂ ਹੀ ਬੁਨਿਆਦੀ ਢਾਂਚਾ ਹੁੰਦਾ ਹੈ—ਗੇਟਵੇ, ਕ੍ਰੈਡੈਂਸ਼ਲ ਵਾਲਟ, ਨੀਤੀਆਂ ਅਤੇ ਆਬਜ਼ਰਵੇਬਿਲਿਟੀ।
ਜੋ ਚੀਜ਼ ਨਹੀਂ ਸੀ, ਉਹ ਡਿਵੈਲਪਰ ਅਨੁਭਵ ਸੀ ਜੋ ਇਸ ਸਭ ਨੂੰ ਅਜਿਹੀ ਚੀਜ਼ ਵਿੱਚ ਪੈਕ ਕਰੇ ਜੋ **ਮੁੜ ਵਰਤੀ ਜਾ ਸਕੇ,
ਖੋਜੀ ਜਾ ਸਕੇ ਅਤੇ ਮੂਲ ਰੂਪ ਵਿੱਚ ਗਵਰਨ ਕੀਤੀ ਜਾਵੇ**. ਇਹੀ Toolbox ਹੈ।

---

## 2. Toolbox ਕੀ ਹੈ

ਇੱਕ **Toolbox** ਇੱਕ **ਪ੍ਰਬੰਧਿਤ Foundry ਸਰੋਤ**. ਹੈ। ਤੁਸੀਂ ਟੂਲਾਂ ਦਾ ਚੁਣਿਆ ਹੋਇਆ ਸਮੂਹ ਇੱਕ ਵਾਰ ਪਰਿਭਾਸ਼ਿਤ ਕਰਦੇ ਹੋ, ਉਨ੍ਹਾਂ ਦਾ ਪ੍ਰਬੰਧਨ
Foundry ਵਿੱਚ ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਕਰਦੇ ਹੋ ਅਤੇ ਉਨ੍ਹਾਂ ਨੂੰ ਇਸ ਰਾਹੀਂ ਉਪਲਬਧ ਕਰਵਾਉਂਦੇ ਹੋ **ਇੱਕੋ MCP-ਅਨੁਕੂਲ ਐਂਡਪੌਇੰਟ** ਜਿਸਨੂੰ ਕੋਈ ਵੀ
ਏਜੰਟ ਵਰਤ ਸਕਦਾ ਹੈ। ਰਨਟਾਈਮ ਦੌਰਾਨ ਪਲੇਟਫਾਰਮ **ਕ੍ਰੈਡੈਂਸ਼ਲ ਇੰਜੈਕਸ਼ਨ, ਟੋਕਨ ਰਿਫ੍ਰੈਸ਼ ਅਤੇ
ਉੱਦਮੀ ਨੀਤੀ ਲਾਗੂ ਕਰਨ ਦਾ ਪ੍ਰਬੰਧ ਕਰਦਾ ਹੈ**.

ਕਿਉਂਕਿ ਟੂਲਬਾਕਸ ਇੱਕ ਪ੍ਰਬੰਧਿਤ ਸਰੋਤ ਹੈ, ਤੁਸੀਂ ਟੂਲ ਜੋੜ, ਹਟਾ ਜਾਂ ਮੁੜ ਕੌਂਫਿਗਰ ਕਰ ਸਕਦੇ ਹੋ **ਬਿਨਾਂ
ਆਪਣੇ ਏਜੰਟ ਦਾ ਕੋਡ ਬਦਲੇ** — ਏਜੰਟ ਹਮੇਸ਼ਾ ਉਸੇ ਐਂਡਪੌਇੰਟ ਨਾਲ ਜੁੜਦਾ ਹੈ।

ਇਹ [Toolbox ਦੀ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
ਟੂਲਾਂ ਨਾਲ ਕੰਮ ਕਰਨ ਦੇ ਚਾਰ ਤਰੀਕੇ ਦੱਸਦੀ ਹੈ:

| ਮੁੱਖ ਖੇਤਰ | ਇਸ ਨਾਲ ਕੀ ਸੰਭਵ ਹੁੰਦਾ ਹੈ |
|--------|-----------------|
| **ਬਣਾਉਣਾ** | ਟੂਲ ਚੁਣੋ, ਉਨ੍ਹਾਂ ਦੇ ਕਨੈਕਸ਼ਨ ਕੌਂਫਿਗਰ ਕਰੋ ਅਤੇ ਇੱਕ ਵਰਜਨ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰੋ। |
| **ਖੋਜਣਾ** | ਹਰ ਮਾਡਲ ਬੇਨਤੀ ਵਿੱਚ ਹਰੇਕ ਪਰਿਭਾਸ਼ਾ ਸੂਚੀਬੱਧ ਕੀਤੇ ਬਿਨਾਂ ਸੰਬੰਧਿਤ ਟੂਲ ਲੱਭਣ ਲਈ ਟੂਲ ਖੋਜ ਵਰਤੋ। |
| **ਵਰਤਣਾ** | ਟੂਲ ਖੋਜਣ ਅਤੇ ਕਾਲ ਕਰਨ ਲਈ ਇੱਕ MCP-ਅਨੁਕੂਲ ਐਂਡਪੌਇੰਟ ਨਾਲ ਏਜੰਟ ਜੋੜੋ। |
| **ਗਵਰਨ ਕਰਨਾ** | ਪਹੁੰਚ, ਨੀਤੀਆਂ ਅਤੇ ਵਰਜਨ ਪ੍ਰਮੋਸ਼ਨ ਦਾ ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਪ੍ਰਬੰਧਨ ਕਰੋ। |

ਵਰਤੋਂ ਲਈ ਇੰਟਰਫੇਸ **ਖੁੱਲ੍ਹਾ ਹੈ**: ਕੋਈ ਵੀ MCP-ਅਨੁਕੂਲ ਰਨਟਾਈਮ ਜਾਂ ਕਲਾਇੰਟ ਟੂਲਬਾਕਸ ਵਰਤ ਸਕਦਾ ਹੈ—
Microsoft Agent Framework, LangGraph, GitHub Copilot, Claude Code, Microsoft Copilot Studio ਜਾਂ
ਕਸਟਮ ਕੋਡ।

ਟੂਲਬਾਕਸ ਵੱਖ-ਵੱਖ ਕਿਸਮਾਂ ਦੇ ਏਜੰਟਾਂ ਵਿੱਚ ਸਾਂਝੇ ਕੀਤੇ ਜਾ ਸਕਦੇ ਹਨ, ਸਿਰਫ਼ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ ਨਹੀਂ।
Microsoft Copilot harness ਵਰਤਣ ਵਾਲਾ ਇੱਕ prompt agent **(ਪ੍ਰੀਵਿਊ)** ਟੂਲਬਾਕਸ ਨੂੰ ਕਾਲ ਕਰ ਸਕਦਾ ਹੈ, ਪਰ ਉਸਦੀ ਆਪਣੀ
ਇੰਸਟੈਂਸ ਪਛਾਣ ਨੂੰ **Foundry User** ਦੀ ਭੂਮਿਕਾ ਪ੍ਰੋਜੈਕਟ 'ਤੇ ਲੋੜੀਂਦੀ ਹੈ, ਤੁਹਾਡੀ ਯੂਜ਼ਰ ਭੂਮਿਕਾ ਤੋਂ ਵੱਖਰੇ ਤੌਰ 'ਤੇ।
ਇਹ ਭੂਮਿਕਾ ਏਜੰਟ ਬਣਨ ਤੋਂ ਬਾਅਦ ਹੀ ਦਿਓ; ਵੇਖੋ
[harness ਪਛਾਣ ਦੀਆਂ ਪੂਰਵ-ਲੋੜਾਂ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### ਟੂਲਬਾਕਸ ਵਿੱਚ ਕਿਹੜੀਆਂ ਕਿਸਮਾਂ ਦੇ ਟੂਲ ਹੋ ਸਕਦੇ ਹਨ

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill ਹਵਾਲੇ (ਪ੍ਰੀਵਿਊ), ਅਤੇ ਨਾਲ
**Guardrail (RAI) ਨੀਤੀ** ਜੋ ਟੂਲਬਾਕਸ ਪੱਧਰ 'ਤੇ ਲਾਗੂ ਕੀਤੀ ਜਾਂਦੀ ਹੈ।

> **ਸੁਝਾਅ:** ਵੱਖਰੇ ਨਾਮ ਅਤੇ ਸਪਸ਼ਟ ਵੇਰਵੇ ਵਰਤੋ ਤਾਂ ਜੋ ਮਾਡਲ ਮਿਲਦੇ-ਜੁਲਦੇ ਟੂਲਾਂ ਵਿੱਚ ਫ਼ਰਕ ਕਰ ਸਕੇ।
> ਵੇਖੋ [toolbox ਗਾਈਡ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ਟੂਲ, ਖੇਤਰ, ਮਾਡਲ ਅਤੇ ਕਲਾਇੰਟ ਅਨੁਸਾਰ ਸਮਰਥਨ ਲਈ।

---

## 3. ਟੂਲਬਾਕਸ ਬਣਾਉਣਾ

ਕੋਰਸ ਦੇ `azure-ai-projects` ਪੈਕੇਜ ਨਾਲ, ਵਰਤੋ `project.toolboxes.create_version` ਅਤੇ ਇੱਕ
ਟੂਲਬਾਕਸ-ਵਿਸ਼ੇਸ਼ ਟੂਲ ਕਲਾਸ। ਹੇਠਾਂ ਦਿੱਤੀ ਉਦਾਹਰਨ ਸਿਰਫ਼ ਪੜ੍ਹਨ-ਯੋਗ
Microsoft Learn ਦਸਤਾਵੇਜ਼ ਖੋਜ ਵਾਲਾ ਵਰਜਨ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਦੀ ਹੈ। **ਇਸਨੂੰ ਚਲਾਉਣ ਨਾਲ ਤੁਹਾਡੇ Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਲਿਖਿਆ ਜਾਂਦਾ ਹੈ**. ਜੇ ਤੁਹਾਡੇ ਕੋਲ ਪਹਿਲਾਂ ਹੀ
ਟੂਲਬਾਕਸ ਹੈ, ਤਾਂ ਇਹ ਕਦਮ ਛੱਡੋ ਅਤੇ ਇਸਦਾ ਵਰਤੋਂਕਾਰ ਐਂਡਪੌਇੰਟ ਵਰਤੋ।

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

ਜਨਤਕ Learn MCP ਸਰਵਰ ਨੂੰ ਅਗਲੇ ਪੱਧਰ ਦੇ ਕ੍ਰੈਡੈਂਸ਼ਲ ਦੀ ਲੋੜ ਨਹੀਂ। ਸੁਰੱਖਿਅਤ ਸਰਵਰ ਲਈ,
Foundry **ਕਨੈਕਸ਼ਨ** ਕੌਂਫਿਗਰ ਕਰੋ ਅਤੇ ਇਸਦਾ ਹਵਾਲਾ ਦਿਓ `project_connection_id`; ਆਪਣੇ ਏਜੰਟ ਵਿੱਚ API
ਕੁੰਜੀ ਨਾ ਰੱਖੋ। ਤੁਸੀਂ REST API ਰਾਹੀਂ ਵੀ ਟੂਲਬਾਕਸਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰ ਸਕਦੇ ਹੋ, `azd`, ਜਾਂ Foundry Toolkit ਰਾਹੀਂ।

---

## 4. ਆਪਣੇ ਏਜੰਟ ਤੋਂ ਟੂਲਬਾਕਸ ਵਰਤਣਾ

ਇੱਕ ਟੂਲਬਾਕਸ **MCP ਐਂਡਪੌਇੰਟ**. ਉਪਲਬਧ ਕਰਵਾਉਂਦਾ ਹੈ। ਇਸਦੇ ਦੋ ਤਰੀਕੇ ਹਨ:

| ਭੂਮਿਕਾ | ਐਂਡਪੌਇੰਟ | ਕਦੋਂ ਵਰਤਣਾ ਹੈ |
|------|----------|-------------|
| **ਟੂਲਬਾਕਸ ਵਰਤੋਂਕਾਰ** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | ਏਜੰਟਾਂ ਨੂੰ ਜੋੜੋ। ਇਹ ਹਮੇਸ਼ਾ **ਡਿਫਾਲਟ ਵਰਜਨ**. |
| **ਟੂਲਬਾਕਸ ਡਿਵੈਲਪਰ** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | ਪ੍ਰਮੋਟ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਕਿਸੇ ਖਾਸ ਵਰਜਨ ਦੀ ਜਾਂਚ ਕਰੋ। |

> **ਏਜੰਟਾਂ ਨੂੰ *ਵਰਤੋਂਕਾਰ* ਐਂਡਪੌਇੰਟ ਨਾਲ ਜੋੜੋ.** ਕਿਉਂਕਿ ਇਹ ਹਮੇਸ਼ਾ ਡਿਫਾਲਟ ਵਰਜਨ ਦਿੰਦਾ ਹੈ, ਤੁਸੀਂ
> ਨਵੇਂ ਵਰਜਨਾਂ ਨੂੰ ਪ੍ਰਮੋਟ ਕਰ ਸਕਦੇ ਹੋ **ਏਜੰਟ ਕੋਡ ਬਦਲੇ ਜਾਂ ਮੁੜ ਡਿਪਲੌਏ ਕੀਤੇ ਬਿਨਾਂ**.

### ਸਥਾਨਕ ਏਜੰਟ ਨੂੰ ਜੋੜੋ

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) ਵਰਤਦਾ ਹੈ `FoundryToolbox`, ਜੋ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ
ਪ੍ਰੀ-ਰਿਲੀਜ਼ `agent-framework-foundry-hosting` ਪੈਕੇਜ ਵੱਲੋਂ। ਮਾਡਲ ਸੇਵਾ ਦੁਆਰਾ ਚਲਾਏ ਗਏ ਹੋਸਟ ਕੀਤੇ MCP ਟੂਲ ਤੋਂ ਵੱਖਰਾ,
ਇਹ ਐਡਾਪਟਰ ਤੁਹਾਡੇ ਏਜੰਟ ਪ੍ਰੋਸੈਸ ਵਿੱਚ ਚੱਲਦਾ ਹੈ। ਇਹ ਪ੍ਰਮਾਣਿਤ ਕਰਦਾ ਹੈ **ਦੋਵੇਂ** ਟੂਲ ਖੋਜ ਅਤੇ ਟੂਲ ਕਾਲਾਂ ਨੂੰ
ਅਤੇ ਟੂਲਬਾਕਸ ਦੀਆਂ ਪ੍ਰਤੀ-ਟੂਲ ਮਨਜ਼ੂਰੀ ਸੈਟਿੰਗਾਂ ਨੂੰ Agent Framework ਮਨਜ਼ੂਰੀ ਬੇਨਤੀਆਂ ਨਾਲ ਜੋੜਦਾ ਹੈ।

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

ਇਹ ਵੇਰੀਏਬਲ ਆਪਣੇ ਰੂਟ ਵਿੱਚ ਸੈੱਟ ਕਰੋ `.env`. ਆਪਣੇ ਟੂਲਬਾਕਸ ਦਾ ਭਰੋਸੇਯੋਗ HTTPS ਐਂਡਪੌਇੰਟ ਵਰਤੋ:
ਐਡਾਪਟਰ ਉਸ URL ਨੂੰ Foundry bearer token ਭੇਜਦਾ ਹੈ।

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **ਪਹਿਲਾਂ ਪੁਸ਼ਟੀ ਕਰੋ.** ਇੱਕ ਪ੍ਰਮਾਣਿਤ MCP ਕਲਾਇੰਟ ਵਰਤੋ, ਜਿਸ ਵਿੱਚ **ਵਰਜਨ-ਵਿਸ਼ੇਸ਼** ਐਂਡਪੌਇੰਟ ਅਤੇ
> `tools/list` ਹੋਣ, ਤਾਂ ਜੋ ਟੂਲਾਂ ਦੇ ਨਾਮ ਜਾਂਚੇ ਜਾ ਸਕਣ। ਸੂਚੀਬੱਧ ਹੋਣਾ ਖੋਜ ਦੀ ਪੁਸ਼ਟੀ ਕਰਦਾ ਹੈ, ਅਗਲੇ ਪੱਧਰ ਤੱਕ ਪਹੁੰਚ ਦੀ ਨਹੀਂ: ਵਰਜਨ ਪ੍ਰਮੋਟ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ
> ਸਿਰਫ਼ ਪੜ੍ਹਨ-ਯੋਗ ਟੂਲ ਕਾਲ ਦੀ ਜਾਂਚ ਕਰੋ।

### ਵਰਤੋਂ ਵਾਲਾ ਨਮੂਨਾ ਚਲਾਓ

ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ:

```bash
python lesson-6-toolbox/toolbox_agent.py
```

ਪੋਰਟ **8096**. ਲਈ ਛਪਿਆ ਸਥਾਨਕ DevUI URL ਖੋਲ੍ਹੋ। ਜੇ ਪੁੱਛਿਆ ਜਾਵੇ, ਤਾਂ
ਆਪਣੇ ਟਰਮੀਨਲ ਵਿੱਚ ਛਪਿਆ DevUI ਟੋਕਨ ਵਰਤੋ; ਇਹ ਸਿਰਫ਼ ਇਸ ਸਥਾਨਕ ਸੈਸ਼ਨ ਲਈ ਹੈ। ਉਪਰੋਕਤ ਉਦਾਹਰਨ ਲਈ ਪੁੱਛੋ, “Microsoft
Learn ਵਿੱਚ Foundry toolbox ਦੀਆਂ ਪੂਰਵ-ਲੋੜਾਂ ਖੋਜੋ।” ਖੋਜ ਮਨਜ਼ੂਰ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਟੂਲ ਦਾ ਨਾਮ ਅਤੇ ਆਰਗੂਮੈਂਟ ਵੇਖੋ। ਜੇ ਖੋਜ ਜਾਂ ਕਾਲ ਤੋਂ
ਵਾਪਸ ਆਵੇ `401` ਜਾਂ `403`, ਤਾਂ ਜਾਂਚੋ ਕਿ ਕਿਹੜੀ ਪਛਾਣ
ਟੂਲਬਾਕਸ ਤੱਕ ਪਹੁੰਚਦੀ ਹੈ ਅਤੇ ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਕਿਹੜਾ ਕਨੈਕਸ਼ਨ ਇਸਦੀ ਅਗਲੀ ਸੇਵਾ ਤੱਕ ਪਹੁੰਚਦਾ ਹੈ।

ਨਮੂਨੇ ਦੀ ਵਾਇਰਿੰਗ ਜਾਂਚਣ ਲਈ **Azure ਤੋਂ ਬਿਨਾਂ**, ਚਲਾਓ `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
ਇਹ loopback MCP ਸਰਵਰ ਅਤੇ ਨਕਲੀ ਟੋਕਨ ਵਰਤਦਾ ਹੈ, Foundry ਪ੍ਰੋਜੈਕਟ ਨਹੀਂ।

---

## 5. ਵਰਜਨਿੰਗ: ਟੂਲਾਂ ਦੇ ਬਦਲਾਅ ਸੁਰੱਖਿਅਤ ਢੰਗ ਨਾਲ ਜਾਰੀ ਕਰੋ

Toolbox ਵਰਜਨਿੰਗ ਤੁਹਾਨੂੰ ਇਹ ਸਪਸ਼ਟ ਨਿਯੰਤਰਣ ਦਿੰਦੀ ਹੈ ਕਿ ਬਦਲਾਅ ਕਦੋਂ ਲਾਗੂ ਹੋਣ:

1. **ਬਣਾਓ** ਅੱਪਡੇਟ ਕੀਤੇ ਟੂਲ ਸਮੂਹ ਨਾਲ ਨਵਾਂ ਟੂਲਬਾਕਸ ਵਰਜਨ।
2. **ਜਾਂਚੋ** ਇਸਨੂੰ ਵਰਜਨ-ਵਿਸ਼ੇਸ਼ (ਡਿਵੈਲਪਰ) ਐਂਡਪੌਇੰਟ ਦੇ ਖ਼ਿਲਾਫ਼।
3. **ਪ੍ਰਮੋਟ ਕਰੋ** ਇਸਨੂੰ `default_version` ਜਦੋਂ ਤੁਸੀਂ ਤਿਆਰ ਹੋਵੋ।

ਹਰ ਏਜੰਟ ਜੋ **ਵਰਤੋਂਕਾਰ** ਐਂਡਪੌਇੰਟ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਦਾ ਹੈ, ਉਹ ਪ੍ਰਮੋਟ ਕੀਤਾ ਵਰਜਨ ਆਪਣੇ ਆਪ ਲੈ ਲੈਂਦਾ ਹੈ— **ਕੋਈ
ਕੋਡ ਬਦਲਾਅ ਨਹੀਂ, ਮੁੜ ਡਿਪਲੌਇਮੈਂਟ ਨਹੀਂ**. (ਤੁਹਾਡੇ ਵੱਲੋਂ ਬਣਾਇਆ ਪਹਿਲਾ ਵਰਜਨ ਆਪਣੇ ਆਪ ਡਿਫਾਲਟ ਬਣ ਜਾਂਦਾ ਹੈ।)

ਇਹ ਟੂਲ-ਗਵਰਨੈਂਸ ਵਿੱਚ ਨੀਲੇ/ਹਰੇ ਡਿਪਲੌਇਮੈਂਟ ਵਰਗਾ ਹੈ: ਤੁਸੀਂ ਬਦਲਾਅ ਨੂੰ ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਪਰਖਦੇ ਹੋ,
ਫਿਰ ਇੱਕੋ ਵਾਰ ਸਾਰੇ ਵਰਤੋਂਕਾਰਾਂ ਲਈ ਡਿਫਾਲਟ ਬਦਲ ਦਿੰਦੇ ਹੋ।

---

## 6. ਗਵਰਨੈਂਸ: Toolbox ਨਿਯੰਤਰਣ ਕਿਵੇਂ ਬਿਹਤਰ ਕਰਦਾ ਹੈ

Toolbox **ਮੂਲ ਰੂਪ ਵਿੱਚ ਗਵਰਨ ਕੀਤਾ ਜਾਂਦਾ ਹੈ**. ਗਵਰਨੈਂਸ ਦੇ ਉਹ ਨਿਯੰਤਰਣ ਜਿਨ੍ਹਾਂ ਬਾਰੇ ਤੁਹਾਨੂੰ ਪਤਾ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ:

- **RBAC.** ਦਿਓ **Foundry User** ਭੂਮਿਕਾ ਟੂਲਬਾਕਸ ਦੇ ਪ੍ਰੋਜੈਕਟ 'ਤੇ **ਡਿਵੈਲਪਰ** ਨੂੰ ਜੋ
  ਵਰਜਨਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਦਾ ਹੈ ਅਤੇ OAuth ਫਲੋ ਲਈ ਹਰੇਕ **ਅੰਤਿਮ ਵਰਤੋਂਕਾਰ** ਨੂੰ, ਜਿਸਦੀ ਪਛਾਣ ਪ੍ਰੌਕਸੀ ਰਾਹੀਂ ਵਰਤੀ ਜਾਂਦੀ ਹੈ।
  Prompt agents ਨੂੰ ਆਪਣੀ ਇੰਸਟੈਂਸ ਪਛਾਣ 'ਤੇ ਵੀ ਇਹ ਭੂਮਿਕਾ ਦੇਣੀ ਲੋੜੀਂਦੀ ਹੈ। ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ,
  ਕਾਲ ਕਰਨ ਵਾਲੀ ਪਛਾਣ ਅਤੇ ਕਨੈਕਸ਼ਨ ਦੀਆਂ ਪ੍ਰਮਾਣੀਕਰਨ ਲੋੜਾਂ ਦੀ ਜਾਂਚ ਕਰੋ; ਇਹ ਨਾ ਮੰਨੋ ਕਿ
  ਤੁਹਾਡੀਆਂ ਡਿਵੈਲਪਰ ਇਜਾਜ਼ਤਾਂ ਰਨਟਾਈਮ 'ਤੇ ਵੀ ਲਾਗੂ ਹੋਣਗੀਆਂ।
- **ਕੇਂਦਰੀਕ੍ਰਿਤ ਕ੍ਰੈਡੈਂਸ਼ਲ.** ਟੂਲ ਕ੍ਰੈਡੈਂਸ਼ਲ Foundry **ਕਨੈਕਸ਼ਨਾਂ**, ਵਿੱਚ ਰੱਖੇ ਜਾਂਦੇ ਹਨ, ਏਜੰਟ ਕੋਡ
  ਜਾਂ `.env` ਫਾਈਲਾਂ ਵਿੱਚ ਨਹੀਂ। ਪਲੇਟਫਾਰਮ ਰਨਟਾਈਮ 'ਤੇ ਉਨ੍ਹਾਂ ਨੂੰ ਇੰਜੈਕਟ ਕਰਦਾ ਅਤੇ ਟੋਕਨ ਰਿਫ੍ਰੈਸ਼ ਕਰਦਾ ਹੈ।
- **ਗਾਰਡਰੇਲ (RAI ਨੀਤੀ).** ਨਾਮ ਦਿੱਤੀ ਗਈ ਜ਼ਿੰਮੇਵਾਰ-AI ਨੀਤੀ ਨੂੰ ਟੂਲਬਾਕਸ ਵਰਜਨ ਨਾਲ ਜੋੜੋ
  `policies.rai_config.rai_policy_name`ਦੀ ਵਰਤੋਂ ਕਰਕੇ। ਇਹ **ਟੂਲਬਾਕਸ ਪੱਧਰ**, 'ਤੇ, ਕਿਸੇ ਵੀ
  ਮਾਡਲ-ਪੱਧਰੀ ਸਮੱਗਰੀ ਫਿਲਟਰ ਤੋਂ ਸੁਤੰਤਰ ਹੋ ਕੇ, ਟੂਲ ਇਨਪੁੱਟਾਂ ਅਤੇ ਆਉਟਪੁੱਟਾਂ ਦੀ ਜਾਂਚ ਕਰਦੀ ਹੈ।
- **MCP ਮਨਜ਼ੂਰੀ.** `tools/list` ਪ੍ਰਤੀ-ਟੂਲ ਨੀਤੀ ਦੀ ਰਿਪੋਰਟ ਕਰਦੀ ਹੈ। ਟੂਲਬਾਕਸ ਐਂਡਪੌਇੰਟ **ਨਹੀਂ**
  ਰੋਕਦਾ `tools/call` ਨੂੰ `require_approval="always"`ਲਈ: **ਏਜੰਟ ਰਨਟਾਈਮ** ਨੂੰ ਹਰ ਕਾਲ ਤੋਂ ਪਹਿਲਾਂ ਰੁਕ ਕੇ ਉਡੀਕ ਕਰਨੀ
  ਪੈਂਦੀ ਹੈ, ਜਦੋਂ ਤੱਕ ਵਰਤੋਂਕਾਰ ਫ਼ੈਸਲਾ ਨਾ ਕਰੇ। ਐਡਾਪਟਰ ਦੀ ਮੈਟਾਡਾਟਾ ਨੀਤੀ ਨੂੰ ਸਭ ਲਈ ਲਾਗੂ “ਕਦੇ ਮਨਜ਼ੂਰੀ ਨਾ ਮੰਗੋ” ਨਾਲ ਨਾ ਬਦਲੋ। ਵੇਖੋ
  ਇਹ ਵੀ [ਟੂਲ ਮਨਜ਼ੂਰੀ ਲਾਗੂ ਕਰੋ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **ਨਿੱਜੀ ਨੈੱਟਵਰਕਿੰਗ.** Toolbox ਉਹਨਾਂ ਉੱਦਮਾਂ ਲਈ ਵਰਚੁਅਲ-ਨੈੱਟਵਰਕ ਸੰਰਚਨਾਵਾਂ ਦਾ ਸਮਰਥਨ ਕਰਦਾ ਹੈ ਜੋ
  ਟ੍ਰੈਫਿਕ ਨੂੰ ਆਪਣੇ ਨੈੱਟਵਰਕ ਦੇ ਅੰਦਰ ਰੱਖਦੇ ਹਨ।
- **ਦਿੱਖ.** ਕਿਉਂਕਿ ਟੂਲ ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਕੈਟਾਲੌਗ ਕੀਤੇ ਜਾਂਦੇ ਹਨ, ਅਖ਼ੀਰ ਤੁਹਾਨੂੰ ਪਤਾ ਲੱਗਦਾ ਹੈ ਕਿ ਕੀ
  ਮੌਜੂਦ ਹੈ ਅਤੇ ਕੌਣ ਵਰਤਦਾ ਹੈ।

---

## ਅਭਿਆਸ

1. **ਪਾਠ 4 ਨੂੰ ਮੁੜ-ਸੰਰਚਿਤ ਕਰੋ.** ਪਾਠ 4 ਦਾ ਏਜੰਟ Microsoft Learn MCP ਟੂਲ ਨੂੰ ਹਾਰਡਕੋਡ ਕਰਦਾ ਹੈ। ਰੂਪਰੇਖਾ ਬਣਾਓ ਕਿ ਤੁਸੀਂ ਇਹ ਟੂਲ
   ਟੂਲਬਾਕਸ ਵਿੱਚ ਕਿਵੇਂ ਲਿਜਾਓਗੇ ਅਤੇ `agent-tools` ਨੂੰ ਟੂਲਬਾਕਸ ਵਰਤੋਂਕਾਰ `main.py` ਐਂਡਪੌਇੰਟ ਵੱਲ ਕਿਵੇਂ ਮੋੜੋਗੇ।
   ਵਿੱਚ ਕੀ ਬਦਲੇਗਾ `main.py`? ਉੱਥੇ ਕਿਹੜੀ ਚੀਜ਼ ਹੁਣ ਨਹੀਂ ਰਹੇਗੀ?
2. **ਵਰਜਨ ਅੱਪਗ੍ਰੇਡ ਦੀ ਯੋਜਨਾ ਬਣਾਓ.** ਤੁਹਾਨੂੰ ਪੰਜ ਏਜੰਟਾਂ ਵੱਲੋਂ ਵਰਤੇ ਜਾ ਰਹੇ ਲਾਈਵ ਟੂਲਬਾਕਸ ਵਿੱਚ Web Search ਟੂਲ ਜੋੜਨਾ ਹੈ।
   ਬਣਾਉਣ → ਜਾਂਚਣ → ਪ੍ਰਮੋਟ ਕਰਨ ਦੀ ਲੜੀ ਦੱਸੋ ਅਤੇ ਸਮਝਾਓ ਕਿ ਪੰਜਾਂ ਵਿੱਚੋਂ ਕਿਸੇ ਨੂੰ ਵੀ
   ਮੁੜ ਡਿਪਲੌਏ ਕਰਨ ਦੀ ਲੋੜ ਕਿਉਂ ਨਹੀਂ ਪਵੇਗੀ।
3. **ਪ੍ਰਮਾਣੀਕਰਨ ਪਛਾਣਾਂ ਚੁਣੋ.** ਇੱਕ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਲਈ ਜੋ OAuth-ਅਧਾਰਿਤ MCP ਟੂਲ ਨੂੰ
   ਟੂਲਬਾਕਸ ਰਾਹੀਂ ਕਾਲ ਕਰਦਾ ਹੈ, ਦੱਸੋ ਕਿ ਕਿਹੜੀਆਂ ਪਛਾਣਾਂ ਨੂੰ **Foundry User** ਭੂਮਿਕਾ ਦੀ ਲੋੜ ਹੈ ਅਤੇ ਕਿਉਂ।
4. **ਗਾਰਡਰੇਲ ਕਿੱਥੇ ਲਗਾਉਣਾ ਹੈ.** ਮਾਡਲ-ਪੱਧਰੀ ਸਮੱਗਰੀ ਫਿਲਟਰ ਅਤੇ
   ਟੂਲਬਾਕਸ ਗਾਰਡਰੇਲ ਵਿਚਲਾ ਫ਼ਰਕ ਸਮਝਾਓ ਅਤੇ ਇੱਕ ਅਜਿਹੀ ਸਥਿਤੀ ਦੱਸੋ ਜਿਸ ਵਿੱਚ ਖ਼ਾਸ ਤੌਰ 'ਤੇ ਟੂਲਬਾਕਸ ਗਾਰਡਰੇਲ ਦੀ ਲੋੜ ਹੋਵੇ।

---

## ਸੰਬੰਧਿਤ: ਸਕਿੱਲ

ਟੂਲਬਾਕਸ ਸਾਂਝਾ ਕਰਦਾ ਹੈ **ਟੂਲ** (ਉਹ ਚੀਜ਼ਾਂ ਜਿਨ੍ਹਾਂ ਨੂੰ ਏਜੰਟ ਕਾਲ ਕਰ ਸਕਦਾ ਹੈ)। ਇੱਕ **ਸਕਿੱਲ** ਸਾਂਝੀ ਕਰਦੀ ਹੈ **ਹਦਾਇਤਾਂ** (ਜਾਣਕਾਰੀ ਦਾ ਵਰਜਨਬੱਧ ਪੈਕੇਜ ਜਿਸਦੀ ਏਜੰਟ ਪਾਲਣਾ ਕਰਦਾ ਹੈ). [ਪਾਠ 14](../lesson-14-memory-and-skills/README.md) (ਪ੍ਰੀਵਿਊ) ਦੋਵਾਂ ਦੀ ਤੁਲਨਾ ਕਰਦਾ ਹੈ ਅਤੇ ਸਕਿੱਲ ਬਣਾਉਣ ਤੇ ਵਰਜਨ ਕਰਨ ਦਾ ਤਰੀਕਾ ਦਿਖਾਉਂਦਾ ਹੈ।

---

## ਸਰੋਤ

- [Foundry ਵਿੱਚ ਟੂਲਬਾਕਸ ਬਣਾਓ, ਜਾਂਚੋ ਅਤੇ ਡਿਪਲੌਏ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [ਟੂਲ ਕੈਟਾਲੌਗ — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry ਪ੍ਰੋਵਾਈਡਰ (ਟੂਲ)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [ਗਾਰਡਰੇਲ ਦੀ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [VS Code ਵਿੱਚ Foundry ਨਾਲ ਸ਼ੁਰੂਆਤ ਕਰੋ (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service ਦੀ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ Prompt agents](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Prompt agents ਨਾਲ Microsoft Copilot harness ਵਰਤੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਦੀ ਲਚਕੀਲੇਪਣ ਬਾਰੇ ਐਲਾਨ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness ਨਾਲ ਸੰਚਾਲਿਤ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ਨਾਲ Microsoft Agent Framework ਦਾ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**ਪਿਛਲਾ:** [ਪਾਠ 5 — ਪ੍ਰੋਡਕਸ਼ਨ ਹੋਸਟਡ ਏਜੰਟ](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **ਅਗਲਾ:** [ਪਾਠ 7 — ਬਹੁ-ਏਜੰਟ ਅਤੇ A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->