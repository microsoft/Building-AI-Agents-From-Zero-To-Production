# 9. lecke: Optimalizáld az ügynöködet az Agent Optimizerrel (előzetes verzió)

A [3. leckében](../lesson-3-agent-evals/README.md) megmérted egy ügynök teljesítményét. Most hagyod, hogy a Microsoft
Foundry **elvégezze helyetted a finomhangolást**. Az **ügynökoptimalizáló** lefuttatja az ügynököt egy kis tesztkészleten,
pontozza a válaszokat, jobb konfigurációkat javasol, azokat is lepontozza, majd megmondja, melyik bizonyult a legjobbnak.
Áttekinted a győztest, alkalmazod, majd újratelepíted.

> **Előzetes verzió.** Az ügynökoptimalizáló és a `azd ai agent optimize` parancs **előzetes verzióban van**
> (A Microsoft Learn 2026. december 10-én ellenőrizte). Ez azt jelenti, hogy a parancsok, kapcsolók és kimenetek
> kiadásonként változhatnak, az
> [Microsoft Azure előzetes verzióira vonatkozó kiegészítő használati feltételek](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> érvényesek, és előfordulhat, hogy az előfizetésedet engedélyezni kell a használathoz (A Learn HTTP 400-as hibát jelez a következőnél:
> `optimize` „az előfizetés nincs az engedélyezési listán”). Rögzítsd az eszközverziókat, és nézd át újra a
> `azd ai agent optimize --help` dokumentációt, mielőtt egy kapcsolóra támaszkodnál. Minden futtatás **meghívja a modelljeidet és az
> ügynöködet**, , ezért költségekkel jár.

> **Mit ellenőriztünk ebben a tárházban.** 2026. december 10-én élő környezetben futtatva a következőkkel: `azd` 1.40.2 és
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (közvetlen kapcsolók `gpt-5.1` mindkét
> modellhez, 2 jelölthöz), `status`, `status --candidate`, `list`, `download`, `apply`, továbbá
> a győztes újratelepítése és meghívása, valamint a törlési parancsok (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Élő környezetben nem ellenőriztük:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, és a `cancel` futó feladaton
> (a már befejezett feladat megszakítása hibát jelez). Az offline tesztek a parancsokat, kapcsolókat és mintafájlokat ellenőrzik.

## Tanulási célok

A lecke végére képes leszel:

- elmagyarázni, mit módosít az ügynökoptimalizáló (az utasításokat, az eszközleírásokat, a modellt) és azt, hogy mit
  nem módosít soha (a kódodat, az eszközök logikáját és a paramétertípusokat).
- optimalizálásra alkalmassá tenni egy üzemeltetett ügynököt **az optimalizálóhoz** a `load_config()` és egy `.agent_configs/baseline/` mappával
- egy apró értékelési adatkészletet írni feladatszintű kritériumokkal, és végigfuttatni a folyamatot: alapállapot, adatkészlet,
  értékelő, cél, jelöltek, állapot, alkalmazás vagy üzembe helyezés, letöltés, megszakítás és listázás
- elolvasni az eredménytáblázatot, és eldönteni, hogy valós-e a pontszámnövekedés
- választani az **optimalizálás**, **az utasítások saját kezű szerkesztése** és a **3. lecke szerinti értékelés futtatása**.

---

## Előfeltételek

1. [3. lecke](../lesson-3-agent-evals/README.md) (értékelései) és
   [4. lecke](../lesson-4-agentdeployment/README.md) (forráskódból telepítettél egy üzemeltetett ügynököt).
2. Egy Microsoft Foundry-projekt olyan régióban, ahol
   [elérhetők az üzemeltetett ügynökök](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Az üzemeltetett ügynökök optimalizálása minden olyan helyen elérhető, ahol az üzemeltetett ügynökök is, kivéve a Norway East régiót.
3. Szerepkörök: **Foundry User** a projekten (az üzembe helyezéshez, meghíváshoz és optimalizálások futtatásához). Egy
   projekt vagy modelltelepítés létrehozásához ennél magasabb jogosultság szükséges: (Owner, vagy Contributor egy szerepkör-hozzárendelési szerepkörrel kiegészítve).
4. Egy **`gpt-5.1` telepítés** a projektben. Ebben a leckében ezt használjuk az ügynökhöz, az *értékelőmodell*
   (pontozza a válaszokat) és az *optimalizálási modell* (állítja elő a jelölteket). Mindháromhoz ezt használd: `gpt-5.1` mindháromhoz ugyanazt használd.
   Ellenőrizd a [modellek kivezetési ütemtervét](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   , mielőtt egy modellre alapoznád a terveidet.
5. Eszközök: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** és az
   **`azure.ai.agents` 1.3.1** bővítmény (`azd extension install azure.ai.agents`), Python 3.12 vagy újabb.
6. **Költség.** Egy futtatás 8 feladattal, 1 értékelővel és 2 jelölttel így értékeli az ügynököt:
   (1 alapállapot + 2 jelölt) × 8 sor, és a bíráló minden választ lepontoz. A Learn becslési képlete
   itt található: [Az ügynökoptimalizáló költsége és tokenhasználata](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Sem a becslés, sem a portálon megjelenő érték nem költési korlát. Töröld, amit létrehoztál; (lásd:
   [Takarítás](#clean-up)).

> **Első a biztonság.** Futtatás közben az optimalizáló **valóságosan meghívja az ügynök eszközeit**, az
> ügynök jogosultságaival. Soha ne optimalizálj olyan ügynököt, amelynek eszközei adatokat írnak, küldenek vagy törölnek egy
> valós rendszerben. A lecke eszközei csak memóriában tárolt, fiktív adatokat olvasnak.

---

## 1. Mit tesz az optimalizáló (és mit nem)

Az optimalizálónak megadsz egy **alapkonfigurációt** (azt a konfigurációt, amelyet az ügynököd jelenleg betölt), egy **adatkészletet**
(ellenőrzésekkel ellátott feladatokkal), **értékelőket** (a pontozás módját) és egy **célt**. Ezután ismétlésekből álló folyamatot futtat:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Módosítja | Nem módosítja |
| --- | --- |
| **Utasítások** (`instructions.md`) | A Python-kódodat, a keretrendszert vagy az üzemeltetési adaptert |
| **Eszközleírások** és paraméterleírások (`tools.json`) | Az eszközök logikáját, a paramétertípusokat, az alapértelmezett értékeket és a kötelező mezőket |
| **Készségek** (egy `skills/` mappa, csak üzemeltetett ügynököknél; ebben a leckében nem használjuk) | Az adataidat, tudásforrásaidat vagy infrastruktúrádat |
| **Modell** (csak akkor, ha más telepítéseket is megadsz neki, amelyek közül kereshet `--target-model`) | Az adatkészletet és az értékelőket |

Az ügynököd a hívásokat `load_config()` induláskor végzi. Ha nincs aktív futtatás, az alapkonfigurációt használja; futás közben a
szolgáltatás ugyanazt a *kódot* irányítja egy jelöltre, ezért a kipróbálásához soha nem kell kódot szerkesztened.

### Milyen típusú ügynököt válassz?

A Learn áttekintése szerint a **promptügynökök** optimalizálása a Foundry-portálon történik, (a **Optimalizálás**
lapon) , míg az **üzemeltetett ügynököké** az Azure Developer CLI-ből. Ez a lecke a CLI-t használja, ezért a cél egy
kis **üzemeltetett ügynök**. A promptügynököknél nincs szükség kódmódosításra, és a portál a beküldés előtt költségbecslést mutat
, ezért később érdemes lehet kipróbálnod a portált egy promptügynöknél
([Rövid útmutató: promptügynök optimalizálása](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimalizálj, szerkeszd kézzel, vagy értékelj?

| Helyzet | Használd ezt |
| --- | --- |
| Még nem tudod, hogy jó-e az ügynök | Először végezz el egy [3. lecke szerinti](../lesson-3-agent-evals/README.md) értékelést. Megbízható alapállapot nélküli optimalizálással csak pénzt pazarolsz. |
| Egyértelmű hiba (helytelen hangnem, hiányzó szabály) | Szerkeszd magad az utasításokat. Gyorsabb és ingyenes. |
| Számos kisebb hiányosság több feladatban, vagy több átírást és modellt szeretnél méltányosan kipróbálni | Az optimalizáló: minden jelöltet ugyanazon az adatkészleten tesztel. |
| A probléma az eszközkódban, az adatokban vagy a visszakeresésben van | Javítsd ki a kódot vagy az adatokat. Az optimalizáló csak azt módosítja, amit a modell beolvas. |
| Az ügynök már közel maximális pontszámot ér el | Nincs mit nyerni: a Learn a 0,03 alatti javulást „zajnak” tekinti. |

---

## 2. A minta: egy szándékosan gyenge betanító ügynök

`onboarding-agent/` egy fiktív vállalat számára készült, kisméretű üzemeltetett ügynök (Contoso). Három
csak olvasási jogosultságú eszköze van (munkatársak keresése, tanulási útvonal keresése, ellenőrzőlista lekérése). Az alapkonfigurációja gyenge a
céljánál, ezért az optimalizálónak van mit javítania:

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

`main.py` jelenti a teljes integrációt:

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

Mivel az alaputasítások szerint a válasz „legfeljebb tíz szó”, az ügynök nem tud felsorolni egy ellenőrzőlistát vagy
működő kódot visszaadni, így az egyes feladatok `ground_truth` kritériumai szerinti teljesség alacsony. Ezt a hiányosságot küszöböli ki az optimalizáló.

### Az adatkészlet

Az adatkészlet **JSONL**: formátumú: soronként egy feladat, egyedi `name`azonosítóval, egy `query`utasítással és opcionális feladatszintű
`criteria` (kritériummal, amelyek mindegyike egy `name` konkrét, tesztelhető `instruction`)ellenőrzést tartalmaz. A kiválasztott értékelők minden
feladaton lefutnak; a kritériumok feladatonkénti ellenőrzéseket adnak hozzá.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

A tanuláshoz korlátozd 3–10 feladatra. Vegyél fel szélső eseteket (például ismeretlen témát, a hatókörön kívül eső
kérést), mert a gyenge utasítások ilyenkor vallanak kudarcot.

---

## 3. Gyakorlati feladat

Futtass mindent innen: `lesson-9-agent-optimizer`. Használj **új, egyedi ügynöknevet**. A Foundry-ügynökök
neve projekten belül egyediek, ezért ha újra felhasználsz egy nevet, az adott ügynök új verziója jön létre.

### 1. lépés: Az azd-projekt létrehozása és az alapkonfiguráció üzembe helyezése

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

*Megfigyelés: az alapkonfiguráció tömören, legfeljebb tíz szóban válaszol.*

> Ha a `init` azt jelzi, hogy nem vagy bejelentkezve, vagy GitHubról próbál sablont klónozni, futtasd egy
> Git-tárházban (a tananyag klónjában) majd próbáld újra; a `--debug` nálunk sikeresen lefutott, amikor
> az egyszerű hívás nem. Ez a környezetünkben jelentkező bizonytalan bejelentkezési hiba volt, nem dokumentált működés.

### 2. lépés: Az optimalizáló futtatása

A legegyszerűbb megoldás közvetlenül adja meg az adatkészletet és az értékelőket. `builtin.task_adherence` értékeli,
hogy az ügynök megtette-e, amit kértek; a `builtin.response_completeness` választ összeveti a
sorában megadottal `ground_truth`, így válik láthatóvá a túl tömör alapkonfiguráció problémája.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Kapcsoló | Jelentés |
| --- | --- |
| `--dataset` | Helyi JSONL-fájl vagy regisztrált adatkészlet, például `name:version`. |
| `--evaluator` | Beépített vagy egyéni értékelő. A kapcsoló ismétlésével további értékelők adhatók hozzá. |
| `--eval-model` | Az a modell, amely **pontozza** a válaszokat. |
| `--optimize-model` | Az a modell, amely **előállítja** a jelölteket (`gpt-5.1` ebben a tananyagban). Kötelező. |
| `--goal` | `improve_quality` (alapértelmezett) vagy `reduce_cost`. |
| `--max-candidates` | Az előállítandó jelöltek száma. A Learn szerint 2 jelölt körülbelül 5–10 percet vesz igénybe; az alapértelmezett érték 5. |
| `--target-model` | További telepítések kiszolgáló modellként való kereséshez. Ezzel együtt használd: `--goal reduce_cost`. Az ügynök jelenlegi modelljével megegyező modellt a rendszer kihagyja. |
| `--no-wait` | Beküldi a műveletet, és a várakozás helyett visszaadja a műveletazonosítót. |

> `azd` Az 1.40.2 a `azure.ai.agents` 1.3.1 **régi ügynököknél visszautasítja `eval.yaml`**. Ha a
> régebbi jegyzeteidben szerepel, hozz létre egy értékelést a következővel: `azd ai eval init` (lásd:
> [Értékelési adatkészlet és értékelők létrehozása](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> és add meg ezt: `--eval <name>`, vagy használj `--config` optimalizálási kérésfájlt.

### 3. lépés: A futtatás figyelése

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

A 2 jelölttel, 8 feladaton végzett futtatás nagyjából 8–16 percet vesz igénybe. Előfordulhat, hogy egy jelölt állapota `-`
lesz, ha a keresés az érvényesítés befejezése előtt elakad; a futtatás ettől még sikeres lesz.

### 4. lépés: Jelölt áttekintése

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 5. lépés: A győztes alkalmazása, a változtatások áttekintése és az újratelepítés

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` a jelöltet ebbe írja: `.agent_configs/<candidate-id>/` majd `azd deploy` üzembe helyezi.
`azd ai agent optimize deploy --candidate <candidate-id>` közvetlenül, az
API-n keresztül hozza létre a verziót a fájljaid érintése nélkül. A Learn azt javasolja, hogy előbb használd a `apply` parancsot, `deploy` majd utána ezt
minden gyors teszten túlmutató esetben, mert így a módosítás áttekinthető és verziókezelésben nyomon követhető lesz.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 6. lépés: Az alap- és az optimalizált változat összehasonlítása

Hívd meg újra ugyanazzal a kérdéssel, és hasonlítsd össze az 1. lépés eredményével.

### 7. lépés: Futtatások kezelése

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` csak akkor működik, ha a feladat várakozik vagy folyamatban van. `download` lekér egy fájlt, amelyben egy jelölt
megadja (például egy nyomelemzési jelentést); az elérési utakat innen szerezd meg:
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Az eredmények értelmezése

A validálás során végzett tényleges futtatás: (8 feladat, 2 értékelő, `--max-candidates 2`, körülbelül 16 perc):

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
- **Feladatonkénti költség** is számít. A győztes feladatonként körülbelül 2,7-szer annyiba kerül, mint az alapverzió.
- **Nézd át a különbségeket az élesítés előtt.** A győztes utasítások egy sorosról körülbelül 66 sorosra nőttek
  és az adatkészletből átvett neveket és válaszokat tartalmaztak. Ez **a tesztkészletre való túlilleszkedés**.
  Teszteld újra az alkalmazott ügynököt olyan feladatokon, amelyeket az optimalizáló nem látott (egy elkülönített fájlban vagy a 3. lecke
  értékelésén) mielőtt élesíted.
- Ha minden jelölt rosszabbul teljesít az alapverziónál, ne élesítsd. Ez is érvényes eredmény.
- Ha az alapverzió már 1,0 pontot ér el, a feladat idő előtt véget ér („minden jelölt már eléri a
  tökéletes pontszámot”). Két validálási futtatás is ezt mutatta: az az alapverzió, amely már megfelel a bíráló elvárásainak,
  nem hagy mit javítania az optimalizálónak, ezért nehezítsd meg az adatkészletet, vagy hagyd ki az optimalizálást.

A validálás gyakorlati tanulságai:

- `builtin.task_adherence` önmagában 1,0-ra értékelt egy tömör alapverziót, mert az ügynök valóban követte a saját
  utasítását. Egy `builtin.response_completeness` és soronként egy `ground_truth` hozzáadása tárta fel a gyengeséget. Olyan értékelőket válassz, amelyek azt mérik, amin javítani szeretnél.
  Válassz olyan értékelőket, amelyek azt mérik, amin javítani szeretnél.
- A letöltött, feladatonkénti eredményekben a bíráló indoklásai nem hivatkoztak a feladatszintű
  `criteria`elemre, ezért ne hagyatkozz kizárólag rájuk; használj `ground_truth` és értékelőket.
- Az egyik futtatásban a csak eszközöket tartalmazó jelölt rosszabbul teljesített az alapverziónál. A jelöltek gyengébben is teljesíthetnek.
- `apply` létrehozza `.agent_configs/<candidate>/`, egy `baseline_opt_<job>` biztonsági mentési mappát, és beállítja a
  `OPTIMIZATION_CANDIDATE_ID` szolgáltatás alatt `env` a `azure.yaml`, így
  `load_config()` választja ki a jelöltet a `azd deploy <service-name>`.
- A CLI átírja a `metadata.yaml` a kulcs használatával `tool_file` (egyes számban).
- `azd ai agent init` a projekt végpontját írta bele a `azure.yaml`fájlba; ezt a fájlt ne tedd verziókezelés alá.

---

## Takarítás

Az optimalizáló futtatásai erőforrásokat hagynak a projektben. Ha végeztél, töröld őket:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

A parancsot az azd projektmappából futtasd. `<service-name>` a kulcs a(z) `services:` alatt található `azure.yaml`,
ami eltérhet az üzembe helyezett ügynök `name:`nevétől. Az azd elutasítja azt az ügynöknevet, amely nem egyben
szolgáltatásnév is. Tartsd meg a `--force` elemet, miután meghívtad az ügynököt: nélküle a szolgáltatás
HTTP 409-es hibával válaszolhat, mert a munkamenetek megakadályozzák a törlést.

Nem csak az ügynök jön létre. Minden feladat regisztrál egy **értékelést**
(`agent_optimization_eval_...`), egy `opt-inline-...` **adatkészletet**, és egy `eval-data-<timestamp>`
adatkészletet minden értékelési futtatáshoz. A lecke validálása során három feladat 3 értékelést és
43 adatkészletet (40 értékelési futtatást)hagyott maga után. Az értékelési parancsok a(z) `azure.ai.evaluations`
bővítményből, az adatkészlet-parancsok pedig a különálló `azure.ai.dataset` bővítményből érhetők el. Mindkettő
**béta**, , a `microsoft.foundry` csomag pedig egyiket sem tartalmazza. Telepítsd őket, majd töröld az
azd projektmappában maradt elemeket:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Egy értékelés törlése eltávolítja a futtatásait, de az adatkészleteit nem, ezért töröld mindkettőt. A `eval-data-`
előtagot olyan adatkészletek is használják, amelyeket más `azd ai eval` munkafolyamatok hagynak hátra, például a
[13. leckében](../lesson-13-agent-cicd/README.md)is, ezért nyiss meg egy adatkészletet, és ellenőrizd a sorait, valamint a létrehozás
idejét, mielőtt előtag alapján törölnéd. Az 1.3.1-es verzióban nincs `optimize delete` parancs, ezért a feladatok az előzményekben maradnak.
`optimize list` előzményekben.

---

## Hibaelhárítás

| Tünet | Valószínű ok | Megoldás |
| --- | --- | --- |
| `optimize` HTTP 400-as hibát ad | Az előfizetés nem engedélyezett az előzetes verzióhoz | Kérj hozzáférést a Microsoft-kapcsolattartódtól (Learn). |
| `legacy optimization/eval configuration is not supported` | Régi ügynök `eval.yaml` vagy olyan `--config` fájl, amely legfelső szintű `agent` kulcsot tartalmaz | Használj kapcsolókat, `--eval`vagy egy aktuális optimalizálási kérést tartalmazó fájlt. |
| `a dataset is required` / `at least one evaluator is required` | Hiányzik a(z) `--dataset` vagy `--evaluator` | Add meg mindkettőt. |
| `optimization_model ... required` | Nincs `--optimize-model` | Adj meg egy üzembe helyezett `gpt-5.1` modellt. |
| Indításkor nem található konfiguráció | `.agent_configs/baseline` nincs üzembe helyezve | Tartsd a mappát a(z) mellett `main.py` és ne tedd a(z) alá `.agentignore`. |
| A feladat elakadt | Szolgáltatáshiba | `azd ai agent optimize cancel <operation-id>` majd próbáld újra. |
| HTTP 429 | Megosztott modellkvóta | Várj, majd próbáld újra; használj kevesebb sort és jelöltet. |

---

## Források

- [Mi az ügynökoptimalizáló?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Készítsd fel az ügynöködet az optimalizálásra](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Ügynöki utasítások, készségek, eszközök és modellek optimalizálása](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Értékelési adatkészlet és értékelők létrehozása](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Az ügynökoptimalizáló költsége és tokenhasználata](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Rövid útmutató: hosztolt ügynök optimalizálása](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Következő lépések

- Vissza ide: [3. lecke: Ügynökértékelések](../lesson-3-agent-evals/README.md) erősebb értékelők készítéséhez.
- Tovább ide: [12. lecke: Éles környezeti monitorozás](../lesson-12-production-monitoring/README.md) az optimalizált ügynök éles környezetben történő megfigyeléséhez.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Jogi nyilatkozat**:
Ez a dokumentum az AI fordítási szolgáltatás, a [Co-op Translator](https://github.com/Azure/co-op-translator) segítségével készült. Bár az pontosságra törekszünk, kérjük, vegye figyelembe, hogy az automatikus fordítások hibákat vagy pontatlanságokat tartalmazhatnak. Az eredeti dokumentum az anyanyelvén tekintendő hiteles forrásnak. Fontos információk esetén professzionális emberi fordítást javasolunk. Nem vállalunk felelősséget semmilyen félreértésért vagy téves értelmezésért, amely ebből a fordításból ered.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->