# 5&#46; õppetund&#58; tootmiskeskkonna hallatavad agendid — salvestusruum, mälu ja juhtimine

Õppetunnis [4&#46; õppetunnis](../lesson-4-agentdeployment/README.md) juurutasid arendajate sisseelamisagendi
agendina, mis on **Microsoft Foundry hallatav agent** ning lisasid sellele ChatKiti kasutajaliidese&#46; See
õppetund vastas küsimusele *"kuidas agent tootmisse viia?"*. See õppetund vastab järgmistele küsimustele
ettevõtte kontekstis&#58; **Kus minu agendi andmeid talletatakse? Kes neid haldab? Kuidas täita vastavus&#45;,
võrgu&#45; ja juhtimisnõudeid?**

Selle õppetunni kõige olulisem mõte on erinevus **hallatava agendi** ja
**võimekuse hosti** vahel — need on kaks kergesti segiaetavat mõistet, mis lahendavad täiesti erinevaid
probleeme&#46;

## Õpieesmärgid

Õppetunni lõpuks oskad&#58;

- selgitada, mida **hallatav agent** pakub (Microsofti hallatav käituskeskkond) ja mida see **ei**.
- valida, kelle hallata jääb orkestreerimine&#58; prompt&#45;agent, Microsoft Copiloti **(eelversiooni)** Foundry
  raamistik või sinu hallatava agendi kood&#46;
- selgitada, mis on **võimekuse host** ja millal seda täpselt vajad&#46;
- valida järgmiste vahel&#58; **agendi põhihäälestus** (Microsofti hallatav salvestusruum) ja **agendi standardhäälestus**
  (sinu hallatavad Azure&#39;i ressursid).
- mõista, kuidas **vestluste ajalugu, failide üleslaadimised ja vektorihoidlad** talletatakse ning kuidas
  suunata need ümber oma Azure Cosmos DB&#45;sse, Azure Storage&#39;i ja Azure AI Searchi&#46;
- rakendada juhtimiskontrolle&#58; andmete suveräänsus, privaatvõrgundus ja **hallatava MCP&#45;tööriista kinnitamine**.

---

## Eeldused

1. Läbitud on [4&#46; õppetund](../lesson-4-agentdeployment/README.md) — sul on juurutatud hallatav agent&#46;
2. Microsoft Foundry **projekt ning Azure&#39;i konto, millel on ressursside loomise õigus** ja Azure&#39;i konto, millel on ressursside loomise õigus
   (Cosmos DB, Storage, Azure AI Search) ning tellimuses rollide määramise õigus/ressursirühm&#46;
3. **Azure CLI** autenditud&#58; `az login` (ja `az account set --subscription <id>` kui sul on
   rohkem kui üks tellimus).
4. Kui järgid valikulist ettevalmistusprotseduuri, **Azure CLI ja Bicep** ning valitud mudeli, SKU ja piirkonna jaoks kvoot&#46; Selle õppetunni jaoks pole vaja Pythoni pakette installida&#46;
   selle õppetunni jaoks pole vaja Pythoni pakette installida&#46;

> See õppetund käsitleb peamiselt kontseptsioone ja juhtimistasandit&#46; Saad selle algusest lõpuni läbi lugeda ilma midagi
> ette valmistamata ning teha praktilised harjutused siis, kui oled valmis konfigureerima
> standardhäälestust&#46;

---

## 1&#46; Hallatavad agendid&#58; mida Foundry sinu eest haldab

Hallatav **agent** on agent, mille *käituskeskkonda* haldab täielikult Microsoft
Foundry Agent Service&#46; Hallatava agendi juurutamisel (nagu tegid 4&#46; õppetunnis)pakub Foundry järgmist&#58;

- **Arvutusressursid** — käituskeskkond, kus käivitatakse sinu agendi kood ja tööriistad&#46;
- **Arvutusressursside suuruse määramine** — Foundry haldab liivakastide eraldamist; 4&#46; õppetunni `azure.yaml` taotlused
  määravad iga liivakasti protsessori ja mälu&#46;
- **Identiteet** — agendil on hallatav identiteet, millega ta autentib end Azure&#39;is ilma saladusi kasutamata&#46;
- **Jälgitavus** — jäljed ja telemeetria (vaata 3&#46; õppetunni jälgitavuse jaotist).
- **Seansihaldus** — platvorm haldab hallatavaid seansse&#46; Kutsujad peavad siiski määrama
  vestluse, siduma vastused omavahel või saatma järgmise vooru jaoks vajaliku ajaloo&#46;

> **Oluline:** Sa **ei** pea võimekuse hosti konfigureerima lihtsalt selleks, et *käitada* hallatavat
> agenti&#46; Hallatav agent töötab kohe Microsofti hallatavas taristus&#46;

> **Majutamise võimalus (eelversioon).** Vaikimisi haldab Foundry ka arvutusressursse&#46; Kui sinu
> organisatsioon peab käitama agentide töökoormusi enda Kubernetes&#45;klastri piires, saab Foundry majutada
> sama konteineragendi sinu hallatavas **AKS&#45;klastris**. See tähendab, et klastri haldamise eest vastutad sina
> ja funktsioonid erinevad&#46; Vaata [8&#46; õppetundi](../lesson-8-hosted-agents-on-aks/README.md).

### Juurutatud hallatava agendi kasutamine

4&#46; õppetunni **lähtestatud juurutuskataloogis** vaata versiooni ja selle kutsutavat
lõpp&#45;punkti&#46; `show` näitab, kas versioon on aktiivne; `endpoint show` näitab, kuidas kliendid saavad selleni
jõuda&#46; Kumbki käsk ei saada mudelile päringut&#46;

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Kasuta `agent_session_id` tagastatud väärtust, mille annab `create` allpool oleva `SESSION_ID` käsu jaoks (Bash)&#46; See seanss on
virtuaalmasinast eraldatud liivakast, **mitte** transkriptsioon&#46; Tavaliselt loob selle sinu eest esimene käivitamine;
loo seanss selgesõnaliselt, kui pead faili ette valmistama enne esimest päringut&#46;

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` vabastab kasutusel olevad arvutusressursid ja säilitab tavalise seansi failid; `delete` lõplikult
eemaldab seansi ja selle failid&#46; Kumbki pole asendus Responses&#45;vestluse kustutamisele&#46;
Foundry skaleerib **seansi**, mitte koopia kohta&#58; 4&#46; õppetunni protsessori&#45; ja mälueraldise eest esitatakse arve
iga aktiivse liivakasti eest, sealhulgas jõudeoleku eest kuni peatamiseni&#46; Kontrolli [hallatavate agentide piirkondlikku
saadavust ja hinda](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
enne juurutuspiirkonna valimist&#46; Selle harjutuse jaoks pole eelversiooni sätteid vaja&#46;
Agendi automaatseks käivitamiseks ajakava või sündmuse alusel vaata [10&#46; õppetund&#58; rutiinid](../lesson-10-routines/README.md) (eelversioon).
Tõmbepäringute hindamisväravate, suitsutestide, etapiviisilise juurutamise ja edutamise kohta vaata
[13&#46; õppetund&#58; CI/ja agentide CD](../lesson-13-agent-cicd/README.md).

---

## 2&#46; Hallatav agent, prompt&#45;agent või Copiloti raamistik?

1&#46; õppetunnis [1&#46; õppetund](../lesson-1-agent-design/README.md#choosing-an-agent-type)valisid agendi tüübi
enne juurutuse üksikasjade valimist&#46; Hallatav **agent** puudutab seda, *kus sinu agent töötab*, aga
tüüp ja käituskeskkonna valik määravad ka **selle, kelle hallata jääb orkestreerimine**. Foundry majutamine
ei tähenda, et Foundry määrab sinu koodi juhtvoo&#46;

| Valik Foundrys | Kelle hallata jääb orkestreerimine? | Mida sina hooldad | Vali see, kui |
|---|---|---|---|
| **Prompt&#45;agent** | Foundry koordineerib konfigureeritud mudelit ja toetatud tööriistu | Versioonihaldusega määratlus&#58; mudel, juhised ja tööriistad | Konfiguratsioon katab ülesande |
| **Prompt&#45;agent Microsoft Copiloti raamistikuga (eelversioon)** | Microsoft haldab juhitavat tsüklit, tööriistu, oskusi, liivakasti tööruumi ja sisseehitatud alamagentide delegeerimist | Prompt&#45;agendi määratlus ning üle vaadatud tööriistad ja oskused | Sul on vaja mitmeastmelist tööd tööriistade, oskuste, failide või käskudega, ilma et peaksid käituskeskkonda haldama |
| **Hallatav agent** | Sina haldad raamistiku ja rakenduse juhtvoogu; Foundry haldab majutamist | Kood, konteiner, sõltuvused, vahevara ja taastumiskäitumine | Sul on vaja kohandatud olekut, hargnemist, inimeste kinnitusi, üleandmisi või mitme agendi orkestreerimist |

Raamistik on **prompt&#45;agendi käituskeskkonna valik,**, mitte eraldi agendi tüüp&#46; Prompt&#45;agendid
raamistikuga või ilma selleta käivitatakse Responses API kaudu&#46; Vali hallatav agent, kui
pead haldatud tsükli konfigureerimise asemel muutma raamistikku, sõltuvusi või
protsessimudelit&#46; Hallatavate agentide pikaajaline töökindlus muutus üldiselt kättesaadavaks
**28&#46; oktoobril 2026**; sinu rakendus vajab endiselt kontrollpunkte ja kaitset toimingu korduva käivitamise eest&#46;
Seda ei lubata kasutusele pelgalt vestluse säilitamisega&#46;

> **Oluline:** Microsoft Copiloti raamistik Foundrys on **(eelversioon)**. Vali see ainult
> agendi loomisel; olemasoleva agendi vahetamine pole toetatud&#46; Oma mudeli kasutamine pole
> toetatud ja Microsoft ei soovita seda eelversiooni käituskeskkonda tootmiskoormuste jaoks&#46;

Hoia andmetega seotud otsus eraldi&#46; **Võimekuse hostid** määravad endiselt, kus asuvad toetatud Agent Service&#39;i
andmed, olenemata valitud agendi tüübist; need ei vali orkestreerimismootorit&#46;
Raamistiku vestluse tööruum ei asenda püsivat väljundandmete salvestusruumi ning
võimekuse host ei suuna ümber iga liivakasti faili ega välise tööriista andmeid&#46;
Vaata üle iga ühendatud teenuse salvestusruumi&#45; ja kinnitamispiirangud&#46;

Copilot Studio pakub lisaks standardraamistikule ka Microsoft Copiloti raamistikku&#46;
Selle loomulikus keeles koostamise **(eelversioonis)**, oskustel, haakidel, sisseehitatud kooditõlgil ja mälul
**(on oma tugi ja kasutuspõhine Copiloti krediitide arveldamine&#46;)** on oma tugi ja kasutuspõhine Copiloti krediitide arveldamine&#46;
Studio täiendustoiming **(eelversioonis)** loob standardagendist uue raamistikuga agendi, mitte ei
vaheta olemasolevat agenti kohapeal&#46;
Ära kanna Foundry eelversiooni piiranguid ega arvelduse eeldusi üle teisele platvormile&#46;

---

## 3&#46; Hallatavad agendid ja võimekuse hostid

**Hallatavad agendid ja võimekuse hostid lahendavad erinevaid probleeme.**

**Hallatavad agendid** pakuvad Microsofti hallatavat käituskeskkonda, sealhulgas arvutusressursse, skaleerimist,
identiteeti, jälgitavust ja seansihaldust&#46; Sa **ei** pea hallatava agendi käitamiseks
võimekuse hoste kasutama&#46;

**Võimekuse hoste** on vaja ainult siis, kui soovid, et Agent Service kasutaks **kliendi omanduses olevaid
ressursse** Microsofti hallatava salvestusruumi asemel&#46; Kui vaikimisi kasutatav
Microsofti hallatav salvestusruum, vektorotsing ja vestluste püsimine sulle sobivad, **pole võimekuse hosti
konfigureerimine vajalik.**

Kui sinu organisatsioon nõuab **andmete suveräänsust, vastavuskontrolle või salvestamist enda
Azure Cosmos DB, Azure Storage Accounti ja Azure AI Searchi ressurssidesse,**, siis
konfigureeri võimekuse hostid, et ühendada Agent Service nende ressurssidega&#46;
Vali võrgundus eraldi&#58; privaatvõrgundus on toetatud nii põhihäälestuse kui ka standardhäälestusega,
järgides [võrgundusnõudeid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Ühe lausega&#58;

> hallatav **agent** puudutab seda, *kus sinu agent töötab*. võimekuse **host** puudutab seda, *kus sinu
> agendi andmed asuvad*.

| Murekoht | Hallatav agent | Võimekuse host |
|---------|--------------|-----------------|
| Arvutusressursid / skaleerimine / identiteet | ✅ Pakutakse | — |
| Jälgitavus / jäljed | ✅ Pakutakse | — |
| Vestluse ja lõime seansihaldus | ✅ Pakutakse | Ümbersuunamine *talletuskoha muutmine* |
| Kus vestluste ajalugu talletatakse | Vaikimisi Microsofti hallatav | Sinu Azure Cosmos DB |
| Kus üleslaaditud faile talletatakse | Vaikimisi Microsofti hallatav | Sinu Azure Storage Account |
| Kus vektormanuseid talletatakse | Vaikimisi Microsofti hallatav | Sinu Azure AI Search |
| Kas agendi käitamiseks on vajalik? | Ainult siis, kui valid hallatava agendi tüübi | ❌ Ei — valikuline |
| Andmete suveräänsuse jaoks vajalik / Oma salvestusruumi kasutamine? | ❌ Üksi ei piisa | ✅ Jah |

---

## 4&#46; Agendi põhi&#45; ja standardhäälestus

Foundry nimetab neid kahte andmekonfiguratsiooni **põhi&#45;** ja **standard&#45;** agendi häälestuseks&#46;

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

### Millal piirduda põhihäälestusega (võimekuse hosti pole vaja)

- Arendus, prototüüpimine ja testimine&#46;
- Sisetööriistad, mille puhul Microsofti hallatav salvestusruum vastab sinu andmekäitluseeskirjadele&#46;
- Soovid võimalikult kiiret teed toimiva agendini ja võimalikult vähe taristut&#46;

### Millal vajad standardhäälestust (Võimekuse hostid)

- **Andmete suveräänsus** — toetatud Agent Service&#39;i andmed peavad jääma sinu Azure&#39;i tellimuse/piirkonda&#46;
- **Turvakontroll** — pead kasutama enda salvestuskontosid, andmebaase ja otsinguteenuseid&#46;
- **Vastavus** — sul on regulatiivsed või organisatsioonilised nõuded andmete asukohale&#46;

Ainuüksi privaatvõrgundus ei nõua standardhäälestust&#46; Nii põhi&#45; kui ka standardhäälestus toetavad
sinu hallatavaid virtuaalvõrke; lisaks paigutab standardhäälestus toetatud agentide andmed sinu ressurssidesse&#46;

> **Microsofti soovitus:** kasuta *eraldi* Foundry kontosid/ja projekte standard&#45; ja
> põhihäälestuse jaoks&#46; Olemasolevaid agendimääratlusi, faile, vestlusi ega vektorihoidlaid **ei
> migrita** salvestusruumi vahetamisel&#46; Ära katseta oma toimiva 4&#46; õppetunni projektiga&#46;

---

## 5&#46; Kuidas võimekuse hostid töötavad

Võimekuse **host** on alamressurss, mille konfigureerid **kahel tasemel&#58;**: Foundry **konto**
ja Foundry **projekt**. See annab Agent Service&#39;ile teada, kuhu agentide andmeid salvestada ja töödelda&#58;
vestluste ajalugu, failide üleslaadimised ja vektorihoidlad&#46;

Kõige olulisemad on kaks reeglit&#58;

1. **Kõigepealt konto, siis projekt.** Projektitaseme võimekuse hosti ei saa luua, kui
   kontotaseme võimekuse hosti pole juba olemas&#46;
2. **Konfiguratsiooni ei pärita.** Agent Service loeb tegelikult **projekti** võimekuse hosti,
   et otsustada, milliseid salvestusruumi,/vestluse ja/vektorressursse kasutada&#46; Kontotaseme
   ühendusi *ei* kasutata projektis automaatselt — projekti võimekuse host peab neile
   selgesõnaliselt viitama&#46;

### Standardhäälestuseks vajalikud ühendused

Võimekuse hostid viitavad **ühendustele,** (mis on loodud sinu Foundry kontos/või projektis) ja osutavad
sinu Azure&#39;i ressurssidele&#58;

| Võimekuse hosti atribuut | Talletab | Sinu Azure&#39;i ressurss |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agendi määratlused ja vestluste ajalugu | Azure Cosmos DB |
| `storageConnections` | Failide üleslaadimised / blob&#45;salvestusruum | Azure Storage Account |
| `vectorStoreConnections` | Vektormanused otsingu jaoks/otsing | Azure AI Search |
| `aiServicesConnections` *(valikuline)* | Sinu enda mudelijuurutused | Azure OpenAI |

Igal ühendusel peab olema täidetud `authType`, `category`, `target` (teenuse **lõpp&#45;punkti URL,**, mitte
ressursi ID,)ning `metadata.ResourceId` (Azure&#39;i ressursi täielik ID,) muidu ei saa Agent Service
ressurssi käitusajal tuvastada&#46;

### Võimekuse hostide konfigureerimine (juhtimistasandil)

Uue testkeskkonna jaoks kasuta Microsofti [standardhäälestuse Bicepi malli](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
See loob või ühendab salvestusteenused, konfigureerib ühendused ja rollimäärangud
ning loob võimekuse hostid nõutud järjekorras&#46; Vaata enne juurutamist üle malli parameetrid&#58; **enne**
juurutamist vali toetatud `gpt-5.1` mudeliversioon ja oma piirkonna võimsus, selle asemel et
vaikemudeliga nõustuda, ning vaata üle valikulised telemeetriarssursid&#46; Sellega võivad kaasneda tasud
isegi siis, kui keegi agenti ei käivita&#46; Kasuta [privaatvõrgu häälestust](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
avaliku võrgu malli asemel, kui see on nõutud&#46;

Järgmised **Azure Resource Manager** päringud näitavad vaid kaht võimekushosti
ressursid; need **ei** loo aluseks olevaid teenuseid, õigusi ega ühendusi. Esmalt
looge **konto** võimekushost ja oodake, kuni see on edukalt ette valmistatud:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Seejärel looge **projekti** võimekushost, mis viitab teie ühendustele:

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

> **Meeles peetavad piirangud:**
> - **Üks võimekushost ulatuse kohta.** Teise loomine samas ulatuses tagastab `409 Conflict`.
> - **Uuendada ei saa.** Konfiguratsiooni muutmiseks peate **võimekushosti kustutama ja uuesti looma** .
> - **Kustutamine on pöördumatu.** Võimekushosti kustutamisel kaotavad agendid juurdepääsu failidele,
>   vestlustele ja vektorpoodidele, millele see osutas.

### Kontrollige, kas see töötab

Pärast konfigureerimist käivitage proovivestlus ja veenduge, et:

- Vestlused kuvatakse **teie Azure Cosmos DB-s**.
- Üles laaditud failid kuvatakse **teie Azure Storage'i kontol**.
- Vektorandmed kuvatakse **teie Azure AI Searchi indeksis**.

---

## 6. Mälu ja konteksti haldamine

„Seansihaldus” (Hosted Agenti funktsioon) ja „kus lõimesid talletatakse” (Capability Hosti
mõiste) koosmõju annab teie agendile **mälu**:

- Foundry **vestlus** sisaldab järjestatud vestluselemente. Teise võimalusena saab Responses API
  kõnesid aheldada `previous_response_id`, nagu Lesson 4 suitsutestides. See ei ole sama mis
  suvalise protsessioleku talletamine või kõigi varasemate vestluste meelespidamine.
- Põhihäälestuse korral **põhihäälestus**, lõime/vestlusolek asub Microsofti hallatavas salvestusruumis.
- Standardhäälestuse korral **standardhäälestus**, talletatakse sama olek püsivalt **teie Azure Cosmos DB-sse** kaudu
  `threadStorageConnections` — nii saate püsiva, päringutega otsitava ja suveräänse vestlusajaloo.

Lesson 4 **ChatKiti lõim** on taustaprogrammi SQLite'i andmebaasis eraldi kirje. Selle
hiljutised elemendid esitatakse järgmise päringu korral uuesti. Capability Host ei **vii** seda
andmebaasi, jälgi, MCP-liiklust ega väliste tööriistade andmeid Cosmos DB-sse. Arvestage nende koopiatega
säilitamis-, juurdepääsu- ja kustutuspoliitikaid kavandades eraldi.

**Pikaajaline mälu (eelvaade).** Vestlus jätab meelde ühe vestluse. Kasutaja faktide meeldejätmiseks
eri vestluste vahel kasutage Foundry mälupoodi, mida käsitletakse
[Lesson 14-s](../lesson-14-memory-and-skills/README.md).

---

## 7. Juhtimise ja turbe kontroll-loend

Kasutage seda kontroll-loendit, kui viite hostitud agendi prototüübist tootmiskeskkonda:

- [ ] **Dokumenteerige agendi tüüp ja käituskeskkonna valik;** ärge kasutage tootmiskeskkonnas eelvaate käituskeskkondi, nagu
      Microsoft Copiloti harness **(eelvaade)** Foundrys.
- [ ] **Otsustage põhi- või standardhäälestuse kasuks** jaotise §4 küsimuste põhjal ning dokumenteerige otsus.
- [ ] **Andmesuveräänsus:** vajaduse korral konfigureerige Capability Hostid nii, et vestluste ajalugu
      (Cosmos DB-s,)failid (Storage'is)ja vektorid (AI Searchis) jääksid teie tellimuse/piirkonda.
- [ ] **Privaatvõrgundus:** valige põhi- või standardhäälestuse jaoks toetatud BYO virtuaalvõrgu konfiguratsioon
      ning vaadake üle väljaminevad sõltuvused, selle asemel et eeldada, et kogu tööriistaliiklus jääb
      teie võrgu sisse.
- [ ] **RBAC:** andke minimaalsed õigused. Võimekushostide loomiseks on vaja **Contributori rolli** Foundry kontol; Azure'i ressurssidele juurdepääsu määramiseks on vaja
      rolli **User Access Administrator**
      või **Owneri rolli**.
- [ ] **Hostitud MCP-tööriistade juhtimine:** vaadake üle iga MCP-server, mida teie agent saab kasutada, ja määrake
      **kinnitusrežiim** (vt §8). Ärge kunagi lubage tootmisagendil kasutada üle vaatamata välist tööriista.
- [ ] **Jälgitavus:** veenduge, et jälitamine/ja telemeetria oleksid sisse lülitatud (Lesson 3-s,) et saaksite tööriistakutseid auditeerida.
- [ ] **Kulu:** BYO-ressursside ((Cosmos DB, AI Search, Storage)) eest esitatakse arve *teie* tellimusele —
      määrake nende suurus ja jälgige neid. Põhihäälestuse korral kuulub salvestusruum hallatud teenuse juurde.

---

## 8. Hostitud MCP-tööriistad ja kinnitamise töövood

Lesson 4 arendaja sisseelamisagent kasutab juba **hostitud MCP-tööriista** —
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) — mis lisati järgmiselt:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

See **Model Context Protocol (MCP)** on avatud standard, mis võimaldab agendil ühtse liidese kaudu avastada ja kasutada
väliseid tööriistu. **Hostitud MCP-tööriistad** võimaldavad Foundryl agendi nimel MCP-serverit kasutada
. Tootmiskeskkonnas on olulised kaks juhtimishooba:

- **`approval_mode`** — määrab, kas inimene/peab iga tööriista kasutuskutse heaks kiitma.
  - `never_require` on mugav usaldusväärse, kirjutuskaitstud serveri, näiteks Microsoft Learni puhul.
  - Serverite puhul, mis saavad **kirjutada** või pääsevad ligi tundlikele süsteemidele, nõudke kinnitust, et kutse
    vaadataks enne käivitamist üle. See on teie **kinnitamise töövoog**.
- **Serverite lubatud loend** — ühendage ainult MCP-serverid, mille olete üle vaadanud ja mida usaldate. Käsitlege MCP
  URL-i nagu mis tahes muud tootmissõltuvust.

> **Projekteerimisharjutus:** muutke poliitikat paberil nii, et selle väärtuseks oleks `always_require`. Kus kuvaksite
> tööriista nime ja argumendid, autentiksite ülevaataja ning saadaksite tema kinnituse või tagasilükkamise
> agendile tagasi? Lesson 4 ainult tekstipõhine ChatKiti adapter ei **rakenda** seda edasi-tagasi suhtlust;
> ainult lipu muutmine ei loo kinnitusliidest.

---

## Mida kontrolliti

Kontrollitud 10. detsembril 2026 versioonidega `azd` 1.40.2 ja `azure.ai.agents` 1.3.1 ajutise
Microsoft Foundry projekti vastu, kasutades Lesson 4 agenti.

- **Käivitati päriselt:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ja `delete --force`.
- **Käivitati päriselt SDK kaudu, mitte CLI kaudu:** seansi luues, loetledes ja kuvades. Testmasina sisselogimisviivitus põhjustas samaväärsete
  käskude `azd ai agent sessions create`, `list` ja `show` kutsete aeg-ajalt ebaõnnestumise, seega
  jaotises kirjeldatud täpseid käske [Hostitud agendi käitamine](#operate-a-deployed-hosted-agent) ei ole
  nende kolme alamkäsu puhul päriselt kontrollitud (need käsud on CLI spikris olemas).
- **Ei käivitatud:** standardhäälestust Capability Hostidega (jaotised 3–5), oma salvestusruumi kasutamist ning
  juhtimise kontroll-loendit. Käsitlege neid jaotisi juhistena ning kontrollige lingitud
  Learn'i lehelt enne käivitamist, kas iga käsk sobib teie keskkonnaga.

---

## Praktilised harjutused

1. **Liigitage stsenaarium.** Otsustage iga järgmise juhtumi puhul, kas sobib *põhi-* või *standard* häälestus, ja põhjendage otsust:
   (a) häkatoni demo, (b) tervishoiu sisseelamisassistent, mis käsitleb isikuandmeid, (c) ettevõttesisene
   KKK-bot, (d) pangaagent, mis peab hoidma kõiki andmeid oma piirkonnas.
2. **Kaardistage salvestusruum.** Loetlege Lesson 4 agendi puhul, milline võimekushosti atribuut talletaks
   selle (a) vestluste ajaloo, (b) üles laaditud töötajate failid, (c) vektorpõimingud.
3. **Kavandage kinnitamise töövoog.** Lisage agendile hüpoteetiline „loo Jira pilet” MCP-tööriist.
   Mida `approval_mode` kasutaksite ja miks?
4. **Kulude kompromiss.** Kirjutage kaks või kolm lauset selle kohta, milline on suure liiklusega agendi põhi-
   häälestuselt standardhäälestusele ülemineku mõju kuludele.
5. **Liigitage stsenaarium: prompt-agent, prompt-agent + Copiloti harness või hostitud agent.**
   Valige lahendus (a) toetatud otsingutööriistu kasutava KKK jaoks, (b) ainult eelvaates oleva katse jaoks, mis uurib
   faile oskuste ja shell-käskude abil, ning (c) tootmiskeskkonna sisseelamise töövoo jaoks, millel on kohandatud
   vahevara, kinnitused ja spetsialistidele üleandmised. Selgitage, kellele kuulub orkestreerimine ja miks
   Microsoft Copiloti harnessi **(eelvaade)** Foundrys ei ole tootmiskeskkonna valik.

---

## Ressursid

- [Standardhäälestuse Bicepi mall ja eeltingimused](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hostid — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardagendi häälestus (sisseehitatud ettevõttevalmidus)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Kasutage oma ressursse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Agendikeskkonna häälestamine (põhi- ja standardhäälestus)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service'i privaatvõrgunduse häälestamine](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ühenduse lisamine projekti](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service'i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt-agendid Foundry Agent Service'is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti harnessi kasutamine prompt-agentidega (eelvaade)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti harnessi teadaanne ja hostitud agentide vastupidavus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti harnessi toel agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service'iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pikaajaliste hostitud agentide vastupidavus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service'i võrgundusvalikud](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostitud agent teie enda AKS-klastris (eelvaade)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — vt [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnessid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Microsoft Copiloti harnessile üleminek Copilot Studios (eelvaade)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Puhastamine:** Kui seadistasite spetsiaalse laborikeskkonna, vaadake selle ressursid üle ja kustutage pärast lõpetamist labori
ressursirühm. Ainult agendi kustutamine ei lõpeta BYO
otsingu-, andmebaasi-, salvestus- ega jälgimisressursside eest arveldamist. Ärge kustutage jagatud ressursse.

**Eelmine:** [Lesson 4 — Agendi juurutamine](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Järgmine:** [Lesson 6 — Microsofti tööriistakast](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->