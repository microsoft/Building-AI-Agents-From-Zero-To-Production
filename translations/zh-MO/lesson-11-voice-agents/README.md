# 課程 11：使用 Foundry 語音代理程式為你的代理程式賦予聲音

> **狀態 (已於 2026 年 12 月 10 日對照 Microsoft Learn 核實).** Microsoft Foundry **語音代理程式已
> 正式推出 (GA)<strong>. 其中少數相關功能仍處於 </strong>預覽版**: GPT-Live 語音代理程式
> (`sub_protocol: live`)、 `microsoft-realtime-flash-1` 模型、SIP 繫結、電話活動、
> 通話後傳送、內嵌子代理程式和 WebRTC。本課程只使用 GA 路徑，並將每項
> 預覽功能 <em>預覽版</em> 表示不提供服務等級協議、功能可能會變更，而且 Microsoft
> 不建議將其用於正式環境。

> **已驗證內容.** 於 2026 年 12 月 10 日在臨時 Foundry 專案中即時執行：
> `azd ai agent init --kind prompt-voice` (azd 1.40.2 `azure.ai.agents` 1.3.1)，建立受管理的
> 語音代理程式，並 `voice_client.py` 使用 `--text` 和 `--wav` (問候語、工具呼叫、文字記錄和音訊
> 返回). **未執行:** `azd deploy` 至完成 (請參閱最後一節)、麥克風用戶端、
> 託管包裝程式路徑和試驗場。離線測試在 CI 中執行，無須 Azure 帳戶。

在 [課程 2](../lesson-2-agent-development/README.md) 中，你建立了文字代理程式。許多真實用戶並不
想打字：他們想免提交談，並在一秒內聽到答覆。 <strong>語音代理程式</strong>
正是這樣運作。在本課程中，你只需一個 `azd` 命令即可建立並部署它，然後從 Python 與它進行
對話 **，而無須使用麥克風**.

## 你將學到的內容

- 語音代理程式與你之前建立的文字代理程式有何不同。
- 執行語音代理程式的兩種方式： <strong>受管理</strong> (所有內容均由 Foundry 託管) ，或使用 <strong>託管包裝程式</strong> (由你的程式碼
  產生答覆).
- 即時模型、語音、回合偵測和轉錄設定的作用。
- 用戶端如何透過 WebSocket 連線，以及對話中事件的出現順序。
- 如何使用輸入文字或錄音檔進行測試，以及 (可選地) 使用麥克風。
- 延遲、成本、區域和安全性基礎知識。

## 先決條件

1. [課程 2](../lesson-2-agent-development/README.md) (你已了解代理程式、指示和工具的概念).
2. 位於提供語音代理程式的區域中的 Microsoft Foundry 專案 (請參閱
   [支援的區域](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   以及專案的 <strong>模型</strong> 頁面).
3. 專案上的 **Foundry 使用者** 角色 (此角色可讓你建立和呼叫代理程式).
4. 已登入的 Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 或更新版本** 以及
   `azure.ai.agents` 擴充功能 **1.0.0 或更新版本** (本課程使用 azd 1.40.2 和擴充功能 1.3.1 執行)，以及
   **Python 3.12 或更新版本**.
5. **成本提示.** 語音代理程式會按即時模型輸入和輸出的 (音訊權杖)、文字記錄的語音
   識別服務，以及你新增的任何電話或虛擬人像功能收費。簡短的測試對話
   只需幾仙；保持工作階段開啟則不會產生這類成本。請參閱
   [語音代理程式定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

在課程資料夾中設定 Python：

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

## 1. 語音代理程式還是文字代理程式？

一個 <strong>語音代理程式</strong> 是 Foundry 代理程式，其執行階段是一個即時的 <strong>語音對語音</strong> 工作階段，而非
請求和回應。音訊會透過單一開啟的連線雙向傳輸。Foundry 會透過
Voice Live **執行工作階段；此服務負責語音識別、**, 回合交替 **（判斷** (你
何時停止說話）)、模型和語音合成。

| | 文字代理程式 (課程 2) | 語音代理程式 |
|---|---|---|
| 輸入和輸出 | 文字，一個請求和一個回應 | 雙向串流音訊 (亦可使用文字) |
| 連線 | HTTPS (Responses API) | 每段對話使用一個 WebSocket |
| 由誰判斷回合何時結束 | 你 (由你傳送訊息) | 服務 (回合偵測) |
| 用戶能否插話？ | 不能 | 可以 (插話) |
| 使用以下方式測試 `azd ai agent invoke` | 可以 | **不可以.** 它不是語音用戶端。請使用試驗場或 Voice Live 用戶端，例如本課程的 |
| 互動模式 | 可變更 | **建立時固定.** 如要切換，請建立另一個代理程式 |

有兩種 <strong>架構</strong> 可供選擇。服務會根據你選取的模型決定使用哪一種：

| 架構 | 流程 | 適用情況 |
|---|---|---|
| <strong>原生語音對語音</strong> (即時模型) | 音訊輸入、模型、音訊輸出 | 你希望對話最自然、延遲最低。本課程會使用此架構 |
| <strong>級聯式</strong> | 語音識別、文字模型、語音合成 | 你需要文字模型、完整控制轉錄或 Azure 語音，並可接受較高延遲 |

## 2. 受管理服務還是託管包裝程式？

| 選項 | 執行邏輯的部分 | 狀態 | 適用情況 |
|---|---|---|---|
| <strong>受管理語音代理程式</strong> (`kind: prompt-voice`, `modelType: managed`) | Foundry。無須程式碼或容器， <strong>亦無須自行部署模型</strong> | GA | 只需指示和工具即可。 <strong>本課程</strong> |
| 搭配自有模型的受管理語音代理程式 (`modelType: self_deployed`) | Foundry，使用你建立的部署 | GA | 你必須使用自己的部署 (配額、合規要求或級聯式文字模型) |
| <strong>託管語音包裝程式</strong> (`conversationEngine: { type: hosted_agent }`) | 你託管的代理程式 ([課程 4](../lesson-4-agentdeployment/README.md)) 負責產生答覆文字；語音包裝程式則會加入語音 | 請查看 Learn 文章：其中部分內容標示為預覽版 | 你的邏輯需要自訂程式碼，例如使用架構或存取私人資料 |

兩種受管理選項提供相同的用戶端體驗。託管包裝程式會在單一
`azure.yaml` (中加入兩項服務：託管目標，以及指向該目標的語音包裝程式，使用 `conversationEngine`)。本課程
不會部署它；請從
[Learn 操作指南](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. 影響對話的設定

| 設定 | 功能 | 本課程中的設定 |
|---|---|---|
| <strong>模型</strong> (`model.id`) | 即時語音模型。使用 `modelType: managed`時， <strong>服務</strong> 會託管模型 | `gpt-realtime-2.1` |
| <strong>語音</strong> (`voice`或 `audio.output.voice`) | 決定代理程式的聲音。例如 Azure 標準語音 `en-US-AvaNeural` | `en-US-AvaNeural` |
| <strong>回合偵測</strong> (`audio.input.turnDetection`) | 判斷來電者何時說完。預設為開啟。類型包括 `server_vad` (以靜音為依據), `semantic_vad` 以及 Azure 語意類型 | 預設值 |
| <strong>轉錄</strong> (`audio.input.transcription`) | 來電者所說內容的文字，用於記錄和顯示。模型 <em>名稱</em> 例如 `azure-speech`，而非部署 | 預設值 |
| <strong>問候語</strong> (`greeting`) | 工作階段開始時代理程式說的內容 | 範本 |
| <strong>指示</strong> | 語音提示應簡短：包括個性、環境 (「正在通話」)、語氣、目標和限制措施 | 請參閱 `azure.yaml` |
| <strong>工具</strong> (`tools`) | 代理程式可呼叫的函式。你的用戶端會執行 `function` 工具並傳回結果 | `get_onboarding_checklist` |
| <strong>音訊格式</strong> | 預設為 24 kHz、16 位元單聲道 PCM | 相同 |

在此資料夾中開啟 `azure.yaml` 。以上設定全都位於同一個服務區塊中，無須編寫程式碼。
Learn 會列出所有進階欄位
[設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **選擇模型前，請先查看其淘汰時間表.** 即時模型會按已公布的
> 時間表淘汰。2026 年 12 月 10 日，Learn 列出的 `gpt-realtime` (2025-08-28) 淘汰日期為 2027 年 3 月 2 日 (替代模型
> `gpt-realtime-2.1`), `gpt-realtime-mini` 將於 2027 年 6 月 15 日推出 (替代模型 `gpt-realtime-2.1-mini`) 以及
> `gpt-live-1` 將於 2027 年 9 月 10 日推出 (替代模型 `gpt-live-1.1`)。目前 `azd` 說明文件仍顯示
> `gpt-realtime` 為預設模型，因此本課程會明確設定 `gpt-realtime-2.1` 。建置前請查看
> [模型淘汰時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> 。課程中針對 `gpt-5.1` 文字代理程式的政策不適用於即時模型。它們
> 是各自獨立的模型系列，並有自己的日期。

## 4. 建立並部署語音代理程式

`azd ai agent init --kind prompt-voice` 會為你建立資訊清單。此存放庫已包含
包含 Dev Buddy 的指示、問候語和工具，因此你可以略過 `init` 並直接使用 `azure.yaml` 原有內容。
如要查看 `init` 產生的內容，請在空白的暫存資料夾中執行：

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

此命令會寫入 `kind: prompt-voice`, `modelType: managed`, `model.id` 和 `voice`。 `--voice`
旗標只適用於 <strong>新的</strong> 語音代理程式：如要稍後變更語音，請編輯 `azure.yaml`。請注意， `init` 對
現有專案執行此命令，也會將專案端點寫入 `azure.yaml`。請勿提交含有真實
端點的檔案。

如要部署本課程的代理程式，請將 `azure.yaml` 複製到空白資料夾，然後執行 `azd ai agent init`
並選取你的專案，或指定現有專案。以下步驟假設你位於一個
資料夾中，其 `azure.yaml` 會定義 `dev-onboarding-voice` 服務和 azd 環境：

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

`azd provision` 只有在專案尚不存在時才需要使用；如果你重用現有專案，
請略過。在端點輸出中，請找出 `endpoints.voice` 以 `/endpoint/protocols/voice?api-version=v1`.
結尾的內容。這就是語音通訊協定的 WebSocket 位址。

## 5. 在沒有麥克風的情況下從 Python 連線

`voice_client.py` 會使用 Foundry SDK，透過 Voice Live WebSocket 連線至你的代理程式
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) 和你自己的登入憑證
(`DefaultAzureCredential`)。它只需要專案端點和代理程式名稱：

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

用戶端會顯示問候語、提出你的問題、在本機回應任何工具呼叫，並顯示文字記錄、
接收到的音訊量、首次收到音訊所需時間，以及收到的事件類型。如要讓代理程式聆聽錄製的
問題，模擬麥克風輸入，請傳入 24 kHz、16 位元、單聲道 WAV 檔案，並使用 `--wav question.wav`；用戶端會
以即時速度串流播放檔案，然後加入一秒靜音，讓回合偵測得知你已停止說話。

### 事件流程

你無須記住通訊協定，但了解事件順序有助於除錯：

| 步驟 | 事件 (除非另有註明，否則由伺服器傳送至用戶端) | 含義 |
|---|---|---|
| 1 | `session.created`, `session.updated` | 工作階段已使用代理程式設定開啟 |
| 2 | `response.created`，然後是 `response.output_audio.delta` 和 `response.output_audio_transcript.*` | 問候語開始播放 |
| 3 | `conversation.item.create` 和 `response.create` (由用戶端傳送至伺服器) | 你傳送文字回合。使用音訊時，請改為傳送 `input_audio_buffer.append` 代替 |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | 回合偵測偵測到你開始和停止說話 (僅限音訊) |
| 5 | `conversation.item.input_audio_transcription.completed` | 你所說內容的文字 |
| 6 | `response.function_call_arguments.done` | 代理程式需要使用你的工具。你以 `function_call_output` 項目回覆，並 `response.create` |
| 7 | `response.output_audio.delta` (多個), `response.output_audio_transcript.done` | 語音答覆會分成小段，並在收到時逐段播放 |
| 8 | `response.done` | 回合已結束。 `status` 的值為 `completed`，或會說明原因 |

所有內容都是同一個 WebSocket 上的 JSON 文字；音訊則以 base64 格式嵌入 `delta`。在瀏覽器中，你會使用
相同的事件，因此 SDK 會將它們公開為具類型的物件。

## 6. 選擇性：使用咪高峰

`voice_mic.py` 會將咪高峰音訊串流傳送給代理程式並播放回應，並支援插話 (當你說話時，
佇列中的音訊會被丟棄)。請使用耳機，以免代理程式聽到自己的聲音。

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> 此步驟 **為可選項目，且本課程未有驗證** ：測試機器沒有音訊硬件。如果
> 運作異常，請在 Foundry 入口網站的 Playground 中測試相同的代理程式 (**建置 > 代理程式 >** 你的代理程式 **> 在 Playground 中
> 開啟**) ，以分辨是用戶端問題還是代理程式問題。

## 7. 延遲、成本、區域及安全性

- **延遲.** 自然對話要求首段音訊在遠低於一秒內送達。用戶端會列印
  <em>首段音訊所需時間</em>. 工具呼叫會增加延遲，因此應保持工具快速，並為較慢的工具使用中途回應 (一句簡短的
  「請稍等」) 。級聯式架構的每個階段都會增加一次傳輸。
- **成本.** 費用按音訊 Token 和語音服務計算，因此即使長時間靜默的工作階段仍然
  會產生費用。不再需要的工作階段請予以關閉。 `response.done` 事件可能會包含估算成本，
  用戶端會將其列印出來。請將其視為估算值，而非帳單。
- **區域及模型.** 可用性取決於專案區域、模型、語音及訂閱。
  請查看入口網站的 <strong>模型</strong> 頁面，而不只是本課程。
- **安全性.** 切勿將金鑰或 Token 放在網頁或流動應用程式中。Python 用戶端會使用
  你的 Microsoft Entra ID 身分登入。瀏覽器應用程式應從 **你自己的
  後端**, 取得短期有效的認證；後端持有該身分及 Foundry User 角色。切勿記錄完整音訊或轉錄文字：一把
  聲音可能識別出某人，因此 `.gitignore` 會排除 `*.wav`.
- **防護措施.** 在指示中說明代理程式不得要求密碼或 Token，正如本
  課程的指示所述，並按 [第 5 課](../lesson-5-hosted-agents-production/README.md).

## 8. 清理

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

加入 `--force` ，否則有仍在進行或近期有活動的工作階段時，代理程式不會被刪除。刪除本機
`reply.wav` 檔案。如果 `azd` 為你建立了專用專案， `azd down` 會移除整個 **資源
群組**: 切勿對共用專案執行此操作。

## 疑難排解

| 徵狀 | 原因 | 修正方法 |
|---|---|---|
| `azd ai agent invoke` 顯示無法開始語音對話 | 語音代理程式並非文字代理程式 | 使用 `voice_client.py` 或 Playground |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | 缺少變數 | 將其設為專案端點 (使用 `/api/projects/<project>`) |
| `Could not get an access token` | 尚未登入 | 執行 `az login` |
| `403` 或連線時出現權限錯誤 | 缺少角色 | 請要求授予 **Foundry User** 專案上的權限 |
| 部署時拒絕模型或語音 | 你所在區域不提供此項目 | 請在入口網站的 <strong>模型</strong> 頁面選擇其他模型或語音，或改用其他區域 |
| `needs 24 kHz, 16-bit, mono PCM` | WAV 格式錯誤 | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| 代理程式結束時沒有音訊 | 已移除音訊輸出模態 | 保留 `outputModalities` 作為預設值或加入 `audio` |
| 沒有你所說內容的轉錄文字 | 已停用轉錄 | 將 `audio.input.transcription.model` 設為 `azure-speech` |
| 代理程式不斷回應自己的聲音 | 揚聲器的聲音傳入咪高峰 | 戴上耳機 |
| `Timed out waiting for the agent` | 工具速度慢或容量不足 | 提高 `--timeout`，並檢查工具 |

## 已驗證內容

使用 `azure-ai-projects` 2.11.0 和受管理模型進行即時檢查 `gpt-realtime-2.1` (無需模型
部署你自己的模型):

- **`azd ai agent init`** 使用 `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  產生此處使用的資訊清單格式 (`modelType: managed`, `model.id`，最上層 `voice`)。它會將
  你實際的專案端點寫入產生的 `azure.yaml`，因此請勿提交該檔案。
- **`azd deploy`** 接受了資訊清單並進入「正在部署語音代理程式」，但在測試機器上
  三次均因 `AzureDeveloperCLICredential: exit status 1`：緩慢的 `az` Token 要求超出了
  azd 的短登入逾時時間。我們改用 Python SDK 建立了相同版本的代理程式
  (`agents.create_version` ，使用相同模型、指示、問候語和工具)。如果你遇到此錯誤，
  請先透過 `az account get-access-token`預熱，然後重試。本課程未能確認 azd 可順利部署。
- **`--text "What should I do on day two?"`**: 問候語以音訊送達 (約 9 秒)，代理程式呼叫了
  `get_onboarding_checklist` 使用 `{"day": 2}`讀回三個項目，並串流播放約 14 秒音訊
  ，同時提供轉錄文字。包括工具呼叫在內，首段音訊所需時間為 0.78 秒。約有 120 個事件，主要是
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` 和 `response.output_item.added`。服務回報約
  此輪對話費用為 0.013 美元 (（估算值）).
- **`--wav`** 以 24 kHz 單聲道檔案進行即時串流：代理程式作出回應並呼叫工具
  (首段音訊在 1.5 秒後送達)，但用戶端列印了 `Heard: (nothing)`，因此沒有傳回輸入轉錄文字
  該次執行中。你自己的語音轉錄文字仍未獲確認。
- 清理：代理程式已使用 force 刪除，之後的清單顯示沒有剩餘項目。

## 資料來源

- [快速入門：建立語音提示代理程式](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [設定語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Microsoft Foundry 中的代理程式 (語音代理程式、正式推出及預覽功能)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [部署代管語音代理程式](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [語音代理程式定價](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [支援的區域及限制](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [模型退役時間表](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## 後續步驟

- 返回 [第 2 課：建置代理程式](../lesson-2-agent-development/README.md).
- 接下來， [第 12 課：監察正式環境中的代理程式](../lesson-12-production-monitoring/README.md)。語音
  等圖表（例如連線延遲）需要 Application Insights。

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**免責聲明**：
本文件使用 AI 翻譯服務 [Co-op Translator](https://github.com/Azure/co-op-translator) 進行翻譯。雖然我們力求準確，但請注意，自動翻譯可能包含錯誤或不準確之處。原始文件的母語版本應被視為權威來源。對於重要資訊，建議尋求專業人工翻譯。我們不對因使用本翻譯而引起的任何誤解或曲解承擔責任。
<!-- CO-OP TRANSLATOR DISCLAIMER END -->