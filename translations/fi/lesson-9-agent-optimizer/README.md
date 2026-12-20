# Oppitunti 9: Agent Optimizerin avulla agenttisi optimointi (esikatselu)

Oppitunnissa [Oppitunti 3](../lesson-3-agent-evals/README.md) mittasit agentin toimintaa. Nyt annat Microsoft
Foundryn **parantaa sitä puolestasi**. Agentin **optimointityökalu** suorittaa agenttisi pienellä testijoukolla,
arvioi vastaukset, ehdottaa parempia määrityksiä, arvioi nekin ja kertoo, mikä niistä voitti.
Tarkistat voittajan, otat sen käyttöön ja otat sen uudelleen käyttöön.

> **Esikatselu.** Agentin optimointityökalu ja `azd ai agent optimize` komento ovat **esikatselussa**
> (Microsoft Learn tarkistettu 10. joulukuuta 2026). Sinun kannattaa siis varautua siihen, että komennot, liput ja tulosteet voivat
> muuttua julkaisuversioiden välillä, ja että
> [Microsoft Azure -esikatselujen lisäkäyttöehdot](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> koskevat käyttöä. Tilauksesi on ehkä lisättävä sallittujen luetteloon. (Learnin mukaan HTTP 400 -virhe
> `optimize` tarkoittaa ”tilausta ei ole sallittujen luettelossa”). Lukitse työkalujesi versiot ja tarkista
> `azd ai agent optimize --help` ennen kuin luotat lippuun. Jokainen suoritus **käyttää mallejasi ja
> agenttiasi,**, joten siitä aiheutuu kuluja.

> **Mitä tässä repositoriossa on validoitu.** Suoritettu livenä 10. joulukuuta 2026 komennolla `azd` 1.40.2 ja
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (suorat liput, `gpt-5.1` molemmille
> malleille, 2 ehdokasta), `status`, `status --candidate`, `list`, `download`, `apply`,
> voittajan käyttöönotto uudelleen ja sen invoke-komennolla kutsuminen sekä siivouskomennot (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ei testattu livenä:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, eikä `cancel` käynnissä olevan työn
> (peruuttaminen valmiin työn kohdalla palauttaa virheen). Offline-testit tarkistavat komennot, liput ja esimerkkitiedostot.

## Oppimistavoitteet

Oppitunnin lopussa osaat:

- selittää, mitä agentin optimointityökalu muuttaa (kehotteita, työkalujen kuvauksia ja mallia) ja mitä se
  ei koskaan muuta (koodiasi, työkalujen logiikkaa tai parametrien tyyppejä).
- tehdä isännöidystä agentista **optimointivalmiin** käyttämällä `load_config()` ja `.agent_configs/baseline/` kansiota.
- kirjoittaa pienen arviointiaineiston tehtäväkohtaisine kriteereineen ja suorittaa kierroksen: lähtötaso, aineisto,
  arvioija, tavoite, ehdokkaat, tila, käyttöönotto tai deploy, lataus, peruutus ja luettelo.
- lukea tulostaulukkoa ja päätellä, onko pistemäärän nousu todellinen.
- valita **optimoinnin,**, **ohjeiden muokkaamisen itse** ja **Oppitunnin 3 arvioinnin suorittamisen välillä**.

---

## Edellytykset

1. [Oppitunti 3](../lesson-3-agent-evals/README.md) (arvioinnit) ja
   [Oppitunti 4](../lesson-4-agentdeployment/README.md) (otit käyttöön lähdekoodista isännöidyn agentin).
2. Microsoft Foundry -projekti alueella, jolla
   [isännöidyt agentit ovat käytettävissä](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Isännöityjen agenttien optimointi on käytettävissä kaikkialla, missä isännöidyt agentitkin, Norjan itäosaa lukuun ottamatta.
3. Roolit: **Foundry User** projektissa (käyttöönottoa, kutsumista ja optimointien suorittamista varten). Projektin luomiseen
   tai mallin käyttöönottoon tarvitaan lisäksi (Owner tai Contributor sekä rooli, jolla voi määrittää rooleja).
4. Käyttöönotettu **`gpt-5.1` malli** projektissa. Tässä oppitunnissa sitä käytetään agentille, *arviointimallille, joka*
   (arvioi vastaukset,) sekä *optimointimallille, joka* (kirjoittaa ehdokkaat). Käytä `gpt-5.1` kaikissa kolmessa.
   Tarkista [mallien käytöstäpoistoaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   ennen kuin suunnittelet mallin varaan.
5. Työkalut: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ja
   **`azure.ai.agents` 1.3.1** laajennus (`azd extension install azure.ai.agents`), Python 3.12 tai uudempi.
6. **Kustannukset.** Yksi suoritus, jossa on 8 tehtävää, 1 arvioija ja 2 ehdokasta, arvioi agentin
   (1 lähtötasolla + 2 ehdokkaalla) × 8 rivillä, ja arvioija pisteyttää jokaisen vastauksen. Learnin kustannusarvion kaava
   on kohdassa [Agent optimizerin kustannukset ja tunnusten käyttö](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Arvio tai portaalissa näkyvä luku ei ole kulutusraja. Poista luomasi resurssit; (katso
   [Siivous](#clean-up)).

> **Turvallisuus ensin.** Suorituksen aikana optimointityökalu **kutsuu agenttisi työkaluja oikeasti**, agentin
> käyttöoikeuksilla. Älä koskaan optimoi agenttia, jonka työkalut kirjoittavat, lähettävät tai poistavat tietoja
> oikeassa järjestelmässä. Tämän oppitunnin työkalut lukevat vain fiktiivisiä, muistissa olevia tietoja.

---

## 1. Mitä optimointityökalu tekee (ja mitä se ei tee)

Annat optimointityökalulle **lähtötason,** (eli nykyisen agenttisi lataaman määrityksen,)sekä **aineiston,**
(tehtävät tarkistuksineen,), **arvioijat,** (eli pisteytysohjeet,) ja **tavoitteen.**. Sen jälkeen se suorittaa kierroksia:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Se muuttaa | Se ei muuta |
| --- | --- |
| **Ohjeet** (`instructions.md`) | Python-koodiasi, kehystäsi tai isännöintisovitinta |
| **Työkalujen kuvaukset** ja parametrien kuvaukset (`tools.json`) | Työkalujen logiikkaa, parametrien tyyppejä, oletusarvoja eikä pakollisia kenttiä |
| **Taidot** (eli `skills/` kansiota; vain isännöidyille agenteille, eikä sitä käytetä tässä oppitunnissa) | Tietojasi, tietolähteitäsi tai infrastruktuuriasi |
| **Malli** (vain, jos annat sille muita käyttöönotettuja malleja etsittäväksi `--target-model`) | Aineistoa tai arvioijia |

Agenttisi kutsuu `load_config()` käynnistyksen yhteydessä. Kun suoritusta ei ole käynnissä, se palauttaa lähtötason; suorituksen aikana
palvelu ohjaa *saman koodin* ehdokkaan käyttöön, joten sinun ei tarvitse muokata koodia ehdokkaan kokeilemiseksi.

### Minkätyyppinen agentti?

Learnin yleiskatsauksen mukaan **kehotepohjaiset agentit** optimoidaan Foundry-portaalissa (välilehdellä **Optimize**
ja) välilehden kautta, **kun taas isännöidyt agentit** optimoidaan Azure Developer CLI:llä. Tässä oppitunnissa käytetään CLI:tä, joten kohteena on
pieni **isännöity agentti.**. Kehotepohjaisen agentin koodia ei tarvitse muuttaa, ja portaali näyttää kustannusarvion
ennen lähettämistä. Siksi portaalia kannattaa kokeilla myöhemmin kehotepohjaisen agentin kanssa.
([Pika-aloitus: kehotepohjaisen agentin optimointi](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimointi, manuaalinen muokkaus vai arviointi?

| Tilanne | Toimi näin |
| --- | --- |
| Et vielä tiedä, toimiiko agentti hyvin | Tee ensin [Oppitunnin 3](../lesson-3-agent-evals/README.md) arviointi. Optimointi ilman luotettavaa lähtötasoa tuhlaa rahaa. |
| Yksi selkeä virhe (väärä sävy tai puuttuva sääntö) | Muokkaa ohjeita itse. Se on nopeampaa ja maksutonta. |
| Monia pieniä puutteita eri tehtävissä tai haluat vertailla useita uudelleenkirjoituksia ja malleja tasapuolisesti | Käytä optimointityökalua: se testaa jokaisen ehdokkaan samalla aineistolla. |
| Puutteet ovat työkalujen koodissa, tiedoissa tai haussa | Korjaa koodi tai tiedot. Optimointityökalu muuttaa vain sitä, mitä malli lukee. |
| Agentti saa jo lähes täydet pisteet | Ei juuri mitään parannettavaa: Learn pitää alle 0,03:n parannuksia ”kohinana”. |

---

## 2. Esimerkki: tarkoituksella heikko perehdytysagentti

`onboarding-agent/` on pieni isännöity agentti kuvitteelliselle yritykselle (Contoso). Sillä on kolme
vain luku -työkalua: (kollegoiden haku, oppimispolun haku ja tarkistuslistan haku). Sen lähtötaso on tarkoituksella heikko,
jotta optimointityökalulla on jotain korjattavaa:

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

`main.py` on koko integraatio:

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

Koska lähtötason ohjeissa sanotaan ”enintään kymmenen sanaa”, agentti ei pysty luettelemaan tarkistuslistaa eikä
palauttamaan toimivaa koodia, joten tehtävien `ground_truth` täydellisyys jää heikoksi. Optimointityökalu korjaa tämän puutteen.

### Aineisto

Aineisto on **JSONL-tiedosto, jossa on**: yksi tehtävä kullakin rivillä ja yksilöllinen `name`tunniste, `query`sekä valinnaiset tehtäväkohtaiset
`criteria` (kukin omana `name` lisäksi erityinen, testattavissa oleva `instruction`). Valitsemasi arvioijat suoritetaan jokaiselle
tehtävälle; kriteerit lisäävät tehtäväkohtaiset tarkistukset.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Pidä aineisto oppimisen ajan 3–10 tehtävän kokoisena. Sisällytä reunatapauksia, (kuten tuntematon aihe tai soveltamisalan ulkopuolinen
pyyntö,)sillä juuri niissä heikot ohjeet pettävät.

---

## 3. Käytännön harjoitus

Suorita kaikki komennot kansiosta `lesson-9-agent-optimizer`. Käytä **uutta, yksilöllistä agentin nimeä.**. Foundry-agentit
ovat projektin sisällä nimeltään yksilöllisiä, joten nimen käyttäminen uudelleen luo agentista uuden version.

### Vaihe 1. Luo azd-projekti ja ota lähtötason agentti käyttöön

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

*Havainto: lähtötason agentti vastaa ytimekkäästi, enintään kymmenellä sanalla.*

> Jos `init` komento kertoo, ettet ole kirjautunut sisään, tai yrittää kloonata mallipohjan GitHubista, suorita se
> git-repositoriossa, (eli tämän kurssin kloonatussa kopiossa,) ja yritä uudelleen. Kun käytimme `--debug` komentoa, se toimi meillä
> toisin kuin pelkkä komento. Ympäristössämme kirjautuminen oli epävakaata; kyseessä ei ollut dokumentoitu toiminta.

### Vaihe 2. Suorita optimointityökalu

Yksinkertaisimmassa muodossa aineisto ja arvioijat annetaan suoraan. `builtin.task_adherence` arvioi
tekikö agentti sen, mitä pyydettiin; `builtin.response_completeness` vertaa kutakin vastausta
rivin `ground_truth`kriteereihin, jolloin liian ytimekäs lähtötason agentti paljastuu.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Lippu | Merkitys |
| --- | --- |
| `--dataset` | Paikallinen JSONL-tiedosto tai rekisteröity aineisto muodossa `name:version`. |
| `--evaluator` | Sisäinen tai mukautettu arvioija. Lisää arvioijia toistamalla lippu. |
| `--eval-model` | Malli, joka **pisteyttää** vastaukset. |
| `--optimize-model` | Malli, joka **kirjoittaa** ehdokkaat (`gpt-5.1` tässä kurssissa). Pakollinen. |
| `--goal` | `improve_quality` (oletusarvo) tai `reduce_cost`. |
| `--max-candidates` | Luotavien ehdokkaiden määrä. Learnin mukaan 2 ehdokasta vie noin 5–10 minuuttia; oletusarvo on 5. |
| `--target-model` | Muut käyttöönotetut mallit, joita etsitään palvelevana mallina. Käytä yhdessä `--goal reduce_cost`kanssa. Agentin nykyistä mallia vastaava malli jätetään pois. |
| `--no-wait` | Lähetä työ ja palauta toiminnon tunnus odottamisen sijaan. |

> `azd` Versiossa 1.40.2 `azure.ai.agents` 1.3.1 **hylätään vanha agentti `eval.yaml`**. Jos
> vanhemmissa muistiinpanoissasi mainitaan se, luo arviointi komennolla `azd ai eval init` (katso
> [Arviointiaineiston ja arvioijien luominen](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ja anna `--eval <name>`tai käytä `--config` optimointipyynnön tiedoston kanssa.

### Vaihe 3. Seuraa suoritusta

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Kahden ehdokkaan suoritus kahdeksalla tehtävällä kestää noin 8–16 minuuttia. Ehdokkaan tilana voi näkyä `-`
jos haku pysähtyy ennen validoinnin valmistumista; suoritus onnistuu silti.

### Vaihe 4. Tarkista ehdokas

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Vaihe 5. Ota voittaja käyttöön, tarkista erot ja ota se uudelleen käyttöön

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` kirjoittaa ehdokkaan tiedostoon `.agent_configs/<candidate-id>/` ja `azd deploy` ottaa sen käyttöön.
`azd ai agent optimize deploy --candidate <candidate-id>` luo version suoraan
API:n kautta koskematta tiedostoihisi. Learn suosittelee `apply` ja sen jälkeen `deploy` kaikessa, mikä ylittää nopean
testin, sillä näin muutokset voidaan tarkistaa ja tallentaa versionhallintaan.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Vaihe 6. Vertaa lähtötasoa ja optimoitua versiota

Kutsu agenttia uudelleen samalla kysymyksellä ja vertaa tulosta vaiheeseen 1.

### Vaihe 7. Hallitse suorituksia

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` toimii vain, kun työ on jonossa tai käynnissä. `download` noutaa ehdokkaan tiedoston, jossa
ilmoitetaan (esimerkiksi jäljitysanalyysin raportti); hae tiedostopolut komennolla
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Tulosten lukeminen

Validoinnin todellinen suoritus (8 tehtävää, 2 arvioijaa, `--max-candidates 2`, noin 16 minuuttia):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Näin luet tuloksia:

- Pisteytys on yhdistelmäarvo välillä 0,0–1,0. Learn käsittelee alle 0,03:n parannuksia kohinana. Tämä parannus
  (+0.28) on suuri, mutta se perustuu **8 tehtävään**, joten pidä sitä merkkinä, älä todisteena.
- **Kustannus tehtävää kohti** on tärkeä. Voittajan kustannus tehtävää kohti on noin 2,7 kertaa suurempi kuin perustason.
- **Tarkista muutokset ennen käyttöönottoa.** Voittajan ohjeet kasvoivat yhdestä rivistä noin 66 sanaan
  ja sisälsivät tietojoukosta poimittuja lainattuja nimiä ja vastauksia. Tämä on **ylisovittamista testijoukkoon**.
  Testaa käyttöönotettua agenttia uudelleen tehtävillä, joita optimointityökalu ei ole nähnyt (erillisessä tiedostossa tai Lesson 3:n
  arvioinnilla) ennen sen käyttöönottoa.
- Jos kaikkien ehdokkaiden pisteet jäävät perustasoa pienemmiksi, älä ota niitä käyttöön. Se on kelvollinen tulos.
- Kun perustason pisteet ovat jo 1,0, työ päättyy ennenaikaisesti ("kaikki ehdokkaat saavuttavat jo
  täydet pisteet"). Kaksi validointiajoa osoitti tämän: kun perustaso täyttää jo tuomarin vaatimukset,
  optimointityökalulla ei ole mitään parannettavaa, joten tee tietojoukosta vaikeampi tai jätä optimointi tekemättä.

Validoinnin käytännön havainnot:

- `builtin.task_adherence` yksin sai ytimekkään perustason pisteiksi 1,0, koska agentti noudatti omaa
  ohjettaan. Lisäämällä `builtin.response_completeness` sekä `ground_truth` jokaiselle riville saatiin
  heikkous esiin. Valitse arvioijat, jotka mittaavat sitä, mitä haluat parantaa.
- Ladatuissa tehtäväkohtaisissa tuloksissa tuomarin perusteluissa ei viitattu tehtäväkohtaiseen
  `criteria`, joten älä luota pelkästään niihin; käytä `ground_truth` ja arvioijia.
- Yhdessä ajossa pelkkiä työkaluja sisältävä ehdokas sai perustasoa pienemmät pisteet. Ehdokkaat voivat olla huonompia.
- `apply` kirjoittaa `.agent_configs/<candidate>/`, varmuuskopiokansion ja asettaa `baseline_opt_<job>` palvelun alle
  `OPTIMIZATION_CANDIDATE_ID` tiedostossa `env` kohdassa `azure.yaml`, minkä perusteella
  `load_config()` valitsee ehdokkaan jälkeenpäin. `azd deploy <service-name>`.
- CLI kirjoittaa uudelleen `metadata.yaml` käyttäen avainta `tool_file` (yksikössä).
- `azd ai agent init` kirjoitti projektisi päätepisteen tiedostoon `azure.yaml`; älä lisää kyseistä tiedostoa versionhallintaan.

---

<a id="clean-up"></a>

## Siivoaminen

Optimointiajot jättävät projektiisi resursseja. Poista ne, kun olet valmis:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Suorita komento azd-projektikansiosta. `<service-name>` on avaimen alla kohdassa `services:` tiedostossa `azure.yaml`,
, joka voi olla eri kuin käyttöönotetun agentin `name:`. azd hylkää agentin nimen, joka ei ole myös palvelun nimi. Säilytä
sen jälkeen, kun agenttia on käytetty: ilman sitä palvelu voi vastata `--force` HTTP 409, koska istunnot estävät poistamisen.
Agentti ei ole ainoa luotu asia. Jokainen työ rekisteröi myös yhden

arvioinnin **rekisterin**
(`agent_optimization_eval_...`), yhden `opt-inline-...` **tietojoukon**, sekä yhden `eval-data-<timestamp>`
tietojoukon jokaista arviointiajoa kohti. Tämän oppitunnin validoinnissa kolme työtä jätti jälkeensä 3 arviointia ja
43 tietojoukkoa (40 arviointiajoa). Arviointikomennot tulevat `azure.ai.evaluations`
laajennuksesta ja tietojoukkokomennot erillisestä `azure.ai.dataset` laajennuksesta. Molemmat ovat
**beetavaiheessa**, eikä `microsoft.foundry` paketti sisällä kumpaakaan. Asenna ne ja poista sitten
jäljelle jääneet resurssit azd-projektikansiosta:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Arvioinnin poistaminen poistaa sen ajot mutta ei tietojoukkoja, joten poista molemmat. Etuliitettä `eval-data-`
käytetään myös muiden `azd ai eval` työnkulkujen jättämissä tietojoukoissa, esimerkiksi
[Lesson 13:ssa](../lesson-13-agent-cicd/README.md), joten avaa tietojoukko ja tarkista sen rivit sekä luonti
aika ennen kuin poistat sen etuliitteen perusteella. Versiossa 1.3.1 ei ole `optimize delete` komentoa, joten työt jäävät
`optimize list` historiaan.

---

## Vianmääritys

| Oire | Todennäköinen syy | Korjaus |
| --- | --- | --- |
| `optimize` palauttaa HTTP 400 -virheen | Tilausta ei ole hyväksytty esiversiota varten | Pyydä käyttöoikeutta Microsoft-yhteyshenkilöltäsi (Learn). |
| `legacy optimization/eval configuration is not supported` | Vanha agentti `eval.yaml` tai `--config` tiedosto, jonka ylimmän tason `agent` avain on | Käytä lippuja, `--eval`tai ajantasaista optimointipyyntötiedostoa. |
| `a dataset is required` / `at least one evaluator is required` | Puuttuu `--dataset` tai `--evaluator` | Anna molemmat. |
| `optimization_model ... required` | Ei `--optimize-model` | Anna käyttöönotettu `gpt-5.1` malli. |
| Käynnistyksen yhteydessä ei löytynyt määritystä | `.agent_configs/baseline` ei ole otettu käyttöön | Pidä kansio kohteen vieressä `main.py` ja poissa kohteesta `.agentignore`. |
| Työ jumissa | Palveluongelma | `azd ai agent optimize cancel <operation-id>` ja yritä uudelleen. |
| HTTP 429 | Jaetun mallin kiintiö | Odota ja yritä uudelleen; käytä vähemmän rivejä ja ehdokkaita. |

---

## Lähteet

- [Mikä on agentin optimointityökalu?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Valmistele agenttisi optimointia varten](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimoi agentin ohjeet, taidot, työkalut ja mallit](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Luo arviointitietojoukko ja arvioijat](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agentin optimointityökalun kustannukset ja tokenien käyttö](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Pika-aloitus: Isännöidyn agentin optimointi](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Seuraavat vaiheet

- Takaisin kohtaan [Lesson 3: Agenttien arvioinnit](../lesson-3-agent-evals/README.md) parempien arvioijien rakentamiseksi.
- Seuraavaksi [Lesson 12: Tuotannon valvonta](../lesson-12-production-monitoring/README.md) optimoidun agentin seuraamiseksi tuotannossa.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->