# Lekcja 4: Wdrażanie agentów hostowanych w Microsoft Foundry + ChatKit

Ta lekcja pokazuje, jak wdrożyć agenta korzystającego z narzędzi w Microsoft Foundry jako hostowanego agenta oraz utworzyć frontend oparty na ChatKit do interakcji z nim.

## Architektura

Hostowany agent to **pojedynczy `DevOnboardingAgent`** (działający na `gpt-5.1`) który odpowiada na pytania dotyczące wdrażania nowych pracowników, korzystając z dwóch hostowanych narzędzi: **wyszukiwania plików** narzędzia w magazynie wektorowym katalogu pracowników oraz narzędzia **Microsoft Learn MCP** Frontend React oparty na ChatKit komunikuje się z backendem FastAPI, który wywołuje agenta za pośrednictwem interfejsu **Responses API**.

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
   (W przykładzie kursu użyto regionu North Central US; sprawdź [bieżącą dostępność](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** z uwierzytelnieniem (`az login`)
3. **Azure Developer CLI** (`azd`) z rozszerzeniem Microsoft Foundry, zalecanym do wdrażania
4. **Python 3.13** dla środowiska uruchomieniowego hostowanego agenta (ChatKit obsługuje również Python 3.12), a **Node.js 22.12+** dla Vite
5. A `gpt-5.1` wdrożenie i magazyn wektorowy katalogu pracowników **w tym samym projekcie**. W razie potrzeby użyj [skryptu konfiguracyjnego magazynu wektorowego z kursu](../../../setup_vector_store.py) .
6. Rola **Foundry Project Manager** do wdrażania oraz odpowiedni dostęp do modelu i narzędzi dla tożsamości agenta. Zobacz [uprawnienia hostowanego agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## Szybki start

> **Dlaczego hostowany agent?** Agent promptów pozwala Foundry uruchamiać konfigurację modelu, instrukcji
> i obsługiwanych narzędzi; hostowany agent uruchamia własny kod i framework.
> W tym kursie zachowujemy kontrolę nad orkiestracją Microsoft Agent Framework, zależnościami i przyszłymi
> przekazaniami zadań, a Foundry zarządza hostingiem.
> Poniższe wdrożenie rozpoczyna się od pojedynczego agenta wdrażania nowych pracowników korzystającego z narzędzi, a nie od pełnego przepływu pracy z wieloma agentami
> z lekcji 2–3.
> Przeczytaj ponownie [Wybór typu agenta w lekcji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> zanim wybierzesz środowisko uruchomieniowe dla własnego scenariusza.

### 1. Konfigurowanie zmiennych środowiskowych

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. Wdrażanie hostowanego agenta

**Opcja A: Wdrażanie kodu źródłowego za pomocą `azd` (zalecane; nie jest wymagany Docker ani rejestr).** Rozpocznij od
`lesson-4-agentdeployment`. Manifest używa istniejącego projektu i modelu; nie twórz
nowego projektu tylko po to, aby uruchomić ten przykład. W wersji `azd` 1.40.2 i z rozszerzeniem `azure.ai.agents` 1.3.1
nieinteraktywny szkielet projektu Python domyślnie wdraża kod. W tym przypadku szablon
już wybiera tę opcję: `codeConfiguration` określa Python 3.13 i `main.py`. `azd deploy` przesyła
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

Użyj nowego katalogu docelowego dla `init`; późniejsze `azd` polecenia uruchamiaj, a zmiany agenta wprowadzaj w tej
zainicjowanej kopii. Użyj identyfikatora zasobu **projektu** dla `--project-id`, a nie jego punktu końcowego HTTPS API.
Wdrożenie odczytuje `azd` środowisko, **a nie** lekcję `.env`. Foundry wstrzykuje `FOUNDRY_PROJECT_ENDPOINT`;
wartości modelu i magazynu wektorowego z manifestu. Poczekaj, aż Twoja wersja zgłosi stan
**aktywny**, a następnie ustaw `HOSTED_AGENT_NAME` w lekcji `.env` na **nazwę wdrożonego agenta**
z `show`. Ponowne użycie nazwy agenta należącej do kogoś innego spowoduje utworzenie jego wersji.
Informacje o inspekcji punktu końcowego, plików sesji i dzienników znajdziesz w sekcji [Obsługa wdrożonego hostowanego
agenta](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
Zobacz [hosting za pomocą Agent Framework](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**Opcja B: Rejestrowanie własnego kontenera Linux.** Użyj istniejącego rejestru. Potrzebujesz uprawnień do wypychania obrazów,
a tożsamość zarządzana projektu Foundry musi mieć rolę **AcrPull** (lub **Container Registry Repository
Reader** w rejestrze z włączoną kontrolą dostępu opartą na atrybutach (ABAC)). Zobacz [wymagania i uprawnienia dotyczące kontenera](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
Ustaw `IMAGE_URI` w lekcji `.env` na adres logowania rejestru, repozytorium i unikatowy tag.
Z poziomu `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry automatycznie aprowizuje każdą zarejestrowaną wersję. Opcjonalny plik [Bicep dla rejestru](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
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

Serwer wczytuje `../.env`. Odwiedź `http://127.0.0.1:8001/health` , aby sprawdzić gotowość lokalnego serwera
bez wywoływania Foundry. Po wysłaniu wiadomości używa tożsamości dewelopera i domyślnej wersji agenta o podanej nazwie.
ChatKit przechowuje własny lokalny transkrypt SQLite i wysyła ostatnie wiadomości
wraz z każdą turą.

### 4. Uruchamianie frontendu ChatKit

W kolejnym **nowym terminalu w katalogu głównym repozytorium**:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

Otwórz `http://localhost:3000`. Vite przekazuje żądania proxy `/chatkit` do `127.0.0.1:8001`; jeśli zmienisz
port backendu, ustaw `BACKEND_URL` podczas uruchamiania Vite. Oba serwery to **lokalne wersje demonstracyjne dla jednego użytkownika**.
Nie udostępniaj proxy ani backendu innym użytkownikom. W środowisku produkcyjnym potrzebne są uwierzytelnianie, kontekst magazynu przypisany do użytkownika,
trasa tego samego źródła `/chatkit` oraz zarejestrowany publiczny `VITE_CHATKIT_API_DOMAIN_KEY`
podczas kompilacji frontendu. Przeglądarka musi mieć też dostęp do CDN OpenAI ChatKit.

### 5. Testowanie aplikacji

Otwórz `http://localhost:3000` w przeglądarce i wypróbuj następujące zapytania:

**Wyszukiwanie pracowników:**
- „Niedawno tu dołączyłem! Czy ktoś pracował w Microsoft?”
- „Kto ma doświadczenie z Azure Functions?”

**Materiały do nauki:**
- „Utwórz ścieżkę nauki dotyczącą Kubernetes”
- „Jakie certyfikaty warto zdobyć w zakresie architektury chmurowej?”

**Pomoc w programowaniu:**
- „Pomóż mi napisać kod w Pythonie do łączenia się z CosmosDB”
- „Pokaż, jak utworzyć Azure Function”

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

| Możliwość | Sposób obsługi | Narzędzie |
|-----------|------------------|------|
| **Wyszukiwanie pracowników i nawiązywanie kontaktów** | hostowane przez Foundry wyszukiwanie plików w magazynie wektorowym katalogu pracowników | `client.get_file_search_tool(vector_store_ids=[...])` |
| **Nauka i szkolenia** | serwer Microsoft Learn MCP (hostowane narzędzie MCP) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| **Pomoc w programowaniu** | Obsługiwane bezpośrednio przez `gpt-5.1` model — bez zewnętrznego narzędzia | — |

Agent jest tworzony za pomocą `Agent(client=client, ...)` i udostępniany na porcie 8088 przy użyciu
`ResponsesHostServer(agent).run()`. Adapter hosta obsługuje historię Responses; wewnętrzny klient modelu
nie przechowuje dodatkowo zduplikowanego transkryptu.

> **Uwaga dotycząca projektu.** We wcześniejszych wersjach tej lekcji używano `HandoffBuilder` przepływu pracy z wieloma agentami (Triage → specjaliści). Dostarczony agent to pojedynczy agent korzystający z narzędzi, którego wdrożenie i działanie łatwiej zrozumieć w przypadku pytań związanych z wdrażaniem pracowników. Przykłady orkiestracji wielu agentów i przekazywania zadań znajdziesz w lekcjach 2 i 3.

## Testy dymne hostowanego agenta (Brama CI)

Pomyślne wdrożenie hostowanego agenta potwierdza jedynie, że płaszczyzna sterowania zaakceptowała
definicję — nie **dowodzi** to, że agent rzeczywiście odpowiada. Brakująca zależność,
błędne kierowanie do modelu lub wygasłe połączenie mogą sprawić, że agent będzie działał pozornie poprawnie, ale nie będzie odpowiadał.

W tej lekcji udostępniono lekki **test dymny,** który pełni funkcję szybkiej i niedrogiej kontroli po wdrożeniu.
Używa on [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action do wysyłania żądań POST z promptami do punktu końcowego Foundry **Responses** agenta
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
i sprawdzania zwróconego tekstu. W ciągu kilku sekund wykrywa nieudane wdrożenia, regresje uwierzytelniania,
zmiany promptu systemowego i problemy z obsługą wątków.

> Testy dymne **nie są** zamiennikiem pełnych ewaluacji z
> [lekcji 3](../lesson-3-agent-evals/README.md) — uzupełniają je. Testy dymne
> odpowiadają na pytanie: *"czy agent jest osiągalny, odpowiada i spełnia podstawowe oczekiwania dotyczące promptu?"*;
> ewaluacje odpowiadają na pytanie: *"jak dobra jest odpowiedź?"*. Uruchamiaj niedrogą kontrolę przy każdym wdrożeniu.

### Co jest testowane

Katalog znajduje się w [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
i obejmuje trzy obszary działania agenta, przestrzeganie promptu oraz obsługę wielu tur:

| Test | Co sprawdza |
|------|------------------|
| `reachability` | Agent zwraca niepusty tekst dotyczący tematu |
| `employee-search` | Odpowiedź w obszarze wyszukiwania plików jest poprawna `200` (odpowiedź zależy od danych) |
| `learning-path` | Odpowiedź w obszarze nauki powtarza temat i ma formę ścieżki |
| `coding-assistance` | Odpowiedź w obszarze programowania zawiera kod w Pythonie |
| `prompt-adherence-offtopic` | Odpowiedź nie zawiera konkretnych określeń związanych z przepisem na ciasto; to test zastępczy, a nie ewaluacja jakości |
| `threading-turn-1/2` | Stan konwersacji jest zachowywany między turami za pomocą `previous_response_id` |

### Uruchamianie w CI

Przepływ pracy [walidacji kursu Foundry](../../../.github/workflows/smoke-test-hosted-agent.yml)
sprawdza działanie Pythona, kompilację frontendu, pakowanie wdrożenia i dokumentację bez konta
Azure. Zobacz [Walidacja przykładów](../README.md#validate-the-samples) , aby poznać polecenia lokalne.
Test dymny wymagający połączenia z Azure jest oddzielny: w Actions wybierz **Foundry course validation → Run
workflow** dla `main`, wybierz `hosted` i wskaż istniejącego agenta. Wysyłane prompty są płatne;
nie powoduje to wdrożenia zasobów.

Skonfiguruj następujące **zmienne** repozytorium i **sekrety** dla zadania testu dymnego:

| Rodzaj | Nazwa | Wartość |
|------|------|-------|
| Zmienna | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| Zmienna | `HOSTED_AGENT_NAME` | Nazwa wdrożonego agenta (np. `dev-onboarding` — musi odpowiadać wdrożeniu) |
| Sekret | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | Tożsamość federacyjna OIDC dla `azure/login` |

Tożsamość runnera wymaga roli **Foundry User** w zakresie **projektu Foundry** dla
operacji Responses i konwersacji w tym przykładzie. Ta rola była wcześniej nazywana **Azure AI User**;
jej identyfikator pozostał bez zmian. Podczas zmiany nazwy użyj identyfikatora roli:

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### Uruchamianie lokalne

Ten sam katalog testów możesz uruchomić przed wypchnięciem zmian. Uzyskaj token płaszczyzny danych o zakresie
`https://ai.azure.com/` i wskaż runnerowi wdrożenie:

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

Kody zakończenia: `0` wszystkie testy zaliczone, `1` niepowodzenie asercji, `2` błąd runnera (nieprawidłowy katalog testów / token).

## Co zostało zweryfikowane

Testy przeprowadzono 10 grudnia 2026 r. w tymczasowym projekcie Microsoft Foundry z wdrożeniem `gpt-5.1` .

| Etap | Wynik |
|------|--------|
| `setup_vector_store.py` czeka na indeksowanie, po czym agent odpowiada na pytania dotyczące katalogu pracowników | Test na żywo |
| Uruchomienie hostowanego agenta na żywo: ugruntowana odpowiedź z katalogu oraz odpowiedź dotycząca programowania | Test na żywo |
| Wdrożenie kodu źródłowego — opcja A, `show`, `doctor`, dwa wywołania w jednej sesji, z przypomnieniem sobie pierwszej tury | Test na żywo z wcześniejszą kompilacją rozszerzenia `azure.ai.agents` rozszerzenia (beta.22) oraz ponownie z `azd` 1.40.2 i `azure.ai.agents` 1.3.1 |
| Przypadki testowe dymne w `hosted-agent/tests/smoke-tests.json` wobec wdrożonego agenta | Pierwsze uruchomienie zaliczyło 6 z 7 testów, ponieważ agent odpowiedział na prośbę niezwiązaną z tematem. Instrukcje określające zakres w `main.py` zostały doprecyzowane, a powtórzone testy zaliczyły się w komplecie (7 z 7) w obu zestawach narzędzi |
| Backend ChatKit z wdrożonym agentem: odpowiedź strumieniowa, odtworzenie konwersacji po ponownym uruchomieniu | Test na żywo wyłącznie ze wcześniejszą kompilacją rozszerzenia. Frontend został zbudowany, ale nie testowano go w przeglądarce |
| `azd ai agent delete --force` | Test na żywo; agent i jego wersje zostały usunięte |
| Testy offline (`hosted-agent` 2, `chatkit-server` 4), kompilacja kontenera i `/readiness` sonda | Testy i kompilacja kontenera przechodzą lokalnie; `/readiness` zwraca HTTP 200, a kontrola kondycji Dockera przechodzi pomyślnie. Są one skonfigurowane jako kontrole CI dla pull requestów; przepisany przepływ pracy nie został jeszcze uruchomiony w GitHub |

**Nie uruchomiono:** Opcja B (`deploy.py` wypchnięcie obrazu do własnego rejestru i zarejestrowanie go),
ręczne zadanie testu dymnego GitHub Actions oraz kompilacja kontenera w CI hostowanym przez GitHub.

## Rozwiązywanie problemów

### Agent nie odpowiada
- Sprawdź, czy hostowany agent jest wdrożony i działa w Microsoft Foundry
- Sprawdź, czy `HOSTED_AGENT_NAME` jest zgodne z wdrożeniem oraz czy wersja wydania jest **aktywna**

### Błędy magazynu wektorowego
- Upewnij się, że `VECTOR_STORE_ID` jest ustawione poprawnie
- Sprawdź, czy magazyn wektorowy zawiera dane pracowników

### Błędy uwierzytelniania
- Uruchom `az login` aby odświeżyć poświadczenia
- Upewnij się, że masz dostęp do projektu Microsoft Foundry

## Materiały

- [Hostowani agenci Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Przykłady samodzielnie hostowanego OpenAI ChatKit](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [Akcja GitHub AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
- [Test dymny agentów Microsoft Foundry za pomocą GitHub Actions (wpis na blogu)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenci promptów w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Używanie środowiska Microsoft Copilot z agentami promptów (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie dotyczące środowiska Microsoft Copilot i odporności hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenci obsługiwani przez środowisko Microsoft Copilot w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z niestandardowym mechanizmem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Kontrola dostępu oparta na rolach w Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## Następne kroki

W przypadku **dedykowanego agenta testowego**, uruchom `azd ai agent show --output json` w zainicjowanej kopii
i przed uruchomieniem potwierdź nazwę `azd ai agent delete --force`. Spowoduje to usunięcie **wszystkich wersji**
i zakończenie sesji agenta. Usuń wszystkie testowe konwersacje, magazyn wektorowy katalogu pracowników
oraz **osobno przesłany do niego plik źródłowy** tylko jeśli utworzono je na potrzeby tego ćwiczenia.
Usuń utworzone obrazy. Usuń dedykowaną grupę zasobów laboratorium
dopiero po sprawdzeniu, że nie zawiera żadnych współdzielonych projektów, modeli ani danych. Zatrzymaj
serwery lokalne i usuń `chatkit-server/chatkit_onboarding.db` jeśli nie potrzebujesz już jego transkrypcji.

Agent działa w infrastrukturze zarządzanej przez Microsoft. Aby wdrożyć go w środowisku produkcyjnym przedsiębiorstwa —
kontrolując miejsce przechowywania jego danych (suwerenność danych, sieć prywatna, korzystanie z własnych zasobów Azure:
Cosmos DB / Storage / AI Search) oraz zarządzanie jego narzędziami — przejdź do
**[Lekcja 5: Hostowani agenci w środowisku produkcyjnym](../lesson-5-hosted-agents-production/README.md)**, która
wyjaśnia kluczową różnicę między **Hostowanymi agentami** a **Hostami możliwości.**.

Po wdrożeniu agenta możesz także [uruchamiać go według harmonogramu za pomocą procedur](../lesson-10-routines/README.md)
(wersja zapoznawcza) oraz [monitorować go w środowisku produkcyjnym](../lesson-12-production-monitoring/README.md).
Aby blokować zmiany za pomocą testów dymnych i ewaluacji, a następnie wdrażać przetestowaną wersję, zobacz
[Lekcja 13: CI/CD dla agentów](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->