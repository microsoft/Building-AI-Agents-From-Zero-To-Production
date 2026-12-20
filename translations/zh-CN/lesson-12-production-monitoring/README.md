# 第 12 课：在生产环境中监控代理 (追踪、KQL、持续评估)

> **状态:** 截至 2026 年 12 月 10 日已检查。服务器端追踪已正式发布；客户端
> 追踪、持续评估和评估警报处于 **(预览版)**. 已执行的步骤
> 针对实时 Microsoft Foundry 项目执行的步骤列于 <strong>验证内容</strong>.

[第 3 课](../lesson-3-agent-evals/README.md) 教你在发布前评估代理，并且
介绍了可观测性。本课讲的是 <strong>发布后</strong>: 了解真实用户的
体验、速度和成本，以及质量是否发生漂移，而无需手动阅读日志。

## 学习内容

- 将基于工作区的 **Application Insights** 资源连接到 Foundry 项目，以便每次代理运行都会生成追踪记录。
- 添加 <strong>客户端追踪</strong> (预览版) 使你自己的代码与代理运行共用同一个追踪 ID。
- 使用 **KQL**: 查询遥测数据，包括最近的运行、延迟百分位数、错误率、令牌用量和成本。
- 附加 <strong>持续评估规则</strong> (预览版) 以自动评分部分实时响应，然后查看评分。
- 了解 `azd ai agent monitor` 的作用 (仅适用于托管代理) 以及警报的适用场景。

## 先决条件

- 已完成第 1 至 3 课；有一个 Microsoft Foundry 项目，其中包含一个 `gpt-5.1` 部署； `az login` 已完成。
- Python 3.12+，并且 `pip install -r requirements.txt` 位于存储库根目录，以及
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- 有权创建 Application Insights 资源和 Log Analytics 工作区， **Log Analytics Reader**
  角色，以便在其中运行查询，以及 **Foundry User** 角色，授予项目的托管标识 (评估规则所需).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` 并填写占位符。

## 1. 将 Application Insights 连接到项目

创建 Log Analytics 工作区和基于工作区的 Application Insights 资源，然后进行连接：
在 Foundry 门户中，选择 **运维 > 管理** (或 **生成 > 代理 > 追踪**) 并选择 <strong>连接</strong> 一个
Application Insights 资源。随后，提示代理和托管代理的服务器端追踪会自动流入；
无需添加代码。

门户只需单击一次即可完成此操作。若要通过脚本执行，请使用 `az`创建资源，然后添加一个项目
类别为 `AppInsights` (的连接：该连接是 ARM 中项目的子资源):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

将连接字符串放入 `.env` 作为 `APPLICATIONINSIGHTS_CONNECTION_STRING` 并将组件的 ARM ID 作为
`APPINSIGHTS_RESOURCE_ID`。创建 App Insights 资源时还会在你的资源组中创建一个 <em>故障异常</em> 智能检测器
警报规则；请在 [清理](#clean-up).

## 2. 创建代理并生成追踪记录

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (客户端追踪， <strong>预览版</strong>) 会配置 Azure Monitor 导出器，向项目 Responses 终结点发送三个
问题，并打印一个 **追踪 ID**. 请求必须通过
项目终结点发送，并带有一个 `agent_reference`，否则持续评估无法看到这些请求。
除非传入 <strong>否则不会</strong> 记录提示和回答；仅在开发环境中使用 `--record-content`。
`--entra-auth` 使用你的 Entra 标识进行导出，而不是使用连接字符串密钥 (未经实时验证).

遥测数据需要几分钟才会显示在 Application Insights 中。等待一次，然后再查询。连接 Application Insights 后，
服务可能需要几分钟才开始将服务器端跨度路由到该服务：
在实时检查中，连接后立即发送的前三次运行仅生成了客户端跨度，而
稍后发送的运行则同时生成了两种跨度。如果缺少服务器端跨度，请稍等片刻后再发送更多问题。

## 3. 使用 KQL 查询遥测数据

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

上面的价格为占位值；请使用 Foundry 定价页上的当前价格。
代理跨度会写入 `dependencies` 表。查询中使用的字段均在实时运行中观察到：

| 中的字段 `customDimensions` | 含义 |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | 生成跨度的代理及其版本 |
| `gen_ai.request.model`, `gen_ai.response.model` | 请求使用的模型和实际响应的模型 (响应包含日期后缀) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | 每次模型调用的令牌数，位于 `chat` 跨度中 |
| `gen_ai.conversation.id`, `gen_ai.response.id` | 将追踪记录与对话或响应关联起来 |

有两点可能会让人感到意外：

- **每次运行会显示两次.** 服务会生成 `invoke_agent <name>:<version>` 而且，启用客户端追踪时，
  你的进程也会生成 `invoke_agent <name>`。服务跨度包含 `gen_ai.agent.version`；运行次数、用量和
  错误查询只保留这一项，因此每次运行只计数一次。
- <strong>模型名称带有日期后缀</strong> (例如 `gpt-5.1-2025-11-13`)，因此请按模型分组，而不是按部署名称分组。

实时运行中的观察结果 (3 个问题): `chat` p50 约为 1.7 秒，服务端 `invoke_agent` p50 约为 2.5 秒，并且
输入令牌 266 个，输出令牌 505 个。错误查询没有返回任何行，因为没有发生故障。工具调用
故障查询 (`execute_tool`) 编写方式相同，但 <strong>未经实时验证</strong>: 演示代理没有工具。

## 4. 使用持续评估对实时流量评分 (预览版)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

规则会在 `responseCompleted`时触发，对一定比例的响应进行抽样 (`--sampling-rate`) 并通过
`--max-hourly-runs` (限制成本；服务默认每小时运行 100 次)。每个抽样响应都会成为一次评估
运行，并由评估器评分 (默认评估器：相关性、任务遵循度、暴力内容)。在真实
流量中使用较低的抽样率。一个 `scheduled` 变体 (`--interval-hours`, `--max-traces`) 会按计时计划为最近的追踪记录评分；该功能目前
<strong>处于预览版</strong> 且 <strong>未经实时验证</strong>.

实时结果：三个响应生成了三次已完成的运行。代理正确拒绝的离题请求在相关性方面得分为 1.0，并未通过该阈值。
这提醒我们，在采取行动之前应先查看失败项：拒绝也可能是正确的行为。
的确如此。

**使用哪个 API？?** 本课程使用 `openai_client.evals.create` 以及 `project_client.evaluation_rules.create_or_update`
因为这是 Learn 持续评估页面目前记录的做法。OpenAI SDK 会显示一条
`DeprecationWarning` 消息，说明 Evals API 已弃用，而 Learn 页面并未提及它。请在着手构建之前
重新查看该页面；本课程不会猜测替代方案。

## 5. 使用 `azd ai agent monitor`

查看实时日志 <strong>托管</strong> 代理 (第 4、5 和 8 课中介绍的) 可以流式传输容器日志：

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

它不适用于本课中的提示代理。相关标志已对照 `azd ai agent monitor
--help` (azd agents 1.3.1) 进行了检查，但命令 <strong>未经实时验证</strong>.

## 6. 警报和仪表板 (接下来)

除创建 Application Insights 时也会创建一个 <em>故障异常</em> 警报规则之外，均未经实时验证。
Foundry 的 **生成 > 代理 > 监视** 选项卡会显示定期评估、计划的红队测试 (预览版)
以及评估警报 (预览版)。下一步是在自己的 KQL 查询上创建 Azure Monitor 警报规则，例如在错误率超过 (某个阈值时触发
的规则) ；可根据 `kql_queries.py`.

## 验证内容

于 2026 年 12 月 10 日使用 azd agents 1.3.1、azure-ai-projects 2.11.0、
azure-monitor-opentelemetry 1.8.12、azure-monitor-query 2.0.0 和 openai 3.63.0，在实时项目上完成验证：
创建资源、项目连接， `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` 以及 `errors` 最终筛选条件为 `gen_ai.agent.version`；并通过
原始计数核对两种跨度； `trace`, `latency` 以及 `tokens` 在较早的一次运行中),
`create_evaluation_rule.py` (评估器、持续评估、列表、结果、暂停、恢复、删除) 和清理。
该 `errors` 查询没有返回任何行，因为没有发生故障，因此实时环境中未能测试其故障处理路径。
**未经实时验证:** 计划规则、 `--entra-auth`, `--record-content`, `azd ai agent monitor`,
工具调用故障查询、警报规则和门户视图。
`tests/test_production_monitoring.py` 中的离线测试无需联网。

## 清理

按以下顺序删除。先删除计划规则，以停止产生费用：

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## 故障排除

| 症状 | 修复方法 |
|---|---|
| 查询没有返回任何行 | 运行后等待几分钟；确认时间范围和 `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | 机器较慢；设置 `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| 评估运行最终状态为失败 | 通过项目 Responses 终结点使用一个 `agent_reference`. |
| 评估规则被拒绝 | 为项目托管标识授予 **Foundry User** 角色（针对 Foundry 资源）。 |
| 查询被禁止 | 添加 **Log Analytics Reader** (以及针对受保护表的 Privileged Monitoring Data Reader). |
| 查询 API 返回 HTTP 429 | 辅助程序会退避并重试；请缩短时间范围。 |
| 计数似乎翻倍 | 你同时统计了客户端和服务端跨度；请按 `gen_ai.agent.version`. |

## 来源

- [为 Foundry 代理设置追踪](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [客户端追踪 (预览版)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [持续评估和计划评估 (预览版)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [监控代理仪表板](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## 后续步骤

- 在 [第 9 课](../../../lesson-9-agent-optimizer).
- 中使用这些信号改进代理；在 [第 13 课](../../../lesson-13-agent-cicd).
- 中通过评估把关发布并安全上线。使用 [第 10 课：例程](../lesson-10-routines/README.md) (预览版).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->