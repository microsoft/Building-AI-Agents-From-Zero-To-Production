# AGENTS.md

Ohjeita tekoälykoodausagenteille (ja ihmisille, jotka osallistuvat) tähän repositorioon. Jos olet
automaattinen agentti, joka tekee täällä muutoksia, lue tämä tiedosto ensin ja noudata sen ohjeita.

## Mikä tämä repositorio on

**Building AI Agents from Zero to Production** on Microsoftin oppimiskurssi. Se opettaa kehittäjiä
suunnittelemaan, rakentamaan, arvioimaan, julkaisemaan ja käyttämään tekoälyagentteja **Microsoft Foundryssa** käyttäen
**Microsoft Agent Frameworkia (MAF)**. Sisältö on järjestetty oppituntien sarjaksi, joista jokaisessa on
`README.md` ja suoritettavia Python-esimerkkejä.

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

Juuren dokumentaatio: `README.md` (aloita tästä), `MIGRATION-GUIDE.md` (SDK-siirtymän yksityiskohdat), `CHANGELOG.md`.

## Keskeiset säännöt

1. **Älä koskaan tallenna salaisuuksia versionhallintaan.** Vain `*.env.example` tiedostoja seurataan; varsinaiset `.env` tiedostot ovat
   git-ignorattuja. Älä kirjoita päätepisteitä, avaimia, tunnuksia tai yhteysmerkkijonoja kovakoodattuina esimerkkeihin tai dokumentaatioon.
2. **Älä muokkaa tiedostoja `translations/` tai `translated_images/`.** Nämä luodaan automaattisesti
   käännösten GitHub Actionilla. Älä koskaan muokkaa niitä käsin; tee lähdemuutokset vain ylimmän tason oppituntien
   tiedostoihin.
3. **Ei vanhentuneita malleja.** Käytä **`gpt-5.1`** keskusteluihin/arviointiin ja **`gpt-5-codex`** koodaukseen.
   Älä **ota** käyttöön `gpt-4o`, `gpt-4.1`, tai mitään käytöstä poistettua mallia, äläkä käytä *GitHub Modelsia*
   (poistui käytöstä 30. heinäkuuta 2026) — kaikki mallit tarjotaan Microsoft Foundryn kautta. Mallit poistuvat käytöstä
   [Learnin julkaistun aikataulun](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   mukaan 10. joulukuuta 2026; `gpt-5-codex` poistuu käytöstä 17. maaliskuuta 2027 ja `gpt-5.1` 13. heinäkuuta 2027. Viikoittainen
   `check_model_lifecycle.py` ajoitus varoittaa 180 päivää etukäteen ja epäonnistuu 60 päivää etukäteen. Kun näin käy, ota käyttöön
   korvaava malli, muuta oletusarvot, `.env.example` tiedostot `azure.yaml` ja dokumentaatio yhdessä sekä toista
   oppituntien toimivuustarkistukset ennen yhdistämistä.
4. **Käytä nykyistä SDK-rajapintaa.** Esimerkit käyttävät Agent Frameworkin komponenttipaketteja, joiden versiot on lukittu tiedostossa `requirements.txt`
   käyttäen `FoundryChatClient` ja **Responses APIa**. Älä palauta käyttöön vanhempia
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` käytäntöjä.
5. **Pidä terminologia ajan tasalla**: *Microsoft Foundry* (ei ”Azure AI Foundry”), *Microsoft Agent
   Framework*, *isännöidyt agentit*, *toimintokykyisännät*, *Microsoft Toolbox*, *MCP / isännöity MCP*, *A2A*,
   *omassa AKS-klusterissasi isännöity agentti (oma AKS, esiversio)*.

## Käyttöönotto

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Vaatimukset: **Python 3.12+**, Azure CLI **Azure CLI**, käyttöoikeus **Microsoft Foundry** projektiin
ja käyttöön otettu GPT-5-sarjan malli. Kunkin oppitunnin README-tiedostossa luetellaan sen omat edellytykset ja ympäristömuuttujat,
joita se tarvitsee (katso oppituntikohtainen `.env.example` jos sellainen on).

## Esimerkkien suorittaminen

Useimmat oppitunnin 2 esimerkit käynnistävät paikallisen **DevUI-käyttöliittymän** omassa portissaan (esimerkiksi 8090–8096); oppitunnin 7 A2A
palvelin kuuntelee portissa 9000. Tarkista kunkin esimerkin dokumentaatiomerkkijonosta/ja README-tiedostosta tarkka komento
ja portti. Koska esimerkit kutsuvat Foundryn aktiivisia päätepisteitä, ne tarvitsevat kelvollisen `.env` ja `az login`.

## Muutosten validointi

Käytä [README-tiedoston validointikomentoja](./README.md#validate-the-samples).
Suorita kunkin Python-sopimustestisarjan testit sen omassa ympäristössä `requirements.txt`.

- **Staattisten tarkistusten portti (on läpäistävä ennen tallennusta):** käännä jokainen esimerkki tavukoodiksi.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  Windows PowerShellissä:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-linkit:** CI tarkistaa kaiken lähdekoodin Markdownin lychee-työkalulla. Tarkista paikalliset ankkurit offline-tilassa
  ja julkiset linkit komennolla `.github/lychee.toml`.
- **Offline-tilassa suoritettavat sopimustestit:** `tests/test_repository_contracts.py` epäonnistuttavat koontiversion, jos azd
  `azure.yaml` viittaa puuttuvaan projektiin, käynnistystiedostoon tai Dockerfileen, lukee muuttujan, jota mikään README tai
  `.env.example` ei dokumentoi, tai jos testisarja puuttuu CI-matriisista. Lisäksi ne etsivät lähteistä
  käytöstä poistettuja malleja, vanhoja asiakasohjelmia, GitHub Models -päätepisteitä sekä aktiivisia tunnisteita tai salaisuuksia. Niiden
  virheilmoituksissa mainitaan tiedosto ja sääntö, ei löydetty arvo.
- **azd-määritykset ja dokumentoidut komennot:** CI-työ `manifests` asentaa azd-laajennukset, jotka on lueteltu tiedostossa
  tiedostossa `.github/azd-extensions.txt`suorittaa komennon `azd ai agent doctor --local-only` jokaiselle `azure.yaml` löytämälleen kohteelle ja suorittaa komennon
  jokaiselle löytämälleen kohteelle `python .github/scripts/check_azd_docs.py`, joka tarkistaa Markdown-esimerkit ja
  GitHub Actionsin `run:` estää komennot, joiden `azd` komennot, alikomennot ja valitsimet puuttuvat asennetusta
  CLI:stä. Pull-pyynnöissä käytetään lukittuja azd- ja
  laajennusversioita; viikoittainen ajastus käyttää myös uusinta julkaisua (`azd ext install
  microsoft.foundry`), jotta ylävirran muutos havaitaan ennen kuin se ehtii oppijoille. Lisää
  `docs-check: skip` riviä edeltävälle riville, jos haluat jättää käytöstä poistetun komennon tarkoituksellisen esimerkin tarkistuksen ulkopuolelle.
  Asenna paikallisesti samat laajennukset ja suorita sitten komentosarja repositorion juuresta.
- **Mallien elinkaari:** viikoittaisessa ajastuksessa ja manuaalisissa suorituksissa (ei pull-pyynnöissä, koska se lukee
  Microsoft Learnistä), `python .github/scripts/check_model_lifecycle.py` kaikki lähteissä käytetyt mallien nimet
  ja vertaa niitä Learnin käytöstäpoistoaikatauluun. Se varoittaa 180 päivää ennen käytöstäpoistoa ja epäonnistuu
  60 päivää ennen käytöstäpoistoa tai mallin poistuttua käytöstä. Kurssilla kielletyt mallit ohitetaan.
- **Savukoe:** `.github/workflows/smoke-test-hosted-agent.yml` voi käynnistää olemassa olevan isännöidyn
  oletuskehotteen tai hallitun testikehikon käyttöönoton (`workflow_dispatch` käytössä `main`, OIDC).
  Pull-pyyntöjen tarkistukset eivät vaadi Azure-tunnistetietoja tai käyttöönottoja. AKS-isännöintiä käsittelevä oppitunti
  (Oppitunti 8) katetaan vain offline-tilassa: yksikkötestit ja `azd ai agent doctor --local-only`.

CI löytää automaattisesti `.py` tiedostot ja `azure.yaml` määritykset, joten myös uudet esimerkit katetaan ilman työnkulun muokkaamista. Uusi testisarja
Uusi testisarja (kansiossa `tests/` olevan tiedoston vieressä tarvitsee yhden merkinnän `requirements.txt`) matriisissa; sopimustesti epäonnistuu, kunnes merkintä lisätään. Älä tallenna koodia, joka epäonnistuu
`python-samples` sopimustestissä.
`py_compile`.

## Commit-käytännöt

- Tee rajattuja commiteja, joilla on selkeät, käskymuotoiset viestit.
- Lisää agentin avustamien commitien loppuun yhteiskirjoittajan tunnistetiedot:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Älä tallenna luotuja välimuisteja, virtuaaliympäristöjä tai `.env` tiedostoja (kaikki git-ignorattuja).

## Mihin tietyt muutokset tehdään

| Muutos | Sijainti |
|--------|----------|
| Kurssin sisältö / oppituntien teksti | `lesson-*/README.md` (vain lähde — ei koskaan `translations/`) |
| Suoritettava koodi | `lesson-*/**.py`, `setup_vector_store.py` |
| Riippuvuudet | `requirements.txt` tiedostot (pidä versiot lukittuina). Dependabot avaa ryhmiteltyjä päivityksiä viikoittain; yhdistä ne vain, jos kurssin validointityönkulku läpäistään |
| Ympäristömuuttujien dokumentaatio | `.env.example`, oppituntikohtainen `.env.example` |
| CI / staattisten tarkistusten portti | `.github/workflows/` |
| Tekoälyavustajien kurssitaidot | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->