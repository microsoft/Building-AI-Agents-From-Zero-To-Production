# 11. lecke: Adj hangot az ügynöködnek a Foundry hangügynökeivel

> **Állapot (2026. december 10-én ellenőrizve a Microsoft Learn alapján).** Microsoft Foundry **hangügynökei
> általánosan elérhetők (GA)**. Néhány kapcsolódó elem még **előzetes verziójú**: GPT-Live hangügynökök
> (`sub_protocol: live`), a `microsoft-realtime-flash-1` modell, SIP-kötések, telefonos kampányok,
> hívás utáni kézbesítés, beágyazott alügynökök és WebRTC. Ez a lecke csak a GA-útvonalat használja, és minden
> előzetes verziójú elemet megjelöl. *Előzetes verzió* azt jelenti, hogy nincs szolgáltatási szintű megállapodás, a funkciók változhatnak, és a Microsoft
> nem javasolja éles környezetben való használatra.

> **Ellenőrzött.** 2026. december 10-én futtatva egy eldobható Foundry-projekten:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), létrehozva a felügyelt
> hangügynököt, valamint `voice_client.py` használatával `--text` és `--wav` (üdvözlést, eszközhívást, átiratot és hangot
> vissza). **Nem futott:** `azd deploy` végig (lásd az utolsó szakaszt), a mikrofonklienst, a
> üzemeltetett burkoló útvonalát és a játszóteret. Az offline tesztek Azure-fiók nélkül futnak a CI-ben.

A [2. leckében](../lesson-2-agent-development/README.md) szöveges ügynököket készítettél. Sok valódi felhasználó nem
akar gépelni: inkább beszélne, kihangosítva, és egy másodpercen belül hallana választ. A **hangügynök**
pontosan ezt teszi. Ebben a leckében létrehozol egyet egyetlen `azd` paranccsal, telepíted, majd
Pythonból beszélgetést folytatsz vele **mikrofon nélkül**.

## Amit megtanulsz

- Miben különbözik a hangügynök a korábban készített szöveges ügynököktől.
- A futtatás két módja: **felügyelt** (a Foundry mindent üzemeltet) vagy egy **üzemeltetett burkoló** (a kódod
  állítja elő a válaszokat).
- Mit csinálnak a valós idejű modell, a hang, a fordulóészlelés és az átírás beállításai.
- Hogyan csatlakozik egy kliens WebSocketen keresztül, és milyen sorrendben jelennek meg az események egy beszélgetés során.
- Hogyan tesztelhetsz begépelt szöveggel vagy rögzített hangfájllal, és (opcionálisan) mikrofonnal.
- A késleltetés, a költség, a régió és a biztonság alapjai.

## Előfeltételek

1. [2. lecke](../lesson-2-agent-development/README.md) (tudod, mi az ügynök, az utasítás és az eszköz).
2. Microsoft Foundry-projekt olyan régióban, ahol elérhetők a hangügynökök (lásd
   [a támogatott régiókat](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   és a projekted **Modellek** oldalát).
3. A **Foundry-felhasználó** szerepkör a projekten (lehetővé teszi ügynökök létrehozását és meghívását).
4. Bejelentkezés az Azure CLI-be (`az login`), **Azure Developer CLI (`azd`) 1.37.0 vagy újabb** a
   `azure.ai.agents` kiterjesztéssel **1.0.0 vagy újabb** (a lecke futtatásakor az azd 1.40.2 és az 1.3.1-es kiterjesztés volt használatban), valamint
   **Python 3.12 vagy újabb**.
5. **Költségekkel kapcsolatos megjegyzés.** A hangügynökök számlázása a valós idejű modell bemeneti és kimeneti (hangtokenjei), az átirathoz szükséges beszéd-
   felismerés, valamint az általad hozzáadott telefonos vagy avatárfunkciók alapján történik. Egy rövid tesztbeszélgetés
   néhány centbe kerül; a munkamenet nyitva hagyása nem. Lásd:
   [Hangalapú ügynökök díjszabása](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Állítsd be a Pythont a lecke mappájából:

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

## 1. Hangügynök vagy szöveges ügynök?

A **hangügynök** olyan Foundry-ügynök, amelynek futtatókörnyezete egy élő **beszéd–beszéd** munkamenet, nem pedig egy
kérés és válasz. A hang mindkét irányban áramlik egyetlen nyitott kapcsolaton keresztül. A Foundry a
munkamenetet a **Voice Live-on**, keresztül futtatja, amely szolgáltatás kezeli a beszédfelismerést, **a fordulóváltást** ((annak felismerését,
hogy mikor hagytad abba a beszédet)), a modellt és a beszédszintézist.

| | Szöveges ügynök (2. lecke) | Hangügynök |
|---|---|---|
| Bemenet és kimenet | Szöveg, egy kérés és egy válasz | Folyamatos hang mindkét irányban (a szöveg is működik) |
| Kapcsolat | HTTPS (Responses API) | Beszélgetésenként egy WebSocket |
| Ki dönti el, mikor ér véget egy forduló | Te (üzenetet küldesz) | A szolgáltatás (fordulóészlelés) |
| Megszakíthatja a felhasználó? | Nem | Igen (közbevágás) |
| Tesztelés ezzel: `azd ai agent invoke` | Igen | **Nem.** Ez nem hangkliens. Használd a játszóteret vagy egy Voice Live-klienst, például ennek a leckének a |
| Interakciós módja | Módosítható | **Létrehozáskor rögzített.** A váltáshoz hozz létre egy másik ügynököt |

Két **architektúra** létezik. A szolgáltatás a kiválasztott modell alapján választ egyet:

| Architektúra | Folyamat | Akkor válaszd, ha |
|---|---|---|
| **Natív beszéd–beszéd** (valós idejű modell) | hangbemenet, modell, hangkimenet | A legtermészetesebb és legkisebb késleltetésű beszélgetést szeretnéd. Ez a lecke ezt használja |
| **Kaszkádolt** | beszédfelismerés, szöveges modell, beszédszintézis | Szöveges modellre, az átírás teljes körű vezérlésére vagy Azure-hangokra van szükséged, és elfogadod a nagyobb késleltetést |

## 2. Felügyelt vagy üzemeltetett burkoló?

| Lehetőség | Mi futtatja a logikádat | Állapot | Mikor használd |
|---|---|---|---|
| **Felügyelt hangügynök** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Nincs kód, nincs konténer, **nincs saját modelltelepítés** | GA | Az utasítások és az eszközök elegendőek. **Ez a lecke** |
| Felügyelt hangügynök saját modellel (`modelType: self_deployed`) | Foundry, egy általad létrehozott telepítésen | GA | Saját telepítést kell használnod (kvóta, megfelelőség, kaszkádolt szöveges modell) |
| **Üzemeltetett hangburkoló** (`conversationEngine: { type: hosted_agent }`) | Az üzemeltetett ügynököd ([4. lecke](../lesson-4-agentdeployment/README.md)) állítja elő a válasz szövegét; egy hangburkoló beszédet ad hozzá | Ellenőrizd a Learn-cikket: egyes részei előzetes verzióként vannak megjelölve | A logikád egyéni kódot igényel, például keretrendszert vagy privát adatokhoz való hozzáférést |

Mindkét felügyelt lehetőség ugyanazt a kliensélményt nyújtja. Az üzemeltetett burkoló két szolgáltatást ad egybe:
`azure.yaml` (az üzemeltetett célt és egy hangburkolót, amely a következővel mutat rá: `conversationEngine`). Ez a lecke
nem telepíti; indulj ki a
[Learn útmutatóból](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. A beszélgetést alakító beállítások

| Beállítás | Mit csinál | Ebben a leckében |
|---|---|---|
| **Modell** (`model.id`) | A valós idejű beszédmodell. A `modelType: managed`esetén a **szolgáltatás** üzemelteti | `gpt-realtime-2.1` |
| **Hang** (`voice`, vagy `audio.output.voice`) | Az ügynök hangzása. Azure standard hangok, például `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Fordulóészlelés** (`audio.input.turnDetection`) | Mikor fejezte be a hívó a beszédet. Alapértelmezés szerint bekapcsolva. A típusok közé tartozik a `server_vad` (csendalapú), `semantic_vad` és az Azure szemantikai típusa | Alapértelmezett |
| **Átírás** (`audio.input.transcription`) | A hívó által mondott szöveg naplózáshoz és megjelenítéshez. Egy modell *neve* például `azure-speech`, nem pedig egy telepítés | Alapértelmezett |
| **Üdvözlés** (`greeting`) | Amit az ügynök mond a munkamenet kezdetekor | Sablon |
| **Utasítások** | A hangutasítások rövidek: személyiség, környezet („hívásban”), hangnem, cél, korlátok | Lásd: `azure.yaml` |
| **Eszközök** (`tools`) | Az ügynök által meghívható függvények. A kliensed futtat egy `function` eszközt, és visszaadja az eredményt | `get_onboarding_checklist` |
| **Hangformátum** | Alapértelmezés szerint 24 kHz-es, 16 bites, mono PCM | Ugyanaz |

Nyisd meg `azure.yaml` ebben a mappában. A fent beállított összes elem egyetlen szolgáltatásblokkot alkot, kód nélkül.
A Learn a speciális mezők teljes listáját ismerteti
[Hangügynök konfigurálása](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **A modell kiválasztásakor legyen megnyitva a kivezetési ütemterv.** A valós idejű modellek kivezetése közzétett
> ütemterv szerint történik. 2026. december 10-én a Learn ezt sorolta fel: `gpt-realtime` (2025-08-28) kivezetés: 2027. március 2. (helyettesítő modell
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027. június 15-én (helyettesítő modell `gpt-realtime-2.1-mini`) és
> `gpt-live-1` 2027. szeptember 10-én (helyettesítő modell `gpt-live-1.1`). A `azd` súgó továbbra is ezt mutatja
> `gpt-realtime` alapértelmezettként, ezért ez a lecke kifejezetten beállítja `gpt-realtime-2.1` . Ellenőrizd a
> [modellkivezetési ütemtervet](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> az összeállítás előtt. A kurzus szöveges ügynökökre vonatkozó szabálya, miszerint `gpt-5.1` nem érvényes a valós idejű modellekre. Ezek
> különálló modellcsaládok, saját dátumokkal.

## 4. A hangügynök létrehozása és telepítése

`azd ai agent init --kind prompt-voice` automatikusan létrehozza a jegyzékfájlt. Ez a tárház már tartalmazza a
Dev Buddy utasításaival, üdvözlésével és eszközével kapott eredményt, ezért kihagyhatod a `init` lépést, és használhatod `azure.yaml` változtatás nélkül.
Ha látni szeretnéd, mit `init` hoz létre, futtasd egy üres ideiglenes mappában:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

A parancs ezt írja ki: `kind: prompt-voice`, `modelType: managed`, `model.id` és `voice`. A `--voice`
jelző csak **új** hangügynökökhöz való: a hang későbbi módosításához szerkeszd a `azure.yaml`fájlt. Vedd figyelembe, hogy a `init` meglévő
projekten végrehajtva a parancs a projekt végpontját is beleírja a `azure.yaml`fájlba. Ne véglegesítsd ezt a fájlt valódi
végponttal.

A lecke ügynökének telepítéséhez másold a `azure.yaml` fájlt egy üres mappába, majd futtasd a `azd ai agent init`
parancsot, és válaszd ki a projektedet, vagy adj meg egy már meglévő projektet. Az alábbi lépések feltételezik, hogy egy
olyan mappában vagy, amelynek `azure.yaml` fájlja határozza meg a `dev-onboarding-voice` szolgáltatást és egy azd-környezetet:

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

`azd provision` csak akkor szükséges, ha a projekt még nem létezik; meglévő projekt újrafelhasználásakor
hagyd ki. A végpont kimenetében keresd a `endpoints.voice` végződésű címet: `/endpoint/protocols/voice?api-version=v1`.
Ez a hangprotokoll WebSocket-címe.

## 5. Csatlakozás Pythonból mikrofon nélkül

`voice_client.py` Voice Live WebSocket-kapcsolatot nyit az ügynöködhöz a Foundry SDK-val
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) és a saját bejelentkezéseddel
(`DefaultAzureCredential`). Csak a projekt végpontjára és az ügynök nevére van szüksége:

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

A kliens kiírja az üdvözlést, végrehajtja a kérdésedet, helyben megválaszolja az eszközhívásokat, majd kiírja az átiratot,
a visszakapott hang mennyiségét, az első hangig eltelt időt és a fogadott eseménytípusokat. Ahhoz, hogy egy rögzített
kérdést úgy halljon, mintha mikrofonból érkezne, adj meg egy 24 kHz-es, 16 bites, mono WAV-fájlt a `--wav question.wav`kapcsolóval; a kliens
valós idejű sebességgel továbbítja, majd egy másodperc csendet küld, hogy a fordulóészlelés észlelje a beszéd befejezését.

### Az eseményfolyam

Nem kell kívülről megtanulnod a protokollt, de az események sorrendjének ismerete segít a hibakeresésben:

| Lépés | Esemény (szerverről kliensre, hacsak nincs jelezve) | Jelentés |
|---|---|---|
| 1 | `session.created`, `session.updated` | A munkamenet az ügynök beállításaival nyílt meg |
| 2 | `response.created`, majd `response.output_audio.delta` és `response.output_audio_transcript.*` | Lejátszódik az üdvözlés |
| 3 | `conversation.item.create` és `response.create` (kliensről szerverre) | Begépelt fordulót küldesz. Hang esetén ehelyett ezt küldöd: `input_audio_buffer.append` helyette |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | A fordulóészlelés észlelte, hogy elkezdtél, majd abbahagytad a beszédet (csak hang esetén) |
| 5 | `conversation.item.input_audio_transcription.completed` | Az általad mondott szöveg |
| 6 | `response.function_call_arguments.done` | Az ügynök kéri az eszközöd használatát. Válaszolj egy `function_call_output` elemmel, és `response.create` |
| 7 | `response.output_audio.delta` (több), `response.output_audio_transcript.done` | A kimondott válasz, kis darabokban, ahogy megérkeznek |
| 8 | `response.done` | A forduló véget ért. `status` ez `completed`, vagy megadja, miért nem |

Minden JSON-szövegként halad egyetlen WebSocketen; a hang base64-kódolású a `delta`. Böngészőben
ugyanazokat az eseményeket használnád, ezért az SDK típusos objektumokként teszi elérhetővé őket.

## 6. Opcionális: mikrofon használata

`voice_mic.py` a mikrofonod hangját továbbítja az ügynöknek, és lejátssza a választ; ha közben megszólalsz, (amikor beszélni kezdesz,
a sorban álló hang leáll). Használj fejhallgatót, hogy az ügynök ne hallja vissza saját magát.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ez a lépés **nem kötelező, és ezen a kurzuson nem ellenőriztük** : a tesztgépnek nem volt hanghardvere. Ha
> problémásan működik, teszteld ugyanazt az ügynököt a Foundry portál játszóterén (**Ügynökök > létrehozása >** az ügynököt **> Nyisd meg
> a játszótéren**) így elkülönítheted a klienssel kapcsolatos problémákat az ügynök problémáitól.

## 7. Késleltetés, költség, régiók és biztonság

- **Késleltetés.** A természetes beszélgetéshez az első hangnak jóval egy másodpercen belül meg kell érkeznie. A kliens kiírja az
  *első hangig eltelt időt*. Az eszközhívások növelik ezt az időt, ezért tartsd gyorsan az eszközöket, lassú műveleteknél pedig használj egy köztes választ: (egy rövid
  „egy pillanat”) üzenetet. A kaszkádos architektúra minden szakasznál egy újabb köztes lépést ad hozzá.
- **Költség.** A díjak a hangtokenek és a beszédszolgáltatások használatától függenek, így egy hosszú, néma munkamenet is
  költséggel jár. Zárd be azokat a munkameneteket, amelyekre már nincs szükséged. Az `response.done` esemény becsült költséget is tartalmazhat, amelyet
  a kliens kiír. Becsült értékként kezeld, ne számlaként.
- **Régiók és modellek.** Az elérhetőség a projekt régiójától, a modelltől, a hangtól és az előfizetéstől függ.
  Ellenőrizd a portál **Modellek** oldalát, ne csak ezt a leckét.
- **Biztonság.** Soha ne helyezz kulcsokat vagy tokeneket weboldalra vagy mobilalkalmazásba. A Python-kliens a Microsoft Entra ID-identitásoddal jelentkezik be. Egy böngészős alkalmazás rövid élettartamú hitelesítő adatot kérjen a
  saját **háttérrendszerétől
  amely kezeli az identitást, és rendelkezik a Foundry User-szerepkörrel. Ne naplózd a teljes hanganyagot vagy az átiratokat: a**, hang
  alkalmas egy személy azonosítására, ezért `.gitignore` zárja ki `*.wav`.
- **Védelmi korlátok.** Írd bele az utasításokba, hogy az ügynök nem kérhet jelszavakat vagy tokeneket, ahogy ennek a
  leckének az utasításai is teszik, és adj hozzá tartalombiztonsági szabályzatot az [5. leckében](../lesson-5-hosted-agents-production/README.md).

## 8. Takarítás

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Futtasd a `--force` parancsot, mert az élő vagy nemrég használt munkamenetekkel rendelkező ügynök egyébként nem törlődik. Töröld a helyi
`reply.wav` fájlokat. Ha `azd` számodra dedikált projektet hoztál létre, a `azd down` törli a **teljes erőforráscsoportot
parancs**: soha ne futtasd olyan projekten, amelyet másokkal közösen használsz.

## Hibaelhárítás

| Jelenség | Ok | Megoldás |
|---|---|---|
| `azd ai agent invoke` azt írja, hogy nem tud hangalapú beszélgetést indítani | A hangügynökök nem szöveges ügynökök | Használd a `voice_client.py` vagy a játszóteret |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Hiányzik a változó | Állítsd be a projekt végpontjára (ezzel: `/api/projects/<project>`) |
| `Could not get an access token` | Nincs bejelentkezve | Futtasd a `az login` |
| `403` vagy csatlakozáskor jogosultsági hiba jelentkezik | Hiányzó szerepkör | Kérd a **Foundry User** szerepkört a projekthez |
| A modellt vagy a hangot elutasítja a telepítés | Nem érhető el a régiódban | Válassz másik modellt vagy hangot a portál **Modellek** oldalán, vagy válassz másik régiót |
| `needs 24 kHz, 16-bit, mono PCM` | Hibás WAV-formátum | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Az ügynök hang nélkül fejezi be a választ | Eltávolították a hangkimeneti modalitást | Hagyd meg alapértelmezettként a `outputModalities` beállítást, vagy add hozzá `audio` |
| Nem készült átirat arról, amit mondtál | Az átírás le van tiltva | Állítsd be a `audio.input.transcription.model` értékét erre: `azure-speech` |
| Az ügynök folyton önmagának válaszol | A hangszórók hangja bekerül a mikrofonba | Viselj fejhallgatót |
| `Timed out waiting for the agent` | Lassú eszköz vagy kapacitáshiány | Növeld a `--timeout`értékét, ellenőrizd az eszközt |

## Mi lett ellenőrizve

Élő környezetben ellenőrizve, a `azure-ai-projects` 2.11.0-s verzióval és a felügyelt modellel `gpt-realtime-2.1` (saját modell
telepítése nélkül):

- **`azd ai agent init`** a következővel `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  a dokumentációban használt jegyzékfájl formátumát állította elő (`modelType: managed`, `model.id`, legfelső szintű `voice`)A(z)
  beírja a valódi projektvégpontodat a létrehozott `azure.yaml`fájlba, ezért ne véglegesítsd ezt a fájlt.
- **`azd deploy`** elfogadta a jegyzékfájlt, és eljutott a „Hangügynök telepítése” állapotig, de a tesztgépen
  háromszor is hibát jelzett ezzel: `AzureDeveloperCLICredential: exit status 1`egy lassú `az` tokenkérés túllépte
  az azd rövid bejelentkezési időkorlátját. Ehelyett a Python SDK-val hoztuk létre ugyanazt az ügynökverziót,
  (`agents.create_version` ugyanazzal a modellel, utasításokkal, köszöntéssel és eszközzel). Ha ezt a hibát látod,
  melegítsd be a kapcsolatot a `az account get-access-token`paranccsal, majd próbáld újra. Ez a kurzus nem igazolta, hogy az azd telepítése hibamentesen működik.
- **`--text "What should I do on day two?"`**: a köszöntés hangként érkezett meg (körülbelül 9 másodperc alatt), az ügynök meghívta a
  `get_onboarding_checklist` eszközt `{"day": 2}`, felolvasta a három elemet, majd körülbelül 14 másodpercnyi hangot streamelt
  átirattal. Az első hangig eltelt idő 0,78 másodperc volt, az eszközhívással együtt. Körülbelül 120 esemény történt, főként
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` és `response.output_item.added`. A szolgáltatás körülbelül
  0,013 USD-t jelzett erre a fordulóra (becslésként).
- **`--wav`** valós időben streamelt, 24 kHz-es mono fájllal: az ügynök válaszolt, és meghívta az eszközt
  (az első hang 1,5 másodperc alatt érkezett meg), de a kliens ezt írta ki: `Heard: (nothing)`, így ebben a futásban nem érkezett vissza a bemeneti átirat
  . A saját beszéded átiratát kezeld nem ellenőrzöttként.
- Takarítás: az ügynököt kényszerített törléssel távolítottuk el, és egy utólagos listázás szerint már egy sem maradt.

## Források

- [Rövid útmutató: hangalapú promptügynök létrehozása](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Hangügynök konfigurálása](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Ügynökök a Microsoft Foundryban (hangügynökök, GA- és előzetes verziós funkciók)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Üzemeltetett hangügynök telepítése](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [A hangalapú ügynökök díjszabása](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Támogatott régiók és korlátozások](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Modellek kivezetésének ütemezése](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Következő lépések

- Vissza a [2. lecke: ügynökök létrehozása](../lesson-2-agent-development/README.md).
- Következő: [12. lecke: ügynökök figyelése éles környezetben](../lesson-12-production-monitoring/README.md). A hang
  diagramjaihoz – például a kapcsolódási késleltetés méréséhez – Application Insights szükséges.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->