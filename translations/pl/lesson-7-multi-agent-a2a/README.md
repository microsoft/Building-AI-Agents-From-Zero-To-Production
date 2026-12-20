# Lekcja 7: Orkiestracja wielu agentów i komunikacja agent–agent (A2A)

Po [Lekcji 6](../lesson-6-toolbox/README.md) możesz tworzyć zarządzane narzędzia i hostowane agenty.
Jednak rzeczywiste systemy rzadko korzystają z **jednego** agenta. Wraz ze wzrostem skali łączysz **wiele** agentów — niektóre
należą do Ciebie, inne do innych zespołów, a jeszcze inne działają w zupełnie innych organizacjach. Ta lekcja dotyczy tego,
jak agenty współpracują **ze sobą**.

Jeden z rodzajów projektowania systemów wieloagentowych poznano już w
[Lekcji 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): to wzorzec **przekazywania**
, w którym agent triage kieruje zadania do wyspecjalizowanych agentów **w ramach jednego procesu**. Ta lekcja idzie
o poziom wyżej — do **komunikacji agent–agent (A2A)**, otwartego protokołu dla agentów działających jako niezależne
**usługi sieciowe** i komunikujących się ze sobą ponad granicami procesów, zespołów i organizacji.

## Cele nauki

Po zakończeniu tej lekcji będziesz umieć:

- Wyjaśnić różnicę między **orkiestracją w ramach procesu** (przekazywania/zadań) a
  **komunikacją agent–agent (A2A)** oraz wybrać odpowiednie rozwiązanie.
- Opisać podstawowe elementy A2A: **kartę agenta**, **umiejętności**, **zadania**, i **wykrywanie**.
- **Udostępnić** agenta Microsoft Agent Framework jako usługę A2A za pomocą `A2AExecutor`.
- **Korzystać z** zdalnego agenta jako partnera sieciowego za pomocą `A2AAgent`.
- Stosować zagadnienia dotyczące przedsiębiorstw w A2A: **bezpieczeństwo, tożsamość, ład, obserwowalność i koszty**.

---

## Wymagania wstępne

1. Ukończona [Lekcja 2](../lesson-2-agent-development/README.md) (dotycząca tworzenia i orkiestracji agentów).
2. W przypadku **serwera**, — **projekt Microsoft Foundry** z `gpt-5-codex` wdrożeniem oraz
   **Azure CLI** z uwierzytelnieniem za pomocą `az login`. Lokalny klient nie potrzebuje poświadczeń platformy Azure.
3. **Python 3.12+** z zainstalowanymi zależnościami kursu (`python -m pip install -r requirements.txt`
   z katalogu głównego repozytorium). `agent-framework-a2a` **Adapter** jest w wersji wstępnej; przykład korzysta z
   pakietu A2A Python SDK w wersji 1.x z dodatkiem `http-server` oraz Uvicorn do udostępniania przez HTTP.
4. Ustaw `FOUNDRY_PROJECT_ENDPOINT` w katalogu głównym `.env`. Jeśli wdrożenie modelu ma niestandardową
   nazwę, ustaw `FOUNDRY_CODING_MODEL` na tę nazwę; domyślnie jest to `gpt-5-codex`.

---

## 1. Dwa sposoby współpracy agentów

Nie ma jednego uniwersalnego wzorca „wieloagentowego”. Wybierz taki, który pasuje do Twojej **granicy**:

| Wzorzec | Gdzie działają agenty | Jak się łączą | Kiedy używać |
|---------|------------------|------------------|----------|
| **Przekazywanie / zadań** (Lekcja 2) | Jeden proces, jedna baza kodu | Graf w pamięci (`HandoffBuilder`, `WorkflowBuilder`) | Wszystkie agenty należą do Ciebie i wdrażasz je razem. |
| **Komunikacja agent–agent (A2A)** (ta lekcja) | Oddzielne usługi, niezależne cykle życia | Otwarty **protokół A2A** przez HTTP, z wykrywaniem za pomocą **kart agentów** | Agenty należą do różnych zespołów/lub organizacji, skalują się niezależnie albo są napisane w różnych środowiskach. |

Przekazywanie zadań dotyczy **kierowania w obrębie aplikacji**. A2A dotyczy **łączenia agentów jako
niezależnych usług** — odpowiednika przejścia od wywołań funkcji do mikrousług w przypadku agentów.

Niestandardowa orkiestracja wielu agentów i połączone siecią agenty A2A, które tutaj tworzysz, wpisują się w ścieżkę
**hostowanego agenta** w Foundry; agenty **niestandardowego silnika Microsoft 365 Copilot** również obsługują
scenariusze komunikacji agent–agent.
Środowisko Microsoft Copilot **(w wersji zapoznawczej)** w Foundry może delegować zadania do wbudowanych podagentów, ale
to nie jest ta sama granica co w przypadku niezależnie wdrażanych, połączonych siecią agentów A2A.
Zarządzane narzędzie A2A w Foundry [zarządzane narzędzie A2A](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
to odrębny sposób na **wywoływanie** zdalnych agentów: `a2a` dla protokołu 1.0 jest ogólnie dostępna;
`a2a_preview` dla protokołu 0.3 pozostaje w wersji zapoznawczej. Tutaj samodzielnie uruchamiasz **serwer i klienta**;
żadne z nich nie jest wdrażane przez przykład.

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **Łączą się.** Orkiestrator utworzony za pomocą `HandoffBuilder` może mieć **zdalne agenty A2A**
> jako uczestników — kierowanie w ramach procesu do usług, które mogą działać w dowolnym miejscu.

---

## 2. Podstawowe elementy A2A

A2A to **otwarty protokół** (niezwiązany wyłącznie z Microsoft), dlatego z agenta A2A mogą korzystać Microsoft
Agent Framework, LangGraph, niestandardowy kod lub stos technologiczny innej firmy. Istotne są cztery pojęcia:

- **Karta agenta** — niewielki dokument JSON publikowany pod adresem
  `/.well-known/agent-card.json`, który zawiera informacje o **nazwie, opisie, adresie URL, wersji,
  umiejętnościach i możliwościach**. W ten sposób klient **odkrywa** możliwości zdalnego agenta.
- **Umiejętności** — zadeklarowane działania, które agent potrafi wykonać (`id`, `name`, `description`, `tags`,
  `examples`). Klienci (i modele) wykorzystują je, aby zdecydować, czy wywołać agenta.
- **Zadania** — usługa może bezpośrednio zwrócić wiadomość albo śledzić żądanie jako **zadanie** (przesłane →
  w toku → ukończone/niepowodzenie). Ten serwer śledzi zadania w pamięci i publikuje
  strumieniowany tekst jako **artefakt**: wynik odczytywany przez klienta z ukończonego zadania.
- **Wykrywanie** — klient, któremu podano tylko adres URL, pobiera kartę agenta i wie, jak go wywołać.

---

## 3. Udostępnianie agenta jako usługi A2A — `a2a_server.py`

Strona **budowania/i udostępniania** opakowuje asystenta programistycznego za pomocą `A2AExecutor`. W
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` wykonuje dwie czynności. Po pierwsze, jego karta agenta
deklaruje `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
poznaje zarówno adres, na który ma wysłać wiadomość, jak i sposób jej zakodowania. Po drugie, serwer udostępnia dwie trasy:

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

Zwróć uwagę, że kod agenta pozostaje **niezmieniony** — `A2AExecutor` dostosowuje istniejącego agenta do protokołu.
Przykład `FoundryTextExecutor` zachowuje jeden szczegół strumienia Responses: końcowa
migawka tekstu **zastępuje** strumieniowane fragmenty, zamiast ponownie dopisywać odpowiedź.
Karta agenta sprawia, że agent jest **możliwy do wykrycia** przez dowolnego klienta A2A.

---

## 4. Korzystanie ze zdalnego agenta — `a2a_client.py`

Strona **korzystania** łączy się ze zdalnym agentem **za pomocą adresu URL**, pobiera jego kartę agenta i wywołuje go
dokładnie tak samo jak agenta lokalnego. Zobacz [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

Tutaj `url` znajduje się podstawowy adres URL zaufanego serwera. Podanie wyłącznie `url` spowodowałoby `A2AAgent` utworzenie
minimalnej karty zamiast pobrania opublikowanej karty.

Na tym polega A2A: z perspektywy wywołującego zdalny agent zachowuje się jak każdy inny
`agent_framework` agent, więc można włączyć go do przepływu pracy lub przekazać mu zadanie — mimo że działa
w innym procesie, na innym komputerze i należy do innego zespołu.

### Uruchom przykład od początku do końca

Uruchom te polecenia z **katalogu głównego repozytorium**, w środowisku kursu, w obu terminalach.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Zobaczysz odpowiedź asystenta programistycznego przesłaną przez protokół A2A. Otwórz
`http://localhost:9000/.well-known/agent-card.json` w przeglądarce, aby zobaczyć opublikowaną kartę agenta.
Jeśli port 9000 jest zajęty, zmień zarówno `A2A_PORT` jak i `A2A_SERVER_URL` w `.env`. Pozostaw `A2A_HOST`
na interfejsie loopback: demonstracja nie ma **uwierzytelniania**. Zatrzymaj serwer, naciskając Ctrl+C.

**Bez platformy Azure:** uruchom `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Test A2A
uruchamia serwer na dostępnym porcie interfejsu loopback, pobiera kartę agenta i wysyła rzeczywiste
żądanie JSON-RPC przez `A2AAgent`. Zastąpiono tylko agenta korzystającego z modelu agentem deterministycznym.

---

## 5. Zagadnienia dotyczące przedsiębiorstw

Przekształcenie agentów w usługi sieciowe wiąże się z takimi samymi zagadnieniami jak w przypadku każdego systemu rozproszonego —
a także kilkoma dodatkowymi kwestiami specyficznymi dla AI:

- **Tożsamość i uwierzytelnianie.** Pola karty agenta `security_schemes` i `security_requirements`
  **opisują**, uwierzytelnianie, ale go nie wymuszają. Przed wdrożeniem wymuś uwierzytelnianie i
  autoryzuj zadanie każdego wywołującego oraz jego identyfikatory kontekstu. Klienci mogą dołączać poświadczenia za pomocą
  `auth_interceptor`; używaj HTTPS i zaufanych adresów URL agentów dla partnerów sieciowych.
- **Ład.** Połącz A2A z [Toolbox z Lekcji 6](../lesson-6-toolbox/README.md): zdalny
  agent można opublikować jako **narzędzie A2A** w zarządzanym zestawie narzędzi, aby centralnie stosować RBAC, wstrzykiwanie poświadczeń
  i zasady zabezpieczeń.
- **Obserwowalność.** Żądanie przekracza teraz granice procesów, dlatego propaguj śledzenie przez całe wywołanie.
  Włącz [obserwowalność Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) dla **obu** elementów:
  orkiestratora i każdego zdalnego agenta, aby uzyskać jeden ślad obejmujący cały proces.
- **Wersjonowanie.** Karta agenta zawiera `version`. Traktuj ją jak API: zmiany przyrostowe są bezpieczne;
  zmiana kontraktu umiejętności w sposób niezgodny wstecz wymaga nowej wersji i okresu migracji dla użytkowników.
- **Niezawodność.** Zdalne agenty mogą niezależnie ulegać awariom. Ustaw limity czasu (`A2AAgent(timeout=...)`) i
  obsługuj częściowe awarie. `InMemoryTaskStore` traci zadania po ponownym uruchomieniu; repliki produkcyjne wymagają
  współdzielonego, trwałego magazynu z kontrolą własności.
- **Koszty.** Zdalny agent może wykonać zero, jedno lub kilka wywołań modelu. Rozsyłanie zadań może zwielokrotnić
  koszt tokenów; zamiast rozsyłać zadanie do wielu agentów, kieruj je do **jednego** odpowiedniego agenta.

Jeśli agent ma działać później według harmonogramu lub w reakcji na zdarzenie, zamiast od razu wywoływać innego agenta, zobacz
[Lekcja 10: procedury](../lesson-10-routines/README.md) (wersja zapoznawcza).

---

## Ćwiczenia praktyczne

1. **Dodaj drugą usługę.** Skopiuj `a2a_server.py` aby udostępnić agenta **employee-search** na porcie
   9001, z własną kartą agenta i umiejętnościami. Uruchom oba serwery i wywołaj każdy z nich z klienta.
2. **Orkiestruj zdalne agenty.** Utwórz prosty `HandoffBuilder` (router lub router bez modelu) którego uczestnikami
   będą dwa `A2AAgent`wskazujące Twoje dwie usługi. Kieruj zapytania do właściwej z nich.
3. **Zabezpiecz komunikację.** Dodaj `auth_interceptor` do klienta i wymagaj tokenu bearer na serwerze.
   Co się stanie, jeśli zabraknie tokenu? Gdzie przechowywać token w środowisku produkcyjnym?
4. **Przekazywanie zadań a A2A.** Napisz dwa krótkie akapity: kiedy zachować przekazywanie zadań w ramach procesu z Lekcji 2,
   a kiedy dodatkowa złożoność A2A jest uzasadniona? Podaj konkretny przykład każdego przypadku.

---

## Materiały

- [Samodzielne hostowanie agentów A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Możliwości przepływów pracy i orkiestracja wielu agentów — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specyfikacja protokołu A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Łączenie z punktem końcowym A2A z poziomu Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenty promptów w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie ze środowiska Microsoft Copilot z agentami promptów (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie środowiska Microsoft Copilot i odporność hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenty oparte na środowisku Microsoft Copilot w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów niestandardowego silnika dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Łączenie ze zdalnymi agentami A2A za pomocą Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**Poprzednia:** [Lekcja 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->