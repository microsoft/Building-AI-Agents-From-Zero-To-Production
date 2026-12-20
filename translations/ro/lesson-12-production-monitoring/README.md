# Lecția 12: Monitorizarea agenților în producție (tracing, KQL, evaluare continuă)

> **Stare:** verificat la 10 decembrie 2026. Tracing-ul pe server este disponibil în general; tracing-ul pe client
> tracing-ul, evaluarea continuă și alertele de evaluare sunt **(în previzualizare)**. Pașii care au fost rulați
> pentru un proiect Microsoft Foundry activ sunt enumerați în **Ce este validat**.

[Lecția 3](../lesson-3-agent-evals/README.md) te-a învățat să evaluezi un agent înainte de lansare și
a introdus observabilitatea. Această lecție se referă la perioada **de după lansare**: afli ce experimentează utilizatorii reali
cât de rapid și costisitor este și dacă nivelul de calitate scade, fără să citești manual jurnalele.

## Ce vei învăța

- Conectarea unei resurse **Application Insights** bazate pe spațiul de lucru la un proiect Foundry, astfel încât fiecare rulare a agentului să genereze urme.
- Adăugarea **tracing-ului pe client** (în previzualizare) astfel încât propriul cod și rularea agentului să partajeze același ID de urmă.
- Interogarea telemetriei cu **KQL**: pentru rulări recente, percentilele latenței, rata erorilor, utilizarea tokenurilor și costuri.
- Atașarea unei **reguli de evaluare continuă** (în previzualizare) astfel încât un eșantion de răspunsuri reale să fie evaluat automat, apoi citirea scorurilor.
- Să știi ce `azd ai agent monitor` face (numai agenții găzduiți) și unde se încadrează alertele.

## Cerințe preliminare

- Lecțiile 1–3 parcurse; un proiect Microsoft Foundry cu o `gpt-5.1` implementare; `az login` finalizată.
- Python 3.12+ și `pip install -r requirements.txt` în directorul rădăcină al depozitului, plus
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Drepturi pentru crearea unei resurse Application Insights și a unui spațiu de lucru Log Analytics, **Log Analytics Reader**
  pentru a rula interogări și **Foundry User** pentru identitatea gestionată a proiectului (necesară regulilor de evaluare).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` și completarea substituenților.

## 1. Conectarea Application Insights la proiect

Creează un spațiu de lucru Log Analytics și o resursă Application Insights bazată pe spațiul de lucru, apoi conecteaz-o:
în portalul Foundry, alege **Operate > Admin** (sau **Build > Agents > Traces**) și **Connect** o resursă
Application Insights. Urmele de pe server pentru agenții prompt și agenții găzduiți vor fi apoi trimise automat;
nu trebuie să adaugi cod.

Portalul face acest lucru cu un singur clic. Pentru a automatiza cu scripturi, creează resursele cu `az`, apoi adaugă o conexiune de proiect
cu categoria `AppInsights` (conexiunea este un element copil al proiectului în ARM):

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
`APPINSIGHTS_RESOURCE_ID`. Crearea resursei App Insights creează și o regulă de alertă *Failure Anomalies* smart-detector
în grupul tău de resurse; nu uita să o elimini în [Curățare](#clean-up).

## 2. Crearea agentului și emiterea urmelor

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (tracing-ul pe client, **în previzualizare**) configurează exportatorul Azure Monitor, adresează trei
întrebări prin punctul final Responses al proiectului și afișează un **ID de urmă**. Solicitările trebuie trimise prin
punctul final al proiectului cu un `agent_reference`, altfel evaluarea continuă nu le poate vedea.
Solicitările și răspunsurile **nu sunt** înregistrate decât dacă transmiți `--record-content`; folosește această opțiune numai în dezvoltare.
`--entra-auth` exportă folosind identitatea Entra în locul cheii din șirul de conexiune (neverificat într-o rulare reală).

Telemetria apare în Application Insights după câteva minute. Așteaptă o dată, apoi interoghează. Imediat după ce
conectezi Application Insights, serviciului îi pot trebui câteva minute pentru a începe să direcționeze intervalele de pe server către acesta:
în verificarea activă, primele trei rulări trimise imediat după conectare au generat doar intervale pe client, iar
rulările trimise ulterior au generat ambele tipuri. Dacă lipsesc intervalele de pe server, trimite mai multe întrebări după o scurtă așteptare.

## 3. Interogarea telemetriei cu KQL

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
Intervalele agentului ajung în tabelul `dependencies` . Câmpurile folosite de interogări, observate toate într-o rulare reală:

| Câmpul din `customDimensions` | Semnificație |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Agentul și versiunea care au produs intervalul |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelul solicitat și modelul care a răspuns (răspunsul are un sufix cu data) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokenuri per apel de model, pe `chat` intervale |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Asociază o urmă unei conversații sau unui răspuns |

Două lucruri care îi surprind pe oameni:

- **Fiecare rulare apare de două ori..** Serviciul emite `invoke_agent <name>:<version>` iar, cu tracing-ul pe client,
  procesul tău emite `invoke_agent <name>`. Intervalul serviciului are `gen_ai.agent.version`; interogările pentru rulări, volum și
  erori îl păstrează doar pe acesta, astfel încât fiecare rulare să fie numărată o singură dată.
- **Numele modelelor au un sufix cu data** (de exemplu `gpt-5.1-2025-11-13`), așadar grupează după model, nu după numele implementării.

Observat în rularea reală (3 întrebări): `chat` p50 de aproximativ 1,7 s, serviciul `invoke_agent` p50 de aproximativ 2,5 s și
266 de tokenuri de intrare plus 505 de tokenuri de ieșire. Interogarea pentru erori nu a returnat rânduri, deoarece nu au existat erori. Interogările pentru
erorile apelurilor de instrumente (`execute_tool`) sunt scrise în același mod, dar **nu au fost verificate într-o rulare reală**: agentul demonstrativ nu are instrumente.

## 4. Evaluarea traficului real cu evaluarea continuă (în previzualizare)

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

Regula se declanșează la `responseCompleted`, eșantionează un procentaj de răspunsuri (`--sampling-rate`) și limitează costul cu
`--max-hourly-runs` (valoarea implicită a serviciului este de 100 de rulări pe oră). Fiecare răspuns eșantionat devine o rulare de evaluare
evaluată de evaluatori (implicit: relevanță, respectarea sarcinii, violență). Folosește o rată mică de eșantionare în
traficul real. O `scheduled` variantă (`--interval-hours`, `--max-traces`) evaluează urmele recente după un program; este
**în previzualizare** și **nu a fost verificată într-o rulare reală**.

Rezultat real: trei răspunsuri au produs trei rulări finalizate. Cererea fără legătură cu subiectul, pe care agentul a
refuzat-o corect, a obținut 1,0 la relevanță și nu a trecut pragul. Acest lucru ne amintește să examinăm eșecurile înainte de a
acționa în consecință: un refuz poate fi comportamentul corect.

**Ce API?** Cursul folosește `openai_client.evals.create` plus `project_client.evaluation_rules.create_or_update`
deoarece asta documentează în prezent pagina Learn despre evaluarea continuă. SDK-ul OpenAI afișează un mesaj
`DeprecationWarning` că API-ul Evals este depreciat, iar Learn nu îl menționează. Verifică din nou pagina
înainte de a construi ceva pe baza acestei informații; lecția nu presupune care este alternativa.

## 5. Urmărirea jurnalelor active cu `azd ai agent monitor`

Pentru un agent **găzduit** din (lecțiile 4, 5 și 8) poți transmite jurnalele containerului în flux:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Această opțiune nu funcționează pentru agentul prompt din această lecție. Opțiunile au fost verificate cu `azd ai agent monitor
--help` (azd agents 1.3.1) dar comanda **nu a fost verificată într-o rulare reală**.

## 6. Alerte și tabloul de bord (ce urmează)

Neverificat într-o rulare reală, cu excepția faptului că și crearea Application Insights generează o *regulă de alertă* Failure Anomalies.
Fila **Build > Agents > Monitor** din Foundry afișează evaluările recurente, testarea red team programată (în previzualizare)
și alertele de evaluare (în previzualizare). Regulile de alertă Azure Monitor bazate pe propriile interogări KQL (de exemplu, rata erorilor peste
un prag) reprezintă pasul următor; creează-le folosind interogările din `kql_queries.py`.

## Ce este validat

Validat la 10 decembrie 2026 cu azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 și openai 3.63.0, pentru un proiect activ:
crearea resurselor, a conexiunii proiectului, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` și `errors` cu filtrul final pe `gen_ai.agent.version`, verificat
față de numărul brut al ambelor tipuri de intervale; `trace`, `latency` și `tokens` într-o rulare anterioară),
`create_evaluation_rule.py` (evaluatori, continue, list, results, pause, resume, delete) și curățarea.
Interogarea `errors` nu a returnat rânduri deoarece nu a eșuat nimic, așadar calea de tratare a erorilor nu a fost testată într-o rulare reală.
**Neverificat într-o rulare reală:** regula programată, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
interogările pentru erorile apelurilor de instrumente, regulile de alertă și vizualizările din portal. Testele offline din
`tests/test_production_monitoring.py` nu necesită rețea.

## Curățare

Șterge în această ordine. Mai întâi regulile programate, pentru a opri facturarea:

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

| Simptom | Remediere |
|---|---|
| Interogările nu returnează rânduri | Așteaptă câteva minute după rulare; verifică intervalul de timp și `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Mașină lentă; setează `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Rulările de evaluare se încheie cu eșec | Apelează agentul prin punctul final Responses al proiectului cu un `agent_reference`. |
| Accesul la regula de evaluare este refuzat | Acordă identității gestionate a proiectului rolul **Foundry User** pentru resursa Foundry. |
| Interogarea este interzisă | Adaugă rolul **Log Analytics Reader** (și Privileged Monitoring Data Reader pentru tabelele protejate). |
| HTTP 429 de la API-ul de interogare | Ajutorul reîncearcă după o pauză; micșorează intervalul. |
| Numărătorile par dublate | Numeri atât intervalele de client, cât și pe cele de serviciu; filtrează după `gen_ai.agent.version`. |

## Surse

- [Configurarea tracing-ului pentru agenții Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Tracing pe client (în previzualizare)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Evaluare continuă și programată (în previzualizare)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Tablou de bord pentru monitorizarea agenților](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Pașii următori

- Folosește aceste semnale pentru a îmbunătăți agentul în [Lecția 9](../../../lesson-9-agent-optimizer).
- Blochează lansările pe baza evaluărilor și lansează în siguranță în [Lecția 13](../../../lesson-13-agent-cicd).
- Programează rulări recurente sau declanșate de evenimente cu [Lecția 10: rutine](../lesson-10-routines/README.md) (în previzualizare).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->