# Lekcija 9: Optimizirajte svojega agenta z optimizatorjem agentov (predogled)

V [lekciji 3](../lesson-3-agent-evals/README.md) ste izmerili agenta. Zdaj naj ga Microsoft
Foundry **izboljša namesto vas**. Optimizator **agentov** zažene vašega agenta z majhnim naborom testov,
oceni odgovore, predlaga boljše konfiguracije, oceni tudi te in vam pove, katera je zmagala.
Preglejte zmagovalno konfiguracijo, jo uporabite in znova uvedite agenta.

> **Predogled.** Optimizator agentov in ukaz `azd ai agent optimize` sta v **predogledu**
> (Microsoft Learn je preveril 10. decembra 2026). To pomeni, da se lahko ukazi, zastavice in izhodni podatki za vas
> med izdajami spremenijo; veljajo
> [Dodatni pogoji uporabe za predoglede Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> in vaša naročnina mora biti morda na seznamu dovoljenih naročnin (Learn navaja napako HTTP 400 za
> `optimize` z besedilom »subscription not on allow list«). Pripnite različice orodij in znova preberite
> `azd ai agent optimize --help` preden se zanesete na zastavico. Vsak zagon **kliče vaše modele in vašega
> agenta,**, zato nastanejo stroški.

> **Kaj je preverjeno v tem repozitoriju.** V živo preizkušeno 10. decembra 2026 z različicama `azd` 1.40.2 in
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (neposrednimi zastavicami, `gpt-5.1` za oba
> modela, 2 kandidatoma), `status`, `status --candidate`, `list`, `download`, `apply`,
> ponovno uvedbo in klic zmagovalca ter ukaze za čiščenje (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ni bilo preverjeno v živo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, niti `cancel` pri delujočem opravilu
> (preklic končanega opravila vrne napako). Preskusi brez povezave preverjajo ukaze, zastavice in vzorčne datoteke.

## Učni cilji

Ob koncu te lekcije boste znali:

- Pojasniti, kaj spreminja optimizator agentov (navodila, opise orodij, model) in česa
  nikoli ne spreminja (vašo kodo, logiko orodij, vrste parametrov).
- Pripraviti gostujočega agenta, da bo **pripravljen za optimizator** z `load_config()` in mapo `.agent_configs/baseline/` .
- Napisati majhen nabor podatkov za vrednotenje z merili na ravni opravil ter izvesti zanko: izhodišče, nabor podatkov,
  vrednotenje, cilj, kandidati, stanje, uporaba ali uvedba, prenos, preklic in seznam.
- Prebrati tabelo rezultatov in presoditi, ali je izboljšanje ocene resnično.
- Izbrati med **optimizacijo,**, **ročnim urejanjem navodil** in **vrednotenjem iz lekcije 3**.

---

## Predpogoji

1. [Lekcija 3](../lesson-3-agent-evals/README.md) (vrednotenja) in
   [Lekcija 4](../lesson-4-agentdeployment/README.md) (uvedli ste gostujočega agenta iz izvorne kode).
2. Projekt Microsoft Foundry v regiji, kjer so na voljo
   [gostujoči agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimizacija gostujočih agentov je na voljo povsod, kjer so na voljo gostujoči agenti, razen v regiji Norway East.
3. Vloge: **Foundry User** v projektu (za uvajanje, klicanje in izvajanje optimizacij). Ustvarjanje
   projekta ali uvedbe modela zahteva dodatno vlogo (Owner ali Contributor skupaj z vlogo za dodeljevanje vlog).
4. Uvedba **`gpt-5.1` modela** v projektu. V tej lekciji se uporablja za agenta, *model za vrednotenje*
   (ocenjuje odgovore,) model za *optimizacijo* (pa ustvarja kandidate). Za vse tri uporabite `gpt-5.1` .
   Pred načrtovanjem uporabe modela preverite [urnik umika modelov](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Orodja: Azure CLI, (`az login`), **Azure Developer CLI (`azd`) 1.40.2** in razširitev
   **`azure.ai.agents` 1.3.1** razširitev (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Stroški.** En zagon z 8 opravili, 1 ocenjevalnikom in 2 kandidatoma ovrednoti agenta na
   (1 izhodiščnem kandidatu + 2 kandidatih) x 8 vrstic, ocenjevalnik pa oceni vsak odgovor. Formula za oceno v Learn
   je navedena v razdelku [Stroški in poraba žetonov optimizatorja agentov](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Niti ocena niti številka na portalu nista omejitev porabe. Izbrišite ustvarjene vire (glejte
   [Čiščenje](#clean-up)).

> **Najprej varnost.** Med zagonom optimizator **zares kliče orodja vašega agenta,**, in sicer z
> dovoljenji agenta. Nikoli ne optimizirajte agenta, katerega orodja zapisujejo, pošiljajo ali brišejo podatke v
> resničnem sistemu. Orodja v tej lekciji berejo samo izmišljene podatke v pomnilniku.

---

## 1. Kaj optimizator počne (in česa ne počne)

Optimizatorju podate **izhodiščno konfiguracijo,** (ki jo vaš agent trenutno naloži,), **nabor podatkov**
(z opravili in preverjanji,), **ocenjevalnike** (ter način ocenjevanja) in **cilj**. Nato izvede zanko:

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
| **Navodila** (`instructions.md`) | Vaše kode Python, ogrodja ali prilagodilnika gostovanja |
| **Opise orodij** in opise parametrov (`tools.json`) | Logike orodij, vrst parametrov, privzetih vrednosti in obveznih polj |
| **Veščine** (mapo `skills/` , samo za gostujoče agente; v tej lekciji se ne uporablja) | Vaših podatkov, virov znanja ali infrastrukture |
| **Model** (samo če mu ponudite druge uvedbe za iskanje `--target-model`) | Nabor podatkov in ocenjevalnikov |

Vaš agent pokliče `load_config()` ob zagonu. Ko ni aktivnega zagona, vrne izhodiščno konfiguracijo; med
zagonom storitev usmeri *isto kodo* na kandidata, zato vam za preizkus kandidata nikoli ni treba urejati kode.

### Katero vrsto agenta izbrati?

Pregled Learn navaja, da se **agenti s pozivi** optimizirajo na portalu Foundry (na zavihku **Optimize**
zavihku) ter **gostujoči agenti** z Azure Developer CLI. V tej lekciji uporabljamo CLI, zato je cilj
majhen **gostujoči agent**. Pri agentih s pozivi ni treba spreminjati kode, portal pa pred oddajo prikaže oceno stroškov
zato je pozneje dobro preizkusiti portal za agenta s pozivi
([Hitri začetek: optimizacija agenta s pozivi](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizirati, ročno urediti ali ovrednotiti?

| Situacija | Uporabite |
| --- | --- |
| Še ne veste, ali je agent dober | Najprej izvedite [vrednotenje iz lekcije 3](../lesson-3-agent-evals/README.md) . Optimizacija brez zanesljivega izhodišča je potrata denarja. |
| Ena jasna napaka (napačen ton, manjkajoče pravilo) | Navodila uredite sami. To je hitreje in brezplačno. |
| Veliko manjših pomanjkljivosti pri različnih opravilih ali želja po poštenem preizkusu več preoblikovanj in modelov | Optimizator: vsakega kandidata preizkusi na istem naboru podatkov. |
| Pomanjkljivost je v kodi orodja, podatkih ali pridobivanju podatkov | Popravite kodo ali podatke. Optimizator spreminja samo to, kar prebere model. |
| Agent že dosega skoraj najvišjo oceno | Ni kaj izboljšati: Learn šteje izboljšanja pod 0,03 za »šum«. |

---

## 2. Vzorec: namerno šibek agent za uvajanje

`onboarding-agent/` je majhen gostujoči agent za izmišljeno podjetje (Contoso). Ima tri
orodja samo za branje (za iskanje sodelavcev, učne poti in kontrolnega seznama). Njegovo izhodišče je namenoma šibko,
da ima optimizator kaj popraviti:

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

Ker izhodiščna navodila pravijo »deset besed ali manj«, agent ne more izpisati kontrolnega seznama ali
vrniti delujoče kode, zato je popolnost glede na merila posameznega opravila `ground_truth` nizka. To je vrzel, ki jo optimizator odpravi.

### Nabor podatkov

Nabor podatkov je datoteka **JSONL**: z enim opravilom v vsaki vrstici in enoličnim `name`, `query`ter neobveznimi merili na ravni opravila
`criteria` (pri čemer je vsako merilo `name` dodano specifično in preverljivo `instruction`). Izbrani ocenjevalniki se izvedejo za vsako
opravilo; merila pa dodajo preverjanja za posamezna opravila.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Med učenjem se omejite na 3 do 10 opravil. Vključite robne primere, (na primer neznano temo ali zahtevo zunaj obsega
zahtevo), saj šibka navodila odpovejo prav v takih primerih.

---

## 3. Praktična vaja

Vse zaženite iz `lesson-9-agent-optimizer`. Uporabite **novo, enolično ime agenta**. agenti Foundry
so znotraj projekta enolični po imenu, zato ponovna uporaba imena ustvari novo različico tega agenta.

### 1. korak: ustvarite projekt azd in uvedite izhodiščnega agenta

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

> Če `init` sporoči, da niste prijavljeni, ali poskuša klonirati predlogo iz GitHuba, ga zaženite znotraj
> repozitorija Git (s klonom tega tečaja) in poskusite znova; z `--debug` nam je uspelo
> medtem ko preprost klic ni deloval. V našem okolju je šlo za nestanovitno prijavo, ne pa za dokumentirano vedenje.

### 2. korak: zaženite optimizator

Najpreprostejša oblika neposredno posreduje nabor podatkov in ocenjevalnike. `builtin.task_adherence` ocenjuje
ali je agent naredil, kar se je od njega zahtevalo; `builtin.response_completeness` primerja vsak odgovor z
merili v vrstici `ground_truth`, kar razkrije, da je izhodiščni agent preveč jedrnat.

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
| `--dataset` | Lokalna datoteka JSONL ali registriran nabor podatkov, kot je `name:version`. |
| `--evaluator` | Vgrajen ali prilagojen ocenjevalnik. Zastavico ponovite, da dodate več ocenjevalnikov. |
| `--eval-model` | Model, ki **ocenjuje** odgovore. |
| `--optimize-model` | Model, ki **ustvarja** kandidate (`gpt-5.1` v tem tečaju). Obvezno. |
| `--goal` | `improve_quality` (privzeta vrednost) ali `reduce_cost`. |
| `--max-candidates` | Število kandidatov za ustvarjanje. Learn: 2 kandidata trajata približno 5 do 10 minut; privzeta vrednost je 5. |
| `--target-model` | Druge uvedbe za iskanje kot modela za streženje. Uporabite skupaj z `--goal reduce_cost`. Model, ki je enak trenutnemu modelu agenta, se izloči. |
| `--no-wait` | Odda zahtevo in vrne ID operacije, namesto da bi čakal. |

> `azd` V različici 1.40.2 `azure.ai.agents` 1.3.1 **zavrne zastarelega agenta `eval.yaml`**. Če vaše
> starejše opombe omenjajo to možnost, ustvarite vrednotenje z ukazom `azd ai eval init` (glejte
> [Ustvarjanje nabora podatkov in ocenjevalnikov za vrednotenje](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ter posredujte `--eval <name>`, ali uporabite `--config` z datoteko zahteve za optimizacijo.

### 3. korak: spremljajte zagon

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Zagon z 2 kandidatoma in 8 opravili traja približno 8 do 16 minut. Kandidat lahko prikaže `-`
če se iskanje ustavi, preden je dokončano preverjanje; zagon je kljub temu uspešen.

### 4. korak: preglejte kandidata

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. korak: uveljavite zmagovalca, preglejte razlike in znova uvedite agenta

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapiše kandidata v `.agent_configs/<candidate-id>/` in ga `azd deploy` uvede.
`azd ai agent optimize deploy --candidate <candidate-id>` ustvari različico neposredno prek API-ja, ne da bi spreminjal vaše datoteke. Learn priporoča
in nato `apply` za `deploy` vse, kar presega hiter
preizkus, saj je spremembo mogoče pregledati in je shranjena v nadzoru različic.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. korak: primerjajte izhodiščnega in optimiziranega agenta

Znova pošljite isto vprašanje in primerjajte odgovor z odgovorom iz 1. koraka.

### 7. korak: upravljajte zagone

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` deluje samo, dokler je opravilo v čakalni vrsti ali v teku. `download` prenese datoteko, ki jo kandidat
navede (na primer poročilo analize sledi); poti pridobite z ukazom
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Branje rezultatov

Dejanski zagon iz preverjanja (8 opravil, 2 ocenjevalnika, `--max-candidates 2`, približno 16 minut):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kako jih brati:

- Rezultat je sestavljena vrednost od 0,0 do 1,0. Learn obravnava povečanja pod 0,03 kot šum. Ta porast
  (+0.28) je velik, vendar se nanaša na **8 opravil**, zato ga obravnavajte kot signal, ne kot dokaz.
- **Strošek na opravilo** je pomemben. Zmagovalna možnost stane približno 2,7-krat več na opravilo kot izhodišče.
- **Pred uvedbo preglejte razlike.** Zmagovalna navodila so se z ene vrstice povečala na približno 66
  ter vključujejo imena in odgovore, citirane iz nabora podatkov. To je **preprileganje vašemu testnemu naboru**.
  Uporabljenega agenta znova preizkusite z opravili, ki jih optimizator še ni videl (z zadržano datoteko ali vrednotenjem iz lekcije 3
  vrednotenjem) preden ga uvedete.
- Če vsak kandidat doseže slabši rezultat od izhodišča, ga ne uvedite. Tudi to je veljaven rezultat.
- Če izhodišče že dosega 1,0, se opravilo predčasno konča (»vsi kandidati že dosegajo
  popolne rezultate«). To sta pokazali dve validaciji: če izhodišče že izpolnjuje zahteve ocenjevalnika
  optimizator nima ničesar za izboljšati, zato otežite nabor podatkov ali preskočite optimizacijo.

Praktične ugotovitve iz validacije:

- `builtin.task_adherence` je samo po sebi doseglo 1,0 pri zgoščenem izhodišču, ker je agent upošteval svoje
  navodilo. Dodajanje `builtin.response_completeness` in `ground_truth` za vsako vrstico je
  razkrilo šibko točko. Izberite ocenjevalnike, ki merijo tisto, kar želite izboljšati.
- V prenesenih rezultatih za posamezna opravila razlogi ocenjevalnika niso navajali
  `criteria`, zato se ne zanašajte samo nanje; uporabite `ground_truth` in ocenjevalnike.
- Kandidat, ki je uporabljal samo orodja, je v enem zagonu dosegel slabši rezultat od izhodišča. Kandidati so lahko slabši.
- `apply` zapiše `.agent_configs/<candidate>/`, ustvari mapo z varnostno kopijo in nastavi `baseline_opt_<job>` pod storitvijo
  `OPTIMIZATION_CANDIDATE_ID` v `env` , na podlagi česar `azure.yaml`izbere kandidata po
  `load_config()` . `azd deploy <service-name>`.
- CLI prepiše `metadata.yaml` z uporabo ključa `tool_file` (v ednini).
- `azd ai agent init` je zapisal končno točko vašega projekta v `azure.yaml`; to datoteko izpustite iz sistema za nadzor različic.

---

## Čiščenje

Zagoni optimizatorja v vašem projektu pustijo vire. Ko končate, jih izbrišite:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Ukaz zaženite iz mape projekta azd. `<service-name>` je ključ pod `services:` v `azure.yaml`,
, ki se lahko razlikuje od uvedenega agenta `name:`. azd zavrne ime agenta, ki ni hkrati tudi ime
storitve. Ohranite `--force` po klicu agenta: brez tega lahko storitev odgovori z
HTTP 409, ker seje preprečujejo brisanje.

Ustvari se tudi več kot le agent. Vsako opravilo registrira tudi **vrednotenje**
(`agent_optimization_eval_...`), en `opt-inline-...` **nabor podatkov**, in en `eval-data-<timestamp>`
nabor podatkov za vsak zagon vrednotenja. V validaciji za to lekcijo so tri opravila ustvarila 3 vrednotenja in
43 naborov podatkov (40 zagonov vrednotenja). Ukazi za vrednotenje so na voljo v razširitvi `azure.ai.evaluations`
, ukazi za nabore podatkov pa v ločeni razširitvi `azure.ai.dataset` . Obe razširitvi sta
**beta**, , paket pa `microsoft.foundry` ne vključuje ne ene ne druge. Namestite ju, nato pa izbrišite
preostale vire iz mape projekta azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Z brisanjem vrednotenja se odstranijo njegovi zagoni, ne pa tudi nabori podatkov, zato izbrišite oboje. Predpona `eval-data-`
se uporablja tudi za nabore podatkov, ki jih ustvarijo drugi `azd ai eval` poteki dela, na primer v
[lekciji 13](../lesson-13-agent-cicd/README.md), zato pred brisanjem po predponi odprite nabor podatkov in preverite njegove vrstice ter čas
Ukaza `optimize delete` v različici 1.3.1 ni, zato opravila ostanejo v
`optimize list` zgodovini.

---

## Odpravljanje težav

| Simptom | Verjeten vzrok | Rešitev |
| --- | --- | --- |
| `optimize` vrne HTTP 400 | Naročnina ni dovoljena za predogledno različico | Za dostop se obrnite na Microsoftovega predstavnika (Learn). |
| `legacy optimization/eval configuration is not supported` | Zastareli agent `eval.yaml` ali `--config` datoteka z vrhnjim ključem `agent` ključa | Uporabite zastavice, `--eval`ali aktualno datoteko z zahtevo za optimizacijo. |
| `a dataset is required` / `at least one evaluator is required` | Manjka `--dataset` ali `--evaluator` | Podajte oboje. |
| `optimization_model ... required` | Ni `--optimize-model` | Podajte uvedeni `gpt-5.1` model. |
| Ob zagonu ni mogoče najti konfiguracije | `.agent_configs/baseline` ni uveden | Mapo hranite poleg `main.py` in zunaj `.agentignore`. |
| Opravilo je obstalo | Težava s storitvijo | `azd ai agent optimize cancel <operation-id>` in poskusite znova. |
| HTTP 429 | Skupna kvota modela | Počakajte in poskusite znova; uporabite manj vrstic in kandidatov. |

---

## Viri

- [Kaj je optimizator agentov?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pripravite agenta za optimizacijo](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizirajte navodila, veščine, orodja in modele agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Ustvarite nabor podatkov za vrednotenje in ocenjevalnike](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Stroški optimizatorja agentov in poraba žetonov](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Hitri začetek: optimizirajte gostovanega agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Naslednji koraki

- Nazaj na [Lekcija 3: Vrednotenja agentov](../lesson-3-agent-evals/README.md) za pripravo boljših ocenjevalnikov.
- Nadaljujte na [Lekcija 12: Nadzorovanje v produkciji](../lesson-12-production-monitoring/README.md) za spremljanje optimiziranega agenta v produkciji.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->