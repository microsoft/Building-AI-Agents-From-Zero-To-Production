# Lekcija 1&#58; Dizajn AI agenata

U ovoj lekciji osmislit ćete asistenta za prvi tjedan razvojnog inženjera na poslu&#46; Odabrat ćete vrstu agenta, odlučiti tko upravlja usmjeravanjem između specijaliziranih agenata te povezati svaki zadatak uvođenja u posao s potrebnim alatima i podacima&#46;

> **Prije početka tečaja.** Ova prva lekcija je konceptualna — nema koda za pokretanje&#46;
> Od [Lekcije 2](../lesson-2-agent-development/README.md) nadalje trebat će vam&#58; pretplata na **Azure
> s pristupom usluzi** i pristupom usluzi **Microsoft Foundry**, implementirani **`gpt-5.1` model**
> (`gpt-5-codex` za zadatke kodiranja), **Python 3.12+**, i **Azure CLI**
> (`az login`)&#46; Pogledajte [Što vam je potrebno](../README.md#what-you-need) u datoteci README tečaja za potpuni
> popis i poveznice&#46;

## Što su AI agenti?

![Što su AI agenti?](../../../translated_images/hr/what-are-ai-agents.47a544a1d03481ab.webp)

Agent koristi model i upute kako bi odlučio kako izvršiti zadatak&#46; Na primjer, kada novi zaposlenik pita „Tko je voditelj mog tima?”, agent za zaposlenike trebao bi pronaći odgovor, a ne nagađati&#46;

- **Model i upute:** Model tumači zahtjev, a njegove upute objašnjavaju njegovu ulogu i kada treba provjeriti imenik&#46;
- **Alati:** Alat omogućuje agentu da učini nešto izvan mogućnosti modela, primjerice pretraži datoteku ili putem API&#45;ja potraži otvorene probleme&#46;
- **Stanje razgovora:** Stanje prenosi kontekst između poruka&#46; Pamćenje informacija iz odvojenih razgovora zahtijeva izričit dizajn pohrane i dohvaćanja; to se ne događa automatski&#46;

## Odabir vrste agenta

Prije odabira alata odlučite koliko toga o agentu trebate sami preuzeti&#46; Microsoft opisuje vrste agenata
unutar svake platforme, pa agent s upitom u Foundryju i deklarativni agent za Microsoft 365 nisu
istoznačni pojmovi&#46; Započnite ovim pitanjem o produkciji&#58; **tko je odgovoran za orkestraciju
i izvođenje — Microsoft ili vi?** Orkestracija je logika koja odabire sljedeći poziv modela,
alat, specijaliziranog agenta ili korak odobravanja&#46; Upravljani hosting ne znači nužno da Microsoft upravlja tom
logikom&#58; hostani agent pokreće vaš kod na infrastrukturi kojom upravlja Foundry&#46;

### Započnite s platformom i granicom odgovornosti

Ovim pregledom uskladite razinu kontrole sa svojim scenarijem uvođenja u posao, umjesto da
prema zadanim postavkama odaberete najfleksibilniju mogućnost&#46;

| Platforma i mogućnost | Što vi pružate | Tko upravlja orkestracijom i izvršavanjem? | Odaberite je kada |
|---|---|---|---|
| **Foundry Agent Service&#58; agent s upitom** | Model, upute i podržani alati, spremljeni kao verzionirana konfiguracija | Foundry pokreće agenta i koordinira njegov model i alate; pozivate ga putem Responses API&#45;ja | Upute i podržani alati dostatni su za zadatak, bez prilagođenog koda za izvođenje |
| **Foundry Agent Service&#58; agent s upitom koji se temelji na glasu** | Konfiguracija glasovnog agenta | Foundry upravlja orkestracijom; klijenti se povezuju putem Voice Livea | Potreban vam je glasovni razgovor u stvarnom vremenu bez hostanja glasovne orkestracije |
| **Foundry Agent Service&#58; hostani agent** | Vaš kod i okvir, zapakirani kao spremnik | Vi upravljate logikom aplikacije; Foundry osigurava krajnju točku, identitet, skaliranje, sesije i praćenje | Potrebni su vam prilagođena orkestracija, posrednički sloj, stanje, grananje, ljudska odobrenja ili tijekovi rada s više agenata |
| **Microsoft 365 Copilot&#58; deklarativni agent** | Upute, znanje i radnje | Copilot osigurava orkestrator i modele, bez dodatnog hostanja mehanizma | Želite proširiti Copilot unutar njegove postojeće orkestracije i kontrola za Microsoft 365 |
| **Microsoft 365 Copilot&#58; agent s prilagođenim mehanizmom** | Vaši modeli i orkestracija | Vi upravljate mehanizmom i organizirate njegovo hostanje izvan okruženja Microsoft 365 | Potrebni su vam složeni ili autonomni tijekovi rada ili suradnja između agenata |

U ovom se tečaju koristi **Microsoft Foundry**. Hostani agent može koristiti Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ili neki drugi okvir; spremnik je granica implementacije,
a ne zahtjev za korištenjem određene biblioteke za orkestraciju&#46; Otpornost hostanih agenata na dugotrajne procese
postala je općenito dostupna **28&#46; listopada 2026&#46;**. Ta dostupnost ne čini svaku
aplikaciju automatski otpornom&#58; u dizajn uključite oporavak i obradu dupliciranih radnji&#46;

Izravno pozivanje **Responses API&#45;ja** druga je mogućnost kada vaša aplikacija upravlja definicijom
i ne treba spremljeni resurs agenta&#46; Nemojte zamijeniti taj obrazac s implementacijom
verzioniranog agenta s upitom ili hostane aplikacije&#46; Deklarativni tijekovi rada u Foundryju (u pretpregledu) ukinuti su
1&#46; prosinca **2026&#46;**; za nove prilagođene tijekove rada koristite orkestraciju temeljenu na kodu uz Microsoft
Agent Framework u hostanom agentu&#46;

### Promatrajte Microsoft Copilot harness kao odabir okruženja izvođenja

Microsoftov **Copilot harness** osigurava petlju agenta kojom upravlja Microsoft&#46; Odabire korake kako
posao napreduje, poziva alate, primjenjuje višekratno upotrebljive vještine, radi s datotekama u izoliranom okruženju i
delegira ograničene zadatke ugrađenim podagentima&#46; To nije četvrta vrsta agenta u Foundryju&#46;

U Foundryju je harness ušao u **javni pretpregled 28&#46; listopada 2026&#46;**. Odaberite ga za
**agenta s upitom** kojem je potreban višekoračni rad s alatima, vještinama, datotekama ili naredbama, a da vaš
tim ne mora upravljati petljom&#46; Resurs ostaje agent s upitom, a poziva se putem njegove posebne krajnje točke
Responses API&#45;ja&#46; Njegove mogućnosti uključuju alate za datotečni sustav, ljusku, dohvaćanje s weba i podagente,
vještine zapakirane u `SKILL.md` mape te kompatibilne MCP alate&#46; Svaki razgovor ima
zaseban radni prostor u izoliranom okruženju&#46;

> **Ključna napomena:** U Foundryju odaberite Microsoft Copilot harness **(u pretpregledu)** samo prilikom
> stvaranja agenta; promjena postojećeg agenta nije podržana&#46; Korištenje vlastitog modela nije
> podržano u ovom okruženju izvođenja&#46; Microsoft ne preporučuje pretpregled za produkcijska opterećenja&#46;

Usporedite dva okruženja izvođenja u [laboratoriju spremljenih agenata](../lesson-2-agent-development/saved-agents/README.md):
najprije zatražite od zadanog agenta s upitom popis za provjeru, a zatim od harness agenta tražite da ga spremi i pročita u sljedećoj poruci&#46;

Copilot Studio također nudi Microsoft Copilot harness uz standardni harness&#46;
Izrada prirodnim jezikom **(u pretpregledu)** zamjenjuje izričito definiranje tema; vještine zamjenjuju
alate za upite, a kuke zamjenjuju teme za ponašanje tijekom životnog ciklusa&#46; Uključuje izvorne alate Code
Interpreter i memoriju **(u pretpregledu)**, uz naplatu prema potrošnji u obliku **Copilot Credits**.
Pretpregled nadogradnje u **(Studiju)** može stvoriti novi agent s harnessom iz standardnog agenta; nemojte
pretpostaviti da se ograničenja odabira u Foundryju jednako primjenjuju na svim platformama&#46;

### Odvojite produkcijske odluke

Odaberite petlju kojom upravlja Microsoft kada su podržane mogućnosti dostatne&#46; Odaberite hostanog agenta
kada trebate upravljati okvirom, orkestracijom, posredničkim slojem, ovisnostima ili modelom procesa&#46;
U oba slučaja prije implementacije provjerite identitete, dopuštenja alata, granice odobravanja, praćenje i troškove&#46;
Upravljano okruženje izvođenja ne oslobađa vas odgovornosti za radnje vaših alata&#46;

Za korisnike Microsofta 365 deklarativni agenti nasljeđuju sigurnosne kontrole, kontrole usklađenosti i
kontrole odgovorne umjetne inteligencije za Microsoft 365&#46; Agenti s prilagođenim mehanizmom daju vam kontrolu, ali odgovornost za sigurnost
i usklađenost vašeg mehanizma ostaje na vama&#46; Agente u Foundryju moguće je objaviti i u okruženjima Microsoft
Teams i Microsoft 365 Copilot&#58; mjesto na kojem se korisnici susreću s agentom ne određuje tko upravlja njegovim mehanizmom&#46;

> **Ključna napomena:** Želite li da Microsoft pokreće petlju odlučivanja? Odaberite deklarativnog agenta ili agenta s upitom u Foundryju; razmotrite
> Copilot harness **(u pretpregledu)** u Foundryju tek nakon što prihvatite njegove uvjete
> pretpregleda&#46; Trebate li upravljati tom petljom? Odaberite agenta s prilagođenim mehanizmom ili hostanog agenta u Foundryju&#46;

### Zašto se u ovom tečaju koristi hostani agent

Vaš agent za uvođenje razvojnih inženjera u posao obuhvaća odgovornosti **pretraživanja zaposlenika**, **preporuke zadataka** i
**pomoćnika za kodiranje&#46; Microsoft Agent Framework omogućuje vam da upravljate njihovim usmjeravanjem,** predajom kontrole i orkestracijom više agenata umjesto da ovisite o fiksnoj upravljanoj petlji&#46;
Zato **se u lekciji 4 implementira hostani agent
Ta implementacija namjerno započinje s jednim agentom koji koristi alate i pokriva pretraživanje zaposlenika, učenje i kodiranje, a ne cijeli tijek rada sa specijaliziranim agentima; lekcije 2–3.** podučavaju predaju kontrole, a lekcija 7 dodaje umrežene ravnopravne agente&#46; Hostani agent omogućuje taj put prema prilagođenoj
orkestraciji, bez potrebe da sami upravljate infrastrukturom za hosting&#46;
i
sami upravljate infrastrukturom za hosting&#46;

## Naš primjer upotrebe AI agenta

![Što izrađujemo?](../../../translated_images/hr/what-are-we-building.1ff3b9a752eb8570.webp)

U ovom ćemo tečaju izraditi aplikaciju AI agenta koja novim razvojnim inženjerima pomaže u uvođenju u naš tim za razvoj AI agenata!

Prije nego što počnemo s razvojem, prvi korak u izradi uspješne aplikacije AI agenta jest definirati jasne scenarije koji opisuju kako očekujemo da će korisnici raditi s našim AI agentima&#46;

Za ovu ćemo aplikaciju obraditi sljedeće scenarije&#58;

**Scenarij 1**:  Novi zaposlenik pridružuje se našoj organizaciji i želi saznati više o timu kojem se pridružio te kako se povezati s njegovim članovima&#46;

**Scenarij 2:** Novi zaposlenik želi znati koji bi mu bio najbolji prvi zadatak&#46;

**Scenarij 3:** Novi zaposlenik želi prikupiti resurse za učenje i primjere koda koji će mu pomoći da počne raditi na tom zadatku&#46;

## Utvrđivanje alata i usluga

Sada kada smo osmislili ove scenarije, sljedeći je korak povezati ih s alatima i uslugama koje će našim AI agentima trebati za izvršavanje tih zadataka&#46;

Taj se postupak naziva inženjering konteksta jer ćemo se usredotočiti na to da naši AI agenti imaju pravi kontekst u pravo vrijeme za izvršavanje zadataka&#46;

Obradimo svaki scenarij zasebno i primijenimo dobar agentni dizajn tako da navedemo zadatak, alate i željene ishode za svakog agenta&#46;

![Dizajn agenta](../../../translated_images/hr/agent-design.07edb7ae37f47803.webp)

### Scenarij 1 – Agent za pretraživanje zaposlenika

**Zadatak** &#45;   Odgovarati na pitanja o zaposlenicima u organizaciji, primjerice o datumu početka rada, trenutačnom timu, lokaciji i posljednjem radnom mjestu&#46;

**Alati** &#45; Skladište podataka s popisom trenutačnih zaposlenika i organizacijskim grafikonom

**Ishodi** &#45; Mogućnost dohvaćanja informacija iz skladišta podataka radi odgovaranja na opća pitanja o organizaciji i konkretna pitanja o zaposlenicima&#46;

### Scenarij 2 – Agent za preporučivanje zadataka

**Zadatak** &#45; Na temelju iskustva novog zaposlenika u razvoju predložiti 1–3 problema na kojima može raditi&#46;

**Alati** &#45; GitHub MCP Server za dohvaćanje otvorenih problema i izradu profila razvojnog inženjera

**Ishodi** &#45; Povezati nedavne vidljive doprinose razvojnog inženjera s otvorenim problemima u repozitoriju koji navede&#46; Ako je dostupna povijest prekratka za davanje preporuke, objasniti što nedostaje&#46;

### Scenarij 3 – Agent pomoćnika za kodiranje

**Zadatak** &#45; Na temelju otvorenih problema koje je preporučio agent „za preporučivanje zadataka”, istražiti i ponuditi resurse te izraditi isječke koda koji će pomoći zaposleniku&#46;

**Alati** &#45; Microsoft Learn MCP za pronalaženje resursa; model za kodiranje za izradu prilagođenih isječaka koda&#46;

**Ishodi** &#45; Ako zatražite dodatnu pomoć pri kodiranju, tijek rada koristi Microsoft Learn MCP za
pronalaženje resursa, a zatim predaje zadatak agentu za kodiranje da izradi isječke s objašnjenjima&#46;
Isporučeni primjer za kodiranje generira kod modelom; ne pokreće taj kod u okruženju Code
Interpreter.

## Arhitektura naše aplikacije s agentima

Sada kada smo definirali svakog agenta, izradimo arhitekturni dijagram koji će nam pomoći razumjeti kako će agenti surađivati ili raditi zasebno, ovisno o zadatku&#58;

![Arhitektura agenata](../../../translated_images/hr/agent-architecture.4fd5efa371e77a3c.webp)

U lekciji 2 GitHubov preporučitelj zadataka radi zasebno&#46; Kopirajte preporučeni problem u tijek rada za uvođenje u posao ako želite pomoć pri istraživanju ili kodiranju&#46; Sam tijek rada usmjerava zadatke između stručnjaka za zaposlenike, učenje i kodiranje&#46;

## Sljedeći koraci

Sada kada smo osmislili svakog agenta i naš sustav agenata, prijeđimo na sljedeću lekciju, u kojoj ćemo razviti svakog od tih agenata!

## Resursi

- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti s upitom u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korištenje Microsoft Copilot harness s agentima s upitom (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harness i otpornost hostanih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti u Copilot Studiju koje pokreće Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija okvira Microsoft Agent Framework s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ukidanje deklarativnih tijekova rada u Foundryju i migracija](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Otpornost hostanih agenata za dugotrajne procese](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Sljedeće:** [Lekcija 2 — Razvoj agenata](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->