# Dziennik zmian

Wszystkie istotne zmiany dotyczące **Tworzenie agentów AI od podstaw do wdrożenia produkcyjnego** są tutaj dokumentowane.

Format opiera się na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ten kurs jest rozwijanym programem nauczania, a nie wersjonowanym pakietem oprogramowania, dlatego wpisy są grupowane
według daty wprowadzenia zmian, a nie według numeru wersji semantycznej.

## 11 grudnia 2026

- Odświeżono publiczny bazowy obraz dev-container do wersji
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, zachowując
  środowisko uruchomieniowe Python 3.12 i jawne przypięcie głównej wersji obrazu.
- Dodano testy CI, które budują pełny dev-container, uruchamiają jego polecenie konfiguracji,
  sprawdzają zależności i uruchamiają główny zestaw testów jako użytkownik niebędący `vscode` użytkownikiem root.
  Test kontraktowy offline zapobiega cichej zmianie wersji Pythona przy aktualizacjach obrazu
  bez aktualizacji macierzy CI kursu.

## 10 grudnia 2026

- Dodano [Lekcję 8: Agenci hostowani we własnym klastrze AKS](./lesson-8-hosted-agents-on-aks/README.md)
  dla **wersji zapoznawczej** opcji bring-your-own-AKS. Omówiono, kiedy ją wybrać, wspólny model operacyjny
  i tożsamości, ograniczenia wersji zapoznawczej (— w tym brak wdrażania kodu źródłowego, dlatego wymagany jest
  obraz kontenera), a także sieć i uprawnienia oraz instruktaż wdrażania, wywoływania i monitorowania.
  Przykładowy agent oparty na kontenerze zawiera `azure.yaml` wykorzystujący
  `agentHosting`, a także narzędzie offline `aks_preflight.py` sprawdzające klaster AKS pod kątem
  udokumentowanych wymagań. Dołączono nową `aks-hosted-agents` umiejętność i testy offline.
  Przykładowego agenta i jego obraz kontenera uruchomiono w ramach działającego `gpt-5.1` wdrożenia poza AKS.
  Inicjowanie klastra, wdrażanie w AKS i monitorowanie są zgodne z Microsoft Learn i oficjalnym
  przykładem, ale nie zostały przetestowane kompleksowo, ponieważ wymagają subskrypcji z włączoną wersją zapoznawczą i
  płatnych węzłów Kata.
- Dodano [laboratorium z zapisanym agentem promptowym i środowiskiem Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Uczestnicy mogą porównać wersjonowaną definicję promptu, środowisko testowe w wersji zapoznawczej z osobnym obszarem
  plików dla każdej konwersacji oraz istniejące hostowane środowisko Python. Przykład środowiska testowego umożliwia odczyt plików/i zapis
  bez włączania poleceń powłoki, pobierania danych z sieci ani podagentów.
- Zaktualizowano uruchamialne przykłady, aby korzystały ze zgodnych, przypiętych komponentów SDK. Poprawiono rejestrację DevUI,
  indeksowanie magazynu wektorowego, dane wejściowe ewaluacji, wdrażanie hostowane, odtwarzanie konwersacji ChatKit,
  uwierzytelnione wykrywanie Toolbox oraz obsługę żądań/i odpowiedzi A2A.
- Rozszerzono [CI kursu](./README.md#validate-the-samples) — od kompilacji bajtkodu i odnośników w zmienionych dokumentach
  po testy kontraktowe środowiska uruchomieniowego, sprawdzanie frontendu, budowanie kontenerów uruchamiających hostowanego agenta z Lekcji 4
  i agenta AKS z Lekcji 8, sprawdzanie definicji azd oraz wszystkie utrzymywane pliki Markdown.
  Pull requesty i cotygodniowe uruchomienia nie wymagają poświadczeń Azure. Oddzielny ręczny test dymny można
  skierować do istniejącego wdrożenia hostowanego, domyślnego agenta promptowego lub zarządzanego środowiska testowego. Przepływy pracy GitHub Actions
  są sprawdzane narzędziem actionlint, w tym szablony wdrażania i ewaluacji z Lekcji 13.
  Pierwsze uruchomienie w GitHub-hosted wykryło dwie usterki niewidoczne lokalnie: lychee 0.24 przepakował
  swoje archiwum, więc sprawdzanie odnośników przestawiono na `lychee-action` 2.9.0, a sondy kontenera
  ponawiają teraz próby po każdym błędzie połączenia, ponieważ Docker w systemie Linux zrywa połączenie z opublikowanym portem
  do momentu, gdy serwer wewnątrz kontenera zacznie nasłuchiwać.
- Rozszerzono Dependabot poza GitHub Actions na siedem przypiętych zestawów wymagań Pythona, frontend ChatKit
  i bazowe obrazy kontenerów. Aktualizacje są grupowane w cotygodniowe pull requesty, po
  siedmiodniowym okresie karencji, aby przepływ walidacyjny kursu sprawdzał je przed scaleniem.
- Zaktualizowano zweryfikowany zestaw narzędzi do **azd 1.40.2** oraz rozszerzenia **Foundry agents extension 1.3.1**
  (używanych wcześniej `1.0.0-beta.22`). Pull requesty testują te przypięte wersje. Cotygodniowe uruchomienie testuje również
  najnowszą wersję azd oraz `azd ext install microsoft.foundry`, czyli ścieżkę instalacji, której uczą
  lekcje, dzięki czemu nowa wersja upstream pojawia się tam, zanim dotrze do uczestników. Pakiet
  `microsoft.foundry` nie zawiera rozszerzenia Beta evaluations
  (`azure.ai.evaluations`, używanego przez `azd ai eval`) ani rozszerzenia Beta dataset
  (`azure.ai.dataset`, używanego przez `azd ai dataset`); lekcje, które ich potrzebują, instalują je jawnie.
  Test czystej instalacji wykazał, że polecenia dotyczące zestawów danych w procedurze porządkowania z Lekcji 9 nie przechodziły
  kontroli dokumentacji, dopóki rozszerzenie nie zostało przypięte.
- Dodano offline'owe testy kontraktowe repozytorium (`tests/test_repository_contracts.py`). Uruchomienie kontroli CI
  na celowo uszkodzonym manifeście wykazało, że `azd ai agent doctor --local-only` nie
  weryfikuje istnienia punktu wejścia do wdrożenia kodu, dlatego testy sprawdzają folder projektu, punkt wejścia, plik Dockerfile i udokumentowane zmienne każdej definicji azd.
  Wykrywają też brak podłączenia zestawu testów do CI oraz skanują źródła pod kątem wycofanych modeli, przestarzałych klientów oraz rzeczywistych identyfikatorów lub sekretów.
  Każdą regułę sprawdzono, potwierdzając jej niepowodzenie przy zasianym naruszeniu bez wypisywania dopasowanej wartości.
  Dodano kontrolę dokumentacji,
- , która rozwiązuje `.github/scripts/check_azd_docs.py`polecenia w `azd` przykładach Markdown i blokach
  GitHub Actions `run:` względem `--help`zainstalowanego interfejsu CLI i kończy się błędem
  w przypadku nieznanego podpolecenia lub flagi. Działa w CI z wersjami rozszerzeń przypiętymi w
  `.github/azd-extensions.txt`, a co tydzień z najnowszą wersją, dzięki czemu zmiana nazwy flagi zostaje wykryta
  zanim napotka ją uczestnik kursu. Końcowe lokalne uruchomienie w czystej konfiguracji azd zawierającej tylko
  przypięte rozszerzenia sprawdziło 337 poleceń (z 64 różnymi) bez nieaktualnych poleceń. Wcześniejsza próba na
  dokumencie zawierającym sześć celowo wprowadzonych błędów wykryła wszystkie sześć.
- Udokumentowano cykl życia modeli i dodano cotygodniową kontrolę. Microsoft Learn podaje, że `gpt-5-codex` model zostanie wycofany
  17 marca 2027 r., a `gpt-5.1` 13 lipca 2027 r., dlatego główny plik README i `AGENTS.md` teraz o tym informują oraz
  wyjaśniają, jak przejść na nowszy model. `.github/scripts/check_model_lifecycle.py` odczytuje harmonogram
  wycofywania z Learn, wyszukuje wszystkie modele wymienione w źródłach i ostrzega 180 dni przed wycofaniem, a
  60 dni wcześniej powoduje błąd. Działa zgodnie z harmonogramem cotygodniowym, a nie przy pull requestach. Modele kursu
  pozostają bez zmian i nadal wymagają podjęcia decyzji przed tymi datami.
- Przetestowano Lekcje 1–7 w działającym projekcie Microsoft Foundry (`gpt-5.1`) i naprawiono wykryte problemy.
  Klient z Lekcji 7 odczytuje teraz kartę agenta A2A przed wywołaniem serwera, a serwer nie powtarza już
  końcowej odpowiedzi. Pierwszy test dymny działającego hostowanego agenta z Lekcji 4 wykazał, że odpowiadał na
  niezwiązane z tematem żądanie, dlatego zaostrzono instrukcje określające zakres, a pełny zestaw testów dymnych przechodzi teraz pomyślnie. Jedna
  próbka z Lekcji 2, wymagająca osobistego tokenu GitHub, nie została uruchomiona, a kroki Lekcji 5 dotyczące własnego
  magazynu i hosta możliwości nie zostały przetestowane w działającym środowisku.
- Dodano [Lekcję 9: Optymalizator agentów](./lesson-9-agent-optimizer/README.md) (w wersji zapoznawczej), obejmującą pętlę optymalizacji sterowanej ewaluacją i przegląd kandydatów.
  Zwycięski wariant uzyskany w działającym środowisku poprawił zmierzony
  wynik, ale nadmiernie dopasował się do małego zbioru danych, dlatego lekcja wymaga ewaluacji na zbiorze odłożonym przed użyciem.
- Dodano [Lekcję 10: Procedury](./lesson-10-routines/README.md) (w wersji zapoznawczej), obejmującą zaplanowane i
  wyzwalane zdarzeniami uruchomienia agentów, historię uruchomień, zarządzanie cyklem życia i czyszczenie. Jednorazowe i pięciominutowe
  procedury cron przetestowano w działającym środowisku; ścieżki wyzwalane zdarzeniami są udokumentowane, ale niezweryfikowane.
- Dodano [Lekcję 11: Agenci głosowi](./lesson-11-voice-agents/README.md), omawiającą zarządzaną ścieżkę głosową w wersji GA
  oraz ograniczenia wersji zapoznawczej dotyczące funkcji czasu rzeczywistego, telefonii i funkcji pokrewnych. Klientów tekstowego wprowadzania i WAV
  przetestowano w działającym środowisku; czysta `azd deploy` oraz wejście mikrofonowe pozostają niezweryfikowane.
- Dodano [Lekcję 12: Monitorowanie produkcyjne](./lesson-12-production-monitoring/README.md), obejmującą
  ślady Application Insights, KQL i ciągłą ewaluację. Końcowe zapytania z filtrami dotyczące przebiegów, wolumenu i
  błędów ponownie uruchomiono w działającym środowisku; zliczają one raz ślady agentów po stronie serwera.
- Dodano [Lekcję 13: CI/i CD dla agentów](./lesson-13-agent-cicd/README.md), zawierającą szablony GitHub Actions
  do kontroli pull requestów offline, testów dymnych środowiska testowego, bramek ewaluacyjnych, promocji i wycofywania zmian.
  Polecenia odtworzono w tymczasowym projekcie; nie uruchomiono ani przebiegu hostowanego przez GitHub, ani
  `azd pipeline config` wdrożenia.
- Dodano [Lekcję 14: Pamięć i umiejętności](./lesson-14-memory-and-skills/README.md) (w wersji zapoznawczej), obejmującą
  pamięć między konwersacjami, izolację użytkowników, usuwanie pamięci i wersjonowane umiejętności wielokrotnego użytku. Przepływy pracy SDK
  przetestowano w działającym środowisku; `azd ai skill` operacje CLI pozostają niezweryfikowane.

## 2 grudnia 2026

### Dodano
- **Wybór typu agenta** w Lekcji 1: agent promptowy Foundry, agent promptowy oparty na głosie i agenci hostowani;
  bezpośrednie wywołania Responses API; deklaratywni agenci i agenci z niestandardowym silnikiem Microsoft 365 Copilot; oraz
  środowisko Microsoft Copilot jako wybór środowiska uruchomieniowego, a nie kolejny typ agenta.
- Krótkie objaśnienia w Lekcjach 4–7 pokazujące, dlaczego Developer Onboarding Agent korzysta z agenta hostowanego,
  jak Toolbox obejmuje różne typy agentów i czym wbudowane podagenty różnią się od zdalnych uczestników A2A.
- Porównanie produkcyjne, punkt listy kontrolnej zarządzania środowiskiem uruchomieniowym i ćwiczenie klasyfikacji scenariuszy
  w Lekcji 5 oraz aktualne odnośniki do źródeł w każdej lekcji.

### Zmieniono
- Zweryfikowano aktualizację w oparciu o dokumentację Microsoft **Learn z 2 grudnia 2026 r.**. Środowisko
  Copilot w Foundry pozostaje w wersji **(zapoznawczej)**, , z wyborem dostępnym wyłącznie podczas tworzenia, bez obsługi
  własnych modeli i bez rekomendacji do zastosowań produkcyjnych.
- Rozróżniono wersję zapoznawczą aktualizacji Copilot Studio **(— wersję zapoznawczą)**, tworzącą nowego agenta środowiska testowego na podstawie
  standardowego agenta — od dostępnego wyłącznie podczas tworzenia wyboru środowiska uruchomieniowego w Foundry.
- Skorygowano nieaktualne wskazówki: **Azure AI User → Foundry User**, bezpłatne/śledzenie stale włączone →
  jawnie skonfigurowana telemetria z możliwymi opłatami, migracja w toku → już
  zmigrowana próbka, a stwierdzenia o Code Interpreter → dostarczona próbka kodowania wyłącznie z użyciem modelu.
- Oddzielono sieć prywatną od podstawowego/wyboru standardowego magazynu: własna sieć wirtualna
  obsługuje oba warianty. Zachowano rozróżnienie między Hosted Agent i Capability Host.
- Oznaczono wcześniejsze fragmenty SDK Toolbox jako historyczne lub poglądowe i dodano odnośnik do aktualnych
  wskazówek dotyczących zarządzania, nie zmieniając przykładów kodu ani przypiętych zależności. Wyjaśniono, że przewodnik migracji
  przedstawia sygnatury SDK z lipca, a nie aktualne wersje zależności.
- Zastąpiono placeholder dotyczący przyszłych opcji hostowania w głównym pliku README przeglądem typów agentów i
  zmieniono wskazówki dotyczące wycofania GitHub Models na czas przeszły.
- Naprawiono przeniesione odnośniki do zasobów ChatKit i A2A, dodano odnośnik do dokumentacji Learn MCP zamiast jej
  programistycznego punktu końcowego oraz usunięto nieistniejący wpis planu wdrożenia z Lekcji 4.

### Wycofano / Usunięto
- **deklaratywne przepływy pracy Foundry (w wersji zapoznawczej) wycofane 1 grudnia 2026 r..** Używaj orkiestracji opartej na kodzie
  z Microsoft Agent Framework w agencie hostowanym. Nie oznacza to wycofania przepływów pracy Agent
  Framework. Zobacz [wskazówki dotyczące migracji usługi](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` pozostają odniesieniem do SDK z lipca 2026 r., a nie przewodnikiem po zmianach w usłudze.

## 13 lipca 2026

### Dodano
- **Higiena repozytorium przed publicznym udostępnieniem** — zabezpieczono `.gitignore` przy użyciu dedykowanych sekcji
  Python / notebooków / sekretów / i systemu operacyjnego (warianty plików env `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), zachowując każdy `*.env.example`
  śledzony plik. Dodano ten `CHANGELOG.md`plik, `AGENTS.md` przewodnik dla/agentów współtworzących i umiejętność kursu
  pliki.

### Zmieniono
- Przygotowano repozytorium do publicznego udostępnienia: usunięto z opublikowanej dokumentacji osobiste dane i identyfikatory środowisk produkcyjnych
  (— nazwy kont, projektów, grup zasobów i tożsamości —) oraz przeniesiono wewnętrzny raport
  modernizacji/i analizy luk poza repozytorium; (jego podsumowanie dla uczestników kursu znajduje się w tym
  dzienniku zmian).

## [2026 Foundry modernisation]

Kompleksowe odświeżenie techniczne, terminologiczne i programowe, dostosowujące kurs do platformy
**Microsoft Foundry 2026** . Zobacz `MIGRATION-GUIDE.md` szczegóły migracji na poziomie kodu.

### Dodano
- **Lekcję 5 – Produkcyjni agenci hostowani** (`lesson-5-hosted-agents-production/`): agenci hostowani a
  Capability Hosts, własna usługa Cosmos DB / Storage / AI Search, pamięć i utrwalanie wątków,
  przepływy zatwierdzania Hosted MCP oraz lista kontrolna zarządzania.
- **Lekcję 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): zdefiniuj narzędzia raz i zarządzaj nimi
  centralnie, wraz z uruchamialnym przykładem użycia (`toolbox_agent.py`) docierającym do Toolbox przez
  pojedynczy punkt końcowy MCP.
- **Lekcję 7 – Multi-Agent i A2A** (`lesson-7-multi-agent-a2a/`): udostępnij agenta za pośrednictwem otwartego protokołu
  Agent-to-Agent (A2A) i korzystaj ze zdalnego agenta jak z równorzędnego uczestnika (`a2a_server.py`) ; zweryfikowano kompleksowo w działającym środowisku.
  (`a2a_client.py`)Na żywo, kompleksowo zweryfikowano.
- **Agent rekomendacji zadań** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementuje Scenariusz 2 Lekcji 1, używając zdalnego serwera MCP GitHub jako narzędzia.
- **Skrypt konfiguracji magazynu wektorowego** (`setup_vector_store.py`): tworzy i wypełnia magazyn wektorowy
  od którego zależy agent wyszukiwania pracowników (wcześniej wspomniany, ale brakujący).
- **Test dymny CI + bramka statyczna** (`.github/workflows/smoke-test-hosted-agent.yml`): zadanie `static` uruchamia
  `py_compile` i markdown-link-check przy każdym PR/pushu; zadanie `smoke` uruchamia akcję AI Smoke Test
  na wdrożonym agencie hostowanym (OIDC, `workflow_dispatch`).
- **Wymagania wstępne i wskazówki konfiguracji** dodane do każdej lekcji i głównego pliku README
  (Python 3.12+, `az login`, wskazówki dotyczące modeli, kosztów i czyszczenia).
- **Nowy główny dokument**: `MIGRATION-GUIDE.md`.

### Zmieniono
- **Zmiana nazwy**: *Azure AI Foundry* → **Microsoft Foundry** w całym kursie.
- **Migracja SDK** do aktualnego interfejsu Microsoft Agent Framework — przykłady używają teraz
  `agent-framework` `1.2.0` z `FoundryChatClient` i **Responses API**, zastępując
  wcześniejsze `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` wzorce.
- **Przypięte zależności**: `requirements.txt` teraz przypina `agent-framework`, `agent-framework-foundry`
  i powiązane pakiety zamiast instalować nieprzypięte wersje przedpremierowe, dzięki czemu przykłady są powtarzalne.
- **Zmienne środowiskowe** ujednolicone w `deploy.py`, `agent.yaml`, `main.py` i
  `.env.example` plikach.
- Diagramy architektury w README i katalog scenariuszy agenta/przepisano tak, by odpowiadały dostarczonemu kodowi.

### Naprawiono
- Poprawiono niedziałający link w głównym pliku README do Lekcji 4 (`lesson-4-agentdeployment`).
- Utworzono README wcześniej pustej Lekcji 3 (ewaluacje + obserwowalność).
- Zastąpiono przestarzały `asyncio.get_event_loop().run_until_complete` wzorzec w
  agencie rekomendacji nauki.

### Przestarzałe / Usunięto
- Usunięto wszystkie zastosowania wycofanych **GPT-4o / GPT-4.1** modeli. Przykłady czatu i ewaluacji używają teraz
  **gpt-5.1**; przykłady programowania używają **gpt-5-codex**.
- Udokumentowano, że **GitHub Models** jest wycofywane (30 lipca 2026 r.); kurs udostępnia wszystkie modele
  za pośrednictwem Microsoft Foundry i nie zależy od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->