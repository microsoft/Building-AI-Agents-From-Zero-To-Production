# Lecția 9: Optimizați-vă agentul cu Agent Optimizer (previzualizare)

În [Lecția 3](../lesson-3-agent-evals/README.md) ați măsurat un agent. Acum îi permiteți Microsoft
Foundry **să îl îmbunătățească pentru dvs.**. Optimizatorul de agenți **optimizatorul de agenți** vă rulează agentul pe un set mic de teste,
evaluează răspunsurile, propune configurații mai bune, le evaluează și pe acestea și vă spune care a câștigat.
Examinați configurația câștigătoare, o aplicați și o implementați din nou.

> **Previzualizare.** Optimizatorul de agenți și comanda `azd ai agent optimize` sunt în **previzualizare**
> (Microsoft Learn verificat la 10 decembrie 2026). Pentru dvs., asta înseamnă că comenzile, opțiunile și rezultatul pot
> varia de la o versiune la alta; se aplică
> [Termenii suplimentari de utilizare pentru previzualizările Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> iar abonamentul dvs. poate necesita aprobare pentru utilizarea acestuia (Learn menționează o eroare HTTP 400 pentru
> `optimize` ca „abonamentul nu se află pe lista de permisiuni”). Blocați versiunile instrumentelor și recitiți
> `azd ai agent optimize --help` înainte de a vă baza pe o opțiune. Fiecare rulare **apelează modelele dvs. și
> agentul**, așadar implică costuri.

> **Ce este validat în acest depozit.** Rulare live la 10 decembrie 2026 cu `azd` 1.40.2 și
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (opțiuni directe, `gpt-5.1` pentru ambele
> modele, 2 candidați), `status`, `status --candidate`, `list`, `download`, `apply`, o
> implementare din nou, apoi invocarea configurației câștigătoare și comenzile de curățare (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Neverificat live:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, iar `cancel` pentru o lucrare în curs
> (cancel pe o lucrare încheiată returnează o eroare). Testele offline verifică comenzile, opțiunile și fișierele exemplu.

## Obiective de învățare

La sfârșitul acestei lecții, veți putea să:

- Explicați ce modifică optimizatorul de agenți (instrucțiunile, descrierile instrumentelor, modelul) și ce
  nu modifică niciodată (codul dvs., logica instrumentelor, tipurile parametrilor).
- Pregătiți un agent găzduit **pentru optimizare** cu `load_config()` și un folder `.agent_configs/baseline/` .
- Scrieți un set mic de date pentru evaluare, cu criterii la nivel de sarcină, și rulați bucla: referință, set de date,
  evaluator, obiectiv, candidați, stare, aplicare sau implementare, descărcare, anulare și listare.
- Citiți tabelul cu rezultate și decideți dacă o creștere a scorului este reală.
- Alegeți între **optimizare**, **editarea personală a instrucțiunilor** și **rularea unei evaluări din Lecția 3**.

---

## Cerințe preliminare

1. [Lecția 3](../lesson-3-agent-evals/README.md) (evaluări) și
   [Lecția 4](../lesson-4-agentdeployment/README.md) (ați implementat un agent găzduit din codul sursă).
2. Un proiect Microsoft Foundry într-o regiune în care
   [sunt disponibili agenții găzduiți](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Optimizarea agenților găzduiți este disponibilă oriunde sunt disponibili agenții găzduiți, cu excepția regiunii Norway East.
3. Roluri: **Foundry User** în proiect (pentru implementare, invocare și rularea optimizărilor)Crearea unui
   proiect sau a unei implementări de model necesită mai multe permisiuni: (Owner sau Contributor plus un rol de atribuire a rolurilor).
4. O **`gpt-5.1` implementare** în proiect. În această lecție, aceasta este folosită pentru agent, *modelul de evaluare*
   (evaluează răspunsurile) și *modelul de optimizare* (generează candidați). Folosiți `gpt-5.1` același model pentru toate trei.
   Verificați [programul de retragere a modelelor](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   înainte de a vă planifica activitățile în funcție de un model.
5. Instrumente: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** și extensia
   **`azure.ai.agents` 1.3.1** extensia (`azd extension install azure.ai.agents`), Python 3.12+.
6. **Cost.** O rulare cu 8 sarcini, 1 evaluator și 2 candidați evaluează agentul pentru
   (1 referință + 2 candidați) x 8 rânduri, iar evaluatorul notează fiecare răspuns. Formula de estimare din Learn
   se găsește în [Costul și utilizarea tokenurilor pentru Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Nici estimarea, nici valoarea din portal nu reprezintă o limită de cheltuieli. Ștergeți resursele create (consultați
   [Curățare](#clean-up)).

> **Siguranța înainte de toate.** În timpul unei rulări, optimizatorul **apelează în mod real instrumentele agentului dvs.**, cu
> permisiunile agentului. Nu optimizați niciodată un agent ale cărui instrumente scriu, trimit sau șterg date într-un
> sistem real. Instrumentele din această lecție citesc doar date fictive păstrate în memorie.

---

## 1. Ce face optimizatorul (și ce nu face)

Îi furnizați optimizatorului o configurație **de referință** (configurația pe care agentul o încarcă în prezent), un **set de date**
(cu sarcini și verificări), **evaluatori** (care stabilesc modul de notare) și un **obiectiv**. Apoi repetă următorul ciclu:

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
| **Competențele** (un `skills/` folder; doar pentru agenții găzduiți; nu este folosit în această lecție) | Datele, sursele de cunoștințe sau infrastructura dvs. |
| **Modelul** (doar dacă îi furnizați alte implementări în care să caute `--target-model`) | Setul de date și evaluatorii |

Agentul dvs. apelează `load_config()` la pornire. Dacă nu există o rulare activă, returnează configurația de referință; în timpul unei
rulări, serviciul direcționează *același cod* către un candidat, astfel încât nu trebuie să editați codul pentru a-l încerca.

### Ce tip de agent?

Prezentarea generală din Learn spune că **agenții de tip prompt** sunt optimizați în portalul Foundry (din fila **Optimize**
fila) iar **agenții găzduiți** prin Azure Developer CLI. În această lecție folosim CLI-ul, deci ținta este
un mic **agent găzduit**. Agenții de tip prompt nu necesită modificări de cod, iar portalul afișează o estimare a costurilor
înainte de trimitere; acesta este un motiv bun să încercați mai târziu portalul pentru un agent de tip prompt
([Ghid de pornire rapidă: optimizarea unui agent de tip prompt](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizare, editare manuală sau evaluare?

| Situație | Alegeți |
| --- | --- |
| Încă nu știți dacă agentul este bun | Mai întâi, o [evaluare din Lecția 3](../lesson-3-agent-evals/README.md) . Optimizarea fără o configurație de referință în care aveți încredere înseamnă risipă de bani. |
| O eroare clară (ton nepotrivit, o regulă lipsă) | Editați personal instrucțiunile. Este mai rapid și gratuit. |
| Mai multe puncte slabe minore în sarcini diferite sau dorința de a încerca echitabil mai multe reformulări și modele | Optimizatorul: testează fiecare candidat pe același set de date. |
| Problema ține de codul instrumentelor, de date sau de regăsire | Corectați codul sau datele. Optimizatorul modifică doar ceea ce citește modelul. |
| Agentul obține deja un scor aproape maxim | Nu aveți nimic de câștigat: Learn consideră drept „zgomot” câștigurile sub 0,03. |

---

## 2. Exemplul: un agent de integrare intenționat slab

`onboarding-agent/` este un agent găzduit simplu, destinat unei companii fictive (Contoso). Are trei
instrumente doar pentru citire (pentru găsirea colegilor, a unui parcurs de învățare și a unei liste de verificare). Configurația de referință este slabă intenționat
pentru a-i oferi optimizatorului ceva de corectat:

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
returna cod funcțional, astfel că gradul de completitudine pentru fiecare criteriu al sarcinii `ground_truth` este scăzut. Aceasta este lacuna pe care o corectează optimizatorul.

### Setul de date

Un set de date este un fișier **JSONL**: cu câte o sarcină pe linie, cu un identificator unic `name`, un `query`și criterii opționale la nivel de sarcină
`criteria` (fiecare fiind un `name` plus un criteriu specific și verificabil `instruction`). Evaluatorii pe care îi alegeți rulează pentru fiecare
sarcină; criteriile adaugă verificări pentru fiecare sarcină.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Pe măsură ce învățați, limitați-vă la 3–10 sarcini. Includeți cazuri-limită (un subiect necunoscut, o
solicitare în afara domeniului), deoarece tocmai aici eșuează instrucțiunile slabe.

---

## 3. Exercițiu practic

Rulați totul din `lesson-9-agent-optimizer`. Folosiți un **nume de agent nou și unic**. Agenții Foundry
au nume unice în cadrul unui proiect, așadar reutilizarea unui nume creează o versiune nouă a agentului respectiv.

### Pasul 1. Creați proiectul azd și implementați configurația de referință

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

*Observație: configurația de referință răspunde concis, în cel mult zece cuvinte.*

> Dacă `init` vă spune că nu sunteți autentificat sau încearcă să cloneze un șablon din GitHub, rulați comanda în interiorul
> unui depozit git (clona dvs. a acestui curs) și încercați din nou; cu `--debug` a funcționat în cazul nostru, când
> apelul simplu nu a reușit. În mediul nostru, autentificarea a fost instabilă; acesta nu este un comportament documentat.

### Pasul 2. Rulați optimizatorul

Cea mai simplă formă transmite direct setul de date și evaluatorii. `builtin.task_adherence` evaluează
dacă agentul a făcut ce i s-a cerut; `builtin.response_completeness` compară fiecare răspuns cu
criteriile rândului `ground_truth`, ceea ce scoate la iveală configurația de referință prea concisă.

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
| `--dataset` | Un fișier JSONL local sau un set de date înregistrat, precum `name:version`. |
| `--evaluator` | Un evaluator încorporat sau personalizat. Repetați opțiunea pentru a adăuga alți evaluatori. |
| `--eval-model` | Modelul care **notează** răspunsurile. |
| `--optimize-model` | Modelul care **generează** candidații (`gpt-5.1` din acest curs). Obligatoriu. |
| `--goal` | `improve_quality` (implicit) sau `reduce_cost`. |
| `--max-candidates` | Numărul de candidați de generat. Potrivit Learn, 2 durează aproximativ 5–10 minute; valoarea implicită este 5. |
| `--target-model` | Alte implementări care pot fi căutate ca model de servire. Folosiți această opțiune împreună cu `--goal reduce_cost`. Un model identic cu cel folosit în prezent de agent este eliminat. |
| `--no-wait` | Trimiteți solicitarea și returnați ID-ul operațiunii fără să așteptați. |

> `azd` 1.40.2 cu `azure.ai.agents` 1.3.1 **respinge agentul vechi `eval.yaml`**. Dacă
> notele mai vechi menționează acest lucru, creați o evaluare cu `azd ai eval init` (consultați
> [Crearea unui set de date și a evaluatorilor pentru evaluare](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> și transmiteți `--eval <name>`, sau folosiți `--config` un fișier de solicitare de optimizare.

### Pasul 3. Urmăriți rularea

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

O rulare cu 2 candidați și 8 sarcini durează aproximativ 8–16 minute. Un candidat poate afișa `-`
dacă procesul de căutare se blochează înainte de încheierea validării; rularea se finalizează totuși cu succes.

### Pasul 4. Examinați un candidat

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Pasul 5. Aplicați configurația câștigătoare, examinați diferențele și implementați din nou

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` scrie candidatul în `.agent_configs/<candidate-id>/` și `azd deploy` îl implementează.
`azd ai agent optimize deploy --candidate <candidate-id>` creează versiunea direct prin
API fără să atingă fișierele dvs. Learn recomandă `apply` apoi `deploy` pentru orice altceva în afară de un test rapid
, deoarece astfel modificarea poate fi examinată și păstrată în controlul versiunilor.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Pasul 6. Comparați configurația de referință cu cea optimizată

Invocați din nou aceeași întrebare și comparați răspunsul cu cel de la Pasul 1.

### Pasul 7. Gestionați rulările

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` funcționează doar cât timp o lucrare este în așteptare sau în curs. `download` preia un fișier pe care candidatul îl
declară (de exemplu, un raport de analiză a urmăririlor); obțineți căile din
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Citiți rezultatele

Rulare reală din procesul de validare (8 sarcini, 2 evaluatori, `--max-candidates 2`aproximativ 16 minute):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Cum se interpretează:

- Scorul este un scor compozit între 0,0 și 1,0. Learn consideră câștigurile sub 0,03 drept zgomot. Acest câștig
  (+0.28) este mare, dar se bazează pe **8 sarcini**, așa că tratați-l ca pe un indiciu, nu ca pe o dovadă.
- **Costul per sarcină** contează. Câștigătorul costă de aproximativ 2,7 ori mai mult per sarcină decât valoarea de referință.
- **Examinați diferențele înainte de implementare.** Instrucțiunile câștigătoare au crescut de la un singur rând la aproximativ 66
  și nume și răspunsuri citate preluate din setul de date. Aceasta înseamnă **supraadaptare la setul de testare**.
  Testați din nou agentul rezultat pe sarcini pe care optimizatorul nu le-a văzut (un fișier de rezervă sau o
  evaluare din lecția 3) înainte de a-l lansa.
- Dacă fiecare candidat obține un scor sub valoarea de referință, nu îl implementați. Acesta este un rezultat valid.
- Dacă valoarea de referință obține deja scorul 1,0, procesul se oprește mai devreme („toți candidații obțin deja
  scoruri perfecte”). Două rulări de validare au demonstrat acest lucru: o valoare de referință care îndeplinește deja cerințele evaluatorului
  nu îi oferă optimizatorului nimic de îmbunătățit, așa că faceți setul de date mai dificil sau săriți peste optimizare.

Observații practice din timpul validării:

- `builtin.task_adherence` a obținut singur un scor de 1,0 pentru o valoare de referință succintă, deoarece agentul a respectat propria
  instrucțiune. Adăugarea `builtin.response_completeness` plus a unui `ground_truth` pentru fiecare rând este ceea ce
  a scos la iveală slăbiciunea. Alegeți evaluatori care măsoară ceea ce doriți să îmbunătățiți.
- În rezultatele descărcate pentru fiecare sarcină, justificările evaluatorului nu au menționat
  `criteria`la nivelul sarcinii, așa că nu vă bazați doar pe ele; folosiți `ground_truth` și evaluatori.
- Candidatul care folosea doar instrumente a obținut într-o rulare un scor mai mic decât valoarea de referință. Candidații pot fi mai slabi.
- `apply` scrie `.agent_configs/<candidate>/`, un `baseline_opt_<job>` dosar de rezervă și setează
  `OPTIMIZATION_CANDIDATE_ID` sub serviciul `env` în `azure.yaml`, acesta fiind modul în care
  `load_config()` selectează candidatul după `azd deploy <service-name>`.
- CLI rescrie `metadata.yaml` folosind cheia `tool_file` (la singular).
- `azd ai agent init` a scris punctul final al proiectului în `azure.yaml`; nu includeți acel fișier în controlul versiunilor.

---

## Curățare

Rulările optimizatorului lasă resurse în proiect. Ștergeți-le când ați terminat:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Rulați comanda din dosarul proiectului azd. `<service-name>` este cheia din `services:` în `azure.yaml`,
care poate fi diferită de cea a agentului implementat `name:`. azd respinge un nume de agent care nu este și numele unui
serviciu. Păstrați `--force` după ce agentul a fost apelat: fără aceasta, serviciul poate răspunde cu
HTTP 409, deoarece sesiunile împiedică ștergerea.

Agentul nu este singurul element creat. Fiecare lucrare înregistrează și o **evaluare**
(`agent_optimization_eval_...`), un `opt-inline-...` **set de date**, și un `eval-data-<timestamp>`
set de date pentru fiecare rulare de evaluare. În validarea din această lecție, trei lucrări au lăsat 3 evaluări și
43 de seturi de date (40 de rulări de evaluare). Comenzile pentru evaluare provin din extensia `azure.ai.evaluations`
iar comenzile pentru seturile de date provin din extensia separată `azure.ai.dataset` . Ambele sunt în
**versiune beta**, iar `microsoft.foundry` pachetul nu include niciuna. Instalați-le, apoi ștergeți elementele
rămase din dosarul proiectului azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Ștergerea unei evaluări îi elimină rulările, dar nu și seturile de date, așa că ștergeți-le pe ambele. Prefixul `eval-data-`
este folosit și pentru seturi de date lăsate de alte `azd ai eval` fluxuri de lucru, de exemplu în
[Lecția 13](../lesson-13-agent-cicd/README.md), așa că deschideți un set de date și verificați rândurile și data
creării înainte de a-l șterge folosind prefixul. Nu există o comandă de `optimize delete` în versiunea 1.3.1, așa că lucrările rămân în
`optimize list` istoric.

---

## Depanare

| Simptom | Cauză probabilă | Soluție |
| --- | --- | --- |
| `optimize` returnează HTTP 400 | Abonamentul nu este permis pentru previzualizare | Solicitați acces persoanei de contact Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Un agent vechi `eval.yaml` sau un fișier `--config` cu o cheie de nivel superior `agent` Utilizați opțiunile, | sau un fișier actual pentru cererea de optimizare. `--eval`Lipsă |
| `a dataset is required` / `at least one evaluator is required` | sau `--dataset` Transmiteți-le pe ambele. `--evaluator` | Fără |
| `optimization_model ... required` | Transmiteți un `--optimize-model` | model `gpt-5.1` implementat. |
| Nu s-a găsit nicio configurație la pornire | `.agent_configs/baseline` nu este implementat | Păstrați dosarul lângă `main.py` și în afara `.agentignore`. |
| Lucrare blocată | Problemă a serviciului | `azd ai agent optimize cancel <operation-id>` și încercați din nou. |
| HTTP 429 | Cotă partajată a modelului | Așteptați și încercați din nou; utilizați mai puține rânduri și candidați. |

---

## Surse

- [Ce este optimizatorul de agenți?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Pregătiți-vă agentul pentru optimizare](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizați instrucțiunile, competențele, instrumentele și modelele agentului](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Creați un set de date pentru evaluare și evaluatori](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Costurile și utilizarea tokenurilor pentru optimizatorul de agenți](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Ghid de pornire rapidă: optimizați un agent găzduit](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Pașii următori

- Înapoi la [Lecția 3: Evaluările agenților](../lesson-3-agent-evals/README.md) pentru a crea evaluatori mai eficienți.
- Continuați cu [Lecția 12: Monitorizare în producție](../lesson-12-production-monitoring/README.md) pentru a urmări agentul optimizat în producție.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Declinare a responsabilității**:
Acest document a fost tradus folosind serviciul de traducere AI [Co-op Translator](https://github.com/Azure/co-op-translator). În timp ce ne străduim pentru acuratețe, vă rugăm să rețineți că traducerile automate pot conține erori sau inexactități. Documentul original în limba sa nativă trebuie considerat sursa autorizată. Pentru informații critice, se recomandă traducerea profesională realizată de un om. Nu ne asumăm responsabilitatea pentru eventualele neînțelegeri sau interpretări greșite care decurg din utilizarea acestei traduceri.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->