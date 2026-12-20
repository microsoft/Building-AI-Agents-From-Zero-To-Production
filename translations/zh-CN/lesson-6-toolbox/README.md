# 课程 6：Microsoft Toolbox — 面向代理的受治理工具

作者： [课程 5](../lesson-5-hosted-agents-production/README.md) 中运行托管代理
，并具备组织所需的存储和治理态势。但回顾一下
课程 4 <strong>硬编码</strong> 到 `main.py` ——Microsoft Learn MCP URL、
文件搜索向量存储，等等。对单个代理来说这没问题，但 <strong>无法</strong> 扩展到
拥有数十个代理和团队的组织。

本课程介绍 **Microsoft Toolbox**: ，这是 Foundry 用来定义精选
工具 <strong>一次</strong>, 集中 <strong>管理</strong>, 并通过 **单一、
受治理的终结点**. 的方式。 [Toolbox 服务现已正式发布](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-july-august-2026/);
但各个工具和客户端集成可能处于不同的发布状态。

## 学习目标

完成本课程后，你将能够：

- 说明 Toolbox 解决的工具泛滥问题。
- 描述如何构建、发现、使用和治理 Toolbox 工具。
- <strong>构建</strong> 使用 Foundry SDK 创建 Toolbox 版本。
- <strong>使用</strong> 通过单个 MCP 终结点，从本地 Microsoft Agent Framework 代理使用 Toolbox。
- 利用 <strong>版本控制</strong> 发布工具变更，无需更改代理代码或重新部署。
- 应用 <strong>治理</strong>: RBAC、凭据注入和防护措施 (RAI) 策略。

---

## 先决条件

1. 已完成 [课程 4](../lesson-4-agentdeployment/README.md) 最好也完成了
   [课程 5](../lesson-5-hosted-agents-production/README.md).
2. 一个 **Microsoft Foundry** 项目，并拥有创建和管理 Toolbox 资源的权限。
3. **Azure CLI** 已完成身份验证： `az login`。此示例会请求令牌，以便
   `https://ai.azure.com/.default` 使用你的开发者身份。
4. **Python 3.12+** 并安装了课程依赖项 (`python -m pip install -r requirements.txt`
   （从存储库根目录运行）).
5. 一个模型部署 (例如 `gpt-5.1`)。在根目录中的 `.env`文件里，将 `FOUNDRY_PROJECT_ENDPOINT`
   设置为你的项目终结点，并将 `FOUNDRY_MODEL` 设置为 <strong>部署名称</strong>.

---

## 1. 问题：工具泛滥

单个代理可能依赖许多工具——REST API、MCP 服务器、连接器和流——每个工具
都有自己的身份验证模型和负责团队。随着组织规模扩大：

- 各个团队 <strong>会独立地重复实现相同的工具</strong> 。
- <strong>凭据会在代理和代码库之间重复</strong> 。
- <strong>治理变得不一致</strong> ——每个代理都会自行执行 (或忽略) 策略。
- 而且 <strong>几乎看不到</strong> 有哪些工具，或谁在使用它们。

开发者进度受阻——不是因为模型能力不足，而是因为 **工具集成成了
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

企业已经具备基础设施——网关、凭据保管库、策略和可观测性。
缺少的是一种开发者体验，能够将这些基础设施封装成 **可复用、
可发现且默认受治理的内容**. 。这就是 Toolbox。

---

## 2. 什么是 Toolbox

Toolbox <strong>是一个</strong> 由 Foundry 管理的资源 **。你只需定义一次精选工具集，即可集中**. 在 Foundry 中管理它们，并通过
单个兼容 MCP 的终结点 **公开这些工具，供任何** 代理使用。运行时，平台会处理
凭据注入、令牌刷新和 **企业策略强制执行
。**.

由于 Toolbox 是一种托管资源，你可以添加、删除或重新配置工具， **而无需
更改代理中的代码** ——代理始终连接到同一个终结点。

《 [Toolbox 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview)
》介绍了使用工具的四种方式：

| 方面 | 功能 |
|--------|-----------------|
| <strong>构建</strong> | 选择工具、配置连接并发布版本。 |
| <strong>发现</strong> | 使用工具搜索查找相关工具，无需在每个模型请求中列出所有定义。 |
| <strong>使用</strong> | 将代理连接到一个兼容 MCP 的终结点，以发现和调用工具。 |
| <strong>治理</strong> | 集中管理访问权限、策略和版本晋级。 |

使用界面是 <strong>开放的</strong>: 任何兼容 MCP 的运行时或客户端都可以使用 Toolbox——
Microsoft Agent Framework、LangGraph、GitHub Copilot、Claude Code、Microsoft Copilot Studio，或
自定义代码。

Toolbox 可供不同类型的代理共享使用，并非仅供托管代理使用。
使用 Microsoft Copilot harness 的提示代理 **(预览版)** 可以调用 Toolbox，但它自己的
实例标识需要在项目中拥有 **Foundry User** 角色，该角色需独立于你的用户角色分配。
只有在代理创建后才分配该角色；请参阅
[harness 身份先决条件](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness#prerequisites).

### Toolbox 可包含的工具类型

Web Search · MCP · Azure AI Search · Code Interpreter · File Search · OpenAPI · **Agent-to-Agent
(A2A)** · Fabric IQ · Tool Search · Work IQ · Browser Automation · Skill 引用 (预览版)，以及在 Toolbox 层应用的
**防护措施 (RAI) 策略** 。

> **提示:** 使用不同的名称和清晰的描述，让模型能够区分相似的工具。
> 请查看 [Toolbox 指南](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/toolbox)
> ，了解各工具、区域、模型和客户端的支持情况。

---

## 3. 构建 Toolbox

使用课程中的 `azure-ai-projects` 包，搭配 `project.toolboxes.create_version` 以及
专用于 Toolbox 的工具类。以下示例会发布一个包含只读
Microsoft Learn 文档搜索功能的版本。 **运行此示例会写入你的 Foundry 项目。**. 如果你已经
有 Toolbox，请跳过此步骤并使用其使用者终结点。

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
密钥放入代理中。你也可以使用 REST API 管理 Toolbox， `azd`或使用 Foundry Toolkit。

---

## 4. 在代理中使用 Toolbox

Toolbox 会公开一个 **MCP 终结点**. 。有两种模式：

| 角色 | 终结点 | 适用场景 |
|------|----------|-------------|
| **Toolbox 使用者** | `{project_endpoint}/toolboxes/{name}/mcp?api-version=v1` | 连接代理。始终提供 <strong>默认版本</strong>. |
| **Toolbox 开发者** | `{project_endpoint}/toolboxes/{name}/versions/{version}/mcp?api-version=v1` | 在晋级前测试特定版本。 |

> **将代理连接到 <em>使用者</em> 终结点.** 。由于它始终提供默认版本，你
> 可以晋级新版本 **而无需更改代理代码或重新部署。**.

### 连接本地代理

[`toolbox_agent.py`](../../../lesson-6-toolbox/toolbox_agent.py) 使用 `FoundryToolbox`，由
预发布 `agent-framework-foundry-hosting` 包提供。与由模型服务调用的托管 MCP 工具不同，
此适配器在你的代理进程中运行。它会对 <strong>工具发现和</strong> 工具调用
进行身份验证，并将每个工具的 Toolbox 审批设置映射为 Agent Framework 审批请求。

```python
from agent_framework.foundry import FoundryChatClient, FoundryToolbox

# In the sample, `credential` is your AzureCliCredential and `endpoint` is TOOLBOX_ENDPOINT.
toolbox = FoundryToolbox(credential, url=endpoint)
agent = FoundryChatClient(credential=credential).as_agent(name="ToolboxAgent", tools=[toolbox])
```

在根目录中的 `.env`文件中设置这些变量。使用你自己的 Toolbox 所提供的可信 HTTPS 终结点：
适配器会向该 URL 发送 Foundry 持有者令牌。

```env
FOUNDRY_PROJECT_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>
TOOLBOX_ENDPOINT=https://<account>.services.ai.azure.com/api/projects/<project>/toolboxes/agent-tools/mcp?api-version=v1
FOUNDRY_MODEL=gpt-5.1
```

> **先验证.** 使用经过身份验证的 MCP 客户端和 <strong>特定版本的</strong> 终结点，并
> `tools/list` 检查工具名称。列出工具只能证明发现功能正常，并不能证明下游访问正常：晋级版本前，请测试一个
> 只读工具调用。

### 运行使用示例

在存储库根目录中运行：

```bash
python lesson-6-toolbox/toolbox_agent.py
```

打开本地 DevUI URL；该 URL 会显示为端口 **8096**. 如果出现提示，请使用
终端中显示的 DevUI 令牌；它仅用于此本地会话。对于上面的示例，请询问：“搜索 Microsoft
Learn，查找使用 Foundry Toolbox 的先决条件。”在批准搜索前，请检查工具名称和参数。如果发现或调用返回
或 `401` ，请检查是哪种身份 `403`在访问 Toolbox，以及哪种连接在访问其下游服务。
检查示例配置

如需 **在没有 Azure 的情况下**, 运行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`.
，它使用的是环回 MCP 服务器和合成令牌，而不是 Foundry 项目。

---

## 5. 版本控制：安全发布工具变更

Toolbox 版本控制让你能够明确控制变更何时生效：

1. <strong>创建</strong> 一个包含更新后工具集的新 Toolbox 版本。
2. <strong>使用</strong> 针对特定版本的 (开发者) 终结点进行测试。
3. <strong>晋级</strong> 到 `default_version` ，准备就绪后即可执行。

所有指向 <strong>使用者</strong> 终结点的代理都会自动获取已晋级的版本—— **无需
更改代码，也无需重新部署**. (。你创建的第一个版本会自动晋级为默认版本。)

这相当于工具治理中的蓝/绿部署：先在隔离环境中验证变更，
然后一次性为所有使用者切换默认版本。

---

## 6. 治理：Toolbox 如何改进控制

Toolbox <strong>默认即受治理</strong>. 。你应了解的治理手段：

- **RBAC.** 向 **Foundry User** 角色授予 Toolbox 项目中负责 <strong>管理版本的</strong> 开发者，以及在 OAuth 流程中其身份会被代理的每位
  最终用户 **。** 提示代理还需要在其自身实例身份上分配此角色。对于托管代理，
  请核实调用身份和连接的身份验证要求，不要假设你的
  开发者权限会延续到运行时。
  集中管理凭据
- **工具凭据存储在 Foundry.** 连接 **中，而非代理代码**, 或
  文件中。平台会在运行时注入凭据并刷新令牌。 `.env` 防护措施
- **RAI 策略 (通过).** 将具名的负责任 AI 策略附加到 Toolbox 版本。它会在
  `policies.rai_config.rai_policy_name`Toolbox 层 **独立运行，不受任何**, 模型级内容筛选器影响，并筛查工具输入和输出。
  MCP 审批
- **会报告每个工具的策略。Toolbox 终结点.** `tools/list` 不会 <strong>阻止</strong>
  对 `tools/call` 的调用： `require_approval="always"`代理运行时 <strong>必须暂停并等待</strong> 用户在每次调用前作出决定。不要用一概“永不要求”的设置覆盖适配器的元数据策略。请参阅
  强制执行工具审批
  。 [专用网络](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent#enforce-tool-approval).
- **Toolbox 支持虚拟网络配置，适用于需要.** 将流量保留在其网络内部的企业。
  可见性
- **由于工具在中央目录中编目，你终于可以清点.** 现有工具及其使用者。
  实践练习

---

## 1. 重构课程 4

1. **课程 4 中的代理将 Microsoft Learn MCP 工具硬编码在代码中。设想一下，你会如何.** 将该工具移入
   Toolbox，并将 `agent-tools` 重新指向 Toolbox 使用者 `main.py` 终结点。
   中有哪些内容会改变？哪些内容不再需要放在那里？ `main.py`2. 设计版本升级
2. **你需要为一个由五个代理使用的线上 Toolbox 添加 Web Search 工具。请描述创建 → 测试 → 晋级流程，并解释为何这五个代理都.** 不需要重新部署。
   3. 确定身份验证身份
   对于通过 Toolbox 调用基于 OAuth 的 MCP 工具的托管代理，请列出哪些身份需要拥有
3. **Foundry User.** 角色，并说明原因。
   4. 防护措施的放置位置 **说明模型级内容筛选器与 Toolbox 防护措施之间的区别，并举例说明在哪种情况下需要专门使用 Toolbox 防护措施。** 相关内容：技能
4. **Toolbox 共享.** 工具
   （代理可以调用的内容）。

---

## 技能

共享 <strong>指令</strong> (（代理遵循的、经过版本控制的知识包）。)课程 14 **（预览版）** 将比较二者，并展示如何创建和管理技能版本。 <strong>资源</strong> (在 Foundry 中创建、测试和部署 Toolbox). [工具目录 — Foundry Agent Service](../lesson-14-memory-and-skills/README.md) (Microsoft Agent Framework — Microsoft Foundry 提供程序) 工具

---

## 防护措施概述

- [在 VS Code 中开始使用 Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/toolbox)
- [Foundry Toolkit](https://learn.microsoft.com/azure/foundry/agents/concepts/tool-catalog)
- [模型上下文协议 (Foundry Agent Service 概述)](https://learn.microsoft.com/agent-framework/agents/providers/microsoft-foundry)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/azure/foundry/guardrails/guardrails-overview)
- [将 Microsoft Copilot harness 与提示代理配合使用 (（预览版）)](https://learn.microsoft.com/azure/ai-foundry/how-to/develop/get-started-projects-vs-code)
- [Microsoft Copilot harness 公告和托管代理弹性](https://modelcontextprotocol.io/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支持的代理](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [资源](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [创建、测试并在 Foundry 中部署 Toolbox (工具目录 — Foundry Agent Service)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Agent Framework — Microsoft Foundry 提供程序](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [工具](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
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