# 课程 13：使用 CI/CD 发布代理/CD

在课程 4 和 5 中，你手动部署了 Developer Onboarding 代理，使用的是 `azd deploy`。这适用于首次发布。但第十次发布时就不行了：没人记得当前运行的是哪个版本，没人重新运行检查，而且提示词的错误更改会在任何人审阅之前到达用户手中。

本课程将为同一个代理构建一条流水线。每个拉取请求都会经过评估。每次合并都会构建、测试、部署到暂存环境并进行冒烟测试，只有经过人工批准后才会推广到生产环境。你将获得两个可直接复制的 GitHub Actions 工作流、一个可在笔记本电脑上重放的冒烟测试文件、一项小型评估，以及一份回滚操作手册。

> **状态:** 已于 2026 年 12 月 10 日核实。 `azd ai eval` 命令 (扩展 `azure.ai.evaluations` 1.0.0-beta.2) 和 `microsoft/ai-agent-evals` GitHub Action 均为 **Beta 版**, ，Learn CI/CD 托管代理指南的部分内容标记为 **(预览)**. 命令和输出可能会更改。Learn 页面列在 [来源](#sources).

> **已验证的内容:** 中的离线测试 `tests/test_agent_cicd.py` 和 `actionlint` 均会检查两个工作流模板。工作流运行的命令已针对临时 Microsoft Foundry 项目手动重放，使用的是 azd 1.40.2 和 `azure.ai.agents` 1.3.1. **未运行任何 GitHub 托管工作流， `azd pipeline config` 也未运行.** 完整列表见 [已验证的内容](#what-is-validated).

## 学习目标

完成本课程后，你将能够：

- 说明交付代理与交付普通应用有何不同。
- 设置 GitHub 到 Azure 的无密码登录 (OIDC)，并准确了解 `azd pipeline config` 会创建什么。
- 使用以下内容，根据评估通过率为拉取请求设置门禁： `azd ai eval`.
- 部署到暂存环境、进行冒烟测试，并在获得批准后推广到生产环境，而不会将流量发送到未经测试的版本。
- 通过将终结点指向已知良好的版本来回滚。
- 让流水线成本低廉、对来自复刻的拉取请求安全，并强化供应链攻击防护。

## 先决条件

| 你需要 | 原因 |
| --- | --- |
| 至少部署过一次的课程 4 托管代理 | 流水线会部署 `lesson-4-agentdeployment/hosted-agent`. |
| [课程 3](../lesson-3-agent-evals/README.md) (评估) | 门禁沿用基于评审模型评分的评估器理念。 |
| 一个你有权管理且配置了环境的 GitHub 存储库 | 环境用于保存审批设置和各阶段变量。GitHub Free 计划仅为公共存储库提供环境功能。 |
| Azure Developer CLI (`azd`) 1.40.2 或更高版本 | 模板固定使用 1.40.2。 |
| 该 `azure.ai.agents` 扩展 (1.3.1) | 使用以下命令安装： `azd extension install azure.ai.agents --version 1.3.1`. |
| 该 `azure.ai.evaluations` 扩展 (**Beta 版**, 1.0.0-beta.2) | 使用以下命令安装： `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`。该 `microsoft.foundry` 扩展包不包含它，因此请单独安装。 |
| Python 3.13 | 课程 4 代理的测试在 CI 中使用 3.13 运行。 |
| GitHub CLI (`gh`) | 用于设置变量并验证 Action 固定版本。 |
| `jq` 和 `yq` (可选) | 在你的计算机上重放工作流步骤。模板使用 GitHub 托管运行器上已有的副本。 |
| 有权创建 Microsoft Entra 应用注册并在 Foundry 项目上分配角色 | OIDC 需要为流水线配置一个标识。如果你没有相应权限，请联系管理员。 |

模板从 `MODEL_DEPLOYMENT` 变量读取模型部署名称，课程使用 `gpt-5.1` 进行聊天，并使用该模型作为评估评审器。模型会按已公布的计划退役，因此请在为将运行数月的流水线选择部署之前，查看 [模型退役计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) 。

## 代理交付与应用交付有何不同

代理流水线与其他流水线一样，都包含构建、测试、部署和发布阶段。不同之处在于每个阶段能够保证什么。

| 关注点 | 普通应用流水线 | 代理流水线 |
| --- | --- | --- |
| 通过测试意味着什么 | 相同输入，相同输出。你断言两者相等。 | 同一个提示词每次得到的措辞都不同。 <strong>冒烟测试用例</strong> 使用宽松且不区分大小写的子字符串断言，以证明代理正在运行且没有超出其职责范围。 <strong>评估</strong> 用于评估质量：评审模型会对数据集中的回答评分，门禁依据的是通过率，而不是“全部通过”。 |
| 没有代码提交时会发生什么变化 | 几乎没有：依赖项已锁定。 | 模型部署 (版本会退役，配额会变动)，工具终结点和向量存储内容也会变化。同一代码提交下周的表现可能不同，因此还应定期运行检查 ([课程 12](../lesson-12-production-monitoring/README.md)). |
| 部署与发布 | 部署即发布。 | `azd deploy` 会创建新的、不可变的代理 <strong>版本</strong>. 除非固定版本，否则代理的终结点会提供最新版本。发布是路由更改，因此应先固定生产环境的版本。 |
| 回滚 | 重新部署旧版本构建。 | 将终结点指向较旧的版本。版本会一直保留，直到你将其删除，而且版本号永远不会重复使用。 |
| 标识 | 一个部署标识。 | 流水线标识负责部署。每个代理自己的标识会在运行时调用模型和工具。只为每个标识授予其所需的角色。 |
| 环境 | 通常是一个应用搭配多个槽位。 | Learn 建议每个环境使用一个 Foundry 项目。 |
| 一次测试运行的成本 | CPU 分钟数。 | 还包括模型令牌。本课程重放时，一个包含五行的评估使用了约 1 万到 1.2 万个评审令牌，耗时约一分钟。 |

## 本课程内容

| 路径 | 内容 |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | 推送到 `main`：构建并测试、部署到暂存环境、进行冒烟测试，然后在获得批准后推广到生产环境。 |
| `workflows/evaluate-agent.yml` | 拉取请求门禁：所有人都运行离线检查，同一存储库中的拉取请求还会运行实时评估。 |
| `smoke-cases.json` | 五个可重放的冒烟测试用例，格式与课程冒烟测试工作流使用的格式一致。 |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | 评估定义及其包含五行的数据集。 |
| `evals/evidence.jq` | 根据允许列表构建证据构件，因此代理回答不会离开本次运行。 |
| `rollback.md` | 回滚操作手册。 |

这些工作流位于此文件夹中，而不在 `.github/workflows/`中，因此不会在课程存储库中运行。将它们复制到你自己的存储库即可使用 ([步骤 5](#step-5-copy-and-adapt-the-templates)).

## 流水线概览

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| 门禁 | 位置 | 以下情况会停止流水线 |
| --- | --- | --- |
| 单元测试 | `build-test`, `offline-checks` | 任何代理测试失败，或代理没有测试。 |
| `azd ai agent doctor --local-only` | `build-test` | 项目定义或打包文件有误。无需登录 Azure。 |
| 冒烟测试用例 | `deploy-staging`, `promote-production` | 已部署的版本没有响应，或偏离其职责范围。 |
| 评估通过率 | `live-eval` | 通过的行数少于 80%。 |
| 环境审批 | `evaluation`, `production` | 尚未获得必需审阅者的批准。 |
| 所提供版本检查 | `promote-production` | 终结点未提供刚刚推广的版本。 |

## 步骤 1：在你的计算机上运行检查

运行 `build-test` 作业中要运行的内容，这样流水线变红时就不会让你措手不及。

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

然后运行离线项目检查。它不需要登录：占位值会代替 Foundry 项目信息。

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

如果至少有一项检查通过且没有任何失败项，该命令会以 0 退出；任何检查失败时以 1 退出；所有检查均跳过时以 2 退出。 `azd env new` 会将新环境设为默认环境，因此完成后，请删除 `.azure/offline` 文件夹并运行 `azd env select <your-environment>` 以切换回你自己的环境。

## 步骤 2：重放冒烟测试用例

`smoke-cases.json` 其格式与课程冒烟测试工作流使用的文件相同。每个用例都会向代理的 Responses 终结点发送提示词并检查回复：

| 断言 | 含义 |
| --- | --- |
| `status` | HTTP 状态必须匹配。 |
| `contains_any` | 必须至少出现其中一个词。 |
| `contains_all` | 必须出现所有词。 |
| `contains_none` | 不得出现任何词。 |

匹配时忽略大小写，因此即使代理改写了回答措辞也能通过。 `save_response_id_as` 和 `use_previous_response_id` 将两个轮次串联起来，这正是 `threading-turn-2` 用于检查代理是否记得你说过的话的方式。

冒烟测试用例应少而精、成本低。它们用于证明代理正在运行且没有超出其职责范围。评估则用于判断质量。

流水线使用 `JFolberth/ai-smoketest` Action 运行这些用例。你可以在笔记本电脑上运行同一个运行器脚本，并固定到相同的提交。首先部署代理并读取它创建的版本：

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

该 `show` 输出包含 ID，因此只读取你需要的字段： `name`, `version` 和 `status`.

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

将 `--agent-version 1` 替换为报告的版本 `show` 。省略该标志即可测试终结点当前提供的版本。将 `FOUNDRY_PROJECT_ENDPOINT` 设为 `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`。完成后删除 `smoke-tests.py` 。这是下载的副本，不属于本课程。

## 步骤 3：让 GitHub 无需密钥即可登录 Azure

OpenID Connect (OIDC) 允许工作流将短期 GitHub 令牌换成 Azure 令牌。你无需存储密码。Azure 信任一个 <strong>联合凭据</strong> ，它声明：来自此存储库且主题符合此条件的令牌，可以作为此应用运行。 `azure/login` Action 会执行令牌交换。 `azd config set auth.useAzCliAuth true` 然后让 azd 重用该 Azure CLI 会话。

创建此标识有两种方式：

| | `azd pipeline config` | 手动 (门户或 `az`) |
| --- | --- | --- |
| 工作量 | 一条交互式命令。 | 更多步骤。 |
| 角色 | 默认授予 Contributor 和 User Access Administrator。 `--principal-role` 用于更改角色。 | 你需要授予 Learn 列出的角色： **Foundry User** 和 **Contributor** （作用范围为 Foundry 项目）。 |
| 联合凭据 | 仅限分支和拉取请求主题。 | 为你使用的每个主题各创建一个，包括环境。 |
| 变量 | 写入存储库变量。 | 由你编写。 |
| 适合 | 在沙盒订阅中学习。 | 共享订阅和生产订阅。 |

### 什么 `azd pipeline config` 会执行

`azd pipeline config` 需要交互操作。即使 azd 在 CI 中自行启用了无提示模式，也无法与 `--no-prompt`一起运行。由于它会更改你的租户，本课程 <strong>没有</strong> 运行它。以下说明来自命令帮助和 azd 1.40.2 源代码。

```bash
azd pipeline config
```

该命令会：

1. 创建或重复使用 (`--principal-id`, `--principal-name`)一个 Microsoft Entra 应用注册和服务主体。
2. 为其分配角色。默认会在订阅范围内授予 Contributor 和 User Access Administrator，这远远超出部署流水线所需。
3. 添加联合凭据，颁发者为 `https://token.actions.githubusercontent.com` ，受众为 `api://AzureADTokenExchange`。主题包括 `repo:<owner>/<repo>:pull_request`、你当前的分支，以及 `main`.
4. 设置存储库 <strong>变量</strong>, 而非机密： `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` 和 `AZURE_CLIENT_ID`。这些 ID 不是凭据。机密仅来自 `pipeline.secrets` 中的 `azure.yaml`.
5. 添加一个初始 `.github/workflows/azure-dev.yml` （如果你的存储库中还没有）。该工作流没有固定版本，并且在顶层包含 `id-token: write`，因此请改用本课程的模板。

它确实 <strong>不</strong> 会为 GitHub 环境创建联合凭据。如果你使用的是较旧版本的 azd，且 Bicep 或 Terraform 参数中包含引号、反斜杠或换行符，请升级到 azd 1.40.2 后重新运行，因为该版本更改了这些值的存储方式 (请参阅 [中的发行说明](#sources)).

不要使用 `--auth-type client-credentials` 来运行此流水线。它会创建一个长期有效的密钥，而这正是 OIDC 要避免的。

### 添加环境凭据

声明了 `environment:` 的作业会获得 OIDC subject `repo:<owner>/<repo>:environment:<name>`。模板中的三个环境各自都需要一个联合凭据：

| 作业 | 环境 | Subject |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

将其保存为 `credential-production.json`，然后为另外两个环境分别使用各自的名称和 subject 重复此步骤。本课程未执行此步骤：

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

然后授予该身份 Learn 为代码部署列出的角色： **Foundry 用户** 和 <strong>参与者</strong>, 在目标 Foundry 项目上的权限。请将角色分配范围限定为项目，而不是订阅。容器部署还需要额外的 Azure Container Registry 角色。生产环境应使用单独的 Foundry 项目，最好也使用单独的身份。

## 步骤 4：创建环境和变量

在 <strong>设置</strong> > <strong>环境</strong>:

| 环境 | 用途 | 保护措施 |
| --- | --- | --- |
| `evaluation` | 拉取请求的实时评估 | 必需的审阅者。同一仓库中的拉取请求可以修改工作流文件，因此此审批机制可防止未经审阅的代码访问 Azure。 |
| `staging` | 部署到预发布环境 | 部署分支： `main` 仅限。 |
| `production` | 提升到生产环境 | 必需的审阅者 (最多六位), <strong>禁止自我审阅</strong>, 部署分支： `main` 仅限。 |

作业的 `environment:` 决定它读取哪个环境的变量和机密；只有通过审批后，环境机密才会提供给作业。这就是模板从各环境读取 Foundry 值的原因。唯一的例外是 `AGENT_EVAL_ENABLED`： `live-eval` 作业的 `if:` 会在环境确定之前进行评估，因此该开关必须是 <strong>仓库</strong> 变量。

将这些变量添加到 <strong>每个</strong> 环境中，并为各自的环境填写相应的值。请使用 `gh variable set` 或设置页面：

| 名称 | 值 |
| --- | --- |
| `AZURE_CLIENT_ID` | 应用注册的应用程序 (客户端) ID。 |
| `AZURE_TENANT_ID` | 你的 Entra 租户 ID。 |
| `AZURE_SUBSCRIPTION_ID` | 包含 Foundry 项目的订阅。 |
| `AZURE_LOCATION` | 项目所在的区域，例如 `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | 项目的 Azure 资源 ID， `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | 该项目中的模型部署名称，例如 `gpt-5.1`. |
| `VECTOR_STORE_ID` | Lesson 4 代理要搜索的向量存储。 |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

然后启用实时评估。在设置此仓库变量之前，它处于关闭状态：

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### 使用机密还是变量？

| 值 | 存储为 | 原因 |
| --- | --- | --- |
| 客户端、租户和订阅 ID | 变量 (如果组织有此偏好，也可以使用环境机密) | 它们用于标识身份，并不是凭据：联合凭据的 subject 决定谁可以登录。模板会读取 `secrets.X || vars.X`，因此两种方式都可以。 |
| Foundry 终结点、项目 ID、模型名称 | 变量 | 配置信息。 |
| 密码、密钥、客户端机密 | 都不存储。 | OIDC 会移除这些凭据。如果你添加了凭据，请将其存储为环境机密，且绝不要打印出来。 |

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

推送之前，请修改以下内容：

| 位置 | 内容 |
| --- | --- |
| `env:` 每个文件顶部的 | `AGENT_DIR`, `SERVICE` (中的服务名称 `azure.yaml`), `SMOKE_CASES`，以及固定的版本。 |
| `paths:` 筛选器 | 筛选器无法读取 `env`，因此也要修改字面路径。 |
| `PASS_RATE`, `MAX_ROWS` | 中的门槛值和数据集大小上限 `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` 以及你自己的数据集。 |

模板中的每个操作都固定到了完整的提交 SHA，并在末尾注释中标明版本。请自行检查每个固定值。该命令会打印标签所指向的提交：

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

对于 `actions/checkout` 在 `v7.0.1` 它会打印 `3d3c42e5aac5ba805825da76410c181273ba90b1`，即模板中的值。

## 部署工作流的运行方式

`deploy-hosted-agent.yml` 会在推送到 `main` 且该推送更改了代理、冒烟测试用例或工作流时运行，也可以手动触发。顶层的 `permissions` 为空。每个作业只申请所需的权限，只有两个部署作业会获得 `id-token: write`.

### 构建和测试

`build-test` 无法访问 Azure。它会安装代理的依赖项、运行单元测试 (如果没有测试则失败，因为没有测试的流水线无法进行任何门禁检查)，验证 `smoke-cases.json` 使用 `jq`，然后使用占位值运行 `azd ai agent doctor --local-only` 。

### 部署到预发布环境

`deploy-staging` 会在 `staging` 环境中逐个运行 (`cancel-in-progress: false`，因此较新的运行会等待，而不会中途打断部署)。它会使用 OIDC 登录，然后：

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` 会在全新的运行器上运行，因此工作流会设置代理的 `azure.yaml` 所需的所有值：租户、项目终结点和 ID、模型部署以及向量存储。工作流会将 `show` 输出写入 `$RUNNER_TEMP` 下的文件中，并且只打印版本和状态。状态必须为 `active`。随后，冒烟测试用例会针对该确切版本运行。

部署之前，工作流会确保 `azure.yaml` 已列在代理的 `.agentignore`中。azd 会将软件包 `azure.yaml` 与代码一起打包，除非你将其排除；生产作业会修改运行器工作区中的 `azure.yaml` 。如果不排除该文件，路由更改就会改变软件包并创建新版本。

### 提升到生产环境

`promote-production` 会等待审阅者审批。审阅者可能在推送数小时后才批准，因此作业启动时会进行检查：如果 `main` 比此次运行所构建的提交更新，就会停止。请改为批准较新的运行。然后：

1. **查找当前由生产环境提供服务的版本.** 全新的运行器没有该代理的 azd 状态，因此作业会询问 Foundry REST API，获取终结点当前提供服务的版本。404 表示这是首次发布。
2. **将生产环境固定到该版本.** 除非版本选择器另有指定，否则终结点会跟随最新版本，而 `azd deploy` 会在 `azure.yaml`中应用选择器。因此，作业会在 `azure.yaml`中为当前版本写入 100% 流量规则，然后运行 `azd ai agent endpoint update "$SERVICE" --force --no-prompt` 并使用 `azd ai agent endpoint show "$SERVICE" -o json`检查结果。不会创建新版本。
3. **部署候选版本.** `azd deploy --no-prompt` 会创建新版本。生产环境仍由固定的版本提供服务。
4. <strong>对候选版本进行冒烟测试</strong> 使用固定版本的会话。固定会话会在计算运行期间始终使用候选版本。空闲超时后 (默认 15 分钟) 会恢复使用终结点的版本。
5. **提升.** 为候选版本写入 100% 流量规则，然后再次运行 `endpoint update` 。
6. **验证.** 不带会话的新请求必须由已提升的版本返回。响应会在 `agent_reference.version`.
7. <strong>客户端所见的方式下再次进行冒烟测试</strong>, 不指定版本。
8. **失败时回滚.** 如果提升后任何步骤失败，作业会再次固定到之前的版本。它绝不会删除候选版本。请参阅 [rollback.md](rollback.md).

有三个细节很重要，而且本课程的重放都验证了这几点：

- 选择器是字面值。azd 不会展开 `${VAR}` 内部的 `agentEndpoint`，因此作业会修改运行器工作区中的文件。此修改绝不会提交。
- 选择器只接受一条 100% 流量规则。两条规则分流的配置会被拒绝并返回 HTTP 400，因此模板会将所有流量路由到一个版本。
- 首次发布无法设置门禁。此时没有可固定的版本，而默认选择器会提供最新版本。审批和预发布冒烟测试仍然能够保护它。

## 步骤 6：通过评估为拉取请求设置门禁

`evaluate-agent.yml` 包含两个作业。

**`offline-checks`** 会针对每个拉取请求运行，包括来自分叉仓库的请求。它会运行代理的测试、验证冒烟测试用例、检查评估定义是否包含一个代理目标和至少一个评估器，并在数据集为空、存在缺少 `query`的行，或行数超过 `MAX_ROWS` 时失败。它不会消耗令牌。

**`live-eval`** 仅当以下条件全部满足时才会运行：仓库变量 `AGENT_EVAL_ENABLED` 为 `true`、拉取请求来自同一仓库、不是草稿，并且作者不是 Dependabot。来自分叉仓库和 Dependabot 的拉取请求不会获得机密或 OIDC 令牌，因此不会运行该作业。该作业会：

1. 将拉取请求中的代码部署为一个 <strong>临时代理</strong> ，命名为 `<agent>-pr<number>-<run id>`，方法是在运行器副本中的 `azure.yaml`里为服务设置一个新名称。每个拉取请求都会测试自己的代码，绝不会影响真实代理。
2. 对临时代理进行冒烟测试。五个低成本请求可在评估消耗评判令牌之前验证部署是否正常。
3. 使用本次运行独有的名称注册评估、启动评估并等待：

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. 构建一个 <strong>证据</strong> 工件，使用 `evals/evidence.jq`将汇总表写入作业，并在门禁失败时使检查失败。
5. 无论成功、失败还是取消，始终删除评估和临时代理：

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### 通过率的计算方式

`--fail-on "pass-rate=0.8"` 通过的行数除以总行数。失败、出错和跳过的行都会计入不通过，因此一行故障造成的影响与一个错误答案相同。

中的定义 `evals/azure.eval.yaml` 使用内置的 `builtin.relevance` 评估器，它会为每个答案打 1 到 5 分。当某行的得分达到评估器阈值时，该行即为通过；除非你设置了 `initializationParameters.threshold`。重放确认，按评估器设置的阈值会生效。评判模型来自 `MODEL_DEPLOYMENT`，因此此运行不需要其他部署。

重放中有两个细节耗费了时间：

- **将响应映射到 `{{sample.output_text}}`.** 默认映射会发送 `sample.output_items`，而代理调用托管 MCP 工具的行会因此报错。出错的行会影响通过率。
- **首次运行时使用评估名称，而不是评估 ID.** `azd ai eval run start` 需要 `--eval <name>` 和 `--path`。全新运行器的 `create` 总是会创建新的评估组，因此每次运行都使用独立名称并删除该评估组。

### 退出代码

Learn 表示，命令在质量未达标和运行故障时都会以 1 退出。在重放中，azd 1.40.2 与 `azure.ai.evaluations` 1.0.0-beta.2 配合时，质量未达标会以 **2** 退出，运行错误会以 **1** 退出。工作流会将任何非零退出代码视为失败，因此不依赖两者之间的区别。你自己的脚本也应如此处理。

### 证据包含的内容

原始导出文件包含代理的完整回答、报告链接和用户名，因此工作流不会上传它。 `evals/evidence.jq` 只复制允许列表中的内容：门禁设置、运行状态和计数、令牌用量，以及每一行的查询、代理版本、评估器、分数、阈值、标签和截断至 300 个字符的裁判理由。理由可能会引用回答中的几个词，因此应将此产物视为敏感信息。它会保留 14 天。原始文件会在清理步骤中删除。

### 自行运行门禁

在信任 CI 之前，先针对已部署的代理运行门禁。 `evals/azure.eval.yaml` 目标 `dev-onboarding`.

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

从 `<run-id>` 输出中获取 `run start` 。将门禁的退出代码传递给 `--arg gate_exit`. `export.json` 包含完整回答和报告链接，因此已加入 git 忽略列表。完成后将其删除。在 PowerShell 中，将 `"$FOUNDRY_PROJECT_ENDPOINT"` 替换为 `$env:FOUNDRY_PROJECT_ENDPOINT` 并使用 `cd lesson-13-agent-cicd\evals`.

### 替代方案 (Beta 版)

Learn 还介绍了 `microsoft/ai-agent-evals` GitHub Action (`v3-beta`)，它接收代理 ID 作为 `name:version`。它是 **Beta 版**, 它是一个会变动的标签，而且本教程没有运行它。如果你采用它，请像这里的其他操作一样，将其固定到经过审核的提交。

### 关于 Evals API 的说明

OpenAI Python SDK 会提示 OpenAI 平台的 Evals API 已弃用，并将于 2026 年 11 月 30 日关闭。本教程的评估运行仍于 2026 年 12 月 10 日成功完成，而当天查看的 Learn 页面 `azd ai eval` 和 GitHub Action 页面均未提及弃用。本教程使用 `azd ai eval`，这是 Learn 文档中介绍的流水线路径。在基于此构建之前，请重新查看 [来源](#sources) 并留意变更。

## 分支保护

在 `main` 中保护 <strong>设置</strong> > <strong>分支</strong> (或规则集):

- 要求合并前先提交拉取请求，并要求 Code Owners 批准。为 `CODEOWNERS` 添加一条 `.github/workflows/` 规则，这样工作流变更就需要由流水线负责人审核。
- 要求状态检查 <strong>离线检查</strong> 和 <strong>评估拉取请求中的代理</strong>.
- 要求分支在合并前保持最新。
- 禁止强制推送和删除。

标记为 <strong>已跳过</strong> 的必需作业会报告 `Success` ，且不会阻止合并。这就是来自分叉仓库的拉取请求、草稿拉取请求以及未设置 `AGENT_EVAL_ENABLED` 的情况能够绕过实时门禁的原因。对于来自分叉仓库的贡献，请先审核变更，然后将分支推送到你的仓库，使拉取请求来自同一仓库并运行门禁。请将缺少 `AGENT_EVAL_ENABLED` 视为门禁已关闭，而不是已通过。

## 成本控制

| 措施 | 模板中的用法 |
| --- | --- |
| 路径筛选器 | 仅当代理、评估、冒烟测试用例或工作流文件发生变更时，两个工作流才会运行。 |
| 并发控制 | 评估会取消同一拉取请求的较早运行。部署作业则会排队，因此部署绝不会半途被中断。 |
| 跳过规则 | 草稿拉取请求、分叉拉取请求和 Dependabot 拉取请求都不会启动实时作业。 |
| 开关 | 实时作业在 `AGENT_EVAL_ENABLED` 为 `true`. |
| 行数上限 | `MAX_ROWS` (25) 会在消耗任何令牌之前使离线作业失败。 |
| 小型数据集 | 一次包含五行的评估使用了约 1 万至 1.2 万个裁判令牌，耗时 50 至 75 秒。 |

裁判调用会计入部署的每分钟令牌数配额，因此，如果两个拉取请求同时评估，小型部署可能会返回 HTTP 429。如果发生这种情况，请为 CI 使用单独的部署。如果运行器在清理步骤之前退出，临时代理和评估就会遗留。请不时清理遗留项：代理的名称为 `<agent>-pr<number>-<run id>`，评估的名称为 `pr<number>-<run id>-<attempt>`。删除评估不会删除它读取的数据集：重放本教程的命令后，名为 `eval-data-<timestamp>` 且与 `evals/dataset.jsonl` 匹配的数据集仍留在项目中，因此也要清理这些数据集 (参见 [清理](#clean-up))。不要按计划重新运行拉取请求门禁。对生产环境进行持续评估属于 [第 12 课](../lesson-12-production-monitoring/README.md).

## 回滚

`rollback.md` 是操作手册。简而言之：回滚是路由变更，而不是重新部署。使用 `azd ai agent endpoint update`将端点固定到上一个正常版本，然后验证实际响应的版本。不要匆忙删除有问题的版本。Learn 明确指出，删除并不等于回滚。

## 强化流水线

| 实践 | 原因 |
| --- | --- |
| 将每个操作固定到完整的提交 SHA，并在末尾注释中注明版本 | 标签会变动。被入侵的标签会以你的权限在流水线中运行。 |
| 让 Dependabot 更新固定值 | 请参见下面的代码片段。它会同时更新 SHA 和注释。 |
| 启用仓库策略，要求操作使用完整长度的提交 SHA | 这样，平台会拒绝未固定的操作，而不是依赖审核来发现问题。 |
| `permissions: {}` 放在顶部，然后为每个作业单独设置 | 作业不会获得它未请求的任何权限。 `id-token: write` 仅在登录 Azure 的作业中出现。 |
| `persist-credentials: false` 在检出代码时使用 | 作业的令牌不会留在检出的仓库中。 |
| 绝不要将 `pull_request_target` 用于拉取请求中的代码 | 它会在使用机密的环境中运行。这些模板使用 `pull_request`. |
| 绝不要将 `${{ github.event.* }}` 文本放进 `run:` | 不可信的标题和分支名称可能会变成 shell 代码。请通过 `env:`. |
| 不要打印 `azd env get-values` 或原始的 `azd ai agent show` 输出 | 其中包含 ID 和端点。只打印你需要的两个字段。 |
| 不要将 ID 放进步骤 `env:` 块中，因为你无法隐藏这些内容 | GitHub 会在日志顶部打印步骤的 `env:` 值，因此模板会通过文件在 `$RUNNER_TEMP`. |
| 审核对 `.github/workflows/` 的更改，并由 Code Owners 负责 | 来自同一仓库的拉取请求可以编辑能够访问 Azure 的工作流。环境 `evaluation` 的审批是第二道控制措施。 |

Dependabot 只会读取位于 `.github/workflows/`下的工作流，因此请先复制模板。将其保存为 `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## 故障排除

| 症状 | 原因 | 修复方法 |
| --- | --- | --- |
| `azure/login` 失败，报错 `AADSTS70021`，找不到匹配的联合身份记录 | 作业的 OIDC subject 没有联合凭据。使用 `environment:` 的作业会使用环境 subject，而 `azd pipeline config` 不会创建这些凭据。 | 为 `repo:<owner>/<repo>:environment:<name>` ([第 3 步](#add-the-environment-credentials)). |
| `azure/login` 无法获取 ID 令牌 | 作业缺少 `id-token: write`. | 只为该作业添加此权限。 |
| `azd deploy` 或 `azd ai agent delete` 失败并出现授权错误 (通常为 HTTP 403) | 该身份在项目中没有 Foundry User 或 Contributor 角色。 | 在项目范围内分配这两个角色。 |
| `azd ai agent show` 在全新的 azd 环境中失败 | `show` 读取 `azd deploy` 写入 azd 环境的值，而全新的运行器尚无这些值。 | 在同一作业中，先运行 `show` 然后运行 `azd deploy` 。 `azd ai agent endpoint show` 在全新环境中正常运行。 |
| `azd ai agent doctor` (不使用 `--local-only`) 时失败，错误为 <strong>托管代理处于活动状态</strong> | 该项目尚未部署此代理。 | 运行 `azd deploy`。流水线只会在部署之前使用 `--local-only` 。 |
| “如果有更新的提交已提交，则停止” | 你批准了较旧的运行，或重新运行了它。 | 请批准最新一次运行。回滚是重新固定版本，而不是重新运行 ([rollback.md](rollback.md)). |
| 冒烟测试用例在 `contains_any` | 上失败 | 可能是真正的回归问题，也可能是措辞发生了变化。 ([第 2 步](#step-2-replay-the-smoke-cases))请查看作业日志中的回复，在你的笔记本电脑上运行相同用例，然后修复指令或放宽匹配词。 |
| 评估有 `errored` 行 | 默认的响应映射会在工具调用行上出错。 | 将 `response` 映射到 `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` 失败 | 首次运行需要评估名称和 `--path`. | 请像工作流中那样传入名称。 |
| 门禁步骤以 2 退出 | 质量未达标 (参见 [退出代码](#exit-codes)). | 查看作业摘要表，然后修复代理或阈值。 |
| `azd ai eval` 警告无法读取扩展状态 | `delete` 是在 azd 项目之外运行的。此警告无害。 | 忽略它。请确认评估已被删除。 |
| 评估遇到 HTTP 429 | 裁判部署的配额已用尽。 | 等待后重试、提高配额，或为 CI 使用单独的部署。 |
| “没有测试/test_*.py”错误 | 代理没有单元测试。 | 添加测试。没有测试的流水线无法对任何内容设置门禁。 |
| 遗留代理的名称为 `<agent>-pr<number>-<run id>` | 清理步骤未运行。 | 在 Foundry 门户中删除它们。 |

## 清理

如果你在实践中构建了真正的流水线，请删除创建的内容：

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

第一条命令会删除由 `dev-onboarding` 服务在 `azure.yaml` 中描述的代理及其所有版本。请在代理文件夹中运行：azd 会在 `azure.yaml`中查找服务名称，因此代理名称与服务名称不同时会被拒绝。添加 `--version <number>` 以删除单个版本。 `azd ai eval delete` 会删除评估及其运行记录，但不会删除它读取的数据集。名称为 `eval-data-<timestamp>` 且其行与 `evals/dataset.jsonl` 匹配的数据集仍会留在项目中，因此请列出并删除它们。数据集命令来自独立的 Beta `azure.ai.dataset` 扩展，而 [第 9 课](../lesson-9-agent-optimizer/README.md#clean-up) 介绍了如何安装它、相关命令，以及为什么要先检查数据集的行，再按前缀删除数据集。然后在 <strong>设置</strong> > <strong>环境</strong> 中删除环境，并移除 `AGENT_EVAL_ENABLED` 变量和复制的工作流。删除应用注册会移除其联合凭据。

## 验证内容

于 2026 年 12 月 10 日使用 azd 1.40.2、 `azure.ai.agents` 1.3.1 和 `azure.ai.evaluations` 1.0.0-beta.2 (**Beta 版**).

<strong>运行实时测试</strong> 针对一个临时 Microsoft Foundry 项目，以开发人员身份手动运行工作流中的命令：

- 将第 4 课的 `azure.yaml` 采纳到临时文件夹中，并使用 `azd ai agent init --template`，然后 `azd deploy --no-prompt`.
- 这五个冒烟测试用例 (5 个中有 5 个通过)通过 [第 2 步](#step-2-replay-the-smoke-cases) 中的运行器脚本运行，也通过 [`rollback.md`](rollback.md)中的普通请求运行；分别在 bash 和 PowerShell 中测试。
- 将端点固定到某个版本、部署新版本、提升该版本、通过 `agent_reference.version`检查服务的版本、回滚，以及 `azd ai agent delete --version`.
- 评估 `.agentignore` 更改：使用第 4 课自带的 `.agentignore`, `azd package` 将 `azure.yaml` 包含在代码包中。排除 `azure.yaml` 后，更改版本选择器并再次运行 `azd deploy --no-prompt` 没有创建新版本。
- 评估门禁： `create`, `run start`, `run show --wait --fail-on`, `run output export`以及 `delete`包括证据筛选器、每个评估器的阈值和退出代码。
- 每个拉取请求创建临时代理的流程，包括清理。
- `azd ai agent doctor --local-only` (7 个通过，0 个失败，8 个跳过).

**离线检查:** `tests/test_agent_cicd.py` 会解析这两种工作流，并检查固定版本、权限、触发器、冒烟测试用例、评估文件、证据筛选器，以及此 README 中的命令和标志。 `actionlint` 使用 1.7.12 运行 ShellCheck，两个模板均未发现问题。

**未运行:**

- GitHub 托管的工作流运行，因此环境审批、从运行器进行 OIDC 登录、作业等待审批期间的并发行为以及制品上传均未经测试。
- `azd pipeline config` 和 `az ad app federated-credential create`。它们的说明来自帮助文本和 azd 源代码。
- 该 `microsoft/ai-agent-evals` 操作。
- Azure 角色的最小集合。重放使用了开发人员身份。
- 删除代理是否也会删除其 Entra 代理身份。
- 独立的暂存和生产项目。重放在两个阶段中使用了同一个项目。

## 来源

- [设置 CI/使用 Azure Developer CLI 为托管代理设置 CD](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (预览版)
- [设置 CI/为托管代理设置 CD](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [如何在 GitHub Action 中运行评估](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (预览版)
- [使用 azd CLI 运行代理评估](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (预览版)
- [Microsoft Foundry 评估扩展概述](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [使用 Azure Developer CLI 将托管代理提升到生产环境](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [管理托管代理](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Microsoft Foundry 中的代理开发生命周期](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Foundry Agent Service 中的托管代理](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [模型退役计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [使用 OpenID Connect 从 GitHub Actions 向 Azure 进行身份验证](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [探索 Azure Developer CLI 对 CI/CD 管道的支持/CD 管道](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [azd 1.40.2 发行说明](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [关于使用 OpenID Connect 加强安全性](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [管理部署环境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [安全使用参考](https://docs.github.com/en/actions/reference/security/secure-use)
- [使用 Dependabot 保持操作处于最新状态](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [使用条件控制作业执行](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) 和 [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## 后续步骤

- 发布后监控代理： [课程 12：生产监控](../lesson-12-production-monitoring/README.md).
- 在下次发布前，根据代理的跟踪记录进行改进： [课程 9：代理优化器](../lesson-9-agent-optimizer/README.md).
- 针对代理运行计划任务： [课程 10：例程](../lesson-10-routines/README.md).
- 为代理提供记忆和技能： [课程 14：记忆和技能](../lesson-14-memory-and-skills/README.md).
- 重新审视部署本身： [课程 4](../lesson-4-agentdeployment/README.md) 和 [课程 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->