# Lekcja 2. Tworzenie agentów

W Lekcji 1 przyporządkowano pytania związane z wdrażaniem nowych pracowników do narzędzi. Tutaj skonfigurujesz swojego pierwszego agenta lokalnego, zweryfikujesz odpowiedź w katalogu pracowników i zobaczysz, jak koordynator przekazuje zapytanie specjaliście.

## Narzędzia i instrukcje konfiguracji

### Microsoft Foundry

Przykłady działają w procesie Pythona i używają [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) do wnioskowania modelu i korzystania z hostowanych narzędzi. Otwarcie DevUI nie wdraża agenta. Wysyłanie wiadomości i przechowywanie plików może wiązać się z opłatami.

### Modele OpenAI

Przykłady kodu agentów w tym kursie są skonfigurowane do korzystania z modeli OpenAI za pośrednictwem [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Postępuj zgodnie z instrukcjami [Skonfiguruj zasoby Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) aby wdrożyć `gpt-5.1` do obsługi czatu. W przypadku zadań związanych z programowaniem wdroż także `gpt-5-codex` w tym samym projekcie. Zapisz **nazwy wdrożeń**, które nie muszą być nazwami modeli.

### Microsoft Agent Framework

Jak wspomniano wcześniej, będziemy używać [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) zarówno do tworzenia, jak i koordynowania naszych agentów AI.

W katalogu głównym repozytorium utwórz środowisko wirtualne z użyciem **Pythona 3.12 lub nowszego** i je aktywuj. Następnie zainstaluj przypięte wersje pakietów używanych w kursie:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Uwierzytelnianie w Azure

Agenci uwierzytelniają się w Microsoft Foundry za pomocą poświadczeń interfejsu wiersza poleceń Azure
(`AzureCliCredential`), dlatego przed uruchomieniem dowolnego przykładu musisz się zalogować:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Upewnij się, że Twoje konto ma przypisaną rolę **Foundry User** w projekcie Foundry, aby można było tworzyć
i testować agentów. Wcześniej ta rola nosiła nazwę **Azure AI User**; jej identyfikator i podstawowe
uprawnienia pozostają bez zmian. Zobacz [Kontrola dostępu oparta na rolach w Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
jeśli podczas wdrażania zmiany nazwy portal nadal wyświetla starą nazwę.

### Konfiguracja zmiennych .env

Aby uruchomić przykłady kodu z tego kursu, musisz utworzyć `.env` plik 

Aby ułatwić sobie to zadanie, możesz skopiować udostępniony `.env.example` plik:

```bash
cp .env.example .env
``` 

Uzupełnij te ustawienia wdrożenia:

| Zmienna | Co oznacza | Gdzie znaleźć |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Adres punktu końcowego projektu **Foundry** kończący się na `/api/projects/<project>` | Portal Foundry → Twój projekt → **Przegląd** → *Punkty końcowe* |
| `FOUNDRY_MODEL` | Nazwa wdrożenia modelu, z którego korzystają agenci (na przykład `gpt-5.1`) | Portal Foundry → **Modele i punkty końcowe** |
| `FOUNDRY_CODING_MODEL` | Wdrożenie używane do programowania (domyślnie `gpt-5-codex`) | Ten sam projekt → **Modele i punkty końcowe** |

### Utwórz magazyn wektorowy pracowników

Agent pracowniczy, przepływ przekazywania zadań i Lekcja 3 korzystają z katalogu pracowników przechowywanego w
Microsoft Foundry **magazynie wektorowym**. Utwórz go raz i skopiuj wyświetlony identyfikator do pliku `.env`
jako `VECTOR_STORE_ID` (uruchom z katalogu głównego repozytorium, aby został użyty Twój `.env`):

```bash
python setup_vector_store.py
```

Oba sposoby konfiguracji przesyłają ten sam [`data/employees.md`](../data/employees.md) do nowego magazynu; uruchom tylko jeden z nich. Jeśli korzystasz z własnego konta magazynu, sprawdź [uprawnienia wyszukiwania plików](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), w tym **Storage Blob Data Contributor** wymagane do przesyłania plików.

### Uruchom przykład

Każdy agent uruchamia własny lokalny DevUI. Na przykład:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Otwórz `http://localhost:8090`. Jeśli DevUI poprosi o token bearer, wklej **lokalny token DevUI** z terminala, a nie swoje poświadczenia Azure ani GitHub. Zapytaj „Who manages the AI Engineering Team?” i porównaj odpowiedź z [`data/employees.md`](../data/employees.md). Zatrzymaj serwer, naciskając Ctrl+C. Użyj tego samego magazynu wektorowego w Lekcji 3; po ukończeniu kursu usuń magazyn i przesłany plik z projektu.

## Agenci w tej lekcji

Każdy przykład to samodzielny agent utworzony za pomocą Microsoft Agent Framework. Razem
realizują scenariusze zaprojektowane w [Lekcji 1](../lesson-1-agent-design/README.md):

| Przykład | Scenariusz z Lekcji 1 | Użyte narzędzie | Port |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Scenariusz 1 — wyszukiwanie pracowników | Hostowane w Foundry **wyszukiwanie plików** w magazynie wektorowym | 8090 |
| `task-recommendation-agent.py` | Scenariusz 2 — rekomendowanie zadań | **GitHub MCP** serwer (hostowane narzędzie MCP) | 8095 |
| `azure-learning-agent.py` | Scenariusz 3 — asystent programisty (badania) | **Microsoft Learn MCP** serwer (hostowane narzędzie MCP) | 8092 |
| `coding-agent.py` | Scenariusz 3 — asystent programisty (programowanie) | Bezpośrednio model programistyczny; bez narzędzia Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agent pomocniczy | Learn MCP + wnioskowanie | 8091 |
| `agent-orchestration.py` | Kieruje pytania dotyczące ludzi, nauki i programowania (nie wywołuje GitHub) | wielu agentów **przekazywanie zadań** koordynacja | 8094 |

Aby wypróbować przekazywanie zadań, uruchom `python lesson-2-agent-development/agent-orchestration.py` i otwórz port 8094. Zapytaj „Show me a Python example of an HTTP-triggered Azure Function”. Sprawdź, czy po wstępnej analizie zapytanie trafia do agenta edukacyjnego, który wyszukuje dokumentację, a następnie do agenta programistycznego, który tworzy fragment kodu. Przejrzyj wygenerowany kod, zanim go uruchomisz.

> **Uwaga dotycząca agenta rekomendującego zadania.** `task-recommendation-agent.py` wymaga
> `GITHUB_PERSONAL_ACCESS_TOKEN` w Twoim `.env` (utwórz go pod adresem
> <https://github.com/settings/personal-access-tokens/new>). Odczytuje ostatnie
> zatwierdzenia GitHub i otwarte zgłoszenia w określonym przez Ciebie repozytorium. Użyj krótkotrwałego tokenu o szczegółowym zakresie uprawnień, z dostępem tylko do odczytu do
> oraz uprawnieniami do **Contents** i **Issues** wyłącznie w wybranych repozytoriach.
> Agent przekazuje token do GitHub za pośrednictwem Foundry. Nie wklejaj go do DevUI.

Aby porównać tych agentów działających w procesie z wersjonowanym zasobem w Foundry, przejdź do przykładów dotyczących [zapisanych agentów promptowych i Microsoft Copilot harness](./saved-agents/README.md). Aby umożliwić użytkownikowi rozmowę z agentem zamiast wpisywania tekstu, zobacz [Lekcję 11: agenci głosowi](../lesson-11-voice-agents/README.md).

## Materiały

- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenci promptowi w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie z Microsoft Copilot harness z agentami promptowymi (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie Microsoft Copilot harness i odporność hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenci obsługiwani przez Microsoft Copilot harness w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z własnym silnikiem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola dostępu oparta na rolach w Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->