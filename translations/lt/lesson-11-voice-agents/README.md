# Pamoka 11: suteikite agentui balsą su Foundry balso agentais

> **Būsena (patikrinta pagal Microsoft Learn 2026 m. gruodžio 10 d.).** Microsoft Foundry **balso agentai yra
> visuotinai prieinami (GA)**. Kelios su jais susijusios funkcijos vis dar yra **peržiūros**: GPT-Live balso agentai
> (`sub_protocol: live`), `microsoft-realtime-flash-1` modelis, SIP susiejimai, telefonijos kampanijos,
> pokalbio įrašų pristatymas, įterptieji subagentai ir WebRTC. Šioje pamokoje naudojamas tik visuotinai prieinamas variantas, o kiekviena
> peržiūros funkcija pažymėta. *Peržiūra* reiškia, kad paslaugų lygio susitarimas netaikomas, funkcijos gali keistis, o Microsoft nerekomenduoja jų
> naudoti gamybinėje aplinkoje.

> **Kas patikrinta.** 2026 m. gruodžio 10 d. vykdyta realiame laikiname Foundry projekte:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), sukurti valdomą
> balso agentą ir `voice_client.py` su `--text` ir `--wav` (pasveikinimu, įrankio iškvietimu, transkriptu ir garso
> atsakymu). **Nevykdyta:** `azd deploy` iki galo (žr. paskutinį skyrių), mikrofono klientas,
> priglobtosios apvalkalo versijos kelias ir žaidimų aikštelė. Neprisijungus atliekami testai vykdomi CI aplinkoje, nenaudojant Azure paskyros.

Pamokoje [2 pamokoje](../lesson-2-agent-development/README.md) sukūrėte tekstinius agentus. Daugelis realių naudotojų nenori
rašyti: jie nori kalbėti laisvomis rankomis ir išgirsti atsakymą greičiau nei per sekundę. A **balso agentas**
būtent tai ir daro. Šioje pamokoje jį sukursite viena `azd` komanda, įdiegsite ir pasikalbėsite
su juo naudodami Python **be mikrofono**.

## Ko išmoksite

- Kuo balso agentas skiriasi nuo anksčiau sukurtų tekstinių agentų.
- Du būdai jį paleisti: **valdomasis** (Foundry viską priglobia) arba **priglobtosios apvalkalo versijos** (jūsų kodas
  generuoja atsakymus).
- Ką daro realiojo laiko modelio, balso, ėjimų aptikimo ir transkribavimo parametrai.
- Kaip klientas prisijungia per WebSocket ir kokia įvykių seka matoma pokalbio metu.
- Kaip tikrinti naudojant įvestą tekstą arba įrašytą garso failą ir (pasirinktinai) naudojant mikrofoną.
- Delsos, kainos, regiono ir saugos pagrindai.

## Būtinosios sąlygos

1. [2 pamoka](../lesson-2-agent-development/README.md) (žinote, kas yra agentas, instrukcijos ir įrankis).
2. Microsoft Foundry projektas regione, kuriame pasiekiami balso agentai (žr.
   [palaikomus regionus](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ir savo projekto puslapį **Modeliai** puslapį).
3. Foundry naudotojo **naudotojo** vaidmuo projekte (jis leidžia kurti agentus ir juos iškviesti).
4. Prisijungta prie Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 arba naujesnė versija** su plėtiniu
   `azure.ai.agents` plėtinį **1.0.0 arba naujesnė versija** (pamoka vykdyta su azd 1.40.2 ir plėtiniu 1.3.1), taip pat
   **Python 3.12 arba naujesnė versija**.
5. **Pastaba apie kainą.** Balso agentų sąskaitose skaičiuojami realiojo laiko modelio įvesties ir išvesties (garso žetonai), kalbos
   atpažinimas transkriptui ir visos jūsų pridėtos telefono ar avataro funkcijos. Trumpas bandomasis pokalbis
   kainuoja kelis centus; atidaryta sesija – ne. Žr.
   [Balso agentų kainodara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Paruoškite Python iš pamokos aplanko:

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

A **balso agentas** yra Foundry agentas, kurio vykdymo aplinka – tiesioginė **kalbos į kalbą** sesija, o ne
užklausa ir atsakymas. Garsas abiem kryptimis perduodamas vienu atviru ryšiu. Foundry vykdo
sesiją per **Voice Live**, – paslaugą, kuri apdoroja kalbos atpažinimą, **kalbėtojų kaitą** (nustatydama,
kada nustojote kalbėti), modelį ir kalbos sintezę.

| | Tekstinis agentas (2 pamoka) | Balso agentas |
|---|---|---|
| Įvestis ir išvestis | Tekstas, viena užklausa ir vienas atsakymas | Abiem kryptimis perduodamas srautinis garsas (veikia ir tekstas) |
| Ryšys | HTTPS (Responses API) | Vienas WebSocket kiekvienam pokalbiui |
| Kas nustato, kada baigiasi ėjimas | Jūs (išsiunčiate pranešimą) | Paslauga (ėjimo aptikimas) |
| Ar naudotojas gali pertraukti? | Ne | Taip (įsiterpimas kalbant) |
| Tikrinimas naudojant `azd ai agent invoke` | Taip | **Ne.** Tai nėra balso klientas. Naudokite žaidimų aikštelę arba Voice Live klientą, pvz., šios pamokos |
| Sąveikos režimas | Keičiamas | **Fiksuojamas kuriant.** Norėdami pakeisti, sukurkite kitą agentą |

Egzistuoja dvi **architektūros** . Paslauga parenka vieną pagal jūsų pasirinktą modelį:

| Architektūra | Duomenų srautas | Rinkitės, kai |
|---|---|---|
| **Vietinis kalbos konvertavimas į kalbą** (realiojo laiko modelis) | garso įvestis, modelis, garso išvestis | Norite natūraliausio ir mažiausią delsą turinčio pokalbio. Šioje pamokoje naudojama ši parinktis |
| **Pakopinis** | kalbos atpažinimas, tekstinis modelis, kalbos sintezė | Jums reikia tekstinio modelio, visiškos transkribavimo ar Azure balsų kontrolės ir galite susitaikyti su didesne delsa |

## 2. Valdomasis agentas ar priglobtoji apvalkalo versija?

| Parinktis | Kas vykdo jūsų logiką | Būsena | Kada naudoti |
|---|---|---|---|
| **Valdomasis balso agentas** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Nereikia kodo ar konteinerio, **nereikia savo modelio diegimo** | Visuotinai prieinama | Pakanka instrukcijų ir įrankių. **Ši pamoka** |
| Valdomasis balso agentas su jūsų modeliu (`modelType: self_deployed`) | Foundry, jūsų sukurtame dieginyje | Visuotinai prieinama | Turite naudoti savo dieginį (kvota, atitiktis, pakopinis tekstinis modelis) |
| **Priglobtoji balso apvalkalo versija** (`conversationEngine: { type: hosted_agent }`) | Jūsų priglobtasis agentas ([4 pamoka](../lesson-4-agentdeployment/README.md)) generuoja atsakymo tekstą; balso apvalkalas prideda kalbą | Patikrinkite Learn straipsnį: kai kurios jo dalys pažymėtos kaip peržiūros funkcijos | Jūsų logikai reikia pasirinktinio kodo, pvz., sistemos ar prieigos prie privačių duomenų |

Abi valdomosios parinktys suteikia tokią pačią kliento patirtį. Priglobtoji apvalkalo versija sujungia dvi paslaugas į vieną
`azure.yaml` (priglobtą paskirties vietą ir į ją nukreiptą balso apvalkalą su `conversationEngine`). Šioje pamokoje
ji neįdiegiama; pradėkite nuo
[Learn vadovo](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Pokalbį formuojantys parametrai

| Parametras | Ką jis daro | Šioje pamokoje |
|---|---|---|
| **Modelis** (`model.id`) | Realiojo laiko kalbos modelis. Naudojant `modelType: managed`, **paslauga** jį priglobia | `gpt-realtime-2.1` |
| **Balsas** (`voice`, arba `audio.output.voice`) | Kaip skamba agentas. Azure standartiniai balsai, pvz., `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Ėjimo aptikimas** (`audio.input.turnDetection`) | Kada skambinantysis baigė kalbėti. Pagal numatytuosius nustatymus įjungta. Tipai apima `server_vad` (tylos trukme pagrįstą), `semantic_vad` ir Azure semantinius tipus | Numatytasis |
| **Transkribavimas** (`audio.input.transcription`) | Skambinančiojo pasakytų žodžių tekstas žurnalams ir rodymui. Modelio *pavadinimas* pvz., `azure-speech`, o ne dieginys | Numatytasis |
| **Pasveikinimas** (`greeting`) | Ką agentas sako prasidėjus sesijai | Šablonas |
| **Instrukcijos** | Balso raginimai trumpi: asmenybė, aplinka („skambučio metu“), tonas, tikslas, apribojimai | Žr. `azure.yaml` |
| **Įrankiai** (`tools`) | Funkcijos, kurias agentas gali iškviesti. Jūsų klientas vykdo `function` įrankį ir grąžina rezultatą | `get_onboarding_checklist` |
| **Garso formatas** | Pagal numatytuosius nustatymus – 24 kHz, 16 bitų, mono PCM | Tas pats |

Atidarykite `azure.yaml` šiame aplanke. Visi pirmiau nustatyti elementai sudaro vieną paslaugos bloką, kuriam nereikia kodo.
Learn pateikiamas visas išplėstinių laukų sąrašas
[Balso agento konfigūravimas](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Rinkdamiesi modelį, peržiūrėkite jo nebenaudojimo tvarkaraštį.** Realiojo laiko modeliai nebenaudojami pagal paskelbtą
> tvarkaraštį. 2026 m. gruodžio 10 d. Learn nurodė, kad `gpt-realtime` (2025-08-28) bus nebenaudojamas 2027 m. kovo 2 d. (pakaitalas
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027 m. birželio 15 d. (pakaitalas `gpt-realtime-2.1-mini`) ir
> `gpt-live-1` 2027 m. rugsėjo 10 d. (pakaitalas `gpt-live-1.1`). `azd` pagalbos puslapyje vis dar nurodomas
> `gpt-realtime` kaip numatytasis, todėl šioje pamokoje nustatomas `gpt-realtime-2.1` aiškiai. Prieš kurdami patikrinkite
> [modelių nebenaudojimo tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> . Kurso politika, taikoma `gpt-5.1` tekstiniams agentams, realiojo laiko modeliams netaikoma. Tai
> atskiros modelių šeimos, kurioms taikomos savos datos.

## 4. Balso agento kūrimas ir diegimas

`azd ai agent init --kind prompt-voice` sukuria aprašą už jus. Šiame saugyklos aplanke jau yra
rezultatas su Dev Buddy instrukcijomis, pasveikinimu ir įrankiu, todėl galite praleisti `init` ir naudoti `azure.yaml` jį tokį, koks yra.
Norėdami pamatyti, ką `init` generuoja, paleiskite ją tuščiame laikiname aplanke:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Komanda įrašo `kind: prompt-voice`, `modelType: managed`, `model.id` ir `voice`. `--voice`
Vėliavėlė **naujiems** balso agentams skirta: norėdami vėliau pakeisti balsą, redaguokite `azure.yaml`. Atkreipkite dėmesį, kad `init` esamame projekte taip pat įrašo projekto galinį punktą į
. Neįrašykite to failo, jei jame yra jūsų tikrasis `azure.yaml`galinis punktas.
jame.

Norėdami įdiegti šios pamokos agentą, nukopijuokite `azure.yaml` į tuščią aplanką, tada paleiskite `azd ai agent init`
ir pasirinkite savo projektą arba nurodykite jau turimą projektą. Atliekant toliau nurodytus veiksmus daroma prielaida, kad esate
aplanke, kurio `azure.yaml` aprašo `dev-onboarding-voice` paslaugą ir azd aplinką:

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

`azd provision` reikalinga tik tada, jei projekto dar nėra; jei naudojate esamą projektą,
praleiskite šį veiksmą. Galinio punkto išvestyje ieškokite adreso, kuris baigiasi `endpoints.voice` ir baigiasi `/endpoint/protocols/voice?api-version=v1`.
Tai yra balso protokolo WebSocket adresas.

## 5. Prisijungimas iš Python nenaudojant mikrofono

`voice_client.py` užmezga Voice Live WebSocket ryšį su jūsų agentu naudodamas Foundry SDK
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ir jūsų prisijungimo duomenis
(`DefaultAzureCredential`). Jam reikia tik projekto galinio punkto ir agento pavadinimo:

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

Klientas išveda pasveikinimą, pateikia jūsų klausimą, vietoje atsako į kiekvieną įrankio iškvietimą ir išveda transkriptą,
kiek garso grąžinta, laiką iki pirmojo garso ir gautų įvykių tipus. Norėdami, kad klientas išgirstų įrašytą
klausimą taip, lyg jis būtų pateiktas per mikrofoną, nurodykite 24 kHz, 16 bitų, mono WAV failą su `--wav question.wav`; klientas
perduoda jį srautu realiuoju laiku, o tada prideda sekundę tylos, kad ėjimo aptikimas pastebėtų, jog nustojote kalbėti.

### Įvykių seka

Protokolo įsiminti nereikia, bet žinodami įvykių tvarką lengviau šalinsite triktis:

| Žingsnis | Įvykis (serveris klientui, jei nenurodyta kitaip) | Reikšmė |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesija atidaryta su jūsų agento parametrais |
| 2 | `response.created`, tada `response.output_audio.delta` ir `response.output_audio_transcript.*` | Pasigirsta pasveikinimas |
| 3 | `conversation.item.create` ir `response.create` (klientas serveriui) | Jūs siunčiate tekstinį ėjimą. Siųsdami garsą, vietoj to siunčiate `input_audio_buffer.append` šį elementą |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Ėjimo aptikimas nustatė, kad pradėjote ir nustojote kalbėti (tik garsui) |
| 5 | `conversation.item.input_audio_transcription.completed` | Jūsų pasakytų žodžių tekstas |
| 6 | `response.function_call_arguments.done` | Agentui reikia jūsų įrankio. Atsakote su `function_call_output` elementu ir `response.create` |
| 7 | `response.output_audio.delta` (keliais), `response.output_audio_transcript.done` | Ištartas atsakymas mažais garso fragmentais, kuriuos atkuriate jiems atėjus |
| 8 | `response.done` | Ėjimas baigtas. `status` yra `completed`arba nurodoma priežastis |

Visas turinys yra JSON tekstas viename WebSocket; garsas perduodamas base64 formatu viduje `delta`.
tie patys įvykiai, todėl SDK pateikia juos kaip tipizuotus objektus.

## 6. Pasirinktinai: naudokite mikrofoną

`voice_mic.py` perduoda jūsų mikrofono garsą agentui ir atkuria atsakymą, leidžiant pertraukti (kai pradedate kalbėti,
eilėje esantis garsas atmetamas). Naudokite ausines, kad agentas negirdėtų savęs.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Šis veiksmas yra **neprivalomas ir šiame kurse nepatikrintas** šiame kurse: bandymo įranga neturėjo garso įrangos. Jei
> veikia netinkamai, išbandykite tą patį agentą Foundry portalo žaidimų aikštelėje (**Kurti > Agentai >** jūsų agentą **> Atidaryti
> žaidimų aikštelėje**) kad atskirtumėte kliento problemą nuo agento problemos.

## 7. Delsa, kaina, regionai ir sauga

- **Delsa.** Natūraliam pokalbiui pirmasis garsas turi pasirodyti gerokai greičiau nei per sekundę. Klientas spausdina
  *laiką iki pirmojo garso*. Įrankių iškvietimai tai pailgina, todėl įrankiai turi veikti greitai; lėtiems naudokite tarpinį atsakymą (trumpą
  „akimirksėlį“) lėtiems. Pakopinė architektūra kiekviename etape prideda papildomą šuolį.
- **Kaina.** Mokestis skaičiuojamas pagal garso žetonus ir kalbos paslaugas, todėl ilga tyli sesija vis tiek
  kainuoja. Užbaikite nebereikalingas sesijas. `response.done` įvykyje gali būti nurodyta numatoma kaina, kurią
  klientas išspausdina. Laikykite ją sąmata, o ne sąskaita.
- **Regionai ir modeliai.** Pasiekiamumas priklauso nuo projekto regiono, modelio, balso ir prenumeratos.
  Patikrinkite portalo **Modeliai** puslapį, ne tik šią pamoką.
- **Sauga.** Niekada nedėkite raktų ar žetonų į tinklalapį ar mobiliąją programėlę. Python klientas prisijungia naudodamas
  jūsų Microsoft Entra ID tapatybę. Naršyklės programėlė turėtų gauti trumpalaikius kredencialus iš **jūsų pačių
  serverio dalies**, kurioje saugoma tapatybė ir Foundry User vaidmuo. Neregistruokite viso garso ar transkripcijų: pagal
  balsą galima atpažinti žmogų, todėl `.gitignore` neįtraukia `*.wav`.
- **apsaugos priemonių.** Nurodykite instrukcijose, kad agentas neturi prašyti slaptažodžių ar žetonų, kaip tai daroma
  šios pamokos instrukcijose, ir pridėkite turinio saugos strategiją, kaip [5 pamokoje](../lesson-5-hosted-agents-production/README.md).

## 8. Išvalymas

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Pridėkite `--force` nes agentas su aktyviomis arba neseniai vykusiomis sesijomis kitu atveju nebus panaikintas. Ištrinkite vietinius
`reply.wav` failus. Jei `azd` sukūrė jums specialų projektą, `azd down` pašalina **visą išteklių
grupę**: niekada nevykdykite to bendrinamame projekte.

## Trikčių šalinimas

| Požymis | Priežastis | Sprendimas |
|---|---|---|
| `azd ai agent invoke` praneša, kad negali pradėti balso pokalbio | Balso agentai nėra tekstiniai agentai | Naudokite `voice_client.py` arba žaidimų aikštelę |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Trūksta kintamojo | Nustatykite jį į projekto galinį punktą (naudodami `/api/projects/<project>`) |
| `Could not get an access token` | Neprisijungta | Paleiskite `az login` |
| `403` arba jungiantis įvyksta leidimo klaida | Trūksta vaidmens | Prašykite suteikti **Foundry User** projekte |
| Modelis arba balsas atmetamas diegiant | Nepasiekiama jūsų regione | Portale pasirinkite kitą modelį arba balsą, puslapyje **Modeliai** arba kitą regioną |
| `needs 24 kHz, 16-bit, mono PCM` | Netinkamas WAV formatas | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agentas baigia darbą nepateikęs garso | Pašalintas garso išvesties modalumas | Palikite `outputModalities` kaip numatytąją reikšmę arba įtraukite `audio` |
| Nėra to, ką pasakėte, transkripcijos | Transkripcija išjungta | Nustatykite `audio.input.transcription.model` į `azure-speech` |
| Agentas nuolat atsakinėja pats sau | Garsiakalbiai perduoda garsą į mikrofoną | Dėvėkite ausines |
| `Timed out waiting for the agent` | Lėtas įrankis arba nepakankama talpa | Padidinkite `--timeout`, patikrinkite įrankį |

## Kas patikrinta

Patikrinta realioje aplinkoje, naudojant `azure-ai-projects` 2.11.0 ir valdomą modelį `gpt-realtime-2.1` (jokio modelio
jūsų paties diegti nereikėjo):

- **`azd ai agent init`** su `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  sugeneravo čia naudojamą manifesto struktūrą (`modelType: managed`, `model.id`, aukščiausio lygio `voice`). Jis įrašo
  tikrąjį projekto galinį punktą į sugeneruotą `azure.yaml`, todėl neįtraukite to failo į versijų valdymą.
- **`azd deploy`** priėmė manifestą ir pasiekė „Deploying voice agent“ būseną, bet bandymo įrenginyje
  tris kartus nepavyko dėl `AzureDeveloperCLICredential: exit status 1`: lėta `az` žetono užklausa viršijo
  trumpą azd prisijungimo skirtąjį laiką. Vietoj to tą pačią agento versiją sukūrėme naudodami Python SDK
  (`agents.create_version` su tuo pačiu modeliu, instrukcijomis, pasisveikinimu ir įrankiu). Jei matote šią klaidą,
  pašildykite naudodami `az account get-access-token`, tada bandykite dar kartą. Šiame kurse nepavyko patvirtinti, kad azd diegimas veikia be klaidų.
- **`--text "What should I do on day two?"`**: pasisveikinimas buvo pateiktas kaip garsas (maždaug po 9 s), agentas iškvietė
  `get_onboarding_checklist` su `{"day": 2}`, perskaitė visus tris elementus ir transliavo maždaug 14 s garso
  su transkripcija. Laikas iki pirmojo garso buvo 0,78 s, įskaitant įrankio iškvietimą. Apie 120 įvykių, daugiausia
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ir `response.output_item.added`. Paslauga nurodė apie
  0,013 USD už ėjimą (sąmata).
- **`--wav`** su 24 kHz mono failu, transliuojamu realiuoju laiku: agentas atsakė ir iškvietė įrankį
  (pirmasis garsas po 1,5 s), tačiau klientas išspausdino `Heard: (nothing)`, todėl įvesties transkripcija nebuvo grąžinta
  to vykdymo metu. Savo kalbos transkripciją laikykite nepatvirtinta.
- Išvalymas: agentas buvo panaikintas naudojant force, o vėliau atliktas sąrašas rodė, kad agentų neliko.

## Šaltiniai

- [Spartusis vadovas: sukurkite balsu valdomą prompt agentą](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Balso agento konfigūravimas](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentai Microsoft Foundry (balso agentai, GA ir peržiūros funkcijos)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Priglobto balso agento diegimas](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Balsu valdomų agentų kainodara](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Palaikomi regionai ir apribojimai](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Modelių nebenaudojimo tvarkaraštis](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Tolesni veiksmai

- Grįžti į [2 pamoka: agentų kūrimas](../lesson-2-agent-development/README.md).
- Toliau, [12 pamoka: agentų stebėjimas gamybinėje aplinkoje](../lesson-12-production-monitoring/README.md). Balso
  diagramoms, pvz., ryšio delsai, reikia Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->