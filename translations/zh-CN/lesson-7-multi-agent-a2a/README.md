# 第 7 课：多智能体编排与智能体间通信 (A2A)

作者： [第 6 课](../lesson-6-toolbox/README.md) 中，你可以构建受治理的工具和托管智能体。
但真实系统很少只使用 <strong>一个</strong> 智能体。随着规模扩大，你会组合 <strong>多个</strong> 智能体——其中一些由你
拥有，一些由其他团队拥有，还有一些完全运行在其他组织中。本课将介绍
智能体如何 <strong>协同工作</strong>.

你已经在
[第 2 课的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中了解了一种多智能体设计形式： <strong>移交</strong>
模式，其中分诊智能体会将请求路由给 <strong>单个进程内的</strong>. 本课将更进一步，
再上一个层级，介绍 **智能体间通信 (A2A)**, 这是面向独立运行的智能体的开放协议，它们作为
<strong>联网服务</strong> 运行，并跨进程、团队和组织边界相互调用。

## 学习目标

完成本课后，你将能够：

- 说明 <strong>进程内编排</strong> (移交/工作流) 与
  **智能体间 (A2A)** 通信之间的区别，并选择合适的方式。
- 描述 A2A 的构建块： <strong>智能体卡片</strong>, <strong>技能</strong>, <strong>任务</strong>, 和 <strong>发现</strong>.
- <strong>将</strong> Microsoft Agent Framework 智能体作为 A2A 服务公开 `A2AExecutor`.
- <strong>将</strong> 远程智能体作为联网对等方使用 `A2AAgent`.
- 将企业级考量应用于 A2A： **安全性、身份、治理、可观测性和成本**.

---

## 先决条件

1. 已完成 [第 2 课](../lesson-2-agent-development/README.md) (智能体开发与编排).
2. 对于 <strong>服务器</strong>, 需要一个 **Microsoft Foundry** 项目，并配置一个 `gpt-5-codex` 部署，以及
   **Azure CLI** 并已完成身份验证 `az login`。本地客户端无需 Azure 凭据。
3. **Python 3.12+** 并已安装课程依赖项 (`python -m pip install -r requirements.txt`
   （在代码仓库根目录中）)。该 `agent-framework-a2a` <strong>适配器</strong> 目前为预览版；示例使用
   1.x A2A Python SDK 及其 `http-server` 扩展，并使用 Uvicorn 提供 HTTP 服务。
4. 设置 `FOUNDRY_PROJECT_ENDPOINT` 在根目录中 `.env`。如果你的代码模型部署使用自定义
   名称，请将 `FOUNDRY_CODING_MODEL` 设置为该名称；默认值为 `gpt-5-codex`.

---

## 1. 智能体协同工作的两种方式

并不存在唯一的“多智能体”模式。应根据你的 <strong>边界</strong>:

| 模式 | 智能体的运行位置 | 连接方式 | 适用场景 |
|---------|------------------|------------------|----------|
| **移交 / 工作流** (第 2 课) | 单个进程、单个代码库 | 内存中的图 (`HandoffBuilder`, `WorkflowBuilder`) | 所有智能体均由你拥有并一同部署。 |
| **智能体间通信 (A2A)** (本课) | 独立服务，生命周期各不相同 | 开放的 **A2A 协议** 通过 HTTP 通信，并通过 <strong>智能体卡片</strong> | 智能体由不同团队/或组织拥有、独立扩展，或使用不同框架编写。 |

移交关注的是 <strong>应用程序内部的路由</strong>. A2A 关注的是 **将智能体组合为
独立服务** ——这相当于智能体领域从函数调用转向微服务。

你将在这里构建的自定义多智能体编排和联网 A2A 对等智能体，属于 Foundry 中的
<strong>托管智能体</strong> 路径；Microsoft 365 Copilot <strong>自定义引擎智能体</strong> 也支持
智能体间场景。
Microsoft Copilot 运行框架 **(预览版)** 在 Foundry 中可以委托给内置子智能体，但
这与独立部署、联网的 A2A 对等智能体并非同一种边界。
Foundry 的 [托管式 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是调用 <strong>远程</strong> 智能体的另一种方式： `a2a` 协议 1.0 已正式发布；
`a2a_preview` 协议 0.3 仍处于预览阶段。在本课中，你将自行运行 <strong>服务器和客户端</strong>;
示例不会部署它们中的任何一方。

```mermaid
flowchart LR
    subgraph INPROC["In-process orchestration (Lesson 2)"]
        T[Triage] --> E[Employee Search]
        T --> L[Learning]
        L --> C[Coding]
    end

    subgraph A2A["Agent-to-Agent (this lesson)"]
        O[Orchestrator Agent] -->|A2A protocol| S1[Coding Assistant<br/>Team A · own URL]
        O -->|A2A protocol| S2[HR Agent<br/>Team B · own URL]
        O -->|A2A protocol| S3[Partner Agent<br/>another org]
        S1 -.publishes.-> AC[(Agent Card)]
    end
```

> **它们可以组合使用.** 你使用 `HandoffBuilder` 构建的编排器可以让 **远程 A2A 智能体**
> 作为参与者——将请求路由到它们自身运行在任意位置的服务。

---

## 2. A2A 的构建块

A2A 是一种 <strong>开放协议</strong> (并非 Microsoft 专属)，因此 Microsoft
Agent Framework、LangGraph、自定义代码或其他公司的技术栈都可以使用 A2A 智能体。需要了解四个概念：

- <strong>智能体卡片</strong> ——一种小型 JSON 文档，发布于
  `/.well-known/agent-card.json`，用于公布智能体的 **名称、描述、URL、版本、
  技能和功能<strong>. 客户端通过它 </strong>发现** 远程智能体能做什么。
- <strong>技能</strong> ——声明智能体能够执行的操作 (`id`, `name`, `description`, `tags`,
  `examples`)。客户端 (和模型) 会利用这些信息判断是否调用该智能体。
- <strong>任务</strong> ——服务可以直接返回消息，也可以将请求作为 <strong>任务</strong> (提交 →
  处理中 → 已完成/失败)。此服务器会在内存中跟踪任务，并将智能体的
  流式文本作为 <strong>产物</strong>: 发布——这是客户端从已完成任务中读取的输出。
- <strong>发现</strong> ——客户端只需获得一个 URL，即可获取智能体卡片并了解如何调用该智能体。

---

## 3. 将智能体作为 A2A 服务公开—— `a2a_server.py`

在 **构建/并提供服务** 部分会将编码助手封装为 `A2AExecutor`。在
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 中，智能体卡片会
声明 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：客户端
既能获知消息发送位置，也能了解如何对消息编码。此外，服务器还会挂载两个路由：

```python
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from starlette.applications import Starlette

# `agent`, `card`, and `FoundryTextExecutor` come from the server sample.
handler = DefaultRequestHandler(
    agent_executor=FoundryTextExecutor(agent, stream=True),
    task_store=InMemoryTaskStore(),
    agent_card=card,
)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])
```

请注意，智能体代码 <strong>没有改变</strong> — `A2AExecutor` 会将现有智能体适配到该协议。
示例中的 `FoundryTextExecutor` 保留了 Responses 流中的一个细节：最终的
文本快照 <strong>会替换</strong> 流式片段，而不是再次追加答案。
智能体卡片让智能体 <strong>可被发现</strong> ，任何 A2A 客户端都能发现它。

---

## 4. 使用远程智能体—— `a2a_client.py`

在 <strong>使用</strong> 部分中，通过 URL 连接到远程智能体， **按 URL**, 获取其智能体卡片，并像调用本地智能体一样调用它。参见
。 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
import httpx
from a2a.client import A2ACardResolver
from agent_framework.a2a import A2AAgent

async with httpx.AsyncClient(timeout=60) as http:
    card = await A2ACardResolver(http, url).get_agent_card()
    async with A2AAgent(agent_card=card, http_client=http) as remote_agent:
        result = await remote_agent.run("Write a Python function that reverses a string.")
        print(result.text)
```

这里 `url` 是受信任服务器的基 URL。仅传入 `url` 给 `A2AAgent` 则会构造
一个最简卡片，而不会获取已发布的卡片。

这正是 A2A 的意义所在：从调用方的角度看，远程智能体与其他任何
`agent_framework` 智能体一样，因此你可以将它放入工作流或将任务移交给它——尽管它运行
在不同的进程和机器上，且由不同团队拥有。

### 端到端运行

在 <strong>代码仓库根目录</strong>, 中使用课程环境，在两个终端分别运行以下命令。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

你将看到编码助手的响应通过 A2A 协议传回。在浏览器中打开
`http://localhost:9000/.well-known/agent-card.json` 即可查看已发布的智能体卡片。
如果端口 9000 已被占用，请同时修改 `A2A_PORT` 和 `A2A_SERVER_URL` 中的值 `.env`。将 `A2A_HOST`
保留为 loopback 地址：此演示 <strong>没有身份验证</strong>. 使用 Ctrl+C 停止服务器。

**无需 Azure:** 运行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
测试会在可用的 loopback 端口上启动服务器，发现智能体卡片，并通过
发送真实的 JSON-RPC 请求 `A2AAgent`。只有由模型驱动的智能体会被确定性智能体替代。

---

## 5. 企业级考量

将智能体变为联网服务会带来与任何分布式系统相同的考量——
此外还有一些 AI 特有的问题：

- **身份与身份验证.** 智能体卡片中的 `security_schemes` 和 `security_requirements`
  **用于描述身份验证，**, 但并不会强制执行身份验证。部署前应强制实施身份验证，并
  授权每个调用方访问其任务和上下文 ID。客户端可以通过
  `auth_interceptor`附加凭据；联网对等方应使用 HTTPS 和受信任的智能体 URL。
- **治理.** 将 A2A 与 [第 6 课的 Toolbox](../lesson-6-toolbox/README.md)结合使用：远程
  智能体可以作为 **A2A 工具** 发布到受治理的工具箱中，以便集中应用 RBAC、凭据注入，
  和防护栏策略。
- **可观测性.** 请求现在会跨越进程边界，因此应在调用过程中传递跟踪信息。
  在 [Foundry 可观测性 / 中启用 OpenTelemetry](../lesson-3-agent-evals/README.md) ，并在 <strong>编排器</strong> 以及每个远程智能体
  上启用，以便获得一条端到端跟踪记录。
- **版本控制.** 智能体卡片包含 `version`。应将其视为 API：新增内容是安全的；
  如果要破坏技能契约，则需要发布新版本，并为使用方留出迁移时间。
- **可靠性.** 远程智能体可能独立发生故障。应设置超时， (`A2AAgent(timeout=...)`) 并
  处理部分故障。 `InMemoryTaskStore` 重启会导致任务丢失；生产环境中的副本需要使用
  带所有权检查的共享持久化存储。
- **成本.** 远程智能体可能会进行零次、一次或多次模型调用。扇出可能使令牌
  开销成倍增加；应优先路由到 <strong>一个</strong> 合适的智能体，而不是向多个智能体广播。

如果智能体应在之后按计划或事件运行，而不是立即调用对等智能体，请参阅
[第 10 课：例程](../lesson-10-routines/README.md) (预览版).

---

## 动手练习

1. **添加第二个服务.** 复制 `a2a_server.py` 以公开 **employee-search** 智能体，并在端口
   9001 上运行，同时为其配置独立的智能体卡片和技能。启动两个服务，并让客户端分别调用它们。
2. **编排远程对等智能体.** 构建一个小型 `HandoffBuilder` (或简单路由器) ，其参与者
   包含两个 `A2AAgent`指向你这两个服务的项。将查询路由到合适的服务。
3. **为其添加安全保护.** 为客户端添加 `auth_interceptor` ，并要求服务器提供持有者令牌。
   缺少令牌时会出现什么问题？在生产环境中应将令牌存储在哪里？
4. **移交与 A2A.** 写两段简短的文字：何时应保留第 2 课中的进程内
   移交方式，何时又值得承担 A2A 带来的额外复杂性？请分别给出一个具体示例。

---

## 资源

- [自托管 A2A 智能体 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流功能与多智能体编排 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 协议规范](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [从 Foundry Agent Service 连接到 A2A 终结点](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能体](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [将 Microsoft Copilot 运行框架与提示智能体配合使用 (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot 运行框架公告与托管智能体复原能力](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot 运行框架提供支持的智能体](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较适用于 Microsoft 365 Copilot 的声明式智能体与自定义引擎智能体](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 连接到远程 A2A 智能体](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一课:** [第 6 课 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->