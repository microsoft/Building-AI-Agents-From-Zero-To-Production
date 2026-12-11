# 1&#46; õppetund&#58; tehisintellektiagendi disain

Selles õppetunnis kavandad assistendi arendaja esimeseks töönädalaks&#46; Valid agendi tüübi, otsustad, kes vastutab spetsialistide vahelise suunamise eest, ning seostad iga sisseelamisülesande selle jaoks vajalike tööriistade ja andmetega&#46;

> **Enne kursuse alustamist.** See esimene õppetund on kontseptuaalne — käivitatavat koodi pole&#46;
> Alates [2&#46; õppetunnist](../lesson-2-agent-development/README.md) vajad&#58; **Azure
> tellimust, millel on juurdepääs teenusele** ja **Microsoft Foundryle**, juurutatud **`gpt-5.1` mudelit**
> (`gpt-5-codex` kodeerimisülesannete jaoks), **Python 3.12+**, ning **Azure CLI&#45;d**
> (`az login`)&#46; Täieliku [Vajalikud vahendid](../README.md#what-you-need) loendi ja linkide leiad kursuse README&#45;failist&#46;
> loendi ja lingid&#46;

## Mis on tehisintellektiagendid?

![Mis on tehisintellektiagendid?](../../../translated_images/et/what-are-ai-agents.47a544a1d03481ab.webp)

Agent kasutab mudelit ja juhiseid, et otsustada, kuidas ülesannet täita&#46; Näiteks kui uus töötaja küsib „Kes minu meeskonda juhib?“, peaks töötajaagent vastuse üles otsima, mitte seda ära arvama&#46;

- **Mudel ja juhised:** Mudel tõlgendab päringut; juhised selgitavad selle ülesannet ja seda, millal kataloogist teavet otsida&#46;
- **Tööriistad:** Tööriist võimaldab agendil teha midagi mudelist väljaspool, näiteks otsida failist või küsida API&#45;lt avatud probleemide kohta&#46;
- **Vestluse olek:** Olek säilitab voorude vahel konteksti&#46; Midagi eri vestluste vahel meeles pidada eeldab selgesõnalist salvestamise ja pärimise lahendust; see ei toimu automaatselt&#46;

## Agendi tüübi valimine

Enne tööriistade valimist otsusta, kui suure osa agendist pead ise haldama&#46; Microsoft kirjeldab agentide
tüüpe igal platvormil eraldi, seega Foundry viipagent ja Microsoft 365 deklaratiivne agent
ei ole omavahel asendatavad nimetused&#46; Alusta selle tootmiskeskkonna küsimusega&#58; **kes vastutab orkestreerimise
ja käitusaja eest — Microsoft või sina?** Orkestreerimine on loogika, mis valib järgmise mudelikutse,
tööriista, spetsialisti või kinnitustoimingu&#46; Hallatud majutus ei tähenda tingimata, et Microsoft omab seda
loogikat&#58; majutatud agent käitab sinu koodi Foundry hallatavas taristus&#46;

### Alusta platvormist ja vastutuse piirist

Kasuta seda ülevaadet, et sobitada juhtimise ulatus oma sisseelamisstsenaariumiga, selle asemel et
valida vaikimisi kõige paindlikum variant&#46;

| Platvorm ja valik | Mida sina pakud | Kes vastutab orkestreerimise ja käitamise eest? | Vali see, kui |
|---|---|---|---|
| **Foundry Agent Service&#58; viipagent** | Mudel, juhised ja toetatud tööriistad, mis on salvestatud versioonitud konfiguratsioonina | Foundry käitab agenti ning koordineerib selle mudelit ja tööriistu; sina kutsud selle välja Responses API kaudu | Ülesande jaoks piisavad juhistest ja toetatud tööriistadest ning kohandatud käituskoodi pole vaja |
| **Foundry Agent Service&#58; häälepõhine viipagent** | Hääleagendi konfiguratsioon | Foundry haldab orkestreerimist; kliendid ühenduvad Voice Live&#39;i kaudu | Vajad reaalajas kõnesuhtlust ilma hääleorkestreerimist majutamata |
| **Foundry Agent Service&#58; majutatud agent** | Sinu kood ja raamistik, mis on pakendatud konteinerina | Sina vastutad rakenduse loogika eest; Foundry pakub lõpp&#45;punkti, identiteedi, skaleerimise, seansid ja jälgitavuse | Vajad kohandatud orkestreerimist, vahevara, olekut, hargnemist, inimeste kinnitusi või mitme agendi töövooge |
| **Microsoft 365 Copilot&#58; deklaratiivne agent** | Juhised, teadmised ja toimingud | Copilot pakub oma orkestreerijat ja mudeleid, ilma et oleks vaja majutada lisamootorit | Soovid Copiloti täiendada selle olemasoleva orkestreerimise ja Microsoft 365 juhtelementide piires |
| **Microsoft 365 Copilot&#58; kohandatud mootoriga agent** | Sinu mudelid ja orkestreerimine | Sina vastutad mootori eest ja korraldad majutuse väljaspool Microsoft 365&#45;t | Vajad keerukaid või autonoomseid töövooge või agentidevahelist koostööd |

See kursus kasutab **Microsoft Foundryt**. Majutatud agent võib kasutada Microsoft Agent Frameworki,
LangGraphi, OpenAI Agents SDK&#45;d või mõnd muud raamistikku; konteiner määrab juurutuspiiri,
mitte ei kohusta kasutama üht kindlat orkestreerimisteeki&#46; Majutatud agentide pikaajalise töökindluse
üldine kättesaadavus algas **28&#46; oktoobril 2026**. See kättesaadavus ei muuda iga
rakendust automaatselt töökindlaks&#58; kavanda taastumine ja korduvate toimingute käsitlemine&#46;

Otse **Responses API kutsumine** on veel üks võimalus, kui sinu rakendus haldab agendi
määratlust ega vaja salvestatud agendiressurssi&#46; Ära aja seda lähenemist segamini
versioonitud viipagendi või majutatud rakenduse juurutamisega&#46; Foundry deklaratiivsed töövood (eelversioonis) kõrvaldatakse kasutuselt
alates **1&#46; detsembrist 2026**; uute kohandatud töövoogude jaoks kasuta koodipõhist orkestreerimist koos Microsofti
Agent Frameworkiga majutatud agendis&#46;

### Käsitle Microsoft Copiloti raamistikku käitusaja valikuna

Microsofti **Copiloti raamistik** pakub Microsofti hallatavat agenditsüklit&#46; See valib töö edenedes samme,
kutsub tööriistu, rakendab korduskasutatavaid oskusi, töötab liivakastis failidega ning
delegeerib piiritletud töö sisseehitatud alamagentidele&#46; See pole neljas Foundry agendi tüüp&#46;

Foundrys jõudis raamistik **avalikku eelversiooni 28&#46; oktoobril 2026**. Vali see
**viipagendi** jaoks, mis vajab mitmeastmelist tööriistade, oskuste, failide või käskudega töötamist, ilma et sinu
meeskond peaks tsüklit haldama&#46; Ressursiks jääb viipagent, millele pääseb ligi selle agendipõhise
Responses API lõpp&#45;punkti kaudu&#46; Selle võimaluste hulka kuuluvad failisüsteemi&#45;, shelli&#45;, veebiotsingu&#45; ja alamagendi
tööriistad, kaustadesse pakendatud oskused `SKILL.md` ning ühilduvad MCP&#45;tööriistad&#46; Igal vestlusel on
eraldi liivakastiga tööruum&#46;

> **Oluline:** Vali Foundrys Microsoft Copiloti raamistik **(eelversioon)** ainult
> agendi loomisel; olemasoleva agendi vahetamine pole toetatud&#46; Oma mudeli kasutamine pole
> selle käitusajaga toetatud&#46; Microsoft ei soovita eelversiooni tootmiskoormuste jaoks&#46;

Võrdle kahte käituskeskkonda [salvestatud agentide laboris](../lesson-2-agent-development/saved-agents/README.md):
küsi esmalt vaikeviipagendilt kontrollnimekirja, seejärel palu raamistikul see salvestada ja järgmisel voorul lugeda&#46;

Copilot Studio pakub Microsoft Copiloti raamistikku lisaks oma standardsele raamistikule&#46;
Loomulikus keeles koostamine **(eelversioonis)** asendab teemade selgesõnalise koostamise; oskused asendavad
viibapõhised tööriistad ning hook&#39;id asendavad teemad elutsükli käitumise jaoks&#46; See sisaldab natiivset Code
Interpreterit ja mälu **(eelversioonis)**, kasutuspõhise arveldusega **Copilot Creditsis**.
Studio versiooniuuendus **(eelversioon)** võimaldab luua tavalisest agendist uue raamistikuga agendi; ära
eelda, et Foundry valikupiirangud kehtivad platvormidel ühtmoodi&#46;

### Hoia tootmiskeskkonna otsused eraldi

Vali Microsofti hallatav tsükkel, kui toetatud käitumisest piisab&#46; Vali majutatud agent,
kui pead ise haldama raamistikku, orkestreerimist, vahevara, sõltuvusi või protsessimudelit&#46;
Mõlemal juhul vaata enne
juurutamist üle identiteedid, tööriistade õigused, kinnituste piirid, jälgimine ja kulud&#46; Hallatud käituskeskkond ei vabasta vastutusest selle eest, mida su tööriistad teevad&#46;

Microsoft 365 kasutajate puhul pärivad deklaratiivsed agendid Microsoft 365 turbe&#45;, vastavus&#45; ja
vastutustundliku tehisintellekti juhtmeetmed&#46; Kohandatud mootoriga agendid annavad sulle juhtimise, kuid mootori turbe&#45;
ja vastavuskohustus jääb sinu kanda&#46; Foundry agente saab avaldada ka Microsoft
Teamsi ja Microsoft 365 Copiloti jaoks&#58; koht, kus kasutajad agendiga suhtlevad, ei määra, kes selle mootorit haldab&#46;

> **Oluline:** Kas soovid, et Microsoft käitaks otsustustsüklit? Vali deklaratiivne agent või Foundry
> viipagent; kaalu Copiloti raamistikku **(eelversioonis)** Foundrys alles pärast selle
> eelversiooni tingimustega nõustumist&#46; Kas pead tsüklit ise haldama? Vali kohandatud mootoriga agent või Foundry majutatud agent&#46;

### Miks see kursus kasutab majutatud agenti

Sinu arendaja sisseelamisagent hõlmab **töötajate otsingu**, **ülesannete soovitamise** ja
**koodiassistendi** kohustusi&#46; Microsoft Agent Framework võimaldab sul ise hallata nende suunamist,
üleandmisi ja mitme agendi orkestreerimist, selle asemel et sõltuda fikseeritud hallatud tsüklist&#46; **Seetõttu
juurutatakse 4&#46; õppetunnis majutatud agent.** Juurutamine algab teadlikult ühest tööriistu kasutavast
agendist, kes tegeleb töötajate otsingu, õppimise ja kodeerimisega, mitte kogu spetsialistide töövooga; 2&#46;–3&#46; õppetunnis
õpitakse üleandmisi ning 7&#46; õppetunnis lisatakse võrgustunud partneragendid&#46; Majutatud agent jätab alles võimaluse liikuda kohandatud
orkestreerimise juurde, ilma et peaksid majutustaristut ise haldama&#46;

## Meie tehisintellektiagendi kasutusjuht

![Mida me loome?](../../../translated_images/et/what-are-we-building.1ff3b9a752eb8570.webp)

Sellel kursusel loome tehisintellektiagendi rakenduse, mis aitab uutel arendajatel meie tehisintellektiagentide arendusmeeskonnaga liituda&#46;!

Enne arendustöö alustamist on eduka tehisintellektiagendi rakenduse loomise esimene samm määratleda selged stsenaariumid, mis kirjeldavad, kuidas kasutajad meie tehisintellektiagentidega töötavad&#46;

Selle rakenduse puhul käsitleme järgmisi stsenaariume&#58;

**Stsenaarium 1**:  Meie organisatsiooniga liitub uus töötaja, kes soovib rohkem teada saada meeskonnast, millega ta liitus, ja sellest, kuidas meeskonnaga ühendust võtta&#46;

**Stsenaarium 2:** Uus töötaja soovib teada, millise ülesandega oleks tal kõige parem alustada&#46;

**Stsenaarium 3:** Uus töötaja soovib koguda õppematerjale ja koodinäiteid, mis aitaksid tal selle ülesandega alustada&#46;

## Tööriistade ja teenuste tuvastamine

Nüüd, kui stsenaariumid on paika pandud, tuleb järgmisena seostada need tööriistade ja teenustega, mida meie tehisintellektiagendid ülesannete täitmiseks vajavad&#46;

See kuulub konteksti kujundamise valdkonda, sest keskendume sellele, et meie tehisintellektiagentidel oleks ülesannete täitmiseks õigel ajal õige kontekst&#46;

Vaatame stsenaariumid ükshaaval läbi ning rakendame head agendikujundust, loetledes iga agendi ülesande, tööriistad ja soovitud tulemused&#46;

![Agendi disain](../../../translated_images/et/agent-design.07edb7ae37f47803.webp)

### Stsenaarium 1 – töötajate otsinguagent

**Ülesanne** &#45;   Vastata organisatsiooni töötajaid puudutavatele küsimustele, näiteks tööle asumise kuupäeva, praeguse meeskonna, asukoha ja viimase ametikoha kohta&#46;

**Tööriistad** &#45; Praeguste töötajate loendi ja organisatsiooniskeemi andmehoidla

**Tulemused** &#45; Suudab andmehoidlast teavet hankida, et vastata üldistele organisatsiooni puudutavatele ja konkreetseid töötajaid käsitlevatele küsimustele&#46;

### Stsenaarium 2 – ülesannete soovitamise agent

**Ülesanne** &#45; Paku uue töötaja arendajakogemuse põhjal välja 1–3 probleemi, millega ta saaks tegeleda&#46;

**Tööriistad** &#45; GitHub MCP Server avatud probleemide hankimiseks ja arendajaprofiili koostamiseks

**Tulemused** &#45; Sobita arendaja hiljutised nähtavad sissekanded tema nimetatud hoidla avatud probleemidega&#46; Kui saadaval olev ajalugu on soovituse tegemiseks liiga lühike, selgita, millest puudu jääb&#46;

### Stsenaarium 3 – koodiabiagent

**Ülesanne** &#45; Uuri ülesande soovitamise agendi soovitatud avatud probleeme, paku materjale ja loo koodilõike, mis aitavad töötajat&#46;

**Tööriistad** &#45; Microsoft Learn MCP materjalide leidmiseks; kodeerimismudel kohandatud koodilõikude loomiseks&#46;

**Tulemused** &#45; Kui küsid täiendavat abi kodeerimisel, kasutab töövoog Microsoft Learn MCP&#45;d
materjalide leidmiseks ning annab seejärel ülesande koodiagendile, kes loob selgitustega koodilõigud&#46;
Kaasasolev kodeerimisnäide loob mudeliga koodi; see ei käivita seda koodi Code
Interpreteris&#46;

## Agendirakenduse arhitektuur

Nüüd, kui oleme kõik agendid määratlenud, koostame arhitektuuriskeemi, mis aitab mõista, kuidas iga agent tööülesandest olenevalt koos või eraldi töötab&#58;

![Agendi arhitektuur](../../../translated_images/et/agent-architecture.4fd5efa371e77a3c.webp)

2&#46; õppetunnis töötab GitHubi ülesannete soovitaja eraldi&#46; Kopeeri soovitatud probleem sisseelamise töövoogu, kui soovid abi selle uurimisel või lahendamisel&#46; Töövoog ise suunab päringud töötaja&#45;, õppe&#45; ja koodiabi spetsialistide vahel&#46;

## Järgmised sammud

Nüüd, kui oleme iga agendi ja agendisüsteemi kavandanud, liigume edasi järgmise õppetunni juurde, kus arendame iga agendi&#46;!

## Materjalid

- [Foundry Agent Service&#39;i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Viipagendid Foundry Agent Service&#39;is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti raamistiku kasutamine viipagentidega (eelversioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti raamistiku teadaanne ja majutatud agentide töökindlus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti raamistikul põhinevad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service&#39;iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry deklaratiivsete töövoogude kasutuselt kõrvaldamine ja üleviimine](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Pikaajaliste majutatud agentide töökindlus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Järgmine:** [2&#46; õppetund — agentide arendamine](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->