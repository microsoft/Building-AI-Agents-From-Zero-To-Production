# Muudatuste logi

Kõik märkimisväärsed muudatused kursusel **Building AI Agents from Zero to Production** on siin dokumenteeritud&#46;

Vorming põhineb väljaandel [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
See kursus on pidevalt täienev õppekava, mitte versioonidega tarkvarapakett, seega on kirjed rühmitatud
muudatuste jõustumise kuupäeva, mitte semantilise versiooninumbri järgi&#46;

## 11&#46; detsember 2026

- Värskendati avalikku arenduskonteineri baastõmmist versioonile
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, säilitades kursuse
  Python 3&#46;12 käituskeskkonna ja selgesõnalise põhipaketi versioonipiirangu&#46;
- Lisati CI&#45;kontrollid, mis loovad kogu arenduskonteineri, käivitavad selle seadistuskäsu,
  kontrollivad sõltuvusi ja käivitavad juurkaustas testid mittejuurkasutajana `vscode` kasutajana&#46;
  Võrguühenduseta lepingutest takistab tõmmise uuendamisel Pythoni versiooni märkamatult muutmast,
  ilma kursuse CI&#45;maatriksit uuendamata&#46;

## 10&#46; detsember 2026

- Lisati [8&#46; õppetund&#58; majutatud agendid teie enda AKS&#45;klastris](./lesson-8-hosted-agents-on-aks/README.md)
  eelvaate **kaasa&#45;oma&#45;AKS&#45;i valiku jaoks&#46; Selles käsitletakse, millal see valida, ühist töökorraldus&#45;** mudelit ja identiteete, eelvaate piiranguid
  sealhulgas lähtekoodi juurutamise puudumist, mistõttu on vaja (konteineripilti
  ning võrgundust, õigusi ja juurutamise, käivitamise ning jälgimise)ülevaadet&#46; See sisaldab konteineripõhist näidisagenti koos
  abilisega, mis kasutab `azure.yaml` ning võrguühenduseta
  `agentHosting`tööriista, mis kontrollib AKS&#45;klastri vastavust `aks_preflight.py` dokumenteeritud nõuetele&#46; Lisatud on uus
  oskus ja võrguühenduseta testid&#46; Nii `aks-hosted-agents` näidisagenti kui ka selle konteineripilti testiti aktiivse
  juurutusega väljaspool AKS&#45;i&#46; `gpt-5.1` Klastri ettevalmistamine, AKS&#45;i juurutamine ja jälgimine järgivad Microsoft Learni ning ametlikku
  näidist, kuid neid ei ole algusest lõpuni käivitatud, sest selleks on vaja eelvaadet toetavat tellimust ja
  tasulisi Kata&#45;sõlmi&#46;
  Lisati
- salvestatud viibaga agent ja Microsoft Copiloti raamistiku labor [Õppijad saavad võrrelda versioonitud viiba määratlust, eelvaateraamistikku, millel on vestluspõhine](./lesson-2-agent-development/saved-agents/README.md).
  failitööruum, ja olemasolevat majutatud Pythoni käituskeskkonda&#46; Raamistiku näidis lubab faile lugeda
  ja kirjutada/ilma shellikäsklusi, veebist sisu laadimist või alamagente lubamata&#46;
  Käitatavad näidised uuendati ühilduvatele, fikseeritud versioonidega SDK komponentidele&#46; Parandati DevUI registreerimist,
- vektoripoe indekseerimist, hindamise sisendeid, majutatud juurutamist, ChatKiti vestluste taasesitust,
  autenditud Toolboxi tuvastamist ja A2A päringute
  ning vastuste käsitlemist&#46;/Laiendati
- kursuse CI&#45;d [baidikompileerimiselt ja muudetud dokumentide](./README.md#validate-the-samples) linkidelt käitusaja lepingutestidele, kasutajaliidese kontrollidele, konteineri koostamisele, mis käivitab 4&#46; õppetunni majutatud agendid
  ja 8&#46; õppetunni AKS&#45;agendid, azd määratluste kontrollidele ning kogu hallatavale Markdownile&#46;
  Tõmbepäringute ja iganädalaste käivituste jaoks pole Azure’i mandaate vaja&#46; Eraldi käsitsi tehtav suitsutest võib
  sihtida olemasolevat majutatud, vaikeviibaga või hallatava raamistikuga juurutust&#46; GitHub Actionsi
  töövooge kontrollitakse actionlintiga, sealhulgas 13&#46; õppetunni juurutus&#45; ja hindamismalle&#46;
  Esimene GitHubis majutatud käivitus leidis kaks viga, mida kohalikud käivitused ei tuvastanud&#58; lychee 0&#46;24 pakkis
  oma arhiivi ümber, mistõttu uuendati linkide kontrollija versioonile
  2&#46;9&#46;0, ja konteineri kontrollid `lychee-action` kordavad nüüd katset iga ühenduse vea korral, sest Linuxi Docker lähtestab avaldatud pordi ühenduse
  kuni konteineris olev server kuulama hakkab&#46;
  Laiendati Dependaboti kasutust GitHub Actionsist kaugemale&#58; seitsmele fikseeritud Pythoni nõuete kogumile, ChatKiti
- kasutajaliidesele ja konteineri baastõmmistele&#46; Uuendused koondatakse iganädalastesse tõmbepäringutesse pärast
  seitsmepäevast ooteaega, et kursuse valideerimistöövoog saaks need enne ühendamist testida&#46;
  Valideeritud tööriistakomplekt viidi versioonile
- azd 1&#46;40&#46;2 **ja versioonile** Foundry agents extension 1&#46;3&#46;1 **mis oli varem**
  (&#46; Tõmbepäringutes testitakse neid fikseeritud versioone&#46; Iganädalane käivitus testib ka `1.0.0-beta.22`)azd uusimat versiooni ja
  , mis on tundides õpetatav installimisviis, nii et uus ülesvoolu väljalase kuvatakse `azd ext install microsoft.foundry`seal enne õppijateni jõudmist&#46; Komplekt
  ei sisalda Beta evaluations laiendust
  `microsoft.foundry` , mida kasutab
  (`azure.ai.evaluations`ega Beta dataset laiendust `azd ai eval`) , mida kasutab
  (`azure.ai.dataset`; neid vajavad tunnid paigaldavad need eraldi&#46; `azd ai dataset`)Puhta installi käivitus näitas, et 9&#46; õppetunni puhastuskäsud ei läbinud
  dokumentatsiooni kontrolli enne, kui see laiendus oli fikseeritud versiooniga&#46;
  Lisati võrguühenduseta hoidla lepingutestid
- &#46; CI (`tests/test_repository_contracts.py`)kontrolli käivitamine tahtlikult vigase manifestiga näitas, et
  ei kontrolli, kas koodi juurutamise sisenemispunkt on olemas, seega kontrollivad testid iga azd määratluse projekti `azd ai agent doctor --local-only` kausta, sisenemispunkti, Dockerfile’i ja dokumenteeritud muutujaid&#46; Samuti annavad need vea, kui testikomplekt pole
  CI&#45;ga ühendatud, ja otsivad lähtekoodist kasutuselt kõrvaldatud mudeleid, pärandkliente ning aktiivseid identifikaatoreid või saladusi&#46;
  Kinnitati, et iga reegel tuvastab lisatud rikkumise, avaldamata vastavat väärtust&#46;
  Lisati dokumentatsiooni kontroll
  , mis lahendab
- Markdowni näidetes ja GitHub Actionsi `.github/scripts/check_azd_docs.py`plokkides olevad käsud installitud CLI `azd` abil ning annab vea
  tundmatu alamkäsu või lipu korral&#46; See töötab CI&#45;s laienduste fikseeritud versioonidega `run:` ja iganädalaselt uusima väljalaskega, nii et ümbernimetatud lipp leitakse `--help`enne, kui õppija selle otsa komistab&#46; Viimane kohalik käivitus kontrollis puhtas azd konfiguratsioonis, kus olid ainult
  fikseeritud laiendused, 337 käsku ja
  `.github/azd-extensions.txt`64 erinevat
  käsku; aegunud käske ei leitud&#46; Varasem kontroll
  kuue lisatud veaga (andis teada kõigist kuuest veast&#46;) Dokumenteeriti mudeli elutsükkel ja lisati iganädalane kontroll&#46; Microsoft Learn loetleb mudeli
  kasutuselt kõrvaldamise kuupäevad
- 17&#46; märtsiks 2027 ja `gpt-5-codex` 13&#46; juuliks 2027, seega on juurkausta README ja
  seda nüüd kirjas ning `gpt-5.1` selgitavad, kuidas uuemale mudelile üle minna&#46; `AGENTS.md` loeb Learnist
  kasutuselt kõrvaldamise ajakava, leiab lähtekoodis nimetatud mudelid, annab hoiatuse 180 päeva enne kõrvaldamist ja `.github/scripts/check_model_lifecycle.py` annab vea 60 päeva enne seda&#46; See käivitub iganädalase ajakava alusel, mitte tõmbepäringute puhul&#46; Kursuse mudelid
  ise ei ole muutunud ning nende osas tuleb enne neid kuupäevi otsus teha&#46;
  Testiti 1&#46;–7&#46; õppetundi aktiivse Microsoft Foundry projektiga
  ja parandati leitud probleemid&#46;
- 7&#46; õppetunni klient loeb nüüd enne serveri kutsumist A2A Agent Cardi ning server ei korda enam (`gpt-5.1`) lõplikku vastust&#46; 4&#46; õppetunni majutatud agendi esimene aktiivne suitsutest vastas teemavälisele
  päringule, seega muudeti ulatuse juhiseid rangemaks ja kogu suitsutestide komplekt läbib nüüd kontrolli&#46; Üks
  2&#46; õppetunni näidis, mille jaoks on vaja isiklikku GitHubi tokenit, jäi käivitamata ning 5&#46; õppetunni kaasa&#45;oma
  salvestusruumi ja võimaluste hosti sammud jäid aktiivses keskkonnas käivitamata&#46;
  Lisati
  9&#46; õppetund&#58; agendi optimeerija
- eelvaade [, mis sisaldab](./lesson-9-agent-optimizer/README.md) (hindamisel põhinevat optimeerimis&#45; ja kandidaatide ülevaatamise tsüklit&#46; Aktiivne võitja parandas mõõdetud)skoori, kuid sobitus väikese andmestikuga üle, seega nõuab õppetund enne kasutamist eraldi hindamist&#46;
  Lisati
  10&#46; õppetund&#58; rutiinid
- eelvaade [, mis hõlmab ajastatud ja](./lesson-10-routines/README.md) (sündmusepõhiseid agendikäivitusi, käitamisajalugu, elutsükli haldust ja puhastamist&#46; Ühekordseid ja viieminutilisi)cron&#45;rutiine testiti aktiivses keskkonnas; sündmusepõhised rajad on dokumenteeritud, kuid kontrollimata&#46;
  Lisati
  11&#46; õppetund&#58; häälagendid
- , mis käsitleb üldiselt saadaval olevat hallatavat hääle [rada ning eelvaate piire reaalajas funktsioonide, telefoniteenuse ja seotud võimaluste puhul&#46; Teksti ja WAV&#45;faili](./lesson-11-voice-agents/README.md)kliendid testiti aktiivses keskkonnas; puhas
  ja mikrofoni sisend jäävad kontrollimata&#46;
  Lisati `azd deploy` 12&#46; õppetund&#58; tootmise jälgimine
- , mis käsitleb [Application Insightsi jälgi, KQL&#45;i ja pidevat hindamist&#46; Lõplikud filtreeritud käivituste, mahu ja](./lesson-12-production-monitoring/README.md)vigade päringud käivitati uuesti aktiivses keskkonnas ning need loendavad serveripoolseid agendijälgi üks kord&#46;
  Lisati
  13&#46; õppetund&#58; agentide CI
- ja CD koos GitHub Actionsi mallidega [võrguühenduseta tõmbepäringute kontrollide, etapi suitsutestide, hindamisväravate, edutamise ja tagasipööramise jaoks&#46;/Käsud taasesitati ajutise projekti põhjal; GitHubis majutatud käivitust ega](./lesson-13-agent-cicd/README.md)ei käivitatud&#46;
  Lisati
  14&#46; õppetund&#58; mälu ja oskused
  `azd pipeline config` eelvaade
- , mis käsitleb [vestlusteülest mälu, kasutajate eraldatust, mälu kustutamist ja versioonitud korduskasutatavaid oskusi&#46; SDK töövooge](./lesson-14-memory-and-skills/README.md) (testiti aktiivses keskkonnas;)CLI&#45;toimingud jäävad kontrollimata&#46;
  2&#46; detsember 2026
  Lisati `azd ai skill` Agenditüübi valimine

## 1&#46; õppetundi&#58; Foundry viibad, häälepõhised viibad ja majutatud agendid;

### Responses API otsekutsed; Microsoft 365 Copiloti deklaratiivsed ja kohandatud mootoriga agendid; ning
- **Microsoft Copiloti raamistik käitusaja valikuna, mitte eraldi agenditüübina&#46;** Lühikesed seosed 4&#46;–7&#46; õppetunnis selgitavad, miks Developer Onboarding Agent kasutab majutatud
  agenti, kuidas tööriistakastid hõlmavad eri agenditüüpe ning kuidas sisseehitatud alamagendid erinevad võrgus olevatest A2A partneritest&#46;
  Tootmise võrdlus, käitusaja juhtimise kontrollnimekirja punkt ja stsenaariumide liigitamise harjutus
- 5&#46; õppetunnis ning ajakohased allikalingid igas õppetunnis&#46;
  Muudeti
- Värskendust kontrolliti 2&#46; detsembri 2026 Microsofti dokumentatsiooni põhjal
  Microsofti

### Copiloti raamistik Foundrys on endiselt
- eelvaates **ning valikut saab teha ainult loomisel; puudub**. oma mudeli kasutamise tugi ja tootmiskeskkonna soovitus&#46;
  Eristati Copilot Studio versiooniuuenduse **(eelvaadet)**, , mis loob standardsest agendist uue raamistikuagendi,
  Foundry loomisaegsest käitusaja valikust&#46;
- Parandati aegunud juhiseid&#58; **(Azure AI User → Foundry User)**, tasuta
  alati aktiivne jälgimine →
- selgesõnaliselt seadistatud telemeetria võimalike tasudega, pooleliolev migratsioon → juba **migritud näidis ja Code Interpreteri väited → tarnitud ainult mudelil põhinev kodeerimisnäidis&#46;**, Eristati privaatvõrgundus ja põhitaseme/standardne salvestusruumi valik&#58; oma virtuaalne võrgundus
  toetab mõlemat&#46; Säilitati majutatud agendi ja võimaluste hosti eristus&#46;
  Varasemad Toolbox SDK väljavõtted märgiti ajalooliseks või näitlikuks ning lisati lingid ajakohastele haldusjuhistele,
- muutmata koodinäidiseid ega fikseeritud sõltuvusi&#46; Täpsustati, et migratsioonijuhend/kajastab juuli SDK signatuure, mitte praeguseid sõltuvusversioone&#46;
  Juurkausta README tulevikus saadaolevate majutusvõimaluste kohatäide asendati agenditüüpide ülevaatega ja
- GitHub Modelsi kasutuselt kõrvaldamise juhised kirjutati minevikuvormis&#46;
  Parandati teisaldatud ChatKiti ja A2A ressursside lingid, lingiti programmi lõpp&#45;punkti asemel Learn MCP dokumentatsioonile ning
  eemaldati 4&#46; õppetunnist olematu rakendusplaani kirje&#46;
- Aegunud
  Eemaldati
- Foundry deklaratiivsed töövood
  eelvaade

### kõrvaldati kasutuselt 1&#46; detsembril 2026 / Kasutage koodipõhist
- **orkestreerimist Microsoft Agent Frameworkiga majutatud agendis&#46; See ei tähenda Agent (Frameworki töövoogude kasutuselt kõrvaldamist&#46; Vaadake) teenuse migratsioonijuhiseid.** on endiselt 2026&#46; aasta juuli SDK viide, mitte teenusemuudatuste juhend&#46;
  13&#46; juuli 2026
  Lisati [Avaliku jagamise jaoks hoidla korrashoid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` — tugevdati

## spetsiaalse

### Pythoni
- **märkmike** saladuste `.gitignore` OS&#45;i jaotisega
  keskkonnafaili variante, / säilitades kõik / jälgitavad failid&#46; Lisati see / , (kaastöölise `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)agendi juhend ja kursuse oskuse `*.env.example`
  failid&#46; `CHANGELOG.md`Muudeti `AGENTS.md` Valmistati hoidla avalikuks jagamiseks ette&#58; eemaldati avaldatud dokumentidest isiklikud ja aktiivse keskkonna identifikaatorid/&#40;konto, projekti, ressursirühma ja identiteedi nimed&#41;
  ning viidi sisemine

### moderniseerimise
- lünkade analüüsi aruanne hoidlast välja;
  (selle õppijatele mõeldud kokkuvõte asub selles) muudatuste logis
  Täielik tehniline, terminoloogiline ja õppekava värskendus, mis viib kursuse kooskõlla/Microsoft Foundry 2026 (platvormiga&#46; Kooditaseme migratsiooni üksikasju vt
  siit&#46;).

## [2026 Foundry modernisation]

Lisati
**5&#46; õppetund – tootmiskeskkonna majutatud agendid** &#58; majutatud agendid ja `MIGRATION-GUIDE.md` võimaluste hostid, oma Cosmos DB

### salvestusruum,
- **AI Search, mälu ja lõimede püsiv salvestamine,** (`lesson-5-hosted-agents-production/`)majutatud MCP heakskiidutöövood ja juhtimise kontrollnimekiri&#46;
  6&#46; õppetund – Microsoft Toolbox / &#58; tööriistade ühekordne määratlemine ja keskne haldus / ning käitatav kasutusnäidis,
  mis jõuab tööriistakastini ühe
- **MCP lõpp&#45;punkti kaudu&#46;** (`lesson-6-toolbox/`)7&#46; õppetund – mitme agendi süsteemid ja A2A
  &#58; agendi avaldamine avatud (`toolbox_agent.py`) Agent&#45;to&#45;Agent
  A2A
- **protokolli kaudu** (`lesson-7-multi-agent-a2a/`)ja kaugagendi kasutamine partnerina
  &#46; Valideeritud aktiivses keskkonnas algusest lõpuni&#46; (Kursuse tehniline, terminoloogiline ja õppekava terviklik värskendus) kooskõlas Microsoft Foundry 2026 platvormiga (`a2a_server.py`) Vaadake
  (`a2a_client.py`)kooditaseme migratsiooni üksikasju&#46;
- **Ülesandesoovituste agent** (`lesson-2-agent-development/task-recommendation-agent.py`):
  rakendab õppetunni 1 stsenaariumi 2, kasutades tööriistana GitHubi kaug-MCP-serverit.
- **Vektorsalvesti seadistusskript** (`setup_vector_store.py`): loob ja täidab vektorsalvesti
  millest töötajate otsingu agent sõltub (millele oli varem viidatud, kuid mis puudus).
- **CI suitsutest + staatiline kontroll** (`.github/workflows/smoke-test-hosted-agent.yml`): üks `static` töö käivitab
  `py_compile` ja markdown-link-checki igal PR-il/push'il; teine `smoke` töö käivitab AI Smoke Testi
  toimingu juurutatud hostitud agendi vastu (OIDC-ga, `workflow_dispatch`).
- **Eeltingimused ja seadistusjuhised** lisatud igasse õppetundi ja juurkausta README-faili
  (Python 3.12+, `az login`, mudelijuhised, kulud ja koristamine).
- **Uus keskne dokument**: `MIGRATION-GUIDE.md`.

### Muudetud
- **Brändiuuendus**: *Azure AI Foundry* → **Microsoft Foundry** kogu kursuse ulatuses.
- **SDK migratsioon** praegusele Microsoft Agent Frameworki pinnale — näidised kasutavad nüüd
  `agent-framework` `1.2.0` koos `FoundryChatClient` ja **Responses API**, asendades
  varasemad `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` mustrid.
- **Lukustatud sõltuvused**: `requirements.txt` lukustab nüüd `agent-framework`, `agent-framework-foundry`
  ja seotud paketid, selle asemel et installida versioonipiiranguta väljalaskeeelseid pakette, muutes näidised korratavalt käivitatavaks.
- **Keskkonnamuutujad** ühtlustatud failides `deploy.py`, `agent.yaml`, `main.py` ning
  `.env.example` failides.
- README arhitektuuriskeemid ja agendi/stsenaariumide kataloog kirjutati ümber, et see vastaks tarnitud koodile.

### Parandatud
- Parandati juur-README-s olev katkine link õppetunnile 4 (`lesson-4-agentdeployment`).
- Koostati varem tühi õppetunni 3 README (hindamised + jälgitavus).
- Asendati aegunud `asyncio.get_event_loop().run_until_complete` muster
  õpisoovituste agendis.

### Aegunud / Eemaldatud
- Kõik kasutuskohad, kus kasutati kasutusest kõrvaldatud **GPT-4o / GPT-4.1** mudeleid, on eemaldatud. Vestlus- ja hindamisnäidised kasutavad nüüd
  **gpt-5.1**; kodeerimisnäidised kasutavad **gpt-5-codex**.
- Dokumenteeriti, et **GitHub Models** kasutus lõpetatakse (30. juulil 2026); kursus pakub kõiki mudeleid
  Microsoft Foundry kaudu ega sõltu GitHub Modelsist.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->