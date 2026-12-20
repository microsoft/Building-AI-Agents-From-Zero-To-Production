# Pakeitimų žurnalas

Visi reikšmingi **Building AI Agents from Zero to Production** pakeitimai dokumentuojami čia.

Formatas pagrįstas [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Šis kursas yra nuolat atnaujinama mokymo programa, o ne versijuojamas programinės įrangos paketas, todėl įrašai grupuojami
pagal pakeitimų rinkinio įtraukimo datą, o ne semantinės versijos numerį.

## 2026 m. gruodžio 11 d.

- Atnaujintas viešas bazinis dev-container atvaizdas į
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`, išlaikant kurso
  Python 3.12 vykdymo aplinką ir aiškiai fiksuotą pagrindinę atvaizdo versiją.
- Papildyta CI patikra, kuri sukuria visą dev container, paleidžia jo sąrankos komandą,
  patikrina priklausomybes ir paleidžia šakninį testų rinkinį kaip ne root `vscode` naudotojas.
  Neprisijungus vykdomas atitikties testas neleidžia atvaizdo atnaujinimams nepastebimai pakeisti Python
  neatnaujinus kurso CI matricos.

## 2026 m. gruodžio 10 d.

- Pridėta [8 pamoka: agentai, laikomi jūsų AKS klasteryje](./lesson-8-hosted-agents-on-aks/README.md)
  skirta **peržiūros** parinkčiai naudoti savo AKS. Joje aptariama, kada ją rinktis, bendras veikimo
  modelis ir tapatybės, peržiūros versijos apribojimai (įskaitant tai, kad negalima diegti iš pirminio kodo, todėl būtinas
  konteinerio atvaizdas), tinklas ir teisės, taip pat pateikiama diegimo, iškvietimo ir stebėjimo
  instrukcija. Įtrauktas konteineriu pagrįstas pavyzdinis agentas su `azure.yaml` , kuris naudoja
  `agentHosting`, ir neprisijungus veikiantis `aks_preflight.py` įrankis, tikrinantis AKS klasterio atitiktį
  dokumentuotiems reikalavimams. Taip pat įtrauktas naujas `aks-hosted-agents` įgūdis ir neprisijungus vykdomi testai.
  pavyzdinis agentas ir jo konteinerio atvaizdas buvo paleisti veikiančiame `gpt-5.1` dieginyje už AKS ribų.
  Klasterio parengimas, diegimas į AKS ir stebėjimas atitinka Microsoft Learn bei oficialų
  pavyzdį, tačiau visas procesas nebuvo išbandytas, nes jam reikia prenumeratos su įjungta peržiūros funkcija ir
  mokamų Kata mazgų.
- Pridėtos [išsaugoto raginimo agento ir Microsoft Copilot vykdymo aplinkos pratybos](./lesson-2-agent-development/saved-agents/README.md).
  Besimokantieji gali palyginti versijuojamo raginimo apibrėžtį, peržiūros vykdymo aplinką su kiekvienam pokalbiui skirta
  failų darbo sritimi ir esamą laikomą Python vykdymo aplinką. Vykdymo aplinkos pavyzdyje įgalintas failų skaitymas/rašymas
  neįgalinant apvalkalo komandų, duomenų gavimo iš žiniatinklio ar antrinių agentų.
- Vykdomi pavyzdžiai atnaujinti naudojant suderinamus, fiksuotų versijų SDK komponentus. Pataisyta DevUI registracija,
  vektorių saugyklos indeksavimas, vertinimo įvestys, laikomo agento diegimas, ChatKit pokalbių atkūrimas,
  autentifikuotas Toolbox aptikimas ir A2A užklausų/atsakymų apdorojimas.
- Išplėsta [kurso CI](./README.md#validate-the-samples) : nuo kompiliavimo į baitinį kodą ir pakeistų dokumentų
  nuorodų tikrinimo pereita prie vykdymo atitikties testų, sąsajos patikrų, konteinerių kūrimo ir 4 pamokos laikomo
  bei 8 pamokos AKS agentų paleidimo juose, azd apibrėžčių ir visų prižiūrimų Markdown dokumentų patikrų.
  Ištraukimo užklausoms ir savaitiniams paleidimams Azure prisijungimo duomenų nereikia. Atskiras rankinis bazinis testas gali
  būti nukreiptas į esamą laikomo agento, numatytojo raginimo arba valdomos vykdymo aplinkos dieginį. GitHub Actions
  darbo eigos tikrinamos su actionlint, įskaitant 13 pamokos diegimo ir vertinimo šablonus.
  Pirmasis GitHub aplinkoje vykdytas paleidimas aptiko du trūkumus, kurių nebuvo galima aptikti vietoje: lychee 0.24 pakeitė
  savo archyvo struktūrą, todėl nuorodų tikrintuvas perkeltas į `lychee-action` 2.9.0, o konteinerių patikros
  dabar kartojamos įvykus bet kokiai prisijungimo klaidai, nes Docker sistemoje Linux atmeta prisijungimą prie paskelbto prievado,
  kol konteineryje esantis serveris nepradeda jo klausytis.
- Dependabot aprėptis išplėsta už GitHub Actions ribų: įtraukti septyni Python priklausomybių rinkiniai su fiksuotomis versijomis, ChatKit
  sąsaja ir baziniai konteinerių atvaizdai. Atnaujinimai po septynių dienų laukimo laikotarpio grupuojami į savaitines ištraukimo užklausas, kad
  kurso tikrinimo darbo eiga juos patikrintų prieš sujungiant.
- Patikrinta įrankių grandinė atnaujinta į **azd 1.40.2** ir **Foundry agents plėtinį 1.3.1**
  (anksčiau `1.0.0-beta.22`). Ištraukimo užklausose tikrinamos šios fiksuotos versijos. Savaitinio paleidimo metu taip pat tikrinama
  naujausia azd versija ir `azd ext install microsoft.foundry`, nes būtent tokio diegimo būdo
  mokoma pamokose, todėl nauja pirminio projekto laida ten pastebima anksčiau, nei ją gauna besimokantieji.
  `microsoft.foundry` pakete nėra beta versijos vertinimų plėtinio
  (`azure.ai.evaluations`, kurį naudoja `azd ai eval`) arba beta versijos duomenų rinkinių plėtinio
  (`azure.ai.dataset`, kurį naudoja `azd ai dataset`); pamokose, kurioms jų reikia, jie įdiegiami atskirai.
  Švaraus diegimo paleidimas parodė, kad 9 pamokos sutvarkymo etapo duomenų rinkinių komandos neišlaikė
  dokumentacijos patikros, kol nebuvo užfiksuota šio plėtinio versija.
- Pridėti neprisijungus vykdomi saugyklos atitikties testai (`tests/test_repository_contracts.py`). CI
  patikrą paleidus su tyčia sugadintu manifestu paaiškėjo, kad `azd ai agent doctor --local-only` netikrina,
  ar egzistuoja kodo diegimo įėjimo taškas, todėl testai tikrina kiekvienos azd apibrėžties projekto
  aplanką, įėjimo tašką, Dockerfile ir dokumentuotus kintamuosius. Jie taip pat žlunga, kai testų rinkinys
  neprijungtas prie CI, ir ieško šaltiniuose nebenaudojamų modelių, senųjų klientų bei veikiančių identifikatorių ar slaptųjų duomenų.
  Patvirtinta, kad kiekviena taisyklė aptinka tyčia įterptą pažeidimą neišvesdama aptiktos reikšmės.
- Pridėta dokumentacijos patikra `.github/scripts/check_azd_docs.py`, kuri tikrina `azd` komandas
  Markdown pavyzdžiuose ir GitHub Actions `run:` blokuose pagal įdiegtos CLI `--help`ir žlunga
  aptikusi nežinomą antrinę komandą ar vėliavėlę. Ji vykdoma CI aplinkoje su plėtinių versijomis, užfiksuotomis
  `.github/azd-extensions.txt`, ir kas savaitę su naujausia laida, kad pervardyta vėliavėlė būtų aptikta
  prieš su ja susiduriant besimokančiajam. Paskutinio vietinio paleidimo metu, naudojant švarią azd konfigūraciją tik su
  fiksuotų versijų plėtiniais, patikrintos 337 komandos (64 skirtingos) ir pasenusių komandų nerasta. Ankstesniame bandomajame
  dokumente buvo aptiktos visos šešios tyčia įterptos klaidos.
- Dokumentuotas modelių gyvavimo ciklas ir pridėta savaitinė patikra. Microsoft Learn nurodo, kad `gpt-5-codex` nebebus naudojamas
  nuo 2027 m. kovo 17 d., o `gpt-5.1` – nuo 2027 m. liepos 13 d., todėl šakniniame README ir `AGENTS.md` dabar tai nurodyta ir
  paaiškinta, kaip pereiti prie naujesnio modelio. `.github/scripts/check_model_lifecycle.py` skaito Learn
  naudojimo nutraukimo tvarkaraštį, randa visus šaltiniuose įvardytus modelius, įspėja likus 180 dienų iki naudojimo nutraukimo ir
  žlunga likus 60 dienų. Patikra vykdoma pagal savaitinį tvarkaraštį, o ne ištraukimo užklausose. Patys kurso modeliai
  nepakeisti ir iki šių datų dėl jų dar reikia priimti sprendimą.
- 1–7 pamokos išbandytos veikiančiame Microsoft Foundry projekte (`gpt-5.1`) ir ištaisyti aptikti trūkumai.
  7 pamokos klientas dabar perskaito A2A Agent Card prieš iškviesdamas serverį, o serveris nebekartoja
  galutinio atsakymo. Pirmojo bazinio 4 pamokos laikomo agento bandymo veikiančioje aplinkoje metu šis atsakė į
  su tema nesusijusią užklausą, todėl jo veikimo srities instrukcijos sugriežtintos ir dabar visas bazinių testų rinkinys išlaikomas.
  Vienas 2 pamokos pavyzdys, kuriam reikia asmeninio GitHub prieigos rakto, nebuvo paleistas, o 5 pamokos savos
  saugyklos ir Capability Host veiksmai nebuvo išbandyti veikiančioje aplinkoje.
- Pridėta [9 pamoka: Agent Optimizer](./lesson-9-agent-optimizer/README.md) (peržiūros versija), su
  vertinimu grindžiamu optimizavimo ir kandidatų peržiūros ciklu. Veikiančioje aplinkoje laimėjęs kandidatas pagerino išmatuotą
  rezultatą, bet pernelyg prisitaikė prie mažo duomenų rinkinio, todėl prieš naudojant pamokoje reikalaujama atlikti vertinimą su atidėtu rinkiniu.
- Pridėta [10 pamoka: rutinos](./lesson-10-routines/README.md) (peržiūros versija), apimanti suplanuotus ir
  įvykių inicijuojamus agentų paleidimus, paleidimų istoriją, gyvavimo ciklo valdymą ir išteklių sutvarkymą. Vienkartinės ir kas penkias minutes vykdomos
  cron rutinos išbandytos veikiančioje aplinkoje; įvykių inicijuojami scenarijai dokumentuoti, bet nepatikrinti.
- Pridėta [11 pamoka: balso agentai](./lesson-11-voice-agents/README.md), apimanti visuotinai prieinamą valdomo balso
  scenarijų ir peržiūros versijos apribojimus, susijusius su veikimu realiuoju laiku, telefonija ir susijusiomis funkcijomis. Teksto ir WAV
  klientai išbandyti veikiančioje aplinkoje; švarus `azd deploy` ir mikrofono įvestis lieka nepatikrinti.
- Pridėta [12 pamoka: gamybinės aplinkos stebėjimas](./lesson-12-production-monitoring/README.md), apimanti
  Application Insights pėdsakus, KQL ir nuolatinį vertinimą. Galutinės filtruotų paleidimų, apimties ir
  klaidų užklausos iš naujo paleistos veikiančioje aplinkoje ir serverio agentų intervalus skaičiuoja po vieną kartą.
- Pridėta [13 pamoka: agentų CI/CD](./lesson-13-agent-cicd/README.md), su GitHub Actions šablonais,
  skirtais neprisijungus vykdomoms ištraukimo užklausų patikroms, parengiamosios aplinkos baziniams testams, vertinimo kontrolės etapams, perkėlimui ir atšaukimui.
  Komandos pakartotinai įvykdytos laikiname projekte; nei GitHub aplinkoje vykdomas paleidimas, nei
  `azd pipeline config` nebuvo paleisti.
- Pridėta [14 pamoka: atmintis ir įgūdžiai](./lesson-14-memory-and-skills/README.md) (peržiūros versija), apimanti
  tarp pokalbių išsaugomą atmintį, naudotojų izoliavimą, atminties ištrynimą ir versijuojamus daugkartinio naudojimo įgūdžius.
  SDK darbo eigos išbandytos veikiančioje aplinkoje; `azd ai skill` CLI operacijos lieka nepatikrintos.

## 2026 m. gruodžio 2 d.

### Pridėta
- **Agento tipo pasirinkimas** 1 pamokoje: Foundry raginimų, balsu valdomi raginimų ir laikomi agentai;
  tiesioginiai Responses API iškvietimai; Microsoft 365 Copilot deklaratyvieji ir pasirinktinio vykdiklio agentai; taip pat
  Microsoft Copilot vykdymo aplinka kaip vykdymo aplinkos, o ne dar vieno agento tipo pasirinkimas.
- Trumpos sąsajos 4–7 pamokose, paaiškinančios, kodėl Developer Onboarding Agent naudoja laikomą
  agentą, kaip įrankių rinkiniai apima skirtingus agentų tipus ir kuo integruoti antriniai agentai skiriasi nuo tinkle veikiančių A2A lygiaverčių agentų.
- Gamybinių sprendimų palyginimas, vykdymo aplinkos valdymo kontrolinio sąrašo punktas ir scenarijų klasifikavimo užduotis
  5 pamokoje, taip pat naujausios šaltinių nuorodos kiekvienoje pamokoje.

### Pakeista
- Atnaujinimas patikrintas pagal Microsoft dokumentaciją **2026 m. gruodžio 2 d.**. Microsoft
  Copilot vykdymo aplinka platformoje Foundry tebėra **(peržiūros versijos)**, ją galima pasirinkti tik kuriant, ji nepalaiko
  savo modelio naudojimo ir nerekomenduojama gamybinei aplinkai.
- Atskirta Copilot Studio naujovinimo funkcija **(peržiūros versija)**, kuri iš standartinio agento sukuria naują vykdymo aplinkos agentą, nuo
  Foundry vykdymo aplinkos pasirinkimo, galimo tik kuriant.
- Pataisytos pasenusios rekomendacijos: **Azure AI User → Foundry User**, nemokamas/visada įjungtas sekimas →
  aiškiai sukonfigūruota telemetrija, už kurią gali būti taikomi mokesčiai, vykdomas perkėlimas → jau
  perkeltas pavyzdys ir teiginiai apie Code Interpreter → pateiktas programavimo pavyzdys, naudojantis tik modelį.
- Privatus tinklas atskirtas nuo bazinės/standartinės saugyklos pasirinkimo: savas virtualusis tinklas
  palaiko abu variantus. Išlaikytas skirtumas tarp Hosted Agent ir Capability Host.
- Ankstesnės Toolbox SDK ištraukos pažymėtos kaip istorinės arba iliustracinės ir pridėta nuoroda į naujausias valdymo
  gaires, nekeičiant kodo pavyzdžių ar fiksuotų priklausomybių. Paaiškinta, kad perkėlimo vadove
  užfiksuotos liepos mėnesio SDK signatūros, o ne dabartinės priklausomybių versijos.
- Šakninio README būsimos prieglobos parinkčių rezervuotos vietos tekstas pakeistas agentų tipų apžvalga, o
  GitHub Models naudojimo nutraukimo gairės pakeistos į būtąjį laiką.
- Pataisytos perkeltų ChatKit ir A2A išteklių nuorodos, vietoj programinio galinio punkto pateikta nuoroda į
  Learn MCP dokumentaciją ir iš 4 pamokos pašalintas neegzistuojantis įgyvendinimo plano įrašas.

### Neberekomenduojama / Pašalinta
- **Foundry deklaratyviųjų darbo eigų (peržiūros versijos) naudojimas nutrauktas 2026 m. gruodžio 1 d..** Naudokite kodu pagrįstą
  orkestravimą su Microsoft Agent Framework laikomame agente. Tai nereiškia, kad nutraukiamas Agent
  Framework darbo eigų naudojimas. Žr. [paslaugos perkėlimo gaires](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` lieka 2026 m. liepos SDK žinynu, o ne paslaugos pakeitimų vadovu.

## 2026 m. liepos 13 d.

### Pridėta
- **Saugyklos tvarkymas prieš viešą bendrinimą** – sustiprintas `.gitignore` pridedant atskiras
  Python / bloknotų / slaptųjų duomenų / OS skiltis (env failų variantai, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), kartu išlaikant kiekvieno `*.env.example`
  stebėjimą. Pridėtas šis `CHANGELOG.md`, `AGENTS.md` bendradarbių/agentų vadovas ir kurso įgūdžių
  failai.

### Pakeista
- Saugykla paruošta viešam bendrinimui: pašalinti asmeniniai ir veikiančios aplinkos identifikatoriai
  (paskyrų, projektų, išteklių grupių ir tapatybių pavadinimai) iš paskelbtų dokumentų, o vidinė
  modernizavimo/spragų analizės ataskaita perkelta už saugyklos ribų (jos besimokantiesiems skirta santrauka pateikta šiame
  pakeitimų žurnale).

## [2026 Foundry modernisation]

Iš esmės atnaujinta techninė medžiaga, terminija ir mokymo programa, suderinant kursą su
**Microsoft Foundry 2026** platforma. Žr. `MIGRATION-GUIDE.md` kur pateikta išsami informacija apie kodo perkėlimą.

### Pridėta
- **5 pamoka – gamybinės aplinkos laikomi agentai** (`lesson-5-hosted-agents-production/`): Hosted Agents ir
  Capability Hosts, savų Cosmos DB / Storage / AI Search naudojimas, atminties ir gijų išsaugojimas,
  Hosted MCP patvirtinimo darbo eigos ir valdymo kontrolinis sąrašas.
- **6 pamoka – Microsoft Toolbox** (`lesson-6-toolbox/`): įrankius apibrėžkite vieną kartą ir valdykite
  centralizuotai; taip pat pateiktas vykdomas naudojimo pavyzdys (`toolbox_agent.py`) , pasiekiantis įrankių rinkinį per
  vieną MCP galinį punktą.
- **7 pamoka – keli agentai ir A2A** (`lesson-7-multi-agent-a2a/`): agentas padaromas pasiekiamas per atvirą
  Agent-to-Agent (A2A) protokolą (`a2a_server.py`) ir nuotolinis agentas naudojamas kaip lygiavertis agentas
  (`a2a_client.py`). Visas procesas patikrintas veikiančioje aplinkoje.
- **Užduočių rekomendavimo agentas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  įgyvendina 1 pamokos 2 scenarijų, naudodamas GitHub nuotolinį MCP serverį kaip įrankį.
- **Vektorių saugyklos parengimo scenarijus** (`setup_vector_store.py`): sukuria ir užpildo vektorių saugyklą
  nuo kurios priklauso darbuotojų paieškos agentas (anksčiau minėta, bet trūkstama).
- **CI dūmų testas ir statinis patikrinimas** (`.github/workflows/smoke-test-hosted-agent.yml`): viena `static` užduotis vykdo
  `py_compile` ir markdown-link-check kiekvienoje PR užklausoje/ir kita `smoke` užduotis vykdo AI Smoke Test
  veiksmą su įdiegta prieglobos agento versija (OIDC, `workflow_dispatch`).
- **Būtinosios sąlygos ir sąrankos gairės** pridėtos prie kiekvienos pamokos ir pagrindinio README
  (Python 3.12+, `az login`, modelių gairės, išlaidos ir išvalymas).
- **Naujas pagrindinis dokumentas**: `MIGRATION-GUIDE.md`.

### Pakeista
- **Prekės ženklo keitimas**: *Azure AI Foundry* → **Microsoft Foundry** visame kurse.
- **SDK perkėlimas** į dabartinę Microsoft Agent Framework sąsają — pavyzdžiuose dabar naudojama
  `agent-framework` `1.2.0` su `FoundryChatClient` ir **Responses API**, vietoje
  ankstesnių `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` šablonų.
- **Priklausomybių versijų fiksavimas**: `requirements.txt` dabar fiksuoja `agent-framework`, `agent-framework-foundry`
  ir susijusių paketų versijas, užuot diegęs versijų nefiksuotas išankstines laidas, todėl pavyzdžiai yra atkuriami.
- **Aplinkos kintamieji** suderinti tarp `deploy.py`, `agent.yaml`, `main.py` ir
  `.env.example` failų.
- README architektūros diagramos ir agento/scenarijų katalogas perrašyti, kad atitiktų pateiktą kodą.

### Pataisyta
- Pataisyta neveikianti nuoroda pagrindiniame README į 4 pamoką (`lesson-4-agentdeployment`).
- Sukurta anksčiau tuščia 3 pamokos README (vertinimai ir stebėsena).
- Pakeistas nebenaudojamas `asyncio.get_event_loop().run_until_complete` šablonas
  mokymosi rekomendacijų agente.

### Nebenaudojama / Pašalinta
- Pašalintas visas nebenaudojamo **GPT-4o / GPT-4.1** modelių naudojimas. Pokalbių ir vertinimo pavyzdžiuose dabar naudojamas
  **gpt-5.1**; kodavimo pavyzdžiuose naudojamas **gpt-5-codex**.
- Dokumentuota, kad **GitHub Models** nebebus palaikoma nuo (2026 m. liepos 30 d.); kursas visus modelius teikia
  per Microsoft Foundry ir nepriklauso nuo GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->