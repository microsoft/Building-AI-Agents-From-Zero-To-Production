# 第 5 课：生产环境托管代理 — 存储、记忆与治理

在 [第 4 课](../lesson-4-agentdeployment/README.md) 中，你部署了开发者入职
代理作为 **Microsoft Foundry 托管代理** ，并在其前端接入了 ChatKit。那
一课回答了 *"如何发布代理?"*. 本课将回答接下来的问题
在企业环境中： **代理的数据存储在哪里？由谁控制？如何满足合规性、
网络和治理要求?**

本课最重要的概念是区分 <strong>托管代理</strong> 和
<strong>功能宿主</strong> ——这两个概念很容易混淆，但它们解决的是完全不同的
问题。

## 学习目标

完成本课后，你将能够：

- 说明 <strong>托管代理</strong> 能为你提供什么 (Microsoft 管理的执行环境) 以及它 <strong>不能</strong>.
- 说明 <strong>功能宿主</strong> 是什么，以及你究竟在何时需要它。
- 在以下两种方式之间做出选择： <strong>基本代理设置</strong> (Microsoft 管理的存储) 和 <strong>标准代理设置</strong>
  (自带 Azure 资源).
- 了解 **对话历史记录、文件上传和向量存储** 如何持久化，以及如何
  将它们重定向到你自己的 Azure Cosmos DB、Azure Storage 和 Azure AI Search。
- 应用治理控制：数据主权、专用网络和 **托管 MCP 工具审批**.

---

## 先决条件

1. 已完成 [第 4 课](../lesson-4-agentdeployment/README.md) ——你已部署托管代理。
2. 一个 **Microsoft Foundry** 项目，以及有权创建资源的 Azure 帐户
   (Cosmos DB、Storage、Azure AI Search) 并在订阅/资源组中分配角色。
3. **Azure CLI** 已完成身份验证： `az login` (并且 `az account set --subscription <id>` 如果你有
   多个订阅).
4. **已安装 Azure Developer CLI** (`azd`) ——标准设置预配流程会用到它。
5. **Python 3.12+** 并已安装本课程所需的依赖项 (`pip install -r ../requirements.txt`).
6. 一个当前有效且未弃用的模型部署 (例如 `gpt-5.1`)。避免使用已弃用的 GPT-4o / GPT-4.1。

> 本课主要介绍概念和控制平面。你可以从头到尾阅读，而无需
> 预配任何资源；准备好配置
> 标准设置后，再进行动手练习。

---

## 1. 托管代理：Foundry 为你管理的内容

一个 <strong>托管代理</strong> 是指其 <em>执行环境</em> 完全由 Microsoft 管理的代理
。在 Foundry Agent Service 中部署托管代理时 (就像你在第 4 课中所做的那样)，Foundry 会提供：

- <strong>计算资源</strong> ——运行代理代码和工具的运行时。
- <strong>扩缩</strong> ——副本会根据负载扩展或缩减 (参见 `agent.yaml` `scale` 第 4 课).
- <strong>身份</strong> ——为代理提供托管标识，使其无需机密即可向 Azure 进行身份验证。
- <strong>可观测性</strong> ——跟踪和遥测 (参见第 3 课的可观测性部分).
- <strong>会话管理</strong> ——线程/对话，使多轮聊天能够“记住”之前的轮次。

> **要点:** 你 <strong>不</strong> 需要配置功能宿主才能 <em>运行</em> 托管
> 代理。托管代理开箱即用，运行在 Microsoft 管理的基础设施上。

---

## 2. 托管代理与功能宿主

**托管代理和功能宿主解决的是不同问题.**

<strong>托管代理</strong> 提供 Microsoft 管理的执行环境，包括计算、扩缩、
身份、可观测性和会话管理。你 <strong>不</strong> 需要功能宿主才能运行
托管代理。

<strong>功能宿主</strong> 只有在你希望 Agent Service 使用 **客户自有
资源** 而不是 Microsoft 管理的存储时才需要。如果你接受默认的
Microsoft 管理的存储、向量搜索和对话持久化， **则无需配置
功能宿主.**

如果你的组织要求实现 **数据主权、专用网络、合规控制，或者
将数据存储在你自己的 Azure Cosmos DB、Azure Storage 帐户和 Azure AI Search 资源中**, 那么
你需要配置功能宿主，将 Agent Service 连接到这些资源。

一句话概括：

> 托管代理 <strong>关注的是</strong> 代理运行在哪里 *。*. 功能宿主 <strong>关注的是</strong> 代理 *的数据存储在哪里
> 。*.

| 关注点 | 托管代理 | 功能宿主 |
|---------|--------------|-----------------|
| 计算资源 / 扩缩 / 身份 | ✅ 已提供 | — |
| 可观测性 / 跟踪 | ✅ 已提供 | — |
| 对话与线程会话管理 | ✅ 已提供 | 可重定向 <em>存储位置</em> |
| 对话历史记录的存储位置 | 默认由 Microsoft 管理 | 你的 Azure Cosmos DB |
| 上传文件的存储位置 | 默认由 Microsoft 管理 | 你的 Azure Storage 帐户 |
| 向量嵌入的存储位置 | 默认由 Microsoft 管理 | 你的 Azure AI Search |
| 运行代理是否必需？ | ✅ 是 (它 <em>就是</em> 代理宿主) | ❌ 否 — 可选 |
| 数据主权是否必需 / 自带存储？ | ❌ 单独使用还不够 | ✅ 是 |

---

## 3. 基本与标准代理设置

Foundry 将两种数据配置称为 <strong>基本</strong> 和 <strong>标准</strong> 代理设置。

```mermaid
flowchart TD
    Q{"Do you need data sovereignty,<br/>private networking, or storage<br/>in your own Azure resources?"}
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

### 适合继续使用基本设置的情况 (无需功能宿主)

- 开发、原型设计和测试。
- Microsoft 管理的存储符合数据处理政策的内部工具。
- 你希望以最少的基础设施投入，尽快获得可用代理。

### 需要标准设置的情况 (需要功能宿主)

- <strong>数据主权</strong> ——所有代理数据都必须保留在你的 Azure 订阅/区域内。
- <strong>安全控制</strong> ——必须使用自己的存储帐户、数据库和搜索服务。
- <strong>合规性</strong> ——你有关于数据存储位置的法规或组织要求。
- <strong>专用网络</strong> ——流量必须限制在你的虚拟网络内 (自带虚拟网络).

> **Microsoft 的建议:** 使用 <em>不同的</em> Foundry 帐户/和项目分别用于标准设置与
> 基本设置。避免在同一个 Foundry 帐户中混用不同的设置类型。

---

## 4. 功能宿主的工作方式

功能 <strong>宿主</strong> 是一个子资源，可在以下 <strong>两个范围</strong>: 进行配置：Foundry <strong>帐户</strong>
和 Foundry <strong>项目</strong>. 。它会告知 Agent Service 在何处存储和处理代理数据：
对话历史记录、文件上传和向量存储。

有两条规则最为重要：

1. **先配置帐户，再配置项目.** 只有在
   帐户级功能宿主
2. **已存在时，才能创建项目功能宿主。.** 配置不会继承 **Agent Service** 实际读取的是
   项目级/功能宿主，用它来决定使用哪些存储、/对话和向量资源。帐户级
   连接 <em>不会</em> 自动被项目使用——项目功能宿主必须
   明确引用这些连接。

### 标准设置所需的连接

功能宿主引用的是在 Foundry <strong>帐户或</strong> (项目中创建的/连接) ，这些连接指向
你的 Azure 资源：

| 功能宿主属性 | 存储内容 | 你的 Azure 资源 |
|--------------------------|--------|---------------------|
| `threadStorageConnections` | 代理定义 + 对话历史记录 | Azure Cosmos DB |
| `storageConnections` | 文件上传 / Blob 存储 | Azure Storage 帐户 |
| `vectorStoreConnections` | 用于检索的向量嵌入/搜索索引 | Azure AI Search |
| `aiServicesConnections` *(可选)* | 你自己的模型部署 | Azure OpenAI |

每个连接都必须提供服务的 `authType`, `category`, `target` (终结点 URL **，而不是**, 资源 ID
，并且需要填写)完整的 Azure 资源 ID `metadata.ResourceId` (；否则 Agent Service) 将无法在运行时
解析该资源。

### 配置功能宿主 (控制平面)

目前，功能宿主通过 **Azure Resource Manager REST API** (进行管理；目前还没有
用于功能宿主管理的 SDK)。首先创建 <strong>帐户级</strong> 功能宿主：

```http
PUT https://management.azure.com/subscriptions/{subscriptionId}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{account}/capabilityHosts/{name}?api-version=2025-06-01

{
  "properties": { "capabilityHostKind": "Agents" }
}
```

然后创建 <strong>项目级</strong> 功能宿主，并在其中引用你的连接：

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
> - **每个范围只能有一个功能宿主.** 在同一范围创建第二个功能宿主会返回错误 `409 Conflict`.
> - **无法更新.** 如需更改配置，必须 <strong>删除并重新创建</strong> 功能宿主。
> - **删除具有破坏性.** 删除功能宿主后，代理将无法再访问它所指向的文件、
>   对话和向量存储。

### 验证是否正常运行

完成配置后，运行一次测试对话并确认：

- 对话已出现在 **你的 Azure Cosmos DB 中**.
- 上传的文件已出现在 **你的 Azure Storage 帐户中**.
- 向量数据已出现在 **你的 Azure AI Search 索引中**.

---

## 5. 记忆与上下文管理

“会话管理” (是托管代理的一项功能) ，“线程存储在哪里” (则是功能宿主的
关注点) ；两者结合后，代理便拥有了 <strong>记忆</strong>:

- 一个 <strong>线程</strong> (对话) 会按顺序保存聊天中的各轮内容。Responses API 会通过线程将调用串联
  起来 `previous_response_id` (你在第 4 课的冒烟测试中已经见过这一点).
- 在 <strong>基本设置</strong>, 中，线程/的对话状态存储在 Microsoft 管理的存储中。
- 在 <strong>标准设置</strong>, 中，同一状态会持久化到 **你的 Azure Cosmos DB** ，并通过
  `threadStorageConnections` 实现持久、可查询且具备数据主权的对话历史记录。

这就是“代理能在会话中记住内容”与企业级
系统之间的区别：后者会在你自己的合规边界内保留每一次对话。

---

## 6. 治理与安全检查清单

将托管代理从原型提升到生产环境时，请使用以下检查清单：

- [ ] <strong>决定采用基本还是标准设置</strong> 依据第 3 节中的问题做出决定，并记录下来。
- [ ] **数据主权:** 如有此要求，请配置功能宿主，使对话历史记录
      (存储在 Cosmos DB)，文件 (存储在 Storage)，向量 (存储在 AI Search) ，并确保这些资源位于你的订阅/区域内。
- [ ] **专用网络:** 对于标准设置，使用自带虚拟网络
      限制流量，确保数据不会离开你的网络 (有助于防止数据外泄).
- [ ] **RBAC:** 遵循最小权限原则。创建功能宿主需要 **Contributor** 角色，作用范围为
      Foundry 帐户；向你的 Azure 资源分配访问权限则需要 **User Access Administrator**
      或 **Owner**.
- [ ] **角色。:** 托管 MCP 工具治理
      <strong>审批模式</strong> (请参见第 7 节)。切勿让未经审查的外部工具连接到生产代理。
- [ ] **可观测性:** 确认跟踪和/遥测已启用 (参见第 3 课) ，以便审计工具调用。
- [ ] **成本:** 自带资源 (Cosmos DB、AI Search、Storage) 的费用由 <em>你的</em> 订阅承担——
      请调整资源规格并监控使用情况。基本设置将存储费用纳入托管服务。

---

## 7. 托管 MCP 工具与审批工作流

第 4 课中的开发者入职代理已经使用了一个 **托管 MCP 工具** ——即
[Microsoft Learn MCP 服务器](https://learn.microsoft.com/api/mcp) ——添加方式如下：

```python
client.get_mcp_tool(
    name="Microsoft Learn MCP",
    url="https://learn.microsoft.com/api/mcp",
    approval_mode="never_require",
)
```

Model Context Protocol **（模型上下文协议） (MCP)** 是一种开放标准，可让代理发现并调用
接口统一的外部工具。 **托管 MCP 工具** 让 Foundry 代表
代理调用 MCP 服务器。在生产环境中，需要关注两个治理控制项：

- **`approval_mode`** ——控制是否要求人工/调用方批准每次工具调用。
  - `never_require` 对于 Microsoft Learn 这样的可信只读服务器，使用起来很方便。
  - 对于能够 <strong>写入数据</strong> 或访问敏感系统的服务器，应要求审批，以便在调用
    执行前进行审核。这就是你的 <strong>审批工作流</strong>.
- <strong>服务器允许列表</strong> ——仅连接你已审查并信任的 MCP 服务器。应将 MCP
  URL 视为其他任何生产依赖项。

> **试试看:** 将第 4 课代理的 `approval_mode` 设置为要求审批，然后重新部署，并
> 观察工具调用如何暂停，等待确认后才运行。

---

## 动手练习

1. **判断场景类型.** 针对以下每种情况，决定采用 <em>基本</em> 还是 <em>标准</em> 设置，并说明理由：
   (a：) 黑客马拉松演示， (b：) 处理个人身份信息的医疗入职助手， (c：) 内部
   常见问题机器人， (d：) 必须将所有数据保留在区域内的银行代理。
2. **梳理存储位置.** 对于第 4 课中的代理，列出哪个功能宿主属性会存储其
   内容： (a：) 聊天历史记录， (b：) 上传的员工文件， (c：) 向量嵌入。
3. **设计审批工作流.** 为代理添加一个假设的“创建 Jira 工单”MCP 工具。
   你会使用 `approval_mode` 什么设置？为什么？
4. **成本权衡.** 用两三句话说明高流量代理从基本设置迁移到
   标准设置会对成本产生什么影响。

---

## 资源

- [功能宿主 — Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/capability-hosts)
- [标准代理设置 (内置企业就绪能力)](https://learn.microsoft.com/azure/foundry/agents/concepts/standard-agent-setup)
- [使用你自己的资源](https://learn.microsoft.com/azure/foundry/agents/how-to/use-your-own-resources)
- [设置代理环境（基础版与标准版）](https://learn.microsoft.com/azure/foundry/agents/environment-setup)
- [为 Foundry Agent Service 设置专用网络](https://learn.microsoft.com/azure/foundry/agents/how-to/virtual-networks)
- [向项目添加连接](https://learn.microsoft.com/azure/foundry/how-to/connections-add)
- [Microsoft Learn MCP 服务器](https://learn.microsoft.com/training/support/mcp)
- [模型上下文协议](https://modelcontextprotocol.io/)

---

**上一课：** [第 4 课 — 代理部署](../lesson-4-agentdeployment/README.md) &nbsp;·&nbsp; **下一课：** [第 6 课 — Microsoft 工具箱](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->