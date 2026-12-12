# Lekcja 10: Uruchamianie agentów zgodnie z harmonogramem lub po wystąpieniu zdarzenia za pomocą procedur (wersja zapoznawcza)

> **Wersja zapoznawcza.** Procedury i rozszerzenie `azd ai routine` są w wersji zapoznawczej i mogą ulec zmianie. Tę lekcję sprawdzono na podstawie Microsoft Learn i działającej usługi 10 grudnia 2026 r. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Do tej pory każde uruchomienie agenta inicjowałeś samodzielnie. Procedura **procedura** umożliwia usłudze Microsoft Foundry wywołanie agenta po zadziałaniu wyzwalacza: o określonej godzinie, zgodnie z harmonogramem cron lub po nadejściu zdarzenia. W tej lekcji utworzysz prostego agenta „standup digest”, uruchomisz go za pomocą procedury jednorazowej i procedury cron, sprawdzisz uruchomienia i usuniesz wszystkie zasoby.

## Co sprawdzono

| Część | Stan |
|------|--------|
| Testy offline (`tests/test_routines.py`): schemat YAML, minimalny odstęp dla cron, logika pomocnicza, polecenia w pliku README, brak identyfikatorów | Lokalnie przechodzi; CI uruchamia je przy każdym żądaniu ściągnięcia |
| Tworzenie agenta i procedur za pomocą zestawu SDK Python; procedura jednorazowa i procedura `*/5` cron uruchomiły się i zakończyły; `enable`, `disable`, `dispatch`, `list`, `delete` | Uruchomiono na żywo 10 grudnia 2026 r. |
| `azd ai routine create --file`, `show`, `delete` | Uruchomienie na żywo. `list` zwróciło „No routines found”, mimo że procedury istniały; użyj zestawu SDK `list` (zobacz [Rozwiązywanie problemów](#troubleshooting)) |
| Odczytywanie odpowiedzi agenta dla uruchomienia procedury | **Niezweryfikowano.** Rekord uruchomienia zawiera `response_id`, ale próba pobrania go z interfejsu Responses API zwróciła w naszym teście błąd 404 |
| Wyzwalacze zdarzeń (`github_issue`Teams `custom`) | **Nieuruchomione.** Wymagają połączenia z GitHub lub Teams; opisano je wyłącznie na podstawie Learn |
| `azd ai routine update`, a `create` z `--trigger/--at/--time-zone` flagami | **Nieuruchomione na żywo** |

## Cele nauki

- Wyjaśnij, czym jest procedura i czym nie jest.
- Wybierz wyzwalacz (jednorazowy, cykliczny, zdarzenie) i przestrzegaj jego ograniczeń.
- Zapisz procedurę w pliku YAML albo utwórz ją z wiersza poleceń lub za pomocą języka Python.
- Odczytaj historię uruchomień, wstrzymaj procedurę i **usuń ją** , aby przestała zużywać tokeny.

## Wymagania wstępne

- Lekcje 1–2 (agenta opartego na promptach) oraz, w przypadku środowiska hostowanego, [Lekcja 4](../lesson-4-agentdeployment/README.md) i [Lekcja 5](../lesson-5-hosted-agents-production/README.md).
- Projekt Microsoft Foundry z `gpt-5.1` wdrożeniem w [obsługiwanym regionie](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nie w regionach UK West, Switzerland West, Japan West, UAE North ani Norway East).
- Rola **Foundry User** lub wyższa (lub wyższa) w projekcie.
- Python 3.12+, interfejs wiersza polecenia Azure (`az login`) i interfejs wiersza polecenia Azure Developer (`azd`) z rozszerzeniem routines: `azd ext install azure.ai.routines`.

> **Koszt.** Procedura uruchamia się ponownie przy każdym wyzwoleniu, a każde uruchomienie wykonuje model, dopóki jej nie usuniesz. Usuń wszystkie utworzone procedury. Sekcja [Czyszczenie](#clean-up) powinna być pierwszą rzeczą, o której pamiętasz, a nie ostatnią.

## 1. Czym jest procedura

Procedura to zapisana reguła: **jeden wyzwalacz** plus **jedna akcja**. Po zadziałaniu wyzwalacza Foundry wywołuje agenta z zapisanymi danymi wejściowymi. Procedura to nie jest:

| To nie jest | Dlaczego |
|-----------|-----|
| Wywołanie [A2A](../lesson-7-multi-agent-a2a/README.md) wywołanie | A2A to sytuacja, w której jeden agent wywołuje innego, a ty czekasz. Procedura nie ma wywołującego: później tę rolę pełni platforma. |
| Zadanie CI lub cron na twoim komputerze | Działa w Foundry, z tożsamością agenta, nawet gdy twój laptop jest wyłączony. |
| Własna pętla agenta hostowanego | Agent hostowany uruchamia twój kod po wywołaniu. Procedura decyduje, *kiedy* go wywołać. Narzędzie przypomnień dostępne wyłącznie dla agentów hostowanych pozwala agentowi planować własne uruchomienia. |

### Wyzwalacze

| Wyzwalacz `type` | Uruchamia się | Ograniczenia |
|----------------|-------|--------|
| `schedule` | Przy wyrażeniu cron składającym się z 5 pól | Co najmniej 5 minut między uruchomieniami (usługa odrzuca `*/2 * * * *`); `time_zone` wymagana (nazwa IANA lub Windows) |
| `timer` | Raz, o godzinie w formacie ISO 8601 ze strefą UTC | Jednorazowe; nie powtarza się |
| `github_issue` | Po otwarciu lub zamknięciu zgłoszenia | Wymaga połączenia z GitHub, właściciela, repozytorium i `issue_event` |
| `custom` (Teams) | Po otrzymaniu nowej wiadomości w kanale | Wymaga połączenia z Teams i szczegółów kanału |

### Akcja, dane wejściowe i tożsamość

- Akcja to `invoke_agent_responses_api` (protokół Responses) lub `invoke_agent_invocations_api`. Określ obiekt docelowy, podając dokładnie jedno z pól `agent_name` lub `agent_endpoint_id`. Agenty oparte na promptach i agenty hostowane działają; agenty przepływu pracy nie.
- `input` to dane otrzymywane przez agenta. W przypadku wyzwalaczy zdarzeń zastępuje je ładunek zdarzenia.
- Domyślnie procedura działa jako **tożsamość agenta**. `authorization.identity: creator` uruchamia ją jako ciebie, ale możesz ustawić to tylko podczas tworzenia procedury.
- Nieudane wywołania są ponawiane (maksymalnie 5 razy). Uruchomienie jest oznaczane jako ukończone, gdy punkt końcowy agenta zaakceptuje wywołanie ze statusem 2xx, a nie wtedy, gdy agent zakończy pracę.

### Plik YAML czy wiersz poleceń?

| Użyj | Kiedy |
|-----|------|
| Plik YAML (`--file`lub `manage_routines.py create FILE`) | Można go przeglądać, wielokrotnie wykorzystywać i przechowywać w systemie kontroli wersji |
| Flagi (`azd ai routine create --trigger ...`) | Szybki eksperyment |

**Nazwy pól różnią się w zależności od narzędzia.** Pliki w [`routines/`](../../../lesson-10-routines/routines) używają nazw camelCase `azd` oczekuje (`cronExpression`, `timeZone`, `agentName`). `azd` odrzucono snake_case w `--file` w naszym teście. Interfejs REST API i zestaw SDK Python używają snake_case (`cron_expression`), więc `manage_routines.py` konwertuje je automatycznie.

## 2. Utwórz agenta docelowego

Przykładowy agent zawiera wyłącznie instrukcje: zamienia kilka notatek w podsumowanie stand-upu składające się z trzech punktów. Ustaw punkt końcowy, a następnie utwórz agenta.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Przetestuj procedurę bez jej uruchamiania

`--dry-run` weryfikuje plik (minimalny odstęp cron, strefę czasową, jeden wyzwalacz, jedno pole agenta) i wyświetla treść żądania SDK. Nic nie zostaje utworzone.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Uruchom raz, za pięć minut

`--run-in-minutes` zastępuje datę zastępczą w pliku wartością „teraz plus N minut” w strefie UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Zaraz po utworzeniu `runs` widać już jedno uruchomienie, `Running` w fazie `queued`. Sprawdź ponownie po upływie wyznaczonego czasu: stan zmieni się na `Finished` / `completed`, z `attempt_source` `timer_delivery`, elementem `response_id` i elementem `task_id`. W naszym teście uruchomienie zakończyło się około sekundy po wyznaczonej godzinie.

Uruchom procedurę na żądanie za pomocą `dispatch`; dane wejściowe dotyczą tylko tego uruchomienia:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Uruchom zgodnie z harmonogramem, a następnie wstrzymaj

Utwórz procedurę na dni robocze, wyświetl ją, a następnie wyłącz i ponownie włącz. Wyłączona procedura nigdy się nie uruchomi.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Dwa `*.disabled.yaml` pliki pokazują procedury utworzone za pomocą `enabled: false`: podsumowanie tygodnia w piątek oraz jedną używającą `authorization.identity: creator`. Utwórz je jako wyłączone, odczytaj za pomocą `show`, a włączaj tylko wtedy, gdy tego chcesz.

## 6. To samo za pomocą `azd`

`azd` odczytuje te same pliki. Polecenia wymagają punktu końcowego projektu (`-p`, lub `azd ai project set`) oraz zalogowanej `az` sesji. Na wolnym komputerze pierwsze wywołanie może zakończyć się błędem logowania, dopóki token interfejsu wiersza polecenia Azure nie zostanie zapisany w pamięci podręcznej; uruchom `az account get-access-token` raz i ponów próbę.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Flagi służą do szybkich eksperymentów, na przykład `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Typ wyzwalacza, typ akcji i tożsamość wywołująca mogą być ustawione tylko podczas tworzenia; `update` zmienia pozostałe elementy. Uruchom `azd ai routine create --help` , aby wyświetlić pełną listę.

## Czyszczenie

Usuń **najpierw procedury, a potem agenta**. Pozostawiona procedura nadal będzie wywoływać agenta, który już nie istnieje, albo nadal zużywać tokeny, jeśli agent istnieje. W przypadku nazw, których nie udało się utworzyć, pojawi się po prostu komunikat „not found”.

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` przed usunięciem agenta powinno pokazywać, że nie ma tam żadnych twoich zasobów.

## Testowanie części offline

W katalogu głównym repozytorium: `python -m unittest discover -v -s tests -p test_routines.py`. Nie wymaga dostępu do Azure.

## Rozwiązywanie problemów

| Objaw | Przyczyna i rozwiązanie |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Odstęp cron krótszy niż 5 minut. Użyj `*/5` lub dłuższego odstępu. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Do polecenia `azd` tworzenia przekazano snake_case plik. Użyj camelCase albo utwórz go za pomocą `manage_routines.py`. |
| `azd` kończy się błędem `AzureDeveloperCLICredential: exit status 1` | Powolne pobieranie `az` tokenu. Uruchom `az account get-access-token` raz, a następnie ponów próbę. |
| `azd ai routine list` wyświetla komunikat „No routines found” | Zaobserwowano w wersji 1.0.0, gdy usługa miała procedury. Użyj `python manage_routines.py list`. |
| Procedura jednorazowa nigdy się nie uruchamia | `at` jest w przeszłości, nie ma strefy UTC lub procedura jest wyłączona. |
| 404 podczas pobierania `response_id` | uruchomienia zaobserwowano w naszym teście; zamiast tego odczytaj rekord uruchomienia z `runs` . |
| Błąd uprawnień | Potrzebujesz roli Foundry User lub wyższej w projekcie. |

## Następne kroki

- Monitoruj uruchomienia procedur, koszty i błędy w [Lekcja 12: monitorowanie produkcji](../lesson-12-production-monitoring/README.md).
- Porównaj z wywołaniami agent-agent w [Lekcja 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Źródła

- [Uruchamianie agentów za pomocą procedur (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Narzędzie przypomnień dla agentów hostowanych (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->