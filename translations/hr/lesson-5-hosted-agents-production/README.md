# Lekcija 5: hostirani agenti u produkciji — pohrana, memorija i upravljanje

U [Lekciji 4](../lesson-4-agentdeployment/README.md) implementirali ste Developer Onboarding
agenta kao **hostirani agent Microsoft Foundryja** i ispred njega postavili sučelje ChatKit. Ta je
lekcija odgovorila na pitanje *"kako isporučiti agenta?"*. Ova lekcija odgovara na pitanja koja slijede
u poslovnom okruženju: **Gdje se pohranjuju podaci mog agenta? Tko njima upravlja? Kako ispuniti zahtjeve za usklađenost,
umrežavanje i upravljanje?**

Najvažnija ideja u ovoj lekciji jest razlika između **hostiranog agenta** i
**Capability Hosta** — dva pojma koja je lako pobrkati, ali rješavaju potpuno različite
probleme.

## Ciljevi učenja

Do kraja ove lekcije moći ćete:

- Objasniti što vam pruža **hostirani agent** — (izvršavanje kojim upravlja Microsoft) — a što on **ne**.
- Odabrati tko upravlja orkestracijom: agent temeljen na promptu, predpregledni **(način)** u
  Foundryju ili vaš kod hostiranog agenta.
- Objasniti što je **Capability Host** i kada vam je to točno potrebno.
- Odabrati između **osnovne konfiguracije agenta** (s pohranom kojom upravlja Microsoft) i **standardne konfiguracije agenta**
  (s vlastitim Azure resursima).
- Razumjeti kako se **povijest razgovora, prenesene datoteke i vektorske pohrane** pohranjuju te kako ih
  preusmjeriti u vlastite Azure Cosmos DB, Azure Storage i Azure AI Search resurse.
- Primijeniti kontrole upravljanja: suverenitet podataka, privatno umrežavanje i **odobravanje alata Hosted MCP**.

---

## Preduvjeti

1. Završena [Lekcija 4](../lesson-4-agentdeployment/README.md) — implementirali ste hostiranog agenta.
2. Projekt **Microsoft Foundry** i Azure račun s dozvolom za stvaranje resursa
   (Cosmos DB, Storage, Azure AI Search) i dodjeljivanje uloga u pretplati/i grupi resursa.
3. **Azure CLI** s autentifikacijom: `az login` (i `az account set --subscription <id>` ako imate
   više od jedne pretplate).
4. Ako slijedite neobavezni postupak dodjele resursa, **Azure CLI s Bicepom** i kvotu za
   odabrani model, SKU i regiju. Za ovu lekciju nije potrebno instalirati Python pakete.

> Ova je lekcija uglavnom konceptualna i usredotočena na upravljačku ravninu. Možete je pročitati od početka do kraja bez
> dodjele resursa, a zatim upotrijebiti praktične vježbe kad budete spremni konfigurirati
> standardnu konfiguraciju.

---

## 1. Hostirani agenti: čime Foundry upravlja umjesto vas

Hostirani **agent** agent je čije je *okruženje za izvršavanje* u potpunosti pod Microsoftovim upravljanjem
Agent Servicea u Foundryju. Kada implementirate hostiranog agenta (kao što ste učinili u Lekciji 4), Foundry vam pruža:

- **Računalne resurse** — okruženje za izvođenje koda i alata vašeg agenta.
- **Veličinu računalnih resursa** — Foundry upravlja dodjelom izoliranih okruženja; zahtjevi iz Lekcije 4 `azure.yaml` određuju
  procesor i memoriju za svako izolirano okruženje.
- **Identitet** — upravljani identitet agenta, koji mu omogućuje autentifikaciju u Azureu bez tajni.
- **Promatranje** — praćenje i telemetriju (pogledajte odjeljak o promatranju u Lekciji 3).
- **Upravljanje sesijama** — platforma upravlja sesijama hostiranog agenta. Pozivatelji i dalje moraju odrediti
  razgovor, povezati odgovore ili poslati povijest potrebnu za sljedeći krug.

> **Ključna napomena:** Ne **morate** konfigurirati Capability Host samo da biste *pokrenuli* hostiranog
> agenta. Hostirani agent odmah radi na infrastrukturi kojom upravlja Microsoft.

> **Mogućnost hostiranja (u pretpregledu).** Foundry prema zadanim postavkama upravlja i računalnim resursima. Ako vaša
> organizacija mora pokretati radna opterećenja agenata unutar vlastitog Kubernetes okruženja, Foundry može hostirati
> isti kontejnerski agent na **AKS klasteru u vašem vlasništvu**. Time se upravljanje klasterom prepušta vama
> i postoje razlike u značajkama. Pogledajte [Lekciju 8](../lesson-8-hosted-agents-on-aks/README.md).

### Upravljanje implementiranim hostiranim agentom

U **direktoriju implementacije s inicijalizacijom** iz Lekcije 4 pregledajte verziju i njezinu pozivnu
krajnju točku. `show` prikazuje je li verzija aktivna; `endpoint show` prikazuje kako joj klijenti mogu
pristupiti. Nijedna naredba ne šalje zahtjev modelu.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Upotrijebite vrijednost `agent_session_id` koju vraća naredba `create` za `SESSION_ID` u nastavku (Bash). Ova je sesija
izolirano VM okruženje **a ne** transkript. Obično se stvara pri prvom pozivu;
izradite je izričito ako prije prvog zahtjeva trebate pripremiti datoteku.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` oslobađa aktivne računalne resurse i čuva datoteke obične sesije; `delete` trajno
uklanja sesiju i njezine datoteke. Nijedna od tih naredbi nije zamjena za brisanje razgovora Responses.
Foundry skalira **po sesiji**, a ne po replici: dodjela procesora i RAM-a iz Lekcije 4 naplaćuje se
za svako aktivno izolirano okruženje, uključujući vrijeme mirovanja do obustave. Provjerite [regionalnu
dostupnost i cijene hostiranih agenata](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
prije odabira regije implementacije. Za ovu vježbu nisu potrebne zastavice za pretpregled.
Da biste agenta automatski pozivali prema rasporedu ili događaju, pogledajte [Lekciju 10: rutine](../lesson-10-routines/README.md) (u pretpregledu).
Za kontrolne točke vrednovanja zahtjeva za spajanje, testove ispravnosti, postupno uvođenje i promicanje implementacije pogledajte
[Lekciju 13: CI/i CD za agente](../lesson-13-agent-cicd/README.md).

---

## 2. Hostirani agent, agent temeljen na promptu ili Copilotov upravljački okvir?

U [Lekciji 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), odabrali ste vrstu agenta
prije odabira pojedinosti implementacije. Hostirani **agent** odnosi se na *mjesto na kojem se agent izvršava*, ali
odabir vrste i okruženja za izvršavanje određuje i **tko upravlja orkestracijom**. To što Foundry hostira agenta ne znači da
Foundry određuje njegov tijek upravljanja.

| Odabir u Foundryju | Tko upravlja orkestracijom? | Što održavate | Odaberite ga kada |
|---|---|---|---|
| **Agent temeljen na promptu** | Foundry koordinira konfigurirani model i podržane alate | Definicija s verzijama: model, upute i alati | Konfiguracija je dovoljna za zadatak |
| **Agent temeljen na promptu s Microsoftovim Copilotovim upravljačkim okvirom (u pretpregledu)** | Microsoft upravlja petljom, alatima, vještinama, radnim prostorom izoliranog okruženja i ugrađenim delegiranjem podagenata | Definicija agenta temeljenog na promptu te pregledani alati i vještine | Potreban vam je višekoračni rad s alatima, vještinama, datotekama ili naredbama bez upravljanja okruženjem za izvršavanje |
| **Hostirani agent** | Vi upravljate okvirom i tijekovima upravljanja aplikacijom; Foundry upravlja hostiranjem | Kod, kontejner, ovisnosti, međuprogramska oprema i ponašanje pri oporavku | Potreban vam je prilagođeni sadržaj stanja, grananje, ljudska odobrenja, predaje ili orkestracija više agenata |

Upravljački okvir jest **odabir okruženja za izvršavanje agenta temeljenog na promptu**, a ne druga vrsta agenta. Pozivi agentima temeljenima na promptu
sa ili bez upravljačkog okvira upućuju se putem Responses API-ja. Odaberite hostiranog agenta ako
morate mijenjati okvir, ovisnosti ili model procesa, a ne konfigurirati
upravljanu petlju. Otpornost hostiranih agenata na dugotrajno izvršavanje postala je općenito dostupna 28.
**listopada 2026.**; aplikacija i dalje treba kontrolne točke i zaštitu od dupliciranih radnji.
Samo zadržavanje razgovora ne omogućuje tu mogućnost.

> **Ključna napomena:** Microsoftov Copilotov upravljački okvir u Foundryju nalazi se u **(pretpregledu)**. Odaberite ga samo prilikom
> stvaranja agenta; postojeći se agent ne može prebaciti. Upotreba vlastitog modela nije
> podržana, a Microsoft ne preporučuje ovo okruženje za izvršavanje u pretpregledu za produkcijska radna opterećenja.

Odluku o podacima donosite zasebno. **Capability Hostovi** i dalje određuju gdje se pohranjuju podržani podaci servisa Agent Service
, bez obzira na odabranu vrstu agenta; oni ne odabiru mehanizam orkestracije.
Radni prostor razgovora upravljačkog okvira nije zamjena za trajnu pohranu izlaza, a
Capability Host nije prekidač za preusmjeravanje svake datoteke izoliranog okruženja ili podataka vanjskog alata.
Pregledajte pohranu i granice odobravanja svake povezane usluge.

Copilot Studio uz svoj standardni upravljački okvir nudi i Microsoftov Copilotov upravljački okvir.
Njegovo stvaranje prirodnim jezikom **(u pretpregledu)**, vještine, kuke, izvorni Code Interpreter i memorija
**(u pretpregledu)** imaju vlastitu podršku i naplatu putem Copilot Creditsa na temelju potrošnje.
Nadogradnja u Studiju **(u pretpregledu)** stvara novog agenta s upravljačkim okvirom od standardnog agenta, umjesto da
izravno prebaci postojećeg agenta.
Ne prenosite ograničenja i pretpostavke o naplati Foundryjeva pretpregleda na drugu platformu.

---

## 3. Hostirani agenti i Capability Hostovi

**Hostirani agenti i Capability Hostovi rješavaju različite probleme.**

**Hostirani agenti** pružaju okruženje za izvršavanje kojim upravlja Microsoft, uključujući računalne resurse, skaliranje,
identitet, promatranje i upravljanje sesijama. Za pokretanje hostiranog agenta **ne** trebate Capability Hostove.
Hostirani agent.

**Capability Hostovi** potrebni su samo ako želite da Agent Service upotrebljava **resurse u
vlasništvu korisnika** umjesto pohrane kojom upravlja Microsoft. Ako vam odgovaraju zadana pohrana kojom upravlja Microsoft,
vektorsko pretraživanje i trajna pohrana razgovora, **konfiguracija Capability Hosta
nije potrebna.**

Ako vaša organizacija zahtijeva **suverenitet podataka, kontrole usklađenosti ili pohranu u vlastitim resursima
Azure Cosmos DB, Azure Storage Account i Azure AI Search**, onda
konfigurirajte Capability Hostove za povezivanje servisa Agent Service s tim resursima.
Umrežavanje odaberite zasebno: privatno umrežavanje podržano je u osnovnoj i standardnoj konfiguraciji,
uz poštivanje [zahtjeva za umrežavanje](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Ukratko:

> Hostirani **agent** odnosi se na *mjesto na kojem se agent izvršava*. Capability **Host** odnosi se na *mjesto na kojem se pohranjuju podaci
> agenta*.

| Tema | Hostirani agent | Capability Host |
|---------|--------------|-----------------|
| Računalni resursi / skaliranje / identitet | ✅ Omogućeno | — |
| Promatranje / praćenje | ✅ Omogućeno | — |
| Upravljanje sesijama razgovora i nizova | ✅ Omogućeno | Preusmjerava *mjesto pohrane* |
| Mjesto pohrane povijesti razgovora | Po zadanim postavkama pohrana kojom upravlja Microsoft | Vaš Azure Cosmos DB |
| Mjesto pohrane prenesenih datoteka | Po zadanim postavkama pohrana kojom upravlja Microsoft | Vaš Azure Storage Account |
| Mjesto pohrane vektorskih ugradnji | Po zadanim postavkama pohrana kojom upravlja Microsoft | Vaš Azure AI Search |
| Potreban za pokretanje agenta? | Samo ako odaberete vrstu hostiranog agenta | ❌ Ne — nije obavezno |
| Potreban za suverenitet podataka / Vlastita pohrana? | ❌ Nije dovoljno samo po sebi | ✅ Da |

---

## 4. Osnovna i standardna konfiguracija agenta

Foundry dvije konfiguracije podataka opisuje kao **osnovnu** i **standardnu** konfiguraciju agenta.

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

### Kada ostati pri osnovnoj konfiguraciji (bez Capability Hosta)

- Razvoj, izrada prototipova i testiranje.
- Interni alati za koje pohrana pod Microsoftovim upravljanjem zadovoljava vaša pravila rukovanja podacima.
- Želite najbrži put do funkcionalnog agenta uz najmanje infrastrukture.

### Kada vam je potrebna standardna konfiguracija (Capability Hostovi)

- **Suverenitet podataka** — podržani podaci servisa Agent Service moraju ostati u vašoj Azure pretplati/i regiji.
- **Sigurnosna kontrola** — morate upotrebljavati vlastite račune za pohranu, baze podataka i usluge pretraživanja.
- **Usklađenost** — imate regulatorne ili organizacijske zahtjeve o mjestu pohrane podataka.

Samo privatno umrežavanje ne zahtijeva standardnu konfiguraciju. I osnovna i standardna konfiguracija podržavaju
vlastite virtualne mreže; standardna konfiguracija uz to smješta podržane podatke agenta u vaše resurse.

> **Microsoftova preporuka:** upotrebljavajte *zasebne* račune Foundryja/i projekte za standardnu i
> osnovnu konfiguraciju. Postojeće definicije agenata, datoteke, razgovori i vektorske pohrane **ne
> prenose se** prilikom promjene pohrane. Nemojte eksperimentirati na aktivnom projektu iz Lekcije 4.

---

## 5. Kako funkcioniraju Capability Hostovi

Capability **Host** je podresurs koji konfigurirate na **dvjema razinama**: računa **Foundryja**
i projekta **Foundryja**. On servisu Agent Service govori gdje pohranjivati i obrađivati podatke agenta:
povijest razgovora, prenesene datoteke i vektorske pohrane.

Najvažnija su dva pravila:

1. **Najprije račun, zatim projekt.** Ne možete stvoriti Capability Host za projekt ako već ne postoji
   Capability Host na razini računa.
2. **Konfiguracija se ne nasljeđuje.** Capability Host **na razini projekta** servis je Agent Servicea koji
   zapravo čita kako bi odredio koje resurse za pohranu,/razgovore/i vektore upotrebljavati. Veze na razini računa
   su *ne* upotrebljavaju se automatski u projektu — Capability Host projekta mora ih
   izričito navoditi.

### Veze potrebne za standardnu konfiguraciju

Capability Hostovi upućuju na **veze** (stvorene u projektu/vašeg računa Foundryja) koje vode do
vaših Azure resursa:

| Svojstvo Capability Hosta | Pohranjuje | Vaš Azure resurs |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Definicije agenata i povijest razgovora | Azure Cosmos DB |
| `storageConnections` | Prijenosi datoteka / pohrana blobova | Azure Storage Account |
| `vectorStoreConnections` | Vektorske ugradnje za dohvaćanje/pretraživanje | Azure AI Search |
| `aiServicesConnections` *(neobavezno)* | Vlastite implementacije modela | Azure OpenAI |

Za svaku vezu moraju biti navedeni `authType`, `category`, `target` (URL krajnje točke **usluge**, a ne
ID resursa), kao i `metadata.ResourceId` (puni ID Azure resursa) u suprotnom servis Agent Service
ne može razriješiti resurs tijekom izvođenja.

### Konfiguriranje Capability Hostova (u upravljačkoj ravnini)

Za novo testno okruženje upotrijebite Microsoftov predložak Bicep za [standardnu konfiguraciju](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
On dodjeljuje ili povezuje usluge pohrane, konfigurira veze i dodjele uloga
te stvara Capability Hostove traženim redoslijedom. Prije implementacije pročitajte parametre predloška **i**
odaberite podržanu verziju modela i kapacitet za svoju regiju, umjesto da `gpt-5.1` prihvatite zadani model, a pregledajte i neobavezne resurse telemetrije. To može stvoriti troškove
čak i ako nitko ne pozove agenta. Upotrijebite
konfiguraciju privatne mreže [umjesto predloška za javnu mrežu kada je to potrebno](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
.

Sljedeći **Azure Resource Manager** zahtjevi prikazuju samo dva resursa capability hosta
resurse; oni **ne** stvaraju pozadinske usluge, dozvole ni veze. Najprije
stvorite **account** capability host i pričekajte uspješno stvaranje:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Zatim stvorite **project** capability host koji upućuje na vaše veze:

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
> - **Jedan capability host po opsegu.** Drugi na istom opsegu vraća `409 Conflict`.
> - **Nema ažuriranja.** Da biste promijenili konfiguraciju, morate **izbrisati i ponovno stvoriti** capability host.
> - **Brisanje je destruktivno.** Brisanjem capability hosta agentima se ukida pristup datotekama,
>   razgovorima i vektorskim spremištima na koje je upućivao.

### Provjerite radi li

Nakon konfiguracije pokrenite probni razgovor i potvrdite da:

- se razgovori pojavljuju u **vašem Azure Cosmos DB-u**.
- se prenesene datoteke pojavljuju u **vašem računu za Azure Storage**.
- se vektorski podaci pojavljuju u **vašem indeksu Azure AI Search**.

---

## 6. Upravljanje memorijom i kontekstom

„Upravljanje sesijama” (značajka je Hosted Agent) a „mjesto pohrane niti” (Capability Hosta
zajedno omogućuju vašem agentu) da ima **memoriju**:

- Foundry **razgovor** sadrži uređene stavke razgovora. Alternativno, Responses API može
  povezivati pozive putem `previous_response_id`, kao u testovima osnovne funkcionalnosti iz lekcije 4. To nije
  isto što i pohranjivanje proizvoljnog stanja procesa ili pamćenje svih prošlih razgovora.
- U **osnovnom postavu**, razgovora/stanje razgovora pohranjuje se u Microsoftovoj upravljanoj pohrani.
- U **standardnom postavu**, to se isto stanje pohranjuje u **vaš Azure Cosmos DB** putem
  `threadStorageConnections` — čime se dobiva trajna povijest razgovora koja se može pretraživati i ostaje pod vašom kontrolom.

ChatKitova nit iz **lekcije 4** zaseban je zapis u pozadinskoj SQLite bazi podataka. Njezine
nedavne stavke ponavljaju se pri sljedećem zahtjevu. Capability Host ne **premješta** tu
bazu podataka, tragove, MCP promet ni podatke vanjskih alata u Cosmos DB. Pri osmišljavanju pravila čuvanja, pristupa i brisanja
zasebno uzmite u obzir te kopije.

**Dugoročna memorija (pretpregled).** Razgovor pamti jedan chat. Da biste zapamtili korisnikove činjenice
između zasebnih razgovora, upotrijebite Foundryjevo spremište memorije, obrađeno u
[lekciji 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Kontrolni popis za upravljanje i sigurnost

Upotrijebite ovaj kontrolni popis pri prelasku s prototipa na produkciju za hostiranog agenta:

- [ ] **Dokumentirajte vrstu agenta i odabir okruženja za izvođenje;** nemojte u produkciju postavljati pretpregledna okruženja za izvođenje, kao što je
      Microsoft Copilot harness **(u pretpregledu)** u Foundryju.
- [ ] **Odlučite se za osnovni ili standardni postav** koristeći pitanja iz odjeljka 4 — dokumentirajte odluku.
- [ ] **Suverenitet podataka:** ako je potreban, konfigurirajte Capability Hostove tako da se povijest razgovora
      (Cosmos DB), datoteke (Storage)i vektori (AI Search) zadržavaju u vašoj pretplati/i regiji.
- [ ] **Privatno umrežavanje:** odaberite podržanu konfiguraciju virtualne mreže BYO za osnovni ili
      standardni postav te pregledajte odlazne ovisnosti umjesto da pretpostavite da sav promet alata ostaje
      unutar vaše mreže.
- [ ] **RBAC:** dodijelite najmanje potrebne ovlasti. Za stvaranje capability hostova potrebno je imati ulogu **Contributor** na
      računu za Foundry; za dodjelu pristupa vašim resursima Azure potrebna je uloga **User Access Administrator**
      ili **Owner**.
- [ ] **Upravljanje alatima Hosted MCP:** pregledajte svaki MCP poslužitelj koji vaš agent može pozvati i postavite
      **način odobravanja** (pogledajte odjeljak 8). Nikad nemojte izložiti produkcijskom agentu vanjski alat koji nije pregledan.
- [ ] **Promatranje:** potvrdite da su praćenje/i telemetrija uključeni (u lekciji 3) kako biste mogli revidirati pozive alata.
- [ ] **Troškovi:** Resursi BYO (Cosmos DB, AI Search, Storage) naplaćuju se na teret *vaše* pretplate —
      odredite njihove veličine i pratite ih. U osnovnom su postavu resursi za pohranu uključeni u upravljanu uslugu.

---

## 8. Alati Hosted MCP i tijekovi rada za odobravanje

Agent za uvođenje razvojnih inženjera iz lekcije 4 već upotrebljava **alat Hosted MCP** —
[poslužitelj Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — dodan ovako:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Protokol **Model Context Protocol (MCP)** otvoreni je standard koji agentu omogućuje otkrivanje i pozivanje
vanjskih alata putem ujednačenog sučelja. **Alati Hosted MCP** omogućuju Foundryju da poziva MCP poslužitelj u ime
agenta. U produkciji su važna dva načina upravljanja:

- **`approval_mode`** — određuje mora li ljudski/pozivatelj odobriti svaki poziv alata.
  - `never_require` praktičan je za pouzdani poslužitelj samo za čitanje, kao što je Microsoft Learn.
  - Za poslužitelje koji mogu **pisati** ili pristupati osjetljivim sustavima, zahtijevajte odobrenje kako bi se poziv
    pregledao prije izvršavanja. To je vaš **tijek rada za odobravanje**.
- **Popis dopuštenih poslužitelja** — povezujte samo MCP poslužitelje koje ste pregledali i kojima vjerujete. Tretirajte MCP
  URL kao svaku drugu ovisnost produkcijskog sustava.

> **Vježba osmišljavanja:** na papiru promijenite pravilo u `always_require`. Gdje biste prikazali
> naziv alata i argumente, autentificirali osobu koja pregledava zahtjev te agentu poslali njezino odobrenje ili odbijanje
> natrag? Tekstni prilagodnik ChatKit iz lekcije 4 ne **implementira** taj povratni tok;
> samom promjenom zastavice nećete stvoriti sučelje za potvrdu.

---

## Što je provjereno

Provjereno 10. prosinca 2026. pomoću verzije `azd` 1.40.2 i `azure.ai.agents` 1.3.1 u jednokratnom projektu
Microsoft Foundry, uz agenta iz lekcije 4.

- **Izvedeno uživo:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` i `delete --force`.
- **Izvedite uživo putem SDK-a, a ne CLI-ja:** stvaranje, popisivanje i prikaz sesije. Zbog latencije prijave na
  testnom računalu odgovarajući pozivi `azd ai agent sessions create`, `list` i `show` povremeno nisu uspjeli, pa
  točne naredbe u odjeljku [Upravljanje implementiranim hostiranim agentom](#operate-a-deployed-hosted-agent) nisu
  provjerene uživo za te tri podnaredbe (iako postoje u pomoći CLI-ja).
- **Nije izvedeno:** standardni postav s Capability Hostovima (u odjeljcima 3–5), vlastita pohrana i
  kontrolni popis za upravljanje. Te odjeljke smatrajte smjernicama za osmišljavanje te prije pokretanja u svom okruženju provjerite svaku naredbu na povezanoj stranici
  Learn.

---

## Praktične vježbe

1. **Razvrstajte scenarij.** Za svaki od sljedećih scenarija odlučite radi li se o *osnovnom* ili *standardnom* postavu i obrazložite odluku:
   (a) demonstracija na hakatonu, (b) pomoćnik za uvođenje u zdravstveni sustav koji obrađuje osobne podatke, (c) interni
   bot s često postavljanim pitanjima, (d) agent banke koji mora čuvati sve podatke unutar regije.
2. **Mapirajte pohranu.** Za agenta iz lekcije 4 navedite koje bi svojstvo capability hosta pohranjivalo
   njegovu (a) povijest razgovora, (b) prenesene datoteke zaposlenika, (c) vektorske ugradnje.
3. **Osmislite tijek rada za odobravanje.** Dodajte agentu hipotetski MCP alat „izradi Jira zahtjev”.
   Što `approval_mode` biste upotrijebili i zašto?
4. **Usporedba troškova.** Napišite dvije ili tri rečenice o troškovnim posljedicama prelaska s osnovnog
   na standardni postav za agenta s velikim prometom.
5. **Razvrstajte scenarij: prompt agent, prompt agent + Copilot harness ili hostirani agent.**
   Odaberite za (a) bot s često postavljanim pitanjima koji upotrebljava podržane alate za pretraživanje, (b) eksperiment dostupan samo u pretpregledu koji istražuje
   datoteke pomoću vještina i naredbi ljuske te (c) produkcijski tijek rada za uvođenje s prilagođenim
   međuopremnim softverom, odobrenjima i predajom specijalistima. Objasnite tko upravlja orkestracijom i zašto
   Microsoft Copilot harness u **(pretpregledu)** u Foundryju nije prikladan za produkciju.

---

## Resursi

- [Predložak Bicep za standardni postav i preduvjeti](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hostovi — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Postavljanje standardnog agenta (ugrađena spremnost za poduzeća)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Upotreba vlastitih resursa](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Postavljanje okruženja agenta (osnovni naspram standardnog)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Postavljanje privatnog umrežavanja za Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Dodavanje veze projektu](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Poslužitelj Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pregled usluge Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agenti u usluzi Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Upotreba Microsoft Copilot harnessa s prompt agentima (pretpregled)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Najava Microsoft Copilot harnessa i otpornost hostiranih agenata](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agenti koje pokreće Microsoft Copilot harness u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Usporedba deklarativnih agenata i agenata s prilagođenim mehanizmom za Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integracija okvira Microsoft Agent Framework s uslugom Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Otpornost dugotrajnih hostiranih agenata](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Mogućnosti umrežavanja za Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostirani agent na vlastitom AKS klasteru (pretpregled)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — pogledajte [lekciju 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnessi u Copilot Studiju](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Nadogradnja na Microsoft Copilot harness u Copilot Studiju (pretpregled)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Čišćenje:** Ako ste dodijelili namjenski laboratorij, pregledajte njegove resurse i nakon završetka uklonite grupu
resursa laboratorija. Brisanjem samo agenta ne zaustavlja se naplata njegovih resursa BYO za
pretraživanje, bazu podataka, pohranu ili nadzor. Nemojte brisati zajedničke resurse.

**Prethodno:** [Lekcija 4 — Implementacija agenta](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Sljedeće:** [Lekcija 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Napomena**:
Ovaj dokument je preveden korištenjem AI prevoditeljskog servisa [Co-op Translator](https://github.com/Azure/co-op-translator). Iako težimo točnosti, imajte na umu da automatski prijevodi mogu sadržavati greške ili netočnosti. Izvorni dokument na izvornom jeziku treba smatrati autoritativnim izvorom. Za važne informacije preporuča se profesionalni ljudski prijevod. Nismo odgovorni za bilo kakva nesporazumevanja ili pogrešne interpretacije koje proizlaze iz korištenja ovog prijevoda.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->