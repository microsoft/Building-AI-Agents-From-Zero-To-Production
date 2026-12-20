# Oppitunti 12: Agenttien valvonta tuotannossa (jäljitys, KQL, jatkuva arviointi)

> **Tila:** tarkistettu 10. joulukuuta 2026. Palvelinpuolen jäljitys on yleisesti saatavilla; asiakaspuolen
> jäljitys, jatkuva arviointi ja Evaluation Alerts ovat **(esikatselussa)**. Suoritetut vaiheet
> Microsoft Foundry -projektia vastaan **Mitä validoitiin**.

[Oppitunti 3](../lesson-3-agent-evals/README.md) opetti arvioimaan agentin ennen julkaisua ja
esitteli havainnoitavuuden. Tässä oppitunnissa käsitellään **julkaisun jälkeen**: saat selville, mitä oikeat käyttäjät
kokevat, kuinka nopeasti ja kuinka kalliisti, sekä heikkeneekö laatu ilman lokien manuaalista lukemista.

## Mitä opit

- Yhdistä työtilapohjainen **Application Insights -resurssi** Foundry-projektiin, jotta jokaisesta agentin suorituksesta syntyy jäljitystietoja.
- Lisää **asiakaspuolen jäljitys** (esikatselussa) jotta oma koodisi ja agentin suoritus jakavat saman jäljitystunnuksen.
- Tee telemetriasta kyselyjä **KQL:llä**: viimeisimmistä suorituksista, viiveprosenttipisteistä, virheprosentista, tokenien käytöstä ja kustannuksista.
- Liitä **jatkuvan arvioinnin sääntö** (esikatselussa) jotta otos reaaliaikaisista vastauksista pisteytetään automaattisesti, ja tarkastele sitten pisteitä.
- Tiedä, mitä `azd ai agent monitor` tekee (vain isännöidyille agenteille) ja miten hälytykset liittyvät asiaan.

## Edellytykset

- Oppitunnit 1–3 suoritettu; Microsoft Foundry -projekti, jossa on `gpt-5.1` käyttöönotto; `az login` valmis.
- Python 3.12+ ja `pip install -r requirements.txt` arkiston juuressa sekä
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- oikeudet luoda Application Insights -resurssi ja Log Analytics -työtila, **Log Analytics Reader -rooli**
  niissä kyselyjen suorittamista varten sekä **Foundry User -rooli** projektin hallitulle identiteetille (arviointisääntöjä varten).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ja täytä paikkamerkit.

## 1. Yhdistä Application Insights projektiin

Luo Log Analytics -työtila ja työtilapohjainen Application Insights -resurssi ja yhdistä ne sitten:
valitse Foundry-portaalissa **Operate > Admin** (tai **Build > Agents > Traces**) ja **Connect** Application Insights -resurssi. Palvelinpuolen jäljitystiedot kehotteista ja isännöidyistä agenteista alkavat sen jälkeen siirtyä automaattisesti;
koodia ei tarvitse lisätä.
Portaali tekee tämän yhdellä napsautuksella. Jos haluat skriptata sen, luo resurssit komennolla

ja lisää sitten projektin `az`-yhteys
luokalla `AppInsights` (yhteys on projektin aliresurssi ARM:ssa):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Lisää yhteysmerkkijono kohteeseen `.env` muodossa `APPLICATIONINSIGHTS_CONNECTION_STRING` ja komponentin ARM-tunnus muodossa
`APPINSIGHTS_RESOURCE_ID`. App Insights -resurssin luominen luo resurssiryhmääsi myös *Failure Anomalies* älykkään tunnistimen
hälytyssäännön; muista se, kun teet [siivouksen](#clean-up).

## 2. Luo agentti ja tuota jäljitystietoja

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (asiakaspuolen jäljitys **esikatselussa**) määrittää Azure Monitor -vientitoiminnon, esittää kolme
kysymystä projektin Responses-päätepisteen kautta ja tulostaa **jäljitystunnuksen**. Pyyntöjen on kuljettava
projektin päätepisteen kautta ja niiden on sisällettävä `agent_reference`, muuten jatkuva arviointi ei näe niitä.
Kehotteita ja vastauksia **ei** tallenneta, ellet välitä parametria `--record-content`; käytä sitä vain kehityksessä.
`--entra-auth` vie tiedot Entra-identiteetilläsi yhteysmerkkijonon avaimen sijaan (ei vahvistettu reaaliaikaisesti).

Telemetriatietojen ilmestyminen Application Insightsiin kestää muutaman minuutin. Odota kerran ja tee sitten kysely. Heti sen jälkeen, kun
yhdistät Application Insightsin, palvelulla voi kestää useita minuutteja alkaa reitittää palvelinpuolen jänteitä sinne:
reaaliaikaisessa tarkistuksessa kolme ensimmäistä heti yhdistämisen jälkeen lähetettyä suoritusta tuottivat vain asiakaspuolen jänteitä, ja
myöhemmin lähetetyt suoritukset tuottivat molempia. Jos palvelinpuolen jänteitä ei näy, lähetä lisää kysymyksiä hetken odotettuasi.

## 3. Tee telemetriasta kyselyjä KQL:llä

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Yllä olevat hinnat ovat paikkamerkkejä; käytä Foundryn hinnoittelusivun ajantasaisia lukuja.
Agenttien jänteet tallentuvat tauluun `dependencies` . Kyselyissä käytettävät kentät, jotka kaikki havaittiin reaaliaikaisessa suorituksessa:

| Kenttä `customDimensions` | Merkitys |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Mikä agentti ja versio tuotti jänteen |
| `gen_ai.request.model`, `gen_ai.response.model` | Pyydetty malli ja vastannut malli (vastauksessa on päivämääräpääte) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokenien määrä mallikutsua kohden `chat` jänteissä |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Jäljityksen yhdistäminen keskusteluun tai vastaukseen |

Kaksi asiaa yllättää ihmiset:

- **Jokainen suoritus näkyy kahdesti.** Palvelu tuottaa `invoke_agent <name>:<version>` ja asiakaspuolen jäljityksen ollessa käytössä
  prosessisi tuottaa `invoke_agent <name>`. Palvelun jänteellä on `gen_ai.agent.version`; suoritus-, määrä- ja
  virhekyselyt suodattavat niistä vain tuon yhden, jotta kukin suoritus lasketaan kerran.
- **Mallien nimissä on päivämääräpääte** (esimerkiksi `gpt-5.1-2025-11-13`), joten ryhmittele mallin, älä käyttöönoton nimen mukaan.

Reaaliaikaisessa suorituksessa havaittiin (3 kysymystä): `chat` p50 noin 1,7 s, palvelun `invoke_agent` p50 noin 2,5 s ja
266 syötetokenia sekä 505 tulostokenia. Virhekysely ei palauttanut rivejä, koska virheitä ei ollut. Työkalukutsun
virhekyselyt (`execute_tool`) kirjoitetaan samalla tavalla, mutta niitä ei **vahvistettu reaaliaikaisesti**: esittelyagentissa ei ole työkaluja.

## 4. Pisteytä reaaliaikainen liikenne jatkuvalla arvioinnilla (esikatselussa)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

Sääntö käynnistyy tapahtumasta `responseCompleted`, ottaa näytteen prosenttiosuudesta vastauksia (`--sampling-rate`) ja rajoittaa kustannuksia parametrilla
`--max-hourly-runs` (palvelun oletusarvo on 100 suoritusta tunnissa). Jokaisesta otokseen valitusta vastauksesta tulee yksi arviointi
suoritus, jonka arvioijat pisteyttävät (oletusarvoisesti: relevanssi, tehtävän noudattaminen, väkivalta). Käytä todellisessa
liikenteessä matalaa näytteenottotaajuutta. Eräs `scheduled` muunnelma (`--interval-hours`, `--max-traces`) pisteyttää viimeaikaiset jäljitystiedot ajastetusti; se on
**esikatselussa** eikä sitä ole **vahvistettu reaaliaikaisesti**.

Reaaliaikainen tulos: kolmesta vastauksesta syntyi kolme valmista suoritusta. Agentin oikein
hylkäämä aiheen vierestä oleva pyyntö sai relevanssista 1,0 pistettä eikä täyttänyt kyseistä kynnysarvoa. Tämä muistuttaa, että epäonnistumiset kannattaa lukea ennen kuin
ryhdyt toimiin: kieltäytyminen voi olla oikea toimintatapa.

**Mikä API?** Kurssissa käytetään `openai_client.evals.create` sekä `project_client.evaluation_rules.create_or_update`
koska juuri ne on dokumentoitu Learnin jatkuvaa arviointia käsittelevällä sivulla tällä hetkellä. OpenAI SDK tulostaa viestin,
`DeprecationWarning` jonka mukaan Evals API on vanhentunut, eikä Learn mainitse sitä. Tarkista sivu uudelleen
ennen kuin rakennat tämän varaan; tässä oppitunnissa ei arvata korvaavaa ratkaisua.

## 5. Seuraa reaaliaikaisia lokeja komennolla `azd ai agent monitor`

Jos käytössä on **isännöity** agentti (oppitunneilla 4, 5 ja 8) voit suoratoistaa säilön lokeja:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Tämä ei toimi tämän oppitunnin kehoteagentille. Liput tarkistettiin versiolla `azd ai agent monitor
--help` (azd agents 1.3.1) mutta komentoa ei **vahvistettu reaaliaikaisesti**.

## 6. Hälytykset ja koontinäyttö (mitä seuraavaksi)

Ei vahvistettu reaaliaikaisesti, paitsi että Application Insightsin luominen luo myös *Failure Anomalies* -hälytyssäännön.
Foundryn **Build > Agents > Monitor** -välilehdessä näkyvät toistuvat arvioinnit, ajastettu red teaming (esikatselussa)
ja Evaluation Alerts (esikatselussa). Omat KQL-kyselyt sisältävät Azure Monitorin hälytyssäännöt, esimerkiksi virheprosentin ylittäessä (annetun
kynnysarvon) ovat seuraava vaihe; luo ne kohdassa `kql_queries.py`.

## Mitä validoitiin

Validoitu 10. joulukuuta 2026 versioilla azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ja openai 3.63.0 reaaliaikaista projektia vasten:
resurssien ja projektin yhteyden luominen, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` sekä `errors` lopullinen suodatin kohteessa `gen_ai.agent.version`, tarkistettuna
molempien jännetyyppien raakaa lukumäärää vasten; `trace`, `latency` ja `tokens` aiemmalla suorituskerralla),
`create_evaluation_rule.py` (arvioijat, jatkuva, list, results, pause, resume, delete) ja siivous.
Kysely `errors` ei palauttanut rivejä, koska virheitä ei ollut, joten sen virhepolkua ei testattu reaaliaikaisesti.
**Ei vahvistettu reaaliaikaisesti:** ajastettu sääntö, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
työkalukutsujen virhekyselyt, hälytyssäännöt ja portaalin näkymät. Offline-testit kohteessa
`tests/test_production_monitoring.py` eivät tarvitse verkkoyhteyttä.

<a id="clean-up"></a>

## Siivous

Poista seuraavassa järjestyksessä. Ajastetut säännöt ensin, jotta niiden laskutus päättyy:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Vianmääritys

| Oire | Korjaus |
|---|---|
| Kyselyt eivät palauta rivejä | Odota muutama minuutti suorituksen jälkeen; tarkista aikaväli ja `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Hitaalla koneella aseta `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Arviointisuoritukset päättyvät epäonnistuneina | Kutsu agenttia projektin Responses-päätepisteen kautta ja sisällytä `agent_reference`. |
| Arviointisäännön käyttö estetään | Anna projektin hallitulle identiteetille **Foundry User -rooli** Foundry-resurssissa. |
| Kyselyn käyttö estetään | Lisää roolit **Log Analytics Reader** (ja Privileged Monitoring Data Reader suojattuja tauluja varten). |
| Kysely-API palauttaa HTTP 429 -virheen | Apuohjelma odottaa, kunnes rajoitus päättyy, ja yrittää uudelleen; pienennä aikaväliä. |
| Määrät näyttävät kaksinkertaisilta | Lasket asiakas- ja palvelujänteet; suodata kohteella `gen_ai.agent.version`. |

## Lähteet

- [Foundry-agenttien jäljityksen käyttöönotto](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Asiakaspuolen jäljitys (esikatselussa)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Jatkuva ja ajastettu arviointi (esikatselussa)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agenttien valvontakoontinäyttö](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Seuraavat vaiheet

- Käytä näitä signaaleja agentin parantamiseen [oppitunnilla 9](../../../lesson-9-agent-optimizer).
- Aseta julkaisut riippuvaisiksi arvioinneista ja julkaise turvallisesti [oppitunnilla 13](../../../lesson-13-agent-cicd).
- Ajasta toistuvia tai tapahtumapohjaisia suorituksia [oppitunnilla 10: rutiinit](../lesson-10-routines/README.md) (esikatselussa).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->