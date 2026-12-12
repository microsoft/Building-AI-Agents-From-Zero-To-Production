# ਪਾਠ 8: ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ (ਪ੍ਰੀਵਿਊ)

ਵਿੱਚ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਤੁਸੀਂ ਇੱਕ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਤੈਨਾਤ ਕੀਤਾ ਸੀ ਅਤੇ Microsoft
Foundry ਨੇ ਇਸਨੂੰ ਤੁਹਾਡੇ ਲਈ ਚਲਾਇਆ ਸੀ। [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md) ਵਿੱਚ ਤੁਸੀਂ
ਇਸਨੂੰ ਨਿਯੰਤਰਿਤ ਕਰਨਾ ਸਿੱਖਿਆ ਸੀ। ਕਈ ਟੀਮਾਂ ਲਈ ਇੱਥੇ ਰੁਕਣਾ ਹੀ ਠੀਕ ਹੁੰਦਾ ਹੈ।

ਕੁਝ ਸੰਸਥਾਵਾਂ ਦੀ ਇੱਕ ਹੋਰ ਲੋੜ ਹੁੰਦੀ ਹੈ: **ਏਜੰਟ ਦੇ ਵਰਕਲੋਡ ਉਹਨਾਂ ਦੀ
Kubernetes ਸੀਮਾ ਦੇ ਅੰਦਰ ਚੱਲਣੇ ਚਾਹੀਦੇ ਹਨ ਜਿਸਨੂੰ ਉਹ ਪਹਿਲਾਂ ਹੀ ਚਲਾਉਂਦੇ ਹਨ**, ਆਪਣੇ ਨੈੱਟਵਰਕਿੰਗ, ਨੀਤੀਆਂ, ਨਿਗਰਾਨੀ ਅਤੇ
ਸਮਰੱਥਾ ਯੋਜਨਾਬੰਦੀ ਨਾਲ। Foundry ਦਾ **ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ** ਫੀਚਰ, ਜਿਸਨੂੰ
**ਆਪਣਾ AKS ਲਿਆਓ (BYO AKS)**, ਵੀ ਕਿਹਾ ਜਾਂਦਾ ਹੈ, ਇਸੇ ਸਥਿਤੀ ਲਈ ਬਣਾਇਆ ਗਿਆ ਹੈ। ਤੁਹਾਡਾ ਏਜੰਟ ਇੱਕ Azure
Kubernetes Service (AKS) ਕਲੱਸਟਰ ਉੱਤੇ ਚੱਲਦਾ ਹੈ ਜਿਸਦੇ ਮਾਲਕ ਤੁਸੀਂ ਹੋ, ਅਤੇ **Foundry Agent Service ਉਹ ਥਾਂ ਬਣੀ ਰਹਿੰਦੀ ਹੈ ਜਿੱਥੇ
ਤੁਸੀਂ ਇਸਨੂੰ ਤੈਨਾਤ, ਵਰਜਨ-ਨਿਯੰਤਰਿਤ ਅਤੇ ਚਲਾਉਂਦੇ ਹੋ**.

> **ਪ੍ਰੀਵਿਊ.** ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ **ਜਨਤਕ ਪ੍ਰੀਵਿਊ**. ਵਿੱਚ ਹੈ।
> [Microsoft Azure ਪ੍ਰੀਵਿਊਜ਼ ਲਈ ਪੂਰਕ ਵਰਤੋਂ ਦੀਆਂ ਸ਼ਰਤਾਂ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ਲਾਗੂ ਹੁੰਦੀਆਂ ਹਨ, ਫੀਚਰਾਂ ਦਾ ਸਮੂਹ ਬਦਲ ਸਕਦਾ ਹੈ, ਅਤੇ Microsoft ਦਾ ਆਪਣਾ ਨਮੂਨਾ *ਨਹੀਂ* ਇੱਕ
> ਉਤਪਾਦਨ-ਤਿਆਰ ਟੈਂਪਲੇਟ ਵਜੋਂ ਦਰਸਾਇਆ ਗਿਆ ਹੈ। ਇਸ ਲਈ ਪ੍ਰੀਵਿਊ ਲਈ ਸਮਰਥਿਤ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ ਖੇਤਰ ਵੀ ਲੋੜੀਂਦੇ ਹਨ। AKS ਨੋਡ, ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ, ਕੰਟੇਨਰ ਰਜਿਸਟਰੀ, ਸਟੋਰੇਜ ਅਤੇ ਟੈਲੀਮੈਟਰੀ ਸਭ
> Azure ਖਰਚੇ ਪੈਦਾ ਕਰਦੇ ਹਨ
> **।**.

> **ਇਸ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕੀ ਪਰਖਿਆ ਗਿਆ ਹੈ.** ਪ੍ਰੀਫਲਾਈਟ ਟੂਲ, ਨਮੂਨਾ ਏਜੰਟ,
> ਮੈਨੀਫੈਸਟ ਅਤੇ ਇਸ ਪਾਠ ਦੇ ਟੈਸਟਾਂ ਦੀ ਜਾਂਚ Azure ਖਾਤੇ ਤੋਂ ਬਿਨਾਂ ਔਫਲਾਈਨ CI ਜਾਂਚਾਂ ਰਾਹੀਂ ਕੀਤੀ ਜਾਂਦੀ ਹੈ।
> ਕੰਟੇਨਰ ਇਮੇਜ ਸਥਾਨਕ ਤੌਰ ਉੱਤੇ ਬਣਾਈ ਗਈ ਸੀ: `/readiness` ਨੇ HTTP 200 ਵਾਪਸ ਕੀਤਾ ਅਤੇ Docker ਹੈਲਥ
> ਜਾਂਚ ਪਾਸ ਹੋਈ। GitHub-ਹੋਸਟ ਕੀਤਾ ਵਰਕਫਲੋ ਹਾਲੇ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ ਹੈ।
> ਪ੍ਰੋਵੀਜ਼ਨਿੰਗ, ਤੈਨਾਤੀ ਅਤੇ ਕਲੱਸਟਰ-ਤਸਦੀਕ ਦੇ ਕਦਮ Microsoft Learn ਅਤੇ
> ਅਧਿਕਾਰਤ ਨਮੂਨੇ ਦੀ ਪਾਲਣਾ ਕਰਦੇ ਹਨ, ਪਰ ਇਸ ਕੋਰਸ ਨੇ **ਇਹਨਾਂ ਨੂੰ ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਨਹੀਂ ਚਲਾਇਆ**: ਕਿਉਂਕਿ ਇਹਨਾਂ ਲਈ ਪ੍ਰੀਵਿਊ-ਸਮਰਥਿਤ
> ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ ਬਿਲਯੋਗ AKS ਨੋਡ ਲੋੜੀਂਦੇ ਹਨ। ਖ਼ਾਸ ਤੌਰ ਉੱਤੇ, `gpt-5.1` ਨਾਲ ਤੈਨਾਤੀ
> `FoundryChatClient` ਇਸ ਕੋਰਸ ਦੀ ਚੋਣ ਹੈ; ਅਧਿਕਾਰਤ ਨਮੂਨਾ ਵਰਤਦਾ ਹੈ `gpt-oss-120b`। ਕਿਸੇ ਫੀਚਰ ਦੇ ਆਧਾਰ ਉੱਤੇ ਯੋਜਨਾ ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਮੌਜੂਦਾ ਸਥਿਤੀ ਲਈ
> [ਫੀਚਰ ਉਪਲਬਧਤਾ ਲੇਖ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ਦੇਖੋ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਤੈਅ ਕਰਨਾ ਕਿ ਏਜੰਟ ਨੂੰ **ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ** ਹੋਸਟ ਕਰਨਾ ਹੈ ਜਾਂ Foundry-ਪ੍ਰਬੰਧਿਤ ਹੋਸਟਿੰਗ ਉੱਤੇ।
- ਸਮਝਾਉਣਾ ਕਿ **ਕੌਣ ਕੀ ਚਲਾਉਂਦਾ ਹੈ** (Foundry, ਤੁਸੀਂ ਅਤੇ Azure) ਅਤੇ ਕਿਹੜੀਆਂ **ਪਛਾਣਾਂ** ਸ਼ਾਮਲ ਹੁੰਦੀਆਂ ਹਨ।
- ਉਹਨਾਂ ਪ੍ਰੀਵਿਊ **ਸੀਮਾਵਾਂ** ਦੀ ਸੂਚੀ ਦੇਣਾ ਜੋ ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਤੁਹਾਡੇ ਡਿਜ਼ਾਇਨ ਨੂੰ ਪ੍ਰਭਾਵਿਤ ਕਰਦੀਆਂ ਹਨ।
- **AKS ਕਲੱਸਟਰ ਨੂੰ** ਚਲਾਏ ਜਾ ਸਕਣ ਵਾਲੇ ਪ੍ਰੀਫਲਾਈਟ ਟੂਲ ਨਾਲ ਦਸਤਾਵੇਜ਼ੀ ਲੋੜਾਂ ਦੇ ਮੁਤਾਬਕ ਜਾਂਚਣਾ।
- ਇੱਕ `azure.yaml` ਪੜ੍ਹਨਾ ਜੋ Foundry ਪ੍ਰੋਜੈਕਟ ਨੂੰ ਕਲੱਸਟਰ ਨਾਲ ਜੋੜਦਾ ਹੈ ਅਤੇ **ਕੰਟੇਨਰ**
  ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਤੈਨਾਤ ਕਰਦਾ ਹੈ।
- ਏਜੰਟ ਤੈਨਾਤ ਕਰਨਾ, ਚਲਾਉਣਾ ਅਤੇ ਨਿਗਰਾਨੀ ਕਰਨੀ, ਅਤੇ ਜਾਣਨਾ ਕਿ ਕਿਹੜੇ ਹਿੱਸਿਆਂ ਦੀ ਨਿਗਰਾਨੀ ਤੁਹਾਨੂੰ ਖ਼ੁਦ ਕਰਨੀ ਪਵੇਗੀ।

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. ਪੂਰਾ ਕੀਤਾ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) (ਤੁਸੀਂ ਜਾਣਦੇ ਹੋ ਕਿ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਕੀ ਹੁੰਦਾ ਹੈ)
   ਅਤੇ ਪੜ੍ਹਿਆ ਹੈ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).
2. ਇੱਕ Azure ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ ਖੇਤਰ **ਜੋ BYO AKS ਪ੍ਰੀਵਿਊ ਲਈ ਸਮਰਥਿਤ ਹੋਣ**. Foundry ਨੂੰ ਆਪਣੀਆਂ
   ਸਹਾਇਕ ਪਛਾਣਾਂ ਅਤੇ ਭੂਮਿਕਾ ਅਸਾਈਨਮੈਂਟ ਬਣਾਉਣ ਦੇਣ ਲਈ, ਤੁਹਾਡੇ ਖਾਤੇ ਨੂੰ **Owner**, ਜਾਂ
   **Contributor** ਦੇ ਨਾਲ **Role Based Access Control Administrator**, ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਉੱਤੇ ਲੋੜੀਂਦਾ ਹੈ।
   ਇਸ ਦੀ ਬਜਾਏ ਕੋਈ ਪ੍ਰਸ਼ਾਸਕ ਇਹਨਾਂ ਨੂੰ ਪਹਿਲਾਂ ਹੀ ਪ੍ਰੋਵੀਜ਼ਨ ਕਰ ਸਕਦਾ ਹੈ; ਵੇਖੋ
   [ਸਰੋਤਾਂ ਨੂੰ ਹੱਥੀਂ ਤਿਆਰ ਕਰਨਾ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. ਇੱਕ `gpt-5.1` Global Standard ਡਿਪਲੌਇਮੈਂਟ ਅਤੇ AKS ਏਜੰਟ ਨੋਡ ਪੂਲ ਲਈ ਕੋਟਾ।
4. ਸਥਾਨਕ ਟੂਲ: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ ਸੰਸਕਰਣ**, Python 3.13,
   `kubectl` ਅਤੇ Azure `kubelogin`.
5. ਉਹ ਐਕਸਟੈਂਸ਼ਨਾਂ ਜੋ ਪ੍ਰੀਵਿਊ ਵਰਤਦਾ ਹੈ:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ਇਸ ਪਾਠ ਦੇ ਔਫਲਾਈਨ ਹਿੱਸਿਆਂ ਲਈ (ਪ੍ਰੀਫਲਾਈਟ ਟੂਲ ਅਤੇ ਟੈਸਟ) ਤੁਹਾਨੂੰ ਸਿਰਫ਼ ਕੋਰਸ ਦੀਆਂ
ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ ਡਿਪੈਂਡੈਂਸੀਆਂ ਚਾਹੀਦੀਆਂ ਹਨ (`python -m pip install -r requirements.txt`).

---

## 1. ਏਜੰਟ ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਕਿਉਂ ਹੋਸਟ ਕਰਨੇ?

ਇਸਨੂੰ ਇਹ ਚੁਣਨ ਵਾਂਗ ਸਮਝੋ ਕਿ **ਕੰਪਿਊਟ ਕਿੱਥੇ ਰਹਿੰਦਾ ਹੈ**. ਏਜੰਟ ਕੋਡ, Responses ਪ੍ਰੋਟੋਕੋਲ ਅਤੇ
ਏਜੰਟ ਨੂੰ ਕਾਲ ਕਰਨ ਦਾ ਤਰੀਕਾ ਉਹੀ ਰਹਿੰਦਾ ਹੈ। ਸਿਰਫ਼ ਹੇਠਾਂ ਦੀਆਂ ਮਸ਼ੀਨਾਂ ਦਾ ਮਾਲਕ ਬਦਲਦਾ ਹੈ।

| ਚੁਣੋ... | ਕਦੋਂ |
|---|---|
| **Foundry-ਪ੍ਰਬੰਧਿਤ ਹੋਸਟਿੰਗ** (ਪਾਠ 4 ਅਤੇ 5) | ਤੁਸੀਂ ਘੱਟ ਤੋਂ ਘੱਟ ਪ੍ਰਚਾਲਕੀ ਕੰਮ ਚਾਹੁੰਦੇ ਹੋ। Microsoft ਹੋਸਟਿੰਗ ਬੁਨਿਆਦੀ ਢਾਂਚਾ ਚਲਾਉਂਦਾ ਹੈ। ਇਹ ਡਿਫ਼ਾਲਟ ਹੈ ਅਤੇ ਇਸ ਵਿੱਚ ਸਭ ਤੋਂ ਵੱਧ ਫੀਚਰ ਹਨ। |
| **ਤੁਹਾਡਾ ਆਪਣਾ AKS ਕਲੱਸਟਰ** (ਇਹ ਪਾਠ) | ਨੀਤੀ ਅਨੁਸਾਰ ਵਰਕਲੋਡ ਤੁਹਾਡੀ Kubernetes ਸੀਮਾ ਅੰਦਰ ਚੱਲਣੇ ਲਾਜ਼ਮੀ ਹਨ; ਤੁਹਾਡੇ ਕੋਲ ਪਹਿਲਾਂ ਹੀ AKS ਗਵਰਨੈਂਸ, ਨੈੱਟਵਰਕਿੰਗ, ਨਿਗਰਾਨੀ ਅਤੇ ਸਮਰੱਥਾ ਸੰਬੰਧੀ ਅਮਲ ਹਨ; ਜਾਂ ਤੁਹਾਨੂੰ ਏਜੰਟ ਕੰਪਿਊਟ ਲਈ ਗਾਹਕ-ਪ੍ਰਬੰਧਿਤ ਨੈੱਟਵਰਕਿੰਗ, ਪਛਾਣਾਂ, ਸਟੋਰੇਜ ਅਤੇ ਰਜਿਸਟਰੀ ਦੀ ਲੋੜ ਹੈ। |

ਜ਼ਿੰਮੇਵਾਰੀ **ਸਾਂਝੀ**:

| Microsoft ਪ੍ਰਬੰਧਿਤ ਕਰਦਾ ਹੈ | ਤੁਸੀਂ ਪ੍ਰਬੰਧਿਤ ਕਰਦੇ ਹੋ |
|---|---|
| Foundry Agent Service ਅਤੇ ਇਸਦੇ API | AKS ਕਲੱਸਟਰ, ਨੋਡ ਪੂਲ, Kubernetes ਵਰਜਨ ਅਤੇ ਨੋਡ ਇਮੇਜ |
| ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਵਿੱਚ ਸਥਾਪਤ Foundry ਕੰਪੋਨੈਂਟਾਂ ਨੂੰ ਤੈਨਾਤ ਕਰਨਾ ਅਤੇ ਅੱਪਡੇਟ ਕਰਨਾ | ਵਰਚੁਅਲ ਨੈੱਟਵਰਕ, DNS, ਰੂਟ, ਫਾਇਰਵਾਲ ਅਤੇ ਪ੍ਰਾਈਵੇਟ ਐਂਡਪੌਇੰਟ |
| ਏਜੰਟ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ ਅਤੇ ਪ੍ਰਮਾਣਿਤ ਇਨਵੋਕੇਸ਼ਨ ਰੂਟਿੰਗ | ਪ੍ਰਬੰਧਿਤ ਪਛਾਣਾਂ, ਭੂਮਿਕਾ ਅਸਾਈਨਮੈਂਟ, ਸਟੋਰੇਜ ਅਤੇ Azure Container Registry |
| Foundry ਸੇਵਾ ਦੀ ਸਿਹਤ | ਏਜੰਟ ਕੋਡ, ਕੰਟੇਨਰ ਇਮੇਜ, ਕਲੱਸਟਰ ਸਮਰੱਥਾ ਅਤੇ ਤੁਹਾਡੀ ਆਪਣੀ ਨਿਗਰਾਨੀ |

> **ਮੁੱਖ ਗੱਲ:** BYO AKS **ਪ੍ਰਚਾਲਨ** ਤੁਹਾਡੇ ਹਵਾਲੇ ਕਰਦਾ ਹੈ। ਜੇ ਤੁਹਾਡੀ ਟੀਮ ਵਿੱਚ ਕੋਈ ਵੀ ਨੋਡ
> ਇਮੇਜਾਂ ਨੂੰ ਪੈਚ ਕਰਨ ਅਤੇ ਨੋਡ ਪੂਲਾਂ ਦਾ ਆਕਾਰ ਤੈਅ ਕਰਨ ਲਈ ਤਿਆਰ ਨਹੀਂ, ਤਾਂ Foundry-ਪ੍ਰਬੰਧਿਤ ਹੋਸਟਿੰਗ ਵਰਤੋ।

---

## 2. ਇਹ ਕਿਵੇਂ ਕੰਮ ਕਰਦਾ ਹੈ

Foundry ਹੀ ਰਹਿੰਦਾ ਹੈ **ਸੇਵਾ ਦਾ ਪ੍ਰਵੇਸ਼ ਬਿੰਦੂ**. ਏਜੰਟ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਦੇ ਇੱਕ
ਸਮਰਪਿਤ, ਸੈਂਡਬਾਕਸ ਕੀਤੇ ਨੋਡ ਪੂਲ ਵਿੱਚ Kubernetes ਵਰਕਲੋਡ ਵਜੋਂ ਚੱਲਦਾ ਹੈ। Foundry ਵੱਲੋਂ ਸਥਾਪਤ ਕੀਤੇ ਕੰਪੋਨੈਂਟ (ਇੱਕ AKS ਐਕਸਟੈਂਸ਼ਨ)
ਏਜੰਟ ਡਿਪਲੌਇਮੈਂਟਾਂ ਨੂੰ Kubernetes ਸਰੋਤਾਂ ਵਿੱਚ ਬਦਲਦੇ ਹਨ ਅਤੇ ਉਹਨਾਂ ਤੱਕ ਬੇਨਤੀਆਂ ਰੂਟ ਕਰਦੇ ਹਨ।

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

ਪੰਜ ਪਛਾਣਾਂ ਜ਼ਿੰਮੇਵਾਰੀਆਂ ਨੂੰ ਵੱਖ ਰੱਖਦੀਆਂ ਹਨ। ਇਹ ਸਮਝਣਾ ਕਿ ਕਿਹੜੀ ਕਿਹੜੀ ਹੈ, ਕਈ ਘੰਟਿਆਂ ਦੀ
ਡੀਬੱਗਿੰਗ ਬਚਾਉਂਦਾ ਹੈ:

| ਪਛਾਣ | ਉਦੇਸ਼ |
|---|---|
| **ਤੁਸੀਂ (ਆਪਰੇਟਰ)** | ਹੋਸਟਿੰਗ ਕਨਫਿਗਰੇਸ਼ਨ ਬਣਾਉਂਦੇ ਅਤੇ ਏਜੰਟ ਤੈਨਾਤ ਕਰਦੇ ਹੋ। ਚੱਲ ਰਹੇ ਏਜੰਟ ਵੱਲੋਂ ਵਰਤੀ ਨਹੀਂ ਜਾਂਦੀ। |
| **ਹੋਸਟਿੰਗ ਦੀ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ** | Foundry ਇਸਦੀ ਵਰਤੋਂ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਵਿੱਚ Foundry ਕੰਪੋਨੈਂਟ ਸਥਾਪਤ ਕਰਨ ਅਤੇ ਉਹਨਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਨ ਲਈ ਕਰਦਾ ਹੈ। |
| **ਵਰਕਲੋਡ ਦੀ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ** | ਏਜੰਟ ਵਰਕਲੋਡ ਸੈਸ਼ਨ ਸਨੈਪਸ਼ਾਟ ਸਟੋਰੇਜ ਤੱਕ ਪਹੁੰਚਣ ਲਈ ਇਸਦੀ ਵਰਤੋਂ ਕਰਦੇ ਹਨ। |
| **AKS kubelet ਪਛਾਣ** | ਜਦੋਂ ਨੋਡ ਤੁਹਾਡੀ ਏਜੰਟ ਇਮੇਜ ਨੂੰ Azure Container Registry ਤੋਂ ਖਿੱਚਦਾ ਹੈ ਤਾਂ ਪ੍ਰਮਾਣਿਕਤਾ ਕਰਦੀ ਹੈ। ਏਜੰਟ ਕੰਟੇਨਰ ਆਪਣੀ ਇਮੇਜ ਖ਼ੁਦ ਨਹੀਂ ਖਿੱਚਦਾ। |
| **ਏਜੰਟ ਇੰਸਟੈਂਸ ਪਛਾਣ** | ਤੈਨਾਤ ਕੀਤੇ ਏਜੰਟ ਦੀ ਆਪਣੀ ਪਛਾਣ। ਇਸਨੂੰ ਤੁਹਾਡੇ **ਮਾਡਲ**. |

ਏਜੰਟ ਸੈਸ਼ਨਾਂ ਨੂੰ ਹਰ ਸੈਸ਼ਨ ਦੀ ਹੋਮ ਡਾਇਰੈਕਟਰੀ ਨੂੰ ਆਰਕਾਈਵ ਕਰਕੇ ਮੁਅੱਤਲ ਅਤੇ ਮੁੜ ਸ਼ੁਰੂ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਜਿਸ ਲਈ
ਸਟੋਰੇਜ ਖਾਤਾ **ਤੁਹਾਡੀ ਮਲਕੀਅਤ ਦਾ**. ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ। Microsoft ਇਸਦੀ ਸਮੱਗਰੀ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਦਾ ਹੈ; ਇਸਨੂੰ ਬਦਲਿਆ ਜਾਂ ਮਿਟਾਇਆ ਜਾ ਸਕਦਾ ਹੈ
ਬਿਨਾਂ ਕਿਸੇ ਸੂਚਨਾ ਦੇ। ਇਸਨੂੰ ਪਲੇਟਫਾਰਮ ਦੀ ਸਥਿਤੀ ਸਮਝੋ, ਆਪਣਾ ਡਾਟਾ ਰੱਖਣ ਦੀ ਥਾਂ ਨਹੀਂ।

ਪੂਰਾ [ਆਰਕੀਟੈਕਚਰ ਲੇਖ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
ਨੈੱਟਵਰਕ ਪ੍ਰਵਾਹਾਂ, ਅੰਦਰੂਨੀ TLS ਅਤੇ ਸਰਟੀਫਿਕੇਟ ਪ੍ਰਬੰਧਨ ਲਈ ਪੜ੍ਹੋ।

---

## 3. ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਸੀਮਾਵਾਂ ਜਾਂਚੋ

ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਦੇ ਕਈ ਫੀਚਰ ਦੋਵਾਂ ਹੋਸਟਿੰਗ ਵਿਕਲਪਾਂ ਵਿੱਚ ਇੱਕੋ ਜਿਹੇ ਕੰਮ ਕਰਦੇ ਹਨ, ਪਰ ਸਾਰੇ ਨਹੀਂ। ਇਹਨਾਂ
ਫ਼ਰਕਾਂ ਨੂੰ ਧਿਆਨ ਵਿੱਚ ਰੱਖ ਕੇ ਯੋਜਨਾ ਬਣਾਓ (ਦਸੰਬਰ 2026 ਦੇ ਪ੍ਰੀਵਿਊ ਅਨੁਸਾਰ ਸਥਿਤੀ; ਹਮੇਸ਼ਾ
[ਫੀਚਰ ਉਪਲਬਧਤਾ ਲੇਖ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ਪ੍ਰੀਵਿਊ ਵਿੱਚ ਸਮਰਥਿਤ ਨਹੀਂ:**

- **ਸਰੋਤ ਕੋਡ ਤੋਂ ਤੈਨਾਤ ਕਰਨਾ.** ਪਾਠ 4 ਦਾ `azure.yaml` ਵਰਤਦਾ ਹੈ `codeConfiguration`। AKS ਉੱਤੇ ਤੁਹਾਨੂੰ
  ਇੱਕ **ਕੰਟੇਨਰ ਇਮੇਜ** ਦੇਣੀ ਲਾਜ਼ਮੀ ਹੈ; ਇਸੇ ਲਈ ਇਸ ਪਾਠ ਦਾ ਆਪਣਾ
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot ਅਤੇ Teams ਵਿੱਚ ਸਿੱਧਾ ਪ੍ਰਕਾਸ਼ਨ।
- ਸੈਸ਼ਨ ਕੰਪਿਊਟ ਕਮਾਂਡਾਂ ਅਤੇ ਸਾਹਮਣੇ ਕੀਤੇ ਸੈਸ਼ਨ ਪੋਰਟ।
- Azure Policy ਗਵਰਨੈਂਸ—ਈਗ੍ਰੈੱਸ, ਸ਼ੁਰੂਆਤੀ ਮੈਮੋਰੀ ਸਨੈਪਸ਼ਾਟ ਅਤੇ ਪ੍ਰਾਈਵੇਟ ਸਕਿੱਲ ਕੈਟਾਲਾਗ ਲਈ।
- ਇਹ **Microsoft Copilot ਹਾਰਨੈੱਸ**. ਪ੍ਰੌਂਪਟ ਏਜੰਟਾਂ ਲਈ ਰਨਟਾਈਮ ਹੈ (ਵੇਖੋ
  [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ), ਇਸ ਲਈ ਇਹ ਇੱਥੇ ਲਾਗੂ ਨਹੀਂ ਹੁੰਦਾ।

**ਉਪਲਬਧ, ਪਰ ਕੁਝ ਫ਼ਰਕਾਂ ਨਾਲ:**

- ਇਕੱਠੇ ਚੱਲ ਰਹੇ ਸੈਸ਼ਨ ਨਿਰਭਰ ਕਰਦੇ ਹਨ **ਤੁਹਾਡੇ ਨੋਡ-ਪੂਲ ਦੀ ਸਮਰੱਥਾ ਉੱਤੇ**, ਕਿਸੇ ਨਿਸ਼ਚਿਤ ਪਲੇਟਫਾਰਮ ਸੀਮਾ ਉੱਤੇ ਨਹੀਂ।
- ਨੈੱਟਵਰਕ ਈਗ੍ਰੈੱਸ ਨੀਤੀ ਉਪਲਬਧ ਹੈ, ਪਰ ਸੀਕ੍ਰੇਟ-ਅਧਾਰਿਤ ਹੈਡਰਾਂ ਲਈ ਨਹੀਂ।
- Terraform ਇਸ ਤਰ੍ਹਾਂ ਕੰਮ ਕਰਦਾ ਹੈ **ਸਟੈਂਡਅਲੋਨ** Terraform ਵਜੋਂ, ਪਰ ਇਸ ਰਾਹੀਂ ਨਹੀਂ `azd`.
- ਤੀਜੀ-ਧਿਰ ਦੀਆਂ ਰਜਿਸਟਰੀਆਂ (JFrog, Harbor) ਇੱਕ Kubernetes ਕ੍ਰੈਡੈਂਸ਼ਲ ਪ੍ਰੋਵਾਈਡਰ ਰਾਹੀਂ ਕੰਮ ਕਰਦੀਆਂ ਹਨ ਜਿਸਨੂੰ ਤੁਸੀਂ
  ਨੋਡਾਂ ਉੱਤੇ ਸਥਾਪਤ ਕਰਦੇ ਹੋ।

**ਜਾਣੀ-ਪਛਾਣੀ ਸਮੱਸਿਆ:** Japan West, Poland Central, Switzerland West, UK West ਅਤੇ West Central US ਵਿੱਚ,
Foundry ਤੋਂ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਤੱਕ ਟ੍ਰੈਫ਼ਿਕ **ਜਨਤਕ** ਨੈੱਟਵਰਕ ਦੀ ਵਰਤੋਂ ਕਰਦਾ ਹੈ, ਭਾਵੇਂ ਕਸਟਮ ਵਰਚੁਅਲ
ਨੈੱਟਵਰਕ ਹੋਵੇ।

---

## 4. ਕਦਮ 1: ਆਪਣਾ ਕਲੱਸਟਰ ਜਾਂਚੋ

ਜੋ ਕਲੱਸਟਰ ਲਗਭਗ ਠੀਕ ਹੋਵੇ, ਉਹ ਅਖ਼ੀਰ ਵਿੱਚ ਹੌਲੀ-ਹੌਲੀ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ। ਪ੍ਰੀਵਿਊ ਲਈ ਖ਼ਾਸ ਸੈਟਿੰਗਾਂ ਲਾਜ਼ਮੀ ਹਨ, ਇਸ ਲਈ
ਪਹਿਲਾਂ ਉਹਨਾਂ ਦੀ ਜਾਂਚ ਕਰੋ। ਇਸ ਪਾਠ ਵਿੱਚ ਸ਼ਾਮਲ ਹੈ [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), ਇੱਕ ਛੋਟਾ ਟੂਲ ਜੋ
ਦਾ ਆਉਟਪੁੱਟ ਪੜ੍ਹਦਾ ਹੈ `az aks show` ਅਤੇ ਹਰ ਦਸਤਾਵੇਜ਼ੀ ਲੋੜ ਨੂੰ ਇਸ ਤਰ੍ਹਾਂ ਦਰਸਾਉਂਦਾ ਹੈ **PASS**, **FAIL**
ਜਾਂ **WARN**.

| ਖੇਤਰ | ਲੋੜ |
|---|---|
| ਕਲੱਸਟਰ | AKS **Standard** (Automatic ਨਹੀਂ)Kubernetes **1.31 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ ਸੰਸਕਰਣ**, ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ (ਸਰਵਿਸ ਪ੍ਰਿੰਸੀਪਲ ਨਹੀਂ) |
| ਨੈੱਟਵਰਕਿੰਗ | **Azure CNI Overlay** ਜਾਂ **Azure CNI Pod Subnet**, ਨਾਲ **ਨੈੱਟਵਰਕ ਨੀਤੀ** ਸਮਰਥਿਤ (kubenet ਅਤੇ Azure CNI Node Subnet ਫੇਲ੍ਹ ਹੁੰਦੇ ਹਨ) |
| ਪਛਾਣ | **OIDC issuer** ਅਤੇ **Workload Identity** ਸਮਰਥਿਤ |
| ਏਜੰਟ ਪੂਲ | ਇੱਕ ਸਮਰਪਿਤ **User** ਪੂਲ, ਜੋ **Azure Linux** ਉੱਤੇ ਹੋਵੇ **`KataVmIsolation`**, ਘੱਟੋ-ਘੱਟ ਇੱਕ ਨੋਡ, ਨੋਡ ਇਮੇਜ `AKSAzureLinux-V3katagen2-202608.14.0` ਜਾਂ ਇਸ ਤੋਂ ਨਵੀਂ, ਅਤੇ ਲੇਬਲ `agents.ai.azure.com/sandbox-node=true` |
| ਸਥਿਤੀ | ਕਲੱਸਟਰ **ਅਤੇ** ਏਜੰਟ ਪੂਲ ਦੋਵਾਂ ਦੀ ਰਿਪੋਰਟ `Succeeded` |
| ਖੇਤਰ | ਕਲੱਸਟਰ **ਉਸੇ ਖੇਤਰ** ਵਿੱਚ ਹੋਵੇ ਜਿਸ ਵਿੱਚ Foundry ਖਾਤਾ ਹੈ, ਅਤੇ ਉਸੇ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ |

ਇਸਨੂੰ ਆਪਣੇ ਕਲੱਸਟਰ ਉੱਤੇ ਚਲਾਓ (ਸਿਰਫ਼ ਪੜ੍ਹਨ ਲਈ; ਇਹ ਕੇਵਲ `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ਜਾਂ ਇਸਨੂੰ ਸੰਭਾਲੇ ਹੋਏ ਆਉਟਪੁੱਟ ਉੱਤੇ ਚਲਾਓ, ਬਿਨਾਂ ਕਿਸੇ Azure ਪਹੁੰਚ ਦੇ:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

ਇੱਥੇ ਕੁਝ ਗ਼ਲਤੀਆਂ ਵਾਲੇ ਕਲੱਸਟਰ ਦੀ ਮਿਸਾਲ ਹੈ (ਇਹ ਇੱਕ ਕਾਲਪਨਿਕ ਉਦਾਹਰਨ ਹੈ):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

ਐਗਜ਼ਿਟ ਕੋਡ `0` ਜਦੋਂ ਕੋਈ ਚੀਜ਼ ਫੇਲ੍ਹ ਨਹੀਂ ਹੁੰਦੀ, `1` ਜਦੋਂ ਕੋਈ ਲੋੜ ਫੇਲ੍ਹ ਹੁੰਦੀ ਹੈ ਅਤੇ `2` ਜਦੋਂ ਕਲੱਸਟਰ
ਪੜ੍ਹਿਆ ਨਹੀਂ ਜਾ ਸਕਦਾ, ਤਾਂ ਜੋ ਤੁਸੀਂ ਇਸਨੂੰ ਪਾਈਪਲਾਈਨ ਵਿੱਚ ਵਰਤ ਸਕੋ। ਇਹ ਕਦੇ ਵੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਜਾਂ ਸਰੋਤ ID ਨਹੀਂ ਛਾਪਦਾ।

> **ਪਾਸ ਨਤੀਜਾ ਲਾਜ਼ਮੀ ਹੈ, ਪਰ ਕਾਫ਼ੀ ਨਹੀਂ.** ਇਹ ਟੂਲ ਨੈੱਟਵਰਕਿੰਗ ਅਤੇ
> ਫਾਇਰਵਾਲ ਨਿਯਮਾਂ, ਅਧਿਕਾਰਾਂ, ਕੋਟੇ ਜਾਂ ਪ੍ਰੀਵਿਊ ਸਮਰਥਨ ਦੀ ਜਾਂਚ ਨਹੀਂ ਕਰਦਾ।

ਅਨੁਕੂਲ ਕਲੱਸਟਰ ਨਹੀਂ ਹੈ? ਅਧਿਕਾਰਤ ਨਮੂਨਾ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ਇੱਕ `provision_aks` ਸਕ੍ਰਿਪਟ ਸ਼ਾਮਲ ਹੈ ਜੋ ਕਲੱਸਟਰ ਬਣਾਉਂਦੀ ਹੈ (Azure CNI Overlay, OIDC, Workload Identity
ਅਤੇ Kata ਸੈਂਡਬਾਕਸ ਪੂਲ)। ਇਸਨੂੰ ਪਹਿਲਾਂ `-Apply` ਤੋਂ ਬਿਨਾਂ ਚਲਾਓ ਤਾਂ ਜੋ ਯੋਜਨਾ ਦੀ ਸਮੀਖਿਆ ਕਰ ਸਕੋ, ਫਿਰ ਚਲਾਓ
ਨਤੀਜੇ ਉੱਤੇ ਪ੍ਰੀਫਲਾਈਟ।

---

## 5. ਕਦਮ 2: ਨੈੱਟਵਰਕਿੰਗ ਅਤੇ ਅਧਿਕਾਰਾਂ ਦੀ ਯੋਜਨਾ ਬਣਾਓ

Foundry ਨੂੰ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਤੱਕ ਪਹੁੰਚਣਾ ਲਾਜ਼ਮੀ ਹੈ ਅਤੇ ਤੁਹਾਡੇ ਏਜੰਟਾਂ ਨੂੰ ਆਪਣੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਤੱਕ ਪਹੁੰਚਣਾ ਲਾਜ਼ਮੀ ਹੈ। ਇਹਨਾਂ
[ਨੈੱਟਵਰਕ ਅਤੇ ਫਾਇਰਵਾਲ ਨਿਯਮਾਂ](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ਉੱਤੇ ਕੰਮ ਕਰੋ** ਪ੍ਰੋਵੀਜ਼ਨ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ। ਸਭ ਤੋਂ ਵੱਧ ਮਹੱਤਵ ਰੱਖਣ ਵਾਲੀਆਂ ਗੱਲਾਂ:

- **ਅੰਦਰ ਵੱਲ ਆਉਣ ਵਾਲਾ ਟ੍ਰੈਫ਼ਿਕ.** Foundry ਕਲੱਸਟਰ ਵਿੱਚਲੀ `foundry-router` ਸੇਵਾ ਤੱਕ ਪਹੁੰਚਦਾ ਹੈ। ਪ੍ਰਾਈਵੇਟ
  ਨੈੱਟਵਰਕਿੰਗ ਵਿੱਚ, Foundry delegated subnet ਤੋਂ TCP 443 ਦੀ ਇਜਾਜ਼ਤ ਦਿਓ (ਇੱਕ `/27` ਜਾਂ ਇਸ ਤੋਂ ਵੱਡਾ ਸਬਨੈੱਟ
  ਜੋ `Microsoft.App/environments`) ਇਸਦੇ ਅੰਦਰੂਨੀ ਲੋਡ ਬੈਲੈਂਸਰ ਨੂੰ ਸੌਂਪਿਆ ਗਿਆ ਹੋਵੇ। ਜੇ ਤੁਹਾਡਾ Foundry
  ਖਾਤਾ ਪ੍ਰਾਈਵੇਟ ਵਰਚੁਅਲ ਨੈੱਟਵਰਕ ਇੰਜੈਕਸ਼ਨ ਨਹੀਂ ਵਰਤਦਾ (ਅਤੇ ਹੇਠਾਂ ਦਿੱਤੇ ਜਾਣੀ-ਪਛਾਣੀ ਸਮੱਸਿਆ ਵਾਲੇ ਖੇਤਰਾਂ ਵਿੱਚ ਹੈ),
  ਤਾਂ Foundry **ਜਨਤਕ** ਲੋਡ ਬੈਲੈਂਸਰ ਵਰਤਦਾ ਹੈ: ਇਸਦੇ IP ਤੱਕ TCP 443 ਦੀ ਇਜਾਜ਼ਤ
  `AzureMachineLearning` ਸਰਵਿਸ ਟੈਗ (`AzureCloud` East US 2 ਅਤੇ Sweden Central ਵਿੱਚ)ਤੋਂ ਦਿਓ, ਅਤੇ ਇਸਦੇ ਸਾਹਮਣੇ TLS ਖਤਮ ਕਰਨ ਵਾਲਾ
  ਪ੍ਰੌਕਸੀ ਜਾਂ ਵੈੱਬ ਐਪਲੀਕੇਸ਼ਨ ਫਾਇਰਵਾਲ ਨਾ ਲਗਾਓ।
- **ਬਾਹਰ ਵੱਲ ਜਾਣ ਵਾਲਾ ਟ੍ਰੈਫ਼ਿਕ.** AKS ਐਕਸਟੈਂਸ਼ਨ, Microsoft Container Registry, Microsoft Entra ID,
  ਤੁਹਾਡੀ ਰਜਿਸਟਰੀ, ਸੈਸ਼ਨ ਸਨੈਪਸ਼ਾਟ ਸਟੋਰੇਜ, ਟੈਲੀਮੈਟਰੀ ਅਤੇ ਤੁਹਾਡੇ Foundry ਐਂਡਪੌਇੰਟਾਂ ਤੱਕ ਪਹੁੰਚ ਦਿਓ।
  AKS ਕੰਟਰੋਲ ਪਲੇਨ, Microsoft Container Registry ਜਾਂ Entra ਸਾਈਨ-ਇਨ ਉੱਤੇ TLS ਜਾਂਚ ਨਾ ਲਗਾਓ।
- **ਇਹਨਾਂ ਐਂਡਪੌਇੰਟਾਂ ਨੂੰ ਰੋਕਣ ਨਾਲ ਪ੍ਰੋਵੀਜ਼ਨਿੰਗ ਜਾਂ ਐਕਸਟੈਂਸ਼ਨ ਅੱਪਡੇਟਾਂ ਦਾ ਸਮਾਂ ਮੁੱਕ ਸਕਦਾ ਹੈ**, ਇਸ ਲਈ ਇੱਕ
  ਰੁਕਿਆ ਹੋਇਆ `azd provision` ਅਕਸਰ ਫਾਇਰਵਾਲ ਦੀ ਸਮੱਸਿਆ ਹੁੰਦਾ ਹੈ।

---

## 6. ਕਦਮ 3: ਏਜੰਟ ਅਤੇ ਮੈਨੀਫੈਸਟ ਪੜ੍ਹੋ

ਨਮੂਨਾ ਜਾਣ-ਬੁੱਝ ਕੇ ਛੋਟਾ ਰੱਖਿਆ ਗਿਆ ਹੈ ਤਾਂ ਜੋ **ਹੋਸਟਿੰਗ** ਇਸ ਪਾਠ ਦਾ ਵਿਸ਼ਾ ਹੋਵੇ, ਏਜੰਟ ਨਹੀਂ।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ਇੱਕ ਆਮ Microsoft Agent Framework ਏਜੰਟ ਹੈ ਜਿਸਨੂੰ
`ResponsesHostServer`ਰਾਹੀਂ ਸਰਵ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਬਿਲਕੁਲ ਪਾਠ 4 ਵਾਂਗ। ਸਿਰਫ਼ ਇੱਕ ਟੂਲ ਦਾ ਵਾਧਾ ਹੈ,
`describe_runtime`ਜੋ ਉਸ ਪ੍ਰਕਿਰਿਆ ਬਾਰੇ ਤੱਥ ਦੱਸਦਾ ਹੈ ਜੋ ਜਵਾਬ ਦੇ ਰਹੀ ਹੈ: (ਹੋਸਟ ਦਾ ਨਾਮ, Python ਵਰਜਨ
ਅਤੇ ਕੀ Kubernetes ਸੇਵਾ ਵੇਰੀਏਬਲ ਮੌਜੂਦ ਹਨ)। ਹਦਾਇਤਾਂ ਮਾਡਲ ਨੂੰ ਰਿਪੋਰਟ ਕਰਨ ਲਈ ਕਹਿੰਦੀਆਂ ਹਨ
ਸਿਰਫ਼ ਉਹੀ ਜੋ ਟੂਲ ਵਾਪਸ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਏਜੰਟ ਕਦੇ ਵੀ *ਦਾਅਵਾ ਨਹੀਂ ਕਰਦਾ* ਕਿ ਉਹ ਸਬੂਤ ਤੋਂ ਬਿਨਾਂ AKS 'ਤੇ ਚੱਲਦਾ ਹੈ।

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ਇਮੇਜ ਬਣਾਉਂਦਾ ਹੈ। ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਦੀ ਇਮੇਜ ਨੂੰ ਸੁਣਨਾ ਚਾਹੀਦਾ ਹੈ
ਪੋਰਟ **8088** ਅਤੇ ਜਵਾਬ ਦੇਣਾ ਚਾਹੀਦਾ ਹੈ `/readiness`, ਜਿਵੇਂ ਪਾਠ 4 ਦੀ ਇਮੇਜ ਕਰਦੀ ਹੈ।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** ਇੱਥੇ BYO AKS ਦਿਖਾਈ ਦਿੰਦਾ ਹੈ। ਤਿੰਨ ਹਿੱਸੇ ਮਹੱਤਵਪੂਰਨ ਹਨ:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` ਦੱਸਦਾ ਹੈ `azd` ਕਿ Foundry ਪ੍ਰੋਜੈਕਟ ਨੂੰ ਕਿਸ ਕਲੱਸਟਰ ਨਾਲ ਜੋੜਨਾ ਹੈ।
  ਇਸ ਤੋਂ ਬਿਨਾਂ, `azd` ਇਹ ਕਨੈਕਸ਼ਨ ਨਹੀਂ ਬਣਾਉਂਦਾ। (ਜੇ ਤੁਸੀਂ Foundry ਸਰੋਤ
  Azure ਪੋਰਟਲ ਵਿੱਚ ਬਣਾਉਂਦੇ ਹੋ ਅਤੇ **Connected AKS cluster**, ਚੁਣਦੇ ਹੋ, ਤਾਂ ਪੋਰਟਲ ਕਨੈਕਸ਼ਨ ਬਣਾਉਂਦਾ ਹੈ ਅਤੇ ਤੁਸੀਂ
  ਇਹ ਬਲਾਕ ਹਟਾ ਦਿਓ।)
- `docker` ਦੇ ਨਾਲ `remoteBuild: true` ਇੱਕ **ਕੰਟੇਨਰ**. ਡਿਪਲੌਇ ਕਰਦਾ ਹੈ। ਇੱਥੇ `codeConfiguration`,
  ਨਹੀਂ ਹੈ, ਕਿਉਂਕਿ AKS 'ਤੇ ਸਰੋਤ ਡਿਪਲੌਇਮੈਂਟ ਸਮਰਥਿਤ ਨਹੀਂ ਹੈ।
- ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ `gpt-5.1`ਹੈ, ਜੋ ਕੋਰਸ ਦਾ ਮਿਆਰ ਹੈ। ਅਧਿਕਾਰਤ Microsoft ਨਮੂਨਾ
  `gpt-oss-120b` ਦੀ ਵਰਤੋਂ ਕਰਦਾ ਹੈ ਅਤੇ ਇਸ ਲਈ ਕਲਾਇੰਟ ਲਾਇਬ੍ਰੇਰੀਆਂ ਬਦਲਦਾ ਹੈ; ਇਹ ਨਮੂਨਾ ਬਾਕੀ ਕੋਰਸ ਵਾਂਗ ਉਹੀ
  `FoundryChatClient` ਵਰਤਦਾ ਹੈ।

> **ਨੋਟ.** Foundry ਖਾਤਾ ਅਤੇ AKS ਕਲੱਸਟਰ **ਇੱਕੋ ਖੇਤਰ** ਅਤੇ ਇੱਕੋ
> ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ ਹੋਣੇ ਚਾਹੀਦੇ ਹਨ। `AZURE_LOCATION` ਨੂੰ ਕਲੱਸਟਰ ਦੇ ਖੇਤਰ 'ਤੇ ਸੈੱਟ ਕਰੋ।

---

## 7. ਕਦਮ 4: ਪ੍ਰੋਵਿਜ਼ਨ ਅਤੇ ਡਿਪਲੌਇ ਕਰੋ

ਇਹ ਕਮਾਂਡਾਂ `lesson-8-hosted-agents-on-aks`ਤੋਂ ਚਲਾਓ। ਇਹਨਾਂ ਨਾਲ ਬਿਲ ਲੱਗਣ ਵਾਲੇ ਸਰੋਤ ਬਣਦੇ ਹਨ।
ਪਲੇਸਹੋਲਡਰਾਂ ਨੂੰ ਆਪਣੇ ਮੁੱਲਾਂ ਨਾਲ ਬਦਲੋ ਅਤੇ **ਉਹਨਾਂ ਨੂੰ ਕਦੇ ਵੀ ਕਮਿਟ ਨਾ ਕਰੋ**; `azd` ਵਾਤਾਵਰਣ ਦੇ ਮੁੱਲਾਂ ਨੂੰ
Git ਵੱਲੋਂ ਅਣਡਿੱਠੇ ਕੀਤੇ `.azure/` ਫੋਲਡਰ ਵਿੱਚ ਸੰਭਾਲਦਾ ਹੈ।

**1. ਉਹ ਸ਼ੈੱਲ ਵਿੱਚ ਪ੍ਰੀਵਿਊ ਚਾਲੂ ਕਰੋ ਜਿੱਥੇ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**ਚਲਦਾ ਹੈ:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**2. ਇੱਕ ਵਾਤਾਵਰਣ ਬਣਾਓ ਅਤੇ ਇਸਨੂੰ ਆਪਣੇ ਕਲੱਸਟਰ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਵਾਓ (3. Foundry)ਖਾਤਾ, ਪ੍ਰੋਜੈਕਟ, ਮਾਡਲ ਅਤੇ AKS ਕਨੈਕਸ਼ਨ ਪ੍ਰੋਵਿਜ਼ਨ ਕਰੋ, ਫਿਰ ਏਜੰਟ ਡਿਪਲੌਇ ਕਰੋ:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

ਜਦੋਂ JSON ਵਿੱਚ `instance_identity.principal_id`ਹੋਵੇ ਤਾਂ ਅੱਗੇ ਵਧੋ। ਇਹ **ਏਜੰਟ ਇੰਸਟੈਂਸ ਦੀ
ਪਛਾਣ** ਹੈ, ਜੋ ਕਦਮ 2 ਤੋਂ ਮਿਲੀ ਹੈ।

**4. ਏਜੰਟ ਨੂੰ ਮਾਡਲ ਤੱਕ ਪਹੁੰਚ ਦਿਓ.** ਐਕਸਟੈਂਸ਼ਨ ਤੁਹਾਡੇ ਲਈ ਇਹ ਭੂਮਿਕਾ ਨਿਰਧਾਰਤ ਨਹੀਂ ਕਰਦੀ। ਵਰਤੋ
ਦੀ **ਏਜੰਟ ਇੰਸਟੈਂਸ** ਪ੍ਰਿੰਸੀਪਲ ਦੀ, ਹੋਸਟਿੰਗ ਜਾਂ ਵਰਕਲੋਡ ਪਛਾਣ ਦੀ ਨਹੀਂ, ਅਤੇ ਇਸ ਦਾ ਸਕੋਪ ਉਸ
Foundry ਖਾਤੇ ਤੱਕ ਰੱਖੋ ਜੋ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ ਨੂੰ ਹੋਸਟ ਕਰਦਾ ਹੈ:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ਤਿਆਰੀ ਦੀ ਜਾਂਚ ਕਰੋ ਅਤੇ ਏਜੰਟ ਨਾਲ ਗੱਲ ਕਰੋ:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ਦੂਜੇ ਜਵਾਬ ਵਿੱਚ `ORCHID`ਸ਼ਾਮਲ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ, ਜਿਸ ਤੋਂ ਪਤਾ ਲੱਗਦਾ ਹੈ ਕਿ Foundry ਸੈਸ਼ਨ ਨੇ
ਗੱਲਬਾਤ ਬਰਕਰਾਰ ਰੱਖੀ। `azd ai agent doctor` ਮਾਡਲ ਕਾਲਾਂ ਦੀ ਜਾਂਚ ਨਹੀਂ ਕਰਦਾ, ਇਸ ਲਈ invoke ਹੀ ਅਸਲ ਜਾਂਚ ਹੈ।
ਭੂਮਿਕਾ ਨਿਰਧਾਰਤ ਕਰਨ ਦੇ ਬਦਲਾਅ ਲਾਗੂ ਹੋਣ ਵਿੱਚ ਕੁਝ ਮਿੰਟ ਲੱਗ ਸਕਦੇ ਹਨ; ਜੇ ਪਹਿਲੀ ਕਾਲ
ਅਧਿਕਾਰ ਗਲਤੀ ਨਾਲ ਅਸਫਲ ਹੋਵੇ, ਤਾਂ ਉਡੀਕ ਕਰੋ ਅਤੇ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ।

---

## 8. ਕਦਮ 5: ਪੁਸ਼ਟੀ ਕਰੋ ਅਤੇ ਕਾਰਜ ਚਲਾਓ

ਇਹ ਵਰਤੋ **ਸਿਰਫ਼ ਪੜ੍ਹਨ ਵਾਲੀਆਂ** ਕਮਾਂਡਾਂ, ਇਹ ਦੇਖਣ ਲਈ ਕਿ Foundry ਨੇ ਤੁਹਾਡਾ ਏਜੰਟ ਕਿਵੇਂ ਰੱਖਿਆ ਹੈ। Foundry ਇਹਨਾਂ
ਸਰੋਤਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਸਿਰਫ਼ ਦੇਖੋ, ਉਹਨਾਂ ਨੂੰ ਬਦਲੋ ਨਾ।

ਤਿੰਨ Kubernetes ਟੂਲ (`az aks get-credentials`, `kubelogin` ਅਤੇ `kubectl`) ਸਭ ਨੂੰ ਵਰਤਣਾ ਲਾਜ਼ਮੀ ਹੈ
ਇੱਕੋ **kubeconfig ਫਾਈਲ**. ਇਹ ਪਾਠ ਇੱਕ ਸਮਰਪਿਤ ਫਾਈਲ ਵਰਤਦਾ ਹੈ ਤਾਂ ਜੋ ਕਮਾਂਡਾਂ ਤੁਹਾਡੇ
ਹੋਰ ਕਲੱਸਟਰ ਸੰਦਰਭਾਂ ਨੂੰ ਬਦਲ ਨਾ ਸਕਣ, ਅਤੇ `KUBECONFIG` ਸੈੱਟ ਕਰਦਾ ਹੈ
ਤਾਂ ਜੋ ਹਰ ਟੂਲ ਇਸਨੂੰ ਲੱਭ ਸਕੇ। ਵਾਤਾਵਰਣ ਵੇਰੀਏਬਲ ਸਿਰਫ਼ ਮੌਜੂਦਾ ਸ਼ੈੱਲ ਲਈ ਰਹਿੰਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ ਸਾਰੀਆਂ ਕਮਾਂਡਾਂ ਇੱਕੋ ਸੈਸ਼ਨ ਵਿੱਚ ਚਲਾਓ।

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

ਨੇਮਸਪੇਸ ਸੂਚੀ ਵਿੱਚ `foundry-system` ਅਤੇ ਆਪਣੇ ਪ੍ਰੋਜੈਕਟ ਦਾ ਨੇਮਸਪੇਸ ਲੱਭੋ।
`foundry-router` ਸੇਵਾ ਕੋਲ ਲੋਡ ਬੈਲੈਂਸਰ IP ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ, (ਇਹ ਨਹੀਂ `<pending>`) ਅਤੇ ਇਸ ਦਾ ਪੌਡ
ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ `Ready`. `.azure/` ਫੋਲਡਰ Git ਵੱਲੋਂ ਅਣਡਿੱਠਾ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਇਸ ਲਈ kubeconfig ਕਦੇ ਵੀ ਕਮਿਟ ਵਿੱਚ ਨਹੀਂ ਜਾਂਦਾ।

ਏਜੰਟ ਦੇ ਆਪਣੇ ਲੌਗ Foundry ਰਾਹੀਂ ਪੜ੍ਹੋ; ਇਸ ਲਈ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

ਵੱਲੋਂ ਛਾਪਿਆ ਸੈਸ਼ਨ ID ਵਰਤੋ। AKS 'ਤੇ, ਨਿਗਰਾਨੀ ਦੀਆਂ ਦੋ ਪਰਤਾਂ ਹੁੰਦੀਆਂ ਹਨ। Foundry ਦਰਜ ਕਰਦਾ ਹੈ **ਸੇਵਾ-ਪਾਸੇ ਦੀਆਂ ਇਨਵੋਕੇਸ਼ਨ ਟ੍ਰੇਸਾਂ** ਉਸ
Application Insights ਸਰੋਤ ਵਿੱਚ ਜੋ ਤੁਹਾਡੇ ਪ੍ਰੋਜੈਕਟ ਨਾਲ ਜੁੜਿਆ ਹੈ। **ਤੁਸੀਂ** ਨੋਡ,
Kubernetes, ਨੈੱਟਵਰਕ, ਰਜਿਸਟਰੀ ਅਤੇ ਸਟੋਰੇਜ ਦੀ ਸਿਹਤ ਲਈ, ਅਤੇ ਤੁਹਾਡੇ ਵੱਲੋਂ ਚਲਾਏ ਜਾਂਦੇ ਕਿਸੇ ਵੀ OpenTelemetry ਕਲੈਕਟਰ ਲਈ ਜ਼ਿੰਮੇਵਾਰ ਹੋ।

**ਸਮੱਸਿਆ-ਨਿਵਾਰਣ**

| ਲੱਛਣ | ਜਾਂਚੋ |
|---|---|
| `azd provision` ਜਾਂ ਐਕਸਟੈਂਸ਼ਨ ਇੰਸਟਾਲ ਕਰਨ ਦਾ ਸਮਾਂ ਮੁੱਕ ਜਾਂਦਾ ਹੈ | AKS ਐਕਸਟੈਂਸ਼ਨ ਅਤੇ Microsoft Container Registry ਐਂਡਪੌਇੰਟਾਂ ਲਈ ਆਊਟਬਾਊਂਡ ਨਿਯਮ |
| `azd provision` ਅਨੁਮਤੀ ਗਲਤੀ ਨਾਲ ਅਸਫਲ ਹੁੰਦਾ ਹੈ | ਤੁਹਾਨੂੰ Owner, ਜਾਂ Contributor ਦੇ ਨਾਲ Role Based Access Control Administrator ਦੀ ਲੋੜ ਹੈ। ਨਹੀਂ ਤਾਂ ਕਿਸੇ ਪ੍ਰਸ਼ਾਸਕ ਨੂੰ [ਸਰੋਤ ਹੱਥੀਂ ਤਿਆਰ ਕਰਨ ਲਈ ਕਹੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| ਮਾਡਲ ਅਧਿਕਾਰ ਗਲਤੀ ਨਾਲ Invoke ਅਸਫਲ ਹੁੰਦਾ ਹੈ | ਭੂਮਿਕਾ **ਏਜੰਟ ਇੰਸਟੈਂਸ** ਪ੍ਰਿੰਸੀਪਲ 'ਤੇ ਹੈ ਅਤੇ ਇਸ ਦਾ ਸਕੋਪ **ਮਾਡਲ ਹੋਸਟ ਕਰਨ ਵਾਲੇ ਖਾਤੇ ਤੱਕ ਹੈ**; ਬਦਲਾਅ ਲਾਗੂ ਹੋਣ ਦੀ ਉਡੀਕ ਕਰੋ |
| ਅਜੇ ਤੱਕ `instance_identity.principal_id` ਨਹੀਂ | ਡਿਪਲੌਇਮੈਂਟ ਪੂਰੀ ਨਹੀਂ ਹੋਈ। ਉਡੀਕ ਕਰੋ, ਫਿਰ ਦੁਬਾਰਾ ਚਲਾਓ `azd ai agent show --output json` ਅਤੇ `azd ai agent doctor` |
| Foundry ਕਲੱਸਟਰ ਤੱਕ ਨਹੀਂ ਪਹੁੰਚ ਸਕਦਾ | `foundry-router` ਕੋਲ ਲੋਡ ਬੈਲੈਂਸਰ IP ਹੈ, ਅੰਦਰ ਆਉਣ ਵਾਲਾ ਨਿਯਮ ਇਸ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੈ, ਅਤੇ ਖੇਤਰ ਜਾਣੀਆਂ ਸਮੱਸਿਆਵਾਂ ਦੀ ਸੂਚੀ ਵਿੱਚ ਨਹੀਂ ਹੈ |
| AKS ਸੈਟਿੰਗ ਨੂੰ `azd` | ਵੱਲੋਂ ਪਛਾਣਿਆ ਨਹੀਂ ਜਾਂਦਾ। ਤੁਸੀਂ ਸੈੱਟ ਕੀਤਾ ਹੈ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ਨੂੰ **ਉਸ** ਸ਼ੈੱਲ ਵਿੱਚ, ਅਤੇ ਤੁਹਾਡੀ `microsoft.foundry` ਐਕਸਟੈਂਸ਼ਨ BYO AKS ਦਾ ਸਮਰਥਨ ਕਰਦੀ ਹੈ (ਅਧਿਕਾਰਤ ਨਮੂਨੇ ਵਿੱਚ ਨੋਟ ਕੀਤਾ ਗਿਆ ਹੈ ਕਿ ਮਿਆਰੀ ਬੰਡਲ ਵਿੱਚ ਹਾਲੇ ਪ੍ਰੀਵਿਊ ਸਮਰੱਥਾ ਸ਼ਾਮਲ ਨਾ ਹੋਵੇ) |
| `kubectl` ਗਲਤ ਕਲੱਸਟਰ ਦਿਖਾਉਂਦਾ ਹੈ ਜਾਂ ਤੁਹਾਨੂੰ ਸਾਈਨ ਇਨ ਕਰਨ ਲਈ ਕਹਿੰਦਾ ਹੈ | `KUBECONFIG` ਇਸ ਪਾਠ ਦੀ ਫਾਈਲ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਦਾ ਹੈ **ਇਸ ਸ਼ੈੱਲ ਵਿੱਚ**. ਚਲਾਓ `kubectl config current-context`, ਫਿਰ ਚਲਾਓ `kubelogin convert-kubeconfig -l azurecli` ਦੁਬਾਰਾ |

ਹੋਰ ਡੂੰਘੀ ਜਾਂਚ ਲਈ ਅਧਿਕਾਰਤ
[ਸਮੱਸਿਆ-ਨਿਵਾਰਣ ਗਾਈਡ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ਦੇਖੋ।

ਪੁੱਲ-ਰਿਕਵੈਸਟ ਮੁਲਾਂਕਣ ਗੇਟਾਂ, ਸਮੋਕ ਟੈਸਟਾਂ ਅਤੇ ਏਜੰਟ ਵਰਜਨਾਂ ਦੇ ਪੜਾਅਵਾਰ ਪ੍ਰਚਾਰ ਲਈ, ਵੇਖੋ
[ਪਾਠ 13: ਏਜੰਟਾਂ ਲਈ CI/CD](../lesson-13-agent-cicd/README.md).

ਪੁੱਲ-ਰਿਕਵੈਸਟ ਮੁਲਾਂਕਣ ਗੇਟਾਂ, ਸਮੋਕ ਟੈਸਟਾਂ ਅਤੇ ਏਜੰਟ ਵਰਜਨਾਂ ਦੇ ਪੜਾਅਵਾਰ ਪ੍ਰਚਾਰ ਲਈ, ਵੇਖੋ
[ਪਾਠ 13: ਏਜੰਟਾਂ ਲਈ CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. ਸਾਫ਼-ਸਫ਼ਾਈ

AKS ਨੋਡ, ਰਜਿਸਟਰੀ, ਸਟੋਰੇਜ ਅਤੇ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ ਦੀ ਲਾਗਤ ਉਦੋਂ ਤੱਕ ਆਉਂਦੀ ਰਹਿੰਦੀ ਹੈ ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ
ਉਹਨਾਂ ਨੂੰ ਮਿਟਾ ਨਹੀਂ ਦਿੰਦੇ। ਕੰਮ ਪੂਰਾ ਹੋਣ 'ਤੇ, ਆਪਣੇ ਸੰਗਠਨ ਦੀ ਮਨਜ਼ੂਰਸ਼ੁਦਾ ਪ੍ਰਕਿਰਿਆ ਅਪਣਾਓ; ਉਦਾਹਰਨ ਲਈ, ਉਸ
ਸਰੋਤ ਸਮੂਹ ਨੂੰ ਮਿਟਾ ਕੇ ਜਿਸ ਵਿੱਚ Foundry ਸਰੋਤ ਹਨ:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ਜੇ ਤੁਸੀਂ ਇਸ ਪਾਠ ਲਈ AKS ਕਲੱਸਟਰ ਬਣਾਇਆ ਸੀ ਤਾਂ ਉਸਨੂੰ ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਮਿਟਾਓ, ਅਤੇ ਸਥਾਨਕ
kubeconfig ਹਟਾ ਦਿਓ ਤਾਂ ਜੋ ਕਲੱਸਟਰ ਦੇ ਕੋਈ ਪ੍ਰਮਾਣ ਪੱਤਰ ਬਾਕੀ ਨਾ ਰਹਿਣ। ਆਪਣੇ ਨਾ ਹੋਣ ਵਾਲੇ ਸਰੋਤ ਨਾ ਮਿਟਾਓ।

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## ਆਫ਼ਲਾਈਨ ਹਿੱਸਿਆਂ ਦੀ ਜਾਂਚ ਕਰੋ

ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ:

```bash
python -m unittest -v tests.test_aks_hosting
```

ਟੈਸਟ ਹਰ ਪੂਰਵ-ਜਾਂਚ ਲੋੜ (ਅਤੇ ਇਹ ਵੀ ਜਾਂਚਦੇ ਹਨ ਕਿ ਹਰ ਇੱਕ ਅਸਫਲ ਹੋ ਸਕਦੀ ਹੈ), Azure CLI ਅਤੇ
ARM REST ਪ੍ਰਾਪਰਟੀ ਦੀਆਂ ਸਪੈਲਿੰਗਾਂ, ਰਿਪੋਰਟ ਵਿੱਚ ਸਰੋਤ ID ਕਦੇ ਨਾ ਛਪਣ, ਮੈਨੀਫੈਸਟ ਦੀਆਂ ਅਟੱਲ ਸ਼ਰਤਾਂ
(AKS ਨਾਲ ਕਨੈਕਟ ਹੋਣਾ, ਕੰਟੇਨਰ ਡਿਪਲੌਇ ਕਰਨਾ, ਕੋਈ `codeConfiguration`)ਨਹੀਂ, ਅਤੇ ਏਜੰਟ ਦੇ ਸ਼ੁਰੂ ਹੋਣ ਤੇ ਜਵਾਬ ਦੇਣ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ
`/readiness` ਇਨ-ਪ੍ਰੋਸੈਸ। CI ਇਹ ਵੀ ਚਲਾਉਂਦਾ ਹੈ `azd ai agent doctor --local-only` ਮੈਨੀਫੈਸਟ 'ਤੇ।

---

## ਅਭਿਆਸ

1. **ਗਲਤੀ ਲੱਭੋ.** ਦਾ ਆਉਟਪੁੱਟ ਸੰਭਾਲੋ `az aks show` ਇੱਕ ਟੈਸਟ ਕਲੱਸਟਰ ਲਈ ਅਤੇ ਪੂਰਵ-ਜਾਂਚ ਚਲਾਓ।
   ਹਰ ਅਸਫਲ ਜਾਂਚ ਠੀਕ ਕਰੋ, ਜਾਂ ਸਮਝਾਓ ਕਿ ਮੌਜੂਦਾ ਕਲੱਸਟਰ 'ਤੇ ਤੁਸੀਂ ਇਸਨੂੰ ਕਿਉਂ ਨਹੀਂ ਬਦਲ ਸਕਦੇ।
2. **ਹੋਸਟ ਚੁਣੋ.** ਲਈ (ਇੱਕ) ਹੈਕਾਥਾਨ ਡੈਮੋ, (b) ਇੱਕ ਬੈਂਕ ਜਿਸਦੀ ਨੀਤੀ ਅਨੁਸਾਰ ਸਾਰੀ ਕੰਪਿਊਟਿੰਗ
   ਦੀ ਆਪਣੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਦੇ Kubernetes ਅੰਦਰ ਹੋਣੀ ਲਾਜ਼ਮੀ ਹੈ, ਅਤੇ (c) ਇੱਕ ਅਜਿਹੀ ਟੀਮ ਜਿਸ ਕੋਲ Kubernetes ਦੀ ਮੁਹਾਰਤ ਨਹੀਂ, ਫੈਸਲਾ ਕਰੋ ਕਿ
   Foundry-ਪ੍ਰਬੰਧਿਤ ਹੋਸਟਿੰਗ ਅਤੇ ਆਪਣੇ AKS ਕਲੱਸਟਰ ਵਿੱਚੋਂ ਕੀ ਚੁਣਨਾ ਹੈ, ਅਤੇ ਆਪਣੇ ਫੈਸਲੇ ਦਾ ਕਾਰਨ ਦੱਸੋ।
3. **ਮੈਨੀਫੈਸਟ ਪੜ੍ਹੋ.** ਵਿੱਚ `azure.yaml`, ਉਹ ਲਾਈਨ ਲੱਭੋ ਜੋ ਨਿਰਧਾਰਤ ਕਰਦੀ ਹੈ ਕਿ ਏਜੰਟ ਕਿੱਥੇ ਚੱਲਦਾ ਹੈ। ਜੇ ਤੁਸੀਂ ਇਸਨੂੰ ਮਿਟਾ ਦਿਓ ਤਾਂ ਉਸੇ
   ਦਾ ਕੀ `azure.yaml` ਹੁੰਦਾ ਹੈ?
4. **ਪਛਾਣਾਂ ਦਾ ਨਕਸ਼ਾ ਬਣਾਓ.** ਹਰ ਕਦਮ ਲਈ (ਇਮੇਜ ਪੁੱਲ, ਸੈਸ਼ਨ ਸਨੈਪਸ਼ਾਟ, ਮਾਡਲ ਕਾਲ, Foundry ਐਕਸਟੈਂਸ਼ਨ ਇੰਸਟਾਲ ਕਰਨਾ
   ਲਈ)ਉਹ ਪਛਾਣ ਦੱਸੋ ਜੋ ਇਹ ਕੰਮ ਕਰਦੀ ਹੈ।
5. **ਪਾਠ 4 ਦੇ ਏਜੰਟ ਨੂੰ ਬਦਲੋ.** ਪਾਠ 4 ਦੀ `azure.yaml` ਵਿੱਚ ਕੀ ਬਦਲਣਾ ਪਵੇਗਾ ਤਾਂ ਜੋ
   ਉਸ ਦਾ ਏਜੰਟ AKS 'ਤੇ ਡਿਪਲੌਇ ਹੋਵੇ, ਅਤੇ ਪਾਠ 4 ਦੀਆਂ ਕਿਹੜੀਆਂ ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਤੁਸੀਂ ਗੁਆ ਬੈਠੋਗੇ?

---

## ਸਰੋਤ

- [ਆਪਣੇ AKS ਕਲੱਸਟਰ 'ਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ: AKS 'ਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਡਿਪਲੌਇ ਕਰੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ਪੂਰਵ-ਲੋੜਾਂ ਅਤੇ AKS ਦੀਆਂ ਲੋੜਾਂ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ਆਰਕੀਟੈਕਚਰ ਅਤੇ ਸਰੋਤ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਦੀ ਉਪਲਬਧਤਾ ਅਤੇ ਸੀਮਾਵਾਂ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS ਲਈ ਨੈੱਟਵਰਕ ਅਤੇ ਫਾਇਰਵਾਲ ਨਿਯਮ ਕੌਂਫਿਗਰ ਕਰੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [ਆਪਣੇ AKS ਕਲੱਸਟਰ 'ਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਲਈ ਸਰੋਤ ਹੱਥੀਂ ਤਿਆਰ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ਆਪਣੇ AKS ਕਲੱਸਟਰ 'ਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦੀ ਸਮੱਸਿਆ-ਨਿਵਾਰਣ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [ਅਧਿਕਾਰਤ ਨਮੂਨਾ: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service ਵਿੱਚ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service ਦਸਤਾਵੇਜ਼](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->