# Lekcija 9: Optimizirajte agenta pomoću alata Agent Optimizer (pretpregled)

U [Lekciji 3](../lesson-3-agent-evals/README.md) izmjerili ste agenta. Sada dopuštate Microsoftu da ga
Foundry **poboljša umjesto vas**. Alat **agent optimizer** pokreće vašeg agenta na malom skupu za testiranje,
ocjenjuje odgovore, predlaže bolje konfiguracije, ocjenjuje i njih te vam govori koja je najbolja.
Pregledate najbolju konfiguraciju, primijenite je i ponovno implementirate.

> **Pretpregled.** Alat agent optimizer i naredba `azd ai agent optimize` u su **pretpregledu**
> (Microsoft Learn provjeren je 10. prosinca 2026.)Za vas to znači da se naredbe, zastavice i izlaz mogu
> mijenjati između izdanja, da se primjenjuju
> [Dodatni uvjeti korištenja za pretpreglede usluge Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> te da je možda potrebno omogućiti vašu pretplatu (Learn navodi pogrešku HTTP 400 za
> `optimize` kao „pretplata nije na popisu dopuštenih”). Zaključajte verzije svojih alata i ponovno pročitajte
> `azd ai agent optimize --help` prije nego što se oslonite na zastavicu. Svako pokretanje **poziva vaše modele i vašeg
> agenta**, pa se naplaćuje.

> **Što je provjereno u ovom repozitoriju.** Pokretanje uživo 10. prosinca 2026. s verzijama `azd` 1.40.2 i
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (izravne zastavice, `gpt-5.1` za oba
> modela, 2 kandidata), `status`, `status --candidate`, `list`, `download`, `apply`,
> ponovna implementacija, pozivanje pobjednika i naredbe za čišćenje (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nije provjereno uživo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, kao ni `cancel` na pokrenutom zadatku
> (otkazivanje dovršenog zadatka vraća pogrešku). Testovi izvan mreže provjeravaju naredbe, zastavice i ogledne datoteke.

## Ciljevi učenja

Do kraja ove lekcije moći ćete:

- Objasniti što mijenja agent optimizer (upute, opise alata, model) i što
  nikada ne mijenja (vaš kod, logiku alata, vrste parametara).
- Pripremiti hostiranog agenta za **agent optimizer** pomoću `load_config()` i mape `.agent_configs/baseline/` .
- Napisati mali skup podataka za evaluaciju s kriterijima na razini zadatka i pokrenuti ciklus: osnovna konfiguracija, skup podataka,
  evaluatori, cilj, kandidati, status, primjena ili implementacija, preuzimanje, otkazivanje i popis.
- Pročitati tablicu rezultata i odlučiti je li porast rezultata stvaran.
- Odabrati između **optimizacije**, **ručne izmjene uputa** i **evaluacije iz Lekcije 3**.

---

## Preduvjeti

1. [Lekcija 3](../lesson-3-agent-evals/README.md) (evaluacijama) i
   [Lekcija 4](../lesson-4-agentdeployment/README.md) (implementirali ste hostiranog agenta iz izvornog koda).
2. Projekt Microsoft Foundry u regiji u kojoj su dostupni
   [hostirani agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimizacija hostiranih agenata dostupna je svugdje gdje su dostupni hostirani agenti, osim u regiji Norway East.
3. Uloge: **Foundry User** u projektu (za implementaciju, pozivanje i pokretanje optimizacija). Za stvaranje
   projekta ili implementacije modela potrebna je viša uloga: (Owner ili Contributor uz ulogu za dodjelu uloga).
4. Implementacija **`gpt-5.1` modela** u projektu. U ovoj se lekciji koristi za agenta, *evaluacijski model*
   (ocjenjuje odgovore) i *model za optimizaciju* (generira kandidate). Koristite `gpt-5.1` za sva tri.
   Prije planiranja korištenja modela provjerite [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Alati: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** i proširenje
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Trošak.** Jednim pokretanjem s 8 zadataka, 1 evaluatorom i 2 kandidata agent se evaluira na
   (1 osnovnoj konfiguraciji + 2 kandidata) × 8 redaka, a evaluator ocjenjuje svaki odgovor. Learnova formula za procjenu
   nalazi se u dokumentu [Troškovi i upotreba tokena alata Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ni procjena ni prikaz na portalu ne ograničavaju potrošnju. Izbrišite resurse koje stvorite; (pogledajte
   [Čišćenje](#clean-up)).

> **Sigurnost na prvom mjestu.** Tijekom pokretanja optimizer **stvarno poziva alate vašeg agenta**, s
> dozvolama agenta. Nikada nemojte optimizirati agenta čiji alati zapisuju, šalju ili brišu podatke u
> stvarnom sustavu. Alati u ovoj lekciji samo čitaju izmišljene podatke pohranjene u memoriji.

---

## 1. Što optimizer radi (i što ne radi)

Optimizeru dajete **osnovnu konfiguraciju** (konfiguraciju koju vaš agent trenutačno učitava), **skup podataka**
(sa zadacima i provjerama), **evaluatore** (za ocjenjivanje) i **cilj**. . Zatim ponavlja sljedeće korake:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Mijenja | Ne mijenja |
| --- | --- |
| **Upute** (`instructions.md`) | Vaš Python kod, okvir ni prilagodnik za hosting |
| **Opise alata** i opise parametara (`tools.json`) | Logiku alata, vrste parametara, zadane vrijednosti ni obavezna polja |
| **Vještine** (mapu `skills/` , samo za hostirane agente; ne koristi se u ovoj lekciji) | Vaše podatke, izvore znanja ni infrastrukturu |
| **Model** (samo ako mu navedete druge implementacije koje će pretraživati `--target-model`) | Skup podataka ni evaluatore |

Vaš agent poziva `load_config()` pri pokretanju. Ako nema aktivnog pokretanja, vraća se osnovna konfiguracija; tijekom
pokretanja usluga usmjerava *isti kod* na kandidata, pa ne morate uređivati kod da biste ga isprobali.

### Koja vrsta agenta?

U pregledu na Learnu piše da se **agenti promptova** optimiziraju putem portala Foundry, na (kartici **Optimize**
,) a **hostirani agenti** putem Azure Developer CLI-ja. Ova se lekcija koristi CLI-jem, pa je cilj
mali **hostirani agent**. Za agente promptova nije potrebno mijenjati kod, a portal prije slanja prikazuje procjenu troškova
, što je dobar razlog da kasnije isprobate portal za agenta prompta
([Brzi početak: optimizacija agenta prompta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizirati, ručno uređivati ili evaluirati?

| Situacija | Koristite |
| --- | --- |
| Još ne znate je li agent dobar | Najprije provedite [evaluaciju iz Lekcije 3](../lesson-3-agent-evals/README.md) . Optimizacija bez pouzdane osnovne konfiguracije rasipa novac. |
| Jedna jasna pogreška (neodgovarajući ton, nedostajuće pravilo) | Sami uredite upute. To je brže i besplatno. |
| Mnogo manjih nedostataka u raznim zadacima ili želite pravedno isprobati nekoliko preinaka i modela | Optimizer: testira svakog kandidata na istom skupu podataka. |
| Nedostatak je u kodu alata, podacima ili dohvaćanju | Ispravite kod ili podatke. Optimizer mijenja samo ono što model čita. |
| Agent već postiže rezultat blizu maksimuma | Nema poboljšanja: Learn smatra da su dobici manji od 0,03 „šum”. |

---

## 2. Primjer: namjerno slab agent za uvođenje u posao

`onboarding-agent/` mali je hostirani agent za izmišljenu tvrtku (Contoso). Ima tri
alata samo za čitanje (za pronalaženje kolega, obrazovnog programa i kontrolnog popisa). Njegova je osnovna konfiguracija slaba u pogledu
svrhe, pa optimizer ima što popraviti:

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

`main.py` cijela je integracija:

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

Budući da osnovne upute kažu „najviše deset riječi”, agent ne može ispisati kontrolni popis ni
vratiti funkcionalan kod, pa je potpunost u odnosu na svaki zadatak `ground_truth` niska. Tu razliku optimizer uklanja.

### Skup podataka

Skup podataka je **JSONL**: s jednim zadatkom po retku i jedinstvenim `name`, `query`, te neobaveznim kriterijima na razini zadatka
`criteria` (od kojih je svaki `name` uz specifičan kriterij koji se može provjeriti `instruction`). Odabrani evaluatori pokreću se za svaki
zadatak; kriteriji dodaju provjere za pojedinačne zadatke.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Dok učite, ograničite skup na 3 do 10 zadataka. Uključite rubne slučajeve (nepoznatu temu, zahtjev izvan opsega
zahtjev), jer upravo tu slabe upute zakažu.

---

## 3. Praktični rad

Sve pokrenite iz `lesson-9-agent-optimizer`. Upotrijebite **novi, jedinstveni naziv agenta**. Agenti Foundryja
jedinstveni su po nazivu unutar projekta, pa će se ponovnom upotrebom naziva stvoriti nova verzija tog agenta.

### 1. korak. Stvorite projekt azd i implementirajte osnovnu konfiguraciju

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

*Zapaženo: osnovna konfiguracija daje sažete odgovore od najviše deset riječi.*

> Ako `init` prikaže poruku da niste prijavljeni ili pokuša klonirati predložak s GitHuba, pokrenite ga unutar
> git-repozitorija (koji ste klonirali za ovaj tečaj) i pokušajte ponovno; uz `--debug` nama je to uspjelo, dok
> običan poziv nije. U našem je okruženju prijava povremeno zakazala; to nije dokumentirano ponašanje.

### 2. korak. Pokrenite optimizer

Najjednostavniji oblik izravno prima skup podataka i evaluatore. `builtin.task_adherence` ocjenjuje
je li agent izvršio traženo; `builtin.response_completeness` uspoređuje svaki odgovor s
retka `ground_truth`, čime se otkriva da je osnovna konfiguracija previše sažeta.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Zastavica | Značenje |
| --- | --- |
| `--dataset` | Lokalna JSONL datoteka ili registrirani skup podataka, naveden kao `name:version`. |
| `--evaluator` | Ugrađeni ili prilagođeni evaluator. Ponovite zastavicu da biste dodali još evaluatora. |
| `--eval-model` | Model koji **ocjenjuje** odgovore. |
| `--optimize-model` | Model koji **generira** kandidate (`gpt-5.1` u ovom tečaju). Obavezno. |
| `--goal` | `improve_quality` (zadano) ili `reduce_cost`. |
| `--max-candidates` | Broj kandidata koje treba generirati. Prema Learnu, 2 kandidata traju otprilike 5 do 10 minuta; zadana je vrijednost 5. |
| `--target-model` | Druge implementacije koje će se pretraživati kao poslužiteljski model. Upotrijebite uz `--goal reduce_cost`. Odbacuje se model jednak trenutačnom modelu agenta. |
| `--no-wait` | Šalje zahtjev i vraća ID operacije umjesto čekanja. |

> `azd` U verziji 1.40.2, `azure.ai.agents` 1.3.1 **odbacuje zastarjelog agenta `eval.yaml`**. Ako vaše
> starije bilješke spominju tu mogućnost, stvorite evaluaciju pomoću `azd ai eval init` (; pogledajte
> [Stvaranje skupa podataka za evaluaciju i evaluatora](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> te proslijedite `--eval <name>`, ili upotrijebite `--config` uz datoteku zahtjeva za optimizaciju.

### 3. korak. Pratite pokretanje

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Pokretanje za 2 kandidata i 8 zadataka traje otprilike 8 do 16 minuta. Kandidat može prikazati stanje `-`
ako se pretraživanje zaustavi prije dovršetka provjere valjanosti; pokretanje će svejedno uspjeti.

### 4. korak. Pregledajte kandidata

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. korak. Primijenite najbolju konfiguraciju, pregledajte razlike i ponovno implementirajte

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapisuje kandidata u `.agent_configs/<candidate-id>/` i `azd deploy` isporučuje ga.
`azd ai agent optimize deploy --candidate <candidate-id>` stvara verziju izravno putem
API-ja, bez izmjene vaših datoteka. Learn preporučuje `apply` pa zatim `deploy` za sve što nadilazi brzi
test, jer se tako promjena može pregledati i nalazi se u kontroli izvornog koda.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. korak. Usporedite osnovnu i optimiziranu konfiguraciju

Ponovno pozovite istim pitanjem i usporedite rezultat s 1. korakom.

### 7. korak. Upravljajte pokretanjima

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` radi samo dok je zadatak na čekanju ili u tijeku. `download` dohvaća datoteku koju kandidat
navodi (na primjer izvješće o analizi praćenja); putanje dohvatite iz
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Pregled rezultata

Stvarno pokretanje iz provjere valjanosti: (8 zadataka, 2 evaluatora, `--max-candidates 2`, otprilike 16 minuta):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kako čitati rezultate:

- Rezultat je kompozitna vrijednost od 0,0 do 1,0. Learn smatra povećanja manja od 0,03 šumom. Ovo povećanje
  (+0.28) je veliko, ali temelji se na **8 zadataka**, stoga ga smatrajte signalom, a ne dokazom.
- **Trošak po zadatku** je važan. Pobjednik košta oko 2,7 puta više po zadatku od osnovne vrijednosti.
- **Pregledajte razliku prije implementacije.** Upute pobjednika narasle su s jednog retka na oko 66
  i citirane nazive i odgovore preuzete iz skupa podataka. To je **pretjerano prilagođavanje testnom skupu**.
  Ponovno testirajte implementiranog agenta na zadacima koje optimizator nije vidio (izdvojenoj datoteci ili evaluaciji iz Lekcije 3
  evaluaciji) prije nego što ga pustite u rad.
- Ako svaki kandidat ima niži rezultat od osnovne vrijednosti, nemojte ga implementirati. To je valjan rezultat.
- Kada osnovna vrijednost već ima rezultat 1,0, posao se rano zaustavlja („svi kandidati već postižu
  savršene rezultate”). Dva pokretanja validacije to su pokazala: osnovna vrijednost koja već zadovoljava ocjenjivač
  ne ostavlja optimizatoru ništa za poboljšati, stoga otežajte skup podataka ili preskočite optimizaciju.

Praktični nalazi iz validacije:

- `builtin.task_adherence` samo po sebi postiglo je rezultat 1,0 za sažetu osnovnu vrijednost jer je agent slijedio svoju
  vlastitu uputu. Dodavanje `builtin.response_completeness` uz `ground_truth` po retku ono je što je
  otkrilo slabost. Odaberite evaluatore koji mjere ono što želite poboljšati.
- U preuzetim rezultatima po zadatku obrazloženja ocjenjivača nisu navodila zadatak
  `criteria`, stoga se nemojte oslanjati samo na njih; upotrijebite `ground_truth` i evaluatore.
- Kandidat koji je koristio samo alate u jednom je pokretanju imao niži rezultat od osnovne vrijednosti. Kandidati mogu biti lošiji.
- `apply` zapisuje `.agent_configs/<candidate>/`, mapu `baseline_opt_<job>` mapu sigurnosne kopije i postavlja
  `OPTIMIZATION_CANDIDATE_ID` ispod usluge `env` u `azure.yaml`, čime
  `load_config()` odabire kandidata nakon `azd deploy <service-name>`.
- CLI ponovno zapisuje `metadata.yaml` pomoću ključa `tool_file` (jednina).
- `azd ai agent init` zapisao je krajnju točku vašeg projekta u `azure.yaml`; nemojte tu datoteku staviti pod kontrolu izvornog koda.

---

## Čišćenje

Pokretanja optimizatora ostavljaju resurse u vašem projektu. Izbrišite ih kada završite:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Pokrenite ga iz mape projekta azd. `<service-name>` je ključ pod `services:` u `azure.yaml`,
koji se može razlikovati od implementiranog agenta `name:`. azd odbacuje naziv agenta koji nije ujedno i naziv
usluge. Zadržite `--force` nakon što je agent pozvan: bez njega usluga može odgovoriti s
HTTP 409 jer sesije blokiraju brisanje.

Agent nije jedino što se stvara. Svaki posao registrira i jednu **evaluaciju**
(`agent_optimization_eval_...`), jedan `opt-inline-...` **skup podataka**, i jedan `eval-data-<timestamp>`
skup podataka za svako izvođenje evaluacije. U validaciji ove lekcije tri su posla ostavila 3 evaluacije i
43 skupa podataka (40 izvođenja evaluacije). Naredbe za evaluaciju dolaze iz `azure.ai.evaluations`
proširenja, a naredbe za skupove podataka iz zasebnog `azure.ai.dataset` proširenja. Oba su
**Beta**, i `microsoft.foundry` paket ne uključuje nijedno. Instalirajte ih, a zatim izbrišite
ostatke iz mape projekta azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Brisanjem evaluacije uklanjaju se njezina izvođenja, ali ne i skupovi podataka, stoga izbrišite oboje. Prefiks `eval-data-`
upotrebljavaju i za skupove podataka koje ostavljaju drugi `azd ai eval` tijekovi rada, na primjer u
[Lekciji 13](../lesson-13-agent-cicd/README.md), stoga otvorite skup podataka i provjerite njegove retke i vrijeme stvaranja
prije brisanja prema prefiksu. U verziji 1.3.1 nema naredbe `optimize delete` , pa poslovi ostaju u
`optimize list` povijesti.

---

## Otklanjanje poteškoća

| Simptom | Vjerojatan uzrok | Rješenje |
| --- | --- | --- |
| `optimize` vraća HTTP 400 | Pretplata nema dopuštenje za pretpregled | Zatražite pristup od svojeg kontakta u Microsoftu (Learn). |
| `legacy optimization/eval configuration is not supported` | Zastarjeli agent `eval.yaml` ili `--config` datoteka s ključem najviše razine `agent` ključem | Upotrijebite zastavice, `--eval`ili aktualnu datoteku zahtjeva za optimizaciju. |
| `a dataset is required` / `at least one evaluator is required` | Nedostaje `--dataset` ili `--evaluator` | Navedite oboje. |
| `optimization_model ... required` | Nema `--optimize-model` | Navedite implementirani `gpt-5.1` model. |
| Konfiguracija nije pronađena pri pokretanju | `.agent_configs/baseline` nije implementirano | Držite mapu pokraj `main.py` i izvan `.agentignore`. |
| Posao je zapeo | Problem s uslugom | `azd ai agent optimize cancel <operation-id>` i pokušajte ponovno. |
| HTTP 429 | Zajednička kvota modela | Pričekajte i pokušajte ponovno; upotrijebite manje redaka i kandidata. |

---

## Izvori

- [Što je optimizator agenta?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pripremite agenta za optimizaciju](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizirajte upute, vještine, alate i modele agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Stvorite skup podataka za evaluaciju i evaluatore](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Troškovi optimizatora agenta i potrošnja tokena](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Brzi početak: optimizirajte hostanog agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Sljedeći koraci

- Povratak na [Lekcija 3: Evaluacije agenata](../lesson-3-agent-evals/README.md) za izradu boljih evaluatora.
- Nastavite na [Lekcija 12: Praćenje u produkciji](../lesson-12-production-monitoring/README.md) za praćenje optimiziranog agenta u produkciji.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->