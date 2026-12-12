# 第 8 課：在自己的 AKS 叢集上託管代理程式 (預覽版)

在 [第 4 課](../lesson-4-agentdeployment/README.md) 中，你部署了託管代理程式，並由 Microsoft
Foundry 為你執行。在 [第 5 課](../lesson-5-hosted-agents-production/README.md) 中，你
學會如何管理該代理程式。對很多團隊來說，這已經足夠。

有些機構還有另一項要求： **代理程式工作負載必須在
他們現有的 Kubernetes 管理範圍內執行**, ，並使用自己的網絡、政策、監察和
容量規劃。Foundry 的 **在自己的 AKS 叢集上託管代理程式** 功能，又稱為
**自備 AKS (BYO AKS)**, ，正是為這種情況而設。你的代理程式會在由你擁有的 Azure
Kubernetes Service (AKS) 叢集上執行，而 **Foundry Agent Service 仍然是你用來
部署、管理版本和呼叫代理程式的地方**.

> **預覽版.** 在自己的 AKS 叢集上託管代理程式目前處於 <strong>公開預覽</strong>. Microsoft Azure 預覽版的
> [補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 適用；功能集可能會有所變更，而 Microsoft 自己的範例亦被描述為 <em>並非</em> 一份
> 適用於正式環境的範本。此外，亦需要使用已啟用
> 預覽版的訂用帳戶和區域。AKS 節點、模型部署、容器登錄、儲存體和遙測都會
> **產生 Azure 費用**.

> **此儲存庫已驗證的內容.** 本課的預檢工具、範例代理程式、
> 資訊清單和測試均已透過離線 CI 檢查，毋須 Azure 帳戶。
> 容器映像已在本機建置： `/readiness` 傳回 HTTP 200，且 Docker 健康狀態
> 檢查已通過。GitHub 託管的工作流程尚未執行。
> 佈建、部署和叢集驗證步驟依循 Microsoft Learn 和
> 官方範例，但本課程 <strong>尚未端對端執行這些步驟</strong>: 這些步驟需要已啟用預覽版的
> 訂用帳戶和需付費的 AKS 節點。特別是， `gpt-5.1` 使用
> `FoundryChatClient` 進行部署是本課程的選擇；官方範例則使用 `gpt-oss-120b`。在根據某項功能作規劃前，請查閱
> [功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ，了解最新狀態。

## 學習目標

完成本課後，你將能夠：

- 判斷何時應在 **自己的 AKS 叢集上** 託管代理程式，而非使用 Foundry 管理的託管服務。
- 說明 <strong>各方負責管理的內容</strong> (（Foundry、你和 Azure），以及涉及哪些) 身分 **。** 。
- 列出會影響你在建置前作出設計決策的預覽版 <strong>限制</strong> 。
- **使用可執行的預檢工具，檢查 AKS 叢集是否** 符合文件所列的要求。
- 閱讀一份 `azure.yaml` 可連接 Foundry 專案與叢集，並部署 <strong>容器</strong>
  託管代理程式的資訊清單。
- 部署、呼叫和監察代理程式，並了解哪些部分必須由你自行監察。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) (，了解甚麼是託管代理程式)
   ，並已閱讀 [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. Azure 訂用帳戶和區域已 **啟用 BYO AKS 預覽版**. 若要讓 Foundry 建立
   支援身分和角色指派，你的帳戶需要具備 <strong>擁有者</strong>, 或
   <strong>參與者</strong> 以及 <strong>角色型存取控制管理員</strong>, 訂用帳戶層級的權限。
   管理員亦可預先佈建這些項目；請參閱
   [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard 部署和 AKS 代理程式節點集區所需的 `gpt-5.1` 配額。
4. 本機工具：Azure CLI、 **Azure Developer CLI (`azd`) 1.27.1 或更新版本**, Python 3.13、
   `kubectl` 以及 Azure `kubelogin`.
5. 預覽版所用的擴充功能：

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

本課的離線部分 (預檢工具和測試) 只需要課程的
儲存庫根目錄中的依賴項 (`python -m pip install -r requirements.txt`).

---

## 1. 為何要在自己的 AKS 叢集上託管代理程式？

可將此視為選擇 <strong>運算資源所在的位置</strong>. 代理程式程式碼、Responses 通訊協定，以及
呼叫代理程式的方式都維持不變。只有底層機器的擁有者不同。

| 選項 | 情況 |
|---|---|
| **Foundry 管理的託管服務** (第 4 和第 5 課) | 你希望將營運工作減至最少。Microsoft 會執行託管基礎結構。這是預設選項，功能亦最齊全。 |
| **你自己的 AKS 叢集** (本課) | 政策要求工作負載在你的 Kubernetes 管理範圍內執行；你已具備 AKS 管理、網絡、監察和容量管理實務；或你需要為代理程式運算使用客戶管理的網絡、身分、儲存體和登錄。 |

責任由 <strong>雙方共同承擔</strong>:

| Microsoft 管理 | 你管理 |
|---|---|
| Foundry Agent Service 及其 API | AKS 叢集、節點集區、Kubernetes 版本和節點映像 |
| 部署和更新安裝在你叢集中的 Foundry 元件 | 虛擬網絡、DNS、路由、防火牆和私人端點 |
| 代理程式協調和經驗證的呼叫路由 | 受控識別、角色指派、儲存體和 Azure Container Registry |
| Foundry 服務健康狀況 | 代理程式程式碼、容器映像、叢集容量和你自己的監察 |

> **重點:** 自備 AKS 會將 <strong>營運工作</strong> 轉由你負責。如果團隊中沒有人願意修補節點
> 映像和調整節點集區大小，請繼續使用 Foundry 管理的託管服務。

---

## 2. 運作方式

Foundry 仍然是 <strong>服務入口點</strong>. 代理程式會以 Kubernetes 工作負載的形式，在你叢集內的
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

五種身分各自負責不同工作。了解它們的分別，能節省數小時的
偵錯時間：

| 身分 | 用途 |
|---|---|
| **你 (（操作員）)** | 建立託管設定並部署代理程式。執行中的代理程式不會使用此身分。 |
| <strong>託管受控識別</strong> | Foundry 使用此身分在你的叢集中安裝和管理 Foundry 元件。 |
| <strong>工作負載受控識別</strong> | 代理程式工作負載使用此身分連線至工作階段快照儲存體。 |
| **AKS kubelet 身分** | 代理程式容器映像從 Azure Container Registry 擷取時，節點會使用此身分進行驗證。代理程式容器不會自行擷取映像。 |
| <strong>代理程式執行個體身分</strong> | 已部署代理程式本身的身分。它需要有權存取你的 <strong>模型</strong>. |

代理程式工作階段會暫停，並透過將每個工作階段的主目錄封存至
儲存體帳戶 **而恢復；該帳戶由你擁有**. Microsoft 會管理其內容，內容可能會變更或遭刪除
而不作通知。請將其視為平台狀態，而非存放你自己資料的地方。

閱讀完整的 [架構文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
，了解網絡流量、內部 TLS 和憑證處理。

---

## 3. 建置前先了解限制

很多託管代理程式功能在兩種託管選項中的運作方式相同，但並非全部如此。請根據
以下差異 (作規劃；狀態截至 2026 年 12 月預覽版。請務必再次查閱
[功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**預覽版不支援:**

- **從原始程式碼部署.** 第 4 課的 `azure.yaml` 會使用 `codeConfiguration`。在 AKS 上，你
  必須提供 <strong>容器映像</strong> ，因此本課有自己的
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- 直接發佈至 Microsoft 365 Copilot 和 Teams。
- 工作階段運算命令和公開的工作階段連接埠。
- 用於輸出流量、啟動記憶體快照和私人技能目錄的 Azure Policy 管理。
- 「 **Microsoft Copilot 執行框架**. 」是提示代理程式的執行階段 (請參閱
  [第 5 課](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ，因此不適用於此處。

**可用，但有差異:**

- 並行工作階段數量取決於 <strong>你的節點集區容量</strong>, ，而非固定的平台限制。
- 可使用網絡輸出流量政策，但不包括以密碼作為來源的標頭。
- Terraform 可作為 <strong>獨立</strong> Terraform 使用，但不能透過 `azd`.
- 第三方登錄 (（JFrog、Harbor）) 運作；你需要在節點上
  安裝 Kubernetes 認證提供者。

**已知問題:** 在 Japan West、Poland Central、Switzerland West、UK West 和 West Central US，
Foundry 與你的叢集之間的流量會使用 <strong>公用</strong> 網絡，即使使用自訂虛擬
網絡亦然。

---

## 4. 步驟 1：檢查你的叢集

設定幾乎正確的叢集，可能會在後期才慢慢出錯。預覽版要求特定設定，因此
請先檢查。本課包含 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)，這是一個小型工具，可
讀取 `az aks show` 的輸出，並將每項文件所列的要求報告為 <strong>通過</strong>, <strong>失敗</strong>
或 <strong>警告</strong>.

| 範疇 | 要求 |
|---|---|
| 叢集 | AKS **Standard** (而非 Automatic)、Kubernetes **1.31 或更新版本**, 受控識別 (而非服務主體) |
| 網絡 | **Azure CNI Overlay** 或 **Azure CNI Pod Subnet**, 並啟用 <strong>網絡政策</strong> ； (kubenet 和 Azure CNI Node Subnet 不符合要求) |
| 身分 | **OIDC 簽發者** 和 **Workload Identity** 已啟用 |
| 代理程式集區 | 專用的 **User** 集區，使用 **Azure Linux** 作業系統，並且 **`KataVmIsolation`**, 至少有一個節點；節點映像版本為 `AKSAzureLinux-V3katagen2-202608.14.0` 或更新版本，並具備標籤 `agents.ai.azure.com/sandbox-node=true` |
| 狀態 | 叢集 <strong>和</strong> 代理程式集區都回報 `Succeeded` |
| 區域 | 叢集位於與 Foundry 帳戶 <strong>相同的區域</strong> ，並使用相同的訂用帳戶 |

針對你的叢集執行工具 (唯讀；它只會呼叫 `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

或者對已儲存的輸出執行，完全不需存取 Azure：

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

以下是有幾項設定錯誤的叢集範例 (這是合成範例):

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

沒有失敗項目時，結束代碼為 `0` ；有要求不符合時為 `1` ；而 `2` 無法讀取叢集時為
，因此你可以在管線中使用它。它絕不會輸出訂用帳戶或資源 ID。

> **檢查通過是必要條件，但並非充分條件.** 此工具不會檢查網絡和
> 防火牆規則、權限、配額或預覽版啟用狀態。

沒有相容的叢集？官方範例儲存庫
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
內含一個 `provision_aks` 建立叢集的指令碼 (（Azure CNI Overlay、OIDC、Workload Identity）
和 Kata 沙箱集區)。先執行一次，但不要加入 `-Apply` ，以便先檢視計劃；然後執行
預檢工具檢查結果。

---

## 5. 步驟 2：規劃網絡和權限

Foundry 必須連線至你的叢集，而代理程式必須連線至其相依項目。請仔細處理
[網絡和防火牆規則](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**，然後再** 佈建。以下是最常需要留意的事項：

- **輸入流量.** Foundry 會連線至叢集內的 `foundry-router` 服務。使用私人
  網絡時，請允許來自 Foundry 委派子網的 TCP 443 流量 (（ `/27` 或更大的子網）
  委派予 `Microsoft.App/environments`) 服務的內部負載平衡器。如果你的 Foundry
  帳戶未使用私人虛擬網絡注入 (，或位於下方列出的已知問題區域，),
  Foundry 會使用 <strong>公用</strong> 負載平衡器；請允許來自
  `AzureMachineLearning` 服務標籤 (`AzureCloud` （East US 2 和 Sweden Central）的流量連線至其 IP 位址的 TCP 443)，並且不要
  在其前方放置會終止 TLS 的 Proxy 或 Web 應用程式防火牆。
- **輸出流量.** 請允許 AKS 擴充功能、Microsoft Container Registry、Microsoft Entra ID、
  你的登錄、工作階段快照儲存體、遙測和 Foundry 端點。不要對
  AKS 控制平面、Microsoft Container Registry 或 Entra 登入執行 TLS 檢查。
- **封鎖這些端點可能會導致佈建或擴充功能更新逾時，**, 因此
  停滯的 `azd provision` 情況通常是防火牆問題。

---

## 6. 步驟 3：閱讀代理程式和資訊清單

範例刻意設計得十分精簡，讓 <strong>託管</strong> 成為本課重點，而非代理程式本身。

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** 是一個一般的 Microsoft Agent Framework 代理程式，透過
`ResponsesHostServer`提供服務，與第 4 課完全相同。唯一新增的是一個工具：
`describe_runtime`，可回報處理 (主機名稱、Python 版本
的程序資訊，以及是否存在 Kubernetes 服務變數)。指示會告訴模型回報
只會提供工具傳回的內容，因此代理程式絕不 <em>聲稱</em> 在沒有證據的情況下於 AKS 上執行。

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** 會建置映像。託管代理程式映像必須在
連接埠 **8088** 上接收要求，並回覆 `/readiness`，正如第 4 課的映像一樣。

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** 是 BYO AKS 登場之處。三個部分很重要：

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

- `agentHosting.clusterResourceId` 會指出 `azd` 要將 Foundry 專案連接到哪個叢集。
  若沒有它， `azd` 就不會建立該連線。 (如果你在
  Azure 入口網站建立 Foundry 資源並選擇 **Connected AKS cluster**, 入口網站會建立連線，而你要
  移除這個區塊。)
- `docker` 搭配 `remoteBuild: true` 會部署一個 <strong>容器</strong>. 不需要 `codeConfiguration`,
  ，因為 AKS 不支援來源部署。
- 模型部署採用 `gpt-5.1`，這是課程的標準做法。Microsoft 官方範例使用
  `gpt-oss-120b` ，並為此改用不同的用戶端程式庫；此範例則沿用課程其他部分使用的
  `FoundryChatClient` 。

> **注意.** Foundry 帳戶與 AKS 叢集必須位於 <strong>相同區域</strong> 及相同的
> 訂用帳戶。將 `AZURE_LOCATION` 設為叢集所在的區域。

---

## 7. 第 4 步：佈建及部署

請在 `lesson-8-hosted-agents-on-aks`中執行這些命令。這些命令會建立需要付費的資源。請以自己的值取代
預留位置，並 <strong>切勿將其提交</strong>; `azd` 會將環境值儲存在
已加入 git 忽略清單的 `.azure/` 資料夾中。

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

**2. 建立環境，並將其指向你的叢集 (3. 佈建 Foundry)帳戶、專案、模型和 AKS 連線，然後部署代理程式:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

JSON 包含 `instance_identity.principal_id`時才繼續。這就是第 2 步所取得的 **代理程式執行個體
身分** 。

**4. 授予代理程式存取模型的權限.** 擴充功能不會代你指派此角色。請使用
代理程式 <strong>執行個體</strong> 主體，而非託管或工作負載身分，並將範圍設為託管模型部署的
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

第二個答案應包含 `ORCHID`，這表示 Foundry 工作階段保留了
對話。 `azd ai agent doctor` 不會測試模型呼叫，因此呼叫才是真正的測試。
角色指派可能需要幾分鐘才會生效；如果第一次呼叫因
授權錯誤而失敗，請稍候再試。

---

## 8. 第 5 步：驗證及操作

使用 <strong>唯讀</strong> 命令查看 Foundry 如何放置代理程式。Foundry 會管理這些
資源，因此只查看，不要變更。

三個 Kubernetes 工具 (`az aks get-credentials`, `kubelogin` 及 `kubectl`) 都必須使用
相同的 **kubeconfig 檔案**. 本課使用專用檔案，避免命令變更你
其他叢集的內容，並設定 `KUBECONFIG` 讓每個工具都能找到該檔案。環境變數
只在目前的殼層中有效，因此請在同一個工作階段中執行所有這些命令。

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

在命名空間清單中，找出 `foundry-system` 及你專案的命名空間。
`foundry-router` 服務應有負載平衡器 IP 位址 (而不是 `<pending>`) ，其 Pod 應
處於 `Ready`狀態。 `.azure/` 資料夾已加入 git 忽略清單，因此 kubeconfig 不會被提交。

使用 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

在 AKS 上，可觀測性分為兩個層面。Foundry 會記錄 <strong>服務端呼叫追蹤</strong> 至
連接到你專案的 Application Insights 資源。 <strong>你</strong> 須負責節點、
Kubernetes、網絡、登錄和儲存健康狀況，以及你執行的任何 OpenTelemetry 收集器。

<strong>疑難排解</strong>

| 症狀 | 檢查項目 |
|---|---|
| `azd provision` 或擴充功能安裝逾時 | AKS 擴充功能及 Microsoft Container Registry 端點的輸出規則 |
| `azd provision` 失敗並顯示權限錯誤 | 你需要 Owner，或 Contributor 加上 Role Based Access Control Administrator。否則請管理員 [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| 呼叫因模型授權錯誤而失敗 | 角色指派給 <strong>代理程式執行個體</strong> 主體，範圍則設為 <strong>託管模型的帳戶</strong>; 並等待權限生效 |
| 尚未有 `instance_identity.principal_id` 。 | 部署尚未完成。請稍候，然後重新執行 `azd ai agent show --output json` 及 `azd ai agent doctor` |
| Foundry 無法連接叢集 | `foundry-router` 是否有負載平衡器 IP 位址、輸入規則是否符合該位址，以及該區域是否列於已知問題清單 |
| 無法辨識 AKS 設定 `azd` | 你是否已在 `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` 該 <strong>殼層中設定</strong> ，以及你的 `microsoft.foundry` 擴充功能是否支援 BYO AKS (官方範例指出，標準套件可能尚未包含預覽功能) |
| `kubectl` 顯示錯誤的叢集，或要求你登入 | `KUBECONFIG` 是否指向本課的檔案 <strong>於此殼層中</strong>. 執行 `kubectl config current-context`，然後再次執行 `kubelogin convert-kubeconfig -l azurecli` 。 |

請參閱官方
[疑難排解指南](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
以進行更深入的診斷。

如需拉取要求評估閘門、冒煙測試及代理程式版本的分階段推廣，請參閱
[第 13 課：代理程式的 CI/／CD](../lesson-13-agent-cicd/README.md).

如需拉取要求評估閘門、冒煙測試及代理程式版本的分階段推廣，請參閱
[第 13 課：代理程式的 CI/／CD](../lesson-13-agent-cicd/README.md).

---

## 9. 清理

AKS 節點、登錄、儲存空間及模型部署都會持續產生費用，直至你將
它們刪除。完成後，請遵循組織認可的程序，例如刪除包含 Foundry 資源的
資源群組：

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

如果你為本課建立了 AKS 叢集，請另外刪除該叢集，並移除本機
kubeconfig，以免留下叢集認證。請勿刪除不屬於你的資源。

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

測試會檢查每項先決條件 (，以及每項條件是否都能觸發失敗)、Azure CLI 和
ARM REST 屬性的拼寫、報告是否從未輸出資源 ID、資訊清單的不變條件
(會連接 AKS、部署容器、沒有 `codeConfiguration`)，以及代理程式能否啟動並在
`/readiness` 程序內回答。CI 也會在資訊清單上執行 `azd ai agent doctor --local-only` 。

---

## 實作練習

1. **找出錯誤.** 儲存 `az aks show` 對測試叢集執行後的輸出，然後執行先決條件檢查。
   修正每項失敗的檢查，或說明為何無法在現有叢集上變更。
2. **選擇主機.** 對於 (a) 黑客松示範， (b) 政策要求所有運算都在
   其本身訂用帳戶的 Kubernetes 內執行的銀行，以及 (c) 缺乏 Kubernetes 專業知識的團隊，請在
   Foundry 託管主機與自有 AKS 叢集之間作出選擇，並說明理由。
3. **閱讀資訊清單.** 在 `azure.yaml`中，找出決定代理程式執行位置的那一行。如果刪除該行，
   同一個 `azure.yaml` 會有甚麼變化？
4. **對應身分.** 針對每個步驟 (提取映像、工作階段快照、模型呼叫、安裝
   Foundry 擴充功能)，指出執行該步驟的身分。
5. **轉換第 4 課的代理程式.** 若要部署第 4 課的代理程式，你需要變更其中的甚麼內容 `azure.yaml` 才能在 AKS 上部署
   其代理程式？你會失去第 4 課的哪些功能？

---

## 資源

- [在自己的 AKS 叢集上託管代理程式 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [快速入門：將託管代理程式部署至 AKS (預覽)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [先決條件及 AKS 要求 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [架構及資源 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [功能供應情況及限制 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [為 BYO-AKS 設定網絡及防火牆規則 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [為在自己的 AKS 叢集上託管代理程式手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [疑難排解：在自己的 AKS 叢集上託管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [官方範例：foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service 中的託管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service 文件](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件由 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻譯而成。雖然我們致力於確保準確性，但請注意，機器自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議進行專業人工翻譯。我們不對因使用本翻譯而產生的任何誤解或誤釋承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->