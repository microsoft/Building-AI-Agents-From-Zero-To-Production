# Lecția 12: Monitorizarea agenților în producție (tracing, KQL, evaluare continuă)

> **Stare:** verificat la 10 decembrie 2026. Tracing-ul pe server este disponibil în general; cel pe client
> tracing-ul, evaluarea continuă și alertele de evaluare sunt în **(versiune preliminară)**. Pașii care au fost rulați
> pe un proiect Microsoft Foundry activ sunt enumerați în **Ce este validat**.

[Lecția 3](../lesson-3-agent-evals/README.md) te-a învățat să evaluezi un agent înainte de lansare și
a introdus observabilitatea. Această lecție se referă la ce se întâmplă **după lansare**: afli ce experimentează utilizatorii reali
cât de rapid este și cât costă, precum și dacă nivelul calității se deteriorează, fără să citești manual jurnalele.

## Ce vei învăța

- Conectează o resursă **Application Insights** bazată pe spațiul de lucru la un proiect Foundry, astfel încât fiecare execuție a agentului să genereze urme.
- Adaugă **tracing pe client** (în versiune preliminară) astfel încât propriul cod și execuția agentului să partajeze același ID de urmărire.
- Interoghează telemetria cu **KQL**: pentru execuțiile recente, percentilele de latență, rata de erori, utilizarea tokenurilor și costuri.
- Atașează o **regulă de evaluare continuă** (în versiune preliminară) astfel încât un eșantion de răspunsuri active să fie evaluat automat, apoi consultă scorurile.
- Află ce `azd ai agent monitor` face (doar agenții găzduiți) și unde se încadrează alertele.

## Cerințe preliminare

- Lecțiile 1–3 finalizate; un proiect Microsoft Foundry cu o `gpt-5.1` implementare; `az login` finalizat.
- Python 3.12+ și `pip install -r requirements.txt` în rădăcina depozitului, precum și
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Drepturi pentru a crea o resursă Application Insights și un spațiu de lucru Log Analytics, **Log Analytics Reader**
  pentru a rula interogări în acestea și **Foundry User** pentru identitatea gestionată a proiectului (necesară regulilor de evaluare).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` și completează substituenții.

## 1. Conectează Application Insights la proiect

Creează un spațiu de lucru Log Analytics și o resursă Application Insights bazată pe spațiul de lucru, apoi conectează-le:
în portalul Foundry, alege **Operare > Administrare** (sau **Creare > Agenți > Urme**) și **Conectare** o resursă
Application Insights. Urmele de pe server pentru agenții de prompt și cei găzduiți vor fi apoi transferate automat;
nu trebuie să adaugi cod.

Portalul face acest lucru cu un singur clic. Pentru a automatiza prin script, creează resursele cu `az`, apoi adaugă o
conexiune de proiect cu categoria `AppInsights` (conexiunea este o resursă copil a proiectului în ARM):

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

Introdu șirul de conexiune în `.env` ca `APPLICATIONINSIGHTS_CONNECTION_STRING` și ID-ul ARM al componentei ca
`APPINSIGHTS_RESOURCE_ID`. Crearea resursei App Insights creează și o regulă de alertă *Anomalii de eșec* de detectare inteligentă
în grupul tău de resurse; nu uita de ea în [Curățare](#clean-up).

## 2. Creează agentul și generează urme

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (tracing-ul pe client, **în versiune preliminară**) configurează exportatorul Azure Monitor, adresează trei
întrebări prin punctul final Responses al proiectului și afișează un **ID de urmărire**. Solicitările trebuie trimise prin
punctul final al proiectului cu un `agent_reference`, altfel evaluarea continuă nu le poate vedea.
Solicitările și răspunsurile **nu** sunt înregistrate decât dacă transmiți `--record-content`; folosește această opțiune doar în dezvoltare.
`--entra-auth` exportă folosind identitatea Entra în locul cheii șirului de conexiune (neverificat în timp real).

Telemetria apare în Application Insights după câteva minute. Așteaptă puțin, apoi interoghează. Imediat după ce
conectezi Application Insights, serviciul poate avea nevoie de câteva minute pentru a începe să trimită segmentele de pe server către acesta:
în verificarea în timp real, primele trei execuții lansate imediat după conectare au produs doar segmente pe client, iar
execuțiile lansate mai târziu le-au produs pe ambele. Dacă lipsesc segmentele de pe server, trimite mai multe întrebări după o scurtă așteptare.

## 3. Interoghează telemetria cu KQL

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

Prețurile de mai sus sunt substituenți; folosește valorile actuale de pe pagina de prețuri Foundry.
Segmentele agentului ajung în tabelul `dependencies` . Câmpurile folosite de interogări, observate toate într-o execuție reală:

| Câmp din `customDimensions` | Semnificație |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Ce agent și ce versiune au produs segmentul |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelul solicitat și modelul care a răspuns (răspunsul include un sufix cu data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokenuri pentru fiecare apel de model, pe `chat` segmente |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Asociază o urmărire cu o conversație sau un răspuns |

Două lucruri care îi surprind pe oameni:

- **Fiecare execuție apare de două ori.** Serviciul emite `invoke_agent <name>:<version>` iar, dacă este activat tracing-ul pe client,
  procesul tău emite `invoke_agent <name>`. Segmentul serviciului are `gen_ai.agent.version`; interogările privind execuțiile, volumul și
  erorile îl păstrează doar pe acesta, astfel încât fiecare execuție să fie numărată o singură dată.
- **Numele modelelor includ un sufix cu data** (de exemplu `gpt-5.1-2025-11-13`), așadar grupează după model, nu după numele implementării.

Observat în execuția reală (3 întrebări): `chat` p50 de aproximativ 1,7 s, serviciul `invoke_agent` p50 de aproximativ 2,5 s și
266 de tokenuri de intrare plus 505 de ieșire. Interogarea erorilor nu a returnat rânduri, deoarece nu a eșuat nimic. Interogările privind eșecul apelurilor de instrumente
pentru eșecuri (`execute_tool`) sunt scrise la fel, dar **nu au fost verificate în timp real**: agentul demonstrativ nu are instrumente.

## 4. Evaluează traficul activ cu evaluarea continuă (în versiune preliminară)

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

Regula se declanșează la `responseCompleted`, eșantionează un procent din răspunsuri (`--sampling-rate`) și limitează costurile cu
`--max-hourly-runs` (valoarea implicită a serviciului este de 100 de execuții pe oră). Fiecare răspuns eșantionat devine o execuție de evaluare
evaluată de evaluatori (implicit: relevanță, respectarea sarcinii, violență). Folosește o rată de eșantionare redusă pentru
traficul real. O `scheduled` variantă (`--interval-hours`, `--max-traces`) evaluează urmele recente periodic; este
**în versiune preliminară** și **nu a fost verificată în timp real**.

Rezultat real: trei răspunsuri au produs trei execuții finalizate. Solicitarea în afara subiectului, pe care agentul a
refuzat-o corect, a primit scorul 1,0 pentru relevanță și nu a trecut pragul respectiv. Acest lucru ne amintește să analizăm eșecurile înainte să
acționăm în baza lor: un refuz poate fi comportamentul corect.

**Ce API?** Cursul folosește `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
deoarece aceasta este documentația disponibilă astăzi pe pagina Learn despre evaluarea continuă. SDK-ul OpenAI afișează un mesaj
`DeprecationWarning` care spune că API-ul Evals este perimat, iar Learn nu îl menționează. Verifică din nou pagina
înainte de a construi ceva bazat pe aceasta; această lecție nu presupune care este înlocuitorul.

## 5. Monitorizează jurnalele active cu `azd ai agent monitor`

Pentru un agent **găzduit** în (Lecțiile 4, 5 și 8) poți transmite în flux jurnalele containerului:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Nu funcționează pentru agentul de prompt din această lecție. Opțiunile au fost verificate folosind `azd ai agent monitor
--help` (azd agents 1.3.1) dar comanda **nu a fost verificată în timp real**.

## 6. Alerte și tabloul de bord (ce urmează)

Neverificat în timp real, cu excepția faptului că la crearea Application Insights se creează și o *regulă de alertă Anomalii de eșec* .
Fila **Creare > Agenți > Monitorizare** din Foundry afișează evaluările recurente, testarea red-team programată (în versiune preliminară)
și Alertele de evaluare (în versiune preliminară). Regulile de alertă Azure Monitor bazate pe propriile interogări KQL (de exemplu, o rată de erori mai mare decât
un prag) sunt pasul următor; creează-le pornind de la interogările din `kql_queries.py`.

## Ce este validat

Validat la 10 decembrie 2026 cu azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 și openai 3.63.0, pe un proiect activ:
crearea resurselor, a conexiunii proiectului, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` și `errors` cu filtrul final pentru `gen_ai.agent.version`, verificat
comparativ cu numărul brut al ambelor tipuri de segmente; `trace`, `latency` și `tokens` într-o execuție anterioară),
`create_evaluation_rule.py` (evaluatori, continuous, list, results, pause, resume, delete) și curățare.
Interogarea `errors` nu a returnat rânduri, deoarece nu a eșuat nimic, așadar calea de tratare a erorilor nu a fost testată în timp real.
**Neverificat în timp real:** regula programată, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
interogările privind eșecul apelurilor de instrumente, regulile de alertă și vizualizările din portal. Testele offline din
`tests/test_production_monitoring.py` nu necesită rețea.

## Curățare

Șterge în ordinea aceasta. Mai întâi regulile programate, pentru a opri facturarea:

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

## Depanare

| Simptom | Soluție |
|---|---|
| Interogările nu returnează rânduri | Așteaptă câteva minute după execuție; verifică intervalul de timp și `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Mașină lentă; setează `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Execuțiile de evaluare se încheie cu eșec | Apelează agentul prin punctul final Responses al proiectului cu un `agent_reference`. |
| Accesul la regula de evaluare este refuzat | Acordă identității gestionate a proiectului rolul **Foundry User** pentru resursa Foundry. |
| Interogarea este interzisă | Adaugă rolurile **Log Analytics Reader** (și Privileged Monitoring Data Reader pentru tabele protejate). |
| HTTP 429 de la API-ul de interogare | Funcția auxiliară așteaptă și reîncearcă; redu intervalul. |
| Numărătorile par dublate | Numeri segmentele de pe client și de pe server; filtrează după `gen_ai.agent.version`. |

## Surse

- [Configurează tracing-ul pentru agenții Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracing pe client (în versiune preliminară)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Evaluare continuă și programată (în versiune preliminară)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Tablou de bord pentru monitorizarea agenților](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Pașii următori

- Folosește aceste semnale pentru a îmbunătăți agentul în [Lecția 9](../../../lesson-9-agent-optimizer).
- Condiționează lansările de evaluări și implementează în siguranță în [Lecția 13](../../../lesson-13-agent-cicd).
- Programează execuții recurente sau declanșate de evenimente cu [Lecția 10: rutine](../lesson-10-routines/README.md) (în versiune preliminară).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->