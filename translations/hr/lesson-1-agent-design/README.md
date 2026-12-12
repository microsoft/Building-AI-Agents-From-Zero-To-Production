# Lekcija 1: Dizajn AI agenata

U ovoj lekciji osmislit ćete asistenta za prvi tjedan rada razvojnog programera. Odabrat ćete vrstu agenta, odlučiti tko upravlja usmjeravanjem između specijalista te svakom zadatku uvođenja u posao pridružiti potrebne alate i podatke.

> **Prije nego što započnete tečaj.** Ova prva lekcija je konceptualna — nećete pokretati nikakav kod.
> Od [Lekcije 2](../lesson-2-agent-development/README.md) nadalje trebat će vam: **Azure
> pretplata** s pristupom usluzi **Microsoft Foundry**, implementirani **`gpt-5.1` model**
> (`gpt-5-codex` za zadatke programiranja), **Python 3.12+**, i **Azure CLI**
> (`az login`). Cijeli popis i poveznice potražite u odjeljku [Što vam je potrebno](../README.md#what-you-need) u README datoteci tečaja.
> popis i poveznice.

## Što su AI agenti?

![Što su AI agenti?](../../../translated_images/hr/what-are-ai-agents.47a544a1d03481ab.webp)

Agent koristi model i upute kako bi odlučio kako izvršiti zadatak. Na primjer, kada novi zaposlenik pita „Tko vodi moj tim?”, agent za zaposlenike trebao bi potražiti odgovor, a ne nagađati.

- **Model i upute:** Model tumači zahtjev, a upute objašnjavaju njegov zadatak i kada treba potražiti informacije u imeniku.
- **Alati:** Alat omogućuje agentu da učini nešto izvan mogućnosti samog modela, primjerice pretraži datoteku ili putem API-ja provjeri neriješene zadatke.
- **Stanje razgovora:** Stanje prenosi kontekst između poruka. Pamćenje informacija između zasebnih razgovora zahtijeva izričit dizajn pohrane i dohvaćanja; ono se ne odvija automatski.

## Odabir vrste agenta

Prije odabira alata odlučite kolikim dijelom agenta želite upravljati. Microsoft opisuje vrste
agenata unutar svake platforme, stoga agent temeljen na upitu u Foundryju i deklarativni agent Microsoft 365
nisu zamjenjivi nazivi. Započnite ovim pitanjem o produkciji: **tko upravlja orkestracijom
i okruženjem izvođenja — Microsoft ili vi?** Orkestracija je logika koja odabire sljedeći poziv modela,
alat, specijalista ili korak odobravanja. Ugošćivanje kojim upravlja Microsoft ne znači nužno da Microsoft upravlja tom
logikom: ugošćeni agent izvršava vaš kod na infrastrukturi kojom upravlja Foundry.

### Započnite s platformom i granicom odgovornosti

Ovim pregledom uskladite razinu kontrole sa svojim scenarijem uvođenja u posao, umjesto da
prema zadanim postavkama odaberete najfleksibilniju mogućnost.

| Platforma i mogućnost | Što vi osiguravate | Tko upravlja orkestracijom i izvršavanjem? | Odaberite je kada |
|---|---|---|---|
| **Foundry Agent Service: agent temeljen na upitu** | Model, upute i podržani alati, spremljeni kao konfiguracija s verzijama | Foundry pokreće agenta i koordinira njegov model i alate; pozivate ga putem Responses API-ja | Upute i podržani alati dovoljni su za zadatak, bez prilagođenog koda za okruženje izvođenja |
| **Foundry Agent Service: agent temeljen na glasovnom upitu** | Konfiguracija glasovnog agenta | Foundry upravlja orkestracijom; klijenti se povezuju putem usluge Voice Live | Potrebna vam je glasovna interakcija u stvarnom vremenu, bez ugošćivanja orkestracije glasa |
| **Foundry Agent Service: ugošćeni agent** | Vaš kod i okvir, zapakirani kao spremnik | Vi upravljate logikom aplikacije; Foundry osigurava krajnju točku, identitet, skaliranje, sesije i mogućnost praćenja | Potrebni su vam prilagođena orkestracija, međuoprema, stanje, grananje, ljudska odobrenja ili tijekovi rada s više agenata |
| **Microsoft 365 Copilot: deklarativni agent** | Upute, znanje i radnje | Copilot osigurava svoj orkestrator i modele, bez dodatnog ugošćivanja mehanizma | Želite proširiti Copilot unutar postojeće orkestracije i kontrola za Microsoft 365 |
| **Microsoft 365 Copilot: agent s prilagođenim mehanizmom** | Vaši modeli i orkestracija | Vi upravljate mehanizmom i organizirate ugošćivanje izvan okruženja Microsoft 365 | Potrebni su vam složeni ili autonomni tijekovi rada ili suradnja između agenata |

U ovom se tečaju koristi **Microsoft Foundry**. Ugošćeni agent može koristiti Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK ili neki drugi okvir; spremnik je granica implementacije,
a ne zahtjev za korištenjem određene biblioteke za orkestraciju. Otpornost ugošćenih agenata na dugotrajne zadatke postala je općenito dostupna
28. listopada 2026. **28. listopada 2026.**. Ta dostupnost ne znači da je svaka
aplikacija automatski otporna na pogreške: u dizajn uključite oporavak i obradu dupliciranih radnji.

Izravno pozivanje **Responses API-ja** druga je mogućnost kada vaša aplikacija upravlja definicijom i ne treba spremljeni resurs agenta.
Nemojte taj obrazac zamijeniti implementacijom agenta s verzioniranim upitom ili ugošćene aplikacije.
Deklarativni tijekovi rada Foundryja (u pretpregledu) ukinuti su
od **1. prosinca 2026.**; za nove prilagođene tijekove rada koristite orkestraciju temeljenu na kodu uz Microsoft
Agent Framework u ugošćenom agentu.

### Microsoft Copilot harness promatrajte kao izbor okruženja izvođenja

Microsoft **Copilot harness** osigurava petlju agenta kojom upravlja Microsoft. Odabire korake kako
rad napreduje, poziva alate, primjenjuje višekratno upotrebljive vještine, radi s datotekama u izoliranom okruženju i
delegira ograničene zadatke ugrađenim podagentima. To nije četvrta vrsta agenta u Foundryju.

U Foundryju je harness ušao u **javni pretpregled 28. listopada 2026.**. Odaberite ga za
**agenta temeljenog na upitu** kojemu su potrebni višekoračni rad s alatima, vještinama, datotekama ili naredbama, a da vaš
tim ne mora upravljati petljom. Resurs ostaje agent temeljen na upitu, koji se poziva putem svoje namjenske krajnje točke
Responses API-ja. Njegove mogućnosti uključuju alate za datotečni sustav, ljusku, dohvaćanje web-sadržaja i podagente,
vještine zapakirane u `SKILL.md` mape te kompatibilne alate MCP. Svaki razgovor ima
zaseban radni prostor u izoliranom okruženju.

> **Ključna napomena:** U Foundryju odaberite Microsoft Copilot harness **(u pretpregledu)** samo
> prilikom stvaranja agenta; nije podržano prebacivanje postojećeg agenta. Korištenje vlastitog modela nije
> podržano u ovom okruženju izvođenja. Microsoft ne preporučuje pretpregled za produkcijska opterećenja.

Usporedite dva okruženja izvođenja u [laboratorijskoj vježbi sa spremljenim agentom](../lesson-2-agent-development/saved-agents/README.md):
najprije zatražite od zadanog agenta temeljenog na upitu kontrolni popis, a zatim od harness agenta da ga spremi i pročita u sljedećem koraku.

Copilot Studio također nudi Microsoft Copilot harness uz svoj standardni harness.
Autoriranje prirodnim jezikom **(u pretpregledu)** zamjenjuje izričito autoriranje tema; vještine zamjenjuju
alate upita, a kuke zamjenjuju teme za ponašanje tijekom životnog ciklusa. Uključuje izvorni Code
Interpreter i memoriju **(u pretpregledu)**, uz naplatu prema potrošnji u okviru **Copilot Credits**.
Nadogradnja u **(pretpregledu)** Studija može stvoriti novog agenta s harnessom iz standardnog agenta; nemojte
pretpostaviti da se ograničenja odabira u Foundryju jednako primjenjuju na sve platforme.

### Odluke za produkciju razmatrajte zasebno

Odaberite petlju kojom upravlja Microsoft kada su podržane mogućnosti dovoljne. Odaberite ugošćenog agenta
kada želite upravljati okvirom, orkestracijom, međuopremom, ovisnostima ili modelom procesa.
U oba slučaja prije implementacije provjerite identitete, dozvole alata, granice odobravanja, praćenje i troškove.
Okruženje izvođenja kojim se upravlja ne oslobađa vas odgovornosti za postupke vaših alata.

Za korisnike Microsofta 365 deklarativni agenti nasljeđuju sigurnosne kontrole, kontrole usklađenosti i
kontrole odgovorne umjetne inteligencije okruženja Microsoft 365. Agenti s prilagođenim mehanizmom daju vam kontrolu, ali odgovornost za sigurnost
i usklađenost vašeg mehanizma ostaje na vama. Agenti Foundryja mogu se objaviti i u aplikacijama Microsoft
Teams i Microsoft 365 Copilot: mjesto na kojem se korisnici susreću s agentom ne određuje tko upravlja njegovim mehanizmom.

> **Ključna napomena:** Želite da Microsoft pokreće petlju odlučivanja? Odaberite deklarativni agent ili agenta temeljenog na upitu u Foundryju; razmotrite
> Copilot harness **(u pretpregledu)** u Foundryju tek nakon što prihvatite uvjete pretpregleda.
> Trebate upravljati tom petljom? Odaberite agenta s prilagođenim mehanizmom ili ugošćenog agenta u Foundryju.

### Zašto se u ovom tečaju koristi ugošćeni agent

Vaš agent za uvođenje razvojnih programera u posao obuhvaća odgovornosti za **pretraživanje zaposlenika**, **preporuku zadataka** i
**pomoć pri programiranju.** Microsoft Agent Framework omogućuje vam upravljanje njihovim usmjeravanjem,
predajom zadataka i orkestracijom više agenata, umjesto oslanjanja na fiksnu petlju kojom se upravlja. **Zato
se u Lekciji 4 implementira ugošćeni agent..** Ta implementacija namjerno započinje jednim agentom koji koristi alate za pretraživanje zaposlenika, učenje i programiranje, a ne cijelim tijekovima rada specijalista; u Lekcijama 2–3
obrađuje se predaja zadataka, a u Lekciji 7 dodaju se umreženi ravnopravni agenti. Ugošćeni agent omogućuje taj put do prilagođene
orkestracije, a da ne morate sami upravljati infrastrukturom za ugošćivanje.
—

## Naš slučaj upotrebe AI agenata

![Što izrađujemo?](../../../translated_images/hr/what-are-we-building.1ff3b9a752eb8570.webp)

U ovom ćemo tečaju izraditi aplikaciju AI agenta koja pomaže novim razvojnim programerima da se uključe u rad našeg tima za razvoj AI agenata.!

Prije početka razvoja prvi je korak u izradi uspješne aplikacije AI agenta definirati jasne scenarije koji opisuju kako očekujemo da naši korisnici rade s našim AI agentima.

Za ovu aplikaciju obradit ćemo sljedeće scenarije:

**Scenarij 1**:  Novi zaposlenik pridružuje se našoj organizaciji i želi saznati više o timu kojem se pridružio i kako stupiti u kontakt s članovima tima.

**Scenarij 2:** Novi zaposlenik želi znati koji bi mu zadatak bio najbolji za početak rada.

**Scenarij 3:** Novi zaposlenik želi prikupiti resurse za učenje i primjere koda koji će mu pomoći da počne raditi na tom zadatku.

## Određivanje potrebnih alata i usluga

Sada kada smo definirali scenarije, sljedeći je korak povezati ih s alatima i uslugama koje će naši AI agenti trebati da bi izvršili te zadatke.

Taj je postupak dio inženjerstva konteksta jer ćemo se usredotočiti na to da naši AI agenti imaju pravi kontekst u pravom trenutku za izvršavanje zadataka.

Obradimo svaki scenarij zasebno i primijenimo dobar dizajn agenata tako da navedemo zadatak, alate i željene ishode za svakog agenta.

![Dizajn agenata](../../../translated_images/hr/agent-design.07edb7ae37f47803.webp)

### Scenarij 1 – Agent za pretraživanje zaposlenika

**Zadatak** -   Odgovarati na pitanja o zaposlenicima organizacije, primjerice o datumu zaposlenja, trenutačnom timu, lokaciji i posljednjem radnom mjestu.

**Alati** - Spremište s popisom trenutačnih zaposlenika i organizacijskim dijagramom

**Ishodi** - Mogućnost dohvaćanja podataka iz spremišta radi odgovaranja na opća pitanja o organizaciji i konkretna pitanja o zaposlenicima.

### Scenarij 2 – Agent za preporuku zadataka

**Zadatak** - Na temelju iskustva novog zaposlenika u razvoju softvera predložiti 1–3 zadatka na kojima bi mogao raditi.

**Alati** - GitHub MCP Server za dohvaćanje otvorenih zadataka i izradu profila razvojnog programera

**Ishodi** - Povezati nedavne javno vidljive predaje koda razvojnog programera s otvorenim zadacima u repozitoriju koji navede. Ako je dostupna povijest prekratka za davanje preporuke, objasniti što nedostaje.

### Scenarij 3 – Agent za pomoć pri programiranju

**Zadatak** - Na temelju otvorenih zadataka koje je preporučio agent za preporuku zadataka istražiti i ponuditi resurse te izraditi isječke koda koji će pomoći zaposleniku.

**Alati** - Microsoft Learn MCP za pronalaženje resursa; model za programiranje za generiranje prilagođenih isječaka koda.

**Ishodi** - Ako zatražite dodatnu pomoć pri programiranju, tijek rada koristi Microsoft Learn MCP za
pronalaženje resursa, a zatim predaje zadatak agentu za programiranje koji generira isječke koda s objašnjenjima.
Isporučeni primjer za programiranje generira kod pomoću modela; taj se kod ne pokreće u okruženju
Code Interpreter.

## Arhitektura naše aplikacije agenata

Sada kada smo definirali svakog agenta, izradimo arhitektonski dijagram koji će nam pomoći razumjeti kako će svaki agent raditi zasebno i zajedno, ovisno o zadatku:

![Arhitektura agenata](../../../translated_images/hr/agent-architecture.4fd5efa371e77a3c.webp)

U Lekciji 2 preporučitelj zadataka za GitHub radi zasebno. Preporučeni zadatak kopirajte u tijek rada za uvođenje u posao ako želite pomoć u istraživanju ili programiranju. Sam tijek rada usmjerava zadatke između specijalista za zaposlenike, učenje i programiranje.

## Sljedeći koraci

Sada kada smo osmislili svakog agenta i naš sustav agenata, prijeđimo na sljedeću lekciju, u kojoj ćemo razviti svakog od tih agenata.!

## Resursi

- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agenti temeljeni na upitu u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Korištenje Microsoft Copilot harnessa s agentima temeljenima na upitu (u pretpregledu)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harnessa i otpornost ugošćenih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti u Copilot Studiju koje pokreće Microsoft Copilot harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ukidanje deklarativnih tijekova rada Foundryja i migracija](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Otpornost dugotrajnih ugošćenih agenata](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Sljedeće:** [Lekcija 2 — Razvoj agenata](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->