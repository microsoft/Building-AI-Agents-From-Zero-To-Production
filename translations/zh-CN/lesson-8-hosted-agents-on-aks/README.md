# 第 8 课：在自己的 AKS 集群上运行托管代理 (预览版)

在 [第 4 课](../lesson-4-agentdeployment/README.md) 中，你部署了一个托管代理，并由 Microsoft
Foundry 为你运行它。在 [第 5 课](../lesson-5-hosted-agents-production/README.md) 中，你
学习了如何对其进行治理。对许多团队来说，这就是恰到好处的终点。

有些组织还有一项要求： **代理工作负载必须在
他们已有的 Kubernetes 边界内运行**, 并使用自己的网络、策略、监控和
容量规划。Foundry 的 **在自己的 AKS 集群上运行托管代理** 功能，也称为
**自带 AKS (BYO AKS)**, 就是为这种情况打造的。你的代理运行在由你拥有的 Azure
Kubernetes 服务 (AKS) 集群上，而 **Foundry Agent Service 仍然是你部署、
管理版本并调用代理的位置**.

> **预览版.** 在自己的 AKS 集群上运行托管代理目前处于 <strong>公开预览</strong>. 适用
> [Microsoft Azure 预览版补充使用条款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ；功能集可能会发生变化，而且 Microsoft 自己的示例也被描述为 <em>并非</em> 一个
> 可用于生产的模板。它还需要订阅和已启用此
> 预览版的区域。AKS 节点、模型部署、容器注册表、存储和遥测都会
> **产生 Azure 费用**.

> **本仓库验证了哪些内容.** 预检工具、示例代理、
> 清单和本课测试均由离线 CI 检查覆盖，无需 Azure 帐户。
> 容器映像是在本地构建的： `/readiness` 返回了 HTTP 200，且 Docker 健康
> 检查通过。GitHub 托管的工作流尚未运行。
> 预配、部署和集群验证步骤遵循 Microsoft Learn 和
> 官方示例，但本课程 <strong>尚未端到端运行这些步骤</strong>: 这些步骤需要已启用预览版的
> 订阅以及会产生费用的 AKS 节点。特别是， `gpt-5.1` 使用
> `FoundryChatClient` 进行部署是本课程的选择；官方示例使用 `gpt-oss-120b`。在围绕某项功能制定计划之前，请查看
> [功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> ，了解当前状态。

## 学习目标

完成本课后，你将能够：

- 判断何时应在 **自己的 AKS 集群** 上运行代理，而不是使用 Foundry 托管的主机服务。
- 说明 <strong>各方负责什么</strong> (Foundry、你和 Azure) 以及涉及哪些 <strong>身份</strong> 。
- 列出会影响设计的预览版 <strong>限制</strong> ，并在开始构建前加以考虑。
- <strong>使用可运行的预检工具</strong> 检查 AKS 集群是否符合文档所述要求。
- 阅读一个 `azure.yaml` 将 Foundry 项目连接到集群并部署 <strong>容器</strong>
  托管代理的配置文件。
- 部署、调用并监控代理，并了解哪些部分必须由你自行监控。

---

## 先决条件

1. 已完成 [第 4 课](../lesson-4-agentdeployment/README.md) (，你已了解什么是托管代理)
   并阅读了 [第 5 课](../lesson-5-hosted-agents-production/README.md).
2. 已启用 BYO AKS 预览版的 Azure 订阅和区域 **已启用 BYO AKS 预览版**. 要让 Foundry 创建
   其配套身份和角色分配，你的帐户需要具有 <strong>所有者</strong>, 或
   <strong>参与者</strong> 以及 <strong>基于角色的访问控制管理员</strong>, 订阅级别的权限。
   管理员也可以预先配置这些内容；请参阅
   [手动准备资源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Global Standard 部署和 AKS 代理节点池的配额。 `gpt-5.1` Global Standard 部署和 AKS 代理节点池。
4. 本地工具：Azure CLI、 **Azure Developer CLI (`azd`) 1.27.1 或更高版本**, Python 3.13、
   `kubectl` 以及 Azure `kubelogin`.
5. 此预览版使用的扩展：

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

对于本课的离线部分 (预检工具和测试) 你只需要课程
仓库根目录中的依赖项 (`python -m pip install -r requirements.txt`).

---

## 1. 为什么要在自己的 AKS 集群上运行代理？

可以把它看作是在选择 <strong>计算资源所在的位置</strong>. 代理代码、Responses 协议以及
调用代理的方式都保持不变。改变的只有底层机器的所有权。

| 选择…… | 场景 |
|---|---|
| **Foundry 托管的主机服务** (第 4 课和第 5 课) | 你希望尽可能减少运维工作。Microsoft 运行主机基础设施。这是默认选项，功能也最全面。 |
| **自己的 AKS 集群** (本课) | 策略要求工作负载在你的 Kubernetes 边界内运行；你已经具备 AKS 治理、网络、监控和容量管理实践；或者你需要由客户管理代理计算资源的网络、身份、存储和注册表。 |

责任是 <strong>共同承担的</strong>:

| Microsoft 管理 | 你管理 |
|---|---|
| Foundry Agent Service 及其 API | AKS 集群、节点池、Kubernetes 版本和节点映像 |
| 部署和更新安装在集群中的 Foundry 组件 | 虚拟网络、DNS、路由、防火墙和专用终结点 |
| 代理编排和经过身份验证的调用路由 | 托管身份、角色分配、存储和 Azure Container Registry |
| Foundry 服务运行状况 | 代理代码、容器映像、集群容量和你自己的监控 |

> **要点:** 自带 AKS 会将 <strong>运维工作</strong> 转交给你。如果团队中没人愿意修补节点
> 映像并调整节点池大小，就继续使用 Foundry 托管的主机服务。

---

## 2. 工作原理

Foundry 仍然是 <strong>服务入口</strong>. 代理作为 Kubernetes 工作负载运行在你集群中一个
专用的沙盒节点池上。由 Foundry 安装的组件 (即 AKS 扩展)
会将代理部署转换为 Kubernetes 资源，并将请求路由到这些资源。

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

五种身份各自承担不同职责。了解它们之间的区别可以省下数小时的
调试时间：

| 身份 | 用途 |
|---|---|
| **你 (即运维人员)** | 创建主机配置并部署代理。运行中的代理不会使用此身份。 |
| <strong>主机托管身份</strong> | Foundry 使用它在集群中安装和管理 Foundry 组件。 |
| <strong>工作负载托管身份</strong> | 代理工作负载使用它访问会话快照存储。 |
| **AKS kubelet 身份** | 节点使用它进行身份验证，以便从 Azure Container Registry 拉取代理映像。代理容器不会自行拉取映像。 |
| <strong>代理实例身份</strong> | 即已部署代理本身的身份。它需要访问你的 <strong>模型</strong>. |

代理会话通过将每个会话的主目录归档到一个
存储帐户 **来暂停和恢复；该帐户由你拥有**. Microsoft 管理其内容，这些内容可能会更改或被删除
且不另行通知。请将其视为平台状态，而不是存放自有数据的位置。

阅读完整的 [架构文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
，了解网络流量、内部 TLS 和证书处理。

---

## 3. 构建前检查限制

许多托管代理功能在两种主机选项上的工作方式相同，但并非全部如此。请根据
这些差异 (进行规划；所示状态截至 2026 年 12 月的预览版，请务必重新查看
[功能可用性文章](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**预览版中不支持:**

- **从源代码部署.** 第 4 课的 `azure.yaml` 使用 `codeConfiguration`。在 AKS 上，你
  必须自行提供 <strong>容器映像</strong> ，因此本课有自己的
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- 直接发布到 Microsoft 365 Copilot 和 Teams。
- 会话计算命令和公开的会话端口。
- 针对出站流量的 Azure Policy 治理、启动内存快照和专用技能目录。
- “ **Microsoft Copilot 运行框架**. 是一种用于提示代理的运行时 (请参阅
  [第 5 课](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  ），因此这里不适用。

**可用，但存在差异:**

- 并发会话数量取决于 <strong>你的节点池容量</strong>, ，而不是一个固定的平台限制。
- 可以使用网络出站策略，但不包括基于机密的标头。
- Terraform 可作为 <strong>独立</strong> Terraform 使用，但不能通过 `azd`.
- 第三方注册表 (（JFrog、Harbor）) 可通过 Kubernetes 凭据提供程序使用；你需要在节点上
  安装该程序。

**已知问题:** 在 Japan West、Poland Central、Switzerland West、UK West 和 West Central US，
Foundry 到集群的流量会使用 <strong>公共</strong> 网络，即使使用自定义虚拟
网络也是如此。

---

## 4. 步骤 1：检查集群

配置差一点点的集群也可能在很晚的时候才失败，而且故障排查会耗费时间。此预览版要求特定设置，因此
请先检查这些设置。本课包含 [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py)，这是一个小型工具，用于
读取 `az aks show` 的输出，并将每项文档所述要求报告为 <strong>通过</strong>, <strong>失败</strong>
或 <strong>警告</strong>.

| 类别 | 要求 |
|---|---|
| 集群 | AKS **Standard** (而非 Automatic)，Kubernetes **1.31 或更高版本**, 托管身份 (而非服务主体) |
| 网络 | **Azure CNI Overlay** 或 **Azure CNI Pod Subnet**, 并启用 <strong>网络策略</strong> 功能 (kubenet 和 Azure CNI Node Subnet 不符合要求) |
| 身份 | **OIDC 颁发者** 和 <strong>工作负载身份</strong> 均已启用 |
| 代理池 | 专用 **User** 池，运行于 **Azure Linux** 之上， **`KataVmIsolation`**, 至少有一个节点，节点映像为 `AKSAzureLinux-V3katagen2-202608.14.0` 或更高版本，并带有标签 `agents.ai.azure.com/sandbox-node=true` |
| 状态 | 集群 <strong>和</strong> 代理池均报告为 `Succeeded` |
| 区域 | 集群与 Foundry 帐户位于 <strong>同一区域</strong> ，且属于同一订阅 |

针对你的集群运行该工具 (只读操作；它只会调用 `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

也可以针对已保存的输出运行，无需访问 Azure：

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

以下示例展示了一个存在一些错误的集群 (这是一个合成示例):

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

退出代码为 `0` 表示没有失败项， `1` 表示存在未满足的要求，而 `2` 表示集群
无法读取，因此你可以在管道中使用该工具。它绝不会打印订阅或资源 ID。

> **检查通过是必要条件，但并非充分条件.** 该工具不会检查网络和
> 防火墙规则、权限、配额或预览版是否已启用。

没有兼容的集群？官方示例仓库
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
中包含一个 `provision_aks` 用于创建集群的脚本 (Azure CNI Overlay、OIDC、工作负载身份
和 Kata 沙盒池)。先运行一次而不使用 `-Apply` ，以便先检查计划，然后再运行
对结果进行预检。

---

## 5. 步骤 2：规划网络和权限

Foundry 必须能够访问你的集群，而代理必须能够访问其依赖项。请逐项检查
[网络和防火墙规则](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**，然后再** 预配。最常见的重要事项包括：

- **入站.** Foundry 需要访问集群中的 `foundry-router` 服务。对于专用
  网络，请允许来自 Foundry 委派子网的 TCP 443 流量 (（ `/27` 或更大的子网
  委派给 `Microsoft.App/environments`) ），以便访问其内部负载均衡器。如果你的 Foundry
  帐户未使用专用虚拟网络注入 (，或者位于下文列出的已知问题区域，),
  Foundry 会使用 <strong>公共</strong> 负载均衡器；请允许来自
  `AzureMachineLearning` 服务标记 (`AzureCloud` （East US 2 和 Sweden Central）的流量访问其 IP 地址上的 TCP 443)，并且不要
  在其前方放置会终止 TLS 的代理或 Web 应用程序防火墙。
- **出站.** 请允许 AKS 扩展、Microsoft Container Registry、Microsoft Entra ID、
  你的注册表、会话快照存储、遥测和 Foundry 终结点访问网络。不要对
  AKS 控制平面、Microsoft Container Registry 或 Entra 登录应用 TLS 检查。
- <strong>阻止这些终结点可能会导致预配或扩展更新超时</strong>, ，所以
  停滞的 `azd provision` 通常是防火墙问题。

---

## 6. 步骤 3：阅读代理和清单

此示例刻意保持简单，以便让 <strong>主机服务</strong> 成为本课的重点，而不是代理本身。

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** 是一个通过
`ResponsesHostServer`提供服务的普通 Microsoft Agent Framework 代理，和第 4 课完全一样。唯一新增的是一个工具，
`describe_runtime`，用于报告处理 (请求的进程所对应的主机名、Python 版本
以及是否存在 Kubernetes 服务变量)。指令会让模型报告
仅返回工具的输出，因此代理绝不会 <em>声称</em> 在没有证据的情况下运行于 AKS。

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** 构建映像。托管代理映像必须监听
端口 **8088** 并响应 `/readiness`，正如第 4 课中的映像一样。

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** 是 BYO AKS 出现的位置。需要关注三个部分：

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

- `agentHosting.clusterResourceId` 指定 `azd` 要将 Foundry 项目连接到哪个群集。
  如果没有它， `azd` 就不会创建该连接。 (如果你在
  Azure 门户中创建 Foundry 资源并选择 **Connected AKS cluster**, 门户会建立连接，你可以
  删除此区块。)
- `docker` 通过 `remoteBuild: true` 部署一个 <strong>容器</strong>. 不需要 `codeConfiguration`,
  ，因为 AKS 不支持源代码部署。
- 模型部署采用 `gpt-5.1`，这是课程的标准方式。Microsoft 官方示例使用
  `gpt-oss-120b` 并为此切换客户端库；此示例则与课程其他部分保持相同的
  `FoundryChatClient` 。

> **注意.** Foundry 帐户和 AKS 群集必须位于 <strong>同一区域</strong> 和同一
> 订阅。将 `AZURE_LOCATION` 设置为群集所在的区域。

---

## 7. 第 4 步：预配和部署

在 `lesson-8-hosted-agents-on-aks`目录中运行这些命令。它们会创建计费资源。请将
占位符替换为你自己的值，并且 <strong>绝不要提交它们</strong>; `azd` 会将环境值存储在
被 git 忽略的 `.azure/` 文件夹中。

**1. 在运行 `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**的 shell 中启用预览功能:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**2. 创建环境并将其指向你的群集 (3. 预配 Foundry)帐户、项目、模型和 AKS 连接，然后部署代理:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

等到 JSON 中包含 `instance_identity.principal_id`。这就是第 2 步中的 **代理实例
身份** 。

**4. 授予代理访问模型的权限.** 此扩展不会为你分配此角色。请使用
代理 <strong>实例</strong> 主体，而不是托管或工作负载身份，并将范围限定为托管模型部署的
Foundry 帐户：

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. 检查就绪状态并与代理交互:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

第二个回答应包含 `ORCHID`，这表明 Foundry 会话保留了
对话。 `azd ai agent doctor` 不会测试模型调用，因此实际调用才是真正的测试。
角色分配可能需要几分钟才能传播；如果首次调用失败并出现
授权错误，请等待后重试。

---

## 8. 第 5 步：验证和运维

使用 <strong>只读</strong> 命令查看 Foundry 如何放置代理。Foundry 管理这些
资源，因此只查看，不要更改。

这三个 Kubernetes 工具 (`az aks get-credentials`, `kubelogin` 和 `kubectl`) 都必须使用
同一个 **kubeconfig 文件**. 本课程使用专用文件，以确保这些命令不会更改你
其他群集的上下文，并设置 `KUBECONFIG` 以便每个工具都能找到它。环境变量
仅在当前 shell 会话中有效，因此请在同一会话中运行以下所有命令。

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

在命名空间列表中，查找 `foundry-system` 以及你的项目命名空间。
`foundry-router` 服务应具有负载均衡器 IP 地址 (而不是 `<pending>`) ，并且其 Pod 应
处于 `Ready`状态。 `.azure/` 文件夹被 git 忽略，因此 kubeconfig 不会被提交。

使用 `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

打印的会话 ID，通过 Foundry 查看代理自身的日志。 **在 AKS 上，可观测性分为两层。Foundry 会将** 服务端调用跟踪记录到
与你的项目关联的 Application Insights 资源。 <strong>你</strong> 需要负责节点、
Kubernetes、网络、注册表和存储的运行状况，以及你所运行的任何 OpenTelemetry 收集器。

<strong>故障排除</strong>

| 症状 | 检查项 |
|---|---|
| `azd provision` 或扩展安装超时 | AKS 扩展和 Microsoft Container Registry 端点的出站规则 |
| `azd provision` 因权限错误而失败 | 你需要 Owner，或 Contributor 加上 Role Based Access Control Administrator。否则，请让管理员 [手动准备资源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| 调用因模型授权错误而失败 | 角色应分配给 <strong>代理实例</strong> 主体，并将范围限定为 <strong>托管模型的帐户</strong>; 等待传播完成 |
| 尚无 `instance_identity.principal_id` ，请稍候 | 部署尚未完成。请等待，然后重新运行 `azd ai agent show --output json` 和 `azd ai agent doctor` |
| Foundry 无法访问群集 | `foundry-router` 具有负载均衡器 IP，入站规则与其匹配，并且所在区域不在已知问题列表中 |
| AKS 设置未被 `azd` | 识别。请在 `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` 该 **shell 中设置** ，并确保你的 `microsoft.foundry` 扩展支持 BYO AKS (官方示例指出，标准捆绑包可能尚未包含预览功能) |
| `kubectl` 显示了错误的群集或提示你登录 | `KUBECONFIG` 在此 shell 中将 <strong>指向本课程的文件</strong>. 运行 `kubectl config current-context`，然后再次运行 `kubelogin convert-kubeconfig -l azurecli` 。 |

如需更深入的诊断，请参阅官方
[故障排除指南](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
。

有关拉取请求评估门禁、冒烟测试和代理版本的分阶段推广，请参阅
[第 13 课：代理的 CI/CD](../lesson-13-agent-cicd/README.md).

有关拉取请求评估门禁、冒烟测试和代理版本的分阶段推广，请参阅
[第 13 课：代理的 CI/CD](../lesson-13-agent-cicd/README.md).

---

## 9. 清理

AKS 节点、注册表、存储和模型部署会持续产生费用，直到你删除
它们。完成后，请遵循组织批准的流程，例如删除
包含 Foundry 资源的资源组：

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

如果你为本课程创建了 AKS 群集，请单独删除它，并移除本地
kubeconfig，以免留下任何群集凭据。不要删除你不拥有的资源。

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## 测试离线部分

在存储库根目录中运行：

```bash
python -m unittest -v tests.test_aks_hosting
```

这些测试会检查每项预检要求 (以及每项要求能否失败)、Azure CLI 和
ARM REST 属性拼写、报告是否从不打印资源 ID、清单不变量
(连接 AKS、部署容器、不包含 `codeConfiguration`)，以及代理是否能启动并
`/readiness` 在进程内响应。CI 还会针对清单运行 `azd ai agent doctor --local-only` 。

---

## 动手练习

1. **找出错误.** 保存测试群集的 `az aks show` 输出并运行预检。
   修复每项失败的检查，或者说明为什么无法更改现有群集上的设置。
2. **选择托管方式.** 对于 (a) 黑客马拉松演示， (b) 政策要求所有计算都在
   自身订阅的 Kubernetes 中进行的银行，以及 (c) 缺乏 Kubernetes 专业知识的团队，请在
   Foundry 托管和自有 AKS 群集之间做出选择，并说明理由。
3. **阅读清单.** 在 `azure.yaml`中，找出决定代理运行位置的那一行。如果删除它，相同的
   会怎样？ `azure.yaml` ？
4. **梳理身份.** 针对每个步骤， (映像拉取、会话快照、模型调用、安装
   Foundry 扩展)，指出执行该操作的身份。
5. **转换第 4 课中的代理.** 若要将第 4 课中的 `azure.yaml` 更改为部署
   代理到 AKS 上，你需要做哪些更改？会失去第 4 课中的哪些功能？

---

## 资源

- [在自有 AKS 群集上托管代理 (预览)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [快速入门：将托管代理部署到 AKS (预览)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [先决条件和 AKS 要求 (预览)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [架构和资源 (预览)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [功能可用性和限制 (预览)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [为 BYO-AKS 配置网络和防火墙规则 (预览)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [在自有 AKS 群集上手动准备托管代理所需的资源](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [排查在自有 AKS 群集上托管代理的问题](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [官方示例：foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Foundry Agent Service 中的托管代理](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Azure Kubernetes Service 文档](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->