# 课程 4：使用 Microsoft Foundry 托管代理 + ChatKit 部署代理

本课程演示如何将一个使用工具的代理部署到 Microsoft Foundry 作为托管代理，并创建基于 ChatKit 的前端与之交互。

## 架构

托管代理是一个 **单个 `DevOnboardingAgent`** (运行在 `gpt-5.1`) 上，使用两个托管工具回答开发人员入职问题：一个 <strong>文件搜索</strong> 工具，用于搜索员工目录向量存储；以及一个 **Microsoft Learn MCP** 工具。基于 ChatKit 的 React 前端与 FastAPI 后端通信，后端通过 Foundry **Responses API**.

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
3. **Azure Developer CLI** (`azd`) 并安装 Microsoft Foundry 扩展（建议的部署方式）
4. **Python 3.13** 用于托管运行时 (ChatKit 也支持 Python 3.12)，以及 **Node.js 22.12+** 用于 Vite
5. 一个 `gpt-5.1` 部署和员工目录向量存储 <strong>位于同一项目中</strong>. 如有需要，请使用 [课程向量存储设置脚本](../../../setup_vector_store.py) 。
6. 用于部署的 **Foundry Project Manager** 角色，以及代理标识所需的模型和工具访问权限。请参阅 [托管代理权限](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-permissions).

## 快速入门

> **为什么选择托管代理?** 提示代理允许 Foundry 运行由模型、指令
> 和受支持工具组成的配置；托管代理则运行你自己的代码和框架。
> 本课程继续使用 Microsoft Agent Framework 编排，并由你负责依赖项和后续
> 交接，同时由 Foundry 管理托管。
> 以下部署从一个使用工具的入职代理开始，而不是课程 2–3 中的完整多代理
> 工作流。
> 在为自己的场景选择运行时之前，请回顾 [课程 1 中的代理类型选择](../lesson-1-agent-design/README.md#choosing-an-agent-type)
> 。

### 1. 设置环境变量

```bash
cd lesson-4-agentdeployment
cp .env.example .env
# Set AZURE_AI_PROJECT_ENDPOINT, VECTOR_STORE_ID and the actual MODEL_DEPLOYMENT name.
```

### 2. 部署托管代理

**选项 A：使用以下方式部署源代码 `azd` (推荐；无需 Docker 或容器注册表).** 从
`lesson-4-agentdeployment`开始。清单使用现有项目和模型；不要仅为了运行此示例而配置
新项目。使用 `azd` 1.40.2 和该 `azure.ai.agents` 1.3.1
扩展时，非交互式 Python 脚手架默认使用代码部署。此处的模板
已选择该方式： `codeConfiguration` 指定 Python 3.13，并 `main.py`. `azd deploy` 上传
源代码以进行远程构建；不会 <strong>构建</strong> 旁边的 Dockerfile。该服务的
[`.agentignore`](../../../lesson-4-agentdeployment/hosted-agent/.agentignore) 会从上传内容中排除虚拟环境、 `.env` 文件和
其他本地生成文件。部署和调用可能会产生费用。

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

请为 `init`使用一个全新的目标目录；之后运行 `azd` 命令，并在该
初始化副本中修改代理。项目 **资源 ID** 应填入 `--project-id`而不是其 HTTPS API 终结点。
部署会读取 `azd` 环境变量， <strong>而不是</strong> 你的课程 `.env`。Foundry 会注入这些值， `FOUNDRY_PROJECT_ENDPOINT`;
清单则提供模型和向量存储的值。请等待状态显示
<strong>活动</strong>, ，然后在课程的 `HOSTED_AGENT_NAME` 中设置 `.env` 为 <strong>已部署代理名称</strong>
，名称可在 `show`中找到。重用他人的代理名称会创建其代理的一个版本。
有关如何检查终结点、会话文件和日志，请参阅 [操作已部署的托管代理
。](../lesson-5-hosted-agents-production/README.md#operate-a-deployed-hosted-agent).
另请参阅 [使用 Agent Framework 进行托管](https://learn.microsoft.com/azure/foundry/how-to/develop/framework-hosted-agents).

**选项 B：注册自己的 Linux 容器.** 使用现有注册表。你需要推送权限，
并且 Foundry 项目的托管标识需要具备 **AcrPull** (或 **Container Registry Repository
Reader** 角色（适用于启用了 ABAC 的注册表）)。请参阅 [容器要求和权限](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent).
在课程的 `IMAGE_URI` 中设置 `.env` 为注册表登录服务器、存储库和唯一标记。
从 `lesson-4-agentdeployment`:

```bash
cd hosted-agent
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
az acr login --name <your-acr>
python deploy.py --build  # build linux/amd64, push and register; use --deploy if already pushed
python deploy.py --status <returned-version>
```

开始。Foundry 会自动预配每个已注册的版本。可选的 [注册表 Bicep](../../../lesson-4-agentdeployment/hosted-agent/infra/main.bicep)
只会创建 ACR 和资源组；不会配置 Foundry 或分配注册表角色。

### 3. 启动 ChatKit 后端

在 <strong>存储库根目录的新终端</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server
python -m venv .venv
source .venv/bin/activate  # PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

中，服务器会加载 `../.env`。访问 `http://127.0.0.1:8001/health` 以检查本地就绪状态
，无需调用 Foundry。发送消息时，它会使用你的开发人员标识以及指定代理的默认版本。
ChatKit 会在本地维护自己的 SQLite 对话记录，并在每轮对话中
发送最近的消息。

### 4. 启动 ChatKit 前端

在另一个 <strong>存储库根目录的新终端</strong>:

```bash
cd lesson-4-agentdeployment/chatkit-server/frontend
npm ci
npm run dev
```

中，打开 `http://localhost:3000`。Vite 会将 `/chatkit` 代理到 `127.0.0.1:8001`；如果你更改了
后端端口，请在启动 Vite 时设置 `BACKEND_URL` 。这两个服务器都是 <strong>仅供单用户使用的本地演示</strong>.
后端只接受 `/chatkit` 来自浏览器确切来源的请求，
`http://localhost:3000` 且请求必须带有 `application/json` 内容类型。缺少
`null`或 Origin 不同的请求都会被拒绝，包括不带 Origin 的命令行 API 调用。
这些浏览器请求检查并非身份验证。
不要将代理或后端暴露给其他用户。生产环境需要身份验证、用户专属的
存储上下文、同源 `/chatkit` 路由，以及在前端构建时注册的公共 `VITE_CHATKIT_API_DOMAIN_KEY`
。浏览器还需要能够访问 OpenAI ChatKit CDN。

### 5. 测试应用程序

打开 `http://localhost:3000` 浏览器并尝试以下查询：

**员工搜索:**
- “我刚来这里! 有人曾在 Microsoft 工作过吗？”
- “谁有使用 Azure Functions 的经验？”

**学习资源:**
- “为 Kubernetes 制定一条学习路径”
- “我应该考取哪些云架构认证？”

**编码帮助:**
- “帮我编写连接 CosmosDB 的 Python 代码”
- “向我展示如何创建 Azure Function”

**涉及两个工具的问题:**
- “我刚开始担任云工程师。我应该联系谁，又应该学习什么？”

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

托管代理是一个 <strong>单个代理</strong> (`DevOnboardingAgent`，定义于 `hosted-agent/main.py`) 中，负责处理三个入职领域。它不会编排多个独立子代理，而是将每项功能公开为一个工具 (，或者直接依赖模型处理):

| 功能 | 处理方式 | 工具 |
|-----------|------------------|------|
| <strong>员工搜索与联系人</strong> | Foundry 托管的文件搜索，搜索员工目录向量存储 | `client.get_file_search_tool(vector_store_ids=[...])` |
| <strong>学习与培训</strong> | Microsoft Learn MCP 服务器 (托管 MCP 工具) | `client.get_mcp_tool(url="https://learn.microsoft.com/api/mcp")` |
| <strong>编码协助</strong> | 由 `gpt-5.1` 模型直接处理——无需外部工具 | — |

代理使用 `Agent(client=client, ...)` 创建，并通过端口 8088 和
`ResponsesHostServer(agent).run()`提供服务。主机适配器负责处理 Responses 历史记录；内部模型
客户端不会再存储一份重复的对话记录。

> **设计说明.** 本课程早期草稿使用了 `HandoffBuilder` 多代理工作流 (分流 → 专家代理)。发布的代理是一个使用工具的单体代理，对于入职问答场景而言，部署和理解都更简单。有关多代理编排和交接的示例，请参阅课程 2 和课程 3。

## 对托管代理进行冒烟测试 (CI 门禁)

成功部署托管代理，只能证明控制平面接受了其
定义，并不能 <strong>证明</strong> 代理确实能够回答问题。缺少依赖项、
模型路由错误或连接过期，都可能导致代理状态显示正常却毫无响应。

本课程附带一个轻量级的 <strong>冒烟测试</strong> ，作为快速、低成本的部署后
门禁。它使用 [AI Smoke Test](https://github.com/marketplace/actions/ai-smoke-test)
GitHub Action 向代理的 Foundry **Responses** 终结点发送 POST 提示
(`POST {project_endpoint}/agents/{agent_name}/endpoint/protocols/openai/responses`)
并断言返回文本符合预期。它能在几秒内发现部署故障、身份验证回归、
系统提示漂移和线程处理故障。

> 冒烟测试 <strong>并非</strong> 对课程 3 中完整评估的替代
> [方案](../lesson-3-agent-evals/README.md) ——它们是补充。冒烟测试用于
> 回答 *"代理是否可访问、能否响应，以及是否遵循基本提示要求?"*;
> ；评估则回答 *"响应质量如何?"*. 。每次部署都运行这个低成本门禁。

### 测试内容

测试目录位于 [`hosted-agent/tests/smoke-tests.json`](../../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json)
，涵盖代理的三个领域，以及提示遵循情况和多轮对话线程处理：

| 测试 | 验证内容 |
|------|------------------|
| `reachability` | 代理返回非空且符合主题的文本 |
| `employee-search` | 文件搜索领域返回有效响应 `200` (回复内容取决于数据) |
| `learning-path` | 学习领域会呼应主题并生成路径式回答 |
| `coding-assistance` | 编码领域返回格式类似代码的 Python 答案 |
| `prompt-adherence-offtopic` | 回复不会包含特定的蛋糕食谱相关词语；这只是代理性检查，并非质量评估 |
| `threading-turn-1/2` | 通过以下方式在多轮对话中保留对话状态： `previous_response_id` |

### 在 CI 中运行

该 [Foundry 课程验证工作流](../../../.github/workflows/smoke-test-hosted-agent.yml)
无需 Azure 帐户即可检查 Python 行为、前端构建、部署打包和文档。请参阅
，了解 [验证示例](../README.md#validate-the-samples) 的本地命令。
连接 Azure 的冒烟测试是单独的：在 Actions 中选择 **Foundry 课程验证 → 运行
工作流** ，针对 `main`选择 `hosted` 并指定现有代理。测试会发送计费提示；
不会部署资源。

为冒烟测试作业配置以下仓库 <strong>变量</strong> 和 <strong>机密</strong> ：

| 类型 | 名称 | 值 |
|------|------|-------|
| 变量 | `FOUNDRY_PROJECT_ENDPOINT` | `https://<account>.services.ai.azure.com/api/projects/<project>` |
| 变量 | `HOSTED_AGENT_NAME` | 已部署代理名称 (例如 `dev-onboarding` ——必须与部署名称一致) |
| 机密 | `AZURE_CLIENT_ID` / `AZURE_TENANT_ID` / `AZURE_SUBSCRIPTION_ID` | OIDC 联合身份 `azure/login` |

运行器标识需要在 **Foundry User** 角色，该角色的范围为 **Foundry 项目** ，用于此
示例中的 Responses 和对话操作。此角色以前称为 **Azure AI User**;
；其角色 ID 未更改。在重命名过渡期间，请使用角色 ID：

```bash
az role assignment create \
  --assignee <object-id-or-appId-of-runner-identity> \
  --role "53ca6127-db72-4b80-b1b0-d745d6d5456d" \
  --scope "/subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>"
```

### 在本地运行

推送之前，你可以运行同一测试目录。获取作用域为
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

于 2026 年 12 月 10 日使用临时 Microsoft Foundry 项目进行验证，并部署了一个 `gpt-5.1` 部署。

| 步骤 | 结果 |
|------|--------|
| `setup_vector_store.py` 等待索引完成，然后代理回答员工目录相关问题 | 实时运行 |
| 在本地运行托管代理：基于目录信息的回答和编码回答 | 实时运行 |
| 选项 A 源代码部署， `show`, `doctor`，同一会话中的两次调用会回忆起第一轮内容 | 使用较早版本的 `azure.ai.agents` 扩展实时运行 (beta.22) 并再次使用 `azd` 1.40.2 和 `azure.ai.agents` 1.3.1 |
| 中的冒烟测试用例 `hosted-agent/tests/smoke-tests.json` 针对已部署代理 | 首次运行时 7 项中通过了 6 项，因为代理回答了一个偏离主题的请求。后来收紧了 `main.py` 中的范围指令，随后重放测试在两种工具链上均以 7 项全通过 |
| 针对已部署智能体的 ChatKit 后端：流式回复、重启后重放对话 | 仅使用之前构建的扩展版本进行实时运行。前端已构建，但未通过浏览器进行操作 |
| `azd ai agent delete --force` | 实时运行；智能体及其版本已被移除 |
| 离线测试 (`hosted-agent` 2, `chatkit-server` 4)、容器构建和 `/readiness` 探测 | 测试和容器构建在本地均通过； `/readiness` 返回 HTTP 200，且 Docker 健康检查通过。这些已配置为拉取请求 CI 检查；重写后的工作流尚未在 GitHub 上运行 |

**未运行:** 选项 B (`deploy.py` 推送到你自己的注册表并注册该映像)，以及
手动 GitHub Actions 冒烟测试作业和 GitHub 托管的 CI 容器构建。

## 故障排除

### 智能体无响应
- 确认托管智能体已在 Microsoft Foundry 中部署并运行
- 检查 `HOSTED_AGENT_NAME` 与你的部署相符，并且某个发布版本处于 <strong>活动状态</strong>

### 向量存储错误
- 确保 `VECTOR_STORE_ID` 设置正确
- 确认向量存储中包含员工数据

### 身份验证错误
- 运行 `az login` 以刷新凭据
- 确认你有权访问 Microsoft Foundry 项目

## 资源

- [Microsoft Foundry 托管智能体](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agents)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [OpenAI ChatKit 自托管示例](https://github.com/openai/openai-chatkit-advanced-samples)
- [Azure Developer CLI](https://learn.microsoft.com/en-us/azure/developer/azure-developer-cli/overview)
- [AI 冒烟测试 GitHub Action](https://github.com/marketplace/actions/ai-smoke-test)
- [使用 GitHub Actions 对 Microsoft Foundry 智能体进行冒烟测试 (博客)](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/smoke-test-microsoft-foundry-agents-with-github-actions/4531912)
- [Foundry Agent Service 概述](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Foundry Agent Service 中的提示智能体](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [将 Microsoft Copilot harness 与提示智能体配合使用 (预览版)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Microsoft Copilot harness 公告与托管智能体弹性](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [由 Microsoft Copilot harness 驱动的 Copilot Studio 智能体](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [比较 Microsoft 365 Copilot 的声明式智能体与自定义引擎智能体](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Microsoft Agent Framework 与 Foundry Agent Service 的集成](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Microsoft Foundry 中的基于角色的访问控制](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

## 后续步骤

对于 <strong>专用测试智能体</strong>, 运行 `azd ai agent show --output json` 在已初始化的副本中
并在运行前确认名称 `azd ai agent delete --force`。这会删除 <strong>所有版本</strong>
并终止智能体的会话。移除任何测试对话、员工目录
向量存储 <strong>及其单独上传的源文件</strong> 仅当它们是为本练习创建时才删除。
移除你创建的任何映像。仅在确认专用实验室
资源组中不包含任何共享项目、模型或数据后，才将其删除。停止
本地服务器，并删除 `chatkit-server/chatkit_onboarding.db` 如果不再需要其文字记录。

你的智能体运行在由 Microsoft 管理的基础设施上。若要将其用于企业生产环境——
控制其数据的存储位置 (数据驻留、专用网络、自带 Azure
Cosmos DB / Storage / AI Search) 并管理其工具——请继续学习
**[第 5 课：生产环境中的托管智能体](../lesson-5-hosted-agents-production/README.md)**, 其中
会说明以下两者之间的关键区别： <strong>托管智能体</strong> 与 <strong>能力主机</strong>.

部署智能体后，你还可以 [使用例程按计划运行它](../lesson-10-routines/README.md)
(预览版) 并且 [在生产环境中监控它](../lesson-12-production-monitoring/README.md).
若要通过冒烟测试和评估来控制变更，并随后发布经过测试的版本，请参阅
[第 13 课：智能体的 CI//CD](../lesson-13-agent-cicd/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->