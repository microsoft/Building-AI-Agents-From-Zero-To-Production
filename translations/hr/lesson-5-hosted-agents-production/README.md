# Lekcija 5: Produkcijski hostani agenti — pohrana, memorija i upravljanje

U [Lekciji 4](../lesson-4-agentdeployment/README.md) implementirali ste Developer Onboarding
agenta kao **hostanog agenta u Microsoft Foundryju** i postavili ChatKit sučelje ispred njega. Ta
je lekcija odgovorila na pitanje *"kako isporučiti agenta?"*. Ova lekcija odgovara na pitanja koja slijede
u poduzeću: **Gdje se pohranjuju podaci mog agenta? Tko njima upravlja? Kako ispuniti zahtjeve za usklađenost,
umrežavanje i upravljanje?**

Najvažnija pojedinačna ideja u ovoj lekciji jest razlika između **hostanog agenta** i
**domaćina mogućnosti** — dva koncepta koja je lako zamijeniti, ali rješavaju posve različite
probleme.

## Ciljevi učenja

Do kraja ove lekcije moći ćete:

- Objasniti što vam **hostani agent** omogućuje (izvršavanje kojim upravlja Microsoft) i što **ne**.
- Odabrati tko upravlja orkestracijom: agent s upitom, pregledni **(Microsoft Copilotov orkestrator)** u
  Foundryju ili vaš kod hostanog agenta.
- Objasniti što je **domaćin mogućnosti** i kada vam je točno potreban.
- Odabrati između **osnovnog postavljanja agenta** (pohrana kojom upravlja Microsoft) i **standardnog postavljanja agenta**
  (vlastiti resursi Azurea).
- Razumjeti kako se **povijest razgovora, prijenosi datoteka i vektorske pohrane** trajno pohranjuju te kako
  ih preusmjeriti u vlastiti Azure Cosmos DB, Azure Storage i Azure AI Search.
- Primijeniti kontrole upravljanja: suverenitet podataka, privatno umrežavanje i **odobravanje alata Hosted MCP**.

---

## Preduvjeti

1. Dovršena [Lekcija 4](../lesson-4-agentdeployment/README.md) — implementirali ste hostanog agenta.
2. Projekt **Microsoft Foundry** i Azure račun s dopuštenjem za stvaranje resursa
   (Cosmos DB, Storage, Azure AI Search) i dodjeljivanje uloga u pretplati/i grupi resursa.
3. **Azure CLI** autentificiran: `az login` (i `az account set --subscription <id>` ako imate
   više od jedne pretplate).
4. Ako slijedite neobavezni postupak dodjele resursa, **Azure CLI s Bicepom** i kvotu za
   odabrani model, SKU i regiju. Za ovu lekciju nije potrebna instalacija Python paketa.

> Ova je lekcija uglavnom konceptualna i usmjerena na upravljačku ravninu. Možete je pročitati cijelu bez
> dodjele resursa, a zatim izvesti praktične vježbe kad budete spremni konfigurirati
> standardno postavljanje.

---

## 1. Hostani agenti: čime Foundry upravlja umjesto vas

A **hostani agent** agent je čije je *okruženje za izvršavanje* u potpunosti pod Microsoftovim upravljanjem
Foundry Agent Service. Kada implementirate hostanog agenta (kao što ste učinili u Lekciji 4), Foundry pruža:

- **Računalne resurse** — okruženje za izvršavanje koda i alata vašeg agenta.
- **Veličina računalnih resursa** — Foundry upravlja dodjelom sandboxova; postavka iz Lekcije 4 `azure.yaml` zahtijeva
  procesor i memoriju za svaki sandbox.
- **Identitet** — upravljani identitet agenta koji mu omogućuje autentifikaciju u Azureu bez tajni.
- **Uočljivost** — praćenje i telemetriju (pogledajte odjeljak o uočljivosti u Lekciji 3).
- **Upravljanje sesijama** — platforma upravlja hostanim sesijama. Pozivatelji i dalje moraju identificirati
  razgovor, povezati odgovore ili poslati povijest potrebnu za sljedeći krug.

> **Ključna napomena:** Ne morate **konfigurirati** domaćina mogućnosti samo da biste *pokrenuli* hostanog
> agenta. Hostani agent odmah radi na infrastrukturi kojom upravlja Microsoft.

> **Mogućnost hostinga (pretpregled).** Foundry prema zadanim postavkama upravlja i računalnim resursima. Ako vaša
> organizacija mora pokretati radna opterećenja agenata unutar vlastitog Kubernetes okruženja, Foundry može hostati
> isti agent spremnika na **vlastitom AKS klasteru**. Time vi preuzimate upravljanje klasterom
> i dolazi do razlika u značajkama. Pogledajte [Lekciju 8](../lesson-8-hosted-agents-on-aks/README.md).

### Upravljanje implementiranim hostanim agentom

U direktoriju **s implementacijom** inicijaliziranom u Lekciji 4 pregledajte verziju i njezinu pozivnu
krajnju točku. `show` prikazuje je li verzija aktivna; `endpoint show` prikazuje kako joj klijenti mogu
pristupiti. Nijedna naredba ne šalje zahtjev modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Upotrijebite `agent_session_id` koji vraća naredba `create` za `SESSION_ID` u nastavku (Bash). Ova je sesija
sandbox izoliran od virtualnog stroja, **a ne** transkript. Obično se stvara pri prvom pozivu;
stvorite ga izričito ako prije prvog zahtjeva trebate pripremiti datoteku.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` oslobađa računalne resurse i čuva datoteke obične sesije; `delete` trajno
uklanja sesiju i njezine datoteke. Ni jedno nije zamjena za brisanje razgovora Responses.
Foundry skalira **po sesiji,**, a ne po replici: za alokaciju procesora i RAM-a iz Lekcije 4 naplaćuje se
svaki aktivni sandbox, uključujući vrijeme neaktivnosti do obustave. Prije odabira regije implementacije provjerite [regionalnu dostupnost i cijene
hostanih agenata](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
Za ovu vježbu nisu potrebne nikakve zastavice za pretpregled.
Za automatsko pozivanje agenta prema rasporedu ili događaju pogledajte [Lekciju 10: rutine](../lesson-10-routines/README.md) (pretpregled).
Za provjere zahtjeva za spajanje, testove osnovne funkcionalnosti, postupnu implementaciju i promicanje pogledajte
[Lekciju 13: CI/i CD za agente](../lesson-13-agent-cicd/README.md).

---

## 2. Hostani agent, agent s upitom ili Copilotov orkestrator?

U [Lekciji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)odabrali ste vrstu agenta
prije odabira pojedinosti implementacije. A **hostani agent** odnosi se na *mjesto izvođenja agenta,*, no
odabir vrste i okruženja za izvršavanje također određuje **tko upravlja orkestracijom**. Hosting u Foundryju
ne znači da Foundry određuje tijek upravljanja u vašem kodu.

| Odabir u Foundryju | Tko upravlja orkestracijom? | Što održavate | Odaberite ga kada |
|---|---|---|---|
| **Agent s upitom** | Foundry koordinira konfigurirani model i podržane alate | Definiciju s verzijama: model, upute i alati | Zadatak se može riješiti konfiguracijom |
| **Agent s upitom uz Microsoft Copilotov orkestrator (pretpregled)** | Microsoft upravlja petljom, alatima, vještinama, radnim prostorom sandboxa i ugrađenim delegiranjem podagentima | Definiciju agenta s upitom te pregledane alate i vještine | Potrebni su vam višekoračni rad s alatima, vještinama, datotekama ili naredbama bez upravljanja okruženjem za izvršavanje |
| **Hostani agent** | Vi upravljate okvirom i tijekom upravljanja aplikacijom; Foundry upravlja hostingom | Kod, spremnik, ovisnosti, međuoprema i ponašanje pri oporavku | Potrebni su vam prilagođeno stanje, grananje, ljudska odobrenja, predaje ili orkestracija više agenata |

Orkestrator je **odabir okruženja za izvršavanje agenta s upitom,**, a ne druga vrsta agenta. Agenti s upitom
s orkestratorom ili bez njega pozivaju se putem API-ja Responses. Odaberite hostanog agenta ako
trebate promijeniti okvir, ovisnosti ili model procesa, umjesto konfigurirati
upravljanu petlju. Otpornost na dugotrajno izvođenje hostanih agenata postala je općenito dostupna
**28. listopada 2026.**; Aplikacija i dalje treba kontrolne točke i zaštitu od dupliciranih radnji.
Ne omogućuje se samo zadržavanjem razgovora.

> **Ključna napomena:** Microsoft Copilotov orkestrator u Foundryju je u **(pretpregledu)**. Odaberite ga samo pri
> stvaranju agenta; prebacivanje postojećeg agenta nije podržano. Korištenje vlastitog modela nije
> podržano, a Microsoft ne preporučuje ovo okruženje za izvršavanje u pretpregledu za produkcijska radna opterećenja.

Odluku o podacima razmotrite zasebno. **Domaćini mogućnosti** i dalje određuju gdje se pohranjuju podržani podaci Agent Servicea,
neovisno o odabranoj vrsti agenta; oni ne odabiru mehanizam orkestracije.
Radni prostor razgovora orkestratora nije zamjena za trajnu pohranu rezultata, a
domaćin mogućnosti nije prekidač za preusmjeravanje svake datoteke sandboxa ili podataka vanjskih alata.
Pregledajte granicu pohrane i odobravanja za svaku povezanu uslugu.

Copilot Studio uz svoj standardni orkestrator nudi i Microsoft Copilotov orkestrator.
Njegovo stvaranje na prirodnom jeziku, **(pretpregledne)**, vještine, kuke, izvorni Interpreter koda i memorija
**(u pretpregledu)** imaju vlastitu podršku i naplatu prema potrošnji u Copilot Creditsima.
Nadogradnja u Studiju **(u pretpregledu)** stvara novog agenta s orkestratorom iz standardnog agenta, umjesto da
prebaci postojeći agent na mjestu.
Nemojte prenositi ograničenja pretpregleda ni pretpostavke o naplati iz Foundryja na drugu platformu.

---

## 3. Hostani agenti i domaćini mogućnosti

**Hostani agenti i domaćini mogućnosti rješavaju različite probleme.**

**Hostani agenti** pružaju okruženje za izvršavanje kojim upravlja Microsoft, uključujući računalne resurse, skaliranje,
identitet, uočljivost i upravljanje sesijama. Domaćini mogućnosti **vam nisu** potrebni samo za pokretanje
hostanog agenta.

**Domaćini mogućnosti** potrebni su samo ako želite da Agent Service upotrebljava resurse **u vlasništvu korisnika
umjesto** pohrane kojom upravlja Microsoft. Ako vam odgovaraju zadane postavke za
pohranu kojom upravlja Microsoft, vektorsko pretraživanje i trajnu pohranu razgovora, **nije potrebna konfiguracija
domaćina mogućnosti.**

Ako vaša organizacija zahtijeva **suverenitet podataka, kontrole usklađenosti ili pohranu u vlastitim resursima
Azure Cosmos DB, računu Azure Storage i usluzi Azure AI Search,**, onda
konfigurirajte domaćine mogućnosti za povezivanje Agent Servicea s tim resursima.
Umrežavanje odaberite zasebno: privatno umrežavanje podržano je uz osnovno i standardno postavljanje,
uz zadovoljavanje [zahtjeva za umrežavanje](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Ukratko:

> Hostani **agent** odnosi se na *mjesto izvođenja agenta.*. Domaćin **mogućnosti** odnosi se na *mjesto pohrane
> podataka agenta.*.

| Pitanje | Hostani agent | Domaćin mogućnosti |
|---------|--------------|-----------------|
| Računalni resursi, / skaliranje, / identitet | ✅ Omogućeno | — |
| Uočljivost, / praćenje | ✅ Omogućeno | — |
| Upravljanje sesijama razgovora i niti | ✅ Omogućeno | Preusmjerava *mjesto pohrane* |
| Mjesto pohrane povijesti razgovora | Microsoft upravlja po zadanim postavkama | Vaš Azure Cosmos DB |
| Mjesto pohrane prenesenih datoteka | Microsoft upravlja po zadanim postavkama | Vaš račun Azure Storage |
| Mjesto pohrane vektorskih ugradnji | Microsoft upravlja po zadanim postavkama | Vaš Azure AI Search |
| Potrebno za pokretanje agenta? | Samo ako odaberete vrstu hostanog agenta | ❌ Ne — nije obavezno |
| Potrebno za suverenitet podataka / Vlastita pohrana? | ❌ Nije dovoljno samo po sebi | ✅ Da |

---

## 4. Osnovno i standardno postavljanje agenta

Foundry dvije konfiguracije podataka naziva **osnovnim** i **standardnim** postavljanjem agenta.

```mermaid
flowchart TD
    Q{"Do you need supported agent data<br/>stored in your own Azure resources?"}
    Q -->|No| BASIC
    Q -->|Yes| STD

    subgraph BASIC["Basic agent setup (default)"]
        A1["Hosted Agent"]
        A1 --> M1["Microsoft-managed<br/>conversation storage"]
        A1 --> M2["Microsoft-managed<br/>file storage"]
        A1 --> M3["Microsoft-managed<br/>vector search"]
    end

    subgraph STD["Standard agent setup (Capability Hosts)"]
        B1["Hosted Agent"]
        B1 --> C1["Your Azure Cosmos DB<br/>(threadStorageConnections)"]
        B1 --> C2["Your Azure Storage Account<br/>(storageConnections)"]
        B1 --> C3["Your Azure AI Search<br/>(vectorStoreConnections)"]
    end
```

### Kada ostati pri osnovnom postavljanju (bez domaćina mogućnosti)

- Razvoj, izrada prototipova i testiranje.
- Interni alati za koje pohrana pod Microsoftovim upravljanjem zadovoljava pravila vaše organizacije za obradu podataka.
- Želite najbrži put do funkcionalnog agenta uz najmanju količinu infrastrukture.

### Kada vam je potrebno standardno postavljanje (domaćini mogućnosti)

- **Suverenitet podataka** — podržani podaci Agent Servicea moraju ostati u vašoj pretplati na Azure/i regiji.
- **Sigurnosne kontrole** — morate upotrebljavati vlastite račune za pohranu, baze podataka i usluge pretraživanja.
- **Usklađenost** — imate regulatorne ili organizacijske zahtjeve u pogledu mjesta pohrane podataka.

Samo po sebi privatno umrežavanje ne zahtijeva standardno postavljanje. I osnovno i standardno postavljanje podržavaju
vlastite virtualne mreže; standardno postavljanje dodatno smješta podržane podatke agenta u vaše resurse.

> **Microsoftova preporuka:** upotrijebite *zasebne* račune Foundryja i/projekte za standardno i
> osnovno postavljanje. Postojeće definicije agenata, datoteke, razgovori i vektorske pohrane **ne
> migriraju se** pri promjeni pohrane. Nemojte eksperimentirati u projektu iz Lekcije 4 koji upotrebljavate.

---

## 5. Kako funkcioniraju domaćini mogućnosti

Domaćin **mogućnosti** podresurs je koji konfigurirate u **dva opsega:**: na razini računa **Foundryja**
i na razini projekta **Foundryja.**. On govori Agent Serviceu gdje pohraniti i obraditi podatke agenta:
povijest razgovora, prenesene datoteke i vektorske pohrane.

Najvažnija su dva pravila:

1. **Račun prije projekta.** Ne možete stvoriti domaćina mogućnosti za projekt ako već ne postoji
   domaćin mogućnosti na razini računa.
2. **Konfiguracija se ne nasljeđuje.** Domaćin mogućnosti **projekta** onaj je koji Agent Service
   zapravo čita kako bi odredio koji će resursi za pohranu/razgovora/i vektora upotrijebiti. Veze na razini računa
   su *automatski* dostupne projektu — domaćin mogućnosti projekta mora ih
   izričito referencirati.

### Veze potrebne za standardno postavljanje

Domaćini mogućnosti referenciraju **veze** (stvorene na razini računa ili/projekta u vašem Foundryju) koje upućuju na
vaše resurse Azurea:

| Svojstvo domaćina mogućnosti | Što pohranjuje | Vaš resurs Azurea |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definicije agenata i povijest razgovora | Azure Cosmos DB |
| `storageConnections` | Prenesene datoteke / pohrana blobova | Račun Azure Storage |
| `vectorStoreConnections` | Vektorske ugradnje za dohvaćanje/pretraživanje | Azure AI Search |
| `aiServicesConnections` *(neobavezno)* | Vlastite implementacije modela | Azure OpenAI |

Svaka veza mora imati `authType`, `category`, `target` (krajnju točku usluge **URL**, a ne
ID resursa), i `metadata.ResourceId` (popunjen puni ID resursa Azurea) , inače Agent Service
ne može razriješiti resurs tijekom izvođenja.

### Konfiguriranje domaćina mogućnosti (u upravljačkoj ravnini)

Za novo testno okruženje upotrijebite Microsoftov predložak Bicepa za [standardno postavljanje](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
On dodjeljuje resurse uslugama pohrane ili se s njima povezuje, konfigurira veze i dodjele uloga
te stvara domaćine mogućnosti pravilnim redoslijedom. Prije implementacije pregledajte parametre predloška **i**
odaberite podržanu `gpt-5.1` verziju modela i kapacitet za svoju regiju, umjesto da
prihvatite zadani model, te pregledajte neobavezne resurse telemetrije. To može izazvati troškove
čak i ako nitko ne pozove agenta. Upotrijebite postavljanje za [privatnu mrežu](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
umjesto predloška za javnu mrežu kada je to potrebno.

Sljedeći **Azure Resource Manager** zahtjevi prikazuju samo dva resursa za hostiranje mogućnosti
ne **stvaraju** prateće servise, dozvole ni veze. Najprije
stvorite **račun** Capability Host i pričekajte uspješno dodjeljivanje:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Zatim stvorite **projektni** Capability Host koji upućuje na vaše veze:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/projects/{project}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": {
    "capabilityHostKind": "Agents",
    "threadStorageConnections": ["my-cosmosdb-connection"],
    "vectorStoreConnections":  ["my-ai-search-connection"],
    "storageConnections":      ["my-storage-connection"]
  }
}
```

> **Ograničenja koja treba imati na umu:**
> - **Jedan Capability Host po opsegu.** Drugi na istom opsegu vraća `409 Conflict`.
> - **Nema ažuriranja.** Da biste promijenili konfiguraciju, morate **izbrisati i ponovno stvoriti** Capability Host.
> - **Brisanje je destruktivno.** Brisanjem Capability Hosta agentima se ukida pristup datotekama,
>   razgovorima i vektorskim spremištima na koja je upućivao.

### Provjerite radi li

Nakon konfiguracije pokrenite probni razgovor i potvrdite sljedeće:

- Razgovori se pojavljuju u **vašem Azure Cosmos DB-u**.
- Prenesene datoteke pojavljuju se u **vašem Azure Storage računu**.
- Vektorski podaci pojavljuju se u **vašem Azure AI Search indeksu**.

---

## 6. Upravljanje memorijom i kontekstom

„Upravljanje sesijama” (značajka je Hosted Agenta) a „mjesto pohrane dretvi” (značajka je Capability Host
kombiniraju se kako bi vaš agent dobio) memoriju **memoriju**:

- Foundryjev **razgovor** sadrži poredane stavke razgovora. Alternativno, Responses API može
  povezati pozive putem `previous_response_id`, kao u testovima osnovne funkcionalnosti iz lekcije 4. To nije
  isto što i pohrana proizvoljnog stanja procesa ili pamćenje svih prethodnih razgovora.
- U **osnovnom postavljanju**, stanja dretve/razgovora pohranjuju se u pohranu kojom upravlja Microsoft.
- U **standardnom postavljanju**, to isto stanje pohranjuje se u **vaš Azure Cosmos DB** putem
  `threadStorageConnections` — čime se dobiva trajna, pretraživa povijest razgovora pod vašom kontrolom.

Dretva za **ChatKit** iz lekcije 4 zaseban je zapis u pozadinskoj SQLite bazi podataka. Njezine
nedavne stavke reproduciraju se pri sljedećem zahtjevu. Capability Host ne **premješta** tu
bazu podataka, tragove, MCP promet ni podatke vanjskih alata u Cosmos DB. Pri osmišljavanju pravila zadržavanja, pristupa i brisanja te kopije
uzmite zasebno u obzir.

**Dugoročna memorija (pretpregled).** Razgovor pamti jedan razgovor. Da biste pamtili korisnikove podatke
u odvojenim razgovorima, upotrijebite Foundryjevo spremište memorije, obrađeno u
[lekciji 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolni popis za upravljanje i sigurnost

Upotrijebite ovaj kontrolni popis pri prelasku s prototipa Hosted Agenta na produkciju:

- [ ] **Dokumentirajte vrstu agenta i odabir okruženja izvođenja;** nemojte u produkciju stavljati okruženja izvođenja u pretpregledu, kao što je
      Microsoft Copilot harness **(pretpregled)** u Foundryju.
- [ ] **Odlučite se za osnovno ili standardno postavljanje** pomoću pitanja iz odjeljka 4 — dokumentirajte odluku.
- [ ] **Suverenitet podataka:** ako je potreban, konfigurirajte Capability Hostove tako da se povijest razgovora
      (Cosmos DB), datoteke (Storage), a vektori (AI Search) zadržavaju u vašoj pretplati/i regiji.
- [ ] **Privatno umrežavanje:** odaberite podržanu konfiguraciju virtualne mreže BYO za osnovno ili
      standardno postavljanje te provjerite ovisnosti o odlaznom prometu, umjesto da pretpostavite kako sav promet alata ostaje
      unutar vaše mreže.
- [ ] **RBAC:** dodijelite najmanje potrebne ovlasti. Za stvaranje Capability Hostova potrebna je uloga **Contributor** na
      Foundry računu; za dodjelu pristupa vašim resursima Azure potrebna je uloga **User Access Administrator**
      ili **Owner**.
- [ ] **Upravljanje Hosted MCP alatima:** pregledajte svaki MCP poslužitelj koji vaš agent može pozvati i postavite način
      **odobravanja** (pogledajte odjeljak 8). Nikad nemojte izlagati produkcijskom agentu nepregledani vanjski alat.
- [ ] **Promatranje:** potvrdite da su praćenje/i telemetrija uključeni (u lekciji 3) kako biste mogli revidirati pozive alata.
- [ ] **Trošak:** Resursi BYO (Cosmos DB, AI Search, Storage) naplaćuju se na teret *vaše* pretplate —
      odredite im veličinu i pratite ih. Osnovno postavljanje objedinjuje pohranu u upravljanom servisu.

---

## 8. Hosted MCP alati i tijekovi rada za odobravanje

Agent za uvođenje razvojnih inženjera iz lekcije 4 već upotrebljava **Hosted MCP alat** —
[MCP poslužitelj Microsoft Learn](https://learn.microsoft.com/en-us/training/support/mcp) — dodan pomoću:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **Model Context Protocol (MCP)** otvoreni je standard koji agentu omogućuje otkrivanje i pozivanje
vanjskih alata putem ujednačenog sučelja. **Hosted MCP alati** omogućuju Foundryju pozivanje MCP poslužitelja u ime
agenta. U produkciji su važna dva mehanizma upravljanja:

- **`approval_mode`** — određuje mora li ljudski/pozivatelj odobriti svaki poziv alata.
  - `never_require` praktičan je za pouzdan poslužitelj samo za čitanje, kao što je Microsoft Learn.
  - Za poslužitelje koji mogu **pisati** ili pristupati osjetljivim sustavima, zahtijevajte odobrenje kako bi se poziv
    pregledao prije izvršavanja. To je vaš **tijek rada za odobravanje**.
- **Dopušteni popis poslužitelja** — povezujte se samo s MCP poslužiteljima koje ste pregledali i kojima vjerujete. MCP
  URL smatrajte svakom drugom produkcijskom ovisnošću.

> **Vježba osmišljavanja:** na papiru promijenite pravilo u `always_require`. Gdje biste prikazali
> naziv alata i argumente, autentificirali pregledavatelja te agentu poslali njegovo odobrenje ili odbijanje
> natrag? Tekstualni prilagodnik ChatKit iz lekcije 4 ne **implementira** taj povratni tijek;
> sama promjena oznake neće stvoriti korisničko sučelje za potvrdu.

---

## Što je provjereno

Provjereno 10. prosinca 2026. s verzijom `azd` 1.40.2 i `azure.ai.agents` 1.3.1 na privremenom
projektu Microsoft Foundry, uz agenta iz lekcije 4.

- **Izvršeno uživo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` i `delete --force`.
- **Izvršite uživo putem SDK-a, a ne CLI-ja:** stvaranje, popisivanje i prikaz sesije. Zbog latencije prijave na
  testnom računalu, odgovarajući pozivi `azd ai agent sessions create`, `list` i `show` povremeno nisu uspjeli, stoga
  točne naredbe u odjeljku [Upravljanje implementiranim Hosted Agentom](#operate-a-deployed-hosted-agent) nisu
  provjerene uživo za te tri podnaredbe (iako postoje u pomoći za CLI).
- **Nije izvršeno:** standardno postavljanje s Capability Hostovima (u odjeljcima 3 do 5), vlastita pohrana i
  kontrolni popis za upravljanje. Te odjeljke smatrajte smjernicama za dizajn, a prije pokretanja provjerite svaku naredbu na povezanoj stranici
  Learn u svom okruženju.

---

## Praktične vježbe

1. **Klasificirajte scenarij.** Za svaki od ovih scenarija odlučite se za *osnovno* ili *standardno* postavljanje i obrazložite odluku:
   (a) demonstracija na hackathonu, (b) pomoćnik za uvođenje u zdravstvenu ustanovu koji obrađuje osobne podatke, (c) interni
   bot za česta pitanja, (d) bankovni agent koji mora zadržati sve podatke unutar regije.
2. **Mapirajte pohranu.** Za agenta iz lekcije 4 navedite koje svojstvo Capability Hosta pohranjuje
   njegovu (a) povijest razgovora, (b) prenesen(e) datoteke zaposlenika, (c) vektorska ugrađivanja.
3. **Osmislite tijek rada za odobravanje.** Dodajte agentu hipotetski MCP alat „create Jira ticket”.
   Što biste `approval_mode` upotrijebili i zašto?
4. **Kompromis u pogledu troškova.** Napišite dvije ili tri rečenice o troškovnim implikacijama prelaska s osnovnog
   na standardno postavljanje za agenta s velikim prometom.
5. **Klasificirajte scenarij: prompt agent, prompt agent + Copilot harness ili Hosted Agent.**
   Odaberite za (a) bot za česta pitanja koji upotrebljava podržane alate za pretraživanje, (b) eksperiment koji je moguć samo u pretpregledu, a istražuje
   datoteke pomoću vještina i naredbi ljuske, i (c) produkcijski tijek rada za uvođenje s prilagođenim
   međuopremnikom, odobrenjima i specijalističkim predajama. Objasnite tko upravlja orkestracijom i zašto
   Microsoft Copilot harness **(u pretpregledu)** u Foundryju nije prikladan za produkciju.

---

## Resursi

- [Predložak Bicep za standardno postavljanje i preduvjeti](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hostovi — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardno postavljanje agenta (ugrađena spremnost za poduzeća)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Upotrijebite vlastite resurse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Postavite okruženje agenta (osnovno u odnosu na standardno)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Postavite privatno umrežavanje za Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Dodajte vezu projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [MCP poslužitelj Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenti u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Upotrijebite Microsoft Copilot harness s prompt agentima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harnessa i otpornost Hosted Agenta](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće Microsoft Copilot harness u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedite deklarativne agente i agente s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija Microsoft Agent Frameworka s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Otpornost dugotrajnih Hosted Agenta](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Mogućnosti umrežavanja za Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted Agent na vlastitom AKS klasteru (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — pogledajte [lekciju 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnessi u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Nadogradite na Microsoft Copilot harness u Copilot Studiju (pretpregled)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Čišćenje:** Ako ste dodijelili namjenski laboratorij, pregledajte njegove resurse i uklonite grupu resursa
laboratorija kada završite. Brisanjem samo agenta ne zaustavlja se naplata za njegove resurse BYO za
pretraživanje, bazu podataka, pohranu ili nadzor. Nemojte brisati zajedničke resurse.

**Prethodno:** [Lekcija 4 — Implementacija agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Sljedeće:** [Lekcija 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->