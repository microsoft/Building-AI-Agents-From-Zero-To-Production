# 课程 3：使用 Microsoft Foundry 评估智能体

欢迎来到 **"从零到生产构建 AI 智能体"** 课程的第三课!

在 [课程 2](../lesson-2-agent-development/README.md) 中，你构建了智能体。本课将
学习如何回答一个难得多的问题： **它们到底好不好?** 部署一个
能够运行的智能体很容易；但要知道它是否能正确路由、是否始终以你的数据为依据，以及是否能恰当地使用其
工具，才是演示系统与生产系统的区别。

本课将介绍：

- 为什么智能体评估很重要，以及它与传统测试有何不同
- 以下概念之间的区别： <strong>可观测性</strong>, <strong>冒烟测试</strong>, 和 <strong>评估</strong>
- 我们将要衡量的多智能体工作流
- 内置的 **Microsoft Foundry 评估器** (相关性、依据充分性、工具调用准确性、工具输出利用率)
- 评估流水线的分步演练，使用 [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- 如何运行并解读结果

---

## 为什么要评估智能体？

传统单元测试会断言 `add(2, 2) == 4`。智能体并非如此——同一个
提示每次运行都可能生成不同措辞，工具调用顺序也可能不同，而且
“正确”往往有程度之分，而非简单的是非判断。你无法断言字符串必须完全一致。

相反，你需要从多个 <strong>质量维度</strong> 出发，使用基于模型的 <em>评估器</em> (也
称为“LLM 评审”) 再加上对工具使用情况的确定性检查。这样你就能了解以下问题：

- 回答是否真正回应了问题？ (<strong>相关性</strong>)
- 回答是否有检索到的数据作为依据，还是智能体产生了幻觉？ (<strong>依据充分性</strong>)
- 智能体是否使用正确的参数调用了正确的工具？ (<strong>工具调用准确性</strong>)
- 智能体是否真正利用了工具返回的内容？ (<strong>工具输出利用率</strong>)

### 质量的三个互补层面

这些并非相互竞争的技术——生产环境中的智能体会同时使用这三者：

| 层面 | 要回答的问题 | 成本 | 运行时机 | 本课程涉及 |
|-------|--------------------|------|--------------|------------|
| **可观测性 / 追踪** | *智能体逐步做了什么?* | 免费 (始终开启) | 在生产环境中持续运行 | 本课 |
| <strong>冒烟测试</strong> | *智能体是否可访问并遵循基本提示?* | 成本低，耗时数秒 | 每次部署 | [课程 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| <strong>评估</strong> | *回答 <strong>有多</strong> 好?* | 较慢，按模型用量计费 | 按需 / 每晚 / 发布前 | 本课 |

冒烟测试回答“有没有出问题？”，评估则回答“效果好吗？”。两者缺一不可。

---

## 先决条件

1. 已完成 [课程 2](../lesson-2-agent-development/README.md) (智能体 + 向量存储).
2. 一个 **Microsoft Foundry** 项目。
3. **Azure CLI** 已完成身份验证： `az login`.
4. **Python 3.12+** 并已安装课程依赖项：

   ```bash
   pip install -r ../requirements.txt
   ```

5. 环境变量 (创建一个 `.env` 文件，放在此文件夹中，或导出这些变量):

   | 变量 | 用途 |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | Foundry 项目终结点 (`https://<account>.services.ai.azure.com/api/projects/<project>`)。智能体会读取 `FoundryChatClient` <strong>和</strong> 评估辅助程序。 |
   | `FOUNDRY_MODEL` | 智能体所使用的模型部署 <strong>智能体</strong> 运行于 (例如 `gpt-5.1`). |
   | `VECTOR_STORE_ID` | 课程 2 中创建的员工目录向量存储 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | 评估器使用的模型部署 <strong>由评估器</strong> (默认使用 `FOUNDRY_MODEL`，然后 `gpt-5.1`) |

> 智能体使用 `FoundryChatClient`，它会从 `FOUNDRY_`前缀的变量
> 中读取配置 (`FOUNDRY_PROJECT_ENDPOINT`, `FOUNDRY_MODEL`)。云端评估辅助程序
> 使用 `azure-ai-projects` SDK，如果未设置，则会回退到 `FOUNDRY_PROJECT_ENDPOINT` ；如果
> `AZURE_AI_PROJECT_ENDPOINT` 未设置，那么这两个 `FOUNDRY_` 变量就足以
> 运行整节课程。
>
> 评估器本身也由模型驱动，因此 `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> 用于指定负责评审的部署——它不必与智能体使用的模型相同。
> 智能体使用的

---

## 我们要评估的工作流

要评估某个对象，首先必须运行它。本课会复用 <strong>开发者入门</strong>
多智能体工作流：一个 <strong>分诊</strong> 协调器将任务交给三个专用智能体。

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

此工作流使用 Microsoft Agent Framework 的 <strong>交接</strong> 编排构建。评估的核心
理念是 <strong>每个智能体回合都会持久化保存在服务器端</strong> 并由一个
`response_id`标识。这些 ID 会传递给评估服务。

---

## 评估流水线分步说明

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) 实现了一个包含六个步骤的流水线。下面介绍每个步骤的作用
及其原因。

### 步骤 1 — 运行工作流并跟踪响应 ID

工作流通过 `run_stream(...)`执行，事件流返回时，代码会记录
`response_id` 和 `conversation_id` 每个智能体生成的内容。持久化响应是评估的原始
素材——你评估的是 <em>真实的</em> 符合生产场景的响应，而不是重新生成的
响应。

### 步骤 2 — 汇总捕获的内容

快速汇总会显示每个智能体生成了多少条响应，以便你确认工作流
确实运行了你打算评估的智能体。

### 步骤 3 — 获取最终响应

对于每个智能体，都会通过项目的 OpenAI 兼容 `response_id` 客户端
检索最后一条 (`project_client.get_openai_client().responses.retrieve(...)`) 响应，供你预览
将接受评判的文本。

### 步骤 4 — 创建评估

创建评估时会使用四个 **Foundry 内置评估器**:

| 评估器 | `evaluator_name` | 衡量内容 |
|-----------|------------------|------------------|
| 相关性 | `builtin.relevance` | 响应是否回应了用户的请求？ |
| 依据充分性 | `builtin.groundedness` | 响应是否有检索到的/工具数据 (作为依据，而非幻觉？)? |
| 工具调用准确性 | `builtin.tool_call_accuracy` | 是否使用正确的参数调用了正确的工具？ |
| 工具输出利用率 | `builtin.tool_output_utilization` | 智能体是否确实在回答中使用了工具结果？ |

每个评估器都会使用由以下内容指定的部署进行初始化： `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **为什么选择这四项?** 相关性和依据充分性衡量的是 <em>回答质量</em>; 另外两个工具
> 评估器衡量的是 <em>智能体行为</em> ——这是传统 NLP 指标完全无法涵盖的部分。对于
> 使用工具的多智能体系统而言，真正的回归问题往往隐藏在工具指标中。

### 步骤 5 — 运行评估

捕获的 `response_id`会传递给 `evals.runs.create(...)` 作为数据源。
服务会通过每个评估器重新评估每条已存储的响应。

### 步骤 6 — 监控并查看结果

代码会轮询运行状态，直到状态变为 `completed` 或 `failed`，然后打印结果数量和一个
**`report_url`** ——可直接跳转到 Foundry 门户的链接，你可以在其中检查各项指标的得分、
通过/和失败数量，以及单条评审结果。

---

## 运行

```bash
cd lesson-3-agent-evals
python agent-evals.py
```

默认情况下，它会评估第一个示例查询
(`"I'm new here! Has anyone worked at Microsoft here?"`)。另外两个多意图示例查询
包含在 `run_evaluation_workflow()` 中——替换 `query` 变量即可尝试路由场景
，在一次运行中让更多智能体参与处理。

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

评估告诉你 <em>响应的质量</em> 如何； <strong>可观测性</strong> 则告诉你 <em>发生了什么</em>
才产生这些响应——每次智能体跳转、工具调用、令牌数和延迟。在 Microsoft Foundry 中，
智能体运行会生成 OpenTelemetry 追踪，你可以在门户中查看；Agent Framework 还可以
通过一次调用将其导出到 Azure Monitor / Application Insights：

```python
from agent_framework.foundry import FoundryChatClient

client = FoundryChatClient()
client.configure_azure_monitor()   # export traces + metrics to Application Insights
```

使用追踪来 <strong>调试</strong> 评估得分不佳的情况：依据充分性下降时，追踪会显示
文件搜索工具是否没有返回结果，或者是否返回了数据但智能体随后忽略了它 (这
正是工具输出利用率所评估的内容).

---

## 从“运行”到“优质”：如何在实践中使用

- **发布前关卡.** 在提升新提示或模型之前，针对一组有代表性的固定查询运行评估。
  将得分与上一版本进行比较——得分下降应视为
  回归。
- **每夜质量信号.** 安排评估任务，以捕获数据或依赖项变更导致的漂移
  。
- **与冒烟测试搭配使用.** 课程 [4 中的冒烟测试](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  是快速的逐部署关卡；评估则是较慢、更深入的质量关卡。每次合并时运行成本较低的
  测试，并按计划或在发布前运行成本较高的评估。

---

## 迁移说明

此示例正在迁移到当前的 Microsoft Agent Framework Foundry API
(`agent_framework.foundry`)。如果你要更新代码，请参阅仓库根目录中的
[`MIGRATION-GUIDE.md`](../MIGRATION-GUIDE.md) ，其中包含已验证的迁移前后/导入和客户端
对应关系 (，例如 `AzureAIClient` -> `FoundryChatClient`，以及通过
`client.get_file_search_tool(...)` / `client.get_mcp_tool(...)`)构建托管工具。上述评估概念和
六步流水线不会因迁移而改变。

---

## 资源

- [评估生成式 AI 模型和应用 (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [生成式 AI 内置评估器](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Microsoft Foundry 中的可观测性](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [智能体交接编排](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->