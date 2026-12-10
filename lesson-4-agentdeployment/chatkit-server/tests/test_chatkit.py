"""Run from chatkit-server: python -m unittest discover -s tests -v."""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

import httpx2
from chatkit.store import NotFoundError
from chatkit.types import FileAttachment, UserMessageItem

from app import app
from store import SQLiteStore


def user_input(text):
    return {"content": [{"type": "input_text", "text": text}], "attachments": [], "inference_options": {}}


class ChatKitTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        directory = self.enterContext(TemporaryDirectory(dir=Path.cwd()))
        db = str(Path(directory) / "chat.db")
        self.enterContext(patch.dict(os.environ, {
            "AZURE_AI_PROJECT_ENDPOINT": "https://foundry.invalid/api/projects/test",
            "HOSTED_AGENT_NAME": "test-agent", "DATABASE_PATH": db,
        }))
        await self.enterAsyncContext(app.router.lifespan_context(app))
        self.client = await self.enterAsyncContext(httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app), base_url="http://test",
        ))
        self.store: SQLiteStore = app.state.server.store
        self.responses = app.state.server.openai_client.responses

    async def send(self, kind, **params):
        response = await self.client.post("/chatkit", json={"type": kind, "params": params})
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/event-stream", response.headers["content-type"])
        return [json.loads(line[5:]) for line in response.text.splitlines() if line.startswith("data:")]

    async def test_two_turns_use_agent_endpoint_and_do_not_repeat_current_message(self):
        self.assertIn("/agents/test-agent/endpoint/protocols/openai", str(app.state.server.openai_client.base_url))
        create = AsyncMock(return_value=SimpleNamespace(output_text="Welcome to the team."))
        with patch.object(self.responses, "create", create):
            events = await self.send("threads.create", input=user_input("My team is Payments."))
            done = [event["item"] for event in events if event["type"] == "thread.item.done"]
            self.assertEqual([item["type"] for item in done], ["user_message", "assistant_message"])
            await self.send("threads.add_user_message", thread_id=done[0]["thread_id"], input=user_input("Which team?"))
        self.assertEqual(create.await_args_list[0].kwargs["input"], [{"role": "user", "content": "My team is Payments."}])
        self.assertEqual(create.await_args_list[1].kwargs["input"], [
            {"role": "user", "content": "My team is Payments."},
            {"role": "assistant", "content": "Welcome to the team."},
            {"role": "user", "content": "Which team?"},
        ])

    async def test_upstream_failure_is_retryable_and_not_stored_as_an_answer(self):
        with patch.object(self.responses, "create", AsyncMock(side_effect=RuntimeError("private detail"))):
            events = await self.send("threads.create", input=user_input("Hello"))
        error = next(event for event in events if event["type"] == "error")
        self.assertTrue(error["allow_retry"])
        self.assertNotIn("private detail", error["message"])
        self.assertNotIn("assistant_message", [event.get("item", {}).get("type") for event in events])

    async def test_item_cursor_keeps_tied_timestamps_and_is_scoped_to_thread(self):
        context = {"user_id": "alice"}
        timestamp = datetime.now(timezone.utc)
        for thread_id, item_id in (("a", "first"), ("a", "second"), ("b", "other")):
            item = UserMessageItem(id=item_id, thread_id=thread_id, created_at=timestamp, **user_input(item_id))
            await self.store.add_thread_item(thread_id, item, context)
        for order, ids in (("asc", ["first", "second"]), ("desc", ["second", "first"])):
            first = await self.store.load_thread_items("a", None, 1, order, context)
            second = await self.store.load_thread_items("a", first.after, 1, order, context)
            self.assertTrue(first.has_more)
            self.assertFalse(second.has_more)
            self.assertEqual([first.data[0].id, second.data[0].id], ids)
        with self.assertRaises(NotFoundError):
            await self.store.load_thread_items("a", "other", 1, "asc", context)

    async def test_attachment_round_trip_uses_sdk_shape_and_user_scope(self):
        attachment = FileAttachment(id="file_1", name="test.txt", mime_type="text/plain")
        await self.store.save_attachment(attachment, {"user_id": "alice"})
        self.assertEqual(await self.store.load_attachment(attachment.id, {"user_id": "alice"}), attachment)
        with self.assertRaises(NotFoundError):
            await self.store.load_attachment(attachment.id, {"user_id": "bob"})
