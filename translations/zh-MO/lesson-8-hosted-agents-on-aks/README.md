# 課堂 8：在自己的 AKS 叢集上託管代理程式 (預覽版)

在 [課堂 4](../lesson-4-agentdeployment/README.md) 中，您部署了一個託管代理程式，並由 Microsoft
Foundry 為您執行。在 [課堂 5](../lesson-5-hosted-agents-production/README.md) 中，您
學習了如何管理該代理程式。對許多團隊來說，這已經足夠。

有些機構還有另一項要求： **代理程式工作負載必須在其
現有的 Kubernetes 管理範圍內執行**, 並使用自己的網絡、政策、監控及
容量規劃。Foundry 的 **在自己的 AKS 叢集上託管代理程式** 功能亦稱為
**自備 AKS (BYO AKS)**, 正是為此情況而設。您的代理程式會在您擁有的 Azure
Kubernetes Service (AKS) 叢集上執行，而 **Foundry Agent Service 仍然是您
部署、管理版本及呼叫代理程式的平台**.

> **預覽版.** 在自己的 AKS 叢集上託管代理程式目前處於 <strong>公開預覽</strong>. 《
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 》適用；功能集可能會有所變更，而 Microsoft 自己的範例亦明確說明，這並非 <em>非</em> 一個
> 可直接用於正式環境的範本。此功能亦需要使用已啟用
> 預覽版的訂用帳戶及區域。AKS 節點、模型部署、容器登錄、儲存空間及遙測均會
> **產生 Azure 費用**.

> **本儲存庫中已驗證的內容.** 本課堂中的預檢工具、範例代理程式、
> 資訊清單及測試均已通過離線 CI 檢查，無需 Azure 帳戶。
> 容器映像已在本機建置： `/readiness` 傳回 HTTP 200，且 Docker 健康狀態
> 檢查已通過。GitHub 託管的工作流程尚未執行。本課堂的
> 佈建、部署及叢集驗證步驟遵循 Microsoft Learn 和
> 官方範例，但本課程 <strong>尚未端對端執行過這些步驟</strong>: 這些步驟需要已啟用預覽版的
> 訂用帳戶及需付費的 AKS 節點。尤其是， `gpt-5.1` 使用
> `FoundryChatClient` 進行部署是本課程的選擇；官方範例則使用 `gpt-oss-120b`。在按此功能規劃之前，請查看
> [功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> 以了解目前狀態。

## 學習目標

完成本課堂後，您將能夠：

- 判斷何時應在 **自己的 AKS 叢集** 上託管代理程式，而非使用 Foundry 管理的託管服務。
- 說明 <strong>各方的管理責任</strong> (Foundry、您及 Azure) 以及涉及哪些 <strong>身分識別</strong> 。
- 列出會影響您在建置前進行設計的預覽版 <strong>限制</strong> 。
- **使用可執行的預檢工具檢查 AKS 叢集** 是否符合已記錄的要求。
- 閱讀一份 `azure.yaml` 將 Foundry 專案連接至叢集並部署 <strong>容器化</strong>
  託管代理程式的資訊清單。
- 部署、呼叫及監控代理程式，並了解哪些部分必須由您自行監控。

---

## 先決條件

1. 已完成 [課堂 4](../lesson-4-agentdeployment/README.md) (，您已了解託管代理程式的概念)
   並已閱讀 [課堂 5](../lesson-5-hosted-agents-production/README.md).
2. 已啟用 BYO AKS 預覽版的 Azure 訂用帳戶及區域 **BYO AKS 預覽版**. 若要讓 Foundry 建立
   支援用的身分識別及角色指派，您的帳戶需要具備 <strong>擁有者</strong>, 或
   <strong>參與者</strong> 以及 <strong>角色型存取控制管理員</strong>, 訂用帳戶角色。
   管理員亦可預先佈建這些資源；請參閱
   [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard 部署的配額，以及 AKS 代理程式節點集區的配額。 `gpt-5.1` AKS 代理程式節點集區的配額。
4. 本機工具：Azure CLI、 **Azure Developer CLI (`azd`) 1.27.1 或更新版本**, Python 3.13、
   `kubectl` 以及 Azure `kubelogin`.
5. 此預覽版使用的擴充功能：

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

本課堂的離線部分 (即預檢工具及測試) 只需使用課程
儲存庫根目錄中的相依項目 (`python -m pip install -r requirements.txt`).

---

## 1. 為何要在自己的 AKS 叢集上託管代理程式？

可以將其視為選擇 <strong>運算資源所在的位置</strong>. 代理程式程式碼、Responses 通訊協定及
呼叫代理程式的方式都維持不變。只有底層機器的管理方有所不同。

| 選擇…… | 情況 |
|---|---|
| **Foundry 管理的託管服務** (課堂 4 和 5) | 您希望盡量減少營運工作。Microsoft 負責執行託管基礎架構。這是預設選項，亦提供最多功能。 |
| **自己的 AKS 叢集** (本課堂) | 政策要求工作負載在您的 Kubernetes 管理範圍內執行；您已具備 AKS 管理、網絡、監控及容量管理實務；或您需要由客戶管理代理程式運算所使用的網絡、身分識別、儲存空間及登錄。 |

責任由雙方 <strong>共同承擔</strong>:

| Microsoft 負責管理 | 您負責管理 |
|---|---|
| Foundry Agent Service 及其 API | AKS 叢集、節點集區、Kubernetes 版本及節點映像 |
| 部署及更新安裝在叢集中的 Foundry 元件 | 虛擬網絡、DNS、路由、防火牆及私人端點 |
| 代理程式協調及已驗證的呼叫路由 | 受控識別、角色指派、儲存空間及 Azure Container Registry |
| Foundry 服務健康狀態 | 代理程式程式碼、容器映像、叢集容量及您自己的監控 |

> **要點:** 採用 BYO AKS 會將 <strong>營運工作</strong> 轉交給您。如果團隊中沒有人想要修補節點
> 映像及調整節點集區大小，請繼續使用 Foundry 管理的託管服務。

---

## 2. 運作方式

Foundry 仍是 <strong>服務的入口點</strong>. 代理程式會以 Kubernetes 工作負載的形式，在叢集內
專用的沙盒節點集區中執行。由 Foundry 安裝的元件 (即 AKS 擴充功能)
會將代理程式部署轉換為 Kubernetes 資源，並將要求路由至這些資源。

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

五種身分識別各自負責不同工作。了解它們的分別，可節省大量
除錯時間：

| 身分識別 | 用途 |
|---|---|
| **您 (即操作人員)** | 建立託管設定及部署代理程式。不會由執行中的代理程式使用。 |
| <strong>託管服務受控識別</strong> | Foundry 使用此識別在叢集中安裝及管理 Foundry 元件。 |
| <strong>工作負載受控識別</strong> | 代理程式工作負載使用此識別存取工作階段快照儲存空間。 |
| **AKS kubelet 身分識別** | 在節點從 Azure Container Registry 提取您的代理程式映像時進行驗證。代理程式容器不會自行提取映像。 |
| <strong>代理程式執行個體身分識別</strong> | 已部署代理程式本身的身分識別。它需要存取您的 <strong>模型</strong>. |

代理程式工作階段會透過將每個工作階段的主目錄封存至您擁有的
儲存體帳戶 <strong>來暫停及恢復</strong>. Microsoft 會管理其中的內容，這些內容可能會有所變更或遭到刪除
而不另行通知。請將其視為平台狀態，而非存放您個人資料的位置。

請閱讀完整的 [架構文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
以了解網絡流量、內部 TLS 及憑證處理方式。

---

## 3. 建置前先了解限制

許多託管代理程式功能在兩種託管選項中的運作方式相同，但並非全部如此。請根據
以下差異 (進行規劃；此處狀態截至 2026 年 12 月的預覽版。請務必重新查看
[功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**預覽版不支援:**

- **從原始程式碼部署.** 課堂 4 的 `azure.yaml` 會使用 `codeConfiguration`。在 AKS 上，您
  必須自行提供 <strong>容器映像</strong> ，因此本課堂有自己的
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- 直接發佈至 Microsoft 365 Copilot 和 Teams。
- 工作階段運算命令及公開的工作階段連接埠。
- Azure Policy 對輸出流量的管理、啟動記憶體快照及私人技能目錄。
- 「 **Microsoft Copilot harness**. 」是提示詞代理程式的執行階段 (請參閱
  [課堂 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ，因此不適用於此處。

**可用，但有所不同:**

- 並行工作階段數量取決於 <strong>您的節點集區容量</strong>, 而非固定的平台限制。
- 可使用網絡輸出流量政策，但不包括以祕密為基礎的標頭。
- Terraform 可用作 <strong>獨立</strong> Terraform，但不能透過 `azd`.
- 第三方登錄 (JFrog、Harbor) 可透過您在節點上
  安裝的 Kubernetes 認證提供者運作。

**已知問題:** 在 Japan West、Poland Central、Switzerland West、UK West 及 West Central US，
Foundry 至叢集的流量會經由 <strong>公用</strong> 網絡傳輸，即使使用自訂虛擬
網絡亦然。

---

## 4. 步驟 1：檢查叢集

設定差一點的叢集可能會在後期才出錯，而且難以排查。此預覽版要求特定設定，因此請
先檢查這些設定。本課堂包含 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)，這是一個小型工具，可
讀取 `az aks show` 的輸出，並將每項已記錄的要求報告為 <strong>通過</strong>, <strong>失敗</strong>
或 <strong>警告</strong>.

| 範疇 | 要求 |
|---|---|
| 叢集 | AKS **Standard** (而非 Automatic)；Kubernetes **1.31 或更新版本**, 受控識別 (而非服務主體) |
| 網絡 | **Azure CNI Overlay** 或 **Azure CNI Pod Subnet**, 並已啟用 <strong>網絡政策</strong> 功能 (kubenet 和 Azure CNI Node Subnet 不符合要求) |
| 身分識別 | **已啟用 OIDC 簽發者** 及 <strong>工作負載身分識別</strong> 功能 |
| 代理程式集區 | 專用的 <strong>使用者</strong> 集區，使用 **Azure Linux** 並至少有一個節點；節點映像版本為 **`KataVmIsolation`**, 或更新版本，並帶有標籤 `AKSAzureLinux-V3katagen2-202608.14.0` 或更新版本，並帶有標籤 `agents.ai.azure.com/sandbox-node=true` |
| 狀態 | 叢集 <strong>及</strong> 代理程式集區均回報 `Succeeded` |
| 區域 | 叢集位於與 Foundry 帳戶 <strong>相同的區域</strong> ，並且屬於相同的訂用帳戶 |

對您的叢集執行工具 (此操作為唯讀，只會呼叫 `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

或者使用儲存的輸出執行，完全無須存取 Azure：

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

以下是設定有幾項錯誤的叢集範例 (這是一個合成範例):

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

當沒有任何失敗項目時，結束代碼為 `0` ； `1` 當有要求未達標時，則為 `2` ；若無法讀取叢集，則為
，因此您可以在管道中使用此工具。它絕不會列印訂用帳戶或資源 ID。

> **檢查結果全部通過是必要條件，但並非充分條件.** 此工具不會檢查網絡及
> 防火牆規則、權限、配額或預覽版啟用狀態。

沒有相容的叢集？官方範例儲存庫
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
包含一個 `provision_aks` 可建立叢集的指令碼 (Azure CNI Overlay、OIDC、工作負載身分識別
及 Kata 沙盒集區)。請先執行一次，但不要使用 `-Apply` ，以便先檢視計劃，然後再執行
預檢工具檢查結果。

---

## 5. 步驟 2：規劃網絡及權限

Foundry 必須能連接您的叢集，而代理程式必須能連接其相依項目。請仔細檢視
[網絡及防火牆規則](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
<strong>再</strong> 開始佈建。以下是最常需要注意的事項：

- **輸入.** Foundry 會連接叢集中的 `foundry-router` 服務。使用私人
  網絡時，請允許來自 Foundry 委派子網的 TCP 443 流量 (，使用 `/27` 或更大的子網
  委派給 `Microsoft.App/environments`) 其內部負載平衡器。如果您的 Foundry
  帳戶沒有使用私人虛擬網絡注入 (，或位於下方所列的已知問題區域，),
  Foundry 會使用 <strong>公用</strong> 負載平衡器；請允許來自
  `AzureMachineLearning` 服務標籤 (`AzureCloud` 的流量，連接 East US 2 和 Sweden Central 的 IP)，並且不要
  在其前方放置會終止 TLS 的 Proxy 或 Web 應用程式防火牆。
- **輸出.** 允許 AKS 擴充功能、Microsoft Container Registry、Microsoft Entra ID、
  您的登錄、工作階段快照儲存空間、遙測及 Foundry 端點。不要對 AKS 控制平面、Microsoft Container Registry 或 Entra 登入進行
  TLS 檢查。
- <strong>封鎖這些端點可能會導致佈建或擴充功能更新逾時</strong>, 因此，若
  停滯不前 `azd provision` ，通常是防火牆問題。

---

## 6. 步驟 3：閱讀代理程式及資訊清單

此範例刻意保持精簡，讓 <strong>託管</strong> 成為本課堂的重點，而不是代理程式本身。

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** 是一個一般的 Microsoft Agent Framework 代理程式，透過
`ResponsesHostServer`提供服務，與課堂 4 完全相同。唯一新增的是一個工具，
`describe_runtime`用於回報正在處理 (要求的主機名稱、Python 版本
以及是否存在 Kubernetes 服務變數等事實)。指示會要求模型回報
只會使用工具傳回的內容，因此代理程式絕不會 <em>聲稱</em> 有證據證明它會在 AKS 上執行。

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** 會建置映像檔。託管代理程式映像檔必須監聽
連接埠 **8088** 並回應 `/readiness`，如第 4 課所示。

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** 是 BYO AKS 設定所在之處。以下三個部分很重要：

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

- `agentHosting.clusterResourceId` 會指出 `azd` 要將 Foundry 專案連線至哪個叢集。
  若沒有它， `azd` 便不會建立該連線。 (如果你在
  Azure 入口網站中建立 Foundry 資源，並選擇 **已連線的 AKS 叢集**, 入口網站便會建立連線，而你可以
  移除此區塊。)
- `docker` 搭配 `remoteBuild: true` 會部署一個 <strong>容器</strong>. 沒有 `codeConfiguration`,
  ，因為 AKS 不支援來源部署。
- 模型部署是 `gpt-5.1`，這是課程的標準做法。Microsoft 官方範例使用
  `gpt-oss-120b` ，並為此改用其他用戶端程式庫；此範例則沿用課程其他部分的
  `FoundryChatClient` 。

> **注意.** Foundry 帳戶和 AKS 叢集必須位於 <strong>相同區域</strong> 及相同
> 訂用帳戶。將 `AZURE_LOCATION` 設定為叢集所在的區域。

---

## 7. 第 4 步：佈建並部署

請在 `lesson-8-hosted-agents-on-aks`中執行以下指令。這些指令會建立需付費的資源。請替換
佔位符，填入你自己的值，並且 <strong>切勿提交它們</strong>; `azd` 會將環境值儲存在
已由 git 忽略的 `.azure/` 資料夾中。

**1. 在執行 `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**的殼層中啟用預覽功能:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**2. 建立環境並將其指向你的叢集 (3. 佈建 Foundry)帳戶、專案、模型和 AKS 連線，然後部署代理程式:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

當 JSON 包含 `instance_identity.principal_id`時便可繼續。這就是第 2 步中的 **代理程式執行個體
身分** 。

**4. 授予代理程式模型存取權.** 擴充功能不會替你指派此角色。請使用
的 <strong>代理程式執行個體</strong> 主體，而非託管或工作負載身分，並將範圍限定為託管模型部署的
Foundry 帳戶：

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. 檢查就緒狀態並與代理程式對話:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

第二個回答應包含 `ORCHID`，這表示 Foundry 工作階段保留了
對話。 `azd ai agent doctor` 不會測試模型呼叫，因此呼叫操作才是真正的測試。
角色指派可能需要幾分鐘才會生效；如果首次呼叫因
授權錯誤而失敗，請稍候再重試。

---

## 8. 第 5 步：驗證及操作

使用 <strong>唯讀</strong> 指令查看 Foundry 如何部署代理程式。這些
資源由 Foundry 管理，因此只查看，不要修改。

這三個 Kubernetes 工具 (`az aks get-credentials`, `kubelogin` 和 `kubectl`) 都必須使用
同一個 **kubeconfig 檔案**. 本課使用專用檔案，避免指令更改你的
其他叢集內容，並設定 `KUBECONFIG` 讓每個工具都能找到該檔案。環境變數
只會在目前的殼層中生效，因此請在同一個工作階段中執行以下所有指令。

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

在命名空間清單中，尋找 `foundry-system` 及你專案的命名空間。該
`foundry-router` 服務應有負載平衡器 IP 位址， (而非 `<pending>`) ，其 Pod 則應
處於 `Ready`狀態。 `.azure/` 資料夾已由 git 忽略，因此 kubeconfig 不會被提交到版本庫。

使用 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

在 AKS 上，可觀測性分為兩個層面。Foundry 會記錄 <strong>服務端呼叫追蹤</strong> 至與你的專案連線的
Application Insights 資源。 <strong>你</strong> 須負責節點、
Kubernetes、網絡、登錄及儲存的健康狀況，以及你所執行的任何 OpenTelemetry 收集器。

<strong>疑難排解</strong>

| 症狀 | 檢查項目 |
|---|---|
| `azd provision` 或擴充功能安裝逾時 | AKS 擴充功能及 Microsoft Container Registry 端點的輸出規則 |
| `azd provision` 因權限錯誤而失敗 | 你需要擁有者角色，或參與者角色加上角色型存取控制管理員角色。否則，請管理員 [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| 呼叫因模型授權錯誤而失敗 | 角色指派給 <strong>代理程式執行個體</strong> 主體，並將範圍限定為 <strong>託管模型的帳戶</strong>; 等待權限生效 |
| 尚無 `instance_identity.principal_id` 。 | 部署尚未完成。請稍候，然後重新執行 `azd ai agent show --output json` 及 `azd ai agent doctor` |
| Foundry 無法連線至叢集 | `foundry-router` 有負載平衡器 IP 位址、輸入規則與其相符，而且區域不在已知問題清單中 |
| 不識別 AKS 設定 `azd` | 你已在 `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` 該 <strong>殼層中設定</strong> ，而你的 `microsoft.foundry` 擴充功能支援 BYO AKS (官方範例指出，標準套件可能尚未包含預覽功能) |
| `kubectl` 顯示錯誤的叢集，或要求你登入 | `KUBECONFIG` 在此殼層中指向本課的檔案 **。**. 執行 `kubectl config current-context`，然後再次執行 `kubelogin convert-kubeconfig -l azurecli` 。 |

如需更深入的診斷，請參閱官方
[疑難排解指南](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
。

如需提取要求評估閘門、冒煙測試及代理程式版本分階段升級的資訊，請參閱
[第 13 課：代理程式的/CI/CD](../lesson-13-agent-cicd/README.md).

如需提取要求評估閘門、冒煙測試及代理程式版本分階段升級的資訊，請參閱
[第 13 課：代理程式的/CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. 清理

AKS 節點、登錄、儲存及模型部署會持續產生費用，直至你將
它們刪除。完成後，請遵循你所在機構核准的流程，例如刪除存放 Foundry 資源的
資源群組：

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

如果你為本課建立了 AKS 叢集，請另外刪除該叢集，並移除本機
kubeconfig，以免留下任何叢集憑證。請勿刪除你不擁有的資源。

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## 測試離線部分

在儲存庫根目錄執行：

```bash
python -m unittest -v tests.test_aks_hosting
```

測試會檢查每項先決條件 (是否都能各自觸發失敗)，並檢查 Azure CLI 和
ARM REST 屬性名稱、報告不會列印資源 ID、資訊清單不變條件
(是否連線至 AKS、部署容器、不包含 `codeConfiguration`)，以及代理程式是否啟動並在程序內作出回應。
`/readiness` CI 亦會對資訊清單執行 `azd ai agent doctor --local-only` 。

---

## 實作練習

1. **找出錯誤.** 儲存 `az aks show` 的輸出，供測試叢集使用，然後執行先決條件檢查。
   修正每項失敗的檢查，或說明為何無法在現有叢集上更改相關設定。
2. **選擇託管方式.** 對於 (a) 黑客松示範、 (b) 政策要求所有運算資源都位於
   其自身訂用帳戶的 Kubernetes 中的銀行，以及 (c) 不具備 Kubernetes 專業知識的團隊，請在
   Foundry 託管和自有 AKS 叢集之間作出選擇，並說明理由。
3. **閱讀資訊清單.** 在 `azure.yaml`中，找出決定代理程式執行位置的那一行。如果刪除它，
   同一個 `azure.yaml` 會有甚麼變化？
4. **梳理身分.** 針對每個步驟 (映像檔提取、工作階段快照、模型呼叫、安裝
   Foundry 擴充功能)，指出執行該步驟的身分。
5. **轉換第 4 課的代理程式.** 你需要對第 4 課的 `azure.yaml` 作出哪些更改，才能將代理程式部署
   到 AKS 上？你又會失去第 4 課的哪些功能？

---

## 資源

- [在自己的 AKS 叢集上託管代理程式 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [快速入門：將託管代理程式部署至 AKS (預覽)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [先決條件及 AKS 要求 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [架構及資源 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [功能可用性及限制 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [為 BYO-AKS 設定網絡及防火牆規則 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [為在自己的 AKS 叢集上託管代理程式手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [疑難排解：在自己的 AKS 叢集上託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [官方範例：foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service 文件](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->