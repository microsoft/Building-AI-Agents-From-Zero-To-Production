# Lekcja 5: hostowani agenci w środowisku produkcyjnym — przechowywanie, pamięć i nadzór

W [Lekcji 4](../lesson-4-agentdeployment/README.md) wdrożono agenta Developer Onboarding
jako **hostowanego agenta Microsoft Foundry** i umieszczono przed nim frontend ChatKit. Ta
lekcja odpowiedziała na pytanie *"jak wdrożyć agenta?"*. Ta lekcja odpowiada na kolejne pytania
w przedsiębiorstwie: **Gdzie są przechowywane dane mojego agenta? Kto nad nimi kontrolę sprawuje? Jak spełnić wymagania dotyczące zgodności,
sieci i nadzoru?**

Najważniejszą koncepcją tej lekcji jest różnica między **hostowanym agentem** a
**hostem możliwości** — dwoma pojęciami, które łatwo pomylić, ale które rozwiązują zupełnie różne
problemy.

## Cele nauki

Po ukończeniu tej lekcji będziesz umieć:

- Wyjaśnić, co zapewnia **hostowany agent** — (zarządzane przez Microsoft środowisko wykonawcze) — i czego **nie**.
- Wyjaśnić, czym jest **host możliwości** i w jakich sytuacjach dokładnie jest potrzebny.
- Wybrać między **podstawową konfiguracją agenta** (zarządzanym przez Microsoft magazynem) a **standardową konfiguracją agenta**
  (własnymi zasobami platformy Azure).
- Zrozumieć, jak **historia konwersacji, przesłane pliki i magazyny wektorowe** są utrwalane oraz jak
  przekierować je do własnych zasobów Azure Cosmos DB, Azure Storage i Azure AI Search.
- Stosować mechanizmy nadzoru: suwerenność danych, sieć prywatną i **zatwierdzanie narzędzi MCP używanych przez hostowanego agenta**.

---

## Wymagania wstępne

1. Ukończona [Lekcja 4](../lesson-4-agentdeployment/README.md) — masz wdrożonego hostowanego agenta.
2. Projekt **Microsoft Foundry** oraz konto platformy Azure z uprawnieniami do tworzenia zasobów
   (Cosmos DB, Storage, Azure AI Search) i przypisywania ról w grupie zasobów/.
3. **Azure CLI** z uwierzytelnionym dostępem: `az login` (oraz `az account set --subscription <id>` jeśli masz
   więcej niż jedną subskrypcję).
4. **Azure Developer CLI** (`azd`) — zainstalowane; używane w procesie aprowizacji konfiguracji standardowej.
5. **Python 3.12+** z zainstalowanymi zależnościami kursu (`pip install -r ../requirements.txt`).
6. Aktualne, niewycofane wdrożenie modelu (na przykład `gpt-5.1`). Unikaj wycofanego GPT-4o / lub GPT-4.1.

> Ta lekcja skupia się głównie na koncepcjach i płaszczyźnie sterowania. Możesz przeczytać ją w całości bez
> aprowizowania czegokolwiek, a następnie wykonać ćwiczenia praktyczne, gdy będziesz gotowy skonfigurować
> konfigurację standardową.

---

## 1. Hostowani agenci: czym zarządza za Ciebie Foundry

Hostowany **agent** to agent, którego *środowisko wykonawcze* jest w pełni zarządzane przez Microsoft
Foundry Agent Service. Gdy wdrażasz hostowanego agenta (tak jak w Lekcji 4), Foundry zapewnia:

- **Moc obliczeniowa** — środowisko uruchomieniowe, w którym wykonywany jest kod agenta i jego narzędzia.
- **Skalowanie** — liczba replik zwiększa się i zmniejsza zależnie od obciążenia (zobacz `agent.yaml` `scale` w Lekcji 4).
- **Tożsamość** — tożsamość zarządzaną agenta, dzięki której uwierzytelnia się on w Azure bez użycia sekretów.
- **Obserwowalność** — śledzenie i telemetrię (zobacz sekcję o obserwowalności w Lekcji 3).
- **Zarządzanie sesjami** — wątki/konwersacji, dzięki którym czaty wieloetapowe „pamiętają” poprzednie tury.

> **Najważniejsze:** Nie **musisz** konfigurować hosta możliwości tylko po to, by *uruchomić* hostowanego
> agenta. Hostowany agent działa od razu w infrastrukturze zarządzanej przez Microsoft.

---

## 2. Hostowani agenci a hosty możliwości

**Hostowani agenci i hosty możliwości rozwiązują różne problemy.**

**Hostowani agenci** zapewniają zarządzane przez Microsoft środowisko wykonawcze, w tym moc obliczeniową, skalowanie,
tożsamość, obserwowalność i zarządzanie sesjami. Nie **musisz** konfigurować hostów możliwości tylko po to, by uruchomić
hostowanego agenta.

**Hosty możliwości** są potrzebne tylko wtedy, gdy chcesz, aby Agent Service korzystał z **należących do klienta
zasobów** zamiast magazynu zarządzanego przez Microsoft. Jeśli odpowiadają Ci domyślne
magazyn zarządzany przez Microsoft, wyszukiwanie wektorowe i utrwalanie konwersacji, **konfiguracja hosta możliwości
nie jest wymagana.**

Jeśli Twoja organizacja wymaga **suwerenności danych, sieci prywatnej, mechanizmów zgodności lub
przechowywania danych we własnych zasobach Azure Cosmos DB, Azure Storage Account i Azure AI Search**, wówczas
skonfiguruj hosty możliwości, aby połączyć Agent Service z tymi zasobami.

Jednym zdaniem:

> Hostowany **agent** dotyczy tego, *gdzie działa agent*. Host **możliwości** dotyczy tego, *gdzie znajdują się dane
> agenta*.

| Zagadnienie | Hostowany agent | Host możliwości |
|---------|--------------|-----------------|
| Moc obliczeniowa / skalowanie / tożsamość | ✅ Zapewnione | — |
| Obserwowalność / śledzenie | ✅ Zapewnione | — |
| Zarządzanie sesjami konwersacji i wątków | ✅ Zapewnione | Przekierowuje *miejsce przechowywania* |
| Miejsce przechowywania historii konwersacji | Domyślnie zarządzane przez Microsoft | Własna baza Azure Cosmos DB |
| Miejsce przechowywania przesłanych plików | Domyślnie zarządzane przez Microsoft | Własne konto Azure Storage |
| Miejsce przechowywania wektorów osadzeń | Domyślnie zarządzane przez Microsoft | Własna usługa Azure AI Search |
| Czy jest wymagany do uruchomienia agenta? | ✅ Tak (to *jest* host agenta) | ❌ Nie — opcjonalny |
| Wymagany w przypadku suwerenności danych / Własny magazyn? | ❌ Sam w sobie nie wystarczy | ✅ Tak |

---

## 3. Podstawowa i standardowa konfiguracja agenta

Foundry określa te dwie konfiguracje danych jako **podstawową** i **standardową** konfigurację agenta.

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

- Prace programistyczne, prototypowanie i testowanie.
- Narzędzia wewnętrzne, w których magazyn zarządzany przez Microsoft spełnia zasady obsługi danych.
- Chcesz jak najszybciej uruchomić działającego agenta przy minimalnej infrastrukturze.

### Kiedy potrzebujesz konfiguracji standardowej (hosty możliwości)

- **Suwerenność danych** — wszystkie dane agenta muszą pozostać w Twojej subskrypcji platformy Azure/i jej regionie.
- **Kontrola bezpieczeństwa** — musisz używać własnych kont magazynu, baz danych i usług wyszukiwania.
- **Zgodność** — obowiązują Cię wymagania regulacyjne lub organizacyjne dotyczące miejsca przechowywania danych.
- **Sieć prywatna** — ruch musi pozostać w obrębie Twojej sieci wirtualnej (własna sieć wirtualna).

> **Zalecenie firmy Microsoft:** używaj *oddzielnych* kont Foundry/i projektów dla konfiguracji standardowej oraz
> podstawowej. Unikaj mieszania typów konfiguracji na jednym koncie Foundry.

---

## 4. Jak działają hosty możliwości

Host **możliwości** to podzasób konfigurowany w **dwóch zakresach:**: na poziomie **konta Foundry**
oraz na poziomie **projektu Foundry**. . Informuje Agent Service, gdzie przechowywać i przetwarzać dane agenta:
historię konwersacji, przesłane pliki i magazyny wektorowe.

Najważniejsze są dwie zasady:

1. **Najpierw konto, potem projekt.** Nie można utworzyć hosta możliwości projektu, jeśli wcześniej nie istnieje
   host możliwości na poziomie konta.
2. **Konfiguracja nie jest dziedziczona.** To **projektowy** host możliwości jest tym, z którego Agent Service
   faktycznie odczytuje informacje o tym, których zasobów magazynu,/konwersacji i/wektorów używać. Połączenia na poziomie konta
   nie są *automatycznie* używane przez projekt — projektowy host możliwości musi
   odwoływać się do nich jawnie.

### Połączenia wymagane w konfiguracji standardowej

Hosty możliwości odwołują się do **połączeń** (utworzonych na poziomie konta lub projektu/Foundry,) które wskazują na
Twoje zasoby platformy Azure:

| Właściwość hosta możliwości | Przechowywane dane | Twój zasób platformy Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definicje agentów i historia konwersacji | Azure Cosmos DB |
| `storageConnections` | Przesłane pliki / magazyn obiektów blob | Azure Storage Account |
| `vectorStoreConnections` | Wektory osadzeń używane do wyszukiwania/wyszukiwanie | Azure AI Search |
| `aiServicesConnections` *(opcjonalne)* | Własne wdrożenia modeli | Azure OpenAI |

Każde połączenie musi zawierać `authType`, `category`, `target` (adres URL punktu końcowego **usługi**, a nie
identyfikator zasobu), oraz `metadata.ResourceId` (pełny identyfikator zasobu platformy Azure) — w przeciwnym razie Agent Service
nie będzie mógł odnaleźć zasobu w czasie wykonywania.

### Konfigurowanie hostów możliwości (płaszczyzna sterowania)

Hosty możliwości są obecnie zarządzane za pomocą **interfejsu REST API usługi Azure Resource Manager** (na razie nie ma
pakietu SDK do zarządzania hostami możliwości). Najpierw utwórz host możliwości na poziomie **konta:** konto:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Następnie utwórz host możliwości na poziomie **projektu** odwołujący się do Twoich połączeń:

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
> - **Jeden host możliwości w każdym zakresie.** Drugi host w tym samym zakresie spowoduje błąd `409 Conflict`.
> - **Brak możliwości aktualizacji.** Aby zmienić konfigurację, musisz **usunąć host możliwości i utworzyć go ponownie** .
> - **Usunięcie jest destrukcyjne.** Usunięcie hosta możliwości pozbawia agentów dostępu do wskazanych plików,
>   konwersacji i magazynów wektorowych.

### Sprawdź działanie

Po konfiguracji przeprowadź testową konwersację i sprawdź, czy:

- konwersacje pojawiają się w **Twojej bazie Azure Cosmos DB**.
- przesłane pliki pojawiają się na **Twoim koncie Azure Storage**.
- dane wektorowe pojawiają się w **Twoim indeksie Azure AI Search**.

---

## 5. Zarządzanie pamięcią i kontekstem

„Zarządzanie sesjami” (funkcja hostowanego agenta) oraz „miejsce przechowywania wątków” (— zagadnienie dotyczące hosta możliwości —
łącznie zapewniają agentowi) pamięć **.**:

- Wątek **konwersacji** (czatu) zawiera uporządkowane tury rozmowy. Wątki interfejsu Responses API łączą wywołania
  za pomocą `previous_response_id` (co było widoczne w testach dymnych z Lekcji 4).
- W **konfiguracji podstawowej**, stan wątku/konwersacji znajduje się w magazynie zarządzanym przez Microsoft.
- W **konfiguracji standardowej**, ten sam stan jest utrwalany w **Twojej bazie Azure Cosmos DB** za pośrednictwem
  `threadStorageConnections` — dzięki temu historia konwersacji jest trwała, możliwa do przeszukiwania i objęta suwerennością danych.

Na tym polega różnica między agentem, który „pamięta w ramach sesji”, a systemem przedsiębiorstwa,
w którym każda konwersacja jest przechowywana w granicach własnego środowiska zgodności.

---

## 6. Lista kontrolna nadzoru i bezpieczeństwa

Użyj tej listy kontrolnej, przechodząc z prototypem hostowanego agenta do środowiska produkcyjnego:

- [ ] **Wybierz konfigurację podstawową lub standardową** na podstawie pytań z sekcji 3 — udokumentuj decyzję.
- [ ] **Suwerenność danych:** jeśli jest wymagana, skonfiguruj hosty możliwości tak, aby historia konwersacji
      (w Cosmos DB), pliki (w Storage)i wektory (w AI Search) pozostały w Twojej subskrypcji/i regionie.
- [ ] **Sieć prywatna:** w konfiguracji standardowej ogranicz ruch za pomocą własnej sieci wirtualnej
      (Bring Your Own Virtual Network), aby dane nie opuszczały Twojej sieci (pomaga to zapobiegać eksfiltracji danych).
- [ ] **RBAC:** przyznawaj minimalne wymagane uprawnienia. Tworzenie hostów możliwości wymaga roli **Contributor** na
      koncie Foundry; przydzielanie dostępu do zasobów platformy Azure wymaga roli **User Access Administrator**
      lub **Owner**.
- [ ] **Nadzór nad narzędziami MCP używanymi przez hostowanego agenta:** sprawdź każdy serwer MCP, z którego może korzystać agent, i ustaw
      **tryb zatwierdzania** (zobacz sekcję 7). Nigdy nie udostępniaj agentowi produkcyjnemu niesprawdzonego narzędzia zewnętrznego.
- [ ] **Obserwowalność:** upewnij się, że śledzenie/i telemetria są włączone ((Lekcja 3)) — dzięki temu możesz kontrolować wywołania narzędzi.
- [ ] **Koszty:** własne zasoby (Cosmos DB, AI Search, Storage) są rozliczane w ramach *Twojej* subskrypcji —
      dobierz ich rozmiar i monitoruj je. W konfiguracji podstawowej magazyn jest częścią usługi zarządzanej.

---

## 7. Narzędzia MCP używane przez hostowanego agenta i przepływy zatwierdzania

Agent Developer Onboarding z Lekcji 4 korzysta już z **hostowanego narzędzia MCP** — z serwera
[Microsoft Learn MCP](https://learn.microsoft.com/api/mcp) — dodanego za pomocą:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **(protokół kontekstu modelu, (MCP))** to otwarty standard, który pozwala agentowi odkrywać narzędzia zewnętrzne i z nich korzystać
za pośrednictwem jednolitego interfejsu. **Hostowane narzędzia MCP** pozwalają Foundry wywoływać serwer MCP w
imieniu agenta. W środowisku produkcyjnym istotne są dwa mechanizmy nadzoru:

- **`approval_mode`** — określa, czy człowiek/wywołujący musi zatwierdzić każde użycie narzędzia.
  - `never_require` Jest to wygodne w przypadku zaufanego serwera tylko do odczytu, takiego jak Microsoft Learn.
  - W przypadku serwerów, które mogą **zapisywać dane** lub uzyskiwać dostęp do wrażliwych systemów, wymagaj zatwierdzenia, aby wywołanie zostało
    sprawdzone przed wykonaniem. To właśnie Twój **przepływ zatwierdzania**.
- **Ograniczanie listy dozwolonych serwerów** — łącz się wyłącznie ze sprawdzonymi i zaufanymi serwerami MCP. Traktuj adres
  URL jak każdą inną zależność produkcyjną.

> **Wypróbuj:** zmień ustawienie agenta z Lekcji 4 `approval_mode` tak, aby wymagał zatwierdzenia, wdróż go ponownie i
> sprawdź, jak wywołania narzędzi wstrzymują się teraz, by oczekiwać na zatwierdzenie przed wykonaniem.

---

## Ćwiczenia praktyczne

1. **Zaklasyfikuj scenariusz.** Dla każdego z poniższych przypadków zdecyduj, czy wybrać *konfigurację* podstawową *czy* standardową, i uzasadnij wybór:
   (a)) demonstracja na hackathonie, (b)) asystent wdrożeniowy w ochronie zdrowia obsługujący dane osobowe, (c)) wewnętrzny
   bot z odpowiedziami na często zadawane pytania, (d)) agent bankowy, który musi przechowywać wszystkie dane w regionie.
2. **Zmapuj miejsca przechowywania.** Dla agenta z Lekcji 4 wskaż właściwość hosta możliwości, która przechowuje
   jego (a)) historię czatu, (b)) przesłane pliki pracowników, (c)) wektory osadzeń.
3. **Zaprojektuj przepływ zatwierdzania.** Dodaj do agenta hipotetyczne narzędzie MCP „utwórz zgłoszenie Jira”.
   Czego `approval_mode` użyjesz i dlaczego?
4. **Kompromis dotyczący kosztów.** Napisz dwa lub trzy zdania o skutkach kosztowych przejścia z konfiguracji podstawowej
   na standardową w przypadku agenta o dużym ruchu.

---

## Materiały

- [Hosty możliwości — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardowa konfiguracja agenta (wbudowana gotowość do zastosowań w przedsiębiorstwie)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Korzystanie z własnych zasobów](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Skonfiguruj środowisko agenta (podstawowy a standardowy)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Skonfiguruj sieć prywatną dla Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Dodaj połączenie do projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Serwer MCP Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Protokół kontekstu modelu](https://modelcontextprotocol.io/)

---

**Poprzednia:** [Lekcja 4 — Wdrażanie agentów](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Następna:** [Lekcja 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->