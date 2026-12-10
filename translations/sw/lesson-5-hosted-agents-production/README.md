# Somo la 5: Ajenti Zilizopangishwa kwa Uzalishaji — Hifadhi, Kumbukumbu na Utawala

Katika [Somo la 4](../lesson-4-agentdeployment/README.md) ulipeleka Developer Onboarding
Agent kama **Microsoft Foundry Hosted Agent** na kuweka kiolesura cha ChatKit mbele yake. Somo
hilo lilijibu swali *"ninawezaje kupeleka ajenti?"*. Somo hili linajibu maswali yanayofuata
katika biashara: **Data ya ajenti yangu imehifadhiwa wapi? Nani anayeidhibiti? Ninawezaje kutimiza mahitaji ya uzingatiaji,
mitandao na utawala?**

Wazo muhimu zaidi katika somo hili ni tofauti kati ya **Hosted Agent** na
**Capability Host** — dhana mbili ambazo ni rahisi kuzichanganya lakini zinatatua
matatizo tofauti kabisa.

## Malengo ya Kujifunza

Mwishoni mwa somo hili utaweza:

- Kueleza kile ambacho **Hosted Agent** inakupa (utekelezaji unaosimamiwa na Microsoft) na kile ambacho **haikupi**.
- Kueleza **Capability Host** ni nini na hasa unapoihitaji.
- Kuchagua kati ya **usanidi wa msingi wa ajenti** (hifadhi inayosimamiwa na Microsoft) na **usanidi wa kawaida wa ajenti**
  (kutumia rasilimali zako za Azure).
- Kuelewa jinsi **historia ya mazungumzo, faili zilizopakiwa na hifadhi za vekta** zinavyohifadhiwa kwa kudumu, na jinsi
  ya kuelekeza hifadhi hizo kwenye Azure Cosmos DB, Azure Storage na Azure AI Search zako.
- Kutumia vidhibiti vya utawala: mamlaka ya data, mitandao ya kibinafsi na **uidhinishaji wa zana za Hosted MCP**.

---

## Mahitaji ya Awali

1. Umekamilisha [Somo la 4](../lesson-4-agentdeployment/README.md) — una ajenti iliyopangishwa na kupelekwa.
2. Mradi wa **Microsoft Foundry** na akaunti ya Azure yenye ruhusa ya kuunda rasilimali
   (Cosmos DB, Storage, Azure AI Search) na kugawa majukumu katika usajili/kikundi cha rasilimali.
3. **Azure CLI** iliyothibitishwa: `az login` (na `az account set --subscription <id>` ikiwa una
   zaidi ya usajili mmoja).
4. **Azure Developer CLI** (`azd`) imesakinishwa — hutumika katika mchakato wa kutayarisha usanidi wa kawaida.
5. **Python 3.12+** pamoja na vitegemezi vya kozi vilivyosakinishwa (`pip install -r ../requirements.txt`).
6. Modeli ya sasa iliyotumwa na ambayo haijaondolewa (kwa mfano `gpt-5.1`). Epuka GPT-4o zilizoondolewa / GPT-4.1.

> Somo hili linahusu zaidi dhana na control plane. Unaweza kulisoma lote bila
> kutayarisha rasilimali zozote, kisha utumie mazoezi ya vitendo ukiwa tayari kusanidi
> usanidi wa kawaida.

---

## 1. Hosted Agents: kile Foundry inachokusimamia

Aina ya **Hosted Agent** ni ajenti ambayo *mazingira yake ya utekelezaji* yanasimamiwa kikamilifu na Microsoft
Foundry Agent Service. Unapopeleka ajenti iliyopangishwa (kama ulivyofanya katika Somo la 4), Foundry hutoa:

- **Kompyuta** — mazingira ya utekelezaji yanayoendesha msimbo na zana za ajenti yako.
- **Upanuzi** — nakala huongezeka au kupungua kulingana na mzigo (angalia `agent.yaml` `scale` katika Somo la 4).
- **Utambulisho** — utambulisho unaosimamiwa kwa ajenti, ili ijithibitishe kwa Azure bila siri.
- **Ufuatiliaji** — ufuatiliaji wa utekelezaji na telemetria (angalia sehemu ya ufuatiliaji katika Somo la 3).
- **Usimamizi wa vipindi** — nyuzi/mazungumzo, ili mazungumzo ya zamu nyingi “yakumbuke” zamu zilizopita.

> **Hoja kuu:** Huna **haja** ya kusanidi Capability Host ili tu *kuendesha* Hosted
> Agent. Ajenti iliyopangishwa hufanya kazi mara moja kwenye miundombinu inayosimamiwa na Microsoft.

---

## 2. Hosted Agents dhidi ya Capability Hosts

**Hosted Agents na Capability Hosts zinatatua matatizo tofauti.**

**Hosted Agents** hutoa mazingira ya utekelezaji yanayosimamiwa na Microsoft, ikijumuisha kompyuta, upanuzi,
utambulisho, ufuatiliaji na usimamizi wa vipindi. Huna **haja** ya Capability Hosts ili tu kuendesha
Hosted Agent.

**Capability Hosts** zinahitajika tu unapotaka Agent Service itumie **zinazomilikiwa
na mteja** badala ya hifadhi inayosimamiwa na Microsoft. Ikiwa umeridhika na hifadhi chaguomsingi
inayosimamiwa na Microsoft, utafutaji wa vekta na uhifadhi wa kudumu wa mazungumzo, **hakuna usanidi wa Capability Host
unaohitajika.**

Ikiwa shirika lako linahitaji **mamlaka ya data, mitandao ya kibinafsi, vidhibiti vya uzingatiaji au
hifadhi katika rasilimali zako za Azure Cosmos DB, Azure Storage Account na Azure AI Search**, basi
utasanidi Capability Hosts ili kuunganisha Agent Service na rasilimali hizo.

Kwa sentensi moja:

> Aina ya **Hosted Agent** inahusu *mahali ajenti yako inapoendeshwa*. Aina ya **Capability Host** inahusu *mahali data ya
> ajenti yako inapohifadhiwa*.

| Suala | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Kompyuta / upanuzi / utambulisho | ✅ Hutolewa | — |
| Ufuatiliaji / ufuatiliaji wa utekelezaji | ✅ Hutolewa | — |
| Usimamizi wa vipindi vya mazungumzo na nyuzi | ✅ Hutolewa | Huelekeza upya *mahali vinapohifadhiwa* |
| Mahali historia ya mazungumzo inapohifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure Cosmos DB yako |
| Mahali faili zilizopakiwa zinapohifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure Storage Account yako |
| Mahali vipachiko vya vekta vinapohifadhiwa | Husimamiwa na Microsoft kwa chaguomsingi | Azure AI Search yako |
| Inahitajika kuendesha ajenti? | ✅ Ndiyo (ndiyo *yenyewe* mwenyeji wa ajenti) | ❌ Hapana — si lazima |
| Inahitajika kwa mamlaka ya data / hifadhi yako mwenyewe? | ❌ Haitoshi peke yake | ✅ Ndiyo |

---

## 3. Usanidi wa msingi dhidi ya usanidi wa kawaida wa ajenti

Foundry inaelezea usanidi mbili za data kama usanidi wa **msingi** na wa **kawaida** wa ajenti.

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

### Wakati wa kubaki na usanidi wa msingi (bila Capability Host)

- Maendeleo, utengenezaji wa mifano na majaribio.
- Zana za ndani ambazo hifadhi inayosimamiwa na Microsoft inakidhi sera yake ya kushughulikia data.
- Unataka njia ya haraka zaidi ya kupata ajenti inayofanya kazi kwa miundombinu michache iwezekanavyo.

### Wakati unapohitaji usanidi wa kawaida (Capability Hosts)

- **Mamlaka ya data** — data yote ya ajenti lazima ibaki katika usajili wako wa Azure/eneo lako.
- **Udhibiti wa usalama** — lazima utumie akaunti zako za hifadhi, hifadhidata na huduma za utafutaji.
- **Uzingatiaji** — una mahitaji ya kisheria au ya shirika kuhusu mahali data inapohifadhiwa.
- **Mitandao ya kibinafsi** — trafiki lazima ibaki ndani ya mtandao wako pepe (tumia mtandao wako pepe).

> **Pendekezo kutoka Microsoft:** tumia *tofauti* akaunti za Foundry/miradi kwa usanidi wa kawaida dhidi ya
> usanidi wa msingi. Epuka kuchanganya aina za usanidi ndani ya akaunti moja ya Foundry.

---

## 4. Jinsi Capability Hosts zinavyofanya kazi

Aina ya **Capability Host** ni rasilimali ndogo unayosanidi katika **wigo mbili**: yaani **akaunti**
ya Foundry na **mradi**. wa Foundry. Huiambia Agent Service mahali pa kuhifadhi na kuchakata data ya ajenti:
historia ya mazungumzo, faili zilizopakiwa na hifadhi za vekta.

Sheria mbili ndizo muhimu zaidi:

1. **Akaunti kabla ya mradi.** Huwezi kuunda capability host ya mradi isipokuwa
   capability host ya kiwango cha akaunti tayari ipo.
2. **Hakuna urithi wa usanidi.** Capability host ya **mradi** ndiyo ambayo Agent Service
   huisoma hasa ili kuamua rasilimali za hifadhi/mazungumzo/vekta zitakazotumika. Miunganisho ya kiwango cha akaunti
   haitumiki *moja kwa moja* katika mradi — capability host ya mradi lazima
   iirejelee waziwazi.

### Miunganisho inayohitajika na usanidi wa kawaida

Capability hosts hurejelea **miunganisho** (iliyoundwa katika akaunti yako ya Foundry/mradi wako) inayoelekeza kwenye
rasilimali zako za Azure:

| Sifa ya capability host | Huhifadhi | Rasilimali yako ya Azure |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Ufafanuzi wa ajenti + historia ya mazungumzo | Azure Cosmos DB |
| `storageConnections` | Faili zilizopakiwa / hifadhi ya blob | Azure Storage Account |
| `vectorStoreConnections` | Vipachiko vya vekta kwa urejeshaji/utafutaji | Azure AI Search |
| `aiServicesConnections` *(si lazima)* | Modeli zako zilizotumwa | Azure OpenAI |

Kila muunganisho lazima uwe na `authType`, `category`, `target` (ya huduma **URL ya endpoint**, si
kitambulisho cha rasilimali), na `metadata.ResourceId` (kitambulisho kamili cha rasilimali ya Azure) zikiwa zimewekwa, vinginevyo Agent Service
haiwezi kutambua rasilimali wakati wa utekelezaji.

### Kusanidi capability hosts (control plane)

Capability hosts kwa sasa zinasimamiwa kupitia **Azure Resource Manager REST API** (bado hakuna
SDK ya usimamizi wa capability host). Kwanza unda capability host ya **akaunti** kama ifuatavyo:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Kisha unda capability host ya **mradi** inayorejelea miunganisho yako:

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

> **Vikwazo vya kukumbuka:**
> - **Capability host moja kwa kila wigo.** Ya pili katika wigo huo huo hurudisha `409 Conflict`.
> - **Hakuna masasisho.** Ili kubadilisha usanidi lazima **ufute na uunde upya** capability host.
> - **Ufutaji una athari za uharibifu.** Kufuta capability host huondoa ufikiaji wa ajenti kwa faili,
>   mazungumzo na hifadhi za vekta ambazo ilikuwa ikizielekeza.

### Thibitisha kuwa inafanya kazi

Baada ya usanidi, endesha mazungumzo ya majaribio na uthibitishe kuwa:

- Mazungumzo yanaonekana katika **Azure Cosmos DB yako**.
- Faili zilizopakiwa zinaonekana katika **akaunti yako ya Azure Storage**.
- Data ya vekta inaonekana katika **faharasa yako ya Azure AI Search**.

---

## 5. Usimamizi wa kumbukumbu na muktadha

“Usimamizi wa vipindi” (kipengele cha Hosted Agent) na “mahali nyuzi zinapohifadhiwa” (suala la Capability Host
linalohusika) huungana kuipa ajenti yako **kumbukumbu**:

- Aina ya **thread** (mazungumzo) huhifadhi zamu za gumzo kwa mpangilio. Responses API huunganisha miito
  kupitia `previous_response_id` (uliona hili katika majaribio ya awali ya Somo la 4).
- Katika **usanidi wa msingi**, hali ya thread/mazungumzo huhifadhiwa katika hifadhi inayosimamiwa na Microsoft.
- Katika **usanidi wa kawaida**, hali hiyo hiyo huhifadhiwa kwa kudumu katika **Azure Cosmos DB yako** kupitia
  `threadStorageConnections` — na kukupa historia ya mazungumzo ya kudumu, inayoweza kuulizwa na iliyo chini ya mamlaka yako.

Hii ndiyo tofauti kati ya ajenti “inayokumbuka ndani ya kipindi” na mfumo wa biashara
ambamo kila mazungumzo yanahifadhiwa ndani ya mipaka yako ya uzingatiaji.

---

## 6. Orodha ya ukaguzi wa utawala na usalama

Tumia orodha hii unapohamisha ajenti iliyopangishwa kutoka mfano hadi uzalishaji:

- [ ] **Amua kati ya usanidi wa msingi na wa kawaida** kwa kutumia maswali katika §3 — andika uamuzi huo.
- [ ] **Mamlaka ya data:** ikihitajika, sanidi Capability Hosts ili historia ya mazungumzo
      (Cosmos DB), faili (Storage), na vekta (AI Search) zibaki katika usajili wako/eneo lako.
- [ ] **Mitandao ya kibinafsi:** kwa usanidi wa kawaida, zuia trafiki kwa kutumia Bring Your Own Virtual
      Network ili data isiweze kuondoka kwenye mtandao wako (husaidia kuzuia uhamishaji wa data bila idhini).
- [ ] **RBAC:** toa ruhusa chache zaidi zinazohitajika. Kuunda capability hosts kunahitaji **Contributor** kwenye
      akaunti ya Foundry; kugawa ufikiaji wa rasilimali zako za Azure kunahitaji **User Access Administrator**
      au **Owner**.
- [ ] **Utawala wa zana za Hosted MCP:** kagua kila seva ya MCP ambayo ajenti yako inaweza kuita na uweke
      **hali ya uidhinishaji** (angalia §7). Kamwe usiweke zana ya nje ambayo haijakaguliwa kwa ajenti ya uzalishaji.
- [ ] **Ufuatiliaji:** thibitisha kuwa ufuatiliaji wa utekelezaji/telemetria umewashwa (Somo la 3) ili uweze kukagua miito ya zana.
- [ ] **Gharama:** rasilimali zako mwenyewe (Cosmos DB, AI Search, Storage) hutozwa kwenye *usajili wako* —
      zipangie ukubwa na uzifuatilie. Usanidi wa msingi hujumuisha hifadhi katika huduma inayosimamiwa.

---

## 7. Zana za Hosted MCP na michakato ya uidhinishaji

Developer Onboarding Agent katika Somo la 4 tayari inatumia **zana ya Hosted MCP** —
[seva ya Microsoft Learn MCP](https://learn.microsoft.com/api/mcp) — iliyoongezwa kwa:

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Itifaki ya **Model Context Protocol (MCP)** ni kiwango wazi kinachoruhusu ajenti kugundua na kuita
zana za nje kupitia kiolesura kimoja. **Zana za Hosted MCP** huruhusu Foundry kuita seva ya MCP kwa
niaba ya ajenti. Vidhibiti viwili vya utawala ni muhimu katika uzalishaji:

- **`approval_mode`** — hudhibiti kama binadamu/mpigaji simu lazima aidhinishe kila mwito wa zana.
  - `never_require` inafaa kwa seva inayoaminika ya kusoma pekee kama Microsoft Learn.
  - Kwa seva zinazoweza **kuandika** au kufikia mifumo nyeti, hitaji idhini ili mwito
    ukaguliwe kabla ya kutekelezwa. Huu ndio **mchakato wako wa uidhinishaji**.
- **Orodha ya seva zinazoruhusiwa** — unganisha tu seva za MCP ambazo umekagua na kuziamini. Ichukulie URL ya MCP
  kama kitegemezi kingine chochote cha uzalishaji.

> **Jaribu:** badilisha ya ajenti ya Somo la 4 `approval_mode` ili ihitaji idhini, ipeleke upya, na
> uone jinsi miito ya zana sasa inavyosubiri uthibitisho kabla ya kuendeshwa.

---

## Mazoezi ya vitendo

1. **Ainisha hali.** Kwa kila moja kati ya hizi, amua *msingi* au *kawaida* na utoe sababu:
   (a) onyesho la hackathon, (b) msaidizi wa kuwaingiza watu wapya kwenye huduma ya afya anayeshughulikia PII, (c) roboti ya
   FAQ ya ndani, (d) ajenti ya benki ambayo lazima ihifadhi data yote ndani ya eneo.
2. **Panga hifadhi.** Kwa ajenti ya Somo la 4, orodhesha sifa ya capability host ambayo ingehifadhi
   yake (a) historia ya gumzo, (b) faili za wafanyakazi zilizopakiwa, (c) vipachiko vya vekta.
3. **Buni mchakato wa uidhinishaji.** Ongeza zana ya kubuniwa ya MCP ya “kuunda tiketi ya Jira” kwa ajenti.
   Ni `approval_mode` gani ungetumia na kwa nini?
4. **Ulinganifu wa gharama.** Andika sentensi mbili au tatu kuhusu athari za gharama za kuhama kutoka usanidi wa msingi
   hadi wa kawaida kwa ajenti yenye trafiki kubwa.

---

## Rasilimali

- [Capability hosts — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Usanidi wa kawaida wa ajenti (utayari wa biashara uliojengewa ndani)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Tumia rasilimali zako mwenyewe](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [Sanidi mazingira ya wakala wako (msingi dhidi ya kawaida)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Sanidi mtandao wa faragha kwa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Ongeza muunganisho kwenye mradi wako](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Seva ya MCP ya Microsoft Learn](https://learn.microsoft.com/training/support/mcp)
- [Itifaki ya Muktadha wa Muundo](https://modelcontextprotocol.io/)

---

**Iliyotangulia:** [Somo la 4 — Usambazaji wa Wakala](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Linalofuata:** [Somo la 6 — Zana za Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->