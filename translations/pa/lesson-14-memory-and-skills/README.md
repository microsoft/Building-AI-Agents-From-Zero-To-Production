# ਪਾਠ 14: Foundry ਏਜੰਟਾਂ ਲਈ ਲੰਬੇ ਸਮੇਂ ਦੀ ਯਾਦ ਅਤੇ ਮੁੜ-ਵਰਤਣਯੋਗ ਹੁਨਰ (ਪੂਰਵ-ਝਲਕ)

> **ਸਥਿਤੀ: ਪੂਰਵ-ਝਲਕ। 10 ਦਸੰਬਰ 2026 ਨੂੰ ਜਾਂਚਿਆ ਗਿਆ.** ਮੈਮਰੀ ਸਟੋਰ, ਮੈਮਰੀ ਖੋਜ ਟੂਲ, Foundry
> ਹੁਨਰ ਅਤੇ Microsoft Copilot ਹਾਰਨੈੱਸ—ਇਹ ਸਭ ਪੂਰਵ-ਝਲਕ ਵਿਸ਼ੇਸ਼ਤਾਵਾਂ ਹਨ। ਨਾਂ, ਸੀਮਾਵਾਂ ਅਤੇ ਖੇਤਰ
> ਬਦਲ ਸਕਦੇ ਹਨ। ਵੇਖੋ [Microsoft Azure ਪੂਰਵ-ਝਲਕਾਂ ਲਈ ਪੂਰਕ ਵਰਤੋਂ ਦੀਆਂ ਸ਼ਰਤਾਂ](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## ਤੁਸੀਂ ਕੀ ਸਿੱਖੋਗੇ

- ਕਿਵੇਂ ਇੱਕ **ਮੈਮਰੀ ਸਟੋਰ** ਗੱਲਬਾਤਾਂ ਦੌਰਾਨ ਵਰਤੋਂਕਾਰ ਬਾਰੇ ਤੱਥ ਸੰਭਾਲਦਾ ਹੈ, ਅਤੇ ਇਹ ਇਸ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰਾ ਹੈ
  ਵਿੱਚ ਗੱਲਬਾਤ ਸਟੋਰੇਜ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md).
- ਵਰਤੋਂਕਾਰ ਅਨੁਸਾਰ ਮੈਮਰੀ ਦਾ ਦਾਇਰਾ ਕਿਵੇਂ ਨਿਰਧਾਰਤ ਕਰਨਾ ਹੈ, ਮੈਮਰੀ ਖੋਜ ਟੂਲ ਨਾਲ ਇਸਨੂੰ ਏਜੰਟ ਨਾਲ ਕਿਵੇਂ ਜੋੜਨਾ ਹੈ, ਅਤੇ
  ਵਰਤੋਂਕਾਰ ਦੀਆਂ ਮੈਮਰੀਆਂ ਕਿਵੇਂ ਮਿਟਾਉਣੀਆਂ ਹਨ।
- ਕਿਵੇਂ ਇੱਕ **ਹੁਨਰ** (ਵਰਜਨ ਵਾਲਾ `SKILL.md` ਪੈਕੇਜ)ਬਣਾਉਣਾ, ਵਰਜਨ 2 ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਨਾ ਅਤੇ ਇੱਕ ਪਿੰਨ ਕੀਤਾ
  ਵਰਜਨ ਏਜੰਟ ਨਾਲ ਜੋੜਨਾ।
- ਹੁਨਰ ਤੁਹਾਡੇ ਵੱਲੋਂ ਨਿਯੰਤਰਿਤ ਕੀਤੇ ਟੂਲਾਂ ਅਤੇ MCP ਸਰਵਰਾਂ ਤੋਂ ਕਿਵੇਂ ਵੱਖਰੇ ਹਨ [ਪਾਠ 6](../lesson-6-toolbox/README.md).

## ਪੂਰਵ-ਲੋੜਾਂ

| ਲੋੜ | ਵੇਰਵਾ |
|------|--------|
| Foundry ਪ੍ਰੋਜੈਕਟ | ਮੈਮਰੀ ਨੂੰ ਸਮਰਥਨ ਦੇਣ ਵਾਲੇ ਖੇਤਰ ਵਿੱਚ Microsoft Foundry ਪ੍ਰੋਜੈਕਟ (ਅਤੇ ਹੁਨਰ ਜੋੜਨ ਦੇ ਪੜਾਅ ਲਈ Copilot ਹਾਰਨੈੱਸ)। Learn ਦੇ ਪੰਨਿਆਂ ਵਿੱਚ ਜਾਂਚੋ [ਸਰੋਤ](#sources). |
| ਭੂਮਿਕਾ | ਪ੍ਰੋਜੈਕਟ ਉੱਤੇ Foundry User |
| ਚੈਟ ਮਾਡਲ | ਇੱਕ `gpt-5.1` ਡਿਪਲੋਇਮੈਂਟ (`FOUNDRY_MODEL`) |
| ਐਮਬੈਡਿੰਗ ਮਾਡਲ | ਉਸੇ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਇੱਕ ਐਮਬੈਡਿੰਗ ਡਿਪਲੋਇਮੈਂਟ (`MEMORY_EMBEDDING_MODEL`)। Learn ਦੀ ਉਦਾਹਰਨ `text-embedding-3-small`ਹੈ। ਚੋਣ ਕਰਨ ਤੋਂ ਪਹਿਲਾਂ ਮਾਡਲ ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸਾਰਣੀ ਵੇਖੋ। |
| ਟੂਲ | Python 3.12+, Azure CLI ਵਿੱਚ ਸਾਈਨ ਇਨ ਕੀਤਾ ਹੋਇਆ (`az login`), `azd` 1.40.2 ਜਾਂ ਇਸ ਤੋਂ ਬਾਅਦ ਦਾ, ਨਾਲ `azure.ai.skills` 1.0.1 ਐਕਸਟੈਂਸ਼ਨ |
| ਪੈਕੇਜ | `pip install -r requirements.txt` (ਵਰਤਦਾ ਹੈ `azure-ai-projects` 2.11.0) |
| ਲਾਗਤ | ਐਮਬੈਡਿੰਗ ਡਿਪਲੋਇਮੈਂਟ, ਮਾਡਲ ਕਾਲਾਂ ਅਤੇ ਮੈਮਰੀ ਕੱਢਣ ਲਈ ਬਿਲ ਲੱਗਦਾ ਹੈ। ਸਮਰੱਥਾ ਘੱਟ ਰੱਖੋ ਅਤੇ ਅੰਤ ਵਿੱਚ ਸਾਫ਼-ਸਫ਼ਾਈ ਕਰੋ। |

## 1. ਧਾਰਨਾਵਾਂ

### ਮੈਮਰੀ ਬਨਾਮ ਗੱਲਬਾਤ ਦਾ ਇਤਿਹਾਸ

| | ਗੱਲਬਾਤ ਸਟੋਰੇਜ (ਪਾਠ 5) | ਮੈਮਰੀ ਸਟੋਰ (ਇਸ ਪਾਠ ਵਿੱਚ, ਪੂਰਵ-ਝਲਕ) | ਤੁਹਾਡੇ ਵੱਲੋਂ ਖੁਦ ਸੰਭਾਲਿਆ ਗਿਆ ਇਤਿਹਾਸ |
|---|---|---|---|
| ਇਸ ਵਿੱਚ ਹੁੰਦਾ ਹੈ | ਇੱਕ ਗੱਲਬਾਤ ਦਾ ਹਰ ਵਾਰੀ ਦਾ ਸੁਨੇਹਾ | ਸੰਖੇਪ ਕੀਤੇ ਵਰਤੋਂਕਾਰ ਤੱਥ, ਸਾਰਾਂਸ਼ ਅਤੇ ਸਿੱਖੀਆਂ ਹਦਾਇਤਾਂ | ਜੋ ਵੀ ਤੁਸੀਂ ਤਿਆਰ ਕਰੋ |
| ਮਿਆਦ | ਇੱਕ ਗੱਲਬਾਤ | ਗੱਲਬਾਤਾਂ ਵਿਚਕਾਰ, ਇਸ ਕੁੰਜੀ ਨਾਲ `scope` | ਜਦੋਂ ਤੱਕ ਤੁਸੀਂ ਇਸਨੂੰ ਮਿਟਾ ਨਹੀਂ ਦਿੰਦੇ |
| ਕੱਢਣਾ | ਕੋਈ ਨਹੀਂ (ਦੁਬਾਰਾ ਚਲਾਉਣਾ) | ਚੈਟ ਮਾਡਲ ਆਪਣੇ ਆਪ ਕਰਦਾ ਹੈ, ਫਿਰ ਖੋਜ ਲਈ ਐਮਬੈਡ ਕਰਦਾ ਹੈ | ਤੁਸੀਂ ਲਿਖਦੇ ਹੋ |
| ਲੋੜ ਹੈ | ਇੱਕ ਗੱਲਬਾਤ ID | ਚੈਟ ਮਾਡਲ, ਐਮਬੈਡਿੰਗ ਮਾਡਲ, ਹਰ ਵਰਤੋਂਕਾਰ ਲਈ ਇੱਕ ਦਾਇਰਾ | ਇੱਕ ਡਾਟਾਬੇਸ ਅਤੇ ਜਾਣਕਾਰੀ ਮੁੜ-ਪ੍ਰਾਪਤ ਕਰਨ ਵਾਲਾ ਕੋਡ |
| ਮਿਟਾਉਣਾ | ਗੱਲਬਾਤ ਮਿਟਾਓ | `delete_scope` ਇੱਕ ਵਰਤੋਂਕਾਰ ਲਈ, ਜਾਂ ਸਟੋਰ ਮਿਟਾਓ | ਤੁਹਾਡਾ ਕੋਡ |

ਮੈਮਰੀ ਉਹਨਾਂ ਤੱਥਾਂ ਲਈ ਵਰਤੋ ਜੋ ਏਜੰਟ ਨੇ *ਸਿੱਖੇ* ਕਿਸੇ ਵਿਅਕਤੀ ਬਾਰੇ। ਚੁਣੀਂਦੇ ਗਿਆਨ ਲਈ Foundry IQ ਜਾਂ AI Search ਵਰਤੋ, ਅਤੇ
ਵਰਤੋਂਕਾਰ ਦੇ ਆਪਣੇ ਦਸਤਾਵੇਜ਼ਾਂ ਲਈ ਫ਼ਾਈਲ ਖੋਜ ਵਰਤੋ।

### ਹੁਨਰ ਬਨਾਮ ਟੂਲ ਬਨਾਮ MCP

| | ਟੂਲ ਜਾਂ MCP ਸਰਵਰ ([ਪਾਠ 6](../lesson-6-toolbox/README.md)) | ਹੁਨਰ (ਇਸ ਪਾਠ ਵਿੱਚ, ਪੂਰਵ-ਝਲਕ) |
|---|---|---|
| ਇਹ ਕੀ ਹੈ | ਇੱਕ ਕਾਲ ਕੀਤਾ ਜਾ ਸਕਣ ਵਾਲਾ ਅੰਤ-ਬਿੰਦੂ ਜੋ *ਕਰਦਾ ਹੈ* ਕੁਝ | ਇੱਕ ਫੋਲਡਰ ਜਿਸ ਵਿੱਚ `SKILL.md` ਹੁੰਦਾ ਹੈ, ਜੋ ਮਾਡਲ ਨੂੰ ਦੱਸਦਾ ਹੈ *ਕਿਵੇਂ* ਕੁਝ ਕਰਨਾ ਹੈ |
| ਵਰਜਨਿੰਗ | ਟੂਲਬਾਕਸ ਦੇ ਵਰਜਨ | ਅਬਦਲਣਯੋਗ ਹੁਨਰ ਵਰਜਨ ਅਤੇ ਬਦਲਿਆ ਜਾ ਸਕਣ ਵਾਲਾ ਡਿਫ਼ਾਲਟ |
| ਕੋਡ ਚਲਾਉਂਦਾ ਹੈ | ਹਾਂ, ਸਰਵਰ ਉੱਤੇ | ਨਹੀਂ, ਇਹ ਹਦਾਇਤਾਂ ਹਨ (ਨਾਲ ਹੀ ਵਿਕਲਪਿਕ ਹਵਾਲਾ ਫ਼ਾਈਲਾਂ) |

Microsoft Copilot ਹਾਰਨੈੱਸ ਵਰਤਣ ਵਾਲੇ prompt agent ਉੱਤੇ ਹੁਨਰ ਪਿੰਨ ਕੀਤਾ ਜਾ ਸਕਦਾ ਹੈ (ਪੂਰਵ-ਝਲਕ), ਨਾਲ ਜੋੜਿਆ ਜਾ ਸਕਦਾ ਹੈ
ਇੱਕ ਟੂਲਬਾਕਸ ਨਾਲ, ਜਾਂ ਏਜੰਟ ਪ੍ਰੋਜੈਕਟ ਵਿੱਚ ਡਾਊਨਲੋਡ ਕੀਤਾ ਜਾ ਸਕਦਾ ਹੈ।

## 2. ਮੈਮਰੀ

### ਐਮਬੈਡਿੰਗ ਡਿਪਲੋਇਮੈਂਟ ਬਣਾਓ

ਮੈਮਰੀ ਸਟੋਰ ਲਈ ਐਮਬੈਡਿੰਗ ਡਿਪਲੋਇਮੈਂਟ ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ। ਆਪਣੇ Foundry ਖਾਤੇ ਵਿੱਚ ਇੱਕ ਬਣਾਓ (ਡਿਪਲੋਇਮੈਂਟ ਰਹਿੰਦੇ ਹਨ
ਖਾਤੇ ਵਿੱਚ, ਸਬਸਕ੍ਰਿਪਸ਼ਨ ਵਿੱਚ ਨਹੀਂ). ਇਸ ਪਾਠ ਲਈ ਸਮਰੱਥਾ 1 ਕਾਫ਼ੀ ਹੈ। ਜੇ `Standard` ਪੇਸ਼ ਨਹੀਂ ਕੀਤਾ ਜਾਂਦਾ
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

ਕਾਪੀ ਕਰੋ `.env.example`, ਇਸ ਵਿੱਚ ਵੇਰਵੇ ਭਰੋ ਅਤੇ ਇਸਨੂੰ ਐਕਸਪੋਰਟ ਕਰੋ। ਇੱਕ ਸੈਸ਼ਨ ਦੀ ਉਦਾਹਰਨ:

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

`setup` ਮੈਮਰੀ ਸਟੋਰ ਬਣਾਉਂਦਾ ਹੈ (`MemoryStoreDefaultDefinition` ਤੁਹਾਡੇ ਚੈਟ ਅਤੇ ਐਮਬੈਡਿੰਗ ਮਾਡਲਾਂ ਨਾਲ,
ਵਰਤੋਂਕਾਰ ਪ੍ਰੋਫ਼ਾਈਲ ਅਤੇ ਚੈਟ ਸਾਰਾਂਸ਼ ਸਮਰਥਿਤ ਕਰਕੇ) ਅਤੇ ਇੱਕ prompt agent ਨਾਲ `MemorySearchPreviewTool`. ਟੂਲ ਦਾ
ਦਾਇਰਾ ਹੈ `{{$userId}}`, ਜੋ Foundry ਹਰ ਕਾਲ ਉੱਤੇ ਤੁਹਾਡੇ ਵੱਲੋਂ ਭੇਜੇ ਗਏ `x-memory-user-id` ਹੈਡਰ ਤੋਂ ਭਰਦਾ ਹੈ।

`demo` ਤਿੰਨ ਗੱਲਬਾਤਾਂ ਚਲਾਉਂਦਾ ਹੈ:

1. ਐਲਿਸ ਦੱਸਦੀ ਹੈ ਕਿ ਉਹ ਸ਼ਾਕਾਹਾਰੀ ਹੈ, ਡਾਰਕ ਰੋਸਟ ਕੌਫ਼ੀ ਪਸੰਦ ਕਰਦੀ ਹੈ ਅਤੇ Python ਵਿੱਚ ਕੰਮ ਕਰਦੀ ਹੈ।
2. ਸਕ੍ਰਿਪਟ ਉਡੀਕ ਕਰਦੀ ਹੈ **ਇੱਕ ਵਾਰ** (ਡਿਫ਼ਾਲਟ 70 s) ਕਿਉਂਕਿ ਜਾਣਕਾਰੀ ਕੱਢਣ ਦੀ ਪ੍ਰਕਿਰਿਆ ਅਸਿੰਕ੍ਰੋਨਸ ਹੈ ਅਤੇ
   `update_delay`.
3. ਐਲਿਸ ਲਈ ਬਿਲਕੁਲ ਨਵੀਂ ਗੱਲਬਾਤ ਪੁੱਛਦੀ ਹੈ ਕਿ ਕੀ ਆਰਡਰ ਕਰਨਾ ਚਾਹੀਦਾ ਹੈ। ਏਜੰਟ ਉਸਦੇ ਤੱਥ ਯਾਦ ਕਰਦਾ ਹੈ।
4. ਬੌਬ ਲਈ ਨਵੀਂ ਗੱਲਬਾਤ ਉਹੀ ਸਵਾਲ ਪੁੱਛਦੀ ਹੈ। ਏਜੰਟ ਉਸ ਬਾਰੇ ਕੁਝ ਨਹੀਂ ਜਾਣਦਾ।

ਦੇਖਿਆ ਗਿਆ ਆਉਟਪੁੱਟ (ਸੰਖੇਪ ਕੀਤਾ ਹੋਇਆ):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ਵਰਤੋਂਕਾਰ ਦੀਆਂ ਮੈਮਰੀਆਂ ਵੇਖੋ ਅਤੇ ਮਿਟਾਓ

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

ਇਨ੍ਹਾਂ ਪੰਜ ਆਈਟਮਾਂ ਵਿੱਚ ਪ੍ਰੋਫ਼ਾਈਲ ਤੱਥ, ਇੱਕ ਚੈਟ ਸਾਰਾਂਸ਼ ਅਤੇ ਦੋ *ਕਾਰਜ-ਵਿਧੀ ਸੰਬੰਧੀ* ਆਈਟਮਾਂ ਸ਼ਾਮਲ ਸਨ (ਸਿੱਖੀਆਂ
ਹਦਾਇਤਾਂ). ਕਾਰਜ-ਵਿਧੀ ਸੰਬੰਧੀ ਮੈਮਰੀ ਮੂਲ ਰੂਪ ਵਿੱਚ ਚਾਲੂ ਹੁੰਦੀ ਹੈ, ਇਸ ਲਈ ਤੁਹਾਡੇ ਲਿਖੇ ਤੱਥਾਂ ਤੋਂ ਵੱਧ ਦੀ ਉਮੀਦ ਰੱਖੋ।

### ਪਰਦੇਦਾਰੀ ਅਤੇ ਸੁਰੱਖਿਆ

- ਮੈਮਰੀ ਸਟੋਰਾਂ ਵਿੱਚ ਨਿੱਜੀ ਡਾਟਾ ਹੁੰਦਾ ਹੈ। ਵਰਤੋਂਕਾਰਾਂ ਨੂੰ ਦੱਸੋ ਕਿ ਕੀ ਸੰਭਾਲਿਆ ਜਾਂਦਾ ਹੈ ਅਤੇ ਇਸਨੂੰ ਮਿਟਾਉਣ ਦਾ ਤਰੀਕਾ ਦਿਓ
  (`delete_scope` ਹਰ ਵਰਤੋਂਕਾਰ ਲਈ; ਸਟੋਰ ਮਿਟਾਉਣਾ ਵਾਪਸ ਨਹੀਂ ਕੀਤਾ ਜਾ ਸਕਦਾ).
- ਵਰਤੋ `user_profile_details` ਸੰਵੇਦਨਸ਼ੀਲ ਡਾਟਾ ਬਾਹਰ ਰੱਖਣ ਲਈ, ਅਤੇ `default_ttl_seconds` (ਬਣਾਉਣ ਵੇਲੇ ਸੈੱਟ ਕੀਤਾ ਗਿਆ)
  ਆਟੋਮੈਟਿਕ ਮਿਆਦ-ਪੂਰੀ ਲਈ।
- Prompt injection ਰਾਹੀਂ ਮੈਮਰੀ ਵਿੱਚ ਗਲਤ ਜਾਣਕਾਰੀ ਭਰੀ ਜਾ ਸਕਦੀ ਹੈ। Content Safety ਵਰਤੋ ਅਤੇ ਵਿਰੋਧੀ ਹਾਲਾਤਾਂ ਵਿੱਚ ਜਾਂਚੋ।
- ਸੀਮਾਵਾਂ: ਹਰ ਸਟੋਰ ਵਿੱਚ 100 ਦਾਇਰੇ ਅਤੇ ਹਰ ਦਾਇਰੇ ਵਿੱਚ 10,000 ਮੈਮਰੀਆਂ। VNet ਨਾਲ ਸਮਰਥਿਤ ਨਹੀਂ।

## 3. ਹੁਨਰ

ਇਸ ਫੋਲਡਰ ਵਿੱਚ ਹੁਨਰ ਦੇ ਦੋ ਵਰਜਨ ਹਨ `skills/dev-onboarding/v1` ਅਤੇ `v2`. ਵਰਜਨ 2 ਇੱਕ
ਲਾਜ਼ਮੀ ਸੁਰੱਖਿਆ-ਸਿਖਲਾਈ ਪੜਾਅ ਜੋੜਦਾ ਹੈ। ਹਰ ਫੋਲਡਰ ਵਿੱਚ ਇੱਕ `SKILL.md` ਹੁੰਦਾ ਹੈ, ਜਿਸ ਵਿੱਚ `name` ਅਤੇ `description` ਫਰੰਟ
ਮੈਟਰ (ਦੋਵੇਂ ਬਿਨਾਂ ਕੋਟਾਂ ਦੇ; ਨਾਂ ਛੋਟੇ ਅੱਖਰਾਂ, ਅੰਕਾਂ ਅਤੇ ਹਾਈਫ਼ਨਾਂ ਦਾ ਬਣਿਆ ਹੋਵੇ, ਵੱਧ ਤੋਂ ਵੱਧ 64 ਅੱਖਰ).

### azd ਨਾਲ

ਕਮਾਂਡ ਸਮੂਹ `azd ai skill` (ਇਕਵਚਨ)ਹੈ। ਫਰੰਟ-ਮੈਟਰ ਦਾ `name` ਹੁਨਰ ਦੇ ਨਾਂ ਨਾਲ ਮੇਲ ਖਾਣਾ ਲਾਜ਼ਮੀ ਹੈ,
ਇਸ ਲਈ ਫੋਲਡਰ ਦੀ ਉਹ ਕਾਪੀ ਵਰਤੋ ਜਿਸਦਾ `name` ਤੁਹਾਡੇ ਬਣਾਏ ਹੁਨਰ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੋਵੇ।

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

`update` ਮੌਜੂਦਾ ਵਰਜਨ ਨੂੰ ਕਦੇ ਨਹੀਂ ਬਦਲਦਾ; ਅਗਲਾ ਵਰਜਨ ਬਣਾਉਂਦਾ ਹੈ। `--set-default-version` ਨੂੰ ਬਦਲਦਾ ਹੈ
ਰੋਲਬੈਕ ਲਈ ਡਿਫ਼ਾਲਟ।

### SDK ਨਾਲ

`manage_skill.py` ਵਰਤਦਾ ਹੈ `project.beta.skills`. ਇਹ ਫੋਲਡਰ ਨੂੰ ਜ਼ਿਪ ਕਰਦਾ ਹੈ (ਨਾਲ `SKILL.md` ਆਰਕਾਈਵ ਦੇ
ਰੂਟ ਉੱਤੇ), ਨਾਂ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ ਅਤੇ ਇਸਨੂੰ ਅੱਪਲੋਡ ਕਰਦਾ ਹੈ।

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

ਵਰਜਨ ਅੱਪਲੋਡ ਕਰਨ ਨਾਲ ਉਹ ਡਿਫ਼ਾਲਟ ਵੀ ਬਣ ਗਿਆ, ਇਸ ਲਈ ਚਲਾਓ `default` ਜਦੋਂ ਤੁਸੀਂ ਪਿਛਲੇ ਵਰਜਨ ਉੱਤੇ ਵਾਪਸ ਜਾਣਾ ਚਾਹੋ।

### ਏਜੰਟ ਨਾਲ ਜੋੜੋ ਅਤੇ ਪੁੱਛੋ

ਜੋੜਨ ਲਈ ਅਜਿਹਾ ਖੇਤਰ ਅਤੇ ਪ੍ਰੋਜੈਕਟ ਚਾਹੀਦਾ ਹੈ ਜੋ Microsoft Copilot ਹਾਰਨੈੱਸ ਨੂੰ ਸਮਰਥਨ ਦੇਵੇ (ਪੂਰਵ-ਝਲਕ). ਇੱਕ
ਵਰਜਨ ਪਿੰਨ ਕਰੋ ਤਾਂ ਜੋ ਡਿਫ਼ਾਲਟ ਬਦਲਣ ਉੱਤੇ ਏਜੰਟ ਨਾ ਬਦਲੇ:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

ਜਵਾਬ ਨੇ ਹੁਨਰ ਦੀ ਜਾਂਚ-ਸੂਚੀ ਦੀ ਪਾਲਣਾ ਕੀਤੀ, ਜਿਸ ਵਿੱਚ ਵਰਜਨ 2 ਵਾਲਾ ਸੁਰੱਖਿਆ ਪੜਾਅ ਵੀ ਸ਼ਾਮਲ ਸੀ। ਹਾਰਨੈੱਸ ਏਜੰਟਾਂ ਤੱਕ
ਸਿਰਫ਼ ਉਹਨਾਂ ਦੇ ਆਪਣੇ ਏਜੰਟ ਅੰਤ-ਬਿੰਦੂ ਰਾਹੀਂ ਪਹੁੰਚਿਆ ਜਾ ਸਕਦਾ ਹੈ ਅਤੇ ਹਰ ਕਾਲ ਲਈ ਗੱਲਬਾਤ ਦੀ ਲੋੜ ਹੁੰਦੀ ਹੈ, ਜਿਸਨੂੰ
`ask` ਸੰਭਾਲਦਾ ਹੈ।

## 4. ਸਫ਼ਾਈ

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API ਨਾਲ ਹੁਨਰ ਏਜੰਟ ਮਿਟਾਓ (`force`), ਫਿਰ ਐਮਬੈਡਿੰਗ ਡਿਪਲੋਇਮੈਂਟ ਮਿਟਾਓ:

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
| ਐਲਿਸ ਦਾ ਦੂਜਾ ਸੈਸ਼ਨ ਯਾਦ ਨਹੀਂ ਕਰਦਾ | ਜਾਣਕਾਰੀ ਕੱਢਣਾ ਅਸਿੰਕ੍ਰੋਨਸ ਹੈ। ਇਸ ਤੋਂ ਵੱਧ ਉਡੀਕ ਕਰੋ `MEMORY_UPDATE_DELAY`, ਜਾਂ ਵਧਾਓ `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ਪ੍ਰਮਾਣੀਕਰਨ ਗਲਤੀ ਨਾਲ ਅਸਫਲ ਹੁੰਦਾ ਹੈ | azd ਦਾ ਆਪਣਾ ਸਾਈਨ-ਇਨ ਹੈ: ਚਲਾਓ `azd auth login`. SDK ਸਕ੍ਰਿਪਟ ਵਰਤਦੀ ਹੈ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ਵਰਤੋ `get_openai_client(agent_name=...)` ਵਜੋਂ `manage_skill.py ask` ਕਰਦਾ ਹੈ। |
| `conversation parameter is required` | ਪਹਿਲਾਂ ਗੱਲਬਾਤ ਬਣਾਓ ਅਤੇ ਉਸਦੀ ID ਦਿਓ। |
| ਹੁਨਰ ਅੱਪਲੋਡ ਰੱਦ ਕੀਤਾ ਗਿਆ | ਕੋਟਾਂ ਤੋਂ ਬਿਨਾਂ `name` ਅਤੇ `description`, ਨਾਂ ਹੁਨਰ ਦੇ ਨਾਂ ਨਾਲ ਮੇਲ ਖਾਂਦਾ ਹੋਵੇ, ਵੱਧ ਤੋਂ ਵੱਧ 512 ਫ਼ਾਈਲਾਂ। |

## ਕੀ ਜਾਂਚਿਆ ਗਿਆ

**ਲਾਈਵ (10 ਦਸੰਬਰ 2026, ਅਸਥਾਈ ਪ੍ਰੋਜੈਕਟ, North Central US):** ਐਮਬੈਡਿੰਗ ਡਿਪਲੋਇਮੈਂਟ ਬਣਾਉਣਾ,
ਮੈਮਰੀ ਸਟੋਰ ਅਤੇ ਏਜੰਟ; ਇੱਕ ਵਰਤੋਂਕਾਰ ਲਈ ਗੱਲਬਾਤਾਂ ਵਿਚਕਾਰ ਯਾਦ ਕਰਨਾ ਅਤੇ ਦੂਜੇ ਲਈ ਅਲੱਗਾਵ;
`search_memories`, `delete_scope`, ਸਟੋਰ ਅਤੇ ਏਜੰਟ ਮਿਟਾਉਣਾ; SDK ਨਾਲ ਹੁਨਰ ਬਣਾਉਣਾ, ਦੂਜਾ ਵਰਜਨ, ਸੂਚੀ,
ਵਰਜਨ, ਡਿਫ਼ਾਲਟ ਬਦਲਣਾ, Copilot ਹਾਰਨੈੱਸ ਏਜੰਟ ਨਾਲ ਜੋੜਨਾ, ਇੱਕ `ask`, ਅਤੇ ਮਿਟਾਉਣਾ; ਐਮਬੈਡਿੰਗ
ਡਿਪਲੋਇਮੈਂਟ ਮਿਟਾਉਣਾ।

**ਲਾਈਵ ਜਾਂਚ ਨਹੀਂ ਹੋਈ:** ਉਹ `azd ai skill` ਕਮਾਂਡਾਂ (ਟੈਸਟ
ਵਾਤਾਵਰਣ ਵਿੱਚ azd ਪ੍ਰਮਾਣੀਕਰਨ ਅਸਫਲ ਹੋਇਆ, ਇਸ ਲਈ ਉਹਨਾਂ ਦੀ ਸਿਰਫ਼ CLI ਮਦਦ ਨਾਲ ਔਫ਼ਲਾਈਨ ਜਾਂਚ ਕੀਤੀ ਗਈ), `azd ai skill download`, ਅਤੇ
ਟੂਲਬਾਕਸ ਨਾਲ ਹੁਨਰ ਜੋੜਨਾ।

**ਔਫ਼ਲਾਈਨ:** `tests/test_memory_and_skills.py` ਹੁਨਰ ਦੇ ਫਰੰਟ ਮੈਟਰ ਅਤੇ ਵਰਜਨਾਂ, README
ਕਮਾਂਡਾਂ ਅਤੇ ਨਮੂਨਾ ਸਹਾਇਕਾਂ ਦੀ ਜਾਂਚ ਕਰਦਾ ਹੈ, ਬਿਨਾਂ ਨੈੱਟਵਰਕ ਵਰਤੇ।

## ਸਰੋਤ

- [Foundry Agent Service ਵਿੱਚ ਮੈਮਰੀ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [ਮੈਮਰੀ ਬਣਾਓ ਅਤੇ ਵਰਤੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [ਹੁਨਰ](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ਹਾਰਨੈੱਸ ਨਾਲ ਟੂਲ ਅਤੇ ਹੁਨਰ ਵਰਤੋ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ਮਾਡਲ ਰਿਟਾਇਰਮੈਂਟ ਸਮਾਂ-ਸਾਰਣੀ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ਫਾਰਮੈਟ](https://agentskills.io)

## ਅਗਲੇ ਕਦਮ

ਵਾਪਸ ਜਾਓ [ਪਾਠ 5](../lesson-5-hosted-agents-production/README.md) ਗੱਲਬਾਤ ਸਟੋਰੇਜ ਲਈ, ਜਾਂ
ਜਾਓ [ਪਾਠ 6](../lesson-6-toolbox/README.md) ਟੂਲਾਂ ਦਾ ਪ੍ਰਬੰਧ ਕਰਨ ਅਤੇ ਟੂਲਬਾਕਸ ਨਾਲ ਹੁਨਰ ਜੋੜਨ ਲਈ।

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ਅਸਵੀਕਾਰੋਪਣ**:
ਇਸ ਦਸਤਾਵੇਜ਼ ਦਾ ਅਨੁਵਾਦ ਏਆਈ ਅਨੁਵਾਦ ਸੇਵਾ [Co-op Translator](https://github.com/Azure/co-op-translator) ਦੀ ਵਰਤੋਂ ਕਰਕੇ ਕੀਤਾ ਗਿਆ ਹੈ। ਜਦੋਂ ਕਿ ਅਸੀਂ ਸਹੀਤਾਵਾਂ ਲਈ ਯਤਨਸ਼ੀਲ ਹਾਂ, ਕਿਰਪਾ ਕਰਕੇ ਧਿਆਨ ਰੱਖੋ ਕਿ ਸਵੈਚਾਲਿਤ ਅਨੁਵਾਦਾਂ ਵਿੱਚ ਗਲਤੀਆਂ ਜਾਂ ਅਸਮੱਤਿਆਵਾਂ ਹੋ ਸਕਦੀਆਂ ਹਨ। ਮੂਲ ਦਸਤਾਵੇਜ਼ ਆਪਣੀ ਮੂਲ ਭਾਸ਼ਾ ਵਿੱਚ ਅਧਿਕਾਰਕ ਸਰੋਤ ਮੰਨਿਆ ਜਾਣਾ ਚਾਹੀਦਾ ਹੈ। ਜਰੂਰੀ ਜਾਣਕਾਰੀ ਲਈ, ਪੇਸ਼ੇਵਰ ਮਨੁੱਖੀ ਅਨੁਵਾਦ ਦੀ ਸਿਫ਼ਾਰਸ਼ ਕੀਤੀ ਜਾਂਦੀ ਹੈ। ਅਸੀਂ ਇਸ ਅਨੁਵਾਦ ਦੇ ਉਪਯੋਗ ਤੋਂ ਪੈਦਾ ਹੋਣ ਵਾਲੀਆਂ ਕਿਸੇ ਵੀ ਗਲਤਫਹਿਮੀਆਂ ਜਾਂ ਗਲਤ ਵਿਆਖਿਆਵਾਂ ਲਈ ਜਵਾਬਦੇਹ ਨਹੀਂ ਹਾਂ।
<!-- CO-OP TRANSLATOR DISCLAIMER END -->