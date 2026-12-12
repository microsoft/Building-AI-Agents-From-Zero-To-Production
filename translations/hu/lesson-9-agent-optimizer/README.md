# 9. lecke: Optimalizáld az ügynöködet az Agent Optimizerrel (előzetes verzió)

A [3. leckében](../lesson-3-agent-evals/README.md) megmérted egy ügynök teljesítményét. Most hagyd, hogy a Microsoft
Foundry **optimalizálja helyetted**. Az **ügynökoptimalizáló** egy kis tesztkészleten futtatja az ügynöködet,
pontozza a válaszokat, jobb konfigurációkat javasol, azokat is pontozza, majd megmondja, melyik lett a nyertes.
Átnézed a nyertest, alkalmazod, majd újra üzembe helyezed.

> **Előzetes verzió.** Az ügynökoptimalizáló és a `azd ai agent optimize` parancs **előzetes verzióban van**
> (A Microsoft Learn 2026. december 10-én ellenőrizte). Ez azt jelenti, hogy a parancsok, jelzők és kimenetek
> kiadásonként változhatnak, a
> [A Microsoft Azure előzetes verzióira vonatkozó kiegészítő használati feltételek](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> érvényesek, és előfordulhat, hogy engedélyezni kell az előfizetésedet (A Learn HTTP 400-as hibát jelez a következőnél:
> `optimize` „az előfizetés nincs az engedélyezési listán”). Rögzítsd az eszközverziókat, és olvasd el újra a dokumentációt
> `azd ai agent optimize --help` mielőtt egy jelzőre támaszkodnál. Minden futtatás **meghívja a modelleidet és az
> ügynöködet,**, ezért díjköteles.

> **Mit ellenőriztünk ebben a tárházban.** 2026. december 10-én éles környezetben futtatva a `azd` 1.40.2-es és
> `azure.ai.agents` 1.3.1-es verzióval: init, deploy, invoke, `optimize` (közvetlen jelzők, `gpt-5.1` mindkét
> modellhez, 2 jelölt), `status`, `status --candidate`, `list`, `download`, `apply`, a nyertes újbóli üzembe helyezése és meghívása, valamint a törlési parancsok
> újbóli üzembe helyezése, majd a nyertes meghívása, valamint a törlési parancsok (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Nem ellenőriztük éles környezetben:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, és a `cancel` futó feladatokon
> (a befejezett feladat megszakítása hibát jelez). Az offline tesztek a parancsokat, jelzőket és mintafájlokat ellenőrzik.

## Tanulási célok

A lecke végére képes leszel:

- Elmagyarázni, mit módosít az ügynökoptimalizáló (az utasításokon, az eszközleírásokon és a modellen,) és mit
  nem módosít soha (a kódodon, az eszközlogikán és a paramétertípusokon).
- Optimalizálásra felkészíteni egy üzemeltetett ügynököt **az optimalizálóhoz** egy `load_config()` és egy `.agent_configs/baseline/` mappával.
- Apró értékelési adatkészletet írni feladatszintű kritériumokkal, és végigfuttatni a folyamatot: alapállapot, adatkészlet,
  értékelő, cél, jelöltek, állapot, alkalmazás vagy üzembe helyezés, letöltés, megszakítás és listázás.
- Elolvasni az eredménytáblázatot, és eldönteni, hogy valós-e a pontszám növekedése.
- Választani az **optimalizálás,**, **az utasítások saját kezű szerkesztése** és egy **3. leckében bemutatott értékelés futtatása**.

---

## Előfeltételek

1. [3. lecke](../lesson-3-agent-evals/README.md) (értékelései) és
   [4. lecke](../lesson-4-agentdeployment/README.md) (a forráskódból üzembe helyeztél egy üzemeltetett ügynököt).
2. Microsoft Foundry-projekt olyan régióban, ahol
   [elérhetők az üzemeltetett ügynökök](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Az üzemeltetett ügynökök optimalizálása minden olyan helyen elérhető, ahol az üzemeltetett ügynökök is, kivéve a Norway East régiót.
3. Szerepkörök: **Foundry User** a projekten (üzembe helyezéshez, meghíváshoz és optimalizálások futtatásához). Egy
   projekt vagy modelltelepítés létrehozásához ennél magasabb szintű jogosultság szükséges: (Owner, vagy Contributor és egy szerepkör-hozzárendelési szerepkör).
4. Egy **`gpt-5.1` telepítés** a projektben. Ebben a leckében ezt használjuk az ügynökhöz, az *értékelő modell*
   (pontozza a válaszokat,) az *optimalizáló modell* (pedig jelölteket készít). Mindháromhoz ezt használd: `gpt-5.1` mindháromhoz ezt használd.
   Ellenőrizd a [modellek kivezetési ütemtervét,](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   mielőtt egy modellre alapoznád a terveidet.
5. Eszközök: Azure CLI, (`az login`), **Azure Developer CLI (`azd`) 1.40.2** és a
   **`azure.ai.agents` 1.3.1** bővítmény (`azd extension install azure.ai.agents`), Python 3.12 vagy újabb.
6. **Költség.** Egy 8 feladatot, 1 értékelőt és 2 jelöltet használó futtatás során az ügynök értékelése
   (1 alapállapoton + 2 jelölten) x 8 soron történik, a bíró pedig minden választ pontoz. A Learn becslési képlete
   itt található: [Az ügynökoptimalizáló költsége és tokenhasználata](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Sem a becslés, sem a portálon megjelenő összeg nem költési korlát. Töröld, amit létrehozol; (lásd:
   [Tisztítás](#clean-up)).

> **Első a biztonság.** Futtatás közben az optimalizáló **élesben hívja meg az ügynök eszközeit,**, az
> ügynök jogosultságaival. Soha ne optimalizálj olyan ügynököt, amelynek eszközei írnak, küldenek vagy törölnek valamit egy
> éles rendszerben. A leckében használt eszközök csak kitalált, memóriában tárolt adatokat olvasnak be.

---

## 1. Mit csinál az optimalizáló (és mit nem)

Az optimalizálónak megadsz egy **alapállapotot,** (az ügynököd által jelenleg betöltött konfigurációt,)egy **adatkészletet,**
(ellenőrzésekkel ellátott feladatokat,), **értékelőket,** (a pontozás módját,) valamint egy **célt.**. Ezután ismétlődő ciklust futtat:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Ezt módosítja | Ezt nem módosítja |
| --- | --- |
| **Utasítások** (`instructions.md`) | A Python-kódod, a keretrendszered vagy a tárhelyadaptered |
| **Eszközleírások** és paraméterleírások (`tools.json`) | Eszközlogika, paramétertípusok, alapértelmezett értékek és kötelező mezők |
| **Készségek** (egy `skills/` mappa (csak üzemeltetett ügynököknél; ebben a leckében nem használjuk)) | Adataid, tudásforrásaid vagy infrastruktúrád |
| **Modell** (csak akkor, ha más telepítéseket is megadsz neki, amelyek közül választhat `--target-model`) | Az adatkészlet és az értékelők |

Az ügynököd a következőt hívja meg: `load_config()` indításkor. Aktív futtatás nélkül az alapállapotot adja vissza; egy
futtatás alatt a szolgáltatás a *ugyanazt a kódot* egy jelöltre irányítja, ezért a kipróbálásához soha nem kell módosítanod a kódot.

### Milyen típusú ügynököt használj?

A Learn áttekintője szerint a **promptügynökök** a Foundry-portálról optimalizálhatók: (a **Optimize**
lapon,) míg az **üzemeltetett ügynökök** az Azure Developer CLI-ből. Ez a lecke a CLI-t használja, ezért a célpont
egy egyszerű **üzemeltetett ügynök.**. A promptügynököknél nincs szükség kódmódosításra, és a portál költségbecslést is mutat
a beküldés előtt, ezért később érdemes lehet a portált kipróbálni egy promptügynökkel
([Gyorsútmutató: promptügynök optimalizálása](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimalizálj, szerkessz kézzel vagy értékelj?

| Helyzet | Ezt használd |
| --- | --- |
| Még nem tudod, hogy jó-e az ügynök | Először egy [3. leckében bemutatott](../lesson-3-agent-evals/README.md) értékelést futtass. Ha nem megbízható alapállapot nélkül optimalizálsz, pénzt pazarolsz. |
| Egyértelmű hiba (rossz hangnem, hiányzó szabály) | Szerkeszd magad az utasításokat. Gyorsabb és ingyenes. |
| Több feladaton is sok apró hiányosság mutatkozik, vagy többféle átírást és modellt szeretnél tisztességesen kipróbálni | Az optimalizáló: minden jelöltet ugyanazon az adatkészleten tesztel. |
| A hiba az eszközkódban, az adatokban vagy a keresésben van | Javítsd a kódot vagy az adatokat. Az optimalizáló csak azt változtatja meg, amit a modell beolvas. |
| Az ügynök már eleve közel maximális pontszámot ér el | Nincs mit nyerni: a Learn a 0,03 alatti javulást „zajnak” tekinti. |

---

## 2. A minta: egy szándékosan gyenge betanító ügynök

`onboarding-agent/` egy kitalált vállalat egyszerű, üzemeltetett ügynöke: (Contoso). Három
csak olvasási jogosultságú eszköze van: (munkatársak keresése, tanulási útvonal keresése, ellenőrzőlista lekérése). Az alapállapota gyenge a
feladat célja terén, így az optimalizálónak van mit javítania:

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

`main.py` a teljes integráció:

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

Mivel az alaputasítások szerint „legfeljebb tíz szó”, az ügynök nem tud ellenőrzőlistát felsorolni vagy
működő kódot visszaadni, ezért alacsony az egyes feladatokhoz tartozó `ground_truth` kritériumok teljesítésének mértéke. Ezen javít az optimalizáló.

### Az adatkészlet

Az adatkészlet **JSONL-fájl,**: soronként egy feladattal, egyedi `name`azonosítóval, egy `query`utasítással
`criteria` (mindegyik egy `name` konkrét, tesztelhető `instruction`)kritériummal. A kiválasztott értékelők minden
feladaton lefutnak; a kritériumok feladatonkénti ellenőrzéseket adnak hozzá.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Tanulás közben maradj 3–10 feladatnál. Vegyél fel szélső eseteket is: (ismeretlen témát, hatókörön kívüli
kérést,)mert a gyenge utasítások ilyenkor vallanak kudarcot.

---

## 3. Gyakorlati feladat

Futtass mindent innen: `lesson-9-agent-optimizer`. Használj **új, egyedi ügynöknevet,**. mert a Foundry-ügynökök
neve projekten belül egyedi, ezért az ismételt név ugyanannak az ügynöknek új verzióját hozza létre.

### 1. lépés: Az azd-projekt létrehozása és az alapállapot üzembe helyezése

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

*Megfigyelés: az alapállapot röviden, legfeljebb tíz szóban válaszol.*

> Ha a `init` azt jelzi, hogy nem vagy bejelentkezve, vagy megpróbál klónozni egy sablont a GitHubról, futtasd a parancsot egy
> Git-adattárban, (a kurzus klónjában,) majd próbáld újra; a `--debug` használatával nálunk sikerült,
> a sima parancshívás viszont nem. A környezetünkben időszakos bejelentkezési hiba történt; ez nem dokumentált viselkedés.

### 2. lépés: Az optimalizáló futtatása

A legegyszerűbb megoldás közvetlenül átadja az adatkészletet és az értékelőket. `builtin.task_adherence` azt értékeli,
hogy az ügynök teljesítette-e a kérést; a `builtin.response_completeness` válaszokat
sor `ground_truth`összehasonlításával derül ki, hogy az alapállapot túl szűkszavú-e.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Jelző | Jelentés |
| --- | --- |
| `--dataset` | Helyi JSONL-fájl vagy regisztrált adatkészlet, például `name:version`. |
| `--evaluator` | Beépített vagy egyéni értékelő. Ismételd meg a jelzőt további értékelők hozzáadásához. |
| `--eval-model` | Az a modell, amely **pontozza** a válaszokat. |
| `--optimize-model` | Az a modell, amely **létrehozza a** jelölteket (`gpt-5.1` ebben a kurzusban). Kötelező. |
| `--goal` | `improve_quality` (alapértelmezett) vagy `reduce_cost`. |
| `--max-candidates` | A létrehozandó jelöltek száma. A Learn szerint 2 jelölt körülbelül 5–10 percet vesz igénybe; az alapértelmezett érték 5. |
| `--target-model` | További telepítések, amelyek közül kiszolgáló modellként választhat. Használd együtt a következővel: `--goal reduce_cost`. A rendszer elveti az ügynök aktuális modelljével megegyező modellt. |
| `--no-wait` | Elküldi a kérést, és várakozás helyett visszaadja a műveletazonosítót. |

> `azd` Az 1.40.2-es verzió a `azure.ai.agents` 1.3.1 **jelzővel elutasítja a régi ügynököt `eval.yaml`**. Ha a
> régebbi jegyzeteid említik ezt, hozz létre egy értékelést a következővel: `azd ai eval init` (lásd:
> [Értékelési adatkészlet és értékelők létrehozása](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> és add meg a `--eval <name>`jelzőt, vagy használj optimalizálási kérésfájlt a következővel: `--config` .

### 3. lépés: A futtatás figyelése

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

2 jelölt 8 feladaton körülbelül 8–16 perc alatt fut le. Egy jelölt állapota lehet `-`
, ha a keresés a validálás befejezése előtt elakad; a futtatás ettől még sikeres lehet.

### 4. lépés: Jelölt áttekintése

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. lépés: A nyertes alkalmazása, a különbségek áttekintése és az újbóli üzembe helyezés

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` a jelöltet a következő helyre írja: `.agent_configs/<candidate-id>/` majd `azd deploy` üzembe helyezi.
`azd ai agent optimize deploy --candidate <candidate-id>` közvetlenül az
API-n keresztül hozza létre a verziót, a fájljaid érintése nélkül. A Learn a következőt javasolja: `apply` majd `deploy` minden olyan esetben, ami túlmutat egy gyors
teszten, mert így a módosítás áttekinthető és bekerül a verziókezelésbe.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. lépés: Az alapállapot és az optimalizált változat összehasonlítása

Hívd meg újra ugyanazzal a kérdéssel, és hasonlítsd össze az 1. lépés eredményével.

### 7. lépés: Futtatások kezelése

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` csak akkor működik, ha egy feladat várakozik vagy folyamatban van. `download` lekér egy fájlt, amelyet egy jelölt
megad, (például egy nyomelemzési jelentést;)az elérési utakat a következő paranccsal kérheted le:
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Az eredmények értelmezése

Éles futtatás az ellenőrző (8 feladatával és 2 értékelővel, `--max-candidates 2`körülbelül 16 perc alatt):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Így értelmezd:

- A pontszám 0,0 és 1,0 közötti összetett érték. A Learn a 0,03 alatti javulást zajnak tekinti. Ez a javulás
  (+0.28) jelentős, de mindössze **8 feladaton**, érhető el, ezért jelzésként, ne bizonyítékként kezeld.
- **A feladatonkénti költség** is számít. A győztes körülbelül 2,7-szer többe kerül feladatonként, mint az alapváltozat.
- **Telepítés előtt nézd át a diffet.** A győztes utasítás egyetlen sorból körülbelül 66 sorosra nőtt
  és az adatkészletből vett neveket és válaszokat idézett. Ez **a tesztkészlet túlillesztése**.
  Teszteld újra az alkalmazott ügynököt olyan feladatokon, amelyeket az optimalizáló nem látott (egy elkülönített fájllal vagy egy 3. lecke szerinti
  kiértékeléssel) mielőtt élesíted.
- Ha minden jelölt pontszáma alacsonyabb az alapváltozaténál, ne telepítsd. Ez is érvényes eredmény.
- Ha az alapváltozat már 1,0 pontot ér el, a feladat idő előtt leáll („már minden jelölt eléri a
  tökéletes pontszámot”). Két validációs futtatás is ezt mutatta: egy alapváltozat, amely már megfelel az értékelő elvárásainak
  nem hagy javítanivalót az optimalizáló számára, ezért nehezítsd meg az adatkészletet, vagy hagyd ki az optimalizálást.

A validáció gyakorlati tanulságai:

- `builtin.task_adherence` önmagában 1,0 pontot adott egy szűkszavú alapváltozatnak, mert az ügynök követte a saját
  utasítását. Adj hozzá `builtin.response_completeness` valamint egy `ground_truth` soronkénti értéket; ez
  tárta fel a gyengeséget. Olyan értékelőket válassz, amelyek azt mérik, amin javítani szeretnél.
- A letöltött, feladatonkénti eredményekben az értékelő indoklásai nem hivatkoztak a feladatszintű
  `criteria`elemre, ezért ne hagyatkozz csak ezekre; használj `ground_truth` és értékelőket.
- Az egyik futtatásban a csak eszközöket használó jelölt gyengébb pontszámot ért el, mint az alapváltozat. A jelöltek rosszabbak is lehetnek.
- `apply` létrehoz `.agent_configs/<candidate>/`, egy `baseline_opt_<job>` biztonsági mentési mappát, és beállítja a
  `OPTIMIZATION_CANDIDATE_ID` értékét a szolgáltatás alatt `env` helyen `azure.yaml`, így
  `load_config()` választja ki a jelöltet, miután `azd deploy <service-name>`.
- A CLI átírja a `metadata.yaml` a következő kulccsal: `tool_file` (egyes számú).
- `azd ai agent init` a projekt végpontját a `azure.yaml`fájlba; ne vedd fel ezt a fájlt a verziókövetésbe.

---

## Takarítás

Az optimalizáló futtatásai erőforrásokat hagynak a projektedben. Ha végeztél, töröld őket:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

A parancsot az azd projektmappájából futtasd. `<service-name>` a kulcs a `services:` alatt található `azure.yaml`,
ami eltérhet a telepített ügynök `name:`értékétől. Az azd elutasítja az olyan ügynöknevet, amely nem egyben
szolgáltatásnév is. Tartsd meg a `--force` értéket az ügynök meghívása után is: nélküle a szolgáltatás
HTTP 409-es hibát adhat, mert a munkamenetek megakadályozzák a törlést.

Nem csak az ügynök jön létre. Minden feladat regisztrál egy **kiértékelést**
(`agent_optimization_eval_...`)továbbá egy `opt-inline-...` **adatkészletet**, és egy-egy `eval-data-<timestamp>`
adatkészletet minden kiértékelési futtatáshoz. A lecke validációja során három feladat után 3 kiértékelés és
43 adatkészlet (40 kiértékelési futtatás)maradt. A kiértékelési parancsok a `azure.ai.evaluations`
bővítményből, az adatkészlet-parancsok pedig egy külön `azure.ai.dataset` bővítményből származnak. Mindkettő
**béta**, verziójú, és a `microsoft.foundry` csomag egyiket sem tartalmazza. Telepítsd őket, majd töröld a
hátramaradt elemeket az azd projektmappájából:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Egy kiértékelés törlése eltávolítja a futtatásait, az adatkészleteit azonban nem, ezért töröld mindkettőt. A `eval-data-`
előtagot olyan adatkészletekhez is használják, amelyeket más `azd ai eval` munkafolyamatok hagynak hátra, például a
[13. leckében](../lesson-13-agent-cicd/README.md); ezért előtag alapján történő törlés előtt nyiss meg egy adatkészletet, és ellenőrizd a sorait és a létrehozás
idejét. Az 1.3.1-es verzióban nincs `optimize delete` parancs, ezért a feladatok a
`optimize list` előzményekben maradnak.

---

## Hibaelhárítás

| Jelenség | Valószínű ok | Megoldás |
| --- | --- | --- |
| `optimize` HTTP 400-as hibát ad | Az előzetes verzióhoz nem engedélyezett az előfizetés | Kérj hozzáférést a Microsoft-kapcsolattartódtól (A Learn). |
| `legacy optimization/eval configuration is not supported` | Egy régi ügynök `eval.yaml` vagy egy `--config` fájl legfelső szintű `agent` kulccsal | Használj kapcsolókat, `--eval`vagy egy aktuális optimalizálási kérésfájlt. |
| `a dataset is required` / `at least one evaluator is required` | Hiányzik a `--dataset` vagy a `--evaluator` | Add meg mindkettőt. |
| `optimization_model ... required` | Nincs `--optimize-model` | Adj meg egy telepített `gpt-5.1` modellt. |
| Indításkor nem található konfiguráció | `.agent_configs/baseline` nincs telepítve | Tartsd a mappát a `main.py` mellett, és ne tedd a `.agentignore`. |
| A feladat elakadt | Szolgáltatáshiba | `azd ai agent optimize cancel <operation-id>` majd próbáld újra. |
| HTTP 429 | Megosztott modellkvóta | Várj, majd próbáld újra; használj kevesebb sort és jelöltet. |

---

## Források

- [Mi az ügynökoptimalizáló?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Készítsd fel az ügynöködet az optimalizálásra](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimalizáld az ügynök utasításait, képességeit, eszközeit és modelljeit](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Hozz létre kiértékelési adatkészletet és értékelőket](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Az ügynökoptimalizáló költsége és tokenhasználata](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Rövid útmutató: üzemeltetett ügynök optimalizálása](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Következő lépések

- Vissza ide: [3. lecke: Ügynökök kiértékelése](../lesson-3-agent-evals/README.md) a jobb értékelők kialakításához.
- Folytatás ide: [12. lecke: Éles környezet monitorozása](../lesson-12-production-monitoring/README.md) az optimalizált ügynök éles környezetbeli megfigyeléséhez.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->