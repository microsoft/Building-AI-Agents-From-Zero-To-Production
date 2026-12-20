# Aralin 8: Mga Hosted Agent sa Sarili Mong AKS Cluster (Preview)

Sa [Aralin 4](../lesson-4-agentdeployment/README.md) nag-deploy ka ng hosted agent at pinatakbo ito ng Microsoft
Foundry para sa iyo. Sa [Aralin 5](../lesson-5-hosted-agents-production/README.md) natutuhan mo kung paano ito pamahalaan. Para sa maraming team, dito na dapat huminto.
May isa pang kinakailangan ang ilang team:

May isa pang kinakailangan ang ilang organisasyon: **dapat tumakbo ang mga workload ng
agent sa hangganan ng Kubernetes na pinapatakbo na nila**, gamit ang sarili nilang networking, mga patakaran, monitoring at
pagpaplano ng kapasidad. Idinisenyo ang feature ng Foundry na **hosted agent sa sarili mong AKS cluster** na tinatawag ding
**dalhin ang sarili mong AKS (BYO AKS)**, para sa ganitong kaso. Tumatakbo ang agent mo sa isang
Azure Kubernetes Service (AKS) cluster na pag-aari mo, at **nananatiling lugar ang Foundry Agent Service kung saan
mo ito ide-deploy, bibigyan ng bersyon at tatawagin**.

> **Preview.** Nasa **pampublikong preview**. ang Hosted agent sa sarili mong AKS cluster. Nalalapat ang
> [Mga Karagdagang Tuntunin sa Paggamit para sa Mga Preview ng Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; maaaring magbago ang mga feature, at inilalarawan ang sariling sample ng Microsoft bilang *hindi* isang
> template na handa na para sa produksyon. Kailangan din nito ng subscription at rehiyong pinagana para sa
> preview. May mga singil sa Azure ang mga AKS node, model deployment, container registry, storage at telemetry
> **May bayarin sa Azure**.

> **Mga napatutunayan sa repositoryong ito.** Saklaw ng mga offline na pagsusuri ng CI ang preflight tool, sample agent,
> manifest at mga pagsubok sa araling ito, nang walang Azure account.
> Binuo nang lokal ang container image: `/readiness` nagbalik ng HTTP 200 at pumasa ang Docker health
> check. Hindi pa tumatakbo ang workflow na naka-host sa GitHub. Ang mga hakbang sa
> paglalaan, deployment at pag-verify ng cluster ay sumusunod sa Microsoft Learn at sa
> opisyal na sample, pero hindi pa **naisagawa ng kursong ito ang mga ito mula simula hanggang dulo**: kailangan ng mga ito ng subscription na pinagana para sa preview
> at mga AKS node na may bayad. Partikular na, ang `gpt-5.1` deployment gamit ang
> `FoundryChatClient` ang pinili ng kursong ito; ginagamit naman ng opisyal na sample ang `gpt-oss-120b`. Tingnan ang
> [artikulo tungkol sa availability ng feature](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> para sa kasalukuyang status bago magplano batay sa feature na ito.

## Mga Layunin sa Pagkatuto

Sa pagtatapos ng araling ito, magagawa mong:

- Magpasya kung kailan magho-host ng agent sa **sarili mong AKS cluster** sa halip na sa hosting na pinamamahalaan ng Foundry.
- Ipaliwanag **kung sino ang nagpapatakbo sa bawat bahagi** (Foundry, ikaw at Azure) at kung aling mga **pagkakakilanlan** ang kasangkot.
- Ilista ang mga limitasyon ng preview **mga limitasyon** na nakaaapekto sa disenyo mo bago ka magsimula.
- **Suriin ang isang AKS cluster** batay sa mga nakatalang kinakailangan gamit ang preflight tool na maaaring patakbuhin.
- Basahin ang isang `azure.yaml` na nag-uugnay ng Foundry project sa isang cluster at nagde-deploy ng **container**
  hosted agent.
- I-deploy, tawagin at subaybayan ang agent, at alamin kung aling mga bahagi ang kailangan mong subaybayan mismo.

---

## Mga Kinakailangan Bago Magsimula

1. Nakumpleto na ang [Aralin 4](../lesson-4-agentdeployment/README.md) (at alam mo na kung ano ang hosted agent)
   at nabasa mo na ang [Aralin 5](../lesson-5-hosted-agents-production/README.md).
2. Isang Azure subscription at rehiyon na **pinagana para sa preview ng BYO AKS**. Para makagawa ang Foundry ng
   mga sumusuportang pagkakakilanlan at pagtatalaga ng tungkulin nito, kailangan ng account mo ng **Owner**, o
   **Contributor** kasama ang **Role Based Access Control Administrator**, sa subscription.
   Maaaring paunang maglaan ng mga ito ang isang administrator; tingnan ang
   [manu-manong paghahanda ng mga resource](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Quota para sa isang `gpt-5.1` Global Standard deployment at para sa AKS agent node pool.
4. Mga lokal na tool: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 o mas bago**, Python 3.13,
   `kubectl` at Azure `kubelogin`.
5. Ang mga extension na ginagamit ng preview:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Para sa mga offline na bahagi ng araling ito (ang preflight tool at mga pagsubok) ang mga dependency lang ng kurso ang kailangan mo
mula sa root ng repositoryo (`python -m pip install -r requirements.txt`).

---

## 1. Bakit magho-host ng mga agent sa sarili mong AKS cluster?

Isipin ito bilang pagpili kung **saan tatakbo ang compute**. Nananatiling pareho ang code ng agent, ang Responses protocol at
ang paraan ng pagtawag mo sa agent. Nagbabago lang ang may-ari ng mga makinang nasa ilalim nito.

| Piliin ang... | Kailan |
|---|---|
| **Hosting na pinamamahalaan ng Foundry** (Mga Aralin 4 at 5) | Gusto mo ng pinakamaliit na gawaing operasyonal. Pinapatakbo ng Microsoft ang imprastraktura ng hosting. Ito ang default at may pinakamaraming feature. |
| **Sarili mong AKS cluster** (araling ito) | Inaatas ng patakaran na tumakbo ang mga workload sa hangganan ng Kubernetes mo; mayroon ka nang mga kasanayan sa pamamahala, networking, monitoring at kapasidad para sa AKS; o kailangan mo ng networking, mga pagkakakilanlan, storage at registry na pinamamahalaan ng customer para sa compute ng agent. |

Ang responsibilidad ay **pinaghahatian**:

| Pinamamahalaan ng Microsoft | Pinamamahalaan mo |
|---|---|
| Foundry Agent Service at mga API nito | Ang AKS cluster, mga node pool, bersyon ng Kubernetes at mga node image |
| Pag-deploy at pag-update ng mga bahagi ng Foundry na inilagay sa cluster mo | Mga virtual network, DNS, ruta, firewall at pribadong endpoint |
| Orkestrasyon ng agent at pagruruta ng mga napatunayang tawag | Mga managed identity, pagtatalaga ng tungkulin, storage at Azure Container Registry |
| Kalusugan ng serbisyo ng Foundry | Code ng agent, mga container image, kapasidad ng cluster at sarili mong monitoring |

> **Pangunahing punto:** Inililipat ng BYO AKS ang **mga operasyong pamamahala** sa iyo. Kung walang sinuman sa team mo ang gustong mag-patch ng mga node
> image at magtakda ng laki ng mga node pool, manatili sa hosting na pinamamahalaan ng Foundry.

---

## 2. Paano ito gumagana

Nananatili ang Foundry bilang **pasukan ng serbisyo**. Tumatakbo ang agent bilang Kubernetes workload sa isang
nakalaan at naka-sandbox na node pool sa cluster mo. Ang mga bahaging inilalagay ng Foundry (isang AKS extension)
ang nagsasalin ng mga deployment ng agent tungo sa mga resource ng Kubernetes at nagruruta ng mga kahilingan papunta sa mga ito.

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

Pinaghihiwalay ng limang pagkakakilanlan ang mga responsibilidad. Kung alam mo kung alin ang alin, makatitipid ka ng maraming oras sa
pag-debug:

| Pagkakakilanlan | Layunin |
|---|---|
| **Ikaw (ang operator)** | Gumagawa ng configuration ng hosting at nagde-deploy ng mga agent. Hindi ito ginagamit ng agent habang tumatakbo. |
| **Managed identity ng hosting** | Ginagamit ito ng Foundry para i-install at pamahalaan ang mga bahagi ng Foundry sa cluster mo. |
| **Managed identity ng workload** | Ginagamit ng mga workload ng agent para ma-access ang storage ng snapshot ng session. |
| **AKS kubelet identity** | Nagpapatunay sa node kapag kinukuha nito ang image ng agent mo mula sa Azure Container Registry. Hindi kinukuha ng container ng agent ang sarili nitong image. |
| **Pagkakakilanlan ng instance ng agent** | Pagkakakilanlan ito ng mismong naka-deploy na agent. Kailangan nito ng access sa **modelo mo**. |

Sinususpinde at ipinagpapatuloy ang mga session ng agent sa pamamagitan ng pag-archive ng home directory ng bawat session sa isang
storage account **na pag-aari mo**. Pinamamahalaan ng Microsoft ang nilalaman nito, na maaaring baguhin o burahin
nang walang abiso. Ituring ito bilang state ng platform, hindi bilang imbakan ng sarili mong data.

Basahin ang buong [artikulo tungkol sa arkitektura](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
para sa mga daloy ng network, panloob na TLS at pangangasiwa ng certificate.

---

## 3. Suriin ang mga limitasyon bago ka magsimula

Pareho ang paggana ng maraming feature ng hosted agent sa dalawang opsyon ng hosting, pero hindi lahat. Magplano
batay sa mga pagkakaibang ito (ayon sa status ng preview noong Disyembre 2026; palaging suriin muli ang
[artikulo tungkol sa availability ng feature](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**Hindi sinusuportahan sa preview:**

- **Mag-deploy mula sa source code.** Ginagamit ng `azure.yaml` sa Aralin 4 ang `codeConfiguration`. Sa AKS, kailangan mong
  magbigay ng **container image** sa halip, kaya may sarili ring
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direktang pag-publish sa Microsoft 365 Copilot at Teams.
- Mga command ng compute ng session at mga inilalantad na port ng session.
- Pamamahala ng Azure Policy para sa egress, mga snapshot ng memorya sa startup at pribadong skill catalog.
- Ang **Microsoft Copilot harness**. ay runtime para sa mga prompt agent (tingnan ang
  [Aralin 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  kaya hindi ito naaangkop dito.

**Available, pero may mga pagkakaiba:**

- Nakadepende ang mga sabay-sabay na session sa **kapasidad ng node pool mo**, at hindi sa nakapirming limitasyon ng platform.
- Available ang patakaran sa network egress, maliban sa mga header na nakabatay sa lihim.
- Gumagana ang Terraform bilang **standalone** Terraform, pero hindi sa pamamagitan ng `azd`.
- Mga registry ng third party (JFrog, Harbor) na gumagana gamit ang Kubernetes credential provider na
  ini-install mo sa mga node.

**Kilalang isyu:** sa Japan West, Poland Central, Switzerland West, UK West at West Central US,
ginagamit ng trapiko mula Foundry papunta sa cluster mo ang **pampublikong** network, kahit may custom na virtual
network.

---

## 4. Hakbang 1: Suriin ang cluster mo

Kung halos tama ang isang cluster, maaari pa rin itong pumalya sa huling bahagi at mabagal ang proseso. Nangangailangan ang preview ng mga partikular na setting, kaya
suriin muna ang mga iyon. Kasama sa araling ito ang [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), isang maliit na tool na
nagbabasa ng output ng `az aks show` at nag-uulat sa bawat nakatalang kinakailangan bilang **PUMASA**, **BUMAGSAK**
o **BABALA**.

| Bahagi | Kinakailangan |
|---|---|
| Cluster | AKS **Standard** (hindi Automatic), Kubernetes **1.31 o mas bago**, managed identity (hindi service principal) |
| Networking | **Azure CNI Overlay** o **Azure CNI Pod Subnet**, na may **patakaran sa network** na pinagana (pumapalya ang kubenet at Azure CNI Node Subnet) |
| Pagkakakilanlan | **OIDC issuer** at **Workload Identity** na pinagana |
| Agent pool | Isang nakalaang **User** pool sa **Azure Linux** na may **`KataVmIsolation`**, kahit isang node, node image na bersyon `AKSAzureLinux-V3katagen2-202608.14.0` o mas bago, at label na `agents.ai.azure.com/sandbox-node=true` |
| Estado | Iniuulat ng cluster **at** ng agent pool ang parehong `Succeeded` |
| Rehiyon | Nasa **parehong rehiyon** ang cluster at Foundry account, at nasa parehong subscription ang mga ito |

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

Ganito ang hitsura ng cluster na may ilang pagkakamali (synthetic na halimbawa ito):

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

Ang exit code ay `0` kapag walang pumalya, `1` kapag may pumalyang kinakailangan at `2` kapag hindi
mabasa ang cluster, kaya magagamit mo ito sa pipeline. Hindi nito kailanman inililimbag ang mga subscription o resource ID.

> **Kailangan ang resultang pasado, pero hindi ito sapat.** Hindi sinusuri ng tool ang networking at
> mga tuntunin ng firewall, pahintulot, quota o pag-enable ng preview.

Wala ka bang compatible na cluster? May
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
kasamang `provision_aks` script ang opisyal na sample repository na gumagawa nito (Azure CNI Overlay, OIDC, Workload Identity
at isang Kata sandbox pool). Patakbuhin ito nang isang beses nang walang `-Apply` para masuri muna ang plano, saka patakbuhin ang
preflight sa resultang iyon.

---

## 5. Hakbang 2: Magplano ng networking at mga pahintulot

Kailangang makaabot ang Foundry sa cluster mo at kailangang maabot ng mga agent mo ang mga dependency ng mga ito. Suriin ang
[mga tuntunin ng network at firewall](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**bago** ka maglaan ng mga resource. Ito ang mga puntong pinakamadalas na mahalaga:

- **Papasok.** Inaabot ng Foundry ang `foundry-router` serbisyo sa cluster. Kung pribado ang
  networking, payagan ang TCP 443 mula sa Foundry delegated subnet (na `/27` subnet na ganito o mas malaki
  na naka-delegate sa `Microsoft.App/environments`) internal load balancer nito. Kung hindi gumagamit ng private virtual network injection ang Foundry
  account mo (at sa mga rehiyong may kilalang isyu sa ibaba),
  sa halip, gumagamit ang Foundry ng **pampublikong** load balancer: payagan ang TCP 443 papunta sa IP nito mula sa
  `AzureMachineLearning` service tag (`AzureCloud` sa East US 2 at Sweden Central), at huwag
  maglagay ng proxy o web application firewall na nagtatapos ng TLS sa harap nito.
- **Palabas.** Payagan ang AKS extension, Microsoft Container Registry, Microsoft Entra ID,
  registry mo, storage ng snapshot ng session, telemetry at mga endpoint ng Foundry mo. Huwag ilapat ang
  pagsisiyasat ng TLS sa AKS control plane, Microsoft Container Registry o pag-sign in sa Entra.
- **Maaaring mag-time out ang paglalaan o mga update ng extension kapag hinarangan ang mga endpoint na ito**, kaya ang
  pagkaantala `azd provision` ay kadalasang problema sa firewall.

---

## 6. Hakbang 3: Basahin ang agent at manifest

Sadyang maliit ang sample para ang **hosting** ang maging aralin, hindi ang agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ay isang karaniwang Microsoft Agent Framework agent na inihahatid ng
`ResponsesHostServer`, katulad na katulad ng nasa Aralin 4. Isang tool lang ang idinagdag,
`describe_runtime`, na nag-uulat ng mga katotohanan tungkol sa prosesong sumasagot sa (hostname, bersyon ng Python
at kung naroon ang mga variable ng serbisyo ng Kubernetes). Inuutusan ng mga tagubilin ang modelo na mag-ulat
ang ibinabalik lang ng tool, kaya hindi kailanman *nag-aangking* tumatakbo sa AKS nang walang ebidensya.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** bubuo ng image. Dapat makinig ang image ng hosted-agent
sa port **8088** at sumagot `/readiness`, gaya ng ginagawa ng Lesson 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** dito lumalabas ang BYO AKS. Mahalaga ang tatlong bahagi:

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

- `agentHosting.clusterResourceId` ang nagsasabi `azd` kung saang cluster ikokonekta ang Foundry project.
  Kung wala ito, `azd` ay hindi gagawa ng koneksyong iyon. (Kung gagawin mo ang Foundry resource sa
  Azure portal at pipiliin ang **Connected AKS cluster**, ikokonekta ito ng portal at maaari mong
  alisin ang block na ito.)
- `docker` kasama ang `remoteBuild: true` nagde-deploy ng **container**. Walang `codeConfiguration`,
  dahil hindi sinusuportahan ang source deployment sa AKS.
- Ang deployment ng modelo ay `gpt-5.1`, ang pamantayan ng kurso. Ginagamit ng opisyal na sample ng Microsoft ang
  `gpt-oss-120b` at nagpapalit ng mga client library para rito; ginagamit ng sample na ito ang kaparehong
  `FoundryChatClient` gaya ng iba pang bahagi ng kurso.

> **Paalala.** Dapat nasa **iisang rehiyon** at iisang
> subscription ang Foundry account at ang AKS cluster. Itakda ang `AZURE_LOCATION` sa rehiyon ng cluster.

---

## 7. Hakbang 4: Maglaan at mag-deploy

Patakbuhin ang mga ito mula sa `lesson-8-hosted-agents-on-aks`. Lumilikha ang mga ito ng mga resource na may bayad. Palitan ang mga
placeholder ng sarili mong mga value at **huwag kailanman i-commit ang mga ito**; `azd` nag-iimbak ng mga value ng environment sa
isang folder na hindi sinusubaybayan ng git `.azure/` .

**1. I-enable ang preview sa shell na nagpapatakbo ng `azd provision`:**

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

Magpatuloy kapag naglalaman ang JSON ng `instance_identity.principal_id`. Iyon ang **pagkakakilanlan ng instance ng agent
mula** sa Hakbang 2.

**4. Bigyan ang agent ng access sa modelo.** Hindi itinatalaga ng extension ang papel na ito para sa iyo. Gamitin ang
principal ng **instance ng agent** , hindi ang pagkakakilanlan ng hosting o workload, at itakda ang saklaw nito sa
Foundry account na nagho-host ng deployment ng modelo:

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
usapan. `azd ai agent doctor` Hindi sinusubok ng ang ang mga tawag sa modelo, kaya ang invoke ang tunay na pagsubok.
Maaaring abutin ng ilang minuto bago magkabisa ang mga role assignment; kung mabigo ang unang tawag dahil sa
error sa pahintulot, maghintay at subukang muli.

---

## 8. Hakbang 5: Beripikahin at patakbuhin

Gumamit ng mga command na **pang-tingin lamang** upang makita kung paano inilagay ng Foundry ang iyong agent. Pinamamahalaan ng Foundry ang mga
resource na ito, kaya tingnan lamang at huwag baguhin ang mga ito.

Ang tatlong Kubernetes tool (`az aks get-credentials`, `kubelogin` at `kubectl`) ay dapat gumamit ng
iisang **kubeconfig file**. Gumagamit ang araling ito ng nakalaang file para hindi mabago ng mga command ang iyong
iba pang konteksto ng cluster, at itinatakda ang `KUBECONFIG` upang makita ito ng bawat tool. Ang variable ng environment
ay para lamang sa kasalukuyang shell, kaya patakbuhin ang lahat ng command na ito sa iisang session.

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
`foundry-router` service (hindi `<pending>`) at dapat
ay `Ready`ang pod nito. Hindi sinusubaybayan ng git ang `.azure/` folder, kaya hindi mapupunta sa commit ang kubeconfig.

Basahin ang sariling log ng agent sa pamamagitan ng Foundry, gamit ang session ID na inilimbag ng `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Sa AKS, may dalawang layer ang observability. Itinatala ng Foundry ang **mga trace ng invocation sa panig ng serbisyo** sa
resource ng Application Insights na konektado sa iyong project. **Ikaw** ang responsable sa kalusugan ng node,
Kubernetes, network, registry at storage, pati na rin ng anumang OpenTelemetry collector na pinapatakbo mo.

**Pag-troubleshoot**

| Sintomas | Suriin |
|---|---|
| `azd provision` o nagtatagal ang pag-install ng extension | Mga papalabas na tuntunin para sa extension ng AKS at mga endpoint ng Microsoft Container Registry |
| `azd provision` nabibigo dahil sa error ng pahintulot | Kailangan mo ng Owner, o Contributor kasama ang Role Based Access Control Administrator. Kung hindi, hilingin sa administrator na [ihanda nang mano-mano ang mga resource](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Nabibigo ang Invoke dahil sa error ng pahintulot sa modelo | Nakatakda ang role sa **principal ng instance ng agent** at ang saklaw nito ay ang **account na nagho-host ng modelo**; maghintay hanggang magkabisa ito |
| Wala pang `instance_identity.principal_id` sa ngayon | Hindi pa tapos ang deployment. Maghintay, pagkatapos ay patakbuhin muli ang `azd ai agent show --output json` at `azd ai agent doctor` |
| Hindi maabot ng Foundry ang cluster | `foundry-router` may load balancer IP ang |
| Hindi nakikilala ng `azd` | ang setting ng AKS `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` Itinakda mo ang **sa** shell na iyon, at sinusuportahan ng iyong `microsoft.foundry` extension ang BYO AKS (binabanggit ng opisyal na sample na maaaring wala pa sa karaniwang bundle ang kakayahang preview) |
| `kubectl` ang maling cluster ang ipinapakita ng | `KUBECONFIG` o hinihiling nitong mag-sign in **Itinuturo ng sa file ng aralin**. sa shell na ito `kubectl config current-context`Patakbuhin ang `kubelogin convert-kubeconfig -l azurecli` , saka patakbuhin muli ang |

Tingnan ang opisyal na
[gabay sa pag-troubleshoot](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
para sa mas malalim na pagsusuri.

Para sa mga gate ng pagsusuri ng pull request, smoke test at unti-unting pag-promote ng mga bersyon ng agent, tingnan ang
[Aralin 13: CI/CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

Para sa mga gate ng pagsusuri ng pull request, smoke test at unti-unting pag-promote ng mga bersyon ng agent, tingnan ang
[Aralin 13: CI/CD para sa mga Agent](../lesson-13-agent-cicd/README.md).

---

## 9. Maglinis

Patuloy na nagkakahalaga ng pera ang mga node ng AKS, registry, storage at deployment ng modelo hanggang sa burahin mo
ang mga ito. Kapag tapos ka na, sundin ang aprubadong proseso ng iyong organisasyon, halimbawa, burahin ang
resource group na kinaroroonan ng mga Foundry resource:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Burahin nang hiwalay ang AKS cluster kung ginawa mo ito para sa araling ito, at alisin ang lokal na
kubeconfig para walang maiwang kredensyal ng cluster. Huwag burahin ang mga resource na hindi sa iyo.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Subukan ang mga bahaging offline

Mula sa ugat ng repository:

```bash
python -m unittest -v tests.test_aks_hosting
```

Sinusuri ng mga test ang bawat kinakailangan bago magsimula (at kung mabibigo ang bawat isa), ang mga baybay ng property sa Azure CLI at
ARM REST, na hindi kailanman inililimbag ng ulat ang mga resource ID, ang mga invariant ng manifest
(na ikinokonekta ang AKS at nagde-deploy ng container, walang `codeConfiguration`), at na nagsisimula at sumasagot ang agent
`/readiness` sa loob ng proseso. Pinapatakbo rin ng CI ang `azd ai agent doctor --local-only` sa manifest.

---

## Mga praktikal na pagsasanay

1. **Hanapin ang pagkakamali.** I-save ang output ng `az aks show` para sa isang test cluster at patakbuhin ang preflight.
   Ayusin ang bawat nabigong pagsusuri, o ipaliwanag kung bakit hindi mo ito mababago sa isang umiiral nang cluster.
2. **Pumili ng host.** Para sa (a) isang demo sa hackathon, (b) isang bangkong may patakarang nag-uutos na nasa loob ng
   sarili nitong subscription ang lahat ng compute sa Kubernetes, at (c) isang team na walang kadalubhasaan sa Kubernetes, magpasya kung
   Foundry-managed hosting o sarili mong AKS cluster ang gagamitin, at bigyang-katwiran ang pasya.
3. **Basahin ang manifest.** Sa `azure.yaml`, hanapin ang linyang nagpapasya kung saan tatakbo ang agent. Ano ang
   mangyayari sa kaparehong `azure.yaml` kung buburahin mo ito?
4. **Tukuyin ang mga pagkakakilanlan.** Para sa bawat hakbang (pagkuha ng image, snapshot ng session, tawag sa modelo, pag-install ng
   Foundry extension), tukuyin kung aling pagkakakilanlan ang nagsasagawa nito.
5. **I-convert ang isang agent mula sa Lesson 4.** Ano ang kailangan mong baguhin sa `azure.yaml` ng Lesson 4 para i-deploy
   ang agent nito sa AKS, at aling mga feature ng Lesson 4 ang mawawala sa iyo?

---

## Mga mapagkukunan

- [Hosted agent sa sarili mong AKS cluster (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Gabay sa pagsisimula: Mag-deploy ng hosted agent sa AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Mga kinakailangan at rekisito sa AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Arkitektura at mga resource (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Pagiging available ng feature at mga limitasyon (preview)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [I-configure ang network at mga tuntunin ng firewall para sa BYO-AKS (preview)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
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