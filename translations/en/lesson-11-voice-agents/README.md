# Lesson 11: Give your agent a voice with Foundry voice agents

> **Status (checked against Microsoft Learn on 10 December 2026).** Microsoft Foundry **voice agents are
> generally available (GA)**. A few pieces around them are still **preview**: GPT-Live voice agents
> (`sub_protocol: live`), the `microsoft-realtime-flash-1` model, SIP bindings, telephony campaigns,
> post-call delivery, inline subagents, and WebRTC. This lesson uses only the GA path and marks every
> preview piece. *Preview* means no service-level agreement, features can change, and Microsoft does
> not recommend it for production.

> **What is validated.** Run live on 10 December 2026 against a throwaway Foundry project:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), creating the managed
> voice agent, and `voice_client.py` with `--text` and `--wav` (greeting, tool call, transcript and audio
> back). **Not run:** `azd deploy` to completion (see the last section), the microphone client, the
> hosted-wrapper path and the playground. The offline tests run in CI with no Azure account.

In [Lesson 2](../lesson-2-agent-development/README.md) you built text agents. Many real users do not
want to type: they want to talk, hands-free, and hear an answer in under a second. A **voice agent**
does exactly that. In this lesson you create one with a single `azd` command, deploy it, and hold a
conversation with it from Python **without a microphone**.

## What you will learn

- How a voice agent differs from the text agents you built before.
- The two ways to run one: **managed** (Foundry hosts everything) or a **hosted wrapper** (your code
  generates the answers).
- What the realtime model, voice, turn detection and transcription settings do.
- How a client connects over a WebSocket, and the order of events you see in a conversation.
- How to test with typed text or a recorded audio file, and (optionally) with a microphone.
- Latency, cost, region and security basics.

## Prerequisites

1. [Lesson 2](../lesson-2-agent-development/README.md) (you know what an agent, instructions and a tool are).
2. A Microsoft Foundry project in a region where voice agents are available (see
   [supported regions](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   and the **Models** page of your project).
3. The **Foundry User** role on the project (it lets you create and call agents).
4. Azure CLI signed in (`az login`), **Azure Developer CLI (`azd`) 1.37.0 or later** with the
   `azure.ai.agents` extension **1.0.0 or later** (the lesson was run with azd 1.40.2 and extension 1.3.1), and
   **Python 3.12 or later**.
5. **Cost note.** Voice agents bill for realtime model input and output (audio tokens), speech
   recognition for the transcript, and any phone or avatar features you add. A short test conversation
   costs cents; leaving a session open does not. See
   [Pricing for voice-based agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Set up Python from the lesson folder:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. Voice agent or text agent?

A **voice agent** is a Foundry agent whose runtime is a live **speech-to-speech** session instead of a
request and response. Audio flows in both directions over one open connection. Foundry runs the
session through **Voice Live**, the service that handles speech recognition, **turn taking** (knowing
when you stopped talking), the model, and speech synthesis.

| | Text agent (Lesson 2) | Voice agent |
|---|---|---|
| Input and output | Text, one request and one response | Streaming audio both ways (text works too) |
| Connection | HTTPS (Responses API) | One WebSocket per conversation |
| Who decides when a turn ends | You (you send a message) | The service (turn detection) |
| Can the user interrupt? | No | Yes (barge-in) |
| Test with `azd ai agent invoke` | Yes | **No.** It is not a voice client. Use the playground or a Voice Live client such as this lesson's |
| Interaction mode | Changeable | **Fixed at creation.** To switch, create another agent |

Two **architectures** exist. The service picks one from the model you select:

| Architecture | Flow | Choose it when |
|---|---|---|
| **Native speech-to-speech** (realtime model) | audio in, model, audio out | You want the most natural and lowest-latency conversation. This lesson uses it |
| **Cascaded** | speech recognition, text model, speech synthesis | You need a text model, full control of transcription or Azure voices, and accept more latency |

## 2. Managed or hosted wrapper?

| Option | What runs your logic | Status | Use it when |
|---|---|---|---|
| **Managed voice agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. No code, no container, **no model deployment of your own** | GA | Instructions plus tools are enough. **This lesson** |
| Managed voice agent with your own model (`modelType: self_deployed`) | Foundry, on a deployment you created | GA | You must use your own deployment (quota, compliance, a cascaded text model) |
| **Hosted voice wrapper** (`conversationEngine: { type: hosted_agent }`) | Your hosted agent ([Lesson 4](../lesson-4-agentdeployment/README.md)) generates the answer text; a voice wrapper adds speech | Check the Learn article: parts of it are marked preview | Your logic needs custom code, such as a framework or private data access |

Both managed options give you the same client experience. The hosted wrapper adds two services in one
`azure.yaml` (the hosted target and a voice wrapper that points at it with `conversationEngine`). This lesson
does not deploy it; start from the
[Learn walkthrough](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. The settings that shape a conversation

| Setting | What it does | In this lesson |
|---|---|---|
| **Model** (`model.id`) | The realtime speech model. With `modelType: managed`, the **service** hosts it | `gpt-realtime-2.1` |
| **Voice** (`voice`, or `audio.output.voice`) | How the agent sounds. Azure standard voices such as `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turn detection** (`audio.input.turnDetection`) | When the caller has finished speaking. On by default. Types include `server_vad` (silence based), `semantic_vad` and the Azure semantic types | Default |
| **Transcription** (`audio.input.transcription`) | Text of what the caller said, for logs and display. A model *name* such as `azure-speech`, not a deployment | Default |
| **Greeting** (`greeting`) | What the agent says when a session starts | A template |
| **Instructions** | Voice prompts are short: personality, environment ("on a call"), tone, goal, guardrails | See `azure.yaml` |
| **Tools** (`tools`) | Functions the agent can call. Your client runs a `function` tool and returns the result | `get_onboarding_checklist` |
| **Audio format** | 24 kHz, 16-bit mono PCM by default | Same |

Open `azure.yaml` in this folder. Everything above that you set is one service block, with no code.
Learn calls the full list of advanced fields
[Configure a voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Choose the model with the retirement schedule open.** Realtime models retire on a published
> schedule. On 10 December 2026 Learn listed `gpt-realtime` (2025-08-28) retiring on 2 March 2027 (replacement
> `gpt-realtime-2.1`), `gpt-realtime-mini` on 15 June 2027 (replacement `gpt-realtime-2.1-mini`) and
> `gpt-live-1` on 10 September 2027 (replacement `gpt-live-1.1`). The `azd` help still shows
> `gpt-realtime` as its default, so this lesson sets `gpt-realtime-2.1` explicitly. Check the
> [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> before you build. The course policy of `gpt-5.1` for text agents does not apply to realtime models. They
> are separate model families with their own dates.

## 4. Create and deploy the voice agent

`azd ai agent init --kind prompt-voice` creates the manifest for you. This repository already includes the
result with Dev Buddy's instructions, greeting and tool, so you can skip `init` and use `azure.yaml` as it is.
To see what `init` generates, run it in an empty scratch folder:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

The command writes `kind: prompt-voice`, `modelType: managed`, `model.id` and `voice`. The `--voice`
flag is only for **new** voice agents: to change a voice later, edit `azure.yaml`. Note that `init` against an
existing project also writes the project endpoint into `azure.yaml`. Do not commit that file with your real
endpoint in it.

To deploy this lesson's agent, copy `azure.yaml` into an empty folder, then run `azd ai agent init`
and choose your project, or point at a project you already have. The steps below assume you are inside a
folder whose `azure.yaml` defines the `dev-onboarding-voice` service and an azd environment:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` is only needed when the project does not exist yet; if you reuse an existing project,
skip it. In the endpoint output look for `endpoints.voice` ending in `/endpoint/protocols/voice?api-version=v1`.
That is the WebSocket address of the voice protocol.

## 5. Connect from Python without a microphone

`voice_client.py` opens a Voice Live WebSocket to your agent using the Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) and your own sign-in
(`DefaultAzureCredential`). It needs only the project endpoint and the agent name:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

The client prints the greeting, runs your question, answers any tool call locally, and prints the transcript,
how much audio came back, the time to first audio, and the event types it received. To make it hear a recorded
question as if from a microphone, pass a 24 kHz, 16-bit, mono WAV file with `--wav question.wav`; the client
streams it at real-time speed, followed by a second of silence so turn detection notices you stopped.

### The event flow

You do not need to memorise the protocol, but knowing the order helps you debug:

| Step | Event (server to client unless noted) | Meaning |
|---|---|---|
| 1 | `session.created`, `session.updated` | The session opened with your agent's settings |
| 2 | `response.created`, then `response.output_audio.delta` and `response.output_audio_transcript.*` | The greeting plays |
| 3 | `conversation.item.create` and `response.create` (client to server) | You send a typed turn. With audio you send `input_audio_buffer.append` instead |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turn detection saw you start and stop speaking (audio only) |
| 5 | `conversation.item.input_audio_transcription.completed` | The text of what you said |
| 6 | `response.function_call_arguments.done` | The agent wants your tool. You reply with a `function_call_output` item and `response.create` |
| 7 | `response.output_audio.delta` (many), `response.output_audio_transcript.done` | The spoken answer, in small chunks you play as they arrive |
| 8 | `response.done` | The turn ended. `status` is `completed`, or says why not |

Everything is JSON text on one WebSocket; audio is base64 inside `delta`. In a browser you would use
the same events, which is why the SDK exposes them as typed objects.

## 6. Optional: use a microphone

`voice_mic.py` streams your microphone to the agent and plays the answer, with barge-in (when you speak,
queued audio is dropped). Use a headset so the agent does not hear itself.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> This step is **optional and not validated** in this course: the test machine had no audio hardware. If
> it misbehaves, test the same agent in the Foundry portal playground (**Build > Agents >** your agent **> Open
> in playground**) to separate a client problem from an agent problem.

## 7. Latency, cost, regions and security

- **Latency.** Natural conversation needs the first audio in well under a second. The client prints
  *time to first audio*. Tool calls add to it, so keep tools fast, and use an interim response (a short
  "one moment") for slow ones. A cascaded architecture adds a hop per stage.
- **Cost.** Charges follow audio tokens and the speech services, so a long silent session still
  costs. Close sessions you no longer need. The `response.done` event can include an estimated cost that
  the client prints. Treat it as an estimate, not a bill.
- **Regions and models.** Availability depends on the project region, model, voice and subscription.
  Check the portal's **Models** page, not only this lesson.
- **Security.** Never put keys or tokens in a web page or a mobile app. The Python client signs in with
  your Microsoft Entra ID identity. A browser app should get a short-lived credential from **your own
  back end**, which holds the identity and the Foundry User role. Do not log full audio or transcripts: a
  voice can identify a person, which is why `.gitignore` excludes `*.wav`.
- **Guardrails.** Say in your instructions that the agent must not ask for passwords or tokens, as this
  lesson's instructions do, and add a content-safety policy as in [Lesson 5](../lesson-5-hosted-agents-production/README.md).

## 8. Clean up

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Add `--force` because an agent with live or recent sessions will not delete otherwise. Delete the local
`reply.wav` files. If `azd` created a dedicated project for you, `azd down` removes the **whole resource
group**: never run it against a project you share.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `azd ai agent invoke` says it cannot start a voice conversation | Voice agents are not text agents | Use `voice_client.py` or the playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | The variable is missing | Set it to the project endpoint (with `/api/projects/<project>`) |
| `Could not get an access token` | Not signed in | Run `az login` |
| `403` or a permission error on connect | Missing role | Ask for **Foundry User** on the project |
| Model or voice is rejected at deploy time | Not available in your region | Pick another model or voice on the portal's **Models** page, or another region |
| `needs 24 kHz, 16-bit, mono PCM` | Wrong WAV format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| The agent finishes without audio | Audio output modality removed | Keep `outputModalities` as default or include `audio` |
| No transcript of what you said | Transcription disabled | Set `audio.input.transcription.model` to `azure-speech` |
| The agent keeps answering itself | Speakers feed the microphone | Wear a headset |
| `Timed out waiting for the agent` | Slow tool or capacity | Raise `--timeout`, check the tool |

## What is validated

Checked live, with `azure-ai-projects` 2.11.0 and the managed model `gpt-realtime-2.1` (no model
deployment of your own was needed):

- **`azd ai agent init`** with `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  produced the manifest shape used here (`modelType: managed`, `model.id`, top-level `voice`). It writes
  your real project endpoint into the generated `azure.yaml`, so do not commit that file.
- **`azd deploy`** accepted the manifest and reached "Deploying voice agent", but on the test machine it
  failed three times with `AzureDeveloperCLICredential: exit status 1`: a slow `az` token request outran
  azd's short sign-in timeout. We created the same agent version with the Python SDK instead
  (`agents.create_version` with the same model, instructions, greeting and tool). If you see this error,
  warm up with `az account get-access-token`, then retry. This course did not confirm a clean azd deploy.
- **`--text "What should I do on day two?"`**: the greeting arrived as audio (about 9 s), the agent called
  `get_onboarding_checklist` with `{"day": 2}`, read the three items back, and streamed about 14 s of audio
  with a transcript. Time to first audio was 0.78 s including the tool call. About 120 events, mainly
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` and `response.output_item.added`. The service reported about
  0.013 USD for the turn (an estimate).
- **`--wav`** with a 24 kHz mono file streamed in real time: the agent answered and called the tool
  (first audio at 1.5 s), but the client printed `Heard: (nothing)`, so no input transcript came back in
  that run. Treat the transcript of your own speech as unconfirmed.
- Cleanup: the agent was deleted with force, and a listing afterwards showed none left.

## Sources

- [Quickstart: Create a voice-based prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configure a voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agents in Microsoft Foundry (voice agents, GA and preview features)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Deploy a hosted voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Pricing for voice-based agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Supported regions and limits](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Next steps

- Back to [Lesson 2: build agents](../lesson-2-agent-development/README.md).
- Next, [Lesson 12: monitor agents in production](../lesson-12-production-monitoring/README.md). Voice
  charts such as connection latency need Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
This document has been translated using AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). While we strive for accuracy, please be aware that automated translations may contain errors or inaccuracies. The original document in its native language should be considered the authoritative source. For critical information, professional human translation is recommended. We are not liable for any misunderstandings or misinterpretations arising from the use of this translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->