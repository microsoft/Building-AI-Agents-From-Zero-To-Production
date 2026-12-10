# 课程 6：Microsoft Toolbox — 面向智能体的受治理工具

作者： [课程 5](../lesson-5-hosted-agents-production/README.md) 中运行
生产环境，并具备组织所需的存储和治理态势。但回顾一下
课程 4 中的智能体：每个工具都被 <strong>硬编码</strong> 到 `main.py` 中——Microsoft Learn MCP URL、
文件搜索向量存储等等。对于一个智能体来说，这样做没问题。但它 <strong>无法</strong> 扩展到拥有数十个智能体和团队的
组织。

本课将介绍 **Microsoft Toolbox，**: 这是 Foundry 用来让你定义一组精选
工具， <strong>一次定义</strong>, 集中 **管理，**, 并通过一个 **统一的、
受治理的终结点提供给任意智能体的方式**.

## 学习目标

完成本课后，你将能够：

- 说明 Toolbox 解决的工具泛滥问题。
- 描述 <strong>构建</strong> 和 <strong>使用</strong> 两大支柱，以及工具箱可以包含的工具类型。
- **使用 Foundry SDK 构建工具箱版本。** 通过单个 MCP 终结点，从 Microsoft Agent Framework 托管智能体
- <strong>使用</strong> 工具箱。
- 使用 <strong>版本控制</strong> 发布工具变更，无需更改智能体代码或重新部署。
- 应用 <strong>治理</strong>: RBAC、凭据注入和护栏 (RAI) 策略。

---

## 先决条件

1. 已完成 [课程 4](../lesson-4-agentdeployment/README.md) 最好也完成了
   [课程 5](../lesson-5-hosted-agents-production/README.md).
2. 一个 **Microsoft Foundry** 项目，并拥有创建和管理工具箱资源的权限。
3. **Azure CLI** 已完成身份验证： `az login`。Foundry 工具箱 API 需要以下
   `https://ai.azure.com/.default` 令牌范围 (（见下方代码）).
4. **Python 3.12+** 并已安装课程所需的依赖项 (`pip install -r ../requirements.txt`).
5. 一个当前可用且未退役的模型部署 (例如 `gpt-5.1`)。避免使用已退役的 GPT-4o / GPT-4.1。

---

## 1. 问题：工具泛滥

单个智能体可能依赖许多工具——REST API、MCP 服务器、连接器和流——每个工具
都有自己的身份验证模式和负责团队。随着你在组织内扩大规模：

- 各团队 **会独立地重复实现相同的工具，** 各自为政。
- <strong>凭据会在不同智能体和代码仓库中重复</strong> 存储。
- <strong>治理变得不一致</strong> ——每个智能体都自行执行 (或忽略) 策略。
- 对现有工具及其使用者 **几乎没有可见性，** 难以了解工具的情况。

开发者受阻——不是因为模型能力不足，而是因为 **工具集成变成了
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

企业已经具备所需的基础设施——网关、凭据保管库、策略、可观测性。
所缺少的是一种开发者体验，能够将这些基础设施打包成 **可复用、
易发现且默认受治理的资源**. 这就是 Toolbox。

---

## 2. 什么是 Toolbox

一个 **Toolbox** 是一个 **由 Foundry 管理的资源。**. 你只需定义一次精选工具集，就可以在 Foundry 中集中管理
这些工具，并通过 **一个兼容 MCP 的终结点** 提供给任何
智能体使用。运行时，平台会处理 **凭据注入、令牌刷新和
企业策略执行**.

由于工具箱是一个受管理的资源，你可以添加、删除或重新配置工具， **而无需
更改智能体中的代码** ——智能体始终连接到同一个终结点。

Toolbox 通过四大支柱覆盖工具的生命周期； <strong>构建</strong> 和 <strong>使用</strong> 目前已推出：
目前：

| 支柱 | 状态 | 功能 |
|--------|--------|-----------------|
| <strong>构建</strong> | 现已推出 | 选择工具、集中配置身份验证，并发布任何团队都可以使用的可复用工具箱。 |
| <strong>使用</strong> | 现已推出 | 将任何智能体连接到一个兼容 MCP 的终结点，以动态发现并调用工具箱中的所有工具。 |

使用范围是 **开放的：**: 任何兼容 MCP 的运行时或客户端都可以使用工具箱——
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自定义代码。

### 工具箱可包含的工具类型

Web 搜索 · MCP · Azure AI Search · 代码解释器 · 文件搜索 · OpenAPI · **智能体到智能体
(A2A)** · Fabric IQ · 工具搜索 · Work IQ · 浏览器自动化 · 技能引用，以及可
**护栏 (RAI) 策略** 应用于工具箱层。

> **提示:** 为 `description` 添加 <strong>每个</strong> 工具添加描述，这样模型就能选择合适的工具。工具箱
> 最多允许 <strong>每种类型有一个未命名工具</strong> ——同一类型的其他实例都需要提供
> 唯一的 `name`名称，否则会产生 `invalid_payload` 错误。

---

## 3. 构建工具箱

可通过 Foundry SDK (Python/.NET/JavaScript)、REST API、 `azd`以及
**用于 VS Code 的 Microsoft Foundry Toolkit**. 来管理工具箱。以下是 Python (`azure-ai-projects`) 示例：

```python
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import MCPTool, ToolboxSearchPreviewTool, WebSearchTool

endpoint = "https://<your-foundry-account>.services.ai.azure.com/api/projects/<your-project>"
project = AIProjectClient(endpoint=endpoint, credential=DefaultAzureCredential())

toolbox_version = project.toolboxes.create_toolbox_version(
    name="agent-tools",
    description="Web search + an MCP server + tool search",
    tools=[
        WebSearchTool(),
        MCPTool(
            server_label="myserver",
            server_url="https://your-mcp-server.example.com",
            require_approval="never",
            project_connection_id="my-key-auth-connection",  # credentials live in Foundry
        ),
        ToolboxSearchPreviewTool(),
    ],
)
print(f"Created toolbox: {toolbox_version.name}, version: {toolbox_version.version}")
```

请注意，你 <strong>不</strong> 会这样做：不会在智能体中存放机密。凭据由 Foundry
<strong>连接</strong> (`project_connection_id`) 持有，并由平台在调用时注入。

> **预览说明.** 工具箱 <strong>管理</strong> (（创建/和更新版本）) 目前为预览功能。
> 上文所示的 `project.toolboxes.*` 操作已在预览版 SDK、REST API `azd`,
> 以及 **用于 VS Code 的 Foundry Toolkit** 中提供——这些操作 <strong>不</strong> 在本课程其他部分使用的固定版本 `azure-ai-projects` 中提供。
> 请将上面的代码片段视为构建步骤的示例；如需通过点击完成操作，请在
> Foundry 门户 <strong>中</strong> 或使用 **Foundry Toolkit**. 创建工具箱。
> <strong>使用</strong> 这一步目前可使用本课程固定版本的 SDK。

---

## 4. 在智能体中使用工具箱

工具箱会提供一个 **MCP 终结点。**. 有两种模式：

| 角色 | 终结点 | 适用场景 |
|------|----------|-------------|
| <strong>工具箱使用者</strong> | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 连接智能体。始终提供 **默认版本。**. |
| <strong>工具箱开发者</strong> | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在发布前测试特定版本。 |

> **将智能体连接到 <em>使用者</em> 终结点.** 由于该终结点始终提供默认版本，你
> 可以发布新版本， **而无需更改智能体代码或重新部署。**.

### 与 Microsoft Agent Framework 托管智能体集成

回想一下，课程 4 中的智能体添加了一个硬编码的 MCP 工具，使用的是 `client.get_mcp_tool(...)`。使用
Toolbox 时，你只需将 <strong>一个</strong> `MCPStreamableHTTPTool` 指向工具箱终结点——智能体就会
获得 <strong>工具箱中的每个</strong> 工具，并由中央统一治理：

```python
import httpx
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from agent_framework import MCPStreamableHTTPTool

# Auth: Foundry toolbox requires the https://ai.azure.com/.default scope
credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, "https://ai.azure.com/.default")
http_client = httpx.AsyncClient(auth=_ToolboxAuth(token_provider), timeout=120.0)

TOOLBOX_ENDPOINT = os.environ["TOOLBOX_ENDPOINT"]  # platform-injected at runtime

mcp_tool = MCPStreamableHTTPTool(
    name="toolbox",
    url=TOOLBOX_ENDPOINT,
    http_client=http_client,
    load_prompts=False,
)

agent = chat_client.as_agent(
    name="my-toolbox-agent",
    instructions="You are a helpful assistant with access to Foundry toolbox tools.",
    tools=[mcp_tool],
)
```

对应的 `.env` (说明：使用 <strong>当前的</strong> 模型，例如 `gpt-5.1`, <strong>而不是</strong> 已退役的
`gpt-4o`):

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
AZURE_AI_MODEL_DEPLOYMENT_NAME=gpt-5.1
```

> **先进行验证.** 在接入完整智能体之前，先将 MCP 客户端 SDK 连接 (`pip install mcp`) 到
> 特定 <strong>版本的</strong> 终结点，并列出工具，确认它们能按预期加载。

### 运行使用示例

本课提供了一个可运行的使用端示例， [`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py)。该示例使用
了与 `FoundryChatClient.get_mcp_tool(...)` 课程 2 相同的
模式，但将唯一的 MCP 工具指向你的 <strong>工具箱</strong> 终结点，因此智能体可以获得工具箱中所有受治理的工具：

```bash
# In your .env, set TOOLBOX_ENDPOINT to your toolbox consumer endpoint, then:
python lesson-6-toolbox/toolbox_agent.py
```

打开打印出的 `http://localhost:8096` URL，并提出一个会调用你某个
工具箱工具的问题。然后在工具箱中添加或升级一个工具，再次提问—— **无需更改此处的
代码** ——即可看到集中治理和版本控制的实际效果。

---

## 5. 版本控制：安全地发布工具变更

Toolbox 版本控制让你能够明确控制变更何时生效：

1. <strong>创建</strong> 一个包含更新后工具集的新工具箱版本。
2. <strong>使用</strong> 该版本特定的 (开发者) 终结点进行测试。
3. **在准备就绪后，将其** 发布 `default_version` 到

所有指向 <strong>使用者</strong> 终结点的智能体都会自动采用已发布的版本—— **无需
更改代码，也无需重新部署**. (你创建的第一个版本会自动发布为默认版本。)

这相当于工具治理领域的蓝/绿部署：你先隔离验证变更，
然后一次性为所有使用者切换默认版本。

---

## 6. 治理：Toolbox 如何提升管控能力

Toolbox **默认即受治理。**. 你需要了解的治理手段：

- **RBAC.** 为每个身份授予项目上的 **Foundry 用户** 角色：包括负责管理工具箱版本的 **开发者，** 负责
  管理工具箱版本的智能体托管标识， <strong>以及</strong> (在运行时调用工具的托管智能体所用的标识，
  运行时)；对于 OAuth 流程，还包括 <strong>被代理其身份的最终</strong> 用户。
- **集中管理凭据.** 工具凭据存放在 Foundry **连接中，**, 而不是智能体代码
  或 `.env` 文件里。平台会在运行时注入凭据并刷新令牌。
- **护栏 (RAI 策略).** 通过
  `policies.rai_config.rai_policy_name`将具名的负责任 AI 策略附加到工具箱版本。该策略会在 <strong>工具箱层</strong>, 独立运行，不受任何
  模型级内容筛选器的影响，并筛查工具输入和输出。
- **MCP 审批.** 针对每个工具的 `require_approval` 控件，用于决定 MCP 工具调用是否需要审批——
  这与你在 [课程 5 第 7 节](../lesson-5-hosted-agents-production/README.md#7-hosted-mcp-tools--approval-workflows).
- **中看到的审批工作流概念相同。.** 专用网络
  Toolbox 支持虚拟网络配置，适用于需要
- **将流量保留在其网络内部的企业。.** 可见性
  由于工具在中央目录中统一登记，你终于可以清点现有工具并了解其使用者。

---

## 实践练习

1. **重构课程 4 的智能体.** 课程 4 的智能体将 Microsoft Learn MCP 工具硬编码其中。请简要说明你会如何
   将该工具移入 `agent-tools` 工具箱，并将 `main.py` 智能体重新指向工具箱使用者
   终结点。哪些内容需要更改 `main.py`？哪些内容不再需要放在那里？
2. **设计版本升级.** 你需要向一个由五个智能体使用的线上工具箱添加 Web 搜索工具。请描述创建 → 测试 → 发布的流程，并说明为什么这五个智能体都
   不需要重新部署。
   选择身份验证标识
3. **对于通过工具箱调用基于 OAuth 的 MCP 工具的托管智能体，列出哪些身份需要.** Foundry 用户
   角色，以及原因。 <strong>护栏</strong> 说明模型级内容筛选器与
4. **工具箱护栏之间的区别，并举例说明在哪种情形下必须使用工具箱护栏。.** 资源
   在 Foundry 中创建、测试和部署工具箱

---

## 工具目录 — Foundry Agent Service

- [Microsoft Agent Framework — Microsoft Foundry 提供程序](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [工具](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [护栏概述 (在 VS Code 中开始使用 Foundry)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [模型上下文协议 (上一页)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [课程 5 — 生产环境中的托管智能体](https://modelcontextprotocol.io/)

---

**下一页:** [课程 7 — 多智能体与 A2A](../lesson-5-hosted-agents-production/README.md)
&nbsp;·&nbsp; **下一页:** [课程 7 — 多智能体与 A2A](../lesson-7-multi-agent-a2a/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->