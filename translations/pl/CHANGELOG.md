# Dziennik zmian

Wszystkie istotne zmiany w **Building AI Agents from Zero to Production** są dokumentowane tutaj.

Format opiera się na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Kurs jest żywym programem nauczania, a nie wersjonowanym pakietem oprogramowania, dlatego wpisy grupuje się
według daty wdrożenia zestawu zmian, a nie według numeru wersji semantycznej.

## 13 lipca 2026

### Dodano
- **Porządek w repozytorium na potrzeby publicznego udostępniania** — wzmocniono zabezpieczenia `.gitignore` za pomocą dedykowanej sekcji dotyczącej
  Pythona / notatników / danych uwierzytelniających / systemu operacyjnego (wariantów plików env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), pozostawiając jednocześnie wszystkie `*.env.example`
  śledzone. Dodano ten `CHANGELOG.md`, a także `AGENTS.md` współtwórców/przewodnik dla agentów oraz umiejętności kursu
  pliki.

### Zmieniono
- Przygotowano repozytorium do publicznego udostępnienia: usunięto identyfikatory osób i środowisk produkcyjnych
  (nazwy kont, projektów, grup zasobów i tożsamości) z opublikowanych dokumentów, a wewnętrzny raport analizy luk dotyczącej
  modernizacji/przeniesiono poza repozytorium (jego podsumowanie przeznaczone dla uczestników kursu znajduje się w tym
  dzienniku zmian).

## [2026 Foundry modernisation]

Kompleksowa aktualizacja techniczna, terminologiczna i programowa dostosowująca kurs do platformy
**Microsoft Foundry 2026** platformy. Szczegóły migracji na poziomie kodu znajdziesz `MIGRATION-GUIDE.md` .

### Dodano
- **Lekcja 5 – Produkcyjne agenty hostowane** (`lesson-5-hosted-agents-production/`): agenty hostowane a
  Capability Hosts, własna baza danych Cosmos DB / Storage / AI Search, pamięć i utrwalanie wątków,
  przepływy zatwierdzania w Hosted MCP oraz lista kontrolna zarządzania.
- **Lekcja 6 – Zestaw narzędzi Microsoft** (`lesson-6-toolbox/`): zdefiniuj narzędzia raz i zarządzaj nimi
  centralnie, a także skorzystaj z uruchamialnego przykładu (`toolbox_agent.py`) umożliwiającego dostęp do zestawu narzędzi przez
  pojedynczy punkt końcowy MCP.
- **Lekcja 7 – Wiele agentów i A2A** (`lesson-7-multi-agent-a2a/`): udostępnianie agenta za pośrednictwem otwartego protokołu
  Agent-to-Agent (A2A) protokół (`a2a_server.py`) oraz korzystanie ze zdalnego agenta jako równorzędnego uczestnika
  (`a2a_client.py`). Zweryfikowano w działającym przepływie od początku do końca.
- **Agent rekomendacji zadań** (`lesson-2-agent-development/task-recommendation-agent.py`):
  realizuje scenariusz 2 z lekcji 1, wykorzystując zdalny serwer MCP GitHub jako narzędzie.
- **Skrypt konfiguracji magazynu wektorowego** (`setup_vector_store.py`): tworzy i wypełnia magazyn wektorowy
  wymagany przez agenta wyszukiwania pracowników (wcześniej wspomniany, ale brakujący).
- **Test dymny CI i kontrola statyczna** (`.github/workflows/smoke-test-hosted-agent.yml`): zadanie `static` uruchamia
  `py_compile` oraz markdown-link-check przy każdym PR i wypchnięciu zmian; zadanie/uruchamia `smoke` test dymny AI
  dla wdrożonego agenta hostowanego (OIDC, `workflow_dispatch`).
- **Wymagania wstępne i instrukcje konfiguracji** dodano do każdej lekcji i głównego pliku README
  (Python 3.12+, `az login`, wskazówki dotyczące modeli, kosztów i czyszczenia).
- **Nowy dokument sztandarowy**: `MIGRATION-GUIDE.md`.

### Zmieniono
- **Zmiana marki**: *Azure AI Foundry* → **Microsoft Foundry** w całym kursie.
- **Migracja SDK** do aktualnego interfejsu Microsoft Agent Framework — przykłady używają teraz
  `agent-framework` `1.2.0` wraz z `FoundryChatClient` oraz **Responses API**, zamiast
  wcześniejszych `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` wzorców.
- **Przypięte zależności**: `requirements.txt` teraz przypinają `agent-framework`, `agent-framework-foundry`
  i powiązane pakiety zamiast instalować nieprzypięte wersje przedpremierowe, dzięki czemu przykłady są powtarzalne.
- **Zmienne środowiskowe** ujednolicono w `deploy.py`, `agent.yaml`, `main.py` oraz
  `.env.example` plikach.
- Diagramy architektury w README i katalog scenariuszy agentów/przepisano tak, aby odpowiadały dostarczonemu kodowi.

### Naprawiono
- Poprawiono niedziałający odnośnik w głównym pliku README do lekcji 4 (`lesson-4-agentdeployment`).
- Utworzono wcześniej pusty plik README lekcji 3 (ewaluacje i obserwowalność).
- Zastąpiono przestarzały `asyncio.get_event_loop().run_until_complete` wzorzec w agencie rekomendacji edukacyjnych.
  agencie rekomendacji edukacyjnych.

### Przestarzałe / Usunięto
- Usunięto wszystkie zastosowania wycofanych modeli **GPT-4o / GPT-4.1** . Przykłady czatu i ewaluacji korzystają teraz z modeli
  **gpt-5.1**; przykłady kodowania korzystają z **gpt-5-codex**.
- Udokumentowano, że **GitHub Models** jest wycofywany (30 lipca 2026); kurs obsługuje wszystkie modele
  za pośrednictwem Microsoft Foundry i nie zależy od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->