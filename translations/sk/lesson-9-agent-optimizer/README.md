# Lekcia 9: Optimalizujte svojho agenta pomocou Agent Optimizer (ukážka)

V [lekcii 3](../lesson-3-agent-evals/README.md) ste merali agenta. Teraz necháte Microsoft
Foundry **vylepšiť ho za vás**. Nástroj **optimalizátor agentov** spúšťa vášho agenta na malej testovacej množine,
vyhodnocuje odpovede, navrhuje lepšie konfigurácie, vyhodnocuje aj tie a oznámi vám, ktorá z nich zvíťazila.
Víťaznú konfiguráciu skontrolujete, použijete a znova nasadíte.

> **Ukážka.** Optimalizátor agentov a `azd ai agent optimize` príkaz sú v **ukážke**
> (Microsoft Learn bol skontrolovaný 10. decembra 2026). Znamená to, že príkazy, príznaky a výstup sa môžu
> medzi vydaniami meniť, platia
> [Doplnkové podmienky používania ukážok Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> a vaše predplatné možno bude potrebné zaradiť na zoznam povolených (Learn uvádza chybu HTTP 400 pri
> `optimize` s hlásením „predplatné nie je na zozname povolených“). Pripnite verzie svojich nástrojov a pred spoliehaním sa na príznak si znovu prečítajte
> `azd ai agent optimize --help` Každé spustenie **volá vaše modely a vášho
> agenta**, , takže vám vznikajú náklady.

> **Čo bolo v tomto úložisku overené.** Spustenie 10. decembra 2026 naživo pomocou `azd` 1.40.2 a
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (priame príznaky, `gpt-5.1` pre oba
> modely, 2 kandidáti), `status`, `status --candidate`, `list`, `download`, `apply`,
> opätovné nasadenie a vyvolanie víťaza a príkazy na vyčistenie (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nebolo overené naživo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ani `cancel` pri spustenej úlohe
> (zrušenie dokončenej úlohy vráti chybu). Offline testy kontrolujú príkazy, príznaky a ukážkové súbory.

## Ciele lekcie

Na konci tejto lekcie budete vedieť:

- Vysvetliť, čo optimalizátor agentov mení (pokyny, opisy nástrojov, model) a čo
  nikdy nemení (váš kód, logiku nástrojov ani typy parametrov).
- Pripraviť hosťovaného agenta **na optimalizáciu** pomocou `load_config()` a priečinka `.agent_configs/baseline/` .
- Napísať malú evaluačnú množinu údajov s kritériami na úrovni úloh a spustiť celý cyklus: základný stav, množina údajov,
  evaluátor, cieľ, kandidáti, stav, použitie alebo nasadenie, stiahnutie, zrušenie a zoznam.
- Prečítať tabuľku výsledkov a rozhodnúť, či je zvýšenie skóre skutočné.
- Vybrať si medzi **optimalizáciou**, **a úpravou pokynov svojpomocne** a **spustením evaluácie z lekcie 3**.

---

## Predpoklady

1. [Lekcia 3](../lesson-3-agent-evals/README.md) (evaluácie) a
   [lekcia 4](../lesson-4-agentdeployment/README.md) (nasadili ste hosťovaného agenta zo zdrojového kódu).
2. Projekt Microsoft Foundry v oblasti, kde sú k dispozícii
   [hosťovaní agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimalizácia hosťovaných agentov je k dispozícii všade, kde sú dostupní hosťovaní agenti, okrem oblasti Norway East.
3. Roly: **Foundry User** v projekte (na nasadenie, vyvolávanie a spúšťanie optimalizácií). Vytvorenie
   projektu alebo nasadenia modelu vyžaduje rolu (Owner alebo Contributor spolu s rolou na priraďovanie rolí).
4. Nasadenie **`gpt-5.1` modelu** v projekte. V tejto lekcii sa používa pre agenta, *evaluačný model*
   (vyhodnocuje odpovede) a *optimalizačný model* (vytvára kandidátov). Pre všetky tri použite `gpt-5.1` tú istú možnosť.
   Pred plánovaním podľa modelu si pozrite [plán vyraďovania modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Nástroje: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** a rozšírenie
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Náklady.** Jedno spustenie s 8 úlohami, 1 evaluátorom a 2 kandidátmi vyhodnotí agenta pri
   (1 základnej konfigurácii + 2 kandidátoch) x 8 riadkoch a hodnotiteľ ohodnotí každú odpoveď. Vzorec odhadu v Learn
   nájdete v článku [Náklady a využitie tokenov v nástroji Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Odhad ani údaj na portáli nie sú limitom výdavkov. Odstráňte vytvorené prostriedky (pozrite si časť
   [Čistenie](#clean-up)).

> **Najskôr bezpečnosť.** Počas spustenia optimalizátor **skutočne volá nástroje vášho agenta**, s oprávneniami
> agenta. Nikdy neoptimalizujte agenta, ktorého nástroje zapisujú, odosielajú alebo odstraňujú údaje v
> reálnom systéme. Nástroje v tejto lekcii iba čítajú fiktívne údaje uložené v pamäti.

---

## 1. Čo optimalizátor robí (a čo nerobí)

Optimalizátoru zadáte **základnú konfiguráciu** (konfiguráciu, ktorú váš agent načítava dnes), **množinu údajov**
(s úlohami a kontrolami), **evaluátory** (spôsob hodnotenia) a **cieľ**. . Potom opakuje tento cyklus:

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
| **Opisy nástrojov** a opisy parametrov (`tools.json`) | Logiku nástrojov, typy parametrov, predvolené hodnoty ani povinné polia |
| **Zručnosti** (priečinok `skills/` , iba pre hosťovaných agentov; v tejto lekcii sa nepoužíva) | Vaše údaje, zdroje znalostí ani infraštruktúru |
| **Model** (iba ak mu poskytnete ďalšie nasadenia, medzi ktorými môže vyhľadávať `--target-model`) | Množinu údajov ani evaluátory |

Váš agent načítava `load_config()` pri spustení. Ak neprebieha žiadna úloha, vráti základnú konfiguráciu; počas
spustenia služba nasmeruje *ten istý kód* na kandidáta, takže pri skúšaní kandidáta nemusíte upravovať kód.

### Aký typ agenta?

V prehľade Learn sa uvádza, že **agentov s výzvami** optimalizujete na portáli Foundry (na karte **Optimize**
a) hosťovaných agentov **pomocou Azure Developer CLI. Táto lekcia používa CLI, takže cieľom je** malý
hosťovaný agent **.**. Pri agentoch s výzvami nie sú potrebné zmeny kódu a portál pred odoslaním zobrazuje odhad nákladov
. Preto sa oplatí neskôr vyskúšať portál pri agente s výzvami
([Rýchly štart: Optimalizácia agenta s výzvami](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimalizovať, upravovať ručne alebo vyhodnocovať?

| Situácia | Použite |
| --- | --- |
| Zatiaľ neviete, či je agent dobrý | Najskôr vykonajte [evaluáciu z lekcie 3](../lesson-3-agent-evals/README.md) . Optimalizácia bez spoľahlivého základného stavu je mrhaním peňazí. |
| Jedna jasná chyba (nesprávny tón, chýbajúce pravidlo) | Upravte pokyny sami. Je to rýchlejšie a zadarmo. |
| Viacero menších nedostatkov v rôznych úlohách alebo chcete spravodlivo vyskúšať niekoľko prepisov a modelov | Optimalizátor: každý kandidát otestuje na tej istej množine údajov. |
| Nedostatok sa týka kódu nástroja, údajov alebo načítavania | Opravte kód alebo údaje. Optimalizátor mení iba to, čo číta model. |
| Agent už dosahuje takmer najvyššie skóre | Nie je čo zlepšovať: Learn označuje zlepšenia menšie ako 0,03 za „šum“. |

---

## 2. Ukážka: zámerne slabý agent na zaškoľovanie

`onboarding-agent/` je malý hosťovaný agent pre fiktívnu spoločnosť (Contoso). Má tri
nástroje iba na čítanie (na vyhľadávanie kolegov, vzdelávacej cesty a kontrolného zoznamu). Jeho základná konfigurácia zámerne
obsahuje nedostatky, aby mal optimalizátor čo opravovať:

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

`main.py` je celá integrácia:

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

Keďže pokyny základnej konfigurácie hovoria „desať slov alebo menej“, agent nedokáže vypísať kontrolný zoznam ani
vrátiť funkčný kód, takže úplnosť vzhľadom na jednotlivé kritériá úloh `ground_truth` je nízka. Práve túto medzeru optimalizátor odstraňuje.

### Množina údajov

Množina údajov je súbor **JSONL**: s jednou úlohou na riadok a jedinečným `name`, `query`a voliteľnými kritériami na úrovni úloh
`criteria` (pričom každé kritérium je `name` a dopĺňa ho konkrétna, testovateľná `instruction`). Vybrané evaluátory sa spúšťajú pri každej
úlohe; kritériá pridávajú kontroly pre jednotlivé úlohy.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Počas učenia používajte 3 až 10 úloh. Zahrňte okrajové prípady (neznámu tému alebo požiadavku mimo rozsahu
požiadavku), pretože práve pri nich zlyhávajú slabé pokyny.

---

## 3. Praktická časť

Všetko spúšťajte z `lesson-9-agent-optimizer`. Použite **nový a jedinečný názov agenta**. Agenti Foundry
sú v rámci projektu jedineční podľa názvu, takže opätovné použitie názvu vytvorí novú verziu tohto agenta.

### Krok 1. Vytvorte projekt azd a nasaďte základnú konfiguráciu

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

> Ak `init` oznámi, že nie ste prihlásení, alebo sa pokúsi naklonovať šablónu z GitHubu, spustite ho v rámci
> úložiska Git (vo vašej kópii tohto kurzu) a skúste to znova; pri použití `--debug` sa nám to podarilo, hoci
> jednoduché volanie zlyhalo. V našom prostredí išlo o nestabilné prihlasovanie, nie o zdokumentované správanie.

### Krok 2. Spustite optimalizátor

Najjednoduchší spôsob priamo zadáva množinu údajov a evaluátory. `builtin.task_adherence` posudzuje
či agent urobil, čo sa od neho žiadalo; `builtin.response_completeness` porovnáva každú odpoveď s
riadku `ground_truth`, čím sa odhalí, že základná konfigurácia je príliš stručná.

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
| `--dataset` | Lokálny súbor JSONL alebo zaregistrovaná množina údajov, napríklad `name:version`. |
| `--evaluator` | Vstavaný alebo vlastný evaluátor. Zopakovaním príznaku pridáte ďalšie. |
| `--eval-model` | Model, ktorý **hodnotí** odpovede. |
| `--optimize-model` | Model, ktorý **vytvára** kandidátov (`gpt-5.1` v tomto kurze). Povinné. |
| `--goal` | `improve_quality` (predvolené) alebo `reduce_cost`. |
| `--max-candidates` | Počet kandidátov, ktoré sa majú vytvoriť. Learn: 2 zaberú približne 5 až 10 minút; predvolená hodnota je 5. |
| `--target-model` | Ďalšie nasadenia, ktoré sa majú preskúmať ako obslužný model. Použite spolu s `--goal reduce_cost`. Model zhodný s aktuálnym modelom agenta sa vynechá. |
| `--no-wait` | Odošle úlohu a vráti ID operácie namiesto čakania. |

> `azd` 1.40.2 s `azure.ai.agents` 1.3.1 **odmieta zastaraného agenta `eval.yaml`**. Ak sa vo vašich
> starších poznámkach spomína, vytvorte evaluáciu pomocou `azd ai eval init` (pozrite si časť
> [Vytvorenie evaluačnej množiny údajov a evaluátorov](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> a zadajte `--eval <name>`, alebo použite `--config` spolu so súborom požiadavky na optimalizáciu.

### Krok 3. Sledujte spustenie

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Spustenie 2 kandidátov na 8 úlohách trvá približne 8 až 16 minút. Kandidát môže zobrazovať stav `-`
ak sa vyhľadávanie zastaví pred dokončením overenia; spustenie aj tak prebehne úspešne.

### Krok 4. Skontrolujte kandidáta

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Krok 5. Použite víťaza, skontrolujte rozdiely a znova nasaďte

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapíše kandidáta do `.agent_configs/<candidate-id>/` a `azd deploy` nasadí ho.
`azd ai agent optimize deploy --candidate <candidate-id>` vytvorí verziu priamo cez
API bez úpravy vašich súborov. Learn odporúča `apply` a potom `deploy` pri všetkom, čo presahuje rýchly
test, pretože zmenu potom možno skontrolovať a je uložená v správe zdrojového kódu.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Krok 6. Porovnajte základnú a optimalizovanú konfiguráciu

Znova položte rovnakú otázku a porovnajte odpoveď s krokom 1.

### Krok 7. Spravujte spustenia

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funguje iba vtedy, keď je úloha zaradená do frontu alebo prebieha. `download` načíta súbor, ktorý kandidát
uvádza (napríklad správu o analýze stopy); cesty získate pomocou
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Čítanie výsledkov

Skutočné spustenie z overenia (8 úloh, 2 evaluátory, `--max-candidates 2`, približne 16 minút):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Ako čítať výsledky:

- Skóre je zložené z viacerých hodnôt v rozsahu od 0,0 do 1,0. Learn považuje nárasty menšie ako 0,03 za šum. Tento nárast
  (+0.28) je výrazný, ale týka sa **8 úloh**, preto ho považujte za signál, nie za dôkaz.
- **Cena za úlohu** je dôležitá. Víťaz stojí za úlohu približne 2,7-krát viac než základný model.
- **Pred nasadením skontrolujte rozdiely.** Pokyny víťazného kandidáta narástli z jedného riadka na približne 66
  a obsahovali citované názvy a odpovede prevzaté zo súboru údajov. Ide o **preučenie na testovaciu množinu**.
  Znova otestujte nasadeného agenta na úlohách, ktoré optimalizátor nikdy nevidel (v odloženom súbore alebo v evaluácii v Lekcii 3
  vyhodnotenie) ešte pred jeho nasadením.
- Ak každý kandidát dosiahne horšie skóre než základný model, nenasadzujte ho. Aj to je platný výsledok.
- Ak už základný model dosahuje skóre 1,0, úloha sa predčasne ukončí („všetci kandidáti už dosahujú
  dokonalé skóre“). Potvrdili to dva validačné behy: základný model, ktorý už spĺňa požiadavky hodnotiteľa,
  nenecháva optimalizátoru nič na zlepšenie, preto vytvorte náročnejší súbor údajov alebo optimalizáciu vynechajte.

Praktické zistenia z validácie:

- `builtin.task_adherence` samostatne ohodnotil stručný základný model skóre 1,0, pretože agent dodržal svoj
  vlastný pokyn. Pridanie `builtin.response_completeness` a jedného `ground_truth` na každý riadok odhalilo slabinu. Vyberajte hodnotiteľov, ktorí merajú to, čo chcete zlepšiť.
  Vyberte hodnotiteľov, ktorí merajú to, čo chcete zlepšiť.
- Vo výsledkoch stiahnutých pre jednotlivé úlohy odôvodnenia hodnotiteľa neuvádzali
  `criteria`na úrovni úlohy, preto sa nespoliehajte iba na ne; použite `ground_truth` aj hodnotiteľov.
- Kandidát používajúci iba nástroje dosiahol v jednom behu nižšie skóre než základný model. Kandidáti môžu byť horší.
- `apply` zapisuje `.agent_configs/<candidate>/`, priečinok so zálohami a nastavuje `baseline_opt_<job>` pod službou
  `OPTIMIZATION_CANDIDATE_ID` v `env` ; takto `azure.yaml`vyberie kandidáta po
  `load_config()` vyberie kandidáta po `azd deploy <service-name>`.
- CLI prepíše `metadata.yaml` pomocou kľúča `tool_file` (v jednotnom čísle).
- `azd ai agent init` zapísal koncový bod vášho projektu do `azure.yaml`; tento súbor neukladajte do systému na správu zdrojového kódu.

---

## Vyčistenie

Po behoch optimalizátora zostávajú vo vašom projekte prostriedky. Po dokončení ich odstráňte:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Spustite ho z priečinka projektu azd. `<service-name>` je kľúč v časti `services:` v `azure.yaml`,
ktorý sa môže líšiť od názvu nasadeného agenta `name:`. azd odmieta názov agenta, ktorý nie je zároveň názvom
služby. Ponechajte `--force` po vyvolaní agenta: bez neho môže služba odpovedať
HTTP 409, pretože relácie blokujú odstránenie.

Nevytvára sa iba agent. Každá úloha zaregistruje aj jednu **evaluáciu**
(`agent_optimization_eval_...`), jednu `opt-inline-...` **množinu údajov**, a jednu `eval-data-<timestamp>`
množinu údajov pre každý evaluačný beh. Pri validácii v tejto lekcii zostali po troch úlohách 3 evaluácie a
43 množín údajov (40 evaluačných behov). Príkazy pre evaluácie pochádzajú z rozšírenia `azure.ai.evaluations`
a príkazy pre množiny údajov zo samostatného `azure.ai.dataset` rozšírenia. Obe sú
**vo verzii Beta**, a `microsoft.foundry` balík neobsahuje ani jedno. Nainštalujte ich a potom odstráňte
zvyšné položky z priečinka projektu azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Odstránením evaluácie sa odstránia jej behy, nie však jej množiny údajov, preto odstráňte oboje. Predpona `eval-data-`
sa používa aj pre množiny údajov, ktoré vytvoria iné `azd ai eval` pracovné postupy, napríklad v
[Lekcii 13](../lesson-13-agent-cicd/README.md), preto pred odstránením podľa predpony otvorte množinu údajov a skontrolujte jej riadky a čas
vytvorenia. Vo verzii 1.3.1 nie je k dispozícii príkaz `optimize delete` príkaz
`optimize list` histórii.

---

## Riešenie problémov

| Príznak | Pravdepodobná príčina | Riešenie |
| --- | --- | --- |
| `optimize` vracia HTTP 400 | Predplatné nemá povolený prístup k verzii Preview | Požiadajte svoj kontakt v spoločnosti Microsoft o prístup (Learn). |
| `legacy optimization/eval configuration is not supported` | Starší agent `eval.yaml` alebo súbor `--config` s kľúčom najvyššej úrovne `agent` kľúčom | Použite príznaky, `--eval`alebo aktuálny súbor žiadosti o optimalizáciu. |
| `a dataset is required` / `at least one evaluator is required` | Chýba `--dataset` alebo `--evaluator` | Zadajte oboje. |
| `optimization_model ... required` | Žiadny `--optimize-model` | Zadajte nasadený `gpt-5.1` model. |
| Pri spustení sa nenašla konfigurácia | `.agent_configs/baseline` nie je nasadený | Priečinok ponechajte vedľa `main.py` a mimo `.agentignore`. |
| Úloha uviazla | Problém služby | `azd ai agent optimize cancel <operation-id>` a skúste to znova. |
| HTTP 429 | Zdieľaná kvóta modelu | Počkajte a skúste to znova; použite menej riadkov a kandidátov. |

---

## Zdroje

- [Čo je optimalizátor agenta?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pripravte agenta na optimalizáciu](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimalizujte pokyny, zručnosti, nástroje a modely agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Vytvorte evaluačnú množinu údajov a hodnotiteľov](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Náklady a využitie tokenov optimalizátora agenta](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Rýchly štart: Optimalizácia hostovaného agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Ďalšie kroky

- Späť na [Lekcia 3: Evaluácie agenta](../lesson-3-agent-evals/README.md) a vytvorte kvalitnejších hodnotiteľov.
- Pokračovať na [Lekcia 12: Monitorovanie v produkcii](../lesson-12-production-monitoring/README.md) a sledovať optimalizovaného agenta v produkcii.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vyhlásenie o zodpovednosti**:
Tento dokument bol preložený pomocou AI prekladateľskej služby [Co-op Translator](https://github.com/Azure/co-op-translator). Hoci sa snažíme o presnosť, vezmite prosím na vedomie, že automatické preklady môžu obsahovať chyby alebo nepresnosti. Pôvodný dokument v jeho natívnom jazyku by mal byť považovaný za autoritatívny zdroj. Pre kritické informácie sa odporúča profesionálny ľudský preklad. Nie sme zodpovední za žiadne nedorozumenia alebo nesprávne interpretácie vyplývajúce z použitia tohto prekladu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->