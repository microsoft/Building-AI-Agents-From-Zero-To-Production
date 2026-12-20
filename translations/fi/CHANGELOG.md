# Muutosloki

Kaikki merkittävät muutokset tuotteeseen **Building AI Agents from Zero to Production** on dokumentoitu täällä.

Muoto perustuu julkaisuun [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tämä kurssi on jatkuvasti kehittyvä opetussuunnitelma eikä versioitu ohjelmistopaketti, joten merkinnät on ryhmitelty
muutosten julkaisuajankohdan eikä semanttisen versionumeron mukaan.

## 11. joulukuuta 2026

- Julkisen kehityssäilön peruskuva päivitettiin versioon
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, ja kurssin
  Python 3.12 -suoritusympäristö sekä eksplisiittinen pääversion kiinnitys säilytettiin.
- Lisättiin CI-kattavuus, joka rakentaa koko kehityssäilön, suorittaa sen asennuskomennon,
  tarkistaa riippuvuudet ja suorittaa juuritason testisarjan muuna kuin root- `vscode` käyttäjänä.
  Offline-sopimustesti estää kuvapäivityksiä muuttamasta Python-versiota huomaamatta
  ilman, että kurssin CI-matriisia päivitetään.

## 10. joulukuuta 2026

- Lisättiin [Lesson 8: Hosted Agents on Your Own AKS Cluster](./lesson-8-hosted-agents-on-aks/README.md)
  -oppitunti **esiversion** omaa AKS-klusteria käyttävää vaihtoehtoa varten. Siinä käsitellään, milloin vaihtoehto kannattaa valita, yhteistä käyttö-
  mallia ja identiteettejä sekä esiversion rajoituksia (mukaan lukien se, ettei lähdekoodia voi ottaa käyttöön, joten tarvitaan
  konttikuva), verkotusta ja käyttöoikeuksia sekä käyttöönoton, kutsumisen ja valvonnan
  läpikäynti. Mukana on konttipohjainen esimerkkiagentti, jossa on `azure.yaml` , joka käyttää
  `agentHosting`, sekä offline- `aks_preflight.py` työkalu, joka tarkistaa AKS-klusterin vastaavan
  dokumentoidut vaatimukset. Mukana on uusi `aks-hosted-agents` taito ja offline-testit. Esimerkkiagentti ja sen
  konttikuva testattiin käytössä olevassa `gpt-5.1` käyttöönotossa AKS:n ulkopuolella.
  Klusterin valmistelu, käyttöönotto AKS:ään ja valvonta noudattavat Microsoft Learnin ja virallisen
  esimerkin ohjeita, eikä niitä ole suoritettu päästä päähän, sillä ne edellyttävät esiversion mahdollistavaa tilausta ja
  maksullisia Kata-solmuja.
- Lisättiin [tallennettuihin kehotteisiin perustuvan agentin ja Microsoft Copilot -harnessin harjoitus](./lesson-2-agent-development/saved-agents/README.md).
  Oppijat voivat vertailla versioitua kehoteominaisuutta, esiversion harnessia, jossa on keskustelukohtainen
  tiedostotyötila, sekä aiemmin käytössä ollutta isännöityä Python-suoritusympäristöä. Harness-esimerkki sallii tiedostojen lukemisen/ja kirjoittamisen
  ottamatta käyttöön komentotulkin komentoja, verkkosisällön hakua tai aliagentteja.
- Suoritettavat esimerkit päivitettiin yhteensopiviin, kiinnitettyihin SDK-komponentteihin. DevUI-rekisteröinti,
  vektorivaraston indeksointi, arvioinnin syötteet, isännöity käyttöönotto, ChatKit-keskustelujen toisto,
  todennettu Toolboxin etsintä sekä A2A-pyyntöjen/ja vastausten käsittely korjattiin.
- Laajennettiin [kurssin CI:tä](./README.md#validate-the-samples) tavukäännöksestä ja muuttuneiden dokumenttien
  linkeistä ajonaikaisiin sopimustesteihin, frontend-tarkistuksiin, Lesson 4:n isännöidyn agentin
  ja Lesson 8:n AKS-agentin käynnistäviin konttirakennuksiin, azd-määritysten tarkistuksiin ja kaikkeen ylläpidettyyn Markdowniin.
  Pull requestit ja viikoittaiset ajot eivät tarvitse Azure-tunnistetietoja. Erillisessä manuaalisessa savutestissä voidaan
  testata olemassa olevaa isännöityä, oletusarvoista kehote- tai hallittua harness-käyttöönottoa. GitHub Actions
  -työnkulut tarkistetaan actionlintillä, mukaan lukien Lesson 13:n käyttöönotto- ja arviointimallit.
  Ensimmäisessä GitHubissa suoritetussa ajossa löytyi kaksi virhettä, joita paikallisissa ajoissa ei havaittu: lychee 0.24 pakkasi
  arkistonsa uudelleen, joten linkkitarkistin päivitettiin versioon `lychee-action` 2.9.0, ja konttitarkistukset
  yrittävät nyt yhteyttä uudelleen kaikkien yhteysvirheiden jälkeen, sillä Linuxin Docker nollaa julkaistuun porttiin tulevan yhteyden
  ennen kuin kontin sisällä oleva palvelin alkaa kuunnella.
- Laajennettiin Dependabotin toiminta GitHub Actionsin lisäksi seitsemään kiinnitettyyn Python-vaatimusjoukkoon, ChatKit-
  frontend-osaan ja konttien peruskuviin. Päivitykset ryhmitellään viikoittaisiin pull requesteihin seitsemän päivän
  viiveen jälkeen, jotta kurssin validointityönkulku ehtii testata ne ennen yhdistämistä.
- Vahvistettu työkaluketju päivitettiin versioihin **azd 1.40.2** ja **Foundry agents extension 1.3.1**
  (aiempien versioiden sijaan `1.0.0-beta.22`). Pull requesteissa testataan nämä kiinnitetyt versiot. Viikoittaisessa ajossa testataan myös
  azd:n uusin versio ja `azd ext install microsoft.foundry`, joka on oppitunneilla
  opetettu asennustapa, joten uusi upstream-julkaisu havaitaan ennen kuin se tavoittaa oppijat. Asennus-
  `microsoft.foundry` paketti ei sisällä Beta evaluations -laajennusta
  (`azure.ai.evaluations`, jota käyttävät `azd ai eval`) eikä Beta dataset -laajennusta
  (`azure.ai.dataset`, jota käyttävät `azd ai dataset`); niitä tarvitsevilla oppitunneilla laajennukset asennetaan erikseen.
  Puhdasasennuksen ajo osoitti, että Lesson 9:n siivousohjeiden dataset-komennot eivät läpäisseet
  dokumentaatiotarkistusta, ennen kuin laajennuksen versio kiinnitettiin.
- Lisättiin offline-testit tietovaraston sopimusten tarkistamiseen (`tests/test_repository_contracts.py`). CI:n
  tarkistuksen ajaminen tarkoituksella rikkinäisellä manifestilla osoitti, ettei se `azd ai agent doctor --local-only` tarkista
  koodin käyttöönoton aloituspisteen olemassaoloa, joten testeissä tarkistetaan kunkin azd-määrityksen projektikansio,
  aloituspiste, Dockerfile ja dokumentoidut muuttujat. Testit epäonnistuvat myös, jos testisarjaa ei ole
  kytketty CI:hin, ja etsivät lähteistä käytöstä poistettuja malleja, vanhoja asiakasohjelmia sekä aktiivisia tunnisteita tai salaisuuksia.
  Jokaisen säännön toiminta varmistettiin rikkomuksella, joka lisättiin testiaineistoon; havaittua arvoa ei tulostettu.
- Lisättiin dokumentaatiotarkistus, `.github/scripts/check_azd_docs.py`, joka selvittää `azd` komennot
  Markdown-esimerkeissä ja GitHub Actionsin `run:` lohkoissa asennetun CLI:n `--help`mukaisesti ja epäonnistuu
  tuntemattoman alikomennon tai lipun kohdalla. Tarkistus suoritetaan CI:ssä laajennusversioilla, jotka on kiinnitetty
  `.github/azd-extensions.txt`, sekä viikoittain uusinta julkaisua vasten, joten uudelleennimetty lippu havaitaan
  ennen kuin oppija törmää siihen. Viimeisessä paikallisessa ajossa tyhjässä azd-määrityksessä, jossa oli vain
  kiinnitetyt laajennukset, tarkistettiin 337 komentoa (64 eri) ilman vanhentuneita komentoja. Aiempi koeajo
  kuuden tarkoituksella lisätyn virheen dokumentista ilmoitti niistä kaikista.
- Mallien elinkaari dokumentoitiin ja lisättiin viikoittainen tarkistus. Microsoft Learn ilmoittaa, että `gpt-5-codex` käytöstä poistuu
  17. maaliskuuta 2027 ja että `gpt-5.1` käytöstä poistuu 13. heinäkuuta 2027, joten juuritason README ja `AGENTS.md` ilmoittavat nyt nämä päivämäärät ja
  kertovat, miten siirtyä uudempaan malliin. `.github/scripts/check_model_lifecycle.py` lukee Learnin
  käytöstäpoistoaikataulun, etsii kaikki lähteissä mainitut mallit ja varoittaa 180 päivää ennen käytöstäpoistoa sekä
  epäonnistuu 60 päivää ennen sitä. Tarkistus suoritetaan viikoittain, ei pull requestien yhteydessä. Kurssin mallit
  eivät muutu, ja niiden käytöstä on edelleen tehtävä päätös ennen näitä päivämääriä.
- Lesson 1–7 testattiin käytössä olevassa Microsoft Foundry -projektissa (`gpt-5.1`) ja havaitut ongelmat korjattiin.
  Lesson 7:n asiakasohjelma lukee nyt A2A Agent Cardin ennen palvelimen kutsumista, eikä palvelin enää
  toista lopullista vastausta. Lesson 4:n isännöidyn agentin ensimmäisessä käytännön savutestissä saatiin vastaus
  aiheesta poikkeavaan pyyntöön, joten sen toimintaohjeita tarkennettiin ja koko savutestisarja läpäistään nyt. Yhtä
  Lesson 2:n esimerkkiä, joka tarvitsee henkilökohtaisen GitHub-tunnuksen, ei ajettu, eikä Lesson 5:n omien
  tallennus- ja ominaisuusisäntäpalvelimen vaiheita testattu käytössä.
- Lisättiin [Lesson 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (esiversio), johon sisältyy
  arviointiin perustuva optimointi- ja ehdokkaiden tarkastelusykli. Käytössä ollut voittaja paransi mitattua
  pistemäärää mutta ylisovitti pienen aineiston, joten oppitunti edellyttää erillistä arviointia ennen käyttöä.
- Lisättiin [Lesson 10: Routines](./lesson-10-routines/README.md) (esiversio), joka sisältää ajastetut ja
  tapahtumien käynnistämät agenttiajot, ajohistorian, elinkaaren hallinnan ja siivouksen. Kertaluonteisia ja viiden minuutin
  cron-rutiineja testattiin käytössä; tapahtumien käynnistämät polut on dokumentoitu mutta niitä ei ole varmennettu.
- Lisättiin [Lesson 11: Voice Agents](./lesson-11-voice-agents/README.md), joka käsittelee yleisesti saatavilla olevaa hallittua puhepolkua
  sekä reaaliaikaisuuden, puhelintoimintojen ja niihin liittyvien ominaisuuksien esiversiorajoja. Kirjoitetun tekstin ja WAV-
  asiakasohjelmat testattiin käytössä; puhdas `azd deploy` ja mikrofonisyöte ovat edelleen varmentamatta.
- Lisättiin [Lesson 12: Production Monitoring](./lesson-12-production-monitoring/README.md), jossa käsitellään
  Application Insights -jäljityksiä, KQL:ää ja jatkuvaa arviointia. Lopulliset suodatetut ajo-, määrä- ja
  virhekyselyt ajettiin uudelleen käytössä, ja ne laskevat palvelinpuolen agenttijäljet vain kerran.
- Lisättiin [Lesson 13: CI/ja CD agenteille](./lesson-13-agent-cicd/README.md), joka sisältää GitHub Actions -mallit
  offline-pull request -tarkistuksiin, staging-ympäristön savutesteihin, arviointirajoihin, julkaisuun ja palautukseen.
  Komennot toistettiin väliaikaisessa projektissa; GitHubissa suoritettavaa ajoa eikä
  `azd pipeline config` suoritettu.
- Lisättiin [Lesson 14: Memory and Skills](./lesson-14-memory-and-skills/README.md) (esiversio), jossa käsitellään
  keskustelujen välistä muistia, käyttäjien eristämistä, muistin poistamista ja versioituja uudelleenkäytettäviä taitoja. SDK:n
  työnkulut testattiin käytössä; `azd ai skill` CLI-toimintoja ei ole varmennettu.

## 2. joulukuuta 2026

### Lisättiin
- **Agenttityypin valinta** Lesson 1:ssä: Foundry-kehoteagentit, puhepohjaiset kehoteagentit ja isännöidyt agentit;
  suorat Responses API -kutsut; Microsoft 365 Copilotin deklaratiiviset ja mukautetun moottorin agentit; sekä
  Microsoft Copilot -harness suoritusympäristönä, ei erillisenä agenttityyppinä.
- Lesson 4–7:ään lisättiin lyhyet selitykset siitä, miksi Developer Onboarding Agent käyttää isännöityä
  agenttia, miten työkalupakit kattavat eri agenttityypit ja miten sisäänrakennetut aliagentit eroavat verkotetuista A2A-vertaisagenteista.
- Lesson 5:een lisättiin tuotantoympäristöjen vertailu, suoritusympäristön hallinnan tarkistuslistakohta ja skenaarioiden luokitteluharjoitus
  sekä ajantasaiset lähdelinkit jokaiseen oppituntiin.

### Muutettiin
- Päivitys validoitiin Microsoftin dokumentaatiota vasten **2. joulukuuta 2026**. Microsoftin
  Copilot-harness Foundryssa on edelleen **(esiversiossa)**, ja valittavissa vain luontivaiheessa; se ei tue
  omaa mallia eikä sitä suositella tuotantokäyttöön.
- Copilot Studion päivityksen **(esiversio)**, erotettiin: se luo uuden harness-agentin
  vakioagentista, kun taas Foundryssa suoritusympäristö valitaan vain luontivaiheessa.
- Vanhoja ohjeita korjattiin: **Azure AI User → Foundry User**, ilmainen/aina päällä oleva jäljitys →
  erikseen määritettävä telemetria, josta voi aiheutua kuluja; siirtymä kesken → jo
  siirretty esimerkki; ja Code Interpreter -väitteet → toimitettu, vain malliin perustuva koodiesimerkki.
- Yksityinen verkotus erotettiin perus-/vakio-tallennusvaihtoehdosta: oman virtuaaliverkon käyttö
  tukee molempia. Hosted Agentin ja Capability Hostin välinen ero säilytettiin.
- Aiemmat Toolbox SDK -otteet merkittiin historiallisiksi tai havainnollistaviksi, ja niihin lisättiin linkki ajantasaiseen hallinta-
  ohjeistukseen muuttamatta koodiesimerkkejä tai kiinnitettyjä riippuvuuksia. Siirto-oppaaseen täsmennettiin, että siinä
  esitetään heinäkuun SDK-allekirjoitukset eikä nykyisiä riippuvuusversioita.
- Juuritason README:n tulevia isännöintivaihtoehtoja koskeva paikkamerkki korvattiin agenttityyppien yleiskatsauksella, ja
  GitHub Modelsin käytöstäpoisto-ohjeet muutettiin menneeseen aikamuotoon.
- Siirretyt ChatKit- ja A2A-resurssilinkit korjattiin, Learnin MCP-dokumentaatioon lisättiin linkki ohjelmallisen
  päätepisteen sijaan ja Lesson 4:stä poistettiin olematon toteutussuunnitelman kohta.

### Vanhentunut / Poistettiin
- **Foundryn deklaratiiviset työnkulut (esiversiosta) 1. joulukuuta 2026.** Käytä koodipohjaista
  orkestrointia Microsoft Agent Frameworkilla isännöidyssä agentissa. Tämä ei tarkoita Agent
  Frameworkin työnkulkujen poistumista. Katso [palvelun siirto-ohjeet](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` on edelleen heinäkuun 2026 SDK-viite, ei palvelumuutoksen opas.

## 13. heinäkuuta 2026

### Lisättiin
- **Julkiseen jakamiseen tarkoitetun tietovaraston siistiminen** — parannettiin tietoturvaa `.gitignore` erillisillä osioilla, jotka käsittelevät
  Python- / muistikirjoja, / salaisuuksia ja / käyttöjärjestelmiä (sekä ympäristötiedostojen eri versioita `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), ja samalla säilytettiin kaikki `*.env.example`
  versionhallinnassa. Lisättiin tämä `CHANGELOG.md`, `AGENTS.md` osallistujan/agenttiopas ja kurssin taito-
  tiedostot.

### Muutettiin
- Tietovarasto valmisteltiin julkista jakamista varten: henkilökohtaiset ja käytössä olevan ympäristön tunnisteet siivottiin
  (julkaistuista dokumenteista, mukaan lukien tili-, projekti-, resurssiryhmä- ja identiteettinimet) , ja sisäinen
  modernisointi-/puuteanalyysiraportti siirrettiin pois tietovarastosta (; sen oppijoille tarkoitettu yhteenveto on tässä
  muutoslokissa).

## [2026 Foundry modernisation]

Kattava tekninen, terminologinen ja opetussuunnitelman päivitys, joka yhdenmukaistaa kurssin
**Microsoft Foundry 2026** -alustan kanssa. Katso `MIGRATION-GUIDE.md` kooditason siirron yksityiskohdat.

### Lisättiin
- **Lesson 5 – Production Hosted Agents** (`lesson-5-hosted-agents-production/`): Hosted Agents ja
  Capability Hosts, oman Cosmos DB:n käyttäminen / tallennukseen, / AI Search, muisti ja keskusteluketjujen pysyvä tallennus,
  Hosted MCP:n hyväksyntätyönkulut sekä hallinnan tarkistuslista.
- **Lesson 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): määritä työkalut kerran ja hallitse niitä
  keskitetysti; lisäksi suoritettava esimerkki työkalujen käyttämisestä (`toolbox_agent.py`) työkalupakissa
  yhden MCP-päätepisteen kautta.
- **Lesson 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): tuo agentti saataville avoimen
  Agent-to-Agent- (A2A-) protokollan kautta (`a2a_server.py`) ja käytä etäagenttia vertaisagenttina
  (`a2a_client.py`). Varmennettu käytössä päästä päähän.
- **Tehtäväsuositusagentti** (`lesson-2-agent-development/task-recommendation-agent.py`):
  toteuttaa oppitunnin 1 skenaarion 2 käyttäen GitHubin etä-MCP-palvelinta työkaluna.
- **Vektorivaraston määritysskripti** (`setup_vector_store.py`): luo ja täyttää vektorivaraston
  jonka varassa työntekijähakuagentti toimii (joka oli mainittu aiemmin mutta puuttui).
- **CI-smoke-testi + staattinen tarkistusportti** (`.github/workflows/smoke-test-hosted-agent.yml`): yksi `static` työ suorittaa
  `py_compile` ja markdown-link-check tarkistaa jokaisen PR:n/push-tapahtumassa; toinen `smoke` työ suorittaa AI Smoke Test
  -toiminnon käyttöönotetulla isännöidyllä agentilla (OIDC-todennus, `workflow_dispatch`).
- **Edellytykset ja määritysohjeet** lisätty jokaiseen oppituntiin ja juurihakemiston README-tiedostoon
  (Python 3.12+, `az login`malliohjeet, kustannukset ja siivous).
- **Uusi keskeinen dokumentti**: `MIGRATION-GUIDE.md`.

### Muutokset
- **Brändin vaihto**: *Azure AI Foundry* → **Microsoft Foundry** koko kurssilla.
- **SDK-siirtymä** nykyiseen Microsoft Agent Framework -rajapintaan — esimerkeissä käytetään nyt
  `agent-framework` `1.2.0` käyttäen `FoundryChatClient` sekä **Responses APIa**, aiempien
  varhaisten `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mallien sijaan.
- **Kiinnitetyt riippuvuudet**: `requirements.txt` kiinnittää nyt versiot `agent-framework`, `agent-framework-foundry`
  ja niihin liittyvät paketit sen sijaan, että asennettaisiin versiolukitsemattomia ennakkoversioita, joten esimerkit ovat toistettavissa.
- **Ympäristömuuttujat** yhtenäistetty seuraavissa: `deploy.py`, `agent.yaml`, `main.py` ja
  `.env.example` tiedostot.
- README-tiedoston arkkitehtuurikaaviot ja agenttien/skenaarioluettelo kirjoitettiin uudelleen vastaamaan toimitettua koodia.

### Korjattu
- Korjattiin rikkinäinen juurihakemiston README-tiedostosta Lesson 4 -oppituntiin johtava linkki (`lesson-4-agentdeployment`).
- Laadittiin aiemmin tyhjänä ollut Lesson 3 -oppitunnin README-tiedosto (arvioinnit ja havainnoitavuus).
- Korvattiin vanhentunut `asyncio.get_event_loop().run_until_complete` malli
  oppimissuositusagentissa.

### Vanhentunut / Poistettu
- Poistettiin kaikki käytöstä poistuneen mallin käyttö: **GPT-4o / GPT-4.1** mallit. Keskustelu- ja arviointiesimerkeissä käytetään nyt mallia
  **gpt-5.1**; koodiesimerkeissä käytetään mallia **gpt-5-codex**.
- Dokumentoitiin, että **GitHub Models** poistuu käytöstä (30. heinäkuuta 2026); kurssilla käytetään kaikkia malleja
  Microsoft Foundryn kautta, eikä kurssi ole riippuvainen GitHub Modelsista.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->