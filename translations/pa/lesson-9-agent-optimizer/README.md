# ਪਾਠ 9: Agent Optimizer ਨਾਲ ਆਪਣੇ ਏਜੰਟ ਨੂੰ ਅਨੁਕੂਲ ਬਣਾਓ (ਪ੍ਰੀਵਿਊ)

ਵਿੱਚ [ਪਾਠ 3](../lesson-3-agent-evals/README.md) ਤੁਸੀਂ ਇੱਕ ਏਜੰਟ ਦਾ ਮੁਲਾਂਕਣ ਕੀਤਾ ਸੀ। ਹੁਣ ਤੁਸੀਂ Microsoft ਨੂੰ
Foundry **ਇਹ ਤੁਹਾਡੇ ਲਈ ਸੁਧਾਰਨ ਦਿੰਦੇ ਹੋ**. ਇਹ **ਏਜੰਟ ਆਪਟੀਮਾਈਜ਼ਰ** ਤੁਹਾਡੇ ਏਜੰਟ ਨੂੰ ਇੱਕ ਛੋਟੇ ਟੈਸਟ ਸੈੱਟ 'ਤੇ ਚਲਾਉਂਦਾ ਹੈ,
ਜਵਾਬਾਂ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ, ਬਿਹਤਰ ਸੰਰਚਨਾਵਾਂ ਸੁਝਾਉਂਦਾ ਹੈ, ਉਹਨਾਂ ਨੂੰ ਵੀ ਸਕੋਰ ਕਰਦਾ ਹੈ ਅਤੇ ਦੱਸਦਾ ਹੈ ਕਿ ਕਿਹੜੀ ਜਿੱਤੀ।
ਤੁਸੀਂ ਜੇਤੂ ਦੀ ਸਮੀਖਿਆ ਕਰਦੇ ਹੋ, ਇਸਨੂੰ ਲਾਗੂ ਕਰਦੇ ਹੋ ਅਤੇ ਮੁੜ ਤੈਨਾਤ ਕਰਦੇ ਹੋ।

> **ਪ੍ਰੀਵਿਊ.** ਏਜੰਟ ਆਪਟੀਮਾਈਜ਼ਰ ਅਤੇ `azd ai agent optimize` ਕਮਾਂਡ **ਪ੍ਰੀਵਿਊ ਵਿੱਚ ਹਨ**
> (Microsoft Learn ਨੇ 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚ ਕੀਤੀ). ਤੁਹਾਡੇ ਲਈ ਇਸਦਾ ਮਤਲਬ ਹੈ: ਕਮਾਂਡਾਂ, ਫਲੈਗ ਅਤੇ ਆਉਟਪੁੱਟ
> ਰਿਲੀਜ਼ਾਂ ਦਰਮਿਆਨ ਬਦਲ ਸਕਦੇ ਹਨ, ਅਤੇ
> [Microsoft Azure Previews ਲਈ ਪੂਰਕ ਵਰਤੋਂ ਦੀਆਂ ਸ਼ਰਤਾਂ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ਲਾਗੂ ਹੁੰਦੀਆਂ ਹਨ, ਅਤੇ ਇਸ ਲਈ ਤੁਹਾਡੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਨੂੰ ਮਨਜ਼ੂਰੀ-ਸੂਚੀ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰਨਾ ਪੈ ਸਕਦਾ ਹੈ (Learn ਵਿੱਚ HTTP 400 ਦਾ ਜ਼ਿਕਰ ਹੈ
> `optimize` ਨੂੰ "ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਮਨਜ਼ੂਰੀ-ਸੂਚੀ ਵਿੱਚ ਨਹੀਂ" ਵਜੋਂ). ਕਿਸੇ ਫਲੈਗ 'ਤੇ ਭਰੋਸਾ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਆਪਣੇ ਟੂਲ ਵਰਜਨਾਂ ਨੂੰ ਪਿੰਨ ਕਰੋ ਅਤੇ
> `azd ai agent optimize --help` ਨੂੰ ਮੁੜ ਪੜ੍ਹੋ। ਹਰ ਰਨ **ਤੁਹਾਡੇ ਮਾਡਲਾਂ ਨੂੰ ਕਾਲ ਕਰਦਾ ਹੈ ਅਤੇ ਤੁਹਾਡੇ
> ਏਜੰਟ**, ਇਸ ਲਈ ਖਰਚਾ ਲੱਗਦਾ ਹੈ।

> **ਇਸ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕੀ ਵੈਲੀਡੇਟ ਕੀਤਾ ਗਿਆ ਹੈ.** 10 ਦਸੰਬਰ 2026 ਨੂੰ ਲਾਈਵ ਚਲਾਓ, ਨਾਲ `azd` 1.40.2 ਅਤੇ
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (ਸਿੱਧੇ ਫਲੈਗ, `gpt-5.1` ਦੋਵਾਂ
> ਮਾਡਲਾਂ ਲਈ, 2 ਉਮੀਦਵਾਰ), `status`, `status --candidate`, `list`, `download`, `apply`, ਇੱਕ
> ਜੇਤੂ ਨੂੰ ਮੁੜ ਤੈਨਾਤ ਕਰਨ ਅਤੇ invoke ਕਰਨ ਦੇ ਨਾਲ-ਨਾਲ ਸਾਫ਼-ਸਫ਼ਾਈ ਕਮਾਂਡਾਂ (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **ਲਾਈਵ ਤੌਰ 'ਤੇ ਤਸਦੀਕ ਨਹੀਂ ਕੀਤਾ:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ਅਤੇ `cancel` ਚੱਲ ਰਹੀ ਜੌਬ 'ਤੇ
> (ਮੁਕੰਮਲ ਹੋਈ ਜੌਬ 'ਤੇ cancel ਕਰਨ ਨਾਲ ਗਲਤੀ ਆਉਂਦੀ ਹੈ). ਆਫ਼ਲਾਈਨ ਟੈਸਟ ਕਮਾਂਡਾਂ, ਫਲੈਗ ਅਤੇ ਨਮੂਨਾ ਫ਼ਾਈਲਾਂ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਸਮਝਾਉਣਾ ਕਿ ਏਜੰਟ ਆਪਟੀਮਾਈਜ਼ਰ ਕੀ ਬਦਲਦਾ ਹੈ (ਹਦਾਇਤਾਂ, ਟੂਲ ਦੇ ਵੇਰਵੇ, ਮਾਡਲ) ਅਤੇ ਇਹ ਕੀ
  ਕਦੇ ਨਹੀਂ ਬਦਲਦਾ (ਤੁਹਾਡਾ ਕੋਡ, ਟੂਲ ਲਾਜਿਕ, ਪੈਰਾਮੀਟਰ ਕਿਸਮਾਂ).
- ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਨੂੰ **ਆਪਟੀਮਾਈਜ਼ਰ ਲਈ ਤਿਆਰ** ਬਣਾਉਣਾ, ਇਸ ਨਾਲ `load_config()` ਅਤੇ ਇੱਕ `.agent_configs/baseline/` ਫੋਲਡਰ।
- ਕੰਮ-ਪੱਧਰੀ ਮਾਪਦੰਡਾਂ ਵਾਲਾ ਛੋਟਾ ਮੁਲਾਂਕਣ ਡੇਟਾਸੈੱਟ ਲਿਖੋ ਅਤੇ ਇਹ ਚੱਕਰ ਚਲਾਓ: ਬੇਸਲਾਈਨ, ਡੇਟਾਸੈੱਟ,
  ਮੁਲਾਂਕਣਕਰਤਾ, ਟੀਚਾ, ਉਮੀਦਵਾਰ, ਸਥਿਤੀ, ਲਾਗੂ ਕਰਨਾ ਜਾਂ ਤੈਨਾਤ ਕਰਨਾ, ਡਾਊਨਲੋਡ, ਰੱਦ ਕਰਨਾ ਅਤੇ ਸੂਚੀਬੱਧ ਕਰਨਾ।
- ਨਤੀਜਿਆਂ ਦੀ ਸਾਰਣੀ ਪੜ੍ਹੋ ਅਤੇ ਫ਼ੈਸਲਾ ਕਰੋ ਕਿ ਸਕੋਰ ਵਿੱਚ ਵਾਧਾ ਅਸਲ ਹੈ ਜਾਂ ਨਹੀਂ।
- ਵਿਚਕਾਰ ਚੋਣ ਕਰੋ **ਅਨੁਕੂਲਿਤ ਕਰਨਾ**, **ਹਦਾਇਤਾਂ ਖੁਦ ਸੋਧਣਾ** ਅਤੇ **ਪਾਠ 3 ਦਾ ਮੁਲਾਂਕਣ ਚਲਾਉਣਾ**.

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. [ਪਾਠ 3](../lesson-3-agent-evals/README.md) (ਮੁਲਾਂਕਣਾਂ) ਅਤੇ
   [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) (ਵਿੱਚ ਤੁਸੀਂ ਸਰੋਤ ਤੋਂ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਤੈਨਾਤ ਕੀਤਾ ਸੀ).
2. ਅਜਿਹਾ ਖੇਤਰ ਜਿੱਥੇ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ
   [ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਉਪਲਬਧ ਹਨ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦਾ ਆਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਹਰ ਉਸ ਥਾਂ ਉਪਲਬਧ ਹੈ ਜਿੱਥੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਹਨ, Norway East ਤੋਂ ਬਿਨਾਂ।
3. ਭੂਮਿਕਾਵਾਂ: **Foundry User** ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ (ਤੈਨਾਤ ਕਰਨ, invoke ਕਰਨ ਅਤੇ ਆਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਚਲਾਉਣ ਲਈ). ਇੱਕ
   ਪ੍ਰੋਜੈਕਟ ਬਣਾਉਣ ਜਾਂ ਮਾਡਲ ਤੈਨਾਤੀ ਲਈ ਹੋਰ (Owner, ਜਾਂ ਭੂਮਿਕਾ-ਸੌਂਪਣ ਵਾਲੀ ਭੂਮਿਕਾ ਸਮੇਤ Contributor).
4. ਇੱਕ **`gpt-5.1` ਤੈਨਾਤੀ** ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ। ਇਹ ਪਾਠ ਇਸਨੂੰ ਏਜੰਟ ਲਈ ਵਰਤਦਾ ਹੈ, ਜਦਕਿ *ਮੁਲਾਂਕਣ ਮਾਡਲ*
   (ਜਵਾਬਾਂ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ) ਅਤੇ *ਆਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਮਾਡਲ* (ਉਮੀਦਵਾਰ ਲਿਖਦਾ ਹੈ). ਤਿੰਨਾਂ ਲਈ `gpt-5.1` ਵਰਤੋ।
   ਜਾਂਚੋ [ਮਾਡਲ ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   ਮਾਡਲ ਨੂੰ ਧਿਆਨ ਵਿੱਚ ਰੱਖ ਕੇ ਯੋਜਨਾ ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ।
5. ਟੂਲ: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ਅਤੇ
   **`azure.ai.agents` 1.3.1** ਐਕਸਟੈਂਸ਼ਨ (`azd extension install azure.ai.agents`), Python 3.12+।
6. **ਲਾਗਤ.** 8 ਕੰਮਾਂ, 1 ਮੁਲਾਂਕਣਕਰਤਾ ਅਤੇ 2 ਉਮੀਦਵਾਰਾਂ ਵਾਲਾ ਇੱਕ ਰਨ ਏਜੰਟ ਦਾ ਮੁਲਾਂਕਣ ਇਸ ਤਰ੍ਹਾਂ ਕਰਦਾ ਹੈ:
   (1 ਬੇਸਲਾਈਨ + 2 ਉਮੀਦਵਾਰ) x 8 ਕਤਾਰਾਂ, ਅਤੇ ਜੱਜ ਹਰ ਜਵਾਬ ਨੂੰ ਸਕੋਰ ਕਰਦਾ ਹੈ। Learn ਦਾ ਅੰਦਾਜ਼ਾ-ਫ਼ਾਰਮੂਲਾ
   ਇੱਥੇ ਹੈ [ਏਜੰਟ ਆਪਟੀਮਾਈਜ਼ਰ ਦੀ ਲਾਗਤ ਅਤੇ ਟੋਕਨ ਵਰਤੋਂ](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   ਨਾ ਤਾਂ ਅੰਦਾਜ਼ਾ ਅਤੇ ਨਾ ਹੀ ਪੋਰਟਲ ਦਾ ਅੰਕ ਖਰਚੇ ਦੀ ਹੱਦ ਹੈ। ਜੋ ਬਣਾਇਆ ਹੈ, ਉਸਨੂੰ ਮਿਟਾਓ (ਵੇਖੋ
   [ਸਾਫ਼-ਸਫ਼ਾਈ](#clean-up)).

> **ਪਹਿਲਾਂ ਸੁਰੱਖਿਆ.** ਇੱਕ ਰਨ ਦੌਰਾਨ ਆਪਟੀਮਾਈਜ਼ਰ **ਤੁਹਾਡੇ ਏਜੰਟ ਦੇ ਟੂਲ ਅਸਲ ਵਿੱਚ ਕਾਲ ਕਰਦਾ ਹੈ**, ਏਜੰਟ ਦੀਆਂ
> ਅਨੁਮਤੀਆਂ ਨਾਲ। ਕਦੇ ਵੀ ਅਜਿਹੇ ਏਜੰਟ ਨੂੰ ਆਪਟੀਮਾਈਜ਼ ਨਾ ਕਰੋ ਜਿਸ ਦੇ ਟੂਲ ਕਿਸੇ ਅਸਲ ਸਿਸਟਮ ਵਿੱਚ ਕੁਝ ਲਿਖਦੇ, ਭੇਜਦੇ ਜਾਂ ਮਿਟਾਉਂਦੇ ਹੋਣ। ਇਸ ਪਾਠ ਦੇ ਟੂਲ ਸਿਰਫ਼ ਕਾਲਪਨਿਕ ਇਨ-ਮੈਮਰੀ ਡੇਟਾ ਪੜ੍ਹਦੇ ਹਨ।
> ਇਸ ਪਾਠ ਦੇ ਟੂਲ ਸਿਰਫ਼ ਕਾਲਪਨਿਕ ਇਨ-ਮੈਮਰੀ ਡੇਟਾ ਪੜ੍ਹਦੇ ਹਨ।

---

## 1. ਆਪਟੀਮਾਈਜ਼ਰ ਕੀ ਕਰਦਾ ਹੈ (ਅਤੇ ਕੀ ਨਹੀਂ ਕਰਦਾ)

ਤੁਸੀਂ ਆਪਟੀਮਾਈਜ਼ਰ ਨੂੰ ਦਿੰਦੇ ਹੋ ਇੱਕ **ਬੇਸਲਾਈਨ** (ਉਹ ਸੰਰਚਨਾ ਜੋ ਤੁਹਾਡਾ ਏਜੰਟ ਅੱਜ ਲੋਡ ਕਰਦਾ ਹੈ), ਇੱਕ **ਡੇਟਾਸੈੱਟ**
(ਜਾਂਚਾਂ ਵਾਲੇ ਕੰਮ), **ਮੁਲਾਂਕਣਕਰਤਾ** (ਸਕੋਰ ਕਰਨ ਦਾ ਤਰੀਕਾ) ਅਤੇ ਇੱਕ **ਟੀਚਾ**. ਫਿਰ ਇਹ ਚੱਕਰ ਚਲਾਉਂਦਾ ਹੈ:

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
| **ਟੂਲ ਦੇ ਵੇਰਵੇ** ਅਤੇ ਪੈਰਾਮੀਟਰਾਂ ਦੇ ਵੇਰਵੇ (`tools.json`) | ਟੂਲ ਲਾਜਿਕ, ਪੈਰਾਮੀਟਰ ਕਿਸਮਾਂ, ਡਿਫਾਲਟ ਅਤੇ ਲਾਜ਼ਮੀ ਖੇਤਰ |
| **ਸਕਿੱਲ** (ਇੱਕ `skills/` ਫੋਲਡਰ, ਸਿਰਫ਼ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ; ਇਸ ਪਾਠ ਵਿੱਚ ਵਰਤਿਆ ਨਹੀਂ ਜਾਂਦਾ) | ਤੁਹਾਡਾ ਡੇਟਾ, ਗਿਆਨ ਸਰੋਤ ਜਾਂ ਬੁਨਿਆਦੀ ਢਾਂਚਾ |
| **ਮਾਡਲ** (ਸਿਰਫ਼ ਜੇ ਤੁਸੀਂ ਇਸਨੂੰ ਖੋਜ ਲਈ ਹੋਰ ਤੈਨਾਤੀਆਂ ਦਿੰਦੇ ਹੋ `--target-model`) | ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕਰਤਾ |

ਤੁਹਾਡਾ ਏਜੰਟ ਕਾਲ ਕਰਦਾ ਹੈ `load_config()` ਸਟਾਰਟ-ਅੱਪ ਵੇਲੇ। ਸਰਗਰਮ ਰਨ ਨਾ ਹੋਵੇ ਤਾਂ ਇਹ ਬੇਸਲਾਈਨ ਵਾਪਸ ਕਰਦਾ ਹੈ; ਰਨ ਦੌਰਾਨ
ਸੇਵਾ *ਉਸੇ ਕੋਡ ਨੂੰ* ਉਮੀਦਵਾਰ ਨਾਲ ਜੋੜਦੀ ਹੈ, ਇਸ ਲਈ ਕਿਸੇ ਨੂੰ ਅਜ਼ਮਾਉਣ ਲਈ ਤੁਹਾਨੂੰ ਕਦੇ ਕੋਡ ਸੋਧਣ ਦੀ ਲੋੜ ਨਹੀਂ।

### ਕਿਹੜੀ ਕਿਸਮ ਦਾ ਏਜੰਟ?

Learn ਦੇ ਝਲਕ-ਲੇਖ ਵਿੱਚ ਕਿਹਾ ਗਿਆ ਹੈ ਕਿ **ਪ੍ਰੌਮਪਟ ਏਜੰਟ** Foundry ਪੋਰਟਲ ਤੋਂ ਆਪਟੀਮਾਈਜ਼ ਕੀਤੇ ਜਾਂਦੇ ਹਨ (ਉਸ ਵਿੱਚ **Optimize**
ਟੈਬ) ਅਤੇ **ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ** Azure Developer CLI ਤੋਂ। ਇਹ ਪਾਠ CLI ਵਰਤਦਾ ਹੈ, ਇਸ ਲਈ ਟੀਚਾ ਹੈ
ਇੱਕ ਛੋਟਾ **ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ**. ਪ੍ਰੌਮਪਟ ਏਜੰਟਾਂ ਲਈ ਕੋਡ ਬਦਲਣ ਦੀ ਲੋੜ ਨਹੀਂ ਅਤੇ ਪੋਰਟਲ ਜਮ੍ਹਾਂ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਲਾਗਤ ਦਾ ਅੰਦਾਜ਼ਾ ਦਿਖਾਉਂਦਾ ਹੈ
ਇਸ ਲਈ ਬਾਅਦ ਵਿੱਚ ਪ੍ਰੌਮਪਟ ਏਜੰਟ ਲਈ ਪੋਰਟਲ ਅਜ਼ਮਾਉਣਾ ਚੰਗਾ ਵਿਚਾਰ ਹੈ
([ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ: ਪ੍ਰੌਮਪਟ ਏਜੰਟ ਨੂੰ ਅਨੁਕੂਲ ਬਣਾਓ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### ਆਪਟੀਮਾਈਜ਼ ਕਰੋ, ਹੱਥੀਂ ਸੋਧੋ ਜਾਂ ਮੁਲਾਂਕਣ ਕਰੋ?

| ਸਥਿਤੀ | ਵਰਤੋ |
| --- | --- |
| ਤੁਹਾਨੂੰ ਅਜੇ ਪਤਾ ਨਹੀਂ ਕਿ ਏਜੰਟ ਚੰਗਾ ਹੈ ਜਾਂ ਨਹੀਂ | ਇੱਕ [ਪਾਠ 3](../lesson-3-agent-evals/README.md) ਦਾ ਮੁਲਾਂਕਣ ਪਹਿਲਾਂ ਕਰੋ। ਭਰੋਸੇਯੋਗ ਬੇਸਲਾਈਨ ਤੋਂ ਬਿਨਾਂ ਆਪਟੀਮਾਈਜ਼ ਕਰਨਾ ਪੈਸਾ ਬਰਬਾਦ ਕਰਦਾ ਹੈ। |
| ਇੱਕ ਸਪਸ਼ਟ ਬੱਗ (ਗਲਤ ਲਹਿਜ਼ਾ, ਗੁੰਮ ਨਿਯਮ) | ਹਦਾਇਤਾਂ ਖੁਦ ਸੋਧੋ। ਇਹ ਤੇਜ਼ ਅਤੇ ਮੁਫ਼ਤ ਹੈ। |
| ਕਈ ਕੰਮਾਂ ਵਿੱਚ ਕਈ ਛੋਟੀਆਂ ਕਮਜ਼ੋਰੀਆਂ, ਜਾਂ ਤੁਸੀਂ ਕਈ ਮੁੜ-ਲਿਖਤਾਂ ਅਤੇ ਮਾਡਲਾਂ ਨੂੰ ਨਿਰਪੱਖਤਾ ਨਾਲ ਅਜ਼ਮਾਉਣਾ ਚਾਹੁੰਦੇ ਹੋ | ਆਪਟੀਮਾਈਜ਼ਰ: ਇਹ ਹਰ ਉਮੀਦਵਾਰ ਦੀ ਇੱਕੋ ਡੇਟਾਸੈੱਟ ਉੱਤੇ ਜਾਂਚ ਕਰਦਾ ਹੈ। |
| ਕਮਜ਼ੋਰੀ ਟੂਲ ਕੋਡ, ਡੇਟਾ ਜਾਂ ਰੀਟਰੀਵਲ ਵਿੱਚ ਹੈ | ਕੋਡ ਜਾਂ ਡੇਟਾ ਠੀਕ ਕਰੋ। ਆਪਟੀਮਾਈਜ਼ਰ ਸਿਰਫ਼ ਉਹੀ ਬਦਲਦਾ ਹੈ ਜੋ ਮਾਡਲ ਪੜ੍ਹਦਾ ਹੈ। |
| ਏਜੰਟ ਪਹਿਲਾਂ ਹੀ ਉੱਚੇ ਸਕੋਰ ਦੇ ਨੇੜੇ ਹੈ | ਹਾਸਲ ਕਰਨ ਲਈ ਕੁਝ ਨਹੀਂ: Learn 0.03 ਤੋਂ ਘੱਟ ਵਾਧੇ ਨੂੰ "ਸ਼ੋਰ" ਕਹਿੰਦਾ ਹੈ। |

---

## 2. ਨਮੂਨਾ: ਜਾਣ-ਬੁੱਝ ਕੇ ਕਮਜ਼ੋਰ ਔਨਬੋਰਡਿੰਗ ਏਜੰਟ

`onboarding-agent/` ਇੱਕ ਕਾਲਪਨਿਕ ਕੰਪਨੀ ਲਈ ਛੋਟਾ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਹੈ (Contoso). ਇਸ ਵਿੱਚ ਤਿੰਨ
ਸਿਰਫ਼-ਪੜ੍ਹਨ ਵਾਲੇ ਟੂਲ ਹਨ (ਸਹਿਕਰਮੀਆਂ ਨੂੰ ਲੱਭੋ, ਸਿੱਖਣ ਦਾ ਰਾਹ ਲੱਭੋ, ਜਾਂਚ-ਸੂਚੀ ਪ੍ਰਾਪਤ ਕਰੋ). ਇਸਦੀ ਬੇਸਲਾਈਨ
ਮਕਸਦ ਲਈ ਕਮਜ਼ੋਰ ਹੈ, ਤਾਂ ਜੋ ਆਪਟੀਮਾਈਜ਼ਰ ਕੋਲ ਠੀਕ ਕਰਨ ਲਈ ਕੁਝ ਹੋਵੇ:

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

`main.py` ਪੂਰਾ ਏਕੀਕਰਨ ਇਹ ਹੈ:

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

ਕਿਉਂਕਿ ਬੇਸਲਾਈਨ ਹਦਾਇਤਾਂ ਕਹਿੰਦੀਆਂ ਹਨ "ਦਸ ਸ਼ਬਦ ਜਾਂ ਇਸ ਤੋਂ ਘੱਟ", ਏਜੰਟ ਜਾਂਚ-ਸੂਚੀ ਸੂਚੀਬੱਧ ਨਹੀਂ ਕਰ ਸਕਦਾ ਜਾਂ
ਕਾਰਜਸ਼ੀਲ ਕੋਡ ਵਾਪਸ ਨਹੀਂ ਕਰ ਸਕਦਾ, ਇਸ ਲਈ ਹਰੇਕ ਕੰਮ ਦੇ `ground_truth` ਮੁਕੰਮਲਪਣ ਦਾ ਸਕੋਰ ਘੱਟ ਹੈ। ਇਹੀ ਘਾਟ ਆਪਟੀਮਾਈਜ਼ਰ ਦੂਰ ਕਰਦਾ ਹੈ।

### ਡੇਟਾਸੈੱਟ

ਇੱਕ ਡੇਟਾਸੈੱਟ ਹੁੰਦਾ ਹੈ **JSONL**: ਹਰ ਲਾਈਨ ਵਿੱਚ ਇੱਕ ਕੰਮ ਅਤੇ ਇੱਕ ਵਿਲੱਖਣ `name`, ਇੱਕ `query`, ਅਤੇ ਵਿਕਲਪੀ ਕੰਮ-ਪੱਧਰੀ
`criteria` (ਹਰੇਕ ਇੱਕ `name` ਨਾਲ ਹੀ ਖਾਸ, ਜਾਂਚਣਯੋਗ `instruction`). ਚੁਣੇ ਹੋਏ ਮੁਲਾਂਕਣਕਰਤਾ ਹਰ
ਕੰਮ 'ਤੇ ਚਲਦੇ ਹਨ; ਮਾਪਦੰਡ ਪ੍ਰਤੀ-ਕੰਮ ਜਾਂਚਾਂ ਜੋੜਦੇ ਹਨ।

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

ਸਿੱਖਦੇ ਸਮੇਂ ਇਸਨੂੰ 3 ਤੋਂ 10 ਕੰਮਾਂ ਤੱਕ ਰੱਖੋ। ਕਿਨਾਰੇ ਵਾਲੇ ਮਾਮਲੇ ਸ਼ਾਮਲ ਕਰੋ (ਅਣਜਾਣ ਵਿਸ਼ਾ, ਹੱਦ ਤੋਂ ਬਾਹਰ ਦੀ
ਬੇਨਤੀ), ਕਿਉਂਕਿ ਇੱਥੇ ਹੀ ਕਮਜ਼ੋਰ ਹਦਾਇਤਾਂ ਨਾਕਾਮ ਹੁੰਦੀਆਂ ਹਨ।

---

## 3. ਅਭਿਆਸ

ਸਭ ਕੁਝ ਇੱਥੋਂ ਚਲਾਓ `lesson-9-agent-optimizer`. ਇੱਕ **ਨਵਾਂ, ਵਿਲੱਖਣ ਏਜੰਟ ਨਾਮ**. Foundry ਏਜੰਟ
ਪ੍ਰੋਜੈਕਟ ਦੇ ਅੰਦਰ ਨਾਮ ਅਨੁਸਾਰ ਵਿਲੱਖਣ ਹੁੰਦੇ ਹਨ, ਇਸ ਲਈ ਨਾਮ ਮੁੜ ਵਰਤਣ ਨਾਲ ਉਸ ਏਜੰਟ ਦਾ ਨਵਾਂ ਵਰਜਨ ਬਣਦਾ ਹੈ।

### ਕਦਮ 1. azd ਪ੍ਰੋਜੈਕਟ ਬਣਾਓ ਅਤੇ ਬੇਸਲਾਈਨ ਤੈਨਾਤ ਕਰੋ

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

*ਦੇਖਿਆ ਗਿਆ: ਬੇਸਲਾਈਨ ਸੰਖੇਪ ਵਿੱਚ, ਦਸ ਸ਼ਬਦਾਂ ਜਾਂ ਇਸ ਤੋਂ ਘੱਟ ਵਿੱਚ ਜਵਾਬ ਦਿੰਦੀ ਹੈ.*

> ਜੇ `init` ਦੱਸਦਾ ਹੈ ਕਿ ਤੁਸੀਂ ਲੌਗ ਇਨ ਨਹੀਂ ਹੋ ਜਾਂ GitHub ਤੋਂ ਟੈਂਪਲੇਟ ਕਲੋਨ ਕਰਨ ਦੀ ਕੋਸ਼ਿਸ਼ ਕਰਦਾ ਹੈ, ਤਾਂ ਇਸਨੂੰ ਇਸ ਅੰਦਰ ਚਲਾਓ
> ਇੱਕ git ਰਿਪੋਜ਼ਟਰੀ (ਇਸ ਕੋਰਸ ਦੇ ਤੁਹਾਡੇ ਕਲੋਨ ਵਿੱਚ) ਅਤੇ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ; ਨਾਲ `--debug` ਇਹ ਸਾਡੇ ਲਈ ਸਫਲ ਹੋਇਆ ਜਦੋਂ
> ਸਧਾਰਨ ਕਾਲ ਸਫਲ ਨਹੀਂ ਹੋਈ। ਇਹ ਸਾਡੇ ਵਾਤਾਵਰਣ ਵਿੱਚ ਅਸਥਿਰ ਸਾਈਨ-ਇਨ ਸੀ, ਨਾ ਕਿ ਦਸਤਾਵੇਜ਼ੀ ਵਿਹਾਰ।

### ਕਦਮ 2. ਆਪਟੀਮਾਈਜ਼ਰ ਚਲਾਓ

ਸਭ ਤੋਂ ਸੌਖਾ ਰੂਪ ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕਰਤਾਵਾਂ ਨੂੰ ਸਿੱਧਾ ਦਿੰਦਾ ਹੈ। `builtin.task_adherence` ਜਾਂਚਦਾ ਹੈ
ਕਿ ਏਜੰਟ ਨੇ ਮੰਗੀ ਗਈ ਗੱਲ ਕੀਤੀ ਜਾਂ ਨਹੀਂ; `builtin.response_completeness` ਹਰ ਜਵਾਬ ਦੀ ਤੁਲਨਾ
ਕਤਾਰ ਦੇ `ground_truth`ਨਾਲ ਕਰਦਾ ਹੈ, ਜਿਸ ਨਾਲ ਬਹੁਤ ਸੰਖੇਪ ਬੇਸਲਾਈਨ ਸਾਹਮਣੇ ਆਉਂਦੀ ਹੈ।

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| ਫਲੈਗ | ਅਰਥ |
| --- | --- |
| `--dataset` | ਸਥਾਨਕ JSONL ਫ਼ਾਈਲ, ਜਾਂ ਰਜਿਸਟਰ ਕੀਤਾ ਡੇਟਾਸੈੱਟ ਇਸ ਤਰ੍ਹਾਂ `name:version`. |
| `--evaluator` | ਬਿਲਟ-ਇਨ ਜਾਂ ਕਸਟਮ ਮੁਲਾਂਕਣਕਰਤਾ। ਹੋਰ ਜੋੜਨ ਲਈ ਫਲੈਗ ਦੁਹਰਾਓ। |
| `--eval-model` | ਉਹ ਮਾਡਲ ਜੋ **ਸਕੋਰ ਕਰਦਾ ਹੈ** ਜਵਾਬਾਂ ਨੂੰ। |
| `--optimize-model` | ਉਹ ਮਾਡਲ ਜੋ **ਲਿਖਦਾ ਹੈ** ਉਮੀਦਵਾਰ (`gpt-5.1` ਇਸ ਕੋਰਸ ਵਿੱਚ). ਲਾਜ਼ਮੀ। |
| `--goal` | `improve_quality` (ਡਿਫਾਲਟ) ਜਾਂ `reduce_cost`. |
| `--max-candidates` | ਕਿੰਨੇ ਉਮੀਦਵਾਰ ਬਣਾਉਣੇ ਹਨ। Learn: 2 ਵਿੱਚ ਲਗਭਗ 5 ਤੋਂ 10 ਮਿੰਟ ਲੱਗਦੇ ਹਨ; ਡਿਫਾਲਟ 5 ਹੈ। |
| `--target-model` | ਸਰਵਿੰਗ ਮਾਡਲ ਵਜੋਂ ਖੋਜਣ ਲਈ ਹੋਰ ਤੈਨਾਤੀਆਂ। ਇਸਨੂੰ ਨਾਲ ਵਰਤੋ `--goal reduce_cost`. ਏਜੰਟ ਦੇ ਮੌਜੂਦਾ ਮਾਡਲ ਦੇ ਬਰਾਬਰ ਮਾਡਲ ਹਟਾ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ। |
| `--no-wait` | ਜਮ੍ਹਾਂ ਕਰੋ ਅਤੇ ਉਡੀਕਣ ਦੀ ਬਜਾਏ ਓਪਰੇਸ਼ਨ ID ਵਾਪਸ ਕਰੋ। |

> `azd` 1.40.2 ਵਿੱਚ `azure.ai.agents` 1.3.1 **ਪੁਰਾਣੇ ਏਜੰਟ ਨੂੰ ਰੱਦ ਕਰਦਾ ਹੈ `eval.yaml`**. ਜੇ ਤੁਹਾਡੇ
> ਪੁਰਾਣੇ ਨੋਟਾਂ ਵਿੱਚ ਇਸਦਾ ਜ਼ਿਕਰ ਹੈ, ਤਾਂ ਇਸ ਨਾਲ ਮੁਲਾਂਕਣ ਬਣਾਓ `azd ai eval init` (ਵੇਖੋ
> [ਮੁਲਾਂਕਣ ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕਰਤਾ ਬਣਾਓ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ਅਤੇ ਪਾਸ ਕਰੋ `--eval <name>`, ਜਾਂ ਵਰਤੋ `--config` ਆਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਬੇਨਤੀ ਫ਼ਾਈਲ ਨਾਲ।

### ਕਦਮ 3. ਰਨ 'ਤੇ ਨਜ਼ਰ ਰੱਖੋ

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

8 ਕੰਮਾਂ ਉੱਤੇ 2 ਉਮੀਦਵਾਰਾਂ ਲਈ ਇੱਕ ਰਨ ਵਿੱਚ ਲਗਭਗ 8 ਤੋਂ 16 ਮਿੰਟ ਲੱਗਦੇ ਹਨ। ਕੋਈ ਉਮੀਦਵਾਰ ਇਹ ਦਿਖਾ ਸਕਦਾ ਹੈ `-`
ਜੇ ਖੋਜ ਵੈਲੀਡੇਸ਼ਨ ਮੁਕੰਮਲ ਹੋਣ ਤੋਂ ਪਹਿਲਾਂ ਰੁਕ ਜਾਵੇ; ਫਿਰ ਵੀ ਰਨ ਸਫਲ ਹੁੰਦਾ ਹੈ।

### ਕਦਮ 4. ਉਮੀਦਵਾਰ ਦੀ ਸਮੀਖਿਆ ਕਰੋ

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### ਕਦਮ 5. ਜੇਤੂ ਲਾਗੂ ਕਰੋ, ਅੰਤਰ ਦੀ ਸਮੀਖਿਆ ਕਰੋ, ਮੁੜ ਤੈਨਾਤ ਕਰੋ

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` ਉਮੀਦਵਾਰ ਨੂੰ ਇੱਥੇ ਲਿਖਦਾ ਹੈ `.agent_configs/<candidate-id>/` ਅਤੇ `azd deploy` ਇਸਨੂੰ ਤੈਨਾਤ ਕਰਦਾ ਹੈ।
`azd ai agent optimize deploy --candidate <candidate-id>` API ਰਾਹੀਂ ਸਿੱਧਾ ਵਰਜਨ ਬਣਾਉਂਦਾ ਹੈ
ਤੁਹਾਡੀਆਂ ਫ਼ਾਈਲਾਂ ਨੂੰ ਛੂਹੇ ਬਿਨਾਂ। Learn ਸਿਫ਼ਾਰਸ਼ ਕਰਦਾ ਹੈ `apply` ਫਿਰ `deploy` ਤੇਜ਼ ਤੋਂ ਇਲਾਵਾ ਹਰ
ਟੈਸਟ ਲਈ, ਕਿਉਂਕਿ ਫਿਰ ਤਬਦੀਲੀ ਦੀ ਸਮੀਖਿਆ ਹੋ ਸਕਦੀ ਹੈ ਅਤੇ ਸਰੋਤ ਨਿਯੰਤਰਣ ਵਿੱਚ ਰਹਿੰਦੀ ਹੈ।

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### ਕਦਮ 6. ਬੇਸਲਾਈਨ ਅਤੇ ਅਨੁਕੂਲਿਤ ਵਰਜਨ ਦੀ ਤੁਲਨਾ ਕਰੋ

ਉਹੀ ਸਵਾਲ ਮੁੜ ਪੁੱਛੋ ਅਤੇ ਕਦਮ 1 ਨਾਲ ਤੁਲਨਾ ਕਰੋ।

### ਕਦਮ 7. ਰਨ ਪ੍ਰਬੰਧਿਤ ਕਰੋ

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` ਸਿਰਫ਼ ਉਦੋਂ ਕੰਮ ਕਰਦਾ ਹੈ ਜਦੋਂ ਜੌਬ ਕਤਾਰ ਵਿੱਚ ਹੋਵੇ ਜਾਂ ਜਾਰੀ ਹੋਵੇ। `download` ਉਮੀਦਵਾਰ ਦੀ ਫ਼ਾਈਲ ਪ੍ਰਾਪਤ ਕਰਦਾ ਹੈ ਜੋ
ਘੋਸ਼ਿਤ ਕਰਦਾ ਹੈ (ਉਦਾਹਰਨ ਲਈ ਟ੍ਰੇਸ-ਵਿਸ਼ਲੇਸ਼ਣ ਰਿਪੋਰਟ); ਰਾਹ ਪ੍ਰਾਪਤ ਕਰੋ
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. ਨਤੀਜੇ ਪੜ੍ਹੋ

ਵੈਲੀਡੇਸ਼ਨ ਤੋਂ ਅਸਲ ਰਨ (8 ਕੰਮ, 2 ਮੁਲਾਂਕਣਕਰਤਾ, `--max-candidates 2`, ਲਗਭਗ 16 ਮਿੰਟ):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

ਇਸਨੂੰ ਕਿਵੇਂ ਪੜ੍ਹਨਾ ਹੈ:

- ਸਕੋਰ 0.0 ਤੋਂ 1.0 ਤੱਕ ਦਾ ਸੰਯੁਕਤ ਮਾਪ ਹੈ। Learn 0.03 ਤੋਂ ਘੱਟ ਦੇ ਵਾਧੇ ਨੂੰ ਸ਼ੋਰ ਮੰਨਦਾ ਹੈ। ਇਹ ਵਾਧਾ
  (+0.28) ਵੱਡਾ ਹੈ, ਪਰ ਇਹ **8 ਕਾਰਜਾਂ 'ਤੇ**, ਇਸ ਲਈ ਇਸਨੂੰ ਸਬੂਤ ਨਹੀਂ, ਸਗੋਂ ਇੱਕ ਸੰਕੇਤ ਮੰਨੋ।
- **ਪ੍ਰਤੀ ਕਾਰਜ ਲਾਗਤ** ਮਹੱਤਵ ਰੱਖਦੀ ਹੈ। ਜੇਤੂ ਦੀ ਪ੍ਰਤੀ ਕਾਰਜ ਲਾਗਤ ਬੇਸਲਾਈਨ ਨਾਲੋਂ ਲਗਭਗ 2.7 ਗੁਣਾ ਵੱਧ ਹੈ।
- **ਤੈਨਾਤ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਡਿਫ਼ ਦੀ ਸਮੀਖਿਆ ਕਰੋ.** ਜੇਤੂ ਹਦਾਇਤਾਂ ਇੱਕ ਲਾਈਨ ਤੋਂ ਵਧ ਕੇ ਲਗਭਗ 66 ਲਾਈਨਾਂ ਦੀਆਂ ਹੋ ਗਈਆਂ
  ਅਤੇ ਡੇਟਾਸੈੱਟ ਤੋਂ ਲਏ ਨਾਂ ਅਤੇ ਜਵਾਬ ਵੀ ਸ਼ਾਮਲ ਕੀਤੇ। ਇਹ **ਤੁਹਾਡੇ ਟੈਸਟ ਸੈੱਟ ਲਈ ਓਵਰਫਿਟਿੰਗ ਹੈ**.
  ਲਾਗੂ ਕੀਤੇ ਏਜੰਟ ਨੂੰ ਉਹਨਾਂ ਕਾਰਜਾਂ 'ਤੇ ਦੁਬਾਰਾ ਪਰਖੋ ਜੋ ਆਪਟੀਮਾਈਜ਼ਰ ਨੇ ਕਦੇ ਨਹੀਂ ਵੇਖੇ (ਇੱਕ ਹੋਲਡ-ਆਉਟ ਫ਼ਾਈਲ, ਜਾਂ Lesson 3 ਦਾ
  ਮੁਲਾਂਕਣ) ਇਸਨੂੰ ਜਾਰੀ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ।
- ਜੇ ਹਰ ਉਮੀਦਵਾਰ ਦਾ ਸਕੋਰ ਬੇਸਲਾਈਨ ਤੋਂ ਘੱਟ ਹੈ, ਤਾਂ ਤੈਨਾਤ ਨਾ ਕਰੋ। ਇਹ ਇੱਕ ਜਾਇਜ਼ ਨਤੀਜਾ ਹੈ।
- ਜਦੋਂ ਬੇਸਲਾਈਨ ਦਾ ਸਕੋਰ ਪਹਿਲਾਂ ਹੀ 1.0 ਹੋਵੇ, ਤਾਂ ਕੰਮ ਜਲਦੀ ਰੁਕ ਜਾਂਦਾ ਹੈ ("ਸਾਰੇ ਉਮੀਦਵਾਰ ਪਹਿਲਾਂ ਹੀ ਹਾਸਲ ਕਰਦੇ ਹਨ
  ਸੰਪੂਰਨ ਸਕੋਰ"). ਦੋ ਪ੍ਰਮਾਣਿਕਤਾ ਰਨ ਨੇ ਇਹ ਦਿਖਾਇਆ: ਇੱਕ ਬੇਸਲਾਈਨ ਜੋ ਪਹਿਲਾਂ ਹੀ ਜੱਜ ਦੀਆਂ ਸ਼ਰਤਾਂ ਪੂਰੀਆਂ ਕਰਦੀ ਹੈ
  ਆਪਟੀਮਾਈਜ਼ਰ ਨੂੰ ਸੁਧਾਰਨ ਲਈ ਕੁਝ ਨਹੀਂ ਦਿੰਦੀ, ਇਸ ਲਈ ਡੇਟਾਸੈੱਟ ਨੂੰ ਔਖਾ ਬਣਾਓ ਜਾਂ ਆਪਟੀਮਾਈਜ਼ ਕਰਨਾ ਛੱਡ ਦਿਓ।

ਪ੍ਰਮਾਣਿਕਤਾ ਤੋਂ ਮਿਲੇ ਵਿਹਾਰਕ ਨਤੀਜੇ:

- `builtin.task_adherence` ਇਕੱਲੇ ਨੇ ਸੰਖੇਪ ਬੇਸਲਾਈਨ ਨੂੰ 1.0 ਸਕੋਰ ਦਿੱਤਾ, ਕਿਉਂਕਿ ਏਜੰਟ ਨੇ ਆਪਣੀ
  ਹਦਾਇਤ ਦੀ ਪਾਲਣਾ ਕੀਤੀ ਸੀ। ਜੋੜਨਾ `builtin.response_completeness` ਦੇ ਨਾਲ ਇੱਕ `ground_truth` ਪ੍ਰਤੀ ਕਤਾਰ ਨੇ ਹੀ
  ਕਮਜ਼ੋਰੀ ਸਾਹਮਣੇ ਲਿਆਂਦੀ। ਅਜਿਹੇ ਮੁਲਾਂਕਣਕਾਰ ਚੁਣੋ ਜੋ ਉਸ ਚੀਜ਼ ਨੂੰ ਮਾਪਣ ਜਿਸ ਵਿੱਚ ਤੁਸੀਂ ਸੁਧਾਰ ਚਾਹੁੰਦੇ ਹੋ।
- ਪ੍ਰਤੀ-ਕਾਰਜ ਡਾਊਨਲੋਡ ਕੀਤੇ ਨਤੀਜਿਆਂ ਵਿੱਚ ਜੱਜ ਦੇ ਤਰਕ ਨੇ ਕਾਰਜ-ਪੱਧਰੀ
  `criteria`ਦਾ ਹਵਾਲਾ ਨਹੀਂ ਦਿੱਤਾ, ਇਸ ਲਈ ਸਿਰਫ਼ ਉਹਨਾਂ 'ਤੇ ਭਰੋਸਾ ਨਾ ਕਰੋ; ਵਰਤੋ `ground_truth` ਅਤੇ ਮੁਲਾਂਕਣਕਾਰ।
- ਇੱਕ ਰਨ ਵਿੱਚ ਸਿਰਫ਼-ਟੂਲ ਵਾਲੇ ਉਮੀਦਵਾਰ ਦਾ ਸਕੋਰ ਬੇਸਲਾਈਨ ਤੋਂ ਘੱਟ ਸੀ। ਉਮੀਦਵਾਰਾਂ ਦਾ ਪ੍ਰਦਰਸ਼ਨ ਮਾੜਾ ਵੀ ਹੋ ਸਕਦਾ ਹੈ।
- `apply` ਲਿਖਦਾ ਹੈ `.agent_configs/<candidate>/`, ਇੱਕ `baseline_opt_<job>` ਬੈਕਅੱਪ ਫੋਲਡਰ, ਅਤੇ ਸੈੱਟ ਕਰਦਾ ਹੈ
  `OPTIMIZATION_CANDIDATE_ID` ਸੇਵਾ ਦੇ ਅਧੀਨ `env` ਵਿੱਚ `azure.yaml`, ਜਿਸ ਤਰੀਕੇ ਨਾਲ
  `load_config()` ਉਮੀਦਵਾਰ ਚੁਣਦਾ ਹੈ `azd deploy <service-name>`.
- CLI ਦੁਬਾਰਾ ਲਿਖਦਾ ਹੈ `metadata.yaml` ਕੁੰਜੀ ਦੀ ਵਰਤੋਂ ਕਰਕੇ `tool_file` (ਇਕਵਚਨ).
- `azd ai agent init` ਤੁਹਾਡੇ ਪ੍ਰੋਜੈਕਟ ਦਾ ਐਂਡਪੌਇੰਟ ਲਿਖਿਆ `azure.yaml`; ਉਸ ਫ਼ਾਈਲ ਨੂੰ ਸੋਰਸ ਕੰਟਰੋਲ ਤੋਂ ਬਾਹਰ ਰੱਖੋ।

---

## ਸਾਫ਼-ਸਫ਼ਾਈ

ਆਪਟੀਮਾਈਜ਼ਰ ਰਨ ਤੁਹਾਡੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਸਰੋਤ ਛੱਡ ਜਾਂਦੇ ਹਨ। ਕੰਮ ਪੂਰਾ ਹੋਣ 'ਤੇ ਉਹਨਾਂ ਨੂੰ ਮਿਟਾ ਦਿਓ:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

ਇਸਨੂੰ azd ਪ੍ਰੋਜੈਕਟ ਫੋਲਡਰ ਤੋਂ ਚਲਾਓ। `<service-name>` ਹੇਠਾਂ ਦਿੱਤੀ ਕੁੰਜੀ ਹੈ `services:` ਵਿੱਚ `azure.yaml`,
ਜੋ ਤੈਨਾਤ ਏਜੰਟ ਦੇ `name:`ਤੋਂ ਵੱਖਰਾ ਹੋ ਸਕਦਾ ਹੈ। azd ਅਜਿਹੇ ਏਜੰਟ ਨਾਂ ਨੂੰ ਰੱਦ ਕਰਦਾ ਹੈ ਜੋ
ਸੇਵਾ ਦਾ ਨਾਂ ਵੀ ਨਾ ਹੋਵੇ। ਰੱਖੋ `--force` ਏਜੰਟ ਨੂੰ ਸ਼ੁਰੂ ਕਰਨ ਤੋਂ ਬਾਅਦ: ਇਸ ਤੋਂ ਬਿਨਾਂ ਸੇਵਾ ਜਵਾਬ ਦੇ ਸਕਦੀ ਹੈ
HTTP 409, ਕਿਉਂਕਿ ਸੈਸ਼ਨ ਮਿਟਾਉਣ ਤੋਂ ਰੋਕਦੇ ਹਨ।

ਸਿਰਫ਼ ਏਜੰਟ ਹੀ ਨਹੀਂ ਬਣਾਇਆ ਜਾਂਦਾ। ਹਰ ਜੌਬ ਇੱਕ **ਮੁਲਾਂਕਣ**
(`agent_optimization_eval_...`)ਇੱਕ `opt-inline-...` **ਡੇਟਾਸੈੱਟ**, ਅਤੇ ਇੱਕ `eval-data-<timestamp>`
ਹਰ ਮੁਲਾਂਕਣ ਰਨ ਲਈ ਡੇਟਾਸੈੱਟ ਵੀ ਰਜਿਸਟਰ ਕਰਦੀ ਹੈ। ਇਸ ਪਾਠ ਦੀ ਪ੍ਰਮਾਣਿਕਤਾ ਵਿੱਚ, ਤਿੰਨ ਜੌਬਾਂ ਨੇ 3 ਮੁਲਾਂਕਣ ਅਤੇ
43 ਡੇਟਾਸੈੱਟ (40 ਮੁਲਾਂਕਣ ਰਨ)ਛੱਡੇ। ਮੁਲਾਂਕਣ ਕਮਾਂਡਾਂ `azure.ai.evaluations`
ਐਕਸਟੈਂਸ਼ਨ ਤੋਂ ਅਤੇ ਡੇਟਾਸੈੱਟ ਕਮਾਂਡਾਂ ਵੱਖਰੀ `azure.ai.dataset` ਐਕਸਟੈਂਸ਼ਨ ਤੋਂ ਆਉਂਦੀਆਂ ਹਨ। ਦੋਵੇਂ
**ਬੀਟਾ**, ਹਨ ਅਤੇ `microsoft.foundry` ਪੈਕੇਜ ਵਿੱਚ ਕੋਈ ਵੀ ਸ਼ਾਮਲ ਨਹੀਂ ਹੈ। ਇਹਨਾਂ ਨੂੰ ਇੰਸਟਾਲ ਕਰੋ, ਫਿਰ
azd ਪ੍ਰੋਜੈਕਟ ਫੋਲਡਰ ਵਿੱਚੋਂ ਬਚੇ ਹੋਏ ਸਰੋਤ ਮਿਟਾਓ:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

ਕਿਸੇ ਮੁਲਾਂਕਣ ਨੂੰ ਮਿਟਾਉਣ ਨਾਲ ਇਸ ਦੇ ਰਨ ਮਿਟ ਜਾਂਦੇ ਹਨ, ਪਰ ਇਸ ਦੇ ਡੇਟਾਸੈੱਟ ਨਹੀਂ; ਇਸ ਲਈ ਦੋਵੇਂ ਮਿਟਾਓ। `eval-data-`
ਪ੍ਰੀਫ਼ਿਕਸ ਉਹਨਾਂ ਡੇਟਾਸੈੱਟਾਂ ਲਈ ਵੀ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ ਜੋ ਹੋਰ `azd ai eval` ਵਰਕਫ਼ਲੋ ਪਿੱਛੇ ਛੱਡ ਜਾਂਦੇ ਹਨ, ਉਦਾਹਰਨ ਲਈ
[Lesson 13](../lesson-13-agent-cicd/README.md)ਵਿੱਚ। ਇਸ ਲਈ ਪ੍ਰੀਫ਼ਿਕਸ ਦੇ ਆਧਾਰ 'ਤੇ ਮਿਟਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਡੇਟਾਸੈੱਟ ਖੋਲ੍ਹੋ ਅਤੇ ਇਸ ਦੀਆਂ ਕਤਾਰਾਂ ਅਤੇ ਬਣਾਉਣ ਦਾ
ਸਮਾਂ ਜਾਂਚੋ। 1.3.1 ਵਿੱਚ ਕੋਈ `optimize delete` ਕਮਾਂਡ ਨਹੀਂ ਹੈ, ਇਸ ਲਈ ਜੌਬ
`optimize list` ਇਤਿਹਾਸ ਵਿੱਚ ਰਹਿੰਦੇ ਹਨ।

---

## ਸਮੱਸਿਆ-ਨਿਵਾਰਣ

| ਲੱਛਣ | ਸੰਭਾਵੀ ਕਾਰਨ | ਹੱਲ |
| --- | --- | --- |
| `optimize` HTTP 400 ਵਾਪਸ ਕਰਦਾ ਹੈ | ਪ੍ਰੀਵਿਊ ਲਈ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਮਨਜ਼ੂਰ ਨਹੀਂ ਹੈ | ਪਹੁੰਚ ਲਈ ਆਪਣੇ Microsoft ਸੰਪਰਕ ਨਾਲ ਗੱਲ ਕਰੋ (Learn). |
| `legacy optimization/eval configuration is not supported` | ਪੁਰਾਣਾ ਏਜੰਟ `eval.yaml` ਜਾਂ ਇੱਕ `--config` ਫ਼ਾਈਲ ਜਿਸ ਵਿੱਚ ਉੱਪਰਲੇ ਪੱਧਰ ਦੀ `agent` ਕੁੰਜੀ ਹੋਵੇ | ਫ਼ਲੈਗ ਵਰਤੋ, `--eval`ਜਾਂ ਮੌਜੂਦਾ ਆਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਬੇਨਤੀ ਫ਼ਾਈਲ ਵਰਤੋ। |
| `a dataset is required` / `at least one evaluator is required` | ਗੈਰ-ਮੌਜੂਦ `--dataset` ਜਾਂ `--evaluator` | ਦੋਵੇਂ ਪਾਸ ਕਰੋ। |
| `optimization_model ... required` | ਨਹੀਂ `--optimize-model` | ਤੈਨਾਤ ਕੀਤਾ ਹੋਇਆ `gpt-5.1` ਮਾਡਲ ਪਾਸ ਕਰੋ। |
| ਸ਼ੁਰੂਆਤ ਵੇਲੇ ਕੋਈ ਸੰਰਚਨਾ ਨਹੀਂ ਮਿਲੀ | `.agent_configs/baseline` ਤੈਨਾਤ ਨਹੀਂ ਹੈ | ਫੋਲਡਰ ਨੂੰ `main.py` ਦੇ ਨਾਲ ਰੱਖੋ ਅਤੇ `.agentignore`. |
| ਜੌਬ ਅਟਕੀ ਹੋਈ ਹੈ | ਸੇਵਾ ਦੀ ਸਮੱਸਿਆ | `azd ai agent optimize cancel <operation-id>` ਅਤੇ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ। |
| HTTP 429 | ਸਾਂਝੀ ਮਾਡਲ ਕੋਟਾ ਸੀਮਾ | ਉਡੀਕ ਕਰੋ ਅਤੇ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ; ਘੱਟ ਕਤਾਰਾਂ ਅਤੇ ਉਮੀਦਵਾਰ ਵਰਤੋ। |

---

## ਸਰੋਤ

- [ਏਜੰਟ ਆਪਟੀਮਾਈਜ਼ਰ ਕੀ ਹੈ?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [ਆਪਣੇ ਏਜੰਟ ਨੂੰ ਆਪਟੀਮਾਈਜ਼ੇਸ਼ਨ ਲਈ ਤਿਆਰ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [ਏਜੰਟ ਦੀਆਂ ਹਦਾਇਤਾਂ, ਹੁਨਰਾਂ, ਟੂਲਾਂ ਅਤੇ ਮਾਡਲਾਂ ਨੂੰ ਆਪਟੀਮਾਈਜ਼ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [ਇੱਕ ਮੁਲਾਂਕਣ ਡੇਟਾਸੈੱਟ ਅਤੇ ਮੁਲਾਂਕਣਕਾਰ ਬਣਾਓ](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [ਏਜੰਟ ਆਪਟੀਮਾਈਜ਼ਰ ਦੀ ਲਾਗਤ ਅਤੇ ਟੋਕਨ ਵਰਤੋਂ](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ: ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਨੂੰ ਆਪਟੀਮਾਈਜ਼ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## ਅਗਲੇ ਕਦਮ

- ਵਾਪਸ ਜਾਓ [Lesson 3: ਏਜੰਟ ਮੁਲਾਂਕਣ](../lesson-3-agent-evals/README.md) ਹੋਰ ਮਜ਼ਬੂਤ ਮੁਲਾਂਕਣਕਾਰ ਬਣਾਉਣ ਲਈ।
- ਅੱਗੇ ਵਧੋ [Lesson 12: ਉਤਪਾਦਨ ਨਿਗਰਾਨੀ](../lesson-12-production-monitoring/README.md) ਉਤਪਾਦਨ ਵਿੱਚ ਆਪਟੀਮਾਈਜ਼ ਕੀਤੇ ਏਜੰਟ 'ਤੇ ਨਜ਼ਰ ਰੱਖਣ ਲਈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->