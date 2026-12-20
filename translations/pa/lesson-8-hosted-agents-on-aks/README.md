# ਪਾਠ 8: ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ (ਪੂਰਵਦਰਸ਼ਨ)

ਵਿੱਚ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) ਤੁਸੀਂ ਇੱਕ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਤੈਨਾਤ ਕੀਤਾ ਸੀ ਅਤੇ Microsoft
Foundry ਨੇ ਇਸਨੂੰ ਤੁਹਾਡੇ ਲਈ ਚਲਾਇਆ ਸੀ। ਵਿੱਚ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md) ਤੁਸੀਂ
ਇਸਨੂੰ ਨਿਯੰਤਰਿਤ ਕਰਨਾ ਸਿੱਖਿਆ ਸੀ। ਕਈ ਟੀਮਾਂ ਲਈ ਰੁਕਣ ਵਾਸਤੇ ਇਹੀ ਢੁੱਕਵੀਂ ਥਾਂ ਹੈ।

ਕੁਝ ਸੰਸਥਾਵਾਂ ਦੀ ਇੱਕ ਹੋਰ ਲੋੜ ਹੁੰਦੀ ਹੈ: **ਏਜੰਟ ਵਰਕਲੋਡ ਉਹਨਾਂ ਦੀ ਮੌਜੂਦਾ
Kubernetes ਹੱਦ ਦੇ ਅੰਦਰ ਚੱਲਣੇ ਚਾਹੀਦੇ ਹਨ**, ਆਪਣੇ ਨੈੱਟਵਰਕਿੰਗ, ਨੀਤੀਆਂ, ਨਿਗਰਾਨੀ ਅਤੇ
ਸਮਰੱਥਾ ਯੋਜਨਾਬੰਦੀ ਨਾਲ। Foundry ਦੀ **ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ** ਵਿਸ਼ੇਸ਼ਤਾ, ਜਿਸਨੂੰ
**ਆਪਣਾ AKS ਲਿਆਓ (BYO AKS)**, ਵੀ ਕਿਹਾ ਜਾਂਦਾ ਹੈ, ਇਸ ਲੋੜ ਲਈ ਬਣਾਈ ਗਈ ਹੈ। ਤੁਹਾਡਾ ਏਜੰਟ Azure
Kubernetes Service (AKS) ਕਲੱਸਟਰ ਉੱਤੇ ਚੱਲਦਾ ਹੈ ਜਿਸਦਾ ਮਾਲਕ ਤੁਸੀਂ ਹੋ, ਅਤੇ **Foundry Agent Service ਉਹ ਥਾਂ ਬਣੀ ਰਹਿੰਦੀ ਹੈ ਜਿੱਥੇ
ਤੁਸੀਂ ਇਸਨੂੰ ਤੈਨਾਤ, ਵਰਜਨਬੱਧ ਅਤੇ ਸ਼ੁਰੂ ਕਰਦੇ ਹੋ**.

> **ਪੂਰਵਦਰਸ਼ਨ.** ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ **ਜਨਤਕ ਪੂਰਵਦਰਸ਼ਨ**. ਵਿੱਚ ਹੈ।
> [Microsoft Azure ਪੂਰਵਦਰਸ਼ਨਾਂ ਲਈ ਪੂਰਕ ਵਰਤੋਂ ਦੀਆਂ ਸ਼ਰਤਾਂ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ਲਾਗੂ ਹੁੰਦੀਆਂ ਹਨ, ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਬਦਲ ਸਕਦੀਆਂ ਹਨ, ਅਤੇ Microsoft ਦਾ ਆਪਣਾ ਨਮੂਨਾ *ਨਹੀਂ* ਇੱਕ
> ਉਤਪਾਦਨ ਲਈ ਤਿਆਰ ਟੈਂਪਲੇਟ ਵਜੋਂ ਦਰਸਾਇਆ ਗਿਆ ਹੈ। ਇਸ ਲਈ ਪੂਰਵਦਰਸ਼ਨ ਲਈ ਸਮਰੱਥ
> ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ ਖੇਤਰ ਵੀ ਲੋੜੀਂਦੇ ਹਨ। AKS ਨੋਡ, ਮਾਡਲ ਤੈਨਾਤੀ, ਕੰਟੇਨਰ ਰਜਿਸਟਰੀ, ਸਟੋਰੇਜ ਅਤੇ ਟੈਲੀਮੈਟਰੀ ਸਭ
> **Azure ਦੇ ਖਰਚੇ ਲਿਆਉਂਦੇ ਹਨ**.

> **ਇਸ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਕੀ ਪ੍ਰਮਾਣਿਤ ਹੈ.** ਪ੍ਰੀਫਲਾਈਟ ਟੂਲ, ਨਮੂਨਾ ਏਜੰਟ,
> ਮੈਨੀਫੈਸਟ ਅਤੇ ਇਸ ਪਾਠ ਦੇ ਟੈਸਟਾਂ ਦੀ ਜਾਂਚ Azure ਖਾਤੇ ਤੋਂ ਬਿਨਾਂ ਆਫਲਾਈਨ CI ਜਾਂਚਾਂ ਨਾਲ ਕੀਤੀ ਗਈ ਹੈ।
> ਕੰਟੇਨਰ ਇਮੇਜ ਸਥਾਨਕ ਤੌਰ ਉੱਤੇ ਬਣਾਈ ਗਈ ਸੀ: `/readiness` ਨੇ HTTP 200 ਵਾਪਸ ਕੀਤਾ ਅਤੇ Docker ਹੈਲਥ
> ਜਾਂਚ ਪਾਸ ਹੋਈ। GitHub-ਹੋਸਟ ਕੀਤਾ ਵਰਕਫਲੋ ਹਾਲੇ ਨਹੀਂ ਚਲਾਇਆ ਗਿਆ।
> ਸਰੋਤਾਂ ਦੀ ਵਿਵਸਥਾ, ਤੈਨਾਤੀ ਅਤੇ ਕਲੱਸਟਰ-ਪੜਤਾਲ ਦੇ ਕਦਮ Microsoft Learn ਅਤੇ
> ਅਧਿਕਾਰਤ ਨਮੂਨੇ ਦੀ ਪਾਲਣਾ ਕਰਦੇ ਹਨ, ਪਰ ਇਸ ਕੋਰਸ ਨੇ **ਇਹਨਾਂ ਨੂੰ ਸ਼ੁਰੂ ਤੋਂ ਅੰਤ ਤੱਕ ਨਹੀਂ ਚਲਾਇਆ**: ਇਨ੍ਹਾਂ ਲਈ ਪੂਰਵਦਰਸ਼ਨ-ਸਮਰੱਥ
> ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ ਭੁਗਤਾਨਯੋਗ AKS ਨੋਡ ਚਾਹੀਦੇ ਹਨ। ਖ਼ਾਸ ਤੌਰ ਉੱਤੇ, `gpt-5.1` ਨਾਲ ਤੈਨਾਤੀ
> `FoundryChatClient` ਇਸ ਕੋਰਸ ਦੀ ਚੋਣ ਹੈ; ਅਧਿਕਾਰਤ ਨਮੂਨਾ ਵਰਤਦਾ ਹੈ `gpt-oss-120b`। ਕਿਸੇ ਵਿਸ਼ੇਸ਼ਤਾ ਦੇ ਆਧਾਰ ਉੱਤੇ ਯੋਜਨਾ ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਮੌਜੂਦਾ ਸਥਿਤੀ ਲਈ
> [ਵਿਸ਼ੇਸ਼ਤਾ ਉਪਲਬਧਤਾ ਲੇਖ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ਵੇਖੋ।

## ਸਿੱਖਣ ਦੇ ਉਦੇਸ਼

ਇਸ ਪਾਠ ਦੇ ਅੰਤ ਤੱਕ ਤੁਸੀਂ ਇਹ ਕਰ ਸਕੋਗੇ:

- ਫੈਸਲਾ ਕਰਨਾ ਕਿ ਏਜੰਟ ਨੂੰ **ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ** ਹੋਸਟ ਕਰਨਾ ਹੈ ਜਾਂ Foundry-ਪ੍ਰਬੰਧਿਤ ਹੋਸਟਿੰਗ ਉੱਤੇ।
- ਸਮਝਾਉਣਾ ਕਿ **ਕੌਣ ਕੀ ਚਲਾਉਂਦਾ ਹੈ** (Foundry, ਤੁਸੀਂ ਅਤੇ Azure) ਅਤੇ ਕਿਹੜੀਆਂ **ਪਛਾਣਾਂ** ਸ਼ਾਮਲ ਹਨ।
- ਪੂਰਵਦਰਸ਼ਨ ਦੀਆਂ **ਪਾਬੰਦੀਆਂ** ਦੀ ਸੂਚੀ ਦੇਣਾ ਜੋ ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਤੁਹਾਡੇ ਡਿਜ਼ਾਈਨ ਨੂੰ ਪ੍ਰਭਾਵਿਤ ਕਰਦੀਆਂ ਹਨ।
- **AKS ਕਲੱਸਟਰ ਦੀ** ਚੱਲਣਯੋਗ ਪ੍ਰੀਫਲਾਈਟ ਟੂਲ ਨਾਲ ਦਰਜ ਲੋੜਾਂ ਦੇ ਮੁਕਾਬਲੇ ਜਾਂਚ ਕਰਨਾ।
- ਇੱਕ `azure.yaml` ਪੜ੍ਹਨਾ ਜੋ Foundry ਪ੍ਰੋਜੈਕਟ ਨੂੰ ਕਲੱਸਟਰ ਨਾਲ ਜੋੜਦਾ ਹੈ ਅਤੇ **ਕੰਟੇਨਰ**
  ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਤੈਨਾਤ ਕਰਦਾ ਹੈ।
- ਏਜੰਟ ਤੈਨਾਤ ਕਰਨਾ, ਸ਼ੁਰੂ ਕਰਨਾ ਅਤੇ ਨਿਗਰਾਨੀ ਕਰਨਾ, ਅਤੇ ਜਾਣਨਾ ਕਿ ਕਿਹੜੇ ਹਿੱਸਿਆਂ ਦੀ ਨਿਗਰਾਨੀ ਤੁਹਾਨੂੰ ਆਪ ਕਰਨੀ ਹੈ।

---

## ਪੂਰਵ-ਲੋੜਾਂ

1. ਪੂਰਾ ਕੀਤਾ [ਪਾਠ 4](../lesson-4-agentdeployment/README.md) (ਤੁਸੀਂ ਜਾਣਦੇ ਹੋ ਕਿ ਹੋਸਟ ਕੀਤਾ ਏਜੰਟ ਕੀ ਹੁੰਦਾ ਹੈ)
   ਅਤੇ ਪੜ੍ਹਿਆ ਹੈ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).
2. ਇੱਕ Azure ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਅਤੇ ਖੇਤਰ **BYO AKS ਪੂਰਵਦਰਸ਼ਨ ਲਈ ਸਮਰੱਥ**. Foundry ਨੂੰ
   ਸਹਾਇਕ ਪਛਾਣਾਂ ਅਤੇ ਭੂਮਿਕਾ ਅਸਾਈਨਮੈਂਟ ਬਣਾਉਣ ਦੇਣ ਲਈ, ਤੁਹਾਡੇ ਖਾਤੇ ਨੂੰ **Owner**, ਜਾਂ
   **Contributor** ਦੇ ਨਾਲ **Role Based Access Control Administrator**, ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਉੱਤੇ ਚਾਹੀਦਾ ਹੈ।
   ਕੋਈ ਪ੍ਰਸ਼ਾਸਕ ਇਹ ਪਹਿਲਾਂ ਹੀ ਤਿਆਰ ਕਰ ਸਕਦਾ ਹੈ; ਵੇਖੋ
   [ਸਰੋਤਾਂ ਨੂੰ ਹੱਥੀਂ ਤਿਆਰ ਕਰਨਾ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. ਇੱਕ `gpt-5.1` Global Standard ਤੈਨਾਤੀ ਅਤੇ AKS ਏਜੰਟ ਨੋਡ ਪੂਲ ਲਈ ਕੋਟਾ।
4. ਸਥਾਨਕ ਟੂਲ: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ ਸੰਸਕਰਣ**, Python 3.13,
   `kubectl` ਅਤੇ Azure `kubelogin`.
5. ਪੂਰਵਦਰਸ਼ਨ ਵੱਲੋਂ ਵਰਤੀਆਂ ਜਾਣ ਵਾਲੀਆਂ ਐਕਸਟੈਂਸ਼ਨਾਂ:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

ਇਸ ਪਾਠ ਦੇ ਆਫਲਾਈਨ ਹਿੱਸਿਆਂ ਲਈ (ਪ੍ਰੀਫਲਾਈਟ ਟੂਲ ਅਤੇ ਟੈਸਟਾਂ ਲਈ) ਤੁਹਾਨੂੰ ਸਿਰਫ਼ ਕੋਰਸ ਦੀਆਂ
ਰਿਪੋਜ਼ਟਰੀ ਰੂਟ ਵਾਲੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਚਾਹੀਦੀਆਂ ਹਨ (`python -m pip install -r requirements.txt`).

---

## 1. ਏਜੰਟਾਂ ਨੂੰ ਆਪਣੇ AKS ਕਲੱਸਟਰ ਉੱਤੇ ਕਿਉਂ ਹੋਸਟ ਕਰੀਏ?

ਇਸਨੂੰ ਇਹ ਚੁਣਨ ਵਾਂਗ ਸਮਝੋ ਕਿ **ਕੰਪਿਊਟ ਕਿੱਥੇ ਰਹਿੰਦਾ ਹੈ**. ਏਜੰਟ ਕੋਡ, Responses ਪ੍ਰੋਟੋਕੋਲ ਅਤੇ
ਏਜੰਟ ਨੂੰ ਕਾਲ ਕਰਨ ਦਾ ਤਰੀਕਾ ਇੱਕੋ ਜਿਹਾ ਰਹਿੰਦਾ ਹੈ। ਸਿਰਫ਼ ਹੇਠਾਂ ਵਾਲੀਆਂ ਮਸ਼ੀਨਾਂ ਦਾ ਮਾਲਕ ਬਦਲਦਾ ਹੈ।

| ਚੋਣ ਕਰੋ... | ਕਦੋਂ |
|---|---|
| **Foundry-ਪ੍ਰਬੰਧਿਤ ਹੋਸਟਿੰਗ** (ਪਾਠ 4 ਅਤੇ 5) | ਤੁਸੀਂ ਘੱਟ ਤੋਂ ਘੱਟ ਸੰਚਾਲਕੀ ਕੰਮ ਚਾਹੁੰਦੇ ਹੋ। Microsoft ਹੋਸਟਿੰਗ ਬੁਨਿਆਦੀ ਢਾਂਚਾ ਚਲਾਉਂਦਾ ਹੈ। ਇਹ ਮੂਲ ਵਿਕਲਪ ਹੈ ਅਤੇ ਇਸ ਵਿੱਚ ਸਭ ਤੋਂ ਵੱਧ ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਹਨ। |
| **ਤੁਹਾਡਾ ਆਪਣਾ AKS ਕਲੱਸਟਰ** (ਇਹ ਪਾਠ) | ਨੀਤੀ ਅਨੁਸਾਰ ਵਰਕਲੋਡ ਤੁਹਾਡੀ Kubernetes ਹੱਦ ਵਿੱਚ ਚੱਲਣੇ ਲਾਜ਼ਮੀ ਹਨ; ਤੁਹਾਡੇ ਕੋਲ ਪਹਿਲਾਂ ਹੀ AKS ਗਵਰਨੈਂਸ, ਨੈੱਟਵਰਕਿੰਗ, ਨਿਗਰਾਨੀ ਅਤੇ ਸਮਰੱਥਾ ਅਭਿਆਸ ਹਨ; ਜਾਂ ਏਜੰਟ ਕੰਪਿਊਟ ਲਈ ਗਾਹਕ-ਪ੍ਰਬੰਧਿਤ ਨੈੱਟਵਰਕਿੰਗ, ਪਛਾਣਾਂ, ਸਟੋਰੇਜ ਅਤੇ ਰਜਿਸਟਰੀ ਦੀ ਲੋੜ ਹੈ। |

ਜ਼ਿੰਮੇਵਾਰੀ **ਸਾਂਝੀ**:

| Microsoft ਪ੍ਰਬੰਧਿਤ ਕਰਦਾ ਹੈ | ਤੁਸੀਂ ਪ੍ਰਬੰਧਿਤ ਕਰਦੇ ਹੋ |
|---|---|
| Foundry Agent Service ਅਤੇ ਇਸਦੇ API | AKS ਕਲੱਸਟਰ, ਨੋਡ ਪੂਲ, Kubernetes ਵਰਜਨ ਅਤੇ ਨੋਡ ਇਮੇਜਾਂ |
| ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਵਿੱਚ ਇੰਸਟਾਲ ਕੀਤੇ Foundry ਕੰਪੋਨੈਂਟਾਂ ਨੂੰ ਤੈਨਾਤ ਅਤੇ ਅੱਪਡੇਟ ਕਰਨਾ | ਵਰਚੁਅਲ ਨੈੱਟਵਰਕ, DNS, ਰੂਟ, ਫਾਇਰਵਾਲ ਅਤੇ ਨਿੱਜੀ ਐਂਡਪੌਇੰਟ |
| ਏਜੰਟ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ ਅਤੇ ਪ੍ਰਮਾਣਿਤ ਇਨਵੋਕੇਸ਼ਨ ਰਾਊਟਿੰਗ | ਪ੍ਰਬੰਧਿਤ ਪਛਾਣਾਂ, ਭੂਮਿਕਾ ਅਸਾਈਨਮੈਂਟ, ਸਟੋਰੇਜ ਅਤੇ Azure Container Registry |
| Foundry ਸੇਵਾ ਦੀ ਸਿਹਤ | ਏਜੰਟ ਕੋਡ, ਕੰਟੇਨਰ ਇਮੇਜਾਂ, ਕਲੱਸਟਰ ਸਮਰੱਥਾ ਅਤੇ ਤੁਹਾਡੀ ਆਪਣੀ ਨਿਗਰਾਨੀ |

> **ਮੁੱਖ ਗੱਲ:** BYO AKS **ਸੰਚਾਲਨ** ਦੀ ਜ਼ਿੰਮੇਵਾਰੀ ਤੁਹਾਡੇ ਉੱਤੇ ਲਿਆਉਂਦਾ ਹੈ। ਜੇ ਤੁਹਾਡੀ ਟੀਮ ਵਿੱਚ ਕੋਈ ਨੋਡ
> ਇਮੇਜਾਂ ਨੂੰ ਪੈਚ ਕਰਨ ਅਤੇ ਨੋਡ ਪੂਲ ਦਾ ਆਕਾਰ ਤੈਅ ਕਰਨ ਲਈ ਤਿਆਰ ਨਹੀਂ, ਤਾਂ Foundry-ਪ੍ਰਬੰਧਿਤ ਹੋਸਟਿੰਗ ਵਰਤੋ।

---

## 2. ਇਹ ਕਿਵੇਂ ਕੰਮ ਕਰਦਾ ਹੈ

Foundry ਹੀ **ਸੇਵਾ ਦਾ ਪ੍ਰਵੇਸ਼ ਬਿੰਦੂ**. ਰਹਿੰਦੀ ਹੈ। ਏਜੰਟ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਦੇ ਇੱਕ
ਸਮਰਪਿਤ, ਸੈਂਡਬਾਕਸ ਕੀਤੇ ਨੋਡ ਪੂਲ ਵਿੱਚ Kubernetes ਵਰਕਲੋਡ ਵਜੋਂ ਚੱਲਦਾ ਹੈ। Foundry ਵੱਲੋਂ ਇੰਸਟਾਲ ਕੀਤੇ ਕੰਪੋਨੈਂਟ (ਇੱਕ AKS ਐਕਸਟੈਂਸ਼ਨ)
ਏਜੰਟ ਤੈਨਾਤੀਆਂ ਨੂੰ Kubernetes ਸਰੋਤਾਂ ਵਿੱਚ ਬਦਲਦੇ ਹਨ ਅਤੇ ਉਹਨਾਂ ਤੱਕ ਬੇਨਤੀਆਂ ਪਹੁੰਚਾਉਂਦੇ ਹਨ।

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

ਪੰਜ ਪਛਾਣਾਂ ਜ਼ਿੰਮੇਵਾਰੀਆਂ ਨੂੰ ਵੱਖਰਾ ਰੱਖਦੀਆਂ ਹਨ। ਕਿਹੜੀ ਪਛਾਣ ਕੀ ਕਰਦੀ ਹੈ, ਇਹ ਜਾਣਨ ਨਾਲ
ਡੀਬੱਗ ਕਰਨ ਦੇ ਕਈ ਘੰਟੇ ਬਚਦੇ ਹਨ:

| ਪਛਾਣ | ਉਦੇਸ਼ |
|---|---|
| **ਤੁਸੀਂ (ਓਪਰੇਟਰ)** | ਹੋਸਟਿੰਗ ਸੰਰਚਨਾ ਬਣਾਉਂਦੇ ਹੋ ਅਤੇ ਏਜੰਟ ਤੈਨਾਤ ਕਰਦੇ ਹੋ। ਚੱਲ ਰਹੇ ਏਜੰਟ ਵੱਲੋਂ ਵਰਤੀ ਨਹੀਂ ਜਾਂਦੀ। |
| **ਹੋਸਟਿੰਗ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ** | Foundry ਇਸਦੀ ਵਰਤੋਂ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਵਿੱਚ Foundry ਕੰਪੋਨੈਂਟ ਇੰਸਟਾਲ ਅਤੇ ਪ੍ਰਬੰਧਿਤ ਕਰਨ ਲਈ ਕਰਦਾ ਹੈ। |
| **ਵਰਕਲੋਡ ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ** | ਏਜੰਟ ਵਰਕਲੋਡ ਵੱਲੋਂ ਸੈਸ਼ਨ ਸਨੈਪਸ਼ਾਟ ਸਟੋਰੇਜ ਤੱਕ ਪਹੁੰਚਣ ਲਈ ਵਰਤੀ ਜਾਂਦੀ ਹੈ। |
| **AKS kubelet ਪਛਾਣ** | ਜਦੋਂ ਨੋਡ Azure Container Registry ਤੋਂ ਤੁਹਾਡੀ ਏਜੰਟ ਇਮੇਜ ਖਿੱਚਦਾ ਹੈ ਤਾਂ ਉਸਦੀ ਪ੍ਰਮਾਣਿਕਤਾ ਕਰਦੀ ਹੈ। ਏਜੰਟ ਕੰਟੇਨਰ ਆਪਣੀ ਇਮੇਜ ਖੁਦ ਨਹੀਂ ਖਿੱਚਦਾ। |
| **ਏਜੰਟ ਇੰਸਟੈਂਸ ਪਛਾਣ** | ਤੈਨਾਤ ਕੀਤੇ ਏਜੰਟ ਦੀ ਆਪਣੀ ਪਛਾਣ। ਇਸਨੂੰ ਤੁਹਾਡੇ **ਮਾਡਲ**. |

ਤੱਕ ਪਹੁੰਚ ਚਾਹੀਦੀ ਹੈ। ਹਰ ਸੈਸ਼ਨ ਦੀ ਹੋਮ ਡਾਇਰੈਕਟਰੀ ਨੂੰ ਇੱਕ
ਸਟੋਰੇਜ ਖਾਤੇ **ਵਿੱਚ ਅਰਕਾਈਵ ਕਰਕੇ ਏਜੰਟ ਸੈਸ਼ਨ ਮੁਅੱਤਲ ਅਤੇ ਮੁੜ ਸ਼ੁਰੂ ਕੀਤੇ ਜਾਂਦੇ ਹਨ,**. ਜਿਸਦੀ ਮਲਕੀਅਤ ਤੁਹਾਡੀ ਹੁੰਦੀ ਹੈ। Microsoft ਇਸਦੀ ਸਮੱਗਰੀ ਪ੍ਰਬੰਧਿਤ ਕਰਦਾ ਹੈ, ਜੋ ਬਦਲੀ ਜਾਂ ਮਿਟਾਈ ਜਾ ਸਕਦੀ ਹੈ
ਬਿਨਾਂ ਸੂਚਨਾ ਦਿੱਤੇ। ਇਸਨੂੰ ਪਲੇਟਫਾਰਮ ਦੀ ਸਥਿਤੀ ਸਮਝੋ, ਆਪਣੇ ਡੇਟਾ ਲਈ ਥਾਂ ਨਹੀਂ।

ਪੂਰਾ [ਆਰਕੀਟੈਕਚਰ ਲੇਖ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
ਨੈੱਟਵਰਕ ਪ੍ਰਵਾਹਾਂ, ਅੰਦਰੂਨੀ TLS ਅਤੇ ਸਰਟੀਫਿਕੇਟ ਪ੍ਰਬੰਧਨ ਲਈ ਪੜ੍ਹੋ।

---

## 3. ਬਣਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਸੀਮਾਵਾਂ ਜਾਂਚੋ

ਹੋਸਟ ਕੀਤੇ ਏਜੰਟ ਦੀਆਂ ਕਈ ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਦੋਵੇਂ ਹੋਸਟਿੰਗ ਵਿਕਲਪਾਂ ਉੱਤੇ ਇੱਕੋ ਤਰ੍ਹਾਂ ਕੰਮ ਕਰਦੀਆਂ ਹਨ, ਪਰ ਸਾਰੀਆਂ ਨਹੀਂ। ਯੋਜਨਾ ਬਣਾਓ
ਇਨ੍ਹਾਂ ਫ਼ਰਕਾਂ ਦੇ ਮੁਤਾਬਕ (ਦਸੰਬਰ 2026 ਦੇ ਪੂਰਵਦਰਸ਼ਨ ਅਨੁਸਾਰ ਸਥਿਤੀ; ਹਮੇਸ਼ਾ ਮੁੜ ਜਾਂਚੋ
[ਵਿਸ਼ੇਸ਼ਤਾ ਉਪਲਬਧਤਾ ਲੇਖ](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**ਪੂਰਵਦਰਸ਼ਨ ਵਿੱਚ ਸਮਰਥਿਤ ਨਹੀਂ:**

- **ਸਰੋਤ ਕੋਡ ਤੋਂ ਤੈਨਾਤੀ.** ਪਾਠ 4 ਦਾ `azure.yaml` ਵਰਤਦਾ ਹੈ `codeConfiguration`। AKS ਉੱਤੇ ਤੁਹਾਨੂੰ
  ਇਸਦੀ ਥਾਂ **ਕੰਟੇਨਰ ਇਮੇਜ** ਦੇਣੀ ਲਾਜ਼ਮੀ ਹੈ, ਇਸੇ ਲਈ ਇਸ ਪਾਠ ਦਾ ਆਪਣਾ
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Microsoft 365 Copilot ਅਤੇ Teams ਉੱਤੇ ਸਿੱਧੀ ਪ੍ਰਕਾਸ਼ਨਾ।
- ਸੈਸ਼ਨ ਕੰਪਿਊਟ ਕਮਾਂਡਾਂ ਅਤੇ ਉਘਾੜੇ ਸੈਸ਼ਨ ਪੋਰਟ।
- ਐਗਰੈੱਸ ਲਈ Azure Policy ਗਵਰਨੈਂਸ, ਸ਼ੁਰੂਆਤੀ ਮੈਮੋਰੀ ਸਨੈਪਸ਼ਾਟ ਅਤੇ ਨਿੱਜੀ ਸਕਿਲ ਕੈਟਾਲਾਗ।
- Microsoft Copilot **ਹਾਰਨੈੱਸ**. ਇਹ ਪ੍ਰੋਂਪਟ ਏਜੰਟਾਂ ਲਈ ਰਨਟਾਈਮ ਹੈ (ਵੇਖੋ
  [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ਇਸ ਲਈ ਇਹ ਇੱਥੇ ਲਾਗੂ ਨਹੀਂ ਹੁੰਦਾ।

**ਉਪਲਬਧ, ਪਰ ਕੁਝ ਫ਼ਰਕਾਂ ਨਾਲ:**

- ਇਕੱਠੇ ਚੱਲਣ ਵਾਲੇ ਸੈਸ਼ਨ ਨਿਰਭਰ ਕਰਦੇ ਹਨ **ਤੁਹਾਡੇ ਨੋਡ-ਪੂਲ ਦੀ ਸਮਰੱਥਾ ਉੱਤੇ**, ਕਿਸੇ ਪੱਕੀ ਪਲੇਟਫਾਰਮ ਸੀਮਾ ਉੱਤੇ ਨਹੀਂ।
- ਨੈੱਟਵਰਕ ਐਗਰੈੱਸ ਨੀਤੀ ਉਪਲਬਧ ਹੈ, ਪਰ ਗੁਪਤ-ਜਾਣਕਾਰੀ ਨਾਲ ਜੁੜੇ ਹੈਡਰਾਂ ਲਈ ਨਹੀਂ।
- Terraform ਇਸ ਤਰ੍ਹਾਂ ਕੰਮ ਕਰਦਾ ਹੈ **ਇਕੱਲੇ** Terraform ਵਜੋਂ, ਪਰ ਇਸ ਰਾਹੀਂ ਨਹੀਂ `azd`.
- ਤੀਜੀ-ਧਿਰ ਦੀਆਂ ਰਜਿਸਟਰੀਆਂ (JFrog, Harbor) Kubernetes ਕ੍ਰੈਡੈਂਸ਼ਲ ਪ੍ਰਦਾਤਾ ਰਾਹੀਂ ਕੰਮ ਕਰਦੀਆਂ ਹਨ ਜਿਸਨੂੰ ਤੁਸੀਂ
  ਨੋਡਾਂ ਉੱਤੇ ਇੰਸਟਾਲ ਕਰਦੇ ਹੋ।

**ਜਾਣੀ-ਪਛਾਣੀ ਸਮੱਸਿਆ:** Japan West, Poland Central, Switzerland West, UK West ਅਤੇ West Central US ਵਿੱਚ,
Foundry ਤੋਂ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਵੱਲ ਟ੍ਰੈਫਿਕ **ਜਨਤਕ** ਨੈੱਟਵਰਕ ਵਰਤਦਾ ਹੈ, ਭਾਵੇਂ ਕਸਟਮ ਵਰਚੁਅਲ
ਨੈੱਟਵਰਕ ਹੋਵੇ।

---

## 4. ਕਦਮ 1: ਆਪਣਾ ਕਲੱਸਟਰ ਜਾਂਚੋ

ਜੋ ਕਲੱਸਟਰ ਲਗਭਗ ਠੀਕ ਹੋਵੇ, ਉਹ ਦੇਰ ਨਾਲ ਅਤੇ ਹੌਲੀ-ਹੌਲੀ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ। ਪੂਰਵਦਰਸ਼ਨ ਲਈ ਖ਼ਾਸ ਸੈਟਿੰਗਾਂ ਲੋੜੀਂਦੀਆਂ ਹਨ, ਇਸ ਲਈ
ਪਹਿਲਾਂ ਉਹਨਾਂ ਦੀ ਜਾਂਚ ਕਰੋ। ਇਸ ਪਾਠ ਵਿੱਚ ਸ਼ਾਮਲ ਹੈ [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), ਇੱਕ ਛੋਟਾ ਟੂਲ ਜੋ
ਦਾ ਆਉਟਪੁੱਟ ਪੜ੍ਹਦਾ ਹੈ `az aks show` ਅਤੇ ਹਰੇਕ ਦਰਜ ਲੋੜ ਨੂੰ ਇਸ ਤਰ੍ਹਾਂ ਰਿਪੋਰਟ ਕਰਦਾ ਹੈ **ਪਾਸ**, **ਫੇਲ੍ਹ**
ਜਾਂ **ਚੇਤਾਵਨੀ**.

| ਖੇਤਰ | ਲੋੜ |
|---|---|
| ਕਲੱਸਟਰ | AKS **Standard** (Automatic ਨਹੀਂ), Kubernetes **1.31 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ**, ਪ੍ਰਬੰਧਿਤ ਪਛਾਣ (ਸਰਵਿਸ ਪ੍ਰਿੰਸੀਪਲ ਨਹੀਂ) |
| ਨੈੱਟਵਰਕਿੰਗ | **Azure CNI Overlay** ਜਾਂ **Azure CNI Pod Subnet**, ਨਾਲ **ਨੈੱਟਵਰਕ ਨੀਤੀ** ਸਮਰੱਥ (kubenet ਅਤੇ Azure CNI Node Subnet ਫੇਲ੍ਹ ਹੁੰਦੇ ਹਨ) |
| ਪਛਾਣ | **OIDC ਇਸ਼ੂਅਰ** ਅਤੇ **Workload Identity** ਸਮਰੱਥ |
| ਏਜੰਟ ਪੂਲ | ਇੱਕ ਸਮਰਪਿਤ **User** ਪੂਲ, ਜੋ **Azure Linux** ਉੱਤੇ ਹੋਵੇ ਅਤੇ **`KataVmIsolation`**, ਘੱਟੋ-ਘੱਟ ਇੱਕ ਨੋਡ, ਨੋਡ ਇਮੇਜ `AKSAzureLinux-V3katagen2-202608.14.0` ਜਾਂ ਇਸ ਤੋਂ ਨਵਾਂ, ਅਤੇ ਲੇਬਲ `agents.ai.azure.com/sandbox-node=true` |
| ਸਥਿਤੀ | ਕਲੱਸਟਰ **ਅਤੇ** ਏਜੰਟ ਪੂਲ ਦੋਵੇਂ ਇਹ ਰਿਪੋਰਟ ਕਰਦੇ ਹਨ `Succeeded` |
| ਖੇਤਰ | ਕਲੱਸਟਰ **ਉਸੇ ਖੇਤਰ** ਵਿੱਚ ਹੈ ਜਿਸ ਵਿੱਚ Foundry ਖਾਤਾ ਹੈ, ਅਤੇ ਉਸੇ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ |

ਇਸਨੂੰ ਆਪਣੇ ਕਲੱਸਟਰ ਉੱਤੇ ਚਲਾਓ (ਸਿਰਫ਼ ਪੜ੍ਹਨ ਲਈ, ਇਹ ਕੇਵਲ ਕਾਲ ਕਰਦਾ ਹੈ `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

ਜਾਂ ਇਸਨੂੰ ਸੰਭਾਲੇ ਹੋਏ ਆਉਟਪੁੱਟ ਉੱਤੇ ਚਲਾਓ, ਬਿਲਕੁਲ Azure ਪਹੁੰਚ ਤੋਂ ਬਿਨਾਂ:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

ਇੱਥੇ ਇੱਕ ਕਲੱਸਟਰ ਦੀ ਮਿਸਾਲ ਹੈ ਜਿਸ ਵਿੱਚ ਕੁਝ ਗ਼ਲਤੀਆਂ ਹਨ (ਇਹ ਇੱਕ ਕ੍ਰਿਤ੍ਰਿਮ ਉਦਾਹਰਨ ਹੈ):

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

ਐਗਜ਼ਿਟ ਕੋਡ `0` ਹੁੰਦਾ ਹੈ ਜਦੋਂ ਕੁਝ ਵੀ ਫੇਲ੍ਹ ਨਾ ਹੋਵੇ, `1` ਜਦੋਂ ਕੋਈ ਲੋੜ ਫੇਲ੍ਹ ਹੋਵੇ ਅਤੇ `2` ਜਦੋਂ ਕਲੱਸਟਰ
ਪੜ੍ਹਿਆ ਨਾ ਜਾ ਸਕੇ; ਇਸ ਲਈ ਤੁਸੀਂ ਇਸਨੂੰ ਪਾਈਪਲਾਈਨ ਵਿੱਚ ਵਰਤ ਸਕਦੇ ਹੋ। ਇਹ ਕਦੇ ਵੀ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਜਾਂ ਸਰੋਤ ID ਨਹੀਂ ਛਾਪਦਾ।

> **ਸਫਲ ਨਤੀਜਾ ਲਾਜ਼ਮੀ ਹੈ, ਪਰ ਕਾਫ਼ੀ ਨਹੀਂ.** ਇਹ ਟੂਲ ਨੈੱਟਵਰਕਿੰਗ ਅਤੇ
> ਫਾਇਰਵਾਲ ਨਿਯਮਾਂ, ਅਨੁਮਤੀਆਂ, ਕੋਟੇ ਜਾਂ ਪੂਰਵਦਰਸ਼ਨ ਸਮਰੱਥ ਹੋਣ ਦੀ ਜਾਂਚ ਨਹੀਂ ਕਰਦਾ।

ਕੀ ਤੁਹਾਡੇ ਕੋਲ ਅਨੁਕੂਲ ਕਲੱਸਟਰ ਨਹੀਂ ਹੈ? ਅਧਿਕਾਰਤ ਨਮੂਨਾ ਰਿਪੋਜ਼ਟਰੀ
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ਵਿੱਚ ਇੱਕ `provision_aks` ਸਕ੍ਰਿਪਟ ਹੈ ਜੋ ਕਲੱਸਟਰ ਬਣਾਉਂਦੀ ਹੈ (Azure CNI Overlay, OIDC, Workload Identity
ਅਤੇ Kata ਸੈਂਡਬਾਕਸ ਪੂਲ)। ਇਸਨੂੰ ਇੱਕ ਵਾਰ `-Apply` ਤੋਂ ਬਿਨਾਂ ਚਲਾਓ ਤਾਂ ਜੋ ਪਹਿਲਾਂ ਯੋਜਨਾ ਦੀ ਸਮੀਖਿਆ ਕਰ ਸਕੋ, ਫਿਰ ਚਲਾਓ
ਨਤੀਜੇ ਉੱਤੇ ਪ੍ਰੀਫਲਾਈਟ।

---

## 5. ਕਦਮ 2: ਨੈੱਟਵਰਕਿੰਗ ਅਤੇ ਅਨੁਮਤੀਆਂ ਦੀ ਯੋਜਨਾ ਬਣਾਓ

Foundry ਨੂੰ ਤੁਹਾਡੇ ਕਲੱਸਟਰ ਤੱਕ ਪਹੁੰਚਣਾ ਚਾਹੀਦਾ ਹੈ ਅਤੇ ਤੁਹਾਡੇ ਏਜੰਟਾਂ ਨੂੰ ਆਪਣੀਆਂ ਨਿਰਭਰਤਾਵਾਂ ਤੱਕ। ਇਹਨਾਂ ਉੱਤੇ ਕੰਮ ਕਰੋ
[ਨੈੱਟਵਰਕ ਅਤੇ ਫਾਇਰਵਾਲ ਨਿਯਮਾਂ](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**ਤੋਂ ਪਹਿਲਾਂ** ਕਿ ਤੁਸੀਂ ਸਰੋਤਾਂ ਦੀ ਵਿਵਸਥਾ ਕਰੋ। ਸਭ ਤੋਂ ਅਹਿਮ ਨੁਕਤੇ:

- **ਅੰਦਰ ਵੱਲ.** Foundry ਕਲੱਸਟਰ ਵਿੱਚਲੀ `foundry-router` ਸੇਵਾ ਤੱਕ ਪਹੁੰਚਦਾ ਹੈ। ਨਿੱਜੀ
  ਨੈੱਟਵਰਕਿੰਗ ਵਿੱਚ, Foundry ਡੈਲੀਗੇਟ ਕੀਤੇ ਸਬਨੈੱਟ ਤੋਂ TCP 443 ਦੀ ਆਗਿਆ ਦਿਓ (ਇੱਕ `/27` ਜਾਂ ਇਸ ਤੋਂ ਵੱਡਾ ਸਬਨੈੱਟ
  ਨੂੰ ਡੈਲੀਗੇਟ ਕੀਤਾ `Microsoft.App/environments`) ਇਸਦੇ ਅੰਦਰੂਨੀ ਲੋਡ ਬੈਲੈਂਸਰ ਤੱਕ। ਜੇ ਤੁਹਾਡਾ Foundry
  ਖਾਤਾ ਨਿੱਜੀ ਵਰਚੁਅਲ ਨੈੱਟਵਰਕ ਇੰਜੈਕਸ਼ਨ ਨਹੀਂ ਵਰਤਦਾ (ਅਤੇ ਹੇਠਾਂ ਦਿੱਤੇ ਜਾਣੀ-ਪਛਾਣੀ ਸਮੱਸਿਆ ਵਾਲੇ ਖੇਤਰਾਂ ਵਿੱਚ ਹੋਵੇ),
  ਤਾਂ Foundry **ਜਨਤਕ** ਲੋਡ ਬੈਲੈਂਸਰ ਵਰਤਦਾ ਹੈ: ਇਸਦੇ IP ਤੱਕ TCP 443 ਦੀ ਆਗਿਆ
  `AzureMachineLearning` ਸੇਵਾ ਟੈਗ (`AzureCloud` ਰਾਹੀਂ East US 2 ਅਤੇ Sweden Central ਵਿੱਚ)ਦਿਓ, ਅਤੇ ਇਸਦੇ ਅੱਗੇ
  TLS ਖਤਮ ਕਰਨ ਵਾਲਾ ਪ੍ਰੌਕਸੀ ਜਾਂ ਵੈੱਬ ਐਪਲੀਕੇਸ਼ਨ ਫਾਇਰਵਾਲ ਨਾ ਲਗਾਓ।
- **ਬਾਹਰ ਵੱਲ.** AKS ਐਕਸਟੈਂਸ਼ਨ, Microsoft Container Registry, Microsoft Entra ID,
  ਆਪਣੀ ਰਜਿਸਟਰੀ, ਸੈਸ਼ਨ ਸਨੈਪਸ਼ਾਟ ਸਟੋਰੇਜ, ਟੈਲੀਮੈਟਰੀ ਅਤੇ Foundry ਐਂਡਪੌਇੰਟਾਂ ਨੂੰ ਆਗਿਆ ਦਿਓ।
  AKS ਕੰਟਰੋਲ ਪਲੇਨ, Microsoft Container Registry ਜਾਂ Entra ਸਾਈਨ-ਇਨ ਦੀ TLS ਜਾਂਚ ਨਾ ਕਰੋ।
- **ਇਹਨਾਂ ਐਂਡਪੌਇੰਟਾਂ ਨੂੰ ਰੋਕਣ ਨਾਲ ਸਰੋਤਾਂ ਦੀ ਵਿਵਸਥਾ ਜਾਂ ਐਕਸਟੈਂਸ਼ਨ ਅੱਪਡੇਟ ਸਮਾਂ-ਸੀਮਾ ਤੋਂ ਬਾਹਰ ਹੋ ਸਕਦੇ ਹਨ**, ਇਸ ਲਈ
  ਰੁਕਿਆ ਹੋਇਆ `azd provision` ਅਕਸਰ ਫਾਇਰਵਾਲ ਦੀ ਸਮੱਸਿਆ ਹੁੰਦਾ ਹੈ।

---

## 6. ਕਦਮ 3: ਏਜੰਟ ਅਤੇ ਮੈਨੀਫੈਸਟ ਪੜ੍ਹੋ

ਨਮੂਨਾ ਜਾਣਬੁੱਝ ਕੇ ਛੋਟਾ ਰੱਖਿਆ ਗਿਆ ਹੈ ਤਾਂ ਜੋ **ਹੋਸਟਿੰਗ** ਪਾਠ ਦਾ ਵਿਸ਼ਾ ਹੋਵੇ, ਏਜੰਟ ਨਹੀਂ।

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ਇੱਕ ਆਮ Microsoft Agent Framework ਏਜੰਟ ਹੈ ਜੋ
`ResponsesHostServer`ਵੱਲੋਂ ਸੇਵਾ ਦਿੱਤਾ ਜਾਂਦਾ ਹੈ, ਬਿਲਕੁਲ ਪਾਠ 4 ਵਾਂਗ। ਸਿਰਫ਼ ਇੱਕ ਟੂਲ ਵਾਧੂ ਹੈ,
`describe_runtime`ਜੋ ਜਵਾਬ ਦੇ ਰਹੀ ਪ੍ਰਕਿਰਿਆ ਬਾਰੇ ਜਾਣਕਾਰੀ ਦਿੰਦਾ ਹੈ (ਹੋਸਟ ਦਾ ਨਾਮ, Python ਵਰਜਨ
ਅਤੇ ਕੀ Kubernetes ਸੇਵਾ ਵੇਰੀਏਬਲ ਮੌਜੂਦ ਹਨ)। ਹਦਾਇਤਾਂ ਮਾਡਲ ਨੂੰ ਰਿਪੋਰਟ ਕਰਨ ਲਈ ਕਹਿੰਦੀਆਂ ਹਨ
ਸਿਰਫ਼ ਉਹੀ ਜੋ ਟੂਲ ਵਾਪਸ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਏਜੰਟ ਕਦੇ ਵੀ *ਦਾਅਵਾ ਕਰਦਾ* ਬਿਨਾਂ ਸਬੂਤ ਦੇ ਕਿ ਇਹ AKS 'ਤੇ ਚੱਲਦਾ ਹੈ।

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** ਇਮੇਜ ਬਣਾਉਂਦੀ ਹੈ। ਇੱਕ hosted-agent image ਨੂੰ ਸੁਣਨਾ ਚਾਹੀਦਾ ਹੈ
ਪੋਰਟ **8088** ਅਤੇ ਜਵਾਬ ਦੇਣਾ ਚਾਹੀਦਾ ਹੈ `/readiness`, ਜਿਵੇਂ Lesson 4 ਵਾਲੀ ਕਰਦੀ ਹੈ।

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** ਉਹ ਥਾਂ ਹੈ ਜਿੱਥੇ BYO AKS ਆਉਂਦਾ ਹੈ। ਤਿੰਨ ਹਿੱਸੇ ਮਹੱਤਵਪੂਰਨ ਹਨ:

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

- `agentHosting.clusterResourceId` ਦੱਸਦਾ ਹੈ `azd` ਕਿ Foundry project ਨੂੰ ਕਿਸ cluster ਨਾਲ ਜੋੜਨਾ ਹੈ।
  ਇਸ ਤੋਂ ਬਿਨਾਂ, `azd` ਉਹ ਕਨੈਕਸ਼ਨ ਨਹੀਂ ਬਣਾਉਂਦਾ। (ਜੇ ਤੁਸੀਂ Foundry resource ਬਣਾਉਂਦੇ ਹੋ
  ਅਤੇ ਚੁਣਦੇ ਹੋ **Connected AKS cluster**, ਤਾਂ portal ਕਨੈਕਸ਼ਨ ਬਣਾ ਦਿੰਦਾ ਹੈ ਅਤੇ ਤੁਸੀਂ
  ਇਹ block ਹਟਾ ਦਿਓ।)
- `docker` ਨਾਲ `remoteBuild: true` ਇੱਕ **container**. ਕੋਈ `codeConfiguration`,
  ਨਹੀਂ ਹੈ, ਕਿਉਂਕਿ AKS 'ਤੇ source deployment ਸਮਰਥਿਤ ਨਹੀਂ ਹੈ।
- ਮਾਡਲ deployment `gpt-5.1`ਕੋਰਸ ਦਾ ਮਿਆਰੀ ਵਿਕਲਪ ਹੈ। ਅਧਿਕਾਰਤ Microsoft sample
  `gpt-oss-120b` ਦੀ ਵਰਤੋਂ ਕਰਦਾ ਹੈ ਅਤੇ ਇਸ ਲਈ client libraries ਬਦਲਦਾ ਹੈ; ਇਹ sample ਉਹੀ
  `FoundryChatClient` ਵਰਤਦਾ ਹੈ ਜੋ ਕੋਰਸ ਦੇ ਬਾਕੀ ਹਿੱਸੇ ਵਿੱਚ ਹੈ।

> **ਨੋਟ.** Foundry account ਅਤੇ AKS cluster **ਇੱਕੋ region** ਅਤੇ ਇੱਕੋ
> subscription ਵਿੱਚ ਹੋਣੇ ਚਾਹੀਦੇ ਹਨ। `AZURE_LOCATION` ਨੂੰ cluster ਦੇ region 'ਤੇ ਸੈੱਟ ਕਰੋ।

---

## 7. ਕਦਮ 4: ਪ੍ਰੋਵੀਜ਼ਨ ਅਤੇ ਡਿਪਲੌਇ ਕਰੋ

ਇਹ ਕਮਾਂਡਾਂ ਇੱਥੋਂ ਚਲਾਓ `lesson-8-hosted-agents-on-aks`. ਇਹਨਾਂ ਨਾਲ ਬਿਲ ਲੱਗਣ ਵਾਲੇ resources ਬਣਦੇ ਹਨ।
placeholder ਨੂੰ ਆਪਣੇ ਮੁੱਲਾਂ ਨਾਲ ਬਦਲੋ ਅਤੇ **ਉਹਨਾਂ ਨੂੰ ਕਦੇ ਵੀ commit ਨਾ ਕਰੋ**; `azd` ਵਾਤਾਵਰਨ ਦੇ ਮੁੱਲਾਂ ਨੂੰ
ਇੱਕ git-ignored `.azure/` ਫੋਲਡਰ ਵਿੱਚ ਸੰਭਾਲਦਾ ਹੈ।

**1. ਉਹਨਾਂ shell ਵਿੱਚ preview ਚਾਲੂ ਕਰੋ ਜਿਸ ਵਿੱਚ `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**ਇੱਕ environment ਬਣਾਓ ਅਤੇ ਇਸਨੂੰ ਆਪਣੇ cluster ਨਾਲ ਜੋੜੋ:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Foundry ਦਾ ਪ੍ਰੋਵੀਜ਼ਨ ਕਰੋ (account, project, model ਅਤੇ AKS connection)ਫਿਰ agent ਨੂੰ deploy ਕਰੋ:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

ਜਦੋਂ JSON ਵਿੱਚ `instance_identity.principal_id`ਹੋਵੇ ਤਾਂ ਅੱਗੇ ਵਧੋ। ਇਹ **agent instance
ਦੀ ਪਛਾਣ** ਹੈ, ਜੋ ਕਦਮ 2 ਤੋਂ ਆਈ ਹੈ।

**4. Agent ਨੂੰ model ਤੱਕ ਪਹੁੰਚ ਦਿਓ.** extension ਤੁਹਾਡੇ ਲਈ ਇਹ role ਨਹੀਂ ਦਿੰਦਾ। ਵਰਤੋ
ਦਾ **agent instance** principal, hosting ਜਾਂ workload identity ਨਹੀਂ, ਅਤੇ ਇਸਨੂੰ ਉਸ
Foundry account ਤੱਕ ਸੀਮਿਤ ਕਰੋ ਜਿਸ ਵਿੱਚ model deployment ਹੈ:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. ਤਿਆਰੀ ਦੀ ਜਾਂਚ ਕਰੋ ਅਤੇ agent ਨਾਲ ਗੱਲ ਕਰੋ:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

ਦੂਜੇ ਜਵਾਬ ਵਿੱਚ `ORCHID`ਸ਼ਾਮਲ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ, ਜਿਸ ਤੋਂ ਪਤਾ ਲੱਗਦਾ ਹੈ ਕਿ Foundry session ਨੇ
ਗੱਲਬਾਤ `azd ai agent doctor` ਦੀ ਜਾਂਚ ਨਹੀਂ ਕਰਦਾ, ਇਸ ਲਈ invoke ਹੀ ਅਸਲ ਜਾਂਚ ਹੈ।
Role assignments ਨੂੰ ਲਾਗੂ ਹੋਣ ਵਿੱਚ ਕੁਝ ਮਿੰਟ ਲੱਗ ਸਕਦੇ ਹਨ; ਜੇ ਪਹਿਲੀ call
authorization error ਨਾਲ ਅਸਫਲ ਹੋਵੇ, ਤਾਂ ਉਡੀਕ ਕਰੋ ਅਤੇ ਮੁੜ ਕੋਸ਼ਿਸ਼ ਕਰੋ।

---

## 8. ਕਦਮ 5: ਪੁਸ਼ਟੀ ਕਰੋ ਅਤੇ ਪ੍ਰਬੰਧਨ ਕਰੋ

ਇਹ ਵਰਤੋ **ਸਿਰਫ਼ ਪੜ੍ਹਨ ਵਾਲੀਆਂ** ਕਮਾਂਡਾਂ, ਇਹ ਦੇਖਣ ਲਈ ਕਿ Foundry ਨੇ ਤੁਹਾਡੇ agent ਨੂੰ ਕਿਵੇਂ ਰੱਖਿਆ ਹੈ। Foundry ਇਹਨਾਂ
resources ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਦਾ ਹੈ, ਇਸ ਲਈ ਸਿਰਫ਼ ਦੇਖੋ, ਬਦਲੋ ਨਾ।

ਤਿੰਨ Kubernetes tools (`az aks get-credentials`, `kubelogin` ਅਤੇ `kubectl`) ਸਭ ਨੂੰ ਇਹ ਵਰਤਣਾ ਲਾਜ਼ਮੀ ਹੈ
ਇੱਕੋ **kubeconfig ਫਾਈਲ**. ਇਹ ਪਾਠ ਇੱਕ ਵੱਖਰੀ ਫਾਈਲ ਵਰਤਦਾ ਹੈ ਤਾਂ ਜੋ ਕਮਾਂਡਾਂ ਤੁਹਾਡੇ
ਹੋਰ cluster contexts ਨੂੰ ਨਾ ਬਦਲ ਸਕਣ, ਅਤੇ `KUBECONFIG` ਸੈੱਟ ਕਰਦਾ ਹੈ
ਤਾਂ ਜੋ ਹਰ tool ਇਸਨੂੰ ਲੱਭ ਸਕੇ। ਵਾਤਾਵਰਨ ਵੇਰੀਏਬਲ ਸਿਰਫ਼ ਮੌਜੂਦਾ shell ਲਈ ਰਹਿੰਦਾ ਹੈ, ਇਸ ਲਈ ਇਹ ਸਾਰੀਆਂ ਕਮਾਂਡਾਂ ਇੱਕੋ session ਵਿੱਚ ਚਲਾਓ।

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

namespace ਸੂਚੀ ਵਿੱਚ, ਲੱਭੋ `foundry-system` ਅਤੇ ਆਪਣੇ project ਦਾ namespace।
`foundry-router` service ਕੋਲ load balancer IP ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ (ਇਸ ਦੀ ਬਜਾਏ `<pending>`) ਅਤੇ ਇਸਦਾ pod
ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ `Ready`. `.azure/` ਫੋਲਡਰ git-ignored ਹੈ, ਇਸ ਲਈ kubeconfig ਕਦੇ ਵੀ commit ਵਿੱਚ ਨਹੀਂ ਆਉਂਦੀ।

ਏਜੰਟ ਦੇ ਆਪਣੇ logs ਨੂੰ Foundry ਰਾਹੀਂ ਪੜ੍ਹੋ; ਇਸ ਲਈ `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

AKS 'ਤੇ observability ਦੀਆਂ ਦੋ ਪਰਤਾਂ ਹਨ। Foundry ਰਿਕਾਰਡ ਕਰਦਾ ਹੈ **service-side invocation traces** ਨੂੰ
ਤੁਹਾਡੇ project ਨਾਲ ਜੁੜੇ Application Insights resource ਵਿੱਚ। **ਤੁਸੀਂ** node,
Kubernetes, network, registry ਅਤੇ storage ਦੀ ਸਿਹਤ, ਅਤੇ ਤੁਹਾਡੇ ਵੱਲੋਂ ਚਲਾਏ ਜਾਂਦੇ ਕਿਸੇ ਵੀ OpenTelemetry collector ਲਈ ਜ਼ਿੰਮੇਵਾਰ ਹੋ।

**ਸਮੱਸਿਆ-ਨਿਵਾਰਨ**

| ਲੱਛਣ | ਜਾਂਚ |
|---|---|
| `azd provision` ਜਾਂ extension ਦੀ ਸਥਾਪਨਾ ਸਮਾਂ-ਸੀਮਾ ਪਾਰ ਕਰ ਜਾਂਦੀ ਹੈ | AKS extension ਅਤੇ Microsoft Container Registry endpoints ਲਈ outbound ਨਿਯਮ |
| `azd provision` ਇਜਾਜ਼ਤ ਦੀ ਗਲਤੀ ਨਾਲ ਅਸਫਲ ਹੁੰਦਾ ਹੈ | ਤੁਹਾਨੂੰ Owner, ਜਾਂ Contributor ਦੇ ਨਾਲ Role Based Access Control Administrator ਦੀ ਲੋੜ ਹੈ। ਨਹੀਂ ਤਾਂ ਕਿਸੇ administrator ਨੂੰ ਕਹੋ ਕਿ ਉਹ [resources ਨੂੰ ਹੱਥੀਂ ਤਿਆਰ ਕਰੇ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke ਮਾਡਲ authorization ਗਲਤੀ ਨਾਲ ਅਸਫਲ ਹੁੰਦਾ ਹੈ | role ਇਸ ਉੱਤੇ ਦਿੱਤਾ ਗਿਆ ਹੈ **agent instance** principal ਨੂੰ ਅਤੇ **model-hosting account**; ਲਈ ਲਾਗੂ ਹੋਣ ਦੀ ਉਡੀਕ ਕਰੋ |
| ਹਾਲੇ ਤੱਕ `instance_identity.principal_id` ਨਹੀਂ | Deployment ਹਾਲੇ ਪੂਰਾ ਨਹੀਂ ਹੋਇਆ। ਉਡੀਕ ਕਰੋ, ਫਿਰ ਮੁੜ ਚਲਾਓ `azd ai agent show --output json` ਅਤੇ `azd ai agent doctor` |
| Foundry cluster ਤੱਕ ਨਹੀਂ ਪਹੁੰਚ ਸਕਦਾ | `foundry-router` ਕੋਲ load balancer IP ਹੈ, inbound ਨਿਯਮ ਉਸ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੈ, ਅਤੇ region ਜਾਣੀਆਂ-ਪਛਾਣੀਆਂ ਸਮੱਸਿਆਵਾਂ ਦੀ ਸੂਚੀ ਵਿੱਚ ਨਹੀਂ ਹੈ |
| AKS setting ਨੂੰ `azd` | ਵੱਲੋਂ ਪਛਾਣਿਆ ਨਹੀਂ ਗਿਆ `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` ਨੂੰ **ਉਸ** shell ਵਿੱਚ ਸੈੱਟ ਕੀਤਾ ਹੈ, ਅਤੇ ਤੁਹਾਡੀ `microsoft.foundry` extension BYO AKS ਦਾ ਸਮਰਥਨ ਕਰਦੀ ਹੈ (ਅਧਿਕਾਰਤ sample ਦੱਸਦਾ ਹੈ ਕਿ ਮਿਆਰੀ bundle ਵਿੱਚ ਹਾਲੇ preview ਸਮਰੱਥਾ ਸ਼ਾਮਲ ਨਾ ਹੋਵੇ) |
| `kubectl` ਗਲਤ cluster ਦਿਖਾਉਂਦਾ ਹੈ ਜਾਂ ਤੁਹਾਨੂੰ ਸਾਈਨ ਇਨ ਕਰਨ ਲਈ ਕਹਿੰਦਾ ਹੈ | `KUBECONFIG` ਇਸ ਪਾਠ ਦੀ ਫਾਈਲ ਵੱਲ ਇਸ਼ਾਰਾ ਕਰਦਾ ਹੈ **ਇਸ shell ਵਿੱਚ**. ਚਲਾਓ `kubectl config current-context`, ਫਿਰ ਚਲਾਓ `kubelogin convert-kubeconfig -l azurecli` ਦੁਬਾਰਾ |

ਵਧੇਰੇ ਡੂੰਘੀ ਜਾਂਚ ਲਈ ਅਧਿਕਾਰਤ
[ਸਮੱਸਿਆ-ਨਿਵਾਰਨ ਗਾਈਡ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
ਵੇਖੋ।

pull-request ਮੁਲਾਂਕਣ ਗੇਟਾਂ, smoke tests ਅਤੇ agent versions ਦੇ ਪੜਾਅਵਾਰ promotion ਲਈ ਵੇਖੋ
[ਪਾਠ 13: CI/Agents ਲਈ CD](../lesson-13-agent-cicd/README.md).

pull-request ਮੁਲਾਂਕਣ ਗੇਟਾਂ, smoke tests ਅਤੇ agent versions ਦੇ ਪੜਾਅਵਾਰ promotion ਲਈ ਵੇਖੋ
[ਪਾਠ 13: CI/Agents ਲਈ CD](../lesson-13-agent-cicd/README.md).

---

## 9. ਸਫ਼ਾਈ ਕਰੋ

AKS nodes, registry, storage ਅਤੇ model deployment ਦਾ ਖਰਚਾ ਉਦੋਂ ਤੱਕ ਜਾਰੀ ਰਹੇਗਾ ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ
ਉਹਨਾਂ ਨੂੰ ਮਿਟਾਉਂਦੇ ਨਹੀਂ। ਕੰਮ ਪੂਰਾ ਹੋਣ 'ਤੇ, ਆਪਣੀ ਸੰਸਥਾ ਦੀ ਮਨਜ਼ੂਰਸ਼ੁਦਾ ਪ੍ਰਕਿਰਿਆ ਦੀ ਪਾਲਣਾ ਕਰੋ, ਉਦਾਹਰਨ ਲਈ ਉਸ
resource group ਨੂੰ ਮਿਟਾ ਕੇ ਜਿਸ ਵਿੱਚ Foundry resources ਹਨ:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

ਜੇ ਤੁਸੀਂ ਇਹ ਪਾਠ ਕਰਨ ਲਈ AKS cluster ਬਣਾਇਆ ਸੀ, ਤਾਂ ਉਸਨੂੰ ਵੱਖਰੇ ਤੌਰ 'ਤੇ ਮਿਟਾਓ ਅਤੇ ਸਥਾਨਕ
kubeconfig ਹਟਾ ਦਿਓ ਤਾਂ ਜੋ ਕੋਈ cluster credentials ਬਾਕੀ ਨਾ ਰਹਿਣ। ਉਹ resources ਨਾ ਮਿਟਾਓ ਜਿਨ੍ਹਾਂ ਦੇ ਤੁਸੀਂ ਮਾਲਕ ਨਹੀਂ ਹੋ।

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## ਔਫਲਾਈਨ ਹਿੱਸਿਆਂ ਦੀ ਜਾਂਚ ਕਰੋ

repository ਦੇ root ਤੋਂ:

```bash
python -m unittest -v tests.test_aks_hosting
```

ਟੈਸਟ ਹਰ preflight ਲੋੜ ਦੀ ਜਾਂਚ ਕਰਦੇ ਹਨ (ਅਤੇ ਇਹ ਵੀ ਕਿ ਹਰ ਇੱਕ ਅਸਫਲ ਹੋ ਸਕਦੀ ਹੈ), Azure CLI ਅਤੇ
ARM REST property ਦੇ ਨਾਮ, ਇਹ ਕਿ report ਕਦੇ resource IDs ਨਹੀਂ ਛਾਪਦੀ, manifest ਦੀਆਂ ਲਾਜ਼ਮੀ ਸ਼ਰਤਾਂ
(AKS ਨਾਲ ਕਨੈਕਟ ਕਰਦਾ ਹੈ, container deploy ਕਰਦਾ ਹੈ, `codeConfiguration`)ਨਹੀਂ, ਅਤੇ ਇਹ ਕਿ agent ਸ਼ੁਰੂ ਹੋ ਕੇ ਜਵਾਬ ਦਿੰਦਾ ਹੈ
`/readiness` ਪ੍ਰਕਿਰਿਆ ਅੰਦਰ। CI ਇਹ ਵੀ ਚਲਾਉਂਦਾ ਹੈ `azd ai agent doctor --local-only` manifest 'ਤੇ।

---

## ਅਭਿਆਸ

1. **ਗਲਤੀ ਲੱਭੋ.** ਦਾ ਨਤੀਜਾ ਸੰਭਾਲੋ `az aks show` ਇੱਕ test cluster ਲਈ ਅਤੇ preflight ਚਲਾਓ।
   ਹਰ ਅਸਫਲ ਜਾਂਚ ਨੂੰ ਠੀਕ ਕਰੋ, ਜਾਂ ਸਮਝਾਓ ਕਿ ਮੌਜੂਦਾ cluster 'ਤੇ ਤੁਸੀਂ ਇਸਨੂੰ ਕਿਉਂ ਨਹੀਂ ਬਦਲ ਸਕਦੇ।
2. **ਇੱਕ ਹੋਸਟ ਚੁਣੋ.** ਲਈ (ਇੱਕ) hackathon demo, (ਇੱਕ) ਅਜਿਹੇ ਬੈਂਕ ਲਈ ਜਿਸਦੀ ਨੀਤੀ ਅਨੁਸਾਰ ਸਾਰੀ compute
   ਉਸਦੀ ਆਪਣੀ subscription ਦੇ Kubernetes ਵਿੱਚ ਹੋਣੀ ਲਾਜ਼ਮੀ ਹੈ, ਅਤੇ (ਇੱਕ) ਅਜਿਹੀ ਟੀਮ ਲਈ ਜਿਸ ਕੋਲ Kubernetes ਦੀ ਮੁਹਾਰਤ ਨਹੀਂ ਹੈ, ਇਹਨਾਂ ਵਿੱਚੋਂ ਚੁਣੋ
   Foundry-ਪ੍ਰਬੰਧਿਤ hosting ਅਤੇ ਆਪਣੇ AKS cluster ਵਿਚਕਾਰ, ਅਤੇ ਆਪਣੇ ਫ਼ੈਸਲੇ ਦਾ ਕਾਰਨ ਦੱਸੋ।
3. **manifest ਪੜ੍ਹੋ.** ਵਿੱਚ `azure.yaml`, ਉਹ ਲਾਈਨ ਲੱਭੋ ਜੋ ਤੈਅ ਕਰਦੀ ਹੈ ਕਿ agent ਕਿੱਥੇ ਚੱਲਦਾ ਹੈ। ਜੇ ਤੁਸੀਂ ਇਸਨੂੰ ਮਿਟਾ ਦਿਓ ਤਾਂ ਉਸੇ
   ਦਾ ਕੀ `azure.yaml` ਹੋਵੇਗਾ?
4. **ਪਛਾਣਾਂ ਦਾ ਨਕਸ਼ਾ ਬਣਾਓ.** ਹਰ ਕਦਮ ਲਈ (image pull, session snapshot, model call,
   Foundry extension ਸਥਾਪਤ ਕਰਨਾ)ਲਈ, ਦੱਸੋ ਕਿ ਇਹ ਕੰਮ ਕਿਹੜੀ ਪਛਾਣ ਕਰਦੀ ਹੈ।
5. **Lesson 4 ਦੇ agent ਨੂੰ ਬਦਲੋ.** Lesson 4 ਦੇ `azure.yaml` ਨੂੰ deploy ਕਰਨ ਲਈ ਤੁਹਾਨੂੰ ਕੀ ਬਦਲਣਾ ਪਵੇਗਾ
   ਉਸਦੇ agent ਨੂੰ AKS 'ਤੇ, ਅਤੇ Lesson 4 ਦੀਆਂ ਕਿਹੜੀਆਂ ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਤੁਸੀਂ ਗੁਆ ਬੈਠੋਗੇ?

---

## ਸਰੋਤ

- [ਆਪਣੇ AKS cluster 'ਤੇ hosted agent (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [ਤੁਰੰਤ ਸ਼ੁਰੂਆਤ: hosted agent ਨੂੰ AKS 'ਤੇ deploy ਕਰੋ (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [ਪੂਰਵ-ਲੋੜਾਂ ਅਤੇ AKS ਦੀਆਂ ਲੋੜਾਂ (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [ਆਰਕੀਟੈਕਚਰ ਅਤੇ resources (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਦੀ ਉਪਲਬਧਤਾ ਅਤੇ ਸੀਮਾਵਾਂ (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [BYO-AKS ਲਈ network ਅਤੇ firewall ਨਿਯਮ ਸੰਰਚਿਤ ਕਰੋ (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [ਆਪਣੇ AKS cluster 'ਤੇ hosted agents ਲਈ resources ਹੱਥੀਂ ਤਿਆਰ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [ਆਪਣੇ AKS cluster 'ਤੇ hosted agents ਦੀਆਂ ਸਮੱਸਿਆਵਾਂ ਦਾ ਨਿਪਟਾਰਾ ਕਰੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [ਅਧਿਕਾਰਤ sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service ਵਿੱਚ hosted agents](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service ਦਸਤਾਵੇਜ਼](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->