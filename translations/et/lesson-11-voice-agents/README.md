# Õppetund 11: Anna oma agendile hääl Foundry häälagentidega

> **Olek (kontrollitud Microsoft Learnist 10. detsembril 2026).** Microsoft Foundry **häälagendid on
> üldiselt saadaval (GA)**. Mõned nendega seotud osad on endiselt **eelversioonis**: GPT-Live häälagendid
> (`sub_protocol: live`), `microsoft-realtime-flash-1` mudel, SIP-sidumised, telefonikampaaniad,
> kõnejärgne edastus, tekstisisesed alam-agendid ja WebRTC. Selles õppetunnis kasutatakse ainult GA rada ning kõik
> eelversiooni osad on märgistatud. *Eelversioon* tähendab, et teenustaseme lepingut pole, funktsioonid võivad muutuda ja Microsoft ei
> soovita seda tootmiskeskkonnas kasutada.

> **Mida on valideeritud.** Käitatud 10. detsembril 2026 ajutise Foundry projekti peal:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), hallatava
> häälagendi loomine ning `voice_client.py` koos `--text` ja `--wav` (tervituse, tööriistakutse, transkriptsiooni ja heliga
> tagasi). **Ei käitatud:** `azd deploy` lõpuni (vaata viimast jaotist), mikrofoniklient,
> majutatud ümbrise tee ja mänguväljak. Võrguühenduseta testid käitatakse CI-s ilma Azure'i kontota.

Jaotises [Õppetund 2](../lesson-2-agent-development/README.md) koostasid tekstipõhiseid agente. Paljud päris kasutajad ei
taha kirjutada: nad tahavad rääkida käed-vabad ning kuulda vastust vähem kui sekundiga. Üks **häälagent**
teeb just seda. Selles õppetunnis lood selle ühe `azd` käsuga, juurutad selle ja pead sellega
vestlust Pythoni kaudu **ilma mikrofonita**.

## Mida õpid

- Mille poolest häälagent erineb varem loodud tekstipõhistest agentidest.
- Kaks võimalust selle käitamiseks: **hallatud** (Foundry majutab kõike) või **majutatud ümbris** (sinu kood
  genereerib vastused).
- Mida teevad reaalaja mudeli, hääle, kõnevooru tuvastuse ja transkriptsiooni sätted.
- Kuidas klient ühendub WebSocketi kaudu ning millises järjekorras vestluses sündmusi näed.
- Kuidas testida sisestatud teksti või salvestatud helifailiga ning (soovi korral) mikrofoniga.
- Viivituse, maksumuse, piirkonna ja turvalisuse põhitõed.

## Eeltingimused

1. [Õppetund 2](../lesson-2-agent-development/README.md) (tead, mis on agent, juhised ja tööriist).
2. Microsoft Foundry projekt piirkonnas, kus häälagendid on saadaval (vt
   [toetatud piirkonnad](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ja oma projekti lehte **Mudelid** roll projektis).
3. Foundry kasutaja **roll** see võimaldab agente luua ja kutsuda (Azure CLI-sse sisse logitud).
4. Azure'i arendaja CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 või uuem** koos
   `azure.ai.agents` laiendiga **1.0.0 või uuem** (õppetund käitati versiooniga azd 1.40.2 ja laiendiga 1.3.1), ja
   **Python 3.12 või uuem**.
5. **Märkus kulude kohta.** Häälagentide eest esitatakse arve reaalaja mudeli sisend- ja väljund (helitokenite)ning kõne
   tuvastuse eest transkriptsiooni jaoks ja lisatud telefoni- või avatarifunktsioonide eest. Lühike testvestlus
   maksab sente; avatud seansi hoidmine mitte. Vt
   [Häälepõhiste agentide hinnakujundus](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Seadista Python õppetunni kaustast:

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

## 1. Häälagent või tekstipõhine agent?

Üks **häälagent** on Foundry agent, mille käituskeskkond on reaalajas **kõnest kõnesse** seanss, mitte
päring ja vastus. Heli liigub mõlemas suunas üle ühe avatud ühenduse. Foundry käitab
seanssi läbi **Voice Live'i**, teenuse, mis haldab kõnetuvastust, **kõnevooru vahetust** (ehk teadmist,
millal sa rääkimise lõpetasid), mudelit ja kõnesünteesi.

| | Tekstipõhine agent (Õppetund 2) | Häälagent |
|---|---|---|
| Sisend ja väljund | Tekst, üks päring ja üks vastus | Voogedastatav heli mõlemas suunas (tekst töötab samuti) |
| Ühendus | HTTPS (Responses API) | Üks WebSocket vestluse kohta |
| Kes otsustab, millal kõnevoor lõpeb | Sina (saadad sõnumi) | Teenus (kõnevooru tuvastus) |
| Kas kasutaja saab vahele rääkida? | Ei | Jah (vahele rääkimine) |
| Testimine `azd ai agent invoke` | Jah | **Ei.** See pole häälklient. Kasuta mänguväljakut või Voice Live'i klienti, näiteks selle õppetunni |
| suhtlusrežiim | Muudetav | **Loomisel fikseeritud.** Vahetamiseks loo teine agent |

Kaks **arhitektuuri** on olemas. Teenus valib ühe sinu valitud mudeli põhjal:

| Arhitektuur | Voog | Millal valida |
|---|---|---|
| **Loomulik kõnest kõnesse** (reaalaja mudel) | heli sisse, mudel, heli välja | Soovid kõige loomulikumat ja väikseima viivitusega vestlust. Selles õppetunnis kasutatakse seda |
| **Astmeline** | kõnetuvastus, tekstimudel, kõnesüntees | Vajad tekstimudelit, täielikku kontrolli transkriptsiooni või Azure'i häälte üle ja aktsepteerid suuremat viivitust |

## 2. Hallatud või majutatud ümbris?

| Valik | Kus loogika töötab | Olek | Millal kasutada |
|---|---|---|---|
| **Hallatud häälagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Koodi ega konteinerit pole, **oma mudeli juurutust pole vaja** | GA | Piisab juhistest ja tööriistadest. **See õppetund** |
| Hallatud häälagent oma mudeliga (`modelType: self_deployed`) | Foundry, sinu loodud juurutuses | GA | Pead kasutama enda juurutust (kvoodi, vastavuse või astmelise tekstimudeli tõttu) |
| **Majutatud hääleümbris** (`conversationEngine: { type: hosted_agent }`) | Sinu majutatud agent ([Õppetund 4](../lesson-4-agentdeployment/README.md)) genereerib vastuse teksti; hääleümbris lisab kõne | Vaata Learn artiklit: osad sellest on märgitud eelversiooniks | Sinu loogika vajab kohandatud koodi, näiteks raamistikku või juurdepääsu privaatsetele andmetele |

Mõlemad hallatud valikud pakuvad sama kliendikogemust. Majutatud ümbris lisab ühte
`azure.yaml` (majutatud sihtmärgi ja sellele viitava hääleümbrise `conversationEngine`). Selles õppetunnis
seda ei juurutata; alusta
[Learn-i juhendist](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Vestlust kujundavad sätted

| Säte | Mida see teeb | Selles õppetunnis |
|---|---|---|
| **Mudel** (`model.id`) | Reaalaja kõnemudel. Koos `modelType: managed`, **teenus** majutab seda | `gpt-realtime-2.1` |
| **Hääl** (`voice`, või `audio.output.voice`) | Kuidas agent kõlab. Azure'i standardsed hääled, näiteks `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Kõnevooru tuvastus** (`audio.input.turnDetection`) | Millal helistaja on rääkimise lõpetanud. Vaikimisi sees. Tüüpide hulka kuuluvad `server_vad` (vaikusepõhine), `semantic_vad` ja Azure'i semantilised tüübid | Vaikimisi |
| **Transkriptsioon** (`audio.input.transcription`) | Helistaja öeldu tekst logide ja kuvamise jaoks. Mudeli *nimi* näiteks `azure-speech`, mitte juurutus | Vaikimisi |
| **Tervitus** (`greeting`) | Mida agent ütleb seansi alguses | Mall |
| **Juhised** | Hääle juhised on lühikesed: isiksus, keskkond („kõnes”), toon, eesmärk, piirangud | Vt `azure.yaml` |
| **Tööriistad** (`tools`) | Funktsioonid, mida agent saab kutsuda. Sinu klient käitab `function` tööriista ja tagastab tulemuse | `get_onboarding_checklist` |
| **Helivorming** | Vaikimisi 24 kHz, 16-bitine mono PCM | Sama |

Ava `azure.yaml` selles kaustas. Kõik ülal seadistatav on üks teenuseplokk, koodi pole vaja.
Learn nimetab kõigi täpsemate väljade täieliku loendi
[Häälagendi konfigureerimine](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Vali mudel, jälgides samal ajal kasutuselt kõrvaldamise ajakava.** Reaalaja mudelid kõrvaldatakse kasutuselt avaldatud
> ajakava järgi. 10. detsembril 2026 oli Learnis loetletud, et `gpt-realtime` (2025-08-28) kõrvaldatakse 2. märtsil 2027 (asendus
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. juunil 2027 (asendus `gpt-realtime-2.1-mini`) ja
> `gpt-live-1` 10. septembril 2027 (asendus `gpt-live-1.1`). `azd` abitekst kuvab endiselt
> `gpt-realtime` vaikimisi mudelina, seega määrab see õppetund `gpt-realtime-2.1` selgesõnaliselt. Kontrolli
> [mudeli kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> enne koostamist. Kursuse poliitika `gpt-5.1` tekstipõhiste agentide kohta ei kehti reaalaja mudelitele. Need
> on eraldi mudelipered, millel on omad kuupäevad.

## 4. Häälagendi loomine ja juurutamine

`azd ai agent init --kind prompt-voice` loob manifesti sinu eest. See hoidla sisaldab juba
tulemust Dev Buddy juhiste, tervituse ja tööriistaga, seega võid vahele jätta `init` ja kasutada `azure.yaml` sellisena nagu see on.
Et näha, mida `init` genereerib, käivita see tühjas ajutises kaustas:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Käsk kirjutab `kind: prompt-voice`, `modelType: managed`, `model.id` ja `voice`. `--voice`
lipp on ainult **uute** häälagentide jaoks: hääle hilisemaks muutmiseks redigeeri `azure.yaml`. Pane tähele, et `init` olemasoleva
projektiga käivitamine kirjutab projekti lõpp-punkti samuti faili `azure.yaml`. Ära lisa seda faili koos oma päris
lõpp-punktiga versioonihaldusse.

Selle õppetunni agendi juurutamiseks kopeeri `azure.yaml` tühja kausta ja seejärel käivita `azd ai agent init`
ning vali oma projekt või osuta juba olemasolevale projektile. Järgmised sammud eeldavad, et oled
kaustas, mille `azure.yaml` määratleb `dev-onboarding-voice` teenuse ja azd keskkonna:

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

`azd provision` on vajalik ainult siis, kui projekti pole veel olemas; olemasoleva projekti taaskasutamisel
jäta see vahele. Lõpp-punkti väljundist otsi `endpoints.voice` mis lõpeb `/endpoint/protocols/voice?api-version=v1`.
See on häälprotokolli WebSocket-aadress.

## 5. Ühenda Pythonist ilma mikrofonita

`voice_client.py` avab Voice Live'i WebSocketi sinu agendiga Foundry SDK abil
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ja sinu enda sisselogimisega
(`DefaultAzureCredential`). Vaja on ainult projekti lõpp-punkti ja agendi nime:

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

Klient prindib tervituse, esitab sinu küsimuse, vastab tööriistakutsele lokaalselt ja prindib transkriptsiooni,
tagastatud heli hulga, esimese heli saabumise aja ja saadud sündmuste tüübid. Et agent kuuleks salvestatud
küsimust nagu mikrofonist, anna 24 kHz, 16-bitine mono WAV-fail koos `--wav question.wav`; klient
voogedastab seda reaalajas kiirusega, millele järgneb sekund vaikust, et kõnevooru tuvastus märkaks, et lõpetasid rääkimise.

### Sündmuste voog

Protokolli pole vaja pähe õppida, kuid järjestuse tundmine aitab siluda:

| Samm | Sündmus (serverilt kliendile, kui pole teisiti märgitud) | Tähendus |
|---|---|---|
| 1 | `session.created`, `session.updated` | Seanss avati sinu agendi sätetega |
| 2 | `response.created`, seejärel `response.output_audio.delta` ja `response.output_audio_transcript.*` | Tervitus esitatakse |
| 3 | `conversation.item.create` ja `response.create` (klient serverile) | Sa saadad tekstilise kõnevooru. Heli korral saadad `input_audio_buffer.append` selle asemel |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Kõnevooru tuvastus märkas, et alustasid ja lõpetasid rääkimise (ainult heli korral) |
| 5 | `conversation.item.input_audio_transcription.completed` | Sinu öeldu tekst |
| 6 | `response.function_call_arguments.done` | Agent soovib kasutada sinu tööriista. Sa vastad `function_call_output` elemendiga ja `response.create` |
| 7 | `response.output_audio.delta` (mitu), `response.output_audio_transcript.done` | Räägitud vastus väikeste tükkidena, mida esitad nende saabudes |
| 8 | `response.done` | Kõnevoor lõppes. `status` on `completed`, või ütleb, miks mitte |

Kogu teave on ühel WebSocketil JSON-tekstina; heli on selle sees base64-vormingus `delta`. Brauseris kasutaksid
samu sündmusi, mistõttu SDK esitab need tüübistatud objektidena.

## 6. Valikuline: kasuta mikrofoni

`voice_mic.py` suunab sinu mikrofoni heliagendile ja esitab vastuse, võimaldades vahele rääkida (kui räägid,
järjekorras olev heli jäetakse kõrvale). Kasuta peakomplekti, et agent ennast ise ei kuuleks.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> See etapp on **valikuline ja selle toimimist pole kontrollitud** selles kursuses: testmasinal polnud heliriistvara. Kui
> see ei tööta õigesti, katseta sama agenti Foundry portaali mänguväljakul (**Koosta > agendid >** oma agent **> Ava
> mänguväljakul**) et teha kindlaks, kas probleem on kliendis või agendis.

## 7. Latentsus, kulu, regioonid ja turvalisus

- **Latentsus.** Loomulik vestlus eeldab, et esimene heli saabub tublisti vähem kui sekundiga. Klient prindib
  *aja esimese helini*. Sellele lisanduvad tööriistakutsed, seega hoia tööriistad kiired ning kasuta vahevastust (lühikest
  „üks hetk”) aeglaste tööriistade puhul. Kaskaadarhitektuur lisab igas etapis ühe lisahüppe.
- **Kulu.** Tasud sõltuvad helitokenitest ja kõneteenustest, seega ka pikk vaikne seanss ikkagi
  maksab. Sulge seansid, mida enam ei vaja. Sündmus `response.done` võib sisaldada hinnangulist kulu, mille
  klient prindib. Käsitle seda hinnanguna, mitte arvena.
- **Regioonid ja mudelid.** Saadavus sõltub projekti regioonist, mudelist, häälest ja tellimusest.
  Vaata portaali lehte **Mudelid** , mitte ainult seda õppetükki.
- **Turvalisus.** Ära kunagi pane võtmeid ega tokeneid veebilehele või mobiilirakendusse. Pythoni klient logib sisse sinu
  Microsoft Entra ID identiteediga. Brauserirakendus peaks hankima lühiajalise mandaadi **enda
  taustsüsteemist,**, kus hoitakse identiteeti ja Foundry User rolli. Ära logi täielikke helisalvestisi ega transkriptsioone:
  hääl võib inimest tuvastada, mistõttu `.gitignore` välistab `*.wav`.
- **Kaitsepiirded.** Ütle juhistes, et agent ei tohi küsida paroole ega tokeneid, nagu on tehtud ka selle
  õppetüki juhistes, ning lisa sisuturbe eeskiri, nagu on tehtud [5. õppetükis](../lesson-5-hosted-agents-production/README.md).

## 8. Koristamine

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Lisa `--force` kuna aktiivsete või hiljutiste seanssidega agenti muidu ei kustutata. Kustuta kohalikud
`reply.wav` failid. Kui `azd` lõid enda jaoks spetsiaalse projekti, `azd down` kustutab **kogu ressursi
rühma**: ära kunagi käivita seda jagatud projekti puhul.

## Tõrkeotsing

| Sümptom | Põhjus | Lahendus |
|---|---|---|
| `azd ai agent invoke` ütleb, et ei saa häälvestlust alustada | Hääleagendid pole tekstipõhised agendid | Kasuta `voice_client.py` või mänguväljakut |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Muutuja puudub | Määra selle väärtuseks projekti lõpp-punkt (käsuga `/api/projects/<project>`) |
| `Could not get an access token` | Pole sisse logitud | Käivita `az login` |
| `403` või ühenduse loomisel ilmneb õiguste tõrge | Roll puudub | Palu määrata **Foundry User** projektis |
| Mudeli või hääle juurutamine lükatakse tagasi | Pole sinu regioonis saadaval | Vali portaali lehel mõni muu mudel või hääl **Mudelid** või kasuta teist regiooni |
| `needs 24 kHz, 16-bit, mono PCM` | Vale WAV-vorming | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent lõpetab töö heli esitamata | Heliväljundi modaalsus on eemaldatud | Jäta `outputModalities` vaikeseadeks või lisa `audio` |
| Sinu öeldut ei transkribeerita | Transkribeerimine on keelatud | Määra `audio.input.transcription.model` väärtuseks `azure-speech` |
| Agent vastab pidevalt iseendale | Kõlarite heli jõuab mikrofoni | Kasuta peakomplekti |
| `Timed out waiting for the agent` | Aeglane tööriist või ebapiisav läbilaskevõime | Suurenda `--timeout`, kontrolli tööriista |

## Mida kontrolliti

Kontrollitud töötavas süsteemis versiooniga `azure-ai-projects` 2.11.0 ja hallatud mudeliga `gpt-realtime-2.1` (oma mudeli
juurutamist polnud vaja):

- **`azd ai agent init`** käsuga `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  saadi siin kasutatud manifesti struktuur (`modelType: managed`, `model.id`, ülemise taseme `voice`). See kirjutab
  sinu tegeliku projekti lõpp-punkti loodud faili `azure.yaml`, seega ära seda faili versioonihaldusse lisa.
- **`azd deploy`** võttis manifesti vastu ja jõudis etappi „Deploying voice agent”, kuid testmasinas
  ebaõnnestus kolm korda veaga `AzureDeveloperCLICredential: exit status 1`: aeglane `az` tokenipäring ületas
  azd lühikese sisselogimise ajalimiidi. Selle asemel lõime sama agendiversiooni Pythoni SDK abil
  (`agents.create_version` sama mudeli, juhiste, tervituse ja tööriistaga). Kui näed seda tõrget,
  soojenda ühendust käsuga `az account get-access-token`, seejärel proovi uuesti. Selles kursuses ei kinnitatud azd juurutamise edukat lõpuleviimist.
- **`--text "What should I do on day two?"`**: tervitus saabus helina (umbes 9 s pärast), agent kutsus välja
  `get_onboarding_checklist` käsuga `{"day": 2}`, luges kolm üksust ette ja voogedastas umbes 14 s heli
  koos transkriptsiooniga. Aeg esimese helini oli koos tööriistakutsega 0,78 s. Umbes 120 sündmust, peamiselt
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ja `response.output_item.added`. Teenus teatas, et kulu oli umbes
  0,013 USD selle käigu eest (hinnanguliselt).
- **`--wav`** reaalajas voogedastatud 24 kHz monohelifaili korral: agent vastas ja kutsus tööriista välja
  (esimene heli saabus 1,5 s pärast), kuid klient prindis `Heard: (nothing)`, seega sisendi transkriptsiooni ei saadud
  selle käivituse ajal. Käsitle enda kõne transkriptsiooni kinnitamata tulemusena.
- Koristamine: agent kustutati sundkustutamisega ja hilisem loend näitas, et agente polnud alles.

## Allikad

- [Alustamisjuhend: häälpõhise prompt-agendi loomine](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Hääleagendi seadistamine](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agendid Microsoft Foundrys (hääleagendid, üldkättesaadavus ja eelvaatefunktsioonid)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Hostitud hääleagendi juurutamine](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Häälpõhiste agentide hinnakujundus](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Toetatud regioonid ja piirangud](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Järgmised sammud

- Tagasi: [2. õppetükk: agentide loomine](../lesson-2-agent-development/README.md).
- Järgmisena: [12. õppetükk: agentide jälgimine tootmiskeskkonnas](../lesson-12-production-monitoring/README.md). Hääle
  diagrammid, näiteks ühenduse latentsus, vajavad Application Insightsi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->