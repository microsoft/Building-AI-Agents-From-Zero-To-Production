# Lekcija 12: Praćenje agenata u produkciji (praćenje, KQL, kontinuirana evaluacija)

> **Status:** provjereno 10. prosinca 2026. Praćenje na strani poslužitelja općenito je dostupno; praćenje na strani klijenta
> praćenje, kontinuirana evaluacija i Evaluation Alerts dostupni su u **(pretpregledu)**. Koraci izvedeni
> na aktivnom projektu Microsoft Foundry navedeni su u odjeljku **Što je provjereno**.

[Lekcija 3](../lesson-3-agent-evals/README.md) naučila vas je kako evaluirati agenta prije pokretanja i
predstavila mogućnosti nadzora. Ova je lekcija posvećena razdoblju **nakon pokretanja**: saznat ćete što stvarni korisnici
doživljavaju, koliko je to brzo i skupo te opada li kvaliteta, bez ručnog čitanja zapisnika.

## Što ćete naučiti

- Povezati resurs **Application Insights** koji se temelji na radnom prostoru s projektom Foundry kako bi svako pokretanje agenta generiralo tragove.
- Dodati **praćenje na strani klijenta** (pretpregled) kako bi vaš vlastiti kod i pokretanje agenta dijelili isti ID traga.
- Upitati telemetriju pomoću jezika **KQL**: za nedavna pokretanja, percentile latencije, stopu pogrešaka, upotrebu tokena i troškove.
- Pridružiti pravilo **kontinuirane evaluacije** (pretpregled) kako bi se uzorak odgovora uživo automatski ocjenjivao, a zatim pregledati rezultate.
- Znati što `azd ai agent monitor` radi (samo za hostirane agente) i gdje se uklapaju upozorenja.

## Preduvjeti

- Dovršene lekcije 1–3; projekt Microsoft Foundry s `gpt-5.1` implementacijom; `az login` dovršeno.
- Python 3.12+ i `pip install -r requirements.txt` u korijenu repozitorija te
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Dozvole za stvaranje resursa Application Insights i radnog prostora Log Analytics, **Log Analytics Reader**
  za njih da biste pokretali upite te **Foundry User** za upravljani identitet projekta (potreban za pravila evaluacije).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` i popunjavanje rezerviranih mjesta.

## 1. Povezivanje Application Insightsa s projektom

Stvorite radni prostor Log Analytics i resurs Application Insights koji se temelji na radnom prostoru, a zatim ih povežite:
na portalu Foundry odaberite **Operate > Admin** (ili **Build > Agents > Traces**) i **Connect** resurs
Application Insights. Tragovi na strani poslužitelja za agente s promptovima i hostirane agente zatim se automatski šalju;
ne morate dodavati kod.

Portal to obavlja jednim klikom. Da biste to skriptirali, stvorite resurse pomoću `az`, a zatim dodajte vezu
kategorije `AppInsights` (veza je podređena stavka projekta u ARM-u):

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

Postavite niz za povezivanje u `.env` kao `APPLICATIONINSIGHTS_CONNECTION_STRING` i ID resursa ARM komponente kao
`APPINSIGHTS_RESOURCE_ID`. Stvaranjem resursa App Insights stvara se i pravilo upozorenja *Failure Anomalies* pametnog detektora
u vašoj grupi resursa; sjetite se toga pri [čišćenju](#clean-up).

## 2. Stvaranje agenta i generiranje tragova

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (praćenje na strani klijenta, **pretpregled**) konfigurira izvoznik Azure Monitor, postavlja tri
pitanja putem krajnje točke Responses projekta i ispisuje **ID traga**. Zahtjevi moraju prolaziti kroz
krajnju točku projekta s `agent_reference`, inače ih kontinuirana evaluacija ne može vidjeti.
Upiti i odgovori se **ne** bilježe, osim ako proslijedite `--record-content`; koristite to samo tijekom razvoja.
`--entra-auth` izvozi pomoću vašeg identiteta Entra umjesto ključa niza za povezivanje (nije provjereno uživo).

Potrebno je nekoliko minuta da se telemetrija pojavi u Application Insightsu. Pričekajte jednom, a zatim pokrenite upit. Odmah nakon što
povežete Application Insights, usluzi može trebati nekoliko minuta da počne usmjeravati raspone na strani poslužitelja u njega:
u provjeri uživo prva tri pokretanja, poslana odmah nakon povezivanja, proizvela su samo raspone na strani klijenta, a
kasnije poslana pokretanja proizvela su oboje. Ako nedostaju rasponi na strani poslužitelja, nakon kratkog čekanja pošaljite još pitanja.

## 3. Upiti telemetrije pomoću jezika KQL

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

Gore navedene cijene služe kao rezervirane vrijednosti; upotrijebite trenutačne iznose s cjenovne stranice Foundryja.
Rasponi agenta pohranjuju se u tablicu `dependencies` . Polja koja upiti koriste, a sva su uočena u pokretanju uživo:

| Polje u `customDimensions` | Značenje |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Koji su agent i verzija proizveli raspon |
| `gen_ai.request.model`, `gen_ai.response.model` | Model čije se korištenje zatražilo i model koji je odgovorio (odgovor sadrži datumsku oznaku sufiksa) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeni po pozivu modela, na `chat` rasponima |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Povežite trag s razgovorom ili odgovorom |

Dvije stvari koje ljude iznenade:

- **Svako se pokretanje pojavljuje dvaput.** Usluga emitira `invoke_agent <name>:<version>` a uz praćenje na strani klijenta,
  vaš proces emitira `invoke_agent <name>`. Raspon usluge ima `gen_ai.agent.version`; upiti za pokretanja, količinu i
  pogreške zadržavaju samo taj zapis kako bi se svako pokretanje brojilo jednom.
- **Nazivi modela sadrže datumsku oznaku sufiksa** (na primjer `gpt-5.1-2025-11-13`), stoga grupirajte po modelu, a ne po nazivu implementacije.

Uočeno u pokretanju uživo (3 pitanja): `chat` p50 oko 1,7 s, usluga `invoke_agent` p50 oko 2,5 s i
266 ulaznih i 505 izlaznih tokena. Upit za pogreške nije vratio nijedan redak jer nije bilo pogrešaka. Upiti za neuspjehe poziva alata
za neuspjehe (`execute_tool`) napisani su na isti način, no **nisu provjereni uživo**: demo-agent nema alate.

## 4. Ocjenjivanje prometa uživo kontinuiranom evaluacijom (pretpregled)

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

Pravilo se aktivira za `responseCompleted`, uzorkuje određeni postotak odgovora (`--sampling-rate`) i ograničava troškove pomoću
`--max-hourly-runs` (zadana vrijednost usluge jest 100 pokretanja na sat). Svaki uzorkovani odgovor postaje jedno evaluacijsko
pokretanje koje ocjenjuju evaluatori (zadano: relevantnost, pridržavanje zadatka, nasilje). U stvarnom prometu koristite nisku stopu uzorkovanja. Varijanta
evaluacije `scheduled` ocjenjuje nedavne tragove prema rasporedu; ona je (`--interval-hours`, `--max-traces`) u pretpregledu.
**U pretpregledu** je i **nije provjerena uživo**.

Rezultat uživo: tri odgovora proizvela su tri dovršena pokretanja. Zahtjev koji nije bio povezan s temom, a koji je agent ispravno
odbio, dobio je ocjenu 1,0 za relevantnost i nije zadovoljio taj prag. To je podsjetnik da pregledate neuspjehe prije nego što
poduzmete nešto na temelju njih: odbijanje može biti ispravno ponašanje.

**Koji API?** Tečaj koristi `openai_client.evals.create` uz `project_client.evaluation_rules.create_or_update`
jer je to ono što današnja stranica Learn o kontinuiranoj evaluaciji dokumentira. OpenAI SDK ispisuje
`DeprecationWarning` da je Evals API zastario, a Learn ga ne spominje. Ponovno provjerite stranicu
prije nego što počnete graditi na tome; ova lekcija ne nagađa o zamjeni.

## 5. Praćenje zapisnika uživo pomoću `azd ai agent monitor`

Za **hostiranog** agenta (lekcije 4, 5 i 8) možete strujati zapisnike spremnika:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

To ne funkcionira za agenta s promptom u ovoj lekciji. Zastavice su provjerene za `azd ai agent monitor
--help` (azd agents 1.3.1) no naredba nije **provjerena uživo**.

## 6. Upozorenja i nadzorna ploča (što dalje)

Nije provjereno uživo, osim što se stvaranjem Application Insightsa stvara i pravilo upozorenja *Failure Anomalies* .
Kartica **Build > Agents > Monitor** u Foundryju prikazuje ponavljajuće evaluacije, zakazano testiranje tima za crvenu provjeru (pretpregled)
i Evaluation Alerts (pretpregled). Pravila upozorenja Azure Monitora na vlastitom KQL-u, (primjerice stopa pogrešaka iznad
praga,) sljedeći su korak; izradite ih na temelju upita u odjeljku `kql_queries.py`.

## Što je provjereno

Provjereno 10. prosinca 2026. pomoću azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 i openai 3.63.0, na aktivnom projektu:
stvaranje resursa, veze projekta, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` te `errors` s konačnim filtrom na `gen_ai.agent.version`, provjereno
u odnosu na sirovi broj obiju vrsta raspona; `trace`, `latency` i `tokens` u ranijem pokretanju),
`create_evaluation_rule.py` (evaluatori, continuous, list, results, pause, resume, delete) i čišćenje.
Upit `errors` nije vratio nijedan redak jer nije bilo pogrešaka, pa put neuspjeha nije provjeren uživo.
**Nije provjereno uživo:** zakazano pravilo, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
upiti za neuspjehe poziva alata, pravila upozorenja i prikazi portala. Izvanmrežni testovi u
`tests/test_production_monitoring.py` ne zahtijevaju mrežu.

## Čišćenje

Izbrišite sljedećim redoslijedom. Najprije zakazana pravila kako biste zaustavili naplatu:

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

## Otklanjanje poteškoća

| Simptom | Rješenje |
|---|---|
| Upiti ne vraćaju retke | Pričekajte nekoliko minuta nakon pokretanja; provjerite vremenski raspon i `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Sporo računalo; postavite `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Evaluacijska pokretanja završavaju neuspjehom | Pozovite agenta putem krajnje točke Responses projekta s `agent_reference`. |
| Pristup evaluacijskom pravilu odbijen je | Dodijelite upravljanom identitetu projekta ulogu **Foundry User** na resursu Foundry. |
| Upit je zabranjen | Dodajte **Log Analytics Reader** (i Privileged Monitoring Data Reader za zaštićene tablice). |
| HTTP 429 iz API-ja za upite | Pomoćna funkcija čeka i ponavlja pokušaj; smanjite vremenski raspon. |
| Brojevi su udvostručeni | Brojite raspone klijenta i usluge; filtrirajte po `gen_ai.agent.version`. |

## Izvori

- [Postavljanje praćenja za agente Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Praćenje na strani klijenta (pretpregled)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuirana i zakazana evaluacija (pretpregled)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Nadzorna ploča za praćenje agenata](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Sljedeći koraci

- Upotrijebite ove signale za poboljšanje agenta u [Lekciji 9](../../../lesson-9-agent-optimizer).
- Uvjetujte izdanja evaluacijama i sigurno ih objavite u [Lekciji 13](../../../lesson-13-agent-cicd).
- Zakažite ponavljajuća pokretanja ili pokretanja na temelju događaja uz [Lekcija 10: rutine](../lesson-10-routines/README.md) (pretpregled).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->