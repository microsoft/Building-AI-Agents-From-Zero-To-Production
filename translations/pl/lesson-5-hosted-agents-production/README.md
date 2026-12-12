# Lekcja 5: Hostowane agenty produkcyjne — pamięć masowa, pamięć i nadzór

W [Lekcji 4](../lesson-4-agentdeployment/README.md) wdrożono agenta Developer Onboarding
jako **hostowanego agenta Microsoft Foundry** i udostępniono go za pomocą interfejsu ChatKit. Ta
lekcja odpowiadała na pytanie *"jak wdrożyć agenta?"*. Ta lekcja odpowiada na kolejne pytania
dotyczące przedsiębiorstwa: **Gdzie są przechowywane dane mojego agenta? Kto nad nimi kontroluje? Jak spełnić wymagania dotyczące zgodności,
sieci i nadzoru?**

Najważniejszą koncepcją w tej lekcji jest różnica między **Hosted Agent** a
**Capability Host** — dwoma pojęciami, które łatwo pomylić, ale które rozwiązują zupełnie różne
problemy.

## Cele nauki

Po ukończeniu tej lekcji będziesz umieć:

- Wyjaśnić, co zapewnia **Hosted Agent** ( (wykonywanie zarządzane przez Microsoft) ) i czego **nie**.
- Wybrać, kto odpowiada za orkiestrację: agent promptowy, środowisko Microsoft Copilot **(wersja zapoznawcza)** w
  Foundry czy kod hostowanego agenta.
- Wyjaśnić, czym jest **Capability Host** i kiedy dokładnie jest potrzebny.
- Wybrać między **podstawową konfiguracją agenta** ((pamięć masowa zarządzana przez Microsoft)) a **standardową konfiguracją agenta**
  ((własne zasoby platformy Azure).).
- Zrozumieć, jak są utrwalane **historia konwersacji, przekazane pliki i magazyny wektorowe** oraz jak
  przekierować je do własnych usług Azure Cosmos DB, Azure Storage i Azure AI Search.
- Stosować mechanizmy nadzoru: suwerenność danych, sieć prywatną i **zatwierdzanie narzędzi Hosted MCP**.

---

## Wymagania wstępne

1. Ukończona [Lekcja 4](../lesson-4-agentdeployment/README.md) — wdrożono hostowanego agenta.
2. Projekt **Microsoft Foundry** oraz konto platformy Azure z uprawnieniami do tworzenia zasobów
   (Cosmos DB, Storage, Azure AI Search) i przypisywania ról w subskrypcji/oraz grupie zasobów.
3. **Azure CLI** z uwierzytelnioną sesją: `az login` (oraz `az account set --subscription <id>` jeśli masz
   więcej niż jedną subskrypcję).
4. Jeśli wykonasz opcjonalną procedurę aprowizacji, potrzebujesz **Azure CLI z Bicep** oraz limitu przydziału dla
   wybranego modelu, jednostki SKU i regionu. W tej lekcji nie trzeba instalować żadnych pakietów Pythona.

> Ta lekcja skupia się głównie na koncepcjach i płaszczyźnie sterowania. Możesz przeczytać ją w całości bez
> aprowizowania czegokolwiek, a następnie wykonać ćwiczenia praktyczne, gdy zechcesz skonfigurować
> konfigurację standardową.

---

## 1. Hostowane agenty: czym zarządza za Ciebie Foundry

Agent **Hosted Agent** to agent, którego *środowiskiem wykonawczym* w pełni zarządza Microsoft
Agent Service w Foundry. Po wdrożeniu hostowanego agenta (tak jak w Lekcji 4)Foundry zapewnia:

- **Moc obliczeniową** — środowisko uruchomieniowe wykonujące kod agenta i jego narzędzia.
- **Dobór mocy obliczeniowej** — Foundry zarządza przydzielaniem piaskownic; w Lekcji 4 `azure.yaml` żądania
  dotyczą procesora i pamięci każdej piaskownicy.
- **Tożsamość** — tożsamość zarządzaną agenta, dzięki której uwierzytelnia się on w Azure bez wpisów tajnych.
- **Obserwowalność** — śledzenie i telemetrię ((zob. sekcję o obserwowalności w Lekcji 3)).
- **Zarządzanie sesjami** — platforma zarządza sesjami hostowanych agentów. Wywołujący nadal muszą wskazać
  konwersację, połączyć odpowiedzi w łańcuch lub przekazać historię potrzebną w następnej turze.

> **Ważne:** Nie **musisz** konfigurować Capability Host tylko po to, by *uruchomić* agenta
> Hosted Agent. Hostowany agent działa od razu na infrastrukturze zarządzanej przez Microsoft.

> **Opcja hostowania (wersja zapoznawcza).** Domyślnie środowiskiem obliczeniowym zarządza również Foundry. Jeśli Twoja
> organizacja musi uruchamiać obciążenia agentów w ramach własnego klastra Kubernetes, Foundry może hostować
> ten sam agent kontenerowy w należącym do Ciebie klastrze **AKS**. W takim przypadku zarządzanie klastrem przechodzi na Ciebie
> i występują różnice w funkcjach. Zobacz [Lekcję 8](../lesson-8-hosted-agents-on-aks/README.md).

### Obsługa wdrożonego hostowanego agenta

W **katalogu wdrożenia zainicjowanym** w Lekcji 4 sprawdź wersję i jej wywoływalny
punkt końcowy. `show` informuje, czy wersja jest aktywna; `endpoint show` informuje, w jaki sposób klienci mogą
uzyskać do niej dostęp. Żadne z tych poleceń nie wysyła żądania do modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Użyj `agent_session_id` zwróconego przez `create` dla `SESSION_ID` poniższego (Bash). Ta sesja to
piaskownica odizolowana na poziomie maszyny wirtualnej, **a nie** transkrypcja. Zwykle pierwsze wywołanie tworzy ją automatycznie;
utwórz ją jawnie, jeśli przed pierwszym żądaniem musisz umieścić w niej plik.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` zwalnia działające zasoby obliczeniowe i zachowuje pliki zwykłej sesji; `delete` trwale
usuwa sesję i jej pliki. Żadna z tych operacji nie zastępuje usunięcia konwersacji Responses.
Foundry skaluje zasoby **dla każdej sesji,**, a nie repliki: przydział procesora i pamięci RAM z Lekcji 4 jest naliczany
za każdą aktywną piaskownicę, także w czasie bezczynności, aż do jej zawieszenia. Sprawdź [regionalną
dostępność i ceny hostowanych agentów](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
przed wyborem regionu wdrożenia. To ćwiczenie nie wymaga żadnych przełączników funkcji w wersji zapoznawczej.
Aby wywoływać agenta automatycznie według harmonogramu lub w reakcji na zdarzenie, zobacz [Lekcję 10: procedury](../lesson-10-routines/README.md) (wersja zapoznawcza).
Aby skonfigurować bramki oceny żądań ściągnięcia, testy dymne, wdrożenie etapowe i promocję, zobacz
[Lekcję 13: CI/i CD dla agentów](../lesson-13-agent-cicd/README.md).

---

## 2. Hostowany agent, agent promptowy czy środowisko Copilot?

W [Lekcji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)wybrano typ agenta
przed wyborem szczegółów wdrożenia. Agent **Hosted Agent** dotyczy *miejsca uruchamiania agenta,*, ale
wybór typu i środowiska wykonawczego określa również, **kto odpowiada za orkiestrację**. Hostowanie przez Foundry
nie oznacza, że Foundry definiuje przepływ sterowania Twoim kodem.

| Wybór w Foundry | Kto odpowiada za orkiestrację? | Co utrzymujesz | Wybierz, gdy |
|---|---|---|---|
| **Agent promptowy** | Foundry koordynuje skonfigurowany model i obsługiwane narzędzia | Wersjonowana definicja: model, instrukcje i narzędzia | Konfiguracja wystarcza do realizacji zadania |
| **Agent promptowy ze środowiskiem Microsoft Copilot (wersja zapoznawcza)** | Microsoft zarządza pętlą, narzędziami, umiejętnościami, obszarem roboczym piaskownicy i wbudowanym delegowaniem do podagentów | Definicja agenta promptowego oraz sprawdzone narzędzia i umiejętności | Potrzebujesz wieloetapowej pracy z narzędziami, umiejętnościami, plikami lub poleceniami bez zarządzania środowiskiem wykonawczym |
| **Hosted Agent** | Odpowiadasz za przepływ sterowania frameworka i aplikacji; Foundry zarządza hostowaniem | Kod, kontener, zależności, oprogramowanie pośredniczące i sposób odzyskiwania działania | Potrzebujesz własnego stanu, rozgałęzień, zatwierdzania przez człowieka, przekazywania zadań lub orkiestracji wielu agentów |

Środowisko jest **wyborem środowiska wykonawczego dla agenta promptowego,**, a nie kolejnym typem agenta. Agenty promptowe
ze środowiskiem lub bez niego są wywoływane za pośrednictwem interfejsu Responses API. Wybierz hostowanego agenta, jeśli
musisz zmienić framework, zależności lub model procesu, zamiast konfigurować
zarządzaną pętlę. Odporność na długotrwałe awarie w przypadku hostowanych agentów stała się ogólnie dostępna
**28 października 2026 r.**; Twoja aplikacja nadal wymaga punktów kontrolnych i ochrony przed powielaniem działań.
Samo zachowanie konwersacji nie włącza tej funkcji.

> **Ważne:** Środowisko Microsoft Copilot w Foundry jest w wersji **(zapoznawczej)**. Wybierz je tylko podczas
> tworzenia agenta; przełączenie istniejącego agenta nie jest obsługiwane. Używanie własnego modelu nie jest
> obsługiwane, a Microsoft nie zaleca tego środowiska w wersji zapoznawczej do produkcyjnych obciążeń.

Decyzję dotyczącą danych podejmuj oddzielnie. **Capability Hosts** nadal określają, gdzie znajdują się obsługiwane dane Agent Service,
niezależnie od wybranego typu agenta; nie wybierają silnika orkiestracji.
Obszar roboczy konwersacji środowiska Copilot nie zastępuje trwałego miejsca przechowywania wyników, a
Capability Host nie jest przełącznikiem umożliwiającym przekierowanie danych każdego pliku piaskownicy ani zewnętrznego narzędzia.
Sprawdź zasady przechowywania danych i zatwierdzania dla każdej połączonej usługi.

Copilot Studio oferuje również środowisko Microsoft Copilot obok standardowego środowiska.
Tworzenie za pomocą języka naturalnego **(w wersji zapoznawczej)**, umiejętności, hooki, natywny Interpreter kodu i pamięć
**(w wersji zapoznawczej)** mają własne zasady obsługi oraz rozliczanie według użycia za pomocą Copilot Credits.
Funkcja uaktualniania w Studio w wersji **(zapoznawczej)** tworzy nowego agenta w środowisku na podstawie standardowego agenta, zamiast
przełączać istniejącego agenta.
Nie przenoś ograniczeń wersji zapoznawczej ani założeń dotyczących rozliczeń z Foundry na inną platformę.

---

## 3. Hostowane agenty a Capability Hosts

**Hostowane agenty i Capability Hosts rozwiązują różne problemy.**

**Hostowane agenty** zapewniają środowisko wykonawcze zarządzane przez Microsoft, w tym moc obliczeniową, skalowanie,
tożsamość, obserwowalność i zarządzanie sesjami. Do uruchomienia hostowanego agenta **nie** potrzebujesz Capability Hosts
.

**Capability Hosts** są wymagane tylko wtedy, gdy chcesz, aby Agent Service korzystał z **należących do klienta
zasobów** zamiast pamięci masowej zarządzanej przez Microsoft. Jeśli odpowiada Ci domyślne
przechowywanie danych przez Microsoft, wyszukiwanie wektorowe i utrwalanie konwersacji, **konfiguracja Capability Host
nie jest wymagana.**

Jeśli Twoja organizacja wymaga **suwerenności danych, mechanizmów zgodności lub przechowywania danych we własnych zasobach
Azure Cosmos DB, Azure Storage Account i Azure AI Search,**, to
skonfiguruj Capability Hosts, aby połączyć Agent Service z tymi zasobami.
Wybierz ustawienia sieciowe niezależnie: sieć prywatna jest obsługiwana w konfiguracji podstawowej i standardowej,
z zastrzeżeniem [wymagań dotyczących sieci](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Jednym zdaniem:

> Agent **Hosted Agent** dotyczy *miejsca uruchamiania agenta,*. a **Capability Host** dotyczy *miejsca przechowywania
> danych agenta*.

| Zagadnienie | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Moc obliczeniowa / skalowanie / tożsamość | ✅ Zapewnione | — |
| Obserwowalność / śledzenie | ✅ Zapewniona | — |
| Zarządzanie konwersacjami i sesjami wątków | ✅ Zapewnione | Przekierowuje *do wybranej lokalizacji przechowywania* |
| Miejsce przechowywania historii konwersacji | Domyślnie zarządzane przez Microsoft | Twój Azure Cosmos DB |
| Miejsce przechowywania przesłanych plików | Domyślnie zarządzane przez Microsoft | Twoje konto Azure Storage |
| Miejsce przechowywania osadzeń wektorowych | Domyślnie zarządzane przez Microsoft | Twoja usługa Azure AI Search |
| Wymagane do uruchomienia agenta? | Tylko w przypadku wyboru typu hostowanego agenta | ❌ Nie — opcjonalne |
| Wymagane do zapewnienia suwerenności danych / Własna pamięć masowa? | ❌ Samodzielnie niewystarczające | ✅ Tak |

---

## 4. Podstawowa a standardowa konfiguracja agenta

W Foundry są dostępne dwie konfiguracje danych: **podstawowa** i **standardowa** konfiguracja agenta.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Kiedy pozostać przy konfiguracji podstawowej (bez Capability Host)

- Programowanie, prototypowanie i testowanie.
- Narzędzia wewnętrzne, w których pamięć masowa zarządzana przez Microsoft spełnia zasady przetwarzania danych.
- Chcesz najszybciej uruchomić działającego agenta przy minimalnej infrastrukturze.

### Kiedy potrzebujesz konfiguracji standardowej (Capability Hosts)

- **Suwerenność danych** — obsługiwane dane Agent Service muszą pozostać w Twojej subskrypcji platformy Azure i jej/regionie.
- **Kontrola zabezpieczeń** — musisz używać własnych kont pamięci masowej, baz danych i usług wyszukiwania.
- **Zgodność** — obowiązują Cię wymagania prawne lub organizacyjne dotyczące lokalizacji danych.

Sama sieć prywatna nie wymaga konfiguracji standardowej. Zarówno konfiguracja podstawowa, jak i standardowa obsługuje
własne sieci wirtualne; w konfiguracji standardowej obsługiwane dane agenta są dodatkowo przechowywane we własnych zasobach.

> **Zalecenie firmy Microsoft:** używaj *oddzielnych* kont/i projektów Foundry dla konfiguracji standardowej i
> podstawowej. Istniejące definicje agentów, pliki, konwersacje i magazyny wektorowe **nie są
> migrowane** po zmianie pamięci masowej. Nie eksperymentuj w działającym projekcie z Lekcji 4.

---

## 5. Jak działają Capability Hosts

Capability Host **to zasób podrzędny konfigurowany na** dwóch poziomach: **zakresów**: konto **Foundry**
i projekt **Foundry**. Informuje Agent Service, gdzie przechowywać i przetwarzać dane agenta:
historię konwersacji, przesłane pliki i magazyny wektorowe.

Najważniejsze są dwie zasady:

1. **Najpierw konto, potem projekt.** Nie można utworzyć hosta możliwości na poziomie projektu, jeśli wcześniej nie istnieje
   host możliwości na poziomie konta.
2. **Konfiguracja nie jest dziedziczona.** Agent Service faktycznie odczytuje **host możliwości** projektu, aby ustalić, których zasobów pamięci masowej,
   konwersacji/i/wektorowych ma używać. Połączenia na poziomie konta
   nie są *automatycznie* używane przez projekt — host możliwości projektu musi
   jawnie się do nich odwoływać.

### Połączenia wymagane w konfiguracji standardowej

Hosty możliwości odwołują się do **połączeń** (utworzonych w projekcie konta Foundry/i projekcie) wskazujących na
Twoje zasoby Azure:

| Właściwość hosta możliwości | Co przechowuje | Twój zasób platformy Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definicje agentów i historia konwersacji | Azure Cosmos DB |
| `storageConnections` | Przesłane pliki / pamięć obiektów blob | Azure Storage Account |
| `vectorStoreConnections` | Osadzenia wektorowe na potrzeby wyszukiwania/wyszukiwanie | Azure AI Search |
| `aiServicesConnections` *(opcjonalne)* | Twoje własne wdrożenia modeli | Azure OpenAI |

Każde połączenie musi zawierać `authType`, `category`, `target` (adres usługi **URL punktu końcowego,**, a nie
identyfikator zasobu,)oraz `metadata.ResourceId` (pełny identyfikator zasobu Azure;) w przeciwnym razie Agent Service
nie będzie w stanie odnaleźć zasobu w czasie wykonywania.

### Konfigurowanie hostów możliwości (płaszczyzna sterowania)

W nowym środowisku testowym użyj szablonu Bicep firmy Microsoft dla [konfiguracji standardowej](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Aprowizuje on usługi pamięci masowej lub nawiązuje z nimi połączenie, konfiguruje połączenia i przypisania ról
oraz tworzy hosty możliwości w wymaganej kolejności. Przed wdrożeniem zapoznaj się z parametrami szablonu **i**
wybierz obsługiwaną `gpt-5.1` wersję modelu i pojemność dla swojego regionu, zamiast
akceptować model domyślny; sprawdź też opcjonalne zasoby telemetrii. Mogą one generować opłaty
nawet jeśli nikt nie wywołuje agenta. W razie potrzeby użyj konfiguracji [sieci prywatnej](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
zamiast szablonu sieci publicznej.

Poniższe **Azure Resource Manager** żądania pokazują tylko hosty możliwości
zasobów; nie **tworzą** usług zaplecza, uprawnień ani połączeń. Najpierw
utwórz **konto** hosta możliwości i poczekaj na pomyślne utworzenie:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Następnie utwórz hosta możliwości **projektu** odwołującego się do Twoich połączeń:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Ważne ograniczenia:**
> - **Jeden host możliwości na zakres.** Drugi na tym samym poziomie zakresu zwróci `409 Conflict`.
> - **Brak aktualizacji.** Aby zmienić konfigurację, musisz **usunąć i utworzyć ponownie** hosta możliwości.
> - **Usunięcie jest nieodwracalne.** Usunięcie hosta możliwości odbiera agentom dostęp do plików,
>   konwersacji i magazynów wektorowych, do których miał dostęp.

### Sprawdź, czy działa

Po skonfigurowaniu przeprowadź testową konwersację i potwierdź, że:

- konwersacje pojawiają się w **Azure Cosmos DB**.
- przesłane pliki pojawiają się na **koncie Azure Storage**.
- dane wektorowe pojawiają się w **indeksie Azure AI Search**.

---

## 6. Zarządzanie pamięcią i kontekstem

„Zarządzanie sesjami” (to funkcja Hosted Agent) a „miejsce przechowywania wątków” (dotyczy
Capability Host) razem zapewniają agentowi **pamięć**:

- W przypadku **konwersacji** Foundry przechowuje uporządkowane elementy czatu. Możesz też używać interfejsu Responses API do
  łączenia wywołań za pomocą `previous_response_id`, tak jak w testach podstawowych z lekcji 4. To nie jest
  to samo co przechowywanie dowolnego stanu procesu ani zapamiętywanie wszystkich wcześniejszych czatów.
- W **konfiguracji podstawowej**, stan konwersacji wątku jest przechowywany w pamięci zarządzanej przez firmę Microsoft./W
- konfiguracji standardowej **ten sam stan jest zapisywany w**, Azure Cosmos DB **za pośrednictwem** — co zapewnia trwałą, przeszukiwalną historię konwersacji, pozostającą pod Twoją kontrolą.
  `threadStorageConnections` Wątek ChatKit z lekcji 4

to osobny rekord w bazie danych SQLite zaplecza. Jego **ostatnie elementy są odtwarzane przy następnym żądaniu. Capability Host** nie
przenosi tej **bazy danych, śladów, ruchu MCP ani danych z zewnętrznych narzędzi do Cosmos DB. Uwzględnij te kopie** oddzielnie podczas projektowania zasad przechowywania, dostępu i usuwania.
Pamięć długoterminowa
w wersji zapoznawczej

**Konwersacja pamięta jeden czat. Aby pamiętać fakty dotyczące użytkownika (z różnych konwersacji, użyj magazynu pamięci Foundry, omówionego w).** lekcji 14
7. Lista kontrolna ładu i zabezpieczeń
[Użyj tej listy kontrolnej, gdy przenosisz hostowanego agenta z etapu prototypu do środowiska produkcyjnego:](../lesson-14-memory-and-skills/README.md).

---

## Udokumentuj typ agenta i wybór środowiska uruchomieniowego

nie wdrażaj w środowisku produkcyjnym środowisk uruchomieniowych w wersji zapoznawczej, takich jak

- [ ] **środowisko Microsoft Copilot;** w wersji zapoznawczej
      w Foundry. **(Wybierz konfigurację podstawową lub standardową)** na podstawie pytań z §4 — udokumentuj tę decyzję.
- [ ] **Suwerenność danych** jeśli jest wymagana, skonfiguruj Capability Hosts tak, aby historia konwersacji
- [ ] **Cosmos DB:** , pliki
      (Storage), a dane wektorowe (AI Search)pozostawały w Twojej subskrypcji (i regionie.) Sieć prywatna/wybierz obsługiwaną konfigurację sieci wirtualnej BYO dla konfiguracji podstawowej lub
- [ ] **standardowej i przeanalizuj zależności wychodzące, zamiast zakładać, że cały ruch narzędzi pozostaje:** w Twojej sieci.
      RBAC
      przyznawaj minimalne wymagane uprawnienia. Tworzenie hostów możliwości wymaga roli
- [ ] **Contributor:** na **koncie Foundry; przypisywanie dostępu do zasobów Azure wymaga roli** User Access Administrator
      lub **Owner**
      Zarządzanie narzędziami Hosted MCP **sprawdź każdy serwer MCP, z którym agent może się łączyć, i ustaw**.
- [ ] **tryb zatwierdzania:** zob. §8
      **. Nigdy nie udostępniaj agentowi produkcyjnemu niesprawdzonego narzędzia zewnętrznego.** (Obserwowalność)potwierdź, że śledzenie
- [ ] **telemetryczne jest włączone:** na lekcji 3/aby móc audytować wywołania narzędzi. (Koszt) zasoby BYO
- [ ] **Cosmos DB, AI Search, Storage:** są rozliczane w ramach (Twojej) subskrypcji — *dobierz ich rozmiar i monitoruj je. W konfiguracji podstawowej magazyn jest częścią usługi zarządzanej.* 8. Narzędzia Hosted MCP i przepływy zatwierdzania
      Agent wdrażania dla deweloperów z lekcji 4 już korzysta z narzędzia

---

## Hosted MCP

— serwera Microsoft Learn MCP **— dodanego za pomocą:** Model Context Protocol
[MCP](https://learn.microsoft.com/en-us/training/support/mcp) to otwarty standard, który pozwala agentowi odnajdywać narzędzia zewnętrzne i wywoływać je za pośrednictwem jednolitego interfejsu.

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Narzędzia Hosted MCP **pozwalają Foundry wywoływać serwer MCP w imieniu agenta. W środowisku produkcyjnym znaczenie mają dwa mechanizmy zarządzania: (— określa, czy człowiek)** wywołujący musi zatwierdzić każde wywołanie narzędzia.
sprawdza się w przypadku zaufanego serwera tylko do odczytu, takiego jak Microsoft Learn. **W przypadku serwerów, które mogą** zapisywać dane
lub uzyskiwać dostęp do wrażliwych systemów, wymagaj zatwierdzenia, aby wywołanie zostało

- **`approval_mode`** sprawdzone przed wykonaniem. To jest Twój/przepływ zatwierdzania
  - `never_require` Ograniczanie listy dozwolonych serwerów
  - — łącz się wyłącznie ze sprawdzonymi i zaufanymi serwerami MCP. Traktuj adres **URL** tak jak każdą inną zależność produkcyjną.
    Ćwiczenie projektowe **zmień na papierze zasady na**.
- **. Gdzie wyświetlisz** nazwę narzędzia i argumenty, uwierzytelnisz osobę zatwierdzającą oraz przekażesz jej decyzję o zatwierdzeniu lub odrzuceniu
  z powrotem agentowi? Adapter ChatKit w wersji tekstowej z lekcji 4

> **nie:** obsługuje tej wymiany w obie strony; `always_require`sama zmiana flagi nie utworzy interfejsu potwierdzenia.
> Co zweryfikowano
> Sprawdzono 10 grudnia 2026 r. przy użyciu **1.40.2 i** 1.3.1 w tymczasowym
> projekcie Microsoft Foundry, z agentem z lekcji 4.

---

## Uruchomiono na żywo

oraz `azd` Uruchomiono na żywo za pośrednictwem SDK, a nie interfejsu wiersza poleceń `azure.ai.agents` tworzenie, wyświetlanie listy i wyświetlanie szczegółów sesji. Opóźnienia logowania na
maszynie testowej powodowały sporadyczne niepowodzenia równoważnych wywołań

- **i:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` , dlatego `delete --force`.
- **dokładne polecenia opisane w sekcji:** Obsługa wdrożonego hostowanego agenta
  nie zostały `azd ai agent sessions create`, `list` zweryfikowane na żywo dla tych trzech podpoleceń `show` choć są dostępne w pomocy interfejsu wiersza poleceń
  Nie uruchomiono [konfiguracji standardowej z Capability Hosts](#operate-a-deployed-hosted-agent) z sekcji 3–5
  , magazynu BYO ani listy kontrolnej ładu. Potraktuj te sekcje jako wskazówki projektowe i sprawdź każde polecenie na powiązanej stronie (Learn).
- **przed uruchomieniem go w swoim środowisku.:** Ćwiczenia praktyczne (Sklasyfikuj scenariusz)W każdym z poniższych przypadków zdecyduj, czy wybrać
  konfigurację podstawową
  czy

---

## standardową

1. **i uzasadnij wybór:.** a *demonstracja na hackathonie,* b *asystent wdrażania pracowników w służbie zdrowia, przetwarzający dane osobowe,* c
   (wewnętrzny) bot z odpowiedziami na często zadawane pytania, (d) agent bankowy, który musi przechowywać wszystkie dane w regionie. (Zmapuj magazyny danych) W przypadku agenta z lekcji 4 wskaż, która właściwość hosta możliwości przechowywałaby
   jego (a) historię czatu,
2. **b.** przesłane pliki pracowników,
   c (osadzenia wektorowe.) Zaprojektuj przepływ zatwierdzania (Dodaj do agenta hipotetyczne narzędzie MCP „utwórz zgłoszenie Jira”.) Czego (użyjesz i dlaczego?) Kompromis kosztowy
3. **Napisz dwa lub trzy zdania o skutkach kosztowych przejścia z konfiguracji podstawowej.** na standardową w przypadku agenta o dużym ruchu.
   Sklasyfikuj scenariusz: agent oparty na promptach, agent oparty na promptach + środowisko Copilot czy hostowany agent `approval_mode` Wybierz rozwiązanie dla
4. **a.** bota FAQ korzystającego z obsługiwanych narzędzi wyszukiwania,
   b
5. **eksperymentu dostępnego tylko w wersji zapoznawczej, który bada.**
   pliki za pomocą umiejętności i poleceń powłoki, oraz (c) produkcyjnego przepływu wdrażania pracowników z niestandardowym (oprogramowaniem pośredniczącym, zatwierdzaniem i przekazywaniem zadań specjalistom. Wyjaśnij, kto odpowiada za orkiestrację i dlaczego) środowisko Microsoft Copilot
   w wersji zapoznawczej (w Foundry nie nadaje się do zastosowań produkcyjnych.) Zasoby
   Szablon Bicep dla konfiguracji standardowej i wymagania wstępne
   Capability hosts — Microsoft Foundry **(Konfiguracja agenta standardowego)** wbudowana gotowość do użytku w przedsiębiorstwie

---

## Korzystanie z własnych zasobów

- [Konfigurowanie środowiska agenta](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [konfiguracja podstawowa i standardowa](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Konfigurowanie sieci prywatnej dla Foundry Agent Service (Dodawanie połączenia do projektu)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Serwer Microsoft Learn MCP](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Model Context Protocol (Omówienie Foundry Agent Service)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Agenci oparci na promptach w Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Korzystanie ze środowiska Microsoft Copilot z agentami opartymi na promptach](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [w wersji zapoznawczej](https://learn.microsoft.com/training/support/mcp)
- [Ogłoszenie środowiska Microsoft Copilot i odporność hostowanych agentów](https://modelcontextprotocol.io/)
- [Agenci korzystający ze środowiska Microsoft Copilot w Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Porównanie agentów deklaratywnych i agentów z niestandardowym aparatem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Integracja Microsoft Agent Framework z Foundry Agent Service (Odporność długotrwałych hostowanych agentów)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Opcje sieciowe dla Foundry Agent Service](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Hostowany agent we własnym klastrze AKS](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [w wersji zapoznawczej](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [— zob.](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [lekcję 8](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Środowiska wykonawcze w Copilot Studio](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Przejście na środowisko Microsoft Copilot w Copilot Studio (w wersji zapoznawczej)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) Czyszczenie [Jeśli aprowizowano dedykowane środowisko laboratoryjne, sprawdź jego zasoby i po zakończeniu usuń](../lesson-8-hosted-agents-on-aks/README.md)
- [grupę zasobów laboratorium. Usunięcie samego agenta nie zatrzymuje naliczania opłat za jego zasoby BYO](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [wyszukiwania, bazy danych, magazynu ani monitorowania. Nie usuwaj zasobów współdzielonych. (Poprzednia)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Lekcja 4 — Wdrażanie agenta:** Następna
Lekcja 6 — Zestaw narzędzi Microsoft
Poprzednia

**Lekcja 4 — Wdrażanie agenta:** [Następna](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Lekcja 6 — Zestaw narzędzi Microsoft:** [Zestaw narzędzi Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->