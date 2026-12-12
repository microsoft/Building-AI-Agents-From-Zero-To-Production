# 第 1 课：AI 智能体设计

在本课中，你将为一名开发者入职后的第一周设计一个助手。你将选择智能体类型，决定由谁负责专家之间的路由，并为每项入职任务匹配所需的工具和数据。

> **开始课程前.** 第一课是概念介绍——无需运行任何代码。
> 从 [第 2 课](../lesson-2-agent-development/README.md) 开始，你需要：一个 **Azure
> 订阅<strong> 并有权访问 </strong>Microsoft Foundry**, 一个已部署的 **`gpt-5.1` 模型**
> (`gpt-5-codex` 用于编码任务), **Python 3.12+**, 以及 **Azure CLI**
> (`az login`)。完整的 [所需内容](../README.md#what-you-need) 清单及相关链接，请参阅课程 README 中的
> 部分。

## 什么是 AI 智能体？

![什么是 AI 智能体？](../../../translated_images/zh-CN/what-are-ai-agents.47a544a1d03481ab.webp)

智能体使用模型和指令来决定如何完成任务。例如，当新员工询问“谁负责管理我的团队？”时，员工智能体应该查找答案，而不是猜测。

- **模型和指令:** 模型负责解读请求；指令说明它的工作内容，以及何时查询名录。
- **工具:** 工具让智能体能够执行模型以外的操作，例如搜索文件或通过 API 查询未解决的问题。
- **对话状态:** 状态会在多轮对话中保留上下文。要在不同对话之间记住信息，需要明确设计存储和检索机制；这不会自动发生。

## 选择智能体类型

在选择工具之前，先决定你需要自己负责智能体的哪些部分。Microsoft 会在各个平台中定义智能体
类型，因此 Foundry 提示智能体与 Microsoft 365 声明式智能体
并非可以互换的称呼。先从这个生产环境问题入手： **谁负责协调
以及运行时——Microsoft 还是你?** 协调逻辑负责选择下一步的模型调用、
工具、专家或审批步骤。托管并不一定意味着 Microsoft 负责协调
逻辑：托管智能体是在 Foundry 管理的基础设施上运行你的代码。

### 从平台和所有权边界入手

使用此概览，根据入职场景匹配所需的控制程度，而不是
默认选择灵活性最高的选项。

| 平台和选项 | 你提供的内容 | 谁负责协调和执行？ | 适用场景 |
|---|---|---|---|
| **Foundry Agent Service：提示智能体** | 模型、指令和受支持的工具，保存为版本化配置 | Foundry 运行智能体并协调其模型和工具；你通过 Responses API 调用它 | 指令和受支持的工具足以完成任务，无需自定义运行时代码 |
| **Foundry Agent Service：语音提示智能体** | 语音智能体的配置 | Foundry 管理协调；客户端通过 Voice Live 连接 | 你需要实时语音交互，但不想托管语音协调 |
| **Foundry Agent Service：托管智能体** | 你的代码和框架，打包为容器 | 你负责应用逻辑；Foundry 提供终结点、身份、扩缩、会话和可观测性 | 你需要自定义协调、中间件、状态、分支处理、人工审批或多智能体流程 |
| **Microsoft 365 Copilot：声明式智能体** | 指令、知识和操作 | Copilot 提供协调器和模型，无需额外托管引擎 | 你希望在 Copilot 现有的协调机制和 Microsoft 365 控制范围内扩展它 |
| **Microsoft 365 Copilot：自定义引擎智能体** | 你的模型和协调机制 | 你负责引擎，并在 Microsoft 365 之外安排托管 | 你需要复杂或自主的工作流，或智能体间协作 |

本课程使用 **Microsoft Foundry**. 托管智能体可以使用 Microsoft Agent Framework、
LangGraph、OpenAI Agents SDK 或其他框架；容器是部署边界，
并不要求使用某个特定的协调库。托管智能体的长时间运行韧性功能已于
正式发布，时间为 **2026 年 10 月 28 日**. 这一正式发布并不意味着每个
应用都会自动具备韧性：请在设计中处理恢复机制和重复操作。

直接调用 **Responses API** 是另一种选择，适用于由你的应用负责智能体
定义且不需要保存的智能体资源的情况。不要将此模式与部署
版本化提示智能体或托管应用混淆。Foundry 声明式工作流 (预览版) 已停止提供
时间为 **2026 年 12 月 1 日**; 新建自定义工作流时，请使用托管智能体中的代码式协调，并采用 Microsoft
Agent Framework。

### 将 Microsoft Copilot harness 视为一种运行时选择

Microsoft **Copilot harness** 提供由 Microsoft 管理的智能体循环。它会根据
工作进展选择步骤、调用工具、应用可复用技能、在沙盒中处理文件，并
将范围明确的工作委派给内置子智能体。它不是第四种 Foundry 智能体类型。

在 Foundry 中，该 harness 于 **2026 年 10 月 28 日进入公共预览**. 当你需要一个
<strong>提示智能体</strong> 来完成多步骤的工具、技能、文件或命令操作，又不想让
团队负责运行这一循环时，请选择它。该资源仍然是提示智能体，通过其专用的
Responses API 终结点调用。它支持文件系统、shell、网页抓取和子智能体
工具、打包在 `SKILL.md` 文件夹中的技能，以及兼容的 MCP 工具。每个对话都有一个
独立的沙盒工作区。

> **要点:** 在 Foundry 中，仅在创建智能体时 **(预览版)** 选择 Microsoft Copilot harness；
> 不支持切换现有智能体。此运行时不支持自带模型。Microsoft 不建议将此预览版用于生产工作负载。
> 生产工作负载。

在 [已保存智能体实验](../lesson-2-agent-development/saved-agents/README.md):
中比较这两种运行时：先向默认提示智能体索取清单，再让 harness 保存清单，并在下一轮对话中读取它。

Copilot Studio 也提供 Microsoft Copilot harness，可与其标准 harness 并用。
自然语言创作 **(预览版)** 取代了显式主题创作；技能取代
提示工具，钩子则取代用于生命周期行为的主题。它内置 Code
Interpreter 和记忆 **(预览版)**, 采用基于用量的计费方式，计费单位为 **Copilot Credits**.
Studio 的升级 **(预览版)** 可从标准智能体创建新的 harness 智能体；不要
假定 Foundry 的选择限制在所有平台上都完全相同。

### 将生产环境决策分别考虑

如果受支持的行为已足够，请选择由 Microsoft 管理的循环。如果你需要负责框架、
协调、中间件、依赖项或进程模型，请选择托管智能体。
无论哪种情况，部署前都要检查身份、工具权限、审批边界、跟踪和成本。
托管运行时并不会免除你对工具行为负责的义务。

对于 Microsoft 365 用户，声明式智能体继承 Microsoft 365 的安全性、合规性和
负责任 AI 控制措施。自定义引擎智能体让你拥有控制权，但引擎的安全
与合规责任也由你承担。Foundry 智能体还可以发布到 Microsoft
Teams 和 Microsoft 365 Copilot：用户在哪里接触智能体，并不能决定由谁负责其引擎。

> **要点:** 希望由 Microsoft 运行决策循环？请选择声明式智能体或 Foundry
> 提示智能体；接受其 **(预览版)** 条款后，也可以考虑在 Foundry 中使用 Copilot harness。需要自行负责该
> 循环？请选择自定义引擎智能体或 Foundry 托管智能体。

### 本课程为何使用托管智能体

你的开发者入职智能体涵盖 <strong>员工搜索</strong>, <strong>任务推荐</strong> 和
<strong>代码助手</strong> 等职责。Microsoft Agent Framework 让你负责它们之间的路由、
交接和多智能体协调，而不必依赖固定的托管循环。 **这就是
第 4 课部署托管智能体的原因.** 该部署有意从一个使用工具的智能体开始，涵盖员工搜索、学习和编码，
而不是实现完整的专家工作流；第 2–3 课讲解交接，第 7 课将增加网络连接的同级智能体。托管智能体保留了走向自定义
协调的路径，同时无需你自行管理托管基础设施。
，同时无需你自行管理托管基础设施。

## 我们的 AI 智能体用例

![我们要构建什么？](../../../translated_images/zh-CN/what-are-we-building.1ff3b9a752eb8570.webp)

本课程将构建一个 AI 智能体应用，帮助新开发者加入我们的 AI 智能体开发团队。!

在开展任何开发工作之前，创建成功的 AI 智能体应用的第一步，是明确界定用户将如何与 AI 智能体协作。

对于此应用，我们将采用以下场景：

**场景 1**:  一名新员工加入我们的组织，想进一步了解自己加入的团队，以及如何与团队成员联系。

**场景 2:** 一名新员工想知道最适合自己开始着手的第一项任务是什么。

**场景 3:** 一名新员工想收集学习资源和代码示例，以便开始完成这项任务。

## 确定工具和服务

现在我们已经创建了这些场景，下一步是将它们映射到 AI 智能体完成任务所需的工具和服务。

这属于上下文工程，因为我们将重点确保 AI 智能体在适当的时候拥有恰当的上下文，以完成任务。

让我们逐个分析场景，并通过列出每个智能体的任务、工具和预期结果，做好智能体设计。

![智能体设计](../../../translated_images/zh-CN/agent-design.07edb7ae37f47803.webp)

### 场景 1 - 员工搜索智能体

<strong>任务</strong> -   回答有关组织内员工的问题，例如入职日期、当前团队、所在地和上一职位。

<strong>工具</strong> - 当前员工名单和组织结构图的数据存储

<strong>预期结果</strong> - 能够从数据存储中检索信息，以回答一般组织问题和有关员工的具体问题。

### 场景 2 - 任务推荐智能体

<strong>任务</strong> - 根据新员工的开发经验，找出 1-3 个新员工可以着手处理的问题。

<strong>工具</strong> - GitHub MCP Server，用于获取未解决的问题并建立开发者档案

<strong>预期结果</strong> - 将开发者近期可见的提交与其指定存储库中的未解决问题相匹配。如果现有历史记录太短，无法提供建议，则说明缺少哪些信息。

### 场景 3 - 代码助手智能体

<strong>任务</strong> - 根据“任务推荐”智能体推荐的未解决问题，进行调研并提供资源、生成代码片段，以帮助员工。

<strong>工具</strong> - Microsoft Learn MCP，用于查找资源；用于生成自定义代码片段的编码模型。

<strong>预期结果</strong> - 如果你请求更多编码帮助，工作流会使用 Microsoft Learn MCP
查找资源，然后将任务交给编码智能体，由它生成代码片段并附上说明。
随附的编码示例使用模型生成代码；不会在 Code
Interpreter 中运行这些代码。

## 设计我们的智能体应用架构

现在我们已经定义了每个智能体，接下来创建架构图，以帮助我们了解各智能体如何根据任务协同工作或独立工作：

![智能体架构](../../../translated_images/zh-CN/agent-architecture.4fd5efa371e77a3c.webp)

在第 2 课中，GitHub 任务推荐器独立运行。如果你想研究或编写建议问题的代码，请将其复制到入职工作流中。工作流本身会在员工、学习和编码专家之间进行路由。

## 后续步骤

现在我们已经设计好每个智能体和智能体系统，接下来进入下一课，开发这些智能体!

## 资源

- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能体](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [在提示智能体中使用 Microsoft Copilot harness (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告和托管智能体韧性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Copilot Studio 中由 Microsoft Copilot harness 驱动的智能体](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较 Microsoft 365 Copilot 的声明式智能体和自定义引擎智能体](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Foundry 声明式工作流停用和迁移](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [长时间运行的托管智能体的韧性](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**下一步:** [第 2 课 — 智能体开发](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->