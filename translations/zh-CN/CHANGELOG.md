# 更新日志

此处记录 **从零到生产构建 AI 智能体** 的所有重要变更。

格式基于 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
本课程是一套持续更新的课程体系，而不是按版本发布的软件包，因此条目
按一组变更的落地日期而非语义化版本号分组。

## 2026 年 7 月 13 日

### 新增
- <strong>面向公开分享的仓库整洁性改进</strong> — 加强了 `.gitignore` ，新增专门的
  Python / 笔记本 / 密钥 / 操作系统部分 (环境文件变体， `.pytest_cache/`, `.mypy_cache/`,
  `.ruff_cache/`, `.ipynb_checkpoints/`, `*.egg-info/`)，同时保留对每个 `*.env.example`
  的跟踪。新增了此 `CHANGELOG.md`、一份 `AGENTS.md` 贡献者/智能体指南，以及课程技能
  文件。

### 变更
- 为公开分享准备仓库：清除了个人及实际运行环境的标识信息
  (账户、项目、资源组和身份名称) ，将其从公开文档中移除，并将内部
  现代化/差距分析报告移出仓库 (其面向学习者的摘要收录在此
  更新日志中).

## [2026 Foundry modernisation]

全面更新技术、术语和课程内容，使课程与
**Microsoft Foundry 2026** 平台保持一致。有关代码级迁移详情，请参阅 `MIGRATION-GUIDE.md` 。

### 新增
- **第 5 课 – 生产环境托管智能体** (`lesson-5-hosted-agents-production/`)：托管智能体与
  Capability Hosts 的对比、自带 Cosmos DB / Storage / AI Search、记忆和线程持久化、
  托管 MCP 审批工作流以及治理清单。
- **第 6 课 – Microsoft Toolbox** (`lesson-6-toolbox/`)：一次定义工具并进行
  集中治理，另附可运行的调用示例 (`toolbox_agent.py`) ，通过
  单个 MCP 端点访问工具箱。
- **第 7 课 – 多智能体与 A2A** (`lesson-7-multi-agent-a2a/`)：通过开放的
  Agent-to-Agent (A2A) 协议 (`a2a_server.py`) 公开智能体，并将远程智能体作为对等方调用
  (`a2a_client.py`)。已在实际环境中完成端到端验证。
- <strong>任务推荐智能体</strong> (`lesson-2-agent-development/task-recommendation-agent.py`):
  使用 GitHub 远程 MCP 服务器作为工具，实现第 1 课场景 2。
- <strong>向量存储设置脚本</strong> (`setup_vector_store.py`)：创建并填充
  员工搜索智能体所依赖的向量存储 (此前引用过但未提供).
- **CI 冒烟测试和静态检查** (`.github/workflows/smoke-test-hosted-agent.yml`)：一个 `static` 任务运行
  `py_compile` 和 markdown-link-check，在每次 PR/推送时执行；另一个 `smoke` 任务运行 AI Smoke Test
  操作，针对已部署的托管智能体进行测试 (OIDC， `workflow_dispatch`).
- <strong>先决条件和设置指南</strong> 已添加到每一课及根目录 README 中
  (Python 3.12+， `az login`、模型指南、成本与清理).
- <strong>新增旗舰文档</strong>: `MIGRATION-GUIDE.md`.

### 变更
- <strong>品牌更名</strong>: *Azure AI Foundry* → **Microsoft Foundry** ，贯穿整个课程。
- **SDK 迁移** 至当前的 Microsoft Agent Framework 接口——示例现在使用
  `agent-framework` `1.2.0` ，配合 `FoundryChatClient` 和 **Responses API**, ，取代
  早期的 `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
- <strong>固定依赖版本</strong>: `requirements.txt` 现在固定 `agent-framework`, `agent-framework-foundry`
  及相关包的版本，不再安装未固定版本的预发布包，使示例可复现。
- <strong>环境变量</strong> 已在 `deploy.py`, `agent.yaml`, `main.py` 以及
  `.env.example` 文件中统一。
- 重写了 README 架构图和智能体/场景目录，使其与已交付的代码一致。

### 修复
- 修复了根目录 README 中指向第 4 课的失效链接 (`lesson-4-agentdeployment`).
- 编写了此前为空的第 3 课 README (评估和可观测性).
- 替换了已弃用的 `asyncio.get_event_loop().run_until_complete` 模式，位于
  学习推荐智能体中。

### 已弃用 / 已移除
- 移除了对已停用的 **GPT-4o / GPT-4.1** 模型的所有使用。聊天和评估示例现在使用
  **gpt-5.1**; 编码示例使用 **gpt-5-codex**.
- 已在文档中说明 **GitHub Models** 即将停用 (2026 年 7 月 30 日)；本课程通过
  Microsoft Foundry 提供所有模型，不依赖 GitHub Models。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->