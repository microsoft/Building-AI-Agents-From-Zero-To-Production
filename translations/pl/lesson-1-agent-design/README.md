# Lekcja 1: Projektowanie agentów AI

W tej lekcji zaprojektujesz asystenta na pierwszy tydzień pracy dewelopera. Wybierzesz typ agenta, zdecydujesz, kto odpowiada za przekazywanie zadań między specjalistami, i dopasujesz każde zadanie wdrożeniowe do potrzebnych narzędzi i danych.

> **Zanim rozpoczniesz kurs.** Pierwsza lekcja ma charakter koncepcyjny — nie ma tu kodu do uruchomienia.
> Od [Lekcji 2](../lesson-2-agent-development/README.md) będziesz potrzebować: subskrypcji **Azure
> z dostępem do** usługi **Microsoft Foundry**, wdrożonego **`gpt-5.1` modelu**
> (`gpt-5-codex` do zadań programistycznych), **Python 3.12+**, oraz **interfejsu wiersza poleceń Azure**
> (`az login`). Pełną [listę wymagań](../README.md#what-you-need) i odnośniki znajdziesz w pliku README kursu.
> i odnośniki znajdziesz w pliku README kursu.

## Czym są agenci AI?

![Czym są agenci AI?](../../../translated_images/pl/what-are-ai-agents.47a544a1d03481ab.webp)

Agent używa modelu i instrukcji, aby zdecydować, jak wykonać zadanie. Na przykład gdy nowy pracownik zapyta „Kto zarządza moim zespołem?”, agent pracowniczy powinien wyszukać odpowiedź, a nie zgadywać.

- **Model i instrukcje:** Model interpretuje prośbę; instrukcje wyjaśniają jego zadanie i określają, kiedy ma skorzystać z katalogu.
- **Narzędzia:** Narzędzie umożliwia agentowi wykonanie działania poza modelem, na przykład przeszukanie pliku lub wysłanie zapytania do API o otwarte zgłoszenia.
- **Stan konwersacji:** Stan zachowuje kontekst między turami. Zapamiętywanie informacji między osobnymi konwersacjami wymaga jawnego zaprojektowania przechowywania i pobierania danych; nie dzieje się automatycznie.

## Wybór typu agenta

Zanim wybierzesz narzędzia, zdecyduj, jaką częścią agenta chcesz zarządzać. Firma Microsoft opisuje typy agentów
w ramach poszczególnych platform, dlatego agent promptowy w Foundry i agent deklaratywny Microsoft 365
to nie są nazwy zamienne. Zacznij od pytania dotyczącego środowiska produkcyjnego: **kto odpowiada za orkiestrację
i środowisko uruchomieniowe — Microsoft czy Ty?** Orkiestracja to logika, która wybiera następne wywołanie modelu,
narzędzie, specjalistę lub etap zatwierdzania. Hosting zarządzany nie musi oznaczać, że Microsoft odpowiada za tę
logikę: hostowany agent uruchamia Twój kod na infrastrukturze zarządzanej przez Foundry.

### Zacznij od platformy i granicy odpowiedzialności

Skorzystaj z tego przeglądu, aby dopasować poziom kontroli do scenariusza wdrożeniowego, zamiast
domyślnie wybierać najbardziej elastyczną opcję.

| Platforma i opcja | Co zapewniasz | Kto odpowiada za orkiestrację i wykonywanie? | Wybierz, gdy |
|---|---|---|---|
| **Foundry Agent Service: agent promptowy** | Model, instrukcje i obsługiwane narzędzia zapisane jako wersjonowana konfiguracja | Foundry uruchamia agenta i koordynuje jego model oraz narzędzia; wywołujesz go za pośrednictwem interfejsu Responses API | Do zadania wystarczają instrukcje i obsługiwane narzędzia, bez niestandardowego kodu środowiska uruchomieniowego |
| **Foundry Agent Service: agent promptowy obsługujący głos** | Konfigurację agenta głosowego | Foundry zarządza orkiestracją; klienci łączą się za pośrednictwem Voice Live | Potrzebujesz interakcji głosowej w czasie rzeczywistym bez hostowania orkiestracji głosowej |
| **Foundry Agent Service: agent hostowany** | Twój kod i struktura, spakowane jako kontener | Odpowiadasz za logikę aplikacji; Foundry zapewnia punkt końcowy, tożsamość, skalowanie, sesje i obserwowalność | Potrzebujesz niestandardowej orkiestracji, oprogramowania pośredniczącego, stanu, rozgałęzień, zatwierdzeń przez człowieka lub przepływów wieloagentowych |
| **Microsoft 365 Copilot: agent deklaratywny** | Instrukcje, wiedza i akcje | Copilot zapewnia własny mechanizm orkiestracji i modele, bez potrzeby hostowania dodatkowego silnika | Chcesz rozszerzyć Copilot w ramach jego istniejącej orkiestracji i mechanizmów kontroli Microsoft 365 |
| **Microsoft 365 Copilot: agent z niestandardowym silnikiem** | Twoje modele i orkiestracja | Odpowiadasz za silnik i organizujesz hosting poza Microsoft 365 | Potrzebujesz złożonych lub autonomicznych przepływów pracy albo współpracy agentów między sobą |

W tym kursie korzystamy z **Microsoft Foundry**. Hostowany agent może korzystać z Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK lub innej struktury; granicę wdrożenia stanowi kontener,
a nie wymóg użycia konkretnej biblioteki orkiestracji. Odporność hostowanych agentów działających przez długi czas stała się ogólnie dostępna
28 października 2026 r. **28 października 2026 r.**. Ta dostępność nie sprawia, że każda
aplikacja automatycznie staje się odporna: uwzględnij w projekcie odzyskiwanie działania i obsługę powielonych akcji.

Bezpośrednie wywoływanie **interfejsu Responses API** to kolejna opcja, gdy Twoja aplikacja zarządza
definicją i nie potrzebuje zapisanego zasobu agenta. Nie myl tego podejścia z wdrażaniem
wersjonowanego agenta promptowego ani hostowanej aplikacji. Deklaratywne przepływy pracy w Foundry w wersji (zapoznawczej) wycofano
1 grudnia 2026 r. **1 grudnia 2026 r.**; w przypadku nowych niestandardowych przepływów pracy używaj orkiestracji opartej na kodzie z Microsoft
Agent Framework w agencie hostowanym.

### Traktuj środowisko uruchomieniowe Microsoft Copilot jako wybór środowiska wykonawczego

Środowisko **uruchomieniowe Microsoft Copilot** zapewnia zarządzaną przez Microsoft pętlę agenta. W miarę
postępów pracy wybiera kolejne kroki, wywołuje narzędzia, stosuje wielokrotnego użytku umiejętności, pracuje z plikami w piaskownicy i
przekazuje ograniczone zadania wbudowanym podagentom. Nie jest to czwarty typ agenta Foundry.

W Foundry środowisko to weszło w **publiczną wersję zapoznawczą 28 października 2026 r.**. Wybierz je dla
**agenta promptowego** wymagającego wieloetapowej pracy z narzędziami, umiejętnościami, plikami lub poleceniami, bez konieczności zarządzania pętlą przez
Twój zespół. Zasób pozostaje agentem promptowym, wywoływanym za pośrednictwem właściwego dla niego punktu końcowego
interfejsu Responses API. Dostępne funkcje obejmują narzędzia systemu plików, powłoki, pobierania danych z sieci i podagentów,
umiejętności spakowane w `SKILL.md` folderach oraz zgodne narzędzia MCP. Każda konwersacja ma
osobny obszar roboczy działający w piaskownicy.

> **Najważniejsze:** W Foundry wybierz środowisko uruchomieniowe Microsoft Copilot **(w wersji zapoznawczej)** tylko wtedy, gdy
> tworzysz agenta; przełączenie istniejącego agenta nie jest obsługiwane. Ten model środowiska uruchomieniowego nie obsługuje
> własnych modeli. Firma Microsoft nie zaleca wersji zapoznawczej do obciążeń produkcyjnych.

Porównaj oba środowiska uruchomieniowe w [laboratorium zapisanych agentów](../lesson-2-agent-development/saved-agents/README.md):
najpierw poproś domyślnego agenta promptowego o listę kontrolną, a następnie poproś agenta w tym środowisku o zapisanie jej i odczytanie w następnej turze.

Copilot Studio oferuje również środowisko uruchomieniowe Microsoft Copilot obok standardowego środowiska.
Tworzenie za pomocą języka naturalnego **(w wersji zapoznawczej)** zastępuje jawne tworzenie tematów; umiejętności zastępują
narzędzia promptów, a haki zastępują tematy w zakresie zachowania w cyklu życia. Obejmuje natywną funkcję Code
Interpreter i pamięć **(w wersji zapoznawczej)**, z rozliczaniem opartym na użyciu w ramach **Copilot Credits**.
Wersja zapoznawcza funkcji aktualizacji **(w wersji zapoznawczej)** umożliwia utworzenie nowego agenta korzystającego ze środowiska uruchomieniowego na podstawie agenta standardowego; nie
zakładaj, że ograniczenia wyboru obowiązujące w Foundry dotyczą platform w identyczny sposób.

### Oddziel decyzje produkcyjne od pozostałych

Wybierz pętlę zarządzaną przez Microsoft, jeśli obsługiwane funkcje są wystarczające. Wybierz agenta hostowanego,
jeśli chcesz odpowiadać za strukturę, orkiestrację, oprogramowanie pośredniczące, zależności lub model procesu.
W obu przypadkach przed wdrożeniem sprawdź tożsamości, uprawnienia narzędzi, granice zatwierdzania, śledzenie i koszty.
Zarządzane środowisko uruchomieniowe nie zwalnia Cię z odpowiedzialności za działanie narzędzi.

Agenci deklaratywni dla użytkowników Microsoft 365 dziedziczą mechanizmy zabezpieczeń, zgodności i odpowiedzialnej sztucznej inteligencji Microsoft 365. W przypadku agentów
z niestandardowym silnikiem zyskujesz kontrolę, ale to na Tobie spoczywa odpowiedzialność za bezpieczeństwo i zgodność silnika. Agenty Foundry można również publikować w
Microsoft Teams i Microsoft 365 Copilot: miejsce, w którym użytkownicy korzystają z agenta, nie decyduje o tym, kto odpowiada za jego silnik.
Microsoft Teams i Microsoft 365 Copilot: miejsce, w którym użytkownicy korzystają z agenta, nie decyduje o tym, kto odpowiada za jego silnik.

> **Najważniejsze:** Chcesz, aby Microsoft zarządzał pętlą decyzyjną? Wybierz agenta deklaratywnego lub agenta
> promptowego w Foundry; rozważ środowisko uruchomieniowe Copilot **(w wersji zapoznawczej)** w Foundry dopiero po zaakceptowaniu warunków
> wersji zapoznawczej. Chcesz odpowiadać za tę pętlę? Wybierz agenta z niestandardowym silnikiem lub hostowanego agenta Foundry.

### Dlaczego w tym kursie używamy agenta hostowanego

Agent wdrożeniowy dla deweloperów obejmuje zadania związane z **wyszukiwaniem pracowników**, **rekomendowaniem zadań** oraz
**asystentem kodowania** Microsoft Agent Framework pozwala samodzielnie zarządzać kierowaniem zadań,
przekazywaniem ich i orkiestracją wielu agentów, zamiast polegać na stałej, zarządzanej pętli. **Dlatego
w Lekcji 4 wdrażamy agenta hostowanego.** Wdrożenie celowo rozpoczyna się od jednego agenta korzystającego z narzędzi, który obsługuje wyszukiwanie pracowników, naukę i programowanie, a nie od pełnego przepływu pracy specjalistów; Lekcje 2–3
uczą przekazywania zadań, a Lekcja 7 dodaje połączonych agentów równorzędnych. Agent hostowany pozwala przejść do niestandardowej
orkiestracji, nie wymagając samodzielnego zarządzania infrastrukturą hostingową.
orkiestracji, nie wymagając samodzielnego zarządzania infrastrukturą hostingową.

## Przykład zastosowania agenta AI

![Co budujemy?](../../../translated_images/pl/what-are-we-building.1ff3b9a752eb8570.webp)

W ramach tego kursu zbudujemy aplikację agenta AI, która pomoże nowym deweloperom wdrożyć się w naszym zespole ds. tworzenia agentów AI.!

Zanim rozpoczniemy prace programistyczne, pierwszym krokiem do stworzenia udanej aplikacji agenta AI jest jasne określenie scenariuszy opisujących, jak użytkownicy będą korzystać z naszych agentów AI.

W przypadku tej aplikacji zajmiemy się następującymi scenariuszami:

**Scenariusz 1**:  Nowy pracownik dołącza do naszej organizacji i chce dowiedzieć się więcej o swoim zespole oraz o tym, jak nawiązać z nim kontakt.

**Scenariusz 2:** Nowy pracownik chce wiedzieć, jakie zadanie najlepiej wybrać na początek.

**Scenariusz 3:** Nowy pracownik chce znaleźć materiały do nauki i przykłady kodu, które pomogą mu rozpocząć pracę nad tym zadaniem.

## Określanie narzędzi i usług

Skoro mamy już te scenariusze, kolejnym krokiem jest przypisanie im narzędzi i usług, których nasze agenty AI będą potrzebować do wykonania tych zadań.

Ten proces należy do dziedziny inżynierii kontekstu, ponieważ skupimy się na zapewnieniu naszym agentom AI właściwego kontekstu we właściwym czasie, aby mogli wykonywać zadania.

Przejdźmy przez scenariusze po kolei i zastosujmy dobre praktyki projektowania agentów, określając zadania, narzędzia i oczekiwane wyniki dla każdego agenta.

![Projektowanie agentów](../../../translated_images/pl/agent-design.07edb7ae37f47803.webp)

### Scenariusz 1 — agent wyszukiwania pracowników

**Zadanie** -   Odpowiadanie na pytania o pracowników organizacji, takie jak data dołączenia, aktualny zespół, lokalizacja i ostatnio zajmowane stanowisko.

**Narzędzia** - Magazyn danych z aktualną listą pracowników i schematem organizacyjnym

**Wyniki** - Możliwość pobierania informacji z magazynu danych w celu udzielania odpowiedzi na ogólne pytania dotyczące organizacji i konkretne pytania o pracowników.

### Scenariusz 2 — agent rekomendujący zadania

**Zadanie** - Na podstawie doświadczenia nowego pracownika w tworzeniu oprogramowania zaproponowanie od 1 do 3 zgłoszeń, nad którymi może pracować.

**Narzędzia** - Serwer GitHub MCP do pobierania informacji o otwartych zgłoszeniach i tworzenia profilu dewelopera

**Wyniki** - Dopasowanie ostatnich publicznie widocznych commitów dewelopera do otwartych zgłoszeń w określonym przez niego repozytorium. Jeśli dostępna historia jest zbyt krótka, by sformułować rekomendację, wyjaśnienie, jakich informacji brakuje.

### Scenariusz 3 — agent asystenta kodowania

**Zadanie** - Na podstawie otwartych zgłoszeń rekomendowanych przez agenta „Rekomendowanie zadań” wyszukiwanie i dostarczanie materiałów oraz generowanie fragmentów kodu, które pomogą pracownikowi.

**Narzędzia** - Microsoft Learn MCP do wyszukiwania materiałów; model programistyczny do generowania niestandardowych fragmentów kodu.

**Wyniki** - Gdy poprosisz o dodatkową pomoc w programowaniu, przepływ pracy używa Microsoft Learn MCP, aby
znaleźć materiały, a następnie przekazuje zadanie agentowi programistycznemu, który generuje fragmenty kodu z objaśnieniami.
Dostarczony przykład programistyczny generuje kod za pomocą modelu; nie uruchamia go w Code
Interpreter.

## Projektowanie architektury aplikacji agentowej

Skoro zdefiniowaliśmy już każdego z naszych agentów, utwórzmy diagram architektury, który pomoże nam zrozumieć, jak agenty będą współpracować ze sobą i działać osobno w zależności od zadania:

![Architektura agentów](../../../translated_images/pl/agent-architecture.4fd5efa371e77a3c.webp)

W Lekcji 2 system rekomendujący zadania z GitHuba działa osobno. Jeśli chcesz uzyskać pomoc w wyszukiwaniu informacji lub programowaniu, skopiuj rekomendowane zgłoszenie do przepływu wdrożeniowego. Sam przepływ kieruje zadania między agentami wyszukiwania pracowników, nauki i programowania.

## Następne kroki

Skoro zaprojektowaliśmy już każdego agenta i nasz system agentowy, przejdźmy do następnej lekcji, w której opracujemy poszczególne agenty.!

## Materiały

- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenty promptowe w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie ze środowiska uruchomieniowego Microsoft Copilot z agentami promptowymi (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie środowiska uruchomieniowego Microsoft Copilot i odporność agentów hostowanych](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenty w Copilot Studio oparte na środowisku uruchomieniowym Microsoft Copilot](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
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