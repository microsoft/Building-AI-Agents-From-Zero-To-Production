# 使用两个 Foundry 提示运行时运行相同的入门任务

一个 [已保存的提示代理](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) 在你的 Foundry 项目中有名称和版本。Foundry 会运行其指令。这不同于 Lesson 2 DevUI 示例（其中 Python 编排模型调用），也不同于 [Lesson 4 的托管代理](../../lesson-4-agentdeployment/README.md)，在其中 Foundry 运行 <strong>你的代码</strong>.

| 试试看 | 需要关注的内容 |
| --- | --- |
| [默认提示运行时](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | 有版本的代理会回答清单问题。无需容器、自定义编排或工具框架工具。 |
| [Microsoft Copilot 工具框架 (预览版)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | 仍然是提示代理。它可以将清单写入其托管工作区，并在下一轮读取。无需运行 Docker 映像或本地工具框架。 |

## 1. 创建默认提示代理

安装 [根目录依赖项](../../../../requirements.txt)，登录 `az login`，并复制 [`.env.example`](../../../../.env.example) 到 `.env` 仓库根目录中的。设置 `FOUNDRY_PROJECT_ENDPOINT` 和 `FOUNDRY_MODEL` 为你的 <strong>项目</strong> 终结点和 <strong>部署名称</strong>. 你的身份需要具备 **Foundry User** 对该项目的访问权限。

在仓库根目录中执行：

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

查找 `Created onboarding-…, version …` 后面是否有非空清单。该脚本会创建一个名称唯一的代理，启动对话，调用代理的 Responses 终结点，并在退出时删除对话和示例代理。SDK 的 `allow_preview=True` 启用 <strong>代理范围客户端</strong>; ；但它不会启用 Copilot 工具框架。此调用会产生模型用量。如果你在清理前中断进程，请仅删除 Foundry 中打印出的示例代理。

## 2. 尝试托管 Copilot 工具框架 (公开预览版)

使用一个 <strong>新的代理名称</strong>: 在此预览期间，无法通过更改现有代理版本来添加或移除工具框架。请先查看 [支持的区域和模型](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) 。部署必须支持推理和工具调用；不支持自带模型的部署。此预览版没有生产环境 SLA。

使用一个 <strong>现有学习项目</strong> 和模型部署。安装 [azd 和 Foundry 扩展](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions)，登录 `azd auth login`，并在终端中打开 `managed-harness` 。为当前 shell 启用预览版：

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

在 Bash 中，使用 `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`。显式设置 azd 环境：它与仓库的 Python `.env`不同。将下面的占位符替换为你现有的值。如果 `onboarding-checklist` 已被使用，请将该服务的 `name` 在 `azure.yaml` 中改为一个新的名称，然后再进行部署。

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

检查已发布的版本：其定义应包含 `kind: prompt`, `harness.type: microsoft_copilot_preview`，并且在工具框架工具集中仅启用文件读取和/写入。此示例不需要 shell、Web 访问、子代理或工具连接。

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

请在响应跟踪中查找文件操作，而不仅仅是确认文件已写入。在 SDK 输出中，它们是 `function_call` 这类项目，例如 `create` 和 `view`，每项后面都跟着一个 `function_call_output`。第二轮必须使用 <strong>相同的对话</strong>. 新对话会获得独立的工作区，无法看到该文件；这并非持久化文档存储。在 SDK 代码中，使用 <strong>代理的</strong> Responses 终结点，并在每个请求中显式指定对话。项目级 Responses 终结点在这里不能替代它。

将清单作为文本读回，与返回可下载文件不同。要返回生成的文件或使用 Toolbox， <strong>代理身份</strong> 也需要拥有该项目的 Foundry User 权限；仅向开发者授予权限并不足够。本实验不需要这两种功能。

完成后，运行 `azd ai agent delete` 。在确认提示处检查目标名称；请 <strong>不要</strong> 删除共享项目或资源组。在脚本中， `--no-prompt` 还需要 `--force` 作为明确同意。请参阅 [使用 Copilot 工具框架](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) 了解当前的工具、文件、身份和预览限制。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->