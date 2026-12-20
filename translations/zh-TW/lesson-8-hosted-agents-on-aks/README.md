# 課程 8：在自己的 AKS 叢集上執行託管代理程式 (預覽)

在 [第 4 課](../lesson-4-agentdeployment/README.md) 您部署了託管代理程式，並由 Microsoft
Foundry 為您執行。在 [第 5 課](../lesson-5-hosted-agents-production/README.md) 您
學會如何管理它。對許多團隊來說，這就是適合的終點。

有些組織還有一項需求： **代理程式工作負載必須在其已運作的
Kubernetes 邊界內執行**, 使用自己的網路、原則、監控和
容量規劃。Foundry 的 **在自己的 AKS 叢集上執行託管代理程式** 功能，也稱為
**自備 AKS (BYO AKS)**, 就是為這種情況打造。您的代理程式會在您擁有的 Azure
Kubernetes Service (AKS) 叢集上執行，而 **Foundry Agent Service 仍是您
部署、建立版本並呼叫代理程式的地方**.

> **預覽.** 在自己的 AKS 叢集上執行託管代理程式目前處於 <strong>公開預覽</strong>. 《
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 》適用，功能集可能會變更，而 Microsoft 自己的範例也說明這並非 <em>非</em> 個
> 可供正式環境使用的範本。此功能也需要已啟用
> 預覽版的訂用帳戶和區域。AKS 節點、模型部署、容器登錄、儲存體和遙測都會
> **產生 Azure 費用**.

> **此存放庫中已驗證的項目.** 預檢工具、範例代理程式、
> 資訊清單和本課程中的測試皆已通過不需 Azure 帳戶的離線 CI 檢查。
> 容器映像已在本機建置： `/readiness` 回傳 HTTP 200，且 Docker 健康狀態
> 檢查通過。GitHub 裝載的工作流程尚未執行。
> 佈建、部署和叢集驗證步驟依循 Microsoft Learn 和
> 官方範例，但本課程 <strong>尚未端對端執行這些步驟</strong>: 它們需要已啟用預覽功能的
> 訂用帳戶和需付費的 AKS 節點。特別是， `gpt-5.1` 使用
> `FoundryChatClient` 是本課程的選擇；官方範例則使用 `gpt-oss-120b`。在您據此規劃之前，請查看
> [功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> 以確認目前狀態。

## 學習目標

完成本課程後，您將能夠：

- 判斷何時應在 **自己的 AKS 叢集** 上託管代理程式，而非使用 Foundry 管理的託管方式。
- 說明 <strong>各方的管理範圍</strong> (Foundry、您和 Azure) 以及涉及哪些 <strong>身分識別</strong> 。
- 列出影響您建置前設計的預覽版 <strong>限制</strong> 。
- <strong>使用可執行的預檢工具</strong> 檢查 AKS 叢集是否符合已記載的需求。
- 閱讀一份 `azure.yaml` 將 Foundry 專案連接至叢集並部署 <strong>容器</strong>
  託管代理程式的檔案。
- 部署、呼叫並監控代理程式，並了解哪些部分必須由您自行監控。

---

## 必要條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) (您已了解什麼是託管代理程式)
   並閱讀了 [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 已啟用 BYO AKS 預覽功能的 Azure 訂用帳戶和區域 **。**. 若要讓 Foundry 建立
   支援身分識別和角色指派，您的帳戶需要具備 <strong>擁有者</strong>, 或
   <strong>參與者</strong> 以及訂用帳戶上的 <strong>角色型存取控制系統管理員</strong>, 權限。
   系統管理員也可以預先佈建這些項目；請參閱
   [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard 部署和 AKS 代理程式節點集區的 `gpt-5.1` 配額。
4. 本機工具：Azure CLI、 **Azure Developer CLI (`azd`) 1.27.1 或更新版本、**, Python 3.13、
   `kubectl` 以及 Azure `kubelogin`.
5. 預覽功能使用的擴充功能：

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

若要完成本課程的離線部分 (預檢工具和測試) 您只需要課程
存放庫根目錄中的相依項目 (`python -m pip install -r requirements.txt`).

---

## 1. 為什麼要在自己的 AKS 叢集上執行代理程式？

可以將它視為選擇 <strong>運算資源所在的位置</strong>. 代理程式程式碼、Responses 通訊協定和
呼叫代理程式的方式都維持不變。只有底層機器的管理方會改變。

| 選擇…… | 情況 |
|---|---|
| **Foundry 管理的託管方式** (第 4 課和第 5 課) | 您希望盡可能減少營運工作。Microsoft 會執行託管基礎結構。這是預設選項，且具備最多功能。 |
| **自己的 AKS 叢集** (本課程) | 原則要求工作負載必須在您的 Kubernetes 邊界內執行；您已具備 AKS 治理、網路、監控和容量管理作法；或您需要由客戶管理代理程式運算所用的網路、身分識別、儲存體和登錄。 |

責任由 <strong>雙方共同承擔</strong>:

| Microsoft 管理 | 您管理 |
|---|---|
| Foundry Agent Service 及其 API | AKS 叢集、節點集區、Kubernetes 版本和節點映像 |
| 部署並更新安裝在您叢集中的 Foundry 元件 | 虛擬網路、DNS、路由、防火牆和私人端點 |
| 代理程式協調和已驗證的呼叫路由 | 受控識別、角色指派、儲存體和 Azure Container Registry |
| Foundry 服務健康狀態 | 代理程式程式碼、容器映像、叢集容量和您自己的監控 |

> **重點:** BYO AKS 將 <strong>營運工作</strong> 交由您負責。如果團隊中沒有人想要修補節點
> 映像並調整節點集區大小，請繼續使用 Foundry 管理的託管方式。

---

## 2. 運作方式

Foundry 仍是 <strong>服務進入點</strong>. 代理程式會以 Kubernetes 工作負載的形式，在您叢集內的
專用沙箱節點集區中執行。由 Foundry 安裝的元件 (AKS 擴充功能)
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

五種身分識別各自負責不同職責。了解各自的用途可以省下許多
偵錯時間：

| 身分識別 | 用途 |
|---|---|
| **您 (也就是操作者)** | 建立託管設定並部署代理程式。執行中的代理程式不會使用此身分識別。 |
| <strong>託管受控識別</strong> | Foundry 使用此識別，在您的叢集中安裝和管理 Foundry 元件。 |
| <strong>工作負載受控識別</strong> | 代理程式工作負載使用此識別存取工作階段快照儲存體。 |
| **AKS kubelet 身分識別** | 在節點從 Azure Container Registry 提取代理程式映像時進行驗證。代理程式容器不會自行提取映像。 |
| <strong>代理程式執行個體身分識別</strong> | 已部署代理程式本身的身分識別。它需要存取您的 <strong>模型</strong>. |

代理程式工作階段會透過將每個工作階段的主目錄封存至您擁有的
儲存體帳戶 <strong>來暫停及恢復</strong>. Microsoft 會管理其中的內容，這些內容可能會變更或遭到刪除
而不另行通知。請將其視為平台狀態，而非存放您自身資料的地方。

閱讀完整的 [架構文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
以了解網路流量、內部 TLS 和憑證處理方式。

---

## 3. 建置前先確認限制

許多託管代理程式功能在兩種託管選項中的運作方式相同，但並非全部如此。請根據
這些差異 (進行規劃（截至 2026 年 12 月預覽版的狀態）；並務必再次確認
[功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**預覽版不支援:**

- **從原始程式碼部署.** 第 4 課的 `azure.yaml` 使用 `codeConfiguration`。在 AKS 上，您
  必須提供 <strong>容器映像</strong> ，因此本課程有自己的
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- 直接發佈至 Microsoft 365 Copilot 和 Teams。
- 工作階段運算命令和公開的工作階段連接埠。
- 用於輸出流量、啟動記憶體快照和私人技能目錄的 Azure Policy 治理。
- Microsoft Copilot <strong>執行環境</strong>. 這是提示代理程式的執行環境 (請參閱
  [第 5 課](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  因此不適用於此處。

**可用，但有差異:**

- 並行工作階段數取決於 <strong>您的節點集區容量</strong>, 而不是固定的平台限制。
- 可使用網路輸出流量原則，但不包括以祕密為基礎的標頭。
- Terraform 可作為 <strong>獨立</strong> Terraform 使用，但無法透過 `azd`.
- 第三方登錄 (（JFrog、Harbor）) 運作；必須透過您
  安裝在節點上的 Kubernetes 認證提供者。

**已知問題:** 在 Japan West、Poland Central、Switzerland West、UK West 和 West Central US，
Foundry 到您叢集的流量會使用 <strong>公用</strong> 網路，即使使用自訂虛擬
網路也一樣。

---

## 4. 步驟 1：檢查叢集

條件幾乎符合的叢集可能會在部署後期才發生問題，且難以排查。預覽版需要特定設定，因此請
先檢查這些設定。本課程包含 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)，這是一個小型工具，可
讀取 `az aks show` 的輸出，並將每項已記載的需求回報為 <strong>通過</strong>, <strong>失敗</strong>
或 <strong>警告</strong>.

| 項目 | 需求 |
|---|---|
| 叢集 | AKS <strong>標準</strong> (而非 Automatic)，Kubernetes **1.31 或更新版本**, 受控識別 (而非服務主體) |
| 網路 | **Azure CNI Overlay** 或 **Azure CNI Pod Subnet**, 並啟用 <strong>網路原則</strong> ；使用 kubenet 和 Azure CNI Node Subnet 則無法通過 (。) |
| 身分識別 | **OIDC 簽發者** 和 **Workload Identity** 皆已啟用 |
| 代理程式集區 | 專用的 <strong>使用者</strong> 集區，使用 **Azure Linux** ，且至少有一個節點；節點映像版本為 **`KataVmIsolation`**, 或更新版本，並具有標籤 `AKSAzureLinux-V3katagen2-202608.14.0` 。 `agents.ai.azure.com/sandbox-node=true` |
| 狀態 | 叢集 <strong>和</strong> 代理程式集區皆回報 `Succeeded` |
| 區域 | 叢集位於與 Foundry 帳戶 <strong>相同的區域</strong> 且位於相同的訂用帳戶 |

對您的叢集執行此工具 (此工具為唯讀，只會呼叫 `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

或者對儲存的輸出執行，不需要任何 Azure 存取權：

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

以下是具有幾項設定錯誤的叢集範例 (這是合成範例):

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

沒有失敗時，結束碼為 `0` ； `1` 有需求未通過時，結束碼為 `2` ；如果無法讀取叢集，結束碼為
，因此您可以在管線中使用它。此工具絕不會輸出訂用帳戶或資源 ID。

> **檢查通過是必要條件，但並非充分條件.** 此工具不會檢查網路和
> 防火牆規則、權限、配額或預覽功能是否已啟用。

沒有相容的叢集嗎？官方範例存放庫
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
包含一個 `provision_aks` 可建立叢集的指令碼 (Azure CNI Overlay、OIDC、Workload Identity
和 Kata 沙箱集區)。請先執行一次，不加上 `-Apply` 以檢視計畫，再執行
並對結果執行預檢工具。

---

## 5. 步驟 2：規劃網路和權限

Foundry 必須能連線至您的叢集，而代理程式必須能連線至其相依項目。請先處理
[網路和防火牆規則](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
<strong>再</strong> 進行佈建。最常需要注意的事項如下：

- **輸入.** Foundry 會連線至叢集中的 `foundry-router` 服務。若使用私人
  網路，請允許來自 Foundry 委派子網的 TCP 443 流量 (（ `/27` 或更大的子網）
  委派給 `Microsoft.App/environments`) 其內部負載平衡器。如果您的 Foundry
  帳戶未使用私人虛擬網路注入， (且位於下列已知問題區域，),
  Foundry 會改用 <strong>公用</strong> 負載平衡器：允許來自
  `AzureMachineLearning` 服務標籤 (`AzureCloud` （位於 East US 2 和 Sweden Central）的 TCP 443 流量至其 IP，)並且不要
  在其前方放置會終止 TLS 的 Proxy 或 Web 應用程式防火牆。
- **輸出.** 允許 AKS 擴充功能、Microsoft Container Registry、Microsoft Entra ID、
  您的登錄、工作階段快照儲存體、遙測和 Foundry 端點連線。請勿對
  AKS 控制平面、Microsoft Container Registry 或 Entra 登入進行 TLS 檢查。
- **封鎖這些端點可能導致佈建或擴充功能更新逾時，**, 因此，
  停滯的 `azd provision` 通常是防火牆問題。

---

## 6. 步驟 3：閱讀代理程式和資訊清單

此範例刻意保持精簡，讓 <strong>託管</strong> 成為課程重點，而不是代理程式本身。

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** 是一個一般的 Microsoft Agent Framework 代理程式，透過
`ResponsesHostServer`提供服務，與第 4 課完全相同。唯一新增的部分是工具
`describe_runtime`，可回報處理 (的程序相關資訊：主機名稱、Python 版本
以及是否存在 Kubernetes 服務變數)。指示會要求模型回報
只顯示工具回傳的內容，因此代理程式絕不會 <em>聲稱</em> 在沒有證據的情況下於 AKS 上執行。

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** 會建置映像檔。託管代理程式映像檔必須監聽
連接埠 **8088** 並回應 `/readiness`，如第 4 課的映像檔。

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** 是 BYO AKS 的所在之處。三個部分很重要：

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

- `agentHosting.clusterResourceId` 會指出 `azd` 要將 Foundry 專案連線到哪個叢集。
  若沒有它， `azd` 就不會建立該連線。 (如果您在
  Azure 入口網站中建立 Foundry 資源並選擇 **已連線的 AKS 叢集**, 入口網站就會建立連線，而您可以
  移除此區塊。)
- `docker` 搭配 `remoteBuild: true` 會部署一個 <strong>容器</strong>. 不會有 `codeConfiguration`,
  ，因為 AKS 不支援來源部署。
- 模型部署採用 `gpt-5.1`，這是課程的標準做法。Microsoft 官方範例使用
  `gpt-oss-120b` 並改用相應的用戶端程式庫；此範例則沿用
  `FoundryChatClient` ，與課程其餘部分相同。

> **注意.** Foundry 帳戶和 AKS 叢集必須位於 <strong>相同區域</strong> 以及相同的
> 訂用帳戶。請將 `AZURE_LOCATION` 設為叢集所在的區域。

---

## 7. 步驟 4：佈建與部署

請從 `lesson-8-hosted-agents-on-aks`執行這些指令。它們會建立會產生費用的資源。請將
預留位置替換成您自己的值，並且 <strong>絕不可提交</strong>; `azd` 會將環境值存放在
已加入 Git 忽略清單的 `.azure/` 資料夾中。

**1. 在執行 `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**的 Shell 中啟用預覽功能:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**2. 建立環境並將其指向您的叢集 (3. 佈建 Foundry)帳戶、專案、模型和 AKS 連線，然後部署代理程式:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

當 JSON 中包含 `instance_identity.principal_id`時再繼續。這就是步驟 2 中的 **代理程式執行個體
識別** 。

**4. 授予代理程式模型的存取權.** 擴充功能不會替您指派此角色。請使用
而非託管或工作負載識別的 <strong>代理程式執行個體</strong> 主體，並將範圍設為託管模型部署的
Foundry 帳戶：

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. 確認就緒狀態並與代理程式交談:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

第二個回答應包含 `ORCHID`，這表示 Foundry 工作階段保留了
對話。 `azd ai agent doctor` 不會測試模型呼叫，因此實際呼叫才是真正的測試。
角色指派可能需要幾分鐘才會生效；如果第一次呼叫因
授權錯誤而失敗，請稍候再試。

---

## 8. 步驟 5：驗證與操作

使用 <strong>唯讀</strong> 指令查看 Foundry 如何放置您的代理程式。Foundry 會管理這些
資源，因此請查看但不要變更。

三個 Kubernetes 工具 (`az aks get-credentials`, `kubelogin` 和 `kubectl`) 都必須使用
同一個 **kubeconfig 檔案**. 本課使用專用檔案，避免指令變更您
其他叢集的內容，並設定 `KUBECONFIG` 讓每個工具都能找到該檔案。環境變數
只會在目前的 Shell 中有效，因此請在同一個工作階段中執行以下所有指令。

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

在命名空間清單中，尋找 `foundry-system` 以及您專案的命名空間。
`foundry-router` 服務應該有負載平衡器 IP 位址 (而非 `<pending>`) ，其 Pod 也應
處於 `Ready`狀態。 `.azure/` 資料夾已加入 Git 忽略清單，因此 kubeconfig 不會被提交。

使用 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

列印的工作階段 ID，透過 Foundry 查看代理程式本身的記錄。 **在 AKS 上，可觀測性分為兩個層面。Foundry 會記錄** 到
連線至您專案的 Application Insights 資源中的服務端呼叫追蹤。 <strong>您</strong> 需負責節點、
Kubernetes、網路、登錄和儲存體的健康狀態，以及您所執行的任何 OpenTelemetry 收集器。

<strong>疑難排解</strong>

| 徵狀 | 檢查項目 |
|---|---|
| `azd provision` 或擴充功能安裝逾時 | AKS 擴充功能和 Microsoft Container Registry 端點的輸出規則 |
| `azd provision` 因權限錯誤而失敗 | 您需要 Owner，或 Contributor 加上 Role Based Access Control Administrator。否則請管理員 [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| 呼叫因模型授權錯誤而失敗 | 角色指派給 <strong>代理程式執行個體</strong> 主體，且範圍設為 <strong>託管模型的帳戶</strong>; 等待權限生效 |
| 尚未有 `instance_identity.principal_id` 外部 IP | 部署尚未完成。請稍候，然後重新執行 `azd ai agent show --output json` 和 `azd ai agent doctor` |
| Foundry 無法連線至叢集 | `foundry-router` 具有負載平衡器 IP 位址、輸入規則符合該位址，而且區域不在已知問題清單中 |
| 不辨識 AKS 設定 `azd` | 您在 `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` 該 **Shell 中設定了** ，而且您的 `microsoft.foundry` 擴充功能支援 BYO AKS (（官方範例指出，標準套件可能尚未包含預覽功能）) |
| `kubectl` 顯示錯誤的叢集，或要求您登入 | `KUBECONFIG` 指向本課使用的檔案 **於此 Shell 中**. 執行 `kubectl config current-context`，然後再次執行 `kubelogin convert-kubeconfig -l azurecli` 。 |

請參閱官方的
[疑難排解指南](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
以進行更深入的診斷。

如需提取要求評估閘門、冒煙測試和代理程式版本分階段升級的資訊，請參閱
[第 13 課：代理程式的 CI/CD](../lesson-13-agent-cicd/README.md).

如需提取要求評估閘門、冒煙測試和代理程式版本分階段升級的資訊，請參閱
[第 13 課：代理程式的 CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. 清除

AKS 節點、登錄、儲存體和模型部署會持續產生費用，直到您刪除
它們為止。完成後，請遵循組織核准的程序，例如刪除存放 Foundry 資源的
資源群組：

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

如果您是為本課建立 AKS 叢集，請另外刪除該叢集，並移除本機
kubeconfig，以免留下叢集認證。請勿刪除您不擁有的資源。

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

在存放庫根目錄中執行：

```bash
python -m unittest -v tests.test_aks_hosting
```

測試會檢查每項前置檢查需求 (以及每項需求是否都能觸發失敗)、Azure CLI 和
ARM REST 屬性的名稱拼法、報告絕不會列印資源 ID、資訊清單的不變條件
(會連線 AKS、部署容器且不會 `codeConfiguration`)，以及代理程式會啟動並在處理程序內回覆
`/readiness` 。CI 也會針對資訊清單執行 `azd ai agent doctor --local-only` 。

---

## 實作練習

1. **找出錯誤.** 儲存 `az aks show` 在測試叢集上的輸出，並執行前置檢查。
   修正每項失敗的檢查，或說明為何您無法在現有叢集上變更它。
2. **選擇主機.** 針對 (a) 駭客松展示， (b) 政策要求所有運算都必須在
   其自有訂用帳戶的 Kubernetes 內執行的銀行，以及 (c) 缺乏 Kubernetes 專業知識的團隊，請在
   Foundry 管理的託管環境和自有 AKS 叢集之間做出選擇，並說明理由。
3. **閱讀資訊清單.** 在 `azure.yaml`中，找出決定代理程式執行位置的那一行。若刪除該行，
   相同的 `azure.yaml` 會發生什麼事？
4. **對應識別.** 針對每個步驟 (映像檔提取、工作階段快照、模型呼叫、安裝
   Foundry 擴充功能)，指出執行該步驟的識別。
5. **轉換第 4 課的代理程式.** 若要在 AKS 上部署，您必須變更第 4 課中的哪些 `azure.yaml` 內容，才能部署
   其中的代理程式？又會失去第 4 課的哪些功能？

---

## 資源

- [在自己的 AKS 叢集上執行託管代理程式 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [快速入門：將託管代理程式部署至 AKS (預覽)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [必要條件與 AKS 需求 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [架構與資源 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [功能可用性與限制 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [設定 BYO-AKS 的網路與防火牆規則 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [手動準備在您自己的 AKS 叢集上執行託管代理程式所需的資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [疑難排解在您自己的 AKS 叢集上執行的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [官方範例：foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service 文件](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->