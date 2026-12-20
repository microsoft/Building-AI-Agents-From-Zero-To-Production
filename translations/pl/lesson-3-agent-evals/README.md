# Lekcja 3: Ewaluacja agentów w Microsoft Foundry

Witamy w trzeciej lekcji kursu **"Budowanie agentów AI od podstaw do wdrożenia produkcyjnego"** kursu!

W [Lekcji 2](../lesson-2-agent-development/README.md) zbudowałeś agentów. W tej lekcji
dowiesz się, jak odpowiedzieć na znacznie trudniejsze pytanie: **czy są dobre?** Wysłanie agenta, który
działa, jest łatwe; sprawdzenie, czy poprawnie kieruje żądania, opiera się na Twoich danych i właściwie korzysta z
narzędzi, odróżnia demonstrację od systemu produkcyjnego.

W tej lekcji omówimy:

- Dlaczego ewaluacja agentów ma znaczenie i czym różni się od tradycyjnego testowania
- Różnicę między **obserwowalnością**, **testami dymnymi**, a **ewaluacjami**
- Wieloagentowy przepływ pracy, który będziemy mierzyć
- Wbudowane ewaluatory **Microsoft Foundry** (trafność, oparcie na danych, dokładność wywołań narzędzi, wykorzystanie wyników narzędzi)
- Przewodnik krok po kroku po potoku ewaluacji w [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Jak go uruchomić i odczytać wyniki

---

## Dlaczego ewaluować agentów?

Tradycyjny test jednostkowy sprawdza, czy `add(2, 2) == 4`. Agenty nie działają w ten sposób — to samo
polecenie może za każdym razem wygenerować inną treść, narzędzia mogą być wywoływane w różnej kolejności, a
„poprawność” często jest kwestią stopnia, a nie wartości logicznej. Nie można sprawdzać dokładnych ciągów znaków.

Zamiast tego agentów ocenia się pod kątem **wymiarów jakości** za pomocą *ewaluatorów* (opartych na modelach,
nazywanych również „LLM jako sędzia”,) a także deterministycznych kontroli użycia narzędzi. Dzięki temu można sprawdzić na przykład:

- Czy odpowiedź rzeczywiście odnosi się do pytania? (**trafność**)
- Czy odpowiedź jest poparta pobranymi danymi, czy agent zmyśla? (**oparcie na danych**)
- Czy agent wywołał właściwe narzędzie z odpowiednimi argumentami? (**dokładność wywołań narzędzi**)
- Czy agent rzeczywiście wykorzystał to, co zwróciło narzędzie? (**wykorzystanie wyników narzędzi**)

### Trzy uzupełniające się warstwy jakości

Te techniki nie konkurują ze sobą — agent produkcyjny korzysta ze wszystkich trzech:

| Warstwa | Na jakie pytanie odpowiada | Koszt | Kiedy działa | Omówiono w |
|-------|--------------------|------|--------------|------------|
| **Obserwowalność / śledzenie** | *Co agent zrobił, krok po kroku?* | Pozyskiwanie i przechowywanie telemetrii może wiązać się z opłatami | Nieprzerwanie w środowisku produkcyjnym, po konfiguracji | tej lekcji |
| **Testy dymne** | *Czy agent jest osiągalny i stosuje się do podstawowego polecenia?* | Co najmniej jedno wywołanie działającego modelu | Ręcznie po wdrożeniu w ramach tego kursu | [Lekcja 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Ewaluacje** | *Na ile **dobre** są odpowiedzi?* | Wolniejsze, rozliczane według użycia modelu | Na żądanie / co noc / przed wydaniem | tej lekcji |

Testy dymne odpowiadają na pytanie „czy coś się zepsuło?”, a ewaluacje — „czy to jest dobre?”. Potrzebujesz obu.

---

## Wymagania wstępne

1. Ukończona [Lekcja 2](../lesson-2-agent-development/README.md) (agenty + magazyn wektorowy).
2. Projekt **Microsoft Foundry** z rolą **Foundry User** i wdrożeniem czatu dla modelu oceniającego. Sprawdź [wymagania wstępne ewaluacji w chmurze](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Uwierzytelniony interfejs wiersza poleceń platformy Azure** : `az login`.
4. **Python 3.12+** oraz aktywne środowisko wirtualne z Lekcji 2. W katalogu głównym repozytorium:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Użyj ponownie zmiennych środowiskowych z katalogu głównego repozytorium `.env`:

   | Zmienna | Przeznaczenie |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Punkt końcowy projektu Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Odczytywane przez agentów `FoundryChatClient` **oraz** pomocniczy skrypt ewaluacyjny. |
   | `FOUNDRY_MODEL` | Wdrożenie modelu, na którym działają **agenty** — (np. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Wdrożenie do obsługi żądań dotyczących kodowania (domyślnie przyjmuje wartość `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Magazyn wektorowy katalogu pracowników utworzony w Lekcji 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Wdrożenie modelu używane **przez ewaluatory** (domyślnie przyjmuje wartość `FOUNDRY_MODEL`, a następnie `gpt-5.1`) |

> Same ewaluatory również korzystają z modelu, więc `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> określa wdrożenie używane do oceniania — nie musi to być ten sam model, z którego korzystają
> agenty.

---

## Przepływ pracy poddawany ewaluacji

Aby coś ewaluować, najpierw trzeba to uruchomić. W tej lekcji ponownie wykorzystujemy **przepływ pracy wdrażania deweloperów**
wieloagentowy przepływ pracy: koordynator **segregujący zgłoszenia** przekazuje zadania trzem specjalistom.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

Przepływ pracy zbudowano przy użyciu orkiestracji **przekazywania zadań** w Microsoft Agent Framework. Kluczową
kwestią w ewaluacji jest to, że **każda tura agenta jest zapisywana po stronie serwera** i identyfikowana przez
`response_id`. Te identyfikatory przekazujemy usłudze ewaluacyjnej.

---

## Potok ewaluacji krok po kroku

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementuje sześciostopniowy potok. Oto, co robi każdy krok
i dlaczego.

### Krok 1 — Uruchom przepływ pracy i śledź identyfikatory odpowiedzi

Przykładowy kod przekazuje `store=True` w domyślnych opcjach każdego agenta i uruchamia `workflow.run(query, stream=True)`. Dla każdego agenta zapisuje każdą odrębną `AgentResponseUpdate.response_id`. Identyfikator odpowiedzi oznacza jedną zapisaną odpowiedź modelu, a nie całą konwersację. Zapisane odpowiedzi stanowią surowy
materiał do ewaluacji — oceniasz *rzeczywiste* odpowiedzi o charakterze produkcyjnym, a nie ponownie wygenerowane
odpowiedzi.

### Krok 2 — Podsumuj zebrane dane

Krótkie podsumowanie wyświetla liczbę odpowiedzi wygenerowanych przez każdego agenta, dzięki czemu możesz sprawdzić, czy przepływ pracy
rzeczywiście wykorzystał agentów, których chcesz ocenić.

### Krok 3 — Pobierz końcowe odpowiedzi

Ostatnia `response_id` jest pobierana dla każdego agenta za pośrednictwem zgodnego z OpenAI
klienta (`project_client.get_openai_client().responses.retrieve(...)`) projektu, aby umożliwić podgląd
tekstu, który zostanie oceniony.

### Krok 4 — Utwórz ewaluację

Ewaluacja jest tworzona przy użyciu czterech **wbudowanych ewaluatorów Foundry**:

| Ewaluator | `evaluator_name` | Co mierzy |
|-----------|------------------|------------------|
| Trafność | `builtin.relevance` | Czy odpowiedź odnosi się do prośby użytkownika? |
| Oparcie na danych | `builtin.groundedness` | Czy odpowiedź jest poparta pobranymi/danymi z narzędzi, (a nie zmyślona?)? |
| Dokładność wywołań narzędzi | `builtin.tool_call_accuracy` | Czy wywołano właściwe narzędzia z odpowiednimi argumentami? |
| Wykorzystanie wyników narzędzi | `builtin.tool_output_utilization` | Czy agent rzeczywiście wykorzystał w odpowiedzi wyniki działania narzędzi? |

Każdy ewaluator jest inicjowany przy użyciu wdrożenia określonego przez `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Dlaczego akurat te cztery??** Trafność i oparcie na danych mierzą *jakość odpowiedzi;*; dwa ewaluatory narzędzi
> mierzą *zachowanie agentowe* — aspekt całkowicie pomijany przez tradycyjne metryki NLP. W przypadku
> systemu wieloagentowego korzystającego z narzędzi to właśnie metryki narzędzi często ujawniają rzeczywiste regresje.

### Krok 5 — Uruchom ewaluację

Zebrane `response_id`są przekazywane do `evals.runs.create(...)` jako źródło danych. Usługa
ponownie przetwarza każdą zapisaną odpowiedź za pomocą każdego ewaluatora.

### Krok 6 — Monitoruj i odczytuj wyniki

Po zakończeniu przykładowy kod wyświetla liczbę wyników i
**`report_url`** — bezpośredni link do portalu Foundry, w którym można sprawdzić wyniki poszczególnych metryk,
liczbę zaliczonych/i niezaliczonych testów oraz pojedyncze ocenione odpowiedzi. Nieudane lub anulowane uruchomienie powoduje zgłoszenie błędu. Przykładowy kod kończy odpytywanie po 15 minutach; nie **anuluje** to uruchomienia w chmurze. Użyj wydrukowanego identyfikatora, aby sprawdzić je w portalu.

---

## Uruchomienie

```bash
python lesson-3-agent-evals/agent-evals.py
```

Domyślnie ewaluowana jest pierwsza przykładowa kwerenda
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dwie dodatkowe przykładowe kwerendy dotyczące nauki i kodowania
znajdują się w `run_evaluation_workflow()` — zamień `query` zmienną, aby przetestować scenariusze routingu
angażujące więcej agentów w jednym uruchomieniu.

Oczekiwany przebieg w konsoli:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Obserwowalność i śledzenie

Ewaluacje informują, *jak dobre* były odpowiedzi; **obserwowalność** pokazuje *co się wydarzyło,*
by je uzyskać. Skrypt ewaluacyjny korzysta z zapisanych identyfikatorów odpowiedzi i nie włącza śledzenia ani nie wymaga zasobu Application Insights. Aby z niego skorzystać, połącz Application Insights z projektem, zainstaluj opcjonalny eksporter w środowisku wirtualnym i włącz go raz w `create_agents`, zaraz po utworzeniu `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Użyj śledzenia, aby zbadać niski wynik: na przykład sprawdzić, czy agent ds. pracowników w ogóle wywołał wyszukiwanie plików. W przypadku rzeczywistych danych pracowników wyłącz rejestrowanie poufnych treści. Pozyskiwanie i przechowywanie telemetrii może wiązać się z opłatami.

---

## Od „działa” do „jest dobre”: jak wykorzystać to w praktyce

- **Kontrola przed wydaniem.** Uruchamiaj ewaluacje na stałym zestawie reprezentatywnych kwerend przed
  wdrożeniem nowego polecenia lub modelu. Porównuj wyniki z poprzednią wersją — spadek traktuj jako
  regresję.
- **Nocny sygnał jakości.** Zaplanuj ewaluację, aby wykrywać odchylenia spowodowane zmianami danych lub
  zależności.
- **Połącz z testami dymnymi.** Uruchom [test dymny z Lekcji 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  na wdrożonym punkcie końcowym. Wykorzystuj ewaluacje zaplanowane lub wykonywane przed wydaniem do dokładniejszej kontroli jakości; w tym kursie żadne z tych testów działających na żywo nie uruchamia się automatycznie przy każdym scaleniu.

---

## Informacja o zgodności zestawu SDK

Przykład korzysta z klienta OpenAI przypisanego do projektu i [kontraktu ewaluacyjnego dla zapisanych odpowiedzi](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Podczas wykonywania instrukcji zachowaj przypięte zależności kursu. Jeśli metryka dotycząca narzędzi nie ma wyniku, sprawdź, czy dana odpowiedź rzeczywiście zawierała wywołanie narzędzia lub jego wynik; sama odpowiedź przekazująca zadanie nie jest kompletną odpowiedzią.

Biblioteka klienta OpenAI może wyświetlać ostrzeżenie o wycofaniu interfejsu Evals API firmy OpenAI. Ten przykład wywołuje **punkt końcowy projektu Foundry**, — `api.openai.com`; skorzystaj z powyższego przewodnika Microsoft Foundry, aby poznać kontrakt usługi Azure.

---

## Co dalej?

Ewaluacja nie kończy się w chwili uruchomienia. [Lekcja 12](../lesson-12-production-monitoring/README.md) ocenia ruch na żywo dzięki ciągłej ewaluacji, [Lekcja 9](../lesson-9-agent-optimizer/README.md) automatycznie ulepsza agenta, korzystając z zestawu danych ewaluacyjnych (w wersji zapoznawczej), a [Lekcja 13](../lesson-13-agent-cicd/README.md) zmienia ewaluacje i testy dymne w kontrole żądań ściągnięcia.

---

## Materiały

- [Ewaluacja generatywnych modeli i aplikacji AI (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Wbudowane ewaluatory generatywnej sztucznej inteligencji](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Obserwowalność w Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkiestracja przekazywania zadań przez agenta](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Omówienie Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenty oparte na promptach w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie z platformy Microsoft Copilot harness z agentami opartymi na promptach (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie platformy Microsoft Copilot harness i odporność hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenty oparte na platformie Microsoft Copilot harness w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i opartych na niestandardowym silniku dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Omówienie śledzenia agentów i zagadnienia dotyczące kosztów](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->