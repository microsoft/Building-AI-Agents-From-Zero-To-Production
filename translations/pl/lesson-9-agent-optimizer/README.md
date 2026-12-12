# Lekcja 9: Optymalizuj swojego agenta za pomocą Agent Optimizer (wersja zapoznawcza)

W [Lekcji 3](../lesson-3-agent-evals/README.md) mierzono skuteczność agenta. Teraz pozwolisz Microsoft
Foundry **ulepszyć go za Ciebie**. Usługa **agent optimizer** uruchamia agenta na niewielkim zestawie testowym,
ocenia odpowiedzi, proponuje lepsze konfiguracje, ocenia również je i informuje, która z nich wygrała.
Sprawdzasz zwycięską konfigurację, stosujesz ją i wdrażasz agenta ponownie.

> **Wersja zapoznawcza.** Agent optimizer i polecenie `azd ai agent optimize` są w **wersji zapoznawczej**
> (Microsoft Learn sprawdzono 10 grudnia 2026 r.). Oznacza to, że polecenia, flagi i dane wyjściowe mogą
> zmieniać się między wydaniami; obowiązują
> [Dodatkowe warunki użytkowania wersji zapoznawczych platformy Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> a Twoja subskrypcja może wymagać dodania do listy dozwolonych (Learn podaje błąd HTTP 400 dotyczący
> `optimize` jako „subskrypcja nie znajduje się na liście dozwolonych”). Przypnij wersje narzędzi i ponownie sprawdź
> `azd ai agent optimize --help` przed poleganiem na danej fladze. Każde uruchomienie **wywołuje Twoje modele i Twojego
> agenta**, co wiąże się z opłatami.

> **Co zostało zweryfikowane w tym repozytorium.** Uruchomiono na żywo 10 grudnia 2026 r. za pomocą `azd` 1.40.2 i
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (bezpośrednie flagi, `gpt-5.1` dla obu
> modeli, 2 kandydatów), `status`, `status --candidate`, `list`, `download`, `apply`,
> ponowne wdrożenie i wywołanie zwycięzcy oraz polecenia czyszczące (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nie zweryfikowano na żywo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ani `cancel` w przypadku uruchomionego zadania
> (anulowanie zakończonego zadania zwraca błąd). Testy offline sprawdzają polecenia, flagi i przykładowe pliki.

## Cele nauki

Po ukończeniu tej lekcji będziesz umieć:

- Wyjaśnić, co zmienia agent optimizer (instrukcje, opisy narzędzi, model) i czego
  nigdy nie zmienia (Twój kod, logika narzędzi, typy parametrów).
- Przygotować hostowanego agenta **do optymalizacji** za pomocą `load_config()` i folderu `.agent_configs/baseline/` .
- Napisać niewielki zestaw danych ewaluacyjnych z kryteriami dla poszczególnych zadań i uruchomić pętlę: wartość bazowa, zestaw danych,
  ewaluator, cel, kandydaci, stan, zastosowanie lub wdrożenie, pobranie, anulowanie i lista.
- Odczytać tabelę wyników i zdecydować, czy poprawa punktacji jest rzeczywista.
- Wybrać między **optymalizacją**, **samodzielną edycją instrukcji** a **ewaluacją z Lekcji 3**.

---

## Wymagania wstępne

1. [Lekcja 3](../lesson-3-agent-evals/README.md) (ewaluacje) oraz
   [Lekcja 4](../lesson-4-agentdeployment/README.md) (wdrożono hostowanego agenta z kodu źródłowego).
2. Projekt Microsoft Foundry w regionie, w którym
   [dostępni są hostowani agenci](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optymalizacja hostowanych agentów jest dostępna wszędzie tam, gdzie dostępni są hostowani agenci, z wyjątkiem regionu Norway East.
3. Role: **Foundry User** w projekcie (do wdrażania, wywoływania i uruchamiania optymalizacji). Utworzenie
   projektu lub wdrożenia modelu wymaga wyższych uprawnień: (Owner albo Contributor wraz z rolą umożliwiającą przypisywanie ról).
4. Wdrożenie **`gpt-5.1` modelu** w projekcie. W tej lekcji jest ono używane przez agenta, *model ewaluacyjny*
   (ocenia odpowiedzi) a *model optymalizacyjny* (tworzy kandydatów). Użyj `gpt-5.1` tego samego wdrożenia dla wszystkich trzech.
   Sprawdź [harmonogram wycofywania modeli](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   zanim zaplanujesz użycie danego modelu.
5. Narzędzia: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** i rozszerzenie
   **`azure.ai.agents` 1.3.1** rozszerzenie (`azd extension install azure.ai.agents`), Python 3.12 lub nowszy.
6. **Koszty.** Podczas jednego uruchomienia z 8 zadaniami, 1 ewaluatorem i 2 kandydatami agent jest ewaluowany dla
   (1 wartości bazowej + 2 kandydatów) x 8 wierszy, a sędzia ocenia każdą odpowiedź. Wzór szacunkowy w Learn
   znajduje się w [Koszty i użycie tokenów przez agent optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ani szacunek, ani wartość pokazywana w portalu nie stanowią limitu wydatków. Usuń utworzone zasoby; (zobacz
   [Czyszczenie](#clean-up)).

> **Najpierw bezpieczeństwo.** Podczas uruchomienia optymalizator **naprawdę wywołuje narzędzia Twojego agenta**, z
> uprawnieniami agenta. Nigdy nie optymalizuj agenta, którego narzędzia zapisują, wysyłają lub usuwają cokolwiek w
> rzeczywistym systemie. Narzędzia w tej lekcji odczytują wyłącznie fikcyjne dane przechowywane w pamięci.

---

## 1. Co robi optymalizator (a czego nie robi)

Dostarczasz optymalizatorowi **konfigurację bazową** (konfigurację, którą agent wczytuje obecnie), **zestaw danych**
(zadania z kontrolami), **ewaluatory** (sposób oceniania) oraz **cel**. . Następnie wykonuje on iteracyjną pętlę:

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
| **Instrukcje** (`instructions.md`) | Kodu Pythona, struktury ani adaptera hostingu |
| **Opisy narzędzi** i opisy parametrów (`tools.json`) | Logiki narzędzi, typów parametrów, wartości domyślnych ani pól wymaganych |
| **Umiejętności** (folderu `skills/` , tylko w przypadku hostowanych agentów; nie jest używany w tej lekcji) | Danych, źródeł wiedzy ani infrastruktury |
| **Modelu** (chyba że udostępnisz mu inne wdrożenia do przeszukania `--target-model`) | Zestawu danych ani ewaluatorów |

Agent wywołuje `load_config()` podczas uruchamiania. Gdy żadne uruchomienie nie jest aktywne, zwraca konfigurację bazową; podczas
uruchomienia usługa kieruje *ten sam kod* na kandydata, więc nie musisz edytować kodu, aby go wypróbować.

### Jaki typ agenta?

W omówieniu w Learn napisano, że **agenci promptowi** są optymalizowani w portalu Foundry (za pomocą karty **Optimize**
;) natomiast **hostowani agenci** — za pomocą Azure Developer CLI. W tej lekcji używamy interfejsu CLI, więc celem jest
niewielki **hostowany agent**. Agenci promptowi nie wymagają zmiany kodu, a portal pokazuje szacunkowy koszt
przed przesłaniem, dlatego warto później wypróbować portal dla agenta promptowego
([Szybki start: optymalizacja agenta promptowego](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optymalizować, edytować ręcznie czy ewaluować?

| Sytuacja | Wybierz |
| --- | --- |
| Nie wiesz jeszcze, czy agent działa dobrze | Najpierw przeprowadź [ewaluację z Lekcji 3](../lesson-3-agent-evals/README.md) . Optymalizacja bez wiarygodnego wyniku bazowego to marnowanie pieniędzy. |
| Jeden wyraźny błąd (niewłaściwy ton, brakująca reguła) | Edytuj instrukcje samodzielnie. To szybsze i bezpłatne. |
| Wiele drobnych słabości w różnych zadaniach albo chęć rzetelnego przetestowania kilku wersji instrukcji i modeli | Wybierz optymalizator: testuje każdego kandydata na tym samym zestawie danych. |
| Problem dotyczy kodu narzędzi, danych lub wyszukiwania | Popraw kod lub dane. Optymalizator zmienia tylko to, co odczytuje model. |
| Agent już uzyskuje wyniki bliskie maksymalnym | Nie ma czego poprawiać: według Learn poprawy poniżej 0,03 to „szum”. |

---

## 2. Przykład: celowo słaby agent wdrażający nowych pracowników

`onboarding-agent/` to niewielki hostowany agent fikcyjnej firmy (Contoso). Ma trzy
narzędzia tylko do odczytu (wyszukaj współpracowników, znajdź ścieżkę nauki, pobierz listę kontrolną). Jego wynik bazowy jest słaby
celowo, aby optymalizator miał co poprawiać:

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

`main.py` stanowi całą integrację:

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

Ponieważ instrukcje bazowe mówią „dziesięć słów lub mniej”, agent nie może wyświetlić listy kontrolnej ani
zwrócić działającego kodu, więc kompletność względem kryteriów każdego zadania `ground_truth` jest niska. Tę lukę wypełnia optymalizator.

### Zestaw danych

Zestaw danych to **plik JSONL**: z jednym zadaniem w każdym wierszu i unikatowym `name`, `query`, oraz opcjonalnymi kryteriami dla poszczególnych zadań
`criteria` (każde kryterium to `name` oraz konkretne, możliwe do sprawdzenia `instruction`). Wybrane ewaluatory są uruchamiane dla każdego
zadania; kryteria dodają kontrole dla poszczególnych zadań.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Na czas nauki ogranicz zestaw do 3–10 zadań. Uwzględnij przypadki brzegowe (nieznany temat, prośbę spoza zakresu
—)właśnie w takich sytuacjach zawodzą słabe instrukcje.

---

## 3. Ćwiczenia praktyczne

Wszystkie polecenia uruchamiaj z `lesson-9-agent-optimizer`. Użyj **nowej, unikatowej nazwy agenta**. Agenci Foundry
mają unikatowe nazwy w obrębie projektu, więc ponowne użycie nazwy tworzy nową wersję tego agenta.

### Krok 1. Utwórz projekt azd i wdrożenie bazowe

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

*Zaobserwowano: odpowiedzi bazowe są zwięzłe i mają najwyżej dziesięć słów.*

> Jeśli `init` informuje, że nie jesteś zalogowany, lub próbuje sklonować szablon z GitHub, uruchom je w
> repozytorium Git (czyli sklonowanej kopii tego kursu,) i ponów próbę; używając `--debug` polecenie zadziałało u nas, gdy
> zwykłe wywołanie nie zadziałało. W naszym środowisku logowanie działało niestabilnie; nie jest to udokumentowane zachowanie.

### Krok 2. Uruchom optymalizator

Najprostszy sposób polega na bezpośrednim przekazaniu zestawu danych i ewaluatorów. `builtin.task_adherence` ocenia
czy agent wykonał polecenie; `builtin.response_completeness` porównuje każdą odpowiedź z kryteriami
wiersza `ground_truth`, dzięki czemu ujawnia zbyt zwięzłe odpowiedzi bazowe.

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
| `--target-model` | Inne wdrożenia do sprawdzenia jako model obsługujący. Użyj wraz z `--goal reduce_cost`. Model taki sam jak bieżący model agenta zostanie pominięty. |
| `--no-wait` | Prześlij operację i zwróć jej identyfikator zamiast czekać na zakończenie. |

> `azd` W wersji 1.40.2 polecenie `azure.ai.agents` 1.3.1 **odrzuca starszy format agenta `eval.yaml`**. Jeśli Twoje
> starsze notatki wspominają o nim, utwórz ewaluację za pomocą `azd ai eval init` (zobacz
> [Tworzenie zestawu danych ewaluacyjnych i ewaluatorów](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> i przekaż `--eval <name>`, albo użyj `--config` pliku żądania optymalizacji.

### Krok 3. Obserwuj przebieg

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Uruchomienie 2 kandydatów na 8 zadaniach trwa około 8–16 minut. Kandydat może mieć stan `-`
, jeśli wyszukiwanie zatrzyma się przed zakończeniem walidacji; samo uruchomienie i tak zakończy się powodzeniem.

### Krok 4. Sprawdź kandydata

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Krok 5. Zastosuj zwycięzcę, sprawdź różnice i wdróż ponownie

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapisuje kandydata w `.agent_configs/<candidate-id>/` i `azd deploy` wdraża go.
`azd ai agent optimize deploy --candidate <candidate-id>` tworzy wersję bezpośrednio za pośrednictwem
API, nie zmieniając plików. Learn zaleca `apply` a następnie `deploy` w przypadku wszystkiego, co wykracza poza szybki
test, ponieważ wtedy zmianę można sprawdzić i umieścić w kontroli wersji.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Krok 6. Porównaj wersję bazową ze zoptymalizowaną

Ponownie wywołaj agenta z tym samym pytaniem i porównaj odpowiedź z wynikiem z Kroku 1.

### Krok 7. Zarządzaj uruchomieniami

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` działa tylko wtedy, gdy zadanie oczekuje w kolejce lub jest w toku. `download` pobiera plik, w którym kandydat
deklaruje (na przykład raport analizy śladu); ścieżki pobierz z
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Odczytaj wyniki

Rzeczywiste uruchomienie w ramach walidacji (8 zadań, 2 ewaluatory, `--max-candidates 2`, około 16 minut):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Jak odczytać wyniki:

- Wynik jest wartością złożoną z zakresu od 0,0 do 1,0. Learn traktuje wzrosty poniżej 0,03 jako szum. Ten wzrost
  (+0.28) jest duży, ale dotyczy **8 zadań**, więc traktuj go jako sygnał, a nie dowód.
- **Koszt na zadanie** ma znaczenie. Zwycięzca kosztuje około 2,7 raza więcej na zadanie niż wariant bazowy.
- **Przed wdrożeniem przejrzyj różnice.** Zwycięskie instrukcje rozrosły się z jednego wiersza do około 66
  i zawierają cytowane nazwy oraz odpowiedzi zaczerpnięte ze zbioru danych. To **dopasowanie do zestawu testowego**.
  Ponownie przetestuj agenta po zastosowaniu zmian na zadaniach, których optymalizator nie widział (w osobnym pliku albo w ramach ewaluacji z Lekcji 3
  ewaluacji) przed wdrożeniem.
- Jeśli każdy kandydat uzyska wynik niższy niż wariant bazowy, nie wdrażaj go. To prawidłowy wynik.
- Gdy wariant bazowy uzyska już 1,0, zadanie kończy się wcześniej („wszyscy kandydaci już uzyskują
  doskonałe wyniki”). Potwierdziły to dwa przebiegi walidacji: wariant bazowy, który już spełnia wymagania oceniającego
  nie daje optymalizatorowi niczego do poprawienia, więc utrudnij zbiór danych albo pomiń optymalizację.

Wnioski praktyczne z walidacji:

- `builtin.task_adherence` samo w sobie uzyskało wynik 1,0 dla zwięzłego wariantu bazowego, ponieważ agent postępował zgodnie z własną
  instrukcją. Dodanie `builtin.response_completeness` wraz z `ground_truth` dla każdego wiersza właśnie
  ujawniło słabość. Wybieraj ewaluatory, które mierzą to, co chcesz poprawić.
- W pobranych wynikach dla poszczególnych zadań uzasadnienia oceniającego nie odnosiły się do poziomu zadania
  `criteria`, więc nie polegaj wyłącznie na nich; używaj `ground_truth` i ewaluatorów.
- Kandydat korzystający wyłącznie z narzędzi uzyskał w jednym przebiegu wynik niższy niż wariant bazowy. Kandydaci mogą wypaść gorzej.
- `apply` zapisuje `.agent_configs/<candidate>/`, folder `baseline_opt_<job>` kopii zapasowej i ustawia
  `OPTIMIZATION_CANDIDATE_ID` w usłudze `env` w `azure.yaml`, czyli w ten sposób
  `load_config()` wybiera kandydata po `azd deploy <service-name>`.
- Interfejs CLI przepisuje `metadata.yaml` używając klucza `tool_file` (pojedynczego).
- `azd ai agent init` zapisał punkt końcowy projektu w `azure.yaml`; nie umieszczaj tego pliku w systemie kontroli wersji.

---

## Czyszczenie

Przebiegi optymalizatora pozostawiają zasoby w projekcie. Usuń je po zakończeniu:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Uruchom go z folderu projektu azd. `<service-name>` to klucz w `services:` w `azure.yaml`,
który może różnić się od tego wdrożonego przez agenta `name:`. azd odrzuca nazwę agenta, która nie jest jednocześnie nazwą
usługi. Zachowaj `--force` po wywołaniu agenta: bez niego usługa może odpowiedzieć
błędem HTTP 409, ponieważ sesje blokują usunięcie.

Agent nie jest jedynym tworzonym zasobem. Każde zadanie rejestruje również **ewaluację**
(`agent_optimization_eval_...`), jeden `opt-inline-...` **zbiór danych**, i jeden `eval-data-<timestamp>`
zbiór danych dla każdego przebiegu ewaluacji. W walidacji tej lekcji trzy zadania pozostawiły 3 ewaluacje i
43 zbiory danych (40 przebiegów ewaluacji). Polecenia ewaluacji pochodzą z rozszerzenia `azure.ai.evaluations`
, a polecenia dotyczące zbiorów danych z osobnego rozszerzenia `azure.ai.dataset` . Oba są
**w wersji beta**, , a `microsoft.foundry` pakiet nie zawiera żadnego z nich. Zainstaluj je, a następnie usuń
pozostałości z folderu projektu azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Usunięcie ewaluacji usuwa jej przebiegi, ale nie jej zbiory danych, więc usuń oba rodzaje. Prefiks `eval-data-`
jest też używany w przypadku zbiorów danych pozostawionych przez inne `azd ai eval` przepływy pracy, na przykład w
[Lekcji 13](../lesson-13-agent-cicd/README.md), więc otwórz zbiór danych i sprawdź jego wiersze oraz datę utworzenia
przed usunięciem według prefiksu. W wersji 1.3.1 nie ma polecenia `optimize delete` , więc zadania pozostają w
`optimize list` historii.

---

## Rozwiązywanie problemów

| Objaw | Prawdopodobna przyczyna | Rozwiązanie |
| --- | --- | --- |
| `optimize` zwraca HTTP 400 | Subskrypcja nieuprawniona do wersji zapoznawczej | Poproś osobę kontaktową w Microsoft o dostęp (Learn). |
| `legacy optimization/eval configuration is not supported` | Starszy agent `eval.yaml` lub plik `--config` z kluczem `agent` najwyższego poziomu | Użyj flag, `--eval`, albo aktualnego pliku żądania optymalizacji. |
| `a dataset is required` / `at least one evaluator is required` | Brak `--dataset` lub `--evaluator` | Podaj oba. |
| `optimization_model ... required` | Brak `--optimize-model` | Przekaż wdrożony `gpt-5.1` model. |
| Nie znaleziono konfiguracji podczas uruchamiania | `.agent_configs/baseline` nie jest wdrożony | Umieść folder obok `main.py` i poza `.agentignore`. |
| Zadanie zawieszone | Problem z usługą | `azd ai agent optimize cancel <operation-id>` i ponów próbę. |
| HTTP 429 | Wspólny limit przydziału modelu | Poczekaj i ponów próbę; użyj mniejszej liczby wierszy i kandydatów. |

---

## Źródła

- [Czym jest optymalizator agentów?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Przygotuj agenta do optymalizacji](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optymalizuj instrukcje, umiejętności, narzędzia i modele agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Utwórz zbiór danych ewaluacyjnych i ewaluatory](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Koszt optymalizatora agentów i użycie tokenów](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Szybki start: optymalizacja hostowanego agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Następne kroki

- Wróć do [Lekcja 3: Ewaluacje agentów](../lesson-3-agent-evals/README.md) , aby tworzyć lepsze ewaluatory.
- Dalej do [Lekcja 12: Monitorowanie produkcyjne](../lesson-12-production-monitoring/README.md) , aby monitorować zoptymalizowanego agenta w środowisku produkcyjnym.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Zastrzeżenie**:
Niniejszy dokument został przetłumaczony za pomocą usługi tłumaczenia AI [Co-op Translator](https://github.com/Azure/co-op-translator). Choć dążymy do dokładności, prosimy pamiętać, że automatyczne tłumaczenia mogą zawierać błędy lub niedokładności. Oryginalny dokument w jego języku źródłowym należy uznawać za autorytatywne źródło. W przypadku informacji krytycznych zalecane jest skorzystanie z profesjonalnego tłumaczenia wykonanego przez człowieka. Nie ponosimy odpowiedzialności za jakiekolwiek nieporozumienia lub błędne interpretacje wynikające z użycia tego tłumaczenia.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->