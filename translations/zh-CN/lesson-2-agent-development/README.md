# 第 2 课：智能体开发

欢迎来到“从零到生产环境构建 AI 智能体课程”的第二课!

本课将介绍：

- 创建 AI 智能体所需的工具
  
- 开发资源的设置说明

- AI 智能体开发最佳实践
  
- 创建 AI 智能体的代码详解
  
我们先来看看创建 AI 智能体所需的工具。

## 工具和设置说明

### Microsoft Foundry

用于访问大语言模型 (LLM) 我们将使用 [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry)。使用 Foundry 会产生费用，因此，如果您尚未获得访问权限，请务必按照说明设置账户。

### OpenAI 模型

本课程中的智能体代码示例已配置为通过 [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry).

请参阅本指南，了解如何使用 Foundry 部署模型： [在 Foundry 门户中部署 Microsoft Foundry 模型](https://learn.microsoft.com/azure/ai-foundry/foundry-models/how-to/deploy-foundry-models?view=foundry-classic)

选择一个 GPT-5 系列模型 (例如 `gpt-5.1`) 供本课程使用。请避免使用 GPT-4o 和 GPT-4.1 等已退役模型，它们将于 2026 年停止服务。

### Microsoft Agent Framework

如前所述，我们将使用 [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) 来创建和编排 AI 智能体。

您需要 **Python 3.12 或更高版本**. 要安装 Microsoft Agent Framework 和其他必需的软件包，请在此项目的根目录下运行以下命令：

```bash
pip install -r requirements.txt
```

### 使用 Azure 进行身份验证

智能体使用您的 Azure CLI 凭据向 Microsoft Foundry 进行身份验证
(`AzureCliCredential`)，因此运行任何示例之前，您必须先登录：

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

请确保您的账户在 Foundry **Azure AI User** 角色 (或同等角色) 具有相应权限
项目中，以便调用模型和智能体 API。

### 设置 .env 变量

要运行本课程中的代码示例，您需要在此项目的根目录下创建一个 `.env` 文件。 

为方便起见，您可以复制所提供的 `.env.example` 文件：

```bash
cp .env.example .env
``` 

然后填写智能体读取的两个变量 (该 `FoundryChatClient` 会读取这些变量
自动):

| 变量 | 说明 | 查找位置 |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | 您的 Foundry <strong>项目</strong> 端点，以……结尾 `/api/projects/<project>` | Foundry 门户 → 您的项目 → <strong>概览</strong> → <em>端点</em> |
| `FOUNDRY_MODEL` | 智能体运行所用的模型部署名称 (例如 `gpt-5.1`) | Foundry 门户 → **模型 + 端点** |

### 创建员工向量存储

其中一个示例—— <strong>员工搜索智能体</strong> ——会搜索存储在
Microsoft Foundry <strong>向量存储</strong>. 中员工目录。只需创建一次，然后将显示的 ID 复制到您的 `.env`
中，作为 `VECTOR_STORE_ID` (从仓库根目录运行，以便自动读取您的 `.env`):

```bash
python lesson-2-agent-development/setup_vector_store.py
```

### 运行一个示例

每个智能体都会运行自己的本地 DevUI。例如：

```bash
python lesson-2-agent-development/employee-search-agent.py
```

然后在浏览器中打开显示的 `http://localhost:<port>` URL，即可与智能体聊天。

## 本课中的智能体

每个示例都是使用 Microsoft Agent Framework 构建的独立智能体。它们共同
实现了您在 [第 1 课](../lesson-1-agent-design/README.md):

| 示例 | 第 1 课场景 | 使用的工具 | 端口 |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | 场景 1——员工搜索 | 由 Foundry 托管的 <strong>文件搜索</strong> （基于向量存储） | 8090 |
| `task-recommendation-agent.py` | 场景 2——任务推荐 | **GitHub MCP** 服务器 (托管的 MCP 工具) | 8095 |
| `azure-learning-agent.py` | 场景 3——代码助手 (研究) | **Microsoft Learn MCP** 服务器 (托管的 MCP 工具) | 8092 |
| `coding-agent.py` | 场景 3——代码助手 (编码) | <strong>代码解释器</strong> | 8093 |
| `learning-recommendation-agent.py` | 辅助智能体 | Learn MCP + 推理 | 8091 |
| `agent-orchestration.py` | 串联各个场景 | 多智能体 <strong>移交</strong> 编排 | 8094 |

> **关于任务推荐智能体的说明.** `task-recommendation-agent.py` 需要一个
> `GITHUB_PERSONAL_ACCESS_TOKEN` 在您的 `.env` (在此创建一个
> <https://github.com/settings/personal-access-tokens/new>)。它会读取开发者近期的
> GitHub 活动，并推荐 1–3 个符合条件的未解决议题——这正是场景 2 的设计。
> 这是唯一会调用 GitHub 的示例；其他示例只需要您的 Foundry 项目。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->