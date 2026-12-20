# Lekcja 12: Monitorowanie agentów na produkcji (śledzenie, KQL, ciągła ewaluacja)

> **Stan:** sprawdzono 10 grudnia 2026 r. Śledzenie po stronie serwera jest ogólnie dostępne; śledzenie po stronie klienta
> śledzenie, ciągła ewaluacja i alerty ewaluacji są **(w wersji zapoznawczej)**. Wykonane kroki
> w **Co zweryfikowano**.

[Lekcja 3](../lesson-3-agent-evals/README.md) nauczyła Cię oceniać agenta przed wdrożeniem i
wprowadziła obserwowalność. Ta lekcja dotyczy **po wdrożeniu**: dowiesz się, czego doświadczają prawdziwi użytkownicy
jak szybko i jak drogo, oraz czy jakość się pogarsza, bez ręcznego przeglądania dzienników.

## Czego się nauczysz

- Połącz zasób **Application Insights** oparty na obszarze roboczym z projektem Foundry, aby każde uruchomienie agenta generowało ślady.
- Dodaj **śledzenie po stronie klienta** (w wersji zapoznawczej) aby Twój kod i uruchomienie agenta współdzieliły jeden identyfikator śledzenia.
- Przeszukuj telemetrię za pomocą **KQL**: aby analizować ostatnie uruchomienia, percentyle opóźnień, współczynnik błędów, użycie tokenów i koszty.
- Dołącz **regułę ciągłej ewaluacji** (w wersji zapoznawczej) aby próbka odpowiedzi z produkcji była automatycznie oceniana, a następnie zapoznaj się z wynikami.
- Dowiedz się, co robi `azd ai agent monitor` dotyczy (wyłącznie agentów hostowanych) i gdzie pasują alerty.

## Wymagania wstępne

- Ukończone lekcje 1–3; projekt Microsoft Foundry z `gpt-5.1` wdrożeniem; `az login` ukończone.
- Python 3.12+ i `pip install -r requirements.txt` w katalogu głównym repozytorium oraz
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Uprawnienia do utworzenia zasobu Application Insights i obszaru roboczego Log Analytics, **Log Analytics Reader**
  na tych zasobach, aby uruchamiać zapytania, oraz **Foundry User** dla tożsamości zarządzanej projektu (wymagane przez reguły ewaluacji).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` i uzupełnij symbole zastępcze.

## 1. Połącz Application Insights z projektem

Utwórz obszar roboczy Log Analytics i zasób Application Insights oparty na obszarze roboczym, a następnie połącz je:
w portalu Foundry wybierz **Operacje > Administracja** (lub **Kompiluj > Agenci > Ślady**) i **Połącz** zasób
Application Insights. Ślady po stronie serwera dotyczące agentów promptów i hostowanych są następnie przesyłane automatycznie;
nie musisz dodawać żadnego kodu.

W portalu można to zrobić jednym kliknięciem. Aby wykonać te czynności za pomocą skryptu, utwórz zasoby przy użyciu `az`, a następnie dodaj połączenie projektu
kategorii `AppInsights` (połączenie jest elementem podrzędnym projektu w ARM):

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
`APPINSIGHTS_RESOURCE_ID`. Utworzenie zasobu App Insights tworzy również alert *Failure Anomalies* inteligentnego detektora
w grupie zasobów; pamiętaj o nim podczas [sprzątania](#clean-up).

## 2. Utwórz agenta i emituj ślady

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (śledzenie po stronie klienta, **w wersji zapoznawczej**) konfiguruje eksportera Azure Monitor, zadaje trzy
pytania za pośrednictwem punktu końcowego Responses projektu i wyświetla **identyfikator śledzenia**. Żądania muszą być wysyłane przez
punkt końcowy projektu z `agent_reference`, w przeciwnym razie ciągła ewaluacja nie będzie ich widzieć.
Prompty i odpowiedzi nie są **rejestrowane** chyba że przekażesz `--record-content`; używaj tego wyłącznie w środowisku programistycznym.
`--entra-auth` eksportuje dane przy użyciu Twojej tożsamości Entra zamiast klucza w parametrach połączenia (niezweryfikowane na żywo).

Pojawienie się telemetrii w Application Insights może zająć kilka minut. Poczekaj chwilę, a następnie uruchom zapytanie. Zaraz po
połączeniu Application Insights usługa może potrzebować kilku minut, aby rozpocząć kierowanie do niego śladów po stronie serwera:
podczas testu na żywo pierwsze trzy uruchomienia wykonane zaraz po połączeniu wygenerowały tylko ślady po stronie klienta, a
późniejsze uruchomienia wygenerowały oba rodzaje. Jeśli brakuje śladów po stronie serwera, po krótkiej chwili wyślij więcej pytań.

## 3. Przeszukuj telemetrię za pomocą KQL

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
Ślady agentów trafiają do tabeli `dependencies` . Pola używane w zapytaniach, wszystkie zaobserwowane podczas testu na żywo:

| Pole w `customDimensions` | Znaczenie |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Który agent i jaka wersja wygenerowały ślad |
| `gen_ai.request.model`, `gen_ai.response.model` | Model, którego zażądano, i model, który odpowiedział (odpowiedź zawiera sufiks z datą) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokeny na wywołanie modelu w `chat` śladach |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Połącz ślad z konwersacją lub odpowiedzią |

Dwie rzeczy, które mogą zaskoczyć:

- **Każde uruchomienie pojawia się dwukrotnie..** Usługa emituje `invoke_agent <name>:<version>` a przy śledzeniu po stronie klienta
  Twój proces emituje `invoke_agent <name>`. Ślad usługi ma `gen_ai.agent.version`; zapytania dotyczące uruchomień, wolumenu i
  błędów uwzględniają tylko ten ślad, dzięki czemu każde uruchomienie jest liczone raz.
- **Nazwy modeli zawierają sufiks z datą** (na przykład `gpt-5.1-2025-11-13`), dlatego grupuj według modelu, a nie nazwy wdrożenia.

Zaobserwowano podczas testu na żywo (3 pytania): `chat` p50 około 1,7 s, usługa `invoke_agent` p50 około 2,5 s oraz
266 tokenów wejściowych i 505 wyjściowych. Zapytanie dotyczące błędów nie zwróciło żadnych wierszy, ponieważ nic się nie nie powiodło. Zapytania dotyczące
błędów wywołań narzędzi (`execute_tool`) są tworzone w ten sam sposób, ale nie zostały **zweryfikowane na żywo**: agent demonstracyjny nie ma narzędzi.

## 4. Oceniaj ruch na żywo za pomocą ciągłej ewaluacji (w wersji zapoznawczej)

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

Reguła jest uruchamiana dla `responseCompleted`, pobiera próbkę o określonym procencie odpowiedzi (`--sampling-rate`) i ogranicza koszty za pomocą
`--max-hourly-runs` (domyślnie usługa przetwarza 100 uruchomień na godzinę). Każda odpowiedź pobrana do próbki staje się jednym
uruchomieniem ewaluacji ocenianym przez ewaluatory (domyślnie: trafność, zgodność z zadaniem, przemoc). W rzeczywistym
ruchu stosuj niski współczynnik próbkowania. Wariant `scheduled` variant (`--interval-hours`, `--max-traces`) ocenia ostatnie ślady według harmonogramu; jest to funkcja
**w wersji zapoznawczej** i nie została **zweryfikowana na żywo**.

Wynik na żywo: trzy odpowiedzi wygenerowały trzy ukończone uruchomienia. Nie na temat prośba, której agent słusznie
odmówił, uzyskała ocenę trafności 1,0 i nie spełniła tego progu. To przypomnienie, by zapoznać się z niepowodzeniami, zanim
podejmiesz na ich podstawie działania: odmowa może być właściwym zachowaniem.

**Które API??** Kurs korzysta z `openai_client.evals.create` oraz `project_client.evaluation_rules.create_or_update`
ponieważ właśnie to obecnie opisuje strona Learn dotycząca ciągłej ewaluacji. Zestaw SDK OpenAI wyświetla
`DeprecationWarning` informację, że interfejs API Evals jest przestarzały, a Learn o nim nie wspomina. Przed rozpoczęciem tworzenia rozwiązania
sprawdź ponownie tę stronę; w tej lekcji nie zgadujemy, czym go zastąpić.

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
--help` (azd agents 1.3.1) , ale polecenie nie zostało **zweryfikowane na żywo**.

## 6. Alerty i pulpit nawigacyjny (co dalej)

Niezweryfikowane na żywo, poza tym, że utworzenie Application Insights powoduje również utworzenie reguły alertu *Failure Anomalies* .
Karta **Kompiluj > Agenci > Monitoruj** w Foundry wyświetla cykliczne ewaluacje i zaplanowane testy red team (w wersji zapoznawczej)
oraz alerty ewaluacji (w wersji zapoznawczej). Reguły alertów Azure Monitor oparte na własnym języku KQL (na przykład współczynnik błędów przekraczający
próg) to kolejny krok; utwórz je na podstawie zapytań z sekcji `kql_queries.py`.

## Co zweryfikowano

Zweryfikowano 10 grudnia 2026 r. przy użyciu azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 i openai 3.63.0 w projekcie na żywo:
utworzenie zasobów, połączenie projektu, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` oraz `errors` z końcowym filtrem według `gen_ai.agent.version`, porównano
z surową liczbą obu rodzajów śladów; `trace`, `latency` oraz `tokens` podczas wcześniejszego uruchomienia),
`create_evaluation_rule.py` (ewaluatory, ciągła, lista, wyniki, wstrzymywanie, wznawianie, usuwanie) i czyszczenie.
Zapytanie `errors` nie zwróciło żadnych wierszy, ponieważ nic się nie nie powiodło, więc ścieżka obsługi błędów nie została przetestowana na żywo.
**Niezweryfikowane na żywo:** zaplanowana reguła, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
zapytania dotyczące błędów wywołań narzędzi, reguły alertów i widoki portalu. Testy offline w
`tests/test_production_monitoring.py` nie wymagają połączenia z siecią.

## Sprzątanie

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
| Zapytania nie zwracają żadnych wierszy | Po uruchomieniu poczekaj kilka minut; sprawdź zakres czasu i `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | Powolny komputer; ustaw `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Uruchomienia ewaluacji kończą się niepowodzeniem | Wywołaj agenta przez punkt końcowy Responses projektu z `agent_reference`. |
| Brak uprawnień do reguły ewaluacji | Przyznaj tożsamości zarządzanej projektu rolę **Foundry User** dla zasobu Foundry. |
| Odmowa dostępu do zapytania | Dodaj rolę **Log Analytics Reader** (oraz Privileged Monitoring Data Reader w przypadku tabel chronionych). |
| Błąd HTTP 429 z interfejsu API zapytań | Moduł pomocniczy ponawia próbę po odczekaniu; skróć zakres czasu. |
| Wyniki są podwojone | Zliczasz ślady po stronie klienta i serwera; filtruj według `gen_ai.agent.version`. |

## Źródła

- [Konfigurowanie śledzenia dla agentów Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Śledzenie po stronie klienta (w wersji zapoznawczej)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Ciągła i zaplanowana ewaluacja (w wersji zapoznawczej)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Pulpit nawigacyjny do monitorowania agentów](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Następne kroki

- Wykorzystaj te sygnały, aby ulepszyć agenta w [Lekcji 9](../../../lesson-9-agent-optimizer).
- Zablokuj wydania na podstawie ewaluacji i bezpiecznie wdrażaj w [Lekcji 13](../../../lesson-13-agent-cicd).
- Planuj cykliczne lub wyzwalane zdarzeniami uruchomienia za pomocą [Lekcji 10: procedury](../lesson-10-routines/README.md) (w wersji zapoznawczej).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->