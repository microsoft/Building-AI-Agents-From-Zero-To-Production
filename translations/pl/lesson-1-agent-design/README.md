# Lekcja 1: Projektowanie agentów AI

W tej lekcji zaprojektujesz asystenta na pierwszy tydzień pracy programisty. Wybierzesz typ agenta, zdecydujesz, kto odpowiada za kierowanie zadań między specjalistami, i dopasujesz każde zadanie związane z wdrożeniem do potrzebnych narzędzi i danych.

> **Zanim rozpoczniesz kurs.** Ta pierwsza lekcja ma charakter koncepcyjny — nie ma tu kodu do uruchomienia.
> Od [Lekcji 2](../lesson-2-agent-development/README.md) będziesz potrzebować: **Azure
> subskrypcji** z dostępem do **Microsoft Foundry**, wdrożonego **`gpt-5.1` modelu**
> (`gpt-5-codex` do zadań programistycznych), **Python 3.12+**, oraz **Azure CLI**
> (`az login`). Pełną [listę wymagań](../README.md#what-you-need) i linki znajdziesz w pliku README kursu.
> i linki.

## Czym są agenci AI?

![Czym są agenci AI?](../../../translated_images/pl/what-are-ai-agents.47a544a1d03481ab.webp)

Agent korzysta z modelu i instrukcji, aby zdecydować, jak wykonać zadanie. Na przykład, gdy nowy pracownik zapyta „Kto zarządza moim zespołem?”, agent pracowniczy powinien wyszukać odpowiedź, a nie zgadywać.

- **Model i instrukcje:** Model interpretuje zapytanie; instrukcje wyjaśniają jego zadanie i określają, kiedy ma sprawdzić katalog.
- **Narzędzia:** Narzędzie pozwala agentowi wykonać działanie poza modelem, na przykład przeszukać plik lub zapytać interfejs API o otwarte zgłoszenia.
- **Stan konwersacji:** Stan przenosi kontekst między turami. Zapamiętywanie informacji między odrębnymi konwersacjami wymaga jawnego projektu przechowywania i pobierania danych; nie dzieje się automatycznie.

## Wybór typu agenta

Zanim wybierzesz narzędzia, zdecyduj, nad jaką częścią agenta chcesz mieć kontrolę. Firma Microsoft opisuje typy agentów
w ramach każdej platformy, dlatego agent promptowy Foundry i agent deklaratywny Microsoft 365
nie są nazwami zamiennymi. Zacznij od pytania dotyczącego środowiska produkcyjnego: **kto odpowiada za orkiestrację
i środowisko uruchomieniowe — Microsoft czy Ty?** Orkiestracja to logika wybierająca następne wywołanie modelu,
narzędzie, specjalistę lub krok zatwierdzania. Zarządzany hosting niekoniecznie oznacza, że Microsoft odpowiada za tę
logikę: hostowany agent uruchamia Twój kod w infrastrukturze zarządzanej przez Foundry.

### Zacznij od platformy i granic odpowiedzialności

Skorzystaj z tego przeglądu, aby dopasować poziom kontroli do scenariusza wdrożeniowego, zamiast
domyślnie wybierać najbardziej elastyczną opcję.

| Platforma i opcja | Co zapewniasz | Kto odpowiada za orkiestrację i wykonywanie? | Wybierz, gdy |
|---|---|---|---|
| **Foundry Agent Service: agent promptowy** | Model, instrukcje i obsługiwane narzędzia zapisane jako wersjonowana konfiguracja | Foundry uruchamia agenta i koordynuje jego model oraz narzędzia; wywołujesz go za pośrednictwem interfejsu Responses API | Instrukcje i obsługiwane narzędzia wystarczają do wykonania zadania, bez niestandardowego kodu środowiska uruchomieniowego |
| **Foundry Agent Service: agent promptowy oparty na głosie** | Konfigurację agenta głosowego | Foundry zarządza orkiestracją; klienci łączą się za pośrednictwem Voice Live | Potrzebujesz interakcji głosowej w czasie rzeczywistym bez hostowania orkiestracji głosowej |
| **Foundry Agent Service: agent hostowany** | Twój kod i platformę, spakowane jako kontener | Odpowiadasz za logikę aplikacji; Foundry zapewnia punkt końcowy, tożsamość, skalowanie, sesje i obserwowalność | Potrzebujesz niestandardowej orkiestracji, oprogramowania pośredniczącego, stanu, rozgałęzień, zatwierdzeń przez człowieka lub przepływów wieloagentowych |
| **Microsoft 365 Copilot: agent deklaratywny** | Instrukcje, wiedzę i działania | Copilot zapewnia orkiestrator i modele, bez konieczności hostowania dodatkowego silnika | Chcesz rozszerzyć Copilot w ramach istniejącej orkiestracji i mechanizmów kontroli Microsoft 365 |
| **Microsoft 365 Copilot: agent z niestandardowym silnikiem** | Twoje modele i orkiestrację | Odpowiadasz za silnik i organizujesz hosting poza Microsoft 365 | Potrzebujesz złożonych lub autonomicznych przepływów pracy albo współpracy agentów |

W tym kursie korzystamy z **Microsoft Foundry**. Hostowany agent może korzystać z Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK lub innej platformy; kontener wyznacza granicę wdrożenia,
a nie wymóg korzystania z konkretnej biblioteki orkiestracji. Odporność na długotrwałe działanie hostowanych
agentów stała się ogólnie dostępna **28 października 2026 r.**. Ta dostępność nie oznacza, że każda
aplikacja automatycznie jest odporna na awarie: uwzględnij w projekcie odzyskiwanie działania i obsługę zduplikowanych akcji.

Bezpośrednie wywoływanie **interfejsu Responses API** to kolejna możliwość, gdy aplikacja sama zarządza
definicją i nie potrzebuje zapisanego zasobu agenta. Nie myl tego podejścia z wdrażaniem
wersjonowanego agenta promptowego ani hostowanej aplikacji. Deklaratywne przepływy pracy Foundry w wersji (zapoznawczej) zostały wycofane
z dniem **1 grudnia 2026 r.**; W przypadku nowych niestandardowych przepływów pracy korzystaj z orkiestracji opartej na kodzie i Microsoft
Agent Framework w agencie hostowanym.

### Traktuj środowisko Microsoft Copilot jako wybór środowiska uruchomieniowego

Środowisko **Microsoft Copilot** zapewnia zarządzaną przez Microsoft pętlę agenta. W miarę
postępu pracy wybiera kolejne kroki, wywołuje narzędzia, stosuje wielokrotnego użytku umiejętności, pracuje z plikami w piaskownicy i
przekazuje ograniczone zadania wbudowanym podagentom. Nie jest to czwarty typ agenta Foundry.

W Foundry środowisko to weszło do **publicznej wersji zapoznawczej 28 października 2026 r.**. Wybierz je dla
**agenta promptowego,** który wymaga wieloetapowej pracy z narzędziami, umiejętnościami, plikami lub poleceniami, ale nie chcesz, aby Twój
zespół zarządzał pętlą. Zasób pozostaje agentem promptowym wywoływanym za pośrednictwem właściwego mu punktu końcowego
Responses API. Jego możliwości obejmują narzędzia systemu plików, powłoki, pobierania danych z sieci i podagentów,
umiejętności spakowane w `SKILL.md` folderach oraz zgodne narzędzia MCP. Każda konwersacja ma
osobny, odizolowany obszar roboczy.

> **Ważne:** W Foundry wybierz środowisko Microsoft Copilot **(w wersji zapoznawczej)** tylko
> podczas tworzenia agenta; zmiana środowiska istniejącego agenta nie jest obsługiwana. Korzystanie z własnego modelu nie jest
> obsługiwane w tym środowisku. Firma Microsoft nie zaleca używania wersji zapoznawczej w obciążeniach produkcyjnych.

Porównaj dwa środowiska w [laboratorium zapisanych agentów:](../lesson-2-agent-development/saved-agents/README.md):
najpierw poproś domyślnego agenta promptowego o przygotowanie listy kontrolnej, a następnie poproś środowisko Copilot o jej zapisanie i odczytanie w kolejnej turze.

Copilot Studio oferuje również środowisko Microsoft Copilot obok standardowego środowiska.
Tworzenie za pomocą języka naturalnego **(w wersji zapoznawczej)** zastępuje jawne tworzenie tematów; umiejętności zastępują
narzędzia promptów, a punkty zaczepienia zastępują tematy w obsłudze cyklu życia. Obejmuje natywny interpreter kodu i
pamięć **(w wersji zapoznawczej,)**, z rozliczaniem według użycia w ramach **Copilot Credits**.
Wersja zapoznawcza funkcji uaktualniania w **(Copilot Studio)** może utworzyć nowego agenta ze środowiskiem z agenta standardowego; nie
zakładaj, że ograniczenia wyboru w Foundry obowiązują identycznie na wszystkich platformach.

### Oddziel decyzje produkcyjne od siebie

Wybierz pętlę zarządzaną przez Microsoft, gdy jej obsługiwane funkcje są wystarczające. Wybierz agenta hostowanego,
gdy chcesz odpowiadać za platformę, orkiestrację, oprogramowanie pośredniczące, zależności lub model procesu.
W obu przypadkach przed wdrożeniem sprawdź tożsamości, uprawnienia narzędzi, granice zatwierdzania, śledzenie i koszty.
Zarządzane środowisko uruchomieniowe nie zwalnia z odpowiedzialności za działanie narzędzi.

W przypadku użytkowników Microsoft 365 agenci deklaratywni dziedziczą mechanizmy zabezpieczeń, zgodności i odpowiedzialnej sztucznej inteligencji Microsoft 365. Agenci
z niestandardowym silnikiem zapewniają kontrolę, ale odpowiedzialność za bezpieczeństwo
i zgodność silnika spoczywa na Tobie. Agentów Foundry można również opublikować w Microsoft
Teams i Microsoft 365 Copilot: miejsce, w którym użytkownicy korzystają z agenta, nie określa, kto odpowiada za jego silnik.

> **Ważne:** Chcesz, aby Microsoft zarządzał pętlą decyzyjną? Wybierz agenta deklaratywnego lub agenta
> promptowego Foundry; rozważ środowisko Copilot **(w wersji zapoznawczej)** w Foundry dopiero po zaakceptowaniu warunków wersji
> zapoznawczej. Chcesz odpowiadać za tę pętlę? Wybierz agenta z niestandardowym silnikiem lub hostowanego agenta Foundry.

### Dlaczego w tym kursie korzystamy z hostowanego agenta

Agent wdrażający programistów obejmuje zadania związane z **wyszukiwaniem pracowników,**, **rekomendowaniem zadań** oraz
**asystowaniem w programowaniu.** Microsoft Agent Framework pozwala zarządzać kierowaniem zadań,
przekazywaniem ich i orkiestracją wieloagentową zamiast polegać na ustalonej pętli zarządzanej. **Dlatego
w Lekcji 4 wdrażamy hostowanego agenta..** Wdrożenie celowo zaczyna się od jednego agenta korzystającego z narzędzi, który obsługuje wyszukiwanie pracowników, naukę i programowanie, a nie pełny przepływ pracy specjalistów; Lekcje 2–3
uczą przekazywania zadań, a w Lekcji 7 dodajemy komunikujących się z siecią agentów równorzędnych. Hostowany agent zapewnia ścieżkę do niestandardowej
orkiestracji bez konieczności samodzielnego zarządzania infrastrukturą hostingową.
—

## Przypadek użycia naszego agenta AI

![Co budujemy?](../../../translated_images/pl/what-are-we-building.1ff3b9a752eb8570.webp)

W ramach tego kursu stworzymy aplikację agenta AI, która pomaga nowym programistom wdrożyć się do pracy w naszym zespole programistycznym AI.!

Zanim rozpoczniemy prace programistyczne, pierwszym krokiem do stworzenia udanej aplikacji agenta AI jest określenie jasnych scenariuszy opisujących, jak użytkownicy mają korzystać z naszych agentów AI.

W tej aplikacji zajmiemy się następującymi scenariuszami:

**Scenariusz 1**:  Do naszej organizacji dołącza nowy pracownik, który chce dowiedzieć się więcej o swoim zespole i o tym, jak nawiązać z nim kontakt.

**Scenariusz 2:** Nowy pracownik chce dowiedzieć się, od jakiego zadania najlepiej zacząć.

**Scenariusz 3:** Nowy pracownik chce zebrać materiały edukacyjne i przykłady kodu, które pomogą mu rozpocząć pracę nad tym zadaniem.

## Określanie narzędzi i usług

Teraz, gdy mamy już przygotowane scenariusze, kolejnym krokiem jest dopasowanie ich do narzędzi i usług, których nasze agenty AI będą potrzebować do wykonania tych zadań.

Ten proces należy do kategorii inżynierii kontekstu, ponieważ skupimy się na zapewnieniu naszym agentom AI właściwego kontekstu we właściwym czasie, aby mogły wykonać zadania.

Przejdźmy przez scenariusze po kolei i zastosujmy dobre praktyki projektowania agentów, opisując zadanie każdego agenta, narzędzia i oczekiwane rezultaty.

![Projektowanie agentów](../../../translated_images/pl/agent-design.07edb7ae37f47803.webp)

### Scenariusz 1 — agent wyszukiwania pracowników

**Zadanie** - Odpowiadanie na pytania o pracowników organizacji, takie jak data dołączenia, obecny zespół, lokalizacja i ostatnie stanowisko.

**Narzędzia** - Magazyn danych zawierający aktualną listę pracowników i schemat organizacyjny

**Rezultaty** - Możliwość pobierania informacji z magazynu danych, aby odpowiadać na ogólne pytania dotyczące organizacji oraz konkretne pytania o pracowników.

### Scenariusz 2 — agent rekomendujący zadania

**Zadanie** - Na podstawie doświadczenia nowego pracownika w programowaniu zaproponować 1–3 zgłoszenia, nad którymi może pracować.

**Narzędzia** - Serwer GitHub MCP do pobierania otwartych zgłoszeń i tworzenia profilu programisty

**Rezultaty** - Dopasowywanie ostatnich widocznych commitów programisty do otwartych zgłoszeń w określonym przez niego repozytorium. Jeśli dostępna historia jest zbyt krótka, by przygotować rekomendację, wyjaśnij, jakich informacji brakuje.

### Scenariusz 3 — agent asystujący w programowaniu

**Zadanie** - Na podstawie otwartych zgłoszeń wskazanych przez agenta „Rekomendowanie zadań” wyszukiwać materiały i generować fragmenty kodu, które pomogą pracownikowi.

**Narzędzia** - Microsoft Learn MCP do wyszukiwania materiałów; model programistyczny do generowania niestandardowych fragmentów kodu.

**Rezultaty** - Jeśli poprosisz o dodatkową pomoc w programowaniu, przepływ pracy użyje Microsoft Learn MCP, aby
znaleźć materiały, a następnie przekaże zadanie agentowi programistycznemu, który wygeneruje fragmenty kodu wraz z objaśnieniami.
Dostarczony przykład programistyczny generuje kod za pomocą modelu; nie uruchamia go w interpreterze kodu.
—

## Projektowanie architektury naszej aplikacji agenta

Teraz, gdy zdefiniowaliśmy poszczególnych agentów, utwórzmy diagram architektury, który pomoże nam zrozumieć, jak każdy agent będzie współpracować z innymi lub działać niezależnie, zależnie od zadania:

![Architektura agentów](../../../translated_images/pl/agent-architecture.4fd5efa371e77a3c.webp)

W Lekcji 2 moduł rekomendujący zadania z GitHub działa osobno. Jeśli chcesz uzyskać pomoc w analizie lub napisaniu kodu dla polecanego zgłoszenia, skopiuj je do przepływu pracy wdrożeniowej. Sam przepływ pracy kieruje zadania między specjalistami ds. pracowników, nauki i programowania.

## Następne kroki

Teraz, gdy zaprojektowaliśmy każdego agenta i nasz system agentowy, przejdźmy do następnej lekcji, w której opracujemy każdego z tych agentów.!

## Materiały

- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenci promptowi w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie ze środowiska Microsoft Copilot z agentami promptowymi (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie środowiska Microsoft Copilot i odporność hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenci w Copilot Studio korzystający ze środowiska Microsoft Copilot](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z niestandardowym silnikiem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Wycofanie deklaratywnych przepływów pracy Foundry i migracja](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Odporność hostowanych agentów działających przez długi czas](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Dalej:** [Lekcja 2 — Tworzenie agentów](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->