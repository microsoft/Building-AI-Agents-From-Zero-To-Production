# ਪਾਠ 9: Agent Optimizer ਨਾਲ ਆਪਣੇ ਏਜੰਟ ਨੂੰ ਬਿਹਤਰ ਬਣਾਓ (ਪੂਰਵਦਰਸ਼ਨ)

ਵਿੱਚ [ਪਾਠ 3](../lesson-3-agent-evals/README.md) ਤੁਸੀਂ ਇੱਕ ਏਜੰਟ ਨੂੰ ਮਾਪਿਆ ਸੀ। ਹੁਣ ਤੁਸੀਂ Microsoft ਨੂੰ ਇਹ ਕਰਨ ਦਿੰਦੇ ਹੋ ਕਿ ਉਹ
Foundry **ਇਸਨੂੰ ਤੁਹਾਡੇ ਲਈ ਬਿਹਤਰ ਬਣਾਏ**. ਇਹ **ਏਜੰਟ ਓਪਟੀਮਾਈਜ਼ਰ** ਤੁਹਾਡੇ ਏਜੰਟ ਨੂੰ ਇੱਕ ਛੋਟੇ ਟੈਸਟ ਸੈੱਟ ਉੱਤੇ ਚਲਾਉਂਦਾ ਹੈ,
ਜਵਾਬਾਂ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ, ਬਿਹਤਰ ਸੰਰਚਨਾਵਾਂ ਸੁਝਾਉਂਦਾ ਹੈ, ਉਹਨਾਂ ਨੂੰ ਵੀ ਸਕੋਰ ਕਰਦਾ ਹੈ, ਅਤੇ ਦੱਸਦਾ ਹੈ ਕਿ ਕਿਹੜੀ ਸੰਰਚਨਾ ਜਿੱਤੀ।
ਤੁਸੀਂ ਜੇਤੂ ਦੀ ਸਮੀਖਿਆ ਕਰਦੇ ਹੋ, ਇਸਨੂੰ ਲਾਗੂ ਕਰਦੇ ਹੋ ਅਤੇ ਮੁੜ ਡਿਪਲੌਇ ਕਰਦੇ ਹੋ।

> **ਪੂਰਵਦਰਸ਼ਨ.** ਏਜੰਟ ਓਪਟੀਮਾਈਜ਼ਰ ਅਤੇ `azd ai agent optimize` ਕਮਾਂਡ **ਪੂਰਵਦਰਸ਼ਨ ਵਿੱਚ ਹਨ**
> (Microsoft Learn ਨੇ 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚ ਕੀਤੀ). ਤੁਹਾਡੇ ਲਈ ਇਸਦਾ ਮਤਲਬ ਹੈ: ਕਮਾਂਡਾਂ, ਫਲੈਗ ਅਤੇ ਆਉਟਪੁੱਟ
> ਰੀਲੀਜ਼ਾਂ ਦੇ ਵਿਚਕਾਰ ਬਦਲ ਸਕਦੇ ਹਨ,
> [Microsoft Azure ਪੂਰਵਦਰਸ਼ਨਾਂ ਲਈ ਪੂਰਕ ਵਰਤੋਂ ਦੀਆਂ ਸ਼ਰਤਾਂ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ਲਾਗੂ ਹੁੰਦੀਆਂ ਹਨ, ਅਤੇ ਤੁਹਾਡੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਨੂੰ ਇਸਦੀ ਇਜਾਜ਼ਤ ਦੇਣੀ ਪੈ ਸਕਦੀ ਹੈ (Learn ਵਿੱਚ HTTP 400 ਦਰਸਾਇਆ ਗਿਆ ਹੈ, ਜਦੋਂ
> `optimize` ਨੂੰ “ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਇਜਾਜ਼ਤ-ਸੂਚੀ ਵਿੱਚ ਨਹੀਂ” ਵਜੋਂ ਦਿਖਾਇਆ ਜਾਂਦਾ ਹੈ). ਆਪਣੇ ਟੂਲ ਵਰਜਨ ਪਿੰਨ ਕਰੋ ਅਤੇ ਕਿਸੇ ਫਲੈਗ ਉੱਤੇ ਭਰੋਸਾ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ
> `azd ai agent optimize --help` ਦੁਬਾਰਾ ਪੜ੍ਹੋ। ਹਰ ਰਨ **ਤੁਹਾਡੇ ਮਾਡਲਾਂ ਅਤੇ ਤੁਹਾਡੇ
> ਏਜੰਟ**, ਨੂੰ ਕਾਲ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਖਰਚਾ ਲੱਗਦਾ ਹੈ।

> **ਇਸ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕੀ ਤਸਦੀਕ ਕੀਤਾ ਗਿਆ ਹੈ.** 10 ਦਸੰਬਰ 2026 ਨੂੰ ਲਾਈਵ ਚਲਾਇਆ ਗਿਆ `azd` 1.40.2 ਅਤੇ
> `azure.ai.agents` 1.3.1 ਨਾਲ: init, deploy, invoke, `optimize` (ਸਿੱਧੇ ਫਲੈਗ, `gpt-5.1` ਦੋਵਾਂ
> ਮਾਡਲਾਂ ਲਈ, 2 ਉਮੀਦਵਾਰ), `status`, `status --candidate`, `list`, `download`, `apply`,
> ਜੇਤੂ ਨੂੰ ਮੁੜ ਡਿਪਲੌਇ ਕਰਨ ਅਤੇ invoke ਕਰਨ ਦੇ ਨਾਲ-ਨਾਲ ਸਾਫ਼-ਸਫ਼ਾਈ ਵਾਲੀਆਂ ਕਮਾਂਡਾਂ (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **ਲਾਈਵ ਤਸਦੀਕ ਨਹੀਂ ਕੀਤੇ ਗਏ:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ਅਤੇ `cancel` ਚੱਲ ਰਹੀ ਜੌਬ ਉੱਤੇ
> (ਮੁਕੰਮਲ ਹੋਈ ਜੌਬ ਉੱਤੇ cancel ਕਰਨ ਨਾਲ ਗਲਤੀ ਆਉਂਦੀ ਹੈ). ਆਫ਼ਲਾਈਨ ਟੈਸਟ ਕਮਾਂਡਾਂ, ਫਲੈਗਾਂ ਅਤੇ ਨਮੂਨਾ ਫ਼ਾਈਲਾਂ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਸਮਝਾਉਣਾ ਕਿ ਏਜੰਟ ਓਪਟੀਮਾਈਜ਼ਰ ਕੀ ਬਦਲਦਾ ਹੈ (ਹਦਾਇਤਾਂ, ਟੂਲ ਵਰਣਨ, ਮਾਡਲ) ਅਤੇ ਇਹ ਕੀ
  ਕਦੇ ਨਹੀਂ ਬਦਲਦਾ (ਤੁਹਾਡਾ ਕੋਡ, ਟੂਲ ਲੌਜਿਕ, ਪੈਰਾਮੀਟਰ ਕਿਸਮਾਂ).
- ਇੱਕ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਨੂੰ **ਓਪਟੀਮਾਈਜ਼ਰ ਲਈ ਤਿਆਰ** ਬਣਾਉਣਾ `load_config()` ਨਾਲ `.agent_configs/baseline/` ਫੋਲਡਰ।
- ਟਾਸਕ-ਪੱਧਰੀ ਮਾਪਦੰਡਾਂ ਵਾਲਾ ਇੱਕ ਛੋਟਾ ਮੁਲਾਂਕਣ ਡੇਟਾਸੈੱਟ ਲਿਖਣਾ ਅਤੇ ਲੂਪ ਚਲਾਉਣਾ: ਬੇਸਲਾਈਨ, ਡੇਟਾਸੈੱਟ,
  ਮੁਲਾਂਕਣਕਰਤਾ, ਟੀਚਾ, ਉਮੀਦਵਾਰ, ਸਥਿਤੀ, ਲਾਗੂ ਕਰਨਾ ਜਾਂ ਡਿਪਲੌਇ ਕਰਨਾ, ਡਾਊਨਲੋਡ, ਰੱਦ ਕਰਨਾ ਅਤੇ ਸੂਚੀਬੱਧ ਕਰਨਾ।
- ਨਤੀਜਿਆਂ ਦੀ ਸਾਰਣੀ ਪੜ੍ਹਨਾ ਅਤੇ ਫ਼ੈਸਲਾ ਕਰਨਾ ਕਿ ਸਕੋਰ ਵਿੱਚ ਵਾਧਾ ਅਸਲ ਹੈ ਜਾਂ ਨਹੀਂ।
- ਚੋਣ ਕਰਨਾ **ਓਪਟੀਮਾਈਜ਼ ਕਰਨ,**, **ਖੁਦ ਹਦਾਇਤਾਂ ਸੰਪਾਦਿਤ ਕਰਨ** ਅਤੇ **ਪਾਠ 3 ਦਾ ਮੁਲਾਂਕਣ ਚਲਾਉਣ ਵਿਚਕਾਰ**.

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. [ਪਾਠ 3](../lesson-3-agent-evals/README.md) (ਦੇ ਮੁਲਾਂਕਣ) ਅਤੇ
   [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) (ਵਿੱਚ ਤੁਸੀਂ ਸਰੋਤ ਕੋਡ ਤੋਂ ਇੱਕ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਡਿਪਲੌਇ ਕੀਤਾ ਸੀ).
2. ਇੱਕ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ, ਉਸ ਖੇਤਰ ਵਿੱਚ ਜਿੱਥੇ
   [ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਉਪਲਬਧ ਹਨ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦਾ ਓਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਹਰ ਉਸ ਥਾਂ ਉਪਲਬਧ ਹੈ ਜਿੱਥੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਉਪਲਬਧ ਹਨ, ਸਿਵਾਏ Norway East ਦੇ।
3. ਭੂਮਿਕਾਵਾਂ: **Foundry User** ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ (ਡਿਪਲੌਇ ਕਰਨ, invoke ਕਰਨ ਅਤੇ ਓਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਚਲਾਉਣ ਲਈ)ਪ੍ਰੋਜੈਕਟ
   ਬਣਾਉਣ ਜਾਂ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ ਲਈ ਹੋਰ ਵੱਧ (Owner, ਜਾਂ ਭੂਮਿਕਾ-ਨਿਰਧਾਰਨ ਵਾਲੀ ਭੂਮਿਕਾ ਸਮੇਤ Contributor).
4. ਇੱਕ **`gpt-5.1` ਡਿਪਲੌਇਮੈਂਟ** ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ। ਇਹ ਪਾਠ ਇਸਨੂੰ ਏਜੰਟ ਲਈ ਵਰਤਦਾ ਹੈ, *ਮੁਲਾਂਕਣ ਮਾਡਲ*
   (ਜਵਾਬਾਂ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ) ਅਤੇ *ਓਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਮਾਡਲ* (ਉਮੀਦਵਾਰ ਤਿਆਰ ਕਰਦਾ ਹੈ). ਤਿੰਨਾਂ ਲਈ `gpt-5.1` ਵਰਤੋ।
   ਮਾਡਲ ਦੀ [ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   ਜਾਂਚੋ, ਇਸ ਤੋਂ ਪਹਿਲਾਂ ਕਿ ਤੁਸੀਂ ਕਿਸੇ ਮਾਡਲ ਦੇ ਆਧਾਰ ਉੱਤੇ ਯੋਜਨਾ ਬਣਾਓ।
5. ਟੂਲ: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ਅਤੇ
   **`azure.ai.agents` 1.3.1** ਐਕਸਟੈਂਸ਼ਨ (`azd extension install azure.ai.agents`), Python 3.12+।
6. **ਲਾਗਤ.** 8 ਟਾਸਕਾਂ, 1 ਮੁਲਾਂਕਣਕਰਤਾ ਅਤੇ 2 ਉਮੀਦਵਾਰਾਂ ਵਾਲਾ ਇੱਕ ਰਨ ਏਜੰਟ ਦਾ ਮੁਲਾਂਕਣ
   (1 ਬੇਸਲਾਈਨ + 2 ਉਮੀਦਵਾਰ) x 8 ਕਤਾਰਾਂ ਉੱਤੇ ਕਰਦਾ ਹੈ, ਅਤੇ ਜੱਜ ਹਰ ਜਵਾਬ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ। Learn ਦਾ ਅੰਦਾਜ਼ਾ ਲਗਾਉਣ ਵਾਲਾ ਫ਼ਾਰਮੂਲਾ
   ਇੱਥੇ ਹੈ [ਏਜੰਟ ਓਪਟੀਮਾਈਜ਼ਰ ਦੀ ਲਾਗਤ ਅਤੇ ਟੋਕਨ ਵਰਤੋਂ](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   ਅੰਦਾਜ਼ਾ ਜਾਂ ਪੋਰਟਲ ਵਿੱਚ ਦਿਖਾਈ ਰਕਮ, ਦੋਵਾਂ ਵਿੱਚੋਂ ਕੋਈ ਵੀ ਖਰਚ ਦੀ ਹੱਦ ਨਹੀਂ ਹੈ। ਜੋ ਕੁਝ ਤੁਸੀਂ ਬਣਾਉਂਦੇ ਹੋ, ਉਸਨੂੰ ਮਿਟਾਓ (ਵੇਖੋ
   [ਸਾਫ਼-ਸਫ਼ਾਈ](#clean-up)).

> **ਪਹਿਲਾਂ ਸੁਰੱਖਿਆ.** ਰਨ ਦੌਰਾਨ ਓਪਟੀਮਾਈਜ਼ਰ **ਤੁਹਾਡੇ ਏਜੰਟ ਦੇ ਟੂਲ ਅਸਲ ਵਿੱਚ ਕਾਲ ਕਰਦਾ ਹੈ**, ਅਤੇ ਇਸ ਕੋਲ
> ਏਜੰਟ ਦੀਆਂ ਇਜਾਜ਼ਤਾਂ ਹੁੰਦੀਆਂ ਹਨ। ਅਜਿਹੇ ਏਜੰਟ ਨੂੰ ਕਦੇ ਵੀ ਓਪਟੀਮਾਈਜ਼ ਨਾ ਕਰੋ ਜਿਸਦੇ ਟੂਲ ਕਿਸੇ
> ਅਸਲ ਸਿਸਟਮ ਵਿੱਚ ਕੁਝ ਲਿਖਦੇ, ਭੇਜਦੇ ਜਾਂ ਮਿਟਾਉਂਦੇ ਹੋਣ। ਇਸ ਪਾਠ ਦੇ ਟੂਲ ਸਿਰਫ਼ ਕਾਲਪਨਿਕ, ਮੈਮੋਰੀ ਵਿੱਚ ਰੱਖੇ ਡੇਟਾ ਨੂੰ ਪੜ੍ਹਦੇ ਹਨ।

---

## 1. ਓਪਟੀਮਾਈਜ਼ਰ ਕੀ ਕਰਦਾ ਹੈ (ਅਤੇ ਕੀ ਨਹੀਂ ਕਰਦਾ)

ਤੁਸੀਂ ਓਪਟੀਮਾਈਜ਼ਰ ਨੂੰ ਦਿੰਦੇ ਹੋ ਇੱਕ **ਬੇਸਲਾਈਨ** (ਉਹ ਸੰਰਚਨਾ ਜੋ ਤੁਹਾਡਾ ਏਜੰਟ ਅੱਜ ਲੋਡ ਕਰਦਾ ਹੈ), ਇੱਕ **ਡੇਟਾਸੈੱਟ**
(ਜਾਂਚਾਂ ਵਾਲੇ ਟਾਸਕ), **ਮੁਲਾਂਕਣਕਰਤਾ** (ਸਕੋਰ ਕਰਨ ਦਾ ਤਰੀਕਾ) ਅਤੇ ਇੱਕ **ਟੀਚਾ**. ਫਿਰ ਇਹ ਲੂਪ ਚਲਾਉਂਦਾ ਹੈ:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| ਇਹ ਬਦਲਦਾ ਹੈ | ਇਹ ਨਹੀਂ ਬਦਲਦਾ |
| --- | --- |
| **ਹਦਾਇਤਾਂ** (`instructions.md`) | ਤੁਹਾਡਾ Python ਕੋਡ, ਫਰੇਮਵਰਕ ਜਾਂ ਹੋਸਟਿੰਗ ਅਡੈਪਟਰ |
| **ਟੂਲ ਵਰਣਨ** ਅਤੇ ਪੈਰਾਮੀਟਰ ਵਰਣਨ (`tools.json`) | ਟੂਲ ਲੌਜਿਕ, ਪੈਰਾਮੀਟਰ ਕਿਸਮਾਂ, ਡਿਫ਼ਾਲਟ ਅਤੇ ਲੋੜੀਂਦੇ ਖੇਤਰ |
| **ਸਕਿੱਲਾਂ** (ਇੱਕ `skills/` ਫੋਲਡਰ, ਸਿਰਫ਼ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ; ਇਸ ਪਾਠ ਵਿੱਚ ਵਰਤਿਆ ਨਹੀਂ ਜਾਂਦਾ) | ਤੁਹਾਡਾ ਡੇਟਾ, ਗਿਆਨ ਸਰੋਤ ਜਾਂ ਬੁਨਿਆਦੀ ਢਾਂਚਾ |
| **ਮਾਡਲ** (ਸਿਰਫ਼ ਤਾਂ, ਜੇ ਤੁਸੀਂ ਇਸਨੂੰ ਖੋਜ ਕਰਨ ਲਈ ਹੋਰ ਡਿਪਲੌਇਮੈਂਟ ਦਿੰਦੇ ਹੋ `--target-model`) | ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕਰਤਾ |

ਤੁਹਾਡਾ ਏਜੰਟ ਕਾਲ ਕਰਦਾ ਹੈ `load_config()` ਸ਼ੁਰੂ ਵੇਲੇ। ਜਦੋਂ ਕੋਈ ਰਨ ਸਰਗਰਮ ਨਾ ਹੋਵੇ, ਇਹ ਬੇਸਲਾਈਨ ਵਾਪਸ ਕਰਦਾ ਹੈ;
ਰਨ ਦੌਰਾਨ ਸੇਵਾ *ਉਸੇ ਕੋਡ* ਨੂੰ ਇੱਕ ਉਮੀਦਵਾਰ ਵੱਲ ਭੇਜਦੀ ਹੈ, ਇਸ ਲਈ ਤੁਹਾਨੂੰ ਕਿਸੇ ਉਮੀਦਵਾਰ ਨੂੰ ਅਜ਼ਮਾਉਣ ਲਈ ਕੋਡ ਕਦੇ ਸੰਪਾਦਿਤ ਨਹੀਂ ਕਰਨਾ ਪੈਂਦਾ।

### ਕਿਸ ਕਿਸਮ ਦਾ ਏਜੰਟ?

Learn ਦੀ ਸੰਖੇਪ ਜਾਣਕਾਰੀ ਕਹਿੰਦੀ ਹੈ ਕਿ **ਪ੍ਰੌਂਪਟ ਏਜੰਟ** Foundry ਪੋਰਟਲ ਤੋਂ ਓਪਟੀਮਾਈਜ਼ ਕੀਤੇ ਜਾਂਦੇ ਹਨ (ਦੇ **Optimize**
ਟੈਬ ਰਾਹੀਂ) ਅਤੇ **ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ** Azure Developer CLI ਤੋਂ। ਇਹ ਪਾਠ CLI ਵਰਤਦਾ ਹੈ, ਇਸ ਲਈ ਨਿਸ਼ਾਨਾ ਹੈ
ਇੱਕ ਛੋਟਾ **ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ**. ਪ੍ਰੌਂਪਟ ਏਜੰਟਾਂ ਲਈ ਕੋਡ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ ਹੁੰਦੀ ਅਤੇ ਸਬਮਿਟ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਪੋਰਟਲ ਲਾਗਤ ਦਾ ਅੰਦਾਜ਼ਾ ਦਿਖਾਉਂਦਾ ਹੈ
ਸੋ ਬਾਅਦ ਵਿੱਚ ਪ੍ਰੌਂਪਟ ਏਜੰਟ ਲਈ ਪੋਰਟਲ ਅਜ਼ਮਾਉਣਾ ਇੱਕ ਚੰਗਾ ਵਿਚਾਰ ਹੈ
([ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ: ਪ੍ਰੌਂਪਟ ਏਜੰਟ ਨੂੰ ਓਪਟੀਮਾਈਜ਼ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### ਓਪਟੀਮਾਈਜ਼ ਕਰਨਾ, ਹੱਥੋਂ ਸੰਪਾਦਿਤ ਕਰਨਾ ਜਾਂ ਮੁਲਾਂਕਣ ਕਰਨਾ?

| ਸਥਿਤੀ | ਵਰਤੋ |
| --- | --- |
| ਤੁਹਾਨੂੰ ਅਜੇ ਪਤਾ ਨਹੀਂ ਕਿ ਏਜੰਟ ਚੰਗਾ ਹੈ ਜਾਂ ਨਹੀਂ | ਪਹਿਲਾਂ ਇੱਕ [ਪਾਠ 3](../lesson-3-agent-evals/README.md) ਦਾ ਮੁਲਾਂਕਣ ਕਰੋ। ਭਰੋਸੇਯੋਗ ਬੇਸਲਾਈਨ ਤੋਂ ਬਿਨਾਂ ਓਪਟੀਮਾਈਜ਼ ਕਰਨ ਨਾਲ ਪੈਸਾ ਵਿਅਰਥ ਜਾਂਦਾ ਹੈ। |
| ਇੱਕ ਸਪਸ਼ਟ ਬੱਗ (ਗਲਤ ਲਹਿਜ਼ਾ, ਗੁੰਮ ਨਿਯਮ) | ਹਦਾਇਤਾਂ ਖੁਦ ਸੰਪਾਦਿਤ ਕਰੋ। ਇਹ ਤੇਜ਼ ਅਤੇ ਮੁਫ਼ਤ ਹੈ। |
| ਕਈ ਟਾਸਕਾਂ ਵਿੱਚ ਬਹੁਤ ਸਾਰੀਆਂ ਛੋਟੀਆਂ ਕਮਜ਼ੋਰੀਆਂ, ਜਾਂ ਤੁਸੀਂ ਕਈ ਮੁੜ-ਲਿਖਤਾਂ ਅਤੇ ਮਾਡਲਾਂ ਨੂੰ ਨਿਰਪੱਖ ਢੰਗ ਨਾਲ ਅਜ਼ਮਾਉਣਾ ਚਾਹੁੰਦੇ ਹੋ | ਓਪਟੀਮਾਈਜ਼ਰ: ਇਹ ਹਰ ਉਮੀਦਵਾਰ ਨੂੰ ਉਸੇ ਡੇਟਾਸੈੱਟ ਉੱਤੇ ਪਰਖਦਾ ਹੈ। |
| ਕਮਜ਼ੋਰੀ ਟੂਲ ਕੋਡ, ਡੇਟਾ ਜਾਂ ਰੀਟਰੀਵਲ ਵਿੱਚ ਹੈ | ਕੋਡ ਜਾਂ ਡੇਟਾ ਠੀਕ ਕਰੋ। ਓਪਟੀਮਾਈਜ਼ਰ ਸਿਰਫ਼ ਉਹੀ ਬਦਲਦਾ ਹੈ ਜੋ ਮਾਡਲ ਪੜ੍ਹਦਾ ਹੈ। |
| ਏਜੰਟ ਪਹਿਲਾਂ ਹੀ ਸਿਖਰ ਦੇ ਨੇੜੇ ਸਕੋਰ ਕਰਦਾ ਹੈ | ਕੁਝ ਹਾਸਲ ਨਹੀਂ ਹੋਣਾ: Learn 0.03 ਤੋਂ ਘੱਟ ਵਾਧੇ ਨੂੰ “ਸ਼ੋਰ” ਕਹਿੰਦਾ ਹੈ। |

---

## 2. ਨਮੂਨਾ: ਜਾਣ-ਬੁੱਝ ਕੇ ਕਮਜ਼ੋਰ ਬਣਾਇਆ ਗਿਆ ਆਨਬੋਰਡਿੰਗ ਏਜੰਟ

`onboarding-agent/` ਇੱਕ ਕਾਲਪਨਿਕ ਕੰਪਨੀ ਲਈ ਛੋਟਾ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਹੈ (Contoso). ਇਸਦੇ ਤਿੰਨ
ਸਿਰਫ਼-ਪੜ੍ਹਨ ਵਾਲੇ ਟੂਲ ਹਨ (ਸਹਿਕਰਮੀਆਂ ਨੂੰ ਲੱਭਣਾ, ਸਿੱਖਣ ਦਾ ਰਾਹ ਲੱਭਣਾ, ਜਾਂਚ-ਸੂਚੀ ਪ੍ਰਾਪਤ ਕਰਨਾ). ਇਸਦੀ ਬੇਸਲਾਈਨ ਕਮਜ਼ੋਰ ਹੈ
ਤਾਂ ਜੋ ਓਪਟੀਮਾਈਜ਼ਰ ਕੋਲ ਠੀਕ ਕਰਨ ਲਈ ਕੁਝ ਹੋਵੇ:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` ਪੂਰਾ ਇੰਟੀਗ੍ਰੇਸ਼ਨ ਇਹ ਹੈ:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

ਕਿਉਂਕਿ ਬੇਸਲਾਈਨ ਹਦਾਇਤਾਂ ਕਹਿੰਦੀਆਂ ਹਨ “ਦਸ ਸ਼ਬਦ ਜਾਂ ਇਸ ਤੋਂ ਘੱਟ”, ਏਜੰਟ ਜਾਂਚ-ਸੂਚੀ ਦੀ ਸੂਚੀ ਨਹੀਂ ਦੇ ਸਕਦਾ ਜਾਂ
ਚੱਲਣਯੋਗ ਕੋਡ ਵਾਪਸ ਨਹੀਂ ਕਰ ਸਕਦਾ, ਇਸ ਲਈ ਹਰੇਕ ਟਾਸਕ ਦੇ `ground_truth` ਮਾਪਦੰਡਾਂ ਦੇ ਮੁਕਾਬਲੇ ਪੂਰਨਤਾ ਘੱਟ ਹੈ। ਇਹੀ ਘਾਟ ਓਪਟੀਮਾਈਜ਼ਰ ਪੂਰੀ ਕਰਦਾ ਹੈ।

### ਡੇਟਾਸੈੱਟ

ਇੱਕ ਡੇਟਾਸੈੱਟ ਹੁੰਦਾ ਹੈ **JSONL**: ਜਿਸ ਵਿੱਚ ਹਰ ਲਾਈਨ ਉੱਤੇ ਇੱਕ ਟਾਸਕ ਅਤੇ ਇੱਕ ਵਿਲੱਖਣ `name`, ਇੱਕ `query`, ਅਤੇ ਵਿਕਲਪਿਕ ਟਾਸਕ-ਪੱਧਰੀ
`criteria` (ਹਰ ਇੱਕ ਇੱਕ `name` ਅਤੇ ਇੱਕ ਖ਼ਾਸ, ਪਰਖਣਯੋਗ `instruction`)ਹੁੰਦਾ ਹੈ। ਤੁਹਾਡੇ ਚੁਣੇ ਮੁਲਾਂਕਣਕਰਤਾ ਹਰ
ਟਾਸਕ ਉੱਤੇ ਚੱਲਦੇ ਹਨ; ਮਾਪਦੰਡ ਹਰ ਟਾਸਕ ਲਈ ਜਾਂਚਾਂ ਜੋੜਦੇ ਹਨ।

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

ਸਿੱਖਦੇ ਸਮੇਂ ਇਸਨੂੰ 3 ਤੋਂ 10 ਟਾਸਕਾਂ ਤੱਕ ਰੱਖੋ। ਕਿਨਾਰੇ ਵਾਲੇ ਮਾਮਲੇ ਸ਼ਾਮਲ ਕਰੋ (ਕੋਈ ਅਣਜਾਣ ਵਿਸ਼ਾ, ਦਾਇਰੇ ਤੋਂ ਬਾਹਰ ਦੀ
ਬੇਨਤੀ), ਕਿਉਂਕਿ ਕਮਜ਼ੋਰ ਹਦਾਇਤਾਂ ਇੱਥੇ ਨਾਕਾਮ ਹੁੰਦੀਆਂ ਹਨ।

---

## 3. ਅਮਲੀ ਅਭਿਆਸ

ਸਭ ਕੁਝ ਇੱਥੋਂ ਚਲਾਓ `lesson-9-agent-optimizer`. ਇੱਕ **ਨਵਾਂ, ਵਿਲੱਖਣ ਏਜੰਟ ਨਾਮ**. Foundry ਏਜੰਟ
ਪ੍ਰੋਜੈਕਟ ਦੇ ਅੰਦਰ ਨਾਮ ਦੇ ਆਧਾਰ ਉੱਤੇ ਵਿਲੱਖਣ ਹੁੰਦੇ ਹਨ, ਇਸ ਲਈ ਨਾਮ ਮੁੜ ਵਰਤਣ ਨਾਲ ਉਸ ਏਜੰਟ ਦਾ ਨਵਾਂ ਵਰਜਨ ਬਣਦਾ ਹੈ।

### ਕਦਮ 1. azd ਪ੍ਰੋਜੈਕਟ ਬਣਾਓ ਅਤੇ ਬੇਸਲਾਈਨ ਡਿਪਲੌਇ ਕਰੋ

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*ਦੇਖਿਆ ਗਿਆ: ਬੇਸਲਾਈਨ ਸੰਖੇਪ ਜਵਾਬ ਦਿੰਦੀ ਹੈ, ਦਸ ਜਾਂ ਇਸ ਤੋਂ ਘੱਟ ਸ਼ਬਦਾਂ ਵਿੱਚ.*

> ਜੇ `init` ਕਹਿੰਦਾ ਹੈ ਕਿ ਤੁਸੀਂ ਲੌਗਇਨ ਨਹੀਂ ਹੋ, ਜਾਂ GitHub ਤੋਂ ਟੈਂਪਲੇਟ ਕਲੋਨ ਕਰਨ ਦੀ ਕੋਸ਼ਿਸ਼ ਕਰਦਾ ਹੈ, ਤਾਂ ਇਸਨੂੰ
> ਇੱਕ git ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਅੰਦਰ (ਇਸ ਕੋਰਸ ਦੇ ਤੁਹਾਡੇ ਕਲੋਨ ਵਿੱਚ) ਚਲਾਓ ਅਤੇ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ; `--debug` ਨਾਲ ਇਹ ਸਾਡੇ ਲਈ ਸਫ਼ਲ ਹੋਇਆ ਜਦੋਂ
> ਸਧਾਰਨ ਕਾਲ ਸਫ਼ਲ ਨਹੀਂ ਹੋਈ। ਸਾਡੇ ਵਾਤਾਵਰਣ ਵਿੱਚ ਇਹ ਅਸਥਿਰ ਸਾਈਨ-ਇਨ ਸੀ, ਨਾ ਕਿ ਦਸਤਾਵੇਜ਼ੀ ਵਰਤਾਅ।

### ਕਦਮ 2. ਓਪਟੀਮਾਈਜ਼ਰ ਚਲਾਓ

ਸਭ ਤੋਂ ਸਧਾਰਨ ਤਰੀਕੇ ਵਿੱਚ ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕਰਤਾ ਸਿੱਧੇ ਦਿੱਤੇ ਜਾਂਦੇ ਹਨ। `builtin.task_adherence` ਇਹ ਫ਼ੈਸਲਾ ਕਰਦਾ ਹੈ
ਕਿ ਏਜੰਟ ਨੇ ਮੰਗਿਆ ਗਿਆ ਕੰਮ ਕੀਤਾ ਜਾਂ ਨਹੀਂ; `builtin.response_completeness` ਹਰੇਕ ਜਵਾਬ ਦੀ ਤੁਲਨਾ
ਕਤਾਰ ਦੇ `ground_truth`ਨਾਲ ਕਰਦਾ ਹੈ, ਜਿਸ ਨਾਲ ਬਹੁਤ ਸੰਖੇਪ ਬੇਸਲਾਈਨ ਦੀ ਕਮਜ਼ੋਰੀ ਸਾਹਮਣੇ ਆਉਂਦੀ ਹੈ।

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| ਫਲੈਗ | ਮਤਲਬ |
| --- | --- |
| `--dataset` | ਇੱਕ ਸਥਾਨਕ JSONL ਫ਼ਾਈਲ, ਜਾਂ ਰਜਿਸਟਰ ਕੀਤਾ ਡੇਟਾਸੈੱਟ, ਜਿਵੇਂ ਕਿ `name:version`. |
| `--evaluator` | ਬਿਲਟ-ਇਨ ਜਾਂ ਕਸਟਮ ਮੁਲਾਂਕਣਕਰਤਾ। ਹੋਰ ਜੋੜਨ ਲਈ ਇਹ ਫਲੈਗ ਦੁਹਰਾਓ। |
| `--eval-model` | ਉਹ ਮਾਡਲ ਜੋ **ਸਕੋਰ** ਜਵਾਬਾਂ ਨੂੰ ਕਰਦਾ ਹੈ। |
| `--optimize-model` | ਉਹ ਮਾਡਲ ਜੋ **ਲਿਖਦਾ ਹੈ** ਉਮੀਦਵਾਰਾਂ ਨੂੰ (`gpt-5.1` ਇਸ ਕੋਰਸ ਵਿੱਚ). ਲਾਜ਼ਮੀ। |
| `--goal` | `improve_quality` (ਡਿਫ਼ਾਲਟ) ਜਾਂ `reduce_cost`. |
| `--max-candidates` | ਤਿਆਰ ਕੀਤੇ ਜਾਣ ਵਾਲੇ ਉਮੀਦਵਾਰਾਂ ਦੀ ਗਿਣਤੀ। Learn: 2 ਲਈ ਲਗਭਗ 5 ਤੋਂ 10 ਮਿੰਟ ਲੱਗਦੇ ਹਨ; ਡਿਫ਼ਾਲਟ 5 ਹੈ। |
| `--target-model` | ਸੇਵਾ ਦੇਣ ਵਾਲੇ ਮਾਡਲ ਵਜੋਂ ਖੋਜਣ ਲਈ ਹੋਰ ਡਿਪਲੌਇਮੈਂਟ। ਇਸਨੂੰ `--goal reduce_cost`ਨਾਲ ਵਰਤੋ। ਏਜੰਟ ਦੇ ਮੌਜੂਦਾ ਮਾਡਲ ਵਰਗਾ ਮਾਡਲ ਹਟਾ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ। |
| `--no-wait` | ਸਬਮਿਟ ਕਰਕੇ ਉਡੀਕਣ ਦੀ ਬਜਾਏ ਓਪਰੇਸ਼ਨ ID ਵਾਪਸ ਕਰਦਾ ਹੈ। |

> `azd` 1.40.2 ਵਿੱਚ `azure.ai.agents` 1.3.1 **ਪੁਰਾਣੇ ਏਜੰਟ ਨੂੰ ਅਸਵੀਕਾਰ ਕਰਦਾ ਹੈ `eval.yaml`**. ਜੇ ਤੁਹਾਡੇ
> ਪੁਰਾਣੇ ਨੋਟਾਂ ਵਿੱਚ ਇਹ ਦਰਜ ਹੈ, ਤਾਂ ਇਸ ਨਾਲ ਮੁਲਾਂਕਣ ਬਣਾਓ `azd ai eval init` (ਵੇਖੋ
> [ਮੁਲਾਂਕਣ ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕਰਤਾ ਬਣਾਓ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ਅਤੇ `--eval <name>`ਦਿਓ, ਜਾਂ `--config` ਨਾਲ ਓਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਬੇਨਤੀ ਫ਼ਾਈਲ ਵਰਤੋ।

### ਕਦਮ 3. ਰਨ ਉੱਤੇ ਨਜ਼ਰ ਰੱਖੋ

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 ਟਾਸਕਾਂ ਉੱਤੇ 2 ਉਮੀਦਵਾਰਾਂ ਲਈ ਇੱਕ ਰਨ ਵਿੱਚ ਲਗਭਗ 8 ਤੋਂ 16 ਮਿੰਟ ਲੱਗਦੇ ਹਨ। ਕੋਈ ਉਮੀਦਵਾਰ `-`
ਦਿਖਾ ਸਕਦਾ ਹੈ ਜੇ ਤਸਦੀਕ ਮੁਕੰਮਲ ਹੋਣ ਤੋਂ ਪਹਿਲਾਂ ਖੋਜ ਰੁਕ ਜਾਵੇ; ਫਿਰ ਵੀ ਰਨ ਸਫ਼ਲ ਹੁੰਦਾ ਹੈ।

### ਕਦਮ 4. ਕਿਸੇ ਉਮੀਦਵਾਰ ਦੀ ਸਮੀਖਿਆ ਕਰੋ

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### ਕਦਮ 5. ਜੇਤੂ ਲਾਗੂ ਕਰੋ, ਤਬਦੀਲੀ ਦੀ ਸਮੀਖਿਆ ਕਰੋ ਅਤੇ ਮੁੜ ਡਿਪਲੌਇ ਕਰੋ

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` ਉਮੀਦਵਾਰ ਨੂੰ `.agent_configs/<candidate-id>/` ਵਿੱਚ ਲਿਖਦਾ ਹੈ ਅਤੇ `azd deploy` ਉਸਨੂੰ ਡਿਪਲੌਇ ਕਰਦਾ ਹੈ।
`azd ai agent optimize deploy --candidate <candidate-id>` ਸਿੱਧਾ
API ਰਾਹੀਂ ਵਰਜਨ ਬਣਾਉਂਦਾ ਹੈ, ਤੁਹਾਡੀਆਂ ਫ਼ਾਈਲਾਂ ਨੂੰ ਛੂਹੇ ਬਿਨਾਂ। Learn ਸਿਫ਼ਾਰਸ਼ ਕਰਦਾ ਹੈ `apply` ਫਿਰ `deploy` ਤੇਜ਼
ਟੈਸਟ ਤੋਂ ਅੱਗੇ ਦੀ ਹਰ ਚੀਜ਼ ਲਈ, ਕਿਉਂਕਿ ਤਬਦੀਲੀ ਦੀ ਫਿਰ ਸਮੀਖਿਆ ਕੀਤੀ ਜਾ ਸਕਦੀ ਹੈ ਅਤੇ ਸਰੋਤ ਨਿਯੰਤਰਣ ਵਿੱਚ ਰੱਖੀ ਜਾਂਦੀ ਹੈ।

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### ਕਦਮ 6. ਬੇਸਲਾਈਨ ਅਤੇ ਓਪਟੀਮਾਈਜ਼ ਕੀਤੇ ਵਰਜਨ ਦੀ ਤੁਲਨਾ ਕਰੋ

ਉਹੀ ਸਵਾਲ ਮੁੜ ਪੁੱਛੋ ਅਤੇ ਕਦਮ 1 ਨਾਲ ਤੁਲਨਾ ਕਰੋ।

### ਕਦਮ 7. ਰਨ ਪ੍ਰਬੰਧਿਤ ਕਰੋ

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` ਸਿਰਫ਼ ਉਦੋਂ ਕੰਮ ਕਰਦਾ ਹੈ ਜਦੋਂ ਜੌਬ ਕਤਾਰ ਵਿੱਚ ਹੋਵੇ ਜਾਂ ਜਾਰੀ ਹੋਵੇ। `download` ਉਮੀਦਵਾਰ ਵੱਲੋਂ ਐਲਾਨੀ ਫ਼ਾਈਲ ਲਿਆਉਂਦਾ ਹੈ
ਉਦਾਹਰਨ ਲਈ (ਟ੍ਰੇਸ-ਵਿਸ਼ਲੇਸ਼ਣ ਰਿਪੋਰਟ); ਰਸਤੇ ਇੱਥੋਂ ਪ੍ਰਾਪਤ ਕਰੋ
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. ਨਤੀਜੇ ਪੜ੍ਹੋ

ਤਸਦੀਕ ਦੌਰਾਨ ਚਲਾਇਆ ਅਸਲ ਰਨ (8 ਟਾਸਕ, 2 ਮੁਲਾਂਕਣਕਰਤਾ, `--max-candidates 2`, ਲਗਭਗ 16 ਮਿੰਟ):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

ਇਸਨੂੰ ਪੜ੍ਹਨ ਦਾ ਤਰੀਕਾ:

- ਸਕੋਰ 0.0 ਤੋਂ 1.0 ਤੱਕ ਦਾ ਸੰਯੁਕਤ ਸਕੋਰ ਹੈ। Learn 0.03 ਤੋਂ ਘੱਟ ਵਾਧੇ ਨੂੰ ਰੌਲਾ ਮੰਨਦਾ ਹੈ। ਇਹ ਵਾਧਾ
  (+0.28) ਵੱਡਾ ਹੈ, ਪਰ ਇਹ ਸਿਰਫ਼ **8 ਕਾਰਜਾਂ**, ’ਤੇ ਆਧਾਰਿਤ ਹੈ, ਇਸ ਲਈ ਇਸਨੂੰ ਸੰਕੇਤ ਮੰਨੋ, ਸਬੂਤ ਨਹੀਂ।
- **ਪ੍ਰਤੀ ਕਾਰਜ ਲਾਗਤ** ਮਹੱਤਵ ਰੱਖਦੀ ਹੈ। ਜੇਤੂ ਦੀ ਪ੍ਰਤੀ ਕਾਰਜ ਲਾਗਤ ਬੇਸਲਾਈਨ ਨਾਲੋਂ ਲਗਭਗ 2.7 ਗੁਣਾ ਵੱਧ ਹੈ।
- **ਤੈਨਾਤ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ diff ਦੀ ਸਮੀਖਿਆ ਕਰੋ.** ਜੇਤੂ ਨਿਰਦੇਸ਼ ਇੱਕ ਲਾਈਨ ਤੋਂ ਵਧ ਕੇ ਲਗਭਗ 66 ਲਾਈਨਾਂ ਦੇ ਹੋ ਗਏ
  ਅਤੇ ਡੇਟਾਸੈੱਟ ਤੋਂ ਲਏ ਗਏ ਨਾਮ ਅਤੇ ਜਵਾਬ ਹਵਾਲੇ ਵਜੋਂ ਸ਼ਾਮਲ ਕੀਤੇ। ਇਹ **ਤੁਹਾਡੇ ਟੈਸਟ ਸੈੱਟ ਨਾਲ ਓਵਰਫਿਟਿੰਗ**.
  ਲਾਗੂ ਕੀਤੇ ਏਜੰਟ ਨੂੰ ਉਹਨਾਂ ਕਾਰਜਾਂ ’ਤੇ ਮੁੜ ਜਾਂਚੋ ਜੋ ਓਪਟੀਮਾਈਜ਼ਰ ਨੇ ਕਦੇ ਨਹੀਂ ਵੇਖੇ (ਇੱਕ ਵੱਖਰੀ ਰੱਖੀ ਫ਼ਾਈਲ, ਜਾਂ ਪਾਠ 3 ਦਾ
  ਮੁਲਾਂਕਣ) ਇਸਨੂੰ ਜਾਰੀ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ।
- ਜੇ ਹਰ ਉਮੀਦਵਾਰ ਦਾ ਸਕੋਰ ਬੇਸਲਾਈਨ ਤੋਂ ਘੱਟ ਹੈ, ਤਾਂ ਤੈਨਾਤ ਨਾ ਕਰੋ। ਇਹ ਇੱਕ ਵੈਧ ਨਤੀਜਾ ਹੈ।
- ਜਦੋਂ ਬੇਸਲਾਈਨ ਦਾ ਸਕੋਰ ਪਹਿਲਾਂ ਹੀ 1.0 ਹੋਵੇ, ਤਾਂ ਕੰਮ ਜਲਦੀ ਰੁਕ ਜਾਂਦਾ ਹੈ ("ਸਾਰੇ ਉਮੀਦਵਾਰ ਪਹਿਲਾਂ ਹੀ
  ਸੰਪੂਰਨ ਸਕੋਰ ਹਾਸਲ ਕਰਦੇ ਹਨ"). ਦੋ ਪ੍ਰਮਾਣਿਕਤਾ ਦੌੜਾਂ ਨੇ ਇਹ ਦਿਖਾਇਆ: ਇੱਕ ਬੇਸਲਾਈਨ ਜੋ ਪਹਿਲਾਂ ਹੀ ਜੱਜ ਦੀਆਂ ਸ਼ਰਤਾਂ ਪੂਰੀਆਂ ਕਰਦੀ ਹੈ
  ਓਪਟੀਮਾਈਜ਼ਰ ਨੂੰ ਸੁਧਾਰਨ ਲਈ ਕੁਝ ਨਹੀਂ ਦਿੰਦੀ, ਇਸ ਲਈ ਡੇਟਾਸੈੱਟ ਨੂੰ ਔਖਾ ਬਣਾਓ ਜਾਂ ਓਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਛੱਡ ਦਿਓ।

ਪ੍ਰਮਾਣਿਕਤਾ ਤੋਂ ਮਿਲੇ ਵਿਹਾਰਕ ਨਤੀਜੇ:

- `builtin.task_adherence` ਇਕੱਲੇ ਨੇ ਸੰਖੇਪ ਬੇਸਲਾਈਨ ਨੂੰ 1.0 ਸਕੋਰ ਦਿੱਤਾ, ਕਿਉਂਕਿ ਏਜੰਟ ਨੇ ਆਪਣੇ
  ਹੀ ਨਿਰਦੇਸ਼ ਦੀ ਪਾਲਣਾ ਕੀਤੀ। ਜੋੜਨਾ `builtin.response_completeness` ਦੇ ਨਾਲ ਇੱਕ `ground_truth` ਹਰ ਕਤਾਰ ਲਈ ਉਹ ਚੀਜ਼ ਹੈ ਜਿਸ ਨੇ
  ਕਮਜ਼ੋਰੀ ਸਾਹਮਣੇ ਲਿਆਂਦੀ। ਅਜਿਹੇ ਮੁਲਾਂਕਣਕ ਚੁਣੋ ਜੋ ਉਸ ਚੀਜ਼ ਨੂੰ ਮਾਪਣ ਜਿਸ ਵਿੱਚ ਤੁਸੀਂ ਸੁਧਾਰ ਚਾਹੁੰਦੇ ਹੋ।
- ਡਾਊਨਲੋਡ ਕੀਤੇ ਪ੍ਰਤੀ-ਕਾਰਜ ਨਤੀਜਿਆਂ ਵਿੱਚ ਜੱਜ ਦੇ ਤਰਕ ਨੇ ਕਾਰਜ-ਪੱਧਰੀ
  `criteria`ਦਾ ਹਵਾਲਾ ਨਹੀਂ ਦਿੱਤਾ, ਇਸ ਲਈ ਸਿਰਫ਼ ਉਨ੍ਹਾਂ ’ਤੇ ਭਰੋਸਾ ਨਾ ਕਰੋ; ਵਰਤੋ `ground_truth` ਅਤੇ ਮੁਲਾਂਕਣਕ।
- ਇੱਕ ਦੌੜ ਵਿੱਚ ਸਿਰਫ਼-ਟੂਲ ਵਾਲੇ ਉਮੀਦਵਾਰ ਦਾ ਸਕੋਰ ਬੇਸਲਾਈਨ ਨਾਲੋਂ ਘੱਟ ਸੀ। ਉਮੀਦਵਾਰਾਂ ਦਾ ਪ੍ਰਦਰਸ਼ਨ ਮਾੜਾ ਵੀ ਹੋ ਸਕਦਾ ਹੈ।
- `apply` ਲਿਖਦਾ ਹੈ `.agent_configs/<candidate>/`, ਇੱਕ `baseline_opt_<job>` ਬੈਕਅੱਪ ਫੋਲਡਰ, ਅਤੇ ਸੈੱਟ ਕਰਦਾ ਹੈ
  `OPTIMIZATION_CANDIDATE_ID` ਸੇਵਾ ਹੇਠ `env` ਵਿੱਚ `azure.yaml`, ਇਸ ਤਰ੍ਹਾਂ
  `load_config()` ਉਮੀਦਵਾਰ ਨੂੰ ਚੁਣਦਾ ਹੈ `azd deploy <service-name>`.
- CLI ਮੁੜ ਲਿਖਦਾ ਹੈ `metadata.yaml` ਕੁੰਜੀ ਦੀ ਵਰਤੋਂ ਕਰਕੇ `tool_file` (ਇਕਵਚਨ).
- `azd ai agent init` ਤੁਹਾਡੇ ਪ੍ਰੋਜੈਕਟ ਦਾ ਐਂਡਪੌਇੰਟ ਇਸ ਵਿੱਚ ਲਿਖਿਆ `azure.yaml`; ਉਸ ਫ਼ਾਈਲ ਨੂੰ ਸਰੋਤ ਕੰਟਰੋਲ ਤੋਂ ਬਾਹਰ ਰੱਖੋ।

---

## ਸਫ਼ਾਈ

ਓਪਟੀਮਾਈਜ਼ਰ ਦੀਆਂ ਦੌੜਾਂ ਤੁਹਾਡੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਸਰੋਤ ਛੱਡ ਜਾਂਦੀਆਂ ਹਨ। ਕੰਮ ਪੂਰਾ ਹੋਣ ’ਤੇ ਉਨ੍ਹਾਂ ਨੂੰ ਮਿਟਾ ਦਿਓ:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

ਇਸਨੂੰ azd ਪ੍ਰੋਜੈਕਟ ਫੋਲਡਰ ਤੋਂ ਚਲਾਓ। `<service-name>` ਇਹ ਕੁੰਜੀ ਹੇਠਾਂ ਹੈ `services:` ਵਿੱਚ `azure.yaml`,
ਜੋ ਤੈਨਾਤ ਕੀਤੇ ਏਜੰਟ ਦੇ `name:`ਤੋਂ ਵੱਖਰਾ ਹੋ ਸਕਦਾ ਹੈ। azd ਉਸ ਏਜੰਟ ਨਾਮ ਨੂੰ ਰੱਦ ਕਰਦਾ ਹੈ ਜੋ
ਸੇਵਾ ਨਾਮ ਵੀ ਨਾ ਹੋਵੇ। `--force` ਏਜੰਟ ਨੂੰ ਚਲਾਉਣ ਤੋਂ ਬਾਅਦ ਇਸਨੂੰ ਰੱਖੋ: ਇਸ ਤੋਂ ਬਿਨਾਂ ਸੇਵਾ ਜਵਾਬ ਦੇ ਸਕਦੀ ਹੈ
HTTP 409, ਕਿਉਂਕਿ ਸੈਸ਼ਨ ਮਿਟਾਉਣ ਨੂੰ ਰੋਕਦੇ ਹਨ।

ਸਿਰਫ਼ ਏਜੰਟ ਹੀ ਨਹੀਂ ਬਣਾਇਆ ਜਾਂਦਾ। ਹਰ ਜੌਬ ਇੱਕ **ਮੁਲਾਂਕਣ**
(`agent_optimization_eval_...`)ਵੀ ਰਜਿਸਟਰ ਕਰਦੀ ਹੈ, ਇੱਕ `opt-inline-...` **ਡੇਟਾਸੈੱਟ**, ਅਤੇ ਇੱਕ `eval-data-<timestamp>`
ਹਰ ਮੁਲਾਂਕਣ ਦੌੜ ਲਈ ਡੇਟਾਸੈੱਟ। ਇਸ ਪਾਠ ਦੀ ਪ੍ਰਮਾਣਿਕਤਾ ਵਿੱਚ, ਤਿੰਨ ਜੌਬਾਂ ਨੇ 3 ਮੁਲਾਂਕਣ ਅਤੇ
43 ਡੇਟਾਸੈੱਟ (40 ਮੁਲਾਂਕਣ ਦੌੜਾਂ)ਛੱਡੀਆਂ। ਮੁਲਾਂਕਣ ਕਮਾਂਡਾਂ `azure.ai.evaluations`
ਐਕਸਟੈਂਸ਼ਨ ਤੋਂ ਅਤੇ ਡੇਟਾਸੈੱਟ ਕਮਾਂਡਾਂ ਵੱਖਰੀ `azure.ai.dataset` ਐਕਸਟੈਂਸ਼ਨ ਤੋਂ ਆਉਂਦੀਆਂ ਹਨ। ਦੋਵੇਂ
**ਬੀਟਾ**, ਹਨ ਅਤੇ `microsoft.foundry` ਪੈਕੇਜ ਵਿੱਚ ਕੋਈ ਵੀ ਸ਼ਾਮਲ ਨਹੀਂ ਹੈ। ਇਹਨਾਂ ਨੂੰ ਇੰਸਟਾਲ ਕਰੋ, ਫਿਰ
azd ਪ੍ਰੋਜੈਕਟ ਫੋਲਡਰ ਵਿੱਚ ਬਚੇ ਹੋਏ ਸਰੋਤ ਮਿਟਾਓ:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

ਮੁਲਾਂਕਣ ਮਿਟਾਉਣ ਨਾਲ ਇਸ ਦੀਆਂ ਦੌੜਾਂ ਤਾਂ ਮਿਟ ਜਾਂਦੀਆਂ ਹਨ, ਪਰ ਡੇਟਾਸੈੱਟ ਨਹੀਂ; ਇਸ ਲਈ ਦੋਵੇਂ ਮਿਟਾਓ। `eval-data-`
ਅਗੇਤਰ ਉਹਨਾਂ ਡੇਟਾਸੈੱਟਾਂ ਲਈ ਵੀ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ ਜੋ ਹੋਰ `azd ai eval` ਵਰਕਫ਼ਲੋ ਪਿੱਛੇ ਛੱਡ ਜਾਂਦੇ ਹਨ, ਜਿਵੇਂ ਕਿ
[ਪਾਠ 13](../lesson-13-agent-cicd/README.md)ਵਿੱਚ, ਇਸ ਲਈ ਅਗੇਤਰ ਦੇ ਆਧਾਰ ’ਤੇ ਮਿਟਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਡੇਟਾਸੈੱਟ ਖੋਲ੍ਹੋ ਅਤੇ ਇਸ ਦੀਆਂ ਕਤਾਰਾਂ ਅਤੇ ਬਣਾਉਣ ਦਾ
ਸਮਾਂ ਜਾਂਚੋ। 1.3.1 ਵਿੱਚ ਕੋਈ `optimize delete` ਕਮਾਂਡ ਨਹੀਂ ਹੈ, ਇਸ ਲਈ ਜੌਬਾਂ
`optimize list` ਇਤਿਹਾਸ ਵਿੱਚ ਰਹਿੰਦੀਆਂ ਹਨ।

---

## ਸਮੱਸਿਆ-ਨਿਵਾਰਣ

| ਲੱਛਣ | ਸੰਭਾਵੀ ਕਾਰਨ | ਹੱਲ |
| --- | --- | --- |
| `optimize` HTTP 400 ਵਾਪਸ ਕਰਦਾ ਹੈ | ਪੂਰਵਦਰਸ਼ਨ ਲਈ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਦੀ ਇਜਾਜ਼ਤ ਨਹੀਂ ਹੈ | ਪਹੁੰਚ ਲਈ ਆਪਣੇ Microsoft ਸੰਪਰਕ ਨਾਲ ਗੱਲ ਕਰੋ (Learn). |
| `legacy optimization/eval configuration is not supported` | ਪੁਰਾਣਾ ਏਜੰਟ `eval.yaml` ਜਾਂ ਇੱਕ `--config` ਫ਼ਾਈਲ ਜਿਸ ਵਿੱਚ ਸਿਖਰ-ਪੱਧਰੀ `agent` ਕੁੰਜੀ ਹੋਵੇ | ਫ਼ਲੈਗ ਵਰਤੋ, `--eval`, ਜਾਂ ਮੌਜੂਦਾ ਓਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਬੇਨਤੀ ਫ਼ਾਈਲ ਵਰਤੋ। |
| `a dataset is required` / `at least one evaluator is required` | ਗੁੰਮ ਹੈ `--dataset` ਜਾਂ `--evaluator` | ਦੋਵੇਂ ਦਿਓ। |
| `optimization_model ... required` | ਕੋਈ `--optimize-model` | ਤੈਨਾਤ ਕੀਤਾ ਹੋਇਆ `gpt-5.1` ਮਾਡਲ ਦਿਓ। |
| ਸ਼ੁਰੂਆਤ ਵੇਲੇ ਕੋਈ ਸੰਰਚਨਾ ਨਹੀਂ ਮਿਲੀ | `.agent_configs/baseline` ਤੈਨਾਤ ਨਹੀਂ ਹੈ | ਫੋਲਡਰ ਨੂੰ `main.py` ਦੇ ਨਾਲ ਰੱਖੋ ਅਤੇ ਇਸਨੂੰ `.agentignore`. |
| ਜੌਬ ਅਟਕੀ ਹੋਈ ਹੈ | ਸੇਵਾ ਦੀ ਸਮੱਸਿਆ | `azd ai agent optimize cancel <operation-id>` ਅਤੇ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ। |
| HTTP 429 | ਸਾਂਝਾ ਮਾਡਲ ਕੋਟਾ | ਉਡੀਕ ਕਰੋ ਅਤੇ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ; ਘੱਟ ਕਤਾਰਾਂ ਅਤੇ ਉਮੀਦਵਾਰ ਵਰਤੋ। |

---

## ਸਰੋਤ

- [ਏਜੰਟ ਓਪਟੀਮਾਈਜ਼ਰ ਕੀ ਹੈ?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [ਆਪਣੇ ਏਜੰਟ ਨੂੰ ਓਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਲਈ ਤਿਆਰ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [ਏਜੰਟ ਦੇ ਨਿਰਦੇਸ਼ਾਂ, ਹੁਨਰਾਂ, ਟੂਲਾਂ ਅਤੇ ਮਾਡਲਾਂ ਨੂੰ ਓਪਟੀਮਾਈਜ਼ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [ਮੁਲਾਂਕਣ ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕ ਬਣਾਓ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [ਏਜੰਟ ਓਪਟੀਮਾਈਜ਼ਰ ਦੀ ਲਾਗਤ ਅਤੇ ਟੋਕਨ ਵਰਤੋਂ](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ: ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਨੂੰ ਓਪਟੀਮਾਈਜ਼ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## ਅਗਲੇ ਕਦਮ

- ਵਾਪਸ ਜਾਓ [ਪਾਠ 3: ਏਜੰਟ ਮੁਲਾਂਕਣ](../lesson-3-agent-evals/README.md) ਹੋਰ ਮਜ਼ਬੂਤ ਮੁਲਾਂਕਣਕ ਬਣਾਉਣ ਲਈ।
- ਅੱਗੇ ਵਧੋ [ਪਾਠ 12: ਉਤਪਾਦਨ ਨਿਗਰਾਨੀ](../lesson-12-production-monitoring/README.md) ਉਤਪਾਦਨ ਵਿੱਚ ਓਪਟੀਮਾਈਜ਼ ਕੀਤੇ ਏਜੰਟ ’ਤੇ ਨਜ਼ਰ ਰੱਖਣ ਲਈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->