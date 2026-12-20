# ਪਾਠ 7: ਬਹੁ-ਏਜੰਟ ਸੰਚਾਲਨ ਅਤੇ ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)

ਵੱਲੋਂ [ਪਾਠ 6](../lesson-6-toolbox/README.md) ਤੁਸੀਂ ਨਿਯੰਤਰਿਤ ਟੂਲ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਬਣਾ ਸਕਦੇ ਹੋ।
ਪਰ ਅਸਲ ਸਿਸਟਮਾਂ ਵਿੱਚ ਆਮ ਤੌਰ 'ਤੇ **ਇੱਕ** ਏਜੰਟ ਨਹੀਂ ਹੁੰਦਾ। ਜਿਵੇਂ-ਜਿਵੇਂ ਤੁਸੀਂ ਵੱਡੇ ਪੱਧਰ 'ਤੇ ਜਾਂਦੇ ਹੋ, ਤੁਸੀਂ **ਕਈ** ਏਜੰਟਾਂ ਨੂੰ ਜੋੜਦੇ ਹੋ — ਕੁਝ ਤੁਹਾਡੇ
ਆਪਣੇ ਹੁੰਦੇ ਹਨ, ਕੁਝ ਹੋਰ ਟੀਮਾਂ ਦੇ, ਅਤੇ ਕੁਝ ਪੂਰੀ ਤਰ੍ਹਾਂ ਹੋਰ ਸੰਸਥਾਵਾਂ ਵਿੱਚ ਚੱਲ ਰਹੇ ਹੁੰਦੇ ਹਨ। ਇਹ ਪਾਠ ਇਸ ਬਾਰੇ ਹੈ ਕਿ
ਏਜੰਟ ਕਿਵੇਂ ਕੰਮ ਕਰਦੇ ਹਨ **ਇਕੱਠੇ**.

ਤੁਸੀਂ ਬਹੁ-ਏਜੰਟ ਡਿਜ਼ਾਇਨ ਦਾ ਇੱਕ ਰੂਪ ਪਹਿਲਾਂ ਹੀ
[ਪਾਠ 2 ਦੇ `agent-orchestration.py`](../lesson-2-agent-development/README.md)ਵਿੱਚ ਦੇਖਿਆ ਹੈ: **ਹਵਾਲੇ-ਸੌਂਪਣ**
ਪੈਟਰਨ, ਜਿਸ ਵਿੱਚ ਇੱਕ ਟ੍ਰਾਇਏਜ ਏਜੰਟ ਮਾਹਿਰਾਂ ਕੋਲ ਭੇਜਦਾ ਹੈ **ਇੱਕੋ ਪ੍ਰਕਿਰਿਆ ਦੇ ਅੰਦਰ**. ਇਹ ਪਾਠ ਤੁਹਾਨੂੰ
ਇੱਕ ਪੱਧਰ ਉੱਪਰ — **ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)**, ਉਸ ਖੁੱਲ੍ਹੇ ਪ੍ਰੋਟੋਕੋਲ ਤੱਕ ਲੈ ਜਾਂਦਾ ਹੈ ਜਿਸ ਰਾਹੀਂ ਏਜੰਟ ਸੁਤੰਤਰ
**ਨੈੱਟਵਰਕ ਵਾਲੀਆਂ ਸੇਵਾਵਾਂ** ਵਜੋਂ ਚੱਲਦੇ ਹਨ ਅਤੇ ਪ੍ਰਕਿਰਿਆਵਾਂ, ਟੀਮਾਂ ਅਤੇ ਸੰਸਥਾਵਾਂ ਦੀਆਂ ਹੱਦਾਂ ਪਾਰ ਕਰਕੇ ਇੱਕ-ਦੂਜੇ ਨੂੰ ਕਾਲ ਕਰਦੇ ਹਨ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਇਨ੍ਹਾਂ ਵਿਚਲਾ ਫ਼ਰਕ ਸਮਝਾਓ: **ਪ੍ਰਕਿਰਿਆ-ਅੰਦਰੂਨੀ ਸੰਚਾਲਨ** (ਹਵਾਲੇ-ਸੌਂਪਣ/ਵਰਕਫ਼ਲੋ) ਅਤੇ
  **ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)** ਸੰਚਾਰ, ਅਤੇ ਢੁੱਕਵਾਂ ਵਿਕਲਪ ਚੁਣੋ।
- A2A ਦੇ ਮੁੱਖ ਹਿੱਸਿਆਂ ਦਾ ਵਰਣਨ ਕਰੋ: **ਏਜੰਟ ਕਾਰਡ**, **ਹੁਨਰ**, **ਕਾਰਜ**, ਅਤੇ **ਖੋਜ**.
- **ਉਪਲਬਧ ਕਰਵਾਓ** Microsoft Agent Framework ਏਜੰਟ ਨੂੰ A2A ਸੇਵਾ ਵਜੋਂ `A2AExecutor`.
- **ਵਰਤੋ** ਨੈੱਟਵਰਕ ਵਾਲੇ ਸਮਕੱਛ ਵਜੋਂ ਕਿਸੇ ਰਿਮੋਟ ਏਜੰਟ ਨੂੰ `A2AAgent`.
- A2A ਉੱਤੇ ਐਂਟਰਪ੍ਰਾਈਜ਼ ਦੀਆਂ ਲੋੜਾਂ ਲਾਗੂ ਕਰੋ: **ਸੁਰੱਖਿਆ, ਪਛਾਣ, ਸ਼ਾਸਨ, ਨਿਰੀਖਣਯੋਗਤਾ ਅਤੇ ਲਾਗਤ**.

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. ਪੂਰਾ ਕੀਤਾ ਹੋਵੇ [ਪਾਠ 2](../lesson-2-agent-development/README.md) (ਏਜੰਟ ਵਿਕਾਸ ਅਤੇ ਸੰਚਾਲਨ).
2. ਲਈ **ਸਰਵਰ**, ਇੱਕ **Microsoft Foundry** ਪ੍ਰੋਜੈਕਟ, ਜਿਸ ਵਿੱਚ `gpt-5-codex` ਡਿਪਲੌਇਮੈਂਟ ਹੋਵੇ, ਅਤੇ
   **Azure CLI** ਨਾਲ ਪ੍ਰਮਾਣਿਤ ਕੀਤਾ ਹੋਵੇ `az login`. ਸਥਾਨਕ ਕਲਾਇੰਟ ਨੂੰ Azure ਪ੍ਰਮਾਣ-ਪੱਤਰਾਂ ਦੀ ਲੋੜ ਨਹੀਂ।
3. **Python 3.12+** ਵਿੱਚ ਕੋਰਸ ਦੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਸਥਾਪਤ ਹੋਣ (`python -m pip install -r requirements.txt`
   ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਮੁੱਖ ਫੋਲਡਰ ਤੋਂ). `agent-framework-a2a` **ਅਡੈਪਟਰ** ਪ੍ਰੀ-ਰਿਲੀਜ਼ ਹੈ; ਨਮੂਨੇ ਵਿੱਚ
   1.x A2A Python SDK ਦੇ ਇਸ `http-server` ਐਕਸਟਰਾ ਅਤੇ HTTP ਸਰਵ ਕਰਨ ਲਈ Uvicorn ਦੀ ਵਰਤੋਂ ਹੁੰਦੀ ਹੈ।
4. ਸੈੱਟ ਕਰੋ `FOUNDRY_PROJECT_ENDPOINT` ਮੁੱਖ ਫੋਲਡਰ ਵਿੱਚ `.env`. ਜੇ ਤੁਹਾਡੇ ਕੋਡਿੰਗ ਡਿਪਲੌਇਮੈਂਟ ਦਾ ਕਸਟਮ
   ਨਾਮ ਹੈ, ਤਾਂ ਇਸਨੂੰ `FOUNDRY_CODING_MODEL` ਉਸ ਨਾਮ 'ਤੇ ਸੈੱਟ ਕਰੋ; ਮੂਲ ਨਾਮ `gpt-5-codex`.

---

## 1. ਏਜੰਟ ਇਕੱਠੇ ਕੰਮ ਕਰਨ ਦੇ ਦੋ ਤਰੀਕੇ

ਕੋਈ ਇੱਕੋ "ਬਹੁ-ਏਜੰਟ" ਪੈਟਰਨ ਨਹੀਂ ਹੁੰਦਾ। ਆਪਣੇ **ਦਾਇਰੇ**:

| ਪੈਟਰਨ | ਏਜੰਟ ਕਿੱਥੇ ਚੱਲਦੇ ਹਨ | ਉਹ ਕਿਵੇਂ ਜੁੜਦੇ ਹਨ | ਵਰਤੋਂ ਜਦੋਂ |
|---------|------------------|------------------|----------|
| **ਹਵਾਲਾ-ਸੌਂਪਣ / ਵਰਕਫ਼ਲੋ** (ਪਾਠ 2) | ਇੱਕ ਪ੍ਰਕਿਰਿਆ, ਇੱਕ ਕੋਡਬੇਸ | ਮੈਮੋਰੀ ਵਿੱਚ ਗ੍ਰਾਫ (`HandoffBuilder`, `WorkflowBuilder`) | ਸਾਰੇ ਏਜੰਟ ਤੁਹਾਡੇ ਮਾਲਕਾਨੇ ਹੇਠ ਹਨ ਅਤੇ ਤੁਸੀਂ ਉਨ੍ਹਾਂ ਨੂੰ ਇਕੱਠੇ ਡਿਪਲੌਇ ਕਰਦੇ ਹੋ। |
| **ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ (A2A)** (ਇਹ ਪਾਠ) | ਵੱਖਰੀਆਂ ਸੇਵਾਵਾਂ, ਵੱਖਰੇ ਜੀਵਨ-ਚੱਕਰ | ਖੁੱਲ੍ਹਾ **A2A ਪ੍ਰੋਟੋਕੋਲ** HTTP ਰਾਹੀਂ, ਖੋਜੇ ਜਾਂਦੇ ਹਨ **ਏਜੰਟ ਕਾਰਡਾਂ** | ਏਜੰਟ ਵੱਖ-ਵੱਖ ਟੀਮਾਂ ਦੇ ਮਾਲਕਾਨੇ ਹੇਠ ਹੁੰਦੇ ਹਨ/ਸੰਸਥਾਵਾਂ, ਸੁਤੰਤਰ ਤੌਰ 'ਤੇ ਵਧਦੇ ਹਨ, ਜਾਂ ਵੱਖਰੇ ਫ੍ਰੇਮਵਰਕਾਂ ਵਿੱਚ ਲਿਖੇ ਹੁੰਦੇ ਹਨ। |

ਹਵਾਲਾ-ਸੌਂਪਣ ਦਾ ਸਬੰਧ ਹੈ **ਐਪਲੀਕੇਸ਼ਨ ਦੇ ਅੰਦਰ ਰੂਟਿੰਗ ਨਾਲ**. A2A ਦਾ ਸਬੰਧ ਹੈ **ਏਜੰਟਾਂ ਨੂੰ
ਸੁਤੰਤਰ ਸੇਵਾਵਾਂ** ਵਜੋਂ ਜੋੜਨ ਨਾਲ — ਇਹ ਏਜੰਟਾਂ ਲਈ ਫੰਕਸ਼ਨ ਕਾਲਾਂ ਤੋਂ ਮਾਈਕ੍ਰੋਸੇਵਾਵਾਂ ਵੱਲ ਜਾਣ ਦੇ ਬਰਾਬਰ ਹੈ।

ਇੱਥੇ ਤੁਸੀਂ ਜੋ ਕਸਟਮ ਬਹੁ-ਏਜੰਟ ਸੰਚਾਲਨ ਅਤੇ ਨੈੱਟਵਰਕ ਵਾਲੇ A2A ਸਮਕੱਛ ਬਣਾਉਂਦੇ ਹੋ, ਉਹ Foundry ਵਿੱਚ
**ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ** ਰਸਤੇ ਵਿੱਚ ਆਉਂਦੇ ਹਨ; Microsoft 365 Copilot ਦੇ **ਕਸਟਮ ਇੰਜਣ ਏਜੰਟ** ਵੀ ਸਮਰਥਨ ਕਰਦੇ ਹਨ
ਏਜੰਟ-ਤੋਂ-ਏਜੰਟ ਵਰਤੋਂ ਮਾਮਲਿਆਂ ਦਾ।
Microsoft Copilot ਹਾਰਨੈੱਸ **(ਪ੍ਰੀਵਿਊ)** Foundry ਵਿੱਚ ਬਿਲਟ-ਇਨ ਸਬਏਜੰਟਾਂ ਨੂੰ ਕੰਮ ਸੌਂਪ ਸਕਦਾ ਹੈ, ਪਰ
ਇਹ ਸੁਤੰਤਰ ਤੌਰ 'ਤੇ ਡਿਪਲੌਇ ਕੀਤੇ, ਨੈੱਟਵਰਕ ਵਾਲੇ A2A ਸਮਕੱਛਾਂ ਵਰਗੀ ਹੱਦ ਨਹੀਂ ਹੈ।
Foundry ਦਾ [ਪ੍ਰਬੰਧਿਤ A2A ਟੂਲ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
ਰਿਮੋਟ ਏਜੰਟਾਂ ਨੂੰ **ਕਾਲ** ਕਰਨ ਦਾ ਇੱਕ ਵੱਖਰਾ ਤਰੀਕਾ ਹੈ: `a2a` ਪ੍ਰੋਟੋਕੋਲ 1.0 ਲਈ ਆਮ ਤੌਰ 'ਤੇ ਉਪਲਬਧ ਹੈ;
`a2a_preview` ਪ੍ਰੋਟੋਕੋਲ 0.3 ਲਈ ਹਾਲੇ ਪ੍ਰੀਵਿਊ ਹੈ। ਇੱਥੇ ਤੁਸੀਂ **ਸਰਵਰ ਅਤੇ ਕਲਾਇੰਟ ਖੁਦ ਚਲਾਉਂਦੇ ਹੋ**;
ਨਮੂਨੇ ਰਾਹੀਂ ਦੋਨਾਂ ਵਿੱਚੋਂ ਕੋਈ ਵੀ ਡਿਪਲੌਇ ਨਹੀਂ ਹੁੰਦਾ।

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

> **ਉਹ ਜੋੜਦੇ ਹਨ.** ਜੋ ਆਰਕੈਸਟ੍ਰੇਟਰ ਤੁਸੀਂ `HandoffBuilder` ਨਾਲ ਬਣਾਉਂਦੇ ਹੋ, ਉਸ ਵਿੱਚ **ਰਿਮੋਟ A2A ਏਜੰਟ**
> ਭਾਗੀਦਾਰ ਹੋ ਸਕਦੇ ਹਨ — ਪ੍ਰਕਿਰਿਆ-ਅੰਦਰੂਨੀ ਰੂਟਿੰਗ ਕਰਕੇ ਉਨ੍ਹਾਂ ਸੇਵਾਵਾਂ ਤੱਕ, ਜੋ ਕਿਤੇ ਵੀ ਚੱਲ ਸਕਦੀਆਂ ਹਨ।

---

## 2. A2A ਦੇ ਮੁੱਖ ਹਿੱਸੇ

A2A ਇੱਕ **ਖੁੱਲ੍ਹਾ ਪ੍ਰੋਟੋਕੋਲ** (ਹੈ, Microsoft-ਵਿਸ਼ੇਸ਼ ਨਹੀਂ), ਇਸ ਲਈ Microsoft
Agent Framework, LangGraph, ਕਸਟਮ ਕੋਡ ਜਾਂ ਕਿਸੇ ਹੋਰ ਕੰਪਨੀ ਦੇ ਸਟੈਕ ਵੱਲੋਂ A2A ਏਜੰਟ ਵਰਤਿਆ ਜਾ ਸਕਦਾ ਹੈ। ਚਾਰ ਧਾਰਨਾਵਾਂ ਮਹੱਤਵਪੂਰਨ ਹਨ:

- **ਏਜੰਟ ਕਾਰਡ** — ਇੱਕ ਛੋਟਾ JSON ਦਸਤਾਵੇਜ਼, ਜੋ ਇੱਥੇ ਪ੍ਰਕਾਸ਼ਿਤ ਹੁੰਦਾ ਹੈ
  `/.well-known/agent-card.json`, ਅਤੇ ਏਜੰਟ ਦਾ **ਨਾਮ, ਵਰਣਨ, URL, ਸੰਸਕਰਣ,
  ਹੁਨਰ ਅਤੇ ਸਮਰੱਥਾਵਾਂ ਦੱਸਦਾ ਹੈ**. ਇਸੇ ਤਰ੍ਹਾਂ ਕਲਾਇੰਟ **ਖੋਜਦਾ ਹੈ** ਕਿ ਰਿਮੋਟ ਏਜੰਟ ਕੀ ਕਰ ਸਕਦਾ ਹੈ।
- **ਹੁਨਰ** — ਏਜੰਟ ਵੱਲੋਂ ਕੀਤੇ ਜਾ ਸਕਣ ਵਾਲੇ ਘੋਸ਼ਿਤ ਕੰਮ (`id`, `name`, `description`, `tags`,
  `examples`). ਕਲਾਇੰਟ (ਅਤੇ ਮਾਡਲ) ਇਹ ਫ਼ੈਸਲਾ ਕਰਨ ਲਈ ਇਨ੍ਹਾਂ ਦੀ ਵਰਤੋਂ ਕਰਦੇ ਹਨ ਕਿ ਏਜੰਟ ਨੂੰ ਕਾਲ ਕਰਨਾ ਹੈ ਜਾਂ ਨਹੀਂ।
- **ਕਾਰਜ** — ਕੋਈ ਸੇਵਾ ਸੁਨੇਹਾ ਸਿੱਧਾ ਵਾਪਸ ਕਰ ਸਕਦੀ ਹੈ ਜਾਂ ਬੇਨਤੀ ਨੂੰ ਇੱਕ **ਕਾਰਜ** (ਜਮ੍ਹਾਂ ਕੀਤਾ →
  ਚੱਲ ਰਿਹਾ → ਪੂਰਾ ਹੋਇਆ/ਅਸਫਲ). ਇਹ ਸਰਵਰ ਕਾਰਜਾਂ ਨੂੰ ਮੈਮੋਰੀ ਵਿੱਚ ਰੱਖਦਾ ਹੈ ਅਤੇ ਏਜੰਟ ਦੇ
  ਸਟ੍ਰੀਮ ਕੀਤੇ ਟੈਕਸਟ ਨੂੰ **ਕਲਾਕ੍ਰਿਤੀ**: ਵਜੋਂ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਦਾ ਹੈ — ਇਹ ਉਹ ਆਉਟਪੁੱਟ ਹੈ ਜੋ ਕਲਾਇੰਟ ਪੂਰੇ ਹੋਏ ਕਾਰਜ ਵਿੱਚੋਂ ਪੜ੍ਹਦਾ ਹੈ।
- **ਖੋਜ** — ਸਿਰਫ਼ URL ਦਿੱਤੇ ਜਾਣ 'ਤੇ ਕਲਾਇੰਟ ਏਜੰਟ ਕਾਰਡ ਲਿਆਉਂਦਾ ਹੈ ਅਤੇ ਜਾਣ ਲੈਂਦਾ ਹੈ ਕਿ ਏਜੰਟ ਨੂੰ ਕਿਵੇਂ ਕਾਲ ਕਰਨਾ ਹੈ।

---

## 3. ਏਜੰਟ ਨੂੰ A2A ਸੇਵਾ ਵਜੋਂ ਉਪਲਬਧ ਕਰਵਾਓ — `a2a_server.py`

ਦਾ **ਬਣਾਓ/ਸਰਵ** ਪਾਸਾ ਕੋਡਿੰਗ ਸਹਾਇਕ ਨੂੰ `A2AExecutor`ਨਾਲ ਲਪੇਟਦਾ ਹੈ।
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` ਇਸ ਦਾ ਏਜੰਟ ਕਾਰਡ
ਘੋਸ਼ਿਤ ਕਰਦਾ ਹੈ `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: ਕਲਾਇੰਟ
ਇਹ ਦੋਵੇਂ ਗੱਲਾਂ ਜਾਣ ਲੈਂਦਾ ਹੈ ਕਿ ਸੁਨੇਹਾ ਕਿੱਥੇ ਭੇਜਣਾ ਹੈ ਅਤੇ ਉਸਨੂੰ ਕਿਵੇਂ ਐਨਕੋਡ ਕਰਨਾ ਹੈ। ਦੂਜਾ, ਸਰਵਰ ਦੋ ਰੂਟ ਜੋੜਦਾ ਹੈ:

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

ਧਿਆਨ ਦਿਓ ਕਿ ਏਜੰਟ ਦਾ ਕੋਡ **ਬਦਲਿਆ ਨਹੀਂ** — `A2AExecutor` ਤੁਹਾਡੇ ਮੌਜੂਦਾ ਏਜੰਟ ਨੂੰ ਪ੍ਰੋਟੋਕੋਲ ਅਨੁਸਾਰ ਢਾਲਦਾ ਹੈ।
ਨਮੂਨੇ ਦਾ `FoundryTextExecutor` Responses ਸਟ੍ਰੀਮ ਦੀ ਇੱਕ ਵਿਸ਼ੇਸ਼ਤਾ ਕਾਇਮ ਰੱਖਦਾ ਹੈ: ਆਖ਼ਰੀ
ਟੈਕਸਟ ਸਨੈਪਸ਼ਾਟ **ਦੀ ਥਾਂ ਲੈਂਦਾ ਹੈ** ਸਟ੍ਰੀਮ ਕੀਤੇ ਟੁਕੜਿਆਂ ਦੀ, ਤਾਂ ਜੋ ਜਵਾਬ ਦੂਜੀ ਵਾਰ ਜੋੜਿਆ ਨਾ ਜਾਵੇ।
ਏਜੰਟ ਕਾਰਡ ਇਸਨੂੰ **ਖੋਜਯੋਗ** ਬਣਾਉਂਦਾ ਹੈ, ਤਾਂ ਜੋ ਕੋਈ ਵੀ A2A ਕਲਾਇੰਟ ਇਸਨੂੰ ਲੱਭ ਸਕੇ।

---

## 4. ਰਿਮੋਟ ਏਜੰਟ ਦੀ ਵਰਤੋਂ ਕਰੋ — `a2a_client.py`

ਦਾ **ਵਰਤੋਂ** ਪਾਸਾ URL ਰਾਹੀਂ ਰਿਮੋਟ ਏਜੰਟ ਨਾਲ ਜੁੜਦਾ ਹੈ **ਦੁਆਰਾ**, ਇਸ ਦਾ ਏਜੰਟ ਕਾਰਡ ਲਿਆਉਂਦਾ ਹੈ ਅਤੇ ਇਸਨੂੰ ਕਾਲ ਕਰਦਾ ਹੈ
ਬਿਲਕੁਲ ਸਥਾਨਕ ਏਜੰਟ ਵਾਂਗ। ਵੇਖੋ [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

ਇੱਥੇ `url` ਭਰੋਸੇਯੋਗ ਸਰਵਰ ਦਾ ਬੇਸ URL ਹੈ। ਸਿਰਫ਼ `url` ਦੇਣ ਨਾਲ `A2AAgent` ਇੱਕ ਘੱਟੋ-ਘੱਟ ਕਾਰਡ ਬਣੇਗਾ
ਨਾ ਕਿ ਪ੍ਰਕਾਸ਼ਿਤ ਕਾਰਡ ਲਿਆਇਆ ਜਾਵੇਗਾ।

A2A ਦਾ ਮੁੱਖ ਮਕਸਦ ਇਹੀ ਹੈ: ਕਾਲ ਕਰਨ ਵਾਲੇ ਪਾਸੇ ਤੋਂ ਰਿਮੋਟ ਏਜੰਟ ਕਿਸੇ ਵੀ ਹੋਰ
`agent_framework` ਏਜੰਟ ਵਾਂਗ ਵਿਹਾਰ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਤੁਸੀਂ ਇਸਨੂੰ ਵਰਕਫ਼ਲੋ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰ ਸਕਦੇ ਹੋ ਜਾਂ ਇਸਨੂੰ ਕੰਮ ਸੌਂਪ ਸਕਦੇ ਹੋ — ਭਾਵੇਂ ਇਹ ਚੱਲਦਾ ਹੋਵੇ
ਕਿਸੇ ਹੋਰ ਪ੍ਰਕਿਰਿਆ ਵਿੱਚ, ਕਿਸੇ ਹੋਰ ਮਸ਼ੀਨ 'ਤੇ, ਕਿਸੇ ਹੋਰ ਟੀਮ ਦੇ ਮਾਲਕਾਨੇ ਹੇਠ।

### ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਚਲਾਓ

ਇਹ ਕਮਾਂਡਾਂ **ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਮੁੱਖ ਫੋਲਡਰ**, ਤੋਂ, ਦੋਵੇਂ ਟਰਮੀਨਲਾਂ ਵਿੱਚ ਕੋਰਸ ਵਾਤਾਵਰਣ ਵਰਤ ਕੇ ਚਲਾਓ।

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

ਤੁਸੀਂ ਕੋਡਿੰਗ ਸਹਾਇਕ ਦਾ ਜਵਾਬ A2A ਪ੍ਰੋਟੋਕੋਲ ਰਾਹੀਂ ਆਉਂਦਾ ਦੇਖੋਗੇ। ਪ੍ਰਕਾਸ਼ਿਤ ਏਜੰਟ ਕਾਰਡ ਦੇਖਣ ਲਈ ਬ੍ਰਾਊਜ਼ਰ ਵਿੱਚ ਖੋਲ੍ਹੋ
`http://localhost:9000/.well-known/agent-card.json` .
ਜੇ ਪੋਰਟ 9000 ਵਿਅਸਤ ਹੈ, ਤਾਂ ਦੋਵੇਂ `A2A_PORT` ਅਤੇ `A2A_SERVER_URL` ਨੂੰ `.env`ਵਿੱਚ ਬਦਲੋ। `A2A_HOST`
ਨੂੰ ਲੂਪਬੈਕ 'ਤੇ ਹੀ ਰੱਖੋ: ਡੈਮੋ ਵਿੱਚ **ਕੋਈ ਪ੍ਰਮਾਣੀਕਰਨ ਨਹੀਂ**. ਸਰਵਰ ਰੋਕਣ ਲਈ Ctrl+C ਦਬਾਓ।

**Azure ਤੋਂ ਬਿਨਾਂ:** ਚਲਾਓ `python -m unittest discover -s tests -p test_toolbox_a2a.py`. A2A
ਟੈਸਟ ਉਪਲਬਧ ਲੂਪਬੈਕ ਪੋਰਟ 'ਤੇ ਸਰਵਰ ਚਾਲੂ ਕਰਦਾ ਹੈ, ਏਜੰਟ ਕਾਰਡ ਲੱਭਦਾ ਹੈ ਅਤੇ ਇੱਕ ਅਸਲੀ
JSON-RPC ਬੇਨਤੀ ਭੇਜਦਾ ਹੈ `A2AAgent`. ਸਿਰਫ਼ ਮਾਡਲ-ਅਧਾਰਿਤ ਏਜੰਟ ਦੀ ਥਾਂ ਇੱਕ ਨਿਰਧਾਰਤ ਵਿਹਾਰ ਵਾਲਾ ਏਜੰਟ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ।

---

## 5. ਐਂਟਰਪ੍ਰਾਈਜ਼ ਸੰਬੰਧੀ ਵਿਚਾਰ

ਏਜੰਟਾਂ ਨੂੰ ਨੈੱਟਵਰਕ ਵਾਲੀਆਂ ਸੇਵਾਵਾਂ ਬਣਾਉਣ ਨਾਲ ਕਿਸੇ ਵੀ ਵੰਡੇ ਹੋਏ ਸਿਸਟਮ ਵਰਗੀਆਂ ਚਿੰਤਾਵਾਂ ਆਉਂਦੀਆਂ ਹਨ —
ਨਾਲ ਹੀ AI ਨਾਲ ਜੁੜੀਆਂ ਕੁਝ ਖ਼ਾਸ ਚਿੰਤਾਵਾਂ ਵੀ:

- **ਪਛਾਣ ਅਤੇ ਪ੍ਰਮਾਣੀਕਰਨ.** ਏਜੰਟ ਕਾਰਡ ਦੇ `security_schemes` ਅਤੇ `security_requirements`
  **ਦਾ ਵਰਣਨ ਕਰਦੇ ਹਨ**, ਪਰ ਪ੍ਰਮਾਣੀਕਰਨ ਲਾਗੂ ਨਹੀਂ ਕਰਦੇ। ਡਿਪਲੌਇ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਪ੍ਰਮਾਣੀਕਰਨ ਲਾਗੂ ਕਰੋ ਅਤੇ
  ਹਰੇਕ ਕਾਲ ਕਰਨ ਵਾਲੇ ਦੇ ਕਾਰਜ ਅਤੇ ਸੰਦਰਭ ID ਦੀ ਅਧਿਕਾਰਤਾ ਜਾਂਚੋ। ਕਲਾਇੰਟ ਪ੍ਰਮਾਣ-ਪੱਤਰ ਇਸ ਨਾਲ ਜੋੜ ਸਕਦੇ ਹਨ
  `auth_interceptor`; ਨੈੱਟਵਰਕ ਵਾਲੇ ਸਮਕੱਛਾਂ ਲਈ HTTPS ਅਤੇ ਭਰੋਸੇਯੋਗ ਏਜੰਟ URL ਵਰਤੋ।
- **ਸ਼ਾਸਨ.** A2A ਨੂੰ ਇਸ ਨਾਲ ਜੋੜੋ [ਪਾਠ 6 ਦੇ Toolbox](../lesson-6-toolbox/README.md): ਰਿਮੋਟ
  ਏਜੰਟ ਨੂੰ **A2A ਟੂਲ** ਵਜੋਂ ਨਿਯੰਤਰਿਤ ਟੂਲਬਾਕਸ ਵਿੱਚ ਪ੍ਰਕਾਸ਼ਿਤ ਕੀਤਾ ਜਾ ਸਕਦਾ ਹੈ, ਤਾਂ ਜੋ RBAC, ਪ੍ਰਮਾਣ-ਪੱਤਰਾਂ ਦੀ ਇੰਜੈਕਸ਼ਨ,
  ਅਤੇ ਸੁਰੱਖਿਆ-ਨੀਤੀ ਕੇਂਦਰੀ ਤੌਰ 'ਤੇ ਲਾਗੂ ਹੋਵੇ।
- **ਨਿਰੀਖਣਯੋਗਤਾ.** ਬੇਨਤੀ ਹੁਣ ਪ੍ਰਕਿਰਿਆ ਦੀਆਂ ਹੱਦਾਂ ਪਾਰ ਕਰਦੀ ਹੈ, ਇਸ ਲਈ ਕਾਲ ਦੌਰਾਨ ਟ੍ਰੇਸਿੰਗ ਅੱਗੇ ਭੇਜੋ।
  ਚਾਲੂ ਕਰੋ [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) 'ਤੇ **ਦੋਵਾਂ** —
  ਆਰਕੈਸਟ੍ਰੇਟਰ ਅਤੇ ਹਰੇਕ ਰਿਮੋਟ ਏਜੰਟ — ਤਾਂ ਜੋ ਤੁਹਾਨੂੰ ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਇੱਕ ਟ੍ਰੇਸ ਮਿਲੇ।
- **ਸੰਸਕਰਣ ਨਿਯੰਤਰਣ.** ਏਜੰਟ ਕਾਰਡ ਵਿੱਚ `version`ਹੁੰਦਾ ਹੈ। ਇਸਨੂੰ API ਵਾਂਗ ਲਓ: ਜੋੜਾਤਮਕ ਤਬਦੀਲੀਆਂ ਸੁਰੱਖਿਅਤ ਹਨ;
  ਕਿਸੇ ਹੁਨਰ ਦੇ ਇਕਰਾਰਨਾਮੇ ਨੂੰ ਤੋੜਨ ਵਾਲੀ ਤਬਦੀਲੀ ਲਈ ਨਵਾਂ ਸੰਸਕਰਣ ਅਤੇ ਵਰਤੋਂਕਾਰਾਂ ਲਈ ਮਾਈਗ੍ਰੇਸ਼ਨ ਦੀ ਮਿਆਦ ਚਾਹੀਦੀ ਹੈ।
- **ਭਰੋਸੇਯੋਗਤਾ.** ਰਿਮੋਟ ਏਜੰਟ ਸੁਤੰਤਰ ਤੌਰ 'ਤੇ ਫੇਲ੍ਹ ਹੋ ਸਕਦੇ ਹਨ। ਸਮਾਂ-ਸੀਮਾਵਾਂ ਸੈੱਟ ਕਰੋ (`A2AAgent(timeout=...)`) ਅਤੇ
  ਅਧੂਰੀ ਨਾਕਾਮੀ ਨੂੰ ਸੰਭਾਲੋ। `InMemoryTaskStore` ਰੀਸਟਾਰਟ ਹੋਣ 'ਤੇ ਕਾਰਜ ਗੁਆ ਦਿੰਦਾ ਹੈ; ਉਤਪਾਦਨ ਰੈਪਲਿਕਾਵਾਂ ਲਈ ਲੋੜੀਂਦਾ ਹੈ
  ਮਾਲਕੀ ਦੀਆਂ ਜਾਂਚਾਂ ਵਾਲਾ ਸਾਂਝਾ, ਟਿਕਾਊ ਸਟੋਰ।
- **ਲਾਗਤ.** ਰਿਮੋਟ ਏਜੰਟ ਜ਼ੀਰੋ, ਇੱਕ ਜਾਂ ਕਈ ਮਾਡਲ ਕਾਲਾਂ ਕਰ ਸਕਦਾ ਹੈ। ਕਈ ਏਜੰਟਾਂ ਵੱਲ ਫੈਲਾਉਣ ਨਾਲ ਟੋਕਨ ਖ਼ਰਚ
  ਵੱਧ ਸਕਦਾ ਹੈ; ਕਈਆਂ ਨੂੰ ਪ੍ਰਸਾਰਿਤ ਕਰਨ ਦੀ ਬਜਾਏ **ਇੱਕ** ਢੁੱਕਵੇਂ ਏਜੰਟ ਵੱਲ ਰੂਟ ਕਰਨਾ ਬਿਹਤਰ ਹੈ।

ਜੇ ਕੋਈ ਏਜੰਟ ਤੁਰੰਤ ਕਿਸੇ ਸਮਕੱਛ ਨੂੰ ਕਾਲ ਕਰਨ ਦੀ ਬਜਾਏ ਬਾਅਦ ਵਿੱਚ ਤਹਿ-ਸਮੇਂ ਜਾਂ ਘਟਨਾ 'ਤੇ ਚਲਣਾ ਚਾਹੀਦਾ ਹੈ, ਤਾਂ ਵੇਖੋ
[ਪਾਠ 10: ਰੂਟੀਨ](../lesson-10-routines/README.md) (ਪ੍ਰੀਵਿਊ).

---

## ਅਭਿਆਸ

1. **ਦੂਜੀ ਸੇਵਾ ਜੋੜੋ.** ਨਕਲ ਕਰੋ `a2a_server.py` ਤਾਂ ਜੋ **employee-search** ਏਜੰਟ ਨੂੰ ਪੋਰਟ
   9001 'ਤੇ, ਆਪਣੇ ਏਜੰਟ ਕਾਰਡ ਅਤੇ ਹੁਨਰਾਂ ਸਮੇਤ ਉਪਲਬਧ ਕਰਵਾਇਆ ਜਾ ਸਕੇ। ਦੋਵੇਂ ਚਲਾਓ ਅਤੇ ਕਲਾਇੰਟ ਰਾਹੀਂ ਦੋਵਾਂ ਨੂੰ ਕਾਲ ਕਰੋ।
2. **ਰਿਮੋਟ ਸਮਕੱਛਾਂ ਦਾ ਸੰਚਾਲਨ ਕਰੋ.** ਇੱਕ ਛੋਟਾ `HandoffBuilder` (ਜਾਂ ਸਧਾਰਨ ਰਾਊਟਰ) ਬਣਾਓ, ਜਿਸ ਦੇ ਭਾਗੀਦਾਰਾਂ ਵਿੱਚ
   ਦੋ `A2AAgent`ਤੁਹਾਡੀਆਂ ਦੋ ਸੇਵਾਵਾਂ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਨ ਵਾਲੇ s ਸ਼ਾਮਲ ਹੋਣ। ਸਵਾਲ ਨੂੰ ਢੁੱਕਵੀਂ ਸੇਵਾ ਵੱਲ ਭੇਜੋ।
3. **ਇਸਨੂੰ ਸੁਰੱਖਿਅਤ ਕਰੋ.** ਇੱਕ `auth_interceptor` ਕਲਾਇੰਟ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰੋ ਅਤੇ ਸਰਵਰ 'ਤੇ ਬੇਅਰਰ ਟੋਕਨ ਲਾਜ਼ਮੀ ਕਰੋ।
   ਜੇ ਟੋਕਨ ਮੌਜੂਦ ਨਾ ਹੋਵੇ ਤਾਂ ਕੀ ਖ਼ਰਾਬ ਹੁੰਦਾ ਹੈ? ਉਤਪਾਦਨ ਵਿੱਚ ਤੁਸੀਂ ਟੋਕਨ ਕਿੱਥੇ ਸੰਭਾਲੋਗੇ?
4. **ਹਵਾਲਾ-ਸੌਂਪਣ ਬਨਾਮ A2A.** ਦੋ ਛੋਟੇ ਪੈਰੇ ਲਿਖੋ: ਤੁਸੀਂ ਪਾਠ 2 ਵਾਲਾ ਪ੍ਰਕਿਰਿਆ-ਅੰਦਰੂਨੀ
   ਹਵਾਲਾ-ਸੌਂਪਣ ਕਦੋਂ ਰੱਖੋਗੇ, ਅਤੇ A2A ਦੀ ਵਾਧੂ ਜਟਿਲਤਾ ਕਦੋਂ ਜਾਇਜ਼ ਹੈ? ਹਰ ਇੱਕ ਦੀ ਠੋਸ ਮਿਸਾਲ ਦਿਓ।

---

## ਸਰੋਤ

- [A2A ਏਜੰਟਾਂ ਨੂੰ ਸਵੈ-ਹੋਸਟ ਕਰੋ — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [ਵਰਕਫ਼ਲੋ ਸਮਰੱਥਾਵਾਂ ਅਤੇ ਬਹੁ-ਏਜੰਟ ਸੰਚਾਲਨ — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A ਪ੍ਰੋਟੋਕੋਲ ਵਿਸ਼ੇਸ਼ਤਾ](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service ਤੋਂ A2A ਐਂਡਪੌਇੰਟ ਨਾਲ ਜੁੜੋ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service ਬਾਰੇ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ ਪ੍ਰੌਂਪਟ ਏਜੰਟ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ਪ੍ਰੌਂਪਟ ਏਜੰਟਾਂ ਨਾਲ Microsoft Copilot ਹਾਰਨੈੱਸ ਵਰਤੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot ਹਾਰਨੈੱਸ ਦੀ ਘੋਸ਼ਣਾ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦੀ ਲਚਕ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot ਹਾਰਨੈੱਸ ਰਾਹੀਂ ਚੱਲਣ ਵਾਲੇ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework ਦਾ Foundry Agent Service ਨਾਲ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework ਨਾਲ ਰਿਮੋਟ A2A ਏਜੰਟਾਂ ਨਾਲ ਜੁੜੋ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**ਪਿਛਲਾ:** [ਪਾਠ 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->