# Lekcija 1: Načrtovanje agentov umetne inteligence

V tej lekciji boste zasnovali pomočnika za prvi delovni teden razvijalca. Izbrali boste vrsto agenta, odločili, kdo upravlja usmerjanje med specialisti, ter vsako uvajalno nalogo povezali z orodji in podatki, ki jih potrebuje.

> **Pred začetkom tečaja.** Prva lekcija je konceptualna — ne vsebuje kode za izvajanje.
> Od [2. lekcije](../lesson-2-agent-development/README.md) naprej boste potrebovali: **naročnino Azure
> za** dostop do **Microsoft Foundry**, uveden **`gpt-5.1` model**
> (`gpt-5-codex` za naloge programiranja), **Python 3.12+**, in **Azure CLI**
> (`az login`). Celoten [seznam potrebščin](../README.md#what-you-need) in povezave najdete v datoteki README
> tečaja.

## Kaj so agenti umetne inteligence?

![Kaj so agenti umetne inteligence?](../../../translated_images/sl/what-are-ai-agents.47a544a1d03481ab.webp)

Agent uporablja model in navodila, da se odloči, kako bo opravil nalogo. Ko na primer novozaposleni vpraša »Kdo vodi mojo ekipo?«, mora agent za zaposlene poiskati odgovor, ne pa ugibati.

- **Model in navodila:** Model razlaga zahtevo; navodila mu pojasnjujejo njegovo nalogo in kdaj naj preveri imenik.
- **Orodja:** Orodje agentu omogoča izvajanje dejanj zunaj modela, na primer iskanje po datoteki ali poizvedovanje o odprtih zahtevkih prek API-ja.
- **Stanje pogovora:** Stanje ohranja kontekst med izmenjavami. Pomnjenje med ločenimi pogovori zahteva izrecno zasnovo shranjevanja in pridobivanja podatkov; ne poteka samodejno.

## Izbira vrste agenta

Pred izbiro orodij se odločite, koliko odgovornosti za agenta želite prevzeti. Microsoft opisuje vrste
agentov znotraj posamezne platforme, zato promptni agent Foundry in deklarativni agent Microsoft 365
nista zamenljiva izraza. Začnite s tem vprašanjem za produkcijsko okolje: **kdo upravlja orkestracijo
in izvajalno okolje — Microsoft ali vi?** Orkestracija je logika, ki izbere naslednji klic modela,
orodje, specialista ali korak odobritve. Upravljano gostovanje ne pomeni nujno, da Microsoft upravlja tudi to
logiko: gostovani agent izvaja vašo kodo na infrastrukturi, ki jo upravlja Foundry.

### Začnite s platformo in razmejitvijo odgovornosti

S tem pregledom prilagodite raven nadzora svojemu uvajalnemu scenariju, namesto da bi
privzeto izbrali najprilagodljivejšo možnost.

| Platforma in možnost | Kaj zagotovite vi | Kdo upravlja orkestracijo in izvajanje? | Izberite, ko |
|---|---|---|---|
| **Foundry Agent Service: promptni agent** | Model, navodila in podprta orodja, shranjena kot različica konfiguracije | Foundry izvaja agenta in usklajuje njegov model in orodja; vi ga prikličete prek Responses API | Navodila in podprta orodja zadostujejo za nalogo, brez kode izvajalnega okolja po meri |
| **Foundry Agent Service: glasovni promptni agent** | Konfiguracijo glasovnega agenta | Foundry upravlja orkestracijo; odjemalci se povezujejo prek Voice Live | Potrebujete govorno interakcijo v realnem času brez gostovanja glasovne orkestracije |
| **Foundry Agent Service: gostovani agent** | Svojo kodo in ogrodje, zapakirana v vsebnik | Vi upravljate logiko aplikacije; Foundry zagotavlja končno točko, identiteto, skaliranje, seje in opazljivost | Potrebujete orkestracijo po meri, vmesno programsko opremo, stanje, razvejanje, človeške odobritve ali tokove z več agenti |
| **Microsoft 365 Copilot: deklarativni agent** | Navodila, znanje in dejanja | Copilot zagotavlja svoj orkestrator in modele brez dodatnega gostovanja mehanizma | Želite razširiti Copilot znotraj njegove obstoječe orkestracije in kontrolnikov Microsoft 365 |
| **Microsoft 365 Copilot: agent z mehanizmom po meri** | Svoje modele in orkestracijo | Vi upravljate mehanizem in uredite gostovanje zunaj Microsoft 365 | Potrebujete zapletene ali avtonomne delovne tokove ali sodelovanje med agenti |

Ta tečaj uporablja **Microsoft Foundry**. Gostovani agent lahko uporablja Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ali drugo ogrodje; vsebnik je enota uvajanja,
ne pa zahteva po uporabi določene knjižnice za orkestracijo. Odpornost dolgotrajno izvajanih gostovanih
agentov je postala splošno dostopna **28. oktobra 2026**. Ta dostopnost ne zagotavlja samodejne odpornosti vsake
aplikacije: v zasnovi še vedno predvidite obnovitev in obravnavo podvojenih dejanj.

Neposreden klic **Responses API** je še ena možnost, kadar vaša aplikacija upravlja
definicijo in ne potrebuje shranjenega vira agenta. Tega vzorca ne zamenjujte z uvajanjem
promptnega agenta z različicami ali gostovane aplikacije. Deklarativni delovni tokovi Foundry (predogled) so bili ukinjeni
dne **1. decembra 2026**; za nove delovne tokove po meri uporabite orkestracijo na osnovi kode z Microsoft
Agent Framework v gostovanem agentu.

### Ogrodje Microsoft Copilot obravnavajte kot izbiro izvajalnega okolja

Ogrodje **Microsoft Copilot** zagotavlja agentsko zanko, ki jo upravlja Microsoft. Med napredovanjem
dela izbira korake, kliče orodja, uporablja veščine za večkratno uporabo, dela z datotekami v peskovniku in
omejene naloge dodeljuje vgrajenim podagentom. Ne gre za četrto vrsto agenta Foundry.

V Foundry je ogrodje prešlo v **javni predogled 28. oktobra 2026**. Izberite ga za
**promptnega agenta** ki potrebuje večstopenjsko delo z orodji, veščinami, datotekami ali ukazi, ne da bi morala vaša
ekipa upravljati zanko. Vir ostane promptni agent, ki ga prikličete prek njemu namenjene
končne točke Responses API. Njegove zmogljivosti vključujejo orodja za datotečni sistem, lupino, pridobivanje spletnih vsebin in podagente,
veščine, zapakirane v mapah `SKILL.md` ter združljiva orodja MCP. Vsak pogovor ima
ločen delovni prostor v peskovniku.

> **Ključna točka:** V Foundry izberite ogrodje Microsoft Copilot **(predogled)** samo ob
> ustvarjanju agenta; preklop obstoječega agenta ni podprt. Uporaba lastnega modela v tem
> izvajalnem okolju ni podprta. Microsoft ne priporoča uporabe predogleda za produkcijske delovne obremenitve.

Primerjajte izvajalni okolji v [vaji s shranjenim agentom](../lesson-2-agent-development/saved-agents/README.md):
najprej prosite privzetega promptnega agenta za kontrolni seznam, nato pa prosite ogrodje, naj ga shrani in prebere v naslednji izmenjavi.

Copilot Studio poleg standardnega ogrodja ponuja tudi ogrodje Microsoft Copilot.
Ustvarjanje v naravnem jeziku **(predogled)** nadomešča izrecno ustvarjanje tem; veščine nadomeščajo
promptna orodja, kljuke pa nadomeščajo teme za vedenje v življenjskem ciklu. Vključuje vgrajeni Code
Interpreter in pomnilnik **(predogled)**, z obračunavanjem glede na porabo v **Copilot Credits**.
Nadgradnja v Studio **(predogled)** lahko iz standardnega agenta ustvari novega agenta z ogrodjem; ne
predpostavljajte, da omejitve izbire v Foundry enako veljajo na vseh platformah.

### Odločitve za produkcijsko okolje obravnavajte ločeno

Izberite zanko, ki jo upravlja Microsoft, kadar podprto vedenje zadostuje. Izberite gostovanega agenta,
kadar morate sami upravljati ogrodje, orkestracijo, vmesno programsko opremo, odvisnosti ali procesni model.
V obeh primerih pred uvedbo preverite identitete, dovoljenja orodij, meje odobritev, sledenje in
stroške. Upravljano izvajalno okolje vas ne odvezuje odgovornosti za dejanja vaših orodij.

Za uporabnike Microsoft 365 deklarativni agenti podedujejo varnostne in skladnostne kontrolnike ter
kontrolnike odgovorne umetne inteligence Microsoft 365. Agenti z mehanizmom po meri vam dajejo nadzor, vendar odgovornost za varnost
in skladnost mehanizma ostane vaša. Agente Foundry je mogoče objaviti tudi v Microsoft
Teams in Microsoft 365 Copilot: mesto, kjer uporabniki dostopajo do agenta, ne določa, kdo upravlja njegov mehanizem.

> **Ključna točka:** Želite, da Microsoft izvaja odločitveno zanko? Izberite deklarativnega agenta ali
> promptnega agenta Foundry; o ogrodju Copilot **(predogled)** v Foundry razmislite šele po sprejetju
> pogojev predogleda. Morate sami upravljati to zanko? Izberite agenta z mehanizmom po meri ali gostovanega agenta Foundry.

### Zakaj ta tečaj uporablja gostovanega agenta

Vaš agent za uvajanje razvijalcev združuje naloge **iskanja zaposlenih**, **priporočanja nalog** in
**pomočnika za kodo** Microsoft Agent Framework vam omogoča, da sami upravljate njihovo usmerjanje,
predaje in orkestracijo več agentov, namesto da bi bili odvisni od fiksne upravljane zanke. **Zato
4. lekcija uvede gostovanega agenta.** Ta uvedba se namenoma začne z enim agentom, ki uporablja orodja
za iskanje zaposlenih, učenje in programiranje, ne pa s celotnim delovnim tokom specialistov; 2. in 3. lekcija
obravnavata predaje, 7. lekcija pa doda povezane agente. Gostovani agent omogoča pot do orkestracije
po meri, ne da bi morali sami upravljati infrastrukturo za gostovanje.

## Naš primer uporabe agenta umetne inteligence

![Kaj bomo ustvarili?](../../../translated_images/sl/what-are-we-building.1ff3b9a752eb8570.webp)

V tem tečaju bomo ustvarili aplikacijo z agentom umetne inteligence, ki novim razvijalcem pomaga pri uvajanju v našo ekipo za razvoj agentov umetne inteligence!

Preden začnemo z razvojem, je prvi korak k uspešni aplikaciji z agenti umetne inteligence opredelitev jasnih scenarijev, kako naj bi uporabniki delali z našimi agenti.

V tej aplikaciji bomo obravnavali naslednje scenarije:

**Scenarij 1**:  Novozaposleni se pridruži naši organizaciji in želi izvedeti več o svoji novi ekipi ter o tem, kako se lahko poveže z njenimi člani.

**Scenarij 2:** Novozaposleni želi izvedeti, katera prva naloga bi bila zanj najprimernejša.

**Scenarij 3:** Novozaposleni želi zbrati učne vire in primere kode, ki mu bodo pomagali začeti izvajati to nalogo.

## Prepoznavanje orodij in storitev

Zdaj, ko smo pripravili scenarije, jih moramo povezati z orodji in storitvami, ki jih bodo naši agenti umetne inteligence potrebovali za izvedbo nalog.

Ta postopek spada na področje kontekstnega inženirstva, saj se bomo osredotočili na to, da imajo naši agenti pravi kontekst ob pravem času za izvedbo nalog.

Obravnavajmo posamezne scenarije in zasnujmo agente tako, da za vsakega navedemo nalogo, orodja in želene rezultate.

![Zasnova agentov](../../../translated_images/sl/agent-design.07edb7ae37f47803.webp)

### Scenarij 1 - Agent za iskanje zaposlenih

**Naloga** - Odgovarjanje na vprašanja o zaposlenih v organizaciji, kot so datum zaposlitve, trenutna ekipa, lokacija in prejšnji položaj.

**Orodja** - Shramba podatkov s trenutnim seznamom zaposlenih in organizacijsko shemo

**Rezultati** - Pridobivanje informacij iz shrambe podatkov za odgovarjanje na splošna vprašanja o organizaciji in konkretna vprašanja o zaposlenih.

### Scenarij 2 - Agent za priporočanje nalog

**Naloga** - Na podlagi razvijalskih izkušenj novozaposlenega predlagati 1–3 zahtevke, na katerih lahko dela.

**Orodja** - GitHub MCP Server za pridobivanje odprtih zahtevkov in oblikovanje profila razvijalca

**Rezultati** - Povezovanje nedavnih vidnih prispevkov razvijalca z odprtimi zahtevki v repozitoriju, ki ga določi. Če je razpoložljiva zgodovina prekratka za priporočilo, pojasnilo, kaj manjka.

### Scenarij 3 - Agent pomočnik za kodo

**Naloga** - Na podlagi odprtih zahtevkov, ki jih je priporočil agent za priporočanje nalog, raziskati in zagotoviti vire ter ustvariti izseke kode za pomoč zaposlenemu.

**Orodja** - Microsoft Learn MCP za iskanje virov; model za programiranje za ustvarjanje izsekov kode po meri.

**Rezultati** - Če zaprosite za dodatno pomoč pri programiranju, delovni tok uporabi Microsoft Learn MCP za
iskanje virov, nato pa preda nalogo agentu za programiranje, ki ustvari izseke kode s pojasnili.
Priloženi primer za programiranje ustvari kodo z modelom; te kode ne izvaja v Code
Interpreter.

## Zasnova arhitekture naše agentske aplikacije

Zdaj, ko smo opredelili posamezne agente, ustvarimo arhitekturni diagram, ki nam bo pomagal razumeti, kako agenti glede na nalogo sodelujejo in delujejo ločeno:

![Arhitektura agentov](../../../translated_images/sl/agent-architecture.4fd5efa371e77a3c.webp)

V 2. lekciji se GitHubov agent za priporočanje nalog izvaja ločeno. Če želite pomoč pri raziskovanju ali programiranju priporočenega zahtevka, ga kopirajte v uvajalni delovni tok. Ta usmerja delo med specialisti za zaposlene, učenje in programiranje.

## Naslednji koraki

Zdaj, ko smo zasnovali posamezne agente in naš agentski sistem, nadaljujmo z naslednjo lekcijo, v kateri bomo razvili vsakega od teh agentov!

## Viri

- [Pregled Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Promptni agenti v Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Uporaba ogrodja Microsoft Copilot s promptnimi agenti (predogled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava ogrodja Microsoft Copilot in odpornost gostovanih agentov](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti, ki jih poganja ogrodje Microsoft Copilot v Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Primerjava deklarativnih agentov in agentov z mehanizmom po meri za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Framework s Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ukinitev deklarativnih delovnih tokov Foundry in selitev](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Odpornost dolgotrajno izvajanih gostovanih agentov](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Naprej:** [Lekcija 2 — Razvoj agentov](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Omejitev odgovornosti**:
Ta dokument je bil preveden z uporabo AI prevajalske storitve [Co-op Translator](https://github.com/Azure/co-op-translator). Čeprav si prizadevamo za natančnost, vas prosimo, da upoštevate, da avtomatizirani prevodi lahko vsebujejo napake ali netočnosti. Izvirni dokument v njegovem izvirnem jeziku je treba obravnavati kot avtoritativni vir. Za kritične informacije je priporočljiv strokovni človeški prevod. Ne odgovarjamo za morebitna nesporazume ali napačne interpretacije, ki izhajajo iz uporabe tega prevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->