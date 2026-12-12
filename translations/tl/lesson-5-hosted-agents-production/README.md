# Aralin 5: Mga Hosted Agent sa Production — Storage, Memory at Pamamahala

Sa [Aralin 4](../lesson-4-agentdeployment/README.md) ini-deploy mo ang Developer Onboarding
Agent bilang isang **Microsoft Foundry Hosted Agent** at naglagay ka ng frontend na ChatKit sa harap nito. Sinagot ng
araling iyon ang tanong na *"paano ako maglalabas ng agent?"*. Sinasagot ng araling ito ang mga susunod na tanong
sa isang enterprise: **Saan nakaimbak ang data ng agent ko? Sino ang may kontrol dito? Paano ko tutugunan ang mga kinakailangan sa pagsunod,
networking at pamamahala?**

Ang pinakamahalagang ideya sa araling ito ay ang pagkakaiba ng isang **Hosted Agent** at isang
**Capability Host** — dalawang konseptong madaling mapagkamalan, pero lubos na magkaibang
problema ang nilulutas.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag kung ano ang ibinibigay sa iyo ng isang **Hosted Agent** — (execution na pinamamahalaan ng Microsoft) — at kung ano ang **hindi**.
- Piliin kung sino ang mamamahala sa orchestration: isang prompt agent, ang Microsoft Copilot harness **(preview)** sa
  Foundry, o ang code ng iyong hosted-agent.
- Ipaliwanag kung ano ang **Capability Host** at kung kailan mo ito kailangan.
- Pumili sa pagitan ng **pangunahing setup ng agent** (storage na pinamamahalaan ng Microsoft) at **karaniwang setup ng agent**
  (sarili mong mga Azure resource).
- Unawain kung paano pinananatili ang **history ng pag-uusap, mga pag-upload ng file at vector store** at kung paano
  ire-redirect ang mga ito sa sarili mong Azure Cosmos DB, Azure Storage at Azure AI Search.
- Ilapat ang mga kontrol sa pamamahala: soberanya ng data, pribadong networking at **pag-apruba sa mga Hosted MCP tool**.

---

## Mga Kinakailangan

1. Natapos na ang [Aralin 4](../lesson-4-agentdeployment/README.md) — may naka-deploy ka nang hosted agent.
2. Isang **proyekto ng Microsoft Foundry** at isang Azure account na may pahintulot na gumawa ng mga resource
   (Cosmos DB, Storage, Azure AI Search) at magtalaga ng mga role sa subscription/at resource group.
3. **Azure CLI** na naka-authenticate: `az login` (at `az account set --subscription <id>` kung mayroon kang
   mahigit sa isang subscription).
4. Kung susundin mo ang opsyonal na pamamaraan ng provisioning, **Azure CLI na may Bicep** at quota para sa
   piniling modelo, SKU at rehiyon. Hindi kailangang mag-install ng Python package para sa araling ito.

> Pangkonsepto at nakatuon sa control plane ang karamihan ng araling ito. Mababasa mo ito nang buo nang hindi
> nagpo-provision ng kahit ano, at saka gamitin ang mga hands-on na pagsasanay kapag handa ka nang mag-configure ng
> karaniwang setup.

---

## 1. Mga Hosted Agent: ano ang pinamamahalaan ng Foundry para sa iyo

Ang isang **Hosted Agent** ay agent na ang *environment ng execution* ay lubos na pinamamahalaan ng Microsoft
Foundry Agent Service. Kapag nag-deploy ka ng hosted agent (gaya ng ginawa mo sa Aralin 4), ibinibigay ng Foundry ang sumusunod:

- **Compute** — ang runtime na nagpapatakbo sa code at mga tool ng iyong agent.
- **Pag-scale ng compute** — pinamamahalaan ng Foundry ang paglalaan ng sandbox; tinutukoy ng `azure.yaml` mga kahilingan
  sa Aralin 4 ang CPU at memory para sa bawat sandbox.
- **Pagkakakilanlan** — managed identity para sa agent, upang makapag-authenticate ito sa Azure nang walang mga secret.
- **Observability** — tracing at telemetry (tingnan ang seksiyon tungkol sa observability sa Aralin 3).
- **Pamamahala ng session** — pinamamahalaan ng platform ang mga hosted session. Kailangan pa ring tukuyin ng mga tumatawag
  ang pag-uusap, pagdugtungin ang mga tugon o ipadala ang history na kailangan para sa susunod na turn.

> **Mahalagang punto:** Hindi mo **kailangang** mag-configure ng Capability Host para lang *magpatakbo* ng isang Hosted
> Agent. Gumagana agad ang hosted agent sa imprastrakturang pinamamahalaan ng Microsoft.

> **Opsyon sa hosting (preview).** Bilang default, pinapatakbo rin ng Foundry ang compute. Kung kailangang patakbuhin ng
> iyong organisasyon ang mga workload ng agent sa sarili nitong Kubernetes boundary, puwedeng i-host ng Foundry
> ang parehong container agent sa isang **AKS cluster na pag-aari mo**. Dahil dito, ikaw na ang mamamahala sa mga operasyon ng cluster
> at may mga pagkakaiba sa mga feature. Tingnan ang [Aralin 8](../lesson-8-hosted-agents-on-aks/README.md).

### Pagpapatakbo ng naka-deploy na hosted agent

Mula sa **directory ng deployment na in-initialize** sa Aralin 4, tingnan ang bersiyon at ang callable
endpoint nito. `show` ay nag-uulat kung aktibo ang bersiyon; `endpoint show` ay nag-uulat kung paano ito maaabot ng mga client. Wala sa dalawang command ang nagpapadala ng kahilingan sa modelo.
Hindi nagpapadala ng kahilingan sa modelo ang alinman sa dalawang command.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gamitin ang `agent_session_id` ibinalik ng `create` para sa `SESSION_ID` sa ibaba (Bash). Nakahiwalay ang session na ito sa isang VM
sandbox, **hindi** isang transcript. Karaniwang gumagawa nito ang unang invocation para sa iyo;
tahasang gumawa nito kapag kailangan mong maglagay muna ng file bago ang unang kahilingan.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` nagpapakawala ng tumatakbong compute at pinananatili ang mga file ng karaniwang session; `delete` permanenteng
nagtatanggal sa session at mga file nito. Hindi pamalit ang alinman sa mga ito sa pagtanggal ng Responses conversation.
Nagsi-scale ang Foundry **bawat session**, hindi bawat replica: sinisingil ang CPU at RAM na inilaan sa Aralin 4
para sa bawat aktibong sandbox, pati ang oras na walang aktibidad hanggang masuspinde ito. Tingnan ang [availability ng hosted agent sa rehiyon
at pagpepresyo](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
bago pumili ng rehiyon para sa deployment. Hindi kailangan ng mga preview switch para sa pagsasanay na ito.
Para awtomatikong tawagin ang agent ayon sa iskedyul o event, tingnan ang [Aralin 10: mga routine](../lesson-10-routines/README.md) (preview).
Para sa mga evaluation gate ng pull request, smoke test, staged deployment at promotion, tingnan ang
[Aralin 13: CI/at CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent o Copilot harness?

Sa [Aralin 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), pumili ka ng uri ng agent
bago pumili ng mga detalye ng deployment. Ang isang **Hosted Agent** ay tungkol sa *kung saan tumatakbo ang iyong agent*, pero
tinutukoy rin ng pagpili ng uri at runtime **kung sino ang mamamahala sa orchestration**. Ang pagho-host ng Foundry
ay hindi nangangahulugang Foundry ang magtatakda sa control flow ng iyong code.

| Pagpipilian sa Foundry | Sino ang mamamahala sa orchestration? | Ano ang pananatilihin mo | Piliin ito kapag |
|---|---|---|---|
| **Prompt agent** | Pinag-uugnay ng Foundry ang naka-configure na modelo at mga sinusuportahang tool | Isang may bersiyong depinisyon: modelo, mga tagubilin at tool | Sapat ang configuration para sa gawain |
| **Prompt agent na may Microsoft Copilot harness (preview)** | Pinapatakbo ng Microsoft ang pinamamahalaang loop, mga tool, skill, sandbox workspace at built-in na delegation sa subagent | Ang depinisyon ng prompt agent at ang mga nasuri nang tool at skill | Kailangan mo ng maraming hakbang na gawain gamit ang mga tool, skill, file o command nang hindi pinapatakbo ang runtime |
| **Hosted agent** | Ikaw ang may kontrol sa framework at control flow ng application; pinamamahalaan ng Foundry ang hosting | Code, container, mga dependency, middleware at gawi sa recovery | Kailangan mo ng custom na state, branching, pag-apruba ng tao, handoff o orchestration ng maraming agent |

Ang harness ay isang **pagpili ng runtime para sa prompt agent**, hindi ibang uri ng agent. Tinutawag ang mga prompt agent
na mayroon o walang harness sa pamamagitan ng Responses API. Pumili ng hosted agent kung
kailangan mong baguhin ang framework, mga dependency o modelo ng proseso sa halip na i-configure ang
pinamamahalaang loop. Naging karaniwang available noong
**28 Oktubre 2026**; kailangan pa rin ng iyong application ang mga checkpoint at proteksiyon laban sa mga dobleng pagkilos.
Hindi ito pinapagana dahil lamang sa pagpapanatili ng isang pag-uusap.

> **Mahalagang punto:** Ang Microsoft Copilot harness sa Foundry ay **(preview)**. Piliin lamang ito
> sa paggawa ng agent; hindi sinusuportahan ang pagpapalit ng umiiral na agent. Hindi
> sinusuportahan ang sarili mong modelo, at hindi inirerekomenda ng Microsoft ang preview runtime na ito para sa mga production workload.

Paghiwalayin ang pasya tungkol sa data. **Ang mga Capability Host** pa rin ang nagpapasya kung saan nakalagay ang data ng Agent Service na sinusuportahan, anuman ang uri ng agent na pipiliin mo; hindi nila pinipili ang orchestration engine.
Hindi kapalit ng pangmatagalang storage ng output ang conversation workspace ng harness, at hindi switch ang Capability Host para i-redirect ang lahat ng file sa sandbox o data ng panlabas na tool.
Hindi pamalit sa matibay na storage ng output ang conversation workspace ng harness, at ang isang
Capability Host ay hindi switch para i-redirect ang data ng bawat file sa sandbox o panlabas na tool.
Suriin ang storage at hangganan ng pag-apruba ng bawat konektadong serbisyo.

Iniaalok din ng Copilot Studio ang Microsoft Copilot harness kasabay ng karaniwang harness nito.
Ang pag-akda sa natural na wika nito **(preview)**, mga skill, hook, native na Code Interpreter at memory
**(preview)** ay may sarili nitong suporta at pagsingil na nakabatay sa paggamit ng Copilot Credits.
Ang pag-upgrade sa Studio **(preview)** ay gumagawa ng bagong harness agent mula sa karaniwang agent sa halip na
palitan ang umiiral na agent habang nananatili ito sa kasalukuyang puwesto.
Huwag ilapat sa ibang platform ang mga limitasyon o palagay sa pagsingil para sa preview ng Foundry.

---

## 3. Mga Hosted Agent kumpara sa Capability Host

**Magkaibang problema ang nilulutas ng Hosted Agent at Capability Host.**

**Nagbibigay ang mga Hosted Agent** ng environment ng execution na pinamamahalaan ng Microsoft, kabilang ang compute, pag-scale,
pagkakakilanlan, observability at pamamahala ng session. Hindi mo **kailangang** gumamit ng Capability Host para lang magpatakbo
ng Hosted Agent.

**Kailangan lamang ang mga Capability Host** kapag gusto mong gumamit ang Agent Service ng mga **resource na pag-aari ng customer
sa halip** na storage na pinamamahalaan ng Microsoft. Kung ayos sa iyo ang default na
storage na pinamamahalaan ng Microsoft, vector search at pagpapanatili ng pag-uusap, **hindi kailangan ng configuration ng
Capability Host.**

Kung hinihingi ng iyong organisasyon ang **soberanya ng data, mga kontrol sa pagsunod o storage sa sarili mong
Azure Cosmos DB, Azure Storage Account at Azure AI Search**, kung gayon
i-configure mo ang mga Capability Host para ikonekta ang Agent Service sa mga resource na iyon.
Hiwalay na piliin ang networking: sinusuportahan ang pribadong networking sa basic o standard na setup,
alinsunod sa [mga kinakailangan sa networking](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Sa isang pangungusap:

> Ang isang **Hosted Agent** ay tungkol sa *kung saan tumatakbo ang iyong agent*. Samantalang ang isang **Capability Host** ay tungkol sa *kung saan nakalagay ang data ng
> iyong agent*.

| Usapin | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Compute / pag-scale / pagkakakilanlan | ✅ Ibinibigay | — |
| Observability / tracing | ✅ Ibinibigay | — |
| Pamamahala ng session para sa pag-uusap at thread | ✅ Ibinibigay | Pag-redirect *kung saan ito iniimbak* |
| Kung saan iniimbak ang history ng pag-uusap | Pinamamahalaan ng Microsoft bilang default | Iyong Azure Cosmos DB |
| Kung saan iniimbak ang mga na-upload na file | Pinamamahalaan ng Microsoft bilang default | Iyong Azure Storage Account |
| Kung saan iniimbak ang mga vector embedding | Pinamamahalaan ng Microsoft bilang default | Iyong Azure AI Search |
| Kailangan ba para magpatakbo ng agent? | Kung pipiliin mo lamang ang uri na hosted agent | ❌ Hindi — opsyonal |
| Kailangan ba para sa soberanya ng data / Sariling storage? | ❌ Hindi sapat nang mag-isa | ✅ Oo |

---

## 4. Basic kumpara sa Standard na setup ng agent

Inilalarawan ng Foundry ang dalawang configuration ng data bilang **basic** at **standard** na setup ng agent.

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

### Kailan mananatili sa basic na setup (walang Capability Host)

- Pag-develop, prototyping at pagsubok.
- Mga panloob na tool kung saan natutugunan ng storage na pinamamahalaan ng Microsoft ang patakaran mo sa paghawak ng data.
- Gusto mo ng pinakamabilis na paraan para magkaroon ng gumaganang agent na may pinakakaunting imprastraktura.

### Kailan kailangan ang standard na setup (Capability Hosts)

- **Soberanya ng data** — kailangang manatili sa rehiyon ng iyong Azure subscription ang data ng Agent Service na sinusuportahan/.
- **Kontrol sa seguridad** — kailangang gamitin ang sarili mong mga storage account, database at search service.
- **Pagsunod** — may mga kinakailangan sa regulasyon o organisasyon tungkol sa lokasyon ng data.

Hindi nangangailangan ng standard na setup ang pribadong networking lamang. Sinusuportahan ng basic at standard na setup ang
sarili mong virtual network; sa standard na setup, inilalagay rin ang sinusuportahang data ng agent sa sarili mong mga resource.

> **Rekomendasyon mula sa Microsoft:** gumamit ng *magkakahiwalay na* Foundry account/at proyekto para sa standard kumpara sa
> basic na setup. Hindi **inililipat
> ang mga umiiral na depinisyon ng agent, file, pag-uusap at vector store** kapag pinalitan mo ang storage. Huwag mag-eksperimento sa proyektong Aralin 4 na ginagamit mo.

---

## 5. Paano gumagana ang mga Capability Host

Ang isang **Capability Host** ay sub-resource na kino-configure mo sa **dalawang saklaw**: ang Foundry **account**
at ang Foundry **project**. Sinasabi nito sa Agent Service kung saan iimbak at iproseso ang data ng agent:
history ng pag-uusap, mga pag-upload ng file at vector store.

Dalawang tuntunin ang pinakamahalaga:

1. **Account bago ang project.** Hindi ka makakagawa ng capability host para sa project hangga't wala pang
   capability host sa antas ng account.
2. **Walang pagmamana ng configuration.** Ang **project** capability host ang talagang binabasa ng Agent Service
   para pagpasyahan kung aling storage/ng pag-uusap at/vector resource ang gagamitin. Hindi
   awtomatikong ginagamit ng project ang mga *koneksiyon* sa antas ng account — kailangang tahasang tukuyin ng project capability host ang mga ito.
   Mga koneksiyong kailangan ng standard na setup

### Mga koneksiyong kailangan ng standard na setup

Tinutukoy ng mga capability host ang mga **koneksiyong** (ginawa sa iyong Foundry account/o project) na nakaturo sa
iyong mga Azure resource:

| Property ng capability host | Iniimbak | Iyong Azure resource |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Mga depinisyon ng agent + history ng pag-uusap | Azure Cosmos DB |
| `storageConnections` | Mga pag-upload ng file / blob storage | Azure Storage Account |
| `vectorStoreConnections` | Mga vector embedding para sa retrieval/search | Azure AI Search |
| `aiServicesConnections` *(opsyonal)* | Mga sarili mong deployment ng modelo | Azure OpenAI |

Dapat may `authType`, `category`, `target` (URL ng endpoint ng serbisyo **ang bawat koneksiyon,**, hindi ang
resource ID), at dapat may laman ang `metadata.ResourceId` (buong Azure resource ID) kung hindi, hindi
matutukoy ng Agent Service ang resource habang tumatakbo.

### Pag-configure sa mga capability host (control plane)

Para sa bagong kapaligiran ng pagsubok, gamitin ang [karaniwang Bicep template ng Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Nagpo-provision o kumokonekta ito sa mga serbisyo ng storage, nagko-configure ng mga koneksiyon at pagtatalaga ng role,
at gumagawa ng mga capability host sa kinakailangang pagkakasunod-sunod. Basahin ang mga parameter ng template **bago**
mag-deploy: piliin ang sinusuportahang `gpt-5.1` bersiyon at kapasidad ng modelo para sa iyong rehiyon sa halip na
tanggapin ang default na modelo, at suriin ang mga opsyonal na resource ng telemetry. Maaari itong magkaroon ng singil
kahit walang tumawag sa agent. Gamitin ang [setup ng pribadong network](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
sa halip ng template para sa pampublikong network kapag kinakailangan.

Ang sumusunod na **Azure Resource Manager** mga kahilingan ay nagpapakita lamang ng dalawang capability host para sa
mga resource; hindi **nila** nililikha ang mga serbisyong susuporta rito, mga pahintulot o koneksyon. Una,
likhain ang **account** capability host at hintaying matagumpay itong ma-provision:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Pagkatapos, likhain ang **project** capability host na tumutukoy sa iyong mga koneksyon:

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

> **Mga limitasyong dapat tandaan:**
> - **Isang capability host lang sa bawat saklaw.** Ang pangalawa sa parehong saklaw ay magbabalik ng `409 Conflict`.
> - **Walang mga update.** Para baguhin ang configuration, kailangan mong **burahin at likhain muli** ang capability host.
> - **Mapanira ang pagbura.** Kapag binura ang capability host, mawawalan ng access ang mga agent sa mga file,
>   pag-uusap at vector store na tinutukoy nito.

### Tiyaking gumagana ito

Pagkatapos ng configuration, magsagawa ng pansubok na pag-uusap at tiyaking:

- Lumalabas ang mga pag-uusap sa **iyong Azure Cosmos DB**.
- Lumalabas ang mga na-upload na file sa **iyong Azure Storage account**.
- Lumalabas ang vector data sa **iyong Azure AI Search index**.

---

## 6. Pamamahala ng memorya at konteksto

Pamamahala ng session (isang feature ng Hosted Agent) at ang tanong na “saan iniimbak ang mga thread?” (isang Capability Host
ay nagtutulungan upang bigyan ang iyong agent ng) pinagsasama-sama upang bigyan ang iyong agent ng **memorya**:

- Ang isang **pag-uusap** sa Foundry ay naglalaman ng mga item sa chat na nakaayos. Bilang alternatibo, maaaring
  iugnay ang mga tawag sa pamamagitan ng `previous_response_id`, gaya ng sa mga smoke test sa Lesson 4. Hindi ito
  katulad ng pag-iimbak ng arbitraryong estado ng proseso o pag-alala sa lahat ng nakaraang chat.
- Sa **pangunahing setup**, ang estado ng thread//pag-uusap ay nasa imbakan na pinamamahalaan ng Microsoft.
- Sa **karaniwang setup**, iniimbak ang gayunding estado sa **iyong Azure Cosmos DB** sa pamamagitan ng
  `threadStorageConnections` — kaya nagkakaroon ka ng matibay, nahahanapan ng query, at soberanong kasaysayan ng pag-uusap.

Ang **thread ng ChatKit** sa Lesson 4 ay hiwalay na tala sa SQLite database ng backend. Ang mga
kamakailang item nito ay ipinapakitang muli sa susunod na kahilingan. Hindi **nito** inililipat ang
database, mga trace, trapiko ng MCP o data ng panlabas na tool sa Cosmos DB. Isaalang-alang nang hiwalay ang mga kopyang iyon
kapag nagdidisenyo ng mga patakaran sa pagpapanatili, pag-access at pagbura.

**Pangmatagalang memorya (preview).** Isang chat lang ang naaalala ng isang pag-uusap. Para maalala ang mga detalye tungkol sa user
sa magkakahiwalay na pag-uusap, gumamit ng Foundry memory store, na tatalakayin sa
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Talaan ng pagsusuri sa pamamahala at seguridad

Gamitin ang talaang ito kapag inililipat ang hosted agent mula prototype patungong produksyon:

- [ ] **Idokumento ang uri ng agent at piniling runtime;** huwag gumamit sa produksyon ng mga runtime na nasa preview, gaya ng
      Microsoft Copilot harness **(preview)** sa Foundry.
- [ ] **Magpasya sa pagitan ng basic at standard na setup** gamit ang mga tanong sa §4 — at idokumento ang pasya.
- [ ] **Soberanya ng data:** kung kinakailangan, i-configure ang Capability Hosts upang manatili ang kasaysayan ng pag-uusap
      (sa Cosmos DB), ang mga file (sa Storage)at ang mga vector (sa AI Search) sa loob ng iyong subscription/at rehiyon.
- [ ] **Pribadong networking:** pumili ng suportadong BYO configuration ng virtual network para sa basic o
      standard na setup, at suriin ang mga papalabas na dependency sa halip na ipagpalagay na nananatili sa network mo ang lahat ng trapiko ng tool
      .
- [ ] **RBAC:** ibigay ang pinakamababang kinakailangang pahintulot. Kailangan ang **Contributor** upang gumawa ng capability host sa
      Foundry account; kailangan naman ang **User Access Administrator**
      o **Owner**.
- [ ] **Pamamahala sa mga Hosted MCP tool:** suriin ang bawat MCP server na matatawagan ng iyong agent at magtakda ng
      **paraan ng pag-apruba** (tingnan ang §8). Huwag kailanman ilantad sa production agent ang panlabas na tool na hindi nasuri.
- [ ] **Pagmamasid:** tiyaking naka-on ang tracing/at telemetry (sa Lesson 3) upang ma-audit mo ang mga tawag sa tool.
- [ ] **Gastos:** Ang mga BYO resource (na Cosmos DB, AI Search at Storage) ay sinisingil sa *iyong* subscription —
      itakda ang laki ng mga ito at subaybayan. Kasama na sa pinamamahalaang serbisyo ang storage sa basic setup.

---

## 8. Mga Hosted MCP tool at daloy ng pag-apruba

Gumagamit na ang Developer Onboarding Agent sa Lesson 4 ng **Hosted MCP tool** — ang
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) — na idinagdag gamit ang:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Ang **Model Context Protocol (MCP)** ay isang bukas na pamantayan na nagbibigay-daan sa agent na tumuklas at tumawag ng
mga panlabas na tool sa pamamagitan ng iisang interface. **Nagbibigay-daan ang mga Hosted MCP tool sa** Foundry na tumawag sa MCP server sa
ngalan ng agent. Mahalaga sa produksyon ang dalawang paraan ng pamamahala:

- **`approval_mode`** — kinokontrol nito kung kailangang aprubahan ng taong/tumatawag ang bawat paggamit ng tool.
  - `never_require` Maginhawa ito para sa pinagkakatiwalaang read-only server gaya ng Microsoft Learn.
  - Para sa mga server na kayang **magsulat** o umabot sa mga sensitibong sistema, mangailangan ng pag-apruba upang
    masuri ang tawag bago ito isagawa. Ito ang iyong **daloy ng pag-apruba**.
- **Paglilista ng mga pinapayagang server** — kumonekta lamang sa mga MCP server na nasuri at pinagkakatiwalaan mo. Ituring ang MCP
  URL gaya ng iba pang dependency sa produksyon.

> **Ehersisyo sa disenyo:** baguhin sa papel ang patakaran tungo sa `always_require`. Saan mo ipapakita ang
> pangalan at mga argumento ng tool, paano mo patototohanan ang tagasuri, at paano mo ipapadala pabalik sa agent ang pag-apruba o pagtanggi nito
> ? Hindi ipinapatupad ng text-only na ChatKit adapter sa Lesson 4 ang **pagbalik** na iyon;
> hindi makalilikha ng UI ng kumpirmasyon ang pagbabago lang sa flag.

---

## Mga napatunayan

Sinuri noong 10 Disyembre 2026 gamit ang `azd` 1.40.2 at `azure.ai.agents` 1.3.1 sa isang pansamantalang
proyekto ng Microsoft Foundry, gamit ang agent sa Lesson 4.

- **Nasubukan nang live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` at `delete --force`.
- **Nasubukan nang live sa pamamagitan ng SDK, hindi ng CLI:** ang paggawa, paglilista at pagpapakita ng session. Dahil sa tagal ng pag-sign in sa
  pansubok na makina, paminsan-minsang pumalya ang katumbas na mga tawag na `azd ai agent sessions create`, `list` at `show` , kaya
  hindi napatunayan nang live ang mga eksaktong command sa [Pagpapatakbo ng naka-deploy na hosted agent](#operate-a-deployed-hosted-agent) para sa
  tatlong subcommand na iyon (bagama't naroon ang mga ito sa tulong ng CLI).
- **Hindi nasubukan:** ang standard na setup na may Capability Hosts (sa mga seksyon 3 hanggang 5), paggamit ng sarili mong storage, at ang
  talaan ng pagsusuri sa pamamahala. Ituring ang mga seksyong iyon bilang gabay sa disenyo, at tingnan ang bawat command sa naka-link na
  pahina ng Learn bago ito patakbuhin sa iyong kapaligiran.

---

## Mga praktikal na pagsasanay

1. **Uriin ang isang sitwasyon.** Para sa bawat isa sa mga ito, magpasya kung *basic* o *standard* ang setup at ipaliwanag ang dahilan:
   (a) isang demo sa hackathon, (b) isang healthcare onboarding assistant na humahawak ng PII, (c) isang panloob na
   FAQ bot, (d) isang agent ng bangko na kailangang panatilihin sa rehiyon ang lahat ng data.
2. **Imapa ang storage.** Para sa agent sa Lesson 4, ilista kung aling property ng capability host ang mag-iimbak ng
   mga (a) kasaysayan ng chat, (b) na-upload na file ng empleyado, (c) vector embedding nito.
3. **Magdisenyo ng daloy ng pag-apruba.** Magdagdag ng hipotetikal na MCP tool na “gumawa ng Jira ticket” sa agent.
   Ano `approval_mode` ang gagamitin mo at bakit?
4. **Pagpapalit ng gastos.** Sumulat ng dalawa o tatlong pangungusap tungkol sa epekto sa gastos ng paglipat mula basic
   patungong standard na setup para sa agent na maraming trapiko.
5. **Uriin ang isang sitwasyon: prompt agent, prompt agent + Copilot harness, o hosted agent.**
   Pumili para sa (a) isang FAQ na gumagamit ng mga suportadong search tool, (b) isang eksperimentong preview-only na nagsasaliksik ng
   mga file gamit ang skills at shell command, at (c) isang production onboarding workflow na may custom
   middleware, mga pag-apruba at paglilipat sa mga espesyalista. Ipaliwanag kung sino ang namamahala sa orchestration at bakit ang
   Microsoft Copilot harness **(preview)** sa Foundry ay hindi maaaring piliin para sa produksyon.

---

## Mga sanggunian

- [Bicep template ng standard setup at mga paunang kinakailangan](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Mga capability host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Standard na setup ng agent (may nakapaloob na kahandaan para sa enterprise)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Gamitin ang sarili mong mga resource](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [I-set up ang kapaligiran ng iyong agent (basic kumpara sa standard)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [Mag-set up ng pribadong networking para sa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Magdagdag ng koneksyon sa iyong proyekto](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo tungkol sa Microsoft Copilot harness at katatagan ng hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghambingin ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Katatagan para sa mga matagal tumakbong hosted agent](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Mga opsyon sa networking para sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent sa sarili mong AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — tingnan ang [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Mga harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Mag-upgrade sa Microsoft Copilot harness sa Copilot Studio (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Paglilinis:** Kung naglaan ka ng nakatalagang lab, suriin ang mga resource nito at alisin ang resource group ng lab
kapag tapos ka na. Hindi mapatitigil ng pagbura sa agent lamang ang pagsingil para sa mga BYO
search, database, storage o monitoring resource nito. Huwag burahin ang mga pinagsasaluhang resource.

**Nakaraan:** [Lesson 4 — Pag-deploy ng Agent](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Susunod:** [Lesson 6 — Mga Tool ng Microsoft](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->