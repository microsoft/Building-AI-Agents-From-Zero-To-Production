# Aralin 11: Bigyan ng boses ang iyong ahente gamit ang mga voice agent ng Foundry

> **Katayuan (sinuri batay sa Microsoft Learn noong 10 Disyembre 2026).** Ang mga voice agent ng Microsoft Foundry **ay
> karaniwang magagamit na (GA)**. May ilang bahagi sa paligid ng mga ito na **preview**: Mga GPT-Live voice agent
> (`sub_protocol: live`), ang `microsoft-realtime-flash-1` modelo, mga SIP binding, kampanya sa telepono,
> paghahatid pagkatapos ng tawag, mga inline subagent, at WebRTC. Tanging ang GA na landas ang ginagamit sa araling ito at minamarkahan ang bawat
> bahaging preview. *Ang preview* ay nangangahulugang walang kasunduan sa antas ng serbisyo, maaaring magbago ang mga feature, at hindi
> inirerekomenda ng Microsoft para sa produksyon.

> **Mga napatunayan.** Isinagawa nang live noong 10 Disyembre 2026 gamit ang pansamantalang proyekto ng Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), paggawa ng pinamamahalaang
> voice agent, at `voice_client.py` kasama ang `--text` at `--wav` (pagbati, pagtawag sa tool, transcript at audio
> pabalik). **Hindi naisagawa:** `azd deploy` hanggang matapos (tingnan ang huling seksyon), ang kliyente ng mikropono, ang
> landas ng naka-host na wrapper at ang playground. Isinasagawa ang mga offline na pagsubok sa CI nang walang Azure account.

Sa [Aralin 2](../lesson-2-agent-development/README.md) gumawa ka ng mga text agent. Maraming tunay na user ang ayaw
mag-type: gusto nilang makipag-usap nang hands-free at makarinig ng sagot sa loob ng wala pang isang segundo. Ang isang **voice agent**
ay eksaktong gumagawa nito. Sa araling ito, gagawa ka nito gamit ang iisang `azd` command, ide-deploy ito, at makikipag-
usap dito mula sa Python **nang walang mikropono**.

## Ano ang matututunan mo

- Paano naiiba ang voice agent sa mga text agent na ginawa mo noon.
- Ang dalawang paraan para magpatakbo nito: **pinamamahalaan** (Ang Foundry ang nagho-host ng lahat) o isang **naka-host na wrapper** (ang iyong code
  ang bumubuo ng mga sagot).
- Ang ginagawa ng realtime model, boses, pagtukoy ng turn at mga setting ng transcription.
- Paano kumokonekta ang isang kliyente sa pamamagitan ng WebSocket, at ang pagkakasunod-sunod ng mga event na makikita mo sa isang pag-uusap.
- Paano sumubok gamit ang nai-type na text o isang nairekord na audio file, at (opsyonal na) gamit ang mikropono.
- Mga pangunahing kaalaman sa latency, gastos, rehiyon at seguridad.

## Mga paunang kailangan

1. [Aralin 2](../lesson-2-agent-development/README.md) (alam mo na kung ano ang agent, mga tagubilin at tool).
2. Isang proyekto ng Microsoft Foundry sa rehiyong may mga voice agent (tingnan ang
   [mga sinusuportahang rehiyon](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   at ang pahina ng **Mga Modelo** ng iyong proyekto).
3. Ang papel na **Foundry User** sa proyekto (nagbibigay-daan ito sa iyong gumawa at tumawag sa mga agent).
4. Naka-sign in ka sa Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 o mas bago** kasama ang extension na
   `azure.ai.agents` extension **1.0.0 o mas bago** (isinagawa ang aralin gamit ang azd 1.40.2 at extension 1.3.1), at
   **Python 3.12 o mas bago**.
5. **Paalala tungkol sa gastos.** Sinisingil ang mga voice agent batay sa input at output ng realtime model (mga audio token), pagkilala sa pagsasalita para sa transcript, at anumang feature sa telepono o avatar na idaragdag mo. Ang maikling pansubok na pag-uusap
   ay nagkakahalaga ng ilang sentimo; walang gastos ang pag-iwan sa isang session na bukas. Tingnan ang
   Pagpepresyo para sa mga voice-based na agent
   [I-set up ang Python mula sa folder ng aralin:](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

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

## 1. Voice agent o text agent?

Ang isang **voice agent** ay isang Foundry agent na ang runtime ay isang live na **speech-to-speech** session sa halip na isang
kahilingan at tugon. Dumadaloy ang audio sa magkabilang direksiyon sa iisang bukas na koneksiyon. Pinapatakbo ng Foundry ang
session sa pamamagitan ng **Voice Live**, ang serbisyong humahawak sa pagkilala sa pagsasalita, **pagpapalitan ng turn** (ang pagtukoy kung
kailan ka tumigil sa pagsasalita), modelo at pagbuo ng pagsasalita.

| | Text agent (Aralin 2) | Voice agent |
|---|---|---|
| Input at output | Text, isang kahilingan at isang tugon | Nag-i-stream ng audio sa magkabilang direksiyon (gumagana rin ang text) |
| Koneksiyon | HTTPS (Responses API) | Isang WebSocket sa bawat pag-uusap |
| Sino ang nagpapasya kung kailan matatapos ang isang turn | Ikaw (nagpapadala ka ng mensahe) | Ang serbisyo (pagtukoy ng turn) |
| Maaari bang sumabad ang user? | Hindi | Oo (pagsabad) |
| Subukan gamit ang `azd ai agent invoke` | Oo | **Hindi.** Hindi ito voice client. Gamitin ang playground o isang Voice Live client gaya ng nasa araling ito |
| Mode ng interaksiyon | Nababago | **Nakatakda sa paggawa.** Para magpalit, gumawa ng isa pang agent |

May dalawang **arkitektura** Ang serbisyo ang pumipili ng isa batay sa modelong pipiliin mo:

| Arkitektura | Daloy | Piliin ito kapag |
|---|---|---|
| **Native na speech-to-speech** (realtime model) | audio papasok, modelo, audio palabas | Gusto mo ng pinakanatural at pinakamababang latency na pag-uusap. Ito ang ginagamit sa araling ito |
| **Sunud-sunod na proseso** | pagkilala sa pagsasalita, text model, pagbuo ng pagsasalita | Kailangan mo ng text model at ganap na kontrol sa transcription o mga Azure voice, at katanggap-tanggap sa iyo ang mas mataas na latency |

## 2. Pinamamahalaan o naka-host na wrapper?

| Opsiyon | Ano ang nagpapatakbo sa lohika mo | Katayuan | Gamitin kapag |
|---|---|---|---|
| **Pinamamahalaang voice agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Walang code, walang container, **at walang sarili mong model deployment** | GA | Sapat na ang mga tagubilin at tool. **Araling ito** |
| Pinamamahalaang voice agent gamit ang sarili mong modelo (`modelType: self_deployed`) | Foundry, sa deployment na ginawa mo | GA | Kailangan mong gamitin ang sarili mong deployment (quota, pagsunod sa mga regulasyon, isang cascaded na text model) |
| **Naka-host na voice wrapper** (`conversationEngine: { type: hosted_agent }`) | Ang naka-host mong agent ([Aralin 4](../lesson-4-agentdeployment/README.md)) ang bumubuo ng text ng sagot; nagdaragdag ng pagsasalita ang voice wrapper | Tingnan ang artikulo sa Learn: may mga bahaging minarkahang preview | Nangangailangan ang lohika mo ng custom na code, gaya ng framework o pag-access sa pribadong data |

Pareho ang karanasan ng kliyente sa dalawang pinamamahalaang opsiyon. Nagdaragdag ang naka-host na wrapper ng dalawang serbisyo sa iisang
`azure.yaml` (ang naka-host na target at isang voice wrapper na tumuturo rito gamit ang `conversationEngine`). Hindi ito
idine-deploy sa araling ito; magsimula sa
[hakbang-hakbang na gabay sa Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Mga setting na humuhubog sa pag-uusap

| Setting | Ginagawa nito | Sa araling ito |
|---|---|---|
| **Modelo** (`model.id`) | Ang realtime speech model. Gamit ang `modelType: managed`, ang **serbisyo** ang nagho-host dito | `gpt-realtime-2.1` |
| **Boses** (`voice`, o `audio.output.voice`) | Kung ano ang tunog ng ahente. Kabilang dito ang mga karaniwang Azure voice gaya ng `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Pagtukoy ng turn** (`audio.input.turnDetection`) | Kung kailan tapos nang magsalita ang tumatawag. Naka-on bilang default. Kabilang sa mga uri ang `server_vad` (batay sa katahimikan), `semantic_vad` at ang mga semantic na uri ng Azure | Default |
| **Transcription** (`audio.input.transcription`) | Text ng sinabi ng tumatawag, para sa mga log at pagpapakita. Isang pangalan ng *modelo* gaya ng `azure-speech`, hindi isang deployment | Default |
| **Pagbati** (`greeting`) | Ang sinasabi ng agent sa pagsisimula ng session | Isang template |
| **Mga tagubilin** | Maikli ang mga prompt ng boses: personalidad, kapaligiran ("sa isang tawag"), tono, layunin, mga pananggalang | Tingnan ang `azure.yaml` |
| **Mga Tool** (`tools`) | Mga function na matatawag ng agent. Ang kliyente mo ang nagpapatakbo ng isang `function` tool at nagbabalik ng resulta | `get_onboarding_checklist` |
| **Format ng audio** | 24 kHz, 16-bit mono PCM bilang default | Pareho |

Buksan ang `azure.yaml` sa folder na ito. Isang bloke ng serbisyo ang lahat ng setting sa itaas na itinakda mo, at walang code.
Tinatawag ng Learn ang buong listahan ng mga advanced na field
[Mag-configure ng voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Piliin ang modelo habang nakabukas ang iskedyul ng pagreretiro.** May inilathalang iskedyul ng pagreretiro ang mga realtime model. Noong 10 Disyembre 2026, nakalista sa Learn ang
> na magreretiro sa 2 Marso 2027 `gpt-realtime` (2025-08-28) kapalit (sa 15 Hunyo 2027
> `gpt-realtime-2.1`), `gpt-realtime-mini` kapalit (at `gpt-realtime-2.1-mini`) sa 10 Setyembre 2027
> `gpt-live-1` kapalit (. Ipinapakita pa rin ng `gpt-live-1.1`)help ang `azd` bilang default nito, kaya tahasang itinatakda ito ng araling ito sa
> `gpt-realtime` . Suriin ang `gpt-realtime-2.1` iskedyul ng pagreretiro ng modelo
> [bago ka magsimula. Hindi naaangkop sa mga realtime model ang patakaran ng kurso para sa](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> mga text agent. Magkakahiwalay `gpt-5.1` ang mga ito bilang mga pamilya ng modelo at may sarili silang mga petsa.
> 4. Gumawa at mag-deploy ng voice agent

## 4. Gumawa at mag-deploy ng voice agent

`azd ai agent init --kind prompt-voice` ang gumagawa ng manifest para sa iyo. Kasama na sa repository na ito ang
resulta kasama ang mga tagubilin, pagbati at tool ng Dev Buddy, kaya maaari mong laktawan ang `init` at gamitin ang `azure.yaml` gaya nito.
Para makita kung ano ang `init` binubuo, patakbuhin ito sa isang bakanteng scratch folder:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Isinusulat ng command ang `kind: prompt-voice`, `modelType: managed`, `model.id` at `voice`. Ang `--voice`
flag ay para lang sa **mga bagong** voice agent: para palitan ang boses sa ibang pagkakataon, i-edit ang `azure.yaml`. Tandaan na `init` sa isang
umiiral na proyekto ay isinusulat din sa `azure.yaml`ang endpoint ng proyekto. Huwag i-commit ang file na iyon kung naroon ang tunay mong
endpoint.

Para i-deploy ang agent ng araling ito, kopyahin ang `azure.yaml` sa isang bakanteng folder, pagkatapos ay patakbuhin ang `azd ai agent init`
at piliin ang proyekto mo, o tumukoy ng proyektong mayroon ka na. Ipinapalagay sa mga hakbang sa ibaba na nasa loob ka ng isang
folder na ang `azure.yaml` nagtatakda sa `dev-onboarding-voice` serbisyo at isang azd environment:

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

`azd provision` kailangan lang ang kapag wala pa ang proyekto; kung gagamit ka muli ng dati nang proyekto,
laktawan ito. Sa output ng endpoint, hanapin ang `endpoints.voice` na nagtatapos sa `/endpoint/protocols/voice?api-version=v1`.
Iyon ang WebSocket address ng voice protocol.

## 5. Kumonekta mula sa Python nang walang mikropono

`voice_client.py` nagbubukas ng Voice Live WebSocket papunta sa agent mo gamit ang Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) at sarili mong pag-sign in
(`DefaultAzureCredential`). Endpoint ng proyekto at pangalan ng agent lang ang kailangan nito:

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

Ipiniprinta ng kliyente ang pagbati, isinasagawa ang tanong mo, lokal na sinasagot ang anumang pagtawag sa tool, at ipiniprinta ang transcript,
dami ng bumalik na audio, oras bago ang unang audio, at mga uri ng event na natanggap nito. Para iparinig dito ang isang nairekord na
tanong na para bang nagmula ito sa mikropono, magpasa ng 24 kHz, 16-bit, mono WAV file gamit ang `--wav question.wav`; ini-
stream ito ng kliyente nang real-time ang bilis, kasunod ang isang segundong katahimikan para mapansin ng pagtukoy ng turn na tumigil ka na.

### Daloy ng event

Hindi mo kailangang isaulo ang protocol, pero makatutulong sa pag-debug ang pag-alam sa pagkakasunod-sunod:

| Hakbang | Event (server papunta sa kliyente maliban kung binanggit) | Kahulugan |
|---|---|---|
| 1 | `session.created`, `session.updated` | Nagbukas ang session gamit ang mga setting ng agent mo |
| 2 | `response.created`, kasunod ang `response.output_audio.delta` at `response.output_audio_transcript.*` | Pinatutugtog ang pagbati |
| 3 | `conversation.item.create` at `response.create` (mula sa kliyente papunta sa server) | Nagpapadala ka ng nai-type na turn. Kapag audio, ipadala ang `input_audio_buffer.append` sa halip |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Nakita ng pagtukoy ng turn na nagsimula at tumigil kang magsalita (audio lang) |
| 5 | `conversation.item.input_audio_transcription.completed` | Ang text ng sinabi mo |
| 6 | `response.function_call_arguments.done` | Gusto ng agent na gamitin ang tool mo. Tumugon gamit ang isang `function_call_output` item at `response.create` |
| 7 | `response.output_audio.delta` (marami), `response.output_audio_transcript.done` | Ang pasalitang sagot, na hinahati sa maliliit na bahagi at pinatutugtog habang dumarating |
| 8 | `response.done` | Natapos na ang turn. `status` ay `completed`, o sinasabi kung bakit hindi |

Lahat ay JSON text sa iisang WebSocket; ang audio ay base64 sa loob ng `delta`. Sa browser, gagamitin mo ang
parehong mga event, kaya inilalantad ng SDK ang mga ito bilang mga naka-type na object.

## 6. Opsyonal: gumamit ng mikropono

`voice_mic.py` ini-stream ang iyong mikropono papunta sa agent at pinapatugtog ang sagot, na may barge-in (kapag nagsalita ka,
itinatapon ang naka-queue na audio). Gumamit ng headset para hindi marinig ng agent ang sarili nito.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Opsyonal ang hakbang na ito **at hindi ito napatunayan** sa kursong ito: walang audio hardware ang test machine. Kung
> hindi ito gumana nang maayos, subukan ang parehong agent sa playground ng Foundry portal (**Build > Agents >** iyong agent **> Open
> sa playground**) para matukoy kung problema ito sa client o sa agent.

## 7. Latency, gastos, mga rehiyon at seguridad

- **Latency.** Para maging natural ang usapan, dapat dumating ang unang audio nang wala pang isang segundo. Ipinapakita ng client ang
  *oras bago ang unang audio*. Pinahahaba ito ng mga tool call, kaya panatilihing mabilis ang mga tool at gumamit ng pansamantalang tugon (isang maikling
  "sandali lang") para sa mababagal na operasyon. Nagdaragdag ng isang hakbang sa bawat yugto ang cascaded architecture.
- **Gastos.** Nakabatay ang mga singil sa mga audio token at serbisyo sa pagsasalita, kaya may gastos pa rin kahit mahaba ang tahimik na session
  na walang ginagawa. Isara ang mga session na hindi mo na kailangan. Maaaring kasama sa `response.done` event ang tinatayang gastos na
  ipinapakita ng client. Ituring itong pagtatantya, hindi singil.
- **Mga rehiyon at modelo.** Nakadepende ang availability sa rehiyon ng proyekto, modelo, boses at subscription.
  Tingnan ang pahina ng **Models** sa portal, hindi lang ang araling ito.
- **Seguridad.** Huwag kailanman maglagay ng mga key o token sa web page o mobile app. Nagla-sign in ang Python client gamit ang
  iyong pagkakakilanlan sa Microsoft Entra ID. Dapat kumuha ang browser app ng panandaliang kredensyal mula sa **sarili mong
  back end**, na nagtataglay ng pagkakakilanlan at ng Foundry User role. Huwag mag-log ng buong audio o mga transcript: maaaring makakilala ng tao ang
  boses, kaya `.gitignore` hindi isinasama `*.wav`.
- **Mga pananggalang.** Sabihin sa iyong mga tagubilin na hindi dapat humingi ang agent ng mga password o token, gaya ng ginagawa ng mga tagubilin sa
  araling ito, at magdagdag ng patakaran sa kaligtasan ng nilalaman gaya ng nasa [Aralin 5](../lesson-5-hosted-agents-production/README.md).

## 8. Maglinis

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Idagdag ang `--force` dahil kung hindi, hindi matatanggal ang agent kung mayroon pa itong live o kamakailang mga session. Tanggalin ang mga lokal na
`reply.wav` file. Kung `azd` gumawa ito para sa iyo ng nakatalagang proyekto, `azd down` aalisin nito ang **buong resource
group**: huwag itong patakbuhin kailanman laban sa proyektong pinagsasaluhan mo.

## Pag-troubleshoot

| Sintomas | Sanhi | Solusyon |
|---|---|---|
| `azd ai agent invoke` sinasabing hindi makapagsimula ng voice conversation | Hindi text agent ang mga voice agent | Gamitin ang `voice_client.py` o ang playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Wala ang variable | Itakda ito sa endpoint ng proyekto (gamit ang `/api/projects/<project>`) |
| `Could not get an access token` | Hindi naka-sign in | Patakbuhin ang `az login` |
| `403` o may error sa pahintulot sa pagkonekta | Walang role | Humingi ng **Foundry User** sa proyekto |
| Tinatanggihan ang modelo o boses habang dine-deploy | Hindi ito available sa iyong rehiyon | Pumili ng ibang modelo o boses sa pahina ng **Models** sa portal, o pumili ng ibang rehiyon |
| `needs 24 kHz, 16-bit, mono PCM` | Maling format ng WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Tinatapos ng agent ang gawain nang walang audio | Inalis ang modality ng audio output | Panatilihin ang `outputModalities` bilang default o isama ang `audio` |
| Walang transcript ng sinabi mo | Naka-disable ang transcription | Itakda ang `audio.input.transcription.model` sa `azure-speech` |
| Paulit-ulit na sinasagot ng agent ang sarili nito | Ipinapasok ng mga speaker ang tunog sa mikropono | Magsuot ng headset |
| `Timed out waiting for the agent` | Mabagal na tool o kulang ang kapasidad | Taasan ang `--timeout`, tingnan ang tool |

## Mga napatunayan

Sinubukan nang live gamit ang `azure-ai-projects` 2.11.0 at ang pinamamahalaang modelo `gpt-realtime-2.1` (walang
kinailangang mag-deploy ng sarili mong modelo):

- **`azd ai agent init`** gamit ang `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  gumawa ng hugis ng manifest na ginamit dito (`modelType: managed`, `model.id`sa pinakamataas na antas `voice`)Isinusulat nito
  ang aktuwal na endpoint ng proyekto mo sa nabuong `azure.yaml`, kaya huwag i-commit ang file na iyon.
- **`azd deploy`** tinanggap ang manifest at umabot sa "Deploying voice agent", pero sa test machine ay
  tatlong beses itong nag-fail dahil sa `AzureDeveloperCLICredential: exit status 1`mabagal na `az` request ng token na lumampas sa
  maikling timeout ng pag-sign in ng azd. Sa halip, ginawa namin ang parehong bersyon ng agent gamit ang Python SDK
  (`agents.create_version` na may parehong modelo, mga tagubilin, pambungad na pagbati at tool). Kung makita mo ang error na ito,
  paandarin muna ang `az account get-access-token`, saka subukang muli. Hindi nakumpirma sa kursong ito ang matagumpay na azd deployment.
- **`--text "What should I do on day two?"`**: dumating bilang audio ang pambungad na pagbati (humigit-kumulang 9 s)tinawagan ng agent ang
  `get_onboarding_checklist` gamit ang `{"day": 2}`binasa uli ang tatlong item at nag-stream ng humigit-kumulang 14 s ng audio
  na may transcript. 0.78 s ang oras hanggang sa unang audio, kasama ang tool call. Humigit-kumulang 120 event, pangunahin
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` at `response.output_item.added`. Iniulat ng serbisyo ang humigit-kumulang
  0.013 USD para sa turn (isang pagtatantya).
- **`--wav`** gamit ang mono na file na 24 kHz na ini-stream nang real time: sumagot ang agent at tinawagan ang tool
  (unang audio pagkalipas ng 1.5 s), pero nagpakita ang client ng `Heard: (nothing)`, kaya walang transcript ng input na bumalik sa
  takbong iyon. Ituring na hindi pa nakumpirma ang transcript ng sarili mong pananalita.
- Paglilinis: tinanggal ang agent gamit ang force, at ipinakita ng kasunod na listahan na wala nang natira.

## Mga sanggunian

- [Gabay sa mabilisang pagsisimula: Gumawa ng prompt agent na nakabatay sa boses](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Mag-configure ng voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Mga agent sa Microsoft Foundry (mga voice agent, feature na GA at preview)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Mag-deploy ng naka-host na voice agent](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Pagpepresyo para sa mga voice agent](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Mga sinusuportahang rehiyon at limitasyon](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Iskedyul ng pagretiro ng modelo](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Mga susunod na hakbang

- Bumalik sa [Aralin 2: gumawa ng mga agent](../lesson-2-agent-development/README.md).
- Susunod, [Aralin 12: subaybayan ang mga agent sa production](../lesson-12-production-monitoring/README.md). Kailangan ng Application Insights ang mga voice
  chart gaya ng latency ng koneksyon.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->