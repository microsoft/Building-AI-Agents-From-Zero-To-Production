# Lekcija 11: Opremite svojega agenta z glasom z glasovnimi agenti Foundry

> **Stanje (preverjeno glede na Microsoft Learn 10. decembra 2026).** Microsoft Foundry **glasovni agenti so
> splošno dostopni (GA)**. Nekaj povezanih funkcij je še vedno v **predogledu**: glasovni agenti GPT-Live
> (`sub_protocol: live`), model `microsoft-realtime-flash-1` , povezave SIP, telefonske kampanje,
> dostava po klicu, vgrajeni podagenti in WebRTC. Ta lekcija uporablja samo splošno dostopno pot in označuje vsako
> funkcijo v predogledu. *Predogled* pomeni, da ni pogodbe o ravni storitve, funkcije se lahko spremenijo in Microsoft
> odsvetuje uporabo v produkciji.

> **Kaj je preverjeno.** Izvedeno v živo 10. decembra 2026 v začasnem projektu Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), ustvarjanje upravljanega
> glasovnega agenta in `voice_client.py` z `--text` ter `--wav` (pozdravom, klicem orodja, prepisom in zvokom
> nazaj). **Ni izvedeno:** `azd deploy` do konca (glejte zadnji razdelek), mikrofonskega odjemalca,
> poti gostujočega ovoja in igrišča. Preizkusi brez povezave se izvajajo v CI brez računa Azure.

V [Lekciji 2](../lesson-2-agent-development/README.md) ste izdelovali besedilne agente. Mnogi resnični uporabniki ne
želijo tipkati: želijo govoriti prostoročno in slišati odgovor v manj kot sekundi. Glasovni agent **glasovni agent**
naredi prav to. V tej lekciji ga ustvarite z enim samim `azd` ukazom, ga uvedete in se z njim pogovarjate iz Pythona
. **brez mikrofona**.

## Kaj se boste naučili

- Kako se glasovni agent razlikuje od besedilnih agentov, ki ste jih ustvarili prej.
- Dva načina za zagon: **upravljani** (Foundry gosti vse) ali **gostujoči ovoj** (vaša koda
  ustvarja odgovore).
- Kaj počnejo nastavitve modela v realnem času, glasu, zaznavanja potez in prepisovanja.
- Kako se odjemalec poveže prek WebSocket in kakšen je vrstni red dogodkov v pogovoru.
- Kako preizkusiti z vnesenim besedilom ali posneto zvočno datoteko ter (po želji) z mikrofonom.
- Osnove zakasnitve, stroškov, regije in varnosti.

## Predpogoji

1. [Lekcija 2](../lesson-2-agent-development/README.md) (poznate pojme agenta, navodil in orodja).
2. Projekt Microsoft Foundry v regiji, kjer so na voljo glasovni agenti (glejte
   [podprte regije](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   in stran **Modeli** vašega projekta).
3. Vloga **uporabnika Foundry** v projektu (omogoča ustvarjanje in klicanje agentov).
4. Prijavljena seja Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 ali novejši** z razširitvijo
   `azure.ai.agents` razširitev **1.0.0 ali novejša** (lekcija je bila izvedena z azd 1.40.2 in razširitvijo 1.3.1), ter
   **Python 3.12 ali novejši**.
5. **Opomba o stroških.** Za glasovne agente se zaračunajo vhodni in izhodni žetoni modela v realnem času, (zvočni žetoni), prepoznavanje
   govora za prepis ter vse telefonske ali avatarne funkcije, ki jih dodate. Kratek testni pogovor
   stane nekaj centov; odprta seja pa ne. Glejte
   [Cenik glasovnih agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Python nastavite v mapi lekcije:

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

Glasovni agent **glasovni agent** je agent Foundry, katerega izvajalno okolje je aktivna **seja govora v govor** namesto
zahteve in odgovora. Zvok se pretaka v obe smeri prek ene odprte povezave. Foundry izvaja
sejo prek **Voice Live**, storitve, ki skrbi za prepoznavanje govora, **izmenjavo potez** ((prepoznavanje,
kdaj ste nehali govoriti)), model in sintezo govora.

| | Besedilni agent (Lekcija 2) | Glasovni agent |
|---|---|---|
| Vhod in izhod | Besedilo, ena zahteva in en odgovor | Pretočni zvok v obe smeri (deluje tudi besedilo) |
| Povezava | HTTPS (API Responses) | En WebSocket za vsak pogovor |
| Kdo odloči, kdaj se poteza konča | Vi (pošljete sporočilo) | Storitev (zaznavanje potez) |
| Ali lahko uporabnik prekine? | Ne | Da (prekinitev govora) |
| Preizkus z `azd ai agent invoke` | Da | **Ne.** To ni glasovni odjemalec. Uporabite igrišče ali odjemalca Voice Live, kot je odjemalec iz te lekcije. |
| Način interakcije | Spremenljiv | **Določen ob ustvarjanju.** Za zamenjavo ustvarite drugega agenta |

Dve **arhitekturi** sta na voljo. Storitev izbere eno glede na izbrani model:

| Arhitektura | Potek | Izberite, kadar |
|---|---|---|
| **Izvorni govor-v-govor** (model v realnem času) | zvok, model, zvok | Želite najbolj naraven pogovor z najmanjšo zakasnitvijo. Uporablja ga ta lekcija |
| **Kaskadni** | prepoznavanje govora, besedilni model, sinteza govora | Potrebujete besedilni model, popoln nadzor nad prepisovanjem ali glasovi Azure in sprejemate večjo zakasnitev |

## 2. Upravljani ali gostujoči ovoj?

| Možnost | Kaj izvaja vašo logiko | Stanje | Uporabite, kadar |
|---|---|---|---|
| **Upravljani glasovni agent** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Brez kode, vsebnika **ali lastne uvedbe modela** | Splošno dostopen | Zadostujejo navodila in orodja. **Ta lekcija** |
| Upravljani glasovni agent z lastnim modelom (`modelType: self_deployed`) | Foundry, v uvedbi, ki ste jo ustvarili | Splošno dostopen | Uporabiti morate lastno uvedbo zaradi (kvote, skladnosti ali kaskadnega besedilnega modela) |
| **Gostujoči glasovni ovoj** (`conversationEngine: { type: hosted_agent }`) | Vaš gostujoči agent ([Lekcija 4](../lesson-4-agentdeployment/README.md)) ustvari besedilo odgovora; glasovni ovoj doda govor | Preverite članek Learn: nekateri njegovi deli so označeni kot predogled | Vaša logika potrebuje prilagojeno kodo, na primer ogrodje ali dostop do zasebnih podatkov |

Obe upravljani možnosti zagotavljata enako izkušnjo odjemalca. Gostujoči ovoj doda dve storitvi v enem
`azure.yaml` (gostujoči cilj in glasovni ovoj, ki kaže nanj z `conversationEngine`). Ta lekcija
ga ne uvede; začnite pri
[vodniku Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Nastavitve, ki oblikujejo pogovor

| Nastavitev | Kaj počne | V tej lekciji |
|---|---|---|
| **Model** (`model.id`) | Govorni model v realnem času. Pri `modelType: managed`, ga **storitev** gosti | `gpt-realtime-2.1` |
| **Glas** (`voice`, ali `audio.output.voice`) | Kako zveni agent. Standardni glasovi Azure, kot je `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Zaznavanje potez** (`audio.input.turnDetection`) | Kdaj je klicatelj končal govoriti. Privzeto vklopljeno. Vrste vključujejo `server_vad` (zaznavanje na podlagi tišine), `semantic_vad` in semantične vrste Azure | Privzeto |
| **Prepis** (`audio.input.transcription`) | Besedilo tega, kar je povedal klicatelj, za dnevnike in prikaz. Ime modela *modela* na primer `azure-speech`, ne pa uvedba | Privzeto |
| **Pozdrav** (`greeting`) | Kaj agent pove ob začetku seje | Predloga |
| **Navodila** | Glasovni pozivi so kratki: osebnost, okolje (»med klicem«), ton, cilj, varovalke | Glejte `azure.yaml` |
| **Orodja** (`tools`) | Funkcije, ki jih agent lahko pokliče. Vaš odjemalec izvede `function` orodje in vrne rezultat | `get_onboarding_checklist` |
| **Zvočna oblika** | Privzeto 24 kHz, 16-bitni mono PCM | Enako |

Odprite `azure.yaml` v tej mapi. Vse zgoraj, kar nastavite, je en blok storitve, brez kode.
Learn navaja celoten seznam naprednih polj
[Konfigurirajte glasovnega agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Izberite model, pri tem pa imejte odprt urnik umika iz uporabe.** Modeli v realnem času se umikajo po objavljenem
> urniku. 10. decembra 2026 je Learn navajal `gpt-realtime` (2025-08-28) da bo umaknjen 2. marca 2027 (zamenjava
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. junija 2027 (zamenjava `gpt-realtime-2.1-mini`) in
> `gpt-live-1` 10. septembra 2027 (zamenjava `gpt-live-1.1`). V `azd` pomoči je še vedno prikazan
> `gpt-realtime` kot privzeti, zato ta lekcija to izrecno nastavi `gpt-realtime-2.1` . Preverite
> [urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> preden začnete. Pravilnik tečaja za `gpt-5.1` besedilne agente ne velja za modele v realnem času. To so
> ločene družine modelov z lastnimi datumi.

## 4. Ustvarite in uvedite glasovnega agenta

`azd ai agent init --kind prompt-voice` ustvari manifest namesto vas. To skladišče že vsebuje
rezultat z navodili za Dev Buddy, pozdravom in orodjem, zato lahko preskočite `init` ta korak in uporabite `azure.yaml` takšnega, kot je.
Če želite videti, kaj `init` ustvari, ga zaženite v prazni začasni mapi:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Ukaz zapiše `kind: prompt-voice`, `modelType: managed`, `model.id` in `voice`. Zastavica `--voice`
je namenjena samo **novim** glasovnim agentom: če želite glas pozneje spremeniti, uredite `azure.yaml`. Upoštevajte, da `init` zagon v
obstoječem projektu zapiše tudi končno točko projekta v `azure.yaml`. Te datoteke ne objavite, če vsebuje vašo pravo
končno točko.

Za uvedbo agenta iz te lekcije kopirajte `azure.yaml` v prazno mapo in nato zaženite `azd ai agent init`
ter izberite svoj projekt ali pa navedite obstoječi projekt. Spodnji koraki predpostavljajo, da ste v
mapi, katere `azure.yaml` datoteka določa `dev-onboarding-voice` storitev in okolje azd:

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

`azd provision` je potrebna samo, če projekt še ne obstaja; če znova uporabite obstoječi projekt,
jo preskočite. V izhodu končne točke poiščite `endpoints.voice` tisto, ki se konča z `/endpoint/protocols/voice?api-version=v1`.
To je naslov WebSocket za glasovni protokol.

## 5. Povežite se iz Pythona brez mikrofona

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

Odjemalec izpiše pozdrav, izvede vaše vprašanje, lokalno odgovori na vsak klic orodja in izpiše prepis,
količino vrnjenega zvoka, čas do prvega zvoka in vrste prejetih dogodkov. Če želite, da sprejme posneto
vprašanje, kot da bi prišlo iz mikrofona, podajte datoteko WAV z 24 kHz, 16-bitnim mono zvokom z `--wav question.wav`; odjemalec
jo pretaka z realno hitrostjo, nato pa pošlje sekundo tišine, da zaznavanje poteze zazna, da ste nehali govoriti.

### Potek dogodkov

Protokola si ni treba zapomniti, vendar vam poznavanje vrstnega reda pomaga pri odpravljanju napak:

| Korak | Dogodek (strežnik proti odjemalcu, razen če je navedeno drugače) | Pomen |
|---|---|---|
| 1 | `session.created`, `session.updated` | Seja se je odprla z nastavitvami vašega agenta |
| 2 | `response.created`, nato `response.output_audio.delta` in `response.output_audio_transcript.*` | Predvaja se pozdrav |
| 3 | `conversation.item.create` in `response.create` (odjemalec proti strežniku) | Pošljete besedilno potezo. Z zvokom pošljete `input_audio_buffer.append` namesto tega |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Zaznavanje potez je zaznalo začetek in konec vašega govora (samo zvok) |
| 5 | `conversation.item.input_audio_transcription.completed` | Besedilo tega, kar ste povedali |
| 6 | `response.function_call_arguments.done` | Agent želi uporabiti vaše orodje. Odgovorite z elementom `function_call_output` in `response.create` |
| 7 | `response.output_audio.delta` (več), `response.output_audio_transcript.done` | Govorjeni odgovor v kratkih delih, ki jih predvajate ob prejemu |
| 8 | `response.done` | Poteza se je končala. `status` je `completed`, ali navede razlog |

Vse je besedilo JSON v enem WebSocketu; zvok je v njem kodiran kot base64 `delta`. V brskalniku bi uporabili
iste dogodke, zato jih SDK izpostavlja kot tipizirane objekte.

## 6. Izbirno: uporabite mikrofon

`voice_mic.py` pretaka zvok z vašega mikrofona agentu in predvaja odgovor, pri čemer omogoča prekinitev (ko spregovorite,
se čakajoči zvok zavrže). Uporabite slušalke, da se agent ne bo slišal.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Ta korak je **izbiren in v tem tečaju ni bil preverjen** : testni računalnik ni imel zvočne strojne opreme. Če
> ne deluje pravilno, preizkusite istega agenta v okolju za preizkušanje na portalu Foundry (**Build > Agents >** svojega agenta **> Open
> v okolju za preizkušanje**) da ugotovite, ali je težava v odjemalcu ali agentu.

## 7. Zakasnitev, stroški, regije in varnost

- **Zakasnitev.** Za naraven pogovor mora biti prvi zvok predvajan precej prej kot v eni sekundi. Odjemalec izpiše
  *čas do prvega zvoka*. Klici orodij to podaljšajo, zato poskrbite, da bodo orodja hitra, in uporabite vmesni odgovor (kratek
  »samo trenutek«) za počasne klice. Kaskadna arhitektura doda en dodaten korak za vsako stopnjo.
- **Stroški.** Stroški so odvisni od žetonov za zvok in govornih storitev, zato je tudi dolga seja brez zvoka še vedno
  plačljiva. Zaprite seje, ki jih ne potrebujete več. Dogodek `response.done` lahko vključuje oceno stroškov, ki jo
  odjemalec izpiše. Obravnavajte jo kot oceno, ne kot račun.
- **Regije in modeli.** Razpoložljivost je odvisna od regije projekta, modela, glasu in naročnine.
  Preverite stran **Models** na portalu, ne le to lekcijo.
- **Varnost.** Nikoli ne vstavljajte ključev ali žetonov v spletno stran ali mobilno aplikacijo. Odjemalec Python se vpiše z vašo identiteto
  Microsoft Entra ID. Spletna aplikacija mora pridobiti kratkotrajno poverilnico od **lastnega
  zalednega sistema**, ki hrani identiteto in vlogo Foundry User. Ne beležite celotnih zvočnih posnetkov ali prepisov:
  glas lahko razkrije identiteto osebe, zato `.gitignore` izključuje `*.wav`.
- **Varnostne omejitve.** V navodilih navedite, da agent ne sme zahtevati gesel ali žetonov, kot je to navedeno v navodilih te
  lekcije, in dodajte pravilnik o varnosti vsebine, kot v [lekciji 5](../lesson-5-hosted-agents-production/README.md).

## 8. Čiščenje

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Dodajte `--force` ker agenta sicer ne bo mogoče izbrisati, če ima aktivne ali nedavne seje. Izbrišite lokalne
`reply.wav` datoteke. Če je `azd` za vas ustvaril namenski projekt, `azd down` izbriše celotno **skupino virov
; tega nikoli ne zaženite za projekt, ki si ga delite z drugimi.**: nikoli ne zaženite tega za projekt, ki si ga delite z drugimi.

## Odpravljanje težav

| Simptom | Vzrok | Rešitev |
|---|---|---|
| `azd ai agent invoke` sporoča, da ne more začeti glasovnega pogovora | Glasovni agenti niso besedilni agenti | Uporabite `voice_client.py` ali okolje za preizkušanje |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Manjka spremenljivka | Nastavite jo na končno točko projekta (z `/api/projects/<project>`) |
| `Could not get an access token` | Niste vpisani | Zaženite `az login` |
| `403` ali pa pri povezovanju pride do napake dovoljenj | Manjka vloga | Zahtevajte vlogo **Foundry User** za projekt |
| Model ali glas je ob uvajanju zavrnjen | V vaši regiji ni na voljo | Na portalu izberite drug model ali glas na strani **Models** ali izberite drugo regijo |
| `needs 24 kHz, 16-bit, mono PCM` | Napačen format WAV | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agent zaključi brez zvoka | Odstranjena je bila modalnost zvočnega izhoda | Ohranite `outputModalities` kot privzeto ali vključite `audio` |
| Ni prepisa tega, kar ste povedali | Prepisovanje je onemogočeno | Nastavite `audio.input.transcription.model` na `azure-speech` |
| Agent si ves čas odgovarja sam | Zvočniki oddajajo zvok v mikrofon | Uporabite slušalke |
| `Timed out waiting for the agent` | Počasno orodje ali pomanjkanje zmogljivosti | Povečajte `--timeout`, preverite orodje |

## Kaj je bilo preverjeno

Preverjeno v živo z različico `azure-ai-projects` 2.11.0 in upravljanim modelom `gpt-realtime-2.1` (brez modela
lastnega uvajanja ni bilo treba izvesti):

- **`azd ai agent init`** z `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  je ustvaril obliko manifesta, uporabljeno tukaj (`modelType: managed`, `model.id`, na najvišji ravni `voice`). Vpiše
  dejansko končno točko vašega projekta v ustvarjeno datoteko `azure.yaml`, zato te datoteke ne vključite v sistem za nadzor različic.
- **`azd deploy`** je sprejel manifest in dosegel stanje »Deploying voice agent«, vendar je na testnem računalniku
  trikrat spodletel z napako `AzureDeveloperCLICredential: exit status 1`: počasna zahteva za `az` žeton je presegla
  kratek časovni limit za vpis azd. Namesto tega smo ustvarili isto različico agenta s SDK-jem Python
  (`agents.create_version` z istim modelom, navodili, pozdravom in orodjem). Če se prikaže ta napaka,
  najprej ogrejte `az account get-access-token`, nato poskusite znova. Ta tečaj ni potrdil uspešnega uvajanja z azd.
- **`--text "What should I do on day two?"`**: pozdrav je bil predvajan kot zvok (po približno 9 s), agent je poklical
  `get_onboarding_checklist` z `{"day": 2}`, prebral vse tri elemente in pretočno predvajal približno 14 s zvoka
  s prepisom. Čas do prvega zvoka je bil 0,78 s, vključno s klicem orodja. Približno 120 dogodkov, večinoma
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` in `response.output_item.added`. Storitev je poročala o približno
  0,013 USD za ta obrat (kar je ocena).
- **`--wav`** z datoteko mono 24 kHz, pretočno predvajano v realnem času: agent je odgovoril in poklical orodje
  (prvi zvok po 1,5 s), vendar je odjemalec izpisal `Heard: (nothing)`, zato se prepis vhodnega zvoka ni vrnil v
  tem zagonu. Prepis lastnega govora obravnavajte kot nepotrjen.
- Čiščenje: agent je bil izbrisan z možnostjo force, poznejši izpis pa ni pokazal nobenega preostalega agenta.

## Viri

- [Kratki uvod: ustvarjanje glasovnega agenta s pozivom](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Konfiguracija glasovnega agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agenti v Microsoft Foundry (glasovni agenti, splošna razpoložljivost in funkcije v predogledu)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Uvajanje gostovanega glasovnega agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Cene glasovnih agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Podprte regije in omejitve](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Naslednji koraki

- Nazaj na [Lekcija 2: ustvarjanje agentov](../lesson-2-agent-development/README.md).
- Nato, [Lekcija 12: spremljanje agentov v produkciji](../lesson-12-production-monitoring/README.md). Glasovni
  grafikoni, kot je zakasnitev povezave, zahtevajo Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->