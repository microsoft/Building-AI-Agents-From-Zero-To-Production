# Lesson 11: Give your agent voice with Foundry voice agents

> **Status (we don check am against Microsoft Learn on 10 December 2026).** Microsoft Foundry **voice agents
> dey generally available (GA)**. Some things around dem still dey **preview**: GPT-Live voice agents
> (`sub_protocol: live`), the `microsoft-realtime-flash-1` model, SIP bindings, telephony campaigns,
> post-call delivery, inline subagents, and WebRTC. This lesson dey use only the GA path and mark every
> preview feature. *Preview* mean say no service-level agreement dey, features fit change, and Microsoft no
> recommend am for production.

> **Wetin we validate.** Run live on 10 December 2026 against one temporary Foundry project:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), to create the managed
> voice agent, and `voice_client.py` wit `--text` and `--wav` (greeting, tool call, transcript and audio
> back). **No run:** `azd deploy` reach the end (see the last section), the microphone client, the
> hosted-wrapper path and the playground. The offline tests dey run for CI without Azure account.

For [Lesson 2](../lesson-2-agent-development/README.md) you build text agents. Plenty real users no
want type: dem wan talk without using hand, and hear answer in less than one second. One **voice agent**
dey do exactly dat. For this lesson, you go create one with one `azd` command, deploy am, then get
conversation wit am from Python **without microphone**.

## Wetin you go learn

- How voice agent dey different from the text agents wey you build before.
- The two ways to run one: **managed** (Foundry dey host everything) or one **hosted wrapper** (your code
  dey generate the answers).
- Wetin realtime model, voice, turn detection and transcription settings dey do.
- How client dey connect through WebSocket, and the order of events wey you go see for conversation.
- How to test with typed text or recorded audio file, and (if you want) with microphone.
- Basic things about latency, cost, region and security.

## Wetin you need before you start

1. [Lesson 2](../lesson-2-agent-development/README.md) (you sabi wetin agent, instructions and tool be).
2. One Microsoft Foundry project for region wey voice agents dey available (see
   [regions wey dem support](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   and the **Models** page for your project).
3. The **Foundry User** role for the project (e allow you create and call agents).
4. You don sign in for Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 or newer** with the
   `azure.ai.agents` extension **1.0.0 or newer** (we run the lesson with azd 1.40.2 and extension 1.3.1), and
   **Python 3.12 or newer**.
5. **Cost note.** Voice agents dey charge for realtime model input and output (audio tokens), speech
   recognition for the transcript, and any phone or avatar features wey you add. One short test conversation
   costs small change; leaving session open no cost. See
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

## 1. Voice agent abi text agent?

A **voice agent** na Foundry agent wey im runtime be live **speech-to-speech** session instead of
request and response. Audio dey flow both ways through one connection wey dey open. Foundry dey run the
session through **Voice Live**, the service wey dey handle speech recognition, **turn taking** (to know
when you don stop to talk), the model, and speech synthesis.

| | Text agent (Lesson 2) | Voice agent |
|---|---|---|
| Input and output | Text, one request and one response | Audio dey stream both ways (text sef dey work) |
| Connection | HTTPS (Responses API) | One WebSocket for each conversation |
| Who dey decide when turn go end | You (you send message) | The service (turn detection) |
| User fit interrupt? | No | Yes (barge-in) |
| Test with `azd ai agent invoke` | Yes | **No.** E no be voice client. Use the playground or Voice Live client like the one for this lesson |
| Interaction mode | Fit change | **Dem set am when dem create am.** To change am, create another agent |

Two **architectures** dey exist. The service dey choose one based on the model wey you select:

| Architecture | How e work | Choose am when |
|---|---|---|
| **Native speech-to-speech** (realtime model) | audio in, model, audio out | You want conversation wey sound natural pass and get the lowest latency. This lesson dey use am |
| **Cascaded** | speech recognition, text model, speech synthesis | You need text model, full control of transcription or Azure voices, and you no mind more latency |

## 2. Managed abi hosted wrapper?

| Option | Wetin dey run your logic | Status | Use am when |
|---|---|---|---|
| **Managed voice agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. No code, no container, **you no need deploy your own model** | GA | Instructions plus tools dey enough. **This lesson** |
| Managed voice agent with your own model (`modelType: self_deployed`) | Foundry, on deployment wey you create | GA | You must use your own deployment (quota, compliance, cascaded text model) |
| **Hosted voice wrapper** (`conversationEngine: { type: hosted_agent }`) | Your hosted agent ([Lesson 4](../lesson-4-agentdeployment/README.md)) dey generate the answer text; voice wrapper dey add speech | Check the Learn article: dem mark some parts as preview | Your logic need custom code, like framework or private data access |

Both managed options give you the same client experience. The hosted wrapper dey add two services inside one
`azure.yaml` (the hosted target and voice wrapper wey point to am with `conversationEngine`). This lesson
no deploy am; start from the
[Learn walkthrough](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Settings wey shape conversation

| Setting | Wetin e do | For this lesson |
|---|---|---|
| **Model** (`model.id`) | The realtime speech model. With `modelType: managed`, the **service** dey host am | `gpt-realtime-2.1` |
| **Voice** (`voice`, or `audio.output.voice`) | How the agent sound. Azure standard voices like `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turn detection** (`audio.input.turnDetection`) | When the caller don finish talking. E dey on by default. Types include `server_vad` (silence based), `semantic_vad` and the Azure semantic types | Default |
| **Transcription** (`audio.input.transcription`) | Text of wetin the caller talk, for logs and display. One model *name* like `azure-speech`, no be deployment | Default |
| **Greeting** (`greeting`) | Wetin the agent talk when session start | One template |
| **Instructions** | Voice prompts dey short: personality, environment ("on a call"), tone, goal, guardrails | See `azure.yaml` |
| **Tools** (`tools`) | Functions wey agent fit call. Your client dey run one `function` tool and return the result | `get_onboarding_checklist` |
| **Audio format** | 24 kHz, 16-bit mono PCM by default | Same |

Open `azure.yaml` inside this folder. Everything wey you set above dey inside one service block, without code.
Learn dey call the full list of advanced fields
[Configure a voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Choose the model with the retirement schedule open.** Realtime models dey retire according to published
> schedule. On 10 December 2026, Learn list `gpt-realtime` (2025-08-28) wey go retire on 2 March 2027 (replacement
> `gpt-realtime-2.1`), `gpt-realtime-mini` on 15 June 2027 (replacement `gpt-realtime-2.1-mini`) and
> `gpt-live-1` on 10 September 2027 (replacement `gpt-live-1.1`). The `azd` help still show
> `gpt-realtime` as im default, so this lesson dey set `gpt-realtime-2.1` explicitly. Check the
> [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> before you build. The course policy wey dey cover `gpt-5.1` text agents no apply to realtime models. Dem
> be separate model families with their own dates.

## 4. Create and deploy the voice agent

`azd ai agent init --kind prompt-voice` dey create the manifest for you. This repository already get the
result with Dev Buddy instructions, greeting and tool, so you fit skip `init` and use `azure.yaml` as e be.
To see wetin `init` dey generate, run am inside empty scratch folder:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

The command dey write `kind: prompt-voice`, `modelType: managed`, `model.id` and `voice`. The `--voice`
flag na only for **new** voice agents: to change voice later, edit `azure.yaml`. Note say `init` against an
existing project dey also write the project endpoint inside `azure.yaml`. No commit that file with your real
endpoint inside am.

To deploy the agent for this lesson, copy `azure.yaml` inside empty folder, then run `azd ai agent init`
and choose your project, or point am to project wey you already get. The steps below assume say you dey inside
folder wey `azure.yaml` dey define the `dev-onboarding-voice` service and one azd environment:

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

`azd provision` na only wetin you need when the project never exist; if you dey reuse existing project,
skip am. For the endpoint output, find `endpoints.voice` wey end with `/endpoint/protocols/voice?api-version=v1`.
Na the WebSocket address for the voice protocol.

## 5. Connect from Python without microphone

`voice_client.py` dey open Voice Live WebSocket to your agent with the Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) and your own sign-in
(`DefaultAzureCredential`). E only need the project endpoint and agent name:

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

The client dey print the greeting, run your question, answer any tool call locally, and print the transcript,
how much audio come back, time to first audio, and the event types wey e receive. To make am hear recorded
question like say e come from microphone, pass 24 kHz, 16-bit, mono WAV file with `--wav question.wav`; the client
dey stream am at real-time speed, then add one second of silence so turn detection go notice say you don stop.

### The event flow

You no need memorize the protocol, but if you know the order e go help you debug:

| Step | Event (server to client, unless we talk otherwise) | Meaning |
|---|---|---|
| 1 | `session.created`, `session.updated` | The session open with your agent settings |
| 2 | `response.created`, then `response.output_audio.delta` and `response.output_audio_transcript.*` | The greeting play |
| 3 | `conversation.item.create` and `response.create` (client to server) | You send typed turn. If na audio, send `input_audio_buffer.append` instead |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turn detection notice when you start and stop to talk (audio only) |
| 5 | `conversation.item.input_audio_transcription.completed` | The text of wetin you talk |
| 6 | `response.function_call_arguments.done` | The agent want your tool. You reply with `function_call_output` item and `response.create` |
| 7 | `response.output_audio.delta` (plenty), `response.output_audio_transcript.done` | The spoken answer, in small chunks wey you play as dem arrive |
| 8 | `response.done` | The turn don end. `status` na `completed`, or e explain why not |

Evri tin na JSON text for one WebSocket; audio dey inside as base64 `delta`. For browser, you go use
di same events, na why SDK dey show dem as typed objects.

## 6. Optional: use microphone

`voice_mic.py` dey stream wetin your microphone pick to di agent and play di answer, and e fit cut in (when you talk,
audio wey dey queue go drop). Use headset so di agent no go hear itself.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dis step na **optional and dem no validate am** for dis course: di test machine no get audio hardware. If
> e no dey work well, test di same agent for Foundry portal playground (**Build > Agents >** your agent **> Open
> for playground**) to know whether na client problem or agent problem.

## 7. Latency, cost, regions and security

- **Latency.** Natural conversation need di first audio to come out well under one second. Di client dey print
  *time to first audio*. Tool calls dey add to am, so make tools fast, and use interim response (wey short like
  "one moment") for slow ones. Cascaded architecture add one hop for each stage.
- **Cost.** Charges dey follow audio tokens and speech services, so even long session wey no get sound still
  dey cost money. Close sessions wey you no need again. Di `response.done` event fit include estimated cost wey
  di client dey print. See am as estimate, no be bill.
- **Regions and models.** Availability depend on project region, model, voice and subscription.
  Check di portal **Models** page, no be only dis lesson.
- **Security.** No ever put keys or tokens for web page or mobile app. Di Python client dey sign in with
  your Microsoft Entra ID identity. Browser app suppose get credential wey no go last long from **your own
  back end**, wey hold di identity and Foundry User role. No log full audio or transcripts: person fit
  identify somebody from voice, na why `.gitignore` dey exclude `*.wav`.
- **Guardrails.** Talk for your instructions say di agent no suppose ask for passwords or tokens, as
  di instructions for dis lesson do, and add content-safety policy like [Lesson 5](../lesson-5-hosted-agents-production/README.md).

## 8. Clean up

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Add `--force` because agent wey get live or recent sessions no go delete if you no do am. Delete di local
`reply.wav` files. If `azd` create special project for you, `azd down` go remove di **whole resource
group**: no ever run am against project wey you dey share.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `azd ai agent invoke` dey talk say e no fit start voice conversation | Voice agents no be text agents | Use `voice_client.py` or di playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Di variable no dey there | Set am to di project endpoint (with `/api/projects/<project>`) |
| `Could not get an access token` | You never sign in | Run `az login` |
| `403` or permission error when e dey connect | Role no dey | Ask for **Foundry User** for di project |
| Dem reject model or voice during deployment | E no dey available for your region | Choose another model or voice for di portal **Models** page, or another region |
| `needs 24 kHz, 16-bit, mono PCM` | WAV format no correct | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Di agent finish without audio | Dem remove audio output modality | Keep `outputModalities` as default or include `audio` |
| No transcript of wetin you talk | Dem disable transcription | Set `audio.input.transcription.model` to `azure-speech` |
| Di agent dey answer itself again and again | Speakers dey send sound enter microphone | Wear headset |
| `Timed out waiting for the agent` | Tool slow or capacity no dey enough | Increase `--timeout`, check di tool |

## Wetin dem validate

Dem check am live, with `azure-ai-projects` 2.11.0 and di managed model `gpt-realtime-2.1` (no model
deployment of your own need):

- **`azd ai agent init`** with `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  produce di manifest shape wey dem use here (`modelType: managed`, `model.id`, top-level `voice`). E write
  your real project endpoint inside di generated `azure.yaml`, so no commit dat file.
- **`azd deploy`** accept di manifest and reach "Deploying voice agent", but for di test machine e
  fail three times with `AzureDeveloperCLICredential: exit status 1`: slow `az` token request pass
  azd short sign-in timeout. We create di same agent version with Python SDK instead
  (`agents.create_version` with di same model, instructions, greeting and tool). If you see dis error,
  warm am up with `az account get-access-token`, then try again. Dis course no confirm clean azd deploy.
- **`--text "What should I do on day two?"`**: di greeting come as audio (around 9 s), di agent call
  `get_onboarding_checklist` with `{"day": 2}`, read di three items back, and stream around 14 s of audio
  with transcript. Time to first audio na 0.78 s, including di tool call. Around 120 events, mostly
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` and `response.output_item.added`. Di service report around
  0.013 USD for di turn (na estimate).
- **`--wav`** with 24 kHz mono file wey stream in real time: di agent answer and call di tool
  (first audio na 1.5 s), but di client print `Heard: (nothing)`, so input transcript no come back for
  dat run. No treat transcript of your own speech as confirmed.
- Cleanup: dem delete di agent with force, and one listing afterwards show say no one remain.

## Sources

- [Quickstart: Create voice-based prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Set up voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agents for Microsoft Foundry (voice agents, GA and preview features)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Deploy hosted voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Pricing for voice-based agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Supported regions and limits](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Next steps

- Go back to [Lesson 2: build agents](../lesson-2-agent-development/README.md).
- Next, [Lesson 12: monitor agents in production](../lesson-12-production-monitoring/README.md). Voice
  charts like connection latency need Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Disclaimer**:
Dis document don translate wit AI translation service [Co-op Translator](https://github.com/Azure/co-op-translator). Even tho we dey try make am correct, abeg make you know say automated translation fit get errors or mistakes. Di original document for dia own language na im be di correct source. For important info, make person wey sabi human translation do am. We no go responsible for any misunderstanding or wrong understanding wey fit happen because of dis translation.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->