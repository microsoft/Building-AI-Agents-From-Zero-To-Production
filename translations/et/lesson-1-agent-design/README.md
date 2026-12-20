# 1&#46; õppetund&#58; tehisintellekti agendi kujundamine

Selles õppetunnis kujundad assistendi arendaja esimeseks töönädalaks&#46; Valid agendi tüübi, otsustad, kes vastutab spetsialistide vahel suunamise eest, ning sobitad iga sisseelamisülesande vajalike tööriistade ja andmetega&#46;

> **Enne kursuse alustamist.** See esimene õppetund on teoreetiline — siin pole käivitatavat koodi&#46;
> Alates [2&#46; õppetunnist](../lesson-2-agent-development/README.md) vajad **Azure’i
> tellimust** ja juurdepääsu teenusele **Microsoft Foundry**, juurutatud **`gpt-5.1` mudelit**
> (`gpt-5-codex` kodeerimisülesannete jaoks), **Python 3.12+**, ning **Azure CLI&#45;d**
> (`az login`)&#46; Täieliku [vajalike asjade loendi](../README.md#what-you-need) leiad kursuse README&#45;failist, kus on ka
> lingid&#46;

## Mis on tehisintellekti agendid?

![Mis on tehisintellekti agendid?](../../../translated_images/et/what-are-ai-agents.47a544a1d03481ab.webp)

Agent kasutab mudelit ja juhiseid, et otsustada, kuidas ülesannet täita&#46; Näiteks kui uus töötaja küsib „Kes juhib minu meeskonda?“, peaks töötajaagent vastuse järele vaatama, mitte seda ära arvama&#46;

- **Mudel ja juhised:** Mudel tõlgendab päringut; juhised selgitavad selle ülesannet ja seda, millal kataloogist teavet otsida&#46;
- **Tööriistad:** Tööriist võimaldab agendil teha midagi väljaspool mudelit, näiteks otsida failist või küsida API&#45;lt avatud probleemide kohta&#46;
- **Vestluse olek:** Olek säilitab vestluskäikude vahel konteksti&#46; Millegi meeldejätmine eri vestluste vahel eeldab selgesõnalist salvestamise ja otsimise lahendust; see ei toimu automaatselt&#46;

## Agendi tüübi valimine

Enne tööriistade valimist otsusta, kui suure osa agendist pead ise haldama&#46; Microsoft kirjeldab iga platvormi piires agendi
tüüpe, seega pole Foundry prompt agent ja Microsoft 365 deklaratiivne agent
omavahel asendatavad nimetused&#46; Alusta järgmise tootmiskeskkonda puudutava küsimusega&#58; **kes vastutab orkestreerimise
ja käituskeskkonna eest — Microsoft või sina?** Orkestreerimine on loogika, mis valib järgmise mudelikutse,
tööriista, spetsialisti või kinnitusetapi&#46; Hallatud majutus ei tähenda tingimata, et Microsoft vastutab selle
loogika eest&#58; majutatud agent käitab sinu koodi Foundry hallatavas taristus&#46;

### Alusta platvormist ja vastutuse piiridest

Kasuta seda ülevaadet, et sobitada juhtimise ulatus oma sisseelamisstsenaariumiga, selle asemel et
valida vaikimisi kõige paindlikum variant&#46;

| Platvorm ja valik | Mida sina pakud | Kes vastutab orkestreerimise ja käitamise eest? | Vali see siis, kui |
|---|---|---|---|
| **Foundry Agent Service: prompt agent** | Versioonitud konfiguratsioonina salvestatud mudel, juhised ja toetatud tööriistad | Foundry käitab agenti ning koordineerib selle mudelit ja tööriistu; sina kutsud seda välja Responses API kaudu | Ülesande jaoks piisavad juhistest ja toetatud tööriistadest ning kohandatud käituskeskkonna koodi pole vaja |
| **Foundry Agent Service&#58; häälepõhine prompt agent** | Hääleagendi konfiguratsioon | Foundry haldab orkestreerimist; kliendid ühenduvad Voice Live’i kaudu | Vajad reaalajas kõnepõhist suhtlust, kuid ei soovi ise hääleorkestreerimist majutada |
| **Foundry Agent Service: hosted agent** | Sinu kood ja raamistik, mis on pakendatud konteinerisse | Sina vastutad rakenduse loogika eest; Foundry pakub lõpp&#45;punkti, identiteedi, skaleerimise, seansid ja jälgitavuse | Vajad kohandatud orkestreerimist, vahevara, olekut, harunemist, inimeste kinnitusi või mitme agendi töövooge |
| **Microsoft 365 Copilot: declarative agent** | Juhised, teadmised ja toimingud | Copilot pakub orkestreerija ja mudelid ilma täiendava käitusmootori majutamiseta | Soovid Copiloti laiendada selle olemasoleva orkestreerimise ja Microsoft 365 juhtimisvõimaluste piires |
| **Microsoft 365 Copilot: custom engine agent** | Sinu mudelid ja orkestreerimine | Sina vastutad mootori eest ning korraldad majutamise väljaspool Microsoft 365&#45;t | Vajad keerukaid või autonoomseid töövooge või agentidevahelist koostööd |

See kursus kasutab **Microsoft Foundryt&#46;**. Majutatud agent võib kasutada Microsoft Agent Frameworki,
LangGraphi, OpenAI Agents SDK&#45;d või muud raamistikku; konteiner määrab juurutuspiiri,
mitte kohustust kasutada kindlat orkestreerimisteeki&#46; Majutatud agentide pikaajaliste tööde töökindlus muutus üldiselt kättesaadavaks
kuupäeval **28&#46; oktoobril 2026&#46;**. See ei tähenda, et iga
rakendus oleks automaatselt töökindel&#58; kavanda ka taastumine ja korduvate toimingute käsitlemine&#46;

Otse **Responses API kutsumine** on samuti võimalus, kui rakenduse määratleb
sinu rakendus ja see ei vaja salvestatud agendiressurssi&#46; Ära aja seda mustrit segamini
versioonitud prompt agendi või majutatud rakenduse juurutamisega&#46; Foundry deklaratiivsed töövood (eelvaates) suleti
alates **1&#46; detsembrist 2026&#46;**; uute kohandatud töövoogude jaoks kasuta koodipõhist orkestreerimist Microsofti
Agent Frameworkiga majutatud agendis&#46;

### Käsitle Microsoft Copiloti harnessit käituskeskkonna valikuna

Microsofti **Copiloti harness** pakub Microsofti hallatavat agenditsüklit&#46; See valib töö käigus etappe,
kutsub tööriistu, rakendab korduskasutatavaid oskusi, töötab failidega liivakastis ja
delegeerib piiritletud ülesandeid sisseehitatud alamagentidele&#46; See pole Foundry neljas agenditüüp&#46;

Foundrys jõudis harness **avalikku eelvaatesse 28&#46; oktoobril 2026&#46;**. Vali see
**prompt agendi** jaoks, mis vajab mitmeastmelist tööd tööriistade, oskuste, failide või käskudega, ilma et sinu
meeskond peaks tsüklit haldama&#46; Ressursiks jääb prompt agent, mida kutsutakse välja selle agendipõhise
Responses API lõpp&#45;punkti kaudu&#46; Selle võimaluste hulka kuuluvad failisüsteemi, shelli, veebiandmete toomise ja alamagentide
tööriistad, kaustadesse pakendatud oskused `SKILL.md` ning ühilduvad MCP&#45;tööriistad&#46; Igal vestlusel on
eraldi liivakastiga tööruum&#46;

> **Oluline:** Vali Foundrys Microsoft Copiloti harness **(eelvaade)** ainult
> agendi loomisel; olemasoleva agendi vahetamine pole toetatud&#46; Oma mudeli kasutamine pole
> selles käituskeskkonnas toetatud&#46; Microsoft ei soovita eelvaadet tootmistöökoormuste jaoks&#46;

Võrdle kahte käituskeskkonda [salvestatud agentide laboris&#58;](../lesson-2-agent-development/saved-agents/README.md):
küsi esmalt vaikeväärtustega prompt agendilt kontrollnimekirja, seejärel palu harnessil see salvestada ja järgmisel korral ette lugeda&#46;

Copilot Studio pakub Microsoft Copiloti harnessit ka oma standardse harnessi kõrval&#46;
Loomulikus keeles kirjutamine **(eelvaates)** asendab teemade selgesõnalise loomise; oskused asendavad
prompt&#45;tööriistu ja hook’id asendavad elutsükli käitumise teemad&#46; See sisaldab algupärast Code
Interpreterit ja mälu **(eelvaates)**, kasutuspõhise arveldusega **Copilot Creditsis&#46;**.
Studio versiooniuuendus **(eelvaates)** saab luua standardagendist uue harness&#45;agendi; ära
eelda, et Foundry valikupiirangud kehtivad platvormidel ühtemoodi&#46;

### Hoia tootmiskeskkonna otsused lahus

Vali Microsofti hallatav tsükkel, kui toetatud käitumisest piisab&#46; Vali majutatud agent,
kui pead ise vastutama raamistiku, orkestreerimise, vahevara, sõltuvuste või protsessimudeli eest&#46;
Mõlemal juhul vaata enne juurutamist üle identiteedid, tööriistade õigused, kinnituste piirid, jälitus ja kulud&#46;
Hallatud käituskeskkond ei vabasta sind vastutusest oma tööriistade tegevuse eest&#46;

Microsoft 365 kasutajate jaoks pärivad deklaratiivsed agendid Microsoft 365 turbe&#45;, vastavus&#45; ja
vastutustundliku tehisintellekti juhtimise kontrollid&#46; Kohandatud mootoriga agendid annavad sulle juhtimise, kuid sinu mootori turbe&#45;
ja vastavuskohustused jäävad sinu kanda&#46; Foundry agente saab avaldada ka Microsoft
Teamsi ja Microsoft 365 Copiloti jaoks&#58; koht, kus kasutajad agendiga kokku puutuvad, ei määra, kes vastutab selle mootori eest&#46;

> **Oluline:** Soovid, et Microsoft käitaks otsustustsüklit? Vali deklaratiivne agent või Foundry
> prompt agent; kaalu Copiloti harnessi **(eelvaadet)** Foundrys alles pärast selle
> eelvaate tingimustega nõustumist&#46; Soovid tsükli eest ise vastutada? Vali kohandatud mootoriga agent või Foundry hosted agent&#46;

### Miks see kursus kasutab majutatud agenti

Sinu arendajate sisseelamisagent hõlmab **töötajate otsingu,**, **ülesannete soovitamise** ja
**koodiabi** kohustusi&#46; Microsoft Agent Framework võimaldab sul ise nende suunamise,
üleandmiste ja mitme agendi orkestreerimise eest vastutada, selle asemel et sõltuda fikseeritud hallatavast tsüklist&#46; **Seetõttu
juurutatakse 4&#46; õppetunnis majutatud agent&#46;.** Juurutus alustab teadlikult ühe tööriistu kasutava agendiga, mis tegeleb töötajate otsingu, õppimise ja kodeerimisega, mitte kogu spetsialistide töövooga; 2&#46;–3&#46; õppetunnis
õpid üleandmisi ning 7&#46; õppetunnis lisanduvad võrgus suhtlevad kaaslased&#46; Majutatud agent võimaldab liikuda kohandatud
orkestreerimiseni
ilma, et peaksid ise majutustaristut haldama&#46;

## Meie tehisintellekti agendi kasutusjuht

![Mida me ehitame?](../../../translated_images/et/what-are-we-building.1ff3b9a752eb8570.webp)

Sellel kursusel ehitame tehisintellekti agendirakenduse, mis aitab uutel arendajatel sisse elada meie tehisintellekti agentide arendusmeeskonda&#46;!

Enne arendustöö alustamist tuleb eduka tehisintellekti agendirakenduse loomiseks kõigepealt selgelt määratleda stsenaariumid, mille järgi kasutajad meie tehisintellekti agentidega töötavad&#46;

Selle rakenduse puhul käsitleme järgmisi stsenaariume&#58;

**Stsenaarium 1**:  Meie organisatsiooniga liitunud uus töötaja soovib saada rohkem teada meeskonna kohta, millega ta liitus, ja selle liikmetega ühendust võtta&#46;

**Stsenaarium 2:** Uus töötaja soovib teada, millise esimese ülesandega oleks kõige parem alustada&#46;

**Stsenaarium 3:** Uus töötaja soovib leida õppematerjale ja koodinäiteid, mis aitaksid tal ülesande täitmisega alustada&#46;

## Tööriistade ja teenuste tuvastamine

Nüüd, kui need stsenaariumid on paika pandud, tuleb need siduda tööriistade ja teenustega, mida meie agendid ülesannete täitmiseks vajavad&#46;

See protsess kuulub konteksti kujundamise alla, sest keskendume sellele, et meie agendid saaksid ülesannete täitmiseks õigel ajal õige konteksti&#46;

Vaatame stsenaariumid ükshaaval läbi ja rakendame head agendikujundust, loetledes iga agendi ülesande, tööriistad ja soovitud tulemused&#46;

![Agendi kujundamine](../../../translated_images/et/agent-design.07edb7ae37f47803.webp)

### Stsenaarium 1 – töötajate otsinguagent

**Ülesanne** &#45;   Vastata organisatsiooni töötajaid puudutavatele küsimustele, näiteks tööle asumise kuupäeva, praeguse meeskonna, asukoha ja viimase ametikoha kohta&#46;

**Tööriistad** &#45; Praeguste töötajate loendi ja organisatsiooni struktuuri andmehoidla

**Tulemused** &#45; Suudab andmehoidlast teavet hankida, et vastata üldistele organisatsiooni puudutavatele küsimustele ja konkreetseid töötajaid puudutavatele küsimustele&#46;

### Stsenaarium 2 – ülesannete soovitamise agent

**Ülesanne** &#45; Pakkuda uue töötaja arenduskogemuse põhjal välja 1–3 probleemi, millega ta saaks tegeleda&#46;

**Tööriistad** &#45; GitHubi MCP&#45;server avatud probleemide hankimiseks ja arendaja profiili koostamiseks

**Tulemused** &#45; Sobitada arendaja hiljutised nähtavad sissekanded tema valitud hoidlas olevate avatud probleemidega&#46; Kui soovituse tegemiseks jääb ajaloost väheks, selgitada, millist teavet on puudu&#46;

### Stsenaarium 3 – koodiabi agent

**Ülesanne** &#45; Uurida ülesande soovitamise agendi soovitatud avatud probleeme ning pakkuda töötajale abiks materjale ja koodinäiteid&#46;

**Tööriistad** &#45; Microsoft Learn MCP materjalide leidmiseks; kodeerimismudel kohandatud koodinäidete loomiseks&#46;

**Tulemused** &#45; Kui palud täiendavat kodeerimisabi, kasutab töövoog Microsoft Learn MCP&#45;d, et
leida materjale, ja annab seejärel ülesande koodiagendile, kes loob selgitustega koodinäited&#46;
Kaasasolev kodeerimisnäidis loob mudeli abil koodi; see ei käivita seda koodi Code
Interpreteris&#46;

## Agendirakenduse arhitektuuri kujundamine

Nüüd, kui oleme iga agendi määratlenud, loome arhitektuuriskeemi, mis aitab mõista, kuidas iga agent tööülesandest sõltuvalt koos ja eraldi töötab&#58;

![Agendi arhitektuur](../../../translated_images/et/agent-architecture.4fd5efa371e77a3c.webp)

2&#46; õppetunnis töötab GitHubi ülesannete soovitaja eraldi&#46; Kui soovid probleemi uurimisel või kodeerimisel abi, kopeeri soovitatud probleem sisseelamise töövoogu&#46; Töövoog ise suunab päringuid töötajate, õppimise ja kodeerimise spetsialistide vahel&#46;

## Järgmised sammud

Nüüd, kui oleme kujundanud iga agendi ja oma agendisüsteemi, liigume edasi järgmise õppetunni juurde, kus arendame neid agente&#46;!

## Ressursid

- [Foundry Agent Service’i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agent’id Foundry Agent Service’is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti harnessi kasutamine prompt agent’idega (eelvaade)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti harnessi teadaanne ja majutatud agentide töökindlus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti harnessil põhinevad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service’iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry deklaratiivsete töövoogude kasutuselt kõrvaldamine ja üleviimine](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Pikaajaliste majutatud agentide töökindlus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Järgmine:** [2&#46; õppetund — agentide arendamine](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->