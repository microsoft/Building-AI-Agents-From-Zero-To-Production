# 9 pamoka. Optimizuokite savo agentą naudodami Agent Optimizer (peržiūra)

3 pamokoje [3 pamokoje](../lesson-3-agent-evals/README.md) išmatavote agento veikimą. Dabar leiskite „Microsoft“
Foundry **jį patobulinti už jus**. „ **Agent Optimizer** paleidžia jūsų agentą su nedideliu testų rinkiniu,
įvertina atsakymus, pasiūlo geresnes konfigūracijas, įvertina ir jas bei nurodo, kuri laimėjo.
Peržiūrėkite laimėtoją, pritaikykite jį ir įdiekite iš naujo.

> **Peržiūra.** Agent Optimizer ir komanda `azd ai agent optimize` yra **peržiūros**
> („Microsoft Learn“ informacija patikrinta 2026 m. gruodžio 10 d.). Tai reiškia, kad jums komandos, vėliavėlės ir išvestis gali
> keistis tarp leidimų, taikomos
> [„Microsoft Azure“ peržiūros papildomos naudojimo sąlygos](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ir gali reikėti įtraukti jūsų prenumeratą į leidžiamų sąrašą („Learn“ nurodo, kad HTTP 400 klaida su
> `optimize` reiškia „prenumerata nėra leidžiamų sąraše“). Prisekite įrankių versijas ir dar kartą perskaitykite
> `azd ai agent optimize --help` prieš pasikliaudami vėliavėle. Kiekvieno vykdymo metu **kviečiami jūsų modeliai ir
> agentas**, , todėl patiriama išlaidų.

> **Kas patikrinta šioje saugykloje.** 2026 m. gruodžio 10 d. vykdyta realiomis sąlygomis naudojant `azd` 1.40.2 ir
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (tiesiogines vėliavėles, `gpt-5.1` abiejų
> modelių, 2 kandidatus), `status`, `status --candidate`, `list`, `download`, `apply`,
> nugalėtojo diegimas iš naujo ir jo iškvietimas bei išvalymo komandos (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Tikrinta ne realiomis sąlygomis:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, o `cancel` vykdomoje užduotyje
> (atšaukus užbaigtą užduotį pateikiama klaida). Neprisijungus vykdomi testai patikrina komandas, vėliavėles ir pavyzdinius failus.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, ką keičia Agent Optimizer: (instrukcijas, įrankių aprašus, modelį) ir ko jis
  niekada nekeičia: (jūsų kodo, įrankių logikos, parametrų tipų).
- Parengti priglobtą agentą **optimizavimui** naudodami `load_config()` ir `.agent_configs/baseline/` aplanką.
- Parašyti nedidelį vertinimo duomenų rinkinį su užduočių lygio kriterijais ir vykdyti ciklą: bazinė versija, duomenų rinkinys,
  vertintojas, tikslas, kandidatai, būsena, pritaikymas arba diegimas, atsisiuntimas, atšaukimas ir sąrašas.
- Perskaityti rezultatų lentelę ir nuspręsti, ar balo padidėjimas tikras.
- Pasirinkti, ar **optimizuoti,**, **pačiam redaguoti instrukcijas** ar **vykdyti 3 pamokos vertinimą**.

---

## Būtinosios sąlygos

1. [3 pamoka](../lesson-3-agent-evals/README.md) (vertinimais) ir
   [4 pamoka](../lesson-4-agentdeployment/README.md) (įdiegėte priglobtą agentą iš šaltinio kodo).
2. „Microsoft Foundry“ projektas regione, kuriame
   [galimi priglobti agentai](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Priglobtų agentų optimizavimas galimas visuose regionuose, kuriuose veikia priglobti agentai, išskyrus „Norway East“.
3. Vaidmenys: **Foundry User** projekte (diegti, iškviesti agentą ir vykdyti optimizavimą)Projekto
   kūrimui arba modelio diegimui reikia daugiau teisių: (Owner arba Contributor ir vaidmenų priskyrimo vaidmens).
4. Projekte turi būti **`gpt-5.1` diegimas** . Šioje pamokoje jis naudojamas agentui, *vertinimo modeliui,*
   (kuris įvertina atsakymus,) ir *optimizavimo modeliui,* (kuris rašo kandidatus). Naudokite `gpt-5.1` visiems trims.
   Prieš planuodami naudoti modelį, patikrinkite [modelio naudojimo nutraukimo tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Įrankiai: Azure CLI, (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ir
   **`azure.ai.agents` 1.3.1** plėtinys (`azd extension install azure.ai.agents`), Python 3.12 ar naujesnė versija.
6. **Išlaidos.** Vieno vykdymo metu agentas vertinamas pagal
   (1 bazinę versiją ir 2 kandidatus) x 8 eilučių, o vertintojas įvertina kiekvieną atsakymą. „Learn“ įverčio formulė
   pateikta [„Agent optimizer“ išlaidų ir žetonų naudojimo informacijoje](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Nei įvertis, nei portalo rodoma suma nėra išlaidų riba. Ištrinkite sukurtus išteklius; (žr.
   [Išvalymas](#clean-up)).

> **Pirmiausia – sauga.** Vykdymo metu optimizavimo įrankis **iš tikrųjų iškviečia jūsų agento įrankius**, su
> agento teisėmis. Niekada neoptimizuokite agento, kurio įrankiai rašo, siunčia ar ištrina duomenis
> tikroje sistemoje. Šios pamokos įrankiai tik skaito išgalvotus atmintyje saugomus duomenis.

---

## 1. Ką optimizavimo įrankis daro (ir ko nedaro)

Optimizavimo įrankiui pateikiate **bazinę versiją –** (šiandien įkeliamą agento konfigūraciją), **duomenų rinkinį –**
(užduotis su patikromis), **vertintojus –** (kaip įvertinti) ir **tikslą.**. Tada jis vykdo ciklą:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Jis keičia | Jis nekeičia |
| --- | --- |
| **Instrukcijas** (`instructions.md`) | Jūsų Python kodo, sistemos ar prieglobos adapterio |
| **Įrankių aprašus** ir parametrų aprašus (`tools.json`) | Įrankių logikos, parametrų tipų, numatytųjų reikšmių ir privalomų laukų |
| **Įgūdžius** (a `skills/` aplanką; tik priglobtiems agentams, šioje pamokoje nenaudojama) | Jūsų duomenų, žinių šaltinių ar infrastruktūros |
| **Modelį** (tik jei pateiksite kitų diegimų, kurių galima ieškoti `--target-model`) | Duomenų rinkinio ir vertintojų |

Jūsų agentas iškviečia `load_config()` paleidimo metu. Kai nevyksta jokia užduotis, grąžinama bazinė versija; vykstant
užduočiai paslauga nukreipia *tą patį kodą* į kandidatą, todėl jums niekada nereikia redaguoti kodo norint jį išbandyti.

### Kokio tipo agentą pasirinkti?

„Learn“ apžvalgoje teigiama, kad **raginimų agentai** optimizuojami „Foundry“ portale, (o **Optimize**
skirtuke,) tuo tarpu **priglobti agentai** optimizuojami naudojant Azure Developer CLI. Šioje pamokoje naudojama CLI, todėl pasirinktas
nedidelis **priglobtas agentas.**. Raginimų agentų kodo keisti nereikia, o prieš pateikiant užklausą portale rodoma išlaidų sąmata.
Tai gera priežastis vėliau išbandyti portalą su raginimų agentu
([Trumpasis vadovas: raginimų agento optimizavimas](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizuoti, redaguoti rankiniu būdu ar vertinti?

| Situacija | Ką naudoti |
| --- | --- |
| Dar nežinote, ar agentas geras | Pirmiausia atlikite [3 pamokos](../lesson-3-agent-evals/README.md) vertinimą. Optimizuoti neturint patikimos bazinės versijos – pinigų švaistymas. |
| Viena aiški klaida (netinkamas tonas, trūkstama taisyklė) | Redaguokite instrukcijas patys. Tai greičiau ir nemokama. |
| Daug nedidelių trūkumų atliekant užduotis arba norite sąžiningai išbandyti kelias instrukcijų ir modelių versijas | Optimizavimo įrankis: jis išbando kiekvieną kandidatą su tuo pačiu duomenų rinkiniu. |
| Trūkumas yra įrankio kode, duomenyse arba informacijos gavime | Pataisykite kodą arba duomenis. Optimizavimo įrankis keičia tik tai, ką skaito modelis. |
| Agentas jau pasiekia beveik maksimalų įvertį | Nėra ko laimėti: „Learn“ mažesnį nei 0,03 padidėjimą laiko „triukšmu“. |

---

## 2. Pavyzdys: sąmoningai silpnas įvadinis agentas

`onboarding-agent/` yra nedidelis priglobtas agentas, sukurtas išgalvotai bendrovei („Contoso“). Jis turi tris
tik skaitomus įrankius: (kolegų paiešką, mokymosi kelio paiešką ir kontrolinio sąrašo gavimą). Jo bazinė versija sąmoningai silpna,
kad optimizavimo įrankis turėtų ką taisyti:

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

`main.py` yra visa integracija:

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

Kadangi bazinės versijos instrukcijose nurodyta „ne daugiau kaip dešimt žodžių“, agentas negali išvardyti kontrolinio sąrašo ar
pateikti veikiančio kodo, todėl kiekvienos užduoties `ground_truth` kriterijų atitiktis yra menka. Būtent šį trūkumą pašalina optimizavimo įrankis.

### Duomenų rinkinys

Duomenų rinkinį sudaro **JSONL**: formatu pateikta po vieną užduotį eilutėje; kiekviena turi unikalų `name`, `query`ir pasirenkamus užduoties lygio
`criteria` (kiekvienas yra `name` bei konkretus, patikrinamas `instruction`). Pasirinkti vertintojai vykdomi kiekvienai
užduočiai; kriterijai prideda užduočių lygio patikras.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Mokydamiesi apsiribokite 3–10 užduotimis. Įtraukite ribinius atvejus: (nežinoma tema, užduoties aprėpties neatitinkanti
užklausa), nes būtent tokiose situacijose atsiskleidžia silpnos instrukcijos.

---

## 3. Praktinė dalis

Viską vykdykite iš `lesson-9-agent-optimizer`. Naudokite **naują, unikalų agento pavadinimą**. „Foundry“ agentų
pavadinimai projekte turi būti unikalūs, todėl pakartotinai panaudojus pavadinimą sukuriama nauja to agento versija.

### 1 veiksmas. Sukurkite azd projektą ir įdiekite bazinę versiją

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

*Pastebėta: bazinė versija atsako glaustai – ne daugiau kaip dešimčia žodžių.*

> Jei `init` praneša, kad nesate prisijungę, arba bando klonuoti šabloną iš „GitHub“, vykdykite jį
> git saugykloje – (šio kurso klone,) ir bandykite dar kartą; naudojant `--debug` mums pavyko, kai
> paprasta komanda nepavyko. Mūsų aplinkoje tai buvo nepastovus prisijungimo sutrikimas, o ne dokumentuota elgsena.

### 2 veiksmas. Paleiskite optimizavimo įrankį

Paprasčiausia forma duomenų rinkinys ir vertintojai pateikiami tiesiogiai. `builtin.task_adherence` įvertina,
ar agentas atliko tai, ko prašyta; `builtin.response_completeness` kiekvieną atsakymą
eilutės `ground_truth`su tuo atsakymu – taip išryškėja pernelyg glausta bazinė versija.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Vėliavėlė | Reikšmė |
| --- | --- |
| `--dataset` | Vietinis JSONL failas arba registruotas duomenų rinkinys, pateikiamas kaip `name:version`. |
| `--evaluator` | Integruotasis arba pasirinktinis vertintojas. Norėdami pridėti daugiau, nurodykite vėliavėlę kelis kartus. |
| `--eval-model` | Modelis, kuris **įvertina** atsakymus. |
| `--optimize-model` | Modelis, kuris **rašo** kandidatus (`gpt-5.1` šiame kurse). Privaloma. |
| `--goal` | `improve_quality` (numatytoji reikšmė) arba `reduce_cost`. |
| `--max-candidates` | Kiek kandidatų sugeneruoti. „Learn“: 2 kandidatai užtrunka maždaug 5–10 minučių; numatytoji reikšmė – 5. |
| `--target-model` | Kiti diegimai, kurių galima ieškoti kaip aptarnaujančio modelio. Naudokite kartu su `--goal reduce_cost`. Modelis, sutampantis su dabartiniu agento modeliu, atmetamas. |
| `--no-wait` | Pateikia užklausą ir grąžina operacijos ID, nelaukdamas jos pabaigos. |

> `azd` 1.40.2 versijoje su `azure.ai.agents` 1.3.1 **atmetamas pasenęs agentas `eval.yaml`**. Jei jūsų
> senesniuose užrašuose tai minima, sukurkite vertinimą naudodami `azd ai eval init` (žr.
> [Vertinimo duomenų rinkinio ir vertintojų kūrimas](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ir perduokite `--eval <name>`, arba naudokite `--config` su optimizavimo užklausos failu.

### 3 veiksmas. Stebėkite vykdymą

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

2 kandidatų vertinimas pagal 8 užduotis trunka maždaug 8–16 minučių. Kandidato būsena gali būti rodoma kaip `-`
jei paieška užstringa prieš baigiant tikrinimą; vykdymas vis tiek sėkmingai užbaigiamas.

### 4 veiksmas. Peržiūrėkite kandidatą

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5 veiksmas. Pritaikykite laimėtoją, peržiūrėkite skirtumus ir įdiekite iš naujo

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` įrašo kandidatą į `.agent_configs/<candidate-id>/` ir `azd deploy` jį išsiunčia.
`azd ai agent optimize deploy --candidate <candidate-id>` sukuria versiją tiesiogiai per
API, nepakeisdama jūsų failų. „Learn“ rekomenduoja pirmiausia naudoti `apply` o tada `deploy` viskam, kas daugiau nei greitas
bandymas, nes tada pakeitimą galima peržiūrėti ir saugoti versijų valdymo sistemoje.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6 veiksmas. Palyginkite bazinę ir optimizuotą versijas

Dar kartą iškvieskite agentą su tuo pačiu klausimu ir palyginkite atsakymą su 1 veiksmu.

### 7 veiksmas. Tvarkykite vykdymus

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` veikia tik tada, kai užduotis laukia eilėje arba vykdoma. `download` gauna failą, kuriame kandidatas
deklaruoja (pavyzdžiui, pėdsakų analizės ataskaitą); failų kelius gaukite iš
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Perskaitykite rezultatus

Tikras vykdymas iš tikrinimo (8 užduotys, 2 vertintojai, `--max-candidates 2`, maždaug 16 minučių):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kaip tai suprasti:

- Rezultatas yra sudėtinis rodiklis nuo 0,0 iki 1,0. Learn mažesnius nei 0,03 prieaugius laiko triukšmu. Šis prieaugis
  (+0.28) didelis, tačiau jis apskaičiuotas pagal **8 užduotis**, todėl laikykite tai signalu, o ne įrodymu.
- **Kaina už užduotį** yra svarbi. Laimėjęs variantas vienai užduočiai kainuoja maždaug 2,7 karto daugiau nei bazinis variantas.
- **Prieš diegdami peržiūrėkite pakeitimus.** laimėjusios instrukcijos išaugo nuo vienos eilutės iki maždaug 66
  ir įtraukė iš duomenų rinkinio paimtus vardus bei atsakymus. Tai yra **per didelis prisitaikymas prie testavimo duomenų**.
  Dar kartą įvertinkite pritaikytą agentą pagal užduotis, kurių optimizatorius nematė (atskirą failą arba pagal 3 pamokos
  vertinimą) prieš jį paleisdami.
- Jei visų kandidatų rezultatai prastesni už bazinio varianto, nediekite. Tai tinkamas rezultatas.
- Jei bazinio varianto rezultatas jau yra 1,0, darbas sustabdomas anksčiau („visi kandidatai jau gauna
  maksimalų įvertinimą“). Tai parodė du patvirtinimo paleidimai: kai bazinis variantas jau atitinka vertinimo kriterijus,
  optimizatorius neturi ko patobulinti, todėl apsunkinkite duomenų rinkinį arba praleiskite optimizavimą.

Praktinės patvirtinimo išvados:

- `builtin.task_adherence` vien tik šis variantas lakoniškam baziniam variantui skyrė 1,0, nes agentas laikėsi savo
  instrukcijos. Pridėjus `builtin.response_completeness` ir `ground_truth` kiekvienai eilutei, buvo
  atskleista silpnoji vieta. Rinkitės vertintuvus, kurie matuoja tai, ką norite patobulinti.
- Atsisiųstuose kiekvienos užduoties rezultatuose teisėjo paaiškinimuose nebuvo nurodyta užduoties lygmens
  `criteria`, todėl nepasikliaukite vien jais; naudokite `ground_truth` ir vertintuvus.
- Vieno paleidimo kandidatas, kuriame buvo tik įrankiai, gavo mažesnį įvertinimą nei bazinis variantas. Kandidatai gali būti prastesni.
- `apply` sukuria `.agent_configs/<candidate>/`, atsarginį `baseline_opt_<job>` aplanką ir nustato
  `OPTIMIZATION_CANDIDATE_ID` po paslauga `env` faile `azure.yaml`– taip
  `load_config()` po to parenka kandidatą `azd deploy <service-name>`.
- CLI perrašo `metadata.yaml` naudodamas raktą `tool_file` (vienaskaita).
- `azd ai agent init` įrašė jūsų projekto galinį tašką į `azure.yaml`; neįtraukite šio failo į versijų valdymą.

---

## Išvalymas

Optimizatoriaus paleidimai jūsų projekte palieka išteklių. Baigę juos pašalinkite:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Paleiskite jį iš azd projekto aplanko. `<service-name>` yra raktas, esantis `services:` faile `azure.yaml`,
jis gali skirtis nuo įdiegto agento `name:`. azd atmeta agento pavadinimą, kuris nėra ir
paslaugos pavadinimas. Palikite `--force` po to, kai agentas jau panaudotas: be jo paslauga gali atsakyti
HTTP 409, nes seansai neleidžia ištrinti.

Sukuriamas ne tik agentas. Kiekviena užduotis taip pat užregistruoja vieną **vertinimą**
(`agent_optimization_eval_...`), vieną `opt-inline-...` **duomenų rinkinį**, ir po vieną `eval-data-<timestamp>`
duomenų rinkinį kiekvienam vertinimo paleidimui. Šios pamokos patvirtinimo metu po trijų užduočių liko 3 vertinimai ir
43 duomenų rinkiniai (40 vertinimo paleidimų). Vertinimo komandos pateikiamos iš `azure.ai.evaluations`
plėtinio, o duomenų rinkinių komandos – iš atskiro `azure.ai.dataset` plėtinio. Abu yra
**beta versijos**, ir `microsoft.foundry` pakete jų nėra. Įdiekite juos, o tada pašalinkite
likusius išteklius iš azd projekto aplanko:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Ištrynus vertinimą pašalinami jo paleidimai, bet ne duomenų rinkiniai, todėl ištrinkite abu. Prefiksas `eval-data-`
taip pat naudojamas duomenų rinkiniams, kuriuos palieka kitos `azd ai eval` darbo eigos, pavyzdžiui,
[13 pamokoje](../lesson-13-agent-cicd/README.md), todėl prieš trindami pagal prefiksą atidarykite duomenų rinkinį ir patikrinkite jo įrašus bei sukūrimo
laiką. 1.3.1 versijoje nėra `optimize delete` komandos, todėl užduotys lieka
`optimize list` istorijoje.

---

## Trikčių šalinimas

| Požymis | Tikėtina priežastis | Sprendimas |
| --- | --- | --- |
| `optimize` grąžina HTTP 400 | Prenumerata neleidžiama peržiūros versijai | Paprašykite „Microsoft“ kontaktinio asmens suteikti prieigą (Learn). |
| `legacy optimization/eval configuration is not supported` | Senasis agentas `eval.yaml` arba `--config` failas su aukščiausio lygio `agent` raktu | Naudokite vėliavėles, `--eval`arba naujausią optimizavimo užklausos failą. |
| `a dataset is required` / `at least one evaluator is required` | Trūksta `--dataset` arba `--evaluator` | Nurodykite abu. |
| `optimization_model ... required` | Nėra `--optimize-model` | Nurodykite įdiegtą `gpt-5.1` modelį. |
| Paleidžiant nerasta konfigūracijos | `.agent_configs/baseline` neįdiegtas | Laikykite aplanką greta `main.py` ir neįtraukite į `.agentignore`. |
| Užduotis užstrigo | Paslaugos problema | `azd ai agent optimize cancel <operation-id>` ir bandykite dar kartą. |
| HTTP 429 | Bendra modelio kvota | Palaukite ir bandykite dar kartą; naudokite mažiau eilučių ir kandidatų. |

---

## Šaltiniai

- [Kas yra agentų optimizatorius?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Paruoškite agentą optimizavimui](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizuokite agento instrukcijas, įgūdžius, įrankius ir modelius](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Sukurkite vertinimo duomenų rinkinį ir vertintuvus](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agentų optimizatoriaus kaina ir žetonų naudojimas](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Trumpas vadovas: priglobto agento optimizavimas](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Tolesni veiksmai

- Grįžti į [3 pamoka: agentų vertinimai](../lesson-3-agent-evals/README.md) ir kurti geresnius vertintuvus.
- Toliau – [12 pamoka: stebėsena gamybinėje aplinkoje](../lesson-12-production-monitoring/README.md) ir stebėkite optimizuotą agentą gamybinėje aplinkoje.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->