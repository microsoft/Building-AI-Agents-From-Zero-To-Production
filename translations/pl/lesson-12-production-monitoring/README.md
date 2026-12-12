# Lekcja 12: Monitorowanie agentów na produkcji (śledzenie, KQL, ciągła ewaluacja)

> **Stan:** sprawdzono 10 grudnia 2026 r. Śledzenie po stronie serwera jest ogólnie dostępne; śledzenie po stronie klienta
> śledzenie, ciągła ewaluacja i alerty ewaluacyjne są w **(wersji zapoznawczej)**. Kroki wykonane
> w aktywnym projekcie Microsoft Foundry są wymienione w **Co zweryfikowano**.

[Lekcja 3](../lesson-3-agent-evals/README.md) nauczyła Cię oceniać agenta przed wdrożeniem i
wprowadziła obserwowalność. Ta lekcja dotyczy tego, co dzieje się **po wdrożeniu**: dowiadujesz się, czego doświadczają prawdziwi użytkownicy
jak szybko to działa, ile kosztuje i czy jakość się pogarsza — bez ręcznego przeglądania dzienników.

## Czego się nauczysz

- Połącz zasób **Application Insights** oparty na obszarze roboczym z projektem Foundry, aby każde uruchomienie agenta generowało ślady.
- Dodaj **śledzenie po stronie klienta** (wersja zapoznawcza) aby Twój kod i uruchomienie agenta współdzieliły jeden identyfikator śledzenia.
- Wykonuj zapytania dotyczące telemetrii przy użyciu **KQL**: ostatnich uruchomień, percentyli opóźnień, odsetka błędów, użycia tokenów i kosztów.
- Dołącz regułę **ciągłej ewaluacji** (wersja zapoznawcza) aby próbka odpowiedzi z produkcji była automatycznie oceniana, a następnie przeglądaj wyniki.
- Dowiedz się, co robi `azd ai agent monitor` i (tylko agenci hostowani) oraz gdzie pasują alerty.

## Wymagania wstępne

- Ukończone lekcje 1–3; projekt Microsoft Foundry z `gpt-5.1` wdrożeniem; `az login` ukończone.
- Python 3.12+ oraz `pip install -r requirements.txt` w katalogu głównym repozytorium, a także
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- uprawnienia do utworzenia zasobu Application Insights i obszaru roboczego Log Analytics, **Log Analytics Reader**
  dla tych zasobów, aby wykonywać zapytania, oraz **Foundry User** dla tożsamości zarządzanej projektu (wymagane przez reguły ewaluacji).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` i uzupełnij symbole zastępcze.

## 1. Połącz Application Insights z projektem

Utwórz obszar roboczy Log Analytics i oparty na obszarze roboczym zasób Application Insights, a następnie połącz je:
w portalu Foundry wybierz **Operate > Admin** (lub **Build > Agents > Traces**) i **Connect** zasób
Application Insights. Ślady po stronie serwera dotyczące agentów promptów i agentów hostowanych będą wtedy przesyłane automatycznie;
nie musisz dodawać żadnego kodu.

W portalu można to zrobić jednym kliknięciem. Aby wykonać skrypt, utwórz zasoby za pomocą `az`, a następnie dodaj do projektu
połączenie kategorii `AppInsights` (połączenie jest zasobem podrzędnym projektu w ARM):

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

Umieść parametry połączenia w `.env` jako `APPLICATIONINSIGHTS_CONNECTION_STRING` a identyfikator ARM składnika jako
`APPINSIGHTS_RESOURCE_ID`. Utworzenie zasobu App Insights tworzy również regułę alertu *Failure Anomalies* typu smart-detector
w grupie zasobów; pamiętaj o niej podczas [czyszczenia](#clean-up).

## 2. Utwórz agenta i emituj ślady

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (śledzenie po stronie klienta, **wersja zapoznawcza**) konfiguruje eksportera usługi Azure Monitor, zadaje trzy
pytania za pośrednictwem punktu końcowego Responses projektu i wyświetla **identyfikator śledzenia**. Żądania muszą przechodzić przez
punkt końcowy projektu z `agent_reference`, w przeciwnym razie ciągła ewaluacja ich nie zobaczy.
Monity i odpowiedzi nie są **zapisywane** chyba że przekażesz `--record-content`; używaj tego tylko w środowisku programistycznym.
`--entra-auth` eksportuje dane przy użyciu Twojej tożsamości Entra zamiast klucza z parametrów połączenia (nie zweryfikowano na żywo).

Telemetria pojawia się w Application Insights po kilku minutach. Poczekaj, a następnie wykonaj zapytanie. Bezpośrednio po
połączeniu Application Insights usługa może potrzebować kilku minut, aby rozpocząć kierowanie do niego śladów po stronie serwera:
podczas testu na żywo pierwsze trzy uruchomienia, wysłane zaraz po połączeniu, wygenerowały tylko ślady po stronie klienta, a
późniejsze uruchomienia wygenerowały ślady obu rodzajów. Jeśli brakuje śladów po stronie serwera, po krótkim czasie wyślij więcej pytań.

## 3. Wykonuj zapytania dotyczące telemetrii przy użyciu KQL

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

Podane wyżej ceny są symboliczne; skorzystaj z aktualnych wartości na stronie cennika Foundry.
Ślady agentów trafiają do tabeli `dependencies` . Pola używane w zapytaniach, zaobserwowane podczas testu na żywo:

| Pole w `customDimensions` | Znaczenie |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Który agent i wersja wygenerowały ślad |
| `gen_ai.request.model`, `gen_ai.response.model` | Model, o który poproszono, i model, który odpowiedział (odpowiedź zawiera sufiks z datą) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeny na wywołanie modelu, w `chat` śladach |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Powiązanie śladu z konwersacją lub odpowiedzią |

Dwie rzeczy, które mogą zaskoczyć:

- **Każde uruchomienie pojawia się dwukrotnie..** Usługa emituje `invoke_agent <name>:<version>` a przy włączonym śledzeniu po stronie klienta
  Twój proces emituje `invoke_agent <name>`. Ślad usługi ma `gen_ai.agent.version`; zapytania dotyczące uruchomień, wolumenu i
  błędów uwzględniają tylko ten ślad, aby każde uruchomienie było liczone raz.
- **Nazwy modeli zawierają sufiks z datą** (na przykład `gpt-5.1-2025-11-13`), dlatego grupuj według modelu, a nie nazwy wdrożenia.

Zaobserwowano podczas testu na żywo (3 pytania): `chat` p50 około 1,7 s, usługa `invoke_agent` p50 około 2,5 s oraz
266 tokenów wejściowych i 505 wyjściowych. Zapytanie dotyczące błędów nie zwróciło żadnych wierszy, ponieważ nic się nie nie powiodło. Zapytania dotyczące błędów wywołań
narzędzi (`execute_tool`) są napisane w ten sam sposób, ale nie zostały **zweryfikowane na żywo**: agent demonstracyjny nie używa narzędzi.

## 4. Oceniaj ruch produkcyjny za pomocą ciągłej ewaluacji (wersja zapoznawcza)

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

Reguła uruchamia się dla `responseCompleted`, pobiera próbkę odpowiedzi o określonym odsetku (`--sampling-rate`) i ogranicza koszty za pomocą
`--max-hourly-runs` (domyślny limit usługi to 100 uruchomień na godzinę). Każda odpowiedź z próbki staje się jednym uruchomieniem
ewaluacji ocenianym przez ewaluatory (domyślnie: trafność, zgodność z zadaniem, przemoc). W rzeczywistym ruchu
używaj niskiego współczynnika próbkowania. Wariant `scheduled` ocenia (`--interval-hours`, `--max-traces`) niedawne ślady według harmonogramu; jest to funkcja
**w wersji zapoznawczej** i nie została **zweryfikowana na żywo**.

Wynik na żywo: trzy odpowiedzi utworzyły trzy ukończone uruchomienia. Nie na temat prośba, której agent słusznie
odmówił, otrzymała ocenę trafności 1,0 i nie spełniła tego progu. To przypomnienie, by przed podjęciem działania
sprawdzić błędy: odmowa może być właściwym zachowaniem.

**Którego interfejsu API użyć??** Kurs korzysta z `openai_client.evals.create` oraz `project_client.evaluation_rules.create_or_update`
ponieważ właśnie to obecnie opisuje strona Learn poświęcona ciągłej ewaluacji. Zestaw SDK OpenAI wyświetla
`DeprecationWarning` informację, że interfejs Evals API jest przestarzały, a Learn o nim nie wspomina. Sprawdź ponownie tę stronę
zanim na tej podstawie zaczniesz tworzyć rozwiązanie; ta lekcja nie zgaduje, czym go zastąpić.

## 5. Monitoruj dzienniki na żywo za pomocą `azd ai agent monitor`

W przypadku **hostowanego** agenta (lekcje 4, 5 i 8) możesz przesyłać strumieniowo dzienniki kontenera:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

Nie działa to w przypadku agenta promptów z tej lekcji. Flagi sprawdzono dla `azd ai agent monitor
--help` (azd agents 1.3.1) ale polecenie nie zostało **zweryfikowane na żywo**.

## 6. Alerty i pulpit nawigacyjny (co dalej)

Nie zweryfikowano na żywo — z wyjątkiem tego, że utworzenie Application Insights tworzy również regułę alertu *Failure Anomalies* .
Karta **Build > Agents > Monitor** w Foundry pokazuje cykliczne ewaluacje, zaplanowane testy red-teamingu (w wersji zapoznawczej)
oraz alerty ewaluacyjne (w wersji zapoznawczej). Kolejnym krokiem są reguły alertów usługi Azure Monitor oparte na własnych zapytaniach KQL (na przykład odsetek błędów powyżej
progu) — utwórz je na podstawie zapytań w sekcji `kql_queries.py`.

## Co zweryfikowano

Zweryfikowano 10 grudnia 2026 r. przy użyciu azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 i openai 3.63.0 w aktywnym projekcie:
tworzenie zasobów i połączenia projektu, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` oraz `errors` z końcowym filtrem dla `gen_ai.agent.version`, porównano
z surową liczbą obu rodzajów śladów; `trace`, `latency` oraz `tokens` podczas wcześniejszego uruchomienia),
`create_evaluation_rule.py` (ewaluatory, continuous, list, results, pause, resume, delete) i czyszczenie.
Zapytanie `errors` nie zwróciło żadnych wierszy, ponieważ nic się nie nie powiodło, więc ścieżka obsługi błędów nie została sprawdzona na żywo.
**Niezweryfikowane na żywo:** zaplanowana reguła, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
zapytania dotyczące błędów wywołań narzędzi, reguły alertów i widoki portalu. Testy offline w
`tests/test_production_monitoring.py` nie wymagają połączenia z siecią.

## Czyszczenie

Usuń elementy w tej kolejności. Najpierw zaplanowane reguły, aby zatrzymać naliczanie opłat:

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

## Rozwiązywanie problemów

| Objaw | Rozwiązanie |
|---|---|
| Zapytania nie zwracają żadnych wierszy | Poczekaj kilka minut po uruchomieniu; sprawdź zakres czasu i `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Wolny komputer; ustaw `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Uruchomienia ewaluacji kończą się niepowodzeniem | Wywołaj agenta za pośrednictwem punktu końcowego Responses projektu, używając `agent_reference`. |
| Odmowa dostępu do reguły ewaluacji | Przyznaj tożsamości zarządzanej projektu rolę **Foundry User** dla zasobu Foundry. |
| Odmowa dostępu do zapytania | Dodaj **Log Analytics Reader** (oraz Privileged Monitoring Data Reader dla tabel chronionych). |
| HTTP 429 z interfejsu API zapytań | Funkcja pomocnicza ponawia próbę po odczekaniu; skróć zakres czasu. |
| Liczby wydają się podwojone | Zliczasz ślady klienta i usługi; filtruj według `gen_ai.agent.version`. |

## Źródła

- [Konfigurowanie śledzenia dla agentów Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Śledzenie po stronie klienta (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Ciągła i zaplanowana ewaluacja (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Pulpit nawigacyjny monitorowania agentów](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Następne kroki

- Wykorzystaj te sygnały, aby ulepszyć agenta w [Lekcja 9](../../../lesson-9-agent-optimizer).
- Uzależnij wdrożenia od wyników ewaluacji i wdrażaj bezpiecznie w [Lekcja 13](../../../lesson-13-agent-cicd).
- Planuj cykliczne lub wyzwalane zdarzeniami uruchomienia za pomocą [Lekcja 10: procedury](../lesson-10-routines/README.md) (wersja zapoznawcza).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->