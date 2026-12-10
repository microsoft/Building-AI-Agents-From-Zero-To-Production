# 第 7 课：多智能体编排与智能体间通信 (A2A)

学完 [第 6 课](../lesson-6-toolbox/README.md) 后，你可以构建受治理的工具和托管智能体。
但实际系统很少只使用 <strong>一个</strong> 智能体。随着规模扩大，你需要组合 <strong>多个</strong> 智能体——其中有些由你
拥有，有些由其他团队拥有，还有些完全运行在其他组织中。本课介绍
智能体如何 <strong>协同工作</strong>.

你已在以下内容中了解过一种多智能体设计：
[第 2 课的 `agent-orchestration.py`](../lesson-2-agent-development/README.md)： <strong>交接</strong>
模式，即由分流智能体将任务路由给 <strong>同一进程内的专家智能体</strong>. 本课将
更进一步，介绍 **智能体间通信 (A2A)**, 这是一种开放协议，适用于作为独立
<strong>网络服务</strong> 运行，并跨进程、团队和组织边界相互调用的智能体。

## 学习目标

完成本课后，你将能够：

- 解释 <strong>进程内编排</strong> (交接/工作流) 与
  **智能体间通信 (A2A)** 的区别，并选择合适的方式。
- 描述 A2A 的基本组成部分： <strong>智能体卡片</strong>, <strong>技能</strong>, <strong>任务</strong>, 以及 <strong>发现</strong>.
- <strong>将</strong> Microsoft Agent Framework 智能体作为 A2A 服务公开，使用 `A2AExecutor`.
- <strong>使用</strong> 将远程智能体作为网络对等节点调用 `A2AAgent`.
- 将企业级考量应用于 A2A： **安全、身份、治理、可观测性和成本**.

---

## 先决条件

1. 已完成 [第 2 课](../lesson-2-agent-development/README.md) (智能体开发与编排).
2. 一个 **Microsoft Foundry** 项目，且已部署当前可用的模型 (例如 `gpt-5.1`，以及
   `gpt-5-codex` 供编码示例使用)。避免使用已退役的 GPT-4o / GPT-4.1。
3. **Azure CLI** 已完成身份验证： `az login`.
4. **Python 3.12+** ，并已安装课程依赖项 (`pip install -r ../requirements.txt`).
   第 7 课新增了预览版 `agent-framework-a2a`, `a2a-sdk`和 `uvicorn` 包。
5. `FOUNDRY_PROJECT_ENDPOINT` 和 `FOUNDRY_MODEL` 已在你的配置中设置 `.env` (参见课程 README).

---

## 1. 智能体协同工作的两种方式

“多智能体”模式并非只有一种。应选择与你的 <strong>边界</strong>:

| 模式 | 智能体的运行位置 | 连接方式 | 适用场景 |
|---------|------------------|------------------|----------|
| **交接 / 工作流** (第 2 课) | 单个进程、单个代码库 | 内存中的图 (`HandoffBuilder`, `WorkflowBuilder`) | 所有智能体都由你拥有并一起部署。 |
| **智能体间通信 (A2A)** (本课) | 独立服务，各自拥有独立的生命周期 | 通过 HTTP 使用开放的 **A2A 协议** ，通过 <strong>智能体卡片</strong> | 智能体由不同团队/组织拥有、独立扩缩容，或使用不同框架编写。 |

交接关注的是 <strong>应用内路由</strong>. A2A 关注的是 **将智能体组合作为
独立服务** ——相当于智能体领域从函数调用转向微服务。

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

> **两者可以组合使用.** 使用 `HandoffBuilder` 构建的编排器可以让 **远程 A2A 智能体**
> 参与其中——通过进程内路由调用可在任意位置运行的服务。

---

## 2. A2A 的基本组成部分

A2A 是一种 <strong>开放协议</strong> (并非 Microsoft 专属)，因此 A2A 智能体可由 Microsoft
Agent Framework、LangGraph、自定义代码或其他公司的技术栈调用。有四个重要概念：

- <strong>智能体卡片</strong> ——发布于以下位置的小型 JSON 文档：
  `/.well-known/agent-card.json`，用于声明智能体的 **名称、描述、URL、版本、
  技能和能力<strong>. 客户端通过它 </strong>发现** 远程智能体能做什么。
- <strong>技能</strong> ——智能体声明能够执行的操作 (`id`, `name`, `description`, `tags`,
  `examples`)。客户端 (和模型) 据此决定是否调用它。
- <strong>任务</strong> ——对 A2A 智能体的一次调用是一个 <strong>任务</strong> ，具有自己的生命周期 (已提交 → 处理中 →
  已完成/失败)。服务器在 <strong>任务存储</strong>; 中跟踪任务；支持流式更新。
- <strong>发现</strong> ——客户端只需获得一个 URL，即可获取智能体卡片并知道如何调用该智能体。

---

## 3. 将智能体作为 A2A 服务公开—— `a2a_server.py`

在 **构建/服务端** 一侧，使用以下组件包装任意 Microsoft Agent Framework 智能体： `A2AExecutor` ，并将其挂载
到 A2A HTTP 应用中。参见 [`a2a_server.py`](../../../lesson-7-multi-agent-a2a/a2a_server.py)。关键连接代码如下：

```python
from agent_framework.a2a import A2AExecutor
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

agent = client.as_agent(name="coding-assistant", instructions="...")

agent_card = AgentCard(
    name="Coding Assistant",
    description="Generates runnable code samples...",
    url="http://localhost:9000/",
    version="1.0.0",
    capabilities=AgentCapabilities(streaming=True),
    default_input_modes=["text"],
    default_output_modes=["text"],
    skills=[AgentSkill(id="generate-code", name="Generate code",
                       description="Write a runnable code snippet.", tags=["code"])],
)

request_handler = DefaultRequestHandler(
    agent_executor=A2AExecutor(agent),
    task_store=InMemoryTaskStore(),
)
app = A2AStarletteApplication(agent_card=agent_card, http_handler=request_handler).build()
# served with uvicorn on port 9000
```

注意，智能体代码 <strong>无需更改</strong> — `A2AExecutor` 会将现有智能体适配到该协议。
智能体卡片使其能够 <strong>被发现</strong> ，供任何 A2A 客户端使用。

---

## 4. 调用远程智能体—— `a2a_client.py`

在 <strong>调用</strong> 一侧，通过 **URL**, 连接到远程智能体，获取其智能体卡片，并调用它，
就像调用本地智能体一样。参见 [`a2a_client.py`](../../../lesson-7-multi-agent-a2a/a2a_client.py):

```python
from agent_framework.a2a import A2AAgent

remote_agent = A2AAgent(name="remote-coding-assistant", url="http://localhost:9000")
result = await remote_agent.run("Write a Python function that reverses a string.")
print(result.text)
```

这正是 A2A 的核心：从调用方的角度看，远程智能体的行为与其他
`agent_framework` 智能体一样，因此可以将其放入工作流或向其交接任务——即使它运行在
不同的进程、不同的机器上，并由不同的团队拥有。

### 端到端运行

```bash
# Terminal 1 — start the A2A service
python a2a_server.py

# Terminal 2 — call it
python a2a_client.py "Write a Python function that reverses a string."
```

你会看到编码助手的响应通过 A2A 协议传来。打开
`http://localhost:9000/.well-known/agent-card.json` 即可在浏览器中查看已发布的智能体卡片。

---

## 5. 企业级考量

将智能体转变为网络服务，会带来与任何分布式系统相同的考量——
此外还有一些 AI 特有的考量：

- **身份与身份验证.** 切勿在未进行身份验证的情况下公开 A2A 智能体。智能体卡片包含
  `security` / `security_schemes`，而 `A2AAgent` 接受一个 `auth_interceptor` ，以便调用方附带
  凭据 (OAuth 不记名令牌、API 密钥)。在生产环境中使用 Entra ID / 托管标识进行
  服务间身份验证；将服务置于网关后面。
- **治理.** 将 A2A 与 [第 6 课的 Toolbox](../lesson-6-toolbox/README.md)结合使用：可以将远程
  智能体作为 **A2A 工具** 发布到受治理的工具箱中，以便集中应用 RBAC、凭据注入
  和防护策略。
- **可观测性.** 请求现在会跨越进程边界，因此需要在调用过程中传播跟踪信息。
  在 [Foundry Observability / OpenTelemetry](../lesson-3-agent-evals/README.md) 上启用 <strong>两端</strong> ，即
  编排器和每个远程智能体，以获得完整的端到端跟踪。
- **版本管理.** 智能体卡片包含 `version`。应像管理 API 一样管理它：新增内容的更改是安全的；
  破坏技能契约的更改需要新版本，并为使用方提供迁移窗口。
- **可靠性.** 远程智能体会各自独立地发生故障。设置超时 (`A2AAgent(timeout=...)`)，处理
  部分故障，并避免一个缓慢的对等节点阻塞整个编排。
- **成本.** 每次远程智能体调用都会单独调用模型。扇出会成倍增加令牌消耗——
  应为此做好预算，并优先将请求路由给 <strong>一个</strong> 最合适的智能体，而不是广播给多个智能体。

---

## 动手练习

1. **添加第二个服务.** 复制 `a2a_server.py` ，在端口上公开 **employee-search** 智能体，端口为
   9001，并为其配置独立的智能体卡片和技能。运行两个服务，让客户端分别调用它们。
2. **编排远程对等节点.** 构建一个小型 `HandoffBuilder` (或普通路由器) ，其参与者
   包括两个 `A2AAgent`实例，分别指向你的两个服务。将查询路由到正确的服务。
3. **保护服务.** 向客户端添加一个 `auth_interceptor` ，并在服务器端要求提供不记名令牌。
   如果缺少令牌，哪些功能会出错？在生产环境中应将令牌存储在哪里？
4. **交接与 A2A.** 写两段简短文字：什么情况下应保留第 2 课中的进程内
   交接，什么情况下 A2A 带来的额外复杂性是值得的？各给出一个具体示例。

---

## 资源

- [智能体间通信 (A2A) ——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/a2a)
- [多智能体编排——Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/user-guide/agent-orchestration/)
- [A2A 协议规范](https://a2a-protocol.org/)
- [A2A Python SDK (`a2a-sdk`)](https://github.com/a2aproject/a2a-python)
- [Foundry Agent Service——多智能体模式](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/connected-agents)

---

**上一课:** [第 6 课——Microsoft Toolbox](../lesson-6-toolbox/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->