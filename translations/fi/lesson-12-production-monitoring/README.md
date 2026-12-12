# Oppitunti 12: Agenttien valvonta tuotannossa (jäljitys, KQL, jatkuva arviointi)

> **Tila:** tarkistettu 10. joulukuuta 2026. Palvelinpuolen jäljitys on yleisesti saatavilla; asiakaspuolen
> jäljitys, jatkuva arviointi ja Evaluation Alerts ovat **(esikatseluversiossa)**. Suoritetut vaiheet
> reaaliaikaista Microsoft Foundry -projektia vasten on lueteltu kohdassa **Mitä on validoitu**.

[Oppitunti 3](../lesson-3-agent-evals/README.md) opetti arvioimaan agentin ennen julkaisua ja
esitteli havainnoitavuuden. Tässä oppitunnissa käsitellään **julkaisun jälkeen**: saat selville, mitä oikeat käyttäjät
kokevat, kuinka nopeasti ja kalliisti se toimii sekä heikkeneekö laatu – ilman lokien lukemista käsin.

## Mitä opit

- Yhdistä työtilaan perustuva **Application Insights** -resurssi Foundry-projektiin, jotta jokaisesta agentin suorituksesta syntyy jäljitystietoja.
- Lisää **asiakaspuolen jäljitys** (esikatseluversiossa) jotta oma koodisi ja agentin suoritus jakavat saman jäljityksen tunnuksen.
- Tee telemetriatiedoista kyselyitä **KQL:llä**: viimeisistä suorituksista, viiveprosenttipisteistä, virhetasosta, tunnusten käytöstä ja kustannuksista.
- Liitä **jatkuvan arvioinnin sääntö** (esikatseluversiossa) jotta osa reaaliaikaisista vastauksista pisteytetään automaattisesti, ja tarkastele sitten pisteitä.
- Tiedä, mitä `azd ai agent monitor` tekee (vain isännöidyille agenteille) ja missä hälytykset ovat mukana.

## Edellytykset

- Oppitunnit 1–3 suoritettu; Microsoft Foundry -projekti, jossa on `gpt-5.1` käyttöönotto; `az login` valmis.
- Python 3.12+ ja `pip install -r requirements.txt` repositoriossa, sekä
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- oikeudet luoda Application Insights -resurssi ja Log Analytics -työtila, **Log Analytics Reader**
  niissä kyselyjen suorittamista varten sekä **Foundry User** projektin hallitulle identiteetille (arviointisääntöjen käyttöön).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ja paikkamerkkien täyttämiseen.

## 1. Yhdistä Application Insights projektiin

Luo Log Analytics -työtila ja työtilaan perustuva Application Insights -resurssi ja yhdistä ne sitten:
valitse Foundry-portaalissa **Operate > Admin** (tai **Build > Agents > Traces**) ja **Connect** -toiminnolla
Application Insights -resurssi. Sen jälkeen kehotteiden ja isännöityjen agenttien palvelinpuolen jäljitystiedot siirtyvät sinne automaattisesti;
koodia ei tarvitse lisätä.

Portaalissa tämä onnistuu yhdellä napsautuksella. Jos haluat tehdä sen komentosarjalla, luo resurssit komennolla `az`, ja lisää sitten projektiin
yhteys, jonka luokka on `AppInsights` (yhteys on ARM:ssa projektin aliresurssi):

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

Aseta yhteysmerkkijono kohteessa `.env` arvoksi `APPLICATIONINSIGHTS_CONNECTION_STRING` ja komponentin ARM-tunnus kohteessa
`APPINSIGHTS_RESOURCE_ID`. App Insights -resurssin luominen luo myös *Failure Anomalies* älykkään tunnistimen
hälytyssäännön resurssiryhmääsi; muista se, kun suoritat [siivouksen](#clean-up).

## 2. Luo agentti ja lähetä jäljitystietoja

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (asiakaspuolen jäljitys, **esikatseluversio**) määrittää Azure Monitor -vientitoiminnon, esittää projektin Responses-päätepisteen kautta kolme
kysymystä ja tulostaa **jäljityksen tunnuksen**. Pyyntöjen on kuljettava
projektin päätepisteen kautta, ja niissä on oltava `agent_reference`, jotta jatkuva arviointi näkee ne.
Kehotteita ja vastauksia **ei** tallenneta, ellet välitä parametria `--record-content`; käytä sitä vain kehityksessä.
`--entra-auth` vie tiedot Entra-identiteetilläsi yhteysmerkkijonon avaimen sijaan (ei tarkistettu reaaliajassa).

Telemetriatietojen ilmestyminen Application Insightsiin voi kestää muutaman minuutin. Odota kerran ja tee sitten kysely. Heti sen jälkeen, kun
yhdistät Application Insightsin, palvelulla voi kestää useita minuutteja aloittaa palvelinpuolen jäljitysosien reitittäminen sinne:
reaaliaikaisessa tarkistuksessa kolme heti yhdistämisen jälkeen lähetettyä suoritusta tuotti vain asiakaspuolen jäljitysosia, ja
myöhemmin lähetetyt suoritukset tuottivat molemmat. Jos palvelinpuolen jäljitysosat puuttuvat, lähetä lisää kysymyksiä hetken kuluttua.

## 3. Tee telemetriatiedoista kyselyitä KQL:llä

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
Agentin jäljitysosat tallentuvat tauluun `dependencies` . Kyselyissä käytettävät kentät, jotka kaikki havaittiin reaaliaikaisessa suorituksessa:

| Kenttä taulussa `customDimensions` | Merkitys |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Mikä agentti ja versio tuotti jäljitysosan |
| `gen_ai.request.model`, `gen_ai.response.model` | Mitä mallia pyydettiin ja mikä malli vastasi (vastauksessa on päivämääräpääte) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tunnukset mallikutsua kohden, seuraavissa `chat` jäljitysosissa |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Yhdistä jäljitys keskusteluun tai vastaukseen |

Kaksi asiaa yllättää usein:

- **Jokainen suoritus näkyy kahdesti.** Palvelu lähettää `invoke_agent <name>:<version>` ja asiakaspuolen jäljityksen yhteydessä
  oma prosessisi lähettää `invoke_agent <name>`. Palvelun jäljitysosassa on `gen_ai.agent.version`; suoritus-, määrä- ja
  virhekyselyt suodattavat niistä pois toisen, jotta kukin suoritus lasketaan vain kerran.
- **Mallien nimissä on päivämääräpääte** (esimerkiksi `gpt-5.1-2025-11-13`), joten ryhmittele mallin, älä käyttöönoton nimen mukaan.

Havaittu reaaliaikaisessa suorituksessa (3 kysymystä): `chat` p50 noin 1,7 s, palvelun `invoke_agent` p50 noin 2,5 s ja
266 syötetunnusta sekä 505 tulostetunnusta. Virhekysely ei palauttanut rivejä, koska mitään ei epäonnistunut. Työkalukutsujen
virhekyselyt (`execute_tool`) kirjoitetaan samalla tavalla, mutta niitä **ei tarkistettu reaaliajassa**: esittelyagentilla ei ole työkaluja.

## 4. Pisteytä reaaliaikainen liikenne jatkuvalla arvioinnilla (esikatseluversio)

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

Sääntö käynnistyy, kun `responseCompleted`, ottaa otokseen prosenttiosuuden vastauksista (`--sampling-rate`) ja rajoittaa kustannuksia asetuksella
`--max-hourly-runs` (palvelun oletusarvo on 100 suoritusta tunnissa). Jokaisesta otokseen otetusta vastauksesta tulee yksi arviointi
suoritus, jonka arvioijat pisteyttävät (oletusarvoisesti: relevanssi, tehtävän noudattaminen ja väkivalta). Käytä oikeassa
liikenteessä pientä otantaosuutta. A `scheduled` variantti (`--interval-hours`, `--max-traces`) pisteyttää viimeaikaiset jäljitykset ajastetusti; se on
**esikatseluversiossa** eikä sitä ole **tarkistettu reaaliajassa**.

Reaaliaikainen tulos: kolmesta vastauksesta syntyi kolme valmista suoritusta. Agentin oikein
hylkäämä aiheen vierestä ollut pyyntö sai relevanssista arvon 1,0 eikä ylittänyt kynnysarvoa. Tämä muistuttaa, että virheet kannattaa lukea ennen kuin
ryhdyt toimiin: kieltäytyminen voi olla oikea toimintatapa.

**Mitä APIa?** Kurssilla käytetään `openai_client.evals.create` sekä `project_client.evaluation_rules.create_or_update`
koska juuri tämän API:n Learnin jatkuvan arvioinnin sivu dokumentoi tällä hetkellä. OpenAI SDK tulostaa varoituksen,
`DeprecationWarning` jonka mukaan Evals API on vanhentunut, eikä Learn mainitse sitä. Tarkista sivu uudelleen
ennen kuin rakennat tämän varaan; tässä oppitunnissa ei arvata korvaavaa ratkaisua.

## 5. Tarkastele reaaliaikaisia lokeja komennolla `azd ai agent monitor`

Jos kyseessä on **isännöity** agentti (oppitunneilla 4, 5 ja 8) voit suoratoistaa säilön lokit:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Tämä ei toimi tämän oppitunnin kehoteagentilla. Liput tarkistettiin versiolla `azd ai agent monitor
--help` (azd agents 1.3.1) mutta komentoa ei **tarkistettu reaaliajassa**.

## 6. Hälytykset ja koontinäyttö (mitä seuraavaksi)

Ei tarkistettu reaaliajassa, paitsi että Application Insightsin luominen luo myös *Failure Anomalies* -hälytyssäännön.
Foundryn **Build > Agents > Monitor** -välilehti näyttää toistuvat arvioinnit, ajastetun red teaming -toiminnon (esikatseluversio)
ja Evaluation Alerts -hälytykset (esikatseluversio). Azure Monitorin omiin KQL-kyselyihisi perustuvat hälytyssäännöt, kuten (virhetaso yli
kynnysarvon,) ovat seuraava vaihe; luo ne kohdan `kql_queries.py`.

## Mitä on validoitu

Tarkistettu 10. joulukuuta 2026 versioilla azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ja openai 3.63.0 reaaliaikaista projektia vasten:
resurssien ja projektin yhteyden luonti, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` sekä `errors` lopullinen suodatin kohteessa `gen_ai.agent.version`, tarkistettu
jäljitysosien molempien tyyppien raakaa lukumäärää vasten; `trace`, `latency` sekä `tokens` aiemmassa suorituksessa),
`create_evaluation_rule.py` (arvioijat, jatkuva, list, results, pause, resume, delete) ja siivous.
Kysely `errors` ei palauttanut rivejä, koska mikään ei epäonnistunut, joten virhetilannetta ei testattu reaaliajassa.
**Ei tarkistettu reaaliajassa:** ajastettu sääntö, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
työkalukutsujen virhekyselyt, hälytyssäännöt ja portaalin näkymät. Kohteen
`tests/test_production_monitoring.py` offline-testit eivät tarvitse verkkoyhteyttä.

## Siivous

Poista seuraavassa järjestyksessä. Poista ajastetut säännöt ensin, jotta niiden laskutus päättyy:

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
| `Failed to invoke the Azure CLI` | Hidas kone; aseta `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Arviointisuoritusten tila on epäonnistunut | Kutsu agenttia projektin Responses-päätepisteen kautta ja käytä parametria `agent_reference`. |
| Arviointisäännön käyttöoikeus evätään | Myönnä projektin hallitulle identiteetille rooli **Foundry User** Foundry-resurssissa. |
| Kysely on kielletty | Lisää rooli **Log Analytics Reader** (ja suojattujen taulujen käyttöön Privileged Monitoring Data Reader). |
| Kysely-API palauttaa HTTP 429:n | Apufunktio odottaa ja yrittää uudelleen; pienennä aikaväliä. |
| Lukumäärät näyttävät kaksinkertaisilta | Lasket asiakas- ja palvelinpuolen jäljitysosat; suodata kohteen `gen_ai.agent.version`. |

## Lähteet

- [Foundry-agenttien jäljityksen määrittäminen](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Asiakaspuolen jäljitys (esikatseluversio)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Jatkuva ja ajastettu arviointi (esikatseluversio)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agenttien valvonnan koontinäyttö](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Seuraavat vaiheet

- Käytä näitä signaaleja agentin parantamiseen [oppitunnilla 9](../../../lesson-9-agent-optimizer).
- Aseta julkaisut arviointien varaan ja julkaise turvallisesti [oppitunnilla 13](../../../lesson-13-agent-cicd).
- Ajasta toistuvia tai tapahtumapohjaisia suorituksia [oppitunti 10: rutiinit](../lesson-10-routines/README.md) (esikatseluversio).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->