# AGENTS.md

Ohjeita tekoälykoodausagenteille (ja ihmisavustajille) jotka työskentelevät tässä repositoriossa. Jos olet
automaattinen agentti, joka tekee täällä muutoksia, lue tämä tiedosto ensin ja noudata sitä.

## Tietoa tästä repositoriosta

**Tekoälyagenttien rakentaminen alusta tuotantoon** on Microsoftin oppimiskurssi. Se opettaa kehittäjiä
suunnittelemaan, rakentamaan, arvioimaan, ottamaan käyttöön ja ylläpitämään tekoälyagentteja **Microsoft Foundryssa** käyttäen
**Microsoft Agent Frameworkia (MAF)**. Sisältö on järjestetty oppitunneiksi, joista jokaisessa on
`README.md` sekä suoritettavia Python-esimerkkejä.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Juurihakemiston dokumentaatio: `README.md` (aloita tästä), `MIGRATION-GUIDE.md` (SDK-siirtymän yksityiskohdat), `CHANGELOG.md`.

## Perussäännöt

1. **Älä koskaan tallenna salaisuuksia versionhallintaan.** Vain `*.env.example` tiedostoja seurataan versionhallinnassa; varsinaiset `.env` tiedostot ovat
   gitin ulkopuolelle rajattuja. Älä kovakoodaa päätepisteitä, avaimia, tunnuksia tai yhteysmerkkijonoja esimerkkeihin tai dokumentaatioon.
2. **Älä koske tiedostoihin `translations/` tai `translated_images/`.** Nämä luodaan automaattisesti
   käännösten GitHub Action -työnkululla. Älä koskaan muokkaa niitä käsin; tee lähdemuutokset vain ylätason oppituntien
   tiedostoihin.
3. **Älä käytä vanhentuneita malleja.** Käytä **`gpt-5.1`** chat-keskusteluun/arviointiin ja **`gpt-5-codex`** koodaukseen.
   Älä **ota** käyttöön `gpt-4o`, `gpt-4.1`, tai mitään käytöstä poistettua mallia, äläkä käytä *GitHub Modelsia*
   (poistui käytöstä 30. heinäkuuta 2026) — kaikkien mallien tarjoamiseen käytetään Microsoft Foundrya. Mallit poistuvat käytöstä
   [Learnin julkaistun aikataulun mukaisesti](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   10. joulukuuta 2026 tilanteen mukaan, `gpt-5-codex` poistuu käytöstä 17. maaliskuuta 2027 ja `gpt-5.1` 13. heinäkuuta 2027. Viikoittainen
   `check_model_lifecycle.py` ajo antaa varoituksen 180 päivää etukäteen ja epäonnistuu 60 päivää etukäteen. Kun näin käy, ota korvaava malli käyttöön, muuta oletusarvot,
   tiedostot, `.env.example` ja dokumentaatio yhdessä sekä toista `azure.yaml` oppituntien live-tarkistukset
   ennen yhdistämistä.
4. **Käytä SDK:n nykyistä rajapintaa.** Esimerkit käyttävät Agent Frameworkin komponenttipaketteja, joiden versiot on lukittu tiedostossa `requirements.txt`
   ja käyttävät `FoundryChatClient` sekä **Responses APIa**. Älä palauta käyttöön vanhempia
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` käytäntöjä.
5. **Käytä ajantasaista terminologiaa**: *Microsoft Foundry* (ei "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *omassa AKS-klusterissasi isännöity agentti (oma AKS, esikatselu)*.

## Käyttöönotto

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Vaatimukset: **Python 3.12+**, Azure CLI **Azure CLI**, sekä pääsy **Microsoft Foundry** projektiin
jossa on käyttöön otettu GPT-5-sarjan malli. Kunkin oppitunnin README-tiedostossa luetellaan sen omat ennakkoedellytykset ja ympäristömuuttujat,
joita se tarvitsee (katso oppitunnin `.env.example` kohta, jos sellainen on).

## Esimerkkien suorittaminen

Useimmat oppitunnin 2 esimerkit käynnistävät paikallisen **DevUI:n** omassa portissaan (esimerkiksi 8090–8096); oppitunnin 7 A2A
palvelin kuuntelee portissa 9000. Tarkista kunkin esimerkin docstringistä/ja README-tiedostosta täsmällinen komento
ja portti. Koska esimerkit kutsuvat käytössä olevia Foundry-päätepisteitä, ne tarvitsevat kelvollisen `.env` sekä `az login`.

## Muutosten validointi

Käytä [README-tiedoston validointikomentoja](./README.md#validate-the-samples).
Suorita kunkin Python-sopimustestisarjan testit sen omassa ympäristössä `requirements.txt`.

- **Staattisten tarkistusten on (läpäistävä ennen tallennusta versionhallintaan):** käännä jokainen esimerkki tavukoodiksi.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellissä:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-linkit:** CI tarkistaa kaiken lähdekoodin Markdownin lychee-työkalulla. Tarkista paikalliset ankkurit offline-tilassa
  ja julkiset linkit työkalulla `.github/lychee.toml`.
- **Offline-sopimustestit:** `tests/test_repository_contracts.py` epäonnistavat koonnin, jos azd
  `azure.yaml` viittaa puuttuvaan projektiin, aloituspisteeseen tai Dockerfileen, lukee muuttujan, jota mikään README tai
  `.env.example` ei dokumentoi, tai jos testisarja puuttuu CI-matriisista. Lisäksi ne etsivät lähdetiedostoista
  vanhentuneita malleja, vanhoja asiakasohjelmia, GitHub Models -päätepisteitä sekä aktiivisia tunnisteita tai salaisuuksia. Niiden
  viesteissä ilmoitetaan tiedosto ja sääntö, ei täsmäävää arvoa.
- **azd-määritykset ja dokumentoidut komennot:** CI-työ `manifests` asentaa azd-laajennukset, jotka on lueteltu tiedostossa
  ja suorittaa `.github/azd-extensions.txt`jokaisella `azd ai agent doctor --local-only` löytämällään `azure.yaml` komennolla
  tarkistukset, joilla validoidaan Markdown-esimerkit ja `python .github/scripts/check_azd_docs.py`GitHub Actionsin
  komentolohkot sellaisten komentojen, alikomentojen ja valitsimien varalta, joita asennetusta `run:` CLI:stä puuttuu. Pull requesteissa käytetään lukittuja azd- ja `azd` laajennusversioita; viikoittainen aikataulu suorittaa myös uusimman julkaisun
  joten ylävirran muutos tulee esiin ennen kuin se tavoittaa oppijat. Lisää
  riville ennen koodilohkoa, jos haluat jättää tarkoituksellisen esimerkin vanhentuneesta komennosta tarkistuksen ulkopuolelle. (`azd ext install
  microsoft.foundry`)Asenna paikallisesti samat laajennukset ja suorita sitten komentosarja repositorion juuresta.
  `docs-check: skip` Mallien elinkaari
  viikoittaisissa ajoissa ja manuaalisissa ajoissa
- **ei pull requesteissa, koska se lukee:** Microsoft Learnia (etsii kaikki mallien nimet, joita käytetään
  lähdetiedostoissa, ja vertaa niitä Learnin käytöstäpoistoaikatauluun. Se antaa varoituksen 180 päivää ennen käytöstäpoistoa ja epäonnistuu), `python .github/scripts/check_model_lifecycle.py` 60 päivää ennen käytöstäpoistoa tai kun malli on poistettu käytöstä. Kurssilla kielletyt mallit ohitetaan.
  Savukoe
  voi käynnistää olemassa olevan isännöidyn
- **oletuskehotteen tai hallitun testiympäristön käyttöönoton:** `.github/workflows/smoke-test-hosted-agent.yml` osoitteessa
  , OIDC (`workflow_dispatch` Pull request -tarkistukset eivät edellytä Azure-tunnistetietoja tai käyttöönottoja. AKS-isännöintiä käsittelevä oppitunti `main`Oppitunti 8).
  katetaan vain offline-tilassa: yksikkötesteillä ja
  (CI etsii automaattisesti) tiedostot ja `azd ai agent doctor --local-only`.

määritykset, joten uudet esimerkit katetaan ilman, että `.py` työnkulkua tarvitsee muokata. Uusi testisarja `azure.yaml` sen
kansion viereen tarvitsee yhden merkinnän (matriisiin; sopimustesti epäonnistuu, kunnes merkintä lisätään. Älä tallenna versionhallintaan koodia, joka ei läpäise `tests/` Sitoumusten käytännöt `requirements.txt`) Tee rajattuja committeja, joiden viestit ovat selkeitä ja käskymuotoisia.
`python-samples` Lisää agentin avustuksella tehtyihin committeihin toinen tekijä -merkintä:
`py_compile`.

## - Älä tallenna versionhallintaan luotuja välimuisteja, virtuaaliympäristöjä tai

- tiedostoja
- kaikki gitin ulkopuolelle rajattuja
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
Mihin tiettyjä muutoksia tehdään `.env` Muutos (Sijainti).

## Kurssin kerronta

| oppitunnin teksti | vain lähdetiedostoissa — älä koskaan |
|--------|----------|
| Suoritettava koodi / Riippuvuudet | `lesson-*/README.md` (tiedostoissa `translations/`) |
| pidä versiot lukittuina | `lesson-*/**.py`, `setup_vector_store.py` |
| . Dependabot avaa ryhmitellyt viikoittaiset päivitykset; yhdistä ne vain, jos kurssin validointityönkulku läpäistään | `requirements.txt` Ympäristömuuttujien dokumentaatio (, oppituntikohtainen)CI |
| staattisten tarkistusten portti | `.env.example`Tekoälyavustajien kurssitaidot `.env.example` |
| Location / static gate | `.github/workflows/` |
| Kurssin taidot tekoälyavustajille | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->