"""Talk to a Microsoft Foundry voice agent over the Voice Live WebSocket, without a microphone.

Text mode (the default) types one question and prints what the agent says back.
Audio mode (--wav) streams a recorded question as if it came from a microphone, so Voice Live runs
voice activity detection, speech-to-text and text-to-speech just like a live call.

    python voice_client.py
    python voice_client.py --text "Who should I ask for help?"
    python voice_client.py --wav question.wav --save-audio reply.wav

Setup: run `az login`, then set FOUNDRY_PROJECT_ENDPOINT (see .env.example). The agent name comes from
--agent-name or VOICE_AGENT_NAME. Exit code: 0 success, 1 the conversation failed, 2 setup problem.
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import importlib.util
import json
import os
import sys
import threading
import time
import wave
from collections import Counter
from collections.abc import Callable, Iterator, Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_AGENT = "dev-onboarding-voice"
DEFAULT_QUESTION = "What should I do on day two?"
SAMPLE_RATE = 24_000  # Voice Live audio in this lesson is 16-bit PCM, mono, 24 kHz
BYTES_PER_SECOND = SAMPLE_RATE * 2
GREETING_GRACE_SECONDS = 3.0  # how long to wait for a greeting once the session is configured


class ConfigError(Exception):
    """Something to fix before connecting (exit code 2)."""


class VoiceError(Exception):
    """The conversation failed after connecting (exit code 1)."""


# --- The tool the agent can call. The tool runs here, on your machine, not in the cloud. -------------

CHECKLISTS = {
    1: ["Sign in to your laptop and team chat", "Meet your onboarding buddy", "Clone the main repository"],
    2: ["Run the app and its tests locally", "Read the contribution guide", "Pick a good first issue"],
    3: ["Make a small change on a branch", "Open your first draft pull request", "Ask a teammate for a review"],
    4: ["Address the review comments", "Learn how deployments work", "Shadow the on-call engineer"],
    5: ["Merge your first pull request", "Write down what was confusing", "Plan week two with your manager"],
}


def get_onboarding_checklist(day: int) -> dict[str, Any]:
    if isinstance(day, bool) or not isinstance(day, int) or day not in CHECKLISTS:
        return {"error": "day must be a whole number from 1 to 5"}
    return {"day": day, "items": CHECKLISTS[day]}


TOOLS: dict[str, Callable[..., Any]] = {"get_onboarding_checklist": get_onboarding_checklist}


def run_tool(name: str, arguments: str, tools: Mapping[str, Callable[..., Any]] | None = None) -> str:
    """Run one tool call and return the JSON text to send back.

    It never raises, so the agent can explain a failure instead of the call hanging.
    """
    handler = (TOOLS if tools is None else tools).get(name)
    if handler is None:
        return json.dumps({"error": f"unknown tool {name}"})
    try:
        parsed = json.loads(arguments) if arguments and arguments.strip() else {}
    except ValueError:
        return json.dumps({"error": "arguments were not valid JSON"})
    if not isinstance(parsed, dict):
        return json.dumps({"error": "arguments must be a JSON object"})
    try:
        return json.dumps(handler(**parsed), default=str)
    except TypeError:
        return json.dumps({"error": "wrong arguments for this tool"})
    except Exception as exc:  # report any other failure to the agent instead of dropping the call
        return json.dumps({"error": f"{name} failed ({type(exc).__name__})"})


# --- Collecting what the agent says ------------------------------------------------------------------


@dataclass
class ToolCall:
    call_id: str
    name: str
    arguments: str
    output: str = ""


@dataclass
class Reply:
    """What the agent produced during one turn. Feed it every server event, in order.

    Events are plain mappings: the SDK's typed events and decoded JSON both work.
    """

    keep_audio: bool = True
    audio: bytearray = field(default_factory=bytearray)
    audio_bytes: int = 0
    audio_chunks: int = 0
    heard: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    pending_calls: list[ToolCall] = field(default_factory=list)
    events: Counter = field(default_factory=Counter)
    responses: int = 0
    status: str | None = None
    status_reason: str | None = None
    error: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0
    cost_currency: str = "USD"
    has_cost: bool = False
    input_done_at: float | None = None
    first_audio_at: float | None = None
    _finished: list[str] = field(default_factory=list, init=False, repr=False)
    _partial: dict[str, list[str]] = field(default_factory=dict, init=False, repr=False)

    @property
    def transcript(self) -> str:
        parts = [*self._finished, *("".join(chunks) for chunks in self._partial.values())]
        return " ".join(" ".join(part.split()) for part in parts if part.strip())

    @property
    def seconds_to_first_audio(self) -> float | None:
        if self.input_done_at is None or self.first_audio_at is None:
            return None
        return max(0.0, self.first_audio_at - self.input_done_at)

    def feed(self, event: Mapping[str, Any], now: float) -> None:
        kind = event.get("type") or "unknown"
        self.events[kind] += 1
        if kind == "response.output_audio.delta":
            chunk = base64.b64decode(event.get("delta") or "")
            self.audio_chunks += 1
            self.audio_bytes += len(chunk)
            if self.keep_audio:
                self.audio.extend(chunk)
            if self.first_audio_at is None:
                self.first_audio_at = now
        elif kind == "response.output_audio_transcript.delta":
            self._partial.setdefault(event.get("item_id") or "", []).append(event.get("delta") or "")
        elif kind == "response.output_audio_transcript.done":
            self._partial.pop(event.get("item_id") or "", None)
            self._finished.append(event.get("transcript") or "")
        elif kind == "conversation.item.input_audio_transcription.completed":
            self.heard = " ".join(filter(None, [self.heard, (event.get("transcript") or "").strip()]))
        elif kind == "response.function_call_arguments.done":
            call = ToolCall(event.get("call_id") or "", event.get("name") or "", event.get("arguments") or "")
            self.tool_calls.append(call)
            self.pending_calls.append(call)
        elif kind == "response.done":
            self._finish_response(event.get("response") or {})
        elif kind == "error":
            detail = event.get("error") or {}
            label = detail.get("code") or detail.get("type") or "error"
            self.error = f"{label}: {detail.get('message') or 'no message'}"

    def _finish_response(self, response: Mapping[str, Any]) -> None:
        self.responses += 1
        self.status = response.get("status")
        details = response.get("status_details") or {}
        self.status_reason = details.get("reason") or (details.get("error") or {}).get("message")
        usage = response.get("usage") or {}
        self.input_tokens += usage.get("input_tokens") or 0
        self.output_tokens += usage.get("output_tokens") or 0
        estimate = response.get("estimated_cost") or {}
        amount = estimate.get("amount")
        if isinstance(amount, (int, float)):
            self.cost += amount
            self.has_cost = True
            self.cost_currency = estimate.get("currency") or self.cost_currency


def answer_tool_calls(conn: Any, reply: Reply, tools: Mapping[str, Callable[..., Any]] | None = None) -> bool:
    """Send the result of every pending tool call, then ask the agent to carry on. Returns True if it did."""
    if not reply.pending_calls:
        return False
    for call in reply.pending_calls:
        call.output = run_tool(call.name, call.arguments, tools)
        conn.conversation.item.create(
            item={"type": "function_call_output", "call_id": call.call_id, "output": call.output}
        )
    reply.pending_calls.clear()
    conn.response.create()
    return True


def receive(conn: Any, deadline: float, clock: Callable[[], float] = time.monotonic) -> Mapping[str, Any]:
    remaining = deadline - clock()
    if remaining <= 0:
        raise VoiceError("Timed out waiting for the agent. Raise --timeout if the agent is slow.")
    try:
        return conn.recv(timeout=remaining)
    except TimeoutError:
        raise VoiceError("Timed out waiting for the agent. Raise --timeout if the agent is slow.") from None
    except ConnectionResetError as exc:
        raise VoiceError(f"The connection closed before the agent finished: {exc}") from exc


def check_status(reply: Reply) -> None:
    if reply.error:
        raise VoiceError(reply.error)
    if reply.status != "completed":
        reason = f": {reply.status_reason}" if reply.status_reason else ""
        raise VoiceError(f"The response ended with status '{reply.status}'{reason}")


def read_greeting(
    conn: Any,
    *,
    timeout: float = 60.0,
    grace: float = GREETING_GRACE_SECONDS,
    clock: Callable[[], float] = time.monotonic,
) -> Reply | None:
    """Collect the greeting the service plays when a session starts, so it does not mix with your first turn.

    Returns None when the agent has no greeting: nothing starts within `grace` seconds of session.updated.
    """
    reply = Reply()
    deadline = clock() + timeout
    configured = started = False
    while True:
        wait = deadline - clock()
        if configured and not started:
            wait = min(wait, grace)
        try:
            if wait <= 0:
                raise TimeoutError
            event = conn.recv(timeout=wait)
        except TimeoutError:
            if configured and not started:
                return None
            raise VoiceError("Timed out waiting for the voice session to start.") from None
        except ConnectionResetError as exc:
            raise VoiceError(f"The connection closed before the session started: {exc}") from exc
        reply.feed(event, clock())
        if reply.error:
            raise VoiceError(reply.error)
        kind = event.get("type")
        if kind == "session.updated":
            configured = True
        elif kind == "response.created":
            started = True
        elif kind == "response.done":
            check_status(reply)
            return reply


def collect(
    conn: Any,
    reply: Reply,
    *,
    tools: Mapping[str, Callable[..., Any]] | None = None,
    timeout: float = 60.0,
    clock: Callable[[], float] = time.monotonic,
) -> Reply:
    """Read events until the agent has finished answering, running any tool calls it asks for."""
    deadline = clock() + timeout
    while True:
        event = receive(conn, deadline, clock)
        reply.feed(event, clock())
        if reply.error:
            raise VoiceError(reply.error)
        if event.get("type") != "response.done":
            continue
        check_status(reply)
        if not answer_tool_calls(conn, reply, tools):
            return reply


def send_text(conn: Any, text: str) -> None:
    conn.conversation.item.create(
        item={"type": "message", "role": "user", "content": [{"type": "input_text", "text": text}]}
    )
    conn.response.create()


def stream_pcm(
    conn: Any,
    pcm: bytes,
    reply: Reply | None = None,
    *,
    chunk_ms: int = 100,
    tail_ms: int = 1200,
    realtime: bool = True,
    stop: threading.Event | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> None:
    """Send PCM16 audio paced like a live microphone, then silence so Voice Live notices you stopped talking."""
    size = BYTES_PER_SECOND * chunk_ms // 1000
    stop = stop or threading.Event()

    def pace() -> bool:
        return stop.wait(chunk_ms / 1000) if realtime else stop.is_set()

    for start in range(0, len(pcm), size):
        conn.input_audio_buffer.append(audio=bytes(pcm[start : start + size]))
        if pace():
            return
    if reply is not None:
        reply.input_done_at = clock()
    silence = bytes(size)
    for _ in range(tail_ms // chunk_ms):
        conn.input_audio_buffer.append(audio=silence)
        if pace():
            return


def run_audio_turn(
    conn: Any,
    pcm: bytes,
    reply: Reply,
    *,
    tools: Mapping[str, Callable[..., Any]] | None = None,
    timeout: float = 60.0,
    realtime: bool = True,
    clock: Callable[[], float] = time.monotonic,
) -> Reply:
    """Stream `pcm` on a worker thread while this thread reads the agent's events."""
    stop = threading.Event()
    with ThreadPoolExecutor(max_workers=1, thread_name_prefix="stream-audio") as pool:
        sender = pool.submit(stream_pcm, conn, pcm, reply, realtime=realtime, stop=stop, clock=clock)
        try:
            collect(conn, reply, tools=tools, timeout=timeout, clock=clock)
        except BaseException:
            stop.set()
            raise
        sender.result()
    return reply


def load_wav(path: Path) -> bytes:
    """Read a 24 kHz, 16-bit, mono PCM WAV file. Resampling is left to ffmpeg, which the error message shows."""
    try:
        with wave.open(str(path), "rb") as wav:
            channels, width, rate = wav.getnchannels(), wav.getsampwidth(), wav.getframerate()
            if (channels, width, rate) != (1, 2, SAMPLE_RATE):
                raise ConfigError(
                    f"{path.name} is {rate} Hz, {width * 8}-bit, {channels} channel(s); Voice Live needs "
                    "24 kHz, 16-bit, mono PCM. Convert it with: "
                    "ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav"
                )
            pcm = wav.readframes(wav.getnframes())
    except (OSError, EOFError, wave.Error) as exc:
        raise ConfigError(f"Cannot read {path} as a PCM WAV file: {exc}") from exc
    if not pcm:
        raise ConfigError(f"{path.name} contains no audio.")
    return pcm


def save_wav(path: Path, pcm: bytes) -> None:
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm)


# --- Connecting --------------------------------------------------------------------------------------


@contextlib.contextmanager
def connect(endpoint: str, agent_name: str) -> Iterator[Any]:
    """Open a Voice Live WebSocket to the named agent, signed in as you (az login)."""
    if importlib.util.find_spec("websockets") is None:
        raise ConfigError("The Voice Live client needs the websockets package: pip install -r requirements.txt")
    try:
        from azure.ai.projects import AIProjectClient
        from azure.core.exceptions import ClientAuthenticationError
        from azure.identity import DefaultAzureCredential
    except ImportError as exc:
        raise ConfigError(f"Missing package {exc.name}. Run: pip install -r requirements.txt") from exc
    with contextlib.ExitStack() as stack:
        credential = stack.enter_context(DefaultAzureCredential())
        project = stack.enter_context(AIProjectClient(endpoint=endpoint, credential=credential))
        if not hasattr(project, "voice_agents"):
            raise ConfigError("This azure-ai-projects version has no voice agent client. Install 2.11.0 or later.")
        try:
            conn = stack.enter_context(project.voice_agents.realtime.connect(agent_name=agent_name))
        except ClientAuthenticationError as exc:
            raise ConfigError(f"Could not get an access token: run az login and try again. ({exc.message})") from exc
        except ConnectionError as exc:
            raise VoiceError(f"Could not open the voice connection. {exc}") from exc
        yield conn


def load_environment() -> None:
    """Read a .env file if python-dotenv is installed; real environment variables always win."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()


# --- Command line ------------------------------------------------------------------------------------


def add_connection_arguments(parser: argparse.ArgumentParser) -> None:
    """Add the two options every client shares: which agent to talk to, and in which Foundry project."""
    parser.add_argument(
        "--agent-name",
        default=os.environ.get("VOICE_AGENT_NAME") or DEFAULT_AGENT,
        help=f"the deployed voice agent (default: VOICE_AGENT_NAME, else {DEFAULT_AGENT})",
    )
    parser.add_argument(
        "--endpoint",
        default=os.environ.get("FOUNDRY_PROJECT_ENDPOINT") or os.environ.get("AZURE_AI_PROJECT_ENDPOINT"),
        help="Foundry project endpoint (default: FOUNDRY_PROJECT_ENDPOINT)",
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Talk to a Foundry voice agent without a microphone.")
    add_connection_arguments(parser)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--text", help=f'a typed question (default: "{DEFAULT_QUESTION}")')
    source.add_argument("--wav", type=Path, help="a spoken question: 24 kHz, 16-bit, mono PCM WAV")
    parser.add_argument("--save-audio", type=Path, metavar="PATH", help="write the reply audio to a WAV file")
    parser.add_argument("--timeout", type=float, default=60.0, help="seconds to wait for each step (default: 60)")
    return parser.parse_args(argv)


def describe_audio(num_bytes: int) -> str:
    return f"{num_bytes:,} bytes (about {num_bytes / BYTES_PER_SECOND:.1f} s of 24 kHz, 16-bit, mono audio)"


def compact_json(text: str) -> str:
    try:
        return json.dumps(json.loads(text))
    except ValueError:
        return text


def format_reply(reply: Reply, *, show_heard: bool = False) -> list[str]:
    lines = []
    if show_heard:
        lines.append(f"Heard: {reply.heard or '(nothing)'}")
    for call in reply.tool_calls:
        lines.append(f"Tool call: {call.name}({compact_json(call.arguments)}) -> {compact_json(call.output)}")
    lines.append(f"Agent: {reply.transcript or '(no transcript)'}")
    lines.append(f"  audio: {describe_audio(reply.audio_bytes)} in {reply.audio_chunks} chunks")
    latency = reply.seconds_to_first_audio
    if latency is not None:
        lines.append(f"  time to first audio: {latency:.2f} s after your input (includes any tool call)")
    top = ", ".join(f"{kind} x{count}" for kind, count in reply.events.most_common(4))
    lines.append(f"  events: {sum(reply.events.values())} received ({top})")
    if reply.has_cost:
        lines.append(
            f"  estimated cost reported by the service: about {reply.cost:.4f} {reply.cost_currency} "
            f"({reply.input_tokens} input and {reply.output_tokens} output tokens). An estimate, not a bill."
        )
    return lines


def run(args: argparse.Namespace) -> int:
    if not args.endpoint:
        raise ConfigError("Set FOUNDRY_PROJECT_ENDPOINT (or pass --endpoint) to your Foundry project endpoint.")
    if args.text is not None and not args.text.strip():
        raise ConfigError("--text must not be empty.")
    pcm = load_wav(args.wav) if args.wav else None
    with connect(args.endpoint, args.agent_name) as conn:
        print(f"Connected to voice agent '{args.agent_name}'.", flush=True)
        greeting = read_greeting(conn, timeout=args.timeout)
        if greeting is None:
            print("The agent has no greeting.", flush=True)
        else:
            print(f"Greeting: {greeting.transcript or '(no transcript)'}")
            print(f"  audio: {describe_audio(greeting.audio_bytes)}", flush=True)
        reply = Reply()
        if pcm is None:
            question = args.text or DEFAULT_QUESTION
            print(f"\nYou (typed): {question}", flush=True)
            send_text(conn, question)
            reply.input_done_at = time.monotonic()
            collect(conn, reply, timeout=args.timeout)
        else:
            print(f"\nYou (spoken): streaming {args.wav.name} in real time...", flush=True)
            run_audio_turn(conn, pcm, reply, timeout=args.timeout)
    print("\n".join(format_reply(reply, show_heard=pcm is not None)))
    if not reply.audio_bytes:
        raise VoiceError("The agent finished without any audio. Check that its output includes the audio modality.")
    if args.save_audio:
        save_wav(args.save_audio, bytes(reply.audio))
        print(f"  saved reply audio to {args.save_audio}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")  # transcripts contain curly quotes
    load_environment()
    args = parse_args(argv)
    try:
        return run(args)
    except ConfigError as exc:
        print(f"Setup problem: {exc}", file=sys.stderr)
        return 2
    except VoiceError as exc:
        print(f"Voice session failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
