# 第 4 课：使用 Microsoft Foundry Hosted Agents 和 ChatKit 部署智能体

本课演示如何将使用工具的智能体作为托管智能体部署到 Microsoft Foundry，并创建基于 ChatKit 的前端与其交互。

## 架构

托管智能体是一个 **单个 `DevOnboardingAgent`** (运行于 `gpt-5.1`) 它使用两个托管工具回答开发人员入职问题：一个针对员工目录向量存储的 **File Search** 工具，以及 **Microsoft Learn MCP** 工具。ChatKit React 前端与 FastAPI 后端通信，后端通过 Foundry 的 **Responses API 调用智能体**.

```mermaid
flowchart TD
    U["User's Browser<br/>ChatKit React frontend<br/>localhost:3000"] -->|HTTP / SSE| B["ChatKit Backend<br/>FastAPI + SQLite store<br/>localhost:8001"]
    B -->|Foundry Responses API| A

    subgraph F["Microsoft Foundry (Hosted Agent)"]
        A["DevOnboardingAgent<br/>model: gpt-5.1"]
        A --> T1["File Search tool<br/>employee-directory vector store"]
        A --> T2["Microsoft Learn MCP tool<br/>learn.microsoft.com/api/mcp"]
    end
```

## 先决条件

1. **Microsoft Foundry 项目** 位于美国中北部区域
2. **Azure CLI** 已完成身份验证 (`az login`)
3. **Azure Developer CLI** (`azd`) 已安装
4. **Python 3.12+** 和 **Node.js 18+**
5. <strong>向量存储</strong> 已创建并包含员工数据

## 快速入门

### 1. 设置环境变量

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Edit .env with your Microsoft Foundry project details
```

### 2. 部署托管智能体

**选项 A：使用 Azure Developer CLI (推荐)**

```bash
cd hosted-agent
azd auth login
azd agent deploy
```

**选项 B：使用 Docker 和 Azure Container Registry**

```bash
cd hosted-agent

# Build the container
docker build -t developer-onboarding-agent:latest .

# Tag for ACR
docker tag developer-onboarding-agent:latest <your-acr>.azurecr.io/developer-onboarding-agent:latest

# Push to ACR
az acr login --name <your-acr>
docker push <your-acr>.azurecr.io/developer-onboarding-agent:latest

# Deploy via Microsoft Foundry portal or SDK
```

### 3. 启动 ChatKit 后端

```bash
cd chatkit-server
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

服务器将启动于 `http://localhost:8001`

### 4. 启动 ChatKit 前端

```bash
cd chatkit-server/frontend
npm install
npm run dev
```

前端将启动于 `http://localhost:3000`

### 5. 测试应用程序

在浏览器中打开 `http://localhost:3000` ，然后尝试以下查询：

**员工搜索:**
- “我是新来的! 有人在 Microsoft 工作过吗？”
- “谁有使用 Azure Functions 的经验？”

**学习资源:**
- “为 Kubernetes 制定一条学习路径”
- “我应该考取哪些云架构相关认证？”

**编程帮助:**
- “帮我编写连接 CosmosDB 的 Python 代码”
- “向我展示如何创建 Azure Function”

**多智能体查询:**
- “我刚开始担任云工程师。我应该联系哪些人，又应该学习什么？”

## 项目结构

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── implementation-plan.md       # Detailed implementation guide
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Multi-agent workflow implementation
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   └── agent.yaml              # Agent deployment configuration
└── chatkit-server/             # ChatKit server application
    ├── app.py                  # FastAPI backend
    ├── store.py                # SQLite persistence layer
    ├── requirements.txt        # Python dependencies
    └── frontend/               # React frontend
        ├── package.json
        ├── vite.config.ts
        ├── tsconfig.json
        ├── index.html
        └── src/
            ├── main.tsx
            ├── App.tsx
            ├── App.css
            └── index.css
```

## 智能体及其工具

托管智能体是一个 <strong>单一智能体</strong> (`DevOnboardingAgent`，定义于 `hosted-agent/main.py`) ，负责处理三个入职领域的问题。它不编排多个独立的子智能体，而是将各项能力作为工具提供 (或直接依靠模型处理):

| 能力 | 处理方式 | 工具 |
|-----------|------------------|------|
| <strong>员工搜索与人脉建立</strong> | Foundry 托管的 File Search，在员工目录向量存储中搜索 | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>学习与培训</strong> | Microsoft Learn MCP 服务器 (托管 MCP 工具) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>编程辅助</strong> | 由 `gpt-5.1` 模型直接处理，无需外部工具 | — |

智能体使用以下方式创建： `client.as_agent(name="DevOnboardingAgent", instructions=..., tools=[file_search_tool, learn_mcp_tool])` 并使用以下方式提供服务： `from_agent_framework(agent).run()`.

> **设计说明.** 本课早期草稿使用了 `HandoffBuilder` 多智能体工作流 (分流 → 专家)。实际提供的是一个使用工具的单一智能体，更易于部署和理解，适合入职问答。有关多智能体编排和交接的示例，请参阅第 2 课和第 3 课。

## 托管智能体的冒烟测试 (CI 门禁)

“成功”部署托管智能体只能证明控制平面接受了
定义，并 <strong>不能</strong> 证明智能体确实能够回答。缺失的依赖项、
错误的模型路由或过期的连接都可能导致智能体状态显示正常，却没有响应。

本课提供了一个轻量级 <strong>冒烟测试</strong> ，作为快速、低成本的部署后
门禁。它使用 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action 向智能体的 Foundry **Responses** 端点发送 POST 提示
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
并对返回的文本进行断言。它能在数秒内发现部署故障、身份验证回归、
系统提示词漂移和会话线程故障。

> 冒烟测试 <strong>不能</strong> 替代
> [第 3 课](../lesson-3-agent-evals/README.md) 中的完整评估，而是对其的补充。冒烟测试
> 回答 *"智能体是否可访问、是否响应，以及是否遵循基本的提示要求?"*;
> 评估回答 *"响应的质量如何?"*. 每次部署时都应运行这个低成本门禁。

### 测试内容

测试目录位于 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
，涵盖智能体的三个领域，以及提示遵循情况和多轮会话线程：

| 测试 | 验证内容 |
|------|------------------|
| `reachability` | 智能体返回非空且符合主题的文本 |
| `employee-search` | 文件搜索领域返回正常的 `200` (回复取决于数据) |
| `learning-path` | 学习领域回应指定主题并生成学习路径式的答案 |
| `coding-assistance` | 编程领域返回代码形式的 Python 答案 |
| `prompt-adherence-offtopic` | 偏离主题的请求会被引导回正题，而不是得到详细回答 |
| `threading-turn-1/2` | 通过以下方式跨轮次保留会话状态： `previous_response_id` |

### 在 CI 中运行

位于以下位置的工作流 [`.github/workflows/smoke-test-hosted-agent.yml`](../../../.github/workflows/smoke-test-hosted-agent.yml)
包含两个作业：

- **`static`** — 快速且无需 Azure 的门禁，在每次拉取请求和推送时运行：
  它会编译所有 Python 源文件 (`py_compile`) 并检查 Markdown 链接。无需密钥，
  因此可用于来自分支仓库的拉取请求。
- **`smoke`** — 下文介绍的连接 Azure 的冒烟测试。它按需运行
  (Actions → **Agent CI (静态检查 + 冒烟测试)** → Run workflow) 也可以接在
  部署工作流之后运行。

为冒烟测试作业配置以下仓库 <strong>变量</strong> 和 <strong>密钥</strong> ：

| 类型 | 名称 | 值 |
|------|------|-------|
| 变量 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 变量 | `HOSTED_AGENT_NAME` | 已部署的智能体名称 (例如 `dev-onboarding` — 必须与部署配置一致) |
| 密钥 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | 用于以下对象的 OIDC 联合身份： `azure/login` |

运行器身份需要拥有 **`Azure AI User`** 角色，其作用域为 **Foundry 项目** ，以便
调用 Responses (和 conversations) 数据平面端点。可通过以下方式授予：

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "Azure AI User" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 在本地运行

推送前也可以运行同一个测试目录。获取作用域为以下对象的数据平面令牌：
`https://ai.azure.com/` ，并将运行器指向你的部署：

```bash
# Audience MUST be https://ai.azure.com/ (cognitiveservices.azure.com tokens are rejected)
export FOUNDRY_TOKEN=$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)

git clone https://github.com/JFolberth/ai-smoketest && cd ai-smoketest
python runner.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file ../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

退出代码： `0` 全部通过， `1` 断言失败， `2` 运行器错误 (目录无效 / 令牌无效).

## 故障排除

### 智能体无响应
- 确认托管智能体已在 Microsoft Foundry 中部署并运行
- 检查 `HOSTED_AGENT_NAME` 和 `HOSTED_AGENT_VERSION` 是否与部署配置一致

### 向量存储错误
- 确保 `VECTOR_STORE_ID` 设置正确
- 确认向量存储包含员工数据

### 身份验证错误
- 运行 `az login` 以刷新凭据
- 确保你有权访问 Microsoft Foundry 项目

## 资源

- [Microsoft Foundry Hosted Agents 文档](https://learn.microsoft.com/en-us/azure/ai-foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [ChatKit 集成示例](https://github.com/microsoft/agent-framework/tree/main/python/samples/demos/chatkit-integration)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI Smoke Test GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 对 Microsoft Foundry 智能体进行冒烟测试 (博客)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)

---

## 后续步骤

你的智能体运行在 Microsoft 托管的基础设施上。要将其投入企业生产环境，
控制其数据的存放位置 (数据主权、专用网络、自带 Azure
Cosmos DB / Storage / AI Search) 并治理其工具，请继续学习
**[第 5 课：生产环境托管智能体](../lesson-5-hosted-agents-production/README.md)**, 该课
解释了以下两者之间的关键区别： **Hosted Agents** 和 **Capability Hosts**.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->