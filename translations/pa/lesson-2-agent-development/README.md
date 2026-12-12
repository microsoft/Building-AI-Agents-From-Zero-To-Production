# ਪਾਠ 2 ਏਜੰਟ ਵਿਕਾਸ

ਪਾਠ 1 ਵਿੱਚ ਤੁਸੀਂ ਨਵੇਂ ਕਰਮਚਾਰੀਆਂ ਦੇ ਸ਼ੁਰੂਆਤੀ ਸਵਾਲਾਂ ਨੂੰ ਸਾਧਨਾਂ ਨਾਲ ਜੋੜਿਆ ਸੀ। ਇੱਥੇ ਤੁਸੀਂ ਆਪਣਾ ਪਹਿਲਾ ਸਥਾਨਕ ਏਜੰਟ ਸੰਰਚਿਤ ਕਰੋਗੇ, ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਦੇ ਆਧਾਰ ’ਤੇ ਇੱਕ ਜਵਾਬ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋਗੇ, ਅਤੇ ਵੇਖੋਗੇ ਕਿ ਇੱਕ ਕੋਆਰਡੀਨੇਟਰ ਕਿਸੇ ਬੇਨਤੀ ਨੂੰ ਕਿਸੇ ਮਾਹਰ ਕੋਲ ਕਿਵੇਂ ਭੇਜਦਾ ਹੈ।

## ਟੂਲ ਅਤੇ ਸੈਟਅਪ ਹਦਾਇਤਾਂ

### Microsoft Foundry

ਨਮੂਨੇ ਤੁਹਾਡੀ Python ਪ੍ਰਕਿਰਿਆ ਵਿੱਚ ਚੱਲਦੇ ਹਨ ਅਤੇ ਵਰਤਦੇ ਹਨ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) ਮਾਡਲ ਇਨਫਰੈਂਸ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਟੂਲਾਂ ਲਈ। ਉਹਨਾਂ ਦਾ DevUI ਖੋਲ੍ਹਣ ਨਾਲ ਕੋਈ ਏਜੰਟ ਡਿਪਲੌਇ ਨਹੀਂ ਹੁੰਦਾ। ਸੁਨੇਹੇ ਭੇਜਣ ਅਤੇ ਫ਼ਾਈਲਾਂ ਸਟੋਰ ਕਰਨ ਲਈ ਖ਼ਰਚਾ ਲੱਗ ਸਕਦਾ ਹੈ।

### OpenAI ਮਾਡਲ

ਇਸ ਕੋਰਸ ਵਿੱਚ ਏਜੰਟ ਕੋਡ ਦੇ ਨਮੂਨੇ OpenAI ਮਾਡਲਾਂ ਦੀ ਵਰਤੋਂ ਲਈ ਇਸ ਸੇਵਾ ਦੇ ਜ਼ਰੀਏ ਸੈੱਟ ਕੀਤੇ ਗਏ ਹਨ [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

ਇਹਨਾਂ ਹਦਾਇਤਾਂ ਦੀ ਪਾਲਣਾ ਕਰੋ [Microsoft Foundry ਸਰੋਤ ਸੈਟ ਅੱਪ ਕਰੋ](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) ਤੈਨਾਤ ਕਰਨ ਲਈ `gpt-5.1` ਚੈਟ ਲਈ। ਕੋਡਿੰਗ ਬੇਨਤੀਆਂ ਲਈ, ਇਹ ਵੀ ਤੈਨਾਤ ਕਰੋ `gpt-5-codex` ਉਸੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ। ਇਹ ਦਰਜ ਕਰੋ **ਤੈਨਾਤੀ ਦੇ ਨਾਮ**, ਜਿਨ੍ਹਾਂ ਦਾ ਮਾਡਲਾਂ ਦੇ ਨਾਮ ਹੋਣਾ ਲਾਜ਼ਮੀ ਨਹੀਂ ਹੈ।

### Microsoft Agent Framework

ਜਿਵੇਂ ਪਹਿਲਾਂ ਜ਼ਿਕਰ ਕੀਤਾ ਗਿਆ, ਅਸੀਂ ਆਪਣੇ AI ਏਜੰਟ ਬਣਾਉਣ ਅਤੇ ਉਨ੍ਹਾਂ ਨੂੰ ਅਨੁਸ਼ਾਸਿਤ (orchestrate) ਕਰਨ ਲਈ [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) ਦੀ ਵਰਤੋਂ ਕਰਾਂਗੇ।

ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ, **Python 3.12 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ ਸੰਸਕਰਣ** ਨਾਲ ਇੱਕ ਵਰਚੁਅਲ ਵਾਤਾਵਰਣ ਬਣਾਓ ਅਤੇ ਇਸਨੂੰ ਸਰਗਰਮ ਕਰੋ। ਫਿਰ ਕੋਰਸ ਦੇ ਪਿੰਨ ਕੀਤੇ ਪੈਕੇਜ ਇੰਸਟਾਲ ਕਰੋ:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Azure ਨਾਲ ਪ੍ਰਮਾਣਿਕਰਨ

ਏਜੰਟ ਤੁਹਾਡੇ Azure CLI ਕ੍ਰੈਡੈਂਸ਼ਲਜ਼
(`AzureCliCredential`), ਇਸ ਲਈ ਕਿਸੇ ਵੀ ਸੈਂਪਲ ਨੂੰ ਚਲਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਤੁਹਾਨੂੰ ਸਾਈਨ ਇਨ ਕਰਨਾ ਲਾਜ਼ਮੀ ਹੈ:

```bash
az login
# ਜੇ ਤੁਹਾਡੇ ਕੋਲ ਇੱਕ ਤੋਂ ਵੱਧ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਹਨ, ਤਾਂ ਉਸ ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਨੂੰ ਚੁਣੋ ਜਿਸ ਵਿੱਚ ਤੁਹਾਡਾ Foundry ਪ੍ਰੋਜੈਕਟ ਹੈ:
az account set --subscription "<your-subscription-id>"
```

ਯਕੀਨੀ ਬਣਾਓ ਕਿ ਤੁਹਾਡੇ ਖਾਤੇ ਕੋਲ **Foundry User** ਭੂਮਿਕਾ ਹੋਵੇ, ਜੋ ਇਸਨੂੰ Foundry ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਏਜੰਟ ਬਣਾਉਣ ਦੇ ਯੋਗ ਕਰੇ
ਅਤੇ ਏਜੰਟਾਂ ਦੀ ਜਾਂਚ ਕਰੇ। ਇਸ ਭੂਮਿਕਾ ਨੂੰ ਪਹਿਲਾਂ ਇਹ ਕਿਹਾ ਜਾਂਦਾ ਸੀ **Azure AI User**; ਇਸਦੀ ਭੂਮਿਕਾ ID ਅਤੇ ਮੁੱਖ
ਅਨੁਮਤੀਆਂ ਵਿੱਚ ਕੋਈ ਤਬਦੀਲੀ ਨਹੀਂ ਹੋਈ। ਵੇਖੋ [Foundry ਦੀ ਭੂਮਿਕਾ-ਅਧਾਰਿਤ ਪਹੁੰਚ ਨਿਯੰਤਰਣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
ਜੇ ਨਾਮ ਬਦਲਣ ਦੀ ਪ੍ਰਕਿਰਿਆ ਦੌਰਾਨ ਪੋਰਟਲ ਅਜੇ ਵੀ ਪੁਰਾਣਾ ਨਾਮ ਦਿਖਾਉਂਦਾ ਹੈ।

### .env ਵੇਰੀਐਬਲ ਸੈਟਅਪ

ਇਸ ਕੋਰਸ ਦੇ ਕੋਡ ਨਮੂਨੇ ਚਲਾਉਣ ਲਈ, ਤੁਹਾਨੂੰ ਇਸ ਪ੍ਰੋਜੈਕਟ ਦੀ ਰੂਟ ਡਾਇਰੈਕਟਰੀ ਵਿੱਚ ਇੱਕ `.env` ਫਾਈਲ ਬਣਾਉਣੀ ਪਵੇਗੀ। 

ਆਸਾਨੀ ਲਈ, ਤੁਸੀਂ ਦਿੱਤੀ `.env.example` ਫਾਈਲ ਨੂੰ ਕਾਪੀ ਕਰ ਸਕਦੇ ਹੋ:

```bash
cp .env.example .env
``` 

ਇਹ ਤੈਨਾਤੀ ਸੈਟਿੰਗਾਂ ਭਰੋ:

| ਵੇਰੀਏਬਲ | ਇਹ ਕੀ ਹੈ | ਇਹ ਕਿੱਥੇ ਮਿਲੇਗਾ |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | ਤੁਹਾਡਾ Foundry **ਪ੍ਰੋਜੈਕਟ** ਐਂਡਪੌਇੰਟ, ਜਿਸਦਾ ਅੰਤ ਹੁੰਦਾ ਹੈ `/api/projects/<project>` | Foundry ਪੋਰਟਲ → ਤੁਹਾਡਾ ਪ੍ਰੋਜੈਕਟ → **ਸੰਖੇਪ ਜਾਣਕਾਰੀ** → *ਐਂਡਪੌਇੰਟਸ* |
| `FOUNDRY_MODEL` | ਮਾਡਲ ਡਿਪਲੌਇਮੈਂਟ ਦਾ ਉਹ ਨਾਮ ਜਿਸ 'ਤੇ ਤੁਹਾਡੇ ਏਜੰਟ ਚੱਲਦੇ ਹਨ (ਉਦਾਹਰਨ ਲਈ `gpt-5.1`) | Foundry ਪੋਰਟਲ → **ਮਾਡਲ + ਐਂਡਪੌਇੰਟਸ** |
| `FOUNDRY_CODING_MODEL` | ਕੋਡਿੰਗ ਲਈ ਵਰਤਿਆ ਜਾਣ ਵਾਲਾ ਡਿਪਲੌਇਮੈਂਟ (ਮੂਲ ਰੂਪ ਵਿੱਚ ਸੈੱਟ ਹੁੰਦਾ ਹੈ `gpt-5-codex`) | ਉਹੀ ਪ੍ਰੋਜੈਕਟ → **ਮਾਡਲ + ਐਂਡਪੌਇੰਟਸ** |

### ਕਰਮਚਾਰੀ ਵੇਕਟਰ ਸਟੋਰ ਬਣਾਓ

ਕਰਮਚਾਰੀ ਏਜੰਟ, ਹੈਂਡਆਫ਼ ਵਰਕਫ਼ਲੋ ਅਤੇ Lesson 3 ਇੱਕ ਕਰਮਚਾਰੀ ਡਾਇਰੈਕਟਰੀ ਵਿੱਚ ਖੋਜ ਕਰਦੇ ਹਨ ਜੋ ਇੱਕ
Microsoft Foundry **ਵੈਕਟਰ ਸਟੋਰ**. ਇਸਨੂੰ ਇੱਕ ਵਾਰ ਬਣਾਓ ਅਤੇ ਇਸ ਵੱਲੋਂ ਪ੍ਰਿੰਟ ਕੀਤੀ ID ਨੂੰ ਆਪਣੇ `.env`
ਵਜੋਂ `VECTOR_STORE_ID` (ਰਿਪੋਜ਼ਟਰੀ ਦੇ ਰੂਟ ਤੋਂ ਚਲਾਓ ਤਾਂ ਜੋ ਇਹ ਤੁਹਾਡਾ `.env`):

```bash
python setup_vector_store.py
```

ਦੋਵੇਂ ਸੈੱਟਅੱਪ ਐਂਟਰੀ ਪੁਆਇੰਟ ਇੱਕੋ ਚੀਜ਼ ਅਪਲੋਡ ਕਰਦੇ ਹਨ [`data/employees.md`](../data/employees.md) ਨਵੇਂ ਸਟੋਰ ਵਿੱਚ; ਸਿਰਫ਼ ਇੱਕ ਹੀ ਚਲਾਓ। ਜੇ ਤੁਸੀਂ ਆਪਣਾ ਸਟੋਰੇਜ ਖਾਤਾ ਵਰਤਦੇ ਹੋ, ਤਾਂ ਜਾਂਚੋ ਕਿ [ਫ਼ਾਈਲ ਖੋਜ ਦੀਆਂ ਇਜਾਜ਼ਤਾਂ](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), ਸਮੇਤ **Storage Blob Data Contributor** ਅਪਲੋਡਾਂ ਲਈ।

### ਇੱਕ ਨਮੂਨਾ ਚਲਾਓ

ਹਰ ਏਜੰਟ ਆਪਣਾ ਲੋਕਲ DevUI ਚਲਾਉਂਦਾ ਹੈ। ਉਦਾਹਰਣ ਵਜੋਂ:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

ਖੋਲ੍ਹੋ `http://localhost:8090`। ਜੇ DevUI ਬੇਅਰਰ ਟੋਕਨ ਮੰਗੇ, ਤਾਂ **ਸਥਾਨਕ DevUI ਟੋਕਨ** ਟਰਮੀਨਲ ਤੋਂ ਪੇਸਟ ਕਰੋ, ਤੁਹਾਡੇ Azure ਜਾਂ GitHub ਪ੍ਰਮਾਣ-ਪੱਤਰਾਂ ਤੋਂ ਨਹੀਂ। “AI Engineering Team ਦਾ ਪ੍ਰਬੰਧਨ ਕੌਣ ਕਰਦਾ ਹੈ?” ਪੁੱਛੋ ਅਤੇ ਜਵਾਬ ਨੂੰ ਇਸ ਦੇ ਮੁਤਾਬਕ ਜਾਂਚੋ [`data/employees.md`](../data/employees.md)। Ctrl+C ਨਾਲ ਸਰਵਰ ਬੰਦ ਕਰੋ। Lesson 3 ਲਈ ਵੈਕਟਰ ਸਟੋਰ ਨੂੰ ਦੁਬਾਰਾ ਵਰਤੋ; ਕੋਰਸ ਪੂਰਾ ਕਰਨ 'ਤੇ ਇਸਨੂੰ ਅਤੇ ਅੱਪਲੋਡ ਕੀਤੀ ਫ਼ਾਈਲ ਨੂੰ ਪ੍ਰੋਜੈਕਟ ਤੋਂ ਹਟਾ ਦਿਓ।

## ਇਸ ਪਾਠ ਦੇ ਏਜੰਟ

ਹਰ ਨਮੂਨਾ ਇੱਕ standalone ਏਜੰਟ ਹੈ ਜੋ Microsoft Agent Framework ਨਾਲ ਬਣਾਇਆ ਗਿਆ ਹੈ। ਇਕੱਠੇ ਇਹ
ਉਹ ਸਿਨੇਰੀਓਜ਼ ਲਾਗੂ ਕਰਦੇ ਹਨ ਜੋ ਤੁਸੀਂ [ਪਾਠ 1](../lesson-1-agent-design/README.md) ਵਿੱਚ ਡਿਜ਼ਾਈਨ ਕੀਤੇ ਸਨ:

| ਨਮੂਨਾ | ਪਾਠ 1 ਦਾ ਦ੍ਰਿਸ਼ | ਵਰਤਿਆ ਗਿਆ ਟੂਲ | ਪੋਰਟ |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | ਦ੍ਰਿਸ਼ 1 — ਕਰਮਚਾਰੀ ਖੋਜ | Foundry-ਹੋਸਟ ਕੀਤਾ **ਫ਼ਾਈਲ ਖੋਜ** ਵੈਕਟਰ ਸਟੋਰ ਉੱਤੇ | 8090 |
| `task-recommendation-agent.py` | ਦ੍ਰਿਸ਼ 2 — ਕੰਮ ਦੀ ਸਿਫ਼ਾਰਸ਼ | **GitHub MCP** ਸਰਵਰ (ਹੋਸਟ ਕੀਤਾ MCP ਟੂਲ) | 8095 |
| `azure-learning-agent.py` | ਦ੍ਰਿਸ਼ 3 — ਕੋਡ ਸਹਾਇਕ (ਖੋਜ) | **Microsoft Learn MCP** ਸਰਵਰ (ਹੋਸਟ ਕੀਤਾ MCP ਟੂਲ) | 8092 |
| `coding-agent.py` | ਦ੍ਰਿਸ਼ 3 — ਕੋਡ ਸਹਾਇਕ (ਕੋਡ) | ਸਿੱਧਾ ਕੋਡਿੰਗ ਮਾਡਲ; Code Interpreter ਟੂਲ ਨਹੀਂ | 8093 |
| `learning-recommendation-agent.py` | ਸਹਾਇਕ ਏਜੰਟ | Learn MCP + ਤਰਕ-ਵਿਚਾਰ | 8091 |
| `agent-orchestration.py` | ਲੋਕਾਂ, ਸਿੱਖਣ ਅਤੇ ਕੋਡਿੰਗ ਸੰਬੰਧੀ ਸਵਾਲਾਂ ਨੂੰ ਰੂਟ ਕਰਦਾ ਹੈ (GitHub ਨੂੰ ਕਾਲ ਨਹੀਂ ਕਰਦਾ) | ਮਲਟੀ-ਏਜੰਟ **ਸੌਂਪਣ** ਆਰਕੇਸਟ੍ਰੇਸ਼ਨ | 8094 |

ਹੈਂਡਆਫ਼ ਦੀ ਕੋਸ਼ਿਸ਼ ਕਰਨ ਲਈ, ਸ਼ੁਰੂ ਕਰੋ `python lesson-2-agent-development/agent-orchestration.py` ਅਤੇ ਪੋਰਟ 8094 ਖੋਲ੍ਹੋ। ਪੁੱਛੋ, “ਮੈਨੂੰ HTTP-ਟਰਿੱਗਰ ਕੀਤੇ Azure Function ਦੀ Python ਉਦਾਹਰਨ ਦਿਖਾਓ।” ਵੇਖੋ ਕਿ ਟ੍ਰਾਇਆਜ ਦਸਤਾਵੇਜ਼ੀਕਰਨ ਲਈ ਲਰਨਿੰਗ ਏਜੰਟ ਨੂੰ ਅਤੇ ਫਿਰ ਕੋਡ ਸਨਿੱਪਟ ਲਈ ਕੋਡਿੰਗ ਏਜੰਟ ਨੂੰ ਹੈਂਡਆਫ਼ ਕਰਦਾ ਹੈ। ਖੁਦ ਚਲਾਉਣ ਤੋਂ ਪਹਿਲਾਂ ਤਿਆਰ ਕੀਤੇ ਕੋਡ ਦੀ ਸਮੀਖਿਆ ਕਰੋ।

> **ਟਾਸਕ ਸਿਫ਼ਾਰਸ਼ ਏਜੰਟ ਬਾਰੇ ਨੋਟ.** `task-recommendation-agent.py` ਲਈ ਲੋੜੀਂਦਾ ਇੱਕ
> `GITHUB_PERSONAL_ACCESS_TOKEN` ਤੁਹਾਡੇ `.env` (ਇੱਥੇ ਇੱਕ ਬਣਾਓ
> <https://github.com/settings/personal-access-tokens/new>)। ਇਹ ਡਿਵੈਲਪਰ ਦੀਆਂ ਹਾਲੀਆ
> GitHub ਕਮਿਟਾਂ ਅਤੇ ਤੁਹਾਡੇ ਵੱਲੋਂ ਨਿਰਧਾਰਤ ਰਿਪੋਜ਼ਟਰੀ ਵਿੱਚ ਖੁੱਲ੍ਹੇ ਇਸ਼ੂਜ਼ ਪੜ੍ਹਦਾ ਹੈ। ਬਾਰੀਕੀ ਨਾਲ ਸੀਮਿਤ, ਥੋੜ੍ਹੇ ਸਮੇਂ ਲਈ
> ਜਿਸ ਦੀ ਸਿਰਫ਼ ਪੜ੍ਹਨ-ਮਾਤਰ **Contents** ਅਤੇ **Issues** ਤੱਕ ਪਹੁੰਚ ਹੋਵੇ ਅਤੇ ਸਿਰਫ਼ ਲੋੜੀਂਦੀਆਂ ਰਿਪੋਜ਼ਟਰੀਆਂ ਲਈ ਹੋਵੇ।
> ਏਜੰਟ ਟੋਕਨ ਨੂੰ Foundry ਰਾਹੀਂ GitHub ਤੱਕ ਭੇਜਦਾ ਹੈ। ਇਸਨੂੰ DevUI ਵਿੱਚ ਪੇਸਟ ਨਾ ਕਰੋ।

Foundry ਵਿੱਚ ਵਰਜਨਬੱਧ ਸਰੋਤ ਨਾਲ ਇਨ੍ਹਾਂ ਇਨ-ਪ੍ਰੋਸੈੱਸ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰਨ ਲਈ, ਅੱਗੇ ਵੇਖੋ [ਸੇਵ ਕੀਤੇ ਪ੍ਰੌਂਪਟ ਏਜੰਟ ਅਤੇ Microsoft Copilot ਹਾਰਨੈੱਸ ਦੀਆਂ ਉਦਾਹਰਨਾਂ](./saved-agents/README.md). ਕਿਸੇ ਵਰਤੋਂਕਾਰ ਨੂੰ ਟਾਈਪ ਕਰਨ ਦੀ ਬਜਾਏ ਏਜੰਟ ਨਾਲ ਗੱਲ ਕਰਨ ਦੇਣ ਲਈ, ਵੇਖੋ [ਪਾਠ 11: ਵੌਇਸ ਏਜੰਟ](../lesson-11-voice-agents/README.md).

## ਸਰੋਤ

- [Foundry Agent Service ਦੀ ਸੰਖੇਪ ਜਾਣਕਾਰੀ](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service ਵਿੱਚ ਪ੍ਰੌਂਪਟ ਏਜੰਟ](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [ਪ੍ਰੌਂਪਟ ਏਜੰਟਾਂ ਨਾਲ Microsoft Copilot harness ਦੀ ਵਰਤੋਂ ਕਰੋ (ਪੂਰਵਦਰਸ਼ਨ)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness ਦੀ ਘੋਸ਼ਣਾ ਅਤੇ ਹੋਸਟ ਕੀਤੇ ਏਜੰਟਾਂ ਦੀ ਲਚਕਤਾ](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio ਵਿੱਚ Microsoft Copilot harness ਦੁਆਰਾ ਸੰਚਾਲਿਤ ਏਜੰਟ](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot ਲਈ ਘੋਸ਼ਣਾਤਮਕ ਅਤੇ ਕਸਟਮ ਇੰਜਣ ਏਜੰਟਾਂ ਦੀ ਤੁਲਨਾ ਕਰੋ](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry Agent Service ਨਾਲ Microsoft Agent Framework ਦਾ ਏਕੀਕਰਨ](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry ਵਿੱਚ ਭੂਮਿਕਾ-ਅਧਾਰਿਤ ਪਹੁੰਚ ਨਿਯੰਤਰਣ](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->