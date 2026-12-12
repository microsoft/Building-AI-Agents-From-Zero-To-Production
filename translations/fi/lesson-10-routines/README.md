# Oppitunti 10: Agenttien suorittaminen aikataulun tai tapahtuman perusteella rutiineilla (esikatselu)

> **Esikatselu.** Rutiinit ja `azd ai routine` laajennus ovat esikatselussa ja voivat muuttua. Tämä oppitunti tarkistettiin Microsoft Learn -palvelua ja käytössä olevaa palvelua vasten 10. joulukuuta 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Tähän mennessä olet käynnistänyt jokaisen agentin suorituksen itse. **Rutiini** määrittää Microsoft Foundryn käynnistämään agentin puolestasi, kun laukaisin aktivoituu: tiettynä ajankohtana, cron-aikataulun mukaisesti tai tapahtuman saapuessa. Tässä oppitunnissa rakennat pienen "standup-yhteenvedon" tekevän agentin, suoritat sen kertakäyttöisellä rutiinilla ja cron-rutiinilla, tarkastelet suorituksia ja poistat kaiken.

## Mikä on vahvistettu

| Osa | Tila |
|------|--------|
| Offline-testit (`tests/test_routines.py`): YAML-skeema, cron-aikataulun vähimmäisväli, apufunktioiden logiikka, README-komennot, ei tunnisteita | Paikallisesti läpäisty; CI suorittaa testit jokaisessa pull requestissa |
| Agentin ja rutiinien luominen Python SDK:lla; sekä kertakäyttöinen rutiini että `*/5` cron-rutiini käynnistyivät ja valmistuivat; `enable`, `disable`, `dispatch`, `list`, `delete` | Suoritettu käytössä olevassa palvelussa 10. joulukuuta 2026 |
| `azd ai routine create --file`, `show`, `delete` | Suoritus käytössä olevassa palvelussa. `list` palautti "No routines found", vaikka rutiineja oli olemassa; käytä SDK:ta `list` (katso [Vianmääritys](#troubleshooting)) |
| Agentin vastauksen lukeminen rutiinin suorituksessa | **Ei vahvistettu.** Suoritustietue sisältää `response_id`, mutta sen noutaminen Responses API:sta palautti testissämme 404-virheen |
| Tapahtumakäynnistimet (`github_issue`, Teams `custom`) | **Ei suoritettu.** Ne edellyttävät GitHub- tai Teams-yhteyttä; ne kuvataan vain Learn-ohjeiden perusteella |
| `azd ai routine update`, ja `create` lippujen `--trigger/--at/--time-zone` avulla | **Ei suoritettu käytössä olevassa palvelussa** |

## Oppimistavoitteet

- Selitä, mikä rutiini on ja mikä se ei ole.
- Valitse laukaisin (kertakäyttöinen, toistuva tai tapahtuma) ja huomioi sen rajoitukset.
- Kirjoita rutiini YAML-tiedostoksi tai luo se komentoriviltä tai Pythonilla.
- Tarkastele suoritushistoriaa, keskeytä rutiini ja **poista se** jotta se lakkaa kuluttamasta tokeneita.

## Edellytykset

- Oppitunnit 1–2 (kehotepohjainen agentti) ja isännöityä tapausta varten [Oppitunti 4](../lesson-4-agentdeployment/README.md) ja [Oppitunti 5](../lesson-5-hosted-agents-production/README.md).
- Microsoft Foundry -projekti, jossa on `gpt-5.1` käyttöönotto tuetulla [alueella](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (ei UK West, Switzerland West, Japan West, UAE North eikä Norway East).
- Projektissa sinulla on oltava vähintään **Foundry User** -rooli (tai sitä korkeampi rooli) .
- Python 3.12 tai uudempi, Azure CLI (`az login`) ja Azure Developer CLI (`azd`) sekä routines-laajennus: `azd ext install azure.ai.routines`.

> **Kustannukset.** Rutiini käynnistyy toistuvasti, ja jokainen käynnistyskerta suorittaa mallin, kunnes poistat rutiinin. Poista kaikki luomasi rutiinit. Osion [Siivous](#clean-up) on oltava mielessäsi ensimmäisenä, ei viimeisenä.

## 1. Mikä rutiini on

Rutiini on tallennettu sääntö: **yksi laukaisin** sekä **yksi toiminto**. Kun laukaisin aktivoituu, Foundry kutsuu agenttiasi tallentamallasi syötteellä. Rutiini ei ole:

| Se ei ole | Miksi |
|-----------|-----|
| A2A [-](../lesson-7-multi-agent-a2a/README.md) kutsu | A2A:ssa yksi agentti kutsuu toista, kun odotat. Rutiinilla ei ole kutsujaa: kutsujana on alusta myöhemmin. |
| CI-työ tai cron omalla koneellasi | Se suoritetaan Foundryssa agentin identiteetillä, vaikka kannettava tietokoneesi olisi sammutettuna. |
| Isännöidyn agentin oma silmukka | Isännöity agentti suorittaa koodiasi, kun sitä kutsutaan. Rutiini päättää, *milloin* agenttia kutsutaan. Vain isännöidyille agenteille tarkoitettu muistutustyökalu antaa agentin ajastaa toiminnon itse. |

### Laukaisimet

| Laukaisin `type` | Aktivoituu | Rajoitukset |
|----------------|-------|--------|
| `schedule` | Viiden kentän cron-lausekkeen perusteella | Suoritusten välillä on oltava vähintään 5 minuuttia (palvelu hylkää `*/2 * * * *`); `time_zone` pakollinen (IANA- tai Windows-aikavyöhykkeen nimi) |
| `timer` | Kerran, ISO 8601 -aikana UTC-poikkeaman kanssa | Kertaluonteinen; ei toistu |
| `github_issue` | Kun ongelma avataan tai suljetaan | Edellyttää GitHub-yhteyttä, omistajaa, tietovarastoa ja `issue_event` |
| `custom` (Teams) | Uuden kanavaviestien perusteella | Edellyttää Teams-yhteyttä ja kanavan tietoja |

### Toiminto, syöte ja identiteetti

- Toiminto on `invoke_agent_responses_api` (Responses-protokolla) tai `invoke_agent_invocations_api`. Määritä kohde täsmälleen toisella seuraavista: `agent_name` tai `agent_endpoint_id`. Kehote- ja isännöidyt agentit toimivat; työnkulkuagentit eivät.
- `input` on agentin vastaanottama sisältö. Tapahtumakäynnistimissä tapahtumakuorma korvaa sen.
- Oletusarvoisesti rutiini suoritetaan **agentin identiteetillä**. `authorization.identity: creator` suorittaa sen sinun nimissäsi, mutta tämän voi määrittää vain rutiinia luotaessa.
- Epäonnistuneita lähetyksiä yritetään uudelleen (enintään viisi kertaa). Suoritus merkitään valmiiksi, kun agentin päätepiste hyväksyy kutsun 2xx-tilakoodilla, ei silloin, kun agentti saa työnsä valmiiksi.

### YAML-tiedosto vai komentorivi?

| Käytä | Milloin |
|-----|------|
| YAML-tiedosto (`--file`, tai `manage_routines.py create FILE`) | Tarkasteltavissa, toistettavissa ja tallennettavissa lähdekoodinhallintaan |
| Liput (`azd ai routine create --trigger ...`) | Nopea kokeilu |

**Kenttien nimet vaihtelevat työkalun mukaan.** Tiedostot kohteessa [`routines/`](../../../lesson-10-routines/routines) käyttävät camelCase-nimiä `azd` odottaa (`cronExpression`, `timeZone`, `agentName`). `azd` hylättiin snake_case muodossa `--file` testissämme. REST API ja Python SDK käyttävät snake_case (`cron_expression`), joten `manage_routines.py` muuntaa ne puolestasi.

## 2. Luo kohdeagentti

Esimerkkiagentti sisältää vain ohjeet: se muuntaa muutaman muistiinpanon kolmen kohdan standup-yhteenvedoksi. Määritä päätepiste ja luo sitten agentti.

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

`--dry-run` validoi tiedoston (cron-aikataulun vähimmäisvälin, aikavyöhykkeen, yhden laukaisimen ja yhden agenttikentän) ja tulostaa SDK-pyynnön rungon. Mitään ei luoda.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Suorita kerran viiden minuutin kuluttua

`--run-in-minutes` korvaa tiedoston paikkamerkkipäivämäärän UTC-ajalla, joka on "nyt plus N minuuttia".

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

Heti luomisen jälkeen `runs` näyttää jo yhden suorituksen, `Running` vaiheessa `queued`. Tarkista se uudelleen ajan kuluttua: sen tilaksi tulee `Finished` / `completed`, ja mukana ovat `attempt_source` `timer_delivery`, `response_id` sekä `task_id`. Testissämme suoritus päättyi noin sekunnin kuluttua käynnistysajasta.

Käynnistä rutiini tarvittaessa komennolla `dispatch`; syöte koskee vain tätä suoritusta:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Suorita aikataulun mukaan ja keskeytä sitten

Luo arkipäiville tarkoitettu rutiini, luettele se ja poista se sitten käytöstä ja ota uudelleen käyttöön. Käytöstä poistettu rutiini ei koskaan käynnisty.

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

Kaksi `*.disabled.yaml` tiedostoa esittelevät komennolla luotuja rutiineja `enabled: false`: perjantain yhteenveto ja toinen, joka käyttää `authorization.identity: creator`. Luo ne käytöstä poistettuina, lue ne komennolla `show`, ja ota käyttöön vain tarvittaessa.

## 6. Sama komentorivillä `azd`

`azd` lukee samat tiedostot. Komennot tarvitsevat projektin päätepisteen (`-p`, tai `azd ai project set`) sekä kirjautuneen `az` istunnon. Hitaalla koneella ensimmäinen kutsu voi epäonnistua kirjautumisvirheeseen, kunnes Azure CLI:n tunnusvälimuistiin tallentuu tunniste; suorita `az account get-access-token` kerran ja yritä uudelleen.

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

Liput sopivat nopeisiin kokeiluihin, esimerkiksi `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Laukaisimen tyyppi, toiminnon tyyppi ja lähetyksen identiteetti voidaan asettaa vain luotaessa; `update` muuttaa loput. Suorita `azd ai routine create --help` nähdäksesi koko luettelon.

## Siivous

Poista **ensin rutiinit ja sitten agentti**. Jäljelle jäänyt rutiini jatkaa käynnistymistä agentille, jota ei enää ole, tai kuluttaa tokeneita, jos agentti on edelleen olemassa. Nimet, joita ei koskaan luotu, ilmoittavat yksinkertaisesti "not found".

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

`list` ei pitäisi näyttää mitään sinulle kuuluvaa ennen agentin poistamista.

## Testaa offline-osat

Suorita komento tietovaraston juuresta: `python -m unittest discover -v -s tests -p test_routines.py`. Azure-yhteyttä ei tarvita.

## Vianmääritys

| Oire | Syy ja korjaus |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron-väli on alle 5 minuuttia. Käytä arvoa `*/5` tai pidempää väliä. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Annoit `azd` luontikomennolle snake_case tiedoston. Käytä camelCasea tai luo se komennolla `manage_routines.py`. |
| `azd` epäonnistuu virheellä `AzureDeveloperCLICredential: exit status 1` | Hidas `az` tunnuksen nouto. Suorita `az account get-access-token` kerran ja yritä sitten uudelleen. |
| `azd ai routine list` ilmoittaa "No routines found" | Tämä havaittiin versiossa 1.0.0, vaikka palvelussa oli rutiineja. Käytä komentoa `python manage_routines.py list`. |
| Kertakäyttöinen rutiini ei koskaan käynnisty | `at` on menneisyydessä, siitä puuttuu UTC-poikkeama tai rutiini on poistettu käytöstä. |
| 404 haettaessa suorituksen `response_id` | Tämä havaittiin testissämme; lue suoritustietue kohteesta `runs` sen sijaan. |
| Käyttöoikeusvirhe | Tarvitset projektiin vähintään Foundry User -roolin. |

## Seuraavat vaiheet

- Seuraa rutiinien suorituksia, kustannuksia ja virheitä kohteessa [Oppitunti 12: tuotannon valvonta](../lesson-12-production-monitoring/README.md).
- Vertaa agenttien välisiin kutsuihin oppitunnissa [Oppitunti 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Lähteet

- [Agenttien suorittaminen rutiineilla (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Isännöityjen agenttien muistutustyökalu (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->