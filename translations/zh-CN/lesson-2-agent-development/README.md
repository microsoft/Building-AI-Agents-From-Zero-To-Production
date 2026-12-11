# 第 2 课：智能体开发

在第 1 课中，你将入职培训问题映射到了工具。在本课中，你将配置首个本地智能体，使用员工目录核实答案，并了解协调器如何将请求交给专用智能体处理。

## 工具和设置说明

### Microsoft Foundry

示例在你的 Python 进程中运行，并使用 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) 进行模型推理并使用托管工具。打开其 DevUI 不会部署智能体。发送消息和存储文件可能会产生费用。

### OpenAI 模型

本课程中的智能体代码示例已设置为通过 [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

按照 [设置 Microsoft Foundry 资源](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) 来部署 `gpt-5.1` 以用于聊天。对于编码请求，还要在同一项目中部署 `gpt-5-codex` 。记录 <strong>部署名称</strong>, ，它们不一定与模型名称相同。

### Microsoft Agent Framework

如前所述，我们将使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 来创建和编排 AI 智能体。

在仓库根目录中，使用以下命令创建虚拟环境 **Python 3.12 或更高版本** 并激活它。然后安装课程指定版本的程序包：

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 使用 Azure 进行身份验证

智能体使用 Azure CLI 凭据向 Microsoft Foundry 进行身份验证
(`AzureCliCredential`)，因此运行任何示例之前都必须先登录：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

确保你的帐户在 Foundry 项目中具有 **Foundry User** 角色，这样它才能构建
和测试智能体。此角色以前称为 **Azure AI User**; 其角色 ID 和核心
权限保持不变。请参阅 [Foundry 基于角色的访问控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
如果在名称变更推广期间，门户仍显示旧名称。

### 设置 .env 变量

要运行本课程中的代码示例，你需要在此项目的根目录中创建一个 `.env` 文件。 

为方便起见，你可以复制提供的 `.env.example` 文件：

```bash
cp .env.example .env
``` 

填写以下部署设置：

| 变量 | 说明 | 查找位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 你的 Foundry <strong>项目</strong> 终结点，以 `/api/projects/<project>` | 结尾 **Foundry 门户 → 你的项目 →** → <em>概述</em> |
| `FOUNDRY_MODEL` | 终结点 (智能体运行所用的模型部署名称 `gpt-5.1`) | 例如 **Foundry 门户 →** |
| `FOUNDRY_CODING_MODEL` | 模型 + 终结点 (用于编码的部署 `gpt-5-codex`) | 默认为 **同一项目 →** |

### 模型 + 终结点

创建员工向量存储
员工智能体、移交工作流和第 3 课会搜索存储在 **Microsoft Foundry**. 中的员工目录 `.env`
向量存储 `VECTOR_STORE_ID` (创建一次，并将输出的 ID 复制到你的 `.env`):

```bash
python setup_vector_store.py
```

中，作为 [`data/employees.md`](../data/employees.md) 从仓库根目录运行，以便它能找到你的 [两个设置入口都会将相同的](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites)上传到新的存储中；只运行其中一个。如果使用自己的存储帐户，请检查 <strong>文件搜索权限</strong> ，包括用于上传的

### Storage Blob Data Contributor

运行示例

```bash
python lesson-2-agent-development/employee-search-agent.py
```

每个智能体都会运行自己的本地 DevUI。例如： `http://localhost:8090`打开 **。如果 DevUI 要求提供 bearer 令牌，请粘贴终端中的** 本地 DevUI 令牌 [`data/employees.md`](../data/employees.md)，而不是 Azure 或 GitHub 凭据。试着询问“谁管理 AI 工程团队？”，并根据

## 核对答案。使用 Ctrl+C 停止服务器。第 3 课继续使用此向量存储；完成课程后，请从项目中删除该存储及上传的文件。

本课中的智能体
每个示例都是使用 Microsoft Agent Framework 构建的独立智能体。它们共同 [实现你在](../lesson-1-agent-design/README.md):

| 第 1 课 | 中设计的场景 | 示例 | 第 1 课场景 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 所用工具 | 端口 **场景 1 — 员工搜索** Foundry 托管的 | 8090 |
| `task-recommendation-agent.py` | 文件搜索 | <strong>对向量存储进行搜索</strong> 场景 2 — 任务推荐 (GitHub MCP) | 8095 |
| `azure-learning-agent.py` | 服务器 (托管的 MCP 工具) | **场景 3 — 代码助手** 研究 (Microsoft Learn MCP) | 8092 |
| `coding-agent.py` | 服务器 (托管的 MCP 工具) | 场景 3 — 代码助手 | 8093 |
| `learning-recommendation-agent.py` | 代码 | 直接使用编码模型；不使用 Code Interpreter 工具 | 8091 |
| `agent-orchestration.py` | 辅助智能体 (Learn MCP + 推理) | 处理人员、学习和编码相关问题的路由 **不会调用 GitHub** 多智能体 | 8094 |

移交 `python lesson-2-agent-development/agent-orchestration.py` 编排

> **要试用移交功能，请启动.** `task-recommendation-agent.py` 并打开端口 8094。询问“给我一个由 HTTP 触发的 Azure Function 的 Python 示例。”观察分流智能体是否先将请求移交给学习智能体以获取文档，然后再移交给编码智能体以生成代码片段。运行代码前，请先检查生成的代码。
> `GITHUB_PERSONAL_ACCESS_TOKEN` 关于任务推荐智能体的说明 `.env` (需要一个
> <https://github.com/settings/personal-access-tokens/new>)在你的
> 中创建一个，并在
> 处创建。它会读取你指定的仓库中开发者最近的 **GitHub 提交记录和未处理问题。请使用有效期较短、只读的** 令牌，并仅授予对所需仓库的 **Contents** 和
> Issues

访问权限。智能体会通过 Foundry 将令牌转发给 GitHub。请勿将其粘贴到 DevUI 中。 [要将这些进程内智能体与 Foundry 中带版本的资源进行比较，请继续查看](./saved-agents/README.md)已保存的提示智能体和 Microsoft Copilot harness 示例 [。要让用户通过交谈而非输入来与智能体互动，请参阅](../lesson-11-voice-agents/README.md).

## 第 11 课：语音智能体

- [资源](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Foundry Agent Service 中的提示智能体 (将 Microsoft Copilot harness 与提示智能体配合使用)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [预览版](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Microsoft Copilot harness 公告和托管智能体弹性](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Copilot Studio 中由 Microsoft Copilot harness 提供支持的智能体](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [比较适用于 Microsoft 365 Copilot 的声明式智能体和自定义引擎智能体](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->