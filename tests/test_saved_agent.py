import json
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MicrosoftCopilotHarness, PromptAgentDefinition
from azure.core.credentials import AccessToken

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson-2-agent-development" / "saved-agents"))
import prompt_agent


class LocalCredential:
    def get_token(self, *scopes, **kwargs):
        return AccessToken("offline-test", int(time.time()) + 3600)


class SavedAgentTests(unittest.TestCase):
    def test_failed_inference_removes_temporary_agent(self):
        with (
            AIProjectClient("https://offline.invalid", LocalCredential(), allow_preview=True) as project,
            patch.object(prompt_agent, "AIProjectClient", return_value=project),
            patch.object(project.agents, "create_version", autospec=True) as create,
            patch.object(project.agents, "delete", autospec=True) as delete,
            patch.object(prompt_agent, "invoke", side_effect=RuntimeError("inference failed")),
            patch.dict("os.environ", FOUNDRY_PROJECT_ENDPOINT="https://offline.invalid", FOUNDRY_MODEL="course"),
            patch.object(sys, "argv", ["prompt_agent.py"]),
        ):
            create.return_value.name = "temporary-agent"
            create.return_value.version = "1"
            with self.assertRaisesRegex(RuntimeError, "inference failed"):
                prompt_agent.main()
            self.assertEqual(create.call_args.kwargs["definition"].as_dict()["kind"], "prompt")
            delete.assert_called_once_with("temporary-agent")

    def test_existing_agent_runtime_must_match_before_invocation(self):
        with (
            patch.object(prompt_agent, "AIProjectClient") as client,
            patch.dict("os.environ", FOUNDRY_PROJECT_ENDPOINT="https://offline.invalid"),
            patch.object(sys, "argv", ["prompt_agent.py", "--existing", "sample"]),
            patch.object(prompt_agent, "invoke") as invoke,
        ):
            agents = client.return_value.__enter__.return_value.agents
            agents.get.return_value.versions.latest.definition = PromptAgentDefinition(
                model="course", harness=MicrosoftCopilotHarness()
            )
            with self.assertRaisesRegex(ValueError, "default prompt runtime"):
                prompt_agent.main()
            invoke.assert_not_called()
            agents.delete.assert_not_called()

    def test_agent_scoped_conversation_and_cleanup(self):
        for status in ("completed", "incomplete"):
            with self.subTest(status=status):
                calls = []

                class Handler(BaseHTTPRequestHandler):
                    def reply(self):
                        path = self.path.split("?")[0]
                        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
                        calls.append((self.command, path, body))
                        if path.endswith("/responses"):
                            result = {"id": "resp_1", "status": status, "output": [
                                {"type": "message", "content": [{"type": "output_text", "text": "Run the tests."}]}
                            ]}
                        else:
                            result = {"id": "conv_1", "object": "conversation"}
                        self.send_response(200)
                        self.send_header("Content-Type", "application/json")
                        self.end_headers()
                        self.wfile.write(json.dumps(result).encode())

                    do_POST = do_DELETE = reply

                    def log_message(self, *args):
                        pass

                with HTTPServer(("127.0.0.1", 0), Handler) as server:
                    thread = threading.Thread(target=server.serve_forever)
                    thread.start()
                    try:
                        with AIProjectClient(
                            f"http://127.0.0.1:{server.server_port}/api/projects/lab",
                            LocalCredential(), allow_preview=True,
                        ) as project:
                            if status == "completed":
                                self.assertEqual(prompt_agent.invoke(project, "onboarding", "Checklist?"), "Run the tests.")
                            else:
                                with self.assertRaisesRegex(RuntimeError, "incomplete"):
                                    prompt_agent.invoke(project, "onboarding", "Checklist?")
                    finally:
                        server.shutdown()
                        thread.join()

                route = "/api/projects/lab/agents/onboarding/endpoint/protocols/openai"
                self.assertEqual(calls, [
                    ("POST", f"{route}/conversations", {}),
                    ("POST", f"{route}/responses", {"conversation": "conv_1", "input": "Checklist?"}),
                    ("DELETE", f"{route}/conversations/conv_1", {}),
                ])
