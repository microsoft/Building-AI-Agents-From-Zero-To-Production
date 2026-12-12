# 12 pamoka. Agentų stebėjimas gamybinėje aplinkoje (sekimas, KQL, nuolatinis vertinimas)

> **Būsena:** patikrinta 2026 m. gruodžio 10 d. Sekimas serverio pusėje paprastai prieinamas; sekimas kliento pusėje
> sekimas, nuolatinis vertinimas ir Evaluation Alerts yra **(peržiūros versijos)**. Veiksmai, atlikti
> su veikiančiu Microsoft Foundry projektu, išvardyti skiltyje **Kas patikrinta**.

[3 pamoka](../lesson-3-agent-evals/README.md) išmokė įvertinti agentą prieš paleidžiant ir
pristatė stebimumą. Šioje pamokoje kalbama apie tai, kas vyksta **po paleidimo**: sužinosite, ką patiria tikrieji naudotojai,
kaip greitai ir brangiai tai vyksta ir ar kokybė prastėja, nereikės rankiniu būdu skaityti žurnalų.

## Ko išmoksite

- Prijungti darbo srities pagrindu sukurtą **Application Insights** išteklių prie Foundry projekto, kad kiekvieno agento vykdymo metu būtų kuriami sekimo duomenys.
- Pridėti **sekimą kliento pusėje** (peržiūros versija) kad jūsų kodas ir agento vykdymas naudotų tą patį sekimo ID.
- Užklausomis pasiekti telemetrijos duomenis naudojant **KQL**: naujausius vykdymus, delsos procentilius, klaidų dažnį, žetonų naudojimą ir išlaidas.
- Pridėti **nuolatinio vertinimo taisyklę** (peržiūros versija) kad būtų automatiškai įvertinama dalis veikiančių atsakymų, o tada peržiūrėti įvertinimus.
- Žinoti, ką veikia `azd ai agent monitor` veikia (tik priglobtiems agentams) ir kur taikomi įspėjimai.

## Būtinosios sąlygos

- Baigtos 1–3 pamokos; Microsoft Foundry projektas su `gpt-5.1` diegimu; `az login` baigta.
- Python 3.12+ ir `pip install -r requirements.txt` saugyklos šakniniame kataloge, taip pat
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- teisės kurti Application Insights išteklių ir Log Analytics darbo sritį, **Log Analytics skaitytojo**
  teisės juose vykdyti užklausas ir **Foundry naudotojo** teisės projekto valdomai tapatybei (kurios reikalingos vertinimo taisyklėms).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` ir užpildyti vietaženklius.

## 1. Prijunkite Application Insights prie projekto

Sukurkite Log Analytics darbo sritį ir darbo srities pagrindu sukurtą Application Insights išteklių, tada jį prijunkite:
Foundry portale pasirinkite **Operate > Admin** (arba **Build > Agents > Traces**) ir **Connect** Application Insights
išteklių. Tada serverio pusės sekimo duomenys apie raginimus ir priglobtus agentus perduodami automatiškai;
jokio kodo pridėti nereikia.

Portale tai atliekama vienu spustelėjimu. Jei norite tai atlikti scenarijumi, sukurkite išteklius naudodami `az`, tada pridėkite prie projekto
kategorijos ryšį `AppInsights` (ryšys ARM struktūroje yra projekto antrinis išteklius):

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

Įrašykite ryšio eilutę į `.env` kaip `APPLICATIONINSIGHTS_CONNECTION_STRING` o komponento ARM ID – kaip
`APPINSIGHTS_RESOURCE_ID`. Kuriant App Insights išteklių taip pat sukuriama *Failure Anomalies* išmaniojo detektoriaus
įspėjimo taisyklė išteklių grupėje; nepamirškite jos atlikdami [valymą](#clean-up).

## 2. Sukurkite agentą ir generuokite sekimo duomenis

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (sekimas kliento pusėje, **peržiūros versija**) sukonfigūruoja Azure Monitor eksportavimo priemonę, užduoda tris
klausimus per projekto Responses galinį punktą ir išveda **sekimo ID**. Užklausos turi būti siunčiamos per
projekto galinį punktą su `agent_reference`, nes kitaip nuolatinis vertinimas jų nematys.
Raginimai ir atsakymai **nėra** įrašomi, nebent nurodysite `--record-content`; naudokite tai tik kurdami.
`--entra-auth` eksportuoja duomenis naudojant jūsų Entra tapatybę, o ne ryšio eilutės raktą (veikiančioje aplinkoje nepatikrinta).

Gali praeiti kelios minutės, kol telemetrija pasirodys Application Insights. Palaukite, tada vykdykite užklausą. Iškart po to, kai
prijungiate Application Insights, gali praeiti kelios minutės, kol paslauga pradės į jį nukreipti sekimo duomenis serverio pusėje:
atliekant patikrą veikiančioje aplinkoje, pirmieji trys vykdymai, išsiųsti iškart po prijungimo, pateikė tik kliento pusės sekimo duomenis, o
vėliau išsiųsti vykdymai pateikė abiejų pusių duomenis. Jei trūksta serverio pusės sekimo duomenų, po trumpos pauzės išsiųskite daugiau klausimų.

## 3. Telemetrijos užklausos naudojant KQL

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

Pirmiau pateiktos kainos yra pavyzdinės; naudokite naujausius skaičius iš Foundry kainodaros puslapio.
Agentų sekimo duomenys patenka į `dependencies` lentelę. Užklausose naudojami laukai, visi pastebėti vykdant veikiančioje aplinkoje:

| Laukas lentelėje `customDimensions` | Reikšmė |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Kuris agentas ir versija sugeneravo sekimo duomenis |
| `gen_ai.request.model`, `gen_ai.response.model` | Prašytas modelis ir atsakymą pateikęs modelis (atsakyme yra datos priesaga) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Žetonai kiekvienam modelio iškvietimui, sekimo duomenyse `chat` sekimo duomenų |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Susiekite sekimą su pokalbiu arba atsakymu |

Du dalykai, kurie nustebina žmones:

- **Kiekvienas vykdymas rodomas du kartus..** Paslauga pateikia `invoke_agent <name>:<version>` o įjungus sekimą kliento pusėje,
  jūsų procesas pateikia `invoke_agent <name>`. Paslaugos sekimo duomenyse yra `gen_ai.agent.version`; vykdymo, apimties ir
  klaidų užklausose naudojami tik šie duomenys, todėl kiekvienas vykdymas suskaičiuojamas vieną kartą.
- **Modelių pavadinimuose yra datos priesaga** (pavyzdžiui, `gpt-5.1-2025-11-13`), todėl grupuokite pagal modelį, o ne pagal diegimo pavadinimą.

Veikiančioje aplinkoje pastebėta (3 klausimai): `chat` p50 – apie 1,7 s, paslaugos `invoke_agent` p50 – apie 2,5 s, ir
266 įvesties bei 505 išvesties žetonai. Klaidų užklausa negrąžino eilučių, nes niekas nesugedo. Įrankio iškvietimo
klaidų užklausos (`execute_tool`) rašomos taip pat, tačiau jų **veikiančioje aplinkoje nepatikrinta**: demonstracinis agentas neturi įrankių.

## 4. Įvertinkite gyvą srautą naudodami nuolatinį vertinimą (peržiūros versija)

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

Taisyklė suveikia pagal `responseCompleted`, atrenka tam tikrą atsakymų procentą (`--sampling-rate`) ir apriboja išlaidas naudodama
`--max-hourly-runs` (numatytoji paslaugos riba – 100 vykdymų per valandą). Kiekvienas atrinktas atsakymas tampa vienu vertinimo
vykdymu, kurį įvertina vertintuvai (numatytieji: aktualumas, užduoties laikymasis, smurtas). Naudokite mažą atrankos dažnį tikrame
sraute. A `scheduled` variantas (`--interval-hours`, `--max-traces`) pagal tvarkaraštį įvertina naujausius sekimo duomenis; ši funkcija yra
**peržiūros versija** ir buvo **nepatikrinta veikiančioje aplinkoje**.

Rezultatas veikiančioje aplinkoje: trys atsakymai sukūrė tris užbaigtus vykdymus. Agentas teisingai
atsisakytą vykdyti ne į temą pateiktą užklausą įvertino 1,0 pagal aktualumą, todėl ji neatitiko šios ribos. Tai primena, kad prieš imantis veiksmų reikia
peržiūrėti nesėkmes: atsisakymas gali būti teisingas elgesys.

**Kuri API??** Kursuose naudojama `openai_client.evals.create` ir `project_client.evaluation_rules.create_or_update`
nes būtent tai šiuo metu aprašyta Learn nuolatinio vertinimo puslapyje. OpenAI SDK išveda pranešimą,
`DeprecationWarning` kad Evals API nebenaudojama, o Learn apie ją neužsimena.
Prieš kurdami pagal šią informaciją, dar kartą patikrinkite puslapį; šioje pamokoje pakaitalas nespėliojamas.

## 5. Stebėkite veikiančius žurnalus naudodami `azd ai agent monitor`

Jei turite **priglobtą** agentą (4., 5. ir 8. pamokose) galite srautiniu būdu peržiūrėti konteinerio žurnalus:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Ši funkcija neveikia šios pamokos raginimų agentui. Vėliavėlės patikrintos naudojant `azd ai agent monitor
--help` (azd agents 1.3.1) tačiau komanda buvo **nepatikrinta veikiančioje aplinkoje**.

## 6. Įspėjimai ir ataskaitų sritis (kas toliau)

Nepatikrinta veikiančioje aplinkoje; išimtis – kuriant Application Insights sukuriama ir *Failure Anomalies* įspėjimo taisyklė.
Foundry skirtuko **Build > Agents > Monitor** rodinyje pateikiami pasikartojantys vertinimai, suplanuotas raudonosios komandos testavimas (peržiūros versija)
ir Evaluation Alerts (peržiūros versija). Kitas žingsnis – sukurti Azure Monitor įspėjimo taisykles pagal savo KQL (pavyzdžiui, kai klaidų dažnis viršija
ribinę vertę) ; kurkite jas pagal užklausas, pateiktas skiltyje `kql_queries.py`.

## Kas patikrinta

Patikrinta 2026 m. gruodžio 10 d. naudojant azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 ir openai 3.63.0, veikiant su realiu projektu:
išteklių kūrimas, projekto ryšys, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` ir `errors` su galutiniu filtru pagal `gen_ai.agent.version`, patikrinta
palyginus su neapdorotu abiejų sekimo duomenų tipų skaičiumi; `trace`, `latency` ir `tokens` ankstesnio vykdymo metu),
`create_evaluation_rule.py` (vertintuvai, nuolatinis vertinimas, sąrašas, rezultatai, pristabdymas, tęsimas, naikinimas) ir išteklių valymas.
Užklausa `errors` negrąžino eilučių, nes niekas nesugedo, todėl jos nesėkmės scenarijus nebuvo išbandytas veikiančioje aplinkoje.
**Nepatikrinta veikiančioje aplinkoje:** suplanuota taisyklė, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
įrankio iškvietimo klaidų užklausos, įspėjimų taisyklės ir portalo rodiniai. Neprisijungus vykdomiems bandymams, esantiems
`tests/test_production_monitoring.py` , tinklo nereikia.

## Išvalymas

Naikinkite nurodyta tvarka. Pirmiausia suplanuotas taisykles, kad jos nustotų generuoti sąskaitas:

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
| Užklausos negrąžina eilučių | Po vykdymo palaukite kelias minutes; patikrinkite laikotarpį ir `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Lėtas kompiuteris; nustatykite `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Vertinimo vykdymai baigiasi nesėkmingai | Iškvieskite agentą per projekto Responses galinį punktą su `agent_reference`. |
| Vertinimo taisyklės vykdymas uždraustas | Suteikite projekto valdomai tapatybei **Foundry naudotojo** teisę Foundry ištekliui. |
| Užklausa uždrausta | Pridėkite **Log Analytics skaitytojo** (ir apsaugotų lentelių privilegijuotojo stebėjimo duomenų skaitytojo teises). |
| HTTP 429 iš užklausų API | Pagalbinė priemonė laukia ir bando dar kartą; sumažinkite laikotarpį. |
| Skaičiai atrodo padvigubėję | Skaičiuojate kliento ir paslaugos sekimo duomenis; filtruokite pagal `gen_ai.agent.version`. |

## Šaltiniai

- [Nustatykite Foundry agentų sekimą](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Sekimas kliento pusėje (peržiūros versija)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Nuolatinis ir suplanuotas vertinimas (peržiūros versija)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Agentų stebėjimo ataskaitų sritis](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Tolesni veiksmai

- Naudokite šiuos signalus agentui tobulinti [9 pamokoje](../../../lesson-9-agent-optimizer).
- Prieš išleisdami įvertinkite leidimus ir saugiai pristatykite juos [13 pamokoje](../../../lesson-13-agent-cicd).
- Suplanuokite pasikartojančius arba įvykių inicijuojamus vykdymus naudodami [10 pamoka: procedūros](../lesson-10-routines/README.md) (peržiūros versija).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->