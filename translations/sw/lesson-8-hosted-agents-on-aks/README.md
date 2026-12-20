# Somo la 8: Mawakala Wenyeji kwenye Klasta Yako ya AKS (Onyesho la Kuchungulia)

Katika [Somo la 4](../lesson-4-agentdeployment/README.md) ulipeleka wakala mwenyeji na Microsoft
Foundry ilikuendeshea. Katika [Somo la 5](../lesson-5-hosted-agents-production/README.md) uli
jifunza jinsi ya kuisimamia. Kwa timu nyingi, hapo ndipo panapofaa kusimama.

Baadhi ya mashirika yana sharti moja zaidi: **mizigo ya kazi ya mawakala lazima iendeshwe ndani ya
mipaka ya Kubernetes ambayo tayari wanaisimamia**, pamoja na mitandao, sera, ufuatiliaji na mipango ya
uwezo wao wenyewe. Kipengele cha Foundry cha **wakala mwenyeji kwenye klasta yako ya AKS** kinachoitwa pia
**leta AKS yako mwenyewe (BYO AKS)**, kimeundwa kwa ajili ya hali hiyo. Wakala wako huendeshwa kwenye klasta ya Azure
Kubernetes Service (AKS) unayomiliki, na **Foundry Agent Service hubaki kuwa mahali ambapo
unapeleka, kuweka matoleo na kuitisha wakala wako**.

> **Onyesho la Kuchungulia.** Wakala mwenyeji kwenye klasta yako ya AKS uko katika **onyesho la kuchungulia la umma**. Masharti ya
> [Masharti ya Ziada ya Matumizi ya Maonyesho ya Kuchungulia ya Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> yanatumika, seti ya vipengele inaweza kubadilika, na sampuli yenyewe ya Microsoft imeelezwa kuwa *si* kiolezo
> kilicho tayari kwa matumizi ya uzalishaji. Pia unahitaji usajili na eneo ambazo zimewezeshwa kwa
> onyesho la kuchungulia. Nodi za AKS, upelekaji wa modeli, sajili ya kontena, hifadhi na data ya telemetry vyote
> **hutozwa ada za Azure**.

> **Yaliyothibitishwa katika hazina hii.** Zana ya ukaguzi wa awali, wakala wa sampuli,
> manifesti na majaribio katika somo hili hukaguliwa na CI ya nje ya mtandao bila akaunti ya Azure.
> Picha ya kontena iliundwa ndani ya kompyuta: `/readiness` ilirejesha HTTP 200 na ukaguzi wa hali ya
> Docker ulifaulu. Mtiririko wa kazi unaopangishwa na GitHub bado haujaendeshwa. Hatua za
> utoaji wa rasilimali, upelekaji na uthibitishaji wa klasta zinafuata Microsoft Learn na
> sampuli rasmi, lakini kozi hii haijazitekeleza **kuanzia mwanzo hadi mwisho**: zinahitaji usajili uliowezeshwa kwa onyesho la kuchungulia
> na nodi za AKS zinazotozwa. Hasa, `gpt-5.1` upelekaji kwa kutumia
> `FoundryChatClient` ndio chaguo la kozi hii; sampuli rasmi hutumia `gpt-oss-120b`. Angalia
> [makala ya upatikanaji wa kipengele](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> kwa hali ya sasa kabla ya kupanga kutumia kipengele hiki.

## Malengo ya Kujifunza

Mwisho wa somo hili utaweza:

- Kuamua wakati wa kupangisha wakala kwenye **klasta yako mwenyewe ya AKS** badala ya upangishaji unaosimamiwa na Foundry.
- Kueleza **nani anasimamia nini** (Foundry, wewe na Azure) na ni **utambulisho upi** unaohusika.
- Kutaja **vikwazo** vya onyesho la kuchungulia vinavyoathiri usanifu wako kabla ya kuujenga.
- **Kukagua klasta ya AKS** kulingana na mahitaji yaliyoandikwa kwa kutumia zana ya ukaguzi wa awali inayoweza kuendeshwa.
- Kusoma `azure.yaml` inayounganisha mradi wa Foundry na klasta na kupeleka **kontena**
  la wakala mwenyeji.
- Kuweka wakala, kuitisha na kuifuatilia, na kujua ni sehemu zipi unazopaswa kufuatilia mwenyewe.

---

## Masharti ya Awali

1. Umemaliza [Somo la 4](../lesson-4-agentdeployment/README.md) (unajua wakala mwenyeji ni nini)
   na umesoma [Somo la 5](../lesson-5-hosted-agents-production/README.md).
2. Usajili na eneo la Azure **vilivyowezeshwa kwa onyesho la kuchungulia la BYO AKS**. Ili kuruhusu Foundry kuunda
   utambulisho wake saidizi na kazi za ugawaji wa majukumu, akaunti yako inahitaji **Owner**, au
   **Contributor** pamoja na **Role Based Access Control Administrator**, kwenye usajili.
   Msimamizi anaweza kuandaa hivi mapema; angalia
   [kuandaa rasilimali mwenyewe](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kiasi cha juu kinachoruhusiwa kwa upelekaji wa `gpt-5.1` Global Standard na kundi la nodi za wakala la AKS.
4. Zana za ndani: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 au toleo jipya zaidi**, Python 3.13,
   `kubectl` na Azure `kubelogin`.
5. Viendelezi vinavyotumiwa na onyesho la kuchungulia:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Kwa sehemu za somo hili zinazotumika nje ya mtandao (zana ya ukaguzi wa awali na majaribio) unahitaji tu
vitegemezi vya kozi kutoka kwenye mzizi wa hazina (`python -m pip install -r requirements.txt`).

---

## 1. Kwa nini upange mawakala kwenye klasta yako mwenyewe ya AKS?

Fikiria hili kama kuchagua **mahali ambapo kompyuta huendeshwa**. Msimbo wa wakala, itifaki ya Responses na
jinsi ya kuitisha wakala hubaki vilevile. Ni mashine za chini tu zinazobadilisha mmiliki.

| Chagua... | Wakati |
|---|---|
| **Upangishaji unaosimamiwa na Foundry** (Masomo ya 4 na 5) | Unataka kazi ndogo zaidi ya uendeshaji. Microsoft huendesha miundombinu ya upangishaji. Hili ndilo chaguo-msingi na lina vipengele vingi zaidi. |
| **Klasta yako mwenyewe ya AKS** (somo hili) | Sera inahitaji mizigo ya kazi iendeshwe ndani ya mipaka yako ya Kubernetes; tayari una taratibu za usimamizi wa AKS, mitandao, ufuatiliaji na uwezo; au unahitaji mtandao, utambulisho, hifadhi na sajili zinazodhibitiwa na mteja kwa ajili ya kompyuta ya wakala. |

Wajibu **unagawanywa**:

| Microsoft husimamia | Wewe husimamia |
|---|---|
| Foundry Agent Service na API zake | Klasta ya AKS, makundi ya nodi, matoleo ya Kubernetes na picha za nodi |
| Kuweka na kusasisha vipengele vya Foundry vilivyosakinishwa kwenye klasta yako | Mitandao pepe, DNS, njia, ngome na vituo vya faragha |
| Uratibu wa wakala na uelekezaji wa maombi ulioidhinishwa | Vitambulisho vinavyosimamiwa, ugawaji wa majukumu, hifadhi na Azure Container Registry |
| Hali ya huduma ya Foundry | Msimbo wa wakala, picha za kontena, uwezo wa klasta na ufuatiliaji wako mwenyewe |

> **Jambo Muhimu:** BYO AKS huhamishia **uendeshaji** kwako. Ikiwa hakuna mtu kwenye timu yako anayetaka kusasisha picha za
> nodi na kupanga ukubwa wa makundi ya nodi, endelea kutumia upangishaji unaosimamiwa na Foundry.

---

## 2. Jinsi inavyofanya kazi

Foundry hubaki kuwa **sehemu ya kuingilia huduma**. Wakala huendeshwa kama mzigo wa kazi wa Kubernetes katika
kundi maalumu la nodi lililotengwa kwenye klasta yako. Vipengele vilivyosakinishwa na Foundry (kiendelezi cha AKS)
hubadilisha upelekaji wa mawakala kuwa rasilimali za Kubernetes na kuelekeza maombi kwao.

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

Vitambulisho vitano hutenganisha majukumu. Kujua kipi ni kipi huokoa saa nyingi za
utatuzi wa hitilafu:

| Utambulisho | Madhumuni |
|---|---|
| **Wewe (mwendeshaji)** | Huunda usanidi wa upangishaji na kupeleka mawakala. Hautumiwi na wakala anayeendeshwa. |
| **Utambulisho unaosimamiwa wa upangishaji** | Foundry huutumia kusakinisha na kusimamia vipengele vya Foundry kwenye klasta yako. |
| **Utambulisho unaosimamiwa wa mzigo wa kazi** | Hutumiwa na mizigo ya kazi ya wakala kufikia hifadhi ya picha za vipindi. |
| **Utambulisho wa kubelet wa AKS** | Huthibitisha nodi inapopakua picha ya wakala wako kutoka Azure Container Registry. Kontena la wakala halijipakui picha yake lenyewe. |
| **Utambulisho wa instansi ya wakala** | Utambulisho wa wakala uliowekwa. Unahitaji ufikiaji wa **modeli yako**. |

Vipindi vya mawakala husimamishwa na kuanzishwa tena kwa kuhifadhi nakala ya saraka ya nyumbani ya kila kipindi kwenye
akaunti ya hifadhi **unayomiliki**. Microsoft husimamia yaliyomo humo, ambayo yanaweza kubadilishwa au kufutwa
bila taarifa. Ichukulie kama hali ya mfumo, si mahali pa kuhifadhi data yako mwenyewe.

Soma makala kamili ya [usanifu](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
kwa maelezo kuhusu mtiririko wa mtandao, TLS ya ndani na ushughulikiaji wa vyeti.

---

## 3. Angalia vikwazo kabla ya kujenga

Vipengele vingi vya wakala mwenyeji hufanya kazi vivyo hivyo katika chaguo zote mbili za upangishaji, lakini si vyote. Panga
ukizingatia tofauti hizi (hali kufikia onyesho la kuchungulia la Desemba 2026; hakikisha tena kila mara kwenye
[makala ya upatikanaji wa kipengele](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Havijawezeshwa katika onyesho la kuchungulia:**

- **Kuweka moja kwa moja kutoka kwenye msimbo wa chanzo.** kipengele cha Somo la 4 cha `azure.yaml` hutumia `codeConfiguration`. Kwenye AKS
  lazima utoe **picha ya kontena** badala yake, ndiyo maana somo hili lina
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Uchapishaji wa moja kwa moja kwenye Microsoft 365 Copilot na Teams.
- Amri za kompyuta za kipindi na milango ya kipindi inayowekwa wazi.
- Usimamizi wa Azure Policy, picha za kumbukumbu za mwanzo za kumbukumbu na katalogi ya ujuzi ya faragha.
- Mfumo wa **Microsoft Copilot**. Ni mazingira ya utekelezaji wa mawakala wa vidokezo (angalia
  [Somo la 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  kwa hiyo hautumiki hapa.

**Vinapatikana, lakini vina tofauti:**

- Vipindi vinavyoendeshwa kwa wakati mmoja hutegemea **uwezo wa kundi lako la nodi**, si kikomo kisichobadilika cha mfumo.
- Sera ya trafiki ya kutoka inapatikana, isipokuwa vichwa vinavyotegemea siri.
- Terraform hufanya kazi kama **Terraform ya kujitegemea** lakini si kupitia `azd`.
- Sajili za wahusika wengine (JFrog, Harbor) hufanya kazi kupitia mtoa huduma wa kitambulisho cha Kubernetes unayemsakinisha
  kwenye nodi.

**Tatizo linalojulikana:** katika Japan West, Poland Central, Switzerland West, UK West na West Central US,
trafiki kutoka Foundry hadi klasta yako hutumia mtandao **wa umma** hata kukiwa na mtandao pepe maalumu
.

---

## 4. Hatua ya 1: Kagua klasta yako

Klasta iliyo karibu kukidhi mahitaji hushindwa baada ya muda na kwa kuchelewa. Onyesho la kuchungulia linahitaji mipangilio mahususi, kwa hiyo
ikague kwanza. Somo hili linajumuisha [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), zana ndogo ambayo
husoma matokeo ya `az aks show` na kuripoti kila sharti lililoandikwa kama **IMEFAULU**, **IMESHINDWA**
au **ONYO**.

| Eneo | Sharti |
|---|---|
| Klasta | AKS **Standard** (si Automatic), Kubernetes **1.31 au toleo jipya zaidi**, utambulisho unaosimamiwa (si service principal) |
| Mitandao | **Azure CNI Overlay** au **Azure CNI Pod Subnet**, pamoja na **sera ya mtandao** iliyowezeshwa (kubenet na Azure CNI Node Subnet hushindwa) |
| Utambulisho | **kitoa OIDC** na **Workload Identity** vikiwa vimewezeshwa |
| Kundi la mawakala | Kundi maalumu la **User** kwenye **Azure Linux** likiwa na **`KataVmIsolation`**, angalau nodi moja, picha ya nodi `AKSAzureLinux-V3katagen2-202608.14.0` au toleo jipya zaidi, na lebo `agents.ai.azure.com/sandbox-node=true` |
| Hali | Klasta **na** kundi la mawakala vyote vinaripoti `Succeeded` |
| Eneo | Klasta iko katika **eneo lilelile** na akaunti ya Foundry, ndani ya usajili uleule |

Iendeshe kwenye klasta yako (ni ya kusoma pekee, huita tu `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Au iendeshe kwenye matokeo yaliyohifadhiwa, bila ufikiaji wowote wa Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Hivi ndivyo klasta yenye makosa machache inavyoonekana (huu ni mfano wa kubuniwa):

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

Msimbo wa kutoka ni `0` wakati hakuna kinachoshindwa, `1` wakati sharti halijatimizwa na `2` wakati klasta
haiwezi kusomwa, kwa hiyo unaweza kuitumia kwenye pipeline. Haichapishi kamwe vitambulisho vya usajili au rasilimali.

> **Matokeo yanayofaulu yanahitajika, lakini hayatoshi.** Zana haikagui mitandao na
> sheria za ngome, ruhusa, kiasi kinachoruhusiwa au kuwezeshwa kwa onyesho la kuchungulia.

Huna klasta inayotangamana? Hazina rasmi ya sampuli,
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
ina `provision_aks` hati ya kuunda klasta (Azure CNI Overlay, OIDC, Workload Identity
na kundi la sandbox la Kata). Iendeshe mara moja bila `-Apply` ili ukague mpango kwanza, kisha endesha
ukaguzi wa awali kwenye matokeo.

---

## 5. Hatua ya 2: Panga mitandao na ruhusa

Foundry lazima iweze kufikia klasta yako na mawakala wako lazima waweze kufikia vitegemezi vyao. Pititia
[sheria za mtandao na ngome](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**kabla** ya kutoa rasilimali. Mambo yanayoathiri mara nyingi zaidi:

- **Trafiki inayoingia.** Foundry hufikia `foundry-router` huduma iliyo kwenye klasta. Kwa mitandao
  ya faragha, ruhusu TCP 443 kutoka kwenye subnet iliyokabidhiwa ya Foundry (iliyo na `/27` subnet yenye ukubwa huo au zaidi
  iliyokabidhiwa kwa `Microsoft.App/environments`) kisawazisha mzigo cha ndani. Ikiwa akaunti yako ya Foundry
  haitumii uingizaji wa mtandao pepe wa faragha (na katika maeneo yenye tatizo linalojulikana yaliyoorodheshwa hapa chini),
  Foundry hutumia kisawazisha mzigo **cha umma** badala yake: ruhusu TCP 443 kwenye anwani yake ya IP kutoka kwenye
  `AzureMachineLearning` lebo ya huduma (`AzureCloud` katika East US 2 na Sweden Central), na usiweke
  proksi au ngome ya programu za wavuti inayokatisha TLS mbele yake.
- **Trafiki inayotoka.** Ruhusu kiendelezi cha AKS, Microsoft Container Registry, Microsoft Entra ID,
  sajili yako, hifadhi ya picha za vipindi, telemetry na vituo vya Foundry. Usitumie
  ukaguzi wa TLS kwenye ndege ya udhibiti ya AKS, Microsoft Container Registry au kuingia kwa Entra.
- **Kuzuia vituo hivi kunaweza kusababisha utoaji wa rasilimali au masasisho ya kiendelezi kuisha muda**, kwa hiyo
  kusimama `azd provision` kwa kawaida hutokana na tatizo la ngome.

---

## 6. Hatua ya 3: Soma wakala na manifesti

Sampuli imekusudiwa kuwa ndogo ili **upangishaji** uwe somo, si wakala.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ni wakala wa kawaida wa Microsoft Agent Framework unaotolewa kupitia
`ResponsesHostServer`, sawasawa kabisa na Somo la 4. Nyongeza pekee ni zana moja,
`describe_runtime`, inayoripoti taarifa kuhusu mchakato unaojibu (jina la seva pangishi, toleo la Python
na kama vigeu vya huduma ya Kubernetes vipo). Maelekezo huiambia modeli iripoti
kile tu ambacho zana inarudisha, kwa hivyo wakala huwa ha *dai* kuwa inaendeshwa kwenye AKS bila ushahidi.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** huunda picha. Picha ya wakala inayopangishwa lazima isikilize
kwenye mlango **8088** na ijibu `/readiness`, kama ilivyo ya Somo la 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** ndipo BYO AKS inapoonekana. Sehemu tatu ni muhimu:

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

- `agentHosting.clusterResourceId` huambia `azd` ni klasta ipi ya kuunganisha mradi wa Foundry.
  Bila hiyo, `azd` haitengenezi muunganisho huo. (Ukiunda rasilimali ya Foundry katika
  Azure portal na uchague **Klasta ya AKS Iliyounganishwa**, portal huunda muunganisho huo nawe
  unaondoa kizuizi hiki.)
- `docker` na `remoteBuild: true` hupangisha **kontena**. Hakuna `codeConfiguration`,
  kwa sababu upelekaji wa chanzo hautumiki kwenye AKS.
- Upelekaji wa modeli ni `gpt-5.1`, kiwango cha kawaida cha kozi. Sampuli rasmi ya Microsoft hutumia
  `gpt-oss-120b` na kubadilisha maktaba za mteja kwa ajili yake; sampuli hii hudumisha ileile
  `FoundryChatClient` kama sehemu nyingine za kozi.

> **Kumbuka.** Akaunti ya Foundry na klasta ya AKS lazima ziwe katika **eneo moja** na
> usajili mmoja. Weka `AZURE_LOCATION` kwenye eneo la klasta.

---

## 7. Hatua ya 4: Kutoa na kupeleka

Tekeleza hizi kutoka `lesson-8-hosted-agents-on-aks`. Hizi huunda rasilimali zinazotozwa. Badilisha
vishikilia nafasi kwa thamani zako mwenyewe na **usiwahi kuviwasilisha kwenye hazina ya msimbo**; `azd` huhifadhi thamani za mazingira katika
folda inayopuuzwa na git `.azure/` .

**1. Washa toleo la majaribio katika ganda linaloendesha `azd provision`:**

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

**3. Toa Foundry (akaunti, mradi, modeli na muunganisho wa AKS), kisha peleka wakala:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Endelea wakati JSON ina `instance_identity.principal_id`. Hiyo ndiyo **instance ya wakala
utambulisho** kutoka Hatua ya 2.

**4. Mpe wakala ufikiaji wa modeli.** Kiendelezi hakikupi jukumu hili. Tumia
mkuu wa usalama wa **instance ya wakala** , si utambulisho wa upangishaji au mzigo wa kazi, na uweke wigo wake kwenye
akaunti ya Foundry inayopangisha upelekaji wa modeli:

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
mazungumzo. `azd ai agent doctor` haijaribu miito ya modeli, kwa hivyo ombi la invoke ndilo jaribio halisi.
Ugawaji wa majukumu unaweza kuchukua dakika chache kuanza kutumika; ikiwa simu ya kwanza itashindwa na
hitilafu ya uidhinishaji, subiri kisha ujaribu tena.

---

## 8. Hatua ya 5: Thibitisha na uendeshe

Tumia **amri za kusoma pekee** kuona jinsi Foundry ilivyomweka wakala wako. Foundry hudhibiti hizi
rasilimali, kwa hivyo zichunguze tu, usizibadilishe.

Zana tatu za Kubernetes (`az aks get-credentials`, `kubelogin` na `kubectl`) lazima zote zitumie
faili **ileile ya kubeconfig**. . Somo hili hutumia faili maalum ili amri zisiweze kubadilisha miktadha ya klasta yako
mingine, na huweka `KUBECONFIG` ili kila zana iweze kuipata. Kigezo cha mazingira
hudumu tu kwa ganda la sasa, kwa hivyo tekeleza amri hizi zote katika kipindi kimoja.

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
`foundry-router` inapaswa kuwa na IP ya kisawazisha mzigo (si `<pending>`) na podi yake inapaswa
kuwa `Ready`. Folda ya `.azure/` hupuuzwa na git, kwa hivyo kubeconfig haiishii kwenye commit.

Soma kumbukumbu za wakala wenyewe kupitia Foundry, ukitumia kitambulisho cha kipindi kilichochapishwa na `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Kwenye AKS, uangalizi una tabaka mbili. Foundry huhifadhi **ufuatiliaji wa miito kwenye upande wa huduma** kwenye rasilimali ya
Application Insights iliyounganishwa na mradi wako. **Wewe** unawajibika kwa afya ya nodi,
Kubernetes, mtandao, sajili na hifadhi, pamoja na mkusanyaji wowote wa OpenTelemetry unaoendesha.

**Utatuzi wa matatizo**

| Dalili | Kagua |
|---|---|
| `azd provision` au usakinishaji wa kiendelezi unakwama kwa muda | Sheria za trafiki zinazotoka kwa kiendelezi cha AKS na vituo vya mwisho vya Microsoft Container Registry |
| `azd provision` inashindwa kwa hitilafu ya ruhusa | Unahitaji Owner, au Contributor pamoja na Role Based Access Control Administrator. Vinginevyo, mwombe msimamizi [aandae rasilimali mwenyewe](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke inashindwa kwa hitilafu ya uidhinishaji wa modeli | Jukumu limewekwa kwa **mkuu wa usalama wa instance ya wakala** na wigo wake umewekwa kwa **akaunti inayopangisha modeli**; subiri uenezaji ukamilike |
| Bado hakuna `instance_identity.principal_id` hadi sasa | Upelekaji haujakamilika. Subiri, kisha tekeleza tena `azd ai agent show --output json` na `azd ai agent doctor` |
| Foundry haiwezi kufikia klasta | `foundry-router` ina IP ya kisawazisha mzigo, sheria ya kuingia inalingana nayo, na eneo halipo kwenye orodha ya matatizo yanayojulikana |
| Mpangilio wa AKS hautambuliki na `azd` | Umeweka `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` katika **hilo** ganda, na `microsoft.foundry` kiendelezi chako kinaunga mkono BYO AKS (sampuli rasmi inabainisha kuwa kifurushi cha kawaida huenda bado hakijajumuisha uwezo wa toleo la majaribio) |
| `kubectl` inaonyesha klasta isiyo sahihi au kukuomba uingie | `KUBECONFIG` inaelekeza kwenye faili la somo **katika ganda hili**. Tekeleza `kubectl config current-context`, kisha tekeleza `kubelogin convert-kubeconfig -l azurecli` tena |

Tazama mwongozo rasmi wa
[utatuzi wa matatizo](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
kwa uchunguzi wa kina zaidi.

Kwa milango ya tathmini ya maombi ya mabadiliko, majaribio ya msingi na uendelezaji wa matoleo ya wakala kwa hatua, tazama
[Somo la 13: CI/CD kwa Mawakala](../lesson-13-agent-cicd/README.md).

Kwa milango ya tathmini ya maombi ya mabadiliko, majaribio ya msingi na uendelezaji wa matoleo ya wakala kwa hatua, tazama
[Somo la 13: CI/CD kwa Mawakala](../lesson-13-agent-cicd/README.md).

---

## 9. Safisha

Nodi za AKS, sajili, hifadhi na upelekaji wa modeli huendelea kugharimu pesa hadi uzifute
rasilimali hizo. Ukimaliza, fuata utaratibu ulioidhinishwa na shirika lako, kwa mfano kufuta
kikundi cha rasilimali kilicho na rasilimali za Foundry:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Futa klasta ya AKS kando ikiwa uliiunda kwa ajili ya somo hili, na uondoe
kubeconfig ya ndani ili kusiwe na kitambulisho cha klasta kinachosalia. Usifute rasilimali usizomiliki.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Jaribu sehemu za nje ya mtandao

Kutoka kwenye mzizi wa hazina:

```bash
python -m unittest -v tests.test_aks_hosting
```

Majaribio hukagua kila sharti la ukaguzi wa awali (na kuhakikisha kila moja linaweza kushindwa), pamoja na tahajia za mali za Azure CLI na
ARM REST, kwamba ripoti haichapishi kamwe vitambulisho vya rasilimali, na masharti yasiyobadilika ya manifest
(huunganisha AKS, hupeleka kontena, hakuna `codeConfiguration`), na kwamba wakala huanza na kujibu
`/readiness` ndani ya mchakato. CI pia huendesha `azd ai agent doctor --local-only` kwenye manifest.

---

## Mazoezi ya vitendo

1. **Tambua kosa.** Hifadhi matokeo ya `az aks show` kwa klasta ya majaribio na uendeshe ukaguzi wa awali.
   Rekebisha kila ukaguzi uliofeli, au eleza kwa nini huwezi kuubadilisha kwenye klasta iliyopo.
2. **Chagua mpangishaji.** Kwa (a) onyesho la hackathon, (b) benki ambayo sera yake inahitaji kompyuta yote iwe ndani ya
   Kubernetes ya usajili wake yenyewe, na (c) timu isiyo na utaalamu wa Kubernetes, amua kati ya
   upangishaji unaosimamiwa na Foundry na klasta yako ya AKS, kisha utoe sababu.
3. **Soma manifest.** Katika `azure.yaml`, tafuta mstari unaoamua mahali wakala anapoendeshwa. Nini
   hutokea kwa hiyo hiyo `azure.yaml` ukiifuta?
4. **Fuatilia utambulisho.** Kwa kila hatua (kuvuta picha, kuhifadhi nakala ya kipindi, kuita modeli, kusakinisha kiendelezi cha
   Foundry), taja utambulisho unaotekeleza hatua hiyo.
5. **Badilisha wakala wa Somo la 4.** Unahitaji kubadilisha nini katika `azure.yaml` ya Somo la 4 ili kupeleka
   wakala wake kwenye AKS, na ni vipengele vipi vya Somo la 4 utakavyopoteza?

---

## Rasilimali

- [Wakala anayopangishwa kwenye klasta yako ya AKS (toleo la majaribio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Mwongozo wa haraka: Peleka wakala anayopangishwa kwenye AKS (toleo la majaribio)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Masharti ya awali na mahitaji ya AKS (toleo la majaribio)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Usanifu na rasilimali (toleo la majaribio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Upatikanaji wa vipengele na vikwazo (toleo la majaribio)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Sanidi sheria za mtandao na ngome kwa BYO-AKS (toleo la majaribio)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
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