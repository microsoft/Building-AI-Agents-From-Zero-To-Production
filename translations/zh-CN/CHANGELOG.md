# 更新日志

所有重要变更 **《从零开始构建生产级 AI 智能体》** 均记录于此。

此格式基于 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本课程是持续更新的课程体系，而非带版本号的软件包，因此更新条目按
一组变更发布的日期归类，而不是按语义版本号归类。

## 2026 年 12 月 11 日

- 将公共 dev-container 基础映像更新为
  `mcr.microsoft.com/devcontainers/python:3-3.12-bookworm`，同时保留课程的
  Python 3.12 运行时，并明确固定映像主版本。
- 添加了 CI 覆盖，用于构建完整的 dev container、运行其设置命令、
  检查依赖项并以非 root `vscode` 用户身份运行根目录测试套件。
  新增离线契约测试，确保映像更新不会在未同步更新课程 CI 矩阵的情况下悄然更改 Python
  版本。

## 2026 年 12 月 10 日

- 新增 [第 8 课：在自己的 AKS 群集上托管智能体](./lesson-8-hosted-agents-on-aks/README.md)
  ，适用于 <strong>预览版</strong> 自带 AKS 选项。内容涵盖何时选择该选项、共享的运维
  模型和身份、预览版的限制 (（包括不能部署源代码，因此需要
  容器映像)）、网络与权限，以及部署、调用和监控
  演练。其中包含基于容器的示例智能体，使用 `azure.yaml` 并通过
  `agentHosting`；还包含一个离线 `aks_preflight.py` 工具，用于检查 AKS 群集是否符合
  文档中所述的要求。还提供了新的 `aks-hosted-agents` 技能和离线测试。
  示例智能体及其容器映像已在 AKS 之外针对实时 `gpt-5.1` 部署进行测试。
  群集预配、部署到 AKS 以及监控均遵循 Microsoft Learn 和官方
  示例；由于这些步骤需要启用预览版的订阅和
  收费的 Kata 节点，因此尚未进行端到端测试。
- 新增 [已保存提示智能体和 Microsoft Copilot harness 实验](./lesson-2-agent-development/saved-agents/README.md).
  学习者可以比较版本化的提示定义、每次对话均使用独立
  文件工作区的预览版 harness，以及现有的托管 Python 运行时。harness 示例启用了文件读取/和写入
  功能，但未启用 shell 命令、网页抓取或子智能体。
- 将可运行示例更新为兼容且固定版本的 SDK 组件。修正了 DevUI 注册、
  向量存储索引、评估输入、托管部署、ChatKit 对话回放、
  经过身份验证的 Toolbox 发现以及 A2A 请求/响应处理。
- 扩展了 [课程 CI](./README.md#validate-the-samples) 从字节码编译和已更改文档的
  链接检查，扩展到运行时契约测试、前端检查、启动第 4 课托管智能体和第 8 课 AKS 智能体的容器构建、
  azd 定义检查以及所有受维护的 Markdown 文件。
  拉取请求和每周运行无需 Azure 凭据。另有独立的手动冒烟测试，可
  针对现有的托管部署、默认提示部署或托管 harness 部署。GitHub Actions
  工作流均使用 actionlint 进行 lint，包括第 13 课的部署和评估模板。
  首次由 GitHub 托管的运行发现了本地运行未能发现的两个缺陷：lychee 0.24 重新打包了
  其归档文件，因此链接检查器改用 `lychee-action` 2.9.0；容器探针
  现在会对任何连接错误进行重试，因为在容器内的服务器开始监听之前，Linux 上的 Docker 会重置对已发布端口的连接。
  。
- 将 Dependabot 的覆盖范围从 GitHub Actions 扩展到七组固定版本的 Python 依赖项、ChatKit
  前端和容器基础映像。更新每周汇总到拉取请求中，并设置
  七天冷却期，以便课程验证工作流在合并前对其进行测试。
- 将已验证的工具链升级到 **azd 1.40.2** 和 **Foundry agents extension 1.3.1**
  (。拉取请求会测试这些固定版本。每周运行还会测试 `1.0.0-beta.22`)最新的 azd 和
  ，这是课程 `azd ext install microsoft.foundry`教授的安装路径
  ，因此上游新版本会先在此处显示，再提供给学习者。该
  `microsoft.foundry` 捆绑包不包含 Beta evaluations extension
  (`azure.ai.evaluations`；该扩展用于 `azd ai eval`) ，也不包含 Beta dataset extension
  (`azure.ai.dataset`；该扩展用于 `azd ai dataset`)；需要这些扩展的课程会显式安装它们。
  一次全新安装测试发现，第 9 课清理步骤中的数据集命令在固定该扩展之前无法通过
  文档检查。
- 新增离线仓库契约测试 (`tests/test_repository_contracts.py`)。使用故意损坏的清单运行 CI
  检查后发现， `azd ai agent doctor --local-only` 并
  不会验证代码部署入口点是否存在，因此测试会检查每个 azd 定义的项目文件夹、入口点、Dockerfile 和文档中列出的变量。若测试套件未
  接入 CI，测试也会失败；同时还会扫描源文件，查找已退役模型、旧版客户端以及真实标识符或密钥。
  每条规则都已通过注入违规项确认会触发失败，且不会打印匹配到的值。
  。
- 新增文档检查 `.github/scripts/check_azd_docs.py`，用于解析 `azd` 中的命令，检查
  Markdown 示例和 GitHub Actions `run:` 代码块是否符合已安装 CLI 的 `--help`要求，并在遇到未知子命令或标志时失败。
  CI 会使用固定版本的扩展运行该检查，
  `.github/azd-extensions.txt`并在每周运行中使用最新版本，因此标志重命名会在学习者遇到之前被发现。最后一次本地运行使用了仅包含
  固定扩展的全新 azd 配置，检查了 337 条命令，
  涉及 64 个不同的 (，未发现过时命令。此前的一次探测) 中有六个预设错误，六个都被报告出来。
  。
- 记录了模型生命周期并添加每周检查。Microsoft Learn 列出的 `gpt-5-codex` 退役时间为
  2027 年 3 月 17 日，而 `gpt-5.1` 的退役时间为 2027 年 7 月 13 日，因此根目录 README 和 `AGENTS.md` 现在都已注明这些信息，并
  说明如何迁移到更新的模型。 `.github/scripts/check_model_lifecycle.py` 会读取 Learn 的
  退役计划，查找源文件中提及的所有模型，并在退役前 180 天发出警告、提前 60 天
  失败。该检查按每周计划运行，而不在拉取请求时运行。课程中使用的模型
  本身未作更改，仍需在这些日期之前决定如何处理。
- 在实时 Microsoft Foundry 项目上运行了第 1 至第 7 课 (`gpt-5.1`) 并修复了发现的问题。
  第 7 课的客户端现在会先读取 A2A Agent Card，再调用服务器；服务器也不再重复
  最终答案。第 4 课托管智能体的首次实时冒烟测试回答了一个
  偏离主题的请求，因此收紧了其范围说明，现在完整的冒烟测试集均可通过。有一个
  需要个人 GitHub token 的第 2 课示例未运行，第 5 课的自带
  存储和能力主机步骤也未进行实时测试。
- 新增 [第 9 课：智能体优化器](./lesson-9-agent-optimizer/README.md) (预览版)，包含一个
  由评估驱动的优化和候选项审查循环。实时测试中的获胜方案提高了测量
  得分，但对小型数据集过拟合，因此课程要求使用前先进行留出评估。
- 新增 [第 10 课：例程](./lesson-10-routines/README.md) (预览版)，涵盖定时和
  事件触发的智能体运行、运行历史记录、生命周期管理和清理。单次运行和每五分钟运行一次的
  cron 例程已进行实时测试；事件触发路径仅有文档说明，尚未验证。
- 新增 [第 11 课：语音智能体](./lesson-11-voice-agents/README.md)，涵盖正式发布的托管语音
  路径，以及 realtime、电话集成和相关功能的预览版限制。文本输入和 WAV
  客户端已进行实时测试；全新的 `azd deploy` 以及麦克风输入尚未验证。
- 新增 [第 12 课：生产监控](./lesson-12-production-monitoring/README.md)，涵盖
  Application Insights 跟踪、KQL 和持续评估。最终的筛选运行、用量和
  错误查询已重新进行实时测试，并且服务器端智能体 span 只计数一次。
- 新增 [第 13 课：智能体 CI//CD](./lesson-13-agent-cicd/README.md)，包含 GitHub Actions 模板
  ，用于离线拉取请求检查、暂存环境冒烟测试、评估门控、晋级和回滚。
  这些命令已针对一次性项目重新运行；GitHub 托管的运行和
  `azd pipeline config` 均未执行。
- 新增 [第 14 课：记忆与技能](./lesson-14-memory-and-skills/README.md) (预览版)，涵盖
  跨对话记忆、用户隔离、记忆删除和版本化可复用技能。
  SDK 工作流已进行实时测试； `azd ai skill` CLI 操作尚未验证。

## 2026 年 12 月 2 日

### 新增
- <strong>智能体类型选择</strong> 内容：Foundry 提示智能体、语音提示智能体和托管智能体；
  直接调用 Responses API；Microsoft 365 Copilot 声明式智能体和自定义引擎智能体；以及
  作为运行时选项而非另一种智能体类型的 Microsoft Copilot harness。
- 在第 4 至第 7 课中补充了简短说明，解释 Developer Onboarding Agent 为何使用托管
  智能体、工具箱如何跨智能体类型使用，以及内置子智能体与联网的 A2A 对等方有何不同。
- 在第 5 课中增加了生产环境对比、运行时治理清单项目和场景分类练习，
  并在每节课中加入当前来源链接。

### 已根据
- 2026 年 12 月 2 日 **的 Microsoft 文档验证此次更新。Microsoft**. Copilot harness 在 Foundry 中仍处于
  预览版 **(，只能在创建时选择，不支持)**, 自带模型，也不建议用于生产环境。
  。
- 区分了 Copilot Studio 的升级 **(预览版)**, （可从
  标准智能体创建新的 harness 智能体）与 Foundry 仅限创建时选择的运行时选项。
- 修正了过时指南： **将 Azure AI User 更新为 Foundry User，**, 将免费/的持续跟踪更新为
  需显式配置且可能产生费用的遥测，将迁移进行中的示例更新为已
  完成迁移的示例，并将 Code Interpreter 相关说法修正为随附的纯模型编码示例。
- 将专用网络与基础的/标准存储选项区分开：自带虚拟网络
  两者均支持。保留了托管智能体与能力主机之间的区别。
- 将较早的 Toolbox SDK 摘录标记为历史资料或示例，并链接到当前管理
  指南，同时不更改代码示例或固定依赖项。澄清了迁移指南
  记录的是 7 月的 SDK 签名，而非当前依赖项版本。
- 将根目录 README 中有关未来托管选项的占位内容替换为智能体类型概览，并将
  GitHub Models 退役指南改为过去时。
- 修复了已移动的 ChatKit 和 A2A 资源链接，改为链接 Learn MCP 文档而非其
  程序化端点，并从第 4 课中删除了不存在的实施计划条目。

### 已弃用 / 已移除
- **Foundry 声明式工作流 (预览版) 已于 2026 年 12 月 1 日退役.** 请使用基于代码的
  编排，并在托管智能体中使用 Microsoft Agent Framework。这并不意味着 Agent
  Framework 工作流也已退役。请参阅 [服务迁移指南](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 参考资料，而非服务变更指南。

## 2026 年 7 月 13 日

### 新增
- <strong>面向公开分享的仓库卫生措施</strong> ——通过专门的 `.gitignore` 部分强化
  Python / 笔记本 / 密钥 / 操作系统部分 (和各类 env 文件，同时确保所有 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)内容仍被跟踪。新增了本 `*.env.example`
  日志、 `CHANGELOG.md`贡献者 `AGENTS.md` 智能体指南和课程技能/文件。
  。

### 已更改
- 为公开分享做好仓库准备：清除已发布文档中的个人信息和实时环境标识符，
  (包括帐户、项目、资源组和身份名称，) 并将内部
  现代化/差距分析报告移出仓库； (面向学习者的摘要则收录在本
  更新日志中。).

## [2026 Foundry modernisation]

全面更新技术内容、术语和课程体系，使课程与
**Microsoft Foundry 2026** 平台保持一致。代码级迁移详情请参阅 `MIGRATION-GUIDE.md` 。

### 新增
- **第 5 课——生产级托管智能体** (`lesson-5-hosted-agents-production/`)：托管智能体与
  能力主机、自带 Cosmos DB / 存储、 / AI Search、记忆和线程持久化，
  托管 MCP 审批工作流以及治理清单。
- **第 6 课——Microsoft Toolbox** (`lesson-6-toolbox/`)：只需定义一次工具并进行集中治理，
  另附可运行的调用示例， (`toolbox_agent.py`) 通过
  单一 MCP 端点访问工具箱。
- **第 7 课——多智能体与 A2A** (`lesson-7-multi-agent-a2a/`)：通过开放的
  智能体到智能体 (（A2A）) 协议公开智能体， (`a2a_server.py`) 并将远程智能体作为对等方调用
  (`a2a_client.py`)。已通过实时端到端验证。
- <strong>任务推荐智能体</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 远程 MCP 服务器作为工具，实现第 1 课场景 2。
- <strong>向量存储设置脚本</strong> (`setup_vector_store.py`)：创建并填充向量存储
  员工搜索智能体依赖此存储 (此前曾引用但缺失).
- **CI 冒烟测试 + 静态检查门禁** (`.github/workflows/smoke-test-hosted-agent.yml`)：一个 `static` 作业会运行
  `py_compile` 并在每个 PR 和/推送时运行 markdown-link-check；一个 `smoke` 作业会运行 AI Smoke Test
  操作，针对已部署的托管智能体执行 (OIDC， `workflow_dispatch`).
- <strong>先决条件和设置指南</strong> 已添加到每节课和根目录 README 中
  (Python 3.12+， `az login`，模型指南、成本和清理).
- <strong>新增旗舰文档</strong>: `MIGRATION-GUIDE.md`.

### 已更改
- <strong>品牌重塑</strong>: *Azure AI Foundry* → **Microsoft Foundry** 贯穿整个课程。
- **SDK 迁移** 迁移到当前的 Microsoft Agent Framework 接口——示例现在使用
  `agent-framework` `1.2.0` 以及 `FoundryChatClient` 和 **Responses API**, 取代了
  早期的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>依赖项固定版本</strong>: `requirements.txt` 现在固定了 `agent-framework`, `agent-framework-foundry`
  及相关软件包的版本，而不是安装未固定版本的预发布包，使示例具有可复现性。
- <strong>环境变量</strong> 已在 `deploy.py`, `agent.yaml`, `main.py` 和
  `.env.example` 文件中保持一致。
- README 中的架构图和智能体/场景目录已重写，以匹配已发布的代码。

### 已修复
- 修正了根目录 README 中指向第 4 课的失效链接 (`lesson-4-agentdeployment`).
- 编写了此前内容为空的第 3 课 README (评估 + 可观测性).
- 已替换弃用的 `asyncio.get_event_loop().run_until_complete` 模式，在
  学习推荐智能体中。

### 已弃用 / 已移除
- 移除了所有对已停用的 **GPT-4o / GPT-4.1** 模型的使用。聊天和评估示例现在使用
  **gpt-5.1**; 编码示例使用 **gpt-5-codex**.
- 文档说明了 **GitHub Models** 即将于 (2026 年 7 月 30 日)停止服务；课程通过 Microsoft Foundry 提供所有模型
  ，且不依赖 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->