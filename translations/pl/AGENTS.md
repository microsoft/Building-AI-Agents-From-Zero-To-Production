# AGENTS.md

Wskazówki dla agentów programujących AI (i współtwórców) pracujących w tym repozytorium. Jeśli jesteś
zautomatyzowanym agentem wprowadzającym tu zmiany, najpierw przeczytaj ten plik i przestrzegaj jego zaleceń.

## Czym jest to repozytorium

**Building AI Agents from Zero to Production** to kurs edukacyjny firmy Microsoft. Uczy programistów
projektowania, tworzenia, oceniania, wdrażania i obsługi agentów AI w usłudze **Microsoft Foundry** przy użyciu
**Microsoft Agent Framework (MAF)**. Treści są uporządkowane w formie serii lekcji, z których każda zawiera
`README.md` oraz przykłady w Pythonie, które można uruchomić.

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

## Niezmienne zasady

1. **Nigdy nie zatwierdzaj sekretów.** Śledzone są tylko `*.env.example` pliki; rzeczywiste `.env` pliki są
   ignorowane przez git. Nie umieszczaj na sztywno adresów punktów końcowych, kluczy, tokenów ani parametrów połączenia w przykładach ani dokumentacji.
2. **Nie modyfikuj `translations/` ani `translated_images/`.** Są one generowane automatycznie przez
   akcję tłumaczącą GitHub. Nigdy nie edytuj ich ręcznie; zmiany wprowadzaj wyłącznie w źródłowych plikach lekcji w katalogu głównym.
   plików.
3. **Nie używaj przestarzałych modeli.** Używaj **`gpt-5.1`** do czatu/do ewaluacji, a **`gpt-5-codex`** do programowania.
   Nie **wprowadzaj** użycia `gpt-4o`, `gpt-4.1`, ani żadnego wycofanego modelu, i nie korzystaj z *GitHub Models*
   (wycofano 30 lipca 2026 r.) — wszystkie modele są udostępniane za pośrednictwem Microsoft Foundry. Modele są wycofywane zgodnie z
   [opublikowanym harmonogramem Microsoft Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   stan na 10 grudnia 2026 r.: `gpt-5-codex` zostanie wycofany 17 marca 2027 r., a `gpt-5.1` 13 lipca 2027 r. Cotygodniowe
   `check_model_lifecycle.py` uruchomienie wyświetla ostrzeżenie z 180-dniowym wyprzedzeniem i kończy się niepowodzeniem z 60-dniowym wyprzedzeniem. Gdy tak się stanie, wdróż
   zamiennik, zmień wartości domyślne, `.env.example` pliki `azure.yaml` i dokumentację jednocześnie, a następnie przed scaleniem ponownie wykonaj
   testy działania lekcji na żywo.
4. **Korzystaj z aktualnego interfejsu SDK.** Przykłady korzystają z pakietów składowych Agent Framework przypiętych w `requirements.txt`
   z użyciem `FoundryChatClient` oraz **Responses API**. Nie przywracaj starszych
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` wzorców.
5. **Używaj aktualnej terminologii**: *Microsoft Foundry* (a nie „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *hostowany agent we własnym klastrze AKS (własny klaster AKS, wersja zapoznawcza)*.

## Konfiguracja

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Wymagania: **Python 3.12+**, interfejs **Azure CLI**, oraz dostęp do **projektu Microsoft Foundry** z wdrożonym modelem z serii GPT-5. W pliku README każdej lekcji wymieniono jej wymagania wstępne i zmienne środowiskowe,
których potrzebuje
( (zobacz plik `.env.example` dla danej lekcji, jeśli jest dostępny).

## Uruchamianie przykładów

Większość przykładów z lekcji 2 uruchamia lokalnie **DevUI** na dedykowanym porcie (na przykład 8090–8096);
serwer A2A z lekcji 7 nasłuchuje na porcie 9000. Sprawdź docstring każdego przykładu i/plik README, aby znaleźć dokładne polecenie
oraz port. Ponieważ przykłady wywołują aktywne punkty końcowe Foundry, wymagają prawidłowego `.env` i `az login`.

## Weryfikowanie zmian

Użyj [poleceń walidacyjnych z pliku README](./README.md#validate-the-samples).
Uruchom każdy zestaw testów kontraktowych w środowisku właściwym dla niego `requirements.txt`.

- **Kontrola statyczna (musi zakończyć się powodzeniem przed zatwierdzeniem zmian):** skompiluj bajtkod każdego przykładu w Pythonie.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  W programie Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Linki w Markdown:** CI sprawdza cały źródłowy kod Markdown za pomocą lychee. Sprawdzaj lokalne kotwice w trybie offline,
  a publiczne linki za pomocą `.github/lychee.toml`.
- **Testy kontraktowe offline:** `tests/test_repository_contracts.py` powodują niepowodzenie kompilacji, gdy definicja azd
  `azure.yaml` wskazuje brakujący projekt, punkt wejścia lub plik Dockerfile, odczytuje zmienną nieudokumentowaną w pliku README lub
  `.env.example` dokumentacji albo gdy w macierzy CI brakuje zestawu testów. Testy skanują też źródła w poszukiwaniu
  wycofanych modeli, starszych klientów, punktów końcowych GitHub Models oraz aktywnych identyfikatorów lub sekretów. Komunikaty
  wskazują plik i regułę, nigdy dopasowaną wartość.
- **Definicje azd i udokumentowane polecenia:** Zadanie `manifests` CI instaluje rozszerzenia azd wymienione
  w `.github/azd-extensions.txt`i uruchamia `azd ai agent doctor --local-only` dla każdego `azure.yaml` znalezionego
  oraz uruchamia `python .github/scripts/check_azd_docs.py`, które sprawdza przykłady w Markdown i
  GitHub Actions `run:` blokuje `azd` polecenia, podpolecenia i flagi, których brakuje w zainstalowanym
  CLI. W żądaniach ściągnięcia używane są przypięte wersje azd i
  rozszerzeń; cotygodniowe zadanie korzysta także z najnowszego wydania (`azd ext install
  microsoft.foundry`), dzięki czemu zmiany wprowadzone przez dostawcę są wykrywane, zanim dotrą do osób uczących się. Umieść
  `docs-check: skip` w wierszu przed blokiem kodu, aby wykluczyć zamierzony przykład wycofanego polecenia.
  Lokalnie zainstaluj te same rozszerzenia, a następnie uruchom skrypt z katalogu głównego repozytorium.
- **Cykl życia modelu:** w ramach cotygodniowego harmonogramu i uruchomień ręcznych (nie podczas żądań ściągnięcia, ponieważ odczytuje dane z
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` znajduje wszystkie nazwy modeli użyte w
  źródłach i porównuje je z harmonogramem wycofywania z Microsoft Learn. Wyświetla ostrzeżenie 180 dni przed wycofaniem i kończy się niepowodzeniem
  na 60 dni przed wycofaniem lub po wycofaniu modelu. Modele zakazane w kursie są pomijane.
- **Test dymny:** `.github/workflows/smoke-test-hosted-agent.yml` może wywołać istniejące hostowane
  wdrożenie domyślnego monitu lub zarządzanego środowiska testowego (`workflow_dispatch` w `main`OIDC).
  Testy żądań ściągnięcia nie wymagają poświadczeń Azure ani wdrożeń. Lekcja dotycząca hostingu AKS
  (Lekcja 8) jest objęta wyłącznie testami offline: testami jednostkowymi i `azd ai agent doctor --local-only`.

CI automatycznie wykrywa `.py` pliki i `azure.yaml` definicje, więc nowe przykłady są objęte testami bez konieczności edytowania
przepływu pracy. Nowy zestaw testów (w `tests/` katalogu obok `requirements.txt`) wymaga jednego wpisu w
`python-samples` macierzy; test kontraktowy kończy się niepowodzeniem, dopóki go nie dodasz. Nie zatwierdzaj kodu, który nie przechodzi
`py_compile`.

## Konwencje zatwierdzania zmian

- Twórz niewielkie, konkretne zatwierdzenia z jasnymi poleceniami w trybie rozkazującym.
- Do zatwierdzeń wspomaganych przez agenta dodaj stopkę współautora:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nie zatwierdzaj wygenerowanych pamięci podręcznych, środowisk wirtualnych ani `.env` plików (wszystkie są ignorowane przez git).

## Gdzie wprowadzać konkretne zmiany

| Zmiana | Lokalizacja |
|--------|----------|
| Treść kursu / tekst lekcji | `lesson-*/README.md` (wyłącznie źródłowy — nigdy `translations/`) |
| Kod do uruchomienia | `lesson-*/**.py`, `setup_vector_store.py` |
| Zależności | `requirements.txt` pliki (z przypiętymi wersjami). Dependabot co tydzień otwiera pogrupowane aktualizacje; scalaj je tylko wtedy, gdy przejdą przepływ pracy weryfikujący kurs |
| Dokumentacja zmiennych środowiskowych | `.env.example`, pliki dla poszczególnych lekcji `.env.example` |
| CI / kontrola statyczna | `.github/workflows/` |
| Umiejętności kursu dla asystentów AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->