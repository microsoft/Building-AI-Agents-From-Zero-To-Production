# Lekcja 3: Oceny agentów za pomocą Microsoft Foundry

Witamy na trzeciej lekcji kursu **"Tworzenie agentów AI od podstaw do wdrożenia produkcyjnego"** !!

W [Lekcji 2](../lesson-2-agent-development/README.md) utworzono agentów. W tej lekcji
dowiesz się, jak odpowiedzieć na znacznie trudniejsze pytanie: **czy działają wystarczająco dobrze?** Wdrożenie agenta, który
działa, jest łatwe; sprawdzenie, czy poprawnie kieruje żądania, opiera się na Twoich danych i właściwie korzysta z
narzędzi, odróżnia wersję demonstracyjną od systemu produkcyjnego.

W tej lekcji omówimy:

- Dlaczego ocena agentów ma znaczenie i czym różni się od tradycyjnego testowania
- Różnicę między **obserwowalnością**, **testami dymnymi**, a **ocenami**
- Przepływ pracy z wieloma agentami, który będziemy mierzyć
- Wbudowane ewaluatory **Microsoft Foundry** (trafność, ugruntowanie, poprawność wywołań narzędzi, wykorzystanie wyników narzędzi)
- Instruktaż krok po kroku dotyczący potoku oceny w [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Jak go uruchomić i odczytać wyniki

---

## Dlaczego oceniać agentów?

Tradycyjny test jednostkowy sprawdza, czy `add(2, 2) == 4`. Agenty nie działają w ten sposób — ta sama
podpowiedź może za każdym razem dać inny tekst odpowiedzi, narzędzia mogą być wywoływane w różnej kolejności, a
„poprawność” często jest kwestią stopnia, a nie wartością logiczną. Nie można sprawdzać dokładnego brzmienia tekstu.

Zamiast tego ocenia się agentów pod kątem **wymiarów jakości** za pomocą opartych na modelach *ewaluatorów* (zwanych także
„LLM-as-a-judge”) oraz deterministycznych kontroli użycia narzędzi. Dzięki temu można sprawdzić między innymi:

- Czy odpowiedź rzeczywiście odnosiła się do pytania? (**trafność**)
- Czy odpowiedź jest poparta pobranymi danymi, czy agent zmyślił informacje? (**ugruntowanie**)
- Czy agent wywołał właściwe narzędzie z właściwymi argumentami? (**poprawność wywołania narzędzia**)
- Czy agent rzeczywiście wykorzystał zwrócone przez narzędzie dane? (**wykorzystanie wyników narzędzi**)

### Trzy uzupełniające się warstwy jakości

To nie są konkurencyjne techniki — agent produkcyjny korzysta ze wszystkich trzech:

| Warstwa | Na jakie pytanie odpowiada | Koszt | Kiedy jest uruchamiana | Omówiono w |
|-------|--------------------|------|--------------|------------|
| **Obserwowalność / i śledzenie** | *Co robił agent, krok po kroku?* | Pozyskiwanie i przechowywanie danych telemetrycznych może wiązać się z opłatami | Ciągle w środowisku produkcyjnym, po skonfigurowaniu | tej lekcji |
| **Testy dymne** | *Czy agent jest osiągalny i stosuje się do podstawowej podpowiedzi?* | Jedno lub więcej wywołań działającego modelu | Ręcznie po wdrożeniu w ramach tego kursu | [Lekcja 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Oceny** | *Na ile **dobre** są odpowiedzi?* | Wolniejsze, rozliczane według użycia modelu | Na żądanie / co noc / przed wydaniem | tej lekcji |

Testy dymne odpowiadają na pytanie „czy coś się zepsuło?”, a oceny — „czy to działa dobrze?”. Potrzebujesz obu.

---

## Wymagania wstępne

1. Ukończona [Lekcja 2](../lesson-2-agent-development/README.md) (agenci + wektorowy magazyn danych).
2. Projekt **Microsoft Foundry** z rolą **Foundry User** i wdrożeniem czatu dla sędziego. Sprawdź [wymagania wstępne dotyczące oceny w chmurze](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Uwierzytelnij się za pomocą** interfejsu wiersza poleceń platformy Azure: `az login`.
4. **Python 3.12+** i aktywuj środowisko wirtualne z Lekcji 2. W katalogu głównym repozytorium:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Użyj ponownie zmiennych z katalogu głównego repozytorium `.env`:

   | Zmienna | Zastosowanie |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Punkt końcowy projektu Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Odczytywane przez agentów z `FoundryChatClient` **i** pomocniczy skrypt oceny. |
   | `FOUNDRY_MODEL` | Wdrożenie modelu, na którym **agenci** działają (np. `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Wdrożenie obsługujące żądania kodowania (domyślnie używane `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | Wektorowy magazyn danych katalogu pracowników utworzony w Lekcji 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Wdrożenie modelu używane **przez ewaluatory** (domyślnie używane `FOUNDRY_MODEL`, a następnie `gpt-5.1`) |

> Same ewaluatory również korzystają z modelu, więc `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> określa, które wdrożenie będzie oceniać — nie musi to być ten sam model, którego używają
> agenci.

---

## Przepływ pracy, który oceniamy

Aby coś ocenić, najpierw trzeba to uruchomić. W tej lekcji ponownie wykorzystujemy **przepływ pracy wdrażania programistów**
z wieloma agentami: koordynator **kierujący** przekazuje zadania trzem specjalistom.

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

Przepływ pracy jest zbudowany przy użyciu **przekazywania zadań** w ramach orkiestracji Microsoft Agent Framework. Kluczową
kwestią przy ocenie jest to, że **każda tura agenta jest utrwalana po stronie serwera** i identyfikowana za pomocą
`response_id`. Te identyfikatory przekazujemy usłudze oceny.

---

## Potok oceny krok po kroku

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementuje sześciostopniowy potok. Oto, co robi każdy krok
i dlaczego.

### Krok 1 — Uruchom przepływ pracy i śledź identyfikatory odpowiedzi

Przykładowy kod przekazuje `store=True` w domyślnych opcjach każdego agenta i uruchamia `workflow.run(query, stream=True)`. Dla każdego agenta zapisuje każdą odrębną `AgentResponseUpdate.response_id`. Identyfikator odpowiedzi wskazuje jedną zapisaną odpowiedź modelu, a nie całą rozmowę. Utrwalone odpowiedzi to surowy
materiał do oceny — oceniasz *rzeczywiste* odpowiedzi przypominające te z produkcji, a nie ponownie wygenerowane
odpowiedzi.

### Krok 2 — Podsumuj zebrane dane

Krótkie podsumowanie wyświetla liczbę odpowiedzi każdego agenta, dzięki czemu możesz sprawdzić, czy przepływ pracy
rzeczywiście uruchomił agentów, których chcesz ocenić.

### Krok 3 — Pobierz końcowe odpowiedzi

Dla każdego agenta pobierana jest ostatnia `response_id` za pośrednictwem zgodnego z OpenAI klienta projektu
klienta (`project_client.get_openai_client().responses.retrieve(...)`) dzięki czemu możesz podejrzeć
tekst, który zostanie oceniony.

### Krok 4 — Utwórz ocenę

Ocena jest tworzona przy użyciu czterech **wbudowanych ewaluatorów Foundry**:

| Ewaluator | `evaluator_name` | Co mierzy |
|-----------|------------------|------------------|
| Trafność | `builtin.relevance` | Czy odpowiedź odnosi się do prośby użytkownika? |
| Ugruntowanie | `builtin.groundedness` | Czy odpowiedź jest poparta pobranymi/danymi narzędzi (i nie zawiera zmyślonych informacji)? |
| Poprawność wywołania narzędzi | `builtin.tool_call_accuracy` | Czy wywołano właściwe narzędzia z właściwymi argumentami? |
| Wykorzystanie wyników narzędzi | `builtin.tool_output_utilization` | Czy agent rzeczywiście wykorzystał wyniki narzędzi w odpowiedzi? |

Każdy ewaluator jest inicjowany przy użyciu wdrożenia określonego przez `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Dlaczego właśnie te cztery?** Trafność i ugruntowanie mierzą *jakość odpowiedzi*; dwa ewaluatory narzędzi mierzą
> zachowanie agentów *w działaniu* — aspekt całkowicie pomijany przez tradycyjne metryki NLP. W przypadku
> systemu wieloagentowego korzystającego z narzędzi to właśnie metryki narzędzi często ujawniają rzeczywiste regresje.

### Krok 5 — Uruchom ocenę

Zebrane `response_id`i są przekazywane do `evals.runs.create(...)` jako źródło danych. Usługa
odtwarza każdą zapisaną odpowiedź, poddając ją ocenie wszystkich ewaluatorów.

### Krok 6 — Monitoruj i odczytuj wyniki

Po zakończeniu przykładowy kod wyświetla liczbę wyników oraz
**`report_url`** — bezpośredni odsyłacz do portalu Foundry, gdzie możesz sprawdzić wyniki poszczególnych metryk,
liczbę/zaliczeń i niepowodzeń oraz odpowiedzi ocenione indywidualnie. Nieudane lub anulowane uruchomienie powoduje zgłoszenie błędu. Przykładowy kod przestaje odpytywać usługę po 15 minutach; nie **anuluje** to uruchomienia w chmurze. Użyj wydrukowanego identyfikatora, aby sprawdzić je w portalu.

---

## Uruchom

```bash
python lesson-3-agent-evals/agent-evals.py
```

Domyślnie oceniane jest pierwsze przykładowe zapytanie
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dwa dodatkowe przykładowe zapytania dotyczące nauki i kodowania
są zawarte w `run_evaluation_workflow()` — zamień `query` zmienną, aby wypróbować scenariusze kierowania zadań
uruchamiające większą liczbę agentów w jednym przebiegu.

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

Oceny informują, *jak dobre* były odpowiedzi; **obserwowalność** pokazuje *co się wydarzyło*
podczas ich tworzenia. Skrypt oceny korzysta z zapisanych identyfikatorów odpowiedzi i nie włącza śledzenia ani nie wymaga zasobu Application Insights. Aby z niego skorzystać, połącz Application Insights z projektem, zainstaluj opcjonalny eksporter w środowisku wirtualnym i włącz go raz w `create_agents`, zaraz po utworzeniu `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Śledzenie pomaga zbadać przyczynę niskiego wyniku: na przykład sprawdzić, czy agent obsługujący pracowników w ogóle wywołał wyszukiwanie plików. W przypadku prawdziwych danych pracowników wyłącz rejestrowanie poufnej treści. Pozyskiwanie i przechowywanie danych telemetrycznych może wiązać się z opłatami.

---

## Od „działa” do „działa dobrze”: jak wykorzystać to w praktyce

- **Kontrola przed wydaniem.** Oceniaj reprezentatywne zapytania przed
  wdrożeniem nowej podpowiedzi lub modelu. Porównuj wyniki z poprzednią wersją — spadek traktuj jako
  regresję.
- **Nocny sygnał jakości.** Zaplanowana ocena pozwala wykryć zmiany wynikające z danych lub
  zależności.
- **Połącz z testami dymnymi.** Uruchom [test dymny z Lekcji 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  dla wdrożonego punktu końcowego. Wykorzystuj oceny cyklicznie lub przed wydaniem, aby dokładniej sprawdzać jakość; w tym kursie żadne z tych sprawdzeń działającego systemu nie uruchamia się automatycznie przy każdym scaleniu zmian.

---

## Uwaga dotycząca zgodności zestawu SDK

Przykładowy kod używa klienta OpenAI powiązanego z projektem oraz [kontraktu oceny zapisanych odpowiedzi](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Podczas wykonywania instrukcji zachowaj przypięte zależności kursu. Jeśli metryka dotycząca narzędzia nie ma wyniku, sprawdź, czy dana odpowiedź rzeczywiście zawierała wywołanie narzędzia lub jego wynik; odpowiedź zawierająca wyłącznie przekazanie zadania nie jest pełną odpowiedzią.

Biblioteka klienta OpenAI może wyświetlić ostrzeżenie o wycofywaniu z użycia interfejsu Evals API firmy OpenAI. Ten przykład wywołuje **punkt końcowy projektu Foundry**, a nie `api.openai.com`; w kwestii kontraktu usługi Azure skorzystaj z powyższego przewodnika Microsoft Foundry.

---

## Co dalej

Ocena nie kończy się w chwili uruchomienia. [Lekcja 12](../lesson-12-production-monitoring/README.md) ocenia ruch produkcyjny w ramach ciągłej ewaluacji, [Lekcja 9](../lesson-9-agent-optimizer/README.md) wykorzystuje zbiór danych ewaluacyjnych do automatycznego ulepszania agenta w (wersji zapoznawczej), a [Lekcja 13](../lesson-13-agent-cicd/README.md) zmienia oceny i testy dymne w kontrole dla żądań ściągnięcia.

---

## Materiały

- [Ocenianie modeli i aplikacji generatywnej AI (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Wbudowane ewaluatory generatywnej AI](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Obserwowalność w Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkiestracja przekazywania zadań między agentami](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Omówienie usługi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenci opierający się na podpowiedziach w Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korzystanie z platformy Microsoft Copilot harness z agentami opierającymi się na podpowiedziach (wersja zapoznawcza)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ogłoszenie platformy Microsoft Copilot harness i odporność hostowanych agentów](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenci oparci na platformie Microsoft Copilot harness w Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Porównanie agentów deklaratywnych i agentów z własnym silnikiem dla Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracja Microsoft Agent Framework z Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Omówienie śledzenia agentów i kwestii związanych z kosztami](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->