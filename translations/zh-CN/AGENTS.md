# AGENTS.md

面向 AI 编码代理的指南 (以及人类贡献者) 在此仓库中工作的。如果你是一个
在此处进行更改的自动化代理，请先阅读此文件并遵循其中要求。

## 本仓库简介

**从零到生产环境构建 AI 代理** 是 Microsoft 的一门学习课程。它教开发者
如何设计、构建、评估、部署和运维基于 **Microsoft Foundry** 并使用
**Microsoft Agent Framework (MAF)**. 内容按一系列课程组织，每节课程都包含一个
`README.md` 以及可运行的 Python 示例。

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

根目录文档： `README.md` (从这里开始), `MIGRATION-GUIDE.md` (SDK 迁移详情), `CHANGELOG.md`.

## 基本原则

1. **绝不提交机密信息.** 仅 `*.env.example` 文件会被纳入版本控制；真正的 `.env` 文件会被
   git 忽略。不要在示例或文档中硬编码终结点、密钥、令牌或连接字符串。
2. **不要修改 `translations/` 或 `translated_images/`.** 这些文件会由
   翻译 GitHub Action 自动生成。切勿手动编辑；只在顶层课程
   文件中进行源文件更改。
3. **不使用已弃用的模型.** 使用 **`gpt-5.1`** 进行聊天/评估使用 **`gpt-5-codex`** 进行编码。
   不要 <strong>再</strong> 引入 `gpt-4o`, `gpt-4.1`，也不要引入任何已退役模型；此外不要使用 *GitHub Models*
   (已于 2026 年 7 月 30 日退役) ——所有模型均通过 Microsoft Foundry 提供服务。模型会按照
   [Learn 发布的计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   截至 2026 年 12 月 10 日， `gpt-5-codex` 将于 2027 年 3 月 17 日退役，而 `gpt-5.1` 将于 2027 年 7 月 13 日退役。每周
   `check_model_lifecycle.py` 运行会提前 180 天发出警告，并在提前 60 天时失败。出现这种情况时，请部署
   替代模型，同时更新默认值、 `.env.example` 文件 `azure.yaml` 和文档，并在合并前重新执行
   课程的实时检查。
4. **使用当前 SDK 接口.** 示例针对固定在 `requirements.txt`
   中的 Agent Framework 组件包，使用 `FoundryChatClient` 以及 **Responses API**. 不要重新引入较旧的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>保持术语与时俱进</strong>: *Microsoft Foundry* (而不是“Azure AI Foundry”), *Microsoft Agent
   Framework<em>, </em>托管代理<em>, </em>能力主机<em>, </em>Microsoft Toolbox*, *MCP / 托管 MCP*, *A2A*,
   *在自己的 AKS 集群上托管的代理 (自带 AKS，预览版)*.

## 设置

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

要求： **Python 3.12+**, 、 **Azure CLI**, 以及对某个 **Microsoft Foundry** 项目的访问权限
并且该项目已部署 GPT-5 系列模型。每节课程的 README 都列出了各自的先决条件和环境变量
以及所需内容 (请参阅课程级别的 `.env.example` （如有）).

## 运行示例

大多数第 2 课示例会在本地启动 **DevUI** 并使用专用端口 (例如 8090–8096)；第 7 课中的 A2A
服务器侦听 9000 端口。请查看每个示例的文档字符串/README，以了解准确的命令
和端口。由于示例会调用实时 Foundry 终结点，因此需要有效的 `.env` 以及 `az login`.

## 验证更改

使用 [README 中的验证命令](./README.md#validate-the-samples).
在各自的环境中运行每个 Python 合约测试套件 `requirements.txt`.

- **静态检查门禁 (必须在提交前通过):** 对每个示例进行字节码编译。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 链接:** CI 会使用 lychee 检查所有源 Markdown。离线检查本地锚点，
  并使用 `.github/lychee.toml`.
- **离线合约测试:** `tests/test_repository_contracts.py` 如果 azd
  `azure.yaml` 指向不存在的项目、入口点或 Dockerfile，读取 README 或
  `.env.example` 未记录的变量，或者 CI 矩阵中缺少测试套件，便会导致构建失败。它还会扫描源文件中的
  已退役模型、旧版客户端、GitHub Models 终结点以及实时标识符或机密信息。测试
  消息会指出文件和规则，但不会泄露匹配到的值。
- **azd 定义和文档中记录的命令:** 该 `manifests` CI 作业会安装所列出的 azd 扩展
  在 `.github/azd-extensions.txt`中，运行 `azd ai agent doctor --local-only` 并对每个 `azure.yaml` 它
  找到的项运行 `python .github/scripts/check_azd_docs.py`，用于检查 Markdown 示例和
  GitHub Actions `run:` 会拦截 `azd` 安装的 CLI 中不存在的命令、子命令和标志。拉取请求使用固定版本的 azd 和
  扩展；每周计划任务也会运行最新版本
  ，因此上游更改会在影响学习者之前先在此处显现。将 (`azd ext install
  microsoft.foundry`)放在代码块前一行，以豁免有意展示的已退役命令示例。
  `docs-check: skip` 在本地安装相同的扩展，然后从仓库根目录运行脚本。
  模型生命周期
- **在每周计划任务和手动运行时执行:** 不会在拉取请求中运行，因为它会读取 (Microsoft Learn
  查找源文件中使用的所有模型名称), `python .github/scripts/check_model_lifecycle.py` 并与 Learn 的退役计划进行比较。它会在模型退役前 180 天发出警告，并在退役前
  60 天或模型退役后使检查失败。课程禁止使用的模型会被忽略。
  冒烟测试
- **可以调用现有的托管:** `.github/workflows/smoke-test-hosted-agent.yml` 默认提示，或托管的测试框架部署
  位于 (`workflow_dispatch` 上，使用 OIDC `main`拉取请求检查不需要 Azure 凭据或部署。AKS 托管课程).
  （第 8 课）
  (仅通过离线方式覆盖：单元测试和) CI 会自动发现 `azd ai agent doctor --local-only`.

文件和 `.py` 定义，因此无需编辑 `azure.yaml` 工作流即可覆盖新示例。新的测试套件
在 (旁边的文件夹中 `tests/` 需要在 `requirements.txt`) 矩阵中添加一项；在添加之前，合约测试会失败。不要提交无法通过
`python-samples` 检查的代码。
`py_compile`.

## 提交规范

- 提交内容应聚焦，并使用清晰、祈使式的说明。
- 由代理辅助完成的提交应包含共同作者尾注：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 不要提交生成的缓存、虚拟环境或 `.env` 文件 (这些内容都已被 git 忽略).

## 特定更改应修改的位置

| 更改内容 | 位置 |
|--------|----------|
| 课程叙述内容 / 课程文本 | `lesson-*/README.md` (仅修改源文件，切勿修改 `translations/`) |
| 可运行代码 | `lesson-*/**.py`, `setup_vector_store.py` |
| 依赖项 | `requirements.txt` 文件 (保持版本固定)。Dependabot 每周会创建分组更新；只有课程验证工作流通过后才合并 |
| 环境变量文档 | `.env.example`以及课程级别的 `.env.example` |
| CI / 静态检查门禁 | `.github/workflows/` |
| 面向 AI 助手的课程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->