# Oppitunti 9: Optimoi agenttisi Agent Optimizerilla (esikatselu)

Oppitunnilla [Oppitunti 3](../lesson-3-agent-evals/README.md) mittasit agentin. Nyt annat Microsoftin
Foundryn **parantaa sitä puolestasi**. Agentin **optimointityökalu** suorittaa agenttisi pienellä testijoukolla,
arvioi vastaukset, ehdottaa parempia määrityksiä, arvioi myös ne ja kertoo, mikä niistä voitti.
Tarkistat voittajan, otat sen käyttöön ja otat uuden version käyttöön.

> **Esikatselu.** Agentin optimointityökalu ja `azd ai agent optimize` komento ovat **esikatselussa**
> (Microsoft Learn tarkistettu 10. joulukuuta 2026). Tämä tarkoittaa, että komennot, liput ja tulosteet voivat
> muuttua julkaisujen välillä. Lisäksi
> [Microsoft Azure -esikatselujen lisäkäyttöehdot](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ovat voimassa, ja tilauksesi on ehkä lisättävä sen sallittujen tilausten luetteloon (Learn ilmoittaa HTTP 400 -virheen kohdalla
> `optimize` viestin ”subscription not on allow list”). Kiinnitä työkalujesi versiot ja tarkista
> `azd ai agent optimize --help` ennen kuin luotat lippuun. Jokainen suoritus **kutsuu mallejasi ja
> agenttiasi**, ja siitä aiheutuu kuluja.

> **Mitä tässä repositoriossa on validoitu.** Suoritettu reaaliajassa 10. joulukuuta 2026 komennolla `azd` 1.40.2 ja
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (suoraan annetut liput, `gpt-5.1` molemmille
> malleille, 2 ehdokasta), `status`, `status --candidate`, `list`, `download`, `apply`, voittajan
> uudelleenkäyttöönotto ja kutsuminen sekä siivouskomennot (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **Ei varmennettu reaaliajassa:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, eikä `cancel` käynnissä olevan työn
> (peruuttaminen valmiin työn kohdalla palauttaa virheen). Offline-testit tarkistavat komennot, liput ja esimerkkitiedostot.

## Oppimistavoitteet

Tämän oppitunnin päätteeksi osaat:

- Selittää, mitä agentin optimointityökalu muuttaa (ohjeita, työkalujen kuvauksia ja mallia) ja mitä se
  ei koskaan muuta (koodiasi, työkalujen logiikkaa tai parametrien tyyppejä).
- Valmistella isännöidyn agentin **optimointivalmiiksi** käyttämällä `load_config()` ja `.agent_configs/baseline/` kansiota.
- Kirjoittaa pienen arviointiaineiston, jossa on tehtäväkohtaiset kriteerit, ja suorittaa koko työnkulun: perustaso, aineisto,
  arvioija, tavoite, ehdokkaat, tila, käyttöönotto tai käyttöön vieminen, lataus, peruutus ja luettelointi.
- Lukea tulostaulukkoa ja päättää, onko pisteiden nousu todellinen.
- Valita **optimoinnin**, **ohjeiden muokkaamisen itse** ja **Oppitunnin 3 arvioinnin suorittamisen välillä**.

---

## Edellytykset

1. [Oppitunti 3](../lesson-3-agent-evals/README.md) (arvioinnit) ja
   [Oppitunti 4](../lesson-4-agentdeployment/README.md) (otit käyttöön isännöidyn agentin lähdekoodista).
2. Microsoft Foundry -projekti alueella, jossa
   [isännöidyt agentit ovat saatavilla](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   Isännöityjen agenttien optimointi on saatavilla kaikkialla, missä isännöidyt agentitkin, paitsi Norjan itäisellä alueella.
3. Roolit: **Foundry User** projektissa (käyttöönottoa, kutsumista ja optimointien suorittamista varten). Projektin tai mallin käyttöönoton luominen edellyttää
   laajempia oikeuksia, kuten (Owner- tai Contributor-roolia sekä roolimääritysten tekemiseen tarvittavaa roolia).
4. Projektissa oleva **`gpt-5.1` käyttöönotto** . Tässä oppitunnissa sitä käytetään agentille, *arviointimallille*
   (vastausten pisteyttämiseen) ja *optimointimallille* (ehdokkaiden kirjoittamiseen). Käytä `gpt-5.1` kaikissa kolmessa.
   Tarkista [mallien käytöstäpoistoaikataulu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   ennen kuin suunnittelet mallin käytön sen varaan.
5. Työkalut: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** ja
   **`azure.ai.agents` 1.3.1** laajennus (`azd extension install azure.ai.agents`), Python 3.12 tai uudempi.
6. **Kustannukset.** Yhdessä suorituksessa, jossa on 8 tehtävää, 1 arvioija ja 2 ehdokasta, agentti arvioidaan seuraavilla
   (1 perustasolla + 2 ehdokkaalla) × 8 rivillä, ja arvioija pisteyttää jokaisen vastauksen. Learnin arviointikaava
   on kohdassa [Agentin optimoinnin kustannukset ja tunnusten käyttö](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Arvio eikä portaalissa näkyvä luku ole kulutusraja. Poista luomasi resurssit (katso
   [Siivoaminen](#clean-up)).

> **Turvallisuus ensin.** Suorituksen aikana optimointityökalu **kutsuu agenttisi työkaluja oikeasti**, agentin
> käyttöoikeuksilla. Älä koskaan optimoi agenttia, jonka työkalut kirjoittavat, lähettävät tai poistavat mitään
> oikeassa järjestelmässä. Tämän oppitunnin työkalut lukevat vain kuvitteellisia muistissa olevia tietoja.

---

## 1. Mitä optimointityökalu tekee (ja mitä se ei tee)

Annat optimointityökalulle **perustason** (määrityksen, jonka agenttisi lataa tällä hetkellä), **aineiston**
(tehtävineen ja tarkistuksineen), **arvioijat** (pisteytystavan) ja **tavoitteen**. Sen jälkeen se suorittaa silmukan:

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
| **Ohjeita** (`instructions.md`) | Python-koodiasi, kehystäsi tai isännöintisovitinta |
| **Työkalujen kuvauksia** ja parametrien kuvauksia (`tools.json`) | Työkalujen logiikkaa, parametrien tyyppejä, oletusarvoja tai pakollisia kenttiä |
| **Taitoja** (a `skills/` kansio, vain isännöidyille agenteille; ei käytössä tässä oppitunnissa) | Tietojasi, tietämyslähteitäsi tai infrastruktuuriasi |
| **Mallia** (vain jos annat sille muita käyttöönottoja, joista se voi etsiä `--target-model`) | Aineistoa ja arvioijia |

Agenttisi kutsuu `load_config()` käynnistyessään. Kun suoritusta ei ole aktiivisena, se palauttaa perustason; suorituksen aikana
palvelu ohjaa *saman koodin* käyttämään ehdokasta, joten sinun ei tarvitse muokata koodia sen kokeilemiseksi.

### Minkä tyyppinen agentti?

Learnin yleiskatsauksen mukaan **kehoteagentit** optimoidaan Foundry-portaalissa (-välilehdellä **Optimize**
-välilehdellä) ja **isännöidyt agentit** Azure Developer CLI:llä. Tässä oppitunnissa käytetään CLI:tä, joten kohteena on
pieni **isännöity agentti**. Kehoteagentit eivät vaadi koodimuutoksia, ja portaali näyttää kustannusarvion
ennen lähettämistä. Siksi kehoteagentin kanssa kannattaa myöhemmin kokeilla portaalia
([Pika-aloitus: kehoteagentin optimointi](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### Optimointi, manuaalinen muokkaus vai arviointi?

| Tilanne | Käytä |
| --- | --- |
| Et vielä tiedä, onko agentti hyvä | Tee ensin [Oppitunnin 3](../lesson-3-agent-evals/README.md) arviointi. Optimointi ilman luotettavaa perustasoa on rahan haaskausta. |
| Yksi selkeä virhe (väärä sävy tai puuttuva sääntö) | Muokkaa ohjeita itse. Se on nopeampaa ja maksutonta. |
| Useita pieniä heikkouksia eri tehtävissä tai haluat kokeilla useita uudelleenkirjoituksia ja malleja tasapuolisesti | Optimointityökalu: se testaa jokaisen ehdokkaan samalla aineistolla. |
| Heikkous liittyy työkalukoodiin, tietoihin tai hakuun | Korjaa koodi tai tiedot. Optimointityökalu muuttaa vain sitä, mitä malli lukee. |
| Agentti saa jo lähes parhaat pisteet | Parannettavaa ei juuri ole: Learn pitää alle 0,03:n parannuksia ”kohinana”. |

---

## 2. Esimerkki: tarkoituksella heikko perehdytysagentti

`onboarding-agent/` on fiktiivistä yritystä varten tehty pieni isännöity agentti (Contoso). Sillä on kolme
vain luku -työkalua (kollegoiden etsimiseen, oppimispolun löytämiseen ja tarkistuslistan hakemiseen). Sen perustaso on heikko
tarkoituksella, jotta optimointityökalulla on jotain korjattavaa:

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

`main.py` muodostaa koko integraation:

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

Koska perustason ohjeissa sanotaan ”kymmenen sanaa tai vähemmän”, agentti ei voi luetella tarkistuslistaa eikä
palauttaa toimivaa koodia, joten tehtävien `ground_truth` mukainen kattavuus on heikko. Optimointityökalu paikkaa tämän puutteen.

### Aineisto

Aineisto on **JSONL-tiedosto**: jossa on yksi tehtävä kullakin rivillä sekä yksilöllinen `name`, `query`ja valinnaiset tehtäväkohtaiset
`criteria` (kukin on `name` sekä tarkka ja testattava `instruction`). Valitsemasi arvioijat suoritetaan jokaiselle
tehtävälle; kriteerit lisäävät tehtäväkohtaisia tarkistuksia.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Pidä aineisto oppimisen aikana 3–10 tehtävän kokoisena. Sisällytä reunatapauksia, (kuten tuntematon aihe tai soveltamisalan ulkopuolinen
pyyntö), sillä heikot ohjeet pettävät juuri niissä.

---

## 3. Käytännön harjoitus

Suorita kaikki komennot kohteesta `lesson-9-agent-optimizer`. Käytä **uutta ja yksilöllistä agentin nimeä**. Foundry-agentit
ovat projektin sisällä nimeltään yksilöllisiä, joten saman nimen käyttäminen luo agentista uuden version.

### Vaihe 1. Luo azd-projekti ja ota perustaso käyttöön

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

*Havainto: perustason agentti vastaa lyhyesti, enintään kymmenellä sanalla.*

> Jos `init` ilmoittaa, ettet ole kirjautunut sisään, tai yrittää kloonata mallin GitHubista, suorita se
> git-repositoriossa (eli kurssin kloonatussa repositoriossa) ja yritä uudelleen; komennolla `--debug` se onnistui meillä, vaikka
> pelkkä komento ei toiminut. Ympäristössämme kirjautuminen oli epäluotettava; kyse ei ollut dokumentoidusta toiminnasta.

### Vaihe 2. Suorita optimointityökalu

Yksinkertaisimmassa muodossa aineisto ja arvioijat annetaan suoraan. `builtin.task_adherence` arvioi
tekikö agentti pyydetyn; `builtin.response_completeness` vertaa jokaista vastausta
rivin `ground_truth`kriteereihin, mikä paljastaa liian lyhyet perustason vastaukset.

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
| `--evaluator` | Valmiiksi määritetty tai mukautettu arvioija. Lisää muita toistamalla lippu. |
| `--eval-model` | Malli, joka **pisteyttää** vastaukset. |
| `--optimize-model` | Malli, joka **kirjoittaa** ehdokkaat (`gpt-5.1` tällä kurssilla). Pakollinen. |
| `--goal` | `improve_quality` (oletus) tai `reduce_cost`. |
| `--max-candidates` | Luotavien ehdokkaiden määrä. Learnin mukaan kahdella ehdokkaalla kestää noin 5–10 minuuttia; oletusarvo on 5. |
| `--target-model` | Muut käyttöönotot, joita voi hakea palvelevaksi malliksi. Käytä yhdessä lipun `--goal reduce_cost`kanssa. Agentin nykyistä mallia vastaava malli jätetään pois. |
| `--no-wait` | Lähetä ja palauta toiminnon tunnus odottamisen sijaan. |

> `azd` Versiossa 1.40.2 komento `azure.ai.agents` 1.3.1 **hylkää vanhan agentin `eval.yaml`**. Jos
> vanhoissa muistiinpanoissasi mainitaan se, luo arviointi komennolla `azd ai eval init` (katso
> [Arviointiaineiston ja arvioijien luominen](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> ja anna parametriksi `--eval <name>`, tai käytä lippua `--config` optimointipyyntötiedoston kanssa.

### Vaihe 3. Seuraa suoritusta

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Kahden ehdokkaan suoritus kestää noin 8–16 minuuttia 8 tehtävän aineistolla. Ehdokkaan tilana voi näkyä `-`
jos haku pysähtyy ennen validoinnin valmistumista; suoritus onnistuu silti.

### Vaihe 4. Tarkista ehdokas

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Vaihe 5. Ota voittaja käyttöön, tarkista muutokset ja ota se uudelleen käyttöön

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` kirjoittaa ehdokkaan kohteeseen `.agent_configs/<candidate-id>/` ja `azd deploy` ottaa sen käyttöön.
`azd ai agent optimize deploy --candidate <candidate-id>` luo version suoraan
API:n kautta muuttamatta tiedostojasi. Learn suosittelee `apply` ja sen jälkeen `deploy` kaikessa muussa kuin nopeassa
testissä, sillä silloin muutos voidaan tarkistaa ja tallentaa lähdekoodin hallintaan.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Vaihe 6. Vertaa perustasoa ja optimoitua versiota

Kutsu agenttia uudelleen samalla kysymyksellä ja vertaa vastausta vaiheen 1 tulokseen.

### Vaihe 7. Hallitse suorituksia

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` toimii vain, kun työ on jonossa tai käynnissä. `download` hakee tiedoston, jonka ehdokas
määrittää (esimerkiksi jäljityksen analyysiraportin); hae polut komennolla
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Tulosten lukeminen

Validoinnin oikea suoritus (8 tehtävää, 2 arvioijaa, `--max-candidates 2`, noin 16 minuuttia):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Näin luet tuloksia:

- Pisteet ovat yhdistelmäpisteet välillä 0,0–1,0. Learn pitää alle 0,03:n parannuksia kohinana. Tämä parannus
  (+0.28) on suuri, mutta se perustuu **8 tehtävään**, joten pidä sitä signaalina, älä todisteena.
- **Kustannus tehtävää kohti** on tärkeä. Voittaja maksaa tehtävää kohti noin 2,7 kertaa enemmän kuin lähtötaso.
- **Tarkista erot ennen käyttöönottoa.** Voittavat ohjeet kasvoivat yhdestä rivistä noin 66
  ja niihin lisättiin tietojoukosta lainattuja nimiä ja vastauksia. Tämä on **testijoukkoon ylisovittamista**.
  Testaa käyttöön otettu agentti uudelleen tehtävillä, joita optimoija ei ole nähnyt (erillisessä tiedostossa tai Oppitunnin 3
  arvioinnissa) ennen käyttöönottoa.
- Jos jokaisen ehdokkaan pisteet jäävät lähtötasoa pienemmiksi, älä ota sitä käyttöön. Se on täysin kelvollinen tulos.
- Kun lähtötaso saa jo 1,0 pistettä, työ päättyy ennenaikaisesti ("kaikki ehdokkaat saavat jo
  täydet pisteet"). Kaksi validointiajoa osoitti tämän: lähtötaso, joka jo läpäisee arvioijan
  ei anna optimoijalle mitään parannettavaa, joten tee tietojoukosta vaikeampi tai jätä optimointi väliin.

Käytännön havaintoja validoinnista:

- `builtin.task_adherence` yksinään sai tiiviin lähtötason pisteiksi 1,0, koska agentti noudatti omaa
  ohjettaan. Lisäämällä `builtin.response_completeness` sekä yhden `ground_truth` jokaiselle riville paljastui heikkous. Valitse arvioijat, jotka mittaavat juuri sitä, mitä haluat parantaa.
  paljasti heikkouden. Valitse arvioijat, jotka mittaavat juuri sitä, mitä haluat parantaa.
- Ladattujen tehtäväkohtaisten tulosten arvioijan perusteluissa ei viitattu tehtävätason
  `criteria`arvioijaan, joten älä luota niihin yksin; käytä `ground_truth` ja arvioijia.
- Yhdessä ajossa pelkkiä työkaluja sisältävä ehdokas sai lähtötasoa pienemmät pisteet. Ehdokkaat voivat olla huonompia.
- `apply` kirjoittaa `.agent_configs/<candidate>/`, varmuuskopiokansion ja määrittää `baseline_opt_<job>` -asetuksen
  `OPTIMIZATION_CANDIDATE_ID` palvelun alle `env` tiedostoon `azure.yaml`, jonka perusteella
  `load_config()` valitsee ehdokkaan `azd deploy <service-name>`.
- CLI kirjoittaa uudelleen `metadata.yaml` käyttäen avainta `tool_file` (yksikössä).
- `azd ai agent init` kirjoitti projektisi päätepisteen tiedostoon `azure.yaml`; älä lisää tätä tiedostoa versionhallintaan.

---

## Siivoaminen

Optimoijan ajot jättävät projektiisi resursseja. Poista ne, kun olet valmis:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Suorita se azd-projektikansiosta. `<service-name>` on avain kohdassa `services:` tiedostossa `azure.yaml`,
joka voi poiketa käyttöön otetun agentin `name:`-arvosta. azd hylkää agentin nimen, joka ei ole myös
palvelun nimi. Säilytä `--force` sen jälkeen, kun agenttia on käytetty: ilman sitä palvelu voi vastata
HTTP 409 -virheellä, koska istunnot estävät poistamisen.

Agentti ei ole ainoa luotu asia. Jokainen työ rekisteröi myös yhden **arvioinnin**
(`agent_optimization_eval_...`), yhden `opt-inline-...` **tietojoukon**, ja yhden `eval-data-<timestamp>`
tietojoukon jokaista arviointiajoa varten. Tämän oppitunnin validoinnissa kolme työtä jätti jälkeensä 3 arviointia ja
43 tietojoukkoa (40 arviointiajoa). Arviointikomennot tulevat `azure.ai.evaluations`
laajennuksesta ja tietojoukkokomennot erillisestä `azure.ai.dataset` laajennuksesta. Molemmat ovat
**Beta**, -versioita, eikä `microsoft.foundry` paketti sisällä kumpaakaan. Asenna ne ja poista sitten
azd-projektikansioon jääneet tiedostot:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Arvioinnin poistaminen poistaa sen ajot mutta ei tietojoukkoja, joten poista molemmat. Myös `eval-data-`
etuliitettä käytetään tietojoukoissa, joita muut `azd ai eval` työnkulut jättävät jälkeensä, esimerkiksi
[Oppitunnissa 13](../lesson-13-agent-cicd/README.md), joten avaa tietojoukko ja tarkista sen rivit ja luonti
aika ennen kuin poistat mitään etuliitteen perusteella. Versiossa 1.3.1 ei ole `optimize delete` komentoa, joten työt jäävät
`optimize list` historiaan.

---

## Vianmääritys

| Oire | Todennäköinen syy | Korjaus |
| --- | --- | --- |
| `optimize` palauttaa HTTP 400 -virheen | Tilausta ei ole hyväksytty esiversiota varten | Pyydä käyttöoikeutta Microsoft-yhteyshenkilöltäsi (Learn). |
| `legacy optimization/eval configuration is not supported` | Vanha agentti `eval.yaml` tai `--config` tiedosto, jonka ylimmän tason `agent` avain on | Käytä valitsimia, `--eval`tai ajantasaista optimointipyyntötiedostoa. |
| `a dataset is required` / `at least one evaluator is required` | Puuttuu `--dataset` tai `--evaluator` | Välitä molemmat. |
| `optimization_model ... required` | Ei `--optimize-model` | Välitä käyttöön otettu `gpt-5.1` malli. |
| Käynnistyksessä ei löydy määritystä | `.agent_configs/baseline` ei ole otettu käyttöön | Pidä kansio samassa hakemistossa kuin `main.py` äläkä sijoita sitä `.agentignore`. |
| Työ jumissa | Palveluongelma | `azd ai agent optimize cancel <operation-id>` ja yritä uudelleen. |
| HTTP 429 | Jaetun mallin kiintiö | Odota ja yritä uudelleen; käytä vähemmän rivejä ja ehdokkaita. |

---

## Lähteet

- [Mikä on agenttioptimoija?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Valmistele agenttisi optimoijaa varten](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimoi agentin ohjeet, taidot, työkalut ja mallit](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Luo arviointitietojoukko ja arvioijat](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Agenttioptimoijan kustannukset ja tunnusten käyttö](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Pika-aloitus: Isännöidyn agentin optimointi](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Seuraavat vaiheet

- Takaisin aiheeseen [Oppitunti 3: Agenttien arvioinnit](../lesson-3-agent-evals/README.md) vahvempien arvioijien rakentamiseksi.
- Seuraavaksi [Oppitunti 12: Tuotannon valvonta](../lesson-12-production-monitoring/README.md) optimoidun agentin seuraamiseksi tuotannossa.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Vastuuvapauslauseke**:
Tämä asiakirja on käännetty käyttämällä tekoälypohjaista käännöspalvelua [Co-op Translator](https://github.com/Azure/co-op-translator). Vaikka pyrimme tarkkuuteen, otathan huomioon, että automaattiset käännökset saattavat sisältää virheitä tai epätarkkuuksia. Alkuperäinen asiakirja sen alkuperäiskielellä on virallinen lähde. Tärkeissä asioissa suositellaan ammattimaista ihmiskäännöstä. Emme ole vastuussa tämän käännöksen käytöstä aiheutuvista väärinymmärryksistä tai tulkinnoista.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->