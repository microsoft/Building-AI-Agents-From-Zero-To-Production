# 使用两个 Foundry 提示运行时运行相同的入门任务

一个 [已保存的提示代理](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) 在你的 Foundry 项目中有名称和版本。Foundry 会运行其指令。这与第 2 课的 DevUI 示例不同，后者由 Python 编排模型调用；也不同于 [第 4 课的托管代理](../../lesson-4-agentdeployment/README.md)，在其中 Foundry 会运行 <strong>你的代码</strong>.

| 试试看 | 观察要点 |
| --- | --- |
| [默认提示运行时](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | 有版本的代理会回答清单问题。无需容器、自定义编排或 harness 工具。 |
| [Microsoft Copilot harness (预览版)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 仍然是提示代理。它可以将清单写入其托管工作区，并在下一轮读取。无需运行 Docker 映像或本地 harness。 |

## 1. 创建默认提示代理

安装 [根目录 requirements](../../../../requirements.txt)，使用 `az login`登录，并复制 [`.env.example`](../../../../.env.example) 到 `.env` 仓库根目录中的。设置 `FOUNDRY_PROJECT_ENDPOINT` 和 `FOUNDRY_MODEL` 为你的 <strong>项目</strong> 终结点和 <strong>部署名称</strong>. 你的身份需要拥有该项目的 **Foundry 用户** 访问权限。

在仓库根目录中运行：

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

查找 `Created onboarding-…, version …` 后面是否跟着非空清单。该脚本会创建一个名称唯一的代理，启动对话，调用代理的 Responses 终结点，并在退出时删除对话和示例代理。SDK 的 `allow_preview=True` 可启用 <strong>代理范围的客户端</strong>; 但不会启用 Copilot harness。此调用会产生模型用量。如果你在清理之前中断进程，请只删除 Foundry 中打印出的示例代理。

## 2. 尝试托管 Copilot harness (公共预览版)

使用一个 <strong>新的代理名称</strong>: 在此预览期间，你无法通过更改现有代理版本来添加或移除 harness。请先查看 [支持的区域和模型](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) 。部署必须支持推理和工具调用；不支持自带模型部署。此预览版不提供生产 SLA。

使用一个 <strong>现有学习项目</strong> 和模型部署。安装 [azd 和 Foundry 扩展](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)，使用 `azd auth login`登录，并在终端中打开 `managed-harness` 。为该 shell 启用预览版：

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

在 Bash 中，使用 `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`。明确设置 azd 环境：它与仓库的 Python 环境 `.env`是分开的。将下面的占位符替换为你现有的值。如果 `onboarding-checklist` 已被使用，请在部署前将该服务的 `name` 在 `azure.yaml` 改为一个新名称。

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

检查已发布的版本：其定义应包含 `kind: prompt`, `harness.type: microsoft_copilot_preview`，且 harness 工具集中仅启用文件读取/和写入。此示例不需要 shell、Web 访问、子代理或工具连接。

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

请在响应跟踪中查找文件操作，而不只是相信文件已写入的说法。在 SDK 输出中，它们是 `function_call` 这类项目，例如 `create` 和 `view`，每项后面都跟着一个 `function_call_output`。第二轮必须使用 <strong>同一个对话</strong>. 。新对话会有单独的工作区，无法看到该文件；这并非持久化文档存储。在 SDK 代码中，使用 <strong>代理的</strong> Responses 终结点，并在每个请求中明确指定对话。此处不能用项目级 Responses 终结点替代。

将清单读回为文本，不等同于返回可下载文件。要返回生成的文件或使用 Toolbox， <strong>代理身份</strong> 也需要在项目中拥有 Foundry User 权限；只向开发者授予权限还不够。本实验不需要这两项功能。

完成后，在此示例的目录中运行 `azd ai agent delete` 。在确认提示中检查目标名称； <strong>不要</strong> 删除共享项目或资源组。在脚本中， `--no-prompt` 还需要 `--force` 作为明确同意。请参阅 [使用 Copilot harness](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) 了解当前的工具、文件、身份和预览限制。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->