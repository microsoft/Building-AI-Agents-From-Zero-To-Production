# 第 13 课：使用 CI/CD 发布智能体/CD

在第 4 和第 5 课中，你曾手动部署开发者入职智能体，使用 `azd deploy`。这适用于首次发布，但不适用于第十次发布：没人记得当前运行的是哪个版本，没人会重新运行检查，而且糟糕的提示词更改会在任何人查看之前就触达用户。

本课将为同一个智能体配备流水线。每个拉取请求都会经过评估。每次合并都会构建、测试、部署到暂存环境、进行冒烟测试，并且只有在人员批准后才会推广到生产环境。你将获得两个可直接复制的 GitHub Actions 工作流、一个可在笔记本电脑上重放的冒烟测试文件、一项小型评估，以及一份回滚操作手册。

> **状态:** 于 2026 年 12 月 10 日核查。 `azd ai eval` 命令 (扩展 `azure.ai.evaluations` 1.0.0-beta.2) 和 `microsoft/ai-agent-evals` GitHub Action 均为 **Beta 版**, 以及 Learn CI/CD 托管智能体指南的部分内容标记为 **(预览)**. 命令和输出可能会有所变化。Learn 页面列于 [来源](#sources).

> **已验证的内容:** 中的离线测试 `tests/test_agent_cicd.py` 和 `actionlint` 会检查这两个工作流模板。工作流运行的命令已使用 azd 1.40.2 手动对临时 Microsoft Foundry 项目进行了重放，且 `azure.ai.agents` 1.3.1. **未运行 GitHub 托管的工作流， `azd pipeline config` 也未运行.** 完整列表见 [已验证的内容](#what-is-validated).

## 学习目标

完成本课后，你将能够：

- 解释交付智能体与交付普通应用有何不同。
- 设置 GitHub 到 Azure 的无密码登录 (OIDC)，并准确了解 `azd pipeline config` 会创建什么。
- 使用以下方式要求拉取请求达到评估通过率门槛： `azd ai eval`.
- 部署到暂存环境、进行冒烟测试，并在审批后推广到生产环境，而不将流量发送到未经测试的版本。
- 通过将终结点指向已知正常的版本来回滚。
- 让流水线成本低廉、对来自分叉仓库的拉取请求安全，并能抵御供应链攻击。

## 先决条件

| 你需要 | 原因 |
| --- | --- |
| 第 4 课的托管智能体，且至少部署过一次 | 流水线会部署 `lesson-4-agentdeployment/hosted-agent`. |
| [第 3 课](../lesson-3-agent-evals/README.md) (评估) | 门槛会复用基于评审器评分的评估思路。 |
| 一个你有管理权限的 GitHub 仓库，并配置了环境 | 环境用于存放审批和各阶段的变量。GitHub Free 计划仅对公开仓库提供环境。 |
| Azure Developer CLI (`azd`) 1.40.2 或更高版本 | 模板固定使用 1.40.2。 |
| 该 `azure.ai.agents` 扩展 (1.3.1) | 使用以下命令安装： `azd extension install azure.ai.agents --version 1.3.1`. |
| 该 `azure.ai.evaluations` 扩展 (**Beta 版**, 1.0.0-beta.2) | 使用以下命令安装： `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。该 `microsoft.foundry` 扩展包不包含它，因此请明确安装。 |
| Python 3.13 | 第 4 课智能体的测试在 CI 中使用 3.13 运行。 |
| GitHub CLI (`gh`) | 用于设置变量并验证操作固定版本。 |
| `jq` 和 `yq` (可选) | 在你的计算机上重放工作流步骤。模板使用 GitHub 托管运行器上已有的副本。 |
| 创建 Microsoft Entra 应用注册并在 Foundry 项目上分配角色的权限 | OIDC 需要为流水线配置身份。如果你无法执行此操作，请联系管理员。 |

模板从 `MODEL_DEPLOYMENT` 变量读取模型部署名称；本课程使用 `gpt-5.1` 进行聊天，并使用其作为评估评审器。模型会按照已发布的计划停用，因此在为将运行数月的流水线选择部署之前，请查看 [模型停用计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 智能体交付与应用交付有何不同

智能体流水线与其他流水线一样，都有构建、测试、部署和发布阶段。不同之处在于每个阶段所能保证的内容。

| 关注点 | 普通应用流水线 | 智能体流水线 |
| --- | --- | --- |
| 通过测试意味着什么 | 输入相同，输出相同。你断言两者相等。 | 相同提示词每次都会得到不同措辞的回复。 <strong>冒烟测试用例</strong> 断言不区分大小写的宽松子字符串，以证明智能体正常运行且未超出范围。 <strong>评估</strong> 用于评估质量：评审器模型在数据集上为回答评分，门槛是通过率，而不是“全部通过”。 |
| 没有提交代码时会发生什么变化 | 几乎没有：依赖项已锁定。 | 模型部署 (版本会停用，配额会变动)，工具终结点和向量存储内容也会变化。同一提交下周的表现可能不同，因此还应按计划运行检查 ([第 12 课](../lesson-12-production-monitoring/README.md)). |
| 部署与发布 | 部署就是发布。 | `azd deploy` 会创建一个新的不可变智能体 <strong>版本</strong>. 除非固定某个版本，否则智能体的终结点会提供最新版本。因此发布就是更改路由，所以要先固定生产环境的版本。 |
| 回滚 | 重新部署旧构建。 | 将终结点指向较早的版本。版本会一直保留，直到你将其删除，而且版本号绝不会重复使用。 |
| 身份 | 一个部署身份。 | 流水线身份负责部署。每个智能体自己的身份会在运行时调用模型和工具。只授予每个身份所需的角色。 |
| 环境 | 通常是一个应用配有多个槽位。 | Learn 建议每个环境使用一个 Foundry 项目。 |
| 测试运行成本 | CPU 分钟数。 | 还包括模型令牌。本课重放中的一个五行评估使用了约 1 万至 1.2 万个评审器令牌，耗时约一分钟。 |

## 本课内容

| 路径 | 内容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送到 `main`：构建和测试、部署到暂存环境、进行冒烟测试，然后在审批后推广到生产环境。 |
| `workflows/evaluate-agent.yml` | 拉取请求门槛：所有人都运行离线检查，同一仓库的拉取请求还会运行实时评估。 |
| `smoke-cases.json` | 五个可重放的冒烟测试用例，格式与课程冒烟测试工作流所用格式相同。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 评估定义及其五行数据集。 |
| `evals/evidence.jq` | 根据允许列表构建证据工件，因此智能体回答不会离开本次运行。 |
| `rollback.md` | 回滚操作手册。 |

工作流位于此文件夹中，而不是 `.github/workflows/`，因此它们不会在课程仓库中运行。将它们复制到你自己的仓库中即可使用 ([第 5 步](#step-5-copy-and-adapt-the-templates)).

## 流水线一览

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 门槛 | 位置 | 以下情况会导致流水线停止： |
| --- | --- | --- |
| 单元测试 | `build-test`, `offline-checks` | 任何智能体测试失败，或智能体没有测试。 |
| `azd ai agent doctor --local-only` | `build-test` | 项目定义或打包文件损坏。无需登录 Azure。 |
| 冒烟测试用例 | `deploy-staging`, `promote-production` | 已部署的版本没有响应，或超出其职责范围。 |
| 评估通过率 | `live-eval` | 通过的行数少于 80%。 |
| 环境审批 | `evaluation`, `production` | 所需的审核者尚未批准。 |
| 服务版本检查 | `promote-production` | 终结点未提供刚刚推广的版本。 |

## 步骤 1：在你的计算机上运行检查

运行与 `build-test` 作业相同的内容，这样流水线变红时就不会让你措手不及。

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

然后运行离线项目检查。它无需登录：占位值会代替 Foundry 项目信息。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

如果至少有一项检查通过且没有失败，命令以 0 退出；如果任何检查失败，则以 1 退出；如果所有检查都被跳过，则以 2 退出。 `azd env new` 会将新环境设为默认环境，因此完成后请删除 `.azure/offline` 文件夹并运行 `azd env select <your-environment>` 以恢复到你自己的环境。

## 步骤 2：重放冒烟测试用例

`smoke-cases.json` 其格式与课程冒烟测试工作流所用文件相同。每个用例都会向智能体的 Responses 终结点提交提示词并检查回复：

| 断言 | 含义 |
| --- | --- |
| `status` | HTTP 状态必须匹配。 |
| `contains_any` | 至少有一个词必须出现。 |
| `contains_all` | 每个词都必须出现。 |
| `contains_none` | 这些词都不能出现。 |

匹配时忽略大小写，因此即使智能体换一种说法回答，也能通过检查。 `save_response_id_as` 和 `use_previous_response_id` 会将两个轮次串联起来，这正是 `threading-turn-2` 用于检查智能体是否记得你所说内容的方式。

冒烟测试用例要少而精、成本低。它们能证明智能体正常运行且未超出范围。评估则用于评判质量。

流水线使用以下方式运行这些用例： `JFolberth/ai-smoketest` 操作。你也可以在笔记本电脑上使用固定到相同提交的同一运行器脚本。首先部署智能体，并读取它创建的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

该 `show` 输出包含 ID，因此只读取所需字段： `name`, `version` 和 `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

将 `--agent-version 1` 替换为 `show` 报告的版本。省略此标志即可测试终结点当前提供的版本。将 `FOUNDRY_PROJECT_ENDPOINT` 设为 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成后删除 `smoke-tests.py` 。这是下载的副本，不属于本课程内容。

## 步骤 3：让 GitHub 无需密钥即可登录 Azure

OpenID Connect (OIDC) 可让工作流用短期 GitHub 令牌换取 Azure 令牌。你无需存储密码。Azure 会信任一个 <strong>联合凭据</strong> ，其中声明：来自此仓库且具有此主题的令牌可以充当此应用。 `azure/login` 操作会执行令牌交换。 `azd config set auth.useAzCliAuth true` 然后让 azd 复用此 Azure CLI 会话。

你可以通过两种方式创建此身份：

| | `azd pipeline config` | 手动 (门户或 `az`) |
| --- | --- | --- |
| 所需工作量 | 一条交互式命令。 | 更多步骤。 |
| 角色 | 默认授予订阅上的 Contributor 和 User Access Administrator 角色。 `--principal-role` 可更改角色。 | 你需授予 Learn 列出的角色： **Foundry User** 和 **Contributor** （在 Foundry 项目上）。 |
| 联合凭据 | 仅限分支和拉取请求主题。 | 为你使用的每个主题各创建一个，包括环境主题。 |
| 变量 | 写入仓库变量。 | 由你自行写入。 |
| 适用于 | 在沙盒订阅中学习。 | 共享订阅和生产订阅。 |

### 命令 `azd pipeline config` 执行的操作

`azd pipeline config` 是交互式的。它无法在 `--no-prompt`模式下运行，即使 azd 在 CI 中自行启用了无提示模式也不行。由于它会更改你的租户，本课 <strong>没有</strong> 运行该命令。以下说明基于命令帮助内容和 azd 1.40.2 源代码。

```bash
azd pipeline config
```

该命令会：

1. 创建或复用 (`--principal-id`, `--principal-name`)Microsoft Entra 应用注册和服务主体。
2. 为其分配角色。默认会在你的订阅上授予 Contributor 和 User Access Administrator，权限远超部署流水线所需。
3. 添加具有以下颁发者的联合凭据： `https://token.actions.githubusercontent.com` 以及以下受众： `api://AzureADTokenExchange`。主题包括 `repo:<owner>/<repo>:pull_request`、当前分支以及 `main`.
4. 设置仓库 <strong>变量</strong>, 而非机密： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 和 `AZURE_CLIENT_ID`。这些 ID 不是凭据。只有 `pipeline.secrets` 中的内容才是机密。 `azure.yaml`.
5. 添加一个初始 `.github/workflows/azure-dev.yml` （如果你的仓库中没有此文件）。该文件未固定版本，并且在顶层包含 `id-token: write`，因此请改用本课的模板。

它确实 <strong>不会</strong> 为 GitHub 环境创建联邦凭据。如果你使用较旧版本的 azd，且 Bicep 或 Terraform 参数中包含引号、反斜杠或换行符，请升级到 azd 1.40.2 后重新运行，因为该版本更改了这些值的存储方式 (请参阅 [来源](#sources)).

不要使用 `--auth-type client-credentials` 用于此管道。它会创建一个长期有效的密钥，而这正是 OIDC 要避免的。

### 添加环境凭据

声明了 `environment:` 会获得 OIDC subject `repo:<owner>/<repo>:environment:<name>`。模板中的三个环境各自都需要一个联邦凭据：

| 作业 | 环境 | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

将此内容保存为 `credential-production.json`，然后为另外两个环境分别使用各自的名称和 subject 重复此操作。本教程未执行此步骤：

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

然后授予该身份 Learn 列出的代码部署角色， **Foundry User** 和 **Contributor**, 并将其分配到目标 Foundry 项目。将分配范围限定为项目，而不是订阅。容器部署需要额外的 Azure Container Registry 角色。生产环境应使用单独的 Foundry 项目，最好也使用单独的身份。

## 步骤 4：创建环境和变量

在 <strong>设置</strong> > <strong>环境</strong>:

| 环境 | 用途 | 保护措施 |
| --- | --- | --- |
| `evaluation` | 拉取请求的实时评估 | 必需的审阅者。同一存储库中的拉取请求可以修改工作流文件，因此此审批机制能防止未经审阅的代码访问 Azure。 |
| `staging` | 部署到预发布环境 | 部署分支： `main` 仅限此项。 |
| `production` | 晋级到生产环境 | 必需的审阅者 (最多六名), <strong>禁止自我审阅</strong>, 部署分支： `main` 仅限此项。 |

作业的 `environment:` 决定它读取哪个环境的变量和机密；只有通过审批后，环境机密才会提供给作业。这就是模板从各个环境读取 Foundry 值的原因。唯一的例外是 `AGENT_EVAL_ENABLED`： `live-eval` 作业的 `if:` 会在环境确定之前进行评估，因此该开关必须是一个 <strong>存储库</strong> 变量。

将这些变量添加到 <strong>每个</strong> 环境，并填入该环境各自的值。使用 `gh variable set` 或设置页面：

| 名称 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 应用注册的应用程序 (客户端) ID。 |
| `AZURE_TENANT_ID` | 你的 Entra 租户 ID。 |
| `AZURE_SUBSCRIPTION_ID` | 包含 Foundry 项目的订阅。 |
| `AZURE_LOCATION` | 项目所在的区域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 项目的 Azure 资源 ID， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 该项目中的模型部署名称，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理搜索的向量存储。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

然后启用实时评估。在设置此存储库变量之前，它处于关闭状态：

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 机密还是变量？

| 值 | 存储为 | 原因 |
| --- | --- | --- |
| 客户端、租户和订阅 ID | 变量 (如果组织更倾向于使用环境机密，也可以使用) | 它们用于标识该身份。它们不是凭据：联邦凭据的 subject 决定谁可以登录。模板会读取 `secrets.X || vars.X`，所以两者都可以。 |
| Foundry 终结点、项目 ID、模型名称 | 变量 | 配置。 |
| 密码、密钥、客户端机密 | 不存储在任何地方。 | OIDC 会将其移除。如果你添加了这类值，请将其存储为环境机密，且绝不要打印出来。 |

## 步骤 5：复制并调整模板

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

推送前请更改以下内容：

| 位置 | 内容 |
| --- | --- |
| `env:` 每个文件顶部的 | `AGENT_DIR`, `SERVICE` (在 `azure.yaml`), `SMOKE_CASES`中的服务名称，以及固定的版本。 |
| `paths:` 筛选器 | 筛选器无法读取 `env`，因此也要更改字面路径。 |
| `PASS_RATE`, `MAX_ROWS` | 中的门限和数据集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 以及你自己的数据集。 |

模板中的每个操作都固定到了完整的提交 SHA，并在末尾注释中标明版本。请自行检查每个固定值。该命令会打印标签指向的提交：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

对于 `actions/checkout` 在 `v7.0.1` 它会打印 `3d3c42e5aac5ba805825da76410c181273ba90b1`，即模板中的值。

## 部署工作流的工作方式

`deploy-hosted-agent.yml` 在推送到 `main` 且更改代理、冒烟测试用例或工作流时运行，也可以按需运行。其顶层 `permissions` 为空。每个作业只请求所需的权限，只有两个部署作业会获得 `id-token: write`.

### 构建和测试

`build-test` 无法访问 Azure。它会安装代理的依赖项，运行单元测试 (若没有测试则失败，因为没有测试的管道无法作为门禁)，验证 `smoke-cases.json` 使用 `jq`，然后使用占位值运行 `azd ai agent doctor --local-only` 。

### 部署到预发布环境

`deploy-staging` 在 `staging` 环境中运行，每次一个 (`cancel-in-progress: false`，因此较新的运行会等待，而不是把部署过程截断)。它会通过 OIDC 登录，然后：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 会在全新的运行器上运行，因此工作流会设置代理的所有 `azure.yaml` 所需值：租户、项目终结点和 ID、模型部署以及向量存储。工作流会将 `show` 输出写入 `$RUNNER_TEMP` 下的文件中，并且只打印版本和状态。状态必须为 `active`。然后，冒烟测试用例会针对该确切版本运行。

部署之前，工作流会确保 `azure.yaml` 已列在代理的 `.agentignore`中。azd 会将 `azure.yaml` 与代码一同打包，除非将其排除；生产作业会在运行器的工作区中修改 `azure.yaml` 。如果不排除它，更改路由就会改变程序包并创建新版本。

### 晋级到生产环境

`promote-production` 会等待审阅者。审阅者可能在推送数小时后才批准，因此作业启动时会进行保护性检查：如果 `main` 比本次运行构建的提交更新，就会停止。请改为批准较新的运行。然后：

1. **查找当前提供服务的生产版本.** 全新的运行器没有代理的 azd 状态，因此作业会查询 Foundry REST API，确定终结点提供的是哪个版本。404 表示这是首次发布。
2. **将生产环境固定到该版本.** 除非版本选择器另有指定，否则终结点会跟随最新版本，而 `azd deploy` 会在 `azure.yaml`中应用该选择器。因此，作业会在 `azure.yaml`中为当前版本写入一条 100% 规则，然后运行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 并使用 `azd ai agent endpoint show "$SERVICE" -o json`检查结果。不会创建新版本。
3. **部署候选版本.** `azd deploy --no-prompt` 会创建新版本。生产环境仍提供固定的版本。
4. <strong>对候选版本进行冒烟测试</strong> 通过固定版本的会话运行。计算运行期间，固定会话会保持使用候选版本。空闲超时后 (默认为 15 分钟) 它会恢复使用终结点的版本。
5. **晋级.** 为候选版本写入一条 100% 规则，然后再次运行 `endpoint update` 。
6. **验证.** 不带会话的新请求必须由已晋级的版本返回。响应会在 `agent_reference.version`.
7. **再次进行冒烟测试，模拟客户端的实际访问方式**, 不指定版本。
8. **失败时回滚.** 如果晋级后的任何步骤失败，作业会再次固定到之前的版本。它绝不会删除候选版本。请参阅 [rollback.md](rollback.md).

有三个重要细节，本教程的重放也都验证了这些细节：

- 选择器是字面值。azd 不会展开 `${VAR}` 中的内容 `agentEndpoint`，因此作业会在运行器的工作区中编辑该文件。此编辑不会提交。
- 选择器只接受一条 100% 的规则。两条规则的拆分会被拒绝并返回 HTTP 400，因此模板会将所有流量路由到一个版本。
- 首次发布无法设置门禁。没有可固定的版本，默认选择器会提供最新版本。审批和预发布环境中的冒烟测试仍然会对其提供保护。

## 步骤 6：通过评估为拉取请求设置门禁

`evaluate-agent.yml` 包含两个作业。

**`offline-checks`** 会针对每个拉取请求运行，包括来自分支的请求。它会运行代理测试、验证冒烟测试用例、检查评估定义是否包含一个代理目标和至少一个评估器，并在数据集为空、某行缺少 `query`，或行数超过 `MAX_ROWS` 时失败。它不会消耗令牌。

**`live-eval`** 仅在以下条件全部满足时运行：存储库变量 `AGENT_EVAL_ENABLED` 为 `true`，拉取请求来自同一存储库、不是草稿，且作者不是 Dependabot。来自分支和 Dependabot 的拉取请求不会获得机密或 OIDC 令牌，因此无法运行该作业。该作业会：

1. 将拉取请求中的代码部署为一个 <strong>临时代理</strong> ，命名为 `<agent>-pr<number>-<run id>`，方法是在运行器副本的 `azure.yaml`中为服务指定一个新名称。每个拉取请求都会测试自己的代码，不会触及实际代理。
2. 对临时代理执行冒烟测试。五个成本低廉的请求会在评估消耗评审器令牌之前，验证部署是否正常。
3. 使用本次运行独有的名称注册评估、启动评估并等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 构建一个 <strong>证据</strong> 项目，使用 `evals/evidence.jq`将摘要表写入作业，并在门禁未通过时使检查失败。
5. 无论成功、失败还是取消，都会删除评估和临时代理：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通过率的计算方式

`--fail-on "pass-rate=0.8"` 用通过的行数除以总行数。失败、出错和跳过的行都会计入本次运行，因此一行出错造成的影响与一条回答错误相同。

中定义的 `evals/azure.eval.yaml` 使用内置的 `builtin.relevance` 评估器，对每个答案按 1 到 5 分进行评分。当得分达到评估器的门限时，该行即为通过；除非你设置了 `initializationParameters.threshold`。重放确认了每个评估器的门限都会生效。评审模型来自 `MODEL_DEPLOYMENT`，因此运行不需要其他部署。

重放中有两个细节耗费了时间：

- **将响应映射到 `{{sample.output_text}}`.** 默认映射会发送 `sample.output_items`，而代理调用托管 MCP 工具的行会因此出错。出错的行会降低通过率。
- **首次运行时使用评估名称，而不是其 ID.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新运行器的 `create` 总会创建新的评估组，因此每次运行都使用独有名称并将其删除。

### 退出代码

Learn 表示，命令在质量不达标和操作失败时都会以 1 退出。在重放中，azd 1.40.2 搭配 `azure.ai.evaluations` 1.0.0-beta.2 时，质量不达标会以 **2** 退出，而操作错误会以 **1** 退出。工作流会将任何非零退出代码都视为失败，因此不依赖两者之间的差异。你自己的脚本也应如此处理。

### 证据包含的内容

原始导出包含代理的完整回答、报告链接和用户名，因此工作流绝不会上传它。 `evals/evidence.jq` 仅复制允许列表中的内容：门禁设置、运行状态和计数、令牌用量，以及每一行的查询、代理版本、评估器、分数、阈值、标签和截断至 300 个字符的裁判理由。理由可能引用回答中的几个词，因此应将该产物视为敏感信息。它会保留 14 天。原始文件会在清理步骤中删除。

### 自行运行门禁

在信任 CI 之前，先对已部署的代理运行门禁。 `evals/azure.eval.yaml` 目标 `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

从 `<run-id>` 输出中获取 `run start` 。将门禁的退出代码传给 `--arg gate_exit`. `export.json` 包含完整回答和报告链接，因此已加入 git 忽略列表。完成后将其删除。在 PowerShell 中，将 `"$FOUNDRY_PROJECT_ENDPOINT"` 替换为 `$env:FOUNDRY_PROJECT_ENDPOINT` 并使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (测试版)

Learn 还介绍了 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它接收代理 ID 作为 `name:version`。它处于 <strong>测试版</strong>, 状态且标签会变动，并且本课程没有运行它。如果采用它，和此处的其他 Action 一样，请将其固定到经过审核的提交。

### 关于 Evals API 的说明

OpenAI Python SDK 会提示，OpenAI 平台的 Evals API 已弃用，并将于 2026 年 11 月 30 日关闭。本课程的评估运行在 2026 年 12 月 10 日仍然成功，当天查看的 Learn 页面中，关于 `azd ai eval` 和 GitHub Action 的页面都没有提及弃用。本课程使用 `azd ai eval`，这是 Learn 为流水线记录的路径。在基于它构建之前，请于 [来源](#sources) 重新阅读 Learn 页面，并留意后续变化。

## 分支保护

在 `main` 中的 <strong>设置</strong> > <strong>分支</strong> (或规则集里保护):

- 要求合并前先创建拉取请求，并要求 Code Owners 批准。添加一个 `CODEOWNERS` 条目 `.github/workflows/` ，这样工作流变更就需要由负责流水线的人员审核。
- 要求状态检查 <strong>离线检查</strong> 和 <strong>评估拉取请求中的代理</strong>.
- 要求分支在合并前保持最新。
- 阻止强制推送和删除。

如果必需的作业被 <strong>跳过</strong> ，报告状态为 `Success` ，不会阻止合并。这就是 fork 拉取请求、草稿拉取请求以及未设置的 `AGENT_EVAL_ENABLED` 能够绕过实时门禁的原因。对于 fork 贡献，请先审核变更，然后将分支推送到你的仓库，使拉取请求来自同一仓库并运行门禁。将缺少 `AGENT_EVAL_ENABLED` 视为门禁已关闭，而不是已通过。

## 成本控制

| 手段 | 模板中的用法 |
| --- | --- |
| 路径筛选器 | 只有在代理、评估、冒烟测试用例或工作流文件发生变更时，两个工作流才会运行。 |
| 并发控制 | 评估会取消同一拉取请求的较早运行。部署作业则会排队，因此部署不会在进行到一半时被中断。 |
| 跳过规则 | 草稿拉取请求、fork 拉取请求和 Dependabot 拉取请求都不会启动实时作业。 |
| 开关 | 实时作业在以下条件满足前会保持关闭： `AGENT_EVAL_ENABLED` 为 `true`. |
| 行数上限 | `MAX_ROWS` (25) 会在消耗任何令牌之前使离线作业失败。 |
| 小型数据集 | 一次包含五行的评估使用了约 1 万到 1.2 万个裁判令牌，耗时 50 到 75 秒。 |

裁判调用会计入部署的每分钟令牌配额，因此两个拉取请求同时评估时，小型部署可能会返回 HTTP 429。如果发生这种情况，请为 CI 使用单独的部署。如果运行器在清理步骤前退出，临时代理和评估会残留。请不时清理遗留项：代理命名为 `<agent>-pr<number>-<run id>`，评估命名为 `pr<number>-<run id>-<attempt>`。删除评估不会删除它读取的数据集：重新执行本课程的命令后，项目中仍然存在名为 `eval-data-<timestamp>` 且与 `evals/dataset.jsonl` 匹配的数据集，因此也要清理它们 (参见 [清理](#clean-up))。不要按计划重新运行拉取请求门禁。对生产环境进行持续评估属于 [课程 12](../lesson-12-production-monitoring/README.md).

## 回滚

`rollback.md` 是操作手册。简而言之：回滚是更改路由，而不是重新部署。将端点固定到上一个正常版本 `azd ai agent endpoint update`，然后确认实际响应的是哪个版本。不要急着删除有问题的版本。Learn 明确指出，删除并不等于回滚。

## 强化流水线

| 实践 | 原因 |
| --- | --- |
| 将每个 Action 固定到完整提交 SHA，并在末尾注释中注明版本 | 标签会变动。遭入侵的标签会以你的权限在流水线中运行。 |
| 让 Dependabot 更新固定值 | 请参阅下面的代码片段。它会同时更新 SHA 和注释。 |
| 启用要求 Action 使用完整长度提交 SHA 的仓库策略 | 这样，平台会拒绝未固定的 Action，而不是依赖人工审核。 |
| `permissions: {}` 在顶部设置，然后在每个作业中设置 | 作业只能获得它明确申请的权限。 `id-token: write` 仅在登录 Azure 的作业中出现。 |
| `persist-credentials: false` 在检出时使用 | 作业的令牌不会留在检出的仓库中。 |
| 绝不要将 `pull_request_target` 与来自拉取请求的代码一起使用 | 它会使用机密运行。这些模板使用 `pull_request`. |
| 绝不要将 `${{ github.event.* }}` 文本放入 `run:` | 不受信任的标题和分支名称可能变成 shell 代码。请通过 `env:`. |
| 不要输出 `azd env get-values` 或原始 `azd ai agent show` 结果 | 其中包含 ID 和端点。只输出你需要的两个字段。 |
| 不要将 ID 放在无法隐藏的步骤 `env:` 区块中 | GitHub 会在日志顶部打印步骤的 `env:` 值，因此模板会通过文件传递运行 ID `$RUNNER_TEMP`. |
| 审核对 `.github/workflows/` 的更改，并由 Code Owners 负责 | 同一仓库中的拉取请求可以编辑获得 Azure 访问权限的工作流。 `evaluation` 环境审批是第二道控制措施。 |

Dependabot 只会读取 `.github/workflows/`下的工作流，因此请先复制模板。将此内容保存为 `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## 故障排查

| 症状 | 原因 | 修复方法 |
| --- | --- | --- |
| `azure/login` 失败，并显示 `AADSTS70021`，没有匹配的联合身份记录 | 作业的 OIDC 主体没有联合凭据。使用 `environment:` 的作业会使用环境主体，而 `azd pipeline config` 不会创建此类主体。 | 为 `repo:<owner>/<repo>:environment:<name>` ([步骤 3](#add-the-environment-credentials)). |
| `azure/login` 无法获取 ID 令牌 | 作业缺少 `id-token: write`. | 仅向该作业添加此权限。 |
| `azd deploy` 或 `azd ai agent delete` 失败，并出现授权错误 (通常为 HTTP 403) | 该身份在项目中缺少 Foundry User 或 Contributor 角色。 | 在项目范围内分配这两个角色。 |
| `azd ai agent show` 在全新的 azd 环境中失败 | `show` 会读取由 `azd deploy` 写入 azd 环境的值，而全新的运行器中尚无这些值。 | 在同一作业中，先运行 `show` ，然后运行 `azd deploy` 。 `azd ai agent endpoint show` 可在全新环境中正常运行。 |
| `azd ai agent doctor` (未使用 `--local-only`) 在 <strong>托管代理已启用</strong> | 代理尚未部署到该项目。 | 运行 `azd deploy`。流水线只会在部署前使用 `--local-only` 。 |
| “如果有更新的提交已加入，则停止” | 你批准或重新运行了较旧的运行。 | 批准最新的运行。回滚是重新固定版本，而不是重新运行 ([rollback.md](rollback.md)). |
| 冒烟测试用例失败，显示 `contains_any` | 可能是真正的回归问题，也可能是措辞发生了变化。 | 查看作业日志中的回复，在笔记本电脑上运行相同用例 ([步骤 2](#step-2-replay-the-smoke-cases))，然后修正指令或放宽匹配词。 |
| 评估包含 `errored` 行 | 默认响应映射无法处理工具调用行。 | 将 `response` 映射到 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 失败 | 首次运行需要评估名称和 `--path`. | 按工作流中的方式传入名称即可。 |
| 门禁步骤以 2 退出 | 质量未达标 (请参阅 [退出代码](#exit-codes)). | 查看作业摘要表，然后修正代理或阈值。 |
| `azd ai eval` 警告无法读取扩展状态 | `delete` 是在 azd 项目之外运行的。此警告无害。 | 忽略它。确认评估已删除。 |
| 评估遇到 HTTP 429 | 裁判部署的配额已用尽。 | 等待后重新运行、提高配额，或为 CI 使用单独的部署。 |
| “没有测试/test_*.py”错误 | 代理没有单元测试。 | 添加测试。没有测试的流水线什么也无法把关。 |
| 存在命名为 `<agent>-pr<number>-<run id>` | 的遗留代理 | 清理步骤未运行。 |

## 清理

如果你在练习中构建了实际的流水线，请删除创建的内容：

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

第一条命令会删除由 `dev-onboarding` 中的服务 `azure.yaml` 描述的代理及其所有版本。请在代理文件夹中运行：azd 会在 `azure.yaml`中查找服务名称，因此代理名称与服务名称不同会导致拒绝。添加 `--version <number>` 即可删除某个版本。 `azd ai eval delete` 会删除评估及其运行记录，但不会删除它读取的数据集。名为 `eval-data-<timestamp>` 且其行与 `evals/dataset.jsonl` 匹配的数据集仍会留在项目中，因此也要列出并删除它们。数据集命令来自单独的测试版 `azure.ai.dataset` 扩展，而 [课程 9](../lesson-9-agent-optimizer/README.md#clean-up) 介绍了如何安装它、相关命令，以及为什么按前缀删除前要检查数据集中的行。然后在 <strong>设置</strong> > <strong>环境</strong> 中删除环境，并删除 `AGENT_EVAL_ENABLED` 变量和复制的工作流。删除应用注册会移除其联合凭据。

## 验证内容

于 2026 年 12 月 10 日使用 azd 1.40.2、 `azure.ai.agents` 1.3.1 和 `azure.ai.evaluations` 1.0.0-beta.2 (<strong>测试版</strong>).

<strong>运行实时测试</strong> 针对一个临时 Microsoft Foundry 项目，通过开发者身份手动运行工作流中的命令：

- 将课程 4 的内容 `azure.yaml` 应用到临时文件夹，并使用 `azd ai agent init --template`，然后 `azd deploy --no-prompt`.
- 五个冒烟测试用例 (5 个中 5 个通过)，既通过 [步骤 2](#step-2-replay-the-smoke-cases) 中的运行器脚本运行，也作为普通请求在 [`rollback.md`](rollback.md)中以 bash 和 PowerShell 运行。
- 将端点固定到某个版本、部署新版本、提升该版本、通过 `agent_reference.version`检查服务版本、回滚并 `azd ai agent delete --version`.
- 评估门禁： `.agentignore` 变更：课程 4 自带的 `.agentignore`, `azd package` 会将 `azure.yaml` 放入代码包中。排除 `azure.yaml` 后，更改版本选择器并再次运行 `azd deploy --no-prompt` 不会创建新版本。
- 评估门禁： `create`, `run start`, `run show --wait --fail-on`, `run output export`和 `delete`，包括证据筛选器、每个评估器各自的阈值以及退出代码。
- 每个拉取请求使用临时代理并进行清理的流程。
- `azd ai agent doctor --local-only` (7 项通过，0 项失败，8 项跳过).

**离线检查通过:** `tests/test_agent_cicd.py` 解析了两个工作流，并检查了固定版本、权限、触发器、冒烟测试用例、评估文件、证据筛选器，以及此 README 中的命令和标志。 `actionlint` ShellCheck 1.7.12 未报告两个模板中的任何问题。

**未运行:**

- 未测试 GitHub 托管的工作流运行，因此环境审批、从运行器进行 OIDC 登录、作业等待审批时的并发行为，以及工件上传均未经过测试。
- `azd pipeline config` 和 `az ad app federated-credential create`。它们的说明来自帮助文本和 azd 源代码。
- 该 `microsoft/ai-agent-evals` 操作。
- Azure 角色的最低配置。回放使用了开发人员身份。
- 删除代理是否也会删除其 Entra 代理身份。
- 分开的预发布和生产项目。回放在两个阶段中使用了同一个项目。

## 来源

- [设置 CI/CD（适用于托管代理，使用 Azure Developer CLI）](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (预览版)
- [设置 CI/CD（适用于托管代理）](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Action 中运行评估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (预览版)
- [使用 azd CLI 运行代理评估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (预览版)
- [Microsoft Foundry 评估扩展概述](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 将托管代理发布到生产环境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理托管代理](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理开发生命周期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的托管代理](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型退役计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [通过 OpenID Connect 从 GitHub Actions 向 Azure 进行身份验证](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [探索 Azure Developer CLI 对 CI/CD 管道的支持](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 发行说明](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [关于使用 OpenID Connect 加强安全性](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署环境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用参考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 使你的操作保持最新](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用条件控制作业执行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 和 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 后续步骤

- 发布后监控代理： [第 12 课：生产环境监控](../lesson-12-production-monitoring/README.md).
- 在下次发布前，根据代理的跟踪记录改进代理： [第 9 课：Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- 针对代理运行计划任务： [第 10 课：例程](../lesson-10-routines/README.md).
- 为代理添加记忆和技能： [第 14 课：记忆和技能](../lesson-14-memory-and-skills/README.md).
- 重新审视部署本身： [第 4 课](../lesson-4-agentdeployment/README.md) 和 [第 5 课](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->