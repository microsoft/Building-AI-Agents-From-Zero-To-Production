# Lekcija 9: Optimizirajte agenta pomoću alata Agent Optimizer (pretpregled)

U [Lekciji 3](../lesson-3-agent-evals/README.md) izmjerili ste agenta. Sada dopuštate alatu Microsoft
Foundry **da ga poboljša**. Alat **agent optimizer** pokreće vašeg agenta na malom skupu testova,
ocjenjuje odgovore, predlaže bolje konfiguracije, ocjenjuje i njih te vam govori koja je pobijedila.
Pregledate pobjednika, primjenjujete ga i ponovno implementirate agenta.

> **Pretpregled.** Alat agent optimizer i naredba `azd ai agent optimize` nalaze se u **pretpregledu**
> (Microsoft Learn provjeren 10. prosinca 2026.). To znači da se za vas naredbe, zastavice i izlaz mogu
> mijenjati između izdanja, primjenjuju se
> [Dodatni uvjeti korištenja za pretpreglede usluge Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , a za vašu pretplatu možda treba biti dopušteno korištenje. U (Learnu je naveden HTTP 400 za
> `optimize` kao „pretplata nije na popisu dopuštenih”). Zaključajte verzije alata i ponovno pročitajte dokumentaciju
> `azd ai agent optimize --help` prije nego što se oslonite na zastavicu. Svako pokretanje **poziva vaše modele i vašeg
> agenta**, pa se naplaćuje.

> **Što je provjereno u ovom repozitoriju.** Pokretanje uživo 10. prosinca 2026. s verzijom `azd` 1.40.2 i
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (izravnim zastavicama, `gpt-5.1` za oba
> modela, 2 kandidata), `status`, `status --candidate`, `list`, `download`, `apply`, ponovno
> implementiranje uz pozivanje pobjednika te naredbe za čišćenje (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nije provjereno uživo:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, a `cancel` na pokrenutom zadatku
> (cancel vraća pogrešku ako je zadatak dovršen). Izvanmrežni testovi provjeravaju naredbe, zastavice i ogledne datoteke.

## Ciljevi učenja

Do kraja ove lekcije moći ćete:

- Objasniti što alat agent optimizer mijenja (upute, opise alata, model) i što
  nikad ne mijenja (vaš kod, logiku alata, vrste parametara).
- Pripremiti hostiranog agenta za **optimizaciju** pomoću `load_config()` i mape `.agent_configs/baseline/` .
- Napisati mali skup podataka za evaluaciju s kriterijima na razini zadatka i pokrenuti ciklus: osnovno stanje, skup podataka,
  evaluator, cilj, kandidati, status, primjena ili implementacija, preuzimanje, otkazivanje i popis.
- Pročitati tablicu rezultata i procijeniti je li poboljšanje rezultata stvarno.
- Odabrati između **optimizacije**, **ručnog uređivanja uputa** i **pokretanja evaluacije iz Lekcije 3**.

---

## Preduvjeti

1. [Lekcija 3](../lesson-3-agent-evals/README.md) (evaluacije) i
   [Lekcija 4](../lesson-4-agentdeployment/README.md) (implementirali ste hostiranog agenta iz izvornog koda).
2. Projekt Microsoft Foundry u regiji u kojoj su dostupni
   [hostirani agenti](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimizacija hostiranih agenata dostupna je svugdje gdje su dostupni hostirani agenti, osim u regiji Norway East.
3. Uloge: **Foundry User** u projektu (za implementiranje, pozivanje i pokretanje optimizacija). Za stvaranje
   projekta ili implementacije modela potrebno je više ovlasti: (Owner ili Contributor uz ulogu dodjeljivanja uloga).
4. Implementacija **`gpt-5.1` modela** u projektu. U ovoj se lekciji koristi za agenta, *evaluacijski model*
   (ocjenjuje odgovore) i *model za optimizaciju* (izrađuje kandidate). Za sve tri upotrijebite `gpt-5.1` .
   Prije planiranja oko određenog modela provjerite [raspored povlačenja modela](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Alati: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** i proširenje
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Trošak.** Jedno pokretanje s 8 zadataka, 1 evaluatorom i 2 kandidata evaluira agenta na
   (1 osnovnom stanju + 2 kandidata) × 8 redaka, a procjenitelj ocjenjuje svaki odgovor. Formula za procjenu troška u Learnu
   nalazi se u članku [Trošak i upotreba tokena alata Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ni procjena ni brojka na portalu ne predstavljaju ograničenje potrošnje. Izbrišite ono što stvorite; (pogledajte
   [Čišćenje](#clean-up)).

> **Sigurnost na prvom mjestu.** Tijekom pokretanja alat optimizer **stvarno poziva alate vašeg agenta**, s
> dopuštenjima agenta. Nikad nemojte optimizirati agenta čiji alati zapisuju, šalju ili brišu podatke u
> stvarnom sustavu. Alati u ovoj lekciji samo čitaju izmišljene podatke pohranjene u memoriji.

---

## 1. Što alat optimizer radi (i što ne radi)

Alatu optimizer zadajete **osnovno stanje** (konfiguraciju koju vaš agent danas učitava), **skup podataka**
(zadatke s provjerama), **evaluatore** (način ocjenjivanja) i **cilj**. Zatim ponavlja sljedeći ciklus:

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
| **Upute** (`instructions.md`) | vaš Pythonov kod, okvir ni prilagodnik za hosting |
| **Opise alata** i opise parametara (`tools.json`) | logiku alata, vrste parametara, zadane vrijednosti ni obavezna polja |
| **Vještine** (mapu `skills/` , samo za hostirane agente; ne upotrebljava se u ovoj lekciji) | vaše podatke, izvore znanja ni infrastrukturu |
| **Model** (samo ako mu date druge implementacije za pretraživanje `--target-model`) | skup podataka ni evaluatore |

Agent poziva `load_config()` pri pokretanju. Kad nijedno pokretanje nije aktivno, vraća osnovno stanje; tijekom
pokretanja usluga usmjerava *isti kod* na kandidata pa ne morate uređivati kod da biste ga isprobali.

### Koja vrsta agenta?

Pregled na Learnu navodi da se **agenti s promptom** optimiziraju na portalu Foundry (na kartici **Optimize**
te da se) a **hostirani agenti** optimiziraju putem Azure Developer CLI-ja. Ova lekcija koristi CLI, pa je cilj
mali **hostirani agent**. Za agente s promptom nije potrebno mijenjati kod, a portal prikazuje procjenu troška
prije slanja; zato je kasnije dobro isprobati portal za agenta s promptom
([Vodič za brzi početak: optimizacija agenta s promptom](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizirati, ručno uređivati ili evaluirati?

| Situacija | Upotrijebite |
| --- | --- |
| Još ne znate je li agent dobar | Najprije pokrenite [evaluaciju iz Lekcije 3](../lesson-3-agent-evals/README.md) . Optimizacija bez pouzdanog osnovnog stanja uzalud troši novac. |
| Jedna jasna pogreška (pogrešan ton, nedostajuće pravilo) | Uredite upute sami. Brže je i besplatno. |
| Mnogo manjih slabosti u različitim zadacima ili želite nepristrano isprobati nekoliko preoblikovanih uputa i modela | Alat optimizer: testira svakog kandidata na istom skupu podataka. |
| Slabost je u kodu alata, podacima ili dohvaćanju | Popravite kod ili podatke. Alat optimizer mijenja samo ono što model čita. |
| Agent već postiže gotovo maksimalan rezultat | Nema koristi: prema Learnu, poboljšanja manja od 0,03 predstavljaju „šum”. |

---

## 2. Primjer: namjerno slab agent za uvođenje u posao

`onboarding-agent/` mali je hostirani agent za izmišljenu tvrtku (Contoso). Ima tri
alata samo za čitanje (za pronalaženje kolega, obrazovnog plana i kontrolnog popisa). Njegovo je osnovno stanje slabo
namjerno, kako bi alat optimizer imao što popraviti:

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

Budući da upute osnovnog stanja kažu „deset riječi ili manje”, agent ne može navesti kontrolni popis ni
vratiti funkcionalni kod, pa je potpunost u odnosu na kriterije svakog zadatka `ground_truth` niska. To je nedostatak koji alat optimizer uklanja.

### Skup podataka

Skup podataka je **JSONL**: s jednim zadatkom po retku i jedinstvenim `name`, `query`te neobaveznim kriterijima na razini zadatka
`criteria` (od kojih je svaki `name` uz određeni kriterij koji se može provjeriti `instruction`). Odabrani evaluatori pokreću se za svaki
zadatak; kriteriji dodaju provjere za pojedinačne zadatke.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Dok učite, ograničite se na 3 do 10 zadataka. Uključite rubne slučajeve (poput nepoznate teme i zahtjeva izvan opsega
zahtjev), jer upravo tu slabe upute ne uspijevaju.

---

## 3. Praktični rad

Sve pokrenite iz `lesson-9-agent-optimizer`. Upotrijebite **novo, jedinstveno ime agenta**. Agenti u Foundryju
jedinstveni su po imenu unutar projekta, pa ponovna upotreba imena stvara novu verziju tog agenta.

### 1. korak. Stvorite projekt azd i implementirajte osnovno stanje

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

*Uočeno: agent u osnovnom stanju odgovara kratko, s najviše deset riječi.*

> Ako `init` javi da niste prijavljeni ili pokuša klonirati predložak s GitHuba, pokrenite ga unutar
> git repozitorija (svojeg klona ovog tečaja) i pokušajte ponovno; uz `--debug` kod nas je to uspjelo, dok
> običan poziv nije. U našem okruženju prijava je bila nepouzdana; to nije dokumentirano ponašanje.

### 2. korak. Pokrenite alat optimizer

Najjednostavniji oblik izravno prosljeđuje skup podataka i evaluatore. `builtin.task_adherence` procjenjuje
je li agent učinio ono što se tražilo; `builtin.response_completeness` uspoređuje svaki odgovor s
retka `ground_truth`, što otkriva da je odgovor osnovnog stanja prekratak.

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
| `--dataset` | Lokalna datoteka JSONL ili registrirani skup podataka kao `name:version`. |
| `--evaluator` | Ugrađeni ili prilagođeni evaluator. Ponovite zastavicu da biste dodali još evaluatora. |
| `--eval-model` | Model koji **ocjenjuje** odgovore. |
| `--optimize-model` | Model koji **izrađuje** kandidate (`gpt-5.1` u ovom tečaju). Obavezno. |
| `--goal` | `improve_quality` (zadano) ili `reduce_cost`. |
| `--max-candidates` | Broj kandidata za generiranje. Prema Learnu, 2 kandidata traju oko 5 do 10 minuta; zadana je vrijednost 5. |
| `--target-model` | Ostale implementacije koje će se pretražiti kao poslužiteljski model. Upotrijebite ga zajedno s `--goal reduce_cost`. Model jednak trenutačnom modelu agenta izostavlja se. |
| `--no-wait` | Pošaljite zahtjev i vratite ID operacije umjesto čekanja. |

> `azd` U verziji 1.40.2 `azure.ai.agents` 1.3.1 **odbacuje se zastarjeli agent `eval.yaml`**. Ako se u vašim
> starijim bilješkama spominje, stvorite evaluaciju pomoću `azd ai eval init` (pogledajte
> [Stvaranje skupa podataka za evaluaciju i evaluatora](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> i proslijedite `--eval <name>`, ili upotrijebite `--config` s datotekom zahtjeva za optimizaciju.

### 3. korak. Pratite pokretanje

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Pokretanje s 2 kandidata i 8 zadataka traje približno 8 do 16 minuta. Za kandidata se može prikazati `-`
ako se pretraživanje zaustavi prije dovršetka provjere valjanosti; pokretanje će svejedno uspjeti.

### 4. korak. Pregledajte kandidata

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. korak. Primijenite pobjednika, pregledajte razlike i ponovno implementirajte

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` zapisuje kandidata u `.agent_configs/<candidate-id>/` i `azd deploy` implementira ga.
`azd ai agent optimize deploy --candidate <candidate-id>` stvara verziju izravno putem
API-ja, bez izmjene vaših datoteka. Learn preporučuje `apply` pa zatim `deploy` za sve što nadilazi brzo
testiranje jer se promjena tada može pregledati i nalazi se u sustavu kontrole izvornog koda.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. korak. Usporedite osnovno stanje i optimiziranu verziju

Ponovno pozovite agenta s istim pitanjem i usporedite odgovor s onim iz 1. koraka.

### 7. korak. Upravljajte pokretanjima

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` radi samo dok je zadatak na čekanju ili u tijeku. `download` dohvaća datoteku koju kandidat
navede (na primjer, izvješće o analizi traga); putanje preuzmite iz
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Čitanje rezultata

Stvarno pokretanje tijekom provjere (8 zadataka, 2 evaluatora, `--max-candidates 2`, oko 16 minuta):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kako čitati rezultate:

- Ocjena je složena vrijednost od 0,0 do 1,0. Learn smatra dobitke manje od 0,03 zanemarivima. Ovaj je dobitak
  (+0.28) velik, ali odnosi se na **8 zadataka**, stoga ga smatrajte signalom, a ne dokazom.
- **Trošak po zadatku** je važan. Pobjednik košta oko 2,7 puta više po zadatku od osnovne verzije.
- **Pregledajte razlike prije implementacije.** Upute pobjedničkog kandidata narasle su s jednog retka na otprilike 66
  te sadržavaju citirane nazive i odgovore preuzete iz skupa podataka. To je **pretjerano prilagođavanje skupu za testiranje**.
  Ponovno testirajte primijenjenog agenta na zadacima koje optimizator nije vidio (datoteci za izdvojenu provjeru ili evaluaciji u lekciji 3
  evaluaciji) prije nego što ga objavite.
- Ako svaki kandidat postiže slabiji rezultat od osnovne verzije, nemojte ga implementirati. To je valjan rezultat.
- Ako osnovna verzija već postiže 1,0, posao se zaustavlja ranije („svi kandidati već postižu
  savršene rezultate”). Dva izvođenja provjere valjanosti to su pokazala: osnovna verzija koja već zadovoljava kriterije ocjenjivača
  ne ostavlja optimizatoru ništa za poboljšati, pa otežajte skup podataka ili preskočite optimizaciju.

Praktični nalazi provjere valjanosti:

- `builtin.task_adherence` samostalno je sažetoj osnovnoj verziji dodijelio 1,0 jer je agent slijedio vlastitu
  uputu. Dodavanje `builtin.response_completeness` uz `ground_truth` po retku ono je što je
  otkrilo slabost. Odaberite evaluatore koji mjere ono što želite poboljšati.
- U preuzetim rezultatima po zadatku obrazloženja ocjenjivača nisu spominjala
  `criteria`, stoga se nemojte oslanjati samo na njih; upotrijebite `ground_truth` i evaluatore.
- Kandidat koji je upotrebljavao samo alate u jednom je izvođenju postigao slabiji rezultat od osnovne verzije. Kandidati mogu biti lošiji.
- `apply` zapisuje `.agent_configs/<candidate>/`, mapu sigurnosne kopije i postavlja `baseline_opt_<job>` ispod usluge
  `OPTIMIZATION_CANDIDATE_ID` u `env` koju `azure.yaml`, a tako
  `load_config()` odabire kandidata nakon `azd deploy <service-name>`.
- Sučelje naredbenog retka prepisuje `metadata.yaml` pomoću ključa `tool_file` (u jednini).
- `azd ai agent init` zapisao je krajnju točku vašeg projekta u `azure.yaml`; nemojte tu datoteku uključiti u sustav za kontrolu izvornog koda.

---

## Čišćenje

Izvođenja optimizatora ostavljaju resurse u vašem projektu. Izbrišite ih kad završite:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Pokrenite ga iz mape projekta azd. `<service-name>` ključ je pod `services:` u `azure.yaml`,
što se može razlikovati od krajnje točke implementiranog agenta `name:`. azd odbacuje naziv agenta koji nije ujedno naziv
usluge. Zadržite `--force` nakon pozivanja agenta: bez toga usluga može odgovoriti s
HTTP 409 jer sesije onemogućuju brisanje.

Agent nije jedino što se stvara. Svaki posao također registrira **evaluaciju**
(`agent_optimization_eval_...`), jedan `opt-inline-...` **skup podataka**, i jedan `eval-data-<timestamp>`
skup podataka za svako izvođenje evaluacije. U provjeri valjanosti za ovu lekciju, tri su posla ostavila 3 evaluacije i
43 skupa podataka (40 izvođenja evaluacije). Naredbe za evaluaciju dolaze iz `azure.ai.evaluations`
proširenja, a naredbe za skupove podataka iz zasebnog `azure.ai.dataset` proširenja. Oba su
**beta**, i `microsoft.foundry` paket ne uključuje nijedno. Instalirajte ih, a zatim izbrišite
preostale resurse iz mape projekta azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Brisanjem evaluacije uklanjaju se njezina izvođenja, ali ne i skupovi podataka, stoga izbrišite oboje. Prefiks `eval-data-`
upotrebljava se i za skupove podataka koje ostavljaju drugi `azd ai eval` tijekovi rada, primjerice u
[Lekcija 13](../lesson-13-agent-cicd/README.md), stoga otvorite skup podataka i provjerite njegove retke i vrijeme izrade
prije nego što izbrišete prema prefiksu. U verziji 1.3.1 nema `optimize delete` naredbe, pa poslovi ostaju u
`optimize list` povijesti.

---

## Otklanjanje poteškoća

| Simptom | Vjerojatan uzrok | Rješenje |
| --- | --- | --- |
| `optimize` vraća HTTP 400 | Pretplata nije dopuštena za pretpregled | Zatražite pristup od Microsoftova kontakta (Saznajte). |
| `legacy optimization/eval configuration is not supported` | Zastarjeli agent `eval.yaml` ili `--config` datoteka s ključem najviše razine `agent` ključ | Upotrijebite zastavice, `--eval`ili aktualnu datoteku zahtjeva za optimizaciju. |
| `a dataset is required` / `at least one evaluator is required` | Nedostaje `--dataset` ili `--evaluator` | Proslijedite oboje. |
| `optimization_model ... required` | Nema `--optimize-model` | Proslijedite implementirani `gpt-5.1` model. |
| Konfiguracija nije pronađena pri pokretanju | `.agent_configs/baseline` nije implementiran | Držite mapu pokraj `main.py` i izvan `.agentignore`. |
| Posao je zapeo | Problem s uslugom | `azd ai agent optimize cancel <operation-id>` i pokušajte ponovno. |
| HTTP 429 | Zajednička kvota modela | Pričekajte i pokušajte ponovno; upotrijebite manje redaka i kandidata. |

---

## Izvori

- [Što je optimizator agenta?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pripremite agenta za optimizator](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizirajte upute, vještine, alate i modele agenta](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Izradite skup podataka za evaluaciju i evaluatore](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Trošak optimizatora agenta i upotreba tokena](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Kratki vodič: optimizacija hostanog agenta](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Sljedeći koraci

- Natrag na [Lekcija 3: Evaluacije agenata](../lesson-3-agent-evals/README.md) kako biste izradili snažnije evaluatore.
- Prijeđite na [Lekcija 12: Nadzor u produkciji](../lesson-12-production-monitoring/README.md) kako biste pratili optimiziranog agenta u produkciji.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->