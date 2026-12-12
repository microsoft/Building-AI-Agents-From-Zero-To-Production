# Przywróć poprzednią wersję hostowanego agenta

Wersja hostowanego agenta jest niezmienna, a numery wersji nigdy nie są ponownie używane. Dlatego przywrócenie poprzedniej wersji jest **zmianą routingu**: polegającą na skierowaniu punktu końcowego agenta na ostatnią sprawną wersję. Niczego się nie przebudowuje ani nie wdraża ponownie, a wadliwa wersja pozostaje dostępna do diagnozy.

> **Stan:** sprawdzono 10 grudnia 2026 r. przy użyciu azd 1.40.2 i `azure.ai.agents` rozszerzeniem 1.3.1. Część wskazówek Learn dotyczących CI/CD jest oznaczona jako **(wersja zapoznawcza)**, więc polecenia i dane wyjściowe mogą się zmieniać. Ta instrukcja jest częścią [Lekcji 13](README.md).

## Zanim zaczniesz

Potrzebujesz trzech rzeczy:

- Nazwa **agenta** ((nazwa `name` usługi w `azure.yaml`) oraz **nazwa usługi** (klucz pod `services:`). `dev-onboarding` w obu przypadkach `azd ai agent` polecenia wymagają nazwy usługi. azd kończy działanie z komunikatem `no azure.ai.agent service named '<agent-name>' found in azure.yaml` gdy podasz nazwę agenta różną od nazwy usługi. W adresach URL żądań poniżej używana jest nazwa agenta.
- Numer **ostatniej sprawnej wersji**. Podsumowanie zadania nieudanego przebiegu podaje ją jako `Previous version`. Możesz też odczytać ją w portalu Foundry.
- Środowisko azd dla etapu, który naprawiasz, utworzone za pomocą `azd env new` lub wybrane za pomocą `azd env select <environment>`, oraz zalogowane dane uwierzytelniające do projektu.

## 1. Przypnij punkt końcowy do poprawnej wersji

Punkt końcowy udostępnia najnowszą wersję, chyba że selektor wersji wskazuje inaczej. Dodaj selektor do usługi w `azure.yaml`. Użyj dosłownego numeru wersji, pojedynczej reguły i 100 procent ruchu. azd nie rozwija `${VAR}` odwołań wewnątrz tego bloku.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Zastosuj tę zmianę. Nie tworzy to nowej wersji:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Krok potoku **Przywróć poprzednią wersję** robi to samo automatycznie, gdy krok po awansowaniu wersji zakończy się niepowodzeniem, i zgłasza ostrzeżenie. Ten krok przywraca tylko poprzednią wersję. Nigdy nie usuwa wersji kandydującej.

## 2. Sprawdź, którą wersję udostępnia punkt końcowy

Odczytaj ponownie selektor. Dane wyjściowe muszą pokazywać jedną regułę, dla poprawnej wersji, obejmującą 100 procent ruchu:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Następnie potwierdź to rzeczywistym żądaniem. Wyślij jedno **bez** sesji, ponieważ sesja przypięta do wersji pozostaje przy tej wersji, dopóki działa jej zasób obliczeniowy. Odpowiedź podaje wersję, która na nie odpowiedziała, w `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Na koniec ponownie uruchom testy smoke w taki sam sposób jak potok ([Krok 2 lekcji](README.md#step-2-replay-the-smoke-cases)). Nie podają one wersji, więc testują trasę używaną przez klientów.

## 3. Sprawdź, kto nadal korzysta z wadliwej wersji

- **Nowe żądania** podążają za punktem końcowym, więc po pomyślnym zastosowaniu aktualizacji trafiają do poprawnej wersji.
- **Sesje przypięte do wersji** nadal działają na niej. Po upływie limitu czasu bezczynności (domyślnie 15 minut) taka sesja wznawia działanie z wersją punktu końcowego.

## 4. Napraw problem na dobre

Ponowne przypięcie to rozwiązanie tymczasowe. Gdy poznasz przyczynę, wprowadź poprawkę za pośrednictwem potoku:

1. Cofnij lub popraw zmianę w `main`. Potok wdroży wtedy **nową** wersję, przypnie środowisko produkcyjne do aktualnie działającej wersji, przetestuje wersję kandydującą i awansuje ją po zatwierdzeniu.
2. Nie uruchamiaj ponownie przebiegu workflow dla starszego commita. Jego pierwszy krok celowo zatrzymuje się, gdy `main` ma nowszy commit, więc nieaktualny przebieg nigdy nie nadpisze nowszego wydania.
3. Zapisz numer wersji i przyczynę w rejestrze wydań (żądaniu pull lub zgłoszeniu). Ręczne ponowne przypięcie nie jest zapisywane w git, ponieważ potok modyfikuje `azure.yaml` tylko kopię w runnerze.

## Usuwaj wadliwą wersję tylko w ramach porządków

Usunięcie wersji nie jest wycofaniem zmiany, ponieważ nie zmienia wersji udostępnianej przez punkt końcowy. Gdy punkt końcowy jest już bezpiecznie przypięty, a wersja nie jest potrzebna, usuń tylko tę wersję:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez `--version`polecenie usuwa całego agenta i wszystkie jego wersje. `--force` kończy aktywne sesje i jest wymagane jako potwierdzenie przy uruchamianiu z `--no-prompt`.

## Gdy trasa się nie zmienia

| Objaw | Prawdopodobna przyczyna | Co zrobić |
| --- | --- | --- |
| `endpoint update` prosi o potwierdzenie zmiany | azd prosi o zgodę na zmianę niezgodną wstecz. `--force` pomija potwierdzenie. | Przeczytaj komunikat, a następnie podaj `--force` jeśli zamierzasz wprowadzić tę zmianę. |
| `endpoint show` nadal wyświetla wadliwą wersję | Reguła nie została zapisana w `azure.yaml` odczytanym przez azd. | Sprawdź, czy jesteś w folderze agenta i czy nazwa usługi jest zgodna, a następnie ponownie zaktualizuj konfigurację. |
| Żądania nadal są obsługiwane przez wadliwą wersję | Wywołujący korzysta z sesji przypiętej do tej wersji. | Rozpocznij nową sesję lub poczekaj, aż upłynie limit czasu bezczynności. |
| `azd ai agent show` kończy się niepowodzeniem | Odczytuje wartości, które `azd deploy` zapisuje w środowisku azd, a to środowisko nie zawiera jeszcze żadnych wartości. | Użyj `azd ai agent endpoint show`. Działa w nowym środowisku. |
| Potok nie przywrócił wersji | Błąd wystąpił przed awansowaniem wersji, więc środowisko produkcyjne nie zostało przełączone. | Nie musisz nic robić. Sprawdź punkt końcowy, aby mieć pewność. |

## Zobacz też

- [Lekcja 13: Wdrażanie agentów za pomocą CI/CD](README.md)
- [Zarządzanie hostowanymi agentami](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Awansowanie hostowanych agentów do środowiska produkcyjnego za pomocą Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->