# 第 14 课：Foundry 代理的长期记忆和可复用技能 (预览版)

> **状态：预览版。Learn 页面于 2026 年 12 月 10 日核查.** 记忆存储、记忆搜索工具、Foundry
> 技能和 Microsoft Copilot harness 均为预览功能。名称、限制和区域可能会
> 发生变化。请参阅 [Microsoft Azure 预览版补充使用条款](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## 学习内容

- 记忆 <strong>存储</strong> 如何跨对话保留有关用户的信息，以及它与
  中的对话存储有何不同 [第 5 课](../lesson-5-hosted-agents-production/README.md).
- 如何按用户划分记忆范围，使用记忆搜索工具将记忆附加到代理，以及删除
  用户的记忆。
- 如何创建 <strong>技能</strong> (一个经过版本控制的 `SKILL.md` 包)、发布版本 2，并将固定版本
  附加到代理。
- 技能与第 6 课中进行治理的工具和 MCP 服务器有何不同 [第 6 课](../lesson-6-toolbox/README.md).

## 先决条件

| 要求 | 详情 |
|------|--------|
| Foundry 项目 | 位于支持记忆功能的区域中的 Microsoft Foundry 项目 (以及用于技能附加步骤的 Copilot harness)。请查看 [来源](#sources). |
| 角色 | 项目中的 Foundry User |
| 聊天模型 | 一个 `gpt-5.1` 部署 (`FOUNDRY_MODEL`) |
| 嵌入模型 | 同一项目中的嵌入部署 (`MEMORY_EMBEDDING_MODEL`)。Learn 示例使用 `text-embedding-3-small`。选择模型前，请查看模型退役计划。 |
| 工具 | Python 3.12+，已登录 Azure CLI (`az login`), `azd` 1.40.2 或更高版本，并安装 `azure.ai.skills` 1.0.1 扩展 |
| 包 | `pip install -r requirements.txt` (使用 `azure-ai-projects` 2.11.0) |
| 费用 | 嵌入部署、模型调用和记忆提取均会计费。请保持容量较小，并在结束时清理资源。 |

## 1. 概念

### 记忆与对话历史记录

| | 对话存储 (第 5 课) | 记忆存储 (本课，预览版) | 自行存储的历史记录 |
|---|---|---|---|
| 保存内容 | 单次对话的每一轮 | 提炼出的用户事实、摘要和已学习的指令 | 由你自行设计的内容 |
| 生命周期 | 单次对话 | 跨对话保存，并按 `scope` | 分类，直到你将其删除 |
| 提取 | 无 (重放) | 由聊天模型为你完成，然后嵌入以供搜索 | 由你编写 |
| 需要 | 对话 ID | 聊天模型、嵌入模型，以及按用户划分的范围 | 数据库和检索代码 |
| 删除 | 删除对话 | `delete_scope` 某个用户的记忆，或删除存储 | 你的代码 |

使用记忆保存代理 <em>学到的</em> 有关某个人的信息。使用 Foundry IQ 或 AI Search 管理精选的
公司知识，并使用文件搜索查找用户自己的文档。

### 技能、工具与 MCP 的区别

| | 工具或 MCP 服务器 ([第 6 课](../lesson-6-toolbox/README.md)) | 技能 (本课，预览版) |
|---|---|---|
| 是什么 | 可调用的端点，用来 <em>执行</em> 某项操作 | 包含一个 `SKILL.md` 文件夹，用于告知模型 <em>如何</em> 执行某项操作 |
| 版本控制 | 工具箱版本 | 不可变的技能版本，以及可移动的默认版本 |
| 运行代码 | 是，在服务器上运行 | 否，它是指令 (以及可选的参考文件) |

技能可以固定到使用 Microsoft Copilot harness 的提示代理上 (预览版)，也可以附加到
工具箱，或下载到代理项目中。

## 2. 记忆

### 创建嵌入部署

记忆存储需要一个嵌入部署。请在 Foundry 帐户中创建一个 (部署位于
帐户中，而非订阅中)。本课使用容量 1 即可。如果 `Standard` 没有提供
你的区域，请使用 `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### 设置环境

复制 `.env.example`后填入信息并导出。以下是单个会话的示例：

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### 创建存储和代理，然后运行演示

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` 会创建记忆存储 (`MemoryStoreDefaultDefinition` 并使用你的聊天模型和嵌入模型，
启用用户档案和聊天摘要) 以及一个提示代理，并配置 `MemorySearchPreviewTool`。该工具的
范围为 `{{$userId}}`，Foundry 会从你在每次调用中发送的 `x-memory-user-id` 标头中填入该值。

`demo` 会运行三段对话：

1. Alice 表示她是素食主义者，喜欢深度烘焙咖啡，并使用 Python 工作。
2. 脚本会等待 <strong>一次</strong> (默认 70 秒) ，因为提取是异步的，并且会进行防抖处理
   `update_delay`.
3. Alice 在一个全新的对话中询问该点什么。代理回忆起了她的情况。
4. Bob 在一个新对话中询问同样的问题。代理对他一无所知。

观测到的输出 (已缩短):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### 检查并删除用户的记忆

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

这五条内容包括个人资料事实、聊天摘要和两条 <em>程序性</em> 记忆 (学到的
指令)。程序性记忆默认启用，因此记忆内容可能不止你输入的事实。

### 隐私与安全

- 记忆存储包含个人数据。请告知用户存储了哪些内容，并提供删除方式
  (`delete_scope` 按用户删除；删除存储后无法恢复).
- 使用 `user_profile_details` 排除敏感数据，并使用 `default_ttl_seconds` (在创建时设置的)
  选项自动过期。
- 提示注入可能污染记忆。请使用 Content Safety 并进行对抗性测试。
- 限制：每个存储最多 100 个范围，每个范围最多 10,000 条记忆。不支持 VNet。

## 3. 技能

此文件夹中的两个技能版本分别为 `skills/dev-onboarding/v1` 和 `v2`。版本 2 增加了一个
强制安全培训步骤。每个文件夹都包含一个 `SKILL.md` 文件，其中有 `name` 和 `description` 前置
元数据 (两者都不加引号；名称只能包含小写字母、数字和连字符，最多 64 个字符).

### 使用 azd

命令组名称为 `azd ai skill` (单数形式)。前置元数据中的 `name` 必须与技能名称相同，
因此请使用文件夹副本，其中的 `name` 与要创建的技能名称相匹配。

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` 不会更改现有版本，而是会创建下一个版本。 `--set-default-version` 会将
默认版本切换回来以便回滚。

### 使用 SDK

`manage_skill.py` 使用 `project.beta.skills`。它会将文件夹压缩 (并将 `SKILL.md` 放在归档文件的
根目录)，然后检查名称并上传。

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

上传版本时也会将其设为默认版本，因此如需回滚，请运行 `default` 。

### 附加到代理并提问

附加操作需要一个支持 Microsoft Copilot harness 的区域和项目 (预览版)。固定一个
版本，这样即使默认版本更改，代理也不会随之更改：

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

回复遵循了技能中的清单，包括版本 2 的安全步骤。Harness 代理
只能通过各自的代理端点访问，并且每次调用都需要一个对话，相关操作由
`ask` 处理。

## 4. 清理

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

使用 agents API 删除技能代理 (`force`)，然后删除嵌入部署：

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## 故障排除

| 症状 | 修复方法 |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | 使用 `--sku-name GlobalStandard`. |
| Alice 的第二次会话没有回忆起信息 | 提取是异步的。等待时间应超过 `MEMORY_UPDATE_DELAY`，或调高 `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` 因身份验证错误而失败 | azd 使用自己的登录状态：运行 `azd auth login`。SDK 脚本使用 `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | 使用 `get_openai_client(agent_name=...)` 作为 `manage_skill.py ask` 也会这样做。 |
| `conversation parameter is required` | 先创建对话，然后传入其 ID。 |
| 技能上传被拒绝 | 不加引号的 `name` 和 `description`，名称与技能名称相同，文件数不超过 512。 |

## 验证内容

**实际验证 (2026 年 12 月 10 日，临时项目，美国北中部):** 创建嵌入部署、
记忆存储和代理；验证同一用户跨对话回忆信息，以及不同用户间的隔离；
`search_memories`, `delete_scope`，删除存储和代理；使用 SDK 创建技能、创建第二个版本、列出
版本、切换默认版本、附加到 Copilot harness 代理、创建一个 `ask`，并删除嵌入
部署。

**未进行实际验证:** 这些 `azd ai skill` 命令 (在测试
环境中 azd 身份验证失败，因此仅根据 CLI 帮助离线检查), `azd ai skill download`，以及
将技能附加到工具箱。

**离线:** `tests/test_memory_and_skills.py` 检查技能前置元数据和版本、README
命令及示例帮助程序，不访问网络。

## 来源

- [Foundry Agent Service 中的记忆](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [创建和使用记忆](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [技能](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [通过 Copilot harness 使用工具和技能](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [模型退役计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Agent Skills 格式](https://agentskills.io)

## 后续步骤

返回 [第 5 课](../lesson-5-hosted-agents-production/README.md) 了解对话存储，或前往
进入 [第 6 课](../lesson-6-toolbox/README.md) 了解工具治理以及如何将技能附加到工具箱。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->