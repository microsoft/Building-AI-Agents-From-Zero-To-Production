# ਪਾਠ 7: ਬਹੁ-ਏਜੰਟ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ ਅਤੇ ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)

ਦੁਆਰਾ [ਪਾਠ 6](../lesson-6-toolbox/README.md) ਤੁਸੀਂ ਨਿਯੰਤਰਿਤ ਟੂਲ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਬਣਾ ਸਕਦੇ ਹੋ।
ਪਰ ਅਸਲ ਸਿਸਟਮਾਂ ਵਿੱਚ ਸ਼ਾਇਦ ਹੀ ਕਦੇ **ਇੱਕ** ਏਜੰਟ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ। ਜਿਵੇਂ-ਜਿਵੇਂ ਤੁਸੀਂ ਪੈਮਾਨਾ ਵਧਾਉਂਦੇ ਹੋ, ਤੁਸੀਂ **ਕਈ** ਏਜੰਟਾਂ ਨੂੰ ਜੋੜਦੇ ਹੋ — ਕੁਝ ਤੁਹਾਡੇ
ਆਪਣੇ ਹੁੰਦੇ ਹਨ, ਕੁਝ ਹੋਰ ਟੀਮਾਂ ਦੇ, ਅਤੇ ਕੁਝ ਪੂਰੀ ਤਰ੍ਹਾਂ ਹੋਰ ਸੰਸਥਾਵਾਂ ਵਿੱਚ ਚੱਲਦੇ ਹਨ। ਇਹ ਪਾਠ ਇਸ ਬਾਰੇ ਹੈ ਕਿ
ਏਜੰਟ ਕਿਵੇਂ **ਮਿਲ ਕੇ ਕੰਮ ਕਰਦੇ ਹਨ**.

ਤੁਸੀਂ ਬਹੁ-ਏਜੰਟ ਡਿਜ਼ਾਈਨ ਦਾ ਇੱਕ ਰੂਪ ਪਹਿਲਾਂ ਹੀ
[ਪਾਠ 2 ਦੇ `agent-orchestration.py`](../lesson-2-agent-development/README.md)ਵਿੱਚ ਵੇਖਿਆ ਸੀ: **ਹਵਾਲਗੀ**
ਪੈਟਰਨ, ਜਿਸ ਵਿੱਚ ਇੱਕ ਟ੍ਰਾਇਏਜ ਏਜੰਟ ਮਾਹਿਰਾਂ ਵੱਲ ਰੂਟ ਕਰਦਾ ਹੈ **ਇੱਕੋ ਪ੍ਰਕਿਰਿਆ ਦੇ ਅੰਦਰ**. ਇਹ ਪਾਠ ਤੁਹਾਨੂੰ
ਇੱਕ ਪੱਧਰ ਉੱਪਰ ਲੈ ਜਾਂਦਾ ਹੈ — **ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)**, ਇਹ ਸੁਤੰਤਰ ਤੌਰ 'ਤੇ ਚੱਲਣ ਵਾਲੇ ਏਜੰਟਾਂ ਲਈ ਖੁੱਲ੍ਹਾ ਪ੍ਰੋਟੋਕੋਲ ਹੈ, ਜੋ
**ਨੈੱਟਵਰਕ ਨਾਲ ਜੁੜੀਆਂ ਸੇਵਾਵਾਂ** ਹੁੰਦੇ ਹਨ ਅਤੇ ਪ੍ਰਕਿਰਿਆਵਾਂ, ਟੀਮਾਂ ਅਤੇ ਸੰਸਥਾਵਾਂ ਦੀਆਂ ਹੱਦਾਂ ਪਾਰ ਕਰਕੇ ਇੱਕ-ਦੂਜੇ ਨੂੰ ਕਾਲ ਕਰਦੇ ਹਨ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਇਸ ਵਿਚਲਾ ਫ਼ਰਕ ਸਮਝਾਓ **ਪ੍ਰਕਿਰਿਆ-ਅੰਦਰ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ** (ਹਵਾਲਗੀ/ਵਰਕਫ਼ਲੋਜ਼) ਅਤੇ
  **ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)** ਸੰਚਾਰ ਦਾ, ਅਤੇ ਸਹੀ ਵਿਕਲਪ ਚੁਣੋ।
- A2A ਦੇ ਮੁੱਖ ਹਿੱਸਿਆਂ ਦਾ ਵਰਣਨ ਕਰੋ: **ਏਜੰਟ ਕਾਰਡ**, **ਹੁਨਰ**, **ਟਾਸਕ**, ਅਤੇ **ਖੋਜ**.
- **ਇੱਕ** Microsoft Agent Framework ਏਜੰਟ ਨੂੰ A2A ਸੇਵਾ ਵਜੋਂ ਉਪਲਬਧ ਕਰਵਾਓ `A2AExecutor`.
- **ਇੱਕ** ਰਿਮੋਟ ਏਜੰਟ ਨੂੰ ਨੈੱਟਵਰਕ ਨਾਲ ਜੁੜੇ ਪੀਅਰ ਵਜੋਂ ਵਰਤੋ `A2AAgent`.
- A2A 'ਤੇ ਲਾਗੂ ਕਰੋ: **ਸੁਰੱਖਿਆ, ਪਛਾਣ, ਗਵਰਨੈਂਸ, ਨਿਰੀਖਣਯੋਗਤਾ ਅਤੇ ਲਾਗਤ**.

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. ਪੂਰਾ ਕੀਤਾ ਹੋਵੇ [ਪਾਠ 2](../lesson-2-agent-development/README.md) (ਏਜੰਟ ਵਿਕਾਸ ਅਤੇ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ).
2. ਲਈ **ਸਰਵਰ**, ਇੱਕ **Microsoft Foundry** ਪ੍ਰੋਜੈਕਟ, ਜਿਸ ਵਿੱਚ ਇੱਕ `gpt-5-codex` ਡਿਪਲਾਇਮੈਂਟ ਹੋਵੇ, ਅਤੇ
   **Azure CLI** ਨਾਲ ਪ੍ਰਮਾਣਿਤ ਹੋਵੇ `az login`. ਸਥਾਨਕ ਕਲਾਇੰਟ ਨੂੰ Azure ਪ੍ਰਮਾਣ ਪੱਤਰਾਂ ਦੀ ਲੋੜ ਨਹੀਂ ਹੈ।
3. **Python 3.12+** ਕੋਰਸ ਦੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਇੰਸਟਾਲ ਕੀਤੀਆਂ ਹੋਣ (`python -m pip install -r requirements.txt`
   ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ). `agent-framework-a2a` **ਅਡੈਪਟਰ** ਪ੍ਰੀ-ਰਿਲੀਜ਼ ਹੈ; ਇਸ ਨਮੂਨੇ ਵਿੱਚ
   1.x A2A Python SDK ਦਾ `http-server` ਐਕਸਟਰਾ ਅਤੇ HTTP ਸੇਵਾ ਲਈ Uvicorn ਵਰਤਿਆ ਗਿਆ ਹੈ।
4. ਸੈੱਟ ਕਰੋ `FOUNDRY_PROJECT_ENDPOINT` ਰੂਟ ਵਿੱਚ `.env`. ਜੇ ਤੁਹਾਡੇ ਕੋਡਿੰਗ ਡਿਪਲਾਇਮੈਂਟ ਦਾ ਕਸਟਮ
   ਨਾਮ ਹੈ, ਤਾਂ `FOUNDRY_CODING_MODEL` ਉਸ ਨਾਮ 'ਤੇ ਸੈੱਟ ਕਰੋ; ਡਿਫ਼ਾਲਟ ਹੈ `gpt-5-codex`.

---

## 1. ਏਜੰਟਾਂ ਦੇ ਇਕੱਠੇ ਕੰਮ ਕਰਨ ਦੇ ਦੋ ਤਰੀਕੇ

ਕੋਈ ਇੱਕੋ "ਬਹੁ-ਏਜੰਟ" ਪੈਟਰਨ ਨਹੀਂ ਹੁੰਦਾ। ਉਹ ਪੈਟਰਨ ਚੁਣੋ ਜੋ ਤੁਹਾਡੀ **ਹੱਦ**:

| ਪੈਟਰਨ | ਏਜੰਟ ਕਿੱਥੇ ਚੱਲਦੇ ਹਨ | ਉਹ ਕਿਵੇਂ ਜੁੜਦੇ ਹਨ | ਕਦੋਂ ਵਰਤਣਾ ਹੈ |
|---------|------------------|------------------|----------|
| **ਹਵਾਲਗੀ / ਵਰਕਫ਼ਲੋ** (ਪਾਠ 2) | ਇੱਕ ਪ੍ਰਕਿਰਿਆ, ਇੱਕ ਕੋਡਬੇਸ | ਮੈਮੋਰੀ ਵਿੱਚ ਗ੍ਰਾਫ (`HandoffBuilder`, `WorkflowBuilder`) | ਸਾਰੇ ਏਜੰਟ ਤੁਹਾਡੇ ਮਾਲਕੀ ਹੱਕ ਹੇਠ ਹਨ ਅਤੇ ਤੁਸੀਂ ਉਨ੍ਹਾਂ ਨੂੰ ਇਕੱਠੇ ਡਿਪਲੌਏ ਕਰਦੇ ਹੋ। |
| **ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)** (ਇਹ ਪਾਠ) | ਵੱਖਰੀਆਂ ਸੇਵਾਵਾਂ, ਵੱਖਰੇ ਜੀਵਨ-ਚੱਕਰ | ਖੁੱਲ੍ਹਾ **A2A ਪ੍ਰੋਟੋਕੋਲ** HTTP ਰਾਹੀਂ, ਜਿਸ ਦੀ ਖੋਜ **ਏਜੰਟ ਕਾਰਡਾਂ** | ਏਜੰਟ ਵੱਖ-ਵੱਖ ਟੀਮਾਂ ਦੀ ਮਲਕੀਅਤ ਹਨ/ਸੰਸਥਾਵਾਂ ਵਿੱਚ ਹਨ, ਸੁਤੰਤਰ ਤੌਰ 'ਤੇ ਪੈਮਾਨਾ ਵਧਾਉਂਦੇ ਹਨ, ਜਾਂ ਵੱਖਰੇ ਫਰੇਮਵਰਕਾਂ ਵਿੱਚ ਲਿਖੇ ਗਏ ਹਨ। |

ਹਵਾਲਗੀ ਦਾ ਸੰਬੰਧ ਹੈ **ਐਪਲੀਕੇਸ਼ਨ ਦੇ ਅੰਦਰ ਰੂਟਿੰਗ ਨਾਲ**. A2A ਦਾ ਸੰਬੰਧ ਹੈ **ਏਜੰਟਾਂ ਨੂੰ ਇਸ ਤਰ੍ਹਾਂ ਜੋੜਨ ਨਾਲ ਕਿ ਉਹ
ਸੁਤੰਤਰ ਸੇਵਾਵਾਂ** ਹੋਣ — ਇਹ ਏਜੰਟਾਂ ਲਈ ਫੰਕਸ਼ਨ ਕਾਲਾਂ ਤੋਂ ਮਾਈਕ੍ਰੋਸੇਵਾਵਾਂ ਵੱਲ ਜਾਣ ਦੇ ਬਰਾਬਰ ਹੈ।

ਤੁਸੀਂ ਇੱਥੇ ਜੋ ਕਸਟਮ ਬਹੁ-ਏਜੰਟ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ ਅਤੇ ਨੈੱਟਵਰਕ ਵਾਲੇ A2A ਪੀਅਰ ਬਣਾਉਂਦੇ ਹੋ, ਉਹ Foundry ਵਿੱਚ
**ਹੋਸਟ ਕੀਤੇ-ਏਜੰਟ** ਰਾਹ ਵਿੱਚ ਆਉਂਦੇ ਹਨ; Microsoft 365 Copilot ਦੇ **ਕਸਟਮ ਇੰਜਣ ਏਜੰਟ** ਵੀ
ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ ਦ੍ਰਿਸ਼ਾਂ ਦਾ ਸਮਰਥਨ ਕਰਦੇ ਹਨ।
Microsoft Copilot ਹਾਰਨੈੱਸ **(ਪ੍ਰੀਵਿਊ)** Foundry ਵਿੱਚ ਬਣੇ ਸਬਏਜੰਟਾਂ ਨੂੰ ਕੰਮ ਸੌਂਪ ਸਕਦਾ ਹੈ, ਪਰ
ਇਹ ਸੁਤੰਤਰ ਤੌਰ 'ਤੇ ਡਿਪਲੌਏ ਕੀਤੇ ਨੈੱਟਵਰਕ ਵਾਲੇ A2A ਪੀਅਰਾਂ ਵਰਗੀ ਹੱਦ ਨਹੀਂ ਹੈ।
Foundry ਦਾ [ਪ੍ਰਬੰਧਿਤ A2A ਟੂਲ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ਰਿਮੋਟ ਏਜੰਟਾਂ ਨੂੰ **ਕਾਲ ਕਰਨ ਦਾ** ਇੱਕ ਵੱਖਰਾ ਤਰੀਕਾ ਹੈ: `a2a` ਪ੍ਰੋਟੋਕੋਲ 1.0 ਲਈ ਆਮ ਉਪਲਬਧਤਾ ਵਿੱਚ ਹੈ;
`a2a_preview` ਪ੍ਰੋਟੋਕੋਲ 0.3 ਲਈ ਹਾਲੇ ਪ੍ਰੀਵਿਊ ਹੈ। ਇੱਥੇ ਤੁਸੀਂ ਖੁਦ **ਸਰਵਰ ਅਤੇ ਕਲਾਇੰਟ ਚਲਾਉਂਦੇ ਹੋ**;
ਨਮੂਨੇ ਵੱਲੋਂ ਦੋਵਾਂ ਵਿੱਚੋਂ ਕਿਸੇ ਨੂੰ ਡਿਪਲੌਏ ਨਹੀਂ ਕੀਤਾ ਜਾਂਦਾ।

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **ਉਹਨਾਂ ਨੂੰ ਜੋੜੋ.** ਇੱਕ ਆਰਕੇਸਟ੍ਰੇਟਰ ਜੋ ਤੁਸੀਂ `HandoffBuilder` ਨਾਲ ਬਣਾਉਂਦੇ ਹੋ, ਉਸ ਵਿੱਚ **ਰਿਮੋਟ A2A ਏਜੰਟ**
> ਭਾਗੀਦਾਰ ਹੋ ਸਕਦੇ ਹਨ — ਪ੍ਰਕਿਰਿਆ-ਅੰਦਰ ਰੂਟਿੰਗ ਉਹਨਾਂ ਸੇਵਾਵਾਂ ਵੱਲ, ਜੋ ਕਿਤੇ ਵੀ ਚੱਲ ਸਕਦੀਆਂ ਹਨ।

---

## 2. A2A ਦੇ ਮੁੱਖ ਹਿੱਸੇ

A2A ਇੱਕ **ਖੁੱਲ੍ਹਾ ਪ੍ਰੋਟੋਕੋਲ** (ਹੈ, Microsoft-ਵਿਸ਼ੇਸ਼ ਨਹੀਂ), ਇਸ ਲਈ A2A ਏਜੰਟ ਨੂੰ Microsoft
Agent Framework, LangGraph, ਕਸਟਮ ਕੋਡ ਜਾਂ ਕਿਸੇ ਹੋਰ ਕੰਪਨੀ ਦੇ ਸਟੈਕ ਵੱਲੋਂ ਵਰਤਿਆ ਜਾ ਸਕਦਾ ਹੈ। ਚਾਰ ਧਾਰਨਾਵਾਂ ਮਹੱਤਵਪੂਰਨ ਹਨ:

- **ਏਜੰਟ ਕਾਰਡ** — ਇੱਕ ਛੋਟਾ JSON ਦਸਤਾਵੇਜ਼, ਜੋ ਇੱਥੇ ਪ੍ਰਕਾਸ਼ਿਤ ਕੀਤਾ ਜਾਂਦਾ ਹੈ
  `/.well-known/agent-card.json`, ਅਤੇ ਏਜੰਟ ਦਾ **ਨਾਮ, ਵੇਰਵਾ, URL, ਵਰਜਨ,
  ਹੁਨਰ ਅਤੇ ਸਮਰੱਥਾਵਾਂ ਦਰਸਾਉਂਦਾ ਹੈ।**. ਇਸ ਤਰ੍ਹਾਂ ਕਲਾਇੰਟ **ਖੋਜਦਾ ਹੈ** ਕਿ ਰਿਮੋਟ ਏਜੰਟ ਕੀ ਕਰ ਸਕਦਾ ਹੈ।
- **ਹੁਨਰ** — ਏਜੰਟ ਵੱਲੋਂ ਕੀਤੇ ਜਾ ਸਕਣ ਵਾਲੇ ਐਲਾਨੇ ਕੰਮ (`id`, `name`, `description`, `tags`,
  `examples`). ਕਲਾਇੰਟ (ਅਤੇ ਮਾਡਲ) ਇਹ ਫ਼ੈਸਲਾ ਕਰਨ ਲਈ ਵਰਤਦੇ ਹਨ ਕਿ ਇਸ ਨੂੰ ਕਾਲ ਕਰਨਾ ਹੈ ਜਾਂ ਨਹੀਂ।
- **ਟਾਸਕ** — ਕੋਈ ਸੇਵਾ ਸੁਨੇਹਾ ਸਿੱਧਾ ਵਾਪਸ ਕਰ ਸਕਦੀ ਹੈ ਜਾਂ ਬੇਨਤੀ ਨੂੰ **ਟਾਸਕ** (ਜਮ੍ਹਾਂ ਕੀਤਾ →
  ਚੱਲ ਰਿਹਾ ਹੈ → ਪੂਰਾ ਹੋਇਆ/ਅਸਫਲ ਹੋਇਆ)ਵਜੋਂ ਟ੍ਰੈਕ ਕਰ ਸਕਦੀ ਹੈ। ਇਹ ਸਰਵਰ ਟਾਸਕਾਂ ਨੂੰ ਮੈਮੋਰੀ ਵਿੱਚ ਟ੍ਰੈਕ ਕਰਦਾ ਹੈ ਅਤੇ ਏਜੰਟ ਦੇ
  ਸਟ੍ਰੀਮ ਕੀਤੇ ਟੈਕਸਟ ਨੂੰ ਇੱਕ **ਆਰਟੀਫੈਕਟ**: ਵਜੋਂ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਦਾ ਹੈ—ਇਹ ਉਹ ਆਉਟਪੁੱਟ ਹੈ ਜੋ ਕਲਾਇੰਟ ਪੂਰੇ ਹੋਏ ਟਾਸਕ ਤੋਂ ਪੜ੍ਹਦਾ ਹੈ।
- **ਖੋਜ** — ਸਿਰਫ਼ URL ਦਿੱਤੇ ਜਾਣ 'ਤੇ ਕਲਾਇੰਟ ਏਜੰਟ ਕਾਰਡ ਪ੍ਰਾਪਤ ਕਰਦਾ ਹੈ ਅਤੇ ਜਾਣ ਲੈਂਦਾ ਹੈ ਕਿ ਏਜੰਟ ਨੂੰ ਕਿਵੇਂ ਕਾਲ ਕਰਨਾ ਹੈ।

---

## 3. ਏਜੰਟ ਨੂੰ A2A ਸੇਵਾ ਵਜੋਂ ਉਪਲਬਧ ਕਰਵਾਓ — `a2a_server.py`

ਦਾ **ਬਣਾਓ/ਸੇਵਾ** ਪਾਸਾ ਕੋਡਿੰਗ ਸਹਾਇਕ ਨੂੰ ਇਸ ਨਾਲ ਲਪੇਟਦਾ ਹੈ `A2AExecutor`.
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` ਦਾ ਏਜੰਟ ਕਾਰਡ
ਘੋਸ਼ਿਤ ਕਰਦਾ ਹੈ `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: ਕਲਾਇੰਟ
ਇਹ ਦੋਵੇਂ ਗੱਲਾਂ ਜਾਣਦਾ ਹੈ ਕਿ ਸੁਨੇਹਾ ਕਿੱਥੇ ਭੇਜਣਾ ਹੈ ਅਤੇ ਇਸ ਨੂੰ ਕਿਵੇਂ ਐਨਕੋਡ ਕਰਨਾ ਹੈ। ਦੂਜਾ, ਸਰਵਰ ਦੋ ਰੂਟ ਜੋੜਦਾ ਹੈ:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

ਧਿਆਨ ਦਿਓ ਕਿ ਏਜੰਟ ਦਾ ਕੋਡ **ਬਦਲਿਆ ਨਹੀਂ** — `A2AExecutor` ਤੁਹਾਡੇ ਮੌਜੂਦਾ ਏਜੰਟ ਨੂੰ ਪ੍ਰੋਟੋਕੋਲ ਲਈ ਅਨੁਕੂਲ ਬਣਾਉਂਦਾ ਹੈ।
ਨਮੂਨੇ ਦਾ `FoundryTextExecutor` Responses ਸਟ੍ਰੀਮ ਦੀ ਇੱਕ ਵਿਸ਼ੇਸ਼ਤਾ ਬਰਕਰਾਰ ਰੱਖਦਾ ਹੈ: ਅੰਤਿਮ
ਟੈਕਸਟ ਸਨੈਪਸ਼ਾਟ **ਦੀ ਥਾਂ ਲੈਂਦਾ ਹੈ** ਸਟ੍ਰੀਮ ਕੀਤੇ ਟੁਕੜਿਆਂ ਦੀ, ਤਾਂ ਜੋ ਜਵਾਬ ਦੂਜੀ ਵਾਰ ਨਾ ਜੁੜੇ।
ਏਜੰਟ ਕਾਰਡ ਹੀ ਇਸ ਨੂੰ **ਖੋਜਯੋਗ** ਬਣਾਉਂਦਾ ਹੈ, ਕਿਸੇ ਵੀ A2A ਕਲਾਇੰਟ ਲਈ।

---

## 4. ਰਿਮੋਟ ਏਜੰਟ ਦੀ ਵਰਤੋਂ ਕਰੋ — `a2a_client.py`

ਦਾ **ਵਰਤੋਂ** ਪਾਸਾ ਰਿਮੋਟ ਏਜੰਟ ਨਾਲ ਜੁੜਦਾ ਹੈ **URL ਰਾਹੀਂ**, ਉਸ ਦਾ ਏਜੰਟ ਕਾਰਡ ਪ੍ਰਾਪਤ ਕਰਦਾ ਹੈ ਅਤੇ ਉਸ ਨੂੰ
ਬਿਲਕੁਲ ਸਥਾਨਕ ਏਜੰਟ ਵਾਂਗ ਕਾਲ ਕਰਦਾ ਹੈ। ਵੇਖੋ [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

ਇੱਥੇ `url` ਭਰੋਸੇਯੋਗ ਸਰਵਰ ਦਾ ਬੇਸ URL ਹੈ। ਸਿਰਫ਼ `url` ਦੇਣਾ `A2AAgent` ਇੱਕ ਘੱਟੋ-ਘੱਟ ਕਾਰਡ ਬਣਾਉਂਦਾ
ਹੈ, ਨਾ ਕਿ ਪ੍ਰਕਾਸ਼ਿਤ ਕਾਰਡ ਪ੍ਰਾਪਤ ਕਰਦਾ ਹੈ।

A2A ਦਾ ਮਕਸਦ ਇਹੀ ਹੈ: ਕਾਲ ਕਰਨ ਵਾਲੇ ਦੇ ਪਾਸੇ ਤੋਂ ਰਿਮੋਟ ਏਜੰਟ ਕਿਸੇ ਵੀ ਹੋਰ
`agent_framework` ਏਜੰਟ ਵਾਂਗ ਵਰਤਾਅ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਤੁਸੀਂ ਇਸ ਨੂੰ ਵਰਕਫ਼ਲੋ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰ ਸਕਦੇ ਹੋ ਜਾਂ ਇਸ ਨੂੰ ਕੰਮ ਸੌਂਪ ਸਕਦੇ ਹੋ — ਭਾਵੇਂ ਇਹ ਚੱਲਦਾ ਹੋਵੇ
ਕਿਸੇ ਵੱਖਰੀ ਪ੍ਰਕਿਰਿਆ ਵਿੱਚ, ਵੱਖਰੀ ਮਸ਼ੀਨ 'ਤੇ ਅਤੇ ਕਿਸੇ ਵੱਖਰੀ ਟੀਮ ਦੀ ਮਲਕੀਅਤ ਹੇਠ।

### ਇਸ ਨੂੰ ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਚਲਾਓ

ਇਹ ਕਮਾਂਡਾਂ **ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ**, ਤੋਂ, ਦੋਵੇਂ ਟਰਮੀਨਲਾਂ ਵਿੱਚ ਕੋਰਸ ਵਾਤਾਵਰਣ ਵਰਤ ਕੇ ਚਲਾਓ।

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

ਤੁਸੀਂ ਕੋਡਿੰਗ ਸਹਾਇਕ ਦਾ ਜਵਾਬ A2A ਪ੍ਰੋਟੋਕੋਲ ਰਾਹੀਂ ਆਉਂਦਾ ਵੇਖੋਗੇ। ਪ੍ਰਕਾਸ਼ਿਤ ਏਜੰਟ ਕਾਰਡ ਦੇਖਣ ਲਈ ਬ੍ਰਾਊਜ਼ਰ ਵਿੱਚ ਖੋਲ੍ਹੋ
`http://localhost:9000/.well-known/agent-card.json` .
ਜੇ ਪੋਰਟ 9000 ਵਿਅਸਤ ਹੈ, ਤਾਂ ਦੋਵੇਂ `A2A_PORT` ਅਤੇ `A2A_SERVER_URL` ਨੂੰ `.env`ਵਿੱਚ ਬਦਲੋ। `A2A_HOST`
ਨੂੰ ਲੂਪਬੈਕ 'ਤੇ ਹੀ ਰੱਖੋ: ਡੈਮੋ ਵਿੱਚ **ਕੋਈ ਪ੍ਰਮਾਣਿਕਤਾ ਨਹੀਂ**. ਸਰਵਰ ਰੋਕਣ ਲਈ Ctrl+C ਦਬਾਓ।

**Azure ਤੋਂ ਬਿਨਾਂ:** ਚਲਾਓ `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
ਟੈਸਟ ਉਪਲਬਧ ਲੂਪਬੈਕ ਪੋਰਟ 'ਤੇ ਸਰਵਰ ਚਲਾਉਂਦਾ ਹੈ, ਏਜੰਟ ਕਾਰਡ ਲੱਭਦਾ ਹੈ ਅਤੇ ਇੱਕ ਅਸਲ
JSON-RPC ਬੇਨਤੀ ਭੇਜਦਾ ਹੈ `A2AAgent`. ਮਾਡਲ-ਅਧਾਰਿਤ ਏਜੰਟ ਦੀ ਥਾਂ ਇੱਕ ਨਿਰਧਾਰਤ ਨਤੀਜਾ ਦੇਣ ਵਾਲਾ ਏਜੰਟ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ।

---

## 5. ਐਂਟਰਪ੍ਰਾਈਜ਼ ਸੰਬੰਧੀ ਵਿਚਾਰ

ਏਜੰਟਾਂ ਨੂੰ ਨੈੱਟਵਰਕ ਵਾਲੀਆਂ ਸੇਵਾਵਾਂ ਵਿੱਚ ਬਦਲਣ ਨਾਲ ਕਿਸੇ ਵੀ ਵੰਡੇ ਹੋਏ ਸਿਸਟਮ ਵਾਲੀਆਂ ਹੀ ਚਿੰਤਾਵਾਂ ਪੈਦਾ ਹੁੰਦੀਆਂ ਹਨ —
ਨਾਲ ਹੀ AI-ਵਿਸ਼ੇਸ਼ ਕੁਝ ਹੋਰ ਚਿੰਤਾਵਾਂ ਵੀ:

- **ਪਛਾਣ ਅਤੇ ਪ੍ਰਮਾਣਿਕਤਾ.** ਏਜੰਟ ਕਾਰਡ ਦੇ `security_schemes` ਅਤੇ `security_requirements`
  **ਪ੍ਰਮਾਣਿਕਤਾ ਦਾ ਵਰਣਨ ਕਰਦੇ ਹਨ**, ਪਰ ਇਸ ਨੂੰ ਲਾਗੂ ਨਹੀਂ ਕਰਦੇ। ਡਿਪਲੌਇ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਪ੍ਰਮਾਣਿਕਤਾ ਲਾਗੂ ਕਰੋ ਅਤੇ
  ਹਰੇਕ ਕਾਲਰ ਦੇ ਟਾਸਕ ਅਤੇ ਸੰਦਰਭ ID ਲਈ ਅਧਿਕਾਰ ਦਿਓ। ਕਲਾਇੰਟ ਪ੍ਰਮਾਣ ਪੱਤਰ ਇਸ ਨਾਲ ਜੋੜ ਸਕਦੇ ਹਨ
  `auth_interceptor`; ਨੈੱਟਵਰਕ ਵਾਲੇ ਪੀਅਰਾਂ ਲਈ HTTPS ਅਤੇ ਭਰੋਸੇਯੋਗ ਏਜੰਟ URL ਵਰਤੋ।
- **ਗਵਰਨੈਂਸ.** A2A ਨੂੰ ਇਸ ਨਾਲ ਜੋੜੋ [ਪਾਠ 6 ਦੇ Toolbox](../lesson-6-toolbox/README.md): ਰਿਮੋਟ
  ਏਜੰਟ ਨੂੰ ਇੱਕ **A2A ਟੂਲ** ਵਜੋਂ ਨਿਯੰਤਰਿਤ ਟੂਲਬਾਕਸ ਵਿੱਚ ਪ੍ਰਕਾਸ਼ਿਤ ਕੀਤਾ ਜਾ ਸਕਦਾ ਹੈ, ਤਾਂ ਜੋ RBAC, ਪ੍ਰਮਾਣ ਪੱਤਰ ਜੋੜਨਾ
  ਅਤੇ ਸੁਰੱਖਿਆ ਨੀਤੀਆਂ ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਲਾਗੂ ਹੋਣ।
- **ਨਿਰੀਖਣਯੋਗਤਾ.** ਹੁਣ ਬੇਨਤੀ ਪ੍ਰਕਿਰਿਆਵਾਂ ਦੀਆਂ ਹੱਦਾਂ ਪਾਰ ਕਰਦੀ ਹੈ, ਇਸ ਲਈ ਕਾਲ ਦੌਰਾਨ ਟ੍ਰੇਸਿੰਗ ਅੱਗੇ ਭੇਜੋ।
  ਚਾਲੂ ਕਰੋ [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) ਨੂੰ **ਦੋਵਾਂ** ਵਿੱਚ
  ਆਰਕੇਸਟ੍ਰੇਟਰ ਅਤੇ ਹਰੇਕ ਰਿਮੋਟ ਏਜੰਟ 'ਤੇ, ਤਾਂ ਜੋ ਤੁਹਾਨੂੰ ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਇੱਕੋ ਟ੍ਰੇਸ ਮਿਲੇ।
- **ਵਰਜਨਿੰਗ.** ਏਜੰਟ ਕਾਰਡ ਵਿੱਚ ਇੱਕ `version`ਹੁੰਦਾ ਹੈ। ਇਸ ਨੂੰ API ਵਾਂਗ ਸਮਝੋ: ਵਾਧੂ ਤਬਦੀਲੀਆਂ ਸੁਰੱਖਿਅਤ ਹਨ;
  ਹੁਨਰ ਦੇ ਇਕਰਾਰਨਾਮੇ ਨੂੰ ਤੋੜਨ ਵਾਲੀ ਤਬਦੀਲੀ ਲਈ ਨਵਾਂ ਵਰਜਨ ਅਤੇ ਵਰਤੋਂਕਾਰਾਂ ਲਈ ਮਾਈਗ੍ਰੇਸ਼ਨ ਦੀ ਮਿਆਦ ਲੋੜੀਂਦੀ ਹੈ।
- **ਭਰੋਸੇਯੋਗਤਾ.** ਰਿਮੋਟ ਏਜੰਟ ਸੁਤੰਤਰ ਤੌਰ 'ਤੇ ਫੇਲ੍ਹ ਹੋ ਸਕਦੇ ਹਨ। ਸਮਾਂ-ਸੀਮਾਵਾਂ ਸੈੱਟ ਕਰੋ (`A2AAgent(timeout=...)`) ਅਤੇ
  ਅੰਸ਼ਕ ਅਸਫਲਤਾ ਨੂੰ ਸੰਭਾਲੋ। `InMemoryTaskStore` ਮੁੜ-ਚਾਲੂ ਹੋਣ 'ਤੇ ਟਾਸਕ ਗੁਆ ਦਿੰਦਾ ਹੈ; ਉਤਪਾਦਨ ਰਿਪਲਿਕਾਵਾਂ ਲਈ ਲੋੜ ਹੈ
  ਮਾਲਕੀ ਜਾਂਚਾਂ ਵਾਲਾ ਸਾਂਝਾ, ਟਿਕਾਊ ਸਟੋਰ।
- **ਲਾਗਤ.** ਰਿਮੋਟ ਏਜੰਟ ਜ਼ੀਰੋ, ਇੱਕ ਜਾਂ ਕਈ ਮਾਡਲ ਕਾਲਾਂ ਕਰ ਸਕਦਾ ਹੈ। ਕਈ ਥਾਵਾਂ 'ਤੇ ਇੱਕੋ ਵਾਰ ਭੇਜਣ ਨਾਲ ਟੋਕਨ
  ਖਰਚ ਕਈ ਗੁਣਾ ਹੋ ਸਕਦਾ ਹੈ; ਕਈ ਏਜੰਟਾਂ ਨੂੰ ਪ੍ਰਸਾਰਿਤ ਕਰਨ ਦੀ ਬਜਾਏ **ਇੱਕ** ਢੁਕਵੇਂ ਏਜੰਟ ਵੱਲ ਰੂਟ ਕਰਨਾ ਬਿਹਤਰ ਹੈ।

ਜੇ ਕਿਸੇ ਏਜੰਟ ਨੂੰ ਤੁਰੰਤ ਕਿਸੇ ਪੀਅਰ ਨੂੰ ਕਾਲ ਕਰਨ ਦੀ ਬਜਾਏ ਬਾਅਦ ਵਿੱਚ ਸਮਾਂ-ਸੂਚੀ ਜਾਂ ਘਟਨਾ ਅਨੁਸਾਰ ਚਲਾਉਣਾ ਹੋਵੇ, ਤਾਂ ਵੇਖੋ
[ਪਾਠ 10: ਰੂਟੀਨ](../lesson-10-routines/README.md) (ਪ੍ਰੀਵਿਊ).

---

## ਅਭਿਆਸ

1. **ਦੂਜੀ ਸੇਵਾ ਜੋੜੋ.** ਕਾਪੀ ਕਰੋ `a2a_server.py` ਨੂੰ, ਤਾਂ ਜੋ **employee-search** ਏਜੰਟ ਨੂੰ ਇਸ ਪੋਰਟ 'ਤੇ
   9001 ਨਾਲ ਅਤੇ ਇਸ ਦੇ ਆਪਣੇ ਏਜੰਟ ਕਾਰਡ ਤੇ ਹੁਨਰਾਂ ਸਮੇਤ ਉਪਲਬਧ ਕਰਵਾਇਆ ਜਾ ਸਕੇ। ਦੋਵੇਂ ਚਲਾਓ ਅਤੇ ਕਲਾਇੰਟ ਤੋਂ ਦੋਵਾਂ ਨੂੰ ਕਾਲ ਕਰਵਾਓ।
2. **ਰਿਮੋਟ ਪੀਅਰਾਂ ਦਾ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ ਕਰੋ.** ਇੱਕ ਛੋਟਾ `HandoffBuilder` (ਜਾਂ ਸਧਾਰਨ ਰਾਊਟਰ) ਬਣਾਓ, ਜਿਸ ਦੇ ਭਾਗੀਦਾਰ
   ਦੋ `A2AAgent`s ਹੋਣ ਜੋ ਤੁਹਾਡੀਆਂ ਦੋਵੇਂ ਸੇਵਾਵਾਂ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਦੇ ਹੋਣ। ਸਵਾਲ ਨੂੰ ਸਹੀ ਏਜੰਟ ਵੱਲ ਰੂਟ ਕਰੋ।
3. **ਇਸ ਨੂੰ ਸੁਰੱਖਿਅਤ ਕਰੋ.** ਇੱਕ `auth_interceptor` ਕਲਾਇੰਟ ਵਿੱਚ ਜੋੜੋ ਅਤੇ ਸਰਵਰ 'ਤੇ ਬੇਅਰਰ ਟੋਕਨ ਲਾਜ਼ਮੀ ਕਰੋ।
   ਜੇ ਟੋਕਨ ਨਾ ਹੋਵੇ ਤਾਂ ਕੀ ਟੁੱਟਦਾ ਹੈ? ਉਤਪਾਦਨ ਵਿੱਚ ਤੁਸੀਂ ਟੋਕਨ ਕਿੱਥੇ ਸਟੋਰ ਕਰੋਗੇ?
4. **ਹਵਾਲਗੀ ਬਨਾਮ A2A.** ਦੋ ਛੋਟੇ ਪੈਰੇ ਲਿਖੋ: ਤੁਸੀਂ ਪਾਠ 2 ਦੀ ਪ੍ਰਕਿਰਿਆ-ਅੰਦਰਲੀ
   ਹਵਾਲਗੀ ਕਦੋਂ ਰੱਖੋਗੇ, ਅਤੇ A2A ਦੀ ਵਾਧੂ ਜਟਿਲਤਾ ਕਦੋਂ ਜਾਇਜ਼ ਹੈ? ਹਰ ਇੱਕ ਦੀ ਠੋਸ ਉਦਾਹਰਨ ਦਿਓ।

---

## ਸਰੋਤ

- [A2A ਏਜੰਟਾਂ ਨੂੰ ਖੁਦ ਹੋਸਟ ਕਰੋ — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [ਵਰਕਫ਼ਲੋ ਸਮਰੱਥਾਵਾਂ ਅਤੇ ਬਹੁ-ਏਜੰਟ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A ਪ੍ਰੋਟੋਕੋਲ ਵਿਸ਼ੇਸ਼ਤਾ](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service ਤੋਂ A2A ਐਂਡਪੌਇੰਟ ਨਾਲ ਜੁੜੋ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service ਦੀ ਜਾਣ-ਪਛਾਣ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ ਪ੍ਰੌੰਪਟ ਏਜੰਟ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ਪ੍ਰੌੰਪਟ ਏਜੰਟਾਂ ਨਾਲ Microsoft Copilot ਹਾਰਨੈੱਸ ਵਰਤੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ਹਾਰਨੈੱਸ ਦਾ ਐਲਾਨ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਦੀ ਲਚਕਤਾ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot ਹਾਰਨੈੱਸ ਨਾਲ ਚੱਲਣ ਵਾਲੇ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ਨਾਲ Microsoft Agent Framework ਦਾ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework ਨਾਲ ਰਿਮੋਟ A2A ਏਜੰਟਾਂ ਨਾਲ ਜੁੜੋ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**ਪਿਛਲਾ:** [ਪਾਠ 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->