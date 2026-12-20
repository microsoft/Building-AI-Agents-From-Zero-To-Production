# Lekcija 1&#58; zasnova agentov umetne inteligence

V tej lekciji boste zasnovali pomočnika za prvi teden razvijalca v službi&#46; Izbrali boste vrsto agenta, določili, kdo upravlja usmerjanje med specialisti, ter vsako nalogo uvajanja povezali z orodji in podatki, ki jih potrebuje&#46;

> **Preden začnete tečaj.** Ta prva lekcija je zasnovna — kode ni treba izvajati&#46;
> Od [Lekcije 2](../lesson-2-agent-development/README.md) naprej boste potrebovali&#58; naročnino za **Azure
> z dostopom do storitve** Microsoft Foundry **in nameščen**, model **`gpt-5.1` za programske naloge**
> (`gpt-5-codex` Python 3&#46;12), **ter+**, Azure CLI **&#46; Celoten**
> (`az login`)seznam in povezave najdete v razdelku [Kaj potrebujete](../README.md#what-you-need) v datoteki README tečaja&#46;
> seznam in povezave&#46;

## Kaj so agenti umetne inteligence?

![Kaj so agenti umetne inteligence?](../../../translated_images/sl/what-are-ai-agents.47a544a1d03481ab.webp)

Agent uporablja model in navodila, da se odloči, kako izvesti nalogo&#46; Če na primer novi sodelavec vpraša »Kdo vodi mojo ekipo?«, mora agent za zaposlene poiskati odgovor, ne pa ugibati&#46;

- **Model in navodila:** Model razume zahtevo; njegova navodila pojasnjujejo njegovo nalogo in kdaj naj poišče podatke v imeniku&#46;
- **Orodja:** Orodje agentu omogoča, da naredi nekaj zunaj modela, na primer poišče datoteko ali prek API&#45;ja preveri odprte težave&#46;
- **Stanje pogovora:** Stanje ohranja kontekst med posameznimi sporočili&#46; Za pomnjenje informacij med ločenimi pogovori je potrebna izrecna zasnova shranjevanja in pridobivanja; to se ne zgodi samodejno&#46;

## Izbira vrste agenta

Preden izberete orodja, se odločite, kolikšen del agenta želite upravljati sami&#46; Microsoft opisuje vrste agentov
znotraj posamezne platforme, zato agent s pozivom v Foundryju in deklarativni agent v Microsoft 365
nista zamenljivi poimenovanji&#46; Začnite s tem vprašanjem o produkciji&#58; **kdo upravlja orkestracijo
in izvajalno okolje — Microsoft ali vi?** Orkestracija je logika, ki izbere naslednji klic modela,
orodje, specialista ali korak odobritve&#46; Upravljano gostovanje ne pomeni nujno, da Microsoft upravlja to
logiko&#58; gostovani agent izvaja vašo kodo v infrastrukturi, ki jo upravlja Foundry&#46;

### Začnite s platformo in mejo odgovornosti

S tem pregledom uskladite raven nadzora s svojim scenarijem uvajanja, namesto da bi
privzeto izbrali najbolj prilagodljivo možnost&#46;

| Platforma in možnost | Kaj zagotovite vi | Kdo upravlja orkestracijo in izvajanje? | Izberite, kadar |
|---|---|---|---|
| **Foundry Agent Service&#58; agent s pozivom** | Model, navodila in podprta orodja, shranjeni kot različena konfiguracija | Foundry izvaja agenta ter usklajuje njegov model in orodja; pokličete ga prek Responses API | Za nalogo zadostujejo navodila in podprta orodja, brez kode za izvajalno okolje po meri |
| **Foundry Agent Service&#58; glasovni agent s pozivom** | Konfiguracijo glasovnega agenta | Orkestracijo upravlja Foundry; odjemalci se povežejo prek Voice Live | Potrebujete govorno interakcijo v realnem času, ne da bi gostili orkestracijo govora |
| **Foundry Agent Service&#58; gostovani agent** | Vašo kodo in ogrodje, zapakirana v vsebnik | Vi upravljate logiko aplikacije; Foundry zagotavlja končno točko, identiteto, skaliranje, seje in opazljivost | Potrebujete orkestracijo, vmesno programsko opremo, stanje, razvejanje, človeške odobritve ali poteke z več agenti po meri |
| **Microsoft 365 Copilot&#58; deklarativni agent** | Navodila, znanje in dejanja | Copilot zagotavlja svoj orkestrator in modele, brez dodatnega gostovanja izvajalnega okolja | Želite razširiti Copilot znotraj njegove obstoječe orkestracije in kontrol Microsoft 365 |
| **Microsoft 365 Copilot&#58; agent z mehanizmom po meri** | Vaše modele in orkestracijo | Vi upravljate mehanizem in poskrbite za gostovanje zunaj Microsoft 365 | Potrebujete zapletene ali avtonomne poteke dela oziroma sodelovanje med agenti |

Ta tečaj uporablja **Microsoft Foundry**. Gostovani agent lahko uporablja Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ali drugo ogrodje; vsebnik je meja za uvajanje,
ne pa zahteva po uporabi določene knjižnice za orkestracijo&#46; Odpornost gostovanih agentov na dolgotrajno izvajanje je postala splošno dostopna
28&#46; oktobra 2026 **Ta razpoložljivost ne zagotavlja samodejne odpornosti vsake**. aplikacije&#58; v zasnovo vključite obnovitev in obravnavo podvojenih dejanj&#46;
Neposreden klic

Responses API **je še ena možnost, kadar vaša aplikacija upravlja** definicijo in ne potrebuje shranjenega vira agenta&#46; Tega vzorca ne zamenjujte z uvajanjem
različnega agenta s pozivom ali gostovane aplikacije&#46; Deklarativni poteki dela v Foundryju
v predogledu (so bili ukinjeni) 1&#46; decembra 2026
za nove poteke dela po meri; uporabljajte orkestracijo na podlagi kode z Microsoft **Agent Framework v gostovanem agentu&#46;**; Microsoft Copilot harness obravnavajte kot izbiro izvajalnega okolja
Microsoft Copilot harness

### zagotavlja Microsoftovo upravljano zanko agenta&#46; Med potekom

dela izbira korake, kliče orodja, uporablja ponovno uporabne veščine, dela z datotekami v peskovniku in **omejene naloge prepušča vgrajenim podagentom&#46; Ne gre za četrto vrsto agenta v Foundryju&#46;** V Foundryju je harness
vstopil v javni predogled 28&#46; oktobra 2026
Izberite ga za

agenta s pozivom **ki potrebuje večstopenjsko delo z orodji, veščinami, datotekami ali ukazi, ne da bi vaša**. ekipa morala upravljati zanko&#46; Vir ostane agent s pozivom, ki se prikliče prek njegove končne točke Responses API&#46;
**Njegove zmogljivosti vključujejo orodja za datotečni sistem, lupino, pridobivanje spletnih vsebin in podagente,** veščine, zapakirane v
mape, ter združljiva orodja MCP&#46; Vsak pogovor ima
ločeno delovno okolje v peskovniku&#46;
Ključna točka `SKILL.md` V Foundryju izberite Microsoft Copilot harness
v predogledu

> **samo pri:** ustvarjanju agenta; preklop obstoječega agenta ni podprt&#46; Uporaba lastnega modela s tem **(izvajalnim okoljem ni podprta&#46; Microsoft predogleda ne priporoča za produkcijske obremenitve&#46;)** Primerjajte obe izvajalni okolji v
> laboratorijski vaji s shranjenim agentom
> najprej privzetega agenta s pozivom prosite za kontrolni seznam, nato pa harness, naj ga shrani in prebere ob naslednjem sporočilu&#46;

Copilot Studio poleg standardnega harness ponuja tudi Microsoft Copilot harness&#46; [Ustvarjanje z naravnim jezikom](../lesson-2-agent-development/saved-agents/README.md):
v predogledu

nadomesti izrecno ustvarjanje tem; veščine nadomestijo
orodja za pozive, kavlji pa nadomestijo teme za vedenje v življenjskem ciklu&#46; Vključuje vgrajena Code **(Interpreter in pomnilnik)** v predogledu
z obračunavanjem glede na uporabo v okviru
Copilot Credits **(Nadgradnja v)**, Copilot **Studio**.
v predogledu **(lahko ustvari novega agenta s harness iz standardnega agenta; ne)** predpostavljajte, da omejitve izbire v Foundryju enako veljajo na vseh platformah&#46;
Odločitve za produkcijo obravnavajte ločeno

### Izberite Microsoftovo upravljano zanko, kadar zadostuje podprto vedenje&#46; Izberite gostovani agent,

kadar želite upravljati ogrodje, orkestracijo, vmesno programsko opremo, odvisnosti ali procesni model&#46;
V obeh primerih pred uvedbo preglejte identitete, dovoljenja orodij, meje odobritev, sledenje in stroške&#46;
Upravljano izvajalno okolje vas ne odvezuje odgovornosti za delovanje orodij&#46;
Za uporabnike Microsoft 365 deklarativni agenti podedujejo varnostne, skladnostne in

kontrole odgovorne umetne inteligence Microsoft 365&#46; Agenti z mehanizmom po meri vam omogočajo nadzor, vendar odgovornost za varnost
in skladnost vašega mehanizma ostane vaša&#46; Agente Foundry je mogoče objaviti tudi v
Teams in Microsoft 365 Copilot&#58; okolje, v katerem uporabniki dostopajo do agenta, ne določa, kdo upravlja njegov mehanizem&#46;
Ključna točka

> **Želite, da Microsoft izvaja odločitveno zanko? Izberite deklarativni agent ali agenta s pozivom v Foundryju; o harnessu Copilot:** v predogledu
> v Foundryju razmislite šele, ko sprejmete njegove **(pogoje predogleda&#46; Želite upravljati to zanko? Izberite agenta z mehanizmom po meri ali gostovanega agenta v Foundryju&#46;)** Zakaj ta tečaj uporablja gostovanega agenta
> Vaš agent za uvajanje razvijalcev zajema odgovornosti za

### iskanje zaposlenih

priporočanje nalog **in**, **pomoč pri programiranju&#46; Microsoft Agent Framework vam omogoča upravljanje njihovega usmerjanja,** predaj in orkestracije več agentov, namesto da bi bili odvisni od fiksne upravljane zanke&#46;
**Zato** Lekcija 4 uvaja gostovanega agenta
Ta uvedba se namenoma začne z enim agentom, ki uporablja orodja ter pokriva iskanje zaposlenih, učenje in programiranje, ne pa celotnega poteka dela s specialisti; lekciji 2–3 **učita predaje, lekcija 7 pa doda povezane enakovredne agente&#46; Gostovani agent omogoča nadaljnjo pot do orkestracije po meri,
ne da bi morali sami upravljati infrastrukturo za gostovanje&#46;.** Naš primer uporabe agenta umetne inteligence
Kaj bomo izdelali?
V tem tečaju bomo izdelali aplikacijo z agentom umetne inteligence, ki bo novim razvijalcem pomagala pri uvajanju v našo ekipo za razvoj agentov umetne inteligence&#46;
Pred začetkom razvoja je prvi korak pri ustvarjanju uspešne aplikacije z agentom umetne inteligence določitev jasnih scenarijev, kako pričakujemo, da bodo uporabniki sodelovali z našimi agenti umetne inteligence&#46;

## Za to aplikacijo bomo obravnavali naslednje scenarije&#58;

![Scenarij 1](../../../translated_images/sl/what-are-we-building.1ff3b9a752eb8570.webp)

V našo organizacijo se pridruži novi zaposleni, ki želi izvedeti več o ekipi, ki se ji je pridružil, in o tem, kako stopiti v stik z njenimi člani&#46;!

Scenarij 2

Novi zaposleni želi izvedeti, katera bi bila zanj najprimernejša prva naloga&#46;

**Scenarij 3**:  Novi zaposleni želi zbrati učna gradiva in vzorce kode, ki mu bodo pomagali začeti opravljati to nalogo&#46;

**Prepoznavanje orodij in storitev:** Zdaj, ko smo določili te scenarije, jih moramo povezati z orodji in storitvami, ki jih bodo naši agenti potrebovali za izvedbo teh nalog&#46;

**Ta postopek spada na področje inženiringa konteksta, saj se bomo osredotočili na to, da imajo naši agenti umetne inteligence ob pravem času na voljo ustrezen kontekst za izvedbo nalog&#46;:** Poglejmo vsak scenarij posebej in uporabimo dobro zasnovo agentov tako, da navedemo nalogo, orodja in želene rezultate za vsakega agenta&#46;

## Zasnova agenta

Scenarij 1 – agent za iskanje zaposlenih

Naloga

&#45;   Odgovarjanje na vprašanja o zaposlenih v organizaciji, kot so datum pridružitve, trenutna ekipa, lokacija in zadnje delovno mesto&#46;

![Orodja](../../../translated_images/sl/agent-design.07edb7ae37f47803.webp)

### &#45; Shrambo s seznamom trenutnih zaposlenih in organizacijsko shemo

**Rezultati** &#45; Zmožnost pridobivanja informacij iz shrambe za odgovarjanje na splošna organizacijska vprašanja in konkretna vprašanja o zaposlenih&#46;

**Scenarij 2 – agent za priporočanje nalog** Naloga

**&#45; Na podlagi izkušenj novega zaposlenega z razvojem predlagati 1–3 težave, pri katerih lahko novi zaposleni sodeluje&#46;** Orodja

### &#45; Strežnik GitHub MCP za pridobivanje odprtih težav in oblikovanje profila razvijalca

**Rezultati** &#45; Povezovanje nedavnih vidnih objav razvijalca s spremembami kode z odprtimi težavami v določenem repozitoriju&#46; Če razpoložljiva zgodovina ne zadošča za priporočilo, pojasnite, kateri podatki manjkajo&#46;

**Scenarij 3 – agent za pomoč pri programiranju** Naloga

**&#45; Na podlagi odprtih težav, ki jih je priporočil agent »Priporočanje nalog«, poiskati gradiva in jih ponuditi zaposlenemu ter ustvariti odlomke kode, ki mu bodo v pomoč&#46;** Orodja

### &#45; Microsoft Learn MCP za iskanje gradiv; model za programiranje za ustvarjanje odlomkov kode po meri&#46;

**Rezultati** &#45; Če zaprosite za dodatno pomoč pri programiranju, potek dela uporabi Microsoft Learn MCP za

**iskanje gradiv, nato pa nalogo preda agentu za programiranje, da ustvari odlomke kode z razlagami&#46;** Priloženi vzorec za programiranje z modelom ustvari kodo, vendar je ne izvede v Code

**Interpreter&#46;** Arhitektura naše aplikacije z agenti
Zdaj, ko smo določili vsakega od naših agentov, ustvarimo arhitekturni diagram, ki nam bo pomagal razumeti, kako bodo posamezni agenti sodelovali ali delovali ločeno, odvisno od naloge&#58;
Arhitektura agentov
V lekciji 2 se priporočilnik nalog GitHub izvaja ločeno&#46; Priporočeno težavo kopirajte v potek dela za uvajanje, če želite pomoč pri raziskovanju ali programiranju&#46; Potek dela sam usmerja naloge med specialisti za zaposlene, učenje in programiranje&#46;

## Naslednji koraki

Zdaj, ko smo zasnovali posamezne agente in naš sistem agentov, nadaljujmo z naslednjo lekcijo, v kateri bomo razvili vsakega od teh agentov&#46;

![Viri](../../../translated_images/sl/agent-architecture.4fd5efa371e77a3c.webp)

Pregled storitve Foundry Agent Service

## Agenti s pozivom v storitvi Foundry Agent Service

Uporaba Microsoft Copilot harness z agenti s pozivom!

## v predogledu

- [Obvestilo o Microsoft Copilot harness in odpornosti gostovanih agentov](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti v Copilot Studiu, ki jih poganja Microsoft Copilot harness](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Primerjava deklarativnih agentov in agentov z mehanizmom po meri za Microsoft 365 Copilot (Integracija Microsoft Agent Framework s storitvijo Foundry Agent Service)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Ukinitev deklarativnih potekov dela v Foundryju in prehod](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Odpornost gostovanih agentov pri dolgotrajnem izvajanju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Naprej](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Lekcija 2 — razvoj agentov](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry Agent Service&#58; agent s pozivom](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Orkestracijo upravlja Foundry; odjemalci se povežejo prek Voice Live](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Microsoft Copilot harness:** [Lekcija 2 — razvoj agentov](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->