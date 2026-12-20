# Aralin 11: Bigyan ng boses ang iyong agent gamit ang mga voice agent ng Foundry

> **Status (sinuri batay sa Microsoft Learn noong 10 Disyembre 2026).** Ang mga voice agent ng Microsoft Foundry **ay
> karaniwang magagamit (GA)**. May ilang bahaging nakapaligid sa mga ito na **preview**: Mga GPT-Live voice agent
> (`sub_protocol: live`), ang `microsoft-realtime-flash-1` modelo, mga SIP binding, kampanya sa telepono,
> paghahatid pagkatapos ng tawag, mga inline subagent, at WebRTC. Tanging ang GA na landas lamang ang ginagamit sa araling ito, at minamarkahan ang bawat
> bahaging preview. *Preview* ay nangangahulugang walang kasunduan sa antas ng serbisyo, maaaring magbago ang mga feature, at hindi
> inirerekomenda ng Microsoft na gamitin ito sa produksyon.

> **Ano ang napatunayan.** Pinatakbo nang live noong 10 Disyembre 2026 gamit ang pansamantalang proyekto ng Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), nililikha ang pinamamahalaang
> voice agent, at `voice_client.py` gamit ang `--text` at `--wav` (pagbati, tawag sa tool, transcript at audio
> pabalik). **Hindi pinatakbo:** `azd deploy` hanggang makumpleto (tingnan ang huling seksyon), ang client ng mikropono, ang
> landas ng hosted wrapper at ang playground. Pinapatakbo ang mga offline na pagsubok sa CI nang walang Azure account.

Sa [Aralin 2](../lesson-2-agent-development/README.md) nakabuo ka ng mga text agent. Maraming totoong user ang ayaw
mag-type: gusto nilang magsalita nang hindi gumagamit ng mga kamay, at makarinig ng sagot nang wala pang isang segundo. Eksaktong iyon ang ginagawa ng isang **voice agent**
Gumagawa ka nito sa araling ito gamit ang iisang `azd` command, dine-deploy ito, at nakikipag-
usap dito mula sa Python **nang walang mikropono**.

## Matututuhan mo

- Kung paano naiiba ang voice agent sa mga text agent na binuo mo noon.
- Ang dalawang paraan para magpatakbo nito: **pinamamahalaan** (Ang Foundry ang nagho-host ng lahat) o isang **hosted wrapper** (ang iyong code
  ang bumubuo ng mga sagot).
- Ang ginagawa ng mga setting para sa realtime model, boses, pagtukoy ng turn at transcription.
- Kung paano kumokonekta ang client gamit ang WebSocket, at ang pagkakasunod-sunod ng mga event na makikita mo sa isang usapan.
- Kung paano sumubok gamit ang na-type na text o isang nairekord na audio file, at (kung gusto) gamit ang mikropono.
- Mga batayan tungkol sa latency, gastos, rehiyon at seguridad.

## Mga kailangan

1. [Aralin 2](../lesson-2-agent-development/README.md) (alam mo na kung ano ang agent, mga tagubilin at tool).
2. Isang proyekto ng Microsoft Foundry sa rehiyong may mga voice agent (tingnan ang
   [mga sinusuportahang rehiyon](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   at ang pahina ng **Mga Modelo** ng iyong proyekto).
3. Ang papel na **Foundry User** sa proyekto (nagbibigay-daan ito sa iyong gumawa at tumawag sa mga agent).
4. Naka-sign in sa Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 o mas bago** na may
   `azure.ai.agents` extension **1.0.0 o mas bago** (pinatakbo ang aralin gamit ang azd 1.40.2 at extension 1.3.1), at
   **Python 3.12 o mas bago**.
5. **Tala tungkol sa gastos.** Sinisingil ang mga voice agent para sa input at output ng realtime model (mga audio token), pagkilala sa
   pagsasalita para sa transcript, at anumang feature ng telepono o avatar na idinagdag mo. Ang maikling pansubok na usapan ay
   nagkakahalaga ng ilang sentimo; walang gastos ang iwang bukas ang session. Tingnan ang
   [Pagpepresyo para sa mga voice-based agent](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

I-set up ang Python mula sa folder ng aralin:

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

## 1. Voice agent ba o text agent?

Ang isang **voice agent** ay isang Foundry agent na ang runtime ay isang live na **speech-to-speech** session sa halip na isang
kahilingan at tugon. Dumadaloy ang audio sa dalawang direksyon sa iisang bukas na koneksyon. Pinapatakbo ng Foundry ang
session sa pamamagitan ng **Voice Live**, ang serbisyong nangangasiwa sa pagkilala sa pagsasalita, **paghahalinhinan sa pagsasalita** (pag-alam
kung kailan ka tumigil sa pagsasalita), ang modelo, at ang pagbuo ng pagsasalita.

| | Text agent (Aralin 2) | Voice agent |
|---|---|---|
| Input at output | Text, isang kahilingan at isang tugon | Nag-i-stream ng audio sa dalawang direksyon (gumagana rin ang text) |
| Koneksyon | HTTPS (Responses API) | Isang WebSocket para sa bawat usapan |
| Sino ang nagpapasya kung kailan matatapos ang isang turn | Ikaw (ikaw ang nagpapadala ng mensahe) | Ang serbisyo (pagtukoy ng turn) |
| Maaari bang sumabad ang user? | Hindi | Oo (barge-in) |
| Subukan gamit ang `azd ai agent invoke` | Oo | **Hindi.** Hindi ito voice client. Gamitin ang playground o isang Voice Live client gaya ng nasa |
| Araling ito | Nababago | **Nakatakda sa paggawa.** Para magpalit, gumawa ng isa pang agent |

Dalawang **arkitektura** ang umiiral. Pinipili ng serbisyo ang isa batay sa modelong pipiliin mo:

| Arkitektura | Daloy | Piliin ito kapag |
|---|---|---|
| **Native na speech-to-speech** (realtime na modelo) | audio papasok, modelo, audio palabas | Gusto mo ng pinakanatural at pinakamababang latency sa usapan. Ito ang ginagamit sa araling ito |
| **Cascaded** | pagkilala sa pagsasalita, text model, pagbuo ng pagsasalita | Kailangan mo ng text model, ganap na kontrol sa transcription o mga Azure voice, at katanggap-tanggap sa iyo ang mas mataas na latency |

## 2. Pinamamahalaan ba o hosted wrapper?

| Opsyon | Ano ang nagpapatakbo sa lohika mo | Status | Gamitin ito kapag |
|---|---|---|---|
| **Pinamamahalaang voice agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Walang code, walang container, **walang sarili mong model deployment** | GA | Sapat na ang mga tagubilin at tool. **Araling ito** |
| Pinamamahalaang voice agent gamit ang sarili mong modelo (`modelType: self_deployed`) | Foundry, sa deployment na ginawa mo | GA | Kailangan mong gamitin ang sarili mong deployment (quota, pagsunod sa mga regulasyon, isang cascaded text model) |
| **Hosted voice wrapper** (`conversationEngine: { type: hosted_agent }`) | Ang naka-host mong agent ([Aralin 4](../lesson-4-agentdeployment/README.md)) ang bumubuo ng text ng sagot; nagdaragdag ng pagsasalita ang voice wrapper | Tingnan ang artikulo sa Learn: may mga bahaging minarkahang preview | Nangangailangan ang lohika mo ng custom code, gaya ng framework o pag-access sa pribadong data |

Pareho ang karanasan ng client sa dalawang pinamamahalaang opsyon. Nagdaragdag ang hosted wrapper ng dalawang serbisyo sa iisang
`azure.yaml` (ang naka-host na target at isang voice wrapper na tumuturo rito gamit ang `conversationEngine`). Hindi ito
idine-deploy sa araling ito; magsimula sa
[gabay sa Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Mga setting na humuhubog sa usapan

| Setting | Ginagawa nito | Sa araling ito |
|---|---|---|
| **Modelo** (`model.id`) | Ang realtime speech model. Gamit ang `modelType: managed`, ang **serbisyo** ang nagho-host nito | `gpt-realtime-2.1` |
| **Boses** (`voice`, o `audio.output.voice`) | Kung ano ang tunog ng agent. Kabilang sa mga Azure standard voice ang `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Pagtukoy ng turn** (`audio.input.turnDetection`) | Kung kailan natapos magsalita ang tumatawag. Naka-on bilang default. Kabilang sa mga uri ang `server_vad` (batay sa katahimikan), `semantic_vad` at ang mga Azure semantic type | Default |
| **Transcription** (`audio.input.transcription`) | Text ng sinabi ng tumatawag, para sa mga log at pagpapakita. Isang *pangalan* ng modelo gaya ng `azure-speech`, hindi isang deployment | Default |
| **Pagbati** (`greeting`) | Ang sinasabi ng agent sa pagsisimula ng session | Isang template |
| **Mga tagubilin** | Maikli ang mga voice prompt: personalidad, kapaligiran ("sa isang tawag"), tono, layunin, mga hangganan | Tingnan ang `azure.yaml` |
| **Mga tool** (`tools`) | Mga function na maaaring tawagin ng agent. Pinapatakbo ng client mo ang `function` tool at ibinabalik ang resulta | `get_onboarding_checklist` |
| **Format ng audio** | 24 kHz, 16-bit mono PCM bilang default | Pareho |

Buksan `azure.yaml` sa folder na ito. Ang lahat ng itinakda mo sa itaas ay isang service block, nang walang code.
Tinatawag ng Learn ang buong listahan ng mga advanced na field
[Mag-configure ng voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Piliin ang modelo habang nakabukas ang iskedyul ng pagreretiro.** Nakatakda sa isang inilathalang
> iskedyul ang pagreretiro ng mga realtime model. Noong 10 Disyembre 2026, nakalista sa Learn ang `gpt-realtime` (2025-08-28) magreretiro sa 2 Marso 2027 (kapalit
> `gpt-realtime-2.1`), `gpt-realtime-mini` sa 15 Hunyo 2027 (kapalit `gpt-realtime-2.1-mini`) at
> `gpt-live-1` sa 10 Setyembre 2027 (kapalit `gpt-live-1.1`). Ipinapakita pa rin ng `azd` tulong ang
> `gpt-realtime` bilang default nito, kaya tahasang itinatakda ito sa araling ito. Tingnan ang `gpt-realtime-2.1` iskedyul ng pagreretiro ng modelo
> [bago ka bumuo. Hindi naaangkop sa mga realtime model ang patakaran ng kurso na](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> para sa mga text agent. Magkakahiwalay silang pamilya ng modelo na may kani-kaniyang petsa. `gpt-5.1` ay
> magkakahiwalay na pamilya ng modelo na may kani-kaniyang petsa.

## 4. Gumawa at mag-deploy ng voice agent

`azd ai agent init --kind prompt-voice` ang gumagawa ng manifest para sa iyo. Kasama na sa repositoryong ito ang
resulta kasama ang mga tagubilin, pagbati at tool ng Dev Buddy, kaya maaari mong laktawan ang `init` at gamitin ang `azure.yaml` gaya nito.
Para makita kung ano ang `init` binubuo, patakbuhin ito sa isang bakanteng scratch folder:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Isinusulat ng command ang `kind: prompt-voice`, `modelType: managed`, `model.id` at `voice`. Ang `--voice`
flag ay para lamang sa mga **bagong** voice agent: para baguhin ang boses sa ibang pagkakataon, i-edit ang `azure.yaml`. Tandaan na ang `init` sa isang
umiiral na proyekto ay isinusulat din ang endpoint ng proyekto sa `azure.yaml`. Huwag i-commit ang file na iyon kapag naroon ang tunay mong
endpoint.

Para i-deploy ang agent ng araling ito, kopyahin ang `azure.yaml` sa isang bakanteng folder, pagkatapos ay patakbuhin ang `azd ai agent init`
at piliin ang iyong proyekto, o tumukoy ng proyektong mayroon ka na. Ipinapalagay ng mga hakbang sa ibaba na nasa loob ka ng isang
folder na ang `azure.yaml` ang tumutukoy sa `dev-onboarding-voice` serbisyo at isang kapaligiran ng azd:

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

`azd provision` kailangan lamang ang kapag wala pa ang proyekto; kung gagamitin mong muli ang isang umiiral na proyekto,
laktawan ito. Sa output ng endpoint, hanapin ang `endpoints.voice` na nagtatapos sa `/endpoint/protocols/voice?api-version=v1`.
Iyan ang WebSocket address ng voice protocol.

## 5. Kumonekta mula sa Python nang walang mikropono

`voice_client.py` nagbubukas ng Voice Live WebSocket papunta sa iyong agent gamit ang Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) at sarili mong pag-sign in
(`DefaultAzureCredential`). Kailangan lang nito ang endpoint ng proyekto at pangalan ng agent:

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

Ipinapakita ng client ang pagbati, isinasagawa ang tanong mo, lokal na sinasagot ang anumang tawag sa tool, at ipinapakita ang transcript,
dami ng natanggap na audio, oras bago ang unang audio, at mga uri ng event na natanggap nito. Para mapakinggan nito ang isang nairekord na
tanong na para bang mula sa mikropono, magpasa ng 24 kHz, 16-bit, mono WAV file gamit ang `--wav question.wav`; ini-
stream ito ng client sa real-time na bilis, na sinusundan ng isang segundong katahimikan para matukoy ng turn detection na tumigil ka na.

### Daloy ng event

Hindi mo kailangang isaulo ang protocol, pero makatutulong sa pag-debug kung alam mo ang pagkakasunod-sunod:

| Hakbang | Event (mula sa server papunta sa client maliban kung binanggit) | Kahulugan |
|---|---|---|
| 1 | `session.created`, `session.updated` | Nagsimula ang session gamit ang mga setting ng agent mo |
| 2 | `response.created`, pagkatapos ay `response.output_audio.delta` at `response.output_audio_transcript.*` | Tumutugtog ang pagbati |
| 3 | `conversation.item.create` at `response.create` (mula sa client papunta sa server) | Nagpapadala ka ng typed na turn. Kapag audio ang gamit mo, magpadala ng `input_audio_buffer.append` sa halip |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Natukoy ng turn detection na nagsimula at tumigil kang magsalita (audio lamang) |
| 5 | `conversation.item.input_audio_transcription.completed` | Ang text ng sinabi mo |
| 6 | `response.function_call_arguments.done` | Gusto ng agent na gamitin ang tool mo. Tumugon ka gamit ang isang `function_call_output` item at `response.create` |
| 7 | `response.output_audio.delta` (maraming), `response.output_audio_transcript.done` | Ang pasalitang sagot, sa maliliit na bahagi na patutugtugin mo pagdating ng mga ito |
| 8 | `response.done` | Natapos ang turn. `status` ay `completed`, o nagpapaliwanag kung bakit hindi |

Lahat ay JSON text sa iisang WebSocket; naka-base64 ang audio sa loob ng `delta`.
parehong mga event, kaya inilalantad ng SDK ang mga ito bilang mga naka-type na object.

## 6. Opsyonal: gumamit ng mikropono

`voice_mic.py` ini-stream ang mikropono mo papunta sa agent at pinapatugtog ang sagot, na may barge-in (kapag nagsalita ka,
itinatapon ang naka-queue na audio). Gumamit ng headset para hindi marinig ng agent ang sarili nito.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Opsyonal ang hakbang na ito **at hindi ito napatunayan** sa kursong ito: walang audio hardware ang pansubok na makina. Kung
> hindi ito gumana nang maayos, subukan ang parehong agent sa playground ng Foundry portal (**Gumawa > Mga Agent >** ng iyong agent **> Buksan
> sa playground**) para matukoy kung problema ito sa client o sa agent.

## 7. Latency, gastos, mga rehiyon at seguridad

- **Latency.** Kailangan ng natural na pag-uusap na dumating ang unang audio nang wala pang isang segundo. Ipinapakita ng client ang
  *oras bago dumating ang unang audio*. Nadaragdagan ito ng mga tool call, kaya panatilihing mabilis ang mga tool at gumamit ng pansamantalang tugon (isang maikling
  “sandali lang”) para sa mababagal na tool. Nagdaragdag ng isang hop sa bawat yugto ang cascaded architecture.
- **Gastos.** Nakabatay ang mga singil sa mga audio token at serbisyo ng speech, kaya may gastos pa rin kahit mahaba at tahimik ang session
  Gastos ito. Isara ang mga session na hindi mo na kailangan. Maaaring may tinatayang gastos ang `response.done` event na
  ipinapakita ng client. Ituring itong pagtatantiya, hindi singil.
- **Mga rehiyon at modelo.** Nakadepende ang availability sa rehiyon ng project, modelo, boses at subscription.
  Tingnan ang pahina ng **Mga Modelo** sa portal, hindi lang ang araling ito.
- **Seguridad.** Huwag kailanman maglagay ng mga key o token sa web page o mobile app. Nagla-log in ang Python client gamit ang
  iyong Microsoft Entra ID identity. Dapat kumuha ang browser app ng panandaliang credential mula sa **sarili mong
  back end**, na may hawak ng identity at Foundry User role. Huwag mag-log ng buong audio o mga transcript: maaaring makakilala ng tao ang
  boses, kaya hindi kasama rito ang `.gitignore` pagkilala sa boses `*.wav`.
- **Mga pananggalang.** Sabihin sa mga tagubilin na hindi dapat humingi ang agent ng mga password o token, gaya ng ginagawa sa mga tagubilin ng
  araling ito, at magdagdag ng patakaran sa kaligtasan ng content gaya ng nasa [Aralin 5](../lesson-5-hosted-agents-production/README.md).

## 8. Paglilinis

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Idagdag ang `--force` dahil hindi matatanggal ang agent kung may aktibo o kamakailang session. Tanggalin ang mga lokal na
`reply.wav` file. Kung `azd` gumawa para sa iyo ng nakalaang project, `azd down` aalisin nito ang **buong
resource group**: huwag itong patakbuhin kailanman sa project na pinagsasaluhan ninyo.

## Pag-troubleshoot

| Sintomas | Sanhi | Solusyon |
|---|---|---|
| `azd ai agent invoke` sinasabing hindi makapagsimula ng voice conversation | Hindi text agent ang mga voice agent | Gamitin ang `voice_client.py` o ang playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Walang laman ang variable | Itakda ito sa endpoint ng project (gamit ang `/api/projects/<project>`) |
| `Could not get an access token` | Hindi naka-sign in | Patakbuhin ang `az login` |
| `403` o may error sa pahintulot habang kumokonekta | Walang kinakailangang role | Humiling ng **Foundry User** sa project |
| Tinatanggihan ang modelo o boses sa oras ng deployment | Hindi available sa iyong rehiyon | Pumili ng ibang modelo o boses sa pahina ng **Mga Modelo** ng portal, o pumili ng ibang rehiyon |
| `needs 24 kHz, 16-bit, mono PCM` | Maling WAV format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Nagtatapos ang agent nang walang audio | Inalis ang modality ng audio output | Panatilihing `outputModalities` ang default o isama ang `audio` |
| Walang transcript ng sinabi mo | Naka-disable ang transcription | Itakda ang `audio.input.transcription.model` sa `azure-speech` |
| Patuloy na sinasagot ng agent ang sarili nito | Ipinapasok ng mga speaker ang tunog sa mikropono | Magsuot ng headset |
| `Timed out waiting for the agent` | Mabagal na tool o kulang ang kapasidad | Dagdagan ang `--timeout`, at tingnan ang tool |

## Mga napatunayan

Sinubukan nang live gamit ang `azure-ai-projects` 2.11.0 at ang managed model `gpt-realtime-2.1` (hindi kinailangan ang
sarili mong model deployment):

- **`azd ai agent init`** na may `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  lumikha ng hugis ng manifest na ginamit dito (`modelType: managed`, `model.id`, pinakamataas na antas `voice`). Isinusulat nito ang
  aktuwal na endpoint ng iyong project sa nabuong `azure.yaml`, kaya huwag i-commit ang file na iyon.
- **`azd deploy`** tinanggap ang manifest at umabot sa “Deploying voice agent”, pero sa pansubok na makina,
  tatlong beses itong nabigo dahil sa `AzureDeveloperCLICredential: exit status 1`: napakabagal na `az` token request na lumampas sa
  maikling timeout sa pag-sign in ng azd. Ginawa namin ang parehong bersyon ng agent gamit na lang ang Python SDK
  (`agents.create_version` na may parehong modelo, tagubilin, pagbati at tool). Kung makita mo ang error na ito,
  paandarin muna ang `az account get-access-token`, saka subukang muli. Hindi nakumpirma sa kursong ito ang matagumpay na azd deployment.
- **`--text "What should I do on day two?"`**: dumating bilang audio ang pagbati (pagkalipas ng humigit-kumulang 9 s), tinawagan ng agent ang
  `get_onboarding_checklist` gamit ang `{"day": 2}`, binasa muli ang tatlong item, at nag-stream ng humigit-kumulang 14 s na audio
  na may transcript. 0.78 s ang oras bago dumating ang unang audio, kasama ang tool call. Humigit-kumulang 120 event, karamihan ay
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` at `response.output_item.added`. Iniulat ng serbisyo ang humigit-kumulang
  0.013 USD para sa turn (isang pagtatantiya).
- **`--wav`** na may 24 kHz mono file na ini-stream nang real time: sumagot ang agent at tinawagan ang tool
  (dumating ang unang audio makalipas ang 1.5 s), pero ipinakita ng client ang `Heard: (nothing)`, kaya walang transcript ng input na bumalik sa
  pagsubok na iyon. Ituring na hindi pa nakumpirma ang transcript ng sarili mong pagsasalita.
- Paglilinis: tinanggal ang agent gamit ang force, at ipinakita ng kasunod na paglista na wala nang natira.

## Mga Sanggunian

- [Gabay sa pagsisimula: Gumawa ng voice-based prompt agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Mag-configure ng voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Mga agent sa Microsoft Foundry (mga voice agent, GA at mga feature na preview)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Mag-deploy ng naka-host na voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Pagpepresyo para sa mga voice-based agent](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Mga sinusuportahang rehiyon at limitasyon](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Iskedyul ng pagreretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Mga susunod na hakbang

- Bumalik sa [Aralin 2: gumawa ng mga agent](../lesson-2-agent-development/README.md).
- Susunod, [Aralin 12: subaybayan ang mga agent sa production](../lesson-12-production-monitoring/README.md). Para sa mga voice
  chart gaya ng latency ng koneksyon, kailangan ang Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->