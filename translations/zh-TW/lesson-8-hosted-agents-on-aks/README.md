# 第 8 課：在自己的 AKS 叢集上執行託管代理程式 (預覽)

在 [第 4 課](../lesson-4-agentdeployment/README.md) 中，您部署了託管代理程式，並由 Microsoft
Foundry 為您執行。在 [第 5 課](../lesson-5-hosted-agents-production/README.md) 中，您
學會了如何管理它。對許多團隊來說，到此為止正是合適的做法。

有些組織還有一項額外需求： **代理程式工作負載必須在其
既有的 Kubernetes 管理範圍內執行**, 並使用自己的網路、原則、監視功能和
容量規劃。Foundry 的 **在自己的 AKS 叢集上執行託管代理程式** 功能，也稱為
**自備 AKS (BYO AKS)**, 就是為此情境打造。您的代理程式會在您擁有的 Azure
Kubernetes Service (AKS) 叢集上執行，而 **Foundry Agent Service 仍是您
部署、建立版本及呼叫代理程式的平台**.

> **預覽.** 在自己的 AKS 叢集上執行託管代理程式目前為 <strong>公開預覽</strong>. 《
> [Microsoft Azure 預覽版補充使用條款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 》適用；功能集可能會變更，而且 Microsoft 自己的範例也說明這 <em>不是</em> 個
> 可直接用於正式環境的範本。此功能也需要在已啟用
> 預覽版的訂用帳戶和區域中使用。AKS 節點、模型部署、容器登錄、儲存體和遙測都會
> **產生 Azure 費用**.

> **此存放庫驗證的項目.** 本課程中的預檢工具、範例代理程式、
> 資訊清單和測試都涵蓋在離線 CI 檢查中，無須 Azure 帳戶。
> 容器映像已在本機建置： `/readiness` 回傳 HTTP 200，且 Docker 健康狀態
> 檢查已通過。GitHub 裝載的工作流程尚未執行。
> 佈建、部署和叢集驗證步驟遵循 Microsoft Learn 和
> 官方範例，但本課程 <strong>尚未端對端執行這些步驟</strong>: 這些步驟需要已啟用預覽版的
> 訂用帳戶和會產生費用的 AKS 節點。特別是， `gpt-5.1` 使用
> `FoundryChatClient` 進行部署是本課程的選擇；官方範例則使用 `gpt-oss-120b`。在規劃時請先查看
> [功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> 以確認目前狀態，避免依賴已變更的功能。

## 學習目標

完成本課程後，您將能夠：

- 判斷何時應在 **自己的 AKS 叢集** 上執行代理程式，而不是使用 Foundry 管理的裝載方式。
- 說明 <strong>各方的管理責任</strong> (Foundry、您和 Azure) 以及涉及哪些 <strong>身分識別</strong> 。
- 列出會影響您建置前設計的預覽版 <strong>限制</strong> 。
- **使用可執行的預檢工具檢查 AKS 叢集** 是否符合已記載的需求。
- 閱讀一份 `azure.yaml` 將 Foundry 專案連線至叢集並部署 <strong>容器</strong>
  託管代理程式的資訊清單。
- 部署、呼叫並監視代理程式，並了解哪些部分必須由您自行監視。

---

## 先決條件

1. 已完成 [第 4 課](../lesson-4-agentdeployment/README.md) (您已了解什麼是託管代理程式)
   並閱讀了 [第 5 課](../lesson-5-hosted-agents-production/README.md).
2. 一個已啟用 BYO AKS 預覽版的 Azure 訂用帳戶和區域 **BYO AKS 預覽版**. 若要讓 Foundry 建立
   支援所需的身分識別和角色指派，您的帳戶需要具備訂用帳戶上的 <strong>擁有者</strong>, 或
   <strong>參與者</strong> 以及 <strong>角色型存取控制系統管理員</strong>, 權限。
   系統管理員也可以預先佈建這些項目；請參閱
   [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard 部署和 AKS 代理程式節點集區的 `gpt-5.1` 配額。
4. 本機工具：Azure CLI、 **Azure Developer CLI (`azd`) 1.27.1 或更新版本**, Python 3.13、
   `kubectl` 以及 Azure `kubelogin`.
5. 預覽版使用的擴充功能：

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

若要完成本課程的離線部分 (預檢工具和測試) 您只需要課程
存放庫根目錄中的相依項目 (`python -m pip install -r requirements.txt`).

---

## 1. 為什麼要在自己的 AKS 叢集上執行代理程式？

可以把這視為選擇 <strong>運算資源的所在位置</strong>. 代理程式程式碼、Responses 通訊協定和
呼叫代理程式的方式都維持不變。只有底層機器的管理者不同。

| 選擇… | 情境 |
|---|---|
| **Foundry 管理的裝載方式** (第 4 課和第 5 課) | 您希望將營運工作降到最低。Microsoft 會執行裝載基礎結構。這是預設選項，且具備最多功能。 |
| **自己的 AKS 叢集** (本課程) | 原則要求工作負載在您的 Kubernetes 管理範圍內執行；您已具備 AKS 治理、網路、監視和容量管理實務；或您需要由客戶管理代理程式運算資源的網路、身分識別、儲存體和登錄。 |

責任由 <strong>雙方分擔</strong>:

| Microsoft 管理 | 您管理 |
|---|---|
| Foundry Agent Service 及其 API | AKS 叢集、節點集區、Kubernetes 版本和節點映像 |
| 部署及更新安裝在叢集中的 Foundry 元件 | 虛擬網路、DNS、路由、防火牆和私人端點 |
| 代理程式協調流程和經過驗證的呼叫路由 | 受控識別、角色指派、儲存體和 Azure Container Registry |
| Foundry 服務健康狀態 | 代理程式程式碼、容器映像、叢集容量和您自己的監視功能 |

> **重點:** BYO AKS 會將 <strong>營運責任</strong> 移交給您。如果團隊中沒有人想要修補節點
> 映像和調整節點集區大小，請繼續使用 Foundry 管理的裝載方式。

---

## 2. 運作方式

Foundry 仍是 <strong>服務的入口點</strong>. 代理程式會以 Kubernetes 工作負載的形式，在叢集中的
專用沙箱節點集區內執行。由 Foundry 安裝的元件 (AKS 擴充功能)
會將代理程式部署轉換成 Kubernetes 資源，並將要求路由至這些資源。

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

五種身分識別各自負責不同工作。了解彼此的差異可省下數小時的
疑難排解時間：

| 身分識別 | 用途 |
|---|---|
| **您 (（操作者）)** | 建立裝載設定並部署代理程式。不會由執行中的代理程式使用。 |
| <strong>裝載受控識別</strong> | Foundry 使用此識別在叢集中安裝及管理 Foundry 元件。 |
| <strong>工作負載受控識別</strong> | 代理程式工作負載使用此識別存取工作階段快照儲存體。 |
| **AKS kubelet 身分識別** | 節點使用此識別，從 Azure Container Registry 提取代理程式映像。代理程式容器不會自行提取映像。 |
| <strong>代理程式執行個體識別</strong> | 已部署代理程式本身的身分識別。它需要存取您的 <strong>模型</strong>. |

代理程式工作階段會透過將每個工作階段的主目錄封存至您擁有的
儲存體帳戶 <strong>來暫停及恢復</strong>. Microsoft 會管理其中的內容，而這些內容可能會變更或遭到刪除
恕不另行通知。請將其視為平台狀態，而非存放自有資料的位置。

閱讀完整的 [架構文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
以了解網路流量、內部 TLS 和憑證處理方式。

---

## 3. 建置前先確認限制

許多託管代理程式功能在兩種裝載選項中的運作方式相同，但並非全部如此。請依據
這些差異 (來規劃（狀態截至 2026 年 12 月的預覽版）；務必重新查看
[功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**預覽版不支援:**

- **從原始程式碼部署.** 第 4 課的 `azure.yaml` 使用 `codeConfiguration`。在 AKS 上，您
  必須自行提供 <strong>容器映像</strong> ，因此本課程會另外提供自己的
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- 直接發佈至 Microsoft 365 Copilot 和 Teams。
- 工作階段運算命令和公開的工作階段連接埠。
- Azure Policy 治理輸出流量、啟動記憶體快照和私人技能目錄。
- 「 **Microsoft Copilot 測試工具**. 」是提示代理程式的執行階段 (（請參閱
  [第 5 課](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ），因此不適用於此處。

**可用，但有所差異:**

- 並行工作階段數量取決於 <strong>您的節點集區容量</strong>, ，而非固定的平台限制。
- 可使用網路輸出流量原則，但不包括以祕密為基礎的標頭。
- Terraform 可作為 <strong>獨立工具</strong> 使用，但無法透過 `azd`.
- 第三方登錄 (（JFrog、Harbor）) 運作；需透過您
  安裝在節點上的 Kubernetes 憑證提供者。

**已知問題:** 在日本西部、波蘭中部、瑞士西部、英國西部和美國中西部，
Foundry 到叢集的流量會使用 <strong>公用</strong> 網路，即使您使用自訂虛擬
網路也一樣。

---

## 4. 步驟 1：檢查叢集

設定幾乎正確的叢集也可能在很後期才失敗，而且耗時很久。預覽版需要特定設定，因此
請先檢查。此課程包含 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)，這是一個小型工具，可
讀取 `az aks show` 的輸出，並將每項已記載的需求回報為 <strong>通過</strong>, <strong>失敗</strong>
或 <strong>警告</strong>.

| 項目 | 需求 |
|---|---|
| 叢集 | AKS **Standard** (（非 Automatic）)、Kubernetes **1.31 或更新版本**, 受控識別 (（非服務主體）) |
| 網路 | **Azure CNI Overlay** 或 **Azure CNI Pod Subnet**, 並啟用 <strong>網路原則</strong> 。 (kubenet 和 Azure CNI Node Subnet 不符合要求) |
| 身分識別 | **OIDC 簽發者** 和 **Workload Identity** 皆已啟用 |
| 代理程式集區 | 專用 <strong>使用者</strong> 集區，使用 **Azure Linux** ，並至少有一個節點；節點映像版本為 **`KataVmIsolation`**, 或更新版本，且標籤為 `AKSAzureLinux-V3katagen2-202608.14.0` 。 `agents.ai.azure.com/sandbox-node=true` |
| 狀態 | 叢集 <strong>和</strong> 代理程式集區都回報 `Succeeded` |
| 區域 | 叢集位於與 Foundry 帳戶 <strong>相同的區域</strong> ，且位於相同的訂用帳戶 |

對您的叢集執行此工具 (此工具為唯讀，只會呼叫 `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

或者對儲存的輸出執行，完全不需要 Azure 存取權：

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

以下是設定有幾項錯誤的叢集範例 (（這是合成範例）):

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

沒有失敗項目時，結束代碼為 `0` ；需求失敗時為 `1` ；叢集 `2` 無法讀取時為
，因此您可以在管線中使用此工具。它絕不會印出訂用帳戶或資源 ID。

> **通過檢查是必要條件，但並非充分條件.** 此工具不會檢查網路和
> 防火牆規則、權限、配額或預覽版是否已啟用。

沒有相容的叢集嗎？官方範例存放庫
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
內含一個 `provision_aks` 可建立叢集的指令碼 (（Azure CNI Overlay、OIDC、Workload Identity）
以及 Kata 沙箱集區)。請先執行一次但不要使用 `-Apply` ，以便檢視計畫，然後再執行
，對建立的叢集進行預檢。

---

## 5. 步驟 2：規劃網路和權限

Foundry 必須能連線至您的叢集，而代理程式必須能連線至其相依項目。請先確認
[網路和防火牆規則](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
<strong>再</strong> 進行佈建。最常需要注意的事項如下：

- **輸入.** Foundry 會連線至叢集中的 `foundry-router` 服務。若使用私人
  網路，請允許來自 Foundry 委派子網路的 TCP 443 流量 (（ `/27` 或更大的子網路）
  委派給 `Microsoft.App/environments`) 其內部負載平衡器。如果您的 Foundry
  帳戶未使用私人虛擬網路注入 (，或位於下方列出的已知問題區域),
  ，Foundry 會改用 <strong>公用</strong> 負載平衡器：請允許來自
  `AzureMachineLearning` 服務標籤 (`AzureCloud` （美國東部 2 和瑞典中部）的 TCP 443 流量連至其 IP)，且不要
  在其前方放置會終止 TLS 的 Proxy 或 Web 應用程式防火牆。
- **輸出.** 允許 AKS 擴充功能、Microsoft Container Registry、Microsoft Entra ID、
  您的登錄、工作階段快照儲存體、遙測和 Foundry 端點。請勿對
  AKS 控制平面、Microsoft Container Registry 或 Entra 登入進行 TLS 檢查。
- <strong>封鎖這些端點可能導致佈建或擴充功能更新逾時</strong>, 因此，
  卡住的 `azd provision` 通常是防火牆問題。

---

## 6. 步驟 3：閱讀代理程式和資訊清單

範例刻意保持精簡，讓 <strong>裝載</strong> 成為本課程的重點，而非代理程式本身。

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** 是一個一般的 Microsoft Agent Framework 代理程式，透過
`ResponsesHostServer`提供服務，與第 4 課完全相同。唯一新增的內容是一個工具：
`describe_runtime`，可回報負責回應的處理程序相關資訊，例如 (主機名稱、Python 版本
以及是否存在 Kubernetes 服務變數)。指示會告訴模型要回報
只會取得工具傳回的內容，因此代理程式絕不會 <em>聲稱</em> 在沒有證據的情況下於 AKS 上執行。

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** 會建置映像。代管代理程式映像必須監聽
連接埠 **8088** 並回應 `/readiness`，如第 4 課的映像所示。

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** 是 BYO AKS 出現的地方。有三個部分很重要：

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

- `agentHosting.clusterResourceId` 會告訴 `azd` 要將 Foundry 專案連線到哪個叢集。
  若沒有這個設定， `azd` 就不會建立該連線。 (如果你在
  Azure 入口網站中建立 Foundry 資源，並選擇 **Connected AKS cluster**, 入口網站就會建立連線，而你可以
  移除此區塊。)
- `docker` 搭配 `remoteBuild: true` 會部署一個 <strong>容器</strong>. 這裡沒有 `codeConfiguration`,
  ，因為 AKS 不支援來源部署。
- 模型部署為 `gpt-5.1`，這是課程採用的標準做法。Microsoft 官方範例使用
  `gpt-oss-120b` ，並為此改用不同的用戶端程式庫；此範例則維持與課程其餘部分相同的
  `FoundryChatClient` 。

> **注意.** Foundry 帳戶和 AKS 叢集必須位於 <strong>相同區域</strong> 及相同的
> 訂用帳戶。將 `AZURE_LOCATION` 設為叢集所在的區域。

---

## 7. 步驟 4：佈建並部署

請在 `lesson-8-hosted-agents-on-aks`中執行這些命令。這些命令會建立計費資源。請將
預留位置替換成自己的值，並 <strong>切勿將其提交</strong>; `azd` 會將環境值儲存在
已由 git 忽略的 `.azure/` 資料夾中。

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

**2. 建立環境並指向你的叢集 (3. 佈建 Foundry)帳戶、專案、模型和 AKS 連線，然後部署代理程式:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

等到 JSON 中出現 `instance_identity.principal_id`。這就是 **代理程式執行個體
身分** ，來自步驟 2。

**4. 授予代理程式模型的存取權.** 擴充功能不會替你指派此角色。請使用
步驟 2 中的 <strong>代理程式執行個體</strong> 主體，而非代管或工作負載身分，並將範圍設為代管模型部署的
Foundry 帳戶：

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. 檢查就緒狀態並與代理程式交談:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

第二個回答應包含 `ORCHID`，這表示 Foundry 工作階段保留了
對話。 `azd ai agent doctor` 不會測試模型呼叫，因此實際測試是執行 invoke。
角色指派可能需要幾分鐘才會生效；如果第一次呼叫因
授權錯誤而失敗，請稍候再試。

---

## 8. 步驟 5：驗證及操作

使用 <strong>唯讀</strong> 命令查看 Foundry 如何放置你的代理程式。這些
資源由 Foundry 管理，因此只查看，不要變更。

三個 Kubernetes 工具 (`az aks get-credentials`, `kubelogin` 以及 `kubectl`) 都必須使用
相同的 **kubeconfig 檔案**. 本課使用專用檔案，避免命令變更你
其他叢集的內容，並設定 `KUBECONFIG` 讓每個工具都能找到它。環境變數
只在目前的 Shell 工作階段中有效，因此請在同一個工作階段中執行所有這些命令。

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

在命名空間清單中，尋找 `foundry-system` 以及你專案的命名空間。
`foundry-router` 服務應該具有負載平衡器 IP (而不是 `<pending>`) ，而其 Pod 應
處於 `Ready`狀態。 `.azure/` 資料夾已由 git 忽略，因此 kubeconfig 不會被提交。

使用 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

在 AKS 上，可觀測性分為兩個層次。Foundry 會記錄 <strong>服務端的呼叫追蹤</strong> 至
與你專案連結的 Application Insights 資源。 <strong>你</strong> 需負責節點、
Kubernetes、網路、登錄和儲存體的健康狀態，也需負責你執行的任何 OpenTelemetry 收集器。

<strong>疑難排解</strong>

| 症狀 | 檢查項目 |
|---|---|
| `azd provision` 或擴充功能安裝逾時 | AKS 擴充功能和 Microsoft Container Registry 端點的輸出規則 |
| `azd provision` 因權限錯誤而失敗 | 你需要擁有者角色，或是參與者加上角色型存取控制系統管理員角色。否則，請管理員 [手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke 因模型授權錯誤而失敗 | 角色指派給 <strong>代理程式執行個體</strong> 主體，範圍則設為 <strong>代管模型的帳戶</strong>; 等待角色生效 |
| 尚未有 `instance_identity.principal_id` 。 | 部署尚未完成。請稍候，然後重新執行 `azd ai agent show --output json` 及 `azd ai agent doctor` |
| Foundry 無法連線至叢集 | `foundry-router` 具有負載平衡器 IP、輸入規則符合該 IP，且區域不在已知問題清單中 |
| 無法辨識 AKS 設定 `azd` | 你在 `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` 中設定了 <strong>該</strong> Shell，而且你的 `microsoft.foundry` 擴充功能支援 BYO AKS (官方範例指出，標準套件可能尚未包含預覽功能) |
| `kubectl` 顯示錯誤的叢集，或要求你登入 | `KUBECONFIG` 在此 Shell 中指向課程使用的檔案 **。**. 執行 `kubectl config current-context`，然後再次執行 `kubelogin convert-kubeconfig -l azurecli` 。 |

請參閱官方的
[疑難排解指南](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
以取得更深入的診斷資訊。

若要了解提取要求評估閘道、冒煙測試和代理程式版本的分階段推送，請參閱
[第 13 課：代理程式的 CI/／CD](../lesson-13-agent-cicd/README.md).

若要了解提取要求評估閘道、冒煙測試和代理程式版本的分階段推送，請參閱
[第 13 課：代理程式的 CI/／CD](../lesson-13-agent-cicd/README.md).

---

## 9. 清除資源

AKS 節點、登錄、儲存體和模型部署會持續產生費用，直到你刪除
它們為止。完成後，請依照組織核准的程序操作，例如刪除包含 Foundry 資源的
資源群組：

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

如果你是為本課建立 AKS 叢集，請另外刪除該叢集，並移除本機
kubeconfig，避免留下任何叢集認證。請勿刪除不屬於你的資源。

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

在存放庫根目錄中：

```bash
python -m unittest -v tests.test_aks_hosting
```

測試會檢查所有先決條件 (以及每個條件都能否失敗)、Azure CLI 和
ARM REST 屬性的拼寫、報告是否從不列印資源識別碼、資訊清單不變條件
(會連線 AKS、部署容器、不包含 `codeConfiguration`)，以及代理程式是否啟動並在
`/readiness` 程序內回應。CI 也會針對資訊清單執行 `azd ai agent doctor --local-only` 。

---

## 實作練習

1. **找出錯誤.** 儲存 `az aks show` 針對測試叢集輸出的內容，並執行先決條件檢查。
   修正每個失敗的檢查項目，或說明為何無法在現有叢集上變更它。
2. **選擇代管方式.** 針對 (a) 黑客松展示， (b) 政策要求所有運算資源都位於
   自身訂用帳戶 Kubernetes 內的銀行，以及 (c) 缺乏 Kubernetes 專業知識的團隊，決定要採用
   Foundry 代管服務還是自己的 AKS 叢集，並說明理由。
3. **閱讀資訊清單.** 在 `azure.yaml`中，找出決定代理程式執行位置的那一行。如果刪除該行，
   相同的 `azure.yaml` 會發生什麼事？
4. **對應身分.** 針對每個步驟 (映像提取、工作階段快照、模型呼叫、安裝
   Foundry 擴充功能)，指出執行該步驟的身分。
5. **轉換第 4 課的代理程式.** 要在第 4 課的 `azure.yaml` 中變更哪些內容，才能將
   其中的代理程式部署到 AKS？你會失去第 4 課的哪些功能？

---

## 資源

- [在自己的 AKS 叢集上代管代理程式 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [快速入門：將代管代理程式部署至 AKS (預覽)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [先決條件與 AKS 需求 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [架構與資源 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [功能可用性與限制 (預覽)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [為 BYO-AKS 設定網路和防火牆規則 (預覽)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [為在自己的 AKS 叢集上代管的代理程式手動準備資源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [疑難排解：在自己的 AKS 叢集上代管代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [官方範例：foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service 中的代管代理程式](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service 文件](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
此文件已使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們努力追求準確性，但請注意自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應視為權威來源。對於關鍵資訊，建議採用專業人工翻譯。我們不對因使用此翻譯所產生的任何誤解或誤譯承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->