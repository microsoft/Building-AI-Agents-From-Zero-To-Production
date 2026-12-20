# ਪਾਠ 14: Foundry ਏਜੰਟਾਂ ਲਈ ਲੰਬੇ ਸਮੇਂ ਦੀ ਮੈਮਰੀ ਅਤੇ ਮੁੜ ਵਰਤਣਯੋਗ ਹੁਨਰ (ਪ੍ਰੀਵਿਊ)

> **ਸਥਿਤੀ: ਪ੍ਰੀਵਿਊ। 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚਿਆ ਗਿਆ.** ਮੈਮਰੀ ਸਟੋਰ, ਮੈਮਰੀ ਖੋਜ ਟੂਲ, Foundry
> ਹੁਨਰ ਅਤੇ Microsoft Copilot ਹਾਰਨੈੱਸ—ਇਹ ਸਾਰੇ ਪ੍ਰੀਵਿਊ ਫੀਚਰ ਹਨ। ਨਾਮ, ਸੀਮਾਵਾਂ ਅਤੇ ਖੇਤਰ
> ਬਦਲ ਸਕਦੇ ਹਨ। ਵੇਖੋ [Microsoft Azure ਪ੍ਰੀਵਿਊਜ਼ ਲਈ ਪੂਰਕ ਵਰਤੋਂ ਦੀਆਂ ਸ਼ਰਤਾਂ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## ਤੁਸੀਂ ਕੀ ਸਿੱਖੋਗੇ

- ਕਿਵੇਂ ਇੱਕ **ਮੈਮਰੀ ਸਟੋਰ** ਗੱਲਬਾਤਾਂ ਦੌਰਾਨ ਕਿਸੇ ਵਰਤੋਂਕਾਰ ਬਾਰੇ ਤੱਥ ਸੰਭਾਲਦਾ ਹੈ, ਅਤੇ ਇਹ ਇਸ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰਾ ਹੈ
  ਵਿੱਚ ਗੱਲਬਾਤ ਸਟੋਰੇਜ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).
- ਮੈਮਰੀ ਨੂੰ ਪ੍ਰਤੀ ਵਰਤੋਂਕਾਰ ਕਿਵੇਂ ਸੀਮਿਤ ਕਰਨਾ ਹੈ, ਮੈਮਰੀ ਖੋਜ ਟੂਲ ਨਾਲ ਇਸਨੂੰ ਏਜੰਟ ਨਾਲ ਕਿਵੇਂ ਜੋੜਨਾ ਹੈ, ਅਤੇ
  ਵਰਤੋਂਕਾਰ ਦੀਆਂ ਮੈਮਰੀਆਂ ਕਿਵੇਂ ਮਿਟਾਉਣੀਆਂ ਹਨ।
- ਕਿਵੇਂ ਇੱਕ **ਹੁਨਰ** (ਇੱਕ ਸੰਸਕਰਣਬੱਧ `SKILL.md` ਪੈਕੇਜ)ਬਣਾਉਣਾ ਹੈ, ਸੰਸਕਰਣ 2 ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਨਾ ਹੈ, ਅਤੇ ਇੱਕ ਪਿੰਨ ਕੀਤਾ
  ਸੰਸਕਰਣ ਏਜੰਟ ਨਾਲ ਜੋੜਨਾ ਹੈ।
- ਹੁਨਰ, ਉਹਨਾਂ ਟੂਲਾਂ ਅਤੇ MCP ਸਰਵਰਾਂ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰੇ ਹਨ ਜਿਨ੍ਹਾਂ ਦਾ ਤੁਸੀਂ ਪ੍ਰਬੰਧਨ ਕੀਤਾ ਸੀ [ਪਾਠ 6](../lesson-6-toolbox/README.md).

## ਪੂਰਵ-ਲੋੜਾਂ

| ਲੋੜ | ਵੇਰਵਾ |
|------|--------|
| Foundry ਪ੍ਰੋਜੈਕਟ | ਮੈਮਰੀ ਦਾ ਸਮਰਥਨ ਕਰਨ ਵਾਲੇ ਖੇਤਰ ਵਿੱਚ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ (ਅਤੇ ਹੁਨਰ ਜੋੜਨ ਦੇ ਪੜਾਅ ਲਈ Copilot ਹਾਰਨੈੱਸ)। Learn ਦੇ ਪੰਨਿਆਂ 'ਤੇ ਵੇਖੋ [ਸਰੋਤ](#sources). |
| ਭੂਮਿਕਾ | ਪ੍ਰੋਜੈਕਟ 'ਤੇ Foundry User |
| ਚੈਟ ਮਾਡਲ | ਇੱਕ `gpt-5.1` ਡਿਪਲੌਇਮੈਂਟ (`FOUNDRY_MODEL`) |
| ਐਂਬੈਡਿੰਗ ਮਾਡਲ | ਉਸੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਇੱਕ ਐਂਬੈਡਿੰਗ ਡਿਪਲੌਇਮੈਂਟ (`MEMORY_EMBEDDING_MODEL`)। Learn ਦੀ ਉਦਾਹਰਨ `text-embedding-3-small`ਹੈ। ਚੋਣ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਮਾਡਲ ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸੂਚੀ ਵੇਖੋ। |
| ਟੂਲ | Python 3.12+, Azure CLI ਵਿੱਚ ਸਾਈਨ ਇਨ ਕੀਤਾ ਹੋਇਆ (`az login`), `azd` 1.40.2 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ, ਜਿਸ ਵਿੱਚ `azure.ai.skills` 1.0.1 ਐਕਸਟੈਂਸ਼ਨ ਹੋਵੇ |
| ਪੈਕੇਜ | `pip install -r requirements.txt` (ਵਰਤਦਾ ਹੈ `azure-ai-projects` 2.11.0) |
| ਲਾਗਤ | ਐਂਬੈਡਿੰਗ ਡਿਪਲੌਇਮੈਂਟ, ਮਾਡਲ ਕਾਲਾਂ ਅਤੇ ਮੈਮਰੀ ਕੱਢਣ ਲਈ ਬਿਲ ਲੱਗਦਾ ਹੈ। ਸਮਰੱਥਾ ਘੱਟ ਰੱਖੋ ਅਤੇ ਅੰਤ ਵਿੱਚ ਸਰੋਤ ਸਾਫ਼ ਕਰੋ। |

## 1. ਸੰਕਲਪ

### ਮੈਮਰੀ ਬਨਾਮ ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ

| | ਗੱਲਬਾਤ ਸਟੋਰੇਜ (ਪਾਠ 5) | ਮੈਮਰੀ ਸਟੋਰ (ਇਹ ਪਾਠ, ਪ੍ਰੀਵਿਊ) | ਤੁਹਾਡੇ ਵੱਲੋਂ ਸੰਭਾਲਿਆ ਇਤਿਹਾਸ |
|---|---|---|---|
| ਇਸ ਵਿੱਚ ਹੁੰਦਾ ਹੈ | ਇੱਕ ਗੱਲਬਾਤ ਦੇ ਹਰ ਵਾਰੀ ਦੇ ਸੁਨੇਹੇ | ਸੰਖੇਪ ਕੀਤੇ ਵਰਤੋਂਕਾਰ ਤੱਥ, ਸਾਰ ਅਤੇ ਸਿੱਖੀਆਂ ਹਦਾਇਤਾਂ | ਜੋ ਵੀ ਤੁਸੀਂ ਤਿਆਰ ਕਰੋ |
| ਮਿਆਦ | ਇੱਕ ਗੱਲਬਾਤ | ਗੱਲਬਾਤਾਂ ਦੌਰਾਨ, ਇਸ ਕੁੰਜੀ ਦੇ ਆਧਾਰ 'ਤੇ `scope` | ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਇਸਨੂੰ ਮਿਟਾਉਂਦੇ ਨਹੀਂ |
| ਕੱਢਣਾ | ਕੁਝ ਨਹੀਂ (ਦੁਬਾਰਾ ਚਲਾਉਣਾ) | ਚੈਟ ਮਾਡਲ ਵੱਲੋਂ ਆਪਣੇ ਆਪ ਕੀਤਾ ਜਾਂਦਾ ਹੈ, ਫਿਰ ਖੋਜ ਲਈ ਐਂਬੈਡ ਕੀਤਾ ਜਾਂਦਾ ਹੈ | ਤੁਸੀਂ ਲਿਖਦੇ ਹੋ |
| ਲੋੜਾਂ | ਗੱਲਬਾਤ ID | ਚੈਟ ਮਾਡਲ, ਐਂਬੈਡਿੰਗ ਮਾਡਲ, ਪ੍ਰਤੀ ਵਰਤੋਂਕਾਰ ਇੱਕ ਸਕੋਪ | ਇੱਕ ਡੇਟਾਬੇਸ ਅਤੇ ਮੁੜ-ਪ੍ਰਾਪਤੀ ਕੋਡ |
| ਮਿਟਾਉਣਾ | ਗੱਲਬਾਤ ਮਿਟਾਓ | `delete_scope` ਇੱਕ ਵਰਤੋਂਕਾਰ ਲਈ, ਜਾਂ ਸਟੋਰ ਮਿਟਾਓ | ਤੁਹਾਡਾ ਕੋਡ |

ਮੈਮਰੀ ਉਹਨਾਂ ਤੱਥਾਂ ਲਈ ਵਰਤੋ ਜੋ ਏਜੰਟ ਨੇ *ਸਿੱਖੇ* ਕਿਸੇ ਵਿਅਕਤੀ ਬਾਰੇ। ਚੁਣੇ ਹੋਏ
ਕੰਪਨੀ ਗਿਆਨ ਲਈ Foundry IQ ਜਾਂ AI Search ਵਰਤੋ ਅਤੇ ਵਰਤੋਂਕਾਰ ਦੇ ਆਪਣੇ ਦਸਤਾਵੇਜ਼ਾਂ ਲਈ ਫ਼ਾਈਲ ਖੋਜ ਵਰਤੋ।

### ਹੁਨਰ ਬਨਾਮ ਟੂਲ ਬਨਾਮ MCP

| | ਟੂਲ ਜਾਂ MCP ਸਰਵਰ ([ਪਾਠ 6](../lesson-6-toolbox/README.md)) | ਹੁਨਰ (ਇਹ ਪਾਠ, ਪ੍ਰੀਵਿਊ) |
|---|---|---|
| ਇਹ ਕੀ ਹੈ | ਇੱਕ ਕਾਲ ਕਰਨ ਯੋਗ ਐਂਡਪੌਇੰਟ ਜੋ *ਕਰਦਾ ਹੈ* ਕੋਈ ਕੰਮ | ਇੱਕ ਫੋਲਡਰ ਜਿਸ ਵਿੱਚ `SKILL.md` ਹੋਵੇ, ਜੋ ਮਾਡਲ ਨੂੰ ਦੱਸਦਾ ਹੈ *ਕਿਵੇਂ* ਕੋਈ ਕੰਮ ਕਰਨਾ ਹੈ |
| ਸੰਸਕਰਣ ਨਿਯੰਤਰਣ | ਟੂਲਬਾਕਸ ਸੰਸਕਰਣ | ਅਬਦਲਣਯੋਗ ਹੁਨਰ ਸੰਸਕਰਣ ਅਤੇ ਬਦਲਣਯੋਗ ਡਿਫ਼ਾਲਟ |
| ਕੋਡ ਚਲਾਉਂਦਾ ਹੈ | ਹਾਂ, ਸਰਵਰ 'ਤੇ | ਨਹੀਂ, ਇਹ ਹਦਾਇਤਾਂ ਹਨ (ਨਾਲ ਹੀ ਵਿਕਲਪਿਕ ਹਵਾਲਾ ਫ਼ਾਈਲਾਂ) |

Microsoft Copilot ਹਾਰਨੈੱਸ ਵਰਤਣ ਵਾਲੇ ਪ੍ਰੌਮਪਟ ਏਜੰਟ 'ਤੇ ਹੁਨਰ ਪਿੰਨ ਕੀਤਾ ਜਾ ਸਕਦਾ ਹੈ (ਪ੍ਰੀਵਿਊ), ਜੋੜਿਆ ਜਾ ਸਕਦਾ ਹੈ
ਟੂਲਬਾਕਸ ਨਾਲ, ਜਾਂ ਏਜੰਟ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਡਾਊਨਲੋਡ ਕੀਤਾ ਜਾ ਸਕਦਾ ਹੈ।

## 2. ਮੈਮਰੀ

### ਐਂਬੈਡਿੰਗ ਡਿਪਲੌਇਮੈਂਟ ਬਣਾਓ

ਮੈਮਰੀ ਸਟੋਰ ਲਈ ਐਂਬੈਡਿੰਗ ਡਿਪਲੌਇਮੈਂਟ ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ। ਆਪਣੇ Foundry ਖਾਤੇ ਵਿੱਚ ਇੱਕ ਬਣਾਓ (ਡਿਪਲੌਇਮੈਂਟ ਇੱਥੇ ਰਹਿੰਦੇ ਹਨ
ਖਾਤੇ ਵਿੱਚ, ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ ਨਹੀਂ). ਇਸ ਪਾਠ ਲਈ ਸਮਰੱਥਾ 1 ਕਾਫ਼ੀ ਹੈ। ਜੇ `Standard` ਉਪਲਬਧ ਨਹੀਂ ਹੈ
ਤੁਹਾਡੇ ਖੇਤਰ ਵਿੱਚ, ਤਾਂ ਵਰਤੋ `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### ਵਾਤਾਵਰਣ ਸੈੱਟ ਕਰੋ

ਕਾਪੀ ਕਰੋ `.env.example`, ਇਸਨੂੰ ਭਰੋ ਅਤੇ ਐਕਸਪੋਰਟ ਕਰੋ। ਇੱਕ ਸੈਸ਼ਨ ਲਈ ਉਦਾਹਰਨ:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### ਸਟੋਰ ਅਤੇ ਏਜੰਟ ਬਣਾਓ, ਫਿਰ ਡੈਮੋ ਚਲਾਓ

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` ਮੈਮਰੀ ਸਟੋਰ ਬਣਾਉਂਦਾ ਹੈ (`MemoryStoreDefaultDefinition` ਤੁਹਾਡੇ ਚੈਟ ਅਤੇ ਐਂਬੈਡਿੰਗ ਮਾਡਲਾਂ ਨਾਲ,
ਵਰਤੋਂਕਾਰ ਪ੍ਰੋਫ਼ਾਈਲ ਅਤੇ ਚੈਟ ਸਾਰ ਚਾਲੂ ਕੀਤੇ ਹੋਏ) ਅਤੇ ਇੱਕ ਪ੍ਰੌਮਪਟ ਏਜੰਟ ਨਾਲ `MemorySearchPreviewTool`. ਟੂਲ ਦਾ
ਸਕੋਪ ਹੈ `{{$userId}}`, ਜੋ Foundry ਵੱਲੋਂ ਭਰਿਆ ਜਾਂਦਾ ਹੈ `x-memory-user-id` ਹੈਡਰ ਤੋਂ ਜੋ ਤੁਸੀਂ ਹਰ ਕਾਲ 'ਤੇ ਭੇਜਦੇ ਹੋ।

`demo` ਤਿੰਨ ਗੱਲਬਾਤਾਂ ਚਲਾਉਂਦਾ ਹੈ:

1. Alice ਦੱਸਦੀ ਹੈ ਕਿ ਉਹ ਸ਼ਾਕਾਹਾਰੀ ਹੈ, ਡਾਰਕ ਰੋਸਟ ਕੌਫ਼ੀ ਪਸੰਦ ਕਰਦੀ ਹੈ ਅਤੇ Python ਵਿੱਚ ਕੰਮ ਕਰਦੀ ਹੈ।
2. ਸਕ੍ਰਿਪਟ ਉਡੀਕ ਕਰਦੀ ਹੈ **ਇੱਕ ਵਾਰ** (ਡਿਫ਼ਾਲਟ 70 s) ਕਿਉਂਕਿ ਜਾਣਕਾਰੀ ਕੱਢਣ ਦੀ ਪ੍ਰਕਿਰਿਆ ਅਸਮਕਾਲੀ ਹੈ ਅਤੇ
   `update_delay`.
3. ਵੱਲੋਂ ਡੀਬਾਊਂਸ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। Alice ਲਈ ਬਿਲਕੁਲ ਨਵੀਂ ਗੱਲਬਾਤ ਵਿੱਚ ਪੁੱਛਿਆ ਜਾਂਦਾ ਹੈ ਕਿ ਕੀ ਆਰਡਰ ਕਰਨਾ ਹੈ। ਏਜੰਟ ਨੂੰ ਉਸਦੇ ਤੱਥ ਯਾਦ ਹਨ।
4. Bob ਲਈ ਨਵੀਂ ਗੱਲਬਾਤ ਵਿੱਚ ਉਹੀ ਸਵਾਲ ਪੁੱਛਿਆ ਜਾਂਦਾ ਹੈ। ਏਜੰਟ ਉਸ ਬਾਰੇ ਕੁਝ ਨਹੀਂ ਜਾਣਦਾ।

ਦੇਖਿਆ ਗਿਆ ਆਉਟਪੁੱਟ (ਸੰਖੇਪ ਕੀਤਾ ਗਿਆ):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ਵਰਤੋਂਕਾਰ ਦੀਆਂ ਮੈਮਰੀਆਂ ਦੀ ਜਾਂਚ ਕਰੋ ਅਤੇ ਮਿਟਾਓ

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

ਪੰਜ ਆਈਟਮਾਂ ਵਿੱਚ ਪ੍ਰੋਫ਼ਾਈਲ ਤੱਥ, ਗੱਲਬਾਤ ਦਾ ਸਾਰ ਅਤੇ ਦੋ *ਕਾਰਜ-ਵਿਧੀ ਸੰਬੰਧੀ* ਆਈਟਮਾਂ ਸ਼ਾਮਲ ਸਨ (ਸਿੱਖੀਆਂ
ਹਦਾਇਤਾਂ). ਕਾਰਜ-ਵਿਧੀ ਸੰਬੰਧੀ ਮੈਮਰੀ ਡਿਫ਼ਾਲਟ ਰੂਪ ਵਿੱਚ ਚਾਲੂ ਹੁੰਦੀ ਹੈ, ਇਸ ਲਈ ਤੁਹਾਡੇ ਵੱਲੋਂ ਲਿਖੇ ਤੱਥਾਂ ਤੋਂ ਵੱਧ ਦੀ ਉਮੀਦ ਰੱਖੋ।

### ਗੋਪਨੀਯਤਾ ਅਤੇ ਸੁਰੱਖਿਆ

- ਮੈਮਰੀ ਸਟੋਰ ਨਿੱਜੀ ਡੇਟਾ ਸੰਭਾਲਦੇ ਹਨ। ਵਰਤੋਂਕਾਰਾਂ ਨੂੰ ਦੱਸੋ ਕਿ ਕੀ ਰੱਖਿਆ ਜਾਂਦਾ ਹੈ ਅਤੇ ਉਹਨਾਂ ਨੂੰ ਇਸਨੂੰ ਮਿਟਾਉਣ ਦਾ ਤਰੀਕਾ ਦਿਓ
  (`delete_scope` ਪ੍ਰਤੀ ਵਰਤੋਂਕਾਰ; ਸਟੋਰ ਮਿਟਾਉਣਾ ਵਾਪਸ ਨਹੀਂ ਲਿਆ ਜਾ ਸਕਦਾ).
- ਵਰਤੋ `user_profile_details` ਸੰਵੇਦਨਸ਼ੀਲ ਡੇਟਾ ਨੂੰ ਬਾਹਰ ਰੱਖਣ ਲਈ, ਅਤੇ `default_ttl_seconds` (ਬਣਾਉਣ ਵੇਲੇ ਸੈੱਟ ਕਰੋ)
  ਆਟੋਮੈਟਿਕ ਮਿਆਦ ਪੁੱਗਣ ਲਈ।
- ਪ੍ਰੌਮਪਟ ਇੰਜੈਕਸ਼ਨ ਰਾਹੀਂ ਮੈਮਰੀ ਨੂੰ ਦੂਸ਼ਿਤ ਕੀਤਾ ਜਾ ਸਕਦਾ ਹੈ। Content Safety ਵਰਤੋ ਅਤੇ ਵਿਰੋਧੀ ਹਮਲਿਆਂ ਦੀ ਜਾਂਚ ਕਰੋ।
- ਸੀਮਾਵਾਂ: ਪ੍ਰਤੀ ਸਟੋਰ 100 ਸਕੋਪ ਅਤੇ ਪ੍ਰਤੀ ਸਕੋਪ 10,000 ਮੈਮਰੀਆਂ। VNet ਨਾਲ ਸਮਰਥਿਤ ਨਹੀਂ।

## 3. ਹੁਨਰ

ਇਸ ਫੋਲਡਰ ਵਿੱਚ ਹੁਨਰ ਦੇ ਦੋ ਸੰਸਕਰਣ ਹਨ `skills/dev-onboarding/v1` ਅਤੇ `v2`। ਸੰਸਕਰਣ 2 ਇੱਕ
ਲਾਜ਼ਮੀ ਸੁਰੱਖਿਆ-ਸਿਖਲਾਈ ਕਦਮ ਜੋੜਦਾ ਹੈ। ਹਰ ਫੋਲਡਰ ਵਿੱਚ ਇੱਕ `SKILL.md` ਹੁੰਦਾ ਹੈ, ਜਿਸ ਵਿੱਚ `name` ਅਤੇ `description` ਫਰੰਟ
ਮੈਟਰ (ਦੋਵੇਂ ਬਿਨਾਂ ਕੋਟਾਂ ਦੇ; ਨਾਮ ਛੋਟੇ ਅੱਖਰਾਂ, ਅੰਕਾਂ ਅਤੇ ਹਾਈਫ਼ਨਾਂ ਨਾਲ ਬਣਿਆ ਹੋਵੇ ਅਤੇ ਵੱਧ ਤੋਂ ਵੱਧ 64 ਅੱਖਰਾਂ ਦਾ ਹੋਵੇ).

### azd ਨਾਲ

ਕਮਾਂਡ ਸਮੂਹ `azd ai skill` (ਇਕਵਚਨ)ਵਿੱਚ ਹੈ। ਫਰੰਟ-ਮੈਟਰ ਦਾ `name` ਹੁਨਰ ਦੇ ਨਾਮ ਨਾਲ ਮੇਲ ਖਾਣਾ ਲਾਜ਼ਮੀ ਹੈ,
ਇਸ ਲਈ ਫੋਲਡਰ ਦੀ ਉਹ ਕਾਪੀ ਵਰਤੋ ਜਿਸਦਾ `name` ਤੁਹਾਡੇ ਵੱਲੋਂ ਬਣਾਏ ਹੁਨਰ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੋਵੇ।

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` ਮੌਜੂਦਾ ਸੰਸਕਰਣ ਨੂੰ ਕਦੇ ਨਹੀਂ ਬਦਲਦਾ; ਇਹ ਅਗਲਾ ਸੰਸਕਰਣ ਬਣਾਉਂਦਾ ਹੈ। `--set-default-version` ਨੂੰ ਬਦਲਦਾ ਹੈ
ਵਾਪਸ ਜਾਣ ਲਈ ਡਿਫ਼ਾਲਟ।

### SDK ਨਾਲ

`manage_skill.py` ਵਰਤਦਾ ਹੈ `project.beta.skills`। ਇਹ ਫੋਲਡਰ ਨੂੰ ਜ਼ਿਪ ਕਰਦਾ ਹੈ (ਨਾਲ `SKILL.md` ਆਰਕਾਈਵ ਦੇ
ਰੂਟ 'ਤੇ), ਨਾਮ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ ਅਤੇ ਇਸਨੂੰ ਅੱਪਲੋਡ ਕਰਦਾ ਹੈ।

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

ਕਿਸੇ ਸੰਸਕਰਣ ਨੂੰ ਅੱਪਲੋਡ ਕਰਨ ਨਾਲ ਉਹ ਡਿਫ਼ਾਲਟ ਵੀ ਬਣ ਜਾਂਦਾ ਹੈ, ਇਸ ਲਈ ਚਲਾਓ `default` ਜਦੋਂ ਤੁਸੀਂ ਪਿਛਲੇ ਸੰਸਕਰਣ 'ਤੇ ਵਾਪਸ ਜਾਣਾ ਚਾਹੋ।

### ਏਜੰਟ ਨਾਲ ਜੋੜੋ ਅਤੇ ਪੁੱਛੋ

ਜੋੜਨ ਲਈ ਅਜਿਹਾ ਖੇਤਰ ਅਤੇ ਪ੍ਰੋਜੈਕਟ ਲੋੜੀਂਦਾ ਹੈ ਜੋ Microsoft Copilot ਹਾਰਨੈੱਸ ਦਾ ਸਮਰਥਨ ਕਰਦੇ ਹੋਣ (ਪ੍ਰੀਵਿਊ). ਇੱਕ
ਸੰਸਕਰਣ ਪਿੰਨ ਕਰੋ ਤਾਂ ਜੋ ਡਿਫ਼ਾਲਟ ਬਦਲਣ 'ਤੇ ਏਜੰਟ ਨਾ ਬਦਲੇ:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

ਜਵਾਬ ਨੇ ਹੁਨਰ ਦੀ ਜਾਂਚ-ਸੂਚੀ ਦੀ ਪਾਲਣਾ ਕੀਤੀ, ਜਿਸ ਵਿੱਚ ਸੰਸਕਰਣ 2 ਦਾ ਸੁਰੱਖਿਆ ਕਦਮ ਵੀ ਸ਼ਾਮਲ ਸੀ। ਹਾਰਨੈੱਸ ਏਜੰਟ
ਸਿਰਫ਼ ਆਪਣੇ ਏਜੰਟ ਐਂਡਪੌਇੰਟ ਰਾਹੀਂ ਹੀ ਪਹੁੰਚਯੋਗ ਹੁੰਦੇ ਹਨ ਅਤੇ ਹਰ ਕਾਲ 'ਤੇ ਗੱਲਬਾਤ ਲੋੜੀਂਦੀ ਹੁੰਦੀ ਹੈ, ਜਿਸਨੂੰ
`ask` ਸੰਭਾਲਦਾ ਹੈ।

## 4. ਸਾਫ਼-ਸਫ਼ਾਈ

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API ਨਾਲ ਹੁਨਰ ਏਜੰਟ ਮਿਟਾਓ (`force`), ਫਿਰ ਐਂਬੈਡਿੰਗ ਡਿਪਲੌਇਮੈਂਟ ਮਿਟਾਓ:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## ਸਮੱਸਿਆ-ਨਿਵਾਰਣ

| ਲੱਛਣ | ਹੱਲ |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | ਵਰਤੋ `--sku-name GlobalStandard`. |
| Alice ਦੇ ਦੂਜੇ ਸੈਸ਼ਨ ਵਿੱਚ ਯਾਦ ਨਹੀਂ ਆਉਂਦਾ | ਜਾਣਕਾਰੀ ਕੱਢਣ ਦੀ ਪ੍ਰਕਿਰਿਆ ਅਸਮਕਾਲੀ ਹੈ। ਇਸ ਤੋਂ ਵੱਧ ਉਡੀਕ ਕਰੋ `MEMORY_UPDATE_DELAY`, ਜਾਂ ਵਧਾਓ `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ਪ੍ਰਮਾਣੀਕਰਨ ਗਲਤੀ ਨਾਲ ਫੇਲ੍ਹ ਹੁੰਦਾ ਹੈ | azd ਆਪਣਾ ਵੱਖਰਾ ਸਾਈਨ-ਇਨ ਰੱਖਦਾ ਹੈ: ਚਲਾਓ `azd auth login`. SDK ਸਕ੍ਰਿਪਟ ਵਰਤਦੀ ਹੈ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ਵਰਤੋ `get_openai_client(agent_name=...)` ਦੇ ਤੌਰ 'ਤੇ `manage_skill.py ask` ਕਰਦਾ ਹੈ। |
| `conversation parameter is required` | ਪਹਿਲਾਂ ਗੱਲਬਾਤ ਬਣਾਓ ਅਤੇ ਉਸਦੀ ID ਦਿਓ। |
| ਹੁਨਰ ਅੱਪਲੋਡ ਰੱਦ ਕੀਤਾ ਗਿਆ | ਕੋਟਾਂ ਤੋਂ ਬਿਨਾਂ `name` ਅਤੇ `description`, ਨਾਮ ਹੁਨਰ ਦੇ ਨਾਮ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੋਵੇ, ਵੱਧ ਤੋਂ ਵੱਧ 512 ਫ਼ਾਈਲਾਂ। |

## ਕੀ ਜਾਂਚਿਆ ਗਿਆ

**ਸਿੱਧੀ ਜਾਂਚ (10 ਦਸੰਬਰ 2026, ਅਸਥਾਈ ਪ੍ਰੋਜੈਕਟ, North Central US):** ਐਂਬੈਡਿੰਗ ਡਿਪਲੌਇਮੈਂਟ ਬਣਾਉਣਾ,
ਮੈਮਰੀ ਸਟੋਰ ਅਤੇ ਏਜੰਟ; ਇੱਕ ਵਰਤੋਂਕਾਰ ਲਈ ਗੱਲਬਾਤਾਂ ਵਿਚਕਾਰ ਯਾਦ ਅਤੇ ਦੂਜੇ ਲਈ ਅਲੱਗਾਵ;
`search_memories`, `delete_scope`, ਸਟੋਰ ਅਤੇ ਏਜੰਟ ਮਿਟਾਉਣਾ; SDK ਨਾਲ ਹੁਨਰ ਬਣਾਉਣਾ, ਦੂਜਾ ਸੰਸਕਰਣ ਬਣਾਉਣਾ, ਸੂਚੀ ਬਣਾਉਣਾ,
ਸੰਸਕਰਣ, ਡਿਫ਼ਾਲਟ ਬਦਲਣਾ, Copilot ਹਾਰਨੈੱਸ ਏਜੰਟ ਨਾਲ ਜੋੜਨਾ, ਇੱਕ `ask`, ਅਤੇ ਮਿਟਾਉਣਾ; ਐਂਬੈਡਿੰਗ
ਡਿਪਲੌਇਮੈਂਟ ਮਿਟਾਉਣਾ।

**ਸਿੱਧੀ ਜਾਂਚ ਨਹੀਂ ਕੀਤੀ:** ਦੇ `azd ai skill` ਕਮਾਂਡਾਂ (ਟੈਸਟ
ਵਾਤਾਵਰਣ ਵਿੱਚ azd ਪ੍ਰਮਾਣੀਕਰਨ ਫੇਲ੍ਹ ਹੋਇਆ, ਇਸ ਲਈ ਉਹਨਾਂ ਦੀ ਸਿਰਫ਼ CLI ਮਦਦ ਨਾਲ ਔਫ਼ਲਾਈਨ ਜਾਂਚ ਕੀਤੀ ਗਈ), `azd ai skill download`, ਅਤੇ
ਟੂਲਬਾਕਸ ਨਾਲ ਹੁਨਰ ਜੋੜਨਾ।

**ਔਫ਼ਲਾਈਨ ਜਾਂਚ:** `tests/test_memory_and_skills.py` ਹੁਨਰ ਦੇ ਫਰੰਟ ਮੈਟਰ ਅਤੇ ਸੰਸਕਰਣਾਂ, README
ਕਮਾਂਡਾਂ ਅਤੇ ਨਮੂਨਾ ਸਹਾਇਕਾਂ ਦੀ ਜਾਂਚ ਕਰਦੀ ਹੈ, ਬਿਨਾਂ ਨੈੱਟਵਰਕ ਦੇ।

## ਸਰੋਤ

- [Foundry Agent Service ਵਿੱਚ ਮੈਮਰੀ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [ਮੈਮਰੀ ਬਣਾਓ ਅਤੇ ਵਰਤੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [ਹੁਨਰ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ਹਾਰਨੈੱਸ ਨਾਲ ਟੂਲ ਅਤੇ ਹੁਨਰ ਵਰਤੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ਮਾਡਲ ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸੂਚੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ਫਾਰਮੈਟ](https://agentskills.io)

## ਅਗਲੇ ਕਦਮ

ਵਾਪਸ ਜਾਓ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md) ਗੱਲਬਾਤ ਸਟੋਰੇਜ ਲਈ, ਜਾਂ
ਜਾਓ [ਪਾਠ 6](../lesson-6-toolbox/README.md) ਟੂਲਾਂ ਦਾ ਪ੍ਰਬੰਧਨ ਕਰਨ ਅਤੇ ਹੁਨਰਾਂ ਨੂੰ ਟੂਲਬਾਕਸ ਨਾਲ ਜੋੜਨ ਲਈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->