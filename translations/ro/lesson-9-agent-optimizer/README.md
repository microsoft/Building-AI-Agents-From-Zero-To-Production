# Lecția 9: Optimizează-ți agentul cu Agent Optimizer (versiune preliminară)

În [Lecția 3](../lesson-3-agent-evals/README.md) ai evaluat un agent. Acum îi permiți Microsoft
Foundry **să-l îmbunătățească în locul tău**. Instrumentul **agent optimizer** îți rulează agentul pe un set mic de teste,
evaluează răspunsurile, propune configurații mai bune, le evaluează și pe acestea și îți spune care a câștigat.
Analizezi varianta câștigătoare, o aplici și o implementezi din nou.

> **Versiune preliminară.** Instrumentul agent optimizer și comanda `azd ai agent optimize` sunt în **versiune preliminară**
> (Microsoft Learn a fost consultat la 10 decembrie 2026). Pentru tine, asta înseamnă că comenzile, opțiunile și rezultatele pot
> diferi de la o versiune la alta; se aplică
> [Condițiile suplimentare de utilizare pentru versiunile preliminare Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> , iar abonamentul tău poate necesita autorizare pentru aceasta (Learn menționează o eroare HTTP 400 pentru
> `optimize` cu mesajul „abonamentul nu este pe lista de autorizare”). Fixează versiunile instrumentelor și recitește
> `azd ai agent optimize --help` înainte de a te baza pe o opțiune. Fiecare execuție **apelează modelele tale și
> agentul**, așadar, generează costuri.

> **Ce este validat în acest depozit.** Rulat efectiv la 10 decembrie 2026 cu `azd` 1.40.2 și
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (opțiunile directe, `gpt-5.1` pentru ambele
> modele, 2 candidați), `status`, `status --candidate`, `list`, `download`, `apply`, o
> reimplementare și invocarea variantei câștigătoare, precum și comenzile de curățare (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Neverificat în direct:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, și `cancel` pe o execuție activă
> (anularea unei execuții finalizate returnează o eroare). Testele offline verifică comenzile, opțiunile și fișierele eșantion.

## Obiective de învățare

La finalul acestei lecții vei putea:

- Explica ce modifică agent optimizer (instrucțiunile, descrierile instrumentelor, modelul) și ce
  nu modifică niciodată (codul tău, logica instrumentelor, tipurile parametrilor).
- Pregăti un agent găzduit **pentru optimizer** cu `load_config()` și un dosar `.agent_configs/baseline/` .
- Scrie un set mic de date de evaluare, cu criterii la nivel de sarcină, și rulează bucla: referință, set de date,
  evaluator, obiectiv, candidați, stare, aplicare sau implementare, descărcare, anulare și listare.
- Citește tabelul cu rezultate și decide dacă o creștere a scorului este reală.
- Alege între **optimizare,**, **editarea manuală a instrucțiunilor** și **o evaluare din Lecția 3**.

---

## Cerințe preliminare

1. [Lecția 3](../lesson-3-agent-evals/README.md) (evaluări) și
   [Lecția 4](../lesson-4-agentdeployment/README.md) (ai implementat un agent găzduit pornind de la sursă).
2. Un proiect Microsoft Foundry într-o regiune în care
   [sunt disponibili agenții găzduiți](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimizarea agenților găzduiți este disponibilă oriunde sunt disponibili agenții găzduiți, cu excepția regiunii Norway East.
3. Roluri: **Foundry User** în proiect (pentru implementare, invocare și rularea optimizărilor). Crearea unui
   proiect sau a unei implementări de model necesită rolul (Owner sau Contributor plus un rol care permite atribuirea rolurilor).
4. O **`gpt-5.1` implementare** în proiect. În această lecție este folosită pentru agent, *modelul de evaluare*
   (evaluează răspunsurile) și *modelul de optimizare* (generează candidați). Folosește `gpt-5.1` pentru toate trei.
   Verifică [planificarea retragerii modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   înainte să-ți faci planuri bazate pe un model.
5. Instrumente: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** și extensia
   **`azure.ai.agents` 1.3.1** extension (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Cost.** O execuție cu 8 sarcini, 1 evaluator și 2 candidați evaluează agentul pe
   (1 referință + 2 candidați) x 8 rânduri, iar evaluatorul notează fiecare răspuns. Formula de estimare din Learn
   se găsește în [Costul și utilizarea tokenurilor pentru Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Nici estimarea, nici valoarea afișată în portal nu reprezintă o limită de cheltuieli. Șterge resursele create (consultă
   [Curățare](#clean-up)).

> **Siguranța mai întâi.** În timpul unei execuții, optimizerul **apelează efectiv instrumentele agentului**, folosind
> permisiunile agentului. Nu optimiza niciodată un agent ale cărui instrumente scriu, trimit sau șterg ceva într-un
> sistem real. Instrumentele din această lecție doar citesc date fictive păstrate în memorie.

---

## 1. Ce face optimizerul (și ce nu face)

Îi furnizezi optimizerului o **configurație de referință** (configurația încărcată în prezent de agentul tău), un **set de date**
(cu sarcini și verificări), **evaluatori** (care stabilesc cum se notează) și un **obiectiv**. Apoi acesta repetă următorii pași:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Modifică | Nu modifică |
| --- | --- |
| **Instrucțiunile** (`instructions.md`) | Codul Python, cadrul de lucru sau adaptorul de găzduire |
| **Descrierile instrumentelor** și descrierile parametrilor (`tools.json`) | Logica instrumentelor, tipurile parametrilor, valorile implicite și câmpurile obligatorii |
| **Competențe** (un `skills/` dosar, doar pentru agenții găzduiți; nu este folosit în această lecție) | Datele, sursele de cunoștințe sau infrastructura |
| **Modelul** (doar dacă îi oferi alte implementări în care să caute `--target-model`) | Setul de date și evaluatorii |

Agentul tău apelează `load_config()` la pornire. Când nu există nicio execuție activă, returnează configurația de referință; în timpul unei
execuții, serviciul direcționează același *cod* către un candidat, așadar nu trebuie să editezi codul pentru a-l încerca.

### Ce tip de agent?

Prezentarea generală din Learn spune că **agenții bazați pe prompt** se optimizează din portalul Foundry (folosind fila **Optimize**
din portal) iar **agenții găzduiți** folosind Azure Developer CLI. Această lecție folosește CLI-ul, deci ținta este
un mic **agent găzduit**. Agenții bazați pe prompt nu necesită modificări de cod, iar portalul afișează o estimare a costului
înainte de trimitere; acesta este un motiv bun să încerci ulterior portalul pentru un agent bazat pe prompt
([Ghid de pornire rapidă: optimizarea unui agent bazat pe prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizare, editare manuală sau evaluare?

| Situație | Folosește |
| --- | --- |
| Încă nu știi dacă agentul este bun | Mai întâi, o [evaluare din Lecția 3](../lesson-3-agent-evals/README.md) . Optimizarea fără o referință de încredere irosește bani. |
| O singură problemă clară (ton nepotrivit, o regulă lipsă) | Editează tu însuți instrucțiunile. Este mai rapid și gratuit. |
| Mai multe puncte slabe minore în diverse sarcini sau vrei să compari în mod echitabil mai multe rescrieri și modele | Optimizerul: testează fiecare candidat pe același set de date. |
| Problema ține de codul instrumentelor, date sau regăsire | Corectează codul sau datele. Optimizerul modifică doar ceea ce citește modelul. |
| Agentul obține deja un scor aproape maxim | Nu ai nimic de câștigat: Learn consideră câștigurile sub 0.03 drept „zgomot”. |

---

## 2. Eșantionul: un agent de integrare intenționat slab

`onboarding-agent/` este un mic agent găzduit pentru o companie fictivă, (Contoso). Are trei
instrumente doar pentru citire (de găsire a colegilor, de găsire a unui parcurs de învățare și de obținere a unei liste de verificare). Configurația sa de referință este slabă în mod intenționat,
ca optimizerul să aibă ce îmbunătăți:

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

`main.py` reprezintă întreaga integrare:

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

Deoarece instrucțiunile de referință spun „zece cuvinte sau mai puțin”, agentul nu poate enumera o listă de verificare sau
returna cod funcțional, așa că gradul de completitudine față de criteriile fiecărei sarcini `ground_truth` este scăzut. Aceasta este problema pe care o rezolvă optimizerul.

### Setul de date

Un set de date este un fișier **JSONL**: cu câte o sarcină pe linie, fiecare având un identificator unic `name`, o `query`și criterii opționale la nivel de sarcină
`criteria` (fiecare fiind un `name` plus o regulă specifică și verificabilă `instruction`). Evaluatorii aleși de tine rulează pentru fiecare
sarcină; criteriile adaugă verificări specifice fiecărei sarcini.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limitează-te la 3–10 sarcini cât timp înveți. Include cazuri-limită: (un subiect necunoscut, o solicitare în afara domeniului
de aplicare), deoarece instrucțiunile slabe dau greș tocmai în aceste situații.

---

## 3. Exercițiu practic

Rulează totul din `lesson-9-agent-optimizer`. Folosește un nume de agent **nou și unic**. Agenții Foundry
au nume unice în cadrul unui proiect, așa că reutilizarea unui nume creează o versiune nouă a agentului respectiv.

### Pasul 1. Creează proiectul azd și implementează configurația de referință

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

*Observație: răspunsurile de referință sunt succinte, în zece cuvinte sau mai puțin.*

> Dacă `init` îți spune că nu ești autentificat sau încearcă să cloneze un șablon din GitHub, rulează-l în
> un depozit git (clona ta a acestui curs) și încearcă din nou; folosind `--debug` a funcționat la noi, deși
> apelul simplu nu a funcționat. În mediul nostru, autentificarea a fost instabilă; acesta nu este un comportament documentat.

### Pasul 2. Rulează optimizerul

Cea mai simplă formă transmite direct setul de date și evaluatorii. `builtin.task_adherence` evaluează
dacă agentul a făcut ce i s-a cerut; `builtin.response_completeness` compară fiecare răspuns cu
criteriile rândului, `ground_truth`ceea ce scoate la iveală răspunsurile prea succinte ale configurației de referință.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Opțiune | Semnificație |
| --- | --- |
| `--dataset` | Un fișier JSONL local sau un set de date înregistrat, de tipul `name:version`. |
| `--evaluator` | Un evaluator predefinit sau personalizat. Repetă opțiunea pentru a adăuga mai mulți evaluatori. |
| `--eval-model` | Modelul care **notează** răspunsurile. |
| `--optimize-model` | Modelul care **generează** candidații (`gpt-5.1` în acest curs). Obligatoriu. |
| `--goal` | `improve_quality` (implicit) sau `reduce_cost`. |
| `--max-candidates` | Numărul de candidați de generat. În Learn: 2 durează aproximativ 5–10 minute; valoarea implicită este 5. |
| `--target-model` | Alte implementări de căutat ca model de servire. Folosește împreună cu `--goal reduce_cost`. Este eliminat un model identic cu modelul curent al agentului. |
| `--no-wait` | Trimite și returnează ID-ul operațiunii în loc să aștepte. |

> `azd` 1.40.2 cu `azure.ai.agents` 1.3.1 **respinge agentul vechi `eval.yaml`**. Dacă în notițele tale
> mai vechi apare această opțiune, creează o evaluare folosind `azd ai eval init` (consultă
> [Crearea unui set de date și a evaluatorilor pentru evaluare](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> și transmite `--eval <name>`, sau folosește `--config` împreună cu un fișier de solicitare pentru optimizare.

### Pasul 3. Urmărește execuția

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

O execuție cu 2 candidați și 8 sarcini durează aproximativ 8–16 minute. Un candidat poate apărea ca `-`
dacă procesul de căutare se blochează înainte de finalizarea validării; execuția reușește totuși.

### Pasul 4. Analizează un candidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Pasul 5. Aplică varianta câștigătoare, verifică diferențele și implementeaz-o din nou

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` scrie candidatul în `.agent_configs/<candidate-id>/` și `azd deploy` îl livrează.
`azd ai agent optimize deploy --candidate <candidate-id>` creează versiunea direct prin
API, fără a modifica fișierele. Learn recomandă `apply` apoi `deploy` pentru orice depășește un
test rapid, deoarece astfel modificarea poate fi revizuită și inclusă în controlul versiunilor.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Pasul 6. Compară configurația de referință cu cea optimizată

Invocă din nou aceeași întrebare și compară rezultatul cu cel de la Pasul 1.

### Pasul 7. Gestionează execuțiile

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funcționează doar cât timp o lucrare este în coadă sau în curs de desfășurare. `download` preia un fișier pe care candidatul îl
specifică (de exemplu, un raport de analiză a urmăririi execuției); obține căile folosind
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Citește rezultatele

Execuție reală din validare: (8 sarcini, 2 evaluatori, `--max-candidates 2`, aproximativ 16 minute):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Cum se interpretează:

- Scorul este un compozit între 0,0 și 1,0. Learn tratează creșterile sub 0,03 drept zgomot. Această creștere
  (+0.28) este mare, dar se bazează pe **8 sarcini**, așadar, trateaz-o ca pe un semnal, nu ca pe o dovadă.
- **Costul per sarcină** contează. Câștigătorul costă de aproximativ 2,7 ori mai mult per sarcină decât referința.
- **Examinează diferențele înainte de implementare.** Instrucțiunile câștigătoare au crescut de la un rând la aproximativ 66
  și includeau nume citate și răspunsuri preluate din setul de date. Asta înseamnă **supraadaptare la setul de testare**.
  Testează din nou agentul aplicat pe sarcini pe care optimizatorul nu le-a văzut (un fișier de validare separat sau o evaluare din Lecția 3
  evaluare) înainte de lansare.
- Dacă fiecare candidat obține un scor mai mic decât referința, nu-l implementa. Acesta este un rezultat valid.
- Când referința obține deja scorul 1,0, procesul se oprește mai devreme („toți candidații obțin deja
  scoruri perfecte”). Două rulări de validare au demonstrat acest lucru: o referință care îndeplinește deja criteriile evaluatorului
  nu-i oferă optimizatorului nimic de îmbunătățit, așa că fă setul de date mai dificil sau sari peste optimizare.

Concluzii practice din validare:

- `builtin.task_adherence` a obținut singur scorul 1,0 pentru o referință laconică, deoarece agentul și-a urmat
  propria instrucțiune. Adăugarea `builtin.response_completeness` plus a unui `ground_truth` pentru fiecare rând este ceea ce
  a scos la iveală punctul slab. Alege evaluatori care măsoară ceea ce vrei să îmbunătățești.
- În rezultatele descărcate pentru fiecare sarcină, justificările evaluatorului nu făceau referire la
  `criteria`, așa că nu te baza doar pe acestea; folosește `ground_truth` și evaluatori.
- Candidatul care folosea doar instrumente a obținut într-o rulare un scor mai mic decât referința. Candidații pot fi mai slabi.
- `apply` scrie `.agent_configs/<candidate>/`, un `baseline_opt_<job>` folder de rezervă și setează
  `OPTIMIZATION_CANDIDATE_ID` în cadrul serviciului `env` în `azure.yaml`, astfel
  `load_config()` selectează candidatul după `azd deploy <service-name>`.
- CLI rescrie `metadata.yaml` folosind cheia `tool_file` (la singular).
- `azd ai agent init` a scris endpointul proiectului în `azure.yaml`; nu include acel fișier în sistemul de control al versiunilor.

---

## Curățare

Rulările optimizatorului lasă resurse în proiect. Șterge-le când ai terminat:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Rulează comanda din folderul proiectului azd. `<service-name>` este cheia din `services:` în `azure.yaml`,
care poate fi diferită de cea a agentului implementat `name:`. azd respinge un nume de agent care nu este și numele unui serviciu. Păstrează
păstrează `--force` după ce agentul a fost apelat: fără acesta, serviciul poate răspunde cu
HTTP 409, deoarece sesiunile împiedică ștergerea.

Agentul nu este singurul element creat. Fiecare lucrare înregistrează și o **evaluare**
(`agent_optimization_eval_...`), un `opt-inline-...` **set de date**, și un `eval-data-<timestamp>`
set de date pentru fiecare rulare de evaluare. În validarea acestei lecții, trei lucrări au lăsat 3 evaluări și
43 de seturi de date (40 de rulări de evaluare). Comenzile pentru evaluări provin din extensia `azure.ai.evaluations`
iar comenzile pentru seturi de date din extensia separată `azure.ai.dataset` . Ambele sunt în versiune
**Beta**, iar `microsoft.foundry` pachetul nu include niciuna dintre ele. Instalează-le, apoi șterge elementele
rămase în folderul proiectului azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Ștergerea unei evaluări elimină rulările acesteia, dar nu și seturile de date, așa că șterge-le pe ambele. Prefixul `eval-data-`
este folosit și pentru seturile de date lăsate în urmă de alte fluxuri de `azd ai eval` lucru, de exemplu în
[Lecția 13](../lesson-13-agent-cicd/README.md), așa că deschide un set de date și verifică rândurile și data creării
înainte de a-l șterge după prefix. Nu există o `optimize delete` comandă în versiunea 1.3.1, așa că lucrările rămân în
`optimize list` istoric.

---

## Depanare

| Simptom | Cauză probabilă | Soluție |
| --- | --- | --- |
| `optimize` returnează HTTP 400 | Abonamentul nu este permis pentru versiunea de previzualizare | Solicită acces persoanei tale de contact de la Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Un agent vechi `eval.yaml` sau un fișier `--config` cu o cheie de nivel superior `agent` cheie | Folosește opțiunile, `--eval`, sau un fișier actual de solicitare a optimizării. |
| `a dataset is required` / `at least one evaluator is required` | Lipsește `--dataset` sau `--evaluator` | Transmite-le pe ambele. |
| `optimization_model ... required` | Nu există `--optimize-model` | Transmite un model `gpt-5.1` implementat. |
| Nu s-a găsit nicio configurație la pornire | `.agent_configs/baseline` nu este implementat | Păstrează folderul alături de `main.py` și în afara `.agentignore`. |
| Lucrare blocată | Problemă la serviciu | `azd ai agent optimize cancel <operation-id>` și încearcă din nou. |
| HTTP 429 | Cotă partajată pentru model | Așteaptă și încearcă din nou; folosește mai puține rânduri și candidați. |

---

## Surse

- [Ce este optimizatorul de agenți?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pregătește-ți agentul pentru optimizare](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizează instrucțiunile, competențele, instrumentele și modelele agentului](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Creează un set de date pentru evaluare și evaluatori](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Costul optimizatorului de agenți și utilizarea tokenurilor](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Ghid de inițiere rapidă: optimizează un agent găzduit](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Pașii următori

- Înapoi la [Lecția 3: Evaluările agenților](../lesson-3-agent-evals/README.md) pentru a crea evaluatori mai buni.
- Continuă la [Lecția 12: Monitorizarea în producție](../lesson-12-production-monitoring/README.md) pentru a monitoriza agentul optimizat în producție.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->