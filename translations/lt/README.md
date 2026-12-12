# DI agentų kūrimas nuo pradžių iki parengimo naudoti

![DI agentų kūrimas nuo pradžių iki parengimo naudoti](../../translated_images/lt/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Palaikymas keliomis kalbomis

#### Vertimus prižiūri [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Arabų](../ar/README.md) | [Bengalų](../bn/README.md) | [Bulgarų](../bg/README.md) | [Birmiečių (Mianmaras)](../my/README.md) | [Kinų (Supaprastintoji)](../zh-CN/README.md) | [Kinų (Tradicinė, Honkongas)](../zh-HK/README.md) | [Kinų (Tradicinė, Makao)](../zh-MO/README.md) | [Kinų (Tradicinė, Taivanas)](../zh-TW/README.md) | [Kroatų](../hr/README.md) | [Čekų](../cs/README.md) | [Danų](../da/README.md) | [Olandų](../nl/README.md) | [Estų](../et/README.md) | [Suomių](../fi/README.md) | [Prancūzų](../fr/README.md) | [Vokiečių](../de/README.md) | [Graikų](../el/README.md) | [Hebrajų](../he/README.md) | [Hindi](../hi/README.md) | [Vengrų](../hu/README.md) | [Indoneziečių](../id/README.md) | [Italų](../it/README.md) | [Japonų](../ja/README.md) | [Kanadų](../kn/README.md) | [Khmerų](../km/README.md) | [Korėjiečių](../ko/README.md) | [Lietuvių](./README.md) | [Malajų](../ms/README.md) | [Malajalių](../ml/README.md) | [Maratų](../mr/README.md) | [Nepaliečių](../ne/README.md) | [Nigerijos pidžinas](../pcm/README.md) | [Norvegų](../no/README.md) | [Persų (Farsi)](../fa/README.md) | [Lenkų](../pl/README.md) | [Portugalų (Brazilija)](../pt-BR/README.md) | [Portugalų (Portugalija)](../pt-PT/README.md) | [Pandžabų (Gurmukhi)](../pa/README.md) | [Rumunų](../ro/README.md) | [Rusų](../ru/README.md) | [Serbų (Kirilica)](../sr/README.md) | [Slovakų](../sk/README.md) | [Slovėnų](../sl/README.md) | [Ispanų](../es/README.md) | [Suahilių](../sw/README.md) | [Švedų](../sv/README.md) | [Tagalų (Filipiniečių)](../tl/README.md) | [Tamilų](../ta/README.md) | [Telugų](../te/README.md) | [Tajų](../th/README.md) | [Turkų](../tr/README.md) | [Ukrainiečių](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamiečių](../vi/README.md)

> **Klonuoti į vietinį kompiuterį?**
>
> Šioje saugykloje yra daugiau nei 50 vertimų į įvairias kalbas, todėl atsisiunčiamų duomenų kiekis gerokai išauga. Norėdami klonuoti saugyklą be vertimų, naudokite dalinį išsiregistravimą:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Taip gausite viską, ko reikia kursui užbaigti, ir atsisiuntimas bus gerokai spartesnis.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Kursas, kuriame mokoma DI agentų kūrimo ir diegimo gyvavimo ciklo pagrindų

[![GitHub licencija](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![GitHub bendradarbiai](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![GitHub problemos](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![GitHub ištraukimo užklausos](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Kviečiame teikti ištraukimo užklausas](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

## 🌱 Pradžia

Šį kursą sudaro pamokos, kuriose aptariami DI agentų kūrimo ir diegimo pagrindai.

Kiekviena pamoka grindžiama ankstesne, todėl rekomenduojame pradėti nuo pradžių ir nuosekliai pereiti visą kursą.

Jei norite daugiau sužinoti apie DI agentus, galite peržiūrėti [Kursą „DI agentai pradedantiesiems“](https://aka.ms/ai-agents-beginners).

### Susipažinkite su kitais besimokančiaisiais ir gaukite atsakymus į klausimus

Jei įstrigote arba turite klausimų apie DI agentų kūrimą, prisijunkite prie specialaus mūsų „Discord“ kanalo [Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6).

### Ko jums reikės

1 ir 5 pamokose daugiausia dėmesio skiriama projektavimo ir parengimo naudoti sprendimams. Kitose pamokose pateikiami vykdomi pavyzdžiai. Galite [sukurti šios saugyklos šaką](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) ir turėti savo kopiją.

Šiame kurse šiuo metu naudojama:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — projektas su įdiegtu **GPT-5 serijos** modeliu (pavyzdžiui, `gpt-5.1`). Nenaudokite **nepalaikomų** GPT-4o / ir GPT-4.1 modelių.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — prieš paleisdami bet kurį pavyzdį prisijunkite naudodami `az login` paskyrą
- **Python 3.12 arba naujesnė versija**

Prieš pradėdami įsitikinkite, kad turite prieigą prie šių paslaugų.

**Modelio gyvavimo ciklas:** Foundry modeliai nebenaudojami pagal paskelbtą grafiką. 2026 m. gruodžio 10 d. „Microsoft Learn“ nurodo, kad `gpt-5-codex` (kodavimo agento modelis) bus nebepalaikomas nuo **2027 m. kovo 17 d.** o `gpt-5.1` nuo **2027 m. liepos 13 d.**; naujesni GPT-5 ir GPT-6 modeliai paprastai jau yra pasiekiami. Dauguma tekstinių agentų pavyzdžių diegimo pavadinimą nuskaito iš aplinkos kintamojo, pavyzdžiui, `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` arba `MODEL_DEPLOYMENT`; kai kuriems pavyzdžiams jis būtinas, o kiti naudoja numatytąją reikšmę. Norėdami pereiti prie naujesnio modelio, jį įdiekite ir pakeiskite pavyzdžio kintamojo arba išsaugoto agento konfigūracijos reikšmę. Kai kuriuose aprašuose modelis nurodytas tiesiogiai, įskaitant 8 pamokos `azure.yaml`. Prieš pradėdami patikrinkite [modelių nebenaudojimo grafiką](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) . Kas savaitę vykdomas CI patikrinimas įspėja, kai šiame kurse nurodytas modelis artėja prie nebenaudojimo datos.

### Kūrimas konteineryje

Konfigūracija [devcontainer](../../.devcontainer/devcontainer.json) suteikia Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI ir Python bei Bicep
plėtinius, skirtus VS Code. Ji taip pat veikia su GitHub Codespaces.

1. Vietiniam kūrimui įdiekite Docker Desktop (arba kitą su Docker suderinamą vykdymo aplinką) ir VS Code **Dev Containers** plėtinį, tada paleiskite Docker.
2. Atidarykite šią saugyklą VS Code ir paleiskite komandą **Dev Containers: Reopen in Container** iš komandų paletės arba sukurkite šiai saugyklai skirtą Codespace.
3. Palaukite, kol sąranka įdiegs šakninio katalogo Python reikalavimus į `/home/vscode/.venvs/course`, kuris automatiškai parenkamas Python ir naujiems terminalams. Neaktyvinkite virtualiosios aplinkos, sukurtos pagrindinėje operacinėje sistemoje.
4. Šakniniame kataloge sukurkite failą `.env` iš [`.env.example`](../../.env.example), išsaugodami esamas reikšmes, ir įrašykite savo Microsoft Foundry projekto bei modelio nustatymus.
5. Konteinerio terminale prisijunkite naudodami `az login --use-device-code`. Diegimo pamokoms taip pat paleiskite `azd auth login --use-device-code`.

Vykdykite pamokų instrukcijas, kad paleistumėte pavyzdžius. DevUI prievadai **8090-8096**, A2A
serverio prievadas **9000**, ir ChatKit prievadai **3000** bei **8001** persiunčiami automatiškai.
Konteinerio sąrankos metu agentai nepaleidžiami, o Azure ištekliai nesukuriami.

4 pamokai reikia papildomų vidinės programos, priglobto agento ir sąsajos priklausomybių. Vadovaukitės jos
[sąrankos instrukcijomis](./lesson-4-agentdeployment/README.md), naudodami atskiras
virtualiąsias aplinkas Python komponentams, kad kiekvienas naudotų savo priklausomybes.
Įdiekite sąsajos paketus komanda `npm ci`
iš jos sąsajos katalogo.

Kūrimo konteinerio Python 3.12 gali vykdyti kurso pavyzdžius ir ChatKit. Tačiau pačiai
priglobtai vykdymo aplinkai naudokite jos Python 3.13 Dockerfile arba pamokos `azd` šaltinio
diegimą; abiem atvejais vykdymo aplinka parenkama atskirai nuo kūrimo konteinerio.

Jei naudojate naršyklėje veikiančią GitHub Codespaces aplinką, paleiskite sąsają iš to katalogo
aiškiai leisdami jos persiųstą pagrindinio kompiuterio vardą, vykdydami
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

Konteineris gali pasiekti pagrindinio kompiuterio Docker tarnybą, kad galėtų kurti 4 pamokos atvaizdus. Atidarykite tik
patikimas saugyklas, nes prieiga prie Docker suteikia galimybę valdyti pagrindinio kompiuterio tarnybą.
Azure kredencialai iš pagrindinio kompiuterio neįkeliami; prisijunkite konteineryje iš naujo
jį atkūrę. Esami `.env` failai konteinerio sąrankos metu niekada neperrašomi.

> **💰 Išlaidos ir išteklių valymas.** Praktinėse pamokose sukuriami tikri Azure ištekliai – Microsoft Foundry
> projektas, modelio diegimas, vektorių saugykla ir (4–6 pamokose) priglobti agentai ir įrankių rinkiniai.
> Kol šie ištekliai egzistuoja, jie gali kainuoti. Baigę pamoką arba visą kursą, ištrinkite
> nebereikalingus išteklius. Paprasčiausia viską įtraukti į atskirą išteklių
> grupę ir baigus darbą ištrinti visą grupę:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Taip pat galite atskirai ištrinti agentus, vektorių saugyklas ir įrankių rinkinius Foundry portale.

> **Pastaba apie modelius.** Šiame kurse visi modeliai teikiami per **Microsoft Foundry**. ; čia **nenaudojami**
> 2026 m. liepos 30 d. *nebenaudojami*, GitHub Models **modeliai** — Microsoft Foundry yra
> oficialus perkėlimo būdas. Jei turite senesnio kodo, kuris naudoja GitHub Models, nurodykite Foundry
> modelio diegimą.

Pradėkite nuo temos [Agento tipo pasirinkimas](./lesson-1-agent-design/README.md#choosing-an-agent-type)
ir palyginkite Foundry raginimo bei priglobtus agentus, Microsoft Copilot vykdymo aplinką **(— peržiūros versiją —)** Foundry aplinkoje ir Microsoft 365 Copilot agentus. Kurse „Developer Onboarding Agent“
logika lieka jūsų kode, o Foundry pasirūpina jo priglobimu gamybinėje aplinkoje.
Norėdami pamatyti kodo skirtumus, paleiskite

išsaugoto raginimo agento ir valdomos vykdymo aplinkos laboratorinį darbą [. Numatytoji raginimo agento versija pateikia įvedimo į darbą kontrolinį sąrašą. Vykdymo aplinkos pavyzdyje jis išsaugomas pokalbio darbo srityje ir perskaitomas kitame etape. Naudokite](./lesson-2-agent-development/saved-agents/README.md)4 pamoką [jei norite, kad Foundry vykdytų jūsų Python procesą. Prieš pasirinkdami modelį, įrankį ar peržiūros vykdymo aplinką, patikrinkite](./lesson-4-agentdeployment/README.md) Foundry pasiekiamumo lentelę [.](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) prieš pasirinkdami modelį, įrankį ar peržiūros vykdymo aplinką.

## 🗃️ Pamokos

| **Pamoka**         | **Aprašas**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Agentų projektavimas](./lesson-1-agent-design/README.md)       | Įvadas į mūsų „Developer Onboarding“ agento panaudojimo atvejį ir veiksmingų agentų projektavimą  |
| [Agentų kūrimas](./lesson-2-agent-development/README.md)  | Naudodami Microsoft Agent Framework (MAF)sukurkite specializuotų agentų rinkinį, padedantį naujiems kūrėjams pradėti dirbti.       |
| [Agentų vertinimas](./lesson-3-agent-evals/README.md)  | Naudodami Microsoft Foundry išsiaiškinkite, kaip veikia mūsų DI agentai ir kaip juos patobulinti. |
| [Agentų diegimas](./lesson-4-agentdeployment/README.md)   | Naudodami Microsoft Foundry priglobtus agentus ir OpenAI ChatKit sužinokite, kaip įdiegti DI agentą gamybinėje aplinkoje.       |
| [Gamybinėje aplinkoje priglobti agentai](./lesson-5-hosted-agents-production/README.md)   | Parenkite priglobtą agentą darbui įmonės gamybinėje aplinkoje: priglobti agentai ir galimybių pagrindiniai kompiuteriai, nuosava saugykla, atmintis ir valdymas.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Apibrėžkite įrankius vieną kartą ir valdykite juos centralizuotai: sukurkite įrankių rinkinį, naudokite jį agentui per vieną MCP galinį punktą ir saugiai versijuokite įrankius.       |
| [Daugiagentės sistemos ir A2A](./lesson-7-multi-agent-a2a/README.md)   | Kurti agentus kaip tinklo paslaugas: pateikti agentą per atvirą Agent-to-Agent (A2A) protokolą ir naudoti nuotolinį agentą kaip lygiavertį.       |
| [Priglobti agentai jūsų AKS klasteryje (Peržiūros versija)](./lesson-8-hosted-agents-on-aks/README.md)   | Paleiskite priglobtą agentą jūsų valdomame Kubernetes klasteryje: naudokite savo AKS klasterį, bendrą veikimo modelį, išankstinį klasterio patikrinimą ir diegimo instrukciją.       |
| [Agentų optimizavimo įrankis (Peržiūros versija)](./lesson-9-agent-optimizer/README.md)   | Tobulinkite agentą naudodami vertinimu pagrįstą ciklą: įvertinkite pradinę versiją, leiskite Agent Optimizer pasiūlyti kandidatus, tada peržiūrėkite ir pritaikykite geriausią variantą.       |
| [Rutinos (Peržiūros versija)](./lesson-10-routines/README.md)   | Paleiskite agentą pagal tvarkaraštį arba įvykus įvykiui, peržiūrėkite vykdymų istoriją ir ištrinkite rutinas, kad jos nebešvaistytų žetonų.       |
| [Balso agentai](./lesson-11-voice-agents/README.md)   | Suteikite agentui balsą: sukurkite valdomą balso agentą, kalbėkite su juo iš Python aplinkos be mikrofono ir susipažinkite su įvykių eiga, delsa bei sauga.       |
| [Stebėsena produkcinėje aplinkoje](./lesson-12-production-monitoring/README.md)   | Prižiūrėkite agentą po paleidimo: siųskite pėdsakus į Application Insights, pateikite jų užklausas naudodami KQL ir vertinkite tiesioginį srautą nuolatiniu vertinimu (peržiūros versija).       |
| [CI/Agentų CD](./lesson-13-agent-cicd/README.md)   | Apsaugokite agentus nuo regresijų: vykdykite vertinimus ir dūmų testus GitHub Actions aplinkoje ir perkelkite patikrintą versiją į produkcinę aplinką.       |
| [Atmintis ir įgūdžiai (Peržiūros versija)](./lesson-14-memory-and-skills/README.md)   | Suteikite agentui ilgalaikę atmintį visuose pokalbiuose ir supakuokite pakartotinai naudojamus, versijuojamus įgūdžius, kuriuos galite priskirti agentams.       |


## Pavyzdžių tikrinimas

Kurso [tikrinimo darbo eiga](../../.github/workflows/smoke-test-hosted-agent.yml) vykdoma kuriant ištraukimo užklausas, siunčiant pakeitimus į `main`ir kas savaitę. Savaitinis vykdymas aptinka pokyčius už šios saugyklos ribų, įskaitant priklausomybes, naujas azd arba Foundry plėtinio versijas ir perkeltą dokumentaciją. Šioms užduotims reikia tinklo prieigos paketams įdiegti, tačiau **nereikia Azure paskyros, modelio diegimo, PAT ar tikros `.env`**.

| Tikrinimas | Paleidimas vietoje |
| --- | --- |
| Python pavyzdžių veikimas ir SDK suderinamumas | Naudokite **atskirą virtualiąją aplinką** saugyklos šakniniame kataloge (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, atitinkančią vykdymo aplinką), ir `lesson-4-agentdeployment/chatkit-server` (3.12). Kiekvienoje jų paleiskite `python -m pip install -r requirements.txt`, `python -m pip check`, tada `python -m unittest discover -v -s tests`. |
| Saugyklos sutartys | Šakninių testų rinkinio dalis (`tests/test_repository_contracts.py`). Tikrinimas nepraeina, jei azd apraše nurodomas neegzistuojantis įvesties taškas, Dockerfile arba projekto aplankas, nuskaitomas nedokumentuotas kintamasis arba yra testų rinkinys, kurio CI nevykdo. Taip pat šaltinio failuose ieškoma nebenaudojamų modelių, senųjų klientų ir realių identifikatorių ar slaptų duomenų. |
| ChatKit sąsaja | Iš `lesson-4-agentdeployment/chatkit-server/frontend`, paleiskite `npm ci` ir `npm run build` naudodami Node.js 22. |
| Diegimo paketų kūrimas | CI sukompiliuoja pasirenkamą registro Bicep kodą, sukuria 4 pamokos priglobto agento ir 8 pamokos AKS agento Docker atvaizdus pagal nurodytas priklausomybių versijas ir patikrina `/readiness` kiekviename iš jų. Vykdoma `azd ai agent doctor --local-only` su nepasiekiamu testavimo galiniu punktu kiekviename `azure.yaml` kurse esančiame (priglobtame, valdomame testavimo karkase ir [AKS priglobtame](./lesson-8-hosted-agents-on-aks/README.md) šiuo metu). Ištraukimo užklausose naudojamos nurodytos azd ir plėtinio versijos (`.github/azd-extensions.txt`); savaitinio vykdymo metu taip pat įdiegiamos naujausios versijos naudojant `azd ext install microsoft.foundry`. Agentas nediegiamas. |
| Darbo eigos sintaksė | CI vykdo actionlint kurso darbo eigai ir 13 pamokos diegimo bei vertinimo šablonams patikrinti. Vietoje paleiskite `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Dokumentuotos azd komandos | `python .github/scripts/check_azd_docs.py` tikrina Markdown pavyzdžius ir GitHub Actions `run:` blokus ir pateikia klaidą, jei `azd` komandos, jos poaibio komandos arba parinkties nėra įdiegtoje CLI. Paleiskite tai įdiegę plėtinius, nurodytus `.github/azd-extensions.txt`; prisijungti nereikia. |
| Modelio gyvavimo ciklas | Savaitinio vykdymo metu `python .github/scripts/check_model_lifecycle.py` palygina kiekvieną šaltiniuose minimą modelį su [Learn modelių nutraukimo tvarkaraščiu](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Įspėjama likus 180 dienų iki nutraukimo, o likus 60 dienų pateikiama klaida. |
| Dokumentacija ir sintaksė | CI sukompiliuoja sekamus Python failus ir patikrina vietinius kelius, inkarus bei viešas nuorodas šaltinio Markdown dokumentuose. Sugeneruoti vertimai neredaguojami. |

**Kam reikalinga Azure:** Vietiniai patikrinimai negali nustatyti, ar modelis pasiekiamas jūsų regione, ar tapatybė gali skaityti jūsų duomenis ir ar agentas pateikia naudingą atsakymą. Norėdami atlikti **esamo** diegimo dūmų testą, paleiskite **Foundry kurso tikrinimas → Vykdyti darbo eigą** adresu `main`Pasirinkite `hosted`, `prompt`arba `harness` ir pateikite atitinkamo agento pavadinimą. Raginimo/testavimo karkaso patikra patikrina išsaugotą vykdymo aplinką, per agentui skirtą Responses galinį punktą išsiunčia raginimą, reikalauja užbaigto netuščio teksto ir išvalo pokalbį. Priglobto agento patikrai naudojami [4 pamokos dūmų testo atvejai](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nė viena užduotis agento nediegia.

Konfigūruokite saugyklos kintamąjį `FOUNDRY_PROJECT_ENDPOINT`ir slaptus duomenis `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` bei `AZURE_SUBSCRIPTION_ID` skirtai [GitHub tapatybei, federuotai per OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) su **Foundry User** prieiga prie bandomojo projekto. Už modelių ir įrankių iškvietimus gali būti taikomi mokesčiai. Kokybės vertinimui naudokite [3 pamoką](./lesson-3-agent-evals/README.md) ; sėkmingas dūmų testas nėra kokybės įvertinimas.

## 🎒 Kiti kursai

Mūsų komanda rengia kitus kursus! Peržiūrėkite:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j pradedantiesiems](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js pradedantiesiems](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain pradedantiesiems](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agentai
[![AZD pradedantiesiems](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Edge AI pradedantiesiems](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP pradedantiesiems](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![DI agentai pradedantiesiems](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Generatyvinio DI serija
[![Generatyvinis DI pradedantiesiems](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Generatyvinis DI (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Generatyvinis DI (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![Generatyvinis DI (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Pagrindiniai mokymosi kursai
[![Mašininis mokymasis pradedantiesiems](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Duomenų mokslas pradedantiesiems](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![DI pradedantiesiems](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Kibernetinis saugumas pradedantiesiems](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Žiniatinklio kūrimas pradedantiesiems](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Daiktų internetas pradedantiesiems](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![XR kūrimas pradedantiesiems](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot serija
[![Copilot poriniam programavimui su DI](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot, skirtas C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Copilot nuotykis](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Prisidėjimas prie projekto

Kviečiame prisidėti prie šio projekto ir teikti pasiūlymus. Daugumai prisidėjimo būdų reikia sutikti su
Prisidėtojo licencijos sutartimi (CLA) deklaruojant, kad turite teisę suteikti ir iš tikrųjų suteikiate mums
teisę naudoti jūsų indėlį. Išsamesnės informacijos rasite <https://cla.opensource.microsoft.com>.

Kai pateiksite ištraukimo užklausą, CLA robotas automatiškai nustatys, ar turite pateikti
CLA, ir atitinkamai pažymės PR (pvz., būsenos patikra, komentaras). Tiesiog vykdykite
roboto pateiktas instrukcijas. Tai reikės padaryti tik vieną kartą visose saugyklose, kuriose naudojame savo CLA.

Šiam projektui taikomas [Microsoft atvirojo kodo elgesio kodeksas](https://opensource.microsoft.com/codeofconduct/).
Daugiau informacijos rasite [elgesio kodekso DUK](https://opensource.microsoft.com/codeofconduct/faq/) arba
susisiekite adresu [opencode@microsoft.com](mailto:opencode@microsoft.com) jei turite papildomų klausimų ar pastabų.

## Prekių ženklai

Šiame projekte gali būti projektų, produktų ar paslaugų prekių ženklų arba logotipų. Leidžiamas Microsoft
prekių ženklų ar logotipų naudojimas turi atitikti
[Microsoft prekių ženklų ir prekės ženklo gaires](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Pakeistose šio projekto versijose Microsoft prekių ženklai ar logotipai negali kelti painiavos ar sudaryti įspūdžio, kad projektą remia Microsoft.
Naudojant trečiųjų šalių prekių ženklus ar logotipus, būtina laikytis tų trečiųjų šalių politikos.

## Pagalba

Jei susidūrėte su sunkumais arba turite klausimų apie DI programų kūrimą, prisijunkite:

[Microsoft Foundry Discord](https://discord.gg/Kuaw3ktsu6)

Jei turite atsiliepimų apie produktą arba kyla klaidų kuriant, apsilankykite:

[![Microsoft Foundry kūrėjų forumas](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->