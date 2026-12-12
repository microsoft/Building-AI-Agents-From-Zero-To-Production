# Lekce 9: Optimalizujte svého agenta pomocí Agent Optimizer (preview)

V [Lekci 3](../lesson-3-agent-evals/README.md) jste měřili agenta. Nyní necháte Microsoft
Foundry **aby ho vylepšil za vás**. Nástroj **optimalizace agentů** spouští vašeho agenta na malé testovací sadě,
vyhodnotí odpovědi, navrhne lepší konfigurace, také je vyhodnotí a řekne vám, která zvítězila.
Výsledek zkontrolujete, použijete a znovu nasadíte.

> **Verze Preview.** Nástroj pro optimalizaci agentů a příkaz `azd ai agent optimize` jsou ve verzi **Preview**
> (Microsoft Learn ověřeno 10. prosince 2026). To pro vás znamená, že příkazy, příznaky a výstup se mohou
> mezi jednotlivými vydáními měnit. Platí
> [Doplňující podmínky použití služby Microsoft Azure Preview](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> a vaše předplatné možná bude nutné zařadit na seznam povolených (Learn uvádí chybu HTTP 400 s hlášením
> `optimize` „předplatné není na seznamu povolených“). Než začnete spoléhat na příznak, připněte verze nástrojů a znovu si přečtěte
> `azd ai agent optimize --help` než se na příznak spolehnete. Každé spuštění **volá vaše modely i vašeho
> agenta**, a jsou s ním spojeny poplatky.

> **Co je v tomto úložišti ověřeno.** Živě ověřeno 10. prosince 2026 pomocí `azd` 1.40.2 a
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (přímé příznaky, `gpt-5.1` pro oba
> modely, 2 kandidáti), `status`, `status --candidate`, `list`, `download`, `apply`,
> opětovné nasazení a volání vítězného kandidáta a příkazy pro vyčištění (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Neověřeno živě:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ani `cancel` v právě běžící úloze
> (zrušení dokončené úlohy vrátí chybu). Offline testy ověřují příkazy, příznaky a ukázkové soubory.

## Cíle lekce

Na konci této lekce budete umět:

- Vysvětlit, co optimalizátor agenta mění (pokyny, popisy nástrojů, model) a co nikdy
  nemění (váš kód, logiku nástrojů ani typy parametrů).
- Připravit hostovaného agenta **pro optimalizátor** pomocí `load_config()` a složky `.agent_configs/baseline/` .
- Napsat malou vyhodnocovací datovou sadu s kritérii pro jednotlivé úlohy a spustit cyklus: výchozí stav, datová sada,
  vyhodnocovací nástroj, cíl, kandidáti, stav, použití nebo nasazení, stažení, zrušení a výpis.
- Přečíst tabulku výsledků a rozhodnout, zda je zlepšení skóre skutečné.
- Rozhodnout se mezi **optimalizací**, **ruční úpravou pokynů** a **vyhodnocením podle Lekce 3**.

---

## Předpoklady

1. [Lekce 3](../lesson-3-agent-evals/README.md) (vyhodnocení) a
   [Lekce 4](../lesson-4-agentdeployment/README.md) (nasadili jste hostovaného agenta ze zdrojového kódu).
2. Projekt Microsoft Foundry v oblasti, kde jsou k dispozici
   [hostovaní agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimalizace hostovaných agentů je dostupná všude, kde jsou dostupní hostovaní agenti, s výjimkou oblasti Norway East.
3. Role: **Foundry User** v projektu (pro nasazování, volání a spouštění optimalizací). Vytvoření
   projektu nebo nasazení modelu vyžaduje vyšší oprávnění: (Owner nebo Contributor spolu s rolí umožňující přiřazování rolí).
4. Nasazení **`gpt-5.1` modelu** v projektu. V této lekci se používá pro agenta, *vyhodnocovací model*
   (hodnotí odpovědi) a *optimalizační model* (vytváří kandidáty). Pro všechny tři použijte `gpt-5.1` .
   Než naplánujete práci s modelem, zkontrolujte [plán vyřazování modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Nástroje: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** a rozšíření
   **`azure.ai.agents` 1.3.1** rozšíření (`azd extension install azure.ai.agents`), Python 3.12 nebo novější.
6. **Náklady.** Při jednom spuštění s 8 úlohami, 1 vyhodnocovatelem a 2 kandidáty se agent vyhodnotí na
   (1 výchozí úloze + 2 kandidátech) × 8 řádků a hodnotitel posoudí každou odpověď. Vzorec odhadu v Learn
   je uveden v článku [Náklady a využití tokenů nástroje Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Odhad ani údaj na portálu nepředstavují limit útraty. Vše, co vytvoříte, odstraňte; (viz
   [Vyčištění](#clean-up)).

> **Nejdřív bezpečnost.** Během spuštění optimalizátor **skutečně volá nástroje vašeho agenta**, s oprávněními
> agenta. Nikdy neoptimalizujte agenta, jehož nástroje v
> reálném systému zapisují, odesílají nebo odstraňují data. Nástroje v této lekci pouze čtou fiktivní data uložená v paměti.

---

## 1. Co optimalizátor dělá (a co nedělá)

Optimalizátoru předáte **výchozí konfiguraci** (konfiguraci, kterou váš agent načítá dnes), **datovou sadu**
(úloh s kontrolami), **vyhodnocovatele** (určující způsob hodnocení) a **cíl**. . Poté spustí cyklus:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Mění | Nemění |
| --- | --- |
| **Pokyny** (`instructions.md`) | Váš kód Pythonu, architekturu ani adaptér hostování |
| **Popisy nástrojů** a popisy parametrů (`tools.json`) | Logiku nástrojů, typy parametrů, výchozí hodnoty ani povinná pole |
| **Dovednosti** (složku `skills/` ; pouze pro hostované agenty, v této lekci se nepoužívá) | Vaše data, zdroje znalostí ani infrastrukturu |
| **Model** (pouze pokud mu zadáte další nasazení, která má prohledat `--target-model`) | Datovou sadu ani vyhodnocovatele |

Volání agenta probíhá `load_config()` při spuštění. Pokud neběží žádná úloha, vrátí se výchozí konfigurace; během
spuštění služba nasměruje *stejný kód* na kandidáta, takže kvůli jeho vyzkoušení nemusíte nikdy upravovat kód.

### Jaký typ agenta?

Přehled v Learn uvádí, že **agenti s výzvami** se optimalizují na portálu Foundry (na kartě **Optimize**
a) hostovaní agenti **pomocí Azure Developer CLI. Tato lekce používá CLI, takže cílem je** malý
hostovaný agent **.**. U agentů s výzvami není potřeba měnit kód a portál před odesláním zobrazuje odhad nákladů.
Proto je dobré později vyzkoušet portál pro agenta s výzvami
([Rychlý start: Optimalizace agenta s výzvami](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimalizovat, upravit ručně, nebo vyhodnotit?

| Situace | Použijte |
| --- | --- |
| Zatím nevíte, zda je agent dobrý | Nejprve [vyhodnocení podle Lekce 3](../lesson-3-agent-evals/README.md) . Optimalizace bez důvěryhodného výchozího stavu plýtvá penězi. |
| Jedna jasná chyba (nesprávný tón, chybějící pravidlo) | Upravte pokyny sami. Je to rychlejší a zdarma. |
| Mnoho drobných nedostatků napříč úlohami nebo chcete férově vyzkoušet několik přepracovaných pokynů a modelů | Optimalizátor: testuje každého kandidáta na stejné datové sadě. |
| Nedostatek se týká kódu nástrojů, dat nebo načítání | Opravte kód nebo data. Optimalizátor mění pouze to, co model čte. |
| Agent už dosahuje téměř nejvyššího skóre | Není co zlepšit: Learn považuje zlepšení pod hodnotou 0,03 za „šum“. |

---

## 2. Ukázka: záměrně slabý agent pro zaškolování

`onboarding-agent/` je malý hostovaný agent pro fiktivní společnost (Contoso). Má tři
nástroje pouze pro čtení (k vyhledání kolegů, vzdělávací cesty a kontrolního seznamu). Jeho výchozí konfigurace je záměrně slabá
aby měl optimalizátor co zlepšovat:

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

`main.py` je celá integrace:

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

Protože výchozí pokyny říkají „deset slov nebo méně“, agent nedokáže vypsat kontrolní seznam ani
vrátit funkční kód, takže úplnost vzhledem ke každé úloze `ground_truth` je nízká. Právě tuto mezeru optimalizátor odstraní.

### Datová sada

Datová sada je **JSONL**: s jednou úlohou na řádek a jedinečným `name`, `query`a volitelnými kritérii pro jednotlivé úlohy
`criteria` (každé z nich je `name` konkrétní a ověřitelné `instruction`). Zvolené vyhodnocovatele se spustí pro každou
úlohu; kritéria přidávají kontroly pro jednotlivé úlohy.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Během učení ponechte datovou sadu na 3 až 10 úlohách. Zahrňte okrajové případy (neznámé téma nebo požadavek mimo rozsah
požadavek), protože právě v takových případech slabé pokyny selhávají.

---

## 3. Praktická část

Vše spouštějte z `lesson-9-agent-optimizer`. Použijte **nový, jedinečný název agenta**. Agenti Foundry
mají v rámci projektu jedinečné názvy, takže opětovné použití názvu vytvoří novou verzi daného agenta.

### Krok 1. Vytvořte projekt azd a nasaďte výchozí konfiguraci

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

*Pozorování: výchozí agent odpovídá stručně, maximálně deseti slovy.*

> Pokud `init` hlásí, že nejste přihlášeni, nebo se pokouší naklonovat šablonu z GitHubu, spusťte jej v rámci
> úložiště Git (své klonované kopie tohoto kurzu) a zkuste to znovu; s `--debug` nám to fungovalo
> zatímco prosté volání nikoli. V našem prostředí šlo o nespolehlivé přihlášení, nikoli o zdokumentované chování.

### Krok 2. Spusťte optimalizátor

Nejjednodušší varianta předává datovou sadu a vyhodnocovatele přímo. `builtin.task_adherence` posuzuje
zda agent splnil zadání; `builtin.response_completeness` porovnává každou odpověď s
kritérii daného řádku `ground_truth`, která odhalí příliš stručné výchozí odpovědi.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Příznak | Význam |
| --- | --- |
| `--dataset` | Místní soubor JSONL nebo zaregistrovaná datová sada jako `name:version`. |
| `--evaluator` | Vestavěný nebo vlastní vyhodnocovatel. Opakováním příznaku přidáte další. |
| `--eval-model` | Model, který **hodnotí** odpovědi. |
| `--optimize-model` | Model, který **vytváří** kandidáty (`gpt-5.1` v tomto kurzu). Povinné. |
| `--goal` | `improve_quality` (výchozí) nebo `reduce_cost`. |
| `--max-candidates` | Počet kandidátů, které se mají vygenerovat. Podle Learn trvá zpracování 2 kandidátů přibližně 5 až 10 minut; výchozí hodnota je 5. |
| `--target-model` | Další nasazení, která se mají prohledat jako obslužný model. Použijte spolu s `--goal reduce_cost`. Model shodný s aktuálním modelem agenta se vyřadí. |
| `--no-wait` | Odešle požadavek a místo čekání vrátí ID operace. |

> `azd` Ve verzi 1.40.2 příznak `azure.ai.agents` 1.3.1 **odmítá staršího agenta `eval.yaml`**. Pokud vaše
> starší poznámky zmiňují tento příznak, vytvořte vyhodnocení pomocí `azd ai eval init` (viz
> [Vytvoření datové sady pro vyhodnocení a vyhodnocovatelů](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> a předejte `--eval <name>`, nebo použijte `--config` se souborem požadavku na optimalizaci.

### Krok 3. Sledujte spuštění

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Spuštění se 2 kandidáty a 8 úlohami trvá přibližně 8 až 16 minut. Kandidát může zobrazovat stav `-`
pokud se hledání zastaví před dokončením ověřování; spuštění přesto proběhne úspěšně.

### Krok 4. Zkontrolujte kandidáta

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Krok 5. Použijte vítěze, zkontrolujte rozdíly a znovu nasaďte

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapíše kandidáta do `.agent_configs/<candidate-id>/` a `azd deploy` nasadí ho.
`azd ai agent optimize deploy --candidate <candidate-id>` vytvoří verzi přímo prostřednictvím
API, aniž by se dotklo vašich souborů. Learn doporučuje `apply` a potom `deploy` pro vše, co přesahuje rychlý
test, protože změnu pak lze zkontrolovat a je ve správě zdrojového kódu.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Krok 6. Porovnejte výchozí a optimalizovanou verzi

Znovu zavolejte agenta se stejnou otázkou a porovnejte odpověď s krokem 1.

### Krok 7. Spravujte spuštění

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funguje pouze tehdy, když je úloha ve frontě nebo právě probíhá. `download` stáhne soubor, který kandidát
uvádí (například zprávu o analýze trasování); cesty zjistíte pomocí
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Čtení výsledků

Skutečné spuštění během ověřování (8 úloh, 2 vyhodnocovatelé, `--max-candidates 2`, přibližně 16 minut):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Jak výsledky číst:

- Skóre je složené z hodnot v rozmezí 0,0 až 1,0. Learn považuje zlepšení pod 0,03 za šum. Toto zlepšení
  (+0.28) je výrazné, ale týká se **8 úloh**, berte ho tedy jako signál, ne jako důkaz.
- **Náklady na úlohu** jsou důležité. Vítězná varianta stojí na úlohu asi 2,7krát víc než základní varianta.
- **Před nasazením zkontrolujte rozdíl.** Pokyny vítězné varianty se rozrostly z jednoho řádku na zhruba 66
  a obsahovaly citovaná jména a odpovědi převzaté z datové sady. Jde o **přeučení na testovací sadu**.
  Znovu otestujte upraveného agenta na úlohách, které optimalizátor neviděl (na odloženém souboru nebo při
  vyhodnocení Lekce 3) než ho nasadíte.
- Pokud všechny kandidátní varianty dosahují horšího skóre než základní varianta, nenasazujte je. I to je platný výsledek.
- Pokud už základní varianta dosahuje skóre 1,0, úloha se předčasně ukončí („všechny kandidátní varianty už dosahují
  dokonalého skóre“). Ukázaly to dva validační běhy: základní varianta, která už vyhovuje hodnotiteli,
  nedává optimalizátoru co zlepšovat, takže ztěžte datovou sadu nebo optimalizaci vynechte.

Praktická zjištění z validace:

- `builtin.task_adherence` samostatně ohodnotil stručnou základní variantu skóre 1,0, protože agent skutečně dodržel svůj
  vlastní pokyn. Přidání `builtin.response_completeness` a také `ground_truth` pro každý řádek odhalilo slabinu.
  Vybírejte hodnotitele, kteří měří to, co chcete zlepšit.
- V stažených výsledcích jednotlivých úloh odůvodnění hodnotitele neodkazovala na úroveň úlohy
  `criteria`, nespoléhejte se tedy pouze na ně; použijte `ground_truth` i hodnotitele.
- Kandidát zaměřený pouze na nástroje v jednom běhu dosáhl nižšího skóre než základní varianta. Kandidátní varianty mohou být horší.
- `apply` zapisuje `.agent_configs/<candidate>/`, záložní složku a nastavuje `baseline_opt_<job>` v rámci služby
  `OPTIMIZATION_CANDIDATE_ID` v `env` , což je způsob, jakým `azure.yaml`vybírá kandidátní variantu po
  `load_config()` jeho zápisu. `azd deploy <service-name>`.
- CLI přepisuje `metadata.yaml` pomocí klíče `tool_file` (v jednotném čísle).
- `azd ai agent init` zapsal koncový bod vašeho projektu do `azure.yaml`; tento soubor nezahrnujte do správy zdrojového kódu.

---

## Úklid

Po bězích optimalizátoru zůstávají ve vašem projektu prostředky. Po dokončení je odstraňte:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Spusťte jej ze složky projektu azd. `<service-name>` je klíč pod `services:` v `azure.yaml`,
, který se může lišit od nasazeného agenta `name:`. azd odmítne název agenta, který zároveň není názvem
služby. Po prvním zavolání agenta ponechte `--force` : bez něj může služba odpovědět
chybou HTTP 409, protože relace brání odstranění.

Nevytváří se jen agent. Každá úloha také zaregistruje jedno **vyhodnocení**
(`agent_optimization_eval_...`), jednu `opt-inline-...` **datovou sadu**, a jednu `eval-data-<timestamp>`
datovou sadu pro každý běh vyhodnocení. Při validaci v této lekci zanechaly tři úlohy 3 vyhodnocení a
43 datových sad (40 běhů vyhodnocení). Příkazy pro vyhodnocení pocházejí z rozšíření `azure.ai.evaluations`
a příkazy pro datové sady z odděleného rozšíření `azure.ai.dataset` . Obě rozšíření jsou ve verzi
**Beta**, a balíček `microsoft.foundry` neobsahuje ani jedno. Nainstalujte je a pak odstraňte
zbylé prostředky ze složky projektu azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Odstraněním vyhodnocení se odstraní jeho běhy, nikoli však jeho datové sady, takže odstraňte obojí. Předpona `eval-data-`
se používá také pro datové sady, které zanechávají jiné `azd ai eval` pracovní postupy, například v
[Lekci 13](../lesson-13-agent-cicd/README.md), proto před odstraněním podle předpony otevřete datovou sadu a zkontrolujte její řádky a čas
vytvoření. Ve verzi 1.3.1 není k dispozici příkaz `optimize delete` , takže úlohy zůstávají v
`optimize list` historii.

---

## Řešení potíží

| Příznak | Pravděpodobná příčina | Řešení |
| --- | --- | --- |
| `optimize` vrací chybu HTTP 400 | Předplatné nemá povolený přístup k verzi Preview | Požádejte svého kontaktu v Microsoftu o přístup (Learn). |
| `legacy optimization/eval configuration is not supported` | Starší agent `eval.yaml` nebo `--config` soubor s klíčem nejvyšší úrovně `agent` použijte příznaky, | nebo aktuální soubor požadavku na optimalizaci. `--eval`nebo aktuální soubor požadavku na optimalizaci. |
| `a dataset is required` / `at least one evaluator is required` | Chybí `--dataset` nebo `--evaluator` | Zadejte obojí. |
| `optimization_model ... required` | Chybí `--optimize-model` | Zadejte nasazený model `gpt-5.1` . |
| Při spuštění nebyla nalezena žádná konfigurace | `.agent_configs/baseline` není nasazen | Složku ponechte vedle `main.py` a mimo `.agentignore`. |
| Úloha se zasekla | Problém služby | `azd ai agent optimize cancel <operation-id>` a zkuste to znovu. |
| HTTP 429 | Sdílená kvóta modelu | Počkejte a zkuste to znovu; použijte méně řádků a kandidátů. |

---

## Zdroje

- [Co je optimalizátor agenta?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Připravte agenta na optimalizaci](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimalizace pokynů, dovedností, nástrojů a modelů agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Vytvoření datové sady pro vyhodnocení a hodnotitelů](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Náklady optimalizátoru agenta a využití tokenů](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Rychlý start: Optimalizace hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Další kroky

- Zpět na [Lekce 3: Vyhodnocování agentů](../lesson-3-agent-evals/README.md) a vytvořte kvalitnější hodnotitele.
- Pokračovat na [Lekce 12: Monitorování v produkčním prostředí](../lesson-12-production-monitoring/README.md) a sledovat agenta po optimalizaci v produkčním prostředí.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->