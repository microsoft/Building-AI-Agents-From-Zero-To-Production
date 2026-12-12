# Somo la 8: Hosted Agents kwenye Nguzo Yako ya AKS (Hakiki ya Awali)

Katika [Somo la 4](../lesson-4-agentdeployment/README.md) ulisambaza wakala mwenyeji na Microsoft
Foundry iliendesha kwa niaba yako. Katika [Somo la 5](../lesson-5-hosted-agents-production/README.md) wewe
ulijifunza jinsi ya kuisimamia. Kwa timu nyingi, hapo ndipo panapofaa kuishia.

Baadhi ya mashirika yana sharti moja zaidi: **mizigo ya kazi ya mawakala lazima iendeshwe ndani ya
mpaka wa Kubernetes ambao tayari wanaendesha**, kwa kutumia mitandao, sera, ufuatiliaji na mipango ya
uwezo wao wenyewe. Kipengele cha Foundry cha **wakala mwenyeji kwenye nguzo yako ya AKS** pia huitwa
**leta AKS yako mwenyewe (BYO AKS)**, kimeundwa kwa hali hiyo. Wakala wako huendeshwa kwenye nguzo ya Azure
Kubernetes Service (AKS) ambayo ni yako, na **Foundry Agent Service hubaki kuwa mahali ambapo
unaisambaza, unaweka matoleo yake na kuiita**.

> **Hakiki ya Awali.** Wakala mwenyeji kwenye nguzo yako ya AKS uko katika **hakiki ya umma**. Masharti ya
> [Supplemental Terms of Use for Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> yanatumika, vipengele vinaweza kubadilika, na mfano wa Microsoft wenyewe umeelezwa kuwa *si* kiolezo
> kilicho tayari kwa matumizi ya uzalishaji. Pia unahitaji usajili na eneo ambavyo vimewezeshwa kwa
> hakiki hii. Nodi za AKS, uwekaji wa modeli, sajili ya kontena, hifadhi na telemetry vyote
> **vina gharama za Azure**.

> **Yaliyothibitishwa katika hazina hii.** Zana ya ukaguzi wa awali, wakala wa mfano,
> manifest na majaribio katika somo hili hukaguliwa na ukaguzi wa CI unaofanya kazi nje ya mtandao, bila akaunti ya Azure.
> Picha ya kontena iliundwa ndani ya mashine: `/readiness` ilirudisha HTTP 200 na ukaguzi wa afya wa Docker
> ulifanikiwa. Mtiririko wa kazi unaopangishwa na GitHub bado haujaendeshwa. Hatua za
> utoaji wa rasilimali, usambazaji na uthibitishaji wa nguzo zinafuata Microsoft Learn na
> mfano rasmi, lakini kozi hii **haijazitekeleza zote kuanzia mwanzo hadi mwisho**: zinahitaji usajili uliowezeshwa kwa hakiki ya awali
> na nodi za AKS zenye gharama. Hasa, `gpt-5.1` usambazaji kwa kutumia
> `FoundryChatClient` ndio chaguo la kozi hii; mfano rasmi unatumia `gpt-oss-120b`. Angalia
> [makala ya upatikanaji wa kipengele](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ili kupata hali ya sasa kabla ya kupanga matumizi ya kipengele.

## Malengo ya Kujifunza

Mwishoni mwa somo hili utaweza:

- Kuamua wakati wa kupangisha wakala kwenye **nguzo yako ya AKS** badala ya upangishaji unaosimamiwa na Foundry.
- Kueleza **nani anasimamia nini** (Foundry, wewe na Azure) na ni **utambulisho upi** unaohusika.
- Kutaja **vikwazo** vya hakiki ya awali vinavyoathiri usanifu wako kabla ya kuanza kujenga.
- **Kukagua nguzo ya AKS** kwa kulinganisha na mahitaji yaliyoandikwa kwa kutumia zana ya ukaguzi wa awali inayoweza kuendeshwa.
- Kusoma `azure.yaml` inayounganisha mradi wa Foundry na nguzo na kusambaza **kontena**
  la wakala mwenyeji.
- Kusambaza, kuita na kufuatilia wakala, na kujua ni sehemu zipi unazopaswa kufuatilia mwenyewe.

---

## Mahitaji ya Awali

1. Umekamilisha [Somo la 4](../lesson-4-agentdeployment/README.md) (unajua wakala mwenyeji ni nini)
   na umesoma [Somo la 5](../lesson-5-hosted-agents-production/README.md).
2. Usajili na eneo la Azure **vilivyowezeshwa kwa hakiki ya BYO AKS**. Ili kuruhusu Foundry iunde
   utambulisho na ugawaji wa majukumu unaounga mkono huduma, akaunti yako inahitaji **Owner**, au
   **Contributor** pamoja na **Role Based Access Control Administrator**, kwenye usajili.
   Msimamizi anaweza kuviandaa hivi mapema; tazama
   [kuandaa rasilimali mwenyewe](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kiwango cha matumizi kinachopatikana kwa uwekaji wa `gpt-5.1` Global Standard na kwa kundi la nodi za wakala la AKS.
4. Zana za ndani: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 au toleo jipya zaidi**, Python 3.13,
   `kubectl` na Azure `kubelogin`.
5. Viendelezi vinavyotumiwa na hakiki ya awali:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Kwa sehemu za somo hili zinazofanya kazi nje ya mtandao (zana ya ukaguzi wa awali na majaribio) unahitaji tu
vitegemezi vya kozi kutoka kwenye mzizi wa hazina (`python -m pip install -r requirements.txt`).

---

## 1. Kwa nini upange mawakala kwenye nguzo yako ya AKS?

Fikiria hili kama kuchagua **mahali ambapo kompyuta inaendeshwa**. Msimbo wa wakala, itifaki ya Responses na
jinsi unavyomwita wakala hubaki vilevile. Ni mashine za msingi tu zinazobadilisha mmiliki.

| Chagua... | Wakati |
|---|---|
| **upangishaji unaosimamiwa na Foundry** (Masomo ya 4 na 5) | Unataka kazi ndogo zaidi ya uendeshaji. Microsoft huendesha miundombinu ya upangishaji. Hili ndilo chaguo-msingi na lina vipengele vingi zaidi. |
| **Nguzo yako ya AKS** (somo hili) | Sera inahitaji mizigo ya kazi iendeshwe ndani ya mpaka wako wa Kubernetes; tayari una usimamizi, mitandao, ufuatiliaji na taratibu za uwezo za AKS; au unahitaji mtandao, utambulisho, hifadhi na sajili inayosimamiwa na mteja kwa kompyuta ya wakala. |

Jukumu **linashirikiwa**:

| Microsoft husimamia | Wewe husimamia |
|---|---|
| Foundry Agent Service na API zake | Nguzo ya AKS, makundi ya nodi, matoleo ya Kubernetes na picha za nodi |
| Kusambaza na kusasisha vipengele vya Foundry vilivyosakinishwa kwenye nguzo yako | Mitandao pepe, DNS, njia, ngome na vituo vya faragha |
| Urambazaji wa mawakala na uelekezaji wa maombi unaothibitishwa | Utambulisho unaosimamiwa, ugawaji wa majukumu, hifadhi na Azure Container Registry |
| Hali ya huduma ya Foundry | Msimbo wa wakala, picha za kontena, uwezo wa nguzo na ufuatiliaji wako mwenyewe |

> **Jambo Muhimu:** BYO AKS huhamishia **shughuli za uendeshaji** kwako. Ikiwa hakuna mtu kwenye timu yako anayetaka kuweka viraka kwenye picha za nodi
> na kurekebisha ukubwa wa makundi ya nodi, endelea kutumia upangishaji unaosimamiwa na Foundry.

---

## 2. Jinsi inavyofanya kazi

Foundry hubaki kuwa **kiingilio cha huduma**. Wakala huendeshwa kama mzigo wa kazi wa Kubernetes kwenye
kundi maalum la nodi lililotengwa salama ndani ya nguzo yako. Vipengele vilivyosakinishwa na Foundry (kiendelezi cha AKS)
hubadilisha usambazaji wa mawakala kuwa rasilimali za Kubernetes na kuelekeza maombi kwao.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Utambulisho tano hutenganisha majukumu. Kujua tofauti zake huokoa saa nyingi za
utatuzi wa hitilafu:

| Utambulisho | Madhumuni |
|---|---|
| **Wewe (mwendeshaji)** | Huunda usanidi wa upangishaji na kusambaza mawakala. Hautumiwi na wakala anayeendeshwa. |
| **Utambulisho unaosimamiwa wa upangishaji** | Foundry huitumia kusakinisha na kusimamia vipengele vya Foundry kwenye nguzo yako. |
| **Utambulisho unaosimamiwa wa mzigo wa kazi** | Hutumiwa na mizigo ya kazi ya mawakala kufikia hifadhi ya picha za vipindi. |
| **Utambulisho wa kubelet wa AKS** | Huthibitisha nodi inapopakua picha ya wakala wako kutoka Azure Container Registry. Kontena la wakala halipakui picha yake lenyewe. |
| **Utambulisho wa tukio la wakala** | Utambulisho wa wakala uliosambazwa wenyewe. Unahitaji kufikia **modeli yako**. |

Vipindi vya mawakala husimamishwa na kuanzishwa tena kwa kuhifadhi nakala ya saraka ya nyumbani ya kila kipindi kwenye
akaunti ya hifadhi **unayomiliki**. Microsoft husimamia yaliyomo humo, ambayo yanaweza kubadilishwa au kufutwa
bila taarifa. Ichukulie kama hali ya mfumo, si mahali pa kuhifadhi data yako mwenyewe.

Soma makala kamili ya [usanifu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
kwa maelezo kuhusu mtiririko wa mtandao, TLS ya ndani na ushughulikiaji wa vyeti.

---

## 3. Kagua vikwazo kabla ya kuanza kujenga

Vipengele vingi vya mawakala wenyeji hufanya kazi kwa namna ileile katika chaguo zote mbili za upangishaji, lakini si vyote. Panga
ukizingatia tofauti hizi (hali kufikia hakiki ya awali ya Desemba 2026; hakikisha unakagua tena
[makala ya upatikanaji wa kipengele](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Havitumiki katika hakiki ya awali:**

- **Kusambaza kutoka kwenye msimbo wa chanzo.** kipengele cha Somo la 4 cha `azure.yaml` hutumia `codeConfiguration`. Kwenye AKS, wewe
  lazima utoe **picha ya kontena** badala yake, ndiyo sababu somo hili lina
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Uchapishaji wa moja kwa moja kwenye Microsoft 365 Copilot na Teams.
- Amri za kompyuta za vipindi na milango ya vipindi iliyowekwa wazi.
- Usimamizi wa Azure Policy kwa trafiki inayotoka, picha za kumbukumbu za mwanzo na katalogi ya faragha ya ujuzi.
- Mfumo wa **Microsoft Copilot**. Ni mazingira ya uendeshaji kwa mawakala wa vidokezo (tazama
  [Somo la 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  kwa hiyo hautumiki hapa.

**Vinapatikana, lakini vina tofauti:**

- Idadi ya vipindi vinavyoendeshwa kwa wakati mmoja hutegemea **uwezo wa kundi lako la nodi**, si kikomo cha kudumu cha mfumo.
- Sera ya trafiki ya mtandao inayotoka inapatikana, isipokuwa vichwa vinavyotegemea siri.
- Terraform hufanya kazi kama **Terraform ya kujitegemea** lakini si kupitia `azd`.
- Sajili za wahusika wengine (JFrog, Harbor) hufanya kazi kupitia mtoa huduma wa vitambulisho vya Kubernetes ambaye
  unasakinisha kwenye nodi.

**Tatizo linalojulikana:** katika Japan West, Poland Central, Switzerland West, UK West na West Central US,
trafiki kutoka Foundry kwenda kwenye nguzo yako hutumia **mtandao wa umma** hata ukiwa na mtandao pepe maalum
.

---

## 4. Hatua ya 1: Kagua nguzo yako

Nguzo iliyo karibu kukidhi mahitaji inaweza kushindwa baada ya kuchelewa na bila taarifa ya haraka. Hakiki ya awali inahitaji mipangilio maalum, kwa hiyo
ikague kwanza. Somo hili linajumuisha [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), zana ndogo ambayo
husoma matokeo ya `az aks show` na kuripoti kila hitaji lililoandikwa kama **PASS**, **FAIL**
au **WARN**.

| Eneo | Sharti |
|---|---|
| Nguzo | AKS **Standard** (si Automatic), Kubernetes **1.31 au toleo jipya zaidi**, utambulisho unaosimamiwa (si service principal) |
| Mitandao | **Azure CNI Overlay** au **Azure CNI Pod Subnet**, pamoja na **sera ya mtandao** iliyowezeshwa (kubenet na Azure CNI Node Subnet hazikidhi sharti) |
| Utambulisho | **kitoa OIDC** na **Workload Identity** vimewezeshwa |
| Kundi la mawakala | Kundi maalum la **User** nodi kwenye **Azure Linux** lililo na **`KataVmIsolation`**, angalau nodi moja, picha ya nodi `AKSAzureLinux-V3katagen2-202608.14.0` au toleo jipya zaidi, na lebo `agents.ai.azure.com/sandbox-node=true` |
| Hali | Nguzo **na** kundi la mawakala vyote vinaonyesha `Succeeded` |
| Eneo | Nguzo iko katika **eneo lilelile** na akaunti ya Foundry, ndani ya usajili uleule |

Iendeshe kwenye nguzo yako (ina ruhusa ya kusoma tu; huita tu `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Au iendeshe kwenye matokeo yaliyohifadhiwa, bila kufikia Azure kabisa:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Hivi ndivyo nguzo yenye makosa machache inavyoonekana (huu ni mfano wa kuigiza):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

Msimbo wa kutoka ni `0` wakati hakuna hitilafu, `1` wakati hitaji halijatimizwa na `2` wakati nguzo
haiwezi kusomwa, kwa hiyo unaweza kuitumia kwenye bomba la kazi. Haichapishi kamwe vitambulisho vya usajili au rasilimali.

> **Matokeo yanayofaulu ni muhimu lakini hayatoshi.** Zana hii haikagui mitandao na
> kanuni za ngome, ruhusa, kiwango cha matumizi kinachopatikana au kuwezeshwa kwa hakiki ya awali.

Je, huna nguzo inayooana? Hazina rasmi ya mfano,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ina `provision_aks` hati inayounda nguzo (Azure CNI Overlay, OIDC, Workload Identity
na kundi la nodi la sandbox ya Kata). Iendeshe mara moja bila `-Apply` ili ukague mpango kwanza, kisha endesha
ukaguzi wa awali kwenye matokeo.

---

## 5. Hatua ya 2: Panga mitandao na ruhusa

Foundry lazima iweze kufikia nguzo yako na mawakala wako lazima waweze kufikia vitegemezi vyao. Pitia
[kanuni za mtandao na ngome](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**kabla** ya kutoa rasilimali. Mambo yanayoleta tofauti mara nyingi ni:

- **Trafiki inayoingia.** Foundry hufikia `foundry-router` huduma iliyo kwenye nguzo. Kwa mitandao ya faragha, ruhusu TCP 443 kutoka kwenye subnet iliyokabidhiwa kwa Foundry
  subnet ya (au kubwa zaidi `/27` iliyokabidhiwa kwa
  kwenye kisawazishi chake cha ndani cha mizigo. Ikiwa akaunti yako ya Foundry `Microsoft.App/environments`) haitumii uwekaji wa mtandao pepe wa faragha
  na katika maeneo yaliyoathiriwa na tatizo linalojulikana yaliyo hapa chini (Foundry hutumia),
  kisawazishi cha mizigo cha **umma** badala yake: ruhusu TCP 443 kwenda kwenye anwani yake ya IP kutoka kwenye
  `AzureMachineLearning` lebo ya huduma (`AzureCloud` katika East US 2 na Sweden Central), na usiweke
  proksi au ngome ya programu za wavuti inayositisha TLS mbele yake.
- **Trafiki inayotoka.** Ruhusu kiendelezi cha AKS, Microsoft Container Registry, Microsoft Entra ID,
  sajili yako, hifadhi ya picha za vipindi, telemetry na vituo vyako vya Foundry. Usitumie
  ukaguzi wa TLS kwenye ndege ya udhibiti wa AKS, Microsoft Container Registry au kuingia kwa Entra.
- **Kuzuia vituo hivi kunaweza kufanya utoaji wa rasilimali au masasisho ya kiendelezi yapitie muda wake wa kusubiri**, kwa hiyo
  kusimama `azd provision` kwa kawaida husababishwa na tatizo la ngome.

---

## 6. Hatua ya 3: Soma wakala na manifest

Mfano huu ni mdogo kimakusudi ili **upangishaji** uwe somo, wala si wakala.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ni wakala wa kawaida wa Microsoft Agent Framework unaotolewa na
`ResponsesHostServer`, kama ilivyo katika Somo la 4. Nyongeza pekee ni zana moja,
`describe_runtime`, inayoripoti taarifa kuhusu mchakato unaojibu (jina la mpangishaji, toleo la Python
na iwapo vigezo vya huduma ya Kubernetes vipo). Maelekezo huiambia modeli iripoti
tu kile chombo kinachorejesha, kwa hivyo wakala hawahi *kudai* kuwa inaendeshwa kwenye AKS bila ushahidi.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** huunda picha. Picha ya wakala anayepangishwa lazima isikilize
kwenye mlango **8088** na kujibu `/readiness`, kama ile ya Somo la 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** ndipo BYO AKS inapotumika. Sehemu tatu ni muhimu:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` hubainisha `azd` ni klasta ipi ya kuunganisha na mradi wa Foundry.
  Bila kipengele hicho, `azd` haiundi muunganisho huo. (Ukiunda rasilimali ya Foundry kwenye
  Azure portal na kuchagua **klasta ya AKS iliyounganishwa**, portal huunda muunganisho huo, nawe
  uondoe kizuizi hiki.)
- `docker` chenye `remoteBuild: true` hutumia **kontena**. Hakuna `codeConfiguration`,
  kwa sababu utumaji kutoka kwenye msimbo wa chanzo hautumiki kwenye AKS.
- Utumaji wa modeli ni `gpt-5.1`kiwango cha kozi. Sampuli rasmi ya Microsoft hutumia
  `gpt-oss-120b` na kubadilisha maktaba za mteja kwa ajili yake; sampuli hii hudumisha ileile
  `FoundryChatClient` kama sehemu nyingine za kozi.

> **Kumbuka.** Rasilimali ya akaunti ya Foundry na klasta ya AKS lazima ziwe katika **eneo moja** na
> usajili mmoja. Weka `AZURE_LOCATION` kuwa eneo la klasta.

---

## 7. Hatua ya 4: Andaa na utume

Tekeleza haya kutoka kwenye `lesson-8-hosted-agents-on-aks`. Huunda rasilimali zinazotozwa. Badilisha
vishikilia nafasi kwa thamani zako mwenyewe na **usizikabidhi kamwe kwenye hazina ya msimbo**; `azd` huhifadhi thamani za mazingira katika
folda inayopuuzwa na git `.azure/` .

**1. Washa toleo la onyesho la awali katika ganda linaloendesha `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Unda mazingira na uyaelekeze kwenye klasta yako:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Andaa Foundry (akaunti, mradi, modeli na muunganisho wa AKS), kisha utume wakala:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Endelea wakati JSON ina `instance_identity.principal_id`. Hiyo ndiyo **instansi ya wakala
utambulisho** kutoka Hatua ya 2.

**4. Mpe wakala ruhusa ya kufikia modeli.** Kiendelezi hakikukabidhi jukumu hili. Tumia
ya **instansi ya wakala** mkuu, wala si utambulisho wa upangishaji au mzigo wa kazi, na uweke upeo wake kwenye
akaunti ya Foundry inayopangisha utumaji wa modeli:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Kagua utayari na uzungumze na wakala:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Jibu la pili linapaswa kujumuisha `ORCHID`, jambo linaloonyesha kuwa kipindi cha Foundry kilihifadhi
mazungumzo. `azd ai agent doctor` hakijaribu miito ya modeli, kwa hivyo mwito wa invoke ndio jaribio halisi.
Ugawaji wa majukumu unaweza kuchukua dakika chache kuanza kutumika; ikiwa mwito wa kwanza hautafaulu na kutoa
hitilafu ya uidhinishaji, subiri kisha ujaribu tena.

---

## 8. Hatua ya 5: Thibitisha na endesha

Tumia **amri za kusoma pekee** kuona jinsi Foundry ilivyomweka wakala wako. Foundry hudhibiti hizi
rasilimali, kwa hivyo zikague tu bila kuzibadilisha.

Zana tatu za Kubernetes (`az aks get-credentials`, `kubelogin` na `kubectl`) lazima zote zitumie
faili ileile ya **kubeconfig**. Somo hili hutumia faili maalum ili amri zisiweze kubadilisha miktadha ya klasta
nyingine, na huweka `KUBECONFIG` ili kila zana iweze kuipata. Kigezo cha mazingira
hudumu kwa ganda la sasa pekee, kwa hivyo tekeleza amri hizi zote katika kipindi kimoja.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

Katika orodha ya nafasi za majina, tafuta `foundry-system` na nafasi ya majina ya mradi wako. Huduma ya
`foundry-router` inapaswa kuwa na anwani ya IP ya kisawazisha mzigo (si `<pending>`) na podi yake inapaswa
kuwa `Ready`. Folda ya `.azure/` hupuuzwa na git, kwa hivyo kubeconfig haiishii kamwe kwenye commit.

Soma kumbukumbu za wakala wenyewe kupitia Foundry, ukitumia kitambulisho cha kipindi kilichochapishwa na `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Kwenye AKS, ufuatiliaji una tabaka mbili. Foundry hurekodi **ufuatiliaji wa miito upande wa huduma** kwenye rasilimali ya
Application Insights iliyounganishwa na mradi wako. **Wewe** unawajibika kwa afya ya nodi,
Kubernetes, mtandao, sajili na hifadhi, pamoja na mkusanyaji wowote wa OpenTelemetry unaoendesha.

**Utatuzi wa matatizo**

| Dalili | Kagua |
|---|---|
| `azd provision` au usakinishaji wa kiendelezi umekwama | Sheria za trafiki ya kutoka kwa kiendelezi cha AKS na ncha za Microsoft Container Registry |
| `azd provision` imeshindwa kwa hitilafu ya ruhusa | Unahitaji Owner, au Contributor pamoja na Role Based Access Control Administrator. Vinginevyo mwombe msimamizi [aandae rasilimali hizo mwenyewe](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke imeshindwa kwa hitilafu ya uidhinishaji wa modeli | Jukumu limekabidhiwa kwa mkuu wa **instansi ya wakala** na limewekewa upeo wa **akaunti inayopangisha modeli**; subiri hadi mabadiliko yaanze kutumika |
| Bado hakuna `instance_identity.principal_id` bado | Utumaji haujakamilika. Subiri, kisha tekeleza tena `azd ai agent show --output json` na `azd ai agent doctor` |
| Foundry haiwezi kufikia klasta | `foundry-router` ina anwani ya IP ya kisawazisha mzigo, sheria ya kuingia inalingana nayo, na eneo halipo kwenye orodha ya matatizo yanayojulikana |
| Mipangilio ya AKS haitambuliwi na `azd` | Umeweka `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` katika **ganda hilo, na kiendelezi chako** kinaunga mkono BYO AKS `microsoft.foundry` Sampuli rasmi inabainisha kuwa kifurushi cha kawaida huenda bado hakijajumuisha uwezo wa onyesho la awali (Sampuli rasmi inabainisha kuwa kifurushi cha kawaida huenda bado hakijajumuisha uwezo wa onyesho la awali) |
| `kubectl` inaonyesha klasta isiyo sahihi au kukuomba uingie | `KUBECONFIG` inaelekeza kwenye faili la somo **katika ganda hili**. Tekeleza `kubectl config current-context`, kisha tekeleza `kubelogin convert-kubeconfig -l azurecli` tena |

Tazama mwongozo rasmi wa
[utatuzi wa matatizo](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
kwa uchunguzi wa kina zaidi.

Kwa milango ya tathmini ya maombi ya kuunganisha, majaribio ya smoke na uendelezaji wa matoleo ya wakala kwa hatua, tazama
[Somo la 13: CI/CD kwa Mawakala](../lesson-13-agent-cicd/README.md).

Kwa milango ya tathmini ya maombi ya kuunganisha, majaribio ya smoke na uendelezaji wa matoleo ya wakala kwa hatua, tazama
[Somo la 13: CI/CD kwa Mawakala](../lesson-13-agent-cicd/README.md).

---

## 9. Safisha

Nodi za AKS, sajili, hifadhi na utumaji wa modeli vitaendelea kugharimu pesa hadi uvifute
vyote. Ukimaliza, fuata utaratibu ulioidhinishwa wa shirika lako, kwa mfano kufuta
kikundi cha rasilimali kilicho na rasilimali za Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Futa klasta ya AKS kando ikiwa uliiunda kwa ajili ya somo hili, na uondoe
kubeconfig ya ndani ili kusiwe na hati tambulishi za klasta zitakazobaki. Usifute rasilimali ambazo si zako.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Jaribu sehemu zisizohitaji mtandao

Kutoka kwenye mzizi wa hazina ya msimbo:

```bash
python -m unittest -v tests.test_aks_hosting
```

Majaribio hukagua kila sharti la awali (na kwamba kila moja linaweza kushindwa), tahajia za sifa za Azure CLI na
ARM REST, kwamba ripoti haichapishi kamwe vitambulisho vya rasilimali, vizuizi vya manifest
(huunganisha AKS, hutuma kontena, hakuna `codeConfiguration`), na kwamba wakala huanza na kujibu
`/readiness` ndani ya mchakato. CI pia huendesha `azd ai agent doctor --local-only` kwenye manifest.

---

## Mazoezi ya vitendo

1. **Tambua kosa.** Hifadhi matokeo ya `az aks show` kwa klasta ya majaribio na uendeshe ukaguzi wa awali.
   Rekebisha kila ukaguzi uliofeli, au eleza kwa nini huwezi kuubadilisha kwenye klasta iliyopo.
2. **Chagua mwenyeji.** Kwa (a) onyesho la hackathon, (b) benki ambayo sera yake inahitaji kompyuta zote ziwe ndani ya
   Kubernetes ya usajili wake yenyewe, na (c) timu isiyo na utaalamu wa Kubernetes, amua kati ya
   upangishaji unaosimamiwa na Foundry na klasta yako mwenyewe ya AKS, kisha utoe sababu.
3. **Soma manifest.** Katika `azure.yaml`, tafuta mstari unaoamua mahali wakala anaendeshwa. Nini
   hutokea kwa hiyo hiyo `azure.yaml` ukiifuta?
4. **Panga utambulisho.** Kwa kila hatua (kuvuta picha, picha ya kipindi, mwito wa modeli, kusakinisha kiendelezi cha
   Foundry), taja utambulisho unaotekeleza hatua hiyo.
5. **Badilisha wakala wa Somo la 4.** Unahitaji kubadilisha nini kwenye `azure.yaml` ya Somo la 4 ili kutuma
   wakala wake kwenye AKS, na ungepoteza vipengele vipi vya Somo la 4?

---

## Rasilimali

- [Wakala anayepangishwa kwenye klasta yako ya AKS (toleo la onyesho la awali)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Mwongozo wa haraka: Tuma wakala anayepangishwa kwenye AKS (toleo la onyesho la awali)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Mahitaji ya awali na mahitaji ya AKS (toleo la onyesho la awali)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Usanifu na rasilimali (toleo la onyesho la awali)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Upatikanaji na vikwazo vya vipengele (toleo la onyesho la awali)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Sanidi sheria za mtandao na ngome kwa BYO-AKS (toleo la onyesho la awali)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Andaa mwenyewe rasilimali za mawakala wanaopangishwa kwenye klasta yako ya AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Tatua matatizo ya mawakala wanaopangishwa kwenye klasta yako ya AKS](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Sampuli rasmi: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Mawakala wanaopangishwa katika Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Nyaraka za Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Kionyozo**:
Hati hii imetafsiriwa kwa kutumia huduma ya tafsiri ya AI [Co-op Translator](https://github.com/Azure/co-op-translator). Ingawa tunajitahidi kupata usahihi, tafadhali fahamu kwamba tafsiri za kiotomatiki zinaweza kuwa na makosa au upungufu wa usahihi. Hati ya asili katika lugha yake halisi inapaswa kuchukuliwa kama chanzo cha mamlaka. Kwa taarifa muhimu, tafsiri ya kitaalamu inayofanywa na binadamu inapendekezwa. Hatutojibu kwa kuelewa vibaya au tafsiri potofu zinazotokea kutokana na matumizi ya tafsiri hii.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->