# Lekcija 9: Optimizirajte agenta z Agent Optimizerjem (predogled)

V [Lekciji 3](../lesson-3-agent-evals/README.md) ste izmerili agenta. Zdaj Microsoftu dovolite, da
Foundry **ga izboljša namesto vas**. Optimizator **agentov** zažene vašega agenta na majhnem preizkusnem naboru,
oceni odgovore, predlaga boljše konfiguracije, oceni tudi te in vam pove, katera je zmagala.
Pregledate zmagovalno konfiguracijo, jo uporabite in znova uvedete.

> **Predogled.** Optimizator agentov in ukaz `azd ai agent optimize` sta v **predogledu**
> (Microsoft Learn preverjeno 10. decembra 2026). To za vas pomeni: ukazi, zastavice in izhod se lahko
> med izdajami spremenijo; veljajo
> [Dodatni pogoji uporabe za predoglede Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> in vaša naročnina bo morda morala biti dodana na seznam dovoljenih (Learn navaja HTTP 400 pri
> `optimize` kot »naročnina ni na seznamu dovoljenih«). Zaklenite različice orodij in znova preberite
> `azd ai agent optimize --help` preden se zanesete na zastavico. Vsak zagon **kliče vaše modele in vašega
> agenta**, zato nastanejo stroški.

> **Kaj je preverjeno v tem skladišču.** Zagon v živo 10. decembra 2026 z `azd` 1.40.2 in
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (neposredne zastavice, `gpt-5.1` za oba
> modela, 2 kandidata), `status`, `status --candidate`, `list`, `download`, `apply`ter
> ponovno uvedbo in priklic zmagovalca ter ukaze za čiščenje (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ni preverjeno v živo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`in `cancel` pri tekočem opravilu
> (preklic dokončanega opravila vrne napako). Preskusi brez povezave preverjajo ukaze, zastavice in vzorčne datoteke.

## Cilji učenja

Ob koncu te lekcije boste znali:

- Pojasniti, kaj spreminja optimizator agentov (navodila, opise orodij, model) in česa
  nikoli ne spreminja (vaše kode, logike orodij in vrst parametrov).
- Pripraviti gostujočega agenta **za optimizator** z `load_config()` in mapo `.agent_configs/baseline/` .
- Napisati majhen evalvacijski nabor podatkov z merili na ravni opravil in izvesti zanko: izhodišče, nabor podatkov,
  ocenjevalnik, cilj, kandidati, stanje, uporaba ali uvedba, prenos, preklic in seznam.
- Prebrati tabelo rezultatov in se odločiti, ali je izboljšanje ocene resnično.
- Izbrati med **optimiziranjem**, **samostojnim urejanjem navodil** in **izvajanjem evalvacije iz Lekcije 3**.

---

## Predpogoji

1. [Lekcija 3](../lesson-3-agent-evals/README.md) (evalvacije) in
   [Lekcija 4](../lesson-4-agentdeployment/README.md) (ste uvedli gostujočega agenta iz izvorne kode).
2. Projekt Microsoft Foundry v regiji, kjer
   [so na voljo gostujoči agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimizacija gostujočih agentov je na voljo povsod, kjer so na voljo gostujoči agenti, razen v regiji Norway East.
3. Vloge: **Foundry User** v projektu (za uvedbo, priklic in izvajanje optimizacij). Ustvarjanje
   projekta ali uvedbe modela zahteva dodatno vlogo (Owner ali Contributor skupaj z vlogo za dodeljevanje vlog).
4. Uvedba **`gpt-5.1` deployment** v projektu. V tej lekciji jo uporabljamo za agenta, *evalvacijski model*
   (ocenjuje odgovore) in *optimizacijski model* (ustvarja kandidate). Uporabite `gpt-5.1` za vse tri.
   Preverite [razpored upokojitve modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   preden načrtujete uporabo modela.
5. Orodja: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** in razširitev
   **`azure.ai.agents` 1.3.1** razširitev (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Stroški.** En zagon z 8 opravili, 1 ocenjevalnikom in 2 kandidatoma oceni agenta na
   (1 izhodiščni konfiguraciji + 2 kandidatih) x 8 vrstic, ocenjevalnik pa oceni vsak odgovor. Formula ocene v Learn
   je navedena v [Stroški optimizatorja agentov in poraba žetonov](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Niti ocena niti številka na portalu nista omejitev porabe. Izbrišite, kar ustvarite (glejte
   [Čiščenje](#clean-up)).

> **Najprej varnost.** Med zagonom optimizator **dejansko kliče orodja vašega agenta**, z dovoljenji
> agenta. Nikoli ne optimizirajte agenta, katerega orodja zapisujejo, pošiljajo ali brišejo karkoli v
> resničnem sistemu. Orodja v tej lekciji samo berejo izmišljene podatke v pomnilniku.

---

## 1. Kaj počne optimizator (in česa ne)

Optimizatorju podate **izhodiščno konfiguracijo** (konfiguracijo, ki jo vaš agent trenutno naloži), **nabor podatkov**
(opravila s preverjanji), **ocenjevalnike** (način ocenjevanja) in **cilj**. Nato ponavlja:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Spreminja | Ne spreminja |
| --- | --- |
| **Navodila** (`instructions.md`) | Vašo kodo Python, ogrodje ali prilagodilnik gostovanja |
| **Opise orodij** in opise parametrov (`tools.json`) | Logiko orodij, vrste parametrov, privzete vrednosti in obvezna polja |
| **Veščine** (mapo `skills/` ; samo za gostujoče agente; v tej lekciji se ne uporablja) | Vaše podatke, vire znanja ali infrastrukturo |
| **Model** (samo, če mu ponudite druge uvedbe za iskanje `--target-model`) | Nabor podatkov in ocenjevalnike |

Vaš agent kliče `load_config()` ob zagonu. Ko ni aktivnega zagona, vrne izhodiščno konfiguracijo; med
zagonom storitev usmeri *isto kodo* na kandidata, zato vam za preizkus kandidata ni treba urejati kode.

### Katera vrsta agenta?

Pregled Learn pravi, da se **pozivni agenti** optimizirajo na portalu Foundry (na **zavihku Optimize**
zavihek) in **gostujoči agenti** prek Azure Developer CLI. Ta lekcija uporablja CLI, zato je cilj
majhen **gostujoči agent**. Pri pozivnih agentih ni treba spreminjati kode, portal pa pred oddajo prikaže oceno stroškov
, kar je dober razlog, da pozneje preizkusite portal za pozivnega agenta
([Hitri začetek: optimizacija pozivnega agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizirati, urediti ročno ali oceniti?

| Situacija | Uporabite |
| --- | --- |
| Še ne veste, ali je agent dober | Najprej [evalvacijo iz](../lesson-3-agent-evals/README.md) Lekcije 3. Optimiziranje brez zaupanja vredne izhodiščne ocene je zapravljanje denarja. |
| Ena jasna napaka (napačen ton, manjkajoče pravilo) | Uredite navodila sami. To je hitreje in brezplačno. |
| Veliko manjših pomanjkljivosti pri opravilih ali pa želite pošteno preizkusiti več preoblikovanj in modelov | Optimizator: vsakega kandidata preizkusi na istem naboru podatkov. |
| Pomanjkljivost je v kodi orodja, podatkih ali pridobivanju | Popravite kodo ali podatke. Optimizator spreminja samo tisto, kar prebere model. |
| Agent že dosega skoraj najvišjo oceno | Ničesar ne pridobite: Learn izboljšanja pod 0,03 označuje kot »šum«. |

---

## 2. Vzorec: namerno šibek agent za uvajanje

`onboarding-agent/` je majhen gostujoči agent za izmišljeno podjetje (Contoso). Ima tri
orodja samo za branje (za iskanje sodelavcev, učne poti in kontrolnega seznama). Njegova izhodiščna konfiguracija je šibka glede
namena, da ima optimizator kaj popraviti:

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

`main.py` je celotna integracija:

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

Ker izhodiščna navodila pravijo »deset besed ali manj«, agent ne more našteti kontrolnega seznama ali
vrniti delujoče kode, zato je popolnost glede na vsako opravilo `ground_truth` nizka. To vrzel odpravi optimizator.

### Nabor podatkov

Nabor podatkov je **JSONL**: ena naloga na vrstico z enoličnim `name`ID-jem, poljem `query`in neobveznimi merili na ravni opravila
`criteria` (vsako je `name` ter specifično in preverljivo `instruction`). Izbrani ocenjevalniki se izvedejo za vsako
opravilo; merila dodajo preverjanja za posamezno opravilo.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Med učenjem naj nabor vsebuje od 3 do 10 opravil. Vključite robne primere (neznano temo, zahtevo zunaj obsega
zahtevo), ker se pri njih pokažejo šibka navodila.

---

## 3. Praktično delo

Vse izvajajte iz `lesson-9-agent-optimizer`. Uporabite **novo, enolično ime agenta**. Agenti Foundry
so znotraj projekta enolični po imenu, zato ponovna uporaba imena ustvari novo različico tega agenta.

### 1. korak. Ustvarite projekt azd in uvedite izhodiščno različico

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

*Opaženo: izhodiščni agent odgovarja jedrnato, z največ desetimi besedami.*

> Če `init` sporoči, da niste prijavljeni, ali poskuša klonirati predlogo iz GitHuba, zaženite ga znotraj
> repozitorija git (s klonom tega tečaja) in poskusite znova; z `--debug` nam je uspelo, ko
> navaden klic ni. V našem okolju je bila to nestabilna prijava, ne dokumentirano vedenje.

### 2. korak. Zaženite optimizator

Najpreprostejša oblika neposredno poda nabor podatkov in ocenjevalnike. `builtin.task_adherence` ocenjuje
ali je agent naredil, kar je bilo zahtevano; `builtin.response_completeness` primerja vsak odgovor z
merili v vrstici `ground_truth`, kar razkrije preveč jedrnato izhodiščno konfiguracijo.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Zastavica | Pomen |
| --- | --- |
| `--dataset` | Lokalna datoteka JSONL ali registriran nabor podatkov kot `name:version`. |
| `--evaluator` | Vgrajeni ali prilagojeni ocenjevalnik. Ponovite zastavico, če želite dodati več. |
| `--eval-model` | Model, ki **ocenjuje** odgovore. |
| `--optimize-model` | Model, ki **ustvarja** kandidate (`gpt-5.1` v tem tečaju). Obvezno. |
| `--goal` | `improve_quality` (privzeto) ali `reduce_cost`. |
| `--max-candidates` | Število kandidatov, ki naj se ustvarijo. Learn: 2 traja približno 5 do 10 minut; privzeto je 5. |
| `--target-model` | Druge uvedbe za iskanje kot model za streženje. Uporabite skupaj z `--goal reduce_cost`. Model, ki je enak trenutnemu modelu agenta, se izloči. |
| `--no-wait` | Pošlje zahtevo in vrne ID operacije, namesto da bi čakal. |

> `azd` 1.40.2 z `azure.ai.agents` 1.3.1 **zavrne zastarelega agenta `eval.yaml`**. Če ga
> omenjajo starejši zapiski, ustvarite evalvacijo z `azd ai eval init` (glejte
> [Ustvarjanje evalvacijskega nabora podatkov in ocenjevalnikov](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> in podajte `--eval <name>`, ali uporabite `--config` z datoteko zahteve za optimizacijo.

### 3. korak. Spremljajte zagon

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Zagon z 2 kandidatoma in 8 opravili traja približno 8 do 16 minut. Kandidat lahko prikaže `-`
, če se iskanje ustavi, preden se zaključi preverjanje; zagon se vseeno uspešno zaključi.

### 4. korak. Preglejte kandidata

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. korak. Uporabite zmagovalca, preglejte razliko in ga znova uvedite

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapiše kandidata v `.agent_configs/<candidate-id>/` in `azd deploy` ga uvede.
`azd ai agent optimize deploy --candidate <candidate-id>` ustvari različico neposredno prek
API-ja, ne da bi spreminjal vaše datoteke. Learn priporoča `apply` in nato `deploy` za vse, kar presega hiter
preizkus, saj je spremembo takrat mogoče pregledati in je v nadzoru različic.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. korak. Primerjajte izhodiščno in optimizirano različico

Znova prikličite isto vprašanje in ga primerjajte s 1. korakom.

### 7. korak. Upravljanje zagonov

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` deluje samo, ko je opravilo v čakalni vrsti ali v teku. `download` prenese datoteko, ki jo kandidat
navede (na primer poročilo o analizi sledi); poti pridobite iz
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Branje rezultatov

Dejanski zagon pri preverjanju (8 opravil, 2 ocenjevalnika, `--max-candidates 2`približno 16 minut):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kako to brati:

- Rezultat je sestavljena vrednost od 0.0 do 1.0. Learn obravnava izboljšanja pod 0.03 kot šum. Ta izboljšava
  (+0.28) je velika, vendar temelji na **8 opravilih**, zato jo obravnavajte kot znak, ne kot dokaz.
- **Strošek na opravilo** je pomemben. Zmagovalec stane približno 2,7-krat več na opravilo kot osnovna različica.
- **Pred uvedbo preglejte razlike.** Zmagovalna navodila so se z ene vrstice povečala na približno 66 vrstic
  ter imena in odgovore, citirane iz nabora podatkov. To je **prekomerno prilagajanje testnemu naboru**.
  Uporabljenega agenta znova preizkusite na opravilih, ki jih optimizator še ni videl (v ločeni datoteki ali pri ocenjevanju v Lekciji 3
  ocenjevanje) preden ga uvedete.
- Če vsi kandidati dosežejo slabši rezultat od osnovne različice, jih ne uvedite. Tudi to je veljaven rezultat.
- Če osnovna različica že doseže 1.0, se opravilo predčasno konča (»vsi kandidati že dosegajo
  popolne rezultate«). To sta pokazala dva validacijska zagona: če osnovna različica že izpolnjuje merila ocenjevalnika
  optimizator nima česa izboljšati, zato otežite nabor podatkov ali preskočite optimizacijo.

Praktične ugotovitve iz validacije:

- `builtin.task_adherence` je sama dosegla rezultat 1.0 pri jedrnati osnovni različici, ker je agent upošteval svoja
  navodila. Dodajanje `builtin.response_completeness` skupaj z `ground_truth` za vsako vrstico je tisto, kar je
  razkrilo šibkost. Izberite ocenjevalnike, ki merijo tisto, kar želite izboljšati.
- V prenesenih rezultatih za posamezna opravila utemeljitve ocenjevalnika niso navajale ravni opravila
  `criteria`, zato se ne zanašajte samo nanje; uporabite `ground_truth` in ocenjevalnike.
- Kandidat, ki je v enem zagonu uporabljal samo orodja, je dosegel slabši rezultat kot osnovna različica. Kandidati so lahko slabši.
- `apply` zapiše `.agent_configs/<candidate>/`, `baseline_opt_<job>` mapo za varnostne kopije in nastavi
  `OPTIMIZATION_CANDIDATE_ID` pod storitvijo `env` v `azure.yaml`, tako da
  `load_config()` izbere kandidata po `azd deploy <service-name>`.
- CLI prepiše `metadata.yaml` z uporabo ključa `tool_file` (v ednini).
- `azd ai agent init` zapisal končno točko projekta v `azure.yaml`; te datoteke ne vključite v nadzor različic.

---

## Čiščenje

Zagoni optimizatorja v vašem projektu pustijo vire. Ko končate, jih izbrišite:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Zaženite ga iz mape projekta azd. `<service-name>` je ključ pod `services:` v `azure.yaml`,
ki se lahko razlikuje od končne točke uvedenega agenta `name:`. azd zavrne ime agenta, ki ni hkrati tudi ime
storitve. Ohranite `--force` ko je bil agent že priklican: brez tega se lahko storitev odzove z
HTTP 409, ker seje preprečujejo brisanje.

Ustvari se še kaj več kot samo agent. Vsako opravilo registrira tudi eno **evalvacijo**
(`agent_optimization_eval_...`), en `opt-inline-...` **nabor podatkov**, in en `eval-data-<timestamp>`
nabor podatkov za vsak zagon evalvacije. Pri validaciji za to lekcijo so tri opravila ustvarila 3 evalvacije in
43 naborov podatkov (40 zagonov evalvacije)Ukazi za evalvacijo izvirajo iz `azure.ai.evaluations`
razširitve, ukazi za nabore podatkov pa iz ločene `azure.ai.dataset` razširitve. Obe sta
**Beta**, in `microsoft.foundry` paket ne vključuje nobene. Namestite ju, nato izbrišite
preostale datoteke iz mape projekta azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Če izbrišete evalvacijo, se izbrišejo njeni zagoni, ne pa tudi nabori podatkov, zato izbrišite oboje. Predpona `eval-data-`
se uporablja tudi za nabore podatkov, ki jih ustvarijo drugi `azd ai eval` poteki dela, na primer v
[Lekcija 13](../lesson-13-agent-cicd/README.md), zato odprite nabor podatkov in preverite njegove vrstice ter čas nastanka
preden ga izbrišete po predponi. V različici 1.3.1 ni `optimize delete` ukaza
`optimize list` , zato opravila ostanejo v zgodovini.

---

## Odpravljanje težav

| Simptom | Verjeten vzrok | Rešitev |
| --- | --- | --- |
| `optimize` vrne HTTP 400 | Naročnina ni dovoljena za predogled | Za dostop se obrnite na Microsoftovega predstavnika (Learn). |
| `legacy optimization/eval configuration is not supported` | Podedovani agent `eval.yaml` ali `--config` datoteka z vrhnjim `agent` ključem | Uporabite zastavice, `--eval`ali trenutno datoteko z zahtevo za optimizacijo. |
| `a dataset is required` / `at least one evaluator is required` | Manjka `--dataset` ali `--evaluator` | Podajte oboje. |
| `optimization_model ... required` | Ni `--optimize-model` | Podajte uvedeni `gpt-5.1` model. |
| Ob zagonu ni mogoče najti konfiguracije | `.agent_configs/baseline` ni uveden | Mapo hranite poleg `main.py` in zunaj `.agentignore`. |
| Opravilo je obtičalo | Težava s storitvijo | `azd ai agent optimize cancel <operation-id>` in poskusite znova. |
| HTTP 429 | Skupna kvota modela | Počakajte in poskusite znova; uporabite manj vrstic in kandidatov. |

---

## Viri

- [Kaj je optimizator agentov?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pripravite agenta za optimizacijo](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizirajte navodila, spretnosti, orodja in modele agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Ustvarite nabor podatkov za ocenjevanje in ocenjevalnike](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Stroški optimizatorja agentov in poraba žetonov](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hitri začetek: optimizirajte gostovanega agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Naslednji koraki

- Nazaj na [Lekcija 3: Ocenjevanje agentov](../lesson-3-agent-evals/README.md) za izdelavo boljših ocenjevalnikov.
- Naprej na [Lekcija 12: Nadzorovanje produkcije](../lesson-12-production-monitoring/README.md) za spremljanje optimiziranega agenta v produkciji.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->