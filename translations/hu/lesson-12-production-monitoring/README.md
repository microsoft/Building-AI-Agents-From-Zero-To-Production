# 12&#46; lecke&#58; Ügynökök monitorozása éles környezetben (tracing, KQL, folyamatos kiértékelés)

> **Állapot:** ellenőrizve&#58; 2026&#46; december 10&#46; A kiszolgálóoldali tracing általánosan elérhető; az ügyféloldali
> tracing, a folyamatos kiértékelés és a kiértékelési riasztások **(előzetes verzió)**. A végrehajtott lépések
> egy éles Microsoft Foundry&#45;projekt ellenőrzése során szerepelnek a **Ellenőrzött elemek**.

[A 3&#46; lecke](../lesson-3-agent-evals/README.md) megtanított arra, hogyan értékeld ki az ügynököt az üzembe helyezés előtt, és
bemutatta a megfigyelhetőséget&#46; Ez a lecke arról szól, mi történik **az üzembe helyezés után**: hogyan tapasztalják meg a valódi felhasználók
a szolgáltatást, milyen gyors és mennyibe kerül, illetve romlik&#45;e a minőség – anélkül, hogy kézzel kellene átnézned a naplókat&#46;

## Amit megtanulsz

- Kapcsolj egy munkaterület&#45;alapú **Application Insights** erőforrást egy Foundry&#45;projekthez, hogy minden ügynökfutás nyomkövetési adatokat hozzon létre&#46;
- Adj hozzá **ügyféloldali tracinget** (előzetes verzió) állapotban, hogy a saját kódod és az ügynökfutás ugyanazt a nyomkövetési azonosítót használja&#46;
- Kérdezd le a telemetriai adatokat **KQL&#45;lel**: a legutóbbi futások, a késleltetési percentilisek, a hibaarány, a tokenhasználat és a költség megtekintéséhez&#46;
- Kapcsolj hozzá egy **folyamatos kiértékelési szabályt** (előzetes verzió) állapotban, hogy a rendszer automatikusan kiértékelje az éles válaszok egy mintáját, majd olvasd el az eredményeket&#46;
- Tudd, hogy mire képes a `azd ai agent monitor` és (csak a hosztolt ügynökök esetében) érvényes, és hogy hol jönnek képbe a riasztások&#46;

## Előfeltételek

- Az 1–3&#46; lecke elvégzése; egy Microsoft Foundry&#45;projekt `gpt-5.1` telepítéssel; `az login` elvégezve&#46;
- Python 3&#46;12&#43; és `pip install -r requirements.txt` a tárház gyökerében, továbbá
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- jogosultság Application Insights&#45;erőforrás és Log Analytics&#45;munkaterület létrehozására, **Log Analytics Reader**
  szerepkör rajtuk a lekérdezések futtatásához, valamint **Foundry User** szerepkör a projekt felügyelt identitásához (amelyre a kiértékelési szabályoknak van szükségük).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` és a helyőrzők kitöltése&#46;

## 1&#46; Az Application Insights összekapcsolása a projekttel

Hozz létre egy Log Analytics&#45;munkaterületet és egy munkaterület&#45;alapú Application Insights&#45;erőforrást, majd kapcsold össze őket&#58;
a Foundry portálon válaszd az **Üzemeltetés > Felügyelet** (vagy **Létrehozás > Ügynökök > Nyomkövetések**) és **Csatlakoztatás** lehetőséget egy
Application Insights&#45;erőforráshoz&#46; Ezt követően az utasításokhoz és a hosztolt ügynökökhöz tartozó kiszolgálóoldali nyomkövetési adatok automatikusan továbbítódnak;
nem kell kódot hozzáadnod&#46;

A portál ezt egyetlen kattintással elvégzi&#46; Parancsfájllal való megvalósításhoz hozd létre az erőforrásokat ezzel&#58; `az`, majd adj hozzá egy projektkapcsolatot, amelynek kategóriája
legyen `AppInsights` (a kapcsolat ARM&#45;ben a projekt gyermekobjektuma):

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

A kapcsolati karakterláncot tedd ide&#58; `.env` értékként, `APPLICATIONINSIGHTS_CONNECTION_STRING` az összetevő ARM&#45;azonosítóját pedig ide&#58;
`APPINSIGHTS_RESOURCE_ID`&#46; Az App Insights&#45;erőforrás létrehozásakor egy *Hibaanomáliák* intelligens észlelő
riasztási szabály is létrejön az erőforráscsoportban; ne feledkezz meg róla a [Tisztítás](#clean-up).

## 2&#46; Az ügynök létrehozása és nyomkövetési adatok kibocsátása

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (az ügyféloldali tracing, **előzetes verzió**) konfigurálja az Azure Monitor&#45;exportálót, három
kérdést tesz fel a projekt Responses végpontján keresztül, majd kiír egy **nyomkövetési azonosítót**. A kéréseknek a
projektvégponton keresztül kell haladniuk, és szükség van egy `agent_reference`értékre is, különben a folyamatos kiértékelés nem fogja látni őket&#46;
A rendszer nem rögzíti az utasításokat és a válaszokat, **ha** nem adod meg a `--record-content`értéket; ezt csak fejlesztés közben használd&#46;
`--entra-auth` az adatokat a kapcsolati karakterlánc kulcsa helyett az Entra&#45;identitásoddal küldi el (éles környezetben nem ellenőriztük).

Néhány percbe telhet, amíg a telemetria megjelenik az Application Insightsban&#46; Várj egy kicsit, majd futtasd le a lekérdezést&#46; Közvetlenül az
Application Insights összekapcsolása után a szolgáltatásnak több percbe telhet, mire elkezdi oda irányítani a kiszolgálóoldali span&#45;adatokat&#58;
az éles ellenőrzés során a csatlakoztatás után közvetlenül elküldött első három futásnál csak ügyféloldali span&#45;adatok érkeztek, a
később elküldött futásoknál viszont mindkét típus megjelent&#46; Ha hiányoznak a kiszolgálóoldali span&#45;adatok, rövid várakozás után tegyél fel újabb kérdéseket&#46;

## 3&#46; A telemetria lekérdezése KQL&#45;lel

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

A fenti árak helyőrzők; használd a Foundry díjszabási oldalán szereplő aktuális értékeket&#46;
Az ügynök span&#45;adatainak táblája az `dependencies` tábla&#46; A lekérdezésekben használt mezők, amelyek mind megjelentek egy éles futás során&#58;

| Mező itt&#58; `customDimensions` | Jelentés |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Melyik ügynök és verzió hozta létre a span&#45;adatot |
| `gen_ai.request.model`, `gen_ai.response.model` | A kért modell és a választ adó modell (a válasz dátumutótagot tartalmaz) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Modellenkénti hívásonkénti tokenek száma, a `chat` span&#45;adatokon |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Nyomkövetés összekapcsolása egy beszélgetéssel vagy válasszal |

Két dolog, ami meglepi az embereket&#58;

- **Minden futás kétszer jelenik meg.** A szolgáltatás létrehozza a `invoke_agent <name>:<version>` span&#45;adatot, ügyféloldali tracing esetén pedig
  a folyamatod hozza létre a `invoke_agent <name>`span&#45;adatot&#46; A szolgáltatási span értéke `gen_ai.agent.version`; a futás&#45;, mennyiség&#45; és
  hibalekérdezések csak ezt tartják meg, így minden futás csak egyszer kerül számlálásra&#46;
- **A modellnevek dátumutótagot tartalmaznak** (például `gpt-5.1-2025-11-13`), ezért modell, ne pedig telepítési név szerint csoportosíts&#46;

Az éles futás során megfigyelt értékek (3 kérdés): `chat` a p50 körülbelül 1,7 mp, a szolgáltatás `invoke_agent` p50 értéke körülbelül 2,5 mp volt, továbbá
266 bemeneti és 505 kimeneti token&#46; A hibakeresés nem adott vissza sorokat, mert nem történt hiba&#46; Az eszközhívási
hibalekérdezések (`execute_tool`) ugyanígy készülnek, de azokat **éles környezetben nem ellenőriztük**: mert a bemutatóügynöknek nincsenek eszközei&#46;

## 4&#46; Az éles forgalom kiértékelése folyamatos kiértékeléssel (előzetes verzió)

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

A szabály a következőre aktiválódik&#58; `responseCompleted`, a válaszok megadott százalékát mintavételezi, (`--sampling-rate`) és a költséget a
`--max-hourly-runs` (szolgáltatás alapértelmezés szerinti óránkénti 100 futásos korlátjával)fogja vissza&#46; Minden mintavételezett válaszból egy kiértékelési
futás lesz, amelyet a kiértékelők pontoznak (alapértelmezés szerint&#58; relevancia, feladatkövetés, erőszak)&#46; Éles
forgalomban használj alacsony mintavételi arányt&#46; Egy `scheduled` változat (`--interval-hours`, `--max-traces`) időzítetten pontozza a legutóbbi nyomkövetési adatokat; ez
**előzetes verzió** funkció, amelyet **éles környezetben nem ellenőriztünk**.

Éles eredmény&#58; három válaszból három befejezett futás lett&#46; Az irreleváns kérést az ügynök helyesen
utasította vissza; a relevanciaértékelés erre 1,0 pontot adott, és a válasz nem érte el a küszöbértéket&#46; Ez emlékeztet arra, hogy mielőtt
intézkednél, olvasd el a hibákat&#58; az elutasítás lehet a helyes viselkedés&#46;

**Melyik API??** A tanfolyam ezt használja&#58; `openai_client.evals.create` és `project_client.evaluation_rules.create_or_update`
mert jelenleg ezt dokumentálja a Learn folyamatos kiértékelésről szóló oldala&#46; Az OpenAI SDK egy
`DeprecationWarning` üzenetet ír ki arról, hogy az Evals API elavult, a Learn pedig nem említi&#46; Nézd meg újra az oldalt,
mielőtt erre építesz; ez a lecke nem találgatja meg, mi lép a helyébe&#46;

## 5&#46; Éles naplók megtekintése ezzel&#58; `azd ai agent monitor`

Egy **hosztolt** ügynök (4&#46;, 5&#46; és 8&#46; lecke) esetében streamelheted a tároló naplóit&#58;

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Ez a lecke promptügynökével nem működik&#46; A jelzőket az `azd ai agent monitor
--help` (azd agents 1.3.1) verziójával ellenőriztük, de a parancsot **éles környezetben nem ellenőriztük**.

## 6&#46; Riasztások és irányítópult (mi következik)

Éles környezetben nem ellenőriztük, kivéve, hogy az Application Insights létrehozásakor egy *Hibaanomáliák* riasztási szabály is létrejön&#46;
A Foundry **Létrehozás > Ügynökök > Monitorozás** lapján láthatók az ismétlődő kiértékelések, az ütemezett red teaming (előzetes verzió)
és a kiértékelési riasztások (előzetes verzió)&#46; A saját KQL&#45;lekérdezéseidre épülő Azure Monitor&#45;riasztási szabályok, például a (küszöbértéket
meghaladó hibaarány) jelentik a következő lépést; a `kql_queries.py`.

## Ellenőrzött elemek

2026&#46; december 10&#45;én ellenőrizve az azd agents 1&#46;3&#46;1, azure&#45;ai&#45;projects 2&#46;11&#46;0,
azure&#45;monitor&#45;opentelemetry 1&#46;8&#46;12, azure&#45;monitor&#45;query 2&#46;0&#46;0 és openai 3&#46;63&#46;0 verziókkal, egy éles projekt ellenében&#58;
az erőforrások és a projektkapcsolat létrehozása, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` valamint `errors` a végső szűrővel a következőn&#58; `gen_ai.agent.version`, mindkét spantípus nyers darabszámával összevetve;
ellenőrizve `trace`, `latency` és `tokens` egy korábbi futás során),
`create_evaluation_rule.py` (kiértékelők, folyamatos kiértékelés, listázás, eredmények, szüneteltetés, folytatás, törlés) és takarítás&#46;
A `errors` lekérdezés nem adott vissza sorokat, mert nem történt hiba, így a hibakezelési útvonalat éles környezetben nem próbáltuk ki&#46;
**Éles környezetben nem ellenőriztük:** az ütemezett szabályt, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
az eszközhívási hibák lekérdezéseit, a riasztási szabályokat és a portálnézeteket&#46; Az
`tests/test_production_monitoring.py` offline tesztekhez nincs szükség hálózatra&#46;

## Tisztítás

Törölj az alábbi sorrendben&#46; Először az ütemezett szabályokat, hogy ne keletkezzen további költség&#58;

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

## Hibaelhárítás

| Jelenség | Megoldás |
|---|---|
| A lekérdezések nem adnak vissza sorokat | Várj néhány percet a futás után; ellenőrizd az időablakot és a `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Lassú gép; állítsd be a `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| A kiértékelési futások sikertelenül zárulnak | Hívd meg az ügynököt a projekt Responses végpontján keresztül, és adj meg egy `agent_reference`. |
| A kiértékelési szabály engedélyezési hibát jelez | Rendeld hozzá a projekt felügyelt identitásához a **Foundry User** szerepkört a Foundry&#45;erőforráson&#46; |
| A lekérdezés tiltott | Add hozzá a **Log Analytics Reader** (és a Privileged Monitoring Data Reader szerepkört a védett táblákhoz). |
| HTTP 429&#45;es válasz a lekérdezési API&#45;tól | A segédfüggvény vár, majd újrapróbálkozik; csökkentsd az időablakot&#46; |
| A darabszámok kétszeresnek tűnnek | Az ügyfél&#45; és a szolgáltatási spaneket is beleszámítod; szűrj erre&#58; `gen_ai.agent.version`. |

## Források

- [Nyomkövetés beállítása Foundry&#45;ügynökökhöz](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Ügyféloldali tracing (előzetes verzió)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Folyamatos és ütemezett kiértékelés (előzetes verzió)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Ügynökmonitorozási irányítópult](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Következő lépések

- Használd ezeket a jelzéseket az ügynök továbbfejlesztéséhez a [9&#46; leckében](../../../lesson-9-agent-optimizer).
- A kiértékelésekkel szabályozd a kiadások engedélyezését, és biztonságosan telepíts a [13&#46; leckében](../../../lesson-13-agent-cicd).
- Ütemezz ismétlődő vagy eseményvezérelt futásokat ezzel&#58; [10&#46; lecke&#58; rutinok](../lesson-10-routines/README.md) (előzetes verzió).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->