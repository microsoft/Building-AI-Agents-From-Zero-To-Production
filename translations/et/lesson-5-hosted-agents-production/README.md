# Õppetund 5: tootmiskeskkonna hallatavad agendid — salvestusruum, mälu ja juhtimine

Eelmises [Õppetund 4](../lesson-4-agentdeployment/README.md) juurutasid arendaja sisseelamis
agendi **Microsoft Foundry hallatava agendina** ja lisasid selle ette ChatKiti kasutajaliidese. See
õppetund vastas küsimusele *"kuidas agent kasutusele võtta?"*. See õppetund vastab järgmistele küsimustele
ettevõttes: **Kus minu agendi andmeid talletatakse? Kes neid haldab? Kuidas täita vastavus-,
võrgu- ja juhtimisnõudeid?**

Selle õppetunni kõige olulisem mõte on erinevus **hallatava agendi** ja
**võimekuse hosti** vahel — need on kaks mõistet, mida on lihtne segamini ajada, kuid mis lahendavad täiesti erinevaid
probleeme.

## Õpieesmärgid

Õppetunni lõpuks oskad:

- selgitada, mida **hallatav agent** pakub (Microsofti hallatavat käituskeskkonda) ja mida see **ei**.
- valida, kes juhib orkestreerimist: viipagent, Microsoft Copiloti raamistiku **(eelversioon)** Foundrys või sinu hallatava agendi kood.
  Foundrys või sinu hallatava agendi kood.
- selgitada, mis on **võimekuse host** ja millal seda täpselt vaja läheb.
- valida järgmiste vahel: **põhiline agendi seadistus** (Microsofti hallatav salvestusruum) ja **standardne agendi seadistus**
  (sinu Azure’i ressursid).
- mõista, kuidas **vestluste ajalugu, failide üleslaadimised ja vektorsalved** säilitatakse ning kuidas
  suunata need ümber enda Azure Cosmos DB-sse, Azure Storage’i ja Azure AI Searchi.
- rakendada juhtimiskontrolle: andmesuveräänsus, privaatvõrk ja **hallatava MCP-tööriista kinnitamine**.

---

## Eeltingimused

1. Läbitud [Õppetund 4](../lesson-4-agentdeployment/README.md) — hallatav agent on juurutatud.
2. Sul on **Microsoft Foundry** projekt ja Azure’i konto, millel on ressursside loomise õigus
   (Cosmos DB-s, Storage’is ja Azure AI Searchis) ning tellimuse/ressursirühmas rollide määramise õigus.
3. **Azure CLI** autenditud: `az login` (ja `az account set --subscription <id>` kui sul on
   rohkem kui üks tellimus).
4. Kui järgid valikulist ettevalmistustoimingut, vajad **Azure CLI-d koos Bicepiga** ning valitud
   mudeli, SKU ja piirkonna jaoks piisavat kvooti. Selle õppetunni jaoks pole vaja Pythoni pakette installida.

> See õppetund keskendub peamiselt mõistetele ja juhtimistasandile. Võid selle algusest lõpuni läbi lugeda ilma midagi
> ette valmistamata ning kasutada praktilisi harjutusi siis, kui oled valmis konfigureerima
> standardset seadistust.

---

## 1. Hallatavad agendid: mida Foundry sinu eest haldab

A **hallatav agent** on agent, mille *käituskeskkonda* haldab täielikult Microsoft
Foundry Agent Service. Kui juurutad hallatava agendi (nagu tegid õppetunnis 4), pakub Foundry järgmist:

- **Arvutusressursid** — käituskeskkond, mis käivitab agendi koodi ja tööriistad.
- **Arvutusressursside suuruse määramine** — Foundry haldab liivakasti eraldamist; õppetunni 4 `azure.yaml` päringud
  määravad iga liivakasti CPU ja mälu.
- **Identiteet** — agendil on hallatav identiteet, et Azure’is autentida ilma saladusteta.
- **Vaadeldavus** — jälitamine ja telemeetria (vt õppetunni 3 vaadeldavuse jaotist).
- **Seansihaldus** — platvorm haldab hallatavaid seansse. Kutsujad peavad siiski määratlema
  vestluse, siduma vastused või saatma järgmise vooru jaoks vajaliku ajaloo.

> **Põhipunkt:** Sa ei **pea** võimekuse hosti konfigureerima lihtsalt selleks, et *käitada* hallatavat
> agenti. Hallatav agent töötab kohe Microsofti hallatavas taristus.

> **Majutusvõimalus (eelversioon).** Vaikimisi haldab arvutusressursse samuti Foundry. Kui sinu
> organisatsioon peab käitama agendikoormusi oma Kubernetes-klastri piires, saab Foundry majutada
> sama konteineragendi sinu omanduses olevas **AKS-klastris**. Klasterdamise haldamine jääb siis sinu ülesandeks
> ning funktsioonid erinevad. Vt [õppetund 8](../lesson-8-hosted-agents-on-aks/README.md).

### Juurutatud hallatava agendi kasutamine

Õppetunnis 4 **initsialiseeritud juurutuskataloogis** vaata versiooni ja selle kutsutavat
lõpp-punkti. `show` näitab, kas versioon on aktiivne; `endpoint show` näitab, kuidas kliendid saavad sellega
ühendust võtta. Kumbki käsk ei saada mudelipäringut.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Kasuta `agent_session_id` tagastatud väärtust `create` alloleva `SESSION_ID` jaoks (Bash). See seanss on
virtuaalmasinast eraldatud liivakast, **mitte** vestluse transkriptsioon. Tavaliselt loob esimene käivitamine selle sinu eest;
loo see selgesõnaliselt, kui pead faili ette valmistama enne esimest päringut.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` vabastab töötavad arvutusressursid ja säilitab tavalise seansi failid; `delete` lõplikult
kustutab seansi ja selle failid. Kumbki ei asenda Responsesi vestluse kustutamist.
Foundry skaleerib **seansi**, kaupa, mitte koopia kaupa: õppetunni 4 CPU ja RAM-i eraldamise eest esitatakse arve
iga aktiivse liivakasti eest, sealhulgas jõudeoleku aja eest kuni peatamiseni. Enne piirkonna valimist kontrolli [hallatavate agentide piirkondlikku
saadavust ja hindu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
. Selle harjutuse jaoks pole eelversiooni lüliteid vaja.
Agendi automaatseks käivitamiseks ajakava või sündmuse alusel vt [Õppetund 10: rutiinid](../lesson-10-routines/README.md) (eelversioon).
Tõmbetaotluste hindamisväravate, suitsutestide, etapiviisilise juurutamise ja edutamise kohta vt
[Õppetund 13: agentide/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2. Hallatav agent, viipagent või Copiloti raamistik?

Õppetunnis [1. õppetund](../lesson-1-agent-design/README.md#choosing-an-agent-type)valisid agendi tüübi
enne juurutamise üksikasjade valimist. A **hallatav agent** puudutab seda, *kus sinu agent töötab*, kuid
tüüp ja käituskeskkonna valik määravad ka **selle, kes juhib orkestreerimist**. Foundry hostimine
ei tähenda, et sinu koodi juhtvoo määraks Foundry.

| Valik Foundrys | Kes juhib orkestreerimist? | Mida sina haldad | Vali see siis, kui |
|---|---|---|---|
| **Viipagent** | Foundry koordineerib konfigureeritud mudelit ja toetatud tööriistu | Versioonitud määratlus: mudel, juhised ja tööriistad | Ülesanne on seadistusega kaetud |
| **Microsoft Copiloti raamistikuga viipagent (eelversioon)** | Microsoft haldab juhitud tsüklit, tööriistu, oskusi, liivakasti tööruumi ja sisseehitatud alamagentide delegeerimist | Viipagendi määratlus ning üle vaadatud tööriistad ja oskused | Vajad mitmeastmelist tööd tööriistade, oskuste, failide või käskudega, kuid ei soovi käituskeskkonda hallata |
| **Hallatav agent** | Sina juhid raamistiku ja rakenduse juhtvoogu; Foundry haldab majutamist | Kood, konteiner, sõltuvused, vahevara ja taastumiskäitumine | Vajad kohandatud olekut, harunemist, inimeste kinnitusi, üleandmisi või mitme agendi orkestreerimist |

Raamistik on **viipagendi käituskeskkonna valik,**, mitte eraldi agenditüüp. Viipagente
käivitatakse raamistikuga või ilma selleta Responses API kaudu. Vali hallatav agent, kui
pead muutma raamistikku, sõltuvusi või protsessimudelit, mitte seadistama
hallatavat tsüklit. Hallatavate agentide pikaajaline vastupidavus muutus üldiselt kättesaadavaks
**28. oktoobril 2026**; sinu rakendus vajab endiselt kontrollpunkte ja kaitset topelttoimingute eest.
Seda ei lubata kasutada pelgalt vestluse säilitamisega.

> **Põhipunkt:** Microsoft Copiloti raamistik Foundrys on **(eelversioon)**. Vali see ainult
> agendi loomisel; olemasoleva agendi vahetamine pole toetatud. Oma mudeli kasutamine pole
> toetatud ning Microsoft ei soovita seda eelversiooni käituskeskkonda tootmiskoormuste jaoks.

Hoia andmeotsus sellest eraldi. **Võimekuse hostid** määravad endiselt, kus toetatud Agent Service’i
andmed asuvad, olenemata valitud agenditüübist; need ei vali orkestreerimismootorit.
Raamistiku vestluse tööruum ei asenda püsivat väljundsalvestust ning
võimekuse host pole lüliti, millega suunata ümber iga liivakasti faili või välise tööriista andmeid.
Vaata üle iga ühendatud teenuse salvestus- ja kinnitamispiirid.

Copilot Studio pakub Microsoft Copiloti raamistikku ka oma standardraamistiku kõrval.
Selle loomuliku keele abil koostamise **(eelversiooni)**, oskustel, haakidel, natiivselt toetatud Code Interpreteril ja mälul
**(eelversioonil)** on oma tugi ning kasutuspõhine Copilot Creditite arveldus.
Studio versiooniuuenduse **(eelversioon)** loob standardagendist uue raamistikuga agendi, mitte ei
vaheta olemasolevat agenti kohapeal välja.
Ära kanna Foundry eelversiooni piiranguid ega arveldusloogikat üle teisele platvormile.

---

## 3. Hallatavad agendid ja võimekuse hostid

**Hallatavad agendid ja võimekuse hostid lahendavad erinevaid probleeme.**

**Hallatavad agendid** pakuvad Microsofti hallatavat käituskeskkonda, sealhulgas arvutusressursse, skaleerimist,
identiteeti, vaadeldavust ja seansihaldust. Sa **ei** pea hallatava agendi käitamiseks
võimekuse hoste kasutama.

**Võimekuse hoste** on vaja ainult siis, kui soovid, et Agent Service kasutaks **kliendi omanduses
ressursse** Microsofti hallatava salvestusruumi asemel. Kui vaikimisi kasutatav
Microsofti hallatav salvestusruum, vektorotsing ja vestluste püsimälus hoidmine sobivad, **pole võimekuse hosti
konfigureerimine vajalik.**

Kui sinu organisatsioon nõuab **andmesuveräänsust, vastavuskontrolle või andmete talletamist sinu enda
Azure Cosmos DB, Azure Storage Accounti ja Azure AI Searchi ressurssides,**, siis
konfigureeri võimekuse hostid, et ühendada Agent Service nende ressurssidega.
Vali võrgulahendus eraldi: privaatvõrku toetavad põhi- ja standardseadistus,
kui järgid [võrgundusnõudeid](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Ühe lausega:

> Hallatav agent **puudutab seda,** kus sinu agent töötab *Võimekuse host*. puudutab seda, **kus sinu** agendi andmed asuvad *Murekoht
> Hallatav agent*.

| Võimekuse host | Arvutusressursid | skaleerimine |
|---------|--------------|-----------------|
| identiteet / ✅ Pakutakse / Vaadeldavus | jälitamine | — |
| ✅ Pakutakse / Vestluste ja lõimede seansihaldus | ✅ Pakutakse | — |
| Ümbersuunamised | kus neid talletatakse | Vestluste ajaloo talletamise koht *Vaikimisi Microsofti hallatav* |
| Sinu Azure Cosmos DB | Üleslaaditud failide talletamise koht | Vaikimisi Microsofti hallatav |
| Sinu Azure Storage Account | Vektormanustuste talletamise koht | Vaikimisi Microsofti hallatav |
| Sinu Azure AI Search | Kas agendi käitamiseks vajalik? | Ainult siis, kui valid hallatava agendi tüübi |
| ❌ Ei — valikuline | Andmesuveräänsuse tagamiseks vajalik | Kasuta oma salvestusruumi? |
| ❌ Üksi ei piisa / ✅ Jah | 4. Põhi- ja standardne agendi seadistus | Foundry nimetab kaht andmekonfiguratsiooni |

---

## põhi-

ja **standardseks** agendi seadistuseks. **Millal jääda põhiseadistuse juurde** võimekuse host puudub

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

### Arendus, prototüüpimine ja testimine. (Sisetööriistad, mille puhul Microsofti hallatav salvestusruum vastab sinu andmekäitluseeskirjadele.)

- Soovid agendi võimalikult kiiresti tööle saada ja kasutada võimalikult vähe taristut.
- Millal vajad standardseadistust
- võimekuse hostid

### Andmesuveräänsus (— toetatud Agent Service’i andmed peavad jääma sinu Azure’i tellimuse)

- **piirkonda.** Turvakontroll/— pead kasutama enda salvestuskontosid, andmebaase ja otsinguteenuseid.
- **Vastavus** — sul on regulatiivsed või organisatsioonilised nõuded andmete asukoha kohta.
- **Ainuüksi privaatvõrk ei nõua standardseadistust. Nii põhi- kui ka standardseadistus toetavad** oma virtuaalvõrkude kasutamist; standardseadistus paigutab lisaks toetatud agendiandmed sinu ressurssidesse.

Microsofti soovitus
kasuta

> **eraldi:** Foundry kontosid *ja projekte standardseadistuse ja* põhiseadistuse jaoks. Olemasolevaid agendimääratlusi, faile, vestlusi ja vektorsalve/ei
> mig­reerita **salvestusruumi vahetamisel. Ära katseta oma toimivas õppetunni 4 projektis.
> 5. Kuidas võimekuse hostid töötavad** A

---

## võimekuse host

on alamressurss, mille konfigureerid **kahes ulatuses:** Foundry **konto**: ja Foundry **projekt**
See määrab Agent Service’ile, kus agendiandmeid talletada ja töödelda: **vestluste ajalugu, failide üleslaadimised ja vektorsalved.**. Kõige olulisemad on kaks reeglit:
Konto enne projekti

Projektitaseme võimekuse hosti ei saa luua, kui

1. **kontotaseme võimekuse host.** pole juba olemas.
   Konfiguratsiooni ei pärandata
2. **Agent Service loeb tegelikult.** projekti **võimekuse hosti** et otsustada, milliseid salvestusruumi,
   vestluste ja/vektorressursse kasutada. Kontotaseme/ühendusi
   ei kasutata *automaatselt projektis — projekti võimekuse host peab* neile selgesõnaliselt viitama.
   Standardseadistuse jaoks vajalikud ühendused

### Võimekuse hostid viitavad Foundry konto

projektis loodud **ühendustele,** (mis osutavad sinu Azure’i ressurssidele:/Võimekuse hosti atribuut) Talletab
Sinu Azure’i ressurss

| Agendimääratlused ja vestluste ajalugu | Azure Cosmos DB | Failide üleslaadimised |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | bloobisalvestusruum | Azure Storage Account |
| `storageConnections` | Vektormanustused otsingu jaoks / otsing | Azure AI Search |
| `vectorStoreConnections` | valikuline/Sinu enda mudelijuurutused | Azure OpenAI |
| `aiServicesConnections` *(Iga ühendus peab sisaldama teenuse)* | lõpp-punkti URL-i, | mitte |

ressursi ID-d `authType`, `category`, `target` (ja **täielikku Azure’i ressursi ID-d**, ning need peavad olema täidetud, vastasel korral ei saa Agent Service
ressurssi käitamise ajal lahendada.)Võimekuse hostide konfigureerimine `metadata.ResourceId` (juhtimistasandil) Uue testkeskkonna jaoks kasuta Microsofti
standardseadistuse Bicepi malli

### See loob salvestusteenused või loob nendega ühenduse, konfigureerib ühendused ja rollimäärangud (ning loob nõutud järjekorras võimekuse hostid. Vaata enne juurutamist malli parameetrid)

üle: [vali oma piirkonna jaoks toetatud](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
mudeli versioon ja võimsus, selle asemel et
vaikemudeliga nõustuda, ning vaata üle valikulised telemeetriaressursid. See võib tekitada kulusid **isegi siis, kui keegi agenti ei käivita. Kasuta**
privaatvõrgu seadistust `gpt-5.1` avaliku võrgu malli asemel, kui see on nõutav.
kontotaseme võimekuse host peab juba olemas olema.
--- [...](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
...

Järgmised **Azure Resource Manageri** päringud näitavad vaid kaht võimaluste hosti
ressurssi; need ei **loo** taustal olevaid teenuseid, õigusi ega ühendusi&#46; Esmalt
looge **konto** võimaluste host ja oodake, kuni ettevalmistamine on edukalt lõpule viidud&#58;

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Seejärel looge **projekti** võimaluste host, mis viitab teie ühendustele&#58;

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

> **Pidage meeles piiranguid:**
> - **Iga ulatuse kohta üks võimaluste host.** Teine samas ulatuses host tagastab `409 Conflict`.
> - **Uuendusi pole.** Konfiguratsiooni muutmiseks peate **võimaluste hosti kustutama ja uuesti looma** &#46;
> - **Kustutamine on hävitav.** Võimaluste hosti kustutamine eemaldab agentide juurdepääsu failidele,
>   vestlustele ja vektorpoodidele, millele see viitas&#46;

### Kontrollige, kas see töötab

Pärast konfigureerimist käivitage testvestlus ja veenduge, et&#58;

- vestlused ilmuvad **teie Azure Cosmos DB&#45;s**.
- üles laaditud failid ilmuvad **teie Azure Storage&#39;i kontole**.
- vektoriandmed ilmuvad **teie Azure AI Searchi indeksisse**.

---

## 6&#46; Mälu ja konteksti haldamine

„Seansihaldus” (on hostitud agendi funktsioon) ja „kus lõimed salvestatakse” (võimaluste hosti
kaudu) saavad kokku ning annavad teie agendile **mälu**:

- Foundry **vestlus** sisaldab järjestatud vestluselemente&#46; Teise võimalusena saab Responses API
  kõnesid aheldada `previous_response_id`, nagu 4&#46; õppetunni suitsutestides&#46; See ei ole
  sama mis suvalise protsessiolekuseisu salvestamine või kõigi varasemate vestluste meelespidamine&#46;
- Põhihäälestuse **korral**, lõime/vestluse olekut hoitakse Microsofti hallatavas salvestusruumis&#46;
- Standardhäälestuse **korral**, salvestatakse see sama olek **teie Azure Cosmos DB&#45;sse** teenuse kaudu
  `threadStorageConnections` — nii saate püsiva, päringutega uuritava ja suveräänse vestlusajaloo&#46;

4&#46; õppetunni **ChatKiti lõim** on taustaprogrammi SQLite&#39;i andmebaasis eraldi kirje&#46; Selle
hiljutised elemendid esitatakse järgmisel päringul uuesti&#46; Võimaluste host ei **teisalda** seda
andmebaasi, jälgi, MCP&#45;liiklust ega väliste tööriistade andmeid Cosmos DB&#45;sse&#46; Arvestage nende koopiatega
säilitamis&#45;, juurdepääsu&#45; ja kustutuspoliitikate kavandamisel eraldi&#46;

**Pikaajaline mälu (eelversioon).** Vestlus jätab meelde ühe vestluse&#46; Kasutaja faktide meelespidamiseks
eri vestluste vahel kasutage Foundry mälupoodi, mida käsitletakse
[14&#46; õppetunnis](../lesson-14-memory-and-skills/README.md).

---

## 7&#46; Juhtimise ja turbe kontroll&#45;loend

Kasutage seda kontroll&#45;loendit hostitud agendi prototüübist tootmiskeskkonda viimisel&#58;

- [ ] **Dokumenteerige agendi tüüp ja käituskeskkonna valik;** ärge viige Foundrys tootmiskeskkonda eelversioonis käituskeskkondi, nagu
      Microsoft Copiloti raamistik **(eelversioon)** &#46;
- [ ] **Otsustage põhi&#45; või standardhäälestuse kasuks** kasutades jaotise §4 küsimusi — dokumenteerige otsus&#46;
- [ ] **Andmete suveräänsus:** vajaduse korral konfigureerige võimaluste hostid nii, et vestlusajalugu
      (Cosmos DB&#45;s,)failid (Storage&#39;is)ja vektorid (AI Searchis) jääksid teie tellimuse/piirkonda&#46;
- [ ] **Privaatvõrgundus:** valige toetatud oma virtuaalvõrgu konfiguratsioon põhi&#45; või
      standardhäälestuse jaoks ning vaadake väljaminevad sõltuvused üle, selle asemel et eeldada, et kogu tööriistaliiklus jääb
      teie võrku&#46;
- [ ] **RBAC:** andke vähimate õiguste põhimõttel juurdepääs&#46; Võimaluste hostide loomiseks on vaja **Contributori** õigust
      Foundry kontole; teie Azure&#39;i ressurssidele juurdepääsu määramiseks on vaja **User Access Administratori**
      või **Owneri**.
- [ ] **Hostitud MCP&#45;tööriistade haldus:** vaadake üle kõik MCP&#45;serverid, mida teie agent saab kutsuda, ja määrake
      **kinnitamisrežiim** (vt §8)&#46; Ärge kunagi lubage tootmisagendil kasutada ülevaatamata välist tööriista&#46;
- [ ] **Vaadeldavus:** veenduge, et jälgimine/telemeetria oleks sisse lülitatud (3&#46; õppetunnis) et saaksite tööriistakutseid auditeerida&#46;
- [ ] **Kulu:** oma ressursid (Cosmos DB, AI Search ja Storage) arveldatakse *teie* tellimuse kaudu —
      määrake nende suurus ja jälgige neid&#46; Põhihäälestuse korral kuulub salvestusruum hallatava teenuse hulka&#46;

---

## 8&#46; Hostitud MCP&#45;tööriistad ja kinnitamise töövood

4&#46; õppetunni arendaja sisseelamisagent kasutab juba **hostitud MCP&#45;tööriista** —
[Microsoft Learn MCP&#45;serverit](https://learn.microsoft.com/en-us/training/support/mcp) — mis lisati nii&#58;

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **&#40;mudelikonteksti protokoll, (MCP&#41;)** on avatud standard, mis võimaldab agendil ühtse liidese kaudu väliseid tööriistu leida ja kasutada&#46;
Välised tööriistad **Hostitud MCP&#45;tööriistad** võimaldavad Foundryl agendi nimel MCP&#45;serverit kasutada&#46; Tootmiskeskkonnas on olulised kaks haldusvõimalust&#58;
agendi nimel&#46; Tootmiskeskkonnas on olulised kaks haldusvõimalust&#58;

- **`approval_mode`** — määrab, kas inimkasutaja/peab iga tööriistakutse heaks kiitma&#46;
  - `never_require` sobib usaldusväärse kirjutuskaitstud serveri &#40;nt Microsoft Learn&#41; puhul&#46;
  - Serverite puhul, mis saavad **andmeid kirjutada** või tundlikele süsteemidele ligi pääseda, nõudke kinnitust, et kutse
    vaadataks enne täitmist üle&#46; See on teie **kinnitamise töövoog**.
- **Serverite lubatud loend** — ühendage ainult selliseid MCP&#45;servereid, mille olete üle vaadanud ja mida usaldate&#46; Käsitlege MCP
  URL&#45;i nagu iga muud tootmissõltuvust&#46;

> **Kavandamisülesanne:** muutke põhimõtteid paberil nii, et `always_require`&#46; Kus näitaksite
> tööriista nime ja argumente, autentiksite ülevaataja ning saadaksite tema heakskiidu või tagasilükkamise
> agendile tagasi? 4&#46; õppetunni ainult tekstipõhine ChatKiti adapter ei **rakenda** seda edasi&#45;tagasi suhtlust;
> ainuüksi lipu muutmine ei loo kinnitusliidest&#46;

---

## Mida kontrolliti

Kontrollitud 10&#46; detsembril 2026 versioonidega `azd` 1&#46;40&#46;2 ja `azure.ai.agents` 1&#46;3&#46;1 ajutise
Microsoft Foundry projekti ja 4&#46; õppetunni agendiga&#46;

- **Käivitatud otse:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ja `delete --force`.
- **Käivitage otse SDK kaudu, mitte CLI kaudu:** seansi loomine, loetlemine ja kuvamine&#46; Testmasina aeglane sisselogimine muutis samaväärsed
  käsud `azd ai agent sessions create`, `list` ning `show` kutsed aeg&#45;ajalt ebaõnnestusid, seega
  täpsed käsud lehel [Hostitud agendi kasutamine](#operate-a-deployed-hosted-agent) ei ole
  nende kolme alamkäsu puhul otse kontrollitud (need on CLI abiteabes olemas).
- **Ei käivitatud:** standardhäälestust võimaluste hostidega (jaotistes 3–5), oma salvestusruumiga ja
  juhtimise kontroll&#45;loendiga&#46; Käsitlege neid jaotisi juhistena ning kontrollige iga käsku lingitud
  Learni lehelt enne selle käivitamist oma keskkonnas&#46;

---

## Praktilised harjutused

1. **Liigitage stsenaarium.** Otsustage iga järgmise juhtumi puhul, kas tegu on *põhi&#45;* või *standardhäälestusega* ja põhjendage valikut&#58;
   (a) häkatoni demo, (b) terviseandmeid &#40;PII&#41; töötlev tervishoiuvaldkonna sisseelamisassistent, (c) sisemine
   KKK&#45;bot, (d) pangandusagent, mis peab hoidma kõik andmed piirkonnas&#46;
2. **Kaardistage salvestusruum.** Loetlege 4&#46; õppetunni agendi puhul, milline võimaluste hosti atribuut salvestaks
   selle (a) vestlusajaloo, (b) üles laaditud töötajate failid, (c) vektorpõimingud&#46;
3. **Kavandage kinnitamise töövoog.** Lisage agendile hüpoteetiline MCP&#45;tööriist „loo Jira pilet”&#46;
   Mida `approval_mode` kasutaksite ja miks?
4. **Kulude kompromiss.** Kirjutage kaks või kolm lauset selle kohta, millised on suure liiklusega agendi puhul põhihäälestuselt
   standardhäälestusele ülemineku kulumõjud&#46;
5. **Liigitage stsenaarium&#58; viibaagent, viibaagent koos Copiloti raamistikuga või hostitud agent.**
   Valige sobiv lahendus järgmistele juhtudele&#58; (a) KKK, mis kasutab toetatud otsingutööriistu, (b) ainult eelversioonina saadaolev katse, mis uurib
   oskuste ja shell&#45;käskude abil faile, ja (c) tootmiskeskkonna sisseelamise töövoog kohandatud
   vahevara, kinnituste ja spetsialistidele suunamisega&#46; Selgitage, kelle vastutusel on orkestreerimine ja miks
   Microsoft Copiloti raamistik **(eelversioonina)** pole Foundrys tootmiskeskkonna jaoks sobiv valik&#46;

---

## Ressursid

- [Standardhäälestuse Bicepi mall ja eeltingimused](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Võimaluste hostid — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Agendi standardhäälestus (sisseehitatud ettevõttevalmidus)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Kasutage oma ressursse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Agendikeskkonna häälestamine (põhi&#45; või standardhäälestus)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Foundry Agent Service&#39;i privaatvõrgu häälestamine](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ühenduse lisamine projekti](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP&#45;server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Foundry Agent Service&#39;i ülevaade](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Viibaagendid Foundry Agent Service&#39;is](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Microsoft Copiloti raamistiku kasutamine viibaagentidega (eelversioon)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copiloti raamistiku teadaanne ja hostitud agentide vastupidavus](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copiloti raamistikul põhinevad agendid Copilot Studios](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Microsoft 365 Copiloti deklaratiivsete ja kohandatud mootoriga agentide võrdlus](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Frameworki integreerimine Foundry Agent Service&#39;iga](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Pikaajaliste hostitud agentide vastupidavus](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service&#39;i võrgundusvalikud](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hostitud agent teie enda AKS&#45;klastris (eelversioon)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — vt [8&#46; õppetund](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio raamistikud](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Microsoft Copiloti raamistikule üleminek Copilot Studios (eelversioon)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Puhastamine:** Kui ette valmistasite spetsiaalse laborikeskkonna, vaadake selle ressursid üle ja eemaldage labori
ressursirühm, kui olete lõpetanud&#46; Ainult agendi kustutamine ei peata selle enda kasutatavate
otsingu&#45;, andmebaasi&#45;, salvestus&#45; ega seireressursside eest arveldamist&#46; Ärge kustutage ühiskasutatavaid ressursse&#46;

**Eelmine:** [4&#46; õppetund — agendi juurutamine](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Järgmine:** [6&#46; õppetund — Microsofti tööriistakast](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->