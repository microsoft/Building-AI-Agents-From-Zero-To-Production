# AGENTS.md

Wskazówki dla agentów kodujących AI (i osób wnoszących wkład) w tym repozytorium. Jeśli jesteś
automatycznym agentem wprowadzającym tu zmiany, najpierw przeczytaj ten plik i postępuj zgodnie z jego treścią.

## Czym jest to repozytorium

**Building AI Agents from Zero to Production** to kurs szkoleniowy firmy Microsoft. Uczy programistów
projektowania, tworzenia, oceniania, wdrażania i obsługi agentów AI w **Microsoft Foundry** z użyciem
**Microsoft Agent Framework (MAF)**. Treść jest zorganizowana jako ciąg lekcji, z których każda zawiera
`README.md` oraz uruchamialne przykłady w Pythonie.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Dokumentacja główna: `README.md` (zacznij tutaj), `MIGRATION-GUIDE.md` (szczegóły migracji SDK), `CHANGELOG.md`.

## Najważniejsze zasady

1. **Nigdy nie zatwierdzaj sekretów.** Śledzone są tylko `*.env.example` pliki; rzeczywiste `.env` pliki są
   ignorowane przez Git. Nie umieszczaj na stałe punktów końcowych, kluczy, tokenów ani parametrów połączenia w przykładach lub dokumentacji.
2. **Nie modyfikuj `translations/` ani `translated_images/`.** Są generowane automatycznie przez
   GitHub Action do tłumaczenia. Nigdy nie edytuj ich ręcznie; zmiany wprowadzaj wyłącznie w źródłowych plikach lekcji na najwyższym poziomie
   pliki.
3. **Bez przestarzałych modeli.** Używaj **`gpt-5.1`** do rozmów/do oceny i **`gpt-5-codex`** do kodowania.
   Nie **wprowadzaj** użycia `gpt-4o`, `gpt-4.1`, ani żadnego wycofanego modelu, i nie używaj *GitHub Models*
   (wycofano 30 lipca 2026 r.) zgodnie z opublikowanym harmonogramem
   [Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   na dzień 10 grudnia 2026 r. model `gpt-5-codex` zostanie wycofany 17 marca 2027 r., a model `gpt-5.1` 13 lipca 2027 r. Cotygodniowe
   `check_model_lifecycle.py` uruchomienie ostrzega z 180-dniowym wyprzedzeniem i kończy się niepowodzeniem z 60-dniowym wyprzedzeniem. Gdy tak się stanie, wdróż
   zamiennik, zmień wartości domyślne, `.env.example` pliki `azure.yaml` i dokumentację jednocześnie, a przed scaleniem ponownie wykonaj bieżące testy
   lekcji.
4. **Korzystaj z aktualnego interfejsu SDK.** Przykłady są zgodne z pakietami składników Agent Framework przypiętymi w `requirements.txt`
   wraz z `FoundryChatClient` i interfejsem **Responses API**. Nie przywracaj starszych
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` wzorców.
5. **Stosuj aktualną terminologię**: *Microsoft Foundry* (nie „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostowany agent we własnym klastrze AKS (BYO AKS, wersja zapoznawcza)*.

## Konfiguracja

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Wymagania: **Python 3.12+**, interfejs **Azure CLI**, oraz dostęp do projektu **Microsoft Foundry** projektu
z wdrożonym modelem z serii GPT-5. Plik README każdej lekcji zawiera jej wymagania wstępne oraz zmienne środowiskowe,
których potrzebuje (zobacz plik `.env.example` na poziomie lekcji, jeśli jest dostępny).

## Uruchamianie przykładów

Większość przykładów z lekcji 2 uruchamia lokalny interfejs **DevUI** na dedykowanym porcie (na przykład 8090–8096); serwer A2A
z lekcji 7 nasłuchuje na porcie 9000. Sprawdź docstring każdego przykładu/i plik README, aby poznać dokładne polecenie
oraz port. Ponieważ przykłady wywołują aktywne punkty końcowe Foundry, wymagają prawidłowego `.env` i `az login`.

## Weryfikowanie zmian

Użyj [poleceń weryfikacyjnych z pliku README](./README.md#validate-the-samples).
Uruchom każdy zestaw testów kontraktowych w Pythonie w środowisku przeznaczonym dla jego `requirements.txt`.

- **Kontrola statyczna (musi zakończyć się powodzeniem przed zatwierdzeniem zmian):** skompiluj bajtowo każdy przykład.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  W programie Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Linki w Markdown:** CI sprawdza cały źródłowy Markdown za pomocą lychee. Sprawdź lokalne kotwice w trybie offline
  oraz linki publiczne za pomocą `.github/lychee.toml`.
- **Testy kontraktowe offline:** `tests/test_repository_contracts.py` kończą kompilację niepowodzeniem, gdy azd
  `azure.yaml` wskazuje brakujący projekt, punkt wejścia lub Dockerfile, odczytuje zmienną, której nie opisuje żaden plik README ani
  `.env.example` dokumentacja, albo gdy w macierzy CI brakuje zestawu testów. Skanują też źródła w poszukiwaniu
  wycofanych modeli, starszych klientów, punktów końcowych GitHub Models oraz aktywnych identyfikatorów lub sekretów. Ich
  komunikaty podają nazwę pliku i regułę, nigdy dopasowaną wartość.
- **Definicje azd i udokumentowane polecenia:** zadanie `manifests` CI instaluje rozszerzenia azd wymienione
  w `.github/azd-extensions.txt`i uruchamia `azd ai agent doctor --local-only` dla każdego `azure.yaml` znalezionego wystąpienia, a także uruchamia
  które `python .github/scripts/check_azd_docs.py`sprawdza przykłady w Markdown i
  blokach GitHub Actions pod kątem `run:` poleceń, podpoleceń i flag nieobecnych w zainstalowanym `azd` interfejsie wiersza poleceń. Żądania ściągnięcia korzystają z przypiętych wersji azd i
  rozszerzeń; cotygodniowe zadanie uruchamia również najnowszą wersję
  więc zmiana wprowadzona w upstreamie zostanie wykryta, zanim dotrze do osób uczących się. Umieść (`azd ext install
  microsoft.foundry`)w wierszu przed blokiem kodu, aby wyłączyć celowy przykład wycofanego polecenia.
  `docs-check: skip` Lokalnie zainstaluj te same rozszerzenia, a następnie uruchom skrypt z katalogu głównego repozytorium.
  Cykl życia modeli
- **w ramach cotygodniowego harmonogramu i przy uruchomieniach ręcznych:** nie przy żądaniach ściągnięcia, ponieważ odczytuje (Microsoft Learn
  znajduje każdą nazwę modelu używaną w), `python .github/scripts/check_model_lifecycle.py` źródłach i porównuje ją z harmonogramem wycofywania Learn. Zgłasza ostrzeżenie na 180 dni przed wycofaniem i kończy działanie niepowodzeniem
  na 60 dni przed wycofaniem lub po wycofaniu modelu. Modele zabronione w tym kursie są pomijane.
  Test dymny
- **może wywołać istniejące wdrożenie hostowane,:** `.github/workflows/smoke-test-hosted-agent.yml` domyślnego promptu lub zarządzanego środowiska testowego
  w (`workflow_dispatch` , OIDC `main`Do kontroli PR nie są wymagane poświadczenia Azure ani wdrożenia. Lekcja dotycząca hostingu w AKS).
  Lekcja 8
  (jest sprawdzana wyłącznie offline: za pomocą testów jednostkowych i) CI automatycznie wykrywa `azd ai agent doctor --local-only`.

pliki i `.py` definicje, więc nowe przykłady są uwzględniane bez edytowania `azure.yaml` przepływu pracy. Nowy zestaw testów
potrzebuje (wpisu w `tests/` folderze obok `requirements.txt`) macierzy; test kontraktowy kończy się niepowodzeniem, dopóki wpis nie zostanie dodany. Nie zatwierdzaj kodu, który nie przechodzi
`python-samples` Konwencje zatwierdzania zmian
`py_compile`.

## Twórz niewielkie, ukierunkowane commity z jasnymi, rozkazującymi opisami.

- W commitach wspomaganych przez agenta dodaj stopkę współautora:
- Nie zatwierdzaj wygenerowanych pamięci podręcznych, środowisk wirtualnych ani
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
plików `.env` wszystkie są ignorowane przez Git. (Gdzie wprowadzać konkretne zmiany).

## Zmiana

| Lokalizacja | Opis kursu |
|--------|----------|
| treść lekcji / tylko źródło — nigdy | `lesson-*/README.md` (Kod do uruchomienia `translations/`) |
| Zależności | `lesson-*/**.py`, `setup_vector_store.py` |
| pliki | `requirements.txt` z przypiętymi wersjami (. Dependabot otwiera cotygodniowe zbiorcze aktualizacje; scalaj je tylko wtedy, gdy przejdą przepływ weryfikacji kursu)Dokumentacja zmiennych środowiskowych |
| , na poziomie lekcji | `.env.example`CI `.env.example` |
| kontrola statyczna / Umiejętności kursu dla asystentów AI | `.github/workflows/` |
| Kursowe umiejętności dla asystentów AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->