# Lesson 14: Memory wey dey last long and skills wey Foundry agents fit use again (preview)

> **Status: preview. Learn don check am 10 December 2026.** Memory stores, memory search tool, Foundry
> skills and Microsoft Copilot harness na all preview features. Names, limits and regions fit
> change. See [Extra Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Wetín you go learn

- How **memory store** dey keep facts about one user across conversations, and how e different from
  conversation storage for [Lesson 5](../lesson-5-hosted-agents-production/README.md).
- How to set memory for each user, connect am to agent with memory search tool, and delete
  user memories.
- How to create **skill** (wey get version `SKILL.md` package), publish version 2, and connect one fixed
  version to agent.
- How skills different from tools and MCP servers wey you manage for [Lesson 6](../lesson-6-toolbox/README.md).

## Wetin you need before you start

| Wetin you need | Details |
|------|--------|
| Foundry project | Microsoft Foundry project for region wey support memory (and Copilot harness for the skill attach step). Check Learn pages for [Sources](#sources). |
| Role | Foundry User for the project |
| Chat model | One `gpt-5.1` deployment (`FOUNDRY_MODEL`) |
| Embedding model | One embedding deployment for the same project (`MEMORY_EMBEDDING_MODEL`). Learn example dey use `text-embedding-3-small`. Check model retirement schedule before you choose. |
| Tools | Python 3.12+, Azure CLI wey you don sign in to (`az login`), `azd` 1.40.2 or later with the `azure.ai.skills` 1.0.1 extension |
| Packages | `pip install -r requirements.txt` (dey use `azure-ai-projects` 2.11.0) |
| Cost | Dem go charge for embedding deployment, model calls and memory extraction. Keep capacity small and clean everything up for the end. |

## 1. Concepts

### Memory vs conversation history

| | Conversation storage (Lesson 5) | Memory store (this lesson, preview) | History wey you store yourself |
|---|---|---|---|
| E dey hold | Every turn for one conversation | User facts, summaries and instructions wey system learn and summarize | Anything wey you design |
| How long e dey last | One conversation | Across conversations, using `scope` | Until you delete am |
| Extraction | None (replay) | Chat model dey do am for you, then dem turn am to embedding for search | Na you dey write am |
| Wetin e need | Conversation ID | Chat model, embedding model, and scope for each user | Database and retrieval code |
| Delete | Delete the conversation | `delete_scope` for one user, or delete the store | Your code |

Use memory for facts wey agent *don learn* about person. Use Foundry IQ or AI Search for company information wey you don select
and file search for documents wey user own.

### Skills vs tools vs MCP

| | Tool or MCP server ([Lesson 6](../lesson-6-toolbox/README.md)) | Skill (this lesson, preview) |
|---|---|---|
| Wetin e be | One endpoint wey you fit call and e *dey do* something | One folder wey get `SKILL.md` wey tell the model *how* to do something |
| Versioning | Toolbox versions | Skill versions wey no fit change, plus one default wey you fit move |
| E dey run code | Yes, for server | No, na instructions (plus optional reference files) |

You fit pin skill to prompt agent wey dey use Microsoft Copilot harness (preview), connect am to
toolbox, or download am enter agent project.

## 2. Memory

### Create the embedding deployment

Memory store need embedding deployment. Create one for your Foundry account (deployments dey for
the account, no be subscription). Capacity 1 dey enough for this lesson. If `Standard` no dey available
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

### Set the environment

Copy `.env.example`, fill am in, then export am. Example for one session:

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

`setup` dey create the memory store (`MemoryStoreDefaultDefinition` with your chat and embedding models,
user profile and chat summary wey you turn on) and prompt agent with `MemorySearchPreviewTool`. The tool
scope na `{{$userId}}`, wey Foundry dey fill from the `x-memory-user-id` header wey you send for every call.

`demo` dey run three conversations:

1. Alice talk say she no dey chop meat, she like dark roast coffee and she dey work with Python.
2. The script go wait **once** (default 70 s) because extraction no dey happen at once, and e get debounce from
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

The five items include profile facts, one chat summary and two *procedural* items (wey e learn
instructions). Procedural memory dey on by default, so expect say e go get more than the facts wey you type.

### Privacy and safety

- Memory stores dey keep personal data. Tell users wetin you dey keep and give dem way to delete am
  (`delete_scope` for each user; if you delete the store, you no fit undo am).
- Use `user_profile_details` to leave out sensitive data, and `default_ttl_seconds` (set am when you create am)
  for automatic expiry.
- Prompt injection fit poison memory. Use Content Safety and test against bad attempts.
- Limits: 100 scopes for each store and 10,000 memories for each scope. E no support VNet.

## 3. Skills

The two skill versions for this folder na `skills/dev-onboarding/v1` and `v2`. Version 2 add one
security training step wey you must do. Every folder get `SKILL.md` wey get `name` and `description` front
matter (both without quotes; name get lowercase letters, numbers and hyphens, and no pass 64 characters).

### Using azd

The command group dey `azd ai skill` (singular). The front-matter `name` must match the skill name,
so use one copy of the folder wey `name` match the skill wey you create.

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
default make you fit roll back.

### Using the SDK

`manage_skill.py` dey use `project.beta.skills`. E dey zip the folder (with `SKILL.md` for the archive
root), check the name, then upload am.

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

Uploading one version also make am the default, so run `default` when you wan roll back.

### Connect am to agent and ask

To attach am, you need region and project wey support Microsoft Copilot harness (preview). Pin one
version so the agent no go change when the default change:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

The reply follow the skill checklist, including the version 2 security step. You fit reach harness agents
only through their own agent endpoint, and every call need conversation, wey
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

## Troubleshooting

| Wetin happen | How to fix am |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Use `--sku-name GlobalStandard`. |
| Alice second session no remember | Extraction dey happen asynchronously. Wait longer than `MEMORY_UPDATE_DELAY`, or increase `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` fail with authentication error | azd get im own sign-in: run `azd auth login`. The SDK script dey use `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Use `get_openai_client(agent_name=...)` as `manage_skill.py ask` dey do. |
| `conversation parameter is required` | Create conversation first and pass the ID. |
| Skill upload no accept am | No quotes for `name` and `description`, name match the skill name, and no pass 512 files. |

## Wetin we check

**Live (10 December 2026, temporary project, North Central US):** create embedding deployment,
memory store and agent; recall across conversations for one user and separation from another;
`search_memories`, `delete_scope`, delete store and agent; create SDK skill, create second version, list
versions, change default, attach to Copilot harness agent, one `ask`, and delete embedding
deployment.

**No live verification:** the `azd ai skill` commands (azd authentication fail for the test
environment, so we only check dem offline against CLI help), `azd ai skill download`, and
attach skill to toolbox.

**Offline:** `tests/test_memory_and_skills.py` check skill front matter and versions, README
commands and sample helpers, without network.

## Sources

- [Memory for Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Create and use memory](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Skills](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Use tools and skills with Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills format](https://agentskills.io)

## Wetin to do next

Go back to [Lesson 5](../lesson-5-hosted-agents-production/README.md) for conversation storage, or
go to [Lesson 6](../lesson-6-toolbox/README.md) to manage tools and connect skills to a toolbox.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->