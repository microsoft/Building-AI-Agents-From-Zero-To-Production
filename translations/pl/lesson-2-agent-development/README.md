# Lekcja 2 Tworzenie Agenta

W Lekcji 1 przyporządkowano pytania wdrożeniowe do narzędzi. Tutaj skonfigurujesz swojego pierwszego lokalnego agenta, zweryfikujesz odpowiedź w katalogu pracowników i zobaczysz, jak koordynator przekazuje prośbę specjaliście.

## Narzędzia i instrukcje konfiguracji

### Microsoft Foundry

Przykłady działają w Twoim procesie Pythona i korzystają z [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) do inferencji modeli i hostowanych narzędzi. Otwarcie ich DevUI nie wdraża agenta. Wysyłanie wiadomości i przechowywanie plików może wiązać się z opłatami.

### Modele OpenAI

Przykłady kodu agentów w tym kursie są skonfigurowane tak, aby korzystać z modeli OpenAI za pośrednictwem [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Postępuj zgodnie z instrukcjami [konfigurowania zasobów Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) aby wdrożyć `gpt-5.1` na potrzeby czatu. W przypadku żądań związanych z programowaniem wdróż także `gpt-5-codex` w tym samym projekcie. Zapisz nazwy **wdrożeń**, które nie muszą być nazwami modeli.

### Microsoft Agent Framework

Jak wcześniej wspomniano, będziemy używać [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) do tworzenia i orkiestracji naszych Agentów AI.

W katalogu głównym repozytorium utwórz środowisko wirtualne za pomocą **Python 3.12 lub nowszego** i aktywuj je. Następnie zainstaluj przypięte pakiety kursu:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Uwierzytelnianie w Azure

Agenci uwierzytelniają się do Microsoft Foundry przy użyciu Twoich danych logowania Azure CLI
(`AzureCliCredential`), więc musisz się zalogować przed uruchomieniem jakiegokolwiek przykładu:

```bash
az login
# Jeśli masz więcej niż jedną subskrypcję, wybierz tę z Twoim projektem Foundry:
az account set --subscription "<your-subscription-id>"
```

Upewnij się, że Twoje konto ma rolę **Foundry User** w projekcie Foundry, aby mogło tworzyć
i testować agentów. Ta rola była wcześniej nazywana **Azure AI User**; jej identyfikator roli i podstawowe
uprawnienia pozostają bez zmian. Zobacz [kontrolę dostępu opartą na rolach w Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jeśli portal nadal wyświetla starą nazwę podczas wdrażania zmiany nazwy.

### Konfiguracja zmiennych .env

Aby uruchomić przykładowy kod w tym kursie, musisz utworzyć plik `.env` w katalogu głównym tego projektu.

Aby było łatwiej, możesz skopiować dostarczony plik `.env.example`:

```bash
cp .env.example .env
``` 

Wypełnij te ustawienia wdrożenia:

| Zmienna | Co to jest | Gdzie znaleźć |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Twojego Foundry **projektu** adres punktu końcowego, kończący się na `/api/projects/<project>` | Portal Foundry → Twój projekt → **Przegląd** → *Punkty końcowe* |
| `FOUNDRY_MODEL` | Nazwa wdrożenia modelu, na którym działają agenci (na przykład `gpt-5.1`) | Portal Foundry → **Modele + punkty końcowe** |
| `FOUNDRY_CODING_MODEL` | Wdrożenie używane do programowania (domyślnie ustawione na `gpt-5-codex`) | Ten sam projekt → **Modele + punkty końcowe** |

### Utwórz wektorowy magazyn pracowników

Agent pracowniczy, przepływ przekazania i Lekcja 3 przeszukują katalog pracowników przechowywany w
Microsoft Foundry **magazynie wektorowym**. Utwórz go raz i skopiuj wyświetlony identyfikator do swojego `.env`
jako `VECTOR_STORE_ID` (uruchom z katalogu głównego repozytorium, aby odczytał Twoje `.env`):

```bash
python setup_vector_store.py
```

Oba punkty wejścia konfiguracji przesyłają ten sam [`data/employees.md`](../data/employees.md) do nowego magazynu; uruchom tylko jeden. Jeśli używasz własnego konta magazynu, sprawdź [uprawnienia wyszukiwania plików](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), w tym **Storage Blob Data Contributor** w przypadku przekazywania plików.

### Uruchom przykład

Każdy agent uruchamia swój własny lokalny DevUI. Na przykład:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Otwórz `http://localhost:8090`. Jeśli DevUI poprosi o token bearer, wklej **lokalny token DevUI** z terminala, a nie dane logowania do Azure ani GitHub. Zapytaj „Kto zarządza zespołem AI Engineering?” i porównaj odpowiedź z [`data/employees.md`](../data/employees.md). Zatrzymaj serwer, naciskając Ctrl+C. Użyj ponownie magazynu wektorów na potrzeby lekcji 3; po ukończeniu kursu usuń go i przesłany plik z projektu.

## Agenci w tej lekcji

Każdy przykład to samodzielny agent zbudowany przy użyciu Microsoft Agent Framework. Razem
implementują scenariusze, które zaprojektowałeś w [Lekcji 1](../lesson-1-agent-design/README.md):

| Przykład | Scenariusz 1 — wyszukiwanie pracowników | Użyte narzędzie | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenariusz 1 — wyszukiwanie pracowników | hostowane w Foundry **wyszukiwanie plików** w magazynie wektorowym | 8090 |
| `task-recommendation-agent.py` | Scenariusz 2 — rekomendowanie zadań | **GitHub MCP** serwer (hostowane narzędzie MCP) | 8095 |
| `azure-learning-agent.py` | Scenariusz 3 — asystent programistyczny (badawczy) | **Microsoft Learn MCP** serwer (hostowane narzędzie MCP) | 8092 |
| `coding-agent.py` | Scenariusz 3 — asystent programistyczny (programowanie) | Model programistyczny bezpośrednio; bez narzędzia Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agent pomocniczy | Learn MCP + rozumowanie | 8091 |
| `agent-orchestration.py` | Kieruje pytaniami o ludzi, naukę i programowanie (nie wywołuje GitHub) | wieloagentowe **przekazywanie** orkiestracja | 8094 |

Aby przetestować przekazanie, uruchom `python lesson-2-agent-development/agent-orchestration.py` i otwórz port 8094. Poproś: „Pokaż mi przykład funkcji Azure wyzwalanej przez żądanie HTTP w Pythonie”. Zwróć uwagę, czy triage przekazuje zadanie agentowi uczącemu się, który przygotuje dokumentację, a następnie agentowi programistycznemu, który wygeneruje fragment kodu. Przejrzyj wygenerowany kod, zanim samodzielnie go uruchomisz.

> **Uwaga dotycząca agenta rekomendacji zadań.** `task-recommendation-agent.py` wymaga
> `GITHUB_PERSONAL_ACCESS_TOKEN` w swoim `.env` (utwórz go pod adresem
> <https://github.com/settings/personal-access-tokens/new>). Odczytuje ostatnie
> commity programisty w GitHubie i otwarte zgłoszenia w określonym repozytorium. Użyj tokenu o szczegółowych uprawnieniach i krótkim okresie ważności
> z dostępem tylko do odczytu do **Zawartość** i **Zgłoszenia** wyłącznie w wybranych repozytoriach.
> Agent przekazuje token przez Foundry do GitHub. Nie wklejaj go do DevUI.

Aby porównać tych agentów działających w procesie z wersjonowanym zasobem w Foundry, przejdź do [przykładów zapisanego agenta promptu i środowiska testowego Microsoft Copilot](./saved-agents/README.md). Aby umożliwić użytkownikowi rozmowę z agentem zamiast wpisywania tekstu, zobacz [Lekcja 11: agenci głosowi](../lesson-11-voice-agents/README.md).

## Zasoby

- [Omówienie usługi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenci promptów w usłudze Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie z Microsoft Copilot harness z agentami promptów (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie dotyczące Microsoft Copilot harness i odporności hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenci korzystający z Microsoft Copilot harness w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z niestandardowym aparatem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola dostępu oparta na rolach w Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->