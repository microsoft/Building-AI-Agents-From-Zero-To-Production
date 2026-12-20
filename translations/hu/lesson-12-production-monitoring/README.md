# 12. lecke: Ügynökök monitorozása éles környezetben (nyomkövetés, KQL, folyamatos kiértékelés)

> **Állapot:** ellenőrizve: 2026. december 10. A kiszolgálóoldali nyomkövetés általánosan elérhető; az ügyféloldali
> nyomkövetés, a folyamatos kiértékelés és a kiértékelési riasztások **(előzetes verzió)**. Az élő Microsoft Foundry-projekten végrehajtott lépések
> a **Ellenőrzött elemek**.

[3. lecke](../lesson-3-agent-evals/README.md) megtanította, hogyan értékelj ki egy ügynököt az éles üzembe helyezés előtt, és
bemutatta a megfigyelhetőséget. Ez a lecke arról szól, mi történik **az üzembe helyezés után**: megtudod, mit tapasztalnak a valódi felhasználók,
milyen gyors és költséges a működés, illetve romlik-e a minőség – mindezt úgy, hogy nem kell kézzel átnézned a naplókat.

## Amit megtanulsz

- Csatlakoztass egy munkaterület-alapú **Application Insights-** erőforrást egy Foundry-projekthez, hogy minden ügynökfutás nyomkövetési adatokat hozzon létre.
- Adj hozzá **ügyféloldali nyomkövetést** (előzetes verzióban) hogy a saját kódod és az ügynökfutás ugyanazt a nyomkövetési azonosítót használja.
- Kérdezd le a telemetriai adatokat **KQL-lel**: a legutóbbi futások, a késleltetési percentilisek, a hibaarány, a tokenhasználat és a költség vizsgálatához.
- Állíts be egy **folyamatos kiértékelési szabályt** (előzetes verzióban) hogy a rendszer automatikusan pontozza az élő válaszok egy mintáját, majd olvasd el a pontszámokat.
- Tudd, mire képes a `azd ai agent monitor` és mit (csak az üzemeltetett ügynökök esetében) valamint hogy hol jönnek képbe a riasztások.

## Előfeltételek

- Az 1–3. lecke elvégzése; egy Microsoft Foundry-projekt, benne egy `gpt-5.1` üzembe helyezéssel; `az login` elvégezve.
- Python 3.12+ és a `pip install -r requirements.txt` a tárház gyökérkönyvtárában, valamint
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- jogosultság Application Insights-erőforrás és Log Analytics-munkaterület létrehozására, **Log Analytics Reader**
  szerepkör az erőforrásokon a lekérdezések futtatásához, valamint **Foundry User** szerepkör a projekt felügyelt identitásához (amelyre a kiértékelési szabályoknak van szükségük).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` és töltsd ki a helyőrzőket.

## 1. Csatlakoztasd az Application Insightst a projekthez

Hozz létre egy Log Analytics-munkaterületet és egy munkaterület-alapú Application Insights-erőforrást, majd csatlakoztasd őket:
a Foundry portálján válaszd a **Üzemeltetés > Felügyelet** (vagy a **Létrehozás > Ügynökök > Nyomkövetések**) lehetőséget, majd **csatlakoztass** egy
Application Insights-erőforrást. Ezután a prompt- és üzemeltetett ügynökök kiszolgálóoldali nyomkövetési adatai automatikusan ide kerülnek;
nem kell kódot hozzáadnod.

A portál ezt egyetlen kattintással elvégzi. Ha szkriptből szeretnéd megtenni, hozd létre az erőforrásokat a `az`használatával, majd adj hozzá egy
kategóriájú projektkapcsolatot `AppInsights` (a kapcsolat a projekt alárendelt erőforrása az ARM-ben):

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

A kapcsolati karakterláncot tedd a `.env` mezőbe `APPLICATIONINSIGHTS_CONNECTION_STRING` az összetevő ARM-azonosítóját pedig a
`APPINSIGHTS_RESOURCE_ID`mezőbe. Az App Insights-erőforrás létrehozásakor egy *Hibaanomáliák* intelligens észlelőhöz tartozó
riasztási szabály is létrejön az erőforráscsoportban; ne felejtsd el a [Takarítás](#clean-up).

## 2. Hozd létre az ügynököt, és küldj nyomkövetési adatokat

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (az ügyféloldali nyomkövetés, **előzetes verzióban,**) beállítja az Azure Monitor exportálóját, három
kérdést tesz fel a projekt Responses-végpontján keresztül, majd kiír egy **nyomkövetési azonosítót**. A kéréseknek a
projektvégponton keresztül kell érkezniük, és tartalmazniuk kell egy `agent_reference`értéket; másként a folyamatos kiértékelés nem látja őket.
A rendszer nem rögzíti a promptokat és a válaszokat, **ha** nem adod meg a `--record-content`paramétert; ezt csak fejlesztés közben használd.
`--entra-auth` a kapcsolati karakterlánc kulcsa helyett az Entra-identitásoddal exportál (élő környezetben nem ellenőrizve).

A telemetria megjelenése az Application Insightsban néhány percet vehet igénybe. Várj egyszer, majd futtasd a lekérdezést. Közvetlenül azután, hogy
csatlakoztatod az Application Insightst, a szolgáltatásnak több percbe telhet, mire elkezdi oda irányítani a kiszolgálóoldali nyomkövetési szakaszokat:
az élő ellenőrzés során a csatlakoztatás után közvetlenül elküldött első három futás csak ügyféloldali nyomkövetési szakaszokat küldött, a
később elküldött futások pedig mindkét oldaliakat. Ha hiányoznak a kiszolgálóoldali nyomkövetési szakaszok, rövid várakozás után küldj el újabb kérdéseket.

## 3. Kérdezd le a telemetriai adatokat KQL-lel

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

A fenti árak helyőrzők; az aktuális értékeket a Foundry díjszabási oldaláról vedd.
Az ügynök nyomkövetési szakaszai az `dependencies` táblába kerülnek. A lekérdezések által használt mezők mindegyikét megfigyeltük egy élő futás során:

| Mező a(z) `customDimensions` | Jelentés |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Melyik ügynök és verzió hozta létre a nyomkövetési szakaszt |
| `gen_ai.request.model`, `gen_ai.response.model` | A kért modell és a választ adó modell (a válasz dátumot jelölő utótagot tartalmaz) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Modellhívásonkénti tokenszám a `chat` nyomkövetési szakaszokon |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Nyomkövetés társítása egy beszélgetéshez vagy válaszhoz |

Két dolog, ami sokakat meglep:

- **Minden futás kétszer jelenik meg..** A szolgáltatás kibocsát egy `invoke_agent <name>:<version>` elemet, az ügyféloldali nyomkövetés pedig
  a folyamatodból is kibocsát egy `invoke_agent <name>`elemet. A szolgáltatási nyomkövetési szakasz `gen_ai.agent.version`értéke igaz; a futásokat, mennyiséget és
  hibákat vizsgáló lekérdezések csak ezt tartják meg, így minden futást csak egyszer számolnak.
- **A modellnevek dátumot jelölő utótagot tartalmaznak,** (például `gpt-5.1-2025-11-13`)ezért modell, ne üzembehelyezési név szerint csoportosíts.

Az élő futás során megfigyelt értékek (3 kérdésnél:): `chat` a p50 kb. 1,7 mp, a szolgáltatási `invoke_agent` p50 kb. 2,5 mp volt, és
266 bemeneti, illetve 505 kimeneti token keletkezett. A hibalekérdezés nem adott vissza sorokat, mert nem történt hiba. Az eszközhívások
hibáira vonatkozó (`execute_tool`) lekérdezések hasonlóan készülnek, de ezeket **élő környezetben nem ellenőriztük**: mivel a bemutató ügynök nem használ eszközöket.

## 4. Pontozd az élő forgalmat folyamatos kiértékeléssel (előzetes verzió)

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

A szabály a `responseCompleted`eseményre aktiválódik, és a válaszok egy százalékát mintavételezi, (`--sampling-rate`) a költséget pedig a
`--max-hourly-runs` (korlátozza; a szolgáltatás alapértelmezése óránként 100 futás)értékére. Minden mintavételezett válaszból egy kiértékelési
futás lesz, amelyet a kiértékelők pontoznak (alapértelmezés szerint: relevancia, feladathűség, erőszak)tekintetében. Valódi
forgalom esetén alacsony mintavételezési arányt használj. Egy `scheduled` változat (`--interval-hours`, `--max-traces`) időzítetten pontozza a legutóbbi nyomkövetési adatokat; ez
**előzetes verzióban van,** és **élő környezetben nem ellenőriztük**.

Élő eredmény: három válaszból három befejezett futás lett. Az ügynök helyesen
utasította vissza a témán kívüli kérést; ez a válasz 1,0 pontot kapott relevanciára, és nem érte el a küszöbértéket. Ez arra emlékeztet, hogy mielőtt
cselekszel, olvasd el a hibákat: az elutasítás lehet a helyes viselkedés.

**Melyik API-t?** A kurzus a `openai_client.evals.create` használja, valamint a `project_client.evaluation_rules.create_or_update`
parancsot, mert jelenleg ezt dokumentálja a Learn folyamatos kiértékelésről szóló oldala. Az OpenAI SDK egy üzenetet jelenít meg arról,
`DeprecationWarning` hogy az Evals API elavult, a Learn pedig nem említi. Nézd meg újra az oldalt,
mielőtt erre építesz; ez a lecke nem találgatja meg, mi válthatja fel.

## 5. Élő naplók figyelése a(z) `azd ai agent monitor`

segítségével **üzemeltetett** ügynök (esetében – a 4., 5. és 8. leckében –) folyamatosan streamelheted a tárolónaplókat:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Ez nem működik a lecke promptügynökével. A jelzőket a `azd ai agent monitor
--help` (azd agents 1.3.1) verziójával ellenőriztük, de a parancsot **élő környezetben nem ellenőriztük**.

## 6. Riasztások és irányítópult (hogyan tovább)

Élő környezetben nem ellenőriztük; kivétel, hogy az Application Insights létrehozásakor egy *Hibaanomáliák* riasztási szabály is létrejön.
A Foundry **Létrehozás > Ügynökök > Figyelés** lapján ismétlődő kiértékelések, ütemezett red teaming (előzetes verzióban)
és kiértékelési riasztások (előzetes verzióban)láthatók. A saját KQL-lekérdezéseidre épülő Azure Monitor-riasztási szabályok – (például ha a hibaarány meghalad
egy küszöbértéket –) jelentik a következő lépést; a(z) `kql_queries.py`.

## Ellenőrzött elemek

szakasz lekérdezéseiből hozd létre őket.
Ellenőrzés dátuma: 2026. december 10. Az azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 és openai 3.63.0 verzióival, egy élő projekten: `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` az erőforrások és a projektkapcsolat létrehozása, `errors` valamint `gen_ai.agent.version`a végső szűrő bekapcsolásával
ellenőrizve `trace`, `latency` a kétféle nyomkövetési szakasz nyers darabszámával összevetve; a `tokens` és),
`create_evaluation_rule.py` (egy korábbi futásban ellenőrizve) kiértékelők, continuous, list, results, pause, resume, delete
és takarítás. `errors` A
**lekérdezés nem adott vissza sorokat, mert nem történt hiba, így a hibakezelési útvonalat élő környezetben nem próbáltuk ki.:** Élő környezetben nem ellenőrizve: `--entra-auth`, `--record-content`, `azd ai agent monitor`,
az ütemezett szabály,
`tests/test_production_monitoring.py` az eszközhívási hibák lekérdezései, a riasztási szabályok és a portálnézetek. Az offline tesztek a(z)

## hálózat nélkül is futnak.

Takarítás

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

## Töröld őket a következő sorrendben. Először az ütemezett szabályokat, hogy ne keletkezzen további költség:

| Hibaelhárítás | Jelenség |
|---|---|
| Megoldás | A lekérdezések nem adnak vissza sorokat `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Várj néhány percet a futás után; ellenőrizd az időablakot és a `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| lassú gép esetén állítsd be a(z) | A kiértékelési futások sikertelenül zárulnak `agent_reference`. |
| Hívd meg az ügynököt a projekt Responses-végpontján keresztül egy | A kiértékelési szabály hozzáférését megtagadták **Adj a projekt felügyelt identitásának** Foundry User |
| szerepkört a Foundry-erőforráson. | A lekérdezés tiltott **Add hozzá a** (Log Analytics Reader). |
| szerepkört, védett táblák esetén pedig a Privileged Monitoring Data Reader szerepkört. | HTTP 429 a lekérdezési API-tól |
| A segédprogram várakozik, majd újrapróbálkozik; csökkentsd az időablakot. | A darabszámok duplának tűnnek `gen_ai.agent.version`. |

## Az ügyfél- és a szolgáltatásoldali nyomkövetési szakaszokat is számolod; szűrj a(z)

- [Nyomkövetés beállítása Foundry-ügynökökhöz](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Ügyféloldali nyomkövetés (előzetes verzió)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Folyamatos és ütemezett kiértékelés (előzetes verzió)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Ügynökmonitorozási irányítópult](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Következő lépések

- Használd ezeket a jelzéseket az ügynök továbbfejlesztéséhez a(z) [9. leckében](../../../lesson-9-agent-optimizer).
- Tedd a kiértékeléseket a kiadások feltételévé, és helyezd üzembe biztonságosan a(z) [13. leckében](../../../lesson-13-agent-cicd).
- Ütemezz ismétlődő vagy eseményvezérelt futásokat a(z) [10. lecke: rutinok](../lesson-10-routines/README.md) (előzetes verziójával).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->