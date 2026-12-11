# Lekcia 9: Optimalizácia agenta pomocou nástroja Agent Optimizer (ukážka)

V [Lekcii 3](../lesson-3-agent-evals/README.md) ste merali agenta. Teraz necháte Microsoft
Foundry **vylepšiť ho za vás**. Nástroj **agent optimizer** spúšťa vášho agenta na malej testovacej množine,
hodnotí odpovede, navrhuje lepšie konfigurácie, hodnotí aj tie a oznámi vám, ktorá zvíťazila.
Víťaza skontrolujete, použijete a znova nasadíte.

> **Ukážka.** Nástroj agent optimizer aj príkaz `azd ai agent optimize` sú v **ukážkovej verzii**
> (Microsoft Learn skontrolované 10. decembra 2026). Znamená to, že príkazy, príznaky a výstup sa môžu
> medzi vydaniami meniť. Platia
> [Dodatočné podmienky používania ukážkových verzií služby Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> a vaše predplatné možno bude potrebné zaradiť na zoznam povolených (Learn uvádza chybu HTTP 400 s hlásením
> `optimize` „subscription not on allow list“). Pred spoliehaním sa na príznak si pripnite verzie nástrojov a znova si prečítajte
> `azd ai agent optimize --help` . Každé spustenie **volá vaše modely a
> agenta**, , takže sa zaň účtujú poplatky.

> **Čo bolo overené v tomto úložisku.** Spustenie naživo 10. decembra 2026 pomocou `azd` 1.40.2 a
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (priame príznaky, `gpt-5.1` pre oba
> modely, 2 kandidáti), `status`, `status --candidate`, `list`, `download`, `apply`,
> opätovné nasadenie a vyvolanie víťaznej konfigurácie, ako aj príkazy na vyčistenie (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nebolo overené naživo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ani `cancel` v spustenej úlohe
> (zrušenie dokončenej úlohy vráti chybu). Offline testy kontrolujú príkazy, príznaky a ukážkové súbory.

## Ciele vzdelávania

Na konci tejto lekcie budete vedieť:

- Vysvetliť, čo nástroj agent optimizer mení (pokyny, popisy nástrojov, model) a čo
  nikdy nemení (váš kód, logiku nástrojov, typy parametrov).
- Pripraviť hosťovaného agenta **na optimalizáciu** pomocou `load_config()` a priečinka `.agent_configs/baseline/` .
- Napísať malú evaluačnú množinu údajov s kritériami na úrovni úloh a spustiť celý cyklus: základné hodnotenie, množina údajov,
  hodnotiteľ, cieľ, kandidáti, stav, použitie alebo nasadenie, stiahnutie, zrušenie a zoznam.
- Prečítať tabuľku výsledkov a rozhodnúť, či je zlepšenie skóre skutočné.
- Rozhodnúť sa medzi **optimalizáciou**, **ručnou úpravou pokynov** a **spustením evaluácie z Lekcie 3**.

---

## Predpoklady

1. [Lekcia 3](../lesson-3-agent-evals/README.md) (evaluácie) a
   [Lekcia 4](../lesson-4-agentdeployment/README.md) (ste nasadili hosťovaného agenta zo zdrojového kódu).
2. Projekt Microsoft Foundry v oblasti, kde sú k dispozícii
   [hosťovaní agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimalizácia hosťovaných agentov je dostupná všade, kde sú dostupní hosťovaní agenti, okrem oblasti Norway East.
3. Roly: **Foundry User** v projekte (na nasadenie, vyvolanie a spúšťanie optimalizácií). Vytvorenie
   projektu alebo nasadenia modelu vyžaduje ďalšie oprávnenia (Owner alebo Contributor spolu s rolou na priraďovanie rolí).
4. Nasadenie **`gpt-5.1` modelu** v projekte. V tejto lekcii sa používa pre agenta, *evaluačný model*
   (hodnotí odpovede) a *optimalizačný model* (vytvára kandidátov). Pre všetky tri použite `gpt-5.1` .
   Pred plánovaním podľa konkrétneho modelu skontrolujte [harmonogram ukončenia podpory modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Nástroje: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** a rozšírenie
   **`azure.ai.agents` 1.3.1** , Python 3.12+. (`azd extension install azure.ai.agents`)Náklady
6. **Jedno spustenie s 8 úlohami, 1 hodnotiteľom a 2 kandidátmi vyhodnotí agenta pri.** 1 základnom hodnotení + 2 kandidátoch
   (× 8 riadkoch a hodnotiteľ posúdi každú odpoveď. Vzorec odhadu v Learn) je uvedený v časti
   Náklady na nástroj agent optimizer a využitie tokenov [Odhad ani údaj na portáli nepredstavujú limit výdavkov. Odstráňte vytvorené prostriedky](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   pozrite si (Vyčistenie
   [.](#clean-up)).

> **Najprv bezpečnosť.** Počas spustenia nástroj optimizer **skutočne volá nástroje vášho agenta**, s
> oprávneniami agenta. Nikdy neoptimalizujte agenta, ktorého nástroje zapisujú, odosielajú alebo odstraňujú čokoľvek v
> skutočnom systéme. Nástroje v tejto lekcii iba čítajú fiktívne údaje uložené v pamäti.

---

## 1. Čo nástroj optimizer robí (a čo nerobí)

Nástroju optimizer poskytnete **základnú konfiguráciu** (konfiguráciu, ktorú váš agent načítava dnes), **množinu údajov**
(s úlohami a kontrolami), **hodnotiteľov** (na určenie spôsobu hodnotenia) a **cieľ**. Potom opakuje tento cyklus:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Mení | Nemení |
| --- | --- |
| **Pokyny** (`instructions.md`) | Váš kód v jazyku Python, framework ani adaptér hostovania |
| **Popisy nástrojov** a popisy parametrov (`tools.json`) | Logiku nástrojov, typy parametrov, predvolené hodnoty ani povinné polia |
| **Zručnosti** (priečinok `skills/` , iba pre hosťovaných agentov; v tejto lekcii sa nepoužíva) | Vaše údaje, zdroje znalostí ani infraštruktúru |
| **Model** (iba ak mu poskytnete ďalšie nasadenia, ktoré môže prehľadávať `--target-model`) | Množinu údajov a hodnotiteľov |

Váš agent volá `load_config()` pri spustení. Ak nie je aktívne žiadne spustenie, vráti základnú konfiguráciu; počas
spustenia služba nasmeruje *ten istý kód* na kandidáta, takže na jeho vyskúšanie nemusíte nikdy upravovať kód.

### Ktorý typ agenta?

Prehľad v Learn uvádza, že **agenti s promptom** sa optimalizujú na portáli Foundry (na karte **Optimize**
a) hosťovaní agenti **pomocou Azure Developer CLI. Táto lekcia používa CLI, takže cieľom je** malý
hosťovaný agent **.**. Agenti s promptom nevyžadujú zmenu kódu a portál pred odoslaním zobrazuje odhad nákladov
, preto sa oplatí neskôr vyskúšať portál pri agentovi s promptom
([Rýchly štart: Optimalizácia agenta s promptom](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimalizovať, upraviť ručne alebo vyhodnotiť?

| Situácia | Použite |
| --- | --- |
| Zatiaľ neviete, či je agent dobrý | Najprv [evaluáciu z Lekcie 3](../lesson-3-agent-evals/README.md) . Optimalizácia bez dôveryhodného základného hodnotenia je plytvanie peniazmi. |
| Jedna jasná chyba (nesprávny tón, chýbajúce pravidlo) | Upravte pokyny sami. Je to rýchlejšie a zadarmo. |
| Veľa menších nedostatkov naprieč úlohami alebo chcete spravodlivo vyskúšať viacero preformulovaní a modelov | Nástroj optimizer: každého kandidáta testuje na tej istej množine údajov. |
| Slabina je v kóde nástroja, údajoch alebo načítavaní | Opravte kód alebo údaje. Nástroj optimizer mení iba to, čo model číta. |
| Agent už dosahuje takmer najvyššie skóre | Nie je čo zlepšovať: Learn označuje zlepšenia pod hodnotou 0.03 ako „šum“. |

---

## 2. Ukážka: zámerne slabý agent na zaškoľovanie

`onboarding-agent/` je malý hosťovaný agent pre fiktívnu spoločnosť (Contoso). Má tri
nástroje iba na čítanie (na vyhľadávanie kolegov, vzdelávacej cesty a kontrolného zoznamu). Jeho základné pokyny sú zámerne slabé
, aby mal nástroj optimizer čo vylepšovať:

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

`main.py` predstavuje celú integráciu:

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

Keďže základné pokyny hovoria „desať slov alebo menej“, agent nedokáže vypísať kontrolný zoznam ani
vrátiť funkčný kód, takže úplnosť vzhľadom na každú úlohu `ground_truth` je nízka. Práve tento nedostatok nástroj optimizer odstráni.

### Množina údajov

Množina údajov je súbor **JSONL**: s jednou úlohou na riadok a jedinečným `name`, `query`a voliteľnými kritériami na úrovni úlohy
`criteria` (, pričom každé kritérium je `name` a obsahuje konkrétne, testovateľné `instruction`). Vybraní hodnotitelia sa spustia pri každej
úlohe; kritériá pridávajú kontroly pre jednotlivé úlohy.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Počas učenia použite 3 až 10 úloh. Zahrňte hraničné prípady (, neznámu tému alebo požiadavku mimo rozsahu
požiadavku), pretože práve pri nich slabé pokyny zlyhávajú.

---

## 3. Praktická časť

Všetko spúšťajte z `lesson-9-agent-optimizer`. Použite **nový, jedinečný názov agenta**. Agenti Foundry
majú v rámci projektu jedinečné názvy, takže opätovným použitím názvu vytvoríte novú verziu daného agenta.

### Krok 1. Vytvorenie projektu azd a nasadenie základnej konfigurácie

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

*Pozorovanie: základná konfigurácia odpovedá stručne, najviac desiatimi slovami.*

> Ak `init` oznámi, že nie ste prihlásení, alebo sa pokúsi naklonovať šablónu z GitHubu, spustite ho vnútri
> úložiska Git (vo vašej kópii tohto kurzu) a skúste to znova; pomocou `--debug` sa nám to podarilo, keď
> obyčajné volanie zlyhalo. V našom prostredí išlo o nestabilné prihlasovanie, nie o zdokumentované správanie.

### Krok 2. Spustenie nástroja optimizer

Najjednoduchší spôsob odovzdá množinu údajov a hodnotiteľov priamo. `builtin.task_adherence` posudzuje
, či agent vykonal požadovanú úlohu; `builtin.response_completeness` porovnáva každú odpoveď s
kritériami v riadku `ground_truth`, čím sa odhalí príliš stručná základná konfigurácia.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Príznak | Význam |
| --- | --- |
| `--dataset` | Miestny súbor JSONL alebo registrovaná množina údajov, zadaná ako `name:version`. |
| `--evaluator` | Vstavaný alebo vlastný hodnotiteľ. Ak chcete pridať ďalších, zopakujte príznak. |
| `--eval-model` | Model, ktorý **hodnotí** odpovede. |
| `--optimize-model` | Model, ktorý **vytvára** kandidátov (`gpt-5.1` v tomto kurze). Povinné. |
| `--goal` | `improve_quality` (predvolená hodnota) alebo `reduce_cost`. |
| `--max-candidates` | Počet kandidátov, ktoré sa majú vytvoriť. Podľa Learn trvá vytvorenie 2 kandidátov približne 5 až 10 minút; predvolený počet je 5. |
| `--target-model` | Ďalšie nasadenia, ktoré sa majú vyhľadať ako obslužný model. Použite spolu s `--goal reduce_cost`. Model zhodný s aktuálnym modelom agenta sa vynechá. |
| `--no-wait` | Odošle požiadavku a vráti ID operácie namiesto čakania. |

> `azd` Verzia 1.40.2 s `azure.ai.agents` 1.3.1 **odmieta zastaraný agent `eval.yaml`**. Ak sa v
> starších poznámkach spomína, vytvorte evaluáciu pomocou `azd ai eval init` (pozrite si
> [Vytvorenie evaluačnej množiny údajov a hodnotiteľov](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> a odovzdajte `--eval <name>`, prípadne použite `--config` spolu so súborom požiadavky na optimalizáciu.

### Krok 3. Sledovanie spustenia

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Pri 2 kandidátoch a 8 úlohách trvá spustenie približne 8 až 16 minút. Kandidát môže mať stav `-`
, ak sa vyhľadávanie zastaví skôr, než sa dokončí jeho overenie; spustenie napriek tomu uspeje.

### Krok 4. Kontrola kandidáta

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Krok 5. Použitie víťaza, kontrola rozdielov a opätovné nasadenie

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapíše kandidáta do `.agent_configs/<candidate-id>/` a `azd deploy` nasadí ho.
`azd ai agent optimize deploy --candidate <candidate-id>` vytvorí verziu priamo cez
API bez zásahu do súborov. Learn odporúča `apply` a potom `deploy` pri všetkom, čo presahuje rýchly
test, pretože zmenu možno následne skontrolovať a uložiť do správy zdrojového kódu.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Krok 6. Porovnanie základnej a optimalizovanej konfigurácie

Znova položte tú istú otázku a porovnajte výsledok s krokom 1.

### Krok 7. Správa spustení

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funguje iba vtedy, keď je úloha zaradená do frontu alebo práve prebieha. `download` stiahne súbor, ktorý kandidát
deklaruje (napríklad správu o analýze trasovania); cesty získate pomocou
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Čítanie výsledkov

Skutočné spustenie z overenia (8 úloh, 2 hodnotitelia, `--max-candidates 2`, približne 16 minút):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Ako čítať výsledky:

- Skóre je zložená hodnota od 0,0 do 1,0. Learn považuje nárasty menšie než 0,03 za šum. Tento nárast
  (+0.28) je výrazný, ale týka sa **8 úloh**, preto ho považujte za signál, nie za dôkaz.
- **Cena za úlohu** je dôležitá. Víťaz stojí na jednu úlohu približne 2,7-krát viac než východiskové riešenie.
- **Pred nasadením skontrolujte rozdiely.** Víťazné pokyny narástli z jedného riadka na približne 66
  a obsahovali citované názvy a odpovede prevzaté z množiny údajov. Ide o **preučenie na testovaciu množinu**.
  Znova otestujte použitého agenta na úlohách, ktoré optimalizátor nevidel (v odloženej časti súboru alebo pri hodnotení v lekcii 3
  hodnotenie) pred jeho nasadením.
- Ak každý kandidát dosiahne nižšie skóre než východiskové riešenie, nenasadzujte ho. Aj to je platný výsledok.
- Ak východiskové riešenie už dosiahne skóre 1,0, úloha sa skončí predčasne („všetci kandidáti už dosahujú
  dokonalé skóre“). Ukázali to dve validačné spustenia: ak východiskové riešenie už spĺňa požiadavky hodnotiteľa
  optimalizátor ho nemá ako zlepšiť, preto buď sťažte množinu údajov, alebo optimalizáciu vynechajte.

Praktické zistenia z validácie:

- `builtin.task_adherence` samotné dosiahlo pri stručnom východiskovom riešení skóre 1,0, pretože agent dodržal vlastné
  pokyny. Pridanie `builtin.response_completeness` a tiež `ground_truth` pre každý riadok odhalilo
  slabé miesto. Vyberte si hodnotiteľov, ktorí merajú to, čo chcete zlepšiť.
- V stiahnutých výsledkoch pre jednotlivé úlohy neodkazovali zdôvodnenia hodnotiteľa na úroveň úlohy
  `criteria`, preto sa nespoliehajte iba na ne; použite `ground_truth` aj hodnotiteľov.
- Kandidát, ktorý v jednom spustení používal iba nástroje, dosiahol nižšie skóre než východiskové riešenie. Kandidáti môžu byť horší.
- `apply` zapisuje `.agent_configs/<candidate>/`, priečinok `baseline_opt_<job>` pre zálohy a nastavuje
  `OPTIMIZATION_CANDIDATE_ID` v rámci služby `env` v `azure.yaml`, podľa čoho
  `load_config()` vyberie kandidáta po `azd deploy <service-name>`.
- Rozhranie príkazového riadka prepíše `metadata.yaml` pomocou kľúča `tool_file` (v jednotnom čísle).
- `azd ai agent init` zapísalo koncový bod vášho projektu do `azure.yaml`; tento súbor nezaraďujte do správy zdrojového kódu.

---

## Čistenie

Spustenia optimalizátora ponechávajú vo vašom projekte zdroje. Po dokončení ich odstráňte:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Spustite ho z priečinka projektu azd. `<service-name>` je kľúč v `services:` v `azure.yaml`,
ktorý sa môže líšiť od koncového bodu nasadeného agenta `name:`. azd odmietne názov agenta, ktorý zároveň nie je názvom
služby. Ponechajte `--force` po vyvolaní agenta: bez neho môže služba odpovedať chybou
HTTP 409, pretože relácie blokujú odstránenie.

Nevytvára sa iba agent. Každá úloha zaregistruje aj jedno **hodnotenie**
(`agent_optimization_eval_...`), jednu `opt-inline-...` **množinu údajov**, a jednu `eval-data-<timestamp>`
množinu údajov pre každé spustenie hodnotenia. Pri validácii v tejto lekcii zostali po troch úlohách 3 hodnotenia a
43 množín údajov (40 spustení hodnotenia). Príkazy na prácu s hodnoteniami pochádzajú z rozšírenia `azure.ai.evaluations`
a príkazy na prácu s množinami údajov zo samostatného `azure.ai.dataset` rozšírenia. Obe sú
**vo verzii Beta**, a balík `microsoft.foundry` neobsahuje ani jedno. Nainštalujte ich a potom odstráňte
zvyšné položky z priečinka projektu azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Odstránením hodnotenia sa odstránia jeho spustenia, nie však jeho množiny údajov, preto odstráňte oboje. Predpona `eval-data-`
sa používa aj pre množiny údajov, ktoré zanechali iné pracovné postupy `azd ai eval` napríklad v
[lekcii 13](../lesson-13-agent-cicd/README.md), preto pred odstránením podľa predpony otvorte množinu údajov a skontrolujte jej riadky a čas vytvorenia. V rozhraní verzie 1.3.1 nie je k dispozícii príkaz
na odstránenie `optimize delete` , takže úlohy zostanú v
`optimize list` histórii.

---

## Riešenie problémov

| Príznak | Pravdepodobná príčina | Riešenie |
| --- | --- | --- |
| `optimize` vracia chybu HTTP 400 | Predplatné nemá povolený prístup k ukážkovej verzii | Požiadajte svojho kontakta v spoločnosti Microsoft o prístup (Learn). |
| `legacy optimization/eval configuration is not supported` | Starší agent `eval.yaml` alebo súbor `--config` s kľúčom najvyššej úrovne `agent` kľúč | Použite príznaky, `--eval`alebo aktuálny súbor žiadosti o optimalizáciu. |
| `a dataset is required` / `at least one evaluator is required` | Chýba `--dataset` alebo `--evaluator` | Zadajte oboje. |
| `optimization_model ... required` | Chýba `--optimize-model` | Zadajte nasadený `gpt-5.1` model. |
| Pri spustení sa nenašla konfigurácia | `.agent_configs/baseline` nie je nasadený | Priečinok ponechajte vedľa `main.py` a mimo systému správy zdrojového kódu `.agentignore`. |
| Úloha sa zasekla | Problém so službou | `azd ai agent optimize cancel <operation-id>` a skúste to znova. |
| HTTP 429 | Zdieľaná kvóta modelu | Počkajte a skúste to znova; použite menej riadkov a kandidátov. |

---

## Zdroje

- [Čo je optimalizátor agenta?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pripravte agenta na optimalizáciu](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimalizujte pokyny, zručnosti, nástroje a modely agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Vytvorte množinu údajov na hodnotenie a hodnotiteľov](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Náklady na optimalizátor agenta a využitie tokenov](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Rýchly úvod: Optimalizácia hosťovaného agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Ďalšie kroky

- Späť na [Lekcia 3: Hodnotenia agentov](../lesson-3-agent-evals/README.md) a vytvorte kvalitnejších hodnotiteľov.
- Pokračujte na [Lekcia 12: Monitorovanie v produkcii](../lesson-12-production-monitoring/README.md) a sledujte optimalizovaného agenta v produkcii.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->