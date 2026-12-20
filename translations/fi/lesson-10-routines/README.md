# Oppitunti 10: Suorita agentteja aikataulun tai tapahtuman perusteella rutiinien avulla (esikatselu)

> **Esikatselu.** Rutiinit ja `azd ai routine` -laajennus ovat esikatseluvaiheessa ja voivat muuttua. Tämä oppitunti tarkistettiin Microsoft Learnin ja käytössä olevan palvelun perusteella 10. joulukuuta 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Tähän asti olet käynnistänyt jokaisen agentin suorituksen itse. A **rutiini** ohjaa Microsoft Foundrya kutsumaan agenttia puolestasi, kun käynnistin laukeaa: tiettyyn aikaan, cron-aikataulun mukaan tai tapahtuman saapuessa. Tässä oppitunnissa luot pienen ”standup-yhteenvedon” tekevän agentin, suoritat sen kertaluonteisella rutiinilla ja cron-rutiinilla, tarkastelet suorituksia ja poistat kaiken.

## Mitä on validoitu

| Osa-alue | Tila |
|------|--------|
| Offline-testit (`tests/test_routines.py`): YAML-skeema, cron-aikataulun vähimmäisväli, apulogiikka, README-komennot, ei tunnisteita | Läpäisevät paikallisesti; CI suorittaa ne jokaisessa pull requestissa |
| Agentin ja rutiinien luominen Python SDK:lla; kertaluonteinen rutiini ja `*/5` cron-rutiini käynnistyivät ja suoritettiin loppuun; `enable`, `disable`, `dispatch`, `list`, `delete` | Suoritettiin käytössä olevassa palvelussa 10. joulukuuta 2026 |
| `azd ai routine create --file`, `show`, `delete` | Suoritettiin käytössä olevassa palvelussa. `list` palautti arvon ”No routines found”, vaikka rutiineja oli olemassa; käytä SDK:ta `list` (katso [Vianmääritys](#troubleshooting)) |
| Agentin vastauksen lukeminen rutiinin suorituksessa | **Ei vahvistettu.** Suoritustietue sisältää `response_id`, mutta sen hakeminen Responses API:sta palautti testissämme 404-virheen |
| Tapahtumakäynnistimet (`github_issue`, Teams `custom`) | **Ei suoritettu.** Ne edellyttävät GitHub- tai Teams-yhteyttä; ne kuvataan vain Learnin tietojen perusteella |
| `azd ai routine update`, ja `create` sekä `--trigger/--at/--time-zone` valitsimilla | **Ei suoritettu käytössä olevassa palvelussa** |

## Oppimistavoitteet

- Selitä, mikä rutiini on ja mitä se ei ole.
- Valitse käynnistin (kertaluonteinen, toistuva tai tapahtumapohjainen) ja huomioi sen rajoitukset.
- Kirjoita rutiini YAML-tiedostona tai luo se komentoriviltä tai Pythonilla.
- Lue suoritushistoria, keskeytä rutiini ja **poista se** jotta se lakkaa kuluttamasta tokeneita.

## Edellytykset

- Oppitunnit 1–2 (kehotteeseen perustuva agentti) ja isännöidyssä tapauksessa [Oppitunti 4](../lesson-4-agentdeployment/README.md) sekä [Oppitunti 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry -projekti, jossa on `gpt-5.1` käyttöönotto tuetulla [alueella](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ei UK West, Switzerland West, Japan West, UAE North eikä Norway East).
- Projektin **Foundry User** rooli (tai sitä korkeampi rooli) .
- Python 3.12 tai uudempi, Azure CLI (`az login`) ja Azure Developer CLI (`azd`) rutiinilaajennuksella: `azd ext install azure.ai.routines`.

> **Kustannukset.** Rutiini käynnistyy toistuvasti, ja jokainen käynnistys suorittaa mallin, kunnes poistat rutiinin. Poista jokainen luomasi rutiini. Osio [Siivoa resurssit](#clean-up) kannattaa pitää mielessä alusta alkaen, ei vasta lopuksi.

## 1. Mikä rutiini on

Rutiini on tallennettu sääntö: **yksi käynnistin** sekä **yksi toiminto**. Kun käynnistin laukeaa, Foundry kutsuu agenttiasi tallentamallasi syötteellä. Rutiini ei ole:

| Se ei ole | Miksi |
|-----------|-----|
| A2A [A2A](../lesson-7-multi-agent-a2a/README.md) -kutsu | A2A:ssa yksi agentti kutsuu toista, ja sinä odotat. Rutiinilla ei ole kutsujaa: myöhemmin kutsun tekee alusta. |
| CI-työ tai cron omalla koneellasi | Se suoritetaan Foundryssa agentin tunnistetiedoilla, vaikka kannettava tietokoneesi olisi sammutettuna. |
| Isännöidyn agentin oma silmukka | Isännöity agentti suorittaa koodisi, kun sitä kutsutaan. Rutiini päättää, *milloin* se kutsutaan. Vain isännöidyille agenteille tarkoitettu muistutustyökalu sallii agentin ajastaa itsensä. |

### Käynnistimet

| Käynnistin `type` | Laukeaa | Rajoitukset |
|----------------|-------|--------|
| `schedule` | Viiden kentän cron-lausekkeen mukaan | Suoritusten välillä on oltava vähintään 5 minuuttia (palvelu hylkää `*/2 * * * *`); `time_zone` vaadittu (IANA- tai Windows-nimi) |
| `timer` | Kerran ISO 8601 -aikana, jossa on UTC-poikkeama | Kertaluonteinen; ei toistu |
| `github_issue` | Kun issue avataan tai suljetaan | Edellyttää GitHub-yhteyttä, omistajaa, säilöä ja `issue_event` |
| `custom` (Teams) | Uuden kanavaviestin yhteydessä | Edellyttää Teams-yhteyttä ja kanavan tietoja |

### Toiminto, syöte ja tunnistetiedot

- Toiminto on `invoke_agent_responses_api` (Responses-protokolla) tai `invoke_agent_invocations_api`. Määritä kohde täsmälleen toisella näistä `agent_name` tai `agent_endpoint_id`. Kehote- ja isännöidyt agentit toimivat; työnkulkuagentit eivät.
- `input` on se, mitä agentti vastaanottaa. Tapahtumakäynnistimissä tapahtuman hyötykuorma korvaa sen.
- Oletusarvoisesti rutiini suoritetaan **agentin tunnistetiedoilla**. `authorization.identity: creator` suorittaa sen sinun tunnistetiedoillasi, mutta tämän voi määrittää vain rutiinia luotaessa.
- Epäonnistuneet käynnistykset yritetään uudelleen (enintään 5 kertaa). Suoritus merkitään valmiiksi, kun agentin päätepiste hyväksyy kutsun 2xx-tilakoodilla, ei silloin, kun agentti saa työnsä valmiiksi.

### YAML-tiedosto vai komentorivi?

| Käytä | Kun |
|-----|------|
| YAML-tiedosto (`--file`, tai `manage_routines.py create FILE`) | Helppo tarkastella ja toistaa, sopii lähdekoodinhallintaan |
| Valitsimet (`azd ai routine create --trigger ...`) | Nopea kokeilu |

**Kenttien nimet vaihtelevat työkalun mukaan.** Tiedostoissa [`routines/`](../../../lesson-10-routines/routines) käytetään camelCase-nimiä `azd` odottaa (`cronExpression`, `timeZone`, `agentName`). `azd` hylättiin snake_case muodossa `--file` testissämme. REST API ja Python SDK käyttävät snake_case (`cron_expression`), joten `manage_routines.py` muuntaa ne puolestasi.

## 2. Luo kohdeagentti

Esimerkkiagentti sisältää vain ohjeet: se muuttaa muutaman muistiinpanon kolmen kohdan standup-yhteenvedoksi. Määritä päätepiste ja luo sitten agentti.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Esikatsele rutiinia lähettämättä sitä

`--dry-run` validoi tiedoston (cronin vähimmäisvälin, aikavyöhykkeen, yhden käynnistimen ja yhden agenttikentän) ja tulostaa SDK:n rungon. Mitään ei luoda.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Suorita kerran viiden minuutin kuluttua

`--run-in-minutes` korvaa tiedoston paikkamerkkipäivän UTC-ajalla, joka on ”nyt plus N minuuttia”.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Heti luomisen jälkeen `runs` näyttää jo yhden suorituksen, `Running` vaiheessa `queued`. Tarkista uudelleen ajan kuluttua: sen tilaksi tulee `Finished` / `completed`, ja sillä on `attempt_source` `timer_delivery`, yksi `response_id` ja yksi `task_id`. Testissämme suoritus päättyi noin sekunti käynnistysajan jälkeen.

Käynnistä rutiini tarvittaessa komennolla `dispatch`; syöte koskee vain tätä suoritusta:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Suorita aikataulun mukaan ja keskeytä sitten

Luo arkipäivisin suoritettava rutiini, luettele se ja poista se sitten käytöstä sekä ota se uudelleen käyttöön. Käytöstä poistettu rutiini ei koskaan käynnisty.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Kaksi `*.disabled.yaml` tiedostoa näyttävät komennolla `enabled: false`luodut rutiinit: perjantain yhteenveto sekä yksi, jossa käytetään `authorization.identity: creator`. Luo ne käytöstä poistettuina, lue ne komennolla `show`ja ota käyttöön vain tarvittaessa.

## 6. Sama onnistuu komennolla `azd`

`azd` lukee samat tiedostot. Komennot tarvitsevat projektin päätepisteen (`-p`, tai `azd ai project set`) sisäänkirjautuneen `az` istunnon. Hitaalla koneella ensimmäinen kutsu voi epäonnistua kirjautumisvirheeseen, kunnes Azure CLI:n tunnistevälimuisti on täytetty; suorita `az account get-access-token` kerran ja yritä uudelleen.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Valitsimet sopivat nopeisiin kokeiluihin, esimerkiksi `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Käynnistimen tyyppi, toiminnon tyyppi ja käynnistyksen tunnistetiedot voi määrittää vain luomisen yhteydessä; `update` muuttaa loput. Suorita `azd ai routine create --help` nähdäksesi täydellisen luettelon.

<a id="clean-up"></a>

## Siivoa resurssit

Poista **ensin rutiinit ja sitten agentti**. Jäljelle jäänyt rutiini jatkaa käynnistymistä, vaikka agenttia ei enää ole, tai kuluttaa tokeneita, jos agentti on edelleen olemassa. Nimet, joita ei koskaan luotu, ilmoittavat yksinkertaisesti ”not found”.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` pitäisi näyttää, ettei sinulla ole mitään, ennen kuin poistat agentin.

## Testaa offline-osat

Suorita seuraava komento säilön juuresta: `python -m unittest discover -v -s tests -p test_routines.py`. Se ei tarvitse Azure-käyttöoikeuksia.

<a id="troubleshooting"></a>

## Vianmääritys

| Oire | Syy ja korjaus |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-väli on alle 5 minuuttia. Käytä arvoa `*/5` tai pidempää väliä. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Annoit `azd` luontikomennolle snake_case tiedoston. Käytä camelCase-muotoa tai luo se komennolla `manage_routines.py`. |
| `azd` epäonnistuu virheeseen `AzureDeveloperCLICredential: exit status 1` | Hidas `az` tunnisteiden haku. Suorita `az account get-access-token` kerran ja yritä uudelleen. |
| `azd ai routine list` ilmoittaa ”No routines found” | Havaittiin versiossa 1.0.0, vaikka palvelussa oli rutiineja. Käytä komentoa `python manage_routines.py list`. |
| Kertaluonteinen rutiini ei koskaan käynnisty | `at` on menneisyydessä, siitä puuttuu UTC-poikkeama tai rutiini on poistettu käytöstä. |
| 404 haettaessa suorituksen `response_id` | Havaittiin testissämme; lue suoritustietue komennolla `runs` sen sijaan. |
| Käyttöoikeusvirhe | Tarvitset projektiin Foundry User -roolin tai sitä korkeamman roolin. |

## Seuraavat vaiheet

- Seuraa rutiinien suorituksia, kustannuksia ja virheitä [Oppitunti 12: tuotannon valvonta](../lesson-12-production-monitoring/README.md).
- Vertaa agenttien välisiin kutsuihin [Oppitunti 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Lähteet

- [Agenttien suorittaminen rutiinien avulla (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Muistutustyökalu isännöidyille agenteille (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->