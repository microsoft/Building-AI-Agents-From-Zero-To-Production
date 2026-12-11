# Aralin 8: Mga Hosted Agent sa Sarili Mong AKS Cluster (Preview)

Sa [Aralin 4](../lesson-4-agentdeployment/README.md) nag-deploy ka ng hosted agent at pinatakbo ito ng Microsoft
Foundry para sa iyo. Sa [Aralin 5](../lesson-5-hosted-agents-production/README.md) natutuhan mo
kung paano ito pamahalaan. Para sa maraming team, dito na dapat huminto.

May isa pang kinakailangan ang ilang organisasyon: **dapat tumakbo ang mga workload ng agent sa loob ng
hangganan ng Kubernetes na pinapatakbo na nila**, gamit ang sarili nilang networking, mga patakaran, monitoring at
pagpaplano ng kapasidad. Ang feature ng Foundry na **hosted agent sa sarili mong AKS cluster** na tinatawag ding
**dalhin ang sarili mong AKS (BYO AKS)**, ay ginawa para sa ganitong sitwasyon. Tumatakbo ang agent mo sa isang Azure
Kubernetes Service (AKS) cluster na pagmamay-ari mo, at **nananatiling lugar ang Foundry Agent Service kung saan
mo ito dine-deploy, binibigyan ng bersyon at pinapagana**.

> **Preview.** Nasa **pampublikong preview**. ang hosted agent sa sarili mong AKS cluster. Nalalapat ang
> [Mga Karagdagang Tuntunin ng Paggamit para sa Microsoft Azure Previews](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> at maaaring magbago ang mga feature. Inilalarawan din ang sariling sample ng Microsoft bilang *hindi* isang
> template na handa na para sa produksyon. Kailangan din nito ng subscription at rehiyong pinagana para sa
> preview. May bayad ang mga AKS node, model deployment, container registry, storage at telemetry
> **sa Azure**.

> **Ano ang napatunayan sa repositoryong ito.** Saklaw ng mga offline na pagsusuri sa CI, na walang Azure account, ang preflight tool, sample agent,
> manifest at mga pagsubok sa araling ito.
> Binuo nang lokal ang container image: `/readiness` nagbalik ito ng HTTP 200 at pumasa ang health
> check ng Docker. Hindi pa tumatakbo ang workflow na naka-host sa GitHub. Ang mga hakbang para sa
> provisioning, deployment at pag-verify ng cluster ay sumusunod sa Microsoft Learn at sa
> opisyal na sample, ngunit hindi pa ito **naisagawa ng kursong ito mula simula hanggang dulo**: kailangan ng mga ito ng subscription na pinagana para sa preview
> at mga AKS node na may bayad. Partikular na `gpt-5.1` ang deployment gamit ang
> `FoundryChatClient` ang pinili ng kursong ito; ginagamit naman ng opisyal na sample ang `gpt-oss-120b`. Tingnan ang
> [artikulo tungkol sa availability ng feature](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> para malaman ang kasalukuyang status bago ka magplano batay sa isang feature.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Magpasya kung kailan magho-host ng agent sa **sarili mong AKS cluster** sa halip na sa hosting na pinamamahalaan ng Foundry.
- Ipaliwanag **kung sino ang namamahala sa ano** (—Foundry, ikaw at Azure—) at kung aling **mga pagkakakilanlan** ang kasangkot.
- Isa-isahin ang mga limitasyon ng preview **na** nakaaapekto sa disenyo mo bago ka magsimula.
- **Suriin ang isang AKS cluster** batay sa mga nakadokumentong kinakailangan gamit ang mapapatakbong preflight tool.
- Basahin ang isang `azure.yaml` na nag-uugnay ng Foundry project sa isang cluster at nagde-deploy ng **container**
  na hosted agent.
- I-deploy, patakbuhin at subaybayan ang agent, at alamin kung aling mga bahagi ang kailangan mong subaybayan mismo.

---

## Mga Kinakailangan

1. Natapos na ang [Aralin 4](../lesson-4-agentdeployment/README.md) (at alam mo na kung ano ang hosted agent)
   at nabasa mo na ang [Aralin 5](../lesson-5-hosted-agents-production/README.md).
2. Isang Azure subscription at rehiyong **pinagana para sa BYO AKS preview**. Para makagawa ang Foundry ng
   mga sumusuportang pagkakakilanlan at pagtatalaga ng tungkulin, kailangan ng account mo ng **Owner**, o
   **Contributor** kasama ang **Role Based Access Control Administrator**, sa subscription.
   Maaaring i-provision muna ng isang administrator ang mga ito; tingnan ang
   [manu-manong paghahanda ng mga resource](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota para sa isang `gpt-5.1` Global Standard deployment at para sa AKS agent node pool.
4. Mga lokal na tool: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 o mas bago**, Python 3.13,
   `kubectl` at Azure `kubelogin`.
5. Mga extension na ginagamit ng preview:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Para sa mga offline na bahagi ng araling ito (ang preflight tool at mga pagsubok) kailangan mo lang ang mga dependency ng kurso
mula sa root ng repositoryo (`python -m pip install -r requirements.txt`).

---

## 1. Bakit magho-host ng mga agent sa sarili mong AKS cluster?

Isipin ito bilang pagpili kung **saan tatakbo ang compute**. Mananatiling pareho ang code ng agent, ang Responses protocol at
ang paraan ng pagtawag mo sa agent. Nagbabago lang kung sino ang may-ari ng mga makinang nasa ilalim nito.

| Piliin ang... | Kailan |
|---|---|
| **Hosting na pinamamahalaan ng Foundry** (Mga Aralin 4 at 5) | Kung gusto mo ng pinakamakaunting gawaing pang-operasyon. Pinapatakbo ng Microsoft ang imprastraktura ng hosting. Ito ang default at may pinakamaraming feature. |
| **Sarili mong AKS cluster** (araling ito) | Kung hinihingi ng patakaran na tumakbo ang mga workload sa hangganan ng Kubernetes mo; mayroon ka nang pamamahala, networking, monitoring at mga kasanayan sa kapasidad para sa AKS; o kailangan mo ng networking, mga pagkakakilanlan, storage at registry para sa agent compute na pinamamahalaan ng customer. |

Pinaghahatian ang **responsibilidad**:

| Pinamamahalaan ng Microsoft | Pinamamahalaan mo |
|---|---|
| Foundry Agent Service at mga API nito | Ang AKS cluster, mga node pool, bersyon ng Kubernetes at mga node image |
| Pag-deploy at pag-update ng mga component ng Foundry na naka-install sa cluster mo | Mga virtual network, DNS, ruta, firewall at pribadong endpoint |
| Orkestra ng agent at pagruruta ng mga authenticated na invocation | Mga managed identity, pagtatalaga ng tungkulin, storage at Azure Container Registry |
| Kalusugan ng serbisyo ng Foundry | Code ng agent, container image, kapasidad ng cluster at sarili mong monitoring |

> **Mahalagang punto:** Inililipat ng BYO AKS ang **mga operasyong** ikaw ang bahala. Kung walang sinuman sa team mo ang gustong mag-patch ng mga node
> image at magtakda ng laki ng mga node pool, manatili sa hosting na pinamamahalaan ng Foundry.

---

## 2. Paano ito gumagana

Nananatili ang Foundry bilang **pasukan sa serbisyo**. Tumatakbo ang agent bilang workload ng Kubernetes sa isang
nakalaang, nakahiwalay na node pool sa cluster mo. Ang mga component na ini-install ng Foundry (—isang AKS extension—)
ang nagsasalin ng mga deployment ng agent bilang mga resource ng Kubernetes at nagruruta ng mga request papunta sa mga ito.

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

Pinananatiling magkakahiwalay ng limang pagkakakilanlan ang mga responsibilidad. Makakatipid ka ng maraming oras sa
pag-debug kapag alam mo kung alin ang alin:

| Pagkakakilanlan | Layunin |
|---|---|
| **Ikaw (ang operator)** | Gumagawa ng configuration ng hosting at nagde-deploy ng mga agent. Hindi ito ginagamit ng tumatakbong agent. |
| **Managed identity ng hosting** | Ginagamit ito ng Foundry para i-install at pamahalaan ang mga component ng Foundry sa cluster mo. |
| **Managed identity ng workload** | Ginagamit ito ng mga workload ng agent para ma-access ang storage ng snapshot ng session. |
| **AKS kubelet identity** | Ina-authenticate nito ang node kapag kumukuha ito ng agent image mo mula sa Azure Container Registry. Hindi kinukuha ng container ng agent ang sarili nitong image. |
| **Pagkakakilanlan ng instance ng agent** | Ito ang pagkakakilanlan ng mismong naka-deploy na agent. Kailangan nito ng access sa **model mo**. |

Sinususpinde at ipinagpapatuloy ang mga session ng agent sa pamamagitan ng pag-archive ng home directory ng bawat session sa isang
storage account **na pagmamay-ari mo**. Pinamamahalaan ng Microsoft ang laman nito, na maaaring magbago o mabura
nang walang abiso. Ituring itong estado ng platform, hindi lugar para sa sarili mong data.

Basahin ang buong [artikulo tungkol sa arkitektura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
para sa mga daloy ng network, panloob na TLS at pangangasiwa ng certificate.

---

## 3. Suriin ang mga limitasyon bago ka magsimula

Magkapareho ang paggana ng maraming feature ng hosted agent sa dalawang opsyon sa hosting, pero hindi lahat. Magplano
batay sa mga pagkakaibang ito (ayon sa status noong preview ng Disyembre 2026; tiyaking muling tingnan ang
[artikulo tungkol sa availability ng feature](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Hindi sinusuportahan sa preview:**

- **Pag-deploy mula sa source code.** Ang `azure.yaml` sa Aralin 4 ay gumagamit ng `codeConfiguration`. Sa AKS,
  kailangan mong magbigay ng **container image** sa halip; kaya may sarili itong
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direktang pag-publish sa Microsoft 365 Copilot at Teams.
- Mga compute command ng session at mga naka-expose na session port.
- Pamamahala ng Azure Policy para sa egress, mga snapshot ng startup memory at pribadong skill catalog.
- Ang **Microsoft Copilot harness**. ay runtime para sa mga prompt agent ((tingnan ang
  [Aralin 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ), kaya hindi ito naaangkop dito.

**Available, ngunit may mga pagkakaiba:**

- Nakadepende ang mga magkakasabay na session sa **kapasidad ng node pool mo**, at hindi sa nakapirming limitasyon ng platform.
- Available ang patakaran sa network egress, maliban sa mga header na nakabatay sa secret.
- Gumagana ang Terraform bilang **standalone** na Terraform, pero hindi sa pamamagitan ng `azd`.
- Gumagana ang mga third-party registry ((JFrog, Harbor)) gamit ang Kubernetes credential provider na
  ikaw ang nag-i-install sa mga node.

**Kilalang isyu:** Sa Japan West, Poland Central, Switzerland West, UK West at West Central US,
dumaraan sa **pampublikong** network ang trapiko mula Foundry papunta sa cluster mo, kahit may sarili kang virtual
network.

---

## 4. Hakbang 1: Suriin ang cluster mo

Mabibigo nang huli at dahan-dahan ang cluster na halos tama na. Nangangailangan ang preview ng mga partikular na setting, kaya
suriin muna ang mga ito. Kasama sa araling ito ang [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), isang maliit na tool na
nagbabasa sa output ng `az aks show` at nag-uulat kung **PUMASA**, **o**
BUMAGSAK **ang bawat nakadokumentong kinakailangan, o kung MAY BABALA**.

| Bahagi | Kinakailangan |
|---|---|
| Cluster | AKS **Standard** (at hindi Automatic), Kubernetes **1.31 o mas bago**, managed identity (at hindi service principal) |
| Networking | **Azure CNI Overlay** o **Azure CNI Pod Subnet**, na may **network policy** na pinagana (Hindi pumapasa ang kubenet at Azure CNI Node Subnet) |
| Pagkakakilanlan | **OIDC issuer** at **Workload Identity** ay pinagana |
| Agent pool | Isang nakalaang **User** pool sa **Azure Linux** na may **`KataVmIsolation`**, kahit isang node at node image na `AKSAzureLinux-V3katagen2-202608.14.0` o mas bago, kasama ang label `agents.ai.azure.com/sandbox-node=true` |
| Estado | Iniuulat ng cluster **at** ng agent pool na kapwa `Succeeded` |
| Rehiyon | Nasa **parehong rehiyon** ng Foundry account at nasa parehong subscription ang cluster |

Patakbuhin ito sa cluster mo (read-only ito at tumatawag lang sa `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

O patakbuhin ito sa naka-save na output nang walang anumang access sa Azure:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

Ganito ang hitsura ng cluster na may ilang pagkakamali (sintetikong halimbawa ito):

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

Ang exit code ay `0` kapag walang pumalya, `1` kapag may pumalyang kinakailangan at `2` kapag hindi mabasa ang cluster
para magamit mo ito sa pipeline. Hindi nito kailanman inililimbag ang mga subscription o resource ID.

> **Kailangan ang resultang pumasa, pero hindi ito sapat.** Hindi sinusuri ng tool ang networking at
> mga panuntunan ng firewall, pahintulot, quota o kung pinagana ang preview.

Wala ka bang katugmang cluster? May
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
kasamang `provision_aks` script ang opisyal na sample repository na gumagawa ng isa ((Azure CNI Overlay, OIDC, Workload Identity
at Kata sandbox pool)). Patakbuhin ito nang isang beses nang walang `-Apply` para masuri muna ang plano, saka patakbuhin ang
preflight sa resultang cluster.

---

## 5. Hakbang 2: Planuhin ang networking at mga pahintulot

Kailangang maabot ng Foundry ang cluster mo, at kailangang maabot ng mga agent mo ang mga dependency ng mga ito. Suriin ang
[mga panuntunan sa network at firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**bago** ka mag-provision. Ito ang mga puntong kadalasang mahalaga:

- **Papasok.** Ina-access ng Foundry ang `foundry-router` serbisyo sa cluster. Para sa pribadong
  networking, payagan ang TCP 443 mula sa Foundry delegated subnet (na may `/27` subnet na ganito kalaki o mas malaki
  na nakatalaga sa `Microsoft.App/environments`) internal load balancer nito. Kung hindi gumagamit ang Foundry
  account mo ng private virtual network injection (at kung nasa isa ito sa mga rehiyon na may kilalang isyu sa ibaba,),
  gumagamit ang Foundry ng **pampublikong** load balancer sa halip: payagan ang TCP 443 papunta sa IP nito mula sa
  `AzureMachineLearning` service tag (`AzureCloud` sa East US 2 at Sweden Central), at huwag
  maglagay sa harap nito ng proxy o web application firewall na nagtatapos ng TLS.
- **Palabas.** Payagan ang AKS extension, Microsoft Container Registry, Microsoft Entra ID,
  registry mo, storage ng snapshot ng session, telemetry at mga endpoint ng Foundry. Huwag maglapat ng
  TLS inspection sa AKS control plane, Microsoft Container Registry o pag-sign in sa Entra.
- **Maaaring mag-time out ang provisioning o mga update ng extension kapag hinarangan ang mga endpoint na ito**, kaya ang
  natigil na `azd provision` ay madalas na senyales ng problema sa firewall.

---

## 6. Hakbang 3: Basahin ang agent at manifest

Sadyang maliit ang sample para ang **hosting** ang maging aralin, hindi ang agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ay karaniwang Microsoft Agent Framework agent na inihahain ng
`ResponsesHostServer`, gaya na gaya ng Aralin 4. Ang nag-iisang idinagdag ay isang tool,
`describe_runtime`, na nag-uulat ng mga detalye tungkol sa prosesong sumasagot ((host name, bersyon ng Python
at kung naroon ang mga variable ng serbisyo ng Kubernetes)). Inuutusan ng mga tagubilin ang modelo na mag-ulat
lamang ang ibinabalik ng tool, kaya hindi kailanman *nag-aangking* tumatakbo sa AKS nang walang ebidensya.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** binubuo ang image. Kailangang makinig ang image ng hosted agent
sa port **8088** at sumagot ng `/readiness`, gaya ng ginagawa ng Lesson 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** dito lumilitaw ang BYO AKS. Mahalaga ang tatlong bahagi:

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

- `agentHosting.clusterResourceId` tinutukoy `azd` kung saang cluster ikokonekta ang Foundry project.
  Kung wala ito, `azd` ay hindi gagawa ng koneksyong iyon. (Kung gagawin mo ang Foundry resource sa
  Azure portal at pipiliin ang **Connected AKS cluster**, ikokonekta ito ng portal at maaari mong
  alisin ang block na ito.)
- `docker` gamit ang `remoteBuild: true` nagde-deploy ng **container**. Walang `codeConfiguration`,
  dahil hindi sinusuportahan ang source deployment sa AKS.
- Ang model deployment ay `gpt-5.1`, ang pamantayan ng kurso. Ginagamit ng opisyal na sample ng Microsoft ang
  `gpt-oss-120b` at nagpapalit ito ng mga client library para rito; pareho pa rin ang ginagamit ng sample na ito
  `FoundryChatClient` gaya ng iba pang bahagi ng kurso.

> **Tandaan.** Dapat nasa **iisang rehiyon** at iisang
> subscription ang Foundry account at ang AKS cluster. Itakda ang `AZURE_LOCATION` sa rehiyon ng cluster.

---

## 7. Hakbang 4: Maglaan at mag-deploy

Patakbuhin ang mga ito mula sa `lesson-8-hosted-agents-on-aks`. Lumilikha ang mga ito ng mga resource na may bayad. Palitan ang
mga placeholder ng sarili mong value at **huwag kailanman i-commit ang mga ito**; `azd` nag-iimbak ng mga value ng environment sa
isang folder na hindi sinusubaybayan ng git `.azure/` .

**1. I-enable ang preview sa shell kung saan tumatakbo ang `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Gumawa ng environment at ituro ito sa iyong cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Maglaan ng Foundry (account, project, model at koneksyon sa AKS), saka i-deploy ang agent:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Magpatuloy kapag naglalaman ang JSON ng `instance_identity.principal_id`. Iyon ang **instance ng agent
identity** mula sa Hakbang 2.

**4. Bigyan ng access sa model ang agent.** Hindi itinatalaga ng extension ang role na ito para sa iyo. Gamitin ang
principal ng **instance ng agent** , hindi ang hosting o workload identity, at itakda ang saklaw nito sa
Foundry account na nagho-host ng model deployment:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Suriin kung handa na at makipag-usap sa agent:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Dapat kasama sa ikalawang sagot ang `ORCHID`, na nagpapakitang napanatili ng Foundry session ang
pag-uusap. Hindi sinusubok ng `azd ai agent doctor` ang mga model call, kaya ang invoke ang tunay na pagsubok.
Maaaring abutin ng ilang minuto bago magkabisa ang mga role assignment; kung mabigo ang unang call dahil sa
error sa pahintulot, maghintay at subukang muli.

---

## 8. Hakbang 5: Beripikahin at patakbuhin

Gumamit ng mga command na **read-only** para makita kung paano inilagay ng Foundry ang iyong agent. Pinamamahalaan ng Foundry ang mga
resource na ito, kaya tingnan lamang ang mga ito at huwag baguhin.

Ang tatlong Kubernetes tool (`az aks get-credentials`, `kubelogin` at `kubectl`) ay dapat gumamit ng
iisang **kubeconfig file**. Gumagamit ang araling ito ng nakatalagang file para hindi mabago ng mga command ang
mga context ng iba mo pang cluster, at itinatakda ang `KUBECONFIG` para makita ito ng bawat tool. Tumatagal lamang ang variable ng environment
hanggang sa matapos ang kasalukuyang shell, kaya patakbuhin ang lahat ng command na ito sa iisang session.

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

Sa listahan ng namespace, hanapin ang `foundry-system` at ang namespace ng iyong project. Dapat may load balancer IP ang
`foundry-router` serbisyo (sa halip na `<pending>`) at dapat
ay `Ready`. Hindi sinusubaybayan ng git ang `.azure/` folder, kaya hindi maisasama sa commit ang kubeconfig.

Basahin ang sarili mismong log ng agent sa pamamagitan ng Foundry, gamit ang session ID na inilimbag ng `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Sa AKS, may dalawang antas ang observability. Itinatala ng Foundry ang **mga trace ng invocation sa panig ng serbisyo** sa
resource ng Application Insights na nakakonekta sa iyong project. **Ikaw ang** may pananagutan sa kalusugan ng node,
Kubernetes, network, registry at storage, pati na rin ng anumang OpenTelemetry collector na pinapatakbo mo.

**Pag-troubleshoot**

| Sintomas | Suriin |
|---|---|
| `azd provision` nag-time out ang pag-install ng | mga panuntunan sa papalabas na koneksyon para sa AKS extension at mga endpoint ng Microsoft Container Registry |
| `azd provision` nabigo dahil sa error sa pahintulot | Kailangan mo ng Owner, o Contributor kasama ng Role Based Access Control Administrator. Kung hindi, hilingin sa administrator na [ihanda nang mano-mano ang mga resource](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Nabigo ang Invoke dahil sa error sa pahintulot ng model | Nasa **principal ng instance ng agent** ang role at nakatakda ang saklaw nito sa **account na nagho-host ng model**; maghintay na magkabisa ito |
| Wala pang `instance_identity.principal_id` sa ngayon | Hindi pa tapos ang deployment. Maghintay, saka patakbuhin muli ang `azd ai agent show --output json` at `azd ai agent doctor` |
| Hindi maabot ng Foundry ang cluster | `foundry-router` ay may load balancer IP, tumutugma rito ang inbound rule, at wala ang rehiyon sa listahan ng mga kilalang isyu |
| Hindi kinikilala ng `azd` | ang setting ng AKS `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` Itinakda mo ang **sa** shell na iyon, at sinusuportahan ng iyong `microsoft.foundry` extension ang BYO AKS (binabanggit sa opisyal na sample na maaaring hindi pa kasama sa karaniwang bundle ang preview capability) |
| `kubectl` ang maling cluster o hinihiling sa iyo na mag-sign in | `KUBECONFIG` nakatuon sa file ng araling ito **sa shell na ito**. Patakbuhin ang `kubectl config current-context`, saka patakbuhin muli ang `kubelogin convert-kubeconfig -l azurecli` ulit |

Tingnan ang opisyal na
[gabay sa pag-troubleshoot](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
para sa mas malalim na pagsusuri.

Para sa mga gate ng pagsusuri ng pull request, smoke test at unti-unting pag-promote ng mga bersyon ng agent, tingnan ang
[Aralin 13: CI/CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

Para sa mga gate ng pagsusuri ng pull request, smoke test at unti-unting pag-promote ng mga bersyon ng agent, tingnan ang
[Aralin 13: CI/CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

---

## 9. Maglinis

Patuloy na nagkakaroon ng gastos ang mga AKS node, registry, storage at model deployment hanggang sa tanggalin mo
ang mga ito. Kapag tapos ka na, sundin ang prosesong inaprubahan ng organisasyon mo, halimbawa, tanggalin ang
resource group na naglalaman ng mga Foundry resource:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Hiwalay na tanggalin ang AKS cluster kung ginawa mo ito para sa araling ito, at alisin ang lokal na
kubeconfig para walang maiwang kredensyal ng cluster. Huwag magtanggal ng mga resource na hindi pag-aari mo.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Subukan ang mga bahaging hindi nangangailangan ng koneksyon

Mula sa root ng repository:

```bash
python -m unittest -v tests.test_aks_hosting
```

Sinusuri ng mga test ang bawat kinakailangan sa preflight (at kung maaaring mabigo ang bawat isa), ang mga spelling ng property ng Azure CLI at
ARM REST, na hindi kailanman inililimbag ng ulat ang mga resource ID, ang mga invariant ng manifest
(na kumokonekta sa AKS at nagde-deploy ng container, walang `codeConfiguration`), at na nagsisimula at sumasagot ang agent
`/readiness` habang nasa proseso. Pinapatakbo rin ng CI ang `azd ai agent doctor --local-only` sa manifest.

---

## Mga praktikal na ehersisyo

1. **Hanapin ang pagkakamali.** I-save ang output ng `az aks show` para sa isang test cluster at patakbuhin ang preflight.
   Ayusin ang bawat pumalyang pagsusuri, o ipaliwanag kung bakit hindi mo ito mababago sa kasalukuyang cluster.
2. **Pumili ng host.** Para sa (a) isang demo sa hackathon, (b) isang bangko na nangangailangan sa patakaran nito na nasa loob ng
   sarili nitong subscription ang lahat ng compute sa Kubernetes, at (c) isang pangkat na walang kadalubhasaan sa Kubernetes, magpasya sa pagitan ng
   hosting na pinamamahalaan ng Foundry at sarili mong AKS cluster, at ipaliwanag ang dahilan.
3. **Basahin ang manifest.** Sa `azure.yaml`, hanapin ang linyang nagpapasya kung saan tatakbo ang agent. Ano ang
   mangyayari sa kaparehong `azure.yaml` kung tatanggalin mo ito?
4. **Itugma ang mga identity.** Para sa bawat hakbang (pagkuha ng image, snapshot ng session, model call, pag-install ng
   Foundry extension), tukuyin kung aling identity ang nagsasagawa nito.
5. **I-convert ang isang agent ng Lesson 4.** Ano ang kailangan mong baguhin sa `azure.yaml` ng Lesson 4 para i-deploy
   ang agent nito sa AKS, at aling mga feature ng Lesson 4 ang mawawala sa iyo?

---

## Mga resource

- [Hosted agent sa sarili mong AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Gabay sa pagsisimula: Mag-deploy ng hosted agent sa AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Mga kinakailangan at requirement para sa AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkitektura at mga resource (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Pagiging available at mga limitasyon ng feature (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [I-configure ang mga panuntunan ng network at firewall para sa BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Manu-manong ihanda ang mga resource para sa mga hosted agent sa sarili mong AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Mag-troubleshoot ng mga hosted agent sa sarili mong AKS cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Opisyal na sample: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Mga hosted agent sa Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentasyon ng Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Pagtatanggi**:
Ang dokumentong ito ay isinalin gamit ang serbisyo ng AI translation na [Co-op Translator](https://github.com/Azure/co-op-translator). Bagama't nagsusumikap kami para sa katumpakan, pakatandaan na ang awtomatikong pagsasalin ay maaaring maglaman ng mga pagkakamali o hindi pagkakatugma. Ang orihinal na dokumento sa orihinal nitong wika ang dapat ituring na pangunahing sanggunian. Para sa mahahalagang impormasyon, inirerekomenda ang propesyonal na pagsasalin ng tao. Hindi kami mananagot sa anumang maling pagkakaintindi o maling interpretasyon na nagmula sa paggamit ng pagsasaling ito.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->