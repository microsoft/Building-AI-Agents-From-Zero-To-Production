---
name: agent-memory-skills
description: >-
  Help a learner give a Microsoft Foundry agent long-term memory (memory stores and the memory
  search tool, preview) and reusable, versioned skills (azd ai skill and the SDK beta.skills
  surface, preview). Use for Lesson 14 tasks: per-user memory scope, recall across sessions,
  deleting a user's memories, and creating, versioning and attaching a SKILL.md skill.
---

# Long-term memory and reusable skills (preview)

Guidance for Lesson 14. Both features are **preview**: say so and don't promise GA behaviour.

## Guardrails (always apply)
- Terminology: **Microsoft Foundry**, **memory store**, **memory search tool**, **skill**.
- Models: `gpt-5.1` for chat. A memory store also needs an **embedding model deployment** (Learn's
  example is `text-embedding-3-small`) in the same project. Read both names from environment
  variables; check Learn's model retirement schedule before you pick them.
- SDK: `azure-ai-projects` 2.11.0 with `allow_preview=True`; `project.beta.memory_stores` and
  `project.beta.skills`. One `AzureCliCredential` per script.
- CLI: the command group is `azd ai skill` (singular), from the `azure.ai.skills` extension.
- Never put endpoints, subscription IDs, user data or real memory contents in files or issues.
  Use placeholders such as `<project-endpoint>`.
- Memory stores hold personal data: scope memory per user, tell users what is kept, and show how to
  delete it (`delete_scope`, or the store).

## Concepts a learner should grasp
1. **Memory is not conversation history.** A conversation (Lesson 5) replays turns; a memory store
   keeps distilled facts and summaries across conversations, keyed by `scope`.
2. **Scope.** Set the tool's `scope` to `{{$userId}}` and send the `x-memory-user-id` header per
   request. Low-level APIs (`search_memories`, `delete_scope`) take an explicit scope.
3. **Extraction is asynchronous.** Writes are debounced by `update_delay` (default 300 s). Wait once
   in a demo; don't poll in a loop.
4. **Skills are instructions, not tools.** A skill is a versioned folder with a `SKILL.md`. Versions
   are immutable; `default_version` moves. Tools and MCP servers (Lesson 6) *do* things; a skill
   tells the model *how* to do them.
5. **Attaching.** A skill can be pinned on a prompt agent that uses the Microsoft Copilot harness
   (preview) or attached to a toolbox.

## Common tasks
- Create a skill: `azd ai skill create <name> --file <folder> --no-prompt`; new version:
  `azd ai skill update <name> --file <folder> --no-prompt`; roll back:
  `azd ai skill update <name> --set-default-version <n>`.
- `SKILL.md` front matter: unquoted `name` (lowercase, digits, hyphens, at most 64) equal to the
  skill name, and unquoted `description`.
- Clean up: `delete_scope`, delete the memory store, delete the skill (removes all versions),
  delete the agent with `force`.

## Pointers
- `lesson-14-memory-and-skills/README.md` for the walkthrough, `memory_agent.py` and
  `manage_skill.py` for samples, `tests/test_memory_and_skills.py` for the offline checks.
- Lesson 5 (conversation storage) comes before; Lesson 6 (toolbox) is the comparison.
