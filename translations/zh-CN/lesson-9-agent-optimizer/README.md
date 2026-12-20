# 课程 9：使用 Agent Optimizer 优化代理 (预览版)

在 [课程 3](../lesson-3-agent-evals/README.md) 中，你测量了代理的表现。现在让 Microsoft
Foundry <strong>为你改进它</strong>. 该 <strong>代理优化器</strong> 会使用一小组测试数据运行你的代理，
为答案评分、提出更好的配置、为这些配置评分，并告诉你哪个效果最好。
你审核效果最佳的配置，应用它，然后重新部署。

> **预览版.** 代理优化器和 `azd ai agent optimize` 命令均处于 <strong>预览版</strong>
> (Microsoft Learn 页面核查日期：2026 年 12 月 10 日)。这意味着：命令、标志和输出可能会
> 随版本发布而变化；
> [Microsoft Azure 预览版补充使用条款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> 适用，而且你的订阅可能需要获准使用该功能 (Learn 将 HTTP 400 错误列为
> `optimize` “订阅不在允许列表中”)。固定工具版本，并在依赖某个标志之前重新阅读
> `azd ai agent optimize --help` 。每次运行 **都会调用你的模型和
> 代理**, 因此会产生费用。

> **本仓库中已验证的内容.** 于 2026 年 12 月 10 日使用 `azd` 1.40.2 和
> `azure.ai.agents` 1.3.1 实际运行验证了：init、deploy、invoke、 `optimize` (直接标志、 `gpt-5.1` 两种
> 模型、2 个候选配置), `status`, `status --candidate`, `list`, `download`, `apply`，以及
> 重新部署后调用效果最佳的配置，还有清理命令 (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **未进行实际运行验证:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`，以及 `cancel` 针对正在运行的作业执行
> (对已完成的作业执行 cancel 会返回错误)。离线测试会检查命令、标志和示例文件。

## 学习目标

完成本课程后，你将能够：

- 说明代理优化器会更改什么 (指令、工具描述、模型) 以及它
  绝不会更改什么 (你的代码、工具逻辑、参数类型).
- 让托管代理做好 <strong>使用优化器的准备</strong> 并使用 `load_config()` 和一个 `.agent_configs/baseline/` 文件夹。
- 编写一个包含任务级标准的小型评估数据集，并运行整个流程：基线、数据集、
  评估器、目标、候选配置、状态、应用或部署、下载、取消和列出。
- 阅读结果表并判断分数提升是否真实。
- 在 **优化、**, <strong>自行编辑指令</strong> 和 **运行课程 3 评估之间做出选择**.

---

## 先决条件

1. [课程 3](../lesson-3-agent-evals/README.md) (评估) 和
   [课程 4](../lesson-4-agentdeployment/README.md) (你已从源代码部署了托管代理).
2. 位于支持
   [托管代理的区域中的 Microsoft Foundry 项目](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   托管代理优化功能适用于所有支持托管代理的区域，挪威东部除外。
3. 角色： **Foundry User** 项目中的 (权限，用于部署、调用和运行优化)。创建
   项目或模型部署还需要更高的 (Owner，或 Contributor 加上角色分配角色).
4. 一个 **`gpt-5.1` 部署** 在项目中。本课程用它来部署代理、 <em>评估模型</em>
   (为答案评分) 以及 <em>优化模型</em> (编写候选配置)。三者都使用 `gpt-5.1` 。
   在规划模型使用之前，请查看 [模型退役计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   。
5. 工具：Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** 和
   **`azure.ai.agents` 1.3.1** 扩展 (`azd extension install azure.ai.agents`)，Python 3.12+。
6. **费用.** 一次运行包含 8 个任务、1 个评估器和 2 个候选配置，会对代理执行
   (1 个基线 + 2 个候选配置) x 8 行的评估，而且评判器会为每个答案评分。Learn 的估算公式
   位于 [代理优化器费用和令牌用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   估算值和门户显示的金额都不是支出上限。删除你创建的内容 (请参阅
   [清理](#clean-up)).

> **安全须知.** 运行期间，优化器会 <strong>实际调用代理的工具</strong>, 并使用代理的
> 权限。切勿优化其工具会在
> 真实系统中写入、发送或删除内容的代理。本课程中的工具只会读取虚构的内存数据。

---

## 1. 优化器的功能 (与非功能)

你需要向优化器提供一个 <strong>基线</strong> (即代理当前加载的配置)、一个 <strong>数据集</strong>
(（包含带检查项的任务）、), <strong>评估器</strong> (（用于评分的方式）) 以及一个 <strong>目标</strong>. 随后它会循环执行：

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| 它会更改 | 它不会更改 |
| --- | --- |
| <strong>指令</strong> (`instructions.md`) | 你的 Python 代码、框架或托管适配器 |
| <strong>工具描述</strong> 和参数描述 (`tools.json`) | 工具逻辑、参数类型、默认值和必填字段 |
| <strong>技能</strong> (（一个 `skills/` 文件夹，仅适用于托管代理；本课程中不会用到）) | 你的数据、知识源或基础设施 |
| <strong>模型</strong> (仅当你提供其他部署供它搜索时才会更改 `--target-model`) | 数据集和评估器 |

你的代理会在 `load_config()` 启动时调用。没有正在运行的任务时，它会返回基线；在
运行期间，服务会将 <em>相同的代码</em> 指向某个候选配置，因此你无需编辑代码即可试用候选配置。

### 该选哪种代理类型？

Learn 概述指出， <strong>提示代理</strong> 通过 Foundry 门户进行优化， (而 **“优化”**
选项卡) 则用于 <strong>托管代理</strong> ，后者通过 Azure Developer CLI 进行优化。本课程使用 CLI，因此目标是
一个小型 <strong>托管代理</strong>. 提示代理无需更改代码，而且门户会在你提交之前显示费用估算
因此，之后尝试在门户中优化提示代理是个不错的选择
([快速入门：优化提示代理](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### 优化、手动编辑，还是评估？

| 情况 | 使用方式 |
| --- | --- |
| 你还不知道代理的表现是否良好 | 先进行一次 [课程 3](../lesson-3-agent-evals/README.md) 评估。没有可信的基线就开始优化会浪费钱。 |
| 一个明确的错误 (语气不当、缺少规则) | 自行编辑指令。这样更快，而且免费。 |
| 多个任务中存在许多小问题，或你想公平地尝试多种改写和模型 | 使用优化器：它会在同一数据集上测试每个候选配置。 |
| 问题出在工具代码、数据或检索上 | 修复代码或数据。优化器只会更改模型读取的内容。 |
| 代理的分数已经接近最高水平 | 没有提升空间：Learn 将低于 0.03 的提升称为“噪声”。 |

---

## 2. 示例：一个有意设计得较弱的入职引导代理

`onboarding-agent/` 是一个面向虚构公司的小型托管代理 (Contoso)。它有三个
只读工具 (用于查找同事、查找学习路径和获取清单)。它的基线在
用途方面表现较弱，因此优化器有内容可以改进：

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` 是整个集成的全部内容：

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

由于基线指令规定“十个词以内”，代理无法列出清单或
返回可用的代码，因此它对每项任务的完整性 `ground_truth` 较低。优化器要弥补的正是这一差距。

### 数据集

数据集是 **JSONL**: 文件，每行一个任务，并包含唯一的 `name`、一个 `query`以及可选的任务级
`criteria` (（每项都是一个 `name` 加上具体且可测试的 `instruction`)。你选择的评估器会应用于每个
任务；这些标准会增加任务级检查项。

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

学习期间将任务数控制在 3 到 10 个。加入边缘案例 (例如未知主题、超出范围的
请求)，因为弱指令往往会在这些情况下失效。

---

## 3. 动手实践

从 `lesson-9-agent-optimizer`. **开始运行所有内容。使用一个全新且唯一的代理名称**. Foundry 代理
在项目内名称必须唯一，因此重复使用某个名称会创建该代理的新版本。

### 步骤 1：创建 azd 项目并部署基线

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*观察结果：基线代理的回答简短，不超过十个词.*

> 如果 `init` 提示你尚未登录，或尝试从 GitHub 克隆模板，请在
> Git 存储库中 (（即你克隆的课程仓库）运行它，) 然后重试；使用 `--debug` 时，我们成功运行了它，
> 而直接调用则没有成功。这是我们环境中不稳定的登录问题，并非有文档记录的行为。

### 步骤 2：运行优化器

最简单的形式是直接传入数据集和评估器。 `builtin.task_adherence` 会判断
代理是否完成了所要求的操作； `builtin.response_completeness` 会将每个答案与
行中的 `ground_truth`进行比较，从而暴露基线回答过于简短的问题。

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| 标志 | 含义 |
| --- | --- |
| `--dataset` | 本地 JSONL 文件，或已注册的数据集，例如 `name:version`. |
| `--evaluator` | 内置或自定义评估器。重复此标志以添加更多评估器。 |
| `--eval-model` | 用于 <strong>为</strong> 答案评分的模型。 |
| `--optimize-model` | 用于 <strong>编写</strong> 候选配置的模型 (`gpt-5.1` （本课程中）)必需。 |
| `--goal` | `improve_quality` (默认值) 或 `reduce_cost`. |
| `--max-candidates` | 要生成的候选配置数量。Learn：2 个候选配置在 8 个任务上约需 5 到 10 分钟；默认值为 5。 |
| `--target-model` | 可用作服务模型的其他部署。与 `--goal reduce_cost`搭配使用。与代理当前模型相同的模型会被舍弃。 |
| `--no-wait` | 提交操作并返回操作 ID，而不是等待完成。 |

> `azd` 1.40.2 中的 `azure.ai.agents` 1.3.1 **不接受旧版代理 `eval.yaml`**. 如果你的
> 旧笔记中提到了它，请使用 `azd ai eval init` (创建评估，参阅
> [创建评估数据集和评估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> 并传入 `--eval <name>`，或者使用 `--config` 和优化请求文件。

### 步骤 3：监视运行

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

在 8 个任务上运行 2 个候选配置大约需要 8 到 16 分钟。如果搜索在完成验证前停滞，候选配置可能显示 `-`
；但运行仍会成功。

### 步骤 4：审核候选配置

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### 步骤 5：应用效果最佳的配置、审核差异并重新部署

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` 会将候选配置写入 `.agent_configs/<candidate-id>/` 并 `azd deploy` 将其部署。
`azd ai agent optimize deploy --candidate <candidate-id>` 会直接通过
API 创建版本，而不会触碰你的文件。Learn 建议使用 `apply` 然后使用 `deploy` 来处理快速
测试以外的情况，因为这样更改就可以审核并纳入源代码管理。

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### 步骤 6：比较基线和优化后的结果

再次调用相同的问题，并与步骤 1 的结果比较。

### 步骤 7：管理运行

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` 仅当作业处于排队或进行中状态时才有效。 `download` 会获取候选配置声明的文件
内容 (例如跟踪分析报告)；通过
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. 阅读结果

验证期间的实际运行结果 (8 个任务、2 个评估器、 `--max-candidates 2`，约 16 分钟):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

阅读方法：

- 评分是一个介于 0.0 到 1.0 之间的综合分数。Learn 将低于 0.03 的提升视为噪声。这次提升
  (+0.28) 幅度很大，但它基于 **8 个任务**, 因此应将其视为一个信号，而不是证明。
- <strong>每个任务的成本</strong> 也很重要。获胜方案的每个任务成本约为基线的 2.7 倍。
- **部署前检查差异.** 获胜指令从一行增长到约 66 行
  并引用了从数据集中提取的名称和答案。这就是 <strong>对测试集过拟合</strong>.
  在优化器从未见过的任务上重新测试应用后的智能体 (一个留出文件，或 Lesson 3 中的
  评估) 然后再发布。
- 如果所有候选方案的得分都低于基线，请勿部署。这也是一个有效的结果。
- 如果基线得分已经是 1.0，任务会提前停止 (“所有候选方案都已达到
  满分”)。两次验证运行都显示了这一点：如果基线已经满足评判器的要求
  优化器就无从改进，因此请提高数据集难度，或者跳过优化。

验证中的实际发现：

- `builtin.task_adherence` 单独使用时，得分就让简洁的基线达到 1.0，因为智能体确实遵循了它的
  自身指令。添加 `builtin.response_completeness` 以及 `ground_truth` 每行一个，才
  暴露了这一弱点。选择能够衡量你想要改进之事的评估器。
- 在下载的逐任务结果中，评判器的理由没有引用任务级的
  `criteria`，因此不要只依赖这些理由；还要使用 `ground_truth` 和评估器。
- 有一次运行中，仅使用工具的候选方案得分低于基线。候选方案可能更差。
- `apply` 写入 `.agent_configs/<candidate>/`、一个 `baseline_opt_<job>` 备份文件夹，并在服务下设置
  `OPTIMIZATION_CANDIDATE_ID` ，位于服务 `env` 中的 `azure.yaml`，优化器正是据此
  `load_config()` 选出候选方案的。 `azd deploy <service-name>`.
- CLI 会重写 `metadata.yaml` ，使用键 `tool_file` (的单数形式).
- `azd ai agent init` 将项目端点写入了 `azure.yaml`；请勿将该文件纳入源代码管理。

---

## 清理

优化器运行会在项目中留下资源。完成后请将其删除：

```bash
azd ai agent delete <service-name> --force --no-prompt
```

在 azd 项目文件夹中运行。 `<service-name>` 是位于 `services:` 下的键 `azure.yaml`,
，它可能与已部署智能体的 `name:`不同。azd 会拒绝不同时也是
服务名称的智能体名称。请保留 `--force` ，直到调用过智能体为止：如果没有它，服务可能会返回
HTTP 409，因为会话会阻止删除。

创建的不只有智能体。每个作业还会注册一个 <strong>评估</strong>
(`agent_optimization_eval_...`)、一个 `opt-inline-...` <strong>数据集</strong>, 以及一个 `eval-data-<timestamp>`
每次评估运行对应的数据集。在本课程的验证中，三个作业留下了 3 个评估和
43 个数据集 (40 次评估运行)。评估命令来自 `azure.ai.evaluations`
扩展，数据集命令则来自单独的 `azure.ai.dataset` 扩展。二者都处于
**Beta 阶段**, ，并且 `microsoft.foundry` 软件包中均未包含它们。请先安装，然后从 azd 项目文件夹中删除
残留资源：

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

删除评估会移除其运行记录，但不会移除其数据集，因此两者都要删除。 `eval-data-`
前缀也用于其他 `azd ai eval` 工作流留下的数据集，例如
[Lesson 13](../lesson-13-agent-cicd/README.md)，因此按前缀删除之前，请先打开数据集并检查其中的行以及创建
时间。1.3.1 中没有 `optimize delete` 命令，因此作业会保留在
`optimize list` 历史记录中。

---

## 故障排除

| 症状 | 可能原因 | 解决方法 |
| --- | --- | --- |
| `optimize` 返回 HTTP 400 | 订阅不允许使用此预览版 | 联系你的 Microsoft 联系人以申请访问权限 (Learn). |
| `legacy optimization/eval configuration is not supported` | 旧版智能体 `eval.yaml` 或包含顶层 `--config` 的文件 `agent` 键 | 使用标志， `--eval`，或使用当前的优化请求文件。 |
| `a dataset is required` / `at least one evaluator is required` | 缺少 `--dataset` 或 `--evaluator` | 两者都要传入。 |
| `optimization_model ... required` | 没有 `--optimize-model` | 传入已部署的 `gpt-5.1` 模型。 |
| 启动时未找到配置 | `.agent_configs/baseline` 尚未部署 | 将文件夹放在 `main.py` 旁边，并确保其不在 `.agentignore`. |
| 作业卡住 | 服务问题 | `azd ai agent optimize cancel <operation-id>` 然后重试。 |
| HTTP 429 | 共享模型配额 | 等待后重试；减少行数和候选方案数量。 |

---

## 来源

- [什么是智能体优化器？](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [让智能体做好使用优化器的准备](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [优化智能体指令、技能、工具和模型](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [创建评估数据集和评估器](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [智能体优化器的成本和令牌用量](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [快速入门：优化托管智能体](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## 后续步骤

- 返回 [Lesson 3：智能体评估](../lesson-3-agent-evals/README.md) 以构建更强大的评估器。
- 继续学习 [Lesson 12：生产监控](../lesson-12-production-monitoring/README.md) 以监控生产环境中的优化后智能体。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->