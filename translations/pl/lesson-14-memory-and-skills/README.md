# Lekcja 14: Pamięć długoterminowa i umiejętności wielokrotnego użytku dla agentów Foundry (wersja zapoznawcza)

> **Stan: wersja zapoznawcza. Sprawdzono w Learn 10 grudnia 2026 r..** Magazyny pamięci, narzędzie wyszukiwania pamięci, Foundry
> umiejętności i środowisko Microsoft Copilot to funkcje w wersji zapoznawczej. Nazwy, limity i regiony mogą
> ulec zmianie. Zobacz [Dodatkowe warunki użytkowania wersji zapoznawczych platformy Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Czego się nauczysz

- Jak **magazyn pamięci** przechowuje informacje o użytkowniku między rozmowami i czym różni się od
  przechowywania rozmów z [Lekcji 5](../lesson-5-hosted-agents-production/README.md).
- Jak ograniczyć zakres pamięci do poszczególnych użytkowników, dołączyć ją do agenta za pomocą narzędzia wyszukiwania pamięci i usunąć
  pamięć użytkownika.
- Jak utworzyć **umiejętność** (wersjonowany `SKILL.md` pakiet), opublikować wersję 2 i dołączyć przypiętą
  wersję do agenta.
- Czym umiejętności różnią się od narzędzi i serwerów MCP, którymi zarządzałeś(-aś) w [Lekcji 6](../lesson-6-toolbox/README.md).

## Wymagania wstępne

| Wymaganie | Szczegóły |
|------|--------|
| Projekt Foundry | Projekt Microsoft Foundry w regionie obsługującym pamięć (i środowisko Copilot na potrzeby dołączania umiejętności). Sprawdź strony Learn w sekcji [Źródła](#sources). |
| Rola | Rola Foundry User w projekcie |
| Model czatu | Wdrożenie `gpt-5.1` modelu (`FOUNDRY_MODEL`) |
| Model osadzający | Wdrożenie modelu osadzającego w tym samym projekcie (`MEMORY_EMBEDDING_MODEL`). Przykład w Learn korzysta z `text-embedding-3-small`. Przed wyborem sprawdź harmonogram wycofywania modeli. |
| Narzędzia | Python 3.12+, zalogowane konto Azure CLI (`az login`), `azd` 1.40.2 lub nowsze z rozszerzeniem `azure.ai.skills` 1.0.1 |
| Pakiety | `pip install -r requirements.txt` (korzysta z `azure-ai-projects` 2.11.0) |
| Koszty | Wdrożenie modelu osadzającego, wywołania modelu i ekstrakcja pamięci są rozliczane. Utrzymuj niewielką pojemność i wyczyść zasoby na koniec. |

## 1. Pojęcia

### Pamięć a historia rozmów

| | Przechowywanie rozmów (Lekcja 5) | Magazyn pamięci (ta lekcja, wersja zapoznawcza) | Historia przechowywana samodzielnie |
|---|---|---|---|
| Przechowuje | Każdą turę jednej rozmowy | Wyodrębnione fakty o użytkowniku, podsumowania i wyuczone instrukcje | To, co zaprojektujesz |
| Czas przechowywania | Jedna rozmowa | Między rozmowami, z kluczem `scope` | Do momentu usunięcia |
| Ekstrakcja | Brak (odtworzenie) | Automatycznie przez model czatu, a następnie osadzenie na potrzeby wyszukiwania | Piszesz samodzielnie |
| Wymaga | Identyfikatora rozmowy | Modelu czatu, modelu osadzającego i zakresu dla każdego użytkownika | Bazy danych i kodu pobierającego |
| Usuwanie | Usuń rozmowę | `delete_scope` dla jednego użytkownika albo usuń magazyn | Twój kod |

Używaj pamięci do zapisywania faktów, których agent *się nauczył* o danej osobie. Do uporządkowanej
wiedzy firmowej używaj Foundry IQ lub AI Search, a do własnych dokumentów użytkownika — wyszukiwania plików.

### Umiejętności a narzędzia i MCP

| | Narzędzie lub serwer MCP ([Lekcja 6](../lesson-6-toolbox/README.md)) | Umiejętność (ta lekcja, wersja zapoznawcza) |
|---|---|---|
| Czym jest | Wywoływalny punkt końcowy, który *wykonuje* jakieś działanie | Folder z plikiem `SKILL.md` informującym model *jak* wykonać jakieś działanie |
| Wersjonowanie | Wersje zestawu narzędzi | Niezmienne wersje umiejętności oraz zmienny domyślny wybór |
| Wykonuje kod | Tak, na serwerze | Nie, to instrukcje (oraz opcjonalne pliki referencyjne) |

Umiejętność można przypiąć do agenta promptowego korzystającego ze środowiska Microsoft Copilot (w wersji zapoznawczej), dołączyć do
zestawu narzędzi lub pobrać do projektu agenta.

## 2. Pamięć

### Utwórz wdrożenie modelu osadzającego

Magazyn pamięci wymaga wdrożenia modelu osadzającego. Utwórz je na koncie Foundry (wdrożenia są przypisane do
konta, a nie subskrypcji). Na potrzeby tej lekcji wystarczy pojemność 1. Jeśli `Standard` nie jest dostępne
w Twoim regionie, użyj `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Ustaw zmienne środowiskowe

Skopiuj `.env.example`, uzupełnij i wyeksportuj. Przykład dla jednej sesji:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Utwórz magazyn i agenta, a następnie uruchom demo

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` tworzy magazyn pamięci (`MemoryStoreDefaultDefinition` z użyciem modeli czatu i osadzającego,
z włączonym profilem użytkownika i podsumowaniem czatu) oraz agenta promptowego z `MemorySearchPreviewTool`. Zakres narzędzia to
wartość `{{$userId}}`, którą Foundry uzupełnia na podstawie `x-memory-user-id` nagłówka wysyłanego przy każdym wywołaniu.

`demo` uruchamia trzy rozmowy:

1. Alice mówi, że jest wegetarianką, lubi kawę z ciemno palonych ziaren i programuje w Pythonie.
2. Skrypt czeka **raz** (domyślnie 70 s) ze względu na asynchroniczną ekstrakcję i opóźnienie wywołane grupowaniem żądań.
   `update_delay`.
3. W zupełnie nowej rozmowie Alice pyta, co zamówić. Agent przypomina sobie informacje o niej.
4. W nowej rozmowie Bob zadaje to samo pytanie. Agent nic o nim nie wie.

Zaobserwowane dane wyjściowe (skrócone):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Sprawdź i usuń pamięć użytkownika

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Pięć elementów obejmowało fakty profilowe, podsumowanie czatu i dwa elementy *proceduralne* elementy (wyuczone
instrukcje). Pamięć proceduralna jest domyślnie włączona, więc spodziewaj się więcej niż tylko wpisanych przez siebie faktów.

### Prywatność i bezpieczeństwo

- Magazyny pamięci przechowują dane osobowe. Poinformuj użytkowników, co jest zapisywane, i zapewnij im możliwość usunięcia danych
  (`delete_scope` dla danego użytkownika; usunięcie magazynu jest nieodwracalne).
- Użyj `user_profile_details` do wykluczenia poufnych danych, a `default_ttl_seconds` (ustawionego podczas tworzenia)
  na potrzeby automatycznego wygasania.
- Pamięć może zostać zatruta przez wstrzyknięcie promptu. Używaj funkcji Content Safety i testuj ją pod kątem ataków.
- Limity: 100 zakresów na magazyn i 10 000 wspomnień na zakres. Funkcja nie jest obsługiwana w sieci VNet.

## 3. Umiejętności

Dwie wersje umiejętności w tym folderze to `skills/dev-onboarding/v1` i `v2`. Wersja 2 dodaje
obowiązkowy etap szkolenia z bezpieczeństwa. Każdy folder zawiera plik `SKILL.md` z `name` i `description` nagłówkowymi
metadanymi (bez cudzysłowów; nazwa składa się z małych liter, cyfr i łączników, maksymalnie 64 znaki).

### Za pomocą azd

Grupa poleceń występuje w liczbie `azd ai skill` (pojedynczej). Wartość w metadanych nagłówkowych `name` musi być taka sama jak nazwa umiejętności,
dlatego użyj kopii folderu, którego `name` jest zgodna z tworzoną umiejętnością.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` nigdy nie zmienia istniejącej wersji; tworzy kolejną wersję. `--set-default-version` ustawia jako
domyślną, aby umożliwić wycofanie zmian.

### Za pomocą SDK

`manage_skill.py` korzysta z `project.beta.skills`. Pakuje folder do archiwum ZIP (z `SKILL.md` umieszczonymi w katalogu głównym archiwum
metadanymi), sprawdza nazwę i przesyła plik.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

Przesłanie wersji ustawiło ją również jako domyślną, więc uruchom `default` gdy chcesz wycofać zmianę.

### Dołącz do agenta i zadaj pytanie

Dołączenie wymaga regionu i projektu obsługujących środowisko Microsoft Copilot (w wersji zapoznawczej). Przypnij
wersję, aby agent nie zmienił jej po zmianie wersji domyślnej:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

Odpowiedź była zgodna z listą kontrolną umiejętności, w tym z etapem bezpieczeństwa z wersji 2. Agenci korzystający ze środowiska
są dostępni wyłącznie przez własny punkt końcowy agenta i wymagają przekazania identyfikatora rozmowy przy każdym wywołaniu, co
`ask` obsługuje.

## 4. Czyszczenie zasobów

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Usuń agenta umiejętności za pomocą interfejsu API agentów (`force`), a następnie usuń wdrożenie modelu osadzającego:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Rozwiązywanie problemów

| Objaw | Rozwiązanie |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Użyj `--sku-name GlobalStandard`. |
| Druga sesja Alice nie przywołuje informacji | Ekstrakcja jest asynchroniczna. Poczekaj dłużej niż `MEMORY_UPDATE_DELAY`lub zwiększ `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` kończy się błędem uwierzytelniania | azd ma osobne logowanie: uruchom `azd auth login`. Skrypt SDK używa `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Użyj `get_openai_client(agent_name=...)` jako `manage_skill.py ask` to robi. |
| `conversation parameter is required` | Najpierw utwórz rozmowę i przekaż jej identyfikator. |
| Odrzucono przesłanie umiejętności | Bez cudzysłowów `name` i `description`, nazwa zgodna z nazwą umiejętności, maksymalnie 512 plików. |

## Co zostało zweryfikowane

**Na żywo (10 grudnia 2026 r., tymczasowy projekt, North Central US):** utworzenie wdrożenia modelu osadzającego,
magazynu pamięci i agenta; przywoływanie informacji między rozmowami dla jednego użytkownika i izolacja danych innego użytkownika;
`search_memories`, `delete_scope`, usunięcie magazynu i agenta; utworzenie umiejętności za pomocą SDK, druga wersja, lista
wersji, zmiana wersji domyślnej, dołączenie do agenta środowiska Copilot, jeden `ask`, a także usunięcie wdrożenia modelu
osadzającego.

**Niezweryfikowane na żywo:** te `azd ai skill` polecenia (uwierzytelnianie azd nie powiodło się w środowisku testowym
dlatego zweryfikowano je w trybie offline wyłącznie na podstawie pomocy CLI), `azd ai skill download`, a także
dołączenie umiejętności do zestawu narzędzi.

**W trybie offline:** `tests/test_memory_and_skills.py` sprawdzono metadane nagłówkowe umiejętności i wersje, polecenia z pliku README
oraz przykładowe funkcje pomocnicze, bez połączenia z siecią.

## Źródła

- [Pamięć w usłudze Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Tworzenie pamięci i korzystanie z niej](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Umiejętności](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Korzystanie z narzędzi i umiejętności ze środowiskiem Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Format Agent Skills](https://agentskills.io)

## Następne kroki

Wróć do [Lekcji 5](../lesson-5-hosted-agents-production/README.md) dotyczącej przechowywania rozmów lub
przejdź do [Lekcji 6](../lesson-6-toolbox/README.md) dotyczącej zarządzania narzędziami i dołączania umiejętności do zestawu narzędzi.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->