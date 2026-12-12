# Muutosloki

Kaikki merkittävät muutokset kurssiin **Tekoälyagenttien rakentaminen alusta tuotantokäyttöön** on dokumentoitu tähän.

Muoto perustuu julkaisuun [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tämä kurssi on jatkuvasti kehittyvä opetussuunnitelma eikä versioitu ohjelmistopaketti, joten merkinnät ryhmitellään
muutosten julkaisupäivän eikä semanttisen versionumeron mukaan.

## 10. joulukuuta 2026

- Lisätty [Oppitunti 8: isännöidyt agentit omassa AKS-klusterissa](./lesson-8-hosted-agents-on-aks/README.md)
  toiminnon **esiversio** omaa AKS-klusteria käyttävästä vaihtoehdosta. Siinä käsitellään, milloin se kannattaa valita, jaettua käyttö
  mallia ja identiteettejä, esiversion rajoituksia (mukaan lukien lähdekoodin käyttöönoton puuttuminen, joten tarvitaan
  säilöön tallennettu konttinäköistiedosto), verkottamista ja käyttöoikeuksia sekä käyttöönotto-, kutsu- ja valvontakierrosta
  läpikäynti. Mukana on säilöön tallennettuun konttinäköistiedostoon perustuva esimerkkiagentti, joka käyttää `azure.yaml` käyttävää
  `agentHosting`sekä offline- `aks_preflight.py` työkalu, joka tarkistaa AKS-klusterin
  dokumentoitujen vaatimusten mukaisuuden. Mukana on uusi `aks-hosted-agents` taito ja offline-testit. Esimerkkiagentti ja sen konttinäköistiedosto ajettiin
  toimivassa `gpt-5.1` käyttöönotossa AKS:n ulkopuolella.
  Klusterin käyttöönotto, AKS:ään tehtävä käyttöönotto ja valvonta noudattavat Microsoft Learnin ja virallisen esimerkin ohjeita,
  eikä niitä ole suoritettu alusta loppuun, sillä ne edellyttävät esiversion käyttöön oikeuttavaa tilausta ja
  maksullisia Kata-solmuja.
- Lisätty [tallennettujen kehotteiden agentin ja Microsoft Copilot -testikehikon työpaja](./lesson-2-agent-development/saved-agents/README.md).
  Oppijat voivat verrata versioitua kehote- ja määrittelyä, esiversion testikehikkoa, jossa kullakin keskustelulla on
  tiedostotyötila, ja aiemmin käytössä ollutta isännöityä Python-ajoaikaa. Testikehikon esimerkki sallii tiedostojen lukemisen/ja kirjoittamisen
  ottamatta käyttöön komentotulkkikomentoja, verkkohakua tai aliagentteja.
- Suoritettavat esimerkit päivitettiin yhteensopiviin, kiinnitettyihin SDK-komponentteihin. DevUI-rekisteröinti, vektoritietovaraston indeksointi,
  arvioinnin syötteet, isännöity käyttöönotto, ChatKit-keskustelun toisto, todennettu Toolboxin etsintä ja A2A-pyyntöjen
  ja vastausten käsittely korjattiin./vastausten käsittely.
- Laajennettu [kurssin CI:tä](./README.md#validate-the-samples) tavukäännöksestä ja muuttuneiden dokumenttien
  linkeistä ajonaikaisiin sopimustesteihin, käyttöliittymän tarkistuksiin, Lesson 4:n isännöidyn agentin ja Lesson 8:n AKS-agentin käynnistäviin
  konttinäköistiedostojen koontiversioihin, azd-määrittelyjen tarkistuksiin ja kaikkeen ylläpidettyyn Markdown-sisältöön.
  Vetopyynnöt ja viikoittaiset ajot eivät tarvitse Azure-tunnistetietoja. Erillisessä manuaalisessa savutestissä voidaan kohteeksi valita
  olemassa oleva isännöity käyttöönotto, oletuskehote tai hallittu testikehikko. GitHub Actions
  -työnkulut tarkistetaan actionlintillä, mukaan lukien Lesson 13:n käyttöönotto- ja arviointimallit.
  Ensimmäinen GitHub-hostattu ajo löysi kaksi virhettä, joita paikalliset ajot eivät paljastaneet: lychee 0.24:n paketti muuttui,
  joten linkkitarkistin päivitettiin versioon `lychee-action` 2.9.0, ja konttien yhteystestit
  yrittävät nyt uudelleen kaikkien yhteysvirheiden jälkeen, sillä Linuxin Docker nollaa julkaistuun porttiin muodostetun yhteyden,
  kunnes kontin sisällä oleva palvelin alkaa kuunnella.
- Dependabot laajennettiin GitHub Actionsin lisäksi seitsemään kiinnitettyyn Python-vaatimusjoukkoon, ChatKitin
  käyttöliittymään ja konttien pohjanäköistiedostoihin. Päivitykset ryhmitellään viikoittaisiin vetopyyntöihin seitsemän päivän
  viiveajan jälkeen, jotta kurssin validointityönkulku testaa ne ennen yhdistämistä.
- Validoitu työkaluketju päivitettiin versioihin **azd 1.40.2** ja **Foundry agents extension 1.3.1**
  (aiemmin käytössä olleiden versioiden sijaan. Vetopyynnöissä testataan nämä kiinnitetyt versiot. Viikoittaisessa ajossa testataan myös `1.0.0-beta.22`)aiemmat versiot. Viikoittaisessa ajossa testataan myös uusimmat azd:n ja
  versiot, ja `azd ext install microsoft.foundry`on asennustapa, jota oppitunneilla
  opetetaan. Näin uusi upstream-julkaisu havaitaan ennen kuin se tulee oppijoiden käyttöön. Mukana oleva
  `microsoft.foundry` paketti ei sisällä Beta evaluations extension -laajennusta
  (`azure.ai.evaluations`, jota käyttävät `azd ai eval`) eikä Beta dataset extension -laajennusta
  (`azure.ai.dataset`, jota käyttävät `azd ai dataset`); niitä tarvitsevat oppitunnit asentavat laajennukset erikseen.
  Puhtaan asennuksen ajo osoitti, että Lesson 9:n siivousvaiheen dataset-komennot eivät läpäisseet
  dokumentaatiotarkistusta ennen kuin kyseinen laajennus kiinnitettiin versioon.
- Lisätty offline-testit tietovaraston sopimusten tarkistamiseen (`tests/test_repository_contracts.py`). CI:n
  tarkistuksen ajaminen tarkoituksella virheellisellä luettelotiedostolla osoitti, että `azd ai agent doctor --local-only` ei
  varmista koodikäyttöönoton aloituspisteen olemassaoloa. Siksi testeissä tarkistetaan kunkin azd-määrittelyn projektikansio,
  aloituspiste, Dockerfile ja dokumentoidut muuttujat. Testit epäonnistuvat myös, jos testisarjaa ei ole
  kytketty CI:hin, ja etsivät lähdekoodista käytöstä poistettuja malleja, vanhoja asiakasohjelmia sekä aktiivisia tunnisteita tai salaisuuksia.
  Jokainen sääntö varmistettiin epäonnistumaan lisätyn sääntörikkomuksen kohdalla tulostamatta osuvaa arvoa.
- Lisätty dokumentaatiotarkistus, `.github/scripts/check_azd_docs.py`, joka ratkaisee `azd` komennot
  Markdown-esimerkeissä ja GitHub Actionsin `run:` lohkoissa asennetun CLI:n `--help`mukaisesti ja epäonnistuu
  tuntemattoman alikomennon tai lipun kohdalla. Se suoritetaan CI:ssä versioihin kiinnitettyjä laajennuksia vasten
  `.github/azd-extensions.txt`ja viikoittain uusinta julkaisua vasten, jotta uudelleennimetty lippu havaitaan
  ennen kuin oppija törmää siihen. Viimeisessä paikallisessa ajossa puhtaassa azd-määrityksessä, jossa oli vain
  kiinnitetyt laajennukset, tarkistettiin 337 komentoa ja (64 erillistä komentoa) ilman vanhentuneita komentoja. Aiemmassa kokeessa
  kuusi tarkoituksella lisättyä virhettä sisältävästä dokumentista raportoitiin kaikki kuusi.
- Dokumentoitu mallien elinkaari ja lisätty viikoittainen tarkistus. Microsoft Learnin mukaan `gpt-5-codex` poistuu käytöstä
  17. maaliskuuta 2027 ja `gpt-5.1` 13. heinäkuuta 2027, joten juuritason README ja `AGENTS.md` ilmoittavat nyt asiasta sekä
  selittävät, miten siirrytään uudempaan malliin. `.github/scripts/check_model_lifecycle.py` lukee Learnin
  käytöstäpoistoaikataulun, etsii lähteistä kaikki mainitut mallit ja varoittaa 180 päivää ennen käytöstäpoistoa sekä
  epäonnistuu 60 päivää ennen sitä. Se suoritetaan viikoittain, ei vetopyyntöjen yhteydessä. Kurssin mallit
  eivät ole muuttuneet, ja niistä on edelleen tehtävä päätös ennen kyseisiä päivämääriä.
- Oppitunnit 1–7 ajettiin toimivassa Microsoft Foundry -projektissa (`gpt-5.1`) ja havaittuja ongelmia korjattiin.
  Lesson 7:n asiakasohjelma lukee nyt A2A Agent Cardin ennen palvelimen kutsumista, eikä palvelin enää
  toista lopullista vastausta. Lesson 4:n isännöidyn agentin ensimmäisessä toimivassa savutestissä vastattiin
  aiheen vierestä esitettyyn pyyntöön, joten rajausohjeita tiukennettiin ja koko savutestisarja läpäistään nyt. Yhtä
  Lesson 2:n esimerkkiä, joka vaatii henkilökohtaisen GitHub-tunnuksen, ei ajettu. Lesson 5:n oman
  tallennustilan ja ominaisuuksia isännöivän palvelun vaiheen toimivuutta ei testattu.
- Lisätty [Oppitunti 9: Agentin optimointi](./lesson-9-agent-optimizer/README.md) (esiversiona), mukana
  arviointiin perustuva optimointi- ja ehdokkaiden tarkastelukierros. Toimivassa testissä voittaja paransi mitattua
  pistemäärää mutta ylisovittui pieneen aineistoon, joten oppitunti edellyttää erillistä arviointia ennen käyttöä.
- Lisätty [Oppitunti 10: rutiinit](./lesson-10-routines/README.md) (esiversiona), mukana ajastetut ja
  tapahtumapohjaiset agentin ajot, ajohistoria, elinkaaren hallinta ja siivous. Kertaluonteisia ja viiden minuutin
  cron-rutiineja testattiin toimivassa ympäristössä; tapahtumapohjaiset polut on dokumentoitu, mutta niiden toimivuutta ei ole varmennettu.
- Lisätty [Oppitunti 11: puheagentit](./lesson-11-voice-agents/README.md), jossa käsitellään yleisesti saatavilla olevaa hallittua puhepolkua
  sekä reaaliaikaisuuden, puhelintoimintojen ja niihin liittyvien ominaisuuksien esiversiorajoja. Tekstisyöte- ja WAV-
  asiakasohjelmat testattiin toimivassa ympäristössä; puhdas `azd deploy` ja mikrofonisyöte ovat edelleen varmentamatta.
- Lisätty [Oppitunti 12: tuotannon valvonta](./lesson-12-production-monitoring/README.md), jossa käsitellään
  Application Insights -jäljityksiä, KQL:ää ja jatkuvaa arviointia. Lopulliset suodatetut ajo-, määrä- ja
  virhekyselyt ajettiin uudelleen toimivassa ympäristössä; palvelinpuolen agenttijaksot lasketaan kerran.
- Lisätty [Oppitunti 13: agenttien CI//CD](./lesson-13-agent-cicd/README.md), mukana GitHub Actions -mallit
  offline-tarkistuksiin vetopyynnöissä, välivaiheen savutesteihin, arviointiportteihin, käyttöönottoon ja palautukseen.
  Komennot suoritettiin uudelleen väliaikaisessa projektissa; GitHub-hostattua ajoa tai
  `azd pipeline config` ei suoritettu.
- Lisätty [Oppitunti 14: muisti ja taidot](./lesson-14-memory-and-skills/README.md) (esiversiona), jossa käsitellään
  keskustelujen välistä muistia, käyttäjien eristämistä, muistin poistamista ja versioituja uudelleenkäytettäviä taitoja. SDK:n
  työnkulkuja testattiin toimivassa ympäristössä; `azd ai skill` CLI-toimintoja ei ole varmennettu.

## 2. joulukuuta 2026

### Lisätty
- **Agenttityypin valinta** Lesson 1: Foundry-kehote-, puhepohjaiset kehote- ja isännöidyt agentit;
  suorat Responses API -kutsut; Microsoft 365 Copilotin deklaratiiviset ja mukautetun moottorin agentit; sekä
  Microsoft Copilot -testikehikko ajonaikaisena vaihtoehtona, ei uutena agenttityyppinä.
- Lyhyet yhteydet Lessons 4–7 -oppitunneilla selittävät, miksi Developer Onboarding Agent käyttää isännöityä
  agenttia, miten työkalupakit toimivat eri agenttityyppien kanssa ja miten sisäänrakennetut aliagentit eroavat verkotetuista A2A-vertaisagenteista.
- Lesson 5:een lisättiin tuotantoympäristöjen vertailu, ajonaikaisen hallinnan tarkistuslistan kohta ja skenaarion luokitteluharjoitus,
  sekä ajantasaiset lähdelinkit jokaiseen oppituntiin.

### Muutettu
- Päivitys validoitiin Microsoftin dokumentaation perusteella **2. joulukuuta 2026**. Microsoft
  Copilot-testikehikko Foundryssa on edelleen **(esiversiossa)**, ; agentin voi valita vain luontivaiheessa, eikä se tue
  oman mallin käyttöä eikä sitä suositella tuotantoon.
- Copilot Studion päivitys- **(esiversio erotettiin)**, ominaisuudesta, joka luo uuden testikehikkoagentin
  vakiomuotoisesta agentista, Foundryn luontivaiheessa tehtävästä ajonaikaisesta valinnasta.
- Vanhentuneita ohjeita korjattiin: **Azure AI User → Foundry User**, maksuton/aina päällä oleva jäljitys →
  erikseen määritetty telemetria, josta voi aiheutua kuluja; siirtymä kesken → jo
  siirretty esimerkki; sekä Code Interpreter -väitteet → julkaistu, vain mallia käyttävä koodiesimerkki.
- Yksityinen verkottaminen erotettiin perus-/vakiomuotoisesta tallennusvaihtoehdosta: oman virtuaaliverkon käyttöä
  tuetaan molemmissa. Isännöidyn agentin ja ominaisuuspalvelimen välinen ero säilytettiin.
- Aiemmat Toolbox SDK -katkelmat merkittiin historiallisiksi tai havainnollistaviksi, ja niihin lisättiin linkki ajantasaiseen hallinnan
  ohjeistukseen muuttamatta koodiesimerkkejä tai kiinnitettyjä riippuvuuksia. Siirto-opasta täsmennettiin niin, että se
  kuvaa heinäkuun SDK-allekirjoituksia nykyisten riippuvuusversioiden sijaan.
- Juuritason README:n tulevia isännöintivaihtoehtoja koskeva paikkamerkki korvattiin agenttityyppien yleiskatsauksella, ja
  GitHub Modelsin käytöstäpoistoa koskevat ohjeet muutettiin menneeseen aikamuotoon.
- Siirretyt ChatKit- ja A2A-resurssilinkit korjattiin, Learn MCP -dokumentaatioon lisättiin linkki ohjelmallisen
  päätepisteen sijaan, ja Lesson 4:stä poistettiin viittaus olemattomaan toteutussuunnitelman kohtaan.

### Vanhentunut / Poistettu
- **Foundryn deklaratiiviset työnkulut (esiversio) poistui käytöstä 1. joulukuuta 2026.** Käytä koodipohjaista
  orkestrointia Microsoft Agent Frameworkilla isännöidyssä agentissa. Tämä ei tarkoita Agent
  Frameworkin työnkulkujen poistumista. Katso [palvelun siirto-ohjeet](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` on edelleen heinäkuun 2026 SDK-viite, ei palvelumuutosten opas.

## 13. heinäkuuta 2026

### Lisätty
- **Tietovaraston siistiminen julkista jakamista varten** — kovennettu `.gitignore` erillisellä osiolla, joka käsittelee
  Python- / muistikirjoja, / salaisuuksia ja / käyttöjärjestelmää (sekä .env-tiedostojen muunnelmia, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)säilyttäen kaikki `*.env.example`
  seuratut tiedostot. Lisätty tämä `CHANGELOG.md`tiedosto, `AGENTS.md` avustajien/opas ja kurssin taitojen
  tiedostot.

### Muutettu
- Tietovarasto valmisteltiin julkista jakamista varten: henkilökohtaiset ja toimivan ympäristön tunnisteet, kuten
  (tilin, projektin, resurssiryhmän ja identiteetin nimet, poistettiin julkaistavista dokumenteista, ja sisäinen) uudistamisen
  aukkoanalyysiraportti/siirrettiin pois tietovarastosta (; oppijoille suunnattu yhteenveto on tässä
  muutoslokissa).

## [2026 Foundry modernisation]

Täydellinen tekninen, terminologinen ja opetussuunnitelman päivitys, joka yhdenmukaistaa kurssin
**Microsoft Foundry 2026** -alustan kanssa. Katso `MIGRATION-GUIDE.md` kooditason siirtotiedot.

### Lisätty
- **Oppitunti 5 – Tuotantokäyttöön tarkoitetut isännöidyt agentit** (`lesson-5-hosted-agents-production/`): isännöidyt agentit ja
  ominaisuuspalvelimet, oman Cosmos DB -tietokannan käyttö / ja tallennustila, / AI Search, muisti ja säikeiden pysyvyys,
  isännöidyt MCP-hyväksyntätyönkulut ja hallinnan tarkistuslista.
- **Oppitunti 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): määritä työkalut kerran ja hallitse niitä
  keskitetysti; mukana suoritettava esimerkki (`toolbox_agent.py`) joka käyttää työkalupakkia
  yhden MCP-päätepisteen kautta.
- **Oppitunti 7 – Moniagenttijärjestelmät ja A2A** (`lesson-7-multi-agent-a2a/`): julkaise agentti avoimen
  Agent-to-Agent- (A2A-) protokollan kautta (`a2a_server.py`) ja käytä etäagenttia vertaisena
  (`a2a_client.py`). Validoitu toimivassa ympäristössä päästä päähän.
- **Tehtäväsuositusagentti** (`lesson-2-agent-development/task-recommendation-agent.py`):
  toteuttaa Lesson 1:n skenaarion 2 käyttäen GitHubin etä-MCP-palvelinta työkaluna.
- **Vektoritietovaraston määritysskripti** (`setup_vector_store.py`): luo ja täyttää vektoritietovaraston,
  josta työntekijähakuagentti on riippuvainen; (siihen viitattiin aiemmin, mutta se puuttui.).
- **CI-savukoe + staattinen tarkistusportti** (`.github/workflows/smoke-test-hosted-agent.yml`): yksi `static` työ suorittaa
  `py_compile` ja markdown-link-checkin jokaisessa PR:ssä/pushissa; yksi `smoke` AI Smoke Test -toiminnon
  käyttöönotettua isännöityä agenttia vastaan (OIDC, `workflow_dispatch`).
- **Esivaatimukset ja käyttöönotto-ohjeet** lisätty kaikkiin oppitunteihin ja juurihakemiston README-tiedostoon
  (Python 3.12+, `az login`, malliohjeet, kustannukset ja siivous).
- **Uusi keskeinen dokumentti**: `MIGRATION-GUIDE.md`.

### Muutokset
- **Brändiuudistus**: *Azure AI Foundry* → **Microsoft Foundry** koko kurssilla.
- **SDK-siirtymä** nykyiseen Microsoft Agent Framework -rajapintaan — esimerkeissä käytetään nyt
  `agent-framework` `1.2.0` yhdessä `FoundryChatClient` ja **Responses API**, korvaten
  aiemmat `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` käytännöt.
- **Lukitut riippuvuudet**: `requirements.txt` lukitsee nyt `agent-framework`, `agent-framework-foundry`
  ja siihen liittyvät paketit sen sijaan, että asennettaisiin versioimattomia esijulkaisuja, mikä tekee esimerkeistä toistettavia.
- **Ympäristömuuttujat** on yhdenmukaistettu tiedostoissa `deploy.py`, `agent.yaml`, `main.py` ja
  `.env.example` tiedostoissa.
- README-arkkitehtuurikaaviot ja agentin/skenaarioluettelo kirjoitettu uudelleen vastaamaan julkaistua koodia.

### Korjattu
- Korjattiin rikkinäinen juurihakemiston README-linkki Lesson 4 -oppituntiin (`lesson-4-agentdeployment`).
- Kirjoitettiin aiemmin tyhjän Lesson 3:n README-tiedosto (arvioinnit + havainnointi).
- Korvattiin vanhentunut `asyncio.get_event_loop().run_until_complete` malli
  oppimissuositusagentissa.

### Vanhentunut / Poistettu
- Poistettiin käytöstä poistuneiden **GPT-4o / GPT-4.1** mallien kaikki käyttö. Keskustelu- ja arviointiesimerkeissä käytetään nyt
  **gpt-5.1**; koodiesimerkeissä käytetään mallia **gpt-5-codex**.
- Dokumentoitiin, että **GitHub Models** poistuu käytöstä (30. heinäkuuta 2026); kurssi tukee kaikkia malleja
  Microsoft Foundryn kautta eikä ole riippuvainen GitHub Modelsista.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->