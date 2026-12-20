# Lekcija 11: Dajte svojemu agentu glas z glasovnimi agenti Foundry

> **Stanje (preverjeno glede na Microsoft Learn 10. decembra 2026).** Microsoft Foundry **glasovni agenti so
> splošno dostopni (GA)**. nekaj povezanih funkcij je še vedno v **predogledu**: glasovni agenti GPT-Live
> (`sub_protocol: live`), `microsoft-realtime-flash-1` model, povezave SIP, telefonske kampanje,
> dostava po klicu, vgrajeni podrejeni agenti in WebRTC. Ta lekcija uporablja samo splošno dostopno možnost, vsaka funkcija v
> predogledu pa je označena. *Predogled* pomeni, da ni pogodbe o ravni storitve, da se funkcije lahko spremenijo in da Microsoft
> ne priporoča uporabe v produkciji.

> **Kaj je preverjeno.** Izvedeno v živo 10. decembra 2026 v začasnem projektu Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), ustvarjanje upravljanega
> glasovnega agenta in `voice_client.py` z `--text` ter `--wav` (pozdravom, klicem orodja, prepisom in zvokom
> nazaj). **Ni bilo izvedeno:** `azd deploy` do konca (oglejte si zadnji razdelek), odjemalec z mikrofonom, pot z gostovanim ovojem in igrišče. Testi brez povezave se izvajajo v CI brez računa Azure.
> v CI brez računa Azure.

V [lekciji 2](../lesson-2-agent-development/README.md) ste ustvarili besedilne agente. Številni resnični uporabniki ne
želijo tipkati: želijo govoriti prostoročno in slišati odgovor v manj kot sekundi. Glasovni **agent**
naredi prav to. V tej lekciji ga ustvarite z enim samim `azd` ukazom, ga uvedete in se z njim pogovarjate
iz Pythona **brez mikrofona**.

## Kaj se boste naučili

- V čem se glasovni agent razlikuje od besedilnih agentov, ki ste jih ustvarili prej.
- Dva načina zagona: **upravljani** (Foundry gosti vse) ali **gostovani ovoj** (vaša koda
  ustvarja odgovore).
- Kaj počnejo nastavitve modela v realnem času, glasu, zaznavanja potez in prepisovanja.
- Kako se odjemalec poveže prek WebSocketa in v kakšnem vrstnem redu se dogodki pojavijo med pogovorom.
- Kako testirati z vnesenim besedilom ali posneto zvočno datoteko in (po želji) z mikrofonom.
- Osnove zakasnitve, stroškov, regij in varnosti.

## Predpogoji

1. [Lekcija 2](../lesson-2-agent-development/README.md) (poznate pomen agenta, navodil in orodja).
2. Projekt Microsoft Foundry v regiji, kjer so na voljo glasovni agenti (oglejte si
   [podprte regije](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   in stran **Modeli** svojega projekta).
3. Vloga **Uporabnik Foundry** v projektu (omogoča ustvarjanje agentov in klicanje z njimi).
4. Prijava v Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ali novejši** z razširitvijo
   `azure.ai.agents` razširitvijo **1.0.0 ali novejša** (lekcija je bila izvedena z azd 1.40.2 in razširitvijo 1.3.1), ter
   **Python 3.12 ali novejši**.
5. **Opomba o stroških.** Glasovni agenti zaračunavajo vhodne in izhodne žetone modela v realnem času (zvočne žetone), prepoznavanje govora
   za prepis ter vse telefonske ali avatarne funkcije, ki jih dodate. Kratek testni pogovor
   stane nekaj centov; odprta seja pa ne. Glejte
   [Cenik glasovnih agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Nastavite Python iz mape lekcije:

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

## 1. Glasovni agent ali besedilni agent?

Glasovni **agent** je agent Foundry, katerega izvajalno okolje je seja **govora v govor** namesto zahteve in odgovora. Zvok teče v obe smeri prek ene odprte povezave. Foundry izvaja
sejo prek
storitve **Voice Live**, ki obravnava prepoznavanje govora, **izmenjavo potez** (—ve,
kdaj ste nehali govoriti), model in sintezo govora.

| | Besedilni agent (Lekcija 2) | Glasovni agent |
|---|---|---|
| Vhod in izhod | Besedilo, ena zahteva in en odgovor | Pretočni zvok v obe smeri (deluje tudi besedilo) |
| Povezava | HTTPS (Responses API) | En WebSocket za vsak pogovor |
| Kdo odloči, kdaj se poteza konča | Vi (pošljete sporočilo) | Storitev (zaznavanje potez) |
| Ali lahko uporabnik prekine? | Ne | Da (prekinitev govora) |
| Preizkus z `azd ai agent invoke` | Da | **Ne.** To ni glasovni odjemalec. Uporabite igrišče ali odjemalca Voice Live, kot je ta v lekciji |
| Način interakcije | Spremenljiv | **Določen ob ustvarjanju.** Če ga želite spremeniti, ustvarite drugega agenta |

Obstajata dve **arhitekturi** . Storitev izbere eno glede na model, ki ga izberete:

| Arhitektura | Potek | Izberite jo, kadar |
|---|---|---|
| **Naravni govor v govor** (model v realnem času) | zvok vhod, model, zvok izhod | Želite čim bolj naraven pogovor z najmanjšo zakasnitvijo. Ta lekcija uporablja to možnost |
| **Kaskadna** | prepoznavanje govora, besedilni model, sinteza govora | Potrebujete besedilni model in popoln nadzor nad prepisovanjem ali glasovi Azure ter sprejmete večjo zakasnitev |

## 2. Upravljani agent ali gostovani ovoj?

| Možnost | Kje se izvaja vaša logika | Stanje | Uporabite jo, kadar |
|---|---|---|---|
| **Upravljani glasovni agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Brez kode, brez vsebnika, **brez lastne uvedbe modela** | GA | Zadoščajo navodila in orodja. **Ta lekcija** |
| Upravljani glasovni agent z vašim modelom (`modelType: self_deployed`) | Foundry na uvedbi, ki ste jo ustvarili | GA | Uporabiti morate svojo uvedbo (kvota, skladnost, kaskadni besedilni model) |
| **Gostovani glasovni ovoj** (`conversationEngine: { type: hosted_agent }`) | Vaš gostovani agent ([Lekcija 4](../lesson-4-agentdeployment/README.md)) ustvarja besedilo odgovora; glasovni ovoj doda govor | Preverite članek Learn: nekateri njegovi deli so označeni kot predogled | Vaša logika potrebuje prilagojeno kodo, na primer ogrodje ali dostop do zasebnih podatkov |

Obe upravljani možnosti ponujata enako izkušnjo odjemalca. Gostovani ovoj združuje dve storitvi v eno
`azure.yaml` (gostovani cilj in glasovni ovoj, ki kaže nanj z `conversationEngine`). Ta lekcija
ga ne uvede; začnite z
[vodnikom Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Nastavitve, ki oblikujejo pogovor

| Nastavitev | Kaj počne | V tej lekciji |
|---|---|---|
| **Model** (`model.id`) | Govorni model v realnem času. Z `modelType: managed`, ga **storitev** gosti | `gpt-realtime-2.1` |
| **Glas** (`voice`, ali `audio.output.voice`) | Kako zveni agent. Standardni glasovi Azure, kot je `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Zaznavanje potez** (`audio.input.turnDetection`) | Kdaj je klicatelj končal govor. Privzeto je vklopljeno. Vrste vključujejo `server_vad` (zaznavanje na podlagi tišine), `semantic_vad` in semantične vrste Azure | Privzeto |
| **Prepisovanje** (`audio.input.transcription`) | Besedilo tega, kar je povedal klicatelj, za dnevnike in prikaz. Ime modela *ime* na primer `azure-speech`, ne uvedba | Privzeto |
| **Pozdrav** (`greeting`) | Kaj agent pove ob začetku seje | Predloga |
| **Navodila** | Pozivi za glas naj bodo kratki: osebnost, okolje (»med klicem«), ton, cilj, omejitve | Oglejte si `azure.yaml` |
| **Orodja** (`tools`) | Funkcije, ki jih agent lahko pokliče. Vaš odjemalec izvede `function` orodje in vrne rezultat | `get_onboarding_checklist` |
| **Zvočni format** | Privzeto 24 kHz, 16-bitni mono PCM | Enako |

Odprite `azure.yaml` v tej mapi. Vse zgoraj navedene nastavitve so v enem servisnem bloku, brez kode.
Learn navaja celoten seznam naprednih polj
[Konfiguracija glasovnega agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Model izberite ob odprtem urniku umika.** Umik modelov v realnem času poteka po objavljenem
> urniku. Learn je 10. decembra 2026 navajal, da bo `gpt-realtime` (2025-08-28) umik izveden 2. marca 2027 (nadomestni model
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. junija 2027 (nadomestni model `gpt-realtime-2.1-mini`) in
> `gpt-live-1` 10. septembra 2027 (nadomestni model `gpt-live-1.1`). Pomoč `azd` še vedno prikazuje
> `gpt-realtime` kot privzeti model, zato ta lekcija nastavi `gpt-realtime-2.1` izrecno. Preden začnete, preverite
> [urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> . Pravilnik tečaja o `gpt-5.1` za besedilne agente ne velja za modele v realnem času. Gre za
> ločene družine modelov z lastnimi datumi.

## 4. Ustvarjanje in uvedba glasovnega agenta

`azd ai agent init --kind prompt-voice` ustvari manifest namesto vas. To skladišče že vsebuje
rezultat z navodili, pozdravom in orodjem agenta Dev Buddy, zato lahko preskočite `init` in uporabite `azure.yaml` takšnega, kot je.
Če želite videti, kaj ustvari `init` , ga zaženite v prazni začasni mapi:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Ukaz zapiše `kind: prompt-voice`, `modelType: managed`, `model.id` in `voice`. Zastavica `--voice`
je namenjena samo **novim** glasovnim agentom: če želite pozneje spremeniti glas, uredite `azure.yaml`. Upoštevajte, da `init` ukaz za obstoječi
projekt zapiše tudi končno točko projekta v `azure.yaml`. Te datoteke ne objavite, če vsebuje vašo pravo
končno točko.

Za uvedbo agenta iz te lekcije kopirajte `azure.yaml` v prazno mapo in nato zaženite `azd ai agent init`
ter izberite projekt ali določite projekt, ki ga že imate. Spodnji koraki predpostavljajo, da ste v
mapi, katere `azure.yaml` določa `dev-onboarding-voice` storitev in okolje azd:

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

`azd provision` je potrebno samo, če projekt še ne obstaja; če uporabite obstoječi projekt,
to preskočite. V izhodu s končno točko poiščite `endpoints.voice` ki se konča z `/endpoint/protocols/voice?api-version=v1`.
. To je naslov WebSocketa za glasovni protokol.

## 5. Povezava iz Pythona brez mikrofona

`voice_client.py` odpre WebSocket Voice Live do vašega agenta z uporabo SDK-ja Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) in lastne prijave
(`DefaultAzureCredential`). Potrebujeta samo končno točko projekta in ime agenta:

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

Odjemalec izpiše pozdrav, pošlje vaše vprašanje, lokalno obdela vsak klic orodja ter izpiše prepis,
količino prejetega zvoka, čas do prvega zvoka in vrste prejetih dogodkov. Če želite, da posluša posneto
vprašanje, kot da bi prišlo iz mikrofona, podajte datoteko WAV s 24 kHz, 16 biti in enim kanalom z možnostjo `--wav question.wav`; odjemalec
jo pretaka v realnem času, nato pa doda sekundo tišine, da zaznavanje potez zazna konec govora.

### Potek dogodkov

Protokola si vam ni treba zapomniti, vendar vam poznavanje vrstnega reda pomaga pri odpravljanju napak:

| Korak | Dogodek (strežnik odjemalcu, če ni navedeno drugače) | Pomen |
|---|---|---|
| 1 | `session.created`, `session.updated` | Seja se je odprla z nastavitvami vašega agenta |
| 2 | `response.created`, nato `response.output_audio.delta` in `response.output_audio_transcript.*` | Predvaja se pozdrav |
| 3 | `conversation.item.create` in `response.create` (odjemalec strežniku) | Pošljete potezo z besedilom. Pri zvoku namesto tega pošljete `input_audio_buffer.append` namesto tega |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Zaznavanje potez je zaznalo začetek in konec vašega govora (samo zvok) |
| 5 | `conversation.item.input_audio_transcription.completed` | Besedilo tega, kar ste povedali |
| 6 | `response.function_call_arguments.done` | Agent želi uporabiti vaše orodje. Odgovorite z elementom `function_call_output` in `response.create` |
| 7 | `response.output_audio.delta` (več), `response.output_audio_transcript.done` | Izgovorjeni odgovor v kratkih delih, ki jih predvajate ob prejemu |
| 8 | `response.done` | Poteza se je končala. `status` je `completed`ali navede razlog |

Vse je besedilo JSON prek ene povezave WebSocket; zvok je kodiran v base64 znotraj `delta`. V brskalniku bi uporabili
iste dogodke, zato jih SDK izpostavlja kot tipizirane objekte.

## 6. Izbirno: uporabite mikrofon

`voice_mic.py` pretaka zvok iz vašega mikrofona agentu in predvaja odgovor, pri čemer omogoča prekinitev (ko spregovorite,
zvok v čakalni vrsti se zavrže). Uporabite slušalke, da agent ne bo slišal samega sebe.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ta korak je **izbiren in v tem tečaju ni preverjen** : testni računalnik ni imel zvočne opreme. Če
> ne deluje pravilno, preizkusite istega agenta v peskovniku portala Foundry (**Ustvari > agente >** svojega agenta **> Odpri
> v peskovniku**) da ločite težavo v odjemalcu od težave v agentu.

## 7. Zakasnitev, stroški, regije in varnost

- **Zakasnitev.** Za naraven pogovor mora prvi zvok prispeti precej prej kot v eni sekundi. Odjemalec izpiše
  *čas do prvega zvoka*. Klici orodij ta čas podaljšajo, zato poskrbite, da bodo orodja hitra, in za počasna uporabite vmesni odgovor (kratek
  »samo trenutek«) . Večstopenjska arhitektura doda skok za vsako stopnjo.
- **Stroški.** Stroški so odvisni od zvočnih žetonov in govornih storitev, zato tudi dolga seja brez zvoka še vedno
  stane. Zaprite seje, ki jih ne potrebujete več. Dogodek `response.done` lahko vključuje oceno stroškov, ki jo
  izpiše odjemalec. Obravnavajte jo kot oceno, ne kot račun.
- **Regije in modeli.** Razpoložljivost je odvisna od regije projekta, modela, glasu in naročnine.
  Preverite stran **Modeli** na portalu, ne samo te lekcije.
- **Varnost.** Nikoli ne vstavljajte ključev ali žetonov v spletno stran ali mobilno aplikacijo. Odjemalec Python se prijavi z
  vašo identiteto Microsoft Entra ID. Brskalniška aplikacija naj pridobi kratkoživo poverilnico od **lastnega
  zaledja**, ki hrani identiteto in vlogo Foundry User. Ne beležite celotnega zvoka ali prepisov: glas
  lahko razkrije identiteto osebe, zato `.gitignore` izključuje `*.wav`.
- **Varnostne omejitve.** V navodilih povejte, da agent ne sme zahtevati gesel ali žetonov, kot to počnejo navodila v
  tej lekciji, in dodajte pravilnik o varnosti vsebine, kot v [lekciji 5](../lesson-5-hosted-agents-production/README.md).

## 8. Čiščenje

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Dodajte `--force` sicer se agent z aktivnimi ali nedavnimi sejami ne bo izbrisal. Izbrišite lokalne
`reply.wav` datoteke. Če `azd` ste zase ustvarili namenski projekt, `azd down` izbriše celoten **vir
skupine**: nikoli ga ne zaženite v projektu, ki si ga delite z drugimi.

## Odpravljanje težav

| Simptom | Vzrok | Rešitev |
|---|---|---|
| `azd ai agent invoke` sporoča, da ne more začeti glasovnega pogovora | Glasovni agenti niso besedilni agenti | Uporabite `voice_client.py` ali peskovnik |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Spremenljivka manjka | Nastavite jo na končno točko projekta (z `/api/projects/<project>`) |
| `Could not get an access token` | Niste prijavljeni | Zaženite `az login` |
| `403` ali pa pri vzpostavljanju povezave pride do napake zaradi dovoljenj | Manjka vloga | Zahtevajte vlogo **Foundry User** v projektu |
| Model ali glas je ob uvedbi zavrnjen | V vaši regiji ni na voljo | Na portalu na strani **Modeli** izberite drug model ali glas oziroma drugo regijo |
| `needs 24 kHz, 16-bit, mono PCM` | Napačen format WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent konča brez zvoka | Odstranjena je modalnost zvočnega izhoda | Ohranite `outputModalities` kot privzeto ali vključite `audio` |
| Ni prepisa tega, kar ste povedali | Prepisovanje je onemogočeno | Nastavite `audio.input.transcription.model` na `azure-speech` |
| Agent nenehno odgovarja sam sebi | Govorec govori v mikrofon | Uporabite slušalke |
| `Timed out waiting for the agent` | Počasno orodje ali pomanjkljiva zmogljivost | Povečajte `--timeout`, preverite orodje |

## Kaj je bilo preverjeno

Preverjeno v živo z `azure-ai-projects` različico 2.11.0 in upravljanim modelom `gpt-realtime-2.1` (modela
uvedba lastnega ni bila potrebna):

- **`azd ai agent init`** z `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  je ustvaril obliko manifesta, uporabljeno tukaj (`modelType: managed`, `model.id`, na najvišji ravni `voice`)Zapiše
  dejansko končno točko vašega projekta v ustvarjeno datoteko `azure.yaml`, zato te datoteke ne vključite v sistem za nadzor različic.
- **`azd deploy`** je sprejel manifest in dosegel stanje »Deploying voice agent«, vendar je na testnem računalniku
  trikrat spodletelo z napako `AzureDeveloperCLICredential: exit status 1`: počasna `az` zahteva za žeton je presegla
  kratek azd-jev časovni limit za prijavo. Namesto tega smo isto različico agenta ustvarili s Python SDK-jem
  (`agents.create_version` z istim modelom, navodili, pozdravom in orodjem). Če se prikaže ta napaka,
  najprej zaženite `az account get-access-token`, nato poskusite znova. Ta tečaj ni potrdil uspešne uvedbe z azd.
- **`--text "What should I do on day two?"`**: pozdrav je prispel kot zvok (po približno 9 s), agent je poklical
  `get_onboarding_checklist` z `{"day": 2}`, prebral vse tri elemente in pretakal približno 14 s zvoka
  s prepisom. Čas do prvega zvoka je bil 0,78 s, vključno s klicem orodja. Približno 120 dogodkov, večinoma
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` in `response.output_item.added`. Storitev je poročala o približno
  0,013 USD za izmenjavo (ocena).
- **`--wav`** z mono datoteko s frekvenco 24 kHz, ki se je pretakala v realnem času: agent je odgovoril in poklical orodje
  (prvi zvok po 1,5 s), vendar je odjemalec izpisal `Heard: (nothing)`, zato se prepis vhodnega zvoka v
  tem poskusu ni vrnil. Prepis vašega govora obravnavajte kot nepotrjen.
- Čiščenje: agent je bil izbrisan z možnostjo force, poznejši seznam pa ni pokazal nobenega preostalega agenta.

## Viri

- [Hitri začetek: ustvarjanje agenta z glasovnimi pozivi](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfiguracija glasovnega agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti v Microsoft Foundry (glasovni agenti, splošna razpoložljivost in funkcije v predogledu)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Uvedba gostovanega glasovnega agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Cenik glasovnih agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podprte regije in omejitve](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Časovnica upokojitve modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Naslednji koraki

- Nazaj na [Lekcija 2: ustvarjanje agentov](../lesson-2-agent-development/README.md).
- Nato [Lekcija 12: spremljanje agentov v produkciji](../lesson-12-production-monitoring/README.md). Glasovne
  grafikone, kot je zakasnitev povezave, je treba spremljati v storitvi Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->