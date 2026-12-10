"""Offline tests for lesson 11 (Foundry voice agents).

No Azure credentials, network, microphone or model are needed.
"""

import base64
import importlib
import json
import re
import unittest
from pathlib import Path

import yaml

LESSON = Path(__file__).resolve().parents[1] / "lesson-11-voice-agents"
README = (LESSON / "README.md").read_text(encoding="utf-8")
vc = importlib.import_module("lesson-11-voice-agents.voice_client")

RETIRED = re.compile(r"gpt-4|gpt-3\.5", re.IGNORECASE)


def load_manifest():
    return yaml.safe_load((LESSON / "azure.yaml").read_text(encoding="utf-8"))


def voice_service():
    return load_manifest()["services"]["dev-onboarding-voice"]


def readme_blocks():
    return re.findall(r"```(\w*)\n(.*?)```", README, re.DOTALL)


def b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode()


class FakeConnection:
    """Stands in for the Voice Live connection: replays scripted events and records what is sent."""

    def __init__(self, events):
        self.events = list(events)
        self.sent = []
        self.conversation = type("C", (), {"item": type("I", (), {"create": lambda s, item: self.sent.append(("item", item))})()})()
        self.response = type("R", (), {"create": lambda s: self.sent.append(("response.create", None))})()
        self.input_audio_buffer = type("B", (), {"append": lambda s, audio: self.sent.append(("audio", len(audio)))})()

    def recv(self, timeout=None):
        if not self.events:
            raise TimeoutError
        return self.events.pop(0)


def done(status="completed", **extra):
    return {"type": "response.done", "response": {"status": status, **extra}}


class ManifestTests(unittest.TestCase):
    def test_voice_service_shape(self):
        service = voice_service()
        self.assertEqual(service["host"], "azure.ai.agent")
        self.assertIn(service["kind"], {"voice", "prompt-voice"})
        self.assertEqual(service["modelType"], "managed")
        self.assertTrue(service["model"]["id"].startswith("gpt-realtime"))
        self.assertIn("ai-project", service["uses"])
        self.assertNotIn("conversationEngine", service)
        self.assertNotIn("parallelToolCalls", service, "prompt voice agents do not support parallelToolCalls")

    def test_project_service_and_provider(self):
        manifest = load_manifest()
        self.assertEqual(manifest["services"]["ai-project"]["host"], "azure.ai.project")
        self.assertEqual(manifest["infra"]["provider"], "microsoft.foundry")

    def test_every_variable_is_documented(self):
        text = (LESSON / "azure.yaml").read_text(encoding="utf-8")
        documented = README + (LESSON / ".env.example").read_text(encoding="utf-8")
        for name in set(re.findall(r"\$\{(\w+)", text)):
            self.assertIn(name, documented, f"azure.yaml reads ${{{name}}} but it is not documented")

    def test_tool_schema_matches_the_client(self):
        tool = voice_service()["tools"][0]
        self.assertEqual(tool["type"], "function")
        self.assertIn(tool["name"], vc.TOOLS)
        self.assertEqual(tool["parameters"]["required"], ["day"])

    def test_instructions_are_a_voice_prompt(self):
        instructions = voice_service()["instructions"]
        self.assertIn("voice call", instructions)
        self.assertIn("get_onboarding_checklist", instructions)


class ReadmeTests(unittest.TestCase):
    def commands(self):
        return "\n".join(body for lang, body in readme_blocks() if lang in {"powershell", "bash"})

    def test_documented_azd_commands_and_flags(self):
        commands = self.commands()
        for expected in (
            "azd ai agent init --kind prompt-voice",
            "--voice en-US-AvaNeural",
            "azd provision",
            "azd deploy dev-onboarding-voice",
            "azd ai agent show dev-onboarding-voice",
            "azd ai agent endpoint show dev-onboarding-voice",
            "azd ai agent delete dev-onboarding-voice --force",
            "python voice_client.py",
        ):
            self.assertIn(expected, commands)

    def test_both_shells_are_shown(self):
        languages = {lang for lang, _ in readme_blocks()}
        self.assertLessEqual({"powershell", "bash"}, languages)

    def test_azd_invoke_is_not_used_for_voice(self):
        self.assertNotIn("azd ai agent invoke", self.commands())

    def test_required_sections(self):
        for heading in ("What is validated", "Sources", "Troubleshooting", "Clean up"):
            self.assertIn(heading, README)
        self.assertIn("../lesson-2-agent-development/README.md", README)
        self.assertIn("../lesson-12-production-monitoring/README.md", README)

    def test_mentions_model_retirement_schedule(self):
        self.assertIn("model-retirement-schedule", README)

    def test_all_local_links_resolve_except_siblings_being_written(self):
        for target in re.findall(r"\]\((\.\.?/[^)#]+)", README):
            if "lesson-12" in target:
                continue
            self.assertTrue((LESSON / target).resolve().exists(), target)


class ClientEventTests(unittest.TestCase):
    def test_reply_collects_transcript_audio_and_usage(self):
        reply = vc.Reply()
        events = [
            {"type": "conversation.item.input_audio_transcription.completed", "transcript": " hello "},
            {"type": "response.output_audio.delta", "delta": b64(b"\x01\x02" * 100)},
            {"type": "response.output_audio.delta", "delta": b64(b"\x03\x04" * 50)},
            {"type": "response.output_audio_transcript.delta", "item_id": "a", "delta": "Day "},
            {"type": "response.output_audio_transcript.delta", "item_id": "a", "delta": "two."},
            done(usage={"input_tokens": 10, "output_tokens": 5}, estimated_cost={"amount": 0.002, "currency": "USD"}),
        ]
        for tick, event in enumerate(events):
            reply.feed(event, float(tick))
        self.assertEqual(reply.heard, "hello")
        self.assertEqual(reply.audio_bytes, 300)
        self.assertEqual(reply.audio_chunks, 2)
        self.assertEqual(reply.transcript, "Day two.")
        self.assertEqual((reply.input_tokens, reply.output_tokens), (10, 5))
        self.assertTrue(reply.has_cost)
        self.assertEqual(reply.status, "completed")

    def test_finished_transcript_replaces_partial_one(self):
        reply = vc.Reply()
        reply.feed({"type": "response.output_audio_transcript.delta", "item_id": "a", "delta": "Hi th"}, 0)
        reply.feed({"type": "response.output_audio_transcript.done", "item_id": "a", "transcript": "Hi there."}, 1)
        self.assertEqual(reply.transcript, "Hi there.")

    def test_time_to_first_audio(self):
        reply = vc.Reply()
        reply.input_done_at = 10.0
        reply.feed({"type": "response.output_audio.delta", "delta": b64(b"\0\0")}, 10.75)
        self.assertAlmostEqual(reply.seconds_to_first_audio, 0.75)

    def test_error_event_fails_collect(self):
        conn = FakeConnection([{"type": "error", "error": {"code": "bad_request", "message": "nope"}}])
        with self.assertRaisesRegex(vc.VoiceError, "bad_request: nope"):
            vc.collect(conn, vc.Reply(), timeout=5)

    def test_incomplete_response_fails(self):
        conn = FakeConnection([done("failed", status_details={"reason": "content_filter"})])
        with self.assertRaisesRegex(vc.VoiceError, "content_filter"):
            vc.collect(conn, vc.Reply(), timeout=5)

    def test_tool_call_round_trip(self):
        conn = FakeConnection(
            [
                {
                    "type": "response.function_call_arguments.done",
                    "call_id": "c1",
                    "name": "get_onboarding_checklist",
                    "arguments": '{"day": 2}',
                },
                done(),
                {"type": "response.output_audio.delta", "delta": b64(b"\0\0")},
                done(),
            ]
        )
        reply = vc.collect(conn, vc.Reply(), timeout=5)
        kinds = [kind for kind, _ in conn.sent]
        self.assertEqual(kinds, ["item", "response.create"])
        output = conn.sent[0][1]
        self.assertEqual(output["type"], "function_call_output")
        self.assertEqual(output["call_id"], "c1")
        self.assertEqual(json.loads(output["output"])["day"], 2)
        self.assertEqual(reply.responses, 2)
        self.assertEqual(reply.audio_bytes, 2)

    def test_send_text_creates_a_user_message_then_a_response(self):
        conn = FakeConnection([])
        vc.send_text(conn, "Hi")
        self.assertEqual(conn.sent[0][1]["content"], [{"type": "input_text", "text": "Hi"}])
        self.assertEqual(conn.sent[1][0], "response.create")

    def test_greeting_is_read_before_the_first_turn(self):
        conn = FakeConnection(
            [
                {"type": "session.updated"},
                {"type": "response.created"},
                {"type": "response.output_audio.delta", "delta": b64(b"\0\0")},
                {"type": "response.output_audio_transcript.done", "item_id": "g", "transcript": "Hi, I'm Dev Buddy."},
                done(),
            ]
        )
        greeting = vc.read_greeting(conn, timeout=5, grace=0.01)
        self.assertEqual(greeting.transcript, "Hi, I'm Dev Buddy.")

    def test_no_greeting_returns_none(self):
        conn = FakeConnection([{"type": "session.updated"}])
        self.assertIsNone(vc.read_greeting(conn, timeout=5, grace=0.01))

    def test_stream_pcm_chunks_and_trailing_silence(self):
        conn = FakeConnection([])
        reply = vc.Reply()
        pcm = bytes(vc.BYTES_PER_SECOND // 2)  # half a second
        vc.stream_pcm(conn, pcm, reply, chunk_ms=100, tail_ms=300, realtime=False)
        sizes = [size for kind, size in conn.sent if kind == "audio"]
        self.assertEqual(len(sizes), 5 + 3)
        self.assertEqual(set(sizes), {vc.BYTES_PER_SECOND // 10})
        self.assertIsNotNone(reply.input_done_at)


class ToolTests(unittest.TestCase):
    def test_checklist_days(self):
        for day in range(1, 6):
            self.assertEqual(len(vc.get_onboarding_checklist(day)["items"]), 3)

    def test_bad_arguments_never_raise(self):
        for name, arguments in (
            ("get_onboarding_checklist", '{"day": 9}'),
            ("get_onboarding_checklist", '{"day": true}'),
            ("get_onboarding_checklist", "not json"),
            ("get_onboarding_checklist", "[]"),
            ("get_onboarding_checklist", '{"nope": 1}'),
            ("missing_tool", "{}"),
        ):
            self.assertIn("error", json.loads(vc.run_tool(name, arguments)), (name, arguments))


class WavTests(unittest.TestCase):
    def test_round_trip_and_format_check(self):
        import tempfile
        import wave

        with tempfile.TemporaryDirectory() as folder:
            good = Path(folder) / "good.wav"
            vc.save_wav(good, b"\x01\x00" * 2400)
            self.assertEqual(len(vc.load_wav(good)), 4800)
            bad = Path(folder) / "bad.wav"
            with wave.open(str(bad), "wb") as handle:
                handle.setnchannels(2)
                handle.setsampwidth(2)
                handle.setframerate(44100)
                handle.writeframes(b"\0\0" * 4)
            with self.assertRaisesRegex(vc.ConfigError, "24 kHz"):
                vc.load_wav(bad)


class HygieneTests(unittest.TestCase):
    def lesson_files(self):
        return [p for p in LESSON.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".wav"]

    def test_no_identifiers_or_secrets_are_committed(self):
        guid = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")
        host = re.compile(r"https?://([a-z0-9.-]+\.)?(services\.ai|openai|cognitiveservices)\.azure\.com", re.IGNORECASE)
        key = re.compile(r"\b(sk-[A-Za-z0-9]{20,}|[A-Za-z0-9]{32,}={0,2})\b")
        for path in self.lesson_files():
            text = path.read_text(encoding="utf-8")
            for found in guid.findall(text):
                self.assertEqual(found, "00000000-0000-0000-0000-000000000000", f"{path.name}: GUID")
            for match in host.finditer(text):
                self.assertIn("<", match.group(0) + text[match.end() : match.end() + 1], f"{path.name}: hostname")
            for token in key.findall(text):
                if not re.search(r"[A-Z]", token) or not re.search(r"\d", token):
                    continue
                self.fail(f"{path.name}: key-like string")

    def test_no_retired_models_or_legacy_clients(self):
        for path in self.lesson_files():
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(RETIRED.search(text), f"{path.name}: retired model name")
            for legacy in ("AzureAIClient", "AzureAIAgentClient", "AzureOpenAIChatClient", "Azure AI Foundry"):
                self.assertNotIn(legacy, text, path.name)

    def test_gitignore_covers_local_state(self):
        ignored = (LESSON / ".gitignore").read_text(encoding="utf-8")
        for entry in (".azure/", ".env", "*.wav"):
            self.assertIn(entry, ignored)

    def test_samples_read_configuration_from_the_environment(self):
        for name in ("voice_client.py", "voice_mic.py"):
            text = (LESSON / name).read_text(encoding="utf-8")
            self.assertIn("FOUNDRY_PROJECT_ENDPOINT", text)
            self.assertNotIn("api_key", text.lower())


if __name__ == "__main__":
    unittest.main()
