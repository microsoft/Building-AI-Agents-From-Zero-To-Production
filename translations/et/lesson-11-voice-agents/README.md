# Õppetund 11: Anna oma agendile hääl Foundry häälagentidega

> **Olek (kontrollitud Microsoft Learnis 10. detsembril 2026).** Microsoft Foundry **häälagendid on
> üldiselt saadaval (GA)**. Mõned nendega seotud osad on endiselt **eelvaates**: GPT-Live’i häälagendid
> (`sub_protocol: live`), mudel `microsoft-realtime-flash-1` SIP-sidumised, telefonikampaaniad,
> kõnejärgne edastus, tekstisisesed alamagendid ja WebRTC. Selles õppetunnis kasutatakse ainult üldiselt saadaval olevat varianti ning iga
> eelvaatefunktsioon on märgitud. *Eelvaade* tähendab, et teenustaseme lepingut pole, funktsioonid võivad muutuda ning Microsoft ei
> soovita seda tootmiskeskkonnas kasutada.

> **Mida on valideeritud.** Reaalajas katsetatud 10. detsembril 2026 ajutises Foundry projektis:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), hallatud
> häälagendi loomine ja `voice_client.py` tervituse, tööriistakutse, transkriptsiooni ja heli `--text` katsetamine `--wav` (tervituse, tööriistakutse, transkriptsiooni ja heli
> tagasi). **Ei käivitatud:** `azd deploy` lõpuni (vaadake viimast jaotist), mikrofoniklient,
> majutatud ümbrise variant ja mänguväljak. Võrguühenduseta teste käitatakse CI-s Azure’i kontota.

Õppetunnis [Õppetund 2](../lesson-2-agent-development/README.md) ei
soovi tippida: nad tahavad rääkida käed-vabad režiimis ja kuulda vastust vähem kui sekundiga. A **häälagent**
teeb täpselt seda. Selles õppetunnis loote sellise agendi üheainsa `azd` käsuga, juurutate selle ja peate temaga
vestlust Pythonist **ilma mikrofonita**.

## Mida õpid

- Kuidas häälagent erineb varem loodud tekstagentidest.
- Kaks viisi selle käitamiseks: **hallatud** (Foundry majutab kõike) või **majutatud ümbris** (teie kood
  genereerib vastused).
- Mida teevad reaalajamudeli, hääle, voorutuvastuse ja transkriptsiooni sätted.
- Kuidas klient ühendub WebSocketi kaudu ja millises järjekorras näete vestluse sündmusi.
- Kuidas testida sisestatud teksti või salvestatud helifailiga ning (soovi korral) mikrofoniga.
- Latentsuse, kulu, piirkonna ja turvalisuse põhialused.

## Eeltingimused

1. [Õppetund 2](../lesson-2-agent-development/README.md) (tead, mis on agent, juhised ja tööriist).
2. Microsoft Foundry projekt piirkonnas, kus häälagendid on saadaval (vt
   [toetatud piirkondi](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ja **Mudelid** oma projekti leht).
3. Foundry kasutaja **roll** projektis (see võimaldab teil agente luua ja käivitada).
4. Azure CLI-sse sisse logitud (`az login`), **Azure Developer CLI (`azd`) 1.37.0 või uuem** laiendusega
   `azure.ai.agents` laiend **1.0.0 või uuem** (õppetundi käitati versiooniga azd 1.40.2 ja laiendiga 1.3.1)ning
   **Python 3.12 või uuem**.
5. **Kulude märkus.** Häälagentide eest arvestatakse reaalajamudeli sisend- ja väljundarvestust (helitokenite)kõnetuvastuse
   transkriptsiooni jaoks ja kõigi lisatud telefoni- või avatari funktsioonide eest. Lühike testvestlus
   maksab mõne sendi; avatud sessiooni hoidmine mitte. Vaadake
   [häälpõhiste agentide hinnakirja](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Seadistage Python õppetunni kaustast:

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

## 1. Häälagent või tekstagent?

Üks **häälagent** on Foundry agent, mille käituskeskkond on reaalajas **kõnest kõneks** sessioon, mitte päringu-vastuse vahetus. Heli liigub mõlemas suunas üle ühe avatud ühenduse. Foundry käitab sessiooni
sessiooni
teenuse kaudu **Voice Live’i**, teenus, mis haldab kõnetuvastust, **vooruvahetust** (teades
millal lõpetasite rääkimise), mudelit ja kõnesünteesi.

| | Tekstiagent (Õppetund 2) | Häälagent |
|---|---|---|
| Sisend ja väljund | Tekst, üks päring ja üks vastus | Kahesuunaline voogedastusega heli (tekst töötab samuti) |
| Ühendus | HTTPS (Responses API) | Üks WebSocket vestluse kohta |
| Kes otsustab, millal voor lõpeb | Teie (saadate sõnumi) | Teenus (voorutuvastus) |
| Kas kasutaja saab vahele rääkida? | Ei | Jah (vahele rääkimine) |
| Testimine `azd ai agent invoke` | Jah | **Ei.** See ei ole häälklient. Kasutage mänguvälja või Voice Live’i klienti, näiteks selle õppetunni |
| suhtlusrežiim | Muudetav | **Loomisel määratud.** Vahetamiseks looge teine agent |

Kaks **arhitektuuri** on olemas. Teenus valib ühe teie valitud mudeli põhjal:

| Arhitektuur | Voog | Valige see, kui |
|---|---|---|
| **Natiivne kõnest kõneks** (reaalajamudel) | heli sisse, mudel, heli välja | Soovite kõige loomulikumat ja väikseima latentsusega vestlust. Selles õppetunnis kasutatakse seda |
| **Kaskaad** | kõnetuvastus, tekstimudel, kõnesüntees | Vajate tekstimudelit, täielikku kontrolli transkriptsiooni või Azure’i häälte üle ning nõustute suurema latentsusega |

## 2. Hallatud või majutatud ümbris?

| Valik | Mis käitab teie loogikat | Olek | Kasutage seda, kui |
|---|---|---|---|
| **Hallatud häälagent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Koodi ega konteinerit pole, **teil pole enda mudelijuurutust** | GA | Piisab juhistest ja tööriistadest. **See õppetund** |
| Hallatud häälagent enda mudeliga (`modelType: self_deployed`) | Foundry, teie loodud juurutuses | GA | Peate kasutama enda juurutust (kvoot, vastavusnõuded või kaskaadne tekstimudel) |
| **Majutatud hääleümbris** (`conversationEngine: { type: hosted_agent }`) | Teie majutatud agent ([Õppetund 4](../lesson-4-agentdeployment/README.md)) loob vastuse teksti; hääleümbris lisab kõne | Kontrollige Learn’i artiklit: osa sellest on märgitud eelvaateks | Teie loogika vajab kohandatud koodi, näiteks raamistikku või juurdepääsu privaatandmetele |

Mõlemad hallatud variandid pakuvad sama kliendikogemust. Majutatud ümbris lisab ühte
`azure.yaml` (majutatud sihtmärgi ja sellele osutava hääleümbrise koos `conversationEngine`). Selles õppetunnis
seda ei juurutata; alustage
[Learn’i juhendist](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Vestlust kujundavad sätted

| Säte | Mida see teeb | Selles õppetunnis |
|---|---|---|
| **Mudel** (`model.id`) | Reaalaja kõnemudel. Kui kasutatakse `modelType: managed`, siis **teenus** majutab seda | `gpt-realtime-2.1` |
| **Hääl** (`voice`või `audio.output.voice`) | Kuidas agent kõlab. Azure’i standardhääled, näiteks `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Voorutuvastus** (`audio.input.turnDetection`) | Millal helistaja on rääkimise lõpetanud. Vaikimisi sisse lülitatud. Tüüpide hulka kuuluvad `server_vad` (vaikusepõhine), `semantic_vad` ja Azure’i semantilised tüübid | Vaikimisi |
| **Transkriptsioon** (`audio.input.transcription`) | Helistaja öeldu tekst logide ja kuvamise jaoks. Mudeli *nimi* näiteks `azure-speech`, mitte juurutus | Vaikimisi |
| **Tervitus** (`greeting`) | Mida agent ütleb sessiooni alguses | Mall |
| **Juhised** | Häälviibad on lühikesed: isikupära, keskkond („kõnes”), toon, eesmärk ja kaitsepiirangud | Vt `azure.yaml` |
| **Tööriistad** (`tools`) | Funktsioonid, mida agent saab kutsuda. Teie klient käitab `function` tööriista ja tagastab tulemuse | `get_onboarding_checklist` |
| **Helivorming** | Vaikimisi 24 kHz, 16-bitine mono-PCM | Sama |

Ava `azure.yaml` selles kaustas. Kõik ülal määratud seaded on ühes teenuseplokis, ilma koodita.
Learn loetleb kõigi täpsemate väljade täieliku nimekirja
[Häälagendi konfigureerimine](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Valige mudel, hoides kasutuselt kõrvaldamise ajakava avatuna.** Reaalajamudelite kasutuselt kõrvaldamine toimub avaldatud
> ajakava järgi. 10. detsembril 2026 oli Learnis loetletud `gpt-realtime` (2025-08-28) kasutuselt kõrvaldamine 2. märtsil 2027 (asendus
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. juunil 2027 (asendus `gpt-realtime-2.1-mini`) ja
> `gpt-live-1` 10. septembril 2027 (asendus `gpt-live-1.1`). `azd` abimaterjal näitab endiselt
> `gpt-realtime` vaikevalikuna, seega määrab see õppetund `gpt-realtime-2.1` selgesõnaliselt. Kontrollige
> [mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> enne loomist. Kursuse poliitika `gpt-5.1` tekstagentide kohta ei kehti reaalajamudelitele. Need
> on eraldi mudelipered oma kuupäevadega.

## 4. Häälagendi loomine ja juurutamine

`azd ai agent init --kind prompt-voice` loob manifesti teie eest. See hoidla sisaldab juba
Dev Buddy juhiste, tervituse ja tööriistaga tulemust, seega võite vahele jätta `init` selle sammu ja kasutada `azure.yaml` seda sellisena, nagu see on.
Et näha, mida `init` genereerib, käivitage see tühjas ajutises kaustas:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Käsk kirjutab `kind: prompt-voice`, `modelType: managed`, `model.id` ja `voice`. `--voice`
lipp on mõeldud ainult **uutele** häälagentidele: hääle hilisemaks muutmiseks muutke `azure.yaml`. Pange tähele, et `init` olemasoleva
projektiga käivitamine kirjutab ka projekti lõpp-punkti faili `azure.yaml`. Ärge lisage seda faili versioonihaldusse, kui selles on teie päris
lõpp-punkt.

Selle õppetunni agendi juurutamiseks kopeerige `azure.yaml` see tühja kausta ja käivitage seejärel `azd ai agent init`
ning valige oma projekt või osutage juba olemasolevale projektile. Järgmistes juhistes eeldatakse, et asute
kaustas, mille `azure.yaml` määratleb `dev-onboarding-voice` teenuse ja azd-keskkonna:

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
jätke see vahele. Lõpp-punkti väljundist otsige `endpoints.voice` lõpuga `/endpoint/protocols/voice?api-version=v1`.
See on hääleprotokolli WebSocketi aadress.

## 5. Ühenduse loomine Pythonist ilma mikrofonita

`voice_client.py` avab Foundry SDK abil teie agendiga Voice Live’i WebSocketi
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ja teie enda sisselogimisega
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

Klient prindib tervituse, esitab teie küsimuse, vastab tööriistakutsele kohapeal ja prindib transkriptsiooni,
tagastatud heli hulga, esimese helini kulunud aja ning vastuvõetud sündmuste tüübid. Et lasta sel salvestatud
küsimust kuulata nii, nagu see tuleks mikrofonist, edastage 24 kHz, 16-bitine mono WAV-fail argumendiga `--wav question.wav`; klient
voogedastab seda reaalajas, millele järgneb sekund vaikust, et voorutuvastus märkaks, et lõpetasite rääkimise.

### Sündmuste voog

Protokolli pole vaja pähe õppida, kuid järjekorra teadmine aitab silumisel:

| Samm | Sündmus (serverilt kliendile, kui pole märgitud teisiti) | Tähendus |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sessioon avati teie agendi sätetega |
| 2 | `response.created`, seejärel `response.output_audio.delta` ja `response.output_audio_transcript.*` | Tervitus esitatakse |
| 3 | `conversation.item.create` ja `response.create` (kliendilt serverile) | Saadate tekstvooru. Heli puhul saadate `input_audio_buffer.append` selle asemel |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Voorutuvastus tuvastas, et alustasite ja lõpetasite rääkimise (ainult heli puhul) |
| 5 | `conversation.item.input_audio_transcription.completed` | Teie öeldu tekst |
| 6 | `response.function_call_arguments.done` | Agent soovib teie tööriista. Vastate `function_call_output` elemendiga ja `response.create` |
| 7 | `response.output_audio.delta` (mitu), `response.output_audio_transcript.done` | Öeldud vastus väikeste tükkidena, mida esitate nende saabumisel |
| 8 | `response.done` | Voor lõppes. `status` on `completed`, või ütleb, miks mitte |

Kogu sisu on ühel WebSocketil JSON-tekstina; heli on selle sees base64-vormingus `delta`. Brauseris kasutaksite
samu sündmusi, mistõttu SDK esitab need tüübistatud objektidena.

## 6. Valikuline: kasuta mikrofoni

`voice_mic.py` voogedastab sinu mikrofoni heli agendile ja esitab vastuse, võimaldades katkestamist (kui räägid,
järjekorras olev heli jäetakse kõrvale). Kasuta peakomplekti, et agent ennast ise ei kuuleks.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> See samm on **valikuline ja selle toimimist pole valideeritud** sellel kursusel: testmasinal polnud heliriistvara. Kui
> see ei tööta korralikult, testi sama agenti Foundry portaali mänguväljakul (**Loo > agendid >** oma agent **> Ava
> mänguväljakul**) et teha kindlaks, kas probleem on kliendis või agendis.

## 7. Latentsus, kulu, regioonid ja turvalisus

- **Latentsus.** Loomulikuks vestluseks peab esimene heli saabuma tublisti vähem kui sekundiga. Klient kuvab
  *aega esimese helini*. Tööriistakutsed lisavad viivitust, seega hoia tööriistad kiired ja kasuta vahevastust (lühikest
  „üks hetk“) aeglaste toimingute jaoks. Kaskaadarhitektuur lisab igas etapis ühe viivituse.
- **Kulu.** Tasud sõltuvad helitokenitest ja kõneteenustest, nii et ka pikk vaikne seanss läheb
  maksma. Sulge seansid, mida enam ei vaja. Sündmus `response.done` võib sisaldada hinnangulist kulu, mille
  klient kuvab. Käsitle seda hinnanguna, mitte arvena.
- **Regioonid ja mudelid.** Saadavus sõltub projekti regioonist, mudelist, häälest ja tellimusest.
  Kontrolli portaali lehte **Mudelid** mitte ainult seda õppetundi.
- **Turvalisus.** Ära pane võtmeid ega tokeneid veebilehele ega mobiilirakendusse. Pythoni klient logib sisse sinu
  Microsoft Entra ID identiteediga. Brauserirakendus peaks hankima lühiajalise mandaadi **enda
  tagarakendusest**, mis haldab identiteeti ja Foundry User rolli. Ära logi kogu heli ega transkriptsioone:
  hääl võib isiku tuvastada, mistõttu `.gitignore` see välistab `*.wav`.
- **Kaitsepiirded.** Ütle juhistes, et agent ei tohi küsida paroole ega tokeneid, nagu on tehtud ka selle
  õppetunni juhistes, ning lisa sisuturbe poliitika, nagu [5. õppetunnis](../lesson-5-hosted-agents-production/README.md).

## 8. Koristamine

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Lisa `--force` sest muidu agenti ei kustutata, kui tal on käimasolevaid või hiljutisi seansse. Kustuta kohalikud
`reply.wav` failid. Kui `azd` lõi sinu jaoks spetsiaalse projekti, `azd down` kustutab **kogu ressursi
rühma**: ära käivita seda kunagi projektis, mida jagad teistega.

## Tõrkeotsing

| Sümptom | Põhjus | Lahendus |
|---|---|---|
| `azd ai agent invoke` ütleb, et ei saa häälvestlust alustada | Hääleagendid ei ole tekstagendid | Kasuta `voice_client.py` või mänguväljakut |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Muutuja puudub | Määra selle väärtuseks projekti lõpp-punkt (abil `/api/projects/<project>`) |
| `Could not get an access token` | Pole sisse logitud | Käivita `az login` |
| `403` või ühendamisel ilmneb õiguste tõrge | Roll puudub | Palu määrata projektile roll **Foundry User** projektis |
| Mudel või hääl lükatakse juurutamisel tagasi | Pole sinu regioonis saadaval | Vali portaali lehelt mõni muu mudel või hääl **Mudelid** või kasuta teist regiooni |
| `needs 24 kHz, 16-bit, mono PCM` | Vale WAV-vorming | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent lõpetab ilma helita | Heliväljundi modaalsus on eemaldatud | Jäta `outputModalities` vaikeväärtuseks või lisa `audio` |
| Sinu öeldu kohta pole transkriptsiooni | Transkriptsioon on keelatud | Määra `audio.input.transcription.model` väärtuseks `azure-speech` |
| Agent vastab pidevalt iseendale | Kõlaritest kostuv heli jõuab mikrofoni | Kasuta peakomplekti |
| `Timed out waiting for the agent` | Aeglane tööriist või piiratud maht | Suurenda `--timeout`, kontrolli tööriista |

## Mida valideeriti

Kontrolliti reaalajas versiooniga `azure-ai-projects` 2.11.0 ja hallatud mudeliga `gpt-realtime-2.1` (ühtegi mudelit
sinu enda juurutada polnud vaja):

- **`azd ai agent init`** koos `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  tekitas siin kasutatud manifesti struktuuri (`modelType: managed`, `model.id`, tipptaseme `voice`). See kirjutab
  sinu tegeliku projekti lõpp-punkti genereeritud `azure.yaml`faili, seega ära seda sisse kanna.
- **`azd deploy`** võttis manifesti vastu ja jõudis olekusse „Deploying voice agent“, kuid testmasinas
  ebaõnnestus kolm korda veaga `AzureDeveloperCLICredential: exit status 1`: aeglane `az` tokenipäring ületas
  azd lühikese sisselogimise ajalimiidi. Lõime sama agendi versiooni selle asemel Pythoni SDK-ga
  (`agents.create_version` sama mudeli, juhiste, tervituse ja tööriistaga). Kui näed seda tõrget,
  soojenda ühendus üles käsuga `az account get-access-token`, seejärel proovi uuesti. Sellel kursusel ei kinnitatud, et azd juurutamine õnnestub probleemideta.
- **`--text "What should I do on day two?"`**: tervitus saabus helina (umbes 9 sekundi pärast), agent kutsus välja
  `get_onboarding_checklist` käsuga `{"day": 2}`, luges need kolm üksust ette ja voogedastas umbes 14 sekundit heli
  koos transkriptsiooniga. Esimese helini kulus koos tööriistakutsega 0,78 sekundit. Umbes 120 sündmust, peamiselt
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ja `response.output_item.added`. Teenus teatas ligikaudu
  0,013 USA dollarit selle käigu eest (hinnanguliselt).
- **`--wav`** 24 kHz monofoonilise failiga, mida voogedastati reaalajas: agent vastas ja kutsus tööriista välja
  (esimene heli saabus 1,5 sekundi pärast), kuid klient kuvati `Heard: (nothing)`, seega sisendi transkriptsiooni ei saabunud
  selle käivituse ajal. Käsitle enda kõne transkriptsiooni kinnitamata tulemusena.
- Koristamine: agent kustutati sunniviisiliselt ning hilisem loend näitas, et ühtegi polnud alles.

## Allikad

- [Kiirstart: häälpõhise prompt-agendi loomine](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Hääleagendi konfigureerimine](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agendid Microsoft Foundrys (hääleagendid, GA ja eelvaatefunktsioonid)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Hostitud hääleagendi juurutamine](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Häälpõhiste agentide hinnad](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Toetatud regioonid ja piirangud](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Mudelite kasutuselt kõrvaldamise ajakava](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Järgmised sammud

- Tagasi [2. õppetund: agentide loomine](../lesson-2-agent-development/README.md).
- Järgmisena: [12. õppetund: agentide jälgimine tootmiskeskkonnas](../lesson-12-production-monitoring/README.md). Hääle
  graafikud, näiteks ühenduse latentsus, vajavad Application Insightsi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->