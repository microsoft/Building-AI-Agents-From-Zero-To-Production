# 更新日志

所有关于 **从零到生产环境构建 AI 智能体** 的重大变更均记录于此。

格式基于 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本课程是持续更新的课程体系，而非采用版本号的软件包，因此各条目按
变更发布的日期分组，而不是按语义版本号分组。

## 2026年12月10日

- 新增 [第 8 课：在自己的 AKS 集群上托管智能体](./lesson-8-hosted-agents-on-aks/README.md)
  中的 <strong>预览版</strong> 自带 AKS 选项。内容涵盖何时选择该选项、共享的运行
  模型和身份，以及预览版的限制 (包括不支持部署源代码，因此需要使用
  容器映像)、网络和权限，以及部署、调用和监控的
  分步演练。课程包含一个基于容器的示例智能体，其中 `azure.yaml` 使用
  `agentHosting`，以及一个离线 `aks_preflight.py` 工具，用于检查 AKS 集群是否符合
  文档中列出的要求。课程还新增了一个 `aks-hosted-agents` 技能和离线测试。
  示例智能体及其容器映像已在 AKS 之外的实时 `gpt-5.1` 部署中运行。
  集群预配、部署到 AKS 以及监控均遵循 Microsoft Learn 和官方
  示例，但尚未进行端到端运行，因为这些步骤需要启用预览功能的订阅和
  可计费的 Kata 节点。
- 新增了一个 [已保存提示智能体和 Microsoft Copilot harness 实验](./lesson-2-agent-development/saved-agents/README.md).
  学员可以比较版本化的提示定义、预览版 harness（每个对话都有独立的
  文件工作区），以及现有的托管 Python 运行时。harness 示例支持文件读/写
  ，但不启用 shell 命令、网页抓取或子智能体。
- 将可运行示例更新为兼容且固定版本的 SDK 组件。修正了 DevUI 注册、
  向量存储索引、评估输入、托管部署、ChatKit 对话重放、
  经过身份验证的 Toolbox 发现，以及 A2A 请求/响应处理。
- 扩展了 [课程 CI](./README.md#validate-the-samples) 涵盖的范围，从字节码编译和变更文档
  链接扩展到运行时契约测试、前端检查、容器构建（会启动第 4 课托管智能体
  和第 8 课 AKS 智能体）、azd 定义检查，以及所有维护中的 Markdown 文档。
  拉取请求和每周运行均不需要 Azure 凭据。另有单独的手动冒烟测试，可
  针对现有的托管部署、默认提示部署或托管 harness 部署。GitHub Actions
  工作流均使用 actionlint 检查，包括第 13 课的部署和评估模板。
  首次在 GitHub 托管环境中运行时发现了两个本地运行无法发现的问题：lychee 0.24 重新打包了
  其归档文件，因此链接检查器更新为 `lychee-action` 2.9.0；容器探测
  现在会重试所有连接错误，因为 Linux 上的 Docker 会在容器内的服务器开始侦听之前，重置到已发布端口的连接。
  扩展了 Dependabot 的更新范围，从 GitHub Actions 扩大到七组固定版本的 Python 依赖项、ChatKit
- 前端和容器基础映像。更新每周汇总为拉取请求，并在
  经过七天冷却期后提交，以便课程验证工作流在合并前对其进行测试。
  将经过验证的工具链更新为
- azd 1.40.2 <strong>以及</strong> Foundry Agents 扩展 1.3.1 **版本。拉取请求会测试这些固定版本。每周运行还会测试**
  (之前版本。 `1.0.0-beta.22`)最新的 azd 和
  （这是课程 `azd ext install microsoft.foundry`教授的安装方式），因此上游有新版本发布时，会先在此处显示，再提供给学员。
  该
  `microsoft.foundry` 捆绑包不包含 Beta evaluations 扩展
  (`azure.ai.evaluations`，该扩展用于 `azd ai eval`) ；也不包含 Beta dataset 扩展
  (`azure.ai.dataset`，该扩展用于 `azd ai dataset`)；需要它们的课程会显式安装。
  一次全新安装运行发现，第 9 课清理步骤中的数据集命令在固定该扩展之前，未能通过
  文档检查。
- 新增了离线仓库契约测试 (`tests/test_repository_contracts.py`)。对有意破坏的清单运行 CI
  检查后发现， `azd ai agent doctor --local-only` 并
  不会验证代码部署入口是否存在，因此测试会检查每个 azd 定义中的项目
  文件夹、入口点、Dockerfile 和文档所述变量。如果某个测试套件未
  接入 CI，测试也会失败；此外还会扫描源代码，查找已退役模型、旧版客户端以及真实标识符或密钥。
  已确认每条规则在植入违规项时都会失败，且不会打印匹配到的值。
- 新增了文档检查 `.github/scripts/check_azd_docs.py`，用于解析 `azd` Markdown 示例和 GitHub Actions
  代码块中的命令，并根据已安装 CLI 的 `run:` 内容进行验证；若 `--help`遇到未知子命令或标志，则会失败。该检查在 CI 中针对
  中固定的扩展版本运行，并每周针对最新版本运行，因此重命名的标志会在
  `.github/azd-extensions.txt`学员遇到之前被发现。最后一次本地运行使用干净的 azd 配置，其中仅包含
  固定版本的扩展，共检查了 337 条命令
  ，涉及 64 个不同的 (命令，未发现过时命令。较早的一次探测中，) 文档里植入的六个错误均被报告。
  记录了模型生命周期，并新增每周防护检查。Microsoft Learn 列出了
- 将于 `gpt-5-codex` 2027年3月17日退役的模型，以及
  将于2027年7月13日退役的模型，因此根目录 README 和 `gpt-5.1` 现在都注明了这一点，并 `AGENTS.md` 说明了如何迁移到较新的模型。
  会读取 Learn 的 `.github/scripts/check_model_lifecycle.py` 退役计划，查找源文件中提及的所有模型，并在退役前 180 天发出警告，
  并在退役前 60 天失败。该检查按每周计划运行，而不是在拉取请求上运行。课程中的模型
  本身没有变更，在这些日期到来之前仍需作出决定。
  针对实时 Microsoft Foundry 项目运行了第 1 至第 7 课
- 并修复了发现的问题。 (`gpt-5.1`) 第 7 课的客户端现在会先读取 A2A Agent Card，再调用服务器；服务器不再
  重复最终答案。第 4 课托管智能体首次实时冒烟测试时回答了一个
  偏离主题的请求，因此收紧了其范围说明，现在完整冒烟测试集均已通过。另有一个
  需要个人 GitHub 令牌的第 2 课示例未运行；第 5 课的自带
  存储和能力主机步骤也未进行实时运行。
  新增
- 第 9 课：智能体优化器 [预览版](./lesson-9-agent-optimizer/README.md) (，包含)由评估驱动的优化和候选方案审查循环。实时测试中获胜的方案提高了测得的
  分数，但对小型数据集过拟合，因此课程要求在使用前进行留出评估。
  新增
- 第 10 课：例程 [预览版](./lesson-10-routines/README.md) (，包含按计划和)由事件触发的智能体运行、运行历史、生命周期管理和清理。一次性和五分钟
  cron 例程已在实时环境中测试；事件触发路径仍有文档说明，但尚未验证。
  新增
- 第 11 课：语音智能体 [，涵盖 GA 托管语音](./lesson-11-voice-agents/README.md)路径，以及实时语音、电话和相关功能的预览版限制。文本输入和 WAV
  客户端已在实时环境中测试；干净的
  以及麦克风输入尚未验证。 `azd deploy` 新增
- 第 12 课：生产环境监控 [，涵盖](./lesson-12-production-monitoring/README.md)Application Insights 跟踪、KQL 和持续评估。最后一次筛选运行、容量查询和
  错误查询已在实时环境中重新运行，并且只统计一次服务器端智能体跨度。
  新增
- 第 13 课：智能体 CI [CD/，包含 GitHub Actions 模板](./lesson-13-agent-cicd/README.md)，用于离线拉取请求检查、暂存环境冒烟测试、评估门禁、推广和回滚。
  这些命令已在一次性项目中重放；既未运行 GitHub 托管
  工作流，也未运行
  `azd pipeline config` 。
- 新增 [第 14 课：记忆与技能](./lesson-14-memory-and-skills/README.md) (预览版)，涵盖
  跨对话记忆、用户隔离、记忆删除和版本化可复用技能。
  SDK 工作流已在实时环境中测试； `azd ai skill` CLI 操作尚未验证。

## 2026年12月2日

### 新增
- <strong>智能体类型选择</strong> 在第 1 课中：Foundry 提示智能体、语音提示智能体和托管智能体；
  直接调用 Responses API；Microsoft 365 Copilot 声明式智能体和自定义引擎智能体；以及
  作为运行时选择的 Microsoft Copilot harness，而非另一种智能体类型。
- 在第 4 至第 7 课中增加简短衔接，说明 Developer Onboarding Agent 为何使用托管
  智能体、Toolbox 如何跨智能体类型使用，以及内置子智能体与联网 A2A 对等方的区别。
- 在第 5 课中增加生产环境对比、运行时治理清单项和场景分类练习，
  并在每节课中加入最新的源链接。

### 变更
- 根据 Microsoft 文档验证了更新内容，日期为 **2026年12月2日**. Microsoft
  Foundry 中的 Copilot harness 仍处于 **(预览版)**, ，只能在创建时选择，不支持
  自带模型，也不建议用于生产环境。
- 区分了 Copilot Studio 的升级 **(预览版)**, （从一个
  标准智能体创建新的 harness 智能体）与 Foundry 仅在创建时可选的运行时选择。
- 更正了旧版指南： **Azure AI User → Foundry User**, 免费/始终开启的跟踪 →
  需显式配置且可能产生费用的遥测；迁移进行中 → 已
  迁移的示例；以及 Code Interpreter 相关说法 → 已发布的仅使用模型的编码示例。
- 将专用网络与基础/标准存储选项区分开来：自带虚拟网络
  两者均支持。保留了托管智能体与能力主机之间的区别。
- 将早期 Toolbox SDK 摘录标注为历史内容或示例，并链接到当前管理
  指南，同时不更改代码示例或固定依赖项。明确说明迁移指南
  记录的是 7 月份的 SDK 签名，而非当前依赖版本。
- 将根目录 README 中未来的托管选项占位内容替换为智能体类型概览，并
  将 GitHub Models 退役指南改为过去时。
- 修复了迁移后的 ChatKit 和 A2A 资源链接，将 Learn MCP 文档链接替代其
  程序化端点，并从第 4 课中删除了不存在的实施计划条目。

### 已弃用 / 已移除
- **Foundry 声明式工作流 (预览版) 已于2026年12月1日退役.** 改用基于代码的
  编排，并在托管智能体中使用 Microsoft Agent Framework。这并不意味着 Agent
  Framework 工作流也已退役。请参阅 [服务迁移指南](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide).
  `MIGRATION-GUIDE.md` 仍是 2026 年 7 月的 SDK 参考资料，而非服务变更指南。

## 2026年7月13日

### 新增
- <strong>面向公开分享的仓库卫生</strong> ——通过专门的 `.gitignore` Python
  笔记本 / 密钥 / 操作系统部分 / 以及环境文件变体进行了加固 (，同时保留了所有 `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)跟踪内容。新增了本 `*.env.example`
  更新日志、一个 `CHANGELOG.md`贡献者 `AGENTS.md` 智能体指南，以及课程技能/文件。
  变更

### 为公开分享做好仓库准备：清除已发布文档中的个人信息和实时环境标识符
- （账户、项目、资源组和身份名称）
  (，并将内部) 现代化
  差距分析报告移出仓库/，其面向学员的摘要保留在本 (更新日志中
  。).

## [2026 Foundry modernisation]

全面更新技术内容、术语和课程体系，使课程与
**Microsoft Foundry 2026** 平台保持一致。代码级迁移详情请参阅 `MIGRATION-GUIDE.md` 。

### 新增
- **第 5 课——生产环境托管智能体** (`lesson-5-hosted-agents-production/`)：托管智能体与能力主机、自带 Cosmos DB
  存储 / AI Search、记忆和线程持久化， / 托管 MCP 审批工作流，以及治理清单。
  第 6 课——Microsoft Toolbox
- **：一次定义工具并集中管理** (`lesson-6-toolbox/`)，并提供可运行的使用示例
  ，通过一个 (`toolbox_agent.py`) 单一 MCP 端点连接 Toolbox。
  第 7 课——多智能体与 A2A
- **：通过开放的** (`lesson-7-multi-agent-a2a/`)智能体到智能体
  A2A (协议) 公开智能体 (`a2a_server.py`) ，并将远程智能体作为对等方使用
  (`a2a_client.py`)。已通过实时端到端验证。
- <strong>任务推荐智能体</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 远程 MCP 服务器作为工具，实现第 1 课场景 2。
- <strong>向量存储设置脚本</strong> (`setup_vector_store.py`)：创建并填充
  员工搜索智能体所依赖的向量存储 (（此前有引用但缺失）。).
- **CI 冒烟测试 + 静态门禁** (`.github/workflows/smoke-test-hosted-agent.yml`)：一个 `static` 作业运行
  `py_compile` 并在每个 PR 和/推送事件中；一个 `smoke` 作业运行 AI 冒烟测试
  操作，以测试已部署的托管智能体 (OIDC， `workflow_dispatch`).
- <strong>先决条件和设置指南</strong> 已添加到每节课程和根目录 README 中
  (Python 3.12+， `az login`，模型指南、成本和清理说明).
- <strong>新的旗舰文档</strong>: `MIGRATION-GUIDE.md`.

### 已更改
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** 已在整个课程中统一更名。
- **SDK 迁移** 已迁移到当前 Microsoft Agent Framework 接口 — 示例现在使用
  `agent-framework` `1.2.0` 以及 `FoundryChatClient` 和 **Responses API**, 取代
  之前的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定依赖项</strong>: `requirements.txt` 现在固定了 `agent-framework`, `agent-framework-foundry`
  及相关软件包的版本，不再安装未固定版本的预发布包，从而确保示例可复现。
- <strong>环境变量</strong> 已统一适用于 `deploy.py`, `agent.yaml`, `main.py` 和
  `.env.example` 文件。
- README 中的架构图和智能体/场景目录已重写，以匹配已发布的代码。

### 已修复
- 修正了根目录 README 中指向第 4 课的失效链接 (`lesson-4-agentdeployment`).
- 编写了此前内容为空的第 3 课 README (评估和可观测性).
- 替换了已弃用的 `asyncio.get_event_loop().run_until_complete` 模式，该模式用于
  学习推荐智能体。

### 已弃用 / 已移除
- 移除了所有对已退役的 **GPT-4o / GPT-4.1** 模型的使用。聊天和评估示例现在使用
  **gpt-5.1**; 编码示例使用 **gpt-5-codex**.
- 已说明 **GitHub Models** 将于 (2026 年 7 月 30 日)退役；本课程通过 Microsoft Foundry 提供所有模型服务
  ，且不依赖 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->