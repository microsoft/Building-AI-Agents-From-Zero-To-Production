# 课程 5：生产环境托管代理 — 存储、记忆与治理

在 [课程 4](../lesson-4-agentdeployment/README.md) 中，你部署了 Developer Onboarding
代理，作为 **Microsoft Foundry 托管代理** ，并在其前端接入了 ChatKit。这一
课程回答了 *"如何发布代理?"*. 本课程将回答接下来的问题：
在企业环境中： **我的代理数据存储在哪里？由谁控制？如何满足合规性、
网络和治理要求?**

本课程中最重要的概念是区分 <strong>托管代理</strong> 和
<strong>能力主机</strong> ——这两个概念很容易混淆，但解决的是完全不同的
问题。

## 学习目标

完成本课程后，你将能够：

- 说明 <strong>托管代理</strong> 为你提供什么 (Microsoft 管理的执行环境) 以及它 <strong>不</strong>.
- 决定由谁负责编排：提示代理、Microsoft Copilot harness **(预览版)** （位于
  Foundry 中），还是你的托管代理代码。
- 说明 <strong>能力主机</strong> 是什么，以及你确切需要它的场景。
- 在以下两者之间进行选择： <strong>基本代理设置</strong> (Microsoft 管理的存储) 和 <strong>标准代理设置</strong>
  (自带 Azure 资源).
- 了解 **对话历史记录、文件上传和向量存储** 如何持久化，以及如何
  将其重定向到你自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
- 应用治理控制：数据主权、专用网络，以及 **托管 MCP 工具审批**.

---

## 先决条件

1. 已完成 [课程 4](../lesson-4-agentdeployment/README.md) ——你已部署一个托管代理。
2. 一个 **Microsoft Foundry** 项目，以及具有创建资源权限的 Azure 帐户
   (Cosmos DB、Storage、Azure AI Search) 并能在订阅/资源组中分配角色。
3. **Azure CLI** 已完成身份验证： `az login` (并且 `az account set --subscription <id>` 如果你有
   多个订阅).
4. 如果你选择执行可选的资源预配流程， **需使用带 Bicep 的 Azure CLI** 并确保所选模型、SKU 和区域
   具有配额。本课程无需安装 Python 包。

> 本课程主要讲解概念和控制平面。你可以从头到尾阅读，而无需
> 预配任何资源，然后在准备好配置
> 标准设置时再进行动手练习。

---

## 1. 托管代理：Foundry 为你管理的内容

一个 <strong>托管代理</strong> 是指其 <em>执行环境</em> 完全由 Microsoft 管理的代理
。当你像课程 4 中那样在 Foundry Agent Service 中部署托管代理时 (（如课程 4 中所做）)，Foundry 会提供：

- <strong>计算</strong> ——运行代理代码和工具的运行时。
- <strong>计算资源规格</strong> ——Foundry 管理沙盒分配；课程 4 中的 `azure.yaml` requests
  用于指定每个沙盒的 CPU 和内存。
- <strong>身份</strong> ——为代理提供托管标识，使其无需机密即可向 Azure 进行身份验证。
- <strong>可观测性</strong> ——跟踪和遥测 (参见课程 3 的可观测性部分).
- <strong>会话管理</strong> ——平台管理托管会话。调用方仍必须标识
  对话，串联响应，或发送下一轮所需的历史记录。

> **要点:** 你 <strong>不</strong> 需要配置能力主机，才能 <em>运行</em> 托管
> 代理。托管代理开箱即可在 Microsoft 管理的基础设施上运行。

> **托管选项 (预览版).** 默认情况下，Foundry 也负责运行计算。如果你的
> 组织要求在自己的 Kubernetes 边界内运行代理工作负载，Foundry 可以在你拥有的
> AKS 群集上托管同一个容器代理 <strong>这会将群集运维工作交由你负责</strong>. 并且功能有所不同。请参阅
> 课程 8 [。](../lesson-8-hosted-agents-on-aks/README.md).

### 运维已部署的托管代理

在 <strong>已初始化的部署目录</strong> 中，检查课程 4 中的版本及其可调用
终结点。 `show` 用于报告版本是否处于活动状态； `endpoint show` 用于报告客户端如何
访问它。这两个命令都不会发送模型请求。

```bash
azd ai agent show --output json
azd ai agent endpoint show --output json
azd ai agent sessions create
azd ai agent sessions list
```

在下面的 `agent_session_id` Bash `create` 命令中使用 `SESSION_ID` 返回的值 (Bash)。此会话是
由 VM 隔离的沙盒， <strong>而</strong> 非
对话记录。通常，首次调用时会自动创建会话；如果需要在首次请求前暂存文件，请显式创建会话。

```bash
SESSION_ID="<agent_session_id>"
azd ai agent sessions show "$SESSION_ID"
azd ai agent files list --session-id "$SESSION_ID"
azd ai agent monitor --session-id "$SESSION_ID" --type system --tail 10
azd ai agent sessions stop "$SESSION_ID"
azd ai agent sessions delete "$SESSION_ID"
```

`stop` 会释放正在运行的计算资源，并保留普通会话中的文件； `delete` 而
会永久删除会话及其文件。二者都不能替代删除 Responses 对话。
Foundry 按 <strong>会话</strong>, 而非副本进行扩缩：课程 4 中分配的 CPU 和 RAM 会对每个活动沙盒计费
，包括挂起前的空闲时间。请先查看 [托管代理的区域
可用性和定价](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#limits-pricing-and-availability)
，再选择部署区域。本练习无需启用任何预览版开关。
若要按计划或事件自动调用代理，请参阅 [课程 10：例程](../lesson-10-routines/README.md) (预览版).
若要设置拉取请求评估门禁、冒烟测试、分阶段部署和晋级，请参阅
[课程 13：代理的 CI/CD](../lesson-13-agent-cicd/README.md).

---

## 2. 托管代理、提示代理还是 Copilot harness？

在 [课程 1](../lesson-1-agent-design/README.md#choosing-an-agent-type)中，你在选择部署细节之前选择了代理类型。
托管代理 <strong>关注的是</strong> 代理的运行位置 *，但*, 代理类型和运行时的选择也决定了
由谁负责编排 **。**. 由 Foundry 托管
并不意味着你的代码的控制流由 Foundry 定义。

| Foundry 中的选择 | 由谁负责编排？ | 你需要维护什么 | 适用场景 |
|---|---|---|---|
| <strong>提示代理</strong> | Foundry 协调已配置的模型和受支持的工具 | 带版本的定义：模型、指令和工具 | 通过配置即可满足任务需求 |
| **使用 Microsoft Copilot harness 的提示代理 (预览版)** | Microsoft 负责运行托管循环、工具、技能、沙盒工作区和内置子代理委派 | 提示代理定义以及经过审查的工具和技能 | 你需要多步骤的工具、技能、文件或命令操作，但不想运维运行时 |
| <strong>托管代理</strong> | 你负责框架和应用程序控制流；Foundry 负责托管 | 代码、容器、依赖项、中间件和恢复行为 | 你需要自定义状态、分支、人为审批、交接或多代理编排 |

此 harness 是一种 <strong>提示代理的运行时选择</strong>, ，而不是另一种代理类型。无论是否使用 harness，提示代理
都通过 Responses API 调用。如果你需要更改框架、依赖项或进程模型，而不是配置
托管循环，则应选择托管代理。托管代理的长时间运行韧性已于
2026 年 10 月 28 日正式发布
**2026 年 10 月 28 日**; 你的应用程序仍需要检查点和重复操作保护。
仅仅保留对话并不会启用此功能。

> **要点:** Foundry 中的 Microsoft Copilot harness 目前为 **(预览版)**. 只能在
> 创建代理时选择；不支持切换现有代理。不支持自带模型，且 Microsoft 不建议在生产工作负载中使用此预览版运行时。
> 。

请将数据方面的决策单独考虑。 **无论你选择哪种代理类型，能力主机** 仍然决定受支持的 Agent Service
数据存放位置；它们不会选择编排引擎。
harness 的对话工作区不能替代持久化输出存储，而
能力主机也不能用于重定向每个沙盒文件或外部工具的数据。
请检查每个已连接服务的存储和审批边界。

Copilot Studio 也提供 Microsoft Copilot harness，作为其标准 harness 的另一种选择。
其自然语言创作功能 **(预览版)**, 技能、钩子、原生 Code Interpreter 和记忆功能
**(预览版)** 具有各自的支持政策，并按用量计收 Copilot Credits 费用。
Studio 的升级功能 **(预览版)** 会从标准代理创建新的 harness 代理，而不是
直接切换现有代理。
请勿将 Foundry 的预览版限制或计费假设套用到其他平台。

---

## 3. 托管代理与能力主机

**托管代理和能力主机解决的是不同问题.**

<strong>托管代理</strong> 提供 Microsoft 管理的执行环境，包括计算、扩缩、
身份、可观测性和会话管理。你 <strong>不</strong> 需要能力主机即可运行
托管代理。

**只有在希望 Agent Service 使用** 客户自有 **资源
而非 Microsoft 管理的存储时，才需要** 能力主机。如果你对默认的 Microsoft 管理存储、向量搜索和对话持久化
感到满意， **则无需配置能力主机
。.**

如果你的组织要求 **数据主权、合规控制，或将数据存储在自己的
Azure Cosmos DB、Azure Storage 帐户和 Azure AI Search 资源中，**, 那么
就需要配置能力主机，将 Agent Service 连接到这些资源。
网络设置需单独选择：基本和标准设置均支持专用网络，
但需满足 [网络要求](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options).

。

> 一句话概括： <strong>托管代理</strong> 关注的是 <em>代理的运行位置</em>. ； <strong>能力主机</strong> 关注的是 *代理
> 数据的存储位置*.

| 关注点 | 托管代理 | 能力主机 |
|---------|--------------|-----------------|
| 计算 / 扩缩 / 身份 | ✅ 提供 | — |
| 可观测性 / 跟踪 | ✅ 提供 | — |
| 对话和线程会话管理 | ✅ 提供 | 重定向 <em>其存储位置</em> |
| 对话历史记录的存储位置 | 默认由 Microsoft 管理 | 你的 Azure Cosmos DB |
| 上传文件的存储位置 | 默认由 Microsoft 管理 | 你的 Azure Storage 帐户 |
| 向量嵌入的存储位置 | 默认由 Microsoft 管理 | 你的 Azure AI Search |
| 运行代理是否必需？ | 仅在选择托管代理类型时 | ❌ 否——可选 |
| 数据主权是否必需 / 自带存储？ | ❌ 单独使用并不足够 | ✅ 是 |

---

## 4. 基本与标准代理设置

Foundry 将两种数据配置称为 <strong>基本</strong> 和 <strong>标准</strong> 代理设置。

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

### 适合继续使用基本设置的场景 (无需能力主机)

- 开发、原型设计和测试。
- Microsoft 管理的存储符合数据处理政策的内部工具。
- 希望以最少的基础设施，最快地获得可用代理。

### 需要标准设置的场景 (能力主机)

- <strong>数据主权</strong> ——受支持的 Agent Service 数据必须保留在你的 Azure 订阅/区域内。
- <strong>安全控制</strong> ——必须使用自己的存储帐户、数据库和搜索服务。
- <strong>合规性</strong> ——你有关于数据存放位置的法规或组织要求。

仅使用专用网络并不要求采用标准设置。基本和标准设置都支持
自带虚拟网络；标准设置还会将受支持的代理数据存放在你的资源中。

> **Microsoft 的建议:** 使用 <em>单独的</em> Foundry 帐户和/项目，分别用于标准设置和
> 基本设置。切换存储时，现有代理定义、文件、对话和向量存储 **不会
> 迁移** 。请勿在课程 4 的工作项目上进行试验。

---

## 5. 能力主机的工作原理

能力主机 <strong>是你在</strong> 两个范围 **配置的子资源：**: Foundry <strong>帐户</strong>
和 Foundry <strong>项目</strong>. 。它会告知 Agent Service 在何处存储和处理代理数据：
对话历史记录、文件上传和向量存储。

有两条规则最为重要：

1. **先配置帐户，再配置项目.** 除非已存在帐户级能力主机，否则无法创建
   项目级能力主机。
2. **配置不会继承.** Agent Service 实际读取的是 <strong>项目</strong> 能力主机，用以
   确定要使用哪些存储、/对话和/向量资源。帐户级
   连接 <em>不会</em> 自动供项目使用——项目能力主机必须
   显式引用这些连接。

### 标准设置所需的连接

能力主机引用在 Foundry 帐户或 <strong>项目中创建的</strong> (连接/，这些连接指向) 你的 Azure 资源：
。

| 能力主机属性 | 存储内容 | 你的 Azure 资源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理定义和对话历史记录 | Azure Cosmos DB |
| `storageConnections` | 文件上传 / Blob 存储 | Azure Storage 帐户 |
| `vectorStoreConnections` | 用于检索的向量嵌入/搜索 | Azure AI Search |
| `aiServicesConnections` *(可选)* | 你自己的模型部署 | Azure OpenAI |

每个连接都必须填写 `authType`, `category`, `target` (服务 **终结点 URL**, 而非
资源 ID)，并填写 `metadata.ResourceId` (完整的 Azure 资源 ID) ，否则 Agent Service
无法在运行时解析该资源。

### 配置能力主机 (控制平面)

对于新的测试环境，请使用 Microsoft 的 [标准设置 Bicep 模板](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup).
。该模板会预配或连接存储服务、配置连接和角色分配，
并按所需顺序创建能力主机。部署前请阅读模板参数 **，**
并为你的区域选择受支持的 `gpt-5.1` 模型版本和容量，不要
直接接受默认模型，并审查可选的遥测资源。即使无人调用代理，也可能产生费用。请使用
专用网络设置 [，](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
而不是公共网络模板（如有此要求）。

以下 **Azure Resource Manager** 请求仅展示了两个能力宿主资源；它们
资源；它们 <strong>不会</strong> 创建底层服务、权限或连接。首先
创建 <strong>账户</strong> 能力宿主，并等待预配成功：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

然后创建 <strong>项目</strong> 能力宿主，并引用你的连接：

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

> **请记住以下限制:**
> - **每个作用域只能有一个能力宿主.** 在同一作用域创建第二个会返回错误 `409 Conflict`.
> - **不支持更新.** 要更改配置，必须 <strong>删除并重新创建</strong> 能力宿主。
> - **删除操作具有破坏性.** 删除能力宿主会移除代理对其所指向的文件、
>   对话和向量存储的访问权限。

### 验证其是否正常工作

完成配置后，运行一次测试对话并确认：

- 对话会显示在 **你的 Azure Cosmos DB 中**.
- 上传的文件会显示在 **你的 Azure Storage 账户中**.
- 向量数据会显示在 **你的 Azure AI Search 索引中**.

---

## 6. 记忆与上下文管理

“会话管理” (是托管代理的一项功能) 而“线程的存储位置” (是能力宿主的
相关事项；两者) 共同为代理提供 <strong>记忆</strong>:

- Foundry <strong>对话</strong> 包含按顺序排列的聊天项目。或者，Responses API 也可以
  通过以下方式串联调用 `previous_response_id`，如第 4 课的冒烟测试所示。这与存储任意进程状态或记住所有过往聊天
  并不是一回事。
- 在 <strong>基本设置</strong>, 下，线程/对话状态存储在 Microsoft 管理的存储中。
- 在 <strong>标准设置</strong>, 下，同一状态会持久化到 **你的 Azure Cosmos DB** 中，
  `threadStorageConnections` 从而获得持久、可查询且自主可控的对话历史记录。

第 4 课中的 **ChatKit 线程** 是后端 SQLite 数据库中的独立记录。它的
近期项目会在下一次请求时重放。能力宿主不会 <strong>将</strong> 该
数据库、跟踪记录、MCP 流量或外部工具数据迁移到 Cosmos DB。设计保留、访问和删除策略时，需
单独考虑这些副本。

**长期记忆 (预览版).** 对话只能记住一次聊天。若要在不同对话之间记住用户的事实，
请使用 Foundry 记忆存储，相关内容见
[第 14 课](../lesson-14-memory-and-skills/README.md).

---

## 7. 治理与安全检查清单

将托管代理从原型投入生产时，请使用此检查清单：

- [ ] **记录代理类型和运行时选择;** 不要将预览版运行时（例如
      Microsoft Copilot harness **(预览版)** ）用于 Foundry 生产环境。
- [ ] <strong>决定采用基本设置还是标准设置</strong> 根据 §4 中的问题作出决定并记录下来。
- [ ] **数据驻留:** 如有此要求，请配置能力宿主，使对话历史记录
      (存储在 Cosmos DB)、文件 (存储在 Storage)、向量 (存储在 AI Search) 并保留在你的订阅/区域内。
- [ ] **专用网络:** 为基本或标准设置选择受支持的自带虚拟网络配置，
      并检查出站依赖项，不要想当然地认为所有工具流量都会留在
      你的网络内。
- [ ] **基于角色的访问控制:** 授予最低权限。创建能力宿主需要在 **Foundry 账户上具有 Contributor** 角色；向 Azure 资源分配访问权限则需要
      Foundry 账户；向 Azure 资源分配访问权限则需要 **User Access Administrator**
      或 **Owner**.
- [ ] **托管 MCP 工具治理:** 检查代理可以调用的每个 MCP 服务器，并设置
      <strong>审批模式</strong> (参见 §8)。切勿向生产代理开放未经审查的外部工具。
- [ ] **可观测性:** 确认跟踪/遥测已启用 (（参见第 3 课），) 以便审计工具调用。
- [ ] **成本:** 自带资源 (（Cosmos DB、AI Search、Storage）) 的费用由 <em>你的</em> 订阅承担——
      请合理配置容量并进行监控。基本设置会将存储纳入托管服务。

---

## 8. 托管 MCP 工具与审批工作流

第 4 课中的开发者入职代理已经使用了一个 **托管 MCP 工具** ——即
[Microsoft Learn MCP 服务器](https://learn.microsoft.com/en-us/training/support/mcp) ——通过以下方式添加：

```python
client.get_mcp_tool(
    name="microsoft_learn",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

“ **模型上下文协议 (MCP)** ”是一项开放标准，可让代理通过统一接口发现并调用
外部工具。 **托管 MCP 工具** 允许 Foundry 代表
代理调用 MCP 服务器。生产环境中有两个重要的治理控制手段：

- **`approval_mode`** ——控制是否需要由人工/调用者批准每次工具调用。
  - `never_require` 适用于 Microsoft Learn 这类可信的只读服务器。
  - 对于能够 <strong>写入</strong> 数据或访问敏感系统的服务器，应要求审批，以便在调用
    执行前进行审核。这就是你的 <strong>审批工作流</strong>.
- <strong>服务器允许列表</strong> ——仅连接经过审查且可信的 MCP 服务器。将 MCP
  URL 视为与其他生产依赖项一样的对象。

> **设计练习:** 在纸面上将策略更改为 `always_require`。你会在哪里显示
> 工具名称和参数、验证审核者身份，并将其批准或拒绝结果发送
> 回代理？第 4 课的纯文本 ChatKit 适配器 <strong>并未</strong> 实现这一来回交互；
> 仅更改标志不会创建确认界面。

---

## 已验证的内容

于 2026 年 12 月 10 日使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1，在一个临时
Microsoft Foundry 项目中通过第 4 课的代理进行测试。

- **已实际运行:** `azd ai agent endpoint show`, `files list`, `monitor`, `sessions stop`, `sessions delete` ，并且 `delete --force`.
- **通过 SDK（而非 CLI）实际运行:** 了创建、列出和显示会话的操作。测试计算机上的登录延迟导致等效的
  操作 `azd ai agent sessions create`, `list` 和 `show` 调用间歇性失败，因此
  “ [操作已部署的托管代理](#operate-a-deployed-hosted-agent) ”中的确切命令尚未对这三个子命令
  进行实际验证 (不过它们确实存在于 CLI 帮助信息中).
- **未运行:** 标准设置及能力宿主 (（第 3 至第 5 节）)、自带存储以及
  治理检查清单。请将这些章节视为设计指导，并在运行环境中的命令前，先对照链接的
  Learn 页面逐项核实。

---

## 动手练习

1. **对场景进行分类.** 对以下每种情况，判断应采用 <em>基本</em> 还是 <em>标准</em> 设置，并说明理由：
   (a) 黑客马拉松演示， (b) 处理个人身份信息的医疗保健入职助手， (c) 内部
   常见问题解答机器人， (d) 必须将所有数据保留在区域内的银行代理。
2. **梳理存储位置.** 对于第 4 课中的代理，列出哪个能力宿主属性用于存储其
   以下内容： (a) 聊天历史记录， (b) 上传的员工文件， (c) 向量嵌入。
3. **设计审批工作流.** 为代理添加一个假设的“创建 Jira 工单”MCP 工具。
   你 `approval_mode` 会使用什么方案？为什么？
4. **成本权衡.** 用两三句话说明对于高流量代理，从基本设置迁移
   到标准设置的成本影响。
5. **对场景进行分类：提示代理、提示代理 + Copilot harness，或托管代理.**
   为以下场景选择合适方案： (a) 使用受支持搜索工具的常见问题解答， (b) 仅限预览版的实验项目，使用技能和 shell 命令研究
   文件，以及 (c) 包含自定义中间件、审批和专业人员交接的生产入职工作流。请解释由谁负责编排，以及为什么
   Microsoft Copilot harness
   为何 **(预览版)** 不适用于 Foundry 生产环境。

---

## 资源

- [标准设置 Bicep 模板及先决条件](https://github.com/microsoft-foundry/foundry-samples/tree/main/infrastructure/infrastructure-setup-bicep/41-standard-agent-setup)
- [能力宿主 — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [标准代理设置 (内置企业级就绪能力)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用自己的资源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [设置代理环境 (基本设置与标准设置)](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [为 Foundry Agent Service 设置专用网络](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [向项目添加连接](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 服务器](https://learn.microsoft.com/training/support/mcp)
- [模型上下文协议](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [将 Microsoft Copilot harness 与提示代理配合使用 (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告及托管代理复原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 提供支持的 Copilot Studio 代理](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较 Microsoft 365 Copilot 的声明式代理与自定义引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [长时间运行的托管代理的复原能力](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)
- [Foundry Agent Service 的网络选项](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/networking-options)
- [在自己的 AKS 群集上运行托管代理 (预览版)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks) ——参见 [第 8 课](../lesson-8-hosted-agents-on-aks/README.md)
- [Copilot Studio 中的 Harness](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [升级到 Copilot Studio 中的 Microsoft Copilot harness (预览版)](https://learn.microsoft.com/en-us/microsoft-copilot-studio/upgrade-to-microsoft-copilot-from-standard-harness)

---

**清理:** 如果你预配了专用实验环境，请检查其资源，并在完成后删除实验环境
资源组。仅删除代理并不会停止自带的搜索、
数据库、存储或监控资源的计费。请勿删除共享资源。

**上一课:** [第 4 课 — 代理部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一课:** [第 6 课 — Microsoft 工具箱](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->