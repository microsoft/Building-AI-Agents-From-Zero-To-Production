# 课程 6：Microsoft Toolbox — 面向智能体的受治理工具

作者： [课程 5](../lesson-5-hosted-agents-production/README.md) 中运行的托管智能体
已在生产环境中运行，并具备组织所需的存储与治理态势。但回顾一下
课程 4 中的智能体：每个工具都被 <strong>硬编码</strong> 到 `main.py` ——Microsoft Learn MCP URL、
文件搜索向量存储等。这对单个智能体有效，但 <strong>无法</strong> 扩展到拥有数十个智能体和团队的
组织。

本课程介绍 **Microsoft Toolbox**: 这是 Foundry 让你定义一组精选
工具 <strong>一次</strong>, 集中 <strong>管理</strong>, 并通过一个 **统一的、
受治理的端点**. 的方式。 [Toolbox 服务已正式发布](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
各个工具和客户端集成的发布状态可能有所不同。

## 学习目标

完成本课程后，你将能够：

- 说明 Toolbox 解决的工具泛滥问题。
- 描述如何构建、发现、使用和治理 toolbox 工具。
- **使用 Foundry SDK** 构建 toolbox 版本。
- **通过单个 MCP 端点，从本地 Microsoft Agent Framework 智能体** 使用 toolbox。
- 利用 <strong>版本控制</strong> 发布工具变更，而无需更改智能体代码或重新部署。
- 应用 <strong>治理</strong>: 包括 RBAC、凭据注入和护栏 (RAI) 策略。

---

## 先决条件

1. 已完成 [课程 4](../lesson-4-agentdeployment/README.md) 并且最好也已完成
   [课程 5](../lesson-5-hosted-agents-production/README.md).
2. 一个 **Microsoft Foundry** 项目，并拥有创建和管理 toolbox 资源的权限。
3. **Azure CLI** 已完成身份验证： `az login`。示例会使用你的开发者身份请求
   `https://ai.azure.com/.default` 的令牌。
4. **Python 3.12+** 并已安装课程依赖项 (`python -m pip install -r requirements.txt`
   （从存储库根目录执行）).
5. 一个模型部署 (例如 `gpt-5.1`)。在根目录的 `.env`中，设置 `FOUNDRY_PROJECT_ENDPOINT`
   为你的项目终结点，并设置 `FOUNDRY_MODEL` 为 <strong>部署名称</strong>.

---

## 1. 问题：工具泛滥

单个智能体可能依赖许多工具——REST API、MCP 服务器、连接器和流——每种工具
都有自己的身份验证方式和负责团队。随着组织规模扩大：

- 各团队 <strong>会独立地重复实现相同的工具</strong> 。
- <strong>凭据在不同智能体和存储库之间重复</strong> 保存。
- <strong>治理变得不一致</strong> ——每个智能体都自行执行 (或忽略) 策略。
- 而且 <strong>几乎看不到</strong> 有哪些工具，或是谁在使用它们。

开发者的工作因此停滞——并非模型能力不足，而是 **工具集成成了
瓶颈**.

```mermaid
flowchart LR
    subgraph BEFORE["❌ Without Toolbox"]
        A1[Agent A] --> W1[Web API + creds]
        A1 --> M1[MCP server + creds]
        A2[Agent B] --> W2[Web API + creds again]
        A2 --> S1[AI Search + creds]
        A3[Agent C] --> M2[MCP server + creds again]
    end

    subgraph AFTER["✅ With Toolbox"]
        B1[Agent A] --> TB
        B2[Agent B] --> TB
        B3[Agent C] --> TB
        TB["Toolbox<br/>(single MCP endpoint)"] --> T1[Web Search]
        TB --> T2[MCP server]
        TB --> T3[Azure AI Search]
        TB -.governed by default.-> G[(Credentials · Policy · Observability)]
    end
```

企业已经拥有这些基础设施——网关、凭据保管库、策略和可观测性。
缺少的是一种开发者体验，能够将它们打包成可 **复用、
可发现且默认受治理的解决方案**. 这就是 Toolbox。

---

## 2. 什么是 Toolbox

一个 **Toolbox** 是一个 **由 Foundry 管理的资源**. 你可以定义一组精选工具，集中在 Foundry 中
管理，并通过 **单个兼容 MCP 的端点** 供任何
智能体使用。运行时，平台会处理 **凭据注入、令牌刷新以及
企业策略强制执行**.

由于 toolbox 是一种托管资源，你可以添加、移除或重新配置工具， **而无需
更改智能体中的代码** ——智能体始终连接到同一个端点。

关于 [Toolbox 的概览](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
介绍了使用工具的四种方式：

| 支柱 | 作用 |
|--------|-----------------|
| <strong>构建</strong> | 选择工具、配置其连接并发布一个版本。 |
| <strong>发现</strong> | 使用工具搜索查找相关工具，而不必在每个模型请求中列出所有定义。 |
| <strong>使用</strong> | 将智能体连接到单个兼容 MCP 的端点，以发现并调用工具。 |
| <strong>治理</strong> | 集中管理访问权限、策略和版本晋级。 |

使用接口是 <strong>开放的</strong>: 任何兼容 MCP 的运行时或客户端都能使用 toolbox——
包括 Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio 或
自定义代码。

Toolbox 可供各种类型的智能体共享使用，而非仅供托管智能体使用。
使用 Microsoft Copilot harness 的提示智能体 **(预览版)** 可以调用 toolbox，但它自己的
实例身份需要在项目中拥有 **Foundry User** 角色，这与用户角色是分开的。
只有在智能体创建后才分配该角色；请参阅
[harness 身份先决条件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具类型

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill references (预览版)，以及在 toolbox 层应用的
**Guardrail (RAI) 策略** 。

> **提示:** 使用不同的名称和清晰的说明，以便模型能够区分相似的工具。
> 请查看 [toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> 了解各工具、区域、模型和客户端的支持情况。

---

## 3. 构建 toolbox

使用课程的 `azure-ai-projects` 包，采用 `project.toolboxes.create_version` 以及一个
专用于 toolbox 的工具类。以下示例会发布一个版本，其中包含只读的
Microsoft Learn 文档搜索。 **运行此示例会向你的 Foundry 项目写入内容**. 如果你已经
有一个 toolbox，则跳过此步骤，改用其使用者端点。

```python
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPToolboxTool
from azure.identity import AzureCliCredential
from dotenv import load_dotenv

load_dotenv()
with AzureCliCredential() as credential, AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=credential
) as project:
    version = project.toolboxes.create_version(
        name="agent-tools",
        tools=[
            MCPToolboxTool(
                server_label="learn",
                server_url="https://learn.microsoft.com/api/mcp",
                allowed_tools=["microsoft_docs_search"],
                require_approval="always",
            )
        ],
    )
    print(version.name, version.version)
```

公共 Learn MCP 服务器不需要下游凭据。对于受保护的服务器，
请配置 Foundry <strong>连接</strong> 并引用其 `project_connection_id`；不要将 API
密钥放入智能体中。你也可以通过 REST API、 `azd`或 Foundry Toolkit 管理 toolbox。

---

## 4. 在智能体中使用 toolbox

Toolbox 会公开一个 **MCP 端点**. 有两种模式：

| 角色 | 端点 | 适用场景 |
|------|----------|-------------|
| **Toolbox 使用者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 连接智能体。始终提供 <strong>默认版本</strong>. |
| **Toolbox 开发者** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在晋级之前测试特定版本。 |

> **将智能体连接到 <em>使用者</em> 端点.** 由于它始终提供默认版本，你
> 可以晋级新版本 <strong>而无需更改智能体代码或重新部署</strong>.

### 连接本地智能体

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 使用 `FoundryToolbox`，由
预发布 `agent-framework-foundry-hosting` 包提供。与由模型服务调用的托管 MCP 工具不同，
此适配器运行在你的智能体进程中。它会对 <strong>工具发现和工具调用</strong> 进行身份验证
并将 toolbox 中各工具的审批设置映射为 Agent Framework 审批请求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

在根目录的 `.env`中设置这些变量。使用你自己的 toolbox 的可信 HTTPS 端点：
该适配器会向此 URL 发送 Foundry 持有者令牌。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先验证.** 使用经过身份验证的 MCP 客户端和 <strong>特定版本</strong> 端点，并通过
> `tools/list` 检查工具名称。列出工具只能证明发现正常，不能证明下游访问正常：在晋级版本之前，先测试一次
> 只读工具调用。

### 运行使用示例

在存储库根目录中执行：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

打开针对端口 **8096**. 打印出的本地 DevUI URL。如果系统提示，请使用
终端中打印的 DevUI 令牌；该令牌仅供此本地会话使用。对于上面的示例，可以询问：“在 Microsoft
Learn 中搜索 Foundry toolbox 的先决条件。”在批准搜索前，先检查工具名称和参数。如果发现工具或调用返回
或 `401` ，请检查哪个身份 `403`访问 toolbox，另外还要检查哪个连接用于访问其下游服务。
要检查示例的接线配置

，但不连接 Azure <strong>请运行</strong>, 。 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
它使用的是环回 MCP 服务器和模拟令牌，而不是 Foundry 项目。

---

## 5. 版本控制：安全地发布工具变更

Toolbox 版本控制让你能够明确控制变更何时生效：

1. <strong>创建</strong> 包含更新后工具集的 toolbox 新版本。
2. <strong>在</strong> 特定版本的 (开发者) 端点上测试该版本。
3. **准备就绪后，将其** 晋级到 `default_version` 。

每个指向 <strong>使用者</strong> 端点的智能体都会自动获取已晋级的版本—— **无需
更改代码，也无需重新部署**. (你创建的第一个版本会自动晋级为默认版本。)

这相当于工具治理中的蓝/绿部署：你可以独立验证变更，
然后一次性为所有使用者切换默认版本。

---

## 6. 治理：Toolbox 如何加强控制

Toolbox <strong>默认受治理</strong>. 你应了解的治理手段包括：

- **RBAC.** 向 toolbox 所属项目的 **Foundry User** 角色授予负责 <strong>管理</strong> 版本的
  开发者；对于 OAuth 流，则还要授予每位 <strong>最终用户</strong> 其身份将被代理
  的角色。提示智能体也需要在其自身实例身份上获得该角色分配。对于托管智能体，
  请验证调用身份和连接的身份验证要求，不要假设
  开发者权限会自动延续到运行时。
- **集中管理凭据.** 工具凭据存储在 Foundry <strong>连接</strong>, 中，而不是智能体代码
  或 `.env` 文件中。平台会在运行时注入凭据并刷新令牌。
- **护栏 (RAI 策略).** 通过
  `policies.rai_config.rai_policy_name`将具名的负责任 AI 策略附加到 toolbox 版本。它会在 **toolbox 层运行**, 独立于任何
  模型级内容筛选器，对工具输入和输出进行筛查。
- **MCP 审批.** `tools/list` 会报告每个工具的策略。对于 **，toolbox 端点**
  不会 `tools/call` 阻止 `require_approval="always"`；因此 <strong>智能体运行时</strong> 必须暂停并等待
  用户在每次调用前作出决定。不要用一概“永不要求”的设置覆盖适配器的元数据策略。请参阅
  。 [强制执行工具审批](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **专用网络.** Toolbox 支持虚拟网络配置，适用于需要
  让流量留在其网络内部的企业。
- **可见性.** 由于工具集中编入目录，你终于能够清点
  现有工具及其使用者。

---

## 动手练习

1. **重构课程 4.** 课程 4 的智能体将 Microsoft Learn MCP 工具硬编码在代码中。设想一下，你会如何
   将该工具移入 `agent-tools` toolbox，并将 `main.py` 重定向到 toolbox 使用者
   端点。需要对 `main.py`做哪些更改？哪些内容不再需要放在那里？
2. **设计版本升级.** 你需要向一个由五个智能体使用的在线 toolbox 添加 Web Search 工具。
   描述创建 → 测试 → 晋级的流程，并解释为什么这五个智能体都
   不需要重新部署。
3. **选择身份验证身份.** 对于通过 toolbox 调用基于 OAuth 的 MCP 工具的托管智能体，
   请列出哪些身份需要 **Foundry User** 角色，并说明原因。
4. **护栏放置位置.** 解释模型级内容筛选器与
   toolbox 护栏之间的区别，并举出一个必须专门使用 toolbox 护栏的场景。

---

## 相关主题：技能

Toolbox 共享的是 <strong>工具</strong> (（智能体可以调用的内容）)。 <strong>技能</strong> 共享的是 <strong>指令</strong> (（智能体要遵循的、带版本的知识包）). [课程 14](../lesson-14-memory-and-skills/README.md) (预览版) 会比较两者，并演示如何创建和管理技能版本。

---

## 资源

- [在 Foundry 中创建、测试和部署 toolbox](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具目录 — Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [Microsoft Agent Framework — Microsoft Foundry 提供程序 (工具)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [护栏概览](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [在 VS Code 中开始使用 Foundry (Foundry Toolkit)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [模型上下文协议](https://modelcontextprotocol.io/)
- [Foundry Agent Service 概览](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能体](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示智能体中使用 Microsoft Copilot harness (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告和托管智能体弹性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驱动的 Copilot Studio 智能体](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较 Microsoft 365 Copilot 的声明式代理和自定义引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)

---

**上一页:** [第 5 课 — 生产环境托管代理](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一页:** [第 7 课 — 多代理与 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->