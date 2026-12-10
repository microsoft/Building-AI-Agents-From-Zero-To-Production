# Lekcja 3: ocena agentów za pomocą Microsoft Foundry

Witamy na trzeciej lekcji kursu **"Tworzenie agentów AI od podstaw do wdrożenia produkcyjnego"** !!

W [Lekcji 2](../lesson-2-agent-development/README.md) utworzono agentów. W tej lekcji
dowiesz się, jak odpowiedzieć na znacznie trudniejsze pytanie: **czy działają dobrze?** ? Wdrożenie agenta, który
działa, jest łatwe; sprawdzenie, czy prawidłowo kieruje żądania, opiera się na Twoich danych i właściwie używa
narzędzi, odróżnia wersję demonstracyjną od systemu produkcyjnego.

W tej lekcji omówimy:

- Dlaczego ocena agentów ma znaczenie i czym różni się od tradycyjnego testowania
- Różnicę między **obserwowalnością**, **testami dymnymi**, a **ocenami**
- Przepływ pracy wieloagentowej, który będziemy mierzyć
- Wbudowane **ewaluatory Microsoft Foundry** (trafność, ugruntowanie, poprawność wywołań narzędzi, wykorzystanie wyników narzędzi)
- Instrukcję krok po kroku dotyczącą potoku oceny w [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Jak go uruchomić i odczytać wyniki

---

## Po co oceniać agentów?

Tradycyjny test jednostkowy sprawdza, czy `add(2, 2) == 4`. Agenci nie działają w ten sposób — ta sama
zachęta może za każdym razem dać inne sformułowanie, narzędzia mogą być wywoływane w różnej kolejności, a
„poprawność” często jest kwestią stopnia, a nie wartością logiczną. Nie można sprawdzać dokładnego brzmienia tekstu.

Zamiast tego ocenia się agentów pod kątem **wymiarów jakości** za pomocą opartych na modelach *ewaluatorów* (zwanych też
„LLM-as-a-judge”) oraz deterministycznych kontroli użycia narzędzi. Dzięki temu można sprawdzić między innymi:

- Czy odpowiedź rzeczywiście odpowiada na pytanie? (**trafność**)
- Czy odpowiedź jest poparta pobranymi danymi, czy agent zmyślił informacje? (**ugruntowanie**)
- Czy agent wywołał właściwe narzędzie z odpowiednimi argumentami? (**poprawność wywołań narzędzi**)
- Czy agent rzeczywiście wykorzystał wyniki zwrócone przez narzędzie? (**wykorzystanie wyników narzędzi**)

### Trzy uzupełniające się warstwy jakości

To nie są konkurencyjne techniki — agent produkcyjny korzysta ze wszystkich trzech:

| Warstwa | Na jakie pytanie odpowiada | Koszt | Kiedy jest uruchamiana | Omówienie w |
|-------|--------------------|------|--------------|------------|
| **Obserwowalność / i śledzenie** | *Co robił agent, krok po kroku?* | Bezpłatna (zawsze włączona) | Ciągle na produkcji | tej lekcji |
| **Testy dymne** | *Czy agent jest osiągalny i przestrzega podstawowych instrukcji?* | Niski, sekundy | Przy każdym wdrożeniu | [Lekcja 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Oceny** | *Na ile **dobre** są odpowiedzi?* | Wolniejsze, koszt zależy od użycia modelu | Na żądanie / co noc / przed wydaniem | tej lekcji |

Testy dymne odpowiadają na pytanie „czy coś się zepsuło?”, a oceny — „czy to działa dobrze?”. Potrzebujesz obu.

---

## Wymagania wstępne

1. Ukończona [Lekcja 2](../lesson-2-agent-development/README.md) (— agenci i magazyn wektorowy).
2. Projekt **Microsoft Foundry** .
3. **Azure CLI** z uwierzytelnieniem: `az login`.
4. **Python 3.12+** i zainstalowanymi zależnościami kursu:

   ```bash
   pip install -r ../requirements.txt
   ```

5. Zmienne środowiskowe (utwórz plik `.env` w tym folderze lub wyeksportuj je):

   | Zmienna | Przeznaczenie |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Punkt końcowy projektu Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Odczytywany przez agentów z `FoundryChatClient` **oraz** pomocniczy moduł oceny. |
   | `FOUNDRY_MODEL` | Wdrożenie modelu, na którym **agenci** działają, (np. `gpt-5.1`). |
   | `VECTOR_STORE_ID` | Magazyn wektorowy katalogu pracowników utworzony w Lekcji 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Wdrożenie modelu używane **przez ewaluatory** (domyślnie przyjmuje `FOUNDRY_MODEL`, a następnie `gpt-5.1`) |

> Agenci używają `FoundryChatClient`, który odczytuje konfigurację ze zmiennych z prefiksem `FOUNDRY_`-
> . Pomocniczy moduł oceny w chmurze (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`).
> korzysta z zestawu SDK i użyje zapasowo `azure-ai-projects` , jeśli `FOUNDRY_PROJECT_ENDPOINT` nie jest ustawiona — wystarczą więc te dwie
> `AZURE_AI_PROJECT_ENDPOINT` zmienne, aby `FOUNDRY_` uruchomić całą lekcję.
> Ewaluatory również korzystają z modelu, więc
>
> określa wdrożenie używane do oceniania — nie musi to być ten sam model, którego używają `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> agenci.
> Przepływ pracy podlegający ocenie

---

## Aby cokolwiek ocenić, najpierw trzeba to uruchomić. W tej lekcji ponownie wykorzystujemy przepływ pracy

Developer Onboarding **: wieloagentowy**
koordynator **triage** przekazuje zadania trzem specjalistom.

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

Przepływ pracy zbudowano z użyciem mechanizmu **przekazywania zadań** w Microsoft Agent Framework. Kluczowe
dla oceny jest to, że **każda tura agenta jest trwale zapisywana po stronie serwera** i identyfikowana za pomocą
`response_id`. Te identyfikatory przekazujemy usłudze oceny.

---

## Potok oceny krok po kroku

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementuje potok składający się z sześciu kroków. Oto, co robi każdy z nich
i dlaczego.

### Krok 1 — Uruchom przepływ pracy i śledź identyfikatory odpowiedzi

Przepływ pracy jest wykonywany za pomocą `run_stream(...)`, a gdy napływają zdarzenia, kod zapisuje
`response_id` oraz `conversation_id` utworzone przez każdego agenta. Trwale zapisane odpowiedzi stanowią surowy
materiał do oceny — oceniasz *rzeczywiste* odpowiedzi w warunkach zbliżonych do produkcyjnych, a nie ponownie wygenerowane
.

### Krok 2 — Podsumuj zebrane dane

Szybkie podsumowanie pokazuje, ile odpowiedzi utworzył każdy agent, dzięki czemu można sprawdzić, czy przepływ pracy
rzeczywiście uruchomił agentów, których zamierzasz ocenić.

### Krok 3 — Pobierz końcowe odpowiedzi

Dla każdego agenta pobierana jest ostatnia `response_id` za pośrednictwem zgodnego z OpenAI klienta projektu
, (`project_client.get_openai_client().responses.retrieve(...)`) aby wyświetlić podgląd
tekstu, który zostanie oceniony.

### Krok 4 — Utwórz ocenę

Ocena jest tworzona przy użyciu czterech **wbudowanych ewaluatorów Foundry**:

| Ewaluator | `evaluator_name` | Co mierzy |
|-----------|------------------|------------------|
| Trafność | `builtin.relevance` | Czy odpowiedź odpowiada na prośbę użytkownika? |
| Ugruntowanie | `builtin.groundedness` | Czy odpowiedź jest poparta pobranymi danymi/z narzędzi (i nie zawiera zmyślonych informacji?)? |
| Poprawność wywołań narzędzi | `builtin.tool_call_accuracy` | Czy wywołano właściwe narzędzia z odpowiednimi argumentami? |
| Wykorzystanie wyników narzędzi | `builtin.tool_output_utilization` | Czy agent rzeczywiście wykorzystał wyniki narzędzi w odpowiedzi? |

Każdy ewaluator jest inicjowany wdrożeniem określonym przez `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **Dlaczego właśnie te cztery?** Trafność i ugruntowanie mierzą *jakość odpowiedzi*; a dwa ewaluatory narzędziowe
> mierzą *zachowanie agentów* — aspekt całkowicie pomijany przez tradycyjne metryki NLP. W przypadku systemu
> wieloagentowego korzystającego z narzędzi to właśnie metryki narzędziowe często ujawniają rzeczywiste regresje.

### Krok 5 — Uruchom ocenę

Zebrane `response_id`są przekazywane do `evals.runs.create(...)` jako źródło danych. Usługa
ponownie przetwarza każdą zapisaną odpowiedź przez wszystkie ewaluatory.

### Krok 6 — Monitoruj przebieg i odczytaj wyniki

Kod odpytuje uruchomienie, aż osiągnie stan `completed` lub `failed`, a następnie wyświetla liczbę wyników i
**`report_url`** — bezpośredni odnośnik do portalu Foundry, w którym można sprawdzić wyniki dla poszczególnych metryk,
liczbę ocen pozytywnych/i negatywnych oraz poszczególne ocenione odpowiedzi.

---

## Uruchomienie

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

Domyślnie oceniane jest pierwsze przykładowe zapytanie
(`"I'm new here! Has anyone worked at Microsoft here?"`). Dwa kolejne przykładowe zapytania z wieloma intencjami
znajdują się w `run_evaluation_workflow()` — zmień `query` , aby wypróbować scenariusze kierowania,
które angażują więcej agentów podczas jednego uruchomienia.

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

Oceny informują, *jak dobre* były odpowiedzi; **obserwowalność** pokazuje *co się wydarzyło,*
aby je uzyskać — każde przejście między agentami, wywołanie narzędzia, liczba tokenów i opóźnienie. W Microsoft Foundry
uruchomienia agentów generują ślady OpenTelemetry, które można wyświetlić w portalu, a Agent Framework może
eksportować je do usługi Azure Monitor / Application Insights za pomocą jednego wywołania:

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

Użyj śledzenia, aby **diagnozować** przyczynę niskiego wyniku oceny: gdy spada ugruntowanie, ślad pokazuje,
czy narzędzie wyszukiwania plików niczego nie zwróciło, czy też zwróciło dane, które agent zignorował (— a to właśnie
mierzy ocena wykorzystania wyników narzędzi).

---

## Od „działa” do „działa dobrze”: jak wykorzystać to w praktyce

- **Bramka przed wydaniem.** Uruchamiaj oceny na ustalonym zestawie reprezentatywnych zapytań, zanim
  wdrożysz nową wersję promptu lub modelu. Porównuj wyniki z poprzednią wersją — spadek traktuj jako
  regresję.
- **Nocny sygnał jakości.** Zaplanowane oceny pozwalają wykrywać pogorszenie wyników spowodowane zmianami danych lub
  zależności.
- **Uzupełnienie testów dymnych.** Test dymny z [Lekcji 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  to szybka bramka przy każdym wdrożeniu; oceny są wolniejszą, dokładniejszą bramką jakości. Uruchamiaj tańszy
  test przy każdym scaleniu, a droższy — według harmonogramu lub przed wydaniem.

---

## Informacja o modernizacji

Ten przykład jest migrowany do aktualnego interfejsu API Microsoft Agent Framework Foundry
(`agent_framework.foundry`). Jeśli aktualizujesz kod, sprawdź plik w katalogu głównym repozytorium
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) , który zawiera zweryfikowane mapowania importów i klienta przed/i po
, (na przykład `AzureAIClient` -> `FoundryChatClient`, a także sposób tworzenia narzędzi hostowanych za pomocą
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`). Pojęcia związane z oceną oraz opisany wyżej
sześciostopniowy potok pozostają niezmienione po migracji.

---

## Materiały

- [Ocenianie modeli i aplikacji generatywnej sztucznej inteligencji (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Wbudowane ewaluatory dla generatywnej sztucznej inteligencji](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Obserwowalność w Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orkiestracja przekazywania zadań między agentami](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->