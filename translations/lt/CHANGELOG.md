# Pakeitimų žurnalas

Visi svarbūs kurso **DI agentų kūrimas nuo nulio iki parengimo naudoti produkcinėje aplinkoje** pakeitimai dokumentuojami čia.

Formatas pagrįstas [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Šis kursas yra nuolat atnaujinama mokymo programa, o ne versijomis žymimas programinės įrangos paketas, todėl įrašai grupuojami
pagal pakeitimų įgyvendinimo datą, o ne semantinį versijos numerį.

## 2026 m. gruodžio 10 d.

- Pridėta [8 pamoka: talpinami agentai nuosavame AKS klasteryje](./lesson-8-hosted-agents-on-aks/README.md)
  apie **peržiūros versijos** nuosavo AKS naudojimo parinktį. Joje aptariama, kada ją rinktis, bendras veikimo
  modelis ir tapatybės, peržiūros versijos apribojimai (įskaitant tai, kad negalima diegti iš pirminio kodo, todėl
  reikalingas konteinerio atvaizdas), tinklas ir leidimai, taip pat pateikiamas diegimo, iškvietimo ir stebėjimo
  vadovas. Jame yra konteineriu pagrįstas pavyzdinis agentas su `azure.yaml` , kuris naudoja
  `agentHosting`, ir neprisijungus veikiantis `aks_preflight.py` įrankis, tikrinantis AKS klasterį pagal
  dokumentuotus reikalavimus. Taip pat įtrauktas naujas `aks-hosted-agents` įgūdis ir neprisijungus atliekami testai.
  Pavyzdinis agentas ir jo konteinerio atvaizdas buvo paleisti veikiančioje `gpt-5.1` diegtyje už AKS ribų.
  Klasterio parengimas, diegimas į AKS ir stebėjimas atitinka Microsoft Learn ir oficialų
  pavyzdį, tačiau nebuvo išbandyti nuo pradžios iki pabaigos, nes jiems reikia prenumeratos su įjungta peržiūros versija ir
  mokamų Kata mazgų.
- Pridėtas [įrašyto raginimo agento ir Microsoft Copilot harness praktinis darbas](./lesson-2-agent-development/saved-agents/README.md).
  Besimokantieji gali palyginti versijomis valdomą raginimo apibrėžtį, peržiūros versijos vykdymo aplinką su kiekvienam pokalbiui skirta
  failų darbo sritimi ir esamą talpinamą Python vykdymo aplinką. Vykdymo aplinkos pavyzdyje įjungtas failų skaitymas/rašymas
  neįjungiant apvalkalo komandų, duomenų gavimo iš žiniatinklio ar antrinių agentų.
- Vykdomieji pavyzdžiai atnaujinti naudojant suderinamus fiksuotų versijų SDK komponentus. Pataisyta DevUI registracija,
  vektorinės saugyklos indeksavimas, vertinimo įvestys, talpinamos aplinkos diegimas, ChatKit pokalbių atkūrimas,
  autentifikuota Toolbox paieška ir A2A užklausų/atsakymų apdorojimas.
- Išplėstas [kurso CI](./README.md#validate-the-samples) : greta kompiliavimo į baitų kodą ir pakeistų dokumentų
  nuorodų tikrinimo pridėti vykdymo laiko kontraktų testai, naudotojo sąsajos patikros, konteinerių kūrimas paleidžiant 4 pamokos talpinamą
  ir 8 pamokos AKS agentus, azd apibrėžčių patikros ir visų prižiūrimų Markdown dokumentų tikrinimas.
  Įtraukimo užklausoms ir savaitiniams paleidimams Azure prisijungimo duomenų nereikia. Atskiras rankinis pirminis testas gali
  būti nukreiptas į esamą talpinamo agento, numatytojo raginimo arba valdomos vykdymo aplinkos diegtį. GitHub Actions
  darbo eigos tikrinamos su actionlint, įskaitant 13 pamokos diegimo ir vertinimo šablonus.
  Pirmasis GitHub talpinamas paleidimas aptiko du trūkumus, kurių vietiniai paleidimai neaptiko: lychee 0.24 pakeitė
  savo archyvo paketą, todėl nuorodų tikrintuvas perkeltas į `lychee-action` 2.9.0, o konteinerių patikros
  dabar kartojamos įvykus bet kokiai ryšio klaidai, nes Docker sistemoje Linux iš naujo nustato ryšį su paskelbtu prievadu,
  kol konteinerio viduje esantis serveris nepradeda jo klausytis.
- Dependabot naudojimas išplėstas už GitHub Actions ribų: įtraukti septyni fiksuotų versijų Python priklausomybių rinkiniai, ChatKit
  naudotojo sąsaja ir baziniai konteinerių atvaizdai. Po septynių dienų laukimo laikotarpio naujinimai grupuojami į savaitines įtraukimo užklausas,
  kad kurso tikrinimo darbo eiga juos patikrintų prieš sujungiant.
- Patikrintas įrankių rinkinys atnaujintas iki **azd 1.40.2** ir **Foundry agents plėtinio 1.3.1**
  (anksčiau `1.0.0-beta.22`). Įtraukimo užklausose tikrinamos šios fiksuotos versijos. Savaitinio paleidimo metu taip pat tikrinami
  naujausias azd ir `azd ext install microsoft.foundry`: būtent tokio diegimo būdo
  mokoma pamokose, todėl nauja pirminio projekto versija čia aptinkama dar prieš pasiekiant besimokančiuosius.
  `microsoft.foundry` rinkinyje nėra beta versijos vertinimų plėtinio
  (`azure.ai.evaluations`, kurį naudoja `azd ai eval`) arba beta versijos duomenų rinkinių plėtinio
  (`azure.ai.dataset`, kurį naudoja `azd ai dataset`); pamokose, kurioms jų reikia, jie įdiegiami atskirai.
  Paleidimas švarioje aplinkoje parodė, kad 9 pamokos išteklių šalinimo dalies duomenų rinkinio komandos neatitiko
  dokumentacijos patikros, kol nebuvo užfiksuota to plėtinio versija.
- Pridėti neprisijungus atliekami saugyklos kontraktų testai (`tests/test_repository_contracts.py`). CI
  patikra su tyčia sugadintu manifestu parodė, kad `azd ai agent doctor --local-only` netikrina,
  ar egzistuoja kodo diegimo įėjimo taškas, todėl testais tikrinamas kiekvienos azd apibrėžties projekto
  aplankas, įėjimo taškas, Dockerfile ir dokumentuoti kintamieji. Testai taip pat nesėkmingi, kai testų rinkinys
  neįtrauktas į CI, ir ieško pirminiame kode nebenaudojamų modelių, senųjų klientų ir tikrų identifikatorių ar slaptųjų duomenų.
  Patvirtinta, kad kiekviena taisyklė aptinka tyčia įterptą pažeidimą neišspausdindama aptiktos reikšmės.
- Pridėta dokumentacijos patikra `.github/scripts/check_azd_docs.py`, kuri tikrina `azd` komandas
  Markdown pavyzdžiuose ir GitHub Actions `run:` blokuose pagal įdiegto CLI `--help`ir baigiasi nesėkme
  aptikus nežinomą antrinę komandą ar vėliavėlę. CI aplinkoje ji vykdoma su fiksuotomis plėtinių versijomis, nurodytomis
  `.github/azd-extensions.txt`, o kas savaitę – su naujausia versija, kad pervadinta vėliavėlė būtų aptikta
  dar prieš su ja susiduriant besimokančiajam. Per paskutinį vietinį paleidimą švarioje azd konfigūracijoje, kurioje buvo tik
  fiksuotų versijų plėtiniai, patikrintos 337 komandos (64 skirtingos) ir pasenusių komandų nerasta. Ankstesniame bandomajame
  dokumente aptiktos visos šešios tyčia įterptos klaidos.
- Dokumentuotas modelių gyvavimo ciklas ir pridėta savaitinė patikra. Microsoft Learn nurodo, kad `gpt-5-codex` bus nebenaudojamas
  2027 m. kovo 17 d., o `gpt-5.1` – 2027 m. liepos 13 d., todėl pagrindiniame README ir `AGENTS.md` dabar tai nurodyta ir
  paaiškinta, kaip pereiti prie naujesnio modelio. `.github/scripts/check_model_lifecycle.py` skaito Learn
  naudojimo nutraukimo tvarkaraštį, randa visus šaltiniuose minimus modelius, įspėja likus 180 dienų iki naudojimo nutraukimo ir
  baigiasi nesėkme likus 60 dienų. Patikra vykdoma pagal savaitinį tvarkaraštį, o ne tikrinant įtraukimo užklausas. Patys kurso modeliai
  nepakeisti, todėl iki tų datų dar reikia priimti sprendimą.
- 1–7 pamokos išbandytos veikiančiame Microsoft Foundry projekte (`gpt-5.1`) ir ištaisyti aptikti trūkumai.
  7 pamokos klientas dabar perskaito A2A Agent Card prieš kreipdamasis į serverį, o serveris nebekartoja
  galutinio atsakymo. Per pirmąjį realų 4 pamokos talpinamo agento pirminį testą jis atsakė į
  ne į temą pateiktą užklausą, todėl jo veikimo srities instrukcijos sugriežtintos ir dabar visas pirminių testų rinkinys sėkmingas. Vienas
  2 pamokos pavyzdys, kuriam reikia asmeninio GitHub prieigos rakto, nebuvo paleistas, o 5 pamokos nuosavos
  saugyklos ir Capability Host veiksmai nebuvo išbandyti realioje aplinkoje.
- Pridėta [9 pamoka: agentų optimizavimo priemonė](./lesson-9-agent-optimizer/README.md) (peržiūros versija), kurioje pateikiamas
  vertinimu pagrįstas optimizavimo ir kandidatų peržiūros ciklas. Realiame bandyme laimėjęs kandidatas pagerino išmatuotą
  rezultatą, tačiau pernelyg prisitaikė prie mažo duomenų rinkinio, todėl pamokoje prieš jį naudojant reikalaujama įvertinti su atskirtu duomenų rinkiniu.
- Pridėta [10 pamoka: rutinos](./lesson-10-routines/README.md) (peržiūros versija), kurioje aptariami suplanuoti ir
  įvykių suaktyvinami agentų paleidimai, paleidimų istorija, gyvavimo ciklo valdymas ir išteklių šalinimas. Vienkartinės ir penkių minučių
  cron rutinos išbandytos realioje aplinkoje; įvykių suaktyvinami scenarijai dokumentuoti, bet nepatikrinti.
- Pridėta [11 pamoka: balso agentai](./lesson-11-voice-agents/README.md), kurioje aptariamas visuotinai prieinamas valdomų balso agentų
  scenarijus ir realiojo laiko, telefonijos bei susijusių funkcijų peržiūros versijos ribos. Tekstą įvedantys ir WAV
  klientai išbandyti realioje aplinkoje; švarus `azd deploy` ir mikrofono įvestis lieka nepatikrinti.
- Pridėta [12 pamoka: produkcinės aplinkos stebėsena](./lesson-12-production-monitoring/README.md), kurioje aptariami
  Application Insights sekimo duomenys, KQL ir nuolatinis vertinimas. Galutinės filtruotų paleidimų, apimties ir
  klaidų užklausos pakartotinai paleistos realioje aplinkoje ir serverio pusės agentų operacijų intervalus skaičiuoja po vieną kartą.
- Pridėta [13 pamoka: agentų CI/CD](./lesson-13-agent-cicd/README.md)su GitHub Actions šablonais,
  skirtais neprisijungus atliekamoms įtraukimo užklausų patikroms, parengiamosios aplinkos pirminiams testams, vertinimo kontrolės taškams, perkėlimui ir grąžinimui.
  Komandos pakartotinai vykdytos laikiname projekte; nei GitHub talpinamas paleidimas, nei
  `azd pipeline config` nebuvo vykdyti.
- Pridėta [14 pamoka: atmintis ir įgūdžiai](./lesson-14-memory-and-skills/README.md) (peržiūros versija), kurioje aptariama
  pokalbius apimanti atmintis, naudotojų izoliavimas, atminties ištrynimas ir versijomis valdomi daugkartinio naudojimo įgūdžiai.
  SDK darbo eigos išbandytos realioje aplinkoje; `azd ai skill` CLI operacijos lieka nepatikrintos.

## 2026 m. gruodžio 2 d.

### Pridėta
- **Agento tipo pasirinkimas** 1 pamokoje: Foundry raginimo, balso raginimo ir talpinami agentai;
  tiesioginiai Responses API iškvietimai; Microsoft 365 Copilot deklaratyvieji ir pasirinktinio modulio agentai; taip pat
  Microsoft Copilot harness kaip vykdymo aplinkos pasirinkimas, o ne dar vienas agento tipas.
- Trumpi paaiškinimai 4–7 pamokose, kodėl Developer Onboarding Agent naudoja talpinamą
  agentą, kaip įrankių rinkiniai aprėpia skirtingus agentų tipus ir kuo integruoti antriniai agentai skiriasi nuo tinklu susietų A2A partnerių.
- Produkcinės aplinkos palyginimas, vykdymo aplinkos valdymo kontrolinio sąrašo punktas ir scenarijų klasifikavimo užduotis
  5 pamokoje, taip pat aktualios šaltinių nuorodos kiekvienoje pamokoje.

### Pakeista
- Atnaujinimas patikrintas pagal Microsoft dokumentaciją **2026 m. gruodžio 2 d.**. Microsoft
  Copilot harness aplinka Foundry platformoje tebėra **(peržiūros versijos)**, ją galima pasirinkti tik kuriant,
  ji nepalaiko nuosavų modelių ir nerekomenduojama produkcinei aplinkai.
- Atskirta Copilot Studio naujinimo funkcija **(peržiūros versija)**, kuri iš standartinio agento sukuria naują vykdymo aplinkos agentą,
  nuo Foundry vykdymo aplinkos pasirinkimo, galimo tik kuriant agentą.
- Pataisytos pasenusios rekomendacijos: **Azure AI User → Foundry User**, nemokamas/visada įjungtas sekimas →
  aiškiai sukonfigūruota telemetrija, už kurią gali būti taikomas mokestis, vykdomas perkėlimas → jau
  perkeltas pavyzdys ir teiginiai apie Code Interpreter → pateiktas vien modeliu pagrįstas programavimo pavyzdys.
- Privatus tinklas atskirtas nuo bazinės/standartinės saugyklos pasirinkimo: nuosavas virtualusis tinklas
  palaiko abu variantus. Išsaugotas skirtumas tarp Hosted Agent ir Capability Host.
- Ankstesnės Toolbox SDK ištraukos pažymėtos kaip istorinės arba iliustracinės ir pridėtos nuorodos į dabartines valdymo
  rekomendacijas nekeičiant kodo pavyzdžių ar fiksuotų priklausomybių. Paaiškinta, kad perkėlimo vadove
  pateikiamos liepos mėnesio SDK signatūros, o ne dabartinės priklausomybių versijos.
- Pagrindinio README būsimos talpinimo parinkčių informacijos vieta pakeista agentų tipų apžvalga,
  o GitHub Models naudojimo nutraukimo rekomendacijos perkeltos į būtąjį laiką.
- Pataisytos perkeltų ChatKit ir A2A išteklių nuorodos, vietoj Learn MCP programinės sąsajos galinio taško pateikta nuoroda į
  dokumentaciją ir iš 4 pamokos pašalintas neegzistuojančio įgyvendinimo plano įrašas.

### Nebenaudojama / Pašalinta
- **Foundry deklaratyviosios darbo eigos (peržiūros versija) nebenaudojamos nuo 2026 m. gruodžio 1 d..** Naudokite kodu pagrįstą
  orkestravimą su Microsoft Agent Framework talpinamame agente. Tai nereiškia, kad nutraukiamas Agent
  Framework darbo eigų naudojimas. Žr. [paslaugos perkėlimo rekomendacijas](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` lieka 2026 m. liepos mėn. SDK nuoroda, o ne paslaugos pakeitimų vadovu.

## 2026 m. liepos 13 d.

### Pridėta
- **Saugyklos paruošimas viešam bendrinimui** – sustiprintas `.gitignore` pridedant atskirus
  Python / užrašinių / slaptųjų duomenų / operacinės sistemos skyrius (aplinkos failų variantai, `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`), kartu išsaugant kiekvieną `*.env.example`
  versijų kontrolėje. Pridėtas šis `CHANGELOG.md`, `AGENTS.md` prisidėjimo/agentų vadovas ir kurso įgūdžių
  failai.

### Pakeista
- Saugykla paruošta viešam bendrinimui: iš paskelbtų dokumentų pašalinti asmeniniai ir realios aplinkos identifikatoriai
  (paskyrų, projektų, išteklių grupių ir tapatybių pavadinimai) o vidinė
  modernizavimo/spragų analizės ataskaita perkelta iš saugyklos (jos santrauka besimokantiesiems pateikta šiame
  pakeitimų žurnale).

## [2026 Foundry modernisation]

Išsamus techninis, terminijos ir mokymo programos atnaujinimas, suderinantis kursą su
**Microsoft Foundry 2026** platforma. Žr. `MIGRATION-GUIDE.md` kur pateikiama išsami informacija apie kodo perkėlimą.

### Pridėta
- **5 pamoka – produkcinės aplinkos talpinami agentai** (`lesson-5-hosted-agents-production/`): Hosted Agents ir
  Capability Hosts palyginimas, nuosavos Cosmos DB / Storage / AI Search naudojimas, atminties ir pokalbių gijų išsaugojimas,
  Hosted MCP patvirtinimo darbo eigos ir valdymo kontrolinis sąrašas.
- **6 pamoka – Microsoft Toolbox** (`lesson-6-toolbox/`): vieną kartą apibrėžkite įrankius ir valdykite juos
  centralizuotai; taip pat pateiktas vykdomasis naudojimo pavyzdys (`toolbox_agent.py`) , kuris pasiekia įrankių rinkinį per
  vieną MCP galinį tašką.
- **7 pamoka – keli agentai ir A2A** (`lesson-7-multi-agent-a2a/`): padarykite agentą prieinamą per atvirą
  Agent-to-Agent (A2A) protokolą (`a2a_server.py`) ir naudokite nuotolinį agentą kaip lygiavertį partnerį
  (`a2a_client.py`). Patikrinta realioje aplinkoje nuo pradžios iki pabaigos.
- **Užduočių rekomendavimo agentas** (`lesson-2-agent-development/task-recommendation-agent.py`):
  įgyvendina 1 pamokos 2 scenarijų, kaip įrankį naudodamas nuotolinį GitHub MCP serverį.
- **Vektorinės saugyklos parengimo scenarijus** (`setup_vector_store.py`): sukuria ir užpildo vektorinę saugyklą,
  nuo kurios priklauso darbuotojų paieškos agentas (anksčiau minėtas, bet trūko).
- **CI greitasis testas + statinė patikra** (`.github/workflows/smoke-test-hosted-agent.yml`): viena `static` užduotis vykdo
  `py_compile` ir markdown-link-check kiekviename PR/push įvykyje; viena `smoke` užduotis vykdo AI Smoke Test
  veiksmą su įdiegtu priglobtu agentu (OIDC, `workflow_dispatch`).
- **Būtinosios sąlygos ir sąrankos gairės** pridėtos prie kiekvienos pamokos ir pagrindinio README failo
  (Python 3.12+, `az login`, modelių gairės, sąnaudos ir išvalymas).
- **Naujas pagrindinis dokumentas**: `MIGRATION-GUIDE.md`.

### Pakeista
- **Prekės ženklo pakeitimas**: *Azure AI Foundry* → **Microsoft Foundry** visame kurse.
- **SDK migracija** į dabartinę Microsoft Agent Framework sąsają — pavyzdžiuose dabar naudojama
  `agent-framework` `1.2.0` su `FoundryChatClient` ir **Responses API**, pakeičiant
  ankstesnius `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` šablonus.
- **Fiksuotos priklausomybių versijos**: `requirements.txt` dabar fiksuoja `agent-framework`, `agent-framework-foundry`
  ir susijusius paketus, užuot diegus išankstines versijas be fiksuotų versijų, todėl pavyzdžius galima atkurti.
- **Aplinkos kintamieji** suderinti visose `deploy.py`, `agent.yaml`, `main.py` ir
  `.env.example` failuose.
- README architektūros diagramos ir agentų/scenarijų katalogas perrašyti taip, kad atitiktų pateiktą kodą.

### Ištaisyta
- Pataisyta neveikianti nuoroda pagrindiniame README faile į Lesson 4 (`lesson-4-agentdeployment`).
- Sukurtas anksčiau tuščias Lesson 3 README (vertinimas ir stebėsena).
- Pakeistas nebenaudojamas `asyncio.get_event_loop().run_until_complete` šablonas
  mokymosi rekomendacijų agente.

### Nebenaudojama / Pašalinta
- Pašalintas visas nebenaudojamo **GPT-4o / GPT-4.1** modelių naudojimas. Pokalbių ir vertinimo pavyzdžiuose dabar naudojamas
  **gpt-5.1**; kodavimo pavyzdžiuose naudojamas **gpt-5-codex**.
- Dokumentuota, kad **GitHub Models** bus pašalintas (2026 m. liepos 30 d.); kurse galima naudoti visus modelius
  per Microsoft Foundry, o kursas nepriklauso nuo GitHub Models.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->