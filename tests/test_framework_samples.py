"""Offline SDK and startup checks for the existing Lesson 2 and 3 samples."""

import io
import json
import os
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import httpx2
from agent_framework import AgentResponseUpdate, WorkflowEvent
from azure.ai.projects import AIProjectClient
from fastapi.testclient import TestClient
from openai import AsyncOpenAI, OpenAI

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "lesson-2-agent-development"
ENV = {
    "PYTHON_DOTENV_DISABLED": "1",
    "FOUNDRY_PROJECT_ENDPOINT": "https://offline.invalid/api/projects/test",
    "FOUNDRY_MODEL": "test-chat",
    "FOUNDRY_CODING_MODEL": "test-coding",
    "VECTOR_STORE_ID": "vs_test",
    "GITHUB_PERSONAL_ACCESS_TOKEN": "test-only",
    "DEVUI_AUTH_TOKEN": "test-only",
}


class DevelopmentSamples(unittest.TestCase):
    @patch.dict(os.environ, ENV)
    def test_samples_register_with_devui(self):
        def check_app(app, **kwargs):
            with TestClient(app, base_url="http://127.0.0.1") as browser:
                self.assertEqual(browser.get("/health").json()["entities_count"], 1)
                result = browser.get("/v1/entities", headers={"Authorization": "Bearer test-only"})
                result.raise_for_status()
                self.assertEqual(result.json()["entities"][0]["type"], expected)

        with patch("uvicorn.run", side_effect=check_app), redirect_stdout(io.StringIO()):
            for path in sorted(LESSON.glob("*agent*.py")):
                with self.subTest(script=path.name):
                    expected = "workflow" if path.name == "agent-orchestration.py" else "agent"
                    sample = runpy.run_path(str(path), run_name="__main__")
                    if path.name == "coding-agent.py":
                        self.assertEqual(sample["client"].model, "test-coding")
                    if path.name == "task-recommendation-agent.py":
                        tool, = sample["agent"].default_options["tools"]
                        self.assertEqual(tool["headers"]["X-MCP-Readonly"], "true")
                        self.assertEqual(set(tool["allowed_tools"]), {"list_commits", "get_commit", "list_issues"})

    @patch.dict(os.environ, ENV)
    def test_vector_store_setup_waits_for_successful_file_indexing(self):
        def respond(request):
            path = request.url.path
            if path.endswith("/vector_stores"):
                return httpx2.Response(200, json={"id": "vs_test"})
            if path.endswith("/files"):
                self.assertIn(b"employees.md", request.read())
                return httpx2.Response(200, json={"id": "file_test"})
            if path.endswith("/vs_test/file_batches"):
                self.assertEqual(json.loads(request.content)["file_ids"], ["file_test"])
                return httpx2.Response(200, json={"id": "batch_test"})
            self.assertTrue(path.endswith("/vs_test/file_batches/batch_test"), path)
            return httpx2.Response(200, json={
                "id": "batch_test", "status": "completed",
                "file_counts": {"completed": completed, "in_progress": 0, "failed": 1 - completed, "total": 1},
            })

        for script, completed in ((ROOT / "setup_vector_store.py", 1), (LESSON / "setup_vector_store.py", 0)):
            with self.subTest(script=script), redirect_stdout(io.StringIO()) as output:
                client = OpenAI(api_key="test-only", base_url="https://offline.invalid/openai/v1",
                                http_client=httpx2.Client(transport=httpx2.MockTransport(respond)))
                with patch.object(AIProjectClient, "get_openai_client", return_value=client):
                    if completed:
                        runpy.run_path(str(script), run_name="__main__")
                        self.assertIn("VECTOR_STORE_ID=vs_test", output.getvalue())
                    else:
                        with self.assertRaisesRegex(RuntimeError, "Indexing did not complete"):
                            runpy.run_path(str(script), run_name="__main__")
                        self.assertNotIn("VECTOR_STORE_ID=", output.getvalue())


class EvaluationSample(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, ENV))
        self.enterContext(redirect_stdout(io.StringIO()))
        self.sample = runpy.run_path(str(ROOT / "lesson-3-agent-evals" / "agent-evals.py"))

    async def test_response_ids_and_evaluation_request(self):
        async def events(*args, **kwargs):
            for agent, resp in [("triage", "resp_a"), ("triage", "resp_a"), ("employee", "resp_b")]:
                yield WorkflowEvent("output", executor_id=agent, data=AgentResponseUpdate(response_id=resp))

        ids = await self.sample["run_workflow_with_response_tracking"](SimpleNamespace(run=events), "Find a colleague")
        self.assertEqual(ids, {"triage": ["resp_a"], "employee": ["resp_b"]})

        def respond(request):
            body = json.loads(request.content)
            if request.url.path.endswith("/evals"):
                self.assertEqual(body["data_source_config"], {"type": "azure_ai_source", "scenario": "responses"})
                for criterion in body["testing_criteria"]:
                    self.assertEqual(criterion["initialization_parameters"], {"model": "test-judge"})
                return httpx2.Response(200, json={"id": "eval_test"})
            self.assertTrue(request.url.path.endswith("/evals/eval_test/runs"))
            params = body["data_source"]["item_generation_params"]
            self.assertEqual(params["data_mapping"], {"response_id": "{{item.resp_id}}"})
            self.assertEqual(params["source"]["content"], [{"item": {"resp_id": i}} for i in ("resp_a", "resp_b")])
            return httpx2.Response(200, json={"id": "run_test", "status": "canceled", "error": None})

        async with AsyncOpenAI(api_key="test-only", base_url="https://offline.invalid/openai/v1",
                               http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(respond))) as client:
            evaluation = await self.sample["create_evaluation"](client, "test-judge")
            run = await self.sample["run_evaluation"](client, evaluation, [values[-1] for values in ids.values()])
            with self.assertRaisesRegex(RuntimeError, "canceled"):
                await self.sample["monitor_evaluation"](client, evaluation, run, timeout_seconds=0)

    async def test_no_response_ids_stop_before_evaluation(self):
        async def events(*args, **kwargs):
            yield WorkflowEvent("output", executor_id="triage", data=AgentResponseUpdate(message_id="msg_only"))

        with self.assertRaisesRegex(RuntimeError, "No stored response IDs"):
            await self.sample["run_workflow_with_response_tracking"](SimpleNamespace(run=events), "Hello")
