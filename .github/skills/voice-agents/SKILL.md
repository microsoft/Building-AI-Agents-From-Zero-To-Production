---
name: voice-agents
description: >-
  Help a learner build, deploy and test a Microsoft Foundry voice agent (a real-time speech-to-speech
  agent) with azd and a Voice Live WebSocket client. Use for Lesson 11 tasks: azure.yaml with
  kind prompt-voice, realtime model choice, voice, turn detection, testing without a microphone,
  and voice agent security.
---

# Foundry voice agents (GA, with some preview pieces)

Guidance for creating a managed voice agent and talking to it from code (Lesson 11).

## Guardrails (always apply)
- Voice agents are **GA**. Still **preview**: GPT-Live (`sub_protocol: live`), `microsoft-realtime-flash-1`,
  SIP, telephony campaigns, post-call delivery, inline subagents and WebRTC. Say so when advising on them.
- Realtime models are **not** `gpt-5.1`. Choose from Learn's model retirement schedule and re-check it:
  `gpt-realtime` retires 2 March 2027 (use `gpt-realtime-2.1`). Set `--model` explicitly because the azd default
  is the older name. Never write retired `gpt-4*` model names, including older transcription models; use
  `azure-speech` for transcription.
- `azd ai agent invoke` is **not** a voice client. Test with `voice_client.py` or the portal playground.
- Never expose keys to a browser. Use Entra ID credentials; a browser app gets short-lived credentials from
  the learner's own back end.
- Never commit the project endpoint that `azd ai agent init` writes into `azure.yaml`, `.azure/`, or recorded
  `.wav` files. Use placeholders such as `<project-endpoint>`.
- Terminology: **Microsoft Foundry**, **Voice Live**, **voice agent**; not "Azure AI Foundry".

## Concepts a learner should grasp
1. **Voice vs text agent.** One WebSocket per conversation, streaming audio, service-side turn detection,
   barge-in. The interaction mode cannot be changed after creation.
2. **Managed vs hosted wrapper.** `modelType: managed` needs no model deployment; `self_deployed` uses
   the learner's deployment; `conversationEngine: hosted_agent` puts a voice wrapper over a hosted agent.
3. **Settings.** `model.id`, `voice`, `audio.input.turnDetection`, `audio.input.transcription`, `greeting`,
   `tools`, 24 kHz PCM audio.
4. **Event flow.** `session.updated`, `response.created`, `response.output_audio.delta`,
   `response.output_audio_transcript.done`, `response.function_call_arguments.done`, `response.done`.

## Worked example in this repo
- `lesson-11-voice-agents/azure.yaml`: managed `prompt-voice` agent with a greeting and one function tool.
- `lesson-11-voice-agents/voice_client.py`: no-microphone client (typed text or a WAV file), runs the tool
  locally, prints transcript, audio size, latency and event counts.
- `lesson-11-voice-agents/voice_mic.py`: optional microphone and speaker client (not validated).

## How to help
- Start with the decision: managed, own-model or hosted wrapper.
- For connection failures check, in order: `az login`, the project endpoint, the **Foundry User** role,
  the agent name, and model/voice availability in the region.
- For "no audio", check the output modalities; for "no transcript", check input transcription.
- Remind the learner to delete the agent (`azd ai agent delete <name> --force`) when finished.

## Validate
- Offline: `python -m unittest -v tests.test_voice_agents` from the repository root (manifest, README
  commands, event handling against fixtures, secret scan).
- CI also runs `azd ai agent doctor --local-only` on the manifest. Live checks need a Foundry project.

## References
- `lesson-11-voice-agents/README.md`
- [Quickstart: voice-based prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configure a voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
