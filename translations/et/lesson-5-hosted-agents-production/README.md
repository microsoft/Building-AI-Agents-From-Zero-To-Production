# 5&#46; õppetund&#58; tootmiskeskkonna majutatud agendid — salvestusruum, mälu ja juhtimine

Õppetunnis [4&#46; õppetund](../lesson-4-agentdeployment/README.md) juurutasid arendaja sisseelamisagendi
kui **Microsoft Foundry majutatud agendi** ja lisasid sellele ChatKiti kasutajaliidese&#46; See
õppetund vastas küsimusele *"kuidas agent välja anda?"*. See õppetund vastab järgmistele küsimustele, mis
ettevõttes tekivad&#58; **Kus minu agendi andmeid talletatakse? Kes neid haldab? Kuidas täita vastavusnõudeid,
võrgu&#45; ja juhtimisnõudeid?**

Selle õppetunni kõige olulisem mõte on erinevus **majutatud agendi** ja
**võimekuse hosti** vahel — need on kaks mõistet, mida on lihtne segi ajada, kuid mis lahendavad täiesti erinevaid
probleeme&#46;

## Õpieesmärgid

Õppetunni lõpuks oskad&#58;

- selgitada, mida **majutatud agent** pakub (Microsofti hallatavat käivituskeskkonda) ja mida see **ei**.
- selgitada, mis on **võimekuse host** ja millal seda täpselt vaja läheb&#46;
- valida järgmiste vahel&#58; **lihtne agendi seadistus** (Microsofti hallatav salvestusruum) ja **standardne agendi seadistus**
  (sinu hallatavad Azure’i ressursid).
- mõista, kuidas **vestluste ajalugu, failide üleslaadimised ja vektorpoodid** säilitatakse ning kuidas
  suunata need sinu enda Azure Cosmos DB&#45;sse, Azure Storage’i ja Azure AI Searchi&#46;
- rakendada juhtimisreegleid&#58; andmete asukohasuveräänsus, privaatvõrk ja **majutatud MCP&#45;tööriista kinnitamine**.

---

## Eeldused

1. Läbitud [4&#46; õppetund](../lesson-4-agentdeployment/README.md) — majutatud agent on juurutatud&#46;
2. Sul on **Microsoft Foundry** projekt ja Azure’i konto, mille õigused lubavad ressursse luua
   (Cosmos DB, Storage ja Azure AI Search) ning tellimuses rollid määrata/ressursirühmas&#46;
3. **Azure CLI** on autentitud&#58; `az login` (ja `az account set --subscription <id>` kui sul on
   rohkem kui üks tellimus).
4. **Azure Developer CLI** (`azd`) on installitud — seda kasutatakse standardse seadistuse ettevalmistamise töövoos&#46;
5. **Python 3.12+** koos kursuse sõltuvustega (`pip install -r ../requirements.txt`).
6. Kehtiv, kasutuselt kõrvaldamata mudeli juurutus (näiteks `gpt-5.1`)&#46; Väldi kasutuselt kõrvaldatud GPT&#45;4o mudeleid / GPT-4.1.

> See õppetund on peamiselt kontseptuaalne ja juhtimistasandile keskenduv&#46; Võid selle algusest lõpuni läbi lugeda ilma
> midagi ette valmistamata, ning kasutada praktilisi harjutusi siis, kui oled valmis konfigureerima
> standardset seadistust&#46;

---

## 1&#46; Majutatud agendid&#58; mida Foundry sinu eest haldab

A **majutatud agent** on agent, mille *käivituskeskkonda* haldab täielikult Microsoft
Foundry Agent Service&#46; Kui juurutad majutatud agendi (nagu tegid 4&#46; õppetunnis), pakub Foundry järgmist&#58;

- **Arvutusvõimsus** — käituskeskkond, mis käivitab sinu agendi koodi ja tööriistad&#46;
- **Skaleerimine** — koopiate arv suureneb ja väheneb vastavalt koormusele (vt `agent.yaml` `scale` 4&#46; õppetunnist).
- **Identiteet** — agendil on hallatav identiteet, millega ta autendib end Azure’is ilma saladusteta&#46;
- **Vaadeldavus** — jälitus ja telemeetria (vt 3&#46; õppetunni vaadeldavuse jaotist).
- **Seansihaldus** — lõimed/ja vestlused, nii et mitme vooruga vestlused „mäletavad” varasemaid voorusid&#46;

> **Põhipunkt:** Sa **ei** pea võimekuse hosti konfigureerima lihtsalt selleks, et *käivitada* majutatud
> agent&#46; Majutatud agent töötab kohe Microsofti hallatavas taristus&#46;

---

## 2&#46; Majutatud agendid ja võimekuse hostid

**Majutatud agendid ja võimekuse hostid lahendavad eri probleeme.**

**Majutatud agendid** pakuvad Microsofti hallatavat käivituskeskkonda, sealhulgas arvutusvõimsust, skaleerimist,
identiteeti, vaadeldavust ja seansihaldust&#46; Sa **ei** vaja võimekuse hoste lihtsalt selleks, et käivitada
majutatud agenti&#46;

**Võimekuse hostid** on vajalikud ainult siis, kui soovid, et Agent Service kasutaks **kliendi omandis olevaid
ressursse** Microsofti hallatava salvestusruumi asemel&#46; Kui Microsofti vaikimisi hallatav
salvestusruum, vektorotsing ja vestluste säilitamine sulle sobivad, **pole võimekuse hosti
konfigureerida vaja.**

Kui sinu organisatsioon nõuab **andmete asukohasuveräänsust, privaatvõrku, vastavuskontrolle või
andmete talletamist sinu enda Azure Cosmos DB, Azure Storage’i konto ja Azure AI Searchi ressurssides**, siis
konfigureeri võimekuse hostid, et ühendada Agent Service nende ressurssidega&#46;

Ühe lausega&#58;

> A **majutatud agent** puudutab seda, *kus sinu agent töötab*. Võimekuse **host** puudutab seda, *kus sinu
> agendi andmeid hoitakse*.

| Küsimus | Majutatud agent | Võimekuse host |
|---------|--------------|-----------------|
| Arvutusvõimsus / skaleerimine / identiteet | ✅ Pakutakse | — |
| Vaadeldavus / jälitus | ✅ Pakutakse | — |
| Vestluse ja lõime seansihaldus | ✅ Pakutakse | Suunab ümber *andmete talletuskoha* |
| Kus vestluste ajalugu talletatakse | Vaikimisi Microsofti hallatav | Sinu Azure Cosmos DB |
| Kus üleslaaditud faile talletatakse | Vaikimisi Microsofti hallatav | Sinu Azure Storage’i konto |
| Kus vektormanuseid talletatakse | Vaikimisi Microsofti hallatav | Sinu Azure AI Search |
| Kas agendi käitamiseks on vaja? | ✅ Jah (see *on* agendi host) | ❌ Ei — valikuline |
| Vajalik andmete asukohasuveräänsuse jaoks / Kasuta enda salvestusruumi? | ❌ Üksi ei piisa | ✅ Jah |

---

## 3&#46; Lihtne ja standardne agendi seadistus

Foundry nimetab kaht andmekonfiguratsiooni **lihtsaks** ja **standardseks** agendi seadistuseks&#46;

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

### Millal jääda lihtsa seadistuse juurde (võimekuse host puudub)

- Arendus, prototüüpimine ja testimine&#46;
- Sisetööriistad, mille puhul Microsofti hallatav salvestusruum vastab sinu andmekäitluspoliitikale&#46;
- Soovid kõige kiiremat teed toimiva agendini ja võimalikult vähest taristut&#46;

### Millal on vaja standardset seadistust (võimekuse hostid)

- **Andmete asukohasuveräänsus** — kõik agendi andmed peavad jääma sinu Azure’i tellimuse/piirkonda&#46;
- **Turvakontroll** — pead kasutama enda salvestuskontosid, andmebaase ja otsinguteenuseid&#46;
- **Vastavusnõuded** — sinu regulatiivsed või organisatsioonilised nõuded määravad andmete asukoha&#46;
- **Privaatvõrk** — liiklus peab jääma sinu virtuaalvõrku (too kaasa oma virtuaalvõrk).

> **Microsofti soovitus:** kasuta *eraldi* Foundry kontosid/ja projekte standardse ja
> lihtsa seadistuse jaoks&#46; Väldi eri seadistustüüpide segamist samas Foundry kontos&#46;

---

## 4&#46; Kuidas võimekuse hostid töötavad

A **võimekuse host** on alamressurss, mille konfigureerid **kahel tasemel&#58;**: Foundry **kontol**
ja Foundry **projektil**. See ütleb Agent Service’ile, kus agendi andmeid talletada ja töödelda&#58;
vestluste ajalugu, failide üleslaadimised ja vektorpoodid&#46;

Kõige olulisemad on kaks reeglit&#58;

1. **Kõigepealt konto, siis projekt.** Projektitaseme võimekuse hosti ei saa luua enne, kui
   konto taseme võimekuse host on juba olemas&#46;
2. **Konfiguratsioon ei pärandu.** Agent Service **loeb** tegelikult projektitaseme võimekuse hosti, et otsustada, milliseid salvestusruumi,
   vestluste ja/vektoriressursse kasutada&#46; Kontotaseme/ühendusi
   ei *kasutata* projektis automaatselt — projektitaseme võimekuse host peab neile selgesõnaliselt
   viitama&#46;

### Standardse seadistuse jaoks vajalikud ühendused

Võimekuse hostid viitavad **ühendustele,** (mis on loodud sinu Foundry kontos/või projektis) ja mis osutavad
sinu Azure’i ressurssidele&#58;

| Võimekuse hosti atribuut | Talletab | Sinu Azure’i ressurss |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Agendi määratlused ja vestluste ajalugu | Azure Cosmos DB |
| `storageConnections` | Failide üleslaadimised / blob&#45;salvestusruum | Azure Storage’i konto |
| `vectorStoreConnections` | Vektorimanused otsingu jaoks/otsing | Azure AI Search |
| `aiServicesConnections` *(valikuline)* | Sinu enda mudelijuurutused | Azure OpenAI |

Igal ühendusel peavad olema määratud `authType`, `category`, `target` (teenuse **lõpp&#45;punkti URL**, mitte
ressursi ID), ning `metadata.ResourceId` (Azure’i ressursi täielik ID) ; vastasel juhul ei saa Agent Service
ressurssi käitamise ajal lahendada&#46;

### Võimekuse hostide konfigureerimine (juhtimistasand)

Võimekuse hoste hallatakse praegu **Azure Resource Manageri REST API kaudu** (selle jaoks pole veel
võimekuse hostide haldamise SDK&#45;d)&#46; Kõigepealt loo konto **taseme** võimekuse host&#58;

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Seejärel loo **projektitaseme** võimekuse host, mis viitab sinu ühendustele&#58;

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

> **Pea meeles piiranguid:**
> - **Üks võimekuse host taseme kohta.** Teise hosti loomine samal tasemel tagastab vea `409 Conflict`.
> - **Uuendamine pole võimalik.** Konfiguratsiooni muutmiseks pead **võimekuse hosti kustutama ja uuesti looma** &#46;
> - **Kustutamine on pöördumatu.** Võimekuse hosti kustutamisel kaotavad agendid juurdepääsu failidele,
>   vestlustele ja vektorpoodidele, millele host viitas&#46;

### Kontrolli, kas see töötab

Pärast konfigureerimist tee testvestlus ja kinnita, et&#58;

- vestlused ilmuvad sinu **Azure Cosmos DB&#45;s**.
- üleslaaditud failid ilmuvad sinu **Azure Storage’i kontole**.
- vektorandmed ilmuvad sinu **Azure AI Searchi indeksisse**.

---

## 5&#46; Mälu ja konteksti haldamine

„Seansihaldus” (on majutatud agendi funktsioon) ja „kuhu lõimed salvestatakse” (on võimekuse hosti
küsimus) ning need koos annavad sinu agendile **mälu**:

- Üks **lõim** (vestlus) sisaldab vestluse käike järjestatuna&#46; Responses API seob päringud lõimedes
  kokku, kasutades `previous_response_id` (seda nägid 4&#46; õppetunni suitsutestides).
- Lihtsa **seadistuse korral**, lõime/vestluse olek talletatakse Microsofti hallatavas salvestusruumis&#46;
- Standardse **seadistuse korral**, säilitatakse sama olek **sinu Azure Cosmos DB&#45;s** kasutades
  `threadStorageConnections` — nii saad püsiva, päringutega kasutatava ja suveräänse vestluste ajaloo&#46;

See on erinevus agendi vahel, mis „mäletab ühe seansi piires”, ja ettevõtte
süsteemi vahel, kus iga vestlus säilitatakse sinu enda vastavuspiirides&#46;

---

## 6&#46; Juhtimise ja turvalisuse kontrollnimekiri

Kasuta seda kontrollnimekirja, kui viid majutatud agendi prototüübist tootmiskeskkonda&#58;

- [ ] **Otsusta lihtsa ja standardse seadistuse vahel** kasutades §&#45;s 3 toodud küsimusi — dokumenteeri otsus&#46;
- [ ] **Andmete asukohasuveräänsus:** kui see on nõutav, konfigureeri võimekuse hostid nii, et vestluste ajalugu
      (Cosmos DB&#45;s,)failid (Storage’is)ja vektorandmed (AI Searchis) jääksid sinu tellimuse/piirkonda&#46;
- [ ] **Privaatvõrk:** standardse seadistuse korral piira liiklust funktsiooniga Too kaasa oma virtuaal
      võrk, et andmed ei saaks sinu võrgust väljuda (aitab vältida andmete väljaviimist).
- [ ] **RBAC:** anna vähimate õiguste põhimõttel õigused&#46; Võimekuse hostide loomine nõuab rolli **Contributor** Foundry kontos; sinu Azure’i ressurssidele juurdepääsu määramine nõuab rolli
      või **User Access Administrator**
      või **Owner**.
- [ ] **Majutatud MCP&#45;tööriistade juhtimine:** vaata üle kõik MCP&#45;serverid, mida agent saab kasutada, ja määra
      **kinnitusrežiim** (vt § 7)&#46; Ära kunagi anna tootmisagendile ülevaatamata välist tööriista&#46;
- [ ] **Vaadeldavus:** veendu, et jälitus/ja telemeetria on sisse lülitatud (3&#46; õppetunnis) et saaksid tööriistakutseid auditeerida&#46;
- [ ] **Kulu:** sinu enda ressursid (Cosmos DB, AI Search ja Storage) arveldatakse *sinu* tellimusele —
      määra nende suurus ja jälgi neid&#46; Lihtsa seadistuse korral on salvestusruum hallatud teenuse osa&#46;

---

## 7&#46; Majutatud MCP&#45;tööriistad ja kinnitusvood

4&#46; õppetunnis kasutab arendaja sisseelamisagent juba **majutatud MCP&#45;tööriista** —
[Microsoft Learn MCP&#45;serverit](https://learn.microsoft.com/api/mcp) — mis lisati käsuga&#58;

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **&#40;mudeli konteksti protokoll&#41; ehk (MCP)** on avatud standard, mis võimaldab agendil avastada ja kasutada
väliseid tööriistu ühtse liidese kaudu&#46; **Majutatud MCP&#45;tööriistad** võimaldavad Foundryl agendi nimel MCP&#45;serverit kasutada&#46; Tootmiskeskkonnas on olulised kaks juhtimisvahendit&#58;
Kaks juhtimisvahendit on tootmiskeskkonnas olulised&#58;

- **`approval_mode`** — määrab, kas inimene,/kes tööriista kasutab, peab iga tööriistakutse heaks kiitma&#46;
  - `never_require` sobib usaldusväärse, ainult lugemiseks mõeldud serveri &#40;nt Microsoft Learn&#41; puhul&#46;
  - Serverite puhul, mis saavad **andmeid kirjutada** või tundlikele süsteemidele ligi pääseda, nõua kinnitust, et kutse
    vaadataks enne käivitamist üle&#46; See on sinu **kinnituse töövoog**.
- **Serverite lubatud loend** — ühenda ainult MCP&#45;servereid, mille oled üle vaadanud ja mida usaldad&#46; Käsitle MCP
  URL&#45;i nagu iga muud tootmiskeskkonna sõltuvust&#46;

> **Proovi järele:** muuda 4&#46; õppetunni agendi `approval_mode` nii, et see nõuaks kinnitust, juuruta agent uuesti ja
> vaata, kuidas tööriistakutsed enne käivitamist nüüd kinnitamist ootavad&#46;

---

## Praktilised harjutused

1. **Määra stsenaariumi seadistus.** Otsusta iga järgmise stsenaariumi puhul, kas valida *lihtne* või *standardne* seadistus, ja põhjenda valikut&#58;
   (a&#41;) häkatoni demo, (b&#41;) isikuandmeid käsitlev tervishoiuasutuse sisseelamisabiline, (c&#41;) sisemine
   KKK&#45;bot, (d&#41;) panga agent, mis peab hoidma kõik andmed samas piirkonnas&#46;
2. **Kaardista salvestusruum.** Loetle 4&#46; õppetunni agendi puhul, milline võimekuse hosti atribuut talletaks
   selle (a&#41;) vestluste ajaloo, (b&#41;) üleslaaditud töötajate failid, (c&#41;) vektormanused&#46;
3. **Kavanda kinnituse töövoog.** Lisa agendile oletuslik „loo Jira pilet” MCP&#45;tööriist&#46;
   Mida `approval_mode` kasutaksid ja miks?
4. **Kulude kompromiss.** Kirjuta kaks või kolm lauset suure liiklusega agendi lihtsast
   standardsele seadistusele ülemineku kulumõjude kohta&#46;

---

## Ressursid

- [Võimekuse hostid — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standardne agendi seadistus (sisseehitatud valmisolek ettevõtte vajadusteks)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Kasuta enda ressursse](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Seadista oma agendikeskkond (põhi- või standardvariant)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Seadista Foundry Agent Service'i privaatvõrk](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Lisa oma projektile ühendus](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP-server](https://learn.microsoft.com/training/support/mcp)
- [Mudeli konteksti protokoll](https://modelcontextprotocol.io/)

---

**Eelmine:** [Õppetund 4 — Agendi juurutamine](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Järgmine:** [Õppetund 6 — Microsofti tööriistakast](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Lahtiütlus**:
See dokument on tõlgitud kasutades AI tõlketeenust [Co-op Translator](https://github.com/Azure/co-op-translator). Kuigi me püüdleme täpsuse poole, palun pange tähele, et automatiseeritud tõlgetes võib esineda vigu või ebatäpsusi. Originaaldokument selle emakeeles tuleks pidada autoriteetseks allikaks. Olulise teabe puhul soovitatakse kasutada professionaalset inimtõlget. Me ei vastuta selle tõlkega seotud eksimustest või valesti mõistmistest.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->