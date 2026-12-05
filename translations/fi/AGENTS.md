# AGENTS.md

Ohjeita tekoälykoodaajille (ja ihmiskontribuuttoreille), jotka työskentelevät tässä repossa. Jos olet
automatisoitu agentti tekemässä muutoksia täällä, lue tämä tiedosto ensin ja noudata sitä.

## Mikä tämä repositorio on

**Rakennetaan tekoälyagentteja alusta tuotantoon** on Microsoftin oppimiskurssi. Se opettaa kehittäjiä
suunnittelemaan, rakentamaan, arvioimaan, ottamaan käyttöön ja operoimaan tekoälyagentteja **Microsoft Foundryssä**
käyttäen **Microsoft Agent Frameworkia (MAF)**. Sisältö on järjestetty oppituntien sarjaksi, joista jokaisella on
`README.md` ja suoritettavat Python-esimerkit.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Päädokumentit: `README.md` (aloita tästä), `MIGRATION-GUIDE.md` (SDK:n siirtymisen yksityiskohdat), `CHANGELOG.md`.

## Kultaiset säännöt

1. **Älä koskaan tallenna salaisuuksia.** Vain `*.env.example` tiedostoja seurataan; todelliset `.env` tiedostot ovat
   git-ignorattuina. Älä kovakoodaa päätepisteitä, avaimia, tokeneita tai yhteysmerkkijonoja esimerkeissä tai dokumenteissa.
2. **Älä koske `translations/` tai `translated_images/` tiedostoihin.** Ne generoidaan automaattisesti
   käännöksen GitHub Actionin toimesta. Älä koskaan muokkaa niitä käsin; tee lähdemuutokset ylimmän tason oppitunnissa.
   vain tiedostot.
3. **Ei vanhentuneita malleja.** Käytä **`gpt-5.1`** chatille/arvioinnille ja **`gpt-5-codex`** koodaamiseen.
   Älä **ota käyttöön** `gpt-4o`-, `gpt-4.1`- tai mitään poistettuja malleja, äläkä käytä *GitHub-malleja*
   (poistuu käytöstä 30. heinäkuuta 2026) — kaikki mallit tarjotaan Microsoft Foundryn kautta.
4. **Käytä nykyistä SDK-rajapintaa.** Esimerkit kohdistuvat `agent-framework` (kiinnitetty `requirements.txt`)
   kanssa `FoundryChatClient` ja **Responses API:in**. Älä ota uudelleen käyttöön vanhempia
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` -malleja.
5. **Pidä terminologia ajan tasalla**: *Microsoft Foundry* (ei "Azure AI Foundry"), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Asetukset

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Vaatimukset: **Python 3.12+**, **Azure CLI** ja pääsy **Microsoft Foundry** -projektiin,
jossa on otettu käyttöön GPT-5-sarjan malli. Jokaisen oppitunnin README-lista sisältää omat esivaatimuksensa ja ympäristömuuttujat
se tarvitsee (katso oppitason `.env.example` tarvittaessa).

## Näytteiden suorittaminen

Useimmat oppitason 2 näytteet käynnistävät paikallisen **DevUI**-käyttöliittymän omalla portillaan (esimerkiksi 8090–8096); A2A
-palvelin oppitason 7 kohdalla kuuntelee porttia 9000. Tarkista kunkin näytteen docstring/README saadaksesi tarkan komennon
ja portin. Koska näytteet kutsuvat suorassa Foundryn päätepisteitä, ne tarvitsevat voimassa olevan `.env` ja `az login`.

## Muutosten validoiminen

Yksikkötestisarjaa ei ole; validointi on staattista + reaaliaikaista:

- **Staattinen portti (on läpäistävä ennen sitoumusta):** käännä jokainen näyte tavukoodiksi.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
 Windows PowerShellissä:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown-linkit:** CI:n `static` työ suorittaa `markdown-link-check`
  (asetukset: `.github/workflows/markdown-link-check-config.json`). Varmista, että uudet ulkoiset linkit
  toimivat (HTTP 200).
- **Savutesti:** `.github/workflows/smoke-test-hosted-agent.yml` suorittaa AI Savutestin toiminnon
  julkaistua isännöityä agenttia vastaan (`workflow_dispatch`, OIDC). Live-agenttien ajamiseen vaaditaan Azure-käyttöoikeus.

CI (`static` työ) löytää automaattisesti `.py` tiedostot, joten uudet näytteet kattautuvat muokkaamatta
työnkulkua. Älä tee sitoumusta koodiin, joka epäonnistuu `py_compile`.

## Sitoumustavat

- Kirjoita ytimekkäitä sitoumuksia selkein imperatiivisin viestein.
- Sisällytä yhteiskirjoittajan tiedot agentin avustamissa sitoumuksissa:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Älä sitoudu generoituihin välimuisteihin, virtuaaliympäristöihin tai `.env` tiedostoihin (kaikki gitin ignore-listalla).

## Missä tehdä erityisiä muutoksia

| Muutos | Paikka |
|--------|----------|
| Kurssin juoni / oppitexti | `lesson-*/README.md` (vain lähde — ei koskaan `translations/`) |
| Suoritettava koodi | `lesson-*/**.py`, `setup_vector_store.py` |
| Riippuvuudet | `requirements.txt` (pysy versioissa) |
| Ympäristömuuttujien dokumentaatio | `.env.example`, oppitason `.env.example` |
| CI / staattinen portti | `.github/workflows/` |
| Kurssin taidot AI-avustajille | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->