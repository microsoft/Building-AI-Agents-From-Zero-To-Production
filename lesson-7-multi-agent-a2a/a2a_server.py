"""Serve a coding assistant over A2A. Run `python a2a_server.py`, then `python a2a_client.py`.

The server uses your `az login`, FOUNDRY_PROJECT_ENDPOINT, and FOUNDRY_CODING_MODEL
(default: gpt-5-codex). This unauthenticated sample is for loopback development only.
"""

import asyncio
import os

import uvicorn
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from agent_framework import AgentResponseUpdate, Message, SupportsAgentRun
from agent_framework.a2a import A2AExecutor
from agent_framework.foundry import FoundryChatClient
from azure.identity.aio import AzureCliCredential
from dotenv import load_dotenv
from starlette.applications import Starlette


class FoundryTextExecutor(A2AExecutor):
    async def handle_events(
        self, item: Message | AgentResponseUpdate, updater: TaskUpdater,
        streamed_artifact_ids: set[str] | None = None, default_artifact_id: str | None = None,
    ) -> None:
        # Responses emits incremental text, then an authoritative replacement at output_text.done.
        # The pinned A2A adapter otherwise appends that final snapshot to the same artifact.
        if isinstance(item, AgentResponseUpdate) and streamed_artifact_ids is not None:
            artifact_id = item.message_id or default_artifact_id
            if artifact_id and any(c.type == "text" and c.merge_mode == "replace" for c in item.contents):
                streamed_artifact_ids.discard(artifact_id)
        await super().handle_events(item, updater, streamed_artifact_ids, default_artifact_id)


def create_app(agent: SupportsAgentRun, url: str) -> Starlette:
    """Publish the Agent Card and the JSON-RPC endpoint it advertises."""
    card = AgentCard(
        name="Coding Assistant",
        description="Generates runnable code samples for new developers.",
        version="1.0.0",
        supported_interfaces=[
            AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0"),
        ],
        capabilities=AgentCapabilities(streaming=True),
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        skills=[
            AgentSkill(
                id="generate-code",
                name="Generate code",
                description="Write a runnable code snippet for a described task.",
                tags=["code", "python", "onboarding"],
                examples=["Write a Python function that reverses a string."],
            )
        ],
    )
    handler = DefaultRequestHandler(
        agent_executor=FoundryTextExecutor(agent, stream=True),
        task_store=InMemoryTaskStore(),
        agent_card=card,
    )
    return Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])


async def main() -> None:
    load_dotenv()
    host = os.getenv("A2A_HOST", "localhost")
    port = int(os.getenv("A2A_PORT", "9000"))
    url = os.getenv("A2A_SERVER_URL", f"http://{host}:{port}").rstrip("/")
    async with (
        AzureCliCredential() as credential,
        FoundryChatClient(
            credential=credential, model=os.getenv("FOUNDRY_CODING_MODEL") or "gpt-5-codex"
        ) as client,
    ):
        agent = client.as_agent(
            name="coding-assistant",
            instructions="Write clean, runnable code samples with type hints and a short explanation.",
        )
        app = create_app(agent, f"{url}/")
        print(f"Agent Card: {url}/.well-known/agent-card.json")
        await uvicorn.Server(uvicorn.Config(app, host=host, port=port)).serve()


if __name__ == "__main__":
    asyncio.run(main())
