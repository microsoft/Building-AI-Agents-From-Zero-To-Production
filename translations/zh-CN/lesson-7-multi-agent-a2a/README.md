# 课程 7：多智能体编排与智能体到智能体 (A2A)

作者： [课程 6](../lesson-6-toolbox/README.md) 你可以构建受治理的工具和托管智能体。
但实际系统很少只使用 <strong>一个</strong> 智能体。随着规模扩大，你会组合 <strong>多个</strong> 智能体——有些由你
负责，有些由其他团队负责，还有些完全运行在其他组织中。本课将介绍
智能体如何 <strong>协同工作</strong>.

你已经在
[课程 2 的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)中见过一种多智能体设计： <strong>交接</strong>
模式，其中分诊智能体会将请求路由给专门处理的智能体，且这些智能体都 <strong>位于同一个进程中</strong>. 本课将
再提升一个层次，介绍 **智能体到智能体 (A2A)**, 这一开放协议，适用于作为独立
<strong>网络服务</strong> 运行并跨越进程、团队和组织边界相互调用的智能体。

## 学习目标

学完本课后，你将能够：

- 说明以下两者之间的区别： <strong>进程内编排</strong> (交接/工作流) 以及
  **智能体到智能体 (A2A)** 通信，并选择合适的方式。
- 描述 A2A 的构建模块： <strong>智能体卡片</strong>, <strong>技能</strong>, <strong>任务</strong>, 和 <strong>发现</strong>.
- <strong>将</strong> Microsoft Agent Framework 智能体公开为 A2A 服务，并通过 `A2AExecutor`.
- <strong>使用</strong> 网络对等方的方式使用远程智能体，并通过 `A2AAgent`.
- 将企业方面的考量应用于 A2A： **安全性、身份、治理、可观测性和成本**.

---

## 先决条件

1. 已完成 [课程 2](../lesson-2-agent-development/README.md) (智能体开发与编排).
2. 对于 <strong>服务器</strong>, 需要一个 **Microsoft Foundry** 项目，并配置一个 `gpt-5-codex` 部署，以及
   **Azure CLI** 已完成身份验证 `az login`。本地客户端不需要 Azure 凭据。
3. **Python 3.12+** 并已安装课程所需依赖项 (`python -m pip install -r requirements.txt`
   从仓库根目录运行)。该 `agent-framework-a2a` <strong>适配器</strong> 目前为预发布版本；示例使用
   1.x A2A Python SDK 及其 `http-server` 附加组件，并使用 Uvicorn 提供 HTTP 服务。
4. 在根目录中设置 `FOUNDRY_PROJECT_ENDPOINT` 。如果你的代码模型部署使用自定义 `.env`名称，请将
   设置为该名称；默认值为 `FOUNDRY_CODING_MODEL` 。 `gpt-5-codex`.

---

## 1. 智能体协同工作的两种方式

不存在唯一的“多智能体”模式。请选择符合你的 <strong>边界</strong>:

| 模式 | 智能体的运行位置 | 连接方式 | 适用场景 |
|---------|------------------|------------------|----------|
| **交接 / 工作流** (课程 2) | 单个进程、单个代码库 | 内存中的图 (`HandoffBuilder`, `WorkflowBuilder`) | 你拥有所有智能体，并将它们一起部署。 |
| **智能体到智能体 (A2A)** (本课) | 不同的服务，各自独立的生命周期 | 开放的 **A2A 协议** 基于 HTTP，并通过 <strong>智能体卡片</strong> | 智能体由不同团队拥有/它们可以独立扩展，也可以使用不同框架编写。 |

交接关注的是 <strong>应用内部的路由</strong>. A2A 关注的是 **将智能体组合为
独立服务** ——这相当于智能体领域从函数调用转向微服务。

你将在这里构建的自定义多智能体编排和网络化 A2A 对等方，属于 Foundry 中的
<strong>托管智能体</strong> 路径；Microsoft 365 Copilot <strong>自定义引擎智能体</strong> 也支持
智能体到智能体的场景。
Microsoft Copilot harness **(预览版)** 可在 Foundry 中委派任务给内置子智能体，但
这与独立部署、联网的 A2A 对等方并不属于同一边界。
Foundry 的 [托管式 A2A 工具](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
是调用 <strong>远程</strong> 智能体的另一种方式： `a2a` 协议 1.0 已正式发布；
`a2a_preview` 协议 0.3 仍处于预览阶段。在此示例中，你将自行运行 <strong>服务器和客户端</strong>;
示例不会部署两者。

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

> **它们可以组合使用.** 你使用 `HandoffBuilder` 构建的编排器可以将 **远程 A2A 智能体**
> 作为参与者——进程内路由到可在任意位置运行的服务。

---

## 2. A2A 的构建模块

A2A 是一种 <strong>开放协议</strong> (并非 Microsoft 专有)，因此 Microsoft
Agent Framework、LangGraph、自定义代码或其他公司的技术栈都可以使用 A2A 智能体。以下四个概念很重要：

- <strong>智能体卡片</strong> ——一个小型 JSON 文档，发布于
  `/.well-known/agent-card.json`，用于公布智能体的 **名称、说明、URL、版本、
  技能和功能<strong>. 客户端通过它 </strong>发现** 远程智能体能做什么。
- <strong>技能</strong> ——声明智能体能够执行的操作 (`id`, `name`, `description`, `tags`,
  `examples`)。客户端 (和模型) 会据此判断是否调用该智能体。
- <strong>任务</strong> ——服务可以直接返回消息，也可以将请求作为 <strong>任务</strong> (提交 →
  处理中 → 已完成/失败)。此服务器会在内存中跟踪任务，并将智能体的
  流式文本作为 <strong>产物</strong>: 发布；客户端可从已完成的任务中读取输出。
- <strong>发现</strong> ——客户端只要获得 URL，就可以获取智能体卡片，并了解如何调用该智能体。

---

## 3. 将智能体公开为 A2A 服务—— `a2a_server.py`

构建和 **服务/端** 将代码助手包装为 `A2AExecutor`。在
[`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py), `create_app(agent, url)` 中做了两件事。首先，其智能体卡片
声明 `AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")`：客户端可以
获知消息应发送到哪里，以及如何对其编码。其次，服务器会挂载两个路由：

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

请注意，智能体代码 <strong>保持不变</strong> — `A2AExecutor` 则会将你现有的智能体适配为该协议。
示例中的 `FoundryTextExecutor` 保留了 Responses 流的一个细节：最终的
文本快照 <strong>会替换</strong> 流式片段，而不是再次追加答案。
智能体卡片让智能体变得 <strong>可发现</strong> ，从而可供任何 A2A 客户端使用。

---

## 4. 使用远程智能体—— `a2a_client.py`

使用 <strong>端</strong> 通过 URL 连接到远程智能体， **按 URL**, 获取其智能体卡片，并像调用本地智能体一样调用它。请参阅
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

此处 `url` 是受信任服务器的基本 URL。只传入 `url` 到 `A2AAgent` 会构造
最简卡片，而不是获取已发布的卡片。

这正是 A2A 的核心：从调用方的角度来看，远程智能体与任何其他
`agent_framework` 智能体无异，因此你可以将它加入工作流或将任务交给它——尽管它运行
在不同的进程和计算机上，并由不同的团队拥有。

### 端到端运行

请在两个终端中使用课程环境，从 <strong>仓库根目录</strong>, 运行以下命令。

```bash
# Terminal 1 — leave the server running
python lesson-7-multi-agent-a2a/a2a_server.py

# Terminal 2 — discover and call it
python lesson-7-multi-agent-a2a/a2a_client.py "Write a Python function that reverses a string."
```

你将看到代码助手的响应通过 A2A 协议返回。在浏览器中打开
`http://localhost:9000/.well-known/agent-card.json` 即可查看已发布的智能体卡片。
如果端口 9000 已被占用，请同时更改 `A2A_PORT` 和 `A2A_SERVER_URL` 中的值 `.env`。保持 `A2A_HOST`
使用环回地址：此演示 <strong>没有身份验证</strong>. 使用 Ctrl+C 停止服务器。

**无需 Azure:** 运行 `python -m unittest discover -s tests -p test_toolbox_a2a.py`。A2A
测试会在可用的环回端口上启动服务器，发现智能体卡片，并通过
发送真实的 JSON-RPC 请求 `A2AAgent`。确定性智能体仅替代由模型驱动的智能体。

---

## 5. 企业方面的考量

将智能体转变为网络服务会带来与任何分布式系统相同的考量，
此外还有一些 AI 特有的问题：

- **身份与身份验证.** 智能体卡片中的 `security_schemes` 和 `security_requirements`
  <strong>用于描述</strong>, 身份验证，但不会强制执行。部署前，请强制执行身份验证，并
  授权每个调用方使用其任务和上下文 ID。客户端可以通过一个
  `auth_interceptor`附加凭据；网络对等方应使用 HTTPS 和受信任的智能体 URL。
- **治理.** 将 A2A 与 [课程 6 的 Toolbox](../lesson-6-toolbox/README.md)结合使用：远程
  智能体可以作为 **A2A 工具** 发布到受治理的工具箱中，以便集中应用 RBAC、凭据注入
  和防护策略。
- **可观测性.** 请求现在会跨越进程边界，因此需要在整个调用过程中传递跟踪信息。
  为 [Foundry 可观测性 / 和 OpenTelemetry](../lesson-3-agent-evals/README.md) 启用 <strong>两端的</strong> 遥测：
  编排器以及每个远程智能体，从而获得单一的端到端跟踪。
- **版本控制.** 智能体卡片包含 `version`。应像对待 API 一样对待它：新增内容是安全的；
  若要破坏某项技能的契约，则需要采用新版本，并为使用方留出迁移窗口。
- **可靠性.** 远程智能体可能独立发生故障。请设置超时 (`A2AAgent(timeout=...)`) 并
  处理部分故障。 `InMemoryTaskStore` 会在重启时丢失任务；生产环境中的副本需要使用
  带所有权检查的共享持久化存储。
- **成本.** 远程智能体可能会进行零次、一次或多次模型调用。扇出可能使令牌
  开销倍增；最好路由到 <strong>一个</strong> 合适的智能体，而不是向许多智能体广播。

如果你希望智能体稍后按计划或事件运行，而不是立即调用对等方，请参阅
[课程 10：例程](../lesson-10-routines/README.md) (预览版).

---

## 动手练习

1. **添加第二个服务.** 复制 `a2a_server.py` 以便公开 <strong>员工搜索</strong> 智能体，并在端口
   9001 上运行，同时为其配置独立的智能体卡片和技能。启动两个服务，并让客户端分别调用它们。
2. **编排远程对等方.** 构建一个小型 `HandoffBuilder` (或简单路由器) ，其参与者
   包括两个 `A2AAgent`个指向这两个服务的 s。将查询路由到合适的服务。
3. **保护服务.** 向客户端添加 `auth_interceptor` ，并要求服务器提供持有者令牌。
   如果缺少令牌，会发生什么？在生产环境中应将令牌存储在哪里？
4. **交接与 A2A.** 写两段简短文字：什么情况下应保留课程 2 中进程内的
   交接，什么情况下 A2A 带来的额外复杂性才值得？请分别举一个具体例子。

---

## 资源

- [自行托管 A2A 智能体 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/hosting/self-hosting/a2a/)
- [工作流功能与多智能体编排 — Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/workflows/)
- [A2A 协议规范](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [从 Foundry Agent Service 连接到 A2A 终结点](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能体](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [将 Microsoft Copilot harness 与提示智能体配合使用 (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告与托管智能体的弹性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支持的智能体](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较适用于 Microsoft 365 Copilot 的声明式智能体和自定义引擎智能体](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [使用 Microsoft Agent Framework 连接远程 A2A 智能体](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/a2a)

---

**上一课:** [课程 6 — Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->