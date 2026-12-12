# Lekcja 13: Wdrażanie agentów z CI/CD/CI/CD

W Lekcjach 4 i 5 wdrożono agenta Developer Onboarding ręcznie za pomocą `azd deploy`. To działa przy pierwszym wydaniu. Przy dziesiątym już nie: nikt nie pamięta, która wersja jest wdrożona, nikt nie uruchamia ponownie testów, a nieudana zmiana promptu trafia do użytkowników, zanim ktokolwiek ją przeczyta.

W tej lekcji dodasz do tego samego agenta potok. Każde żądanie ściągnięcia jest oceniane. Każde scalenie jest kompilowane, testowane, wdrażane w środowisku staging, sprawdzane testem dymnym, a następnie promowane do środowiska produkcyjnego dopiero po zatwierdzeniu przez człowieka. Otrzymasz dwa gotowe do skopiowania przepływy pracy GitHub Actions, plik testów dymnych, które możesz ponownie uruchomić na swoim laptopie, niewielką ewaluację i instrukcję wycofywania zmian.

> **Stan:** sprawdzone 10 grudnia 2026 r. Rozszerzenie `azd ai eval` poleceń (rozszerzenie `azure.ai.evaluations` 1.0.0-beta.2) oraz `microsoft/ai-agent-evals` GitHub Action są w wersji **Beta**, a części wskazówek Learn dotyczących CI/CD dla hostowanych agentów są oznaczone jako **(wersja zapoznawcza)**. Polecenia i dane wyjściowe mogą się zmieniać. Strony Learn wymieniono w sekcji [Źródła](#sources).

> **Co zostało zweryfikowane:** testy offline z `tests/test_agent_cicd.py` i `actionlint` sprawdzają oba szablony przepływów pracy. Polecenia uruchamiane przez przepływy pracy zostały ręcznie odtworzone w tymczasowym projekcie Microsoft Foundry przy użyciu azd 1.40.2 oraz `azure.ai.agents` 1.3.1. **Nie uruchomiono żadnego przepływu pracy hostowanego przez GitHub, a `azd pipeline config` nie zostało uruchomione.** Pełną listę znajdziesz w sekcji [Co zostało zweryfikowane](#what-is-validated).

## Cele nauki

Po tej lekcji będziesz umieć:

- Wyjaśnić, czym dostarczanie agenta różni się od dostarczania zwykłej aplikacji.
- Skonfigurować logowanie GitHub do Azure bez hasła (OIDC), i dokładnie wiedzieć, co `azd pipeline config` tworzy.
- Uzależnić akceptację żądań ściągnięcia od wskaźnika zaliczonych ewaluacji za pomocą `azd ai eval`.
- Wdrożyć agenta w środowisku staging, przeprowadzić test dymny i promować go do środowiska produkcyjnego po zatwierdzeniu, nie kierując ruchu do nieprzetestowanej wersji.
- Wycofać zmiany, kierując punkt końcowy na znaną, sprawdzoną wersję.
- Utrzymać niski koszt potoku, bezpieczeństwo żądań ściągnięcia z forków i zabezpieczenia przed atakami na łańcuch dostaw.

## Wymagania wstępne

| Potrzebujesz | Dlaczego |
| --- | --- |
| Hostowanego agenta z Lekcji 4, wdrożonego co najmniej raz | Potok wdraża `lesson-4-agentdeployment/hosted-agent`. |
| [Lekcja 3](../lesson-3-agent-evals/README.md) (ewaluacje) | Bramka wykorzystuje ideę ewaluatorów ocenianych przez model-as-a-judge. |
| Repozytorium GitHub, którym możesz zarządzać, z skonfigurowanymi środowiskami | Środowiska przechowują zatwierdzenia i zmienne dla poszczególnych etapów. W planie GitHub Free środowiska są dostępne tylko dla repozytoriów publicznych. |
| Azure Developer CLI (`azd`) w wersji 1.40.2 lub nowszej | Szablony przypinają wersję 1.40.2. |
| Rozszerzenie `azure.ai.agents` rozszerzenie (1.3.1) | Zainstaluj je za pomocą `azd extension install azure.ai.agents --version 1.3.1`. |
| Rozszerzenie `azure.ai.evaluations` rozszerzenie (**Beta**, 1.0.0-beta.2) | Zainstaluj je za pomocą `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Pakiet rozszerzenia go nie zawiera, więc zainstaluj je jawnie. `microsoft.foundry` Pakiet rozszerzenia go nie zawiera, więc zainstaluj je jawnie. |
| Python 3.13 | Testy agenta z Lekcji 4 działają w CI na Pythonie 3.13. |
| GitHub CLI (`gh`) | Ustawia zmienne i weryfikuje przypięte wersje akcji. |
| `jq` i `yq` (opcjonalne) | Odtwórz kroki przepływu pracy na swoim komputerze. Szablony korzystają z kopii dostępnych na hostowanych przez GitHub maszynach wykonawczych. |
| Uprawnienia do utworzenia rejestracji aplikacji Microsoft Entra i przypisania ról w projekcie Foundry | OIDC wymaga tożsamości dla potoku. Jeśli nie możesz jej utworzyć, poproś administratora. |

Szablony odczytują nazwę wdrożenia modelu ze zmiennej `MODEL_DEPLOYMENT` a kurs używa `gpt-5.1` do czatu, a także dla modelu-as-a-judge w ewaluacji. Modele są wycofywane zgodnie z opublikowanym harmonogramem, więc sprawdź [harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) zanim wybierzesz wdrożenie dla potoku, który będzie działał przez wiele miesięcy.

## Czym dostarczanie agenta różni się od dostarczania aplikacji

Potok agenta ma te same etapy co każdy inny: kompilacja, testowanie, wdrażanie i wydanie. Zmienia się to, co można zagwarantować na każdym etapie.

| Zagadnienie | Potok zwykłej aplikacji | Potok agenta |
| --- | --- | --- |
| Znaczenie pomyślnego testu | To samo wejście, to samo wyjście. Sprawdzasz równość. | Ten sam prompt za każdym razem otrzymuje inne sformułowanie odpowiedzi. **Przypadki testów dymnych** sprawdzają luźno dopasowane podciągi bez rozróżniania wielkości liter, aby potwierdzić, że agent działa i nie wychodzi poza zakres swojej roli. Ewaluacja **ewaluacja** ocenia jakość: model-as-a-judge ocenia odpowiedzi na podstawie zbioru danych, a bramka sprawdza odsetek zaliczonych przypadków, a nie to, czy „wszystko jest na zielono”. |
| Co zmienia się bez zmiany w repozytorium | Prawie nic: zależności są zablokowane. | Wersje wdrożenia modelu (są wycofywane, przydziały limitów się zmieniają), podobnie jak punkty końcowe narzędzi i zawartość magazynu wektorowego. To samo zatwierdzenie może zachowywać się inaczej w przyszłym tygodniu, dlatego uruchamiaj też kontrole zgodnie z harmonogramem ([Lekcja 12](../lesson-12-production-monitoring/README.md)). |
| Wdrożenie a wydanie | Wdrożenie jest wydaniem. | `azd deploy` tworzy nową, niezmienną wersję agenta **wersję**. Punkt końcowy agenta obsługuje najnowszą wersję, chyba że przypniesz konkretną. Wydanie polega na zmianie routingu, dlatego najpierw przypnij wersję produkcyjną. |
| Wycofywanie zmian | Ponowne wdrożenie poprzedniej kompilacji. | Skieruj punkt końcowy na starszą wersję. Wersje pozostają dostępne, dopóki ich nie usuniesz, a ich numery nigdy nie są ponownie używane. |
| Tożsamości | Jedna tożsamość wdrożeniowa. | Tożsamość potoku wykonuje wdrożenie. Tożsamość każdego agenta wywołuje modele i narzędzia w czasie działania. Przyznaj każdej z nich tylko wymagane role. |
| Środowiska | Często jedna aplikacja z kilkoma slotami. | Learn zaleca używanie osobnego projektu Foundry dla każdego środowiska. |
| Koszt uruchomienia testu | Minuty procesora. | Również tokeny modelu. Ewaluacja z pięcioma wierszami zużyła około 10–12 tysięcy tokenów modelu-as-a-judge, a jej odtworzenie w tej lekcji zajęło około minuty. |

## Co zawiera ta lekcja

| Ścieżka | Zawartość |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Wdrażanie do `main`: kompilacja i testy, wdrożenie w środowisku staging, test dymny, a następnie promowanie do środowiska produkcyjnego po zatwierdzeniu. |
| `workflows/evaluate-agent.yml` | Bramka żądania ściągnięcia: kontrole offline dla wszystkich, ewaluacja na żywo dla żądań ściągnięcia z tego samego repozytorium. |
| `smoke-cases.json` | Pięć przypadków testów dymnych do ponownego uruchomienia, w formacie używanym przez kursowy przepływ pracy testów dymnych. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Definicja ewaluacji i jej pięciowierszowy zbiór danych. |
| `evals/evidence.jq` | Tworzy artefakt z dowodami na podstawie listy dozwolonych plików, dzięki czemu odpowiedzi agenta nigdy nie opuszczają przebiegu. |
| `rollback.md` | Instrukcja wycofywania zmian. |

Przepływy pracy znajdują się w tym folderze, a nie w `.github/workflows/`, więc nigdy nie są uruchamiane w repozytorium kursu. Skopiuj je do własnego repozytorium, aby z nich korzystać ([krok 5](#step-5-copy-and-adapt-the-templates)).

## Przegląd potoku

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Bramka | Miejsce | Potok zostaje zatrzymany, gdy |
| --- | --- | --- |
| Testy jednostkowe | `build-test`, `offline-checks` | Dowolny test agenta kończy się niepowodzeniem albo agent nie ma testów. |
| `azd ai agent doctor --local-only` | `build-test` | Definicja projektu lub pliki pakietu są nieprawidłowe. Bez logowania do Azure. |
| Przypadki testów dymnych | `deploy-staging`, `promote-production` | Wdrożona wersja nie odpowiada albo wychodzi poza zakres swojej roli. |
| Wskaźnik zaliczonych ewaluacji | `live-eval` | Zaliczono mniej niż 80 procent wierszy. |
| Zatwierdzenie środowiska | `evaluation`, `production` | Wymagany recenzent nie zatwierdził wdrożenia. |
| Weryfikacja obsługiwanej wersji | `promote-production` | Punkt końcowy nie obsługuje właśnie promowanej wersji. |

## Krok 1: Uruchom kontrole na swoim komputerze

Uruchom to, co uruchamia zadanie `build-test` dzięki czemu czerwony status potoku nigdy cię nie zaskoczy.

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

Następnie uruchom offline'owe sprawdzenie projektu. Nie wymaga logowania: wartości zastępcze reprezentują projekt Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Polecenie kończy działanie kodem 0, gdy co najmniej jedna kontrola zakończyła się powodzeniem i żadna nie zakończyła się niepowodzeniem, kodem 1, gdy dowolna kontrola zakończyła się niepowodzeniem, a kodem 2, gdy pominięto wszystkie kontrole. `azd env new` ustawia nowe środowisko jako domyślne, więc po zakończeniu usuń folder `.azure/offline` i uruchom `azd env select <your-environment>` aby wrócić do własnego środowiska.

## Krok 2: Odtwórz przypadki testów dymnych

`smoke-cases.json` ma taki sam format jak plik używany przez kursowy przepływ pracy testów dymnych. Każdy przypadek wysyła prompt do punktu końcowego Responses agenta i sprawdza odpowiedź:

| Sprawdzenie | Znaczenie |
| --- | --- |
| `status` | Kod stanu HTTP musi być zgodny. |
| `contains_any` | Musi pojawić się co najmniej jedno z podanych słów. |
| `contains_all` | Muszą pojawić się wszystkie podane słowa. |
| `contains_none` | Nie może pojawić się żadne z podanych słów. |

Dopasowanie nie uwzględnia wielkości liter, więc agent może przeformułować odpowiedź. `save_response_id_as` oraz `use_previous_response_id` łączą dwie tury, co pozwala `threading-turn-2` sprawdzić, czy agent pamięta, co mu powiedziano.

Ogranicz liczbę testów dymnych, aby były tanie. Potwierdzają, że agent działa i nie wychodzi poza zakres swojej roli. Jakość ocenia ewaluacja.

Potok uruchamia te przypadki za pomocą akcji `JFolberth/ai-smoketest` . Możesz uruchomić ten sam skrypt wykonawczy, przypięty do tego samego zatwierdzenia, na swoim laptopie. Najpierw wdroż agenta i odczytaj utworzoną przez niego wersję:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Dane wyjściowe `show` zawierają identyfikatory, więc odczytaj tylko potrzebne pola: `name`, `version` i `status`.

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

Zastąp `--agent-version 1` zgłoszoną wersją `show` zgłoszoną wersją. Pomiń flagę, aby przetestować wersję obsługiwaną przez punkt końcowy. Ustaw `FOUNDRY_PROJECT_ENDPOINT` na `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Usuń `smoke-tests.py` po zakończeniu. To pobrana kopia, a nie część lekcji.

## Krok 3: Pozwól GitHub zalogować się do Azure bez tajnego klucza

OpenID Connect (OIDC) pozwala przepływowi pracy wymienić krótkotrwały token GitHub na token Azure. Nie przechowujesz hasła. Azure ufa **poświadczeniu federacyjnemu** określającemu, że tokeny z tego repozytorium, z tym podmiotem, mogą działać jako ta aplikacja. Akcja `azure/login` wykonuje wymianę. `azd config set auth.useAzCliAuth true` następnie sprawia, że azd ponownie używa tej sesji Azure CLI.

Tożsamość można utworzyć na dwa sposoby:

| | `azd pipeline config` | Ręcznie (portal lub `az`) |
| --- | --- | --- |
| Nakład pracy | Jedno interaktywne polecenie. | Więcej kroków. |
| Role | Domyślnie przyznaje role Contributor i User Access Administrator. `--principal-role` zmienia role. | Przyznajesz role wymienione w Learn: **Foundry User** i **Contributor** w projekcie Foundry. |
| Poświadczenia federacyjne | Tylko podmioty gałęzi i żądania ściągnięcia. | Po jednym dla każdego używanego podmiotu, w tym dla środowisk. |
| Zmienne | Zapisuje zmienne repozytorium. | Zapisujesz je samodzielnie. |
| Najlepsze zastosowanie | Nauka w subskrypcji piaskownicy. | Subskrypcje współdzielone i produkcyjne. |

### Polecenie `azd pipeline config` wykonuje

`azd pipeline config` działania interaktywne. Nie można go uruchomić z `--no-prompt`, nawet gdy azd samodzielnie włącza tryb bez monitów w CI. Ponieważ zmienia ustawienia dzierżawy, w tej lekcji **nie** uruchomiono go. Poniższy opis pochodzi z pomocy polecenia i kodu źródłowego azd 1.40.2.

```bash
azd pipeline config
```

Polecenie:

1. Tworzy lub ponownie wykorzystuje (`--principal-id`, `--principal-name`)rejestrację aplikacji Microsoft Entra i podmiot usługi.
2. Przypisuje jej role. Domyślnie są to Contributor i User Access Administrator w ramach subskrypcji, czyli znacznie więcej, niż potrzebuje potok wdrożeniowy.
3. Dodaje poświadczenia federacyjne z wystawcą `https://token.actions.githubusercontent.com` i odbiorcą `api://AzureADTokenExchange`. Podmiotami są `repo:<owner>/<repo>:pull_request`, bieżąca gałąź oraz `main`.
4. Ustawia zmienne **repozytorium**, a nie sekrety: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` i `AZURE_CLIENT_ID`. Te identyfikatory nie są poświadczeniami. Sekrety pochodzą wyłącznie z `pipeline.secrets` w `azure.yaml`.
5. Dodaje początkowy przepływ pracy `.github/workflows/azure-dev.yml` jeśli repozytorium nie zawiera żadnego. Nie ma przypiętej wersji i ma `id-token: write`na najwyższym poziomie, więc zamiast niego użyj szablonów z tej lekcji.

To **nie** tworzy poświadczeń federacyjnych dla środowisk GitHub. Jeśli korzystasz ze starszej wersji azd, a parametry Bicep lub Terraform zawierają cudzysłowy, ukośniki odwrotne lub znaki nowej linii, uruchom ponownie po aktualizacji do azd 1.40.2, ponieważ w tej wersji zmieniono sposób przechowywania tych wartości (zobacz informacje o wydaniu w [Źródła](#sources)).

Nie używaj `--auth-type client-credentials` w tym potoku. Tworzy on długotrwały sekret, czyli dokładnie to, czego pozwala uniknąć OIDC.

### Dodawanie poświadczeń środowiska

Zadanie deklarujące `environment:` otrzymuje temat OIDC `repo:<owner>/<repo>:environment:<name>`. Każde z trzech środowisk w szablonach wymaga własnego poświadczenia federacyjnego:

| Zadanie | Środowisko | Temat |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Zapisz to jako `credential-production.json`, a następnie powtórz dla pozostałych dwóch, podając ich własne nazwy i tematy. Tego kroku nie wykonano na potrzeby lekcji:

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

Następnie przypisz tożsamości role wymienione przez Learn na potrzeby wdrażania kodu: **Użytkownik Foundry** oraz **Współautor**, w docelowym projekcie Foundry. Przypisz rolę do projektu, a nie do subskrypcji. Wdrożenia kontenerów wymagają dodatkowych ról usługi Azure Container Registry. Na potrzeby produkcji użyj osobnego projektu Foundry, a najlepiej także osobnej tożsamości.

## Krok 4: Tworzenie środowisk i zmiennych

Utwórz środowiska w sekcji **Ustawienia** > **Środowiska**:

| Środowisko | Używane przez | Ochrona |
| --- | --- | --- |
| `evaluation` | Ocena na żywo żądania ściągnięcia | Wymagani recenzenci. Żądanie ściągnięcia z tego samego repozytorium może edytować plik workflow, więc ta akceptacja jest zabezpieczeniem, które nie dopuszcza niezweryfikowanego kodu do Azure. |
| `staging` | Wdrażanie na środowisko testowe | Gałęzie wdrożeniowe: `main` tylko. |
| `production` | Promowanie do środowiska produkcyjnego | Wymagani recenzenci (maksymalnie sześciu), **Zapobiegaj samodzielnej weryfikacji**, gałęzie wdrożeniowe: `main` tylko. |

Ustawienie `environment:` określa, których zmiennych i sekretów środowiska używa zadanie, a sekrety środowiska są dostępne dla zadania dopiero po uzyskaniu wymaganych akceptacji. Dlatego szablony odczytują wartości Foundry z poszczególnych środowisk. Jedynym wyjątkiem jest `AGENT_EVAL_ENABLED`: ustawienie `live-eval` zadania `if:` jest oceniane, zanim znane będzie jego środowisko, dlatego ten przełącznik musi być **zmienną** repozytorium.

Dodaj te zmienne do **każdego** środowiska, używając jego własnych wartości. Skorzystaj z `gh variable set` lub strony ustawień:

| Nazwa | Wartość |
| --- | --- |
| `AZURE_CLIENT_ID` | aplikacji rejestracji aplikacji (klienta) . |
| `AZURE_TENANT_ID` | Identyfikator dzierżawy Entra. |
| `AZURE_SUBSCRIPTION_ID` | Subskrypcja zawierająca projekt Foundry. |
| `AZURE_LOCATION` | Region projektu, na przykład `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Identyfikator zasobu platformy Azure projektu, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Nazwa wdrożenia modelu w tym projekcie, na przykład `gpt-5.1`. |
| `VECTOR_STORE_ID` | Magazyn wektorów, w którym agent z lekcji 4 wyszukuje dane. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Następnie włącz ocenę na żywo. Jest wyłączona, dopóki nie ustawisz tej zmiennej repozytorium:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Sekrety czy zmienne?

| Wartość | Przechowuj jako | Dlaczego |
| --- | --- | --- |
| Identyfikatory klienta, dzierżawy i subskrypcji | Zmienna (lub sekret środowiska, jeśli tak woli Twoja organizacja) | Identyfikują tożsamość. Nie są poświadczeniami: o tym, kto może się zalogować, decyduje temat poświadczenia federacyjnego. Szablony odczytują `secrets.X || vars.X`, więc obie opcje są odpowiednie. |
| Punkt końcowy Foundry, identyfikator projektu, nazwa modelu | Zmienna | Konfiguracja. |
| Hasła, klucze, sekrety klienta | Nigdzie. | OIDC eliminuje ich potrzebę. Jeśli dodasz któryś z nich, przechowuj go jako sekret środowiska i nigdy go nie wyświetlaj. |

## Krok 5: Kopiowanie i dostosowywanie szablonów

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

| Gdzie | Co |
| --- | --- |
| `env:` na początku każdego pliku | `AGENT_DIR`, `SERVICE` (nazwę usługi w `azure.yaml`), `SMOKE_CASES`oraz przypięte wersje. |
| `paths:` filtrują | Filtry nie mogą odczytać `env`, więc zmień również dosłowne ścieżki. |
| `PASS_RATE`, `MAX_ROWS` | Próg bramki i limit rozmiaru zestawu danych w `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` oraz własny zestaw danych. |

Każda akcja w szablonach jest przypięta do pełnego skrótu SHA zatwierdzenia, a jej wersję podano w komentarzu na końcu. Sprawdź samodzielnie każde przypięcie. Polecenie wyświetla zatwierdzenie, na które wskazuje tag:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Dla `actions/checkout` w `v7.0.1` wyświetla `3d3c42e5aac5ba805825da76410c181273ba90b1`, czyli wartość używaną w szablonach.

## Jak działa workflow wdrażania

`deploy-hosted-agent.yml` jest uruchamiany po wypchnięciu zmian do `main` które zmieniają agenta, przypadki testów dymnych lub workflow, a także na żądanie. Jego uprawnienia najwyższego poziomu `permissions` są puste. Każde zadanie żąda tylko tego, czego potrzebuje, a jedynie dwa zadania wdrażające otrzymują `id-token: write`.

### Kompilowanie i testowanie

`build-test` nie ma dostępu do Azure. Instaluje zależności agenta i uruchamia jego testy jednostkowe (oraz kończy się niepowodzeniem, gdy ich brakuje, ponieważ potok bez testów niczego nie blokuje), weryfikuje `smoke-cases.json` za pomocą `jq`, a następnie uruchamia `azd ai agent doctor --local-only` z wartościami zastępczymi.

### Wdrażanie na środowisko testowe

`deploy-staging` jest uruchamiane w `staging` środowisku, pojedynczo (`cancel-in-progress: false`, więc nowsze uruchomienie czeka, zamiast przerywać wdrożenie w połowie). Loguje się za pomocą OIDC, a następnie:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` jest uruchamiane na nowym runnerze, więc workflow ustawia wszystkie wartości wymagane przez `azure.yaml` agenta: dzierżawcę, punkt końcowy i identyfikator projektu, wdrożenie modelu oraz magazyn wektorów. Workflow zapisuje wynik `show` do pliku w `$RUNNER_TEMP` i wyświetla tylko wersję oraz stan. Stan musi mieć wartość `active`. Następnie przypadki testów dymnych są uruchamiane dokładnie dla tej wersji.

Przed wdrożeniem workflow sprawdza, czy `azure.yaml` znajduje się na liście w `.agentignore`. azd pakuje `azure.yaml` kod razem z nim, chyba że go wykluczysz, a zadanie produkcyjne edytuje `azure.yaml` w obszarze roboczym runnera. Bez tego wykluczenia zmiana routingu zmieniłaby pakiet i utworzyła nową wersję.

### Promowanie do środowiska produkcyjnego

`promote-production` czeka na weryfikację recenzenta. Recenzent może zaakceptować zmianę wiele godzin po wypchnięciu, dlatego zadanie rozpoczyna się od zabezpieczenia: jeśli `main` ma nowsze zatwierdzenie niż to użyte do kompilacji w tym uruchomieniu, zadanie zostaje zatrzymane. Zamiast tego zaakceptuj nowsze uruchomienie. Następnie:

1. **Znajdź wersję aktualnie obsługiwaną przez środowisko produkcyjne.** Nowy runner nie ma stanu azd agenta, więc zadanie pyta interfejs API REST Foundry, którą wersję obsługuje punkt końcowy. Odpowiedź 404 oznacza, że jest to pierwsze wydanie.
2. **Przypnij środowisko produkcyjne do tej wersji.** Punkt końcowy używa najnowszej wersji, chyba że selektor wersji wskazuje inaczej, a `azd deploy` stosuje selektor w pliku `azure.yaml`. Dlatego zadanie zapisuje regułę 100-procentowego udziału dla bieżącej wersji w pliku `azure.yaml`, a następnie uruchamia `azd ai agent endpoint update "$SERVICE" --force --no-prompt` i sprawdza wynik za pomocą `azd ai agent endpoint show "$SERVICE" -o json`. Nie jest tworzona nowa wersja.
3. **Wdróż wersję kandydującą.** `azd deploy --no-prompt` tworzy nową wersję. Środowisko produkcyjne nadal obsługuje przypiętą wersję.
4. **Przetestuj wersję kandydującą** w sesji przypiętej do wersji. Przypięta sesja pozostaje przy wersji kandydującej, gdy jej zasoby obliczeniowe są aktywne. Po upływie limitu bezczynności (domyślnie 15 minut) wznawia działanie na wersji punktu końcowego.
5. **Promuj.** Zapisz regułę 100-procentowego udziału dla wersji kandydującej i ponownie uruchom `endpoint update` .
6. **Zweryfikuj.** Nowe żądanie bez sesji musi zostać obsłużone przez promowaną wersję. Odpowiedź podaje ją w `agent_reference.version`.
7. **Ponownie przeprowadź test dymny tak, jak widzą to klienci**, bez określania wersji.
8. **Cofnij zmiany w razie niepowodzenia.** Jeśli dowolny krok po promowaniu zakończy się niepowodzeniem, zadanie ponownie przypina poprzednią wersję. Nigdy nie usuwa wersji kandydującej. Zobacz [rollback.md](rollback.md).

Istotne są trzy szczegóły, z których każdy zaobserwowano podczas odtworzenia na potrzeby tej lekcji:

- Selektor jest wartością dosłowną. azd nie rozwija `${VAR}` wewnątrz `agentEndpoint`, więc zadanie edytuje plik w obszarze roboczym runnera. Ta zmiana nigdy nie jest zatwierdzana.
- Selektor akceptuje jedną regułę z udziałem 100%. Podział na dwie reguły został odrzucony z błędem HTTP 400, dlatego szablony kierują cały ruch do jednej wersji.
- Pierwszego wydania nie można objąć bramką. Nie ma jeszcze wersji, którą można przypiąć, a domyślny selektor obsługuje najnowszą wersję. Nadal chronią je akceptacja i test dymny na środowisku testowym.

## Krok 6: Blokowanie żądań ściągnięcia na podstawie oceny

`evaluate-agent.yml` ma dwa zadania.

**`offline-checks`** jest uruchamiane dla każdego żądania ściągnięcia, także z forków. Uruchamia testy agenta, weryfikuje przypadki testów dymnych, sprawdza, czy definicja oceny zawiera jeden cel agenta i co najmniej jednego ewaluatora, a także kończy się niepowodzeniem, jeśli zestaw danych jest pusty, zawiera wiersz bez `query`lub ma więcej niż `MAX_ROWS` wierszy. Nie zużywa tokenów.

**`live-eval`** jest uruchamiane tylko wtedy, gdy spełnione są wszystkie poniższe warunki: zmienna repozytorium `AGENT_EVAL_ENABLED` ma wartość `true`, żądanie ściągnięcia pochodzi z tego samego repozytorium, nie jest wersją roboczą, a jego autorem nie jest Dependabot. Żądania ściągnięcia z forków i od Dependabota nie otrzymują sekretów ani tokena OIDC, więc nigdy nie uruchamiają tego zadania. Zadanie:

1. Wdraża kod z żądania ściągnięcia jako **tymczasowego agenta** o nazwie `<agent>-pr<number>-<run id>`, nadając usłudze nową nazwę w kopii pliku `azure.yaml`znajdującej się u runnera. Każde żądanie ściągnięcia testuje własny kod i nigdy nie ingeruje w rzeczywistego agenta.
2. Przeprowadza testy dymne tymczasowego agenta. Pięć niedrogich żądań potwierdza, że wdrożenie działa, zanim ocena zacznie zużywać tokeny sędziego.
3. Rejestruje ocenę pod nazwą unikatową dla danego uruchomienia, rozpoczyna ją i czeka na wynik:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Tworzy artefakt **dowodowy** za pomocą `evals/evidence.jq`, zapisuje tabelę podsumowującą w zadaniu i oznacza kontrolę jako nieudaną, jeśli bramka nie została spełniona.
5. Zawsze, nawet w razie niepowodzenia lub anulowania, usuwa ocenę i tymczasowego agenta:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Jak działa wskaźnik zaliczeń

`--fail-on "pass-rate=0.8"` dzieli liczbę zaliczonych wierszy przez łączną liczbę wierszy. Wiersze niezaliczone, zakończone błędem i pominięte obniżają wynik uruchomienia, więc jeden wadliwy wiersz kosztuje tyle samo co jedna błędna odpowiedź.

Definicja w `evals/azure.eval.yaml` korzysta z wbudowanego `builtin.relevance` ewaluatora, który ocenia każdą odpowiedź w skali od 1 do 5. Wiersz zostaje zaliczony, jeśli jego ocena osiąga próg ewaluatora, wynoszący 3, chyba że ustawisz `initializationParameters.threshold`. Odtworzenie potwierdziło, że próg dla danego ewaluatora jest respektowany. Model sędziego pochodzi z `MODEL_DEPLOYMENT`, więc uruchomienie nie wymaga innego wdrożenia.

Podczas odtwarzania dwa szczegóły kosztowały czas:

- **Przypisz odpowiedź do `{{sample.output_text}}`.** Domyślne mapowanie przekazuje `sample.output_items`, co powoduje błędy w wierszach, w których agent wywołał hostowane narzędzie MCP. Wiersze zakończone błędem obniżają wskaźnik zaliczeń.
- **Przy pierwszym uruchomieniu użyj nazwy oceny, a nie jej identyfikatora.** `azd ai eval run start` wymaga `--eval <name>` i `--path`. Polecenie `create` zawsze tworzy nową grupę ocen, dlatego każde uruchomienie otrzymuje własną nazwę i usuwa utworzoną grupę.

### Kody zakończenia

Learn podaje, że polecenie kończy działanie kodem 1 w przypadku naruszenia wymagań jakościowych i błędu operacyjnego. Podczas odtwarzania azd 1.40.2 z `azure.ai.evaluations` 1.0.0-beta.2 zwróciło kod **2** w przypadku naruszenia wymagań jakościowych i kod **1** w przypadku błędu operacyjnego. Workflow traktuje każdy niezerowy kod zakończenia jako błąd, więc nie zależy od tej różnicy. Własne skrypty powinny działać tak samo.

### Co zawierają dowody

Surowy eksport zawiera pełne odpowiedzi agenta, link do raportu i nazwę użytkownika, więc workflow nigdy go nie przesyła. `evals/evidence.jq` kopiuje tylko elementy z listy dozwolonych: ustawienia bramki, stan i liczbę uruchomień, użycie tokenów, a dla każdego wiersza zapytanie, wersję agenta, ewaluator, wynik, próg, etykietę i uzasadnienie sędziego skrócone do 300 znaków. Uzasadnienie może cytować kilka słów z odpowiedzi, dlatego traktuj artefakt jako poufny. Jest przechowywany przez 14 dni. Surowe pliki są usuwane podczas czyszczenia.

### Samodzielne uruchamianie bramki

Zanim zaufasz CI, uruchom bramkę dla wdrożonego agenta `evals/azure.eval.yaml` docelowego `dev-onboarding`.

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

Pobierz `<run-id>` z wyniku `run start` i przekaż kod wyjścia bramki do `--arg gate_exit`. `export.json` zawiera pełne odpowiedzi i link do raportu, dlatego jest ignorowany przez Git. Usuń go po zakończeniu. W PowerShell zamień `"$FOUNDRY_PROJECT_ENDPOINT"` na `$env:FOUNDRY_PROJECT_ENDPOINT` i użyj `cd lesson-13-agent-cicd\evals`.

### Alternatywy (Beta)

Learn opisuje również `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), która przyjmuje identyfikatory agentów jako `name:version`. Jest w wersji **Beta**, jej tag jest zmienny, a ten poradnik nie uruchamiał tej akcji. Jeśli zdecydujesz się jej użyć, przypnij ją do sprawdzonego commita, tak jak każdą inną akcję tutaj.

### Uwaga dotycząca Evals API

Pakiet SDK OpenAI dla Pythona wyświetla informację, że Evals API platformy OpenAI jest przestarzałe i zostanie wyłączone 30 listopada 2026 r. Uruchomienia ewaluacji w tym poradniku nadal zakończyły się powodzeniem 10 grudnia 2026 r., a strony Learn dotyczące `azd ai eval` i GitHub Action, sprawdzone tego dnia, nie wspominają o wycofaniu. Ten poradnik używa `azd ai eval`, czyli ścieżki opisanej przez Learn dla potoków. Przed rozpoczęciem pracy na tej podstawie ponownie sprawdź strony Learn w [Źródła](#sources) i wypatruj zmian.

## Ochrona gałęzi

Chroń `main` w sekcji **Ustawienia** > **Gałęzie** (lub w zestawie reguł):

- Wymagaj pull requesta przed scaleniem i zatwierdzenia od właścicieli kodu. Dodaj wpis `CODEOWNERS` dla `.github/workflows/` , aby zmiany w workflow wymagały weryfikacji osób odpowiedzialnych za potok.
- Wymagaj kontroli stanu **Kontrole offline** i **Ewaluacja agenta w pull requeście**.
- Wymagaj aktualności gałęzi przed scaleniem.
- Blokuj wymuszane wypchnięcia i usuwanie.

Wymagane zadanie, które jest **pominięte** zgłasza stan `Success` i nie blokuje scalania. Dlatego pull requesty z forków, robocze pull requesty i niezdefiniowane `AGENT_EVAL_ENABLED` przechodzą przez bramkę na żywo. W przypadku wkładów z forków sprawdź zmianę, a następnie wypchnij gałąź do swojego repozytorium, aby pull request pochodził z tego samego repozytorium i uruchomił bramkę. Brak `AGENT_EVAL_ENABLED` traktuj jako wyłączoną bramkę, a nie zaliczoną.

## Kontrola kosztów

| Mechanizm | Sposób użycia w szablonach |
| --- | --- |
| Filtry ścieżek | Oba workflow uruchamiają się tylko wtedy, gdy zmienia się agent, ewaluacja, przypadki testów dymnych lub plik workflow. |
| Współbieżność | Ewaluacja anuluje starsze uruchomienie tego samego pull requesta. Zadania wdrożeniowe są natomiast kolejkowane, więc wdrożenie nigdy nie zostaje przerwane w połowie. |
| Reguły pomijania | Robocze pull requesty, pull requesty z forków i pull requesty Dependabot nigdy nie uruchamiają zadania na żywo. |
| Przełącznik | Zadanie na żywo pozostaje wyłączone, dopóki `AGENT_EVAL_ENABLED` nie jest ustawione `true`. |
| Limit wierszy | `MAX_ROWS` (25) powoduje niepowodzenie zadania offline, zanim zostaną zużyte jakiekolwiek tokeny. |
| Małe zbiory danych | Ewaluacja pięciu wierszy zużyła około 10–12 tysięcy tokenów sędziego i trwała od 50 do 75 sekund. |

Wywołania sędziego wliczają się do limitu tokenów na minutę wdrożenia, więc dwa równoczesne pull requesty poddające ewaluacji mogą wywołać HTTP 429 w przypadku małego wdrożenia. Jeśli tak się stanie, użyj osobnego wdrożenia na potrzeby CI. Jeśli runner zakończy działanie przed etapem czyszczenia, tymczasowy agent i ewaluacja pozostaną. Od czasu do czasu usuwaj pozostałości: agenty mają nazwy `<agent>-pr<number>-<run id>`, ewaluacje `pr<number>-<run id>-<attempt>`. Usunięcie ewaluacji nie usuwa odczytanego przez nią zbioru danych: po ponownym wykonaniu poleceń z tego poradnika w projekcie nadal znajdowały się zbiory danych o nazwach `eval-data-<timestamp>` pasujących do `evals/dataset.jsonl` , więc je również usuń (zobacz [Czyszczenie](#clean-up)). Nie uruchamiaj ponownie bramek pull requestów według harmonogramu. Ciągła ewaluacja środowiska produkcyjnego jest opisana w [Lekcji 12](../lesson-12-production-monitoring/README.md).

## Wycofanie zmian

`rollback.md` to instrukcja postępowania. W skrócie: wycofanie zmian polega na zmianie routingu, a nie na ponownym wdrożeniu. Przypnij endpoint do ostatniej poprawnej wersji za pomocą `azd ai agent endpoint update`, a następnie sprawdź, która wersja odpowiada. Nie usuwaj pochopnie wadliwej wersji. Learn wyraźnie zaznacza, że usunięcie nie jest wycofaniem zmian.

## Zabezpiecz potok

| Praktyka | Dlaczego |
| --- | --- |
| Przypinaj każdą akcję do pełnego SHA commita, podając wersję w komentarzu na końcu | Tagi się zmieniają. Przejęty tag uruchamia się w potoku z twoimi uprawnieniami. |
| Pozwól Dependabotowi aktualizować przypięte wersje | Zobacz poniższy fragment. Aktualizuje on jednocześnie SHA i komentarz. |
| Włącz w repozytorium zasadę wymagającą pełnych SHA commitów dla akcji | Platforma odrzuci wtedy nieprzypiętą akcję zamiast polegać na weryfikacji. |
| `permissions: {}` na górze, a następnie osobno dla każdego zadania | Zadanie nie otrzymuje żadnych uprawnień, o które nie poprosiło. `id-token: write` pojawia się tylko w zadaniach logujących się do Azure. |
| `persist-credentials: false` podczas checkoutu | Token zadania nie pozostaje w pobranym repozytorium. |
| Nigdy nie używaj `pull_request_target` z kodem pochodzącym z pull requesta | Uruchamia się on z sekretami. Te szablony używają `pull_request`. |
| Nigdy nie umieszczaj tekstu `${{ github.event.* }}` w treści `run:` | Niezaufane tytuły i nazwy gałęzi mogą stać się kodem powłoki. Przekazuj je przez `env:`. |
| Nie wyświetlaj `azd env get-values` ani surowego `azd ai agent show` wyniku | Zawierają identyfikatory i endpointy. Wyświetlaj tylko dwa potrzebne pola. |
| Nie umieszczaj identyfikatorów w krokach `env:` których nie możesz ukryć | GitHub wyświetla wartości `env:` kroku na początku jego logu, dlatego szablony przekazują identyfikatory uruchomień w plikach w `$RUNNER_TEMP`. |
| Weryfikuj zmiany w `.github/workflows/` za pośrednictwem właścicieli kodu | Pull request z tego samego repozytorium może zmienić workflow, który uzyskuje dostęp do Azure. Zatwierdzenie w środowisku `evaluation` to druga warstwa kontroli. |

Dependabot odczytuje workflowy tylko z `.github/workflows/`, dlatego najpierw skopiuj szablony. Zapisz to jako `.github/dependabot.yml`:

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
| `azure/login` kończy się błędem `AADSTS70021`, brak pasującego rekordu tożsamości federacyjnej | Temat OIDC zadania nie ma poświadczenia federacyjnego. Zadania z `environment:` używają tematu środowiska, a `azd pipeline config` nie tworzy takich tematów. | Dodaj poświadczenie dla `repo:<owner>/<repo>:environment:<name>` ([kroku 3](#add-the-environment-credentials)). |
| `azure/login` nie może uzyskać tokenu identyfikacyjnego | Zadaniu brakuje uprawnienia `id-token: write`. | Dodaj to uprawnienie tylko do tego zadania. |
| `azd deploy` lub `azd ai agent delete` kończy się błędem autoryzacji (zwykle HTTP 403) | Tożsamość nie ma roli Foundry User ani Contributor w projekcie. | Przypisz obie role na poziomie projektu. |
| `azd ai agent show` kończy się błędem w nowym środowisku azd | `show` odczytuje wartości, które `azd deploy` zapisuje w środowisku azd, a nowy runner jeszcze ich nie ma. | Uruchom `show` po `azd deploy` w tym samym zadaniu. `azd ai agent endpoint show` działa w nowym środowisku. |
| `azd ai agent doctor` (bez `--local-only`) kończy się niepowodzeniem na **Agenty hostowane są aktywne** | Agent nie został jeszcze wdrożony w tym projekcie. | Uruchom `azd deploy`. Potok używa tylko `--local-only` przed wdrożeniem. |
| „Zatrzymaj, jeśli pojawił się nowszy commit” | Zatwierdzono starsze uruchomienie lub uruchomiono je ponownie. | Zatwierdź najnowsze uruchomienie. Wycofanie zmian polega na ponownym przypięciu wersji, a nie na ponownym uruchomieniu ([rollback.md](rollback.md)). |
| Przypadek testu dymnego kończy się niepowodzeniem na `contains_any` | To rzeczywista regresja albo zmieniło się brzmienie odpowiedzi. | Przeczytaj odpowiedź w logu zadania, uruchom ten sam przypadek na swoim komputerze ([krok 2](#step-2-replay-the-smoke-cases)), a następnie popraw instrukcje lub rozszerz listę słów. |
| Ewaluacja ma `errored` wierszy | Domyślne mapowanie odpowiedzi nie obsługuje wierszy wywołań narzędzi. | Zmapuj `response` na `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` kończy się niepowodzeniem | Pierwsze uruchomienie wymaga nazwy ewaluacji i `--path`. | Przekaż nazwę, tak jak robi to workflow. |
| Krok bramki kończy się kodem 2 | Naruszenie kryteriów jakości (zobacz [Kody wyjścia](#exit-codes)). | Przeczytaj tabelę podsumowania zadania, a następnie popraw agenta lub próg. |
| `azd ai eval` wyświetla ostrzeżenie, że nie można odczytać stanu rozszerzenia | `delete` uruchomiono poza projektem azd. Ostrzeżenie jest niegroźne. | Zignoruj je. Sprawdź, czy ewaluacja została usunięta. |
| Ewaluacja zwraca HTTP 429 | Wyczerpano limit wdrożenia sędziego. | Poczekaj i uruchom ponownie, zwiększ limit albo użyj osobnego wdrożenia na potrzeby CI. |
| „Brak testów/test_*.py” — błąd | Agent nie ma testów jednostkowych. | Dodaj testy. Potok bez testów niczego nie sprawdza. |
| Pozostałe agenty o nazwach `<agent>-pr<number>-<run id>` | Krok czyszczenia nie został uruchomiony. | Usuń je w portalu Foundry. |

## Czyszczenie

Jeśli na potrzeby ćwiczeń zbudowano rzeczywisty potok, usuń utworzone elementy:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Pierwsze polecenie usuwa agenta, którego `dev-onboarding` usługa w `azure.yaml` opisuje, wraz ze wszystkimi jego wersjami. Uruchom je w folderze agenta: azd wyszukuje nazwę usługi w `azure.yaml`, dlatego odrzuca nazwę agenta różniącą się od nazwy usługi. Dodaj `--version <number>` , aby usunąć jedną wersję. `azd ai eval delete` usuwa ewaluację i jej uruchomienia, ale nie odczytany przez nią zbiór danych. Zbiory danych o nazwach `eval-data-<timestamp>` których wiersze pasują do twojego `evals/dataset.jsonl` pozostają w projekcie, więc również je wyświetl i usuń. Polecenia dotyczące zbiorów danych pochodzą z osobnego rozszerzenia Beta, a `azure.ai.dataset` w [Lekcji 9](../lesson-9-agent-optimizer/README.md#clean-up) znajdziesz instrukcję jego instalacji, polecenia i wyjaśnienie, dlaczego przed usunięciem zbiorów danych według prefiksu należy sprawdzić ich wiersze. Następnie usuń środowiska w **Ustawieniach** > **Środowiskach** i zmienną `AGENT_EVAL_ENABLED` , a także usuń skopiowane workflowy. Usunięcie rejestracji aplikacji usuwa jej poświadczenia federacyjne.

## Co zostało zweryfikowane

Sprawdzone 10 grudnia 2026 r. za pomocą azd 1.40.2, `azure.ai.agents` 1.3.1 i `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Uruchomienie na żywo** w tymczasowym projekcie Microsoft Foundry przez ręczne wykonanie poleceń uruchamianych przez workflowy, przy użyciu tożsamości dewelopera:

- Wdrożenie `azure.yaml` z Lekcji 4 do folderu roboczego za pomocą `azd ai agent init --template`, a następnie `azd deploy --no-prompt`.
- Pięć przypadków testów dymnych (5 z 5 zaliczonych), zarówno przez skrypt uruchamiający w [Kroku 2](#step-2-replay-the-smoke-cases) , jak i jako zwykłe żądanie w [`rollback.md`](rollback.md), w bash i PowerShell.
- Przypięcie endpointu do wersji, wdrożenie nowej wersji, jej promocja, sprawdzenie obsługiwanej wersji za pomocą `agent_reference.version`, wycofanie zmian i `azd ai agent delete --version`.
- Zmiana `.agentignore` : własne `.agentignore`, `azd package` Lekcji 4 umieszcza `azure.yaml` w pakiecie kodu. Po wykluczeniu `azure.yaml` zmiana selektora wersji i ponowne uruchomienie `azd deploy --no-prompt` nie utworzyły nowej wersji.
- Bramka ewaluacji: `create`, `run start`, `run show --wait --fail-on`, `run output export`i `delete`, w tym filtr dowodów, próg dla każdego ewaluatora i kody wyjścia.
- Przepływ tworzący tymczasowego agenta dla każdego pull requesta, z czyszczeniem.
- `azd ai agent doctor --local-only` (7 zaliczonych, 0 niezaliczonych, 8 pominiętych).

**Sprawdzono w trybie offline:** `tests/test_agent_cicd.py` parsuje oba przepływy pracy i sprawdza przypięte wersje, uprawnienia, wyzwalacze, przypadki testów dymnych, pliki ewaluacyjne, filtr dowodów oraz polecenia i flagi w tym pliku README. `actionlint` 1.7.12 nie zgłosił żadnych problemów z żadnym z szablonów podczas sprawdzania za pomocą ShellCheck.

**Nie uruchomiono:**

- Nie przetestowano uruchomienia przepływu pracy hostowanego przez GitHub, a więc zatwierdzania środowisk, logowania OIDC z poziomu runnera, zachowania współbieżności podczas oczekiwania zadania na zatwierdzenie ani przesyłania artefaktów.
- `azd pipeline config` i `az ad app federated-credential create`. Ich opisy pochodzą z tekstu pomocy i kodu źródłowego azd.
- Akcja `microsoft/ai-agent-evals` .
- Minimalny zestaw ról platformy Azure. Odtworzenie używało tożsamości dewelopera.
- Nie wiadomo, czy usunięcie agenta usuwa również jego tożsamość agenta Entra.
- Oddzielne projekty przeznaczone na etapy przejściowy i produkcyjny. Odtworzenie używało jednego projektu dla obu etapów.

## Źródła

- [Konfigurowanie CI/CD dla hostowanych agentów za pomocą Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (wersja zapoznawcza)
- [Konfigurowanie CI/CD dla hostowanego agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Jak uruchomić ewaluację w GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (wersja zapoznawcza)
- [Uruchamianie ewaluacji agentów za pomocą interfejsu wiersza polecenia azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (wersja zapoznawcza)
- [Omówienie rozszerzenia ewaluacji Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promowanie hostowanych agentów do środowiska produkcyjnego za pomocą Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Zarządzanie hostowanymi agentami](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Cykl życia tworzenia agenta w Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Hostowani agenci w Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Uwierzytelnianie w Azure z GitHub Actions za pomocą OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Poznaj obsługę/potoków CI/CD przez Azure Developer CLI](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Informacje o wersji azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informacje o wzmacnianiu zabezpieczeń za pomocą OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Zarządzanie środowiskami na potrzeby wdrażania](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Dokumentacja bezpiecznego używania](https://docs.github.com/en/actions/reference/security/secure-use)
- [Aktualizowanie akcji za pomocą Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Używanie warunków do kontrolowania wykonywania zadań](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) i [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Następne kroki

- Monitoruj agenta po wydaniu: [Lekcja 12: monitorowanie środowiska produkcyjnego](../lesson-12-production-monitoring/README.md).
- Ulepsz agenta na podstawie jego śladów przed kolejnym wydaniem: [Lekcja 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Uruchamiaj zaplanowane zadania na agencie: [Lekcja 10: procedury](../lesson-10-routines/README.md).
- Zapewnij agentowi pamięć i umiejętności: [Lekcja 14: pamięć i umiejętności](../lesson-14-memory-and-skills/README.md).
- Wróć do samego wdrożenia: [Lekcja 4](../lesson-4-agentdeployment/README.md) i [Lekcja 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->