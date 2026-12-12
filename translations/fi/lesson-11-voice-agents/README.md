# Oppitunti 11: Anna agentillesi ääni Foundryn ääniagenteilla

> **Tila (tarkistettu Microsoft Learnistä 10. joulukuuta 2026).** Microsoft Foundryn **ääniagentit ovat
> yleisesti saatavilla (GA)**. Jotkin niihin liittyvät osat ovat edelleen **esikatselussa**: GPT-Live-ääniagentit
> (`sub_protocol: live`), `microsoft-realtime-flash-1` -malli, SIP-sidonnat, puhelinkampanjat,
> puhelun jälkeinen toimitus, upotetut aliagentit ja WebRTC. Tässä oppitunnissa käytetään vain GA-polkuja, ja kaikki
> esikatselutoiminnot merkitään. *Esikatselu* tarkoittaa, ettei palvelutasosopimusta ole, ominaisuudet voivat muuttua, eikä Microsoft
> suosittele sitä tuotantokäyttöön.

> **Mitä on validoitu.** Suoritettu reaaliajassa 10. joulukuuta 2026 kertakäyttöistä Foundry-projektia vasten:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), hallitun
> ääniagentin luominen ja `voice_client.py` , jossa oli `--text` ja `--wav` (tervehdys, työkalukutsu, litteraatti ja ääni
> toimivat). **Ei suoritettu:** `azd deploy` loppuun (katso viimeinen osio), mikrofoniasiakasohjelma,
> isännöidyn kääreen polku ja leikkikenttä. Offline-testit suoritetaan CI:ssä ilman Azure-tiliä.

Oppitunnissa [2](../lesson-2-agent-development/README.md) loit tekstipohjaisia agentteja. Monet todelliset käyttäjät eivät
halua kirjoittaa: he haluavat puhua handsfree-tilassa ja kuulla vastauksen alle sekunnissa. **ääniagentti**
tekee juuri niin. Tässä oppitunnissa luot sellaisen yhdellä `azd` komennolla, otat sen käyttöön ja käyt
keskustelua sen kanssa Pythonista **ilman mikrofonia**.

## Mitä opit

- Miten ääniagentti eroaa aiemmin luomistasi tekstipohjaisista agenteista.
- Kaksi tapaa käyttää sitä: **hallittu** (Foundry isännöi kaiken) tai **isännöity kääre** (koodisi
  tuottaa vastaukset).
- Mitä reaaliaikaisen mallin, äänen, vuoron tunnistuksen ja litteroinnin asetukset tekevät.
- Miten asiakas yhdistää WebSocket-yhteyden kautta ja missä järjestyksessä keskustelun tapahtumat näkyvät.
- Miten testata kirjoitetulla tekstillä tai äänitallennetiedostolla sekä (halutessasi) mikrofonilla.
- Viiveen, kustannusten, alueen ja tietoturvan perusteet.

## Edellytykset

1. [Oppitunti 2](../lesson-2-agent-development/README.md) (tiedät, mitä agentti, ohjeet ja työkalu tarkoittavat).
2. Microsoft Foundry -projekti alueella, jossa ääniagentit ovat saatavilla (katso
   [tuetut alueet](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   sekä projektisi **Mallit** -sivu).
3. Foundry-käyttäjä **rooli** rooli projektissa (sen avulla voit luoda agentteja ja kutsua niitä).
4. Azure CLI:hen kirjautuneena (`az login`), **Azure Developer CLI (`azd`) 1.37.0 tai uudempi** ja
   `azure.ai.agents` laajennus **1.0.0 tai uudempi** (oppitunti suoritettiin versiolla azd 1.40.2 ja laajennuksella 1.3.1)sekä
   **Python 3.12 tai uudempi**.
5. **Kustannushuomautus.** Ääniagenttien laskutus perustuu reaaliaikaisen mallin syöte- ja tulostetokeneihin (äänitokenit), puheen
   tunnistus litteraattia varten sekä lisättyjen puhelin- tai avatar-ominaisuuksien käyttö. Lyhyt testikeskustelu
   maksaa senttejä; avoimeksi jätetty istunto ei. Katso
   [Äänipohjaisten agenttien hinnoittelu](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Määritä Python oppitunnin kansiosta:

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

## 1. Ääniagentti vai tekstipohjainen agentti?

A **ääniagentti** on Foundry-agentti, jonka suorituksenaikainen ympäristö on reaaliaikainen **puheesta puheeksi** istunto eikä
pyyntö ja vastaus. Ääni virtaa molempiin suuntiin yhden avoimen yhteyden kautta. Foundry suorittaa
istunnon **Voice Liven**, kautta. Se on palvelu, joka hoitaa puheentunnistuksen, **vuorottelun** (eli sen tietämisen,
milloin lopetat puhumisen), mallin ja puhesynteesin.

| | Tekstiagentti (Oppitunti 2) | Ääniagentti |
|---|---|---|
| Syöte ja tuloste | Tekstiä, yksi pyyntö ja yksi vastaus | Äänen suoratoisto molempiin suuntiin (myös teksti toimii) |
| Yhteys | HTTPS (Responses API) | Yksi WebSocket keskustelua kohden |
| Kuka päättää vuoron päättymisestä | Sinä (lähetät viestin) | Palvelu (vuorontunnistus) |
| Voiko käyttäjä keskeyttää? | Ei | Kyllä (päällepuhuminen) |
| Testaus `azd ai agent invoke` | Kyllä | **Ei.** Se ei ole ääniasiakasohjelma. Käytä leikkikenttää tai Voice Live -asiakasohjelmaa, kuten tämän oppitunnin |
| Vuorovaikutustila | Muutettavissa | **Kiinteä luontihetkellä.** Vaihtaaksesi luo toinen agentti |

Kaksi **arkkitehtuuria** on olemassa. Palvelu valitsee niistä käyttämäsi mallin perusteella:

| Arkkitehtuuri | Kulku | Valitse tämä, kun |
|---|---|---|
| **Natiivi puheesta puheeksi** (reaaliaikainen malli) | ääni sisään, malli, ääni ulos | Haluat luonnollisimman ja pienimmän viiveen keskustelun. Tässä oppitunnissa käytetään tätä |
| **Ketjutettu** | puheentunnistus, tekstimalli, puhesynteesi | Tarvitset tekstimallin ja täyden hallinnan litteroinnista tai Azure-äänistä ja hyväksyt suuremman viiveen |

## 2. Hallittu agentti vai isännöity kääre?

| Vaihtoehto | Missä logiikkasi suoritetaan | Tila | Käytä, kun |
|---|---|---|---|
| **Hallittu ääniagentti** (`kind: prompt-voice`, `modelType: managed`) | Foundryssa. Ei koodia eikä säilöä, **eikä omaa mallin käyttöönottoa** | GA | Ohjeet ja työkalut riittävät. **Tämä oppitunti** |
| Hallittu ääniagentti omalla mallillasi (`modelType: self_deployed`) | Foundryssa luomassasi käyttöönotossa | GA | Sinun on käytettävä omaa käyttöönottoasi (kiintiö, vaatimustenmukaisuus tai ketjutettu tekstimalli) |
| **Isännöity äänenkääre** (`conversationEngine: { type: hosted_agent }`) | Isännöity agenttisi ([Oppitunti 4](../lesson-4-agentdeployment/README.md)) tuottaa vastaustekstin; äänenkääre lisää puheen | Tarkista Learn-artikkeli: osa siitä on merkitty esikatseluksi | Logiikkasi tarvitsee mukautettua koodia, kuten kehystä tai yksityisten tietojen käyttöä |

Molemmat hallitut vaihtoehdot tarjoavat saman asiakaskokemuksen. Isännöity kääre lisää kaksi palvelua yhteen
`azure.yaml` (isännöidyn kohteen ja siihen osoittavan äänenkääreen, jossa käytetään `conversationEngine`). Tässä oppitunnissa
sitä ei oteta käyttöön; aloita
[Learn-oppaasta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Keskustelua muokkaavat asetukset

| Asetus | Mitä se tekee | Tässä oppitunnissa |
|---|---|---|
| **Malli** (`model.id`) | Reaaliaikainen puhemalli. Kun käytetään `modelType: managed`, **palvelu** isännöi sitä | `gpt-realtime-2.1` |
| **Ääni** (`voice`tai `audio.output.voice`) | Miltä agentti kuulostaa. Azure-standardäänet, kuten `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Vuorontunnistus** (`audio.input.turnDetection`) | Milloin soittaja on lopettanut puhumisen. Käytössä oletusarvoisesti. Tyyppeihin kuuluvat `server_vad` (hiljaisuuteen perustuva), `semantic_vad` ja Azure-semanttiset tyypit | Oletus |
| **Litterointi** (`audio.input.transcription`) | Soittajan puheen teksti lokeja ja näyttöä varten. Mallin *nimi* kuten `azure-speech`, ei käyttöönotto | Oletus |
| **Tervehdys** (`greeting`) | Mitä agentti sanoo istunnon alkaessa | Mallipohja |
| **Ohjeet** | Äänikehotteet ovat lyhyitä: persoonallisuus, ympäristö (”puhelussa”), sävy, tavoite, suojakaiteet | Katso `azure.yaml` |
| **Työkalut** (`tools`) | Funktiot, joita agentti voi kutsua. Asiakasohjelmasi suorittaa `function` työkalun ja palauttaa tuloksen | `get_onboarding_checklist` |
| **Äänimuoto** | Oletuksena 24 kHz, 16-bittinen mono PCM | Sama |

Avaa `azure.yaml` tässä kansiossa. Kaikki yllä määrittämäsi sisältyy yhteen palvelulohkoon ilman koodia.
Learnissa on täydellinen luettelo lisäkentistä
[Ääniagentin määrittäminen](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Valitse malli, kun elinkaaren päättymisaikataulu on avoinna.** Reaaliaikaisten mallien käytöstä poistamiselle on julkaistu
> aikataulu. Learnissä ilmoitettiin 10. joulukuuta 2026, että `gpt-realtime` (2025-08-28) poistuu käytöstä 2. maaliskuuta 2027 (korvaava malli
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. kesäkuuta 2027 (korvaava malli `gpt-realtime-2.1-mini`) ja
> `gpt-live-1` 10. syyskuuta 2027 (korvaava malli `gpt-live-1.1`). `azd` ohjeessa näkyy edelleen
> `gpt-realtime` oletuksena, joten tässä oppitunnissa määritetään `gpt-realtime-2.1` nimenomaisesti. Tarkista
> [mallien käytöstäpoiston aikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> ennen rakentamista. Kurssin käytäntö `gpt-5.1` tekstipohjaisten agenttien osalta ei koske reaaliaikaisia malleja. Ne
> ovat erillisiä malliperheitä, joilla on omat päivämääränsä.

## 4. Luo ja ota käyttöön ääniagentti

`azd ai agent init --kind prompt-voice` luo manifestin puolestasi. Tämä tietovarasto sisältää jo
tuloksen, jossa on Dev Buddyn ohjeet, tervehdys ja työkalu, joten voit ohittaa `init` sen ja käyttää `azure.yaml` sellaisenaan.
Nähdäksesi, mitä `init` luo, suorita se tyhjässä väliaikaiskansiossa:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Komento kirjoittaa tiedostot `kind: prompt-voice`, `modelType: managed`, `model.id` ja `voice`. `--voice`
-lippu koskee vain **uusia** ääniagentteja: jos haluat vaihtaa ääntä myöhemmin, muokkaa `azure.yaml`. Huomaa, että `init` olemassa olevaa
projektia vasten suoritettaessa projektin päätepiste kirjoitetaan myös tiedostoon `azure.yaml`. Älä toimita tätä tiedostoa, jos siinä on oikea
päätepisteesi.

Ota tämän oppitunnin agentti käyttöön kopioimalla `azure.yaml` tyhjään kansioon ja suorittamalla sitten `azd ai agent init`
ja valitsemalla projektisi tai osoittamalla olemassa olevaa projektia. Alla olevissa vaiheissa oletetaan, että olet kansiossa
kansio, jonka `azure.yaml` määrittää `dev-onboarding-voice` palvelun ja azd-ympäristön:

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

`azd provision` tarvitaan vain, jos projektia ei vielä ole; jos käytät olemassa olevaa projektia,
ohita se. Etsi päätepistetulosteesta `endpoints.voice` joka päättyy merkkijonoon `/endpoint/protocols/voice?api-version=v1`.
Se on ääniyhteyskäytännön WebSocket-osoite.

## 5. Yhdistä Pythonista ilman mikrofonia

`voice_client.py` avaa Voice Live WebSocketin agenttiisi Foundry SDK:n avulla
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ja omilla kirjautumistiedoillasi
(`DefaultAzureCredential`). Se tarvitsee vain projektin päätepisteen ja agentin nimen:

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

Asiakas tulostaa tervehdyksen, suorittaa kysymyksesi, vastaa työkalukutsuun paikallisesti ja tulostaa litteraatin,
palautuneen äänen määrän, ajan ensimmäiseen ääneen ja vastaanotettujen tapahtumien tyypit. Jotta se kuulisi nauhoitetun
kysymyksen ikään kuin mikrofonista, anna 24 kHz:n, 16-bittinen mono-WAV-tiedosto parametrilla `--wav question.wav`; asiakas
suoratoistaa sen reaaliaikaisella nopeudella ja lisää perään sekunnin hiljaisuutta, jotta vuorontunnistus havaitsee puhumisen päättyneen.

### Tapahtumien kulku

Yhteyskäytäntöä ei tarvitse opetella ulkoa, mutta järjestyksen tunteminen auttaa vianmäärityksessä:

| Vaihe | Tapahtuma (palvelimelta asiakkaalle, ellei toisin mainita) | Merkitys |
|---|---|---|
| 1 | `session.created`, `session.updated` | Istunto avattiin agenttisi asetuksilla |
| 2 | `response.created`, sitten `response.output_audio.delta` ja `response.output_audio_transcript.*` | Tervehdys toistetaan |
| 3 | `conversation.item.create` ja `response.create` (asiakkaalta palvelimelle) | Lähetät kirjoitetun vuoron. Äänen kanssa lähetät `input_audio_buffer.append` sen sijaan |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Vuorontunnistus havaitsi puhumisen alkavan ja loppuvan (vain äänessä) |
| 5 | `conversation.item.input_audio_transcription.completed` | Puheesi teksti |
| 6 | `response.function_call_arguments.done` | Agentti haluaa käyttää työkalua. Vastaat `function_call_output` kohteella ja `response.create` |
| 7 | `response.output_audio.delta` (usealla), `response.output_audio_transcript.done` | Puhuttu vastaus pieninä osina, jotka toistat niiden saapuessa |
| 8 | `response.done` | Vuoro päättyi. `status` on `completed`, tai kertoo, miksi ei |

Kaikki on JSON-tekstiä yhdessä WebSocket-yhteydessä; ääni on base64-muodossa `delta`sisällä
Samat tapahtumat ovat käytössä myös selaimessa, minkä vuoksi SDK tarjoaa ne tyypitettyinä objekteina.

## 6. Valinnainen: käytä mikrofonia

`voice_mic.py` lähettää mikrofonisi agentille ja toistaa vastauksen, ja puheen keskeyttäminen onnistuu (kun puhut,
jonossa oleva ääni hylätään). Käytä kuulokkeita, jotta agentti ei kuule itseään.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Tämä vaihe on **valinnainen eikä sitä ole validoitu** tällä kurssilla: testikoneessa ei ollut äänilaitteistoa. Jos
> se toimii virheellisesti, testaa samaa agenttia Foundry-portaalin leikkikentässä (**Luo > agentteja >** agenttisi **> Avaa
> leikkikentässä**) jotta voit selvittää, johtuuko ongelma asiakkaasta vai agentista.

## 7. Viive, kustannukset, alueet ja tietoturva

- **Viive.** Luonteva keskustelu edellyttää, että ensimmäinen ääni saadaan selvästi alle sekunnissa. Asiakas tulostaa
  *ajan ensimmäiseen ääneen*. Työkalukutsut lisäävät viivettä, joten pidä työkalut nopeina ja käytä välivastausta (lyhyttä
  ”hetki vain”) hitaissa tapauksissa. Ketjutettu arkkitehtuuri lisää yhden välietapin kussakin vaiheessa.
- **Kustannukset.** Maksut määräytyvät äänitunnusten ja puhepalvelujen käytön mukaan, joten pitkäkin hiljainen istunto
  maksaa. Sulje istunnot, joita et enää tarvitse. Tapahtuma `response.done` voi sisältää arvioidun kustannuksen, jonka
  asiakas tulostaa. Pidä sitä arviona, älä laskuna.
- **Alueet ja mallit.** Saatavuus riippuu projektin alueesta, mallista, äänestä ja tilauksesta.
  Tarkista portaalin **Mallit** sivu, älä pelkästään tätä oppituntia.
- **Tietoturva.** Älä koskaan sijoita avaimia tai tunnuksia verkkosivulle tai mobiilisovellukseen. Python-asiakasohjelma kirjautuu sisään
  Microsoft Entra ID -tunnuksellasi. Selainkäyttöisen sovelluksen pitäisi hankkia lyhytikäinen tunnistetieto **omasta
  taustajärjestelmästäsi**, , joka hallitsee tunnistetta ja Foundry User -roolia. Älä kirjaa koko äänitallennetta tai litterointeja:
  ääni voi paljastaa henkilön, minkä vuoksi `.gitignore` sulkee pois `*.wav`.
- **Suojaukset.** Kirjoita ohjeisiin, ettei agentti saa pyytää salasanoja tai tunnuksia, kuten tämän
  oppitunnin ohjeissa tehdään, ja lisää sisältöturvakäytäntö kuten [oppitunnissa 5](../lesson-5-hosted-agents-production/README.md).

## 8. Siivoaminen

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Lisää `--force` sillä aktiivisia tai äskettäisiä istuntoja sisältävää agenttia ei muuten poisteta. Poista paikalliset
`reply.wav` tiedostot. Jos `azd` loit sinulle oman projektin, `azd down` poistaa **koko resurssi
ryhmän**: älä koskaan suorita sitä projektissa, jonka jaat muiden kanssa.

## Vianmääritys

| Oire | Syy | Korjaus |
|---|---|---|
| `azd ai agent invoke` ilmoittaa, ettei äänikeskustelua voi aloittaa | Ääniagentit eivät ole tekstipohjaisia agentteja | Käytä `voice_client.py` tai leikkikenttää |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Muuttuja puuttuu | Aseta arvoksi projektin päätepiste (tunnuksella `/api/projects/<project>`) |
| `Could not get an access token` | Ei kirjautuneena | Suorita `az login` |
| `403` tai yhteyden muodostamisessa ilmenee käyttöoikeusvirhe | Rooli puuttuu | Pyydä projektiin rooli **Foundry User** projektissa |
| Malli tai ääni hylätään käyttöönoton yhteydessä | Ei saatavilla alueellasi | Valitse toinen malli tai ääni portaalin **Mallit** sivulta tai valitse toinen alue |
| `needs 24 kHz, 16-bit, mono PCM` | Väärä WAV-muoto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agentti päättyy ilman ääntä | Äänitulostustila poistettu | Pidä `outputModalities` oletuksena tai sisällytä `audio` |
| Puheestasi ei ole litterointia | Litterointi ei ole käytössä | Aseta `audio.input.transcription.model` arvoksi `azure-speech` |
| Agentti vastaa jatkuvasti itselleen | Kaiuttimet syöttävät äänen mikrofoniin | Käytä kuulokkeita |
| `Timed out waiting for the agent` | Hidas työkalu tai kapasiteetin puute | Nosta `--timeout`, tarkista työkalu |

## Mitä testattiin

Tarkistettu käytännössä versiolla `azure-ai-projects` 2.11.0 ja hallitulla mallilla `gpt-realtime-2.1` (ilman mallin
oma käyttöönotto ei ollut tarpeen):

- **`azd ai agent init`** komennolla `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  tuotti tässä käytetyn manifestin rakenteen (`modelType: managed`, `model.id`, ylimmän tason `voice`). Se kirjoittaa
  todellisen projektisi päätepisteen luotuun `azure.yaml`tiedostoon, joten älä lisää tätä tiedostoa versionhallintaan.
- **`azd deploy`** hyväksyi manifestin ja pääsi tilaan ”Deploying voice agent”, mutta testikoneessa se
  epäonnistui kolmesti virheellä `AzureDeveloperCLICredential: exit status 1`: hidas `az` tunnuspyyntö ylitti
  azd:n lyhyen kirjautumisen aikakatkaisun. Loimme sen sijaan saman agenttiversion Python SDK:lla
  (`agents.create_version` käyttäen samaa mallia, ohjeita, tervehdystä ja työkalua). Jos näet tämän virheen,
  esilämmitä komennolla `az account get-access-token`ja yritä sitten uudelleen. Tällä kurssilla ei vahvistettu azd-käyttöönoton onnistumista.
- **`--text "What should I do on day two?"`**: tervehdys saapui äänenä (noin 9 sekunnin kuluttua), agentti kutsui
  `get_onboarding_checklist` komennolla `{"day": 2}`, luki kolme kohtaa takaisin ja suoratoisti noin 14 sekuntia ääntä
  litteroinnin kanssa. Aika ensimmäiseen ääneen oli 0,78 s työkalukutsu mukaan lukien. Tapahtumia oli noin 120, enimmäkseen
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ja `response.output_item.added`. Palvelu ilmoitti kustannukseksi noin
  0,013 USD tältä vuorolta (arvion).
- **`--wav`** reaaliaikaisesti suoratoistetulla 24 kHz:n monoäänitiedostolla: agentti vastasi ja kutsui työkalua
  (ensimmäinen ääni saapui 1,5 sekunnissa), mutta asiakas tulosti `Heard: (nothing)`, joten syötteen litterointia ei palautunut
  kyseisellä ajolla. Oman puheesi litterointia ei ole vahvistettu.
- Siivous: agentti poistettiin pakotetusti, eikä myöhempi luettelo näyttänyt jäljelle jääneitä agentteja.

## Lähteet

- [Pika-aloitus: Luo äänipohjainen kehoteagentti](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Ääniagentin määrittäminen](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentit Microsoft Foundryssa (ääniagentit, yleisesti saatavilla olevat ja esiversion ominaisuudet)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Isännöidyn ääniagentin käyttöönotto](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Äänipohjaisten agenttien hinnoittelu](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Tuetut alueet ja rajoitukset](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Mallien elinkaaren päättymisaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Seuraavat vaiheet

- Takaisin oppituntiin [Oppitunti 2: agenttien rakentaminen](../lesson-2-agent-development/README.md).
- Seuraavaksi, [Oppitunti 12: agenttien valvonta tuotannossa](../lesson-12-production-monitoring/README.md). Ääni
  Kaaviot, kuten yhteyden viive, edellyttävät Application Insightsia.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->