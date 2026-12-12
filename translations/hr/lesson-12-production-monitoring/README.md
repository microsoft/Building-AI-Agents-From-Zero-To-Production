# Lekcija 12: Praćenje agenata u produkciji (praćenje, KQL, kontinuirano vrednovanje)

> **Status:** provjereno 10. prosinca 2026. Praćenje na strani poslužitelja općenito je dostupno; praćenje na strani klijenta
> praćenje, kontinuirano vrednovanje i upozorenja za vrednovanje su u **(pretpregledu)**. Koraci koji su izvršeni
> u projektu Microsoft Foundry uživo navedeni su u odjeljku **Što je potvrđeno**.

[Lekcija 3](../lesson-3-agent-evals/README.md) naučila vas je vrednovati agenta prije pokretanja i
upoznala s mogućnostima praćenja. Ova je lekcija posvećena razdoblju **nakon pokretanja**: saznat ćete što stvarni korisnici
doživljavaju, koliko je to brzo i skupo te opada li kvaliteta, bez ručnog pregledavanja zapisnika.

## Što ćete naučiti

- Povezati resurs **Application Insights** koji se temelji na radnom prostoru s projektom Foundry kako bi svako pokretanje agenta generiralo praćenja.
- Dodati **praćenje na strani klijenta** (pretpregled) kako bi vaš kod i pokretanje agenta dijelili isti ID praćenja.
- Postavljati upite telemetrijskim podacima pomoću jezika **KQL**: za nedavna pokretanja, percentile latencije, stopu pogrešaka, korištenje tokena i troškove.
- Pridružiti **pravilo kontinuiranog vrednovanja** (pretpregled) kako bi se uzorak odgovora uživo automatski ocjenjivao, a zatim pregledati rezultate.
- Znati što `azd ai agent monitor` radi (samo za hostirane agente) i koja je uloga upozorenja.

## Preduvjeti

- Dovršene lekcije 1–3; projekt Microsoft Foundry s `gpt-5.1` implementacijom; `az login` dovršeno.
- Python 3.12+ i `pip install -r requirements.txt` u korijenskom direktoriju spremišta te
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Dozvole za stvaranje resursa Application Insights i radnog prostora Log Analytics, **čitač Log Analytics**
  za pokretanje upita te **korisnik Foundryja** za upravljani identitet projekta (potreban pravilima vrednovanja).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` i popunite rezervirana mjesta.

## 1. Povežite Application Insights s projektom

Stvorite radni prostor Log Analytics i resurs Application Insights koji se temelji na radnom prostoru, a zatim ih povežite:
na portalu Foundry odaberite **Rad > Administracija** (ili **Sastavljanje > Agenti > Praćenja**) i **Poveži** resurs
Application Insights. Praćenja na strani poslužitelja za agente s upitima i hostirane agente zatim se automatski prenose;
ne morate dodavati kod.

Portal to obavlja jednim klikom. Da biste to skriptirali, stvorite resurse pomoću `az`, a zatim dodajte vezu projekta
kategorije `AppInsights` (veza je podređeni resurs projekta u ARM-u):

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

Stavite niz za povezivanje u `.env` kao `APPLICATIONINSIGHTS_CONNECTION_STRING` a ID ARM-a komponente kao
`APPINSIGHTS_RESOURCE_ID`. Stvaranjem resursa App Insights stvara se i pravilo upozorenja *Failure Anomalies* pametnog detektora
u vašoj grupi resursa; ne zaboravite ga prilikom [čišćenja](#clean-up).

## 2. Stvorite agenta i emitujte praćenja

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (praćenje na strani klijenta, **pretpregled**) konfigurira izvoznik Azure Monitor, postavlja tri
pitanja putem krajnje točke Responses projekta i ispisuje **ID praćenja**. Zahtjevi moraju prolaziti kroz
krajnju točku projekta s parametrom `agent_reference`, inače ih kontinuirano vrednovanje neće moći vidjeti.
Upute i odgovori **ne** bilježe se osim ako ne proslijedite `--record-content`; koristite to samo u razvojnom okruženju.
`--entra-auth` izvozi pomoću vašeg identiteta Entra umjesto ključa niza za povezivanje (nije potvrđeno uživo).

Telemetrijskim podacima treba nekoliko minuta da se pojave u Application Insights. Pričekajte jednom, a zatim pokrenite upit. Odmah nakon što
povežete Application Insights, servisu može trebati nekoliko minuta da počne usmjeravati raspone na strani poslužitelja u njega:
u provjeri uživo prva tri pokretanja neposredno nakon povezivanja proizvela su samo raspone na strani klijenta, dok su
kasnija pokretanja proizvela oboje. Ako nedostaju rasponi na strani poslužitelja, nakon kratkog čekanja pošaljite još pitanja.

## 3. Postavljajte upite telemetrijskim podacima pomoću jezika KQL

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

Gornje cijene samo su rezervirana mjesta; upotrijebite aktualne iznose sa stranice s cijenama Foundryja.
Rasponi agenta pohranjuju se u tablicu `dependencies` . Polja koja koriste upiti, a sva su uočena u pokretanju uživo:

| Polje u `customDimensions` | Značenje |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Koji je agent i verzija proizvela raspon |
| `gen_ai.request.model`, `gen_ai.response.model` | Zatraženi model i model koji je odgovorio (odgovor sadrži sufiks datuma) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeni po pozivu modela, na `chat` rasponima |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Povezivanje praćenja s razgovorom ili odgovorom |

Dvije stvari koje mogu iznenaditi:

- **Svako se pokretanje pojavljuje dvaput..** Usluga emitira `invoke_agent <name>:<version>` i, uz praćenje na strani klijenta,
  vaš proces emitira `invoke_agent <name>`. Raspon usluge ima `gen_ai.agent.version`; upiti za pokretanja, volumen i
  pogreške zadržavaju samo taj raspon kako bi se svako pokretanje brojilo jednom.
- **Nazivi modela sadrže sufiks datuma** (na primjer `gpt-5.1-2025-11-13`), stoga grupirajte po modelu, a ne po nazivu implementacije.

Uočeno u pokretanju uživo (3 pitanja): `chat` p50 oko 1,7 s, usluga `invoke_agent` p50 oko 2,5 s i
266 ulaznih i 505 izlaznih tokena. Upit za pogreške nije vratio retke jer nije bilo neuspjeha. Upiti za neuspjehe poziva alata
za neuspjehe (`execute_tool`) napisani su na isti način, ali **nisu potvrđeni uživo**: demonstracijski agent nema alate.

## 4. Ocjenjujte promet uživo uz kontinuirano vrednovanje (pretpregled)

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

Pravilo se pokreće pri `responseCompleted`, uzorkuje postotak odgovora (`--sampling-rate`) i ograničava trošak pomoću
`--max-hourly-runs` (zadana vrijednost usluge je 100 pokretanja na sat). Svaki uzorkovani odgovor postaje jedno vrednovanje
pokretanje koje ocjenjuju evaluatori (zadano: relevantnost, pridržavanje zadatka, nasilje). U stvarnom prometu koristite nisku stopu uzorkovanja.
Varijanta `scheduled` varijante (`--interval-hours`, `--max-traces`) ocjenjuje nedavna praćenja prema rasporedu; ona je
**u pretpregledu** i **nije potvrđena uživo**.

Rezultat uživo: tri odgovora proizvela su tri dovršena pokretanja. Zahtjev izvan teme koji je agent ispravno
odbio dobio je ocjenu relevantnosti 1,0 i nije zadovoljio taj prag. To je podsjetnik da pregledate neuspjehe prije nego što
poduzmete nešto na temelju njih: odbijanje može biti ispravno ponašanje.

**Koji API?** Tečaj koristi `openai_client.evals.create` uz `project_client.evaluation_rules.create_or_update`
jer je to ono što je trenutačno dokumentirano na stranici Learn o kontinuiranom vrednovanju. OpenAI SDK ispisuje
`DeprecationWarning` da je API Evals zastario, a Learn ga ne spominje. Ponovno provjerite stranicu
prije nego što ovo upotrijebite; ova lekcija ne nagađa zamjenu.

## 5. Pratite zapisnike uživo pomoću `azd ai agent monitor`

Za **hostiranog** agenta (lekcije 4, 5 i 8) možete strujati zapisnike spremnika:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

To ne funkcionira za agenta s upitima u ovoj lekciji. Zastavice su provjerene u odnosu na `azd ai agent monitor
--help` (azd agents 1.3.1) ali naredba **nije potvrđena uživo**.

## 6. Upozorenja i nadzorna ploča (što dalje)

Nije potvrđeno uživo, osim činjenice da se stvaranjem Application Insightsa stvara i pravilo upozorenja *Failure Anomalies* .
Kartica Foundry **Sastavljanje > Agenti > Nadzor** prikazuje ponavljajuća vrednovanja, zakazano testiranje otpornosti na napade (pretpregled)
i upozorenja za vrednovanje (pretpregled). Pravila upozorenja Azure Monitora na temelju vlastitog jezika KQL (primjerice, stopa pogrešaka veća od
praga) sljedeći su korak; izradite ih na temelju upita u odjeljku `kql_queries.py`.

## Što je potvrđeno

Potvrđeno 10. prosinca 2026. pomoću azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 i openai 3.63.0 u odnosu na projekt uživo:
stvaranje resursa, veza projekta, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` i `errors` s konačnim filtrom na `gen_ai.agent.version`, uspoređeno
sa sirovim brojem obiju vrsta raspona; `trace`, `latency` i `tokens` u ranijem pokretanju),
`create_evaluation_rule.py` (evaluators, continuous, list, results, pause, resume, delete) i čišćenje.
Upit `errors` nije vratio retke jer nije bilo neuspjeha, pa putanja pogreške nije ispitana uživo.
**Nije potvrđeno uživo:** zakazano pravilo, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
upiti za neuspjehe poziva alata, pravila upozorenja i prikazi portala. Izvanmrežni testovi u
`tests/test_production_monitoring.py` ne zahtijevaju mrežu.

## Čišćenje

Brišite ovim redoslijedom. Najprije zakazana pravila kako biste zaustavili naplatu:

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
| Pokretanja vrednovanja završavaju neuspjehom | Pozovite agenta putem krajnje točke Responses projekta s parametrom `agent_reference`. |
| Pristup pravilu vrednovanja odbijen | Dodijelite upravljanom identitetu projekta ulogu **Korisnik Foundryja** za resurs Foundry. |
| Upit je zabranjen | Dodajte ulogu **Čitač Log Analytics** (i Čitač zaštićenih podataka za nadzor za zaštićene tablice). |
| HTTP 429 iz API-ja za upite | Pomoćna funkcija čeka pa ponovno pokušava; smanjite vremenski raspon. |
| Brojevi izgledaju udvostručeno | Brojite raspone na strani klijenta i poslužitelja; filtrirajte prema `gen_ai.agent.version`. |

## Izvori

- [Postavljanje praćenja za agente Foundryja](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Praćenje na strani klijenta (pretpregled)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Kontinuirano i zakazano vrednovanje (pretpregled)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Nadzorna ploča za praćenje agenata](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Sljedeći koraci

- Upotrijebite ove signale za poboljšanje agenta u [Lekciji 9](../../../lesson-9-agent-optimizer).
- Ograničite izdavanja rezultatima vrednovanja i sigurno ih isporučite u [Lekciji 13](../../../lesson-13-agent-cicd).
- Zakažite ponavljajuća pokretanja ili pokretanja potaknuta događajima pomoću [Lekcije 10: rutine](../lesson-10-routines/README.md) (pretpregled).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->