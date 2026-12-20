# 回滚托管代理

托管代理版本不可变，版本号永不复用。因此，回滚是一项 <strong>路由更改</strong>: 即将代理的端点指向上一个正常版本。不会重新构建或重新部署，问题版本也会保留以供诊断。

> **状态:** 已于 2026 年 12 月 10 日使用 azd 1.40.2 和 `azure.ai.agents` 扩展 1.3.1。托管代理 CI//CD 指南中的部分内容标记为 **(预览版)**, 因此命令和输出可能会发生变化。本操作手册属于 [第 13 课](README.md).

## 开始之前

你需要准备三项内容：

- 代理的 <strong>代理名称</strong> (服务的 `name` 在 `azure.yaml`) 以及 <strong>服务名称</strong> (下的键 `services:`)。在本课中，两者都使用 `dev-onboarding` 作为名称。命令使用服务名称。如果提供的代理名称与服务名称不同，azd 会报错并显示 `azd ai agent` 命令使用服务名称。如果提供的代理名称与服务名称不同，azd 会报错并显示 `no azure.ai.agent service named '<agent-name>' found in azure.yaml` 。以下请求 URL 使用代理名称。
- 上一个正常版本的 <strong>版本号</strong>. 失败运行的作业摘要会将其列为 `Previous version`。你也可以在 Foundry 门户中查看。
- 要修复的阶段对应的 azd 环境，该环境通过 `azd env new` 创建或通过 `azd env select <environment>`选择，并且已登录项目所需的凭据。

## 1. 将端点固定到正常版本

除非另有版本选择器，否则端点会提供最新版本。在 `azure.yaml`中为服务添加选择器。使用字面量版本号、单条规则和 100% 的流量。azd 不会展开此块中的 `${VAR}` 引用。

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

应用更改。此操作不会创建新版本：

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

管道中的 <strong>恢复上一个版本</strong> 步骤会在提升之后的某个步骤失败时自动执行相同操作，并发出警告。该步骤只会恢复上一个版本，绝不会删除候选版本。

## 2. 检查端点提供的版本

读取选择器配置。输出必须显示一条规则，指向正常版本，流量占比为 100%：

```bash
azd ai agent endpoint show dev-onboarding -o json
```

然后通过实际请求进行确认。发送一个 <strong>不带</strong> 会话的请求，因为固定到某个版本的会话会在其计算资源运行期间始终使用该版本。响应会在 `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

最后，按照管道中的相同方式重新运行冒烟测试用例 ([课程第 2 步](README.md#step-2-replay-the-smoke-cases))。这些请求不指定版本，因此测试的是客户端实际使用的路由。

## 3. 了解仍在使用问题版本的对象

- <strong>新请求</strong> 会遵循端点，因此更新成功后会立即到达正常版本。
- <strong>固定到某个版本的会话</strong> 会继续在该版本上运行。空闲超时后 (默认 15 分钟) 此类会话会恢复使用端点所指向的版本。

## 4. 彻底修复

重新固定版本只能暂时解决问题。查明原因后，通过管道发布修复：

1. 在 `main`上撤销或修复更改。随后管道会部署一个 <strong>新</strong> 版本，将生产环境固定到当前正在运行的版本，对候选版本进行冒烟测试，并在获得批准后将其提升。
2. 不要重新运行较旧提交对应的工作流运行。其第一步会在 `main` 存在更新提交时有意停止，因此过时的运行永远无法覆盖较新的发布。
3. 在发布记录中写明版本号和原因 (拉取请求或问题)。手动重新固定的操作不会存入 git，因为管道只会在运行器副本中编辑 `azure.yaml` 。

## 仅将删除问题版本作为清理操作

删除版本不等于回滚，因为它不会更改端点所提供的版本。端点安全固定到某个版本且不再需要问题版本后，只删除该版本：

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

如果不提供 `--version`，该命令会删除整个代理及其所有版本。 `--force` 会结束活动会话；使用 `--no-prompt`.

## 运行时，必须通过该参数表示同意。

| 症状 | 可能原因 | 处理方法 |
| --- | --- | --- |
| `endpoint update` 要求你确认更改 | azd 要求你同意一项重大更改。 `--force` 会跳过确认。 | 阅读消息，然后传入 `--force` 前提是该更改确实是你要执行的更改。 |
| `endpoint show` 仍列出问题版本 | 规则未保存到 azd 读取的 `azure.yaml` 中。 | 确认你位于代理文件夹中且服务名称匹配，然后再次更新。 |
| 请求仍来自问题版本 | 调用方正在使用固定到该版本的会话。 | 启动新会话，或等待空闲超时。 |
| `azd ai agent show` 失败 | 它会读取由 `azd deploy` 写入 azd 环境的值，而此环境目前尚无这些值。 | 使用 `azd ai agent endpoint show`。它适用于全新的环境。 |
| 管道未恢复版本 | 故障发生在提升之前，因此生产环境从未切换。 | 无需处理。检查端点以确认即可。 |

## 另请参阅

- [第 13 课：使用 CI/CD 发布代理](README.md)
- [管理托管代理](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [使用 Azure Developer CLI 将托管代理提升到生产环境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->