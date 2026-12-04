# Muutokset

Kaikki merkittävät muutokset teokseen **Building AI Agents from Zero to Production** on dokumentoitu tässä.

Muoto perustuu [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Tämä kurssi on elävä opetussuunnitelma, ei versioitu ohjelmistopaketti, joten merkinnät on ryhmitelty
muutosten julkaisuajankohdan mukaan eikä semanttisen versionumeron mukaan.

## 13. heinäkuuta 2026

### Lisätty
- **Arkiston siisteys julkista jakelua varten** — vahvistettu `.gitignore` omalla
  Python / muistiinpanot / salaisuudet / OS-osastolla (env-tiedostovariantit, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), samalla kun kaikki `*.env.example`
  jäljitetään. Lisätty `CHANGELOG.md`, `AGENTS.md` -kontribuuttori/agenttiopas ja kurssitaitotiedostot.


- Valmisteltu arkisto julkista jakelua varten: pyyhitty pois henkilökohtaiset ja live-ympäristön tunnisteet
  (tili-, projekti-, resurssiryhmä- ja identiteettinimet) julkaistuista dokumenteista, ja siirretty arkiston
  ulkopuolelle sisäinen modernisointi-/katveanalyysiraportti (sen opiskelijalähtöinen tiivistelmä löytyy tästä
  muutostiedostosta).




Täydellinen tekninen, termistö- ja opintosuunnitelman päivitys, joka sovittaa kurssin
**Microsoft Foundry 2026** -alustaan. Katso `MIGRATION-GUIDE.md` kooditason migraatiotiedot.

### Lisätty
- **Luku 5 – Tuotantoon sijoitetut agentit** (`lesson-5-hosted-agents-production/`): Hosted Agents vs
  Capability Hosts, tuo oma Cosmos DB / Storage / AI Search, muistin ja säikeen pysyvyys,
  Hosted MCP -hyväksyntätyönkulut ja hallintalistat.
- **Luku 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): määritä työkalut kerran ja hallitse niitä
  keskitetysti, plus ajettava kulutusnäyte (`toolbox_agent.py`), joka tavoittaa toolboxin
  yhden MCP-päätepisteen kautta.
- **Luku 7 – Multi-Agent & A2A** (`lesson-7-multi-agent-a2a/`): avaa agentti avoimen
  Agent-to-Agent (A2A) -protokollan (`a2a_server.py`) kautta ja kuluta kaukoagenttia vertaisena
  (`a2a_client.py`). Todennettu reaaliajassa päästä päähän.
- **Tehtäväsuositusagentti** (`lesson-2-agent-development/task-recommendation-agent.py`):
  toteuttaa Luvun 1 skenaarion 2 käyttäen GitHub-kauko-MCP-palvelinta työkaluna.
- **Vektorivaraston asennusskripti** (`setup_vector_store.py`): luo ja täyttää vektorivaraston,
  johon employee-search agentti perustuu (aiemmin viitattu, mutta puuttui).
- **CI-savu + staattinen portti** (`.github/workflows/smoke-test-hosted-agent.yml`): `static` työn suorittaa
  `py_compile` ja markdown-link-check jokaisella PR/pushilla; `smoke` työ suorittaa AI-savutestin
  toiminnon asennettua hosted agenttia vastaan (OIDC, `workflow_dispatch`).
- **Edellytykset ja asennusohjeet** lisätty jokaiseen lukuun ja juurihakemiston README:hen
  (Python 3.12+, `az login`, malliohjeistus, kustannukset & siivous).
- **Uusi lippulaivadokumentti**: `MIGRATION-GUIDE.md`.

### Muutettu
- **Brändimuutos**: *Azure AI Foundry* → **Microsoft Foundry** koko kurssilla.
- **SDK-migraatio** nykyiseen Microsoft Agent Framework -rajapintaan — esimerkit nyt käyttävät
  `agent-framework` `1.2.0` yhdessä `FoundryChatClient` ja **Responses API:n** kanssa, korvaten
  aikaisemmat `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` -mallit.
- **Kiinnitetyt riippuvuudet**: `requirements.txt` kiinnittää nyt `agent-framework`, `agent-framework-foundry`
  ja niihin liittyvät paketit, sen sijaan että asentaisi kiinnittämättömiä esijulkaisuversioita, tehden näytteistä toistettavissa olevia.
- **Ympäristömuuttujat** yhdenmukaistettu `deploy.py`, `agent.yaml`, `main.py` ja
  `.env.example` tiedostoissa.
- README:n arkkitehtuurikaaviot ja agentti/skenaariohakemisto uudelleenkirjoitettu vastaamaan julkaistua koodia.

### Korjattu
- Korjattu rikki mennyt root-README-linkki Lukuun 4 (`lesson-4-agentdeployment`).
- Kirjoitettu aiemmin tyhjä Luku 3 README (arvioinnit + havaittavuus).
- Korvattu vanhentunut `asyncio.get_event_loop().run_until_complete` -malli
  learning-recommendation agentissa.

### Vanhentunut / Poistettu
- Poistettu kaikki käytöt lopetetuille **GPT-4o / GPT-4.1** -malleille. Chat- ja arviointinäytteet käyttävät nyt
  **gpt-5.1**; koodinäytteet käyttävät **gpt-5-codex**.
- Dokumentoitu, että **GitHub Models** lopetetaan (30. heinäkuuta 2026); kurssi palvelee kaikkia malleja
  Microsoft Foundryn kautta eikä riipu GitHub Modelsista.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->