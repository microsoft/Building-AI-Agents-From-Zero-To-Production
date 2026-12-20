# 课程 11：使用 Foundry 语音代理为代理赋予声音

> **状态 (已于 2026 年 12 月 10 日对照 Microsoft Learn 核实).** Microsoft Foundry **语音代理已
> 正式发布 (GA)<strong>. 其中一些相关功能仍处于 </strong>预览**: GPT-Live 语音代理
> (`sub_protocol: live`)、 `microsoft-realtime-flash-1` 模型、SIP 绑定、电话营销活动、
> 通话后交付、内联子代理和 WebRTC。本课程仅使用 GA 路径，并标明所有
> 预览功能。 <em>预览</em> 表示没有服务级别协议、功能可能会变更，并且 Microsoft
> 不建议将其用于生产环境。

> **已验证内容.** 于 2026 年 12 月 10 日在临时 Foundry 项目上运行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2， `azure.ai.agents` 1.3.1)，创建托管
> 语音代理，以及 `voice_client.py` 使用 `--text` 进行 `--wav` (问候语、工具调用、转录文本和音频
> 返回). **未运行:** `azd deploy` 至完成 (请参阅最后一节)，麦克风客户端、
> 托管包装器路径和 Playground。离线测试在 CI 中运行，无需 Azure 帐户。

在 [课程 2](../lesson-2-agent-development/README.md) 中，你构建了文本代理。许多真实用户不
想打字：他们想免提交谈，并在不到一秒内听到回答。 <strong>语音代理</strong>
正是如此。本课程将通过一条 `azd` 命令创建代理、部署它，并从 Python 与它进行
对话 <strong>而无需麦克风</strong>.

## 你将学到什么

- 语音代理与之前构建的文本代理有何不同。
- 运行语音代理的两种方式： <strong>托管</strong> (由 Foundry 托管所有内容) 或使用 <strong>托管包装器</strong> (由你的代码
  生成回答).
- 实时模型、语音、轮次检测和转录设置的作用。
- 客户端如何通过 WebSocket 连接，以及你在对话中看到的事件顺序。
- 如何使用键入的文本或录制的音频文件进行测试，以及 (也可以) 使用麦克风。
- 延迟、成本、区域和安全基础知识。

## 先决条件

1. [课程 2](../lesson-2-agent-development/README.md) (你已了解什么是代理、指令和工具).
2. 位于提供语音代理的区域中的 Microsoft Foundry 项目 (请参阅
   [支持的区域](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   以及项目的 <strong>模型</strong> 页面).
3. 项目上的 **Foundry 用户** 角色 (可让你创建和调用代理).
4. 已登录的 Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 或更高版本** 以及
   `azure.ai.agents` 扩展 **1.0.0 或更高版本** (本课程使用 azd 1.40.2 和扩展 1.3.1 运行)，以及
   **Python 3.12 或更高版本**.
5. **成本说明.** 语音代理的费用按实时模型输入和输出 (音频令牌)、转录文本的语音
   识别，以及你添加的任何电话或虚拟形象功能计费。一次简短的测试对话
   只需几美分；保持会话打开则不会产生此费用。请参阅
   [基于语音的代理定价](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

在课程文件夹中设置 Python：

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. 语音代理还是文本代理？

一个 <strong>语音代理</strong> 是一个 Foundry 代理，其运行时是实时的 <strong>语音到语音</strong> 会话，而不是
请求和响应。音频通过一个保持打开的连接双向传输。Foundry 通过
以下服务运行该 **Voice Live**, 会话；该服务负责语音识别、 <strong>轮次交接</strong> (也就是判断
你何时停止说话)、模型和语音合成。

| | 文本代理 (课程 2) | 语音代理 |
|---|---|---|
| 输入和输出 | 文本，一次请求和一次响应 | 双向流式音频 (也支持文本) |
| 连接 | HTTPS (Responses API) | 每次对话使用一个 WebSocket |
| 由谁决定轮次何时结束 | 你 (你发送一条消息) | 服务 (轮次检测) |
| 用户能否打断？ | 不能 | 可以 (插话) |
| 测试方式 `azd ai agent invoke` | 可以 | **不可以.** 它不是语音客户端。请使用 Playground 或 Voice Live 客户端，例如本课程中的 |
| 交互模式 | 可更改 | **创建时固定.** 如需切换，请创建另一个代理 |

存在两种 <strong>架构</strong> 。服务会根据你选择的模型选用其中一种：

| 架构 | 流程 | 适用情况 |
|---|---|---|
| <strong>原生语音到语音</strong> (实时模型) | 音频输入、模型、音频输出 | 你希望获得最自然、延迟最低的对话。本课程使用这种方式 |
| <strong>级联</strong> | 语音识别、文本模型、语音合成 | 你需要使用文本模型、全面控制转录或 Azure 语音，并且可以接受更高延迟 |

## 2. 托管还是托管包装器？

| 选项 | 运行逻辑的方式 | 状态 | 适用情况 |
|---|---|---|---|
| <strong>托管语音代理</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。无需代码，无需容器， <strong>也无需自行部署模型</strong> | GA | 指令加工具即可满足需求。 <strong>本课程</strong> |
| 使用自有模型的托管语音代理 (`modelType: self_deployed`) | Foundry，使用你创建的部署 | GA | 你必须使用自己的部署 (配额、合规要求或级联文本模型) |
| <strong>托管语音包装器</strong> (`conversationEngine: { type: hosted_agent }`) | 你托管的代理 ([课程 4](../lesson-4-agentdeployment/README.md)) 负责生成回答文本；语音包装器会添加语音功能 | 请查看 Learn 文章：其中部分内容标记为预览 | 你的逻辑需要自定义代码，例如使用框架或访问私有数据 |

这两种托管选项为你提供相同的客户端体验。托管包装器会在一个
`azure.yaml` (中添加两个服务：托管目标，以及通过 `conversationEngine`)指向该目标的语音包装器。本课程
不会部署它；请从
[Learn 分步指南](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 影响对话的设置

| 设置 | 作用 | 本课程中的设置 |
|---|---|---|
| <strong>模型</strong> (`model.id`) | 实时语音模型。使用 `modelType: managed`时， <strong>服务</strong> 会托管该模型 | `gpt-realtime-2.1` |
| <strong>语音</strong> (`voice`或 `audio.output.voice`) | 决定代理的声音。Azure 标准语音，例如 `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>轮次检测</strong> (`audio.input.turnDetection`) | 判断呼叫者何时说完。默认启用。类型包括 `server_vad` (基于静音的检测), `semantic_vad` 以及 Azure 语义类型 | 默认 |
| <strong>转录</strong> (`audio.input.transcription`) | 呼叫者所说内容的文本，用于日志和显示。模型 <em>名称</em> 例如 `azure-speech`，而非部署名称 | 默认 |
| <strong>问候语</strong> (`greeting`) | 会话开始时代理说的话 | 一个模板 |
| <strong>指令</strong> | 语音提示应简短：个性、环境 (“正在通话”)、语气、目标和防护措施 | 请参阅 `azure.yaml` |
| <strong>工具</strong> (`tools`) | 代理可以调用的函数。你的客户端会运行 `function` 工具并返回结果 | `get_onboarding_checklist` |
| <strong>音频格式</strong> | 默认使用 24 kHz、16 位单声道 PCM | 相同 |

打开 `azure.yaml` 此文件夹中的内容。以上所有设置都属于一个服务块，无需编写代码。
Learn 调用完整的高级字段列表
[配置语音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **选择模型时，请同时查看弃用计划.** 实时模型按已发布的
> 计划弃用。2026 年 12 月 10 日，Learn 列出的 `gpt-realtime` (2025-08-28) 弃用日期为 2027 年 3 月 2 日 (替代模型
> `gpt-realtime-2.1`), `gpt-realtime-mini` 将于 2027 年 6 月 15 日推出 (替代模型 `gpt-realtime-2.1-mini`) 以及
> `gpt-live-1` 将于 2027 年 9 月 10 日推出 (替代模型 `gpt-live-1.1`)。 `azd` 帮助文档仍将
> `gpt-realtime` 显示为默认值，因此本课程会显式设置 `gpt-realtime-2.1` 。构建之前，请查看
> [模型弃用计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 。课程中针对 `gpt-5.1` 文本代理的策略不适用于实时模型。它们
> 属于不同的模型系列，各自有独立的日期。

## 4. 创建并部署语音代理

`azd ai agent init --kind prompt-voice` 会为你创建清单。本仓库已包含
包含 Dev Buddy 指令、问候语和工具的结果，因此你可以跳过 `init` 并直接使用 `azure.yaml` 原样内容。
若要查看 `init` 生成的内容，请在空白临时文件夹中运行：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

此命令会写入 `kind: prompt-voice`, `modelType: managed`, `model.id` 和 `voice`。 `--voice`
标志仅适用于 <strong>新建</strong> 的语音代理：若要稍后更改语音，请编辑 `azure.yaml`。请注意， `init` 针对
现有项目运行也会将项目终结点写入 `azure.yaml`。请勿提交包含真实
终结点的该文件。

若要部署本课程的代理，请将 `azure.yaml` 复制到空文件夹中，然后运行 `azd ai agent init`
并选择你的项目，或者指定已有项目。以下步骤假定你位于一个
其 `azure.yaml` 定义了 `dev-onboarding-voice` 服务和 azd 环境的文件夹中：

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` 仅在项目尚不存在时才需要；如果要重复使用现有项目，
请跳过此步骤。在终结点输出中查找 `endpoints.voice` 以 `/endpoint/protocols/voice?api-version=v1`.
结尾的内容。这就是语音协议的 WebSocket 地址。

## 5. 在没有麦克风的情况下从 Python 连接

`voice_client.py` 使用 Foundry SDK 打开到代理的 Voice Live WebSocket
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 并使用你自己的登录凭据
(`DefaultAzureCredential`)。只需要项目终结点和代理名称：

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

客户端会打印问候语、提交你的问题、本地处理任何工具调用，并打印转录文本、
返回的音频量、首个音频的时间以及收到的事件类型。若要让它像使用麦克风那样听取录制的
问题，请传入 24 kHz、16 位、单声道 WAV 文件，并使用 `--wav question.wav`；客户端
会以实时速度流式传输音频，然后再发送一秒静音，以便轮次检测识别出你已经停止说话。

### 事件流程

你无需记住协议，但了解顺序有助于调试：

| 步骤 | 事件 (除非另有说明，否则为服务器到客户端) | 含义 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 会话以代理设置启动 |
| 2 | `response.created`，随后是 `response.output_audio.delta` 和 `response.output_audio_transcript.*` | 播放问候语 |
| 3 | `conversation.item.create` 和 `response.create` (客户端到服务器) | 你发送文本轮次。使用音频时，你发送 `input_audio_buffer.append` 替代内容 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 轮次检测识别到你开始和停止说话 (仅限音频) |
| 5 | `conversation.item.input_audio_transcription.completed` | 你所说内容的文本 |
| 6 | `response.function_call_arguments.done` | 代理需要调用你的工具。你使用一个 `function_call_output` 项目进行回复，并 `response.create` |
| 7 | `response.output_audio.delta` (多个), `response.output_audio_transcript.done` | 语音回答会分成小块，在到达时逐块播放 |
| 8 | `response.done` | 该轮次结束。 `status` 是 `completed`，或说明原因 |

所有内容都是同一个 WebSocket 上的 JSON 文本；音频以 base64 形式包含在其中 `delta`。在浏览器中，你会使用
相同的事件，因此 SDK 会将它们作为类型化对象公开。

## 6. 可选：使用麦克风

`voice_mic.py` 会将你的麦克风音频流式传输给代理并播放回答；当你说话时会打断播放 (你说话时，
排队等待的音频会被丢弃)。请使用耳机，以免代理听到自己的声音。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 此步骤 **是可选的，且本课程未对此进行验证** ：测试机器没有音频硬件。如果
> 运行异常，请在 Foundry 门户的 playground 中测试同一个代理 (**生成 > 代理 >** 你的代理 **> 在
> playground 中打开**) 以区分是客户端问题还是代理问题。

## 7. 延迟、成本、区域和安全性

- **延迟.** 自然对话需要在不到一秒的时间内收到首段音频。客户端会打印
  <em>首段音频时间</em>. 工具调用会增加延迟，因此请确保工具运行迅速，并对较慢的工具使用临时回复 (简短的
  “稍等片刻”) 。级联架构的每个阶段都会增加一次跳转。
- **成本.** 费用取决于音频令牌和语音服务，因此即使长时间静默的会话仍会产生
  费用。不再需要的会话应予以关闭。 `response.done` 事件可能包含估算费用，客户端会
  打印该费用。请将其视为估算值，而非账单。
- **区域和模型.** 可用性取决于项目区域、模型、语音和订阅。
  请查看门户中的 <strong>模型</strong> 页面，而不只是本课程。
- **安全性.** 切勿将密钥或令牌放入网页或移动应用中。Python 客户端使用
  你的 Microsoft Entra ID 身份进行登录。浏览器应用应从 **你自己的
  后端**, 获取短期凭据；该后端持有身份并具有 Foundry User 角色。不要记录完整的音频或转录文本：
  语音可以识别个人，因此 `.gitignore` 不包含 `*.wav`.
- **防护措施.** 在指令中说明代理不得索要密码或令牌，就像
  本课程的指令所做的那样，并像 [第 5 课](../lesson-5-hosted-agents-production/README.md).

## 8. 清理

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

添加 `--force` ，因为有活动会话或近期会话的代理不会被删除。删除本地
`reply.wav` 文件。如果 `azd` 为你创建了专用项目， `azd down` 会删除 **整个资源
组**: 切勿对共享项目运行此命令。

## 故障排除

| 症状 | 原因 | 解决方法 |
|---|---|---|
| `azd ai agent invoke` 提示无法启动语音对话 | 语音代理不是文本代理 | 请使用 `voice_client.py` 或 playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 缺少此变量 | 将其设置为项目终结点 (，并 `/api/projects/<project>`) |
| `Could not get an access token` | 尚未登录 | 运行 `az login` |
| `403` 或连接时出现权限错误 | 缺少角色 | 请申请项目中的 **Foundry User** 角色 |
| 部署时模型或语音被拒绝 | 你所在的区域不提供该选项 | 在门户的 <strong>模型</strong> 页面选择其他模型或语音，或选择其他区域 |
| `needs 24 kHz, 16-bit, mono PCM` | WAV 格式错误 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 代理结束时没有音频 | 已移除音频输出模态 | 将 `outputModalities` 保留为默认值或将其包含在内 `audio` |
| 没有你所说内容的转录文本 | 已禁用转录 | 将 `audio.input.transcription.model` 设置为 `azure-speech` |
| 代理不断回答自己的话 | 扬声器声音传入了麦克风 | 请佩戴耳机 |
| `Timed out waiting for the agent` | 工具速度慢或容量不足 | 提高 `--timeout`，并检查工具 |

## 验证内容

已使用以下版本进行实时检查： `azure-ai-projects` 2.11.0 和托管模型 `gpt-realtime-2.1` (无需模型
部署你自己的模型):

- **`azd ai agent init`** 使用 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  生成了此处使用的清单格式 (`modelType: managed`, `model.id`，顶层 `voice`)。它会将
  你实际的项目终结点写入生成的 `azure.yaml`，因此不要提交该文件。
- **`azd deploy`** 接受了清单并进入“正在部署语音代理”阶段，但在测试机器上，它
  连续三次失败，错误为 `AzureDeveloperCLICredential: exit status 1`：缓慢的 `az` 令牌请求超出了
  azd 的较短登录超时时间。我们改用 Python SDK 创建了相同版本的代理
  (`agents.create_version` ，使用了相同的模型、指令、问候语和工具)。如果你遇到此错误，
  请先通过 `az account get-access-token`预热，然后重试。本课程未确认 azd 能否成功完成部署。
- **`--text "What should I do on day two?"`**: 问候语以音频形式到达 (大约 9 秒后)，代理调用了
  `get_onboarding_checklist` ， `{"day": 2}`读回了三项内容，并流式传输了约 14 秒的音频
  ，同时附有转录文本。包含工具调用在内，首段音频时间为 0.78 秒。大约有 120 个事件，主要是
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 和 `response.output_item.added`。服务报告的费用约为
  本轮 0.013 美元 (（估算值）).
- **`--wav`** 使用 24 kHz 单声道文件实时流式传输时：代理作出了回答并调用了工具
  (首段音频在 1.5 秒后到达)，但客户端打印了 `Heard: (nothing)`，因此没有返回输入转录文本
  。请勿将你自己的语音转录文本视为已确认。
- 清理：已强制删除代理，之后列出代理时确认没有遗留项。

## 来源

- [快速入门：创建基于语音的提示代理](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [配置语音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry 中的代理 (语音代理、正式版和预览版功能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [部署托管语音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [基于语音的代理定价](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [支持的区域和限制](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [模型退役计划](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 后续步骤

- 返回 [第 2 课：构建代理](../lesson-2-agent-development/README.md).
- 接下来， [第 12 课：监控生产环境中的代理](../lesson-12-production-monitoring/README.md)。语音
  连接延迟等图表需要使用 Application Insights。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->