# Lekcja 5: Hostowani agenci w środowisku produkcyjnym — pamięć masowa, pamięć i nadzór

W [Lekcji 4](../lesson-4-agentdeployment/README.md) wdrożono agenta Developer Onboarding
jako **hostowanego agenta Microsoft Foundry** i umieszczono przed nim frontend ChatKit. Ta
lekcja odpowiadała na pytanie *"jak wdrożyć agenta?"*. Ta lekcja odpowiada na kolejne pytania
w przedsiębiorstwie: **Gdzie są przechowywane dane mojego agenta? Kto nad nimi sprawuje kontrolę? Jak spełnić wymagania dotyczące zgodności,
sieci i nadzoru?**

Najważniejszą koncepcją w tej lekcji jest różnica między **agentem hostowanym** a
**hostem możliwości** — dwoma pojęciami, które łatwo pomylić, ale które rozwiązują zupełnie różne
problemy.

## Cele nauki

Po ukończeniu tej lekcji będziesz umieć:

- Wyjaśnić, co zapewnia **agent hostowany** — (zarządzane przez Microsoft środowisko uruchomieniowe) — a czego **nie**.
- Wybrać właściciela orkiestracji: agenta promptowego, **(wersję zapoznawczą)** Microsoft Copilot
  w Foundry albo kod hostowanego agenta.
- Wyjaśnić, czym jest **host możliwości** i dokładnie określić, kiedy go potrzebujesz.
- Wybrać między **podstawową konfiguracją agenta** (zarządzaną przez Microsoft pamięcią masową) a **standardową konfiguracją agenta**
  (z własnymi zasobami Azure).
- Zrozumieć, jak są utrwalane **historia konwersacji, przesłane pliki i magazyny wektorowe** oraz jak
  przekierować je do własnych usług Azure Cosmos DB, Azure Storage i Azure AI Search.
- Zastosować mechanizmy nadzoru: suwerenność danych, sieć prywatną i **zatwierdzanie hostowanych narzędzi MCP**.

---

## Wymagania wstępne

1. Ukończona [Lekcja 4](../lesson-4-agentdeployment/README.md) — wdrożono już hostowanego agenta.
2. Projekt **Microsoft Foundry** i konto Azure z uprawnieniami do tworzenia zasobów
   (Cosmos DB, Storage, Azure AI Search) oraz przypisywania ról w subskrypcji/i grupie zasobów.
3. **Azure CLI** uwierzytelnione: `az login` (oraz `az account set --subscription <id>` jeśli masz
   więcej niż jedną subskrypcję).
4. Jeśli wykonasz opcjonalną procedurę aprowizacji, **Azure CLI z Bicep** oraz przydział dla
   wybranego modelu, jednostki SKU i regionu. W tej lekcji nie trzeba instalować żadnych pakietów Python.

> Ta lekcja koncentruje się głównie na pojęciach i płaszczyźnie sterowania. Możesz przeczytać ją w całości bez
> aprowizowania czegokolwiek, a następnie wykonać ćwiczenia praktyczne, gdy zechcesz skonfigurować
> konfigurację standardową.

---

## 1. Hostowani agenci: czym zarządza za Ciebie Foundry

Agent **hostowany** to agent, którego *środowisko uruchomieniowe* jest w pełni zarządzane przez Microsoft
Agent Service w Foundry. Podczas wdrażania hostowanego agenta (tak jak w Lekcji 4)Foundry zapewnia:

- **Moc obliczeniową** — środowisko uruchomieniowe, w którym wykonywany jest kod agenta i jego narzędzia.
- **Dobór zasobów obliczeniowych** — Foundry zarządza przydzielaniem piaskownic; ustawienie z Lekcji 4 `azure.yaml` określa
  procesor i pamięć dla każdej piaskownicy.
- **Tożsamość** — tożsamość zarządzaną agenta, dzięki której uwierzytelnia się on w Azure bez wpisywania wpisów tajnych.
- **Możliwości obserwacji** — śledzenie i telemetrię (zobacz sekcję o możliwościach obserwacji w Lekcji 3).
- **Zarządzanie sesjami** — platforma zarządza sesjami hostowanymi. Wywołujący nadal muszą określić
  konwersację, łączyć odpowiedzi w łańcuch lub wysłać historię potrzebną do następnej tury.

> **Kluczowa informacja:** Nie **musisz** konfigurować hosta możliwości tylko po to, by *uruchomić* hostowanego
> agenta. Hostowany agent działa od razu w infrastrukturze zarządzanej przez Microsoft.

> **Opcja hostowania (wersja zapoznawcza).** Domyślnie Foundry obsługuje również moc obliczeniową. Jeśli Twoja
> organizacja musi uruchamiać obciążenia agentów w granicach własnego klastra Kubernetes, Foundry może hostować
> tego samego agenta kontenerowego w **należącym do Ciebie klastrze AKS**. W takim przypadku to Ty odpowiadasz za obsługę klastra
> i występują różnice w funkcjach. Zobacz [Lekcję 8](../lesson-8-hosted-agents-on-aks/README.md).

### Obsługa wdrożonego hostowanego agenta

W **katalogu wdrożenia zainicjowanego** w Lekcji 4 sprawdź wersję i jej wywoływalny
punkt końcowy. `show` informuje, czy wersja jest aktywna; `endpoint show` informuje, jak klienci mogą
uzyskać do niej dostęp. Żadne z tych poleceń nie wysyła żądania do modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Użyj `agent_session_id` zwróconego przez `create` do `SESSION_ID` poniższego (Bash). Ta sesja to
piaskownica odizolowana maszynowo, **a nie** zapis transkrypcji. Zwykle pierwsze wywołanie tworzy ją automatycznie;
utwórz ją jawnie, gdy przed pierwszym żądaniem trzeba umieścić w niej plik.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` zwalnia uruchomione zasoby obliczeniowe i zachowuje pliki zwykłej sesji; `delete` trwale
usuwa sesję i jej pliki. Żadne z tych poleceń nie zastępuje usunięcia konwersacji Responses.
Foundry skaluje zasoby **dla każdej sesji,**, a nie dla każdej repliki: przydzielone w Lekcji 4 procesor i pamięć RAM są rozliczane
za każdą aktywną piaskownicę, także za czas bezczynności aż do jej zawieszenia. Sprawdź [regionalną dostępność
hostowanych agentów i ceny](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
przed wyborem regionu wdrożenia. W tym ćwiczeniu nie są potrzebne żadne przełączniki funkcji w wersji zapoznawczej.
Aby wywoływać agenta automatycznie według harmonogramu lub w reakcji na zdarzenie, zobacz [Lekcję 10: procedury](../lesson-10-routines/README.md) (wersja zapoznawcza).
Aby skonfigurować bramki oceny żądań pull, testy dymne, wdrożenie etapowe i promocję, zobacz
[Lekcję 13: CI/i CD dla agentów](../lesson-13-agent-cicd/README.md).

---

## 2. Agent hostowany, agent promptowy czy środowisko Microsoft Copilot?

W [Lekcji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)wybrano typ agenta
przed określeniem szczegółów wdrożenia. Agent **hostowany** dotyczy tego, *gdzie działa agent*, natomiast
wybór typu i środowiska uruchomieniowego określa również, **kto odpowiada za orkiestrację**. Hostowanie w Foundry
nie oznacza, że Twój kod nie określa przepływu sterowania.

| Wybór w Foundry | Kto odpowiada za orkiestrację? | Co utrzymujesz | Wybierz, gdy |
|---|---|---|---|
| **Agent promptowy** | Foundry koordynuje skonfigurowany model i obsługiwane narzędzia | Wersjonowaną definicję: model, instrukcje i narzędzia | Konfiguracja wystarcza do realizacji zadania |
| **Agent promptowy ze środowiskiem Microsoft Copilot (wersja zapoznawcza)** | Microsoft obsługuje zarządzaną pętlę, narzędzia, umiejętności, obszar roboczy piaskownicy i wbudowane delegowanie do podagentów | Definicję agenta promptowego oraz sprawdzone narzędzia i umiejętności | Potrzebujesz wieloetapowej pracy z narzędziami, umiejętnościami, plikami lub poleceniami, ale nie chcesz obsługiwać środowiska uruchomieniowego |
| **Agent hostowany** | Ty odpowiadasz za framework i przepływ sterowania aplikacją; Foundry zarządza hostowaniem | Kod, kontener, zależności, oprogramowanie pośredniczące i zachowanie podczas odzyskiwania | Potrzebujesz niestandardowego stanu, rozgałęzień, zatwierdzeń przez człowieka, przekazywania zadań lub orkiestracji wielu agentów |

Środowisko Copilot to **wybór środowiska uruchomieniowego dla agenta promptowego,**, a nie kolejny typ agenta. Agenci promptowi
ze środowiskiem lub bez niego są wywoływani za pośrednictwem interfejsu API Responses. Wybierz agenta hostowanego, jeśli
musisz zmienić framework, zależności lub model procesu, zamiast konfigurować
zarządzaną pętlę. Odporność hostowanych agentów na długotrwałe działanie stała się ogólnie dostępna
**28 października 2026 r.**; Twoja aplikacja nadal wymaga punktów kontrolnych i ochrony przed powielaniem działań.
Nie jest ona włączana tylko przez zachowanie konwersacji.

> **Kluczowa informacja:** Środowisko Microsoft Copilot w Foundry jest dostępne w **(wersji zapoznawczej)**. Można je wybrać tylko podczas
> tworzenia agenta; zmiana istniejącego agenta nie jest obsługiwana. Nie jest
> obsługiwany model własny, a Microsoft nie zaleca tego środowiska w wersji zapoznawczej do obciążeń produkcyjnych.

Decyzję dotyczącą danych podejmuj osobno. **Hosty możliwości** nadal określają, gdzie przechowywane są dane Agent Service
niezależnie od wybranego typu agenta; nie wybierają silnika orkiestracji.
Obszar roboczy konwersacji środowiska Copilot nie zastępuje trwałego magazynu wyników, a
host możliwości nie jest przełącznikiem przekierowującym dane wszystkich plików piaskownicy ani narzędzi zewnętrznych.
Sprawdź granice przechowywania danych i zatwierdzania dla każdej połączonej usługi.

Copilot Studio udostępnia również środowisko Microsoft Copilot obok środowiska standardowego.
Tworzenie za pomocą języka naturalnego **(w wersji zapoznawczej)**, umiejętności, elementy hook, natywny Interpreter kodu i pamięć
**(w wersji zapoznawczej)** mają własne zasady obsługi i rozliczania opartego na użyciu za pomocą Copilot Credits.
Aktualizacja w Studio **(w wersji zapoznawczej)** tworzy nowego agenta ze środowiskiem na podstawie agenta standardowego, zamiast
przełączać istniejącego agenta w miejscu.
Nie przenoś ograniczeń wersji zapoznawczej Foundry ani założeń dotyczących rozliczeń na inną platformę.

---

## 3. Hostowani agenci a hosty możliwości

**Hostowani agenci i hosty możliwości rozwiązują różne problemy.**

**Hostowani agenci** zapewniają zarządzane przez Microsoft środowisko uruchomieniowe, obejmujące moc obliczeniową, skalowanie,
tożsamość, możliwości obserwacji i zarządzanie sesjami. Nie **musisz** korzystać z hostów możliwości tylko po to, by uruchomić
hostowanego agenta.

**Hosty możliwości** są potrzebne tylko wtedy, gdy chcesz, aby Agent Service korzystała z **należących do klienta
zasobów** zamiast pamięci masowej zarządzanej przez Microsoft. Jeśli odpowiada Ci domyślna
pamięć masowa zarządzana przez Microsoft, wyszukiwanie wektorowe i utrwalanie konwersacji, **konfiguracja hosta możliwości
nie jest wymagana.**

Jeśli Twoja organizacja wymaga **suwerenności danych, mechanizmów zgodności lub przechowywania danych we własnych zasobach
Azure Cosmos DB, Azure Storage Account i Azure AI Search**, należy
skonfigurować hosty możliwości, aby połączyć Agent Service z tymi zasobami.
Wybierz ustawienia sieciowe osobno: sieć prywatna jest obsługiwana w konfiguracji podstawowej i standardowej,
z zastrzeżeniem [wymagań sieciowych](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Jednym zdaniem:

> Agent **hostowany** dotyczy tego, *gdzie działa agent*. Host **możliwości** dotyczy tego, *gdzie przechowywane są dane
> agenta*.

| Kwestia | Agent hostowany | Host możliwości |
|---------|--------------|-----------------|
| Moc obliczeniowa / skalowanie / tożsamość | ✅ Zapewnione | — |
| Możliwości obserwacji / śledzenie | ✅ Zapewnione | — |
| Zarządzanie sesjami konwersacji i wątków | ✅ Zapewnione | Przekierowanie *miejsca przechowywania* |
| Miejsce przechowywania historii konwersacji | Domyślnie zarządzane przez Microsoft | Twój Azure Cosmos DB |
| Miejsce przechowywania przesłanych plików | Domyślnie zarządzane przez Microsoft | Twój Azure Storage Account |
| Miejsce przechowywania osadzeń wektorowych | Domyślnie zarządzane przez Microsoft | Twój Azure AI Search |
| Wymagane do uruchomienia agenta? | Tylko w przypadku wyboru typu agenta hostowanego | ❌ Nie — opcjonalne |
| Wymagane dla suwerenności danych / Własna pamięć masowa? | ❌ Samodzielnie niewystarczające | ✅ Tak |

---

## 4. Podstawowa a standardowa konfiguracja agenta

Foundry opisuje dwie konfiguracje danych jako **podstawową** i **standardową** konfigurację agenta.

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

### Kiedy pozostać przy konfiguracji podstawowej (bez hosta możliwości)

- Tworzenie, prototypowanie i testowanie.
- Narzędzia wewnętrzne, w których pamięć masowa zarządzana przez Microsoft spełnia zasady przetwarzania danych.
- Chcesz jak najszybciej uruchomić działającego agenta przy minimalnej infrastrukturze.

### Kiedy potrzebujesz konfiguracji standardowej (hosty możliwości)

- **Suwerenność danych** — dane Agent Service, których to dotyczy, muszą pozostać w Twojej subskrypcji Azure i w odpowiednim/regionie.
- **Kontrola zabezpieczeń** — musisz korzystać z własnych kont magazynu, baz danych i usług wyszukiwania.
- **Zgodność** — obowiązują Cię wymagania prawne lub organizacyjne dotyczące miejsca przechowywania danych.

Sama sieć prywatna nie wymaga konfiguracji standardowej. Zarówno konfiguracja podstawowa, jak i standardowa obsługuje
własne sieci wirtualne; w konfiguracji standardowej dodatkowo umieszcza się obsługiwane dane agenta we własnych zasobach.

> **Zalecenie firmy Microsoft:** korzystaj z *oddzielnych* kont Foundry/i projektów dla konfiguracji standardowej i
> podstawowej. Istniejące definicje agentów, pliki, konwersacje i magazyny wektorowe **nie są
> migrowane** po zmianie magazynu danych. Nie eksperymentuj w działającym projekcie z Lekcji 4.

---

## 5. Jak działają hosty możliwości

Host **możliwości** to zasób podrzędny konfigurowany w **dwóch zakresach:**: na koncie **Foundry**
i w projekcie **Foundry**. Informuje on Agent Service, gdzie przechowywać i przetwarzać dane agenta:
historię konwersacji, przesłane pliki i magazyny wektorowe.

Najważniejsze są dwie zasady:

1. **Najpierw konto, potem projekt.** Nie można utworzyć hosta możliwości projektu, jeśli wcześniej nie istnieje host możliwości na poziomie
   konta.
2. **Brak dziedziczenia konfiguracji.** Host możliwości **projektu** jest tym, z czego Agent Service
   faktycznie korzysta, aby określić, których zasobów pamięci masowej,/konwersacji/i wektorowych ma używać. Połączenia na poziomie konta
   są *automatycznie* używane przez projekt — host możliwości projektu musi
   jawnie się do nich odwoływać.

### Połączenia potrzebne w konfiguracji standardowej

Hosty możliwości odwołują się do **połączeń** (utworzonych na koncie Foundry lub w/projekcie) i wskazujących
Twoje zasoby Azure:

| Właściwość hosta możliwości | Przechowuje | Twój zasób Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definicje agentów i historia konwersacji | Azure Cosmos DB |
| `storageConnections` | Przesłane pliki / magazyn obiektów blob | Azure Storage Account |
| `vectorStoreConnections` | Osadzenia wektorowe na potrzeby wyszukiwania/wyszukiwanie | Azure AI Search |
| `aiServicesConnections` *(opcjonalnie)* | Wdrożenia własnych modeli | Azure OpenAI |

Każde połączenie musi zawierać `authType`, `category`, `target` (adres usługi **URL punktu końcowego**, a nie
identyfikator zasobu), oraz `metadata.ResourceId` (pełny identyfikator zasobu Azure) wypełniony, w przeciwnym razie Agent Service
nie będzie mogła zlokalizować zasobu w czasie działania.

### Konfigurowanie hostów możliwości (płaszczyzna sterowania)

W nowym środowisku testowym użyj udostępnionego przez Microsoft [szablonu Bicep konfiguracji standardowej](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Aprowizuje on usługi pamięci masowej lub nawiązuje z nimi połączenie, konfiguruje połączenia i przypisania ról,
a także tworzy hosty możliwości w wymaganej kolejności. Przed wdrożeniem zapoznaj się z parametrami szablonu **i**
wybierz obsługiwaną `gpt-5.1` wersję modelu i jego pojemność dla swojego regionu zamiast
akceptować model domyślny; sprawdź też opcjonalne zasoby telemetrii. Może to wiązać się z opłatami
nawet jeśli nikt nie wywołuje agenta. W razie potrzeby użyj konfiguracji [sieci prywatnej](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
zamiast szablonu sieci publicznej.

Poniższe **Azure Resource Manager** żądania ilustrują tylko dwa hosty możliwości
zasoby; nie **tworzą** usług bazowych, uprawnień ani połączeń. Najpierw
utwórz **host możliwości konta** i poczekaj na pomyślne aprowizowanie:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Następnie utwórz **projektu** host możliwości odwołujący się do Twoich połączeń:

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

> **Ograniczenia, o których należy pamiętać:**
> - **Jeden host możliwości na zakres.** Drugi w tym samym zakresie zwróci `409 Conflict`.
> - **Brak możliwości aktualizacji.** Aby zmienić konfigurację, musisz **usunąć i ponownie utworzyć** host możliwości.
> - **Usunięcie jest nieodwracalne.** Usunięcie hosta możliwości odbiera agentom dostęp do wskazanych przez niego plików,
>   konwersacji i magazynów wektorowych.

### Sprawdź, czy działa

Po skonfigurowaniu przeprowadź testową konwersację i sprawdź, czy:

- konwersacje pojawiają się w **usłudze Azure Cosmos DB**.
- przesłane pliki pojawiają się na **koncie usługi Azure Storage**.
- dane wektorowe pojawiają się w **indeksie Azure AI Search**.

---

## 6. Zarządzanie pamięcią i kontekstem

„zarządzanie sesją” (funkcja Hosted Agent) i „miejsce przechowywania wątków” (kwestia hosta możliwości
łączą się, zapewniając agentowi) pamięć **Pamięć**:

- Konwersacja **Foundry** zawiera uporządkowane elementy czatu. Alternatywnie interfejs Responses API może
  łączyć wywołania za pomocą `previous_response_id`, jak w testach dymnych z Lekcji 4. To nie to
  samo, co przechowywanie dowolnego stanu procesu lub pamiętanie wszystkich wcześniejszych czatów.
- W **konfiguracji podstawowej**, stan wątku/konwersacji jest przechowywany w magazynie zarządzanym przez Microsoft.
- W **konfiguracji standardowej**, ten sam stan jest utrwalany w **Twojej usłudze Azure Cosmos DB** za pośrednictwem
  `threadStorageConnections` — dzięki czemu otrzymujesz trwałą, możliwą do przeszukiwania historię konwersacji, przechowywaną w Twoim środowisku.

Wątek **ChatKit** z Lekcji 4 jest osobnym rekordem w bazie danych SQLite zaplecza. Jego
ostatnie elementy są odtwarzane przy następnym żądaniu. Host możliwości nie **przenosi** tej
bazy danych, śladów, ruchu MCP ani danych zewnętrznych narzędzi do Cosmos DB. Uwzględnij te kopie
osobno podczas projektowania zasad przechowywania, dostępu i usuwania.

**Pamięć długoterminowa (wersja zapoznawcza).** Konwersacja zapamiętuje jeden czat. Aby zapamiętywać fakty o użytkowniku
między oddzielnymi konwersacjami, użyj magazynu pamięci Foundry, opisanego w
[Lekcji 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Lista kontrolna ładu i zabezpieczeń

Skorzystaj z tej listy kontrolnej, gdy przenosisz hostowanego agenta z etapu prototypu do środowiska produkcyjnego:

- [ ] **Udokumentuj typ agenta i wybór środowiska uruchomieniowego;** nie wdrażaj w środowisku produkcyjnym wersji zapoznawczych środowisk uruchomieniowych, takich jak
      środowisko Microsoft Copilot **(w wersji zapoznawczej)** w Foundry.
- [ ] **Wybierz konfigurację podstawową lub standardową** na podstawie pytań z sekcji 4 — udokumentuj tę decyzję.
- [ ] **Suwerenność danych:** jeśli jest wymagana, skonfiguruj hosty możliwości tak, aby historia konwersacji
      (Cosmos DB), pliki (Storage)i wektory (AI Search) pozostawały w regionie/Twojej subskrypcji.
- [ ] **Sieć prywatna:** wybierz obsługiwaną konfigurację własnej sieci wirtualnej (BYO) dla konfiguracji podstawowej lub
      standardowej i sprawdź zależności wychodzące, zamiast zakładać, że cały ruch narzędzi pozostaje
      w Twojej sieci.
- [ ] **RBAC:** stosuj zasadę najniższych uprawnień. Do tworzenia hostów możliwości wymagane są uprawnienia **Contributor** do
      konta Foundry; przypisywanie dostępu do zasobów Azure wymaga uprawnień **User Access Administrator**
      lub **Owner**.
- [ ] **Nadzór nad hostowanymi narzędziami MCP:** sprawdź każdy serwer MCP, z którego może korzystać agent, i ustaw
      **tryb zatwierdzania** (zob. sekcja 8). Nigdy nie udostępniaj agentowi produkcyjnemu niesprawdzonego narzędzia zewnętrznego.
- [ ] **Obserwowalność:** sprawdź, czy śledzenie/telemetrii jest włączone (Lekcja 3) aby móc audytować wywołania narzędzi.
- [ ] **Koszty:** zasoby BYO (Cosmos DB, AI Search, Storage) są rozliczane w ramach *Twojej* subskrypcji —
      dobierz ich rozmiar i monitoruj je. W konfiguracji podstawowej magazyn jest częścią usługi zarządzanej.

---

## 8. Hostowane narzędzia MCP i przepływy zatwierdzania

Agent Developer Onboarding z Lekcji 4 korzysta już z **hostowanego narzędzia MCP** — serwera
[Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — dodanego za pomocą:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokół **Model Context Protocol (MCP)** to otwarty standard, który pozwala agentowi znajdować i wywoływać
narzędzia zewnętrzne za pośrednictwem jednolitego interfejsu. **Hostowane narzędzia MCP** pozwalają usłudze Foundry wywoływać serwer MCP w imieniu
agenta. W środowisku produkcyjnym istotne są dwa mechanizmy nadzoru:

- **`approval_mode`** — określa, czy człowiek/wywołujący musi zatwierdzać każde wywołanie narzędzia.
  - `never_require` jest wygodny w przypadku zaufanego serwera tylko do odczytu, takiego jak Microsoft Learn.
  - W przypadku serwerów, które mogą **zapisywać dane** lub uzyskiwać dostęp do poufnych systemów, wymagaj zatwierdzenia, aby wywołanie zostało
    sprawdzone przed wykonaniem. To właśnie Twój **przepływ zatwierdzania**.
- **Lista dozwolonych serwerów** — łącz się wyłącznie ze sprawdzonymi i zaufanymi serwerami MCP. Traktuj adres
  URL tak jak każdą inną zależność produkcyjną.

> **Ćwiczenie projektowe:** zmień na papierze ustawienie zasad na `always_require`. Gdzie wyświetlisz
> nazwę narzędzia i argumenty, jak uwierzytelnisz osobę zatwierdzającą oraz jak przekażesz jej decyzję o zatwierdzeniu lub odrzuceniu
> z powrotem agentowi? Adapter ChatKit oparty na tekście z Lekcji 4 nie **obsługuje** tej rundy komunikacji;
> sama zmiana flagi nie utworzy interfejsu potwierdzenia.

---

## Zakres weryfikacji

Sprawdzone 10 grudnia 2026 r. przy użyciu `azd` 1.40.2 i `azure.ai.agents` 1.3.1 w tymczasowym projekcie
Microsoft Foundry, z użyciem agenta z Lekcji 4.

- **Uruchomione na żywo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` oraz `delete --force`.
- **uruchomione na żywo za pośrednictwem SDK, a nie interfejsu CLI:** — tworzenie, wyświetlanie listy i wyświetlanie sesji. Opóźnienie logowania na
  maszynie testowej powodowało sporadyczne niepowodzenia równoważnych wywołań `azd ai agent sessions create`, `list` oraz `show` , dlatego
  dokładne polecenia z sekcji [Obsługa wdrożonego hostowanego agenta](#operate-a-deployed-hosted-agent) nie zostały
  zweryfikowane na żywo dla tych trzech podpoleceń (— są jednak dostępne w pomocy interfejsu CLI).
- **Nie uruchomiono:** konfiguracji standardowej z hostami możliwości (— sekcje od 3 do 5), własnym magazynowaniem i
  listy kontrolnej ładu. Traktuj te sekcje jako wskazówki projektowe i przed uruchomieniem każdego polecenia sprawdź je na podlinkowanej
  stronie Learn w swoim środowisku.

---

## Ćwiczenia praktyczne

1. **Sklasyfikuj scenariusz.** W każdym z poniższych przypadków zdecyduj, czy wybrać *konfigurację podstawową* czy *standardową* i uzasadnij wybór:
   (a) demo na hackathonie, (b) asystent wdrożeniowy dla branży medycznej, przetwarzający dane osobowe, (c) wewnętrzny bot
   FAQ, (d) agent bankowy, który musi przechowywać wszystkie dane w regionie.
2. **Określ miejsce przechowywania danych.** W przypadku agenta z Lekcji 4 wskaż, która właściwość hosta możliwości będzie przechowywać
   jego (a) historię czatu, (b) przesłane pliki pracowników, (c) wektory osadzeń.
3. **Zaprojektuj przepływ zatwierdzania.** Dodaj do agenta hipotetyczne narzędzie MCP „utwórz zgłoszenie Jira”.
   Czego `approval_mode` byś użył i dlaczego?
4. **Kompromis kosztowy.** Napisz dwa lub trzy zdania o skutkach kosztowych przejścia z konfiguracji podstawowej
   na standardową w przypadku agenta o dużym ruchu.
5. **Sklasyfikuj scenariusz: agent oparty na promptach, agent oparty na promptach + środowisko Copilot czy agent hostowany.**
   Wybierz rozwiązanie dla (a) FAQ korzystającego z obsługiwanych narzędzi wyszukiwania, (b) eksperymentu w wersji zapoznawczej, który bada
   pliki za pomocą umiejętności i poleceń powłoki, oraz (c) produkcyjnego przepływu wdrożeniowego z niestandardowym
   oprogramowaniem pośredniczącym, zatwierdzeniami i przekazywaniem zadań specjalistom. Wyjaśnij, kto odpowiada za orkiestrację i dlaczego
   środowisko Microsoft Copilot **(w wersji zapoznawczej)** w Foundry nie nadaje się do użytku produkcyjnego.

---

## Materiały

- [Szablon Bicep konfiguracji standardowej i wymagania wstępne](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Hosty możliwości — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Konfiguracja standardowa agenta (wbudowana gotowość do zastosowań korporacyjnych)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Używanie własnych zasobów](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Konfigurowanie środowiska agenta (konfiguracja podstawowa a standardowa)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Konfigurowanie sieci prywatnej dla Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Dodawanie połączenia do projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Serwer Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenci oparci na promptach w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie ze środowiska Microsoft Copilot z agentami opartymi na promptach (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie środowiska Microsoft Copilot i odporność hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenci oparci na środowisku Microsoft Copilot w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z niestandardowym silnikiem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Odporność hostowanych agentów działających długotrwale](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Opcje sieciowe dla Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostowany agent we własnym klastrze AKS (wersja zapoznawcza)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — zobacz [Lekcję 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Środowiska Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Przejście na środowisko Microsoft Copilot w Copilot Studio (wersja zapoznawcza)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Czyszczenie zasobów:** Jeśli utworzono dedykowane środowisko laboratoryjne, sprawdź jego zasoby i po zakończeniu usuń
grupę zasobów laboratorium. Usunięcie samego agenta nie zatrzymuje naliczania opłat za jego zasoby BYO
wyszukiwania, bazy danych, magazynu ani monitorowania. Nie usuwaj zasobów współdzielonych.

**Poprzednia:** [Lekcja 4 — Wdrażanie agentów](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Następna:** [Lekcja 6 — Zestaw narzędzi Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->