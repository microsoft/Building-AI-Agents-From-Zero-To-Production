# 5 pamoka: gamybinės aplinkos priglobti agentai — saugykla, atmintis ir valdymas

Pamokoje [4 pamokoje](../lesson-4-agentdeployment/README.md) įdiegėte kūrėjų įvedimo
agentą kaip **Microsoft Foundry Hosted Agent** ir prieš jį įdiegėte ChatKit sąsają. Ta
pamoka atsakė į klausimą *"kaip pristatyti agentą?"*. Šioje pamokoje atsakoma į tolesnius klausimus
įmonės aplinkoje: **Kur saugomi mano agento duomenys? Kas juos kontroliuoja? Kaip įgyvendinti atitikties,
tinklo ir valdymo reikalavimus?**

Svarbiausia šios pamokos mintis – skirtumas tarp **Hosted Agent** ir
**Capability Host** — dviejų lengvai supainiojamų sąvokų, kurios sprendžia visiškai skirtingas
problemas.

## Mokymosi tikslai

Baigę šią pamoką galėsite:

- Paaiškinti, ką suteikia **Hosted Agent** jums („Microsoft“ valdoma vykdymo aplinka) ir ko jis **ne**.
- Pasirinkti, kam priklauso orkestravimas: užklausos agentui, „Microsoft Copilot“ vykdymo aplinkos **(peržiūros versijai)** Foundry aplinkoje ar jūsų priglobto agento kodui.
  Paaiškinti, kas yra
- Paaiškinti, kas yra **Capability Host** ir kada jo tiksliai reikia.
- Pasirinkti tarp **pagrindinės agento sąrankos** („Microsoft“ valdomos saugyklos) ir **standartinės agento sąrankos**
  (savo „Azure“ išteklių naudojimo).
- Suprasti, kaip **pokalbių istorija, failų įkėlimai ir vektorių saugyklos** išsaugomi ir kaip
  nukreipti juos į savo „Azure Cosmos DB“, „Azure Storage“ ir „Azure AI Search“.
- Taikyti valdymo priemones: duomenų suverenitetą, privatų tinklą ir **priglobtų MCP įrankių patvirtinimą**.

---

## Būtinosios sąlygos

1. Baigta [4 pamoka](../lesson-4-agentdeployment/README.md) — turite įdiegtą priglobtą agentą.
2. „Microsoft“ **Foundry** projektas ir „Azure“ paskyra, turinti leidimą kurti išteklius
   („Cosmos DB“, „Storage“, „Azure AI Search“) ir priskirti vaidmenis prenumeratoje/išteklių grupėje.
3. **Azure CLI** autentifikuota: `az login` (ir `az account set --subscription <id>` jei turite
   daugiau nei vieną prenumeratą).
4. Jei vykdysite pasirenkamą išteklių parengimo procedūrą, reikės **Azure CLI ir Bicep** bei pasirinkto modelio, SKU ir regiono kvotos. Šioje pamokoje nereikia diegti jokių „Python“ paketų.
   pasirinkto modelio, SKU ir regiono kvotos. Šioje pamokoje nereikia diegti jokių „Python“ paketų.

> Ši pamoka daugiausia koncepcinė ir skirta valdymo plokštumai. Galite ją perskaityti nuo pradžios iki pabaigos nieko
> neparengdami, o praktinius pratimus atlikti tada, kai būsite pasirengę sukonfigūruoti
> standartinę sąranką.

---

## 1. Priglobti agentai: ką už jus tvarko Foundry

„ **Hosted Agent** “ yra agentas, kurio *vykdymo aplinką* visiškai valdo „Microsoft“
Foundry Agent Service. Įdiegus priglobtą agentą (kaip tai padarėte 4 pamokoje), Foundry suteikia:

- **Skaičiavimo išteklius** — vykdymo aplinką, kurioje veikia jūsų agento kodas ir įrankiai.
- **Skaičiavimo išteklių dydžio nustatymą** — Foundry valdo smėliadėžių paskirstymą; 4 pamokos `azure.yaml` užklausose prašoma
  kiekvienos smėliadėžės procesoriaus ir atminties išteklių.
- **Tapatybę** — agentui priskirtą valdomąją tapatybę, kad jis galėtų autentifikuotis „Azure“ be slaptųjų duomenų.
- **Stebimumą** — sekimą ir telemetriją (žr. 3 pamokos stebimumo skyrių).
- **Seansų valdymą** — platforma valdo priglobtus seansus. Iškvietėjai vis tiek turi nurodyti
  pokalbį, sujungti atsakymus arba perduoti kitam ėjimui reikalingą istoriją.

> **Svarbiausia:** Jums **nereikia** konfigūruoti Capability Host vien tam, kad *paleistumėte* Hosted
> Agent. Priglobtas agentas iš karto veikia „Microsoft“ valdomoje infrastruktūroje.

> **Prieglobos parinktis (peržiūros versija).** Pagal numatytuosius nustatymus Foundry taip pat valdo skaičiavimo išteklius. Jei jūsų
> organizacija turi vykdyti agentų darbo krūvius savo „Kubernetes“ ribose, Foundry gali priglobti
> tą patį konteinerinį agentą jūsų valdomame **AKS klasteryje**. Tokiu atveju klasterio valdymas tenka jums
> ir funkcijos skiriasi. Žr. [8 pamoką](../lesson-8-hosted-agents-on-aks/README.md).

### Įdiegtos priglobto agento valdymas

4 pamokoje sukurto **inicijuoto diegimo kataloge** patikrinkite versiją ir jos iškviečiamąjį
galinį punktą. `show` nurodo, ar versija aktyvi; `endpoint show` nurodo, kaip klientai gali ją
pasiekti. Nė viena komanda nesiunčia modelio užklausos.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Naudokite `agent_session_id` gautą reikšmę iš `create` komandos, skirtos `SESSION_ID` toliau (Bash). Ši sesija yra
virtualiosios mašinos lygmeniu izoliuota smėliadėžė, **o ne** pokalbio įrašas. Paprastai pirmą kartą iškvietus sukuriama sesija;
sukurkite ją aiškiai, jei prieš pirmąją užklausą reikia įkelti failą.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` atlaisvina naudojamus skaičiavimo išteklius ir išsaugo įprastos sesijos failus; `delete` visam laikui
pašalina sesiją ir jos failus. Nė viena iš šių komandų nepakeičia Responses pokalbio ištrynimo.
Foundry mastelį keičia **kiekvienai sesijai,**, o ne kiekvienai replikai: už 4 pamokoje skirtus procesoriaus ir RAM išteklius mokama
už kiekvieną aktyvią smėliadėžę, įskaitant neveikimo laiką iki sustabdymo. Prieš pasirinkdami diegimo regioną, patikrinkite [priglobtų agentų prieinamumą regione
ir kainodarą](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
. Šiam pratimui nereikia įjungti jokių peržiūros funkcijų.
Jei norite automatiškai iškviesti agentą pagal tvarkaraštį arba įvykį, žr. [10 pamoką: procedūros](../lesson-10-routines/README.md) (peržiūros versija).
Jei reikia ištraukimo užklausų vertinimo patikrų, dūmų testų, etapinio diegimo ir paaukštinimo, žr.
[13 pamoką: CI/ir agentų CD](../lesson-13-agent-cicd/README.md).

---

## 2. Priglobtas agentas, užklausos agentas ar „Copilot“ vykdymo aplinka?

1 [pamokoje](../lesson-1-agent-design/README.md#choosing-an-agent-type)pasirinkote agento tipą
dar prieš pasirinkdami diegimo informaciją. „ **Hosted Agent** “ nurodo, *kur veikia jūsų agentas,*, tačiau
tipo ir vykdymo aplinkos pasirinkimas taip pat lemia, **kam priklauso orkestravimas**. Tai, kad agentą priglobia Foundry,
nereiškia, jog Foundry nustato jo valdymo eigą.

| Pasirinkimas Foundry aplinkoje | Kam priklauso orkestravimas? | Ką turite prižiūrėti | Kada rinktis |
|---|---|---|---|
| **Užklausos agentas** | Foundry koordinuoja sukonfigūruotą modelį ir palaikomus įrankius | Versijuojamą apibrėžtį: modelį, instrukcijas ir įrankius | Kai užduočiai pakanka konfigūracijos |
| **Užklausos agentas su „Microsoft Copilot“ vykdymo aplinka (peržiūros versija)** | „Microsoft“ valdo valdomą ciklą, įrankius, įgūdžius, smėliadėžės darbo sritį ir įtaisytąjį subagentų delegavimą | Užklausos agento apibrėžtį ir patikrintus įrankius bei įgūdžius | Kai reikia kelių etapų darbo su įrankiais, įgūdžiais, failais ar komandomis ir nenorite valdyti vykdymo aplinkos |
| **Priglobtas agentas** | Jums priklauso karkasas ir programos valdymo eiga; Foundry valdo prieglobą | Kodą, konteinerį, priklausomybes, tarpinę programinę įrangą ir atkūrimo veikseną | Kai reikia pasirinktinės būsenos, šakojimo, žmogaus patvirtinimų, perdavimo ar kelių agentų orkestravimo |

Vykdymo aplinka yra **užklausos agento pasirinkimas,**, o ne kitas agento tipas. Užklausos agentai
su vykdymo aplinka arba be jos iškviečiami per Responses API. Rinkitės priglobtą agentą, jei
norite keisti karkasą, priklausomybes ar proceso modelį, o ne konfigūruoti
valdomą ciklą. Ilgai veikiančių priglobtų agentų atsparumas gedimams tapo visuotinai prieinamas
**2026 m. spalio 28 d.**; jūsų programai vis tiek reikia kontrolinių taškų ir apsaugos nuo pasikartojančių veiksmų.
Ši funkcija neįjungiama vien išsaugant pokalbį.

> **Svarbiausia:** „Microsoft Copilot“ vykdymo aplinka Foundry sistemoje yra **(peržiūros versija)**. Pasirinkite ją tik
> kurdami agentą; esamo agento perjungti negalima. Savo modelio naudoti
> negalima, o „Microsoft“ nerekomenduoja šios peržiūros vykdymo aplinkos naudoti gamybos darbo krūviams.

Duomenų sprendimą vertinkite atskirai. **Capability Hosts** vis tiek nustato, kur saugomi palaikomos Agent Service
duomenys, kad ir kokį agento tipą pasirinktumėte; jie nepasirenka orkestravimo modulio.
Vykdymo aplinkos pokalbio darbo sritis nepakeičia patvarios išvesties saugyklos, o
Capability Host nėra jungiklis, kuriuo būtų galima nukreipti visus smėliadėžės failus ar išorinių įrankių duomenis.
Peržiūrėkite kiekvienos prijungtos paslaugos saugyklą ir patvirtinimų ribas.

„Copilot Studio“ taip pat siūlo „Microsoft Copilot“ vykdymo aplinką greta standartinės vykdymo aplinkos.
Natūralios kalbos kūrimas **(peržiūros versija)**, įgūdžiai, kabliai, įtaisytasis Code Interpreter ir atmintis
**(peržiūros versija)** turi atskirą palaikymą ir pagal naudojimą apskaičiuojamą atsiskaitymą „Copilot Credits“ kreditais.
„Studio“ naujinimo **(peržiūros versija)** iš standartinio agento sukuria naują vykdymo aplinkos agentą, o ne
perjungia esamą agentą vietoje.
Netapatinkite Foundry peržiūros versijos apribojimų ar atsiskaitymo prielaidų su kitos platformos sąlygomis.

---

## 3. Priglobti agentai ir Capability Hosts

**Priglobti agentai ir Capability Hosts sprendžia skirtingas problemas.**

**Priglobti agentai** suteikia „Microsoft“ valdomą vykdymo aplinką, įskaitant skaičiavimo išteklius, mastelio keitimą,
tapatybę, stebimumą ir seansų valdymą. Jums **nereikia** Capability Hosts vien tam, kad paleistumėte
priglobtą agentą.

**Capability Hosts** reikalingi tik tada, kai norite, kad Agent Service naudotų **klientui priklausančius
išteklius** vietoj „Microsoft“ valdomos saugyklos. Jei jus tenkina numatytoji
„Microsoft“ valdoma saugykla, vektorinė paieška ir pokalbių išsaugojimas, **Capability Host
konfigūruoti nereikia..**

Jei jūsų organizacijai būtinas **duomenų suverenitetas, atitikties kontrolės priemonės arba duomenų saugojimas jūsų pačių
„Azure Cosmos DB“, „Azure Storage“ paskyroje ir „Azure AI Search“ ištekliuose,**, tuomet
sukonfigūruokite Capability Hosts, kad Agent Service prisijungtų prie tų išteklių.
Tinklo konfigūraciją pasirinkite atskirai: privatus tinklas palaikomas naudojant pagrindinę arba standartinę sąranką,
atsižvelgiant į [tinklo reikalavimus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Trumpai tariant:

> „ **Hosted Agent** “ nurodo, *kur veikia jūsų agentas.*. „ **Capability Host** “ nurodo, *kur saugomi jūsų
> agento duomenys.*.

| Klausimas | Priglobtas agentas | Capability Host |
|---------|--------------|-----------------|
| Skaičiavimo ištekliai, / mastelio keitimas, / tapatybė | ✅ Suteikiama | — |
| Stebimumas, / sekimas | ✅ Suteikiama | — |
| Pokalbių ir gijų seansų valdymas | ✅ Suteikiama | Peradresuoja *saugojimo vietą* |
| Kur saugoma pokalbių istorija | Pagal numatytuosius nustatymus valdoma „Microsoft“ | Jūsų „Azure Cosmos DB“ |
| Kur saugomi įkelti failai | Pagal numatytuosius nustatymus valdoma „Microsoft“ | Jūsų „Azure Storage“ paskyra |
| Kur saugomos vektorių įterptinės reprezentacijos | Pagal numatytuosius nustatymus valdoma „Microsoft“ | Jūsų „Azure AI Search“ |
| Ar būtina norint paleisti agentą? | Tik jei pasirenkate priglobto agento tipą | ❌ Ne — pasirenkama |
| Ar būtina duomenų suverenitetui? / Ar galima naudoti savo saugyklą? | ❌ Vien to nepakanka | ✅ Taip |

---

## 4. Pagrindinė ir standartinė agento sąranka

Foundry šias dvi duomenų konfigūracijas vadina **pagrindine** ir **standartine** agento sąranka.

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

### Kada pakanka pagrindinės sąrankos (be Capability Host)

- Kuriant, kuriant prototipus ir testuojant.
- Vidiniams įrankiams, kai „Microsoft“ valdoma saugykla atitinka jūsų duomenų tvarkymo politiką.
- Kai norite greičiausiai sukurti veikiantį agentą ir naudoti kuo mažiau infrastruktūros.

### Kada reikia standartinės sąrankos (Capability Hosts)

- **Duomenų suverenitetas** — palaikomi Agent Service duomenys turi likti jūsų „Azure“ prenumeratos/regione.
- **Saugos kontrolė** — turite naudoti savo saugyklos paskyras, duomenų bazes ir paieškos paslaugas.
- **Atitiktis** — jums taikomi reguliavimo ar organizaciniai reikalavimai dėl duomenų saugojimo vietos.

Vien privatus tinklas nereikalauja standartinės sąrankos. Tiek pagrindinė, tiek standartinė sąranka palaiko
savo virtualiuosius tinklus; standartinė sąranka papildomai saugo palaikomus agento duomenis jūsų ištekliuose.

> **„Microsoft“ rekomendacija:** naudoti *atskiras* Foundry paskyras/ir projektus standartinei ir
> pagrindinei sąrankai. Esamų agentų apibrėžčių, failų, pokalbių ir vektorių saugyklų **negalima
> perkelti** perjungiant saugyklą. Neeksperimentuokite su veikiančiu 4 pamokos projektu.

---

## 5. Kaip veikia Capability Hosts

„ **Capability Host** “ yra antrinis išteklius, kurį konfigūruojate **dviem lygmenimis:**: Foundry **paskyros**
ir Foundry **projekto.**. Jis nurodo Agent Service, kur saugoti ir apdoroti agento duomenis:
pokalbių istoriją, įkeltus failus ir vektorių saugyklas.

Svarbiausios dvi taisyklės:

1. **Pirmiausia paskyros, tada projekto lygmuo.** Negalite sukurti projekto lygmens Capability Host, kol nėra
   paskyros lygmens Capability Host.
2. **Konfigūracija nepaveldima.** Agent Service iš tikrųjų nuskaito **projekto** Capability Host, kad nustatytų, kurią saugyklą
   ir pokalbių/bei vektorių/išteklius naudoti. Paskyros lygmens
   ryšiai *nėra* automatiškai naudojami projekte — projekto lygmens Capability Host turi
   aiškiai į juos nurodyti.

### Ryšiai, kurių reikia standartinei sąrankai

Capability Hosts nurodo į **ryšius,** (sukurtus jūsų Foundry paskyroje/ir projekte,) kurie susieja juos su
jūsų „Azure“ ištekliais:

| Capability Host ypatybė | Saugo | Jūsų „Azure“ išteklius |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agento apibrėžtys ir pokalbių istorija | Azure Cosmos DB |
| `storageConnections` | Failų įkėlimai / „Blob“ saugykla | Azure Storage paskyra |
| `vectorStoreConnections` | Vektorių įterptinės reprezentacijos paieškai/paieška | Azure AI Search |
| `aiServicesConnections` *(pasirenkama)* | Jūsų modelių diegimai | Azure OpenAI |

Kiekviename ryšyje turi būti nurodytas paslaugos `authType`, `category`, `target` (galinis punktas **URL,**, o ne ištekliaus
ID;)taip pat būtina nurodyti `metadata.ResourceId` (visą „Azure“ ištekliaus ID,) kitaip Agent Service
negalės vykdymo metu nustatyti ištekliaus.

### Capability Hosts konfigūravimas (valdymo plokštumoje)

Naujai bandomajai aplinkai naudokite „Microsoft“ [standartinės sąrankos Bicep šabloną](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Jis parengia arba prijungia saugyklos paslaugas, sukonfigūruoja ryšius ir vaidmenų priskyrimus,
taip pat reikiama tvarka sukuria Capability Hosts. Prieš diegdami perskaitykite šablono parametrus, **kad**
pasirinktumėte palaikomą `gpt-5.1` modelio versiją ir jūsų regiono pajėgumą, o ne priimtumėte numatytąjį modelį, ir peržiūrėtumėte pasirenkamus telemetrijos išteklius. Tai gali kainuoti
net jei niekas agento neiškviečia. Naudokite
privataus tinklo sąranką, [o ne viešojo tinklo šabloną,](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
kai to reikia.

Toliau pateikti **Azure Resource Manager** prašymai parodo tik du galimybių prieglobos
išteklius; jie **ne** sukuria palaikomųjų paslaugų, teisių ar jungčių. Pirmiausia
sukurkite **paskyros** galimybių prieglobą ir palaukite, kol ji bus sėkmingai parengta:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Tada sukurkite **projekto** galimybių prieglobą, kurioje nurodomos jūsų jungtys:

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

> **Įsidėmėtini apribojimai:**
> - **Viena galimybių priegloba vienai aprėpčiai.** Antra tokia pačia aprėptimi pateikia klaidą `409 Conflict`.
> - **Atnaujinti negalima.** Norėdami pakeisti konfigūraciją, turite **ištrinti ir sukurti iš naujo** galimybių prieglobą.
> - **Ištrynimas yra negrįžtamas.** Ištrynus galimybių prieglobą, agentai nebegali pasiekti failų,
>   pokalbių ir vektorinių saugyklų, į kurias ji nurodė.

### Patikrinkite, ar veikia

Sukonfigūravę pradėkite bandomąjį pokalbį ir įsitikinkite, kad:

- pokalbiai rodomi **jūsų Azure Cosmos DB**.
- įkelti failai rodomi **jūsų Azure Storage paskyroje**.
- vektoriniai duomenys rodomi **jūsų Azure AI Search indekse**.

---

## 6. Atminties ir konteksto valdymas

„Seansų valdymas“ (yra Hosted Agent funkcija) ir „kur saugomos gijos“ (yra Capability Host
aspektai) kartu suteikia agentui **atmintį**:

- Foundry **pokalbyje** saugomi surikiuoti pokalbio elementai. Arba Responses API gali
  susieti iškvietimus per `previous_response_id`, kaip atliekama 4 pamokos greituosiuose bandymuose. Tai nėra tas pats, kas saugoti bet kokią proceso būseną ar įsiminti visus ankstesnius pokalbius.
  tas pats, kas saugoti bet kokią proceso būseną ar įsiminti visus ankstesnius pokalbius.
- Naudojant **pagrindinę sąranką**, gijos/pokalbio būsena saugoma Microsoft valdomoje saugykloje.
- Naudojant **standartinę sąranką**, ta pati būsena išsaugoma **jūsų Azure Cosmos DB** per
  `threadStorageConnections` — taip gaunama patvari, užklausoms tinkama ir jūsų jurisdikcijoje saugoma pokalbių istorija.

4 pamokos **ChatKit gija** yra atskiras įrašas vidinėje SQLite duomenų bazėje. Jos
naujausi elementai pakartojami pateikiant kitą užklausą. Capability Host **ne** perkelia šios
duomenų bazės, sekimo duomenų, MCP srauto ar išorinių įrankių duomenų į Cosmos DB. Planuodami saugojimo, prieigos ir ištrynimo strategijas, atsižvelkite į šias kopijas
atskirai.

**Ilgalaikė atmintis (peržiūros versija).** Pokalbyje įsimenamas vienas pokalbis. Norėdami įsiminti naudotojo faktus
atskiruose pokalbiuose, naudokite Foundry atminties saugyklą, apie kurią kalbama
[14 pamokoje](../lesson-14-memory-and-skills/README.md).

---

## 7. Valdymo ir saugos kontrolinis sąrašas

Naudokite šį kontrolinį sąrašą, kai prototipą paverčiate gamybiniu priglobtu agentu:

- [ ] **Dokumentuokite agento tipą ir vykdymo aplinkos pasirinkimą;** nekelkite peržiūros versijos vykdymo aplinkų, pvz.,
      Microsoft Copilot harness **(peržiūros versijos)** Foundry aplinkoje, į gamybinę aplinką.
- [ ] **Pasirinkite pagrindinę arba standartinę sąranką** remdamiesi §4 pateiktais klausimais ir dokumentuokite sprendimą.
- [ ] **Duomenų suverenumas:** jei to reikia, sukonfigūruokite Capability Hosts taip, kad pokalbių istorija
      (Cosmos DB), failai (Storage), o vektoriai (AI Search) liktų jūsų prenumeratos/regione.
- [ ] **Privatus tinklas:** pasirinkite palaikomą savo virtualiojo tinklo konfigūraciją pagrindinei arba
      standartinei sąrankai ir peržiūrėkite siunčiamo srauto priklausomybes, užuot manę, kad visas įrankių srautas lieka
      jūsų tinkle.
- [ ] **RBAC:** suteikite tik būtiniausias teises. Norint sukurti galimybių prieglobas, reikia **Contributor** teisės
      Foundry paskyroje; norint suteikti prieigą prie jūsų Azure išteklių, reikia **User Access Administrator**
      arba **Owner**.
- [ ] **Priglobtų MCP įrankių valdymas:** peržiūrėkite kiekvieną MCP serverį, kurį gali iškviesti agentas, ir nustatykite
      **patvirtinimo režimą** (žr. §8). Niekada nesuteikite gamybiniam agentui prieigos prie neperžiūrėto išorinio įrankio.
- [ ] **Stebimumas:** įsitikinkite, kad sekimas/ir telemetrija įjungti (3 pamokoje) , kad galėtumėte audituoti įrankių iškvietimus.
- [ ] **Kaina:** Jūsų ištekliai (Cosmos DB, AI Search, Storage) apmokestinami *jūsų* prenumeratoje —
      nustatykite jų dydį ir stebėkite. Pagrindinėje sąrankoje saugykla įtraukiama į valdomąją paslaugą.

---

## 8. Priglobti MCP įrankiai ir patvirtinimo darbo eigos

4 pamokos kūrėjų įvedimo agentas jau naudoja **priglobtą MCP įrankį** —
[Microsoft Learn MCP serverį](https://learn.microsoft.com/en-us/training/support/mcp) — pridėtą naudojant:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **Model Context Protocol (MCP)** yra atvirasis standartas, leidžiantis agentui aptikti ir iškviesti
išorinius įrankius naudojant vienodą sąsają. **Priglobti MCP įrankiai** leidžia Foundry iškviesti MCP serverį
agento vardu. Gamybinėje aplinkoje svarbios dvi valdymo priemonės:

- **`approval_mode`** — nustato, ar žmogus/turi patvirtinti kiekvieną įrankio iškvietimą.
  - `never_require` patogu naudoti su patikimu, tik skaitymo serveriu, pvz., Microsoft Learn.
  - Serveriams, galintiems **rašyti** arba pasiekti jautrias sistemas, reikalaukite patvirtinimo, kad iškvietimas būtų
    peržiūrėtas prieš jį vykdant. Tai jūsų **patvirtinimo darbo eiga**.
- **Serverių leidžiamųjų sąrašų sudarymas** — junkite tik tuos MCP serverius, kuriuos peržiūrėjote ir kuriais pasitikite. MCP serverio
  URL laikykite tokia pat priklausomybe kaip ir bet kurią kitą gamybinę.

> **Projektavimo užduotis:** popieriuje pakeiskite strategiją į `always_require`. Kur rodytumėte
> įrankio pavadinimą ir argumentus, kaip autentifikuotumėte tikrintoją ir kaip jo patvirtinimą arba atmetimą perduotumėte
> agentui? 4 pamokos tik tekstą palaikantis ChatKit adapteris **ne** įgyvendina šį apsikeitimą;
> vien pakeitus vėliavėlę patvirtinimo sąsaja neatsiras.

---

## Kas patikrinta

Patikrinta 2026 m. gruodžio 10 d. naudojant `azd` 1.40.2 ir `azure.ai.agents` 1.3.1 bandomajame
Microsoft Foundry projekte su 4 pamokos agentu.

- **Vykdyta realioje aplinkoje:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ir `delete --force`.
- **Vykdyta realioje aplinkoje per SDK, o ne CLI:** kuriant, pateikiant sąrašą ir rodant seansą. Bandomajame įrenginyje dėl prisijungimo delsos
  atitinkami `azd ai agent sessions create`, `list` ir `show` iškvietimai kartais nepavykdavo, todėl
  tikslios komandos, pateiktos skiltyje [Įdiegtos priglobto agento eksploatavimas](#operate-a-deployed-hosted-agent) nebuvo
  patikrintos realioje aplinkoje naudojant šias tris poaibes (jos yra CLI žinyne).
- **Nebandyta:** standartinė sąranka su Capability Hosts (3–5 skyriai), savo saugyklos naudojimas ir
  valdymo kontrolinis sąrašas. Šiuos skyrius laikykite projektavimo gairėmis ir prieš vykdydami komandas savo aplinkoje, patikrinkite jas susietame
  Learn puslapyje.

---

## Praktinės užduotys

1. **Klasifikuokite scenarijų.** Kiekvienam iš šių scenarijų nuspręskite, ar tinka *pagrindinė* ar *standartinė* sąranka, ir pagrįskite pasirinkimą:
   (a) programavimo maratono demonstracija, (b) sveikatos priežiūros įvedimo asistentas, tvarkantis asmens duomenis, (c) vidinis
   DUK robotas, (d) banko agentas, kuris privalo visus duomenis laikyti regione.
2. **Susiekite saugyklas.** 4 pamokos agentui nurodykite, kuri galimybių prieglobos ypatybė saugotų
   jo (a) pokalbių istoriją, (b) įkeltus darbuotojų failus, (c) vektorinius įterpinius.
3. **Sukurkite patvirtinimo darbo eigą.** Pridėkite agentui hipotetinį „create Jira ticket“ MCP įrankį.
   Ką `approval_mode` naudotumėte ir kodėl?
4. **Kompromisas dėl kainos.** Parašykite du ar tris sakinius apie perėjimo nuo pagrindinės
   prie standartinės sąrankos didelio srauto agentui kainos pasekmes.
5. **Klasifikuokite scenarijų: raginimo agentas, raginimo agentas + Copilot harness ar priglobtas agentas.**
   Pasirinkite sprendimą (a) DUK, kuriame naudojami palaikomi paieškos įrankiai, (b) tik peržiūrai skirtas eksperimentas, tiriantis
   failus su įgūdžiais ir apvalkalo komandomis, ir (c) gamybinė įvedimo darbo eiga su tinkinta
   tarpine programine įranga, patvirtinimais ir specialistų perdavimais. Paaiškinkite, kas valdo orkestravimą ir kodėl
   Microsoft Copilot harness **(peržiūros versija)** Foundry aplinkoje nėra tinkamas pasirinkimas gamybai.

---

## Ištekliai

- [Standartinės sąrankos Bicep šablonas ir būtinosios sąlygos](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standartinė agento sąranka (integruotas parengimas įmonėms)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Naudokite savo išteklius](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Agentų aplinkos nustatymas (pagrindinė ir standartinė sąranka)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privataus tinklo nustatymas Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Jungties įtraukimas į projektą](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP serveris](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Raginimo agentai Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness naudojimas su raginimo agentais (peržiūros versija)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness pristatymas ir priglobto agento atsparumas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harness naudojantys agentai Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot deklaratyviųjų ir tinkintojo variklio agentų palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ilgai veikiančių priglobtų agentų atsparumas](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service tinklo parinktys](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Priglobtas agentas jūsų AKS klasteryje (peržiūros versija)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — žr. [8 pamoką](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio orkestratoriai](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Naujovinimas į Microsoft Copilot harness Copilot Studio (peržiūros versija)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Išteklių pašalinimas:** Jei parengėte atskirą laboratorijos aplinką, peržiūrėkite jos išteklius ir baigę pašalinkite laboratorijos
išteklių grupę. Ištrynus tik agentą, BYO paieškos, duomenų bazės, saugyklos ar stebėjimo išteklių
apmokestinimas nesustoja. Bendrinamų išteklių netrinkite.

**Ankstesnė pamoka:** [4 pamoka — Agentų diegimas](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Kita pamoka:** [6 pamoka — Microsoft įrankių rinkinys](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->