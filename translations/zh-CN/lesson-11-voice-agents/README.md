# 第 11 课：使用 Foundry 语音代理为你的代理赋予声音

> **状态 (已于 2026 年 12 月 10 日根据 Microsoft Learn 核对).** Microsoft Foundry **语音代理已
> 正式发布 (GA)<strong>. 围绕它们的一些功能仍处于 </strong>预览**: GPT-Live 语音代理
> (`sub_protocol: live`)，该 `microsoft-realtime-flash-1` 模型、SIP 绑定、电话活动、
> 通话后交付、内嵌子代理和 WebRTC。本课仅使用 GA 路径，并标明每个
> 预览功能。 <em>预览版</em> 意味着没有服务级别协议，功能可能会更改，且 Microsoft
> 不建议将其用于生产环境。

> **已验证内容.** 于 2026 年 12 月 10 日针对临时 Foundry 项目进行实时运行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2， `azure.ai.agents` 1.3.1)，创建托管
> 语音代理，以及 `voice_client.py` 使用 `--text` 和 `--wav` (问候语、工具调用、文字记录和音频
> 返回). **未运行:** `azd deploy` 至完成 (请参阅最后一节)、麦克风客户端、托管包装器路径和 playground。离线测试在 CI 中运行，无需 Azure 帐户。
> 在 playground 中。本课的离线测试在 CI 中运行，无需 Azure 帐户。

在 [第 2 课](../lesson-2-agent-development/README.md) 中，你构建了文本代理。许多真实用户并不
想要打字：他们想免提交谈，并在不到一秒内听到答复。一个 <strong>语音代理</strong>
正是这样做的。在本课中，你将通过一条 `azd` 命令创建一个语音代理并部署它，然后
通过 Python 与它进行对话 <strong>而无需麦克风</strong>.

## 你将学到什么

- 语音代理与之前构建的文本代理有何不同。
- 运行语音代理的两种方式： <strong>托管</strong> (所有内容都由 Foundry 托管) 或使用 <strong>托管包装器</strong> (你的代码
  生成答复).
- 实时模型、语音、轮次检测和转录设置的作用。
- 客户端如何通过 WebSocket 连接，以及对话中事件出现的顺序。
- 如何使用键入的文本或录制的音频文件进行测试，以及 (还可以选择) 使用麦克风。
- 延迟、成本、区域和安全基础知识。

## 先决条件

1. [第 2 课](../lesson-2-agent-development/README.md) (你已了解什么是代理、指令和工具).
2. 位于语音代理可用区域的 Microsoft Foundry 项目 (请参阅
   [支持的区域](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   以及项目中的 <strong>模型</strong> 页面).
3. 项目上的 **Foundry 用户** 角色 (它允许你创建和调用代理).
4. 已登录的 Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 或更高版本** 以及
   `azure.ai.agents` 扩展 **1.0.0 或更高版本** (本课使用 azd 1.40.2 和扩展 1.3.1 运行)，以及
   **Python 3.12 或更高版本**.
5. **成本说明.** 语音代理会按实时模型的输入和输出 (音频令牌)计费，还会对文字记录的语音
   识别以及你添加的任何电话或虚拟形象功能计费。简短的测试对话
   只需几美分；保持会话开启则不会产生这类费用。请参阅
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

一个 <strong>语音代理</strong> 是一个 Foundry 代理，其运行时是一个实时的 <strong>语音到语音</strong> 会话，而不是
请求和响应。音频通过一个保持打开的连接双向传输。Foundry 通过
以下服务运行该 **Voice Live**, 会话，该服务负责语音识别、 <strong>轮次交接</strong> (即确定
你何时停止说话)、模型和语音合成。

| | 文本代理 (第 2 课) | 语音代理 |
|---|---|---|
| 输入和输出 | 文本，一次请求和一次响应 | 双向流式音频 (也支持文本) |
| 连接 | HTTPS (Responses API) | 每个对话使用一个 WebSocket |
| 由谁决定一轮何时结束 | 你 (你发送一条消息) | 服务 (轮次检测) |
| 用户能否打断？ | 不能 | 可以 (插话) |
| 使用以下方式测试 `azd ai agent invoke` | 可以 | **不可以.** 它不是语音客户端。请使用 playground 或 Voice Live 客户端，例如本课的 |
| 交互模式 | 可更改 | **创建时固定.** 如需切换，请创建另一个代理 |

两种 <strong>架构</strong> 均可使用。服务会根据你选择的模型确定采用哪一种：

| 架构 | 流程 | 适用情况 |
|---|---|---|
| <strong>原生语音到语音</strong> (实时模型) | 音频输入、模型、音频输出 | 你希望获得最自然、延迟最低的对话。本课使用此架构 |
| <strong>级联式</strong> | 语音识别、文本模型、语音合成 | 你需要使用文本模型、完全控制转录或 Azure 语音，并能接受更高延迟 |

## 2. 托管模式还是托管包装器？

| 选项 | 谁来运行你的逻辑 | 状态 | 适用情况 |
|---|---|---|---|
| <strong>托管语音代理</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。无需代码，无需容器， <strong>也无需自行部署模型</strong> | GA | 指令加工具即可满足需求。 <strong>本课</strong> |
| 使用自有模型的托管语音代理 (`modelType: self_deployed`) | Foundry，使用你创建的部署 | GA | 你必须使用自己的部署 (配额、合规性或级联式文本模型) |
| <strong>托管语音包装器</strong> (`conversationEngine: { type: hosted_agent }`) | 你托管的代理 ([第 4 课](../lesson-4-agentdeployment/README.md)) 生成答复文本；语音包装器会添加语音功能 | 请查看 Learn 文章：其中部分内容标记为预览版 | 你的逻辑需要自定义代码，例如框架或对私有数据的访问 |

这两种托管选项为你提供相同的客户端体验。托管包装器会在一个
`azure.yaml` (托管目标以及指向该目标的语音包装器 `conversationEngine`)中添加两项服务。本课
不会部署它；请从
[Learn 操作指南](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 影响对话的设置

| 设置 | 作用 | 本课中的设置 |
|---|---|---|
| <strong>模型</strong> (`model.id`) | 实时语音模型。使用 `modelType: managed`时， <strong>服务</strong> 会托管该模型 | `gpt-realtime-2.1` |
| <strong>语音</strong> (`voice`或 `audio.output.voice`) | 代理的声音。Azure 标准语音，例如 `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>轮次检测</strong> (`audio.input.turnDetection`) | 呼叫者何时说完。默认开启。类型包括 `server_vad` (基于静音的检测), `semantic_vad` 以及 Azure 语义类型 | 默认值 |
| <strong>转录</strong> (`audio.input.transcription`) | 呼叫者所说内容的文本，用于日志和显示。模型 <em>名称</em> 例如 `azure-speech`，而不是部署 | 默认值 |
| <strong>问候语</strong> (`greeting`) | 会话开始时代理说的话 | 模板 |
| <strong>指令</strong> | 语音提示应简短：个性、环境 (“通话中”)、语气、目标和防护措施 | 请参阅 `azure.yaml` |
| <strong>工具</strong> (`tools`) | 代理可以调用的函数。你的客户端会运行 `function` 工具并返回结果 | `get_onboarding_checklist` |
| <strong>音频格式</strong> | 默认使用 24 kHz、16 位单声道 PCM | 相同 |

打开 `azure.yaml` 此文件夹中的内容。以上所有配置都属于一个服务块，无需编写代码。
Learn 列出了所有高级字段
[配置语音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **选择模型时，请查看其退役时间表.** 实时模型按已公布的
> 时间表退役。2026 年 12 月 10 日，Learn 列出的 `gpt-realtime` (2025-08-28) 退役日期为 2027 年 3 月 2 日 (替代模型
> `gpt-realtime-2.1`), `gpt-realtime-mini` 于 2027 年 6 月 15 日 (替代模型 `gpt-realtime-2.1-mini`) 以及
> `gpt-live-1` 于 2027 年 9 月 10 日 (替代模型 `gpt-live-1.1`)。不过， `azd` 帮助文档仍显示
> `gpt-realtime` 为默认模型，因此本课会显式设置 `gpt-realtime-2.1` 。在构建之前，请查看
> [模型退役时间表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 。课程中针对 `gpt-5.1` 文本代理的策略不适用于实时模型。它们
> 属于不同的模型系列，各自有独立的日期。

## 4. 创建并部署语音代理

`azd ai agent init --kind prompt-voice` 会为你创建清单。此存储库已包含
结果，其中包含 Dev Buddy 的指令、问候语和工具，因此你可以跳过 `init` 并直接使用 `azure.yaml` 现有内容。
若要查看 `init` 生成的内容，请在一个空的临时文件夹中运行：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

此命令会写入 `kind: prompt-voice`, `modelType: managed`, `model.id` 和 `voice`。 `--voice`
标志仅用于 <strong>新建的</strong> 语音代理：要更改语音，请编辑 `azure.yaml`。请注意， `init` 针对
现有项目运行时，也会将项目终结点写入 `azure.yaml`。请勿将包含真实
终结点的文件提交到存储库。

要部署本课的代理，请将 `azure.yaml` 复制到一个空文件夹中，然后运行 `azd ai agent init`
并选择你的项目，或指定你已有的项目。以下步骤假设你位于一个
文件夹中，该文件夹的 `azure.yaml` 定义了 `dev-onboarding-voice` 服务和一个 azd 环境：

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

`azd provision` 仅当项目尚不存在时才需要运行；如果要重复使用现有项目，
请跳过此步骤。在终结点输出中查找 `endpoints.voice` 以 `/endpoint/protocols/voice?api-version=v1`.
结尾的内容。这就是语音协议的 WebSocket 地址。

## 5. 无需麦克风即可从 Python 连接

`voice_client.py` 使用 Foundry SDK 向你的代理建立 Voice Live WebSocket 连接
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 并使用你自己的登录凭据
(`DefaultAzureCredential`)。它只需要项目终结点和代理名称：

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

客户端会打印问候语、发送你的问题、本地响应任何工具调用，并打印文字记录、
返回的音频量、首段音频所需时间以及收到的事件类型。若要让它像使用麦克风一样听取录制的
问题，请传入 24 kHz、16 位、单声道 WAV 文件，并使用 `--wav question.wav`；客户端会
以实时速度流式传输音频，随后静默一秒，以便轮次检测发现你已停止说话。

### 事件流程

你不需要记住协议，但了解事件顺序有助于调试：

| 步骤 | 事件 (除非另有说明，否则为服务器到客户端) | 含义 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 会话已使用代理的设置开启 |
| 2 | `response.created`，接着是 `response.output_audio.delta` 和 `response.output_audio_transcript.*` | 问候语开始播放 |
| 3 | `conversation.item.create` 以及 `response.create` (客户端到服务器) | 你发送一个文本轮次。使用音频时则发送 `input_audio_buffer.append` 而不是文本 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 轮次检测发现你开始和停止说话 (仅限音频) |
| 5 | `conversation.item.input_audio_transcription.completed` | 你所说内容的文本 |
| 6 | `response.function_call_arguments.done` | 代理需要调用你的工具。你通过一个 `function_call_output` 项目作答，并提供 `response.create` |
| 7 | `response.output_audio.delta` (多个), `response.output_audio_transcript.done` | 分成小块的语音答复，收到后即可播放 |
| 8 | `response.done` | 轮次结束。 `status` 是 `completed`，或者说明原因 |

所有内容都是同一个 WebSocket 上的 JSON 文本；音频以 base64 格式嵌入其中 `delta`。在浏览器中，你会使用
相同的事件，这也是 SDK 将它们作为类型化对象公开的原因。

## 6. 可选：使用麦克风

`voice_mic.py` 会将你的麦克风音频流式传输给代理并播放回复，还支持插话打断 (当你说话时，
排队等待的音频会被丢弃)。请使用耳机，以免代理听到自己的声音。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 此步骤 **是可选的，且未经过验证** 本课程中：测试机器没有音频硬件。如果
> 出现异常，请在 Foundry 门户的 Playground 中测试同一个代理 (**构建 > 代理 >** 你的代理 **> 打开
> 在 Playground 中**) 以便区分是客户端问题还是代理问题。

## 7. 延迟、成本、区域和安全性

- **延迟.** 自然对话需要在不到一秒的时间内播放出第一段音频。客户端会打印
  <em>首段音频时间</em>. 工具调用会增加延迟，因此要让工具保持快速，并为耗时操作使用中间回复 (一个简短的
  “稍等片刻”) 。级联架构的每个阶段都会增加一次跳转。
- **成本.** 费用取决于音频令牌和语音服务，因此即使会话中长时间没有声音，仍会产生
  费用。请关闭不再需要的会话。 `response.done` 事件可能会包含估算费用，
  客户端会将其打印出来。请将其视为估算值，而非账单。
- **区域和模型.** 可用性取决于项目区域、模型、语音和订阅。
  请查看门户中的 <strong>模型</strong> 页面，而不只是本课程。
- **安全性.** 切勿将密钥或令牌放入网页或移动应用中。Python 客户端使用你的
  Microsoft Entra ID 身份进行登录。浏览器应用应从 **你自己的
  后端**, 获取短期有效的凭据；后端持有该身份并具有 Foundry User 角色。不要记录完整音频或转录文本：
  声音可以识别出个人，因此 `.gitignore` 会排除 `*.wav`.
- **防护措施.** 请在指令中说明代理不得索要密码或令牌，就像
  本课程的指令一样，并添加内容安全策略，如 [第 5 课](../lesson-5-hosted-agents-production/README.md).

## 8. 清理

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

添加 `--force` ，因为有活动会话或近期会话的代理不会以其他方式删除。删除本地
`reply.wav` 文件。如果 `azd` 为你创建了专用项目， `azd down` 会删除 **整个资源
组**: 切勿对共享项目运行此操作。

## 故障排除

| 症状 | 原因 | 解决方法 |
|---|---|---|
| `azd ai agent invoke` 提示无法启动语音对话 | 语音代理不是文本代理 | 使用 `voice_client.py` 或 Playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 缺少变量 | 将其设置为项目终结点 (使用 `/api/projects/<project>`) |
| `Could not get an access token` | 未登录 | 运行 `az login` |
| `403` 或连接时出现权限错误 | 缺少角色 | 请求授予 **Foundry User** 项目中的角色 |
| 部署时拒绝模型或语音 | 你所在的区域不可用 | 在门户的 <strong>模型</strong> 页面中选择其他模型或语音，或选择其他区域 |
| `needs 24 kHz, 16-bit, mono PCM` | WAV 格式错误 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 代理结束时没有音频 | 已移除音频输出模态 | 保留 `outputModalities` 作为默认值或包含 `audio` |
| 没有你所说内容的转录文本 | 已禁用转录 | 将 `audio.input.transcription.model` 设置为 `azure-speech` |
| 代理不断回答自己的话 | 扬声器的声音传入了麦克风 | 戴上耳机 |
| `Timed out waiting for the agent` | 工具缓慢或容量不足 | 提高 `--timeout`，检查工具 |

## 已验证的内容

已使用 `azure-ai-projects` 2.11.0 和托管模型进行实时检查 `gpt-realtime-2.1` (无需模型
部署自己的模型):

- **`azd ai agent init`** 使用 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  生成了此处使用的清单格式 (`modelType: managed`, `model.id`，顶层 `voice`)它会将
  你真实的项目终结点写入生成的 `azure.yaml`，因此不要提交该文件。
- **`azd deploy`** 接受了清单并进入了“正在部署语音代理”阶段，但在测试机器上，它
  三次失败，错误为 `AzureDeveloperCLICredential: exit status 1`：缓慢的 `az` 令牌请求超出了
  azd 较短的登录超时时间。我们改用 Python SDK 创建了相同版本的代理
  (`agents.create_version` ，模型、指令、问候语和工具都相同)。如果遇到此错误，
  先用 `az account get-access-token`预热，然后重试。本课程未确认 azd 能否干净地完成部署。
- **`--text "What should I do on day two?"`**: 问候语以音频形式到达 (大约 9 秒)，代理调用了
  `get_onboarding_checklist` ，并使用 `{"day": 2}`读回了三项内容，随后流式传输了约 14 秒的音频
  ，并附有转录文本。包括工具调用在内，首段音频时间为 0.78 秒。约有 120 个事件，主要是
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 和 `response.output_item.added`。服务报告的费用约为
  本轮 0.013 USD (估算值).
- **`--wav`** 使用 24 kHz 单声道文件实时流式传输：代理作出了回答并调用了工具
  (首段音频在 1.5 秒时到达)，但客户端打印了 `Heard: (nothing)`，因此这次运行没有返回输入转录文本
  。请勿将你自己语音的转录结果视为已确认。
- 清理：代理已通过 force 删除，之后的列表显示没有剩余代理。

## 来源

- [快速入门：创建基于语音的提示代理](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [配置语音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry 中的代理 (语音代理、正式发布功能和预览功能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [部署托管语音代理](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [基于语音的代理定价](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [支持的区域和限制](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [模型弃用时间表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 后续步骤

- 返回 [第 2 课：构建代理](../lesson-2-agent-development/README.md).
- 接下来， [第 12 课：在生产环境中监控代理](../lesson-12-production-monitoring/README.md)。语音
  连接延迟等图表需要使用 Application Insights。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免责声明**：
本文件由 AI 翻译服务 [Co-op Translator](https://github.com/Azure/co-op-translator) 翻译完成。尽管我们力求准确，但请注意，自动翻译可能包含错误或不准确之处。原始语言版文件应视为权威来源。对于重要信息，建议使用专业人工翻译。我们对因使用本翻译而产生的任何误解或误释不承担责任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->