# 第 2 课：代理开发

在第 1 课中，你将入职问题映射到了工具。在本课中，你将配置你的第一个本地代理，使用员工目录验证答案，并了解协调器如何将请求交给专用代理。

## 工具和设置说明

### Microsoft Foundry

这些示例在你的 Python 进程中运行，并使用 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) 进行模型推理和托管工具调用。打开其 DevUI 并不会部署代理。发送消息和存储文件可能会产生费用。

### OpenAI 模型

本课程中的代理代码示例已配置为通过 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

按照 [设置 Microsoft Foundry 资源](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) 来部署 `gpt-5.1` 用于聊天。对于编码请求，也要在同一项目中部署 `gpt-5-codex` 。记录 <strong>部署名称</strong>, 这些名称不一定与模型名称相同。

### Microsoft Agent Framework

如前所述，我们将使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 来创建和协调 AI 代理。

在仓库根目录下，创建一个虚拟环境，并使用 **Python 3.12 或更高版本** 并激活它。然后安装课程指定版本的程序包：

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 使用 Azure 进行身份验证

代理使用你的 Azure CLI 凭据向 Microsoft Foundry 进行身份验证
(`AzureCliCredential`)，因此你必须先登录，然后才能运行任何示例：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

确保你的帐户在 Foundry 项目中具有 **Foundry User** 角色，以便它能够构建
和测试代理。此角色以前称为 **Azure AI User**; ，其角色 ID 和核心
权限保持不变。请参阅 [Foundry 基于角色的访问控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
如果门户在名称更改逐步推出期间仍显示旧名称。

### 设置 .env 变量

要运行本课程中的代码示例，你需要在此项目的根目录中创建一个 `.env` 文件。 

为方便起见，你可以复制提供的 `.env.example` 文件：

```bash
cp .env.example .env
``` 

填写以下部署设置：

| 变量 | 含义 | 查找位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry <strong>项目</strong> 终结点，以 `/api/projects/<project>` | 结尾 **Foundry 门户 → 你的项目 →** → <em>概述</em> |
| `FOUNDRY_MODEL` | 代理运行所用的模型部署名称 (例如 `gpt-5.1`) | Foundry 门户 → **模型 + 终结点** |
| `FOUNDRY_CODING_MODEL` | 用于编码的部署 (默认为 `gpt-5-codex`) | 同一项目 → **模型 + 终结点** |

### 创建员工向量存储

员工代理、交接工作流和第 3 课会搜索存储在
Microsoft Foundry <strong>向量存储</strong>. 中 `.env`
创建一次，然后将显示的 ID 复制到你的 `VECTOR_STORE_ID` (中；从仓库根目录运行，以便它能够读取你的 `.env`):

```bash
python setup_vector_store.py
```

两个设置入口都会将相同内容上传到 [`data/employees.md`](../data/employees.md) 新存储中；只运行其中一个。如果使用自己的存储帐户，请检查 [文件搜索权限](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)，包括 **Storage Blob Data Contributor** 上传所需的权限。

### 运行示例

每个代理都会运行自己的本地 DevUI。例如：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

打开 `http://localhost:8090`。如果 DevUI 要求提供 bearer token，请粘贴终端中显示的 **本地 DevUI 令牌** ，不要使用 Azure 或 GitHub 凭据。尝试询问“谁负责 AI Engineering Team？”，并对照 [`data/employees.md`](../data/employees.md)检查答案。使用 Ctrl+C 停止服务器。第 3 课继续使用此向量存储；课程结束后，请将其及上传的文件从项目中删除。

## 本课中的代理

每个示例都是使用 Microsoft Agent Framework 构建的独立代理。它们共同
实现你在 [第 1 课](../lesson-1-agent-design/README.md):

| 示例 | 第 1 课中的场景 | 使用的工具 | 端口 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 场景 1 — 员工搜索 | Foundry 托管的 <strong>文件搜索</strong> （基于向量存储） | 8090 |
| `task-recommendation-agent.py` | 场景 2 — 任务推荐 | **GitHub MCP** 服务器 (托管的 MCP 工具) | 8095 |
| `azure-learning-agent.py` | 场景 3 — 编码助手 (研究) | **Microsoft Learn MCP** 服务器 (托管的 MCP 工具) | 8092 |
| `coding-agent.py` | 场景 3 — 编码助手 (编码) | 直接使用编码模型；不使用 Code Interpreter 工具 | 8093 |
| `learning-recommendation-agent.py` | 支持代理 | Learn MCP + 推理 | 8091 |
| `agent-orchestration.py` | 路由处理人员、学习和编码问题 (不会调用 GitHub) | 多代理 <strong>交接</strong> 协调 | 8094 |

要尝试交接，请启动 `python lesson-2-agent-development/agent-orchestration.py` 并打开端口 8094。询问“给我一个由 HTTP 触发的 Azure Function 的 Python 示例。”观察分诊代理先将请求交给学习代理查找文档，再交给编码代理生成代码片段。自行运行前，请先检查生成的代码。

> **关于任务推荐代理的说明.** `task-recommendation-agent.py` 需要一个
> `GITHUB_PERSONAL_ACCESS_TOKEN` 位于你的 `.env` (请在
> <https://github.com/settings/personal-access-tokens/new>)创建。它会读取你指定的仓库中开发人员最近的 GitHub
> 提交记录和未解决的问题。请使用有效期较短的细粒度
> 令牌，并仅授予只读 **Contents** 和 **Issues** 权限，且只允许访问所需的仓库。
> 代理会通过 Foundry 将令牌转发给 GitHub。不要将令牌粘贴到 DevUI 中。

要将这些进程内代理与 Foundry 中的版本化资源进行比较，请继续学习 [已保存提示代理和 Microsoft Copilot harness 示例](./saved-agents/README.md)。若要让用户通过说话而不是打字来与代理交互，请参阅 [第 11 课：语音代理](../lesson-11-voice-agents/README.md).

## 资源

- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [将 Microsoft Copilot harness 与提示代理配合使用 (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告和托管代理的韧性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驱动的 Copilot Studio 代理](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较适用于 Microsoft 365 Copilot 的声明式代理和自定义引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中基于角色的访问控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->