# Pamoka 9: Optimizuokite savo agentą naudodami „Agent Optimizer“ (peržiūra)

Pamokoje [Pamokoje 3](../lesson-3-agent-evals/README.md) išmatavote agentą. Dabar leiskite „Microsoft“
Foundry **jį patobulinti už jus**. „ **agentų optimizavimo priemonė** vykdo jūsų agentą su nedideliu testų rinkiniu,
įvertina atsakymus, pasiūlo geresnes konfigūracijas, įvertina ir jas bei nurodo, kuri laimėjo.
Peržiūrėkite laimėtoją, pritaikykite jį ir įdiekite iš naujo.

> **Peržiūra.** Agentų optimizavimo priemonė ir `azd ai agent optimize` komanda yra **peržiūros**
> („Microsoft Learn“ patikrinta 2026 m. gruodžio 10 d.). Tai reiškia, kad komandos, vėliavėlės ir išvestis gali
> keistis išleidžiant naujas versijas, taikomos
> [„Microsoft Azure“ peržiūrų papildomos naudojimo sąlygos](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ir jūsų prenumeratai gali reikėti leidimo naudoti šią funkciją („Learn“ nurodo HTTP 400 klaidą vykdant
> `optimize` kaip „prenumerata neįtraukta į leidžiamų prenumeratų sąrašą“). Užfiksuokite įrankių versijas ir dar kartą perskaitykite
> `azd ai agent optimize --help` prieš pasikliaudami vėliavėle. Kiekvienas vykdymas **iškviečia jūsų modelius ir
> agentą**, todėl patiriama išlaidų.

> **Kas patikrinta šioje saugykloje.** Tiesiogiai patikrinta 2026 m. gruodžio 10 d. naudojant `azd` 1.40.2 ir
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (tiesiogines vėliavėles, `gpt-5.1` abiem
> modeliams, 2 kandidatus), `status`, `status --candidate`, `list`, `download`, `apply`, laimėtojo pakartotinį diegimą ir iškvietimą
> bei valymo komandas (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Tiesiogiai nepatikrinta:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ir `cancel` vykdomai užduočiai
> (atšaukus užbaigtą užduotį pateikiama klaida). Neprisijungus vykdomi testai patikrina komandas, vėliavėles ir pavyzdinius failus.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, ką keičia agentų optimizavimo priemonė (instrukcijas, įrankių aprašus, modelį) ir ko ji
  niekada nekeičia (jūsų kodo, įrankių logikos, parametrų tipų).
- Paruošti talpinamą agentą **optimizavimui** su `load_config()` ir `.agent_configs/baseline/` aplanku.
- Parašyti nedidelį vertinimo duomenų rinkinį su užduočių lygmens kriterijais ir vykdyti ciklą: bazinė versija, duomenų rinkinys,
  vertintojas, tikslas, kandidatai, būsena, taikymas arba diegimas, atsisiuntimas, atšaukimas ir sąrašas.
- Perskaityti rezultatų lentelę ir nuspręsti, ar balo padidėjimas tikras.
- Pasirinkti, ar **optimizuoti,**, **pačiam redaguoti instrukcijas** ar **vykdyti Pamokos 3 vertinimą**.

---

## Būtinosios sąlygos

1. [Pamoka 3](../lesson-3-agent-evals/README.md) (vertinimai) ir
   [Pamoka 4](../lesson-4-agentdeployment/README.md) (įdiegėte talpinamą agentą iš šaltinio kodo).
2. „Microsoft Foundry“ projektas regione, kuriame
   [galima naudoti talpinamus agentus](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Talpinamų agentų optimizavimas prieinamas visur, kur prieinami talpinami agentai, išskyrus Norway East.
3. Vaidmenys: **Foundry User** projekte (norint įdiegti, iškviesti ir vykdyti optimizavimą). Norint sukurti
   projektą arba modelio diegimą, reikia aukštesnio vaidmens: (Owner arba Contributor ir vaidmens, suteikiančio teises priskirti vaidmenis).
4. Projekte turi būti **`gpt-5.1` diegimas** . Šioje pamokoje jis naudojamas agentui, *vertinimo modeliui*
   (atsakymams įvertinti) ir *optimizavimo modeliui* (kandidatams parengti). Visiems trims naudokite `gpt-5.1` .
   Prieš pasirinkdami modelį, patikrinkite [modelio eksploatavimo nutraukimo tvarkaraštį](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   .
5. Įrankiai: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ir
   **`azure.ai.agents` 1.3.1** plėtinys (`azd extension install azure.ai.agents`), Python 3.12 arba naujesnė versija.
6. **Išlaidos.** Vieno vykdymo metu agentas vertinamas su 8 užduotimis, 1 vertintoju ir 2 kandidatais:
   (1 bazinė versija + 2 kandidatai) × 8 eilučių, o vertintojas įvertina kiekvieną atsakymą. „Learn“ sąnaudų apskaičiavimo formulė
   pateikta skiltyje [Agentų optimizavimo priemonės sąnaudos ir žetonų naudojimas](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ne sąnaudų įvertis, nei portalo rodoma suma nėra išlaidų limitas. Ištrinkite sukurtus išteklius; (žr.
   [Valymas](#clean-up)).

> **Pirmiausia – sauga.** Vykdymo metu optimizavimo priemonė **iš tikrųjų iškviečia jūsų agento įrankius**, naudodama
> agento teises. Niekada neoptimizuokite agento, kurio įrankiai įrašo, siunčia arba ištrina duomenis
> tikroje sistemoje. Šioje pamokoje naudojami įrankiai skaito tik išgalvotus atmintyje laikomus duomenis.

---

## 1. Ką daro optimizavimo priemonė (ir ko nedaro)

Optimizavimo priemonei pateikiate **bazinę versiją** (konfigūraciją, kurią agentas įkelia dabar), **duomenų rinkinį**
(užduotis su patikromis), **vertintojus** (vertinimo būdą) ir **tikslą**. Tada ji vykdo ciklą:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Ji keičia | Ji nekeičia |
| --- | --- |
| **Instrukcijas** (`instructions.md`) | Jūsų Python kodo, sistemos arba talpinimo adapterio |
| **Įrankių aprašus** ir parametrų aprašus (`tools.json`) | Įrankių logikos, parametrų tipų, numatytųjų reikšmių ir privalomų laukų |
| **Įgūdžius** („ `skills/` aplanką (tik talpinamiems agentams; šioje pamokoje nenaudojamas)) | Jūsų duomenų, žinių šaltinių arba infrastruktūros |
| **Modelį** (tik jei nurodysite kitus diegimus, kurių galima ieškoti `--target-model`) | Duomenų rinkinio ir vertintojų |

Agentas iškviečia `load_config()` paleidimo metu. Jei nevykdoma jokia užduotis, grąžinama bazinė versija; vykdymo metu
paslauga nukreipia *tą patį kodą* į kandidatą, todėl norint jį išbandyti kodo redaguoti nereikia.

### Kokio tipo agentą pasirinkti?

„Learn“ apžvalgoje teigiama, kad **raginimų agentai** optimizuojami „Foundry“ portale, (o **Optimize**
skirtuke) ; **talpinami agentai** optimizuojami naudojant Azure Developer CLI. Šioje pamokoje naudojama CLI, todėl pasirinktas tikslas yra
nedidelis **talpinamas agentas**. Raginimų agentų kodo keisti nereikia, o prieš pateikiant užklausą portale rodomas sąnaudų įvertis.
Tai gera priežastis vėliau išbandyti portalą su raginimų agentu
([Trumpasis vadovas: raginimų agento optimizavimas](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimizuoti, redaguoti rankiniu būdu ar vertinti?

| Situacija | Naudokite |
| --- | --- |
| Dar nežinote, ar agentas geras | Pirmiausia atlikite [Pamokos 3](../lesson-3-agent-evals/README.md) vertinimą. Optimizuojant be patikimos bazinės versijos švaistomi pinigai. |
| Viena aiški klaida (netinkamas tonas, trūkstama taisyklė) | Redaguokite instrukcijas patys. Taip greičiau ir nemokamai. |
| Daug nedidelių trūkumų atliekant įvairias užduotis arba norite sąžiningai išbandyti kelis perrašymo variantus ir modelius | Optimizavimo priemonę: ji išbando kiekvieną kandidatą su tuo pačiu duomenų rinkiniu. |
| Trūkumas yra įrankio kode, duomenyse arba informacijos gavime | Pataisykite kodą arba duomenis. Optimizavimo priemonė keičia tik tai, ką skaito modelis. |
| Agentas jau gauna beveik maksimalų įvertinimą | Nėra ko pagerinti: „Learn“ mažesnius nei 0,03 prieaugius laiko „triukšmu“. |

---

## 2. Pavyzdys: sąmoningai silpnas įvedimo į darbą agentas

`onboarding-agent/` yra nedidelis išgalvotos įmonės talpinamas agentas („Contoso“). Jame yra trys
tik skaitymo įrankiai (bendradarbių paieška, mokymosi kelio paieška, kontrolinio sąrašo gavimas). Jo bazinė versija sąmoningai silpna,
kad optimizavimo priemonė turėtų ką taisyti:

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

Kadangi bazinės versijos instrukcijose nurodyta „dešimt žodžių arba mažiau“, agentas negali pateikti kontrolinio sąrašo arba
grąžinti veikiančio kodo, todėl kiekvienos užduoties `ground_truth` kriterijų įvykdymas yra menkas. Būtent šį trūkumą pašalina optimizavimo priemonė.

### Duomenų rinkinys

Duomenų rinkinys yra **JSONL**: failas, kuriame kiekvienoje eilutėje pateikiama viena užduotis su unikaliu `name`, `query`ir pasirenkamais užduoties lygmens
`criteria` (– kiekvienas yra `name` ir konkretus, patikrinamas `instruction`). Pasirinkti vertintojai vykdomi su kiekviena
užduotimi; kriterijai papildo jas kiekvienos užduoties patikromis.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Mokantis rinkinyje turėtų būti 3–10 užduočių. Įtraukite kraštinius atvejus: (nežinomą temą, ne pagal paskirtį pateiktą
užklausą), nes būtent tokiose situacijose atsiskleidžia silpnos instrukcijos.

---

## 3. Praktinė dalis

Viską vykdykite iš `lesson-9-agent-optimizer`. Naudokite **naują, unikalų agento pavadinimą**. „Foundry“ agentai
projekte yra unikalūs pagal pavadinimą, todėl pakartotinai naudojant pavadinimą sukuriama nauja to agento versija.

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

*Pastebėta: bazinė versija atsako glaustai – dešimčia ar mažiau žodžių.*

> Jei `init` nurodo, kad nesate prisijungę, arba bando klonuoti šabloną iš „GitHub“, paleiskite jį
> git saugykloje (šių kursų saugyklos klone) ir bandykite dar kartą; naudojant `--debug` mums pavyko, nors
> paprasta komanda nepavyko. Mūsų aplinkoje tai buvo nepastovus prisijungimo sutrikimas, o ne dokumentuota elgsena.

### 2 veiksmas. Vykdykite optimizavimo priemonę

Paprasčiausiu atveju duomenų rinkinys ir vertintojai perduodami tiesiogiai. `builtin.task_adherence` įvertina,
ar agentas atliko tai, ko buvo prašyta; `builtin.response_completeness` kiekvieną atsakymą lygina su
eilutės `ground_truth`kriterijais, kurie atskleidžia pernelyg glaustą bazinės versijos atsakymą.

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
| `--dataset` | Vietinis JSONL failas arba registruotas duomenų rinkinys, nurodomas kaip `name:version`. |
| `--evaluator` | Integruotas arba pasirinktinis vertintojas. Kartokite vėliavėlę, jei norite pridėti daugiau vertintojų. |
| `--eval-model` | Modelis, kuris **vertina** atsakymus. |
| `--optimize-model` | Modelis, kuris **kuria** kandidatus (`gpt-5.1` šiame kurse). Privaloma. |
| `--goal` | `improve_quality` (numatytasis) arba `reduce_cost`. |
| `--max-candidates` | Kiek kandidatų sukurti. „Learn“ nurodo, kad 2 kandidatai užtrunka apie 5–10 minučių; numatytoji reikšmė yra 5. |
| `--target-model` | Kiti diegimai, kurių galima ieškoti kaip aptarnavimo modelio. Naudokite kartu su `--goal reduce_cost`. Modelis, sutampantis su dabartiniu agento modeliu, pašalinamas. |
| `--no-wait` | Pateikite užklausą ir grąžinkite operacijos ID, užuot laukę. |

> `azd` 1.40.2 versijoje naudojant `azure.ai.agents` 1.3.1 **atmetamas senasis agentas `eval.yaml`**. Jei jūsų
> senesnėse pastabose tai minima, sukurkite vertinimą naudodami `azd ai eval init` (žr.
> [Vertinimo duomenų rinkinio ir vertintojų kūrimas](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ir perduokite `--eval <name>`, arba naudokite `--config` kartu su optimizavimo užklausos failu.

### 3 veiksmas. Stebėkite vykdymą

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Vykdant 2 kandidatų optimizavimą su 8 užduotimis, tai užtrunka apie 8–16 minučių. Jei paieška sustoja dar nebaigus tikrinimo, kandidato būsena gali būti `-`
, tačiau vykdymas vis tiek sėkmingai užbaigiamas.

### 4 veiksmas. Peržiūrėkite kandidatą

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5 veiksmas. Pritaikykite laimėtoją, peržiūrėkite pakeitimų skirtumą ir įdiekite iš naujo

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` įrašo kandidatą į `.agent_configs/<candidate-id>/` ir `azd deploy` jį įdiegia.
`azd ai agent optimize deploy --candidate <candidate-id>` sukuria versiją tiesiogiai per
API neliesdama jūsų failų. „Learn“ rekomenduoja naudoti `apply` ir tada `deploy` viskam, kas nėra greitas
bandymas, nes tuomet pakeitimą galima peržiūrėti ir jis įtraukiamas į šaltinio valdymą.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6 veiksmas. Palyginkite bazinę ir optimizuotą versijas

Dar kartą iškvieskite agentą pateikę tą patį klausimą ir palyginkite atsakymą su 1 veiksmo rezultatu.

### 7 veiksmas. Tvarkykite vykdymus

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` veikia tik tada, kai užduotis yra eilėje arba vykdoma. `download` atsisiunčia kandidato deklaruojamą failą
pavyzdžiui, (pėdsako analizės ataskaitą); failų kelius gaukite iš
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Rezultatų skaitymas

Tikrasis vykdymas iš patikros (8 užduotys, 2 vertintojai, `--max-candidates 2`apie 16 minučių):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Kaip skaityti rezultatus:

- Rezultatas yra sudėtinis, nuo 0,0 iki 1,0. „Learn“ mažesnį nei 0,03 prieaugį laiko triukšmu. Šis prieaugis
  (+0.28) yra didelis, tačiau apskaičiuotas pagal **8 užduotis**, todėl laikykite jį signalu, o ne įrodymu.
- **Vienos užduoties kaina** svarbi. Laimėtojas vienai užduočiai kainuoja maždaug 2,7 karto daugiau nei bazinis variantas.
- **Prieš diegdami peržiūrėkite pakeitimus.** Laimėjusi instrukcija išaugo nuo vienos eilutės iki maždaug 66 eilučių
  ir joje buvo cituojami iš duomenų rinkinio paimti pavadinimai bei atsakymai. Tai yra **persimokymas pagal jūsų testavimo rinkinį**.
  Iš naujo išbandykite pritaikytą agentą su užduotimis, kurių optimizatorius nematė (su atidėtu failu arba „Lesson 3“
  vertinimu) prieš jį išleisdami.
- Jei visi kandidatai įvertinti prasčiau už bazinį variantą, nediekite. Tai tinkamas rezultatas.
- Jei bazinis variantas jau įvertintas 1,0, užduotis sustabdoma anksčiau („visi kandidatai jau surenka
  maksimalų įvertinimą“). Tai parodė du patvirtinimo bandymai: jei bazinis variantas jau atitinka vertintojo reikalavimus
  optimizatorius neturi ko pagerinti, todėl apsunkinkite duomenų rinkinį arba atsisakykite optimizavimo.

Praktinės patvirtinimo bandymų išvados:

- `builtin.task_adherence` vienas pats įvertino trumpą bazinį variantą 1,0, nes agentas laikėsi savo
  instrukcijos. Pridėjus `builtin.response_completeness` ir po vieną `ground_truth` kiekvienai eilutei, išryškėjo
  silpnoji vieta. Rinkitės vertintojus, kurie matuoja tai, ką norite pagerinti.
- Atsisiųstuose kiekvienos užduoties rezultatuose vertintojo paaiškinimuose nebuvo nurodytas užduoties lygio
  `criteria`, todėl nepasikliaukite vien jais; naudokite `ground_truth` ir vertintojus.
- Vieno bandymo kandidatas, kuriame buvo tik įrankiai, surinko mažiau balų nei bazinis variantas. Kandidatų rezultatai gali būti prastesni.
- `apply` įrašo `.agent_configs/<candidate>/`, atsarginį aplanką ir nustato `baseline_opt_<job>` po tarnyba
  `OPTIMIZATION_CANDIDATE_ID` aplanke `env` — taip `azure.yaml`parenka kandidatą po
  `load_config()` . `azd deploy <service-name>`.
- CLI perrašo `metadata.yaml` naudodamas raktą `tool_file` (vienaskaitos).
- `azd ai agent init` įrašė jūsų projekto galinį tašką į `azure.yaml`; neįtraukite šio failo į versijų valdymą.

---

## Išvalymas

Po optimizatoriaus paleidimų jūsų projekte lieka išteklių. Baigę juos ištrinkite:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Paleiskite jį iš azd projekto aplanko. `<service-name>` yra raktas, esantis po `services:` skiltyje `azure.yaml`,
kuris gali skirtis nuo įdiegto agento `name:`. azd atmeta agento pavadinimą, jei jis nėra ir
tarnybos pavadinimas. Išsaugokite `--force` po to, kai agentas buvo iškviestas: be jo tarnyba gali atsakyti
HTTP 409, nes seansai neleidžia ištrinti.

Sukuriamas ne tik agentas. Kiekviena užduotis taip pat užregistruoja **vertinimą**
(`agent_optimization_eval_...`), vieną `opt-inline-...` **duomenų rinkinį**, ir vieną `eval-data-<timestamp>`
duomenų rinkinį kiekvienam vertinimo paleidimui. Šios pamokos patvirtinimo bandymuose po trijų užduočių liko 3 vertinimai ir
43 duomenų rinkiniai (40 vertinimo paleidimų). Vertinimo komandos pateikiamos iš `azure.ai.evaluations`
plėtinio, o duomenų rinkinių komandos – iš atskiro `azure.ai.dataset` plėtinio. Abu jie yra
**beta versijos**, ir `microsoft.foundry` paketas jų neturi. Įdiekite juos, tada ištrinkite
likučius iš azd projekto aplanko:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Ištrynus vertinimą, jo paleidimai pašalinami, bet duomenų rinkiniai lieka, todėl ištrinkite abu. Priešdėlis `eval-data-`
taip pat naudojamas kitų `azd ai eval` darbo eigų paliktiems duomenų rinkiniams, pavyzdžiui,
[„Lesson 13“](../lesson-13-agent-cicd/README.md), todėl prieš ištrindami pagal priešdėlį atidarykite duomenų rinkinį ir patikrinkite jo eilutes bei sukūrimo
laiką. 1.3.1 versijoje nėra `optimize delete` komandos, todėl užduotys lieka
`optimize list` istorijoje.

---

## Trikčių šalinimas

| Požymis | Tikėtina priežastis | Sprendimas |
| --- | --- | --- |
| `optimize` pateikia HTTP 400 | Prenumerata neleidžiama peržiūros versijai | Paprašykite „Microsoft“ kontaktinio asmens suteikti prieigą („Learn“). |
| `legacy optimization/eval configuration is not supported` | Senasis agentas `eval.yaml` arba `--config` failas, kurio aukščiausio lygio `agent` raktas | Naudokite vėliavėles, `--eval`arba dabartinį optimizavimo užklausos failą. |
| `a dataset is required` / `at least one evaluator is required` | Trūksta `--dataset` arba `--evaluator` | Nurodykite abu. |
| `optimization_model ... required` | Nėra `--optimize-model` | Nurodykite įdiegtą `gpt-5.1` modelį. |
| Paleidžiant nerasta konfigūracijos | `.agent_configs/baseline` neįdiegtas | Laikykite aplanką šalia `main.py` ir už `.agentignore`. |
| Užduotis užstrigo | Tarnybos problema | `azd ai agent optimize cancel <operation-id>` ir bandykite dar kartą. |
| HTTP 429 | Bendra modelio kvota | Palaukite ir bandykite dar kartą; naudokite mažiau eilučių ir kandidatų. |

---

## Šaltiniai

- [Kas yra agentų optimizatorius?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Paruoškite agentą optimizavimui](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizuokite agento instrukcijas, įgūdžius, įrankius ir modelius](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Sukurkite vertinimo duomenų rinkinį ir vertintojus](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agentų optimizatoriaus kaina ir žetonų naudojimas](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Trumpasis vadovas: priglobto agento optimizavimas](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Tolesni veiksmai

- Grįžti į [„Lesson 3: Agent evaluations“](../lesson-3-agent-evals/README.md) ir sukurti geresnius vertintojus.
- Pereiti prie [„Lesson 12: Production monitoring“](../lesson-12-production-monitoring/README.md) ir stebėti optimizuotą agentą gamybinėje aplinkoje.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->