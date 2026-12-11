# Lesson 14: Long-term memory and reusable skills for Foundry agents (preview)

> **Status: preview. Learn checked 10 December 2026.** Memory stores, the memory search tool, Foundry
> skills and the Microsoft Copilot harness are all preview features. Names, limits and regions can
> change. See the [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## What you'll learn

- How a **memory store** keeps facts about a user across conversations, and how that differs from the
  conversation storage in [Lesson 5](../lesson-5-hosted-agents-production/README.md).
- How to scope memory per user, attach it to an agent with the memory search tool, and delete a
  user's memories.
- How to create a **skill** (a versioned `SKILL.md` package), publish version 2, and attach a pinned
  version to an agent.
- How skills differ from the tools and MCP servers you governed in [Lesson 6](../lesson-6-toolbox/README.md).

## Prerequisites

| Need | Detail |
|------|--------|
| Foundry project | Microsoft Foundry project in a region that supports memory (and the Copilot harness for the skill attach step). Check the Learn pages in [Sources](#sources). |
| Role | Foundry User on the project |
| Chat model | A `gpt-5.1` deployment (`FOUNDRY_MODEL`) |
| Embedding model | An embedding deployment in the same project (`MEMORY_EMBEDDING_MODEL`). Learn's example is `text-embedding-3-small`. Check the model retirement schedule before choosing. |
| Tools | Python 3.12+, Azure CLI signed in (`az login`), `azd` 1.40.2 or later with the `azure.ai.skills` 1.0.1 extension |
| Packages | `pip install -r requirements.txt` (uses `azure-ai-projects` 2.11.0) |
| Cost | The embedding deployment, model calls and memory extraction are billed. Keep capacity small and clean up at the end. |

## 1. Concepts

### Memory vs conversation history

| | Conversation storage (Lesson 5) | Memory store (this lesson, preview) | History you store yourself |
|---|---|---|---|
| Holds | Every turn of one conversation | Distilled user facts, summaries and learned instructions | Whatever you design |
| Lifetime | One conversation | Across conversations, keyed by a `scope` | Until you delete it |
| Extraction | None (replay) | Done for you by a chat model, then embedded for search | You write it |
| Needs | A conversation ID | Chat model, embedding model, a scope per user | A database and retrieval code |
| Delete | Delete the conversation | `delete_scope` for one user, or delete the store | Your code |

Use memory for facts the agent *learned* about a person. Use Foundry IQ or AI Search for curated
company knowledge and file search for the user's own documents.

### Skills vs tools vs MCP

| | Tool or MCP server ([Lesson 6](../lesson-6-toolbox/README.md)) | Skill (this lesson, preview) |
|---|---|---|
| What it is | A callable endpoint that *does* something | A folder with a `SKILL.md` that tells the model *how* to do something |
| Versioning | Toolbox versions | Immutable skill versions plus a movable default |
| Runs code | Yes, on the server | No, it is instructions (plus optional reference files) |

A skill can be pinned on a prompt agent that uses the Microsoft Copilot harness (preview), attached to
a toolbox, or downloaded into an agent project.

## 2. Memory

### Create the embedding deployment

A memory store needs an embedding deployment. Create one in your Foundry account (deployments live on
the account, not the subscription). Capacity 1 is enough for this lesson. If `Standard` is not offered
in your region, use `GlobalStandard`.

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

### Set the environment

Copy `.env.example`, fill it in, and export it. Example for one session:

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

### Create the store and agent, then run the demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` creates the memory store (`MemoryStoreDefaultDefinition` with your chat and embedding models,
user profile and chat summary enabled) and a prompt agent with `MemorySearchPreviewTool`. The tool's
scope is `{{$userId}}`, which Foundry fills from the `x-memory-user-id` header you send on each call.

`demo` runs three conversations:

1. Alice says she is vegetarian, likes dark roast coffee and works in Python.
2. The script waits **once** (default 70 s) because extraction is asynchronous and debounced by
   `update_delay`.
3. A brand new conversation for Alice asks what to order. The agent recalls her facts.
4. A new conversation for Bob asks the same question. The agent knows nothing about him.

Observed output (shortened):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Inspect and delete a user's memories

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

The five items included profile facts, a chat summary and two *procedural* items (learned
instructions). Procedural memory is on by default, so expect more than the facts you typed.

### Privacy and safety

- Memory stores personal data. Tell users what is kept and give them a way to delete it
  (`delete_scope` per user; deleting the store is irreversible).
- Use `user_profile_details` to exclude sensitive data, and `default_ttl_seconds` (set at creation)
  for automatic expiry.
- Memory can be poisoned by prompt injection. Use Content Safety and test adversarially.
- Limits: 100 scopes per store and 10,000 memories per scope. Not supported with a VNet.

## 3. Skills

The two skill versions in this folder are `skills/dev-onboarding/v1` and `v2`. Version 2 adds a
mandatory security-training step. Each folder has a `SKILL.md` with `name` and `description` front
matter (both unquoted; name is lowercase letters, digits and hyphens, at most 64 characters).

### With azd

The command group is `azd ai skill` (singular). The front-matter `name` must equal the skill name,
so use a copy of the folder whose `name` matches the skill you create.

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

`update` never changes an existing version; it creates the next one. `--set-default-version` moves the
default for rollback.

### With the SDK

`manage_skill.py` uses `project.beta.skills`. It zips the folder (with `SKILL.md` at the archive
root), checks the name, and uploads it.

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

Uploading a version also made it the default, so run `default` when you want to roll back.

### Attach to an agent and ask

Attaching needs a region and project that support the Microsoft Copilot harness (preview). Pin a
version so the agent doesn't move when the default does:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

The reply followed the skill's checklist, including the version 2 security step. Harness agents are
only reachable through their own agent endpoint and need a conversation on every call, which
`ask` handles.

## 4. Clean up

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Delete the skill agent with the agents API (`force`), then delete the embedding deployment:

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

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Use `--sku-name GlobalStandard`. |
| Alice's second session doesn't recall | Extraction is asynchronous. Wait longer than `MEMORY_UPDATE_DELAY`, or raise `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` fails with an authentication error | azd keeps its own sign-in: run `azd auth login`. The SDK script uses `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Use `get_openai_client(agent_name=...)` as `manage_skill.py ask` does. |
| `conversation parameter is required` | Create a conversation first and pass its ID. |
| Skill upload rejected | Quote-free `name` and `description`, name equals the skill name, at most 512 files. |

## What is validated

**Live (10 December 2026, throwaway project, North Central US):** creating the embedding deployment,
memory store and agent; recall across conversations for one user and isolation for another;
`search_memories`, `delete_scope`, store and agent delete; SDK skill create, second version, list,
versions, default switch, attach to a Copilot harness agent, one `ask`, and delete; embedding
deployment delete.

**Not live-verified:** the `azd ai skill` commands (azd authentication failed in the test
environment, so they are checked offline against the CLI help only), `azd ai skill download`, and
attaching a skill to a toolbox.

**Offline:** `tests/test_memory_and_skills.py` checks the skill front matter and versions, the README
commands and the sample helpers, with no network.

## Sources

- [Memory in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Create and use memory](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skills](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Use tools and skills with the Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills format](https://agentskills.io)

## Next steps

Go back to [Lesson 5](../lesson-5-hosted-agents-production/README.md) for conversation storage, or
to [Lesson 6](../lesson-6-toolbox/README.md) to govern tools and attach skills to a toolbox.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->