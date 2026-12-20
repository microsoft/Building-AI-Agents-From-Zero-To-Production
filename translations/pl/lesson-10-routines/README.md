# Lekcja 10: Uruchamianie agentów według harmonogramu lub po wystąpieniu zdarzenia za pomocą rutyn (wersja zapoznawcza)

> **Wersja zapoznawcza.** Rutyny i rozszerzenie `azd ai routine` są w wersji zapoznawczej i mogą ulec zmianie. Lekcję sprawdzono na podstawie Microsoft Learn i działającej usługi 10 grudnia 2026 r. (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Do tej pory każde uruchomienie agenta rozpoczynałeś samodzielnie. **Rutyna** instruuje Microsoft Foundry, aby wywołać agenta po wystąpieniu wyzwalacza: o określonej porze, zgodnie z harmonogramem cron lub po nadejściu zdarzenia. W tej lekcji utworzysz prostego agenta przygotowującego „podsumowanie stand-upu”, uruchomisz go za pomocą jednorazowej rutyny i rutyny cron, sprawdzisz uruchomienia i usuniesz wszystko.

## Co zweryfikowano

| Część | Stan |
|------|--------|
| Testy offline (`tests/test_routines.py`): schemat YAML, minimalny odstęp cron, logika pomocnicza, polecenia README, brak identyfikatorów | Lokalnie zaliczone; CI uruchamia je przy każdym pull requeście |
| Tworzenie agenta i rutyn za pomocą zestawu SDK Python; jednorazowa rutyna i rutyna `*/5` cron uruchomiły się i zakończyły; `enable`, `disable`, `dispatch`, `list`, `delete` | Uruchomienie na żywo 10 grudnia 2026 r. |
| `azd ai routine create --file`, `show`, `delete` | Uruchomienie na żywo. `list` zwróciło „Nie znaleziono rutyn”, mimo że rutyny istniały; użyj zestawu SDK `list` (zobacz [Rozwiązywanie problemów](#troubleshooting)) |
| Odczytywanie odpowiedzi agenta dla uruchomienia rutyny | **Niezweryfikowane.** Rekord uruchomienia zawiera `response_id`, ale w naszym teście pobranie go z Responses API zwróciło błąd 404 |
| Wyzwalacze zdarzeń (`github_issue`, Teams `custom`) | **Nieuruchomione.** Wymagają połączenia z GitHubem lub Teams; opisano je wyłącznie na podstawie Learn |
| `azd ai routine update`, i `create` z `--trigger/--at/--time-zone` flagami | **Nie uruchomiono na żywo** |

## Cele nauki

- Wyjaśnij, czym jest rutyna, a czym nie jest.
- Wybierz wyzwalacz (jednorazowy, cykliczny, zdarzenie) i przestrzegaj jego ograniczeń.
- Zapisz rutynę w pliku YAML lub utwórz ją z wiersza poleceń albo za pomocą języka Python.
- Odczytaj historię uruchomień, wstrzymaj rutynę i **usuń ją** , aby przestała zużywać tokeny.

## Wymagania wstępne

- Lekcje 1–2 (agenta opartego na promptach) oraz, w przypadku środowiska hostowanego, [Lekcja 4](../lesson-4-agentdeployment/README.md) i [Lekcja 5](../lesson-5-hosted-agents-production/README.md).
- Projekt Microsoft Foundry z `gpt-5.1` wdrożeniem w [obsługiwanym regionie](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (nie w UK West, Switzerland West, Japan West, UAE North ani Norway East).
- Rola **Foundry User** lub wyższa (lub wyższa) w projekcie.
- Python 3.12+, Azure CLI (`az login`) oraz Azure Developer CLI (`azd`) z rozszerzeniem routines: `azd ext install azure.ai.routines`.

> **Koszty.** Rutyna działa przy każdym wyzwoleniu, a każde wyzwolenie uruchamia model — aż do jej usunięcia. Usuń każdą utworzoną rutynę. Sekcja [Czyszczenie](#clean-up) powinna od razu przyjść ci na myśl, a nie dopiero na końcu.

## 1. Czym jest rutyna

Rutyna to zapisana reguła: **jeden wyzwalacz** plus **jedna akcja**. Po wystąpieniu wyzwalacza Foundry wywołuje agenta z zapisanymi danymi wejściowymi. Rutyna to nie:

| To nie jest | Dlaczego |
|-----------|-----|
| Wywołanie [A2A](../lesson-7-multi-agent-a2a/README.md) call | A2A to wywołanie jednego agenta przez drugi, na które czekasz. Rutyna nie ma wywołującego: później to platforma pełni tę rolę. |
| Zadanie CI lub cron na twoim komputerze | Działa w Foundry, z tożsamością agenta, nawet gdy twój laptop jest wyłączony. |
| Własna pętla hostowanego agenta | Hostowany agent uruchamia twój kod po wywołaniu. Rutyna decyduje, *kiedy* go wywołać. Narzędzie przypomnień, dostępne wyłącznie dla hostowanych agentów, pozwala agentowi samodzielnie zaplanować wywołanie. |

### Wyzwalacze

| Wyzwalacz `type` | Uruchamia się | Ograniczenia |
|----------------|-------|--------|
| `schedule` | Według 5-polowego wyrażenia cron | Co najmniej 5 minut między uruchomieniami (usługa odrzuca `*/2 * * * *`); `time_zone` wymagana (nazwa IANA lub Windows) |
| `timer` | Raz, o podanej godzinie w formacie ISO 8601 z przesunięciem UTC | Jednorazowo; nie powtarza się |
| `github_issue` | Po otwarciu lub zamknięciu zgłoszenia | Wymaga połączenia z GitHubem, właściciela, repozytorium i `issue_event` |
| `custom` (Teams) | Po opublikowaniu nowej wiadomości na kanale | Wymaga połączenia z Teams i szczegółów kanału |

### Akcja, dane wejściowe i tożsamość

- Akcja to `invoke_agent_responses_api` (protokół Responses) lub `invoke_agent_invocations_api`. Wskaż cel, używając dokładnie jednego z pól `agent_name` lub `agent_endpoint_id`. Agenty oparte na promptach i agenty hostowane działają; agenty workflow nie.
- `input` to dane otrzymywane przez agenta. W przypadku wyzwalaczy zdarzeń zastępuje je ładunek zdarzenia.
- Domyślnie rutyna działa w ramach **tożsamości agenta**. `authorization.identity: creator` uruchamia ją w twoim imieniu, ale można to ustawić tylko podczas tworzenia rutyny.
- Nieudane wywołania są ponawiane (maksymalnie 5 razy). Uruchomienie jest oznaczane jako ukończone, gdy punkt końcowy agenta zaakceptuje wywołanie i zwróci status 2xx, a nie wtedy, gdy agent zakończy pracę.

### Plik YAML czy wiersz poleceń?

| Użyj | Gdy |
|-----|------|
| Plik YAML (`--file`lub `manage_routines.py create FILE`) | Można go przeglądać i wielokrotnie używać, a także przechowywać w systemie kontroli źródeł |
| Flagi (`azd ai routine create --trigger ...`) | Szybki eksperyment |

**Nazwy pól różnią się w zależności od narzędzia.** Pliki w [`routines/`](../../../lesson-10-routines/routines) używają nazw w camelCase `azd` oczekuje (`cronExpression`, `timeZone`, `agentName`). `azd` odrzucone snake_case w `--file` w naszym teście. REST API i zestaw SDK Python używają snake_case (`cron_expression`), więc `manage_routines.py` konwertuje je za ciebie.

## 2. Utwórz agenta docelowego

Przykładowy agent zawiera tylko instrukcje: przekształca kilka notatek w trzy wypunktowane informacje do podsumowania stand-upu. Ustaw punkt końcowy, a następnie utwórz agenta.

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

## 3. Wyświetl podgląd rutyny bez jej uruchamiania

`--dry-run` weryfikuje plik (minimalny odstęp cron, strefa czasowa, jeden wyzwalacz, jedno pole agenta) i wyświetla treść żądania zestawu SDK. Nic nie zostaje utworzone.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Uruchom raz, za pięć minut

`--run-in-minutes` zastępuje datę zastępczą z pliku wartością „teraz plus N minut” w strefie UTC.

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

Tuż po utworzeniu `runs` już pokazuje jedno uruchomienie, `Running` w fazie `queued`. Sprawdź ponownie po upływie wyznaczonego czasu: status zmieni się na `Finished` / `completed`, z `attempt_source` `timer_delivery`, `response_id` i `task_id`. W naszym teście uruchomienie zakończyło się około sekundy po czasie wyzwolenia.

Uruchom rutynę na żądanie za pomocą `dispatch`; dane wejściowe dotyczą tylko tego uruchomienia:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Uruchom według harmonogramu, a następnie wstrzymaj

Utwórz rutynę na dni robocze, wyświetl jej listę, a następnie wyłącz ją i włącz ponownie. Wyłączona rutyna nigdy się nie uruchamia.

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

Dwa `*.disabled.yaml` pliki pokazują rutyny utworzone za pomocą `enabled: false`: podsumowanie tygodnia w piątek oraz rutynę korzystającą z `authorization.identity: creator`. Utwórz je jako wyłączone, odczytaj za pomocą `show`, a włączaj tylko wtedy, gdy rzeczywiście tego chcesz.

## 6. To samo za pomocą `azd`

`azd` odczytuje te same pliki. Polecenia wymagają punktu końcowego projektu (`-p`, albo `azd ai project set`) oraz zalogowanej `az` sesji. Na wolnym komputerze pierwsze wywołanie może zakończyć się błędem logowania, dopóki token Azure CLI nie zostanie zapisany w pamięci podręcznej; uruchom `az account get-access-token` raz i ponów próbę.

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

Flagi służą do szybkich eksperymentów, na przykład `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. Typ wyzwalacza, typ akcji i tożsamość wywołująca mogą być ustawione tylko podczas tworzenia; `update` zmienia pozostałe ustawienia. Uruchom `azd ai routine create --help` , aby wyświetlić pełną listę.

## Czyszczenie

Najpierw usuń **rutyny, a potem agenta**. Pozostawiona rutyna nadal będzie wywoływać agenta, który już nie istnieje, albo zużywać tokeny, jeśli agent nadal działa. Nazwy, dla których niczego nie utworzono, po prostu zwracają komunikat „nie znaleziono”.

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

`list` przed usunięciem agenta powinno wskazywać, że nie ma tam żadnych twoich elementów.

## Testowanie części offline

W katalogu głównym repozytorium uruchom: `python -m unittest discover -v -s tests -p test_routines.py`. Nie wymaga dostępu do Azure.

## Rozwiązywanie problemów

| Objaw | Przyczyna i rozwiązanie |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Odstęp cron krótszy niż 5 minut. Użyj `*/5` dłuższego odstępu. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Do polecenia `azd` tworzenia przekazano snake_case plik. Użyj camelCase albo utwórz rutynę za pomocą `manage_routines.py`. |
| `azd` kończy się błędem `AzureDeveloperCLICredential: exit status 1` | Pobieranie tokenu `az` trwa długo. Uruchom `az account get-access-token` raz, a następnie ponów próbę. |
| `azd ai routine list` wyświetla komunikat „Nie znaleziono rutyn” | Zaobserwowano w wersji 1.0.0, gdy usługa miała rutyny. Użyj `python manage_routines.py list`. |
| Jednorazowa rutyna nigdy się nie uruchamia | `at` ma datę z przeszłości, nie ma przesunięcia UTC albo rutyna jest wyłączona. |
| 404 podczas pobierania `response_id` | Wystąpiło w naszym teście; odczytaj rekord uruchomienia z `runs` zamiast tego. |
| Błąd uprawnień | W projekcie potrzebujesz roli Foundry User lub wyższej. |

## Następne kroki

- Monitoruj uruchomienia rutyn, koszty i błędy w [Lekcja 12: monitorowanie produkcyjne](../lesson-12-production-monitoring/README.md).
- Porównaj z wywołaniami agent-agent w [Lekcja 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Źródła

- [Uruchamianie agentów za pomocą rutyn (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Narzędzie przypomnień dla hostowanych agentów (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->