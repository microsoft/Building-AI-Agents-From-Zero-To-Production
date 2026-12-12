# Õppetund 12: agentide jälgimine tootmiskeskkonnas (jälgimine, KQL, pidev hindamine)

> **Olek:** kontrollitud 10. detsembril 2026. Serveripoolne jälgimine on üldiselt saadaval; kliendipoolne
> jälgimine, pidev hindamine ja hindamismärguanded on **(eelvaates)**. Toimingud, mis käivitati
> reaalajas Microsoft Foundry projektiga, on loetletud jaotises **Valideeritu**.

[Õppetund 3](../lesson-3-agent-evals/README.md) õpetas teid agenti enne käivitamist hindama ja
tutvustas vaadeldavust. See õppetund käsitleb aega **pärast käivitamist**: saate teada, mida päris kasutajad
kogevad, kui kiire ja kulukas see on ning kas kvaliteet halveneb, ilma et peaksite logisid käsitsi läbi vaatama.

## Mida õpite

- Ühendage tööruumipõhine **Application Insightsi** ressurss Foundry projektiga, et iga agendi käivitus tekitaks jälgi.
- Lisage **kliendipoolne jälgimine** (eelvaates) et teie enda kood ja agendi käivitus kasutaksid sama jälje ID-d.
- Pärige telemeetriat **KQL-i abil**: viimaste käivituste, latentsusaja protsentiilide, veamäära, tokenikasutuse ja kulu kohta.
- Lisage **pideva hindamise reegel** (eelvaates) et osa reaalajas vastustest hinnataks automaatselt, ja seejärel vaadake tulemusi.
- Saage teada, mida `azd ai agent monitor` teeb (ainult majutatud agentide puhul) ja milline on märguannete roll.

## Eeltingimused

- Õppetunnid 1–3 läbitud; Microsoft Foundry projekt, milles on `gpt-5.1` juurutus; `az login` läbitud.
- Python 3.12+ ja `pip install -r requirements.txt` hoidla juurkaustas, lisaks
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- õigused Application Insightsi ressursi ja Log Analyticsi tööruumi loomiseks ning **Log Analyticsi lugeja**
  õigused nende jaoks päringute käitamiseks ning **Foundry kasutaja** projekti hallatava identiteedi jaoks (mida hindamisreeglid vajavad).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ja täitke kohatäitjad.

## 1. Ühendage Application Insights projektiga

Looge Log Analyticsi tööruum ja tööruumipõhine Application Insightsi ressurss ning ühendage need:
valige Foundry portaalis **Kasutamine > Haldus** (või **Koosta > Agendid > Jäljed**) ja **Ühenda** Application Insightsi ressurss. Seejärel liiguvad viipade ja majutatud agentide serveripoolsed jäljed automaatselt;
te ei pea koodi lisama.
Portaal teeb seda ühe klõpsuga. Skriptimise korral looge ressursid käsuga

, seejärel lisage projektile `az`ühendus kategooriaga
ühendus on projekti alamüksus ARM-is `AppInsights` (Lisage ühendusstring):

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

väärtusena `.env` ja komponendi ARM-i ID väärtusena `APPLICATIONINSIGHTS_CONNECTION_STRING` . App Insightsi ressursi loomisel luuakse teie ressursirühma ka
`APPINSIGHTS_RESOURCE_ID`Tõrgete anomaaliad *nutikas tuvastaja* märguandereegel; pidage seda meeles jaotises
Puhastamine [Puhastamine](#clean-up).

## 2. Looge agent ja väljastage jäljed

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (kliendipoolse jälgimisega, **eelvaates**) konfigureerib Azure Monitori eksportija, esitab projekti Responsesi lõpp-punkti kaudu kolm
küsimust ja prindib välja **jälje ID**. Päringud tuleb saata
projekti lõpp-punkti kaudu koos `agent_reference`-iga, vastasel juhul ei näe pidev hindamine neid.
Viipasid ega vastuseid **ei** salvestata, kui te ei edasta `--record-content`; kasutage seda ainult arenduses.
`--entra-auth` ekspordib ühendusstringi võtme asemel teie Entra identiteediga (pole reaalajas kontrollitud).

Telemeetria ilmumine Application Insightsis võtab mõne minuti. Oodake üks kord ja tehke seejärel päring. Kohe pärast Application Insightsi
ühendamist võib teenusel kuluda mitu minutit, enne kui serveripoolseid spanne sinna suunama hakatakse:
reaalajas kontrollis saatsid kolm esimest käivitust kohe pärast ühendamist ainult kliendipoolseid spanne ning
hiljem saadetud käivitused mõlemat tüüpi. Kui serveripoolsed spannid puuduvad, saatke pärast lühikest ootamist veel küsimusi.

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

Ülaltoodud hinnad on kohatäited; kasutage Foundry hinnakirjas olevaid kehtivaid hindu.
Agendi spanne salvestatakse tabelisse `dependencies` . Päringutes kasutatavad väljad, mida kõiki reaalajas käivitamisel täheldati:

| Väli `customDimensions` | Tähendus |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Milline agent ja versioon spanni tekitas |
| `gen_ai.request.model`, `gen_ai.response.model` | Taotletud mudel ja vastanud mudel (vastusele lisatakse kuupäevalaiend) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeneid mudeli kutse kohta, `chat` spannidel |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Jälje ühendamine vestluse või vastusega |

Kaks asja, mis inimesi üllatavad:

- **Iga käivitus kuvatakse kaks korda..** Teenus väljastab `invoke_agent <name>:<version>` ning kliendipoolse jälgimise korral väljastab teie protsess
  oma `invoke_agent <name>`. Teenuse spanni puhul on `gen_ai.agent.version`; käivituste, mahu ja
  tõrgete päringutes jäetakse alles ainult see spann, nii et iga käivitus loetakse üks kord.
- **Mudelite nimedele lisatakse kuupäevalaiend** (näiteks `gpt-5.1-2025-11-13`), seega rühmitage mudeli, mitte juurutuse nime järgi.

Reaalajas käivitamisel täheldati (3 küsimuse puhul): `chat` p50 umbes 1,7 s, teenuse `invoke_agent` p50 umbes 2,5 s ning
266 sisend- ja 505 väljundtokenit. Tõrgete päring ei tagastanud ridu, sest tõrkeid ei esinenud. Tööriistakutse
tõrgete päringud (`execute_tool`) koostatakse samamoodi, kuid neid **pole reaalajas kontrollitud**: demonstratsiooniagendil pole tööriistu.

## 4. Hinnake reaalajas liiklust pideva hindamise abil (eelvaates)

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

Reegel käivitub `responseCompleted`ja valib vastustest protsendi (`--sampling-rate`) ning piirab kulu parameetriga
`--max-hourly-runs` (teenuse vaikesäte on 100 käivitust tunnis). Igast valimisse sattunud vastusest saab üks hindamis
käivitus, mida hindajad hindavad (vaikimisi: asjakohasus, ülesandest kinnipidamine, vägivald). Kasutage päris
liikluse puhul väikest valimimäära. Üks `scheduled` variant (`--interval-hours`, `--max-traces`) hindab hiljutisi jälgi ajastatud käivitusega; see on
**eelvaates** ja seda **pole reaalajas kontrollitud**.

Reaalajas tulemus: kolm vastust andsid kolm lõpetatud käivitust. Agendile õigesti keeldutud teemaväline päring
sai asjakohasuse eest hindeks 1,0 ega ületanud seda lävendit. See tuletab meelde, et enne tegutsemist tuleb tõrked läbi vaadata:
keeldumine võib olla õige käitumine.

**Milline API??** Kursus kasutab `openai_client.evals.create` koos `project_client.evaluation_rules.create_or_update`
-iga, sest seda kirjeldab praegu Learn-i pideva hindamise leht. OpenAI SDK väljastab teate,
`DeprecationWarning` et Evals API on aegunud, ning Learn seda ei maini. Kontrollige lehte uuesti
enne selle lahenduse kasutuselevõttu; selles õppetunnis asendust ei oletata.

## 5. Jälgige reaalajas logisid käsuga `azd ai agent monitor`

Majutatud **agendi** puhul (õppetundides 4, 5 ja 8) saate konteineri logisid voogedastada:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

See ei tööta selle õppetunni viibaagendi puhul. Lipud kontrolliti versiooniga `azd ai agent monitor
--help` (azd agents 1.3.1) kuid käsku **pole reaalajas kontrollitud**.

## 6. Märguanded ja armatuurlaud (mis edasi)

Pole reaalajas kontrollitud, välja arvatud see, et Application Insightsi loomisel luuakse ka *Tõrgete anomaaliate* märguandereegel.
Foundry **Koosta > Agendid > Jälgi** vahekaardil kuvatakse korduvad hindamised, ajastatud punase meeskonna testid (eelvaates)
ja hindamismärguanded (eelvaates). Järgmine samm on Azure Monitori märguandereeglid teie enda KQL-päringute põhjal, (näiteks kui veamäär ületab
lävendi) ; looge need jaotises „Valideeritu“ olevate päringute põhjal. `kql_queries.py`.

## Valideeritu

Valideeritud 10. detsembril 2026 versioonidega azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ja openai 3.63.0, päris projekti põhjal:
ressursside ja projektiühenduse loomine, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ning `errors` koos lõpliku filtriga `gen_ai.agent.version`, kontrollitud
mõlemat tüüpi spanne hõlmava toorloenduse suhtes; `trace`, `latency` ning `tokens` varasema käivituse puhul),
`create_evaluation_rule.py` (hindajad, pidev, loend, tulemused, peatamine, jätkamine, kustutamine) ja puhastamine.
Päring `errors` ei tagastanud ridu, sest tõrkeid ei esinenud, seega ei kontrollitud selle tõrketeed reaalajas.
**Pole reaalajas kontrollitud:** ajastatud reegel, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
tööriistakutse tõrgete päringud, märguandereeglid ja portaali vaated. Võrguühenduseta testid jaotises
`tests/test_production_monitoring.py` ei vaja võrguühendust.

## Puhastamine

Kustutage selles järjekorras. Kõigepealt ajastatud reeglid, et need lõpetaksid kulu tekitamise:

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
| Päringud ei tagasta ridu | Oodake pärast käivitust mõni minut; kontrollige ajavahemikku ja `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Aeglane masin; määrake `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Hindamiskäivitused lõpevad tõrkega | Kutsuge agenti projekti Responsesi lõpp-punkti kaudu koos `agent_reference`. |
| Hindamisreegli taotlus lükatakse tagasi | Andke projekti hallatavale identiteedile **Foundry kasutaja** õigus Foundry ressursile. |
| Päring on keelatud | Lisage **Log Analyticsi lugeja** (ja kaitstud tabelite jaoks Privileged Monitoring Data Reader). |
| Päringu API tagastab HTTP 429 | Abifunktsioon ootab ja proovib uuesti; vähendage ajavahemikku. |
| Loendused näivad kahekordsed | Loendate kliendi- ja teenusespanne; filtreerige välja `gen_ai.agent.version`. |

## Allikad

- [Foundry agentide jälgimise seadistamine](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Kliendipoolne jälgimine (eelvaates)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Pidev ja ajastatud hindamine (eelvaates)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agentide jälgimise armatuurlaud](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Järgmised sammud

- Kasutage neid signaale agendi täiustamiseks [õppetunnis 9](../../../lesson-9-agent-optimizer).
- Seadke väljalasetele hindamistulemuste põhjal värav ja juurutage turvaliselt [õppetunnis 13](../../../lesson-13-agent-cicd).
- Ajastage korduvad või sündmuspõhised käivitused [õppetund 10: rutiinid](../lesson-10-routines/README.md) (eelvaates).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->