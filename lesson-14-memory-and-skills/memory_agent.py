"""Give a prompt agent long-term memory with a Foundry memory store (preview).

The demo runs two separate conversations for the same user id. The second conversation has no
chat history, so any recall comes from the memory store. A second user shows the isolation.

Run from this folder, after `az login` and with the variables in .env.example set:

    python memory_agent.py setup      # create the memory store and the agent
    python memory_agent.py demo       # session 1 -> wait -> session 2 (same user), then user 2
    python memory_agent.py show alice # search the memories stored for one user
    python memory_agent.py forget alice   # delete everything stored for one user
    python memory_agent.py cleanup    # delete the agent and the memory store

Memory extraction is asynchronous. The tool's update_delay (seconds of inactivity) decides when
memories are written, and a second wait covers the extraction itself.
"""

from __future__ import annotations

import os
import sys
import time

USER_HEADER = "x-memory-user-id"
SCOPE_TEMPLATE = "{{$userId}}"


def require_env(*names: str) -> dict[str, str]:
    missing = [name for name in names if not os.environ.get(name)]
    if missing:
        raise SystemExit("Set these environment variables first: " + ", ".join(missing))
    return {name: os.environ[name] for name in names}


def memory_headers(user_id: str) -> dict[str, str]:
    """Header that tells the memory tool which user's scope to read and write."""
    if not user_id.strip():
        raise ValueError("user id must not be empty")
    return {USER_HEADER: user_id.strip()}


def build_memory_tool(store_name: str, update_delay: int):
    from azure.ai.projects.models import MemorySearchPreviewTool

    return MemorySearchPreviewTool(memory_store_name=store_name, scope=SCOPE_TEMPLATE, update_delay=update_delay)


def setup(project) -> None:
    from azure.ai.projects.models import (
        MemoryStoreDefaultDefinition,
        MemoryStoreDefaultOptions,
        PromptAgentDefinition,
    )

    env = require_env("MEMORY_STORE_NAME", "FOUNDRY_MODEL", "MEMORY_EMBEDDING_MODEL", "MEMORY_AGENT_NAME")
    store = project.beta.memory_stores.create(
        name=env["MEMORY_STORE_NAME"],
        description="Lesson 14 demo memory store",
        definition=MemoryStoreDefaultDefinition(
            chat_model=env["FOUNDRY_MODEL"],
            embedding_model=env["MEMORY_EMBEDDING_MODEL"],
            options=MemoryStoreDefaultOptions(
                user_profile_enabled=True,
                chat_summary_enabled=True,
                user_profile_details="Keep stable preferences and facts. Avoid sensitive data such as credentials.",
            ),
        ),
    )
    print(f"Created memory store {store.name}")
    delay = int(os.environ.get("MEMORY_UPDATE_DELAY", "1"))
    agent = project.agents.create_version(
        agent_name=env["MEMORY_AGENT_NAME"],
        definition=PromptAgentDefinition(
            model=env["FOUNDRY_MODEL"],
            instructions=(
                "You are a friendly assistant. Use what you remember about the user to personalise "
                "answers, and say when you do not know something about them."
            ),
            tools=[build_memory_tool(store.name, delay)],
        ),
    )
    print(f"Created agent {agent.name} version {agent.version}")


def chat(project, agent_name: str, user_id: str, text: str) -> str:
    """Send one message in a brand-new conversation, so no chat history carries over."""
    openai_client = project.get_openai_client()
    conversation = openai_client.conversations.create()
    response = openai_client.responses.create(
        input=text,
        conversation=conversation.id,
        extra_body={"agent_reference": {"name": agent_name, "type": "agent_reference"}},
        extra_headers=memory_headers(user_id),
    )
    return response.output_text


def demo(project) -> None:
    env = require_env("MEMORY_AGENT_NAME")
    agent = env["MEMORY_AGENT_NAME"]
    wait = int(os.environ.get("MEMORY_WAIT_SECONDS", "70"))

    print("Session 1 (alice):")
    print(chat(project, agent, "alice", "Hi, I'm Alice. I'm vegetarian, I prefer dark roast coffee and I work in Python."))
    print(f"\nWaiting {wait}s once for memory extraction...")
    time.sleep(wait)

    print("\nSession 2 (alice, new conversation):")
    print(chat(project, agent, "alice", "What coffee should you order for me, and what do you know about my diet?"))
    print("\nSession 3 (bob, new conversation):")
    print(chat(project, agent, "bob", "What coffee should you order for me, and what do you know about my diet?"))


def show(project, user_id: str) -> None:
    from azure.ai.projects.models import MemorySearchOptions

    env = require_env("MEMORY_STORE_NAME")
    result = project.beta.memory_stores.search_memories(
        name=env["MEMORY_STORE_NAME"],
        scope=user_id,
        items=[{"role": "user", "content": "What do you know about me?", "type": "message"}],
        options=MemorySearchOptions(max_memories=10),
    )
    print(f"{len(result.memories)} memories for {user_id}")
    for found in result.memories:
        print(f"  - {found.memory_item.content}")


def forget(project, user_id: str) -> None:
    env = require_env("MEMORY_STORE_NAME")
    project.beta.memory_stores.delete_scope(name=env["MEMORY_STORE_NAME"], scope=user_id)
    print(f"Deleted all memories for {user_id}")


def cleanup(project) -> None:
    env = require_env("MEMORY_STORE_NAME", "MEMORY_AGENT_NAME")
    project.agents.delete(env["MEMORY_AGENT_NAME"], force=True)
    print(f"Deleted agent {env['MEMORY_AGENT_NAME']}")
    project.beta.memory_stores.delete(env["MEMORY_STORE_NAME"])
    print(f"Deleted memory store {env['MEMORY_STORE_NAME']}")


def main(argv: list[str]) -> int:
    commands = {"setup", "demo", "show", "forget", "cleanup"}
    if not argv or argv[0] not in commands:
        raise SystemExit(f"Usage: python memory_agent.py {{{'|'.join(sorted(commands))}}} [user-id]")
    if argv[0] in ("show", "forget") and len(argv) < 2:
        raise SystemExit(f"Usage: python memory_agent.py {argv[0]} <user-id>")

    from azure.ai.projects import AIProjectClient
    from azure.identity import AzureCliCredential

    endpoint = require_env("FOUNDRY_PROJECT_ENDPOINT")["FOUNDRY_PROJECT_ENDPOINT"]
    with (
        AzureCliCredential(process_timeout=600) as credential,
        AIProjectClient(endpoint=endpoint, credential=credential, allow_preview=True) as project,
    ):
        command = argv[0]
        if command == "setup":
            setup(project)
        elif command == "demo":
            demo(project)
        elif command == "show":
            show(project, argv[1])
        elif command == "forget":
            forget(project, argv[1])
        else:
            cleanup(project)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
