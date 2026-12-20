# 第 3 课：使用 Microsoft Foundry 评估智能体

欢迎来到 **"从零到生产构建 AI 智能体"** 课程的第三课!

在 [第 2 课](../lesson-2-agent-development/README.md) 中，你构建了智能体。本课将
学习如何回答一个难得多的问题： **它们表现得好吗?** 发布一个
能运行的智能体很容易；了解它是否能正确路由、是否基于你的数据提供答案，以及是否能正确使用其
工具，这才是演示与生产系统的区别。

本课将介绍：

- 智能体评估为何重要，以及它与传统测试有何不同
- 以下概念之间的区别： <strong>可观测性</strong>, <strong>冒烟测试</strong>, 和 <strong>评估</strong>
- 我们将要衡量的多智能体工作流
- 内置的 **Microsoft Foundry 评估器** (相关性、依据充分性、工具调用准确性、工具输出利用率)
- 评估流水线的分步演练，使用 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何运行并解读结果

---

## 为什么要评估智能体？

传统单元测试会断言 `add(2, 2) == 4`。智能体的工作方式并非如此——同一个
提示每次运行都可能产生不同的措辞，工具的调用顺序也可能不同，而且
“正确”往往是程度问题，而非简单的是或否。你无法针对完全相同的字符串进行断言。

相反，你需要从多个 <strong>质量维度</strong> 使用基于模型的 <em>评估器</em> (（也
称为“LLM-as-a-judge”）) 以及针对工具使用情况的确定性检查来评估智能体。这样你就能了解：

- 回答是否真正解决了问题？ (<strong>相关性</strong>)
- 回答是否有检索到的数据作为依据，还是智能体产生了幻觉？ (<strong>依据充分性</strong>)
- 智能体是否使用正确的参数调用了正确的工具？ (<strong>工具调用准确性</strong>)
- 智能体是否真正使用了工具返回的内容？ (<strong>工具输出利用率</strong>)

### 质量的三个互补层面

这些技术并非相互竞争——生产环境中的智能体会同时使用这三种技术：

| 层级 | 要回答的问题 | 成本 | 运行时机 | 本课程涉及 |
|-------|--------------------|------|--------------|------------|
| **可观测性 / 追踪** | *智能体逐步执行了什么操作?* | 遥测数据的摄取和保留可能会产生费用 | 配置完成后在生产环境中持续运行 | 本课 |
| <strong>冒烟测试</strong> | *智能体是否可访问，并遵循其基本提示?* | 一次或多次实时模型调用 | 本课程中在部署后手动运行 | [第 4 课](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>评估</strong> | *回答的 <strong>质量</strong> 如何?* | 速度较慢，按模型用量计费 | 按需 / 每晚 / 发布前 | 本课 |

冒烟测试回答“是否出故障了？”，评估回答“表现好吗？”。两者都需要。

---

## 先决条件

1. 已完成 [第 2 课](../lesson-2-agent-development/README.md) (智能体 + 向量存储).
2. 一个 **Microsoft Foundry** 项目，且具有 **Foundry User** 角色，并部署了一个用于评判的聊天模型。请查看 [云评估先决条件](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **Azure CLI** 已完成身份验证： `az login`.
4. **Python 3.12+** 并已激活第 2 课的虚拟环境。在存储库根目录中：

   ```bash
   python -m pip install -r requirements.txt
   ```

5. 重用存储库根目录中的 `.env`:

   | 变量 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry 项目终结点 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。智能体的 `FoundryChatClient` <strong>和</strong> 评估辅助程序会读取此值。 |
   | `FOUNDRY_MODEL` | 智能体 <strong>使用的</strong> 模型部署 (例如 `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | 用于编码请求的部署 (默认值为 `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | 第 2 课中创建的员工目录向量存储 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 评估器使用的模型部署 <strong>由评估器</strong> (默认值为 `FOUNDRY_MODEL`，然后是 `gpt-5.1`) |

> 评估器本身也由模型驱动，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 用于控制执行评判的部署——不必与智能体所用的模型相同。
> 使用。

---

## 我们要评估的工作流

要评估某个对象，首先必须运行它。本课会重复使用 <strong>开发者入职引导</strong>
多智能体工作流：一个 <strong>分类</strong> 协调器将任务移交给三个专家智能体。

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

此工作流使用 Microsoft Agent Framework 的 <strong>移交</strong> 编排构建。评估的关键
理念是 <strong>每个智能体轮次都会在服务器端持久化</strong> 并由一个
`response_id`标识。这些 ID 就是我们传递给评估服务的内容。

---

## 评估流水线：分步说明

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 实现了一个六步流水线。下面介绍每一步的作用
及其原因。

### 步骤 1 — 运行工作流并跟踪响应 ID

示例会在每个智能体的默认选项中传入 `store=True` ，然后运行 `workflow.run(query, stream=True)`。对于每个智能体，都会记录每个不同的 `AgentResponseUpdate.response_id`。响应 ID 标识一个已存储的模型响应，而非整个对话。持久化的响应是评估所用的原始
材料——你评估的是 <em>真实的</em> 生产环境风格响应，而不是重新生成的
响应。

### 步骤 2 — 汇总已捕获的内容

快速汇总会显示每个智能体生成了多少条响应，以便你确认工作流
确实运行了你打算评估的智能体。

### 步骤 3 — 获取最终响应

对于每个智能体，都会通过项目兼容 OpenAI 的 `response_id` 客户端
检索其最后一条 (`project_client.get_openai_client().responses.retrieve(...)`) ，以便预览
将接受评判的文本。

### 步骤 4 — 创建评估

创建评估时会使用四种 **内置 Foundry 评估器**:

| 评估器 | `evaluator_name` | 衡量内容 |
|-----------|------------------|------------------|
| 相关性 | `builtin.relevance` | 响应是否解决了用户的请求？ |
| 依据充分性 | `builtin.groundedness` | 响应是否有检索到的/工具数据 (作为依据，而非凭空捏造？)? |
| 工具调用准确性 | `builtin.tool_call_accuracy` | 是否使用正确的参数调用了正确的工具？ |
| 工具输出利用率 | `builtin.tool_output_utilization` | 智能体是否真正将工具结果用于回答？ |

每个评估器都会使用由以下内容指定的部署进行初始化： `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **为什么选择这四项?** 相关性和依据充分性衡量 <em>回答质量</em>; 这两种工具
> 评估器衡量 <em>智能体行为</em> ——这是传统 NLP 指标完全无法涵盖的部分。对于
> 使用工具的多智能体系统，真正的回归问题往往隐藏在工具指标中。

### 步骤 5 — 运行评估

捕获的响应 `response_id`会作为数据源传递给 `evals.runs.create(...)` 。该
服务会通过每个评估器重新评估每条已存储的响应。

### 步骤 6 — 监控并查看结果

完成后，示例会打印结果计数以及一个
**`report_url`** ——指向 Foundry 门户的深层链接，你可以在其中查看各项指标的评分、
通过/和失败计数，以及每条单独评判的响应。运行失败或取消时会引发错误。示例最多轮询 15 分钟；这 <strong>不会</strong> 取消云端运行。请使用打印出的 ID 在门户中查看。

---

## 运行

```bash
python lesson-3-agent-evals/agent-evals.py
```

默认情况下，它会评估第一个示例查询
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另外还提供了两个用于学习和编码的示例查询
，它们包含在 `run_evaluation_workflow()` 中——替换 `query` 变量以尝试能够在一次运行中调用更多智能体的路由场景。
。

预期的控制台流程：

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## 可观测性与追踪

评估会告诉你响应的 <em>质量</em> 如何； <strong>可观测性</strong> 则会告诉你 <em>发生了什么</em>
才产生这些响应。评估脚本使用已存储的响应 ID，不会启用追踪，也不需要 Application Insights 资源。若要启用追踪，请将 Application Insights 连接到项目，在虚拟环境中安装可选的导出器，并在构建完 `create_agents`之后立即启用一次追踪， `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

使用追踪来调查低分原因：例如，员工智能体是否调用了文件搜索？处理真实员工数据时，请关闭敏感内容记录。遥测数据的摄取和保留可能会产生费用。

---

## 从“能运行”到“表现好”：如何在实践中使用

- **发布前门禁.** 在将新的提示或模型
  提升为正式版本之前，针对一组固定的代表性查询运行评估。将评分与上一版本进行比较——将分数下降视为
  回归。
- **每晚质量信号.** 安排评估，以发现由数据或依赖项
  变更引起的偏差。
- **配合冒烟测试.** 针对已部署的终结点运行 [第 4 课的冒烟测试](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  。定期安排评估或在发布前运行评估，以进行更深入的质量检查；在本课程中，这两种实时检查都不会在每次合并时自动运行。

---

## SDK 兼容性说明

示例使用项目范围的 OpenAI 客户端和 [已存储响应评估约定](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions)。按照演练操作时，请保留课程中固定的依赖项。如果某项特定工具指标没有得分，请检查该响应是否确实包含工具调用或其输出；仅进行移交的回复并不是完整答案。

OpenAI 客户端库可能会针对 OpenAI 的 Evals API 发出弃用警告。此示例调用的是 **你的 Foundry 项目终结点，**, 而不是 `api.openai.com`；Azure 服务约定请参阅上方的 Microsoft Foundry 指南。

---

## 接下来学习什么

评估不会在发布后停止。 [第 12 课](../lesson-12-production-monitoring/README.md) 通过持续评估为实时流量评分， [第 9 课](../lesson-9-agent-optimizer/README.md) 使用评估数据集自动改进智能体 (预览版)，而 [第 13 课](../lesson-13-agent-cicd/README.md) 则将评估和冒烟测试设为拉取请求门禁。

---

## 资源

- [评估生成式 AI 模型和应用 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 内置评估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 中的可观测性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [智能体移交编排](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能体](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [将 Microsoft Copilot harness 与提示智能体配合使用 (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告和托管智能体韧性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Copilot Studio 中的 Microsoft Copilot harness 提供支持的智能体](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较 Microsoft 365 Copilot 的声明式智能体和自定义引擎智能体](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [智能体追踪概述和成本注意事项](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->