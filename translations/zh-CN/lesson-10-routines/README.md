# 第 10 课：使用例程按计划或事件运行代理 (预览版)

> **预览.** 例程和 `azd ai routine` 扩展处于预览阶段，可能会发生变化。本课已根据 Microsoft Learn 和 2026 年 12 月 10 日的实时服务进行核对 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

到目前为止，你都是自己启动每次代理运行。一个 <strong>例程</strong> 会在触发器触发时告知 Microsoft Foundry 为你调用代理：可以在指定时间、按 cron 计划或在收到事件时调用。本课将构建一个小型“站会摘要”代理，通过一次性例程和 cron 例程运行它，检查运行记录，然后删除所有内容。

## 已验证的内容

| 部分 | 状态 |
|------|--------|
| 离线测试 (`tests/test_routines.py`)：YAML 架构、cron 最小间隔、辅助逻辑、README 命令、不包含标识符 | 本地通过；CI 会在每个拉取请求中运行这些测试 |
| 使用 Python SDK 创建代理和例程；一次性例程和一个 `*/5` cron 例程各自触发并完成； `enable`, `disable`, `dispatch`, `list`, `delete` | 于 2026 年 12 月 10 日实时运行 |
| `azd ai routine create --file`, `show`, `delete` | 实时运行。 `list` 在例程存在时返回“未找到例程”；请使用 SDK `list` (查看 [故障排除](#troubleshooting)) |
| 读取例程运行的代理回复 | **未验证.** 运行记录会提供一个 `response_id`，但在我们的测试中，通过 Responses API 获取该内容时返回了 404 |
| 事件触发器 (`github_issue`Teams `custom`) | **未运行.** 它们需要 GitHub 或 Teams 连接；这里只根据 Learn 进行了说明 |
| `azd ai routine update`，以及 `create` 使用 `--trigger/--at/--time-zone` 标志 | <strong>未进行实时测试</strong> |

## 学习目标

- 解释什么是例程，以及它不是什么。
- 选择触发器 (一次性、定期、事件) 并了解其限制。
- 将例程编写为 YAML 文件，或通过命令行或 Python 创建。
- 查看运行历史记录、暂停例程并 <strong>删除它</strong> 以停止消耗令牌。

## 先决条件

- 第 1-2 课 (提示词代理) 对于托管场景，还需要 [第 4 课](../lesson-4-agentdeployment/README.md) 和 [第 5 课](../lesson-5-hosted-agents-production/README.md).
- 具有以下内容的 Microsoft Foundry 项目： `gpt-5.1` 部署，位于 [受支持的区域](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (不包括 UK West、Switzerland West、Japan West、UAE North 或 Norway East).
- 项目中具有 **Foundry User** 角色 (或更高权限) 。
- Python 3.12+、Azure CLI (`az login`) 以及 Azure Developer CLI (`azd`) 和 routines 扩展： `azd ext install azure.ai.routines`.

> **费用.** 例程会持续触发，每次触发都会运行模型，直到你将其删除。请删除创建的所有例程。 [清理](#clean-up) 部分应该先牢记，而不是留到最后。

## 1. 什么是例程

例程是一条已存储的规则： <strong>一个触发器</strong> 加上 <strong>一个操作</strong>. 触发器触发时，Foundry 会使用你存储的输入调用代理。例程不是：

| 它不是 | 原因 |
|-----------|-----|
| 一个 [A2A](../lesson-7-multi-agent-a2a/README.md) 调用 | A2A 是一个代理在你等待时调用另一个代理。例程没有调用方：之后由平台充当调用方。 |
| CI 作业或你计算机上的 cron | 它在 Foundry 中运行，并使用代理的身份，即使你的笔记本电脑已关机也一样。 |
| 托管代理自己的循环 | 托管代理在被调用时运行你的代码。例程决定 <em>何时</em> 调用它。仅适用于托管代理的提醒工具则允许代理自行安排调用。 |

### 触发器

| 触发器 `type` | 触发方式 | 限制 |
|----------------|-------|--------|
| `schedule` | 使用 5 字段 cron 表达式时 | 两次运行间隔至少为 5 分钟 (服务会拒绝 `*/2 * * * *`); `time_zone` 必需 (IANA 或 Windows 时区名称) |
| `timer` | 在带有 UTC 偏移量的 ISO 8601 时间运行一次 | 仅运行一次；不会重复 |
| `github_issue` | 问题开启或关闭时 | 需要 GitHub 连接、所有者、存储库和 `issue_event` |
| `custom` (Teams) | 收到新的频道消息时 | 需要 Teams 连接和频道详细信息 |

### 操作、输入和身份

- 操作采用 `invoke_agent_responses_api` (Responses 协议) 或 `invoke_agent_invocations_api`。目标名称必须恰好使用以下其中一个 `agent_name` 或 `agent_endpoint_id`。提示词代理和托管代理可用；工作流代理不可用。
- `input` 就是代理接收的内容。对于事件触发器，事件负载会替代它。
- 默认情况下，例程以 <strong>代理的身份</strong>. `authorization.identity: creator` 身份运行，但只能在创建例程时设置。
- 失败的分派会重试 (最多 5 次)。当代理端点以 2xx 状态接受调用时，运行即标记为完成，而不是等到代理完成其工作。

### YAML 文件还是命令行？

| 使用 | 适用场景 |
|-----|------|
| YAML 文件 (`--file`，或 `manage_routines.py create FILE`) | 便于审查、可重复使用、可纳入源代码管理 |
| 标志 (`azd ai routine create --trigger ...`) | 快速试验 |

**不同工具中的字段名称有所不同.** 中的文件 [`routines/`](../../../lesson-10-routines/routines) 使用 camelCase 名称 `azd` 要求使用 (`cronExpression`, `timeZone`, `agentName`). `azd` 被拒绝 snake_case 中的 `--file` 我们的测试中使用 snake_case。REST API 和 Python SDK 使用 snake_case (`cron_expression`)，因此 `manage_routines.py` 会为你进行转换。

## 2. 创建目标代理

示例代理仅包含指令：它会将一些笔记整理成三条要点的站会摘要。设置终结点，然后创建代理。

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. 预览例程而不发送

`--dry-run` 会验证文件 (cron 最小间隔、时区、一个触发器、一个代理字段) 并打印 SDK 请求体。不会创建任何内容。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. 在五分钟后运行一次

`--run-in-minutes` 会将文件中的占位日期替换为“当前时间加 N 分钟”（UTC）。

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

创建后， `runs` 会立即显示一次运行， `Running` 处于阶段 `queued`。时间过后再次运行：它会变为 `Finished` / `completed`，其中包含 `attempt_source` `timer_delivery`、一个 `response_id` 和一个 `task_id`。在我们的测试中，运行在触发时间后约一秒结束。

按需触发例程，使用 `dispatch`；输入仅适用于本次运行：

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. 按计划运行，然后暂停

创建工作日例程、列出它，然后禁用并重新启用它。已禁用的例程不会触发。

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

这两个 `*.disabled.yaml` 文件展示了使用以下内容创建的例程： `enabled: false`：一个周五总结，以及一个使用 `authorization.identity: creator`的例程。先将它们创建为禁用状态，使用 `show`读取它们，并且只有在你确实需要时才启用。

## 6. 使用 `azd`

`azd` 可以读取相同的文件。这些命令需要项目终结点 (`-p`，或 `azd ai project set`) 以及已登录的 `az` 会话。在运行较慢的计算机上，首次调用可能会因登录错误而失败，直到 Azure CLI 令牌被缓存；运行 `az account get-access-token` 一次，然后重试。

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

标志适用于快速试验，例如 `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`。触发器类型、操作类型和分派身份只能在创建时设置； `update` 会更改其余内容。运行 `azd ai routine create --help` 查看完整列表。

## 清理

先删除 **例程，再删除代理**. 遗留的例程会继续触发一个已不存在的代理；如果代理仍存在，例程也会继续消耗令牌。对于从未创建的名称，系统只会报告“未找到”。

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` 在删除代理前，应确认其中没有你创建的任何内容。

## 测试离线部分

在存储库根目录中运行： `python -m unittest discover -v -s tests -p test_routines.py`。这不需要访问 Azure。

## 故障排除

| 症状 | 原因和解决方法 |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Cron 间隔不足 5 分钟。请使用 `*/5` 或更长的间隔。 |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | 你为 `azd` 创建命令提供了一个 snake_case 文件。请使用 camelCase，或者用 `manage_routines.py`. |
| `azd` 时失败，显示 `AzureDeveloperCLICredential: exit status 1` | 较慢的 `az` 令牌获取。运行 `az account get-access-token` 一次，然后重试。 |
| `azd ai routine list` 显示“未找到例程” | 在服务中存在例程时，1.0.0 版本出现过此问题。请使用 `python manage_routines.py list`. |
| 一次性例程从未触发 | `at` 时间已过、没有 UTC 偏移量，或者例程已禁用。 |
| 获取运行记录中的内容时出现 404 `response_id` | 在我们的测试中出现过；请改为从 `runs` 读取运行记录。 |
| 权限错误 | 你需要在项目中拥有 Foundry User 或更高权限。 |

## 后续步骤

- 在以下课程中监控例程运行、费用和失败情况： [第 12 课：生产监控](../lesson-12-production-monitoring/README.md).
- 在以下课程中与代理间调用进行比较： [第 7 课：A2A](../lesson-7-multi-agent-a2a/README.md).

## 来源

- [使用例程运行代理 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [适用于托管代理的提醒工具 (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->