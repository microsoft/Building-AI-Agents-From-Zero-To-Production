# Aralin 5: Mga Hosted Agent sa Production — Storage, Memory at Pamamahala

Sa [Aralin 4](../lesson-4-agentdeployment/README.md) na-deploy mo ang Developer Onboarding
Agent bilang **Microsoft Foundry Hosted Agent** at naglagay ka ng ChatKit frontend sa harap nito. Sinagot ng
araling iyon ang tanong na *"paano ako maglalabas ng agent?"*. Sinasagot ng araling ito ang mga susunod na tanong
sa isang enterprise: **Saan nakaimbak ang data ng agent ko? Sino ang kumokontrol dito? Paano ko matutugunan ang mga kinakailangan sa pagsunod,
networking at pamamahala?**

Ang pinakamahalagang ideya sa araling ito ay ang pagkakaiba ng **Hosted Agent** at
**Capability Host** — dalawang konseptong madaling mapagkamalan pero lubhang magkaibang problema ang nilulutas
.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Ipaliwanag kung ano ang ibinibigay sa iyo ng **Hosted Agent** na may (execution na pinamamahalaan ng Microsoft) at kung ano ang **hindi**.
- Piliin kung sino ang may-ari ng orchestration: isang prompt agent, ang preview ng Microsoft Copilot harness **(na nasa preview)** sa
  Foundry, o ang code ng hosted agent mo.
- Ipaliwanag kung ano ang **Capability Host** at kung kailan mo talaga ito kailangan.
- Pumili sa pagitan ng **pangunahing setup ng agent** (storage na pinamamahalaan ng Microsoft) at **karaniwang setup ng agent**
  (sarili mong mga Azure resource).
- Unawain kung paano sine-save ang **history ng pag-uusap, mga pag-upload ng file at vector store** at kung paano
  ire-redirect ang mga ito sa sarili mong Azure Cosmos DB, Azure Storage at Azure AI Search.
- Ilapat ang mga kontrol sa pamamahala: soberanya ng data, pribadong networking at **pag-apruba sa mga Hosted MCP tool**.

---

## Mga Kinakailangan Bago Magsimula

1. Nakumpleto na ang [Aralin 4](../lesson-4-agentdeployment/README.md) — mayroon ka nang naka-deploy na hosted agent.
2. Isang **proyekto sa Microsoft Foundry** at Azure account na may pahintulot na gumawa ng mga resource
   (Cosmos DB, Storage, Azure AI Search) at magtalaga ng mga role sa subscription/at resource group.
3. **Azure CLI** na-authenticate: `az login` (at `az account set --subscription <id>` kung mayroon kang
   mahigit sa isang subscription).
4. Kung susundin mo ang opsyonal na proseso ng pag-provision, **Azure CLI gamit ang Bicep** at quota para sa
   napiling modelo, SKU at rehiyon. Hindi kailangang mag-install ng Python package para sa araling ito.

> Pangunahing konseptuwal at nakatuon sa control plane ang araling ito. Mababasa mo ito nang buo nang hindi
> nagpo-provision ng anuman, at saka gamitin ang mga hands-on na ehersisyo kapag handa ka nang mag-configure ng
> karaniwang setup.

---

## 1. Mga Hosted Agent: ano ang pinamamahalaan ng Foundry para sa iyo

Ang **Hosted Agent** ay isang agent na ang *kapaligiran ng pag-execute* ay ganap na pinamamahalaan ng Microsoft
Foundry Agent Service. Kapag nag-deploy ka ng hosted agent (gaya ng ginawa mo sa Aralin 4), ibinibigay ng Foundry ang:

- **Compute** — ang runtime na nagpapatakbo sa code at mga tool ng agent mo.
- **Pag-size ng compute** — pinamamahalaan ng Foundry ang paglalaan ng sandbox; ang `azure.yaml` mga request
  ng Aralin 4 para sa CPU at memory ng bawat sandbox.
- **Pagkakakilanlan** — managed identity para sa agent, kaya nag-a-authenticate ito sa Azure nang walang mga secret.
- **Observability** — tracing at telemetry (tingnan ang seksyon tungkol sa observability sa Aralin 3).
- **Pamamahala ng session** — pinamamahalaan ng platform ang mga hosted session. Kailangan pa ring tukuyin ng mga tumatawag
  ang pag-uusap, dugtungan ang mga tugon o ipadala ang history na kailangan para sa susunod na turn.

> **Mahalagang punto:** Hindi **mo** kailangang mag-configure ng Capability Host para lang *magpatakbo* ng isang Hosted
> Agent. Gumagana kaagad ang hosted agent sa imprastraktura na pinamamahalaan ng Microsoft.

> **Opsyon sa hosting (na nasa preview).** Bilang default, pinapatakbo rin ng Foundry ang compute. Kung kailangang patakbuhin ng
> organisasyon mo ang mga workload ng agent sa loob ng sarili nitong Kubernetes boundary, puwedeng i-host ng Foundry
> ang parehong container agent sa isang **AKS cluster na pagmamay-ari mo**. Ikaw na ang mamamahala sa cluster
> at may mga pagkakaiba sa mga feature. Tingnan ang [Aralin 8](../lesson-8-hosted-agents-on-aks/README.md).

### Pagpapatakbo ng na-deploy na hosted agent

Mula sa **directory ng deployment na na-initialize** sa Aralin 4, siyasatin ang bersyon at ang matatawag nitong
endpoint. `show` ipinapakita kung aktibo ang bersyon; `endpoint show` ipinapakita kung paano ito maaabot ng mga
client. Walang model request na ipinapadala ng alinman sa mga command.

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

Gamitin ang `agent_session_id` ibinalik ng `create` para sa `SESSION_ID` nasa ibaba (Bash). Isa itong
sandbox na hiwalay sa VM, **hindi** transcript. Karaniwang gumagawa nito ang unang invocation para sa iyo;
hayagang gumawa nito kapag kailangan mong maghanda ng file bago ang unang request.

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` naglalabas ng tumatakbong compute at pinananatili ang mga file ng karaniwang session; `delete` permanenteng
nag-aalis sa session at mga file nito. Hindi kapalit ng pagtanggal ng Responses conversation ang alinman sa mga ito.
Nag-i-scale ang Foundry **bawat session**, hindi bawat replica: sinisingil ang CPU at RAM na inilaan sa Aralin 4
para sa bawat aktibong sandbox, pati ang oras na walang ginagawa hanggang masuspinde ito. Suriin ang [availability ng hosted agent ayon sa rehiyon
at pagpepresyo](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
bago pumili ng rehiyon para sa deployment. Hindi kailangan ng mga preview switch para sa ehersisyong ito.
Para awtomatikong tawagin ang agent batay sa iskedyul o event, tingnan ang [Aralin 10: mga routine](../lesson-10-routines/README.md) (na nasa preview).
Para sa mga gate sa pagsusuri ng pull request, smoke test, staged deployment at promotion, tingnan ang
[Aralin 13: CI/at CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

---

## 2. Hosted agent, prompt agent o Copilot harness?

Sa [Aralin 1](../lesson-1-agent-design/README.md#choosing-an-agent-type), pumili ka ng uri ng agent
bago pumili ng mga detalye ng deployment. Tungkol ang **Hosted Agent** sa *kung saan tumatakbo ang agent mo*, pero
tinutukoy rin ng pagpili ng uri at runtime **kung sino ang may-ari ng orchestration**. Ang pagho-host ng Foundry
ay hindi nangangahulugang Foundry ang tumutukoy sa control flow ng code mo.

| Pagpili sa Foundry | Sino ang may-ari ng orchestration? | Ano ang pinananatili mo | Piliin ito kapag |
|---|---|---|---|
| **Prompt agent** | Ino-orchestrate ng Foundry ang naka-configure na modelo at mga suportadong tool | Isang may-bersyong depinisyon: modelo, mga tagubilin at tool | Sapat na ang configuration para sa gawain |
| **Prompt agent na may Microsoft Copilot harness (na nasa preview)** | Pinapatakbo ng Microsoft ang pinamamahalaang loop, mga tool, skill, sandbox workspace at built-in na delegasyon sa subagent | Ang depinisyon ng prompt agent at ang mga nasuring tool at skill | Kailangan mo ng maraming hakbang na gawain gamit ang tool, skill, file o command nang hindi pinamamahalaan ang runtime |
| **Hosted agent** | Ikaw ang may-ari ng framework at control flow ng application; pinamamahalaan ng Foundry ang hosting | Code, container, dependency, middleware at gawi sa pag-recover | Kailangan mo ng custom na state, branching, pag-apruba ng tao, handoff o orchestration ng maraming agent |

Ang harness ay isang **pagpili ng runtime para sa prompt agent**, hindi ibang uri ng agent. Tinutawag ang mga prompt agent
na mayroon man o walang harness sa pamamagitan ng Responses API. Pumili ng hosted agent kung
kailangan mong baguhin ang framework, dependency o modelo ng proseso sa halip na i-configure ang
pinamamahalaang loop. Naging karaniwang available ang long-running resilience para sa mga hosted agent noong
**28 Oktubre 2026**; kailangan pa rin ng application mo ang mga checkpoint at proteksyon laban sa pag-uulit ng aksyon.
Hindi ito pinapagana sa simpleng pagpapanatili ng conversation.

> **Mahalagang punto:** Nasa **(preview)**. ang Microsoft Copilot harness sa Foundry. Piliin lamang ito sa
> paglikha ng agent; hindi sinusuportahan ang pagpapalit nito sa kasalukuyang agent. Hindi
> sinusuportahan ang sarili mong modelo, at hindi inirerekomenda ng Microsoft ang preview runtime na ito para sa mga production workload.

Paghiwalayin ang desisyon tungkol sa data. **Ang mga Capability Host** pa rin ang nagpapasya kung saan naninirahan ang data ng Agent Service na sinusuportahan,
anuman ang uri ng agent na pipiliin mo; hindi nila pinipili ang orchestration engine.
Hindi kapalit ng matibay na storage ng output ang conversation workspace ng harness, at hindi
switch ang Capability Host para i-redirect ang bawat sandbox file o data ng panlabas na tool.
Suriin ang storage at hangganan ng pag-apruba ng bawat nakakonektang serbisyo.

Iniaalok din ng Copilot Studio ang Microsoft Copilot harness kasabay ng karaniwang harness nito.
Ang paggawa gamit ang natural na wika nito **(na nasa preview)**, na mga skill, hook, katutubong Code Interpreter at memory
**(na nasa preview)** ay may sarili nilang suporta at pagsingil sa Copilot Credits batay sa paggamit.
Gumagawa ang upgrade **(na nasa preview)** ng Studio ng bagong harness agent mula sa karaniwang agent sa halip na
palitan ang kasalukuyang agent habang nananatili ito.
Huwag ilapat sa ibang platform ang mga limitasyon o palagay sa pagsingil ng preview ng Foundry.

---

## 3. Mga Hosted Agent kumpara sa mga Capability Host

**Magkaibang problema ang nilulutas ng mga Hosted Agent at Capability Host.**

**Nagbibigay ang mga Hosted Agent** ng kapaligirang pinapatakbo ng Microsoft, kasama ang compute, scaling,
identity, observability at pamamahala ng session. Hindi **mo** kailangan ng mga Capability Host para lang magpatakbo
ng Hosted Agent.

**Kailangan lang ang mga Capability Host** kapag gusto mong gumamit ang Agent Service ng **pag-aari ng customer
na mga resource** sa halip na storage na pinamamahalaan ng Microsoft. Kung ayos sa iyo ang default na
storage na pinamamahalaan ng Microsoft, vector search at pagpapanatili ng conversation, **hindi kailangan ng configuration ng
Capability Host.**

Kung kinakailangan ng organisasyon mo ang **soberanya ng data, mga kontrol sa pagsunod o pag-iimbak sa sarili mong
mga resource ng Azure Cosmos DB, Azure Storage Account at Azure AI Search**, kung gayon
i-configure mo ang mga Capability Host para ikonekta ang Agent Service sa mga resource na iyon.
Hiwalay na piliin ang networking: sinusuportahan ang pribadong networking sa basic o standard setup,
alinsunod sa [mga kinakailangan sa networking](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

Sa isang pangungusap:

> Tungkol ang **Hosted Agent** sa *kung saan tumatakbo ang agent mo*. Tungkol ang **Capability Host** sa *kung saan naninirahan ang data
> ng agent mo*.

| Usapin | Hosted Agent | Capability Host |
|---------|--------------|-----------------|
| Compute / scaling / identity | ✅ Ibinibigay | — |
| Observability / tracing | ✅ Ibinibigay | — |
| Pamamahala ng session ng conversation at thread | ✅ Ibinibigay | Mga pag-redirect *kung saan ito iniimbak* |
| Kung saan nakaimbak ang history ng conversation | Pinamamahalaan ng Microsoft bilang default | Azure Cosmos DB mo |
| Kung saan nakaimbak ang mga na-upload na file | Pinamamahalaan ng Microsoft bilang default | Azure Storage Account mo |
| Kung saan nakaimbak ang mga vector embedding | Pinamamahalaan ng Microsoft bilang default | Azure AI Search mo |
| Kailangan ba para magpatakbo ng agent? | Kung pipiliin mo lang ang uri ng hosted agent | ❌ Hindi — opsyonal |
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

### Kailan mananatili sa basic setup (walang Capability Host)

- Pag-develop, paggawa ng prototype at pagsubok.
- Mga panloob na tool kung saan natutugunan ng storage na pinamamahalaan ng Microsoft ang patakaran mo sa pangangasiwa ng data.
- Gusto mo ng pinakamabilis na paraan para magkaroon ng gumaganang agent at kaunting imprastraktura lang.

### Kailan mo kailangan ang standard setup (Mga Capability Host)

- **Soberanya ng data** — kailangang manatili sa rehiyon ng Azure subscription mo ang data ng Agent Service na sinusuportahan/.
- **Kontrol sa seguridad** — kailangan mong gumamit ng sarili mong mga storage account, database at serbisyo sa paghahanap.
- **Pagsunod** — may mga regulasyon o kinakailangan ng organisasyon ka tungkol sa lokasyon ng data.

Hindi nangangailangan ng standard setup ang pribadong networking lamang. Sinusuportahan ng basic at standard setup ang
sariling virtual network; bukod dito, inilalagay ng standard setup ang suportadong data ng agent sa sarili mong mga resource.

> **Rekomendasyon ng Microsoft:** gumamit ng *magkakahiwalay na* Foundry account/at proyekto para sa standard at
> basic setup. Hindi **inililipat
> ang mga kasalukuyang depinisyon ng agent, file, conversation at vector store** kapag pinalitan mo ang storage. Huwag mag-eksperimento sa gumaganang proyekto mo mula sa Aralin 4.

---

## 5. Paano gumagana ang mga Capability Host

Ang **Capability Host** ay isang sub-resource na kino-configure mo sa **dalawang saklaw**: ng Foundry **account**
at Foundry **project**. Sinasabi nito sa Agent Service kung saan iimbak at iproseso ang data ng agent:
history ng conversation, mga pag-upload ng file at vector store.

Dalawang tuntunin ang pinakamahalaga:

1. **Account bago project.** Hindi ka makakagawa ng project capability host hangga't walang
   account-level capability host.
2. **Hindi namamana ang configuration.** Ang **project** capability host ang aktuwal na
   binabasa ng Agent Service para malaman kung aling storage,/conversation at/vector resource ang gagamitin. Hindi
   awtomatikong ginagamit ng project ang mga *connection na* nasa antas ng account — dapat tahasang sumangguni sa mga ito ang project capability host.
   Mga connection na kailangan ng standard setup

### Mga Connection na Kailangan ng Standard Setup

Tinutukoy ng mga capability host ang mga **connection** (na ginawa sa Foundry account o/project mo) na tumuturo sa
mga Azure resource mo:

| Property ng capability host | Iniimbak | Azure resource mo |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | Mga depinisyon ng agent + history ng conversation | Azure Cosmos DB |
| `storageConnections` | Mga pag-upload ng file / blob storage | Azure Storage Account |
| `vectorStoreConnections` | Mga vector embedding para sa retrieval/search | Azure AI Search |
| `aiServicesConnections` *(opsyonal)* | Mga sarili mong deployment ng modelo | Azure OpenAI |

Dapat mayroon ang bawat connection ng `authType`, `category`, `target` (URL ng endpoint ng **serbisyo**, hindi ang
resource ID), at `metadata.ResourceId` (ang buong Azure resource ID) ay napunan, kung hindi, hindi
matutukoy ng Agent Service ang resource habang tumatakbo ito.

### Pag-configure sa mga capability host (sa control plane)

Para sa bagong kapaligiran ng pagsubok, gamitin ang [karaniwang Bicep template ng Microsoft](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
Nagpo-provision o kumokonekta ito sa mga serbisyo ng storage, nagko-configure ng mga connection at pagtatalaga ng role,
at gumagawa ng mga capability host sa kinakailangang pagkakasunod-sunod. Suriin ang mga parameter ng template **bago**
mag-deploy: piliin ang sinusuportahang `gpt-5.1` bersyon ng modelo at kapasidad para sa rehiyon mo sa halip na
tanggapin ang default na modelo, at suriin ang mga opsyonal na telemetry resource. Maaari itong magdulot ng mga singil
kahit walang tumawag sa agent. Gamitin ang [setup para sa pribadong network](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
sa halip na template para sa pampublikong network kapag kinakailangan.

Ang mga sumusunod na **Azure Resource Manager** kahilingan ay nagpapakita lamang ng dalawang resource na capability host
na resource; hindi lumilikha ang mga ito ng **hindi** mga backing service, pahintulot, o koneksyon. Una,
gumawa ng **account** na capability host at hintaying matagumpay itong ma-provision:

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

Pagkatapos, gumawa ng **project** na capability host na tumutukoy sa iyong mga koneksyon:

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
> - **Isang capability host lang bawat scope.** Ang pangalawang capability host sa parehong scope ay magbabalik ng `409 Conflict`.
> - **Walang mga update.** Para baguhin ang configuration, kailangan mong **magtanggal at gumawa ulit ng** capability host.
> - **Mapanira ang pagtanggal.** Kapag nagtanggal ka ng capability host, mawawalan ang mga agent ng access sa mga file,
>   usapan, at vector store na tinutukoy nito.

### Tiyaking gumagana ito

Pagkatapos mag-configure, magsagawa ng pansubok na usapan at tiyaking:

- Lumalabas ang mga usapan sa **iyong Azure Cosmos DB**.
- Lumalabas ang mga na-upload na file sa **iyong Azure Storage account**.
- Lumalabas ang vector data sa **iyong Azure AI Search index**.

---

## 6. Pamamahala ng memorya at konteksto

"Pamamahala ng session" (isang feature ng Hosted Agent) at ang usapin kung "saan iniimbak ang mga thread" (na isang
alalahanin ng) Capability Host ay pinagsasama upang bigyan ang iyong agent ng **memorya**:

- Ang isang **usapan sa Foundry** ay naglalaman ng mga item ng chat na nakaayos ayon sa pagkakasunod-sunod. Bilang alternatibo, maaaring
  i-chain ng Responses API ang mga tawag gamit ang `previous_response_id`, gaya ng nasa mga smoke test ng Lesson 4. Hindi ito
  katulad ng pag-iimbak ng arbitraryong estado ng proseso o pag-alala sa lahat ng nakaraang chat.
- Sa **pangunahing setup**, ng thread,/nasa storage na pinamamahalaan ng Microsoft ang estado ng usapan.
- Sa **karaniwang setup,**, nananatili ang parehong estado sa **iyong Azure Cosmos DB** sa pamamagitan ng
  `threadStorageConnections` — kaya nagkakaroon ka ng matibay, nahahanapang, at soberanong kasaysayan ng usapan.

Ang **thread ng ChatKit** ng Lesson 4 ay hiwalay na tala sa SQLite database ng backend. Ang mga
kamakailang item nito ay muling ipinapadala sa susunod na kahilingan. Hindi **nito** inililipat ang
database, mga trace, trapiko ng MCP, o data mula sa mga panlabas na tool papunta sa Cosmos DB. Isaalang-alang nang hiwalay ang mga kopyang iyon
kapag nagdidisenyo ng mga patakaran sa pagpapanatili, pag-access, at pagtanggal.

**Pangmatagalang memorya (preview).** Isang chat lang ang naaalala ng isang usapan. Para matandaan ang mga detalye tungkol sa user
sa magkakahiwalay na usapan, gumamit ng Foundry memory store na tinatalakay sa
[Lesson 14](../lesson-14-memory-and-skills/README.md).

---

## 7. Checklist para sa pamamahala at seguridad

Gamitin ang checklist na ito kapag inililipat ang isang hosted agent mula prototype patungong production:

- [ ] **Idokumento ang uri ng agent at pagpili ng runtime;** huwag gumamit sa production ng mga preview runtime gaya ng
      Microsoft Copilot harness **(preview)** sa Foundry.
- [ ] **Magpasya kung pangunahing setup o karaniwang setup** gamit ang mga tanong sa §4 — idokumento ang pasya.
- [ ] **Soberanya ng data:** kung kinakailangan, i-configure ang mga Capability Host upang ang kasaysayan ng usapan
      (Cosmos DB), mga file (Storage), at mga vector (AI Search) ay manatili sa iyong subscription/at rehiyon.
- [ ] **Pribadong networking:** pumili ng sinusuportahang BYO virtual network configuration para sa pangunahing setup o
      karaniwang setup, at suriin ang mga dependency sa papalabas na koneksyon sa halip na ipagpalagay na nananatili sa loob ng iyong network ang lahat ng trapiko ng tool
      .
- [ ] **RBAC:** ipagkaloob ang pinakamababang kinakailangang pahintulot. Para gumawa ng mga capability host, kailangan ang **Contributor** sa
      Foundry account; para magtalaga ng access sa iyong mga Azure resource, kailangan ang **User Access Administrator**
      o **Owner**.
- [ ] **Pamamahala sa mga Hosted MCP tool:** suriin ang bawat MCP server na maaaring tawagan ng agent mo at magtakda ng
      **mode ng pag-apruba** (tingnan ang §8). Huwag kailanman maglantad ng hindi nasuring panlabas na tool sa isang production agent.
- [ ] **Pagmamasid:** tiyaking naka-on ang tracing/at telemetry (Lesson 3) para ma-audit mo ang mga tawag sa tool.
- [ ] **Gastos:** Ang mga BYO resource (Cosmos DB, AI Search, Storage) ay sinisingil sa *iyong* subscription —
      itakda ang laki ng mga ito at subaybayan. Isinasama ng pangunahing setup ang storage sa pinamamahalaang serbisyo.

---

## 8. Mga Hosted MCP tool at workflow ng pag-apruba

Gumagamit na ang Developer Onboarding Agent sa Lesson 4 ng isang **Hosted MCP tool** — ang
[Microsoft Learn MCP server](https://learn.microsoft.com/en-us/training/support/mcp) — na idinagdag gamit ang:

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Ang **Model Context Protocol (MCP)** ay isang bukas na pamantayan na nagbibigay-daan sa agent na tumuklas at tumawag ng
mga panlabas na tool gamit ang iisang interface. **Nagbibigay-daan ang mga Hosted MCP tool sa Foundry na tumawag sa MCP server** sa ngalan ng agent. Mahalaga sa production ang dalawang mekanismo ng pamamahala:
mga panlabas na tool gamit ang iisang interface.

- **`approval_mode`** — kumokontrol kung kailangan bang aprubahan ng taong/tumatawag ang bawat pag-invoke ng tool.
  - `never_require` Maginhawa ito para sa pinagkakatiwalaang, read-only na server gaya ng Microsoft Learn.
  - Para sa mga server na maaaring **magsulat** o maka-access sa mga sensitibong sistema, kailangan ng pag-apruba upang
    masuri muna ang tawag bago ito isagawa. Ito ang iyong **workflow ng pag-apruba**.
- **Listahan ng mga pinapayagang server** — kumonekta lamang sa mga MCP server na nasuri at pinagkakatiwalaan mo. Ituring ang MCP
  URL na gaya ng alinmang dependency sa production.

> **Ehersisyo sa disenyo:** palitan sa papel ang patakaran at itakda sa `always_require`. Saan mo ipapakita ang
> pangalan at mga argumento ng tool, patototohanan ang tagasuri, at ipapadala pabalik sa agent ang pag-apruba o pagtanggi nito
> Hindi **ito** ipinatutupad ng text-only na ChatKit adapter ng Lesson 4 ang round trip na iyon;
> hindi makalilikha ng UI ng kumpirmasyon ang pagpapalit lang ng flag.

---

## Mga napatunayan

Sinuri noong 10 December 2026 gamit ang `azd` 1.40.2 at `azure.ai.agents` 1.3.1 laban sa isang pansamantalang
Microsoft Foundry project, gamit ang agent sa Lesson 4.

- **Isinagawa nang live:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` at `delete --force`.
- **Isagawa nang live gamit ang SDK, hindi ang CLI:** ang paggawa, paglilista, at pagpapakita ng session. Dahil sa tagal ng pag-sign in sa
  test machine, paminsan-minsang pumalya ang katumbas na mga tawag na `azd ai agent sessions create`, `list` at `show` , kaya
  hindi live na napatunayan ang mga eksaktong command sa [Pagpapatakbo ng naka-deploy na hosted agent](#operate-a-deployed-hosted-agent) para sa tatlong
  subcommand na iyon (umiiral naman ang mga ito sa tulong ng CLI).
- **Hindi isinagawa:** ang karaniwang setup na may mga Capability Host (sa mga seksiyon 3 hanggang 5), sariling storage, at ang
  checklist sa pamamahala. Ituring na gabay sa disenyo ang mga seksiyong iyon, at tiyaking tama ang bawat command ayon sa naka-link na
  pahina ng Learn bago ito patakbuhin sa iyong kapaligiran.

---

## Mga praktikal na ehersisyo

1. **Iuri ang isang sitwasyon.** Para sa bawat isa sa mga ito, magpasya kung *pangunahing* o *karaniwang* setup ang angkop at ipaliwanag kung bakit:
   (a) isang demo sa hackathon, (b) isang healthcare onboarding assistant na humahawak ng PII, (c) isang panloob na
   FAQ bot, (d) isang bank agent na kailangang panatilihin ang lahat ng data sa loob ng rehiyon.
2. **Itala kung saan iniimbak ang data.** Para sa agent sa Lesson 4, ilista kung aling property ng capability host ang mag-iimbak ng
   mga (a) kasaysayan ng chat, (b) na-upload na mga file ng empleyado, (c) vector embedding.
3. **Magdisenyo ng workflow ng pag-apruba.** Magdagdag sa agent ng hipotetikal na MCP tool na "gumawa ng Jira ticket".
   Ano `approval_mode` ang gagamitin mo at bakit?
4. **Pagpapalit-palit ng gastos.** Sumulat ng dalawa o tatlong pangungusap tungkol sa mga implikasyon sa gastos ng paglipat mula sa pangunahing
   patungo sa karaniwang setup para sa agent na maraming gumagamit.
5. **Iuri ang isang sitwasyon: prompt agent, prompt agent + Copilot harness, o hosted agent.**
   Pumili para sa (a) isang FAQ na gumagamit ng mga sinusuportahang search tool, (b) isang eksperimentong preview lang na nagsasaliksik ng
   mga file gamit ang skills at mga shell command, at (c) isang production onboarding workflow na may custom
   middleware, mga pag-apruba, at paglilipat sa mga espesyalista. Ipaliwanag kung sino ang namamahala sa orchestration at bakit ang
   Microsoft Copilot harness **(preview)** sa Foundry ay hindi angkop sa production.

---

## Mga mapagkukunan

- [Template ng Bicep para sa karaniwang setup at mga kinakailangan](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [Mga capability host — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [Karaniwang setup ng agent (may built-in na kahandaan para sa enterprise)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [Gamitin ang sarili mong mga resource](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [I-set up ang kapaligiran ng iyong agent (pangunahing setup kumpara sa karaniwang setup)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [I-set up ang pribadong networking para sa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [Magdagdag ng koneksyon sa iyong project](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP server](https://learn.microsoft.com/training/support/mcp)
- [Model Context Protocol](https://modelcontextprotocol.io/)
- [Pangkalahatang-ideya ng Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Mga prompt agent sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Gamitin ang Microsoft Copilot harness kasama ng mga prompt agent (preview)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anunsyo ng Microsoft Copilot harness at katatagan ng hosted agent](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Mga agent na pinapagana ng Microsoft Copilot harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Paghambingin ang mga declarative at custom engine agent para sa Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Pagsasama ng Microsoft Agent Framework sa Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Katatagan para sa mga hosted agent na matagal tumatakbo](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Mga opsyon sa networking para sa Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [Hosted agent sa sarili mong AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) — tingnan ang [Lesson 8](../lesson-8-hosted-agents-on-aks/README.md)
- [Mga harness sa Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [Mag-upgrade sa Microsoft Copilot harness sa Copilot Studio (preview)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**Paglilinis:** Kung nag-provision ka ng nakalaang lab, suriin ang mga resource nito at alisin ang resource group ng lab
kapag tapos ka na. Hindi mapatitigil ng pagtanggal sa agent lamang ang pagsingil para sa sarili mong
mga search, database, storage, o monitoring resource. Huwag magtanggal ng mga pinaghahatiang resource.

**Nakaraan:** [Lesson 4 — Pag-deploy ng Agent](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **Susunod:** [Lesson 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->