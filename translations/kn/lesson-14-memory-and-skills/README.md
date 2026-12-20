# ಪಾಠ 14: Foundry ಏಜೆಂಟ್‌ಗಳಿಗಾಗಿ ದೀರ್ಘಕಾಲೀನ ಸ್ಮರಣೆ ಮತ್ತು ಮರುಬಳಕೆಯ ಕೌಶಲ್ಯಗಳು (ಪೂರ್ವವೀಕ್ಷಣೆ)

> **ಸ್ಥಿತಿ: ಪೂರ್ವವೀಕ್ಷಣೆ. Learn‌ನಲ್ಲಿ 10 ಡಿಸೆಂಬರ್ 2026ರಂದು ಪರಿಶೀಲಿಸಲಾಗಿದೆ.** ಸ್ಮರಣೆ ಸಂಗ್ರಹಗಳು, ಸ್ಮರಣೆ ಹುಡುಕಾಟ ಸಾಧನ, Foundry
> ಕೌಶಲ್ಯಗಳು ಮತ್ತು Microsoft Copilot ಹಾರ್ನೆಸ್ ಇವೆಲ್ಲವೂ ಪೂರ್ವವೀಕ್ಷಣೆ ವೈಶಿಷ್ಟ್ಯಗಳಾಗಿವೆ. ಹೆಸರುಗಳು, ಮಿತಿಗಳು ಮತ್ತು ಪ್ರದೇಶಗಳು
> ಬದಲಾಗಬಹುದು. ನೋಡಿ [Microsoft Azure ಪೂರ್ವವೀಕ್ಷಣೆಗಳ ಪೂರಕ ಬಳಕೆಯ ನಿಯಮಗಳು](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## ನೀವು ಕಲಿಯುವ ವಿಷಯಗಳು

- ಹೇಗೆ ಒಂದು **ಸ್ಮರಣೆ ಸಂಗ್ರಹ** ಸಂಭಾಷಣೆಗಳಾದ್ಯಂತ ಬಳಕೆದಾರರ ಕುರಿತ ಸಂಗತಿಗಳನ್ನು ಉಳಿಸುತ್ತದೆ, ಮತ್ತು ಅದು ಇದರಿಂದ ಹೇಗೆ ಭಿನ್ನವಾಗಿದೆ
  ಸಂಭಾಷಣೆ ಸಂಗ್ರಹಣೆ [ಪಾಠ 5](../lesson-5-hosted-agents-production/README.md).
- ಪ್ರತಿ ಬಳಕೆದಾರರಿಗಾಗಿ ಸ್ಮರಣೆಯ ವ್ಯಾಪ್ತಿಯನ್ನು ಹೇಗೆ ನಿರ್ಧರಿಸುವುದು, ಸ್ಮರಣೆ ಹುಡುಕಾಟ ಸಾಧನದೊಂದಿಗೆ ಅದನ್ನು ಏಜೆಂಟ್‌ಗೆ ಜೋಡಿಸುವುದು ಮತ್ತು ಬಳಕೆದಾರರ
  ಸ್ಮರಣೆಗಳನ್ನು ಅಳಿಸುವುದು.
- ಹೇಗೆ ರಚಿಸುವುದು **ಕೌಶಲ್ಯ** (ಆವೃತ್ತಿಗೊಳಿಸಿದ `SKILL.md` ಪ್ಯಾಕೇಜ್), ಆವೃತ್ತಿ 2 ಅನ್ನು ಪ್ರಕಟಿಸಿ, ಮತ್ತು ನಿಗದಿತ
  ಆವೃತ್ತಿಯನ್ನು ಏಜೆಂಟ್‌ಗೆ ಜೋಡಿಸುವುದು.
- ಪಾಠ 6ರಲ್ಲಿ ನೀವು ನಿಯಂತ್ರಿಸಿದ ಸಾಧನಗಳು ಮತ್ತು MCP ಸರ್ವರ್‌ಗಳಿಂದ ಕೌಶಲ್ಯಗಳು ಹೇಗೆ ಭಿನ್ನವಾಗಿವೆ [ಪಾಠ 6](../lesson-6-toolbox/README.md).

## ಪೂರ್ವಾಪೇಕ್ಷಿತಗಳು

| ಅಗತ್ಯ | ವಿವರ |
|------|--------|
| Foundry ಪ್ರಾಜೆಕ್ಟ್ | ಸ್ಮರಣೆಯನ್ನು ಬೆಂಬಲಿಸುವ ಪ್ರದೇಶದಲ್ಲಿರುವ Microsoft Foundry ಪ್ರಾಜೆಕ್ಟ್ (ಮತ್ತು ಕೌಶಲ್ಯ ಜೋಡಿಸುವ ಹಂತಕ್ಕಾಗಿ Copilot ಹಾರ್ನೆಸ್). ಇದರಲ್ಲಿ Learn ಪುಟಗಳನ್ನು ಪರಿಶೀಲಿಸಿ [ಮೂಲಗಳು](#sources). |
| ಪಾತ್ರ | ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿ Foundry User |
| ಚಾಟ್ ಮಾದರಿ | ಒಂದು `gpt-5.1` ನಿಯೋಜನೆ (`FOUNDRY_MODEL`) |
| ಎಂಬೆಡಿಂಗ್ ಮಾದರಿ | ಅದೇ ಪ್ರಾಜೆಕ್ಟ್‌ನಲ್ಲಿರುವ ಎಂಬೆಡಿಂಗ್ ನಿಯೋಜನೆ (`MEMORY_EMBEDDING_MODEL`). Learn‌ನ ಉದಾಹರಣೆ `text-embedding-3-small`. ಆಯ್ಕೆ ಮಾಡುವ ಮೊದಲು ಮಾದರಿ ನಿವೃತ್ತಿ ವೇಳಾಪಟ್ಟಿಯನ್ನು ಪರಿಶೀಲಿಸಿ. |
| ಸಾಧನಗಳು | Python 3.12+, Azure CLIಗೆ ಸೈನ್ ಇನ್ ಆಗಿರಬೇಕು (`az login`), `azd` 1.40.2 ಅಥವಾ ಅದಕ್ಕಿಂತ ಹೊಸದು, ಇದರೊಂದಿಗೆ `azure.ai.skills` 1.0.1 ವಿಸ್ತರಣೆ |
| ಪ್ಯಾಕೇಜ್‌ಗಳು | `pip install -r requirements.txt` (ಬಳಸುತ್ತದೆ `azure-ai-projects` 2.11.0) |
| ವೆಚ್ಚ | ಎಂಬೆಡಿಂಗ್ ನಿಯೋಜನೆ, ಮಾದರಿ ಕರೆಗಳು ಮತ್ತು ಸ್ಮರಣೆ ಹೊರತೆಗೆಯುವಿಕೆಗೆ ಶುಲ್ಕ ವಿಧಿಸಲಾಗುತ್ತದೆ. ಸಾಮರ್ಥ್ಯವನ್ನು ಕಡಿಮೆಯಿರಿಸಿ, ಕೊನೆಯಲ್ಲಿ ಸ್ವಚ್ಛಗೊಳಿಸಿ. |

## 1. ಪರಿಕಲ್ಪನೆಗಳು

### ಸ್ಮರಣೆ ಮತ್ತು ಸಂಭಾಷಣೆಯ ಇತಿಹಾಸ

| | ಸಂಭಾಷಣೆ ಸಂಗ್ರಹಣೆ (ಪಾಠ 5) | ಸ್ಮರಣೆ ಸಂಗ್ರಹ (ಈ ಪಾಠ, ಪೂರ್ವವೀಕ್ಷಣೆ) | ನೀವೇ ಸಂಗ್ರಹಿಸುವ ಇತಿಹಾಸ |
|---|---|---|---|
| ಇವುಗಳನ್ನು ಒಳಗೊಂಡಿರುತ್ತದೆ | ಒಂದು ಸಂಭಾಷಣೆಯ ಪ್ರತಿಯೊಂದು ಸರದಿ | ಸಂಕ್ಷಿಪ್ತಗೊಳಿಸಿದ ಬಳಕೆದಾರರ ಸಂಗತಿಗಳು, ಸಾರಾಂಶಗಳು ಮತ್ತು ಕಲಿತ ಸೂಚನೆಗಳು | ನೀವು ರೂಪಿಸುವ ಯಾವುದೇ ವಿಷಯ |
| ಅವಧಿ | ಒಂದು ಸಂಭಾಷಣೆ | ಸಂಭಾಷಣೆಗಳಾದ್ಯಂತ, ಈ ಕೀಲಿಯಿಂದ ಗುರುತಿಸಲ್ಪಟ್ಟ `scope` | ನೀವು ಅಳಿಸುವವರೆಗೆ |
| ಹೊರತೆಗೆಯುವಿಕೆ | ಯಾವುದೂ ಇಲ್ಲ (ಮರುಚಲಾಯಿಸು) | ಚಾಟ್ ಮಾದರಿಯೇ ಮಾಡುತ್ತದೆ, ನಂತರ ಹುಡುಕಾಟಕ್ಕಾಗಿ ಎಂಬೆಡ್ ಮಾಡಲಾಗುತ್ತದೆ | ನೀವೇ ಬರೆಯುತ್ತೀರಿ |
| ಅಗತ್ಯವಿರುವುದು | ಸಂಭಾಷಣೆ ID | ಚಾಟ್ ಮಾದರಿ, ಎಂಬೆಡಿಂಗ್ ಮಾದರಿ, ಪ್ರತಿ ಬಳಕೆದಾರರಿಗೆ ಒಂದು ವ್ಯಾಪ್ತಿ | ಡೇಟಾಬೇಸ್ ಮತ್ತು ಮರುಪಡೆಯುವಿಕೆ ಕೋಡ್ |
| ಅಳಿಸುವುದು | ಸಂಭಾಷಣೆಯನ್ನು ಅಳಿಸಿ | `delete_scope` ಒಬ್ಬ ಬಳಕೆದಾರರಿಗಾಗಿ, ಅಥವಾ ಸಂಗ್ರಹವನ್ನು ಅಳಿಸಿ | ನಿಮ್ಮ ಕೋಡ್ |

ಏಜೆಂಟ್ *ಕಲಿತ* ವ್ಯಕ್ತಿಯ ಕುರಿತ ಸಂಗತಿಗಳಿಗಾಗಿ ಸ್ಮರಣೆಯನ್ನು ಬಳಸಿ. ಸಂಗ್ರಹಿತ
ಕಂಪನಿ ಜ್ಞಾನಕ್ಕಾಗಿ Foundry IQ ಅಥವಾ AI Search ಬಳಸಿ, ಮತ್ತು ಬಳಕೆದಾರರ ಸ್ವಂತ ದಾಖಲೆಗಳಿಗಾಗಿ ಫೈಲ್ ಹುಡುಕಾಟ ಬಳಸಿ.

### ಕೌಶಲ್ಯಗಳು ಮತ್ತು ಸಾಧನಗಳು ಮತ್ತು MCP

| | ಸಾಧನ ಅಥವಾ MCP ಸರ್ವರ್ ([ಪಾಠ 6](../lesson-6-toolbox/README.md)) | ಕೌಶಲ್ಯ (ಈ ಪಾಠ, ಪೂರ್ವವೀಕ್ಷಣೆ) |
|---|---|---|
| ಅದು ಏನು | ಕರೆ ಮಾಡಬಹುದಾದ ಎಂಡ್‌ಪಾಯಿಂಟ್, ಅದು *ಮಾಡುತ್ತದೆ* ಏನನ್ನಾದರೂ | ಒಂದು ಫೋಲ್ಡರ್, ಅದರಲ್ಲಿರುವ `SKILL.md` ಮಾದರಿಗೆ ತಿಳಿಸುವುದು *ಹೇಗೆ* ಏನನ್ನಾದರೂ ಮಾಡುವುದು |
| ಆವೃತ್ತಿಗೊಳಿಸುವಿಕೆ | ಟೂಲ್‌ಬಾಕ್ಸ್ ಆವೃತ್ತಿಗಳು | ಬದಲಿಸಲಾಗದ ಕೌಶಲ್ಯ ಆವೃತ್ತಿಗಳು ಮತ್ತು ಚಲಿಸಬಹುದಾದ ಡೀಫಾಲ್ಟ್ |
| ಕೋಡ್ ಚಲಾಯಿಸುತ್ತದೆ | ಹೌದು, ಸರ್ವರ್‌ನಲ್ಲಿ | ಇಲ್ಲ, ಇದು ಸೂಚನೆಗಳು (ಜೊತೆಗೆ ಐಚ್ಛಿಕ ಉಲ್ಲೇಖ ಫೈಲ್‌ಗಳು) |

Microsoft Copilot ಹಾರ್ನೆಸ್ ಬಳಸುವ ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್‌ಗೆ ಕೌಶಲ್ಯವನ್ನು ನಿಗದಿಪಡಿಸಬಹುದು (ಪೂರ್ವವೀಕ್ಷಣೆ), ಇದಕ್ಕೆ ಜೋಡಿಸಬಹುದು
ಟೂಲ್‌ಬಾಕ್ಸ್‌ಗೆ, ಅಥವಾ ಏಜೆಂಟ್ ಪ್ರಾಜೆಕ್ಟ್‌ಗೆ ಡೌನ್‌ಲೋಡ್ ಮಾಡಬಹುದು.

## 2. ಸ್ಮರಣೆ

### ಎಂಬೆಡಿಂಗ್ ನಿಯೋಜನೆಯನ್ನು ರಚಿಸಿ

ಸ್ಮರಣೆ ಸಂಗ್ರಹಕ್ಕೆ ಎಂಬೆಡಿಂಗ್ ನಿಯೋಜನೆ ಅಗತ್ಯವಿದೆ. ನಿಮ್ಮ Foundry ಖಾತೆಯಲ್ಲಿ ಒಂದನ್ನು ರಚಿಸಿ (ನಿಯೋಜನೆಗಳು ಇರುವ ಸ್ಥಳ ಖಾತೆ
ಚಂದಾದಾರಿಕೆ ಅಲ್ಲ). ಈ ಪಾಠಕ್ಕೆ ಸಾಮರ್ಥ್ಯ 1 ಸಾಕು. ಒಂದು ವೇಳೆ `Standard` ಲಭ್ಯವಿಲ್ಲದಿದ್ದರೆ
ನಿಮ್ಮ ಪ್ರದೇಶದಲ್ಲಿ, ಬಳಸಿ `GlobalStandard`.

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

### ಪರಿಸರವನ್ನು ಹೊಂದಿಸಿ

ನಕಲಿಸಿ `.env.example`, ಅಗತ್ಯ ವಿವರಗಳನ್ನು ತುಂಬಿ, ಅದನ್ನು ರಫ್ತು ಮಾಡಿ. ಒಂದು ಸೆಷನ್‌ಗೆ ಉದಾಹರಣೆ:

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

### ಸಂಗ್ರಹ ಮತ್ತು ಏಜೆಂಟ್ ರಚಿಸಿ, ನಂತರ ಡೆಮೊ ಚಲಾಯಿಸಿ

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` ಸ್ಮರಣೆ ಸಂಗ್ರಹವನ್ನು ರಚಿಸುತ್ತದೆ (`MemoryStoreDefaultDefinition` ನಿಮ್ಮ ಚಾಟ್ ಮತ್ತು ಎಂಬೆಡಿಂಗ್ ಮಾದರಿಗಳೊಂದಿಗೆ,
ಬಳಕೆದಾರರ ಪ್ರೊಫೈಲ್ ಮತ್ತು ಚಾಟ್ ಸಾರಾಂಶ ಸಕ್ರಿಯಗೊಳಿಸಿ) ಮತ್ತು ಪ್ರಾಂಪ್ಟ್ ಏಜೆಂಟ್ ಅನ್ನು `MemorySearchPreviewTool`ಜೊತೆಗೆ ರಚಿಸುತ್ತದೆ. ಸಾಧನದ
ವ್ಯಾಪ್ತಿ `{{$userId}}`ಆಗಿದೆ; Foundry ಅದನ್ನು ನೀವು ಪ್ರತಿ ಕರೆಯಲ್ಲೂ ಕಳುಹಿಸುವ `x-memory-user-id` ಹೆಡರ್‌ನಿಂದ ತುಂಬುತ್ತದೆ.

`demo` ಮೂರು ಸಂಭಾಷಣೆಗಳನ್ನು ನಡೆಸುತ್ತದೆ:

1. ಆಲಿಸ್ ತಾನು ಸಸ್ಯಾಹಾರಿ, ಡಾರ್ಕ್ ರೋಸ್ಟ್ ಕಾಫಿ ಇಷ್ಟ, ಮತ್ತು Python‌ನಲ್ಲಿ ಕೆಲಸ ಮಾಡುತ್ತೇನೆ ಎಂದು ಹೇಳುತ್ತಾಳೆ.
2. ಸ್ಕ್ರಿಪ್ಟ್ ಕಾಯುತ್ತದೆ **ಒಮ್ಮೆ** (ಡೀಫಾಲ್ಟ್ 70 ಸೆಕೆಂಡುಗಳು) ಏಕೆಂದರೆ ಹೊರತೆಗೆಯುವಿಕೆ ಅಸಮಕಾಲಿಕವಾಗಿದ್ದು,
   `update_delay`.
3. ಆಲಿಸ್‌ಗಾಗಿ ಹೊಸ ಸಂಭಾಷಣೆಯಲ್ಲಿ ಏನು ಆರ್ಡರ್ ಮಾಡಬೇಕು ಎಂದು ಕೇಳಲಾಗುತ್ತದೆ. ಏಜೆಂಟ್ ಅವಳ ಸಂಗತಿಗಳನ್ನು ನೆನಪಿಸಿಕೊಳ್ಳುತ್ತದೆ.
4. ಬಾಬ್‌ಗಾಗಿ ಹೊಸ ಸಂಭಾಷಣೆಯಲ್ಲಿ ಅದೇ ಪ್ರಶ್ನೆ ಕೇಳಲಾಗುತ್ತದೆ. ಏಜೆಂಟ್‌ಗೆ ಅವನ ಬಗ್ಗೆ ಏನೂ ತಿಳಿದಿರುವುದಿಲ್ಲ.

ಗಮನಿಸಿದ ಔಟ್‌ಪುಟ್ (ಸಂಕ್ಷಿಪ್ತಗೊಳಿಸಲಾಗಿದೆ):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### ಬಳಕೆದಾರರ ಸ್ಮರಣೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಅಳಿಸಿ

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

ಐದು ಅಂಶಗಳಲ್ಲಿ ಪ್ರೊಫೈಲ್ ಸಂಗತಿಗಳು, ಚಾಟ್ ಸಾರಾಂಶ ಮತ್ತು ಎರಡು *ಕಾರ್ಯವಿಧಾನಾತ್ಮಕ* ಅಂಶಗಳು (ಕಲಿತ
ಸೂಚನೆಗಳು)ಇದ್ದವು. ಕಾರ್ಯವಿಧಾನಾತ್ಮಕ ಸ್ಮರಣೆ ಪೂರ್ವನಿಯೋಜಿತವಾಗಿ ಸಕ್ರಿಯವಾಗಿರುತ್ತದೆ; ಆದ್ದರಿಂದ ನೀವು ನಮೂದಿಸಿದ ಸಂಗತಿಗಳಿಗಿಂತ ಹೆಚ್ಚಿನದನ್ನು ನಿರೀಕ್ಷಿಸಿ.

### ಗೌಪ್ಯತೆ ಮತ್ತು ಸುರಕ್ಷತೆ

- ಸ್ಮರಣೆ ಸಂಗ್ರಹಗಳಲ್ಲಿ ವೈಯಕ್ತಿಕ ಡೇಟಾ ಇರುತ್ತದೆ. ಏನನ್ನು ಉಳಿಸಲಾಗುತ್ತದೆ ಎಂಬುದನ್ನು ಬಳಕೆದಾರರಿಗೆ ತಿಳಿಸಿ ಮತ್ತು ಅದನ್ನು ಅಳಿಸುವ ಮಾರ್ಗ ಒದಗಿಸಿ
  (`delete_scope` ಪ್ರತಿ ಬಳಕೆದಾರರಿಗೆ; ಸಂಗ್ರಹವನ್ನು ಅಳಿಸಿದರೆ ಅದನ್ನು ಹಿಂತಿರುಗಿಸಲಾಗುವುದಿಲ್ಲ).
- ಬಳಸಿ `user_profile_details` ಸೂಕ್ಷ್ಮ ಡೇಟಾವನ್ನು ಹೊರತುಪಡಿಸಲು, ಮತ್ತು `default_ttl_seconds` (ರಚನೆಯ ಸಮಯದಲ್ಲಿ ಹೊಂದಿಸಿದ)
  ಸ್ವಯಂಚಾಲಿತ ಅವಧಿ ಮುಕ್ತಾಯಕ್ಕಾಗಿ.
- ಪ್ರಾಂಪ್ಟ್ ಇಂಜೆಕ್ಷನ್‌ನಿಂದ ಸ್ಮರಣೆಗೆ ವಿಷ ಸೇರಿಸಬಹುದು. Content Safety ಬಳಸಿ ಮತ್ತು ಪ್ರತಿಕೂಲ ಸಂದರ್ಭಗಳಲ್ಲಿ ಪರೀಕ್ಷಿಸಿ.
- ಮಿತಿಗಳು: ಪ್ರತಿ ಸಂಗ್ರಹಕ್ಕೆ 100 ವ್ಯಾಪ್ತಿಗಳು ಮತ್ತು ಪ್ರತಿ ವ್ಯಾಪ್ತಿಗೆ 10,000 ಸ್ಮರಣೆಗಳು. VNet ಜೊತೆಗೆ ಬೆಂಬಲಿತವಲ್ಲ.

## 3. ಕೌಶಲ್ಯಗಳು

ಈ ಫೋಲ್ಡರ್‌ನಲ್ಲಿರುವ ಎರಡು ಕೌಶಲ್ಯ ಆವೃತ್ತಿಗಳು `skills/dev-onboarding/v1` ಮತ್ತು `v2`ಆಗಿವೆ. ಆವೃತ್ತಿ 2 ಒಂದು
ಕಡ್ಡಾಯ ಭದ್ರತಾ ತರಬೇತಿ ಹಂತವನ್ನು ಸೇರಿಸುತ್ತದೆ. ಪ್ರತಿ ಫೋಲ್ಡರ್‌ನಲ್ಲಿ `SKILL.md` ಇರುತ್ತದೆ, ಅದರಲ್ಲಿ `name` ಮತ್ತು `description` ಮುಂಭಾಗದ
ಮೆಟಾಡೇಟಾ (ಎರಡೂ ಉಲ್ಲೇಖಚಿಹ್ನೆಗಳಿಲ್ಲದೆ ಇರಬೇಕು; ಹೆಸರು ಸಣ್ಣ ಅಕ್ಷರಗಳು, ಅಂಕೆಗಳು ಮತ್ತು ಹೈಫನ್‌ಗಳನ್ನು ಹೊಂದಿರಬೇಕು, ಗರಿಷ್ಠ 64 ಅಕ್ಷರಗಳು).

### azd ಬಳಸಿ

ಆಜ್ಞಾ ಗುಂಪು `azd ai skill` (ಏಕವಚನದಲ್ಲಿದೆ). ಮುಂಭಾಗದ ಮೆಟಾಡೇಟಾದ `name` ಮೌಲ್ಯವು ಕೌಶಲ್ಯದ ಹೆಸರಿಗೆ ಸಮನಾಗಿರಬೇಕು,
ಆದ್ದರಿಂದ ಅದರ `name` ಕೌಶಲ್ಯದೊಂದಿಗೆ ಹೊಂದುವ ಫೋಲ್ಡರ್‌ನ ಪ್ರತಿಯನ್ನು ಬಳಸಿ.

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

`update` ಈಗಿರುವ ಆವೃತ್ತಿಯನ್ನು ಎಂದಿಗೂ ಬದಲಾಯಿಸುವುದಿಲ್ಲ; ಮುಂದಿನ ಆವೃತ್ತಿಯನ್ನು ರಚಿಸುತ್ತದೆ. `--set-default-version` ಇದನ್ನು ಚಲಿಸುತ್ತದೆ
ಹಿಂದಿನ ಸ್ಥಿತಿಗೆ ಮರಳಿಸಲು ಡೀಫಾಲ್ಟ್.

### SDK ಬಳಸಿ

`manage_skill.py` ಬಳಸುತ್ತದೆ `project.beta.skills`. ಇದು ಫೋಲ್ಡರ್ ಅನ್ನು ಜಿಪ್ ಮಾಡುತ್ತದೆ (ಇದರೊಂದಿಗೆ `SKILL.md` ಆರ್ಕೈವ್‌ನ
ಮೂಲದಲ್ಲಿ), ಹೆಸರನ್ನು ಪರಿಶೀಲಿಸಿ, ಅಪ್‌ಲೋಡ್ ಮಾಡುತ್ತದೆ.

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

ಆವೃತ್ತಿಯನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿದಾಗ ಅದು ಡೀಫಾಲ್ಟ್ ಕೂಡ ಆಯಿತು; ಆದ್ದರಿಂದ ಹಿಂದಿನದಕ್ಕೆ ಮರಳಲು `default` ಚಲಾಯಿಸಿ.

### ಏಜೆಂಟ್‌ಗೆ ಜೋಡಿಸಿ, ನಂತರ ಕೇಳಿ

ಜೋಡಿಸಲು Microsoft Copilot ಹಾರ್ನೆಸ್ ಪೂರ್ವವೀಕ್ಷಣೆಯನ್ನು ಬೆಂಬಲಿಸುವ ಪ್ರದೇಶ ಮತ್ತು ಪ್ರಾಜೆಕ್ಟ್ ಅಗತ್ಯವಿದೆ (ಪೂರ್ವವೀಕ್ಷಣೆ). ಒಂದು ಆವೃತ್ತಿಯನ್ನು ನಿಗದಿಪಡಿಸಿ
ಡೀಫಾಲ್ಟ್ ಬದಲಾದಾಗ ಏಜೆಂಟ್ ಬದಲಾಗದಂತೆ:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

ಉತ್ತರವು ಆವೃತ್ತಿ 2ರ ಭದ್ರತಾ ಹಂತವೂ ಸೇರಿದಂತೆ ಕೌಶಲ್ಯದ ಪರಿಶೀಲನಾ ಪಟ್ಟಿಯನ್ನು ಅನುಸರಿಸಿತು. ಹಾರ್ನೆಸ್ ಏಜೆಂಟ್‌ಗಳನ್ನು
ಅವುಗಳದೇ ಏಜೆಂಟ್ ಎಂಡ್‌ಪಾಯಿಂಟ್ ಮೂಲಕ ಮಾತ್ರ ತಲುಪಬಹುದು ಮತ್ತು ಪ್ರತಿ ಕರೆಯಲ್ಲೂ ಸಂಭಾಷಣೆ ಅಗತ್ಯವಿರುತ್ತದೆ; ಇದನ್ನು
`ask` ನಿಭಾಯಿಸುತ್ತದೆ.

## 4. ಸ್ವಚ್ಛಗೊಳಿಸಿ

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

agents API ಬಳಸಿ ಕೌಶಲ್ಯ ಏಜೆಂಟ್ ಅನ್ನು ಅಳಿಸಿ (`force`), ನಂತರ ಎಂಬೆಡಿಂಗ್ ನಿಯೋಜನೆಯನ್ನು ಅಳಿಸಿ:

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

## ಸಮಸ್ಯೆ ನಿವಾರಣೆ

| ಲಕ್ಷಣ | ಪರಿಹಾರ |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | ಬಳಸಿ `--sku-name GlobalStandard`. |
| ಆಲಿಸ್‌ನ ಎರಡನೇ ಸೆಷನ್ ಹಿಂದಿನ ಸಂಗತಿಗಳನ್ನು ನೆನಪಿಸಿಕೊಳ್ಳುವುದಿಲ್ಲ | ಹೊರತೆಗೆಯುವಿಕೆ ಅಸಮಕಾಲಿಕವಾಗಿದೆ. ಇದಕ್ಕಿಂತ ಹೆಚ್ಚು ಸಮಯ ಕಾಯಿರಿ `MEMORY_UPDATE_DELAY`, ಅಥವಾ ಹೆಚ್ಚಿಸಿ `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` ದೃಢೀಕರಣ ದೋಷದೊಂದಿಗೆ ವಿಫಲವಾಗುತ್ತದೆ | azd ತನ್ನದೇ ಸೈನ್-ಇನ್ ಸ್ಥಿತಿಯನ್ನು ಉಳಿಸಿಕೊಳ್ಳುತ್ತದೆ: ಚಲಾಯಿಸಿ `azd auth login`. SDK ಸ್ಕ್ರಿಪ್ಟ್ ಬಳಸುತ್ತದೆ `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | ಬಳಸಿ `get_openai_client(agent_name=...)` ಹೀಗೆ `manage_skill.py ask` ಮಾಡುತ್ತದೆ. |
| `conversation parameter is required` | ಮೊದಲು ಸಂಭಾಷಣೆಯನ್ನು ರಚಿಸಿ ಮತ್ತು ಅದರ ID ಅನ್ನು ನೀಡಿ. |
| ಕೌಶಲ್ಯ ಅಪ್‌ಲೋಡ್ ತಿರಸ್ಕರಿಸಲಾಗಿದೆ | ಉಲ್ಲೇಖಚಿಹ್ನೆಗಳಿಲ್ಲದ `name` ಮತ್ತು `description`, ಹೆಸರು ಕೌಶಲ್ಯದ ಹೆಸರಿಗೆ ಸಮನಾಗಿರಬೇಕು, ಗರಿಷ್ಠ 512 ಫೈಲ್‌ಗಳು. |

## ಏನನ್ನು ಪರಿಶೀಲಿಸಲಾಗಿದೆ

**ನೇರವಾಗಿ (10 ಡಿಸೆಂಬರ್ 2026, ತಾತ್ಕಾಲಿಕ ಪ್ರಾಜೆಕ್ಟ್, North Central US):** ಎಂಬೆಡಿಂಗ್ ನಿಯೋಜನೆ ರಚನೆ,
ಸ್ಮರಣೆ ಸಂಗ್ರಹ ಮತ್ತು ಏಜೆಂಟ್; ಒಬ್ಬ ಬಳಕೆದಾರರಿಗಾಗಿ ಸಂಭಾಷಣೆಗಳಾದ್ಯಂತ ನೆನಪಿಸಿಕೊಳ್ಳುವಿಕೆ ಮತ್ತು ಇನ್ನೊಬ್ಬರಿಗಾಗಿ ಪ್ರತ್ಯೇಕತೆ;
`search_memories`, `delete_scope`, ಸಂಗ್ರಹ ಮತ್ತು ಏಜೆಂಟ್ ಅಳಿಸುವಿಕೆ; SDK ಮೂಲಕ ಕೌಶಲ್ಯ ರಚನೆ, ಎರಡನೇ ಆವೃತ್ತಿ, ಪಟ್ಟಿ,
ಆವೃತ್ತಿಗಳು, ಡೀಫಾಲ್ಟ್ ಬದಲಾವಣೆ, Copilot ಹಾರ್ನೆಸ್ ಏಜೆಂಟ್‌ಗೆ ಜೋಡಣೆ, ಒಂದು `ask`, ಮತ್ತು ಅಳಿಸುವಿಕೆ; ಎಂಬೆಡಿಂಗ್
ನಿಯೋಜನೆ ಅಳಿಸುವಿಕೆ.

**ನೇರವಾಗಿ ಪರಿಶೀಲಿಸದ:** ಆ `azd ai skill` ಆಜ್ಞೆಗಳನ್ನು (ಪರೀಕ್ಷಾ
ಪರಿಸರದಲ್ಲಿ azd ದೃಢೀಕರಣ ವಿಫಲವಾಯಿತು; ಆದ್ದರಿಂದ ಅವುಗಳನ್ನು CLI ಸಹಾಯದ ಆಧಾರದ ಮೇಲೆ ಮಾತ್ರ ಆಫ್‌ಲೈನ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾಗಿದೆ), `azd ai skill download`, ಮತ್ತು
ಟೂಲ್‌ಬಾಕ್ಸ್‌ಗೆ ಕೌಶಲ್ಯ ಜೋಡಿಸುವುದನ್ನು.

**ಆಫ್‌ಲೈನ್‌ನಲ್ಲಿ:** `tests/test_memory_and_skills.py` ಕೌಶಲ್ಯದ ಮುಂಭಾಗದ ಮೆಟಾಡೇಟಾ ಮತ್ತು ಆವೃತ್ತಿಗಳು, README
ಆಜ್ಞೆಗಳು ಮತ್ತು ಮಾದರಿ ಸಹಾಯಕಗಳನ್ನು, ನೆಟ್‌ವರ್ಕ್ ಇಲ್ಲದೆ ಪರಿಶೀಲಿಸುತ್ತದೆ.

## ಮೂಲಗಳು

- [Foundry Agent Service‌ನಲ್ಲಿನ ಸ್ಮರಣೆ](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [ಸ್ಮರಣೆಯನ್ನು ರಚಿಸಿ ಮತ್ತು ಬಳಸಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [ಕೌಶಲ್ಯಗಳು](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Copilot ಹಾರ್ನೆಸ್‌ನೊಂದಿಗೆ ಸಾಧನಗಳು ಮತ್ತು ಕೌಶಲ್ಯಗಳನ್ನು ಬಳಸಿ](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [ಮಾದರಿ ನಿವೃತ್ತಿ ವೇಳಾಪಟ್ಟಿ](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills ಸ್ವರೂಪ](https://agentskills.io)

## ಮುಂದಿನ ಹಂತಗಳು

ಮರಳಿ ಹೋಗಿ [ಪಾಠ 5ಕ್ಕೆ](../lesson-5-hosted-agents-production/README.md) ಸಂಭಾಷಣೆ ಸಂಗ್ರಹಣೆಗಾಗಿ, ಅಥವಾ
ಹೋಗಿ [ಪಾಠ 6ಕ್ಕೆ](../lesson-6-toolbox/README.md) ಸಾಧನಗಳನ್ನು ನಿಯಂತ್ರಿಸಲು ಮತ್ತು ಟೂಲ್‌ಬಾಕ್ಸ್‌ಗೆ ಕೌಶಲ್ಯಗಳನ್ನು ಜೋಡಿಸಲು.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**ಅಸ್ವೀಕಾರ**:
ಈ ದಸ್ತಾವೇಜು AI ಅನುವಾದ ಸೇವೆ [Co-op Translator](https://github.com/Azure/co-op-translator) ಬಳಸಿ ಅನುವಾದಿಸಲಾಗಿದೆ. ನಾವು ನಿಖರತೆಯನ್ನು ಸಾಧಿಸಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದರೂ, ದಯವಿಟ್ಟು ಗಮನಿಸಿ, ಸ್ವಯಂಚಾಲಿತ ಅನುವಾದಗಳಲ್ಲಿ ದೋಷಗಳು ಅಥವಾ ಅಸಡ್ಡೆಗಳು ಇರಬಹುದು. ಮೂಲ ಭಾಷೆಯಲ್ಲಿರುವ ಮೂಲ ದಸ್ತಾವೇಜು ಪ್ರಾಮಾಣಿಕ ಮೂಲವೆಂದು ಪರಿಗಣಿಸಬೇಕು. ಪ್ರಮುಖ ಮಾಹಿತಿಗಾಗಿ, ವೃತ್ತಿಪರ ಮಾನವ ಅನುವಾದವನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗುತ್ತದೆ. ಈ ಅನುವಾದವನ್ನು ಬಳಸುವ ಮೂಲಕ ಉಂಟಾಗುವ ಯಾವುದೇ ತಪ್ಪು ಅರ್ಥಗಳ ಅಥವಾ ತಪ್ಪು ವ್ಯಾಖ್ಯಾನಗಳ ಬಗ್ಗೆ ನಾವು ಹೊಣೆಗಾರರಲ್ಲ.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->