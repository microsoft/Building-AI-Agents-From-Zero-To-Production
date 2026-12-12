# Lekcija 11: Dajte svojem agentu glas uz glasovne agente Foundry

> **Status (provjereno u Microsoft Learn 10. prosinca 2026.).** Microsoft Foundry **glasovni agenti su
> općenito dostupni (GA)**. Nekoliko povezanih dijelova još je u **pretpregledu**: GPT-Live glasovni agenti
> (`sub_protocol: live`), `microsoft-realtime-flash-1` model, SIP povezivanja, telefonske kampanje,
> isporuka nakon poziva, ugrađeni podagenti i WebRTC. Ova lekcija koristi samo put GA i označava svaki
> dio *Pretpregled* znači da nema ugovora o razini usluge, značajke se mogu promijeniti, a Microsoft ne
> preporučuje ga za produkciju.

> **Što je provjereno.** Pokrenuto uživo 10. prosinca 2026. u privremenom projektu Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1)stvaranje upravljanog
> glasovnog agenta i `voice_client.py` s `--text` i `--wav` (pozdravom, pozivom alata, transkriptom i zvukom
> natrag). **Nije pokrenuto:** `azd deploy` do dovršetka (pogledajte posljednji odjeljak), klijent za mikrofon, put omotača s hostingom i igralište. Izvanmrežni testovi pokreću se u CI-ju bez računa za Azure.
> .

U [Lekciji 2](../lesson-2-agent-development/README.md) izradili ste tekstne agente. Mnogi stvarni korisnici ne
žele tipkati: žele razgovarati bez ruku i čuti odgovor za manje od sekunde. A **glasovni agent**
radi upravo to. U ovoj ćete lekciji stvoriti jedan pomoću jedne `azd` naredbe, implementirati ga i voditi
razgovor s njim iz Pythona **bez mikrofona**.

## Što ćete naučiti

- Po čemu se glasovni agent razlikuje od tekstnih agenata koje ste prije izradili.
- Dva načina pokretanja: **upravljani** (Foundry hosta sve) ili **omotač s hostingom** (vaš kod
  generira odgovore).
- Čemu služe postavke modela u stvarnom vremenu, glasa, otkrivanja završetka govornog reda i transkripcije.
- Kako se klijent povezuje putem WebSocketa i kojim redoslijedom vidite događaje u razgovoru.
- Kako testirati upisanim tekstom ili snimljenom audiodatotekom i (po želji) mikrofonom.
- Osnove latencije, troška, regije i sigurnosti.

## Preduvjeti

1. [Lekcija 2](../lesson-2-agent-development/README.md) (znate što su agent, upute i alat).
2. Projekt Microsoft Foundry u regiji u kojoj su dostupni glasovni agenti (pogledajte
   [podržane regije](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   i stranicu **Models** svog projekta).
3. Uloga **Foundry User** u projektu (omogućuje stvaranje agenata i njihovo pozivanje).
4. Prijava u Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ili novija verzija** s proširenjem
   `azure.ai.agents` extension **1.0.0 ili novija verzija** (lekcija je pokrenuta s azd 1.40.2 i proširenjem 1.3.1), i
   **Python 3.12 ili noviji**.
5. **Napomena o troškovima.** Glasovni agenti naplaćuju ulazne i izlazne tokene zvuka modela u stvarnom vremenu (audio), prepoznavanje govora
   za transkript te sve telefonske ili avatarne značajke koje dodate. Kratak probni razgovor
   košta nekoliko centi; otvorena sesija ne. Pogledajte
   [Cijene agenata koji koriste glas](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Postavite Python iz mape lekcije:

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

## 1. Glasovni agent ili tekstni agent?

Glasovni agent **glasovni agent** agent je Foundryjev agent čije je okruženje za izvođenje aktivna **sesija govora u govor** umjesto
zahtjeva i odgovora. Zvuk teče u oba smjera putem jedne otvorene veze. Foundry pokreće
sesiju putem **Voice Live**, usluge koja obrađuje prepoznavanje govora, **izmjenu govornika** (odnosno prepoznavanje
trenutka kad prestanete govoriti), model i sintezu govora.

| | Tekstni agent (Lekcija 2) | Glasovni agent |
|---|---|---|
| Ulaz i izlaz | Tekst, jedan zahtjev i jedan odgovor | Strujanje zvuka u oba smjera (funkcionira i tekst) |
| Veza | HTTPS (Responses API) | Jedan WebSocket po razgovoru |
| Tko odlučuje kada završava govorni red | Vi (šaljete poruku) | Usluga (otkrivanje završetka govornog reda) |
| Može li korisnik prekinuti? | Ne | Da (upad u govor) |
| Testiranje pomoću `azd ai agent invoke` | Da | **Ne.** To nije glasovni klijent. Upotrijebite igralište ili klijent Voice Live, kao što je onaj iz ove lekcije |
| Način interakcije | Može se promijeniti | **Fiksno pri stvaranju.** Da biste promijenili, stvorite drugog agenta |

Postoje dvije **arhitekture** . Usluga odabire jednu na temelju odabranog modela:

| Arhitektura | Tijek | Odaberite je kada |
|---|---|---|
| **Izvorni govor u govor** (model u stvarnom vremenu) | ulazni zvuk, model, izlazni zvuk | Želite najprirodniji razgovor s najmanjom latencijom. Ova lekcija koristi tu mogućnost |
| **Kaskadna** | prepoznavanje govora, tekstni model, sinteza govora | Potreban vam je tekstni model i potpuna kontrola transkripcije ili glasova Azurea te prihvaćate veću latenciju |

## 2. Upravljani agent ili omotač s hostingom?

| Mogućnost | Što pokreće vašu logiku | Status | Koristite je kada |
|---|---|---|---|
| **Upravljani glasovni agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Bez koda i spremnika, **bez vlastite implementacije modela** | GA | Dovoljni su upute i alati. **Ova lekcija** |
| Upravljani glasovni agent s vlastitim modelom (`modelType: self_deployed`) | Foundry, na implementaciji koju ste izradili | GA | Morate koristiti vlastitu implementaciju (kvota, usklađenost, kaskadni tekstni model) |
| **Glasovni omotač s hostingom** (`conversationEngine: { type: hosted_agent }`) | Vaš agent s hostingom ([Lekcija 4](../lesson-4-agentdeployment/README.md)) generira tekst odgovora; glasovni omotač dodaje govor | Provjerite članak u Learnu: neki su njegovi dijelovi označeni kao pretpregled | Vaša logika zahtijeva prilagođeni kod, primjerice okvir ili pristup privatnim podacima |

Obje upravljane mogućnosti pružaju isto iskustvo klijenta. Omotač s hostingom dodaje dvije usluge u jednom
`azure.yaml` (cilj hostinga i glasovni omotač koji pokazuje na njega pomoću `conversationEngine`). Ova lekcija
ne implementira ga; počnite od
[vodiča u Learnu](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Postavke koje oblikuju razgovor

| Postavka | Što radi | U ovoj lekciji |
|---|---|---|
| **Model** (`model.id`) | Model govora u stvarnom vremenu. Uz `modelType: managed`, **usluga** ga hosta | `gpt-realtime-2.1` |
| **Glas** (`voice`, ili `audio.output.voice`) | Kako agent zvuči. Standardni glasovi Azurea, primjerice `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Otkrivanje završetka govornog reda** (`audio.input.turnDetection`) | Kada je pozivatelj završio govoriti. Uključeno prema zadanim postavkama. Vrste uključuju `server_vad` (na temelju tišine), `semantic_vad` i semantičke vrste Azurea | Zadano |
| **Transkripcija** (`audio.input.transcription`) | Tekst onoga što je pozivatelj rekao, za zapisnike i prikaz. Naziv modela *naziv* kao što je `azure-speech`, a ne implementacija | Zadano |
| **Pozdrav** (`greeting`) | Što agent kaže kada sesija počne | Predložak |
| **Upute** | Govorne upute su kratke: osobnost, okruženje („u pozivu”), ton, cilj i zaštitne mjere | Pogledajte `azure.yaml` |
| **Alati** (`tools`) | Funkcije koje agent može pozvati. Vaš klijent pokreće `function` alat i vraća rezultat | `get_onboarding_checklist` |
| **Zvučni format** | Prema zadanim postavkama 24 kHz, 16-bitni mono PCM | Isto |

Otvorite `azure.yaml` u ovoj mapi. Sve gore navedeno što postavite dio je jednog bloka usluge, bez koda.
Learn navodi cijeli popis naprednih polja
[Konfiguriranje glasovnog agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Odaberite model uz otvoren raspored povlačenja modela.** Modeli u stvarnom vremenu povlače se prema objavljenom
> rasporedu. Learn je 10. prosinca 2026. naveo da će se `gpt-realtime` (2025-08-28) povući 2. ožujka 2027. (zamjena
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. lipnja 2027. (zamjena `gpt-realtime-2.1-mini`) i
> `gpt-live-1` 10. rujna 2027. (zamjena `gpt-live-1.1`). Pomoć `azd` i dalje prikazuje
> `gpt-realtime` kao zadanu vrijednost, pa ova lekcija postavlja `gpt-realtime-2.1` izričito. Provjerite
> [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> prije izrade. Pravilo tečaja za `gpt-5.1` tekstne agente ne primjenjuje se na modele u stvarnom vremenu. To su
> zasebne obitelji modela s vlastitim datumima.

## 4. Stvaranje i implementacija glasovnog agenta

`azd ai agent init --kind prompt-voice` stvara manifest umjesto vas. Ovo spremište već sadrži
rezultat s uputama, pozdravom i alatom za Dev Buddyja, pa možete preskočiti `init` i upotrijebiti `azure.yaml` ga takvog kakav jest.
Da biste vidjeli što `init` generira, pokrenite ga u praznoj privremenoj mapi:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Naredba zapisuje `kind: prompt-voice`, `modelType: managed`, `model.id` i `voice`. `--voice`
Zastavica **novi** glasovni agenti: da biste kasnije promijenili glas, uredite `azure.yaml`. Imajte na umu da `init` u
postojeći projekt zapisuje i krajnju točku projekta u `azure.yaml`. Nemojte pohraniti tu datoteku s vlastitom
krajnjom točkom.

Da biste implementirali agenta iz ove lekcije, kopirajte `azure.yaml` u praznu mapu, a zatim pokrenite `azd ai agent init`
i odaberite svoj projekt ili navedite projekt koji već imate. U koracima u nastavku pretpostavlja se da ste unutar
mape čija datoteka `azure.yaml` definira `dev-onboarding-voice` uslugu i okruženje azd:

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

`azd provision` potreban je samo ako projekt još ne postoji; ako ponovno upotrebljavate postojeći projekt,
preskočite ga. U izlazu krajnje točke potražite `endpoints.voice` koji završava s `/endpoint/protocols/voice?api-version=v1`.
To je WebSocket adresa glasovnog protokola.

## 5. Povezivanje iz Pythona bez mikrofona

`voice_client.py` otvara Voice Live WebSocket vezu s vašim agentom pomoću SDK-ja za Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) i vlastitom prijavom
(`DefaultAzureCredential`). Potrebni su samo krajnja točka projekta i naziv agenta:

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

Klijent ispisuje pozdrav, postavlja vaše pitanje, lokalno odgovara na sve pozive alata i ispisuje transkript,
količinu primljenog zvuka, vrijeme do prvog zvuka i vrste primljenih događaja. Da biste poslali snimljeno
pitanje kao da dolazi s mikrofona, proslijedite mono WAV datoteku od 24 kHz i 16 bita pomoću `--wav question.wav`; klijent
struji je u stvarnom vremenu, a zatim šalje sekundu tišine kako bi otkrivanje završetka govornog reda prepoznalo da ste prestali govoriti.

### Tijek događaja

Ne morate pamtiti protokol, ali poznavanje redoslijeda pomaže pri otklanjanju pogrešaka:

| Korak | Događaj (poslužitelj prema klijentu, osim ako nije drukčije navedeno) | Značenje |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesija se otvorila s postavkama vašeg agenta |
| 2 | `response.created`, zatim `response.output_audio.delta` i `response.output_audio_transcript.*` | Pozdrav se reproducira |
| 3 | `conversation.item.create` i `response.create` (klijent prema poslužitelju) | Šaljete tekstualni govorni red. Sa zvukom umjesto toga šaljete `input_audio_buffer.append` umjesto toga |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Otkrivanje završetka govornog reda prepoznalo je da ste počeli i prestali govoriti (samo za zvuk) |
| 5 | `conversation.item.input_audio_transcription.completed` | Tekst onoga što ste rekli |
| 6 | `response.function_call_arguments.done` | Agent želi upotrijebiti vaš alat. Odgovarate s `function_call_output` stavkom i `response.create` |
| 7 | `response.output_audio.delta` (njih), `response.output_audio_transcript.done` | Izgovoreni odgovor, u malim dijelovima koje reproducirate po primitku |
| 8 | `response.done` | Govorni red je završio. `status` jest `completed`, ili navodi razlog |

Sve je JSON tekst na jednoj vezi WebSocket; audio je base64 unutar `delta`. U pregledniku biste koristili
iste događaje, zbog čega ih SDK izlaže kao tipizirane objekte.

## 6. Neobavezno: koristite mikrofon

`voice_mic.py` prenosi zvuk s vašeg mikrofona agentu i reproducira odgovor, uz prekid reprodukcije (dok govorite,
odbacuje se zvuk na čekanju). Koristite slušalice kako agent ne bi čuo sam sebe.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ovaj je korak **neobavezan i nije provjeren** u ovom tečaju: testno računalo nije imalo audioopremu. Ako
> ne radi ispravno, testirajte istog agenta u igralištu portala Foundry (**Izradi > Agenti >** vašeg agenta **> Otvori
> u igralištu**) kako biste razlučili problem klijenta od problema agenta.

## 7. Latencija, trošak, regije i sigurnost

- **Latencija.** Za prirodan razgovor prvi zvuk treba stići znatno prije jedne sekunde. Klijent ispisuje
  *vrijeme do prvog zvuka*. Pozivi alata povećavaju to vrijeme, stoga neka alati budu brzi i koristite privremeni odgovor (kratki
  „samo trenutak”) za one koji traju dulje. Kaskadna arhitektura dodaje jedan korak po fazi.
- **Trošak.** Naplaćuju se audio tokeni i govorne usluge, pa čak i duga sesija bez zvuka i dalje
  stoji. Zatvorite sesije koje vam više nisu potrebne. Događaj `response.done` može sadržavati procijenjeni trošak koji
  klijent ispisuje. Smatrajte ga procjenom, a ne računom.
- **Regije i modeli.** Dostupnost ovisi o regiji projekta, modelu, glasu i pretplati.
  Provjerite stranicu **Modeli** na portalu, a ne samo ovu lekciju.
- **Sigurnost.** Nikada ne stavljajte ključeve ni tokene na web-stranicu ili u mobilnu aplikaciju. Python klijent prijavljuje se pomoću
  vašeg identiteta Microsoft Entra ID. Aplikacija u pregledniku trebala bi dobiti vjerodajnicu kratkog vijeka od **vlastite
  pozadinske usluge**, koja sadrži identitet i ulogu Foundry User. Nemojte zapisivati cijeli audio ni transkripte:
  glas može identificirati osobu, zbog čega `.gitignore` isključuje `*.wav`.
- **Zaštitne mjere.** U uputama navedite da agent ne smije tražiti lozinke ni tokene, kao što to čine upute u
  ovoj lekciji, i dodajte pravila za sigurnost sadržaja kao u [Lekciji 5](../lesson-5-hosted-agents-production/README.md).

## 8. Čišćenje

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Dodajte `--force` jer se agent s aktivnim ili nedavnim sesijama inače neće izbrisati. Izbrišite lokalne
`reply.wav` datoteke. Ako `azd` je za vas stvorio namjenski projekt, `azd down` uklanja cijelu **grupu resursa
nemojte to nikad pokretati nad projektom koji dijelite.**: nemojte to nikad pokretati nad projektom koji dijelite.

## Otklanjanje poteškoća

| Simptom | Uzrok | Rješenje |
|---|---|---|
| `azd ai agent invoke` prijavljuje da ne može pokrenuti glasovni razgovor | Glasovni agenti nisu tekstualni agenti | Koristite `voice_client.py` ili igralište |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Nedostaje varijabla | Postavite je na krajnju točku projekta (pomoću `/api/projects/<project>`) |
| `Could not get an access token` | Niste prijavljeni | Pokrenite `az login` |
| `403` ili se prikazuje pogreška dozvole pri povezivanju | Nedostaje uloga | Zatražite ulogu **Foundry User** za projekt |
| Model ili glas odbijen je prilikom implementacije | Nije dostupan u vašoj regiji | Odaberite drugi model ili glas na stranici **Modeli** na portalu ili odaberite drugu regiju |
| `needs 24 kHz, 16-bit, mono PCM` | Pogrešan WAV format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent završava bez zvuka | Uklonjen je način izlaznog zvuka | Zadržite `outputModalities` kao zadani ili uključite `audio` |
| Nema transkripta onoga što ste izgovorili | Transkripcija je onemogućena | Postavite `audio.input.transcription.model` na `azure-speech` |
| Agent neprestano odgovara sam sebi | Govornici su usmjereni na mikrofon | Nosite slušalice |
| `Timed out waiting for the agent` | Spor alat ili nedovoljan kapacitet | Povećajte `--timeout`, provjerite alat |

## Što je provjereno

Provjereno uživo uz `azure-ai-projects` 2.11.0 i upravljani model `gpt-realtime-2.1` (nije bilo potrebno
postavljanje vlastitog modela):

- **`azd ai agent init`** s `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  proizveo je oblik manifesta korišten ovdje (`modelType: managed`, `model.id`, najviše `voice`). Zapisuje
  stvarnu krajnju točku vašeg projekta u generiranu `azure.yaml`, stoga nemojte predati tu datoteku u sustav za kontrolu verzija.
- **`azd deploy`** prihvatio je manifest i dosegnuo „Deploying voice agent”, no na testnom računalu
  tri puta nije uspio s pogreškom `AzureDeveloperCLICredential: exit status 1`: spor `az` zahtjev tokena premašio je
  kratko vremensko ograničenje prijave azd-a. Umjesto toga izradili smo istu verziju agenta pomoću Python SDK-a
  (`agents.create_version` s istim modelom, uputama, pozdravom i alatom). Ako vidite ovu pogrešku,
  zagrijte uslugu pomoću `az account get-access-token`, a zatim pokušajte ponovno. Ovaj tečaj nije potvrdio uspješnu čistu implementaciju azd-om.
- **`--text "What should I do on day two?"`**: pozdrav je stigao kao zvuk (oko 9 s), agent je pozvao
  `get_onboarding_checklist` s `{"day": 2}`, pročitao tri stavke i emitirao oko 14 s zvuka
  s transkriptom. Vrijeme do prvog zvuka iznosilo je 0,78 s, uključujući poziv alata. Oko 120 događaja, uglavnom
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` i `response.output_item.added`. Usluga je prijavila oko
  0,013 USD za taj red (procjena).
- **`--wav`** s datotekom mono 24 kHz koja se emitirala u stvarnom vremenu: agent je odgovorio i pozvao alat
  (prvi zvuk nakon 1,5 s), no klijent je ispisao `Heard: (nothing)`, pa se transkript ulaza nije vratio u
  tom izvođenju. Smatrajte transkript vlastitog govora nepotvrđenim.
- Čišćenje: agent je izbrisan uz force, a naknadni popis nije pokazao nijednog preostalog.

## Izvori

- [Brzi početak: stvaranje agenta s glasovnim upitima](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfiguriranje glasovnog agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti u Microsoft Foundryju (glasovni agenti, općenito dostupne i pretpregledne značajke)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementacija hostanog glasovnog agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Cijene glasovnih agenata](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podržane regije i ograničenja](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Daljnji koraci

- Natrag na [Lekcija 2: izrada agenata](../lesson-2-agent-development/README.md).
- Zatim, [Lekcija 12: praćenje agenata u produkciji](../lesson-12-production-monitoring/README.md). Glasovni
  grafikoni, primjerice latencija povezivanja, zahtijevaju Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->