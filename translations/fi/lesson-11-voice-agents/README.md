# Oppitunti 11: Anna agentillesi ääni Foundryn puheagenteilla

> **Tila (tarkistettu Microsoft Learnistä 10. joulukuuta 2026).** Microsoft Foundryn **puheagentit ovat
> yleisesti saatavilla (GA)**. Muutamat niihin liittyvät osat ovat edelleen **esiversiossa**: GPT-Live-puheagentit
> (`sub_protocol: live`), eli `microsoft-realtime-flash-1` malli, SIP-sidonnat, puhelinkampanjat,
> puhelun jälkeinen toimitus, upotetut aliagentit ja WebRTC. Tässä oppitunnissa käytetään vain GA-polkuja, ja jokainen
> esiversiovaihe merkitään. *Esiversio* tarkoittaa, ettei palvelutasosopimusta ole, ominaisuudet voivat muuttua eikä Microsoft
> suosittele sitä tuotantokäyttöön.

> **Vahvistettu.** Suoritettu 10. joulukuuta 2026 kertakäyttöisessä Foundry-projektissa:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), hallitun
> puheagentin luominen ja `voice_client.py` käyttäen `--text` sekä `--wav` (tervehdys, työkalukutsu, litterointi ja ääni
> takaisin). **Ei suoritettu:** `azd deploy` loppuun (katso viimeinen osio), mikrofoniasiakasohjelma,
> isännöidyn kääreen polku ja leikkikenttä. Offline-testit suoritetaan CI:ssä ilman Azure-tiliä.

Oppitunnissa [Oppitunnilla 2](../lesson-2-agent-development/README.md) rakensit tekstipohjaisia agentteja. Monet oikeat käyttäjät eivät
halua kirjoittaa: he haluavat puhua kädet vapaina ja kuulla vastauksen alle sekunnissa. A **puheagentti**
tekee juuri tämän. Tässä oppitunnissa luot sellaisen yhdellä `azd` komennolla, otat sen käyttöön ja käyt
keskustelun sen kanssa Pythonista **ilman mikrofonia**.

## Mitä opit

- Miten puheagentti eroaa aiemmin rakentamistasi tekstipohjaisista agenteista.
- Kaksi tapaa suorittaa se: **hallittu** (Foundry isännöi kaikkea) tai **isännöity kääre** (koodisi
  tuottaa vastaukset).
- Mitä reaaliaikaisen mallin, äänen, vuoron tunnistuksen ja litteroinnin asetukset tekevät.
- Miten asiakasohjelma muodostaa yhteyden WebSocketin kautta ja missä järjestyksessä tapahtumat näkyvät keskustelussa.
- Miten testata kirjoitetulla tekstillä tai tallennetulla äänitiedostolla, ja (halutessasi) mikrofonilla.
- Viiveen, kustannusten, alueen ja suojauksen perusteet.

## Edellytykset

1. [Oppitunti 2](../lesson-2-agent-development/README.md) (tiedät, mikä agentti, ohjeet ja työkalu ovat).
2. Microsoft Foundry -projekti alueella, jossa puheagentit ovat käytettävissä (katso
   [tuetut alueet](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   ja projektisi **Mallit** -sivu).
3. Foundry User -rooli **Foundry User** projektissa (sen avulla voit luoda agentteja ja kutsua niitä).
4. Azure CLI:hen kirjautuneena (`az login`), **Azure Developer CLI (`azd`) 1.37.0 tai uudempi** ja
   `azure.ai.agents` laajennus **1.0.0 tai uudempi** (oppitunti suoritettiin versiolla azd 1.40.2 ja laajennuksella 1.3.1)sekä
   **Python 3.12 tai uudempi**.
5. **Kustannushuomautus.** Puheagenttien laskutus perustuu reaaliaikaisen mallin syöte- ja tulostetokeneihin, (äänitunnistukseen)litterointia varten sekä lisäämiisi puhelin- tai avatar-ominaisuuksiin. Lyhyt testikeskustelu
   maksaa senttejä; istunnon jättäminen auki ei. Katso
   puhepohjaisten agenttien hinnoittelu
   [Puhepohjaisten agenttien hinnoittelu](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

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

## 1. Puheagentti vai tekstipohjainen agentti?

A **puheagentti** on Foundry-agentti, jonka suorituksenaikainen ympäristö on reaaliaikainen **puheesta puheeksi** -istunto eikä
pyyntö ja vastaus. Ääni kulkee molempiin suuntiin yhden avoimen yhteyden kautta. Foundry suorittaa
istunnon **Voice Liven**, kautta; se on palvelu, joka käsittelee puheentunnistuksen, **vuoronvaihdon** (eli sen tunnistamisen,
milloin lopetat puhumisen), mallin ja puhesynteesin.

| | Tekstipohjainen agentti (Oppitunti 2) | Puheagentti |
|---|---|---|
| Syöte ja tuloste | Tekstiä, yksi pyyntö ja yksi vastaus | Suoratoistettava ääni molempiin suuntiin (teksti toimii myös) |
| Yhteys | HTTPS (Responses API) | Yksi WebSocket keskustelua kohden |
| Kuka päättää vuoron päättymisestä | Sinä (lähetät viestin) | Palvelu (vuoron tunnistus) |
| Voiko käyttäjä keskeyttää? | Ei | Kyllä (keskeytyspuhe) |
| Testaa `azd ai agent invoke` | Kyllä | **Ei.** Se ei ole puheasiakasohjelma. Käytä leikkikenttää tai Voice Live -asiakasohjelmaa, kuten tämän oppitunnin |
| vuorovaikutustila | Muutettavissa | **Kiinteä luotaessa.** Vaihtaaksesi luo toinen agentti |

Kaksi **arkkitehtuuria** on olemassa. Palvelu valitsee niistä yhden valitsemasi mallin perusteella:

| Arkkitehtuuri | Kulku | Valitse tämä, kun |
|---|---|---|
| **Natiivi puheesta puheeksi** (reaaliaikainen malli) | ääni sisään, malli, ääni ulos | Haluat luonnollisimman ja pienimmän viiveen keskustelun. Tässä oppitunnissa käytetään tätä |
| **Ketjutettu** | puheentunnistus, tekstimalli, puhesynteesi | Tarvitset tekstimallin, täyden hallinnan litterointiin tai Azure-ääniin ja hyväksyt suuremman viiveen |

## 2. Hallittu vai isännöity kääre?

| Vaihtoehto | Missä logiikkasi suoritetaan | Tila | Käytä, kun |
|---|---|---|---|
| **Hallittu puheagentti** (`kind: prompt-voice`, `modelType: managed`) | Foundryssa. Ei koodia eikä säilöä, **eikä omaa mallin käyttöönottoa** | GA | Ohjeet ja työkalut riittävät. **Tämä oppitunti** |
| Hallittu puheagentti omalla mallillasi (`modelType: self_deployed`) | Foundryssa itse luomassasi käyttöönotossa | GA | Sinun on käytettävä omaa käyttöönottoasi (kiintiö, vaatimustenmukaisuus, ketjutettu tekstimalli) |
| **Isännöity puhekääre** (`conversationEngine: { type: hosted_agent }`) | Isännöity agenttisi ([Oppitunti 4](../lesson-4-agentdeployment/README.md)) tuottaa vastaustekstin; puhekääre lisää puheen | Tarkista Learn-artikkeli: jotkin sen osat on merkitty esiversioksi | Logiikkasi tarvitsee mukautettua koodia, kuten kehyksen tai pääsyn yksityisiin tietoihin |

Molemmat hallitut vaihtoehdot tarjoavat saman asiakaskokemuksen. Isännöity kääre lisää kaksi palvelua yhteen
`azure.yaml` (isännöidyn kohteen ja siihen osoittavan puhekääreen, jossa käytetään `conversationEngine`). Tässä oppitunnissa
sitä ei oteta käyttöön; aloita
[Learn-oppaasta](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Keskustelua muovaavat asetukset

| Asetus | Mitä se tekee | Tässä oppitunnissa |
|---|---|---|
| **Malli** (`model.id`) | Reaaliaikainen puhemalli. Kun käytössä on `modelType: managed`, **palvelu** isännöi sitä | `gpt-realtime-2.1` |
| **Ääni** (`voice`, tai `audio.output.voice`) | Miltä agentti kuulostaa. Azure-standard äänet, kuten `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Vuoron tunnistus** (`audio.input.turnDetection`) | Milloin soittaja on lopettanut puhumisen. Oletusarvoisesti käytössä. Tyyppeihin kuuluvat `server_vad` (hiljaisuuteen perustuva), `semantic_vad` sekä Azuren semanttiset tyypit | Oletus |
| **Litterointi** (`audio.input.transcription`) | Soittajan puheen teksti lokitusta ja näyttöä varten. Mallin *nimi* kuten `azure-speech`, ei käyttöönotto | Oletus |
| **Tervehdys** (`greeting`) | Mitä agentti sanoo istunnon alkaessa | Mallipohja |
| **Ohjeet** | Puhekehotteet ovat lyhyitä: persoonallisuus, ympäristö (”puhelussa”), sävy, tavoite ja suojakaiteet | Katso `azure.yaml` |
| **Työkalut** (`tools`) | Funktiot, joita agentti voi kutsua. Asiakasohjelmasi suorittaa `function` työkalun ja palauttaa tuloksen | `get_onboarding_checklist` |
| **Äänimuoto** | Oletuksena 24 kHz, 16-bittinen mono PCM | Sama |

Avaa `azure.yaml` tässä kansiossa. Kaikki edellä määrittämäsi on yhdessä palvelulohkossa ilman koodia.
Learnissa on täydellinen luettelo lisäkentistä
[Puheagentin määrittäminen](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Valitse malli niin, että käytöstäpoistoaikataulu on avoinna.** Reaaliaikaiset mallit poistuvat käytöstä julkaistun
> aikataulun mukaisesti. 10. joulukuuta 2026 Learnissä lueteltiin `gpt-realtime` (2025-08-28) poistuvaksi käytöstä 2. maaliskuuta 2027 (korvaava malli
> `gpt-realtime-2.1`), `gpt-realtime-mini` 15. kesäkuuta 2027 (korvaava malli `gpt-realtime-2.1-mini`) ja
> `gpt-live-1` 10. syyskuuta 2027 (korvaava malli `gpt-live-1.1`). Ohjeissa `azd` näkyy edelleen
> `gpt-realtime` oletusarvona, joten tässä oppitunnissa asetetaan `gpt-realtime-2.1` nimenomaisesti. Tarkista
> [mallien käytöstäpoistoaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> ennen rakentamista. Kurssin käytäntö, jonka mukaan `gpt-5.1` tekstipohjaisille agenteille, ei koske reaaliaikaisia malleja. Ne
> ovat erillisiä malliperheitä, joilla on omat päivämääränsä.

## 4. Luo puheagentti ja ota se käyttöön

`azd ai agent init --kind prompt-voice` luo manifestin puolestasi. Tämä tietovarasto sisältää jo
tuloksen Dev Buddyn ohjeineen, tervehdyksineen ja työkaluineen, joten voit ohittaa `init` ja käyttää `azure.yaml` sellaisenaan.
Jos haluat nähdä, mitä `init` luo, suorita se tyhjässä väliaikaisessa kansiossa:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

Komento kirjoittaa tiedostot `kind: prompt-voice`, `modelType: managed`, `model.id` ja `voice`. Valitsin `--voice`
on tarkoitettu vain **uusille** puheagenteille: jos haluat vaihtaa äänen myöhemmin, muokkaa tiedostoa `azure.yaml`. Huomaa, että `init` olemassa olevaa
projektia vasten suoritettuna se kirjoittaa myös projektin päätepisteen tiedostoon `azure.yaml`. Älä tallenna tätä tiedostoa versionhallintaan, jos siinä on oikea
päätepisteesi.

Ota tämän oppitunnin agentti käyttöön kopioimalla `azure.yaml` tyhjään kansioon ja suorittamalla sitten `azd ai agent init`
ja valitsemalla projektisi, tai määrittämällä olemassa olevan projektin. Alla olevissa vaiheissa oletetaan, että olet
kansiossa, jonka `azure.yaml` määrittää `dev-onboarding-voice` palvelun ja azd-ympäristön:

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
ohita se. Etsi päätepistetulosteesta osoite, joka päättyy merkkiin `endpoints.voice` päättyen merkkijonoon `/endpoint/protocols/voice?api-version=v1`.
Se on puheprotokollan WebSocket-osoite.

## 5. Muodosta yhteys Pythonista ilman mikrofonia

`voice_client.py` avaa Voice Live -WebSocket-yhteyden agenttiisi Foundry SDK:n avulla
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) ja omalla kirjautumisellasi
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

Asiakasohjelma tulostaa tervehdyksen, esittää kysymyksesi, käsittelee mahdolliset työkalukutsut paikallisesti ja tulostaa litteroinnin,
palautetun äänen määrän, ajan ensimmäiseen ääneen ja vastaanotettujen tapahtumien tyypit. Jos haluat lähettää tallennetun
kysymyksen ikään kuin se tulisi mikrofonista, anna 24 kHz:n, 16-bittinen mono-WAV-tiedosto käyttäen `--wav question.wav`; asiakasohjelma
suoratoistaa sen reaaliaikaisella nopeudella ja lähettää perään sekunnin hiljaisuutta, jotta vuorontunnistus havaitsee puhumisen lopettamisen.

### Tapahtumien kulku

Protokollaa ei tarvitse opetella ulkoa, mutta tapahtumien järjestyksen tunteminen auttaa virheiden selvittämisessä:

| Vaihe | Tapahtuma (palvelimelta asiakkaalle, ellei toisin mainita) | Merkitys |
|---|---|---|
| 1 | `session.created`, `session.updated` | Istunto avautui agentin asetuksilla |
| 2 | `response.created`, sitten `response.output_audio.delta` ja `response.output_audio_transcript.*` | Tervehdys toistetaan |
| 3 | `conversation.item.create` ja `response.create` (asiakkaalta palvelimelle) | Lähetät kirjoitetun vuoron. Äänen kanssa lähetät sen sijaan `input_audio_buffer.append` sen sijaan |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | Vuorontunnistus havaitsi, kun aloitit ja lopetit puhumisen (vain ääni) |
| 5 | `conversation.item.input_audio_transcription.completed` | Puheesi tekstimuoto |
| 6 | `response.function_call_arguments.done` | Agentti haluaa käyttää työkalua. Vastaat `function_call_output` -kohdalla ja `response.create` |
| 7 | `response.output_audio.delta` (useita), `response.output_audio_transcript.done` | Puhuttu vastaus pieninä osina niiden saapuessa |
| 8 | `response.done` | Vuoro päättyi. `status` on `completed`, tai kertoo, miksi ei |

Kaikki on JSON-tekstiä yhdessä WebSocket-yhteydessä; ääni on base64-muodossa `delta`. Selaimessa käyttäisit
samoja tapahtumia, minkä vuoksi SDK tarjoaa ne tyypitettyinä objekteina.

## 6. Valinnainen: käytä mikrofonia

`voice_mic.py` suoratoistaa mikrofonisi agentille ja toistaa vastauksen; puheenvuoron keskeytys toimii (kun puhut,
jonossa oleva ääni hylätään). Käytä kuulokemikrofonia, jotta agentti ei kuule itseään.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Tämä vaihe on **valinnainen, eikä sitä ole vahvistettu** tällä kurssilla: testikoneessa ei ollut äänilaitteistoa. Jos
> se toimii virheellisesti, testaa samaa agenttia Foundry-portaalin leikkikentässä (**Rakenna > agentit >** agenttisi **> Avaa
> leikkikentässä**) jotta voit selvittää, johtuuko ongelma asiakkaasta vai agentista.

## 7. Viive, kustannukset, alueet ja tietoturva

- **Viive.** Luonteva keskustelu edellyttää, että ensimmäinen ääni saadaan selvästi alle sekunnissa. Asiakas tulostaa
  *ajan ensimmäiseen ääneen*. Työkalukutsut lisäävät viivettä, joten pidä työkalut nopeina ja käytä hitaiden työkalujen yhteydessä alustavaa vastausta (lyhyttä
  "hetkinen"-vastausta) . Ketjutettu arkkitehtuuri lisää yhden vaiheen jokaista osaa kohden.
- **Kustannukset.** Maksut määräytyvät äänitokenien ja puhepalveluiden mukaan, joten pitkä, hiljainenkin istunto
  maksaa. Tapahtuma `response.done` voi sisältää arvioidun hinnan, jonka
  asiakas tulostaa. Pidä sitä arviona, älä laskuna.
- **Alueet ja mallit.** Saatavuus riippuu projektin alueesta, mallista, äänestä ja tilauksesta.
  Tarkista portaalin **Mallit** sivu, älä pelkästään tätä oppituntia.
- **Tietoturva.** Älä koskaan lisää avaimia tai tunnuksia verkkosivulle tai mobiilisovellukseen. Python-asiakasohjelma kirjautuu sisään
  Microsoft Entra ID -identiteetilläsi. Selainohjelman tulee hankkia lyhytikäinen tunnistetieto **omasta
  taustapalvelustasi**, , jossa identiteetti ja Foundry User -rooli ovat. Älä kirjaa koko ääntä tai litterointeja:
  ääni voi paljastaa henkilön, minkä vuoksi `.gitignore` sulkee pois `*.wav`.
- **Suojakaiteet.** Kerro ohjeissa, ettei agentti saa pyytää salasanoja tai tunnuksia, kuten tämän
  oppitunnin ohjeissa, ja lisää sisältöturvakäytäntö oppitunnin 5 tapaan [Oppitunti 5](../lesson-5-hosted-agents-production/README.md).

## 8. Siivoaminen

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Lisää `--force` sillä agenttia ei muuten poisteta, jos sillä on käynnissä olevia tai äskettäisiä istuntoja. Poista paikalliset
`reply.wav` tiedostot. Jos `azd` loit sinua varten erillisen projektin, `azd down` poistaa koko **resurssiryhmän
kokonaan**: älä koskaan suorita sitä projektissa, jonka jaat muiden kanssa.

## Vianmääritys

| Oire | Syy | Korjaus |
|---|---|---|
| `azd ai agent invoke` ilmoittaa, ettei se voi aloittaa puhekeskustelua | Puheagentit eivät ole tekstipohjaisia agentteja | Käytä `voice_client.py` tai leikkikenttää |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Muuttuja puuttuu | Aseta siihen projektin päätepiste (avulla `/api/projects/<project>`) |
| `Could not get an access token` | Ei kirjautunut sisään | Suorita `az login` |
| `403` tai yhteyden muodostaminen epäonnistuu käyttöoikeusvirheen vuoksi | Rooli puuttuu | Pyydä **Foundry User -rooli** projektille |
| Malli tai ääni hylätään käyttöönoton yhteydessä | Ei saatavilla alueellasi | Valitse toinen malli tai ääni portaalin **Mallit** sivulta tai valitse toinen alue |
| `needs 24 kHz, 16-bit, mono PCM` | Väärä WAV-muoto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| Agentti suorittaa tehtävän loppuun ilman ääntä | Äänilähtömodaliteetti poistettu | Pidä `outputModalities` oletusarvona tai sisällytä `audio` |
| Puheestasi ei ole litterointia | Litterointi ei ole käytössä | Aseta `audio.input.transcription.model` arvoksi `azure-speech` |
| Agentti vastaa jatkuvasti itselleen | Kaiuttimien ääni kulkeutuu mikrofoniin | Käytä kuulokemikrofonia |
| `Timed out waiting for the agent` | Hidas työkalu tai kapasiteettiongelma | Kasvata `--timeout`, tarkista työkalu |

## Mitä vahvistettiin

Testattu käytännössä versiolla `azure-ai-projects` 2.11.0 ja hallitulla mallilla `gpt-realtime-2.1` (mallin
omaa käyttöönottoa ei tarvittu):

- **`azd ai agent init`** kanssa `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  tuotti tässä käytetyn manifestin rakenteen (`modelType: managed`, `model.id`, ylimmän tason `voice`). Se kirjoittaa
  todellisen projektisi päätepisteen luotuun `azure.yaml`tiedostoon, joten älä lisää sitä versionhallintaan.
- **`azd deploy`** hyväksyi manifestin ja siirtyi vaiheeseen "Deploying voice agent", mutta testikoneessa se
  epäonnistui kolme kertaa virheellä `AzureDeveloperCLICredential: exit status 1`: hidas `az` tunnuspyyntö ylitti
  azd:n lyhyen kirjautumisajan. Loimme saman agenttiversion sen sijaan Python SDK:lla
  (`agents.create_version` käyttäen samaa mallia, ohjeita, tervehdystä ja työkalua). Jos saat tämän virheen,
  lämmitä ensin `az account get-access-token`, ja yritä sitten uudelleen. Tällä kurssilla azd-käyttöönottoa ei saatu vahvistettua onnistuneesti.
- **`--text "What should I do on day two?"`**: tervehdys saapui äänenä (noin 9 sekunnissa)agentti kutsui työkalua
  `get_onboarding_checklist` käyttäen `{"day": 2}`, luki kolme kohdetta takaisin ja suoratoisti noin 14 sekuntia ääntä
  litteroinnin kera. Aika ensimmäiseen ääneen oli 0,78 sekuntia työkalukutsu mukaan lukien. Tapahtumia oli noin 120, pääasiassa
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` ja `response.output_item.added`. Palvelu ilmoitti hinnaksi noin
  0,013 USD vuorolta (arviona).
- **`--wav`** kun 24 kHz:n monoäänitiedostoa suoratoistettiin reaaliajassa: agentti vastasi ja kutsui työkalua
  (ensimmäinen ääni saapui 1,5 sekunnissa), mutta asiakas tulosti `Heard: (nothing)`, joten saapuvaa litterointia ei saatu
  tässä ajossa. Älä pidä oman puheesi litterointia vahvistettuna.
- Siivous: agentti poistettiin force-valitsimella, eikä jälkikäteen tehdyssä luettelossa näkynyt yhtään agenttia.

## Lähteet

- [Pika-aloitus: Luo puhepohjainen kehotteisiin perustuva agentti](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Puheagentin määrittäminen](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentit Microsoft Foundryssa (puheagentit, yleisesti saatavilla olevat ja esiversion ominaisuudet)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Isännöidyn puheagentin käyttöönotto](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Puhepohjaisten agenttien hinnoittelu](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Tuetut alueet ja rajoitukset](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Mallien käytöstä poistamisen aikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Seuraavat vaiheet

- Takaisin: [Oppitunti 2: agenttien rakentaminen](../lesson-2-agent-development/README.md).
- Seuraavaksi, [Oppitunti 12: agenttien seuranta tuotannossa](../lesson-12-production-monitoring/README.md). Puheen
  kaaviot, kuten yhteyden viive, edellyttävät Application Insightsia.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->