# 1 pamoka. DI agento projektavimas

Šioje pamokoje sukursite asistento, padedančio programuotojui pirmąją darbo savaitę, projektą. Pasirinksite agento tipą, nuspręsite, kas valdo užduočių nukreipimą specialistams, ir nustatysite, kokių įrankių bei duomenų reikia kiekvienai įvedimo į darbą užduočiai.

> **Prieš pradėdami kursą.** Ši pirmoji pamoka yra teorinė – joje nereikia vykdyti kodo.
> Nuo [2 pamokos](../lesson-2-agent-development/README.md) jums reikės: **Azure
> prenumeratos** su prieiga prie **Microsoft Foundry**, įdiegto **`gpt-5.1` modelio**
> (`gpt-5-codex` programavimo užduotims), **Python 3.12+**, ir **Azure CLI**
> (`az login`). Visą [reikalingų priemonių sąrašą](../README.md#what-you-need) ir nuorodas rasite kurso README
> faile.

## Kas yra DI agentai?

![Kas yra DI agentai?](../../../translated_images/lt/what-are-ai-agents.47a544a1d03481ab.webp)

Agentas naudoja modelį ir instrukcijas, kad nuspręstų, kaip atlikti užduotį. Pavyzdžiui, naujam darbuotojui paklausus „Kas vadovauja mano komandai?“, darbuotojų agentas turėtų ieškoti atsakymo, o ne spėlioti.

- **Modelis ir instrukcijos:** Modelis interpretuoja užklausą, o instrukcijose paaiškinama jo paskirtis ir nurodoma, kada ieškoti informacijos kataloge.
- **Įrankiai:** Įrankis leidžia agentui atlikti veiksmus už modelio ribų, pavyzdžiui, ieškoti faile arba pateikti API užklausą dėl atvirų užduočių.
- **Pokalbio būsena:** Būsena išsaugo kontekstą tarp pokalbio ėjimų. Norint prisiminti informaciją tarp atskirų pokalbių, reikia aiškiai suprojektuoti jos saugojimą ir gavimą – tai nevyksta automatiškai.

## Agento tipo pasirinkimas

Prieš rinkdamiesi įrankius nuspręskite, kokią agento dalį turite kontroliuoti patys. Microsoft apibrėžia agentų
tipus kiekvienai platformai atskirai, todėl Foundry užklausų agentas ir Microsoft 365 deklaratyvusis agentas
nėra sukeičiamieji pavadinimai. Pradėkite nuo šio klausimo apie gamybinę aplinką: **kas atsako už orkestravimą
ir vykdymo aplinką – Microsoft ar jūs?** Orkestravimas – tai logika, kuri parenka kitą modelio iškvietimą,
įrankį, specialistą arba patvirtinimo etapą. Valdomas priegloba nebūtinai reiškia, kad už šią
logiką atsako Microsoft: prieglobojamas agentas vykdo jūsų kodą Foundry valdomoje infrastruktūroje.

### Pradėkite nuo platformos ir atsakomybės ribų

Remdamiesi šia apžvalga pasirinkite jūsų įvedimo į darbą scenarijui tinkamą kontrolės lygį, užuot
automatiškai rinkęsi lanksčiausią variantą.

| Platforma ir parinktis | Ką pateikiate jūs | Kas atsako už orkestravimą ir vykdymą? | Rinkitės, kai |
|---|---|---|---|
| **Foundry Agent Service: užklausų agentas** | Modelį, instrukcijas ir palaikomus įrankius, išsaugotus kaip versijuojamą konfigūraciją | Foundry paleidžia agentą ir koordinuoja jo modelį bei įrankius; jūs jį iškviečiate per Responses API | Užduočiai pakanka instrukcijų ir palaikomų įrankių, nereikia individualaus vykdymo aplinkos kodo |
| **Foundry Agent Service: balso užklausų agentas** | Balso agento konfigūraciją | Foundry valdo orkestravimą; klientai prisijungia per Voice Live | Reikia sąveikos balsu realiuoju laiku, patiems neteikiant balso orkestravimo prieglobos |
| **Foundry Agent Service: prieglobojamas agentas** | Savo kodą ir karkasą, supakuotus į konteinerį | Jūs atsakote už taikomosios programos logiką; Foundry teikia galinį punktą, tapatybę, mastelio keitimą, seansus ir stebėseną | Reikia individualaus orkestravimo, tarpinės programinės įrangos, būsenos, šakojimo, žmonių patvirtinimų arba kelių agentų darbo eigų |
| **Microsoft 365 Copilot: deklaratyvusis agentas** | Instrukcijas, žinias ir veiksmus | Copilot teikia savo orkestratorių ir modelius, nereikia papildomos variklio prieglobos | Norite išplėsti Copilot galimybes naudodami esamą orkestravimą ir Microsoft 365 valdymo priemones |
| **Microsoft 365 Copilot: individualaus variklio agentas** | Savo modelius ir orkestravimą | Jūs atsakote už variklį ir pasirūpinate jo priegloba už Microsoft 365 ribų | Reikia sudėtingų ar autonominių darbo eigų arba agentų tarpusavio bendradarbiavimo |

Šiame kurse naudojama **Microsoft Foundry**. Prieglobojamas agentas gali naudoti Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ar kitą karkasą; konteineris apibrėžia diegimo ribą,
o ne reikalavimą naudoti konkrečią orkestravimo biblioteką. Ilgai veikiančių prieglobojamų
agentų atsparumas tapo visuotinai prieinamas **2026 m. spalio 28 d.**. Tačiau dėl to ne kiekviena
taikomoji programa automatiškai tampa atspari: projekte numatykite atkūrimą ir pasikartojančių veiksmų tvarkymą.

Tiesioginis **Responses API iškvietimas** yra dar viena galimybė, kai jūsų taikomoji programa
pati apibrėžia agentą ir jai nereikia išsaugoto agento ištekliaus. Nepainiokite šio būdo su
versijuojamo užklausų agento ar prieglobojamos taikomosios programos diegimu. Foundry deklaratyviosios darbo eigos (peržiūros versija) buvo nutrauktos
nuo **2026 m. gruodžio 1 d.**; naujoms individualioms darbo eigoms naudokite kodu pagrįstą orkestravimą su Microsoft
Agent Framework prieglobojamame agente.

### Laikykite Microsoft Copilot harness vykdymo aplinkos pasirinkimu

Microsoft **Copilot harness** teikia Microsoft valdomą agento ciklą. Jis parenka tolesnius
žingsnius, iškviečia įrankius, taiko pakartotinai naudojamus įgūdžius, dirba su failais smėliadėžėje ir
paveda apibrėžtas užduotis integruotiems antriniams agentams. Tai nėra ketvirtas Foundry agento tipas.

Foundry aplinkoje ši sistema tapo **viešai prieinama kaip peržiūros versija 2026 m. spalio 28 d.**. Pasirinkite ją
**užklausų agentui** , kuriam reikia kelių etapų darbo su įrankiais, įgūdžiais, failais ar komandomis, bet nenorite, kad jūsų
komanda valdytų ciklą. Išteklius lieka užklausų agentu, iškviečiamu per konkrečiam agentui skirtą
Responses API galinį punktą. Jo galimybės apima failų sistemos, komandinio apvalkalo, žiniatinklio duomenų gavimo ir antrinių agentų
įrankius, įgūdžius, supakuotus į `SKILL.md` aplankus, ir suderinamus MCP įrankius. Kiekvienas pokalbis turi
atskirą izoliuotą darbo sritį.

> **Svarbu:** Foundry aplinkoje Microsoft Copilot harness **(peržiūros versiją)** galima pasirinkti tik
> kuriant agentą; pakeisti esamo agento vykdymo aplinką nepalaikoma. Šioje vykdymo aplinkoje taip pat
> negalima naudoti savo modelio. Microsoft nerekomenduoja peržiūros versijos gamybinėms apkrovoms.

Palyginkite abi vykdymo aplinkas [išsaugoto agento praktinėje užduotyje](../lesson-2-agent-development/saved-agents/README.md):
pirmiausia paprašykite numatytojo užklausų agento pateikti kontrolinį sąrašą, tada paprašykite harness jį išsaugoti ir perskaityti kito ėjimo metu.

Copilot Studio greta standartinės sistemos taip pat siūlo Microsoft Copilot harness.
Kūrimas natūraliąja kalba **(peržiūros versija)** pakeičia aiškiai apibrėžiamų temų kūrimą; įgūdžiai pakeičia
užklausų įrankius, o perėmimo funkcijos pakeičia temas, skirtas gyvavimo ciklo elgsenai valdyti. Sistemoje integruotas Code
Interpreter ir atmintis **(peržiūros versija)**, , už kuriuos pagal naudojimą atsiskaitoma **Copilot Credits**.
Studio atnaujinimas **(peržiūros versija)** gali sukurti naują harness agentą iš standartinio agento;
nemanykite, kad Foundry pasirinkimo apribojimai visose platformose taikomi vienodai.

### Atskirai apsvarstykite sprendimus dėl gamybinės aplinkos

Rinkitės Microsoft valdomą ciklą, kai palaikomos elgsenos pakanka. Rinkitės prieglobojamą agentą,
kai patys turite valdyti karkasą, orkestravimą, tarpinę programinę įrangą, priklausomybes ar proceso modelį.
Abiem atvejais prieš diegimą peržiūrėkite tapatybes, įrankių leidimus, patvirtinimo ribas, trasavimą ir
sąnaudas. Valdoma vykdymo aplinka nepanaikina atsakomybės už tai, ką daro jūsų įrankiai.

Microsoft 365 naudotojams skirti deklaratyvieji agentai paveldi Microsoft 365 saugos, atitikties ir
atsakingo DI valdymo priemones. Individualaus variklio agentai suteikia kontrolę, bet už variklio saugą
ir atitiktį atsakote jūs. Foundry agentus taip pat galima publikuoti į Microsoft
Teams ir Microsoft 365 Copilot: vieta, kurioje naudotojai naudojasi agentu, nenulemia, kas atsako už jo variklį.

> **Svarbu:** Norite, kad sprendimų ciklą valdytų Microsoft? Rinkitės deklaratyvųjį arba Foundry
> užklausų agentą; Copilot harness **(peržiūros versiją)** Foundry aplinkoje svarstykite tik sutikę su jos
> peržiūros sąlygomis. Reikia patiems valdyti ciklą? Rinkitės individualaus variklio arba Foundry prieglobojamą agentą.

### Kodėl šiame kurse naudojamas prieglobojamas agentas

Jūsų programuotojų įvedimo į darbą agentas apima **darbuotojų paieškos**, **užduočių rekomendavimo** ir
**programavimo asistento** funkcijas. Microsoft Agent Framework leidžia jums patiems valdyti jų nukreipimą,
užduočių perdavimą ir kelių agentų orkestravimą, nepriklausant nuo fiksuoto valdomo ciklo. **Todėl
4 pamokoje diegiamas prieglobojamas agentas.** Diegimas sąmoningai pradedamas nuo vieno įrankius naudojančio
agento, atliekančio darbuotojų paieškos, mokymosi ir programavimo užduotis, o ne nuo visos specialistų darbo eigos; 2–3 pamokose
mokoma perduoti užduotis, o 7 pamokoje pridedami tinklu sujungti lygiaverčiai agentai. Prieglobojamas agentas leidžia pereiti prie individualaus
orkestravimo, nereikalaujant patiems valdyti prieglobos infrastruktūros.

## Mūsų DI agento naudojimo atvejis

![Ką kursime?](../../../translated_images/lt/what-are-we-building.1ff3b9a752eb8570.webp)

Šiame kurse kursime DI agento programą, padedančią naujiems programuotojams įsilieti į mūsų DI agentų kūrimo komandą!

Prieš pradedant programavimo darbus, pirmasis sėkmingos DI agento programos kūrimo žingsnis – aiškiai apibrėžti scenarijus, kaip naudotojai dirbs su mūsų DI agentais.

Šioje programoje naudosime šiuos scenarijus:

**1 scenarijus**:  Naujas darbuotojas prisijungia prie mūsų organizacijos ir nori daugiau sužinoti apie savo komandą bei kaip susisiekti su jos nariais.

**2 scenarijus:** Naujas darbuotojas nori sužinoti, kokia būtų geriausia pirmoji užduotis, kurią jis galėtų pradėti vykdyti.

**3 scenarijus:** Naujas darbuotojas nori surinkti mokymosi išteklius ir kodo pavyzdžius, kurie padėtų pradėti vykdyti šią užduotį.

## Įrankių ir paslaugų nustatymas

Apibrėžus scenarijus, kitas žingsnis – susieti juos su įrankiais ir paslaugomis, kurių mūsų DI agentams reikės šioms užduotims atlikti.

Šis procesas priklauso konteksto inžinerijai, nes sieksime užtikrinti, kad mūsų DI agentai tinkamu laiku turėtų užduotims atlikti tinkamą kontekstą.

Panagrinėkime kiekvieną scenarijų ir tinkamai suprojektuokime agentus, išvardydami kiekvieno agento užduotį, įrankius ir norimus rezultatus.

![Agentų projektavimas](../../../translated_images/lt/agent-design.07edb7ae37f47803.webp)

### 1 scenarijus – darbuotojų paieškos agentas

**Užduotis** – Atsakyti į klausimus apie organizacijos darbuotojus, pavyzdžiui, apie jų prisijungimo datą, dabartinę komandą, buvimo vietą ir ankstesnes pareigas.

**Įrankiai** – Dabartinio darbuotojų sąrašo ir organizacinės struktūros duomenų saugykla

**Rezultatai** – Geba gauti informaciją iš duomenų saugyklos ir atsakyti į bendruosius klausimus apie organizaciją bei konkrečius klausimus apie darbuotojus.

### 2 scenarijus – užduočių rekomendavimo agentas

**Užduotis** – Atsižvelgiant į naujo darbuotojo programavimo patirtį, pasiūlyti 1–3 užduotis, kurias jis galėtų vykdyti.

**Įrankiai** – GitHub MCP Server atviroms užduotims gauti ir programuotojo profiliui sudaryti

**Rezultatai** – Susieti neseniai matomus programuotojo kodo pateikimus su atviromis užduotimis jo nurodytoje saugykloje. Jei turimos istorijos rekomendacijai pateikti nepakanka, paaiškinti, ko trūksta.

### 3 scenarijus – programavimo asistento agentas

**Užduotis** – Atsižvelgiant į užduočių rekomendavimo agento pasiūlytas atviras užduotis, ieškoti ir pateikti išteklius bei generuoti kodo fragmentus, kurie padėtų darbuotojui.

**Įrankiai** – Microsoft Learn MCP ištekliams rasti; programavimo modelis individualiems kodo fragmentams generuoti.

**Rezultatai** – Paprašius papildomos programavimo pagalbos, darbo eiga naudoja Microsoft Learn MCP
ištekliams rasti, tada perduoda užduotį programavimo agentui, kad šis sugeneruotų fragmentus su paaiškinimais.
Pateiktas programavimo pavyzdys generuoja kodą naudodamas modelį, tačiau jo nevykdo Code
Interpreter aplinkoje.

## Mūsų agentų programos architektūra

Apibrėžę kiekvieną agentą, sukurkime architektūros diagramą, kuri padės suprasti, kaip agentai, priklausomai nuo užduoties, dirbs kartu ir atskirai:

![Agentų architektūra](../../../translated_images/lt/agent-architecture.4fd5efa371e77a3c.webp)

2 pamokoje GitHub užduočių rekomendavimo agentas veikia atskirai. Jei norite pagalbos tiriant rekomenduotą užduotį ar ją įgyvendinant kodu, nukopijuokite ją į įvedimo į darbą eigą. Pati darbo eiga nukreipia užklausas darbuotojų, mokymosi ir programavimo specialistams.

## Tolesni žingsniai

Suprojektavę kiekvieną agentą ir visą agentų sistemą, pereikime prie kitos pamokos, kurioje kursime šiuos agentus!

## Ištekliai

- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service užklausų agentai](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness naudojimas su užklausų agentais (peržiūros versija)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Pranešimas apie Microsoft Copilot harness ir prieglobojamų agentų atsparumą](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harness naudojantys agentai Copilot Studio aplinkoje](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot deklaratyviųjų ir individualaus variklio agentų palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integracija su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry deklaratyviųjų darbo eigų nutraukimas ir perkėlimas](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Ilgai veikiančių prieglobojamų agentų atsparumas](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Toliau:** [2 pamoka – agentų kūrimas](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->