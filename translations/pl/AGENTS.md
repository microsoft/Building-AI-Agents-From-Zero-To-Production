# AGENTS.md

Wskazówki dla agentów AI kodujących (i współtwórców) pracujących w tym repozytorium. Jeśli jesteś
automatycznym agentem wprowadzającym tu zmiany, najpierw przeczytaj ten plik i postępuj zgodnie z jego treścią.

## Czym jest to repozytorium

**Building AI Agents from Zero to Production** to kurs szkoleniowy Microsoftu. Uczy programistów
projektowania, tworzenia, oceniania, wdrażania i obsługi agentów AI na platformie **Microsoft Foundry** z użyciem
**Microsoft Agent Framework (MAF)**. Treści są uporządkowane w formie serii lekcji, z których każda zawiera
`README.md` oraz uruchamialne przykłady w Pythonie.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

Dokumentacja główna: `README.md` (zacznij tutaj), `MIGRATION-GUIDE.md` (szczegóły migracji SDK), `CHANGELOG.md`.

## Złote zasady

1. **Nigdy nie zatwierdzaj sekretów.** Tylko `*.env.example` pliki są śledzone; rzeczywiste `.env` pliki są
   ignorowane przez git. Nie wpisuj na stałe adresów punktów końcowych, kluczy, tokenów ani parametrów połączenia do przykładów lub dokumentacji.
2. **Nie modyfikuj `translations/` ani `translated_images/`.** Są one generowane automatycznie przez
   akcję GitHub do tłumaczenia. Nigdy nie edytuj ich ręcznie; wprowadzaj zmiany źródłowe wyłącznie w plikach lekcji z katalogu głównego
   .
3. **Nie używaj przestarzałych modeli.** Używaj **`gpt-5.1`** do czatu/do ewaluacji i **`gpt-5-codex`** do kodowania.
   Nie **wprowadzaj** modelu `gpt-4o`, `gpt-4.1`, ani żadnego wycofanego modelu; nie używaj też *GitHub Models*
   (wycofywanej 30 lipca 2026 r.) — wszystkie modele są udostępniane za pośrednictwem Microsoft Foundry.
4. **Korzystaj z aktualnego interfejsu SDK.** Przykłady korzystają z `agent-framework` (z przypiętą wersją w `requirements.txt`)
   oraz `FoundryChatClient` i **API Responses**. Nie przywracaj starszych
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` wzorców.
5. **Używaj aktualnego nazewnictwa**: *Microsoft Foundry* (a nie „Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## Konfiguracja

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

Wymagania: **Python 3.12+**, interfejs wiersza poleceń **Azure**, oraz dostęp do projektu **Microsoft Foundry** z wdrożonym
modelem z serii GPT-5. Plik README każdej lekcji zawiera jej wymagania wstępne oraz zmienne środowiskowe,
których potrzebuje (zobacz README na poziomie lekcji, `.env.example` jeśli jest dostępne).

## Uruchamianie przykładów

Większość przykładów z lekcji 2 uruchamia lokalny interfejs **DevUI** na dedykowanym porcie (na przykład 8090–8096); serwer A2A
z lekcji 7 nasłuchuje na porcie 9000. Sprawdź docstring każdego przykładu oraz/README, aby znaleźć dokładne polecenie
i port. Ponieważ przykłady łączą się z działającymi punktami końcowymi Foundry, wymagają prawidłowego `.env` oraz `az login`.

## Weryfikowanie zmian

Nie ma zestawu testów jednostkowych; weryfikacja jest statyczna i odbywa się na działającym systemie:

- **Kontrola statyczna (musi przejść przed zatwierdzeniem zmian):** Skompiluj bajtowo każdy przykład.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  W systemie Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Linki w Markdown:** zadanie CI `static` uruchamia `markdown-link-check`
  (konfigurację: `.github/workflows/markdown-link-check-config.json`). Sprawdź, czy wszystkie nowe linki zewnętrzne
  działają (HTTP 200).
- **Test dymny:** `.github/workflows/smoke-test-hosted-agent.yml` uruchamia akcję AI Smoke Test
  na wdrożonym agencie hostowanym (`workflow_dispatch`, OIDC). Uruchamianie agentów na żywo wymaga dostępu do Azure.

Zadanie CI (`static` automatycznie) wykrywa `.py` pliki, dlatego nowe przykłady są uwzględniane bez edycji
przepływu pracy. Nie zatwierdzaj kodu, który nie przechodzi `py_compile`.

## Zasady zatwierdzania zmian

- Twórz niewielkie, ukierunkowane commity z jasnymi komunikatami w trybie rozkazującym.
- Do commitów wspomaganych przez agenta dodawaj stopkę współautora:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Nie zatwierdzaj wygenerowanych pamięci podręcznych, środowisk wirtualnych ani plików `.env` plików (wszystkie ignorowane przez git).

## Gdzie wprowadzać konkretne zmiany

| Zmiana | Lokalizacja |
|--------|----------|
| Treść kursu / tekst lekcji | `lesson-*/README.md` (wyłącznie źródłowe — nigdy `translations/`) |
| Kod do uruchomienia | `lesson-*/**.py`, `setup_vector_store.py` |
| Zależności | `requirements.txt` (przypinaj wersje) |
| Dokumentacja zmiennych środowiskowych | `.env.example`, na poziomie lekcji `.env.example` |
| CI / kontrola statyczna | `.github/workflows/` |
| Umiejętności kursu dla asystentów AI | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->