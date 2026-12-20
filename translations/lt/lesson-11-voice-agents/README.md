# 11 pamoka: suteikite savo agentui balsą naudodami Foundry balso agentus

> **Būsena (patikrinta pagal Microsoft Learn 2026 m. gruodžio 10 d.).** Microsoft Foundry **balso agentai yra
> visuotinai pasiekiami (GA)**. Kai kurios su jais susijusios dalys vis dar yra **peržiūros**: GPT-Live balso agentai
> (`sub_protocol: live`), `microsoft-realtime-flash-1` modelis, SIP susiejimai, telefonijos kampanijos,
> duomenų perdavimas pasibaigus skambučiui, įterptiniai antriniai agentai ir WebRTC. Šioje pamokoje naudojamas tik GA metodas, o kiekviena
> peržiūros funkcija pažymėta. *Peržiūra* reiškia, kad nėra paslaugų lygio sutarties, funkcijos gali keistis, o Microsoft
> nerekomenduoja jų naudoti gamyboje.

> **Kas patikrinta.** 2026 m. gruodžio 10 d. išbandyta tiesiogiai su laikinu Foundry projektu:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), sukuriant valdomą
> balso agentą ir `voice_client.py` su `--text` ir `--wav` (pasisveikinimu, įrankio iškvietimu, transkriptu ir garso
> gavimu). **Neišbandyta:** `azd deploy` iki galo (žr. paskutinį skyrių), mikrofono klientas,
> priglobto apvalkalo metodas ir žaidimų aikštelė. Neprisijungus vykdomi testai CI aplinkoje be Azure paskyros.

2 pamokoje [2 pamokoje](../lesson-2-agent-development/README.md) nenori rašyti: jie nori kalbėti laisvomis rankomis ir išgirsti atsakymą greičiau nei per sekundę. A
norite rašyti: jie nori kalbėti laisvomis rankomis ir išgirsti atsakymą greičiau nei per sekundę. A **balso agentas**
atlieka būtent tai. Šioje pamokoje jį sukursite viena `azd` komanda, įdiegsite ir su juo
kalbėsitės naudodami Python **be mikrofono**.

## Ko išmoksite

- Kuo balso agentas skiriasi nuo anksčiau sukurtų tekstinių agentų.
- Du būdai jį paleisti: **valdomas** (Foundry priglobia viską) arba **priglobtas apvalkalas** (jūsų kodas
  generuoja atsakymus).
- Ką daro realiojo laiko modelio, balso, ėjimų aptikimo ir transkripcijos nustatymai.
- Kaip klientas prisijungia per WebSocket ir kokia įvykių seka rodoma pokalbio metu.
- Kaip testuoti įvedant tekstą arba naudojant įrašytą garso failą ir (pasirinktinai) naudojant mikrofoną.
- Delsos, kainos, regiono ir saugos pagrindai.

## Būtinosios sąlygos

1. [2 pamokoje](../lesson-2-agent-development/README.md) (sužinojote, kas yra agentas, instrukcijos ir įrankis).
2. Microsoft Foundry projektas regione, kuriame pasiekiami balso agentai (žr.
   [palaikomus regionus](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ir jūsų projekto puslapį **Modeliai** savo projekto).
3. vaidmuo **Foundry User** vaidmuo projekte (jis leidžia kurti agentus ir juos iškviesti).
4. Prisijungta prie Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 arba naujesnė versija** su
   `azure.ai.agents` plėtiniu **1.0.0 arba naujesnė versija** (pamoka vykdyta su azd 1.40.2 ir plėtiniu 1.3.1), ir
   **Python 3.12 arba naujesnė versija**.
5. **Pastaba apie kainą.** Už balso agentus mokama už realiojo laiko modelio įvesties ir išvesties (garso žetonus), kalbos
   atpažinimą transkriptui ir visas pridėtas telefono ar avataro funkcijas. Trumpas bandomasis pokalbis
   kainuoja kelis centus; atvira sesija – ne. Žr.
   [balsu valdomų agentų kainodarą](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Įdiekite Python iš pamokos aplanko:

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

## 1. Balso agentas ar tekstinis agentas?

Balso **balso agentas** yra Foundry agentas, kurio vykdymo aplinka – tiesioginė **kalbos ir garso** sesija, o ne
užklausa ir atsakymas. Garsas perduodamas abiem kryptimis vienu atviru ryšiu. Foundry vykdo
sesiją naudodama **Voice Live**, paslaugą, kuri apdoroja kalbos atpažinimą, **ėjimų kaitą** ((nustato,
kada nustojote kalbėti)), modelį ir kalbos sintezę.

| | Tekstinis agentas (2 pamoka) | Balso agentas |
|---|---|---|
| Įvestis ir išvestis | Tekstas, viena užklausa ir vienas atsakymas | Srautinis garsas abiem kryptimis (veikia ir tekstas) |
| Ryšys | HTTPS (Responses API) | Po vieną WebSocket kiekvienam pokalbiui |
| Kas nusprendžia, kada baigiasi ėjimas | Jūs (siunčiate pranešimą) | Paslauga (ėjimų aptikimas) |
| Ar naudotojas gali pertraukti? | Ne | Taip (įsiterpimas) |
| Testuoti su `azd ai agent invoke` | Taip | **Ne.** Tai nėra balso klientas. Naudokite žaidimų aikštelę arba Voice Live klientą, pavyzdžiui, šios pamokos |
| Sąveikos režimas | Keičiamas | **Nustatomas kuriant.** Norėdami pakeisti, sukurkite kitą agentą |

Egzistuoja dvi **architektūros** . Paslauga pasirenka vieną pagal jūsų pasirinktą modelį:

| Architektūra | Srautas | Rinkitės, kai |
|---|---|---|
| **Natūralus kalbos ir garso režimas** (realaus laiko modelis) | garso įvestis, modelis, garso išvestis | Norite natūraliausio pokalbio su mažiausia delsa. Šioje pamokoje naudojamas šis būdas |
| **Pakopinis** | kalbos atpažinimas, tekstinis modelis, kalbos sintezė | Jums reikia tekstinio modelio, visiškos transkripcijos arba Azure balsų kontrolės ir priimtina didesnė delsa |

## 2. Valdomas agentas ar priglobtas apvalkalas?

| Parinktis | Kas vykdo jūsų logiką | Būsena | Kada naudoti |
|---|---|---|---|
| **Valdomas balso agentas** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Be kodo, be konteinerio, **be nuosavo modelio diegimo** | GA | Pakanka instrukcijų ir įrankių. **Ši pamoka** |
| Valdomas balso agentas su jūsų modeliu (`modelType: self_deployed`) | Foundry, jūsų sukurtame diegime | GA | Privalote naudoti savo diegimą (kvota, atitiktis, pakopinis tekstinis modelis) |
| **Priglobtas balso apvalkalas** (`conversationEngine: { type: hosted_agent }`) | Jūsų priglobtas agentas ([4 pamoka](../lesson-4-agentdeployment/README.md)) generuoja atsakymo tekstą; balso apvalkalas prideda kalbą | Patikrinkite Learn straipsnį: kai kurios jo dalys pažymėtos kaip peržiūros | Jūsų logikai reikia pasirinktinio kodo, pavyzdžiui, sistemos arba prieigos prie privačių duomenų |

Abi valdomos parinktys suteikia tą pačią kliento patirtį. Priglobtas apvalkalas sujungia dvi paslaugas į vieną
`azure.yaml` (priglobtą tikslą ir į jį nukreiptą balso apvalkalą, naudodamas `conversationEngine`). Šioje pamokoje
jis neįdiegiamas; pradėkite nuo
[Learn instrukcijos](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Pokalbį formuojantys nustatymai

| Nustatymas | Ką jis daro | Šioje pamokoje |
|---|---|---|
| **Modelis** (`model.id`) | Realiojo laiko kalbos modelis. Naudojant `modelType: managed`, **paslauga** jį priglobia | `gpt-realtime-2.1` |
| **Balsas** (`voice`arba `audio.output.voice`) | Kaip skamba agentas. Azure standartiniai balsai, pavyzdžiui, `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Ėjimų aptikimas** (`audio.input.turnDetection`) | Kada skambinantysis baigė kalbėti. Įjungta pagal numatytuosius nustatymus. Tipai apima `server_vad` (tyla pagrįstą aptikimą), `semantic_vad` ir Azure semantinius tipus | Numatytoji parinktis |
| **Transkripcija** (`audio.input.transcription`) | Skambinančiojo pasakytas tekstas žurnalams ir rodymui. Modelio *pavadinimas* pavyzdžiui, `azure-speech`, o ne diegimas | Numatytoji parinktis |
| **Pasisveikinimas** (`greeting`) | Ką agentas sako prasidėjus sesijai | Šablonas |
| **Instrukcijos** | Balso raginimai trumpi: asmenybė, aplinka („skambučio metu“), tonas, tikslas, apsaugos priemonės | Žr. `azure.yaml` |
| **Įrankiai** (`tools`) | Funkcijos, kurias gali iškviesti agentas. Jūsų klientas vykdo `function` įrankį ir grąžina rezultatą | `get_onboarding_checklist` |
| **Garso formatas** | Pagal numatytuosius nustatymus 24 kHz, 16 bitų, mono PCM | Tas pats |

Atidarykite `azure.yaml` šiame aplanke. Viskas, ką nustatėte pirmiau, yra vienas paslaugos blokas, kuriam nereikia kodo.
Learn pateikia visą išplėstinių laukų sąrašą
[Balso agento konfigūravimas](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Rinkdamiesi modelį, peržiūrėkite jo nutraukimo tvarkaraštį.** Realiojo laiko modeliai nutraukiami pagal paskelbtą
> tvarkaraštį. 2026 m. gruodžio 10 d. Learn nurodė, kad `gpt-realtime` (2025-08-28) bus nutrauktas 2027 m. kovo 2 d. (pakaitinis modelis
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027 m. birželio 15 d. (pakaitinis modelis `gpt-realtime-2.1-mini`) ir
> `gpt-live-1` 2027 m. rugsėjo 10 d. (pakaitinis modelis `gpt-live-1.1`). `azd` žinyne vis dar rodomas
> `gpt-realtime` kaip numatytasis, todėl šioje pamokoje jis nustatomas `gpt-realtime-2.1` aiškiai. Prieš kurdami patikrinkite
> [modelio nutraukimo tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> . Kursų politika, pagal kurią `gpt-5.1` nustatomi tekstiniai agentai, realiojo laiko modeliams netaikoma. Tai
> atskiros modelių šeimos, turinčios savo datas.

## 4. Balso agento kūrimas ir diegimas

`azd ai agent init --kind prompt-voice` sukuria manifestą už jus. Šioje saugykloje jau yra
rezultatas su Dev Buddy instrukcijomis, pasisveikinimu ir įrankiu, todėl galite praleisti `init` ir naudoti `azure.yaml` tokį, koks yra.
Norėdami pamatyti, ką `init` jis sugeneruoja, paleiskite jį tuščiame laikino naudojimo aplanke:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Komanda įrašo `kind: prompt-voice`, `modelType: managed`, `model.id` ir `voice`. `--voice`
vėliava naudojama tik **naujiems** balso agentams: norėdami vėliau pakeisti balsą, redaguokite `azure.yaml`. Atkreipkite dėmesį, kad `init` esamame
projekte taip pat įrašo projekto galinį tašką į `azure.yaml`. Neįkelkite šio failo į saugyklą, jei jame nurodytas jūsų tikrasis
galinis taškas.

Norėdami įdiegti šios pamokos agentą, nukopijuokite `azure.yaml` į tuščią aplanką, tada paleiskite `azd ai agent init`
ir pasirinkite savo projektą arba nurodykite jau turimą projektą. Toliau pateikti veiksmai daro prielaidą, kad esate
aplanke, kurio `azure.yaml` failas apibrėžia `dev-onboarding-voice` paslaugą ir azd aplinką:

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

`azd provision` reikalinga tik tada, kai projekto dar nėra; jei naudojate esamą projektą,
praleiskite. Galinio taško išvestyje ieškokite reikšmės, `endpoints.voice` besibaigiančios `/endpoint/protocols/voice?api-version=v1`.
Tai balso protokolo WebSocket adresas.

## 5. Prisijungimas iš Python be mikrofono

`voice_client.py` atidaro Voice Live WebSocket ryšį su jūsų agentu naudodamas Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ir jūsų prisijungimo duomenis
(`DefaultAzureCredential`). Reikia tik projekto galinio taško ir agento pavadinimo:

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

Klientas išspausdina pasisveikinimą, pateikia jūsų klausimą, vietoje apdoroja įrankio iškvietimus ir išspausdina transkriptą,
gauto garso trukmę, laiką iki pirmojo garso ir gautų įvykių tipus. Kad jis išgirstų įrašytą
klausimą taip, tarsi jis būtų pasakytas per mikrofoną, pateikite 24 kHz, 16 bitų, mono WAV failą su `--wav question.wav`; klientas
perduoda jį realiuoju laiku, o tada siunčia sekundę tylos, kad ėjimų aptikimas pastebėtų, jog nustojote kalbėti.

### Įvykių eiga

Protokolo įsiminti nereikia, bet žinant įvykių seką lengviau derinti:

| Žingsnis | Įvykis (serverio į klientą kryptimi, nebent nurodyta kitaip) | Reikšmė |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesija atidaryta naudojant jūsų agento nustatymus |
| 2 | `response.created`, tada `response.output_audio.delta` ir `response.output_audio_transcript.*` | Pasisveikinimas paleidžiamas |
| 3 | `conversation.item.create` ir `response.create` (kliento į serverį kryptimi) | Siunčiate tekstinį ėjimą. Naudodami garsą vietoj jo siunčiate `input_audio_buffer.append` vietoj to |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Ėjimų aptikimas užfiksavo, kad pradėjote ir nustojote kalbėti (tik garso atveju) |
| 5 | `conversation.item.input_audio_transcription.completed` | Jūsų pasakytų žodžių tekstas |
| 6 | `response.function_call_arguments.done` | Agentas nori iškviesti jūsų įrankį. Atsakote pateikdami `function_call_output` elementą ir `response.create` |
| 7 | `response.output_audio.delta` (kelis), `response.output_audio_transcript.done` | Ištartas atsakymas pateikiamas mažais gabalais, kuriuos atkuriate jiems atkeliaujant |
| 8 | `response.done` | Ėjimas baigėsi. `status` yra `completed`, arba nurodoma, kodėl ne |

Viskas yra JSON tekstas viename WebSocket; garsas yra base64 formatu `delta`. Naršyklėje naudotumėte
tuos pačius įvykius, todėl SDK juos pateikia kaip tipizuotus objektus.

## 6. Pasirinktinai: naudokite mikrofoną

`voice_mic.py` perduoda agentui garsą iš mikrofono ir atkuria atsakymą, leisdamas pertraukti (kai pradedate kalbėti,
eilėje esantis garsas pašalinamas). Naudokite ausines, kad agentas negirdėtų savęs.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Šis veiksmas yra **pasirinktinis ir šiame kurse nebuvo patikrintas** : bandymų kompiuteryje nebuvo garso įrangos. Jei
> jis veikia netinkamai, išbandykite tą patį agentą Foundry portalo žaidimų aikštelėje (**Kurti > agentus >** savo agentą **> Atidaryti
> žaidimų aikštelėje**) , kad atskirtumėte kliento problemas nuo agento problemų.

## 7. Delsa, kaina, regionai ir sauga

- **Delsa.** Natūraliam pokalbiui pirmasis garsas turi pasirodyti gerokai greičiau nei per sekundę. Klientas išveda
  *laiką iki pirmojo garso*. Įrankių iškvietimai šį laiką pailgina, todėl pasirūpinkite, kad įrankiai veiktų greitai, o lėtiems naudokite tarpinį atsakymą (trumpą
  „palaukite akimirką“) . Kaskadinė architektūra kiekviename etape prideda papildomą delsą.
- **Kaina.** Mokestis priklauso nuo garso žetonų ir kalbos paslaugų, todėl net ir ilga tyli sesija vis tiek
  kainuoja. Užbaikite nebereikalingas sesijas. Įvykis `response.done` gali pateikti numatomą kainą, kurią
  klientas išveda. Laikykite ją įverčiu, o ne sąskaita.
- **Regionai ir modeliai.** Prieinamumas priklauso nuo projekto regiono, modelio, balso ir prenumeratos.
  Patikrinkite portalo puslapį **Modeliai** , o ne vien šią pamoką.
- **Sauga.** Niekada nedėkite raktų ar žetonų į tinklalapį ar mobiliąją programėlę. Python klientas autentifikuojasi naudodamas
  jūsų Microsoft Entra ID tapatybę. Naršyklės programėlė turėtų gauti trumpalaikius prisijungimo duomenis iš **jūsų pačių
  serverio**, , kuriame saugoma tapatybė ir priskirtas Foundry User vaidmuo. Neregistruokite viso garso įrašo ar transkripcijų:
  balsas gali padėti nustatyti asmens tapatybę, todėl `.gitignore` neįtraukiama `*.wav`.
- **Apsaugos priemonės.** Nurodykite instrukcijose, kad agentas neturi prašyti slaptažodžių ar žetonų, kaip tai daroma šios
  pamokos instrukcijose, ir pridėkite turinio saugos politiką, kaip aprašyta [5 pamokoje](../lesson-5-hosted-agents-production/README.md).

## 8. Išvalymas

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Pridėkite `--force` , nes agentas su aktyviomis arba neseniai vykusiomis sesijomis kitu atveju nebus ištrintas. Ištrinkite vietinius
`reply.wav` failus. Jei `azd` jums sukurtas atskiras projektas, `azd down` pašalinama visa **išteklių
grupė**: , niekada nevykdykite šios komandos projekte, kuriuo dalijatės su kitais.

## Trikčių šalinimas

| Požymis | Priežastis | Sprendimas |
|---|---|---|
| `azd ai agent invoke` nurodo, kad negali pradėti balso pokalbio | Balso agentai nėra tekstiniai agentai | Naudokite `voice_client.py` arba žaidimų aikštelę |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Trūksta kintamojo | Nustatykite jį į projekto galinį punktą (su `/api/projects/<project>`) |
| `Could not get an access token` | Nesate prisijungę | Paleiskite `az login` |
| `403` arba jungiantis įvyko leidimų klaida | Trūksta vaidmens | Paprašykite priskirti **Foundry User** projekte |
| Diegimo metu atmetamas modelis arba balsas | Jūsų regione neprieinamas | Portalo puslapyje **Modeliai** pasirinkite kitą modelį arba balsą, arba kitą regioną |
| `needs 24 kHz, 16-bit, mono PCM` | Netinkamas WAV formatas | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agentas baigia darbą neatkurdamas garso | Pašalintas garso išvesties modalumas | Palikite `outputModalities` kaip numatytąjį arba įtraukite `audio` |
| Nėra to, ką pasakėte, transkripcijos | Transkripcija išjungta | Nustatykite `audio.input.transcription.model` į `azure-speech` |
| Agentas nuolat atsakinėja pats sau | Garsiakalbiai perduoda garsą į mikrofoną | Naudokite ausines |
| `Timed out waiting for the agent` | Lėtas įrankis arba nepakankami pajėgumai | Padidinkite `--timeout`, patikrinkite įrankį |

## Kas buvo patikrinta

Tiesiogiai patikrinta naudojant `azure-ai-projects` 2.11.0 ir valdomą modelį `gpt-realtime-2.1` (nereikėjo jokio modelio
diegti patiems):

- **`azd ai agent init`** su `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  sugeneravo čia naudojamą aprašo struktūrą (`modelType: managed`, `model.id`, aukščiausio lygio `voice`). Ji įrašo
  tikrojo projekto galinį punktą į sugeneruotą `azure.yaml`, todėl šio failo neįtraukite į versijų valdymą.
- **`azd deploy`** priėmė aprašą ir pasiekė etapą „Deploying voice agent“, tačiau bandymų kompiuteryje
  tris kartus nepavyko dėl klaidos `AzureDeveloperCLICredential: exit status 1`: lėta `az` žetono užklausa viršijo
  trumpą azd prisijungimo skirtąjį laiką. Vietoj to su Python SDK sukūrėme tos pačios versijos agentą
  (`agents.create_version` su tuo pačiu modeliu, instrukcijomis, pasisveikinimu ir įrankiu). Jei matote šią klaidą,
  pirmiausia paleiskite `az account get-access-token`, tada bandykite dar kartą. Šiame kurse nepavyko patvirtinti, kad azd diegimas vyksta be klaidų.
- **`--text "What should I do on day two?"`**: pasisveikinimas buvo pateiktas kaip garsas (maždaug po 9 s)agentas iškvietė
  `get_onboarding_checklist` su `{"day": 2}`, perskaitė tris elementus ir srautiniu būdu pateikė maždaug 14 s garso
  su transkripcija. Laikas iki pirmojo garso buvo 0,78 s, įskaitant įrankio iškvietimą. Apie 120 įvykių, daugiausia
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ir `response.output_item.added`. Paslauga nurodė maždaug
  0,013 USD už ėjimą (— tai įvertis).
- **`--wav`** naudojant 24 kHz mono failą, perduodamą srautiniu būdu realiuoju laiku: agentas atsakė ir iškvietė įrankį
  (pirmasis garsas pasirodė po 1,5 s), tačiau klientas išvedė `Heard: (nothing)`, todėl įvesties transkripcija nebuvo pateikta
  to bandymo metu. Savo kalbos transkripciją laikykite nepatvirtinta.
- Išvalymas: agentas buvo pašalintas naudojant force parametrą, o vėliau atliktas sąrašas patvirtino, kad neliko nė vieno agento.

## Šaltiniai

- [Trumpasis vadovas: balso agento su raginimu kūrimas](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Balso agento konfigūravimas](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentai Microsoft Foundry platformoje (balso agentai, GA ir peržiūros funkcijos)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Priglobto balso agento diegimas](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Balso agentų kainodara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Palaikomi regionai ir apribojimai](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Modelių naudojimo nutraukimo tvarkaraštis](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Tolesni veiksmai

- Grįžti į [2 pamoką: agentų kūrimas](../lesson-2-agent-development/README.md).
- Toliau, [12 pamoka: agentų stebėjimas produkcinėje aplinkoje](../lesson-12-production-monitoring/README.md). Balso
  diagramos, pavyzdžiui, ryšio delsos, reikalauja Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->