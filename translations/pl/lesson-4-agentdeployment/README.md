# Lekcja 4: Wdrażanie agentów za pomocą hostowanych agentów Microsoft Foundry + ChatKit

Ta lekcja pokazuje, jak wdrożyć agenta korzystającego z narzędzi w Microsoft Foundry jako hostowanego agenta oraz utworzyć frontend oparty na ChatKit do interakcji z nim.

## Architektura

Hostowany agent to **pojedynczy `DevOnboardingAgent`** (działający w `gpt-5.1`) odpowiadający na pytania związane z wdrażaniem nowych pracowników, korzystając z dwóch hostowanych narzędzi: narzędzia **Wyszukiwanie plików** działającego na magazynie wektorowym katalogu pracowników oraz narzędzia **Microsoft Learn MCP** Frontend React oparty na ChatKit komunikuje się z backendem FastAPI, który wywołuje agenta za pośrednictwem **interfejsu API Responses**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## Wymagania wstępne

1. **Projekt Microsoft Foundry** w regionie obsługującym hostowanych agentów i używane narzędzia
   (Przykładowym regionem w tym kursie jest North Central US; sprawdź [aktualną dostępność](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Interfejs wiersza polecenia platformy Azure** z uwierzytelnieniem (`az login`)
3. **Azure Developer CLI** (`azd`) z rozszerzeniem Microsoft Foundry — zalecanym do wdrożenia
4. **Python 3.13** dla środowiska uruchomieniowego hostowanego agenta (ChatKit obsługuje również Python 3.12), a także **Node.js 22.12+** dla Vite
5. Wdrożenie `gpt-5.1` i magazyn wektorowy katalogu pracowników **w tym samym projekcie**. W razie potrzeby użyj [skryptu konfigurującego magazyn wektorowy z kursu](../../../setup_vector_store.py) .
6. Rola **Menedżer projektu Foundry** do wdrożenia oraz odpowiedni dostęp do modelu i narzędzi dla tożsamości agenta. Zobacz [uprawnienia hostowanego agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Szybki start

> **Dlaczego hostowany agent?** Agent promptowy pozwala Foundry uruchamiać konfigurację modelu, instrukcji
> i obsługiwanych narzędzi; hostowany agent uruchamia własny kod i framework.
> W tym kursie zachowujemy kontrolę nad orkiestracją Microsoft Agent Framework, zależnościami i przyszłymi
> przekazaniami zadań, a Foundry zarządza hostingiem.
> Poniższe wdrożenie rozpoczyna się od pojedynczego agenta korzystającego z narzędzi, który pomaga we wdrażaniu nowych pracowników, a nie od pełnego przepływu pracy z wieloma agentami
> z lekcji 2–3.
> Wróć do [wyboru typu agenta w lekcji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> przed wybraniem środowiska uruchomieniowego dla własnego scenariusza.

### 1. Konfigurowanie zmiennych środowiskowych

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Wdrażanie hostowanego agenta

**Opcja A: Wdrożenie kodu źródłowego za pomocą `azd` (zalecane; nie jest wymagany Docker ani rejestr).** Rozpocznij od
`lesson-4-agentdeployment`. Manifest korzysta z istniejącego projektu i modelu; nie twórz
nowego projektu tylko po to, by uruchomić ten przykład. W wersji `azd` 1.40.2 i z `azure.ai.agents` 1.3.1
rozszerzeniem nieinteraktywny szkielet aplikacji w Pythonie domyślnie korzysta z wdrożenia kodu. Ten szablon
już je wybiera: `codeConfiguration` określa Python 3.13 i `main.py`. `azd deploy` przesyła
kod źródłowy do zdalnej kompilacji; nie **kompiluje** sąsiedniego pliku Dockerfile. Plik
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) wyklucza środowisko wirtualne, `.env` pliki
i inne lokalne artefakty z przesyłanych danych. Wdrożenia i wywołania mogą wiązać się z opłatami.

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

Użyj nowego katalogu docelowego dla `init`; późniejsze `azd` polecenia wykonuj i zmiany agenta wprowadzaj w tej
sklonowanej kopii. Użyj identyfikatora zasobu projektu **resource ID** dla `--project-id`, a nie jego punktu końcowego HTTPS API.
Wdrożenie odczytuje `azd` środowisko, **a nie** lekcję `.env`. Foundry wstrzykuje `FOUNDRY_PROJECT_ENDPOINT`;
manifest dostarcza wartości modelu i magazynu wektorowego. Poczekaj, aż wdrożona wersja zgłosi stan
**aktywna**, a następnie ustaw `HOSTED_AGENT_NAME` w lekcji `.env` na **nazwę wdrożonego agenta**
z `show`. Użycie nazwy agenta należącego do kogoś innego spowodowałoby utworzenie nowej wersji tego agenta.
Informacje o sprawdzaniu punktu końcowego, plików sesji i dzienników znajdziesz w sekcji [Obsługa wdrożonego hostowanego
agenta](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Zobacz [hosting z Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opcja B: Rejestracja własnego kontenera Linux.** Użyj istniejącego rejestru. Potrzebujesz uprawnień do przesyłania obrazów,
a tożsamość zarządzana projektu Foundry musi mieć rolę **AcrPull** (lub **Container Registry Repository
Reader** w rejestrze z włączonym modelem ABAC). Zobacz [wymagania i uprawnienia dotyczące kontenerów](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Ustaw `IMAGE_URI` w lekcji `.env` adres serwera logowania do rejestru, repozytorium i unikatowy tag.
Na podstawie `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry automatycznie aprowizuje każdą zarejestrowaną wersję. Opcjonalny [szablon Bicep rejestru](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
tworzy tylko ACR i grupę zasobów; nie konfiguruje Foundry ani nie przypisuje ról rejestru.

### 3. Uruchamianie backendu ChatKit

W **nowym terminalu w katalogu głównym repozytorium**:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Serwer wczytuje `../.env`. Odwiedź `http://127.0.0.1:8001/health` aby sprawdzić gotowość lokalną
bez wywoływania Foundry. Po wysłaniu wiadomości korzysta z tożsamości dewelopera i domyślnego wydania wskazanego agenta.
ChatKit przechowuje własny lokalny dziennik rozmów SQLite i wysyła ostatnie wiadomości
przy każdej turze.

### 4. Uruchamianie frontendu ChatKit

W kolejnym **nowym terminalu w katalogu głównym repozytorium**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Otwórz `http://localhost:3000`. Vite przekazuje żądania `/chatkit` do `127.0.0.1:8001`; jeśli zmienisz port
backendu, ustaw `BACKEND_URL` podczas uruchamiania Vite. Oba serwery to **lokalne demonstracje dla jednego użytkownika**.
Backend akceptuje `/chatkit` żądania tylko z dokładnego źródła przeglądarki
`http://localhost:3000` z typem zawartości `application/json` . Żądania bez nagłówka Origin,
`null`z innym nagłówkiem Origin lub z nagłówkiem Origin o innej wartości są odrzucane, w tym wywołania API z wiersza poleceń bez nagłówka Origin.
Te kontrole żądań przeglądarki nie stanowią uwierzytelniania.
Nie udostępniaj proxy ani backendu innym użytkownikom. W środowisku produkcyjnym potrzebne są uwierzytelnianie, kontekst magazynu właściwy dla użytkownika,
trasa tego samego źródła `/chatkit` oraz zarejestrowany publiczny adres `VITE_CHATKIT_API_DOMAIN_KEY`
na etapie kompilacji frontendu. Przeglądarka musi mieć również dostęp do CDN OpenAI ChatKit.

### 5. Testowanie aplikacji

Otwórz `http://localhost:3000` w przeglądarce i wypróbuj następujące zapytania:

**Wyszukiwanie pracowników:**
- „Jestem tu nowy! Czy ktoś pracował w Microsoft?”
- „Kto ma doświadczenie z Azure Functions?”

**Zasoby edukacyjne:**
- „Utwórz ścieżkę nauki dla Kubernetes”
- „Jakie certyfikaty warto zdobyć w dziedzinie architektury chmurowej?”

**Pomoc w programowaniu:**
- „Pomóż mi napisać kod w Pythonie, który łączy się z CosmosDB”
- „Pokaż, jak utworzyć funkcję platformy Azure”

**Pytania obejmujące dwa narzędzia:**
- „Zaczynam pracę jako inżynier chmury. Z kim warto nawiązać kontakt i czego powinienem się nauczyć?”

## Struktura projektu

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## Agent i jego narzędzia

Hostowany agent to **pojedynczy agent** (`DevOnboardingAgent`, zdefiniowany w `hosted-agent/main.py`) , który obsługuje trzy obszary wdrażania nowych pracowników. Zamiast orkiestracji oddzielnych podagentów udostępnia każdą funkcję jako narzędzie (lub polega bezpośrednio na modelu):

| Funkcja | Sposób obsługi | Narzędzie |
|-----------|------------------|------|
| **Wyszukiwanie pracowników i nawiązywanie kontaktów** | Hostowane w Foundry wyszukiwanie plików w magazynie wektorowym katalogu pracowników | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Nauka i szkolenia** | Serwer Microsoft Learn MCP (hostowane narzędzie MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Pomoc w programowaniu** | Obsługiwane bezpośrednio przez `gpt-5.1` model — bez zewnętrznego narzędzia | — |

Agent jest tworzony za pomocą `Agent(client=client, ...)` i udostępniany na porcie 8088 z użyciem
`ResponsesHostServer(agent).run()`. Adapter hosta obsługuje historię Responses; wewnętrzny klient modelu
nie przechowuje dodatkowo zduplikowanego dziennika rozmów.

> **Uwaga dotycząca projektu.** We wcześniejszych wersjach tej lekcji wykorzystywano `HandoffBuilder` przepływ pracy z wieloma agentami (Triage → agenci specjalistyczni). Dostarczony agent to pojedynczy agent korzystający z narzędzi, którego wdrożenie i działanie łatwiej zrozumieć w przypadku pytań i odpowiedzi związanych z wdrażaniem nowych pracowników. Przykłady orkiestracji wielu agentów i przekazywania zadań znajdziesz w lekcjach 2 i 3.

## Test dymny hostowanego agenta (Bramka CI)

Pomyślne wdrożenie hostowanego agenta dowodzi jedynie, że płaszczyzna sterowania zaakceptowała
definicję — nie **dowodzi** jednak, że agent rzeczywiście odpowiada. Brakująca zależność,
nieprawidłowe kierowanie do modelu lub wygasłe połączenie mogą sprawić, że agent będzie pozornie działać, ale nie odpowiadać.

W tej lekcji udostępniono lekki **test dymny** , który pełni funkcję szybkiej i niedrogiej kontroli po wdrożeniu. Wykorzystuje
akcję GitHub [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
do wysyłania żądań POST z promptami do punktu końcowego Foundry **Responses** agenta
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
i sprawdzania zwróconego tekstu. W kilka sekund wykrywa nieudane wdrożenia, regresje uwierzytelniania,
zmiany w prompcie systemowym i błędy obsługi wątków.

> Testy dymne **nie są** zamiennikiem pełnych ewaluacji z
> [lekcji 3](../lesson-3-agent-evals/README.md) — stanowią ich uzupełnienie. Testy dymne
> odpowiadają na pytanie: *"czy agent jest osiągalny, odpowiada i spełnia podstawowe oczekiwania dotyczące promptu?"*;
> ewaluacje odpowiadają na pytanie: *"jak dobra jest odpowiedź?"*. Uruchamiaj tę niedrogą kontrolę przy każdym wdrożeniu.

### Co jest testowane

Katalog znajduje się w [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
i sprawdza trzy obszary działania agenta, a także zgodność z promptem i obsługę wieloturowych rozmów:

| Test | Co weryfikuje |
|------|------------------|
| `reachability` | Agent odpowiada tekstem niepustym i związanym z tematem |
| `employee-search` | Odpowiedź z obszaru wyszukiwania plików jest poprawna `200` (odpowiedź zależy od danych) |
| `learning-path` | Odpowiedź z obszaru nauki nawiązuje do tematu i przedstawia ścieżkę nauki |
| `coding-assistance` | Odpowiedź z obszaru programowania zawiera kod w Pythonie |
| `prompt-adherence-offtopic` | Odpowiedź nie zawiera konkretnych terminów związanych z przepisami na ciasta; to wskaźnik zastępczy, a nie ocena jakości |
| `threading-turn-1/2` | Stan rozmowy jest zachowywany między turami za pomocą `previous_response_id` |

### Uruchamianie w CI

Przepływ pracy [weryfikacji kursu Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
sprawdza działanie kodu w Pythonie, kompilację frontendu, pakowanie wdrożenia i dokumentację bez konta platformy Azure. Zobacz
sekcję [Weryfikowanie przykładów](../README.md#validate-the-samples) zawierającą polecenia lokalne.
Test dymny połączony z platformą Azure jest osobnym zadaniem: w sekcji Actions wybierz **Weryfikacja kursu Foundry → Uruchom
przepływ pracy** w `main`, wybierz `hosted` i wskaż istniejącego agenta. Wysyłane prompty są płatne;
zadanie nie wdraża zasobów.

Skonfiguruj następujące **zmienne** i **sekrety** repozytorium na potrzeby zadania testu dymnego:

| Typ | Nazwa | Wartość |
|------|------|-------|
| Zmienna | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Zmienna | `HOSTED_AGENT_NAME` | Nazwa wdrożonego agenta (np. `dev-onboarding` — musi być zgodna z wdrożeniem) |
| Sekret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Tożsamość federacyjna OIDC dla `azure/login` |

Tożsamość uruchomieniowa musi mieć rolę **Foundry User** w zakresie **projektu Foundry** na potrzeby
operacji Responses i conversation w tym przykładzie. Wcześniej ta rola nosiła nazwę **Azure AI User**;
jej identyfikator pozostaje bez zmian. Podczas zmiany nazwy użyj identyfikatora roli:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Uruchamianie lokalne

Ten sam katalog testów możesz uruchomić przed wypchnięciem zmian. Uzyskaj token płaszczyzny danych z zakresem
`https://ai.azure.com/` i wskaż wdrożenie, z którym ma pracować program uruchamiający:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Kody wyjścia: `0` wszystkie testy zaliczone, `1` niezaliczone asercje, `2` błąd programu uruchamiającego (nieprawidłowy katalog testów / token).

## Co zostało zweryfikowane

Sprawdzone 10 grudnia 2026 r. w tymczasowym projekcie Microsoft Foundry z wdrożeniem `gpt-5.1` .

| Krok | Wynik |
|------|--------|
| `setup_vector_store.py` czeka na indeksowanie, a następnie agent odpowiada na pytania dotyczące katalogu pracowników | Uruchomiono na żywo |
| Uruchomienie hostowanego agenta lokalnie: ugruntowana w danych odpowiedź z katalogu i odpowiedź dotycząca programowania | Uruchomiono na żywo |
| Wdrożenie kodu źródłowego, opcja A, `show`, `doctor`, dwa wywołania w jednej sesji, które przywołują informacje z pierwszej tury | Uruchomiono na żywo z wcześniejszą kompilacją `azure.ai.agents` rozszerzenia (beta.22) oraz ponownie z użyciem `azd` 1.40.2 i `azure.ai.agents` 1.3.1 |
| Przypadki testowe `hosted-agent/tests/smoke-tests.json` wobec wdrożonego agenta | Pierwsze uruchomienie zaliczyło 6 z 7 testów, ponieważ agent odpowiedział na prośbę niezwiązaną z tematem. Instrukcje dotyczące zakresu w `main.py` zostały zaostrzone, a ponowne uruchomienie zaliczyło 7 z 7 testów w obu łańcuchach narzędzi |
| Backend ChatKit z wdrożonym agentem: odpowiedź przesyłana strumieniowo, odtworzenie konwersacji po ponownym uruchomieniu | Uruchomienie na żywo wyłącznie z wcześniejszą kompilacją rozszerzenia. Frontend został zbudowany, ale nie był obsługiwany w przeglądarce |
| `azd ai agent delete --force` | Uruchomienie na żywo; agent i jego wersje zostały usunięte |
| Testy offline (`hosted-agent` 2, `chatkit-server` 4), kompilacja kontenera i `/readiness` sonda | Testy i kompilacja kontenera przechodzą lokalnie; `/readiness` zwraca HTTP 200, a kontrola kondycji Dockera kończy się powodzeniem. Są one skonfigurowane jako kontrole CI dla pull requestów; przepisany przepływ pracy nie został jeszcze uruchomiony w GitHub |

**Nie uruchomiono:** Opcja B (`deploy.py` wypchnięcie obrazu do własnego rejestru i zarejestrowanie go), zadanie testowe GitHub Actions uruchamiane ręcznie oraz kompilacja kontenera w CI hostowanym przez GitHub.
ręczne zadanie testowe GitHub Actions oraz kompilacja kontenera w CI hostowanym przez GitHub.

## Rozwiązywanie problemów

### Agent nie odpowiada
- Sprawdź, czy hostowany agent został wdrożony i działa w Microsoft Foundry
- Sprawdź, czy `HOSTED_AGENT_NAME` jest zgodny z wdrożeniem i czy wersja **jest aktywna**

### Błędy magazynu wektorowego
- Upewnij się, że `VECTOR_STORE_ID` jest prawidłowo ustawione
- Sprawdź, czy magazyn wektorowy zawiera dane pracowników

### Błędy uwierzytelniania
- Uruchom `az login` aby odświeżyć poświadczenia
- Upewnij się, że masz dostęp do projektu Microsoft Foundry

## Zasoby

- [Hostowani agenci Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Przykłady samodzielnego hostowania OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Akcja GitHub do testów AI](https://github.com/marketplace/actions/ai-smoke-test)
- [Testowanie agentów Microsoft Foundry za pomocą GitHub Actions (artykuł na blogu)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Omówienie usługi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenci promptów w usłudze Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Używanie środowiska Microsoft Copilot z agentami promptów (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie dotyczące środowiska Microsoft Copilot i odporności hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenci obsługiwani przez środowisko Microsoft Copilot w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z własnym silnikiem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola dostępu oparta na rolach w Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Następne kroki

W przypadku **dedykowanego agenta testowego**, uruchom `azd ai agent show --output json` w zainicjowanej kopii
i przed uruchomieniem potwierdź nazwę `azd ai agent delete --force`. Spowoduje to usunięcie **wszystkich wersji**
i zakończenie sesji agenta. Usuń wszystkie testowe konwersacje, magazyn wektorowy katalogu pracowników
magazyn wektorowy **oraz osobno przesłany plik źródłowy** tylko jeśli utworzono je na potrzeby tego ćwiczenia.
Usuń utworzone obrazy. Dedykowaną laboratoryjną grupę
zasobów usuń dopiero po potwierdzeniu, że nie zawiera współdzielonych projektów, modeli ani danych. Zatrzymaj
serwery lokalne i usuń `chatkit-server/chatkit_onboarding.db` jeśli nie potrzebujesz już jego transkrypcji.

Agent działa na infrastrukturze zarządzanej przez Microsoft. Aby wdrożyć go w środowisku produkcyjnym dla przedsiębiorstwa —
kontrolując lokalizację przechowywania jego danych (suwerenność danych, sieć prywatną, własne usługi Azure:
Cosmos DB / Storage / AI Search) oraz nadzór nad jego narzędziami — przejdź do
**[Lekcja 5: Hostowani agenci w środowisku produkcyjnym](../lesson-5-hosted-agents-production/README.md)**, która
wyjaśnia kluczową różnicę między **Hosted Agents** a **Capability Hosts**.

Po wdrożeniu agenta możesz także [uruchamiać go zgodnie z harmonogramem za pomocą procedur](../lesson-10-routines/README.md)
(wersja zapoznawcza) oraz [monitorować go w środowisku produkcyjnym](../lesson-12-production-monitoring/README.md).
Aby blokować zmiany za pomocą testów dymnych i ewaluacji, a następnie wdrażać przetestowaną wersję, zobacz
[Lekcja 13: CI/CD dla agentów](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->