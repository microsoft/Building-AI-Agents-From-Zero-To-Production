# Somo la 5: Wakala Wanaopangishwa kwa Uzalishaji — Hifadhi, Kumbukumbu na Utawala

Katika [Somo la 4](../lesson-4-agentdeployment/README.md) ulisambaza Developer Onboarding
Agent kama **Microsoft Foundry Hosted Agent** na ukaweka kiolesura cha ChatKit mbele yake. Somo hilo
lilijibu swali *"nitasafirishaje wakala?"*. Somo hili linajibu maswali yanayofuata
katika biashara: **Data ya wakala wangu huhifadhiwa wapi? Nani huidhibiti? Nitakidhi vipi mahitaji ya uzingatiaji,
mitandao na utawala?**

Wazo moja muhimu zaidi katika somo hili ni tofauti kati ya **Hosted Agent** na
**Capability Host** — dhana mbili ambazo ni rahisi kuchanganya lakini hutatua matatizo tofauti kabisa
.

## Malengo ya Kujifunza

Mwisho wa somo hili utaweza:

- Kueleza kile ambacho **Hosted Agent** inakupa (utekelezaji unaosimamiwa na Microsoft) na kile ambacho **haitoi**.
- Kuchagua nani anamiliki uratibu: wakala wa prompt, mfumo wa Microsoft Copilot **(wa hakikisho)** katika
  Foundry, au msimbo wako wa hosted-agent.
- Kueleza **Capability Host** ni nini na ni wakati gani hasa unaouhitaji.
- Kuchagua kati ya **usanidi wa msingi wa wakala** (hifadhi inayosimamiwa na Microsoft) na **usanidi wa kawaida wa wakala**
  (rasilimali za Azure unazomiliki).
- Kuelewa jinsi **historia ya mazungumzo, upakiaji wa faili na hifadhi za vekta** zinavyohifadhiwa, na jinsi
  ya kuelekeza kwenye Azure Cosmos DB, Azure Storage na Azure AI Search zako.
- Kutumia vidhibiti vya utawala: mamlaka ya data, mitandao ya faragha na **uidhinishaji wa zana za Hosted MCP**.

---

## Masharti ya Awali

1. Umemaliza [Somo la 4](../lesson-4-agentdeployment/README.md) — umesambaza hosted agent.
2. Mradi wa **Microsoft Foundry** na akaunti ya Azure yenye ruhusa ya kuunda rasilimali
   (Cosmos DB, Storage, Azure AI Search) na kugawa majukumu katika/kikundi cha rasilimali.
3. **Azure CLI** iliyothibitishwa: `az login` (na `az account set --subscription <id>` ikiwa una
   zaidi ya usajili mmoja).
4. Ukifuata utaratibu wa hiari wa utoaji wa rasilimali, **Azure CLI yenye Bicep** na nafasi ya kutosha kwa
   muundo, SKU na eneo lililochaguliwa. Hakuna haja ya kusakinisha kifurushi cha Python kwa somo hili.

> Somo hili linahusu zaidi dhana na safu ya udhibiti. Unaweza kulisoma lote bila
> kutoa rasilimali yoyote, kisha utumie mazoezi ya vitendo ukiwa tayari kusanidi
> usanidi wa kawaida.

---

## 1. Hosted Agents: kile ambacho Foundry inakusimamia

A **Hosted Agent** ni wakala ambaye *mazingira yake ya utekelezaji* yanasimamiwa kikamilifu na Microsoft
Foundry Agent Service. Unaposambaza hosted agent (kama ulivyofanya katika Somo la 4), Foundry hutoa:

- **Kompyuta** — mazingira ya utekelezaji yanayoendesha msimbo na zana za wakala wako.
- **Ukubwa wa kompyuta** — Foundry hudhibiti ugawaji wa sandbox; `azure.yaml` maombi
  ya Somo la 4 yanaweka CPU na kumbukumbu kwa kila sandbox.
- **Utambulisho** — utambulisho unaosimamiwa wa wakala, ili uthibitishe utambulisho wake kwa Azure bila siri.
- **Uangalizi** — ufuatiliaji na telemetry (tazama sehemu ya uangalizi katika Somo la 3).
- **Usimamizi wa vipindi** — jukwaa husimamia vipindi vya hosted. Wapigaji bado lazima watambue
  mazungumzo, waunganishe majibu au watume historia inayohitajika kwa zamu inayofuata.

> **Jambo kuu:** Huhitaji **kabisa** kusanidi Capability Host ili tu *kuendesha* Hosted
> Agent. Hosted agent hufanya kazi moja kwa moja kwenye miundombinu inayosimamiwa na Microsoft.

> **Chaguo la upangishaji (hakikisho).** Kwa chaguomsingi Foundry pia huendesha kompyuta. Ikiwa
> shirika lako lazima liendeshe mzigo wa kazi wa wakala ndani ya mipaka ya Kubernetes yake, Foundry inaweza kupangisha
> container agent ileile kwenye **klasta ya AKS unayomiliki**. Hilo linakuhamishia jukumu la uendeshaji wa klasta
> na lina tofauti za vipengele. Tazama [Somo la 8](../lesson-8-hosted-agents-on-aks/README.md).

### Kuendesha hosted agent iliyosambazwa

Kutoka kwenye **saraka ya usambazaji iliyotayarishwa** katika Somo la 4, kagua toleo na
endpoint yake inayoweza kuitwa. `show` huonyesha ikiwa toleo linafanya kazi; `endpoint show` huonyesha jinsi wateja wanavyoweza
kulifikia. Hakuna amri kati ya hizi inayotuma ombi kwa modeli.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Tumia `agent_session_id` iliyorejeshwa na `create` kwa `SESSION_ID` hapa chini (Bash). Kipindi hiki ni
sandbox iliyotengwa na VM, **si** nakala ya mazungumzo. Kwa kawaida ombi la kwanza huiunda;
unda moja waziwazi unapohitaji kuweka faili kabla ya ombi la kwanza.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` huachilia kompyuta inayoendelea kutumika na kuhifadhi faili za kipindi cha kawaida; `delete` huondoa kabisa
kipindi na faili zake. Hakuna kati ya hivi kinachochukua nafasi ya kufuta mazungumzo ya Responses.
Foundry hupima ukubwa **kwa kila kipindi**, si kwa kila nakala: mgao wa CPU na RAM wa Somo la 4 hutozwa
kwa kila sandbox inayotumika, ikijumuisha muda wa kutokuwa na shughuli hadi isimamishwe. Kagua [upatikanaji wa hosted-agent katika eneo
na bei](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
kabla ya kuchagua eneo la usambazaji. Hakuna swichi za hakikisho zinazohitajika kwa zoezi hili.
Ili kuita wakala kiotomatiki kwa kipima muda au tukio, tazama [Somo la 10: taratibu](../lesson-10-routines/README.md) (hakikisho).
Kwa vizuizi vya tathmini ya pull request, majaribio ya awali, usambazaji wa hatua kwa hatua na uendelezaji, tazama
[Somo la 13: CI/na CD kwa Agents](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent au mfumo wa Copilot?

Katika [Somo la 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), ulichagua aina ya wakala
kabla ya kuchagua maelezo ya usambazaji. A **Hosted Agent** inahusu *mahali wakala wako anapoendeshwa*, lakini
chaguo la aina na mazingira ya utekelezaji pia huamua **nani anamiliki uratibu**. Kupangisha kwenye Foundry
hakumaanishi kuwa msimbo wako haufafanui mtiririko wake wa udhibiti.

| Chaguo katika Foundry | Nani anamiliki uratibu? | Unachodumisha | Ichague wakati |
|---|---|---|---|
| **Prompt agent** | Foundry huratibu modeli iliyosanidiwa na zana zinazotumika | Ufafanuzi wenye matoleo: modeli, maagizo na zana | Usanidi unatimiza kazi |
| **Prompt agent yenye mfumo wa Microsoft Copilot (hakikisho)** | Microsoft huendesha mzunguko unaosimamiwa, zana, ujuzi, nafasi ya kazi ya sandbox na ugawaji wa kazi kwa mawakala wadogo uliojengewa ndani | Ufafanuzi wa prompt-agent na zana na ujuzi uliokaguliwa | Unahitaji kazi za hatua nyingi kwa zana, ujuzi, faili au amri bila kuendesha mazingira ya utekelezaji |
| **Hosted agent** | Unamiliki mfumo na mtiririko wa udhibiti wa programu; Foundry husimamia upangishaji | Msimbo, container, vitegemezi, middleware na tabia ya urejeshaji | Unahitaji hali maalum, matawi, idhini za binadamu, makabidhiano au uratibu wa mawakala wengi |

Mfumo huo ni **chaguo la mazingira ya utekelezaji kwa prompt agent**, si aina nyingine ya wakala. Prompt agents
zenye au zisizo na mfumo huo huitwa kupitia Responses API. Chagua hosted agent ikiwa
unahitaji kubadilisha mfumo, vitegemezi au muundo wa mchakato badala ya kusanidi
mzunguko unaosimamiwa. Ustahimilivu wa muda mrefu kwa hosted agents ulipatikana kwa ujumla tarehe
**28 Oktoba 2026**; programu yako bado inahitaji vituo vya ukaguzi na ulinzi dhidi ya vitendo vinavyojirudia.
Hauwezeshwi kwa kuhifadhi tu mazungumzo.

> **Jambo kuu:** Mfumo wa Microsoft Copilot katika Foundry uko katika **(hakikisho)**. Uchague tu wakati wa
> kuunda wakala; kubadilisha wakala uliopo hakutumiki. Kutumia modeli yako mwenyewe hakutumiki, na Microsoft haipendekezi mazingira haya ya utekelezaji ya hakikisho kwa mizigo ya kazi ya uzalishaji.
> na Microsoft haipendekezi mazingira haya ya utekelezaji ya hakikisho kwa mizigo ya kazi ya uzalishaji.

Tenganisha uamuzi wa data. **Capability Hosts** bado huamua mahali data inayotumika na Agent Service
inapoishi, bila kujali aina ya wakala utakayochagua; hazichagui injini ya uratibu.
Nafasi ya mazungumzo ya mfumo huo haichukui nafasi ya hifadhi ya kudumu ya matokeo, na
Capability Host si swichi ya kuelekeza upya kila faili ya sandbox au data ya zana ya nje.
Kagua hifadhi na mipaka ya idhini ya kila huduma iliyounganishwa.

Copilot Studio pia hutoa mfumo wa Microsoft Copilot pamoja na mfumo wake wa kawaida.
Uandishi wake wa lugha asilia **(wa hakikisho)**, ujuzi, hooks, Code Interpreter asilia na kumbukumbu
**(za hakikisho)** zina masharti yao ya usaidizi na hutozwa kwa Copilot Credits kulingana na matumizi.
Uboreshaji wa Studio **(wa hakikisho)** huunda wakala mpya wa mfumo kutoka kwa wakala wa kawaida badala ya
kubadilisha wakala uliopo moja kwa moja.
Usihamishe masharti ya hakikisho au dhana za utozaji za Foundry hadi jukwaa jingine.

---

## 3. Hosted Agents dhidi ya Capability Hosts

**Hosted Agents na Capability Hosts hutatua matatizo tofauti.**

**Hosted Agents** hutoa mazingira ya utekelezaji yanayosimamiwa na Microsoft, yakiwemo kompyuta, upanuzi wa ukubwa,
utambulisho, uangalizi na usimamizi wa vipindi. Huhitaji **kabisa** Capability Hosts ili tu kuendesha
Hosted Agent.

**Capability Hosts** zinahitajika tu unapotaka Agent Service itumie **rasilimali zinazomilikiwa na mteja
badala ya** hifadhi inayosimamiwa na Microsoft. Ikiwa unaridhika na hifadhi chaguomsingi inayosimamiwa na Microsoft,
utafutaji wa vekta na udumishaji wa mazungumzo, **hakuna usanidi wa Capability Host
unaohitajika.**

Ikiwa shirika lako linahitaji **mamlaka ya data, vidhibiti vya uzingatiaji au hifadhi katika rasilimali zako za
Azure Cosmos DB, Azure Storage Account na Azure AI Search**, basi
unasani Capability Hosts ili kuunganisha Agent Service na rasilimali hizo.
Chagua mitandao kando: mitandao ya faragha inatumika katika usanidi wa msingi au wa kawaida,
kwa kuzingatia [mahitaji ya mitandao](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Kwa sentensi moja:

> A **Hosted Agent** inahusu *mahali wakala wako anapoendeshwa*. A **Capability Host** inahusu *mahali data ya
> wakala wako ilipo*.

| Jambo linalohusika | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Kompyuta / upanuzi wa ukubwa / utambulisho | ✅ Hutolewa | — |
| Uangalizi / ufuatiliaji | ✅ Hutolewa | — |
| Usimamizi wa vipindi vya mazungumzo na nyuzi | ✅ Hutolewa | Huelekeza upya *mahali inakohifadhiwa* |
| Mahali historia ya mazungumzo huhifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure Cosmos DB yako |
| Mahali faili zilizopakiwa huhifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure Storage Account yako |
| Mahali embedding za vekta huhifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure AI Search yako |
| Inahitajika kuendesha wakala? | Inahitajika tu ukichagua aina ya hosted-agent | ❌ Hapana — ni hiari |
| Inahitajika kwa mamlaka ya data / Hifadhi yako mwenyewe? | ❌ Haitoshi peke yake | ✅ Ndiyo |

---

## 4. Usanidi wa msingi dhidi ya usanidi wa kawaida wa wakala

Foundry inaeleza usanidi huu wawili wa data kama **msingi** na **kawaida** wa wakala.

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

### Wakati wa kubaki kwenye usanidi wa msingi (bila Capability Host)

- Uendelezaji, utengenezaji wa mifano na majaribio.
- Zana za ndani ambapo hifadhi inayosimamiwa na Microsoft inakidhi sera yako ya utunzaji wa data.
- Unataka njia ya haraka zaidi ya kupata wakala unaofanya kazi kwa kutumia miundombinu kidogo zaidi.

### Wakati unapohitaji usanidi wa kawaida (Capability Hosts)

- **Mamlaka ya data** — data ya Agent Service inayotumika lazima ibaki katika usajili wako wa Azure na/eneo lake.
- **Udhibiti wa usalama** — lazima utumie akaunti zako za hifadhi, hifadhidata na huduma za utafutaji.
- **Uzingatiaji** — una mahitaji ya kisheria au ya shirika kuhusu mahali data ilipo.

Mitandao ya faragha pekee haihitaji usanidi wa kawaida. Usanidi wa msingi na wa kawaida yote yanatumia
mitandao pepe unayomiliki; usanidi wa kawaida huweka pia data ya wakala inayotumika katika rasilimali zako.

> **Pendekezo kutoka Microsoft:** tumia *tofauti* akaunti za Foundry/na miradi kwa usanidi wa kawaida dhidi ya
> usanidi wa msingi. Ufafanuzi wa wakala, faili, mazungumzo na hifadhi za vekta zilizopo **hazihamishwi
> kiotomatiki** unapobadilisha hifadhi. Usifanyie majaribio kwenye mradi wako wa Somo la 4 unaotumika.

---

## 5. Jinsi Capability Hosts zinavyofanya kazi

A **Capability Host** ni rasilimali ndogo unayoisanidi katika **viwango viwili**: akaunti ya **Foundry**
na mradi wa **Foundry**. Huiambia Agent Service mahali pa kuhifadhi na kuchakata data ya wakala:
historia ya mazungumzo, upakiaji wa faili na hifadhi za vekta.

Kanuni mbili ni muhimu zaidi:

1. **Akaunti kabla ya mradi.** Huwezi kuunda capability host ya mradi isipokuwa
   tayari kuna capability host ya kiwango cha akaunti.
2. **Usanidi haurithiwi.** Capability host ya **mradi** ndiyo inayosomwa na Agent Service
   ili kuamua ni hifadhi gani za/mazungumzo/na rasilimali za vekta itakazotumia. Miunganisho ya kiwango cha akaunti
   ni *si* ya kutumiwa kiotomatiki na mradi — capability host ya mradi lazima
   iirejelee waziwazi.

### Miunganisho inayohitajika kwa usanidi wa kawaida

Capability hosts hurejelea **miunganisho** (iliyoundwa katika akaunti au mradi wako wa/Foundry) inayoelekeza kwenye
rasilimali zako za Azure:

| Sifa ya capability host | Huhifadhi | Rasilimali yako ya Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Ufafanuzi wa wakala + historia ya mazungumzo | Azure Cosmos DB |
| `storageConnections` | Upakiaji wa faili / hifadhi ya blob | Azure Storage Account |
| `vectorStoreConnections` | Embedding za vekta za urejeshaji/utafutaji | Azure AI Search |
| `aiServicesConnections` *(hiari)* | Usambazaji wa modeli zako mwenyewe | Azure OpenAI |

Kila muunganisho lazima ujazwe na `authType`, `category`, `target` (huduma **URL ya endpoint**, si
kitambulisho kamili cha rasilimali ya Azure), na `metadata.ResourceId` (kitambulisho kamili cha rasilimali ya Azure) kilichowekwa, la sivyo Agent Service
haitaweza kutambua rasilimali wakati wa utekelezaji.

### Kusanidi capability hosts (kwenye safu ya udhibiti)

Kwa mazingira mapya ya majaribio, tumia ya Microsoft [kiolezo cha Bicep cha usanidi wa kawaida](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Hutoa au kuunganisha huduma za hifadhi, kusanidi miunganisho na ugawaji wa majukumu,
na kuunda capability hosts kwa mpangilio unaohitajika. Soma vigezo vya kiolezo **kabla ya**
kukisambaza: chagua toleo la modeli na uwezo unaotumika katika eneo lako badala ya `gpt-5.1` kukubali modeli chaguomsingi, na ukague rasilimali za telemetry za hiari. Hili linaweza kusababisha gharama
hata kama hakuna mtu anayeiita agent. Tumia
usanidi wa mitandao ya faragha [badala ya kiolezo cha mtandao wa umma inapohitajika.](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
badala ya kiolezo cha mtandao wa umma inapohitajika.

Zifuatazo **Azure Resource Manager** requests zinaonyesha tu capabilities mbili za host
resources; haz **ifanyi** uundaji wa huduma za msingi, ruhusa au miunganisho. Kwanza
unda **akaunti** ya Capability Host na usubiri utoaji ukamilike kwa mafanikio:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Kisha unda **project** ya Capability Host inayorejelea miunganisho yako:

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
> - **Capability Host moja kwa kila scope.** Ya pili katika scope ileile itarejesha `409 Conflict`.
> - **Hakuna masasisho.** Ili kubadilisha usanidi ni lazima **ufute na uunde upya** Capability Host.
> - **Ufutaji huharibu data.** Kufuta Capability Host huondoa ufikiaji wa mawakala kwa faili,
>   mazungumzo na hifadhi za vekta ilizoelekeza.

### Thibitisha kuwa inafanya kazi

Baada ya usanidi, endesha mazungumzo ya majaribio na uthibitishe kuwa:

- Mazungumzo yanaonekana katika **Azure Cosmos DB yako**.
- Faili zilizopakiwa zinaonekana katika **akaunti yako ya Azure Storage**.
- Data ya vekta inaonekana katika **faharasa yako ya Azure AI Search**.

---

## 6. Usimamizi wa kumbukumbu na muktadha

"Usimamizi wa vipindi" (ni kipengele cha Hosted Agent) na "mahali ambapo threads huhifadhiwa" (ni jambo la
Capability Host) huungana ili kumpa wakala wako **kumbukumbu**:

- Mazungumzo ya **Foundry** huhifadhi vipengee vya mazungumzo vilivyopangwa. Vinginevyo, Responses API inaweza
  kuunganisha miito kupitia `previous_response_id`, kama ilivyo katika majaribio ya smoke ya Somo la 4. Hii si
  sawa na kuhifadhi hali yoyote ya mchakato au kukumbuka mazungumzo yote ya awali.
- Katika **usanidi wa msingi**, ya thread/hali ya mazungumzo huhifadhiwa kwenye hifadhi inayosimamiwa na Microsoft.
- Katika **usanidi wa kawaida**, hali hiyohiyo huhifadhiwa kwenye **Azure Cosmos DB yako** kupitia
  `threadStorageConnections` — hivyo kupata historia ya mazungumzo ya kudumu, inayoweza kuulizwa na inayodhibitiwa ndani ya mamlaka yako.

ya Somo la 4 **ChatKit thread** ni rekodi tofauti katika hifadhidata ya SQLite ya backend. Vipengee vyake
vya hivi karibuni huchezwa tena kwenye ombi linalofuata. Capability Host **hai** hamishi hiyo
hifadhidata, trace, trafiki ya MCP au data ya zana za nje hadi Cosmos DB. Zingatia nakala hizo
kando unapobuni sera za muda wa kuhifadhi, ufikiaji na ufutaji.

**Kumbukumbu ya muda mrefu (ya majaribio).** Mazungumzo hukumbuka gumzo moja. Ili kukumbuka taarifa za mtumiaji
katika mazungumzo tofauti, tumia hifadhi ya kumbukumbu ya Foundry, inayofafanuliwa katika
[Somo la 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Orodha hakiki ya utawala na usalama

Tumia orodha hii hakiki unapohamisha wakala mwenyeji kutoka mfano wa majaribio hadi uzalishaji:

- [ ] **Andika aina ya wakala na chaguo la runtime;** usiweke runtimes za majaribio kama vile
      Microsoft Copilot harness **(ya majaribio)** katika Foundry kwenye uzalishaji.
- [ ] **Amua kati ya usanidi wa msingi na wa kawaida** kwa kutumia maswali katika §4 — andika uamuzi huo.
- [ ] **Ukuu wa mamlaka ya data:** ikiwa unahitajika, sanidi Capability Hosts ili historia ya mazungumzo
      (Cosmos DB), faili (Storage)na vekta (AI Search) zibaki katika eneo la/subscription yako.
- [ ] **Mtandao binafsi:** chagua usanidi unaotumika wa BYO virtual network kwa usanidi wa msingi au
      wa kawaida, na kagua vitegemezi vya trafiki inayotoka badala ya kudhani kuwa trafiki yote ya zana hubaki
      ndani ya mtandao wako.
- [ ] **RBAC:** toa ruhusa za kiwango cha chini kabisa. Kuunda Capability Hosts kunahitaji **Contributor** kwenye
      akaunti ya Foundry; kutoa ufikiaji kwa rasilimali zako za Azure kunahitaji **User Access Administrator**
      au **Owner**.
- [ ] **Utawala wa zana za Hosted MCP:** kagua kila seva ya MCP ambayo wakala wako anaweza kuita na uweke
      **hali ya idhini** (tazama §8). Usiwahi kufichua zana ya nje ambayo haijakaguliwa kwa wakala wa uzalishaji.
- [ ] **Uwezo wa kuona kinachoendelea:** thibitisha kuwa ufuatiliaji/wa telemetry umewashwa (Somo la 3) ili uweze kukagua miito ya zana.
- [ ] **Gharama:** Rasilimali za BYO (Cosmos DB, AI Search, Storage) hutozwa kwenye *subscription* yako —
      ziwekee ukubwa unaofaa na uzifuatilie. Usanidi wa msingi hujumuisha hifadhi ndani ya huduma inayosimamiwa.

---

## 8. Zana za Hosted MCP na michakato ya idhini

Developer Onboarding Agent katika Somo la 4 tayari hutumia **zana ya Hosted MCP** —
[seva ya Microsoft Learn MCP](https://learn.microsoft.com/en-us/training/support/mcp) — iliyoongezwa kwa kutumia:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

The **Model Context Protocol (MCP)** ni kiwango wazi kinachomwezesha wakala kugundua na kuita
zana za nje kupitia kiolesura sanifu. **Zana za Hosted MCP** huiwezesha Foundry kuita seva ya MCP kwa
niaba ya wakala. Njia mbili za udhibiti ni muhimu katika uzalishaji:

- **`approval_mode`** — hudhibiti kama/mpigaji simu wa kibinadamu lazima aidhinishe kila ombi la kutumia zana.
  - `never_require` inafaa kwa seva inayoaminika, ya kusoma tu, kama Microsoft Learn.
  - Kwa seva zinazoweza **kuandika** au kufikia mifumo nyeti, hitaji idhini ili mwito
    ukaguliwe kabla ya kutekelezwa. Huu ndio **mchakato wako wa idhini**.
- **Uwekaji wa seva kwenye orodha iliyoruhusiwa** — unganisha tu seva za MCP ambazo umekagua na kuziamini. Ichukulie MCP
  URL kama utegemezi mwingine wowote wa uzalishaji.

> **Zoezi la usanifu:** badilisha sera kwenye karatasi iwe `always_require`. Ungeonyesha wapi
> jina na hoja za zana, kumthibitisha mkaguzi, na kutuma idhini au kukataa kwake
> tena kwa wakala? Adapta ya ChatKit inayotumia maandishi pekee ya Somo la 4 **haitekelezi** mzunguko huo wa kwenda na kurudi;
> kubadilisha alama pekee hakutaunda kiolesura cha uthibitishaji.

---

## Kilichothibitishwa

Kilikaguliwa tarehe 10 Desemba 2026 kwa kutumia `azd` 1.40.2 na `azure.ai.agents` 1.3.1 dhidi ya project ya majaribio ya muda ya
Microsoft Foundry, kwa kutumia wakala wa Somo la 4.

- **Imeendeshwa moja kwa moja:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` na `delete --force`.
- **Endesha moja kwa moja kupitia SDK, si CLI:** kuunda, kuorodhesha na kuonyesha kipindi. Kuchelewa kwa kuingia kwenye
  mashine ya majaribio kulisababisha miito inayolingana ya `azd ai agent sessions create`, `list` na `show` kushindwa mara kwa mara, kwa hiyo
  amri halisi katika [Kuendesha wakala mwenyeji uliowekwa](#operate-a-deployed-hosted-agent) hazijathibitishwa
  kuwa zinafanya kazi moja kwa moja kwa subcommands hizo tatu (ingawa zipo kwenye usaidizi wa CLI).
- **Haikuendeshwa:** usanidi wa kawaida wenye Capability Hosts (sehemu za 3 hadi 5), hifadhi ya BYO, na
  orodha hakiki ya utawala. Chukulia sehemu hizo kama mwongozo wa usanifu, na kagua kila amri kwenye ukurasa wa Learn uliounganishwa
  kabla ya kuiendesha katika mazingira yako.

---

## Mazoezi ya vitendo

1. **ainisha hali.** Kwa kila mojawapo ya hali hizi, amua kati ya *msingi* au *wa kawaida* na utoe sababu:
   (a) onyesho la hackathon, (b) msaidizi wa kuanza kutumia huduma za afya anayeshughulikia PII, (c) roboti ya ndani ya
   maswali yanayoulizwa mara kwa mara, (d) wakala wa benki ambaye lazima ahifadhi data yote ndani ya eneo lake.
2. **Ramani ya hifadhi.** Kwa wakala wa Somo la 4, orodhesha sifa ya capability host itakayohifadhi
   yake (a) historia ya mazungumzo, (b) faili za wafanyakazi zilizopakiwa, (c) embeddings za vekta.
3. **Buni mchakato wa idhini.** Ongeza zana dhahania ya MCP ya "kuunda tiketi ya Jira" kwa wakala.
   Ni nini `approval_mode` ungetumia na kwa nini?
4. **Ulinganisho wa gharama.** Andika sentensi mbili au tatu kuhusu athari za gharama za kuhama kutoka kwenye usanidi wa msingi
   hadi usanidi wa kawaida kwa wakala mwenye trafiki nyingi.
5. **Ainisha hali: prompt agent, prompt agent + Copilot harness, au hosted agent.**
   Chagua kwa (a) maswali yanayoulizwa mara kwa mara yanayotumia zana za utafutaji zinazotumika, (b) jaribio la majaribio pekee linalotafiti
   faili kwa kutumia skills na amri za shell, na (c) mchakato wa uzalishaji wa kuanza kutumia huduma wenye
   middleware maalum, idhini na uhamishaji kwa wataalamu. Eleza nani anasimamia uratibu na kwa nini
   Microsoft Copilot harness **(ya majaribio)** katika Foundry si chaguo la uzalishaji.

---

## Rasilimali

- [Kiolezo cha Bicep cha usanidi wa kawaida na masharti ya awali](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Usanidi wa kawaida wa wakala (utayari wa biashara uliojengewa ndani)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Tumia rasilimali zako mwenyewe](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Sanidi mazingira ya wakala wako (msingi dhidi ya kawaida)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Sanidi mtandao binafsi kwa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ongeza muunganisho kwenye project yako](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Seva ya Microsoft Learn MCP](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Muhtasari wa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Prompt agents katika Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Tumia Microsoft Copilot harness pamoja na prompt agents (ya majaribio)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Tangazo la Microsoft Copilot harness na ustahimilivu wa hosted-agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mawakala wanaoendeshwa na Microsoft Copilot harness katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Linganisha mawakala wa declarative na custom engine kwa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Muunganisho wa Microsoft Agent Framework na Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Ustahimilivu kwa mawakala wenyeji wanaoendesha kazi kwa muda mrefu](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Chaguo za mtandao kwa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent kwenye AKS cluster yako mwenyewe (ya majaribio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — tazama [Somo la 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Harnesses katika Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Pata toleo jipya la Microsoft Copilot harness katika Copilot Studio (ya majaribio)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Usafishaji:** Ikiwa uliweka mazingira maalum ya maabara, kagua rasilimali zake na uondoe resource group ya maabara
ukimaliza. Kufuta wakala pekee hakuzuii kutozwa kwa rasilimali zake za BYO za
utafutaji, hifadhidata, hifadhi au ufuatiliaji. Usifute rasilimali zinazoshirikiwa.

**Iliyotangulia:** [Somo la 4 — Uwekaji wa Wakala](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Linalofuata:** [Somo la 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->