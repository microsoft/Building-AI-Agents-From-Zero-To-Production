# Lekcja 9: Optymalizacja agenta za pomocą Agent Optimizer (wersja zapoznawcza)

W [Lekcji 3](../lesson-3-agent-evals/README.md) zmierzono wydajność agenta. Teraz pozwolisz usłudze Microsoft
Foundry **ulepszyć go za Ciebie**. Element **agent optimizer** uruchamia agenta na niewielkim zestawie testowym,
ocenia odpowiedzi, proponuje lepsze konfiguracje, ocenia również je i informuje, która konfiguracja okazała się najlepsza.
Sprawdzasz najlepszą konfigurację, stosujesz ją i ponownie wdrażasz agenta.

> **Wersja zapoznawcza.** Agent optimizer oraz polecenie `azd ai agent optimize` są dostępne w **wersji zapoznawczej**
> (Microsoft Learn sprawdzone 10 grudnia 2026 r.). Oznacza to, że polecenia, flagi i dane wyjściowe mogą
> zmieniać się między wydaniami. Obowiązują
> [Dodatkowe warunki użytkowania wersji zapoznawczych platformy Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> a Twoja subskrypcja może wymagać dodania do listy dozwolonych (Learn wymienia błąd HTTP 400 dla
> `optimize` jako „subskrypcja nie znajduje się na liście dozwolonych”). Zablokuj wersje narzędzi i ponownie zapoznaj się z dokumentacją
> `azd ai agent optimize --help` przed poleganiem na fladze. Każde uruchomienie **wywołuje Twoje modele i
> agenta**, co wiąże się z opłatami.

> **Co zostało zweryfikowane w tym repozytorium.** Uruchomiono na żywo 10 grudnia 2026 r. za pomocą `azd` 1.40.2 i
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (bezpośrednie flagi `gpt-5.1` dla obu
> modeli, 2 kandydatów), `status`, `status --candidate`, `list`, `download`, `apply`, ponowne wdrożenie i wywołanie zwycięskiej wersji oraz polecenia czyszczące
> ponowne wdrożenie i wywołanie zwycięskiej wersji oraz polecenia czyszczące (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Niezweryfikowane na żywo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, a także `cancel` dla uruchomionego zadania
> (anulowanie zakończonego zadania powoduje błąd). Testy offline sprawdzają polecenia, flagi i przykładowe pliki.

## Cele nauki

Po ukończeniu tej lekcji będziesz umieć:

- Wyjaśnić, co zmienia agent optimizer (instrukcje, opisy narzędzi, model) oraz czego
  nigdy nie zmienia (Twój kod, logika narzędzi, typy parametrów).
- Przygotować hostowanego agenta **do optymalizacji** za pomocą `load_config()` oraz folderu `.agent_configs/baseline/` folderu.
- Napisać niewielki zestaw danych ewaluacyjnych z kryteriami na poziomie zadań i uruchomić pętlę: stan bazowy, zestaw danych,
  ewaluator, cel, kandydaci, stan, zastosowanie lub wdrożenie, pobranie, anulowanie i wyświetlenie listy.
- Odczytać tabelę wyników i zdecydować, czy poprawa wyniku jest rzeczywista.
- Wybrać między **optymalizacją**, **samodzielną edycją instrukcji** a **ewaluacją z Lekcji 3**.

---

## Wymagania wstępne

1. [Lekcja 3](../lesson-3-agent-evals/README.md) (ewaluacje) oraz
   [Lekcja 4](../lesson-4-agentdeployment/README.md) (wdrożono hostowanego agenta z kodu źródłowego).
2. Projekt Microsoft Foundry w regionie, w którym
   [dostępni są hostowani agenci](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optymalizacja hostowanych agentów jest dostępna wszędzie tam, gdzie są dostępni hostowani agenci, z wyjątkiem regionu Norway East.
3. Role: **Foundry User** w projekcie (umożliwiająca wdrażanie, wywoływanie i uruchamianie optymalizacji)Utworzenie
   projektu lub wdrożenia modelu wymaga roli (Owner albo Contributor oraz roli umożliwiającej przypisywanie ról).
4. Wdrożenie **`gpt-5.1` modelu** w projekcie. W tej lekcji jest używane przez agenta, *model ewaluacyjny*
   (ocenia odpowiedzi) oraz *model optymalizacyjny* (tworzy kandydatów). Użyj `gpt-5.1` we wszystkich trzech przypadkach.
   Sprawdź [harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   zanim zaplanujesz pracę z danym modelem.
5. Narzędzia: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** i rozszerzenie
   **`azure.ai.agents` 1.3.1** rozszerzenie (`azd extension install azure.ai.agents`), Python 3.12 lub nowszy.
6. **Koszty.** Jedno uruchomienie z 8 zadaniami, 1 ewaluatorem i 2 kandydatami ocenia agenta na
   (1 stanie bazowym + 2 kandydatów) × 8 wierszy, a sędzia ocenia każdą odpowiedź. Formuła szacunkowa Learn
   znajduje się w sekcji [Koszt i użycie tokenów przez agent optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ani szacunek, ani wartość widoczna w portalu nie stanowią limitu wydatków. Usuń utworzone zasoby (zobacz
   [Czyszczenie](#clean-up)).

> **Najpierw bezpieczeństwo.** Podczas uruchomienia optimizer **naprawdę wywołuje narzędzia Twojego agenta**, z
> uprawnieniami agenta. Nigdy nie optymalizuj agenta, którego narzędzia zapisują, wysyłają lub usuwają dane w
> rzeczywistym systemie. Narzędzia w tej lekcji odczytują wyłącznie fikcyjne dane przechowywane w pamięci.

---

## 1. Co robi optimizer (a czego nie robi)

Przekazujesz optimizerowi **konfigurację bazową** (czyli konfigurację ładowaną obecnie przez agenta), **zestaw danych**
(z zadaniami i kontrolami), **ewaluatory** (określające sposób oceniania) oraz **cel**. Następnie wykonuje on pętlę:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Zmienia | Nie zmienia |
| --- | --- |
| **Instrukcje** (`instructions.md`) | Twój kod w Pythonie, strukturę ani adapter hostujący |
| **Opisy narzędzi** i opisy parametrów (`tools.json`) | Logikę narzędzi, typy parametrów, wartości domyślne ani wymagane pola |
| **Umiejętności** (folder `skills/` folder; tylko hostowani agenci, nieużywane w tej lekcji) | Twoje dane, źródła wiedzy ani infrastrukturę |
| **Model** (tylko jeśli udostępnisz mu inne wdrożenia do przeszukania `--target-model`) | Zestaw danych ani ewaluatorów |

Wywołania agenta `load_config()` podczas uruchamiania. Gdy żadne uruchomienie nie jest aktywne, zwracana jest konfiguracja bazowa; podczas
uruchomienia usługa kieruje *ten sam kod* do kandydata, więc nie musisz edytować kodu, aby go wypróbować.

### Jaki typ agenta?

Omówienie w Learn mówi, że **agenci promptowi** są optymalizowani w portalu Foundry (za pomocą karty **Optymalizuj**
karty) natomiast **hostowani agenci** za pomocą Azure Developer CLI. W tej lekcji używamy CLI, więc celem jest
niewielki **hostowany agent**. Agenci promptowi nie wymagają zmian w kodzie, a portal pokazuje szacunkowy koszt
przed przesłaniem, dlatego warto później wypróbować portal w przypadku agenta promptowego
([Szybki start: optymalizacja agenta promptowego](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optymalizować, edytować ręcznie czy przeprowadzić ewaluację?

| Sytuacja | Użyj |
| --- | --- |
| Nie wiesz jeszcze, czy agent działa dobrze | Najpierw przeprowadź [ewaluację z](../lesson-3-agent-evals/README.md) Lekcji 3. Optymalizacja bez wiarygodnego wyniku bazowego to strata pieniędzy. |
| Jeden wyraźny błąd (niewłaściwy ton, brakująca reguła) | Samodzielnie edytuj instrukcje. To szybsze i bezpłatne. |
| Wiele drobnych niedociągnięć w różnych zadaniach albo chęć rzetelnego przetestowania kilku wersji instrukcji i modeli | Optimizer: testuje każdego kandydata na tym samym zestawie danych. |
| Problem dotyczy kodu narzędzia, danych lub pobierania | Popraw kod lub dane. Optimizer zmienia tylko to, co odczytuje model. |
| Agent już osiąga niemal maksymalny wynik | Nie ma czego poprawiać: według Learn poprawa poniżej 0,03 to „szum”. |

---

## 2. Przykład: celowo słaby agent wdrażający nowych pracowników

`onboarding-agent/` to niewielki hostowany agent dla fikcyjnej firmy (Contoso). Ma trzy
narzędzia tylko do odczytu (wyszukiwanie współpracowników, ścieżki szkoleniowej i listy kontrolnej). Jego konfiguracja bazowa celowo słabo radzi sobie z
zadaniami, aby optimizer miał co poprawiać:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` to cała integracja:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Ponieważ instrukcje bazowe mówią „nie więcej niż dziesięć słów”, agent nie potrafi wyświetlić listy kontrolnej ani
zwrócić działającego kodu, więc jego kompletność w odniesieniu do każdego kryterium `ground_truth` jest niska. Tę lukę ma wypełnić optimizer.

### Zestaw danych

Zestaw danych to **JSONL**: z jednym zadaniem w każdym wierszu, z unikatowym `name`, `query`oraz opcjonalnymi kryteriami na poziomie zadania
`criteria` (każde jest `name` oraz zawiera konkretne, możliwe do przetestowania `instruction`). Wybrane ewaluatory są uruchamiane dla każdego
zadania; kryteria dodają kontrole dla poszczególnych zadań.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Na czas nauki ogranicz zestaw do 3–10 zadań. Uwzględnij przypadki brzegowe (nieznany temat, prośbę spoza zakresu
żądanie), ponieważ właśnie w takich sytuacjach zawodzą słabe instrukcje.

---

## 3. Ćwiczenie praktyczne

Wszystkie polecenia uruchamiaj z `lesson-9-agent-optimizer`. Użyj **nowej, unikatowej nazwy agenta**. Agenci Foundry
mają unikatowe nazwy w obrębie projektu, więc ponowne użycie nazwy tworzy nową wersję tego agenta.

### Krok 1. Utwórz projekt azd i wdróż konfigurację bazową

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Zaobserwowano: agent bazowy odpowiada zwięźle, używając nie więcej niż dziesięciu słów.*

> Jeśli `init` informuje, że nie jesteś zalogowany, lub próbuje sklonować szablon z GitHub, uruchom je w
> repozytorium git (w sklonowanym repozytorium tego kursu) i spróbuj ponownie; użycie `--debug` zadziałało w naszym przypadku, gdy
> zwykłe wywołanie nie zadziałało. W naszym środowisku logowanie działało niestabilnie; nie jest to udokumentowane zachowanie.

### Krok 2. Uruchom optimizer

Najprostsza forma przekazuje bezpośrednio zestaw danych i ewaluatory. `builtin.task_adherence` ocenia
czy agent wykonał polecenie; `builtin.response_completeness` porównuje każdą odpowiedź z
wierszem `ground_truth`, co pozwala wykryć zbyt zwięzłe odpowiedzi agenta bazowego.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Flaga | Znaczenie |
| --- | --- |
| `--dataset` | Lokalny plik JSONL albo zarejestrowany zestaw danych jako `name:version`. |
| `--evaluator` | Wbudowany lub niestandardowy ewaluator. Powtórz flagę, aby dodać kolejne. |
| `--eval-model` | Model, który **ocenia** odpowiedzi. |
| `--optimize-model` | Model, który **tworzy** kandydatów (`gpt-5.1` w tym kursie). Wymagane. |
| `--goal` | `improve_quality` (wartość domyślna) lub `reduce_cost`. |
| `--max-candidates` | Liczba kandydatów do wygenerowania. Według Learn: 2 kandydatów zajmuje około 5–10 minut; wartość domyślna to 5. |
| `--target-model` | Inne wdrożenia do przeszukania jako model obsługujący. Użyj razem z `--goal reduce_cost`. Model zgodny z obecnym modelem agenta jest pomijany. |
| `--no-wait` | Prześlij zadanie i zwróć identyfikator operacji zamiast czekać. |

> `azd` Wersja 1.40.2 z `azure.ai.agents` 1.3.1 **odrzuca starszego agenta `eval.yaml`**. Jeśli w Twoich
> starszych notatkach wspomniano tę funkcję, utwórz ewaluację za pomocą `azd ai eval init` (zobacz
> [Tworzenie zestawu danych i ewaluatorów do ewaluacji](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> i przekaż `--eval <name>`, albo użyj `--config` pliku żądania optymalizacji.

### Krok 3. Obserwuj przebieg

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uruchomienie 2 kandydatów na 8 zadaniach zajmuje około 8–16 minut. Kandydat może mieć stan `-`
jeśli wyszukiwanie zatrzyma się przed zakończeniem walidacji; uruchomienie i tak zakończy się powodzeniem.

### Krok 4. Sprawdź kandydata

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Krok 5. Zastosuj zwycięską wersję, sprawdź różnice i wdróż ponownie

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapisuje kandydata w `.agent_configs/<candidate-id>/` i `azd deploy` wdraża go.
`azd ai agent optimize deploy --candidate <candidate-id>` tworzy wersję bezpośrednio za pośrednictwem
API bez modyfikowania plików. Learn zaleca `apply` a następnie `deploy` w przypadku wszystkiego poza szybkim
testem, ponieważ wtedy zmianę można sprawdzić i umieścić w kontroli wersji.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Krok 6. Porównaj konfigurację bazową i zoptymalizowaną

Ponownie wywołaj agenta z tym samym pytaniem i porównaj wynik z krokiem 1.

### Krok 7. Zarządzaj uruchomieniami

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` działa tylko wtedy, gdy zadanie znajduje się w kolejce lub jest w toku. `download` pobiera plik, który kandydat
deklaruje (na przykład raport analizy śladu); ścieżki pobierzesz za pomocą
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Odczytaj wyniki

Rzeczywiste uruchomienie z walidacji (8 zadań, 2 ewaluatory, `--max-candidates 2`około 16 minut):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Jak odczytywać wyniki:

- Wynik to wartość złożona w zakresie od 0,0 do 1,0. Learn traktuje wzrosty poniżej 0,03 jako szum. Ten wzrost
  (+0.28) jest duży, ale dotyczy **8 zadań**, więc traktuj go jako sygnał, a nie dowód.
- **Koszt na zadanie** ma znaczenie. Zwycięzca kosztuje około 2,7 raza więcej na zadanie niż wynik bazowy.
- **Przed wdrożeniem przejrzyj różnice.** Zwycięskie instrukcje rozrosły się z jednej linijki do około 66
  oraz nazw i odpowiedzi zaczerpniętych ze zbioru danych. To oznacza **przeuczenie na zbiorze testowym**.
  Ponownie przetestuj zastosowanego agenta na zadaniach, których optymalizator nie widział (odłożonym pliku albo ewaluacji z Lekcji 3
  ewaluacji) zanim go wdrożysz.
- Jeśli każdy kandydat uzyskuje wynik poniżej bazowego, nie wdrażaj go. To prawidłowy wynik.
- Gdy wynik bazowy wynosi już 1,0, zadanie kończy się przed czasem („wszyscy kandydaci osiągają już
  wyniki idealne”). Pokazały to dwa przebiegi walidacji: wynik bazowy, który już spełnia wymagania oceniającego
  nie daje optymalizatorowi niczego do poprawienia, więc utrudnij zbiór danych albo zrezygnuj z optymalizacji.

Praktyczne wnioski z walidacji:

- `builtin.task_adherence` uzyskał sam wynik 1,0 dla zwięzłego wyniku bazowego, ponieważ agent postępował zgodnie z własną
  instrukcją. Dodanie `builtin.response_completeness` oraz `ground_truth` dla każdego wiersza pozwoliło
  ujawnić słabość. Wybieraj ewaluatory mierzące to, co chcesz poprawić.
- W pobranych wynikach dla poszczególnych zadań uzasadnienia oceniającego nie odwoływały się do kryterium na poziomie zadania
  `criteria`, więc nie polegaj wyłącznie na nich; używaj `ground_truth` i ewaluatorów.
- Kandydat korzystający wyłącznie z narzędzi uzyskał w jednym przebiegu wynik niższy niż bazowy. Kandydaci mogą być gorsi.
- `apply` zapisuje `.agent_configs/<candidate>/`, folder kopii zapasowej i ustawia `baseline_opt_<job>` w folderze usługi
  `OPTIMIZATION_CANDIDATE_ID` w ramach usługi `env` w `azure.yaml`, czego używa
  `load_config()` do wybrania kandydata po `azd deploy <service-name>`.
- CLI przepisuje `metadata.yaml` przy użyciu klucza `tool_file` (w liczbie pojedynczej).
- `azd ai agent init` zapisał punkt końcowy projektu w `azure.yaml`; nie umieszczaj tego pliku w systemie kontroli wersji.

---

## Czyszczenie

Przebiegi optymalizatora pozostawiają zasoby w projekcie. Usuń je po zakończeniu:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Uruchom polecenie z folderu projektu azd. `<service-name>` to klucz w sekcji `services:` w `azure.yaml`,
która może różnić się od nazwy wdrożonego agenta `name:`. azd odrzuca nazwę agenta, która nie jest jednocześnie nazwą
usługi. Zachowaj `--force` po wywołaniu agenta: bez niego usługa może zwrócić
błąd HTTP 409, ponieważ sesje blokują usunięcie.

Agent nie jest jedynym utworzonym elementem. Każde zadanie rejestruje również **ewaluację**
(`agent_optimization_eval_...`), jeden `opt-inline-...` **zestaw danych**, i jeden `eval-data-<timestamp>`
zestaw danych dla każdego przebiegu ewaluacji. Podczas walidacji na potrzeby tej lekcji trzy zadania pozostawiły 3 ewaluacje i
43 zestawy danych (40 przebiegów ewaluacji). Polecenia dotyczące ewaluacji pochodzą z rozszerzenia `azure.ai.evaluations`
a polecenia dotyczące zestawów danych — z osobnego rozszerzenia `azure.ai.dataset` . Oba są w wersji
**Beta**, a pakiet `microsoft.foundry` nie zawiera żadnego z nich. Zainstaluj je, a następnie usuń
pozostałości z folderu projektu azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Usunięcie ewaluacji usuwa jej przebiegi, ale nie zestawy danych, więc usuń oba elementy. Prefiks `eval-data-`
jest również używany w przypadku zestawów danych pozostawionych przez inne `azd ai eval` przepływy pracy, na przykład w
[Lekcji 13](../lesson-13-agent-cicd/README.md), dlatego przed usunięciem elementów według prefiksu otwórz zestaw danych i sprawdź jego wiersze oraz datę utworzenia
. W wersji 1.3.1 nie ma polecenia `optimize delete` , więc zadania pozostają w
`optimize list` historii.

---

## Rozwiązywanie problemów

| Objaw | Prawdopodobna przyczyna | Rozwiązanie |
| --- | --- | --- |
| `optimize` zwraca błąd HTTP 400 | Subskrypcja nie jest uprawniona do korzystania z wersji zapoznawczej | Poproś swojego przedstawiciela Microsoft o dostęp (Learn). |
| `legacy optimization/eval configuration is not supported` | Starszy agent `eval.yaml` lub plik `--config` z kluczem najwyższego poziomu `agent` kluczem | Użyj flag, `--eval`albo aktualnego pliku żądania optymalizacji. |
| `a dataset is required` / `at least one evaluator is required` | Brak `--dataset` lub `--evaluator` | Przekaż oba. |
| `optimization_model ... required` | Brak `--optimize-model` | Przekaż wdrożony `gpt-5.1` model. |
| Przy uruchomieniu nie znaleziono konfiguracji | `.agent_configs/baseline` nie jest wdrożony | Umieść folder obok `main.py` i poza `.agentignore`. |
| Zadanie utknęło | Problem z usługą | `azd ai agent optimize cancel <operation-id>` i ponów próbę. |
| HTTP 429 | Wspólny limit przydziału modelu | Poczekaj i ponów próbę; użyj mniejszej liczby wierszy i kandydatów. |

---

## Źródła

- [Czym jest optymalizator agentów?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Przygotuj agenta do optymalizacji](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optymalizuj instrukcje, umiejętności, narzędzia i modele agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Utwórz zestaw danych do ewaluacji i ewaluatory](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Koszty i użycie tokenów przez optymalizator agentów](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Szybki start: optymalizuj hostowanego agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Następne kroki

- Wróć do [Lekcja 3: Ewaluacje agentów](../lesson-3-agent-evals/README.md) aby tworzyć lepsze ewaluatory.
- Przejdź do [Lekcja 12: Monitorowanie produkcji](../lesson-12-production-monitoring/README.md) aby monitorować zoptymalizowanego agenta w środowisku produkcyjnym.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->