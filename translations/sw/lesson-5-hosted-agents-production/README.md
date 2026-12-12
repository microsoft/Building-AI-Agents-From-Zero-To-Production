# Somo la 5: Mawakala Wanaopangishwa wa Uzalishaji — Hifadhi, Kumbukumbu na Utawala

Katika [Somo la 4](../lesson-4-agentdeployment/README.md) ulipeleka Agent ya Kuingiza Wasanidi Programu
kama **Microsoft Foundry Hosted Agent** na ukaweka kiolesura cha mbele cha ChatKit mbele yake. Somo hilo lilijibu swali la
somo hilo lilijibu *"ninapelekaje wakala kwenye uzalishaji?"*. Somo hili linajibu maswali yanayofuata
katika biashara: **Data ya wakala wangu huhifadhiwa wapi? Nani anaidhibiti? Ninawezaje kutimiza mahitaji ya uzingatiaji,
mitandao na utawala?**

Wazo moja muhimu zaidi katika somo hili ni tofauti kati ya **Hosted Agent** na
**Capability Host** — dhana mbili ambazo ni rahisi kuzichanganya lakini hutatua matatizo tofauti kabisa
.

## Malengo ya Kujifunza

Mwisho wa somo hili utaweza:

- Eleza kile ambacho **Hosted Agent** inakupa (utekelezaji unaosimamiwa na Microsoft) na kile ambacho **haitoi**.
- Chagua nani anayemiliki uratibu: prompt agent, harness ya Microsoft Copilot **(ya onyesho la awali)** katika
  Foundry, au msimbo wako wa hosted-agent.
- Eleza **Capability Host** ni nini na ni wakati gani hasa unauhitaji.
- Chagua kati ya **usanidi wa msingi wa wakala** (hifadhi inayosimamiwa na Microsoft) na **usanidi wa kawaida wa wakala**
  (rasilimali za Azure unazomiliki).
- Elewa jinsi **historia ya mazungumzo, upakiaji wa faili na hifadhi za vekta** zinavyohifadhiwa, na jinsi
  ya kuzielekeza kwenye Azure Cosmos DB, Azure Storage na Azure AI Search zako.
- Tumia vidhibiti vya utawala: mamlaka ya data, mitandao ya faragha na **uidhinishaji wa zana za Hosted MCP**.

---

## Mahitaji ya Awali

1. Umekamilisha [Somo la 4](../lesson-4-agentdeployment/README.md) — umesambaza hosted agent.
2. Mradi wa **Microsoft Foundry** na akaunti ya Azure yenye ruhusa ya kuunda rasilimali
   (Cosmos DB, Storage, Azure AI Search) na kugawa majukumu kwenye usajili/na kikundi cha rasilimali.
3. **Azure CLI** imeingia: `az login` (na `az account set --subscription <id>` ikiwa una
   zaidi ya usajili mmoja).
4. Ukifuata utaratibu wa hiari wa utoaji wa rasilimali, **Azure CLI yenye Bicep** na nafasi ya matumizi kwa
   muundo, SKU na eneo ulilochagua. Hakuna haja ya kusakinisha kifurushi cha Python kwa somo hili.

> Somo hili linahusu zaidi dhana na udhibiti wa mfumo. Unaweza kulisoma lote bila
> kutoa rasilimali zozote, kisha utumie mazoezi ya vitendo ukiwa tayari kusanidi
> usanidi wa kawaida.

---

## 1. Hosted Agents: kile ambacho Foundry inakudhibitia

A **Hosted Agent** ni wakala ambaye *mazingira ya utekelezaji* yanasimamiwa kikamilifu na Microsoft
Foundry Agent Service. Unaposambaza hosted agent (kama ulivyofanya katika Somo la 4), Foundry hutoa:

- **Rasilimali za kompyuta** — mazingira ya utekelezaji yanayotumia msimbo na zana za wakala wako.
- **Ukubwa wa rasilimali za kompyuta** — Foundry hudhibiti ugawaji wa sandbox; maombi ya Somo la 4 ya `azure.yaml` rasilimali
  CPU na kumbukumbu kwa kila sandbox.
- **Utambulisho** — utambulisho unaosimamiwa wa wakala, ili uthibitishe utambulisho wake kwenye Azure bila siri.
- **Ufuatiliaji** — ufuatiliaji na data za telemetry (tazama sehemu ya ufuatiliaji katika Somo la 3).
- **Usimamizi wa vipindi** — jukwaa linasimamia vipindi vya hosted. Wanaoita wakala bado lazima wabainishe
  mazungumzo, waunganishe majibu au watume historia inayohitajika kwa zamu inayofuata.

> **Jambo kuu:** Huhitaji **hata kidogo** kusanidi Capability Host ili tu *kuendesha* Hosted
> Agent. Hosted agent hufanya kazi moja kwa moja kwenye miundombinu inayosimamiwa na Microsoft.

> **Chaguo la upangishaji (onyesho la awali).** Kwa chaguomsingi, Foundry pia huendesha rasilimali za kompyuta. Ikiwa
> shirika lako lazima liendeshe mzigo wa kazi wa mawakala ndani ya mpaka wake wa Kubernetes, Foundry inaweza kupangisha
> container agent hiyo hiyo kwenye **klasta ya AKS unayomiliki**. Hilo hukupa jukumu la uendeshaji wa klasta
> na lina tofauti za vipengele. Tazama [Somo la 8](../lesson-8-hosted-agents-on-aks/README.md).

### Kuendesha hosted agent iliyosambazwa

Kutoka kwenye **saraka ya usambazaji iliyoanzishwa** katika Somo la 4, kagua toleo na
endpoint yake. `show` huripoti ikiwa toleo linafanya kazi; `endpoint show` huripoti jinsi wateja wanavyoweza
kulifikia. Hakuna amri kati ya hizo inayotuma ombi kwa modeli.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Tumia `agent_session_id` iliyorejeshwa na `create` kwa `SESSION_ID` hapa chini (Bash). Kipindi hiki ni
sandbox iliyotengwa kwa VM, **si** nakala ya mazungumzo. Kwa kawaida, mwito wa kwanza hukitengeneza;
kitengeneze waziwazi unapohitaji kuweka faili kabla ya ombi la kwanza.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` huachilia rasilimali za kompyuta zinazoendeshwa na huhifadhi faili za kipindi cha kawaida; `delete` huondoa kabisa
kipindi na faili zake. Hakuna kati ya hivyo kinachochukua nafasi ya kufuta mazungumzo ya Responses.
Foundry hupima rasilimali za kompyuta **kwa kila kipindi**, si kwa kila nakala: mgao wa CPU na RAM wa Somo la 4 hutozwa
kwa kila sandbox inayotumika, ikijumuisha muda wa kutotumika hadi isimamishwe. Kagua [upatikanaji wa maeneo ya hosted-agent
na bei](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
kabla ya kuchagua eneo la usambazaji. Hakuna swichi za onyesho la awali zinazohitajika kwa zoezi hili.
Ili kuita wakala kiotomatiki kwa ratiba au tukio, tazama [Somo la 10: taratibu](../lesson-10-routines/README.md) (onyesho la awali).
Kwa milango ya tathmini ya pull request, majaribio ya haraka, usambazaji wa hatua kwa hatua na uhamishaji wa toleo, tazama
[Somo la 13: CI/na CD kwa Mawakala](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent au harness ya Copilot?

Katika [Somo la 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), ulichagua aina ya wakala
kabla ya kuchagua maelezo ya usambazaji. A **Hosted Agent** inahusu *mahali wakala wako anapoendeshwa*, lakini
uchaguzi wa aina na mazingira ya utekelezaji pia huamua **nani anayemiliki uratibu**. upangishaji wa Foundry
haumaanishi kwamba msimbo wako unadhibitiwa na mtiririko wa udhibiti wa Foundry.

| Chaguo katika Foundry | Nani anayemiliki uratibu? | Unachodumisha | Ichague wakati |
|---|---|---|---|
| **Prompt agent** | Foundry huratibu modeli na zana zinazotumika zilizosanidiwa | Ufafanuzi wenye matoleo: modeli, maagizo na zana | Usanidi unatosha kwa kazi hiyo |
| **Prompt agent yenye harness ya Microsoft Copilot (onyesho la awali)** | Microsoft huendesha kitanzi kinachosimamiwa, zana, ujuzi, nafasi ya kazi ya sandbox na ugawaji uliojengewa ndani kwa mawakala wadogo | Ufafanuzi wa prompt-agent na zana na ujuzi zilizokaguliwa | Unahitaji kazi ya hatua nyingi kwa zana, ujuzi, faili au amri bila kuendesha mazingira ya utekelezaji |
| **Hosted agent** | Unamiliki mfumo na mtiririko wa udhibiti wa programu; Foundry husimamia upangishaji | Msimbo, container, vitegemezi, middleware na tabia ya urejeshaji | Unahitaji hali maalum, matawi, idhini ya binadamu, makabidhiano au uratibu wa mawakala wengi |

Harness ni **chaguo la mazingira ya utekelezaji kwa prompt agent**, si aina nyingine ya wakala. Prompt agents
zenye harness au zisizo nayo huitwa kupitia Responses API. Chagua hosted agent ikiwa
unahitaji kubadilisha mfumo, vitegemezi au muundo wa mchakato badala ya kusanidi
kitanzi kinachosimamiwa. Ustahimilivu wa muda mrefu kwa hosted agents ulipatikana kwa ujumla tarehe
**28 Oktoba 2026**; programu yako bado inahitaji vituo vya ukaguzi na kinga dhidi ya vitendo vinavyojirudia.
Hauwezeshwi kwa kuhifadhi tu mazungumzo.

> **Jambo kuu:** Harness ya Microsoft Copilot katika Foundry iko katika **(onyesho la awali)**. Ichague wakati wa
> kuunda wakala pekee; kubadilisha wakala uliopo hakutumiki. Matumizi ya modeli unayomiliki mwenyewe
> hayatumiki, na Microsoft haipendekezi mazingira haya ya utekelezaji ya onyesho la awali kwa mzigo wa kazi wa uzalishaji.

Tenganisha uamuzi kuhusu data. **Capability Hosts** bado huamua mahali data inayotumika ya Agent Service
inapoishi, bila kujali aina ya wakala unayochagua; hazichagui injini ya uratibu.
Nafasi ya kazi ya mazungumzo ya harness si mbadala wa hifadhi ya kudumu ya matokeo, na
Capability Host si swichi ya kuelekeza upya kila faili ya sandbox au data ya zana ya nje.
Kagua hifadhi na mipaka ya idhini ya kila huduma iliyounganishwa.

Copilot Studio pia hutoa harness ya Microsoft Copilot pamoja na harness yake ya kawaida.
Uandishi wake wa lugha ya kawaida **(ulio katika onyesho la awali)**, wa ujuzi, hooks, Code Interpreter asilia na kumbukumbu
**(ulio katika onyesho la awali)** una usaidizi wake na hutozwa kwa Copilot Credits kulingana na matumizi.
Uboreshaji wa Studio **(ulio katika onyesho la awali)** huunda wakala mpya wa harness kutoka kwa wakala wa kawaida badala ya
kubadilisha wakala uliopo hapohapo.
Usihamishe masharti ya onyesho la awali au dhana za utozaji za Foundry hadi kwenye jukwaa jingine.

---

## 3. Hosted Agents dhidi ya Capability Hosts

**Hosted Agents na Capability Hosts hutatua matatizo tofauti.**

**Hosted Agents** hutoa mazingira ya utekelezaji yanayosimamiwa na Microsoft, yakiwemo rasilimali za kompyuta, upimaji wa ukubwa,
utambulisho, ufuatiliaji na usimamizi wa vipindi. Huhitaji **hata kidogo** Capability Hosts ili tu kuendesha
Hosted Agent.

**Capability Hosts** zinahitajika tu unapotaka Agent Service itumie **rasilimali zinazomilikiwa na mteja
badala ya** hifadhi inayosimamiwa na Microsoft. Ikiwa unaridhika na chaguomsingi ya
hifadhi inayosimamiwa na Microsoft, utafutaji wa vekta na uhifadhi wa mazungumzo, **hakuna usanidi wa Capability Host
unaohitajika.**

Ikiwa shirika lako linahitaji **mamlaka ya data, vidhibiti vya uzingatiaji au hifadhi katika rasilimali zako za
Azure Cosmos DB, Azure Storage Account na Azure AI Search**, basi
usanidi Capability Hosts ili kuunganisha Agent Service na rasilimali hizo.
Chagua mitandao kando: mitandao ya faragha inatumika kwenye usanidi wa msingi au wa kawaida,
kwa kuzingatia [mahitaji ya mitandao](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Kwa sentensi moja:

> A **Hosted Agent** inahusu *mahali wakala wako anapoendeshwa*. A **Capability Host** inahusu *mahali data ya
> wakala wako inapoishi*.

| Suala | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Rasilimali za kompyuta / upimaji wa ukubwa / utambulisho | ✅ Hutolewa | — |
| Ufuatiliaji / ufuatiliaji | ✅ Hutolewa | — |
| Usimamizi wa vipindi vya mazungumzo na thread | ✅ Hutolewa | Huelekeza upya *mahali inapohifadhiwa* |
| Mahali historia ya mazungumzo inapohifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure Cosmos DB yako |
| Mahali faili zilizopakiwa zinapohifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure Storage Account yako |
| Mahali embeddings za vekta zinapohifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure AI Search yako |
| Je, inahitajika ili kuendesha wakala? | Ikiwa tu utachagua aina ya hosted-agent | ❌ Hapana — ni hiari |
| Inahitajika kwa mamlaka ya data / Hifadhi yako mwenyewe? | ❌ Haitoshi peke yake | ✅ Ndiyo |

---

## 4. Usanidi wa msingi dhidi ya usanidi wa kawaida wa wakala

Foundry inaeleza usanidi huu wawili wa data kama **wa msingi** na **wa kawaida** wa wakala.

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

### Wakati wa kubaki kwenye usanidi wa msingi (hakuna Capability Host)

- Utengenezaji, uundaji wa mifano na majaribio.
- Zana za ndani ambazo sera yako ya kushughulikia data inaruhusu hifadhi inayosimamiwa na Microsoft.
- Unataka njia ya haraka zaidi ya kupata wakala unaofanya kazi kwa kutumia miundombinu michache zaidi.

### Wakati wa kuhitaji usanidi wa kawaida (Capability Hosts)

- **Mamlaka ya data** — data ya Agent Service inayotumika lazima ibaki ndani ya usajili wako wa Azure/na eneo lake.
- **Udhibiti wa usalama** — lazima utumie akaunti zako za hifadhi, hifadhidata na huduma za utafutaji.
- **Uzingatiaji** — una mahitaji ya kisheria au ya shirika kuhusu mahali data inapokaa.

Mitandao ya faragha pekee haihitaji usanidi wa kawaida. Usanidi wa msingi na wa kawaida yote yanaunga mkono
mitandao pepe unayomiliki; usanidi wa kawaida pia huweka data ya wakala inayotumika kwenye rasilimali zako.

> **Pendekezo kutoka Microsoft:** tumia *akaunti tofauti za* Foundry na/miradi kwa usanidi wa kawaida dhidi ya
> usanidi wa msingi. Ufafanuzi wa mawakala, faili, mazungumzo na hifadhi za vekta zilizopo **hazihamishwi
> zenyewe** unapobadilisha hifadhi. Usifanye majaribio kwenye mradi wako unaotumika wa Somo la 4.

---

## 5. Jinsi Capability Hosts zinavyofanya kazi

A **Capability Host** ni rasilimali ndogo unayoisanidi katika **viwango viwili**: akaunti ya **Foundry**
na mradi wa **Foundry**. Huieleza Agent Service mahali pa kuhifadhi na kuchakata data ya wakala:
historia ya mazungumzo, upakiaji wa faili na hifadhi za vekta.

Kanuni mbili ni muhimu zaidi:

1. **Akaunti kabla ya mradi.** Huwezi kuunda capability host ya mradi isipokuwa
   capability host ya kiwango cha akaunti iwepo tayari.
2. **Usanidi haurithiwi.** Capability host ya **mradi** ndiyo ambayo Agent Service
   husoma hasa ili kuamua hifadhi zipi za/mazungumzo na/rasilimali za vekta itumie. Miunganisho ya kiwango cha akaunti
   ni *si* inayotumiwa kiotomatiki na mradi — capability host ya mradi lazima
   iirejelee waziwazi.

### Miunganisho inayohitajika kwa usanidi wa kawaida

Capability hosts hurejelea **miunganisho** (iliyoundwa katika akaunti yako ya Foundry/na mradi) inayoelekeza kwenye
rasilimali zako za Azure:

| Sifa ya capability host | Huhifadhi | Rasilimali yako ya Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Ufafanuzi wa mawakala + historia ya mazungumzo | Azure Cosmos DB |
| `storageConnections` | Upakiaji wa faili / hifadhi ya blob | Azure Storage Account |
| `vectorStoreConnections` | Embeddings za vekta kwa ajili ya urejeshaji/utafutaji | Azure AI Search |
| `aiServicesConnections` *(hiari)* | Usambazaji wa modeli zako mwenyewe | Azure OpenAI |

Kila muunganisho lazima uwe na `authType`, `category`, `target` (ya huduma **URL ya endpoint**, si
kitambulisho cha rasilimali), na `metadata.ResourceId` (kitambulisho kamili cha rasilimali ya Azure) kilichowekwa, la sivyo Agent Service
haiwezi kupata rasilimali wakati wa utekelezaji.

### Kusanidi capability hosts (kwenye safu ya udhibiti)

Kwa mazingira mapya ya majaribio, tumia ya Microsoft [kiolezo cha Bicep cha usanidi wa kawaida](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Hutoa au huunganisha huduma za hifadhi, husanidi miunganisho na ugawaji wa majukumu,
na huunda capability hosts kwa mpangilio unaohitajika. Soma vigezo vya kiolezo **kabla ya**
kukisambaza: chagua toleo la `gpt-5.1` modeli linalotumika na uwezo wa eneo lako badala ya
kukubali modeli chaguomsingi, na kagua rasilimali za hiari za telemetry. Hii inaweza kutoza ada
hata kama hakuna anayeita wakala. Tumia [usanidi wa mtandao wa faragha](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
badala ya kiolezo cha mtandao wa umma inapohitajika.

Zifuatazo **Azure Resource Manager** maombi yanaonyesha rasilimali mbili tu za capability host
rasilimali; haz **fanyi** huduma, ruhusa au miunganisho ya msingi. Kwanza
unda **account** capability host na usubiri utoaji ukamilike kwa mafanikio:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Kisha unda **project** capability host inayorejelea miunganisho yako:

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

> **Vizuizi vya kukumbuka:**
> - **Capability host moja kwa kila wigo.** Ya pili katika wigo huo huo itarudisha `409 Conflict`.
> - **Hakuna masasisho.** Ili kubadilisha usanidi ni lazima **ufute na uunde upya** capability host.
> - **Ufutaji una madhara yasiyoweza kutenduliwa.** Kufuta capability host huondoa ufikiaji wa mawakala kwenye faili,
>   mazungumzo na hifadhi za vekta ilizoelekeza.

### Thibitisha kuwa inafanya kazi

Baada ya usanidi, endesha mazungumzo ya majaribio na uthibitishe kuwa:

- Mazungumzo yanaonekana katika **Azure Cosmos DB yako**.
- Faili zilizopakiwa zinaonekana katika **akaunti yako ya Azure Storage**.
- Data ya vekta inaonekana katika **faharasa yako ya Azure AI Search**.

---

## 6. Usimamizi wa kumbukumbu na muktadha

"Usimamizi wa kipindi" (kipengele cha Hosted Agent) na "mahali ambapo nyuzi huhifadhiwa" (kipengele cha Capability Host
vinahusika) kuipa agenti yako **kumbukumbu**:

- Mazungumzo ya **Foundry** huhifadhi vipengee vya gumzo kwa mpangilio. Vinginevyo, Responses API inaweza
  kuunganisha miito kupitia `previous_response_id`, kama ilivyo katika majaribio ya smoke ya Somo la 4. Hii si
  sawa na kuhifadhi hali yoyote ya mchakato au kukumbuka mazungumzo yote ya awali.
- Katika **usanidi wa msingi**, hali ya mazungumzo ya nyuzi/huhifadhiwa katika hifadhi inayodhibitiwa na Microsoft.
- Katika **usanidi wa kawaida**, hali hiyo hiyo huhifadhiwa katika **Azure Cosmos DB yako** kupitia
  `threadStorageConnections` — hivyo kupata historia ya mazungumzo ya kudumu, inayoweza kuulizwa maswali na iliyo chini ya mamlaka yako.

Nyuzi ya **ChatKit ya Somo la 4** ni rekodi tofauti katika hifadhidata ya SQLite ya backend. Vipengee vyake
vya hivi karibuni huchezwa tena kwenye ombi linalofuata. Capability Host **hai** hamishi
hifadhidata hiyo, vifuatiliaji, trafiki ya MCP au data ya zana za nje hadi Cosmos DB. Zingatia nakala hizo
kando unapobuni sera za muda wa kuhifadhi, ufikiaji na ufutaji.

**Kumbukumbu ya muda mrefu (hakikisho).** Mazungumzo hukumbuka gumzo moja. Ili kukumbuka taarifa za mtumiaji
katika mazungumzo tofauti, tumia hifadhi ya kumbukumbu ya Foundry, inayofafanuliwa katika
[Somo la 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Orodha hakiki ya usimamizi na usalama

Tumia orodha hii hakiki unapohamisha agenti iliyopangishwa kutoka hatua ya mfano hadi uzalishaji:

- [ ] **Andika aina ya agenti na chaguo la runtime;** usiweke runtime za hakikisho kama vile
      Microsoft Copilot harness **(ya hakikisho)** katika Foundry kwenye uzalishaji.
- [ ] **Amua kati ya usanidi wa msingi na wa kawaida** kwa kutumia maswali katika §4 — andika uamuzi huo.
- [ ] **Ukuu wa mamlaka ya data:** ikihitajika, sanidi Capability Hosts ili historia ya mazungumzo
      (ya Cosmos DB), faili (za Storage), na vekta (za AI Search) zibaki katika usajili wako/na eneo lake.
- [ ] **Uunganishaji wa faragha:** chagua usanidi wa mtandao pepe wa BYO unaotumika kwa usanidi wa msingi au
      wa kawaida, na kagua vitegemezi vya trafiki inayotoka badala ya kudhani kuwa trafiki yote ya zana hubaki
      ndani ya mtandao wako.
- [ ] **RBAC:** toa ruhusa za chini kabisa. Kuunda capability hosts kunahitaji **Contributor** kwenye
      akaunti ya Foundry; kutoa ufikiaji kwa rasilimali zako za Azure kunahitaji **User Access Administrator**
      au **Owner**.
- [ ] **Usimamizi wa zana za Hosted MCP:** kagua kila seva ya MCP ambayo agenti yako inaweza kuita na uweke
      **hali ya idhini** (tazama §8). Usiruhusu kamwe zana ya nje ambayo haijakaguliwa kufikiwa na agenti ya uzalishaji.
- [ ] **Uwezo wa kuchunguza:** thibitisha kuwa ufuatiliaji/na telemetry vimewashwa (katika Somo la 3) ili uweze kukagua miito ya zana.
- [ ] **Gharama:** Rasilimali za BYO (Cosmos DB, AI Search, Storage) hutozwa kwenye *usajili* wako —
      zipime ukubwa na uzifuatilie. Usanidi wa msingi hujumuisha hifadhi ndani ya huduma inayodhibitiwa.

---

## 8. Zana za Hosted MCP na utiririshaji wa kazi wa idhini

Developer Onboarding Agent katika Somo la 4 tayari hutumia **zana ya Hosted MCP** —
[seva ya Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — iliyoongezwa kwa kutumia:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

The **Model Context Protocol (MCP)** ni kiwango huria kinachomruhusu agenti kugundua na kuita
zana za nje kupitia kiolesura sanifu. **Zana za Hosted MCP** huruhusu Foundry kuita seva ya MCP kwa
niaba ya agenti. Njia mbili za usimamizi ni muhimu katika uzalishaji:

- **`approval_mode`** — hudhibiti kama/mpigaji simu binadamu lazima aidhinishe kila mwito wa zana.
  - `never_require` inafaa kwa seva inayoaminika, ya kusoma pekee kama Microsoft Learn.
  - Kwa seva zinazoweza **kuandika** au kufikia mifumo nyeti, hitaji idhini ili mwito
    ukaguliwe kabla ya kutekelezwa. Huu ndio **mtiririko wako wa idhini**.
- **Orodha ya seva zinazoruhusiwa** — unganisha tu seva za MCP ulizokagua na kuziamini. Ichukulie
  URL kama utegemezi mwingine wowote wa uzalishaji.

> **Zoezi la usanifu:** badilisha sera kwenye karatasi iwe `always_require`. Ungeonyesha wapi
> jina la zana na hoja zake, kuthibitisha utambulisho wa mkaguzi, na kutuma idhini au katazo lake
> kwa agenti? Adapta ya ChatKit ya maandishi pekee katika Somo la 4 **hait** ekelezi mzunguko huo wa kwenda na kurudi;
> kubadilisha alama pekee hakuundi kiolesura cha uthibitishaji.

---

## Kilichothibitishwa

Kilikaguliwa tarehe 10 Desemba 2026 kwa kutumia `azd` 1.40.2 na `azure.ai.agents` 1.3.1 dhidi ya mradi wa muda wa
Microsoft Foundry, kwa kutumia agenti ya Somo la 4.

- **Endesha moja kwa moja:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` na `delete --force`.
- **Endesha moja kwa moja kupitia SDK, si CLI:** kuunda, kuorodhesha na kuonyesha kipindi. Ucheleweshaji wa kuingia kwenye akaunti kwenye
  mashine ya majaribio ulisababisha miito inayolingana ya `azd ai agent sessions create`, `list` na `show` kushindwa mara kwa mara, kwa hiyo
  amri halisi katika [Kuendesha agenti iliyopangishwa iliyowekwa](#operate-a-deployed-hosted-agent) hazijathibitishwa
  moja kwa moja kwa amri hizo tatu ndogo (zipo kwenye usaidizi wa CLI).
- **Haikuendeshwa:** usanidi wa kawaida wenye Capability Hosts (sehemu ya 3 hadi 5), hifadhi zako mwenyewe, na
  orodha hakiki ya usimamizi. Chukulia sehemu hizo kama mwongozo wa usanifu, na kagua kila amri katika ukurasa wa Learn uliounganishwa
  kabla ya kuiendesha katika mazingira yako.

---

## Mazoezi ya vitendo

1. **ainisha hali.** Kwa kila mojawapo ya hali hizi, amua kati ya *usanidi wa msingi* au *usanidi wa kawaida* na ueleze sababu:
   (a) onyesho la hackathon, (b) msaidizi wa kuandikisha wagonjwa anayeshughulikia PII, (c) botu ya ndani ya
   maswali yanayoulizwa mara kwa mara, (d) agenti ya benki inayopaswa kuhifadhi data yote ndani ya eneo husika.
2. **Panga hifadhi.** Kwa agenti ya Somo la 4, orodhesha sifa za capability host ambazo zingehifadhi
   yake (a) historia ya gumzo, (b) faili za wafanyakazi zilizopakiwa, (c) embeddings za vekta.
3. **Buni mtiririko wa kazi wa idhini.** Ongeza kwa dhana zana ya MCP ya "kuunda tiketi ya Jira" kwenye agenti.
   Unge `approval_mode` tumia nini na kwa nini?
4. **Ulinganisho wa gharama.** Andika sentensi mbili au tatu kuhusu athari za gharama za kuhama kutoka usanidi wa msingi
   hadi usanidi wa kawaida kwa agenti yenye trafiki nyingi.
5. **Ainisha hali: prompt agent, prompt agent + Copilot harness, au hosted agent.**
   Chagua kwa (a) FAQ inayotumia zana za utafutaji zinazotumika, (b) jaribio la hakikisho pekee linalotafiti
   faili kwa kutumia ujuzi na amri za shell, na (c) mtiririko wa uzalishaji wa kuandikisha watu wenye
   middleware maalum, idhini na uhamishaji kwa wataalamu. Eleza ni nani anayesimamia uratibu na kwa nini
   Microsoft Copilot harness **(ya hakikisho)** katika Foundry si chaguo la uzalishaji.

---

## Rasilimali

- [Kiolezo cha Bicep cha usanidi wa kawaida na masharti ya awali](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Usanidi wa kawaida wa agenti (utayari wa biashara uliojengewa ndani)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Tumia rasilimali zako mwenyewe](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Sanidi mazingira ya agenti yako (msingi dhidi ya kawaida)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Sanidi mtandao wa faragha kwa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ongeza muunganisho kwenye mradi wako](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Seva ya Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia Microsoft Copilot harness pamoja na prompt agents (hakikisho)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la Microsoft Copilot harness na uimara wa hosted-agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaotumia Microsoft Copilot harness katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala wa declarative na custom engine kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Uunganishaji wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Uimara kwa hosted agents zinazotumika kwa muda mrefu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Chaguo za mitandao kwa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent kwenye klasta yako ya AKS (hakikisho)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — tazama [Somo la 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Pata toleo jipya la Microsoft Copilot harness katika Copilot Studio (hakikisho)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Usafishaji:** Ikiwa ulitoa maabara maalum, kagua rasilimali zake na ufute kundi la rasilimali la maabara
ukimaliza. Kufuta agenti pekee hakukomeshi malipo ya utafutaji wake wa BYO
, hifadhidata, hifadhi au rasilimali za ufuatiliaji. Usifute rasilimali zinazoshirikiwa.

**Iliyotangulia:** [Somo la 4 — Uwekaji wa Agenti](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Inayofuata:** [Somo la 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->