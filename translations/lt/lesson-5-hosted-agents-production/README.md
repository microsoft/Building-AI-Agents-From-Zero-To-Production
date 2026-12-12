# 5 pamoka. Gamybinės priglobtosios agentų aplinkos – saugykla, atmintis ir valdymas

Per [4 pamoką](../lesson-4-agentdeployment/README.md) įdiegėte kūrėjų įvedimo į darbą
agentą kaip **Microsoft Foundry priglobtąjį agentą** ir priešais jį sukūrėte ChatKit sąsają. Toje
pamokoje atsakėme į klausimą *"kaip įdiegti agentą?"*. Šioje pamokoje atsakysime į toliau kylančius klausimus
įmonėje: **Kur saugomi mano agento duomenys? Kas juos valdo? Kaip įgyvendinti atitikties,
tinklo ir valdymo reikalavimus?**

Svarbiausia šios pamokos mintis – skirtumas tarp **priglobtojo agento** ir
**galimybių prieglobos** – dviejų sąvokų, kurias lengva supainioti, bet kurios sprendžia visiškai skirtingas
problemas.

## Mokymosi tikslai

Baigę šią pamoką gebėsite:

- Paaiškinti, ką suteikia **priglobtasis agentas** – (Microsoft valdoma vykdymo aplinka) – ir ko jis **ne**.
- Pasirinkti, kas valdo orkestravimą: raginimo agentas, „Microsoft Copilot“ aplinka **(peržiūros versija)** Foundry
  arba jūsų priglobtojo agento kodas.
- Paaiškinti, kas yra **galimybių priegloba** ir kada jos tiksliai reikia.
- Pasirinkti tarp **pagrindinės agento sąrankos** („Microsoft“ valdomos saugyklos) ir **standartinės agento sąrankos**
  (savo „Azure“ išteklių naudojimo).
- Suprasti, kaip **pokalbių istorija, failų įkėlimai ir vektorių saugyklos** išsaugomi ir kaip
  nukreipti juos į savo „Azure Cosmos DB“, „Azure Storage“ ir „Azure AI Search“.
- Taikyti valdymo priemones: duomenų suverenumą, privatų tinklą ir **priglobtųjų MCP įrankių patvirtinimą**.

---

## Būtinosios sąlygos

1. Baigta [4 pamoka](../lesson-4-agentdeployment/README.md) – turite įdiegtą priglobtąjį agentą.
2. „ **Microsoft Foundry“** projektas ir „Azure“ paskyra, kuriai suteiktos teisės kurti išteklius
   („Cosmos DB“, „Storage“, „Azure AI Search“) ir priskirti vaidmenis prenumeratoje/išteklių grupėje.
3. **„Azure CLI“** autentifikuota: `az login` (ir `az account set --subscription <id>` jei turite
   daugiau nei vieną prenumeratą).
4. Jei atliksite pasirenkamą parengimo procedūrą, **„Azure CLI“ su „Bicep“** ir pasirinkto modelio, SKU bei regiono kvota. Šiai pamokai nereikia diegti „Python“ paketų.
   Šiai pamokai nereikia diegti „Python“ paketų.

> Šioje pamokoje daugiausia aptariamos sąvokos ir valdymo plokštuma. Galite ją perskaityti nuo pradžios iki galo nieko
> neparengdami, o praktinius pratimus atlikti, kai būsite pasirengę sukonfigūruoti
> standartinę sąranką.

---

## 1. Priglobtieji agentai: ką už jus valdo Foundry

A **priglobtasis agentas** – tai agentas, kurio *vykdymo aplinką* visiškai valdo „Microsoft“
Foundry Agent Service. Įdiegus priglobtąjį agentą (kaip tai padarėte 4 pamokoje), Foundry suteikia:

- **Skaičiavimo ištekliai** – vykdymo aplinka, kurioje vykdomi jūsų agento kodas ir įrankiai.
- **Skaičiavimo išteklių dydis** – Foundry valdo smėlio dėžių paskirstymą; 4 pamokos `azure.yaml` užklausoms
  skirtas kiekvienos smėlio dėžės procesorius ir atmintis.
- **Tapatybė** – agento valdoma tapatybė, leidžianti autentifikuotis „Azure“ aplinkoje be slaptųjų duomenų.
- **Stebimumas** – sekimas ir telemetrija (žr. 3 pamokos stebimumo skyrių).
- **Seansų valdymas** – platforma valdo priglobtuosius seansus. Iškvietėjai vis tiek turi nurodyti
  pokalbį, sujungti atsakymus arba pateikti kitam ėjimui reikalingą istoriją.

> **Svarbiausia:** Jums **nereikia** konfigūruoti galimybių prieglobos vien tam, kad *paleistumėte* priglobtąjį
> agentą. Priglobtasis agentas veikia iš karto „Microsoft“ valdomoje infrastruktūroje.

> **Prieglobos parinktis (peržiūros versija).** Pagal numatytuosius parametrus Foundry taip pat valdo skaičiavimo išteklius. Jei jūsų
> organizacija privalo vykdyti agentų apkrovas savo „Kubernetes“ aplinkoje, Foundry gali priglobti
> tą patį konteinerinį agentą jūsų valdomame **AKS klasteryje**. Tokiu atveju klasterio priežiūra tenka jums
> ir skiriasi kai kurios funkcijos. Žr. [8 pamoką](../lesson-8-hosted-agents-on-aks/README.md).

### Įdiegto priglobtojo agento valdymas

Iš **inicijuoto diegimo katalogo** 4 pamokoje patikrinkite versiją ir jos iškviečiamąjį
galinį punktą. `show` parodo, ar versija aktyvi; `endpoint show` parodo, kaip klientai gali ją
pasiekti. Nė viena komanda nesiunčia modelio užklausos.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Naudokite `agent_session_id` grąžintą reikšmę, kurią pateikia `create` žemiau esančiai `SESSION_ID` komandai (Bash). Ši sesija yra
VM izoliuota smėlio dėžė, **o ne** transkriptas. Įprastai pirmasis iškvietimas ją sukuria automatiškai;
sukurkite ją aiškiai, jei prieš pirmąją užklausą reikia parengti failą.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` atlaisvina veikiančius skaičiavimo išteklius ir išsaugo įprastos sesijos failus; `delete` visam laikui
pašalina sesiją ir jos failus. Nei viena komanda nepakeičia „Responses“ pokalbio ištrynimo.
Foundry mastelį didina **kiekvienai sesijai,**, o ne kiekvienai kopijai: 4 pamokoje paskirtas procesoriaus ir RAM kiekis apmokestinamas
už kiekvieną aktyvią smėlio dėžę, įskaitant neveikimo laiką iki sustabdymo. Prieš pasirinkdami diegimo regioną, patikrinkite [priglobtųjų agentų pasiekiamumą regionuose
ir kainas](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
Šiam pratimui nereikia jokių peržiūros funkcijų jungiklių.
Jei norite automatiškai iškviesti agentą pagal laikmatį arba įvykį, žr. [10 pamoką: procedūros](../lesson-10-routines/README.md) (peržiūros versija).
Jei reikia užklausų suliejimo vertinimo vartų, dūmų testų, etapinio diegimo ir perkėlimo į kitą aplinką, žr.
[13 pamoką: agentų CI/ir CD](../lesson-13-agent-cicd/README.md).

---

## 2. Priglobtasis agentas, raginimo agentas ar „Copilot“ aplinka?

Per [1 pamoką](../lesson-1-agent-design/README.md#choosing-an-agent-type)pasirinkote agento tipą
prieš pasirinkdami diegimo informaciją. Priglobtasis **agentas** apibūdina *kur veikia jūsų agentas,*, tačiau
tipo ir vykdymo aplinkos pasirinkimas taip pat lemia, **kas valdo orkestravimą**. „Foundry“ priegloba
nereiškia, kad „Foundry“ nustato jūsų kodo valdymo eigą.

| Pasirinkimas Foundry | Kas valdo orkestravimą? | Ką prižiūrite jūs | Kada rinktis |
|---|---|---|---|
| **Raginimo agentas** | Foundry koordinuoja sukonfigūruotą modelį ir palaikomus įrankius | Versijuotas apibrėžimas: modelis, instrukcijos ir įrankiai | Užduotį galima atlikti konfigūruojant |
| **Raginimo agentas su „Microsoft Copilot“ aplinka (peržiūros versija)** | „Microsoft“ valdo tvarkomą ciklą, įrankius, įgūdžius, smėlio dėžės darbo sritį ir integruotą antrinių agentų delegavimą | Raginimo agento apibrėžimą ir patikrintus įrankius bei įgūdžius | Reikia kelių etapų darbo su įrankiais, įgūdžiais, failais ar komandomis, bet nenorite valdyti vykdymo aplinkos |
| **Priglobtasis agentas** | Jūs valdote sistemos struktūrą ir programos valdymo eigą, o Foundry – prieglobą | Kodą, konteinerį, priklausomybes, tarpinę programinę įrangą ir atkūrimo veikimą | Reikia pasirinktinės būsenos, šakojimo, žmonių patvirtinimų, perdavimų arba kelių agentų orkestravimo |

Ši aplinka yra **raginimo agento vykdymo aplinkos pasirinkimas,**, o ne kitas agento tipas. Raginimo agentai
su aplinka arba be jos iškviečiami per „Responses API“. Rinkitės priglobtąjį agentą, jei
reikia keisti sistemos struktūrą, priklausomybes arba procesų modelį, o ne konfigūruoti
valdomą ciklą. Ilgai veikiančių priglobtųjų agentų atsparumo funkcija tapo visuotinai prieinama
**2026 m. spalio 28 d.**; Jūsų programai vis tiek reikia kontrolinių taškų ir apsaugos nuo pasikartojančių veiksmų.
Vien pokalbio išsaugojimas šios funkcijos neįjungia.

> **Svarbiausia:** „Microsoft Copilot“ aplinka Foundry yra **(peržiūros versija)**. Ją pasirinkite tik
> kurdami agentą; esamo agento perjungti nepalaikoma. Savo modelio naudoti
> negalima, o „Microsoft“ nerekomenduoja šios peržiūros vykdymo aplinkos gamybinėms apkrovoms.

Duomenų sprendimą priimkite atskirai. **Galimybių prieglobos** vis tiek nustato, kur saugomi palaikomi „Agent Service“
duomenys, kad ir kokį agento tipą pasirinktumėte; jos nepasirenka orkestravimo mechanizmo.
Aplinkos pokalbių darbo sritis nepakeičia ilgalaikės išvesties saugyklos, o
galimybių priegloba nėra jungiklis, kuriuo galima nukreipti visų smėlio dėžės failų ar išorinių įrankių duomenis.
Peržiūrėkite kiekvienos prijungtos tarnybos saugyklos ir patvirtinimo ribas.

„Copilot Studio“ taip pat siūlo „Microsoft Copilot“ aplinką greta standartinės aplinkos.
Jos natūralios kalbos kūrimo funkcija **(peržiūros versija)**, įgūdžiai, kabliukai, savasis „Code Interpreter“ ir atmintis
**(peržiūros versija)** turi atskirą palaikymą ir apmokestinimą pagal naudojimą „Copilot“ kreditais.
„Studio“ naujinimo funkcija **(peržiūros versija)** iš standartinio agento sukuria naują agentą su aplinka, o ne
perjungia esamą agentą vietoje.
Neperkelkite „Foundry“ peržiūros versijos apribojimų ar atsiskaitymo prielaidų į kitą platformą.

---

## 3. Priglobtieji agentai ir galimybių prieglobos

**Priglobtieji agentai ir galimybių prieglobos sprendžia skirtingas problemas.**

**Priglobtieji agentai** suteikia „Microsoft“ valdomą vykdymo aplinką, įskaitant skaičiavimo išteklius, mastelio keitimą,
tapatybę, stebimumą ir seansų valdymą. Jums **nereikia** galimybių prieglobų vien tam, kad paleistumėte
priglobtąjį agentą.

**Galimybių prieglobos** reikalingos tik tada, kai norite, kad „Agent Service“ naudotų **klientui priklausančius
išteklius** vietoj „Microsoft“ valdomos saugyklos. Jei jums tinka numatytoji
„Microsoft“ valdoma saugykla, vektorių paieška ir pokalbių saugojimas, **galimybių prieglobos
konfigūruoti nereikia.**

Jei jūsų organizacija reikalauja **duomenų suverenumo, atitikties kontrolės priemonių arba saugyklos jūsų nuosavuose
„Azure Cosmos DB“, „Azure Storage Account“ ir „Azure AI Search“ ištekliuose,**, tuomet
sukonfigūruokite galimybių prieglobas, kad „Agent Service“ būtų prijungta prie šių išteklių.
Tinklo konfigūraciją pasirinkite atskirai: privatus tinklas palaikomas taikant pagrindinę arba standartinę sąranką,
atsižvelgiant į [tinklo reikalavimus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Trumpai tariant:

> Priglobtasis **agentas** apibūdina *kur veikia jūsų agentas.*. Galimybių **priegloba** apibūdina, *kur saugomi
> jūsų agento duomenys.*.

| Sritis | Priglobtasis agentas | Galimybių priegloba |
|---------|--------------|-----------------|
| Skaičiavimo ištekliai / mastelio keitimas / tapatybė | ✅ Suteikiama | — |
| Stebimumas / sekimas | ✅ Suteikiama | — |
| Pokalbių ir gijų seansų valdymas | ✅ Suteikiama | Nukreipia į *pasirinktą saugojimo vietą* |
| Kur saugoma pokalbių istorija | Pagal numatytuosius parametrus valdoma „Microsoft“ | Jūsų „Azure Cosmos DB“ |
| Kur saugomi įkelti failai | Pagal numatytuosius parametrus valdoma „Microsoft“ | Jūsų „Azure Storage Account“ |
| Kur saugomos vektorių įterptys | Pagal numatytuosius parametrus valdoma „Microsoft“ | Jūsų „Azure AI Search“ |
| Būtina agentui paleisti? | Tik pasirinkus priglobtojo agento tipą | ❌ Ne – pasirenkama |
| Būtina duomenų suverenumui užtikrinti / Savo saugykla? | ❌ Vien jos nepakanka | ✅ Taip |

---

## 4. Pagrindinė ir standartinė agento sąranka

Foundry apibūdina dvi duomenų konfigūracijas kaip **pagrindinę** ir **standartinę** agento sąranką.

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

### Kada pakanka pagrindinės sąrankos (be galimybių prieglobos)

- Kuriant, prototipuojant ir testuojant.
- Vidiniams įrankiams, kai „Microsoft“ valdoma saugykla atitinka jūsų duomenų tvarkymo politiką.
- Norite greičiausio kelio iki veikiančio agento ir kuo mažiau infrastruktūros.

### Kada reikia standartinės sąrankos (su galimybių prieglobomis)

- **Duomenų suverenumas** – palaikomi „Agent Service“ duomenys turi likti jūsų „Azure“ prenumeratos/regione.
- **Saugumo kontrolė** – privalote naudoti savo saugyklos paskyras, duomenų bazes ir paieškos tarnybas.
- **Atitiktis** – jums taikomi reguliavimo arba organizaciniai reikalavimai dėl duomenų saugojimo vietos.

Vien privataus tinklo nereikia, kad prireiktų standartinės sąrankos. Ir pagrindinė, ir standartinė sąranka palaiko
savo virtualiuosius tinklus; standartinė sąranka papildomai saugo palaikomus agento duomenis jūsų ištekliuose.

> **„Microsoft“ rekomendacija:** naudokite *atskiras* „Foundry“ paskyras ir/projektus standartinei ir
> pagrindinei sąrankai. Esami agentų apibrėžimai, failai, pokalbiai ir vektorių saugyklos **nebus
> perkelti** pakeitus saugyklą. Neeksperimentuokite su veikiančiu 4 pamokos projektu.

---

## 5. Kaip veikia galimybių prieglobos

Galimybių **priegloba** yra antrinis išteklius, konfigūruojamas **dviem lygiais:**: „Foundry“ **paskyros**
ir „Foundry“ **projekto**. Ji nurodo „Agent Service“, kur saugoti ir apdoroti agento duomenis:
pokalbių istoriją, įkeltus failus ir vektorių saugyklas.

Svarbiausios dvi taisyklės:

1. **Pirma paskyros, tada projekto lygis.** Negalite sukurti projekto lygio galimybių prieglobos, kol nėra
   paskyros lygio galimybių prieglobos.
2. **Konfigūracija nepaveldima.** „ **Projekto** galimybių priegloba yra tai, ką „Agent Service“
   iš tikrųjų nuskaito, kad nuspręstų, kuriuos saugyklos,/pokalbių ir/vektorių išteklius naudoti. Paskyros lygio
   ryšiai *nėra* automatiškai naudojami projekte – projekto galimybių priegloboje reikia
   aiškiai į juos nurodyti.

### Ryšiai, reikalingi standartinei sąrankai

Galimybių prieglobos nurodo **ryšius,** (sukurtus jūsų „Foundry“ paskyroje/arba projekte,) kurie nukreipia į
jūsų „Azure“ išteklius:

| Galimybių prieglobos ypatybė | Saugo | Jūsų „Azure“ išteklius |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agento apibrėžimus ir pokalbių istoriją | „Azure Cosmos DB“ |
| `storageConnections` | Failų įkėlimus / „Blob“ saugyklą | „Azure Storage Account“ |
| `vectorStoreConnections` | Vektorių įterptis paieškai/Paiešką | „Azure AI Search“ |
| `aiServicesConnections` *(pasirinktinai)* | Jūsų modelių diegimus | „Azure OpenAI“ |

Kiekviename ryšyje turi būti nurodytas tarnybos `authType`, `category`, `target` (galinis **URL,**, o ne
ištekliaus ID), ir turi būti užpildytas `metadata.ResourceId` (visas „Azure“ ištekliaus ID,) kitaip „Agent Service“
negalės vykdymo metu rasti ištekliaus.

### Galimybių prieglobų konfigūravimas (valdymo plokštumoje)

Naujai bandomajai aplinkai naudokite „Microsoft“ [standartinės sąrankos „Bicep“ šabloną](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Jis parengia arba prijungia saugyklos tarnybas, sukonfigūruoja ryšius ir vaidmenų priskyrimus,
taip pat reikiama tvarka sukuria galimybių prieglobas. Prieš diegdami peržiūrėkite šablono parametrus: **prieš**
diegdami pasirinkite palaikomą `gpt-5.1` modelio versiją ir jūsų regionui skirtą pajėgumą, užuot sutikę su numatytuoju modeliu, ir peržiūrėkite pasirenkamus telemetrijos išteklius.
Už juos gali būti taikomi mokesčiai net jei niekas neiškviečia agento. Vietoj viešojo tinklo šablono naudokite
reikiamą [privataus tinklo sąranką](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
.

Toliau pateiktos **Azure Resource Manager** užklausos parodo tik du galimybių prieglobos komponento
išteklius; jos **ne** sukuria pagrindinių paslaugų, teisių ar ryšių. Pirmiausia
sukurkite **paskyros** galimybių prieglobos komponentą ir palaukite, kol jis bus sėkmingai parengtas:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Tada sukurkite **projekto** galimybių prieglobos komponentą, kuriame nurodomi jūsų ryšiai:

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

> **Atminkite šiuos apribojimus:**
> - **Po vieną galimybių prieglobos komponentą kiekvienai aprėpčiai.** Antras komponentas toje pačioje aprėptyje grąžina `409 Conflict`.
> - **Atnaujinimų nėra.** Norėdami pakeisti konfigūraciją, turite **ištrinti ir sukurti iš naujo** galimybių prieglobos komponentą.
> - **Ištrynimas yra negrįžtamas.** Ištrynus galimybių prieglobos komponentą agentai nebegali pasiekti failų,
>   pokalbių ir vektorių saugyklų, į kurias jis nurodė.

### Patikrinkite, ar viskas veikia

Sukonfigūravę pradėkite bandomąjį pokalbį ir patikrinkite, ar:

- pokalbiai rodomi **jūsų Azure Cosmos DB**.
- įkelti failai rodomi **jūsų Azure Storage paskyroje**.
- vektorių duomenys rodomi **jūsų Azure AI Search indekse**.

---

## 6. Atminties ir konteksto valdymas

„Seansų valdymas“ (yra Hosted Agent funkcija,) o „kur saugomos gijos“ (yra Capability Host
atsakomybė, ir kartu jos suteikia jūsų agentui) atmintį **atmintį**:

- Foundry **pokalbyje** saugomi surikiuoti pokalbio elementai. Arba Responses API gali
  susieti iškvietimus naudodama `previous_response_id`, kaip atliekant 4 pamokos veikimo bandymus. Tai nėra tas pats, kas savavališkos proceso būsenos saugojimas ar visų ankstesnių pokalbių įsiminimas.
  tas pats, kas savavališkos proceso būsenos saugojimas ar visų ankstesnių pokalbių įsiminimas.
- Naudojant **pagrindinę sąranką**, gijos/pokalbio būsena saugoma Microsoft valdomoje saugykloje.
- Naudojant **standartinę sąranką**, ta pati būsena išsaugoma **jūsų Azure Cosmos DB** per
  `threadStorageConnections` — taip gaunama patvari, užklausomis pasiekiama ir suvereni pokalbių istorija.

4 pamokos **ChatKit gija** yra atskiras įrašas vidinės SQLite duomenų bazės sistemoje. Jos
naujausi elementai atkuriami pateikus kitą užklausą. Capability Host **ne** perkelia tos
duomenų bazės, sekimo duomenų, MCP srauto ar išorinių įrankių duomenų į Cosmos DB. Planuodami saugojimo trukmę, prieigą ir ištrynimo taisykles, atsižvelkite į šias kopijas
atskirai, planuodami saugojimo trukmę, prieigą ir ištrynimo taisykles.

**Ilgalaikė atmintis (peržiūros versija).** Pokalbyje prisimenamas vienas susirašinėjimas. Norėdami įsiminti naudotojo faktus
atskiruose pokalbiuose, naudokite Foundry atminties saugyklą, aptariamą
[14 pamokoje](../lesson-14-memory-and-skills/README.md).

---

## 7. Valdymo ir saugos kontrolinis sąrašas

Naudokite šį kontrolinį sąrašą, kai perkeliate priglobtą agentą iš prototipo į gamybos aplinką:

- [ ] **Dokumentuokite agento tipą ir vykdymo aplinkos pasirinkimą;** nekelkite į gamybos aplinką peržiūros versijos vykdymo aplinkų, pvz.,
      Microsoft Copilot harness **(peržiūros versijos)** Foundry aplinkoje.
- [ ] **Pasirinkite pagrindinę arba standartinę sąranką** remdamiesi 4 skyriaus klausimais ir užfiksuokite sprendimą.
- [ ] **Duomenų suverenumą:** jei reikia, sukonfigūruokite Capability Hosts, kad pokalbių istorija
      (Cosmos DB,)failai (Storage,)o vektoriai (AI Search) liktų jūsų prenumeratos/regione.
- [ ] **Privatusis tinklas:** pasirinkite palaikomą savo virtualiojo tinklo konfigūraciją pagrindinei arba
      standartinei sąrankai ir peržiūrėkite išeinančius ryšius, užuot darę prielaidą, kad visas įrankių srautas lieka
      jūsų tinkle.
- [ ] **RBAC:** suteikite tik būtiniausias teises. Kuriant galimybių prieglobos komponentus reikia **Contributor** teisių
      Foundry paskyroje; norint suteikti prieigą prie Azure išteklių, reikia **User Access Administrator**
      arba **Owner**.
- [ ] **Priglobtų MCP įrankių valdymas:** peržiūrėkite kiekvieną MCP serverį, kurį gali iškviesti agentas, ir nustatykite
      **patvirtinimo režimą** (žr. 8 skyrių). Niekada neleiskite gamybos agentui naudoti neperžiūrėto išorinio įrankio.
- [ ] **Stebimumas:** patikrinkite, ar sekimas/ir telemetrija įjungti (3 pamokoje,) kad galėtumėte audituoti įrankių iškvietimus.
- [ ] **Kaina:** Jūsų valdomų išteklių (Cosmos DB, AI Search ir Storage) išlaidos priskiriamos *jūsų* prenumeratai —
      nustatykite jų dydį ir stebėkite. Pagrindinėje sąrankoje saugykla įtraukta į valdomą paslaugą.

---

## 8. Priglobti MCP įrankiai ir patvirtinimo darbo sekos

4 pamokos kūrėjų įvedimo į darbą agentas jau naudoja **priglobtą MCP įrankį** — tai
[Microsoft Learn MCP serveris](https://learn.microsoft.com/en-us/training/support/mcp) — pridėtas naudojant:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **Model Context Protocol (MCP)** yra atviras standartas, leidžiantis agentui aptikti ir iškviesti
išorinius įrankius per vieningą sąsają. **Priglobti MCP įrankiai** leidžia Foundry iškviesti MCP serverį
agento vardu. Gamybinėje aplinkoje svarbūs du valdymo svertai:

- **`approval_mode`** — nustato, ar žmogus,/kuris iškviečia įrankį, turi patvirtinti kiekvieną jo iškvietimą.
  - `never_require` Patogu naudoti su patikimu, tik skaitomu serveriu, pvz., Microsoft Learn.
  - Jei serveriai gali **rašyti** arba pasiekti slaptas sistemas, reikalaukite patvirtinimo, kad iškvietimas būtų
    peržiūrėtas prieš jį vykdant. Tai jūsų **patvirtinimo darbo seka**.
- **Serverių leidžiamųjų sąrašų sudarymas** — junkite tik peržiūrėtus ir patikimus MCP serverius. MCP serverio
  URL laikykite tokia pačia gamybinės aplinkos priklausomybe kaip ir bet kurią kitą.

> **Projektavimo užduotis:** pakeiskite politiką popieriuje į `always_require`. Kur rodytumėte
> įrankio pavadinimą ir argumentus, kaip autentifikuotumėte tikrintoją ir kaip jo patvirtinimą arba atmetimą nusiųstumėte
> agentui? 4 pamokos tekstinis ChatKit adapteris **ne** įgyvendina šį abipusį procesą;
> vien pakeitus vėliavėlę patvirtinimo sąsaja neatsiras.

---

## Kas patikrinta

Patikrinta 2026 m. gruodžio 10 d. naudojant `azd` 1.40.2 ir `azure.ai.agents` 1.3.1 versijas laikinoje
Microsoft Foundry aplinkoje, naudojant 4 pamokos agentą.

- **Atlikta realioje aplinkoje:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ir `delete --force`.
- **Atlikta realioje aplinkoje per SDK, o ne CLI:** kuriant, pateikiant sąrašą ir rodant seansą. Prisijungimo delsa
  bandomajame kompiuteryje lėmė, kad atitinkami `azd ai agent sessions create`, `list` ir `show` iškvietimai kartais nepavyko, todėl
  tikslios komandos, pateiktos skiltyje [Priglobto agento eksploatavimas](#operate-a-deployed-hosted-agent) nebuvo
  patikrintos realioje aplinkoje šioms trims antrinėms komandoms (jos nurodytos CLI žinyne).
- **Neatlikta:** standartinės sąrankos su Capability Hosts (3–5 skyriuose), savo valdomos saugyklos ir
  valdymo kontrolinio sąrašo. Šiuos skyrius laikykite projektavimo gairėmis ir prieš vykdydami bet kurią komandą savo aplinkoje patikrinkite ją susietame
  Learn puslapyje.

---

## Praktinės užduotys

1. **Klasifikuokite scenarijų.** Kiekvienam iš šių scenarijų nuspręskite, ar tinka *pagrindinė,* ar *standartinė* sąranka, ir pagrįskite pasirinkimą:
   (a) programavimo maratono demonstracijai, (b) sveikatos priežiūros įstaigos įvedimo į darbą asistentui, tvarkančiam PII, (c) vidiniam
   DUK robotui, (d) banko agentui, kuris privalo laikyti visus duomenis regione.
2. **Susiekite saugyklas.** 4 pamokos agento atveju nurodykite, kuri galimybių prieglobos komponento ypatybė saugotų
   jo (a) pokalbių istoriją, (b) įkeltus darbuotojų failus, (c) vektorių įterpinius.
3. **Sukurkite patvirtinimo darbo seką.** Pridėkite prie agento hipotetinį MCP įrankį „create Jira ticket“.
   Ką `approval_mode` naudotumėte ir kodėl?
4. **Kainos kompromisas.** Parašykite du ar tris sakinius apie išlaidų pasekmes, jei didelio srauto agentui pereinama nuo pagrindinės
   sąrankos prie standartinės.
5. **Klasifikuokite scenarijų: prompt agent, prompt agent + Copilot harness ar hosted agent.**
   Pasirinkite sprendimą šiems atvejams: (a) DUK, kuriuose naudojami palaikomi paieškos įrankiai, (b) tik peržiūros versijoje galimam eksperimentui, kuris ieško
   failų naudodamas įgūdžius ir apvalkalo komandas, ir (c) gamybinei įvedimo į darbą darbo eigai su tinkinta
   tarpine programine įranga, patvirtinimais ir specializuotais perdavimais. Paaiškinkite, kas atsakingas už orkestravimą ir kodėl
   Microsoft Copilot harness **(peržiūros versija)** Foundry aplinkoje nėra tinkamas pasirinkimas gamybai.

---

## Ištekliai

- [Standartinės sąrankos Bicep šablonas ir būtinosios sąlygos](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability Hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standartinė agento sąranka (integruotas pasirengimas įmonei)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Naudokite savo išteklius](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Agentų aplinkos nustatymas (pagrindinė ar standartinė sąranka)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Privataus tinklo nustatymas Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ryšio su projektu pridėjimas](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP serveris](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service apžvalga](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agentai Foundry Agent Service aplinkoje](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copilot harness naudojimas su prompt agentais (peržiūros versija)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness pranešimas ir priglobtų agentų atsparumas](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harness naudojantys agentai Copilot Studio aplinkoje](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copilot deklaratyviųjų ir tinkintojo modulio agentų palyginimas](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework integravimas su Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ilgai veikiančių priglobtų agentų atsparumas](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service tinklo parinktys](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Priglobtas agentas jūsų AKS klasteryje (peržiūros versija)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — žr. [8 pamoką](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio aplinkos karkasai](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Perėjimas prie Microsoft Copilot harness Copilot Studio aplinkoje (peržiūros versija)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Išteklių pašalinimas:** Jei parengėte atskirą laboratorijos aplinką, peržiūrėkite jos išteklius ir, baigę darbą, pašalinkite laboratorijos
išteklių grupę. Ištrynus tik agentą, toliau bus skaičiuojamos jūsų valdomų
paieškos, duomenų bazės, saugyklos ir stebėjimo išteklių išlaidos. Bendrinamų išteklių netrinkite.

**Ankstesnė:** [4 pamoka — Agentų diegimas](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Kita:** [6 pamoka — Microsoft įrankių rinkinys](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Atsakomybės apribojimas**:
Šis dokumentas buvo išverstas naudojant dirbtinio intelekto vertimo paslaugą [Co-op Translator](https://github.com/Azure/co-op-translator). Nors siekiame tikslumo, prašome atkreipti dėmesį, kad automatiniai vertimai gali turėti klaidų ar netikslumų. Originalus dokumentas jo gimtąja kalba laikomas autoritetingu šaltiniu. Svarbiai informacijai rekomenduojama naudoti profesionalų žmogiškąjį vertimą. Mes neatsakome už jokius nesusipratimus ar neteisingą interpretaciją, kilusią naudojantis šiuo vertimu.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->