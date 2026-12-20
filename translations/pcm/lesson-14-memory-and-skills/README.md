# Leson 14: Long-term memory and skills wey Foundry agents fit use again (preview)

> **Status: preview. Dem check am 10 December 2026.** Memory stores, memory search tool, Foundry
> skills and Microsoft Copilot harness na all preview features. Names, limits and regions fit
> change. See [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Wetín you go learn

- How **memory store** dey keep facts about user across conversations, and how e dey different from
  conversation storage for [Leson 5](../lesson-5-hosted-agents-production/README.md).
- How to set memory for each user, attach am to agent with memory search tool, and delete
  user memories.
- How to create **skill** (wey get version `SKILL.md` package), publish version 2, and attach one pinned
  version to agent.
- How skills dey different from tools and MCP servers wey you control for [Leson 6](../lesson-6-toolbox/README.md).

## Wetin you need before you start

| Wetin you need | Details |
|------|--------|
| Foundry project | Microsoft Foundry project for region wey dey support memory (and Copilot harness for the skill attach step). Check Learn pages for [Sources](#sources). |
| Role | Foundry User for the project |
| Chat model | One `gpt-5.1` deployment (`FOUNDRY_MODEL`) |
| Embedding model | One embedding deployment for the same project (`MEMORY_EMBEDDING_MODEL`). Learn example na `text-embedding-3-small`. Check model retirement schedule before you choose. |
| Tools | Python 3.12+, Azure CLI wey you don sign in to (`az login`), `azd` 1.40.2 or newer with `azure.ai.skills` 1.0.1 extension |
| Packages | `pip install -r requirements.txt` (dey use `azure-ai-projects` 2.11.0) |
| Cost | Dem dey charge for embedding deployment, model calls and memory extraction. Make capacity small and clean up when you finish. |

## 1. Concepts

### Memory vs conversation history

| | Conversation storage (Leson 5) | Memory store (this lesson, preview) | History wey you store by yourself |
|---|---|---|---|
| E dey hold | Every turn of one conversation | User facts, summaries and instructions wey don distill | Wetin you design |
| How long e dey last | One conversation | Across conversations, keyed by `scope` | Until you delete am |
| Extraction | None (replay) | Chat model dey do am for you, then e embed am for search | Na you write am |
| E need | Conversation ID | Chat model, embedding model, scope for each user | Database and retrieval code |
| Delete | Delete the conversation | `delete_scope` for one user, or delete the store | Your code |

Use memory for facts wey agent *don learn* about person. Use Foundry IQ or AI Search for curated
company knowledge, and file search for the user's own documents.

### Skills vs tools vs MCP

| | Tool or MCP server ([Leson 6](../lesson-6-toolbox/README.md)) | Skill (this lesson, preview) |
|---|---|---|
| Wetin e be | Endpoint wey you fit call and e *dey do* something | Folder wey get `SKILL.md` wey tell model *how* to do something |
| Versioning | Toolbox versions | Skill versions wey no fit change, plus default wey fit move |
| E dey run code | Yes, for server | No, na instructions (plus optional reference files) |

You fit pin skill to prompt agent wey dey use Microsoft Copilot harness (preview), attach am to
toolbox, or download am enter agent project.

## 2. Memory

### Create embedding deployment

Memory store need embedding deployment. Create one for your Foundry account (deployments dey for
the account, no be the subscription). Capacity 1 dey enough for this lesson. If `Standard` no dey available
for your region, use `GlobalStandard`.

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

### Set environment

Copy `.env.example`, fill am in, and export am. Example for one session:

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

### Create the store and agent, then run demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` dey create the memory store (`MemoryStoreDefaultDefinition` with your chat and embedding models,
user profile and chat summary turned on) and prompt agent with `MemorySearchPreviewTool`. The tool
scope na `{{$userId}}`, wey Foundry dey fill from the `x-memory-user-id` header wey you send for each call.

`demo` dey run three conversations:

1. Alice talk say she no dey eat meat, she like dark roast coffee and she dey work with Python.
2. The script dey wait **once** (default 70 s) because extraction no dey happen immediately and debounce dey affect am through
   `update_delay`.
3. One brand-new conversation for Alice ask wetin she suppose order. The agent remember her facts.
4. One new conversation for Bob ask the same question. The agent no know anything about am.

Wetin the output show (shortened):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Check and delete one user's memories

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

The five items include profile facts, chat summary and two *procedural* items (wey learn
instructions). Procedural memory dey on by default, so expect more than the facts wey you type.

### Privacy and safety

- Memory stores dey hold personal data. Tell users wetin you dey keep and give dem way to delete am
  (`delete_scope` for each user; if you delete the store, you no fit reverse am).
- Use `user_profile_details` to leave sensitive data out, and `default_ttl_seconds` (wey you set when you create am)
  for automatic expiry.
- Prompt injection fit poison memory. Use Content Safety and test am against attacks.
- Limits: 100 scopes for each store and 10,000 memories for each scope. E no dey support VNet.

## 3. Skills

The two skill versions for this folder na `skills/dev-onboarding/v1` and `v2`. Version 2 add one
security-training step wey you must do. Each folder get `SKILL.md` wey get `name` and `description` front
matter (make both no get quote; name na lowercase letters, digits and hyphens, max 64 characters).

### With azd

The command group dey `azd ai skill` (singular). The front-matter `name` must match the skill name,
so use copy of the folder wey `name` match the skill wey you dey create.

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

`update` no dey change existing version; e dey create the next one. `--set-default-version` dey move the
default for rollback.

### With the SDK

`manage_skill.py` dey use `project.beta.skills`. E dey zip the folder (with `SKILL.md` for the archive
root), check the name, and upload am.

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

When you upload version, e become default too, so run `default` when you wan roll back.

### Attach am to agent and ask

To attach am, you need region and project wey dey support Microsoft Copilot harness (preview). Pin one
version so the agent no go change when default change:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

The reply follow the skill checklist, including the version 2 security step. Harness agents dey
reachable only through their own agent endpoint, and dem need conversation for every call, wey
`ask` dey handle.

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

## How to fix wahala

| Wetin happen | How to fix am |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Use `--sku-name GlobalStandard`. |
| Alice second session no remember | Extraction dey happen asynchronously. Wait longer than `MEMORY_UPDATE_DELAY`, or increase `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` fails with authentication error | azd get im own sign-in: run `azd auth login`. The SDK script dey use `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Use `get_openai_client(agent_name=...)` as `manage_skill.py ask` dey do. |
| `conversation parameter is required` | Create conversation first and pass im ID. |
| Skill upload no work | No quotes `name` and `description`, name match the skill name, max 512 files. |

## Wetin dem check

**Live (10 December 2026, temporary project, North Central US):** creating embedding deployment,
memory store and agent; recalling across conversations for one user and keeping another user separate;
`search_memories`, `delete_scope`, deleting store and agent; SDK skill creation, second version, listing
versions, switching default, attaching am to Copilot harness agent, one `ask`, and deleting embedding
deployment.

**Dem no verify am live:** the `azd ai skill` commands (azd authentication fail for the test
environment, so dem check am offline against CLI help only), `azd ai skill download`, and
attaching skill to toolbox.

**Offline:** `tests/test_memory_and_skills.py` checks the skill front matter and versions, the README
commands and sample helpers, without network.

## Sources

- [Memory for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Create and use memory](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skills](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Use tools and skills with the Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills format](https://agentskills.io)

## Wetin to do next

Go back to [Leson 5](../lesson-5-hosted-agents-production/README.md) for conversation storage, or
go [Leson 6](../lesson-6-toolbox/README.md) to control tools and attach skills to toolbox.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->