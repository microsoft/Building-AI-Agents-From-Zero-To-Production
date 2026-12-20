# 12. õppetund: agentide jälgimine tootmiskeskkonnas (jälgimine, KQL, pidev hindamine)

> **Olek:** kontrollitud 10. detsembril 2026. Serveripoolne jälgimine on üldiselt saadaval; kliendipoolne
> jälgimine, pidev hindamine ja hindamisteavitused on **(eelversioonis)**. Käivitatud sammud
> Microsoft Foundry projekti reaalajas keskkonnas on loetletud jaotises **Mida on valideeritud**.

[3. õppetund](../lesson-3-agent-evals/README.md) õpetas teid agenti enne käivitamist hindama ja
tutvustas jälgitavust. See õppetund räägib sellest, mida teha **pärast käivitamist**: saate teada, mida päris kasutajad
kogevad, kui kiire ja kulukas see on ning kas kvaliteet halveneb, ilma et peaksite logisid käsitsi läbi lugema.

## Mida õpite

- Ühendage tööruumipõhine **Application Insightsi** ressurss Foundry projektiga, et iga agendi käivitamine tekitaks jälgi.
- Lisage **kliendipoolne jälgimine** (eelversioonis) et teie kood ja agendi käivitamine jagaksid sama jälje ID-d.
- Pärige telemeetriat **KQL-iga**: viimaste käivitamiste, latentsuse protsentiilide, veamäära, tokenite kasutuse ja kulu kohta.
- Lisage **pideva hindamise reegel** (eelversioonis) et valimit reaalajas vastustest hinnataks automaatselt, ja seejärel vaadake tulemusi.
- Saage teada, mida `azd ai agent monitor` teeb (ainult hostitud agentide puhul) ja milline on teavituste roll.

## Eeltingimused

- Õppetunnid 1–3 on läbitud; Microsoft Foundry projekt, milles on `gpt-5.1` juurutus; `az login` valmis.
- Python 3.12+ ja `pip install -r requirements.txt` hoidla juurkaustas, lisaks
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- õigused Application Insightsi ressursi ja Log Analyticsi tööruumi loomiseks, **Log Analytics Readeri**
  õigused päringute käitamiseks ning **Foundry Useri** õigused projekti hallatavale identiteedile (mida hindamisreeglid vajavad).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ja kohatäidete täitmine.

## 1. Ühendage Application Insights projektiga

Looge Log Analyticsi tööruum ja tööruumipõhine Application Insightsi ressurss ning seejärel ühendage need:
valige Foundry portaalis **Operate > Admin** (või **Build > Agents > Traces**) ja **Connect** an
Application Insightsi ressurss. Seejärel suunatakse viibade ja hostitud agentide serveripoolsed jäljed automaatselt sinna;
te ei pea koodi lisama.

Portaal teeb selle ühe klõpsuga. Skriptiga tegemiseks looge ressursid käsuga `az`, seejärel lisage projekti ühendus
kategooriaga `AppInsights` (ühendus on ARM-is projekti alamüksus):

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

Sisestage ühendusstring `.env` asukohas `APPLICATIONINSIGHTS_CONNECTION_STRING` ja komponendi ARM-i ID väärtusena
`APPINSIGHTS_RESOURCE_ID`. App Insightsi ressursi loomisel luuakse teie ressursirühma ka *Failure Anomalies* nutikas tuvastaja
teavituse reegel; pidage seda meeles jaotises [Puhastamine](#clean-up).

## 2. Looge agent ja väljastage jälgi

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (kliendipoolne jälgimine, **eelversioonis**) konfigureerib Azure Monitori eksportija, esitab projekti Responsesi lõpp-punkti kaudu kolm
küsimust ja prindib **jälje ID**. Päringud peavad käima läbi
projekti lõpp-punkti, millel on `agent_reference`, vastasel juhul ei näe pidev hindamine neid.
Viipasid ja vastuseid **ei** salvestata, kui te ei edasta `--record-content`; kasutage seda ainult arenduses.
`--entra-auth` ekspordib ühendusstringi võtme asemel teie Entra identiteediga (pole reaalajas kontrollitud).

Telemeetria ilmumine Application Insightsis võtab mõne minuti. Oodake üks kord ja seejärel tehke päring. Kohe pärast
Application Insightsi ühendamist võib teenusel kuluda mitu minutit, enne kui ta hakkab sinna serveripoolseid viibasid suunama:
reaalajas kontrollimisel saatsid kolm esimest kohe pärast ühendamist tehtud käivitust ainult kliendipoolseid viibasid ning
hiljem saadetud käivitused tekitasid mõlemat tüüpi viibasid. Kui serveripoolsed viibad puuduvad, esitage pärast lühikest ootamist veel küsimusi.

## 3. Pärige telemeetriat KQL-iga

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

Ülaltoodud hinnad on kohatäited; kasutage Foundry hinnakirja kehtivaid väärtusi.
Agendi viibad salvestatakse tabelisse `dependencies` . Päringutes kasutatavaid välju vaadeldi kõiki reaalajas käivitamisel:

| Väli `customDimensions` | Tähendus |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Milline agent ja versioon viiba tekitas |
| `gen_ai.request.model`, `gen_ai.response.model` | Küsitud mudel ja vastanud mudel (vastusel on kuupäevalaiend) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeneid mudelikutse kohta, `chat` viibad |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Jälje ühendamine vestluse või vastusega |

Kaks asja, mis inimesi üllatavad:

- **Iga käivitamine kuvatakse kaks korda.** Teenus väljastab `invoke_agent <name>:<version>` ning kliendipoolse jälgimise korral väljastab ka
  teie protsess `invoke_agent <name>`. Teenuse viibal on `gen_ai.agent.version`; käivituste, mahu ja
  vigade päringutes arvestatakse ainult seda, et iga käivitamist loetaks üks kord.
- **Mudelite nimedel on kuupäevalaiend** (näiteks `gpt-5.1-2025-11-13`), seega rühmitage mudeli, mitte juurutuse nime järgi.

Reaalajas käivitamisel täheldati (3 küsimust): `chat` p50 umbes 1,7 s, teenuse `invoke_agent` p50 umbes 2,5 s ning
266 sisendtokenit ja 505 väljundtokenit. Vigade päring ei tagastanud ridu, sest midagi ei ebaõnnestunud. Tööriistakutse
tõrgete päringud (`execute_tool`) on kirjutatud samamoodi, kuid neid **pole reaalajas kontrollitud**: demonstratsiooniagent ei kasuta tööriistu.

## 4. Hinnake reaalajas liiklust pideva hindamisega (eelversioonis)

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

Reegel käivitub `responseCompleted`, võtab vastustest valimi protsendi (`--sampling-rate`) ja piirab kulu väärtusega
`--max-hourly-runs` (teenuse vaikimisi piirang on 100 käivitust tunnis). Igast valimisse sattunud vastusest saab üks hindamiskäivitus,
mille hindajad skoorivad (vaikimisi: asjakohasus, ülesande täitmine, vägivald). Kasutage päris
liikluses väikest valimimäära. Üks `scheduled` variant (`--interval-hours`, `--max-traces`) hindab hiljutisi jälgi ajastatud käivitusega; see on
**eelversioonis** ja seda **pole reaalajas kontrollitud**.

Reaalajas tulemus: kolm vastust tekitasid kolm lõpetatud käivitust. Agendile teemavälise päringu esitanud kasutaja, mille agent õigesti
tagasi lükkas, sai asjakohasuse hindeks 1,0 ja ei läbinud seda lävendit. See tuletab meelde, et enne nende põhjal
tegutsemist tuleb tõrkeid uurida: keeldumine võib olla õige käitumine.

**Millist API-t?** Kursus kasutab `openai_client.evals.create` koos `project_client.evaluation_rules.create_or_update`
sellega, sest seda dokumenteerib praegu Learn pideva hindamise leht. OpenAI SDK väljastab teate,
`DeprecationWarning` et Evals API on aegunud, ning Learn seda ei maini. Vaadake leht
enne selle põhjal arendamist uuesti üle; see õppetund ei paku asendust oletuse põhjal.

## 5. Vaadake reaalajas logisid käsuga `azd ai agent monitor`

Kui tegemist on **hostitud** agendiga ((õppetunnid 4, 5 ja 8),) saate konteineri logisid voogedastada:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Selle õppetunni viibaagendi puhul see ei tööta. Lipud kontrolliti versiooniga `azd ai agent monitor
--help` (azd agents 1.3.1) kuid käsku **pole reaalajas kontrollitud**.

## 6. Teavitused ja armatuurlaud (mis edasi)

Reaalajas pole kontrollitud, välja arvatud see, et Application Insightsi loomisel luuakse ka *Failure Anomalies* teavituse reegel.
Foundry **Build > Agents > Monitor** vahekaardil kuvatakse korduvaid hindamisi, ajastatud punase meeskonna teste (eelversioonis)
ja hindamisteavitusi (eelversioonis). Azure Monitori teavitusreeglid teie enda KQL-päringute põhjal, (näiteks kui veamäär ületab
lävendi,) on järgmine samm; looge need jaotises `kql_queries.py`.

## Mida on valideeritud

Valideeritud 10. detsembril 2026 versioonidega azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ja openai 3.63.0, kasutades reaalajas projekti:
ressursside, projektiühenduse, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ja `errors` loomine, lõpliku filtriga väärtusel `gen_ai.agent.version`, kontrollitud
mõlemat tüüpi viibade toorloenduse suhtes; `trace`, `latency` ja `tokens` varasema käivituse korral),
`create_evaluation_rule.py` (hindajad, continuous, list, results, pause, resume, delete) ning puhastamine.
Päring `errors` ei tagastanud ridu, sest midagi ei ebaõnnestunud, seega ei kontrollitud selle tõrkeharu toimimist reaalajas.
**Pole reaalajas kontrollitud:** ajastatud reegel, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
tööriistakutse tõrgete päringud, teavitusreeglid ja portaali vaated. Võrguühendust pole vaja
`tests/test_production_monitoring.py` ühiktestide käitamiseks.

## Puhastamine

Kustutage järgmises järjekorras. Kõigepealt ajastatud reeglid, et need lõpetaks arvelduse:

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

## Tõrkeotsing

| Sümptom | Lahendus |
|---|---|
| Päringud ei tagasta ridu | Oodake pärast käivitamist mõni minut; kontrollige ajavahemikku ja `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Aeglane masin; määrake `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Hindamiskäivitused lõpevad tõrkega | Kutsuge agenti projekti Responsesi lõpp-punkti kaudu, kasutades `agent_reference`. |
| Hindamisreegli taotlus lükatakse tagasi | Andke projekti hallatavale identiteedile **Foundry Useri** õigused Foundry ressursile. |
| Päring on keelatud | Lisage **Log Analytics Readeri** (ja kaitstud tabelite jaoks Privileged Monitoring Data Readeri õigused). |
| Päringu API tagastab HTTP 429 | Abifunktsioon ootab ja proovib uuesti; vähendage ajavahemikku. |
| Loendused näivad kahekordsed | Loendate kliendi- ja teenuseviipasid; filtreerige väärtuse järgi `gen_ai.agent.version`. |

## Allikad

- [Foundry agentide jälgimise seadistamine](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Kliendipoolne jälgimine (eelversioonis)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Pidev ja ajastatud hindamine (eelversioonis)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agentide jälgimise armatuurlaud](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Järgmised sammud

- Kasutage neid signaale agendi täiustamiseks [9. õppetunnis](../../../lesson-9-agent-optimizer).
- Väravate hindamine enne väljalaskeid ja turvaline tarnimine [13. õppetunnis](../../../lesson-13-agent-cicd).
- Ajastage korduvad või sündmuspõhised käivitused [10. õppetund: rutiinid](../lesson-10-routines/README.md) (eelversioonis).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->