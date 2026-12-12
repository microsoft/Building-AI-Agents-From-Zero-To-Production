# Lekcja 7: Orkiestracja wielu agentów i komunikacja agent-agent (A2A)

Po [Lekcji 6](../lesson-6-toolbox/README.md) możesz tworzyć zarządzane narzędzia i hostowane agenty.
Jednak rzeczywiste systemy rzadko korzystają z **jednego** agenta. Wraz ze wzrostem skali łączysz **wiele** agentów — część z nich
należy do Ciebie, część do innych zespołów, a część działa w zupełnie innych organizacjach. Ta lekcja dotyczy tego,
jak agenty współpracują **ze sobą**.

Jeden z rodzajów projektowania systemów wieloagentowych poznano już w
[Lekcji 2 `agent-orchestration.py`](../lesson-2-agent-development/README.md): to wzorzec **przekazania**
, w którym agent sortujący kieruje zadania do wyspecjalizowanych agentów **w ramach jednego procesu**. W tej lekcji przejdziemy
poziom wyżej — do **komunikacji agent-agent (A2A)**, , otwartego protokołu dla agentów działających jako niezależne
**usługi sieciowe** i komunikujących się ze sobą ponad granicami procesów, zespołów i organizacji.

## Cele nauki

Po ukończeniu tej lekcji będziesz umieć:

- Wyjaśnić różnicę między **orkiestracją w procesie** (przekazującą/przepływową) a
  **komunikacją agent-agent (A2A)** oraz wybrać właściwe rozwiązanie.
- Opisać podstawowe elementy A2A: **kartę agenta**, **umiejętności**, **zadania**, i **wykrywanie**.
- **Udostępnić** agenta Microsoft Agent Framework jako usługę A2A za pomocą `A2AExecutor`.
- **Korzystać z** zdalnego agenta jako równorzędnego uczestnika sieci za pomocą `A2AAgent`.
- Zastosować zagadnienia korporacyjne do A2A: **zabezpieczenia, tożsamość, nadzór, obserwowalność i koszty**.

---

## Wymagania wstępne

1. Ukończona [Lekcja 2](../lesson-2-agent-development/README.md) (dotycząca tworzenia agentów i orkiestracji).
2. W przypadku **serwera**, potrzebny jest **projekt Microsoft Foundry** z `gpt-5-codex` wdrożeniem, a także
   **Azure CLI** z uwierzytelnioną sesją `az login`. Lokalny klient nie potrzebuje poświadczeń platformy Azure.
3. **Python 3.12+** z zainstalowanymi zależnościami kursu (`python -m pip install -r requirements.txt`
   uruchomionymi z katalogu głównego repozytorium). Adapter `agent-framework-a2a` **jest** w wersji zapoznawczej; przykład korzysta z
   pakietu A2A Python SDK w wersji 1.x z dodatkiem `http-server` oraz Uvicorn do obsługi HTTP.
4. Ustaw `FOUNDRY_PROJECT_ENDPOINT` w katalogu głównym `.env`. Jeśli wdrożenie kodujące ma niestandardową
   nazwę, ustaw ją jako `FOUNDRY_CODING_MODEL` ; domyślna nazwa to `gpt-5-codex`.

---

## 1. Dwa sposoby współpracy agentów

Nie istnieje jeden uniwersalny wzorzec „wieloagentowy”. Wybierz ten, który odpowiada Twoim **granicom**:

| Wzorzec | Gdzie działają agenty | Jak się łączą | Kiedy używać |
|---------|------------------|------------------|----------|
| **Przekazanie / przepływ** (Lekcja 2) | Jeden proces, jedna baza kodu | Graf w pamięci (`HandoffBuilder`, `WorkflowBuilder`) | Wszystkie agenty należą do Ciebie i wdrażasz je razem. |
| **Komunikacja agent-agent (A2A)** (ta lekcja) | Oddzielne usługi, oddzielne cykle życia | Otwarty **protokół A2A** przez HTTP, z wykrywaniem za pomocą **kart agentów** | Agenty należą do różnych zespołów/lub organizacji, skalują się niezależnie albo są napisane w różnych frameworkach. |

Przekazanie dotyczy **kierowania zadaniami wewnątrz aplikacji**. A2A dotyczy **łączenia agentów jako
niezależnych usług** — odpowiednika przejścia od wywołań funkcji do mikrousług w przypadku agentów.

Niestandardowa orkiestracja wieloagentowa i sieciowe agenty A2A, które tu utworzysz, odpowiadają ścieżce
**hostowanego agenta** w Foundry; agenty niestandardowego silnika Microsoft 365 Copilot **niestandardowego silnika** również obsługują
scenariusze agent-agent.
Harnes Microsoft Copilot **(w wersji zapoznawczej)** w Foundry może delegować zadania do wbudowanych podagentów, ale
nie jest to ta sama granica co w przypadku niezależnie wdrożonych, sieciowych agentów A2A.
Zarządzane narzędzie A2A w Foundry [zarządzane narzędzie A2A](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
to osobny sposób na **wywoływanie** zdalnych agentów: `a2a` dla protokołu 1.0 jest ogólnie dostępne;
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

> **Można je łączyć.** Orkiestrator utworzony za pomocą `HandoffBuilder` może uwzględniać **zdalne agenty A2A**
> jako uczestników — kierowanie z poziomu procesu do usług, które mogą działać w dowolnym miejscu.

---

## 2. Podstawowe elementy A2A

A2A to **otwarty protokół** (niezwiązany wyłącznie z Microsoft), dlatego z agenta A2A mogą korzystać Microsoft
Agent Framework, LangGraph, kod niestandardowy lub rozwiązania innej firmy. Istotne są cztery pojęcia:

- **Karta agenta** — niewielki dokument JSON, publikowany pod adresem
  `/.well-known/agent-card.json`, który podaje **nazwę, opis, adres URL, wersję,
  umiejętności i możliwości agenta**. . Dzięki temu klient **wykrywa** możliwości zdalnego agenta.
- **Umiejętności** — zadeklarowane czynności, które agent może wykonywać (`id`, `name`, `description`, `tags`,
  `examples`). Klienci (i modele) korzystają z nich, aby zdecydować, czy wywołać agenta.
- **Zadania** — usługa może bezpośrednio zwrócić wiadomość albo śledzić żądanie jako **zadanie** (przesłane →
  w toku → ukończone/niepowodzenie). Ten serwer śledzi zadania w pamięci i publikuje
  przesyłany strumieniowo tekst jako **artefakt**: — wynik, który klient odczytuje z ukończonego zadania.
- **Wykrywanie** — klient, mając tylko adres URL, pobiera kartę agenta i wie, jak wywołać agenta.

---

## 3. Udostępnianie agenta jako usługi A2A — `a2a_server.py`

Część **budująca/serwer** opakowuje asystenta kodującego za pomocą `A2AExecutor`. W
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` są dwie czynności. Po pierwsze, karta agenta
deklaruje `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`: klient
poznaje zarówno adres, na który ma wysłać wiadomość, jak i sposób jej kodowania. Po drugie, serwer udostępnia dwie trasy:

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
Element `FoundryTextExecutor` przykładu zachowuje jeden szczegół strumienia Responses: końcowy
zrzut tekstu **zastępuje** fragmenty przesyłane strumieniowo, zamiast ponownie dołączać odpowiedź na końcu.
Karta agenta sprawia, że agent jest **wykrywalny** dla każdego klienta A2A.

---

## 4. Korzystanie ze zdalnego agenta — `a2a_client.py`

Część **korzystająca** łączy się ze zdalnym agentem **za pomocą adresu URL**, , pobiera jego kartę agenta i wywołuje go
dokładnie tak jak agenta lokalnego. Zobacz [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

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

Tutaj `url` znajduje się podstawowy adres URL zaufanego serwera. Przekazanie samego `url` do `A2AAgent` utworzyłoby
minimalną kartę zamiast pobrać opublikowaną kartę.

Na tym polega A2A: z punktu widzenia wywołującego zdalny agent zachowuje się jak każdy inny
`agent_framework` agent, więc można włączyć go do przepływu pracy lub przekazać mu zadanie — mimo że działa
w innym procesie, na innej maszynie i należy do innego zespołu.

### Uruchom cały przykład

Uruchom te polecenia z **katalogu głównego repozytorium**, korzystając ze środowiska kursu w obu terminalach.

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

Zobaczysz odpowiedź asystenta kodującego przesyłaną przez protokół A2A. Otwórz
`http://localhost:9000/.well-known/agent-card.json` w przeglądarce, aby zobaczyć opublikowaną kartę agenta.
Jeśli port 9000 jest zajęty, zmień oba wystąpienia `A2A_PORT` oraz `A2A_SERVER_URL` w `.env`. Pozostaw `A2A_HOST`
na adresie loopback: demonstracja nie ma **uwierzytelniania**. . Zatrzymaj serwer, naciskając Ctrl+C.

**Bez platformy Azure:** uruchom `python -m unittest discover -s tests -p test_toolbox_a2a.py`. Test A2A
uruchamia serwer na dostępnym porcie loopback, wykrywa kartę agenta i wysyła rzeczywiste żądanie
JSON-RPC przez `A2AAgent`. Zamiast agenta korzystającego z modelu używany jest agent deterministyczny.

---

## 5. Zagadnienia korporacyjne

Przekształcenie agentów w usługi sieciowe wiąże się z tymi samymi zagadnieniami co każdy system rozproszony —
oraz kilkoma kwestiami specyficznymi dla AI:

- **Tożsamość i uwierzytelnianie.** Pola karty agenta `security_schemes` i `security_requirements`
  **opisują**, , ale nie wymuszają uwierzytelniania. Przed wdrożeniem wymuś uwierzytelnianie i
  autoryzuj zadanie każdego wywołującego oraz jego identyfikatory kontekstu. Klienci mogą dołączać poświadczenia za pomocą
  `auth_interceptor`; w przypadku agentów sieciowych używaj HTTPS i zaufanych adresów URL.
- **Nadzór.** Połącz A2A z [zestawem narzędzi z Lekcji 6](../lesson-6-toolbox/README.md): zdalny
  agent można opublikować jako **narzędzie A2A** w zarządzanym zestawie narzędzi, aby centralnie stosować RBAC, wstrzykiwanie poświadczeń
  i zasady ochronne.
- **Obserwowalność.** Żądanie przekracza teraz granice procesów, dlatego propaguj śledzenie wzdłuż całego wywołania.
  Włącz [obserwowalność Foundry / OpenTelemetry](../lesson-3-agent-evals/README.md) w **zarówno** orkiestratorze, jak i każdym zdalnym agencie, aby uzyskać jeden ślad obejmujący całą ścieżkę.
  oraz każdym zdalnym agencie, aby uzyskać jeden ślad obejmujący całą ścieżkę.
- **Wersjonowanie.** Karta agenta zawiera `version`. Traktuj ją jak interfejs API: zmiany rozszerzające są bezpieczne;
  zmiana kontraktu umiejętności wymaga nowej wersji i okresu migracji dla użytkowników.
- **Niezawodność.** Zdalne agenty mogą ulegać awariom niezależnie od siebie. Ustaw limity czasu (`A2AAgent(timeout=...)`) i
  obsługuj częściowe awarie. `InMemoryTaskStore` traci zadania po ponownym uruchomieniu; repliki produkcyjne wymagają
  współdzielonego, trwałego magazynu z kontrolą własności.
- **Koszty.** Zdalny agent może wykonać zero, jedno lub kilka wywołań modelu. Rozsyłanie zapytań może zwielokrotnić
  koszty tokenów; zamiast rozsyłać zapytanie do wielu agentów, lepiej skierować je do **jednego** odpowiedniego agenta.

Jeśli agent ma uruchamiać się później według harmonogramu lub w reakcji na zdarzenie, zamiast od razu wywoływać innego agenta, zobacz
[Lekcję 10: procedury](../lesson-10-routines/README.md) (wersja zapoznawcza).

---

## Ćwiczenia praktyczne

1. **Dodaj drugą usługę.** Skopiuj `a2a_server.py` aby udostępnić agenta **wyszukiwania pracowników** na porcie
   9001, z własną kartą agenta i umiejętnościami. Uruchom obie usługi i wywołaj każdą z nich z klienta.
2. **Orkiestruj zdalne agenty.** Zbuduj niewielki `HandoffBuilder` (lub zwykły router) z uczestnikami,
   wśród których `A2AAgent`znajdują się dwa elementy wskazujące na Twoje usługi. Kieruj zapytania do właściwej z nich.
3. **Zabezpiecz połączenie.** Dodaj `auth_interceptor` do klienta i wymagaj tokenu okaziciela na serwerze.
   Co się stanie, jeśli zabraknie tokenu? Gdzie przechowywać go w środowisku produkcyjnym?
4. **Przekazanie a A2A.** Napisz dwa krótkie akapity: kiedy zachować przekazanie w procesie z Lekcji 2,
   a kiedy uzasadniona jest dodatkowa złożoność A2A? Podaj konkretny przykład każdego przypadku.

---

## Materiały

- [Samodzielne hostowanie agentów A2A — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [Możliwości przepływów pracy i orkiestracja wielu agentów — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [Specyfikacja protokołu A2A](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Łączenie z punktem końcowym A2A z poziomu Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenty promptów w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie z harnesu Microsoft Copilot z agentami promptów (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie harnesu Microsoft Copilot i odporność hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenty oparte na harnesie Microsoft Copilot w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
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