# Przywracanie poprzedniej wersji agenta hostowanego

Wersja agenta hostowanego jest niezmienna, a numery wersji nigdy nie są ponownie używane. Przywrócenie poprzedniej wersji polega więc na **zmianie routingu**: skierowaniu endpointu agenta na ostatnią działającą wersję. Nic nie jest ponownie kompilowane ani wdrażane, a wadliwa wersja pozostaje dostępna do diagnozy.

> **Stan:** zweryfikowano 10 grudnia 2026 r. przy użyciu azd 1.40.2 i `azure.ai.agents` rozszerzenia 1.3.1. Część wskazówek Learn dotyczących CI/CD agentów hostowanych jest oznaczona jako **(wersja zapoznawcza)**, więc polecenia i dane wyjściowe mogą się zmieniać. Ten runbook jest częścią [Lekcji 13](README.md).

## Zanim zaczniesz

Potrzebujesz trzech rzeczy:

- Nazwy **agenta** ((czyli `name` nazwy usługi w `azure.yaml`) oraz **nazwy usługi** (klucza w `services:`). W lekcji są to `dev-onboarding` w obu przypadkach. Polecenia `azd ai agent` przyjmują nazwę usługi. azd kończy działanie komunikatem `no azure.ai.agent service named '<agent-name>' found in azure.yaml` jeśli podasz nazwę agenta różną od nazwy usługi. Poniższe adresy URL żądań używają nazwy agenta.
- Numer **ostatniej działającej wersji**. Podsumowanie zadania nieudanego uruchomienia podaje go jako `Previous version`. Możesz go też odczytać w portalu Foundry.
- Środowisko azd dla etapu, który naprawiasz, utworzone za pomocą `azd env new` lub wybrane za pomocą `azd env select <environment>`, oraz zalogowane poświadczenia do projektu.

## 1. Przypnij endpoint do działającej wersji

Endpoint udostępnia najnowszą wersję, chyba że selektor wersji wskazuje inaczej. Dodaj selektor do usługi w `azure.yaml`. Użyj dosłownego numeru wersji, pojedynczej reguły i 100 procent ruchu. azd nie rozwija `${VAR}` odwołań wewnątrz tego bloku.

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

Zastosuj zmianę. Nie utworzy ona nowej wersji:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

Krok potoku **Przywróć poprzednią wersję** robi to samo automatycznie, gdy krok po promocji zakończy się niepowodzeniem, i zgłasza ostrzeżenie. Ten krok przywraca tylko poprzednią wersję. Nigdy nie usuwa wersji kandydującej.

## 2. Sprawdź, co udostępnia endpoint

Odczytaj ponownie selektor. Dane wyjściowe muszą wskazywać jedną regułę dla działającej wersji i 100 procent ruchu:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Następnie potwierdź to rzeczywistym żądaniem. Wyślij jedno **bez** sesji, ponieważ sesja przypięta do wersji pozostaje przy tej wersji, dopóki działa jej środowisko obliczeniowe. Odpowiedź podaje wersję, która na nie odpowiedziała, w `agent_reference.version`:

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

Na koniec ponownie uruchom przypadki testów dymnych tak samo jak potok ([Krok 2 lekcji](README.md#step-2-replay-the-smoke-cases)). Nie podają wersji, więc testują trasę używaną przez klientów.

## 3. Sprawdź, kto nadal korzysta z wadliwej wersji

- **Nowe żądania** podążają za endpointem, więc po pomyślnym zastosowaniu aktualizacji trafiają do działającej wersji.
- **Sesje przypięte do wersji** nadal z niej korzystają. Po upływie limitu czasu bezczynności (domyślnie 15 minut) taka sesja zostaje wznowiona z wersją wskazywaną przez endpoint.

## 4. Napraw to na stałe

Ponowne przypięcie to rozwiązanie tymczasowe. Gdy znasz już przyczynę, wprowadź poprawkę za pomocą potoku:

1. Wycofaj lub popraw zmianę w `main`. Następnie potok wdraża **nową** wersję, przypina środowisko produkcyjne do aktualnie używanej wersji, testuje kandydującą wersję i promuje ją po zatwierdzeniu.
2. Nie uruchamiaj ponownie przebiegu przepływu pracy dla starszego zatwierdzenia. Jego pierwszy krok celowo kończy działanie, gdy `main` ma nowsze zatwierdzenie, dzięki czemu nieaktualny przebieg nie może nadpisać nowszego wydania.
3. Zapisz numer wersji i przyczynę w rejestrze wydań (żądaniu ściągnięcia lub zgłoszeniu). Ręczne ponowne przypięcie nie jest zapisywane w git, ponieważ potok modyfikuje `azure.yaml` tylko kopię w środowisku uruchomieniowym.

## Usuwaj wadliwą wersję tylko w ramach porządków

Usunięcie wersji nie jest przywróceniem poprzedniej wersji, ponieważ nie zmienia tego, co udostępnia endpoint. Gdy endpoint jest już bezpiecznie przypięty, a wersja nie jest potrzebna, usuń tylko tę wersję:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Bez `--version`polecenie usuwa całego agenta i wszystkie jego wersje. `--force` kończy aktywne sesje i wymaga wyrażenia zgody, gdy uruchamiasz polecenie z `--no-prompt`.

## Gdy trasa nie zmienia się

| Objaw | Prawdopodobna przyczyna | Co zrobić |
| --- | --- | --- |
| `endpoint update` prosi o potwierdzenie zmiany | azd prosi o zgodę na zmianę niezgodną wstecz. `--force` pomija potwierdzenie. | Przeczytaj komunikat, a następnie przekaż `--force` jeśli zmiana jest zamierzona. |
| `endpoint show` nadal wyświetla wadliwą wersję | Reguła nie została zapisana w `azure.yaml` odczytanym przez azd. | Sprawdź, czy jesteś w folderze agenta i czy nazwa usługi jest zgodna, a następnie zaktualizuj ponownie. |
| Żądania nadal pochodzą z wadliwej wersji | Wywołujący używa sesji przypiętej do tej wersji. | Rozpocznij nową sesję lub poczekaj, aż upłynie limit czasu bezczynności. |
| `azd ai agent show` kończy się niepowodzeniem | Odczytuje wartości, które `azd deploy` zapisuje w środowisku azd, a to środowisko nie zawiera jeszcze żadnych wartości. | Użyj `azd ai agent endpoint show`. Działa w nowym środowisku. |
| Potok nie przywrócił wersji | Błąd wystąpił przed promocją, więc wersja produkcyjna nie została zmieniona. | Nie trzeba nic robić. Sprawdź endpoint, aby się upewnić. |

## Zobacz też

- [Lekcja 13: Wdrażanie agentów za pomocą CI/CD](README.md)
- [Zarządzanie agentami hostowanymi](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promowanie agentów hostowanych do środowiska produkcyjnego za pomocą interfejsu wiersza poleceń Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->