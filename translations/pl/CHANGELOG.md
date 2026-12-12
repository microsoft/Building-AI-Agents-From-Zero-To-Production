# Dziennik zmian

Wszystkie istotne zmiany w kursie **Tworzenie agentów AI od zera do wdrożenia produkcyjnego** są opisane tutaj.

Format opiera się na [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Ten kurs jest stale rozwijanym programem nauczania, a nie pakietem oprogramowania z wersjonowaniem, dlatego wpisy są grupowane
według daty wprowadzenia zmian, a nie według numeru wersji semantycznej.

## 10 grudnia 2026

- Dodano [Lekcję 8: Agenci hostowani we własnym klastrze AKS](./lesson-8-hosted-agents-on-aks/README.md)
  dla **wersji zapoznawczej** opcji bring-your-own-AKS. Omówiono, kiedy ją wybrać, wspólny model operacyjny
  i tożsamości, ograniczenia wersji zapoznawczej (w tym brak wdrażania kodu źródłowego, więc wymagany jest
  obraz kontenera), sieć i uprawnienia, a także instrukcję wdrażania, wywoływania i monitorowania
  z przykładowym agentem opartym na kontenerze, który używa `azure.yaml` i korzysta z
  `agentHosting`, oraz narzędziem `aks_preflight.py` offline sprawdzającym klaster AKS pod kątem
  udokumentowanych wymagań. Dodano nową `aks-hosted-agents` umiejętność i testy offline. Przykładowy
  agent i jego obraz kontenera zostały uruchomione w działającym `gpt-5.1` wdrożeniu poza AKS.
  Tworzenie klastra, wdrażanie w AKS i monitorowanie są zgodne z Microsoft Learn i oficjalnym
  przykładem, ale nie zostały przetestowane kompleksowo, ponieważ wymagają subskrypcji z włączoną wersją zapoznawczą oraz
  płatnych węzłów Kata.
- Dodano laboratorium [agenta z zapisaną instrukcją i środowiska Microsoft Copilot](./lesson-2-agent-development/saved-agents/README.md).
  Uczestnicy mogą porównać wersjonowaną definicję instrukcji, środowisko w wersji zapoznawczej z obszarem roboczym plików dla każdej konwersacji oraz istniejące hostowane środowisko wykonawcze Python. Przykład środowiska umożliwia odczyt i
  zapis plików/bez włączania poleceń powłoki, pobierania z internetu ani podagentów.
  bez włączania poleceń powłoki, pobierania z internetu ani podagentów.
- Zaktualizowano uruchamialne przykłady, aby korzystały ze zgodnych, przypiętych komponentów SDK. Poprawiono rejestrację DevUI, indeksowanie magazynu wektorowego, dane wejściowe ewaluacji, wdrażanie hostowane, odtwarzanie konwersacji ChatKit,
  odkrywanie uwierzytelnionego Toolbox i obsługę żądań A2A
  oraz odpowiedzi./oraz odpowiedzi.
- Rozszerzono [CI kursu](./README.md#validate-the-samples) z kompilacji bajtkodu i linków do zmienionych dokumentów
  o testy kontraktów środowiska uruchomieniowego, testy frontendu, kompilacje kontenerów uruchamiające hostowanych agentów z Lekcji 4
  i agentów AKS z Lekcji 8, kontrole definicji azd oraz wszystkie utrzymywane pliki Markdown.
  Żadne poświadczenia platformy Azure nie są potrzebne dla pull requestów ani cotygodniowych uruchomień. Osobny ręczny test dymny może
  weryfikować istniejące wdrożenie hostowane, domyślnego agenta z instrukcją albo agenta korzystającego z zarządzanego środowiska. Przepływy pracy GitHub Actions
  są sprawdzane przez actionlint, w tym szablony wdrażania i ewaluacji z Lekcji 13.
  Pierwsze uruchomienie w GitHub-hosted wykryło dwie usterki, których nie wykryły uruchomienia lokalne: lychee 0.24 przepakował
  swoje archiwum, dlatego sprawdzanie linków przeniesiono na `lychee-action` 2.9.0, a sondy kontenera
  ponawiają teraz próbę po każdym błędzie połączenia, ponieważ Docker w systemie Linux resetuje połączenie z opublikowanym portem
  do momentu, gdy serwer wewnątrz kontenera zacznie nasłuchiwać.
- Rozszerzono Dependabot poza GitHub Actions, obejmując nim siedem przypiętych zestawów wymagań Python, frontend ChatKit
  i obrazy bazowe kontenerów. Aktualizacje są grupowane w cotygodniowe pull requesty po
  siedmiodniowym okresie oczekiwania, aby przepływ weryfikacyjny kursu przetestował je przed scaleniem.
- Zaktualizowano zweryfikowany łańcuch narzędzi do **azd 1.40.2** oraz rozszerzenia **Foundry agents 1.3.1**
  (— wcześniej używanych wersji. Pull requesty testują te przypięte wersje. Cotygodniowe uruchomienie testuje także `1.0.0-beta.22`)najnowsze azd i
  , czyli ścieżkę instalacji omawianą w lekcjach `azd ext install microsoft.foundry`— dzięki temu nowa wersja upstream jest wykrywana, zanim dotrze do uczestników. Pakiet
  nie zawiera rozszerzenia Beta evaluations
  `microsoft.foundry` , używanego przez
  (`azure.ai.evaluations`ani rozszerzenia Beta dataset `azd ai eval`) , używanego przez
  (`azure.ai.dataset`; lekcje, które ich wymagają, instalują je jawnie. `azd ai dataset`); lekcje, które ich wymagają, instalują je jawnie.
  Czysta instalacja wykazała, że polecenia dotyczące zbioru danych w procedurze porządkowania z Lekcji 9 nie przechodziły
  kontroli dokumentacji, dopóki to rozszerzenie nie zostało przypięte.
- Dodano offline'owe testy kontraktowe repozytorium (`tests/test_repository_contracts.py`). Uruchomienie kontroli CI
  na celowo uszkodzonym manifeście wykazało, że `azd ai agent doctor --local-only` nie
  sprawdza, czy istnieje punkt wejścia do wdrażania kodu, dlatego testy kontrolują folder projektu, punkt wejścia, plik Dockerfile i udokumentowane zmienne w każdej definicji azd.
  Wykrywają też brak podłączenia zestawu testów do CI oraz skanują źródła pod kątem wycofanych modeli, starszych klientów oraz rzeczywistych identyfikatorów lub sekretów.
  Każda reguła została sprawdzona pod kątem wykrywania wprowadzonego naruszenia, bez wypisywania dopasowanej wartości.
  Każda reguła została sprawdzona pod kątem wykrywania wprowadzonego naruszenia, bez wypisywania dopasowanej wartości.
- Dodano kontrolę dokumentacji, `.github/scripts/check_azd_docs.py`, która rozwiązuje `azd` polecenia w
  przykładach Markdown i blokach GitHub Actions `run:` w odniesieniu do zainstalowanego interfejsu CLI `--help`i kończy się błędem
  przy nieznanym podpoleceniu lub fladze. Działa w CI z wersjami rozszerzeń przypiętymi w
  `.github/azd-extensions.txt`, a co tydzień z najnowszym wydaniem, dzięki czemu zmiana nazwy flagi zostaje wykryta
  zanim napotka ją uczestnik kursu. Końcowe lokalne uruchomienie w czystej konfiguracji azd zawierającej tylko
  przypięte rozszerzenia sprawdziło 337 poleceń (z 64 różnymi) i nie wykazało żadnych nieaktualnych poleceń. Wcześniejsza próba na
  dokumencie z sześcioma celowo wprowadzonymi błędami zgłosiła je wszystkie.
- Udokumentowano cykl życia modeli i dodano cotygodniową kontrolę. Microsoft Learn podaje, że modele `gpt-5-codex` zostaną wycofane
  17 marca 2027 r., a `gpt-5.1` 13 lipca 2027 r., dlatego główny plik README i `AGENTS.md` zawierają teraz tę informację i
  wyjaśniają, jak przejść na nowszy model. `.github/scripts/check_model_lifecycle.py` odczytuje harmonogram wycofywania z Learn, znajduje wszystkie modele wymienione w źródłach i ostrzega 180 dni przed wycofaniem, a
  kończy działanie błędem 60 dni przed tą datą. Jest uruchamiany zgodnie z harmonogramem cotygodniowym, a nie przy pull requestach. Modele kursu
  nie uległy zmianie i nadal wymagają podjęcia decyzji przed tymi datami.
  nie uległy zmianie i nadal wymagają podjęcia decyzji przed tymi datami.
- Przetestowano Lekcje 1–7 w działającym projekcie Microsoft Foundry (`gpt-5.1`) i wprowadzono poprawki na podstawie wyników.
  Klient z Lekcji 7 odczytuje teraz kartę agenta A2A przed wywołaniem serwera, a serwer nie powtarza już
  odpowiedzi końcowej. Pierwszy rzeczywisty test dymny hostowanego agenta z Lekcji 4 wykazał, że odpowiadał on na
  niezwiązane z tematem żądanie, dlatego zaostrzono instrukcje określające jego zakres i cały zestaw testów dymnych przechodzi teraz pomyślnie. Nie uruchomiono
  jednego przykładu z Lekcji 2, który wymaga osobistego tokenu GitHub, ani na żywo kroków dotyczących własnego
  magazynu i hosta możliwości z Lekcji 5.
- Dodano [Lekcję 9: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (w wersji zapoznawczej), obejmującą
  opartą na ewaluacji pętlę optymalizacji i przeglądu kandydatów. Zwycięski wariant w testach na żywo poprawił zmierzony
  wynik, ale nadmiernie dopasował się do małego zbioru danych, dlatego lekcja wymaga ewaluacji na zbiorze odłożonym przed użyciem.
- Dodano [Lekcję 10: Routines](./lesson-10-routines/README.md) (w wersji zapoznawczej), obejmującą zaplanowane i
  wyzwalane zdarzeniami uruchomienia agentów, historię uruchomień, zarządzanie cyklem życia i czyszczenie. Na żywo przetestowano jednorazowe harmonogramy cron i harmonogramy pięciominutowe; ścieżki wyzwalane zdarzeniami są nadal udokumentowane, ale niezweryfikowane.
  wyzwalane zdarzeniami uruchomienia agentów, historię uruchomień, zarządzanie cyklem życia i czyszczenie. Na żywo przetestowano jednorazowe harmonogramy cron i harmonogramy pięciominutowe; ścieżki wyzwalane zdarzeniami są nadal udokumentowane, ale niezweryfikowane.
- Dodano [Lekcję 11: Agenci głosowi](./lesson-11-voice-agents/README.md), omawiającą zarządzaną ścieżkę GA
  oraz ograniczenia wersji zapoznawczej dotyczące funkcji czasu rzeczywistego, telefonii i powiązanych możliwości. Klienty tekstowe i WAV
  przetestowano na żywo; czyste `azd deploy` i dane wejściowe z mikrofonu pozostają niezweryfikowane.
- Dodano [Lekcję 12: Monitorowanie produkcyjne](./lesson-12-production-monitoring/README.md), omawiającą
  ślady Application Insights, KQL i ciągłą ewaluację. Końcowe filtrowane zapytania dotyczące uruchomień, wolumenu i
  błędów ponownie przetestowano na żywo; każde zlicza ślady agentów po stronie serwera tylko raz.
- Dodano [Lekcję 13: CI/CD dla agentów](./lesson-13-agent-cicd/README.md), zawierającą szablony GitHub Actions
  do offline'owych kontroli pull requestów, testów dymnych środowiska przejściowego, bramek ewaluacji, promowania i wycofywania zmian.
  Polecenia odtworzono w tymczasowym projekcie; nie uruchomiono ani przebiegu hostowanego przez GitHub, ani
  `azd pipeline config` nie uruchomiono.
- Dodano [Lekcję 14: Pamięć i umiejętności](./lesson-14-memory-and-skills/README.md) (w wersji zapoznawczej), omawiającą
  pamięć między konwersacjami, izolację użytkowników, usuwanie pamięci i wersjonowane umiejętności wielokrotnego użytku. Przepływy pracy SDK
  przetestowano na żywo; `azd ai skill` operacje CLI pozostają niezweryfikowane.

## 2 grudnia 2026

### Dodano
- **Wybór typu agenta** w Lekcji 1: agenci promptowi Foundry, głosowi agenci promptowi i agenci hostowani;
  bezpośrednie wywołania Responses API; deklaratywni agenci i agenci niestandardowego silnika Microsoft 365 Copilot; oraz
  środowisko Microsoft Copilot jako wybór środowiska uruchomieniowego, a nie kolejny typ agenta.
- Krótkie uzupełnienia w Lekcjach 4–7 wyjaśniające, dlaczego Developer Onboarding Agent korzysta z agenta
  hostowanego, jak Toolbox obejmuje różne typy agentów oraz czym wbudowane podagenty różnią się od sieciowych elementów równorzędnych A2A.
- Porównanie produkcyjne, punkt kontrolny dotyczący zarządzania środowiskiem uruchomieniowym i ćwiczenie klasyfikacji scenariuszy
  w Lekcji 5, a także aktualne odnośniki do źródeł w każdej lekcji.

### Zmieniono
- Zweryfikowano aktualizację w oparciu o dokumentację Microsoft **z 2 grudnia 2026 r.**. Środowisko Microsoft
  Copilot w Foundry pozostaje w **(wersji zapoznawczej)**, z wyborem dostępnym wyłącznie podczas tworzenia, bez obsługi
  własnego modelu i bez rekomendacji do użycia produkcyjnego.
- Rozróżniono wersję zapoznawczą aktualizacji Copilot Studio **(— wersję zapoznawczą)**, tworzącą nowego agenta środowiska z
  standardowego agenta — od dostępnego wyłącznie podczas tworzenia wyboru środowiska uruchomieniowego w Foundry.
- Poprawiono nieaktualne wskazówki: **Azure AI User → Foundry User**, bezpłatne/śledzenie zawsze włączone →
  jawnie skonfigurowana telemetria z możliwymi opłatami, migracja w toku → już
  zmigrowany przykład, a twierdzenia dotyczące Code Interpreter → dostarczony przykład kodowania oparty wyłącznie na modelu.
- Oddzielono sieć prywatną od podstawowego wyboru/standardowego magazynu: BYO wirtualna sieć
  obsługuje oba rozwiązania. Zachowano rozróżnienie między Hosted Agent a Capability Host.
- Oznaczono wcześniejsze fragmenty SDK Toolbox jako historyczne lub poglądowe i dodano odnośnik do aktualnych wytycznych dotyczących zarządzania,
  nie zmieniając przykładów kodu ani przypiętych zależności. Wyjaśniono, że przewodnik migracji
  zawiera sygnatury SDK z lipca, a nie aktualne wersje zależności.
- Zastąpiono przyszłościową sekcję głównego pliku README dotyczącą opcji hostingu omówieniem typów agentów i
  zmieniono wskazówki dotyczące wycofania GitHub Models na czas przeszły.
- Naprawiono nieaktualne linki do zasobów ChatKit i A2A, podlinkowano dokumentację Learn MCP zamiast jej
  programowego punktu końcowego i usunięto nieistniejący wpis o planie implementacji z Lekcji 4.

### Wycofano / Usunięto
- **deklaratywne przepływy pracy Foundry (w wersji zapoznawczej) wycofane 1 grudnia 2026 r..** Użyj opartej na kodzie
  orkiestracji z Microsoft Agent Framework w agencie hostowanym. Nie oznacza to wycofania przepływów pracy Agent
  Framework. Zobacz [wskazówki dotyczące migracji usługi](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` pozostaje materiałem referencyjnym SDK z lipca 2026 r., a nie przewodnikiem po zmianach usługi.

## 13 lipca 2026

### Dodano
- **Porządkowanie repozytorium przed publicznym udostępnieniem** — wzmocniono zabezpieczenia `.gitignore` za pomocą dedykowanych sekcji
  Python / notatników / sekretów / i systemów operacyjnych (oraz wariantów plików env, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), zachowując wszystkie `*.env.example`
  śledzone pliki. Dodano ten `CHANGELOG.md`dokument `AGENTS.md` przewodnik agenta dla/współtwórców i umiejętność kursu
  pliki.

### Zmieniono
- Przygotowano repozytorium do publicznego udostępnienia: usunięto osobiste identyfikatory i identyfikatory działających środowisk
  (— nazwy kont, projektów, grup zasobów i tożsamości —) z opublikowanej dokumentacji, a wewnętrzny raport analizy luk
  modernizacji/przeniesiono poza repozytorium (jego podsumowanie dla uczestników kursu znajduje się w tym
  dzienniku zmian).

## [2026 Foundry modernisation]

Kompleksowe odświeżenie techniczne, terminologiczne i programowe, dostosowujące kurs do platformy
**Microsoft Foundry 2026** . Zobacz `MIGRATION-GUIDE.md` szczegóły migracji na poziomie kodu.

### Dodano
- **Lekcję 5 – Produkcyjni agenci hostowani** (`lesson-5-hosted-agents-production/`): Hosted Agents a
  Capability Hosts, własna baza danych Cosmos DB / Storage / AI Search, pamięć i utrwalanie wątków,
  przepływy zatwierdzania Hosted MCP oraz lista kontrolna zarządzania.
- **Lekcję 6 – Microsoft Toolbox** (`lesson-6-toolbox/`): zdefiniuj narzędzia raz i zarządzaj nimi
  centralnie, a także dodaj uruchamialny przykład użycia (`toolbox_agent.py`) korzystający z Toolbox za pośrednictwem
  pojedynczego punktu końcowego MCP.
- **Lekcję 7 – Wiele agentów i A2A** (`lesson-7-multi-agent-a2a/`): udostępnij agenta za pośrednictwem otwartego protokołu
  Agent-to-Agent (A2A) i użyj (`a2a_server.py`) zdalnego agenta jako równorzędnego
  (`a2a_client.py`). Zweryfikowano całościowo na żywo.
- **Agent rekomendujący zadania** (`lesson-2-agent-development/task-recommendation-agent.py`):
  implementuje scenariusz 2 z Lekcji 1, wykorzystując zdalny serwer MCP GitHub jako narzędzie.
- **Skrypt konfiguracji magazynu wektorowego** (`setup_vector_store.py`): tworzy i wypełnia magazyn wektorowy,
  od którego zależy agent wyszukiwania pracowników, (wcześniej wspomniany, ale brakujący.).
- **Test dymny CI + bramka kontroli statycznej** (`.github/workflows/smoke-test-hosted-agent.yml`): zadanie `static` uruchamia
  `py_compile` oraz markdown-link-check przy każdym PR/push; kolejne `smoke` zadanie uruchamia AI Smoke Test
  za pośrednictwem akcji dla wdrożonego agenta hostowanego (OIDC, `workflow_dispatch`).
- **Wymagania wstępne i wskazówki dotyczące konfiguracji** dodane do każdej lekcji i głównego pliku README
  (Python 3.12+, `az login`, wskazówki dotyczące modeli, kosztów i czyszczenia).
- **Nowy flagowy dokument**: `MIGRATION-GUIDE.md`.

### Zmieniono
- **Zmiana marki**: *Azure AI Foundry* → **Microsoft Foundry** w całym kursie.
- **Migracja SDK** do aktualnego interfejsu Microsoft Agent Framework — przykłady używają
  `agent-framework` `1.2.0` z `FoundryChatClient` oraz **Responses API**, zastępując
  wcześniejsze `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` wzorce.
- **Przypięte zależności**: `requirements.txt` przypina teraz `agent-framework`, `agent-framework-foundry`
  i powiązane pakiety zamiast instalować nieprzypięte wersje przedpremierowe, dzięki czemu przykłady są powtarzalne.
- **Zmienne środowiskowe** ujednolicone w `deploy.py`, `agent.yaml`, `main.py` oraz w
  `.env.example` plikach.
- Diagramy architektury w README i katalog scenariuszy agenta/przepisano tak, aby odpowiadały dostarczonemu kodowi.

### Naprawiono
- Poprawiono niedziałający link w głównym pliku README do Lekcji 4 (`lesson-4-agentdeployment`).
- Utworzono README dla wcześniej pustej Lekcji 3 (ewaluacje + obserwowalność).
- Zastąpiono przestarzały `asyncio.get_event_loop().run_until_complete` wzorzec w
  agencie rekomendacji edukacyjnych.

### Przestarzałe / Usunięto
- Usunięto wszystkie zastosowania wycofanych modeli **GPT-4o / GPT-4.1** modele. Przykłady czatu i ewaluacji używają teraz
  **gpt-5.1**; przykłady programistyczne używają **gpt-5-codex**.
- Udokumentowano, że **GitHub Models** jest wycofywane (30 lipca 2026 r.); kurs udostępnia wszystkie modele
  za pośrednictwem Microsoft Foundry i nie zależy od GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->