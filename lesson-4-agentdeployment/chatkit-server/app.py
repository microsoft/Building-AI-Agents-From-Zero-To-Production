"""Local, single-user ChatKit backend for the deployed onboarding agent."""

import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

import uvicorn
from azure.ai.projects.aio import AIProjectClient
from azure.identity.aio import DefaultAzureCredential
from chatkit.server import ChatKitServer, StreamingResult
from chatkit.types import (
    AssistantMessageItem, ErrorEvent, ThreadItemDoneEvent, ThreadMetadata, ThreadStreamEvent, UserMessageItem,
)
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import Response, StreamingResponse

from store import SQLiteStore

HERE = Path(__file__).resolve().parent
logger = logging.getLogger(__name__)


def message_text(item: AssistantMessageItem | UserMessageItem) -> str:
    return "\n".join(part.text for part in item.content if hasattr(part, "text"))


class OnboardingChatKitServer(ChatKitServer[dict[str, Any]]):
    def __init__(self, store: SQLiteStore, openai_client):
        super().__init__(store)
        self.openai_client = openai_client

    async def respond(
        self, thread: ThreadMetadata, input_user_message: UserMessageItem | None, context: dict[str, Any],
    ) -> AsyncIterator[ThreadStreamEvent]:
        if input_user_message is None:
            return
        text = message_text(input_user_message)
        if not text.strip():
            yield ErrorEvent(message="Enter a text message to ask the onboarding agent a question.")
            return

        # ChatKit saves the current user item before calling respond. Replay recent
        # history in chronological order, then send the current turn exactly once.
        page = await self.store.load_thread_items(thread.id, after=None, limit=100, order="desc", context=context)
        messages = [
            {"role": "user" if isinstance(item, UserMessageItem) else "assistant", "content": message_text(item)}
            for item in reversed(page.data)
            if item.id != input_user_message.id and isinstance(item, (UserMessageItem, AssistantMessageItem))
        ]
        messages.append({"role": "user", "content": text})
        try:
            response = await self.openai_client.responses.create(input=messages)
            if not response.output_text:
                raise ValueError("No text in hosted agent response")
        except Exception as exc:
            logger.warning("Hosted agent request failed (%s)", type(exc).__name__)
            yield ErrorEvent(message="The onboarding agent could not answer. Check the backend configuration and try again.", allow_retry=True)
            return

        if not thread.title or thread.title == "New thread":
            thread.title = text[:50].strip() + ("..." if len(text) > 50 else "")
            await self.store.save_thread(thread, context)
        yield ThreadItemDoneEvent(item=AssistantMessageItem(
            id=self.store.generate_item_id("message", thread, context),
            thread_id=thread.id,
            created_at=datetime.now(),  # Match the timestamps on ChatKit's user items.
            content=[{"type": "output_text", "text": response.output_text}],
        ))


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv(HERE.parent / ".env")
    endpoint = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    if not endpoint:
        raise ValueError("Set AZURE_AI_PROJECT_ENDPOINT in the environment or lesson .env")
    store = SQLiteStore(str(HERE / os.getenv("DATABASE_PATH", "chatkit_onboarding.db")))
    async with DefaultAzureCredential() as credential, AIProjectClient(
        endpoint=endpoint, credential=credential, allow_preview=True
    ) as project, project.get_openai_client(agent_name=os.getenv("HOSTED_AGENT_NAME", "dev-onboarding")) as client:
        app.state.server = OnboardingChatKitServer(store, client)
        yield


app = FastAPI(title="Developer Onboarding ChatKit Server", lifespan=lifespan)


@app.get("/")
@app.get("/health")
async def health():
    """Check local readiness; no billable call to Foundry."""
    return {"status": "healthy"}


@app.post("/chatkit")
async def chatkit_endpoint(request: Request):
    if request.headers.getlist("origin") != ["http://localhost:3000"]:
        raise HTTPException(status_code=403, detail="Requests must come from the local ChatKit frontend.")
    content_types = request.headers.getlist("content-type")
    if len(content_types) != 1 or content_types[0].split(";", 1)[0].strip().lower() != "application/json":
        raise HTTPException(status_code=415, detail="ChatKit requests must use application/json.")
    context = {"request": request, "user_id": "demo_user"}
    result = await request.app.state.server.process(await request.body(), context)
    if isinstance(result, StreamingResult):
        return StreamingResponse(result, media_type="text/event-stream")
    return Response(content=result.json, media_type="application/json")


if __name__ == "__main__":
    load_dotenv(HERE.parent / ".env")
    uvicorn.run(app, host=os.getenv("SERVER_HOST", "127.0.0.1"), port=int(os.getenv("SERVER_PORT", "8001")))
