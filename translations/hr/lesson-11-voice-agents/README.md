# Lekcija 11: Dajte svom agentu glas uz Foundry voice agente

> **Status (provjereno u odnosu na Microsoft Learn 10. prosinca 2026.).** Microsoft Foundry **voice agenti
> općenito dostupni (GA)**. Nekoliko povezanih dijelova još je u **pretpregledu**: GPT-Live voice agenti
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` SIP povezivanja, telefonske kampanje,
> isporuka nakon poziva, ugrađeni podagenti i WebRTC. Ova lekcija koristi samo put GA i označava svaki
> dio *Pretpregled* znači da nema ugovora o razini usluge, značajke se mogu promijeniti, a Microsoft
> ne preporučuje ga za produkciju.

> **Što je provjereno.** Izvedeno uživo 10. prosinca 2026. u privremenom Foundry projektu:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1)stvaranje upravljanog
> voice agenta `voice_client.py` s `--text` i `--wav` (pozdravom, pozivom alata, transkriptom i zvukom
> natrag). **Nije izvedeno:** `azd deploy` do kraja (vidi posljednji odjeljak), klijentom s mikrofonom,
> putanjom omotača u hostingu i igralištem. Izvanmrežni testovi izvode se u CI-ju bez Azure računa.

U [Lekciji 2](../lesson-2-agent-development/README.md) izradili ste tekstualne agente. Mnogi stvarni korisnici ne
žele tipkati: žele razgovarati, bez upotrebe ruku, i čuti odgovor za manje od sekunde. A **voice agent**
radi upravo to. U ovoj ćete lekciji izraditi agenta jednom `azd` naredbom, implementirati ga i voditi
razgovor s njim iz Pythona **bez mikrofona**.

## Što ćete naučiti

- Po čemu se voice agent razlikuje od tekstualnih agenata koje ste prije izradili.
- Dva načina pokretanja: **upravljani** (Foundry hosta sve) ili **omotač u hostingu** (vaš kôd
  generira odgovore).
- Što rade postavke modela u stvarnom vremenu, glasa, otkrivanja poteza i transkripcije.
- Kako se klijent povezuje putem WebSocketa i kojim redoslijedom vidite događaje u razgovoru.
- Kako testirati upisanim tekstom ili snimljenom audiodatotekom i (po želji) mikrofonom.
- Osnove latencije, troškova, regije i sigurnosti.

## Preduvjeti

1. [Lekcija 2](../lesson-2-agent-development/README.md) (znate što su agent, upute i alat).
2. Microsoft Foundry projekt u regiji u kojoj su voice agenti dostupni (pogledajte
   [podržane regije](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   i stranicu **Modeli** svojeg projekta).
3. Uloga **Korisnik Foundryja** u projektu (omogućuje stvaranje agenata i njihovo pozivanje).
4. Prijava u Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ili noviji** s proširenjem
   `azure.ai.agents` proširenje **1.0.0 ili novije** (lekcija je izvedena uz azd 1.40.2 i proširenje 1.3.1), i
   **Python 3.12 ili noviji**.
5. **Napomena o troškovima.** Voice agenti naplaćuju ulazne i izlazne tokene modela u stvarnom vremenu (audio tokene)prepoznavanje govora
   za transkript i sve telefonske ili avatar značajke koje dodate. Kratak probni razgovor
   košta nekoliko centi; otvorena sesija ne. Pogledajte
   [Cijene agenata temeljenih na glasu](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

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

## 1. Voice agent ili tekstualni agent?

A **voice agent** je Foundry agent čije je izvođenje aktivna **sesija govora u govor** umjesto
zahtjeva i odgovora. Zvuk teče u oba smjera preko jedne otvorene veze. Foundry pokreće
sesiju putem **Voice Live**, usluge koja obrađuje prepoznavanje govora, **izmjenu redova** (odnosno prepoznavanje
trenutka kad ste prestali govoriti), modela i sinteze govora.

| | Tekstualni agent (Lekcija 2) | Voice agent |
|---|---|---|
| Ulaz i izlaz | Tekst, jedan zahtjev i jedan odgovor | Strujanje zvuka u oba smjera (radi i tekst) |
| Veza | HTTPS (Responses API-ja) | Jedan WebSocket po razgovoru |
| Tko odlučuje kada potez završava | Vi (šaljete poruku) | Usluga (otkrivanje poteza) |
| Može li korisnik prekinuti? | Ne | Da (upad) |
| Testiranje s `azd ai agent invoke` | Da | **Ne.** To nije glasovni klijent. Upotrijebite igralište ili Voice Live klijent kao što je onaj u ovoj lekciji |
| Način interakcije | Promjenjiv | **Fiksiran pri stvaranju.** Za promjenu stvorite drugog agenta |

Dvije **arhitekture** su dostupne. Usluga odabire jednu na temelju modela koji odaberete:

| Arhitektura | Tijek | Odaberite je kada |
|---|---|---|
| **Izvorni govor-u-govor** (model u stvarnom vremenu) | ulazni zvuk, model, izlazni zvuk | Želite najprirodniji razgovor s najmanjom latencijom. U ovoj se lekciji koristi |
| **Lančana** | prepoznavanje govora, tekstualni model, sinteza govora | Potreban vam je tekstualni model, potpuna kontrola transkripcije ili Azure glasova, a prihvaćate veću latenciju |

## 2. Upravljani agent ili omotač u hostingu?

| Mogućnost | Što pokreće vašu logiku | Status | Upotrijebite kada |
|---|---|---|---|
| **Upravljani voice agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Bez koda, bez spremnika, **bez vlastite implementacije modela** | GA | Dovoljne su upute i alati. **Ova lekcija** |
| Upravljani voice agent s vlastitim modelom (`modelType: self_deployed`) | Foundry, u implementaciji koju ste izradili | GA | Morate upotrijebiti vlastitu implementaciju (kvota, usklađenost, lančani tekstualni model) |
| **Hostani voice omotač** (`conversationEngine: { type: hosted_agent }`) | Vaš hostani agent ([Lekcija 4](../lesson-4-agentdeployment/README.md)) generira tekst odgovora; glasovni omotač dodaje govor | Provjerite članak Learn: neki su njegovi dijelovi označeni kao pretpregled | Vaša logika zahtijeva prilagođeni kôd, primjerice okvir ili pristup privatnim podacima |

Obje upravljane mogućnosti pružaju isto korisničko iskustvo klijenta. Hostani omotač objedinjuje dvije usluge u jednom
`azure.yaml` (hostano odredište i glasovni omotač koji upućuje na njega pomoću `conversationEngine`). Ova lekcija
ga ne implementira; počnite s
[vodičem Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Postavke koje oblikuju razgovor

| Postavka | Što radi | U ovoj lekciji |
|---|---|---|
| **Model** (`model.id`) | Model govora u stvarnom vremenu. Uz `modelType: managed`, **usluga** ga hosta | `gpt-realtime-2.1` |
| **Glas** (`voice`ili `audio.output.voice`) | Kako agent zvuči. Standardni Azure glasovi, kao što su `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Otkrivanje poteza** (`audio.input.turnDetection`) | Kada je pozivatelj završio govoriti. Uključeno prema zadanim postavkama. Vrste uključuju `server_vad` (na temelju tišine), `semantic_vad` i Azure semantičke vrste | Zadano |
| **Transkripcija** (`audio.input.transcription`) | Tekst onoga što je pozivatelj rekao, za zapisnike i prikaz. Naziv *modela* kao što je `azure-speech`, a ne implementacija | Zadano |
| **Pozdrav** (`greeting`) | Što agent kaže pri početku sesije | Predložak |
| **Upute** | Glasovni upiti su kratki: osobnost, okruženje („u pozivu”), ton, cilj, zaštitne mjere | Pogledajte `azure.yaml` |
| **Alati** (`tools`) | Funkcije koje agent može pozvati. Vaš klijent pokreće `function` alat i vraća rezultat | `get_onboarding_checklist` |
| **Zvučni format** | 24 kHz, 16-bitni mono PCM prema zadanim postavkama | Isto |

Otvorite `azure.yaml` u ovoj mapi. Sve što ste gore postavili nalazi se u jednom servisnom bloku, bez koda.
Learn naziva cijeli popis naprednih polja
[Konfiguriranje voice agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Odaberite model dok je raspored povlačenja još otvoren.** Povlačenje modela u stvarnom vremenu odvija se prema objavljenom
> rasporedu. 10. prosinca 2026. Learn je naveo da se `gpt-realtime` (2025-08-28) povlači 2. ožujka 2027. (zamjena
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. lipnja 2027. (zamjena `gpt-realtime-2.1-mini`) i
> `gpt-live-1` 10. rujna 2027. (zamjena `gpt-live-1.1`). Pomoć `azd` i dalje prikazuje
> `gpt-realtime` kao zadani, pa ova lekcija izričito postavlja `gpt-realtime-2.1` . Provjerite
> [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> prije izrade. Pravilo tečaja za `gpt-5.1` tekstualne agente ne vrijedi za modele u stvarnom vremenu. To su
> zasebne obitelji modela s vlastitim datumima.

## 4. Stvorite i implementirajte voice agenta

`azd ai agent init --kind prompt-voice` stvara manifest umjesto vas. Ovo spremište već sadrži
rezultat s uputama, pozdravom i alatom Dev Buddyja, pa možete preskočiti `init` i upotrijebiti `azure.yaml` takav kakav jest.
Da biste vidjeli što `init` generira, pokrenite ga u praznoj privremenoj mapi:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Naredba zapisuje `kind: prompt-voice`, `modelType: managed`, `model.id` i `voice`. Oznaka `--voice`
služi samo za **nove** voice agente: da biste kasnije promijenili glas, uredite `azure.yaml`. Imajte na umu da `init` prema
postojećem projektu također zapisuje krajnju točku projekta u `azure.yaml`. Nemojte predati tu datoteku s pravom
krajnjom točkom.

Da biste implementirali agenta iz ove lekcije, kopirajte `azure.yaml` u praznu mapu, a zatim pokrenite `azd ai agent init`
i odaberite projekt ili usmjerite na projekt koji već imate. Sljedeći koraci pretpostavljaju da ste u
mapi čiji `azure.yaml` definira `dev-onboarding-voice` uslugu i azd okruženje:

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
preskočite ga. U izlazu krajnje točke potražite `endpoints.voice` koja završava s `/endpoint/protocols/voice?api-version=v1`.
To je WebSocket adresa glasovnog protokola.

## 5. Povežite se iz Pythona bez mikrofona

`voice_client.py` otvara Voice Live WebSocket vezu s agentom putem Foundry SDK-ja
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) i vlastite prijave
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

Klijent ispisuje pozdrav, obrađuje vaše pitanje, lokalno odgovara na poziv alata i ispisuje transkript,
količinu vraćenog zvuka, vrijeme do prvog zvuka i vrste primljenih događaja. Da bi čuo snimljeno
pitanje kao da dolazi iz mikrofona, proslijedite WAV datoteku od 24 kHz, 16-bitnu, mono, pomoću `--wav question.wav`; klijent
struji je u stvarnom vremenu, a zatim dodaje sekundu tišine kako bi otkrivanje poteza prepoznalo da ste prestali govoriti.

### Tijek događaja

Ne morate pamtiti protokol, no poznavanje redoslijeda pomaže pri otklanjanju poteškoća:

| Korak | Događaj (od poslužitelja klijentu, osim ako nije drukčije navedeno) | Značenje |
|---|---|---|
| 1 | `session.created`, `session.updated` | Sesija je otvorena s postavkama vašeg agenta |
| 2 | `response.created`, zatim `response.output_audio.delta` i `response.output_audio_transcript.*` | Pozdrav se reproducira |
| 3 | `conversation.item.create` i `response.create` (klijent poslužitelju) | Šaljete tekstualni potez. Sa zvukom umjesto toga šaljete `input_audio_buffer.append` umjesto toga |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Otkrivanje poteza prepoznalo je da ste počeli i prestali govoriti (samo za zvuk) |
| 5 | `conversation.item.input_audio_transcription.completed` | Tekst onoga što ste izgovorili |
| 6 | `response.function_call_arguments.done` | Agent želi vaš alat. Odgovarate s `function_call_output` stavkom i `response.create` |
| 7 | `response.output_audio.delta` (više), `response.output_audio_transcript.done` | Izgovoreni odgovor u kratkim odsječcima koji se reproduciraju po pristizanju |
| 8 | `response.done` | Potez je završio. `status` je `completed`, ili navodi razlog zbog kojeg ne završava |

Sve je JSON tekst na jednom WebSocketu; audio je base64 unutar `delta`. U pregledniku biste koristili
iste događaje, zbog čega ih SDK izlaže kao tipizirane objekte.

## 6. Neobavezno: upotrijebite mikrofon

`voice_mic.py` šalje zvuk s vašeg mikrofona agentu i reproducira odgovor, uz mogućnost prekidanja (kad počnete govoriti,
audio u redu čekanja odbacuje se). Upotrijebite slušalice kako agent ne bi čuo sam sebe.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ovaj korak je **neobavezan i nije provjeren** u ovom tečaju: testno računalo nije imalo audiohardver. Ako
> ne radi ispravno, testirajte istog agenta u igralištu portala Foundry (**Izradi > agente >** svog agenta **> Otvori
> u igralištu**) kako biste utvrdili je li problem u klijentu ili agentu.

## 7. Latencija, trošak, regije i sigurnost

- **Latencija.** Za prirodan razgovor prvi zvuk mora stići znatno prije isteka jedne sekunde. Klijent ispisuje
  *vrijeme do prvog zvuka*. Pozivi alata povećavaju to vrijeme, stoga neka alati budu brzi, a za spore upotrijebite privremeni odgovor (kratko
  „samo trenutak”) za one koji dugo traju. Kaskadna arhitektura dodaje jedan korak za svaku fazu.
- **Trošak.** Naknade se obračunavaju prema audio-tokenima i govornim uslugama, pa se naplaćuje i duga sesija bez zvuka. Zatvorite sesije koje vam više ne trebaju. Događaj
  košta. Zatvorite sesije koje vam više ne trebaju. Događaj `response.done` može sadržavati procijenjeni trošak koji
  klijent ispisuje. Smatrajte ga procjenom, a ne računom.
- **Regije i modeli.** Dostupnost ovisi o regiji projekta, modelu, glasu i pretplati.
  Provjerite stranicu **Modeli** na portalu, a ne samo ovu lekciju.
- **Sigurnost.** Nikad ne stavljajte ključeve ni tokene na web-stranicu ili u mobilnu aplikaciju. Python klijent prijavljuje se pomoću
  vašeg identiteta Microsoft Entra ID. Aplikacija u pregledniku trebala bi dohvatiti kratkotrajnu vjerodajnicu od **vlastitog
  pozadinskog sustava**, koji sadrži identitet i ulogu Foundry User. Nemojte zapisivati cijeli audio ni transkripte:
  glas može identificirati osobu, zbog čega `.gitignore` isključuje `*.wav`.
- **Zaštitne mjere.** U uputama navedite da agent ne smije tražiti lozinke ni tokene, kao što je navedeno u uputama ove
  lekcije, i dodajte pravila sigurnosti sadržaja kao u [Lekciji 5](../lesson-5-hosted-agents-production/README.md).

## 8. Čišćenje

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Dodajte `--force` jer se agent s aktivnim ili nedavnim sesijama inače neće izbrisati. Izbrišite lokalne
`reply.wav` datoteke. Ako `azd` ste za sebe izradili namjenski projekt, `azd down` uklanja **cijelu grupu
resursa**: nemojte ga nikad pokretati za projekt koji dijelite s drugima.

## Otklanjanje poteškoća

| Simptom | Uzrok | Rješenje |
|---|---|---|
| `azd ai agent invoke` navodi da ne može pokrenuti glasovni razgovor | Glasovni agenti nisu tekstualni agenti | Upotrijebite `voice_client.py` ili igralište |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Nedostaje varijabla | Postavite je na krajnju točku projekta (s pomoću `/api/projects/<project>`) |
| `Could not get an access token` | Niste prijavljeni | Pokrenite `az login` |
| `403` ili se pri povezivanju pojavljuje pogreška dopuštenja | Nedostaje uloga | Zatražite **Foundry User** za projekt |
| Model ili glas odbijeni su prilikom implementacije | Nije dostupno u vašoj regiji | Na portalu odaberite drugi model ili glas na stranici **Modeli** ili drugu regiju |
| `needs 24 kHz, 16-bit, mono PCM` | Pogrešan WAV format | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent završava bez zvuka | Uklonjen je modalitet audioizlaza | Ostavite `outputModalities` kao zadani ili ga uključite `audio` |
| Nema transkripta onoga što ste rekli | Transkripcija je onemogućena | Postavite `audio.input.transcription.model` na `azure-speech` |
| Agent stalno odgovara sam sebi | Zvučnici šalju zvuk u mikrofon | Nosite slušalice |
| `Timed out waiting for the agent` | Spor alat ili ograničen kapacitet | Povećajte `--timeout`, provjerite alat |

## Što je provjereno

Provjereno uživo, uz `azure-ai-projects` verziju 2.11.0 i upravljani model `gpt-realtime-2.1` (nije bio potreban model
koji ste sami implementirali):

- **`azd ai agent init`** s pomoću `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  izradio je ovdje upotrijebljeni oblik manifesta (`modelType: managed`, `model.id`, na najvišoj razini `voice`). Zapisuje
  stvarnu krajnju točku vašeg projekta u generiranu `azure.yaml`, stoga nemojte predati tu datoteku u repozitorij.
- **`azd deploy`** prihvatio je manifest i dosegnuo „Implementacija glasovnog agenta”, no na testnom računalu
  tri je puta zakazao uz pogrešku `AzureDeveloperCLICredential: exit status 1`: spori `az` zahtjev za tokenom premašio je
  kratko vremensko ograničenje za prijavu u azd. Umjesto toga izradili smo istu verziju agenta pomoću Python SDK-a
  (`agents.create_version` s istim modelom, uputama, pozdravom i alatom). Ako se pojavi ta pogreška,
  zagrijte se pomoću `az account get-access-token`, a zatim pokušajte ponovno. Ovaj tečaj nije potvrdio uspješnu implementaciju pomoću azd-a.
- **`--text "What should I do on day two?"`**: pozdrav je stigao kao audio (nakon otprilike 9 s), agent je pozvao
  `get_onboarding_checklist` s pomoću `{"day": 2}`, pročitao tri stavke i strujanjem poslao oko 14 s zvuka
  s transkriptom. Vrijeme do prvog zvuka iznosilo je 0,78 s, uključujući poziv alata. Oko 120 događaja, uglavnom
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` i `response.output_item.added`. Usluga je prijavila oko
  0,013 USD za taj potez (procjena).
- **`--wav`** uz datoteku mono formata 24 kHz koja se strujala u stvarnom vremenu: agent je odgovorio i pozvao alat
  (prvi zvuk stigao je nakon 1,5 s), no klijent je ispisao `Heard: (nothing)`, pa se u
  tom pokretanju nije vratio transkript ulaznog zvuka. Smatrajte transkript vlastitog govora nepotvrđenim.
- Čišćenje: agent je izbrisan uz opciju force, a naknadni popis nije prikazao nijednog preostalog agenta.

## Izvori

- [Kratki vodič: izrada agenta s glasovnim upitima](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfiguriranje glasovnog agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti u Microsoft Foundryju (glasovni agenti, općenito dostupne i pretpregledne značajke)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementacija hostanog glasovnog agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Cijene glasovnih agenata](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podržane regije i ograničenja](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Sljedeći koraci

- Povratak na [Lekciju 2: izrada agenata](../lesson-2-agent-development/README.md).
- Sljedeće, [Lekcija 12: nadzor agenata u produkciji](../lesson-12-production-monitoring/README.md). Glasovni
  grafikoni, primjerice latencija povezivanja, zahtijevaju Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->