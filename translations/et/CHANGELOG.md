# Muudatuste logi

Kõik olulised muudatused **Building AI Agents from Zero to Production** on dokumenteeritud siin&#46;

Vorming põhineb väljaandel [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
See kursus on pidevalt täienev õppekava, mitte versioonitud tarkvarapakett, seega on kirjed rühmitatud
muudatuste jõustumise kuupäeva, mitte semantilise versiooninumbri järgi&#46;

## 10&#46; detsember 2026

- Lisati [Õppetund 8&#58; majutatud agendid teie enda AKS&#45;klastris](./lesson-8-hosted-agents-on-aks/README.md)
  jaoks **eelvaate** too&#45;oma&#45;AKS&#45;i võimalust&#46; Käsitletakse, millal see valida, ühist töö
  mudelit ja identiteete ning eelvaate piiranguid (sealhulgas lähtekoodi juurutamise puudumist, mistõttu on vaja
  konteineripilti), võrku ja õigusi ning juurutamise, käivitamise ja jälgimise
  ülevaadet&#46; See sisaldab konteineripõhist näidisagenti, millel on `azure.yaml` mis kasutab
  `agentHosting`, ning võrguühenduseta `aks_preflight.py` tööriista, mis kontrollib AKS&#45;klastri vastavust
  dokumenteeritud nõuetele&#46; Kaasas on uus `aks-hosted-agents` oskus ja võrguühenduseta testid&#46;
  Näidisagenti ja selle konteineripilti käitati aktiivse `gpt-5.1` juurutuse vastu väljaspool AKS&#45;i&#46;
  Klastri ettevalmistamisel, AKS&#45;i juurutamisel ja jälgimisel järgitakse Microsoft Learn’i ja ametlikku
  näidist, kuid neid toiminguid pole algusest lõpuni läbi proovitud, sest selleks on vaja eelvaatefunktsioonidega tellimust ja
  tasulisi Kata&#45;sõlmi&#46;
- Lisati [salvestatud viiba agendi ja Microsoft Copiloti harnessi labor](./lesson-2-agent-development/saved-agents/README.md).
  Õppijad saavad võrrelda versioonitud viiba määratlust, eelvaate harness’it, millel on vestluspõhine
  failide tööruum, ning olemasolevat majutatud Pythoni käituskeskkonda&#46; Harnessi näidis lubab faile lugeda/ja kirjutada
  ilma kesta käskude, veebiandmete hankimise või alamagentide kasutamist lubamata&#46;
- Käivitatavad näidised uuendati ühilduvatele, fikseeritud versiooniga SDK komponentidele&#46; Parandati DevUI registreerimine,
  vektorihoidla indekseerimine, hindamise sisendid, majutatud juurutamine, ChatKiti vestluse taasesitus,
  autenditud Toolboxi avastamine ja A2A päringu/ning vastuse käsitlemine&#46;
- Laiendati [kursuse CI&#45;d](./README.md#validate-the-samples) baitkompileerimisest ja muudetud dokumendi
  linkidest käitusaja lepingutestide, kasutajaliidese kontrollide, konteinerite ehitamiseni, mille käigus käivitatakse õppetunni 4 majutatud agent ja õppetunni 8 AKS&#45;agendid, azd definitsioonide kontrollide ning kogu hooldatava Markdowni kontrollimiseni&#46;
  Tõmbepäringud ja iganädalased käivitused ei vaja Azure’i mandaate&#46; Eraldi käsitsi tehtav suitsutest võib
  olla suunatud olemasolevale majutatud, vaikeviiba või hallatava harness’i juurutusele&#46; GitHub Actionsi
  töövooge kontrollitakse actionlintiga, sealhulgas õppetunni 13 juurutamise ja hindamise malle&#46;
  Esimene GitHubi hallatav käivitus leidis kaks viga, mida kohalikud käivitused ei tuvastanud&#58; lychee 0&#46;24 pakkis
  oma arhiivi ümber, mistõttu viidete kontrollija kasutab nüüd
  versiooni 2&#46;9&#46;0, ja konteinerite sondid `lychee-action` proovivad nüüd uuesti iga ühendusvea korral, sest Linuxi Docker lähtestab avaldatud pordiga ühenduse
  kuni konteineris töötav server kuulab ühendusi&#46;
  Dependabot laiendati GitHub Actionsist seitsme fikseeritud versiooniga Pythoni nõudekomplektini, ChatKiti
- kasutajaliidese ja konteinerite baastõmmisteni&#46; Uuendused koondatakse iganädalastesse tõmbepäringutesse pärast
  seitsmepäevast ooteaega, nii et kursuse valideerimistöövoog jõuab need enne ühendamist testida&#46;
  Valideeritud tööriistakomplekt viidi versioonidele
- azd 1&#46;40&#46;2 **ja** Foundry agendilaiendusele 1&#46;3&#46;1 **varem**
  (&#46; Tõmbepäringud testivad neid fikseeritud versioone&#46; Iganädalane käivitus testib ka `1.0.0-beta.22`)azd uusimat versiooni ja
  , mis on õppetundides õpetatav paigaldusviis, et uus ülesvoolu väljalase ilmuks sinna `azd ext install microsoft.foundry`enne, kui see õppijateni jõuab&#46;
  Komplekt ei sisalda beeta&#45;hindamiste laiendust
  `microsoft.foundry` , mida kasutab
  (`azure.ai.evaluations`ega beeta&#45;andmestiku laiendust `azd ai eval`) , mida kasutab
  (`azure.ai.dataset`; õppetundides, kus neid vaja läheb, paigaldatakse need eraldi&#46; `azd ai dataset`)Puhta paigalduse test näitas, et õppetunni 9 koristustoimingu andmestikukäsud ei läbinud
  dokumentatsiooni kontrolli enne selle laienduse fikseeritud versiooni määramist&#46;
  Lisati võrguühenduseta hoidla lepingutestid
- &#46; CI (`tests/test_repository_contracts.py`)kontrolli käivitamine tahtlikult vigase manifesti vastu näitas, et
  ei kontrolli `azd ai agent doctor --local-only` koodipõhise juurutuse sisenemispunkti olemasolu, seega kontrollivad testid iga azd definitsiooni projekti
  kausta, sisenemispunkti, Dockerfile’i ja dokumenteeritud muutujaid&#46; Testid annavad ka vea, kui testikomplekt pole
  CI&#45;ga ühendatud, ning otsivad lähtekoodist aegunud mudeleid, pärandkliente ja aktiivseid tunnuseid või saladusi&#46;
  Kinnitati, et iga reegel tuvastab ette lisatud rikkumise, avaldamata leitud väärtust&#46;
  Lisati dokumentatsiooni kontroll,
- , mis lahendab `.github/scripts/check_azd_docs.py`Markdowni näidetes ja GitHub Actionsi `azd` plokkides olevad käsud installitud CLI
  abil ning ebaõnnestub `run:` tundmatu alamkäsu või lipu korral&#46; See käivitub CI&#45;s laienduste fikseeritud versioonide vastu, mis on määratud failis `--help`, ja igal nädalal uusima väljalaske vastu, nii et ümbernimetatud lipp avastatakse
  enne, kui õppija sellega kokku puutub&#46; Viimane kohalik käivitus kontrollis puhtas azd konfiguratsioonis, kuhu olid paigaldatud ainult
  `.github/azd-extensions.txt`fikseeritud laiendused, 337 käsku
  64 eraldiseisvat
  ning aegunud käske ei leitud&#46; Varasemas kontrollis (kuue ette lisatud veaga dokumendis teatati kõigist kuuest veast&#46;) Dokumenteeriti mudeli elutsükkel ja lisati iganädalane kontroll&#46; Microsoft Learn loetleb mudeli
  kasutuse lõpetamise kuupäevaks
- 17&#46; märtsi 2027 ja mudeli `gpt-5-codex` kasutuse lõpetamise kuupäevaks 13&#46; juuli 2027, seega ütlevad juur&#45;README ja
  nüüd seda ning `gpt-5.1` selgitavad, kuidas uuemale mudelile üle minna&#46; `AGENTS.md` loeb Learnist mudelite
  kasutuselt kõrvaldamise ajakava, leiab lähtekoodis nimetatud mudelid ja annab hoiatuse 180 päeva enne kasutuselt kõrvaldamist ning `.github/scripts/check_model_lifecycle.py` annab vea 60 päeva enne seda&#46; See käivitub iganädalase ajakava alusel, mitte tõmbepäringute puhul&#46; Kursuse mudelid
  ise ei muutu ja nende kuupäevade eel tuleb endiselt otsus teha&#46;
  Õppetunde 1–7 katsetati aktiivse Microsoft Foundry projekti vastu
  ja leitu põhjal tehti parandused&#46;
- Õppetunni 7 klient loeb nüüd enne serveri kutsumist A2A Agent Cardi ning server ei korda enam (`gpt-5.1`) lõplikku vastust&#46; Õppetunni 4 majutatud agendi esimene aktiivne suitsutest vastas teemavälisele
  päringule, mistõttu muudeti selle ulatuse juhised rangemaks ja kogu suitsutestide komplekt läbib nüüd testid&#46; Üht
  õppetunni 2 näidist, mis vajab isiklikku GitHubi tokenit, ei käivitatud ning õppetunni 5 oma
  salvestusruumi ja võimaluste hosti samme ei proovitud aktiivselt&#46;
  Lisati
  Õppetund 9&#58; agendi optimeerija
- eelvaatega [, koos hindamisel põhineva optimeerimis&#45; ja kandidaatide ülevaatamise tsükliga&#46; Aktiivses testis parandas võitnud variant mõõdetud](./lesson-9-agent-optimizer/README.md) (skoori, kuid sobitus üleliia väikese andmestikuga, mistõttu nõuab õppetund enne kasutamist eraldi hindamist&#46;)Lisati
  Õppetund 10&#58; rutiinid
  eelvaatega
- , koos ajastatud ja [sündmustest käivitatavate agendikäivituste, käitamisajaloo, elutsüklihalduse ja koristamisega&#46; Ühekordseid ja viieminutilisi](./lesson-10-routines/README.md) (cron&#45;rutiine katsetati aktiivselt; sündmusepõhised käivitusteed on dokumenteeritud, kuid kontrollimata&#46;)Lisati
  Õppetund 11&#58; hääleagendid
  , mis käsitleb üldiselt saadaval olevat hallatava hääle
- kasutusteed ning reaalaja, telefoniteenuse ja seotud funktsioonide eelvaatepiiranguid&#46; Teksti sisestamise ja WAV&#45;i [kliente katsetati aktiivselt; puhast](./lesson-11-voice-agents/README.md)ja mikrofoni sisendit ei ole kontrollitud&#46;
  Lisati
  Õppetund 12&#58; tootmise jälgimine `azd deploy` , mis käsitleb
- Application Insightsi jälgi, KQL&#45;i ja pidevat hindamist&#46; Lõplikud filtreeritud käivituste, mahu ja [vigade päringud käivitati uuesti ning serveripoolsed agendi jäljed loetakse ühe korra&#46;](./lesson-12-production-monitoring/README.md)Lisati
  Õppetund 13&#58; agentide CI
  CD
- , koos GitHub Actionsi mallidega [võrguühenduseta tõmbepäringute kontrollide, etapi suitsutestide, hindamisväravate, juurutamise ja tagasipööramise jaoks&#46;/Käsud käivitati uuesti ajutise projekti vastu; ei GitHubi hallatavat käivitust ega](./lesson-13-agent-cicd/README.md)käivitatud&#46;
  Lisati
  Õppetund 14&#58; mälu ja oskused
  `azd pipeline config` eelvaatega
- , mis käsitleb [vestlusteülest mälu, kasutajate eraldatust, mälu kustutamist ja versioonitud korduvkasutatavaid oskusi&#46; SDK töövooge](./lesson-14-memory-and-skills/README.md) (katsetati aktiivselt;)CLI&#45;toiminguid ei ole kontrollitud&#46;
  2&#46; detsember 2026
  Lisati `azd ai skill` agenditüübi valimine

## õppetunnis 1&#58; Foundry viiba&#45;, häälepõhised viiba&#45; ja majutatud agendid;

### otsesed Responses API kutsed; Microsoft 365 Copiloti deklaratiivsed ja kohandatud mootoriga agendid; ning
- **Microsoft Copiloti harness kui käituskeskkonna valik, mitte eraldi agenditüüp&#46;** Lühikesed selgitused õppetundides 4–7 selle kohta, miks Developer Onboarding Agent kasutab majutatud
  agenti, kuidas tööriistakastid hõlmavad eri agenditüüpe ning kuidas sisseehitatud alamagendid erinevad võrgu kaudu ühendatud A2A partneritest&#46;
  Tootmise võrdlus, käituskeskkonna halduse kontrollnimekirja punkt ja stsenaariumide liigitamise harjutus
- õppetunnis 5 ning ajakohased lähteviited igas õppetunnis&#46;
  Muudeti
- Värskendus valideeriti Microsofti dokumentatsiooni põhjal kuupäeval
  2&#46; detsember 2026

### Microsofti
- Copiloti harness Foundrys on endiselt **eelvaates**. ning selle valik on võimalik ainult loomisel; mudeli toomist see ei toeta ja seda ei soovitata tootmises kasutada&#46;
  Eristati Copilot Studio versiooniuuenduse **(eelvaadet)**, , mis loob standardagendist uue harness&#45;agendi,
  Foundry loomisaegse käituskeskkonna valikust&#46;
- Parandati pärandjuhiseid&#58; **(Azure AI User → Foundry User)**, tasuta
  pidev jälitus →
- selgesõnaliselt seadistatav telemeetria, millega võivad kaasneda tasud; pooleliolev migratsioon → juba **migreeritud näidis ning Code Interpreteri väited → tarnitud ainult mudelipõhine kodeerimisnäidis&#46;**, Eraldati privaatvõrgundus põhilisest/standardse salvestusruumi valikust&#58; BYO virtuaalne võrgundus
  toetab mõlemat&#46; Säilitati Hosted Agenti ja Capability Hosti eristus&#46;
  Varasemad Toolboxi SDK väljavõtted märgiti ajaloolisteks või näitlikeks ning lisati viide ajakohastele haldusjuhistele
- ilma koodinäidiseid ega fikseeritud sõltuvusi muutmata&#46; Täpsustati, et migratsioonijuhend/kajastab juulikuu SDK signatuure, mitte praeguseid sõltuvuste versioone&#46;
  Juur&#45;README tulevikku suunatud majutusvõimaluste kohatäide asendati agenditüüpide ülevaatega ning
- GitHub Modelsi kasutuselt kõrvaldamise juhised muudeti minevikku&#46;
  Parandati teisaldatud ChatKiti ja A2A ressursside lingid, lisati Learn MCP dokumentatsiooni link selle
  programmilise lõpp&#45;punkti asemel ning eemaldati õppetunnist 4 olematu juurutusplaani kirje&#46;
- Aegunud
  Eemaldati
- Foundry deklaratiivsed töövood
  eelvaade

### lõpetati 1&#46; detsembril 2026 kasutuselt&#46; / Kasutage koodipõhist
- **orkestreerimist Microsoft Agent Frameworkiga majutatud agendis&#46; See ei lõpeta Agent (Frameworki töövoogude kasutamist&#46; Vt) teenuse migratsioonijuhiseid.** on endiselt 2026&#46; aasta juuli SDK viide, mitte teenuse muudatuste juhend&#46;
  13&#46; juuli 2026
  Lisati [Avalikuks jagamiseks mõeldud hoidla hügieen](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` — tugevdati

## spetsiaalse

### Pythoni
- **märkmike,** saladuste ja `.gitignore` operatsioonisüsteemi jaotisega
  env&#45;failide variantidega, / säilitades samal ajal kõik / jälgitavad&#46; Lisati see / , (kaastöötaja `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)agendi juhend ja kursuse oskuse `*.env.example`
  failid&#46; `CHANGELOG.md`Muudeti `AGENTS.md` Hoidla valmistati ette avalikuks jagamiseks&#58; isiklikud ja aktiivse keskkonna tunnused eemaldati/avalikustatud dokumentidest, sealhulgas konto, projekti, ressursirühma ja identiteedi nimed, ning sisemine
  moderniseerimise

### lünga analüüsi aruanne viidi hoidlast välja
- ja õppijatele mõeldud kokkuvõte sellest on nüüd selles
  (muudatuste logis) Täielik tehniline, terminoloogiline ja õppekava värskendus, mis viib kursuse vastavusse
  Microsoft Foundry 2026/platvormiga&#46; Koodi tasemel migratsiooni üksikasjad leiate (siit&#46;
  Lisati).

## [2026 Foundry modernisation]

Õppetund 5 – tootmiskõlblikud majutatud agendid
**&#58; majutatud agendid ja** Capability Hostid, oma Cosmos DB toomine `MIGRATION-GUIDE.md` salvestusruum,

### AI Search, mälu ja lõimede püsimine,
- **majutatud MCP heakskiidutöövood ning halduse kontrollnimekiri&#46;** (`lesson-5-hosted-agents-production/`)Õppetund 6 – Microsoft Toolbox
  &#58; määratlege tööriistad üks kord ja hallake neid / keskselt, lisaks käivitatav kasutusnäidis, / mis ühendub tööriistakastiga ühe
  MCP lõpp&#45;punkti kaudu&#46;
- **Õppetund 7 – mitme agendiga süsteemid ja A2A** (`lesson-6-toolbox/`)&#58; tehke agent kättesaadavaks avatud
  Agent&#45;to&#45;Agent (`toolbox_agent.py`) A2A
  protokolli kaudu
- **ning kasutage kaugagenti partnerina** (`lesson-7-multi-agent-a2a/`)&#46; Valideeritud aktiivselt algusest lõpuni&#46;
  Ülesande soovitamise agent (rakendab õppetunni 1 stsenaariumi 2, kasutades tööriistana GitHubi kaug&#45;MCP&#45;serverit&#46;) Vektorihoidla seadistusskript (`a2a_server.py`) &#58; loob vektorihoidla ja lisab sellesse andmed,
  (`a2a_client.py`)millest töötajate otsingu agent sõltub
- **ning millele oli varem viidatud, kuid mida polnud lisatud&#46;** (`lesson-2-agent-development/task-recommendation-agent.py`):
  X
- **X** (`setup_vector_store.py`)X
  X (X).
- **CI suitsutest + staatiline kontroll** (`.github/workflows/smoke-test-hosted-agent.yml`): üks `static` töö käivitab
  `py_compile` ja markdown-link-check käivitatakse iga PR-i/tõuke korral; üks `smoke` töö käivitab AI Smoke Testi
  toimingu juurutatud majutatud agendi vastu (OIDC-ga, `workflow_dispatch`).
- **Eeltingimused ja seadistusjuhised** lisati igale õppetunnile ja juur-README-faili
  (Python 3.12+, `az login`mudelijuhised, kulud ja puhastamine).
- **Uus põhidokument**: `MIGRATION-GUIDE.md`.

### Muudetud
- **Ümbernimetamine**: *Azure AI Foundry* → **Microsoft Foundryks** kogu kursuse ulatuses.
- **SDK migratsioon** praegusele Microsoft Agent Frameworki liidesele — näidistes kasutatakse nüüd
  `agent-framework` `1.2.0` koos `FoundryChatClient` ja **Responses API-t**, asemel varasemaid
  varasemaid `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mustreid.
- **Sõltuvused lukustati versioonidele**: `requirements.txt` määrab nüüd fikseeritud versioonid `agent-framework`, `agent-framework-foundry`
  ja seotud pakettidele, selle asemel et installida fikseerimata eelväljalaskeid, muutes näited korratavalt käivitatavaks.
- **Keskkonnamuutujad** ühtlustati failides `deploy.py`, `agent.yaml`, `main.py` ja
  `.env.example` failides.
- README arhitektuuriskeemid ja agendi/stsenaariumide kataloog kirjutati ümber, et need vastaksid tarnitud koodile.

### Parandatud
- Parandati katkine juur-README-faili link 4. õppetunnile (`lesson-4-agentdeployment`).
- Lisati varem tühi 3. õppetunni README-fail (hindamised ja jälgitavus).
- Aegunud `asyncio.get_event_loop().run_until_complete` muster
  õppesoovitusi andvas agendis.

### Aegunud / Eemaldatud
- Eemaldati kõik kasutuskohad aegunud **GPT-4o / GPT-4.1** mudelitest. Vestlus- ja hindamisnäidetes kasutatakse nüüd
  **gpt-5.1**; kodeerimisnäidetes kasutatakse **gpt-5-codex**.
- Dokumenteeriti, et **GitHub Modelsi** kasutamine lõpetatakse (30. juulil 2026); kursus pakub kõiki mudeleid
  Microsoft Foundry kaudu ega sõltu GitHub Modelsist.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->