# Pamoka 1: DI agentų projektavimas

Šioje pamokoje suprojektuosite asistentą, skirtą kūrėjui, kuris pradeda pirmąją darbo savaitę. Pasirinksite agento tipą, nuspręsite, kas valdys nukreipimą tarp specialistų, ir susiesite kiekvieną įvedimo į darbą užduotį su jai reikalingais įrankiais bei duomenimis.

> **Prieš pradedant kursą.** Ši pirmoji pamoka yra teorinė — čia nereikia vykdyti jokio kodo.
> Nuo [Pamokos 2](../lesson-2-agent-development/README.md) ir toliau jums reikės: **Azure
> prenumeratos** su prieiga prie **Microsoft Foundry**, įdiegto **`gpt-5.1` modelio**
> (`gpt-5-codex` kodavimo užduotims), **Python 3.12+**, ir **Azure CLI**
> (`az login`). Visą [Ko jums reikia](../README.md#what-you-need) sąrašą ir nuorodas rasite kurso README faile
> .

## Kas yra DI agentai?

![Kas yra DI agentai?](../../../translated_images/lt/what-are-ai-agents.47a544a1d03481ab.webp)

Agentas naudoja modelį ir instrukcijas, kad nuspręstų, kaip atlikti užduotį. Pavyzdžiui, kai naujas darbuotojas klausia „Kas vadovauja mano komandai?“, darbuotojo agentas turėtų surasti atsakymą, o ne spėlioti.

- **Modelis ir instrukcijos:** Modelis interpretuoja užklausą, o instrukcijose paaiškinama jo paskirtis ir kada kreiptis į darbuotojų katalogą.
- **Įrankiai:** Įrankis leidžia agentui atlikti veiksmą už modelio ribų, pavyzdžiui, ieškoti faile arba per API gauti informaciją apie atviras problemas.
- **Pokalbio būsena:** Būsenoje išsaugomas kontekstas tarp pokalbio ėjimų. Norint ką nors prisiminti atskiruose pokalbiuose, reikia aiškiai suprojektuoti saugojimą ir gavimą; tai nevyksta automatiškai.

## Agentų tipo pasirinkimas

Prieš pasirinkdami įrankius, nuspręskite, kiek agento norite valdyti patys. Microsoft aprašo agentų
tipus kiekvienoje platformoje, todėl Foundry raginimo agentas ir Microsoft 365 deklaratyvusis agentas
nėra tapatūs pavadinimai. Pradėkite nuo šio gamybinės aplinkos klausimo: **kas valdo orkestravimą
ir vykdymo aplinką — Microsoft ar jūs?** Orkestravimas – tai logika, kuri parenka kitą modelio iškvietimą,
įrankį, specialistą arba patvirtinimo veiksmą. Valdomas prieglobos sprendimas nebūtinai reiškia, kad Microsoft valdo šią
logiką: prieglobos agentas vykdo jūsų kodą Foundry valdoma infrastruktūra.

### Pradėkite nuo platformos ir nuosavybės ribų

Naudokitės šia apžvalga, kad pasirinktumėte jūsų įvedimo į darbą scenarijui tinkamą valdymo lygį, o ne
automatiškai rinktumėtės lanksčiausią variantą.

| Platforma ir parinktis | Ką pateikiate | Kas valdo orkestravimą ir vykdymą? | Kada rinktis |
|---|---|---|---|
| **Foundry Agent Service: raginimo agentas** | Modelis, instrukcijos ir palaikomi įrankiai, išsaugoti kaip versijuojama konfigūracija | Foundry vykdo agentą ir koordinuoja jo modelį bei įrankius; jį iškviečiate per Responses API | Užduočiai pakanka instrukcijų ir palaikomų įrankių, nereikia pasirinktinio vykdymo aplinkos kodo |
| **Foundry Agent Service: balso raginimo agentas** | Balso agento konfigūracija | Foundry valdo orkestravimą; klientai jungiasi per Voice Live | Reikia realiuoju laiku vykstančio bendravimo balsu, bet nenorite talpinti balso orkestravimo |
| **Foundry Agent Service: prieglobos agentas** | Jūsų kodas ir sistema, supakuoti į konteinerį | Jūs valdote programos logiką; Foundry teikia galinį punktą, tapatybę, mastelio keitimą, sesijas ir stebimumą | Reikia pasirinktinio orkestravimo, tarpinės programinės įrangos, būsenos, šakojimosi, žmogaus patvirtinimų arba kelių agentų srautų |
| **Microsoft 365 Copilot: deklaratyvusis agentas** | Instrukcijos, žinios ir veiksmai | Copilot teikia savo orkestratorių ir modelius, nereikia papildomai talpinti vykdymo aplinkos | Norite išplėsti Copilot, naudodami esamą orkestravimą ir Microsoft 365 valdiklius |
| **Microsoft 365 Copilot: pasirinktinio mechanizmo agentas** | Jūsų modeliai ir orkestravimas | Jūs valdote mechanizmą ir pasirūpinate priegloba už Microsoft 365 ribų | Reikia sudėtingų arba autonominių darbo eigų ar agentų tarpusavio bendradarbiavimo |

Šiame kurse naudojamas **Microsoft Foundry**. Prieglobos agentas gali naudoti Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ar kitą sistemą; konteineris apibrėžia diegimo ribas,
o ne reikalavimą naudoti konkrečią orkestravimo biblioteką. Ilgai veikiančių prieglobos
agentų atsparumas gedimams tapo visuotinai prieinamas **2026 m. spalio 28 d.**. Tačiau ši prieinamumo būsena nereiškia, kad kiekviena
programa automatiškai tampa atspari gedimams: projektuodami numatykite atkūrimą ir pasikartojančių veiksmų apdorojimą.

Kitas variantas — tiesiogiai iškviesti **Responses API** — kai jūsų programa valdo apibrėžtį ir jai nereikia išsaugoto agento ištekliaus.
Nepainiokite šio šablono su versijuojamo raginimo agento arba prieglobos programos diegimu. Foundry deklaratyviosios darbo eigos
peržiūros versija (nebenaudojama) nuo
2026 m. gruodžio 1 d. **naujoms pasirinktinėms darbo eigoms naudokite kodu pagrįstą orkestravimą su Microsoft**; Agent Framework prieglobos agente.
Microsoft Copilot harness laikykite vykdymo aplinkos pasirinkimu

### Šis

Microsoft Copilot harness **teikia Microsoft valdomą agento ciklą. Jis parenka veiksmus** vykstant darbui, iškviečia įrankius, taiko pakartotinai naudojamus įgūdžius, dirba su failais smėliadėžėje ir
paveda ribotas užduotis įtaisytiesiems subagentams. Tai nėra ketvirtasis Foundry agento tipas.
Foundry aplinkoje šis harness pateko į

viešąją peržiūrą 2026 m. spalio 28 d. **Pasirinkite jį, jei reikia**. raginimo agento,
**kuris turi atlikti kelių žingsnių darbą su įrankiais, įgūdžiais, failais ar komandomis, tačiau nenorite, kad jūsų** komanda valdytų ciklą. Išteklius lieka raginimo agentu, iškviečiamu per jam skirtą
Responses API galinį punktą. Jo galimybės apima failų sistemos, apvalkalo, žiniatinklio gavimo ir subagentų
įrankius, įgūdžius, supakuotus į
aplankus, ir suderinamus MCP įrankius. Kiekvienas pokalbis turi atskirą `SKILL.md` smėliadėžėje veikiančią darbo sritį.
Svarbiausia

> **Foundry aplinkoje Microsoft Copilot harness pasirinkite:** peržiūros **(versiją tik tada, kai)** kuriate agentą; esamo agento perjungimas nepalaikomas. Savo modelio naudojimas šioje
> vykdymo aplinkoje nepalaikomas. Microsoft nerekomenduoja peržiūros versijos naudoti gamybinėms apkrovoms.
> Palyginkite abi vykdymo aplinkas

išsaugoto agento laboratorijoje [pirmiausia paprašykite numatytojo raginimo agento sudaryti kontrolinį sąrašą, tada paprašykite harness jį išsaugoti ir perskaityti kitame ėjime.](../lesson-2-agent-development/saved-agents/README.md):
Copilot Studio taip pat siūlo Microsoft Copilot harness šalia standartinio harness.

Natūralios kalbos kūrimo
peržiūros versija **(pakeičia aiškų temų kūrimą; įgūdžiai pakeičia)** raginimo įrankius, o kabliukai pakeičia temas, apibrėžiančias gyvavimo ciklo elgseną. Į ją įtrauktas įtaisytasis Code
Interpreter ir atminties
peržiūros versijos **(su pagal naudojimą apskaičiuojamu atsiskaitymu per)**, Copilot Credits **Studio naujinimo**.
peržiūros versija **(gali sukurti naują harness agentą iš standartinio agento; nemanykite, kad)** Foundry pasirinkimo apribojimai vienodai taikomi visose platformose.
Gamybinės aplinkos sprendimus vertinkite atskirai

### Rinkitės Microsoft valdomą ciklą, kai pakanka palaikomos elgsenos. Rinkitės prieglobos agentą,

kai turite patys valdyti sistemą, orkestravimą, tarpinę programinę įrangą, priklausomybes arba proceso modelį.
Bet kuriuo atveju prieš diegdami peržiūrėkite tapatybes, įrankių teises, patvirtinimo ribas, sekimą ir išlaidas.
Valdoma vykdymo aplinka neatleidžia nuo atsakomybės už įrankių veiksmus.
Microsoft 365 naudotojų deklaratyvieji agentai paveldi Microsoft 365 saugos, atitikties ir

atsakingo DI valdiklius. Pasirinktinio mechanizmo agentai suteikia jums valdymą, tačiau atsakomybė už jūsų mechanizmo saugą
ir atitiktį tenka jums. Foundry agentus taip pat galima publikuoti Microsoft
Teams ir Microsoft 365 Copilot aplinkose: vieta, kurioje naudotojai sąveikauja su agentu, nenulemia, kas valdo jo mechanizmą.
Svarbiausia

> **Norite, kad Microsoft valdytų sprendimų priėmimo ciklą? Rinkitės deklaratyvųjį agentą arba Foundry:** raginimo agentą; apsvarstykite Copilot harness
> peržiūros versiją **(Foundry aplinkoje tik sutikę su jos)** peržiūros sąlygomis. Norite patys valdyti šį ciklą? Rinkitės pasirinktinio mechanizmo agentą arba Foundry prieglobos agentą.
> Kodėl šiame kurse naudojamas prieglobos agentas

### Jūsų kūrėjų įvedimo į darbą agentas apima

darbuotojų paieškos, **užduočių rekomendavimo**, **ir** kodo asistento
**funkcijas. Microsoft Agent Framework leidžia jums valdyti jų nukreipimą,** perdavimą ir kelių agentų orkestravimą, o ne pasikliauti nekintamu valdomu ciklu.
Todėl **4 pamokoje diegiamas prieglobos agentas.
Šis diegimas sąmoningai pradedamas vienu įrankius naudojančiu.** agentu, apimančiu darbuotojų paiešką, mokymąsi ir kodavimą, o ne visa specialistų darbo eiga; 2–3 pamokose
mokoma perduoti užduotis, o 7 pamokoje pridedami tinkle sujungti agentai. Prieglobos agentas suteikia galimybę vėliau pereiti prie pasirinktinio
orkestravimo, nereikalaujant pačiam valdyti prieglobos infrastruktūros.
Mūsų DI agento panaudojimo atvejis

## Ką kuriame?

![Šiame kurse kursime DI agento programą, padedančią naujiems kūrėjams prisijungti prie mūsų DI agentų kūrimo komandos.](../../../translated_images/lt/what-are-we-building.1ff3b9a752eb8570.webp)

Prieš pradedant kurti, pirmasis žingsnis siekiant sėkmingos DI agento programos – aiškiai apibrėžti scenarijus, kaip tikimės, kad naudotojai dirbs su mūsų DI agentais.!

Šioje programoje nagrinėsime tokius scenarijus:

1 scenarijus

**Naujas darbuotojas prisijungia prie mūsų organizacijos ir nori daugiau sužinoti apie komandą, prie kurios prisijungė, bei kaip su ja susisiekti.**:  2 scenarijus

**Naujas darbuotojas nori sužinoti, kokią pirmąją užduotį jam būtų geriausia pradėti vykdyti.:** 3 scenarijus

**Naujas darbuotojas nori rasti mokymosi išteklių ir kodo pavyzdžių, kurie padėtų jam pradėti atlikti šią užduotį.:** Įrankių ir paslaugų nustatymas

## Dabar, kai apibrėžėme šiuos scenarijus, kitas žingsnis – susieti juos su įrankiais ir paslaugomis, kurių mūsų DI agentams reikės šioms užduotims atlikti.

Šis procesas priskiriamas konteksto inžinerijai, nes daugiausia dėmesio skirsime tam, kad mūsų DI agentai reikiamu metu turėtų tinkamą kontekstą užduotims atlikti.

Aptarkime kiekvieną scenarijų atskirai ir tinkamai suprojektuokime agentus: išvardykime kiekvieno agento užduotis, įrankius ir numatomus rezultatus.

Agentų projektavimas

![1 scenarijus – darbuotojų paieškos agentas](../../../translated_images/lt/agent-design.07edb7ae37f47803.webp)

### Užduotis

**- Atsakyti į klausimus apie organizacijos darbuotojus, pavyzdžiui, kada jie pradėjo dirbti, kokiai komandai šiuo metu priklauso, kur dirba ir kokias pareigas eina.** Įrankiai

**- Dabartinių darbuotojų sąrašo ir organizacijos schemos duomenų saugykla** Rezultatai

**- Galimybė gauti informaciją iš duomenų saugyklos ir atsakyti į bendruosius organizacijos klausimus bei konkrečius klausimus apie darbuotojus.** 2 scenarijus – užduočių rekomendavimo agentas

### Užduotis

**- Atsižvelgiant į naujo darbuotojo kūrėjo patirtį, pasiūlyti 1–3 problemas, kurias jis galėtų spręsti.** Įrankiai

**- GitHub MCP Server atviroms problemoms gauti ir kūrėjo profiliui sudaryti** Rezultatai

**- Susieti naujausius viešai matomus kūrėjo pakeitimus su atviromis problemomis jo nurodytoje saugykloje. Jei istorija per trumpa rekomendacijai pateikti, paaiškinti, kokios informacijos trūksta.** 3 scenarijus – kodo asistento agentas

### Užduotis

**- Remiantis „Užduočių rekomendavimo“ agento pasiūlytomis atviromis problemomis, atlikti tyrimą, pateikti išteklių ir sukurti kodo fragmentų, padėsiančių darbuotojui.** Įrankiai

**- Microsoft Learn MCP ištekliams rasti; kodavimo modelis pasirinktiniams kodo fragmentams generuoti.** Rezultatai

**- Jei paprašote papildomos pagalbos koduojant, darbo eiga naudoja Microsoft Learn MCP, kad** surastų išteklių, o tada perduoda užduotį kodavimo agentui, kuris sugeneruoja fragmentus ir jų paaiškinimus.
Pateiktas kodavimo pavyzdys generuoja kodą naudodamas modelį; jis to kodo nevykdo Code
Interpreter aplinkoje.
Mūsų agentų programos architektūra

## Dabar, kai apibrėžėme kiekvieną agentą, sukurkime architektūros diagramą, kuri padės suprasti, kaip agentai dirbs kartu arba atskirai, priklausomai nuo užduoties:

Agentų architektūra

![2 pamokoje GitHub užduočių rekomendavimo agentas veikia atskirai. Jei norite pagalbos tiriant ar sprendžiant rekomenduotą problemą, nukopijuokite ją į įvedimo į darbą darbo eigą. Pati darbo eiga nukreipia užklausas darbuotojų, mokymosi ir kodavimo specialistams.](../../../translated_images/lt/agent-architecture.4fd5efa371e77a3c.webp)

Tolesni žingsniai

## Dabar, kai suprojektavome kiekvieną agentą ir agentinę sistemą, pereikime prie kitos pamokos, kurioje kursime šiuos agentus.

Ištekliai!

## Foundry Agent Service apžvalga

- [Raginimo agentai Foundry Agent Service aplinkoje](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Microsoft Copilot harness naudojimas su raginimo agentais](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [peržiūros versija (Microsoft Copilot harness anonsas ir prieglobos agentų atsparumas gedimams)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness pagrįsti agentai Copilot Studio aplinkoje](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft 365 Copilot deklaratyviųjų ir pasirinktinio mechanizmo agentų palyginimas](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Foundry deklaratyviųjų darbo eigų nebenaudojimas ir perkėlimas](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ilgai veikiančių prieglobos agentų atsparumas gedimams](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Kita](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Pamoka 2 — Agentų kūrimas:** [Pamoka 2 — Agentų kūrimas](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->