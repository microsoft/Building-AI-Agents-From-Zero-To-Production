"""Talk to a Microsoft Foundry voice agent with your microphone and speakers (optional).

    pip install -r requirements-mic.txt
    python voice_mic.py

Wear a headset. Without one, the agent hears its own voice through your speakers and interrupts itself.
Press Ctrl+C to hang up. This client is NOT validated in this course: it needs audio hardware, which the
course's test machine did not have. Use voice_client.py to check your agent without a microphone first.

Setup is the same as voice_client.py: run `az login` and set FOUNDRY_PROJECT_ENDPOINT and VOICE_AGENT_NAME.
Exit code: 0 hung up normally, 1 the conversation failed, 2 setup problem.
"""

from __future__ import annotations

import argparse
import base64
import queue
import sys
import threading
import time

import voice_client as vc

BLOCK_MS = 100


def load_sounddevice():
    try:
        import sounddevice
    except (ImportError, OSError) as exc:  # OSError: PortAudio is missing
        raise vc.ConfigError(
            f"Cannot load the sounddevice package ({exc}). Run: pip install -r requirements-mic.txt "
            "(on Linux install your distribution's PortAudio package first)."
        ) from exc
    return sounddevice


def send_microphone(conn, sd, stop: threading.Event) -> None:
    """Read the microphone in 100 ms blocks and stream each block to the agent."""
    frames = vc.SAMPLE_RATE * BLOCK_MS // 1000
    with sd.RawInputStream(samplerate=vc.SAMPLE_RATE, channels=1, dtype="int16", blocksize=frames) as mic:
        while not stop.is_set():
            data, _overflowed = mic.read(frames)
            conn.input_audio_buffer.append(audio=bytes(data))


def play_replies(sd, audio: "queue.Queue[bytes | None]", stop: threading.Event) -> None:
    with sd.RawOutputStream(samplerate=vc.SAMPLE_RATE, channels=1, dtype="int16") as speaker:
        while not stop.is_set():
            try:
                chunk = audio.get(timeout=0.2)
            except queue.Empty:
                continue
            if chunk:
                speaker.write(chunk)


def converse(conn, sd) -> None:
    stop = threading.Event()
    audio: "queue.Queue[bytes | None]" = queue.Queue()
    turn = vc.Reply(keep_audio=False)
    threads = [
        threading.Thread(target=send_microphone, args=(conn, sd, stop), daemon=True),
        threading.Thread(target=play_replies, args=(sd, audio, stop), daemon=True),
    ]
    for thread in threads:
        thread.start()
    print("Listening. Speak when you are ready; press Ctrl+C to hang up.", flush=True)
    try:
        while True:
            event = conn.recv(timeout=3600)
            kind = event.get("type")
            if kind == "response.output_audio.delta":
                audio.put(base64.b64decode(event.get("delta") or ""))
            elif kind == "input_audio_buffer.speech_started":
                # The caller interrupted: drop the audio that has not played yet.
                while not audio.empty():
                    audio.get_nowait()
            elif kind == "conversation.item.input_audio_transcription.completed":
                print(f"You:   {(event.get('transcript') or '').strip()}", flush=True)
            elif kind == "response.output_audio_transcript.done":
                print(f"Agent: {event.get('transcript') or ''}", flush=True)
            turn.feed(event, time.monotonic())
            if kind == "response.done":
                if turn.error:
                    raise vc.VoiceError(turn.error)
                vc.answer_tool_calls(conn, turn)
                turn = vc.Reply(keep_audio=False)
    finally:
        stop.set()
        for thread in threads:
            thread.join(timeout=2)


def main(argv: list[str] | None = None) -> int:
    vc.load_environment()
    parser = argparse.ArgumentParser(description="Talk to a Foundry voice agent with a microphone.")
    vc.add_connection_arguments(parser)
    args = parser.parse_args(argv)
    try:
        if not args.endpoint:
            raise vc.ConfigError("Set FOUNDRY_PROJECT_ENDPOINT (or pass --endpoint) to your project endpoint.")
        sd = load_sounddevice()
        with vc.connect(args.endpoint, args.agent_name) as conn:
            print(f"Connected to voice agent '{args.agent_name}'.", flush=True)
            converse(conn, sd)
    except KeyboardInterrupt:
        print("\nHung up.")
        return 0
    except vc.ConfigError as exc:
        print(f"Setup problem: {exc}", file=sys.stderr)
        return 2
    except (vc.VoiceError, ConnectionError) as exc:
        print(f"Voice session failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
