# 课程 4：使用 Microsoft Foundry 托管代理 + ChatKit 部署代理

本课程演示如何将一个使用工具的代理部署到 Microsoft Foundry 作为托管代理，并创建基于 ChatKit 的前端与之交互。

## 架构

托管代理是一个 **单个 `DevOnboardingAgent`** (运行在 `gpt-5.1`) 它使用两个托管工具回答开发人员入职相关问题： <strong>文件搜索</strong> 工具，用于搜索员工目录向量存储；以及 **Microsoft Learn MCP** 工具。ChatKit React 前端与 FastAPI 后端通信，后端通过 Foundry **Responses API**.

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

1. **Microsoft Foundry 项目** 位于支持托管代理和所用工具的区域
   (课程示例使用 North Central US；请查看 [当前可用性](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents))
2. **Azure CLI** 已完成身份验证 (`az login`)
3. **Azure Developer CLI** (`azd`) 以及 Microsoft Foundry 扩展（建议使用此扩展进行部署）
4. **Python 3.13** 用于托管运行时 (ChatKit 也支持 Python 3.12)，以及 **Node.js 22.12+** 用于 Vite
5. 一个 `gpt-5.1` 部署，以及一个员工目录向量存储 <strong>位于同一项目中</strong>. 如有需要，请使用 [课程向量存储设置脚本](../../../setup_vector_store.py) 。
6. 具有 **Foundry Project Manager** 角色以进行部署，并为代理的身份提供适当的模型和工具访问权限。请参阅 [托管代理权限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 快速入门

> **为什么要使用托管代理?** 提示代理允许 Foundry 运行由模型、指令
> 和支持的工具组成的配置；托管代理则运行你自己的代码和框架。
> 本课程继续由 Microsoft Agent Framework 负责编排、依赖项和未来
> 交接，同时由 Foundry 管理托管。
> 下面的部署从一个使用工具的入职代理开始，而不是课程 2–3 中的完整多代理
> 工作流。
> 请先回顾 [课程 1 中的代理类型选择](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> 再为自己的场景选择运行时。

### 1. 设置环境变量

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. 部署托管代理

**选项 A：使用以下命令部署源代码： `azd` (推荐；无需 Docker 或注册表).** 从
`lesson-4-agentdeployment`开始。清单使用现有项目和模型；不要仅为运行此示例而创建
新项目。使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1
扩展时，非交互式 Python 脚手架默认采用代码部署。此处的模板
已选择该方式： `codeConfiguration` 指定 Python 3.13，并 `main.py`. `azd deploy` 上传
源代码以进行远程构建；它 <strong>不会</strong> 构建旁边的 Dockerfile。服务的
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 会将虚拟环境、 `.env` 文件和
其他本地文件排除在上传内容之外。部署和调用可能会产生费用。

```bash
azd ext install microsoft.foundry
azd auth login
azd ai agent init --template ./hosted-agent/azure.yaml --src ./onboarding-deploy \
  --agent-name "<your-unique-agent-name>" --project-id "<existing-foundry-project-ARM-ID>" \
  --model-deployment "<existing-gpt-5.1-deployment-name>" --no-prompt
cd onboarding-deploy
azd env set MODEL_DEPLOYMENT "<existing-gpt-5.1-deployment-name>"
azd env set VECTOR_STORE_ID "<employee-directory-vector-store-id>"
azd deploy --no-prompt
azd ai agent show --output json
azd ai agent doctor
```

使用一个新的目标目录来 `init`；之后运行的 `azd` 命令以及对代理所做的更改都应在该
初始化副本中进行。使用项目 **资源 ID** 来指定 `--project-id`，而不是其 HTTPS API 终结点。
部署会读取 `azd` 环境变量， <strong>而不是</strong> 你的课程 `.env`。Foundry 会注入这些值， `FOUNDRY_PROJECT_ENDPOINT`;
清单提供模型和向量存储的值。等待你的版本显示为
<strong>活动</strong>, 后，再将课程中的 `HOSTED_AGENT_NAME` 设置为 `.env` 已部署代理的 <strong>名称</strong>
，该名称来自 `show`。如果重复使用其他人的代理名称，就会创建他们代理的一个版本。
如需查看终结点、会话文件和日志，请参阅 [操作已部署的托管
代理](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
另请参阅 [使用 Agent Framework 进行托管](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**选项 B：注册自己的 Linux 容器.** 使用现有注册表。你需要具有推送访问权限，
并且 Foundry 项目的托管标识需要具有 **AcrPull** (或 **Container Registry Repository
Reader** （适用于启用了 ABAC 的注册表）)。请参阅 [容器要求和权限](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
将课程中的 `IMAGE_URI` 设置为注册表登录服务器、存储库和唯一标记。 `.env` 。
通过 `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

Foundry 会自动预配每个已注册的版本。可选的 [注册表 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
仅创建 ACR 和资源组；它不会配置 Foundry 或分配注册表角色。

### 3. 启动 ChatKit 后端

在 <strong>存储库根目录下打开一个新终端</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

服务器会加载 `../.env`。访问 `http://127.0.0.1:8001/health` 以检查本地就绪状态
此操作不会调用 Foundry。发送消息时，服务器会使用你的开发人员身份以及指定代理的默认发布版本。
ChatKit 会在本地使用自己的 SQLite 对话记录，并在每轮对话中发送最近的消息。
。

### 4. 启动 ChatKit 前端

在另一个 <strong>存储库根目录下打开一个新终端</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

打开 `http://localhost:3000`。Vite 会将 `/chatkit` 代理到 `127.0.0.1:8001`；如果更改了
后端端口，请在启动 Vite 时设置 `BACKEND_URL` 。两个服务器都是 <strong>仅供单用户使用的本地演示</strong>.
不要将代理或后端暴露给其他用户。生产环境需要身份验证、针对用户的
存储上下文、同源 `/chatkit` 路由，以及在前端构建时注册的公开 `VITE_CHATKIT_API_DOMAIN_KEY`
。浏览器还需要能够访问 OpenAI ChatKit CDN。

### 5. 测试应用程序

在浏览器中打开 `http://localhost:3000` 并尝试以下查询：

**员工搜索:**
- “我是新来的，! 有人曾在 Microsoft 工作过吗？”
- “谁有使用 Azure Functions 的经验？”

**学习资源:**
- “为 Kubernetes 制定一条学习路径”
- “我应该考取哪些云架构认证？”

**编程帮助:**
- “帮我编写连接 CosmosDB 的 Python 代码”
- “演示如何创建 Azure Function”

**跨两个工具的问题:**
- “我即将担任云工程师。我应该与谁联系，又应该学习什么？”

## 项目结构

```
lesson-4-agentdeployment/
├── .env.example                 # Environment variables template
├── README.md                    # This file
├── hosted-agent/               # Microsoft Foundry hosted agent
│   ├── main.py                 # Single tool-using onboarding agent
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Container definition
│   ├── deploy.py               # Optional SDK container registration
│   └── azure.yaml              # azd source deployment and runtime environment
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

## 代理及其工具

托管代理是一个 <strong>单代理</strong> (`DevOnboardingAgent`，定义于 `hosted-agent/main.py`) 中，负责处理三个入职领域。它没有编排多个子代理，而是将每项功能作为工具提供 (或直接依赖模型处理):

| 功能 | 处理方式 | 工具 |
|-----------|------------------|------|
| <strong>员工搜索和联系人查询</strong> | Foundry 托管的文件搜索，搜索员工目录向量存储 | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>学习和培训</strong> | Microsoft Learn MCP 服务器 (托管的 MCP 工具) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>编程辅助</strong> | 由 `gpt-5.1` 模型直接处理 — 无需外部工具 | — |

代理通过 `Agent(client=client, ...)` 创建，并通过端口 8088 使用
`ResponsesHostServer(agent).run()`提供服务。主机适配器负责处理 Responses 历史记录；内部模型
客户端不会另外存储重复的对话记录。

> **设计说明.** 本课程的早期草稿使用了一个 `HandoffBuilder` 多代理工作流 (分类 → 专家代理)。发布的代理是一个使用工具的单代理，对于入职类问答而言，部署和推理都更加简单。如需查看多代理编排和交接的示例，请参阅课程 2 和课程 3。

## 对托管代理进行冒烟测试 (CI 门禁)

托管代理“成功”部署，只能证明控制平面接受了
定义；它并 <strong>不能</strong> 证明代理确实能够回答问题。缺失的依赖项、
错误的模型路由或过期的连接，都可能导致代理状态显示正常但毫无响应。

本课程提供了一个轻量级的 <strong>冒烟测试</strong> ，用作快速、低成本的部署后
门禁。它使用 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action 向代理的 Foundry **Responses** 终结点发送 POST 请求
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
并断言返回的文本。它可以在几秒内检测出部署故障、身份验证回归、
系统提示词偏移和线程处理故障。

> 冒烟测试 <strong>不是</strong> 课程 3 中完整评估的替代方案
> [；它们是补充手段。冒烟测试可以](../lesson-3-agent-evals/README.md) 回答
> 代理是否可访问、是否有响应，以及是否遵循基本的提示词预期 *"；评估则回答?"*;
> 响应质量如何 *"。请在每次部署时运行这个低成本门禁。?"*. 。

### 测试内容

测试目录位于 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
，涵盖代理的三个领域，以及提示词遵循情况和多轮对话线程处理：

| 测试 | 验证内容 |
|------|------------------|
| `reachability` | 代理会返回非空且符合主题的文本 |
| `employee-search` | 文件搜索领域会返回正常的 `200` (回复内容依赖数据) |
| `learning-path` | 学习领域会呼应主题，并生成路径式回答 |
| `coding-assistance` | 编程领域会返回类似代码的 Python 答案 |
| `prompt-adherence-offtopic` | 回复会避免提及特定的蛋糕食谱术语；这只是代理性检查，并非质量评估 |
| `threading-turn-1/2` | 通过 `previous_response_id` |

### 在 CI 中运行

该 [Foundry 课程验证工作流](../../../.github/workflows/smoke-test-hosted-agent.yml)
无需 Azure 账户即可检查 Python 行为、前端构建、部署打包和文档。请参阅
中的 [验证示例](../README.md#validate-the-samples) 了解本地运行命令。
连接 Azure 的冒烟测试是单独的：在 Actions 中，选择 **Foundry 课程验证 → Run
workflow** ，目标为 `main`，选择 `hosted` 并指定一个现有代理。测试会发送可能产生费用的提示词；
它不会部署资源。

为冒烟测试作业配置以下仓库 <strong>变量</strong> 和 <strong>机密</strong> ：

| 类型 | 名称 | 值 |
|------|------|-------|
| 变量 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 变量 | `HOSTED_AGENT_NAME` | 已部署代理名称 (例如 `dev-onboarding` — 必须与部署名称匹配) |
| 机密 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | 用于 `azure/login` |

的 OIDC 联合身份。运行器身份需要在 **Foundry User** 角色，在 **Foundry 项目范围内** ，以便执行本
示例的 Responses 和对话操作。此角色以前名为 **Azure AI User**;
，其角色 ID 保持不变。角色更名过渡期间请使用角色 ID：

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 在本地运行

推送前也可以运行同一测试目录。获取范围限定为
`https://ai.azure.com/` 的数据平面令牌，并将运行器指向你的部署：

```bash
# From the course repo root; the runner can obtain a token from your active az login.
git clone --branch v1.0.1 --depth 1 https://github.com/JFolberth/ai-smoketest
python ai-smoketest/scripts/smoke-tests.py \
  --project-endpoint "https://<account>.services.ai.azure.com/api/projects/<project>" \
  --agent-name dev-onboarding \
  --tests-file lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json
```

退出代码： `0` 全部通过， `1` 断言失败， `2` 运行器错误 (测试目录错误 / 令牌错误).

## 验证内容

于 2026 年 12 月 10 日在一个临时 Microsoft Foundry 项目上进行检查，该项目使用了一个 `gpt-5.1` 部署。

| 步骤 | 结果 |
|------|--------|
| `setup_vector_store.py` 等待索引完成，然后代理回答员工目录相关问题 | 实时运行 |
| 在本地运行托管代理：基于目录内容的回答和编程回答 | 实时运行 |
| 选项 A 源代码部署， `show`, `doctor`，在同一会话中调用两次并回忆第一轮内容 | 使用较早版本的 `azure.ai.agents` 扩展进行实时运行 (beta.22) ，随后再次使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1 |
| 针对已部署代理的 `hosted-agent/tests/smoke-tests.json` 冒烟测试用例 | 第一次运行通过了 7 项中的 6 项，因为代理回答了一个偏离主题的请求。随后收紧了 `main.py` 中的范围指令，重放后两种工具链都通过了 7 项中的 7 项 |
| 针对已部署代理的 ChatKit 后端：流式回复，以及重启后重放对话 | 仅使用较早版本的扩展进行实时运行。前端已构建，但未通过浏览器操作 |
| `azd ai agent delete --force` | 实时运行；代理及其版本已删除 |
| 离线测试 (`hosted-agent` 2, `chatkit-server` 4)、容器构建和 `/readiness` 探测 | 测试和容器构建在本地均通过； `/readiness` 返回 HTTP 200，且 Docker 健康检查通过。这些已配置为拉取请求 CI 检查；重写后的工作流尚未在 GitHub 上运行 |

**未运行:** 选项 B (`deploy.py` 推送到你自己的注册表并注册映像)，
手动 GitHub Actions 冒烟测试作业，以及 GitHub 托管的 CI 容器构建。

## 故障排除

### 代理无响应
- 确认托管代理已部署并正在 Microsoft Foundry 中运行
- 检查 `HOSTED_AGENT_NAME` 与你的部署相符，且某个发布版本处于 <strong>活动状态</strong>

### 向量存储错误
- 确保 `VECTOR_STORE_ID` 设置正确
- 确认向量存储中包含员工数据

### 身份验证错误
- 运行 `az login` 以刷新凭据
- 确认你有权访问 Microsoft Foundry 项目

## 资源

- [Microsoft Foundry 托管代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 自托管示例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI 冒烟测试 GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 对 Microsoft Foundry 代理进行冒烟测试 (博客)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示代理](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [将 Microsoft Copilot harness 与提示代理配合使用 (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告和托管代理弹性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Copilot Studio 中的 Microsoft Copilot harness 提供支持的代理](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较 Microsoft 365 Copilot 的声明式代理和自定义引擎代理](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的基于角色的访问控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 后续步骤

如果要为专用测试代理 <strong>专用测试代理</strong>, 运行 `azd ai agent show --output json` 在初始化的副本中
并在运行前确认名称 `azd ai agent delete --force`。这会删除 <strong>所有版本</strong>
并终止代理的会话。删除任何测试对话、员工目录
向量存储 <strong>及其单独上传的源文件</strong> 但前提是它们是为本练习创建的。
删除你创建的任何映像。只有在确认专用实验
资源组中不包含任何共享项目、模型或数据后，才将其删除。停止
本地服务器并删除 `chatkit-server/chatkit_onboarding.db` 如果不再需要其文字记录。

你的代理在 Microsoft 管理的基础设施上运行。若要将其用于企业生产环境——
控制其数据的存储位置 (数据主权、专用网络、自带 Azure
Cosmos DB / 存储 / AI Search) 以及对其工具进行治理——请继续学习
**[第 5 课：生产环境中的托管代理](../lesson-5-hosted-agents-production/README.md)**, 其中
阐释了 <strong>托管代理</strong> 与 <strong>功能主机</strong>.

部署代理后，你还可以 [使用例程按计划运行它](../lesson-10-routines/README.md)
(预览版) 并 [在生产环境中监控它](../lesson-12-production-monitoring/README.md).
若要通过冒烟测试和评估来控制变更，然后发布经过测试的版本，请参阅
[第 13 课：代理的 CI/CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->