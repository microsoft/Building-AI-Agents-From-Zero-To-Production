# 11. lecke: Adj hangot az ügynöködnek a Foundry hangügynökeivel

> **Állapot (2026. december 10-én ellenőrizve a Microsoft Learn alapján).** A Microsoft Foundry **hangügynökei
> általánosan elérhetők (GA)**. Néhány kapcsolódó elem még **előzetes verziójú**: GPT-Live hangügynökök
> (`sub_protocol: live`), a `microsoft-realtime-flash-1` modell, a SIP-kapcsolatok, a telefonos kampányok,
> a hívás utáni kézbesítés, a beágyazott alügynökök és a WebRTC. Ez a lecke csak az általánosan elérhető útvonalat használja, és minden
> előzetes verziójú elemet megjelöl. *Előzetes verzió* esetén nincs szolgáltatási szintű megállapodás, a funkciók változhatnak, és a Microsoft
> éles környezetben való használatra nem ajánlja.

> **Ellenőrzött elemek.** 2026. december 10-én élesben futtatva egy eldobható Foundry-projekten:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), a felügyelt
> hangügynök létrehozása, valamint `voice_client.py` a `--text` a `--wav` (üdvözlés, az eszközhívás, az átirat és a hang
> vissza). **Nem futott:** `azd deploy` a befejezésig (lásd az utolsó részt), a mikrofonos kliens, a
> hosztolt wrapper útvonala és a játszótér. Az offline tesztek CI-ben futnak, Azure-fiók nélkül.

A [2. leckében](../lesson-2-agent-development/README.md) szöveges ügynököket építettél. Sok valódi felhasználó nem
gépelni szeretne: inkább beszélne, kézhasználat nélkül, és egy másodpercen belül választ hallana. Egy **hangügynök**
pontosan ezt teszi. Ebben a leckében egyetlen `azd` paranccsal
párbeszédet folytathatsz vele Pythonból **mikrofon nélkül**.

## Amit megtanulsz

- Miben különbözik egy hangügynök a korábban létrehozott szöveges ügynököktől.
- A futtatás két módja: **felügyelt** (a Foundry mindent üzemeltet) vagy egy **hosztolt wrapper** (a kódod
  állítja elő a válaszokat).
- Mit csinálnak a valós idejű modell, a hang, a fordulófelismerés és az átírás beállításai.
- Hogyan csatlakozik egy kliens WebSocketen keresztül, és milyen sorrendben jelennek meg az események egy beszélgetés során.
- Hogyan tesztelhetsz beírt szöveggel vagy rögzített hangfájllal, és (igény szerint) mikrofonnal.
- A késleltetés, a költségek, a régió és a biztonság alapjai.

## Előfeltételek

1. [2. lecke](../lesson-2-agent-development/README.md) (ismered, mi az ügynök, az utasítás és az eszköz).
2. Microsoft Foundry-projekt egy olyan régióban, ahol elérhetők a hangügynökök (lásd a
   [támogatott régiókat](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   és a projekted **Modellek** lapját).
3. A **Foundry-felhasználó** szerepkör a projekten (lehetővé teszi ügynökök létrehozását és meghívását).
4. Bejelentkezés az Azure CLI-be (`az login`), **Azure Developer CLI (`azd`) 1.37.0 vagy újabb** a
   `azure.ai.agents` bővítménnyel **1.0.0 vagy újabb** (a leckét az azd 1.40.2-es verziójával és az 1.3.1-es bővítménnyel futtattuk), valamint
   **Python 3.12 vagy újabb**.
5. **Költségekkel kapcsolatos megjegyzés.** A hangügynökök számlázása a valós idejű modell bemenete és kimenete, (a hangtokenek), a beszéd
   átírása és az általad hozzáadott telefonos vagy avatárfunkciók alapján történik. Egy rövid tesztbeszélgetés
   fillérekbe kerül; egy munkamenet nyitva hagyása nem. Lásd:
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

A **hangügynök** olyan Foundry-ügynök, amelynek futtatókörnyezete egy élő **beszéd-beszéd** munkamenet, nem pedig egy
kérés és válasz. A hang mindkét irányba áramlik egyetlen nyitott kapcsolaton keresztül. A Foundry a munkamenetet a
szolgáltatáson keresztül futtatja, amely a következőket kezeli: **Voice Live**, beszédfelismerés, **a beszédváltások** (felismerése, vagyis annak megállapítása,
mikor hagytad abba a beszédet), a modell és a beszédszintézis.

| | Szöveges ügynök (2. lecke) | Hangügynök |
|---|---|---|
| Bemenet és kimenet | Szöveg, egy kérés és egy válasz | Kétirányú hangstreamelés (szöveg is használható) |
| Kapcsolat | HTTPS (Responses API) | Beszélgetésenként egy WebSocket |
| Ki dönti el, mikor ér véget egy forduló? | Te (te küldesz üzenetet) | A szolgáltatás (fordulófelismerés) |
| Megszakíthatja a felhasználó a beszélgetést? | Nem | Igen (közbevágás) |
| Tesztelés `azd ai agent invoke` | Igen | **Nem.** Ez nem hangkliens. Használd a játszóteret vagy egy Voice Live-klienst, például a lecke |
| interakciós módját | Módosítható | **Létrehozáskor rögzített.** A váltáshoz hozz létre egy másik ügynököt |

Két **architektúra** létezik. A szolgáltatás a kiválasztott modell alapján választ közülük:

| Architektúra | Folyamat | Akkor válaszd, ha |
|---|---|---|
| **Natív beszéd-beszéd** (valós idejű modell) | hangbemenet, modell, hangkimenet | A legtermészetesebb, legalacsonyabb késleltetésű beszélgetést szeretnéd. Ez a lecke ezt használja |
| **Lépcsőzetes** | beszédfelismerés, szöveges modell, beszédszintézis | Szöveges modellre, az átírás teljes körű vezérlésére vagy Azure-hangokra van szükséged, és elfogadod a nagyobb késleltetést |

## 2. Felügyelt megoldás vagy hosztolt wrapper?

| Lehetőség | Mi futtatja a logikát? | Állapot | Akkor használd, ha |
|---|---|---|---|
| **Felügyelt hangügynök** (`kind: prompt-voice`, `modelType: managed`) | A Foundry. Nincs kód, nincs tároló, **és nem kell saját modellt üzembe helyezned** | GA | Elegendőek az utasítások és az eszközök. **Ez a lecke** |
| Felügyelt hangügynök saját modellel (`modelType: self_deployed`) | A Foundry, egy általad létrehozott üzembe helyezésen | GA | Saját üzembe helyezést kell használnod (kvóta, megfelelőség, lépcsőzetes szöveges modell) |
| **Hosztolt hang-wrapper** (`conversationEngine: { type: hosted_agent }`) | A hosztolt ügynököd ([4. lecke](../lesson-4-agentdeployment/README.md)) állítja elő a válasz szövegét; egy hang-wrapper beszédet ad hozzá | Ellenőrizd a Learn-cikket: egyes részei előzetes verzióként vannak megjelölve | A logikádhoz egyéni kódra van szükség, például egy keretrendszerhez vagy a privát adatok eléréséhez |

Mindkét felügyelt lehetőség ugyanazt a kliensélményt nyújtja. A hosztolt wrapper két szolgáltatást ad hozzá egy
`azure.yaml` (a hosztolt célpontot és egy arra mutató hang-wrappert a `conversationEngine`)használatával. Ez a lecke
nem helyezi üzembe; indulj ki a
[Learn útmutatójából](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. A beszélgetést alakító beállítások

| Beállítás | Mit csinál? | Ebben a leckében |
|---|---|---|
| **Modell** (`model.id`) | A valós idejű beszédmodell. A `modelType: managed`esetén a **szolgáltatás** üzemelteti | `gpt-realtime-2.1` |
| **Hang** (`voice`vagy `audio.output.voice`) | Az ügynök hangja. Az Azure szokásos hangjai, például `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Fordulófelismerés** (`audio.input.turnDetection`) | Annak megállapítása, hogy a hívó befejezte-e a beszédet. Alapértelmezés szerint be van kapcsolva. Típusai közé tartozik a `server_vad` (csendalapú), `semantic_vad` és az Azure szemantikai típusai | Alapértelmezett |
| **Átírás** (`audio.input.transcription`) | A hívó által mondottak szövege a naplókhoz és a megjelenítéshez. Egy modell *neve* például `azure-speech`, nem üzembe helyezés | Alapértelmezett |
| **Üdvözlés** (`greeting`) | Amit az ügynök a munkamenet indításakor mond | Sablon |
| **Utasítások** | A hangpromptok rövidek: személyiség, környezet („hívás közben”), hangnem, cél, korlátozások | Lásd: `azure.yaml` |
| **Eszközök** (`tools`) | Az ügynök által meghívható függvények. A kliensed futtat egy `function` eszközt, és visszaküldi az eredményt | `get_onboarding_checklist` |
| **Hangformátum** | Alapértelmezés szerint 24 kHz-es, 16 bites, monó PCM | Ugyanaz |

Nyisd meg `azure.yaml` ebben a mappában. A fentiek mindegyikét kód nélkül, egyetlen szolgáltatási blokkban állítod be.
A Learn a speciális mezők teljes listáját ismerteti
[Hangügynök konfigurálása](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **A modell kiválasztásakor legyen nyitva a kivezetési ütemterv.** A valós idejű modelleket közzétett ütemterv szerint
> vezetik ki. 2026. december 10-én a Learn a következőt sorolta fel: `gpt-realtime` (2025-08-28) kivezetés: 2027. március 2. (helyettesítő modell
> `gpt-realtime-2.1`), `gpt-realtime-mini` 2027. június 15-én (helyettesítő modell `gpt-realtime-2.1-mini`) és
> `gpt-live-1` 2027. szeptember 10-én (helyettesítő modell `gpt-live-1.1`). A `azd` súgó továbbra is ezt mutatja alapértelmezettként, ezért ez a lecke kifejezetten beállítja a
> `gpt-realtime` értéket. Ellenőrizd a `gpt-realtime-2.1` modellt
> [kivezetési ütemtervét](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> mielőtt elkészíted. A szöveges ügynökökre vonatkozó tanfolyami szabályzat `gpt-5.1` nem érvényes a valós idejű modellekre. Ezek
> különálló modellcsaládok, saját dátumokkal.

## 4. A hangügynök létrehozása és üzembe helyezése

`azd ai agent init --kind prompt-voice` létrehozza neked a jegyzékfájlt. Ez a tárház már tartalmazza az
eredményt Dev Buddy utasításaival, üdvözlésével és eszközével, ezért kihagyhatod a `init` futtatását, és használhatod `azure.yaml` változtatás nélkül.
Ha látni szeretnéd, mit `init` hoz létre, futtasd egy üres ideiglenes mappában:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

A parancs létrehozza a következő fájlokat: `kind: prompt-voice`, `modelType: managed`, `model.id` és `voice`. A `--voice`
jelző csak **új** hangügynökökhöz használható: a hang későbbi módosításához szerkeszd a `azure.yaml`fájlt. Vedd figyelembe, hogy egy `init` meglévő projekten
is a projektvégpontot írja a `azure.yaml`fájlba. Ne véglegesítsd ezt a fájlt valódi
végponttal.

A lecke ügynökének üzembe helyezéséhez másold a `azure.yaml` fájlt egy üres mappába, majd futtasd a `azd ai agent init`
parancsot, és válaszd ki a projektedet, vagy add meg egy már meglévő projekt elérési adatait. Az alábbi lépések feltételezik, hogy egy olyan
mappában vagy, amelynek `azure.yaml` fájlja határozza meg a `dev-onboarding-voice` szolgáltatást és az azd-környezetet:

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
hagyd ki. A végpontkimenetben keresd a következőt: `endpoints.voice` amelynek a végződése `/endpoint/protocols/voice?api-version=v1`.
Ez a hangprotokoll WebSocket-címe.

## 5. Csatlakozás Pythonból, mikrofon nélkül

`voice_client.py` Voice Live WebSocketet nyit az ügynöködhöz a Foundry SDK használatával
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) és a saját bejelentkezéseddel
(`DefaultAzureCredential`). Csak a projektvégpontra és az ügynök nevére van szüksége:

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

A kliens kiírja az üdvözlést, lefuttatja a kérdésedet, helyben megválaszolja az eszközhívásokat, majd kiírja az átiratot,
a visszaérkezett hang mennyiségét, az első hangig eltelt időt és a fogadott eseménytípusokat. Ha azt szeretnéd, hogy egy rögzített
kérdést úgy halljon, mintha mikrofonból érkezne, adj meg egy 24 kHz-es, 16 bites, monó WAV-fájlt a `--wav question.wav`segítségével; a kliens
valós idejű sebességgel továbbítja, majd egy másodperc csendet küld, hogy a fordulófelismerés észlelje, mikor hagytad abba a beszédet.

### Az események sorrendje

Nem kell megjegyezned a protokollt, de a sorrend ismerete segít a hibakeresésben:

| Lépés | Esemény (ha nincs másként jelezve, a kiszolgálótól az ügyfél felé) | Jelentés |
|---|---|---|
| 1 | `session.created`, `session.updated` | A munkamenet az ügynök beállításaival megnyílt |
| 2 | `response.created`, majd `response.output_audio.delta` és `response.output_audio_transcript.*` | Lejátszódik az üdvözlés |
| 3 | `conversation.item.create` és `response.create` (kliens a kiszolgáló felé) | Szöveges fordulót küldesz. Hang esetén ehelyett ezt küldöd: `input_audio_buffer.append` helyette |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | A fordulófelismerés észlelte, hogy elkezdtél, majd abbahagytad a beszédet (csak hang esetén) |
| 5 | `conversation.item.input_audio_transcription.completed` | Az általad mondottak szövege |
| 6 | `response.function_call_arguments.done` | Az ügynök kéri az eszköz használatát. Válaszolj egy `function_call_output` elemmel és egy `response.create` |
| 7 | `response.output_audio.delta` (sok), `response.output_audio_transcript.done` | A kimondott válasz kisebb darabokban érkezik, amelyeket érkezéskor lejátszhatsz |
| 8 | `response.done` | A forduló véget ért. `status` az `completed`vagy megadja ennek okát |

Minden JSON-szöveg egyetlen WebSocketen halad; a hang base64-ként van a `delta`.
ugyanazokat az eseményeket használná, ezért az SDK típusos objektumokként teszi elérhetővé őket.

## 6. Opcionális: használjon mikrofont

`voice_mic.py` a mikrofon hangját továbbítja az ügynöknek, és lejátssza a választ, közbeszólási lehetőséggel (amikor megszólal,
a sorban álló hang eldobásra kerül). Használjon headsetet, hogy az ügynök ne hallja vissza saját magát.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ez a lépés **opcionális, és ebben a kurzusban nem ellenőriztük** : a tesztgépen nem volt hanghardver. Ha
> nem működik megfelelően, tesztelje ugyanazt az ügynököt a Foundry portál játszóterén (**Ügynökök > az >** ügynökét **> Megnyitás
> a játszótéren**) így elkülönítheti a klienssel kapcsolatos problémákat az ügynök problémáitól.

## 7. Késleltetés, költség, régiók és biztonság

- **Késleltetés.** A természetes beszélgetéshez az első hangnak jóval egy másodpercen belül meg kell érkeznie. A kliens kiírja az
  *első hangig eltelt időt*. Az eszközhívások növelik ezt, ezért tartsa gyorsan az eszközöket, és használjon köztes választ (egy rövid
  „egy pillanat”) üzenetet a lassabb műveletekhez. A lépcsőzetes architektúra minden szakaszban egy újabb hálózati lépést jelent.
- **Költség.** A díjak a hangtokenektől és a beszédszolgáltatásoktól függenek, ezért egy hosszú, csendes munkamenet is
  költséggel jár. Zárja be a már nem szükséges munkameneteket. Az `response.done` esemény tartalmazhat egy becsült költséget, amelyet
  a kliens kiír. Ezt becslésként kezelje, ne számlaként.
- **Régiók és modellek.** Az elérhetőség a projekt régiójától, a modelltől, a hangtól és az előfizetéstől függ.
  Ellenőrizze a portál **Modellek** oldalát, ne csak ezt a leckét.
- **Biztonság.** Soha ne helyezzen kulcsokat vagy tokeneket weboldalra vagy mobilalkalmazásba. A Python-kliens a
  Microsoft Entra ID-identitásával jelentkezik be. Egy böngészőalkalmazásnak rövid élettartamú hitelesítő adatot kell kapnia **a saját
  háttérrendszerétől**, amely az identitást és a Foundry User szerepkört kezeli. Ne naplózza a teljes hanganyagot vagy átiratokat: egy
  hang alapján azonosítható egy személy, ezért `.gitignore` kizárja `*.wav`.
- **Védőkorlátok.** Az utasításokban mondja ki, hogy az ügynök nem kérhet jelszavakat vagy tokeneket, ahogy ez a
  lecke is teszi, és adjon hozzá tartalombiztonsági szabályzatot az [5. leckében](../lesson-5-hosted-agents-production/README.md).

## 8. Takarítás

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Adja hozzá `--force` mert az élő vagy nemrég használt munkamenetekkel rendelkező ügynök egyébként nem törlődik. Törölje a helyi
`reply.wav` fájlokat. Ha `azd` létrehozott Önnek egy külön projektet, `azd down` eltávolítja a **teljes erőforrás-
csoportot**: soha ne futtassa megosztott projekten.

## Hibaelhárítás

| Jelenség | Ok | Megoldás |
|---|---|---|
| `azd ai agent invoke` azt írja, hogy nem tud hangbeszélgetést indítani | A hangügynökök nem szöveges ügynökök | Használja a `voice_client.py` vagy a játszóteret |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Hiányzik a változó | Állítsa be a projekt végpontjára (a következővel `/api/projects/<project>`) |
| `Could not get an access token` | Nincs bejelentkezve | Futtassa a `az login` |
| `403` vagy csatlakozáskor jogosultsági hiba jelentkezik | Hiányzó szerepkör | Kérje a **Foundry User** szerepkört a projekthez |
| A modellt vagy a hangot a telepítés elutasítja | A régiójában nem érhető el | Válasszon másik modellt vagy hangot a portál **Modellek** oldalán, vagy válasszon másik régiót |
| `needs 24 kHz, 16-bit, mono PCM` | Nem megfelelő WAV-formátum | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Az ügynök hang nélkül fejezi be a műveletet | Eltávolították a hangkimeneti módot | Hagyja meg a `outputModalities` beállítást alapértelmezettként, vagy vegye fel a `audio` |
| Nincs átirat arról, amit mondott | Az átírás le van tiltva | Állítsa be a `audio.input.transcription.model` értékre `azure-speech` |
| Az ügynök folyton saját magának válaszol | A hangszórók hangja bekerül a mikrofonba | Viseljen headsetet |
| `Timed out waiting for the agent` | Lassú eszköz vagy kapacitáshiány | Növelje a `--timeout`értékét, ellenőrizze az eszközt |

## Mi lett ellenőrizve

Élőben ellenőrizve, a `azure-ai-projects` 2.11.0-s verziójával és a felügyelt modellel `gpt-realtime-2.1` (saját modell
telepítésére nem volt szükség):

- **`azd ai agent init`** a `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  állította elő az itt használt jegyzék formátumát (`modelType: managed`, `model.id`felső szintű `voice`)Ezt írja bele
  a valódi projekt-végpontot a létrehozott `azure.yaml`fájlba, ezért ne véglegesítse ezt a fájlt.
- **`azd deploy`** elfogadta a jegyzéket, és eljutott a „Hangügynök telepítése” állapotig, de a tesztgépen
  háromszor is meghiúsult a következő hibával: `AzureDeveloperCLICredential: exit status 1`: egy lassú `az` tokenkérés túllépte
  az azd rövid bejelentkezési időkorlátját. Ugyanezt az ügynökverziót a Python SDK-val hoztuk létre helyette,
  (`agents.create_version` ugyanazzal a modellel, utasításokkal, üdvözléssel és eszközzel). Ha ezt a hibát látja,
  melegítse be a `az account get-access-token`használatával, majd próbálja újra. Ez a kurzus nem igazolta a hibamentes azd-telepítést.
- **`--text "What should I do on day two?"`**: az üdvözlés hangként érkezett meg (körülbelül 9 másodperc alatt)az ügynök meghívta a
  `get_onboarding_checklist` eszközt `{"day": 2}`visszaolvasta a három elemet, és körülbelül 14 másodpercnyi hangot közvetített
  átirattal együtt. Az első hangig eltelt idő az eszközhívással együtt 0,78 másodperc volt. Körülbelül 120 esemény történt, főként
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` és `response.output_item.added`. A szolgáltatás körülbelül
  0,013 USD-t jelzett a fordulóra (becslésként).
- **`--wav`** valós időben közvetített, 24 kHz-es mono fájllal: az ügynök válaszolt, és meghívta az eszközt
  (az első hang 1,5 másodperc után érkezett meg)de a kliens ezt írta ki: `Heard: (nothing)`így ebben a futásban nem érkezett vissza bemeneti átirat
  . Saját beszédének átiratát kezelje nem ellenőrzöttként.
- Takarítás: az ügynököt force kapcsolóval töröltük, majd egy utólagos listázás megerősítette, hogy nem maradt belőle példány.

## Források

- [Rövid útmutató: hangalapú promptügynök létrehozása](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Hangügynök konfigurálása](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Ügynökök a Microsoft Foundryban (hangügynökök, általánosan elérhető és előzetes verziójú funkciók)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Üzemeltetett hangügynök telepítése](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [A hangalapú ügynökök díjszabása](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Támogatott régiók és korlátozások](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Modellek kivezetési ütemterve](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Következő lépések

- Vissza a [2. lecke: ügynökök készítése](../lesson-2-agent-development/README.md).
- Következő: [12. lecke: ügynökök éles környezetben történő monitorozása](../lesson-12-production-monitoring/README.md). A hang
  diagramjai, például a csatlakozási késleltetés, az Application Insights szolgáltatást igénylik.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->