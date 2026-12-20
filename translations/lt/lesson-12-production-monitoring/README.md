# 12 pamoka: agentų stebėjimas produkcinėje aplinkoje (atsekamumas, KQL, nuolatinis vertinimas)

> **Būsena:** patikrinta 2026 m. gruodžio 10 d. Serverio pusės atsekamumas paprastai prieinamas; kliento pusės
> atsekamumas, nuolatinis vertinimas ir vertinimo įspėjimai yra **(peržiūros versija)**. Veiksmai, atlikti
> tiesioginiame Microsoft Foundry projekte, pateikti skiltyje **Kas patikrinta**.

[3 pamoka](../lesson-3-agent-evals/README.md) išmokė įvertinti agentą prieš paleidžiant ir
pristatė stebimumą. Šioje pamokoje kalbama apie tai, kas vyksta **po paleidimo**: sužinosite, ką patiria tikrieji naudotojai
kaip greitai tai vyksta ir kiek kainuoja, taip pat ar kokybė prastėja, neperžiūrint žurnalų rankiniu būdu.

## Ko išmoksite

- Prijungti darbo srities pagrindu sukurtą **Application Insights** išteklių prie Foundry projekto, kad būtų generuojami kiekvieno agento vykdymo atsekamumo duomenys.
- Pridėti **kliento pusės atsekamumą** (peržiūros versija) kad jūsų kodas ir agento vykdymas naudotų tą patį atsekamumo ID.
- Užklausti telemetrijos duomenų naudodami **KQL**: naujausiems vykdymams, delsos procentiliams, klaidų dažniui, žetonų naudojimui ir kainai peržiūrėti.
- Pridėti **nuolatinio vertinimo taisyklę** (peržiūros versija) kad gyvų atsakymų pavyzdys būtų įvertintas automatiškai, o tada peržiūrėti balus.
- Sužinoti, ką `azd ai agent monitor` daro (tik priglobtiems agentams) ir kur praverčia įspėjimai.

## Būtinosios sąlygos

- Atliktos 1–3 pamokos; Microsoft Foundry projektas su `gpt-5.1` diegimu; `az login` atlikta.
- Python 3.12+ ir `pip install -r requirements.txt` repozitorijos šakniniame kataloge, taip pat
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- teisės kurti Application Insights išteklių ir Log Analytics darbo sritį, **Log Analytics Reader**
  vaidmuo, suteiktas juose, kad būtų galima vykdyti užklausas, ir **Foundry User** vaidmuo, suteiktas projekto valdomai tapatybei (būtinas vertinimo taisyklėms).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ir užpildyti vietaženklius.

## 1. Prijunkite Application Insights prie projekto

Sukurkite Log Analytics darbo sritį ir darbo srities pagrindu sukurtą Application Insights išteklių, tada juos prijunkite:
Foundry portale pasirinkite **Operuoti > Administravimas** (arba **Kurti > Agentai > Atsekamumo duomenys**) ir **Prijungti** Application Insights
išteklių. Tada raginimų ir priglobtų agentų serverio pusės atsekamumo duomenys perduodami automatiškai;
jums nereikia pridėti jokio kodo.

Portale tai atliekama vienu spustelėjimu. Norėdami tai atlikti naudodami scenarijų, sukurkite išteklius naudodami `az`, tada pridėkite projekto
kategorijos ryšį `AppInsights` (ryšys ARM aplinkoje yra projekto antrinis elementas):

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

Įrašykite ryšio eilutę į `.env` kaip `APPLICATIONINSIGHTS_CONNECTION_STRING` ir komponento ARM ID kaip
`APPINSIGHTS_RESOURCE_ID`. Kuriant App Insights išteklių taip pat sukuriama *Anomalijų dėl nesėkmių* išmaniojo aptikimo
įspėjimo taisyklė jūsų išteklių grupėje; nepamirškite jos, kai [valysite išteklius](#clean-up).

## 2. Sukurkite agentą ir generuokite atsekamumo duomenis

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (kliento pusės atsekamumas **peržiūros versija**) sukonfigūruoja Azure Monitor eksportavimo įrankį, užduoda tris
klausimus naudodama projekto Responses galinį punktą ir išveda **atsekamumo ID**. Užklausos turi būti siunčiamos per
projekto galinį punktą su `agent_reference`; priešingu atveju nuolatinis vertinimas jų nematys.
Raginimai ir atsakymai **nėra** įrašomi, nebent nurodysite `--record-content`; naudokite tai tik kūrimo aplinkoje.
`--entra-auth` eksportuoja duomenis naudojant jūsų Entra tapatybę, o ne ryšio eilutės raktą (tiesiogiai nepatikrinta).

Telemetrijos duomenys Application Insights pasirodo po kelių minučių. Palaukite ir tada vykdykite užklausą. Iškart po to, kai
prijungiate Application Insights, paslaugai gali prireikti kelių minučių, kad ji pradėtų nukreipti serverio pusės atkarpas į šį išteklių:
tiesioginio tikrinimo metu pirmieji trys vykdymai, išsiųsti iškart po prijungimo, pateikė tik kliento pusės atkarpas, o
vėliau išsiųsti vykdymai pateikė abiejų tipų atkarpas. Jei trūksta serverio pusės atkarpų, po trumpos pertraukos išsiųskite daugiau klausimų.

## 3. Užklauskite telemetrijos duomenų naudodami KQL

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

Pirmiau pateiktos kainos yra vietaženkliai; naudokite dabartinius skaičius iš Foundry kainų puslapio.
Agentų atkarpos įrašomos į lentelę `dependencies` . Užklausose naudojami laukai, visi pastebėti tiesioginio vykdymo metu:

| Laukas `customDimensions` | Reikšmė |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Kuris agentas ir versija sugeneravo atkarpą |
| `gen_ai.request.model`, `gen_ai.response.model` | Prašytas modelis ir atsakymą pateikęs modelis (atsakyme pateikiama datos priesaga) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Kiekvieno modelio iškvietimo žetonai, esantys `chat` atkarpose |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Susieti atsekamumo duomenis su pokalbiu arba atsakymu |

Du dalykai, kurie nustebina žmones:

- **Kiekvienas vykdymas rodomas du kartus.** Paslauga generuoja `invoke_agent <name>:<version>` ir, kai naudojamas kliento pusės atsekamumas,
  jūsų procesas generuoja `invoke_agent <name>`. Paslaugos atkarpoje yra `gen_ai.agent.version`; vykdymo, apimties ir
  klaidų užklausos palieka tik ją, todėl kiekvienas vykdymas suskaičiuojamas vieną kartą.
- **Modelių pavadinimuose yra datos priesaga** (pavyzdžiui, `gpt-5.1-2025-11-13`), todėl grupuokite pagal modelį, o ne pagal diegimo pavadinimą.

Tiesioginio vykdymo metu pastebėta (3 klausimai): `chat` p50 maždaug 1,7 sek., paslaugos `invoke_agent` p50 maždaug 2,5 sek. ir
266 įvesties bei 505 išvesties žetonai. Klaidų užklausa negrąžino eilučių, nes nebuvo jokių klaidų. Įrankių iškvietimų
nesėkmių užklausos (`execute_tool`) rašomos taip pat, tačiau jų **tiesiogiai patikrinti nepavyko**: demonstracinis agentas neturi įrankių.

## 4. Įvertinkite tiesioginį srautą naudodami nuolatinį vertinimą (peržiūros versija)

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

Taisyklė suveikia pagal `responseCompleted`, atrenka tam tikrą atsakymų procentą (`--sampling-rate`) ir apriboja kainą naudodama
`--max-hourly-runs` (numatytoji paslaugos reikšmė – 100 vykdymų per valandą). Kiekvienas atrinktas atsakymas tampa vienu vertinimo
vykdymu, kurį įvertina vertintojai (numatyta: aktualumas, užduoties vykdymas, smurtas). Tikrame
sraute naudokite mažą atrankos dažnį. A `scheduled` varianto (`--interval-hours`, `--max-traces`) metu naujausi atsekamumo duomenys įvertinami pagal grafiką; ši funkcija yra
**peržiūros versijos** ir buvo **tiesiogiai nepatikrinta**.

Tiesioginio vykdymo rezultatas: trys atsakymai sugeneravo tris užbaigtus vykdymus. Agentas teisingai
atsisakė atsakyti į su tema nesusijusią užklausą; aktualumo įvertis buvo 1,0, todėl slenkstis nebuvo pasiektas. Tai primena, kad prieš imantis veiksmų reikia peržiūrėti nesėkmes:
atsisakymas gali būti tinkamas elgesys.

**Kurį API?** Kurse naudojamas `openai_client.evals.create` ir `project_client.evaluation_rules.create_or_update`
nes būtent tai šiandien dokumentuojama Learn nuolatinio vertinimo puslapyje. OpenAI SDK pateikia įspėjimą,
`DeprecationWarning` kad Evals API nebenaudojama, o Learn apie tai neužsimena. Dar kartą patikrinkite puslapį
prieš remdamiesi šiuo sprendimu; šioje pamokoje nepateikiamos spėlionės apie pakaitalą.

## 5. Stebėkite tiesioginius žurnalus naudodami `azd ai agent monitor`

Jei naudojate **priglobtą** agentą (4, 5 ir 8 pamokose) galite perduoti srautu konteinerio žurnalus:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Šis būdas netinka šioje pamokoje aptariamam raginimų agentui. Žymės buvo patikrintos naudojant `azd ai agent monitor
--help` (azd agents 1.3.1) tačiau komanda buvo **tiesiogiai nepatikrinta**.

## 6. Įspėjimai ir ataskaitų sritis (kas toliau)

Tiesiogiai nepatikrinta, išskyrus tai, kad kuriant Application Insights taip pat sukuriama *Anomalijų dėl nesėkmių* įspėjimo taisyklė.
Foundry skirtuko **Kurti > Agentai > Stebėti** srityje rodomi pasikartojantys vertinimai, suplanuotas raudonosios komandos testavimas (peržiūros versija)
ir vertinimo įspėjimai (peržiūros versija). Kitas žingsnis – kurti Azure Monitor įspėjimo taisykles pagal savo KQL (pavyzdžiui, kai klaidų dažnis viršija
slenkstinę reikšmę) , remiantis skilties `kql_queries.py`.

## Kas patikrinta

Patikrinta 2026 m. gruodžio 10 d. naudojant azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ir openai 3.63.0 tiesioginiame projekte:
išteklių ir projekto ryšio kūrimas, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ir `errors` naudojant galutinį filtrą pagal `gen_ai.agent.version`, patikrinta
palyginus su neapdorotu abiejų tipų atkarpų skaičiumi; `trace`, `latency` ir `tokens` ankstesnio vykdymo metu),
`create_evaluation_rule.py` (vertintojai, continuous, list, results, pause, resume, delete) ir išteklių valymas.
Užklausa `errors` negrąžino eilučių, nes nebuvo jokių klaidų, todėl jos nesėkmės scenarijus tiesiogiai nebuvo išbandytas.
**Tiesiogiai nepatikrinta:** suplanuota taisyklė, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
įrankių iškvietimų nesėkmių užklausos, įspėjimo taisyklės ir portalo rodiniai. Neprisijungus atliekamiems testams, esantiems
`tests/test_production_monitoring.py` nereikia tinklo.

## Išvalymas

Naikinkite šia tvarka. Pirmiausia suplanuotas taisykles, kad jos nustotų kainuoti:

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

## Trikčių šalinimas

| Požymis | Sprendimas |
|---|---|
| Užklausos negrąžina eilučių | Palaukite kelias minutes po vykdymo; patikrinkite laiko intervalą ir `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Lėtas kompiuteris; nustatykite `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Vertinimo vykdymai baigiasi nesėkme | Kreipkitės į agentą per projekto Responses galinį punktą su `agent_reference`. |
| Vertinimo taisyklė atmesta | Suteikite projekto valdomai tapatybei **Foundry User** vaidmenį Foundry ištekliuje. |
| Užklausa uždrausta | Pridėkite **Log Analytics Reader** (ir Privileged Monitoring Data Reader vaidmenis, skirtus apsaugotoms lentelėms). |
| HTTP 429 iš užklausų API | Pagalbinė funkcija laukia ir bando dar kartą; sumažinkite intervalą. |
| Skaičiai atrodo padvigubinti | Skaičiuojate kliento ir paslaugos atkarpas; filtruokite pagal `gen_ai.agent.version`. |

## Šaltiniai

- [Konfigūruokite Foundry agentų atsekamumą](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Kliento pusės atsekamumas (peržiūros versija)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Nuolatinis ir suplanuotas vertinimas (peržiūros versija)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agentų stebėjimo ataskaitų sritis](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Tolesni veiksmai

- Naudokite šiuos signalus agentui tobulinti [9 pamokoje](../../../lesson-9-agent-optimizer).
- Užtikrinkite, kad leidimai atitiktų vertinimų kriterijus, ir saugiai diekite [13 pamokoje](../../../lesson-13-agent-cicd).
- Suplanuokite pasikartojančius arba įvykiais pagrįstus vykdymus naudodami [10 pamoka: procedūros](../lesson-10-routines/README.md) (peržiūros versija).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->