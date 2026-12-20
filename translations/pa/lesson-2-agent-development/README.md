# ਪਾਠ 2: ਏਜੰਟ ਵਿਕਾਸ

ਪਾਠ 1 ਵਿੱਚ ਤੁਸੀਂ ਆਨਬੋਰਡਿੰਗ ਸਵਾਲਾਂ ਨੂੰ ਟੂਲਾਂ ਨਾਲ ਜੋੜਿਆ ਸੀ। ਇੱਥੇ ਤੁਸੀਂ ਆਪਣਾ ਪਹਿਲਾ ਲੋਕਲ ਏਜੰਟ ਕਨਫਿਗਰ ਕਰੋਗੇ, ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਦੇ ਆਧਾਰ ’ਤੇ ਜਵਾਬ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋਗੇ ਅਤੇ ਦੇਖੋਗੇ ਕਿ ਕੋਆਰਡੀਨੇਟਰ ਕਿਸੇ ਬੇਨਤੀ ਨੂੰ ਮਾਹਰ ਏਜੰਟ ਤੱਕ ਕਿਵੇਂ ਪਹੁੰਚਾਉਂਦਾ ਹੈ।

## ਟੂਲ ਅਤੇ ਸੈੱਟਅੱਪ ਹਦਾਇਤਾਂ

### Microsoft Foundry

ਇਹ ਨਮੂਨੇ ਤੁਹਾਡੀ Python ਪ੍ਰਕਿਰਿਆ ਵਿੱਚ ਚੱਲਦੇ ਹਨ ਅਤੇ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ਨੂੰ ਮਾਡਲ ਇਨਫਰੈਂਸ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਟੂਲਾਂ ਲਈ ਵਰਤਦੇ ਹਨ। ਉਨ੍ਹਾਂ ਦਾ DevUI ਖੋਲ੍ਹਣ ਨਾਲ ਏਜੰਟ ਡਿਪਲੌਇ ਨਹੀਂ ਹੁੰਦਾ। ਸੁਨੇਹੇ ਭੇਜਣ ਅਤੇ ਫ਼ਾਈਲਾਂ ਸਟੋਰ ਕਰਨ ਦੇ ਖ਼ਰਚੇ ਲੱਗ ਸਕਦੇ ਹਨ।

### OpenAI ਮਾਡਲ

ਇਸ ਕੋਰਸ ਦੇ ਏਜੰਟ ਕੋਡ ਨਮੂਨੇ, [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

ਵਿੱਚ OpenAI ਮਾਡਲ ਵਰਤਣ ਲਈ ਸੈੱਟ ਕੀਤੇ ਗਏ ਹਨ। [Microsoft Foundry ਸਰੋਤ ਸੈੱਟ ਅੱਪ ਕਰੋ](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ਚੈਟ ਲਈ `gpt-5.1` ਨੂੰ ਡਿਪਲੌਇ ਕਰਨ ਲਈ `gpt-5-codex` ਵੀ ਉਸੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਡਿਪਲੌਇ ਕਰੋ। **ਡਿਪਲੌਇਮੈਂਟ ਦੇ ਨਾਂ**, ਦਰਜ ਕਰੋ; ਇਹ ਮਾਡਲਾਂ ਦੇ ਨਾਂ ਤੋਂ ਵੱਖਰੇ ਹੋ ਸਕਦੇ ਹਨ।

### Microsoft Agent Framework

ਜਿਵੇਂ ਪਹਿਲਾਂ ਦੱਸਿਆ ਗਿਆ ਸੀ, ਅਸੀਂ [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ਦੀ ਵਰਤੋਂ ਆਪਣੇ AI ਏਜੰਟ ਬਣਾਉਣ ਅਤੇ ਉਨ੍ਹਾਂ ਦਾ ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ ਕਰਨ ਲਈ ਕਰਾਂਗੇ।

ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ, **Python 3.12 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ ਸੰਸਕਰਣ** ਵਰਤ ਕੇ ਇੱਕ ਵਰਚੁਅਲ ਵਾਤਾਵਰਨ ਬਣਾਓ ਅਤੇ ਇਸਨੂੰ ਐਕਟੀਵੇਟ ਕਰੋ। ਫਿਰ ਕੋਰਸ ਦੇ ਪਿੰਨ ਕੀਤੇ ਪੈਕੇਜ ਇੰਸਟਾਲ ਕਰੋ:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure ਨਾਲ ਪ੍ਰਮਾਣੀਕਰਨ ਕਰੋ

ਏਜੰਟ ਤੁਹਾਡੇ Azure CLI ਕ੍ਰੈਡੈਂਸ਼ਲਾਂ ਦੀ ਵਰਤੋਂ ਕਰਕੇ Microsoft Foundry ਨਾਲ ਪ੍ਰਮਾਣੀਕਰਨ ਕਰਦੇ ਹਨ
(`AzureCliCredential`)ਇਸ ਲਈ ਕੋਈ ਵੀ ਨਮੂਨਾ ਚਲਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਸਾਈਨ ਇਨ ਕਰਨਾ ਲਾਜ਼ਮੀ ਹੈ:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

ਯਕੀਨੀ ਬਣਾਓ ਕਿ ਤੁਹਾਡੇ ਖਾਤੇ ਕੋਲ Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ **Foundry User** ਦੀ ਭੂਮਿਕਾ ਹੈ, ਤਾਂ ਜੋ ਇਹ ਏਜੰਟ ਬਣਾ
ਅਤੇ ਟੈਸਟ ਕਰ ਸਕੇ। ਪਹਿਲਾਂ ਇਸ ਭੂਮਿਕਾ ਦਾ ਨਾਂ **Azure AI User**; ਸੀ; ਇਸਦਾ ਰੋਲ ID ਅਤੇ ਮੁੱਖ
ਇਜਾਜ਼ਤਾਂ ਨਹੀਂ ਬਦਲੀਆਂ। ਵੇਖੋ [Foundry ਦੀ ਭੂਮਿਕਾ-ਆਧਾਰਿਤ ਪਹੁੰਚ ਨਿਯੰਤਰਣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ਜੇ ਨਾਂ ਬਦਲਣ ਦੀ ਪ੍ਰਕਿਰਿਆ ਦੌਰਾਨ ਪੋਰਟਲ ਵਿੱਚ ਪੁਰਾਣਾ ਨਾਂ ਅਜੇ ਵੀ ਦਿਖਾਈ ਦੇ ਰਿਹਾ ਹੋਵੇ।

### .env ਵੇਰੀਏਬਲ ਸੈੱਟ ਅੱਪ ਕਰੋ

ਇਸ ਕੋਰਸ ਦੇ ਕੋਡ ਨਮੂਨੇ ਚਲਾਉਣ ਲਈ, ਤੁਹਾਨੂੰ ਇਸ ਪ੍ਰੋਜੈਕਟ ਦੀ ਰੂਟ ਡਾਇਰੈਕਟਰੀ ਵਿੱਚ ਇੱਕ `.env` ਫ਼ਾਈਲ ਬਣਾਉਣੀ ਪਵੇਗੀ। 

ਇਸਨੂੰ ਆਸਾਨ ਬਣਾਉਣ ਲਈ, ਤੁਸੀਂ ਦਿੱਤੀ ਗਈ `.env.example` ਫ਼ਾਈਲ ਦੀ ਨਕਲ ਕਰ ਸਕਦੇ ਹੋ:

```bash
cp .env.example .env
``` 

ਇਹ ਡਿਪਲੌਇਮੈਂਟ ਸੈਟਿੰਗਾਂ ਭਰੋ:

| ਵੇਰੀਏਬਲ | ਇਹ ਕੀ ਹੈ | ਇਹ ਕਿੱਥੇ ਮਿਲੇਗਾ |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | ਤੁਹਾਡੇ Foundry **ਪ੍ਰੋਜੈਕਟ ਦਾ** ਐਂਡਪੌਇੰਟ, ਜਿਸਦਾ ਅੰਤ `/api/projects/<project>` | Foundry ਪੋਰਟਲ → ਤੁਹਾਡਾ ਪ੍ਰੋਜੈਕਟ → **Overview** → *Endpoints* |
| `FOUNDRY_MODEL` | ਉਸ ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ ਦਾ ਨਾਂ ਜਿਸ ’ਤੇ ਤੁਹਾਡੇ ਏਜੰਟ ਚੱਲਦੇ ਹਨ (ਉਦਾਹਰਨ ਲਈ `gpt-5.1`) | Foundry ਪੋਰਟਲ → **Models + endpoints** |
| `FOUNDRY_CODING_MODEL` | ਕੋਡਿੰਗ ਲਈ ਵਰਤਿਆ ਜਾਣ ਵਾਲਾ ਡਿਪਲੌਇਮੈਂਟ (ਮੂਲ ਰੂਪ ਵਿੱਚ `gpt-5-codex`) | ਉਹੀ ਪ੍ਰੋਜੈਕਟ → **Models + endpoints** |

### ਕਰਮਚਾਰੀ ਵੈਕਟਰ ਸਟੋਰ ਬਣਾਓ

ਕਰਮਚਾਰੀ ਏਜੰਟ, ਹੈਂਡਆਫ਼ ਵਰਕਫ਼ਲੋ ਅਤੇ ਪਾਠ 3,
Microsoft Foundry **ਵਿੱਚ ਰੱਖੀ ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਨੂੰ ਖੋਜਣ ਲਈ ਵੈਕਟਰ ਸਟੋਰ**. ਇਸਨੂੰ ਇੱਕ ਵਾਰ ਬਣਾਓ ਅਤੇ ਇਸ ਵੱਲੋਂ ਦਿਖਾਈ ID ਨੂੰ ਆਪਣੀ `.env`
ਵਿੱਚ `VECTOR_STORE_ID` (ਵਜੋਂ ਕਾਪੀ ਕਰੋ। ਇਸਨੂੰ ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ ਚਲਾਓ, ਤਾਂ ਜੋ ਇਹ ਤੁਹਾਡਾ `.env`):

```bash
python setup_vector_store.py
```

ਦੋਵੇਂ ਸੈੱਟਅੱਪ ਐਂਟਰੀ ਪੁਆਇੰਟ ਇੱਕੋ [`data/employees.md`](../data/employees.md) ਨਵੇਂ ਸਟੋਰ ਵਿੱਚ ਅੱਪਲੋਡ ਕਰਦੇ ਹਨ; ਇਨ੍ਹਾਂ ਵਿੱਚੋਂ ਸਿਰਫ਼ ਇੱਕ ਚਲਾਓ। ਜੇ ਤੁਸੀਂ ਆਪਣਾ ਸਟੋਰੇਜ ਖਾਤਾ ਵਰਤਦੇ ਹੋ, ਤਾਂ [ਫ਼ਾਈਲ ਖੋਜ ਦੀਆਂ ਇਜਾਜ਼ਤਾਂ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)ਜਾਂਚੋ, ਜਿਸ ਵਿੱਚ **Storage Blob Data Contributor** ਅੱਪਲੋਡਾਂ ਲਈ ਸ਼ਾਮਲ ਹੈ।

### ਇੱਕ ਨਮੂਨਾ ਚਲਾਓ

ਹਰ ਏਜੰਟ ਆਪਣਾ ਲੋਕਲ DevUI ਚਲਾਉਂਦਾ ਹੈ। ਉਦਾਹਰਨ ਲਈ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

ਖੋਲ੍ਹੋ `http://localhost:8090`. ਜੇ DevUI ਬੇਅਰਰ ਟੋਕਨ ਮੰਗੇ, ਤਾਂ ਟਰਮੀਨਲ ਤੋਂ ਮਿਲਿਆ **ਲੋਕਲ DevUI ਟੋਕਨ** ਪੇਸਟ ਕਰੋ, ਆਪਣੇ Azure ਜਾਂ GitHub ਕ੍ਰੈਡੈਂਸ਼ਲ ਨਹੀਂ। “Who manages the AI Engineering Team?” ਪੁੱਛੋ ਅਤੇ ਜਵਾਬ ਦੀ ਜਾਂਚ [`data/employees.md`](../data/employees.md)ਨਾਲ ਕਰੋ। Ctrl+C ਦਬਾ ਕੇ ਸਰਵਰ ਰੋਕੋ। ਪਾਠ 3 ਲਈ ਵੈਕਟਰ ਸਟੋਰ ਮੁੜ ਵਰਤੋ; ਕੋਰਸ ਪੂਰਾ ਕਰਨ ’ਤੇ ਇਸਨੂੰ ਅਤੇ ਅੱਪਲੋਡ ਕੀਤੀ ਫ਼ਾਈਲ ਨੂੰ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚੋਂ ਹਟਾ ਦਿਓ।

## ਇਸ ਪਾਠ ਦੇ ਏਜੰਟ

ਹਰ ਨਮੂਨਾ Microsoft Agent Framework ਨਾਲ ਬਣਾਇਆ ਇੱਕ ਸੁਤੰਤਰ ਏਜੰਟ ਹੈ। ਇਕੱਠੇ ਮਿਲ ਕੇ ਇਹ
ਤੁਹਾਡੇ ਵੱਲੋਂ ਬਣਾਏ ਗਏ ਦ੍ਰਿਸ਼ਾਂ ਨੂੰ ਲਾਗੂ ਕਰਦੇ ਹਨ [ਪਾਠ 1](../lesson-1-agent-design/README.md):

| ਨਮੂਨਾ | ਪਾਠ 1 ਦਾ ਦ੍ਰਿਸ਼ | ਵਰਤਿਆ ਟੂਲ | ਪੋਰਟ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | ਦ੍ਰਿਸ਼ 1 — ਕਰਮਚਾਰੀ ਖੋਜ | Foundry ਵੱਲੋਂ ਹੋਸਟ ਕੀਤੀ **ਫ਼ਾਈਲ ਖੋਜ** ਵੈਕਟਰ ਸਟੋਰ ਉੱਤੇ | 8090 |
| `task-recommendation-agent.py` | ਦ੍ਰਿਸ਼ 2 — ਕੰਮ ਦੀ ਸਿਫ਼ਾਰਸ਼ | **GitHub MCP** ਸਰਵਰ (ਹੋਸਟ ਕੀਤਾ MCP ਟੂਲ) | 8095 |
| `azure-learning-agent.py` | ਦ੍ਰਿਸ਼ 3 — ਕੋਡ ਸਹਾਇਕ (ਖੋਜ) | **Microsoft Learn MCP** ਸਰਵਰ (ਹੋਸਟ ਕੀਤਾ MCP ਟੂਲ) | 8092 |
| `coding-agent.py` | ਦ੍ਰਿਸ਼ 3 — ਕੋਡ ਸਹਾਇਕ (ਕੋਡ) | ਕੋਡਿੰਗ ਮਾਡਲ ਸਿੱਧਾ ਵਰਤਿਆ ਜਾਂਦਾ ਹੈ; Code Interpreter ਟੂਲ ਨਹੀਂ | 8093 |
| `learning-recommendation-agent.py` | ਸਹਾਇਕ ਏਜੰਟ | Learn MCP + ਤਰਕ-ਵਿਚਾਰ | 8091 |
| `agent-orchestration.py` | ਲੋਕਾਂ, ਸਿੱਖਣ ਅਤੇ ਕੋਡਿੰਗ ਬਾਰੇ ਸਵਾਲਾਂ ਨੂੰ ਸਹੀ ਥਾਂ ਭੇਜਦਾ ਹੈ (GitHub ਨੂੰ ਕਾਲ ਨਹੀਂ ਕਰਦਾ) | ਬਹੁ-ਏਜੰਟ **ਹੈਂਡਆਫ਼** ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ | 8094 |

ਹੈਂਡਆਫ਼ ਅਜ਼ਮਾਉਣ ਲਈ, ਸ਼ੁਰੂ ਕਰੋ `python lesson-2-agent-development/agent-orchestration.py` ਅਤੇ ਪੋਰਟ 8094 ਖੋਲ੍ਹੋ। “Show me a Python example of an HTTP-triggered Azure Function.” ਪੁੱਛੋ। ਵੇਖੋ ਕਿ ਟ੍ਰਾਇਏਜ ਦਸਤਾਵੇਜ਼ਾਂ ਲਈ ਸਿੱਖਣ ਵਾਲੇ ਏਜੰਟ ਅਤੇ ਫਿਰ ਕੋਡ ਸਨਿੱਪਟ ਲਈ ਕੋਡਿੰਗ ਏਜੰਟ ਨੂੰ ਬੇਨਤੀ ਸੌਂਪਦਾ ਹੈ। ਆਪਣੇ ਆਪ ਕੋਡ ਚਲਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਤਿਆਰ ਕੀਤੇ ਕੋਡ ਦੀ ਸਮੀਖਿਆ ਕਰੋ।

> **ਕੰਮ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕਰਨ ਵਾਲੇ ਏਜੰਟ ਬਾਰੇ ਨੋਟ.** `task-recommendation-agent.py` ਨੂੰ ਤੁਹਾਡੇ
> `GITHUB_PERSONAL_ACCESS_TOKEN` ਵਿੱਚ ਇੱਕ ਦੀ ਲੋੜ ਹੈ `.env` (ਇੱਕ ਇੱਥੇ ਬਣਾਓ
> <https://github.com/settings/personal-access-tokens/new>)। ਇਹ ਡਿਵੈਲਪਰ ਦੇ ਹਾਲੀਆ
> GitHub ਕਮਿਟਾਂ ਅਤੇ ਤੁਹਾਡੇ ਵੱਲੋਂ ਨਿਰਧਾਰਤ ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਖੁੱਲ੍ਹੇ ਇਸ਼ੂ ਪੜ੍ਹਦਾ ਹੈ। ਸੀਮਿਤ ਅਧਿਕਾਰਾਂ ਵਾਲਾ, ਥੋੜ੍ਹੇ ਸਮੇਂ ਲਈ ਵੈਧ
> ਸਿਰਫ਼ ਪੜ੍ਹਨ ਦੀ ਇਜਾਜ਼ਤ ਵਾਲਾ ਟੋਕਨ **Contents** ਅਤੇ **Issues** ਦੀ ਪਹੁੰਚ ਸਿਰਫ਼ ਲੋੜੀਂਦੀਆਂ ਰਿਪੋਜ਼ਟਰੀਆਂ ਲਈ ਦਿਓ।
> ਏਜੰਟ ਟੋਕਨ ਨੂੰ Foundry ਰਾਹੀਂ GitHub ਤੱਕ ਭੇਜਦਾ ਹੈ। ਇਸਨੂੰ DevUI ਵਿੱਚ ਪੇਸਟ ਨਾ ਕਰੋ।

ਇਨ੍ਹਾਂ ਇਨ-ਪ੍ਰੋਸੈੱਸ ਏਜੰਟਾਂ ਦੀ Foundry ਵਿੱਚ ਵਰਜਨ ਕੀਤੇ ਸਰੋਤ ਨਾਲ ਤੁਲਨਾ ਕਰਨ ਲਈ, ਅੱਗੇ ਵਧੋ [ਸੇਵ ਕੀਤੇ ਪ੍ਰੌਮਪਟ ਏਜੰਟ ਅਤੇ Microsoft Copilot harness ਦੀਆਂ ਉਦਾਹਰਨਾਂ ਵੱਲ](./saved-agents/README.md)। ਜੇ ਤੁਸੀਂ ਚਾਹੁੰਦੇ ਹੋ ਕਿ ਵਰਤੋਂਕਾਰ ਟਾਈਪ ਕਰਨ ਦੀ ਬਜਾਏ ਏਜੰਟ ਨਾਲ ਗੱਲ ਕਰੇ, ਤਾਂ ਵੇਖੋ [ਪਾਠ 11: ਵੌਇਸ ਏਜੰਟ](../lesson-11-voice-agents/README.md).

## ਸਰੋਤ

- [Foundry Agent Service ਦੀ ਜਾਣ-ਪਛਾਣ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ ਪ੍ਰੌਮਪਟ ਏਜੰਟ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ਪ੍ਰੌਮਪਟ ਏਜੰਟਾਂ ਨਾਲ Microsoft Copilot harness ਦੀ ਵਰਤੋਂ ਕਰੋ (ਪ੍ਰੀਵਿਊ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ਦੀ ਘੋਸ਼ਣਾ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦੀ ਲਚਕਦਾਰ ਉਪਲਬਧਤਾ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness ਨਾਲ ਸੰਚਾਲਿਤ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ਨਾਲ Microsoft Agent Framework ਦਾ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ਵਿੱਚ ਭੂਮਿਕਾ-ਆਧਾਰਿਤ ਪਹੁੰਚ ਨਿਯੰਤਰਣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->