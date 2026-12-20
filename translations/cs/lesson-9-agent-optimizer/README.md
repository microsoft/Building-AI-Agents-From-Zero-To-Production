# Lekce 9: Optimalizace agenta pomocí Agent Optimizer (verze Preview)

V [Lekci 3](../lesson-3-agent-evals/README.md) jste změřili agenta. Nyní necháte Microsoft
Foundry **ho za vás vylepšit**. Optimalizátor **agenta** spustí agenta na malé testovací sadě,
ohodnotí odpovědi, navrhne lepší konfigurace, také je ohodnotí a sdělí vám, která zvítězila.
Prohlédnete si vítěznou konfiguraci, použijete ji a znovu nasadíte.

> **Verze Preview.** Optimalizátor agenta a příkaz `azd ai agent optimize` jsou ve **verzi Preview**
> (Microsoft Learn ověřeno 10. prosince 2026). To pro vás znamená: příkazy, příznaky a výstup se mohou
> mezi vydáními měnit, platí
> [Doplňující podmínky použití služby Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> a vaše předplatné možná musí být pro tuto funkci povoleno (Learn uvádí chybu HTTP 400 u
> `optimize` jako „předplatné není na seznamu povolených“). Než se začnete spoléhat na nějaký příznak, připněte verze svých nástrojů a znovu si přečtěte
> `azd ai agent optimize --help` Než se začnete spoléhat na příznak, znovu si přečtěte **volá vaše modely a vašeho
> agenta**, takže vznikají poplatky.

> **Co je ověřeno v tomto úložišti.** Živé spuštění 10. prosince 2026 s `azd` 1.40.2 a
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (přímými příznaky, `gpt-5.1` pro oba
> modely, 2 kandidáty), `status`, `status --candidate`, `list`, `download`, `apply`, dále
> opětovné nasazení a vyvolání vítězného kandidáta a příkazy pro vyčištění (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Neověřeno při živém spuštění:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ani `cancel` u probíhající úlohy
> (cancel u dokončené úlohy vrátí chybu). Offline testy kontrolují příkazy, příznaky a ukázkové soubory.

## Cíle výuky

Na konci této lekce budete umět:

- Vysvětlit, co optimalizátor agenta mění: (pokyny, popisy nástrojů, model) a co
  nikdy nemění: (váš kód, logiku nástrojů, typy parametrů).
- Připravit hostovaného agenta **pro optimalizátor** pomocí `load_config()` a `.agent_configs/baseline/` složky.
- Napsat malou evaluační datovou sadu s kritérii na úrovni úloh a spustit celý cyklus: základní stav, datová sada,
  evaluátor, cíl, kandidáti, stav, použití nebo nasazení, stažení, zrušení a výpis.
- Číst tabulku výsledků a rozhodnout, zda je zlepšení skóre skutečné.
- Zvolit mezi **optimalizací,**, **ruční úpravou pokynů** a **spuštěním vyhodnocení z Lekce 3**.

---

## Požadavky

1. [Lekce 3](../lesson-3-agent-evals/README.md) (vyhodnocení) a
   [Lekce 4](../lesson-4-agentdeployment/README.md) (jste nasadili hostovaného agenta ze zdrojového kódu).
2. Projekt Microsoft Foundry v oblasti, kde jsou
   [hostovaní agenti dostupní](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimalizace hostovaného agenta je dostupná všude, kde jsou dostupní hostovaní agenti, kromě oblasti Norway East.
3. Role: **Foundry User** v projektu (pro nasazování, vyvolávání a spouštění optimalizací)Vytvoření
   projektu nebo nasazení modelu vyžaduje vyšší oprávnění (Owner nebo Contributor spolu s rolí pro přiřazování rolí).
4. Nasazení **`gpt-5.1` deployment** v projektu. V této lekci se používá pro agenta, *evaluační model*
   (hodnotí odpovědi) a *optimalizační model* (vytváří kandidáty). Použijte `gpt-5.1` pro všechny tři.
   Před plánováním s modelem zkontrolujte [plán vyřazení modelů](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Nástroje: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** a rozšíření
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Náklady.** Jedno spuštění s 8 úlohami, 1 evaluátorem a 2 kandidáty vyhodnotí agenta na
   (1 základním + 2 kandidátech) x 8 řádcích a hodnotitel posoudí každou odpověď. Vzorec odhadu v Learn
   je uveden v [Náklady a využití tokenů optimalizátoru agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ani odhad, ani údaj na portálu nepředstavuje limit útraty. Odstraňte vytvořené prostředky; (viz
   [Vyčištění](#clean-up)).

> **Bezpečnost na prvním místě.** Během spuštění optimalizátor **skutečně volá nástroje vašeho agenta**, s oprávněními
> agenta. Nikdy neoptimalizujte agenta, jehož nástroje zapisují, odesílají nebo odstraňují cokoli v
> reálném systému. Nástroje v této lekci pouze čtou fiktivní data uložená v paměti.

---

## 1. Co optimalizátor dělá (a co nedělá)

Optimalizátoru zadáte **výchozí konfiguraci** (konfiguraci, kterou váš agent načítá dnes), dále **datovou sadu**
(úloh s kontrolami), **evaluátory** (způsob hodnocení) a **cíl**. Poté opakuje cyklus:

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
| **Pokyny** (`instructions.md`) | Váš kód Pythonu, framework ani hostingový adaptér |
| **Popisy nástrojů** a popisy parametrů (`tools.json`) | Logiku nástrojů, typy parametrů, výchozí hodnoty a povinná pole |
| **Dovednosti** (složku `skills/` , pouze u hostovaných agentů; v této lekci se nepoužívá) | Vaše data, zdroje znalostí ani infrastrukturu |
| **Model** (pouze pokud mu zadáte další nasazení, která má prohledat `--target-model`) | Datovou sadu a evaluátory |

Váš agent volá `load_config()` při spuštění. Pokud není spuštěna žádná úloha, vrátí výchozí konfiguraci; během
spuštění služba nasměruje *stejný kód* na kandidáta, takže kvůli vyzkoušení kandidáta nikdy nemusíte upravovat kód.

### Jaký typ agenta?

Přehled Learn uvádí, že **agenti promptů** se optimalizují na portálu Foundry (na kartě **Optimize**
karty) a **hostovaní agenti** pomocí Azure Developer CLI. Tato lekce používá CLI, takže cílem je
malý **hostovaný agent**. Agenti promptů nevyžadují změnu kódu a portál před odesláním zobrazuje odhad nákladů,
což je dobrý důvod, proč později vyzkoušet portál pro agenta promptu
([Rychlý start: Optimalizace agenta promptu](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimalizovat, upravit ručně, nebo vyhodnotit?

| Situace | Použijte |
| --- | --- |
| Zatím nevíte, zda je agent dobrý | Nejprve [Lekce 3](../lesson-3-agent-evals/README.md) vyhodnocení. Optimalizace bez důvěryhodného výchozího stavu je plýtvání penězi. |
| Jedna jasná chyba (nesprávný tón, chybějící pravidlo) | Upravte pokyny sami. Je to rychlejší a zdarma. |
| Mnoho drobných nedostatků napříč úlohami nebo chcete spravedlivě vyzkoušet několik přepisů a modelů | Optimalizátor: testuje každého kandidáta na stejné datové sadě. |
| Nedostatek je v kódu nástroje, datech | nebo načítání. Opravte kód nebo data. Optimalizátor mění pouze to, co model čte. |
| Agent už dosahuje téměř nejvyššího skóre | Není co zlepšovat: Learn označuje zlepšení pod 0,03 jako „šum“. |

---

## 2. Ukázka: záměrně slabý agent pro zaškolování

`onboarding-agent/` je malý hostovaný agent pro fiktivní společnost (Contoso). Má tři
nástroje pouze pro čtení (vyhledání kolegů, nalezení vzdělávací cesty, získání kontrolního seznamu). Jeho výchozí stav je slabý, pokud jde o
účel, takže optimalizátor má co napravovat:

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

`main.py` představuje celou integraci:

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
vrátit funkční kód, takže úplnost vzhledem ke každé úloze `ground_truth` je nízká. Právě tuto mezeru optimalizátor odstraňuje.

### Datová sada

Datová sada je **JSONL**: jeden úkol na řádek s jedinečným `name`, dále `query`a volitelnými kritérii na úrovni úlohy
`criteria` (z nichž každé je `name` doplněno o konkrétní a testovatelné `instruction`). Zvolené evaluátory se spouštějí pro každou
úlohu; kritéria přidávají kontroly pro jednotlivé úlohy.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Během učení datovou sadu omezte na 3 až 10 úloh. Zahrňte okrajové případy (neznámé téma, požadavek mimo rozsah
požadavek), protože právě zde selhávají slabé pokyny.

---

## 3. Praktická část

Spusťte vše z `lesson-9-agent-optimizer`. Použijte **nový, jedinečný název agenta**. Agenti Foundry
mají v rámci projektu jedinečný název, takže opětovné použití názvu vytvoří novou verzi daného agenta.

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

**Pozorování: výchozí agent odpovídá stručně, maximálně deseti slovy.*.*

> Pokud `init` sdělí, že nejste přihlášeni, nebo se pokusí naklonovat šablonu z GitHubu, spusťte jej uvnitř
> úložiště Git (své kopie tohoto kurzu) a zkuste to znovu; s `--debug` to u nás fungovalo, když
> prosté volání nefungovalo. V našem prostředí šlo o nestabilní přihlášení, nikoli o zdokumentované chování.

### Krok 2. Spusťte optimalizátor

Nejjednodušší způsob předává datovou sadu a evaluátory přímo. `builtin.task_adherence` hodnotí
zda agent provedl požadovaný úkol; `builtin.response_completeness` porovnává každou odpověď s
řádkem `ground_truth`datové sady, čímž odhalí příliš stručný výchozí stav.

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
| `--dataset` | Místní soubor JSONL nebo registrovaná datová sada jako `name:version`. |
| `--evaluator` | Předdefinovaný nebo vlastní evaluátor. Opakováním příznaku přidáte další. |
| `--eval-model` | Model, který **hodnotí** odpovědi. |
| `--optimize-model` | Model, který **vytváří** kandidáty (`gpt-5.1` v tomto kurzu). Povinné. |
| `--goal` | `improve_quality` (výchozí) nebo `reduce_cost`. |
| `--max-candidates` | Počet kandidátů, které se mají vygenerovat. Learn: 2 trvají přibližně 5 až 10 minut; výchozí hodnota je 5. |
| `--target-model` | Další nasazení, která se mají prohledat jako obslužný model. Použijte spolu s `--goal reduce_cost`. Model totožný s aktuálním modelem agenta se vyřadí. |
| `--no-wait` | Odeslat a vrátit ID operace namísto čekání. |

> `azd` 1.40.2 s `azure.ai.agents` 1.3.1 **odmítá zastaralého agenta `eval.yaml`**. Pokud vaše
> starší poznámky tuto možnost zmiňují, vytvořte vyhodnocení pomocí `azd ai eval init` (viz
> [Vytvoření datové sady a evaluátorů pro vyhodnocení](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> a předejte `--eval <name>`, nebo použijte `--config` se souborem požadavku na optimalizaci.

### Krok 3. Sledujte běh

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Běh se dvěma kandidáty na osmi úlohách trvá přibližně 8 až 16 minut. Kandidát může zobrazovat `-`
pokud se vyhledávání zastaví před dokončením ověřování; běh i tak uspěje.

### Krok 4. Zkontrolujte kandidáta

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Krok 5. Použijte vítěze, zkontrolujte rozdíl a znovu nasaďte

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapíše kandidáta do `.agent_configs/<candidate-id>/` a `azd deploy` nasadí ho.
`azd ai agent optimize deploy --candidate <candidate-id>` vytvoří verzi přímo prostřednictvím
API, aniž by se dotklo vašich souborů. Learn doporučuje `apply` a poté `deploy` pro cokoli nad rámec rychlého
testu, protože změnu pak lze zkontrolovat a je ve správě zdrojového kódu.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Krok 6. Porovnejte výchozí a optimalizovanou konfiguraci

Znovu vyvolejte stejnou otázku a porovnejte výsledek s krokem 1.

### Krok 7. Spravujte spuštění

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funguje pouze tehdy, když je úloha zařazená do fronty nebo právě probíhá. `download` načte soubor, který kandidát
deklaruje (například sestavu analýzy trasování); cesty získáte z
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Čtení výsledků

Skutečné spuštění z ověření (8 úloh, 2 evaluátory, `--max-candidates 2`přibližně 16 minut):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Jak číst výsledky:

- Skóre je složené a pohybuje se od 0,0 do 1,0. Learn považuje zvýšení pod 0,03 za šum. Toto zvýšení
  (+0.28) je výrazné, ale týká se **8 úloh**, berte ho tedy jako signál, ne jako důkaz.
- **Náklady na úlohu** jsou důležité. Vítězná varianta stojí na úlohu přibližně 2,7krát více než výchozí varianta.
- **Před nasazením zkontrolujte rozdíly.** Vítězné instrukce se rozrostly z jednoho řádku na přibližně 66
  a obsahují citované názvy a odpovědi převzaté z datové sady. Jde tedy o **přeučení na vaši testovací sadu**.
  Znovu otestujte použitého agenta na úlohách, které optimalizátor neviděl (na vyhrazeném souboru nebo v rámci vyhodnocení v lekci 3
  vyhodnocení) než ho nasadíte.
- Pokud všechny kandidátní varianty dosáhnou horšího skóre než výchozí varianta, nenasazujte je. I to je platný výsledek.
- Když už výchozí varianta dosahuje skóre 1,0, úloha se předčasně ukončí („všichni kandidáti již dosahují
  dokonalého skóre“). Ukázaly to dva běhy validace: výchozí varianta, která už splňuje požadavky hodnotitele,
  nedává optimalizátoru co zlepšovat, takže buď vytvořte náročnější datovou sadu, nebo optimalizaci přeskočte.

Praktická zjištění z validace:

- `builtin.task_adherence` samostatně dosáhlo u stručné výchozí varianty skóre 1,0, protože agent skutečně postupoval podle svého
  vlastního pokynu. Přidání `builtin.response_completeness` a také `ground_truth` na každý řádek odhalilo
  slabinu. Vybírejte hodnotitele, kteří měří to, co chcete zlepšit.
- V podrobných výsledcích pro jednotlivé úlohy stažených z běhu nebylo v odůvodněních hodnotitele uvedeno, jaká je úroveň úlohy
  `criteria`, nespoléhejte se proto pouze na ně; použijte `ground_truth` i hodnotitele.
- Kandidátní varianta používající pouze nástroje měla v jednom běhu nižší skóre než výchozí varianta. Kandidátní varianty mohou být horší.
- `apply` zapisuje `.agent_configs/<candidate>/`, záložní složku a nastavuje `baseline_opt_<job>` v rámci služby
  `OPTIMIZATION_CANDIDATE_ID` v `env` , což je způsob, jakým `azure.yaml`vybírá kandidátní variantu po
  `load_config()` Příkazové rozhraní CLI přepisuje `azd deploy <service-name>`.
- pomocí klíče `metadata.yaml` v jednotném čísle `tool_file` (zapsalo koncový bod vašeho projektu do).
- `azd ai agent init` ; tento soubor nezařazujte do správy zdrojového kódu. `azure.yaml`Úklid

---

## Běhy optimalizátoru zanechávají ve vašem projektu prostředky. Až skončíte, odstraňte je:

Spusťte ho ze složky projektu azd.

```bash
azd ai agent delete <service-name> --force --no-prompt
```

je klíč v části `<service-name>` v `services:` který se může lišit od nasazeného agenta `azure.yaml`,
. azd odmítne název agenta, který zároveň není názvem `name:`služby. Ponechte
po vyvolání agenta: bez něj může služba vrátit `--force` HTTP 409, protože relace brání odstranění.
Agent není jediná vytvořená položka. Každá úloha také zaregistruje jednu

evaluaci **, jednu**
(`agent_optimization_eval_...`)datovou sadu `opt-inline-...` **a jednu**, datovou sadu pro každý běh vyhodnocení. Při validaci v této lekci zanechaly tři úlohy 3 evaluace a `eval-data-<timestamp>`
43 datových sad
40 běhů vyhodnocení (. Příkazy pro evaluace poskytuje rozšíření)a příkazy pro datové sady samostatné rozšíření `azure.ai.evaluations`
. Obě rozšíření jsou ve verzi `azure.ai.dataset` Beta
**a balíček**, neobsahuje ani jedno. Nainstalujte je a poté odstraňte `microsoft.foundry` zbytky ze složky projektu azd:
Odstraněním evaluace se odstraní její běhy, nikoli však datové sady, proto odstraňte obojí. Předpona

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

se používá také u datových sad, které zanechají jiné `eval-data-`
pracovní postupy, například v `azd ai eval` lekci 13
[, proto před odstraněním podle předpony otevřete datovou sadu a zkontrolujte její řádky a čas](../lesson-13-agent-cicd/README.md)vytvoření. Ve verzi 1.3.1 není žádný příkaz
k dispozici, takže úlohy zůstávají v `optimize delete` historii.
`optimize list` Řešení potíží

---

## Příznak

| Pravděpodobná příčina | Řešení | vrací HTTP 400 |
| --- | --- | --- |
| `optimize` Předplatné nemá povolený přístup k verzi Preview | Požádejte o přístup svého kontaktu ve společnosti Microsoft | Learn (Starší agent). |
| `legacy optimization/eval configuration is not supported` | nebo soubor `eval.yaml` s klíčem nejvyšší úrovně `--config` Použijte příznaky, `agent` nebo aktuální soubor požadavku na optimalizaci. | Chybí `--eval`nebo |
| `a dataset is required` / `at least one evaluator is required` | Zadejte obojí. `--dataset` Chybí `--evaluator` | Zadejte nasazený |
| `optimization_model ... required` | model. `--optimize-model` | Při spuštění nebyla nalezena konfigurace `gpt-5.1` není nasazeno |
| Ponechte složku vedle | `.agent_configs/baseline` a mimo | Úloha se zasekla `main.py` Problém služby `.agentignore`. |
| a zkuste to znovu. | HTTP 429 | `azd ai agent optimize cancel <operation-id>` Sdílená kvóta modelu |
| Počkejte a zkuste to znovu; použijte méně řádků a kandidátních variant. | Zdroje | Co je optimalizátor agentů? |

---

## Připravte agenta na optimalizaci

- [Optimalizujte instrukce, dovednosti, nástroje a modely agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Vytvořte vyhodnocovací datovou sadu a hodnotitele](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Náklady na optimalizátor agentů a využití tokenů](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Rychlý start: Optimalizace hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Další kroky](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Zpět k](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Lekce 3: Vyhodnocování agentů

- a vytváření kvalitnějších hodnotitelů. [Pokračovat k](../lesson-3-agent-evals/README.md) Lekce 12: Monitorování v produkci
- a sledovat optimalizovaného agenta v produkčním prostředí. [další část](../lesson-12-production-monitoring/README.md) a sledovat optimalizovaného agenta v produkčním prostředí.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Prohlášení o omezení odpovědnosti**:
Tento dokument byl přeložen pomocí AI překladatelské služby [Co-op Translator](https://github.com/Azure/co-op-translator). Přestože usilujeme o co největší přesnost, mějte prosím na paměti, že automatizované překlady mohou obsahovat chyby nebo nepřesnosti. Originální dokument v jeho mateřském jazyce by měl být považován za autoritativní zdroj. Pro kritické informace se doporučuje profesionální lidský překlad. Nejsme odpovědní za jakékoli nedorozumění nebo nesprávné interpretace vzniklé použitím tohoto překladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->