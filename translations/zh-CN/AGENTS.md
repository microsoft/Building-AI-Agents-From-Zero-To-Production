# AGENTS.md

面向 AI 编码代理的指南 (以及人类贡献者) 在此代码库中工作。如果你是
要在此处进行更改的自动化代理，请先阅读此文件并遵循其中的要求。

## 本代码库简介

**从零到生产环境构建 AI 智能体** 是 Microsoft 的一门学习课程，旨在教开发者
如何设计、构建、评估、部署和运维 AI 智能体，使用的平台是 **Microsoft Foundry** 并使用
**Microsoft Agent Framework (MAF)**. 内容按一系列课程组织，每节课都包含
`README.md` 以及可运行的 Python 示例。

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
```

根目录文档： `README.md` (从这里开始), `MIGRATION-GUIDE.md` (SDK 迁移详情), `CHANGELOG.md`.

## 黄金规则

1. **切勿提交机密.** 仅 `*.env.example` 文件会被跟踪；真实的 `.env` 文件会被
   Git 忽略。不要在示例或文档中硬编码终结点、密钥、令牌或连接字符串。
2. **不要修改 `translations/` 或 `translated_images/`.** 这些文件由
   翻译 GitHub Action 自动生成。切勿手动编辑；只在顶层课程
   文件中修改源内容。
3. **不要使用已弃用的模型.** 使用 **`gpt-5.1`** 用于聊天的模型/进行评估，并使用 **`gpt-5-codex`** 用于编码的模型。
   不要 <strong>引入</strong> 、 `gpt-4o`, `gpt-4.1`或任何已退役的模型，也不要使用 *GitHub Models*
   (（将于 2026 年 7 月 30 日退役）) ——所有模型都通过 Microsoft Foundry 提供。
4. **使用当前的 SDK 接口.** 示例使用 `agent-framework` (中固定的版本 `requirements.txt`)
   以及 `FoundryChatClient` 和 **Responses API**. 不要重新引入较旧的
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` 模式。
5. <strong>使用最新术语</strong>: *Microsoft Foundry* (而不是“Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*.

## 环境设置

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # samples authenticate with your developer identity
cp .env.example .env         # then fill in your Foundry project endpoint + model
```

要求： **Python 3.12+**, 以及 **Azure CLI**, 并可访问一个 **Microsoft Foundry** 项目
且其中已部署 GPT-5 系列模型。每节课的 README 都会列出各自的前置条件和环境变量
以及所需内容 (请参阅课程级别的 `.env.example` （如有）).

## 运行示例

大多数第 2 课示例会在本地启动 **DevUI** 并使用专用端口 (例如 8090–8096)；A2A
服务器在第 7 课中监听 9000 端口。请查看每个示例的文档字符串/和 README，了解准确的命令
和端口。由于示例会调用实时 Foundry 终结点，因此需要有效的 `.env` 以及 `az login`.

## 验证更改

本项目没有单元测试套件；验证方式包括静态检查和实时测试：

- **静态检查门槛 (提交前必须通过):** 对每个示例进行字节编译。
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  在 Windows PowerShell 中：
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Markdown 链接:** CI `static` 作业会运行 `markdown-link-check`
  (配置： `.github/workflows/markdown-link-check-config.json`)。确认所有新增的外部链接
  均可访问并返回 (HTTP 200).
- **冒烟测试:** `.github/workflows/smoke-test-hosted-agent.yml` 会运行 AI Smoke Test 操作
  以测试已部署的托管智能体 (`workflow_dispatch`、OIDC)。运行实时智能体需要 Azure 访问权限。

CI (`static` 作业) 会自动发现 `.py` 文件，因此无需编辑
工作流即可涵盖新增示例。不要提交无法通过 `py_compile`.

## 提交规范

- 提交内容应聚焦，提交信息应清晰且使用祈使语气。
- 由智能体协助完成的提交应包含共同作者标记：
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- 不要提交生成的缓存、虚拟环境或 `.env` 文件 (（这些文件均被 Git 忽略）。).

## 针对不同更改的修改位置

| 更改内容 | 位置 |
|--------|----------|
| 课程叙述内容 / 课程文本 | `lesson-*/README.md` (仅修改源文件——切勿修改 `translations/`) |
| 可运行代码 | `lesson-*/**.py`, `setup_vector_store.py` |
| 依赖项 | `requirements.txt` (保持版本固定) |
| 环境变量文档 | `.env.example`，课程级别的 `.env.example` |
| CI / 静态检查门槛 | `.github/workflows/` |
| 面向 AI 助手的课程技能 | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->