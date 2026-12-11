# Lesson 11: Give your agent voice wit Foundry voice agents

> **Status (dem check am against Microsoft Learn for 10 December 2026).** Microsoft Foundry **voice agents dey
> generally available (GA)**. Some parts wey surround dem still dey **preview**: GPT-Live voice agents
> (`sub_protocol: live`), di `microsoft-realtime-flash-1` model, SIP bindings, telephony campaigns,
> post-call delivery, inline subagents, and WebRTC. Na only di GA path this lesson dey use, and e mark every
> preview part. *Preview* mean say no service-level agreement dey, features fit change, and Microsoft no
> recommend am for production.

> **Wetin don validate.** Run am live for 10 December 2026 against one throwaway Foundry project:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), create di managed
> voice agent, and `voice_client.py` wit `--text` and `--wav` (greeting, tool call, transcript and audio
> back). **No run:** `azd deploy` reach end (see di last section), di microphone client, di
> hosted-wrapper path and di playground. Di offline tests dey run for CI without Azure account.

For [Lesson 2](../lesson-2-agent-development/README.md) una build text agents. Plenty real users no
wan type: dem wan talk hands-free and hear answer under one second. One **voice agent**
dey do exactly dat. For dis lesson, you go create one wit one `azd` command, deploy am, and hold
conversation wit am from Python **without microphone**.

## Wetin you go learn

- How voice agent differ from di text agents wey you build before.
- Di two ways to run one: **managed** (Foundry dey host everything) or one **hosted wrapper** (your code
  dey generate di answers).
- Wetin realtime model, voice, turn detection and transcription settings dey do.
- How client dey connect through WebSocket, and di order of events wey you dey see for conversation.
- How to test wit typed text or recorded audio file, and (if you like) wit microphone.
- Latency, cost, region and security basics.

## Wetin you need before you start

1. [Lesson 2](../lesson-2-agent-development/README.md) (you sabi wetin agent, instructions and tool be).
2. One Microsoft Foundry project for region wey voice agents dey available (see
   [supported regions](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   and di **Models** page for your project).
3. Di **Foundry User** role for di project (e dey let you create and call agents).
4. Azure CLI don sign in (`az login`), **Azure Developer CLI (`azd`) 1.37.0 or newer** wit di
   `azure.ai.agents` extension **1.0.0 or newer** (dem run di lesson wit azd 1.40.2 and extension 1.3.1), and
   **Python 3.12 or newer**.
5. **Cost note.** Voice agents dey charge for realtime model input and output (audio tokens), speech
   recognition for transcript, and any phone or avatar features wey you add. Short test conversation
   cost na cents; leaving session open no cost anything. See
   [Pricing for voice-based agents](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Set up Python from di lesson folder:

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

One **voice agent** na Foundry agent wey im runtime be live **speech-to-speech** session instead of
request and response. Audio dey flow both ways through one open connection. Foundry dey run di
session through **Voice Live**, di service wey dey handle speech recognition, **turn taking** (knowing
when you don stop to talk), di model, and speech synthesis.

| | Text agent (Lesson 2) | Voice agent |
|---|---|---|
| Input and output | Text, one request and one response | Audio dey stream both ways (text still dey work) |
| Connection | HTTPS (Responses API) | One WebSocket for each conversation |
| Who dey decide when turn don end | You (you send message) | Di service (turn detection) |
| User fit interrupt? | No | Yes (barge-in) |
| Test wit `azd ai agent invoke` | Yes | **No.** E no be voice client. Use playground or Voice Live client like di one for dis lesson |
| Interaction mode | Fit change | **E dey fixed when you create am.** To change am, create another agent |

Two **architectures** dey exist. Di service dey pick one based on di model wey you select:

| Architecture | Flow | Choose am when |
|---|---|---|
| **Native speech-to-speech** (realtime model) | audio in, model, audio out | You want conversation wey sound most natural and get lowest latency. Dis lesson dey use am |
| **Cascaded** | speech recognition, text model, speech synthesis | You need text model, full control over transcription or Azure voices, and you fit accept more latency |

## 2. Managed or hosted wrapper?

| Option | Wetin dey run your logic | Status | Use am when |
|---|---|---|---|
| **Managed voice agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. No code, no container, **you no need your own model deployment** | GA | Instructions plus tools dey enough. **Dis lesson** |
| Managed voice agent wit your own model (`modelType: self_deployed`) | Foundry, for deployment wey you create | GA | You must use your own deployment (quota, compliance, cascaded text model) |
| **Hosted voice wrapper** (`conversationEngine: { type: hosted_agent }`) | Your hosted agent ([Lesson 4](../lesson-4-agentdeployment/README.md)) dey generate di answer text; voice wrapper dey add speech | Check di Learn article: dem mark some parts as preview | Your logic need custom code, like framework or private data access |

Both managed options give you di same client experience. Di hosted wrapper dey add two services together for one
`azure.yaml` (di hosted target and one voice wrapper wey point to am wit `conversationEngine`). Dis lesson
no dey deploy am; start from di
[Learn walkthrough](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Di settings wey shape conversation

| Setting | Wetin e dey do | For dis lesson |
|---|---|---|
| **Model** (`model.id`) | Di realtime speech model. Wit `modelType: managed`, di **service** dey host am | `gpt-realtime-2.1` |
| **Voice** (`voice`, or `audio.output.voice`) | How di agent dey sound. Azure standard voices like `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Turn detection** (`audio.input.turnDetection`) | When caller don finish to talk. E dey on by default. Types include `server_vad` (silence based), `semantic_vad` and di Azure semantic types | Default |
| **Transcription** (`audio.input.transcription`) | Text of wetin caller talk, for logs and display. One model *name* like `azure-speech`, no be deployment | Default |
| **Greeting** (`greeting`) | Wetin di agent dey talk when session start | One template |
| **Instructions** | Voice prompts dey short: personality, environment ("on a call"), tone, goal, guardrails | See `azure.yaml` |
| **Tools** (`tools`) | Functions wey di agent fit call. Your client dey run one `function` tool and return di result | `get_onboarding_checklist` |
| **Audio format** | 24 kHz, 16-bit mono PCM by default | Same |

Open am `azure.yaml` for dis folder. Everything wey you set above na one service block, without code.
Learn dey call di full list of advanced fields
[Configure a voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Choose di model wit retirement schedule open.** Dem don publish retirement
> schedule for realtime models. For 10 December 2026 Learn list `gpt-realtime` (2025-08-28) as one wey go retire for 2 March 2027 (replacement
> `gpt-realtime-2.1`), `gpt-realtime-mini` for 15 June 2027 (replacement `gpt-realtime-2.1-mini`) and
> `gpt-live-1` for 10 September 2027 (replacement `gpt-live-1.1`). Di `azd` help still show
> `gpt-realtime` as di default, so dis lesson dey set `gpt-realtime-2.1` am clearly. Check di
> [model retirement schedule](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> before you build. Di course policy wey dey apply to `gpt-5.1` text agents no apply to realtime models. Dem
> na separate model families wit their own dates.

## 4. Create and deploy di voice agent

`azd ai agent init --kind prompt-voice` dey create di manifest for you. Dis repository already get di
result wit Dev Buddy instructions, greeting and tool, so you fit skip `init` and use `azure.yaml` am as e be.
To see wetin `init` dey generate, run am for empty scratch folder:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Di command dey write `kind: prompt-voice`, `modelType: managed`, `model.id` and `voice`. Di `--voice`
flag na only for **new** voice agents: if you wan change voice later, edit `azure.yaml`. Note say `init` against one
existing project e still dey write di project endpoint inside `azure.yaml`. No commit dat file if e get your real
endpoint inside am.

To deploy di agent for dis lesson, copy `azure.yaml` go inside empty folder, then run `azd ai agent init`
and choose your project, or point am to project wey you don get already. Di steps below assume say you dey inside one
folder wey im `azure.yaml` dey define di `dev-onboarding-voice` service and one azd environment:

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

`azd provision` na only when di project never exist before you need am; if you dey reuse existing project,
skip am. For endpoint output, find `endpoints.voice` wey end with `/endpoint/protocols/voice?api-version=v1`.
Na di WebSocket address for di voice protocol.

## 5. Connect from Python without microphone

`voice_client.py` dey open Voice Live WebSocket to your agent wit Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) and your own sign-in
(`DefaultAzureCredential`). E only need di project endpoint and agent name:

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

Di client dey print di greeting, run your question, answer any tool call locally, and print di transcript,
how much audio come back, di time wey e take before first audio, and di event types wey e receive. To make am hear recorded
question like say na microphone, pass one 24 kHz, 16-bit, mono WAV file wit `--wav question.wav`; di client
dey stream am at real-time speed, then add one second of silence so turn detection go notice say you don stop.

### Di event flow

You no need memorize di protocol, but if you sabi di order e go help you debug:

| Step | Event (server to client unless e talk otherwise) | Meaning |
|---|---|---|
| 1 | `session.created`, `session.updated` | Di session don open wit your agent settings |
| 2 | `response.created`, then `response.output_audio.delta` and `response.output_audio_transcript.*` | Di greeting dey play |
| 3 | `conversation.item.create` and `response.create` (client to server) | You send typed turn. For audio, you send `input_audio_buffer.append` instead |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Turn detection don see say you start and stop to talk (audio only) |
| 5 | `conversation.item.input_audio_transcription.completed` | Di text of wetin you talk |
| 6 | `response.function_call_arguments.done` | Di agent want your tool. You reply wit one `function_call_output` item and `response.create` |
| 7 | `response.output_audio.delta` (many), `response.output_audio_transcript.done` | Di spoken answer, for small chunks wey you play as dem arrive |
| 8 | `response.done` | Di turn don end. `status` na `completed`, or e dey talk why e no fit |

Everything na JSON text for one WebSocket; audio na base64 inside `delta`. For browser, you go use
di same events, na why SDK dey expose dem as typed objects.

## 6. Optional: use microphone

`voice_mic.py` dey stream your microphone go the agent and play di answer, with barge-in (when you talk,
audio wey dey queue go drop). Use headset make the agent no hear itself.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Dis step na **optional and dem no validate am** for dis course: the test machine no get audio hardware. If
> e no work well, test the same agent for Foundry portal playground (**Build > Agents >** your agent **> Open
> for playground**) to separate client problem from agent problem.

## 7. Latency, cost, regions and security

- **Latency.** Natural conversation need the first audio make e come well under one second. The client dey print
  *time till first audio*. Tool calls dey add to am, so make tools fast, and use interim response (a short
  "one moment") for the slow ones. Cascaded architecture dey add one hop for every stage.
- **Cost.** Charges dey follow audio tokens and speech services, so even long session wey get silence still
  dey cost. Close sessions wey you no need again. The `response.done` event fit include estimated cost wey
  the client dey print. Treat am as estimate, no be bill.
- **Regions and models.** Availability dey depend on project region, model, voice and subscription.
  Check the portal **Models** page, no be only dis lesson.
- **Security.** No ever put keys or tokens for web page or mobile app. The Python client dey sign in with
  your Microsoft Entra ID identity. Browser app suppose get short-lived credential from **your own
  back end**, wey hold the identity and the Foundry User role. No log full audio or transcripts:
  voice fit identify person, na why `.gitignore` e no include `*.wav`.
- **Guardrails.** Talk for your instructions say the agent no suppose ask for passwords or tokens, as
  the instructions for dis lesson do, and add content-safety policy like for [Lesson 5](../lesson-5-hosted-agents-production/README.md).

## 8. Clean up

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Add `--force` because agent wey get live or recent sessions no go delete otherwise. Delete the local
`reply.wav` files. If `azd` create dedicated project for you, `azd down` e go remove the **whole resource
group**: no ever run am against project wey you share.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `azd ai agent invoke` say e no fit start voice conversation | Voice agents no be text agents | Use `voice_client.py` or the playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | The variable no dey there | Set am to the project endpoint (with `/api/projects/<project>`) |
| `Could not get an access token` | You never sign in | Run `az login` |
| `403` or permission error when e dey connect | Role no dey there | Ask for **Foundry User** for the project |
| Dem reject model or voice during deploy | E no dey available for your region | Choose another model or voice for the portal **Models** page, or another region |
| `needs 24 kHz, 16-bit, mono PCM` | WAV format no correct | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| The agent finish without audio | Dem remove audio output modality | Keep `outputModalities` as default or include `audio` |
| No transcript of wetin you talk | Dem disable transcription | Set `audio.input.transcription.model` to `azure-speech` |
| The agent dey answer itself again and again | Speakers dey feed sound into microphone | Wear headset |
| `Timed out waiting for the agent` | Tool slow or capacity issue | Increase `--timeout`, check the tool |

## Wetin dem validate

Dem check am live, with `azure-ai-projects` 2.11.0 and the managed model `gpt-realtime-2.1` (no model
deployment of your own dey needed):

- **`azd ai agent init`** with `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  produce the manifest shape we use here (`modelType: managed`, `model.id`, top-level `voice`). E write
  your real project endpoint inside the generated `azure.yaml`, so no commit that file.
- **`azd deploy`** accept the manifest and reach "Deploying voice agent", but for the test machine e
  fail three times with `AzureDeveloperCLICredential: exit status 1`: a slow `az` token request pass
  azd's short sign-in timeout. We create the same agent version with Python SDK instead
  (`agents.create_version` with the same model, instructions, greeting and tool). If you see dis error,
  warm up with `az account get-access-token`, then try again. Dis course no confirm clean azd deploy.
- **`--text "What should I do on day two?"`**: the greeting come as audio (about 9 s), the agent call
  `get_onboarding_checklist` with `{"day": 2}`, read the three items back, and stream about 14 s of audio
  with transcript. Time till first audio na 0.78 s, including the tool call. About 120 events, mostly
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` and `response.output_item.added`. The service report about
  0.013 USD for the turn (na estimate).
- **`--wav`** with 24 kHz mono file wey stream in real time: the agent answer and call the tool
  (first audio at 1.5 s), but the client print `Heard: (nothing)`, so input transcript no come back for
  that run. Treat transcript of your own speech as something we never confirm.
- Cleanup: dem delete the agent with force, and listing afterwards show say no agent remain.

## Sources

- [Quickstart: Create voice-based prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configure voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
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