# Lekcja 13: Wdrażanie agentów za pomocą CI/CD

W lekcjach 4 i 5 ręcznie wdrożono agenta Developer Onboarding za pomocą `azd deploy`. To działa przy pierwszym wydaniu. Nie sprawdzi się przy dziesiątym: nikt nie pamięta, która wersja jest aktywna, nikt ponownie nie uruchamia kontroli, a błędna zmiana promptu trafia do użytkowników, zanim ktokolwiek ją przeczyta.

W tej lekcji opakujesz tego samego agenta w potok. Każde żądanie ściągnięcia jest oceniane. Każde scalenie jest kompilowane, testowane, wdrażane w środowisku testowym, poddawane testom dymnym i promowane do środowiska produkcyjnego dopiero po zatwierdzeniu przez człowieka. Otrzymasz dwa gotowe do skopiowania przepływy pracy GitHub Actions, plik testów dymnych, które możesz odtworzyć na swoim laptopie, niewielką ewaluację oraz procedurę wycofywania zmian.

> **Stan:** zweryfikowano 10 grudnia 2026 r. Rozszerzenie `azd ai eval` polecenia (i rozszerzenie `azure.ai.evaluations` 1.0.0-beta.2) oraz `microsoft/ai-agent-evals` GitHub Action mają status **Beta**, , a część wskazówek Learn dotyczących CI/CD dla hostowanych agentów jest oznaczona jako **(wersja zapoznawcza)**. Polecenia i ich wyniki mogą ulec zmianie. Strony Learn wymieniono w sekcji [Źródła](#sources).

> **Co zweryfikowano:** testy offline w `tests/test_agent_cicd.py` oraz `actionlint` sprawdzają oba szablony przepływów pracy. Polecenia uruchamiane przez przepływy pracy zostały ręcznie odtworzone w tymczasowym projekcie Microsoft Foundry przy użyciu azd 1.40.2 i `azure.ai.agents` 1.3.1. **Nie uruchomiono żadnego przepływu pracy hostowanego przez GitHub, a `azd pipeline config` nie zostało uruchomione.** Pełna lista znajduje się w sekcji [Co zweryfikowano](#what-is-validated).

## Cele nauki

Po tej lekcji będziesz umieć:

- Wyjaśnić, czym różni się dostarczanie agenta od dostarczania zwykłej aplikacji.
- Skonfigurować bezhasłowe logowanie z GitHub do Azure (OIDC)i dokładnie wiedzieć, co tworzy `azd pipeline config` .
- Blokować scalanie żądań ściągnięcia, jeśli wskaźnik zaliczonych ewaluacji jest zbyt niski, za pomocą `azd ai eval`.
- Wdrażać w środowisku testowym, przeprowadzać testy dymne i promować do środowiska produkcyjnego po zatwierdzeniu, bez kierowania ruchu do nieprzetestowanej wersji.
- Wycofywać zmiany, wskazując punkt końcowy na sprawdzoną wersję.
- Utrzymywać niski koszt potoku, chronić go przed żądaniami ściągnięcia z forków i wzmacniać zabezpieczenia przed atakami na łańcuch dostaw.

## Wymagania wstępne

| Potrzebujesz | Dlaczego |
| --- | --- |
| Agenta hostowanego z lekcji 4, wdrożonego co najmniej raz | Potok wdraża `lesson-4-agentdeployment/hosted-agent`. |
| [Lekcja 3](../lesson-3-agent-evals/README.md) (ewaluacje) | Kontrola wykorzystuje ponownie koncepcję ewaluatorów ocenianych przez model sędziujący. |
| Repozytorium GitHub, którym możesz zarządzać, ze środowiskami | Środowiska przechowują zatwierdzenia i zmienne dla poszczególnych etapów. W ramach planu GitHub Free środowiska są dostępne tylko dla repozytoriów publicznych. |
| Azure Developer CLI (`azd`) 1.40.2 lub nowsza | Szablony przypinają wersję 1.40.2. |
| Rozszerzenie `azure.ai.agents` rozszerzenie (1.3.1) | Zainstaluj je za pomocą `azd extension install azure.ai.agents --version 1.3.1`. |
| Rozszerzenie `azure.ai.evaluations` rozszerzenie (**Beta**, 1.0.0-beta.2) | Zainstaluj je za pomocą `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Pakiet rozszerzenia go nie zawiera, dlatego zainstaluj je jawnie. `microsoft.foundry` pakiet rozszerzenia go nie zawiera, dlatego zainstaluj je jawnie. |
| Python 3.13 | Testy agenta z lekcji 4 w CI są uruchamiane w Pythonie 3.13. |
| GitHub CLI (`gh`) | Ustawia zmienne i weryfikuje przypięte wersje akcji. |
| `jq` oraz `yq` (opcjonalnie) | Odtwarzaj kroki przepływu pracy na swoim komputerze. Szablony korzystają z kopii dostępnych już na hostowanych przez GitHub runnerach. |
| Uprawnienia do utworzenia rejestracji aplikacji Microsoft Entra i przypisania ról w projekcie Foundry | OIDC wymaga tożsamości dla potoku. Jeśli nie możesz jej utworzyć, poproś administratora. |

Szablony odczytują nazwę wdrożenia modelu ze zmiennej `MODEL_DEPLOYMENT` , a kurs używa `gpt-5.1` do czatu, a także do modelu sędziującego w ewaluacji. Modele są wycofywane zgodnie z opublikowanym harmonogramem, dlatego przed wyborem wdrożenia do potoku, który będzie działał przez wiele miesięcy, sprawdź [harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) .

## Czym różni się dostarczanie agenta od dostarczania aplikacji

Potok agenta ma takie same etapy jak każdy inny: kompilacja, testowanie, wdrażanie i wydanie. Zmienia się to, co każdy etap może zagwarantować.

| Kwestia | Potok zwykłej aplikacji | Potok agenta |
| --- | --- | --- |
| Co oznacza zaliczenie testu | To samo wejście, ten sam wynik. Sprawdzasz równość. | Ten sam prompt za każdym razem daje inne sformułowanie. **Przypadki testów dymnych** sprawdzają luźno dopasowane, niewrażliwe na wielkość liter fragmenty tekstu, aby potwierdzić, że agent działa i mieści się w zakresie swojej roli. Ewaluacja **ewaluacja** ocenia jakość: model sędziujący ocenia odpowiedzi na zbiorze danych, a warunkiem zaliczenia jest odpowiedni odsetek zaliczonych przypadków, a nie „same zielone wyniki”. |
| Co zmienia się bez zatwierdzenia | Prawie nic: zależności są zablokowane. | Wdrożenie modelu (wersje modeli są wycofywane, limity przydziałów ulegają zmianom), podobnie jak punkty końcowe narzędzi i zawartość magazynu wektorowego. To samo zatwierdzenie może zachowywać się inaczej w przyszłym tygodniu, więc uruchamiaj kontrole również według harmonogramu ([Lekcja 12](../lesson-12-production-monitoring/README.md)). |
| Wdrożenie a wydanie | Wdrożenie jest jednocześnie wydaniem. | `azd deploy` tworzy nową, niezmienną wersję agenta **wersję**. Punkt końcowy agenta obsługuje najnowszą wersję, chyba że przypniesz konkretną. Wydanie polega na zmianie routingu, dlatego najpierw przypnij wersję produkcyjną. |
| Wycofywanie zmian | Ponowne wdrożenie poprzedniej kompilacji. | Wskaż punkt końcowy na starszą wersję. Wersje pozostają dostępne, dopóki ich nie usuniesz, a ich numery nigdy nie są ponownie używane. |
| Tożsamości | Jedna tożsamość wdrożeniowa. | Tożsamość potoku wdraża agenta. Własna tożsamość każdego agenta wywołuje modele i narzędzia w czasie działania. Przyznaj każdej z nich tylko wymagane role. |
| Środowiska | Często jedna aplikacja z kilkoma gniazdami wdrożeniowymi. | Learn zaleca używanie osobnego projektu Foundry dla każdego środowiska. |
| Koszt przebiegu testów | Minuty procesora. | Do tego tokeny modelu. Ewaluacja na pięciu wierszach zużyła około 10–12 tysięcy tokenów modelu sędziującego, a jej odtworzenie w ramach tej lekcji zajęło około minuty. |

## Co zawiera ta lekcja

| Ścieżka | Opis |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Wypchnięcie do `main`: kompilacja i testy, wdrożenie w środowisku testowym, testy dymne, a następnie promocja do środowiska produkcyjnego po zatwierdzeniu. |
| `workflows/evaluate-agent.yml` | Kontrola żądań ściągnięcia: kontrole offline dla wszystkich, ewaluacja na żywo dla żądań ściągnięcia pochodzących z tego samego repozytorium. |
| `smoke-cases.json` | Pięć testów dymnych, które można odtworzyć i które odpowiadają formatowi używanemu w przepływie pracy testów dymnych kursu. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definicja ewaluacji i zbiór danych zawierający pięć wierszy. |
| `evals/evidence.jq` | Tworzy artefakt z dowodami na podstawie listy dozwolonych plików, dzięki czemu odpowiedzi agenta nigdy nie opuszczają przebiegu. |
| `rollback.md` | Procedura wycofywania zmian. |

Przepływy pracy znajdują się w tym folderze, a nie w `.github/workflows/`, więc nigdy nie są uruchamiane w repozytorium kursu. Skopiuj je do własnego repozytorium, aby z nich korzystać ([kroku 5](#step-5-copy-and-adapt-the-templates)).

## Zarys potoku

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Kontrola | Gdzie | Potok zostaje zatrzymany, gdy |
| --- | --- | --- |
| Testy jednostkowe | `build-test`, `offline-checks` | Dowolny test agenta nie przejdzie lub agent nie ma testów. |
| `azd ai agent doctor --local-only` | `build-test` | Definicja projektu lub pliki pakietu są nieprawidłowe. Bez logowania do platformy Azure. |
| Testy dymne | `deploy-staging`, `promote-production` | Wdrożona wersja nie odpowiada lub wykracza poza swoją rolę. |
| Odsetek zaliczonych ewaluacji | `live-eval` | Zalicza mniej niż 80 procent wierszy. |
| Zatwierdzenie środowiska | `evaluation`, `production` | Wymagany recenzent nie zatwierdził zmiany. |
| Kontrola obsługiwanej wersji | `promote-production` | Punkt końcowy nie obsługuje właśnie promowanej wersji. |

## Krok 1: Uruchom kontrole na swoim komputerze

Uruchom to, co wykonuje zadanie `build-test` , aby czerwony wynik potoku nigdy Cię nie zaskoczył.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

Następnie uruchom offline’ową kontrolę projektu. Nie wymaga logowania: wartości zastępcze zastępują projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Polecenie kończy działanie z kodem 0, gdy co najmniej jedna kontrola zakończyła się powodzeniem i żadna nie zakończyła się niepowodzeniem, z kodem 1, gdy dowolna kontrola zakończyła się niepowodzeniem, oraz z kodem 2, gdy pominięto wszystkie kontrole. `azd env new` ustawia nowe środowisko jako domyślne, więc po zakończeniu usuń folder `.azure/offline` i uruchom `azd env select <your-environment>` , aby wrócić do własnego.

## Krok 2: Odtwórz testy dymne

`smoke-cases.json` ma taki sam format jak plik używany w przepływie pracy testów dymnych kursu. Każdy przypadek wysyła prompt do punktu końcowego Responses agenta i sprawdza odpowiedź:

| Asercja | Znaczenie |
| --- | --- |
| `status` | Kod stanu HTTP musi być zgodny. |
| `contains_any` | Musi pojawić się co najmniej jedno ze słów. |
| `contains_all` | Muszą pojawić się wszystkie słowa. |
| `contains_none` | Nie może pojawić się żadne z podanych słów. |

Dopasowanie nie uwzględnia wielkości liter, więc agent może inaczej sformułować odpowiedź. `save_response_id_as` oraz `use_previous_response_id` łączą dwie tury, tak jak robi to `threading-turn-2` sprawdzając, czy agent pamięta, co zostało powiedziane.

Ogranicz liczbę testów dymnych, aby były tanie. Potwierdzają, że agent działa i mieści się w zakresie swojej roli. Jakość ocenia ewaluacja.

Potok uruchamia te przypadki za pomocą akcji `JFolberth/ai-smoketest` . Możesz uruchomić ten sam skrypt runnera, przypięty do tego samego commitu, na swoim laptopie. Najpierw wdroż agenta i odczytaj utworzoną przez niego wersję:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Dane wyjściowe `show` zawierają identyfikatory, dlatego odczytaj tylko potrzebne pola: `name`, `version` oraz `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Zastąp `--agent-version 1` zgłoszoną wersją `show` . Pomiń flagę, aby przetestować wersję obsługiwaną przez punkt końcowy. Ustaw `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Po zakończeniu usuń `smoke-tests.py` . To pobrana kopia, a nie część lekcji.

## Krok 3: Umożliw GitHubowi logowanie do platformy Azure bez użycia sekretu

OpenID Connect (OIDC) umożliwia przepływowi pracy wymianę krótkotrwałego tokenu GitHub na token Azure. Nie przechowujesz żadnego hasła. Azure ufa **poświadczeniu federacyjnemu** , które określa, że tokeny z tego repozytorium i o tym podmiocie mogą działać jako ta aplikacja. Akcja `azure/login` wykonuje wymianę. `azd config set auth.useAzCliAuth true` następnie konfiguruje azd tak, aby ponownie używał tej sesji Azure CLI.

Tożsamość możesz utworzyć na dwa sposoby:

| | `azd pipeline config` | Ręcznie (za pomocą portalu lub `az`) |
| --- | --- | --- |
| Nakład pracy | Jedno interaktywne polecenie. | Więcej kroków. |
| Role | Domyślnie przyznaje role Contributor i User Access Administrator. `--principal-role` pozwala zmienić role. | Przyznajesz role wymienione w Learn: **Foundry User** i **Contributor** w projekcie Foundry. |
| Poświadczenia federacyjne | Tylko podmioty dla gałęzi i żądań ściągnięcia. | Jedno dla każdego używanego podmiotu, w tym środowisk. |
| Zmienne | Zapisuje zmienne repozytorium. | Ustawiasz je samodzielnie. |
| Najlepsze zastosowanie | Nauka w subskrypcji piaskownicy. | Współdzielone subskrypcje i subskrypcje produkcyjne. |

### Polecenie `azd pipeline config` wykonuje

`azd pipeline config` interaktywnie. Nie można go uruchomić z `--no-prompt`, nawet jeśli azd samodzielnie włącza w CI tryb bez monitów. Ponieważ zmienia ustawienia dzierżawy, w tej lekcji **nie** uruchomiono go. Poniższy opis pochodzi z pomocy polecenia i kodu źródłowego azd 1.40.2.

```bash
azd pipeline config
```

Polecenie:

1. Tworzy lub ponownie wykorzystuje (`--principal-id`, `--principal-name`)rejestrację aplikacji Microsoft Entra i podmiot usługi.
2. Przypisuje jej role. Domyślnie są to Contributor i User Access Administrator w ramach subskrypcji, czyli znacznie więcej, niż potrzebuje potok wdrożeniowy.
3. Dodaje poświadczenia federacyjne z wystawcą `https://token.actions.githubusercontent.com` i odbiorcą `api://AzureADTokenExchange`. Podmiotami są `repo:<owner>/<repo>:pull_request`, bieżąca gałąź oraz `main`.
4. Ustawia zmienne **repozytorium**, , a nie sekrety: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` oraz `AZURE_CLIENT_ID`. Te identyfikatory nie są poświadczeniami. Sekrety pochodzą wyłącznie z `pipeline.secrets` w `azure.yaml`.
5. Dodaje początkowy przepływ pracy `.github/workflows/azure-dev.yml` , jeśli repozytorium go nie zawiera. Nie ma przypiętej wersji i ma na najwyższym poziomie `id-token: write`, dlatego zamiast niego użyj szablonów z tej lekcji.

To **nie** tworzy poświadczeń federacyjnych dla środowisk GitHub. Jeśli używasz starszej wersji azd, a parametry Bicep lub Terraform zawierają cudzysłowy, ukośniki odwrotne lub znaki nowej linii, uruchom to ponownie po aktualizacji do azd 1.40.2, ponieważ w tej wersji zmieniono sposób przechowywania tych wartości (zobacz informacje o wydaniu w [Źródła](#sources)).

Nie używaj `--auth-type client-credentials` dla tego potoku. Tworzy on długotrwały sekret, którego właśnie pozwala uniknąć OIDC.

### Dodaj poświadczenia środowiska

Zadanie deklarujące `environment:` otrzymuje temat OIDC `repo:<owner>/<repo>:environment:<name>`. Każde z trzech środowisk w szablonach wymaga własnego poświadczenia federacyjnego:

| Zadanie | Środowisko | Temat |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Zapisz to jako `credential-production.json`, a następnie powtórz dla pozostałych dwóch, używając ich własnych nazw i tematów. Tego kroku nie wykonano na potrzeby lekcji:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Następnie przypisz tożsamości role, które Learn wymienia jako wymagane do wdrażania kodu: **Użytkownik Foundry** oraz **Współautor**, w docelowym projekcie Foundry. Ogranicz zakres przypisania do projektu, a nie do subskrypcji. Wdrożenia kontenerów wymagają dodatkowych ról Azure Container Registry. Użyj osobnego projektu Foundry, a najlepiej także osobnej tożsamości, na potrzeby środowiska produkcyjnego.

## Krok 4: Utwórz środowiska i zmienne

Utwórz środowiska w **Ustawieniach** > **Środowiskach**:

| Środowisko | Używane przez | Ochrona |
| --- | --- | --- |
| `evaluation` | Ocena na żywo żądania pull request | Wymagani recenzenci. Żądanie pull request z tego samego repozytorium może zmienić plik przepływu pracy, więc ta akceptacja zapobiega dostępowi nieprzejrzanego kodu do platformy Azure. |
| `staging` | Wdrażanie na środowisko testowe | Gałęzie wdrożeniowe: `main` tylko. |
| `production` | Promocja do środowiska produkcyjnego | Wymagani recenzenci (maksymalnie sześciu), **Zapobiegaj samoocenie**, gałęzie wdrożeniowe: `main` tylko. |

Ustawienie `environment:` zadania określa, których zmiennych i sekretów środowiska ono używa, a sekrety środowiska są dostępne dla zadania dopiero po zatwierdzeniu. Dlatego szablony odczytują wartości Foundry z każdego środowiska. Jedynym wyjątkiem jest `AGENT_EVAL_ENABLED`: `live-eval` zadania `if:` jest oceniane, zanim znane będzie jego środowisko, więc ta opcja musi być **repozytorium** zmienną.

Dodaj te zmienne do **każdego** środowiska, używając właściwych dla niego wartości. Użyj `gh variable set` lub strony ustawień:

| Nazwa | Wartość |
| --- | --- |
| `AZURE_CLIENT_ID` | Identyfikator aplikacji rejestracji aplikacji (klienta) . |
| `AZURE_TENANT_ID` | Identyfikator dzierżawy Entra. |
| `AZURE_SUBSCRIPTION_ID` | Subskrypcja zawierająca projekt Foundry. |
| `AZURE_LOCATION` | Region projektu, na przykład `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Identyfikator zasobu platformy Azure projektu, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Nazwa wdrożenia modelu w tym projekcie, na przykład `gpt-5.1`. |
| `VECTOR_STORE_ID` | Magazyn wektorów, którego przeszukuje agent z lekcji 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Następnie włącz ocenę na żywo. Jest ona wyłączona, dopóki nie ustawisz tej zmiennej repozytorium:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Sekrety czy zmienne?

| Wartość | Przechowuj jako | Dlaczego |
| --- | --- | --- |
| Identyfikatory klienta, dzierżawy i subskrypcji | Zmienna (lub sekret środowiska, jeśli Twoja organizacja woli takie rozwiązanie) | Identyfikują tożsamość. Nie są poświadczeniami: o tym, kto może się zalogować, decyduje temat poświadczenia federacyjnego. Szablony odczytują `secrets.X || vars.X`, więc oba rozwiązania są odpowiednie. |
| Punkt końcowy Foundry, identyfikator projektu, nazwa modelu | Zmienna | Konfiguracja. |
| Hasła, klucze, sekrety klienta | Nigdzie. | OIDC eliminuje ich potrzebę. Jeśli dodasz któryś z nich, przechowuj go jako sekret środowiska i nigdy go nie wyświetlaj. |

## Krok 5: Skopiuj szablony i dostosuj je

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Zmień te wartości przed wypchnięciem zmian:

| Miejsce | Co |
| --- | --- |
| `env:` na początku każdego pliku | `AGENT_DIR`, `SERVICE` (nazwę usługi w `azure.yaml`), `SMOKE_CASES`, a także przypięte wersje. |
| `paths:` filtrów | Filtry nie mogą odczytywać `env`, więc zmień też ścieżki wpisane na stałe. |
| `PASS_RATE`, `MAX_ROWS` | Próg bramki i limit rozmiaru zbioru danych w `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` oraz własny zbiór danych. |

Każda akcja w szablonach jest przypięta do pełnego SHA zatwierdzenia, a wersja znajduje się w końcowym komentarzu. Sprawdź samodzielnie każde przypięcie. Polecenie wyświetla zatwierdzenie wskazywane przez tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Dla `actions/checkout` przy `v7.0.1` wyświetla `3d3c42e5aac5ba805825da76410c181273ba90b1`, czyli wartość z szablonów.

## Jak działa przepływ pracy wdrażania

`deploy-hosted-agent.yml` uruchamia się po wypchnięciu zmian do `main` które zmieniają agenta, przypadki testów dymnych lub przepływ pracy, a także na żądanie. Zmienne najwyższego poziomu `permissions` są puste. Każde zadanie żąda tylko tego, czego potrzebuje, a uprawnienia `id-token: write`.

### Kompilacja i testy

`build-test` nie ma dostępu do platformy Azure. Instaluje zależności agenta, uruchamia jego testy jednostkowe (i kończy się niepowodzeniem, jeśli nie ma żadnych, ponieważ potok bez testów niczego nie weryfikuje), weryfikuje `smoke-cases.json` za pomocą `jq`, a następnie uruchamia `azd ai agent doctor --local-only` z wartościami zastępczymi.

### Wdrażanie na środowisko testowe

`deploy-staging` uruchamia się w środowisku `staging` , po jednym wdrożeniu naraz (`cancel-in-progress: false`, więc nowsze uruchomienie czeka, zamiast przerywać wdrożenie w połowie). Następnie loguje się za pomocą OIDC i:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` uruchamia się na nowym runnerze, więc przepływ pracy ustawia każdą wartość wymaganą przez `azure.yaml` agenta: dzierżawę, punkt końcowy i identyfikator projektu, wdrożenie modelu oraz magazyn wektorów. Przepływ pracy zapisuje dane wyjściowe `show` do pliku w `$RUNNER_TEMP` i wyświetla tylko wersję oraz stan. Stan musi mieć wartość `active`. Następnie przypadki testów dymnych są uruchamiane dokładnie dla tej wersji.

Przed wdrożeniem przepływ pracy upewnia się, że `azure.yaml` jest wymieniony w `.agentignore`agenta. Polecenie azd pakuje `azure.yaml` wraz z kodem, chyba że je wykluczysz, a zadanie produkcyjne edytuje `azure.yaml` w obszarze roboczym runnera. Bez wykluczenia zmiana routingu zmieniłaby pakiet i utworzyła nową wersję.

### Promocja do środowiska produkcyjnego

`promote-production` czeka na recenzenta. Recenzent może zatwierdzić zmiany wiele godzin po ich wypchnięciu, dlatego zadanie rozpoczyna się od zabezpieczenia: jeśli `main` ma nowsze zatwierdzenie niż to, na podstawie którego zbudowano tę wersję, zadanie się zatrzymuje. Zamiast tego zatwierdź nowsze uruchomienie. Następnie:

1. **Znajdź wersję obsługiwaną obecnie w środowisku produkcyjnym.** Nowy runner nie ma stanu azd agenta, więc zadanie pyta interfejs Foundry REST API, która wersja jest obsługiwana przez punkt końcowy. Odpowiedź 404 oznacza, że jest to pierwsze wydanie.
2. **Przypnij środowisko produkcyjne do tej wersji.** Punkt końcowy korzysta z najnowszej wersji, chyba że selektor wersji wskazuje inaczej, a `azd deploy` stosuje selektor w `azure.yaml`. Dlatego zadanie zapisuje regułę kierującą 100 procent ruchu do bieżącej wersji w `azure.yaml`, a następnie uruchamia `azd ai agent endpoint update "$SERVICE" --force --no-prompt` i sprawdza wynik za pomocą `azd ai agent endpoint show "$SERVICE" -o json`. Nie powstaje nowa wersja.
3. **Wdróż kandydata.** `azd deploy --no-prompt` tworzy nową wersję. Środowisko produkcyjne nadal obsługuje przypiętą wersję.
4. **Przetestuj kandydata testem dymnym** w sesji przypiętej do wersji. Przypięta sesja pozostaje przy kandydacie podczas działania obliczeń. Po przekroczeniu limitu czasu bezczynności (domyślnie 15 minut) wznawia działanie na wersji punktu końcowego.
5. **Promuj.** Zapisz regułę kierującą 100 procent ruchu do kandydata i ponownie uruchom `endpoint update` .
6. **Zweryfikuj.** Nowe żądanie bez sesji musi otrzymać odpowiedź z promowanej wersji. Odpowiedź podaje ją w `agent_reference.version`.
7. **Ponownie wykonaj test dymny tak, jak widzą to klienci**, bez określania wersji.
8. **Cofnij zmiany w razie niepowodzenia.** Jeśli jakikolwiek krok po promocji się nie powiedzie, zadanie ponownie przypina poprzednią wersję. Nigdy nie usuwa kandydata. Zobacz [rollback.md](rollback.md).

Istotne są trzy szczegóły, które zaobserwowano podczas powtórzenia tej lekcji:

- Selektor jest wpisany na stałe. azd nie rozwija `${VAR}` wewnątrz `agentEndpoint`, więc zadanie edytuje plik w obszarze roboczym runnera. Zmiana nigdy nie jest zatwierdzana.
- Selektor akceptuje jedną regułę z udziałem 100 procent. Podział na dwie reguły został odrzucony z błędem HTTP 400, dlatego szablony kierują cały ruch do jednej wersji.
- Pierwszego wydania nie można objąć bramką. Nie ma jeszcze wersji, którą można przypiąć, a domyślny selektor obsługuje najnowszą wersję. Nadal chronią je akceptacja i test dymny w środowisku testowym.

## Krok 6: Weryfikuj żądania pull request za pomocą ewaluacji

`evaluate-agent.yml` składa się z dwóch zadań.

**`offline-checks`** uruchamia się dla każdego żądania pull request, także z forków. Uruchamia testy agenta, weryfikuje przypadki testów dymnych, sprawdza, czy definicja ewaluacji zawiera jeden cel agenta i co najmniej jednego ewaluatora, a także kończy się niepowodzeniem, jeśli zbiór danych jest pusty, zawiera wiersz bez `query`lub ma więcej niż `MAX_ROWS` wierszy. Nie zużywa tokenów.

**`live-eval`** uruchamia się tylko wtedy, gdy spełnione są wszystkie warunki: zmienna repozytorium `AGENT_EVAL_ENABLED` ma wartość `true`, żądanie pull request pochodzi z tego samego repozytorium, nie jest wersją roboczą, a jego autorem nie jest Dependabot. Żądania pull request z forków i od Dependabot nie otrzymują sekretów ani tokenu OIDC, więc nigdy nie uruchamiają tego zadania. Zadanie:

1. Wdraża kod z żądania pull request jako **agenta tymczasowego** o nazwie `<agent>-pr<number>-<run id>`, nadając usłudze nową nazwę w kopii `azure.yaml`znajdującej się na runnerze. Każde żądanie pull request testuje własny kod i nigdy nie dotyka rzeczywistego agenta.
2. Wykonuje testy dymne agenta tymczasowego. Pięć niedrogich żądań potwierdza poprawność wdrożenia, zanim ewaluacja zużyje tokeny modelu oceniającego.
3. Rejestruje ewaluację pod nazwą unikatową dla danego uruchomienia, rozpoczyna ją i czeka:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Tworzy artefakt **dowodowy** za pomocą `evals/evidence.jq`, zapisuje tabelę podsumowującą w zadaniu i kończy weryfikację niepowodzeniem, jeśli bramka nie została zaliczona.
5. Zawsze, nawet w razie niepowodzenia lub anulowania, usuwa ewaluację i agenta tymczasowego:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Jak działa współczynnik zaliczeń

`--fail-on "pass-rate=0.8"` dzieli liczbę zaliczonych wierszy przez łączną liczbę wierszy. Wiersze zakończone niepowodzeniem, błędem lub pominięte obniżają wynik, więc jeden uszkodzony wiersz kosztuje tyle samo co jedna błędna odpowiedź.

Definicja w `evals/azure.eval.yaml` korzysta z wbudowanego `builtin.relevance` ewaluatora, który ocenia każdą odpowiedź w skali od 1 do 5. Wiersz zostaje zaliczony, gdy jego wynik osiąga próg ewaluatora, wynoszący 3, chyba że ustawisz `initializationParameters.threshold`. Powtórzenie potwierdziło, że próg przypisany do ewaluatora jest uwzględniany. Model oceniający pochodzi z `MODEL_DEPLOYMENT`, więc uruchomienie nie wymaga innego wdrożenia.

Dwa szczegóły pochłonęły czas podczas powtórzenia:

- **Przypisz odpowiedź do `{{sample.output_text}}`.** Domyślne mapowanie zwraca `sample.output_items`, co powoduje błędy w wierszach, w których agent wywołał hostowane narzędzie MCP. Wiersze zakończone błędem obniżają współczynnik zaliczeń.
- **Przy pierwszym uruchomieniu użyj nazwy ewaluacji, a nie jej identyfikatora.** `azd ai eval run start` wymaga `--eval <name>` oraz `--path`. Polecenie `create` na nowym runnerze zawsze tworzy nową grupę ewaluacji, dlatego każde uruchomienie otrzymuje własną nazwę i usuwa ją po zakończeniu.

### Kody wyjścia

Learn informuje, że polecenie zwraca kod 1 w przypadku naruszenia jakości i błędu operacyjnego. Podczas powtórzenia azd 1.40.2 z `azure.ai.evaluations` 1.0.0-beta.2 zwracało kod **2** w przypadku naruszenia jakości i kod **1** w przypadku błędu operacyjnego. Przepływ pracy traktuje każdy niezerowy kod wyjścia jako niepowodzenie, więc nie zależy od tej różnicy. Własne skrypty powinny działać tak samo.

### Co zawiera materiał dowodowy

Surowy eksport zawiera pełne odpowiedzi agenta, link do raportu i nazwę użytkownika, dlatego workflow nigdy go nie przesyła. `evals/evidence.jq` kopiuje tylko dozwoloną listę: ustawienia bramki, stan i liczbę uruchomień, użycie tokenów, a dla każdego wiersza zapytanie, wersję agenta, ewaluator, wynik, próg, etykietę i uzasadnienie oceniającego skrócone do 300 znaków. Uzasadnienie może cytować kilka słów z odpowiedzi, dlatego traktuj ten artefakt jako poufny. Jest przechowywany przez 14 dni. Surowe pliki są usuwane na etapie czyszczenia.

### Uruchom bramkę samodzielnie

Zanim zaufasz CI, uruchom bramkę dla wdrożonego agenta. `evals/azure.eval.yaml` cele `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Pobierz `<run-id>` z `run start` wyniku. Przekaż kod wyjścia bramki do `--arg gate_exit`. `export.json` zawiera pełne odpowiedzi i link do raportu, dlatego jest ignorowany przez git. Usuń go po zakończeniu. W PowerShell zamień `"$FOUNDRY_PROJECT_ENDPOINT"` na `$env:FOUNDRY_PROJECT_ENDPOINT` i użyj `cd lesson-13-agent-cicd\evals`.

### Alternatywy (Beta)

Learn opisuje również `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), który przyjmuje identyfikatory agentów jako `name:version`. Jest w wersji **Beta**, to ruchomy tag, a ta lekcja go nie uruchamiała. Jeśli zdecydujesz się go używać, przypnij go do sprawdzonego commita, tak jak każdą inną akcję w tym miejscu.

### Uwaga dotycząca Evals API

OpenAI Python SDK wyświetla informację, że Evals API platformy OpenAI jest przestarzałe i zostanie wyłączone 30 listopada 2026 r. Uruchomienia ewaluacji na potrzeby tej lekcji nadal zakończyły się powodzeniem 10 grudnia 2026 r., a strony Learn dotyczące `azd ai eval` i GitHub Action, sprawdzone tego dnia, nie wspominają o wycofaniu. Ta lekcja korzysta z `azd ai eval`, ścieżki opisanej w Learn dla potoków. Przed wykorzystaniem jej jako podstawy ponownie sprawdź strony Learn w [Źródła](#sources) i zwracaj uwagę na zmiany.

## Ochrona gałęzi

Chroń `main` w **Ustawieniach** > **Gałęzie** (lub zestawie reguł):

- Wymagaj żądania ściągnięcia przed scaleniem i wymagaj zatwierdzenia od właścicieli kodu. Dodaj wpis `CODEOWNERS` dla `.github/workflows/` , aby zmiany w workflow wymagały sprawdzenia przez osoby odpowiedzialne za potok.
- Wymagaj kontroli stanu **Kontrole offline** oraz **Oceń agenta z żądania ściągnięcia**.
- Wymagaj aktualności gałęzi przed scaleniem.
- Blokuj wymuszanie wypychania i usuwanie gałęzi.

Wymagane zadanie, które ma stan **pominięte** zgłasza stan `Success` i nie blokuje scalania. W ten sposób żądania ściągnięcia z forków, robocze żądania ściągnięcia i niezdefiniowany `AGENT_EVAL_ENABLED` przechodzą przez aktywną bramkę. W przypadku wkładu z forka sprawdź zmianę, a następnie wypchnij gałąź do swojego repozytorium, aby żądanie ściągnięcia pochodziło z tego samego repozytorium i uruchamiało bramkę. Brak `AGENT_EVAL_ENABLED` traktuj jako wyłączoną bramkę, a nie jako zaliczenie.

## Kontrola kosztów

| Mechanizm | Zastosowanie w szablonach |
| --- | --- |
| Filtry ścieżek | Oba workflow uruchamiają się tylko wtedy, gdy zmienia się agent, ewaluacja, testy dymne lub plik workflow. |
| Współbieżność | Ewaluacja anuluje starsze uruchomienie tego samego żądania ściągnięcia. Zadania wdrożeniowe są natomiast kolejkowane, więc wdrożenie nigdy nie zostaje przerwane w połowie. |
| Reguły pomijania | Robocze żądania ściągnięcia, żądania z forków i żądania Dependabot nigdy nie uruchamiają zadania aktywnego. |
| Przełącznik | Zadanie aktywne pozostaje wyłączone, dopóki `AGENT_EVAL_ENABLED` jest `true`. |
| Limit wierszy | `MAX_ROWS` (25) powoduje niepowodzenie zadania offline, zanim zostaną zużyte jakiekolwiek tokeny. |
| Małe zbiory danych | Ewaluacja pięciu wierszy zużyła około 10–12 tysięcy tokenów oceniającego i trwała od 50 do 75 sekund. |

Wywołania oceniającego zużywają tokeny z limitu na minutę wdrożenia, więc dwa równoczesne żądania ściągnięcia ewaluujące na małym wdrożeniu mogą otrzymać HTTP 429. Jeśli tak się stanie, użyj osobnego wdrożenia dla CI. Jeśli runner zakończy działanie przed etapem czyszczenia, tymczasowy agent i ewaluacja pozostaną. Od czasu do czasu usuwaj pozostałości: agenty mają nazwy `<agent>-pr<number>-<run id>`, ewaluacje `pr<number>-<run id>-<attempt>`. Usunięcie ewaluacji nie usuwa odczytanego przez nią zbioru danych: po ponownym wykonaniu poleceń z tej lekcji w projekcie pozostały zbiory danych o nazwach `eval-data-<timestamp>` zgodnych z `evals/dataset.jsonl` , więc je również należy usuwać (zobacz [Czyszczenie](#clean-up)). Nie uruchamiaj ponownie bramek żądań ściągnięcia według harmonogramu. Ciągła ewaluacja środowiska produkcyjnego jest opisana w [Lekcji 12](../lesson-12-production-monitoring/README.md).

## Wycofanie zmian

`rollback.md` to instrukcja operacyjna. W skrócie: wycofanie to zmiana routingu, a nie ponowne wdrożenie. Przypnij punkt końcowy do ostatniej poprawnej wersji za pomocą `azd ai agent endpoint update`, a następnie sprawdź, która wersja odpowiada. Nie usuwaj pochopnie wadliwej wersji. Learn wyraźnie stwierdza, że usunięcie nie jest wycofaniem zmian.

## Zabezpiecz potok

| Działanie | Dlaczego |
| --- | --- |
| Przypinaj każdą akcję do pełnego skrótu SHA commita, a wersję umieszczaj w komentarzu na końcu | Tagi się zmieniają. Naruszony tag uruchomi się w potoku z Twoimi uprawnieniami. |
| Pozwól Dependabotowi aktualizować przypięte wersje | Zobacz poniższy fragment. Aktualizuje on jednocześnie SHA i komentarz. |
| Włącz w repozytorium zasadę wymagającą pełnych skrótów SHA commitów dla akcji | Platforma odrzuci wtedy nieprzypiętą akcję zamiast polegać na przeglądzie. |
| `permissions: {}` na samej górze, a następnie dla każdego zadania | Zadanie nie otrzymuje niczego, o co nie poprosiło. `id-token: write` pojawia się tylko w zadaniach logujących się do Azure. |
| `persist-credentials: false` podczas pobierania repozytorium | Token zadania nie pozostaje w pobranym repozytorium. |
| Nigdy nie używaj `pull_request_target` z kodem z żądania ściągnięcia | Uruchamia się z sekretami. Te szablony używają `pull_request`. |
| Nigdy nie umieszczaj `${{ github.event.* }}` tekstu wewnątrz `run:` | Niezaufane tytuły i nazwy gałęzi mogą stać się kodem powłoki. Przekazuj je za pomocą `env:`. |
| Nie wyświetlaj `azd env get-values` ani surowego `azd ai agent show` wyniku | Zawierają identyfikatory i punkty końcowe. Wyświetl tylko dwa potrzebne pola. |
| Nie umieszczaj identyfikatorów w blokach `env:` kroków, których nie można ukryć | GitHub wyświetla wartości `env:` kroku na początku jego dziennika, dlatego szablony przekazują identyfikatory uruchomień przez pliki w `$RUNNER_TEMP`. |
| Przeglądaj zmiany w `.github/workflows/` za pośrednictwem właścicieli kodu | Żądanie ściągnięcia z tego samego repozytorium może zmienić workflow, który uzyskuje dostęp do Azure. Zatwierdzenie w środowisku `evaluation` stanowi drugi mechanizm kontroli. |

Dependabot odczytuje workflow tylko z `.github/workflows/`, dlatego najpierw skopiuj szablony. Zapisz to jako `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Rozwiązywanie problemów

| Objaw | Przyczyna | Rozwiązanie |
| --- | --- | --- |
| `azure/login` kończy się niepowodzeniem z komunikatem `AADSTS70021`, brak pasującego rekordu tożsamości federacyjnej | Podmiot OIDC zadania nie ma poświadczenia federacyjnego. Zadania z `environment:` używają podmiotu środowiska, a `azd pipeline config` nie tworzy ich. | Dodaj poświadczenie dla `repo:<owner>/<repo>:environment:<name>` ([kroku 3](#add-the-environment-credentials)). |
| `azure/login` nie może uzyskać tokenu identyfikacyjnego | Zadaniu brakuje uprawnienia `id-token: write`. | Dodaj to uprawnienie tylko do tego zadania. |
| `azd deploy` lub `azd ai agent delete` kończy się błędem autoryzacji (zwykle HTTP 403) | Tożsamości brakuje roli Foundry User lub Contributor w projekcie. | Przypisz obie role w zakresie projektu. |
| `azd ai agent show` kończy się niepowodzeniem w nowym środowisku azd | `show` odczytuje wartości, które `azd deploy` zapisuje w środowisku azd, a nowy runner jeszcze ich nie ma. | Uruchom `show` po `azd deploy` w tym samym zadaniu. `azd ai agent endpoint show` działa w nowym środowisku. |
| `azd ai agent doctor` (bez `--local-only`) kończy się niepowodzeniem przy **Aktywni agenci hostowani** | Agent nie został jeszcze wdrożony w tym projekcie. | Uruchom `azd deploy`. Potok używa wyłącznie `--local-only` przed wdrożeniem. |
| „Zatrzymaj, jeśli pojawił się nowszy commit” | Zatwierdzono lub ponownie uruchomiono starsze wykonanie. | Zatwierdź najnowsze wykonanie. Wycofanie zmian polega na ponownym przypięciu, a nie ponownym uruchomieniu ([rollback.md](rollback.md)). |
| Test dymny kończy się niepowodzeniem w kroku `contains_any` | Albo wystąpiła rzeczywista regresja, albo zmieniło się sformułowanie. | Przeczytaj odpowiedź w dzienniku zadania, uruchom ten sam przypadek na swoim komputerze ([krok 2](#step-2-replay-the-smoke-cases)), a następnie popraw instrukcje lub poszerz zestaw dopuszczalnych słów. |
| Ewaluacja ma `errored` wierszy | Domyślne mapowanie odpowiedzi nie obsługuje wierszy wywołań narzędzi. | Zmapuj `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` kończy się niepowodzeniem | Pierwsze uruchomienie wymaga nazwy ewaluacji i `--path`. | Przekaż nazwę, tak jak robi to workflow. |
| Krok bramki kończy działanie z kodem 2 | Naruszenie jakości (zobacz [Kody wyjścia](#exit-codes)). | Przeczytaj tabelę podsumowania zadania, a następnie popraw agenta lub próg. |
| `azd ai eval` ostrzega, że nie można odczytać stanu rozszerzenia | `delete` zostało uruchomione poza projektem azd. Ostrzeżenie jest nieszkodliwe. | Zignoruj je. Sprawdź, czy ewaluacja została usunięta. |
| Ewaluacja zwraca HTTP 429 | Wyczerpano limit przydziału wdrożenia oceniającego. | Poczekaj i uruchom ponownie, zwiększ limit albo użyj osobnego wdrożenia dla CI. |
| Błąd „No tests/test_*.py” | Agent nie ma testów jednostkowych. | Dodaj testy. Potok bez testów niczego nie kontroluje. |
| Pozostałe agenty o nazwach `<agent>-pr<number>-<run id>` | Nie uruchomiono etapu czyszczenia. | Usuń je w portalu Foundry. |

## Czyszczenie

Jeśli na potrzeby ćwiczeń utworzyłeś rzeczywisty potok, usuń utworzone zasoby:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Pierwsze polecenie usuwa agenta, którego `dev-onboarding` usługa w `azure.yaml` opisuje, wraz ze wszystkimi jego wersjami. Uruchom je w folderze agenta: azd wyszukuje nazwę usługi w `azure.yaml`, więc nazwa agenta różniąca się od nazwy usługi zostanie odrzucona. Dodaj `--version <number>` , aby usunąć pojedynczą wersję. `azd ai eval delete` usuwa ewaluację i jej uruchomienia, ale nie odczytany przez nią zbiór danych. Zbiory danych o nazwach `eval-data-<timestamp>` z wierszami pasującymi do Twojego `evals/dataset.jsonl` pozostają w projekcie, więc również je wyświetl i usuń. Polecenia dotyczące zbiorów danych pochodzą z osobnego rozszerzenia Beta, a `azure.ai.dataset` opisuje [Lekcja 9](../lesson-9-agent-optimizer/README.md#clean-up) pokazuje, jak je zainstalować, jakie są polecenia i dlaczego przed usuwaniem według prefiksu warto sprawdzić wiersze zbioru danych. Następnie usuń środowiska w **Ustawieniach** > **Środowiska** oraz zmienną `AGENT_EVAL_ENABLED` , a także usuń skopiowane workflow. Usunięcie rejestracji aplikacji usuwa jej poświadczenia federacyjne.

## Co zostało zweryfikowane

Sprawdzono 10 grudnia 2026 r. przy użyciu azd 1.40.2, `azure.ai.agents` 1.3.1 i `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Uruchomienie na żywo** w tymczasowym projekcie Microsoft Foundry, przez ręczne wykonanie poleceń uruchamianych przez workflow przy użyciu tożsamości dewelopera:

- Zastosowanie Lekcji 4 `azure.yaml` w folderze tymczasowym za pomocą `azd ai agent init --template`, a następnie `azd deploy --no-prompt`.
- Pięć testów dymnych (5 z 5 zaliczonych), zarówno przez skrypt runnera w [Kroku 2](#step-2-replay-the-smoke-cases) , jak i jako zwykłe żądanie w [`rollback.md`](rollback.md), w bash i PowerShell.
- Przypięcie punktu końcowego do wersji, wdrożenie nowej wersji, jej promowanie, sprawdzenie obsługiwanej wersji za pomocą `agent_reference.version`, wycofanie zmian i `azd ai agent delete --version`.
- Zmiana `.agentignore` : własny `.agentignore`, `azd package` Lekcji 4 umieszcza `azure.yaml` w pakiecie kodu. Po wykluczeniu `azure.yaml` zmiana selektora wersji i ponowne uruchomienie `azd deploy --no-prompt` nie utworzyły nowej wersji.
- Bramka ewaluacji: `create`, `run start`, `run show --wait --fail-on`, `run output export`, oraz `delete`, w tym filtr dowodów, próg dla każdego ewaluatora i kody wyjścia.
- Przepływ tworzący tymczasowego agenta dla każdego żądania ściągnięcia wraz z czyszczeniem.
- `azd ai agent doctor --local-only` (7 zaliczonych, 0 niezaliczonych, 8 pominiętych).

**Sprawdzone w trybie offline:** `tests/test_agent_cicd.py` parsuje oba przepływy pracy i sprawdza przypięte wersje, uprawnienia, wyzwalacze, testy dymne, pliki ewaluacji, filtr dowodów oraz polecenia i flagi w tym pliku README. `actionlint` Wersja 1.7.12 wraz z ShellCheck nie zgłosiła żadnych problemów w żadnym z szablonów.

**Nie uruchomiono:**

- Uruchomienie przepływu pracy hostowanego przez GitHub, więc nie przetestowano zatwierdzeń środowiska, logowania OIDC z poziomu runnera, zachowania współbieżności podczas oczekiwania zadania na zatwierdzenie ani przesyłania artefaktów.
- `azd pipeline config` i `az ad app federated-credential create`. Ich opisy pochodzą z tekstu pomocy i kodu źródłowego azd.
- Akcja `microsoft/ai-agent-evals` .
- Minimalny zestaw ról platformy Azure. Podczas odtworzenia użyto tożsamości dewelopera.
- Czy usunięcie agenta powoduje również usunięcie jego tożsamości agenta Entra.
- Oddzielne projekty stagingowe i produkcyjne. Podczas odtworzenia użyto jednego projektu dla obu etapów.

## Źródła

- [Konfigurowanie CI/i CD dla hostowanych agentów za pomocą interfejsu wiersza polecenia Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (wersja zapoznawcza)
- [Konfigurowanie CI/i CD dla hostowanego agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Jak uruchomić ewaluację w GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (wersja zapoznawcza)
- [Uruchamianie ewaluacji agentów za pomocą interfejsu wiersza polecenia azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (wersja zapoznawcza)
- [Omówienie rozszerzenia Microsoft Foundry evaluations](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promowanie hostowanych agentów do środowiska produkcyjnego za pomocą interfejsu wiersza polecenia Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Zarządzanie hostowanymi agentami](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Cykl życia tworzenia agentów w Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostowani agenci w usłudze Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Uwierzytelnianie w Azure z GitHub Actions za pomocą OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Poznaj obsługę CI//potoków CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Informacje o wydaniu azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informacje o wzmacnianiu zabezpieczeń za pomocą OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Zarządzanie środowiskami wdrożeniowymi](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Dokumentacja bezpiecznego użytkowania](https://docs.github.com/en/actions/reference/security/secure-use)
- [Aktualizowanie akcji za pomocą Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Używanie warunków do sterowania wykonywaniem zadań](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) oraz [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Następne kroki

- Monitoruj agenta po wydaniu: [Lekcja 12: monitorowanie produkcyjne](../lesson-12-production-monitoring/README.md).
- Ulepsz agenta na podstawie jego śladów przed kolejnym wydaniem: [Lekcja 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Uruchamiaj zaplanowane zadania dla agenta: [Lekcja 10: procedury](../lesson-10-routines/README.md).
- Zapewnij agentowi pamięć i umiejętności: [Lekcja 14: pamięć i umiejętności](../lesson-14-memory-and-skills/README.md).
- Ponownie przeanalizuj samo wdrożenie: [Lekcja 4](../lesson-4-agentdeployment/README.md) i [Lekcja 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->